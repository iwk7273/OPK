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
LEGEND_DEPTH = -0.45
CONVEX = False
X_SPACING = 28
Y_SPACING = 28
UNIT_PITCH = 19.05
KEY_GAP = 6


def make_key(
    preset_name,
    col_index=0,
    row_index=0,
    legend=LEGEND,
    legend_depth=LEGEND_DEPTH,
    unit_x=UNIT_X,
    unit_y=UNIT_Y,
    offset_x=None,
    offset_y=None,
):
    key = opk.keycap(
        unitX=unit_x,
        unitY=unit_y,
        convex=CONVEX,
        legend=legend,
        legendDepth=legend_depth,
        **PROFILE_PRESETS[preset_name],
    )
    x = col_index * X_SPACING if offset_x is None else offset_x
    y = -row_index * Y_SPACING if offset_y is None else offset_y
    return key.translate((x, y, 0))


def show_profiles(
    preset_names,
    show=None,
    legend=LEGEND,
    legend_depth=LEGEND_DEPTH,
    layout="horizontal",
):
    if layout not in {"horizontal", "vertical"}:
        raise ValueError("layout must be 'horizontal' or 'vertical'")

    keys = []
    for index, preset_name in enumerate(preset_names):
        col_index = 0 if layout == "vertical" else index
        row_index = index if layout == "vertical" else 0
        keys.append(
            (
                preset_name,
                make_key(preset_name, col_index, row_index, legend, legend_depth),
            )
        )

    if show is not None:
        for name, key in keys:
            show(key, name=name)
    else:
        for name, key in keys:
            bb = key.val().BoundingBox()
            print(f"{name}: {bb.xlen:.2f} x {bb.ylen:.2f} x {bb.zlen:.2f}")


def show_key_variants(
    key_specs,
    show=None,
    legend=LEGEND,
    legend_depth=LEGEND_DEPTH,
):
    keys = []
    cursor_x = 0
    for spec in key_specs:
        unit_x = spec.get("unitX", UNIT_X)
        unit_y = spec.get("unitY", UNIT_Y)
        width = UNIT_PITCH * unit_x
        name = spec.get("name", f"{spec['preset']}_{unit_x:g}u")
        key_legend = spec.get("legend", legend)
        key_legend_depth = spec.get("legendDepth", legend_depth)
        keys.append(
            (
                name,
                make_key(
                    spec["preset"],
                    legend=key_legend,
                    legend_depth=key_legend_depth,
                    unit_x=unit_x,
                    unit_y=unit_y,
                    offset_x=cursor_x + width / 2,
                    offset_y=0,
                ),
            )
        )
        cursor_x += width + KEY_GAP

    if show is not None:
        for name, key in keys:
            show(key, name=name)
    else:
        for name, key in keys:
            bb = key.val().BoundingBox()
            print(f"{name}: {bb.xlen:.2f} x {bb.ylen:.2f} x {bb.zlen:.2f}")
