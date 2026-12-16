"""Verify saved evidence against the frozen Git inputs. No tree-wide content search."""
import hashlib
from pathlib import Path
import subprocess

e=Path(__file__).parent
pin="b0cc396bd7c748f9ac20b864c930e886a5fa813c"
prev="7e31387a6182e237e2b3d037970704b3dd774055"
reg="docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md"
req="docs/reviews/rebuttal_coat3b0r3_v04_recheck_request_20261216.md"
ref=Path("docs/reviews/agy_coat3b0r3_v03_recheck_evidence_20261216/verify_coat3b0r3_v03_recheck_output.txt")
def git(*args):
    return subprocess.check_output(["git","-c","safe.directory="+Path.cwd().as_posix(),*args])
def sha(b):
    return hashlib.sha256(b).hexdigest()
parent=git("rev-parse",pin+"^").decode().strip()
first=git("log","-1","--format=%H",pin,"--",req).decode().strip()
print("pin",pin,"last change to request",first)
assert first==parent and git("diff","--name-only",parent,pin,"--",reg,req)==b""
print("parent -> pin, target + request: unchanged")
print(git("diff","--numstat",parent+"^",parent,"--",reg,req).decode(),end="")
before=ref.read_bytes()
assert before==git("show",pin+":"+ref.as_posix())
replay=(e/"replay.txt").read_bytes()
prior=(e/"historical.txt").read_bytes()
assert prior==before
for name,b in [('reference',before),('historical input',prior),('current input',replay)]:
    print(name,len(b),sha(b))
a=prior.splitlines(keepends=True)
b=replay.splitlines(keepends=True)
assert len(a)==len(b)
changed=[i+1 for i,(old,new) in enumerate(zip(a,b)) if old!=new]
print("different lines",changed)
assert changed==[13]
for tag,s in [(prev,a),(pin,b)]:
    size=len(git("show",tag+":"+reg))
    assert s[12].endswith(f"bytes={size}\n".encode())
    print(tag[:9],s[12].decode().rstrip())
assert prior.replace(b"bytes=130409",b"bytes=150178",1)==replay
for label in (b"=== S1_", b"=== S2_"):
    tail=replay[replay.index(label):]
    assert before.endswith(tail)
    print(label.decode(), "through EOF identical", len(tail),sha(tail))
for line in (e/"pins.sha256").read_text().splitlines():
    digest,path=line.split("  ",1)
    assert path.startswith("scripts/coating_mpm_") and ".." not in path
    assert digest==sha(Path(path).read_bytes())==sha(git("show",prev+":"+path))==sha(git("show",pin+":"+path))
print("frozen file pins matched",len((e/"pins.sha256").read_text().splitlines()))
