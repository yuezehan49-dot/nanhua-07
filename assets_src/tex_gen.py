"""南华里七号 • image bakes. Run first with Blender 5.0.1 --background.
Installs Pillow into a local .deps folder if absent. Repeatable, no external artwork.
BaseColor is sRGB, normal is tangent +Y, ORM channels are occlusion/roughness/metalness.
"""

from pathlib import Path
import sys, random, subprocess, importlib.util

deps = str(Path(__file__).resolve().parent / ".deps")
sys.path.insert(0, deps)
if importlib.util.find_spec("PIL") is None:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "--target", deps, "Pillow==11.3.0"])
from PIL import Image, ImageFont, ImageDraw, ImageFilter
import numpy as np
from math import sin, cos, pi, tau

root = Path(__file__).resolve().parents[1]
cache = root / "assets_src" / "baked"
surfaces = root / "game/assets/textures"
for p in (cache, surfaces):
    p.mkdir(exist_ok=True, parents=True)
random.seed(71108)
rng = np.random.default_rng(981114)


def grid(n):
    global N, x, y
    N = n
    y, x = np.mgrid[0:n, 0:n].astype("f") / n


def noise(w, h=None):
    # Bicubic, wrapped through a two-cell apron on every edge.
    h = h or w
    a = np.pad(rng.standard_normal((h, w), dtype="f"), 2, mode="wrap")
    return np.asarray(Image.fromarray(a).resize((N, N), Image.Resampling.BICUBIC, box=(2, 2, w + 2, h + 2)))


def fb(w, k=5, ratio=1):
    return sum(noise(w << i, max(2, int((w << i) * ratio))) * (0.62**i) for i in range(k))


def sat(x):
    return np.clip(x, 0, 1)


def mix(a, b, t):
    t = sat(t)[..., None]
    return np.asarray(a, dtype="f") * (1 - t) + np.asarray(b, dtype="f") * t


def mono(a):
    return a[..., None]


def rgb(c, v):
    return np.array(c, "f") + mono(v)


def img(a):
    return Image.fromarray(np.uint8(np.clip(a, 0, 255)))


def bake(key, c, r=0.5, m=0, h=None, arch=False):
    base = (surfaces if arch else cache) / ("TEX_" + key + "_")

    def write(s, a):
        img(a).save(str(base) + s + ".png", compress_level=3)

    write("BaseColor", c)
    if h is not None:
        dx = np.roll(h, 1, 1) - np.roll(h, -1, 1)
        dy = np.roll(h, -1, 0) - np.roll(h, 1, 0)
        scale = 127 / np.sqrt(1 + dx**2 + dy**2)
        write("Normal", 128 + np.stack((dx * scale, dy * scale, scale), axis=-1))
    if arch:
        write("Roughness", sat(r) * 255)
    else:
        a = np.empty((*c.shape[:2], 3), "f")
        a[:, :, 0] = 255
        a[:, :, 1] = sat(r) * 255
        a[:, :, 2] = sat(m) * 255
        write("ORM", a)
    print("Baked", key, flush=True)


