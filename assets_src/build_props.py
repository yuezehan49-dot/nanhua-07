"""Nanhua 07. Blender Z up, camera on -Y. All coordinates below are metres.
Run tex_gen.py first. Optional partial rebuild: --python build_props.py -- wall_clock
"""

import bpy, bmesh, sys, random, math
from math import pi, cos, sin, tau, sqrt
from mathutils import Vector as V, Matrix, Euler
from pathlib import Path
from functools import lru_cache

ROOT = Path(__file__).resolve().parents[1]
TEX = ROOT / "assets_src/baked"
MODELS = ROOT / "game/assets/models"
MODELS.mkdir(exist_ok=True, parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))
W, R, B, I, J, C, S, A, N = (
    "Camphor",
    "Vermilion",
    "Brass",
    "Iron",
    "Jade",
    "Celadon",
    "Stone",
    "Clay",
    "Nickel",
)
D, K, G, P, F = "Rosewood", "Ebony", "Gilt", "Porcelain", "Cord"
# Solid colour accents are reserved for small details, glass and bulbs.
swatch = {
    D: ("401b0e", 0.38),
    K: ("201b17", 0.48),
    G: ("e3ae53", 0.31, 0.72),
    P: ("eadfc4", 0.32),
    F: ("9f1710", 0.82),
    "ash": ("898077", 0.97),
    "soot": ("312c28", 0.96),
    "wire": ("393938", 0.25, 0.75),
    "cream": ("ceba8c", 0.72),
    "paper": ("d7be8b", 0.77),
    "rice": ("fff0ca", 0.59),
    "red": ("a8110c", 0.42),
    "orange": ("f27b0f", 0.49),
    "leaf": ("55722a", 0.47),
    "water": ("82afab", 0.09, 0.32),
    "blue": ("214663", 0.27),
    "blade": ("548f90", 0.26, 0.28),
    "glass": ("aad5db", 0.09, 0.24, 0.115),
    "lens": ("a7ceca", 0.09, 0.47, 0.31),
    "crt": ("344951", 0.18, 0.38),
    "black": ("101112", 0.53),
    "bulb": ("ffd595", 0.28, 0, 1, 4),
    "fire": ("ff9b38", 0.32, 0, 1, 5),
    "coal": ("ff4126", 0.52, 0, 1, 2),
}


def srgb(s):
    return [((int(s[i : i + 2], 16) / 255 + 0.055) / 1.055) ** 2.4 for i in (0, 2, 4)] + [1]


@lru_cache(None)
def material(key):
    ma = bpy.data.materials.new("MAT_" + key)
    ma.use_nodes = True
    ma.use_backface_culling = True
    nodes = ma.node_tree.nodes
    link = ma.node_tree.links.new
    p = nodes.get("Principled BSDF")
    p.inputs["Specular IOR Level"].default_value = 0.5
    if key in swatch:
        s, r, *extra = swatch[key]
        p.inputs["Base Color"].default_value = srgb(s)
        p.inputs["Roughness"].default_value = r
        if extra:
            p.inputs["Metallic"].default_value = extra[0]
        if len(extra) > 1 and extra[1] < 1:
            ma.surface_render_method = "BLENDED"
            p.inputs["Alpha"].default_value = extra[1]
        if len(extra) > 2:
            p.inputs["Emission Color"].default_value = srgb(s)
            p.inputs["Emission Strength"].default_value = extra[2]
        return ma

    def path(role):
        return TEX / f"TEX_{key}_{role}.png"

    def tex(role, row):
        im = bpy.data.images.load(str(path(role)), check_existing=True)
        if role != "BaseColor":
            im.colorspace_settings.name = "Non-Color"
        im.pack()
        n = nodes.new("ShaderNodeTexImage")
        n.image = im
        n.location = (-770, row)
        return n.outputs["Color"]

    link(tex("BaseColor", 480), p.inputs["Base Color"])
    sep = nodes.new("ShaderNodeSeparateColor")
    sep.location = (-435, 100)
    link(tex("ORM", 100), sep.inputs[0])
    for a, b in [("Green", "Roughness"), ("Blue", "Metallic")]:
        link(sep.outputs[a], p.inputs[b])
    if path("Normal").exists():
        nm = nodes.new("ShaderNodeNormalMap")
        nm.location = (-423, -280)
        link(tex("Normal", -280), nm.inputs["Color"])
        link(nm.outputs["Normal"], p.inputs["Normal"])
    return ma


def start(key, env=False):
    global title, groups, anchor, asset
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    title = "SM_" + ("Env_" if env else "Prop_") + key.title().replace("_", "") + "_01"
    groups = {}
    asset = key
    random.seed(key)
    anchor = bpy.data.objects.new(title, None)
    bpy.context.collection.objects.link(anchor)
    group("Body")


def group(name="Body", pivot=(0, 0, 0), parent=None):
    global part
    part = groups.setdefault(
        name, dict(center=V(pivot), parent=parent, v=[], f=[], uv=[], idx=[], smooth=[], mats={})
    )


def mesh(verts, faces, mat, uv=None, smooth=False, scale=0.64):
    v = [V(q) for q in verts]
    base = len(part["v"])
    part["v"].extend(q - part["center"] for q in v)
    if uv is None:
        offset = random.random()
        sizes = [max(p[j] for p in v) - min(p[j] for p in v) for j in range(3)]
    for i, f in enumerate(faces):
        m = mat[i] if isinstance(mat, list) else mat
        part["idx"].append(part["mats"].setdefault(m, len(part["mats"])))
        part["f"].append(tuple(j + base for j in f))
        part["smooth"].append(smooth if isinstance(smooth, bool) else smooth[i])
        if uv is None:
            a, b, c = (v[j] for j in f[:3])
            normal = (b - a).cross(c - a)
            axis = max(range(3), key=lambda j: abs(normal[j]))
            u, w = sorted([j for j in range(3) if j != axis], key=lambda j: -sizes[j])
            part["uv"].extend((v[j][u] / scale + offset, v[j][w] / scale + offset) for j in f)
        else:
            part["uv"].extend(uv[i])


@lru_cache(512)
def beveled(size, r, n):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, verts=list(bm.verts), vec=V(size))
    if r:
        bmesh.ops.bevel(
            bm, geom=list(bm.edges), offset=min(r, min(size) * 0.477), segments=n, profile=0.5, affect="EDGES"
        )
    bm.verts.index_update()
    out = [v.co.copy() for v in bm.verts], [tuple(v.index for v in f.verts) for f in bm.faces]
    bm.free()
    return out


def box(c, size, m=W, r=0.005, rot=None, n=2):
    if min(size) < 0.012:
        n = 1
    v, f = beveled(tuple(size), r, n)
    t = Euler(rot).to_matrix() if rot else Matrix.Identity(3)
    mesh([V(c) + t @ q for q in v], f, m)


def beam(a, b, w, d, m=W, r=0.004, n=2):
    dv = V(b) - V(a)
    rot = Z.rotation_difference(dv.normalized()).to_euler()
    box((V(a) + V(b)) / 2, (w, d, dv.length), m, r, rot, n)


def lathe(c, prof, m, n=40, axis=Z, cap=True, ellipse=1, wrap=None):
    # Radius, axial distance. Traverse bottom to top on outside, back on inside.
    axis = V(axis).normalized()
    u = Y.cross(axis).normalized() if abs(axis.y) < 0.99 else X
    w = axis.cross(u)
    vs = []
    fs = []
    uv = []
    sm = []
    mats = []
    length = 0
    for i, (rad, h) in enumerate(prof):
        rad = max(rad, 0.00003)
        off = i * n
        ring = V(c) + axis * h
        for j in range(n):
            a = tau * j / n
            vs.append(ring + rad * (u * cos(a) + w * ellipse * sin(a)))
        if not i:
            continue
        dist = math.hypot(rad - prof[i - 1][0], h - prof[i - 1][1])
        k = wrap or (tau * max(t[0] for t in prof))
        size = max(0.085, min(0.82, k))
        for j in range(n):
            a = off + j
            b = off + (j + 1) % n
            fs.append((a - n, b - n, b, a))
            sm.append(True)
            mats.append(m[i - 1] if isinstance(m, list) else m)
            x1, x2 = j / n, (j + 1) / n
            y1, y2 = length / size, (length + dist) / size
            uv.append(((x1, y1), (x2, y1), (x2, y2), (x1, y2)))
        length += dist
    if cap:
        for off, d in [(0, -1), (len(vs) - n, 1)]:
            if cap == "end" and d < 0:
                continue
            order = list(range(n))[::d]
            fs.append(tuple(off + j for j in order))
            uv.append([(0.5 + 0.494 * cos(tau * j / n), 0.5 + 0.494 * sin(tau * j / n)) for j in order])
            sm.append(False)
            mats.append(m[0 if d < 0 else -1] if isinstance(m, list) else m)
    mesh(vs, fs, mats, uv, sm)


