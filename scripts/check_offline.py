"""Real refused-connection fallback check in a one-off running backend process."""
import subprocess
code = '''
from fastapi import HTTPException
from main import GenerateRequest, DocumentRequest, generate_document, document_export
try:
    generate_document(GenerateRequest(brief='Write a handover for pump P-204',notes='Leak test pending.'))
except HTTPException as error:
    assert error.status_code == 503
else:
    raise AssertionError('Expected unreachable model')
for format, signature in [('docx',b'PK'),('pdf',b'%PDF-')]:
    response=document_export(DocumentRequest(title='Manual handover',body='Inspection: 14:30. Leak test pending.',format=format))
    assert response.body.startswith(signature)
print('PASS: real model connection refusal; actual DOCX and PDF exports still succeed')
'''
subprocess.run(['docker','compose','exec','-T','-e','OLLAMA_URL=http://127.0.0.1:9','backend','python','-c',code],check=True)
