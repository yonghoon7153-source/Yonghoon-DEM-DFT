"""GQ to GR. Run the original shell via the repository's simulated home on Linux.
Only the fixture portion of --selftest is extracted. The runner and gate are not changed.
The temporary driver's --calc lj --device cpu substitution is mandatory."""
from pathlib import Path
import sys,os,tempfile,subprocess,hashlib,re,json
p=Path(sys.argv[1]).resolve()/'tools/wad/run_gb_theta_uma_kgy.sh'
s=p.read_text()
assert hashlib.sha256(s.encode()).hexdigest().startswith("8790600ff0314d6d")
shell='\n'.join(s.splitlines()[:675])+'\n'
shell=re.sub('^SELF=.*$','SELF="$1"',shell,flags=re.M)
shell+=r'''
  printf '%s\n' "$RESTRICTED_MSG" > "$M/apps_restricted"
  printf '18\n18\n18\n18\n18\n18\n' > "$M/util"
  id=20261216_000077; r=$H/work/runs/gbthv1_$id
  [ -x "$H/apps/miniforge3/envs/uma/bin/python" ] && grep -q -- '--calc lj --device cpu' "$H/apps/miniforge3/envs/uma/bin/python" || exit 64
  echo "$2" > "$M/scenario"
  mv "$T/bin/nvidia-smi" "$T/bin/nvidia-mock"
  cat > "$T/bin/nvidia-smi" <<'EOF'
#!/bin/bash
m=$TMPDIR/mock
case "$1" in
 --query-compute-apps=*)
   if [ "$(cat "$m/acount" 2>/dev/null)" = 1 ] && [ ! -e "$m/was_busy" ]; then
     case "$(cat "$m/scenario")" in
       busy_last|drop_a|read_error) echo '233, 2500' | tee "$m/was_busy";exit 0;;
       nul_last|tr_error) printf 'Process-level GPU information is restr\0icted.\n';touch "$m/was_busy";exit 1;;
     esac
   fi;;
esac
exec "$TMPDIR/bin/nvidia-mock" "$@"
EOF
  cat > "$T/bin/od" <<'EOF'
#!/bin/bash
f=$(readlink /proc/self/fd/0)
case "$f" in
 "$TMPDIR"/gbthv1smi.*/a)
   if [ -f "$TMPDIR/mock/drop_a" ] && grep -q '^233, 2500' "$f"; then
     # Simulate capture directory removal immediately after the fd is opened.
     mv "$(dirname "$f")" "$TMPDIR/disappeared" || exit 1
   fi
   if [ -f "$TMPDIR/mock/read_error" ] && grep -q '^233, 2500' "$f"; then exit 1;fi
   if [ -f "$TMPDIR/mock/tr_error" ] && [ -e "$TMPDIR/mock/was_busy" ];then /usr/bin/od "$@"; exit 1;fi
   if [ -f "$TMPDIR/mock/run_a_error" ] && grep -q -- '--device cuda' "$TMPDIR/mock/drv_args" 2>/dev/null;then /usr/bin/od "$@";exit 1;fi;;
 "$TMPDIR"/gbthv1smi.*/m)
   if [ -f "$TMPDIR/mock/drop_samp" ]; then mv "$(dirname "$f")" "$TMPDIR/disappeared" || exit 1;fi;;
esac
exec /usr/bin/od "$@"
EOF
  chmod +x "$T/bin/od" "$T/bin/nvidia-smi"
  case "$2" in
    mktemp_check|mktemp_run) printf '#!/bin/bash\nexit 9\n' > "$T/bin/mktemp"; chmod +x "$T/bin/mktemp";;
    drop_a|drop_samp|tr_error|read_error|run_a_error) touch "$M/$2";;
    run_app_nul) printf 'PID, 15\00030\n' > "$M/run_apps_raw";;
    run_u_nul) printf '0, 2\0001\n' > "$M/run_util_raw";;
    run_m_nul) printf '0, 5\000500\n' > "$M/run_mem_raw";;
    run_app_junk) printf 'PID, [N/A]\n' > "$M/run_apps_raw";;

    checklast) echo '8001, 18' > "$M/sraw_3";;
    first) echo '8001, 18' > "$M/sraw_2";;
    last) echo '16000, 18' > "$M/sraw_6";;
    seq_failure) printf '#!/bin/bash\nexit 1\n' > "$T/bin/seq"; chmod +x "$T/bin/seq";;
    transit) echo 1 > "$M/apps_restricted_after";;
    samp_fail) touch "$M/run_util_fail";;
    broken_sleep) printf '#!/bin/bash\nexit 1\n' > "$T/bin/sleep"; chmod +x "$T/bin/sleep";;
    util_nul) printf '8000,2\0001\n' > "$M/sraw_6";;
  esac
  if [ "$2" != broken_sleep ];then
    printf '#!/bin/bash\nif [ "$1" = 5 ];then exit 0;fi\nexec /bin/sleep "$@"\n' > "$T/bin/sleep"; chmod +x "$T/bin/sleep"
  fi
  if [ "$2" = checklast ] || [ "$2" = mktemp_check ];then sx env TMPDIR="$T" bash "$RN" --check
  else sx env TMPDIR="$T" bash "$RN" --run "$id" "$PCX";fi
  echo runner_rc="$rc"
  echo explicit_busy="$(test -s "$M/was_busy" && echo 1 || echo 0)"
  echo busy_capture_vanished="$(test -f "$T/disappeared/a" && echo 1 || echo 0)"
  echo apps_claimed_empty="$(grep -c '계산 프로세스 0 개' "$r/gates.txt" 2>/dev/null)"
  echo app_rows="$(grep -c . "$r/gpu_ours.csv" 2>/dev/null)"
  echo app_invalid_rows="$(grep -Fc '[N/A]' "$r/gpu_ours.csv" 2>/dev/null)"
  echo card_rows="$(grep -c . "$r/gpumem.csv" 2>/dev/null)"
  echo read_error_reported="$(grep -c '못 읽' "$r/gates.txt" 2>/dev/null)"
  echo lock_left="$(test -d "$r/.run.lock" && echo 1 || echo 0)"
  echo done_ok="$(grep -c '^RC=0 ' "$r/done.txt" 2>/dev/null)"
  echo tmp_left="$(find "$T" -type d -name 'gbthv1smi.*' | wc -l)"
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
 for case in ('checklast','first','last','seq_failure','transit','samp_fail','broken_sleep','util_nul','mktemp_check','mktemp_run','busy_last','drop_a','read_error','nul_last','tr_error','drop_samp','run_app_nul','run_m_nul','run_u_nul','run_app_junk','run_a_error'):
  a=subprocess.run(['bash',str(x),str(p),case],text=True,capture_output=True,timeout=150,env={**os.environ,'HOME':td,'CUDA_VISIBLE_DEVICES':'','HF_HUB_OFFLINE':'1','TMPDIR':td})
  if a.returncode:raise AssertionError((case,a.returncode,a.stderr[-150:]))
  r={k:int(v) if v.isdigit() else 0 for k,v in re.findall(r'^([a-z_]+)=(\d*)$',a.stdout,re.M)}
  assert r.get('actual_runner_sha_ok') and 'runner_rc' in r and 'driver_invoked' in r
  r['real_5s']=False
  out[case]=r
  print(case, r["runner_rc"],r["driver_invoked"],file=sys.stderr,flush=True)
print(json.dumps(out,indent=2))
