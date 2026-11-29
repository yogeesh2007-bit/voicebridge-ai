import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = BASE_DIR / "workspaces"
WORKSPACE_ROOT.mkdir(parents=True, exist_ok=True)
MAX_UPLOAD_MB = int(os.getenv("VB_MAX_UPLOAD_MB", "10"))
# Optional providers; never mandatory
WHISPER_MODEL = os.getenv("VB_WHISPER_MODEL", "small")
WHISPER_DEVICE = os.getenv("VB_WHISPER_DEVICE", "cpu")
INDIC_TRANS2_ENABLED = os.getenv("VB_INDIC_TRANS2", "0") == "1"
