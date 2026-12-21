#!/usr/bin/env python3
"""Verify all GT file SHA-256 pins, bash-fence block fingerprints, and unchanged files at bd8e7d0cf."""
import hashlib, pathlib, re, subprocess

ROOT = pathlib.Path("/tmp/gt_review_bd8e7d0cf")
REPO = pathlib.Path("/tmp/gt_review_repo")

FILES = [
    ("tools/wad/test_stage2_fetch_block_v2.sh", "8f98a0ee3f02c47b"),
    ("tools/wad/test_theta_v1_kgy_block.sh", "a9c556f410a1c6ed"),
    ("tools/wad/test_theta_v1_kgy_precheck.sh", "fdeeca2d681aefb1"),
    ("tools/wad/theta_v1_kgy_pins.py", "8422ba98d73decd0"),
    # Unchanged since GS
    ("tools/wad/run_gb_theta_uma_kgy.sh", "e26c1da775374e9c"),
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

print("=== 1. File SHA-256 pins at bd8e7d0cf ===")
ok = 0
for rel, want in FILES:
    h = hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
    m = h.startswith(want)
    ok += int(m)
    print(f"{'OK  ' if m else 'FAIL'} {rel:44s} {h[:16]} (want {want})")
print(f"FILE_PINS: {ok}/{len(FILES)}")

def fence_sha(commit: str, rel: str, heading_pat: str) -> str:
    txt = subprocess.check_output(["git", "-C", str(REPO), "show", f"{commit}:{rel}"], text=True)
    m = re.search(heading_pat, txt, re.M)
    if not m:
        return "NO_HEADING"
    fm = re.search(r"```bash\n(.*?)\n```", txt[m.end():], re.S)
    if not fm:
        return "NO_FENCE"
    return hashlib.sha256((fm.group(1) + "\n").encode("utf-8")).hexdigest()[:16]

print("\n=== 2. Block bash-fence SHA-256 at bd8e7d0cf ===")
BLOCKS = [
    ("collection v2", "kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md", r"^## ", "7564d9a086718064"),
    ("111 submit", "kb/projects/dem_req03_stage2_submit_blocks_v2_2026_12_15.md", r"^## gbrlx111 블록", "cfc1197b98d7784b"),
    ("110 submit", "kb/projects/dem_req03_stage2_submit_blocks_v2_2026_12_15.md", r"^## gbrlx110 블록", "6a5695e56e9ca49c"),
    ("010r1 submit", "kb/projects/dem_req03_gbrlx010r1_submit_block_2026_12_15.md", r"^## ", "48255005215b2b79"),
    ("111 preserve", "kb/projects/dem_req03_gbrlx111_preserve_block_2026_12_17.md", r"^# 111 ", "845c7f4960b92b87"),
    ("theta §2", "kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md", r"^## 2\.", "781839b5a3a2d80c"),
    ("theta §4", "kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md", r"^## 4\.", "f126e98aca496fec"),
    ("theta §5", "kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md", r"^## 5\.", "9a5819908f2797a4"),
    ("precheck", "kb/projects/dem_req03_theta_v1_kgy_precheck_2026_12_18.md", r"^## ", "899dd027ce9b9245"),
]
bok = 0
for label, rel, pat, want in BLOCKS:
    got = fence_sha("bd8e7d0cf", rel, pat)
    m = got == want
    bok += int(m)
    print(f"{'OK  ' if m else 'FAIL'} {label:15s} {got} (want {want})")
print(f"BLOCK_PINS: {bok}/{len(BLOCKS)}")

print("\n=== 3. Verify diff 4a09b2d70..bd8e7d0cf on supposedly unchanged files ===")
UNCH = [
    "tools/wad/run_gb_theta_uma_kgy.sh",
    "tools/wad/gb_theta_uma.py",
    "tools/wad/gb_rigid_separation.py",
    "tools/wad/gb_relax_parent_proofs.py",
    "tools/wad/relax_uma_d3.py",
    "tools/wad/run_gb_relax_ibb.sbatch",
    "kb/projects/dem_req03_stage2_submit_blocks_v2_2026_12_15.md",
    "kb/projects/dem_req03_gbrlx010r1_submit_block_2026_12_15.md",
    "kb/projects/dem_req03_gbrlx111_preserve_block_2026_12_17.md",
]
d = subprocess.check_output(["git", "-C", str(REPO), "diff", "--name-only", "4a09b2d70..bd8e7d0cf", "--", *UNCH], text=True).strip()
print("UNCHANGED_DIFF:", repr(d))
