"""Local contact shading for the School GLB, after the Cycles file is saved.

Call bake(objs) immediately before export. Use export_vertex_color='ACTIVE',
export_all_vertex_colors=False. Values in COLOR_0 are linear RGB multipliers.
"""
import math
from time import perf_counter
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from look import GLOW

_GLOW = frozenset(GLOW)
_ARCHIVE = tuple('U%02d' % n for n in range(13, 20))
_NAME = 'ContactAO'
_Y = Vector((0, 1, 0))
_Z = Vector((0, 0, 1))


def _state(name):
    if name.startswith('S20'):
        return 'moving'
    if name.startswith('D'):
        return 'practice'
    if name.startswith(_ARCHIVE):
        return 'archive'
    return 'static'


def _array(items, attr, width=1, dtype=np.int32):
    buf = np.empty(len(items) * width, dtype=dtype)
    items.foreach_get(attr, buf)
    return buf.reshape(-1, width) if width > 1 else buf


# Centre spacing in metres. Only broad receiving faces get an AO lattice.
_STEP = {
    'R01': .328, 'R02': .51, 'R06': .174, 'R10': .142, 'R11': .251,
    'R12': .116, 'R16': .144, 'U01': .25, 'U10': .415, 'U04': .311,
    'U05': .158, 'U07': .212, 'U08': .229, 'S01': .325, 'S02': .24,
    'S03': .24, 'S04': .24, 'S05': .32, 'S13': .35, 'S14': .35,
}


def _refine(ob, slots):
    """Resample selected generated rectangles on a disposable export mesh.

    Keep all original materials, flat/smooth flags and every UV set. New UVs
    come from the same bilinear patch as the inserted positions. No drapery
    or custom curved faces are touched.
    """
    import bpy
    code = ob.name[:3]
    if code not in _STEP:
        return 0
    g = ob.data
    if g.shape_keys or g.color_attributes or g.has_custom_normals:
        return 0
    co = _array(g.vertices, 'co', 3, np.float32)
    vi = _array(g.loops, 'vertex_index')
    starts = _array(g.polygons, 'loop_start')
    count = _array(g.polygons, 'loop_total')
    normals = _array(g.polygons, 'normal', 3, np.float32)
    mat = _array(g.polygons, 'material_index')
    smooth = _array(g.polygons, 'use_smooth', 1, np.bool_)
    spaces = _STEP[code]
    split = {}
    for j in np.flatnonzero((count == 4) & ~smooth):
        material = slots[mat[j]]
        if material in _GLOW:
            continue
        s = int(starts[j])
        a, b, c, d = co[vi[s:s+4]]
        top = normals[j, 2] > .9999
        wall = (code in ('R02', 'U01', 'U10', 'S13', 'S14') and
                abs(normals[j, 2]) < .0001 and material in ('stone', 'stone2'))
        if wall:
            factor = .52
            centre = (a + c) / 2
            target = np.array([0, 20, 7] if code == 'R02' else
                              [16 if code == 'U01' else -16, 0, 2])
            if code not in ('S13', 'S14') and normals[j].dot(target - centre) < 0:
                continue
        elif top:
            if code in ('U01', 'U10', 'S01') and abs(a[2]) > .001:
                continue
            if code == 'R01' and abs(a[2] - 5.4) > .001:
                continue
            if code == 'R02':
                continue
            if code.startswith('S') and code != 'S01' and material not in ('ashlar', 'tile'):
                continue
            factor = spaces
        else:
            continue
        u, v = b - a, d - a
        if (np.max(np.abs(c - b - v)) > .00002 or
                abs(u.dot(v)) > .00005):
            continue
        width, height = np.linalg.norm(u), np.linalg.norm(v)
        if min(width, height) < .097 or width * height < (.85 if wall else .076):
            continue
        nx, ny = max(1, round(width / factor)), max(1, round(height / factor))
        if 1 < nx * ny < 6000:
            split[j] = (nx, ny)
    if not split:
        return 0
    verts = co.tolist()
    faces, source, coords = [], [], []
    uv = [_array(layer.data, 'uv', 2, np.float32) for layer in g.uv_layers]
    grids = {}
    for j, start in enumerate(starts):
        s = int(start)
        if j not in split:
            stop = s + int(count[j])
            faces.append(vi[s:stop].tolist())
            source.append(j)
            coords.append([layer[s:stop] for layer in uv])
            continue
        nx, ny = split[j]
        if (nx, ny) not in grids:
            u, v = np.meshgrid(np.linspace(0, 1, nx+1), np.linspace(0, 1, ny+1))
            u, v = u.ravel(), v.ravel()
            weights = np.stack(((1-u)*(1-v), u*(1-v), u*v, (1-u)*v), axis=1)
            a = np.arange(len(u)).reshape(ny+1, nx+1)[:-1, :-1].ravel()
            cells = np.stack((a, a+1, a+nx+2, a+nx+1), axis=1)
            corners = np.array([0, nx, (nx+1)*(ny+1)-1, ny*(nx+1)])
            inner = np.delete(np.arange(len(u)), corners)
            grids[nx, ny] = weights, cells, corners, inner
        weights, cells, corners, inner = grids[nx, ny]
        original = vi[s:s+4]
        ids = np.empty(len(weights), np.int32)
        ids[corners] = original
        ids[inner] = len(verts) + np.arange(len(inner))
        verts.extend((weights[inner] @ co[original]).tolist())
        faces.extend(ids[cells].tolist())
        source.extend([j] * len(cells))
        coords.append([(weights @ layer[s:s+4])[cells.ravel()] for layer in uv])

    name = g.name
    out = bpy.data.meshes.new(name + '_AO')
    out.from_pydata(verts, [], faces)
    for m in g.materials:
        out.materials.append(m)
    out.polygons.foreach_set('material_index', mat[source])
    out.polygons.foreach_set('use_smooth', smooth[source])
    for i, previous in enumerate(g.uv_layers):
        layer = out.uv_layers.new(name=previous.name)
        data = np.concatenate([row[i] for row in coords]).astype('f')
        layer.data.foreach_set('uv', data.ravel())
        layer.active_render = previous.active_render
    if uv:
        out.uv_layers.active_index = g.uv_layers.active_index
    out.update()
    g.name = name + '_BeforeAO'
    out.name = name
    ob.data = out
    return 2 * (len(faces) - len(g.polygons))


