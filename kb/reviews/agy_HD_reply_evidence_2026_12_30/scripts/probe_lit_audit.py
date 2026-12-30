#!/usr/bin/env python3
"""probe_lit_audit.py — Extract and audit EVERY literature citation across all Zn preregs, estimand, step4 reading, amendments, and plan doc against litdb/papers/*.md."""
import glob, json, os, re

REPO = os.environ.get("REPO_ROOT", ".")
BASE = os.environ.get("BASE_DIR", "")
LITDB = os.environ.get("LIT_ROOT", os.path.join(REPO, "litdb/papers"))

JSON_FILES = [
    f"{REPO}/db/properties/zn_binder_cluster_estimand_2026_12_23.json",
    f"{REPO}/db/properties/zn_step3a_exchange_prereg_2026_12_28.json",
    f"{REPO}/db/properties/zn_step3b_binder_order_prereg_2026_12_28.json",
    f"{REPO}/db/properties/zn_step4_desolvation_prereg_2026_12_28.json",
    f"{REPO}/db/properties/zn_step5_esp_prereg_2026_12_28.json",
    f"{REPO}/db/properties/zn_step6_iodine_prereg_2026_12_28.json",
    f"{REPO}/db/properties/zn_step4_reading_2026_12_30.json",
    f"{BASE}/zn_amendments.json" if BASE and os.path.exists(f"{BASE}/zn_amendments.json") else f"{REPO}/db/governance/decisions.json",
]
MD_FILES = [
    f"{REPO}/kb/projects/zn_step2_plan_and_cost_2026_12_24.md",
]

lit_files = {os.path.basename(p)[:-3]: open(p, encoding="utf-8").read().splitlines() for p in sorted(glob.glob(f"{LITDB}/*.md"))}
print(f"Loaded {len(lit_files)} litdb notes.")

# 1. Collect all structured '근거_논문' entries & inline '인용' checks
slug_pat = re.compile(r"\b([a-z]+[0-9]{4}_[a-z0-9_]+)\b")
short_pat = re.compile(r"\b([a-z]+[0-9]{4})\b")

all_slugs_used = {}
inline_quotes = []
table_claims = []

for jf in JSON_FILES:
    name = os.path.basename(jf)
    raw = open(jf, encoding="utf-8").read()
    for m in slug_pat.findall(raw):
        all_slugs_used.setdefault(m, set()).add(name)
    d = json.loads(raw)
    if isinstance(d, dict) and "근거_논문" in d:
        gn = d["근거_논문"]
        for row in gn.get("표", []):
            table_claims.append((name, row.get("고른_것"), row.get("논문", []), row.get("문헌", ""), row.get("판정", ""), row.get("인용", [])))
            for q in row.get("인용", []):
                inline_quotes.append((name, row.get("고른_것"), q.get("slug"), q.get("줄"), q.get("글")))
        if "어긋나는_논문" in gn:
            table_claims.append((name, "어긋나는_논문", slug_pat.findall(gn["어긋나는_논문"]), gn["어긋나는_논문"], "어긋남", []))
    # Also check 11_문헌_값의_출처 in estimand
    if isinstance(d, dict) and "11_문헌_값의_출처 (소환값 · 우리 값과 섞지 않는다)" in d:
        for k, v in d["11_문헌_값의_출처 (소환값 · 우리 값과 섞지 않는다)"].items():
            table_claims.append((name, f"11_출처:{k}", slug_pat.findall(v), v, "출처", []))

for mf in MD_FILES:
    name = os.path.basename(mf)
    raw = open(mf, encoding="utf-8").read()
    for m in slug_pat.findall(raw):
        all_slugs_used.setdefault(m, set()).add(name)
    shorts = sorted(set(short_pat.findall(raw)))
    print(f"MD {name}: full slugs={sorted(set(slug_pat.findall(raw)))}, short author+yr={shorts}")

print("\n=== SLUG COVERAGE ===")
in_litdb = set(lit_files)
used_slugs = set(all_slugs_used)
print("Cited in docs & present in litdb:", len(used_slugs & in_litdb))
print("Cited in docs & MISSING from litdb:", sorted(used_slugs - in_litdb))
print("In litdb & NOT cited in the 9 target docs:", sorted(in_litdb - used_slugs))

print(f"\n=== EXACT LINE-NUMBER QUOTE AUDIT ({len(inline_quotes)} quoted snippets) ===")
exact_ok = near_ok = mismatch = 0
for fname, topic, slug, lineno, text in inline_quotes:
    if slug not in lit_files:
        print(f"  [MISSING_SLUG] {fname} | {topic} | {slug}:{lineno} | {text!r}")
        mismatch += 1
        continue
    lines = lit_files[slug]
    idx = (lineno - 1) if isinstance(lineno, int) else -1
    if 0 <= idx < len(lines) and text in lines[idx]:
        exact_ok += 1
    else:
        # search nearby or anywhere in file
        hits = [i + 1 for i, l in enumerate(lines) if text in l]
        actual = lines[idx] if 0 <= idx < len(lines) else "<OUT OF RANGE>"
        if hits:
            near_ok += 1
            print(f"  [LINE_DRIFT] {fname} | {topic} | {slug}:cited={lineno} actual={hits}")
            print(f"      quoted : {text!r}")
            print(f"      at {lineno}: {actual!r}")
        else:
            mismatch += 1
            print(f"  [TEXT_MISMATCH] {fname} | {topic} | {slug}:{lineno}")
            print(f"      quoted : {text!r}")
            print(f"      at {lineno}: {actual!r}")
print(f"Quote audit totals: exact_ok={exact_ok}, line_drift={near_ok}, text_mismatch={mismatch}")

print(f"\n=== ALL {len(table_claims)} TABLE CLAIMS ===")
for fname, topic, slugs, claim, verdict, quotes in table_claims:
    print(f"- [{fname}] ({verdict}) {topic} | slugs={slugs}")
    print(f"    {claim}")
