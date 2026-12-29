# 人物系统从零重建交接说明

本文件交给下一位人物系统智能体使用。它规定如何从已经合并的地图基线创建干净人物工作树，并从正式 Hero 竖切重新开始。开始前还必须阅读 [人物系统 v1 开发基线](CHARACTER_V1_BASELINE.md) 和 [正式 Hero 人物实现方案](CHARACTER_HERO_IMPLEMENTATION.md)。各阶段的视觉验收标准见[角色系统规范](CHARACTER_SYSTEM.md#9-视觉验收门槛)。

## 1. 目标

在最新地图基线之上，建立一套与旧 `student` 人物系统隔离的新 Hero 路径。第一阶段只完成一个达到参考图标准的正式 Hero 竖切，用户确认视觉方向后再扩展四体型、服装、固定 NPC、儿童族群和真人照片 NPC。

主规范是：

- `docs/CHARACTER_SYSTEM.md`
- `docs/CHARACTER_VISUAL_CORRECTION.md`
- `docs/CHARACTER_ASSET_LIBRARY.md`

## 2. 工作树和分支

确认地图更新和人物主规范均已合入公开仓库后，从最新 `origin/main` 创建独立工作树和人物分支。已有该工作树时，直接在其根目录核对分支和基线，避免重复创建。

```text
feature/character-hero-v1
```

不要直接在地图工作树里修改人物。旧人物未提交修改保留在原工作树或历史归档中，不复制到新 Hero 工作树。

## 3. 新系统目录

阶段 A 的实现只使用以下三个目录。

```text
game/character_v1/
  scenes/
  scripts/
  data/

assets/characters/hero_v1/
tools/characters_v1/
```

第一阶段在以下路径创建预览场景、装配器、角色目录和验证器。

```text
game/character_v1/scenes/character_preview_slice_v1.tscn
game/character_v1/scripts/hero_character_assembler.gd
game/character_v1/data/character_catalog_v1.json
tools/characters_v1/verify_character_v1.py
```

## 4. 禁止依赖的旧路径

新 Hero 代码不能引用以下旧路径。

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

旧 `student` 路径只能作为 Crowd 过渡或历史兼容。它不能提供正式 Hero 的身体、脸部或服装网格。

## 5. 第一阶段 Hero 竖切

第一阶段只完成一个 `male_standard` 成人体型。它必须包含：

- 真实成人比例的连续身体网格
- 有面部体积和折叠的正式头部
- 眼球、眨眼、眉毛、下颌和嘴部接口
- 至少三个正式表情
- 一个高质量发型
- 一套有厚度、褶皱和结构细节的上装、下装和鞋
- `idle`、`walk`、`wave`、`point`、`talk`
- 中性日光和自然白平衡
- Godot 正面、三分之二侧面、侧面、低角度、面部近景、全身和动作预览
- 保存、读取和装配失败回滚

预览场景只创建人物、相机、灯光和地面。不得加载 `campus.tscn`、`world.json`、地形、建筑、剧情、区域或校园碰撞数据。

当前截图 `references/characters/current_preview_slice_failed.png` 是失败基线。风格参考图使用 `style_reference_id: character_style_reference_01`，本地文件为 `references/characters/character_style_reference_01.png`。两张图片只保存在本地忽略目录。

## 6. 正式契约

成人使用 `HITWH_Humanoid_v1`。四种体型在第一阶段之后扩展：

- `male_standard`
- `female_standard`
- `male_broad_tall`
- `female_tall`

体型差异在 Blender 作者端烘焙到身体和服装网格。运行时不能用非均匀缩放修复体型或服装穿插。

脸型共享拓扑、UV、眼球、泪线、睫毛、牙齿、表情和口型接口。基础表情集合 `HITWH_FaceExpression_v1` 包含：

- `neutral`
- `smile`
- `disdain`
- `tired`
- `surprised`

这五个 ID 是 v1 基线。后续表情通过新增稳定 ID 和版本化表情目录扩展。不能重命名已有 ID，也不能把表情数量写死在运行时代码中。

## 7. 智能体工作顺序

1. 阅读 `AGENTS.md`、`CONTRIBUTING.md`、[开发手册](DEVELOPMENT.md)、[角色系统规范](CHARACTER_SYSTEM.md)、[人物素材库](CHARACTER_ASSET_LIBRARY.md)、[视觉纠偏说明](CHARACTER_VISUAL_CORRECTION.md)、[开发基线](CHARACTER_V1_BASELINE.md)、[Hero 实现方案](CHARACTER_HERO_IMPLEMENTATION.md)和本交接说明。
2. 检查地图基线提交和人物工作树是否干净。
3. 冻结骨骼、拓扑、UV、收口和资产命名。
4. 制作一个正式 Hero GLB 和 `.asset.json`。
5. 接入新的 `hero_character_assembler.gd`。
6. 做面部、服装、动作和 Godot 有窗口检查。
7. 用户确认后扩展四体型和一套服装适配。
8. 再扩展更多 NPC、儿童和真人照片路线。

## 8. 禁止事项

- 不把胶囊体、球体或旧学生网格当作 Hero 最终模型
- 不继续打磨旧 `WardrobeStore` 来满足 Hero 目标
- 不用 UI、颜色或标签掩盖模型质量问题
- 不在正式 Hero 资产完成前扩展大量服装和 NPC
- 不把静态数据检查通过写成视觉验收通过
- 不把本地参考图或失败截图提交到公开仓库
- 缺少正式资产时报告阻塞，不制作会被误认为最终效果的占位模型

## 9. 交付证据

- GLB 导入结果
- 骨骼父子层级、rest pose 和权重报告
- 表情和口型报告
- 正面、三分之二侧面、侧面和低角度画面
- `neutral`、微笑和一个负面表情画面
- `idle`、`walk`、`wave`、`point`、`talk` 画面
- 上装、下装和鞋的穿插检查
- 保存、读取和失败回滚结果
- Godot 有窗口运行记录
- 未验证的动作、平台、表情和性能项目

## 10. 验收命令

以下命令在新验证器和场景创建后从人物工作树根目录运行。`godot` 指 Godot 4.8 可执行文件。验证器应包含骨骼父子关系、rest pose、权重和旧依赖检查。窗口预览需单独核对画面。

```bash
python3 -B tools/characters_v1/verify_character_v1.py
godot --path game --scene res://character_v1/scenes/character_preview_slice_v1.tscn
python3 -B tools/rebuild.py --check
git diff --check
```

正式 Hero 竖切没有通过用户视觉验收前，保持 `Character Preview Slice v1` 未完成状态，不扩大开发范围。
