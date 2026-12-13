"""Replay the previous review scripts unchanged. Use POSIX with a mock scheduler only."""
from pathlib import Path
import hashlib,subprocess,sys,json,os
root=Path(sys.argv[1]).resolve()
src=root/'docs/reviews/codex_w1g_tools2_evidence_20261213'
env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1'}
for name in sys.argv[2:]:
    assert name in ['eval_replay','runner_replay','resource_replay','projection_replay','resource_runner']
    script=src/(name+'.py')
    raw=subprocess.check_output([sys.executable,'-B','-X','utf8',str(script),str(root)],env=env)
    assert json.loads(raw)
    Path('prior_'+name+'.json').write_bytes(raw)
    print(name,hashlib.sha256(script.read_bytes()).hexdigest(),hashlib.sha256(raw).hexdigest(),flush=True)
