"""Check alias hits by line number only, script lineage and replay identity."""
from pathlib import Path
import sys,hashlib,re, json,subprocess
root=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root/'scripts'))
from make_coating_stage3b0_block import FORBIDDEN_ALIASES
meta=json.loads(Path('intake.json').read_bytes())
st=json.loads(Path('stages.json').read_bytes())
red=Path('red.local.log').read_text(encoding='utf8')
assert 'FAILED (failures=2)' in red and 'RI-01 failed to reject' in red and 'FAIL sha256 mismatch: scripts/test_coating_mpm_stage3b_r2.py' in red and 'used=59 + req=1 <= cap=60' in red
old=root/'docs/reviews/codex_coat3b0_r2impl_evidence_20261213'
checks={}
for k in ['r2','r3','cross','r4','r5']:
 b=(old/(k+'.py')).read_bytes()
 checks[k]=hashlib.sha256(b).hexdigest()
with __import__('zipfile').ZipFile(sys.argv[2]) as z:
 for k in checks:
  name='files/'+old.relative_to(root).as_posix()+'/'+k+'.py'
  assert hashlib.sha256(z.read(name)).hexdigest()==checks[k]
def hits(b):
 return [i for i,x in enumerate(b.splitlines(),1) for a in FORBIDDEN_ALIASES if a.lower().encode() in x.lower()]
hyg={}
for name in [*st['pins'],'docs/reviews/codex_coat3b0_r2impl2_request_20261213.md']:
 b=(root/name).read_bytes()
 lines=hits(b)
 v=dict(cr=b.count(b'\r'),bom=b.count(b'\xef\xbb\xbf'),alias_lines=lines)
 if lines:
  prior=subprocess.check_output(['git','-c','safe.directory='+root.as_posix(),'-C',str(root),'show',meta['stack_to_source_and_patch_id'][149][0]+':'+name])
  v.update(prior_identical_lines=all(b.splitlines()[i-1] in prior.splitlines() for i in lines),
           pattern_only=all(b'(?i)' in b.splitlines()[i-1] for i in lines))
 hyg[name]=v
print(hyg)
d=dict(replay_script_hashes=checks,verified_from_review_archive=len(checks),hygiene=hyg,
       red={'test_07':'mutation accepted','test_08':'quota permitted 59+1 for seven workers, old test pin stopped mock dispatch, expected resource rejection message absent'})
Path('identity.json').write_bytes((json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode())
