# 霍格沃茨环境研究 04

[全景](Panorama.html) · [实时勘景](Scout.html) · [镜头尺度检查](Scale.html) · [版本审片](Compare.html) · [Blender 摄影机工程](Flight-Layout.blend)

本仓库提供可编辑的场景与相机轨迹，不包含视频成片。下文的时间码用于定位 Blender 时间轴。

## 建议先看的四处

|影片时间|360° 快捷键|观察位置|
|---|---|---|
|00:00–00:05|8|[黑湖](studies/Flight/00054.jpg)从水草间起步，沿旧金褐色的漫射水层上升。第一人称选择「黑湖水下」，Q 下潜、E 上浮。|
|01:08–01:15|5|[有求必应屋](studies/Flight/04440.jpg)的高拱双扇门在靠近时向内开启。走到消失柜前按 F 开柜，再按一次可往返古董店。|
|01:18–01:22|6|[级长盥洗室](studies/Flight/04768.jpg)有彩窗、拱顶、出水龙头和可开合的金蛋，靠近后按 F。|
|01:30–01:34|7|[校长室](studies/Flight/05480.jpg)沿书桌中轴看前后石拱，移近[冥想盆与记忆瓶柜](studies/Flight/05535.jpg)。网页中可走上两侧石梯，在盆边按 F 俯看水纹。|

## 版本与依据

