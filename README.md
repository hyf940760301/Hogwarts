# Hogwarts

[打开霍格沃茨 360° 全景](https://hyf940760301.github.io/Hogwarts/) · [进入三维勘景室](https://hyf940760301.github.io/Hogwarts/Scout.html) · [观看一日飞行](https://hyf940760301.github.io/Hogwarts/?film=1)

本项目是非官方的建筑与视效研究，与原作权利方及华纳兄弟无隶属或合作关系。场景布局按参考资料和游览路线重建，部分空间连接为拍摄设计。

## 浏览

- **360° 环视**　拖动视角，滚轮或双指缩放，按 1 至 8 切换机位。网页只加载当前机位需要的全景图。
- **实时勘景**　建议在支持 WebGL 2 的桌面浏览器中使用。校园模型首次加载约 60 MB，首次进入教学生活区另载约 39 MB。按 P 进入第一人称，按 M 切换俯视。按 WASD 移动，F 交互，H 切换界面。
- **一日飞行**　2 分钟一镜到底，支持 16 个章节、变速和续播。站内使用 1080p60，移动设备可选 720p60。[4K 原片](https://github.com/hyf940760301/Hogwarts/releases/tag/flight-v4) 单独发布。
- **场景核对**　[版本审片](https://hyf940760301.github.io/Hogwarts/Compare.html) · [镜头尺度](https://hyf940760301.github.io/Hogwarts/Scale.html) · [资料来源](reference/sources.md)

## 部署

GitHub Pages 从 main 分支根目录发布。所有站内资源使用相对路径。可在仓库目录运行 `python3 -m http.server 8080 --bind 127.0.0.1`，打开 http://127.0.0.1:8080/ 本地预览。模型通过 HTTP 加载，直接双击 HTML 无法运行完整站点。

[Three.js](licenses/THREE-LICENSE.txt) 与 [three-mesh-bvh](licenses/BVH-LICENSE.txt) 保留原许可。绘画来源见[馆藏清单](reference/gallery.md)。影片使用原创配乐和环境声。
