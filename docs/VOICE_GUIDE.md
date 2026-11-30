# Voice assistant operation and physical test checklist

## Enable once and converse

Open the app in Chrome on localhost or HTTPS. Select the input language, then **Enable Voice Assistant** and grant microphone permission yourself. No microphone is opened on page load. In Standby say **Hey VoiceBridge** followed by your instruction in the same utterance, or say the phrase and then the instruction. The default also accepts the provider's spacing variant “Hey Voice Bridge”.

For example: “Hey VoiceBridge, prepare a document, submit instruction.” The assistant asks what it should cover; speak the answer and finish with “submit instruction”. Review the proposed draft and say “apply proposal”. Then say “Change only the inspection time to 14:30, submit instruction”. Review and approve that revision before exporting. Recognition is automatically reopened after the response if automatic follow-up is enabled. No additional microphone click is needed for normal turns while the provider permits it.

**Conversation mode:** finalized speech is submitted after the selected silence tolerance (default eight seconds), or an explicit completion phrase. Interim text is displayed but never submitted to Qwen. Ongoing interim speech prevents silence submission. Manual edits to the transcript cancel an already-armed silence timer.

**Extended dictation:** pauses never submit. Speak all notes, review the accumulated final text, and say **end dictation** / **submit instruction**, or use the Submit button. The local model's existing input limits still apply; very long captured text can be manually edited or inserted in the document instead of sent as an oversized brief. Unfinished words on a provider disconnect appear in a separate review field: confirm or discard them rather than silently treating them as final.

**Inactivity:** default 90 seconds. Return to Standby without submitting; unsubmitted text remains visible. Wake to continue, or clear it before a different instruction. The settings allow a longer timeout. **Push-to-talk:** the existing Start dictation / Speak revision instructions buttons append all finalized results to their destination and end when the provider ends or Finish dictation is selected.

## Controls

| English | Hindi alias | Tamil alias |
| --- | --- | --- |
| Stop | रुको | நிறுத்து |
| Cancel | रद्द करो | ரத்து செய் |
| Go to sleep | सो जाओ | தூங்கு |
| Start again | फिर से शुरू करो | மீண்டும் தொடங்கு |
| Clear dictation | डिक्टेशन साफ करो | உரையை அழி |
| Repeat that | दोहराओ | மீண்டும் சொல் |
| Read the document | दस्तावेज पढ़ो | ஆவணத்தை படி |
| Download as PDF | पीडीएफ डाउनलोड करो | பிடிஎஃப் பதிவிறக்கு |
| Download as Word | वर्ड डाउनलोड करो | வேர்ட் பதிவிறக்கு |
| Apply proposal | लागू करो | வரைவை ஏற்றுக்கொள் |
| Reject proposal | अस्वीकार करो | வரைவை நிராகரி |
| Submit instruction | निर्देश भेजो | கட்டளையை அனுப்பு |

These are explicit software aliases, not evidence of physical language recognition quality. English controls also work through the editable transcript. Commands must match the complete control utterance; words such as “stop valve inspection” are document content, not the Stop command. End-of-instruction phrases are reserved when used as a suffix. Standby accepts the configured wake phrase only at the start of the utterance, with complete words; unrelated speech is discarded.

Wake phrases are stored per input language in browser localStorage. Change one under Voice settings and use **Test wake phrase** with a typed example. This tests normalization and matching, not microphone accuracy. Preferences survive reload; microphone activation does not. Response speech language selects the browser voice language; it does not guarantee document translation or that an OS voice is installed.

## Privacy and browser restrictions

The browser recognition provider may process enabled-page audio remotely, including while it listens for the wake phrase. This is speech-recognition-based matching, not an always-on local wake-word model. Standby transcripts are not saved or sent to Qwen. The app does not listen system-wide or when the page is hidden: hiding the page pauses it. Resume is explicit after that pause or a provider error.

Recognition is aborted before synthesis and reopened only after output completes. There is no full-duplex voice barge-in while the assistant is speaking. Use **Stop assistant**, mute, or **Disable microphone** during playback. Spoken Stop/Cancel works when the recognizer is listening, including cancellation controls during Processing. Cancel stops pending browser work; it does not reverse approved edits or delete completed downloads. Disable releases browser recognition and any recorded-audio tracks and stops restart timers. Restart attempts without meaningful results are rate-limited; repeated provider failures lead to Error with recovery options.

Chrome/network/platform policy may still require a user gesture to retry recognition, permit audio output, or allow multiple automatic downloads. A visible text response and manual controls remain available. Nothing in these tests proves background listening, offline browser recognition, physical speech accuracy, or audible playback.

## Recorded-audio fallback

The optional Faster Whisper service transcribes an uploaded or explicitly recorded clip, with a language hint for English/Hindi/Tamil. It is a recorded-audio review flow, not continuous wake listening. Record only after selecting Record audio. Stop and transcribe, review the transcript, then Submit instruction. Stop/disable/cancel releases recording tracks. Uploads are limited to 20 MB and recordings to five minutes; the service reads bytes in memory and does not retain audio files. Model files are downloaded only by an explicit setup command. Missing provider packages or weights do not affect the main app.

