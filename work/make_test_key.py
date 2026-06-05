from pathlib import Path
import sys


WORK_DIR = Path(__file__).resolve().parent
OPK_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WORK_DIR))
sys.path.insert(0, str(OPK_ROOT))

import opk
from cadquery import exporters
from profile_presets import PROFILE_PRESETS


PROFILE = "original_cherry_r3"
LOGO_DXF = Path(r"C:\Users\iwkno\Documents\keyboard\Logo\New\ontherock_logo_new_2_opk.dxf")
LEGEND = str(LOGO_DXF)
LEGEND_DEPTH = -0.45
UNIT_X = 1
UNIT_Y = 1
CONVEX = False


def main() -> None:
    preset = PROFILE_PRESETS[PROFILE]
    out_dir = Path(__file__).resolve().parent / "out" / PROFILE
    out_dir.mkdir(parents=True, exist_ok=True)

    legend_str = Path(LEGEND).stem if LEGEND else "blc"
    convex_str = "_convex" if CONVEX else ""
    unit_str = str(UNIT_X).replace(".", "-")
    export_base = out_dir / f"{PROFILE}_{unit_str}u_{legend_str}{convex_str}"

    result_key = opk.keycap(
        unitX=UNIT_X,
        unitY=UNIT_Y,
        convex=CONVEX,
        legend=LEGEND,
        legendDepth=LEGEND_DEPTH,
        fontsize=8,
        **preset,
    )

    step_path = export_base.with_suffix(".step")
    stl_path = export_base.with_suffix(".stl")

    exporters.export(result_key, str(step_path))
    exporters.export(
        result_key,
        str(stl_path),
        tolerance=0.001,
        angularTolerance=0.05,
    )

    print(step_path)
    print(stl_path)


if __name__ == "__main__":
    main()
