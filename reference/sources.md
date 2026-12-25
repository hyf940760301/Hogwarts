# 形态、比例与材料依据

## 2009 年建筑

[Stuart Craig 在美术指导工会《Perspective》2009 年八、九月刊的文章](https://assets.adg.org/media/perspective/pdf/Perspective_2009_Aug_Sep_single.pdf#page=22) 是天文塔的主要依据。按印刷页 18 至 20 的布景照、草图与平面，观察偏心圆台、落地拱、放射状铺板和上下仪器的关系。印刷页 23 的概念与成片对照提示，建筑受光侧的亮度变化与远山轮廓同样重要。本工程用天光补足背阴面，保留钟楼、桥孔与屋脊的暗部，不以单个镜头匹配整片色彩。

[Stuart Craig 访谈，滑铁卢大学论文，图 7.16 附近](https://dspacemainprd01.lib.uwaterloo.ca/server/api/core/bitstreams/22f1e28c-8e53-4ae6-8688-ea2f06366fdb/content#page=126) 提醒不同影片的庭院比例有调整。主工程采用第六部时期的建筑研究。独立的 [外围悬置研究](../studies/Perimeter.jpg) 沿用这套校园，未改建为第八部时期的全套建筑。

[再发布的天文塔图纸 EE 2004 A](https://www.pinterest.com/pin/22729173097800527/) 与 [Joe Cardello 的天文塔建模记录](https://hogwarts4d.home.blog/2021/09/06/starting-the-astronomy-tower/) 只作为交叉参考。D 形主楼、附属观测塔、收分、开窗与外挑部分可据轮廓比对，图纸标尺和具体年代不足以支持逐项尺寸声明。

[Warner Bros. Studio Tour London 的大礼堂介绍](https://www.wbstudiotour.co.uk/the-experience/explore-the-tour/sets/the-great-hall/) 给出接近 120 × 40 英尺、400 名学生的布景。长宽换算后取 36.576 × 12.192 米作为名义建模尺寸。这个换算精度不代表现场测绘精度。参照[官方布景资料](https://www.wbstudiotour.co.uk/wp-content/uploads/2026/03/press-office-press-pack-2026.pdf#page=4)研究长桌、地面和讲台。展览布置可能与拍摄时不同。地坪采用石料表面与分块几何，未使用原布景约克石实物采样。

## 球场

[官方设定](https://www.harrypotter.com/fact-file/locations/quidditch-pitch)支持椭圆场地、两端各三环与环场看台。[MPC 的第六部项目记录](https://www.mpcvfx.com/en/filmography/harry-potter-half-blood-prince/)提到球场和周边为两种天气制作过不同版本，并为比赛制作学院布幔。[CGW 制作报道](https://www.cgw.com/Publications/CGW/2009/Volume-32-Issue-8-Aug-2009-/Trickery-and-Tweaks.aspx)用于辅助理解木构看台。场线长短轴约 152.4 × 54.86 米，换算自[《Harry Potter Lexicon》整理的设定尺寸](https://www.hp-lexicon.org/place/quidditch-related-places/quidditch-pitch/)。未获得影片的场馆施工图或特效资产。

场地中心取 (−284, 255, 5) 米。为分开湖边主景中的塔楼剪影，把场地安放于相对校园的西北侧凹地。24 座观赛塔、塔高、茶色木作、棋格排序、入口数量、栏杆高度和风向均为设计选择。Q08 切换仅控制静态帷幕等网格，未模拟布料、观众或两种天气。

## 摄影和材质

[Bruno Delbonnel 访谈](https://www.fdtimes.com/pdfs/free/95FDTimes-2.03-June2019-Free.pdf#page=22)作为摄影背景资料。AgX、光源强度、布光位置与色温关系均为本次创作选择。没有拍摄现场 HDRI、镜头标定数据、电影底片或发行母版 LUT。天文仪的星图、镶线、铜锈、建筑的风化与室内陈设均为本工程制作。

材质来自 [Poly Haven 资源库及 CC0 许可](https://polyhaven.com/license)。各链接可查看原作者及原始资源信息。以下贴图与环境光属于公开材质库，未从影片截帧提取任何纹理。

|资源|用法|
|---|---|
|[Medieval Blocks 03](https://polyhaven.com/a/medieval_blocks_03)|石墙、束柱、拱券与压顶，叠加米制宏观垂流和近距离孔隙|
|[Rock Face 03](https://polyhaven.com/a/rock_face_03)|岩壁和分块石坪。地面另设较低的法线权重与粗糙度|
|[Roof 3](https://polyhaven.com/a/roof_3)|屋面去色与冷调处理，按构件方向铺设|
|[Wood Table 001](https://polyhaven.com/a/wood_table_001)|桌椅、橡木和胡桃木|
|[Dark Planks](https://polyhaven.com/a/dark_planks)|暗木、梁架与局部铺板|
|[Rusty Iron 02](https://polyhaven.com/a/rusty_iron_02)|金属只取表面起伏和粗糙度。铜色、氧化层、裸露金属与球面铜绿另由节点控制|
|[Wasteland Clouds Pure Sky](https://polyhaven.com/a/wasteland_clouds_puresky)|天空环境、漫射填充与金属反射来源|

## 生活区与教室

[华纳伦敦片场新闻资料第 5 页](https://www.wbstudiotour.co.uk/wp-content/uploads/2026/03/press-office-press-pack-2026.pdf#page=5)说明男生宿舍采用小型圆形空间，保留首部电影的五张床。演员长大后，片场通过拍摄角度处理床铺偏短的问题。宿舍的陈设也有个人差异。[片场教育资料](https://www.wbstudiotour.co.uk/wp-content/uploads/2019/08/education-tour-trail-secondary-answers.pdf#page=1)亦提到床长问题。

新方案采用削角八边形和五个朝向中心的床位。外接矩形约 9.4 × 9.8 米，削去四个直角边长约 2.75 米的三角区后，平面约 77 平方米，尚未扣除护墙板、柱脚和家具。床架木底板 2.053 × 1.193 米，含帷幔和床柱的局部外廓见[空间读数](scale-school.md)。为保证通行，宿舍和休息室的门位于同层，未按片场资料制作两者间的独立螺旋梯。室内的位置、层高与床长都是本项目选择。

魔药课工作台从 1.64 米进深改为 0.98 米。高度由 0.919 米调整为 0.835 米，凳面改为 0.535 米，坩埚中心离操作侧桌边由 0.93 米收至 0.395 米。两排操作台的内缘由 ±1.670 米移至 ±1.225 米。拱肋、柱列、石槽与药柜保留原先的外部边界。课表、配方、藏物间与练习室可互换的形式为本项目的交互设计。尺度来自建模与取样，不构成建筑规范、结构安全或人体工学认证。

## 尚未标定的部分

- (47, 22) 与 (42.75, 17.75) 为主塔和观测塔中心。上下两层标高 66.00 与 62.35 米，主副仪径、刻线位置、顶部承重路径和侧阶是推演。主楼与整个校园的流线未验证。
- 大礼堂高度和木构按视觉比例拟合。悬烛、家具与装饰的数量不对应某个特定镜头。其余楼栋多为外壳或有限纵深的廊道，不能从外观推断完整内景。
- 山岭、树群、岸线和球场相对城堡的位置由视线与构图决定。远景山脊与林带仍可看出几何概括。雾为沿观察射线计算的高度衰减近似，未求解体积多次散射。
- 外围悬置是静态造型与构图实验。摄魂怪姿态、数量、残丝轮廓及位置均为设计选择，无角色动作、骨骼、碰撞或模拟。未使用片方角色模型。
- [数据验证](validation.md)只比较两种文件的数据传递。若要评估电影画面重投影误差，仍需同版本、多视角、带画幅信息的参考帧与控制点。

## 楼梯厅画作

采用[大都会艺术博物馆开放馆藏](https://www.metmuseum.org/about-the-met/policies-and-documents/open-access)中标注公版的 22 幅肖像和 19 幅风景。东侧画廊入口对面为 [Christoffel van den Berghe 的冰上冬景](https://www.metmuseum.org/art/collection/search/438373)。出处、使用次数和画幅见[馆藏表](gallery.md)。原始 JPEG 保留馆方网页尺寸，贴近观察时分辨率有限。画作及排挂为本次布置选择。
