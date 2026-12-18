"""Local-only collection mock, no real git push. Use C/gr_c.py and fixed source."""
from pathlib import Path
import json,sys,hashlib,re
root=Path(sys.argv[1]).resolve()
base=(Path(__file__).resolve().parents[1]/'C/gr_c.py').read_text(encoding='utf-8')
exec(compile(base.split("report['collection']=")[0],"fixture","exec"))
out={}
for n,val in [
 ('md_tilde','peer 192.0.~2.8~'),('double_tilde','peer 192.0.~~2.8~~'),
 ('tilde_v6','peer 2001:db8::~77~'),('br','111<br><b>192.0.</b>2.8'),('mixed_v6','job_111_2001:d**b**8:0:0:0:0:0:_7_'),
 ('single_ok','peer 192.0._2.8_'),('clean','test ~label~')]:
 out[n]=collection(n,val)
print(json.dumps(out,indent=2))
