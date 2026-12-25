# 教学与生活区 · 米制与镜头核查

`School.blend` 共 **56 个网格、8 个透视机位、791,540 个三角形**，使用 89 种材质。Blender 5.3.0，单位制 METRIC，每单位 1 米，世界 Z 轴向上。

核对 111 个场景对象的世界矩阵。网格坐标、顶点与面法线、UV 中共有 **0 个非有限分量**。几何、矩阵与相机参数触发 0 项复核。

## 比例取样

表中距离、标高与尺寸均以米计。用实际顶点、截面和射线测量，注释中的设计值来自同版建模脚本。[形态与比例依据](sources.md) 解释哪些有公开资料可参照。数值精度只表示模型读数，无法据此推断片场测量精度。

| 部位 | 工程实测 | 判读与局限 |
| --- | --- | --- |
| 楼梯衔接 | 下层 Z 0.000，上层平台 Z 5.400，公共室地坪 Z 5.400。 | 高差取完成面。厚毯和门槛另算。活动梯按工程文件内保存的姿态测量。 |
| R02 门洞 Y=8.14 | 取样宽 2.600，中轴净高 3.156。 | 沿门洞中轴测量，宽度取 Z=6.50 两侧首个交点。 |
| R02 门洞 Y=22 | 取样宽 2.600，中轴净高 3.156。 | 沿门洞中轴测量，宽度取 Z=6.50 两侧首个交点。 |
| 家具 | 书桌 0.797，扶手椅座面 0.491，床面 0.687。 | 相对木地板，从单点向下取样。软包、床品与书本会影响读数。未命中表示该处几何已移动或无遮挡。 |
| 四柱床 | 西南床含帷幔长、宽、高 2.194 / 1.604 / 2.514。 | 沿床身局部轴向测量，包括外翻帘边、球饰与床柱。house.py 中床架主体长 2.053、宽 1.193。R13 和 R14 各自包含多床，不应用整组尺度判断单床大小。 |
| 学生操作台 | 台面 0.835，凳面 0.535。 | 操作侧桌沿至坩埚轴线 0.395，中央通道宽 2.450，数值来自 classes.py 的几何布置。 |
| 教室 | 东室 Z 0.000，西室 Z 0.000。 | 两种西室布置共用基础地面，几何汇总同时计入两种状态。机位射线分开计算。 |

## 镜头与尺度感

按 2304 × 1296 的渲染框计算水平与垂直视角。焦距和传感器宽为毫米，角度为度。俯仰正值朝上。以同一眼点和机身比较取景，焦距越短，纳入的边缘范围越大。贴近家具或墙面会放大前后景的相对大小。

| 机位 | 眼点 X / Y / Z | 焦距 / 片宽 | 水平 / 垂直 | 俯仰 | 近裁 / 远裁 |
| --- | --- | --- | --- | --- | --- |
| Archive | -8.600 / 0.160 / 1.630 | 25 / 36 | 71.5 / 44.1 | +1.1 | 0.045 / 1000 |
| Bed | -0.420 / 26.520 / 7.030 | 33 / 36 | 57.2 / 34.1 | -6.7 | 0.045 / 1000 |
| Bench | 13.720 / 0.430 / 1.630 | 34 / 36 | 55.8 / 33.2 | -17.8 | 0.045 / 1000 |
| Dorm | 0.120 / 22.790 / 7.030 | 25 / 36 | 71.5 / 44.1 | -2.7 | 0.045 / 1000 |
| Hearth | -0.120 / 15.200 / 7.030 | 25 / 36 | 71.5 / 44.1 | -1.3 | 0.045 / 1000 |
| Potions | 9.360 / -0.790 / 1.630 | 28 / 36 | 65.5 / 39.8 | -0.5 | 0.045 / 1000 |
| Practice | -9.500 / -0.400 / 1.630 | 25 / 36 | 71.5 / 44.1 | -1.2 | 0.045 / 1000 |
| Stairs | 1.000 / -6.420 / 1.650 | 22 / 36 | 78.6 / 49.4 | +19.6 | 0.045 / 1000 |

### 眼点附近的实体

从相机光心向下、沿光轴以及向四周找最近三角面，表内记录分组和距离。下方可能是台阶、栏杆、湖面或陈设。空中机位的向下距离不能视为人眼高度。最近距离小于 0.20 米时提示复核，狭窄室内应额外检查镜头转动后的裁切。

