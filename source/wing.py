"""Student wing. Blender Z-up, 1 unit = 1 m. Rebuild after source/build.py."""
import sys,json,math,random
from pathlib import Path
sys.dont_write_bytecode=True
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src))
root=src.parent
import bpy
from mathutils import Vector
from kit import group,box,beam,cone,cyl,parts,stats
import look,surfaces,house,classes,stairhall,gallery
from math import pi,sin,cos,tau
if '--factory-startup' not in sys.argv or '--background' not in sys.argv:raise SystemExit('Use Blender --background --factory-startup')
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
s=bpy.context.scene
s.name='HBP · Residential and teaching wing'
s.unit_settings.system='METRIC'
s.render.engine='CYCLES'
s.cycles.samples=38;s.cycles.max_bounces=6;s.cycles.diffuse_bounces=4;s.cycles.use_denoising=True
s.render.resolution_x=2304;s.render.resolution_y=1296;s.render.resolution_percentage=100
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=.35
s.world=bpy.data.worlds.new('Overcast');s.world.color=(.088,.11,.14)
look.finish(s)
s.render.compositor_device="CPU"
cols={}
for key,name in [('R','Residence'),('S','Moving stair'),('U','Classrooms'),('D','Practice layout'),('L','Light'),('V','Camera')]:
    c=bpy.data.collections.new(key+'   '+name);cols[key]=c;s.collection.children.link(c)
pal=json.loads((root/'assets/survey.json').read_text())['palette']
look.GLOW.update(ember=.94,tongue=2.85)
pal.update(ember='ed5224',coal='362722',tongue='ffac43',velvet='731f25',oxblood='5b2022',linen='d9c6a3',wool='846454',tassel='b3894e',rug='67312d',rugtrim='af8b59')
warm=(1,.49,.19);cold=(.42,.68,1);fire=(1,.24,.045)
lamps=[]
def light(name,p,w,r=.48,c=warm):
    d=bpy.data.lights.new(name,'POINT');d.energy=w;d.color=c;d.shadow_soft_size=r
    o=bpy.data.objects.new("Lamp / "+name,d);o.location=p;cols['L'].objects.link(o)
    lamps.append([p,w,c])
light('Desk',(3.79,15,6.95),58,.3)
light('Hearth',(-5.66,15,6.19),291,.43,fire)
for x in [-3.41,3.8]:light('Reading', (x,15,8.48),340)
for x,y in [(-5.8,10.65),(-5.8,19.35),(5.8,15)]:light('Leaded light',(x,y,8.32),305,.96,cold)
for x in [-1.36,1.36]:light("North",(x,31.14,7.95),255,.92,cold)
light("Bedside",(-1.274,30.853,6.67),38,.19)
for x in [-3.94,3.94]:
    for y in [25.02,29.06]:light("Bedside",(x,y,6.67),61,.23)
light("Dome",(0,27.04,8.36),378,.6)
for i in [-1,1]:
    for x in [10.2,16,21.8]:light('Chandelier',(i*x,0,3.73),276,.44)
    for x in [9.63,13.88,18.13,22.38]:
        light('Lead glass',(i*x,6.97,4.1),340,.98,cold)
        light('Bounce',(i*x,-6.86,4.),136,.78,cold)
    light('Lectern',(i*22.41,-1.8,3.1),180,.46)
light('Open stair',(1,-2.18,8.8),1080,1.6,cold)
light('Stair upper',(-3.25,4.4,7.83),535,.61)
light('Lantern',(0,-5.86,3.2),410,.48)
for x in [-4.8,4.8]:
    light('Side lamp',(x,-1.26,3.32),265,.52)
    light('Portraits',(x,1.6,10.25),410,.6)
light('Oculus',(0,1.5,15),1420,1.9,cold)
def practice():
    # Furniture in the second state of the Room of Requirement.
    group('D01_Constellation_inlay')
    for x in (-12,-16,-20):
        for y in (-2.85,2.85):
            for r,m in [(1.37,'bronze'),(1.29,'gold'),(.7,'bronze')]:
                pts=[(x+r*sin(i*pi/24),y+r*cos(i*pi/24),.047) for i in range(49)]
                for a,b in zip(pts,pts[1:]):beam(a,b,.012,m,5)
            for i in range(7):
                def f(k):return (x+1.23*sin(k*tau/7),y+1.23*cos(k*tau/7),.046)
                beam(f(i),f(i+3),.009,'gold',5)
                cyl(f(i),.048,.019,'silver',8)
    group('D02_Spell_armatures')
    for x in (-12,-16,-20):
        for sign in [-1,1]:
            y=sign*5.42
            cyl((x,y,.1),.52,.14,'wood',20);cyl((x,y,.2),.39,.064,'bronze',20)
            cyl((x,y,1.1),.095,1.85,'oak')
            beam((x-.84,y,1.68),(x+.84,y,1.68),.066,'walnut',10)
            for a in [-1,1]:
                beam((x,y,.75),(x+a*.37,y,.18),.052,'iron')
                for u in (.54,.73,.81):beam((x+a*u,y,1.68),(x+a*(u+.044),y,1.68),.091,'bronze')
            for z,r,t,h,m in [(.99,.21,.36,.49,'cloth'),(1.42,.36,.48,.37,'red'),(1.68,.48,.33,.16,'cloth'),(1.96,.165,.202,.35,'walnut'),(2.19,.19,.03,.15,'bronze')]:
                cone((x,y,z),r,t,h,m,14)
            for z in [1.16,1.28,1.57,1.74]:
                cyl((x,y,z),.355 if z<1.32 else .46,.042,'gold')
            for j,r in enumerate([.326,.27,.21,.156,.1,.057]):
                d=y-sign*(.433+j*.027)
                beam((x,d,1.43),(x,d-.042*sign,1.43),r,['iron','bronze','wine','paper','red','stained'][j],32)
    group('D03_Star_lectern')
    for x,y in [(-23.3,0),(-9.34,-4.83),(-9.34,4.83)]:
        for z,r,t,h,m in [(.13,.6,.53,.18,'stone2'),(.29,.47,.3,.15,'trim'),(.71,.3,.26,.72,'stone'),(1.11,.3,.53,.13,'bronze'),(1.21,.54,.51,.09,'trim')]:cone((x,y,z),r,t,h,m,10)
        for r in [.16,.36,.48]:
            pts=[(x,y+r*sin(i*pi/20),1.81+r*cos(i*pi/20)) for i in range(41)]
            for a,b in zip(pts,pts[1:]):beam(a,b,.019,'gold',6)
        for a in range(8):
            u,v=sin(a*pi/4),cos(a*pi/4)
            beam((x,y,1.81),(x,y+.48*u,1.81+.48*v),.012,'bronze',5)
            cyl((x,y+.36*u,1.81+.36*v),.043,.052,'azure',8)
        cyl((x,y,1.81),.08,.12,'stained',12)
