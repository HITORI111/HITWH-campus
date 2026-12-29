# 0.8 开发目标

[开发手册](docs/DEVELOPMENT.md#任务与进度) · [待办](TODO.md) · [核验记录](DONE.md) · [协作规范](CONTRIBUTING.md)

让协作者从公开源码直接重建可玩的校园。仓库保留生成器、运行逻辑、校验和必要输入。构建不依赖本地网页、照片、场景包或个人工作路径。

- 学子餐厅恢复四层，沿用校园材质和光照，能走楼梯、乘扶梯和客梯，从取餐走到回收。
- 教学楼按楼层组织通行，支持投影、座位和客梯。宁学楼采用五层双庭、东门接二层的方案。
- 六公寓采用六人间和旧化材质，低层公寓复用楼层，高层公寓接通客梯。从楼外可以看见部分宿舍的生活陈设。
- 普通门全部手动开关，南门三拱、铁艺和门房细化。不同玩法使用同一套 F 焦点，切换地点能清理临时状态。
- 按公开 PR、主线双平台验证、版本标签的流程发布。玩法及复现范围见 [README](README.md)。

## 人物系统目标

人物系统按 [角色系统规范](docs/CHARACTER_SYSTEM.md) 和 [人物素材库](docs/CHARACTER_ASSET_LIBRARY.md) 开发。长期目标包括半写实与二次元之间的 3D 人物、四种成人体型、预设脸型、有限眼妆和颜色、可叠加的微表情、模块化服装和 Hero/Near NPC/Crowd 三档资源。

阶段 A 先交付 [Hero Visual Vertical Slice v0](docs/CHARACTER_HERO_IMPLEMENTATION.md)。用一个 `male_standard` 角色检查脸部、头发、服装和动作。用户确认视觉方向后，再进入四体型的 `Character Preview Slice v1`。后续扩展范围见[人物开发基线](docs/CHARACTER_V1_BASELINE.md)。
