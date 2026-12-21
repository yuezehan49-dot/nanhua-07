"""Display the exported game meshes (not a parallel set of high-res originals).
Artwork staging only: each exhibit has its own scale. -- draft for lighting checks.
"""

import bpy, math, sys
from mathutils import Vector as V
from pathlib import Path

src = Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
draft = "draft" in sys.argv
scene.cycles.samples = 4 if draft else 40
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 5
scene.cycles.diffuse_bounces = 3
scene.cycles.glossy_bounces = 3
scene.cycles.transparent_max_bounces = 10
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.017
scene.render.resolution_x = 1600
scene.render.resolution_y = 900
scene.render.resolution_percentage = 75 if draft else 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.filepath = "/tmp/nh_draft.png" if draft else str(src / "assets_preview.png")
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.world = bpy.data.worlds.new("Daylight")
scene.world.use_nodes = True
scene.world.node_tree.nodes.get("Background").inputs[0].default_value = (0.53, 0.67, 0.72, 1)
scene.world.node_tree.nodes.get("Background").inputs[1].default_value = 0.32


def mat(key, c, r=0.7, m=0):
    ob = bpy.data.materials.new(key)
    ob.use_nodes = True
    p = ob.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*c, 1)
    p.inputs["Roughness"].default_value = r
    p.inputs["Metallic"].default_value = m
    return ob


jade = mat("Tea", (0.045, 0.104, 0.099))
dark = mat("Patina", (0.024, 0.075, 0.074))
pearl = mat("Limestone", (0.416, 0.37, 0.29))
metal = mat("Fillet", (0.52, 0.321, 0.101), 0.36, 0.6)
wall = mat("Cyclorama", (0.024, 0.072, 0.082))


def block(c, d, m, b=0.02, angle=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c)
    obj = bpy.context.object
    obj.dimensions = d
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.rotation_euler.z = angle
    obj.data.materials.append(m)
    if b:
        bevel = obj.modifiers.new("Radius", "BEVEL")
        bevel.width = b
        bevel.segments = 4
        bevel.harden_normals = True
        obj.modifiers.new("Normals", "WEIGHTED_NORMAL")
    return obj


def plinth(x, y, z, w, d):
    base = 1.18 if z > 1.2 else -0.3
    block((x, y, (z + base) / 2), (w, d, z - base), jade, 0.045)
    block((x, y, z - 0.055), (w + 0.012, d + 0.01, 0.086), dark, 0.023)
    block((x, y, z - 0.052), (w + 0.017, d + 0.018, 0.013), metal, 0.005)
    block((x, y, z - 0.018), (w + 0.027, d + 0.026, 0.037), pearl, 0.014)


block((0, 4.46, 3), (80, 0.2, 30), wall)
block((0, 0, -0.42), (80, 70, 0.25), dark)
plinth(0, 2.26, 1.18, 9.53, 1.9)
plinth(0, 0.12, 0.54, 9.68, 2.36)
plinth(0, -2.08, 0.10, 9.8, 2.1)
bounds = {}


def place(key, x, y, z, scale, angle=0, tilt=0, roll=0):
    file = src.parent / "game/assets/models" / (key + ".glb")
    previous = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(file), import_pack_images=True)
    objects = set(bpy.data.objects) - previous
    empty = bpy.data.objects.new(key, None)
    scene.collection.objects.link(empty)
    for o in objects:
        if o.parent is None:
            o.parent = empty
    empty.scale = (scale,) * 3
    empty.rotation_euler = [math.radians(t) for t in (tilt, roll, angle)]
    empty.location = (x, y, z)
    bpy.context.view_layer.update()
    verts = [o.matrix_world @ v.co for o in objects if o.type == "MESH" for v in o.data.vertices]
    limits = [(min(v[k] for v in verts), max(v[k] for v in verts)) for k in range(3)]
    for other, previous in bounds.items():
        assert any(b <= c or d <= a for (a, b), (c, d) in zip(limits, previous)), (
            key,
            other,
            "overlapping bounds",
        )
    bounds[key] = limits
    print("EXHIBIT", key, [(round(a, 3), round(b, 3)) for a, b in limits], flush=True)
    return empty


# Gallery back row and a stepped support under the stair balustrade
plinth(-3.95, 2.24, 1.485, 1.52, 0.825)
for i in range(7):
    h = 0.155 * 0.758 * i
    block((-3.95 + (i - 3) * 0.26 * 0.758, 2.24, 1.485 + h / 2 - 0.012), (0.197, 0.49, h + 0.024), jade, 0.009)
    block((-3.95 + (i - 3) * 0.26 * 0.758, 2.24, 1.485 + h - 0.014), (0.197, 0.505, 0.027), pearl, 0.006)
