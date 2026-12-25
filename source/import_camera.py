"""将勘景端导出的 HBP-camera-1 JSON 导入当前 Blender 场景。

在 Blender 文本编辑器中打开此脚本，运行脚本（Alt+P），选择一个机位 JSON。
新增独立透视相机并切换到相机视角。不会写入文件，已有相机不变。
文件选择器中的“匹配画幅”默认开启。保留输出宽度，按机位画幅调整输出高度和
像素长宽比。可取消勾选以保留项目的原始输出设置。支持撤销导入。

命令行测试（仅在内存中操作）
blender -b project.blend --python-exit-code 1 -P import_camera.py -- camera.json

坐标为 Blender 世界坐标（米，Z 向上），eye 和 at 为绝对位置。
焦距 lens 和水平感光面宽度 sensorWidth 以毫米计，aspect 为宽除以高。
机位由视点与视线确定，不包含独立的镜头滚转。
"""
import json
import math
import sys
from pathlib import Path

import bpy
from bpy.props import BoolProperty, StringProperty
from bpy_extras.io_utils import ImportHelper
from mathutils import Vector


def number(value, key):
    if type(value) not in (float, int) or not math.isfinite(value):
        raise ValueError(f'{key} 必须为有限数值')
    return float(value)


def position(value, key):
    if not isinstance(value, list) or len(value) != 3:
        raise ValueError(f'{key} 必须包含三个坐标分量')
    xyz = [number(v, key) for v in value]
    if max(map(abs, xyz)) > 1e7:
        raise ValueError(f'{key} 超出项目坐标范围')
    return Vector(xyz)


def read_camera(path):
    data = json.loads(Path(path).read_text(encoding='utf-8-sig'))
    if not isinstance(data, dict) or data.get('format') != 'HBP-camera-1':
        raise ValueError('请选择勘景端导出的 HBP-camera-1 机位文件')
    eye = position(data.get('eye'), 'eye')
    at = position(data.get('at'), 'at')
    if (at-eye).length < 1e-5:
        raise ValueError('视点和目标点重合')
    lens = number(data.get('lens'), 'lens')
    sensor = number(data.get('sensorWidth'), 'sensorWidth')
    aspect = number(data.get('aspect'), 'aspect')
    if not (1 <= lens <= 5000 and 1 <= sensor <= 100):
        raise ValueError('焦距或感光面宽度超出支持范围')
    if not .05 <= aspect <= 20:
        raise ValueError('画幅比例超出支持范围')
    return eye, at, lens, sensor, aspect


def add_camera(context, path, match_frame=True):
    eye, at, lens, sensor, aspect = read_camera(path)
    scene = context.scene
    r = scene.render
    if match_frame:
        # Round the pixel height, then preserve the exact gate through pixel aspect.
        h = round(r.resolution_x/aspect)
        prop = r.bl_rna.properties['resolution_y']
        if h < prop.hard_min or h > prop.hard_max:
            raise ValueError('画幅超出当前输出尺寸，请取消勾选“匹配画幅”后重试')
        ratio = aspect*h/r.resolution_x
        r.resolution_y = h
        if abs(ratio-1) < 2e-6:
            ratio = 1.
        r.pixel_aspect_x = max(1., ratio)
        r.pixel_aspect_y = max(1., 1./ratio)
    camera = bpy.data.cameras.new('Scout  ' + Path(path).stem)
    camera.type = 'PERSP'
    camera.sensor_fit = 'HORIZONTAL'
    camera.sensor_width = sensor
    camera.lens = lens
    camera.clip_start, camera.clip_end = .05, 8000.
    camera.dof.focus_distance = (at-eye).length
    ob = bpy.data.objects.new(camera.name, camera)
    ob.location = eye
    ob.rotation_euler = (at-eye).to_track_quat('-Z', 'Y').to_euler()
    ob['scout_target'] = list(at)
    ob['scout_aspect'] = aspect
    ob['station'] = 'Scout'
    scene.collection.objects.link(ob)
    scene.camera = ob
    if context.screen:
        for area in context.screen.areas:
            if area.type == 'VIEW_3D':
                space = area.spaces.active
                space.camera = ob
                space.region_3d.view_perspective = 'CAMERA'
                space.region_3d.view_camera_offset = (0., 0.)
                space.region_3d.view_camera_zoom = 0.
                area.tag_redraw()
    context.view_layer.update()
    return ob


class IMPORT_SCENE_OT_hbp_scout_camera(bpy.types.Operator, ImportHelper):
    bl_idname = 'import_scene.hbp_scout_camera'
    bl_label = '导入 HBP 勘景机位'
    bl_options = {'REGISTER', 'UNDO'}
    filename_ext = '.json'
    filter_glob: StringProperty(default='*.json', options={'HIDDEN'})
    match_frame: BoolProperty(name='匹配画幅', default=True,
                              description='保留输出宽度，调整高度和像素长宽比以匹配勘景画幅')

    def execute(self, context):
        try:
            ob = add_camera(context, self.filepath, self.match_frame)
        except (ValueError, OSError, OverflowError, TypeError) as exc:
            self.report({'ERROR'}, str(exc))
            return {'CANCELLED'}
        self.report({'INFO'}, f'已导入 {ob.name}，焦距 {ob.data.lens:g} mm')
        return {'FINISHED'}


def main():
    if bpy.app.background:
        args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
        if len(args) != 1:
            raise ValueError('请在 -- 后提供一个机位 JSON 文件路径')
        ob = add_camera(bpy.context, args[0])
        print(f'{ob.name}   {ob.data.lens:.3f} mm   HFOV {math.degrees(ob.data.angle_x):.5f}°')
    else:
        cls = IMPORT_SCENE_OT_hbp_scout_camera
        old = getattr(bpy.types, cls.__name__, None)
        if old is not None:
            bpy.utils.unregister_class(old)
        bpy.utils.register_class(cls)
        bpy.ops.import_scene.hbp_scout_camera('INVOKE_DEFAULT')


if __name__ == '__main__':
    main()
