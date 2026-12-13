"""Replay a descending P_bar_W field change through the prior local mock tar harness."""
from pathlib import Path
import sys,hashlib,json,subprocess
prior=Path(sys.argv[1]).resolve()/'docs/reviews/codex_coat3b0_r2impl3_evidence_20261213/export_check.py'
assert hashlib.sha256(prior.read_bytes()).hexdigest()=='b53794c46969a32d58a554e25bbe535f1c2ee16c7326ef2d8859fa4c70586706'
source=prior.read_text(encoding='utf8')
source=source[:source.index("    a['ledger_summary']['cum_D_coh']=a")] + source[source.index('    pn=r2.build_stage3b_r2_phases(reg[arm_id]'):]
assert 'assert \'mock("sbatch"\'' in source
records=[]
for k in [1,625]:
    code=source.replace('k=int(.45*w/dt)',f'k={k}').replace('J=scale*dt','J=.55*w*scale/k')
    code=code.replace('unit pressure','uniform pressure').replace('+[1.]*k','+[J/dt/scale]*k')
    code=code.replace("    Path('export_check.json').write_text(json.dumps(evidence,indent=2)+'\\n')","    print(json.dumps(evidence))")
    assert "Path('export_check.json')" not in code
    raw=subprocess.check_output([sys.executable,'-B','-c',code,sys.argv[1]])
    records.append(json.loads(raw.splitlines()[-2]))
    print(raw.splitlines()[-1].decode())
assert len(records)==2
Path('bound_export.json').write_bytes((json.dumps(records,indent=2,allow_nan=False)+'\n').encode())
