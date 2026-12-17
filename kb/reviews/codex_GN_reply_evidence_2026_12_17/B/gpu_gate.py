"""Test actual GPU gate text with a local nvidia-smi substitute. Never contacts a GPU or a job system."""
import os,re,tempfile,time,json,subprocess,sys,hashlib
from pathlib import Path
rn=(Path(sys.argv[1])/'tools/wad/run_gb_theta_uma_kgy.sh').read_text()
assert hashlib.sha256(rn.encode()).hexdigest().startswith('7a13ec5531b3e68a')
gate='set -u\n'+ '\n'.join(l for l in rn.splitlines() if l.startswith(('GPU_TOTAL_MAX=','SMI_T=','UTIL_MAX=','RESTRICTED_MSG=','say() {'))) + '\n'+rn[rn.index('gpu_ok() {'):rn.index('bind_ok() {')]+'\ngpu_ok\n'
smi=r'''#!/bin/bash
msg='Process-level GPU information is restricted.'
case "$1" in
 --query-gpu=index,name,memory.used,memory.total)
  echo read >> ramlog
  echo "0, NVIDIA GeForce RTX 3090, $(cat mem), 24576";;
 --query-compute-apps=*)
  case "$CASE" in rc2) echo "$msg"; exit 2;; rc0) echo "$msg"; exit 0;;
   extended) echo "$msg x"; exit 1;; blank_line) printf '%s\n\n' "$msg";exit 1;;
   extra) echo "$msg";echo other >&2;exit 1;;
   noproc) exit 0;; procbusy) echo '123, 1024';exit 0;;
   stderr) echo "$msg" >&2;exit 1;; *) echo "$msg"; exit 1;; esac;;
 --query-gpu=utilization.gpu)
  echo sample >> sampled
  n=$(wc -l < sampled)
  case "$CASE:$n" in
   bad:2) echo '[N/A]';; high:2) echo 31;; overflow:2) echo '99999999999999999999999999';;
   failed:2) exit 2;; split:2) echo '2 1';; stale:2) echo 16000 > mem;echo 18;;
   *) echo 30;; esac;;
 *) exit 10;; esac
'''
out={}
for k in 'limit stale mem_high rc2 rc0 extra extended blank_line stderr noproc procbusy high bad failed overflow split missing_seq short_seq broken_sleep'.split():
 with tempfile.TemporaryDirectory() as tmp:
  p=Path(tmp);(p/'mem').write_text('8001' if k=='mem_high' else '8000')
  def exe(name,content):
   f=p/name; f.write_text(content);f.chmod(0o755)
  exe('nvidia-smi',smi)
  if k in ('missing_seq','short_seq'):exe('seq','#!/bin/bash\n'+('echo 1\n' if k=='short_seq' else '')+'exit 1\n')
  if k not in ('stale','limit'):exe('sleep','#!/bin/bash\nexit '+('1' if k=='broken_sleep' else '0')+'\n')
  t=time.monotonic()
  c=subprocess.run(['bash','--norc','--noprofile','-c',gate],cwd=tmp,env=dict(PATH=tmp+':/usr/bin:/bin',CASE=k,LANG='C.UTF-8'),capture_output=True,timeout=35)
  count=lambda x:len((p/x).read_text().splitlines()) if (p/x).exists() else 0
  out[k]=dict(rc=c.returncode,util_count=count('sampled'),memory_count=count('ramlog'),memory_at_return=int((p/'mem').read_text()),real_5s=k in ('limit','stale'),elapsed_s=round(time.monotonic()-t,2),restricted_recorded='제한 갈래 ✓' in c.stdout.decode(),shell_warn=bool(c.stderr))
print(json.dumps(out,indent=2))
