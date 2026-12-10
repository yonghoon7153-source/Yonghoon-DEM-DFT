"""Usage: from the pinned checkout run python3 -B path/to/repeat.py fresh_output_folder."""
from pathlib import Path
import hashlib,json,subprocess,sys
src=Path(__file__).resolve().parent
out=Path(sys.argv[1])
out.mkdir(parents=True,exist_ok=True)
info={}
for name in ["receipt_math","geometry","provenance"]:
    cmd=[sys.executable,"-B",str(src/(name+".py"))]
    data=[subprocess.check_output(cmd) for _ in range(2)]
    assert data[0]==data[1] and json.loads(data[0])
    info[name]={"sha256":[hashlib.sha256(b).hexdigest() for b in data],"identical":True,"bytes":len(data[0])}
    (out/(name+".json")).write_bytes(data[0])
(out/"repeat.json").write_bytes((json.dumps(info,sort_keys=True,indent=2)+"\n").encode())
print(json.dumps(info))
