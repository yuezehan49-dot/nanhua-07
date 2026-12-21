"""All artwork is drawn in UV space. Reuses the first chapter's wrapped noise / +Y bake."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tex_gen as t
from tex_gen import (
    np,
    Image,
    ImageDraw,
    ImageFont,
    ImageFilter,
    sin,
    cos,
    pi,
    tau,
    grid,
    noise,
    fb,
    sat,
    mix,
    mono,
    rgb,
    bake,
    canvas,
    frame,
    label,
    ink,
    ivory,
    gold,
    red,
    random,
)


def surfaces():
    grid(1024)
    x, y = t.x, t.y
    a, b, g, d = fb(6, 6), fb(42, 4), fb(5, 5, 13), noise(1024)
    p = fb(38, 4, 0.09)
    rain = sat((p + 0.34 * a + 0.12 * b - 0.42) * 0.95)
    moss = sat((a + 0.73 * b + 0.17 * d - 0.98) * 2.2)
    wet = sat(0.46 * a + 0.39 * p + 0.44)
    stone = mix(
        rgb([102, 120, 117], 11 * a + 10 * b + 6 * d - 30 * wet), rgb([65, 82, 45], b * 11 + d * 9), moss
    )
    bake(
        "WetRock",
        stone,
        0.79 - 0.61 * wet + 0.16 * moss + 0.045 * b,
        0,
        0.23 * b + 0.09 * d + 0.2 * a + 0.32 * moss,
    )
    bake("Moss", rgb([66, 81, 44], 10 * a + 11 * b + 11 * d), 0.77 + 0.09 * a, 0, 0.25 * b + 0.18 * d)
    line = (0.5 + 0.5 * np.sin(tau * (73 * y + 0.34 * g + 0.21 * a))) ** 6
    grain = 6 * a + 8 * g + 4 * b + 2 * d - 18 * line
    peel = sat((a * 0.75 + 0.43 * g + 0.65 * b + 0.14 * d - 1.48) * 5)
    rim = sat((a * 0.75 + 0.43 * g + 0.65 * b + 0.14 * d - 1.29) * 5) - peel
    varnish = rgb([111, 59, 34], grain - 13 * rain)
    for name, col in [("PatinaWood", varnish), ("Flake", rgb([142, 35, 22], grain * 0.7 - 16 * rain))]:
        c = mix(col, rgb([166, 110, 65], grain), peel) - mono(36 * rim)
        bake(
            name,
            c,
            0.39 + 0.09 * a + 0.04 * g + 0.31 * peel + 0.14 * rain,
            0,
            0.07 * g - 0.08 * line + 0.03 * d - 0.46 * peel - 0.18 * rim,
        )
    ash = sat((0.58 - ((x - 0.5) ** 2 * 5 + (y - 0.59) ** 2 * 3) ** 0.5) + 0.09 * b + 0.11 * d + 0.08 * a)
    ash += 0.64 * sat((d + b - 2.5) * 2) * sat(1 - abs(x - 0.5) * 2.3)
    bake(
        "AshWood",
        mix(varnish, rgb([171, 156, 132], d * 18), ash),
        0.39 + 0.08 * a + 0.62 * ash,
        0,
        0.08 * g + 0.13 * ash - 0.08 * line,
    )
    scratch = sat((g - 0.4 * b - 2) * 4)
    for name, color, q in [("SwitchSteel", [105, 131, 115], 0.95), ("Tin", [161, 164, 157], 1.82)]:
        rust = sat((a + 0.62 * b + 0.13 * d - q) * 3)
        metal = mix(
            rgb(color, 6 * a + 6 * b + 4 * d + 22 * scratch - 16 * rain),
            rgb([124, 63, 31], 16 * b + 12 * d),
            rust,
        )
        bake(
            name,
            metal,
            (0.5 if q < 1 else 0.28) + 0.045 * a + 0.36 * rust + 0.07 * rain,
            0.85 - 0.74 * rust,
            0.025 * d + 0.02 * g - 0.23 * scratch - 0.47 * rust + 0.13 * b * rust,
        )
    # a real perforation pattern in the grille's tangent relief
    hole = sat((0.39 - np.hypot(((x * 42 + 0.5 * np.floor(y * 50)) % 1) - 0.5, (y * 50 % 1) - 0.5)) * 21)
    bake(
        "Speaker",
        mix(rgb([160, 133, 90], 8 * b + 4 * d), [22, 18, 14], hole),
        0.42 + 0.45 * hole,
        0.77 - 0.6 * hole,
        -2.4 * hole + 0.04 * d,
    )
    c = np.array(Image.open(t.cache / "TEX_Mirror_BaseColor.png"), dtype="f")
    orm = np.array(Image.open(t.cache / "TEX_Mirror_ORM.png"), dtype="f") / 255
    cut = sat((0.74 - orm[:, :, 2]) * 5)
    sparkle = np.roll(cut, 2, axis=1) * (1 - cut)
    bake(
        "SilverCrack",
        c + mono(sparkle * 60),
        orm[:, :, 1] - 0.13 * sparkle + 0.02 * b[:, :512],
        orm[:, :, 2],
        -1.3 * cut + 0.4 * sparkle + 0.008 * b[:, :512],
    )
    for key, col, rough in [
        ("Fibre", [233, 216, 175], 0.92),
        ("Wicker", [193, 141, 73], 0.71),
        ("SilkHair", [25, 20, 22], 0.2),
        ("SilverHair", [154, 151, 144], 0.49),
        ("Linen", [230, 221, 196], 0.82),
    ]:
        vertical = key.endswith("Hair")
        strands = p * 6 + noise(350, 9) * 8 if vertical else 4 * a + 4 * g + 4 * b + 4 * d
        relief = 0.06 * strands if vertical else 0.052 * d + 0.051 * g
        if key == "Wicker":
            pick = np.sign(np.sin(x * tau * 18) * np.sin(y * tau * 13))
            relief = 0.7 * pick * (abs(np.sin(x * tau * 18)) - abs(np.sin(y * tau * 13)))
            strands += relief * 50
        if key == "Linen":
            stain = sat(1 - 9 * (1 - y) + 0.1 * a + 0.1 * b)
            strands -= 58 * stain + 9 * rain
        bake(key, rgb(col, strands), rough + 0.036 * a, 0, relief)
    for key, base, bright, r, n in [
        ("Brocade", [26, 66, 68], [83, 111, 104], 0.87, 2048),
        ("Serge", [30, 50, 80], None, 0.79, 2048),
        ("WeddingSilk", [92, 7, 18], [178, 83, 39], 0.305, 2048),
        ("DollPrint", [189, 28, 18], [246, 187, 96], 0.85, 1024),
    ]:
        grid(n)
        x, y = t.x, t.y
        a, d, p = fb(6), noise(n), fb(38, 5, 0.13)
        threads = np.sin(tau * x * (n // 5)) * np.cos(tau * y * (n // 5))
        pattern = np.zeros_like(x)
        if bright:
            # Staggered roundels of double plum blossoms and interlocked cash.
            u = (x * 6 + np.floor(y * 6) * 0.5) % 1 - 0.5
            v = y * 6 % 1 - 0.5
            rho = np.hypot(u, v)
            phi = np.arctan2(v, u)
            for k in [0.32 + 0.091 * np.cos(5 * phi), 0.18 - 0.058 * np.cos(5 * phi), 0.091, 0.467]:
                pattern += sat((0.012 - abs(k - rho)) * 150)
            pattern += sat((0.014 - abs(0.55 - rho)) * 100) * 0.58
            pattern += sat((0.06 - abs(np.sin(5 * phi))) * 19) * (rho < 0.21)
        wet = key == "WeddingSilk"
        shade = 5 * a + 2.5 * d + 2.3 * threads + 3 * p
        stain = sat(p * 0.53 + a * 0.3)
        col = mix(base, bright or base, pattern * 0.76) + mono(shade - (22 if wet else 6) * stain)
        # Subtle quilting / weave, smoother along drips.
        bake(
            key,
            col,
            r + 0.023 * a - 0.105 * stain * wet - 0.06 * pattern,
            0,
            0.108 * pattern + 0.046 * threads + 0.02 * d + 0.028 * p,
        )
    grid(1024)


def print_art(name, rough=0.7, metal=0, wear=1):
    w, h = t.im.size
    paper = t.rng.standard_normal((h, w), dtype="f")
    pat = np.asarray(Image.fromarray(t.rng.standard_normal((28, 28), dtype="f")).resize((w, h), 3))
    c = np.float32(t.im)
    level = c.mean(2) / 255
    bake(
        name,
        c + mono((5 * paper + 6 * pat) * wear),
        rough + 0.04 * pat + 0.13 * (level - 0.6),
        metal,
        0.035 * paper * wear + 0.27 * level,
    )


def decals():
    canvas(2048, 384, (255, 204, 111))
    frame(11, ink, 5)
    frame(21, ink, 2)
    d = t.pen
    for i in range(101):
        x = 124 + i * 18
        d.line(
            (x, 166, x, 166 + (73 if i % 5 == 0 else 39 if i % 2 == 0 else 26)), ink, 5 if i % 5 == 0 else 3
        )
        if i % 10 == 0:
            label((x, 99), str(88 + i // 5), 68, ink, True)
    d.line((124, 166, 1924, 166), ink, 5)
    d.polygon([(1060, 178), (1037, 236), (1083, 236)], (201, 21, 11))
    label((1060, 293), "98.4", 79, (169, 17, 10), True)
    label((404, 296), "榕  声    FM", 63)
    label((1710, 296), "MHz", 66, ink, True)
    print_art("Airwaves", 0.39, 0.15, 0.43)
    for key, s, w, h, sz, bg, fg in [
        ("Shift", "值  班", 384, 164, 111, ivory, ink),
        ("Circuit", "照明    四〇三", 640, 116, 75, ivory, ink),
        ("Breaker", "总  闸", 256, 96, 65, ink, ivory),
        ("Logo", "榕 声   805", 570, 128, 82, ink, gold),
    ]:
        canvas(w, h, bg)
        frame(5, fg, 3)
        label((w // 2, h // 2 - 3), s, sz, fg)
        print_art(key, 0.5, 0.25)
    canvas(640, 660, (238, 184, 58))
    frame(15, ink, 13, 26)
    t.pen.line([(320, 51), (107, 430), (533, 430), (320, 51)], ink, 25, joint="curve")
    t.pen.polygon([(314, 141), (394, 141), (322, 246), (393, 235), (260, 397), (304, 280), (247, 295)], ink)
    label((320, 527), "当心触电", 118, ink)
    print_art("Danger", 0.57, 0.23)
    for key, s in [("Right", "一曲沉香人未返"), ("Left", "七聲更鼓月空明"), ("Master", "梨園祖師之神位")]:
        dark = key == "Master"
        canvas(256, 1536, (54, 20, 13) if dark else (232, 222, 195))
        color = gold if dark else ink
        frame(10, color, 6)
        frame(24, color, 2)
        for i, ch in enumerate(s):
            label((128, 166 + i * 200), ch, 168, color)
        print_art(key, 0.54 if dark else 0.87, 0.18 if dark else 0)
    canvas(320, 2048, (38, 23, 16))
    for i in range(10):
        y = round((i + 0.5) * 204.8)
        t.pen.rounded_rectangle((7, y - 98, 313, y + 98), 17, outline=gold, width=6)
        label((160, y - 4), str(i), 202, (255, 231, 168), True)
    print_art("Engraved", 0.39, 0.34, 0.5)
    # Wrapping seam at the back (+Y), plus/minus symbols straddle the rolled hems.
    canvas(1024, 1024, (191, 27, 13))
    d = t.pen
    for y, h, col in [
        (0, 117, (16, 79, 57)),
        (103, 13, gold),
        (143, 9, gold),
        (737, 287, (13, 87, 60)),
        (730, 27, gold),
        (940, 13, ivory),
    ]:
        d.rectangle((0, y, 1024, y + h), col)
    for x in (256, 768):
        d.ellipse((x - 179, 182, x + 179, 613), (255, 205, 72), ivory, width=11)
        d.ellipse((x - 157, 206, x + 157, 589), outline=red, width=6)
        label((x, 389), "榕光", 136, (146, 20, 9))
        label((x, 672), "RONG GUANG", 49, ivory, True)
        label((x, 853), "5号   1.5V", 75, ivory)
        label((x, 42), "+", 116, ivory, True)
        label((x, 974), "-", 109, ivory, True)
    print_art("Cell", 0.43, 0.52, 0.58)
    canvas(576, 1536, (245, 185, 54))
    d = t.pen
    verm = (166, 23, 6)
    frame(19, verm, 5)
    frame(30, verm, 2)

    def brush(coords, w):
        for a, b in zip(coords, coords[1:]):
            for k in range(40):
                x, y = [a[j] + (b[j] - a[j]) * k / 40 + random.uniform(-1.6, 1.6) for j in (0, 1)]
                r = w * (1.35 - k * 0.022)
                d.ellipse((x - r, y - r * 0.72, x + r, y + r * 0.72), verm)

    for x in (144, 288, 432):
        brush([(x - 78, 236), (x, 147), (x + 63, 233), (x + 21, 218), (x + 3, 300)], 13)
    for pts in [
        [(69, 362), (442, 317), (490, 338), (420, 375)],
        [(145, 451), (369, 413), (171, 576), (105, 544), (455, 483)],
        [(290, 294), (296, 570), (250, 678), (319, 701), (291, 560)],
        [
            (126, 810),
            (399, 729),
            (452, 778),
            (395, 850),
            (153, 871),
            (120, 816),
            (287, 781),
            (306, 945),
            (114, 1007),
            (224, 1040),
            (473, 936),
        ],
        [
            (198, 872),
            (405, 1042),
            (170, 1208),
            (116, 1170),
            (173, 1090),
            (372, 1128),
            (410, 1214),
            (232, 1247),
            (283, 1452),
            (343, 1392),
        ],
    ]:
        brush(pts, 16)
    for x in (110, 465):
        for j in range(3):
            brush([(x - 26, 620 + j * 40), (x + 32, 591 + j * 40)], 9)
    for x, ch in [(123, "鎮"), (455, "煞")]:
        d.rectangle((x - 65, 1290, x + 65, 1440), outline=verm, width=7)
        label((x, 1360), ch, 105, verm)
    print_art("Charm", 0.88, 0, 1.56)
    canvas(1024, 1024, (48, 64, 60))
    d = t.pen
    for r in [495, 485, 455, 315, 302, 248, 198, 182]:
        d.ellipse((512 - r, 512 - r, 512 + r, 512 + r), outline=gold, width=5)
    for i, ch in enumerate("乾兑离震巽坎艮坤"):
        a = i * pi / 4
        label((512 + 378 * sin(a), 512 - 378 * cos(a)), ch, 92, gold)
        for j in range(3):
            u = 210 + j * 15
            for p, q in [(-62, 62)] if (7 - i) & (1 << j) else [(-62, -11), (11, 62)]:
                d.line(
                    [(512 + u * sin(a) + v * cos(a), 512 - u * cos(a) + v * sin(a)) for v in (p, q)], ivory, 9
                )
    label((512, 495), "鎮", 250, gold)
    print_art("Compass", 0.56, 0.41)


if __name__ == "__main__":
    surfaces()
    decals()