| 机位 | 向下首面 · 米 | 光轴首面 · 米 | 最近表面 · 米 | 复核 |
| --- | --- | --- | --- | --- |
| Archive | U10 · 1.630 | U16 · 15.053 | U15 · 1.531 | — |
| Bed | R06 · 1.620 | R14 · 5.150 | R18 · 0.970 | — |
| Bench | U01 · 1.630 | U05 · 1.641 | U05 · 1.125 | — |
| Dorm | R01 · 1.630 | R02 · 9.113 | R02 · 1.306 | — |
| Hearth | R01 · 1.630 | R07 · 6.554 | R09 · 1.524 | — |
| Potions | U01 · 1.630 | U06 · 15.311 | U05 · 0.951 | — |
| Practice | U10 · 1.630 | U11 · 15.888 | U10 · 1.630 | — |
| Stairs | S01 · 1.650 | S11 · 15.985 | S06 · 1.199 | — |

## 分组汇总

| 组 | 网格 | 顶点 | 多边形 | 三角形 |
| --- | --- | --- | --- | --- |
| D 练习布置 | 3 | 20,520 | 13,332 | 34,896 |
| R 公共室和宿舍 | 19 | 237,475 | 196,723 | 410,704 |
| S 楼梯大厅 | 15 | 99,692 | 78,903 | 138,614 |
| U 教室与仓储 | 19 | 129,488 | 94,006 | 207,326 |
| 合计 | 56 | 487,175 | 382,964 | 791,540 |

## 网格明细

列出世界空间轴对齐包围盒的尺寸和最小角坐标。最大角等于最小角加尺寸。组内分散零件、屋尖和地下基座均包含在内。材质按实际面引用统计，统一省略 HBP 前缀。

### D · 练习布置

| 网格 | 尺寸 X / Y / Z | 最小角 X / Y / Z | 顶点 | 多边形 | 三角形 | 面材质 |
| --- | --- | --- | --- | --- | --- | --- |
| D01_Constellation_inlay | 10.764 / 8.464 / 0.023 | -21.382 / -4.232 / 0.036 | 9,732 | 6,762 | 15,672 | bronze、gold、silver |
| D02_Spell_armatures | 9.708 / 11.880 / 2.235 | -20.854 / -5.940 / 0.030 | 5,472 | 3,060 | 10,296 | bronze、cloth、gold、iron、oak、paper、red、stained、walnut、wine、wood |
| D03_Star_lectern | 15.160 / 10.801 / 2.266 | -23.900 / -5.401 / 0.040 | 5,316 | 3,510 | 8,928 | azure、bronze、gold、stained、stone、stone2、trim |

### R · 公共室和宿舍

