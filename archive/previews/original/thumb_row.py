from pathlib import Path
import sys


PREVIEW_DIR = Path(__file__).resolve().parent
PREVIEWS_DIR = PREVIEW_DIR.parent
WORK_DIR = PREVIEWS_DIR.parent
OPK_ROOT = WORK_DIR.parent
sys.path.insert(0, str(PREVIEWS_DIR))
sys.path.insert(0, str(WORK_DIR))
sys.path.insert(0, str(OPK_ROOT))

from preview_helpers import show_key_variants


show_key_variants(
    [
        {"name": "original_thumb_1u", "preset": "original_thumb", "unitX": 1.0},
        {"name": "original_thumb_1_25u", "preset": "original_thumb", "unitX": 1.25},
        {"name": "original_thumb_2_25u", "preset": "original_thumb", "unitX": 2.25},
    ],
    globals().get("show_object"),
)
