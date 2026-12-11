"""Review the change surface, fixed scope labels and document hygiene in an isolated tree."""
import codecs
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

repo = Path(sys.argv[1]).resolve()
base = "6c6c31245f3b8418aa6e5e4d5b4e321a74c7c9df"
fix = "e71096ef3020f76d2f882a8a7519c558df86b266"
tip = "c212b192a4b84bedc91e0c771b91759911e437fb"
prefix = "docs/reviews/"
target = prefix + "suyoung_3d_wave1g_10c12c_conv_20261211/preregistration_draft.md"
def git(*args):
    return subprocess.check_output(["git","-c","safe.directory="+repo.as_posix(),"-C",str(repo),*args]).decode().strip()
def changes(old, new):
    return [r.split("\t", 1) for r in git("diff","--name-status",old,new).splitlines()]
assert changes(fix+"^",fix) == [["M", target]]
delta = changes(base,tip)
assert [p for op,p in delta if op=="M"] == [target]
added = [p for op,p in delta if op=="A"]
assert len(added)==len(delta)-1 and all(p.startswith((
    prefix+"codex_w1g_prereg_evidence_20261211/",prefix+"codex_review_w1g_prereg_20261211.md",
    prefix+"codex_w1g_prereg2_closure_request_20261211.md","docs/collab/agy_to_claude/")) for p in added)
raw=(repo/target).read_bytes()
text=raw.decode("utf8")
locks={}
paths=["scripts/suyoung_3d_am_benchmark.py","scripts/suyoung_3d_stage4_dev.py","scripts/additives.py","scripts/suyoung_3d_wave1f.py"]
for path in paths:
    digest=hashlib.sha256((repo/path).read_bytes()).hexdigest()
    assert digest in text
    locks[path]=digest
shared=["CLAUDE.md",prefix+"findings.json","docs/session_20260923_progress.md"]
for p in paths+shared:
    assert git("rev-parse",base+":"+p)==git("rev-parse",tip+":"+p)
patterns={
    "home_path":r"(?i)(?:[\\/](?:h"+"ome|us"+"ers|ro"+"ot)[\\/]|~[\\/])",
    "drive_path":r"(?i)\b[a-z]:[\\/]",
    "email":r"[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}",
    "ipv4":r"(?<![\w.])(?:[0-9]{1,3}\.){3}[0-9]{1,3}(?![\w.])",
    "endpoint":r"(?:https?://[^/\s]+:[0-9]{2,5}|[A-Za-z0-9._-]+@[A-Za-z0-9.-]+:)",
    "false_scope_promoted":r"(?i)(?:physics_result|stage3_go|three_dimensional_go|z_alignment_tested|contact_area_gated)\s*[=:]\s*true"}
fingerprints={"55c1abb13f20d83dd3599db2c8febd3c3796799e626ea8706b0e87af8a44d59c","c532183478699ec1785050b2835e646c5066c70e92229591119ae7dd42414021","f367c8425a6d61697f0f9ea168c322be9009e80a1c65484da9a7a9c7acc31aa6","f8e0095506b9988416c331f1a44a063089ff5666c860af3ba16b70896b3d1418"}
counts={k:len(re.findall(p,text)) for k,p in patterns.items()}
counts.update(CR=raw.count(b"\r"),BOM=int(raw.startswith(codecs.BOM_UTF8)),alias=sum(hashlib.sha256(t.encode()).hexdigest() in fingerprints for t in re.findall(r"[a-z0-9]+",text.lower())))
assert not any(counts.values()),counts
for label in ["DEVELOPMENT_DATA_ONLY","physics_result: false","stage3_go: false","three_dimensional_go: false","z_alignment_tested: false",'contact_area_role: "diagnostic_only"',"contact_area_gated: false"]:
    assert label in text
assert not (repo/"scripts/suyoung_3d_wave1g.py").exists()
print(json.dumps(dict(prereg_sha256=hashlib.sha256(raw).hexdigest(),fix_modified_paths=[target],only_modified_path_since_previous=target,additional_handoff_and_review_files=len(added),locked_source_sha256=locks,shared_blobs_unchanged=shared,sealed_1e_1f_and_coating_diff_paths=0,hygiene=counts),indent=2))
