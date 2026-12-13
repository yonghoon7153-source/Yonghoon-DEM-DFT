"""Recheck the pre-RI-01 legacy battery. Only adapt its obsolete synthetic setup, never the expectations."""
import os,sys,json,subprocess,hashlib,tempfile
from pathlib import Path
root=Path(sys.argv[1]).resolve()
prior=root/'docs/reviews/codex_coat3b0_r2impl_evidence_20261213'
def trial(base,name):
 r=subprocess.run([sys.executable,'-B','-X','utf8',str(base/(name+'.py')),str(root)],capture_output=True,check=True,env=dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1'))
 assert not r.stderr
 return json.loads(r.stdout)
src=(prior/'r3.py').read_text(encoding='utf8')
old=trial(prior,'r3')
old_cross=trial(prior,'cross')
with tempfile.TemporaryDirectory() as d:
 p=Path(d)
 code=src.replace("per_disk_tail_am_jn_max=[0.] * 7,","per_disk_tail_am_jn_max=[0.] * 7, per_disk_tail_active_coh_max=[0] * 7,").replace("n_jbn_positive=1 if i < 2","n_jbn_positive=k if i < 2").replace("max_jbn=1e-5 if i < 2","max_jbn=1e-3 if i < 2")
 (p/'r3.py').write_text(code,encoding='utf8')
 (p/'cross.py').write_bytes((prior/'cross.py').read_bytes())
 new=trial(p,'r3')
 cross=trial(p,'cross')
 assert [(r['test'],r['expected']) for r in old['cases']]==[(r['test'],r['expected']) for r in new['cases']]
 data=dict(previous=dict(matched=old['matched'],total=old['total'],unexpected=old['unexpected'],cross=old_cross['results'][0]),aligned=dict(matched=new['matched'],total=new['total'],unexpected=new['unexpected'],cross=cross['results']),notes='Synthetic validation only. Inputs for pressure threshold tests allow nonphysical component values. No expected results changed.')
 print(data['aligned']['matched'],new['unexpected'],cross['results'][0])
 Path('fixture_delta.json').write_bytes((json.dumps(data,indent=2)+'\n').encode())
