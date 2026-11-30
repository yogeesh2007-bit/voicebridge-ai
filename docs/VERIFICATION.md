# Conversational release verification — 30 November 2026

This report distinguishes executed checks from physical checks that still need the owner. Historical stable-release evidence remains in [VERIFICATION_STABLE_d77896b.md](VERIFICATION_STABLE_d77896b.md). The public checkout began clean on `main`, equal to `origin/main` at `d77896b2b12a6ac71d2d74da864af443739ba831`; its history is preserved.

## Development checks already executed

- Docker server 29.7.2 responded; GitHub network access returned HTTP 200. Compose builds compile TypeScript/Vite and start healthy production Nginx/FastAPI containers. Private acceptance uses port 5176, separate from the owner's port 5175, to avoid concurrent model requests interfering with tests.
- Python locks and frontend dependencies installed; TypeScript/Vite production builds passed. The optional speech dependency lock installed in a separate Python 3.11 environment and Docker image. It does not become a mandatory main-app dependency.
- Python unittest discovery: **31 passed**, including Decimal billing, drafting contracts/failures, live real exports, intent contracts, output-validation rejection and optional-provider failure handling.
- Installed Chrome non-drafting-model suite: **37 passed**, including one real recorded-audio upload. Intent/drafting responses are explicitly mocked in synthetic conversation/review tests; browser speech recognition/synthesis and mock MediaRecorder capture are software fixtures.
- Real Qwen intent evaluation: **14/14 passed** in the final run. Cases include a vague document goal (including question relevance), generic creation, both formats, supplied student facts, an ambiguous date fragment, a short contextual company answer, a single-field correction, quoted sleep text, capabilities, an unsupported shell request, style revision, Hindi export text, Tamil addition text and an absent essential addressee. `tests/evaluate_intents.py` forces actual model inference even for controls normally handled deterministically. Final raw categories matched the expected categories without the general-query normalization guard firing. This is not a claim of perfect intent recognition on arbitrary inputs.

## What changed and what is actually indicated

The floating orb is present during editor/preview use. It starts compact to avoid covering exports and expands immediately after a matched wake prefix. Software checks cover its mobile bounds, immediate Activated state before interpretation, distinct Standby vs capture, actual recognizer start/end labels, restart recovery, permission failure, disable/Escape track release, saved custom phrases and same-utterance command retention.

The panel shows finalized vs interim/recovered words, what was heard, validated intent, intended action, pending question and review controls. Contextual questions preserve the original request. Corrections target the pending proposal when one exists; reject preserves the current document; apply commits it; redo keeps the earlier instruction and asks for the changed fact; undo restores the prior locally saved approved-edit snapshot. Assistant-control matching uses complete utterances rather than isolated embedded keywords. The local classifier only returns validated data into predefined app actions; it cannot execute tools or shell commands.

Extended dictation does not submit on silence. The software fixture retains 35 finalized sentences across interim replay and natural pauses; unexpected recognition termination preserves final words and exposes unconfirmed words for review. Recognition is stopped during synthesized output and resumes afterwards in continuous mode. Waveforms are state-driven CSS, not microphone amplitude measurements. Microphone capture and application processing are separately labeled. There is no system-wide listener, hidden-page background guarantee or full-duplex voice interruption during speech output.

Export success receipts require actual backend output, DOCX XML/PDF text validation, filename and SHA-256; the frontend checks the hash when Web Crypto is available. It truthfully says browser download requested. Browser download events and saved artifacts in the automated export tests provide separate evidence that those test files were saved. Completed exports cannot be reversed by Cancel or Undo.

## Real recorded-audio fallback

Faster Whisper **1.2.1**, CTranslate2 **4.9.1**, multilingual **base**, CPU/int8; pinned converted model revision `ebe41f70d5b6dfa9166e2c581c45c9c0cfc57b66`. Only base was downloaded (model.bin 145,217,532 bytes); small was not downloaded because a second heavy model was unnecessary for the measured sample.

A real approximately eleven-second JFK English WAV from the public whisper.cpp sample was successfully decoded/transcribed through the native service, Docker service and browser file-upload path. The sample, source URL, input hash, transcript and timing JSON are ignored local evidence under `tests/artifacts/`. The transcript matched the expected sample phrase (WER 0 for this single recording). Native first request **1.546 s**, warm request **0.600 s**; Docker observations **1.304 s** and **3.636 s**, measured with other work running, not a controlled cold/warm comparison. These observations are not latency guarantees or a multilingual benchmark.

