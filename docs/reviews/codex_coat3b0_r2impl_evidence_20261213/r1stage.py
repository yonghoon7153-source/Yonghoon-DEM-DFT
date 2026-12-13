"""Read the two staged commits in an isolated replay clone."""
import json,sys,hashlib,subprocess
from pathlib import Path
root=Path(sys.argv[1]).resolve()
rows=json.loads(Path("intake.json").read_bytes())['stack_to_source_and_patch_id']
def git(*args):
    return subprocess.check_output(['git','-c','safe.directory='+root.as_posix(),'-C',str(root),*args])
def version(i):return rows[i-1][0]
test='scripts/test_coating_mpm_stage3b_r2.py'
impl='scripts/coating_mpm_stage3b_r2.py'
def changes(i):return git('diff','--name-only',version(i-1),version(i)).decode().splitlines()
assert changes(148)==[test] and impl in changes(149) and len(changes(149))==3
assert all(x.endswith('.md') for x in changes(150))
assert not git('ls-tree',version(148),'--',impl)
assert git('show',version(148)+':'+test)==git('show',version(149)+':'+test)==(root/test).read_bytes()
assert rows[147][1]=='bf37bd92fdb70b626f8b9119122aac3557f05589' and rows[148][1]=='677e576916c9fb4fac4f7166f03e71477618dec6'
def write(p,data):
    p.parent.mkdir(exist_ok=True,parents=True)
    p.write_bytes(data)
# Red imports only. Read the locked prerequisites and the test at commit 148.
pins=json.loads((root/'docs/reviews/codex_coat3b0_r2v3_evidence_20261213/u3.json').read_bytes())['verified_sha256']
for n in sorted([*pins,test,'docs/reviews/suyoung_next_registrations_20261125/driver/driver.py']):
    write(Path('red')/n,git('show',version(148)+':'+n))
f=Path('r1stage.json')
write(f,(json.dumps(dict(test_sha256=hashlib.sha256((root/test).read_bytes()).hexdigest(),
    commits=[dict(n=i,source=rows[i-1][1],delta=changes(i)) for i in (148,149,150)]),indent=2)+'\n').encode())
print(f.read_text())
