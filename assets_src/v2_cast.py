"""Rigid joint characters. Shoulder, elbow, neck, waist and wrist origins are in bind pose."""

import build_props as bp
from build_props import *
from math import exp, acos
from v2_props import rosette

swatch.update(
    {
        "Lin": ("bd8765", 0.65),
        "Liang": ("b37854", 0.61),
        "Actress": ("cdcfc4", 0.34),
        "Child": ("ebdcb9", 0.83),
        "brow": ("4a3027", 0.78),
        "lid": ("743e33", 0.7),
        "pupil": ("140f14", 0.2),
        "lip": ("8d423a", 0.52),
        "paint": ("a80415", 0.32),
        "blackhair": ("1b181b", 0.34),
        "salt": ("e0dbca", 0.54),
        "eye": ("c9ae9b", 0.31),
        "glint": ("ffefcf", 0.17, 0, 1, 0.42),
        "piping": ("c3ae77", 0.59),
        "jadeedge": ("76938a", 0.76),
        "trousers": ("232830", 0.84),
        "navy": ("16243a", 0.72),
        "boots": ("211c1b", 0.4),
        "crimson": ("601020", 0.21),
        "teal": ("144443", 0.8),
    }
)
SILK = "WeddingSilk"
INK = "blackhair"
HAIR = "SilkHair"
SILVER = "SilverHair"
PAPER = "Fibre"
BROC = "Brocade"
BLUE = "Serge"
DOLL = "DollPrint"
GOLD = "piping"


def surface(n, h, evaluate, m, sm=True, closed=True):
    v = []
    uv = []
    f = []
    p = []
    for i in range(h):
        for j in range(n + 1):
            xyz, tex = evaluate(j / n, i)
            p.append(tex)
            if j < n or not closed:
                v.append(xyz)
            if i * j:
                k = i * (n + 1) + j
                uv.append([p[l] for l in (k - n - 2, k - n - 1, k, k - 1)])
                step = n if closed else n + 1
                l = i * step + j - 1
                r = i * step + j % step
                f.append((l - step, r - step, r, l))
    mesh(v, f, m, uv, sm)


def loft(rows, m, n=28, fold=0, waves=9, repeat=1, cap=True, smooth=True):
    """Bottom to top, (z, x radius, y radius, y, x, fold gain)."""

    def section(u, i):
        row = rows[i]
        z, w, d, y, x, g = (list(row) + [0, 0, 1][len(row) - 3 :])[:6]
        a = tau * (u - 0.5)
        t = (z - rows[0][0]) / max(0.001, rows[-1][0] - rows[0][0])
        f = (
            fold
            * g
            * (
                sin(a * waves + 0.62 * sin(t * 5 + a * 3))
                + 0.28 * sin(a * waves * 2.0 + 0.54 * t)
                + 0.24 * sin(a * 5 + t * 11)
            )
        )
        return (x + (w + f) * sin(a), y - (d + f) * cos(a), z), (u * repeat, t * repeat * 0.74)

    surface(n, len(rows), section, m, smooth)
    if cap:
        for i, s in [(0, -1), (-1, 1)]:
            mesh([section(j / n, i)[0] for j in range(n)], [tuple(range(n)[::s])], m, scale=0.32)


def profile(points, t):
    for a, b in zip(points, points[1:]):
        if t <= b[0]:
            f = max(0, (t - a[0]) / (b[0] - a[0]))
            return tuple(x + (y - x) * f for x, y in zip(a[1:], b[1:]))
    return points[-1][1:]