| 网格 | 尺寸 X / Y / Z | 最小角 X / Y / Z | 顶点 | 多边形 | 三角形 | 面材质 |
| --- | --- | --- | --- | --- | --- | --- |
| R01_OakFloor | 14.000 / 23.940 / 0.220 | -7.000 / 8.000 / 5.180 | 3,336 | 2,502 | 5,004 | oak、walnut、wood |
| R02_WallsAndOpenings | 14.560 / 24.373 / 5.400 | -7.280 / 7.847 / 5.400 | 5,104 | 3,780 | 7,752 | ashlar、bronze、oak、stone、stone2、trim、walnut、wood |
| R03_BeamCeilings | 14.380 / 23.970 / 2.293 | -7.190 / 8.000 / 8.469 | 1,524 | 1,098 | 2,376 | oak、walnut、wood |
| R04_LancetWindows | 14.000 / 22.870 / 3.264 | -7.000 / 9.070 / 6.730 | 4,678 | 3,066 | 6,706 | amber、ashlar、azure、dark、lead、ruby、stained、stone、trim |
| R05_Tapestries | 12.659 / 23.444 / 3.016 | -6.330 / 8.388 / 6.960 | 6,510 | 6,096 | 12,216 | bronze、green、qgold、wine |
| R06_WovenRugs | 12.228 / 17.251 / 0.024 | -6.083 / 11.194 / 5.400 | 12,104 | 5,287 | 12,422 | cloth、green、qgold、rug、rugtrim、walnut、wine |
| R07_Hearth | 1.676 / 4.180 / 4.612 | -7.000 / 12.910 / 5.400 | 1,628 | 1,148 | 2,768 | ashlar、bronze、candle、dark、flame、gold、iron、stone、stone2、trim、walnut、wood |
| R08_Fire | 0.826 / 1.913 / 0.885 | -6.475 / 14.041 / 5.581 | 12,092 | 10,048 | 20,860 | coal、ember、tongue |
| R09_Wingbacks | 3.366 / 4.378 / 1.371 | -4.613 / 12.847 / 5.414 | 48,512 | 43,720 | 92,688 | moss、oxblood、velvet、walnut、wood |
| R10_Chessboard | 1.305 / 1.124 / 0.829 | -4.192 / 14.438 / 5.416 | 2,968 | 2,568 | 5,476 | bronze、candle、dark、flame、oak、paper、silver、walnut、wood |
| R11_Library | 12.812 / 12.502 / 3.404 | -5.856 / 8.351 / 5.400 | 6,752 | 5,064 | 10,128 | blue、bronze、cloth、green、oak、red、walnut、wine、wood |
| R12_WritingTable | 2.920 / 3.681 / 1.610 | 2.330 / 13.160 / 5.413 | 2,452 | 1,760 | 3,812 | blue、bronze、candle、flame、glass、green、iron、lit、oak、paper、patina、qcream、walnut、wine、wood |
| R13_WestCanopies | 2.496 / 7.153 / 2.514 | -3.846 / 23.467 / 5.400 | 46,078 | 40,032 | 81,376 | bronze、linen、oak、oxblood、tassel、velvet、walnut、wood、wool |
| R14_EastCanopies | 4.643 / 8.089 / 2.514 | -0.802 / 23.470 / 5.400 | 69,117 | 60,048 | 122,064 | bronze、linen、oak、oxblood、tassel、velvet、walnut、wood、wool |
| R15_TravellingTrunks | 3.986 / 3.923 / 0.596 | -1.983 / 25.264 / 5.402 | 1,872 | 1,262 | 2,840 | blue、bronze、cloth、gold、green、iron、paper、patina、rugtrim、walnut、wine、wood |
| R16_BedsideTables | 8.625 / 6.447 / 1.247 | -4.313 / 24.647 / 5.400 | 3,696 | 2,754 | 6,604 | blue、bronze、gold、green、lit、oak、paper、patina、walnut、wine、wood |
| R17_Wardrobes | 8.983 / 1.009 / 2.178 | -4.491 / 26.535 / 5.400 | 1,888 | 1,248 | 2,784 | blue、bronze、dark、green、oak、paper、patina、walnut、wood |
| R18_PendantLighting | 8.970 / 13.520 / 2.227 | -4.290 / 14.140 / 7.986 | 4,656 | 3,494 | 8,744 | bronze、candle、flame、gold、iron |
| R19_AlcovePanelling | 9.845 / 10.245 / 4.250 | -4.922 / 21.918 / 5.400 | 2,508 | 1,748 | 4,084 | bronze、oak、paper、patina、stone、walnut、wine、wood |

### S · 楼梯大厅