def timber(floor=False):
    cloud = fb(5)
    warp = fb(6, 5, 4)
    k = y + 0.008 * warp + 0.005 * cloud
    if floor:
        row = (y * 12).astype(int)
        phase = (x * 2 + row * 0.37) % 1
        k += np.sin(21 * row) * 0.059
        edge = np.minimum(
            np.minimum(phase, 1 - phase) * N / 2, np.minimum(y * 12 % 1, 1 - (y * 12 % 1)) * N / 12
        )
        groove = sat((3.4 - edge) / 2 + 0.16 * noise(700))
        wear = sat(1 - edge / 9)
    # Warped latewood and fine longitudinal fibres.
    u = np.int32(k * N) % N
    v = np.int32(x * N)
    f = fb(9, 4, 17)[u, v]
    a = 2 * pi * (k * 59 + 0.27 * f + 0.2 * cloud)
    line = (0.5 + 0.5 * np.sin(a)) ** 6
    dust = noise(N)
    g = fb(24, 5, 12)[u, v]
    val = cloud * 5 + f * 9 - line * 22 + g * 4 + dust * 3
    if floor:
        col = rgb((129, 83, 54), val + 8 * np.cos(row * 5 + np.floor(x * 2 + row * 0.37) * 3) + 5 * wear)
        damp = sat(cloud * 0.55 - 0.26)
        col = mix(col, [44, 30, 23], 0.85 * groove)
        bake(
            "OldWoodFloor",
            col - mono(11 * damp),
            0.54 - 0.23 * damp + 0.17 * groove + 0.045 * g,
            0.0,
            0.12 * f + 0.045 * g - 0.13 * line - 1.9 * groove - 0.4 * wear + 0.03 * dust,
            True,
        )
    else:
        wood = rgb((110, 55, 30), val)
        bake(
            "Camphor", wood, 0.43 + 0.04 * cloud + 0.04 * f, 0, 0.09 * f + 0.04 * g - 0.09 * line + 0.018 * dust
        )
        chip = fb(11, 7) + 0.21 * dust + 0.4 * g
        skin = sat((chip - 2.32) * 6)
        cracks = sat((chip - 2.10) * 6) - skin
        red = np.array([139, 26, 16]) + mono(val) * [0.85, 0.45, 0.38]
        bake(
            "Vermilion",
            mix(red, wood + 26, skin) - mono(22 * cracks),
            0.34 + 0.037 * f + 0.25 * skin,
            0,
            0.045 * f - 0.43 * skin + 0.02 * g,
        )


def architecture():
    grid(2048)
    timber(True)
    broad = fb(5, 7)
    sand = fb(95, 5)
    dirt = fb(14, 6)
    dust = noise(N)
    # Inlaid aggregate, each chip is an irregular stone with an independent tint.
    tile = Image.new("RGB", (N, N), (156, 161, 151))
    d = ImageDraw.Draw(tile)
    for i in range(42000):
        xx, yy = random.randrange(N), random.randrange(N)
        size = random.uniform(2, 11) if i < 21000 else random.uniform(1, 4)
        color = random.choice(
            [
                (218, 216, 194),
                (239, 232, 212),
                (80, 94, 91),
                (120, 130, 117),
                (62, 65, 62),
                (176, 139, 112),
                (193, 196, 186),
            ]
        )
        t = random.random() * 6
        pts = [
            (
                int(xx + size * random.uniform(0.6, 1.45) * cos(t + j * 1.257)),
                int(yy + size * random.uniform(0.45, 1.2) * sin(t + j * 1.257)),
            )
            for j in range(5)
        ]
        for ox in [0, N] if xx < 18 else [0, -N] if xx > N - 18 else [0]:
            for oy in [0, N] if yy < 18 else [0, -N] if yy > N - 18 else [0]:
                d.polygon([(a + ox, b + oy) for a, b in pts], color)
    wet = sat((broad * 0.8 + dirt * 0.23 - 0.4) * 1.6)
    border = np.minimum.reduce((x, y, 1 - x, 1 - y))
    green = ((border > 0.027) & (border < 0.052)) | ((border > 0.058) & (border < 0.062))
    seam = sat(1 - border * N * 0.48)
    c = np.asarray(tile.filter(ImageFilter.GaussianBlur(0.55)), dtype="f")
    c = mix(c, c * [0.26, 0.45, 0.39], green)
    bake(
        "Terrazzo",
        c + mono(4 * broad + 4 * sand + 3 * dust - 20 * wet - 48 * seam),
        0.45 - 0.3 * wet + 0.028 * sand + 0.24 * seam,
        0,
        0.024 * sand + 0.013 * dust - 1.2 * seam,
        True,
    )
    # Flemish colour variation, softened mortar joints, efflorescence and damp.
    a = y * 16 + 0.015 * dirt + 0.01 * sand
    b = x * 5 + np.floor(a) * 0.5 + 0.007 * dirt
    dist = np.minimum(np.minimum(a % 1, 1 - a % 1), np.minimum(b % 1, 1 - b % 1) * 3.2)
    joint = sat((0.087 - dist) * 15)
    var = rng.normal(0, 1, (16, 5)).astype("f")[np.int32(np.floor(a)) % 16, np.int32(np.floor(b)) % 5]
    moss = sat((dirt * 0.42 + broad * 0.65 - 1.12) * 1.5)
    damp = sat(broad * 0.6 + 0.5)
    brick = mix(rgb((128, 69, 49), var * 15), [127, 123, 106], joint)
    brick = mix(brick, [55, 69, 42], moss * 0.83) + mono(sand * 7 + 4 * dust + 6 * dirt - 29 * damp)
    bh = -2.5 * joint + 0.24 * sand + 0.08 * dust + 0.2 * dirt
    bake("DampBrick", brick, 0.79 - 0.41 * damp + 0.05 * sand + 0.08 * joint, 0, bh, True)
    patch = fb(4, 8) + 0.31 * dirt + 0.14 * sand
    missing = sat((-patch - 1.50) * 9)
    base = sat((-patch - 1.15) * 6)
    edge = sat((-patch - 1.01) * 6) - base
    stain = sat(0.64 * broad + 0.28 * fb(32, 5, 0.17) - 0.18)
    chalk = rgb((210, 204, 181), 4 * sand + 5 * dirt - 38 * stain + 2 * dust)
    plaster = mix(mix(chalk, rgb((148, 137, 117), 11 * sand), base), brick, missing)
    bake(
        "PeelingPlaster",
        plaster - mono(edge * 19),
        0.82 - 0.18 * stain + 0.05 * sand,
        0,
        0.08 * sand + 0.038 * dust - 0.9 * base - 1.35 * missing + missing * bh + 0.4 * edge,
        True,
    )


