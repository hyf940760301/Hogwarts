"""Reference-gate, bare timber and neutral-light proofs. Never overwrites the .blend."""
from pathlib import Path
import sys,bpy
from mathutils import Vector
s=bpy.context.scene
base=Path(__file__).resolve().parent.parent
out=base/'studies'
out.mkdir(exist_ok=True)
s.render.resolution_percentage=100
s.render.resolution_x=1280;s.render.resolution_y=720
s.render.image_settings.file_format='JPEG'
s.render.image_settings.quality=96
s.cycles.samples=5
selected=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def plate(id,name):
    if selected and name not in selected:return
    s.camera=next(o for o in s.objects if o.get('station')==id)
    if name.endswith('gate'):
        p,q,l=((47,21.63,67.6),(42.69,17.51,68.55),16) if id=='04' else ((-123,-368,39),(-3,0,22),36)
        s.camera.location=p;s.camera.rotation_euler=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler()
        s.camera.data.lens=l
    s.render.filepath=str(out/(name+'.jpg'))
    bpy.ops.render.render(write_still=True)
plate('04','04-gate')
plate('01','01-gate')
for o in s.objects:
    if o.name.startswith('Q08'):o.hide_render=True
plate('17','17-timber')
# Neutral greyscale environment and white sources. Keep physical base colours.
s.render.use_compositing=False
s.view_settings.look='None';s.view_settings.exposure=.43
for o in s.objects:
    if o.type=='LIGHT':
        o.data.color=(1.,1.,1.)
        if o.data.type=='SUN':o.data.energy*=.24
s.world=bpy.data.worlds.new('Neutral sky • diffuse');s.world.use_nodes=True
b=s.world.node_tree.nodes.get('Background')
b.inputs[0].default_value=(.58,.58,.58,1);b.inputs[1].default_value=1.
for m in bpy.data.materials:
    if not m.use_nodes:continue
    n=m.node_tree.nodes
    sh=n.get('Principled BSDF');dest=n.get('Material Output')
    if sh and dest:m.node_tree.links.new(sh.outputs[0],dest.inputs[0])
    if sh and m.name.endswith(('flame','starlight','stained','ruby','azure','amber','skyvault')):
        sh.inputs['Emission Strength'].default_value=0.
plate('11','11-neutral')
plate('06','06-neutral')
