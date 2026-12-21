# 《南华里七号》（Project Nanhua-07）开发与资产规范

本文保留第一章的坐标、建模和导出约定。当前可玩构建已经扩展为三章、22 条线索和三种结局，完整产品范围以 [docs/PRD.md](docs/PRD.md) 与 [README.md](README.md) 为准。

## 1. 工程目录结构
```
nanhua-07/
├── BUILD_SPEC.md
├── README.md
├── CHANGELOG.md
├── LICENSE
├── assets/
│   ├── logo.svg                        # README 标志
│   └── screenshots/                    # 实机截图的 README 副本
├── docs/
│   ├── PRD.md                          # 与当前工程对齐的产品需求文档
│   ├── 01-剧本与3D资产清单.md          # 第一章剧本与资产设计稿
│   ├── 02-完整版三章剧本与NPC怪物设计.md
│   └── acceptance.txt                  # 无界面验收记录
├── assets_src/
│   ├── build_props.py                  # Blender 5.0.1 核心民俗与旧楼道具建模脚本
│   ├── build_architecture.py           # Blender 5.0.1 建筑氛围件与材质贴图生成脚本
│   ├── build_v2_assets.py              # 三章新增模型
│   ├── render_preview.py               # Blender 资产总览图渲染脚本
│   └── assets_preview.png              # 第一章资产总览预览图
└── game/                               # Godot 4.6 项目根目录
    ├── project.godot
    ├── assets/
    │   ├── models/                     # 29 个带纹理与 PBR 材质的 .glb
    │   ├── textures/                   # 建筑表面 PBR 贴图（水磨石、剥落墙皮、旧木地板、潮湿砖）
    │   ├── audio/                      # 程序化生成的 .wav 环境与交互音效
    │   ├── voice/                      # 公开版电台提示音 broadcast / tape / sos
    │   └── ui_theme.tres               # 全局 Theme，字体由 theme.gd 选择系统中文字体
    ├── scenes/                         # MainMenu 与 Chapter01–Chapter03
    └── scripts/                        # 关卡、玩家、追逐、存档、结局与回归脚本
```

## 2. 统一坐标与单位体系（与《01-剧本与3D资产清单.md》一致）
- 单位：米（m），右手系，+Y 轴向上，+X 轴向东/右，+Z 轴向南/前深。
- 第一章 4 个相连空间 AABB（严格拼接，门洞对齐贯通）：
  - **空间 01（404 室客厅与神龛）**：X `[0.00, 5.40]`, Y `[0.00, 3.10]`, Z `[0.00, 4.80]`
    - 门 01（西墙 X=0.00, Z `[1.80, 2.70]`, 高 2.05m）→ 空间 02 走廊
    - 门 02（北墙 Z=0.00, X `[3.60, 4.50]`, 高 2.05m）→ 空间 03 次卧/旧书房
    - 暗格入口（南墙 Z=4.80, X `[1.20, 2.00]`, Y `[0.00, 1.10]`）
  - **空间 02（4 层筒子楼阴暗走廊）**：X `[-2.20, 0.00]`, Y `[0.00, 3.00]`, Z `[-1.00, 7.60]`
    - 门 01（东墙 X=0.00, Z `[1.80, 2.70]`）→ 空间 01
    - 403 室锁闭木门（东墙 X=0.00, Z `[5.20, 6.10]`）
    - 门 04（北墙 Z=-1.00, X `[-1.55, -0.65]`）→ 空间 04 后楼梯间与天井
  - **空间 03（次卧 / 旧书房）**：X `[1.80, 5.40]`, Y `[0.00, 3.00]`, Z `[-3.40, 0.00]`
    - 门 02（南墙 Z=0.00, X `[3.60, 4.50]`）→ 空间 01
  - **空间 04（后楼梯间与天井）**：X `[-4.20, 0.00]`, Y `[0.00, 6.20]`, Z `[-5.00, -1.00]`
    - 门 04（南墙 Z=-1.00, X `[-1.55, -0.65]`）→ 空间 02
    - 折返楼梯、中央青石井口铁栅、晾衣红线、通向暗渠的铁栅暗门

## 3. Blender 5.0.1 建模与 .glb 导出规范
- 严禁单立方体糊弄：每件道具须由多部件组合、倒角（Bevel）和清晰轮廓细节构成。
- 兼容 Blender 5.0.1 API：
  - 不要使用已移除的 `ShaderNodeTexMusgrave`，使用 `ShaderNodeTexNoise`。
  - Principled BSDF 接口使用 `Specular IOR Level`、`Roughness`、`Metallic`、`Emission Color`、`Emission Strength`。
  - 为了让 `.glb` 在 Godot 4 中呈现真实纹理（而非纯色），请用 Python 生成程序化 PBR 图像贴图（木纹、剥落红漆、青瓷、粗陶、生锈铁艺、水磨石、旧纸字迹、钟盘刻度等）并写入 `bpy.data.images`（调用 `img.pack()`），连接到 Principled BSDF 的 `Base Color` / `Roughness` / `Normal Map`，确保导出 `.glb` 时自动打包贴图。
- 导出设置：`bpy.ops.export_scene.gltf(filepath=..., export_format='GLB', use_selection=True, export_yup=True, export_apply=True, export_materials='EXPORT', export_texcoords=True, export_normals=True, export_tangents=True)`。
- 模型原点：落地道具原点放在底面中心 `(0, 0, 0)`，挂壁/吊灯原点放在安装面中心，方便 Godot 4 精确摆放。

## 4. 中文字体与 Godot 4.6 规范
- 公开版不捆绑字体文件，也不再保留 `game/assets/fonts/`。`game/scripts/theme.gd` 使用 SystemFont，按 `PingFang SC`、`Microsoft YaHei`、`Noto Sans CJK SC`、`WenQuanYi Micro Hei` 的顺序选用系统中文字体，保证菜单、准星提示、线索弹窗、笔记本、独白字幕和结局画面可读。
- Godot 版本：4.6（`config/features=PackedStringArray("4.6", "Forward Plus")`）。
- 人物关系统一：统一使用「周默是陈伯远的远房表侄，称陈伯远为表舅」。
- 第一章坐标验收仍按本文第 2 节执行。全作验收改为：
  1. `Godot --headless --path game --import` 完成导入；
  2. 加载主菜单与三章场景时无 GDScript 语法错误、无资源缺失；
  3. `godot --headless --path game --script res://scripts/headless_check.gd` 达到 970 项检查、0 失败；
  4. 三章可贯通，22 条线索可收录，三种结局《潮落归港》《替身借命》《灯花不落》均可触发。
