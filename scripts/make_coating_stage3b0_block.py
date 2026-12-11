#!/usr/bin/env python3
"""Build the de-identified md5-gated paste block and 18-file clean code bundle for Stage 3B-0 (7-disk W_ad=0).

    python3 scripts/make_coating_stage3b0_block.py                     # write s3b0_block.txt
    python3 scripts/make_coating_stage3b0_block.py --check             # exit 1 if stale
    python3 scripts/make_coating_stage3b0_block.py --make-code-tgz P   # pack pinned 18-file neutral tarball

Enforces Codex V2-A02 (zero host aliases, neutral env_host.json), COAT3A1-RES-P3-02 (SHA256SUMS.txt excludes self),
COAT3A1-RES-P3-03 (os_cpu_count + nproc --all), IM-05 (fail-closed Slurm/bundle checks), and IM-09 (neutral tar
metadata uid=0/gid=0/root/root and zero legacy host aliases across all 18 pinned members).
Never launches jobs or connects to any remote host.
"""
from __future__ import annotations

import argparse
import hashlib
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
D = ROOT / "docs" / "reviews" / "coating_stage3b0_run_20261210"
RUN_DIR = "~/coating_stage3b0_run_20261210"
DELIM = "S3B0_RUN_EOF"
BANG = chr(33)
SHEBANG = "#" + BANG + "/bin/bash"
FORBIDDEN_ALIASES = tuple("".join(p) for p in (("hi", "t2"), ("ib", "b"), ("kg", "y"), ("ga", "bia")))
NEUTRAL_MTIME = 1765324800  # 2026-12-10T00:00:00Z deterministic archive timestamp

CODE_PINS = {
    "docs/reviews/coating_stage3b_and_3a2_prereg_draft_20261210.md": "43fbf80ab94186aa9c76ae979e6153e4156df042d5776785837d897fd39b450c",
    "docs/reviews/suyoung_floor_contact_20261123/material_floor.py": "4b64bcfe6d0975e3bb18d450cfab77c8c3db750dc06f17965c21c5057f3dd72b",
    "docs/reviews/suyoung_next_registrations_20261125/driver/driver.py": "d45c53f5d8dd43e629fa97eb322cb97446ba894d96c900c4e8976514217d3179",
    "docs/reviews/suyoung_u6a_gates_20261123/gap_kernel.py": "95036c52c76fd468ec6f72f586f86fa7a4b4b1bdf2f5c49d55faa56d8c3a4297",
    "docs/reviews/suyoung_u6b_setting2_20261123/setting2_u6b.py": "8b25718d07a8e3dd676cee286a14fac4312ab74e1514ea29f73ea853f7268e08",
    "scripts/coating_mpm_cluster_pilot.py": "b11b4d57306b8f59a35e4e2dbe990f0389c38f03d2a308d349845af87bd38a09",
    "scripts/coating_mpm_cluster_stage2b.py": "55a8a084b67f3cc7e2c52cf9ef89d0009f3f678dad46acf037b5adde11b3e591",
    "scripts/coating_mpm_cluster_stage2c.py": "d2824f1260900082f7482e7460023ec747e0d155341259f306c9cb60bd8e6742",
    "scripts/coating_mpm_impact_pilot.py": "793931b45c6ba1d7ec987e4b3ce44228186cd9fed32815ad7b85062ec440a4e8",
    "scripts/coating_mpm_stage3a.py": "4a06dcd79bce0d3c9e1cf6478b5929fcf4e512a493df30660eb155001446e6e2",
    "scripts/coating_mpm_stage3b.py": "b31cb64b7c203875c8120d7838481b19e4878428aa1748cbe194aebffec44a31",
    "scripts/dem_suyoung_sf2d_dev.py": "6e8073230f14142f3f802e1fed316bea22610502a98292e2ef794a123ea7e5f4",
    "scripts/suyoung_multicontact_dev.py": "acf5c061032672adb8301fc6b45750c188f8fdc2892350cb7956b64c433f2645",
    "scripts/suyoung_u6_first_dev.py": "5db0f1bda90c824a23479401b7744cf8d31fc64f373441abca692dce6717bda5",
    "scripts/suyoung_u6b_dev.py": "50f1a3aec71b750105852dfec281fc7ca9b84f5d4a594ee8fcc10073d4dba762",
    "scripts/test_coating_mpm_stage3a.py": "38c8abeb57ced5c594bbb6cba86192436330a298ff6fe01c2b903bcb4faecb22",
    "scripts/test_coating_mpm_stage3b.py": "d5420c356c7d8ba2b2ca12486859e7069b6ae4c6d32b31ca3b889e89c8b896e6",
    "scripts/test_coating_stage3a0_amendment_and_contact.py": "e5cc39a405efa4afb53f06a9d5d4680cb7138f34d86d4a253ca2c3ef571a0a6c",
}


