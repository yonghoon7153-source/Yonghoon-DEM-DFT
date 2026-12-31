#!/usr/bin/env python3
"""Scan litdb/papers and verify every citation in estimand and result JSONs."""
import os as _os
_REPO_ROOT = _os.environ.get("REPO_ROOT", ".")
_BASE_DIR = _os.environ.get("BASE_DIR", _REPO_ROOT)
_OUT_DIR = _os.environ.get("OUT_DIR", ".")
import json
import os
import re

REPO = _REPO_ROOT
LITDIR = f"{REPO}/litdb/papers"

estimand = json.load(open(f"{REPO}/db/properties/cascade_neutral_recalc_estimand_2026_12_28.json"))
result = json.load(open(f"{REPO}/db/properties/cascade_neutral_recalc_result_2026_12_28.json"))

all_md = sorted(f for f in os.listdir(LITDIR) if f.endswith(".md"))
print(f"Total litdb/papers/*.md files: {len(all_md)}")

# 1. Extract all slugs mentioned in estimand and result
slugs = set()
def walk(obj):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in ("slug", "논문") and isinstance(v, str) and "_" in v and " " not in v:
                slugs.add(v)
            elif k == "논문" and isinstance(v, list):
                for x in v:
                    if isinstance(x, str):
                        slugs.add(x)
            else:
                walk(v)
    elif isinstance(obj, list):
        for x in obj:
            walk(x)
    elif isinstance(obj, str):
        for m in re.findall(r"[a-z]+[0-9]{4}_[a-z0-9_]+", obj):
            if f"{m}.md" in all_md:
                slugs.add(m)

walk(estimand)
walk(result)
print(f"\nCited slugs in estimand + result ({len(slugs)}):")
for s in sorted(slugs):
    p = f"{LITDIR}/{s}.md"
    print(f"  {s:75s} exists={os.path.exists(p)}")

# 2. Verify line citations in estimand and result
print("\n=== VERIFYING EXACT LINE CITATIONS ===")
def check_cite(src, slug, line_no, claim):
    p = f"{LITDIR}/{slug}.md"
    if not os.path.exists(p):
        print(f"  [MISSING FILE] {src}: {slug}:{line_no}")
        return
    lines = open(p, encoding="utf-8").read().splitlines()
    idx = line_no - 1
    actual = lines[idx] if 0 <= idx < len(lines) else "<OUT OF RANGE>"
    ctx = lines[max(0, idx-1):min(len(lines), idx+2)]
    print(f"  [{src}] {slug}.md:{line_no}")
    print(f"    claimed: {claim}")
    print(f"    actual L{line_no}: {actual}")

for row in estimand["근거_논문"]["표"]:
    for c in row.get("인용", []):
        check_cite("estimand.표", c["slug"], c["줄"], c["글"])

for row in result["6_문헌과_견줌"]:
    check_cite("result.6_문헌", row["논문"], row["줄"], row["무엇"])

for row in result["8_다음"]["자리의_증거 (서랍에서 찾은 것)"]:
    check_cite("result.8_다음", row["slug"], row["줄"], row["글"])

for row in result["⏩_덧_2026_12_29_산화가_시작되는_전압"]["문헌"]:
    check_cite("result.onset_문헌", row["논문"], row["줄"], row["무엇"])

# 3. Scan ALL litdb/papers/*.md for argyrodite + oxygen / oxide / substitution / interface / ESW papers NOT cited!
print("\n=== OTHER RELEVANT PAPERS IN litdb/papers/ (NOT CITED IN ESTIMAND/RESULT) ===")
kws = ("oxy", "oxide", "argyrodite", "lpscl", "lpsc", "dop", "substit", "interface", "esw", "oxidat", "coating", "sulfur", "sulfide")
for f in all_md:
    slug = f[:-3]
    if slug in slugs:
        continue
    low = slug.lower()
    if any(k in low for k in ("oxy", "argyrodite", "lpscl", "lpsc", "substit", "codop", "dualdop", "interface_stability", "coating_screen", "esw", "oxidat", "selfpassiv")):
        # Read first 15 lines for title/metadata
        lines = open(f"{LITDIR}/{f}", encoding="utf-8").read().splitlines()[:12]
        title = next((l for l in lines if l.startswith("#")), lines[0] if lines else "")
        print(f"  {slug:75s} | {title[:90]}")
