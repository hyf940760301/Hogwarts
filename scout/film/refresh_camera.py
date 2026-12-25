"""Replace the active 7200-frame layout camera track without rebuilding meshes.

Usage in Blender 5.3
  blender -b Flight-Layout.blend --python-exit-code 1 -P refresh_camera.py -- TRACK NEW_FILE.blend

The destination must be a new file. This tool never changes HBP_Study.blend,
School.blend or the currently open layout.
"""
import bpy
import json
import math
import sys
from pathlib import Path
import numpy as np
from mathutils import Vector, Matrix, Quaternion

def near_planes(positions):
    """Match stable.js. Input positions are in Blender XYZ world metres."""
    x,y,height=np.asarray(positions).T
    south=-y
    def ease(v,start,end):
        t=np.clip((v-start)/(end-start),0.,1.)
        return t**3*(t*(t*6.-15.)+10.)
    base=.069+.139*ease(height,74.,115.)
    surface=np.maximum(base,.73*(height+36.8))
    approach=2.65*ease(south,83.,282.)
    air=1.66*ease(height,77.,119.)
    distant=1.9*ease(np.hypot(x*.84,south),148.,312.)
    field=ease(np.hypot(x+284.,south+255.),108.,156.)
    return np.maximum(base,np.minimum(surface,np.maximum.reduce([approach,air,distant*field])))

def replace_camera(scene,frames):
    cam=scene.camera
    if not cam or cam.type!='CAMERA' or not cam.name.startswith('Flight'):
        raise ValueError('Open a Flight-Layout scene')
    if scene.render.fps/scene.render.fps_base!=60 or scene.frame_end!=7200 or scene.frame_start!=1 or len(frames)!=7200:
        raise ValueError('Expected one 7200-frame take')
    p=np.asarray([f['p'] for f in frames])
    lens=np.asarray([f['lens'] for f in frames])
    clip=near_planes(p)
    motions=[]
    for idx,f in enumerate(frames):
        if idx!=f['i']:raise ValueError('Missing camera frame')
        back=(Vector(f['p'])-Vector(f['at'])).normalized()
        right=Vector((0,0,1)).cross(back).normalized()
        if not right.length:raise ValueError('Unknown azimuth')
        q=Matrix((right,back.cross(right),back)).transposed().to_quaternion()
        q=q @ Quaternion((0,0,1),math.radians(f.get('roll',0)))
        if motions and q.dot(motions[-1])<0:q.negate()
        motions.append(q)
    times=np.arange(1,7201,dtype=np.float32)
    for target,columns in [(cam,{'location':p,'rotation_quaternion':np.asarray(motions)}),
                           (cam.data,{'lens':lens,'clip_start':clip})]:
        data=target.animation_data
        curves=data.action.layers[0].strips[0].channelbag(data.action_slot).fcurves
        for fc in curves:
            if fc.data_path not in columns:continue
            values=columns[fc.data_path]
            if values.ndim==2:values=values[:,fc.array_index]
            if not np.all(np.isfinite(values)) or len(fc.keyframe_points)!=7200:
                raise ValueError('Invalid camera data')
            fc.keyframe_points.foreach_set('co',np.stack([times,values],axis=1).astype('f').ravel())
            fc.update()
    scene.frame_set(1)
    return cam

if __name__=='__main__':
    if not bpy.app.background or '--' not in sys.argv:raise ValueError('Use background mode')
    original=Path(bpy.data.filepath).resolve()
    track,out=[Path(p).resolve() for p in sys.argv[sys.argv.index('--')+1:]]
    if out.exists() or out.suffix.lower()!='.blend':raise ValueError('Choose a new output .blend')
    frames=json.loads(track.read_text(encoding='utf-8'))
    camera=replace_camera(bpy.context.scene,frames if isinstance(frames,list) else frames['frames'])
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,copy=True,relative_remap=False)
    print('Camera updated',camera.name,out,flush=True)
