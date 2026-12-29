# 正式 Hero 人物实现方案

本文件规定 `Hero Visual Vertical Slice v0` 的正式实现目标。它是人物 v1 的第一条竖切，也是用户确认美术方向前唯一允许扩大的范围。

## 1. 目标

制作一个达到用户参考图风格的正式成人 Hero，并在 Godot 中完成近景、动作、表情和服装检查。

参考图的共同视觉特征如下：

- 真实成人人体比例
- 真实与二次元之间的半写实 3D 风格
- 有眼窝、鼻梁、颧骨、嘴唇、下颌和脸部折叠的人脸
- 有方向、有层次的块面发束
- 有厚度、褶皱、缝线、领口、袖口、口袋和鞋底的服装
- 中性日光和自然白平衡
- 近景仍然可以看出面部体积和服装结构

本地参考图使用：

```text
style_reference_id: character_style_reference_01
references/characters/character_style_reference_01.png
```

图片只保存在本地忽略目录，不提交到公开仓库。

## 2. 第一条竖切的范围

第一阶段使用 `male_standard`，包含：

- 连续身体网格
- 正式头部网格
- 眼球和眼部支撑网格
- 眨眼、眉毛、下颌和嘴部接口
- 一个正式发型
- 一套正式上装
- 一套正式下装
- 一套正式鞋
- `neutral`、`smile`、`disdain` 至少三种可读表情
- `idle`、`walk`、`wave`、`point`、`talk`
- 中性日光和自然白平衡
- Godot 有窗口预览

四种体型、四个脸型、更多服装、固定 NPC 和儿童角色属于后续阶段。

## 3. 正式资产契约

### 3.1 骨骼

正式成人角色使用 `HITWH_Humanoid_v1`。必须完成：

- root、hips、spine、chest、neck、head
- 肩、上臂、前臂、手
- 手指
- 大腿、小腿、脚、脚趾
- 眼球和 jaw
- 头发辅助骨骼
- 衣物辅助骨骼

导出必须检查父子层级、rest pose、坐标方向、脚底高度和每顶点最多四个有效权重。

### 3.2 角色定义

正式角色使用 `HITWH_CharacterDefinition_v1` 语义数据。至少包含：

- `actor_id`
- `character_family`
- `rig_contract`
- `body_id`
- `face_id`
- `eye_id`
- `makeup_id`
- `hair_id`
- `expression_id`
- `expression_set_version`
- 颜色预设
- 服装槽位
- 角色定义版本

存档只保存语义字段，不保存临时场景树。

### 3.3 资产清单

每个 GLB 都要有 `.asset.json`，至少记录：

- 稳定 `asset_id`
- `rig_contract`
- 适用体型
- Hero、Near NPC、Crowd 格式
- rest pose
- 材质和颜色通道
- 身体遮罩
- LOD
- 布料固定点和碰撞代理
- 来源、生成器、输入和许可证
- `status`

正式 Hero 只能使用 `validated` 或 `released` 资产。

## 4. 面部实现

### 4.1 预设脸型

脸型共享拓扑、UV、眼球、泪线、睫毛、牙齿、表情和口型接口。玩家选择预设，不使用任意五官滑块。

### 4.2 表情分层

- 骨骼层负责眼球、眨眼、视线、眉毛和下颌
- corrective BlendShape 负责嘴角、脸颊、嘴唇和表情体积
- 口型层使用固定语义通道
- 微表情层使用低幅度、短时长和可取消的叠加

`HITWH_FaceExpression_v1` 的五个基线 ID 是：

```text
neutral
smile
disdain
tired
surprised
```

后续表情只能通过新增稳定 ID 和版本化目录扩展。已有 ID 和语义不能重命名。

## 5. 服装实现

第一阶段制作一套上装、一套下装和一套鞋。每个部件必须检查：

- 肩和腋下
- 胸口、腰和胯
- 膝部、裤脚和裙摆
- 脚踝、鞋面和鞋底
- 背包、挂证和配饰挂点

身体被服装覆盖的区域使用身体遮罩或替换网格处理。运行时整体缩放不能作为穿插修复方法。

## 6. 运行时模块

正式 Hero 必须通过新 `character_v1` 路径创建。

```text
CharacterDefinition
    ↓
HeroCharacterAssembler
    ├── AnimationController
    ├── FaceController
    ├── ClothController
    └── CharacterLOD
```

新装配器不能调用旧 `WardrobeStore`、`figure.gd` 或 `student` 网格。

## 7. Godot 预览

第一阶段场景必须支持：

- 正面
- 三分之二侧面
- 侧面
- 低角度
- 全身
- 面部近景
- idle、walk、wave、point、talk
- `neutral`、微笑和一个负面表情

调试文字可以存在，但不能遮挡角色、脸部或服装。默认相机必须能看清近景细节。

## 8. 交付证据

阶段 A 交付必须包含：

1. Hero GLB 和 `.asset.json`
2. 骨骼、权重和 rest pose 报告
3. 面部和表情报告
4. 服装穿插报告
5. 正面、三分之二侧面、侧面和低角度画面
6. 表情和动作画面
7. Godot 有窗口运行记录
8. 保存、读取和失败回滚结果
9. 未验证范围

静态脚本通过不能代替画面验收。用户没有确认阶段 A 前，不进入四体型扩展。

## 9. 完成后的扩展顺序

1. 用户确认阶段 A 视觉方向。
2. 扩展四种成人体型。
3. 扩展四个脸型、两种发型和两种眼妆。
4. 完成一套四体型服装。
5. 建立 Hero、Near NPC 和 Crowd 资源。
6. 扩展固定 NPC。
7. 建立儿童人物族群。
8. 最后处理真人照片特殊 NPC。

## 10. 阻塞处理

如果缺少正式 Hero 输入、授权资产、绑定工具或必要的 GLB，不得用粗糙占位模型伪装完成。应报告具体阻塞、缺少的证据和下一步需要的资产。
