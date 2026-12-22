#!/usr/bin/env python3
"""Verify unchanged files, pin regions, frozen runner, fence sha256s, and V2/V12 wording diffs."""
import hashlib
import json
import re
import subprocess
import sys

REPO = "/tmp/gu_review_7c8400ae7"
DOC = "kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md"
S2DOC = "kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md"
PREDOC = "kb/projects/dem_req03_theta_v1_kgy_precheck_2026_12_18.md"
PRESH = "tools/wad/test_theta_v1_kgy_precheck.sh"
RUNNER = "tools/wad/run_gb_theta_uma_kgy.sh"
PINS_CODE = [
    "tools/wad/run_gb_theta_uma_kgy.sh",
    "tools/wad/gb_theta_uma.py",
    "tools/wad/gb_csl_bicrystal.py",
    "tools/wad/gb_rigid_separation.py",
    "tools/wad/relax_uma_d3.py",
    "tools/wad/se_sym_slab.py",
]

def git(*args):
    p = subprocess.run(["git", "-C", REPO, *args], capture_output=True, text=True, check=True)
    return p.stdout

def git_bytes(*args):
    p = subprocess.run(["git", "-C", REPO, *args], capture_output=True, check=True)
    return p.stdout

def sha_b(b):
    return hashlib.sha256(b).hexdigest()

def extract_fences(text):
    lines = text.splitlines(True)
    in_b = False
    buf = []
    start = 0
    out = []
    for i, ln in enumerate(lines, 1):
        if not in_b and ln == "```bash\n":
            in_b = True; buf = []; start = i + 1
        elif in_b and ln == "```\n":
            in_b = False
            body = "".join(buf)
            out.append({"start": start, "end": i - 1, "lines": len(buf), "sha256": sha_b(body.encode()), "body": body})
        elif in_b:
            buf.append(ln)
    return out

def extract_region(text, beg, end):
    lines = text.split("\n")
    i = next(idx for idx, l in enumerate(lines) if l.startswith(beg))
    j = next(idx for idx in range(i + 1, len(lines)) if lines[idx].startswith(end))
    return "\n".join(lines[i:j+1])

