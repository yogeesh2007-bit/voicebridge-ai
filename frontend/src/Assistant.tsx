import {forwardRef,useImperativeHandle,useEffect,useRef,useState} from 'react';
import {createPortal} from 'react-dom';
import {type Bill} from './BillEditor';

type Mode = 'generate' | 'revise';
type Answer = {question: string; answer: string};
type Payload = {brief?: string; notes?: string; title?: string; body?: string; instructions?: string; answers: Answer[]; bill?: Bill|null};
type Proposal = {kind: 'draft' | 'questions'; title: string; body: string; questions: string[]; model: string; elapsed_seconds: number; bill?: Bill|null; bill_calculation?: {ledger:string}|null};
type Context = {mode: Mode; payload: Payload; version: number};
export type WorkflowContext={mode:'general'|'clarification'|'review';question:string;proposal:{title:string;body:string;bill:Bill|null}|null};
export type AssistantHandle={context:()=>WorkflowContext;perform:(intent:string,text:string)=>Promise<string>;execute:(text:string)=>Promise<string>;apply:()=>string;discard:()=>string;cancel:()=>void;reset:()=>void};
type Props = {onContext?:(context:WorkflowContext)=>void;onBrief?:(text:string)=>void;onReceipt?:(action:string,detail:string,id?:string)=>void;bill: Bill|null; brief: string; title: string; body: string; version: number; onApply: (title: string, body: string, bill: Bill|null) => void; onStatus: (status: string) => void; onDictate: (receive: (text: string) => void) => void; listening: boolean; speechAvailable: boolean};

