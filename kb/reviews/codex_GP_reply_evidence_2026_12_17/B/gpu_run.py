"""GN to GP. Run the original shell via the repository's simulated home on Linux.
Only the fixture portion of --selftest is extracted. The runner and gate are not changed.
The temporary driver's --calc lj --device cpu substitution is mandatory."""
from pathlib import Path
import sys,os,tempfile,subprocess,hashlib,re,json
p=Path(sys.argv[1]).resolve()/'tools/wad/run_gb_theta_uma_kgy.sh'
s=p.read_text()
assert hashlib.sha256(s.encode()).hexdigest().startswith("2075a071cfeb4535")
shell='\n'.join(s.splitlines()[:589])+'\n'
shell=re.sub('^SELF=.*$','SELF="$1"',shell,flags=re.M)
shell+=r'''
  printf '%s\n' "$RESTRICTED_MSG" > "$M/apps_restricted"
  printf '18\n18\n18\n18\n18\n18\n' > "$M/util"
  id=20261216_000077; r=$H/work/runs/gbthv1_$id
  [ -x "$H/apps/miniforge3/envs/uma/bin/python" ] && grep -q -- '--calc lj --device cpu' "$H/apps/miniforge3/envs/uma/bin/python" || exit 64
  case "$2" in
    checklast) echo '8001, 18' > "$M/sraw_3";;
    first) echo '8001, 18' > "$M/sraw_2";;
    last) echo '16000, 18' > "$M/sraw_6";;
    seq_failure) printf '#!/bin/bash\nexit 1\n' > "$T/bin/seq"; chmod +x "$T/bin/seq";;
    transit) echo 1 > "$M/apps_restricted_after";;
    samp_fail) touch "$M/run_util_fail";;
    broken_sleep) printf '#!/bin/bash\nexit 1\n' > "$T/bin/sleep"; chmod +x "$T/bin/sleep";;
    util_nul) printf '8000,2\0001\n' > "$M/sraw_6";;
  esac
  if [ "$2" != last ] && [ "$2" != broken_sleep ];then
    printf '#!/bin/bash\nif [ "$1" = 5 ];then exit 0;fi\nexec /bin/sleep "$@"\n' > "$T/bin/sleep"; chmod +x "$T/bin/sleep"
  fi
  if [ "$2" = checklast ];then sx bash "$RN" --check
  else sx bash "$RN" --run "$id" "$PCX";fi
  echo runner_rc="$rc"
  echo sampled="$(cat "$M/ucount" 2>/dev/null || echo 0)"
  echo ram_checks="$(cat "$M/qcount" 2>/dev/null || echo 0)"
  echo driver_invoked="$(grep -c -- '--device cuda' "$M/drv_args" 2>/dev/null)"
  echo bind_called="$(test -s "$M/bind_calls" && echo 1 || echo 0)"
  echo gpu_rejected="$(cat "$T/out" "$r/gates.txt" 2>/dev/null | grep -c '⛔ .*GPU\|⛔ 표본')"
  echo gate_restricted="$(grep -c '제한 갈래 ✓' "$r/gates.txt" 2>/dev/null)"
  echo node_last_restricted="$(grep -c '^GPU 제한 갈래 (드라이버 직전)' "$r/node.txt" 2>/dev/null)"
  echo chain_restricted="$(grep -c 'GPU 제한 갈래' "$r/chain.log" 2>/dev/null)"
  echo fail_log_lines="$(grep -c 'GPU 표본 실패' "$r/chain.log" 2>/dev/null)"
  echo usage_lines="$(grep -c . "$r/gpu_util.csv" 2>/dev/null)"
  echo actual_runner_sha_ok="$(cmp -s "$SELF" "$RN" && echo 1 || echo 0)"
}
selftest "$@"
'''
out={}
with tempfile.TemporaryDirectory() as td:
 x=Path(td)/'fixture.sh';x.write_text(shell)
 for case in ('checklast','first','last','seq_failure','transit','samp_fail','broken_sleep','util_nul'):
  a=subprocess.run(['bash',str(x),str(p),case],text=True,capture_output=True,timeout=150,env={**os.environ,'HOME':td,'CUDA_VISIBLE_DEVICES':'','HF_HUB_OFFLINE':'1','TMPDIR':td})
  if a.returncode:raise AssertionError((case,a.returncode,a.stderr[-150:]))
  r={k:int(v) if v.isdigit() else 0 for k,v in re.findall(r'^([a-z_]+)=(\d*)$',a.stdout,re.M)}
  assert r.get('actual_runner_sha_ok') and 'runner_rc' in r and 'driver_invoked' in r
  r['real_5s']=(case=='last')
  out[case]=r
print(json.dumps(out,indent=2))