def head(key, chin, scale=1):
    old, guard, ghost, child = [key == k for k in ("Lin", "Liang", "Actress", "Child")]
    base = V(chin)
    k = scale * 0.001

    def p(x, y, z):
        return base + k * V((x, y, z))

    def ball(x, y, z, r, m, n=12, h=7):
        orb(p(x, y, z), tuple(q * k for q in r), m, n, h)

    def line(pts, r, m, n=6):
        tube([p(*q) for q in pts], [a * k for a in r] if isinstance(r, list) else r * k, m, n)

    group("Head", p(0, 18, 18), "Torso")
    rows = [
        (0, 12, 55, 30),
        (6, 30, 79, 26),
        (15, 44, 89, 22),
        (29, 55, 85, 16),
        (46, 65, 88, 10),
        (72, 72, 87, 5),
        (91, 77, 92, 4),
        (112, 78, 89, 4),
        (126, 78, 95, 4),
        (146, 80, 94, 6),
        (171, 79, 87, 10),
        (198, 70, 69, 14),
        (218, 49, 44, 17),
        (230, 12, 13, 17),
        (231, 1, 1, 17),
    ]
    if child:
        rows = (
            [(0, 1, 1, 0)]
            + [
                (115 - 114 * cos(i * pi / 20), 110 * sin(i * pi / 20), 102 * sin(i * pi / 20), 0)
                for i in range(1, 20)
            ]
            + [(230, 1, 1, 0)]
        )

    def dims(z):
        w, d, y = profile(rows, z)
        return w * (1.086 if guard else 0.94 if ghost else 1), d, y

    def relief(x, z):
        u = abs(x)

        def bump(a, b, c, d):
            return exp(-(((u - a) / c) ** 2 + ((z - b) / d) ** 2))

        if child:
            return 4 * bump(0, 102, 8, 12)
        return (
            10 * bump(0, 102, 10, 28)
            + 16 * bump(0, 86, 10, 9)
            + 8 * bump(12, 81, 6.5, 6)
            - 7 * bump(32, 111, 18, 10)
            + 4 * bump(30, 126, 24, 9)
            + 5 * bump(48, 91, 18, 14)
            + 5 * bump(0, 53, 26, 14)
            - 2 * bump(0, 69, 3, 9)
        )

    def front(x, z):
        w, d, y = dims(z)
        return y - d * max(0.00001, 1 - (x / w) ** 2) ** (0.5 if child else 0.39) - relief(x, z)

    def paint(pts, r, m, depth=1):
        line([(x, front(x, z) - depth, z) for x, z in pts], r, m)

    def sculpt(u, i):
        z = i * (230 if child else 231) / (32 if child else 64)
        w, d, y = dims(z)
        a = tau * (u - 0.5)
        x = w * sin(a)
        return p(x, front(x, z) if cos(a) >= 0 else y - d * cos(a), z), (0.5 + x / 256, z / 256)

    surface(52 if child else 80, 33 if child else 65, sculpt, key + "Face")
    if child:
        for s in [-1, 1]:
            paint(
                [(s * x, z) for x, z in [(18, 144), (27, 150), (37, 152), (49, 148)]], [1, 2.5, 2, 0.35], INK
            )
            ball(33 * s, front(33, 121), 121, (11, 2, 11), "pupil")
        paint([(x, 61 + x * x * 0.024) for x in range(-23, 24, 2)], 1.55, "paint")
        ball(0, front(0, 100), 100, (4, 3, 4), "Child")
    else:
        for s in (-1, 1):
            ball(s * 76, 1, 93, (14, 16, 28), key)
            line(
                [(s * (80 + 7 * sin(i * pi / 8)), -12, 93 + 21 * cos(i * pi / 8)) for i in range(9)],
                2.6,
                "lid" if not ghost else key,
            )
            if old or ghost:
                ball(s * 80, -9, 65, (5, 5, 7), J if old else B)

            # Convex almond-shaped cornea with a single rim and raised brow.
            def eye(u, i):
                t = s * (u * 2 - 1)
                v = i / 5
                x = s * (32 + 16 * t)
                band = (1 - t * t) ** 0.71
                z = 110 + (4 if ghost else -1 if old else 1) * t + band * (v - 0.43) * (8 if old else 11)
                y = front(x, z) - 1 - 4 * band * sin(v * pi)
                return p(x, y, z), (u, v)

            surface(14, 6, eye, "pupil" if ghost else "eye", True, False)
            for i in [0, 5]:
                tube(
                    [eye(j / 14, i)[0] - Y * 0.0006 for j in range(15)],
                    k * (1.65 if i else 0.82),
                    INK if ghost else "brow" if i else "lid",
                    6,
                )
            yy = front(32, 110)
            ball(32 * s, yy - 6.1, 110, (5.1, 3.1, 4.1 if old else 5.3), "paint" if ghost else "pupil")
            ball(32 * s, yy - 8.4, 110, (2.9, 1.6, 3.3), "pupil")
            ball(32 * s - 1.3, yy - 9.9, 111.4, (1, 0.6, 1), "glint")
            if ghost:
                paint(
                    [
                        (s * x, z)
                        for x, z in [(14, 110), (22, 115), (32, 118), (46, 117), (57, 121), (64, 130)]
                    ],
                    [2, 4, 4, 3, 2, 0.3],
                    INK,
                    2,
                )
            else:
                paint([(s * (18 + 3 * j), 117 + 3 * sin(j * pi / 10)) for j in range(11)], 0.53, "lid")
            paint(
                [
                    (s * x, z + (5 if ghost else 0))
                    for x, z in [
                        (12, 124),
                        (21, 126),
                        (34, 129),
                        (44, 130),
                        (51, 128),
                        (61, 124 if not ghost else 136),
                    ]
                ],
                [0.6, 2.3, 3.1, 2.9, 1.6, 0.2] if not guard else [2, 4, 4.5, 4, 3, 0.7],
                "brow" if old else INK,
            )
            paint([(s * 6, 79), (s * 10, 78), (s * 14, 79)], [0.6, 1.7, 0.8], INK if ghost else "lid")
        w = 17 if ghost else 25
        lips = "paint" if ghost else "lip"
        for j in [-1, 1]:
            pts = []
            rad = []
            for i in range(-10, 11):
                t = i / 10
                pts.append(
                    (
                        t * w,
                        51
                        - abs(t) ** 2 * (4 if old else 2)
                        + j * (1 - t * t) * (3.2 + 1.5 * sin(abs(t) * 6)),
                    )
                )
                rad.append(0.3 + (3.9 if ghost else 2.8) * (1 - t * t))
            paint(pts, rad, lips, 1.7)
        paint(
            [(i * w / 10, 51 - (i / 10) ** 2 * (4 if old else 2)) for i in range(-10, 11)],
            0.84,
            "brow" if not ghost else INK,
            3.8,
        )
        if guard:
            for s in (-1, 1):
                for i in range(13):
                    u = 4 + i * 1.8
                    paint([(s * u, 65 - i * 0.41), (s * (u + 3), 59 - i * 0.51)], [1, 0.38], "brow")
    # Scalp with an irregular hairline, parting and a dressed or loose back.
    hair = SILVER if old else INK if child else HAIR

    def scalp(a, t):
        line = 174 if child else 166 if ghost else 174
        edge = line - 76 * (1 - cos(a)) ** 0.8 - 9 * exp(-((a / 0.25) ** 2)) + 3 * sin(a * 9)
        phi = acos(max(-0.99, min(0.99, (edge - 115) / 121))) * (1 - t) + 0.002
        rr = (114 if child else 98 if guard else 93) * sin(phi)
        return (
            rr * sin(a),
            6 - (116 if child else 116) * sin(phi) * cos(a),
            115 + (121 if child else 127) * cos(phi),
        )

    surface(56, 17, lambda u, i: (p(*scalp(tau * (u - 0.5), i / 16)), (u, i / 16)), hair)
    if old or ghost:
        for j in range(-21, 22):
            a = j * 0.105
            line(
                [scalp(a + 0.13 * sin(a) * i / 10, i / 11) for i in range(11)],
                [0.35] + [1.2] * 9 + [0.35],
                "salt" if old else INK,
                5,
            )
    if old:
        ball(0, 102, 166, (71, 57, 64), SILVER, 22, 13)
        for i in range(6):
            ring(
                p(0, 102, 135 + i * 13), (0.067 + 0.01 * sin(i * 0.72)), 0.0023, "salt", n=24, k=5, ratio=0.76
            )
        line([(-113, 89, 169), (117, 89, 195)], 4, K)
        ball(117, 89, 195, (13, 11, 11), J)
        ball(105, 89, 194, (4, 12, 12), G)
    if child:
        for s in [-1, 1]:
            ball(s * 88, 2, 208, (39, 38, 39), INK, 12, 8)
            ring(p(s * 74, 0, 184), 0.041, 0.005, F, V((s * 0.63, 0, 0.78)), 18, 5)
            rosette(p(s * 84, -33, 187), 0.023, F, G)
            line([(s * 91, -18, 180), (s * 119, -16, 151), (s * 116, -20, 106)], 3, F)
    if ghost:
        # A tiered sheet at the back and individual tapered clumps at the temples.
        for side in [-1, 1]:
            for j in range(15):
                a = 0.89 + j * 0.15
                x = side * 84 * sin(a)
                y = 6 - 103 * cos(a)
                end = -128 - random.random() * 316
                pts = [
                    (x * 0.74, y * 0.75, 189),
                    (x, y, 146),
                    (x * 1.06, y - 2, 83),
                    (x * 1.1, y - 13 if j < 5 else y + 11, 13),
                    (x * 1.34, y - 28 if j < 5 else y + 29, -92),
                    (x * 1.54 + 10 * cos(j), y - 36 if j < 5 else y + 59, end * 0.86),
                    (x * 1.69 + 12 * sin(j), y - 39 if j < 5 else y + 70, end),
                ]
                line(pts, [6, 14, 14, 13, 11, 6, 0.8], HAIR, 8)
            for j in range(5):
                x = side * (31 + j * 6)
                line(
                    [
                        (x, front(x, 163), 163),
                        (x + side * 9, front(x + side * 9, 139) - 5, 139),
                        (x + side * 16, -91, 75),
                        (x + side * 30, -104, 8),
                        (x + side * 56, -132, -64 - j * 16),
                    ],
                    [1.4, 2.5, 1.7, 1.3, 0.2],
                    INK,
                    5,
                )
    if guard:
        group("Cap", p(0, 0, 161), "Head")
        loft(
            [
                (chin[2] + z * k, w * k, d * k, chin[1] + y * k)
                for z, w, d, y in [
                    (157, 88, 99, 4),
                    (184, 91, 107, 1),
                    (226, 123, 135, -10),
                    (241, 118, 131, -11),
                    (255, 71, 80, -8),
                    (257, 3, 4, -8),
                ]
            ],
            BLUE,
            36,
        )
        for z, w, d in [(160, 0.09, 0.102), (179, 0.093, 0.111), (226, 0.124, 0.135)]:
            ring(
                p(0, -9 if z == 226 else 1, z),
                w * scale,
                0.0025,
                B if z == 179 else K,
                n=36,
                k=5,
                ratio=d / w,
            )
        ball(0, -87, 155, (97, 72, 8), "brim", 32, 8)
        cyl(p(0, -132, 206), 0.024, 0.006, B, 18, -Y)
        cyl(p(0, -136, 206), 0.019, 0.005, F, 16, -Y)
        mesh(
            [
                p(
                    17 * sin(j * pi / 5) * (1 if j % 2 == 0 else 0.44),
                    -140,
                    206 + 17 * cos(j * pi / 5) * (1 if j % 2 == 0 else 0.44),
                )
                for j in range(10)
            ],
            [tuple(reversed(range(10)))],
            G,
        )