def cyl(c, r, h, m=B, n=28, axis=Z, b=0.0015):
    if r < 0.008:
        n = min(n, 10)
    b = min(0.32 * h, r * 0.33, b)
    lathe(c, [(r - b, -h / 2), (r, -h / 2 + b), (r, h / 2 - b), (r - b, h / 2)], m, n, axis)


def rod(a, b, r, m=B, n=12):
    d = V(b) - V(a)
    cyl((V(a) + V(b)) / 2, r, d.length, m, n, d)


def orb(c, r, m=B, n=18, k=10, axis=Z):
    a, b, z = (r, r, r) if isinstance(r, (int, float)) else r
    # True pole vertices, no microscopic caps or zero-area triangles.
    if max(a, b, z) < 0.005:
        n, k = 5, 3
    elif max(a, b, z) < 0.015:
        n, k = min(n, 9), min(k, 5)
    rot = Z.rotation_difference(V(axis).normalized())
    vv = [V(c) - rot @ (Z * z)]
    ff = []
    for i in range(1, k):
        phi = i * pi / k
        for j in range(n):
            t = j * tau / n
            u = 1 + (i - 1) * n + j
            w = 1 + (i - 1) * n + (j + 1) % n
            vv.append(V(c) + rot @ V((a * sin(phi) * cos(t), b * sin(phi) * sin(t), -z * cos(phi))))
            ff.append((0, w, u) if i == 1 else (u - n, w - n, w, u))
            if i == k - 1:
                ff.append((u, w, 1 + (k - 1) * n))
    vv.append(V(c) + rot @ (Z * z))
    mesh(vv, ff, m, smooth=True, scale=max(a, b, z) * 3)


def tube(pts, r, m=B, n=8, loop=False):
    if not isinstance(r, list) and r < 0.005:
        n = min(n, 6)
    path = [V(p) for p in pts]
    vs = []
    fs = []
    uv = []
    step = 0
    for i, q in enumerate(path):
        v = (path[(i + 1) % len(path)] if loop or i < len(path) - 1 else q) - (path[i - 1] if loop or i else q)
        t = v.normalized()
        if not i:
            u = X if abs(t.x) < 0.95 else Y
        u = (u - u.dot(t) * t).normalized()
        w = t.cross(u)
        rad = r[i] if isinstance(r, list) else r
        for j in range(n):
            a = j * tau / n
            vs.append(q + rad * (u * cos(a) + w * sin(a)))
    for i in range(len(path) if loop else len(path) - 1):
        ii = (i + 1) % len(path)
        new = step + (path[ii] - path[i]).length / max(0.055, 24 * (r[0] if isinstance(r, list) else r))
        for j in range(n):
            jj = (j + 1) % n
            fs.append((i * n + j, i * n + jj, ii * n + jj, ii * n + j))
            uv.append([(j / n, step), ((j + 1) / n, step), ((j + 1) / n, new), (j / n, new)])
        step = new
    if not loop:
        for off, d in [(0, -1), (len(vs) - n, 1)]:
            fs.append(tuple(off + j for j in range(n)[::d]))
            uv.append([(0.5 + 0.49 * cos(j * tau / n), 0.5 + 0.49 * sin(j * tau / n)) for j in range(n)[::d]])
    mesh(vs, fs, m, uv, True)


def ring(c, r, t, m=B, axis=Z, n=36, k=7, ratio=1):
    if r < 0.024:
        n = min(n, 16)
    elif r < 0.06:
        n = min(n, 26)
    a = V(axis).normalized()
    u = X if abs(a.x) < 0.9 else Y
    w = a.cross(u)
    tube([V(c) + r * (u * cos(j * tau / n) + ratio * w * sin(j * tau / n)) for j in range(n)], t, m, k, True)


def panel(c, w, h, m, side="front", rect=(0, 0, 1, 1)):
    u, v = {"front": (X, Z), "top": (X, Y), "back": (-X, Z), "left": (-Y, Z), "right": (Y, Z)}[side]
    a, b, d, e = rect
    mesh(
        [V(c) + w * i * u / 2 + h * j * v / 2 for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]],
        [(0, 1, 2, 3)],
        m,
        [[(a, b), (d, b), (d, e), (a, e)]],
    )


def medallion(c, r, m, axis=-Y, n=64, ratio=1):
    t = [(cos(i * tau / n), sin(i * tau / n)) for i in range(n)]
    mesh(
        [V(c) + r * (X * x + V(axis).cross(X) * y * ratio) for x, y in t],
        [tuple(range(n))],
        m,
        [[((x + 1) * 0.5, (y + 1) * 0.5) for x, y in t]],
    )


def frame(x, y, z, w, h, t, d, m, r=0.003):
    for s in (-1, 1):
        box((x, y, z + s * (h - t) / 2), (w, d, t), m, r)
        box((x + s * (w - t) / 2, y, z), (t, d, h - 2 * t), m, r)


def pull(x, y, z, width=0.105, m=B):
    for s in (-1, 1):
        cyl((x + s * width / 2, y - 0.005, z), 0.014, 0.012, m, 18, -Y)
    tube(
        [
            (
                x + width / 2 * cos(t * pi / 16),
                y - 0.017 - 0.012 * sin(t * pi / 16),
                z - 0.034 * sin(t * pi / 16),
            )
            for t in range(17)
        ],
        0.005,
        m,
    )


def finish(*, exact_names=False, prepare=None):
    total = 0
    for key, d in groups.items():
        if not d["v"]:
            continue
        name = key if exact_names else title + "_" + key
        me = bpy.data.meshes.new(name)
        me.from_pydata(d["v"], [], d["f"])
        me.update()
        for mat in d["mats"]:
            me.materials.append(material(mat))
        me.polygons.foreach_set("material_index", d["idx"])
        me.polygons.foreach_set("use_smooth", d["smooth"])
        layer = me.uv_layers.new(name="UVMap")
        layer.data.foreach_set("uv", [q for pair in d["uv"] for q in pair])
        me.update()
        total += sum(len(f) - 2 for f in d["f"])
        ob = bpy.data.objects.new(name, me)
        bpy.context.collection.objects.link(ob)
        parent = d["parent"]
        ob.parent = groups[parent]["obj"] if parent else anchor
        ob.location = d["center"] - (groups[parent]["center"] if parent else V())
        d["obj"] = ob
        # Avoid tangent ambiguity on complex n-gons in glTF.
        mod = ob.modifiers.new("Triangles", "TRIANGULATE")
        mod.min_vertices = 5
    if prepare:
        prepare()
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action="SELECT")
    bpy.context.view_layer.objects.active = anchor
    out = MODELS / (asset + ".glb")
    result = bpy.ops.export_scene.gltf(
        filepath=str(out),
        export_format="GLB",
        use_selection=True,
        export_yup=True,
        export_apply=True,
        export_materials="EXPORT",
        export_texcoords=True,
        export_normals=True,
        export_tangents=True,
        export_image_format="AUTO",
    )
    assert "FINISHED" in result and out.stat().st_size > 5000
    print("DONE", asset, total, "triangles", out.stat().st_size, flush=True)


def build(tasks, env=False):
    sel = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    for fn in tasks:
        if not sel or fn.__name__ in sel:
            start(fn.__name__, env)
            fn()
            finish()


def incense_burner():
    lathe(
        (0, 0, 0),
        [
            (0.037, 0.026),
            (0.062, 0.03),
            (0.081, 0.04),
            (0.093, 0.057),
            (0.095, 0.076),
            (0.09, 0.092),
            (0.075, 0.104),
            (0.074, 0.112),
            (0.086, 0.116),
            (0.086, 0.122),
            (0.081, 0.125),
            (0.075, 0.121),
            (0.067, 0.107),
            (0.08, 0.084),
            (0.082, 0.06),
            (0.069, 0.047),
            (0.045, 0.042),
        ],
        C,
        56,
    )
    for r, z in [(0.080, 0.124), (0.075, 0.110), (0.091, 0.090), (0.087, 0.048)]:
        ring((0, 0, z), r, 0.0017, B)
    for i in range(3):
        a = i * tau / 3 - pi / 2
        lathe(
            (0.059 * cos(a), 0.059 * sin(a), 0),
            [(0.012, 0), (0.014, 0.003), (0.012, 0.015), (0.02, 0.037), (0.016, 0.044)],
            C,
            20,
        )
    for s in (-1, 1):
        tube(
            [
                (s * x, 0, z)
                for x, z in [
                    (0.083, 0.066),
                    (0.106, 0.077),
                    (0.12, 0.099),
                    (0.123, 0.129),
                    (0.115, 0.142),
                    (0.101, 0.14),
                    (0.095, 0.128),
                    (0.098, 0.116),
                    (0.08, 0.11),
                ]
            ],
            0.008,
            C,
            12,
        )
        orb((s * 0.115, 0, 0.142), 0.006, B)
    for i in range(18):
        a = tau * i / 18
        orb((0.091 * cos(a), 0.091 * sin(a), 0.066), (0.006, 0.006, 0.013), C, 8, 5)
    orb((0, 0, 0.103), (0.069, 0.069, 0.015), "ash", 36)
    for i in range(89):
        a = random.random() * tau
        r = 0.066 * sqrt(random.random())
        orb(
            (r * cos(a), r * sin(a), 0.103 + 0.014 * sqrt(1 - (r / 0.069) ** 2)),
            (0.002, 0.0015, 0.0015),
            random.choice(["ash", "soot", "cream"]),
            6,
            3,
        )
    for i in (-1, 0, 1):
        group("Incense" + str(i + 2))
        a = V((i * 0.022, 0, 0.11))
        b = V((i * 0.038, 0, 0.356 - 0.019 * abs(i)))
        rod(a, b, 0.0026, F)
        rod(a, a + (b - a) * 0.21, 0.00265, "cream")
        orb(b, 0.003, "coal", 10, 6)
        tube([b, b + Z * 0.006, b + Z * 0.012 + X * 0.0017, b + Z * 0.016 + X * 0.003], 0.00275, "ash")


