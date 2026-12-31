import os as _os
_REPO_ROOT = _os.environ.get("REPO_ROOT", ".")
_BASE_DIR = _os.environ.get("BASE_DIR", _REPO_ROOT)
_OUT_DIR = _os.environ.get("OUT_DIR", ".")
_WORK_DIR = _os.environ.get("WORK_DIR", _OUT_DIR)
import json, os, re, glob
from pathlib import Path

BASE = Path(_REPO_ROOT)
EST_PATH = BASE / "db/properties/sib_reduction_order_estimand_2026_12_30.json"
LIT_DIR = BASE / "litdb/papers"

est_text = EST_PATH.read_text(encoding="utf-8")
est = json.loads(est_text)

avail = {p.stem: p for p in sorted(LIT_DIR.glob("*.md"))}
print(f"Total litdb/papers/*.md files available: {len(avail)}")

# 1. Recursively extract all dicts containing citation-like fields or slug references
citations = []
slug_re = re.compile(r"\b[a-z]+[0-9]{4}_[a-z0-9_]+\b")
all_slugs_in_text = sorted(set(slug_re.findall(est_text)))
print(f"\nAll unique slug-like strings in estimand JSON ({len(all_slugs_in_text)}):")
for s in all_slugs_in_text:
    status = "PRESENT" if s in avail else "MISSING_FROM_CHECKOUT"
    print(f"  - {s}: {status}")

def walk(obj, path="$"):
    if isinstance(obj, dict):
        # Check if this dict looks like a citation entry (has slug/논문/출처/paper or 줄/line)
        keys = set(obj.keys())
        if keys & {"slug", "논문", "출처", "줄", "글"}:
            citations.append((path, obj))
        for k, v in obj.items():
            walk(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            walk(v, f"{path}[{i}]")

walk(est)

print(f"\nFound {len(citations)} structured citation-like objects:")
for path, obj in citations:
    # find slug
    slug = None
    for k in ("slug", "논문", "출처", "paper"):
        if k in obj and isinstance(obj[k], str):
            m = slug_re.search(obj[k])
            if m:
                slug = m.group(0)
                break
    if not slug:
        # maybe string value contains slug
        for k, v in obj.items():
            if isinstance(v, str):
                m = slug_re.search(v)
                if m:
                    slug = m.group(0)
                    break
    line_spec = obj.get("줄")
    quote = obj.get("글")
    if not slug and line_spec is None and quote is None:
        continue
    print(f"\n--- {path} ---")
    print(f"  raw keys: {list(obj.keys())}")
    for k, v in obj.items():
        if isinstance(v, (str, int, float, bool)) or v is None:
            print(f"  {k}: {v!r}")
    if slug:
        if slug not in avail:
            print(f"  [!] FILE MISSING: litdb/papers/{slug}.md")
            continue
        lines = avail[slug].read_text(encoding="utf-8").splitlines()
        if line_spec is not None:
            # Parse line numbers like 135, "135", "219-223", [219, 223]
            nums = [int(n) for n in re.findall(r"\d+", str(line_spec))]
            for n in nums:
                if 1 <= n <= len(lines):
                    print(f"  [FILE {slug}.md:{n}] {lines[n-1]}")
                else:
                    print(f"  [!] LINE OUT OF RANGE: {n} (file has {len(lines)} lines)")
            # Also check if quote matches around that line or anywhere in file
            if isinstance(quote, str) and quote.strip():
                found_at = [i+1 for i, ln in enumerate(lines) if quote.strip() in ln]
                print(f"  [QUOTE EXACT SUBSTRING MATCH LINES]: {found_at}")
                if nums and not any(n in found_at for n in nums):
                    # print context +-3 lines around first num
                    n0 = nums[0]
                    print(f"  [CONTEXT around line {n0}]:")
                    for c in range(max(1, n0-3), min(len(lines), n0+4)):
                        print(f"    L{c}: {lines[c-1]}")

# Also scan estimand text line by line for any line mentioning a slug or paper name
print("\n=== ALL ESTIMAND LINES WITH SLUGS OR '줄' ===")
for idx, ln in enumerate(est_text.splitlines(), 1):
    if slug_re.search(ln) or "줄" in ln or "litdb" in ln:
        print(f"  EST:{idx}: {ln.strip()}")

# Also check sib_decisions.json for citations
DEC_PATH = Path(_os.path.join(_BASE_DIR, "sib_decisions.json") if _os.path.exists(_os.path.join(_BASE_DIR, "sib_decisions.json")) else _os.path.join(_REPO_ROOT, "db/governance/decisions.json"))
dec_text = DEC_PATH.read_text(encoding="utf-8")
dec_slugs = sorted(set(slug_re.findall(dec_text)))
print(f"\nSlugs in sib_decisions.json ({len(dec_slugs)}):")
for s in dec_slugs:
    print(f"  - {s}: {'PRESENT' if s in avail else 'MISSING'}")

# List all Na/Li reduction or electrolyte papers in litdb/papers to be sure we didn't miss any
print("\n=== ALL 59 LITDB PAPERS (scanning for reduction/Na/PF6/EC/FEC/VC/DMC/EMC) ===")
for slug, p in avail.items():
    txt = p.read_text(encoding="utf-8")
    head = " ".join(txt.splitlines()[:15])
    tags = []
    for kw in ("reduction", "환원", "PF6", "PF₆", "Na+", "Na⁺", "FEC", "VC", "EC", "DMC", "EMC", "spin", "스핀"):
        if kw.lower() in txt.lower():
            tags.append(kw)
    if any(k in txt.lower() for k in ("reduction", "환원")) and any(k in txt.lower() for k in ("na+", "na⁺", "sodium", "소듐", "나트륨", "ec", "fec", "pf6", "pf₆")):
        print(f"  {slug} (lines={len(txt.splitlines())}) | tags={','.join(tags)}")
