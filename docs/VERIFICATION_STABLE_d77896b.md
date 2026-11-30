# Judge release verification

Release checks were performed on 29 November 2026 from the separate GitHub checkout, after copying only allowlisted source and documentation from the development workspace. Results below are actual executions, not planned checks.

## Startup, dependencies and build

- Remote: `https://github.com/Prajesh-S-K/VoiceBridge-AI.git`; default branch `main`; repository visibility PUBLIC. Initial local branch and origin/main were clean and equal at `561c87f` before promotion. Existing history is preserved.
- Fresh release app containers built and started with `OLLAMA_URL=http://127.0.0.1:9 docker compose up --build -d --wait`, deliberately making the model unreachable. Both containers became healthy and the Nginx-served main screen loaded without secret keys.
- The backend environment was checked for absence of OpenAI, Anthropic, Google and Gemini API key variables. No `.env` is required or committed. This is an app-container startup test with existing Docker layer caches, not a claim of an empty Docker or model cache.
- Runtime and development Python locks installed successfully; `npm ci` completed in the release checkout. `npm run build` passed TypeScript and Vite production compilation. The production frontend is Nginx, not the Vite development server.
- `scripts/check_offline.py` passed with a real refused model connection: drafting returned 503, while actual DOCX and LibreOffice PDF exports succeeded. The normal app model URL was then restored, with both services healthy.

## Automated results

| Check | Actual result | Model / speech distinction |
| --- | --- | --- |
| Python unittest discovery | **18 passed** | Six Decimal billing/API checks; eight model contract/rule/failure checks using mocks or deterministic validation; four live health/export/validation checks |
| Browser suite, unreachable model, real-model flag absent | **13 passed, 3 explicitly skipped** | Correct skip of three real-inference cases; not counted as model passes |
| Browser suite, `VOICEBRIDGE_REAL_MODEL=1` | **16 passed, 0 skipped** | Three cases use real Ollama generation and revision; other cases cover interaction/failure behavior and software speech routing |
| DOCX export verification | **Passed** | Actual browser downloads opened as ZIP/XML; no mocked DOCX renderer |
| PDF export verification | **Passed** | Actual LibreOffice conversion; downloaded bytes processed by Poppler `pdftotext` |
| Model-unavailable manual bill editing | **Passed** | Browser model-status response mocked offline; calculator and both export endpoints are real |
| Physical microphone languages | **None verified** | No real speech-language accuracy claim |
| Audible playback | **Not verified** | No hardware/audio-output claim |
| Actual Wispr Flow usage | **Not verified** | Browser Web Speech and mocked dictation are not Wispr evidence |

The five assistant browser cases cover focused questions, retained answers after a failed follow-up request, approval/discard, stale-proposal protection, model failure recovery, mocked spoken revision routing, and cancellation. Original regressions cover typed editing, persistence, download behavior, mobile horizontal overflow, export failure recovery and cancellation. The bill calculator check edits a quantity and verifies both exported totals. English (India), Hindi and Tamil selector/recognizer routing is tested with **mock transcripts**; the original dictation and spoken-revision tests also use mocked recognition.

## Real local model and document cases

Model: **qwen3:8b**, Ollama **0.40.4**, thinking disabled, temperature zero. Tested model digest:

`500a1f067a9f782620b40bee6f7b0c89e17ae61f686b92c24933e4ca4b2b8b41`

Weights: 5,225,388,164 bytes. Test host: ARM64 Apple Silicon, 24 GB unified memory; native Ollama GPU inference; Docker Desktop with approximately 8 GB allocated. The model was already downloaded before the final release tests. No private model API key was used.

### Unfamiliar maintenance handover

Started from **Prepare a document.**, answered the actual application's missing-subject question with rough maintenance notes, and generated a handover without selecting or adding a handover template. The first question is a deterministic rule; the draft and revision are real model output.

Changed only the next inspection time from **09:00 to 14:30** on **30 November 2026**. The proposed revision did not replace the current editor until approval. Every unrelated nonempty line from the initial draft was checked in the revision. Both downloads contained the updated inspection text, equipment P-204, Meera Shah, Arun Das, LT-83 and C2; the old time was absent. Pending leak test, restart restriction and the unknown supervisor marker remained visible.

Final release run: generation **13.83 seconds**, revision **13.06 seconds**. These are observed warm-run timings, not performance guarantees.

### Fictional resume

Generated Asha Raman's resume from supplied engineering/student/project facts. Revised **Sensor logger** to **Solar telemetry monitor**, then downloaded both formats. Both contained the new project, Asha Raman and Python, and excluded the old project. Unknown graduation/contact details remained labeled unknown. Generation **7.85 seconds**, revision **7.35 seconds**.

### Fictional itemized bill

Generated invoice DEMO-204 with two inspections at 1250.50 and three seals at 199.95, currency INR, supplied tax 18%. Python Decimal produced subtotal **3100.85**, tax **558.15**, total **3659.00**. Revised seals quantity from **3 to 4** through the model revision flow. Code recalculated subtotal **3300.80**, tax **594.14**, total **3894.94**. Both downloaded formats contained the revised quantity and all three amounts, and excluded the old total. Generation **17.97 seconds**, revision **14.33 seconds**. Money was not calculated by the model.

## Evidence and limits

Reproduce using the README commands. Generated browser downloads, extracted text, request/response transcripts, screenshots and per-case verification JSON are under `frontend/test-results/`. They are intentionally ignored, not public source fixtures. Only fictional input cases are committed under `samples/`.

Earlier exploratory checks were not all passes: an existing coder-model tag had a missing weight blob; a 1.7B model mixed draft/questions; a 4B model inferred tasks and failed conflict clarification. The selected 8B model passed the documented final cases. A first resume assertion failed on harmless title capitalization; the corrected test compares project facts case-insensitively while still checking that the old project is absent. Generated bill prose initially duplicated structured financial rows; the release removes exact duplicates into the authoritative code-calculated ledger and rejects unreconciled quantity/price text. Tests cover that guard.

The app currently contains **642 lines of application source** in backend Python and frontend source files, excluding tests, dependencies, locks, documentation and generated output. This source count is not proof of voice-based authorship or Wispr activity. Generated text still needs human factual review. CPU-only performance, deployment to a public host, physical speech and audio playback remain unverified.

Additional pre-push quality check: with the expanded billing schema, the 8B model sometimes drafted around explicitly conflicting inspection times instead of asking. This was an actual failed evaluation. The release now asks about explicitly flagged conflicting reports in application code, before inference, and preserves the answer in context; it does not claim general semantic conflict detection. The formal/next-steps quality check produced the requested section but omitted an optional unassigned-owner marker in one output. It is not evidence of guaranteed fact preservation for arbitrary stylistic rewrites. The judge script uses the separately verified single-fact revision path, and every model proposal needs user review.

The resolved-conflict support case can retain the sentence "The 09:00 report was incorrect" while identifying the current next inspection as 14:30. An initially overstrict auxiliary assertion rejected this correct, explicitly labeled historical context; the check now distinguishes a rejected report from the current inspection time. The core handover revision/export test still requires the old 09:00 value to be absent from both downloaded files.

Final auxiliary evaluation: five live API exchanges passed after the explicit-conflict guard: two application-rule question responses and three real-model draft/revision responses (answered drafting, a next-steps section, and a draft using the resolved inspection time). This scope is narrower than a claim of guaranteed factual fidelity for all rewriting instructions.