The browser upload holds the result in the editable transcript without automatically sending it to drafting. MediaRecorder resource release is tested with mocked capture tracks, not a physical microphone. Missing optional weights/service leaves the main app and manual editing/exports usable. No speech model downloads occur during server startup; users explicitly opt in.

## Physical evidence — separate from automation

The owner physically reported **“dictation is somewhat better than before”**, then identified insufficient activation/state/understanding/review feedback. That feedback motivated this upgrade. The owner did not report the exact language, wake success, completeness of captured words, automatic follow-up resumption or audible output. None of those are marked physically verified. The floating-panel upgrade still needs the short owner retest in [VOICE_GUIDE.md](VOICE_GUIDE.md).

- Physical microphone language certification: **none**.
- English (India), Hindi, Tamil selector/recognizer routing: **mocked browser speech tests only**.
- Hindi/Tamil intent cases: **real Qwen text classification only**, not speech quality evidence.
- Recorded audio: **real public English recording**, separate from physical capture.
- Audible playback: **unverified**; synthesis lifecycle is mocked.
- Actual Wispr Flow usage: **unverified**. Standard editable fields remain compatible with genuine OS dictation; no fabricated API/provenance integration.

## Failed exploratory checks and limits

Early real-model classification runs misread “Zoho” as needing clarification, “Tomorrow” as a general query, and a missing-recipient application as ready to create. These were actual misclassifications, recorded in ignored evaluation JSON. Stronger context-priority instructions and a final decision reminder produced the final 14/14 result. A validation guard treats a model general-query response that requests confirmation as clarification; final evaluated cases did not rely on it. Model reliability remains limited: inspect the displayed understanding and proposals.

A live generic-document turn also exposed an inappropriate company question from the model. The router now reuses the existing missing-subject rule for a whole generic request, and the expanded real-model evaluation checks that a vague goal asks about subject/audience rather than a company. An early full run encountered a genuine model-busy 429 while other work used the same backend; the test stack was isolated. A PDF validation check correctly rejected output when default `pdftotext` removed a wrapped equipment-name hyphen. Validation and test extraction now use `-raw`, preserving that text. An expanded-panel regression initially intercepted a bill export button; the initial compact dock fixes it, and the bill regression passed afterwards. Two synthetic test failures concerned stale mock routing and a panel-collapse timing race; both were corrected and the focused 25-check suite passed. A mock synthesis helper initially ended only one chunk; it now drains the queued response. No failed run is counted as a pass.

Manual editing/exports remain available without Qwen. Context-dependent interpretation requires Qwen; exact controls and literal dictation do not. Intent classification receives a bounded document/proposal snapshot (up to 12,000 characters each) and recent six active utterances; drafting/revision input limits produce visible errors, preserving the editor/transcript. Backend cancelled inference may finish and keep the model busy temporarily; the cancelled browser result is ignored. Facts can still be lost/invented by arbitrary model rewrites, so every generated/revised document requires approval. Deterministic monetary values remain authoritative.

## Reproduction and submission boundary

Use README startup/test commands and `tests/evaluate_intents.py`; opt in to real model/recorded-audio cases explicitly. Generated files, screenshots, traces and model transcripts remain ignored local test evidence; only fictional sample inputs are release source. Test hardware: ARM64 Apple Silicon, 24 GB unified memory, native GPU-backed Ollama `qwen3:8b` (about 5.2 GB), Docker Desktop about 8 GB allocated. CPU-only/low-memory/other operating systems and a public hosted deployment have not been performance-verified.

The supplied hackathon rules require public GitHub source, `docker-compose.yml`, a key-free main screen, a <=3-minute YouTube video and a text-readable pitch PDF, with one final submission. Video upload, genuine Wispr evidence if required, final deck PDF and official account/submission steps remain owner actions. No paid service or hosting was purchased.

Private full browser run before the final cancellation/lifecycle safeguards: **39 passed**, including four actual-Qwen document cases and a real recorded-audio upload. The final safeguard rerun added two browser cases and the missing-subject unit contract, with **37 non-drafting-model browser checks** and **31 Python checks** passing. A deliberately refused Qwen connection returned 503 while actual DOCX and LibreOffice PDF exports still succeeded.

## Release checkout and acceptance coverage