def media():
    grid(1024)
    timber()
    for key, color, r, m in [
        ("Brass", [191, 136, 60], 0.32, 0.84),
        ("Iron", [62, 63, 60], 0.54, 0.75),
        ("Stone", [97, 111, 107], 0.75, 0),
        ("Jade", [35, 109, 92], 0.29, 0.39),
        ("Nickel", [166, 170, 161], 0.31, 0.85),
        ("Celadon", [139, 184, 157], 0.23, 0.03),
        ("Clay", [110, 56, 33], 0.55, 0),
    ]:
        grid(1024 if key in ("Iron", "Stone") else 512)
        a, b, d = fb(5, 6), fb(39, 4), noise(N)
        pits = sat((-b - 0.2 * d - 1.73) * 3)
        var = 6 * a + 4 * b + 2 * d
        col = rgb(color, var)
        relief = 0.04 * b + 0.017 * d - 0.08 * pits
        rough = r + 0.038 * a + 0.023 * b
        if key in ("Iron", "Brass", "Nickel", "Jade"):
            rust = sat(
                (a + 0.36 * b + 0.21 * d - {"Iron": 0.75, "Brass": 1.92, "Jade": 2.18, "Nickel": 2.6}[key])
                * 3.7
            )
            col = mix(col, rgb((71, 86, 61) if key == "Brass" else (130, 64, 32), b * 13 + d * 8), rust * 0.89)
            m = m * (1 - 0.76 * rust)
            relief += rust * (0.1 * b + (-0.5 if key == "Jade" else 0.18))
            rough += 0.31 * rust
        if key == "Stone":
            col = mix(rgb(color, 10 * a + 9 * b + 6 * d), [51, 68, 42], sat(a * 0.84 - 0.9)) - mono(pits * 23)
            relief = 0.19 * b + 0.067 * d + 0.25 * a - 0.33 * pits
        if key == "Celadon":
            crack = sat((0.058 - abs(fb(11, 3))) * 16)
            col -= mono(11 * crack + 12 * pits)
            relief = 0.015 * b - 0.027 * crack
        if key == "Clay":
            rib = np.sin(2 * pi * (y * 42 + 0.13 * a))
            col += mono(4 * rib + 4 * d - 24 * pits)
            relief += 0.05 * d + 0.046 * rib - 0.12 * pits
        bake(key, col, rough, m, relief)


