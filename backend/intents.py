"""Validated intent routing. Model output is data, never a tool invocation."""
import json
import re
import time
from typing import Literal
from urllib.error import URLError
from urllib.request import Request, urlopen

from drafting import (
    _MODEL_LOCK,
    OLLAMA_MODEL,
    OLLAMA_URL,
    ModelBusy,
    ModelInputError,
    ModelUnavailable,
    TextModel,
)
from pydantic import Field

Intent = Literal['CREATE_DOCUMENT','DICTATE_CONTENT','APPEND_CONTENT','REVISE_DOCUMENT','ANSWER_CLARIFICATION','CONFIRM_ACTION','REJECT_ACTION','REDO_INSTRUCTION','UNDO_REVISION','READ_DOCUMENT','EXPORT_PDF','EXPORT_DOCX','EXPORT_BOTH','ASSISTANT_CONTROL','GENERAL_QUERY','CLARIFICATION_REQUIRED','UNSUPPORTED']

class IntentRequest(TextModel):
    transcript: str = Field(min_length=1,max_length=6000)
    language: Literal['en-IN','hi-IN','ta-IN'] = 'en-IN'
    context: Literal['general','dictation','clarification','review','standby'] = 'general'
    document: str = Field(default='',max_length=12000)
    proposal: str = Field(default='',max_length=12000)
    question: str = Field(default='',max_length=1000)
    pending_confirmation: bool = False
    recent: list[str] = Field(default_factory=list,max_length=8)

class IntentDecision(TextModel):
    intent: Intent
    instruction: str = Field(max_length=6000)
    interpretation: str = Field(min_length=1,max_length=500)
    question: str = Field(max_length=1000)
    requires_confirmation: bool
    mode: Literal['none','dictation','conversation','finish_dictation'] = 'none'


def normalized(text):
    return ' '.join(re.findall(r'[^\W_]+',text.casefold(),re.UNICODE))


def decision(intent,text,explanation,question='',confirm=False,source='deterministic'):
    return {**IntentDecision(intent=intent,instruction=text,interpretation=explanation,question=question,requires_confirmation=confirm,mode=text if intent=='ASSISTANT_CONTROL' and text in ('dictation','conversation','finish_dictation') else 'none').model_dump(),'source':source}


def explicit(request):
    text=normalized(request.transcript)
    groups={
      'EXPORT_BOTH':['download both formats','export both formats','download both','export both','दोनों प्रारूप डाउनलोड करो','இரண்டு வடிவங்களையும் பதிவிறக்கு'],
      'EXPORT_PDF':['download as pdf','download pdf','export pdf','पीडीएफ डाउनलोड करो','பிடிஎஃப் பதிவிறக்கு'],
      'EXPORT_DOCX':['download as word','download word','download docx','export docx','वर्ड डाउनलोड करो','வேர்ட் பதிவிறக்கு'],
      'READ_DOCUMENT':['read the document','read my document','दस्तावेज पढ़ो','ஆவணத்தை படி'],
      'UNDO_REVISION':['undo','undo revision','undo last edit','पहले जैसा करो','முந்தைய மாற்றத்தை மீட்டமை'],
      'REDO_INSTRUCTION':['redo','redo instruction','correct','let me correct that','नहीं फिर से','மீண்டும் செய்'],
    }
    for kind,phrases in groups.items():
        if text in [normalized(p) for p in phrases]:return decision(kind,request.transcript,kind.replace('_',' ').capitalize())
    mode_controls={'start dictation':'dictation','begin dictation':'dictation','let me dictate':'dictation','stop dictation':'conversation','finish dictation':'finish_dictation','new instruction':'conversation','बोलकर लिखना शुरू करो':'dictation','உரை சொல்லத் தொடங்கு':'dictation'}
    if text in {normalized(k) for k in mode_controls}:
        mode=next(v for k,v in mode_controls.items() if normalized(k)==text)
        return decision('ASSISTANT_CONTROL',mode,'Change listening context to '+mode)
    yes=['yes','yes apply it','yes please apply it','accept','confirm','apply','apply proposal','approve revision','accept draft','लागू करो','हाँ लागू करो','வரைவை ஏற்றுக்கொள்']
    no=['no','reject','reject proposal','discard proposal','reject revision','अस्वीकार करो','வரைவை நிராகரி']
    if request.context=='review' or request.pending_confirmation:
        if text in [normalized(x) for x in yes]:return decision('CONFIRM_ACTION',request.transcript,'Apply the pending action that is shown for review')
        if text in [normalized(x) for x in no]:return decision('REJECT_ACTION',request.transcript,'Discard the pending action; preserve the current document')
    if request.context=='clarification' and request.question:
        # Contextual short replies are answers, not new independent commands.
        return decision('ANSWER_CLARIFICATION',request.transcript,'Answer the pending question: '+request.question)
    if request.context=='general' and not request.proposal and re.fullmatch(r'(?:please\s+)?(?:write|prepare|make|create|generate|draft)(?:\s+(?:me|us))?(?:\s+(?:a|an|the|my|some))?\s+(?:document|draft|text|note|letter|report|handover|something)(?:\s+please)?',text):
        return decision('CLARIFICATION_REQUIRED',request.transcript,'Ask for the missing document subject and audience','What should this document cover, and who will use it?')
    if request.context=='dictation':
        return decision('DICTATE_CONTENT',request.transcript,'Treat the completed utterance as document content')
    if text in [normalized(x) for x in yes+no]:
        return decision('CLARIFICATION_REQUIRED',request.transcript,'There is no pending proposal to accept or reject','What action should I apply or reject?')
    if text in ['what can you do','help','what can i say']:
        return decision('GENERAL_QUERY',request.transcript,'Explain available document and voice operations','I can create, append to and revise documents; ask missing questions; review proposals; undo approved edits; read documents; and export Word or PDF. Voice settings and microphone controls are in this panel.')
    return None

