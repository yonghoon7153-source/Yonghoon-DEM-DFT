#!/usr/bin/env python3
import json, re, subprocess, hashlib, os

REPO = "/tmp/gt_review_repo"
WD = "/tmp/gt_review_bd8e7d0cf"

def git_show(rev, path):
    return subprocess.check_output(["git", "-C", REPO, "show", f"{rev}:{path}"], text=True)

def extract_blocks(md):
    # Extract bash code blocks under ## 2., ## 4., ## 5.
    blocks = {}
    for sec in ("2", "4", "5"):
        m = re.search(rf"^## {sec}\..*?^```bash\n(.*?)^```", md, re.M | re.S)
        assert m, f"Missing section {sec}"
        blocks[sec] = m.group(1)
    return blocks

def extract_precheck_block(md):
    m = re.search(r"^```bash\n(.*?)^```", md, re.M | re.S)
    assert m
    return m.group(1)

def sha16(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()[:16]

md_gs = git_show("4a09b2d70", "kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md")
md_gt = git_show("bd8e7d0cf", "kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md")
pre_gs = git_show("4a09b2d70", "kb/projects/dem_req03_theta_v1_kgy_precheck_2026_12_18.md")
pre_gt = git_show("bd8e7d0cf", "kb/projects/dem_req03_theta_v1_kgy_precheck_2026_12_18.md")
test_pre_gt = git_show("bd8e7d0cf", "tools/wad/test_theta_v1_kgy_precheck.sh")
pins_gt = git_show("bd8e7d0cf", "tools/wad/theta_v1_kgy_pins.py")

b_gs = extract_blocks(md_gs)
b_gt = extract_blocks(md_gt)
pb_gs = extract_precheck_block(pre_gs)
pb_gt = extract_precheck_block(pre_gt)

res = {
    "fingerprints_gs": {k: sha16(v) for k, v in b_gs.items()} | {"precheck": sha16(pb_gs)},
    "fingerprints_gt": {k: sha16(v) for k, v in b_gt.items()} | {"precheck": sha16(pb_gt),
        "test_theta_v1_kgy_precheck.sh": sha16(test_pre_gt),
        "theta_v1_kgy_pins.py": sha16(pins_gt)},
}

def extract_pin_regions(md):
    out = {}
    for name, beg, end in [
        ("submit", "# ⟪핀 · 제출⟫", "# ⟪핀 끝⟫"),
        ("collect", "# ⟪핀 · 회수⟫", "# ⟪핀 끝⟫"),
        ("judge", "# ⟪핀 · 판정⟫", "# ⟪핀 끝⟫"),
        ("table", "<!-- 핀표 시작", "<!-- 핀표 끝 -->"),
    ]:
        lines = md.splitlines()
        i = next(idx for idx, l in enumerate(lines) if l.startswith(beg))
        j = next(idx for idx in range(i+1, len(lines)) if lines[idx].startswith(end))
        out[name] = "\n".join(lines[i:j+1])
    return out

p_gs = extract_pin_regions(md_gs)
p_gt = extract_pin_regions(md_gt)
res["pin_regions_byte_identical_gs_vs_gt"] = {k: (p_gs[k] == p_gt[k]) for k in p_gs}

# Check runner unchanged between 4a09b2d70 and bd8e7d0cf
for rel in [
    "tools/wad/run_gb_theta_uma_kgy.sh",
    "tools/wad/gb_theta_uma.py",
    "tools/wad/gb_csl_bicrystal.py",
    "tools/wad/gb_rigid_separation.py",
    "tools/wad/relax_uma_d3.py",
    "tools/wad/se_sym_slab.py",
]:
    g1 = git_show("4a09b2d70", rel)
    g2 = git_show("bd8e7d0cf", rel)
    res.setdefault("pinned_code_unchanged", {})[rel] = {
        "identical": g1 == g2,
        "sha256": hashlib.sha256(g2.encode("utf-8")).hexdigest()
    }

# Cross-block pin verification
sub_pin_in = re.search(r"PIN_IN='([^']+)'", b_gt["2"]).group(1)
col_pin_in = re.search(r"PIN_IN='([^']+)'", b_gt["4"]).group(1)
sub_pin_code = re.search(r"PIN_CODE='([^']+)'", b_gt["2"]).group(1)
col_drv = re.search(r"^DRV_SHA=([0-9a-f]{64})$", b_gt["4"], re.M).group(1)
col_run = re.search(r"^RUN_SHA=([0-9a-f]{64})$", b_gt["4"], re.M).group(1)
col_code_sha = re.search(r"^CODE_SHA=([0-9a-f]{64})$", b_gt["4"], re.M).group(1)
col_ck = re.search(r"^CK=([0-9a-f]{64})$", b_gt["4"], re.M).group(1)
jud_pin_paths = re.search(r"PIN_PATHS='([^']+)'", b_gt["5"]).group(1)
v2 = re.search(r"VOID='([^']*)'", b_gt["2"]).group(1)
v4 = re.search(r"VOID='([^']*)'", b_gt["4"]).group(1)
v5 = re.search(r"VOID='([^']*)'", b_gt["5"]).group(1)

computed_code_sha = hashlib.sha256((sub_pin_code + "\n").encode("utf-8")).hexdigest()
code_map = dict(line.split("  ")[::-1] for line in sub_pin_code.splitlines())
code_paths = " ".join(line.split("  ")[1] for line in sub_pin_code.splitlines())

res["cross_block_checks"] = {
    "PIN_IN_eq_2_vs_4": sub_pin_in == col_pin_in,
    "PIN_IN_count": len(sub_pin_in.splitlines()),
    "PIN_CODE_count": len(sub_pin_code.splitlines()),
    "CODE_SHA_eq_computed": col_code_sha == computed_code_sha,
    "CODE_SHA": col_code_sha,
    "DRV_SHA_eq_PIN_CODE": col_drv == code_map["tools/wad/gb_theta_uma.py"],
    "RUN_SHA_eq_PIN_CODE": col_run == code_map["tools/wad/run_gb_theta_uma_kgy.sh"],
    "PIN_PATHS_eq_PIN_CODE": jud_pin_paths == code_paths,
    "VOID_all_3_eq": (v2 == v4 == v5),
    "VOID": v2,
    "CK": col_ck,
    "sec5_byte_identical_gs_vs_gt": b_gs["5"] == b_gt["5"],
}

# Check prose refs in blocks doc and precheck doc for stale CODE_SHA or block fingerprints
prose_hits = []
for fn, txt in [("blocks_md", md_gt), ("precheck_md", pre_gt)]:
    for i, line in enumerate(txt.splitlines(), 1):
        for tok in ["0ff563bd", "64cada50fa499a28", "c382d2de11c1db4e", "331538d71971cdf2", "e9afa7f01c6d5a07", "781839b5a3a2d80c", "f126e98aca496fec", "899dd027ce9b9245", "9a5819908f2797a4", "54c3da62", "12ee9f4b05d14298", "5ae592b929f0df94", "e26c1da775374e9c"]:
            if tok in line:
                prose_hits.append({"file": fn, "line": i, "token": tok, "text": line[:160]})
res["prose_ref_audit"] = prose_hits

with open("/tmp/gt_probe_B2/p3_pins_audit.json", "w") as f:
    json.dump(res, f, indent=2, ensure_ascii=False)
print(json.dumps({k: v for k, v in res.items() if k != "prose_ref_audit"}, indent=2, ensure_ascii=False))
print(f"prose_hits count: {len(prose_hits)}")
for h in prose_hits:
    if h["file"] == "precheck_md" or (h["file"] == "blocks_md" and h["line"] < 220):
        print(f"  {h['file']}:{h['line']} [{h['token']}] {h['text']}")
