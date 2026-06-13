from pathlib import Path
import sys


WORK_DIR = Path(__file__).resolve().parent
OPK_ROOT = WORK_DIR.parent
for path in (WORK_DIR, OPK_ROOT):
    sys.path.insert(0, str(path))

from layout import show_preview


show_preview("high", globals().get("show_object"))
