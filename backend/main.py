import base64
import re
from hashlib import sha256
from urllib.parse import quote
from uuid import uuid4

from app.intent import parse as parse_intent
from app.schemas import *
from app.sessions import (
    create_session,
    get_session,
    reset_session_state,
    update_session,
)
from app.speech import is_available, text_fallback, transcribe
from app.storage import safe_join, session_workspace
from app.workflows import (
    artifacts_for_task,
    cancel_task,
    create_task,
    get_task_checked,
    list_candidate_docs,
    run_create_invoice,
    run_document_to_email,
    select_document,
)
from billing import Bill, calculate_bill, export_body
from documents import export_document, validate_output
from drafting import (
    GenerateRequest,
    ModelBusy,
    ModelInputError,
    ModelUnavailable,
    ReviseRequest,
    model_status,
    propose,
)
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, Response
from intents import IntentRequest as FriendIntentRequest
from intents import route_intent
from speech_proxy import router as speech_router
from workflow import RESUMES, conversion_available, prepare_draft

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
    except (KeyError, ValueError):
        raise HTTPException(404, "session not found")


@app.post("/api/session/{sid}/reset", response_model=SessionState)
def session_reset(sid: str):
    try:
        return reset_session_state(sid)
    except (KeyError, ValueError):
        raise HTTPException(404, "session not found")


@app.post("/api/session/{sid}/preferences", response_model=SessionState)
def session_prefs(sid: str, req: PreferenceUpdate):
    try:
        get_session(sid)
    except (KeyError, ValueError):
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
    except (KeyError, ValueError):
        raise HTTPException(404, "session not found")
    if req.text:
        t, lang, prov = text_fallback(req.text, req.language_hint)
        return TranscribeResponse(transcript=t, language=lang, provider=prov)
    if req.audio_base64:
        try:
            audio_bytes = base64.b64decode(req.audio_base64)
        except (ValueError, RuntimeError):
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
    except (KeyError, ValueError):
        raise HTTPException(404, "session not found")
    return parse_intent(req.transcript, req.language)


@app.post("/api/task/create", response_model=TaskState)
def task_create(req: TaskCreate):
    try:
        get_session(req.session_id)
    except (KeyError, ValueError):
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
        return get_task_checked(tid)
    except (KeyError, ValueError):
        raise HTTPException(404, "task not found")


@app.get("/api/task/{tid}/documents")
def task_documents(tid: str):
    ts = get_task_checked(tid)
    return {"candidates": list_candidate_docs(ts.session_id)}


@app.post("/api/task/{tid}/select-document")
def task_select_document(tid: str, choice_index: int | None = None, filename: str | None = None):
    ts = get_task_checked(tid)
    res = select_document(ts.session_id, ts, choice_index=choice_index, filename=filename)
    return res


@app.post("/api/task/{tid}/run")
def task_run(tid: str, payload: dict | None = None):
    ts = get_task_checked(tid)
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
    ts = get_task_checked(tid)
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
    try:
        ts = cancel_task(tid)
    except (KeyError, ValueError):
        raise HTTPException(404, "task not found")
    return {"status": ts.status}


@app.get("/api/task/{tid}/receipt")
def task_receipt(tid: str):
    ts = get_task_checked(tid)
    if not ts.receipt:
        ts.receipt = {"task_id": ts.task_id, "workflow": ts.workflow, "status": ts.status}
    return ts.receipt


@app.get("/api/task/{tid}/artifacts")
def task_artifacts(tid: str):
    ts = get_task_checked(tid)
    return {"artifacts": artifacts_for_task(ts.session_id, ts)}


@app.get("/api/artifact/{sid}/{path:path}")
def download_artifact(sid: str, path: str):
    try:
        from app.storage import _validate_id
        _validate_id(sid)
        get_session(sid)
    except (KeyError, ValueError):
        raise HTTPException(404, "not found")
    if not path.startswith("outputs/"):
        raise HTTPException(403, "access denied")
    ws = session_workspace(sid)
    try:
        target = safe_join(ws, path)
    except ValueError:
        raise HTTPException(403, "access denied")
    if not target.exists() or not target.is_file():
        raise HTTPException(404, "not found")
    return FileResponse(str(target), filename=target.name)


