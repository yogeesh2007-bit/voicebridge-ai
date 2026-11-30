"""Optional provider proxy; no speech dependencies are imported by the main app."""
import json
import os
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from fastapi import APIRouter, HTTPException
from fastapi import Request as WebRequest
from starlette.concurrency import run_in_threadpool

router = APIRouter()
URL = os.environ.get('VOICEBRIDGE_SPEECH_URL', 'http://host.docker.internal:8001').rstrip('/')


@router.get('/api/speech/status')
def status():
    try:
        with urlopen(URL + '/status', timeout=2) as response:
            return json.load(response)
    except (OSError, ValueError):
        return {'available': False, 'provider': 'faster-whisper', 'message': 'Optional recorded-audio provider unavailable. Browser speech and typing still work.'}


@router.post('/api/speech/transcribe')
async def transcribe(request: WebRequest, language: str = 'en'):
    if language not in ('en', 'hi', 'ta'):
        raise HTTPException(422, 'Choose English, Hindi or Tamil.')
    data = bytearray()
    async for chunk in request.stream():
        data.extend(chunk)
        if len(data) > 20*1024*1024:
            raise HTTPException(413, 'Audio must be at most 20 MB.')
    if not data:
        raise HTTPException(422, 'Select or record audio first.')
    return await run_in_threadpool(forward, bytes(data), language)


def forward(audio, language):
    call = Request(URL + '/transcribe?language=' + language, data=audio, headers={'Content-Type': 'application/octet-stream'})
    try:
        with urlopen(call, timeout=120) as response:
            return json.load(response)
    except HTTPError as error:
        try:
            detail = json.loads(error.read()).get('detail', 'Recorded transcription failed.')
        except ValueError:
            detail = 'Recorded transcription failed.'
        raise HTTPException(error.code if error.code in (413,422,429,503) else 502, detail) from error
    except (OSError, ValueError) as error:
        raise HTTPException(503, 'Recorded-audio provider unavailable or timed out. Your document is unchanged; use browser speech or typing.') from error