The release checkout installed both dependency locks and rebuilt the production images. Its full pre-layout browser run passed **41/41**, including real-model handover/resume/bill and the mock-speech/real-Qwen voice flow, and its Python run passed **31/31**. A final layout check brings live dictation ahead of secondary controls and automatically reveals interpretation/review feedback; the focused private run passed **22/22**. The final-layout release rerun passed **41/41 browser tests** and **31/31 Python tests**, and the release copy of the real-Qwen classification benchmark passed **14/14**. No model/speech cases were skipped in this full opt-in browser run.

The first release attempt returned real Nginx 502 responses after the optional speech override recreated the backend at a new address. That Python run had five failed validation subchecks and three live errors; the browser run was interrupted after two passes. Nginx now resolves Docker service addresses dynamically (five-second cache). A forced backend-container recreation recovered through the unchanged frontend on the second one-second polling attempt. This is separate from missing-model recovery. Subsequent release Python checks passed. Vite's existing dependency audit flagged a high-severity development-server vulnerability; updating within the same major to **6.4.6** built successfully and `npm audit` reported **0 vulnerabilities**.

| Requested coverage | Executed test path / distinction |
| --- | --- |
| Floating visibility, wake activation, custom phrase, same-utterance command, honest microphone lifecycle, mobile and Escape | `floating-assistant.spec.ts`, `voice-session.spec.ts`; installed Chrome with mocked recognition/synthesis |
| Final/interim accumulation, pauses, restarts, duplicate callbacks, denial, unsupported provider, disable | `voice-session.spec.ts`; software lifecycle fixtures, including 35 final sentences and delayed start |
| Content/control separation, quoted sleep, pending answers, revision targeting, accept/reject/redo/undo, correction preserves other facts | Floating/session browser contracts with mocked model responses; real-Qwen text classifier benchmark independently covers semantic categories |
| Voice export, speech isolation, automatic follow-up, sleep, approved file content | `voice-real.spec.ts`; mocked speech with real Qwen, DOCX and PDF conversion, actual downloads and text extraction; both-format command also produces two actual downloads |
| Generic handover, resume, itemized bill and single-fact revisions | `handover-real.spec.ts`, `examples-real.spec.ts`; real Qwen and actual approved exports |
| Decimal billing, manual operation, failed model/export handling, stale proposals, cancellation | Existing browser/Python regressions, plus actual refused-model export check |
| Missing optional providers and key-free startup | Optional-provider contracts, default Compose builds and fresh-clone refused-provider smoke check |
| Recorded speech | Real English JFK WAV decoded by Faster Whisper base and browser upload; mock MediaRecorder track-release contract separately |
| Physical voice/playback | Owner checklist only; not inferred from any automated result |

Final release artifacts were opened and text-extracted from actual browser downloads. Handover generation took **11.86 s**, its factual revision **12.12 s**; both files contain P-204, LT-83, C2, the supplied technicians and the approved 14:30 inspection time, with 09:00 absent. The resume files contain Solar telemetry monitor and exclude Sensor logger. The revised invoice files contain four seals, subtotal INR 3300.80, tax INR 594.14 and total INR 3894.94, excluding the old 3659.00 total. The voice-controller case uses real Qwen but mock recognition/synthesis; individual and both-format voice commands produce real saved files. Final intent evaluation raw categories matched all 14 expected results without normalization. Both default Compose and the optional speech override were built from the release checkout, with existing model weights mounted from a separate ignored cache rather than copied into the release.

Existing auxiliary real-model evaluation also passed: **five live API exchanges**, comprising two deterministic missing-subject/conflict questions and three actual-Qwen answered draft, formal/next-steps revision and resolved-conflict draft responses. This is limited sample evidence, not guaranteed general fact preservation.

## Anonymous fresh public clone

After the normal main-branch push, an anonymous HTTPS clone fetched **94f0f994430685e6e09e101c041608dac94a4aea** from GitHub and verified that exact SHA. Its default `docker compose up --build -d --wait` built and started healthy on a separate port with both `OLLAMA_URL` and `VOICEBRIDGE_SPEECH_URL` deliberately set to a refused loopback endpoint. No optional speech service or weights were installed in the clone. The backend environment contained none of the checked private model API key variables. Actual installed Chrome loaded its main screen, edited a manual document and saved real DOCX/PDF downloads successfully. The clone was removed from service after the check. Docker reused existing dependency/image layers; this is not an empty Docker-cache claim. The following documentation-only commit records this evidence without changing application code.
