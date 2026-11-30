import sys
import unittest
from pathlib import Path
from unittest.mock import patch
from io import BytesIO
import json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from intents import IntentRequest,IntentDecision,route_intent,explicit
from pydantic import ValidationError

class IntentContracts(unittest.TestCase):
    def test_whole_utterance_controls_not_embedded_quotes(self):
        self.assertEqual(route_intent(IntentRequest(transcript='Download both formats.'))['intent'],'EXPORT_BOTH')
        self.assertIsNone(explicit(IntentRequest(transcript='Include the words go to sleep in the document',document='A handover')))
    def test_contextual_answers_and_review_confirmation(self):
        self.assertEqual(route_intent(IntentRequest(transcript='Zoho',context='clarification',question='Which company?'))['intent'],'ANSWER_CLARIFICATION')
        self.assertEqual(route_intent(IntentRequest(transcript='Yes, apply it.',context='review',pending_confirmation=True))['intent'],'CONFIRM_ACTION')
        self.assertEqual(route_intent(IntentRequest(transcript='No',context='review'))['intent'],'REJECT_ACTION')
    def test_generic_request_reuses_missing_subject_rule(self):
        result=route_intent(IntentRequest(transcript='Prepare a document.'))
        self.assertEqual(result['intent'],'CLARIFICATION_REQUIRED')
        self.assertEqual(result['question'],'What should this document cover, and who will use it?')
    def test_unapproved_yes_asks_clarification(self):
        self.assertEqual(route_intent(IntentRequest(transcript='yes'))['intent'],'CLARIFICATION_REQUIRED')
    def test_dictation_is_content_unless_explicit_operation(self):
        self.assertEqual(route_intent(IntentRequest(transcript='I am interested in IoT',context='dictation'))['intent'],'DICTATE_CONTENT')
        self.assertEqual(route_intent(IntentRequest(transcript='Read the document',context='dictation'))['intent'],'READ_DOCUMENT')
    def test_invalid_categories_cannot_invoke_tools(self):
        with self.assertRaises(ValidationError):IntentDecision(intent='RUN_SHELL',instruction='rm',interpretation='delete',question='',requires_confirmation=False)
        with self.assertRaises(ValidationError):IntentDecision(intent='UNSUPPORTED',instruction='rm',interpretation='delete',question='',requires_confirmation=False,tools=['shell'])
    def test_model_classification_cannot_rewrite_away_source_facts(self):
        fake={'intent':'REVISE_DOCUMENT','instruction':'Summarized and missing TCS','interpretation':'Correct the company','question':'','requires_confirmation':True,'mode':'none'}
        response=BytesIO(json.dumps({'done':True,'done_reason':'stop','message':{'content':json.dumps(fake)}}).encode())
        with patch('intents.urlopen',return_value=response):result=route_intent(IntentRequest(transcript='No, I said TCS, not Zoho.',proposal='Application to Zoho'))
        self.assertEqual(result['instruction'],'No, I said TCS, not Zoho.')
