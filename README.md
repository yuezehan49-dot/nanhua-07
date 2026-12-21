<div align="center">
  <img src="assets/logo.svg" alt="南华里七号 · Nanhua-07" width="720">
  <p>1998 年 11 月 15 日凌晨，榕城。记者周默循着表舅陈伯远撕剩半页的挂号信，回到南华里七号四楼。</p>
</div>

<p align="center">
  <img alt="Godot 4.6" src="https://img.shields.io/badge/Godot-4.6-478CBF?logo=godotengine&logoColor=white">
  <img alt="GDScript" src="https://img.shields.io/badge/GDScript-typed-355570">
  <img alt="3D first person" src="https://img.shields.io/badge/3D-第一人称-1F6F6A">
  <img alt="Forward+" src="https://img.shields.io/badge/Renderer-Forward%2B-5B4B8A">
  <img alt="Three chapters" src="https://img.shields.io/badge/Chapters-3-8A3A30">
  <img alt="Three endings" src="https://img.shields.io/badge/Endings-3-B43328">
  <img alt="22 clues" src="https://img.shields.io/badge/Clues-22-C4924A">
  <img alt="MIT" src="https://img.shields.io/badge/License-MIT-3D3D3D">
</p>

<p align="center">
  <a href="docs/PRD.md">产品需求文档</a> ·
  <a href="BUILD_SPEC.md">第一章工程规范</a> ·
  <a href="docs/02-完整版三章剧本与NPC怪物设计.md">三章设计稿</a> ·
  <a href="CHANGELOG.md">版本日志</a> ·
  <a href="assets_src/README.md">资产重建</a> ·
  <a href="LICENSE">MIT</a>
</p>

《南华里七号》（Project Nanhua-07）是一部可在 Godot 4.6 中直接打开的 3D 第一人称民俗悬疑作品。玩家扮演《榕城晚报》记者周默，在停电后的筒子楼里调查、收集 22 条线索、解开民俗机关，并在井底水鬼与纸童的追逐中做出结局抉择。当前公开版包含主菜单、三章可玩场景和三种结局；对白保留完整中文文本，电台段落使用可再分发的合成提示音。

---

## 目录

