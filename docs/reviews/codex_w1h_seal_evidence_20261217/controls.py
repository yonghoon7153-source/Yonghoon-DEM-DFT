"""S6. Model only the recorded inventory and marker tests. No shell or scheduler invocation."""
import sys,hashlib,re
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8",newline="\n")
H=Path("docs/data/suyoung_3d_wave1h_12c14c_20261217/return_420783")
c=(H/"w1h_collect_v07.sh").read_text().splitlines()
e=(H/"w1h_eval_v07.sh").read_text().splitlines()
for rows,needles in [(c,["shopt -s nullglob","HYGIENE_CHECK --root","find . -type f","tar czf","echo \"W1H_V07_COLLECT_OK"]),
                     (e,["id = $1","grep -qx \"TASK=$task RC=0 END_UTC=.*\""])]:
    for needle in needles:
        matched=[i for i,x in enumerate(rows,1) if needle in x]
        assert len(matched)==1
        print("collect" if rows is c else "eval",matched[0],needle)
assert not any("--tgz" in line or "eval_w1h.detail.json" in line for line in c)
files={k.removeprefix("./"):v for line in (H/"SHA256SUMS.txt").read_text().splitlines() for v,k in [line.split("  ",1)]}
required=files.keys()
for omitted in (None,"post_v07/eval_w1h.detail.json"):
    copied={k:(H/k).read_bytes() for k in required if k!=omitted}
    manifest={k:hashlib.sha256(v).hexdigest() for k,v in copied.items()}
    assert all(files[k]==h for k,h in manifest.items())
    count=sum(hashlib.sha256(copied[k]).hexdigest()==h for k,h in manifest.items())
    print("inventory model",omitted,"self-checked",count,len(manifest),"required-set equality",set(copied)==required)
    assert (set(copied)==required)==(omitted is None)
# Counterexample for previously documented marker semantics. No actual job manipulation.
logs=(H/"logs/w1h7_r101_418730.out").read_text().splitlines()
for trial in (logs,logs+["TASK=r101 RC=2 END_UTC=2026-12-17T09:18:31Z"]):
    rc0=any(re.fullmatch(r"TASK=r101 RC=0 END_UTC=.*",line) for line in trial)
    terms=[x for x in trial if x.startswith("TASK=r101 RC=")]
    strict=len(terms)==1 and terms[0]==trial[-1] and rc0
    print("marker model",len(terms),"match-any",rc0,"unique terminal success",strict)
    assert rc0 and strict==(trial is logs)
print("OK")
