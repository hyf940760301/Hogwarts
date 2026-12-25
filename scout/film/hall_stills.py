"""Render the animated Great Hall at the survey stations and at the vault reveal."""
import bpy, json, sys, time
from mathutils import Vector
from pathlib import Path
dest=Path.cwd()/'hall_stills'
dest.mkdir(exist_ok=True)
root=Path(sys.argv[sys.argv.index('--')+1]).resolve()
views=json.loads((root/'scout/panorama.views.json').read_text(encoding='utf8'))
s=bpy.context.scene
assert s.get('hall_closed_oak_soffit_04')
s.frame_set(round((394/24)*s.render.fps/s.render.fps_base)+1)
r=s.render
r.engine='CYCLES';r.use_border=False;r.use_sequencer=False
r.image_settings.file_format='JPEG';r.image_settings.quality=97
r.resolution_percentage=100;r.pixel_aspect_x=r.pixel_aspect_y=1
r.use_file_extension=True;r.use_persistent_data=True
s.cycles.use_denoising=True;s.cycles.max_bounces=4;s.cycles.diffuse_bounces=2
s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.055
s.cycles.sample_clamp_indirect=7.
s.view_settings.exposure=-.135
for n in s.compositing_node_group.nodes:
    if n.type=='GLARE':
        n.inputs['Threshold'].default_value=1.75
        n.inputs['Strength'].default_value=.235
        n.inputs['Size'].default_value=.415
        n.inputs['Quality'].default_value='High'
def new_cam(name,p,d):
    c=bpy.data.cameras.new(name)
    c.sensor_fit='HORIZONTAL';c.sensor_width=36
    c.clip_start=.045;c.clip_end=8000
    o=bpy.data.objects.new(name,c);s.collection.objects.link(o)
    o.location=p;o.rotation_euler=Vector(d).to_track_quat('-Z','Y').to_euler()
    return o
v=next(v for v in views if v['file']=='03_Hall')
pano=new_cam('HBP 04 • 360°',v['eye'],v['forward'])
pano.data.type='PANO';pano.data.panorama_type='EQUIRECTANGULAR'
eye=(-55.93,-37,1.64);target=(-63.32,-37,19.84)
vault=new_cam('21 • Vault',eye,Vector(target)-Vector(eye))
vault.data.lens=16.5
stations={i:next(o for o in s.objects if o.type=='CAMERA' and o.get('station')==i) for i in ('06','07','12')}
stations.update({'03_Hall':pano,'21':vault})
picks=sys.argv[sys.argv.index('--')+2:]
for name,w,h,samples in [('03_Hall',2560,1280,5),('06',1664,936,8),('07',1280,720,6),('12',1280,720,6),('21',1664,936,7)]:
    if picks and name not in picks:continue
    start=time.monotonic()
    r.use_compositing=name!='03_Hall'
    s.camera=stations[name]
    s.cycles.samples=samples
    r.resolution_x=w;r.resolution_y=h
    r.filepath=str(dest/(name+'.jpg'))
    print('Rendering',name,tuple(s.camera.location),s.camera.data.lens,w,h,flush=True)
    bpy.ops.render.render(write_still=True)
    print('Saved',name,time.monotonic()-start,flush=True)