def main():
    res = {}
    # 1. Changed non-review files
    res["diff_bd8e_7c84_non_review"] = git("diff", "--name-status", "bd8e7d0cf..7c8400ae7", "--", ":!kb/reviews").splitlines()
    res["diff_4a09_7c84_non_review"] = git("diff", "--name-status", "4a09b2d70..7c8400ae7", "--", ":!kb/reviews").splitlines()

    # 2. Pinned code & runner across GS (4a09b2d70), GT (bd8e7d0cf), GU (7c8400ae7)
    revs = ["4a09b2d70", "bd8e7d0cf", "7c8400ae7"]
    code_hashes = {}
    for rel in PINS_CODE:
        code_hashes[rel] = {r: sha_b(git_bytes("show", f"{r}:{rel}")) for r in revs}
    res["code_hashes"] = code_hashes
    res["code_all_identical_across_GS_GT_GU"] = all(len(set(v.values())) == 1 for v in code_hashes.values())

    # 3. Input dir diff across GS..GU and GT..GU
    res["inputs_diff_GS_GU"] = git("diff", "--name-status", "4a09b2d70..7c8400ae7", "--", "db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25").splitlines()
    res["inputs_diff_GT_GU"] = git("diff", "--name-status", "bd8e7d0cf..7c8400ae7", "--", "db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25").splitlines()

    # 4. Pin regions across GS, GT, GU
    marks = {
        "submit": ("# ⟪핀 · 제출⟫", "# ⟪핀 끝⟫"),
        "collect": ("# ⟪핀 · 회수⟫", "# ⟪핀 끝⟫"),
        "judge": ("# ⟪핀 · 판정⟫", "# ⟪핀 끝⟫"),
        "table": ("<!-- 핀표 시작", "<!-- 핀표 끝 -->"),
    }
    pin_regions = {}
    for k, (beg, end) in marks.items():
        vals = {r: extract_region(git("show", f"{r}:{DOC}"), beg, end) for r in revs}
        pin_regions[k] = {
            "sha256": {r: sha_b(vals[r].encode()) for r in revs},
            "identical_GS_GT_GU": len(set(vals.values())) == 1,
            "identical_GT_GU": vals["bd8e7d0cf"] == vals["7c8400ae7"],
        }
    res["pin_regions"] = pin_regions

    # 5. Precheck bash fence across GT and GU
    pf_gt = extract_fences(git("show", f"bd8e7d0cf:{PREDOC}"))[0]
    pf_gu = extract_fences(git("show", f"7c8400ae7:{PREDOC}"))[0]
    res["precheck_fence"] = {
        "gt_sha256": pf_gt["sha256"],
        "gu_sha256": pf_gu["sha256"],
        "byte_identical": pf_gt["body"] == pf_gu["body"],
    }

    # 6. All 4 bash fences in theta blocks md at 7c8400ae7 — inspect sha256sum, h64, shopt, GLOBIGNORE, USER, pins
    doc_gu = git("show", f"7c8400ae7:{DOC}")
    fences = extract_fences(doc_gu)
    names = ["§2_submit", "§4_collect", "§4-1_push", "§5_judge"]
    fence_audit = {}
    for nm, f in zip(names, fences):
        lines = f["body"].splitlines()
        hits = {}
        for pat_name, pat in [
            ("sha256sum", r"sha256sum"),
            ("h64", r"\bh64\b"),
            ("shopt", r"\bshopt\b"),
            ("set_opts", r"\bset\s+[+-]"),
            ("GLOBIGNORE", r"GLOBIGNORE"),
            ("USER", r"USER"),
            ("PIN_or_VOID", r"\b(PIN_|VOID|DRV_SHA|RUN_SHA|CODE_SHA|CK=)"),
            ("nocasematch", r"nocasematch"),
            ("regex_match", r"=~"),
        ]:
            matches = [(f["start"] + i, ln) for i, ln in enumerate(lines) if re.search(pat, ln)]
            hits[pat_name] = matches
        fence_audit[nm] = {
            "lines": f"L{f['start']}-L{f['end']}",
            "sha256_16": f["sha256"][:16],
            "hits": hits,
        }
    res["fence_audit"] = fence_audit

    # 7. Check other unchanged test/tool files between GT and GU
    unchanged_check = [
        "tools/wad/run_gb_theta_uma_kgy.sh",
        "tools/wad/gb_theta_uma.py",
        "tools/wad/test_gbrlx111_preserve_block.sh",
        "tools/wad/test_stage2_submit_blocks_v2.sh",
        "kb/projects/dem_req03_theta_v1_kgy_precheck_2026_12_18.md",
        "tools/wad/test_theta_v1_kgy_precheck.sh",
    ]
    res["file_diffs_GT_GU"] = {
        rel: len(git("diff", "bd8e7d0cf..7c8400ae7", "--", rel).splitlines())
        for rel in unchanged_check
    }

    with open("/tmp/gu_probe_C/unchanged_and_pins_audit.json", "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=2, ensure_ascii=False)
    print("WROTE /tmp/gu_probe_C/unchanged_and_pins_audit.json")
    print("code_all_identical_across_GS_GT_GU:", res["code_all_identical_across_GS_GT_GU"])
    print("inputs_diff_GS_GU:", res["inputs_diff_GS_GU"])
    print("pin_regions:", json.dumps(res["pin_regions"], indent=2))
    print("precheck_fence:", res["precheck_fence"])
    print("file_diffs_GT_GU:", res["file_diffs_GT_GU"])
    print("non-review changed GT..GU:", res["diff_bd8e_7c84_non_review"])
    for nm, fa in fence_audit.items():
        print(f"\n=== {nm} ({fa['lines']}, sha256={fa['sha256_16']}) ===")
        for k in ("sha256sum", "h64", "shopt", "set_opts", "GLOBIGNORE", "USER", "nocasematch", "regex_match"):
            ms = fa["hits"][k]
            print(f"  {k}: {len(ms)} -> {[ln for ln, _ in ms]}")

if __name__ == "__main__":
    main()
