# 仓库协作约定

开始前读[开发手册](docs/DEVELOPMENT.md)和[提交规范](CONTRIBUTING.md)。手册是协作者与智能体共用的开发要求。不要假定本机有额外的 skill、照片、缓存或未合并的代码。

人物、换装、面部、动画、头发、布料和 NPC LOD 按 [角色系统规范](docs/CHARACTER_SYSTEM.md) 处理。资产登记和真人照片特殊 NPC 按 [人物素材库](docs/CHARACTER_ASSET_LIBRARY.md) 处理。旧 `student` 路径只作为 Crowd 过渡，不能把它当作正式 Hero 资产。开始人物开发前读[重建交接说明](docs/CHARACTER_REBUILD_HANDOFF.md)列出的六份规范。阶段 A 只做 `male_standard` 的 `Hero Visual Vertical Slice v0`，用户确认画面后才进入 `Character Preview Slice v1`。

1. 先查 [GOAL](GOAL.md)、[TODO](TODO.md)、[DONE](DONE.md) 中与任务相关的目标、待办和验证记录。检查工作树、议题和开放 PR，保留他人的修改。每个功能单独建分支，经 PR 合入。保留历史和版本标签。
2. 楼体、室内、入口和地形改动先读[逐栋建模](docs/DEVELOPMENT.md#逐栋建模)。改前留基准，改后同机位复拍，区分实拍和推断。缺图侧沿用本楼的窗型、轴线和分组规则。检查通行、碰撞与开口。
3. 事件、剧情、NPC、区域、小游戏、临时布景、存档或输入改动先读[事件组织](docs/DEVELOPMENT.md#事件组织)。使用稳定 ID、统一目标和交互焦点。临时活动由会话登记、清理和回滚。缺少框架或验证时先补齐，不得绕过。仅传送或直接调用处理函数不足以验收。
4. 修改源文件与必要输入，保留字体、卡片、手写剧情和建模输入。禁止提交缓存、构建包、生成的二进制与索引、私人影像、密钥和本机路径。
5. 提交前检查暂存差异，运行 `python3 -B tools/rebuild.py --check` 和[适用的验证](docs/DEVELOPMENT.md#重建与验收)。改变生成流程须从干净源码完整重建，确认没有额外变更。交接时写明实际结果、未测项和合并状态。
