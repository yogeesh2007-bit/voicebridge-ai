# VoiceBridge AI — Project Recovery Document

Recovery snapshot dated 29 November 2026 IST.

## Purpose and source boundary

This document restores the VoiceBridge AI product plan and its rationale. It is a planning backup, not evidence of a built product. The latest recovered direction is a multilingual Indian voice-to-action assistant with a responsive PWA, a server execution engine and an optional local companion. Finish the document-to-email workflow before adding secondary features.

Source of truth: Hackathon Plan Evaluation, conversation 6b09e1be-43a8-83ea-9cb8-f4cdbe9609dd. Conversation link: chatgpt-conversation://6b09e1be-43a8-83ea-9cb8-f4cdbe9609dd

The source reader returned five turns and no older-page cursor. Three assistant replies were cut at 20,000 characters: the competitor analysis, final master plan and jury audit. No attachments were returned. Their missing tails, earlier proposal, activities, Round 1 rules, original RightCare and WorkOrder Voice descriptions, detailed API/repository plans, and original schedule cannot be recovered from this export. Do not treat absence here as proof they were never discussed. Appendix A preserves all available prose, with readable links and missing-source markers.

Status labels used throughout: DECIDED means the latest recovered plan; PLANNED means proposed work; CONDITIONAL means dependent on access, time or testing; UNMEASURED means no experimental evidence; UNRECOVERED means unavailable source detail. None of these labels implies implementation.

## Project identity and actual status

- Name: VoiceBridge AI.
- Tagline: Speak your language. Let technology do the rest.
- Selected theme: Everyday Access for All.
- Category: multilingual, voice-first, cross-application digital assistant.
- Intended users: people facing language, computer-literacy or physical-access barriers; students, elderly users and small businesses are scenario audiences.
- Value: express an outcome in a preferred language, then complete a supported workflow with visible permission, verification and recovery.
- Actual evidence: research and planning text. No source code, deployed URL, repository URL, execution logs, model benchmarks, test results, pilot results, submission receipt or verified runtime integration was provided.
- Explicit user constraint: improve novelty, scalability, feasibility and jury readiness without major changes to the existing plan.

## Inspirations and evolution

RightCare and WorkOrder Voice are named original inspirations in the current recovery request. Their original proposals, activities, feature lists, team responsibilities and links are UNRECOVERED. Healthcare discovery and workshop management appear in the later P2 scope, but the recovered text does not establish their exact relationship to either inspiration. Do not reconstruct that relationship from names alone.

The visible evolution is:

1. Earlier Tamil-first and broad computer-assistant ambitions are referenced retrospectively in competitor research; their complete original architecture is unavailable.
2. Competitive research establishes that voice computer control, cross-app automation, QR pairing, full-duplex audio and Tamil billing already exist. Feature novelty alone is insufficient.
3. The user explicitly rejects building Tamil recognition ourselves and broadens the audience beyond Tamil. Reuse pretrained multilingual models; no model training or fine-tuning.
4. Final plan freezes a responsive PWA plus FastAPI execution engine, registered tools and Verified Action Protocol. Server mode is the default; local companion is optional. Arbitrary GUI control and telephony move to the roadmap.
5. Jury audit adds outcome-based interaction, action receipts, personal preferences, simple/detailed modes, readiness checks, privacy controls and a small user pilot. These are proposed refinements, not completed work. Earlier Tamil-first wording in the competitor report is superseded by the multilingual direction.

## Competition requirements

Round 1: exact rules, proposal, submitted activities, judging rubric and submission outcome are UNRECOVERED. Do not claim a particular score or qualification result.

Round 2 requirements below are reported by the conversation as coming from a previously shared dashboard screenshot. The screenshot itself is unavailable, and the full authenticated rubric and third-party reuse restrictions were not verified in the conversation.

- Working voice-first prototype with genuine microphone input and spoken replies.
- One complete end-to-end core flow: selected implementation is document-to-email.
- One official theme: Everyday Access for All.
- Public GitHub repository with reproducible source code.
- Startup without secret keys through a local/open baseline.
- Demonstration video no longer than three minutes.
- Pitch deck PDF covering problem, solution, users, dependencies and launch plan.
- Live deployment optional; plan proposes an HTTPS PWA.
- One submission per team.
- Actual Wispr Flow-assisted development; runtime API integration conditional on credentials, permission and rules.
- Reported deadline: 30 November 2026 at 11:59 PM IST. Reconfirm against the dashboard before relying on it.

## Final scope and release order

P0 mandatory: responsive website; multilingual voice input/output; contextual conversation; authorized-workspace document search; real PDF conversion; English email draft with actual attachment; VAP; visible trace and downloadable outputs; key-free startup; corrections, cancellation and graceful failures. Press-to-speak is baseline. Automatic follow-up listening is P0 only if stable, not a dependency for release.

P1 after P0: voice billing backed by real database records; local companion; Playwright browser execution window; secure phone-to-computer pairing; barge-in; public deployment.

P2 if time permits: Search and Maps navigation; healthcare facility discovery; workshop management; Teach Once Lite; document translation. The voice section also places wake-word activation at P2, whereas the competitor comparison calls it deferred. Resolve as optional only after P0; no wake-word promise.

P3 future: live multilingual telephone conversations; advanced general graphical computer control; fully offline intelligence; native mobile app; browser extension; arbitrary workflow learning. Model support does not establish end-to-end language support.

## Architecture and technical stack

Pipeline: phone/laptop/tablet PWA → FastAPI session and audio gateway → multilingual speech provider → original transcript, language and optional translation → common structured intent and conversation context → supported workflow planner → VAP → execution router → server or optional local companion → real output verification → action receipt, downloads, text and spoken response.

Server mode uses sample/uploaded files and server Chromium. It does not access arbitrary client files or operate native client applications. Local mode requires installation, OS permissions and an explicitly authorized workspace; both modes share workflow definitions, contracts and verification. Hosted judging can avoid installation; local Docker remains a reproducibility path.

