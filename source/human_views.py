"""Alternative ground-level compositions for the four wide survey shots. No edits saved."""
import bpy,sys
from mathutils import Vector
from pathlib import Path
s=bpy.context.scene
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=95
s.render.resolution_percentage=100;s.render.resolution_x=1280;s.render.resolution_y=720
s.cycles.samples=6
sets={
 '04':((46.8,21.46,67.63),(42.67,17.83,68.99),28),
 '12':((-73.35,-37,1.655),(-43.3,-37,6.55),32),
 '14':((44.656,-11,1.67),(44.656,12,7.8),28),
 '20':((49.5,26.8,63.98),(49.47,20.08,66.61),28)}
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for key,(p,at,f) in sets.items():
    if args and key not in args:continue
    if key=='20':
        # Local fill proof in the unlit stairwell, confined to this review frame.
        for position,tint,power in [((49.55,24.1,65.83),(1,.57,.29),73),((49.53,21.4,67.16),(.53,.72,1),55)]:
            lamp=bpy.data.lights.new('Stair bounce','POINT')
            obj=bpy.data.objects.new(lamp.name,lamp);s.collection.objects.link(obj)
            obj.location=position;lamp.color=tint;lamp.energy=power;lamp.shadow_soft_size=.61
    c=next(o for o in s.objects if o.get('station')==key)
    c.location=p;c.rotation_euler=(Vector(at)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    c.data.lens=f;s.camera=c
    s.render.filepath=str(Path(__file__).resolve().parent.parent/'studies'/(key+'-eye.jpg'))
    bpy.ops.render.render(write_still=True)
