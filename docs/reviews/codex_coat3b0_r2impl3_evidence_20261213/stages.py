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
assert delta(156)==delta(157)==[t] and sorted(delta(158))==sorted([m,sh,txt]) and all(f.endswith('.md') for f in delta(159))
assert blob(157,t)==blob(158,t)==(root/t).read_bytes()
pins={t:'52c3ec0358c9fd983b0950766a9bc3592a249c2e9fd397aa9073c70efea4d4f8',m:'fac01b946e437d10b9daef286bce77b4009e0110b9953018f7a2aa0a33075872',sh:'02a9d264c70426dbb4d24f30b3f68f954df9911559f532541585aff4527f692f',txt:'ec4c390790accf5d65066fbea6ec3028d35faf8ed8a5b1f47617e4cbf4f0abc3'}
for f,h in pins.items():assert sha(blob(158,f))==sha((root/f).read_bytes())==h
def read_pins(n):
 return dict((line.split()[1],line.split()[0]) for line in re.search(r'PINNED_SHA256="\n(.*?)\n"',blob(n,sh).decode(),re.S)[1].splitlines())
pre,post=read_pins(157),read_pins(158)
assert len(pre)==len(post)==21
assert not [f for f in post if sha(blob(158,f))!=post[f]]
drift=[f for f in pre if sha(blob(157,f))!=pre[f]]
for f in [*pre,t,sh,txt]:
 p=Path('red')/f
 p.parent.mkdir(parents=True,exist_ok=True)
 p.write_bytes(blob(157,f))
for f in [*pre,t,sh,txt]:
 p=Path('red156')/f
 p.parent.mkdir(parents=True,exist_ok=True)
 p.write_bytes(blob(156,f))
s=dict(first_test=sha(blob(156,t)),versions=[dict(n=n,source=src[n-1][1],diff=delta(n)) for n in range(156,160)],unchanged_test=sha(blob(157,t)),pins=pins,red_pin_drift=drift,green_pins=len(post))
Path('stages.json').write_bytes((json.dumps(s,indent=2)+'\n').encode())
print(s)
