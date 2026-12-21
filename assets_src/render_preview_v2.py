"""Eleven independent exhibits; load the actual GLBs including interaction poses."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from v2_studio import *
import numpy as np

draft = "draft" in sys.argv
scene.cycles.samples = 4 if draft else 40
scene.cycles.device = "CPU"
scene.cycles.use_denoising = True
camera(1920, 1080, 6.28, 1.546, 9)


block((0, 2.38, 1), (42, 0.15, 18), wall)
block((0, 0, -0.327), (32, 32, 0.21), dark)
plinth(0, 0.788, 1.235, 6.01, 1.442, -0.244)
plinth(0, -0.773, 0.143, 6.028, 1.677, -0.244)


def pedestal(x, y, h, w, d):
    plinth(x, y, h, w, d, 0.14)


place("hiding_wardrobe", -2.457, 0.756, 1.235, 0.76, 7)
place("npc_lin_apo", -1.448, 0.696, 1.235, 1.03, 9, {"Head": (2, -6)})
place("npc_laoliang", -0.547, 0.698, 1.235, 1.012, 4, {"Head": (2, -8)})
place("monster_water_ghost", 0.467, 0.677, 1.235, 0.966, -5, {"Head": (1, 8)})
plinth(1.426, 0.695, 1.476, 0.711, 0.754, 1.235)
place("monster_paper_child", 1.426, 0.695, 1.476, 1.045, -5, {"Head": (1, -9)})
place("opera_altar_403", 2.398, 0.755, 1.235, 0.624, -6)
place("fuse_box", -2.324, -0.722, 0.143, 1.451, -15, {"Door": (2, -112)})
pedestal(-1.215, -0.839, 0.347, 0.831, 0.622)
place("battery_pickup", -1.215, -0.839, 0.347, 9.83, 10)
pedestal(-0.056, -0.796, 0.237, 1.411, 0.765)
place("vintage_radio", -0.056, -0.796, 0.237, 3.762, 7)
pedestal(0.974, -0.727, 0.25, 0.501, 0.418)
place("talisman_item", 0.974, -0.727, 0.25, 3.732, -6)
place("underground_shrine", 2.086, -0.753, 0.143, 0.499, -7)
assert len(bounds) == 11
lights()
out = Path("/tmp/nh2_draft.png") if draft else src / "assets_preview_v2.png"
render(out)
proof = bpy.data.images.load(str(out), check_existing=False)
assert tuple(proof.size) == (1920, 1080)
pixels = np.empty(1920 * 1080 * 4, dtype=np.float32)
proof.pixels.foreach_get(pixels)
luma = pixels.reshape(-1, 4)[:, :3].mean(axis=1)
assert np.isfinite(luma).all() and luma.mean() > 0.035 and luma.std() > 0.04
print(
    "Verified PNG",
    proof.size[:],
    len(bounds),
    "exhibits",
    scene.cycles.samples,
    "samples",
    scene.cycles.device,
    "denoised",
    scene.cycles.use_denoising,
    "mean",
    luma.mean(),
)