def bowl(x, y, r, h, m=C, z=0):
    prof = [
        (0.43, 0),
        (0.47, 0.06),
        (0.46, 0.18),
        (0.58, 0.24),
        (0.78, 0.40),
        (0.92, 0.67),
        (1, 0.97),
        (0.98, 1),
        (0.935, 0.98),
        (0.864, 0.71),
        (0.73, 0.48),
        (0.54, 0.32),
        (0.38, 0.28),
    ]
    lathe((x, y, z), [(a * r, b * h) for a, b in prof], m, 44)
    for a, b in [(0.99, 0.987), (0.89, 0.61)]:
        ring((x, y, z + b * h), a * r, 0.0015, "blue" if m == P else B)


def offering_plates():
    bowl(0, 0.022, 0.11, 0.036, P)
    for x, y, m in [(-0.042, -0.003, "red"), (0.042, 0.002, "orange"), (0, 0.063, "orange")]:
        z = 0.063
        if m == "red":
            lathe(
                (x, y, z),
                [
                    (0.009, -0.036),
                    (0.022, -0.033),
                    (0.034, -0.013),
                    (0.041, 0.008),
                    (0.039, 0.024),
                    (0.031, 0.035),
                    (0.02, 0.039),
                    (0.006, 0.03),
                ],
                m,
                32,
            )
            rod((x, y, z + 0.029), (x + 0.006, y, z + 0.052), 0.0022, W)
            tube(
                [(x + 0.003 + i * 0.002, y, z + 0.045 + 0.007 * sin(pi * i / 16)) for i in range(17)],
                [0.0005 + 0.008 * sin(pi * i / 16) for i in range(17)],
                "leaf",
                5,
            )
        else:
            orb((x, y, z), (0.038, 0.038, 0.034), m, 26, 14)
            orb((x, y, z + 0.034), (0.007, 0.006, 0.002), "leaf", 10, 5)
    group("Water")
    bowl(-0.213, 0.03, 0.076, 0.076)
    cyl((-0.213, 0.03, 0.057), 0.064, 0.003, "water", 48)
    ring((-0.213, 0.03, 0.059), 0.062, 0.0009, C)
    group("Cakes")
    bowl(0.211, 0.024, 0.081, 0.031, P)
    for x, y in [(0.18, 0.002), (0.241, 0.002), (0.211, 0.052)]:
        cyl((x, y, 0.044), 0.026, 0.039, "rice", 24, b=0.004)
        for i in range(10):
            a = i * tau / 10
            cyl((x + 0.023 * cos(a), y + 0.023 * sin(a), 0.044), 0.004, 0.032, "rice", 8)
        orb((x, y, 0.064), (0.006, 0.006, 0.0016), F, 10, 4)
    for i, (key, xx) in enumerate([("Wedding", -0.071), ("Funeral", 0.058)]):
        group(key)
        vv = []
        ff = []
        uv = []
        for j in range(25):
            a = j / 24
            for k in [0, 1]:
                b = k + random.uniform(-0.047, 0.047)
                if i == 0 and k == 1:
                    b -= 0.15 * a
                vv.append(
                    (
                        xx + 0.117 * (a - 0.5) + (0.032 if i else -0.02) * b,
                        -0.209 + 0.112 * b + 0.015 * a,
                        0.001 + i * 0.0019 + 0.0007 * sin(27 * a),
                    )
                )
            if j:
                ff.append((2 * j - 2, 2 * j, 2 * j + 1, 2 * j - 1))
                uv.append([((a - 1 / 24), 0), (a, 0), (a, 1), (a - 1 / 24, 1)])
        mesh(vv, ff, key, uv)
        mesh([(x, y, z - 0.00019) for x, y, z in vv], [f[::-1] for f in ff], F if i == 0 else "paper")


def rice_jar():
    lathe(
        (0, 0, 0),
        [
            (0.174, 0),
            (0.188, 0.012),
            (0.191, 0.044),
            (0.233, 0.137),
            (0.281, 0.25),
            (0.305, 0.35),
            (0.31, 0.417),
            (0.298, 0.49),
            (0.26, 0.566),
            (0.222, 0.614),
            (0.222, 0.635),
            (0.246, 0.645),
            (0.247, 0.663),
            (0.24, 0.672),
            (0.217, 0.672),
            (0.202, 0.66),
            (0.201, 0.609),
            (0.238, 0.557),
            (0.277, 0.484),
            (0.289, 0.409),
            (0.28, 0.309),
            (0.245, 0.224),
            (0.163, 0.051),
            (0.137, 0.045),
        ],
        A,
        64,
    )
    for r, z in [(0.19, 0.032), (0.293, 0.50), (0.285, 0.517), (0.261, 0.561), (0.222, 0.629), (0.243, 0.65)]:
        ring((0, 0, z), r, 0.005, D, n=56)
    for s in (-1, 1):
        tube(
            [
                (
                    s * (0.24 + 0.072 * sin(i * pi / 20)),
                    0.073 * cos(i * pi / 20),
                    0.548 - 0.049 * sin(i * pi / 20),
                )
                for i in range(21)
            ],
            0.015,
            A,
            10,
        )
    group("Lid", (0, 0.173, 0.679))
    cyl((0, 0.173, 0.685), 0.241, 0.025, W, 56, b=0.005)
    for i in range(-3, 4):
        a = 0.065 * i
        box((a, 0.173, 0.698), (0.002, sqrt(0.24**2 - a * a) * 2, 0.0014), D, 0)
    for s in (-1, 1):
        box((0, 0.173 + s * 0.119, 0.707), (0.398, 0.032, 0.019), W)
    tube(
        [
            (-0.071, 0.173, 0.698),
            (-0.07, 0.173, 0.74),
            (-0.056, 0.173, 0.747),
            (0.056, 0.173, 0.747),
            (0.07, 0.173, 0.74),
            (0.071, 0.173, 0.698),
        ],
        0.012,
        D,
    )
    group("Rice")
    orb((-0.03, 0, 0.051), (0.121, 0.116, 0.022), "cream", 32)
    for i in range(164):
        a = random.random() * tau
        r = 0.12 * sqrt(random.random())
        c = (-0.03 + cos(a) * r, sin(a) * r, 0.052 + 0.022 * sqrt(1 - (r / 0.123) ** 2))
        orb(c, (0.0017, 0.0017, 0.0041), random.choice(["rice", "paper"]), 6, 4, (sin(i), cos(i), 0.18))
    panel((0.056, -0.014, 0.075), 0.123, 0.054, "PaperNote", "top")
    mesh([(-0.0055, 0.013, 0.075), (0.1175, 0.013, 0.075), (0.032, 0.066, 0.071)], [(0, 1, 2)], "paper")
    group("Scoop")
    lathe(
        (0.18, -0.078, 0.672),
        [
            (0.022, 0),
            (0.049, 0.012),
            (0.06, 0.036),
            (0.061, 0.057),
            (0.058, 0.059),
            (0.054, 0.055),
            (0.05, 0.028),
            (0.04, 0.018),
            (0.022, 0.008),
        ],
        B,
        32,
    )
    ring((0.18, -0.078, 0.730), 0.06, 0.0026, B)
    beam((0.19, -0.129, 0.723), (0.245, -0.333, 0.765), 0.024, 0.009, B)
    rod((0.21, -0.21, 0.741), (0.245, -0.333, 0.765), 0.015, W, 18)