- Frontend: React, TypeScript, Vite, Tailwind CSS, Lucide React; manifest/service worker for optional PWA installation.
- Backend: Python 3.11, FastAPI, Pydantic and a Python state machine.
- Audio: MediaRecorder capture; PyAV/FFmpeg decoding; existing VAD; Pipecat selectively for conversation and interruption.
- Recognition: Faster Whisper multilingual small as initial CPU baseline; large-v3-turbo only if hardware supports it.
- Translation: optional IndicTrans2; Whisper speech-to-English mode proposed as a supported-command fallback. Preserve original transcript. This fallback still requires end-to-end testing for reliable entity extraction and corrections.
- Speech output: Indic Parler-TTS if latency is acceptable; eSpeak NG lightweight local fallback. Browser speech synthesis is device dependent.
- Reasoning: key-free parameterized workflow engine; optional LLM provider, with Qwen2.5-1.5B-Instruct investigated as a small local option. No unrestricted model-driven execution.
- Automation/artifacts: Playwright Chromium; LibreOffice headless for DOCX-to-PDF; Python email library for attached .eml drafts; Chromium HTML-to-PDF for multilingual receipts; OpenPyXL exports.
- Business/storage: Decimal arithmetic, SQLite, isolated workspaces and session state.
- Transport/testing/deployment: REST, optional WebSockets, Pytest, Playwright, Docker and HTTPS reverse proxy; public GitHub; Wispr Flow and Codex for development.

Reuse libraries selectively. Do not merge complete OpenDex, Open Interpreter, UFO, UI-TARS, VoicEra and Browser Use applications. VoiceBridge owns the integrated UX, context, policy, task routing, permission checks, verification and recovery.

## Verified Action Protocol

VAP sequence: Understand → Plan → Validate → Clarify → Confirm → Execute → Verify → Report and recover.

Each registered tool has a name, typed arguments, required capability, risk level, confirmation rule and verification checks. Example from the plan: convert_document_to_pdf with file_id resume_2026, output_name Resume_2026.pdf, capability document_conversion, workspace_write risk, no extra confirmation, and checks output_exists, valid_pdf and page_count_positive. This is an illustrative contract, not a completed conversion.

Risk rules: approved reads/search/calculation can run within existing permission; workspace writes validate paths and preserve existing files; business changes require explicit confirmation; external sending/contact/submission requires confirmation and authentication; arbitrary shell, unauthorized files and autonomous financial transfers are blocked. Confirmation binds to the exact current arguments and becomes invalid after recipient, company, amount or other critical changes.

Verification has three levels: technical execution succeeded; output exists and is readable with the right attachment; output matches the user's requested file, company and confirmed fields. Never equate a tool returning without error with task completion.

Receipt fields proposed in source: task_id, workflow, status, per-step action/status, artifacts and email_sent. Example steps are select_document, convert_to_pdf, create_email_draft and validate_attachment. Example artifacts Resume_2026.pdf and Internship_Application.eml are illustrative. The sample explicitly sets email_sent to false. Jury refinement adds requested outcome, selected company, input/output languages and authorization scope. Generate receipts from actual results, not an LLM narrative.

## Scenarios and expected behavior

Flagship document flow: a Hindi-speaking user asks to convert a resume to PDF and prepare an English internship email to Zoho. If two resumes match, ask which one; the user selects the second. Convert a real DOCX, create a real PDF, compose the English draft and verify the actual attachment. When the user changes Zoho to TCS, update and re-verify the current draft. Report that it is prepared and not sent. A later outcome-first example is "Help me apply for an internship at Zoho using my latest resume"; constrain it to supported draft preparation unless a separately authorized sending path exists.

Billing example: recognize a language-independent create_invoice intent with rice, quantity 1 kg, unit price ₹60 and total ₹60. This was a scripted illustration, not recognition evidence. P1 billing must use Decimal, review/confirmation and real database records. Contradictory amounts require clarification; repeated confirmation must not duplicate records.

Other recovered scenario families: voice shop billing and bookkeeping; healthcare navigation/facility discovery; workshop management; browser search/Maps; document translation; supported app opening/local operations; secure phone-to-laptop control; limited Teach Once Lite. These are scope entries rather than fully recovered scripts. Live translated telephone calls and arbitrary learned workflows are deferred.

Jury challenge scenarios: unfamiliar accent, mid-task company correction, contradictory bill amounts, unsupported application, repeated confirmation, private-file request, internet disconnect, refresh, device switch and malicious instructions. Expected behavior is respectively clarification, stale-plan invalidation, clarification, honest limitation, duplicate prevention, workspace enforcement, truthful availability report, authorized state recovery, secure pairing and refusal of unauthorized execution.

## API and repository recovery plan

Recovered endpoint names: /api/health and /api/capabilities, proposed for real dependency readiness. REST and optional WebSockets carry tasks and progress. Detailed original endpoint contracts, repository tree, repo URL, branch strategy and launch commands are UNRECOVERED.

The following is a recovery implementation checklist, not a historical decision: define session creation/reset; audio upload/transcription; supported intent/task creation; clarification/correction; exact-action confirmation; cancellation; task status/events; authorized artifact download; receipt retrieval. Specify typed request/response schemas, session authorization, error states and duplicate prevention before coding.

Recommended repository deliverables to make the recovered plan reproducible: frontend and backend code, tool/provider adapters, sample fictional documents, tests, pinned dependencies, Docker setup, key-free setup instructions, optional-provider configuration, capability/language matrix, license notices and a demo guide. Verify a fresh clone starts without private keys; pre-download or document model setup and account-gating limits. No actual repository or startup command is established by the recovered source.

## Models and reusable projects

The licenses and capabilities below preserve conversation claims, not a new license audit. Exact revision, checkpoint license, dependencies, access gates, redistribution rights, hardware use and performance must be checked before integration or distribution. No models were installed or benchmarked in the recovered research. Appendix A retains all available named links and comparative detail.