def segment(a, b, profile, m, wrinkle=0.004, n=28, trim=None):
    a, b = V(a), V(b)
    d = (b - a).normalized()
    rot = Z.rotation_difference(d)

    def section(u, i):
        t, r = profile[i]
        phi = tau * u
        rad = r + wrinkle * (sin(7 * phi + 3 * t) + 0.37 * cos(11 * phi + 6 * t)) * (
            0.42 + 0.55 * sin(pi * t)
        )
        return a.lerp(b, t) + rot @ V((rad * cos(phi), rad * sin(phi), 0)), (u, t * 0.82)

    surface(n, len(profile), section, m)
    for i, s in [(0, -1), (-1, 1)]:
        mesh([section(j / n, i)[0] for j in range(n)], [tuple(range(n)[::s])], m, scale=0.42)
    if trim:
        t, r = profile[-1]
        for dt in [0.016, 0.039]:
            ring(b - d * dt, r + 0.002, 0.0036, trim, d, 22, 5)


def legs(key, h, spacing, w):
    child = key == "Child"
    m = PAPER if child else BLUE if key == "Liang" else "trousers"
    for s, side in [(-1, "R"), (1, "L")]:
        x = s * spacing
        group("Leg_" + side, (x, 0, h))
        loft(
            [
                (h * z, w * r, w * d, w * y, x * o)
                for z, r, d, y, o in [
                    (0.09, 0.8, 0.82, 0.04, 1.12),
                    (0.135, 0.94, 0.94, 0.02, 1.12),
                    (0.18, 0.91, 0.92, 0, 1.12),
                    (0.215, 1, 1, -0.06, 1.1),
                    (0.246, 0.92, 1, -0.05, 1.09),
                    (0.39, 0.93, 1.01, -0.07, 1.06),
                    (0.49, 0.86, 1.06, -0.14, 1.03),
                    (0.53, 0.95, 1.02, -0.07, 1.04),
                    (0.556, 0.91, 1, -0.08, 1.04),
                    (0.65, 1, 1.16, -0.04, 1),
                    (0.9, 1.09, 1.36, 0, 0.97),
                    (1, 0.89, 1.06, 0, 0.91),
                ]
            ],
            m,
            12 if child else 32,
            0.002 if child else 0.006,
            7,
            1,
            True,
            not child,
        )
        if child:
            for z in [0.126, 0.203]:
                cyl((x * 1.12, 0, h * z), w * 1.07, 0.015, F, 12)
        c = V((x * 1.12, -0.28 * w, 0))
        shoe = "boots" if key == "Liang" else "red" if child else "black"
        loft(
            [
                (0, 0.74 * w, 1.4 * w, c.y, c.x),
                (0.016, 0.78 * w, 1.44 * w, c.y, c.x),
                (0.023, 0.76 * w, 1.41 * w, c.y, c.x),
            ],
            K if key == "Liang" else P,
            22,
        )
        loft(
            [
                (0.02, 0.76 * w, 1.41 * w, c.y, c.x),
                (0.044, 0.75 * w, 1.38 * w, c.y, c.x),
                (0.055, 0.7 * w, 1.31 * w, c.y, c.x),
                (0.07, 0.67 * w, 1.1 * w, c.y + 0.25 * w, c.x),
                (0.097, 0.6 * w, 0.79 * w, 0.07 * w, c.x),
                (0.129, 0.54 * w, 0.56 * w, 0.11 * w, c.x),
            ],
            shoe,
            22,
        )
        if key == "Liang":
            for i in range(3):
                rod(
                    (c.x - 0.026, -0.125 + i * 0.011, 0.067 + i * 0.006),
                    (c.x + 0.026, -0.125 + i * 0.011, 0.067 + i * 0.006),
                    0.002,
                    K,
                    6,
                )
        else:
            ring(c + Z * 0.022, 0.076 * w * 10, 0.0027, B if child else "ash", n=20, k=5, ratio=1.84)