| 网格 | 尺寸 X / Y / Z | 最小角 X / Y / Z | 顶点 | 多边形 | 三角形 | 面材质 |
| --- | --- | --- | --- | --- | --- | --- |
| S01_Pavement | 14.000 / 16.000 / 0.346 | -7.000 / -8.000 / -0.336 | 4,968 | 3,220 | 6,448 | ashlar、bronze、floor、patina、slate、slate2、stone、stone2、tile、trim |
| S02_WestLower | 2.181 / 4.731 / 4.832 | -6.811 / 1.304 / -0.356 | 3,440 | 2,784 | 5,888 | ashlar、bronze、gold、stone、stone2、tile、trim、walnut |
| S03_WestReturn | 5.926 / 2.164 / 4.112 | -7.000 / 5.874 / 2.704 | 3,466 | 2,808 | 5,940 | ashlar、bronze、gold、stone、stone2、tile、trim、walnut |
| S04_HeadLanding | 2.480 / 7.681 / 3.900 | -1.170 / 0.319 / 2.916 | 4,254 | 3,486 | 7,456 | ashlar、bronze、gold、iron、stone、stone2、trim、walnut |
| S05_UpperGallery | 14.000 / 11.776 / 3.359 | -7.000 / -7.995 / 5.977 | 9,602 | 7,814 | 16,816 | ashlar、bronze、gold、stone、stone2、trim、walnut |
| S06_SouthGate | 14.000 / 2.279 / 10.839 | -7.000 / -8.325 / -0.039 | 18,184 | 13,959 | 21,846 | amber、ashlar、bronze、gold、iron、oak、oil_435596、oil_435597、oil_435948、oil_436254、oil_436309、oil_436441、oil_436617、oil_436621、oil_436623、oil_436624、oil_436933、oil_436986、oil_437055、oil_437087、oil_437158、oil_437385、oil_437392、oil_437400、oil_437402、oil_437421、oil_437757、oil_437822、oil_437875、stained、stone、stone2、trim、walnut、wood |
| S07_NorthDado | 14.000 / 0.487 / 5.180 | -7.000 / 7.849 / 0.000 | 5,926 | 4,864 | 5,896 | ashlar、bronze、gold、oak、oil_435596、oil_435597、oil_435948、oil_436254、oil_436309、oil_436617、oil_436621、oil_436623、oil_436624、oil_436933、stone、stone2、trim、walnut、wood |
| S08_Gasoliers | 8.234 / 16.120 / 1.880 | -4.117 / -8.063 / 1.664 | 600 | 474 | 1,068 | bronze、gold、iron、lit |
| S09_CofferedLantern | 14.068 / 16.069 / 0.811 | -7.034 / -8.035 / 10.269 | 9,672 | 7,110 | 15,948 | ashlar、bronze、gold、iron、oak、stained、stone、walnut、wood |
| S10_CelestialDial | 4.404 / 4.404 / 3.130 | -2.202 / -4.813 / 7.533 | 7,392 | 6,778 | 14,348 | bronze、gold、iron、lit |
| S11_Gallery | 14.038 / 14.892 / 9.314 | -7.019 / -6.877 / 0.567 | 23,752 | 19,430 | 22,796 | bronze、gold、oak、oil_435596、oil_435597、oil_435948、oil_436254、oil_436559、oil_436560、oil_436653、oil_436817、oil_436831、oil_436832、oil_436986、oil_437055、oil_437087、oil_437102、oil_437158、oil_437171、oil_437191、oil_437385、oil_437392、oil_437400、oil_437402、oil_437421、oil_437518、oil_437519、oil_437545、oil_437546、oil_437549、oil_437757、oil_437760、oil_437822、oil_437875、oil_438106、oil_438373、oil_438641、walnut、wood |
| S12_Spandrils | 11.946 / 1.991 / 2.069 | -5.973 / -7.894 / 5.564 | 3,048 | 2,040 | 5,304 | ashlar、bronze、stone、stone2、trim |
| S13_EastWall | 0.762 / 16.000 / 10.800 | 6.754 / -8.000 / 0.000 | 1,236 | 888 | 1,932 | ashlar、bronze、gold、stone、trim、walnut |
| S14_WestWall | 0.761 / 16.000 / 10.800 | -7.516 / -8.000 / 0.000 | 1,128 | 814 | 1,756 | ashlar、bronze、gold、stone、trim、walnut |
| S20_PivotFlight | 4.487 / 1.931 / 4.642 | 0.318 / 0.454 / 4.694 | 3,024 | 2,434 | 5,172 | ashlar、bronze、gold、iron、stone、stone2、tile、trim、walnut |

### U · 教室与仓储

