"""Render fixed-point, 2:1 panoramas from a saved V2 study. No changes are saved to the blend.

All stations by default. Select stations via e.g. -- 02 04 after the script name.
The renderer and the viewer share positions and headings in scout/panorama.views.json.
"""
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector

base = Path(__file__).resolve().parent.parent
views = json.loads((base / 'scout/panorama.views.json').read_text(encoding='utf8'))
selected = {k.zfill(2) for k in sys.argv[sys.argv.index('--')+1:]} if '--' in sys.argv else set()
unknown = selected - {view['file'][:2] for view in views}
if unknown:
    raise ValueError(f'Unknown panorama station(s) {sorted(unknown)}')

s = bpy.context.scene
s.render.engine = 'CYCLES'
s.cycles.samples = 5
s.cycles.use_denoising = True
s.render.use_compositing = False
s.render.use_sequencer = False
s.render.use_border = False
s.render.image_settings.file_format = 'JPEG'
s.render.image_settings.quality = 96
s.render.resolution_percentage = 100
s.render.resolution_x = 2560
s.render.resolution_y = 1280
s.render.pixel_aspect_x = s.render.pixel_aspect_y = 1
s.render.use_file_extension = True
camera = bpy.data.cameras.new('HBP 02 • 360°')
camera.type = 'PANO'
camera.panorama_type = 'EQUIRECTANGULAR'
camera.clip_start, camera.clip_end = .045, 8000
ob = bpy.data.objects.new(camera.name, camera)
s.collection.objects.link(ob)
s.camera = ob
dest = base / 'panorama'
dest.mkdir(exist_ok=True)
for station in views:
    label = station['file']
    if selected and label[:2] not in selected:
        continue
    heading = Vector(station['forward'])
    if abs(heading.z) > 1e-6 or heading.length < 1e-5:
        raise ValueError(f'Expected a horizontal heading at {label}')
    ob.location = station['eye']
    ob.rotation_euler = heading.to_track_quat('-Z', 'Y').to_euler()
    s.render.filepath = str(dest / (label + '.jpg'))
    print(f'360° {label} | {tuple(ob.location)} | 2560 × 1280', flush=True)
    bpy.ops.render.render(write_still=True)