def wall_clock():
    # The backboard is flush with the wall at y=0.
    box((0, -0.043, 0), (0.306, 0.086, 0.572), W, 0.019, n=4)
    for s in (-1, 1):
        for z, w, d, h in [
            (0.289, 0.346, 0.126, 0.024),
            (0.309, 0.322, 0.119, 0.018),
            (0.323, 0.281, 0.099, 0.015),
        ]:
            box((0, -d / 2, s * z), (w, d, h), D if h == 0.018 else W, 0.006)
        lathe(
            (s * 0.137, -0.103, -0.026),
            [(0.016, -0.238), (0.016, -0.211), (0.01, -0.20), (0.013, 0.19), (0.017, 0.202), (0.017, 0.232)],
            W,
            18,
        )
        for z in [-0.24, 0.177]:
            ring((s * 0.137, -0.103, z), 0.015, 0.002, B, n=16)
    box((0, -0.089, -0.155), (0.21, 0.014, 0.236), K)
    frame(0, -0.113, -0.154, 0.219, 0.229, 0.018, 0.038, W)
    frame(0, -0.135, -0.154, 0.193, 0.209, 0.004, 0.004, B)
    panel((0, -0.136, -0.154), 0.183, 0.2, "glass")
    for s in (-1, 1):
        tube(
            [(s * 0.088 * cos(i * pi / 44), -0.137, -0.215 + 0.038 * sin(i * pi / 44)) for i in range(23)],
            0.0016,
            B,
        )
    group("Pendulum", (0, -0.105, -0.007))
    box((0, -0.109, -0.11), (0.012, 0.007, 0.19), B, 0.002)
    cyl((0, -0.113, -0.177), 0.056, 0.012, B, 44, -Y, 0.004)
    ring((0, -0.12, -0.177), 0.046, 0.002, G, -Y)
    orb((0, -0.121, -0.177), (0.03, 0.03, 0.006), B, 24, 8, -Y)
    group()
    c = V((0, -0.102, 0.117))
    cyl(c, 0.151, 0.038, D, 64, -Y, 0.008)
    ring(c - Y * 0.02, 0.139, 0.008, B, -Y, 64)
    medallion(c - Y * 0.021, 0.134, "Dial")
    ring(c - Y * 0.034, 0.134, 0.003, G, -Y, 64)
    medallion(c - Y * 0.036, 0.134, "glass")
    for name, l, width, ang, depth in [("Hour", 0.074, 0.008, -60, 0.024), ("Minute", 0.107, 0.005, 60, 0.028)]:
        o = c - Y * depth
        group(name, o)
        a = math.radians(ang)
        q = V((sin(a), 0, cos(a)))
        beam(o - q * 0.019, o + q * l, width, 0.0025, K, 0.0009)
        orb(o + q * 0.047, (width * 0.83, 0.002, 0.008), K, 12, 5)
    cyl(c - Y * 0.031, 0.007, 0.005, B, 20, -Y)


def scroll(x, y, z, r, sign=1, m=B, th=0.004):
    tube(
        [
            (x + sign * r * (1 - j / 35) * cos(j * 0.254), y, z + r * (1 - j / 35) * sin(j * 0.254))
            for j in range(34)
        ],
        th,
        m,
        6,
    )


def shrine_altar():
    # Recessed drawer runners and a free-moving lower compartment.
    for s in (-1, 1):
        for t in (-1, 1):
            x, y = 0.456 * s, 0.203 * t
            box((x, y, 0.376), (0.077, 0.078, 0.745), W, 0.009)
            for z, w, h, m in [
                (0.0375, 0.097, 0.075, D),
                (0.087, 0.093, 0.015, B),
                (0.52, 0.094, 0.025, D),
                (0.59, 0.105, 0.063, W),
            ]:
                box((x, y, z), (w, w, h), m, 0.005)
        box((s * 0.455, 0, 0.43), (0.038, 0.365, 0.57), W)
        box((s * 0.446, -0.246, 0.301), (0.013, 0.009, 0.34), B)
        box((s * 0.405, -0.218, 0.394), (0.027, 0.032, 0.354), D)
        box((s * 0.399, -0.239, 0.336), (0.009, 0.008, 0.271), G)
    box((0, 0.218, 0.423), (0.92, 0.039, 0.636), W)
    for z, w, d, h, m in [
        (0.143, 0.99, 0.479, 0.047, D),
        (0.174, 0.962, 0.47, 0.018, B),
        (0.201, 0.954, 0.477, 0.04, W),
        (0.55, 0.975, 0.477, 0.037, D),
        (0.581, 1.012, 0.487, 0.034, W),
        (0.606, 1.032, 0.49, 0.012, B),
        (0.754, 1.018, 0.486, 0.03, D),
        (0.782, 1.088, 0.538, 0.035, W),
        (0.802, 1.089, 0.542, 0.01, B),
        (0.815, 1.10, 0.55, 0.01, D),
    ]:
        box((0, 0, z), (w, d, h), m, 0.004)
    box((0, -0.192, 0.386), (0.779, 0.035, 0.331), D)
    frame(0, -0.217, 0.386, 0.746, 0.286, 0.019, 0.022, W)
    frame(0, -0.231, 0.386, 0.687, 0.237, 0.005, 0.007, B)
    for i in range(-2, 3):
        x = i * 0.129
        tube(
            [(x + dx, -0.225, 0.386 + dz) for dx, dz in [(0, 0.093), (-0.064, 0), (0, -0.093), (0.064, 0)]],
            0.008,
            W,
            6,
            True,
        )
        ring((x, -0.226, 0.386), 0.035, 0.004, B, -Y, 22, 6)
        orb((x, -0.23, 0.386), 0.014, B, 10, 5)
    group("SecretSlot", (0, -0.2, 0.116))
    box((0, 0, 0.093), (0.796, 0.431, 0.012), W)
    for t in (-1, 1):
        box((t * 0.391, 0, 0.115), (0.014, 0.429, 0.04), W)
    ring((-0.078, -0.155, 0.104), 0.018, 0.003, B, n=20)
    rod((-0.061, -0.155, 0.104), (0.028, -0.155, 0.104), 0.004, B)
    for i in [0, 1]:
        box((0.016 + i * 0.011, -0.162, 0.104), (0.006, 0.016, 0.007), B, 0.001)
    panel((0.154, -0.133, 0.100), 0.152, 0.104, "Letter", "top")
    box((0, -0.225, 0.112), (0.781, 0.019, 0.042), D)
    box((0, -0.235, 0.118), (0.177, 0.005, 0.011), K)
    group("LeftWedge", (-0.49, 0, 0.164))
    box((-0.503, -0.133, 0.158), (0.078, 0.044, 0.038), R)
    for i in (-1, 0, 1):
        x = i * 0.326
        group("Drawer" + str(i + 2), (x, 0, 0.673))
        box((x, -0.222, 0.674), (0.319, 0.031, 0.121), W)
        box((x, 0.012, 0.619), (0.312, 0.441, 0.012), W)
        for side in (-1, 1):
            box((x + side * 0.149, 0.012, 0.675), (0.014, 0.434, 0.113), W)
        box((x, 0.226, 0.675), (0.313, 0.014, 0.113), W)
        frame(x, -0.245, 0.674, 0.296, 0.098, 0.012, 0.017, D)
        frame(x, -0.25, 0.674, 0.269, 0.075, 0.004, 0.006, B)
        cyl((x, -0.25, 0.684), 0.025, 0.018, B, 20, -Y)
        ring((x, -0.27, 0.668), 0.021, 0.004, G, -Y, 18)
    group()
    box((0, 0.20, 1.104), (0.805, 0.049, 0.567), D)
    box((0, 0.169, 1.105), (0.678, 0.023, 0.487), R)
    frame(0, 0.151, 1.104, 0.671, 0.473, 0.009, 0.012, B)
    for s in (-1, 1):
        for x in [0.18, 0.284]:
            box((s * x, 0.14, 1.1), (0.009, 0.018, 0.44), W)
        for i in range(4):
            z = 0.944 + i * 0.093
            ring((s * 0.232, 0.131, z), 0.047, 0.004, B, -Y, 20, 6, 1.042)
        box((s * 0.381, 0.09, 1.1), (0.031, 0.248, 0.54), W)
        for y in [-0.057, 0.183]:
            lathe(
                (s * 0.381, y, 0.821),
                [
                    (0.056, 0),
                    (0.057, 0.027),
                    (0.042, 0.04),
                    (0.035, 0.079),
                    (0.033, 0.4),
                    (0.044, 0.426),
                    (0.048, 0.463),
                    (0.04, 0.483),
                ],
                R,
                24,
            )
            for z, r in [(0.854, 0.05), (0.89, 0.038), (1.223, 0.037), (1.249, 0.046), (1.271, 0.05)]:
                ring((s * 0.381, y, z), r, 0.004, B, n=24, k=6)
            for i in range(7):
                a = i * tau / 7
                rod(
                    (s * 0.381 + 0.034 * cos(a), y + 0.034 * sin(a), 0.902),
                    (s * 0.381 + 0.033 * cos(a), y + 0.033 * sin(a), 1.21),
                    0.0026,
                    G,
                    6,
                )
        scroll(s * 0.284, -0.066, 1.208, 0.066, s, B, 0.007)
        tube([(s * (0.355 - 0.19 * i / 20), -0.069, 1.11 + 0.156 * sqrt(i / 20)) for i in range(21)], 0.01, W)
        for j in range(3):
            box(
                (s * 0.38, -0.049, 1.278 + 0.028 * j),
                (0.11 + 0.061 * j, 0.13 + 0.048 * j, 0.031),
                W if j != 1 else B,
            )
    # Memorial stele with a stepped lotus seat and a flame crown.
    for z, w, d, h, m in [
        (0.846, 0.243, 0.135, 0.045, D),
        (0.875, 0.217, 0.107, 0.02, B),
        (0.895, 0.168, 0.098, 0.028, W),
    ]:
        box((0, 0.076, z), (w, d, h), m)
    box((0, 0.074, 1.08), (0.129, 0.05, 0.357), D, 0.016, n=4)
    frame(0, 0.044, 1.078, 0.117, 0.347, 0.008, 0.012, B)
    panel((0, 0.037, 1.078), 0.103, 0.332, "Tablet")
    orb((0, 0.074, 1.253), (0.058, 0.024, 0.035), B)
    for j in range(5):
        box((0, 0.057, 1.313 + j * 0.022), (0.793 + j * 0.041, 0.295 + j * 0.022, 0.023), [D, R, W, B, D][j])
    for i in range(-7, 8):
        x = 0.054 * i
        box((x, -0.106, 1.31), (0.032, 0.022, 0.049), B, 0.004)
    box((0, -0.145, 1.329), (0.372, 0.053, 0.118), D)
    frame(0, -0.174, 1.329, 0.364, 0.112, 0.007, 0.014, B)
    panel((0, -0.183, 1.329), 0.349, 0.098, "Eaves")

    # Hip roof. Each rafter fans outward from the ridge and curls at the eaves.
    def roof(t, v, s):
        return (
            t * (0.327 + 0.215 * v),
            0.064 + s * 0.262 * v,
            1.574 - 0.175 * (v**0.66) + 0.036 * t**6 + 0.084 * t**8 * v**4,
        )

    for s in (-1, 1):
        for j in range(-12, 12):
            a = j / 12
            vs = [roof(a + i / 12, k / 8, s) for k in range(9) for i in (0, 1)]
            ff = [(i, i + 1, i + 3, i + 2)[::s] for i in range(0, 16, 2)]
            mesh(vs, ff, D)
            mesh([V(q) - Z * 0.012 for q in vs], [f[::-1] for f in ff], W)
            tube(vs[::2], 0.009, W, 6)
            orb(vs[-2], 0.011, B, 8, 5)
        eave = [roof(j / 28, 1, s) for j in range(-28, 29)]
        tube(eave, 0.016, B, 9)
        tube([V(q) - Z * 0.021 for q in eave], 0.014, R)
        for t in (-1, 1):
            vs = [roof(t, k / 14, s) for k in range(15)]
            tube(vs + [(t * 0.56, 0.064 + s * 0.277, 1.558), (t * 0.563, 0.064 + s * 0.277, 1.592)], 0.014, B)
            if s == -1:
                rod((t * 0.491, -0.197, 1.453), (t * 0.491, -0.197, 1.271), 0.0028, F)
                orb((t * 0.491, -0.197, 1.317), 0.019, B)
                lathe(
                    (t * 0.491, -0.197, 1.19),
                    [(0.024, 0), (0.018, 0.073), (0.01, 0.106), (0.018, 0.111)],
                    F,
                    16,
                )
    # Close the two end hips from ridge to side eave.
    for t in (-1, 1):
        side = [roof(t, k / 14, s) for k in range(15) for s in (-1, 1)]
        side[0] = V(side[0]) + V((0, -0.0004, 0))
        side[1] = V(side[1]) + V((0, 0.0004, 0))
        faces = [(j, j + 2, j + 3, j + 1)[::t] for j in range(0, 28, 2)]
        mesh(side, faces, W)
        mesh([V(q) - Z * 0.011 for q in side], [f[::-1] for f in faces], D)
        tube([side[-2], side[-1]], 0.015, B)
        for k in range(1, 8):
            u = k / 8
            tube([V(side[j]).lerp(V(side[j + 1]), u) for j in range(2, 30, 2)], 0.008, W, 6)
    tube([(0.351 * j / 18, 0.064, 1.587 + 0.049 * (j / 18) ** 6) for j in range(-18, 19)], 0.019, B)
    orb((0, 0.064, 1.619), 0.033, R)
    for s in (-1, 1):
        group("OilLamp" + str(s + 2), (s * 0.268, -0.068, 0.82))
        c = (s * 0.268, -0.068, 0.82)
        lathe(
            c,
            [
                (0.044, 0),
                (0.045, 0.008),
                (0.022, 0.014),
                (0.013, 0.038),
                (0.014, 0.058),
                (0.045, 0.09),
                (0.049, 0.103),
                (0.041, 0.106),
                (0.03, 0.093),
            ],
            B,
            32,
        )
        lathe(
            c,
            [
                (0.039, 0.098),
                (0.048, 0.121),
                (0.046, 0.15),
                (0.03, 0.179),
                (0.025, 0.209),
                (0.031, 0.231),
                (0.028, 0.231),
                (0.021, 0.21),
                (0.026, 0.18),
                (0.042, 0.145),
                (0.035, 0.099),
            ],
            "glass",
            28,
        )
        lathe(c, [(0.003, 0.101), (0.012, 0.117), (0.009, 0.136), (0.001, 0.164)], "fire", 18)


