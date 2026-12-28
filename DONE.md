# 0.8 核验记录

[开发手册](docs/DEVELOPMENT.md#任务与进度) · [目标](GOAL.md) · [待办](TODO.md) · [发布流水线](https://github.com/HITORI111/HITWH-campus/actions/workflows/desktop.yml)

## 2026-12-28 公开源码

- 默认重建 30 套室内布局，覆盖 32 栋楼、33 个入口。六公寓分两个入口，十三和十四公寓分别按同楼型复用。部分教学楼和公寓按代表区域布置，尺寸与房间顺序未经逐间测绘。
- 学子餐厅一楼有木屋卡座、面包房、水果超市和西餐区，二楼有饺子园，三楼有称重区和清真餐厅，四楼有自选区和团圆厅。1,400 个座位为游戏建模数量。四部扶梯连接一至三层，客梯和两端步梯通四层。进门和侧厅开关门、取餐、坐下放盘、用餐、起身和回收使用同一交互焦点。
- 六公寓一侧为通长桌、六凳与两张上铺，另一侧为两组上下铺。17 栋公寓有 1,260 扇窗复用六种立体陈设。窗景只供外部观察。南校门三条通道双向实走，闸机为固定布景。
- 宁学楼按五层双庭重新拟合，二层东门接校园，北侧保留圆形报告厅。明学楼、功学楼沿用本项目的楼体和分层教室。其他教学科研楼使用各自的楼层和代表性展廊、教室。主楼地下层走楼梯。
- 游戏不保存门扇、餐盘、乘梯和入座等临时状态。离楼或切换地点时释放。旧剧情、换装和画质设置继续使用原文件。

## 验证

Apple 芯片 Mac 上使用 Godot 4.8 运行正式角色控制和物理检测。全场通过 33 处入口，766,615 个模拟步，772 次房间区域核对和 3,397 次门操作或门禁检查。85 次客梯到站含一次跳过乘梯过程，另有 8 次扶梯乘坐。测了 87 条行人路线、活动与日常切换、旧存档重载、楼体移动及复位。Windows 与 macOS 安装包的结果以对应提交的 Actions 记录为准。

```sh
python3 -B tools/rebuild.py --check
python3 -B tools/rebuild.py
godot --headless --path game --fixed-fps 60 -- --verify --ridge-width --all-stops
godot --headless --path game --fixed-fps 60 -- --verify --indoor --indoors=food
godot --headless --path game --fixed-fps 60 -- --verify --indoor --dining-trip --all-stops
```

将 `godot` 换成本机 Godot 4.8 可执行文件的路径。也可用 [试玩说明](docs/PLAY.md) 从游戏里手动复现。
