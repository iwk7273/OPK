from pathlib import Path
import sys


WORK_DIR = Path(__file__).resolve().parent
OPK_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WORK_DIR))
sys.path.insert(0, str(OPK_ROOT))

import opk
from profile_presets import PROFILE_PRESETS


UNIT_X = 1
UNIT_Y = 1
LEGEND = ""
CONVEX = False

X_SPACING = 28
Y_SPACING = 28

PROFILE_GROUPS = [
    ("uniform", ["dsa_uniform", "xda_uniform", "kam_uniform"]),
    ("cherry", ["cherry_r1", "cherry_r2", "cherry_r3", "cherry_r4"]),
    ("oem", ["oem_mid"]),
    ("sa", ["sa_r1", "sa_r2", "sa_r3", "sa_r4"]),
    ("dcs", ["dcs_r1", "dcs_r2", "dcs_r3", "dcs_r4"]),
    ("dss", ["dss_r1", "dss_r2", "dss_r3", "dss_r4"]),
    ("kat", ["kat_mid"]),
]


def build_profile_keys():
    keys = []
    for row_index, (group_name, preset_names) in enumerate(PROFILE_GROUPS):
        for col_index, preset_name in enumerate(preset_names):
            preset = PROFILE_PRESETS[preset_name]
            key = opk.keycap(
                unitX=UNIT_X,
                unitY=UNIT_Y,
                convex=CONVEX,
                legend=LEGEND,
                **preset,
            )
            key = key.translate((col_index * X_SPACING, -row_index * Y_SPACING, 0))
            keys.append((f"{group_name}_{preset_name}", key))
    return keys


profile_keys = build_profile_keys()

if "show_object" in globals():
    for name, key in profile_keys:
        show_object(key, name=name)
else:
    for name, key in profile_keys:
        bb = key.val().BoundingBox()
        print(f"{name}: {bb.xlen:.2f} x {bb.ylen:.2f} x {bb.zlen:.2f}")
