import {completion,joinSpeech,normalizePhrase,voiceControl,wakeCommand,configuredWake,type Recognizer,type SpeechResult} from './speech';
export type VoiceState='Disabled'|'Standby'|'Listening'|'Processing'|'Speaking'|'Paused'|'Error';
export type VoiceSettings={language:string;responseLanguage:string;wakePhrases:Record<string,string>;mode:'conversation'|'dictation';silenceMs:number;autoSubmit:boolean;autoFollowup:boolean;standbyMs:number;muted:boolean};
export const defaultVoiceSettings:VoiceSettings={language:'en-IN',responseLanguage:'en-IN',wakePhrases:{'en-IN':'Hey VoiceBridge','hi-IN':'हे वॉइसब्रिज','ta-IN':'ஹே வாய்ஸ்பிரிட்ஜ்'},mode:'conversation',silenceMs:8000,autoSubmit:true,autoFollowup:true,standbyMs:90000,muted:false};
export type VoiceSnapshot={state:VoiceState;enabled:boolean;finalText:string;interimText:string;recoveryText:string;micState:'off'|'starting'|'listening'|'error';activation:number;lastHeard:string;localAction:string;message:string;lastResponse:string};
type Dependencies={create:()=>Recognizer|null;change:(snapshot:VoiceSnapshot)=>void;command:(text:string)=>Promise<string>;cancel:()=>void;discardPending?:()=>void;speak?:(text:string,language:string,end:()=>void,error:()=>void)=>void;stopSpeech?:()=>void;reset?:()=>void;stopCapture?:()=>void};
export class VoiceSession {
 settings:VoiceSettings; snapshot:VoiceSnapshot={state:'Disabled',enabled:false,finalText:'',interimText:'',recoveryText:'',micState:'off',activation:0,lastHeard:'',localAction:'',message:'Microphone disabled.',lastResponse:''};
 private recognition:Recognizer|null=null;private epoch=0;private operation=0;private silence?:ReturnType<typeof setTimeout>;private inactivity?:ReturnType<typeof setTimeout>;private restart?:ReturnType<typeof setTimeout>;private speechTimer?:ReturnType<typeof setTimeout>;private quickSink:((text:string)=>void)|null=null;private restarts:number[]=[];private completedSpeech=0;
 constructor(settings:VoiceSettings,private deps:Dependencies){this.settings=settings;}
 private emit(){this.deps.change({...this.snapshot});}
 private state(state:VoiceState,message:string){this.snapshot.state=state;this.snapshot.message=message;this.emit();}
 configure(settings:VoiceSettings){const languageChanged=settings.language!==this.settings.language;this.settings=settings;clearTimeout(this.silence);if(languageChanged&&this.snapshot.enabled){this.operation++;this.completedSpeech++;this.clearTimers();this.deps.stopSpeech?.();this.deps.cancel();this.abortRecognition();this.snapshot.interimText='';this.state('Standby','Language changed. Waiting for your configured wake phrase.');this.startRecognition();}this.armInactivity();if(this.snapshot.state==='Listening')this.armSilence();}
 private clearTimers(){clearTimeout(this.silence);clearTimeout(this.inactivity);clearTimeout(this.restart);clearTimeout(this.speechTimer);}
 private abortRecognition(){this.snapshot.micState='off';this.epoch++;clearTimeout(this.restart);const r=this.recognition;this.recognition=null;if(r){r.onresult=null;r.onend=null;r.onerror=null;r.onspeechstart=null;r.onspeechend=null;try{r.abort();}catch{/* Already ended. */}}}
 enable(){this.disable(false);this.snapshot.enabled=true;this.restarts=[];this.state('Standby','Waiting for the wake phrase in this open page.');this.startRecognition();}
 disable(notify=true){this.snapshot.enabled=false;this.operation++;this.completedSpeech++;this.quickSink=null;this.clearTimers();this.abortRecognition();this.deps.stopSpeech?.();this.deps.cancel();this.snapshot.interimText='';this.snapshot.state='Disabled';this.snapshot.message='Microphone disabled; recognition and automatic restarts stopped.';if(notify)this.emit();}
 pause(){this.operation++;this.completedSpeech++;this.clearTimers();this.abortRecognition();this.deps.stopSpeech?.();this.deps.cancel();this.state('Paused','Paused. Pending work stopped; completed exports remain.');}
 cancelPending(){this.pause();this.deps.discardPending?.();}
 resume(){if(!this.snapshot.enabled){this.enable();return;}this.restarts=[];this.state('Standby','Resumed. Waiting for your wake phrase.');this.startRecognition();}
 sleep(){this.operation++;this.completedSpeech++;this.clearTimers();this.abortRecognition();this.deps.stopSpeech?.();this.deps.cancel();this.snapshot.finalText='';this.snapshot.interimText='';if(this.snapshot.enabled){this.state('Standby','In standby. Say your wake phrase to continue.');this.startRecognition();}else this.state('Disabled','Microphone disabled.');}
 activate(){if(!this.snapshot.enabled)return;this.state('Listening',this.settings.mode==='dictation'?'Extended dictation: pauses never submit. Say end dictation or use Submit.':'Listening. Say submit instruction, or pause for the configured tolerance.');this.armInactivity();}
 setTranscript(text:string){this.snapshot.finalText=text;this.snapshot.interimText='';clearTimeout(this.silence);this.emit();this.armInactivity();}
 clear(){this.snapshot.finalText='';this.snapshot.interimText='';this.snapshot.recoveryText='';clearTimeout(this.silence);this.emit();}
 reset(){this.deps.cancel();this.deps.reset?.();this.clear();this.snapshot.lastResponse='';this.sleep();}
 quickDictate(sink:(text:string)=>void){this.disable(false);this.snapshot.enabled=true;this.quickSink=sink;this.state('Listening','Push-to-talk dictation. Finalized text is appended; press Finish dictation to stop.');this.startRecognition();}
 finishQuick(){this.quickSink=null;this.disable();}
 setRecovery(text:string){this.snapshot.recoveryText=text;this.emit();}
 keepRecovery(){this.snapshot.finalText=joinSpeech(this.snapshot.finalText,this.snapshot.recoveryText);this.snapshot.recoveryText='';this.emit();}
 private armInactivity(){clearTimeout(this.inactivity);if(this.snapshot.enabled&&this.snapshot.state==='Listening'&&!this.quickSink){this.inactivity=setTimeout(()=>{if(this.snapshot.interimText||this.snapshot.finalText){this.abortRecognition();this.state('Standby','Inactivity reached. Unsubmitted text is preserved; wake to continue or edit and submit.');this.startRecognition();}else this.sleep();},this.settings.standbyMs);}}
 private armSilence(){clearTimeout(this.silence);this.armInactivity();if(this.settings.mode!=='conversation'||!this.settings.autoSubmit||this.quickSink)return;this.silence=setTimeout(()=>{if(this.snapshot.state==='Listening'&&this.snapshot.finalText.trim()&&!this.snapshot.interimText.trim())void this.submit();},this.settings.silenceMs);}
 private startRecognition(){if(!this.snapshot.enabled||this.recognition||['Speaking','Paused','Error','Disabled'].includes(this.snapshot.state))return;let r:Recognizer|null;
  try{r=this.deps.create();}catch{r=null;}if(!r){this.state('Error','Browser speech recognition is unavailable. Use typed text, push-to-talk in a supported browser, or the recorded-audio provider.');return;}
  this.recognition=r;this.snapshot.micState='starting';this.emit();const token=++this.epoch;const seen=new Set<number>();r.lang=this.settings.language;r.continuous=true;r.interimResults=true;r.maxAlternatives=1;
  const live=()=>this.snapshot.enabled&&this.recognition===r&&this.epoch===token;
  r.onstart=()=>{if(live()){this.snapshot.micState='listening';this.emit();}};
  r.onresult=(event:SpeechResult)=>{if(!live()||this.snapshot.state==='Speaking')return;this.snapshot.micState='listening';let interim='';const first=event.resultIndex??0;
   for(let i=0;i<event.results.length;i++){const result=event.results[i];const text=result[0]?.transcript||'';if(result.isFinal===false){interim=joinSpeech(interim,text);continue;}if(i<first||seen.has(i))continue;seen.add(i);this.restarts=[];this.final(text);if(!live())return;}
   if(this.snapshot.state==='Listening'){this.snapshot.interimText=interim;this.emit();this.armSilence();}
  };
  r.onspeechstart=()=>{if(live()){clearTimeout(this.silence);this.armInactivity();}};
  r.onspeechend=()=>{if(live())this.armSilence();};
  r.onerror=(event)=>{if(!live())return;const error=event?.error||'unknown';if(error==='no-speech'||error==='aborted')return;
   this.abortRecognition();this.clearTimers();if(error==='not-allowed'||error==='service-not-allowed'||error==='audio-capture'){this.state('Error','Microphone permission denied or microphone unavailable. Enable permission in browser site settings, then Retry voice; typing and recorded-file upload still work.');}
   else{this.state('Error',`Speech provider error (${error}). Your transcript is preserved. Retry voice, use push-to-talk, or recorded audio.`);}
  };
  r.onend=()=>{if(!live())return;this.recognition=null;this.snapshot.micState='off';this.epoch++;if(this.snapshot.interimText){this.snapshot.recoveryText=joinSpeech(this.snapshot.recoveryText,this.snapshot.interimText);this.snapshot.interimText='';}if(this.quickSink){this.quickSink=null;this.snapshot.enabled=false;this.state('Disabled','Push-to-talk ended. Finalized speech was appended; you can type or dictate more.');return;}
   const now=Date.now();this.restarts=this.restarts.filter(time=>now-time<15000);this.restarts.push(now);if(this.restarts.length>4){this.clearTimers();this.state('Error','Speech provider repeatedly ended. Automatic restart paused to protect your microphone. Retry voice or use recorded audio.');return;}
   // Keep both finalized text and any unfinished interim text visible across an end.
   this.snapshot.message='Speech provider ended; reconnecting without submitting your text.';this.emit();this.restart=setTimeout(()=>this.startRecognition(),400*this.restarts.length);
  };
  try{r.start();}catch{this.abortRecognition();this.clearTimers();this.state('Error','Could not start recognition. Retry voice or use typed/recorded input.');}
 }
 private final(text:string){if(!text.trim())return;if(this.quickSink){this.snapshot.finalText=joinSpeech(this.snapshot.finalText,text);this.snapshot.interimText='';this.emit();this.quickSink(text.trim());return;}
  if(this.snapshot.state==='Standby'){const phrase=this.settings.wakePhrases[this.settings.language]||'Hey VoiceBridge';const rest=configuredWake(text,phrase);if(rest===null)return;this.snapshot.activation++;this.snapshot.localAction='WAKE_DETECTED';this.snapshot.lastHeard=text;if(!this.snapshot.finalText)this.clear();this.activate();if(rest)this.final(rest);return;}
  const control=voiceControl(text);
  if(this.snapshot.state==='Processing'){if(control==='cancel'||control==='stop'||control==='sleep')this.control(control);return;}
  if(this.snapshot.state!=='Listening')return;
  if(control){this.snapshot.lastHeard=text;this.control(control,text);return;}
  const complete=completion(text);this.snapshot.finalText=joinSpeech(this.snapshot.finalText,complete??text);this.snapshot.interimText='';this.emit();this.armSilence();if(complete!==null)void this.submit();
 }
 private control(command:string,original=''){this.snapshot.localAction='ASSISTANT_CONTROL';this.snapshot.lastHeard=original||command;
  if(command==='intent'){const modePhrase=normalizePhrase(original);if(this.snapshot.finalText.trim()&&['finish dictation','stop dictation'].includes(modePhrase)){void this.submit();return;}if(this.snapshot.finalText.trim()&&['new instruction','start dictation','begin dictation'].includes(modePhrase)){this.snapshot.message='Your current words are preserved. Submit them or Clear dictation before switching modes.';this.emit();return;}void this.process(original);return;}
  if(command==='sleep'){this.sleep();return;}
  if(command==='stop'||command==='cancel'){if(command==='cancel')this.deps.discardPending?.();this.operation++;this.completedSpeech++;this.deps.cancel();this.deps.stopSpeech?.();clearTimeout(this.silence);clearTimeout(this.speechTimer);this.state(this.snapshot.enabled?'Listening':'Disabled','Stopped pending work. Your draft and completed exports are unchanged.');this.armInactivity();return;}
  if(command==='clear'){this.clear();this.state(this.snapshot.enabled?'Listening':'Disabled','Dictation cleared. The document is unchanged.');return;}
  if(command==='again'){this.operation++;this.deps.cancel();this.deps.reset?.();this.clear();this.activate();return;}
  if(command==='repeat'){this.repeat();return;}
  if(command==='submit'){void this.submit();return;}
  if(command==='settings'){this.respond('Use the voice settings controls to change language or wake phrase. Settings were not added to your document.');return;}
  const text={read:'read the document',pdf:'download as pdf',word:'download as word',apply:'apply proposal',reject:'reject proposal'}[command];if(text)void this.process(text);
 }
 async submit(){const typed=this.snapshot.finalText;const control=voiceControl(typed);if(control&&control!=='submit'){this.snapshot.finalText='';this.control(control,typed);return;}if(this.snapshot.recoveryText){this.snapshot.message='Review unconfirmed words from the reconnect: Keep recovered words or clear that field before submitting.';this.emit();return;}const text=this.snapshot.finalText.trim();if(!text||this.snapshot.state==='Processing'||this.snapshot.state==='Speaking')return;this.snapshot.interimText='';await this.process(text);}
 async instruction(text:string){if(this.snapshot.state==='Processing')return;await this.process(text);}
 private async process(text:string){this.snapshot.localAction='';this.snapshot.lastHeard=text;const id=++this.operation;clearTimeout(this.silence);clearTimeout(this.inactivity);this.state('Processing','Processing the completed instruction; interim speech is never sent.');
  try{const response=await this.deps.command(text);if(id!==this.operation)return;this.snapshot.finalText='';this.snapshot.interimText='';this.respond(response,voiceControl(text)==='read');}
  catch(error){if(id!==this.operation)return;this.respond(error instanceof Error?error.message:'The action failed. Your completed work is preserved.');}
 }
 respond(text:string,force=false){this.snapshot.lastResponse=text;this.emit();if(!this.snapshot.enabled&&!force){this.state('Disabled',text);return;}if(this.settings.muted||!this.deps.speak){this.afterSpeech();return;}
  this.deps.stopCapture?.();this.abortRecognition();this.state('Speaking',text);const token=++this.completedSpeech;let finished=false;const end=()=>{if(finished||token!==this.completedSpeech)return;finished=true;clearTimeout(this.speechTimer);this.afterSpeech();};
  this.speechTimer=setTimeout(()=>{if(token!==this.completedSpeech)return;this.completedSpeech++;this.deps.stopSpeech?.();this.state('Paused','Speech output did not finish. Text response remains available; Resume when ready.');},Math.max(30000,Math.min(300000,text.length*110)));
  this.deps.speak(text,this.settings.responseLanguage,end,()=>{this.snapshot.message='Speech output unavailable. Read the text response.';end();});
 }
 private afterSpeech(){if(!this.snapshot.enabled){this.state('Disabled','Response complete. Microphone remains disabled.');return;}this.state(this.settings.autoFollowup?'Listening':'Standby',this.settings.autoFollowup?'Listening for your next instruction.':'Waiting for the wake phrase.');this.startRecognition();this.armInactivity();}
 repeat(){if(this.snapshot.lastResponse)this.respond(this.snapshot.lastResponse,true);else this.respond('There is no previous response yet.');}
 mute(value:boolean){this.settings={...this.settings,muted:value};if(value&&this.snapshot.state==='Speaking'){this.completedSpeech++;clearTimeout(this.speechTimer);this.deps.stopSpeech?.();this.afterSpeech();}}
}
