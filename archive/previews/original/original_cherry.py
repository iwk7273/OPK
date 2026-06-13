from pathlib import Path
import sys


PREVIEW_DIR = Path(__file__).resolve().parent
PREVIEWS_DIR = PREVIEW_DIR.parent
WORK_DIR = PREVIEWS_DIR.parent
OPK_ROOT = WORK_DIR.parent
sys.path.insert(0, str(PREVIEWS_DIR))
sys.path.insert(0, str(WORK_DIR))
sys.path.insert(0, str(OPK_ROOT))

from original_cherry import show_preview


show_preview(globals().get("show_object"))
