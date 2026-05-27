from pathlib import Path
import sys


WORK_DIR = Path(__file__).resolve().parents[1]
OPK_ROOT = WORK_DIR.parent
sys.path.insert(0, str(WORK_DIR))
sys.path.insert(0, str(OPK_ROOT))

import opk
from profile_presets import PROFILE_PRESETS


UNIT_X = 1
UNIT_Y = 1
LEGEND = ""
CONVEX = False
X_SPACING = 28


def make_key(preset_name, col_index=0):
    key = opk.keycap(
        unitX=UNIT_X,
        unitY=UNIT_Y,
        convex=CONVEX,
        legend=LEGEND,
        **PROFILE_PRESETS[preset_name],
    )
    return key.translate((col_index * X_SPACING, 0, 0))


def show_profiles(preset_names, show=None):
    keys = [(preset_name, make_key(preset_name, index)) for index, preset_name in enumerate(preset_names)]
    if show is not None:
        for name, key in keys:
            show(key, name=name)
    else:
        for name, key in keys:
            bb = key.val().BoundingBox()
            print(f"{name}: {bb.xlen:.2f} x {bb.ylen:.2f} x {bb.zlen:.2f}")
