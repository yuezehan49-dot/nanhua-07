"""Blender 5.0.1 --background --python ... [-- models ...]. Units in metres."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_props as bp
from build_props import bpy, V
from v2_upgrade import UPGRADES

# Game LOD0 budgets include the optional collision shells. Keep UV artwork and
# pickup electrodes intact, simplify bevel strips, smooth lofts and ornamental tubes.
budgets = {
    "npc_lin_apo": 17940,
    "npc_laoliang": 18940,
    "monster_water_ghost": 25940,
    "monster_paper_child": 9460,
    "hiding_wardrobe": 4980,
    "fuse_box": 3980,
    "vintage_radio": 3180,
    "talisman_item": 490,
    "battery_pickup": 690,
    "opera_altar_403": 10980,
    "underground_shrine": 13950,
}


def optimize():
    if bp.asset not in budgets:
        return
    sizes = {key: sum(len(f) - 2 for f in d["f"]) for key, d in bp.groups.items() if d["v"]}
    fixed = {key for key in sizes if key.endswith("-colonly") or sizes[key] <= 96}
    if bp.asset == "talisman_item":
        fixed.add("Body")
    if bp.asset == "underground_shrine":
        fixed.add("RitualDisk")
    keep = sum(sizes[k] for k in fixed)
    ratio = (budgets[bp.asset] - keep) / (sum(sizes.values()) - keep)
    for key in sizes.keys() - fixed:
        obj = bp.groups[key]["obj"]
        mod = obj.modifiers.new("Game LOD0", "DECIMATE")
        mod.ratio = ratio
        mod.use_collapse_triangulate = True


def prepare():
    optimize()
    if bp.asset in budgets:
        ground()
    for key in {m for g in bp.groups.values() for m in g["mats"]}:
        m = bp.material(key)
        bsdf = m.node_tree.nodes.get("Principled BSDF")
        if key in (
            "Linen",
            "Fibre",
            "Charm",
            "WeddingSilk",
            "Wicker",
            "SilkHair",
            "DollPrint",
            "Brocade",
            "Serge",
        ):
            m.use_backface_culling = False
        if key == "Linen":
            m.surface_render_method = "BLENDED"
            bsdf.inputs["Alpha"].default_value = 0.86
        if key == "Airwaves":
            m.node_tree.links.new(
                bsdf.inputs["Base Color"].links[0].from_socket, bsdf.inputs["Emission Color"]
            )
            bsdf.inputs["Emission Strength"].default_value = 0.62


def ground():
    # Bevel simplification may move the lowest point. Use the same evaluated
    # geometry as export_apply, in world space before converting to glTF +Y.
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    verts = []
    for name, g in bp.groups.items():
        if name.endswith("-colonly") or "obj" not in g:
            continue
        ob = g["obj"].evaluated_get(dg)
        verts.extend(ob.matrix_world @ v.co for v in ob.data.vertices)
    lo = V(tuple(min(p[i] for p in verts) for i in range(3)))
    hi = V(tuple(max(p[i] for p in verts) for i in range(3)))
    origin = (lo + hi) * 0.5
    origin.z = lo.z
    for key, g in bp.groups.items():
        if "obj" not in g or g["parent"]:
            continue
        shift = origin.copy()
        if key.endswith("-colonly"):
            # Keep the first collision step flush after rounding the stone bevels.
            shift.z = 0
        g["obj"].location -= shift
    print("DIMENSIONS", bp.asset, tuple(round(x, 5) for x in hi - lo), flush=True)


if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    tasks = UPGRADES.copy()
    if not names or set(names) - {f.__name__ for f in tasks}:
        from v2_props import PROPS

        tasks += PROPS
    if not names or set(names) - {f.__name__ for f in tasks}:
        from v2_cast import CAST

        tasks += CAST
    assert set(names) <= {f.__name__ for f in tasks}
    for fn in tasks:
        key = fn.__name__
        if names and key not in names:
            continue
        bp.start(key, key in ("security_door", "stone_well"))
        fn()
        bp.finish(exact_names=fn not in UPGRADES, prepare=prepare)