def vanity_mirror():
    for s in [-1, 1]:
        x = 0.253 * s
        box((x, 0, 0.041), (0.073, 0.38, 0.055), W, 0.015, n=3)
        for j in [-1, 1]:
            cyl((x, j * 0.142, 0.012), 0.034, 0.024, D)
            tube(
                [(x, j * 0.167 * (1 - i / 16) ** 2, 0.072 + 0.195 * (i / 16) ** 1.7) for i in range(17)],
                0.015,
                W,
            )
        lathe(
            (x, 0, 0.064),
            [
                (0.031, 0),
                (0.031, 0.062),
                (0.02, 0.09),
                (0.023, 0.183),
                (0.026, 0.25),
                (0.017, 0.306),
                (0.018, 0.801),
                (0.029, 0.838),
                (0.029, 0.905),
                (0.017, 0.93),
                (0.016, 1.052),
                (0.024, 1.093),
            ],
            W,
            24,
        )
        orb((x, 0, 1.184), 0.032, W)
        for z in [0.138, 0.324, 0.902, 0.971, 1.155]:
            ring((x, 0, z), 0.024, 0.004, B, n=22)
        cyl((x, 0, 0.939), 0.019, 0.109, B, 24, X)
        orb((s * 0.308, 0, 0.939), 0.019, B)
    box((0, 0, 0.165), (0.49, 0.055, 0.066), W)
    rod((-0.248, 0, 0.229), (0.248, 0, 0.229), 0.012, B)
    group("Swivel", (0, 0, 0.939))
    # Elliptical back, stepped frame and a brass inner lip.
    c = V((0, 0, 0.939))
    lathe(
        c,
        [
            (0.209, -0.024),
            (0.218, -0.019),
            (0.22, 0.016),
            (0.215, 0.024),
            (0.2, 0.027),
            (0.191, 0.022),
            (0.185, 0.012),
            (0.184, 0.002),
        ],
        W,
        96,
        -Y,
        ellipse=3.20,
    )
    for r, t, y, m in [
        (0.216, 0.005, -0.023, D),
        (0.201, 0.004, -0.027, B),
        (0.19, 0.004, -0.022, G),
        (0.21, 0.003, 0.023, B),
    ]:
        ring((0, y, 0.939), r, t, m, -Y, 96, 8, 3.2)
    medallion((0, -0.014, 0.939), 0.187, "Mirror", -Y, 96, 3.2)
    panel((0, 0.0245, 0.94), 0.338, 0.059, "MirrorNote", "back")
    for s in (-1, 1):
        scroll(0.064 * s, -0.022, 1.571, 0.036, s, B)
    orb((0, -0.016, 1.616), (0.029, 0.017, 0.034), B)
    orb((0, -0.031, 1.618), (0.014, 0.009, 0.02), J)


