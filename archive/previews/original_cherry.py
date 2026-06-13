from pathlib import Path
import sys


PREVIEW_DIR = Path(__file__).resolve().parent
WORK_DIR = PREVIEW_DIR.parent
OPK_ROOT = WORK_DIR.parent
sys.path.insert(0, str(WORK_DIR))
sys.path.insert(0, str(OPK_ROOT))

import opk
from original_legend_assets import ensure_original_legend_assets
from profile_presets import PROFILE_PRESETS


BASE = 18.2
UNIT_PITCH = 19.05
KEY_GAP = 3.0
ROW_PITCH = 25.0
LEGEND_DEPTH = -0.45


def key_width(unit_x):
    return UNIT_PITCH * unit_x - (UNIT_PITCH - BASE)


def key_advance(unit_x):
    return key_width(unit_x) + KEY_GAP


def item(name, legend="", unit_x=1.0, preset=None):
    return {
        "name": name,
        "legend": legend,
        "unitX": unit_x,
        "preset": preset,
    }


def spacer(unit_x):
    return {"spacer": True, "unitX": unit_x}


def alpha_row(assets, letters, preset):
    return [item(char, assets[char], preset=preset) for char in letters]


def original_rows(assets):
    return [
        {
            "preset": "original_cherry_r1",
            "offsetX": 0,
            "items": [
                item("logo", assets["logo"]),
                *alpha_row(assets, "QWERT", "original_cherry_r1"),
                spacer(2),
                *alpha_row(assets, "YUIOP", "original_cherry_r1"),
            ],
        },
        {
            "preset": "original_cherry_r2",
            "offsetX": key_advance(1),
            "items": [
                *alpha_row(assets, "ASDFG", "original_cherry_r2"),
                spacer(2),
                *alpha_row(assets, "HJKL", "original_cherry_r2"),
                item("minus_equal_pair", assets["minus_equal_pair"]),
                item("quote_pair", assets["quote_pair"]),
            ],
        },
        {
            "preset": "original_cherry_r3",
            "offsetX": key_advance(1),
            "items": [
                *alpha_row(assets, "ZXCVB", "original_cherry_r3"),
                item("diamond_left", assets["diamond"]),
                item("diamond_right", assets["diamond"]),
                *alpha_row(assets, "NM", "original_cherry_r3"),
                item("comma_pair", assets["comma_pair"]),
                item("dot_pair", assets["dot_pair"]),
                item("slash_pair", assets["slash_pair"]),
            ],
        },
        {
            "preset": "original_thumb",
            "offsetX": key_advance(2.5),
            "items": [
                item("option", assets["option"]),
                item("command", assets["command"]),
                item("blank_1_25u", unit_x=1.25),
                item("blank_1u_left"),
                item("blank_1u_right"),
                item("blank_1_25u_right", unit_x=1.25),
                item("backspace", assets["backspace"]),
                item("control", assets["control"]),
            ],
        },
        {
            "preset": "original_thumb",
            "offsetX": key_advance(2.5),
            "items": [
                item("option_alt", assets["option"]),
                item("command_alt", assets["command"]),
                item("blank_1_25u_alt", unit_x=1.25),
                item("blank_1u_alt"),
                item("blank_2_25u", unit_x=2.25),
                item("backspace_alt", assets["backspace"]),
                item("control_alt", assets["control"]),
            ],
        },
    ]


def representative_rows(assets):
    return [
        {
            "preset": "original_cherry_r1",
            "offsetX": 0,
            "items": [item("r1_logo", assets["logo"])],
        },
        {
            "preset": "original_cherry_r2",
            "offsetX": 0,
            "items": [item("r2_Q", assets["Q"])],
        },
        {
            "preset": "original_cherry_r3",
            "offsetX": 0,
            "items": [item("r3_diamond", assets["diamond"])],
        },
        {
            "preset": "original_cherry_r4",
            "offsetX": 0,
            "items": [item("r4_slash_pair", assets["slash_pair"])],
        },
        {
            "preset": "original_thumb",
            "offsetX": 0,
            "items": [item("thumb_option", assets["option"])],
        },
    ]


def build_keys(rows):
    keys = []
    for row_index, row in enumerate(rows):
        cursor_x = row["offsetX"]
        for column_index, spec in enumerate(row["items"]):
            unit_x = spec.get("unitX", 1.0)
            if spec.get("spacer"):
                cursor_x += key_advance(unit_x)
                continue

            width = key_width(unit_x)
            preset_name = spec.get("preset") or row["preset"]
            legend = spec["legend"]
            key = opk.keycap(
                unitX=unit_x,
                unitY=1,
                legend=legend,
                legendDepth=LEGEND_DEPTH,
                **PROFILE_PRESETS[preset_name],
            )
            key = key.translate((cursor_x + width / 2, -row_index * ROW_PITCH, 0))
            keys.append((f"{row_index:02d}_{column_index:02d}_{spec['name']}", key))
            cursor_x += width + KEY_GAP
    return keys


def show_preview(show=None):
    assets = ensure_original_legend_assets()
    rows = representative_rows(assets)
    keys = build_keys(rows)

    if show is not None:
        for name, key in keys:
            show(key, name=name)
    else:
        for name, key in keys:
            bb = key.val().BoundingBox()
            print(f"{name}: {bb.xlen:.2f} x {bb.ylen:.2f} x {bb.zlen:.2f}")


def show_full_preview(show=None):
    assets = ensure_original_legend_assets()
    keys = build_keys(original_rows(assets))

    if show is not None:
        for name, key in keys:
            show(key, name=name)
    else:
        for name, key in keys:
            bb = key.val().BoundingBox()
            print(f"{name}: {bb.xlen:.2f} x {bb.ylen:.2f} x {bb.zlen:.2f}")


if __name__ == "__main__" or "show_object" in globals():
    show_preview(globals().get("show_object"))
