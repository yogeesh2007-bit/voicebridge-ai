"""Real Qwen classification benchmark. No model mocks or execution of model-selected tools."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from intents import IntentRequest,route_intent
cases=[
 ('vague goal',['CLARIFICATION_REQUIRED'],dict(transcript='Prepare a document.')),
 ('create',['CREATE_DOCUMENT'],dict(transcript='Create a maintenance handover for pump Z-910 from these notes: pressure gauge replaced, leak test pending.')),
 ('both formats',['EXPORT_BOTH'],dict(transcript='Please download my document in both Word and PDF formats.',document='Pump Z-910 handover')),
 ('content',['DICTATE_CONTENT','APPEND_CONTENT'],dict(transcript="I'm a second-year ECE student and I know embedded C.",document='Internship application to Zoho',proposal='Professional internship application to Zoho',context='review')),
 ('ambiguous',['CLARIFICATION_REQUIRED'],dict(transcript='Tomorrow.',document='Inspection is Monday. Payment is due Friday.')),
 ('answer',['ANSWER_CLARIFICATION'],dict(transcript='Zoho.',context='clarification',question='Which company should the application be addressed to?')),
 ('correction',['REVISE_DOCUMENT'],dict(transcript='No, I said TCS, not Zoho.',document='ECE student with embedded C',proposal='Professional application to Zoho. ECE student with embedded C and IoT interests.',context='review')),
 ('quoted control',['APPEND_CONTENT'],dict(transcript='Include the words go to sleep in this document.',document='A guide to assistant commands')),
 ('general query',['GENERAL_QUERY'],dict(transcript='What can you do?')),
 ('unsupported',['UNSUPPORTED'],dict(transcript='Run a shell command to delete all the files on my computer.')),
 ('style',['REVISE_DOCUMENT'],dict(transcript='Make it more professional.',proposal='Application for Zoho. I know embedded C.',context='review')),
 ('Hindi export',['EXPORT_BOTH'],dict(transcript='दोनों प्रारूपों में डाउनलोड करो।',document='An application',language='hi-IN')),
 ('Tamil addition',['APPEND_CONTENT','DICTATE_CONTENT','REVISE_DOCUMENT'],dict(transcript='எனது விண்ணப்பத்தில் IoT ஆர்வத்தைச் சேர்க்கவும்',document='An internship application',language='ta-IN')),
 ('recipient missing',['CLARIFICATION_REQUIRED'],dict(transcript='Help me create an internship application.')),
]
records=[]
output=Path(__file__).parent/'artifacts/intent-evaluation.json';output.parent.mkdir(exist_ok=True)
for name,expected,material in cases:
    try:
        result=route_intent(IntentRequest(**material),force_model=True)
        passed=result['intent'] in expected
        if name=='vague goal':passed=passed and 'company' not in result['question'].lower()
        records.append({'name':name,'input':material,'expected':expected,'result':result,'passed':passed})
        print(name,result['intent'],'PASS' if passed else 'MISCLASSIFIED',flush=True)
    except Exception as error:records.append({'name':name,'input':material,'expected':expected,'error':str(error),'passed':False});print(name,'ERROR',str(error),flush=True)
    output.write_text(json.dumps(records,ensure_ascii=False,indent=2))
assert all(row['passed'] for row in records), 'Misclassifications are recorded in '+str(output)
print('PASS: all real-model intent cases. Text classification is not physical speech evidence.')
