export type SpeechResult = {resultIndex?: number; results: ArrayLike<ArrayLike<{transcript:string}> & {isFinal?:boolean}>};
export interface Recognizer {
 lang:string; continuous?:boolean; interimResults?:boolean; maxAlternatives?:number;
 onresult:((event:SpeechResult)=>void)|null; onerror:((event?:{error?:string})=>void)|null; onend:(()=>void)|null;
 onspeechstart?:(()=>void)|null; onspeechend?:(()=>void)|null; onstart?:(()=>void)|null;
 start():void; abort():void; stop?():void;
}
type VoiceWindow=Window & {SpeechRecognition?:new()=>Recognizer; webkitSpeechRecognition?:new()=>Recognizer};
export function browserRecognizer(){const browser=window as VoiceWindow;return browser.SpeechRecognition??browser.webkitSpeechRecognition;}
export function companyFromCommand(command:string){const normalized=command.trim().replace(/[.!?]$/, '');return normalized.match(/^(?:change (?:the )?company to|change .+? to) (.+)$/i)?.[1]??normalized.match(/\binternship\b.*?\b(?:at|with|to|for) (.+)$/i)?.[1]??'';}
export function normalizePhrase(value:string){return (value.normalize('NFKC').toLocaleLowerCase().match(/[\p{L}\p{M}\p{N}]+/gu)||[]).join(' ');}
export function wakeCommand(text:string,phrase:string):string|null {
 const parts=[...text.normalize('NFKC').matchAll(/[\p{L}\p{M}\p{N}]+/gu)];
 const wanted=normalizePhrase(phrase).split(' ').filter(Boolean);
 if(!wanted.length||parts.length<wanted.length)return null;
 if(!wanted.every((word,i)=>word===parts[i][0].toLocaleLowerCase()))return null;
 const end=parts[wanted.length-1].index!+parts[wanted.length-1][0].length;
 return text.normalize('NFKC').slice(end).replace(/^[\s\p{P}\p{S}]+/u,'').trim();
}
export function joinSpeech(first:string,second:string){const next=second.trim();if(!next)return first;return (first.trimEnd()+(first.trim()&&!/^[,.;:!?]/.test(next)?' ':'')+next).replace(/\s+([,.;:!?])/g,'$1');}
export type Control='stop'|'cancel'|'sleep'|'again'|'clear'|'repeat'|'read'|'pdf'|'word'|'apply'|'reject'|'submit'|'settings'|'intent';
const controls:Record<Control,string[]>={
 intent:['yes','yes apply it','accept','confirm','apply','reject','redo','correct','undo','undo revision','download both formats','export both formats','start dictation','begin dictation','finish dictation','stop dictation','new instruction','हाँ','नहीं','இல்லை','ஆம்'],
 stop:['stop','रुको','நிறுத்து'],cancel:['cancel','रद्द करो','ரத்து செய்'],sleep:['go to sleep','sleep','सो जाओ','தூங்கு'],again:['start again','फिर से शुरू करो','மீண்டும் தொடங்கு'],clear:['clear the current dictation','clear current dictation','clear this dictation','clear dictation','डिक्टेशन साफ करो','உரையை அழி'],repeat:['repeat that','दोहराओ','மீண்டும் சொல்'],read:['read the document','दस्तावेज पढ़ो','ஆவணத்தை படி'],pdf:['download as pdf','download pdf','पीडीएफ डाउनलोड करो','பிடிஎஃப் பதிவிறக்கு'],word:['download as word','download word','download docx','वर्ड डाउनलोड करो','வேர்ட் பதிவிறக்கு'],apply:['apply proposal','approve revision','accept draft','लागू करो','வரைவை ஏற்றுக்கொள்'],reject:['reject proposal','discard proposal','reject revision','अस्वीकार करो','வரைவை நிராகரி'],submit:['submit instruction','end dictation','निर्देश भेजो','கட்டளையை அனுப்பு'],settings:['change language','voice settings','change wake phrase']
};
export function voiceControl(text:string):Control|null{const value=normalizePhrase(text);for(const [key,phrases] of Object.entries(controls))if(phrases.some(p=>normalizePhrase(p)===value))return key as Control;return null;}
export function completion(text:string){const parts=text.trim().split(/\s+/);for(let count=2;count<=4&&count<=parts.length;count++){const tail=parts.slice(-count).join(' ');if(voiceControl(tail)==='submit')return parts.slice(0,-count).join(' ');}return null;}
export function configuredWake(text:string,phrase:string){return wakeCommand(text,phrase)??(normalizePhrase(phrase)==='hey voicebridge'?wakeCommand(text,'Hey Voice Bridge'):null);}