SYSTEM='''Priority rules: If neither the document type nor its subject is specified, ask what the document should cover and who will use it; never assume it is an application or ask a company-specific question. A generic request to prepare a document must ask about its subject/audience.  If context is clarification and a question is supplied, a company name like Zoho is ANSWER_CLARIFICATION, never CLARIFICATION_REQUIRED. Use the existing question: do not ask the user to explain their answer. A request to create an internship application with no company or recipient anywhere in context MUST be CLARIFICATION_REQUIRED with the question 'Which company should the application be addressed to?'. This is an essential missing addressee, even though the document type is clear.
Classify a completed utterance for a document assistant, using ALL supplied context. Return only the schema. You cannot invoke tools, run code, or execute actions. instruction must preserve the user's exact utterance, not a paraphrase.
Categories: CREATE_DOCUMENT (new document goal with essential recipient/subject known; otherwise CLARIFICATION_REQUIRED); DICTATE_CONTENT (supplying facts/content); APPEND_CONTENT (add supplied information); REVISE_DOCUMENT (edit wording or correct a field of current/pending draft); ANSWER_CLARIFICATION; CONFIRM_ACTION; REJECT_ACTION; REDO_INSTRUCTION; UNDO_REVISION; READ_DOCUMENT; EXPORT_PDF; EXPORT_DOCX; EXPORT_BOTH; ASSISTANT_CONTROL; GENERAL_QUERY; CLARIFICATION_REQUIRED; UNSUPPORTED.
Use whole-utterance meaning, document, pending proposal and question, recent conversation, mode and language. Never execute quoted controls: 'Include the words go to sleep in this document' is APPEND_CONTENT, not a control. 'I am a second-year ECE student' is content, not a rewrite command. 'Also mention my interest in IoT' adds that fact. 'Make it more professional' revises the document. 'No, I said TCS, not Zoho' corrects the relevant field of the pending proposal or current document; preserve unrelated facts. A short reply to the question is an answer. Prefer the pending proposal as the revision target when it exists.
GENERAL_QUERY is for an actual question or request for information; requires_confirmation must be false. An ambiguous fragment is CLARIFICATION_REQUIRED, even if you can phrase a general follow-up question. Ask CLARIFICATION_REQUIRED if a short fragment has no clear content-vs-operation meaning. For an addressed application/letter, if the essential recipient/company is not given in context, ask who it is for rather than inventing one. Do not ask optional questions when unknown details can be marked. No hardcoded company or document templates.
For ASSISTANT_CONTROL set mode to dictation/conversation/finish_dictation only for a requested mode change; otherwise mode=none. For all other intents mode=none. Use requires_confirmation=true for major changes, overwrites or proposed revisions. Generated/revised documents are always reviewed before applying; classification does not itself perform the edit. Simple reversible appends may proceed and support undo. ASSISTANT_CONTROL only for actual assistant-setting or mode requests, not document text about those terms. GENERAL_QUERY may answer briefly using the supplied context/capabilities, never modify the document. UNSUPPORTED for requests outside allowed document/voice operations, such as shell or computer file operations. If ambiguous, ask a concise clarifying question. question is only the question or conversational answer (empty otherwise).'''


def route_intent(request: IntentRequest, force_model=False):
    if not force_model:
        known=explicit(request)
        if known:return known
    material=json.dumps(request.model_dump(),ensure_ascii=False)
    if len(material.encode())>26000:raise ModelInputError('Context is too long for intent routing. Shorten the document or instruction; manual controls still work.')
    if not _MODEL_LOCK.acquire(blocking=False):raise ModelBusy('The local model is busy. Your instruction is preserved; retry shortly.')
    start=time.monotonic()
    try:
        payload={'model':OLLAMA_MODEL,'think':False,'stream':False,'keep_alive':'5m','format':IntentDecision.model_json_schema(),'options':{'temperature':0,'num_ctx':16384,'num_predict':650},'messages':[{'role':'system','content':SYSTEM},{'role':'user','content':material+'\nDecision reminder: A requested addressed document without an addressee needs CLARIFICATION_REQUIRED. A short answer to an existing question is ANSWER_CLARIFICATION. An unclear fragment needs CLARIFICATION_REQUIRED. Do not invent essential facts.'}]}
        with urlopen(Request(OLLAMA_URL+'/api/chat',data=json.dumps(payload).encode(),headers={'Content-Type':'application/json'}),timeout=80) as response:result=json.load(response)
        if not result.get('done') or result.get('done_reason')=='length':raise ValueError('Incomplete intent')
        parsed=IntentDecision.model_validate_json(result['message']['content'])
        raw_intent=parsed.intent
        if parsed.intent=='GENERAL_QUERY' and parsed.requires_confirmation and parsed.question:
            parsed.intent='CLARIFICATION_REQUIRED'
        if parsed.intent=='CLARIFICATION_REQUIRED' and not parsed.question:raise ValueError('Missing clarification question')
        # Do not let a classifier summarize away supplied names, numbers or facts.
        parsed.instruction=request.transcript
        return {**parsed.model_dump(),'source':'local-model','raw_intent':raw_intent,'model':OLLAMA_MODEL,'elapsed_seconds':round(time.monotonic()-start,2)}
    except (URLError,OSError) as error:raise ModelUnavailable('Intent model unavailable. Nothing was changed. Use explicit document buttons, dictation mode, or manual editing.') from error
    except (KeyError,ValueError,TypeError) as error:raise ValueError('Intent could not be validated. Nothing was changed; clarify or retry.') from error
    finally:_MODEL_LOCK.release()
