"""Build a separate, self-contained camera and set layout for the two-minute take.

Blender 5.3 headless invocation
  blender -b --factory-startup --python-exit-code 1 -P flight_layout.py -- ROOT TRACK STAGING

ROOT holds the two original blend files. TRACK is the 7200-frame camera JSON.
STAGING holds details.glb and components.bin. This writes Flight-Layout.blend
to STAGING and leaves both source scenes unchanged. Animated water, flame,
fog, fabric and postprocessing use the separate Three.js film renderer.
"""
import math, json, re, struct, sys, runpy
from pathlib import Path
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix, Quaternion
if not bpy.app.background:
    raise RuntimeError('Use a fresh background Blender process')
root, track_path, stage = [Path(p).resolve() for p in sys.argv[sys.argv.index('--')+1:]]
frames = json.loads(track_path.read_text(encoding='utf-8'))
if not isinstance(frames, list):
    assert frames['fps']==60 and frames['width']==3840 and frames['height']==2160
    frames = frames['frames']
assert len(frames)==7200 and all(i==f['i'] for i,f in enumerate(frames))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.open_mainfile(filepath=str(root/'HBP_Study.blend'))
scene=bpy.context.scene
scene.name='Flight · 120s | Camera + Layout'
scene.unit_settings.system='METRIC'
apply_hall_finish=runpy.run_path(str(Path(__file__).resolve().with_name('hall_finish.py')))['apply_hall_finish']
apply_hall_finish(scene)
runpy.run_path(str(Path(__file__).resolve().with_name('hall_canopy.py')))['apply_canopy'](scene)
near_planes=runpy.run_path(str(Path(__file__).resolve().with_name('refresh_camera.py')))['near_planes']

def collection(name):
    c=bpy.data.collections.new(name)
    scene.collection.children.link(c)
    return c

# Bisect only architectural shells. BMesh preserves the original material
# indices and interpolates all UV layers at the new reveal edges.
def cut(obj,boxes):
    if not boxes:return
    g=obj.data
    bm=bmesh.new();bm.from_mesh(g)
    low=[min(v[a] for v in obj.bound_box) for a in range(3)]
    high=[max(v[a] for v in obj.bound_box) for a in range(3)]
    change=False
    for box in boxes:
        if any(high[a]<box[a*2] or low[a]>box[2*a+1] for a in range(3)):continue
        change=True
        for i,p in enumerate(box):
            a=i//2
            if not low[a]<p<high[a]:continue
            n=Vector((0,0,0));n[a]=1
            bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],
                dist=.000004,plane_co=n*p,plane_no=n,clear_inner=False,clear_outer=False)
        discard=[]
        for face in bm.faces:
            center=face.calc_center_median()
            if all(box[a*2]-.000005<=center[a]<=box[2*a+1]+.000005 for a in range(3)):
                discard.append(face)
        if discard:bmesh.ops.delete(bm,geom=discard,context='FACES')
    if change:
        bm.normal_update();bm.to_mesh(g);g.update()
        print('Opening',obj.name,len(g.polygons),flush=True)
    bm.free()

def move_stacks(g):
    """Translate connected items as a unit, in the same footprint as cabinet.js."""
    parents=list(range(len(g.vertices)))
    def root_of(i):
        while i!=parents[i]:
            parents[i]=parents[parents[i]]
            i=parents[i]
        return i
    for edge in g.edges:
        a,b=edge.vertices
        parents[root_of(b)]=root_of(a)
    regions={}
    for v in g.vertices:
        regions.setdefault(root_of(v.index),[]).append(v)
    moved=0
    for verts in regions.values():
        cx=(min(v.co.x for v in verts)+max(v.co.x for v in verts))*.5
        cy=(min(v.co.y for v in verts)+max(v.co.y for v in verts))*.5
        if -22.99<cx<-19.26 and -3.6<cy<-1.11:
            for v in verts:v.co.y-=2.45
            moved+=1
    g.update()
    print('Cabinet approach cleared',g.name,moved,flush=True)

school_bounds=[
 [5.05,72.94,35.12,50.88,18.92,25.22],[41.02,54.98,35.08,51.10,18.92,29.74],
 [41.03,54.97,50.8,65,24.3,29.75],[43.32,52.68,64.9,74.9,24.31,28.58],
 [-.5,6,41.65,44.35,19.1,23.04]]
