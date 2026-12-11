"""Compare v2.1 with v2.2 using only the named document, asset digests and Git metadata."""
import codecs
import difflib
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

repo = Path(sys.argv[1]).resolve()
previous = "c212b192a4b84bedc91e0c771b91759911e437fb"
fix = "09fc01225ba840c746e610309c679b206d8dbd96"
tip = "b206032fee3116869d65db2cb13e7baf65f3a449"
reviews = "docs/reviews/"
target = reviews + "suyoung_3d_wave1g_10c12c_conv_20261211/preregistration_draft.md"

def git(*args):
    return subprocess.check_output(["git", "-c", "safe.directory="+repo.as_posix(), "-C", str(repo), *args])

def changes(a, b):
    return [line.split("\t",1) for line in git("diff","--name-status",a,b).decode().splitlines()]

old = git("show",previous+":"+target).splitlines(keepends=True)
raw = git("show",tip+":"+target)
new = raw.splitlines(keepends=True)
assert raw == (repo/target).read_bytes()
hunks = [(a+1,b,c+1,d) for op,a,b,c,d in difflib.SequenceMatcher(None,old,new,autojunk=False).get_opcodes() if op!="equal"]
old_touched = sorted(i for a,b,c,d in hunks for i in range(a,b+1))
new_touched = sorted(i for a,b,c,d in hunks for i in range(c,d+1))
assert old_touched == [1,3,125,127,220], old_touched
assert new_touched == [1,3,125,*range(127,134),226], new_touched
assert changes(fix+"^",fix) == [["M", target]]
delta = changes(previous,tip)
only_existing_change = [p for act,p in delta if act!="A"]
new_paths = [p for act,p in delta if act=="A"]
assert only_existing_change == [target]
assert all(p.startswith((reviews+"codex_w1g_prereg2_evidence_20261211/",
            reviews+"codex_review_w1g_prereg2_20261211.md",reviews+"codex_w1g_prereg3_closure_request_20261211.md",
            "docs/collab/agy_to_claude/")) for p in new_paths)
text = raw.decode("utf8")
sha = lambda b: hashlib.sha256(b).hexdigest()
producers = ["scripts/suyoung_3d_am_benchmark.py","scripts/suyoung_3d_stage4_dev.py",
             "scripts/additives.py","scripts/suyoung_3d_wave1f.py"]
locked = {p:sha((repo/p).read_bytes()) for p in producers}
assert all(h in text for h in locked.values())
shared = ["CLAUDE.md",reviews+"findings.json","docs/session_20260923_progress.md"]
shared_ids = {p:git("rev-parse",tip+":"+p).decode().strip() for p in shared}
for p in shared + producers:
    assert git("rev-parse",previous+":"+p) == git("rev-parse",tip+":"+p)
hygiene_patterns = {
    "home_path":r"(?i)(?:[\\/](?:h"+"ome|us"+"ers|ro"+"ot)[\\/]|~[\\/])",
    "drive_path":r"(?i)\b[a-z]:[\\/]",
    "email":r"[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}",
    "ipv4":r"(?<![\w.])(?:[0-9]{1,3}\.){3}[0-9]{1,3}(?![\w.])",
    "endpoint":r"(?:https?://[^/\s]+:[0-9]{2,5}|[A-Za-z0-9._-]+@[A-Za-z0-9.-]+:)",
    "scope_elevation":r"(?i)(?:physics_result|stage3_go|three_dimensional_go|z_alignment_tested|contact_area_gated)\s*[=:]\s*true"}
alias_fingerprints = {"55c1abb13f20d83dd3599db2c8febd3c3796799e626ea8706b0e87af8a44d59c","c532183478699ec1785050b2835e646c5066c70e92229591119ae7dd42414021","f367c8425a6d61697f0f9ea168c322be9009e80a1c65484da9a7a9c7acc31aa6","f8e0095506b9988416c331f1a44a063089ff5666c860af3ba16b70896b3d1418"}
counts = {k:len(re.findall(v,text)) for k,v in hygiene_patterns.items()}
counts.update(CR=raw.count(b"\r"), BOM=int(raw.startswith(codecs.BOM_UTF8)),
              alias=sum(sha(t.encode()) in alias_fingerprints for t in re.findall(r"[a-z0-9]+",text.lower())))
assert not any(counts.values()),counts
for expected in ("DEVELOPMENT_DATA_ONLY","physics_result: false","stage3_go: false","three_dimensional_go: false","z_alignment_tested: false",'contact_area_role: "diagnostic_only"',"contact_area_gated: false"):
    assert expected in text
assert not (repo/"scripts/suyoung_3d_wave1g.py").exists()
print(json.dumps(dict(document_sha256=sha(raw),v21_changed_lines=old_touched,v22_changed_lines=new_touched,
    only_existing_change=only_existing_change,new_review_and_handoff_paths=len(new_paths),locked_producers_sha256=locked,
    shared_unchanged_blobs=shared_ids,changed_sealed_1e_1f_coating_paths=0,
    unchanged_previous_items=["W1G-01","W1G-03","W1G-04","W1G-05","W1G-06","W1G-07"],hygiene=counts),indent=2))
