import os
import tempfile

from .config import WHISPER_DEVICE, WHISPER_MODEL
from .schemas import LanguageCode

# Optional Faster Whisper
try:
    from faster_whisper import WhisperModel  # type: ignore
    _FW_AVAILABLE = True
except (ImportError, RuntimeError, OSError):
    _FW_AVAILABLE = False

_MODEL = None


def _get_model():
    global _MODEL
    if not _FW_AVAILABLE:
        return None
    if _MODEL is None:
        try:
            _MODEL = WhisperModel(WHISPER_MODEL, device=WHISPER_DEVICE, compute_type="int8")
        except (ImportError, RuntimeError, OSError):
            _MODEL = None
    return _MODEL


LANG_MAP = {
    "en": LanguageCode.EN, "hi": LanguageCode.HI, "ta": LanguageCode.TA,
    "te": LanguageCode.TE, "bn": LanguageCode.BN, "mr": LanguageCode.MR,
    "kn": LanguageCode.KN,
}


def transcribe(audio_bytes: bytes, hint: LanguageCode = None) -> tuple[str, LanguageCode, str]:
    """Returns (transcript, language, provider). Falls back to text-only if no model."""
    model = _get_model()
    if model is None or not audio_bytes:
        return ("", LanguageCode.EN, "none (model unavailable)")
    try:
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            f.write(audio_bytes)
            path = f.name
        segments, info = model.transcribe(path, beam_size=1)
        text = " ".join(s.text.strip() for s in segments).strip()
        lang = LANG_MAP.get(info.language, LanguageCode.EN)
        if hint and hint != LanguageCode.EN:
            lang = hint
        os.unlink(path)
        return (text, lang, "faster-whisper")
    except (RuntimeError, OSError, ValueError) as e:
        return ("", LanguageCode.EN, f"error: {e}")


def text_fallback(text: str, hint: LanguageCode = None) -> tuple[str, LanguageCode, str]:
    return (text, hint or LanguageCode.EN, "text-input")


def is_available() -> bool:
    return _FW_AVAILABLE and _get_model() is not None