tower_bounds=[[-100.8,-85.4,12,27.94,30,37.35],[-85.48,-78.35,17.96,21.98,31.29,37]]
for obj in list(scene.objects):
    code=obj.name[:3]
    if obj.type!='MESH': continue
    if code in {'T01','T02','T03'}:
        bpy.data.objects.remove(obj,do_unlink=True)
        continue
    if code=='Q10':
        bm=bmesh.new();bm.from_mesh(obj.data)
        pine={i for i,m in enumerate(obj.data.materials) if m.name.removeprefix('HBP / ').startswith('pine')}
        bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index in pine],context='FACES')
        bm.to_mesh(obj.data);bm.free()
    boxes=[]
    if code in {'C22','C23','C37','C21','C35'}:boxes+=school_bounds
    if code in {'C15','C11','C13','C16','C37'}:boxes+=tower_bounds
    cut(obj,boxes)

wing=collection('08   North wing · Residence, stair, studies')
with bpy.data.libraries.load(str(root/'School.blend'),link=False) as (src,dst):
    dst.collections=[c for c in src.collections if c[0] in 'RSUDL']
for c in dst.collections:
    c.hide_viewport=False;c.hide_render=False
    wing.children.link(c)
    for ob in list(c.objects):
        code=ob.name[:3]
        local_x=ob.location.x
        if code in ('U14','U15') and ob.type=='MESH':move_stacks(ob.data)
        boxes=[]
        if code.startswith('U1'):boxes=[[-25.5,-24.44,-1.27,1.27,.001,3.97]]
        if code=='R17':boxes=[[-9,-1,23,31,4,12]]
        if code in ('R02','R19'):boxes=[[-6,-3.98,26.04,28.04,6.36,8.94]]
        # Native Blender flames and hearth logs remain in this preview.
        cut(ob,boxes)
        ob.location+=Vector((30 if code.startswith('D0') else 48,43,19))
        if code in ('U10','U11','U12') or (ob.type=='LIGHT' and local_x<-8):
            clone=ob.copy();clone.name='Practice · '+ob.name
            c.objects.link(clone);clone.location.x-=18

print('Importing north range, folded terrain, canopy and lake',flush=True)
ranges=collection('09   Highlands, lake and north wing masonry')
initial=set(scene.objects)
bpy.ops.import_scene.gltf(filepath=str(stage/'details.glb'),import_shading='NORMALS')
for ob in set(scene.objects)-initial:
    ranges.objects.link(ob)
    for c in list(ob.users_collection):
        if c!=ranges:c.objects.unlink(ob)
    if ob.type!='MESH':continue
    if ob.name.startswith('Range_'):
        key=ob.name.split('_',1)[1]
        material=bpy.data.materials.get('HBP / '+key)
        if material and len(ob.data.materials):ob.data.materials[0]=material

def lamp(c,name,loc,watts,color,r):
    light=bpy.data.lights.new(name,'POINT')
    light.energy=watts;light.color=color;light.shadow_soft_size=r
    o=bpy.data.objects.new(name,light);o.location=loc;c.objects.link(o)

lamp(ranges,'Dormer bounce',(45.4,70.04,27.56),182,(.51,.76,1),.75)
lamp(ranges,'West exit',(7,43,22.7),236,(.45,.68,1),.98)

# Use linear subframes throughout the track, including the physical gears.
def animate(target,columns,first=1):
    count=len(next(iter(columns.values())))
    for key,values in columns.items():
        if values.ndim==1:values=values[:,None]
        setattr(target,key,values[0].tolist() if values.shape[1]>1 else float(values[0][0]))
        target.keyframe_insert(data_path=key,frame=first)
    data=target.animation_data
    curves=data.action.layers[0].strips[0].channelbag(data.action_slot).fcurves
    frame_numbers=np.arange(first,first+count,dtype=np.float32)
    for curve in curves:
        column=columns[curve.data_path]
        if column.ndim==2:column=column[:,curve.array_index]
        values=np.stack([frame_numbers,column],axis=1).astype(np.float32)
        points=curve.keyframe_points
        points.add(count-1);points.foreach_set('co',values.ravel())
        for pt in points:pt.interpolation='LINEAR'
        curve.update()

