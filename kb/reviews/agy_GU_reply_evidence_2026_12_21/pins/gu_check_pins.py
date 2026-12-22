#!/usr/bin/env python3
"""Verify all 17 GU file SHA-256 hashes, 11 block bash-fence fingerprints,
and unchanged-file diffs at 7c8400ae7."""
import hashlib, pathlib, re, subprocess

TREE = pathlib.Path("/tmp/gu_review_7c8400ae7")
REPO = pathlib.Path("/tmp/gu_review_repo")

FILES = [
    ("tools/wad/test_stage2_fetch_block_v2.sh", "0928da86f9e7c7aa"),
    ("tools/wad/test_gbrlx010_rerun_e2e.sh", "062e7f048d949e49"),
    ("tools/wad/test_theta_v1_kgy_block.sh", "1cb67ebc200b2f9a"),
    ("tools/wad/test_theta_v1_kgy_precheck.sh", "5d7d9e6acc08f596"),
    ("tools/wad/theta_v1_kgy_pins.py", "2c4539bbc1a5eb16"),
    ("tools/wad/test_gbrlx111_preserve_block.sh", "56fb76ba8f529fb1"),
    ("tools/wad/test_stage2_submit_blocks_v2.sh", "8fa876b8fc00add1"),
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

print("=== 1. File SHA-256 pins at 7c8400ae7 ===")
fok = 0
for rel, want in FILES:
    h = hashlib.sha256((TREE / rel).read_bytes()).hexdigest()
    ok = h.startswith(want)
    fok += int(ok)
    print(f"{'OK  ' if ok else 'FAIL'} {rel:44s} {h[:16]} (want {want})")
print(f"FILE_PINS: {fok}/{len(FILES)}")

def fence_sha(rel, heading_pat):
    txt = (TREE / rel).read_text(encoding="utf-8")
    m = re.search(heading_pat, txt, re.M)
    assert m, f"heading not found: {rel} {heading_pat}"
    fm = re.search(r"```bash\n(.*?)\n```", txt[m.end():], re.S)
    assert fm, f"fence not found: {rel} {heading_pat}"
    return hashlib.sha256((fm.group(1) + "\n").encode("utf-8")).hexdigest()[:16]

BLOCKS = [
    ("stage2 collect", "kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md", r"^## 블록$", "b940f561ac8b974b"),
    ("stage2 push", "kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md", r"^## push 블록$", "b0903319a929267e"),
    ("111 submit", "kb/projects/dem_req03_stage2_submit_blocks_v2_2026_12_15.md", r"^## gbrlx111 블록$", "cfc1197b98d7784b"),
    ("110 submit", "kb/projects/dem_req03_stage2_submit_blocks_v2_2026_12_15.md", r"^## gbrlx110 블록$", "6a5695e56e9ca49c"),
    ("010r1 submit", "kb/projects/dem_req03_gbrlx010r1_submit_block_2026_12_15.md", r"^## ", "48255005215b2b79"),
    ("111 preserve", "kb/projects/dem_req03_gbrlx111_preserve_block_2026_12_17.md", r"^# 111 ", "845c7f4960b92b87"),
    ("theta §2", "kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md", r"^## 2\.", "801c2c20fc9261da"),
    ("theta §4", "kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md", r"^## 4\.", "2f4e2bc8dea73e93"),
    ("theta §4-1", "kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md", r"^## 4-1\.", "c0e6cc973a3afdec"),
    ("theta §5", "kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md", r"^## 5\.", "86ec08ab97ef187c"),
    ("precheck", "kb/projects/dem_req03_theta_v1_kgy_precheck_2026_12_18.md", r"^## 블록", "899dd027ce9b9245"),
]

print("\n=== 2. Block bash-fence SHA-256 at 7c8400ae7 ===")
bok = 0
for label, rel, pat, want in BLOCKS:
    got = fence_sha(rel, pat)
    ok = got == want
    bok += int(ok)
    print(f"{'OK  ' if ok else 'FAIL'} {label:15s} {got} (want {want})")
print(f"BLOCK_PINS: {bok}/{len(BLOCKS)}")

UNCH = [
    "tools/wad/test_gbrlx111_preserve_block.sh",
    "tools/wad/test_stage2_submit_blocks_v2.sh",
    "tools/wad/run_gb_theta_uma_kgy.sh",
    "tools/wad/gb_theta_uma.py",
    "tools/wad/gb_rigid_separation.py",
    "tools/wad/gb_relax_mutations.py",
    "tools/wad/gb_relax_parent_proofs.py",
    "tools/wad/relax_uma_d3.py",
    "tools/wad/watch_gb_theta_uma_ibb.sh",
    "tools/wad/stage2_submit_testkit.sh",
    "tools/wad/run_gb_relax_ibb.sbatch",
    "tools/electronic/watch_qe_chain_ibb.sh",
    "kb/projects/dem_req03_stage2_submit_blocks_v2_2026_12_15.md",
    "kb/projects/dem_req03_gbrlx010r1_submit_block_2026_12_15.md",
    "kb/projects/dem_req03_gbrlx111_preserve_block_2026_12_17.md",
]
d = subprocess.check_output(
    ["git", "-C", str(REPO), "diff", "--name-only", "bd8e7d0cf..7c8400ae7", "--", *UNCH],
    text=True,
).strip()
print("\nUNCHANGED_DIFF (bd8e7d0cf..7c8400ae7):", repr(d))
