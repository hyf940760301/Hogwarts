"""Export the active edited HBP scene to a NEW .glb. Blender background use only.

blender -b Edited.blend --python-exit-code 1 -P source/reexport.py -- review/new.glb

The destination's parent directory must exist. The 20 survey cameras must stay
unchanged. Extra cameras and lights are not published. Hide Render excludes
working objects. Original HBP shaders use the shared real-time PBR atlas table.
For custom maps, use separate glTF-compatible materials and provide mesh UVs.
This script never saves the modified .blend or writes to survey.json.
"""
from pathlib import Path
import json
import shutil
import sys
import tempfile

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
PREFIX = 'HBP / '
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT/'source'))
import look
import surfaces
import verify


def destination():
    if not bpy.app.background or not bpy.data.filepath:
        raise RuntimeError('Use blender -b Edited.blend --python-exit-code 1 -P source/reexport.py -- new.glb')
    args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    if len(args) != 1 or Path(args[0]).suffix.lower() != '.glb':
        raise ValueError('Specify a single NEW .glb destination after --')
    target = Path(args[0]).expanduser().absolute()
    if not target.parent.is_dir():
        raise FileNotFoundError(target.parent)
    if target.exists() or target.is_symlink() or target.resolve() == (ROOT/'assets/HBP.glb').resolve():
        raise FileExistsError(f'Choose a new path outside the published asset: {target}')
    return target


def survey_cameras(scene, survey):
    shots = {s['id']: s for s in survey['cameras']}
    if len(shots) != 20 or len(survey['cameras']) != 20:
        raise ValueError('Expected 20 survey cameras')
    keep = set()
    issues = []
    cameras = [o for o in scene.objects if o.type == 'CAMERA']
    for code, shot in shots.items():
        matching = [c for c in cameras if c.get('station') == code]
        if len(matching) != 1:
            issues.append(f'{code}: found {len(matching)} survey cameras')
            continue
        ob = matching[0]
        keep.add(ob)
        cam = ob.data
        eye = Vector(shot['eye'])
        rot = (Vector(shot['at'])-eye).to_track_quat('-Z', 'Y')
        basis = ob.matrix_world.to_quaternion().to_matrix()
        if ((ob.matrix_world.translation-eye).length > .001 or
                any((a-b).length > .0001 for a,b in zip(basis, rot.to_matrix())) or
                cam.type != 'PERSP' or cam.sensor_fit != 'HORIZONTAL' or
                abs(cam.lens-shot['lens']) > .001 or abs(cam.sensor_width-36) > .001 or
                abs(cam.shift_x) + abs(cam.shift_y) > 1e-5):
            issues.append(f'{code}: position, orientation or lens differs from survey.json')
    if issues:
        raise ValueError('Keep original stations unchanged. Edit separate camera copies.\n'+'\n'.join(issues))
    # This is an isolated, unsaved background process.
    for ob in cameras:
        ob.hide_render = ob not in keep
    r = scene.render
    r.resolution_x, r.resolution_y = 2560, 1440
    r.pixel_aspect_x = r.pixel_aspect_y = 1


def simplify(scene, palette):
    # Only replace project templates. Other materials, including custom image
    # nodes and UV maps, are passed to Blender's standard glTF exporter.
    slots = [slot for ob in scene.objects for slot in ob.material_slots if slot.material]
    proxies = {}
    for slot in slots:
        src = slot.material
        k = src.name.removeprefix(PREFIX)
        if not src.name.startswith(PREFIX) or k not in palette:
            continue
        if k not in proxies:
            if k in bpy.data.materials:
                raise ValueError(f'Material name {k!r} is reserved for HBP export. Rename the custom material.')
            m = look.material(k, palette, base=True)
            bsdf = m.node_tree.nodes.get('Principled BSDF')
            base = next((node for node in src.node_tree.nodes if node.type == 'BSDF_PRINCIPLED'), None) if src.node_tree else None
            if base:
                # Transfer simple, artist-supplied images. For more complicated
                # custom node trees, create a distinct glTF material instead.
                for key in ('Base Color','Metallic','Roughness','Emission Color','Emission Strength','Normal'):
                    src_socket = base.inputs[key]
                    if not src_socket.is_linked:
                        if key != 'Normal' and not (key == 'Roughness' and k == 'lake'):
                            bsdf.inputs[key].default_value = src_socket.default_value
                        continue
                    output = src_socket.links[0].from_socket
                    if output.node.type == 'TEX_IMAGE' and output.node.image:
                        image = m.node_tree.nodes.new('ShaderNodeTexImage')
                        image.image = output.node.image
                        image.extension = output.node.extension
                        image.interpolation = output.node.interpolation
                        m.node_tree.links.new(image.outputs[output.name], bsdf.inputs[key])
            proxies[k] = m
        slot.material = proxies[k]
    print(f'HBP: {len(proxies)} project PBR materials')
    return set(proxies)


def main():
    target = destination()
    scene = bpy.context.scene
    survey = json.loads((ROOT/'assets/survey.json').read_text(encoding='utf-8'))
    bpy.context.view_layer.update()
    survey_cameras(scene, survey)
    proxies = simplify(scene, survey['palette'])
    with tempfile.TemporaryDirectory(dir=target.parent, prefix='.hbp-export-') as folder:
        out = Path(folder)/'study.glb'
        status = bpy.ops.export_scene.gltf(
            filepath=str(out), export_format='GLB', export_apply=True, export_cameras=True,
            export_lights=False, export_extras=True, export_texcoords=True, export_yup=True,
            export_animations=False, use_active_scene=True, use_renderable=True)
        if 'FINISHED' not in status:
            raise RuntimeError(f'glTF exporter stopped: {status}')
        surfaces.pack_glb(out, material_names=proxies)
        doc, binary = verify.parse(out.read_bytes(), flat=False)
        if not doc.get('meshes'):
            raise ValueError('No renderable model geometry')
        shots = verify.cameras(doc,survey)
        if any(any(e > t for e,t in zip(result[-1],(.1,.1,.001,.001))) for result in shots):
            raise ValueError('Exported camera differs from survey.json')
        maps = verify.textures(doc,binary,strict=False)
        for m in doc.get('materials',[]):
            k = m.get('name')
            if k in proxies and k in surfaces.TABLE and 'normalTexture' not in m:
                raise ValueError(f'Missing project normal: {k}')
        del binary
        size = out.stat().st_size
        with out.open('rb') as f, target.open('xb') as dest:
            shutil.copyfileobj(f,dest)
    print(f"HBP: {len(doc['meshes'])} meshes, {len(shots)} cameras, {maps['images']} images, "
          f"{maps['mapped']} textured primitives, {size:,} bytes -> {target}")


if __name__ == '__main__':
    main()