archive=collection('13   Room of Requirement · Forgotten objects')
bath=collection('14   Bathing hall · Vault and pool')
vessel=collection('15   Gilded vessel · Animated leaves')
deep=collection('16   Depths of the loch')
study=collection('17   West tower · Headmaster’s office')
door=collection('18   Archive · Opening doors and tapestry')
clock=collection('10   Clock tower · Animated drive')
field=collection('11   Stadium · Match-day detail')
# Interior practicals, keyed to the sources in office.js and bath.js.
for x in (-1.977,2.653):
    for y in (-3.72,3.72):
        if x>0. and y>0.:continue
        lamp(study,'Study • hanging candles',(-109.15-x,19.97+y,36.37),184,(1.,.559,.246),.655)
lamp(archive,'Archive • bronze lock',(26.17,41.30,21.52),188,(1.,.50,.19),.43)
lamp(archive,'Archive • cabinet reveal',(25.12,40.58,20.8),39,(.24,.59,.71),.376)
lamp(study,'Study • silver basin',(-107.68,19.55,33.25),36,(.219,.74,.855),.42)
lamp(study,'Study • stair',(-117.86,19.96,36.63),393,(.67,.795,.83),1.17)
lamp(study,'Study • shelves',(-109.14,11.74,37.18),447,(.66,.761,.879),1.29)
lamp(study,'Study • cabinet',(-109.46,17.97,34.34),37,(.525,.79,.832),.54)
lamp(study,'Study • upper window',(-110.,15.44,39.14),638,(.51,.728,.853),1.91)
lamp(study,'Study • writing desk',(-112.33,20.28,34.1),178,(1.,.638,.342),.81)
for x in [-3.23,3.23]:
    for y in [-2.21,2.21]:
        lamp(clock,'C15 • lantern',(-93.1+x,19.97+y,34.33),61,(1,.459,.16),.34)
for y in [-5.77,5.77]:
    lamp(clock,'C15 • dial bounce',(-93.1,19.97+y,34.07),259,(.88,.927,1),1.95)

