from pathlib import Path
import shutil
import sys


WORK_DIR = Path(__file__).resolve().parent
OPK_ROOT = WORK_DIR.parent
PREVIEWS_DIR = WORK_DIR / "previews"
sys.path.insert(0, str(WORK_DIR))
sys.path.insert(0, str(OPK_ROOT))
sys.path.insert(0, str(PREVIEWS_DIR))

import cadquery as cq
from cadquery import exporters

from original_cherry import build_keys, original_rows
from original_legend_assets import ensure_original_legend_assets


OUT_DIR = WORK_DIR / "out" / "original_cherry_set"
TOLERANCE = 0.001
ANGULAR_TOLERANCE = 0.05
ROW_STL_NAMES = {
    0: "r1",
    1: "r2",
    2: "r3",
    3: "thumb_r1",
    4: "thumb_r2",
}


def reset_out_dir():
    out_dir = OUT_DIR.resolve()
    work_out_dir = (WORK_DIR / "out").resolve()
    if work_out_dir not in out_dir.parents:
        raise RuntimeError(f"Refusing to clean output outside work/out: {out_dir}")
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)


def export_key(name, key):
    stl_path = OUT_DIR / "stl" / f"{name}.stl"
    stl_path.parent.mkdir(parents=True, exist_ok=True)
    exporters.export(
        key,
        str(stl_path),
        tolerance=TOLERANCE,
        angularTolerance=ANGULAR_TOLERANCE,
    )
    return stl_path


def export_compound(keys, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    compound = cq.Compound.makeCompound([key.val() for _, key in keys])
    workplane = cq.Workplane("XY").add(compound)
    exporters.export(
        workplane,
        str(path),
        tolerance=TOLERANCE,
        angularTolerance=ANGULAR_TOLERANCE,
    )
    return path


def export_row_stls(keys):
    grouped = {row_index: [] for row_index in ROW_STL_NAMES}
    for name, key in keys:
        row_index = int(name.split("_", 1)[0])
        if row_index not in grouped:
            raise ValueError(f"Missing row STL name for row index {row_index}: {name}")
        grouped[row_index].append((name, key))

    row_paths = []
    for row_index, row_name in ROW_STL_NAMES.items():
        row_keys = grouped[row_index]
        if not row_keys:
            continue
        row_paths.append(export_compound(row_keys, OUT_DIR / "row_stl" / f"{row_name}.stl"))
    return row_paths


def export_preview(keys):
    preview_dir = OUT_DIR / "preview"
    preview_dir.mkdir(parents=True, exist_ok=True)
    compound = cq.Compound.makeCompound([key.val() for _, key in keys])
    preview = cq.Workplane("XY").add(compound)
    step_path = preview_dir / "original_cherry_set_preview.step"
    stl_path = preview_dir / "original_cherry_set_preview.stl"
    exporters.export(preview, str(step_path))
    exporters.export(
        preview,
        str(stl_path),
        tolerance=TOLERANCE,
        angularTolerance=ANGULAR_TOLERANCE,
    )
    return step_path, stl_path


def main():
    reset_out_dir()
    assets = ensure_original_legend_assets()
    keys = build_keys(original_rows(assets))

    preview_step, preview_stl = export_preview(keys)
    stl_paths = [export_key(name, key) for name, key in keys]
    row_stl_paths = export_row_stls(keys)

    manifest_path = OUT_DIR / "manifest.txt"
    manifest_path.write_text(
        "\n".join(
            [
                f"preview_step={preview_step}",
                f"preview_stl={preview_stl}",
                f"stl_count={len(stl_paths)}",
                f"row_stl_count={len(row_stl_paths)}",
                "",
                *[str(path) for path in stl_paths],
                "",
                *[str(path) for path in row_stl_paths],
            ]
        )
        + "\n",
        encoding="utf-8",
    )

    print(preview_step)
    print(preview_stl)
    print(manifest_path)
    print(f"STL files: {len(stl_paths)}")
    print(f"Row STL files: {len(row_stl_paths)}")


if __name__ == "__main__":
    main()
