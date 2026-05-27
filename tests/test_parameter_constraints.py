import math
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "work"))

import opk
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

        with self.assertRaisesRegex(ValueError, "baseOffset"):
            opk._normalize_stem_config(
                {
                    "baseOffset": 1.0,
                    "lowerExtension": 1.4,
                }
            )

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
                geometry = opk._resolve_stem_geometry(stem, dims["height"], dims["angle"])
                low_side_depth = (
                    geometry["innerTopZ"]
                    - geometry["stemTiltAllowance"]
                    - geometry["stemFloor"]
                )

                self.assertGreaterEqual(geometry["requiredSocketDepth"], 4.2 - 1e-9)
                self.assertGreaterEqual(low_side_depth, geometry["requiredSocketDepth"] - 1e-9)
                self.assertLess(geometry["innerTopZ"], dims["height"])

    def test_inner_top_rib_height_is_clamped_to_available_space(self):
        cherry_r1 = PROFILE_PRESETS["cherry_r1"]
        stem_config = dict(cherry_r1["stemConfig"])
        stem_config["ribHeight"] = 10.0
        stem = opk._normalize_stem_config(stem_config)
        geometry = opk._resolve_stem_geometry(stem, cherry_r1["height"], cherry_r1["angle"])

        self.assertGreater(geometry["maxRibHeight"], 0)
        self.assertTrue(math.isclose(geometry["resolvedRibHeight"], geometry["maxRibHeight"]))

        cherry_r4 = PROFILE_PRESETS["cherry_r4"]
        stem = opk._normalize_stem_config(cherry_r4["stemConfig"])
        geometry = opk._resolve_stem_geometry(stem, cherry_r4["height"], cherry_r4["angle"])
        self.assertEqual(geometry["resolvedRibHeight"], 0)


if __name__ == "__main__":
    unittest.main()
