
from .schemas import SessionCreate, SessionState
from .storage import new_session_id, session_workspace

_SESSIONS: dict[str, SessionState] = {}


def create_session(req: SessionCreate) -> SessionState:
    sid = new_session_id()
    session_workspace(sid)
    st = SessionState(
        session_id=sid,
        preferred_input_language=req.preferred_input_language,
        preferred_reply_language=req.preferred_reply_language,
        assistance_level=req.assistance_level,
        simple_mode=req.simple_mode,
    )
    _SESSIONS[sid] = st
    return st


def get_session(sid: str) -> SessionState:
    from .storage import _validate_id
    _validate_id(sid)
    if sid not in _SESSIONS:
        raise KeyError("session not found")
    return _SESSIONS[sid]


def update_session(sid: str, **kwargs) -> SessionState:
    st = get_session(sid)
    for k, v in kwargs.items():
        if v is not None and hasattr(st, k):
            setattr(st, k, v)
    return st


def reset_session_state(sid: str) -> SessionState:
    from .storage import reset_session
    reset_session(sid)
    st = get_session(sid)
    # reset to defaults-ish
    st.recent_tasks = []
    st.authorized_workspace = None
    return st


def list_sessions() -> list:
    return list(_SESSIONS.keys())