- Faster Whisper: https://github.com/SYSTRAN/faster-whisper — selected ASR integration; source reports MIT and no mandatory runtime API key; CPU/GPU inference. Whisper code/weights also reported MIT. Broad language support does not mean equal quality.
- IndicConformer: https://github.com/AI4Bharat/IndicConformerASR — alternative ASR; source reports MIT and 22 scheduled Indian languages; checkpoint access/setup may be gated.
- IndicTrans2: https://github.com/AI4Bharat/IndicTrans2 — optional translation; distilled 200M models reported MIT with gated official downloads; do not require a judge token.
- Indic Parler-TTS: https://huggingface.co/ai4bharat/indic-parler-tts — candidate output; source reports Apache 2.0, 20 Indian languages plus English; latency/memory unmeasured.
- AI4Bharat catalogue: https://models.ai4bharat.org/ — also investigate IndicXlit and Indic Speech2Speech; exact checkpoints/licenses unconfirmed.
- SraVaani: https://vaani.iisc.ac.in/models/sravaani and https://vaani.iisc.ac.in/models — source describes 430M FastConformer TDT–CTC, 65 languages and documented code mixing; checkpoint license, access, dependencies and hardware remain uncertain.
- Shruti: https://github.com/udgamlabs/shruti — experimental small/offline/browser ASR; source discusses roughly 30 MB models and code mixing; exact weight licenses and quality unverified.
- Bodhan Indic-Transcribe: https://huggingface.co/bodhan-ai/indic-transcribe-core — reported 25 Indian languages; custom hosting conditions require review.
- Maya Transcribe: https://huggingface.co/maya-research/maya-transcribe — Hindi/Hinglish candidate; exact license not established in recovered text.
- Whisper.cpp: https://github.com/ggml-org/whisper.cpp — local/embedded candidate; license not recorded in recovered prose.
- Maya 2 Native: https://huggingface.co/maya-research/maya2-native — TTS alternative; source reports 11 Indian languages plus English and Apache 2.0 with component terms.
- Mithi Flash: https://huggingface.co/Oomni/mithi-v1-flash — lightweight TTS candidate; reported 11 languages including English; model/dependency licenses need checking.
- Qwen2.5-1.5B-Instruct: https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct — optional reasoning candidate; source reports Apache 2.0; multilingual tool-call reliability unmeasured.
- eSpeak NG — final-plan local fallback; source flags GPL obligations and robotic speech. Exact version, full license and language availability require checking; no URL was supplied in recovered text.
- Wispr Flow — actual voice-assisted development planned; runtime adapter conditional. No API credentials, access agreement or confirmed runtime integration recovered.
- Sarvam: https://www.sarvam.ai/ and https://docs.sarvam.ai/ — commercial speech provider/competitor; credential and service terms apply.
- BHASHINI: https://bhashini.gov.in/ — provider ecosystem; access and model-specific terms vary.

## Competitors and integration boundaries

- Open Interpreter 01: https://github.com/openinterpreter/01 — closest voice/computer/cross-device inspiration; study architecture. License not established in recovered text.
- OpenDex: https://github.com/wassgha/opendex and https://getopendex.com/ — local voice, wake word and opt-in computer skills; study patterns. License unconfirmed here.
- Microsoft UFO: https://github.com/microsoft/UFO — advanced desktop/multi-app/cross-device research; future study. License unconfirmed here.
- UI-TARS Desktop: https://github.com/bytedance/UI-TARS-desktop — visual GUI automation; future study. License unconfirmed here.
- Browser Use: https://github.com/browser-use/browser-use and https://browser-use.com/ — optional browser-agent enhancement; separate framework/cloud terms, license unconfirmed here.
- Sonia: https://github.com/grigio/sonia-assistant — local conversation, barge-in and tools documented in source; Tamil validation not established; license unconfirmed here.
- Open Interpreter: https://github.com/OpenInterpreter/open-interpreter — study restricted execution patterns; license unconfirmed here.
- Pipecat: https://github.com/pipecat-ai/pipecat — selectively reuse conversational pipeline; exact license not stated in recovered prose.
- VoicEra: https://github.com/COSS-India/VoicEra — study Indian voice-agent architecture; source reports Apache 2.0; providers can still require keys. Source also uses the casing voicERA; resolve repository identity before pinning.
- Playwright: https://github.com/microsoft/playwright — selected browser library; source reports Apache 2.0.