def opera_trunk():
    for s in (-1, 1):
        for t in (-1, 1):
            box((s * 0.351, t * 0.192, 0.026), (0.085, 0.079, 0.052), D)
        box((0, s * 0.232, 0.214), (0.837, 0.032, 0.359), R, 0.008)
        box((s * 0.401, 0, 0.214), (0.031, 0.434, 0.36), R, 0.008)
        box((s * 0.423, 0, 0.245), (0.017, 0.23, 0.095), I)
        for j in (-1, 1):
            cyl((s * 0.439, 0.081 * j, 0.253), 0.023, 0.032, B, 18, X)
            box((s * 0.425, j * 0.194, 0.223), (0.018, 0.029, 0.332), I)
        tube(
            [
                (
                    s * (0.454 + 0.014 * sin(i * pi / 20)),
                    0.08 * cos(i * pi / 20),
                    0.252 - 0.093 * sin(i * pi / 20),
                )
                for i in range(21)
            ],
            0.011,
            B,
        )
        panel((s * 0.222, -0.249, 0.223), 0.264, 0.234, "Plum")
        box((s * 0.371, -0.251, 0.212), (0.034, 0.009, 0.36), I, 0.002)
        for i in range(6):
            orb((s * 0.371, -0.257, 0.079 + 0.056 * i), 0.007, B, 9, 5)
    box((0, 0, 0.049), (0.827, 0.474, 0.033), W)
    box((0, 0, 0.075), (0.26, 0.32, 0.019), "blue")
    panel((0, 0, 0.085), 0.249, 0.312, "Libretto", "top")
    panel((0.06, -0.064, 0.086), 0.193, 0.09, "Receipt", "top")
    frame(0, -0.249, 0.212, 0.833, 0.344, 0.01, 0.012, B)
    for s in [-1, 1]:
        cyl((s * 0.232, 0.25, 0.396), 0.016, 0.146, B, 18, X)
    group("Lid", (0, 0.25, 0.398))
    box((0, 0, 0.45), (0.842, 0.496, 0.105), R, 0.01, n=3)
    box((0, 0, 0.505), (0.798, 0.457, 0.029), R, 0.012, n=3)
    for s in (-1, 1):
        box((s * 0.369, 0, 0.518), (0.033, 0.475, 0.008), I)
        box((s * 0.371, -0.25, 0.449), (0.034, 0.009, 0.098), I)
        box((0, s * 0.247, 0.41), (0.818, 0.01, 0.013), B)
    panel((0, 0, 0.520), 0.355, 0.318, "Plum", "top")
    for upper in (False, True):
        if not upper:
            group()
        else:
            group("Lid")
        for s in (-1, 1):
            for t in (-1, 1):
                z = 0.465 if upper else 0.073
                box((s * 0.372, t * 0.25, z), (0.104, 0.014, 0.081), B)
                box((s * 0.422, t * 0.198, z), (0.014, 0.104, 0.081), B)
                for j in [0.342, 0.398]:
                    orb((j * s, t * 0.26, z), 0.006, I, 8, 5)
                box((s * 0.392, t * 0.218, 0.505 if upper else 0.033), (0.071, 0.072, 0.012), B)
    box((0, -0.257, 0.441), (0.139, 0.018, 0.081), B)
    cyl((0, -0.268, 0.397), 0.014, 0.138, B, 20, X)
    group()
    box((0, -0.264, 0.325), (0.182, 0.035, 0.141), B, 0.015, n=3)
    box((0, -0.284, 0.315), (0.163, 0.014, 0.081), K, 0.004)
    panel((0, -0.284, 0.375), 0.156, 0.029, "Lock")
    for s in (-1, 1):
        orb((s * 0.069, -0.285, 0.268), 0.006, G, 10, 6)
    for j in range(4):
        x = -0.057 + j * 0.038
        group("CodeDial" + str(j + 1), (x, -0.287, 0.315))
        for i in range(10):
            a = (i - 0.5) * tau / 10
            b = (i + 0.5) * tau / 10
            vs = [
                (x + t * 0.016, -0.287 - 0.032 * cos(k), 0.315 + 0.032 * sin(k))
                for t, k in [(-1, a), (1, a), (1, b), (-1, b)]
            ]
            mesh(
                vs,
                [(0, 1, 2, 3)],
                "Wheel",
                [[(0, 0.9 - i * 0.1), (1, 0.9 - i * 0.1), (1, 1 - i * 0.1), (0, 1 - i * 0.1)]],
            )
        for s in (-1, 1):
            cyl((x + s * 0.016, -0.287, 0.315), 0.031, 0.003, G, 18, X)


def crt_tv():
    for s in (-1, 1):
        for t in (-1, 1):
            box((s * 0.225, t * 0.134, 0.019), (0.071, 0.074, 0.038), K, 0.006)
        box((s * 0.313, 0, 0.259), (0.025, 0.349, 0.44), W, 0.011, n=3)
    box((0, 0.009, 0.259), (0.613, 0.344, 0.424), "black", 0.024, n=4)
    box((-0.044, 0.181, 0.263), (0.446, 0.091, 0.335), K, 0.036, n=4)
    for z in [0.049, 0.469]:
        box((0, 0, z), (0.638, 0.354, 0.026), W, 0.009)
    frame(0, -0.177, 0.258, 0.628, 0.427, 0.013, 0.018, N)
    frame(-0.064, -0.18, 0.26, 0.458, 0.394, 0.029, 0.024, K, 0.008)
    # Superelliptical cross sections with a continuously bowed phosphor screen.
    vv = []
    ff = []
    mm = []
    n = 64

    def sq(x):
        return math.copysign(abs(x) ** 0.42, x)

    for k, (r, y, m) in enumerate(
        [(1.07, -0.184, K), (1.05, -0.194, N), (1.03, -0.198, K), (1, -0.188, K)]
        + [(i / 10, -0.219 + 0.031 * (i / 10) ** 2, "crt") for i in range(9, 0, -1)]
    ):
        for j in range(n):
            a = j * tau / n
            vv.append((-0.064 + 0.205 * r * sq(cos(a)), y, 0.26 + 0.162 * r * sq(sin(a))))
            if k:
                t = k * n + j
                b = k * n + (j + 1) % n
                ff.append((t - n, b - n, b, t))
                mm.append(m)
    ff.append(tuple(range(len(vv) - n, len(vv))))
    mesh(vv, ff, mm + ["crt"], smooth=True)
    box((0.234, -0.185, 0.259), (0.123, 0.026, 0.399), K, 0.01)
    frame(0.234, -0.2, 0.259, 0.122, 0.398, 0.004, 0.005, N)
    for z, r in [(0.381, 0.046), (0.279, 0.033)]:
        cyl((0.234, -0.203, z), r, 0.013, N, 36, -Y)
        cyl((0.234, -0.215, z), r * 0.88, 0.024, K, 32, -Y)
        box((0.234, -0.231, z), (0.012, 0.011, r * 1.53), N, 0.003, (0, 0.51, 0))
        for i in range(12):
            a = i * tau / 12
            box(
                (0.234 + r * 1.13 * sin(a), -0.202, z + r * 1.13 * cos(a)),
                (0.002, 0.003, 0.007),
                P,
                0.0006,
                (0, a, 0),
                1,
            )
    for i in range(16):
        box((0.233, -0.2, 0.09 + i * 0.008), (0.089, 0.01, 0.0035), "wire", 0.001, n=1)
    for i in range(4):
        box((0.198 + i * 0.023, -0.203, 0.23), (0.019, 0.015, 0.011), R if not i else N, 0.002)
    panel((-0.061, -0.195, 0.077), 0.087, 0.018, "Tele")
    for i in range(26):
        box((-0.244 + i * 0.015, 0.228, 0.32), (0.006, 0.002, 0.115), "black", 0.0006, n=1)
    cyl((0, 0.078, 0.491), 0.069, 0.026, K, 32)
    for s in [-1, 1]:
        a = V((s * 0.024, 0.078, 0.502))
        orb(a, 0.018, N)
        for i in range(3):
            d = V((s * 0.076, 0.018, 0.099))
            rod(a, a + d, 0.0054 - 0.001 * i, N)
            a += d
            orb(a, 0.0058, K, 8, 5)
        orb(a, 0.008, K)


def leg(x, y, top=0.72):
    for z, w, h, m in [
        (0.026, 0.071, 0.052, D),
        (0.059, 0.074, 0.014, W),
        (top - 0.132, 0.074, 0.032, D),
        (top - 0.056, 0.082, 0.109, W),
    ]:
        box((x, y, z), (w, w, h), m, 0.004)
    box((x, y, top / 2), (0.062, 0.062, top - 0.043), W)
    for s in (-1, 1):
        box((x + s * 0.022, y - 0.031, top / 2), (0.004, 0.004, top - 0.32), D, 0.001, n=1)


def chair(x, y, rot=0):
    group("Chair", (x, y, 0))

    def p(u, v, z):
        return (x + cos(rot) * u - sin(rot) * v, y + sin(rot) * u + cos(rot) * v, z)

    def cube(u, v, z, d, m=W, r=0.004):
        box(p(u, v, z), d, m, r, (0, 0, rot))

    for s in (-1, 1):
        for t in (-1, 1):
            cube(0.183 * s, 0.177 * t, 0.214, (0.042, 0.042, 0.428))
        cube(0.183 * s, 0, 0.159, (0.023, 0.338, 0.026))
        cube(0, 0.177 * s, 0.196, (0.344, 0.029, 0.028))
        cube(0, 0.17 * s, 0.39, (0.407, 0.036, 0.07), D)
        tube([p(0.182 * s, 0.178 + 0.069 * (j / 10) ** 2, 0.432 + j * 0.045) for j in range(11)], 0.023, W, 10)
    cube(0, 0, 0.443, (0.445, 0.427, 0.044), W, 0.01)
    cube(0, 0, 0.466, (0.387, 0.365, 0.006), D)
    for s in [-1, 0, 1]:
        beam(p(0.075 * s, 0.184, 0.46), p(0.075 * s, 0.232, 0.815), 0.042, 0.021, W)
    cube(0, 0.218, 0.776, (0.378, 0.041, 0.042))
    tube(
        [p(j * 0.022, 0.245 - 0.031 * (j / 10) ** 2, 0.865 + 0.024 * (j / 10) ** 2) for j in range(-10, 11)],
        0.033,
        W,
        12,
    )


