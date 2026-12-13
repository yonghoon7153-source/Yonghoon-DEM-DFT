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
    assert b==git('show',commit(128)+':'+seal+'/'+f)==git('show',commit(146)+':'+seal+'/'+f)
    hygiene(b)
for f in ['coating_stage3b0_r2_prereg_draft_20261213.md','codex_coat3b0_r2v3_closure_request_20261213.md']:
    hygiene((root/'docs/reviews'/f).read_bytes())
provenance=json.loads(files['stage3b0_summary.json'])['provenance']
pins={}
counts={}
for key,count in [('pinned_7_sources',7),('code_hashes',7),('stage3b_code_hashes',8)]:
    counts[key]=len(provenance[key])
    assert counts[key]==count
    for f,expect in provenance[key].items():
        assert expect==digest((root/f).read_bytes())==digest(git('show',commit(146)+':'+f))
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
    assert stable[f]==oid(146,f),f
changed=git('diff','--name-only',commit(140),commit(146)).decode().splitlines()
assert not any(f.startswith(('scripts/','docs/data/')) or 'suyoung_3d_wave1' in f for f in changed)
assert not git('diff','--name-only',commit(101),commit(146),'--',*trees,*shared,*list(pins))
assert not git('diff','--name-only',commit(140),commit(146),'--','scripts','docs/data','docs/reviews/suyoung_3d_wave1g_10c12c_conv_20261211')
assert not git('diff','--name-only',commit(144),commit(146),'--','scripts','docs/data',*shared)
delta=git('diff','--name-only',commit(145),commit(146)).decode().splitlines()
assert len(delta)==3 and all(f.startswith("docs/") and f.endswith(".md") for f in delta)
for f in delta:hygiene((root/f).read_bytes())
prev=json.loads((root/"docs/reviews/codex_coat3b0_res_r2_evidence_20261213/pins.json").read_bytes())
assert stable==prev["unchanged_oid_since_101_except_seal_since_128"] and pins==prev['verified_sha256']
for f in files:assert files[f]==git('show',commit(144)+':'+seal+'/'+f)
assert stack[142][1]=="a2894c4adc6218460174904c71a71c30a8cf9f4a" and stack[142][2]=='10c4b06a5788199120269e1e1c95171e90ce106b'
assert stack[141][1]=="8ae12603bb4d00e37326b98f4fcf00d98ccca71e"
assert stack[144][1]=="df827fc302e3a7a819ba0ae0b7491f3c0530099b" and stack[144][2]=="c616ff214a9c60c398e3cc9481e367143251fb2b"
record=dict(change_145_146=delta,self_excluding=len(checks),sealed_bytes_verified=len(files),hygiene_hits=0,scan_seal_plus_three_texts=14,
            matched=counts,distinct_paths=len(pins),source_head_recorded=provenance.get('git_head_sha'),verified_sha256=pins,
            unchanged_oid_since_101_except_seal_since_128=stable,changes_140_146=len(changed),wave1f_1g_changed=0)
Path("u3.json").write_bytes((json.dumps(record,indent=2)+'\n').encode())
print(counts,len(pins),len(changed))
