"""GQ. Restriction probe with a local nvidia-smi fixture. No real device or driver invocation."""
import sys,os,time,hashlib,tempfile,subprocess,json
from pathlib import Path
rn=(Path(sys.argv[1])/'tools/wad/run_gb_theta_uma_kgy.sh').read_text()
assert hashlib.sha256(rn.encode()).hexdigest().startswith('f45884d4177eeb23')
get=lambda a,b: rn[rn.index(a):rn.index(b,rn.index(a))]
gate='set -u\nSMI_D=""\n'+'\n'.join(l for l in rn.splitlines() if l.startswith(('GPU_TOTAL_MAX=','SMI_T=','UTIL_MAX=','RESTRICTED_MSG=','say() {')))+'\n'+get('trim_sp() {','home_ok() {')+get('gpu_ok() {','bind_ok() {')+'\ngpu_ok\n'
smi=r'''#!/bin/bash
msg='Process-level GPU information is restricted.'
case "$1" in
  --query-gpu=index,name,memory.used,memory.total)
    echo x >> ramlog
    x=8000
    case "$CASE" in mem_high) x=8001;; mem_overflow) x=99999999999999999999;; mem_split) x='3 811';; mem_nul) printf '0, NVIDIA GeForce RTX 3090, 7\000000, 24576\n'; exit 0;; esac
    echo "0, NVIDIA GeForce RTX 3090, $x, 24576";;
  --query-compute-apps=*)
    case "$CASE" in
      app_pid_nul) printf '233, 10\00000\n'; exit 0;;
      busy|drop_after_one|io_fail|over) echo '233, 2500'; exit 0;;
      tr_fail) printf 'Process-level GPU information is restr\0icted.\n';exit 1;;
      btn) echo '233, 1023'; exit 0;;
      bth) echo '233, 1024'; exit 0;;
      rc2) echo "$msg"; exit 2;; rc0) echo "$msg"; exit 0;;
      app_nul) printf 'Process-level GPU information is restr\0icted.\n';exit 1;;
      extra) echo "$msg";echo other >&2;exit 1;; no_nl) printf %s "$msg";exit 1;;
      extended) echo "$msg x";exit 1;; blank_line) printf '%s\n\n' "$msg";exit 1;;
      noproc|mem_split|mem_overflow) exit 0;; procbusy) echo '123, 1024';exit 0;;
      stderr) echo "$msg" >&2;exit 1;; *) echo "$msg";exit 1;;
    esac;;
  --query-gpu=memory.used,utilization.gpu)
    date +%s%N >> sampled
    n=$(wc -l < sampled)
    case "$CASE:$n" in
      failed:2) exit 2;; split:2) echo '8000, 2 1';; stale:2) echo '16000, 18';; last:3) echo '8001, 30';;
      util_nul:2) printf '8000,2\0001\n';; bad:2) echo '8000, [N/A]';; high:2) echo '8000, 31';;
      overflow:2) echo '8000, 99999999999999999999999999';; under:2) echo '8000, -2';;
      blank_util:2) printf '8000, 30\n\n';; tab:2) printf '8000,\t30\n';;
      two:2) printf '8000, 30\n9000, 70\n';; comma:2) echo '8000, 10,';;
      zeropad:2) echo '008000, 000031';; no_nl:*) printf '8000, 20';;
      *) echo ' 8000 , 30 ';; esac;;
  *) exit 10;; esac
'''
out={}
for k in 'limit stale last mem_high mem_overflow mem_split rc2 rc0 extra no_nl extended blank_line stderr noproc procbusy high bad failed overflow split missing_seq short_seq broken_sleep under blank_util tab two comma zeropad app_nul util_nul mem_nul app_pid_nul mktemp_failed tr_fail busy btn bth io_fail drop_after_one'.split():
 with tempfile.TemporaryDirectory() as tmp:
  p=Path(tmp)
  def exe(n,content):
   f=p/n;f.write_text(content);f.chmod(0o755)
  exe('nvidia-smi',smi)
  if k in ('missing_seq','short_seq'):exe('seq','#!/bin/bash\n'+('echo 1\n' if k=='short_seq' else '')+'exit 1\n')
  if k not in ('stale','limit','last'):exe('sleep','#!/bin/bash\nexit '+('1' if k=='broken_sleep' else '0')+'\n')
  if k=='mktemp_failed':exe('mktemp','#!/bin/bash\nexit 9\n')
  if k=='tr_fail':exe('tr','#!/bin/bash\nexit 1\n')
  if k=='io_fail':exe('cat','#!/bin/bash\ncase "$2" in "$TMPDIR"/gbthv1smi.*/a) exit 1;; esac\nexec /bin/cat "$@"\n')
  if k=='drop_after_one':
   exe('tr',"""#!/bin/bash
f=$(readlink /proc/self/fd/0)
/usr/bin/tr "$@"; rc=$?
case "$f" in "$TMPDIR"/gbthv1smi.*/a)
  echo yes > vanished
  # Temp cleanup event after text check and before apps_q reads the capture.
  mv -- "$(dirname "$f")" "$TMPDIR/moved" ;;
esac
exit "$rc"
""")
  t=time.monotonic()
  c=subprocess.run(['bash','--norc','--noprofile','-c',gate],cwd=tmp,env=dict(TMPDIR=tmp,PATH=tmp+':/usr/bin:/bin',CASE=k,LANG='C.UTF-8'),capture_output=True,timeout=45)
  x=[int(i) for i in (p/'sampled').read_text().splitlines()] if (p/'sampled').exists() else []
  out[k]=dict(rc=c.returncode,combined_samples=len(x),real_5s=k in ('limit','stale','last'),interval_s=[round((b-a)/1e9,3) for a,b in zip(x,x[1:])],elapsed_s=round(time.monotonic()-t,3),restricted_recorded='제한 갈래 ✓' in c.stdout.decode(),shell_warn=bool(c.stderr),missing_after_validation=(p/'vanished').exists(),empty_claim='계산 프로세스 0 개' in c.stdout.decode(),cat_read_error=b'No such file or directory' in c.stderr)
print(json.dumps(out,indent=2))