def hand(c, skin, s, grip=False):
    c = V(c)
    ghost = skin == "Actress"
    scale = 0.72 if skin == "Child" else 1

    def q(x, y, z):
        return c + V((x * s, y, z)) * scale

    if grip:
        orb(q(0.013, 0.011, 0), (0.035, 0.047, 0.047), skin, 16, 9)
        for i in range(4):
            z = 0.028 - i * 0.019
            tube(
                [
                    q(0.035, 0, z),
                    q(0.026, -0.033, z),
                    q(0.008, -0.044, z),
                    q(-0.018, -0.038, z),
                    q(-0.026, -0.016, z),
                ],
                [0.012, 0.011, 0.011, 0.01, 0.008],
                skin,
                8,
            )
        tube(
            [
                q(-0.016, 0.018, 0.013),
                q(-0.035, -0.014, 0.032),
                q(-0.029, -0.034, 0.03),
                q(-0.009, -0.05, 0.016),
            ],
            [0.017, 0.015, 0.012, 0.009],
            skin,
            9,
        )
    else:
        orb(q(0, 0, 0), (0.039 * scale, 0.023 * scale, 0.052 * scale), skin, 16, 8)
        for i in range(4):
            x = (i - 1.5) * 0.017
            d = [0.104, 0.116, 0.108, 0.095][i] * (1.47 if ghost else 1)
            end = q(x * (2 if ghost else 1.24), -0.02 if ghost else 0.014, -d)
            tube(
                [
                    q(x, 0, -0.026),
                    q(x * 1.24, -0.01, -0.061),
                    q(x * 1.56, -0.029 if ghost else 0.002, -d * 0.8),
                    end,
                ],
                [0.010 * scale, 0.009 * scale, 0.007 * scale, 0.004 * scale],
                skin,
                7,
            )
            if ghost:
                tube([end, end + V((x * 0.21, 0.012, -0.019))], [0.004, 0.0006], "brim", 6)
        tube(
            [
                q(-0.024, 0, 0.013),
                q(-0.045, -0.011, -0.009),
                q(-0.061, -0.023, -0.046),
                q(-0.065, -0.019, -0.065),
            ],
            [0.015 * scale, 0.013 * scale, 0.01 * scale, 0.007 * scale],
            skin,
            8,
        )


