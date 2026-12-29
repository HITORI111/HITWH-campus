# 人物系统 v1 开发基线

本文件定义正式 Hero 人物系统的干净开发基线。它用于地图基线合并后创建人物分支，也用于阻止旧 `student` 系统继续影响新 Hero 开发。

## 1. 基线状态

人物系统 v1 必须从以下状态开始：

```text
公开地图基线已合并
    ↓
公开人物主规范已合并
    ↓
干净工作树
    ↓
feature/character-hero-v1
    ↓
Hero Visual Vertical Slice v0
```

当前私有工作区中的旧人物未提交改动不能直接作为人物 v1 工作树。它们保留在原工作树或历史归档中，用于回溯和 Crowd 过渡。

## 2. 开始前检查

智能体开始人物 v1 前必须确认：

- 地图更新和人物主规范均已合入公开 `main`，并记录两次合并的提交号
- 工作树没有未记录的地图或人物改动
- `docs/CHARACTER_SYSTEM.md` 是当前人物主规范
- `docs/CHARACTER_VISUAL_CORRECTION.md` 已阅读
- `docs/CHARACTER_HERO_IMPLEMENTATION.md` 已阅读
- `docs/CHARACTER_ASSET_LIBRARY.md` 已阅读
- 参考图 ID 为 `character_style_reference_01`
- 当前目标是 `Hero Visual Vertical Slice v0`

如果地图基线或授权资产不完整，停止在基线检查，不开始大规模人物实现。

## 3. 新人物目录

正式 Hero 使用独立目录和独立验证入口。

```text
game/character_v1/
  scenes/
  scripts/
  data/

assets/characters/hero_v1/
tools/characters_v1/
```

第一阶段目标入口如下。

```text
game/character_v1/scenes/character_preview_slice_v1.tscn
game/character_v1/scripts/hero_character_assembler.gd
game/character_v1/data/character_catalog_v1.json
tools/characters_v1/verify_character_v1.py
```

这些文件由人物 v1 开发创建。旧原型入口不承担正式 Hero 功能。

## 4. 旧系统隔离

旧系统可以留在仓库中用于 Crowd 和历史兼容，但新 Hero 代码不能引用以下路径：

```text
game/scripts/wardrobe_store.gd
game/scripts/figure.gd
game/scripts/figure_library.gd
game/scripts/character_prototype_assembler.gd
game/data/people.bin
game/data/wardrobe.json
tools/students/
game/character_prototype.tscn
HITWH_CharacterPrototype_v2
```

新验证器必须扫描 `game/character_v1/`、`tools/characters_v1/` 和新预览场景，发现旧依赖时直接失败。预览只创建人物、相机、灯光和地面，不加载 `campus.tscn`、`world.json`、地形、建筑、剧情、区域或校园碰撞数据。

旧 `student` 路径的存在不会自动影响新系统。新系统必须满足没有旧依赖、没有旧数据读取、没有旧装配器调用和没有旧验收入口这四个条件。

## 5. 人物 v1 的阶段门

### 阶段 A

完成一个正式 `male_standard` Hero。用户确认画面前，不扩展四体型和大量服装。

### 阶段 B

在阶段 A 通过后扩展四种成人体型、预设脸型、两种发型、两种眼妆和一套四体型服装。

### 阶段 C

在阶段 B 通过后扩展固定 NPC、更多服装、Near NPC/Crowd 资源和儿童族群。

真人照片特殊 NPC 放在更后阶段，必须先完成许可和正式绑定。

## 6. 基线验收

人物 v1 工作树达到可开发状态需要满足：

- 分支基于地图合并后的干净提交
- 新目录和新验证入口已经创建
- 旧依赖扫描通过
- 角色资产来源、许可证和清单字段已经确定
- 第一阶段 Hero 资产缺口已经列出
- 当前没有把旧预览画面写成正式视觉通过

基线文档本身不代表 Hero 资产完成。它只确认智能体开始工作时不会继续沿用旧路径。
