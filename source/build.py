"""Run from Blender background factory startup. See README for invocation."""
import sys, json, math, os
from pathlib import Path
sys.dont_write_bytecode=True
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src))
root=src.parent
import bpy, mathutils
from mathutils import Vector
import kit,tower,castle,hall,terrain
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if '--factory-startup' not in sys.argv or '--background' not in sys.argv:
    raise SystemExit('Build in a fresh background process only. See README.')
test='test' in args
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.name='HBP · Architectural Study 02'
s.unit_settings.system='METRIC'
s.render.engine='CYCLES'
s.cycles.samples=48;s.cycles.max_bounces=5;s.cycles.diffuse_bounces=3;s.cycles.use_denoising=True
s.render.resolution_x=2560;s.render.resolution_y=1440;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.filepath='//review/Frame'
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=.27
names={'Q':'07   Quidditch','A':'02   Astronomy Tower','C':'01   Castle','H':'03   Great Hall','T':'04   Highlands','L':'05   Lighting','V':'06   Scout cameras'}
collections={}
for c,name in names.items():
    col=bpy.data.collections.new(name);s.collection.children.link(col);collections[c]=col
pal=dict(stone='998975',stone2='766b5e',ashlar='b4a38b',trim='cab793',slate='34414b',slate2='45515d',lead='444953',dark='141a1b',glass='273634',lit='ffc477',wood='4a301e',oak='78533a',walnut='60402b',iron='3f4343',bronze='b07940',gold='e4ae59',floor='776c5d',tile='988777',plaster='bfae97',red='802927',green='245b4a',blue='263d68',cloth='68564b',paper='dfd1a8',candle='edd8af',flame='ffcd74',silver='b5a994',wine='520d13',rock='4b4844',rock2='5c5a54',rock3='363838',turf='596044',turf2='666941',turf3='494c31',pine='24382e',pine2='354232',pine3='41513a',lake='1f4046',hill='36494a',hill2='455756',hill3='5b6964',stained='9fb8c8',ruby='9e3f2d',amber='e19a4e',azure='416ba1',patina='39736a')
import surfaces,look
pal.update(look.TINT)
def mat(k,base=False):return look.material(k,pal,base)
look.light_rig(s,collections['L'])
look.finish(s)
s.render.compositor_device="CPU"
shots=[
('01','湖畔全景','Lakeside',(-136,-363,36),(-1,0,16),39),
('02','高架桥','Viaduct',(26,-162,-8),(1,-12,10),20),
('03','天文塔','Astronomy',(109,-98,76),(47,22,60),29),
('04','观测平台','Observatory',(46.38,20.62,67.72),(42.27,18.26,68.34),13.8),
('05','下层仪器','Lower gallery',(46.4,20.82,63.86),(42.7,17.64,64.32),20),
('06','大礼堂','Great Hall',(-45.06,-37,1.63),(-77,-37,7.3),21),
('07','教授席','High table',(-70.25,-37,1.64),(-78,-37,2.51),24),
('08','船屋','Boathouse',(-43,-183,-11),(-74,-80,-22),39),
('09','校园俯视','Survey',(0,-30,390),(0,-10,0),35),
('10','塔顶回望','Western view',(39.65,17.4,68.36),(-46,-17,46),19),
('11','双环细部','Meridian',(45.71,18.07,68.53),(42.75,17.75,69.37),24),
('12','礼堂反打','Reverse',(-65,-37,1.72),(-42,-37,10.1),17.5),
('13','西南高点','The crag',(-247,-218,126),(-5,-3,21),34),
('14','中庭','Middle court',(49.3,-15.6,1.74),(47,18,25),12),
('15','主塔群','West towers',(-148,-97,58),(-50,-13,42),27),
('16','对岸','East bank',(132,-323,51),(-5,5,22),34),
('17','魁地奇球场','Quidditch',(-389,435,233),(-284,252,14),36),
('18','场内球门','Goal hoops',(-311,236,20.2),(-353,255,23.4),28),
('19','看台回望','Grandstand',(-284,296.74,45.21),(-317,245,23.6),22),
('20','塔内侧阶','Tower stair',(45.19,14.97,67.52),(41.56,17.95,67.33),18)]
cameras={}
for id,title,label,pos,at,lens in shots:
    camera=bpy.data.cameras.new(id+' '+label);cam=bpy.data.objects.new(id+'   '+label,camera)
    camera.sensor_fit='HORIZONTAL';camera.sensor_width=36;camera.lens=lens;camera.clip_start=.05;camera.clip_end=8000
    cam.location=pos;cam.rotation_euler=(Vector(at)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    cam['scout_target']=list(at);cam['station']=id;collections['V'].objects.link(cam);cameras[id]=cam
s.camera=cameras['01']
terrain.build()
if hasattr(castle,'build'):castle.build()
else:castle.hall();castle.keep();castle.viaduct()
tower.build();hall.build();look.vault()
import pitch
pitch.build()
for name,(v,f,ms) in kit.parts.items():
    if name.startswith('Q'):v[:]=[(x-284,y,z) for x,y,z in v]
used=sorted(set(k for verts,faces,m in kit.parts.values() for k in m))
mats={k:mat(k) for k in used}
objs=[]
for k,(v,f,ms) in kit.parts.items():
    if not f:continue
    g=bpy.data.meshes.new(k);g.from_pydata(surfaces.transform(k,v),[],f)
    if g.validate(): print('Cleaned invalid topology',k)
    slots=sorted(set(ms));lut={x:i for i,x in enumerate(slots)}
    for x in slots:g.materials.append(mats[x])
    g.polygons.foreach_set('material_index',[lut[x] for x in ms])
    if k.startswith(('T02','T04','T05')):g.polygons.foreach_set('use_smooth',[True]*len(g.polygons))
    if k.startswith(('A09','A10')):
        for poly in g.polygons:
            if slots[poly.material_index]=='patina' and len(poly.vertices)==4:poly.use_smooth=True
    g.update();surfaces.apply(g,k,slots)
    ob=bpy.data.objects.new(k,g);collections[k[0]].objects.link(ob)
    ob['reference_grade']='interpreted' if k[0] in ('A','H') else 'layout'
    ob['study']='HBP 2009 / 02'
    objs.append((ob,slots))
kit_stats=kit.stats()
print('Scene ready',len(kit_stats),sum(x[2] for x in kit_stats.values()),flush=True)
kit.parts.clear()
for screen in bpy.data.screens:
    for a in screen.areas:
        if a.type=='VIEW_3D':
            sp=a.spaces.active;sp.clip_end=8000;sp.clip_start=.05;sp.overlay.show_overlays=False
            sp.shading.color_type='MATERIAL';sp.shading.show_cavity=True;sp.shading.cavity_type='WORLD';sp.shading.show_object_outline=False
            sp.region_3d.view_distance=240;sp.region_3d.view_location=Vector((0,0,22))
            sp.region_3d.view_rotation=s.camera.rotation_euler.to_quaternion()
            sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=5
if test:
    s.cycles.samples=2;s.render.resolution_x=800;s.render.resolution_y=450
    for id in args[1:]:
        s.camera=cameras[id];s.render.filepath=str(root.parent.parent/'work'/'v2'/('preview'+id+'.png'))
        bpy.ops.render.render(write_still=True)
else:
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'HBP_Study.blend'),compress=True)
    simple={k:mat(k,True) for k in used}
    for ob,slots in objs:
        for j,x in enumerate(slots):ob.data.materials[j]=simple[x]
    data={'version':'02','cameras':[dict(id=i,title=t,label=l,eye=p,at=q,lens=r) for i,t,l,p,q,r in shots],'geometry':kit_stats,'palette':pal}
    (root/'assets'/'survey.json').write_text(json.dumps(data,indent=2,ensure_ascii=False))
    bpy.ops.export_scene.gltf(filepath=str(root/'assets'/'HBP.glb'),export_format='GLB',export_apply=True,export_cameras=True,export_lights=False,export_extras=True,export_texcoords=True,export_animations=False,export_yup=True)
    surfaces.pack_glb(root/'assets'/'HBP.glb')
