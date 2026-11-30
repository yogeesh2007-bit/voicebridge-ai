import os
import re
import shutil
import uuid
from pathlib import Path

from .config import WORKSPACE_ROOT

_ID_RE = re.compile(r"^[A-Za-z0-9_-]{1,64}$")

def _validate_id(value: str) -> str:
    if not _ID_RE.match(value or ""):
        raise ValueError("invalid id")
    return value

def new_session_id() -> str:
    return "sess_" + uuid.uuid4().hex[:12]

def new_task_id() -> str:
    return "task_" + uuid.uuid4().hex[:12]

def new_artifact_id() -> str:
    return "art_" + uuid.uuid4().hex[:12]

def session_workspace(session_id: str) -> Path:
    sid = _validate_id(session_id)
    p = WORKSPACE_ROOT / sid
    p.mkdir(parents=True, exist_ok=True)
    (p / "uploads").mkdir(exist_ok=True)
    (p / "outputs").mkdir(exist_ok=True)
    (p / "samples").mkdir(exist_ok=True)
    return p

def reset_session(session_id: str) -> None:
    sid = _validate_id(session_id)
    p = WORKSPACE_ROOT / sid
    if p.exists():
        shutil.rmtree(p)
    session_workspace(sid)

def safe_join(base: Path, relative: str) -> Path:
    base = base.resolve()
    # reject absolute / traversal
    if os.path.isabs(relative):
        raise ValueError("absolute path not allowed")
    target = (base / relative).resolve()
    try:
        target.relative_to(base)
    except ValueError:
        raise ValueError("Path outside authorized workspace")
    return target

def sanitize_filename(name: str) -> str:
    name = os.path.basename(name or "")
    name = re.sub(r"[^A-Za-z0-9._-]", "_", name)
    if name in ("", ".", "..") or name.startswith("."):
        raise ValueError("invalid filename")
    return name

def list_files(directory: Path) -> list:
    if not directory.exists():
        return []
    return [f.name for f in directory.iterdir() if f.is_file()]