place("stair_railing", -3.95, 2.24, 1.485, 0.758)
place("security_door", -2.543, 2.20, 1.18, 1.29, 16)
block((-1.497, 2.49, 2.108), (0.39, 0.138, 1.852), dark, 0.016)
block((-1.497, 2.35, 1.232), (0.534, 0.436, 0.108), dark)
block((-1.497, 2.35, 1.269), (0.54, 0.438, 0.012), metal, 0.005)
place("wall_clock", -1.497, 2.42, 2.90, 2.04)
place("shrine_altar", 0, 2.051, 1.18, 1.79)
place("vanity_mirror", 1.68, 2.235, 1.18, 1.58, -11)
place("standing_fan", 2.884, 2.305, 1.18, 1.89, -14)
place("corridor_lamp", 4.086, 2.182, 4.02, 2.47)
# Middle level
place("wooden_desk_chair", -3.698, 0.302, 0.54, 1.28, 17)
place("crt_tv", -1.791, -0.07, 0.54, 2.1, 16)
place("opera_trunk", 0.015, 0.148, 0.54, 1.872, -12)
place("rice_jar", 1.72, -0.133, 0.54, 1.76, -27)
place("eight_immortal_table", 3.612, -0.155, 0.54, 1.276, -14)
# Foreground
place("flashlight", -4.362, -2.39, 0.10, 5.08, 21)
place("spirit_bell_rope", -3.157, -2.286, 0.1, 4.858, 15)
place("offering_plates", -1.442, -2.045, 0.1, 2.77, 5)
place("incense_burner", -0.112, -2.431, 0.10, 2.902, -9)
block((1.249, -2.172, 0.366), (1.448, 0.205, 0.532), dark, 0.044)
place("iron_latch", 1.249, -2.276, 0.373, 4.22)
place("stone_well", 3.163, -2.181, 0.1, 1.294, -6)


def light(key, pt, power, size, col, target, kind="AREA"):
    data = bpy.data.lights.new(key, kind)
    data.energy = power
    data.color = col
    if kind == "AREA":
        data.shape = "DISK"
        data.size = size
    else:
        data.shadow_soft_size = size
    obj = bpy.data.objects.new(key, data)
    scene.collection.objects.link(obj)
    obj.location = pt
    obj.rotation_euler = (V(target) - V(pt)).to_track_quat("-Z", "Y").to_euler()


light("Warm key", (-4, -4, 7.6), 995, 3.4, (1, 0.833, 0.638), (0, 0, 1.1))
light("Silk fill", (4.9, -3.6, 5.2), 560, 4.2, (0.79, 0.925, 1), (0, 0, 1.3))
light("Edge", (-1.05, 3.6, 6.2), 1080, 2.67, (1, 0.824, 0.575), (0, 0.2, 1.3))
light("Sky wash", (-2.1, 1, 6.8), 193, 4, (0.48, 0.83, 1), (0, 4.4, 2.1))
light("Left bounce", (-4.45, 3.35, 2.07), 94, 2.6, (0.78, 0.91, 1), (-4.65, 4.35, 2.0))
light("Right bounce", (3.95, 3.22, 2.67), 56, 2.55, (0.94, 0.78, 0.52), (4.14, 4.35, 2.68))
light("Desk", (-4.03, 0.23, 1.84), 9, 0.115, (1, 0.57, 0.24), (0, 0, 0), "POINT")
light("Pendant", (4.085, 2.18, 2.624), 45, 0.196, (1, 0.57, 0.26), (0, 0, 0), "POINT")
for x in [-0.48, 0.48]:
    light("Oil", (x, 1.751, 2.881), 2.7, 0.071, (1, 0.42, 0.11), (0, 0, 0), "POINT")
theta = math.radians(17)
bpy.ops.object.camera_add(
    location=(0, -21 * math.cos(theta), 2.017 + 21 * math.sin(theta)), rotation=(math.pi / 2 - theta, 0, 0)
)
scene.camera = bpy.context.object
scene.camera.data.type = "ORTHO"
scene.camera.data.ortho_scale = 10.58
assert len(bounds) == 18
bpy.ops.render.render(write_still=True)
# Confirm the saved, colour-managed file is complete and has a meaningful exposure.
import numpy as np

proof = bpy.data.images.load(scene.render.filepath, check_existing=False)
buf = np.empty(proof.size[0] * proof.size[1] * 4, dtype=np.float32)
proof.pixels.foreach_get(buf)
luma = buf.reshape(-1, 4)[:, :3].mean(axis=1)
assert np.isfinite(luma).all() and luma.mean() > 0.025 and luma.std() > 0.02
if not draft:
    assert tuple(proof.size) == (1600, 900)
print("Verified", proof.size[:], len(bounds), "separate exhibits, linear mean", luma.mean())