def eight_immortal_table():
    box((0, 0, 0.746), (1.15, 1.15, 0.068), W, 0.012, n=3)
    box((0, 0, 0.698), (1.108, 1.108, 0.027), D)
    for s in [-1, 1]:
        for t in [-1, 1]:
            x, y = 0.491 * s, 0.491 * t
            leg(x, y, 0.696)
            for dx, dy in [(-0.192 * s, 0), (0, -0.192 * t)]:
                beam((x, y, 0.44), (x + dx, y + dy, 0.658), 0.039, 0.04, D)
        for j in [0, 1]:
            d = V((0.491 * s, 0, 0)) if j else V((0, 0.491 * s, 0))
            box(d + Z * 0.585, (0.048, 0.946, 0.068) if j else (0.946, 0.048, 0.068), W)
            box(d + Z * 0.646, (0.054, 0.936, 0.062) if j else (0.936, 0.054, 0.062), W)
            box(d + Z * 0.548, (0.053, 0.939, 0.013) if j else (0.939, 0.053, 0.013), D)
            for t in [-1, 1]:
                box(
                    (0.512 * s, 0.337 * t, 0.78) if j else (0.337 * t, 0.512 * s, 0.78),
                    (0.007, 0.345, 0.001) if j else (0.345, 0.007, 0.001),
                    D,
                    0.0004,
                    n=1,
                )
    group("Drawer", (0, -0.39, 0.62))
    box((0, -0.526, 0.617), (0.48, 0.031, 0.105), W)
    frame(0, -0.543, 0.617, 0.451, 0.089, 0.009, 0.005, D)
    pull(0, -0.545, 0.631, 0.09)
    box((0, -0.346, 0.58), (0.457, 0.322, 0.014), W)
    panel((0, -0.362, 0.588), 0.199, 0.133, "Letter", "top")
    chair(-0.297, 0.719, -0.18)
    # Separate tabletop dressing, a vacuum flask and lidded enamel cup.
    group("TeaService", (0.177, 0.142, 0.78))
    c = V((0.216, 0.153, 0.78))
    lathe(
        c,
        [
            (0.067, 0),
            (0.075, 0.012),
            (0.076, 0.032),
            (0.073, 0.28),
            (0.069, 0.304),
            (0.043, 0.333),
            (0.04, 0.353),
        ],
        J,
        32,
    )
    for r, h in [(0.076, 0.03), (0.075, 0.267), (0.073, 0.29), (0.042, 0.34)]:
        ring(c + Z * h, r, 0.003, N, n=28, k=5)
    cyl(c + Z * 0.369, 0.052, 0.054, P, 28, b=0.004)
    tube(
        [
            c + V((x, 0, z))
            for x, z in [
                (0.068, 0.283),
                (0.115, 0.278),
                (0.129, 0.26),
                (0.129, 0.154),
                (0.118, 0.14),
                (0.072, 0.14),
            ]
        ],
        0.012,
        K,
    )
    c = V((0.023, -0.096, 0.78))
    lathe(c, [(0.042, 0), (0.046, 0.005), (0.047, 0.105), (0.05, 0.109), (0.049, 0.113)], P, 26)
    ring(c + Z * 0.11, 0.05, 0.003, "blue", n=26, k=5)
    cyl(c + Z * 0.119, 0.053, 0.011, P, 26)
    cyl(c + Z * 0.13, 0.012, 0.015, "blue", 16)
    tube(
        [c + V((-0.046 - 0.029 * sin(j * pi / 14), 0, 0.061 + 0.033 * cos(j * pi / 14))) for j in range(15)],
        0.0065,
        P,
        6,
    )


def wooden_desk_chair():
    box((0, 0, 0.752), (1.35, 0.65, 0.056), W, 0.012, n=3)
    box((0, 0, 0.716), (1.308, 0.622, 0.018), D)
    for s in (-1, 1):
        for t in (-1, 1):
            leg(0.594 * s, 0.258 * t, 0.724)
        box((0.594 * s, 0, 0.287), (0.044, 0.483, 0.057), D)
        box((0.594 * s, 0, 0.628), (0.054, 0.483, 0.149), W)
    box((0, 0.268, 0.49), (1.152, 0.024, 0.405), W)
    box((0.275, -0.265, 0.47), (0.054, 0.049, 0.488), W)
    for j in range(4):
        x, z, w = (0.427, 0.634 - (j - 1) * 0.139, 0.255) if j else (-0.156, 0.63, 0.793)
        group("Drawer" + str(j + 1), (x, -0.22, z))
        box((x, -0.26, z), (w, 0.063, 0.132), W)
        box((x, 0.002, z - 0.059), (w - 0.012, 0.46, 0.013), D)
        for side in (-1, 1):
            box((x + side * (w / 2 - 0.012), 0.002, z), (0.013, 0.46, 0.116), W)
        box((x, 0.227, z), (w - 0.012, 0.012, 0.122), W)
        frame(x, -0.296, z, w - 0.026, 0.108, 0.011, 0.012, D)
        pull(x, -0.298, z + 0.012)
    group("Ledger", (0, -0.097, 0.78))
    box((0, -0.097, 0.787), (0.421, 0.294, 0.014), "blue")
    for s in [-1, 1]:
        box((s * 0.102, -0.097, 0.804), (0.197, 0.277, 0.023), "paper")
        for i in range(4):
            box((s * 0.103, -0.097, 0.797 + i * 0.005), (0.195, 0.278, 0.001), "cream", 0)
        vs = []
        uv = []
        ff = []
        for j in range(19):
            f = j / 18
            z = 0.816 + 0.009 * sin(pi * f) - 0.006 * math.exp(-12 * f)
            vs.extend([(s * f * 0.2, v, z) for v in [-0.233, 0.04]])
            if j:
                a = (j - 1) * 2
                ff.append((a, a + 2, a + 3, a + 1)[::s])
                uv.append(
                    [
                        (0.5 + s * (f - 1 / 18) / 2, 0),
                        (0.5 + s * f / 2, 0),
                        (0.5 + s * f / 2, 1),
                        (0.5 + s * (f - 1 / 18) / 2, 1),
                    ][::s]
                )
        mesh(vs, ff, "Ledger", uv, True)
    rod((0.231, -0.19, 0.787), (0.28, -0.023, 0.787), 0.006, D)
    rod((0.28, -0.023, 0.787), (0.286, -0.002, 0.787), 0.006, B)
    box((0.324, 0.077, 0.804), (0.102, 0.084, 0.048), K, 0.009)
    cyl((0.324, 0.077, 0.835), 0.035, 0.023, B)
    cyl((0.324, 0.077, 0.848), 0.029, 0.009, "black")
    group("TaskLamp", (-0.455, 0.11, 0.78))
    c = V((-0.455, 0.108, 0.78))
    lathe(c, [(0.1, 0), (0.107, 0.008), (0.105, 0.025), (0.09, 0.038), (0.049, 0.045), (0.027, 0.078)], J)
    ring(c + Z * 0.012, 0.106, 0.004, B)
    a = c + Z * 0.067
    b = a + V((-0.083, 0.01, 0.236))
    d = b + V((0.238, -0.102, 0.121))
    for p, q in [(a, b), (b, d)]:
        for s in [-1, 1]:
            rod(p + Y * 0.012 * s, q + Y * 0.012 * s, 0.008, B)
        cyl(p, 0.021, 0.056, J, 24, Y)
        cyl(p, 0.011, 0.06, B, 20, Y)
    axis = V((0.416, -0.22, -0.866)).normalized()
    lathe(
        d,
        [
            (0.028, 0),
            (0.034, 0.013),
            (0.034, 0.061),
            (0.069, 0.091),
            (0.118, 0.181),
            (0.119, 0.189),
            (0.114, 0.19),
            (0.11, 0.182),
            (0.063, 0.095),
            (0.028, 0.066),
        ],
        [J, J, J, J, J, B, P, P, P],
        44,
        axis,
    )
    orb(d + axis * 0.167, 0.039, "bulb")
    tube(
        [
            c + V((0, 0.083, 0.023)),
            c + V((-0.1, 0.115, 0.005)),
            c + V((-0.136, 0.182, 0.005)),
            c + V((-0.144, 0.227, -0.014)),
            c + V((-0.144, 0.233, -0.402)),
        ],
        0.004,
        K,
    )
    chair(0.021, -0.612, pi + 0.29)