export const Assistant=forwardRef<AssistantHandle,Props>(function Assistant({bill,brief,title,body,version,onApply,onStatus,onDictate,listening,speechAvailable,onReceipt,onBrief,onContext},ref) {
 const [notes,setNotes]=useState(''),[instructions,setInstructions]=useState('');
 const [model,setModel]=useState('Checking local model…'),[busy,setBusy]=useState(false),[message,setMessage]=useState('');
 const [proposal,setProposal]=useState<Proposal|null>(null),[context,setContext]=useState<Context|null>(null),[answers,setAnswers]=useState<string[]>([]);
 const active=useRef<AbortController|null>(null);
 useEffect(()=>{const controller=new AbortController();fetch('/api/assistant/status',{signal:controller.signal}).then(async r=>{if(!r.ok)throw Error();const data=await r.json();setModel(`${data.model}: ${data.message}`)}).catch(()=>{if(!controller.signal.aborted)setModel('Local model status unavailable. Try drafting or continue manually.')});return()=>{controller.abort();active.current?.abort()}},[]);
 useEffect(()=>{if(proposal?.kind==='draft')document.getElementById('assistant-review')?.scrollIntoView({behavior:'smooth',block:'start'});},[proposal]);
 function report(text:string){setMessage(text);onStatus(text)}
 const stale=context!==null&&context.version!==version;
 async function run(next: Context) {
  if(active.current)return {success:false,text:'A drafting request is already running.'};
  const controller=new AbortController();active.current=controller;setBusy(true);
  report(next.mode==='generate'?'Drafting locally… your editor remains available.':'Preparing a revision proposal… your current draft is preserved.');
  const timer=setTimeout(()=>controller.abort('timeout'),125000);
  try {
   const response=await fetch(`/api/assistant/${next.mode}`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(next.payload),signal:controller.signal});
   const result=await response.json();if(!response.ok)throw Error(typeof result.detail==='string'?result.detail:'Check the brief, notes and document lengths.');
   if(!controller.signal.aborted){setProposal(result);setContext(next);setAnswers([]);if(result.source==='local-model')setModel(`${result.model}: Local drafting connected.`);report(result.kind==='questions'?'Please answer the focused questions before drafting.':'Proposal ready. Review supplied facts and unknown markers before applying.');
    if(result.action_receipt){onReceipt?.('User request interpreted',result.action_receipt.action,result.action_receipt.request_id);if(next.payload.answers.length&&result.kind==='draft')onReceipt?.('Missing information resolved','Answers accepted; unknown nonessential details remain marked.',result.action_receipt.request_id);onReceipt?.(result.kind==='questions'?'Clarification requested':next.mode==='revise'?'Revision proposed':'Draft generated',result.kind==='questions'?result.questions.join(' '):result.title,result.action_receipt.request_id);}
    return {success:true,text:result.kind==='questions'?result.questions[0]:`${next.mode==='revise'?'Revision':'Draft'} generated. Review the proposal. Say apply proposal to approve, or reject proposal to keep your current document.`};}
    return {success:false,text:'Cancelled. Your current document is unchanged.'};
  } catch(error){const text=controller.signal.aborted?(controller.signal.reason==='timeout'?'Local model timed out. Your draft is unchanged; edit manually or retry.':'Drafting cancelled. Completed work is preserved.'):(error instanceof Error?error.message:'Local drafting failed. Manual editing and exports remain available.');report(text);onReceipt?.('Action failed',text);return {success:false,text};}
  finally{clearTimeout(timer);if(active.current===controller){active.current=null;setBusy(false)}}
 }
 function start(mode: Mode) {setProposal(null);setAnswers([]);void run({mode,version,payload:mode==='generate'?{brief,notes,answers:[]}:{title,body,instructions,bill,answers:[]}})}
 function cancel(){active.current?.abort();active.current=null;setBusy(false);report('Drafting cancelled. Your current document is preserved. The local model may finish its pending request.');}
 function apply(){if(!proposal||proposal.kind!=='draft')return 'There is no draft proposal to apply.';if(stale||busy)return 'The proposal is stale or still processing. Generate a fresh proposal before applying.';onApply(proposal.title,proposal.body,proposal.bill||null);onReceipt?.(context?.mode==='revise'?'Revision approved':'Draft approved',proposal.title);setProposal(null);setContext(null);report('Proposal applied. You can edit the document and export it.');return 'Proposal applied. The approved document is ready to read or export.';}
 function discard(){setProposal(null);setContext(null);report('Proposal discarded. Your current document is unchanged.');return 'Proposal discarded. Your current document is unchanged.';}
 function workflowContext():WorkflowContext{return {mode:proposal?.kind==='questions'?'clarification':proposal?.kind==='draft'?'review':'general',question:proposal?.kind==='questions'?(proposal.questions.find((_,i)=>!answers[i]?.trim())||proposal.questions[0]):'',proposal:proposal?.kind==='draft'?{title:proposal.title,body:proposal.body,bill:proposal.bill||null}:null};}
 useEffect(()=>{onContext?.(workflowContext());},[proposal,context,answers]);
 async function perform(intent:string,text:string){
  if(active.current||busy)throw Error('A document request is already running. Cancel it or wait.');
  if(intent==='ANSWER_CLARIFICATION'&&proposal?.kind==='questions'&&context){
   if(stale)throw Error('The document changed. Generate a new request before answering.');
   const values=[...answers];const index=proposal.questions.findIndex((_,i)=>!values[i]?.trim());values[index<0?0:index]=text;setAnswers(values);
   const remaining=proposal.questions.findIndex((_,i)=>!values[i]?.trim());if(remaining>=0)return proposal.questions[remaining];
   const result=await run({...context,payload:{...context.payload,answers:[...context.payload.answers,...proposal.questions.map((question,i)=>({question,answer:values[i]}))]}});if(!result.success)throw Error(result.text);return result.text;
  }
  const generate=intent==='CREATE_DOCUMENT';const target=proposal?.kind==='draft'?proposal:null;
  if(!generate&&!target&&!body.trim())throw Error('There is no document yet. Tell me what to create.');
  if(target&&stale)throw Error('The pending proposal is stale. Review the current editor and start a fresh revision.');
  onBrief?.(text);if(!generate)setInstructions(text);
  const instruction=(intent==='APPEND_CONTENT'||intent==='DICTATE_CONTENT')?'Add the supplied information in this utterance to the existing document. Preserve every other fact and mark unknowns. The utterance is: '+text:text;
  const next:Context={mode:generate?'generate':'revise',version,payload:generate?{brief:text,notes,answers:[]}:{title:target?.title||title,body:target?.body||body,bill:target?target.bill||null:bill,instructions:instruction,answers:[]}};
  const result=await run(next);if(!result.success)throw Error(result.text);return result.text;
 }
 useImperativeHandle(ref,()=>({context:workflowContext,perform,apply,discard,cancel,reset:()=>{cancel();setProposal(null);setContext(null);setAnswers([]);setInstructions('');},execute:async(text:string)=>{
  if(busy||active.current)throw Error('A document request is already running. Cancel it or wait.');
  let next:Context;
  if(proposal?.kind==='questions'&&context){if(stale)throw Error('The document changed. Generate a new request before answering.');const index=proposal.questions.findIndex((_,i)=>!answers[i]?.trim());const values=[...answers];values[index<0?0:index]=text;setAnswers(values);const remaining=proposal.questions.findIndex((_,i)=>!values[i]?.trim());if(remaining>=0)return proposal.questions[remaining];next={...context,payload:{...context.payload,answers:[...context.payload.answers,...proposal.questions.map((question,i)=>({question,answer:values[i]}))]}};
  }else{const generate=!body.trim()||/^(?:create|write|draft|generate|prepare|new document)\b/i.test(text);onBrief?.(text);if(!generate)setInstructions(text);next={mode:generate?'generate':'revise',version,payload:generate?{brief:text,notes,answers:[]}:{title,body,instructions:text,bill,answers:[]}};}
  const result=await run(next);if(!result.success)throw Error(result.text);return result.text;
 }}));
 return <section className="panel assistant" aria-label="Drafting assistant"><h2>Draft from a brief</h2><p>Use the text or transcript above as your brief. Add rough facts below. Unknown details stay marked for review.</p>
  <label htmlFor="notes">Notes and supplied facts</label><textarea id="notes" rows={5} value={notes} maxLength={6000} onChange={e=>setNotes(e.target.value)} placeholder="Who, what, dates, equipment IDs, decisions, open actions…"/>
  <button className="primary" disabled={busy||!brief.trim()||brief.length>6000} onClick={()=>start('generate')}>Generate draft</button>{brief.length>6000&&<p>Keep the brief under 6,000 characters. You can still add text manually.</p>}
  <h2 className="revision-heading">Revise with instructions</h2><label htmlFor="instructions">Revision instructions</label><textarea id="instructions" rows={3} maxLength={3000} value={instructions} onChange={e=>setInstructions(e.target.value)} placeholder="Make this more formal, or add a next steps section…"/>
  <button disabled={!speechAvailable||listening||busy} onClick={()=>onDictate(text=>setInstructions(p=>(p+(p?' ':'')+text).slice(0,3000)))}>Speak revision instructions</button>
  <button className="primary" disabled={busy||!instructions.trim()||!body.trim()||!title.trim()||body.length>12000} onClick={()=>start('revise')}>Propose revision</button>{body.length>12000&&<p>Local revision supports up to 12,000 characters. Manual edits and exports still work.</p>}
  <p className="small">{model} Briefs and drafts go to the configured local model. Model text needs your review.</p>
  {message&&<p className="assistant-message" aria-live="polite">{message}</p>}{busy&&<button onClick={cancel}>Cancel drafting</button>}
  {proposal?.kind==='questions'&&context&&<div className="followups"><h3>A few essential details</h3><p>These questions use the brief and notes submitted with this request. You can answer “unknown” to leave a clearly marked gap.</p><form onSubmit={e=>{e.preventDefault();void run({...context,payload:{...context.payload,answers:[...context.payload.answers,...proposal.questions.map((question,i)=>({question,answer:answers[i]?.trim()||''}))]}})}}>{proposal.questions.map((question,i)=><div key={question}><label htmlFor={`answer-${i}`}>{question}</label><textarea id={`answer-${i}`} required disabled={busy} maxLength={2000} value={answers[i]||''} onChange={e=>setAnswers(p=>{const next=[...p];next[i]=e.target.value;return next})}/></div>)}<button className="primary" disabled={busy||stale||proposal.questions.some((_,i)=>!answers[i]?.trim())}>Continue drafting</button></form>{stale&&<p role="alert">The editor changed. Generate or revise again using the current draft.</p>}</div>}
  {proposal?.kind==='draft'&&document.getElementById('assistant-review')&&createPortal(<div className="proposal"><h3>Proposed {context?.mode==='revise'?'revision':'draft'}</h3><p>Review this proposal alongside your current document. Applying it replaces the editor contents.</p><label htmlFor="proposed-title">Proposed title</label><textarea id="proposed-title" rows={2} readOnly value={proposal.title}/><label htmlFor="proposed-body">Proposed content</label><textarea id="proposed-body" rows={16} readOnly value={proposal.body+(proposal.bill_calculation?'\n\n'+proposal.bill_calculation.ledger:'')}/><p className="small">Generated by {proposal.model} in {proposal.elapsed_seconds}s.</p>{stale&&<p role="alert">The editor changed since this request. Generate or revise again to preserve your latest edits.</p>}<button className="primary" disabled={stale||busy} onClick={apply}>Apply proposal</button><button onClick={discard}>Discard proposal</button></div>,document.getElementById('assistant-review')!)}
  {proposal?.kind==='questions'&&<button onClick={discard}>Discard proposal</button>}
 </section>;
});
