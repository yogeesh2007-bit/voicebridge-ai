"""Optional local recorded-audio transcription. Never downloads weights during startup."""
import importlib.util
import os
from io import BytesIO
from pathlib import Path
from threading import Lock
from time import monotonic

from fastapi import FastAPI, HTTPException, Request

app = FastAPI(title='VoiceBridge optional recorded speech')
MODEL_PATH = Path(os.environ.get('VOICEBRIDGE_WHISPER_MODEL', '/models/base'))
LOCK = Lock()
MODEL = None
MAX_BYTES = 20 * 1024 * 1024


@app.get('/status')
def status():
    installed = importlib.util.find_spec('faster_whisper') is not None
    ready = installed and (MODEL_PATH / 'model.bin').is_file()
    return {'available': ready, 'provider': 'faster-whisper', 'model': 'base',
            'message': 'Recorded-audio provider ready.' if ready else 'Optional Faster Whisper package or base weights missing. Browser speech and typed editing remain available.'}


@app.post('/transcribe')
async def transcribe(request: Request, language: str = 'en'):
    if language not in ('en', 'hi', 'ta'):
        raise HTTPException(422, 'Choose English, Hindi or Tamil.')
    if not status()['available']:
        raise HTTPException(503, status()['message'])
    audio = bytearray()
    async for chunk in request.stream():
        audio.extend(chunk)
        if len(audio) > MAX_BYTES:
            raise HTTPException(413, 'Audio must be at most 20 MB.')
    if not audio:
        raise HTTPException(422, 'Provide a nonempty audio recording.')
    # CPU work stays off the async server loop; one inference at a time.
    from starlette.concurrency import run_in_threadpool
    return await run_in_threadpool(transcribe_bytes, bytes(audio), language)


def transcribe_bytes(audio, language):
    global MODEL
    if not LOCK.acquire(blocking=False):
        raise HTTPException(429, 'Recorded speech provider is busy. Retry shortly.')
    start = monotonic()
    try:
        from faster_whisper import WhisperModel
        if MODEL is None:
            MODEL = WhisperModel(str(MODEL_PATH), device='cpu', compute_type='int8', cpu_threads=4, local_files_only=True)
        segments, info = MODEL.transcribe(BytesIO(audio), language=language, beam_size=5, vad_filter=False, condition_on_previous_text=False)
        if info.duration > 300:
            raise HTTPException(413, 'Recording must be at most five minutes.')
        text = ' '.join(segment.text.strip() for segment in segments).strip()
        if not text:
            raise HTTPException(422, 'No speech was transcribed. Check the recording and selected language.')
        return {'text': text, 'language': info.language, 'duration_seconds': round(info.duration, 3),
                'elapsed_seconds': round(monotonic() - start, 3), 'provider': 'faster-whisper', 'model': 'base'}
    except HTTPException:
        raise
    except Exception as error:
        raise HTTPException(422, 'Could not decode or transcribe this recording. Try WAV/WebM/MP4 audio or browser dictation.') from error
    finally:
        LOCK.release()
