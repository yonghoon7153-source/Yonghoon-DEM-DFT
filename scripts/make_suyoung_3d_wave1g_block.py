#!/usr/bin/env python3
"""Build the de-identified md5-gated paste block & neutral code tarball for Suyoung 3D Wave 1G (v2.2).

    python3 scripts/make_suyoung_3d_wave1g_block.py                     # write w1g_block.txt
    python3 scripts/make_suyoung_3d_wave1g_block.py --check             # exit 1 if stale or lint/hygiene fails
    python3 scripts/make_suyoung_3d_wave1g_block.py --make-code-tgz P   # pack locked producer + wave1g tool (uid/gid 0:0)

Fail-closed lint: bash shebang on line 1, 0 other bang characters, 0 TAB, 0 CR, final newline,
no heredoc delimiter collision, bash -n syntax pass, and zero private alias/path/IP leaks.
"""
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile

SCRIPTS = Path(__file__).resolve().parent
ROOT = SCRIPTS.parent
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import suyoung_3d_wave1g as w1g  # noqa: E402

BLOCK_DIR = ROOT / "docs" / "reviews" / "suyoung_3d_wave1g_10c12c_conv_20261211"
DEFAULT_RUN_SH = BLOCK_DIR / "w1g_run.sh"
DEFAULT_BLOCK = BLOCK_DIR / "w1g_block.txt"
DELIM = "W1G_RUNNER_EOF"
BANG = chr(33)
SHEBANG = "#" + BANG + "/bin/bash"

CODE_FILES_EXTRA = (
    "suyoung_3d_wave1g.py",
)


def lint_script(path: Path, text: str) -> list[str]:
    errs: list[str] = []
    first, _, body = text.partition("\n")
    if first != SHEBANG:
        errs.append(f"{path.name}: first line must be bash shebang")
    if BANG in body:
        errs.append(f"{path.name}: {body.count(BANG)} bang character(s) in body")
    if "\t" in text:
        errs.append(f"{path.name}: tab character found")
    if "\r" in text:
        errs.append(f"{path.name}: CR found")
    if not text.endswith("\n"):
        errs.append(f"{path.name}: missing final newline")
    if any(DELIM in ln for ln in text.splitlines()):
        errs.append(f"{path.name}: heredoc delimiter collision {DELIM}")
    m = w1g._FORBIDDEN_HYGIENE_RE.search(text)
    if m:
        errs.append(f"{path.name}: forbidden alias/path match {m.group(0)!r}")
    bash = shutil.which("bash")
    if bash and not sys.platform.startswith("win"):
        r = subprocess.run([bash, "-n", str(path)], capture_output=True, text=True)
        if r.returncode != 0:
            errs.append(f"{path.name}: bash -n failed: {r.stderr.strip()}")
    return errs


def build_block(run_sh_text: str) -> str:
    md5_run = hashlib.md5(run_sh_text.encode("utf-8")).hexdigest()
    body = run_sh_text.split("\n", 1)[1]
    lines = [
        "set +H",
        "# Suyoung 3D Wave 1G host-agnostic paste block (writes w1g_run.sh, verifies md5, runs check only)",
        'RUN_DIR="${RUN_DIR:-$PWD/wave1g_run_20261211}"',
        'mkdir -p "$RUN_DIR/logs"',
        'printf \'#\\041/bin/bash\\n\' > "$RUN_DIR/w1g_run.sh"',
        f'cat >> "$RUN_DIR/w1g_run.sh" <<\'{DELIM}\'',
    ]
    gate = (
        f'if [ "$(md5sum < "$RUN_DIR/w1g_run.sh" | cut -c1-32)" = {md5_run} ]; '
        'then chmod +x "$RUN_DIR/w1g_run.sh" && RUN_DIR="$RUN_DIR" bash "$RUN_DIR/w1g_run.sh" check; '
        'else echo "PASTE_CORRUPTED md5 mismatch — nothing executed"; fi'
    )
    return "\n".join(lines) + "\n" + body + DELIM + "\n" + gate + "\n"


def _neutral_tar(ti: tarfile.TarInfo) -> tarfile.TarInfo:
    ti.uid = 0
    ti.gid = 0
    ti.uname = ""
    ti.gname = ""
    return ti


def make_code_tgz(out_tgz: Path) -> int:
    pins_ok, _, errs = w1g.verify_producer_pins(SCRIPTS)
    if not pins_ok:
        for e in errs:
            print("FAIL", e, file=sys.stderr)
        return 2
    out_tgz.parent.mkdir(parents=True, exist_ok=True)
    with tarfile.open(out_tgz, "w:gz") as tf:
        for fn in list(w1g.WAVE1G_PRODUCER_SHA256.keys()) + list(CODE_FILES_EXTRA):
            fp = SCRIPTS / fn
            if not fp.is_file():
                print(f"FAIL missing {fn}", file=sys.stderr)
                return 2
            tf.add(fp, arcname=f"scripts/{fn}", filter=_neutral_tar)
    hyg = w1g.scan_archive_and_tree_hygiene(tgz_path=out_tgz)
    if not hyg["ok"]:
        out_tgz.unlink(missing_ok=True)
        print("FAIL code tarball hygiene:", hyg["violations"], file=sys.stderr)
        return 2
    sha = w1g.sha256_file(out_tgz)
    print(f"PACKED_OK {out_tgz} ({out_tgz.stat().st_size} B) sha256={sha}")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--run-sh", type=Path, default=DEFAULT_RUN_SH)
    ap.add_argument("--out", type=Path, default=DEFAULT_BLOCK)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--make-code-tgz", type=Path, default=None)
    a = ap.parse_args(argv)

    if a.make_code_tgz is not None:
        return make_code_tgz(a.make_code_tgz)

    run_text = a.run_sh.read_text(encoding="utf-8")
    errs = lint_script(a.run_sh, run_text)
    if errs:
        for e in errs:
            print("FAIL", e)
        return 1

    block = build_block(run_text)
    if BANG in block or "\t" in block or "\r" in block or not block.startswith("set +H\n"):
        print("FAIL block lint failed")
        return 1
    m = w1g._FORBIDDEN_HYGIENE_RE.search(block)
    if m:
        print(f"FAIL block hygiene match: {m.group(0)!r}")
        return 1

    if a.check:
        cur = a.out.read_text(encoding="utf-8") if a.out.exists() else None
        if cur == block:
            print(f"SYNC_OK {a.out.name} md5_run={hashlib.md5(run_text.encode()).hexdigest()}")
            return 0
        print(f"STALE {a.out.name} — run: python3 scripts/make_suyoung_3d_wave1g_block.py")
        return 1

    w1g.write_text_atomic(a.out, block)
    raw = a.out.read_bytes()
    print(f"WROTE_OK {a.out} lines={block.count(chr(10))} bytes={len(raw)} md5={hashlib.md5(raw).hexdigest()} sha256={hashlib.sha256(raw).hexdigest()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