1. [项目截图](#1-项目截图)
2. [安装与运行](#2-安装与运行)
3. [功能排期](#3-功能排期)
4. [生成结果示例](#4-生成结果示例)
5. [核心流程](#5-核心流程)
6. [技术栈](#6-技术栈)
7. [项目结构](#7-项目结构)
8. [接口方式](#8-接口方式)
9. [测试方式](#9-测试方式)
10. [相关文档与许可](#10-相关文档与许可)

---

## 1. 项目截图

下列五张图都是 `game/scripts/capture.gd` 从 Godot 4.6 真实视口拍下的 1280×720 画面，没有后期拼贴。原始文件仍保存在 `docs/v2_screenshot_*.png`，README 使用整理后的 `assets/screenshots/` 副本。

| 主菜单 | 林晚秋访谈 |
| --- | --- |
| ![主菜单：南华里七号四楼走廊与朱漆防盗门](assets/screenshots/menu.png) | ![第一章 402 门侧林晚秋对话界面](assets/screenshots/npc.png) |

| 走廊追逐 | 403 灵堂 |
| --- | --- |
| ![第二章走廊中的井底水鬼与手电 HUD](assets/screenshots/monster.png) | ![第二章 403 借火香案与纸童](assets/screenshots/403.png) |

![第三章井下祠堂归港祭坛](assets/screenshots/underground.png)

- **主菜单**：`MainMenu.tscn` 用第一章走廊搭出标题镜头，提供开始新游戏、继续探索、章节选择、操作说明和退出。
- **访谈**：林晚秋（林阿婆）站在 402 门侧，右侧是三选一对话面板。
- **追逐**：第二章复电后，井底水鬼在四楼走廊现身；HUD 显示章节目标、手电电量、笔记进度和 1–5 道具栏。
- **403 灵堂**：白幔、香案、收音机与纸童同框，对应第二章「四零三借火」。
- **井下祠堂**：第三章祭坛、烛火与「归港」匾额，对应遗物归位与结局仪式。

---

## 2. 安装与运行

### 环境要求

| 项目 | 要求 |
| --- | --- |
| 引擎 | Godot **4.6** Standard（工程 `config/features` 为 `4.6` + `Forward Plus`） |
| 系统 | Windows、macOS 或 Linux；需要可用的图形桌面才能游玩 |
| 中文字体 | 系统需提供 `PingFang SC`、`Microsoft YaHei`、`Noto Sans CJK SC` 或 `WenQuanYi Micro Hei` 之一。`game/scripts/theme.gd` 按此顺序选用 SystemFont |
| 磁盘 | 首次导入会生成 `game/.godot/`，请预留数百 MB |
| 可选工具 | 仅在重建资产时需要 Blender 5.0.1 与 Python 3；游玩本身不需要 |

Linux 可安装：

```sh
sudo apt-get install -y fonts-noto-cjk fonts-wqy-microhei
```

### 克隆并导入

把下面的 `godot` 换成你本机的 Godot 4.6 可执行文件。macOS 常见路径是 `/Applications/Godot.app/Contents/MacOS/Godot`。

```sh
git clone https://github.com/yuezehan49-dot/nanhua-07.git
cd nanhua-07
godot --headless --path game --import
godot --path game
```

导入成功后，用 Godot 打开 `game/project.godot`，主场景是 `res://scenes/MainMenu.tscn`，按 F5 即可从主菜单开始。

macOS 也可双击仓库根目录的 [`开始探索.command`](开始探索.command)。脚本会检查四个场景文件、执行无界面导入，再打开游戏。若 Godot 不在默认路径，先设置 `GODOT_BIN`。

### 导出构建

仓库**没有**预置 `export_presets.cfg`，也没有发布预编译安装包。需要安装包时，在本机编辑器中自行导出：

1. 打开 Godot 4.6，安装与编辑器版本匹配的 Export Templates。
2. 导入 `game/project.godot`。
3. 菜单 **Project → Export**，按目标平台新增 preset（Windows Desktop / macOS / Linux）。
4. 导出路径建议放在仓库外，例如 `../dist/nanhua-07`。
5. 在目标机器上确认中文字体可用，否则菜单和对白会缺字。

命令行导出示例（需先在编辑器里保存好 preset 名称）：

```sh
godot --headless --path game --export-release "Linux" ../dist/nanhua-07.x86_64
```

### 操作一览

| 按键 | 作用 |
| --- | --- |
| `W` `A` `S` `D`、鼠标 | 移动、环顾 |
| `Shift` | 奔跑，消耗体力并提高噪音 |
| `C` 或 `Ctrl` | 蹲伏，降低噪音 |
| `E` 或鼠标左键 | 调查、拾取、对话、进出衣柜 |
| `F` | 开关手电。满电可持续约 240 秒，低于 15% 时光束闪烁 |
| `1` | 用当前钥匙开 403 或井下铜锁（准星需对准门锁） |
| `2` 或 `R` | 更换 5 号干电池，恢复 65 个百分点，上限 100% |
| `3` | 使用朱砂符：震慑近身水鬼、驱散纸童；第三章祭坛前用于镇阵 |
| `4` | 对准配电箱装入保险丝 |
| `5` | 摇铜铃引开水鬼；真结局路线上对祭坛连摇三声 |
| `Tab` | 打开或关闭 22 条调查笔记 |
| `Esc` | 暂停、关闭面板或返回 |
| 数字键 / 鼠标 | 对话选项；收音机可用拖动或 `A` / `D` 微调，`Enter` 锁台 |

听见湿脚步时关手电、蹲下或进衣柜。听见身后纸响时回头，用手电照住纸童约 1.2 秒。对话、阅读和解谜期间怪物暂停行动。

---

## 3. 功能排期

状态只对照当前仓库里的场景、脚本和资源，不把设计稿里尚未落地的演出算作已完成。

| 状态 | 模块 | 依据 |
| --- | --- | --- |
| Done | 主菜单、继续探索、章节选择、操作说明 | `game/scenes/MainMenu.tscn`、`game/scripts/menu.gd` |
| Done | 三章第一人称探索与章节转场 | `Chapter01.tscn`–`Chapter03.tscn` |
| Done | 22 条线索、调查笔记、独白字幕 | `casebook.gd`、`investigation.gd` |
| Done | 林晚秋、梁德胜两轮分支对话 | `dialogue.gd`、`story.gd` |
| Done | 第一章三组机关：供桌木楔、戏箱 1108、井口红线/铁闩/铜铃 | `investigation.gd` |
| Done | 第二章保险丝复电、98.4 MHz 收音机、借火香案 | `story.gd` |
| Done | 第三章遗物归位、朱砂镇阵、真相木匣 | `story.gd`、`late_level.gd` |
| Done | 水鬼巡逻/警戒/追逐/搜寻/震慑，纸童潜伏/尾随/定身/驱散 | `pursuit.gd` |
| Done | 衣柜躲藏、被捕回安全点、单槽自动存档 | `player.gd`、`archive.gd` |
| Done | 三种结局：《潮落归港》《替身借命》《灯花不落》 | `story.gd` `eligible()` / `finish()` |
| Done | 29 个 GLB、12 张建筑贴图、17 段音效、3 段电台提示音 | `game/assets/` |
| Done | 无界面回归 970 项检查 | `headless_check.gd`、`docs/acceptance.txt` |
| Todo | 可公开分发的角色配音成品 | 现用 `assets_src/radio_cues.py` 合成电台声；`gen_voice.py` 不随仓库分发语音成品 |
| Todo | 多槽存档、云同步 | 目前只有 `user://nanhua_07_v2.save` 单槽 |
| Todo | 手柄 / 移动端触控 | `project.godot` 只有键盘动作 |
| Todo | 预置导出模板与安装包 | 无 `export_presets.cfg` |
| Todo | 低配机 Forward+ 专项性能测试 | 工程启用 SSAO、SSR、体积雾与辉光，未附性能报告 |
| Todo | 设计稿中的镜中延迟残像、双纸童同场、NavigationAgent3D | 运行时是单纸童 + `AStarGrid2D`，见 [PRD 对照表](docs/PRD.md#10-设计稿与当前实现对照) |

---

## 4. 生成结果示例

下面按真实脚本条件说明三章如何推进、三种结局如何结算。机关细解集中在本节后半，避免开场剧透。

### 三章推进

| 章节 | 场景 | 开场时间 | 完成标志 |
| --- | --- | --- | --- |
| 第一章《井底有声》 | `Chapter01.tscn` | 01:12 | 解开井口机关后，沿暗梯触发 `travel(2)` |
| 第二章《四零三借火》 | `Chapter02.tscn` | 01:55 | 借火取匙后，打开井下铜锁触发 `travel(3)` |
| 第三章《潮落归港》 | `Chapter03.tscn` | 02:30 | 祭坛仪式后进入结局画面 |

章节选择不会重玩前章，而是写入一份「善意路线」预设：

- 选第二章：线索 1–10、机关 1–3 已完成，持有电池和铜铃，并带有 `trust` / `warned`。
- 选第三章：线索 1–16，持有电池、朱砂符、保险丝和铜铃，并带有送魂提示 `hint`。

### 三种结局

结局只在第三章祭坛结算，判定函数是 `story.gd` 的 `eligible()`：

```text
线索数 >= 18
且已收录 14、17、18
且 flags.hint 为真
且 flags.sealed 为真
```

| 结局 | 真实触发 | 画面标记 |
| --- | --- | --- |
| 《潮落归港》 | 满足 `eligible()` 后选择公开账册与家书，再面向祭坛按 `5` 摇铃满 3 次 | 真结局 / 1998.11.16 05:40 雨止 |
| 《替身借命》 | 镇阵后仍持有至少 1 张朱砂符，选择在命纸上签名守楼 | 宿命结局 / 1999 年夏夜 404 室 |
| 《灯花不落》 | 选择封存木匣；或未满足 `eligible()` 仍强行公开；或镇阵前放弃仪式 | 循环结局 / 1998.11.15 02:17 |

`hint` 只在林晚秋两轮都选第一项时写入。第一轮第一项把 `trust` 设为 1，第二轮第一项再据此发放朱砂符和「三声送魂」提示。

### 关键运行画面

| 阶段 | 画面 | 对应实现 |
| --- | --- | --- |
| 开场 | [主菜单](assets/screenshots/menu.png) | `menu.gd` 加载第一章走廊作标题镜头 |
| 调查 | [林晚秋访谈](assets/screenshots/npc.png) | `story.gd` `talk("lin1")` |
| 压迫 | [走廊水鬼](assets/screenshots/monster.png) | `capture.gd` 在第二章复电后把水鬼放到走廊 |
| 解谜 | [403 香案](assets/screenshots/403.png) | `late_level.gd` `opera_house()` |
| 终局 | [井下祭坛](assets/screenshots/underground.png) | `late_level.gd` `underground()` |

无界面回归在跑通三章后，还会分别打出 `Ending 潮落归港`、`Ending 替身借命`、`Ending 灯花不落`。记录见 [`docs/acceptance.txt`](docs/acceptance.txt)。

<details>
<summary>机关解法与结局条件（含剧透）</summary>

1. **第一章**  
   神龛只留清水、素果、米糕，并取下白祭纸和红喜纸；米缸留底一撮。推动木楔后取得便条与黄铜钥匙。查阅账本，将镜面偏 3 度，戏箱输入 `1108`。取出戏谱后，天井红线选第 3 格，铁闩停在半扣，再回井口摇铃。
2. **第二章**  
   先向林晚秋取得 403 钥匙。保险丝分别在 403 戏箱和配电间铁柜。两路保险丝装好后拉闸。收音机锁定 `98.4 MHz`。香案为西位半截、北位长香、东位断香，并扶正牌位。随后从西端暗梯打开井下铜锁。
3. **第三章**  
   西翼取水袖木牌，东翼取司鼓铜锤；祭坛上西置木牌、东置铜锤。面向祭坛按 `3` 镇阵。再到东墙摇铃打开真相木匣。
4. **结局**  
   《潮落归港》需要至少 18 条线索，包含 14、17、18，林晚秋两轮都选第一项，镇阵后仍走公开罪证并摇铃三次。《替身借命》需要镇阵后另留一张朱砂符。《灯花不落》对应封存、放弃仪式，或证据不足仍强行破局。

</details>

---

## 5. 核心流程

主循环是：第一人称探索 → 收集线索与道具 → 在追逐中躲避或反制 → 按 flags 分支进入三结局。

```mermaid
flowchart TD
  menu[主菜单 MainMenu] --> ch1[第一章 井底有声]
  ch1 --> talk[访谈林晚秋与梁德胜]
  talk --> p1[404 供桌 / 米缸 / 戏箱 / 井口机关]
  p1 --> ch2[第二章 四零三借火]
  ch2 --> key[取得 403 钥匙并开门]
  key --> fuse[搜集保险丝并复电]
  fuse --> radio[收音机锁定 98.4 MHz]
  radio --> incense[借火香案取下井钥匙]
  incense --> ch3[第三章 潮落归港]
  ch3 --> relic[两翼石龛取回遗物]
  relic --> altar[祭坛归位并按 3 镇阵]
  altar --> box[东墙木匣收录 17 / 18 / 21]
  box --> judge{结局判定}
  judge -->|eligible 且公开罪证并摇铃三次| endA[潮落归港]
  judge -->|镇阵后仍有朱砂符并签名| endB[替身借命]
  judge -->|封存 / 放弃 / 证据不足| endC[灯花不落]
```

追逐与躲避单独构成一条生存环：

```mermaid
flowchart LR
  patrol[水鬼巡逻] --> alert[听见奔跑或看见手电]
  alert --> chase[追逐]
  chase --> hide[关灯蹲伏或进入衣柜]
  hide --> search[搜寻后回到巡逻]
  stalk[纸童在背后尾随] --> light[回头手电照射 1.2 秒]
  light --> banished[纸童驱散后冷却重生]
  chase --> caught[距离过近被捕]
  stalk --> caught
  caught --> spawn[回到本章安全点并保留进度]
```

分步说明：

1. **探索**：`player.gd` 用 CharacterBody3D 行走，站立视高 1.55 m，蹲伏 1.02 m。准星射线读取碰撞体上的 `action` 元数据。
2. **收集**：调查写入 `clues`；钥匙、电池、朱砂符、保险丝、铜铃进入长度为 5 的 `items` 数组。
3. **追逐**：第二章起由 `pursuit.gd` 驱动。水鬼用场景静碰撞烘焙 `AStarGrid2D`；纸童在玩家背对且距离小于 10 m 时逼近。
4. **结算**：第三章完成归位、镇阵和开匣后，`choice()` 给出三个选项。真结局还要再摇铃三次。

---

## 6. 技术栈

| 模块 | 实际技术 | 位置 |
| --- | --- | --- |
| 引擎 | Godot 4.6，主场景 `MainMenu.tscn`，视口 1280×720，`canvas_items` 拉伸 | `game/project.godot` |
| 渲染 | Forward+；ACES 色调映射；雾、体积雾、辉光、SSAO、SSR；屏幕空间抗锯齿 | `project.godot`、`building.gd` |
| 关卡 | 米制程序化搭建，门洞留空，静碰撞层 1，交互射线层 2 | `building.gd`、`level.gd`、`late_level.gd` |
| 角色控制 | CharacterBody3D、胶囊碰撞、Camera3D、SpotLight3D 手电 | `player.gd` |
| 怪物 AI | 水鬼状态机 + A* 网格；纸童视线/光锥判定；无 NavigationAgent3D | `pursuit.gd` |
| UI | 运行时 Control 拼装，全局 Theme + SystemFont | `ui.gd`、`theme.gd`、`ui_theme.tres` |
| 剧情数据 | 线索、对白、结局文本全部写在 GDScript 常量里 | `casebook.gd`、`dialogue.gd` |
| 音频 | 20 个 16-bit PCM WAV；心跳随危险度改音量与音高； Dummy 驱动下不播放 | `sound.gd`、`game/assets/audio`、`game/assets/voice` |
| 着色器 | 夜视暗角与受击扭曲、雨丝、井下水面 | `night.gdshader`、`rain.gdshader`、`water.gdshader` |
| 3D 资产 | Blender 导出的 GLB，内嵌 PBR 贴图 | `game/assets/models` |
| 建筑贴图 | 4 组 2048 贴图：BaseColor / Normal / Roughness | `game/assets/textures` |
| 资产工具链 | Python 3 生成音效与电台提示音；Blender Python 重建模型和预览图 | `assets_src/` |
| 存档 | Godot `store_var` 单槽，先写 `.tmp` 再替换 | `archive.gd` |
| 测试 | SceneTree 无界面回归、视口截图脚本 | `headless_check.gd`、`capture.gd` |

工程没有 Autoload 单例，也没有第三方插件。跨场景数据放在 `Archive.pending`，由菜单或上一章写入。

---

## 7. 项目结构

```text
nanhua-07/
├── README.md                          # 本文件
├── BUILD_SPEC.md                      # 第一章坐标、建模与验收规范
├── CHANGELOG.md                       # 分阶段变更
├── LICENSE                            # MIT
├── 开始探索.command                   # macOS 启动脚本
├── assets/
│   ├── logo.svg                       # README 标志，自带深色底板
│   └── screenshots/                   # 从 docs/ 实机截图整理的 README 用图
├── docs/
│   ├── PRD.md                         # 产品需求文档
│   ├── 01-剧本与3D资产清单.md         # 第一章设计稿
│   ├── 02-完整版三章剧本与NPC怪物设计.md
│   ├── acceptance.txt                 # 最近一次公开无界面验收记录
│   ├── logo.svg                       # 早期小图标，游戏内未引用
│   └── v2_screenshot_*.png            # capture.gd 的原始输出目录
├── assets_src/                        # 可选重建脚本与预览图，运行游戏不需要
│   ├── gen_audio.py
│   ├── radio_cues.py
│   ├── gen_voice.py
│   ├── build_props.py / build_architecture.py / build_v2_assets.py
│   └── verify_glb.py / verify_v2.gd
└── game/                              # Godot 工程根
    ├── project.godot
    ├── scenes/
    │   ├── MainMenu.tscn              # 主菜单
    │   ├── Chapter01.tscn             # 第一章，挂 level.gd
    │   ├── Chapter02.tscn             # 第二章，挂 late_level.gd，chapter=2
    │   └── Chapter03.tscn             # 第三章，挂 late_level.gd，chapter=3
    ├── scripts/
    │   ├── archive.gd                 # 存档、章节标题、跨场景 pending
    │   ├── menu.gd                    # 主菜单
    │   ├── player.gd                  # 第一人称移动、手电、躲藏
    │   ├── building.gd                # 米制建模工具与渲染环境
    │   ├── level.gd                   # 第一章空间与第一章 NPC
    │   ├── late_level.gd              # 第二、三章空间
    │   ├── investigation.gd           # HUD、笔记、第一章机关
    │   ├── story.gd                   # 第二、三章流程、道具、结局
    │   ├── pursuit.gd                 # 水鬼与纸童
    │   ├── dialogue.gd                # 两名 NPC 的对白表
    │   ├── casebook.gd                # 22 条线索与三段结局正文
    │   ├── epilogue.gd                # 结局镜头布景
    │   ├── sound.gd                   # 音效装载与心跳
    │   ├── ui.gd / theme.gd / logotype.gd
    │   ├── headless_check.gd          # 970 项回归
    │   └── capture.gd                 # 实机截图
    └── assets/
        ├── models/                    # 29 个 GLB
        ├── textures/                  # 12 张建筑贴图
        ├── audio/                     # 17 段效果音
        ├── voice/                     # broadcast / tape / sos
        ├── ui_theme.tres
        └── night.gdshader / rain.gdshader / water.gdshader
```

四个场景的节点职责相同：根节点下是关卡 `Nanhua`、玩家 `ZhouMo`、声音 `Sound`，以及 `Canvas/Interface`。第一章 Interface 挂 `story.gd`，`story.gd` 继承 `investigation.gd`，因此三章共用 HUD 与输入。

`game/assets/models/` 中的 29 个文件是：

`battery_pickup`、`corridor_lamp`、`crt_tv`、`eight_immortal_table`、`flashlight`、`fuse_box`、`hiding_wardrobe`、`incense_burner`、`iron_latch`、`monster_paper_child`、`monster_water_ghost`、`npc_laoliang`、`npc_lin_apo`、`offering_plates`、`opera_altar_403`、`opera_trunk`、`rice_jar`、`security_door`、`shrine_altar`、`spirit_bell_rope`、`stair_railing`、`standing_fan`、`stone_well`、`talisman_item`、`underground_shrine`、`vanity_mirror`、`vintage_radio`、`wall_clock`、`wooden_desk_chair`。

---

## 8. 接口方式

本作为本地单机游戏，没有 HTTP API。对外可依赖的接口是场景切换、静态存档类、输入映射和脚本信号。

### 8.1 场景与全局状态

`project.godot` 没有 `[autoload]`。全局状态集中在 `Archive`（`game/scripts/archive.gd`）：

| 成员 | 含义 |
| --- | --- |
| `Archive.path` | 默认 `user://nanhua_07_v2.save`。测试改为 `user://regression_07.tmp`，截图改为 `user://photo_session.tmp` |
| `Archive.pending` | 下一场景启动时读取的字典。读完后由 `story.gd` 清空 |
| `Archive.automated` | 为真时关闭失焦自动暂停 |
| `Archive.fresh(ch)` | 生成章节初始档。`ch >= 2` 时写入善意路线预设 |
| `Archive.scene(ch)` | 返回 `res://scenes/Chapter%02d.tscn` |
| `Archive.read()` / `Archive.save(data)` | 读档校验 `v == 2`、章节、五格物品；写档走临时文件再替换 |
| `Archive.TITLES` / `Archive.TIMES` | 章节标题与开场时刻 `01:12` / `01:55` / `02:30` |

章节切换调用 `get_tree().change_scene_to_file(...)`。第一章走到传物梯且机关 3 已解开时进入第二章；第二章持有借火结果后与井下铜锁交互进入第三章。

### 8.2 信号

工程里自定义信号只有一处：

| 信号 | 发出者 | 监听者 | 作用 |
| --- | --- | --- | --- |
| `step` | `player.gd` | `investigation.gd` | 每走约 0.675 m 播放脚步。第三章改用 `ghost_wet_step`，其余章节用 `footstep_terrazzo` |

其余交互走 Godot 内置信号：菜单按钮 `pressed`、收音机滑条 `value_changed`、补间结束回调。怪物没有独立信号，由 `story.gd` 每物理帧调用 `ai.tick(delta)`，返回 `"water"` 或 `"child"` 时进入被捕演出。

### 8.3 运行时状态字段

`investigation.gd` / `story.gd` 持有一局游戏的核心状态：

| 字段 | 结构 | 说明 |
| --- | --- | --- |
| `flags` | Dictionary | 剧情开关，如 `lin1`、`open`、`power`、`incense`、`sealed`、`hint`、`publish` |
| `items` | 长度 5 的数组 | `[钥匙, 电池, 朱砂符, 保险丝, 铜铃]` |
| `clues` | 整数数组 | 已收录线索编号 1–22 |
| `solved` | 整数数组 | 第一章已解开的机关 1–3 |
| `mode` | 字符串 | 空字符串表示可操作；其余如 `talk`、`journal`、`radio`、`caught`、`ending` |

### 8.4 存档格式

实际文件是 Godot Variant，不是 JSON。下面用 JSON 表示第一章新档的逻辑结构：

```json
{
  "v": 2,
  "chapter": 1,
  "flags": {},
  "items": [0, 0, 0, 0, 0],
  "clues": [],
  "solved": [],
  "charge": 100.0
}
```

写入磁盘时还会带上 `chant`、`door`、`offerings`、`rice`、`angle`、`knot`、`latch`、`frequency`、`incense`、`straight`、`elapsed`。`read()` 若发现版本、章节或物品长度不对，会返回空字典，主菜单的「继续探索」保持禁用。

各系统默认把存档放在 Godot 用户目录：

- Windows：`%APPDATA%\Godot\app_userdata\南华里七号（Project Nanhua-07）\`
- macOS：`~/Library/Application Support/Godot/app_userdata/南华里七号（Project Nanhua-07）/`
- Linux：`~/.local/share/godot/app_userdata/南华里七号（Project Nanhua-07）/`

「开始新游戏」、暂停页「重新开始」和「章节选择」都会覆盖这一个槽位。被捕只把玩家送回本章 `spawn`，不回滚线索和道具。

### 8.5 输入映射

以下动作来自 `game/project.godot` 的 `[input]`，物理键码已由 `headless_check.gd` 核对：

| Action | 物理键 | 键码 |
| --- | --- | --- |
| `forward` | W | 87 |
| `left` | A | 65 |
| `back` | S | 83 |
| `right` | D | 68 |
| `run` | Shift | 4194325 |
| `crouch` | C / Ctrl | 67 / 4194326 |
| `interact` | E | 69 |
| `flashlight` | F | 70 |
| `notebook` | Tab | 4194306 |
| `pause` | Esc | 4194305 |

未写入 Input Map、但脚本直接处理的按键：

| 按键 | 处理位置 | 作用 |
| --- | --- | --- |
| 鼠标左键 | `investigation.gd` | 与 `E` 相同的调查 |
| `1`–`5` | `story.gd` `shortcut()` | 道具或对话选项 |
| `R` | `story.gd` | 在可操作状态下等同于 `2` |
| `A` / `D` / 方向键 / `Enter` | `story.gd` | 收音机微调与锁台 |
| 鼠标移动 | `player.gd` `mouse_look()` | 环顾；躲在柜中时限制转头幅度 |

---

## 9. 测试方式

### 9.1 无界面导入与回归

在仓库根目录执行。Linux / CI 把 `godot` 换成 Godot 4.6 可执行文件即可。

```sh
godot --headless --path game --import
godot --headless --path game --script res://scripts/headless_check.gd
```

macOS 示例：

```sh
/Applications/Godot.app/Contents/MacOS/Godot --headless --path "$PWD/game" --import
/Applications/Godot.app/Contents/MacOS/Godot --headless --path "$PWD/game" --script res://scripts/headless_check.gd
```

通过时打印 `Nanhua-07   970 checks   0 failures`，退出码 0。断言失败时退出码 1。该脚本会：

- 装载并检查 29 个 GLB、20 个 WAV、12 张 PNG，确认字体为 SystemFont
- 核对上表 Input Map
- 从主菜单进入第一章，实走两段楼梯
- 跑完三章善意路线并打出《潮落归港》
- 再分别打出《替身借命》《灯花不落》，以及缺证时的《灯花不落》
- 抽查林晚秋、梁德胜的另外两条对话分支

本次文档整理在 Godot `4.6.stable.official.89cea1439` 上复跑，结果与 [`docs/acceptance.txt`](docs/acceptance.txt) 一致：970 checks，0 failures。

### 9.2 脚本语法检查

```sh
for f in game/scripts/*.gd; do
  godot --headless --path game --check-only --script "res://scripts/$(basename "$f")"
done
```

当前 18 个脚本在 Godot 4.6 下 `--check-only` 均返回 0。

### 9.3 实机截图

截图需要图形桌面，输出覆盖 `docs/v2_screenshot_menu.png` 等五张图：

```sh
godot --path game --resolution 1280x720 --audio-driver Dummy --script res://scripts/capture.gd
```

### 9.4 手工验收清单

**主菜单**

- [ ] 能看到标题镜头、五个菜单项和三章名称
- [ ] 无存档时「继续探索」不可用
- [ ] 「章节选择」能分别进入 01:12 / 01:55 / 02:30
- [ ] 「操作说明」与暂停页键位一致

**第一章**

- [ ] 能与林晚秋、梁德胜完成两轮对话
- [ ] 供桌、米缸、镜面、戏箱、红线、铁闩、铜铃均可交互
- [ ] 打开戏箱后全楼停电，手电能开关
- [ ] 井口机关完成后出现暗梯，可进入第二章
- [ ] 笔记能看到已收录线索，未收录条目保持锁定

**第二章**

- [ ] 停电状态下能取得钥匙并打开 403
- [ ] 两枚保险丝都能装入，拉闸后恢复供电
- [ ] 收音机只有 98.4 MHz 能收录 14、15
- [ ] 香案顺序错误时点火失败，正确顺序得到井钥匙和两张朱砂符
- [ ] 水鬼会巡逻和追逐，衣柜可躲藏，被捕后回到安全点且进度仍在
- [ ] 纸童背对逼近，手电照射约 1.2 秒后驱散

**第三章与结局**

- [ ] 西翼木牌、东翼铜锤、东翼老梁、封存令与古方可调查
- [ ] 遗物放反时祭坛拒绝归位
- [ ] 镇阵后怪物停止行动
- [ ] 满足真结局条件并摇铃三次，进入《潮落归港》
- [ ] 镇阵后留符签名，进入《替身借命》
- [ ] 封存木匣或证据不足时进入《灯花不落》，并显示 02:17

**存档**

- [ ] 调查过程中退出再「继续探索」，章节、线索、道具和电量仍在
- [ ] 删除用户目录中的 `nanhua_07_v2.save` 后，「继续探索」重新禁用

---

## 10. 相关文档与许可

| 文档 | 内容 |
| --- | --- |
| [docs/PRD.md](docs/PRD.md) | 产品定位、已实现需求、结局规则、验收与设计对照 |
| [BUILD_SPEC.md](BUILD_SPEC.md) | 第一章四空间坐标、Blender 导出和 Godot 规范 |
| [docs/01-剧本与3D资产清单.md](docs/01-剧本与3D资产清单.md) | 第一章剧本与资产设计稿 |
| [docs/02-完整版三章剧本与NPC怪物设计.md](docs/02-完整版三章剧本与NPC怪物设计.md) | 三章剧本、NPC 与怪物设计稿 |
| [assets_src/README.md](assets_src/README.md) | 29 件模型的重建与校验命令 |
| [CHANGELOG.md](CHANGELOG.md) | 从第一章原型到开源适配的阶段记录 |

原创部分采用 [MIT](LICENSE)。仓库不包含本机系统字体、编辑器缓存或本机合成语音成品。运行游戏不需要 Python 或 Blender。若要重建 17 段音效，可执行 `python3 assets_src/gen_audio.py`；重建电台提示音可执行 `python3 assets_src/radio_cues.py`。重建后需要重新导入 Godot 资源。

本作含突然音效、闪烁灯光、镜头晃动和近距离惊吓。建议在 1280×720 或更高分辨率、支持 Forward+ 的桌面环境下游玩。