if __name__ == "__main__":
    architecture()
    media()

gold = (226, 181, 97)
ink = (44, 33, 27)
red = (162, 47, 27)
ivory = (229, 210, 167)


def canvas(w, h, color):
    global im, pen
    im = Image.new("RGB", (w, h), color)
    pen = ImageDraw.Draw(im)


def label(pos, s, size, fill=ink, en=False):
    font = ImageFont.truetype(
        "/System/Library/Fonts/Supplemental/" + ("Georgia Bold.ttf" if en else "Songti.ttc"), size
    )

    # The Black face omits some traditional glyphs (囍, 雙, 靈).
    def missing(face):
        return [c for c in s if not c.isspace() and not face.getmask(c).getbbox()]

    if missing(font):
        font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Songti.ttc", size, index=1)
    assert not missing(font), (s, missing(font))
    pen.text(pos, s, font=font, fill=fill, anchor="mm")


def frame(gap, color, width=3, r=3):
    w, h = im.size
    pen.rounded_rectangle((gap, gap, w - gap - 1, h - gap - 1), r, outline=color, width=width)


def printmap(name, rough=0.72, metal=0, amt=1):
    w, h = im.size
    stain = np.asarray(Image.fromarray(rng.standard_normal((25, 25), dtype="f")).resize((w, h), 3))
    fibre = rng.standard_normal((h, w), dtype="f")
    bake(name, np.float32(im) + mono((stain * 5 + fibre * 4) * amt), rough + stain * 0.025, metal)


def blossom(cx, cy, s, n=6):
    for i in range(n):
        a = 2 * pi * i / n
        ps = []
        for j in range(24):
            b = j * pi / 12
            r = s * (0.57 + 0.44 * cos(b))
            t = a + 0.46 * sin(b)
            ps.append((cx + r * cos(t), cy + r * sin(t)))
        pen.polygon(ps, (179, 76, 38), gold, width=max(1, int(s / 21)))
        pen.line((cx, cy, cx + 0.75 * s * cos(a), cy + 0.75 * s * sin(a)), gold, 2)
    pen.ellipse((cx - s * 0.2, cy - s * 0.2, cx + s * 0.2, cy + s * 0.2), gold)


