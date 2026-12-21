"""Offline GU mock base used by T/judge.py. Linux + Git + bash.
Synthetic temporary fixtures. A local bare directory acts as origin. Git transport restricted to file.
No GPUs or actual predictions. Collection uses a temporary alternate VOID hash for a
stand-in seal."""
from pathlib import Path
import hashlib, json, tempfile, subprocess, re, sys, shutil
root=Path(sys.argv[1]).resolve()
doc=(root/'kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md').read_text()
rr='tools/wad/run_gb_theta_uma_kgy.sh'
rn=(root/rr).read_text()
def sha(b): return hashlib.sha256(b).hexdigest()
def put(p,s):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(s)
def stub(p,s):
    put(p,'#!/bin/bash\n'+s+'\n')
    p.chmod(0o700)
submit,collect,push,judge=re.findall(r'^\x60\x60\x60bash\n(.*?)^\x60\x60\x60',doc,re.S|re.M)
dst='db/raw/dem_req03_gb_theta_v1_kgy_20260101_000000'
inputs='db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25'
pins={k:re.search('^'+k+'=([0-9a-f]{64})$',collect,re.M).group(1) for k in ['DRV_SHA','RUN_SHA','CK','CODE_SHA']}
report={'source':'7c8400ae7','sha256':{k:sha(x.encode()) for k,x in [('doc',doc),('runner',rn),('submit',submit),('collect',collect),('judge',judge)]}}
assert report['sha256']['collect'].startswith('2f4e2bc8dea73e93')
assert report['sha256']['submit'].startswith('801c2c20fc9261da')
assert report['sha256']['runner']==pins['RUN_SHA'] and pins['RUN_SHA'].startswith('e26c1da775374e9c')
assert pins['CODE_SHA'].startswith('54c3da6244a69d5d')
voidid,voidsha=re.search(r"^VOID='gbthv1_([0-9_]+) ([0-9a-f]{64})'$",collect,re.M).groups()
assert all(("VOID='gbthv1_"+voidid+" "+voidsha+"'") in s for s in [submit,collect,judge])
strict="IFS=$'\\n\\t'\n"
assert report['sha256']['judge'].startswith('86ec08ab97ef187c')
assert sha(push.encode()).startswith('c0e6cc973a3afdec')
def fixture(p,mode,aliases=True):
    real=p/'actual'
    real.mkdir()
    middle=p/'intermediate'
    middle.symlink_to(real)
    home=p/'home#link'
    home.symlink_to(middle)
    j=real/'work/runs/gbthv1_20260101_000000'
    w=real/'work/wt_gbth'
    w.mkdir(parents=True)
    cli=p/'bin'
    env=dict(BOX=str(p),HOME=str(home)+'/' if aliases else str(real),USER='synthetic_acct',LANG='C.UTF-8',LC_ALL='C.UTF-8',TMPDIR=str(p),PATH=str(cli)+':/usr/bin:/bin',MODE=mode,JDLOCAL=str(j),CWD=str(w),GIT_ALLOW_PROTOCOL='file',GIT_CONFIG_GLOBAL='/dev/null',GIT_CONFIG_NOSYSTEM='1',GIT_AUTHOR_NAME='fakeacc',GIT_COMMITTER_NAME='fakeacc',GIT_AUTHOR_EMAIL='fakeacc@example.invalid',GIT_COMMITTER_EMAIL='fakeacc@example.invalid',HF_HUB_OFFLINE='1',CUDA_VISIBLE_DEVICES='',PYTHONDONTWRITEBYTECODE='1')
    def git(*args):
        return subprocess.check_output(['/usr/bin/git','-C',str(w),*args],env=env,text=True,stderr=subprocess.PIPE).strip()
    git('init','-q')
    git('config','user.name','fakeacc')
    git('config','user.email','fakeacc@example.invalid')
    git('config','core.excludesFile',str(p/'ignore'))
    put(p/'ignore','*.log\n')
    stub(cli/'tmux','exit 1')
    stub(cli/'pgrep','exit 1')
    stub(cli/'id','echo "$USER"')
    stub(cli/'getent','echo "u:x:1000:1000::$HOME:/bin/bash"')
    stub(cli/'hostname','''case "$1" in
      -s) echo syntheticnode;;
      -I) echo 2001:db8::77;;
      *) echo syntheticnode.example.invalid;; esac''')
    def sh(body,limit=45):
        return subprocess.run(['/bin/bash','--noprofile','--norc','-c',body],env=env,cwd=p,capture_output=True,text=True,timeout=limit)
    return w,j,real,cli,env,git,sh
docpath='kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md'
pcl=re.search(r"^PIN_CODE='([^']+)'$",submit,re.M).group(1)
assert sha((pcl+'\n').encode())==pins['CODE_SHA']
for row in pcl.splitlines():
    h,f=row.split()
    assert sha((root/f).read_bytes())==h
def node(commit,drv=pins['DRV_SHA'],code=pins['CODE_SHA']):
    return f"MODE=v1-run PLANE=- CPU=1 HF_HUB_OFFLINE=1\ncommit {commit} · 드라이버 sha256 {drv}\n실행기 sha256 {pins['RUN_SHA']}\n코드 사본 sha256 목록 {code} (블록 핀 · 시작 직전 다시 대조)\n"
done='RC=0 WALL_S=27 START=2026-01-01T00:00:00+0900 END=2026-01-01T00:00:27+0900 PREFLIGHT_RC=0 DRIVER_RC=0'
