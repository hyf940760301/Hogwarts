# Hogwarts

[实时勘景与自由探索](https://hyf940760301.github.io/Hogwarts/) · [360° 定点全景](https://hyf940760301.github.io/Hogwarts/Panorama.html) · [版本审片](https://hyf940760301.github.io/Hogwarts/Compare.html) · [镜头尺度检查](https://hyf940760301.github.io/Hogwarts/Scale.html)

霍格沃茨建筑与环境研究 04。网站提供 8 个全景机位、20 个勘景机位、50 个第一人称落点和 6 张局部地图。非官方项目，与原作权利方及华纳兄弟无隶属或合作关系。部分尺度及区域连接为游览设计。

## 游览

- 首页直接打开 Scout 实时三维勘景室。建议使用支持 WebGL 2 的桌面浏览器。首次加载校园模型约 60 MB，首次进入教学与生活区另载约 39 MB。
- 按 P 进入第一人称，按 M 切换俯视，使用 WASD 移动，F 交互，J 打开课表和手记。H 切换界面。
- 点击「360° 全景」进入定点环视，滚轮或双指缩放，按 1 至 8 切换场景。
- 详见[使用说明与场景边界](STUDIO.md)及[建筑与材质来源](reference/sources.md)。

## 下载完整工程

本仓库使用 Git LFS 保存大型文件。安装 [Git LFS](https://git-lfs.com/) 后克隆，避免仅下载到文件指针。

```sh
git lfs install
git clone https://github.com/hyf940760301/Hogwarts.git
cd Hogwarts
git lfs pull
```

|工程|用途|
|---|---|
|[HBP_Study.blend](HBP_Study.blend)|校园、主堡、天文塔和球场|
|[School.blend](School.blend)|教学区、宿舍、楼梯与公共室|
|[Flight-Layout.blend](Flight-Layout.blend)|合并布景与一镜到底的摄影机轨迹|
|[Loch](studies/Loch.blend) · [Perimeter](studies/Perimeter.blend) · [Watcher](studies/Watcher.blend)|湖区、外围与造型研究|

工程由 Blender 5.3 制作。保留相对目录，模型在 assets，材质在 textures，建模脚本在 source，Three.js 源码和相机工具在 scout。部分动态水面、灯光和交互在 Three.js 中渲染。本仓库不含视频成片，网站没有播放器。

## 本地与发布

下载全部 Git LFS 对象后，可直接打开根目录的 Panorama.html 或 Scout.html 离线浏览。GitHub Pages 从 main 分支的 docs 目录发布，站点独立于离线大文件。运行以下命令可重建网页并在本机测试。

```sh
npm ci --prefix scout
node scout/bundle.cjs
node scout/panorama.cjs
python3 tools/build_site.py
python3 -m http.server 8080 --bind 127.0.0.1 --directory docs
```

打开 http://127.0.0.1:8080/ 浏览。网页按需加载全景图和压缩网格，静态服务器需原样提供 .bin 文件。发布前请保留 docs/.nojekyll。

[Three.js](scout/THREE-LICENSE.txt) 与 [three-mesh-bvh](scout/BVH-LICENSE.txt) 保留原许可。画作出处见[馆藏清单](reference/gallery.md)。
