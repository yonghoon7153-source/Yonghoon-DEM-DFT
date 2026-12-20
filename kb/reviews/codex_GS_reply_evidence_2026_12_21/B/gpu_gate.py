"""GS. Restriction probe with a local nvidia-smi fixture. No real device or driver invocation."""
import sys,os,time,hashlib,tempfile,subprocess,json
from pathlib import Path
rn=(Path(sys.argv[1])/'tools/wad/run_gb_theta_uma_kgy.sh').read_text()
assert hashlib.sha256(rn.encode()).hexdigest().startswith('e26c1da775374e9c')
get=lambda a,b: rn[rn.index(a):rn.index(b,rn.index(a))]
gate='set -u\nSMI_D=""\n'+'\n'.join(l for l in rn.splitlines() if l.startswith(('GPU_TOTAL_MAX=','SMI_T=','UTIL_MAX=','RESTRICTED_MSG=','say() {')))+'\n'+get('trim_sp() {','home_ok() {')+get('gpu_ok() {','bind_ok() {')+'\ngpu_ok\n'
note=get('  gpu_note() {','  gpu_node_last() {')
assert 'UTIL_MAX=100; UTIL_N=3; UTIL_EVERY=5' in gate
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
      max:*) echo '8000, 100';; too_high:2) echo '8000, 101';; min:*) echo '0, 0';;
      observed:1) echo '4152, 62';; observed:2) echo '4152, 65';; observed:3) echo '4152, 57';;
      overlong:2) echo '8000, 0000100';; plus:2) echo '8000, +61';; fraction:2) echo '8000, 61.0';;
      max_zeros:2) echo '008000, 000100';; over_zeros:2) echo '008000, 000101';;
      empty:2) echo '8000,';; max_overmem:2) echo '8001, 100';;
      max_over_first:1) echo '8000, 101';; max_over_last:3) echo '8000, 101';;
      cr:2) printf '8000, 100\r\n';; newline:2) printf '8000, 10\n0\n';;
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
for k in 'limit stale last mem_high mem_overflow mem_split rc2 rc0 extra no_nl extended blank_line stderr noproc procbusy high bad failed overflow split missing_seq short_seq broken_sleep under blank_util tab two comma zeropad app_nul util_nul mem_nul app_pid_nul mktemp_failed tr_fail busy btn bth io_fail drop_after_one max too_high min observed overlong plus fraction max_zeros over_zeros empty max_overmem max_over_first max_over_last cr newline'.split():
 with tempfile.TemporaryDirectory() as tmp:
  p=Path(tmp)
  def exe(n,content):
   f=p/n;f.write_text(content);f.chmod(0o755)
  exe('nvidia-smi',smi)
  if k in ('missing_seq','short_seq'):exe('seq','#!/bin/bash\n'+('echo 1\n' if k=='short_seq' else '')+'exit 1\n')
  real_time=k=='observed'
  if not real_time:exe('sleep','#!/bin/bash\nexit '+('1' if k=='broken_sleep' else '0')+'\n')
  if k=='mktemp_failed':exe('mktemp','#!/bin/bash\nexit 9\n')
  if k in ('tr_fail','io_fail','drop_after_one'):
   exe('od','''#!/bin/bash
f=$(readlink /proc/self/fd/0)
case "$f" in "$TMPDIR"/gbthv1smi.*/a)
  case "$CASE" in
   io_fail) exit 1;;
   tr_fail) /usr/bin/od "$@";exit 1;;
   drop_after_one) echo yes > vanished;mv -- "$(dirname "$f")" "$TMPDIR/moved";;
  esac;; esac
exec /usr/bin/od "$@"
''')
  t=time.monotonic()
  def probe(g):
   return subprocess.run(['bash','--norc','--noprofile','-c',g+'status=$?\n'+note+'\nif [ "$status" = 0 ]; then gpu_note; fi\nexit "$status"'],cwd=tmp,env=dict(TMPDIR=tmp,PATH=tmp+':/usr/bin:/bin',CASE=k,LANG='C.UTF-8'),capture_output=True,timeout=45)
  c=probe(gate)
  x=[int(i) for i in (p/'sampled').read_text().splitlines()] if (p/'sampled').exists() else []
  out[k]=dict(rc=c.returncode,combined_samples=len(x),real_5s=real_time,interval_s=[round((b-a)/1e9,3) for a,b in zip(x,x[1:])],restricted_recorded='제한 갈래 ✓' in c.stdout.decode(),shell_warn=bool(c.stderr),empty_claim='계산 프로세스 0 개' in c.stdout.decode(),read_error="못 읽" in c.stdout.decode())
  if k=='observed':
   out[k]['chain_log_without_timestamp']=(p/'chain.log').read_text().split('] ',1)[1].strip()
   assert len(x)==3 and min(out[k]['interval_s'])>=5
  if x:
   (p/'sampled').unlink()
   exe('sleep','#!/bin/bash\nexit '+('1' if k=='broken_sleep' else '0')+'\n')
   out[k]['rc_if_util_max_30']=probe(gate.replace('UTIL_MAX=100;', 'UTIL_MAX=30;')).returncode
passes={k for k,v in out.items() if v['rc']==0}
changed={k for k,v in out.items() if v.get('rc_if_util_max_30',v['rc'])!=v['rc']}
assert changed=={'high','zeropad','max','max_zeros','observed'},changed
assert passes==changed|{'limit','no_nl','stderr','noproc','missing_seq','short_seq','btn','min'},passes
print(json.dumps(out,indent=2,ensure_ascii=False))