The real recorded benchmark used an eleven-second English JFK clip from whisper.cpp, not a user's microphone or an Indian-language accuracy corpus. Base is the only downloaded speech model. The small model and physical Hindi/Tamil/Indian English quality have not been benchmarked. Browser recording formats depend on the platform; the benchmark and file-upload evidence identify the actual tested format.

## Owner physical test (about two minutes per language)

1. Use Chrome on the displayed app URL. Note OS, Chrome version, selected input language and response language. Turn speakers on, keep speaker volume moderate, and grant the microphone prompt. Verify that the microphone indicator appears only after Enable.
2. In Standby, speak unrelated words: no activation. Then speak the configured phrase and a short instruction in one utterance. Confirm no command words were lost. For Hindi/Tamil, configure the phrase as the provider actually recognizes it; do not assume an English spelling will be returned.
3. In Extended dictation, speak three sentences with a 10-second natural pause. Check every final sentence, interim replacement and lack of duplication. Say end dictation. Confirm the intended instruction, not interim fragments, reaches the workflow.
4. Answer a clarification aloud. **Actually listen** to the response. Report whether it was audible and intelligible in the selected language, and whether listening resumed without clicking. If speech output is blocked or the correct OS voice is absent, report that as a failure/limitation.
5. Apply a draft, revise one specific fact aloud, approve it, read the document, and request both exports aloud. Open the real files and check the approved value. Do not count the download request receipt alone as a saved-file check.
6. Say go to sleep, then wake again. Disable microphone and verify the browser microphone indicator turns off and does not reappear. Test the recorded-audio fallback separately if desired. Record failures and provider error codes; do not convert mocked tests or recorded fixtures into physical passes.

Record results as: date / browser version / language / wake phrase / captured words / long pause result / audible response / automatic follow-up / exports / resource release / failures. Physical checks stay **unverified** until somebody actually performs and reports them. Actual Wispr Flow use is a separate owner activity; ordinary editable inputs are compatible, but this app has no invented Wispr API or provenance badge.

## Floating conversation panel

The VoiceBridge orb stays at the bottom of the page while you edit. Grey Standby means enabled wake detection; Disabled means capture is off. A purple ring expands immediately when the wake prefix matches, before interpretation. Blue/teal state-driven waves indicate instruction/dictation capture; amber processing, indigo speech, purple question/review and green completed action are separate application states. The microphone line reports the actual recognition lifecycle, independently of processing. These waves are not amplitude measurements. Reduced-motion preferences disable animation.

Open the orb for the live transcript; secondary session/privacy controls are expandable. Completed instructions automatically reveal their interpretation/review feedback. Open it for **What I heard**, **What I understood**, **Intended action**, live final/interim text and the current question. Collapse keeps the session enabled; **Close assistant**, **Mic off** or Escape stops capture and restart. On phones the panel scrolls above its bottom dock. Collapse it to expose editor/export controls underneath.

Short explicit controls use whole-utterance matching. Other completed instructions go through the same local Qwen model as drafting, with the pending question, proposed document and recent active-session context. Only a validated category can reach predefined document actions. Standby speech and interim words do not go to Qwen. Quoted controls inside a content instruction are content, not commands. Recognition errors and model errors preserve captured words and the approved document.

The assistant distinguishes general instructions, literal extended dictation, clarification answers and pending-revision review. Say **start dictation** for literal content; use **end dictation** to submit it, then **new instruction** for conversation mode. An ambiguous instruction asks a focused question. Generated drafts and revisions require approval. While a proposal is pending, additional facts or corrections revise that proposal, preserving the approved document. **Accept/confirm/apply**, **reject**, **redo/correct**, **undo revision** and **download both formats** also have visible controls. Redo keeps the earlier instruction and asks only what needs correction. Undo restores up to 20 locally saved approved-edit snapshots; it cannot delete completed downloads. Reset clears conversational context, not the approved document.

### Owner physical retest (about two minutes)

1. In foreground Chrome select the actual spoken language, Enable once, then say “Hey VoiceBridge, help me create an internship application, submit instruction.” Report whether the purple activation is obvious and the microphone label matches your experience.
2. Answer its company question aloud. Supply your student/skills facts, finishing each turn with “submit instruction.” Report missing/duplicated words and whether listening resumes without a click.
3. Say “Make it more professional, submit instruction,” then “Actually change the company to TCS, submit instruction.” Check the proposal preserves your other facts. Say “reject,” then try another revision and “yes, apply it.” Try “redo,” give one corrected fact, and approve. Try “undo revision.”
4. Say “download both formats”; open both files and check the approved facts. Say “go to sleep,” verify Standby, then Mic off and verify capture stops.
5. Report whether you actually heard responses, the exact language used, and any recognition errors. Repeat long dictation only if time permits: choose Extended dictation, speak several sentences with natural pauses, then explicitly submit.

Automated recognition and synthesis fixtures are not physical evidence. The owner reported only that dictation was somewhat better and that visual/intent/review feedback was insufficient before this floating-panel upgrade. No unreported language, wake success, hands-free resumption or audible playback is certified.

Input limits: each interpreted utterance/brief supports 6,000 characters; local model revision supports a 12,000-character body. Split very long notes into completed turns, or use the manual editor (up to 50,000 body characters). Oversized model requests fail without replacing the document; retained transcripts can be edited or copied manually. A long recognition session does not remove these model-input limits.
