# 一日飞行 · 连续航线和重渲染

[Blender 布景](../Flight-Layout.blend)　·　[相机坐标](Flight-OneTake-Cameras.json)　·　[全程抽帧](../studies/Flight-Index.jpg)

摄影机沿一条约 2.19 公里的曲线运动，采用 36 毫米水平片门，坐标为 Blender 世界 XYZ，Z 轴向上，单位为米。0 到 7199 帧对应 Blender 帧号 1 到 7200。机位路径与观察方向分别插值，门洞前减小倾角，校长室短暂停留，离塔后再加速。帧间运动模糊从前后相机和当前深度估算。没有扫把、人物、画面切换或转场遮挡。

|时间|取景与复查要点|
|---|---|
|00:00–00:05|起点在湖面下约 14.75 米。镜头穿过水草与悬浮物，约 4.51 秒出水。水下使用黄褐色漫射，取消放射光束。|
|00:05–00:13|沿水面看主堡，再拉升穿过前庭。注意亮窗和水面倒影的分离。|
|00:13–00:25|穿行于长桌之间，抬头看魔法屋脊、深色木构和悬烛，再回看窗格。|
|00:25–00:48|飞过高架桥，沿塔身抬升，从天文塔下层登梯至浑天仪，随后穿窗。|
|00:48–01:01|由宿舍进入壁炉休息室，再从旋转楼梯上方俯冲到课堂入口。|
|01:01–01:08|绕过魔药课桌，回望西侧门厅。|
|01:08–01:18|门扇向内开启，穿过旧物间，靠近消失柜，沿练习区通过下一个门洞。|
|01:18–01:26|沿水池看金蛋打开和水面波纹，随后转入钟塔。|
|01:26–01:35|从大钟背面进入校长室，掠过银色盆面，抬头看高背椅、双侧石阶与上层金属球。|
|01:35–01:49|从上层窗口飞出，越过山林，穿过球场两端的球环。|
|01:49–02:00|绕校园转弯，升高俯视，回到临湖暮色。|

## 布景与材质

- [黑湖视效背景](https://www.framestore.com/work/harry-potter-and-goblet-fire)用于理解水下环境。水底加入岩床、水草、微气泡和随视距衰减的色彩。可游泳区沿开场路线的一段开放。湖面有 112,289 个顶点，参考岸线调整波幅，用多尺度法线和反射相机表达水面。山地约 63.6 万个三角面，电影渲染布置了 52,820 株针叶树。实时模式按相机位置和设备调整反射。
- 灰石和木材沿用工程的 PBR 贴图。校长室用独立的玻璃、旧木、石面和金属材质，部署 21 幅来自[项目馆藏](gallery.md)的古典肖像。藏物区依据[道具制作记录](https://assets.adg.org/media/perspective/pdf/Perspective_2009_Aug_Sep_single.pdf#page=26)加深消失柜的旧漆，保留青铜锁饰。
- 教学区平移至世界坐标 (48, 43, 19) 米。为使摄影机连续通过，另设一段 18 米的练习拱厅。布景尺度及连接由现有模型和通行条件确定。钟楼背面的齿轮、配重和摆锤，七楼入口门扇及金蛋均记录动画。球场包含看台、廊桥、护栏、旗帜、草皮和球环。
- [Blender 文件](../Flight-Layout.blend)提供可编辑机位和场景布局，含 24 个时间轴标记和 76 张内嵌图。消失柜在该文件内保持关闭，火焰保留源工程版本。最终动态水纹、水下散射、消失柜开合、冥想盆、体积火焰和镜头效果由 Three.js 渲染。网页与成片使用不同的实时光照和性能预算。
- 音乐和环境声沿用此前由 Sound 生成的原创素材，重新定位出水和飞行动效。未使用影片原声。成片为 BT.709 SDR、H.264 和 AAC 立体声，另有 [48 kHz 混音母带](../scout/film/mix.wav)。

## 从项目重渲染

使用 macOS、Node、Chrome、Python 3、FFmpeg 和硬件加速。脚本需要支持 WebGL 2 浮点颜色缓冲。编码依赖 VideoToolbox。以下命令从工程的 scout 目录开始，源文件保持不变，图像输出需要约 25 GB 空间。

```sh
npm ci
cd film
mkdir -p rerender
cd rerender
node ../check.cjs --radius=.4 --strict
node ../render.cjs frames
cp ../mix.wav .
python3 ../encode.py
```

用 PICK=5479,5480 选择抽帧，第一帧为第二帧提供快门数据。使用 SKIP=1 时每批最多生成 900 帧，重复至 07199.jpg。path.cjs 可以生成完整相机 JSON。以交付的相机文件为准。

在 scout/film 目录下重建 Blender 布局及四个新定点全景，使用 Blender 5.3 和 FFmpeg。生成的文件位于 staging 目录。

```sh
mkdir -p staging
node details.mjs staging
node flight_layout.cjs . staging
blender -b --factory-startup --python-exit-code 1 -P flight_layout.py -- ../.. ../../reference/Flight-OneTake-Cameras.json staging
node spheres.cjs staging/pano
node sphere-map.cjs staging/pano
```

在 scout 目录下使用 node bundle.cjs 和 node panorama.cjs 分别打包两个网页。渲染检查的帧、窗口采样与通行测试范围见[巡检记录](inspection.md)。
