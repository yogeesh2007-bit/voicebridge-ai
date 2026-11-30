"""Real recorded-speech benchmark; never count it as a physical microphone test."""
import hashlib
import argparse
import json
import os
import re
import time
from pathlib import Path
from urllib.request import Request, urlopen

parser=argparse.ArgumentParser();parser.add_argument('--download-only',action='store_true');args=parser.parse_args()
root=Path(__file__).resolve().parents[1];target=root/'tests/artifacts';target.mkdir(parents=True,exist_ok=True)
path=target/'jfk.wav'
source='https://raw.githubusercontent.com/ggml-org/whisper.cpp/master/samples/jfk.wav'
if not path.exists():
    with urlopen(source,timeout=60) as response:path.write_bytes(response.read())
assert hashlib.sha256(path.read_bytes()).hexdigest() == '59dfb9a4acb36fe2a2affc14bacbee2920ff435cb13cc314a08c13f66ba7860e', 'Recorded test fixture changed; verify its content before benchmarking'
if args.download_only:
    print('Downloaded explicit recorded-audio test fixture:',path);raise SystemExit(0)
base=os.environ.get('VOICEBRIDGE_BASE_URL','http://localhost:5173')
records=[]
reference='And so my fellow Americans ask not what your country can do for you ask what you can do for your country'
def words(text):return re.findall(r'\w+',text.lower())
def distance(a,b):
    previous=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        current=[i]
        for j,y in enumerate(b,1):current.append(min(current[-1]+1,previous[j]+1,previous[j-1]+(x!=y)))
        previous=current
    return previous[-1]
for run in range(2):
    start=time.monotonic()
    with urlopen(Request(base+'/api/speech/transcribe?language=en',data=path.read_bytes(),headers={'Content-Type':'audio/wav'}),timeout=130) as response:result=json.load(response)
    result.update({'request_seconds':round(time.monotonic()-start,3),'word_error_rate':distance(words(reference),words(result['text']))/len(words(reference)),'physical_microphone':False,'source':source})
    records.append(result)
    assert result['word_error_rate']<=0.15,result
(target/'speech-benchmark.json').write_text(json.dumps(records,indent=2))
print(json.dumps(records,indent=2))
