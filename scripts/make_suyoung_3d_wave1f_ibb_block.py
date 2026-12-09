#!/usr/bin/env python3
"""Build the md5-gated ibb paste block for Suyoung 3D Wave 1F (house DEM1 / Wave 1E style, RTX 3090 x 3 LPT).

    python3 scripts/make_suyoung_3d_wave1f_ibb_block.py                     # write w1f_ibb_block.txt
    python3 scripts/make_suyoung_3d_wave1f_ibb_block.py --check             # exit 1 if stale
    python3 scripts/make_suyoung_3d_wave1f_ibb_block.py --make-code-tgz P   # pack locked 3-file producer tarball

Lint (fail-closed): job first line is bash shebang; 0 other bang characters, 0 TAB, 0 CR, final newline,
no heredoc delimiter collision, and bash -n passes. Never submits jobs.
"""
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
D = ROOT / "docs" / "reviews" / "suyoung_3d_wave1f_m3_qual_20261209"
RUN_DIR = "~/suyoung3d_w1f_20261209"
DELIMS = ("W1F_RUN_EOF", "W1F_TOOL_EOF")
BANG = chr(33)
SHEBANG = "#" + BANG + "/bin/bash"

PRODUCER_PINS = {
    "suyoung_3d_am_benchmark.py": "76d0cf3a794732de3f2e462abf5de375d2b1dffe00398b3cb883fcb662c553de",
    "suyoung_3d_stage4_dev.py": "3556aa8f3ecc807a261fa2ca0f22aacd27c9a0998045e73ae8001a85bbe03f22",
    "additives.py": "e22782501ddb0d2bd5ac8cce381c48ff3b0c1bbb570489f4f6345612dc79d84a",
}


def lint(path: Path, text: str, *, shebang: bool) -> list[str]:
    errs = []
    body = text
    if shebang:
        first, _, body = text.partition("\n")
        if first != SHEBANG:
            errs.append(f"{path.name}: first line must be the bash shebang")
    if BANG in body:
        errs.append(f"{path.name}: {body.count(BANG)} bang character(s) (history expansion when pasted)")
    if "\t" in text:
        errs.append(f"{path.name}: tab character")
    if "\r" in text:
        errs.append(f"{path.name}: CR (Windows line ending)")
    if not text.endswith("\n"):
        errs.append(f"{path.name}: no final newline")
    for d in DELIMS:
        if any(d in ln for ln in text.splitlines()):
            errs.append(f"{path.name}: contains heredoc delimiter {d}")
    bash = shutil.which("bash")
    if bash and not sys.platform.startswith("win"):
        r = subprocess.run([bash, "-n", str(path)], capture_output=True, text=True)
        if r.returncode:
            errs.append(f"{path.name}: bash -n failed: {r.stderr.strip()}")
    return errs


def build(job_text: str, tool_text: str) -> str:
    md5_job = hashlib.md5(job_text.encode("utf-8")).hexdigest()
    md5_tool = hashlib.md5(tool_text.encode("utf-8")).hexdigest()
    job_body = job_text.split("\n", 1)[1]
    head = [
        "set +H",
        "# 수영 3D Wave 1F · ibb 붙여넣기 블록 — 파일 둘을 쓰고 md5 가 맞을 때만 사전 점검 (제출 안 함 · 제출 = start 줄 따로)",
        f"mkdir -p {RUN_DIR}/logs",
        f"printf '#\\041/bin/bash\\n' > {RUN_DIR}/run_wave1f_ibb.sh",
        f"cat >> {RUN_DIR}/run_wave1f_ibb.sh <<'{DELIMS[0]}'",
    ]
    gate = (
        f'if [ "$(md5sum < {RUN_DIR}/run_wave1f_ibb.sh | cut -c1-32)" = {md5_job} ] && '
        f'[ "$(md5sum < {RUN_DIR}/w1f_ibb.sh | cut -c1-32)" = {md5_tool} ]; '
        f"then bash {RUN_DIR}/w1f_ibb.sh check; "
        'else echo "⛔ 붙여넣기가 깨짐 (md5 다름) — 아무것도 안 함"; fi'
    )
    return (
        "\n".join(head) + "\n" + job_body + DELIMS[0] + "\n"
        + f"cat > {RUN_DIR}/w1f_ibb.sh <<'{DELIMS[1]}'\n" + tool_text + DELIMS[1] + "\n"
        + gate + "\n"
    )


def make_code_tgz(out_tgz: Path) -> int:
    for fn, want in PRODUCER_PINS.items():
        fp = SCRIPTS / fn
        got = hashlib.sha256(fp.read_bytes()).hexdigest()
        if got != want:
            print(f"⛔ producer sha256 mismatch on {fn}: {got} != {want}", file=sys.stderr)
            return 2
    out_tgz.parent.mkdir(parents=True, exist_ok=True)
    with tarfile.open(out_tgz, "w:gz") as tf:
        for fn in PRODUCER_PINS:
            tf.add(SCRIPTS / fn, arcname=f"code/scripts/{fn}")
    h = hashlib.sha256(out_tgz.read_bytes()).hexdigest()
    print(f"✅ packed {out_tgz} ({out_tgz.stat().st_size} B) sha256={h}")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--job", type=Path, default=D / "run_wave1f_ibb.sh")
    ap.add_argument("--tool", type=Path, default=D / "w1f_ibb.sh")
    ap.add_argument("--out", type=Path, default=D / "w1f_ibb_block.txt")
    ap.add_argument("--check", action="store_true", help="compare with --out instead of writing it")
    ap.add_argument("--make-code-tgz", type=Path, default=None, help="pack locked 3-file producer tarball w1f_code_76d0cf3a7.tgz")
    a = ap.parse_args(argv)

    if a.make_code_tgz is not None:
        return make_code_tgz(a.make_code_tgz)

    job_text = a.job.read_text(encoding="utf-8")
    tool_text = a.tool.read_text(encoding="utf-8")
    errs = lint(a.job, job_text, shebang=True) + lint(a.tool, tool_text, shebang=False)
    if errs:
        for e in errs:
            print("⛔", e)
        return 1
    block = build(job_text, tool_text)
    if BANG in block or "\t" in block or "\r" in block or not block.startswith("set +H\n"):
        print("⛔ block lint failed")
        return 1
    if a.check:
        cur = a.out.read_text(encoding="utf-8") if a.out.exists() else None
        if cur == block:
            print(
                f"✅ {a.out.name} in sync (md5 job {hashlib.md5(job_text.encode()).hexdigest()} · "
                f"tool {hashlib.md5(tool_text.encode()).hexdigest()})"
            )
            return 0
        print(f"⛔ {a.out.name} is stale — run: python3 scripts/make_suyoung_3d_wave1f_ibb_block.py")
        return 1
    a.out.write_text(block, encoding="utf-8", newline="\n")
    raw = a.out.read_bytes()
    print(
        f"✅ {a.out} · {block.count(chr(10))} lines · {len(raw)} bytes · "
        f"md5 {hashlib.md5(raw).hexdigest()} · sha256 {hashlib.sha256(raw).hexdigest()}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
