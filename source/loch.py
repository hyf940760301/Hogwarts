"""2.39:1 landscape lighting study with additional render-time silhouette refinement."""
from pathlib import Path
import bpy,sys,math
from mathutils import Vector
base=Path(__file__).resolve().parent.parent
test='test' in sys.argv
s=bpy.context.scene
out=base/'studies'
out.mkdir(exist_ok=True)
# No changes to the saved survey camera, topology or PBR source material.
s.name='Loch • Late storm'
s.world.cycles.sampling_method='MANUAL'
s.world.cycles.sample_map_resolution=512
for o in s.objects:
    if o.name.startswith('T02'):
        mod=o.modifiers.new('Silhouette softening','SUBSURF')
        mod.levels=0;mod.render_levels=1;mod.subdivision_type='CATMULL_CLARK'
        mod.boundary_smooth='PRESERVE_CORNERS'
        mask=o.vertex_groups.new(name='Remote highlands')
        mask.add([v.index for v in o.data.vertices if v.co.length>885.],1.,'REPLACE')
        tex=bpy.data.textures.new('Distant scree',type='CLOUDS');tex.noise_scale=59.;tex.noise_depth=4
        mod=o.modifiers.new('Broken crest','DISPLACE');mod.texture=tex;mod.direction='Z'
        mod.strength=42.;mod.vertex_group=mask.name;mod.show_viewport=False
    if o.name.startswith(('T04','T05')):
        tex=bpy.data.textures.new('Crag',type='CLOUDS');tex.noise_scale=.761;tex.noise_depth=3
        mod=o.modifiers.new('Chipped stone','DISPLACE');mod.texture=tex;mod.strength=.36
        mod.show_viewport=False
    if o.type=='LIGHT':
        if o.name.startswith('Highlands'):
            o.data.energy=4.82;o.data.angle=.082;o.data.color=(1,.757,.505)
            o.rotation_euler=Vector((180,22,-53)).to_track_quat('-Z','Y').to_euler()
        if o.name.startswith('Cloud'):o.data.energy=1.12;o.data.color=(.53,.72,.87)
        if o.name.startswith('Loch'):o.data.energy=60372;o.data.color=(.63,.76,.91)
    if o.name.startswith('Q08'):o.hide_viewport=True;o.hide_render=True
N=s.world.node_tree.nodes;L=s.world.node_tree.links.new
n=N.get('Mapping');n.inputs['Rotation'].default_value=(-.103,.052,-2.13)
# Large, irregular breaks in the overcast. The actual HDR image stays connected.
def node(k,x,y):
    n=N.new('ShaderNode'+k);n.location=(x,y);return n
p=node('VectorMath',-1140,-482);p.operation='MULTIPLY';p.inputs[1].default_value=(1.1,1.1,3.6)
L(N.get('Texture Coordinate').outputs['Generated'],p.inputs[0])
g=node('TexNoise',-897,-413);g.inputs['Scale'].default_value=3.63;g.inputs['Detail'].default_value=6.3;g.inputs['Roughness'].default_value=.62
L(p.outputs[0],g.inputs[0])
t=node('ValToRGB',-616,-392);e=t.color_ramp.elements
e[0].position=.355;e[0].color=(.113,.192,.226,1)
e[1].position=.674;e[1].color=(1.21,1.19,1.11,1);L(g.outputs[0],t.inputs[0])
m=node('MixRGB',-178,-114);m.blend_type='MULTIPLY';m.inputs[0].default_value=.76
bg=N.get('Background');bg.location=(133,45)
L(bg.inputs[0].links[0].from_socket,m.inputs[1]);L(t.outputs[0],m.inputs[2]);L(m.outputs[0],bg.inputs[0])
bg.inputs[1].default_value=.335
s.view_settings.exposure=.31
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=97
s.render.resolution_x,s.render.resolution_y=(936,392) if test else (2292,960)
s.render.resolution_percentage=100
s.cycles.samples=2 if test else 9
s.cycles.max_bounces=4
s.cycles.diffuse_bounces=2
cam=bpy.data.objects.new('Loch • anamorphic crop',bpy.data.cameras.new('Loch • 36 mm gate'))
s.collection.objects.link(cam);s.camera=cam
cam.data.sensor_fit='HORIZONTAL';cam.data.sensor_width=36;cam.data.clip_end=8000.
def frame(id,p,t,l):
    cam.location=p;cam.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=l;cam.data.dof.focus_distance=(Vector(t)-Vector(p)).length
    s.render.filepath=str((base.parent.parent/'work/v2'/('loch'+id+'.jpg')) if test else out/'Loch.jpg')
    if not test and 'save' in sys.argv:
        bpy.context.preferences.filepaths.save_version=0
        s.render.filepath='//Loch.jpg'
        bpy.ops.wm.save_as_mainfile(filepath=str(out/'Loch.blend'),compress=True,relative_remap=False)
    bpy.ops.render.render(write_still=True)
if test:
    frame('2',(-99,-257,-15),(-4,-2,36),28)
    frame('3',(47,-294,2),(2,0,35),32)
frame('1',(48,-305,-10),(-4,0,34),31)
