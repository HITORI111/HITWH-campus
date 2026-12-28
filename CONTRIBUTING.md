# 一起开发校园

从最新的 `main` 开短分支。先在议题或 PR 中写清准备改的楼栋、区域或功能。多人同时修改同一栋楼时，先分好外立面、室内和交互各自负责的文件。一个 PR 只解决一个问题。

```sh
git clone --depth 1 https://github.com/HITORI111/HITWH-campus.git
cd HITWH-campus
git switch -c feature/library-entrance
python3 tools/rebuild.py
```

Windows 可用 `py -3.11` 代替 `python3`。环境准备和 Godot 导入见 [从源码运行](README.md#从源码运行)。没有写权限时先 fork，克隆自己的仓库，向本仓库的 `main` 提交 PR。已有完整克隆可以继续用，切换到本次精简之前的分支前请保存自己的修改。

## 改哪里

| 内容 | 维护位置 |
| --- | --- |
| 漫游、交互、渲染 | `game/scripts/` |
| 剧情、区域、穿搭、动物路线 | `game/data/story.json`、`zones.json`、`wardrobe.json`、`wildlife_routes.json` |
| 建筑、地形、室内 | `tools/` 下对应的建模模块、`tools/interiors/` 和 `sources/` |
| 人物模型、路线和动物模型 | `tools/students/`、`tools/promenades.py`、`tools/animals.py` |

调整脚本通常可直接运行。拉取新代码、切换分支或修改建模输入后，再执行 `python3 tools/rebuild.py`。遇到生成文件冲突，先核对建模代码和输入，再重新生成。手工编辑生成物会在下次重建时丢失。

## 提交前

1. 用 `git status --short` 和 `git diff --cached --stat` 检查改动。只提交源码、必要输入和说明。生成的模型、索引、安装包、临时截图、引擎、个人路径和私人采集资料留在仓库外。
2. 用 `python3 tools/rebuild.py --check` 检查 Git 索引。新增生成资源时，同步更新生成脚本、`tools/rebuild.py` 的输出清单与 `.gitignore`，确认干净克隆可以重建，重建后没有新增 Git 差异。需要直接签入的原始素材要说明来源、许可和体积。
3. 在 Godot 中实测受影响的路径。PR 写明改动范围、复现步骤、已验证的平台和已知问题。画面变化可把对比图贴在 PR 中。等待 macOS 和 Windows 构建及解包测试通过后再合并。

新增事件时要说明稳定 ID、触发条件、区域冲突、导航、撤场与读档行为，覆盖正常游玩、错过、异常退出和清理后的检查。
