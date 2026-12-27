# 山海之间 · 哈工大（威海）校园漫游

用 Godot 4.8 和 Python 还原哈尔滨工业大学（威海）的室外校园。场景包括学子路、图书馆、日月湖、主楼广场、望海园、运动场、宿舍区等，支持步行与飞行、四季、昼夜和校园活动。

![从音乐回廊看主楼](docs/assets/main.jpg)

## 场景预览

| 学子路与远遥路口 | 大学生活动中心 |
| --- | --- |
| ![学子路](docs/assets/xuezi.jpg) | ![大活](docs/assets/activity.jpg) |
| 十四公寓 | 图书馆 |
| ![十四公寓](docs/assets/hill.jpg) | ![图书馆](docs/assets/library.jpg) |

这些是开发版实机截图。模型依据地图轮廓、规划图和多机位影像拟合，遮挡处、部分门位和局部高程仍需实地核对。个人游戏项目，不能作为学校官方地图、测绘成果或导航依据。未在本仓库公开原始拍摄、视频缓存或个人标注。

## 运行

本地漫游使用 Godot 4.8。方向控制用 WASD，鼠标转向，Shift 加速，Tab 切换飞行，空格上升，Q 下降，M 打开地图，B 选择地点，T 切换季节，N 切换昼夜，L 切换画质。

## 数据与引擎

地图数据 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，遵循 ODbL。地形使用 [Copernicus DEM](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/copernicus-dem)。包含经处理的 Copernicus Sentinel 数据（2026）。[Godot 许可](docs/GODOT-LICENSE.txt)和[第三方声明](docs/GODOT-COPYRIGHT.txt)。

