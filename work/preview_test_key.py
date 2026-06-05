from pathlib import Path
import sys


WORK_DIR = Path(__file__).resolve().parent
OPK_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WORK_DIR))
sys.path.insert(0, str(OPK_ROOT))

import opk
from profile_presets import PROFILE_PRESETS


PROFILE = "original_cherry_r3"
LOGO_DXF = Path(r"C:\Users\iwkno\Documents\keyboard\Logo\New\ontherock_logo_new_2_opk.dxf")
LEGEND = str(LOGO_DXF)
LEGEND_DEPTH = -0.45
UNIT_X = 1
UNIT_Y = 1
CONVEX = False

preset = PROFILE_PRESETS[PROFILE]

result_key = opk.keycap(
    unitX=UNIT_X,
    unitY=UNIT_Y,
    convex=CONVEX,
    legend=LEGEND,
    legendDepth=LEGEND_DEPTH,
    **preset,
)

if "show_object" in globals():
    show_object(result_key, name=f"{PROFILE}_1u_logo")
else:
    print(f"Preview this file in CQ-Editor to see {PROFILE}_1u_logo.")
