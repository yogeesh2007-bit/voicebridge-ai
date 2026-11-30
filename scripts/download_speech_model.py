"""Explicit opt-in download; default app startup never downloads a speech model."""
from pathlib import Path
from huggingface_hub import snapshot_download
path=Path(__file__).resolve().parents[1]/'.speech-models'/'base'
snapshot_download('Systran/faster-whisper-base',revision='ebe41f70d5b6dfa9166e2c581c45c9c0cfc57b66',local_dir=path)
print('Base multilingual speech model available at',path)
