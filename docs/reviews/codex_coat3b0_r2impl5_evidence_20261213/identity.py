"""Check alias hits by line number only, script lineage and replay identity."""
from pathlib import Path
import sys,hashlib,re, json,subprocess
root=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root/'scripts'))
from make_coating_stage3b0_block import FORBIDDEN_ALIASES
meta=json.loads(Path('intake.json').read_bytes())
st=json.loads(Path('stages.json').read_bytes())
red={}
for n,f in [(165,'red.local.log')]:
 txt=Path(f).read_text(encoding='utf8')
 assert 'FAILED (failures=1)' in txt and 'RI-02 upward bypass not rejected' in txt
 red[str(n)]='RI-02 upstream acceptance of raised P_bar_W before fix'
checks={}
import zipfile
for prefix,scripts,archive in [('r2impl',['r2','r4','r5'],sys.argv[2]),('r2impl2',['c4extra','block_plus'],sys.argv[3]),('r2impl3',['sparse','dwell','window','link','export_check','rollback','d5'],sys.argv[4]),('r2impl4',['bands','bounds','bound_export','pinch_lower','current_block','block_e3'],sys.argv[5])]:
 old=root/('docs/reviews/codex_coat3b0_'+prefix+'_evidence_20261213')
 with zipfile.ZipFile(archive) as z:
  for k in scripts:
   b=(old/(k+'.py')).read_bytes()
   name='files/'+old.relative_to(root).as_posix()+'/'+k+'.py'
   assert z.read(name)==b
   checks[k]=hashlib.sha256(b).hexdigest()
def hits(b):
 return [i for i,x in enumerate(b.splitlines(),1) for a in FORBIDDEN_ALIASES if a.lower().encode() in x.lower()]
hyg={}
for name in [*st['pins'],'docs/reviews/codex_coat3b0_r2impl5_request_20261213.md']:
 b=(root/name).read_bytes()
 lines=hits(b)
 v=dict(cr=b.count(b'\r'),bom=b.count(b'\xef\xbb\xbf'),alias_lines=lines)
 if lines:
  prior=subprocess.check_output(['git','-c','safe.directory='+root.as_posix(),'-C',str(root),'show',meta['stack_to_source_and_patch_id'][162][0]+':'+name])
  v.update(prior_identical_lines=all(b.splitlines()[i-1] in prior.splitlines() for i in lines),
           pattern_only=all(b'(?i)' in b.splitlines()[i-1] for i in lines))
 hyg[name]=v
print(hyg)
d=dict(replay_script_hashes=checks,verified_from_review_archive=len(checks),hygiene=hyg,
       red=red)
Path('identity.json').write_bytes((json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode())
