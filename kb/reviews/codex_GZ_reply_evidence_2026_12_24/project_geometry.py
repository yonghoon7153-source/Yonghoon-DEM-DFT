"""Optional: python project_geometry.py PATH_TO_ORIGINAL_JSON > geometry.json"""
from pathlib import Path
from hashlib import sha256
import json,sys
raw=Path(sys.argv[1]).read_bytes()
if sha256(raw).hexdigest()!='0b89dcf422fd273eb44330208a372baded24279d7f2886bff1bc61537782068c':
    sys.exit("Input is not the pinned source blob")
r=json.loads(raw)['relaxed_structures']
data={'relaxed_structures':{'lattice':{'matrix':r['lattice']['matrix']},'sites':[{'species':[{'element':a['species'][0]['element']}],'xyz':a['xyz']} for a in r['sites']]}}
sys.stdout.buffer.write((json.dumps(data,ensure_ascii=True,separators=(',',':'))+'\n').encode())
