#!/usr/bin/env python3
"""Verify all file SHA-256 pins and bash-fence block SHA-256 fingerprints at 4a09b2d70 (and compare with d29905e33)."""
import hashlib, pathlib, re, subprocess

ROOT = pathlib.Path("/tmp/gs_review_4a09b2d70")
REPO = pathlib.Path("/tmp/gs_review_repo")

FILES = [
    ("tools/wad/run_gb_theta_uma_kgy.sh", "e26c1da775374e9c"),
    ("tools/wad/theta_v1_kgy_pins.py", "031d5b57a780bfc5"),
    ("tools/wad/test_theta_v1_kgy_block.sh", "a74b985e39de8736"),
    ("tools/wad/test_theta_v1_kgy_precheck.sh", "a4ff64820b9e3a9e"),
    ("tools/wad/test_stage2_fetch_block_v2.sh", "ca648945736eff0a"),
    ("tools/wad/gb_theta_uma.py", "453321564222ef76"),
    ("tools/wad/gb_rigid_separation.py", "03c1f8d5ef7ef907"),
    ("tools/wad/gb_relax_mutations.py", "01765c97ef59f6f4"),
    ("tools/wad/gb_relax_parent_proofs.py", "46d9eb58d1e2a730"),
    ("tools/wad/relax_uma_d3.py", "93e14c8bd9a4d5c4"),
    ("tools/wad/watch_gb_theta_uma_ibb.sh", "cc692b017050b64a"),
    ("tools/wad/stage2_submit_testkit.sh", "aab823f638d21103"),
    ("tools/wad/run_gb_relax_ibb.sbatch", "a2c302fdae8c3c43"),
    ("tools/electronic/watch_qe_chain_ibb.sh", "6050a57238c227f5"),
]

print("=== 1. File SHA-256 pins at 4a09b2d70 ===")
ok = 0
for rel, want in FILES:
    p = ROOT / rel
    if not p.is_file():
        print(f"MISSING {rel}")
        continue
    h = hashlib.sha256(p.read_bytes()).hexdigest()
    m = h.startswith(want)
    ok += int(m)
    print(f"{'OK  ' if m else 'FAIL'} {rel:44s} {h[:16]} (want {want})")
print(f"FILE_PINS: {ok}/{len(FILES)}")

def extract_fence(text: str, heading_pat: str) -> str:
    m = re.search(heading_pat, text, re.M)
    if not m:
        return ""
    rest = text[m.end():]
    fm = re.search(r"```bash\n(.*?)\n```", rest, re.S)
    if not fm:
        return ""
    return fm.group(1) + "\n"

def fence_sha(commit: str, rel: str, heading_pat: str) -> str:
    txt = subprocess.check_output(["git", "-C", str(REPO), "show", f"{commit}:{rel}"], text=True)
    blk = extract_fence(txt, heading_pat)
    if not blk:
        return "NOT_FOUND"
    # Check both with trailing newline and without
    h_nl = hashlib.sha256(blk.encode("utf-8")).hexdigest()[:16]
    h_no = hashlib.sha256(blk[:-1].encode("utf-8")).hexdigest()[:16]
    return f"{h_nl} (no_nl={h_no})"

print("\n=== 2. Block bash-fence SHA-256 at 4a09b2d70 vs d29905e33 ===")
BLOCKS = [
    ("collection v2", "kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md", r"^## "),
    ("theta §2", "kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md", r"^## 2\."),
    ("theta §4", "kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md", r"^## 4\."),
    ("theta §5", "kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md", r"^## 5\."),
    ("precheck", "kb/projects/dem_req03_theta_v1_kgy_precheck_2026_12_18.md", r"^## "),
]
for label, rel, pat in BLOCKS:
    h4 = fence_sha("4a09b2d70", rel, pat)
    hd = fence_sha("d29905e33", rel, pat)
    print(f"{label:15s} | 4a09b2d70: {h4} | d29905e33: {hd}")

print("\n=== 3. Check all bash fences in fetch_block_v2 & precheck & theta ===")
for rel in (
    "kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md",
    "kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md",
    "kb/projects/dem_req03_theta_v1_kgy_precheck_2026_12_18.md",
):
    txt = (ROOT / rel).read_text(encoding="utf-8")
    fences = list(re.finditer(r"```bash\n(.*?)\n```", txt, re.S))
    print(f"\n{rel}: {len(fences)} bash fences")
    for idx, fm in enumerate(fences, 1):
        line_no = txt[:fm.start()].count("\n") + 1
        h_nl = hashlib.sha256((fm.group(1) + "\n").encode("utf-8")).hexdigest()[:16]
        h_no = hashlib.sha256(fm.group(1).encode("utf-8")).hexdigest()[:16]
        first_line = fm.group(1).splitlines()[0][:70]
        print(f"  #{idx} L{line_no}: nl={h_nl} no_nl={h_no} | {first_line}")
