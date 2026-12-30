import hashlib,json
from pathlib import Path
def jsonf(path):return json.loads(Path(path).read_bytes())
def save(path,obj):
    path=Path(path);path.parent.mkdir(exist_ok=True,parents=True)
    path.write_bytes((json.dumps(obj,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode('utf-8'))
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
