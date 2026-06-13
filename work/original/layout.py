from pathlib import Path
import sys


ORIGINAL_DIR = Path(__file__).resolve().parent
WORK_DIR = ORIGINAL_DIR.parent
OPK_ROOT = WORK_DIR.parent
for path in (ORIGINAL_DIR, WORK_DIR, OPK_ROOT):
    sys.path.insert(0, str(path))

import opk
from legend_assets import ensure_original_legend_assets
from profile_presets import PROFILE_PRESETS


BASE = 18.2
UNIT_PITCH = 19.05
KEY_GAP = 3.0
ROW_PITCH = 25.0
LEGEND_DEPTH = -0.45

VARIANT_PRESETS = {
    "high": {
        "r1": "original_high_r1",
        "r2": "original_high_r2",
        "r3": "original_high_r3",
        "r4": "original_high_r4",
        "thumb": "original_high_thumb",
    },
    "low": {
        "r1": "original_low_r1",
        "r2": "original_low_r2",
        "r3": "original_low_r3",
        "r4": "original_low_r4",
        "thumb": "original_low_thumb",
    },
}


def key_width(unit_x):
    return UNIT_PITCH * unit_x - (UNIT_PITCH - BASE)


def key_advance(unit_x):
    return key_width(unit_x) + KEY_GAP


def item(name, legend="", unit_x=1.0, profile=None):
    spec = {
        "name": name,
        "legend": legend,
        "unitX": unit_x,
    }
    if profile is not None:
        spec["profile"] = profile
    return spec


def spacer(unit_x):
    return {"spacer": True, "unitX": unit_x}


def alpha_row(assets, letters):
    return [item(char, assets[char]) for char in letters]


def _base_original_rows(assets):
    return [
        {
            "profile": "r1",
            "offsetX": 0,
            "items": [
                item("logo", assets["logo"]),
                *alpha_row(assets, "QWERT"),
                spacer(2),
                *alpha_row(assets, "YUIOP"),
            ],
        },
        {
            "profile": "r2",
            "offsetX": key_advance(1),
            "items": [
                *alpha_row(assets, "ASDFG"),
                spacer(2),
                *alpha_row(assets, "HJKL"),
                item("minus_equal_pair", assets["minus_equal_pair"]),
                item("quote_pair", assets["quote_pair"]),
            ],
        },
        {
            "profile": "r3",
            "offsetX": key_advance(1),
            "items": [
                *alpha_row(assets, "ZXCVB"),
                item("diamond_left", assets["diamond"]),
                item("diamond_right", assets["diamond"]),
                *alpha_row(assets, "NM"),
                item("comma_pair", assets["comma_pair"]),
                item("dot_pair", assets["dot_pair"]),
                item("slash_pair", assets["slash_pair"]),
            ],
        },
        {
            "profile": "thumb",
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
            "profile": "thumb",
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


def _base_representative_rows(assets):
    return [
        {
            "profile": "r1",
            "offsetX": 0,
            "items": [item("r1_logo", assets["logo"])],
        },
        {
            "profile": "r2",
            "offsetX": 0,
            "items": [item("r2_Q", assets["Q"])],
        },
        {
            "profile": "r3",
            "offsetX": 0,
            "items": [item("r3_diamond", assets["diamond"])],
        },
        {
            "profile": "r4",
            "offsetX": 0,
            "items": [item("r4_slash_pair", assets["slash_pair"])],
        },
        {
            "profile": "thumb",
            "offsetX": 0,
            "items": [item("thumb_option", assets["option"])],
        },
    ]


def _variant_preset(variant, profile):
    try:
        return VARIANT_PRESETS[variant][profile]
    except KeyError as exc:
        raise ValueError(f"Unknown original keycap variant/profile: {variant}/{profile}") from exc


def _apply_variant(rows, variant):
    variant_rows = []
    for row in rows:
        variant_row = dict(row)
        variant_row["preset"] = _variant_preset(variant, row["profile"])
        variant_items = []
        for row_item in row["items"]:
            variant_item = dict(row_item)
            if "profile" in variant_item:
                variant_item["preset"] = _variant_preset(variant, variant_item["profile"])
            variant_items.append(variant_item)
        variant_row["items"] = variant_items
        variant_rows.append(variant_row)
    return variant_rows


def original_rows(assets, variant="high"):
    return _apply_variant(_base_original_rows(assets), variant)


def representative_rows(assets, variant="high"):
    return _apply_variant(_base_representative_rows(assets), variant)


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
            key = opk.keycap(
                unitX=unit_x,
                unitY=1,
                legend=spec.get("legend", ""),
                legendDepth=LEGEND_DEPTH,
                **PROFILE_PRESETS[preset_name],
            )
            key = key.translate((cursor_x + width / 2, -row_index * ROW_PITCH, 0))
            keys.append((f"{row_index:02d}_{column_index:02d}_{spec['name']}", key))
            cursor_x += width + KEY_GAP
    return keys


def build_original_keys(variant="high", representative=False, assets=None):
    if assets is None:
        assets = ensure_original_legend_assets()
    rows = representative_rows(assets, variant) if representative else original_rows(assets, variant)
    return build_keys(rows)


def show_keys(keys, show=None):
    if show is not None:
        for name, key in keys:
            show(key, name=name)
    else:
        for name, key in keys:
            bb = key.val().BoundingBox()
            print(f"{name}: {bb.xlen:.2f} x {bb.ylen:.2f} x {bb.zlen:.2f}")


def show_preview(variant="high", show=None):
    show_keys(build_original_keys(variant, representative=True), show)


def show_full_preview(variant="high", show=None):
    show_keys(build_original_keys(variant, representative=False), show)
