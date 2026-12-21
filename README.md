<div align="center">
<img src="docs/logo.svg" alt="南华里七号 · Nanhua-07 Logo" width="80">
<h1>南华里七号 · Nanhua-07</h1>
<p>1998 年，榕城。一封只有半页的挂号信，把记者周默引回了一栋旧楼。</p>
<p><code>Godot 4.6</code> · <code>GDScript</code> · <code>Forward+</code> · <code>GLB</code> · <code>Python</code> · <code>MIT</code></p>
</div>

[版本日志](CHANGELOG.md) · [资产制作](assets_src/README.md) · [游戏入口](game/project.godot)

![南华里主菜单](docs/v2_screenshot_menu.png)

| 走访住户 | 井下祠堂 |
| --- | --- |
| ![访谈](docs/v2_screenshot_npc.png) | ![祠堂](docs/v2_screenshot_underground.png) |

## 安装与核心流程

```sh
git clone https://github.com/yuezehan49-dot/nanhua-07.git
cd nanhua-07
godot --headless --path game --import
godot --path game
```

命令行需要已配置 Godot 4.6。也可直接从编辑器导入 game/project.godot。系统需有可用中文字体，Linux 可安装 Noto Sans CJK SC。首次启动需导入模型与贴图，请预留磁盘空间。

调查住户与现场 → 记录线索 → 修复供电并收听广播 → 解开香火机关 → 在井下归还遗物。脚步、手电和视线会影响追逐，躲进衣柜可以暂时避险。

## 功能排期与项目结构

| 状态 | 模块与边界 |
| --- | --- |
| 已完成 | [四个场景](game/scenes/) 覆盖主菜单和三章，含三种结局、对话、线索和自动存档 |
| 已完成 | [游戏脚本](game/scripts/) 负责关卡、机关、追逐和存档，[资源](game/assets/) 包含模型、着色器、贴图和 PCM 音效 |
| 开源版适配 | 直接选择操作系统中文字体，保留对白文字并以程序生成的电台声代替本机合成语音 |
| 建议下一轮 | 补充可公开分发的配音与低配置渲染测试 |
| 尚未提供 | 多槽存档、云同步、移动端操作和预编译安装包 |

## 接口与生成结果示例

[archive.gd](game/scripts/archive.gd) 提供本地存档接口。`Archive.fresh(1)` 返回第一章初始字典，如下用 JSON 展示，实际文件使用 Godot Variant 序列化。

```json
{"v":2,"chapter":1,"flags":{},"items":[0,0,0,0,0],"clues":[],"solved":[],"charge":100.0}
```

`Archive.save(data)` 写入临时文件再替换存档，`Archive.read()` 校验版本、章节及物品结构。游戏无需外部 API。测试使用独立的临时存档，具体命令见下方「导入、回归测试与实机截图」。

## 故事背景

**完整三章版**　1998 年 11 月 15 日凌晨，榕城。记者周默收到表舅陈伯远寄来的半封挂号信。四楼的门虚掩着，神龛里的香灰还是热的。对面传来三短一长的敲门声。

## 在 macOS 上开始

将 Godot 4.6 放进「应用程序」，双击 [开始探索.command](开始探索.command)。脚本会检查三章场景、导入资源并打开主菜单。首次导入需要一点时间。也可以用 Godot 打开 [game/project.godot](game/project.godot)，按 F5。

本作采用第一人称视角，有突然的音效、闪烁灯光、镜头晃动和近距离惊吓。使用 Forward+ 渲染，基准画面为 1280 × 720。

[主菜单](docs/v2_screenshot_menu.png) · [人物访谈](docs/v2_screenshot_npc.png) · [走廊遭遇](docs/v2_screenshot_monster.png) · [403 灵堂](docs/v2_screenshot_403.png) · [井下祠堂](docs/v2_screenshot_underground.png)

## 操作

| 按键 | 行动 |
| --- | --- |
| W A S D、鼠标 | 移动、环顾 |
| Shift、C 或 Ctrl | 按住 Shift 奔跑，消耗体力并增加噪音。按住 C 或 Ctrl 蹲伏 |
| E 或左键 | 准星对准物件后检查、拾取、对话或操作。E 也可收起线索卡 |
| E | 对准衣柜进入，再按 E 退出。柜内自动关手电，可透过百叶缝观察 |
| F | 手电开关。满电约可照明 4 分钟，低于 15% 时光束会闪烁 |
| 1 | 使用 403 老钥匙或下井密道钥匙。对准门锁按 E 也可开锁 |
| 2 或 R | 更换 5 号干电池，恢复 65 个百分点，上限 100% |
| 3 | 震慑近身水鬼、驱散纸童。归位后面向祭坛使用可镇阵 |
| 4 | 对准配电箱装入保险丝，装满两路后再拉闸 |
| 5 | 摇铃把水鬼引向发声处。追逐时无法打断扑杀。也用于祭坛送魂 |
| Tab、Esc | 查阅 22 条调查笔记、返回或暂停 |
| 鼠标、数字键 | 对话或结局面板中点击选项，或按对应数字。机关使用鼠标，收音机可拖动或用 A / D 微调，按 Enter 锁台 |

