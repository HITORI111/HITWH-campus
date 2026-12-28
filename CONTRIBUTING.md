# GitHub 提交规范

**一个分支解决一个问题，一个提交能单独说明和回退。** 每次改动都通过 Pull Request（PR）合入 `main`。保留现有历史和版本标签，不强推共享分支。

## 开始前

协作者和智能体先读[开发手册](docs/DEVELOPMENT.md)，根据任务查[进度记录](docs/DEVELOPMENT.md#任务与进度)、[建模与实拍对照](docs/DEVELOPMENT.md#逐栋建模)或[事件组织](docs/DEVELOPMENT.md#事件组织)。本页负责分支、提交和 PR 约定。

先看相关议题和未合并的 PR。多人改同一栋楼时，约定谁负责外立面、室内、入口和交互。涉及共享文件或数据格式，先说明要改的字段、依赖和兼容方式。工作区有别人的改动时，另开工作树或只暂存自己的变更。

从最新 `main` 建短分支，以小写英文和连字符命名。新功能用 `feature/library-entrance`，修复用 `fix/dorm-door`，文档用 `docs/setup`，代理任务沿用 `codex/<主题>`。

## 提交信息

标题采用 `类型(范围): 中文动词短句`。范围写功能、楼栋或模块。正文按需说明原因、依据、兼容影响和验证结果。影像无法确认的细节要标明估计范围，关联的议题号放在正文或 PR 中。

| 类型 | 何时用 | 标题示例 |
| --- | --- | --- |
| `feat` | 新增功能 | `feat(library): 增加二楼自习区导航` |
| `fix` | 修复错误 | `fix(dorm): 修复六公寓关门时夹住玩家的问题` |
| `refactor` | 保持行为不变的重构 | `refactor(interiors): 提取楼层定位函数` |
| `perf` | 性能改进 | `perf(render): 复用远景树木网格` |
| `test` | 补充验证 | `test(save): 覆盖活动撤场后的读档` |
| `docs` | 文档 | `docs(setup): 补充 Windows 重建步骤` |
| `build` / `ci` | 构建或自动检查 | `build(assets): 打包前重建地图资源` |

同一功能的代码、必要输入和回归测试可一起提交。无关格式化、其他楼栋改动和依赖升级分开提交。标题避免“更新一下”“最终版”等看不出改动的描述。

## 暂存、检查和推送

以下以修正图书馆入口为例。把路径换成本次实际修改的文件。多人共用一个文件时，用 `git add -p` 逐段选择。

```sh
git status --short
git add -- tools/bookhall.py
git diff --cached --stat
git diff --cached --check
git diff --cached
```

核对本页下方的仓库检查项，再提交并推送当前功能分支。

```sh
git commit -m "fix(library): 对齐图书馆入口台阶与通行面"
git push -u origin HEAD
```

误暂存时，用 `git restore --staged -- 文件路径` 撤销暂存，保留本地内容。不要用 `git add -f` 绕开生成物规则。严禁提交密钥、会话信息、私人路径、原始浏览器缓存或未获授权的资料。

## PR 与冲突处理

- PR 标题沿用提交格式。正文写清影响范围、复现路径、实际验证结果及未验证项。新增原始素材说明来源、许可和体积。截图直接附在 PR，调试日志和安装包不要混入提交。
- 根据改动验证。文档核对命令与链接，场景实测入口、碰撞和往返，性能改动附相同条件的前后数据，事件覆盖发现、交互、撤场与读档。检查失败先修复，推送补充提交后再看最新结果。
- 分支落后时，用 `git fetch origin` 和 `git merge origin/main` 合入主线。使用 fork 时以原仓库的 `upstream/main` 为准。冲突先核对双方意图，合并源文件后重建派生数据并复测，避免整文件覆盖他人的修改。
- 合并前核对目标分支、最终差异、评审意见和最新提交的检查结果。合入后发现回归，优先用 `git revert` 创建可审查的回退提交，走同样的 PR 流程。

## 公开仓库检查项

首次开发可用浅克隆，只下载当前版本。

```sh
git clone --depth 1 https://github.com/HITORI111/HITWH-campus.git
cd HITWH-campus
git switch -c feature/library-entrance
python3 tools/rebuild.py
```

Windows 可用 `py -3.11` 代替 `python3`。环境准备和 Godot 导入见 [从源码运行](README.md#从源码运行)。没有写权限时先 fork，克隆自己的仓库，向本仓库的 `main` 提交 PR。已有完整克隆可以继续用，切换到本次精简之前的分支前请保存自己的修改。

### 改哪里

| 内容 | 维护位置 |
| --- | --- |
| 漫游、交互、渲染 | `game/scripts/` |
| 剧情、区域、穿搭、动物路线 | `game/data/story.json`、`zones.json`、`wardrobe.json`、`wildlife_routes.json` |
| 建筑、地形、室内 | `tools/` 下对应的建模模块、`tools/interiors/` 和 `sources/` |
| 人物模型、路线和动物模型 | `tools/students/`、`tools/promenades.py`、`tools/animals.py` |

调整脚本通常可直接运行。拉取新代码、切换分支或修改建模输入后，再执行 `python3 tools/rebuild.py`。遇到生成文件冲突，先核对建模代码和输入，再重新生成。手工编辑生成物会在下次重建时丢失。

### 提交前

1. 用 `git status --short` 和 `git diff --cached --stat` 检查改动。只提交源码、必要输入和说明。生成的模型、索引、安装包、临时截图、引擎、个人路径和私人采集资料留在仓库外。
2. 用 `python3 tools/rebuild.py --check` 检查 Git 索引。新增生成资源时，同步更新生成脚本、`tools/rebuild.py` 的输出清单与 `.gitignore`，确认干净克隆可以重建，重建后没有新增 Git 差异。需要直接签入的原始素材要说明来源、许可和体积。
3. 在 Godot 中实测受影响的路径。PR 写明改动范围、复现步骤、已验证的平台和已知问题。画面变化可把对比图贴在 PR 中。普通 PR 等待源码检查和资源重建通过后再合并。只改 Markdown 或 `docs/` 时不触发游戏检查。合入 `main` 后核对双平台打包和解包测试。若改动涉及打包流程，可在 Actions 手动选择分支提前测试。

涉及事件时，按[事件验收](docs/DEVELOPMENT.md#事件验收)报告静态事件图、实际游玩、恢复与撤场结果。