@app.post("/api/upload/{sid}")
async def upload(sid: str, file: UploadFile = File(...)):  # noqa: B008
    try:
        get_session(sid)
    except (KeyError, ValueError):
        raise HTTPException(404, "session not found")
    ws = session_workspace(sid)
    from app.storage import sanitize_filename
    try:
        safe_name = sanitize_filename(file.filename)
    except ValueError:
        raise HTTPException(400, "invalid filename")
    up = ws / "uploads"
    up.mkdir(exist_ok=True)
    data = await file.read()
    from app.config import MAX_UPLOAD_MB
    if len(data) > MAX_UPLOAD_MB * 1024 * 1024:
        raise HTTPException(413, "file too large")
    target = up / safe_name
    target.write_bytes(data)
    return {"filename": safe_name, "size": len(data)}


@app.post("/api/reset-session-data/{sid}")
def reset_data(sid: str):
    try:
        reset_session_state(sid)
    except (KeyError, ValueError):
        raise HTTPException(404, "session not found")
    return {"status": "reset", "session_id": sid}


from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class DraftRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    resume_id: str = Field(max_length=32)
    company: str = Field(min_length=1, max_length=100)

    @field_validator("company")
    @classmethod
    def printable_company(cls, value: str) -> str:
        if not value.isprintable() or not any(character.isalnum() for character in value):
            raise ValueError("Enter a printable company name")
        return value


@app.post("/api/drafts")
def create_draft(request: DraftRequest):
    if request.resume_id not in RESUMES:
        raise HTTPException(400, "Choose one of the listed resumes.")
    if not conversion_available():
        raise HTTPException(503, "PDF conversion requires LibreOffice and pdftotext.")
    try:
        return prepare_draft(request.resume_id, request.company)
    except (OSError, Exception, ValueError) as error:
        raise HTTPException(502, "Could not convert and verify the selected resume.") from error


class DocumentRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra='forbid')
    title: str = Field(min_length=1, max_length=180)
    body: str = Field(min_length=1, max_length=50000)
    format: Literal['docx', 'pdf']
    bill: Bill | None = None

    @field_validator('title', 'body')
    @classmethod
    def valid_xml_text(cls, value: str) -> str:
        if any(ord(c) < 32 and c not in '\n\r\t' or 0xD800 <= ord(c) <= 0xDFFF or ord(c) in (0xFFFE, 0xFFFF) for c in value):
            raise ValueError('Unsupported control character')
        return value


@app.post('/api/documents/export')
def document_export(request: DocumentRequest):
    if request.format == 'pdf' and not conversion_available():
        raise HTTPException(503, 'PDF export requires LibreOffice and pdftotext.')
    try:
        content = export_body(request.body, request.bill)
        result = export_document(request.title, content, request.format)
        validate_output(result, request.title, content, request.format)
    except (OSError, Exception, ValueError) as error:
        raise HTTPException(502, 'Document export failed. Your editable document is still available.') from error
    mime = 'application/pdf' if request.format == 'pdf' else 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
    filename = (re.sub(r'[^\w -]', '', request.title).strip() or 'document') + '.' + request.format
    return Response(result, media_type=mime, headers={'Content-Disposition': f"attachment; filename=\"document.{request.format}\"; filename*=UTF-8''{quote(filename)}", 'X-VoiceBridge-Validated': 'true', 'X-VoiceBridge-SHA256': sha256(result).hexdigest(), 'X-VoiceBridge-Request-ID': str(uuid4())})


@app.get('/api/assistant/status')
def assistant_status():
    return model_status()


def assistant_proposal(mode, request):
    try:
        result = propose(mode, request)
        result['action_receipt'] = {'request_id': str(uuid4()), 'action': mode, 'result': result['kind']}
        return result
    except ModelInputError as error:
        raise HTTPException(422, str(error)) from error
    except ModelBusy as error:
        raise HTTPException(429, str(error)) from error
    except ModelUnavailable as error:
        raise HTTPException(503, str(error)) from error
    except ValueError as error:
        raise HTTPException(502, str(error)) from error


@app.post('/api/assistant/generate')
def generate_document(request: GenerateRequest):
    return assistant_proposal('generate', request)


@app.post('/api/assistant/revise')
def revise_document(request: ReviseRequest):
    return assistant_proposal('revise', request)


@app.post('/api/bills/calculate')
def bill_calculation(bill: Bill):
    return {'bill': bill.model_dump(), **calculate_bill(bill)}


app.include_router(speech_router)


@app.post('/api/assistant/intent')
def interpret_intent(request: FriendIntentRequest):
    try:
        result = route_intent(request)
        result['request_id'] = str(uuid4())
        return result
    except ModelBusy as error:
        raise HTTPException(429, str(error)) from error
    except ModelUnavailable as error:
        raise HTTPException(503, str(error)) from error
    except ModelInputError as error:
        raise HTTPException(422, str(error)) from error
    except ValueError as error:
        raise HTTPException(502, str(error)) from error
