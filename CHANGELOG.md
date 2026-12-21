# 版本日志

以下按剧本、建模记录与场景脚本整理。初版和三章版采用项目已有的阶段名称。

| 阶段 | 玩法与工程变化 | 验证依据 |
| --- | --- | --- |
| 第一章原型 | 404、旧书房、后天井、神龛及井口。建立米制尺度与机关节点 | [场景规范](BUILD_SPEC.md) · [第一版剧本](docs/01-剧本与3D资产清单.md) |
| 第一章美术升级 | 更新六件旧楼道具，复核轴心、材质和可动节点 | [对照图](assets_src/upgrades_preview_v2.png) |
| 三章版 | 补齐 403 和井下场景、住户对话、怪物追逐、广播解谜、存档与结局分支 | [设计稿含剧透](docs/02-完整版三章剧本与NPC怪物设计.md) · [新增资产](assets_src/assets_preview_v2.png) |
| 开源适配 | 中文改用 SystemFont，三段录音改为合成电台提示音，保留故事文本。自检校验中文字符覆盖、PCM 与全部章节 | [字体](game/scripts/theme.gd) · [音频生成](assets_src/radio_cues.py) · [自动验收](game/scripts/headless_check.gd) |
| 作品集文档 | 补齐 README 十一项说明、矢量标志、截图目录和与工程对齐的 PRD，并校正规范中的字体路径与结局数量 | [README](README.md) · [PRD](docs/PRD.md) · [标志](assets/logo.svg) |
