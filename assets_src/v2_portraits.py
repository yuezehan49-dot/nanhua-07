"""Paint on the same millimetre grid used by the head lofts in v2_cast."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from v2_textures import *


def portrait(key):
    old, guard, ghost, child = (key == n for n in ["Lin", "Liang", "Actress", "Child"])
    n = 1024 if child else 2048
    grid(n)
    x = (t.x - 0.5) * 256
    u = abs(x)
    z = (1 - t.y) * 256
    dust = noise(n)
    a = fb(10, 6)

    def spot(cx, cz, rx, rz):
        return np.exp(-(((u - cx) / rx) ** 2 + ((z - cz) / rz) ** 2))

    v = 2.2 * a + 2.6 * dust
    if child:
        v += 3 * fb(9, 6, 8)
    base = {
        "Lin": [201, 146, 111],
        "Liang": [178, 117, 83],
        "Actress": [223, 221, 207],
        "Child": [242, 225, 185],
    }[key]
    col = rgb(base, v)
    r, h = 0.6 + 0.02 * dust + 0.042 * a, 0.018 * dust + 0.007 * a
    if not child:
        col -= mono(
            17 * spot(72, 93, 17, 87)
            + 23 * spot(31, 113, 26, 15)
            + 21 * spot(12, 76, 16, 6)
            + 13 * spot(0, 33, 23, 4)
            + 12 * spot(49, 58, 19, 16)
        )
        col += mono(15 * spot(0, 112, 11, 42) + 12 * spot(46, 88, 20, 12) + 10 * spot(0, 17, 14, 9))
        r -= 0.16 * spot(0, 87, 18, 38)
    if old or guard:
        col = mix(col, [167, 65, 49], 0.38 * spot(48, 89, 22, 18) + 0.27 * spot(0, 84, 19, 12))
        col = mix(col, [83, 50, 46], 0.48 * spot(31, 108, 20, 9) + 0.32 * spot(38, 99, 22, 5))
        if guard:
            beard = sat((69 - z - 0.45 * u + 0.008 * u * u + 2 * a) * 0.14) * sat((u + z - 15) * 0.2)
            col = mix(col, [43, 47, 47], beard * (0.20 + 0.6 * sat((dust - 1.22) * 1.9)))
        else:
            specks = sat((fb(80, 4) - 1.98) * 2.3) * (spot(52, 81, 33, 32) + 0.6 * spot(42, 152, 26, 24))
            col = mix(col, [119, 65, 43], specks * 0.61)
        # creased forehead, lower lids, jowl folds
        groove = np.zeros_like(u)
        for j in range(3):
            groove += np.exp(-(((z - 144 - j * 6 + 3 * np.cos(u * 0.114) + 0.49 * a) / 0.68) ** 2)) * spot(
                4, 154, 52, 26
            )
        for j in range(3):
            groove += np.exp(-(((z - 98 + 3 * j - 0.011 * (u - 32) ** 2 + 0.34 * a) / 0.83) ** 2)) * spot(
                35, 99, 18, 9
            )
            groove += np.exp(-(((z - 109 - (u - 48) * (0.36 - j * 0.44) + 0.35 * a) / 0.6) ** 2)) * spot(
                54, 108, 10, 12
            )
        groove += np.exp(-(((u - 34 + 0.009 * (z - 32) ** 2 + 0.36 * a) / 1.3) ** 2)) * spot(28, 54, 25, 28)
        groove += np.exp(-(((u - 4 - 0.029 * (z - 127) ** 2 + 0.4 * a) / 0.7) ** 2)) * spot(4, 127, 9, 11)
        col += mono((-44 * groove + 24 * np.roll(groove, int(n / 179), 0)) * (1 if old else 0.66))
        h -= 0.42 * groove
    if ghost:
        # Cinnabar temple wash and running lamp-black.
        col = mix(
            col,
            [169, 10, 31],
            0.87 * spot(49, 120, 34, 21) + 0.68 * spot(0, 138, 15, 15) + 0.52 * spot(59, 88, 12, 29),
        )
        socket = sat(1.56 * spot(32, 111, 22, 14) + 0.75 * spot(55, 119, 19, 7) + 0.08 * a)
        col = mix(col, [24, 14, 23], socket)
        for j in range(4):
            drop = (
                sat((1.4 - 0.27 * j - abs(x + 24 + j * 6 + 1.35 * np.sin(z / 11 + j) + a * 0.43)) * 2)
                * sat((z - 31 - 14 * j) * 0.21)
                * sat((111 - z) * 0.4)
            )
            col = mix(col, [29, 11, 24], drop * 0.84)
            r -= 0.29 * drop
        crack = sat((0.036 - abs(fb(6, 4))) * 28) * sat((a + 0.26))
        col -= mono(crack * 69)
        h -= 0.56 * crack
        r = 0.36 + 0.036 * a
        for j in range(3):
            col = mix(
                col,
                [171, 10, 23],
                sat((1.95 - abs(z - 150 - j * 6 - 2 * np.sin(u / 4))) * 1.9) * sat((7 - j * 2 - u) * 2),
            )
    if child:
        col = mix(col, [202, 33, 20], sat((15.6 - np.hypot(u - 54, z - 91) + 0.25 * a) * 3))
        col = mix(col, [28, 19, 22], sat((13.25 - np.hypot(u - 33, z - 121) + 0.21 * a) * 3))
        col = mix(col, [183, 23, 12], sat((5.8 - np.hypot(x, z - 153)) * 3))
        seam = np.exp(-(((u - 74 + 0.002 * (z - 89) ** 2) / 1.1) ** 2))
        col -= mono(29 * seam)
        h += 0.38 * seam + 0.052 * dust
        r = 0.91 + 0.03 * a
    bake(key + "Face", col, r, 0, h)


if __name__ == "__main__":
    for k in ["Lin", "Liang", "Actress", "Child"]:
        portrait(k)
