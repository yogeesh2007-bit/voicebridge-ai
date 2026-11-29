"""VoiceBridge AI - FastAPI backend (planning skeleton).

Recovered endpoint names from the plan: /api/health and /api/capabilities.
This is a starting skeleton, not a completed implementation.
"""
from fastapi import FastAPI

app = FastAPI(title="VoiceBridge AI", version="0.0.0")


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok", "service": "voicebridge-ai"}


@app.get("/api/capabilities")
def capabilities() -> dict:
    return {
        "modes": ["server"],
        "languages_verified": [],
        "languages_experimental": ["en", "hi", "ta"],
        "providers": {
            "asr": "faster-whisper (planned, not installed)",
            "tts": "espeak-ng (planned fallback)",
        },
        "key_free_startup": True,
    }
