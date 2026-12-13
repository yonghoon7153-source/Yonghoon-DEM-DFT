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
assert delta(152)==[t] and sorted(delta(153))==sorted([m,sh,txt]) and all(f.endswith('.md') for f in delta(154))
assert blob(152,t)==blob(153,t)==(root/t).read_bytes()
pins={t:'b790a83287455f97dad200c8584cf64cddfc631085ecbc8dbcfc8f19bfa7dbde',m:'af2f4b80cd1f48c46fcffcfc1183cc43b45e28c5f18547a83fa0411d44c23bb0',sh:'6b95f60ae6d3abbd3d6eecd71e6663bfe2f449d1c137c88adaf7965f087045ac',txt:'181617b1b9346a1298633ff3144e0f955b34747c07a8894996271245b74ba710'}
for f,h in pins.items():assert sha(blob(153,f))==sha((root/f).read_bytes())==h
def read_pins(n):
 return dict((line.split()[1],line.split()[0]) for line in re.search(r'PINNED_SHA256="\n(.*?)\n"',blob(n,sh).decode(),re.S)[1].splitlines())
pre,post=read_pins(152),read_pins(153)
assert len(pre)==len(post)==21
assert not [f for f in post if sha(blob(153,f))!=post[f]]
drift=[f for f in pre if sha(blob(152,f))!=pre[f]]
for f in [*pre,t,sh,txt]:
 p=Path('red')/f
 p.parent.mkdir(parents=True,exist_ok=True)
 p.write_bytes(blob(152,f))
s=dict(versions=[dict(n=n,source=src[n-1][1],diff=delta(n)) for n in range(152,155)],unchanged_test=sha(blob(152,t)),pins=pins,red_pin_drift=drift,green_pins=len(post))
Path('stages.json').write_bytes((json.dumps(s,indent=2)+'\n').encode())
print(s)
