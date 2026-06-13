from pathlib import Path
import argparse
import shutil
import sys


ORIGINAL_DIR = Path(__file__).resolve().parent
WORK_DIR = ORIGINAL_DIR.parent
OPK_ROOT = WORK_DIR.parent
for path in (ORIGINAL_DIR, WORK_DIR, OPK_ROOT):
    sys.path.insert(0, str(path))

import cadquery as cq
from cadquery import exporters

from layout import build_keys, original_rows
from legend_assets import ensure_original_legend_assets


OUT_ROOT = OPK_ROOT / "out" / "original"
TOLERANCE = 0.001
ANGULAR_TOLERANCE = 0.05
ROW_STL_NAMES = {
    0: "r1",
    1: "r2",
    2: "r3",
    3: "thumb_r1",
    4: "thumb_r2",
}


def _variant_out_dir(variant):
    if variant not in {"high", "low"}:
        raise ValueError(f"Unknown variant: {variant}")
    return OUT_ROOT / variant


def reset_out_dir(variant):
    out_dir = _variant_out_dir(variant).resolve()
    out_root = OUT_ROOT.resolve()
    if out_dir != out_root and out_root not in out_dir.parents:
        raise RuntimeError(f"Refusing to clean output outside out/original: {out_dir}")
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    return out_dir


def export_key(out_dir, name, key):
    stl_path = out_dir / "stl" / f"{name}.stl"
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


def export_row_stls(out_dir, keys):
    grouped = {row_index: [] for row_index in ROW_STL_NAMES}
    for name, key in keys:
        row_index = int(name.split("_", 1)[0])
        if row_index not in grouped:
            raise ValueError(f"Missing row STL name for row index {row_index}: {name}")
        grouped[row_index].append((name, key))

    row_paths = []
    for row_index, row_name in ROW_STL_NAMES.items():
        row_keys = grouped[row_index]
        if row_keys:
            row_paths.append(export_compound(row_keys, out_dir / "row_stl" / f"{row_name}.stl"))
    return row_paths


def export_preview(out_dir, variant, keys):
    preview_dir = out_dir / "preview"
    preview_dir.mkdir(parents=True, exist_ok=True)
    compound = cq.Compound.makeCompound([key.val() for _, key in keys])
    preview = cq.Workplane("XY").add(compound)
    step_path = preview_dir / f"original_{variant}_set_preview.step"
    stl_path = preview_dir / f"original_{variant}_set_preview.stl"
    exporters.export(preview, str(step_path))
    exporters.export(
        preview,
        str(stl_path),
        tolerance=TOLERANCE,
        angularTolerance=ANGULAR_TOLERANCE,
    )
    return step_path, stl_path


def write_manifest(out_dir, variant, preview_step, preview_stl, stl_paths, row_stl_paths):
    manifest_path = out_dir / "manifest.txt"
    manifest_path.write_text(
        "\n".join(
            [
                f"variant={variant}",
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
    return manifest_path


def generate_variant(variant, assets=None):
    out_dir = reset_out_dir(variant)
    if assets is None:
        assets = ensure_original_legend_assets()
    keys = build_keys(original_rows(assets, variant))

    preview_step, preview_stl = export_preview(out_dir, variant, keys)
    stl_paths = [export_key(out_dir, name, key) for name, key in keys]
    row_stl_paths = export_row_stls(out_dir, keys)
    manifest_path = write_manifest(out_dir, variant, preview_step, preview_stl, stl_paths, row_stl_paths)

    print(preview_step)
    print(preview_stl)
    print(manifest_path)
    print(f"{variant} STL files: {len(stl_paths)}")
    print(f"{variant} row STL files: {len(row_stl_paths)}")
    return {
        "variant": variant,
        "preview_step": preview_step,
        "preview_stl": preview_stl,
        "manifest": manifest_path,
        "stl_paths": stl_paths,
        "row_stl_paths": row_stl_paths,
    }


def parse_args():
    parser = argparse.ArgumentParser(description="Generate original keycap High/Low STEP/STL outputs.")
    parser.add_argument(
        "--variant",
        choices=("high", "low", "both"),
        default="high",
        help="Original keycap variant to generate.",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    variants = ("high", "low") if args.variant == "both" else (args.variant,)
    assets = ensure_original_legend_assets()
    for variant in variants:
        generate_variant(variant, assets)


if __name__ == "__main__":
    main()