Commercial/accessibility comparisons discussed Siri/Apple Intelligence/Voice Control, Gemini, ChatGPT, Microsoft Copilot and Android Voice Access. These already offer overlapping actions; do not claim they merely answer questions. India-specific comparisons include Sarvam, BHASHINI/VoicEra, Samran One (https://samranone.com/voice-billing-software/), VoiceKhata (https://voicekhata.com/compare/), Insor AI (https://www.insor.ai/solutions/voice-ai-agents), CellAssist (https://www.cellassist.ai/) and Swarit (https://swarit.ai/).

Competitor features in the conversation are documentation/advertising claims, not independent benchmarks. "Not established" means unknown, not absent. VoiceBridge is behind established projects in general GUI automation, mature browser execution, local conversational audio and real retail functionality. Proposed differentiation: multilingual digital independence, accessible outcome-first workflows, no-install hosted judging and evidence-backed action receipts. No superiority has been measured.

## Predictions scores and evidence

All performance, impact and jury outcomes are UNMEASURED. No reliable recognition accuracy, latency, success rate, throughput, memory, hosting cost or selection probability is available. Avoid invented confidence percentages.

The jury audit lists subjective design scores below as current / potential, out of 10:

Novelty 6 / 8.5; innovation 7 / 9; feasibility 7 / 9; scalability 7 / 9; practicality 8 / 9; usability 7.5 / 9.5; accessibility 8 / 9.5; social impact 8.5 / 9.5; commercial viability 6.5 / 8.5; sustainability 7 / 8.5; reliability 7 / 9; security 7.5 / 9; privacy 6.5 / 9; maintainability 8 / 9; interoperability 8 / 9; reproducibility 7 / 9.5; cost efficiency 7 / 8.5; personalization 5.5 / 9; voice-first experience 8 / 9.5; presentation potential 8.5 / 9.5.

The source headline says 72.5/100 current and 90/100 target with equal weighting. Recalculation of the listed rows gives 73.75/100 and 91/100. Preserve this discrepancy; neither set is a measured score or an official rubric or competition prediction. No detailed numerical voice-model score was recovered. Suggestions that one model may be better for a language are hypotheses requiring tests.

## Acceptance tests and measurement plan

These are PLANNED checks derived from recovered requirements and jury challenges. None is marked passed. Original test IDs, exact numeric thresholds and any omitted source test suite are unavailable.

1. Fresh key-free startup: documented setup launches baseline without private runtime keys; optional/gated providers fail gracefully; readiness/capabilities reflect real status.
2. Real voice loop: microphone audio becomes transcript, supported action and audible response; verify English, Hindi and Tamil end to end before claiming support. Test Telugu, Bengali, Marathi and Kannada with consenting fluent speakers as capacity permits.
3. Speech robustness: accents, noise, silence, code mixing, names and numbers; uncertain/ambiguous fields cause clarification rather than invented values. Record entity/intent accuracy as well as transcription errors.
4. Flagship happy path: two sample resumes, spoken selection, real PDF with positive pages, English .eml and attachment matching selected converted file; receipt agrees with outputs; email_sent remains false.
5. Correction: change Zoho to TCS before completion; old company/recipient removed and verification rerun; stale authorization invalidated.
6. Safe failure/recovery: unavailable converter/TTS/model, invalid document, disconnect, refresh and cancellation; truthful state, completed work preserved where authorized, no false success.
7. Permissions: denied/malicious file paths, unrelated directories, session-crossing downloads and hostile document/web instructions cannot grant extra tool privileges.
8. External actions: no send/contact/form submission without exact current confirmation and authentication; repeated confirmation cannot duplicate actions.
9. Billing if shipped: real persisted record, correct Decimal totals, required fields, reviewed amount, no duplicate invoice on retries.
10. Interface: phone/laptop layout; text input alternative, readable transcripts, keyboard access, labels/status announcements, large controls, contrast, replay/speed controls; WCAG 2.2 is a reference, not a compliance claim.
11. Pairing if shipped: device/session authorization, no arbitrary client file access; state only shared through safe pairing.
12. License/reproduction gate: exact dependencies/checkpoints and notices recorded, setup gates disclosed, fictional demo data used, README matches shipped capabilities.

Measure cold/warm model startup, voice and tool-stage durations, total task duration, memory, failures, completed-task counts, correction recovery and language-specific outcomes. Keep hardware, model revision, sample counts and conditions with results. Proposed mini pilot: approximately 5–10 consenting users with differing computer experience compare manual document-to-email preparation against VoiceBridge using fictional files and no sending; measure independent completion and time. No pilot has been run in the recovered evidence.

## Jury improvements and risks

Low-disruption refinements proposed in the audit: outcome-based requests; inspectable/downloadable action receipts; lightweight personal context preferences; beginner/business/advanced explanations; simple and detailed UI; provider readiness; preloaded speech model; least-privilege permission display; session reset; three-level verification; small comparative user pilot.

Personalization P0 suggestions: preferred input language, separate reply language, speaking speed, replay and beginner explanations. P1: recent verified tasks, preferred approved applications and opt-in persistence. P2: greeting/profile field. Permanent AI memory is deferred; no vector database or separate personalization model is needed.

Privacy plan: delete raw recordings after processing unless explicitly retained; transcripts session scoped; resumes in isolated private workspaces; downloads session authorized; business records persistent only in the appropriate workspace; minimize sensitive audit content; preferences persist only by opt-in; disclose external processing; reset clears temporary data under a documented policy. Retention durations and deletion behavior still need implementation and testing.

Main risks and responses:

- Integration deadline: freeze P0 and protect the flagship; do not install every candidate platform/model.
- Recognition/translation errors: validate actual languages, preserve transcripts, clarify names/numbers and use structured common intents.
- Compute/download/gating: start with multilingual small, preload, expose readiness and keep optional providers isolated. Key-free does not mean zero setup or zero cost.
- TTS latency/language gaps: benchmark server output and maintain an honest lightweight fallback; do not depend on device voices being available.
- Tool autonomy/security: typed allowlisted tools, least privilege, exact confirmations, verification and adversarial tests; no arbitrary shell.
- Browser/client limitations: HTTPS/microphone activation and permissions may be necessary; hosted mode cannot control arbitrary native client apps.
- Reuse/license uncertainty: review exact versions/checkpoints and obligations before distributing; acknowledge reused work in README/dependency notes/deck.
- Weak novelty/impact claims: describe existing overlap and demonstrate accessible verified integration; measure real user outcomes.
- Scalability claims: prototype uses one server and SQLite; later isolate speech/execution workers, add a task queue, PostgreSQL, object storage and shared session storage. No Kubernetes/Redis/microservice build is required for Round 2. Scale users, languages, tools, devices and validated industries as separate dimensions; no million-user claim.
- Economics: open source still incurs compute, storage, power and maintenance costs. Cost per successful task should use measured cost and verified completions; source calculator values were unavailable.

## Schedule and submission recovery checklist

Original hour-by-hour schedule, team assignments and completed activities are UNRECOVERED. Reported deadline remains 30 November 2026, 11:59 PM IST, subject to dashboard confirmation. The sequence below is a new recovery recommendation, not the original schedule.

1. Immediately restore any missing proposal/screenshots/activities and confirm organizer rules, sponsor requirements and deadline. Freeze P0 and choose the execution hardware.
2. Complete and test key-free startup, real speech input/output and document selection/conversion/email drafting with VAP.
3. Add correction, cancellation, trace/receipts, authorization and failure recovery. Test end to end using fictional sample documents.
4. Only after P0 works, attempt selected P1 improvements. Run a small pilot if time allows; record honest results.
5. Before submission, test a clean checkout, publish reproducible source and dependency notices, record a product-focused video under three minutes and export the pitch deck PDF. Confirm one submission per team and reserve time for upload/validation.
6. Mark release evidence explicitly: commit/release URL, deployed URL if any, actual model/checkpoint versions, test log, measured results, Wispr development evidence, video length, deck, and submission acknowledgment. None is currently recovered.

## Restart prompt

Continue VoiceBridge AI using this recovery document as the project memory. First distinguish recovered decisions, proposed implementation and missing history. Our final direction is a multilingual Indian voice-to-action PWA with FastAPI, pretrained speech providers, a registered workflow engine and Verified Action Protocol. Do not train a speech model or merge whole competing agent codebases. Protect the P0 document-to-email flow: speak in a supported language, clarify/select an authorized resume, convert a real DOCX to PDF, prepare an English .eml with verified attachment, handle Zoho-to-TCS correction, and truthfully report that it is not sent. Use a key-free baseline; Wispr runtime access is conditional. Keep local companion, billing, pairing, browser view and barge-in after P0; telephony/arbitrary GUI control are future work. Treat all design scores and model predictions as unmeasured. Inspect actual project files and execution evidence before claiming anything works. Recover missing RightCare, WorkOrder Voice, Round 1, original activities and truncated plan sections if provided; do not invent them. Reconfirm the reported 30 November 2026 11:59 PM IST deadline and authenticated competition rules. Make jury improvements without major architecture changes. Update this document with actual versions, decisions, tests and links as work progresses.

## Appendix A Available conversation record

The following preserves all returned message prose in chronological order. Rendering-only image widgets, empty controls and opaque search citation tokens are omitted; source URLs are retained. Citation tokens could not be resolved from this export. A truncation marker identifies each incomplete reply. This appendix provides detail beyond the recovery summary without implying the missing text has been recovered.

### Source turn 1 — Competitor research and technology gap analysis

Before finalizing prototype, understand what already exists. First major finding: several existing open-source projects are much closer to VoiceBridge than Siri/Google Assistant. Some already support voice-controlled computers, remote phone interaction, cross-app automation, offline speech processing and conversational interruptions. This does not invalidate idea; need precise understanding of where VoiceBridge could provide distinctive value.

Competitor 01 Open Interpreter 01 (https://github.com/openinterpreter/01): very high relevance. Natural voice commands, computer control, third-party software interaction, phone-based interaction, customizable AI models available; Tamil-first accessibility testing and Indian small-business workflows not established; verified action receipts needs investigation. VoiceBridge behind in developed voice-to-computer interaction ecosystem.

Competitor 02 OpenDex (https://getopendex.com/, https://github.com/wassgha/opendex): very high. Desktop voice companion, wake word, local Whisper transcription, configurable models, spoken responses, opt-in computer control via screen capture/mouse/keyboard, extensible skills. Behind in desktop companion maturity, local voice processing, extensible system controls.

Competitor 03 Microsoft UFO (https://github.com/microsoft/UFO): high. Multi-application Windows workflows, sandboxed desktop execution, UI understanding, cross-device coordination, Windows/Linux device-agent support. Behind in general-purpose desktop automation, execution infrastructure, research maturity.

Competitor 04 UI-TARS Desktop (https://github.com/bytedance/UI-TARS-desktop): high. Multimodal AI to understand graphical interfaces, Windows/macOS/browser support. Behind in visual understanding and general-purpose graphical application control.

Competitor 05 Browser Use (https://github.com/browser-use/browser-use, https://browser-use.com/): high. Natural-language browser tasks, remote browser execution, live browser view, website interaction. Behind in browser automation maturity, cloud execution, handling unfamiliar websites.

Competitor 06 Sonia Assistant (https://github.com/grigio/sonia-assistant): local speech processing, local AI reasoning, full-duplex audio, interruption handling, tool execution, configurable security controls; tested languages English and Italian. Behind in fully local conversational intelligence and interruption handling.

Established commercial competitors: Siri/Apple Intelligence/Voice Control, Gemini, ChatGPT, Microsoft Copilot, Android Voice Access. They are rapidly moving beyond answering questions; cannot claim they merely answer questions. Commercial comparison table: natural conversation, regional-language interaction, cross-app actions, native device control, browser automation, sensitive-action confirmation, dedicated Tamil shop billing (not established for them), voice-driven document-to-email workflow, public self-hostable codebase (VoiceBridge planned).

Indian competitors: Sarvam AI (https://www.sarvam.ai/, https://docs.sarvam.ai/) Indian-language speech recognition, translation, voice generation, enterprise conversational agents, code-mixed speech, tool integration, telephony, interruption. BHASHINI (https://bhashini.gov.in/) and VoicEra (https://github.com/COSS-India/VoicEra) reusable infrastructure for real-time speech recognition, speech generation, conversational AI, telephony; Apache 2.0; providers may require keys. Samran One (https://samranone.com/voice-billing-software/) Tamil/English/mixed voice billing, item/quantity extraction, bill review before saving — extremely similar to shopkeeper demo. VoiceKhata (https://voicekhata.com/compare/) 10 Indian languages including Tamil. Insor AI (https://www.insor.ai/solutions/voice-ai-agents), CellAssist (https://www.cellassist.ai/), Swarit (https://swarit.ai/) healthcare voice agents. Conclusion: Tamil voice billing alone cannot be presented as unique invention; we are not the first to break India's language/digital barriers using voice.

Master feature comparison table (documentation-based, not benchmarked). Innovation reality check: voice-controlled laptop, cross-app automation, AI operating graphical interfaces, AI operating websites, phone controlling computer, QR-based device connection, full-duplex conversation, barge-in, offline speech recognition, L... [TRUNCATED AT 20000 CHARS].

### Source turn 2 — Ready-made Indian-language voice solutions

Agreed to stop treating Tamil speech recognition as a problem to solve independently. Innovation is voice-to-action execution, not speech recognition/translation/synthesis. Reposition from Tamil-first to multilingual Indian digital assistant. Tamil remains one demo language alongside Hindi, English and others.

AI4Bharat (IIT Madras): IndicConformer (22 scheduled Indian languages, MIT), IndicTrans2 (translation), Indic Parler-TTS (20 Indian languages + English, Apache 2.0), IndicXlit (transliteration), Indic Speech2Speech. Links: https://models.ai4bharat.org/, https://github.com/AI4Bharat/IndicConformerASR, https://github.com/AI4Bharat/IndicTrans2, https://huggingface.co/ai4bharat/indic-parler-tts. Concern: significant download/computation requirements.

Project Vaani (IISc): SraVaani 1.0 — FastConformer TDT-CTC, 430M params, 65 languages, multilingual recognition, code-mixed speech, pretrained, self-hosting subject to terms. Links: https://vaani.iisc.ac.in/models, https://vaani.iisc.ac.in/models/sravaani. Verify checkpoint license, dependencies, latency, hardware.

Faster Whisper (https://github.com/SYSTRAN/faster-whisper): MIT, no mandatory API key, CPU/GPU, Python package. Optimized Whisper, CTranslate2, integrated VAD. Languages include Hindi, English, Bengali, Telugu, Marathi, Tamil, Urdu, Gujarati, Kannada, Malayalam, Punjabi, Assamese, Nepali and many more. Model support does not mean equal accuracy. Safest practical starting point: straightforward deployment, permissive license, no private API credentials.

Shruti (https://github.com/udgamlabs/shruti): compact ASR for Indian languages + English code-mixing (Hindi, Tamil, Marathi, Punjabi, Urdu); ~30 MB models; browser execution examples. Experimental optimization; verify licenses, browser compat, quality.

VoicEra (https://github.com/COSS-India/VoicEra): real-time speech recognition, TTS, conversational AI, telephony, provider adapters; Apache 2.0; modular; providers may require API credentials. Study architecture.

Other solutions table: Bodhan AI Indic-Transcribe (https://huggingface.co/bodhan-ai/indic-transcribe-core) 25 Indian languages, custom license/hosting conditions; Maya Transcribe (https://huggingface.co/maya-research/maya-transcribe) Hindi/Hinglish; Whisper.cpp (https://github.com/ggml-org/whisper.cpp) local/embedded; Sarvam (commercial); BHASHINI (service access); Pipecat (https://github.com/pipecat-ai/pipecat) conversational pipelines.

Comparison table: Faster Whisper vs IndicConformer vs SraVaani vs Shruti vs Sarvam across pretrained, Indian focus, coverage, English support, code-mixed, no API key, offline, download complexity, browser potential, license, hackathon suitability.

Languages to support: English, Hindi, Tamil, Telugu, Bengali, Marathi, Kannada prioritized; expose others as experimental. No hardcoded Tamil-only logic. Language-independent execution: common structured intent (e.g. create_invoice) regardless of spoken language. Example: rice, 1 kg, ₹60, total ₹60 — scripted illustration, not recognition evidence.

TTS: Indic Parler-TTS (20 Indian + English, Apache 2.0), Maya 2 Native (11 Indian + English, Apache 2.0 component terms), Mithi Flash (11 incl English, check licenses), Browser Speech Synthesis (device-dependent). Host chosen TTS on execution server.

Wispr Flow: mandatory voice-driven development + optional runtime transcription; supports several Indian languages; Tamil/Bengali require explicit language selection. Integrate runtime API if authorized; open-source engine ensures key-free judging (if permitted by rules).

Recommended stack: Faster Whisper (ASR), IndicConformer (backup), SraVaani (future), Shruti (future), IndicTrans2 (translation), Indic Parler-TTS (TTS), Mithi/Maya (backup), Pipecat (conversation), Wispr Flow (sponsor, conditional). Verify: actual recognition accuracy, CPU inference speed/memory, mixed-language speech, model download/redistribution conditions, spoken-response latency, Wispr runtime API access, whole pipeline starts without secret keys. Reuse pretrained multilingual speech technologies without training/fine-tuning. Project is no longer Tamil voice assistant; it is multilingual voice-to-action platform for Bharat.

### Source turn 3 — Final Round 2 prototype development master plan

Tagline: Speak your language. Let technology do the rest. Theme: Everyday Access for All. Product category: multilingual, voice-first, cross-application digital assistant. Prototype format: Universal responsive PWA + server-side execution engine + optional local desktop companion. Development approach: Wispr Flow-assisted development, pretrained open-source multilingual speech models, existing automation frameworks.

Part 1 — Product definition and scope. Final product vision: perform digital tasks through natural conversation in preferred language regardless of English proficiency, computer knowledge or physical ability. Language/knowledge/device/physical accessibility independence → digital independence.

Round 2 requirements and implementation strategy: working voice-first prototype (genuine mic + spoken replies); one complete end-to-end core flow (document-to-email); one official theme (Everyday Access for All); public GitHub repo (reproducible source); starts without secret keys (key-free baseline using local/open models); max 3-min video (product-focused demo); pitch deck PDF (problem, solution, users, dependencies, launch plan); optional live deployment (public HTTPS PWA); single submission per team (final release validation); Wispr Flow usage (actual voice-driven dev + conditional runtime integration); deadline 30 Nov 2026 11:59 PM IST per dashboard. Full authenticated rules and third-party reuse restrictions still need verification.

Final scope four levels:
P0 mandatory (release blocker): universal responsive website; multilingual speech input/output; contextual conversation; document search within authorized workspace; real PDF conversion; English email generation and attachment; VAP; execution trace and downloadable results; key-free startup; corrections, cancellation and graceful failure handling.
P1 (after P0): voice billing with real DB records; local desktop companion; Playwright browser execution window; secure phone-to-computer pairing; natural interruption and barge-in; public live deployment.
P2 (if time): Search and Maps navigation; healthcare facility discovery; workshop management; Teach Once Lite; document translation.
P3 (finale/industrial roadmap): live multilingual telephone conversations; advanced graphical computer control; fully offline intelligence; native mobile app; browser extension; arbitrary workflow learning.
First rule: no secondary feature compromises working flagship workflow.

Part 2 — Open-source integration strategy. Reuse: multilingual speech recognition, TTS, translation, VAD, browser automation, document conversion, desktop automation primitives, LLM inference, database. Develop ourselves: unified conversational experience, language-independent intent handling, device-adaptive execution, application selection, permission/confirmation engine, VAP, contextual corrections, recovery/audit receipts, accessible business workflows.

Existing projects and exact role table (Faster Whisper integrate; IndicTrans2 optional; Indic Parler-TTS integrate if latency acceptable; Pipecat integrate selectively; VoicEra study; Open Interpreter 01 study; OpenDex study; Playwright integrate; Browser Use optional enhancement; UFO future; UI-TARS future; Open Interpreter study restricted tool patterns). Do not combine complete codebases; integrate specific libraries and adopt patterns.

Part 3 — Final technology stack. Frontend React+TS+Vite, Tailwind, Lucide, PWA manifest+SW. Backend Python 3.11+FastAPI, Pydantic, Python state machine. Audio MediaRecorder, PyAV/FFmpeg, VAD, Pipecat selective. Recognition Faster Whisper multilingual small baseline; large-v3-turbo optional. Translation IndicTrans2 optional; Whisper speech-to-English fallback. TTS Indic Parler-TTS; eSpeak NG fallback. Reasoning optional LLM + key-free workflow engine; Qwen2.5-1.5B-Instruct investigated. Automation Playwright Chromium; LibreOffice headless; Python email; Chromium HTML-to-PDF; OpenPyXL. Business Decimal, SQLite, isolated workspaces, session state. Transport REST+optional WS; Pytest+Playwright; Docker+HTTPS reverse proxy; GitHub; Wispr Flow+Codex.

Model selection decisions: Faster Whisper multilingual small baseline (8-bit quantization CPU), large-v3-turbo optional, IndicConformer/SraVaani future, Wispr Flow conditional. IndicTrans2 distilled 200M MIT but gated downloads requiring token → don't make compulsory; use Whisper speech-to-English for supported commands, retain original transcripts, optionally IndicTrans2. Indic Parler-TTS 20 Indian + English Apache 2.0 but real-time performance must be tested; eSpeak NG fallback supports Hindi, Tamil, Telugu, Bengali, Marathi, Kannada; GPL obligations. Qwen2.5-1.5B-Instruct Apache 2.0 optional; don't assume reliable multilingual tool calls; mandatory baseline uses parameterized workflows with structured intent; LLM never gets unrestricted execution.

Part 4 — Complete system architecture. High-level: PWA (laptop/phone/tablet) → FastAPI gateway (session, audio upload, task APIs) → multilingual voice engine (Wispr Flow/Faster Whisper/translation/TTS) → VoiceBridge Core (intent/context/planning) → VAP (validation/permissions/confirmation/execution control) → execution router (server vs local companion) → verification/evidence (DB receipts/files/browser results/audit) → results (native speech, visual trace, downloadable outputs).

Execution environments: universal web (hosted server or local Docker; sample/uploaded files; server Chromium; no native app control; PDF/email/billing; no install with hosted URL; internet generally required) vs local companion (user's computer; authorized local workspace; local Chromium; limited native ops; same outputs; companion setup required; local ops may work offline). Same workflow definitions, tool contracts, verification rules.

Part 5 — Multilingual voice architecture. Pipeline: user speaks → audio capture/format detection → noise handling/VAD → speech provider router (Wispr or Faster Whisper) → original transcript + language + optional translation → language-independent structured intent → execute and verify supported workflow → generate response in selected language → play spoken result.

Language support: Verified (entire workflow tested), Experimental (models support but workflow not validated), Unavailable (required component not ready). Prioritize English, Hindi, Tamil then Telugu, Bengali, Marathi with consenting fluent testers.

Voice interaction modes: press to speak (P0), conversational session auto-listen (P0 if stable), barge-in (P1), wake word (P2), background listening (future). Browser restrictions may require initial mic permission/activation. Don't make full-duplex a dependency for initial working prototype.

Part 6 — Verified Action Protocol. Sequence: Understand → Plan → Validate → Clarify → Confirm → Execute → Verify → Report and recover. Structured tool interface: name, typed args, required capability, risk level, confirmation rule, verification checks. Illustrative convert_document_to_pdf contract with file_id resume_2026, output_name Resume_2026.pdf, capability document_conversion, risk workspace_write, no confirmation, verification output_exists/valid_pdf/page_count_positive. AI proposes; backend validates/executes; AI never supplies arbitrary shell commands.

Verification receipt: task_id, workflow, status, steps (action/status), artifacts, email_sent. Example steps select_document, convert_to_pdf, create_email_draft, validate_attachment; artifacts Resume_2026.pdf, Internship_Application.eml; email_sent false. Example schema, not actual execution; real receipt generated from tool results.

Action risk classification: Low (search/calculate/read approved sample files) auto within permissions; Workspace write (generate PDF, create draft) validate and preserve existing files; Business modification (save invoice, record payment) explicit confirmation; External action (send email, contact service, submit form) confirmation + authentication; Restricted (arbitrary shell, unauthorized files, autonomous financial transfers) block. Confirmation applies to exact current action/args; changes invalidate.

Part 7 — Actual features and workflows. Flagship workflow A document-to-email: user Hindi "मेरा रिज़्यूमे PDF में बदलकर Zoho में इंटर्नशिप के लिए अंग्रेज़ी में ईमेल तैयार करो." VoiceBridge: two resumes found, which one? User: second. File identified, DOCX converted to real PDF, English email prepared, actual PDF attachment verified. User: change Zoho to TCS. Update draft and re-verify. VoiceBridge: email prepared for TCS, not sent. Technical operations table [TRUNCATED].

### Source turn 4 — Pre-development jury evaluation and improvement audit

Before implementation, evaluate from judge/investor/engineer/end-user perspective. Objective: not change plan or add many features; identify improvements increasing selection chances while preserving architecture.

Proposed jury evaluation framework: 20 criteria (internal weighting, not official rubric). Scores current/potential out of 10:
Novelty 6/8.5; innovation 7/9; technical feasibility 7/9; scalability 7/9; practicality 8/9; usability 7.5/9.5; accessibility 8/9.5; social impact 8.5/9.5; commercial viability 6.5/8.5; sustainability 7/8.5; reliability 7/9; security 7.5/9; privacy 6.5/9; maintainability 8/9; interoperability 8/9; reproducibility 7/9.5; cost efficiency 7/8.5; personalization 5.5/9; voice-first experience 8/9.5; presentation potential 8.5/9.5. Current 72.5/100, improved target 90/100 (recalc 73.75/91). Subjective planning estimates, not measured scores or predicted results. Biggest opportunities: novelty, personalization, privacy, reproducibility, practical usefulness evidence.

Novelty assessment: features individually exist (multilingual voice recognition, AI computer control, browser automation, voice billing, voice translation, conversational interruptions, phone-to-computer control, workflow automation, permission-controlled actions). Innovation should focus on how capabilities work together to remove digital-literacy requirement.

Improvement 01 — Outcome-based intelligence: user expresses outcome without naming app. Conventional: open Word, convert, open email, attach, write message. VoiceBridge goal: "Help me apply for an internship at Zoho using my latest resume." → select supported operations → verified application draft. Current planner/registered workflow architecture already supports; expand intent patterns.

Improvement 02 — Evidence-backed task completion: inspectable Action Receipt (task_id, workflow, status, requested outcome, selected company, input/output languages, generated artifacts count, email delivery not sent, user authorization draft preparation only). Display on screen + download JSON/printable report. Minimal work since VAP records states. Novelty: make reliability visible to ordinary users.

Personal touch / human-centered intelligence. Lightweight Personal Context Layer (small preference store, not separate AI model) adapts communication and supported tasks. User preferences → Personal Context Layer → personalized conversation and execution. No vector DB, complex long-term memory or separate personalization model for hackathon; small settings object or SQLite table.

Adaptive assistance levels: beginner (unfamiliar with computers), business (frequent repetitive tasks), advanced (comfortable with tech). Beginner mode avoids jargon (MIME, browser contexts, API endpoints, JSON). Same backend. Improves accessibility without changing execution engine.

Personalization features: preferred language (P0), reply language separate (P0), speaking speed (P0), repeat last response (P0), beginner explanations (P0), frequently used tasks (P1), preferred applications (P1), remember approved settings opt-in (P1), personalized greetings (P2), permanent AI memory (future). Personalization transparent and controllable; don't silently retain resumes/speech/financial/contact info.

Technical feasibility: yes if scope kept and core first. Risk is integration reliability before deadline. Component feasibility table: responsive PWA very high (React); multilingual transcription high (Faster Whisper); spoken replies high (existing TTS); PDF conversion high (LibreOffice); email with attachment very high (Python email); contextual corrections high (state machine); action verification high (backend validation); voice billing high (structured extraction); general website automation medium (compatibility); local companion medium (OS permissions); full-duplex medium (audio integration); phone-to-laptop pairing medium (auth/networking); live telephone translation low (telephony); fully autonomous computer control low.

Improvement 03 — Provider readiness checks: before judge starts task, VoiceBridge knows which dependencies functioning. Use /api/health and /api/capabilities. If optional provider unavailable, core workflow remains functional.

Improvement 04 — Preload selected speech model: load during server init, expose readiness. Faster Whisper CPU with 8-bit quantization practical starting point; actual hardware/multilingual workload needs benchmarking.

Scalability: architecture advantage — UI, voice engine, reasoning engine, execution tools separated. Prototype-to-production: Stage 1 hackathon one app server (API/speech/tools/SQLite); Stage 2 pilot separate resource-intensive workers (API server, speech worker, task queue); Stage 3 industrial independently scalable (API replicas, speech workers, execution workers, PostgreSQL). Design for horizontal scaling without implementing now: FastAPI→multiple instances; Faster Whisper→dedicated inference workers; local task execution→distributed task queue; SQLite→PostgreSQL; local artifacts→object storage; Playwright contexts→isolated browser-worker pool; session storage→shared session DB; language providers→independently deployable services. SQLite single writer per DB file; write-intensive multi-server may require client-server DB. No Kubernetes/Redis/PostgreSQL/microservices for Round 2; avoid tightly coupling business logic to storage/execution infra.

Five dimensions of scalability: users (additional workers), languages (replaceable providers), applications (additional registered tools), devices (shared responsive frontend), industries (new validated workflow modules). More defensible than "millions of users because it's a website."

Cost efficiency: open-source reduces licensing/API deps but self-hosting AI not free (compute, storage, electricity, maintenance). Estimate from actual resource consumption. Illustrative operating-cost calculator (hypothetical, not quotation): monthly infra cost, monthly active users, tasks per user/month, task success rate slider 50-100 → monthly tasks, successful tasks, cost per active user, cost per successful task. For actual prototype, log inference duration, task duration, memory usage, completed task counts. These allow affordability discussion with evidence.

Usability/accessibility. First-time UX: dashboard may intimidate target users; elderly shouldn't need to understand execution trace/permissions. Improvement 06 — Simple mode and detailed mode, same backend. Simple mode for target audience; detailed for judges/devs/inspectors. Frontend presentation change, not major arch change.

Accessibility: WCAG 2.2 reference (keyboard operation, text alternatives, contrast, interaction target sizes, accessible status messages). Requirements: limited vision (spoken results, large text); limited mobility (voice confirmation/cancellation); hearing difficulties (written transcripts); speech difficulties (text input alternative); color-blind (icons/labels not just color); elderly (large mic, simple controls); low-literacy (spoken instructions, visual examples); noisy environments (repeat/correct/review); screen-reader (accessible names/status announcements); slow readers (adjustable speech speed/replay). Voice-first, not voice-only.

Security/privacy/responsible AI. AI agents introduce risks beyond chatbots (unauthorized tool use, excessive autonomy, prompt injection, privilege abuse — OWASP). VAP good starting point; add explicit tests not claims from architecture. Improvement 07 — user-visible permission controls: assistant gets only permissions needed for current task; document conversion tool doesn't need email send or unrelated dir read.

Privacy improvements table: raw mic recordings delete after processing unless retained; transcripts session-scoped default; uploaded resumes private isolated workspace; generated PDFs session-authorized downloads; business transactions persistent only within relevant business workspace; audit records minimize sensitive content; user preferences opt-in persistence; external provider requests disclose where processing occurs; session reset remove temporary data. Improvement 08 — Reset my session clears temporary conversation history, generated artifacts, uploaded files per documented retention policy. For public judging, provide fictional sample resumes/business records so nobody uploads private info. NIST AI RMF supports evaluating AI trustworthiness via governance, risk identification, measurement, management.

Reliability/error tolerance. Judge challenges and required behavior: unfamiliar accent → clarify; changes company mid-task → invalidate outdated plan; contradictory bill amounts → ask before saving; unsupported application → explain limitation; repeats confirmation → prevent duplicate execution; private files request → enforce workspace permissions; internet disconnect → report actual available ops; refresh webpage → recover authorized task state; switch device → preserve session only if safely paired; malicious instruction → block unauthorized action.

Improvement 09 — Three-part completion verification: Level 1 technical (did conversion/DB op complete?), Level 2 output (file exists, readable, attachment matches?), Level 3 intent (output matches requested company, selected resume, confirmed amount?). Technically valid PDF not necessarily correct PDF. Verify critical user-requested fields + technical success.

Confidence/clarification: avoid arbitrary AI confidence percentages unless calibrated/meaningful. Classify readiness by observable conditions: required fields present/unambiguous → proceed within permissions; multiple valid file matches → ask user select; missing required amount → ask; conflicting instructions → clarify; unsupported operation → explain limitation; critical external action → request confirmation. More useful and easier than confidence-estimation model.

Social impact/practical validation. Impact needs evidence; "help millions of Indians" is vision not measured result. Improvement 10 — mini user pilot: ~5-10 consenting participants with differing computer knowledge. Same task two approaches: traditional (locate resume manually, open doc software, convert to PDF, compose English email, attach, review) vs VoiceBridge (describe goal verbally, assistant selects tool, performs conversion, speak preferred language, assistant packages attachment, spoken/visual confirmation). Fictional documents, no actual sending. Measure independent completion.

Impact measurement dashboard: enter actual pilot results when available. Starting value [TRUNCATED].

### Source turn 5 — Documentation backup request + GitHub project

User asked to make a documentation of the project as backup so if data forgotten, recoverable. List all things needed: sources, examples, scenarios, open sources, voice model predictions, scores, test cases. Even if whole chat lost, recover all discussed. Make simple document. Then: "I'll okay make this a new project for now and understand the whole project also create a github project on this and make sure what else would I need for building this project."

So deliverables: recovery document (this file), GitHub project, and guidance on what else needed to build.

## What else is needed to build (guidance)

Hardware/infra: execution host with enough RAM/CPU for Faster Whisper small (CPU baseline) + optional TTS; HTTPS for PWA mic access; Docker for reproducibility.

Software/tools: Node.js (frontend), Python 3.11 (backend), FFmpeg/PyAV, LibreOffice headless, Playwright Chromium, Docker, git, gh CLI.

Accounts/credentials (optional, conditional): Wispr Flow API access (if permitted), Hugging Face token for gated models (IndicTrans2) — but must not be mandatory for judges; Sarvam/BHASHINI if used.

Data: fictional sample resumes (DOCX) and business records; no private data in demos.

Testing: Pytest (backend), Playwright (cross-browser), manual multilingual voice tests with consenting speakers, clean-checkout verification.

Documentation: README with key-free setup, capability/language matrix, license notices, demo guide, dependency pins.

Submission artifacts: <3-min product video, pitch deck PDF, public GitHub repo, optional HTTPS PWA deploy.

License review: exact versions/checkpoints of all models (Faster Whisper, IndicConformer, IndicTrans2, Indic Parler-TTS, SraVaani, Shruti, Bodhan, Maya, Whisper.cpp, Maya 2 Native, Mithi Flash, Qwen2.5, eSpeak NG) and reused projects (Open Interpreter 01, OpenDex, UFO, UI-TARS, Browser Use, Sonia, Open Interpreter, Pipecat, VoicEra, Playwright) before distribution.

## Status labels legend

DECIDED = latest recovered plan; PLANNED = proposed work; CONDITIONAL = dependent on access/time/testing; UNMEASURED = no experimental evidence; UNRECOVERED = unavailable source detail. None implies implementation.
filePath: /home/yogeeshwaran/Projects/voicebridge-ai/docs/RECOVERY.md