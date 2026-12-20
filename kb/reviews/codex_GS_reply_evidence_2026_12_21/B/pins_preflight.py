"""Offline pin preflight. Extract shipped code_copy/code_ok. No driver or predictor invocation."""
from pathlib import Path
import subprocess,tempfile,hashlib,sys,json,re,shutil
root=Path(sys.argv[1]).resolve()
doc=(root/'kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md').read_text()
rn=(root/'tools/wad/run_gb_theta_uma_kgy.sh').read_text()
sub,coll,judge=re.findall(r'^\x60\x60\x60bash\n(.*?)^\x60\x60\x60',doc,re.M|re.S)
sha=lambda b:hashlib.sha256(b).hexdigest()
def literal(n,doc):return re.search("^"+n+"='(.*?)'$",doc,re.M|re.S).group(1)
def unpack(n,doc):return {q:h for h,q in [x.split('  ') for x in literal(n,doc).splitlines()]}
def pin(n,doc):return re.search(r'^'+n+r'=([a-f0-9]{64})',doc,re.M).group(1)
inputs=unpack('PIN_IN',sub)
files=unpack('PIN_CODE',sub)
c=pin('CODE_SHA',coll)
source=root/'db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25'
assert sha(rn.encode()).startswith("e26c1da775374e9c")
assert sha((root/'tools/wad/theta_v1_kgy_pins.py').read_bytes()).startswith('031d5b57a780bfc5')
assert c.startswith('54c3da6244a69d5d')
assert literal("PIN_PATHS",judge)==' '.join(files)
assert len(inputs)==19 and inputs==unpack('PIN_IN',coll) and literal('PIN_IN',sub)==literal('PIN_IN',coll)
assert len(files)==6 and list(files)==re.search(r'^CODE_FILES="([^"]+)"',rn,re.M).group(1).split()
assert all(sha((root/f).read_bytes())==h for f,h in files.items())
assert all(sha((source/f).read_bytes())==h for f,h in inputs.items())
assert (literal('PIN_CODE',sub)+'\n').encode()==''.join(h+'  '+q+'\n' for q,h in files.items()).encode()
assert sha((literal('PIN_CODE',sub)+'\n').encode())==c
assert pin("DRV_SHA",coll)==files['tools/wad/gb_theta_uma.py'] and pin("RUN_SHA",coll)==files['tools/wad/run_gb_theta_uma_kgy.sh']
assert pin('CK',coll)==json.loads((root/'db/properties/uma_checkpoint_provenance_2026_09_13.json').read_text())['기준_체크포인트']['sha256']
out={'judge_PIN_PATHS':literal('PIN_PATHS',judge),'code':files,'in':inputs,'CODE_SHA':c,'runner_code_order':True,'submit_collect_consistent':True,'ledger_pin_matched':True}
def vlist(doc):
 return re.search(r"^VOID='(.*?)'$",doc,re.M|re.S).group(1)
vv=re.search(r"^VOID_RUNS='(.*?)'",rn,re.M).group(1)
out['void_all_blocks_runner']=all(vlist(x)==vv for x in (sub,coll,judge))
pcdoc=(root/'kb/projects/dem_req03_theta_v1_kgy_precheck_2026_12_18.md').read_text()
precheck=re.findall(r'^\x60\x60\x60bash\n(.*?)^\x60\x60\x60',pcdoc,re.M|re.S)[0]
out['void_matches_precheck']='VID='+vv.replace(' ','; VS=')+';' in precheck
assert out['void_matches_precheck'] and out['void_all_blocks_runner']
out['blocks']={k:sha(v.encode()) for k,v in zip(('submit','collect','judge','precheck'),(sub,coll,judge,precheck))}
assert [s[:16] for s in out['blocks'].values()]==['c382d2de11c1db4e','331538d71971cdf2','9a5819908f2797a4','e9afa7f01c6d5a07']
func='\n'.join(l for l in rn.splitlines() if l.startswith(('CODE_FILES=','V1REF=','say() {')))+'\n'+rn[rn.index('code_list() {'):rn.index('check() {  \n') if 'check() {  \n' in rn else rn.index('\ncheck() {',rn.index('code_list() {'))]
with tempfile.TemporaryDirectory() as t:
 p=Path(t)
 env=dict(PATH='/usr/bin:/bin',PC=c,R=t,REPO=str(root),LANG='C.UTF-8')
 def shell(cmd):return subprocess.run(['bash','--norc','-c',func+'\n'+cmd],cwd=p,capture_output=True,env=env)
 a=shell('code_copy && code_ok');out['code_copy_ok_rc']=a.returncode
 assert a.returncode==0, a.stderr[:150]
 assert all(sha((p/'code'/f).read_bytes())==h for f,h in files.items())
 assert all(sha((p/'code/db/raw/dem_req03_gb_sep_010_398866'/f).read_bytes())==h for f,h in inputs.items())
 # Copy just the pinned inputs into an isolated scratch directory. Run only
 # the two §2 checks at ③. Change one copied file at a time and restore.
 raw=p/'in';raw.mkdir()
 for name in inputs: shutil.copyfile(source/name,raw/name)
 env.update(S=str(raw),W=str(p/'code'),PIN_CODE=literal('PIN_CODE',sub),PIN_IN=literal('PIN_IN',sub))
 section=sub[sub.index(' && echo "== ③'):sub.index(' && echo "== ④')]
 assert section.count('sha256sum')==3 and 'git ' not in section
 check='true '+section+' && true'
 assert shell(check).returncode==0
 out['input_drift_submit_rc']={}
 for name in inputs:
  q=raw/name; original=q.read_bytes()
  q.write_bytes(original+b'\n')
  out['input_drift_submit_rc'][name]=shell(check).returncode
  q.write_bytes(original)
 assert all(out['input_drift_submit_rc'].values()) and shell(check).returncode==0
 out['drift_rc']={}
 for n in files:
  q=p/'code'/n; orig=q.read_bytes();q.write_bytes(orig+b'\n')
  out['drift_rc'][n]=shell('code_ok').returncode
  q.write_bytes(orig)
 assert all(out['drift_rc'].values())
print(json.dumps(out,indent=2))
