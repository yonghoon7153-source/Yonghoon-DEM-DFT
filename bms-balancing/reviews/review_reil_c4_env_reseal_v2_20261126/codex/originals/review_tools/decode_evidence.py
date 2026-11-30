from pathlib import Path
import json,base64,hashlib
R=Path(__file__).resolve().parents[1]
rows=[]
for row in json.loads((R/'capture/evidence.json').read_text(encoding='utf-8')):
    b=base64.b64decode(''.join(row['content'].split()),validate=True)
    blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest(); assert blob==row['sha']
    p=R/'source'/row['path']; p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(b)
    rows.append({'path':row['path'],'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob':blob})
(R/'EVIDENCE_IDENTITIES.json').write_text(json.dumps(rows,indent=2)+'\n',encoding='utf-8')
body=b''.join(b'100644 '+Path(x['path']).name.encode()+b'\0'+bytes.fromhex(x['git_blob']) for x in sorted(rows,key=lambda x:Path(x['path']).name))
t=hashlib.sha1(b'tree '+str(len(body)).encode()+b'\0'+body).hexdigest(); assert t=='6b29febe0afa950ec6ddd9d53a24dfdffc63fdda'
print(json.dumps({'files':len(rows),'recomputed_tree':t,'submitted_program_execution':0}))
