"""Opt-in real-model evaluation. Run after Compose + Ollama start; no mocking."""
import os
import re
import json
from pathlib import Path
from urllib.request import Request, urlopen

OUTPUT = Path(__file__).parent / 'artifacts' / 'real-clarification-evaluation.json'
records = []

def call(action, data):
    with urlopen(Request(os.environ.get('VOICEBRIDGE_BASE_URL', 'http://localhost:5173') + '/api/assistant/' + action,
                         data=json.dumps(data).encode(), headers={'Content-Type':'application/json'}), timeout=125) as response:
        result = json.load(response)
    records.append({'action':action,'request':data,'response':result})
    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_text(json.dumps(records,indent=2))
    return result

if __name__ == '__main__':
    ambiguous={'brief':'Prepare a document.','notes':'','answers':[]}
    questions=call('generate',ambiguous)
    assert questions['kind']=='questions', 'Vague purpose should trigger clarification'
    assert questions['source']=='clarification-rule'
    facts='An equipment maintenance handover for Pump P-204 in cooling water bay, for incoming technician Arun Das. Handover date and supervisor name unknown. Seal replacement completed; leak test pending. Do not restart until leak test and supervisor approval. No action owner has been assigned.'
    answered=call('generate',{**ambiguous,'answers':[{'question':q,'answer':facts} for q in questions['questions']]})
    assert answered['kind']=='draft'
    assert all(x in answered['body'] for x in ['P-204','Arun Das','[To be confirmed]']) or all(x in answered['body'] for x in ['P-204','Arun Das','[Not provided]'])
    assert 'pending' in answered['body'].lower()
    revised=call('revise',{'title':answered['title'],'body':answered['body'],'instructions':'Make this more formal and add a Next steps section using only known open actions. Do not assign an action owner who has not been supplied. Preserve unknown markers.','answers':[]})
    assert revised['kind']=='draft'
    assert 'next steps' in revised['body'].lower()
    assert all(x in revised['body'] for x in ['P-204','Arun Das'])
    assert 'pending' in revised['body'].lower()
    conflict=call('generate',{'brief':'Write a maintenance handover for Pump P-204.','notes':'The next inspection is at 09:00. The next inspection is at 14:30. These are conflicting reports for the same next inspection, and neither is confirmed.','answers':[]})
    assert conflict['kind']=='questions', 'Conflicting essential facts must be clarified'
    assert conflict['source']=='clarification-rule'
    resolved=call('generate',{'brief':'Write a maintenance handover for Pump P-204.','notes':'The next inspection is at 09:00. The next inspection is at 14:30. These are conflicting reports for the same next inspection, and neither is confirmed.','answers':[{'question':conflict['questions'][0],'answer':'Use 14:30. The 09:00 report was incorrect. All other details are unknown.'}]})
    assert resolved['kind']=='draft'
    assert '14:30' in resolved['body']
    assert re.search(r'Next inspection:\s*14:30', resolved['body'], re.IGNORECASE)
    if '09:00' in resolved['body']:
        assert re.search(r'09:00\s+(?:report|time).{0,30}\b(?:incorrect|superseded|wrong)\b', resolved['body'], re.IGNORECASE), 'Old time may appear only as an explicitly rejected report'
    print(f'PASS: live clarification rule; real-model answered drafting, formal/next-steps section, and resolved-conflict draft. Conflict and missing-subject questions use application rules. Evidence: {OUTPUT}')
