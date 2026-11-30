# Text-first pitch deck outline

Suggested six pages. Export to a text-selectable PDF before submission. This is an outline, not a claim of traction or a completed submission.

## 1. Problem and solution

VoiceBridge AI: a brief, a reviewed draft, and a document ready to share.

People doing hands-on work often have rough facts but still need to structure, revise, and format a handover, letter, resume, or bill. VoiceBridge accepts a spoken or typed brief, asks for essential missing context, creates an editable draft, proposes revisions for approval, and exports DOCX/PDF. Equipment handover is a demonstrated unfamiliar document type, not a preset template.

## 2. Who it is for and how large the opportunity could be

Initial user hypothesis: maintenance teams, small service businesses, and students preparing practical documents. These are candidate users, not validated customers.

Pilot proposal, pending founder approval: 10 maintenance/service teams and 20 students. At an assumed five documents per team per week and two per student, that is 90 documents/week of pilot capacity. This is planning arithmetic, not measured demand or a market-size claim. Do not invent a national TAM. Interview these users, measure repeat usage, then build a defensible bottom-up opportunity estimate.

## 3. Working prototype and evidence

Show the release verification report and real downloaded files. The verified flow uses actual local `qwen3:8b` output for a handover, resume, and itemized invoice, with approved factual revisions and DOCX/PDF text checks. Bill amounts use Python Decimal arithmetic rather than model arithmetic. Include only the final release test counts from `VERIFICATION.md`.

Distinguish automated typed input, mocked speech, and real physical speech. Do not claim native Wispr Flow integration, physical language validation, user adoption, or audible playback without evidence.

## 4. Dependencies, cost, and failure behavior

React + FastAPI; Ollama with a roughly 5.2 GB `qwen3:8b` model; LibreOffice/Poppler for document conversion; Docker Compose for startup; browser speech recognition and synthesis as the live voice input/output, with a separate optional CPU/int8 Faster Whisper recorded-audio service. Only the base speech model was benchmarked on an eleven-second English recording. The main app starts without optional speech packages or weights. Wispr Flow may type into standard fields as a separate OS tool, but actual use must be evidenced separately.

The tested machine is Apple Silicon with 24 GB RAM and GPU-backed local inference. The model has no per-request API fee, but hardware, electricity and support still cost money. Browser speech may depend on a vendor service. If model availability, cost or latency becomes a problem, manual editing and exports remain usable. If dictation fails, typing remains usable. Preview pagination can differ from exported documents. Generated content always needs review.

## 5. Launch and growth plan (proposal)

Recruit the small pilot through maintenance/service contacts and college project groups. Provide one guided handover demo and a quick-start guide. Measure completed exports, factual corrections per document, time to first export, repeat weekly use and speech failure rates. Compare against the users' existing process before claiming time savings.

Grow through team referrals and user-requested workflows once correctness and repeat usage are established. Pricing, hosting and distribution choices remain product decisions; none are claimed as launched.

## 6. What exists now and what comes next

Now: a persistent floating assistant with immediate activation feedback, distinct microphone/application status, contextual intent routing using the existing Qwen model, approval/reject/redo/undo controls, configurable in-page wake phrase, a continuous conversation state machine, accumulated final/interim dictation with explicit long-dictation completion, synthesis isolation and automatic follow-up, key-free local drafting, focused follow-ups, review-before-apply revisions, exact bill calculations, validated DOCX/PDF exports and action receipts. Optional Faster Whisper base actually transcribed a real recorded English sample; physical speech quality is not certified. Public source and a one-command main-screen startup.

Before submission: record genuine speech/Wispr usage if required, verify the real microphone languages and audible playback if claiming them, upload a <=3-minute YouTube video, export this deck as PDF, check the current authenticated deadline and submit once. A public hosted live demo is optional and has not been deployed.
