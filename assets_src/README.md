# 南华里七号 · 资产接入

[11 件新增模型总览](assets_preview_v2.png) · [6 件第一章升级模型](upgrades_preview_v2.png) · [原版 18 件模型](assets_preview.png)

两张新版图都从游戏目录重新导入 GLB，按可读性分别缩放。展台、摄影灯光和配电箱的开门姿态只用于展示。总览使用 Cycles CPU、40 采样、去噪和三点布光。游戏使用原始米制尺寸。

## 三章资产重建

在项目根目录运行以下命令。项目已提供 `baked/` 基础贴图。若从空目录重建全部 29 件，先执行下方的第一章流程，再运行此处命令。第一章脚本会用旧版覆盖六件升级资产。

```sh
set -e
B=/Applications/Blender.app/Contents/MacOS/Blender
G=/Applications/Godot.app/Contents/MacOS/Godot
for name in v2_textures v2_portraits build_v2_assets render_preview_v2 render_upgrades
do
  "$B" --background --factory-startup --python-exit-code 1 --python "assets_src/$name.py"
done
python3 assets_src/verify_glb.py
"$G" --headless --path game --import
"$G" --headless --path game --script "$PWD/assets_src/verify_v2.gd"
"$G" --headless --path game --script res://scripts/headless_check.gd
```

`build_v2_assets.py` 只改写 17 件 GLB。追加 `-- vintage_radio npc_lin_apo` 可选建。角色、机关和旧件升级分别在 `v2_cast.py`、`v2_props.py` 和 `v2_upgrade.py`。构建时按面数预算简化网格，用最终顶点重新定位底面中心。Blender 导出日志中的 DONE 面数是简化前的统计，实际面数以 `verify_glb.py` 读取的索引为准。总览命令追加 `-- draft` 可试渲染到 `/tmp/nh2_draft.png`。

`verify_glb.py` 检查 GLB 容器、内嵌图像、PBR 纹理引用、法线与切线以及新资产三角面数。`verify_v2.gd` 在 Godot 实例化资产并检查材质、节点、原点、碰撞、柜门转轴及两档视高的百叶通视。请保留 `.glb.import` 中的 `gltf/embedded_image_handling=3` 以使用内嵌资源。

## 新增资产与动画

新资产根节点位于可见网格包围盒底面中心，局部 +Y 向上，正面朝 +Z。原有六件沿用第一章轴心。四位角色采用可直接旋转的刚性分件层级，保留各节点初始位移。角色由游戏脚本或 AnimationPlayer 驱动，未附蒙皮骨架或动画剪辑。角色左右按角色自身判断。衣柜左右按正视柜门判断。

| 文件基名 | 三角面 | 接入方式 |
|---|---:|---|
| npc_lin_apo | 17,928 | Torso 带动 Head、Arm_L/R。Basket、Fan 随对应的 Hand_L/R |
| npc_laoliang | 18,927 | Cap 在 Head 下。腰间的 Keys 和 Radio 可单独控制。Torch 下有 flashlight_tip |
| monster_water_ghost | 25,929 | Head 与 Arm_L/R 可独立转动。Sleeve_L/R 随前臂，Skirt 绕腰部摆动 |
| monster_paper_child | 9,446 | Head 可歪头，Arm_L/R、Leg_L/R 与 Lantern 可分别驱动 |
| fuse_box | 3,976 | Door 绕 Y 转约 −110°，Lever 绕 X 旋转。左右槽为 slot_fuse_l/r |
| vintage_radio | 3,178 | Knob_Tune 绕 Z 转动。DialNeedle 初始 98.4 MHz，沿 X 相对初值移动 `(MHz - 98.4) * 0.279 * 90 / 2048` 米 |
| hiding_wardrobe | 4,979 | Door_L 和 Door_R 绕 Y 分别转 −90°、+90°。柜内视点取 X = ±0.27，Y = 1.35 或 1.62，朝 +Z |
| opera_altar_403 | 10,974 | 中央牌位 tablet_pivot，三香位 incense_slot_1 至 3，secret_drawer 沿 +Z 拉出。白幔为 curtain_white |
| underground_shrine | 13,938 | RitualDisk 绕 Z 旋转。四柱贴符点为 talisman_anchor_01 至 04。遗物座为 slot_relic_a/b |
| battery_pickup | 688 | Cell_L 与 Cell_R 可单独隐藏 |
| talisman_item | 490 | 双面符纸，绳结为 Cord |

