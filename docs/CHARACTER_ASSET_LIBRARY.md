# 人物素材库

人物素材库保存可重建输入、资产元数据、许可证和运行时交付物。它记录正式 `HITWH_Humanoid_v1` 角色和后续特殊 NPC 的来源及适配状态。旧 `HITWH_CharacterPrototype_v2` 条目只用于历史接口验证，相关文件已归档到 `private-archive/characters/legacy-prototype-v2/`。正式 Hero 资产必须通过 `character_v1` 装配，并达到 `validated` 或 `released` 状态。

## 目录边界

阶段 A 的 Hero 资产和清单放在 `assets/characters/hero_v1/`，角色索引使用 `game/character_v1/data/character_catalog_v1.json`，工具放在 `tools/characters_v1/`。下列通用布局用于后续整合，独立预览不读写校园数据。

```text
assets/characters/                    允许进入公开仓库的运行时资产和清单
assets/characters/licenses/           许可证、署名和来源记录
game/data/character_asset_library.json 稳定目录索引，不保存临时场景树

private-archive/characters/           私有 Blender 工程、原始下载包和照片来源
private-archive/characters/photo-references/
private-archive/characters/raw-downloads/
```

原始真人照片、未经许可的下载包、Blender 缓存、烘焙中间文件和本地导入缓存不能进入公开仓库。公开目录只保留运行时需要的 GLB、纹理、材质、LOD 和可重建清单。

## 稳定 ID

资产 ID 使用小写 ASCII 和下划线，禁止把显示名称、场景树路径、文件哈希或照片文件名当作角色身份。

```text
body.male_standard.v1
face.soft.v1
hair.soft_bob.v1
makeup.peach.v1
top.school_blazer.v1
bottom.pleated_skirt.v1
shoe.loafers.v1
npc.special_liu_an.v1
```

角色定义只引用 `body_id`、`face_id`、`hair_id`、服装槽位 ID、颜色预设 ID 和契约版本。资产文件名可以包含构建变体，但必须在清单中回指稳定 ID。

## 单个条目的元数据

每个资产条目写入对应阶段的目录索引，并提供同名 `.asset.json` 清单。下例用于说明通用字段，状态为 `prototype` 的示例不能用于正式 Hero。

```json
{
  "asset_id": "top.school_blazer.v1",
  "family": "clothing",
  "slot_id": "top",
  "character_contract": "HITWH_Humanoid_v1",
  "prototype_compatible": true,
  "body_templates": ["male_standard", "female_standard", "male_broad_tall", "female_tall"],
  "formats": {"hero":"glb", "near_npc":"glb", "crowd":"glb"},
  "materials": ["material.school_blazer.neutral_daylight.v1"],
  "body_mask": "torso_arms",
  "rest_pose": "HITWH_Humanoid_v1_default",
  "cloth": {"enabled": false, "fallback_pose":"bound_static"},
  "source": {"kind":"procedural_or_blender", "path":"private-archive/characters/..."},
  "license": {"id":"license-record-id", "redistribution":"verified"},
  "build": {"generator":"tools/...", "inputs":["..."], "version":"..."},
  "status":"prototype"
}
```

阶段 A 只检查 `male_standard`。四体型适配从阶段 B 开始，届时服装必须列出四种体型的适配状态。缺少任一体型时只能标记为 `partial`，不能进入默认换装集合。布料条目必须声明固定点、碰撞代理、模拟区域和关闭模拟后的回退姿态。

## 资产状态

```text
planned       只有定义和占位
prototype     程序化或临时网格，供接口验证
authoring     Blender/MPFB 制作中，不能进入运行时包
validated     GLB、权重、材质、表情、服装穿插和三档 LOD 已检查
released      已进入公开构建并有许可证记录
deprecated    保留历史兼容，禁止新增引用
```

`HITWH_CharacterPrototype_v2` 只能引用 `prototype` 或更高状态，并且只属于历史原型。正式 Hero 角色只能引用 `validated` 或 `released` 状态，并从 `character_v1` 装配路径加载。

## 真人照片特殊 NPC

照片路线单独建立 `npc.special_<id>.v1` 条目。清单记录照片使用许可、知情同意、来源范围、人工确认的非敏感特征、选择的体型模板、重建输入和删除策略。照片原片与中间工程放在私有目录，公开仓库只保留重新制作后的 GLB、材质、清单和许可证记录。

照片来源不能成为 `actor_id`、存档字段或事件目标 ID。特殊 NPC 仍使用稳定 `actor_id`、`region_id` 和事件注册表。参考照片中的泛黄滤镜不能进入材质基线，统一用项目中性日光校准。

## 交付检查

阶段 A 按[正式 Hero 人物实现方案](CHARACTER_HERO_IMPLEMENTATION.md)验收单人体型、至少三个表情和一套服装。下列四体型、五个表情及多档资源检查按[各阶段范围](CHARACTER_V1_BASELINE.md)执行，不提前扩大制作范围。

1. 稳定 ID、槽位、契约版本和许可记录齐全。
2. GLB 能在 Godot 中导入，骨骼和 rest pose 与契约一致。
3. 服装在四种体型上检查肩、腋下、腰、胯、裙摆、裤脚和鞋底边界。
4. 面部预设能在 `neutral`、`smile`、`disdain`、`tired`、`surprised` 下保持可读。
5. Hero、Near NPC 和 Crowd 资源齐全，关闭布料和面部通道后有明确回退。
6. 阶段 A 之后运行 `tools/characters_v1/verify_character_v1.py` 和新的 Godot 预览入口。旧验证脚本已归档，只能用于历史恢复。
7. 完整重建前运行 `python3 -B tools/rebuild.py --check`，确认没有把本地缓存或私有原片加入公开树。
