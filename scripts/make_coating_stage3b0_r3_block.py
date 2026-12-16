#!/usr/bin/env python3
"""Build the md5-gated paste block and the neutral code bundle for the coating Stage 3B-0 r3 runner
(DEVELOPMENT_DATA_ONLY; launch = first author only, after the r2 HOLD seal).

    python3 scripts/make_coating_stage3b0_r3_block.py                    # refresh runner pins, write the block
    python3 scripts/make_coating_stage3b0_r3_block.py --check            # exit 1 if pins or block are stale
    python3 scripts/make_coating_stage3b0_r3_block.py --make-code-tgz P  # pack the pinned runtime files

The runner pins = the r3 driver (sha256 of the repo file at generation time) + its frozen runtime files (C-0's 15,
the C-0 driver, the s404 geometry record) + the two replay references (r2 R7 / C-0 R8 receipts, tool v2 R3T-P201: the
deployed copy and the repository give the same replay record).  Tests are not shipped.  Neutral archive metadata (uid 0, gid 0, empty
owner names, fixed mtime) and a fixed gzip header time, so the same files give the same bytes (SELF-239).
Never launches jobs or connects anywhere.  Hygiene: generic patterns only here; real names stay outside the repository.
"""
from __future__ import annotations

import argparse
import hashlib
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import coating_mpm_stage3b0_r3 as drv  # noqa: E402

KIT = ROOT / "docs" / "reviews" / "coating_stage3b0_r3_run_20261216"
RUNNER = KIT / "r3_run.sh"
BLOCK = KIT / "r3_block.txt"
TARGET_DIR = "~/coating_r3_20261216"
RUNNER_NAME = "r3_run.sh"
DELIM = "S3R3_RUN_EOF"
BANG = chr(33)
SHEBANG = "#" + BANG + "/bin/bash"
NEUTRAL_MTIME = drv.NEUTRAL_MTIME
_GENERIC_ENV_READ = re.compile(r"\$\{?(?:RUN_DIR|OUT_DIR|CODE_ROOT|PY_VENV|C0D_[A-Z_]+)\b")
_DRIVER_NOT_ISOLATED = re.compile(r'"\$\{?PY\}?" +"\$\{?DRIVER\}?"')
_PIN_BLOCK = re.compile(r'(PINNED_SHA256="\n)(.*?)(\n")', re.S)


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _code_pins() -> dict[str, str]:
    pins = {drv.DRIVER_REL: _sha(ROOT / drv.DRIVER_REL)}
    pins.update(drv.FROZEN_PINS)
    pins.update({rel: sha for rel, sha in drv.REPLAY_REFS.values()})
    return pins


CODE_PINS = _code_pins()


def render_pins(pins: dict[str, str]) -> str:
    return "\n".join(f"{h}  {rel}" for rel, h in pins.items())


def refresh_runner_pins(text: str) -> str:
    m = _PIN_BLOCK.search(text)
    if m is None:
        raise ValueError("PINNED_SHA256 block not found in the runner")
    return text[: m.start(2)] + render_pins(CODE_PINS) + text[m.end(2):]


def verify_repo_pins() -> list[str]:
    errs: list[str] = []
    for rel, want in CODE_PINS.items():
        fp = ROOT / rel
        if not fp.is_file():
            errs.append(f"missing repo file: {rel}")
            continue
        raw = fp.read_bytes()
        if hashlib.sha256(raw).hexdigest() != want:
            errs.append(f"sha256 mismatch on {rel}")
        if b"\r" in raw:
            errs.append(f"CR line ending in pinned file: {rel}")
    _ok, frozen_errs = drv.verify_frozen_pins(ROOT)
    errs.extend(frozen_errs)
    return errs


def lint(text: str) -> list[str]:
    errs: list[str] = []
    first, _, body = text.partition("\n")
    if first != SHEBANG:
        errs.append("runner: first line must be the bash shebang")
    if BANG in body:
        errs.append(f"runner: {body.count(BANG)} bang character(s) in body")
    if "\t" in text:
        errs.append("runner: tab character")
    if "\r" in text:
        errs.append("runner: CR line ending")
    if not text.endswith("\n"):
        errs.append("runner: missing final newline")
    if any(DELIM in ln for ln in text.splitlines()):
        errs.append(f"runner: contains the heredoc delimiter {DELIM}")
    if _GENERIC_ENV_READ.search(text):
        errs.append("runner: reads a generic or another stage's variable (RUN_DIR / OUT_DIR / CODE_ROOT / PY_VENV / C0D_*)")
    if _DRIVER_NOT_ISOLATED.search(text):
        errs.append("runner: the driver must run in isolated mode (\"$PY\" -I \"$DRIVER\")")
    for rel, want in CODE_PINS.items():
        if f"{want}  {rel}" not in text:
            errs.append(f"runner: missing or stale sha256 pin for {rel}")
    hy = drv.hygiene_scan_text(text, identity={"tokens": [], "paths": []}, deny_tokens=[])
    if not hy["pass"]:
        errs.append(f"runner: hygiene hits {hy['hits']}")
    bash = shutil.which("bash")
    if bash and not sys.platform.startswith("win"):
        r = subprocess.run([bash, "-n", "-c", text], capture_output=True, text=True)
        if r.returncode:
            errs.append("runner: bash -n failed")
    return errs