听到湿脚步时，关掉手电，蹲下，绕开视线或进衣柜。听到身后纸响时，回头照住纸童约 1.2 秒。对话、阅读和解谜时怪物暂停行动。越靠近怪物，心跳越急，画面边缘也会变红。

## 三章与存档

- **井底有声**　走廊上先向 402 门侧的林阿婆和东楼梯口的老梁打听消息。调查 404、旧书房和后天井，穿过铁栅下暗梯。
- **四零三借火**　从西端 402 到东端配电间。403 后墙传物道可以绕回西边。修复两路供电，收听旧广播，按借火单摆香。
- **潮落归港**　穿过左右两翼拱道，取回两件遗物。祭坛归位、镇煞后，检查东墙夹层和真相木匣。请为仪式留符。

自动存档保存在 Godot 的 `user://nanhua_07_v2.save`，包括线索、主线机关、对话、背包与电量。继续探索从本章安全点出发。被捕后自动回到安全点，保留当下进度。主菜单「开始新游戏」、暂停页「重新开始」和「章节选择」会写入新的单槽存档。直接选择后两章时会带入前章善意路线的预设线索和物品。

<details>
<summary>机关解法与结局条件（含剧透）</summary>

1. 神龛只留清水、素果、米糕，米缸留底一撮。推木楔，取便条与钥匙。查账本，将镜面偏三度，戏箱输入 1108。取戏谱，天井红线选第三格，铁闩半扣，回井口摇铃。
2. 保险丝在 403 戏箱和配电间铁柜上。复电后调至 98.4 MHz。西位半截、北位长香、东位断香，牌位回正，借火取匙。走廊西端的下行石阶通往铜锁。
3. 西翼取水袖木牌，东翼取铜锤。西置木牌、东置铜锤。面向祭坛按 3，以一张朱砂符分镇四方，再去东墙摇铃打开真相木匣。
4. 《潮落归港》需要至少 18 条线索，包含 14、17、18，且与林阿婆两轮都选第一项，得知三声送魂的秘辛。公开账册与家书后，面向祭坛按 5 摇铃三次。《替身借命》需镇阵后另有一张朱砂符，自愿签名守楼。选择封存、放弃仪式或证据不足强行破局，会回到 1998.11.15 02:17，进入《灯花不落》。

</details>

## 导入、回归测试与实机截图

[公开版无界面验收记录](docs/acceptance.txt) · Godot 4.6，970 项检查，0 项失败。

在仓库根目录执行下列命令。截图命令需要图形桌面，使用真实 Godot 视口，覆盖上面链接的五张 PNG。自检与拍摄分别使用独立临时存档。

```sh
/Applications/Godot.app/Contents/MacOS/Godot --headless --path "$PWD/game" --import
/Applications/Godot.app/Contents/MacOS/Godot --headless --path "$PWD/game" --script res://scripts/headless_check.gd
/Applications/Godot.app/Contents/MacOS/Godot --path "$PWD/game" --resolution 1280x720 --audio-driver Dummy --script res://scripts/capture.gd
```

自检加载 29 个 GLB、12 张建筑贴图、中文字体、17 个效果音和 3 段电台提示音，验证行走碰撞、射线、机关、分支、存档、怪物状态和三种结局。通过时打印 `0 failures`，断言失败时退出码为 1。测试会在关键交互点布置玩家和怪物，单独验证追逐与驱散，以及玩家不受干扰时的机关路线。

## 工程与资源

第一章沿用 [BUILD_SPEC.md](BUILD_SPEC.md) 的坐标和门洞，暗梯衔接后两章独立场景。关卡由 `level.gd` 和 `late_level.gd` 按米制构建。水鬼使用基于静态碰撞体采样的 A* 网格，纸童使用视线和光锥判定。剧情、线索和结局依据 [三章剧本与 NPC 设计](docs/02-完整版三章剧本与NPC怪物设计.md)。

运行游戏无需 Python 或 Blender。运行 `python3 assets_src/gen_audio.py` 可用标准库重建 17 段 44.1 kHz、16-bit PCM 音效。 运行 `python3 assets_src/radio_cues.py` 可重建公开版电台声。可选的 gen_voice.py 仅供本机拥有相应语音权限时使用。重新生成后须再导入资源。

原创部分采用 [MIT](LICENSE)。仓库未包含本机系统字体、合成语音成品或编辑器缓存。