gallery=sorted((root/'textures/gallery/portrait').glob('*.jpg'))
paintings={}
def material(entry,average):
    if entry['section'] in ('archive','door'):
        # Reuse actual packed paintings as well as the original varnish and grain.
        material=bpy.data.materials.get('HBP / '+entry['slot']) or bpy.data.materials.get(entry['slot'])
        if material:return material
    m=bpy.data.materials.new(entry['name']+' · finish')
    if bpy.app.version<(5,0,0):m.use_nodes=True
    m.diffuse_color=(*average[:3],entry['alpha'])
    n=m.node_tree.nodes;link=m.node_tree.links.new
    bs=n.get('Principled BSDF')
    bs.inputs['Roughness'].default_value=entry['r']
    bs.inputs['Metallic'].default_value=entry['m']
    bs.inputs['Alpha'].default_value=entry['alpha']
    colour=n.new('ShaderNodeVertexColor');colour.layer_name='Colour'
    colour.location=(-575,392)
    link(colour.outputs['Color'],bs.inputs['Base Color'])
    if entry['section']=='study' and entry.get('art') is not None:
        assert gallery and entry['uv'],'Office portrait requires a source and UVs'
        src=gallery[entry['art']%len(gallery)]
        image=bpy.data.images.load(str(src),check_existing=True)
        paintings[image]=src.name
        image.colorspace_settings.name='sRGB'
        uv=n.new('ShaderNodeTexCoord');uv.location=(-1030,191)
        paint=n.new('ShaderNodeTexImage');paint.image=image;paint.location=(-700,291)
        paint.extension='EXTEND';paint.interpolation='Linear'
        link(uv.outputs['UV'],paint.inputs['Vector'])
        link(paint.outputs['Color'],bs.inputs['Base Color'])
        link(paint.outputs['Color'],bs.inputs['Emission Color'])
        bs.inputs['Roughness'].default_value=.558
        bs.inputs['Metallic'].default_value=0.
        bs.inputs['Emission Strength'].default_value=.082
        m.diffuse_color=(.151,.090,.062,1.)
        print('Study portrait',entry['art'],src.name,flush=True)
        return m
    if entry['section'] in ('study','deep'):
        label=entry['name'].lower().split(' • ')[-1].split('/')[-1].strip()
        source=entry.get('emission')
        if source and max(source)>0:
            bs.inputs['Emission Color'].default_value=(*source,1.)
            bs.inputs['Emission Strength'].default_value=entry['glow']
        else:
            link(colour.outputs['Color'],bs.inputs['Emission Color'])
            bs.inputs['Emission Strength'].default_value={
                'light':4.95,'tide':.805,'sky':1.08,'rose':1.01,'amber':1.01,
                'vial':.37,'silvered':.44,'memory':.66,'caseglass':.014,
                'outcrops':.125,'current':.221}.get(label,.058)
        if label in ('oak','wood','walnut','bronze','stone','tide','wine','cup','outcrops'):
            coords=n.new('ShaderNodeTexCoord');coords.location=(-1272,-141)
            scale=n.new('ShaderNodeVectorMath');scale.operation='MULTIPLY';scale.location=(-1037,-141)
            scale.inputs[1].default_value=(1.8,1.8,19.) if label in ('wood','walnut','oak') else (1.,1.,1.)
            link(coords.outputs['Object'],scale.inputs[0])
            noise=n.new('ShaderNodeTexNoise');noise.location=(-795,-155)
            noise.inputs['Scale'].default_value={'outcrops':9.,'stone':5.,'bronze':39.,'tide':4.2,'wine':91.}.get(label,3.2)
            noise.inputs['Detail'].default_value=4.2
            noise.inputs['Distortion'].default_value=.82 if label=='tide' else .26
            link(scale.outputs[0],noise.inputs['Vector'])
            relief=n.new('ShaderNodeBump');relief.location=(-351,-154)
            relief.inputs['Strength'].default_value=.23
            relief.inputs['Distance'].default_value={'tide':.025,'outcrops':.062,'stone':.024,'wine':.0014}.get(label,.005)
            link(noise.outputs['Fac'],relief.inputs['Height'])
            link(relief.outputs['Normal'],bs.inputs['Normal'])
    if entry['section']=='vessel':
        if 'captive light' in entry['slot']:
            bs.inputs['Emission Color'].default_value=(.073,.696,1.,1.)
            glow=bs.inputs['Emission Strength']
            for frame,level in [(4709,.043),(4769,3.37),(4812,3.69),(4880,3.22)]:
                glow.default_value=level
                glow.keyframe_insert('default_value',frame=frame)
        else:
            link(colour.outputs['Color'],bs.inputs['Emission Color'])
            bs.inputs['Emission Strength'].default_value=.52 if 'nacre' in entry['slot'] else .24
    if entry['section']=='bath':
        key=entry['name'].split(' / ')[-1]
        # The static preview uses a rippled copper bath and colour sampled at each
        # vertex. Flow, caustics and reflections animate only in the movie pass.
        scale={'plunge':.29,'ashlar':.044,'alabaster':.114,'brass':.118,
               'leaded glass':1.28,'waxlight':4.9,'linen':.088,'flow':.47}.get(key,.0)
        link(colour.outputs['Color'],bs.inputs['Emission Color'])
        bs.inputs['Emission Strength'].default_value=scale
        if key in ('plunge','ashlar','alabaster','brass','linen','flow'):
            uv=n.new('ShaderNodeTexCoord');uv.location=(-997,-164)
            noise=n.new('ShaderNodeTexNoise');noise.location=(-798,-145)
            noise.inputs['Scale'].default_value={'plunge':6.7,'flow':22.,'alabaster':.98,'brass':24.}.get(key,8.)
            noise.inputs['Detail'].default_value=4.
            link(uv.outputs['Object'],noise.inputs['Vector'])
            relief=n.new('ShaderNodeBump');relief.location=(-322,-102)
            relief.inputs['Strength'].default_value=.27
            relief.inputs['Distance'].default_value=.024 if key=='plunge' else .005
            link(noise.outputs['Fac'],relief.inputs['Height'])
            link(relief.outputs['Normal'],bs.inputs['Normal'])
    if entry['s']:
        a=n.new('ShaderNodeAttribute');a.attribute_name='Finish'
        a.location=(-782,91)
        split=n.new('ShaderNodeSeparateXYZ');split.location=(-545,65)
        link(a.outputs['Vector'],split.inputs[0])
        link(split.outputs[0],bs.inputs['Roughness'])
        link(split.outputs[1],bs.inputs['Metallic'])
        lit=n.new('ShaderNodeMath');lit.operation='GREATER_THAN';lit.inputs[1].default_value=1.75
        lit.location=(-370,-164);link(split.outputs[2],lit.inputs[0])
        bs.inputs['Emission Color'].default_value=(3.8,1.71,.4,1)
        link(lit.outputs[0],bs.inputs['Emission Strength'])
    return m

