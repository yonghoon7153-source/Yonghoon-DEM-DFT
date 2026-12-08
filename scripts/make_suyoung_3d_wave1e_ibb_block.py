#!/usr/bin/env python3
"""Build the md5-gated ibb paste block for Suyoung 3D Wave 1E (house DEM1 make_block.sh style).

    python3 scripts/make_suyoung_3d_wave1e_ibb_block.py            # write docs/data/suyoung_3d_wave1e_ibb_20261208/w1e_ibb_block.txt
    python3 scripts/make_suyoung_3d_wave1e_ibb_block.py --check    # exit 1 if the committed block is stale

The block, pasted into the ibb login shell:
  set +H  ->  mkdir run dir  ->  printf the job script's shebang (octal, so the block has no literal bang)
  ->  heredoc the rest of run_wave1e_ibb.sh  ->  heredoc w1e_ibb.sh  ->  one md5 gate line that runs
  `w1e_ibb.sh check` only when both files are byte-identical to these sources.  The block never submits;
  submission is the separate `w1e_ibb.sh start` line (pre-submit checks run again there).

Lint (fail-closed, nothing written on failure): the job script's first line is the bash shebang; no other
bang character anywhere (interactive history expansion), no tab, no CR, ends with a newline, no line that
contains a heredoc delimiter, `bash -n` passes.
"""
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent
D = ROOT / "docs" / "data" / "suyoung_3d_wave1e_ibb_20261208"
RUN_DIR = "~/suyoung3d_w1e_20261208"
DELIMS = ("W1E_RUN_EOF", "W1E_TOOL_EOF")
BANG = chr(33)
SHEBANG = "#" + BANG + "/bin/bash"


def lint(path: Path, text: str, *, shebang: bool) -> list[str]:
    errs = []
    body = text
    if shebang:
        first, _, body = text.partition("\n")
        if first != SHEBANG:
            errs.append(f"{path.name}: first line must be the bash shebang")
    if BANG in body:
        n = body.count(BANG)
        errs.append(f"{path.name}: {n} bang character(s) (history expansion when pasted)")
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
    if bash:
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
        "# 수영 3D Wave 1E · ibb 붙여넣기 블록 — 파일 둘을 쓰고 md5 가 맞을 때만 사전 점검 (제출 안 함 · 제출 = start 줄 따로)",
        f"mkdir -p {RUN_DIR}/logs",
        f"printf '#\\041/bin/bash\\n' > {RUN_DIR}/run_wave1e_ibb.sh",
        f"cat >> {RUN_DIR}/run_wave1e_ibb.sh <<'{DELIMS[0]}'",
    ]
    gate = (
        f'if [ "$(md5sum < {RUN_DIR}/run_wave1e_ibb.sh | cut -c1-32)" = {md5_job} ] && '
        f'[ "$(md5sum < {RUN_DIR}/w1e_ibb.sh | cut -c1-32)" = {md5_tool} ]; '
        f"then bash {RUN_DIR}/w1e_ibb.sh check; "
        'else echo "⛔ 붙여넣기가 깨짐 (md5 다름) — 아무것도 안 함"; fi'
    )
    return ("\n".join(head) + "\n" + job_body + DELIMS[0] + "\n"
            + f"cat > {RUN_DIR}/w1e_ibb.sh <<'{DELIMS[1]}'\n" + tool_text + DELIMS[1] + "\n"
            + gate + "\n")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--job", type=Path, default=D / "run_wave1e_ibb.sh")
    ap.add_argument("--tool", type=Path, default=D / "w1e_ibb.sh")
    ap.add_argument("--out", type=Path, default=D / "w1e_ibb_block.txt")
    ap.add_argument("--check", action="store_true", help="compare with --out instead of writing it")
    a = ap.parse_args(argv)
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
            print(f"✅ {a.out.name} in sync (md5 job {hashlib.md5(job_text.encode()).hexdigest()} · "
                  f"tool {hashlib.md5(tool_text.encode()).hexdigest()})")
            return 0
        print(f"⛔ {a.out.name} is stale — run: python3 scripts/make_suyoung_3d_wave1e_ibb_block.py")
        return 1
    a.out.write_text(block, encoding="utf-8")
    longest = max(len(ln) for ln in block.splitlines())
    print(f"✅ {a.out} · {block.count(chr(10))} lines · {len(block.encode('utf-8'))} bytes · longest line {longest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