def arm(side, a, e, c, skin, m, width, trim, grip=False):
    s = 1 if side == "L" else -1
    a, e, c = V(a), V(e), V(c)
    group("Arm_" + side, a, "Torso")
    child = skin == "Child"
    segment(
        a,
        e,
        [
            (-0.18, width * 0.47),
            (-0.095, width * 0.85),
            (0.04, width),
            (0.39, width * 0.92),
            (0.76, width * 0.87),
            (0.87, width * 0.94),
            (0.93, width * 0.89),
            (1.07, width * 0.83),
        ],
        m,
        0.004,
        12 if child else 28,
    )
    group("Forearm_" + side, e, "Arm_" + side)
    ghost = skin == "Actress"
    cuff = c + (V((0, 0.027, 0.039)) if not grip else (e - c).normalized() * 0.042)
    segment(
        e,
        cuff,
        [
            (-0.12, width * 0.61),
            (0.02, width * 0.88),
            (0.14, width * 0.94),
            (0.22, width * 0.95),
            (0.29, width * 0.87),
            (0.66, width * (1.15 if ghost else 0.81)),
            (0.9, width * (1.23 if ghost else 0.8)),
            (1, width * (1.22 if ghost else 0.82)),
        ],
        m,
        0.004,
        12 if child else 28,
        trim,
    )
    group("Hand_" + side, c, "Forearm_" + side)
    tube(
        [cuff + (e - cuff).normalized() * 0.035, cuff, c],
        [width * 0.51, width * 0.48, width * 0.46],
        skin,
        12,
    )
    hand(c, skin, s, grip)
    return cuff


def fasteners(rows, heights, offsets, m, edge):
    def pt(x, z):
        w, d, y = profile(rows, z)
        return (x, y - d * sqrt(max(0, 1 - (x / w) ** 2)) - 0.006, z)

    tube([pt(x, z) for x, z in zip(offsets, heights)], 0.006, edge, 7)
    for x, z in zip(offsets[1:-1], heights[1:-1]):
        for s in [-1, 1]:
            tube(
                [
                    pt(x + s * u, z + dz)
                    for u, dz in [
                        (0, 0.002),
                        (0.026, 0.006),
                        (0.035, 0.001),
                        (0.029, -0.005),
                        (0.009, -0.003),
                    ]
                ],
                0.0038,
                m,
                6,
            )
        orb(V(pt(x, z)) - Y * 0.005, 0.0085, m, 9, 5)


def basket(c):
    group("Basket", c, "Hand_L")
    b = V(c) - Z * 0.297
    lathe(
        b,
        [
            (0.086, 0),
            (0.105, 0.02),
            (0.138, 0.127),
            (0.141, 0.139),
            (0.133, 0.143),
            (0.128, 0.131),
            (0.093, 0.02),
            (0.086, 0.013),
        ],
        "Wicker",
        32,
        ellipse=0.79,
    )
    for z, r in [(0.014, 0.102), (0.126, 0.139), (0.142, 0.138)]:
        ring(b + Z * z, r, 0.005, W, n=28, k=5, ratio=0.79)
    for j in range(18):
        a = j * tau / 18
        u = V((cos(a), 0.79 * sin(a), 0))
        rod(b + 0.106 * u + Z * 0.018, b + 0.139 * u + Z * 0.132, 0.003, "cream", 6)
    tube(
        [b + V((0.134 * cos(i * pi / 24), 0, 0.121 + 0.176 * sin(i * pi / 24))) for i in range(25)],
        0.008,
        "Wicker",
        8,
    )
    for i in [-1, 0, 1]:
        orb(b + V((i * 0.057, -0.026, 0.113)), (0.036, 0.036, 0.035), P)
        cyl(b + V((i * 0.057, -0.026, 0.15)), 0.008, 0.024, "cream", 7)
    box(b + V((0.03, 0.03, 0.117)), (0.088, 0.025, 0.161), "paper", 0.003, (0.15, 0.32, 0.22))
    ring(b + V((-0.063, -0.048, 0.155)), 0.023, 0.004, B, -Y, 14, 5)
    rod(b + V((-0.046, -0.048, 0.142)), b + V((0.04, -0.079, 0.123)), 0.006, B)


def fan(c):
    group("Fan", c, "Hand_R")
    c = V(c)
    up = V((-0.42, 0, 0.91))
    u = V((0.91, 0, 0.42))
    mid = c + up * 0.26

    def q(a, r):
        return (
            mid
            + (0.144 * u * sin(a) + 0.156 * up * cos(a)) * (r * (1 + 0.025 * sin(a * 15)))
            + Y * (0.009 * r * r)
        )

    rod(c - up * 0.094, mid, 0.01, "Wicker", 10)
    for j in range(40):
        a = j * tau / 40
        mesh([mid, q(a + tau / 40, 1), q(a, 1)], [(0, 1, 2)], "Wicker", scale=0.35)
        if j % 2 == 0:
            tube(
                [mid - up * 0.127 - Y * 0.006, mid.lerp(q(a, 1), 0.53) - Y * 0.009, q(a, 1)],
                0.0021,
                "cream",
                5,
            )
    tube([q(i * tau / 80, 1) for i in range(80)], 0.0042, W, 6, True)
    for j in range(6):
        ring(c - up * (0.057 + j * 0.006), 0.0103, 0.0028, F, up, 10, 5)


