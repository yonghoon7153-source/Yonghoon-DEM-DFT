"""Run from the root of the isolated review tree or its copy. No scientific execution."""
import hashlib,json,subprocess,sys
from pathlib import Path
before="e7bb3b954f528ea719bbe63b81ae414effb390a9"
after="bdbf960cf2de24b53ce2175df227869b963f1ec0"
def git(*args):
    return subprocess.check_output(["git","-c","safe.directory="+Path.cwd().as_posix(),*args])
def oid(ref,key):
    return git("rev-parse",ref+":"+key).decode().strip()
def sha(b):
    return hashlib.sha256(b).hexdigest()
def blob(key):
    return git("show",after+":"+key)
base="docs/data/coating_stage3a1_supp_20261210/"
doc="docs/reviews/coating_stage3b_and_3a2_prereg_draft_20261210.md"
files=git("ls-tree","-r","--name-only",after,"--",base).decode().splitlines()
protected=["scripts","CLAUDE.md","docs/reviews/findings.json","docs/session_20260923_progress.md"]
assert all(oid(before,k)==oid(after,k) for k in protected)
raw=sorted(k for k in files if k.endswith(".json"))
rawlist=next(k for k in files if k.endswith("_raw.txt"))
assert len(raw)==6 and all(oid(before,k)==oid(after,k) for k in raw+[rawlist])
changes=git("diff","--name-only",before,after,"--",base).decode().splitlines()
assert changes==[base+"README.md",base+"SHA256SUMS.txt"]
checks=[line.split(None,1) for line in blob(base+"SHA256SUMS.txt").decode().splitlines()]
assert len(checks)==8 and sorted(base+k for h,k in checks)==sorted(k for k in files if k!=base+"SHA256SUMS.txt")
assert all(sha(blob(base+k))==h for h,k in checks)
alias=json.loads(blob(next(k for k in raw if "/env_" in k)))["machine"]
text=blob(doc).decode()
assert alias.lower() not in text.lower()
assert "3B0_PASS ⇔ G3B0-L ∧ G3B0-NEG ∧ G3B0-C" in text
assert "3B0_HOLD" in text.splitlines()[173]
assert "G3B0-FAIL = L ∧ NEG ∧ C" in text.splitlines()[3]
recs={"prior":before,"source":after,"tree":git("rev-parse",after+"^{tree}").decode().strip(),
    "unchanged_objects":{k:oid(after,k) for k in protected},
    "unchanged_original_json_sha256":sorted(sha(blob(k)) for k in raw),
    "unchanged_raw_list_sha256":sha(blob(rawlist)),"sealed_list_checks":len(checks),
    "supplement_changes":changes,"draft_sha256":sha(blob(doc)),"source_machine_alias_in_draft":False,
    "draft_lines":{"C1":[23,26,35,165,166,167,168,169,170,171,172],"C2":[54,67,77,78,152,185,186,187,189],"C3":[82,86,90,91,92,93,110,135,136,173,174,176,202],"C4":[45,175],"summary_typo":[4]},
    "README_lines":[14,17,18,24,51,52],"tests_rerun":0,"production_runs":0}
sys.stdout.buffer.write((json.dumps(recs,sort_keys=True,indent=2)+"\n").encode("ascii"))
