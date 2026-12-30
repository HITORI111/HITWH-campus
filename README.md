# 山海之间 · 哈工大（威海）校园漫游

0.8 版用 Godot 4.8 和 Python 还原哈尔滨工业大学（威海）的室外校园及部分校舍内部。场景包括学子路、图书馆、日月湖、主楼广场、望海园、运动场、宿舍区等，支持步行与飞行、四季、昼夜和校园活动。

[开发手册](docs/DEVELOPMENT.md) · [角色系统规范](docs/CHARACTER_SYSTEM.md) · [人物素材库](docs/CHARACTER_ASSET_LIBRARY.md) · [目标](GOAL.md) · [待办](TODO.md) · [核验记录](DONE.md)

## 下载游戏

去 [GitHub Releases 最新版](https://github.com/HITORI111/HITWH-campus/releases/latest) 展开 **Assets**。只需下载自己系统对应的一个 ZIP。游戏自带运行环境和校园地图，不需要另外安装 Godot、Python 或 Blender。

| 电脑 | 0.8 直接下载 | 解压后打开 |
| --- | --- | --- |
| Windows 10 / 11，Intel 或 AMD x64 | [HITWH-0.8-Windows-x64.zip](https://github.com/HITORI111/HITWH-campus/releases/download/v0.8/HITWH-0.8-Windows-x64.zip) | `HITWH.exe` |
| macOS 13 或更新版本，Apple 芯片（M 系列） | [HITWH-0.8-macOS-arm64.zip](https://github.com/HITORI111/HITWH-campus/releases/download/v0.8/HITWH-0.8-macOS-arm64.zip) | `威海校园.app` |

[查看 0.8 发布页](https://github.com/HITORI111/HITWH-campus/releases/tag/v0.8) · [查看历史实机画面](https://hitori111.github.io/HITWH-campus/) · [查看 SHA-256 校验值](https://github.com/HITORI111/HITWH-campus/releases/download/v0.8/SHA256SUMS.txt)

GitHub 自动生成的 **Source code** 和绿色 **Code → Download ZIP** 提供源码。想直接玩，请选上表的压缩包。0.8 没有提供 Intel Mac 或 Windows ARM64 原生安装包。

[安装和操作](#运行) · [进楼试玩](#进楼试玩) · [从源码运行](#从源码运行) · [GitHub 提交规范](CONTRIBUTING.md) · [版本发布](#打包和发布)

![图书馆中庭](docs/assets/atrium.jpg)


## 当前开发版画面

当前开发分支的日常画面目标是清淡写实与适度风格化之间的校园风格。室内保持明亮的窗光和灯光层次，桌椅使用弯曲木板、圆角和浅色支架，餐厅隔断补有带搁板的盆栽。室外保留原有建筑、道路和乔木位置，在已有花坛内增加分层灌木、低花和金叶绿篱。六公寓走廊的黄褐色旧墙污渍属于明确的美术设定，会继续保留。

这部分改动仍处于开发分支，尚未更新 0.8 发布包。默认 Mobile 渲染器和 Compatibility 渲染器都经过固定机位复拍。颜色转换、室内光照图、玻璃反射和树冠材质分别处理，不能用一张截图代表所有设备的实际效果。

在完成资源重建后，可以用下面的命令复拍两种渲染器的固定机位。它会把截图和日志写入项目外的目录。

```sh
review="$(mktemp -d)"
python3 -B tools/render_audit.py --godot godot "$review/daylight"
```

检查覆盖 M204、N335、学子餐厅一楼和二楼、六公寓走廊、图书馆中庭、主楼日景、雪景和学子路。画面验收需要带窗口的实际 Godot 运行，不能用无窗口日志替代。


### 当前场景总览

下面按场景类型列出仓库中可公开查看的实机或代表性场景图。当前开发分支已在实际游戏窗口复拍主楼、学子路、图书馆、学子餐厅、M/N/G 教室、六公寓走廊和季节昼夜机位。没有专门照片支持的楼栋仍按代表性布局展示，不能把示例图理解成逐间测绘结果。

#### 校园室外

| 主楼与校园轴线 | 学子路与街景 | 日月湖与花园 |
| --- | --- | --- |
| ![主楼](docs/assets/main.jpg) | ![学子路](docs/assets/xuezi.jpg) | ![日月湖](docs/assets/lake.jpg) |
| ![主楼入口](docs/assets/enter.jpg) | ![林荫街道](docs/assets/street.jpg) | ![湖岸](docs/assets/promenade.jpg) |
| ![连桥](docs/assets/bridge.jpg) | ![北区](docs/assets/north.jpg) | ![冬季校园](docs/assets/winter.jpg) |

#### 教学楼与报告厅

| M 楼 | N 楼 | G 楼与报告厅 |
| --- | --- | --- |
| ![M104](docs/assets/m104.jpg) | ![N335](docs/assets/n335.jpg) | ![G202](docs/assets/g202.jpg) |
| ![M204](docs/assets/m204.jpg) | ![教学楼代表场景](docs/assets/teaching.jpg) | ![报告厅](docs/assets/auditorium.jpg) |
| ![课桌](docs/assets/desk.jpg) | ![座席](docs/assets/tables.jpg) | ![讲台](docs/assets/activity.jpg) |

#### 学子餐厅

| 入口与供餐窗 | 一层桌椅 | 侧厅与座席 |
| --- | --- | --- |
| ![餐厅入口](docs/assets/cafe.jpg) | ![餐厅桌椅](docs/assets/dining.jpg) | ![餐厅座席](docs/assets/tables.jpg) |
| ![供餐窗口](docs/assets/windows.jpg) | ![餐厅内部](docs/assets/enter.jpg) | ![室内灯具](docs/assets/teaching.jpg) |

当前开发分支的一层主厅还包含黑色格架绿植隔断、带搁板的盆栽和混合椅色。四层餐厅的取餐、用餐、侧厅和回收路线都保留，房间数量和桌列按游戏布局实现。

#### 图书馆

| 中庭 | 阅览与书架 | 服务与报告厅 |
| --- | --- | --- |
| ![图书馆中庭](docs/assets/atrium.jpg) | ![阅览桌](docs/assets/desk.jpg) | ![服务区](docs/assets/service.jpg) |
| ![书架](docs/assets/stacks.jpg) | ![阅览厅](docs/assets/reading-hall.jpg) | ![报告厅](docs/assets/auditorium.jpg) |
| ![楼梯平台](docs/assets/landing.jpg) | ![图书馆正面](docs/assets/library.jpg) | ![图书馆入口](docs/assets/enter.jpg) |

#### 宿舍、公寓与生活空间

| 六公寓与走廊 | 寝室与公共区 | 高层公寓 |
| --- | --- | --- |
| ![六公寓](docs/assets/six.jpg) | ![走廊](docs/assets/corridor.jpg) | ![高层塔楼](docs/assets/tower.jpg) |
| ![寝室](docs/assets/beds.jpg) | ![自习室](docs/assets/study.jpg) | ![健身区](docs/assets/fitness.jpg) |
| ![盥洗室](docs/assets/wash.jpg) | ![洗衣房](docs/assets/laundry.jpg) | ![七公寓](docs/assets/seven.jpg) |
| ![门厅](docs/assets/lobby.jpg) | ![活动区](docs/assets/pavilions.jpg) | ![宿舍内景](docs/assets/hill.jpg) |

六公寓的日常版保留蓝绿色腰墙、木门观察窗和黄褐色旧化污渍。家具和门的位置由稳定的室内布局数据驱动，室内卸载时不会把临时状态写入基础校园。

#### 季节、昼夜和细节场景

| 春季 | 秋季 | 夜景与雪景 |
| --- | --- | --- |
| ![春季湖畔](docs/assets/lake.jpg) | ![秋季校园](docs/assets/xuezi.jpg) | ![冬季校园](docs/assets/winter.jpg) |
| ![校园花园](docs/assets/pavilions.jpg) | ![运动场](docs/assets/activity.jpg) | ![主楼夜景](docs/assets/main.jpg) |
| ![花坛](docs/assets/bridge.jpg) | ![校史馆](docs/assets/museum.jpg) | ![图书馆前场](docs/assets/library.jpg) |

图片用于展示场景类别和构件层次。固定机位的前后图、Mobile 与 Compatibility 对照和当前验证日志由 `tools/render_audit.py` 生成，使用本地窗口截图，不把概念图当作实机证据。


## 运行

### Windows

1. 在“设置 → 系统 → 系统信息”或“关于”中查看“系统类型”，确认电脑使用 x64 处理器和 64 位 Windows。
2. 右键下载的 ZIP，选择**全部解压**。请先完整解压，再进入解压出的 `HITWH-0.8` 文件夹。
3. 双击 **HITWH.exe**。系统隐藏扩展名时，选择类型为“应用程序”的 HITWH。请保留同目录的 `HITWH.pck`、说明和许可文件。移动游戏时整个文件夹一起移动。也可以给 EXE 创建桌面快捷方式。
4. 窗口打开后，等校园和界面出现再操作。用鼠标左键单击画面即可继续控制角色。

### macOS

1. 在苹果菜单的“关于本机”确认使用 Apple 芯片。下载 macOS 版，双击 ZIP 解压。
2. 将 **威海校园.app** 拖到“应用程序”或自己选定的文件夹，双击启动。Finder 可能省略 `.app`。
3. 应用使用本地临时签名，未经 Apple 公证。若提示无法验证开发者，请核对下载来源和校验值。确认信任后，可在“系统设置 → 隐私与安全性”查看系统是否允许对此应用单独放行。[Apple 官方说明](https://support.apple.com/zh-cn/102445)
4. 若功能键控制亮度或音量，使用 `Fn + F3` 或 `Fn + F11` 操作游戏。

### 第一次进楼

游戏默认从日月湖广场开始。按 **B** 打开地点索引，再按 **9** 切换至“进楼”。选“图书馆”，按回车到大台阶顶。面向入口按一次 **F**，等门扇移开后按 **W** 走进二层中庭。沿玻璃楼梯上三层，在书架端部按 **F** 借书。想离开时可以原路返回，也可以按 **M** 选择“回到本楼门外”。

直接按 9 会前往校史馆。要选择进楼入口，记得先按 B。

### 操作表

| 操作 | 键鼠 |
| --- | --- |
| 行走、加速、转向 | WASD、Shift、鼠标 |
| 切换第一人称与跟随视角 | V |
| 开关门、使用设施、查看近处物体或与角色互动 | F。G 按屏幕提示选择另一项操作 |
| 校园地点、确认、返回 | B、方向键、回车、Esc |
| 地图、退出游戏 | M，点击右下角“退出漫游” |
| 返回日月湖广场 | R |
| 室外跳跃、飞行或落地 | 空格跳跃，Tab 切换飞行，空格升高、Q 下降。到空地上方再落地 |
| 室内看楼层图 | M 打开，↑ ↓ 翻页。可走楼梯，或在客梯、扶梯前按 F |
| 季节、昼夜、降雪 | T、N、F4 |
| 活动、剧情跟踪、换装 | E、J、C |
| 画质、帧时间、全屏、隐藏界面 | L、F3、F11、H |
| 释放鼠标、重新控制 | Esc、单击画面 |

室外数字键 1–9 依次前往日月湖广场、南校门、主楼、图书馆、十四公寓、运动场、学子路、工大时刻和校史馆。0 到学子餐厅，P 切换快递点。

### 更新与存档

新版请解压到新目录，先确认能运行再移走旧版。两个平台的存档都在游戏目录之外。剧情保存在 `story.json`，角色装扮保存在 `campus-look-06.json`，画质设置保存在 `render-06.cfg`。0.8 沿用旧文件名。所在位置、门的开关、借书和取餐状态不跨次保存。

- Windows 按 `Win + R`，粘贴 `%APPDATA%\Godot\app_userdata\山海之间 · 哈工大（威海）`。
- Mac 在 Finder 按 `Command + Shift + G`，粘贴 `~/Library/Application Support/Godot/app_userdata/山海之间 · 哈工大（威海）`。

换电脑前先退出游戏。需要迁移时先备份目标电脑上的同名文件，再复制这三个文件中实际存在的项目。无需复制着色器缓存。未设置过的项目可能还没有保存文件。[Godot 用户数据路径说明](https://docs.godotengine.org/en/stable/tutorials/io/data_paths.html)

### 常见问题

| 现象 | 检查项 |
| --- | --- |
| 找不到 EXE 或应用 | 确认下载的是上表中的系统包，且已经解压，没有打开源码 ZIP |
| Windows 提示找不到项目或 PCK | 将整个压缩包重新解压到一个空文件夹。不要单独移动 EXE 或从第三方站点下载 DLL |
| 系统提示文件来源不明 | 只使用本项目的 Release。先核对 SHA-256。若文件损坏、哈希不符或被安全工具报毒，请停止运行并反馈 |
| 启动黑屏、图形设备初始化失败 | 更新系统和显卡驱动。游戏使用 Godot 4.8 Mobile 渲染器。检查[官方运行要求](https://docs.godotengine.org/en/stable/about/system_requirements.html) |
| 帧率偏低 | 按 L 切轻量档，F3 查帧时间。也可按 I 隐藏同学，O 隐藏校外远景 |
| 按键没反应 | 关闭地图或换装界面，切到英文输入状态，再点一下游戏窗口 |
| 门打不开 | 切回步行，靠近并面向入口，看到 F 提示后按一次。没有开放的楼层会显示门禁提示 |
| 看不到实拍资料 | 公开包不含私人影像资料室，K 原图对照不可用。游戏内仍可按 M 再按 F 查看补拍地图 |

需要低画质启动时，Windows 在游戏文件夹打开 PowerShell，运行 `.\HITWH.exe -- --light`。Mac 如果放在“应用程序”，在终端运行 `open "/Applications/威海校园.app" --args -- --light`。启动异常可在上述存档目录的 `logs` 子目录查找日志。反馈时请附系统版本、显卡、下载的包名和复现步骤，贴日志前去掉个人路径。[提交问题](https://github.com/HITORI111/HITWH-campus/issues)

<details>
<summary>可选校验下载文件</summary>

把同一次发布的 SHA256SUMS.txt 和所需的 ZIP 放在一起。以下命令在下载目录执行，把结果与校验文件里同名 ZIP 对应的那一行对比。

Windows PowerShell

```powershell
Get-FileHash -Algorithm SHA256 .\HITWH-0.8-Windows-x64.zip
```

macOS 终端

```sh
shasum -a 256 HITWH-0.8-macOS-arm64.zip
```

</details>

## 进楼试玩

| 楼栋 | 本版能走的区域 | 可以试的操作 |
| --- | --- | --- |
| 学子餐厅 | 一楼正厅、木屋卡座、面包房、水果超市和西餐区，二楼饺子园，三楼称重区和清真餐厅，四楼自选区和团圆厅 | 窗口按 F 取餐，对准座位按 F 坐下，再按 F 用餐。起身后到回收台按 F 归还餐盘 |
| M、G 楼 | 明学楼四层 20 间，功学楼两层 6 间，均有两端楼梯 | 进 M104 或 G202，到讲台按 F 切换投影，再对准座位按 F 入座。左右键换座 |
| 宁学楼 | 五层、双庭、二层东厅、N229 报告厅和南北廊 | 东门进二层，可乘梯到其他楼层 |
| 其他教学科研楼 | A 至 F、探学楼、主楼、研学楼和探海楼的代表区域 | 走访教室和展廊。主楼和研学楼也有客梯 |
| 图书馆 | 大台阶接二层中庭、服务台、报告厅，沿中庭楼梯到三层 | 书架端借书，阅览桌前阅读，自助机归还 |
| 六、十二公寓 | 两翼均可走到六层。六公寓有六人寝室、通长书桌和两组上下铺 | 两道中厅门分别按 F 开关。到寝室内试阅读灯 |
| 十三、十四公寓 | 首层公共区、楼上自习和寝室区，五栋均可上十三层 | 首层到二层乘梯，二至十三层也可走楼梯。去 13 层按 1、3，返回首层按 1 再按回车 |
| 其他公寓 | 书院门厅、走廊、自习与示例寝室 | 沿走廊到折返楼梯，按 M 看楼层图 |

按 **B → 9**，选地点后按回车到门前。普通门用 **F** 手动开关。扶梯对准梯口按 **F**，客梯按 **F** 后点选楼层，或用方向键选择再按回车。选层时 Esc 取消，乘梯中 Esc 跳过行程。座位上按 F 或 WASD 起身。

**还原范围**　33 处入口对应 32 栋楼，六公寓两翼分列。默认构建直接用仓库中的代码和输入生成游戏。部分教学楼与宿舍共用房型，房间位置、席位数量和菜单按游戏需要拟合。四楼团圆厅表现的是往年场景，楼层图仅供游戏使用。

室内暂不支持飞行和跳跃。门、取餐和借书状态在当前室内卸载时清空。原有剧情、衣着和画质设置仍使用各自的存档。

以下三图为 0.7 的历史画面。

| M204 | G202 | 学子餐厅 |
| --- | --- | --- |
| ![M204](docs/assets/m204.jpg) | ![G202](docs/assets/g202.jpg) | ![供餐窗](docs/assets/windows.jpg) |

## 这一版可以看什么

- 按 **2** 到南门，看三拱、铁艺、门房和夜间照明。17 栋公寓中有 1,260 扇窗加入床架、台灯、盆栽等近景陈设。

补拍地图的 79 个校内编号已逐栋核对。6 个校外编号保留作背景，未列入本轮复核。图像只能辨认屋顶和轮廓的楼，保留可替换的估计外形。

- 按 **B → 北区生活 → 六公寓玻璃门**，对准两道玻璃门分别按 F 开门，穿过中厅到达内院。
- 走到九公寓前，隔着学子路看学子餐厅正门。按 **P** 在后面两处快递棚之间切换。
- 按 **5** 查看十四公寓。十二公寓侧路与通向十三公寓的坡道分层。七公寓正门改在东面中心。
- 主楼后有连桥和下层车道。按 **B** 查看主楼北坡、校史馆、研学楼、大服穿廊和教学区的独立视角。

## 场景预览（0.7）

| 学子路与远遥路口 | 大学生活动中心 |
| --- | --- |
| ![学子路](docs/assets/xuezi.jpg) | ![大活](docs/assets/activity.jpg) |
| 六公寓 · 玻璃门与中厅 | 大服 · 穿廊和内院 |
| ![中厅](docs/assets/lobby.jpg) | ![大服](docs/assets/service.jpg) |
| 十四公寓 | 图书馆 |
| ![十四公寓](docs/assets/hill.jpg) | ![图书馆](docs/assets/library.jpg) |

这些是开发版实机截图。模型依据地图轮廓、规划图和多机位影像拟合，遮挡处、部分门位和局部高程仍需实地核对。个人游戏项目，不能作为学校官方地图、测绘成果或导航依据。未在本仓库公开原始拍摄、视频缓存或个人标注。

## 从源码运行

只想试玩请下载上面的系统包。源码保留建模程序、字体和原始输入。首次打开 Godot 前先在本机生成校园、室内、人物、动物和配套索引。

1. 安装 64 位 Python 3.11（支持 3.9–3.12）与 C++17 编译器。macOS 安装 Xcode 命令行工具，Windows 安装带 C++ 桌面开发组件的 Visual Studio Build Tools 并打开 **x64 Native Tools Command Prompt**，或使用已加入 PATH 的 MinGW-w64 g++。
2. 在终端执行下列命令。也可[下载 main 源码 ZIP](https://github.com/HITORI111/HITWH-campus/archive/refs/heads/main.zip)，解压后在项目根目录执行最后一行。Windows 把最后一行换成 `py -3.11 tools/rebuild.py`。

```sh
git clone --depth 1 https://github.com/HITORI111/HITWH-campus.git
cd HITWH-campus
python3 tools/rebuild.py
```

3. 脚本在 `.bake-cache/` 建立隔离环境并安装依赖，首次需要联网。成功后用 [Godot 4.8 标准版](https://godotengine.org/download/archive/4.8-stable/) 导入 `game/project.godot`，按 F5 运行。Apple 芯片 Mac 也可直接执行 `./开发版漫游.command`，它会检查资源并准备引擎。

更新代码后再运行重建命令，输入和生成结果都未变时会跳过。若上次中断，重新运行即可。需要完整重算时加 `--force`。改场景前读[逐栋建模](docs/DEVELOPMENT.md#逐栋建模)，改剧情或活动前读[事件组织](docs/DEVELOPMENT.md#事件组织)。分支和 PR 约定见[提交规范](CONTRIBUTING.md)。

## 打包和发布

[Desktop builds](https://github.com/HITORI111/HITWH-campus/actions/workflows/desktop.yml) 按改动类型运行。

| 触发条件 | 检查与产物 |
| --- | --- |
| 向 `main` 提交或更新 PR | 在 Linux 上检查提交文件、Python 语法和 JSON，重建资源并确认工作区干净。不打包游戏。 |
| 推送到 `main` 或手动选择 **Run workflow** | 分别在 macOS 和 Windows 打包、解压并测试，保留构建产物。 |
| 推送 `v*` 标签 | 运行双平台完整检查，核对版本和校验值后发布。 |

PR 和主分支推送若只改 Markdown 或 `docs/`，会跳过游戏工作流。混合代码改动仍会触发检查。标签和手动运行不受此限制。需要在合并前测试安装包时，手动选择对应分支运行工作流。

双平台构建成功后在当次运行的 **Artifacts → desktop-macos / desktop-windows** 下载，测试包保留 14 天。玩家通常只需要 [Releases](https://github.com/HITORI111/HITWH-campus/releases)。

发布者在 `game/project.godot` 更新 `config/version`，同步说明和版本下载链接，提交并合并。在最新的 `main` 上创建对应的版本标签。假设配置里已经写入下一个版本，可用以下命令读取它并发布。

```sh
git switch main
git pull --ff-only
version=$(python3 -B tools/build_release.py --version)
git tag -a "v$version" -m "山海之间 v$version"
git push origin "refs/tags/v$version"
```

推送新的 `v` 标签会触发正式发布，标签与版本号不匹配时停止。macOS 和 Windows 运行器从同一次提交并行构建并解压，各自运行原生程序做无图形回归测试。Windows 测试路径包含中文和空格。两项通过后才上传同一次构建的两份 ZIP 及 `SHA256SUMS.txt`。已经发布的版本保留原标签。不要用相同标签覆盖旧包。

### 在本机复现双平台打包

按上面的源码环境准备 Apple 芯片 Mac。打包脚本会自动检查和重建资源。运行下面的命令。引擎和官方导出模板首次下载约 1.4 GB，下载后会核对 SHA-256。

```sh
python3 -B tools/build_release.py
cd dist/releases
shasum -a 256 -c SHA256SUMS.txt
```

如果已有 [Godot 4.8 标准导出模板](https://godotengine.org/download/archive/4.8-stable/)，将环境变量 `GODOT_TPZ` 指向该 `.tpz` 文件即可。脚本只提取 Windows x64 导出所需的文件。Mac 上会测试解压后的应用和 Windows 的资源包。要复核 Windows 原生程序，可在 Windows 的仓库根目录执行下面的命令。

```powershell
python -B tools/verify_release.py .\dist\releases\HITWH-0.8-Windows-x64.zip
```

在 Windows 电脑的项目根目录中也可以用 `python -B tools/build_release.py --target windows` 独立生成并验证 Windows ZIP。

没有 Python 时，可以在解压后的游戏目录直接运行以下 PowerShell 命令。测试会自行退出。检查日志末尾是否有 `FAILURES: 0`，并检查是否出现 `ERROR:`。

```powershell
$log = Join-Path $env:TEMP 'HITWH-verify.log'
Start-Process -FilePath .\HITWH.exe -ArgumentList "--headless --fixed-fps 60 --log-file `"$log`" -- --verify --ridge-width" -Wait
Get-Content -LiteralPath $log -Tail 12
```

无图形测试用于检查资源读取、室内外通行、交互和存档。它不测 Windows 显卡帧率。正式发布前也建议实际进入图书馆和宿舍，检查门、楼层图和中文显示。

## 建模和复测

日常开发使用 `tools/rebuild.py`。如需单独运行建模检查，可另建虚拟环境。公开版使用已提取的题字轮廓、校训石字形和相对机位表，保留照片所有者的原始文件在项目之外。Apple 芯片 Mac 还可运行以下检查。

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r tools/requirements.txt
python3 tools/rebuild.py --force
.venv/bin/python -B tools/roof_audit.py --baked
.venv/bin/python -B tools/garden_audit.py
.venv/bin/python -B tools/interiors/audit.py
./开发版漫游.command --headless --fixed-fps 60 -- --verify
```

只修改室内时可以在上述虚拟环境中单独运行 `.venv/bin/python -B tools/bake_interiors.py`。室内母版在 `tools/interiors/`，门和房间相对各自楼体定位。运行 `./开发版漫游.command --headless --fixed-fps 60 -- --verify --indoor` 检查入口与路线。

`game/scripts` 包含移动、交互、地图和渲染逻辑。`tools` 包含建筑、地形、角色和场景生成程序。`sources` 保存底图和地形输入。重建会改写本地的生成数据。

## 数据与引擎

地图数据 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，遵循 ODbL。地形使用 [Copernicus DEM](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/copernicus-dem)。包含经处理的 Copernicus Sentinel 数据（2026）。[Godot 许可](docs/GODOT-LICENSE.txt)和[第三方声明](docs/GODOT-COPYRIGHT.txt)。


角色资源中包含来自 [MakeHuman](https://static.makehumancommunity.org/about/license.html) 的 CC0 素材派生数据，来源记录见 [inputs.json](tools/students/core/inputs.json)。

游戏界面和楼宇标牌使用 [Noto Sans SC](https://github.com/google/fonts/tree/a85815a42757630ce188fdad368c2dfc444d4773/ofl/notosanssc)。游戏内的 `NotoSansSC.ttf.bin` 保留原始字体内容，随包附带 [SIL Open Font License 1.1](docs/NOTO-SANS-SC-LICENSE.txt)。