def _geometry(ob, slots):
    g = ob.data
    mat = _array(g.polygons, 'material_index')
    glow = np.array([s in _GLOW for s in slots], dtype=bool)[mat]
    co = _array(g.vertices, 'co', 3, np.float32)
    world = np.asarray(ob.matrix_world, dtype=np.float32)
    co = co @ world[:3, :3].T + world[:3, 3]
    idx = _array(g.loops, 'vertex_index')
    start = _array(g.polygons, 'loop_start')
    count = _array(g.polygons, 'loop_total')
    return _state(ob.name), co, idx, start, count, glow


def _tree(geo, state):
    # The common shell must never retain the shadow of a hidden state. Both
    # layouts are west of x=-7, so the east side is irrelevant to those rays.
    verts, faces = [], []
    for layer, co, idx, start, count, glow in geo:
        if layer not in ('static', state) or glow.all():
            continue
        if state != 'static' and co[:, 0].min() > -6:
            continue
        offset = len(verts)
        verts.extend(co.tolist())
        indices = (idx + offset).tolist()
        for j in np.flatnonzero(~glow):
            a = int(start[j])
            faces.append(indices[a:a+int(count[j])])
    return BVHTree.FromPolygons(verts, faces, epsilon=0) if faces else None


def _samples(normal):
    # Five opposite azimuth pairs with stratified cosine-weighted inclinations.
    x = normal.cross(_Y if abs(normal.z) > .87 else _Z).normalized()
    y = normal.cross(x)
    out = []
    for j in range(5):
        a = j * 2.399963229728653
        t = (j + .5) / 5
        tangent = math.sqrt(t) * (math.cos(a) * x + math.sin(a) * y)
        z = math.sqrt(1 - t) * normal
        out.extend((z + tangent, z - tangent))
    return out


