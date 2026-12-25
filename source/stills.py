"""Batch-render the same survey stations used by the desktop scout."""
from pathlib import Path
import sys,bpy
base=Path(__file__).resolve().parent.parent
s=bpy.context.scene
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=95
s.render.resolution_percentage=100
ids=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['01','04','06','10','03','13','05','12','02','07','08','09','11','14','15','16','17','18','19','20']
for i in ids:
    s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.get('station')==i)
    full=i in ('01','04','06','11','17')
    s.cycles.samples=10 if full else 5
    s.render.resolution_x,s.render.resolution_y=(1664,936) if full else (1280,720)
    s.render.filepath=str(base/'review'/(i+'.jpg'))
    bpy.ops.render.render(write_still=True)
