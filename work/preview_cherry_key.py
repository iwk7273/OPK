from pathlib import Path
import sys


WORK_DIR = Path(__file__).resolve().parent
OPK_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WORK_DIR))
sys.path.insert(0, str(OPK_ROOT))

import opk
from profile_presets import PROFILE_PRESETS


PROFILE = "cherry_r3"
LEGEND = ""
UNIT_X = 1
UNIT_Y = 1
CONVEX = False

preset = PROFILE_PRESETS[PROFILE]

result_key = opk.keycap(
    unitX=UNIT_X,
    unitY=UNIT_Y,
    convex=CONVEX,
    legend=LEGEND,
    **preset,
)

if "show_object" in globals():
    show_object(result_key, name=f"{PROFILE}_1u_blank")
else:
    print(f"Preview this file in CQ-Editor to see {PROFILE}_1u_blank.")