场景沿用米制模型，以《混血王子》时期为建筑和光影参考。[华纳伦敦片场](https://www.wbstudiotour.co.uk/the-experience/explore-the-tour/sets/dumbledores-office/)说明了校长室的三处圆形空间、肖像、玻璃书柜以及记忆柜与冥想盆的相邻关系。[片场广角照](https://www.wbstudiotour.co.uk/wp-content/uploads/2026/02/dumbledores-office-wide-1920x1080-1.webp)用于核对主桌、石拱、楼梯和上层金属球的相对位置。模型采用现有馆藏肖像，240 只瓶的签条只做图形细节。片场公开页没有完整尺寸或平面图，具体尺寸按现有校舍通行和镜头净距调整。人物、守门兽口令升降入口及完整七层校舍均未重建。

按 [官方地点说明](https://www.harrypotter.com/ja/fact-file/locations/the-room-of-requirement)标识七楼入口。双扇门始终可见。影片从藏物区继续向西飞过练习室和盥洗室。网页保留练习与藏物两套可切换陈设，独立古董店通过柜子传送。校长室位于钟楼西侧的拍摄布局，可从钟楼西端通过提示进入。七楼走廊、钟楼和校长室在校内的实际连接是项目的游览安排。

[镜头与技术说明](reference/flight-uhd.md)　·　[巡检结果](reference/inspection.md)　·　[既有模型及材料来源](reference/sources.md)

## 大礼堂

[悬烛与窗格](studies/Flight/00811.jpg)　·　[屋脊与云层](studies/Flight/00943.jpg)　·　[反向长桌](studies/Flight/01338.jpg)　·　[Cycles 仰拍](studies/Enchanted-Ceiling.jpg)

第一人称选择「大礼堂魔法天顶」可以切换天气和仰望角度。木板封闭两侧坡面，魔法天气只出现在屋脊中部。悬烛以灯芯作为高亮区域，限制大范围光晕。大礼堂照明和机位可在网页与固定环视中检查。

## 楼梯厅复查

刷新已打开的 [Scout.html](Scout.html)，按 P，再从「前往地点」直接查看三个位置。左下角标注当前位置，R 回到上次选定的起点。下列 JPEG 取自离线 WebGL 运行画面，眼高为 1.63 米。

|落脚点|现场检查|结果|
|---|---|---|
|[休息室门槛](studies/Walk-Sill.jpg)|朝南低头，反复按 W 和 S 经过木地板、横木与石平台。|把压入面层的下层北墙降至楼板底。木板在门槛处收口，横木与石面在 Y=8.000 米相接。|
|[楼梯厅回望](studies/Walk-Landing.jpg)|站在壁炉间，从门洞观察东墙和悬挑支撑。|共用隔墙拆为 S13、S14。第一人称跨房间时持续绘制相邻建筑。|
|[东侧画廊](studies/Walk-Gallery.jpg)|近看冬景油画的边缘与四角，再转身沿廊步行。|67 幅画布分别映射，画框采用有厚度的木线脚和金属压边。|

[三层俯视中的画廊](studies/Walk-Plan.jpg) · [楼梯厅 Cycles 低机位](studies/Stairs.jpg) · [门槛与围护抽样](reference/enclosure.md) · [画布及馆藏来源](reference/gallery.md) · [步行验证](reference/walk.md)

## 从宿舍出发

在支持 WebGL 2 的桌面浏览器打开 [Scout.html](Scout.html)，点「第一人称」或按 P。第一次进入会再解压教学楼。左上菜单可以切换 50 个落脚点，包括同一房间的不同布置。按「实时勘景」回到相机界面。

|操作|用途|
|---|---|
|WASD、Shift、拖动视线|行走、快走和转头。方向键转动视线，屏幕右下角也可移动。R 回到本次起点。|
|M / P|俯视 / 第一人称。俯视时拖动平移，滚轮或 Q、E 调高度。点击地标可以落地。教学楼切层只改变观察面，按 P 仍回到原站位。天文塔切层会更换落脚点。|
|F / J|操作附近有提示的物件 / 打开课表和手记。点课表条目可直接前往。时段按钮手动换光。|
|光影|教学楼第一人称可切换接触阴影和灯光柔晕，关闭可降低绘制开销。仅支持浮点颜色缓冲且绘制分辨率不超过 340 万像素时显示。|
|量距|点第一处实体表面放置一根 1.70 米的竖杆，每段 10 厘米。再点另一处读直线距离、水平距离和有符号高差。再次点量距退出。|
|焦距、H、Esc|步行镜头可轮换 22、25、28、35 毫米。H 隐藏或显示界面，Esc 退出弹窗或恢复界面。|

宿舍朝北开窗。转身向南穿过壁炉休息室，从南门出来右转，沿西侧石梯下楼。向东进魔药教室，向西到有求必应屋。回到西门中轴按 F 可改为咒语练习室。上层走到活动梯中央枢轴按 F 可改变停靠方向，两种状态都能上画廊。楼梯以两种停靠姿态切换，没有连续摆动。

楼梯厅底层南门按 F 前往礼堂前院。向南行至正门对面再向西走，能进入礼堂并走到教授席。沿前院东北方向上高架桥，再经中庭向北可以切换至天文塔下层。东侧木梯上下连通。前院中央附近可切换到球场入口。左上菜单也能直达船屋崖阶、栈道、低位登船台和看台。

这是一段可重复的校园生活体验。早餐、随堂练习、找星图、观星和书桌记录通过场景提示与选择完成。睡到次日会更换配方。课表不强制排序，时间由活动或手动切换推进。手记与当日状态使用本机浏览器的 localStorage，不上传。无痕模式或浏览器禁用本地存储时，记录可能只在本次打开时有效。当前没有师生群体模拟、实时课程或完整学年。

## 比例与复拍

[镜头尺度检查](Scale.html) 展示 28 个机位。前两项为宿舍与魔药教室，均可切换至改前版本。这个页面引用同目录下的图片，移动时请保留整份文件夹。四个大广角镜头另有固定眼高附近的检查图，包括 [04 观测台 · 28 mm](studies/04-eye.jpg)、[12 礼堂反打 · 32 mm](studies/12-eye.jpg)、[14 中庭 · 28 mm](studies/14-eye.jpg)、[20 侧阶 · 28 mm](studies/20-eye.jpg)。最后一张增加局部冷暖补光，用于辨认暗部踏步。相机位置和朝向相应调整，无法直接叠图配准。

[校园逐组读数](reference/scale-campus.md)与[教学和生活区逐组读数](reference/scale-school.md)覆盖两份主工程的全部网格。尺寸采用世界米制，罗列每个网格的包围盒、材质和三角形数，另取样室内净空与道具。多件家具可能合并在同一网格，不能用组包围盒判断单件尺寸。另见[行走和交互核验](reference/walk.md)及[湖区复拍明度记录](reference/lightness.md)。

[教学与生活区工程](School.blend) · [移动端与桌面浏览器共用的楼翼模型](assets/School.glb)。[寝室](studies/Dorm.jpg) · [床头近景](studies/Bed.jpg) · [壁炉间](studies/Hearth.jpg) · [楼梯厅](studies/Stairs.jpg) · [魔药教室](studies/Potions.jpg) · [操作台](studies/Bench.jpg) · [有求必应屋](studies/Archive.jpg) · [咒语练习室](studies/Practice.jpg)。

学校分为两套场景坐标。School 内部各室用实体通道连通，南门触发切换到 HBP_Study。部分远端区域通过落脚点或门口切换。主堡其他塔楼、教职工住所、教室外观不代表内部已建完。此版本不能沿每一座楼的每一层连续走完整所学校。

## 校园审片与主工程

[湖区宽银幕灯光稿](studies/Loch.jpg)另有[独立 Blender 工程](studies/Loch.blend)。宽银幕机位取 31 毫米，从较低视点看天文塔的轮廓光，天光下保留背阴窗和桥墩。相较勘景母版，这个角度额外调整远山细分、天空云层、侧光与岩面置换，隐藏了球场比赛帷幕。

|入口|画面和操作|
|---|---|
|[版本审片](Compare.html)|默认显示新版湖畔。按 2 拉片、按 3 返回新版、按空格暂看初版、M 打开目录。01 和 04 在拉片时自动换用原位置、朝向和焦距的补拍图。其他角度有调整时会在页脚注明。|
|[全景勘景](Panorama.html)|8 个固定视点覆盖城堡上空、天文塔、大礼堂、球场、有求必应屋、级长盥洗室、校长室和黑湖水下。拖动转向，滚轮变焦，1 至 8 切换。可导出当前视线。|
|[Three.js 勘景](Scout.html)|20 个机位，可环绕、自由移动、剖切、切换中性光和分区，或在相同机位比对 Cycles。球场 17 至 19 可切换帷幕。|
|[主工程](HBP_Study.blend) · [GLB](assets/HBP.glb)|Blender 5.3 制作。主工程打包了实际使用的图像。GLB 是供实时勘景使用的 PBR 版本。|
|[摄魂怪单体](studies/Watcher.blend) · [城堡外围布置](studies/Perimeter.blend)|两个独立的 Blender 文件。单体可追加到其他工程，布置版含 7 处静态实例和两盏近景轮廓灯。|

Scout、Compare、Panorama 三个网页均已嵌入所需的模型或图片，可用桌面浏览器直接打开，不依赖服务器。勘景页需要 WebGL 2，首次加载会解压模型并预编译材质。建议使用有硬件加速的桌面浏览器。软件渲染时可先用更轻的审片页，或直接看 review 与 panorama 目录。

## 画面索引

|编号|检查重点|
|---|---|
|[01 湖畔](review/01.jpg) · [02 桥下](review/02.jpg) · [16 对岸](review/16.jpg)|看岩壁、船屋和桥孔之间是否有不连续的雾层。沿观察点到表面的视线做三点高度采样，雾随距离与高度改变。|
|[03 天文塔](review/03.jpg) · [14 中庭](review/14.jpg) · [15 主塔群](review/15.jpg)|检查束柱、塔檐、哥特式开间、屋瓦、拱下暗部及风化尺度。|
|[04 上层](review/04.jpg) · [05 下层](review/05.jpg) · [10 回望](review/10.jpg) · [11 星图](review/11.jpg) · [20 侧阶](review/20.jpg)|浑天仪、下层轴承、铜绿、嵌线、磨损、放射铺板、踏步和平台厚度。|
|[06 大礼堂](review/06.jpg) · [07 教授席](review/07.jpg) · [12 反打](review/12.jpg)|从人眼高度看长桌尺度、地面分缝、计分器、座椅、讲台和悬烛。|
|[08 船屋](review/08.jpg) · [09 顶视](review/09.jpg) · [13 西南侧](review/13.jpg)|检查船屋入水、折返台阶、两片岩基和连接桥的关系。|
|[17 球场](review/17.jpg) · [18 球门](review/18.jpg) · [19 观赛位](review/19.jpg)|场线、两端各三环、观赛塔、木看台、入口及四组织物。隐藏 Q08 可单独检查木构。|

## 复拍与灯光检查

- [初版湖畔机位](studies/01-gate.jpg)和[初版观测台机位](studies/04-gate.jpg)采用初版水平 36 毫米片门及其焦距，并使用新模型。新版构图分别改为 39 毫米和 13.8 毫米。
- [中性光下的仪器](studies/11-neutral.jpg)和[中性光下的礼堂](studies/06-neutral.jpg)保留表面颜色，以中性环境和白光检查材质。关闭空间雾、辉光、暗角和部分自发光。适合判断结构、反射与木纹，不是纯反照率通道。
- [球场木构](studies/17-timber.jpg)与 17 号机位相同，只去掉 Q08。塔楼与看台有实际梁柱和梯段。
- [摄魂怪造型](studies/Watcher.jpg)和[外围空间关系](studies/Perimeter.jpg)只用于形体与视线判断。外围布置沿用第六部时期的建筑外壳，隐藏球场帷幕，未重建《死亡圣器（下）》全校。此层不进入主工程、勘景网页和球场全景。

## Blender 与 Three.js 协作

主工程按前缀分区。C 为建筑，A 为观测塔，H 为礼堂，T 为高地与船屋，Q 为球场。切换到相机视角，使用 Cycles 渲染。实体模式主要用于观察几何。空间布局、灯光和渲染采样适于勘景，高分辨率镜头仍需按最终输出重新提高采样和检查近景资产。

实时勘景可双击拾取目标、右键平移、WASD 移动、Q 和 E 升降。H 隐藏界面，R 复位。按「参考图」可叠加本机图片。导出机位后在 Blender 文本编辑器打开 [import_camera.py](source/import_camera.py) 并运行，再选择 JSON。新机位独立创建，不覆盖已有相机。水平片门与画幅随 JSON 导入，导出不含镜头滚转。全景导出的目标点在视线前 10 米，仅作方向参照。

勘景采用 Three.js 0.180.0 和 three-mesh-bvh 0.9.2。全景 01 至 04 的底图为 2560 × 1280，05 至 08 为 4096 × 2048。校园 GLB 含 20 台相机和按材质复用的纹理，坐标换算为 (x, z, −y)。浏览器使用近似点灯、环境反射、局部阴影贴图与着色器雾。离线节点中的程序铜锈、环境遮蔽、多次反弹和合成器不随 GLB 原样传递。Three.js 中的近距离视差和全景贴图的原地旋转用途不同。

楼翼 R 组为生活区，S 组为楼梯，U 组为教室与藏物，D 组为练习室。School.blend 默认显示藏物状态。手动切换时隐藏 U13–U19，显示 D 集合，并同步修改视口与渲染可见性。旋转梯是 S20，世界枢轴 (0, 1.42, 5.4)，绕 Z 轴转 180 度切换另一停靠位。导入步行机位前请查看 JSON 中的 source 字段，并在对应工程中执行相机导入脚本。JSON 记录 practice 与 west 供手动还原，脚本只导入机位。

## 重建原始校舍和勘景底图

重建 04 的航线、校长室、黑湖等新增布景，见[本版重渲染步骤](reference/flight-uhd.md)。下方只涉及基础资产。

以下命令在工程根目录运行，使用 Blender 5.3、Python 3.9 或更高版本和 Node.js 22。查看现成成果无需安装脚本依赖。构建脚本会覆盖同名生成物，请将自己的场景另存。要保留手工修改，只需用编辑稿运行再导出命令。

```sh
blender --background --factory-startup --python-exit-code 1 -P source/build.py
blender -b HBP_Study.blend --python-exit-code 1 -P source/stills.py
blender -b HBP_Study.blend --python-exit-code 1 -P source/human_views.py
blender --background --factory-startup --python-exit-code 1 -P source/wing.py
blender -b School.blend --python-exit-code 1 -P source/wing_stills.py
blender -b HBP_Study.blend --python-exit-code 1 -P source/audit.py -- reference/scale-campus.md
blender -b School.blend --python-exit-code 1 -P source/audit.py -- reference/scale-school.md
blender -b School.blend --python-exit-code 1 -P source/check_enclosure.py -- reference/enclosure.md --strict
blender -b School.blend --python-exit-code 1 -P source/check_gallery.py -- reference/gallery.md
python3 source/scale.py
blender -b HBP_Study.blend --python-exit-code 1 -P source/panorama.py
blender -b HBP_Study.blend --python-exit-code 1 -P source/plates.py
blender --background --factory-startup --python-exit-code 1 -P source/watchers.py
blender -b HBP_Study.blend --python-exit-code 1 -P source/layout.py
blender -b HBP_Study.blend --python-exit-code 1 -P source/loch.py -- save
python3 source/verify.py
npm ci --prefix scout
node scout/test.cjs
node scout/bundle.cjs
node scout/panorama.cjs
```

生成静帧可在命令末尾加 `-- 01 04 06` 只渲染指定编号。重新生成版本审片页需要初版同级目录中的图片与机位清单，可执行 `python3 source/compare.py --previous ../HBP_Studio`。已交付的审片页无需初版目录。

```sh
blender -b Edited.blend --python-exit-code 1 -P source/reexport.py -- review/edited.glb
python3 source/verify.py --edited review/edited.glb
```

以上再导出脚本仅用于校园母版，会保留 20 个原始勘景机位，排除另加的相机和灯光。需要新文件名，保留原始 HBP 材质名称时会重新连接项目的标准贴图。自定义程序材质如需跨渲染器一致，需先另行烘焙。参见[导出校验](reference/validation.md)和[参考资料与限制](reference/sources.md)。
