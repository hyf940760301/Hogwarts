"""Static model placement variant. Writes only to ../studies, leaves main file intact."""
from pathlib import Path
import sys,bpy
sys.dont_write_bytecode=True
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src))
import watchers
base=src.parent
if not bpy.app.background or Path(bpy.data.filepath).resolve()!=(base/'HBP_Study.blend').resolve():
    raise RuntimeError('Run with blender -b HBP_Study.blend -P source/layout.py')
test='test' in sys.argv
s=bpy.context.scene
s.name='Watchers • Visibility study'
watchers.AIM=(-5,-3,41)
watchers.LENS=29.
stage=watchers.add_watchers(s)
# Offset guards away from the highest spires to retain sky in the negative space.
for o in stage.objects:
    if o.name.startswith('W03'):o.location.x-=6.42;o.location.z+=2.87
    if o.name.startswith('W04'):o.location.x-=2.35;o.location.z+=3.52
    if o.name.startswith('W05'):o.location.z+=2.12
    if o.name.startswith('W06'):o.location.x+=6.4;o.location.z+=3.4
    if o.name.startswith('W07'):o.location.x+=15.2;o.location.z+=10.2
    if o.name.startswith('W02'):o.location.z+=1.24
    if o.type=='LIGHT':o.data.energy*=1.45

s.camera.name='W   Lake perimeter'
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=97
s.render.resolution_percentage=100
s.render.resolution_x,s.render.resolution_y=((800,450) if test else (1664,936))
s.cycles.samples=2 if test else 10
s.cycles.transparent_max_bounces=9
s.world.node_tree.nodes['Background'].inputs[1].default_value=.243
for o in s.objects:
    if o.name.startswith('Q08'):o.hide_render=True;o.hide_viewport=True
    if o.type=='LIGHT':
        if o.name.startswith('Highlands'):o.data.color=(.86,.82,.74);o.data.energy=2.67
        if o.name.startswith('Loch'):o.data.energy=52000
s.view_settings.exposure=.22
s.camera['layout_note']='Still silhouette study. The buildings reference the sixth film. Seven detached collection instances.'
for area in (a for sc in bpy.data.screens for a in sc.areas if a.type=='VIEW_3D'):
    sp=area.spaces.active;sp.camera=s.camera;sp.region_3d.view_perspective='CAMERA'
out=base/'studies';out.mkdir(exist_ok=True)
if test:
    s.render.filepath=str(base.parent.parent/'work/v2/placement.jpg')
else:
    bpy.context.preferences.filepaths.save_version=0
    s.render.filepath='//Perimeter.jpg'
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'Perimeter.blend'),compress=True)
bpy.ops.render.render(write_still=True)
