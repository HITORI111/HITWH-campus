# 山海之间 · 哈工大（威海）校园漫游

## 启动

Windows 10/11（x64）请先右键 ZIP 选择“全部解压”，打开解压后的文件夹，双击 HITWH.exe。整个文件夹可以移动，请保留同名的 HITWH.pck 和其他文件。无需安装 Godot、Python 或 Blender。

Apple 芯片 Mac（macOS 13 及以上）请先解压，再双击“威海校园.app”。应用使用本地临时签名，未经 Apple 公证。若系统无法验证开发者，请先确认下载来源和校验值，看系统是否提供针对该应用的“仍要打开”选项。

## 第一次漫游

1. 点击游戏窗口，用鼠标转向，WASD 移动，Shift 加速，V 切换视角。
2. 按 B 打开地点索引，再按 9 选择“进楼”。用方向键选图书馆，按回车到门外。
3. 面向玻璃门按一次 F，等门打开后按住 W 进馆。沿中庭楼梯上三层，在书架端、阅览桌或自助机前按 F。
4. M 显示本层地图。↑ ↓ 只翻看楼层图。点“回到本楼门外”可离楼，点“退出漫游”退出游戏。

## 常用按键

- B 选择地点，R 回日月湖广场，室外按 Tab 切换飞行，空格升高，Q 下降。室内只允许步行。
- T 换季，N 切换昼夜，E 切换活动。J 追踪剧情，F/G 按提示互动。C 换装。
- L 切换画质，F3 查看帧时间，F11 切全屏，H 隐藏或显示界面。
- Esc 关闭菜单或释放鼠标。点击画面继续。按键不响应时，先关闭菜单并切到英文输入状态。

## 排查

打不开时先确认完整解压且保留所有文件。Windows 请更新显卡驱动。进入游戏后可按 L 切换到轻量档。启动参数 --light 也可直接使用轻量档，例如 Windows PowerShell 在游戏目录执行 .\HITWH.exe -- --light 。

本项目为个人开发的校园游戏场景，部分楼层、房间顺序和设施位置为估计。请勿用于实地导航。

下载与详细运行指南 https://github.com/HITORI111/HITWH-campus
问题反馈 https://github.com/HITORI111/HITWH-campus/issues
引擎许可与第三方声明见同目录 GODOT-LICENSE.txt 和 GODOT-COPYRIGHT.txt。字体为 Noto Sans SC，许可见 NOTO-SANS-SC-LICENSE.txt。地图数据 © OpenStreetMap contributors（ODbL），含经处理的 Copernicus 数据。角色资源含 MakeHuman CC0 素材的派生数据。
