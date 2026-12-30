# 开发基线与版本身份

当前公开主线的日常校园画面基线是固定提交和标签，不以某个本机目录、截图或临时分支作为基线。

| 字段 | 值 |
| --- | --- |
| 基线标签 | `baseline/campus-daylight-2026-12-30` |
| 基线提交 | `02433520aac175c6bebac25beb4b4a911d0ae226` |
| 项目版本 | `0.8` |
| 公开仓库 | `https://github.com/HITORI111/HITWH-campus.git` |
| 渲染基线 | Godot 4.8，默认 Mobile，Compatibility 也有固定机位复拍 |

这个基线包含日常校园画面修正、室内采光、家具和植被调整、README 场景说明以及双渲染器画面检查。它是未发布的开发基线，不能写成 `v0.8` 正式包。

## 开始开发前

```sh
git fetch origin main --tags
python3 -B tools/verify_baseline.py --check-worktree --require-clean
python3 -B tools/rebuild.py --check
```

从公开主线创建分支。不要从旧的私有同步分支、历史 worktree、安装包或本机生成数据继续开发。

```sh
git switch main
git pull --ff-only
git switch -c codex/<topic>
```

`verify_baseline.py` 会检查以下内容。

- `origin` 是否指向公开 `HITORI111/HITWH-campus`
- 基线标签是否仍指向记录的提交
- 当前分支是否是基线提交的后代
- `game/project.godot` 版本是否仍与基线记录一致
- 工作树是否干净
- 关键源码是否存在

## 提交前

```sh
python3 -B tools/verify_baseline.py --check-worktree --require-clean
python3 -B tools/rebuild.py --check
python3 -B tools/rebuild.py --force
python3 -B tools/rebuild.py --check
git diff --check
```

完整重建后，受跟踪文件必须没有额外变化。生成的 `game/data`、截图、日志、安装包、引擎、本机缓存和私有原片不提交。画面改动还要运行带窗口的 `tools/render_audit.py`，并在 PR 中写明实际渲染器、机位和未验证项。

## 版本身份

日常启动脚本和子系统预览使用统一的运行时标识。

```text
HITWH v版本 · src提交 · clean/dirty · runtime
```

看到 `dirty` 时，不能把画面称为某个干净基线的结果。截图、性能数字和材质判断都要记录分支、提交、工作树状态、渲染器、画质、季节、时段和机位。

`v0.8` Release 是历史发布包。当前 `main` 基线是未发布开发状态。提升发布版本前，先更新 `game/project.godot`、README、发布说明和标签，不能只改 README 的版本文字。
