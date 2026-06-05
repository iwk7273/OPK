from pathlib import Path
import sys


PREVIEW_DIR = Path(__file__).resolve().parent
WORK_DIR = PREVIEW_DIR.parent
OPK_ROOT = WORK_DIR.parent
sys.path.insert(0, str(WORK_DIR))
sys.path.insert(0, str(OPK_ROOT))

from original_cherry import build_keys
from original_cherry import original_rows as original_cherry_rows
from original_cherry import representative_rows as original_cherry_representative_rows
from original_legend_assets import ensure_original_legend_assets


PRESET_MAP = {
    "original_cherry_r1": "original_low_r1",
    "original_cherry_r2": "original_low_r2",
    "original_cherry_r3": "original_low_r3",
    "original_cherry_r4": "original_low_r4",
    "original_thumb": "original_low_thumb",
}


def _low_profile_rows(rows):
    low_rows = []
    for row in rows:
        low_row = dict(row)
        low_row["preset"] = PRESET_MAP[row["preset"]]
        low_items = []
        for item in row["items"]:
            low_item = dict(item)
            if "preset" in low_item and low_item["preset"] is not None:
                low_item["preset"] = PRESET_MAP[low_item["preset"]]
            low_items.append(low_item)
        low_row["items"] = low_items
        low_rows.append(low_row)
    return low_rows


def original_low_rows(assets):
    return _low_profile_rows(original_cherry_rows(assets))


def representative_rows(assets):
    return _low_profile_rows(original_cherry_representative_rows(assets))


def show_preview(show=None):
    assets = ensure_original_legend_assets()
    keys = build_keys(representative_rows(assets))

    if show is not None:
        for name, key in keys:
            show(key, name=name)
    else:
        for name, key in keys:
            bb = key.val().BoundingBox()
            print(f"{name}: {bb.xlen:.2f} x {bb.ylen:.2f} x {bb.zlen:.2f}")


def show_full_preview(show=None):
    assets = ensure_original_legend_assets()
    keys = build_keys(original_low_rows(assets))

    if show is not None:
        for name, key in keys:
            show(key, name=name)
    else:
        for name, key in keys:
            bb = key.val().BoundingBox()
            print(f"{name}: {bb.xlen:.2f} x {bb.ylen:.2f} x {bb.zlen:.2f}")


if __name__ == "__main__" or "show_object" in globals():
    show_preview(globals().get("show_object"))
