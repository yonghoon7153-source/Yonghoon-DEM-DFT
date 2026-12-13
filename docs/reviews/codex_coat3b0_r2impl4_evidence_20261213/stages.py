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
assert delta(161)==[t] and sorted(delta(162))==sorted([m,sh,txt]) and all(f.endswith('.md') for f in delta(163))
assert blob(161,t)==blob(162,t)==(root/t).read_bytes()
pins={t:'84d71ebe13a8e0c98d77561905529f1f5941c379ba356fa851074ce43603b78b',m:'b0a40f75eabfb16005f9878cc70bcc09d631207054711441e344c4fa2a3e959d',sh:'cd03aca1fd42f0565dea5cac6a8d61039be47206193fabafa61a6955201bcfc2',txt:'9bf6c10d10e1ade62fe3935ba6984d0716742ab12e901411e58f6e0559884e25'}
for f,h in pins.items():assert sha(blob(162,f))==sha((root/f).read_bytes())==h
def read_pins(n):
 return dict((line.split()[1],line.split()[0]) for line in re.search(r'PINNED_SHA256="\n(.*?)\n"',blob(n,sh).decode(),re.S)[1].splitlines())
pre,post=read_pins(161),read_pins(162)
assert len(pre)==len(post)==21
assert not [f for f in post if sha(blob(162,f))!=post[f]]
drift=[f for f in pre if sha(blob(161,f))!=pre[f]]
for f in [*pre,t,sh,txt]:
 p=Path('red')/f
 p.parent.mkdir(parents=True,exist_ok=True)
 p.write_bytes(blob(161,f))
s=dict(versions=[dict(n=n,source=src[n-1][1],diff=delta(n)) for n in range(161,164)],unchanged_test=sha(blob(161,t)),pins=pins,red_pin_drift=drift,green_pins=len(post))
Path('stages.json').write_bytes((json.dumps(s,indent=2)+'\n').encode())
print(s)