def npc_lin_apo():
    legs("Lin", 0.794, 0.096, 0.086)
    group("Torso", (0, 0, 0.767))
    rows = [
        (0.643, 0.214, 0.155, -0.01),
        (0.675, 0.218, 0.159, -0.011),
        (0.702, 0.216, 0.16, -0.012),
        (0.772, 0.201, 0.149, -0.012),
        (0.857, 0.19, 0.143, -0.017),
        (0.961, 0.184, 0.153, -0.02),
        (1.064, 0.188, 0.165, -0.032),
        (1.118, 0.199, 0.164, -0.041),
        (1.188, 0.204, 0.132, -0.04),
        (1.226, 0.191, 0.117, -0.043),
        (1.259, 0.129, 0.091, -0.056),
        (1.273, 0.079, 0.073, -0.071),
    ]
    loft(rows, BROC, 48, 0.004, 13, 2)
    ring((0, -0.011, 0.665), 0.217, 0.005, "jadeedge", n=46, ratio=0.74)
    cyl((0, -0.081, 1.297), 0.064, 0.141, "Lin", 22)
    loft([(1.235, 0.093, 0.092, -0.065), (1.285, 0.084, 0.089, -0.075), (1.307, 0.083, 0.086, -0.077)], BROC)
    ring((0, -0.077, 1.306), 0.083, 0.004, "jadeedge", n=28)
    fasteners(
        rows,
        [1.27, 1.221, 1.166, 1.115, 1.052, 0.969, 0.87, 0.772, 0.666],
        [0, 0.006, 0.055, 0.107, 0.13, 0.139, 0.142, 0.15, 0.16],
        "piping",
        "jadeedge",
    )
    for s in [-1, 1]:
        tube(
            [(s * 0.083, -0.155, 0.86), (s * 0.121, -0.138, 0.866), (s * 0.167, -0.096, 0.88)],
            0.007,
            "jadeedge",
        )
    head("Lin", (0, -0.114, 1.298), 1.066)
    l = (0.323, -0.173, 0.788)
    r = (-0.178, -0.287, 0.989)
    arm("L", (0.19, -0.047, 1.178), (0.278, -0.003, 0.963), l, "Lin", BROC, 0.086, "jadeedge", True)
    basket(l)
    arm("R", (-0.19, -0.041, 1.178), (-0.259, -0.069, 0.944), r, "Lin", BROC, 0.087, "jadeedge", True)
    fan(r)


def npc_laoliang():
    legs("Liang", 0.97, 0.109, 0.096)
    group("Torso", (0, 0, 0.93))
    rows = [
        (0.846, 0.203, 0.157, 0),
        (0.92, 0.196, 0.152, 0),
        (0.98, 0.186, 0.145, 0),
        (1.013, 0.204, 0.164, 0),
        (1.041, 0.201, 0.171, 0),
        (1.109, 0.205, 0.173, 0),
        (1.234, 0.214, 0.159, -0.006),
        (1.292, 0.213, 0.154, -0.009),
        (1.36, 0.216, 0.132, -0.004),
        (1.402, 0.168, 0.106, -0.01),
        (1.421, 0.082, 0.087, -0.024),
    ]
    loft(rows, BLUE, 42, 0.003, 9, 2)
    tube([(0, y - d - 0.003, z) for z, w, d, y in rows], 0.008, "navy")
    for z, w, d, y in rows[3:9]:
        cyl((0, y - d - 0.011, z), 0.009, 0.006, B, 10, -Y)
    loft(
        [(1.387, 0.082, 0.071, -0.021), (1.43, 0.064, 0.063, -0.022), (1.502, 0.066, 0.067, -0.021)], "Liang"
    )
    loft([(1.391, 0.105, 0.104, -0.024), (1.437, 0.082, 0.083, -0.024)], "navy")
    for s in [-1, 1]:
        x = 0.108 * s
        box((x, -0.149, 1.229), (0.108, 0.023, 0.131), BLUE, 0.009, (0, 0, 0.35 * s))
        box((x, -0.164, 1.273), (0.112, 0.019, 0.041), "navy", 0.005, (0, 0, 0.35 * s))
        cyl((x, -0.176, 1.264), 0.008, 0.007, B, 10, -Y)
        box((0.171 * s, -0.016, 1.385), (0.145, 0.075, 0.023), "navy", 0.007, (0, 0.19 * s, 0))
        for j in range(2):
            box(
                (s * (0.192 + j * 0.016), -0.016, 1.393 - 0.003 * j),
                (0.009, 0.075, 0.006),
                G,
                0.002,
                (0, 0.19 * s, 0),
            )
        cyl((s * 0.133, -0.017, 1.407), 0.012, 0.007, B, 12)
        mesh(
            [
                (s * 0.074, -0.092, 1.438),
                (s * 0.121, -0.117, 1.383),
                (s * 0.063, -0.17, 1.308),
                (0, -0.153, 1.38),
            ],
            [(0, 3, 2, 1)[::s]],
            "navy",
        )
    panel((0.107, -0.183, 1.322), 0.085, 0.034, "Shift")
    loft(
        [
            (0.94, 0.204, 0.164, 0),
            (0.953, 0.209, 0.167, 0),
            (0.998, 0.209, 0.167, 0),
            (1.004, 0.202, 0.165, 0),
        ],
        "boots",
    )
    box((0, -0.171, 0.969), (0.107, 0.018, 0.065), B, 0.006)
    frame(0, -0.18, 0.969, 0.09, 0.047, 0.006, 0.006, G)
    group("Radio", (0.179, -0.111, 0.976), "Torso")
    box((0.184, -0.134, 0.944), (0.084, 0.063, 0.171), "brim", 0.008)
    for j in range(6):
        box((0.184, -0.167, 0.937 + j * 0.009), (0.066, 0.006, 0.004), "wire", 0.001)
    cyl((0.211, -0.13, 1.092), 0.006, 0.153, K, 8)
    cyl((0.166, -0.132, 1.041), 0.011, 0.03, N, 10)
    orb((0.2, -0.166, 1.006), 0.005, "coal")
    tube(
        [
            (0.206, -0.12, 0.92),
            (0.231, -0.143, 0.84),
            (0.193, -0.175, 0.812),
            (0.137, -0.137, 0.863),
            (0.126, -0.144, 0.957),
        ],
        0.004,
        K,
        6,
    )
    group("Keys", (-0.166, -0.12, 0.975), "Torso")
    ring((-0.166, -0.134, 0.94), 0.035, 0.005, B, -Y, 20, 6)
    for i in range(-2, 3):
        p = V((-0.166 + i * 0.013, -0.157 + 0.01 * sin(i), 0.901 + 0.004 * i * i))
        ring(p, 0.014, 0.004, G, -Y, 12, 5)
        q = p + V((i * 0.014, 0, -0.085 + 0.01 * sin(i)))
        rod(p - Z * 0.012, q, 0.005, B, 8)
        for j in range(2):
            box(q + V((0.006, 0, 0.013 * j)), (0.019, 0.008, 0.007), B, 0.001)
    head("Liang", (0, -0.058, 1.442), 1.146)
    arm("L", (0.205, 0, 1.32), (0.278, -0.002, 1.057), (0.303, -0.092, 0.794), "Liang", BLUE, 0.093, "navy")
    c = V((-0.257, -0.284, 1.031))
    arm("R", (-0.205, 0, 1.32), (-0.28, -0.013, 1.05), c, "Liang", BLUE, 0.093, "navy", True)
    group("Torch", c, "Hand_R")
    d = V((0.17, -0.968, -0.183)).normalized()
    lathe(
        c,
        [
            (0.025, -0.126),
            (0.028, -0.114),
            (0.024, 0.052),
            (0.027, 0.081),
            (0.052, 0.113),
            (0.052, 0.143),
            (0.044, 0.146),
            (0.015, 0.116),
        ],
        "Tin",
        28,
        d,
    )
    for t in [-0.103, -0.087, 0.072, 0.138]:
        ring(c + d * t, 0.052 if t > 0.1 else 0.026, 0.003, K, d, 20, 5)
    orb(c + 0.126 * d, 0.012, "bulb")
    cyl(c + 0.145 * d, 0.043, 0.004, "lens", 24, d)
    group("flashlight_tip", c + d * 0.149, "Torch")
    ring(c + d * 0.149, 0.044, 0.002, N, d, 20, 5)


