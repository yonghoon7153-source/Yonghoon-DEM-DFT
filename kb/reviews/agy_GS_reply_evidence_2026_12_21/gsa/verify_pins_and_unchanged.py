import hashlib
import json
import subprocess
from pathlib import Path

root = Path("/tmp/gs_review_4a09b2d70")
repo = Path("/tmp/gs_review_repo")


def first_bash(path: Path) -> str:
    txt = path.read_text(encoding="utf-8")
    return txt.split("```bash\n", 1)[1].split("```", 1)[0]


targets = {
    "collection_v2_doc": ("kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md", True),
    "test_stage2_fetch_block_v2": ("tools/wad/test_stage2_fetch_block_v2.sh", False),
}

for p in sorted((root / "kb/projects").glob("*dem_req03*")):
    rel = str(p.relative_to(root))
    if any(k in rel for k in ("stage2", "gbrlx", "submit", "preserv", "fetch", "010", "110", "111")):
        targets[rel] = (rel, True)

out = {
    "commit": subprocess.check_output(["git", "-C", str(repo), "rev-parse", "4a09b2d70"], text=True).strip(),
    "base_commit_gr": subprocess.check_output(["git", "-C", str(repo), "rev-parse", "7aa627448"], text=True).strip(),
    "items": {},
}

for name, (rel, is_md) in targets.items():
    p = root / rel
    if not p.exists():
        continue
    raw_sha = hashlib.sha256(p.read_bytes()).hexdigest()
    diff = subprocess.check_output(
        ["git", "-C", str(repo), "diff", "--stat", "7aa627448..4a09b2d70", "--", rel],
        text=True,
    ).strip()
    info = {
        "rel": rel,
        "file_sha256": raw_sha,
        "file_sha256_16": raw_sha[:16],
        "diff_7aa627448_4a09b2d70": diff or "(unchanged)",
    }
    if is_md:
        txt = p.read_text(encoding="utf-8")
        if "```bash\n" in txt:
            bsha = hashlib.sha256(first_bash(p).encode("utf-8")).hexdigest()
            info["first_bash_sha256"] = bsha
            info["first_bash_sha256_16"] = bsha[:16]
    out["items"][name] = info

Path("/tmp/gs_probe_A/pins_and_unchanged.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
print(json.dumps(out, indent=2))
