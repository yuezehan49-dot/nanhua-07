"""Chapter I companion plate, rendered from the six upgraded in-game files."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from v2_studio import *

draft = "draft" in sys.argv
scene.cycles.samples = 4 if draft else 40
camera(1660, 1440, 4.24, 1.481, 14)
block((0, 2.38, 1), (42, 0.15, 18), wall)
block((0, 0, -0.327), (32, 32, 0.21), dark)
plinth(0, 0.787, 1.086, 4.017, 1.379, -0.244)
plinth(0, -0.859, 0.143, 4.037, 1.892, -0.244)
place("shrine_altar", -1.209, 0.794, 1.086, 1.198, 10)
place("security_door", 0.205, 0.778, 1.086, 0.964, -4)
place("vanity_mirror", 1.39, 0.767, 1.086, 1.177, -14)
place("opera_trunk", -1.143, -0.921, 0.143, 1.627, 10)
place("flashlight", -0.041, -0.863, 0.143, 4.509, -16)
place("stone_well", 1.134, -0.875, 0.143, 1.012, -8)
lights()
render("/tmp/nh2_upgrades.png" if draft else src / "upgrades_preview_v2.png")