CAST = [npc_lin_apo, npc_laoliang]


def ribbon(rows, path, width, colour, piping=GOLD):
    def pt(x, z):
        w, d, y = profile(rows, z)
        return (x, y - d * sqrt(max(0.003, 1 - (x / w) ** 2)) - 0.012, z)

    for off, rad, m in [(0, width, colour), (-0.79 * width, 0.003, piping), (0.79 * width, 0.003, piping)]:
        if not off:
            v = [pt(x + s * rad, z) for x, z in path for s in (-1, 1)]
            mesh(v, [(j, j + 1, j + 3, j + 2) for j in range(0, len(v) - 2, 2)], m)
        else:
            tube([pt(x + off, z) for x, z in path], rad, m, 6)


def monster_water_ghost():
    group("Torso", (0, 0, 1.033))
    rows = [
        (0.918, 0.166, 0.132, 0),
        (1.012, 0.148, 0.108, 0),
        (1.099, 0.136, 0.105, -0.015),
        (1.155, 0.145, 0.122, -0.026),
        (1.232, 0.151, 0.136, -0.049),
        (1.295, 0.174, 0.151, -0.066),
        (1.348, 0.176, 0.144, -0.063),
        (1.403, 0.188, 0.126, -0.053),
        (1.445, 0.167, 0.11, -0.063),
        (1.484, 0.078, 0.071, -0.067),
    ]
    loft(rows, SILK, 52, 0.005, 11, 2)
    loft(
        [(1.424, 0.056, 0.058, -0.06), (1.512, 0.047, 0.049, -0.102), (1.601, 0.055, 0.051, -0.11)], "Actress"
    )
    loft([(1.439, 0.086, 0.088, -0.074), (1.506, 0.068, 0.073, -0.087)], "crimson")
    for s in [-1, 1]:
        ribbon(
            rows,
            [
                (s * x, z)
                for x, z in [
                    (-0.021, 1.225),
                    (0.014, 1.266),
                    (0.056, 1.337),
                    (0.085, 1.409),
                    (0.072, 1.45),
                    (0.052, 1.477),
                ]
            ],
            0.023,
            "crimson",
        )
    for i in range(3):
        tube(
            [
                (
                    0.151 * cos(j * pi / 16),
                    -0.107 - 0.109 * sin(j * pi / 16),
                    1.396 - (0.064 + i * 0.034) * sin(j * pi / 16),
                )
                for j in range(17)
            ],
            0.003,
            GOLD if i != 1 else J,
        )
    rosette((0, -0.224, 1.275), 0.032, B, R)
    group("Skirt", (0, -0.005, 1.069), "Torso")
    # Jagged woven hem follows the wet folds. The inner petticoat closes the silhouette.
    loft(
        [
            (0.027, 0.259, 0.224, 0.045),
            (0.127, 0.273, 0.218, 0.032),
            (0.475, 0.19, 0.172, 0),
            (0.974, 0.14, 0.11, 0),
        ],
        "crimson",
        48,
        0.013,
        12,
    )

    def pleat(u, i):
        t = i / 23
        a = tau * (u - 0.5)
        wave = sin(21 * a + 1.07 * sin(4 * t + 2 * a) + 0.36 * sin(a * 7 + 5 * t))
        f = 0.016 * (1.49 - t) * wave + 0.012 * sin(8 * a + t * 6)
        z = 0.041 + t * 1.022 + 0.034 * (1 - t) ** 6 * sin(a * 7) + 0.007 * wave
        r = 0.154 + 0.134 * (1 - t) ** 1.25 + 0.048 * exp(-t * 11) + f
        return (r * sin(a), 0.073 * (1 - t) ** 3 - 0.846 * r * cos(a), z), (u * 3, t * 1.7)

    surface(112, 24, pleat, SILK)
    for i in [0, 1, 3]:
        tube(
            [pleat(j / 112, i)[0] for j in range(112)],
            0.005 if i != 1 else 0.011,
            GOLD if i != 1 else "crimson",
            5,
            True,
        )
    for j in [-1, 1]:
        ribbon_rows = [
            (0.21, 0.298, 0.24, 0.008),
            (0.514, 0.25, 0.213, 0.006),
            (0.811, 0.195, 0.175, -0.005),
            (1.058, 0.151, 0.119, -0.008),
        ]
        ribbon(
            ribbon_rows,
            [
                (j * x, z)
                for x, z in [
                    (0.135, 0.225),
                    (0.115, 0.35),
                    (0.086, 0.53),
                    (0.074, 0.7),
                    (0.061, 0.86),
                    (0.049, 1.042),
                ]
            ],
            0.036,
            "crimson",
        )
    loft(
        [(0.988, 0.182, 0.148, -0.003), (1.015, 0.18, 0.149, -0.005), (1.083, 0.162, 0.134, -0.012)],
        "crimson",
    )
    for z, r in [(0.997, 0.182), (1.071, 0.165)]:
        ring((0, -0.009, z), r, 0.006, B, n=36, ratio=0.818)
    rosette((0, -0.163, 1.038), 0.058, B, J)
    for s, side in [(-1, "R"), (1, "L")]:
        c = V((s * 0.414, -0.442 if s < 0 else -0.316, 1.132 if s < 0 else 0.898))
        cuff = arm(
            side, (s * 0.168, -0.071, 1.388), (s * 0.314, -0.132, 1.112), c, "Actress", SILK, 0.088, GOLD
        )
        group("Sleeve_" + side, cuff, "Forearm_" + side)

        def sleeve(u, i):
            a = tau * u
            t = i / 16
            z = 0.086 + (cuff.z - 0.087) * t + (0.054 * sin(3 * a) + 0.017 * cos(11 * a)) * (1 - t) ** 3
            w = 0.088 + 0.04 * (1 - t) + 0.014 * cos(a * 9 + t * 4)
            return (
                s * (0.419 + 0.062 * sin(pi * t)) + w * cos(a),
                cuff.y + 0.052 + 0.285 * (1 - t) ** 1.35 + 0.084 * sin(a) + 0.015 * sin(8 * a + 4 * t),
                z,
            ), (u, t * 1.7)

        surface(44, 17, sleeve, SILK)
        for i in [0, 1, 14]:
            tube([sleeve(j / 44, i)[0] for j in range(44)], 0.005, GOLD if i else "crimson", 5, True)
    head("Actress", (0, -0.153, 1.519), 1.073)


