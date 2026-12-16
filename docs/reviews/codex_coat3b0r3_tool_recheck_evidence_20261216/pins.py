"""Compare only the reviewed pins and paths. No network or checkout."""
from pathlib import Path
import hashlib, json, os, subprocess, sys
sys.stdout.reconfigure(newline=chr(10))
pin="ce67ef778cf8bb62aaa5182b05c06c1e5309f308"
red="7f5d20522"
green="ce10d3286"
base="471b20c22"
run="docs/reviews/coating_stage3b0_r3_run_20261216"
reg="docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md"
d="scripts/coating_mpm_stage3b0_r3.py"
test="scripts/test_coating_mpm_stage3b0_r3.py"
maker="scripts/make_coating_stage3b0_r3_block.py"
req="docs/reviews/rebuttal_coat3b0r3_tool_recheck_request_20261216.md"
def g(*args):
    return subprocess.check_output(['git','-c','safe.directory='+Path.cwd().as_posix(),*args],
                                   env=dict(os.environ,GIT_NO_LAZY_FETCH='1'))
for a,b in [(base,red),(red,green),(green,pin)]:
    print(a,b)
    assert g('merge-base',a,b)==g('rev-parse',a)
    print(g("diff","--no-renames","--name-status",a,b,"--",d,test,maker,run,req).decode().strip())
    print(g("diff","--numstat",a,b,"--",test).decode().strip())
for f in ["scripts/"+x+".py" for x in ["coating_mpm_stage3a","coating_mpm_stage3b","coating_mpm_impact_pilot",
          "coating_mpm_stage3b_r2","coating_mpm_stage3b0_c0_diag"]]+[d,reg,test,run+"/r3_run.sh",run+"/r3_block.txt"]:
    b=g("show",pin+":"+f)
    assert Path(f).read_bytes()==b
    print("SHA256",hashlib.sha256(b).hexdigest(),f)
for f in ["docs/data",reg,"docs/reviews/coating_stage3b0_c0_diag_20261215",
          "docs/reviews/coating_stage3b0_r2_run_20261213"]+["scripts/"+x+".py" for x in [
          "coating_mpm_stage3a","coating_mpm_stage3b","coating_mpm_impact_pilot","coating_mpm_stage3b_r2",
          "coating_mpm_stage3b0_c0_diag"]]:
    assert g("rev-parse",base+":"+f)==g("rev-parse",pin+":"+f)
    print("same object", f)
print("old test blob",hashlib.sha256(g("show",red+":"+test)).hexdigest())
assert g("rev-parse",green+":"+d)==g("rev-parse",pin+":"+d)
for n in (1,2,3):
    j=[json.loads(x) for x in g("show",pin+":"+run+"/mutation/mutation_results_round%d_20261216.jsonl"%n).splitlines()]
    print("stored round",n,j[-1])
