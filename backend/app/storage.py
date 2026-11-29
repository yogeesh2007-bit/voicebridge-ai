import shutil
import uuid
from pathlib import Path

from .config import WORKSPACE_ROOT


def new_session_id() -> str:
    return "sess_" + uuid.uuid4().hex[:12]


def new_task_id() -> str:
    return "task_" + uuid.uuid4().hex[:12]


def new_artifact_id() -> str:
    return "art_" + uuid.uuid4().hex[:12]


def session_workspace(session_id: str) -> Path:
    p = WORKSPACE_ROOT / session_id
    p.mkdir(parents=True, exist_ok=True)
    (p / "uploads").mkdir(exist_ok=True)
    (p / "outputs").mkdir(exist_ok=True)
    (p / "samples").mkdir(exist_ok=True)
    return p


def reset_session(session_id: str) -> None:
    p = WORKSPACE_ROOT / session_id
    if p.exists():
        shutil.rmtree(p)
    session_workspace(session_id)


def safe_join(base: Path, relative: str) -> Path:
    # Prevent path traversal
    target = (base / relative).resolve()
    if not str(target).startswith(str(base.resolve())):
        raise ValueError("Path outside authorized workspace")
    return target


def list_files(directory: Path) -> list:
    if not directory.exists():
        return []
    return [f.name for f in directory.iterdir() if f.is_file()]