def lint(path: Path, text: str) -> list[str]:
    errs: list[str] = []
    first, _, body = text.partition("\n")
    if first != SHEBANG:
        errs.append(f"{path.name}: first line must be bash shebang")
    if BANG in body:
        errs.append(f"{path.name}: {body.count(BANG)} bang character(s) in body")
    if "\t" in text:
        errs.append(f"{path.name}: tab character found")
    if "\r" in text:
        errs.append(f"{path.name}: CR (Windows line ending) found")
    if not text.endswith("\n"):
        errs.append(f"{path.name}: missing final newline")
    if any(DELIM in ln for ln in text.splitlines()):
        errs.append(f"{path.name}: contains heredoc delimiter {DELIM}")
    if "-not -name 'SHA256SUMS.txt'" not in text:
        errs.append(f"{path.name}: missing COAT3A1-RES-P3-02 self-hash exclusion")
    if "--owner=0 --group=0 --numeric-owner" not in text:
        errs.append(f"{path.name}: missing IM-09 neutral tar owner flags")
    low = text.lower()
    for alias in FORBIDDEN_ALIASES:
        if alias in low:
            errs.append(f"{path.name}: forbidden host alias {alias!r} found (V2-A02)")
    for rel, want in CODE_PINS.items():
        if f"{want}  {rel}" not in text:
            errs.append(f"{path.name}: missing or stale sha256 pin for {rel}")
    bash = shutil.which("bash")
    if bash and not sys.platform.startswith("win"):
        r = subprocess.run([bash, "-n", str(path)], capture_output=True, text=True)
        if r.returncode:
            errs.append(f"{path.name}: bash -n failed: {r.stderr.strip()}")
    return errs


def verify_repo_pins() -> list[str]:
    errs: list[str] = []
    for rel, want in sorted(CODE_PINS.items()):
        fp = ROOT / rel
        if not fp.is_file():
            errs.append(f"missing repo file: {rel}")
            continue
        raw = fp.read_bytes()
        got = hashlib.sha256(raw).hexdigest()
        if got != want:
            errs.append(f"sha256 mismatch on {rel}: {got} != {want}")
        if b"\r" in raw:
            errs.append(f"CR line ending found in pinned file: {rel}")
        low = raw.decode("utf-8", errors="ignore").lower()
        for alias in FORBIDDEN_ALIASES:
            if alias in low:
                errs.append(f"forbidden host alias {alias!r} found in pinned file: {rel}")
    return errs


def build_script_and_block(tool_text: str) -> str:
    md5_tool = hashlib.md5(tool_text.encode("utf-8")).hexdigest()
    body = tool_text.split("\n", 1)[1]
    head = [
        "set +H",
        "# 코팅 Stage 3B-0 (7원판 W_ad = 0 기준선 · 7팔 · 비식별 범용 러너 v2.3) 설치 및 사전 점검 블록 (발사 안 함)",
        "# 사용법: PY_VENV=<venv_python> bash ~/s3b0_block.txt",
        f"mkdir -p {RUN_DIR}",
        f"printf '#\\041/bin/bash\\n' > {RUN_DIR}/s3b0_run.sh",
        f"cat >> {RUN_DIR}/s3b0_run.sh <<'{DELIM}'",
    ]
    gate = (
        f'if [ "$(md5sum < {RUN_DIR}/s3b0_run.sh | cut -c1-32)" = {md5_tool} ]; '
        f"then chmod +x {RUN_DIR}/s3b0_run.sh && bash {RUN_DIR}/s3b0_run.sh check; "
        'else echo "STOP md5 mismatch — aborted without running"; exit 2; fi'
    )
    return "\n".join(head) + "\n" + body + DELIM + "\n" + gate + "\n"


def _neutral_tar_filter(ti: tarfile.TarInfo) -> tarfile.TarInfo:
    ti.uid = 0
    ti.gid = 0
    ti.uname = "root"
    ti.gname = "root"
    ti.mtime = NEUTRAL_MTIME
    return ti


def make_code_tgz(out_tgz: Path) -> int:
    errs = verify_repo_pins()
    if errs:
        for e in errs:
            print("STOP", e, file=sys.stderr)
        return 2
    out_tgz.parent.mkdir(parents=True, exist_ok=True)
    with tarfile.open(out_tgz, "w:gz") as tf:
        for rel in sorted(CODE_PINS):
            tf.add(ROOT / rel, arcname=rel, filter=_neutral_tar_filter)
    h = hashlib.sha256(out_tgz.read_bytes()).hexdigest()
    print(f"OK packed {out_tgz.name} ({out_tgz.stat().st_size} B, {len(CODE_PINS)} files) sha256={h}")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--tool", type=Path, default=D / "s3b0_run.sh")
    ap.add_argument("--out", type=Path, default=D / "s3b0_block.txt")
    ap.add_argument("--check", action="store_true", help="exit non-zero if repo pins or s3b0_block.txt are stale")
    ap.add_argument("--make-code-tgz", type=Path, default=None, help="pack 18 clean pinned files into neutral tarball")
    a = ap.parse_args(argv)

    if a.make_code_tgz is not None:
        return make_code_tgz(a.make_code_tgz)

    repo_errs = verify_repo_pins()
    tool_text = a.tool.read_text(encoding="utf-8")
    errs = repo_errs + lint(a.tool, tool_text)
    if errs:
        for e in errs:
            print("STOP", e, file=sys.stderr)
        return 1

    block_text = build_script_and_block(tool_text)
    block_md5 = hashlib.md5(block_text.encode("utf-8")).hexdigest()
    if a.check:
        if not a.out.is_file():
            print(f"STOP missing {a.out}", file=sys.stderr)
            return 1
        cur = a.out.read_text(encoding="utf-8")
        if cur != block_text:
            print(f"STOP stale {a.out} (regenerate without --check)", file=sys.stderr)
            return 1
        print(f"CHECK_OK {a.out.name} md5={block_md5} pins={len(CODE_PINS)}")
        return 0

    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(block_text, encoding="utf-8", newline="\n")
    print(f"WROTE {a.out.name} ({a.out.stat().st_size} B) md5={block_md5} pins={len(CODE_PINS)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
