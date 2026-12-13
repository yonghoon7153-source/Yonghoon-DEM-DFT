"""Confirm pinned objects on the replayed tree. Shared records are compared only by object ID."""
import json,hashlib,subprocess,sys,re
from pathlib import Path
root=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root/'scripts'))
from make_coating_stage3b0_block import FORBIDDEN_ALIASES
intake=json.loads(Path("intake.json").read_bytes())
stack=intake['stack_to_source_and_patch_id']
def commit(n):return stack[n-1][0]
def git(*args):
    return subprocess.check_output(['git','-c','safe.directory='+root.as_posix(),'-C',str(root),*args])
def digest(p):return hashlib.sha256(p).hexdigest()
def oid(k,path):return git('rev-parse',commit(k)+':'+path).decode().strip()
assert stack[104][2]=='c428adaa551b3490168781e92faf6a865a83220d'
seal='docs/data/coating_stage3b0_20261213'
path=root/seal
checks=(path/'SHA256SUMS.txt').read_text().splitlines()
files={p.relative_to(path).as_posix():p.read_bytes() for p in path.rglob('*') if p.is_file()}
assert len(checks)==10 and len(files)==11 and set(files)-{'SHA256SUMS.txt'}=={s.split()[1] for s in checks}
for item in checks:
    sha,f=item.split()
    assert digest(files[f])==sha
def hygiene(b):
    assert b'\r' not in b and b'\xef\xbb\xbf' not in b
    assert not any(a.lower().encode() in b.lower() for a in FORBIDDEN_ALIASES)
    assert not re.search(rb'(?i)(?:\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b|\b[a-z]:[\\/]|[\\/](?:home|users|root)[\\/]|[\w.+-]+@[\w.-]+\.\w+)',b)
for f,b in files.items():
    assert b==git('show',commit(128)+':'+seal+'/'+f)==git('show',commit(167)+':'+seal+'/'+f)
    hygiene(b)
for f in ['coating_stage3b0_r2_prereg_draft_20261213.md','codex_coat3b0_r2impl5_request_20261213.md']:
    hygiene((root/'docs/reviews'/f).read_bytes())
provenance=json.loads(files['stage3b0_summary.json'])['provenance']
pins={}
counts={}
for key,count in [('pinned_7_sources',7),('code_hashes',7),('stage3b_code_hashes',8)]:
    counts[key]=len(provenance[key])
    assert counts[key]==count
    for f,expect in provenance[key].items():
        assert expect==digest((root/f).read_bytes())==digest(git('show',commit(167)+':'+f))
        pins[f]=expect
old=json.loads((root/'docs/reviews/codex_coat3b_impl4_evidence_20261211/locks4.json').read_bytes())
for f,d in {**old['locked'],**old['additional_pins'],'scripts/coating_mpm_stage3b.py':old['impl_sha256']}.items():
    assert pins[f]==d
trees=['docs/data/'+x for x in ['coating_stage3a0_20261207','coating_stage3a1_20261210','coating_stage3a1_supp_20261210']]
shared=['CLAUDE.md','docs/reviews/findings.json','docs/session_20260923_progress.md']
stable={}
for f in list(pins)+trees+shared+[seal]:
    a=128 if f==seal else 101
    stable[f]=oid(a,f)
    assert stable[f]==oid(167,f),f

prereg='docs/reviews/coating_stage3b0_r2_prereg_draft_20261213.md'
assert digest((root/prereg).read_bytes())=='7e206f0ce83c2dc5d63b290049a7ef45b97447f1b9b7abec783a1a2f153f35b1'
assert oid(146,prereg)==oid(150,prereg)==oid(167,prereg)
assert stack[146][1]=='d74ef53d5c7c5dec16808548bc8ee983dbca64ba' and stack[146][2]=='d7a9b22de746ea788663290c57113456f3580108'
assert stack[150][1]=='b74b23922650fa379f2b977a121b318f05456495' and stack[150][2]=='2f2cc24f48dd7800a897e9ec0123fb2f14f5a323'
prior=json.loads((root/'docs/reviews/codex_coat3b0_r2v3_evidence_20261213/u3.json').read_bytes())
assert stable==prior["unchanged_oid_since_101_except_seal_since_128"] and pins==prior['verified_sha256']
assert not git('diff','--name-only',commit(163),commit(167),'--','docs/data',*shared,*list(pins),prereg)
changed=git('diff','--name-only',commit(163),commit(167)).decode().splitlines()
assert sorted(f for f in changed if f.startswith('scripts/'))==['scripts/coating_mpm_stage3b_r2.py','scripts/test_coating_mpm_stage3b_r2.py']
assert not any('suyoung_3d_wave1' in f for f in changed)
assert all(f.startswith(('scripts/', 'docs/reviews/coating_stage3b0_r2_run_', 'docs/reviews/codex_coat3b0_r2impl_', 'docs/reviews/codex_review_coat3b0_r2impl4_', 'docs/reviews/codex_coat3b0_r2impl5_', 'docs/reviews/codex_coat3b0_r2impl4_', 'docs/reviews/codex_coat3b0_r2impl2_', 'docs/collab/agy_to_claude/')) for f in changed)
for f in files:assert files[f]==git('show',commit(163)+':'+seal+'/'+f)
data=dict(disjoint_163_to_167=changed,part_A_byte_identity=len(files),part_A_checks=len(checks),provenance=counts,distinct=len(pins),verified_sha256=pins,unchanged_oids=stable,v32=oid(167,prereg),shared_records=len(shared),wave1f_1g_changed=0,seal_hygiene_hits=0)
Path('locks.json').write_bytes((json.dumps(data,indent=2)+chr(10)).encode())
print('verified',len(files),counts,len(pins),len(changed))