def standing_fan():
    lathe(
        (0, 0, 0),
        [
            (0.185, 0),
            (0.196, 0.015),
            (0.188, 0.038),
            (0.147, 0.056),
            (0.067, 0.065),
            (0.045, 0.104),
            (0.043, 0.19),
            (0.035, 0.208),
            (0.031, 0.657),
            (0.037, 0.672),
            (0.035, 0.701),
        ],
        J,
        44,
    )
    for z, r in [(0.021, 0.192), (0.191, 0.043), (0.65, 0.032), (0.689, 0.035)]:
        ring((0, 0, z), r, 0.0035, N)
    cyl((0, 0, 0.844), 0.019, 0.309, N)
    box((0, -0.022, 0.471), (0.078, 0.069, 0.22), J, 0.014)
    for j in range(4):
        box((0, -0.059, 0.42 + 0.031 * j), (0.049, 0.018, 0.019), P if j else R, 0.003)
    c = V((0, -0.11, 1.056))
    group("Oscillator", (0, 0, 0.984))
    lathe((0, 0, 1.056), [(0.069, -0.127), (0.094, -0.09), (0.092, 0.058), (0.077, 0.087)], J, 40, -Y)
    cyl((0, 0.049, 1.153), 0.013, 0.036, P)
    for z in [0.91, 0.982]:
        cyl((0, 0, z), 0.028, 0.024, J)
    for y, r, m in [
        (0, 0.241, J),
        (-0.018, 0.241, N),
        (0.018, 0.241, N),
        (-0.059, 0.184, N),
        (-0.078, 0.102, N),
        (0.056, 0.138, N),
    ]:
        ring(c + Y * y, r, 0.003 if r < 0.23 else 0.004, m, -Y, 48, 6)
    for i in range(36):
        a = i * tau / 36
        u = X * cos(a) + Z * sin(a)
        tube(
            [
                c + u * r + Y * y
                for r, y in [
                    (0.038, -0.081),
                    (0.105, -0.078),
                    (0.182, -0.059),
                    (0.236, -0.024),
                    (0.241, -0.011),
                    (0.241, 0.015),
                    (0.227, 0.031),
                    (0.139, 0.054),
                    (0.066, 0.068),
                ]
            ],
            0.00165,
            N,
            5,
        )
    cyl(c - Y * 0.084, 0.051, 0.019, J, 40, -Y)
    ring(c - Y * 0.095, 0.049, 0.0025, B, -Y)
    medallion(c - Y * 0.094, 0.045, "Fan")
    group("Rotor", c, "Oscillator")
    cyl(c, 0.046, 0.09, N, 24, -Y)
    for i in range(3):
        a = tau * i / 3
        pts = []
        for j in range(36):
            b = tau * j / 36
            r = 0.121 + 0.091 * cos(b)
            t = a + 0.56 * sin(b) + 0.25 * cos(b)
            pts.append(c + V((r * cos(t), 0.023 * sin(b), r * sin(t))))
        mid = c + V((0.125 * cos(a), 0, 0.125 * sin(a)))
        vs = pts + [mid] + [p + Y * 0.004 for p in pts] + [mid + Y * 0.004]
        ff = []
        for j in range(36):
            k = (j + 1) % 36
            ff.extend([(36, j, k), (73, 37 + k, 37 + j), (k, j, 37 + j, 37 + k)])
        mesh(vs, ff, "blade", smooth=True)


def flashlight():
    lathe(
        (0, 0, 0),
        [
            (0.019, 0),
            (0.022, 0.004),
            (0.022, 0.017),
            (0.02, 0.022),
            (0.02, 0.151),
            (0.023, 0.16),
            (0.026, 0.179),
            (0.039, 0.203),
            (0.043, 0.209),
            (0.043, 0.226),
            (0.041, 0.23),
            (0.037, 0.23),
            (0.036, 0.223),
            (0.034, 0.212),
            (0.011, 0.19),
            (0.008, 0.186),
        ],
        N,
        48,
    )
    for z, r, m in [
        (0.01, 0.022, K),
        (0.021, 0.021, N),
        (0.029, 0.02, N),
        (0.144, 0.02, N),
        (0.151, 0.021, K),
        (0.163, 0.023, N),
        (0.211, 0.043, K),
        (0.216, 0.043, N),
        (0.225, 0.043, N),
    ]:
        ring((0, 0, z), r, 0.0016, m, n=36, k=6)
    for i in range(28):
        for s in [-1, 1]:
            tube(
                [
                    (0.02 * cos(a), 0.02 * sin(a), 0.031 + j * 0.007)
                    for j in range(17)
                    for a in [(i + j * 0.43 * s) * tau / 28]
                ],
                0.0005,
                "wire",
                4,
            )
    box((0, -0.021, 0.121), (0.023, 0.006, 0.052), K, 0.003)
    group("Slider", (0, -0.024, 0.12))
    box((0, -0.025, 0.126), (0.017, 0.007, 0.028), R, 0.003)
    for j in range(5):
        box((0, -0.029, 0.117 + j * 0.004), (0.015, 0.001, 0.001), B, 0.0004, n=1)
    group()
    orb((0, 0, 0.202), (0.008, 0.008, 0.012), P)
    cyl((0, 0, 0.224), 0.037, 0.003, "lens", 48)
    ring((0, 0, 0.224), 0.036, 0.001, K)
    ring((0, 0.024, 0.014), 0.012, 0.0018, N, X, 22)


def spirit_bell_rope():
    c = V((-0.047, 0, 0))
    lathe(
        c,
        [
            (0.053, 0.007),
            (0.056, 0.002),
            (0.06, 0),
            (0.061, 0.008),
            (0.054, 0.014),
            (0.046, 0.03),
            (0.04, 0.056),
            (0.038, 0.075),
            (0.032, 0.09),
            (0.024, 0.096),
            (0.012, 0.101),
            (0.009, 0.108),
            (0.012, 0.117),
            (0.009, 0.128),
            (0.01, 0.157),
            (0.015, 0.162),
            (0.014, 0.171),
            (0.006, 0.175),
        ],
        B,
        48,
        cap="end",
    )
    # Hollow lining and wrapped clapper.
    lathe(
        c,
        [(0.006, 0.087), (0.025, 0.084), (0.032, 0.069), (0.034, 0.052), (0.042, 0.027), (0.053, 0.007)],
        B,
        40,
        cap=False,
    )
    for z, r in [(0.009, 0.059), (0.018, 0.052), (0.058, 0.04), (0.077, 0.037), (0.105, 0.011), (0.159, 0.012)]:
        ring(c + Z * z, r, 0.0018, G)
    for j in range(14):
        a = j * tau / 14
        orb(c + V((0.042 * cos(a), 0.042 * sin(a), 0.045)), (0.004, 0.004, 0.007), G, 8, 5)
    ring(c + Z * 0.181, 0.013, 0.003, B, -Y, 24)
    rod(c + Z * 0.083, c + Z * 0.017, 0.003, K)
    orb(c + Z * 0.016, 0.012, I)
    for j in range(4):
        ring(c + Z * (0.012 + j * 0.003), 0.011, 0.002, F, n=16, k=6)
    tube(
        [
            c + V((0, -0.01, 0.017)),
            c + V((0.013, -0.052, 0.007)),
            c + V((0.021, -0.08, 0.004)),
            c + V((0.061, -0.097, 0.004)),
        ],
        0.004,
        F,
    )
    tube(
        [c + V((0.011 * cos(t), 0.011 * sin(t), 0.116 + 0.00091 * t)) for t in [j * 0.6 for j in range(76)]],
        0.003,
        F,
        6,
    )
    group("KnottedLine")
    path = [
        c + V((0.0, -0.004, 0.183)),
        V((0.012, -0.011, 0.173)),
        V((0.04, -0.01, 0.125)),
        V((0.044, -0.022, 0.051)),
    ]
    path += [
        V((0.082 + 0.052 * cos(a), -0.019 + 0.066 * sin(a), 0.009 + 0.0009 * (a + pi)))
        for a in [-pi + j * 0.14 for j in range(135)]
    ]
    tube(path, 0.0058, "Hemp", 9)
    for i in (15, 37, 61):
        q = path[i]
        tube(
            [q + 0.008 * V((sin(a), cos(2 * a), 0.68 * sin(3 * a))) for a in [j * tau / 35 for j in range(35)]],
            0.004,
            F,
            5,
            True,
        )
    tube([path[-1], (0.015, -0.069, 0.017), (0.027, -0.102, 0.007), (0.088, -0.113, 0.005)], 0.005, F)
    for i in range(7):
        tube(
            [(0.087, -0.113, 0.004), (0.103, -0.11 - 0.002 * i, 0.003), (0.122, -0.108 - 0.003 * i, 0.003)],
            0.0013,
            F,
            5,
        )


if __name__ == "__main__":
    build(
        [
            shrine_altar,
            incense_burner,
            offering_plates,
            rice_jar,
            wall_clock,
            vanity_mirror,
            opera_trunk,
            crt_tv,
            flashlight,
            wooden_desk_chair,
            eight_immortal_table,
            standing_fan,
            spirit_bell_rope,
        ]
    )
