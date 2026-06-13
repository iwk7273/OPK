from pathlib import Path
import sys


ORIGINAL_DIR = Path(__file__).resolve().parent
WORK_DIR = ORIGINAL_DIR.parent
OPK_ROOT = WORK_DIR.parent
for path in (ORIGINAL_DIR, WORK_DIR, OPK_ROOT):
    sys.path.insert(0, str(path))

from layout import show_preview


show_preview("high", globals().get("show_object"))
