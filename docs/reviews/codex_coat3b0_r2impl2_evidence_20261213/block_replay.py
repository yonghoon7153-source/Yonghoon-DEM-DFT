"""Use in an empty folder. Only the prior local synthetic mock is invoked."""
from pathlib import Path
import subprocess,sys,hashlib,json
root=Path(sys.argv[1]).resolve()
old=root/'docs/reviews/codex_coat3b0_r2impl_evidence_20261213/r5.py'
run=subprocess.run([sys.executable,'-B',str(old),str(root)],capture_output=True)
if run.returncode: raise RuntimeError(run.stderr.decode()[-750:])
payload=json.loads(run.stdout)
payload['prior_script_sha256']=hashlib.sha256(old.read_bytes()).hexdigest()
Path('block_replay.json').write_text(json.dumps(payload,indent=2,ensure_ascii=False)+'\n')
print(payload['groups'])
