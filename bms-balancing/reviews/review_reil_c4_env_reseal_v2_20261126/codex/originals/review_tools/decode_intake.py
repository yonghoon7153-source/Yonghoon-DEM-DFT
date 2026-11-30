from pathlib import Path
import json,base64,hashlib,shutil
R=Path(__file__).resolve().parents[1]
x=json.loads((R/'capture/intake.json').read_text(encoding='utf-8'))
rows=[]
for row in x['files']:
    b=base64.b64decode(''.join(row['content'].split()),validate=True)
    blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
    assert blob==row['sha']
    p=R/'source'/row['path'];p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(b)
    rows.append({'path':row['path'],'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob':blob})
p=Path('C:/Users/Administrator/Downloads/REIL_v2_SEND_both_windows.txt')
b=p.read_bytes();(R/'REQUEST_SEND_RECEIVED.txt').write_bytes(b)
assert p.read_bytes()==b
(R/'INTAKE_IDENTITIES.json').write_text(json.dumps({'source':rows,'attachment':{'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}},indent=2)+'\n',encoding='utf-8')
print(json.dumps(rows,indent=2))
