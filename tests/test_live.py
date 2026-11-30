"""Integration checks against the running Compose app, including real conversion."""
import os
import json
import unittest
import urllib.request
import urllib.error
from io import BytesIO
from zipfile import ZipFile
from concurrent.futures import ThreadPoolExecutor
from xml.etree import ElementTree

BASE = os.environ.get('VOICEBRIDGE_BASE_URL', 'http://localhost:5173')
def post(payload):
    return urllib.request.urlopen(urllib.request.Request(BASE + '/api/documents/export', data=json.dumps(payload).encode(), headers={'Content-Type':'application/json'}), timeout=60)

class LiveDocuments(unittest.TestCase):
    def test_health(self):
        self.assertEqual(json.load(urllib.request.urlopen(BASE + '/api/health'))['status'], 'ok')
    def test_docx_retains_edits_and_escapes_xml(self):
        with post({'title':'Notes & plans', 'body':'Edited text <review>\nSecond line', 'format':'docx'}) as response:
            self.assertIn('attachment', response.headers['Content-Disposition'])
            with ZipFile(BytesIO(response.read())) as archive:
                root = ElementTree.fromstring(archive.read('word/document.xml'))
                texts = [x.text for x in root.iter('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t')]
                self.assertEqual(texts, ['Notes & plans','Edited text <review>','Second line'])
    def test_real_pdf_conversion_and_concurrent_isolation(self):
        def convert(text):
            return post({'title':text,'body':text+'\nCurrent edited contents','format':'pdf'}).read()
        with ThreadPoolExecutor(max_workers=2) as pool:
            files = list(pool.map(convert, ['Document Alpha','Document Beta']))
        for pdf in files:
            self.assertTrue(pdf.startswith(b'%PDF-'))
        self.assertNotEqual(*files)
    def test_validation(self):
        for payload in [dict(title='',body='Text',format='docx'),dict(title='Title',body=' ',format='pdf'),dict(title='Title',body='Text',format='exe'),dict(title='Title',body='bad\x00',format='docx'),dict(title='Title',body='x'*50001,format='docx')]:
            with self.subTest(payload=str(payload)[:90]):
                with self.assertRaises(urllib.error.HTTPError) as error:
                    post(payload)
                self.assertEqual(error.exception.code,422)
                error.exception.close()

if __name__ == '__main__': unittest.main()
