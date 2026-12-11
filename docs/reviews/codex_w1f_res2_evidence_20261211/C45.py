"""From the isolated review checkout, run C4 with the previous published table checker."""
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

OLD = "ecbeedd092058c56158201773ac8a466df81c25b"
FIX = "14e54b960"
DATA = "docs/data/suyoung_3d_wave1f_20261211"
EVIDENCE = Path("docs/reviews/codex_w1f_res_evidence_20261211")
repo = Path.cwd()
folder = Path(DATA)


def git(*args):
    return subprocess.check_output(["git", "-c", "safe.directory=" + repo.as_posix(), *args])


def sha(data):
    return hashlib.sha256(data).hexdigest()


def parse_manifest(raw):
    assert raw.endswith(b"\n") and b"\r" not in raw
    lines = [re.fullmatch(rb"([0-9a-f]{64})  ([^\r\n]+)", line) for line in raw.splitlines()]
    assert all(lines)
    keyed = {line[2].decode(): line[1].decode() for line in lines}
    assert list(keyed) == sorted(keyed) and len(keyed) == len(lines) == 52
    return keyed


protected = ["scripts/suyoung_3d_am_benchmark.py", "scripts/suyoung_3d_stage4_dev.py",
             "scripts/additives.py", "scripts/suyoung_3d_wave1f.py",
             "CLAUDE.md", "docs/reviews/findings.json", "docs/session_20260923_progress.md"]
producer_hash = [sha(Path(p).read_bytes()) for p in protected[:4]]
assert producer_hash == [
    "76d0cf3a794732de3f2e462abf5de375d2b1dffe00398b3cb883fcb662c553de",
    "3556aa8f3ecc807a261fa2ca0f22aacd27c9a0998045e73ae8001a85bbe03f22",
    "e22782501ddb0d2bd5ac8cce381c48ff3b0c1bbb570489f4f6345612dc79d84a",
    "5f69e3a26345e9e5565ef5256740de697a06e5ea7ce3c59a4754aba1105b3a82",
]
legacy_dirs = [p.as_posix() for p in folder.parent.glob("suyoung_3d_wave1e_*_20261208")]
assert len(legacy_dirs) == 1
for path in protected + legacy_dirs:
    assert git("rev-parse", OLD + ":" + path) == git("rev-parse", "HEAD:" + path)
previous_paths = git("ls-tree", "-r", "--name-only", "-z", OLD).decode().strip("\0").split("\0")
coating_paths = [p for p in previous_paths if any(s in p.lower() for s in ("coat",)) and
                 (p.startswith("scripts/") or p.startswith("docs/data/") or p.startswith("docs/reviews/"))]
assert coating_paths
modified = set(git("diff", "--no-renames", "--name-only", "-z", OLD, "HEAD").decode().strip("\0").split("\0"))
assert not modified.intersection(coating_paths)

manifest_file = "SHA256SUMS.txt"
before = parse_manifest(git("show", OLD + ":" + DATA + "/" + manifest_file))
after = parse_manifest((folder / manifest_file).read_bytes())
assert set(before) == set(after)
assert set(after) == {p.relative_to(folder).as_posix() for p in folder.rglob("*") if p.is_file()} - {manifest_file}
changed = []
for name, digest in after.items():
    old_bytes = git("show", OLD + ":" + DATA + "/" + name)
    current = (folder / name).read_bytes()
    assert sha(old_bytes) == before[name] and sha(current) == digest
    assert (old_bytes == current) == (before[name] == after[name])
    if old_bytes != current:
        changed.append(name)
assert changed == ["README.md", "npz_external_manifest.json"]
assert git("diff-tree", "--no-commit-id", "-r", "--name-only", FIX).decode().splitlines() == [
    DATA + "/" + p for p in sorted(changed + [manifest_file])]
unchanged = set(after) - set(changed)
returned = {n for n in unchanged if n.startswith("return_402802/")}
gates = {n for n in unchanged if n.startswith("eval_w1f_")}
receipts = {n for n in returned if re.fullmatch(r"return_402802/out/w1f_(?:gpu_bitcheck|m3)_.+\.json", n)}
diagnostics = unchanged-returned-gates
assert len(returned) == 42 and len(gates) == 3 and len(receipts) == 9 and len(diagnostics) == 5
manifest_old = json.loads(git("show", OLD + ":" + DATA + "/npz_external_manifest.json"))
manifest_new = json.loads((folder / "npz_external_manifest.json").read_bytes())
assert len(manifest_new["files"]) == 8 and not list(folder.rglob("*.npz"))
assert [key for key in sorted(set(manifest_old) | set(manifest_new))
        if manifest_old.get(key) != manifest_new.get(key)] == ["note"]

expected = (EVIDENCE / "readme.json").read_bytes().replace(b"\r\n", b"\n")
checker = EVIDENCE / "readme.py"
result = subprocess.check_output([sys.executable, "-B", "-X", "utf8", str(checker)]).replace(b"\r\n", b"\n")
assert result == expected
table = json.loads(result)
assert [table["rows"],table["cells"],table["wall_total"],table["elapsed"]] == [9,99,109663,57327]
print(json.dumps({
    "C4":"PASS", "checksums_verified":len(after), "checksum_self_excluded": True, "manifest_lf_sorted":True,
    "unchanged_payloads":len(unchanged), "changed_payloads":changed, "changed_checksum_entries":len(changed),
    "raw_tree_files_preserved":len(returned), "arm_receipts_preserved":len(receipts),
    "gate_json_preserved":sorted(gates), "diagnostic_json_preserved":sorted(diagnostics),
    "external_npz_metadata_only":"note", "external_m3_records_preserved":8,
    "external_npz_binary_read":False, "previous_coating_paths_unmodified":len(coating_paths),
    "locked_producers_preserved":3, "frozen_evaluator_preserved":1,
    "shared_records_preserved":3, "prior_wave1e_tree_preserved":True,
    "checker_sha256":sha(checker.read_bytes()), "checker_status":0, "checker_output_sha256_lf":sha(result),
    "checker_output_equal_prior":True, "validated_table_rows":table["rows"], "validated_table_cells":table["cells"],
    "gpu_arm_s":table["wall_total"],"elapsed_s":table["elapsed"],
}, indent=2))
