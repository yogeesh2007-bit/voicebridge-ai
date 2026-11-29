import base64, os, io
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from pathlib import Path

from app.config import WORKSPACE_ROOT
from app.schemas import *
from app.sessions import create_session, get_session, update_session, reset_session_state
from app.storage import session_workspace, safe_join, list_files
from app.speech import transcribe, text_fallback, is_available
from app.intent import parse as parse_intent
from app.workflows import (create_task, get_task, cancel_task, select_document,
                           run_document_to_email, run_create_invoice, list_candidate_docs,
                           artifacts_for_task)

app = FastAPI(title="VoiceBridge AI", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True,
                   allow_methods=["*"], allow_headers=["*"])


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "voicebridge-ai", "whisper_available": is_available()}


@app.get("/api/capabilities")
def capabilities():
    return {
        "modes": ["server"],
        "languages_verified": [],
        "languages_experimental": ["en", "hi", "ta", "te", "bn", "mr", "kn"],
        "providers": {"asr": "faster-whisper (optional)", "tts": "browser/espeak (fallback)"},
        "key_free_startup": True,
        "whisper_available": is_available(),
    }


@app.post("/api/session/create", response_model=SessionState)
def session_create(req: SessionCreate):
    return create_session(req)


@app.get("/api/session/{sid}", response_model=SessionState)
def session_get(sid: str):
    try:
        return get_session(sid)
    except KeyError:
        raise HTTPException(404, "session not found")


@app.post("/api/session/{sid}/reset", response_model=SessionState)
def session_reset(sid: str):
    try:
        return reset_session_state(sid)
    except KeyError:
        raise HTTPException(404, "session not found")


@app.post("/api/session/{sid}/preferences", response_model=SessionState)
def session_prefs(sid: str, req: PreferenceUpdate):
    try:
        st = get_session(sid)
    except KeyError:
        raise HTTPException(404, "session not found")
    kwargs = {}
    if req.preferred_input_language is not None:
        kwargs["preferred_input_language"] = req.preferred_input_language
    if req.preferred_reply_language is not None:
        kwargs["preferred_reply_language"] = req.preferred_reply_language
    if req.assistance_level is not None:
        kwargs["assistance_level"] = req.assistance_level
    if req.simple_mode is not None:
        kwargs["simple_mode"] = req.simple_mode
    return update_session(sid, **kwargs)


@app.post("/api/audio/transcribe", response_model=TranscribeResponse)
def audio_transcribe(req: TranscribeRequest):
    try:
        get_session(req.session_id)
    except KeyError:
        raise HTTPException(404, "session not found")
    if req.text:
        t, lang, prov = text_fallback(req.text, req.language_hint)
        return TranscribeResponse(transcript=t, language=lang, provider=prov)
    if req.audio_base64:
        try:
            audio_bytes = base64.b64decode(req.audio_base64)
        except Exception:
            raise HTTPException(400, "bad audio")
        t, lang, prov = transcribe(audio_bytes, req.language_hint)
        if not t:
            # fallback: empty transcript
            pass
        return TranscribeResponse(transcript=t, language=lang, provider=prov)
    raise HTTPException(400, "no audio or text")


@app.post("/api/intent/parse", response_model=IntentResponse)
def intent_parse(req: IntentRequest):
    try:
        get_session(req.session_id)
    except KeyError:
        raise HTTPException(404, "session not found")
    return parse_intent(req.transcript, req.language)


@app.post("/api/task/create", response_model=TaskState)
def task_create(req: TaskCreate):
    try:
        get_session(req.session_id)
    except KeyError:
        raise HTTPException(404, "session not found")
    ts = create_task(req.session_id, req.intent, req.entities, req.outcome_text)
    # store outcome_text
    if req.outcome_text:
        ts.entities["outcome_text"] = req.outcome_text
    get_session(req.session_id).recent_tasks.append(ts.task_id)
    return ts


@app.get("/api/task/{tid}", response_model=TaskState)
def task_get(tid: str):
    try:
        return get_task(tid)
    except KeyError:
        raise HTTPException(404, "task not found")


@app.get("/api/task/{tid}/documents")
def task_documents(tid: str):
    ts = get_task(tid)
    return {"candidates": list_candidate_docs(ts.session_id)}


@app.post("/api/task/{tid}/select-document")
def task_select_document(tid: str, choice_index: int = None, filename: str = None):
    ts = get_task(tid)
    res = select_document(ts.session_id, ts, choice_index=choice_index, filename=filename)
    return res


@app.post("/api/task/{tid}/run")
def task_run(tid: str, payload: dict = None):
    ts = get_task(tid)
    payload = payload or {}
    if ts.workflow == "document_to_email":
        selection = payload.get("selection")
        res = run_document_to_email(ts.session_id, ts, selection)
        return res
    if ts.workflow == "create_invoice":
        # confirmation handling
        if payload.get("confirm") is True:
            ts.entities["_confirmed"] = True
        res = run_create_invoice(ts.session_id, ts)
        return res
    ts.status = "completed"
    ts.receipt = {"task_id": ts.task_id, "workflow": ts.workflow, "status": "completed"}
    return {"status": "completed"}


@app.post("/api/task/{tid}/confirm")
def task_confirm(tid: str, req: ConfirmRequest):
    ts = get_task(tid)
    if not req.approved:
        ts.status = "cancelled"
        return {"status": "cancelled"}
    # validate current arguments match stored
    if req.current_arguments and ts.entities:
        for k, v in req.current_arguments.items():
            if k in ts.entities and ts.entities[k] != v and k in ("company", "amount", "recipient"):
                ts.status = "cancelled"
                return {"status": "invalidated", "reason": "arguments changed"}
    ts.entities["_confirmed"] = True
    return {"status": "confirmed"}


@app.post("/api/task/{tid}/cancel")
def task_cancel(tid: str, req: CancelRequest):
    ts = cancel_task(tid)
    return {"status": ts.status}


@app.get("/api/task/{tid}/receipt")
def task_receipt(tid: str):
    ts = get_task(tid)
    if not ts.receipt:
        ts.receipt = {"task_id": ts.task_id, "workflow": ts.workflow, "status": ts.status}
    return ts.receipt


@app.get("/api/task/{tid}/artifacts")
def task_artifacts(tid: str):
    ts = get_task(tid)
    return {"artifacts": artifacts_for_task(ts.session_id, ts)}


@app.get("/api/artifact/{sid}/{path:path}")
def download_artifact(sid: str, path: str):
    ws = session_workspace(sid)
    target = safe_join(ws, path)
    if not target.exists():
        raise HTTPException(404, "not found")
    return FileResponse(str(target), filename=target.name)


@app.post("/api/upload/{sid}")
async def upload(sid: str, file: UploadFile = File(...)):
    try:
        get_session(sid)
    except KeyError:
        raise HTTPException(404, "session not found")
    ws = session_workspace(sid)
    up = ws / "uploads"
    up.mkdir(exist_ok=True)
    target = up / file.filename
    data = await file.read()
    target.write_bytes(data)
    return {"filename": file.filename, "size": len(data)}


@app.post("/api/reset-session-data/{sid}")
def reset_data(sid: str):
    try:
        st = reset_session_state(sid)
    except KeyError:
        raise HTTPException(404, "session not found")
    return {"status": "reset", "session_id": sid}
