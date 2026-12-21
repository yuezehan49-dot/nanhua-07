"""Detail passes in the original local frames. Never rename or reparent chapter-one controls."""

import build_props as bp
import build_architecture as env
from build_props import *


def remap(changes):
    for d in bp.groups.values():
        old = list(d["mats"])
        d["mats"] = {}
        for i, index in enumerate(d["idx"]):
            mat = changes.get(old[index], old[index])
            d["idx"][i] = d["mats"].setdefault(mat, len(d["mats"]))


def shrine_altar():
    bp.shrine_altar()
    group()
    panel((0, 0, 0.82025), 1.088, 0.537, "AshWood", "top")
    for s in [-1, 1]:

        def tile(t, v):
            return V(
                (
                    t * (0.327 + 0.215 * v),
                    0.064 + s * 0.262 * v,
                    1.574 - 0.175 * v**0.66 + 0.036 * t**6 + 0.084 * t**8 * v**4,
                )
            )

        for j in range(-12, 12):
            # Shingled lip, curved barrel joint and round end tile.
            a = j / 12
            for k in (0.27, 0.54, 0.78):
                tube(
                    [tile(a + i / 48, k) + Z * (0.001 + 0.003 * cos(pi * i / 2)) for i in range(5)],
                    0.003,
                    B,
                    4,
                )
            pt = tile(a, 1) + Y * s * 0.012
            cyl(pt, 0.014, 0.014, R, 10, Y)
            orb(pt + Y * s * 0.008, 0.006, G, 7, 4)
        scroll(s * 0.313, -0.126, 1.322, 0.045, s, G, 0.0035)
        for j in range(3):
            x = s * (0.217 + j * 0.063)
            tube(
                [(x + 0.028 * cos(i * pi / 8), -0.134, 1.27 + 0.036 * sin(i * pi / 8)) for i in range(9)],
                0.005,
                W,
            )
            orb((x, -0.133, 1.275), 0.009, B, 8, 4)
        for i in range(28):
            x = s * random.uniform(0.065, 0.245)
            orb((x, random.uniform(-0.184, -0.082), 0.821), (0.003, 0.002, 0.0015), "ash", 5, 3)
    remap({W: "PatinaWood", R: "Flake"})


def security_door():
    env.security_door()
    group("Leaf")
    for j in range(-3, 4):
        for z in (1.15, 1.568):
            cyl((j * 0.082, -0.06, z), 0.007, 0.007, I, 8, -Y)
            orb((j * 0.082, -0.064, z), (0.004, 0.002, 0.004), N)
    for s in (-1, 1):
        for i in range(7):
            a = i * pi / 3.5
            orb((0.075 * cos(a), -0.074, 1.36 + 0.075 * sin(a)), 0.005, B, 8, 4)
        for z in [0.86, 1.07]:
            x = 0.35 + s * 0.029
            cyl((x, -0.067, z), 0.005, 0.004, N, 9, -Y)
            box((x, -0.0695, z), (0.006, 0.001, 0.0013), K, 0, (0, s * 0.42, 0))
        for z in (0.21, 1.05, 1.79):
            box((s * 0.382, -0.049, z), (0.049, 0.009, 0.071), I, 0.003)
            for dz in (-0.023, 0.023):
                orb((s * 0.381, -0.054, z + dz), 0.006, B, 7, 4)
    ring((0, -0.103, 1.36), 0.011, 0.0016, G, -Y, 20)
    orb((0, -0.108, 1.36), (0.009, 0.003, 0.009), "lens")
    ring((0.35, -0.093, 0.896), 0.014, 0.002, I, -Y)
    cyl((0.35, -0.095, 0.901), 0.005, 0.004, K, 12, -Y)
    box((0.35, -0.096, 0.892), (0.004, 0.003, 0.014), K, 0.001, (0, 0.11, 0))
    remap({R: "Flake", W: "PatinaWood"})


def stone_well():
    env.stone_well()
    group()
    for i, (r, z) in enumerate([(0.602, 0.094), (0.598, 0.254), (0.614, 0.413), (0.651, 0.503)]):
        for j in range(12):
            a = (j - 0.5 * ((i + 1) % 2)) * pi / 6 + pi / 12
            p = V((r * cos(a), r * sin(a), z))
            for k in range(random.randint(3, 7)):
                off = random.uniform(-0.037, 0.037)
                q = p + V((-sin(a), cos(a), 0)) * off - V((cos(a), sin(a), 0)) * abs(off) * 0.25
                orb(
                    q + Z * random.uniform(0.001, 0.024),
                    (0.009, 0.009, random.uniform(0.009, 0.026)),
                    "Moss",
                    7,
                    4,
                )
    group("Grate")
    for i in range(12):
        a = i * pi / 6
        p = V((0.414 * cos(a), 0.414 * sin(a), 0.652))
        box(p, (0.047, 0.039, 0.01), I, 0.002, (0, 0, a))
        cyl(p + Z * 0.007, 0.011, 0.007, "Tin", 6)
    for s in (-1, 1):
        box((s * 0.23, 0.36, 0.664), (0.086, 0.109, 0.012), I, 0.004)
        for j in (-1, 1):
            cyl((s * 0.23 + j * 0.024, 0.332, 0.673), 0.009, 0.009, N, 6)
    remap({S: "WetRock", W: "PatinaWood"})


