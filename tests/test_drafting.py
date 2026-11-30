"""Contract/failure tests: model transport is mocked; these are not model quality tests."""
import json
import sys
import unittest
from io import BytesIO
from pathlib import Path
from unittest.mock import patch
from urllib.error import URLError

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'backend'))
from fastapi.testclient import TestClient
from main import app
from drafting import GenerateRequest, ModelBusy, ModelUnavailable, ModelInputError, Proposal, propose, _MODEL_LOCK


def model_response(proposal, **extra):
    return BytesIO(json.dumps({'done': True, 'done_reason': 'stop', 'message': {'content': json.dumps(proposal)}, **extra}).encode())

DRAFT = {'kind':'draft','title':'Maintenance handover','body':'Pump P-204\nInspection: [To be confirmed]','questions':[]}
QUESTIONS = {'kind':'questions','title':'','body':'','questions':['Which equipment is being handed over?']}

class DraftingContracts(unittest.TestCase):
    def test_missing_subject_asks_without_model_inference(self):
        with patch('drafting.urlopen') as transport:
            result=propose('generate',GenerateRequest(brief='Prepare a document.'))
        self.assertEqual(result['kind'],'questions')
        self.assertEqual(result['source'],'clarification-rule')
        transport.assert_not_called()

    def test_explicit_conflicts_ask_before_inference_and_answers_are_retained(self):
        request=GenerateRequest(brief='Write a maintenance handover',notes='Inspection at 09:00. Inspection at 14:30. Conflicting reports; neither is confirmed.')
        with patch('drafting.urlopen') as transport:
            question=propose('generate',request)
        transport.assert_not_called()
        self.assertEqual(question['source'],'clarification-rule')
        self.assertIn('09:00 and 14:30',question['questions'][0])
        answered=GenerateRequest(**{**request.model_dump(),'answers':[{'question':question['questions'][0],'answer':'Use 14:30; the 09:00 report was incorrect.'}]})
        with patch('drafting.urlopen',return_value=model_response(DRAFT)) as transport:
            self.assertEqual(propose('generate',answered)['kind'],'draft')
        self.assertIn('Use 14:30',json.loads(transport.call_args.args[0].data)['messages'][1]['content'])

    def test_real_schema_and_transport_options_with_mock_output(self):
        with patch('drafting.urlopen', return_value=model_response(DRAFT)) as transport:
            result = propose('generate', GenerateRequest(brief='Write a maintenance handover', notes='Pump P-204'))
        self.assertEqual(result['body'], DRAFT['body'])
        payload = json.loads(transport.call_args.args[0].data)
        self.assertFalse(payload['stream'])
        self.assertEqual(payload['options']['temperature'],0)
        self.assertIn('Pump P-204', payload['messages'][1]['content'])
        self.assertIn('anyOf', payload['format'])

    def test_followup_answers_are_in_model_context(self):
        request=GenerateRequest(brief='Write a handover',answers=[{'question':QUESTIONS['questions'][0],'answer':'Pump P-204'}])
        with patch('drafting.urlopen', return_value=model_response(QUESTIONS)) as transport:
            self.assertEqual(propose('generate',request)['kind'],'questions')
        sent=json.loads(transport.call_args.args[0].data)
        self.assertIn('Pump P-204',sent['messages'][1]['content'])

    def test_rejects_malformed_or_inconsistent_output_and_truncation(self):
        for output in [dict(DRAFT,title=''),dict(DRAFT,questions=['Guess a fact?']),dict(QUESTIONS,body='Should not be here')]:
            with self.subTest(output=output),patch('drafting.urlopen',return_value=model_response(output)):
                with self.assertRaises(ValueError):propose('generate',GenerateRequest(brief='A brief'))
        with patch('drafting.urlopen',return_value=model_response(DRAFT,done_reason='length')):
            with self.assertRaises(ValueError):propose('generate',GenerateRequest(brief='A brief'))

    def test_context_budget_rejects_before_transport(self):
        with patch('drafting.urlopen') as transport:
            with self.assertRaises(ModelInputError):
                propose('generate',GenerateRequest(brief='ख'*6000,notes='ख'*6000))
        transport.assert_not_called()
        self.assertTrue(_MODEL_LOCK.acquire(blocking=False))
        _MODEL_LOCK.release()

    def test_unavailable_and_lock_released(self):
        with patch('drafting.urlopen',side_effect=URLError('offline')):
            with self.assertRaises(ModelUnavailable):propose('generate',GenerateRequest(brief='A brief'))
        self.assertTrue(_MODEL_LOCK.acquire(blocking=False))
        try:
            with self.assertRaises(ModelBusy):propose('generate',GenerateRequest(brief='A brief'))
        finally:_MODEL_LOCK.release()

    def test_api_errors_and_manual_export_when_model_offline(self):
        with TestClient(app) as client:
            with patch('drafting.urlopen',side_effect=URLError('offline')):
                self.assertEqual(client.get('/api/assistant/status').json()['available'],False)
                self.assertEqual(client.post('/api/assistant/generate',json={'brief':'Notes about Pump P-204'}).status_code,503)
                exported=client.post('/api/documents/export',json={'title':'Manual','body':'Still editable','format':'docx'})
                self.assertEqual(exported.status_code,200)
            self.assertEqual(client.post('/api/assistant/generate',json={'brief':' '}).status_code,422)
            self.assertEqual(client.post('/api/assistant/revise',json={'title':'T','body':'Text','instructions':'bad\x00'}).status_code,422)
            with patch('main.propose',side_effect=ModelBusy('busy')):
                self.assertEqual(client.post('/api/assistant/generate',json={'brief':'Notes about Pump P-204'}).status_code,429)

if __name__=='__main__':unittest.main()