house.build();classes.build();stairhall.build();practice()
m=parts['R09_Wingbacks'][2]
pal.update(moss='365046')
m[:]=[dict(wine='oxblood',red='velvet',green='moss').get(k,k) for k in m]
used=sorted(set(k for _,__,ms in parts.values() for k in ms))
mats={k:gallery.paint(k) if k.startswith("oil_") else look.material(k,pal) for k in used}
objs=[]
for k,(v,f,ms) in parts.items():
    if not f:continue
    g=bpy.data.meshes.new(k);g.from_pydata(v,[],f);g.validate()
    slots=sorted(set(ms));lut={x:i for i,x in enumerate(slots)}
    for x in slots:g.materials.append(mats[x])
    g.polygons.foreach_set('material_index',[lut[x] for x in ms]);g.update()
    surfaces.apply(g,k,slots)
    gallery.map_canvases(g,slots)
    if k.startswith('S10'):
        for f in g.polygons:
            if f.index<4*96*10:f.use_smooth=True
    if k.startswith(('R13','R14','U05','U04','U07','U15','R08','R09')):
        for poly in g.polygons:
            m=slots[poly.material_index]
            if m in ('velvet','oxblood','wool','tassel','linen','moss','ember','tongue') or (m in ('walnut','bronze','iron','glass','patina') and len(poly.vertices)==4 and abs(poly.normal.z)<.78 and poly.area<.032):
                poly.use_smooth=True
    ob=bpy.data.objects.new(k,g);cols[k[0]].objects.link(ob);objs.append((ob,slots))
shots=[
 ('Dorm','宿舍',(.12,22.79,7.03),(-.16,28.6,6.76),25),
 ('Bed','床头近景',(-.42,26.52,7.03),(2.65,29.25,6.55),33),
 ('Hearth','壁炉休息室',(-.12,15.2,7.03),(-5.81,15.16,6.9),25),
 ('Stairs','旋转楼梯',(1,-6.42,1.65),(-1.79,2.35,4.92),22),
 ('Potions','魔药教室',(9.36,-.79,1.63),(20.78,.44,1.53),28),
 ('Bench','魔药工作台',(13.72,.43,1.63),(14.94,1.93,1.01),34),
 ('Archive','有求必应屋',(-8.6,.16,1.63),(-20,-1.77,1.85),25),
 ('Practice','咒语练习室',(-9.5,-.4,1.63),(-20.1,3.45,1.4),25)]
cams={}
for name,title,p,at,lens in shots:
    g=bpy.data.cameras.new(name);g.lens=lens;g.sensor_fit='HORIZONTAL';g.clip_start=.045
    o=bpy.data.objects.new(name,g);o.location=p;o.rotation_euler=(Vector(at)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    cols['V'].objects.link(o);cams[name]=o
s.camera=cams['Hearth']
for screen in bpy.data.screens:
    for a in screen.areas:
        if a.type=='VIEW_3D':
            sp=a.spaces.active;sp.clip_start=.04;sp.overlay.show_overlays=False;sp.shading.color_type='MATERIAL'
            sp.region_3d.view_perspective='CAMERA'
out=root/'assets'
(out/'wing.json').write_text(json.dumps(dict(shots=shots,lights=lamps,groups=stats()),ensure_ascii=False,indent=2))
print('Teaching wing',len(objs),'groups,',sum(x[-1] for x in stats().values()),'triangles',flush=True)
cols['D'].hide_viewport=True;cols['D'].hide_render=True
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(root/'School.blend'),compress=True)
cols['D'].hide_viewport=False;cols['D'].hide_render=False
simple={k:mats[k] if k.startswith("oil_") else look.material(k,pal,True) for k in used}
for ob,slots in objs:
    for j,x in enumerate(slots):ob.data.materials[j]=simple[x]
import wing_ao
wing_ao.bake(objs,refine=True)
bpy.ops.export_scene.gltf(export_vertex_color='ACTIVE',export_all_vertex_colors=False,filepath=str(out/'School.glb'),export_format='GLB',export_apply=True,export_cameras=True,export_lights=False,export_extras=True,export_texcoords=True,export_animations=False,export_yup=True)
surfaces.pack_glb(out/'School.glb')