def opera_trunk():
    bp.opera_trunk()
    for lid, z in [("Lid", 0.465), ("Body", 0.073)]:
        group(lid)
        for s in (-1, 1):
            for t in (-1, 1):
                for dz in (-0.026, 0.026):
                    for x in (0.334, 0.406):
                        orb((s * x, t * 0.258, z + dz), 0.0055, G, 8, 4)
                        orb((s * 0.430, t * (x - 0.171), z + dz), 0.0055, I, 8, 4)
                box((s * 0.373, t * 0.258, z), (0.049, 0.003, 0.048), D, 0.003, (0, pi / 4, 0))
                cyl((s * 0.373, t * 0.262, z), 0.014, 0.006, B, 12, Y)
    group()
    for j in range(4):
        x = -0.057 + j * 0.038
        mesh([(x - 0.006, -0.296, 0.356), (x, -0.302, 0.347), (x + 0.006, -0.296, 0.356)], [(0, 1, 2)], G)
        group("CodeDial" + str(j + 1))
        for i in range(10):
            a = (i + 0.5) * tau / 10
            rod(
                (x - 0.015, -0.287 - 0.0318 * cos(a), 0.315 + 0.0318 * sin(a)),
                (x + 0.015, -0.287 - 0.0318 * cos(a), 0.315 + 0.0318 * sin(a)),
                0.0008,
                B,
                6,
            )
        group()
    remap({R: "Flake", "Wheel": "Engraved", W: "PatinaWood"})


def vanity_mirror():
    bp.vanity_mirror()
    group("Swivel")
    for i in range(32):
        a = i * pi / 16
        pts = []
        for j in range(9):
            t = a + (j - 4) * 0.022
            r = 0.208 + 0.005 * sin(j * pi / 4)
            pts.append((r * cos(t), -0.028, 0.939 + 3.2 * r * sin(t)))
        tube(pts, 0.0028, D, 5)
        orb(pts[4], 0.0048, G)
    for s in (-1, 1):
        for i in range(5):
            a = i * 0.48 + 0.56
            tube(
                [(0.03 * s, -0.039, 1.594), (0.03 * s + 0.028 * cos(a), -0.041, 1.594 + 0.042 * sin(a))],
                [0.007, 0.001],
                B,
                6,
            )
    remap({W: "PatinaWood", "Mirror": "SilverCrack"})


def flashlight():
    bp.flashlight()
    remap({N: "Tin", "wire": N, R: "Flake"})
    group()
    lathe(
        (0, 0, 0),
        [(0.0359, 0.222), (0.0339, 0.213), (0.029, 0.205), (0.021, 0.198), (0.012, 0.194), (0.009, 0.194)],
        N,
        48,
        cap=False,
    )
    for i in range(24):
        a = i * pi / 12

        def q(r, h):
            return (r * cos(a), r * sin(a), h)

        tube([q(0.013, 0.195), q(0.021, 0.1985), q(0.029, 0.2055), q(0.034, 0.214)], 0.0005, N, 4)
        for z in (0.026, 0.148):
            box(q(0.0203, z), (0.0015, 0.002, 0.004), N, 0.0003, (0, 0, a))
    lathe(
        (0, 0, 0), [(0.035, 0.226), (0.028, 0.227), (0.014, 0.228), (0.001, 0.2284)], "glass", 48, cap=False
    )
    for z in (0.042, 0.098, 0.137):
        ring((0, 0, z), 0.0204, 0.0008, "Tin", n=32, k=5)
    for z in (0.101, 0.143):
        cyl((0, -0.024, z), 0.0025, 0.002, B, 8, -Y)
    tube(
        [
            (0, 0.034, 0.015),
            (0.004, 0.045, 0.038),
            (0, 0.044, 0.064),
            (-0.004, 0.04, 0.082),
            (-0.009, 0.032, 0.076),
            (-0.007, 0.03, 0.019),
        ],
        0.0016,
        K,
        6,
    )


UPGRADES = [shrine_altar, security_door, stone_well, opera_trunk, vanity_mirror, flashlight]
