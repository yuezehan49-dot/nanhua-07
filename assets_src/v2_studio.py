"""Review the actual binary exports. Coordinates are in display units, origins on plinths."""

import bpy, sys, math
from pathlib import Path
from mathutils import Vector as V

src = Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.use_denoising = True
scene.cycles.samples = 5
scene.cycles.max_bounces = 5
scene.cycles.transparent_max_bounces = 12
scene.cycles.use_adaptive_sampling = False
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.world = bpy.data.worlds.new("Softbox")
scene.world.use_nodes = True
bg = scene.world.node_tree.nodes.get("Background")
bg.inputs[0].default_value = (0.75, 0.85, 1, 1)
bg.inputs[1].default_value = 0.49


def mat(key, c, r=0.7, m=0):
    ob = bpy.data.materials.new(key)
    ob.use_nodes = True
    p = ob.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*c, 1)
    p.inputs["Roughness"].default_value = r
    p.inputs["Metallic"].default_value = m
    return ob


jade = mat("Tea", (0.028, 0.081, 0.082))
dark = mat("Edging", (0.012, 0.031, 0.033))
pearl = mat("Limestone", (0.34, 0.293, 0.228))
metal = mat("Brass", (0.51, 0.283, 0.095), 0.35, 0.76)
wall = mat("Backdrop", (0.024, 0.069, 0.079))


def block(c, d, m, b=0.01):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c)
    o = bpy.context.object
    o.dimensions = d
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(m)
    if b:
        bevel = o.modifiers.new("Radius", "BEVEL")
        bevel.width = b
        bevel.segments = 4
        bevel.harden_normals = True
        o.modifiers.new("Normals", "WEIGHTED_NORMAL")
    return o


def light(name, pt, power, size, col, target):
    data = bpy.data.lights.new(name, "AREA")
    data.energy = power
    data.color = col
    data.shape = "DISK"
    data.size = size
    ob = bpy.data.objects.new(name, data)
    scene.collection.objects.link(ob)
    ob.location = pt
    ob.rotation_euler = (V(target) - V(pt)).to_track_quat("-Z", "Y").to_euler()


def lights():
    light("Key", (-3, -4.2, 5), 635, 3.4, (1, 0.812, 0.634), (0, 0, 1))
    light("Fill", (3.6, -3.5, 3.2), 465, 3, (0.76, 0.876, 1), (0, 0, 1))
    light("Rim", (-0.3, 1.65, 4.5), 680, 3.5, (1, 0.831, 0.61), (0, 0, 1.2))


def camera(width, height, span, z, angle):
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    a = math.radians(angle)
    bpy.ops.object.camera_add(
        location=(0, -16 * math.cos(a), z + 16 * math.sin(a)), rotation=(math.pi / 2 - a, 0, 0)
    )
    scene.camera = bpy.context.object
    scene.camera.data.type = "ORTHO"
    scene.camera.data.ortho_scale = span


bounds = {}


def place(key, x, y, z, scale=1, angle=0, pose=None):
    file = src.parent / "game/assets/models" / (key + ".glb")
    previous = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(file), import_pack_images=True)
    objects = set(bpy.data.objects) - previous
    anchor = bpy.data.objects.new(key, None)
    scene.collection.objects.link(anchor)
    anchor.scale = (scale,) * 3
    anchor.rotation_euler.z = math.radians(angle)
    for ob in objects:
        if not ob.parent:
            ob.parent = anchor
        if "-colonly" in ob.name:
            ob.hide_render = True
        if pose:
            for k, (axis, deg) in pose.items():
                if ob.name.split(".")[0] == k or ob.name.endswith("_" + k):
                    ob.rotation_mode = "XYZ"
                    ob.rotation_euler[axis] = math.radians(deg)
    bpy.context.view_layer.update()
    verts = [
        ob.matrix_world @ v.co
        for ob in objects
        if ob.type == "MESH" and not ob.hide_render
        for v in ob.data.vertices
    ]
    limits = [(min(v[k] for v in verts), max(v[k] for v in verts)) for k in range(3)]
    anchor.location = offset = V((x - sum(limits[0]) / 2, y - sum(limits[1]) / 2, z - limits[2][0]))
    limits = [(a + offset[i], b + offset[i]) for i, (a, b) in enumerate(limits)]
    for other, old in bounds.items():
        assert any(b <= c or d <= a for (a, b), (c, d) in zip(limits, old)), (key, other, "overlap")
    bounds[key] = limits
    print("EXHIBIT", key, [(round(a, 3), round(b, 3)) for a, b in limits], flush=True)
    return anchor


def render(path):
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def plinth(x, y, z, w, d, base):
    block((x, y, (z + base - 0.055) / 2), (w, d, z - base - 0.055), jade, 0.024)
    block((x, y, z - 0.063), (w + 0.009, d + 0.009, 0.059), dark, 0.013)
    block((x, y, z - 0.067), (w + 0.016, d + 0.016, 0.009), metal, 0.004)
    block((x, y, z - 0.021), (w + 0.022, d + 0.022, 0.042), pearl, 0.012)


if __name__ == "__main__":
    keys = ["npc_lin_apo", "npc_laoliang", "monster_water_ghost", "monster_paper_child"]
    start = 2 if "monsters" in sys.argv else 0
    for j, x in enumerate([-0.615, 0.58]):
        place(keys[start + j], x, 0, 0, 1.28 if start and j else 1, 7 if j == 0 else -6)
    camera(1430, 1130, 2.45, 0.89, 4)
    block((0, 2.43, 1), (20, 0.15, 10), wall)
    block((0, 0, -0.06), (8, 8, 0.12), jade)
    lights()
    render("/tmp/nh2_" + ("monsters" if start else "people") + ".png")
