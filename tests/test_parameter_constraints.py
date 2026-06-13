import math
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "work"))

import opk
from generate import build_row_stl_groups
from layout import KEY_GAP, build_keys, original_rows
from profile_presets import PROFILE_PRESETS


class ParameterConstraintTests(unittest.TestCase):
    def test_default_keycap_still_generates(self):
        cap = opk.keycap()
        bb = cap.val().BoundingBox()
        self.assertGreater(bb.xlen, 0)
        self.assertGreater(bb.ylen, 0)
        self.assertGreater(bb.zlen, 0)

    def test_top_config_rejects_invalid_values(self):
        with self.assertRaisesRegex(ValueError, "topConfig.surface"):
            opk._normalize_top_config({"surface": "cone"}, 1.0, False)

        with self.assertRaisesRegex(ValueError, "topConfig.outerLimit"):
            opk._normalize_top_config({"outerLimit": "yes"}, 1.0, False)

        with self.assertRaisesRegex(ValueError, "topConfig.depth"):
            opk._normalize_top_config({"depth": -0.1}, 1.0, False)

        with self.assertRaisesRegex(ValueError, "topConfig.wallCurve"):
            opk._normalize_top_config({"wallCurve": -0.1}, 1.0, False)

        with self.assertRaisesRegex(ValueError, "topConfig.roofThickness"):
            opk._normalize_top_config({"roofThickness": 0}, 1.0, False)

    def test_keycap_dimensions_reject_shell_breaking_values(self):
        top_config = opk._normalize_top_config(None, 2.8, False)

        with self.assertRaisesRegex(ValueError, "unitX"):
            opk._resolve_keycap_dimensions(
                unitX=0,
                unitY=1,
                base=18.2,
                top=13.2,
                topX=None,
                topY=None,
                curv=1.7,
                bFillet=0.5,
                tFillet=5,
                height=13,
                angle=7,
                thickness=1.5,
                topConfig=top_config,
            )

        with self.assertRaisesRegex(ValueError, "inner middle width"):
            opk._resolve_keycap_dimensions(
                unitX=1,
                unitY=1,
                base=18.2,
                top=13.2,
                topX=None,
                topY=None,
                curv=1.7,
                bFillet=0.5,
                tFillet=5,
                height=13,
                angle=7,
                thickness=6.2,
                topConfig=top_config,
            )

        with self.assertRaisesRegex(ValueError, "tFillet"):
            opk._resolve_keycap_dimensions(
                unitX=1,
                unitY=1,
                base=18.2,
                top=13.2,
                topX=None,
                topY=None,
                curv=1.7,
                bFillet=0.5,
                tFillet=0.3,
                height=13,
                angle=7,
                thickness=1.5,
                topConfig=top_config,
            )

    def test_stem_config_rejects_socket_breaking_values(self):
        with self.assertRaisesRegex(ValueError, "cutDepth"):
            opk._normalize_stem_config(
                {
                    "switchStemLength": 3.7,
                    "socketClearance": 0.5,
                    "cutDepth": 4.0,
                }
            )

        with self.assertRaisesRegex(ValueError, "crossLength"):
            opk._normalize_stem_config(
                {
                    "crossLength": 1.2,
                    "crossHorizontalWidth": 1.3,
                }
            )

        stem = opk._normalize_stem_config(
            {
                "baseOffset": 1.4,
                "lowerExtension": 1.9,
                "switchStemLength": 3.3,
                "socketClearance": 0.4,
                "cutDepth": 3.7,
            }
        )
        geometry = opk._resolve_stem_geometry(stem, height=6.1, angle=0)
        self.assertTrue(math.isclose(geometry["stemFloor"], -0.5, abs_tol=1e-9))

    def test_stem_geometry_rejects_caps_too_low_for_socket(self):
        stem = opk._normalize_stem_config(
            {
                "baseOffset": 1.4,
                "lowerExtension": 1.4,
                "switchStemLength": 3.7,
                "socketClearance": 0.5,
                "cutDepth": 4.6,
            }
        )

        with self.assertRaisesRegex(ValueError, "too low"):
            opk._resolve_stem_geometry(stem, height=4.2, angle=0)

    def test_profile_presets_preserve_required_socket_depth(self):
        for name, preset in PROFILE_PRESETS.items():
            with self.subTest(profile=name):
                top_config = opk._normalize_top_config(preset["topConfig"], preset["depth"], False)
                dims = opk._resolve_keycap_dimensions(
                    unitX=1,
                    unitY=1,
                    base=preset["base"],
                    top=preset["top"],
                    topX=preset.get("topX"),
                    topY=preset.get("topY"),
                    curv=preset["curv"],
                    bFillet=preset["bFillet"],
                    tFillet=preset["tFillet"],
                    height=preset["height"],
                    angle=preset["angle"],
                    thickness=preset["thickness"],
                    topConfig=top_config,
                )
                stem = opk._normalize_stem_config(preset["stemConfig"])
                geometry = opk._resolve_stem_geometry(stem, dims["height"], dims["angle"], top_config)
                low_side_depth = (
                    geometry["innerTopZ"]
                    - geometry["stemTiltAllowance"]
                    - geometry["stemFloor"]
                )

                minimum_socket_depth = 3.7 if name.startswith("original_low_") else 4.2
                self.assertGreaterEqual(
                    geometry["requiredSocketDepth"],
                    minimum_socket_depth - 1e-9,
                )
                self.assertGreaterEqual(low_side_depth, geometry["requiredSocketDepth"] - 1e-9)
                self.assertLess(geometry["innerTopZ"], dims["height"])
                if geometry["targetRoofThickness"] is not None:
                    self.assertTrue(
                        math.isclose(
                            geometry["actualRoofThickness"],
                            geometry["targetRoofThickness"],
                            abs_tol=1e-9,
                        )
                    )

    def test_original_profile_roof_thickness_is_3_0mm(self):
        profile_names = [f"original_high_r{row}" for row in range(1, 5)]
        profile_names.append("original_high_thumb")
        for name in profile_names:
            with self.subTest(profile=name):
                preset = PROFILE_PRESETS[name]
                top_config = opk._normalize_top_config(preset["topConfig"], preset["depth"], False)
                stem = opk._normalize_stem_config(preset["stemConfig"])
                geometry = opk._resolve_stem_geometry(
                    stem,
                    preset["height"],
                    preset["angle"],
                    top_config,
                )

                self.assertTrue(
                    math.isclose(geometry["actualRoofThickness"], 3.0, abs_tol=1e-9)
                )

    def test_original_high_thumb_units_generate(self):
        preset = PROFILE_PRESETS["original_high_thumb"]
        for unit_x in (1.0, 1.25, 2.25):
            with self.subTest(unit_x=unit_x):
                cap = opk.keycap(unitX=unit_x, legend="", **preset)
                bb = cap.val().BoundingBox()
                self.assertGreater(bb.xlen, 0)
                self.assertGreater(bb.ylen, 0)
                self.assertGreater(bb.zlen, 0)

    def test_original_profiles_disable_stem_ribs(self):
        profile_names = [f"original_high_r{row}" for row in range(1, 5)]
        profile_names.append("original_high_thumb")
        for name in profile_names:
            with self.subTest(profile=name):
                self.assertEqual(PROFILE_PRESETS[name]["stemConfig"]["ribWidth"], 0)

    def test_original_profiles_use_tighter_stem_socket(self):
        profile_names = [f"original_high_r{row}" for row in range(1, 5)]
        profile_names.append("original_high_thumb")
        for name in profile_names:
            with self.subTest(profile=name):
                stem_config = PROFILE_PRESETS[name]["stemConfig"]
                self.assertEqual(stem_config["crossLength"], 4.10)
                self.assertEqual(stem_config["crossHorizontalWidth"], 1.20)
                self.assertEqual(stem_config["crossVerticalWidth"], 1.10)
                self.assertEqual(stem_config["chamfer"], 0.04)

    def test_original_layout_has_no_center_spacers(self):
        assets = {char: "" for char in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"}
        assets.update(
            {
                "logo": "",
                "minus_equal_pair": "",
                "quote_pair": "",
                "diamond": "",
                "comma_pair": "",
                "dot_pair": "",
                "slash_pair": "",
                "option": "",
                "command": "",
                "backspace": "",
                "control": "",
            }
        )
        for row in original_rows(assets):
            with self.subTest(profile=row["profile"]):
                self.assertFalse(any(item.get("spacer") for item in row["items"]))

    def test_original_logo_key_uses_thumb_profile_at_thumb_left_edge(self):
        assets = {char: "" for char in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"}
        assets.update(
            {
                "logo": "",
                "minus_equal_pair": "",
                "quote_pair": "",
                "diamond": "",
                "comma_pair": "",
                "dot_pair": "",
                "slash_pair": "",
                "option": "",
                "command": "",
                "backspace": "",
                "control": "",
            }
        )

        rows = original_rows(assets)
        self.assertNotIn("logo", [item["name"] for item in rows[0]["items"]])
        self.assertEqual("thumb", rows[3]["profile"])
        self.assertEqual("original_high_thumb", rows[3]["preset"])
        self.assertEqual("logo", rows[3]["items"][0]["name"])

    def test_original_layout_uses_standard_gap_between_adjacent_keys(self):
        rows = [
            {
                "preset": "original_high_r1",
                "offsetX": 0,
                "items": [
                    {"name": "left", "legend": "", "unitX": 1.0},
                    {"name": "right", "legend": "", "unitX": 1.0},
                ],
            }
        ]

        keys = build_keys(rows)
        left_bb = keys[0][1].val().BoundingBox()
        right_bb = keys[1][1].val().BoundingBox()
        gap = right_bb.xmin - left_bb.xmax

        self.assertTrue(math.isclose(gap, KEY_GAP, abs_tol=0.05))

    def test_original_row_stl_exports_mouse_buttons_together(self):
        keys = [
            ("02_00_Z", object()),
            ("02_01_X", object()),
            ("02_05_diamond_left", object()),
            ("02_06_diamond_right", object()),
            ("02_07_N", object()),
            ("02_08_M", object()),
        ]

        groups = dict(build_row_stl_groups(keys))

        self.assertIn("r3", groups)
        self.assertIn("mouse", groups)
        self.assertNotIn("mouse_left", groups)
        self.assertNotIn("mouse_right", groups)
        self.assertNotIn("02_05_diamond_left", [name for name, _ in groups["r3"]])
        self.assertNotIn("02_06_diamond_right", [name for name, _ in groups["r3"]])
        self.assertEqual(
            ["02_05_diamond_left", "02_06_diamond_right"],
            [name for name, _ in groups["mouse"]],
        )

    def test_original_low_profiles_use_3_7mm_socket_depth(self):
        profile_names = [f"original_low_r{row}" for row in range(1, 5)]
        profile_names.append("original_low_thumb")
        for name in profile_names:
            with self.subTest(profile=name):
                stem_config = PROFILE_PRESETS[name]["stemConfig"]
                self.assertEqual(stem_config["switchStemLength"], 3.3)
                self.assertEqual(stem_config["socketClearance"], 0.4)
                self.assertEqual(stem_config["cutDepth"], 3.7)
                self.assertTrue(
                    math.isclose(
                        stem_config["baseOffset"] - stem_config["lowerExtension"],
                        -0.5,
                        abs_tol=1e-9,
                    )
                )
                self.assertTrue(
                    math.isclose(
                        stem_config["switchStemLength"]
                        + stem_config["baseOffset"]
                        - stem_config["lowerExtension"],
                        2.8,
                        abs_tol=1e-9,
                    )
                )
                self.assertEqual(stem_config["crossLength"], 4.10)
                self.assertEqual(stem_config["crossHorizontalWidth"], 1.20)
                self.assertEqual(stem_config["crossVerticalWidth"], 1.10)
                self.assertEqual(stem_config["chamfer"], 0)

    def test_inner_top_rib_height_is_clamped_to_available_space(self):
        high_r1 = PROFILE_PRESETS["original_high_r1"]
        stem_config = dict(high_r1["stemConfig"])
        stem_config["ribHeight"] = 10.0
        stem = opk._normalize_stem_config(stem_config)
        top_config = opk._normalize_top_config(high_r1["topConfig"], high_r1["depth"], False)
        geometry = opk._resolve_stem_geometry(
            stem,
            high_r1["height"],
            high_r1["angle"],
            top_config,
        )

        self.assertGreater(geometry["maxRibHeight"], 0)
        self.assertTrue(math.isclose(geometry["resolvedRibHeight"], geometry["maxRibHeight"]))

        stem = opk._normalize_stem_config(
            {
                "baseOffset": 1.4,
                "lowerExtension": 1.4,
                "ribReference": "inner_top",
            }
        )
        geometry = opk._resolve_stem_geometry(stem, height=4.21, angle=0)
        self.assertEqual(geometry["resolvedRibHeight"], 0)


if __name__ == "__main__":
    unittest.main()
