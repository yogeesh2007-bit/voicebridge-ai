# VoiceBridge AI — Decisions, Steps & Progress Log

Companion to `docs/RECOVERY.md` (full recovered plan). This file tracks what was actually built, decisions taken during implementation, and remaining work for teammates.

## What is built (current)

- Backend (FastAPI, Python 3.14 locally / 3.11 in Docker): key-free baseline.
  - Endpoints: `/api/health`, `/api/capabilities`, session create/get/reset/preferences, audio transcribe (text fallback + optional Faster Whisper), intent parse, task create/get/select-document/run/confirm/cancel/receipt/artifacts, upload, reset-session-data, artifact download.
  - Verified Action Protocol: Understand → Plan → Validate → Clarify → Confirm → Execute → Verify → Report/recover.
  - Flagship workflow document-to-email: sample resume seeding, DOCX→PDF via LibreOffice, English .eml with verified PDF attachment, Zoho→TCS correction handling, receipt with `email_sent: false`.
  - Invoice workflow (P1): Decimal totals, confirmation, SQLite persistence, duplicate guard.
  - Security: validated session/task ids, safe_join path containment, sanitized upload filenames, artifact access restricted to `outputs/`, session ownership checks.
- Frontend (React + Vite + TS PWA): press-to-speak with text fallback, simple/detailed modes (persisted), loading/error states, aria labels, document selection, run/confirm, artifact downloads, receipt view.
- Tests: `tests/test_backend.py` — 6 passing (health, capabilities, session, flagship flow, correction, reset).
- Lint: ruff all checks pass.
- Docker: Dockerfile + docker-compose (LibreOffice/FFmpeg, port 8000, workspace volume).
- GitHub: https://github.com/yogeesh2007-bit/voicebridge-ai (public, main branch).

## Decisions taken

1. P0-first: only document-to-email is end-to-end; billing/pairing/browser view are P1 after P0.
2. Key-free baseline mandatory; Wispr Flow/IndicTrans2/Indic Parler-TTS/Faster Whisper are optional providers behind adapters.
3. No model training/fine-tuning; reuse pretrained models only.
4. No merging of whole agent codebases (Open Interpreter/UFO/UI-TARS/Browser Use); integrate specific libraries only.
5. Server mode default (sample/uploaded files, server Chromium); local companion optional and deferred.
6. VAP + registered typed tools instead of unrestricted LLM execution; LLM never gets shell/execution privileges.
7. Outcome-based intents ("help me apply...") mapped to structured workflows rather than app-by-app commands.
8. Confirmation binds to exact current arguments; critical changes invalidate it.
9. Verification has 3 levels: technical success, output exists/readable/right attachment, intent match.
10. Receipts generated from actual tool results, not LLM narrative; `email_sent` always false in baseline.
11. Simple/detailed modes share one backend; frontend-only presentation difference.
12. WCAG 2.2 used as reference, not compliance claim.
13. Python 3.14 locally, 3.11 in Docker; syntax compatible.
14. node_modules and runtime workspaces gitignored.

## Steps taken (chronology)

1. Created project scaffold + recovery document + README + .gitignore.
2. Published initial GitHub repo.
3. Built FastAPI backend with VAP, storage, sessions, speech (optional Faster Whisper), intent parser, workflows.
4. Built React PWA frontend with voice/text input, document selection, run, downloads, receipt.
5. Added pytest suite (6 tests) and verified flagship flow + correction.
6. Added Dockerfile + docker-compose.
7. Lint cleanup with ruff (all checks pass); tests re-run (6/6).
8. Security hardening: id validation, safe_join containment, filename sanitization, session ownership, artifact restriction, invoice idempotency, PDF timeout handling.
9. Frontend hardening: error handling, loading state, aria labels, persisted simple mode, download guards.
10. Repo cleanup: ignored node_modules/workspaces; pushed.
11. Docs: this file added.

## Test results

- `python -m pytest tests/ -q` → 6 passed, 1 warning.
- `ruff check backend` → All checks passed!
- `npm run build` → success (dist generated).
- Backend smoke: `/api/health` ok, `/api/capabilities` key_free_startup true.

## Remaining / next steps

- P1: voice billing UI, local companion, Playwright browser execution window, secure phone-to-computer pairing, barge-in, public HTTPS deploy.
- P2: Search/Maps, healthcare discovery, workshop management, Teach Once Lite, document translation.
- P3: telephony, arbitrary GUI control, offline intelligence, native app, extension, workflow learning.
- Add Wispr Flow runtime adapter (conditional on credentials/rules).
- Add Playwright e2e tests and CI (GitHub Actions).
- Run small user pilot (5–10 participants) with fictional data; record results.
- Verify all model/project licenses before distribution.
- Reconfirm deadline 30 Nov 2026 11:59 PM IST and authenticated rules.

## For teammates

- Read `docs/RECOVERY.md` first (full plan + sources).
- Run: backend `uvicorn main:app --port 8000`; frontend `npm run dev`; tests `python -m pytest`.
- Do not commit `backend/workspaces/` or `frontend/node_modules/` (gitignored).
- Keep P0 flagship working; no secondary feature may break it.
- Treat all scores/predictions as unmeasured.