两件拾取物的拾取范围由游戏场景提供。五件场景道具包含 Godot 识别的 `-colonly` 静态碰撞简模。衣柜和配电箱门的动态阻挡随关卡脚本设置。

## 第一章原版重建


在项目根目录用 macOS 的 Blender 5.0.1 顺序执行。首次烘焙需要 Pillow，脚本在缺少依赖时安装到本目录的 `.deps/`。字形来自系统的宋体及 Georgia。模型的中间贴图保存在 `baked/`，导出的 GLB 已内嵌贴图，游戏运行时无需这两个目录。

```sh
B=/Applications/Blender.app/Contents/MacOS/Blender
for name in tex_gen build_props build_architecture render_preview
do
  "$B" --background --factory-startup --python-exit-code 1 --python "assets_src/$name.py" || break
done
```

重建会覆盖对应的导出文件。可在建模命令后追加 `-- opera_trunk wall_clock` 等文件基名，仅重建指定模型。门、井、门闩、吊灯、栏杆用 `build_architecture.py`，其余用 `build_props.py`。给预览命令追加 `-- draft` 可试渲染到 `/tmp/nh_draft.png`。

## Godot 4.6

局部 +Y 向上，正面朝 +Z。放置时使用场景根节点，保留子节点的初始位移。挂钟、门闩的原点位于背部安装面中心，吊灯原点在天花板，门框原点在门槛底面中心。楼梯栏杆从左向右升高，每跨水平 0.26 m、升高 0.155 m，原点位于跨度中点的最低标高。

| 模型 | 子节点后缀 | 交互接入 |
|---|---|---|
| shrine_altar | LeftWedge、SecretSlot、Drawer1–3 | 供桌面高度 0.82 m。暗槽在初始位置基础上沿 +Z 弹出 0.12 m |
| offering_plates | Body、Cakes、Water、Wedding、Funeral | 依次为果盘、米糕、水碗、红喜纸和白祭纸，可分别隐藏 |
| rice_jar | Lid、Rice、Scoop | 木盖、底米与油纸、铜勺 |
| vanity_mirror | Swivel | 沿局部 Y 轴偏转 3°。镜面使用裂纹贴图，场景实时反射需引擎接入 |
| opera_trunk | CodeDial1–4、Lid | 拨盘从左到右，每格绕 X 轴 36°，初值 0000。箱盖转轴在后沿 |
| iron_latch | Slider | 初始半扣，沿 X 轴左右移动 |
| stone_well | Grate、Pail、Spool | 铁栅沿后轴翻起，木桶与红线卷可单独定位 |
| spirit_bell_rope | KnottedLine | 可将绳子与铜铃分别驱动 |
| security_door | Leaf | 绕左侧门轴旋转 |
| wall_clock | Hour、Minute、Pendulum | 时针、分针和钟摆绕 Z 轴转动 |
| standing_fan | Oscillator、Rotor | 扇头绕 Y 轴，扇叶绕 Z 轴 |
| eight_immortal_table | Chair、Drawer、TeaService | 椅子、抽屉、桌上茶具可分别调整 |

建筑表面位于 `game/assets/textures/`。每组 2048 × 2048，BaseColor 使用 sRGB，Normal 为切线空间 +Y，Roughness 为线性灰度。GLB 内的金属粗糙度图使用绿色通道存粗糙度、蓝色通道存金属度。碰撞、机关逻辑和声音由游戏场景负责。
