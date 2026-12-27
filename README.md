# 山海之间 · 哈工大（威海）校园漫游

0.6 校舍版用 Godot 4.8 和 Python 还原哈尔滨工业大学（威海）的室外校园。场景包括学子路、图书馆、日月湖、主楼广场、望海园、运动场、宿舍区等，支持步行与飞行、四季、昼夜和校园活动。

[在线翻看实机画面](https://hitori111.github.io/HITWH-campus/) · [下载项目 ZIP](https://github.com/HITORI111/HITWH-campus/archive/refs/heads/main.zip)

![主楼正面与广场](docs/assets/main.jpg)

## 这一版可以看什么

补拍地图的 79 个校内编号已逐栋核对。6 个校外编号保留作背景，未列入本轮复核。图像只能辨认屋顶和轮廓的楼，保留可替换的估计外形。

- 按 **B → 北区生活 → 六公寓玻璃门**，穿过两组感应玻璃门和小中厅，到达内院。实际开门形式尚待核实。
- 走到九公寓前，隔着学子路看学子餐厅正门。按 **P** 在后面两处快递棚之间切换。
- 按 **5** 查看十四公寓。十二公寓侧路与通向十三公寓的坡道分层。七公寓正门改在东面中心。
- 主楼后有连桥和下层车道。按 **B** 查看主楼北坡、校史馆、研学楼、大服穿廊和教学区的独立视角。

## 场景预览

| 学子路与远遥路口 | 大学生活动中心 |
| --- | --- |
| ![学子路](docs/assets/xuezi.jpg) | ![大活](docs/assets/activity.jpg) |
| 六公寓 · 玻璃门与中厅 | 大服 · 穿廊和内院 |
| ![中厅](docs/assets/lobby.jpg) | ![大服](docs/assets/service.jpg) |
| 十四公寓 | 图书馆 |
| ![十四公寓](docs/assets/hill.jpg) | ![图书馆](docs/assets/library.jpg) |

这些是开发版实机截图。模型依据地图轮廓、规划图和多机位影像拟合，遮挡处、部分门位和局部高程仍需实地核对。个人游戏项目，不能作为学校官方地图、测绘成果或导航依据。未在本仓库公开原始拍摄、视频缓存或个人标注。

## 运行

下载 ZIP 并解压，或克隆仓库。场景数据已随项目提供，无需另行下载原片。

- Apple 芯片 Mac 可在项目目录运行 `./开发版漫游.command`。首次启动会下载并校验 Godot 引擎。
- 使用兼容的 Godot 4.8 编辑器时，导入 `game/project.godot` 后运行主场景。
- `M → F` 可按编号查看各楼的资料缺口和模型观察位。公开版没有打包原始影像，K 键原图对照不可用。

方向控制用 WASD，鼠标转向，Shift 加速，Tab 切换飞行，空格上升，Q 下降，M 打开地图，B 选择地点，T 切换季节，N 切换昼夜，L 切换画质。

## 建模和复测

在项目根目录下安装 `tools/requirements.txt` 里的依赖后可以用 Python 重建场景。公开版使用已提取的题字轮廓、校训石字形和相对机位表，保留照片所有者的原始文件在项目之外。Apple 芯片 Mac 还可运行以下检查。

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r tools/requirements.txt
.venv/bin/python -B tools/bake.py
.venv/bin/python -B tools/roof_audit.py --baked
./开发版漫游.command --headless --fixed-fps 60 -- --verify
```

`game/scripts` 包含移动、交互、地图和渲染逻辑。`tools` 包含建筑、地形、角色和场景生成程序。`sources` 保存底图和地形输入。重建会改写本地的生成数据。

## 数据与引擎

地图数据 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，遵循 ODbL。地形使用 [Copernicus DEM](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/copernicus-dem)。包含经处理的 Copernicus Sentinel 数据（2026）。[Godot 许可](docs/GODOT-LICENSE.txt)和[第三方声明](docs/GODOT-COPYRIGHT.txt)。


角色资源中包含来自 [MakeHuman](https://static.makehumancommunity.org/about/license.html) 的 CC0 素材派生数据，来源记录见 [inputs.json](tools/students/core/inputs.json)。
