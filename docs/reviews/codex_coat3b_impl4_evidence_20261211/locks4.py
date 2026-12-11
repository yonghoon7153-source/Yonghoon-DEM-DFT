"""Offline only. Invoke from the isolated tree root. No production arms."""
from pathlib import Path
import json, hashlib, csv, sys, subprocess, tempfile, re, collections
sys.path.insert(0,str(Path.cwd()/'scripts'))
import coating_mpm_stage3b as b
import make_coating_stage3b0_block as maker
import test_coating_mpm_stage3b as tests
def git(*args):
    return subprocess.check_output(['git','-c','safe.directory='+Path.cwd().as_posix(),*args])
def sha(data): return hashlib.sha256(data).hexdigest()
prev='84a6ecf92576bf38cacf8c76b36cfcd2e18f64ed'
tip='5da02741acfa39711976a4b89d0e892b73af4f8c'
keys=['docs/reviews/codex_coat3b_impl3_closure_request_20261211.md','docs/reviews/codex_coat3b_impl2_closure_request_20261210.md','docs/reviews/codex_coat3b_impl_request_20261210.md','CLAUDE.md','docs/reviews/findings.json','docs/session_20260923_progress.md']+['docs/data/coating_'+name for name in ('stage3a0_20261207','stage3a1_20261210','stage3a1_supp_20261210')]
pins=json.loads((Path(keys[-1])/'stage3a1_supp_summary.json').read_bytes())['provenance']['pinned_7_sources']
assert len(pins)==7
pins.update(tests.LOCKED_HASHES)
assert len(pins)==10
assert all(sha(Path(k).read_bytes())==v for k,v in pins.items())
def oid(ref,k):return git('rev-parse',ref+':'+k).decode().strip()
assert all(oid(prev,k)==oid(tip,k) for k in keys+list(pins))
changes=git('diff','--name-only',prev,tip).decode().splitlines()
assert len(changes)==37
def aliases(f):
    s=Path(f).read_bytes().lower()
    return [i for i,l in enumerate(s.splitlines(),1) if any(a.encode() in l for a in maker.FORBIDDEN_ALIASES)]
hits={k:aliases(k) for k in changes if aliases(k)}
bad=re.compile(rb'(?i)(?:\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b|\b[a-z]:[\\/]|[\\/](?:home|users|root)[\\/]|[\w.+-]+@[\w.-]+\.\w+)')
rec=dict(source=tip,prior=prev,unchanged={k:oid(tip,k) for k in keys},locked=pins,changes=len(changes),
 changed_alias_lines=hits,changed_private_hits=sum(len(bad.findall(Path(k).read_bytes())) for k in changes),
 pinned_alias_lines={k:aliases(k) for k in maker.CODE_PINS if aliases(k)},pins_ok=sum(sha(Path(k).read_bytes())==v for k,v in maker.CODE_PINS.items()),
 impl_sha256=sha(Path('scripts/coating_mpm_stage3b.py').read_bytes()))
with tempfile.TemporaryDirectory() as tmp:
    p=Path(tmp)
    red='d6fc57ca2'
    rec['additional_pins']={k:sha(Path(k).read_bytes()) for k in ('scripts/test_coating_mpm_stage3b.py','docs/reviews/coating_stage3b_and_3a2_prereg_draft_20261210.md')}
    rec['test_first_sha256']=sha(git('show',red+':scripts/test_coating_mpm_stage3b.py'))
    rec['red_then_green']=git('rev-parse','bc248b6cb^')==git('rev-parse',red)
    for k in list(maker.CODE_PINS)+['scripts/make_coating_stage3b0_block.py']+[q.as_posix() for q in Path('docs/reviews/coating_stage3b0_run_20261210').iterdir() if q.is_file()]:
        if not git('ls-tree',red,'--',k):continue
        (p/k).parent.mkdir(parents=True,exist_ok=True)
        (p/k).write_bytes(git('show',red+':'+k))
    x=subprocess.run([sys.executable,'-B','-W','default','-m','unittest','-v','-k','IMPL3_1211_final_closure_counterexamples','scripts.test_coating_mpm_stage3b'],cwd=p,capture_output=True)
    rec['before_impl']={'rc':x.returncode,'counts':re.findall('Ran [0-9]+ tests|errors=[0-9]+|failures=[0-9]+',x.stderr.decode(errors='ignore')),'types':dict(collections.Counter(re.findall(r'^(\w+Error):',x.stderr.decode(errors='ignore'),re.M)))}
    eng=b.cm.load_engine()
    y=b.s2c.run_cluster_arm_stage2c(eng,'T3B1_DIRECT',pinch_frac=.25,out=p/'independent',n_steps_override=25,limit_s=3600.)
    z=b.run_stage3b_compat_stage2c_regression(eng,out=p/'candidate',n_steps_override=25)
    du=(p/'independent'/'trace.csv').read_bytes()
    dv=(p/'candidate'/'trace.csv').read_bytes()
    rows=list(csv.DictReader(du.decode().splitlines()))
    rec['compat']={'status':[y['status'],z['status']],'steps':[y['steps_done'],z['steps_done']],'csv_rows':len(rows),'byte_equal':du==dv,'sha256':[sha(du),sha(dv)],'phase_counts':dict(collections.Counter(r['phase'] for r in rows)),'maxima':{k:max(abs(float(r[k])) for r in rows) for k in rows[0] if 'blade' in k or 'am_n' in k}}
print(json.dumps(rec,sort_keys=True,indent=2))


