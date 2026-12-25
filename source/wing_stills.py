"""Render eight views from School.blend. Does not modify the open project."""
import bpy,json,sys
from pathlib import Path
root=Path(__file__).resolve().parent.parent
s=bpy.context.scene
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=94
s.cycles.samples=10;s.cycles.adaptive_threshold=.08
s.render.resolution_x=1440;s.render.resolution_y=810
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for name,*_ in json.loads((root/'assets/wing.json').read_text())['shots']:
    if args and name not in args:continue
    changed=name=='Practice'
    for o in s.objects:
        if o.name[:3] in ['U13','U14','U15','U16','U17','U18','U19']:o.hide_render=changed
    bpy.data.collections['D   Practice layout'].hide_render=not changed
    s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.data.name==name)
    s.render.filepath=str(root/'studies'/(name+'.jpg'))
    bpy.ops.render.render(write_still=True)