raw=(stage/'components.bin').read_bytes()
size=struct.unpack_from('<I',raw,0)[0]
payload=json.loads(raw[4:4+size])
assert payload['fps']==60 and payload['sampleCount']==len(frames)
components=payload['records']
for i,(position,watts,colour) in enumerate(payload['westLights']):
    lamp(bath,'Bath • leadlight and sconce %02d'%i,position,watts,colour,.94 if watts>300 else .4)
sections={'door':door,'study':study,'deep':deep,'vessel':vessel,'bath':bath,'archive':archive,'clock':clock,'pitch':field}
def arr(buffer,kind='<f4'):
    offset,number=buffer
    return np.frombuffer(raw,dtype=kind,offset=4+size+offset,count=number)

for detail in components:
    verts=arr(detail['p'])
    normal=arr(detail['n'])
    colours=arr(detail['c'])
    ix=arr(detail['ix'],'<i4')
    g=bpy.data.meshes.new(detail['name'])
    g.vertices.add(len(verts)//3);g.vertices.foreach_set('co',verts)
    g.loops.add(len(ix));g.loops.foreach_set('vertex_index',ix)
    g.polygons.add(len(ix)//3);g.polygons.foreach_set('loop_start',np.arange(0,len(ix),3,dtype=np.int32))
    g.update(calc_edges=True)
    g.polygons.foreach_set('use_smooth',np.ones(len(ix)//3,dtype=bool))
    attr=g.color_attributes.new(name='Colour',type='FLOAT_COLOR',domain='POINT')
    attr.data.foreach_set('color',colours)
    if detail.get('uv'):
        uv=g.uv_layers.new(name='Masonry_m')
        uv.data.foreach_set('uv',arr(detail['uv']).reshape(-1,2)[ix].ravel())
    if detail['s']:
        spec=g.attributes.new('Finish','FLOAT_VECTOR','POINT')
        spec.data.foreach_set('vector',arr(detail['s']))
    g.normals_split_custom_set_from_vertices(normal.reshape(-1,3))
    shade=material(detail,colours.reshape(-1,4).mean(axis=0))
    g.materials.append(shade)
    if detail['name']!='Windrow blades' and detail['section'] in ('pitch','clock','bath'):
        # Keep the solid viewport readable without sacrificing the point colours.
        colours8=np.round(np.clip(colours,0,1)*255).astype(np.uint8).view(np.uint32)
        colour_ids=colours8[ix[::3]]
        values,indices=np.unique(colour_ids,return_inverse=True)
        if 1<len(values)<40:
            for j,rgba in enumerate(values.view(np.uint8).reshape(-1,4)/255.):
                slot=shade if j==0 else shade.copy()
                if j:g.materials.append(slot)
                slot.diffuse_color=tuple(rgba)
            g.polygons.foreach_set('material_index',indices.astype(np.int32))
    ob=bpy.data.objects.new(detail['name'],g)
    sections[detail['section']].objects.link(ob)
    ob.location=detail['where']
    if detail['alpha']<.5:ob.display_type='WIRE'
    if detail.get('motion'):
        motion=arr(detail['motion']).reshape(-1,7)
        ob.rotation_mode='QUATERNION'
        animate(ob,{'location':motion[:,:3],'rotation_quaternion':motion[:,3:]},first=detail['first'])
    if detail['key']:
        spin=np.zeros((7200,3),np.float32);spin[:,1]=arr(detail['key'])
        animate(ob,{'rotation_euler':spin})
    print('Detail',ob.name,len(g.polygons),flush=True)

def pose(f):
    p=Vector(f['p']);z=(p-Vector(f['at'])).normalized()
    x=Vector((0,0,1)).cross(z).normalized()
    q=Matrix((x,z.cross(x),z)).transposed().to_quaternion()
    return q @ Quaternion((0,0,1),math.radians(f.get('roll',0)))

move=collection('12   Flight · 60 fps')
camera=bpy.data.cameras.new('Flight · 36 mm horizontal gate')
camera.sensor_fit='HORIZONTAL';camera.sensor_width=36;camera.clip_end=6800
eye=bpy.data.objects.new('Flight • 120s one take',camera);move.objects.link(eye)
eye.rotation_mode='QUATERNION';camera.passepartout_alpha=1
rotations=[]
for f in frames:
    q=pose(f)
    if rotations and q.dot(rotations[-1])<0:q.negate()
    rotations.append(q)
animate(eye,{'location':np.asarray([f['p'] for f in frames]),'rotation_quaternion':np.asarray(rotations)})
clip=near_planes(np.asarray([f['p'] for f in frames]))
animate(camera,{'lens':np.asarray([f['lens'] for f in frames]),'clip_start':clip})

scene.camera=eye;scene.use_preview_range=False
scene.frame_start=1;scene.frame_end=7200;scene.frame_step=1
r=scene.render
r.fps=60;r.fps_base=1;r.resolution_x=3840;r.resolution_y=2160;r.resolution_percentage=100
r.pixel_aspect_x=r.pixel_aspect_y=1;r.filepath='//preview/Flight_';r.image_settings.file_format='PNG'
r.use_border=False
poses=np.asarray([f['p'] for f in frames])
for label,point in [
    ('黑湖 · 水下',frames[0]['p']),('跃出水面',frames[271]['p']),('南庭院',[-29,-52,4]),('大礼堂',[-50,-37,2]),
    ('魔法天顶',[-65.,-36.8,1.8]),('石桥',[6,-21,2]),('观测塔 · 下层',[45,17.6,64]),('观测塔 · 上层',[46,20.8,67.5]),
    ('五床宿舍',[46,70,26]),('壁炉休息室',[47,58,26]),('旋转楼梯',[48,44,26]),
    ('魔药教室',[63,43,21]),('七楼双扇门',[41.2,43.0,21.0]),('有求必应屋',[33,43,21]),('消失柜',[28.55,43.07,21.26]),('咒语练习室',[15,43,21]),
    ('级长浴室',[4.68,43.0,21.72]),('金蛋',[.12,42.84,21.82]),('钟楼',[-93.1,19.97,33.7]),('校长室',[-104.89,19.97,34]),('球场西环',[-355.3,255,28.86]),('球场东环',[-212.7,255,28.86]),
    ('俯瞰城堡',[-7,45,135]),('归湖',frames[-1]['p'])]:
    frame=int(np.linalg.norm(poses-point,axis=1).argmin())+1
    scene.timeline_markers.new(label,frame=frame)

scene.frame_set(1);bpy.ops.object.select_all(action='DESELECT')
bpy.context.view_layer.objects.active=eye
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            sp=area.spaces.active;sp.use_local_camera=False
            sp.clip_start=.045;sp.clip_end=6800
            sp.overlay.show_overlays=False;sp.shading.type='SOLID';sp.shading.color_type='MATERIAL'
            sp.region_3d.view_perspective='CAMERA'
note=bpy.data.texts.new('00 机位预览说明')
note.write('两分钟连续机位｜1–7200 帧，60 fps，3840 × 2160。\n'
           '时间轴标记可定位各房间。相机画幅按 36 mm 水平感光面计算，位移、四元数及焦距逐帧记录。\n'
           '大礼堂保留实木封顶及描金椽架。请用渲染视图或 Cycles 查看屋脊下方局部流动的云纹。\n本文件用于空间布局和机位复核。钟楼机械已绑定，校长室肖像已内嵌，湖床与水草为静态几何，湖面取首帧，七楼双扇门逐帧开启，浴池金蛋在入镜段启闭，池面为静态水纹，壁炉保留源文件火焰，消失柜保留闭合状态。\n'
           '成片中的水纹、织物随风、水下浑浊度、雾气、粒子、灯光时序与摄影后期由 Three.js 渲染器计算。\n')
for im in bpy.data.images:
    if im.type not in ('RENDER_RESULT','COMPOSITING') and im.source=='FILE':
        if not im.packed_file:im.pack()
        im.filepath='//textures/gallery/portrait/'+paintings[im] if im in paintings else '//textures/'+Path(im.filepath).name
scene.frame_set(1)
print('Saving',len(scene.objects),'objects',len(bpy.data.images),'images',flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(stage/'Flight-Layout.blend'),compress=True,relative_remap=False)
print('Layout completed',flush=True)