def build_block(runner_text: str) -> str:
    md5 = hashlib.md5(runner_text.encode("utf-8")).hexdigest()
    body = runner_text.split("\n", 1)[1]
    head = [
        "set +H",
        "# 코팅 3B-0 r3 실행기 설치 + 점검 (발사 안 함 · DEVELOPMENT_DATA_ONLY · 발사 = 1저자 승인 · r2 HOLD 봉인 뒤)",
        f"# 먼저 코드 묶음 r3_code.tgz 를 {TARGET_DIR}/code 에 푼다 (README 3 절)",
        "# 사용법: S3R3_PY=<venv_python> bash ~/r3_block.txt",
        f"mkdir -p {TARGET_DIR}",
        f"printf '#\\041/bin/bash\\n' > {TARGET_DIR}/{RUNNER_NAME}",
        f"cat >> {TARGET_DIR}/{RUNNER_NAME} <<'{DELIM}'",
    ]
    gate = (
        f'if [ "$(md5sum < {TARGET_DIR}/{RUNNER_NAME} | cut -c1-32)" = {md5} ]; '
        f"then chmod +x {TARGET_DIR}/{RUNNER_NAME} && bash {TARGET_DIR}/{RUNNER_NAME} check; "
        'else echo "STOP md5 mismatch - aborted without running"; exit 2; fi'
    )
    return "\n".join(head) + "\n" + body + DELIM + "\n" + gate + "\n"


def make_code_tgz(out_tgz: Path) -> int:
    errs = verify_repo_pins()
    if errs:
        for e in errs:
            print("STOP", e, file=sys.stderr)
        return 2
    out_tgz.parent.mkdir(parents=True, exist_ok=True)
    drv.write_neutral_tgz(out_tgz, ROOT, sorted(CODE_PINS))
    print(f"OK packed {out_tgz.name} ({out_tgz.stat().st_size} B, {len(CODE_PINS)} files) sha256={_sha(out_tgz)}")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="r3 runner: paste block and code bundle builder")
    ap.add_argument("--check", action="store_true", help="exit 1 if the runner pins or the block are stale")
    ap.add_argument("--make-code-tgz", type=Path, default=None, help="pack the pinned runtime files into a neutral tarball")
    a = ap.parse_args(argv)

    if a.make_code_tgz is not None:
        return make_code_tgz(a.make_code_tgz)

    repo_errs = verify_repo_pins()
    runner_text = RUNNER.read_text(encoding="utf-8")
    if a.check:
        errs = repo_errs + lint(runner_text)
        if not BLOCK.is_file() or BLOCK.read_text(encoding="utf-8") != build_block(runner_text):
            errs.append("block: stale (regenerate without --check)")
        if errs:
            for e in errs:
                print("STOP", e, file=sys.stderr)
            return 1
        print(f"CHECK_OK {BLOCK.name} md5={hashlib.md5(runner_text.encode('utf-8')).hexdigest()} pins={len(CODE_PINS)}")
        return 0

    if repo_errs:
        for e in repo_errs:
            print("STOP", e, file=sys.stderr)
        return 1
    new_runner = refresh_runner_pins(runner_text)
    errs = lint(new_runner)
    if errs:
        for e in errs:
            print("STOP", e, file=sys.stderr)
        return 1
    if new_runner != runner_text:
        RUNNER.write_text(new_runner, encoding="utf-8", newline="\n")
    block = build_block(new_runner)
    BLOCK.write_text(block, encoding="utf-8", newline="\n")
    print(f"WROTE {RUNNER.name} pins={len(CODE_PINS)} and {BLOCK.name} ({BLOCK.stat().st_size} B) "
          f"runner_md5={hashlib.md5(new_runner.encode('utf-8')).hexdigest()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
