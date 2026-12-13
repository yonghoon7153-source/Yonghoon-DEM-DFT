from pathlib import Path
import subprocess, sys,json,hashlib,re
root=Path(sys.argv[1]).resolve()
src=json.loads(Path("intake.json").read_bytes())['stack_to_source_and_patch_id']
def git(*args):
 return subprocess.check_output(['git','-c','safe.directory='+root.as_posix(),'-C',str(root),*args])
def sha(b):return hashlib.sha256(b).hexdigest()
def ref(i):return src[i-1][0]
def blob(n,p):return git('show',ref(n)+':'+p)
def delta(i):return git('diff','--name-only',ref(i-1),ref(i)).decode().splitlines()
t='scripts/test_coating_mpm_stage3b_r2.py'
m='scripts/coating_mpm_stage3b_r2.py'
folder='docs/reviews/coating_stage3b0_r2_run_20261213/'
sh=folder+'s3b0_r2_run.sh'
txt=folder+'s3b0_r2_block.txt'
assert delta(165)==[t] and sorted(delta(166))==sorted([m,sh,txt]) and all(f.endswith('.md') for f in delta(167))
assert blob(165,t)==blob(166,t)==(root/t).read_bytes()
pins={t:'df5ba6c5e3fec0a5222330636c6e4405474e9ceef32653d376ab002314b0d518',m:'ab689901ba368029b46a0361c4f23953e4b2e87e43859efc3e6432331de84c33',sh:'dab8e83a41c2ddb799b474db1870f36ff2d7f0421fe5e61d530a4ad90ae225a1',txt:'9a746180c44c377a686fdcbe58edde2209f383a017a79ddf8d26769fb39b2476'}
for f,h in pins.items():assert sha(blob(166,f))==sha((root/f).read_bytes())==h
def read_pins(n):
 return dict((line.split()[1],line.split()[0]) for line in re.search(r'PINNED_SHA256="\n(.*?)\n"',blob(n,sh).decode(),re.S)[1].splitlines())
pre,post=read_pins(165),read_pins(166)
assert len(pre)==len(post)==21
assert not [f for f in post if sha(blob(166,f))!=post[f]]
drift=[f for f in pre if sha(blob(165,f))!=pre[f]]
for f in [*pre,t,sh,txt]:
 p=Path('red')/f
 p.parent.mkdir(parents=True,exist_ok=True)
 p.write_bytes(blob(165,f))
s=dict(versions=[dict(n=n,source=src[n-1][1],diff=delta(n)) for n in range(165,168)],unchanged_test=sha(blob(165,t)),pins=pins,red_pin_drift=drift,green_pins=len(post))
Path('stages.json').write_bytes((json.dumps(s,indent=2)+'\n').encode())
print(s)