| 网格 | 尺寸 X / Y / Z | 最小角 X / Y / Z | 顶点 | 多边形 | 三角形 | 面材质 |
| --- | --- | --- | --- | --- | --- | --- |
| U01_Dungeon | 18.000 / 16.000 / 6.554 | 7.000 / -8.000 / -0.190 | 1,840 | 1,380 | 2,760 | ashlar、bronze、floor、stone、stone2、tile |
| U02_Crypt_ribs | 17.810 / 15.890 / 6.219 | 7.095 / -7.945 / 0.000 | 14,344 | 9,894 | 23,396 | ashlar、bronze、iron、lead、stained、stone、stone2、trim |
| U03_Pendant_lamps | 12.910 / 1.310 / 2.418 | 9.545 / -0.655 / 3.789 | 2,148 | 1,446 | 3,744 | bronze、candle、flame、iron、lit、patina |
| U04_Apothecary | 16.289 / 15.428 / 2.707 | 7.856 / -7.714 / 0.000 | 17,216 | 13,584 | 29,664 | amber、blue、bronze、glass、green、iron、oak、paper、patina、walnut、wine、wood |
| U05_Workbenches | 13.790 / 5.505 / 1.425 | 9.650 / -2.752 / -0.003 | 17,006 | 12,097 | 27,306 | amber、blue、bronze、candle、flame、glass、green、iron、oak、paper、patina、red、walnut、wine、wood |
| U06_Blackboard | 0.402 / 4.350 / 1.924 | 24.327 / -2.175 / 0.788 | 1,556 | 441 | 882 | dark、oak、qchalk、wood |
| U07_Distillery | 14.592 / 12.770 / 1.837 | 9.148 / -6.385 / 0.000 | 5,720 | 4,442 | 9,972 | amber、ashlar、blue、bronze、glass、green、iron、oak、paper、patina、stone、stone2、trim、walnut、wine、wood |
| U08_Stillroom | 0.888 / 14.055 / 3.029 | 23.811 / -7.028 / 0.000 | 1,632 | 1,224 | 2,880 | bronze、gold、iron、oak、walnut、wood |
| U09_Dried_herbs | 15.775 / 13.779 / 2.857 | 8.128 / -6.893 / 2.531 | 3,032 | 2,280 | 3,216 | bronze、green、iron、oak、pine2、turf |
| U10_Store | 18.000 / 16.000 / 6.554 | -25.000 / -8.000 / -0.190 | 1,888 | 1,416 | 2,832 | ashlar、bronze、floor、stone、stone2、tile、walnut |
| U11_Storage_arcades | 17.810 / 15.890 / 6.219 | -24.905 / -7.945 / 0.000 | 14,344 | 9,894 | 23,396 | ashlar、azure、bronze、iron、lead、stone、stone2、trim、wood |
| U12_Swing_lanterns | 12.910 / 1.310 / 2.418 | -22.455 / -0.655 / 3.789 | 2,148 | 1,446 | 3,744 | bronze、candle、flame、iron、lit、patina |
| U13_Stacked_folios | 16.192 / 15.450 / 2.898 | -24.095 / -7.725 / 0.000 | 8,320 | 6,240 | 12,480 | blue、bronze、green、iron、oak、red、walnut、wine、wood |
| U14_Lost_luggage | 13.297 / 12.662 / 5.053 | -22.291 / -6.331 / -0.012 | 14,368 | 10,536 | 22,032 | blue、bronze、green、iron、oak、paper、red、walnut、wine、wood |
| U15_Collectables | 13.083 / 3.560 / 1.982 | -22.073 / -1.780 / 0.000 | 11,552 | 9,084 | 18,408 | blue、bronze、green、paper、patina、red、silver、walnut、wine、wood |
| U16_Vanishing_cabinet | 1.329 / 2.204 / 4.570 | -24.659 / -3.562 / 0.000 | 2,522 | 1,701 | 4,068 | bronze、dark、gold、oak、patina、walnut、wood |
| U17_Forgotten_clocks | 12.396 / 9.330 / 2.853 | -22.241 / -4.660 / 0.000 | 1,452 | 906 | 2,256 | bronze、dark、gold、iron、oak、paper、walnut、wood |
| U18_Salvage | 12.475 / 12.014 / 2.052 | -21.051 / -6.007 / 0.000 | 3,096 | 2,304 | 5,832 | bronze、candle、iron、oak、patina |
| U19_Rose_and_Mirror | 1.014 / 7.904 / 3.984 | -24.683 / -1.263 / -0.012 | 5,304 | 3,691 | 8,458 | bronze、glass、gold、iron、oak、walnut |

## 复核方法

在工程目录运行以下命令。脚本只读当前场景原始网格，包含隐藏集合，报告单独写为 Markdown。重新生成会更新指定的报告文件。

```sh
blender -b School.blend --python-exit-code 1 -P source/audit.py -- reference/scale-school.md
```

世界矩阵检查覆盖非有限值、非仿射项、奇异、镜像、剪切和偏离 1 超过 0.0001 的轴缩放。单机位抽样只核对射线，未验证整段路径、网格自交、门扇开启、完整画面遮挡或影视镜头匹配。表中几何计数以 Blender 母版为准，导出时的局部细分和 UV 拆点会改变网页模型计数。