def decals():
    canvas(1024, 1024, (233, 215, 172))
    for r, col, w in [
        (489, ink, 6),
        (478, red, 3),
        (421, ink, 2),
        (314, (167, 128, 81), 3),
        (305, (167, 128, 81), 1),
    ]:
        pen.ellipse((512 - r, 512 - r, 512 + r, 512 + r), outline=col, width=w)
    for i in range(60):
        a = i * pi / 30

        def p(r):
            return (512 + r * sin(a), 512 - r * cos(a))

        pen.line((p(466), p(425 if i % 5 == 0 else 445)), ink, 12 if i % 5 == 0 else 5)
        if i % 5 == 0:
            label(p(367), str(i // 5 or 12), 94, ink, True)
    label((512, 318), "双 燕", 45)
    label((512, 368), "SHUANG YAN", 21, red, True)
    label((512, 727), "中国制造", 27)
    printmap("Dial", 0.53)
    grid(1024)
    canvas(512, 1024, (0, 0, 0))

    def split(a, b, depth, w):
        if depth:
            mid = (
                (a[0] + b[0]) * 0.5 + random.uniform(-1, 1) * depth * 2,
                (a[1] + b[1]) * 0.5 + random.uniform(-1, 1) * depth * 1.7,
            )
            split(a, mid, depth - 1, w)
            split(mid, b, depth - 1, w)
        else:
            pen.line((a, b), (255, 255, 255), w)

    for a, b, w in [
        ((0, 770), (317, 395), 4),
        ((317, 395), (512, 218), 4),
        ((317, 395), (479, 423), 2),
        ((317, 395), (273, 223), 2),
        ((317, 395), (320, 581), 1),
        ((479, 423), (511, 474), 1),
        ((317, 395), (172, 445), 1),
        ((0, 770), (208, 620), 1),
    ]:
        split(a, b, 4, w)
    crack = np.float32(im)[:, :, 0] / 255
    u = x[:, :512] * 2
    v = y[:, :512]
    specks = sat((fb(8, 6)[:, :512] - 1.4) * 0.84)
    fade = sat(1 - 12 * np.minimum.reduce([u, v, 1 - u, 1 - v]))
    reflecting = sat((np.sin((u + 0.94 * v) * 6.3) - 0.81) * 20) * 0.8
    patina = specks * (fade + 0.07)
    c = rgb((141, 178, 190), reflecting * 35 - 57 * v + 17 * u + noise(480)[:, :512] * 2)
    c = mix(c, (82, 56, 29), patina)
    bake(
        "Mirror",
        c - mono(crack * 124) + mono(np.roll(crack, 3, 1) * 69),
        0.13 + 0.37 * crack + 0.55 * patina,
        0.76 - 0.4 * crack,
        -0.59 * crack - 0.23 * patina,
    )
    for key, w, h, col, s, fsize, tc in [
        ("DoorNo", 512, 232, (18, 63, 68), "404", 150, ivory),
        ("Eaves", 768, 248, (54, 28, 18), "慎 終 追 遠", 124, gold),
        ("MirrorNote", 1024, 176, (93, 45, 24), "照见旧人莫照门，偏三度", 76, (204, 145, 85)),
        ("Lock", 768, 154, (109, 67, 29), "起    承    转    合", 93, ivory),
        ("Receipt", 1024, 480, (217, 146, 112), "榕城客运站    车票存根", 62, ink),
        ("PaperNote", 512, 218, ivory, "净水压邪   莫贪多", 50, ink),
        ("Tele", 512, 129, (40, 39, 34), "金 星    JINXING", 68, gold),
        ("Fan", 256, 256, (26, 74, 67), "海 风", 64, ivory),
    ]:
        canvas(w, h, col)
        frame(11, tc, 4, 14)
        frame(20, tc, 1, 11)
        label((w / 2, 83 if key == "Receipt" else h / 2 - 3), s, fsize, tc, key == "DoorNo")
        if key == "Receipt":
            label((512, 223), "1991 年 11 月 8 日", 73, red)
            label((512, 357), "票价   12.50 元     ◆     票号   007216", 44)
        printmap(key, 0.46, 0.22)
    canvas(256, 1024, (49, 21, 16))
    frame(12, gold, 5, 31)
    frame(22, gold, 2, 25)
    blossom(128, 110, 68, 8)
    for i, ch in enumerate("先妣沈慧英之靈位"):
        label((128, 235 + 94 * i), ch, 80, gold)
    printmap("Tablet", 0.4, 0.22)
    for key, s in [("Wedding", "囍"), ("Funeral", "奠"), ("Libretto", "雙鎖山")]:
        canvas(512, 640, red if key == "Wedding" else (41, 60, 72) if key == "Libretto" else ivory)
        col = ink if key == "Funeral" else gold
        frame(38, col, 6)
        frame(54, col)
        if key == "Libretto":
            for i, ch in enumerate(s):
                label((256, 143 + i * 165), ch, 149, gold)
        else:
            label((256, 314), s, 323, col)
        if key == "Funeral":
            a = np.array(im, dtype="f")
            yy, xx = np.mgrid[:640, :512]
            t = np.minimum.reduce([xx, yy, 511 - xx, 639 - yy])
            a *= mono(0.16 + 0.84 * sat((t + 13 * np.sin(xx / 22 + yy / 17)) / 56))
            im.paste(img(a))
        printmap(key)
    canvas(1024, 1024, ivory)
    for side in range(2):
        l = side * 512
        pen.rectangle((l + 32, 49, l + 480, 970), outline=red, width=3)
        label((l + 256, 103), "榕城戲班   收支簿" if not side else "一九九一年   十一月", 39)
        for j in range(15):
            yy = 159 + j * 54
            pen.line((l + 32, yy, l + 480, yy), red, 2)
        for off in (126, 367):
            pen.line((l + off, 159, l + off, 915), red, 2)
        for j, line in enumerate(
            [
                "日期  摘要  金额",
                "11.01  戏服缝补  25.00",
                "11.03  置办锣鼓  85.00",
                "11.05  油彩  15.50",
                "11.07  梁守诚支款  780.00",
                "11.08  船埠运费  50.00",
            ]
            if side
            else [
                "日期  摘要  金额",
                "10.20  出场费  300.00",
                "10.22  包车  42.00",
                "10.23  修补戏箱  60.00",
                "10.26  薪金  100.00",
                "10.29  押金  250.00",
                "10.31  梁代领  180.00",
            ]
        ):
            for xx, t in zip([79, 247, 424], line.split()):
                label((l + xx, 184 + j * 54 + random.randrange(-3, 3)), t, 29)
    label((757, 670), "念安去向非井底", 31, (83, 79, 65))
    label((757, 724), "码头货船  11.08", 34, (91, 79, 65))
    pen.ellipse((647, 376, 868, 435), outline=red, width=4)
    pen.rectangle((314, 701, 408, 801), outline=red, width=6)
    label((360, 751), "陈", 70, red)
    printmap("Ledger")
    canvas(256, 2048, (186, 136, 74))
    for i in range(10):
        label((128, (i + 0.5) * 204.8), str(i), 156, ink, True)
        pen.line((0, i * 204.8, 256, i * 204.8), ink, 4)
    printmap("Wheel", 0.37, 0.58)
    canvas(768, 512, (218, 203, 164))
    for k in range(8):
        pen.line((52, 70 + 55 * k, 717, 70 + 55 * k), (169, 117, 96), 1)
    for k, txt in enumerate(
        [
            "阿默，",
            "守诚回来了，别让他翻出底账。",
            "我去暗道里等你，灯灭了也别慌。",
            "",
            "表舅   伯远",
            "一九九八年十一月十二日",
        ]
    ):
        label((384, 98 + k * 55), txt, 36, (65, 58, 45))
    printmap("Letter")
    # Painted flowering plum branches on the lacquered panels.
    canvas(768, 640, (125, 18, 13))
    frame(15, gold, 5)
    frame(32, gold, 2)
    for i in (57, 711):
        for j in (57, 583):
            pen.rectangle((i - 25, j - 25, i + 25, j + 25), outline=gold, width=4)
            pen.rectangle((i - 14, j - 14, i + 14, j + 14), outline=gold, width=3)
    for j in range(2):
        for k in range(3):
            a = j * pi - k * 0.35 - 0.5
            points = []
            for i in range(145):
                t = i / 144
                u = 104 + 489 * t - 35 * k * t
                v = 484 - 214 * t + 46 * sin(t * 5 + k) * t - k * 42
                points.append((u, v))
                if i % 19 == 9:
                    z = i * 0.87
                    ex, ey = u + 52 * cos(z), v + 46 * sin(z)
                    pen.line((u, v, ex, ey), gold, 4)
                    blossom(ex, ey, random.randrange(17, 36), 5)
                if i:
                    pen.line(points[-2:], gold, int(10 - 8 * t))
        im.paste(im.transpose(Image.Transpose.ROTATE_180))
    pen.ellipse((245, 181, 523, 459), (99, 17, 13), gold, 7)
    pen.ellipse((257, 193, 511, 447), None, gold, 3)
    blossom(384, 320, 117, 9)
    blossom(384, 320, 70, 7)
    printmap("Plum", 0.4, 0.12, 1.7)
    grid(512)
    cord = noise(512) * 0.5 + fb(7, 4)
    twill = np.sin(tau * (x * 13 - y * 28) + 0.33 * cord)
    weave = twill * 13 + cord * 6
    bake("Hemp", rgb((179, 139, 87), weave), 0.75 + 0.04 * cord, 0, 0.4 * twill + 0.04 * cord)


if __name__ == "__main__":
    decals()
