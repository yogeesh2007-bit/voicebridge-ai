import sys
import unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from fastapi.testclient import TestClient
from main import app
from documents import docx_bytes, validate_output
from hashlib import sha256
from urllib.error import URLError

class VoiceBackendChecks(unittest.TestCase):
    def test_export_receipt_matches_real_bytes_and_filename(self):
        with TestClient(app) as client:
            response=client.post('/api/documents/export',json={'title':'Approved handover','body':'Inspection 14:30','format':'docx'})
        self.assertEqual(response.status_code,200)
        self.assertEqual(response.headers['x-voicebridge-validated'],'true')
        self.assertEqual(response.headers['x-voicebridge-sha256'],sha256(response.content).hexdigest())
        self.assertIn("filename*=UTF-8''Approved%20handover.docx",response.headers['content-disposition'])
    def test_validation_rejects_wrong_document(self):
        with self.assertRaises(ValueError):validate_output(docx_bytes('Title','Wrong text'),'Title','Approved text','docx')
    def test_invalid_export_never_claims_validation_success(self):
        with TestClient(app) as client,patch('main.export_document',return_value=b'not a docx'):
            response=client.post('/api/documents/export',json={'title':'Approved','body':'Text','format':'docx'})
        self.assertEqual(response.status_code,502)
        self.assertNotIn('x-voicebridge-validated',response.headers)

    def test_missing_speech_provider_is_optional(self):
        with TestClient(app) as client,patch('speech_proxy.urlopen',side_effect=URLError('missing')):
            self.assertFalse(client.get('/api/speech/status').json()['available'])
            self.assertEqual(client.post('/api/speech/transcribe?language=en',content=b'audio').status_code,503)
            self.assertEqual(client.get('/api/health').status_code,200)
            self.assertEqual(client.post('/api/documents/export',json={'title':'Manual','body':'No speech model needed','format':'docx'}).status_code,200)
    def test_invalid_audio_requests_are_rejected(self):
        with TestClient(app) as client:
            self.assertEqual(client.post('/api/speech/transcribe?language=xx',content=b'audio').status_code,422)
            self.assertEqual(client.post('/api/speech/transcribe?language=en',content=b'').status_code,422)
    def test_model_receipt_is_created_only_after_successful_response(self):
        with TestClient(app) as client:
            response=client.post('/api/assistant/generate',json={'brief':'Prepare a document.'})
            self.assertEqual(response.json()['action_receipt']['result'],'questions')
