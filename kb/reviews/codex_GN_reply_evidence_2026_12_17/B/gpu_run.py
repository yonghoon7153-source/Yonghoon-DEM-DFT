"""Exercise actual unmodified runner in repo's own fake HOME. Only the nvidia-smi fixture is varied.
Mock driver uses --calc lj --device cpu as in the provided selftest, never a production job."""
from pathlib import Path
import sys,tempfile,subprocess,json,re,os,hashlib
p=Path(sys.argv[1]).resolve()/'tools/wad/run_gb_theta_uma_kgy.sh'
s=p.read_text()
assert hashlib.sha256(s.encode()).hexdigest().startswith('7a13ec5531b3e68a')
# Keep the original runner being copied, only extend the parent fixture builder.
shell='\n'.join(s.splitlines()[:544])+'\n'
shell=re.sub(r'^SELF=.*$', 'SELF="$1"',shell,flags=re.M)
shell=shell.replace('    sed -n "\\' + chr(36)+'{n}p"',r'''    if [ -e "$M/stale" ] && [ "\$n" = 5 ]; then echo "0, NVIDIA GeForce RTX 3090, 16000, 24576" > "$M/gpu"; fi
    sed -n "\$'''+'''{n}p"''')
shell=shell.replace('*--query-gpu=index,utilization.gpu*) echo','*--query-gpu=index,utilization.gpu*) if [ -e "$M/samp_fail" ]; then echo "query failed" >&2; exit 3; fi; echo')
shell=shell.replace('    if [ -s "$M/apps_restricted" ]; then','    if [ -e "$M/transit" ] && [ "\\$(cat "$M/qcount")" -eq 1 ]; then exit 0; fi\n    if [ -s "$M/apps_restricted" ]; then')
assert '"$M/stale"' in shell and 'samp_fail' in shell and 'transit' in shell
shell+=r'''
  printf '%s\n' "$RESTRICTED_MSG" > "$M/apps_restricted"; printf '18\n18\n18\n18\n18\n18\n' > "$M/util"
  touch "$M/$2"
  id=20261216_000077; r=$H/work/runs/gbthv1_$id
  [ -x "$H/apps/miniforge3/envs/uma/bin/python" ] && grep -q -- '--calc lj --device cpu' "$H/apps/miniforge3/envs/uma/bin/python" || exit 64
  if [ "$2" = "seq_failure" ];then printf '#!/bin/bash\nexit 1\n' > "$T/bin/seq";chmod +x "$T/bin/seq";fi
  sx bash "$RN" --run "$id" "$PCX"
  echo runner_rc="$rc"
  echo sampled="$(cat "$M/ucount" 2>/dev/null || echo 0)"
  echo ram_checks="$(cat "$M/qcount" 2>/dev/null || echo 0)"
  echo gate_restricted="$(grep -c '제한 갈래 ✓' "$r/gates.txt")"
  echo node_restricted="$(grep -c '^GPU 제한 갈래' "$r/node.txt")"
  echo chain_restricted="$(grep -c 'GPU 제한 갈래' "$r/chain.log")"
  echo driver_invoked="$(grep -c -- '--device cuda' "$M/drv_args")"
  echo usage_lines="$(grep -c . "$r/gpu_util.csv" 2>/dev/null || true)"
  echo sampled_memory="$(awk -F', ' 'NR==1 {print $2}' "$r/gpumem.csv" 2>/dev/null)"
  echo final_fixture_memory="$(awk -F', ' '{print $3}' "$M/gpu")"
  echo actual_runner_sha_ok="$(cmp -s "$SELF" "$RN" && echo 1 || echo 0)"
}
selftest "$@"
'''
out={}
with tempfile.TemporaryDirectory() as td:
 x=Path(td)/'fixture.sh';x.write_text(shell)
 for case in ('stale','transit','samp_fail','seq_failure'):
  a=subprocess.run(['bash',str(x),str(p),case],text=True,capture_output=True,timeout=95,env={**os.environ,'HOME':td,'CUDA_VISIBLE_DEVICES':'','HF_HUB_OFFLINE':'1','TMPDIR':td})
  if a.returncode:raise AssertionError((case,a.returncode,a.stderr[-150:]))
  out[case]={k:int(v) if v.isdigit() else None for k,v in re.findall(r'^([a-z_]+)=(\d*)$',a.stdout,re.M)}
print(json.dumps(out,indent=2))