def _shade(ob, geo, tree):
    g = ob.data
    layer, co, idx, start, count, glow = geo
    output = np.ones((len(idx), 4), dtype=np.float32)
    if tree is not None and not glow.all():
        # An open sheet (valance, page, drapery, vault) has no interior.
        # Retain the brighter hemisphere to avoid painting a wall onto its back.
        e = _array(g.loops, 'edge_index')
        boundary = np.bincount(e)[e] == 1
        thin = np.logical_or.reduceat(boundary, start)
        norm = _array(g.polygons, 'normal', 3, np.float32)
        world = np.asarray(ob.matrix_world, dtype=np.float32)
        norm = norm @ np.linalg.inv(world[:3, :3])
        lengths = np.linalg.norm(norm, axis=1)
        norm /= np.maximum(lengths[:, None], 1.e-7)
        points = co[idx]
        extent = np.maximum.reduceat(points, start) - np.minimum.reduceat(points, start)
        span = np.max(extent, axis=1)
        # Avoid carrying a single corner's shadow across a long uncut wall.
        gain = .53 * np.clip(.55 / np.maximum(span, .55), .09, 1.)
        k = np.rint(norm * 1024).astype(np.int32)
        keys = ((k[:, 0].astype(np.int64) * 4096 + k[:, 1]) * 4096 + k[:, 2]).tolist()
        ids = idx.tolist()
        pos = [Vector(v) for v in co.tolist()]
        cast = tree.ray_cast
        radius = .52
        inv = 1.0 / radius
        cache = {}
        frames = {}
        values = np.ones(len(idx), dtype=np.float32)

        def occlusion(v, key, n, rays):
            token = (v, key)
            if token in cache:
                return cache[token]
            # A small push along the true face normal keeps grazing probes
            # outside the emitting face, including millimetre-scale decoration.
            origin = pos[v] + .003 * n
            total = 0.
            for direction in rays:
                distance = cast(origin, direction, radius)[3]
                if distance is not None and distance > .001:
                    total += (1. - distance * inv) ** 2
            value = total / len(rays)
            cache[token] = value
            return value

        for j in np.flatnonzero((~glow) & (lengths > .5)):
            key = keys[j]
            if key not in frames:
                n = Vector(norm[j].tolist())
                frames[key] = (n, _samples(n))
            n, rays = frames[key]
            first, size = int(start[j]), int(count[j])
            strength = float(gain[j])
            double = bool(thin[j])
            if double and -key not in frames:
                frames[-key] = (-n, _samples(-n))
            for i in range(first, first + size):
                v = ids[i]
                dark = occlusion(v, key, n, rays)
                if double and dark > 0:
                    dark = min(dark, occlusion(v, -key, *frames[-key]))
                values[i] -= strength * dark
        output[:, :3] = values[:, None]
    attr = g.color_attributes.get(_NAME)
    if attr is None:
        attr = g.color_attributes.new(name=_NAME, type='FLOAT_COLOR', domain='CORNER')
    attr.data.foreach_set('color', output.ravel())
    colors = g.color_attributes
    colors.active_color_index = colors.find(_NAME)
    colors.render_color_index = colors.active_color_index
    g.update()
    return len(idx), float(output[:, 0].sum())


def bake(objs, refine=False):
    """Bake the loaded wing in memory. No scene files or materials are written."""
    before = perf_counter()
    objs = list(objs)
    if refine:
        added = sum(_refine(ob, slots) for ob, slots in objs)
        print('Wing AO contact grids added', added, 'triangles', flush=True)
    geometry = [_geometry(ob, slots) for ob, slots in objs]
    total = 0
    value = 0.
    for state in ('static', 'archive', 'practice', 'moving'):
        if not any(data[0] == state for data in geometry):
            continue
        tree = None if state == 'moving' else _tree(geometry, state)
        for (ob, _), data in zip(objs, geometry):
            if data[0] == state:
                n, s = _shade(ob, data, tree)
                total += n
                value += s
        del tree
        print('Wing AO', state, round(perf_counter() - before, 2), 's', flush=True)
    print('ContactAO', total, 'corners, mean', round(value / max(1, total), 4), flush=True)