def monster_paper_child():
    legs("Child", 0.406, 0.079, 0.066)
    group("Torso", (0, 0, 0.391))
    rows = [
        (0.319, 0.182, 0.119, 0),
        (0.346, 0.187, 0.12, 0),
        (0.474, 0.145, 0.106, 0),
        (0.552, 0.152, 0.117, 0),
        (0.626, 0.163, 0.111, 0),
        (0.666, 0.136, 0.096, 0),
        (0.707, 0.079, 0.072, -0.006),
    ]
    loft(rows, DOLL, 18, 0.001, 6, 1, True, False)
    for z, w in [(0.326, 0.185), (0.348, 0.184), (0.437, 0.164)]:
        ring((0, 0, z), w, 0.007, PAPER if z < 0.34 else "teal", n=18, ratio=0.666)
    cyl((0, -0.012, 0.71), 0.068, 0.094, PAPER, 16)
    cyl((0, -0.006, 0.693), 0.093, 0.039, "teal", 16)
    fasteners(rows, [0.702, 0.657, 0.593, 0.536, 0.461, 0.334], [0, 0, 0.002, 0, 0, 0], P, "teal")
    for s in [-1, 1]:
        ribbon(
            rows,
            [(s * 0.132, 0.553), (s * 0.093, 0.57), (s * 0.058, 0.601), (s * 0.034, 0.671)],
            0.02,
            PAPER,
            "teal",
        )
    rosette((0, -0.132, 0.446), 0.051, P, G)
    for s, side in [(-1, "R"), (1, "L")]:
        c = V((s * 0.243, -0.227, 0.491 if s < 0 else 0.546))
        arm(side, (s * 0.138, 0, 0.624), (s * 0.227, -0.044, 0.531), c, "Child", DOLL, 0.069, PAPER, s < 0)
    group("Lantern", (-0.243, -0.227, 0.49), "Hand_R")
    o = V((-0.243, -0.23, 0.221))
    tube(
        [o + V((0.053 * cos(j * pi / 12), 0, 0.1 + 0.17 * sin(j * pi / 12))) for j in range(13)], 0.0045, G, 6
    )
    for z in [-0.103, 0.103]:
        cyl(o + z * Z, 0.063, 0.024, B, 12)
    lathe(o, [(0.059, -0.1), (0.097, -0.069), (0.114, 0), (0.097, 0.069), (0.059, 0.1)], DOLL, 12, cap=True)
    for j in range(12):
        a = j * tau / 12
        tube(
            [
                o + V((r * cos(a), r * sin(a), z))
                for r, z in [(0.06, -0.1), (0.098, -0.069), (0.115, 0), (0.098, 0.069), (0.06, 0.1)]
            ],
            0.0028,
            GOLD,
            5,
        )
    orb(o - Z * 0.126, 0.017, B, 10, 5)
    lathe(o - Z * 0.206, [(0.022, 0), (0.01, 0.067)], F, 12)
    head("Child", (0, -0.027, 0.718), 1.448)


CAST.extend([monster_water_ghost, monster_paper_child])
