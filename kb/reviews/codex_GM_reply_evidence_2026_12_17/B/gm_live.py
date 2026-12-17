"""Run against the isolated synthetic cache produced by the GL harness. Never computes an energy."""
import sys,os,hashlib,json,subprocess
from pathlib import Path
wad=Path(sys.argv[1]).resolve()
d=Path(sys.argv[2]).resolve()
runner=(wad/'run_gb_theta_uma_kgy.sh').read_text()
prog=runner.split("BINDPROBE='",1)[1].split("'\nVERS_LINE=",1)[0]
sha=hashlib.sha256((d/'umafix/ckpt/small/uma-s-1p1.pt').read_bytes()).hexdigest()
home=d/'umafix2/runs/GL/positive/home'
assert home.is_dir()
out={}
for name,k in [('positive',sha),('wrong_expected','0'*64)]:
 c=subprocess.run([sys.executable,'-I','-c',prog,str(wad),k],encoding="utf8",capture_output=True,timeout=600,
 env=dict(PATH="/usr/bin:/bin",HOME=str(home),HF_HUB_OFFLINE="1",OMP_NUM_THREADS="1",CUDA_VISIBLE_DEVICES="",OPENBLAS_NUM_THREADS="1"))
 out[name]={'rc':c.returncode,'checks':[l.replace(str(home),"~").replace(str(d),"<tmp>") for l in c.stdout.splitlines() if l.startswith('bind_') and not l.startswith('bind_secs=')]}
 if c.returncode and name=='positive':print(c.stderr[-600:],file=sys.stderr)
print(json.dumps(out,indent=2,ensure_ascii=False))
