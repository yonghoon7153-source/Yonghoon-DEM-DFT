#!/usr/bin/env python3
"""Build the de-identified md5-gated paste block & neutral code tarball for the Suyoung 3D unload-section run (ulsec).

    python3 scripts/make_suyoung_3d_ulsec_block.py                     # write ulsec_block.txt
    python3 scripts/make_suyoung_3d_ulsec_block.py --check             # exit 1 if stale or lint/pin/hygiene fails
    python3 scripts/make_suyoung_3d_ulsec_block.py --make-code-tgz P   # pack the 4 run files (uid/gid 0:0, deterministic)

Fail-closed lint: bash shebang on line 1, 0 other bang characters, 0 TAB, 0 CR, final newline,
no heredoc delimiter collision, bash -n syntax pass, and zero private alias/path/IP leaks.  The runner's
code pin table must equal the current repo files, and its producer pins must equal the Wave 1G pin table.
Development data only (grid not converged); the block runs unpack + check and never submits.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import io
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tarfile

SCRIPTS = Path(__file__).resolve().parent
ROOT = SCRIPTS.parent
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import suyoung_3d_wave1g as w1g  # noqa: E402

BLOCK_DIR = ROOT / "docs" / "reviews" / "suyoung_3d_unload_section_20261221"
DEFAULT_RUN_SH = BLOCK_DIR / "ulsec_run.sh"
DEFAULT_BLOCK = BLOCK_DIR / "ulsec_block.txt"
DEFAULT_README = BLOCK_DIR / "README.md"
DELIM = "ULSEC_RUNNER_EOF"
BANG = chr(33)
SHEBANG = "#" + BANG + "/bin/bash"
# Files the run needs, in tarball order: the locked producer (3 files = Wave 1G pin table) + the collect hygiene tool.
CODE_FILES = (
    "suyoung_3d_am_benchmark.py",
    "suyoung_3d_stage4_dev.py",
    "additives.py",
    "suyoung_3d_wave1g.py",
)
PIN_LINE_RE = re.compile(r"^([0-9a-f]{64})  code/scripts/([A-Za-z0-9_.]+)$", re.M)
TAR_MTIME = 1797811200  # 2026-12-21T00:00:00Z — fixed so the code tarball is byte-reproducible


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
    if text.startswith("\ufeff"):
        errs.append(f"{path.name}: BOM found")
    if not text.endswith("\n"):
        errs.append(f"{path.name}: missing final newline")
    if any(DELIM in ln for ln in text.splitlines()):
        errs.append(f"{path.name}: heredoc delimiter collision {DELIM}")
    if "md5sum" in text:
        errs.append(f"{path.name}: 'md5sum' in the runner (the block must hold exactly one md5 gate line)")
    m = w1g._FORBIDDEN_HYGIENE_RE.search(text)
    if m:
        errs.append(f"{path.name}: forbidden alias/path match {m.group(0)!r}")
    bash = shutil.which("bash")
    if bash and not sys.platform.startswith("win"):
        r = subprocess.run([bash, "-n", str(path)], capture_output=True, text=True)
        if r.returncode != 0:
            errs.append(f"{path.name}: bash -n failed: {r.stderr.strip()}")
    return errs


def check_pins(text: str) -> list[str]:
    """Runner pin table == current repo files, and producer pins == the Wave 1G pin table."""
    errs: list[str] = []
    found = PIN_LINE_RE.findall(text)
    names = [fn for _, fn in found]
    if sorted(names) != sorted(CODE_FILES) or len(set(names)) != len(names):
        errs.append(f"runner pin table names {sorted(names)} != {sorted(CODE_FILES)} (each exactly once)")
        return errs
    pins = {fn: sha for sha, fn in found}
    for fn in CODE_FILES:
        fp = SCRIPTS / fn
        if not fp.is_file():
            errs.append(f"missing repo file scripts/{fn}")
            continue
        cur = hashlib.sha256(fp.read_bytes()).hexdigest()
        if pins[fn] != cur:
            errs.append(f"runner pin for {fn} != current repo file")
    for fn, sha in w1g.WAVE1G_PRODUCER_SHA256.items():
        if pins.get(fn) != sha:
            errs.append(f"runner producer pin {fn} != Wave 1G pin table")
    return errs


def lint_readme(path: Path) -> list[str]:
    if not path.is_file():
        return [f"{path.name}: missing"]
    raw = path.read_bytes()
    errs: list[str] = []
    if b"\r" in raw:
        errs.append(f"{path.name}: CR found")
    if raw.startswith(b"\xef\xbb\xbf"):
        errs.append(f"{path.name}: BOM found")
    if not raw.endswith(b"\n"):
        errs.append(f"{path.name}: missing final newline")
    m = w1g._FORBIDDEN_HYGIENE_RE.search(raw.decode("utf-8", errors="replace"))
    if m:
        errs.append(f"{path.name}: forbidden alias/path match")
    return errs


def build_block(run_sh_text: str) -> str:
    md5_run = hashlib.md5(run_sh_text.encode("utf-8")).hexdigest()
    body = run_sh_text.split("\n", 1)[1]
    # The block's folder variable has its own name: a RUN_DIR left in the shell by another paste block
    # (Wave 1G / 1H) is never read, so this block cannot write into another run's folder.
    lines = [
        "set +H",
        "# Suyoung 3D unload-section one-GPU paste block (writes ulsec_run.sh, verifies md5, runs unpack + check only; never submits)",
        'ULSEC_RUN_DIR="${ULSEC_RUN_DIR:-$PWD/ulsec_run_20261221}"',
        'mkdir -p "$ULSEC_RUN_DIR/logs"',
        'printf \'#\\041/bin/bash\\n\' > "$ULSEC_RUN_DIR/ulsec_run.sh"',
        f'cat >> "$ULSEC_RUN_DIR/ulsec_run.sh" <<\'{DELIM}\'',
    ]
    gate = (
        f'if [ "$(md5sum < "$ULSEC_RUN_DIR/ulsec_run.sh" | cut -c1-32)" = {md5_run} ]; '
        'then chmod +x "$ULSEC_RUN_DIR/ulsec_run.sh" && bash "$ULSEC_RUN_DIR/ulsec_run.sh" unpack '
        '&& bash "$ULSEC_RUN_DIR/ulsec_run.sh" check; '
        'else echo "PASTE_CORRUPTED md5 mismatch — nothing executed"; fi'
    )
    return "\n".join(lines) + "\n" + body + DELIM + "\n" + gate + "\n"


def _tar_bytes() -> bytes:
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w", format=tarfile.USTAR_FORMAT) as tf:
        for fn in CODE_FILES:
            data = (SCRIPTS / fn).read_bytes()
            ti = tarfile.TarInfo("scripts/" + fn)
            ti.size = len(data)
            ti.mtime = TAR_MTIME
            ti.mode = 0o644
            ti.type = tarfile.REGTYPE
            ti.uid = 0
            ti.gid = 0
            ti.uname = ""
            ti.gname = ""
            tf.addfile(ti, io.BytesIO(data))
    gz = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=gz, mtime=0, compresslevel=9) as g:
        g.write(buf.getvalue())
    return gz.getvalue()


def make_code_tgz(out_tgz: Path, run_sh: Path = DEFAULT_RUN_SH) -> int:
    pins_ok, _, errs = w1g.verify_producer_pins(SCRIPTS)
    if not pins_ok:
        for e in errs:
            print("FAIL", e, file=sys.stderr)
        return 2
    perrs = check_pins(run_sh.read_text(encoding="utf-8"))
    if perrs:
        for e in perrs:
            print("FAIL", e, file=sys.stderr)
        return 2
    for fn in CODE_FILES:
        if not (SCRIPTS / fn).is_file():
            print(f"FAIL missing {fn}", file=sys.stderr)
            return 2
    data = _tar_bytes()
    out_tgz.parent.mkdir(parents=True, exist_ok=True)
    tmp = out_tgz.with_name(out_tgz.name + ".part")
    tmp.write_bytes(data)
    tmp.replace(out_tgz)
    hyg = w1g.scan_archive_and_tree_hygiene(tgz_path=out_tgz)
    if not hyg["ok"]:
        out_tgz.unlink(missing_ok=True)
        kinds = sorted({":".join(str(v).split(":")[:2]) for v in hyg.get("violations", [])})
        print("FAIL code tarball hygiene:", kinds, file=sys.stderr)
        return 2
    pins = {fn: sha for sha, fn in PIN_LINE_RE.findall(run_sh.read_text(encoding="utf-8"))}
    with tarfile.open(out_tgz, "r:gz") as tf:
        mems = tf.getmembers()
        names = [m.name for m in mems]
        if names != ["scripts/" + fn for fn in CODE_FILES]:
            out_tgz.unlink(missing_ok=True)
            print(f"FAIL member list {names}", file=sys.stderr)
            return 2
        for m in mems:
            fh = tf.extractfile(m)
            body = fh.read() if fh is not None else b""
            neutral = (m.uid, m.gid, m.uname, m.gname) == (0, 0, "", "")
            if not (m.isreg() and neutral and hashlib.sha256(body).hexdigest() == pins[m.name.split("/", 1)[1]]):
                out_tgz.unlink(missing_ok=True)
                print(f"FAIL member check {m.name}", file=sys.stderr)
                return 2
    sha = w1g.sha256_file(out_tgz)
    print(f"PACKED_OK {out_tgz} ({out_tgz.stat().st_size} B) sha256={sha} members={','.join(names)}")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--run-sh", type=Path, default=DEFAULT_RUN_SH)
    ap.add_argument("--out", type=Path, default=DEFAULT_BLOCK)
    ap.add_argument("--readme", type=Path, default=DEFAULT_README)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--make-code-tgz", type=Path, default=None)
    a = ap.parse_args(argv)

    if a.make_code_tgz is not None:
        return make_code_tgz(a.make_code_tgz, a.run_sh)

    run_text = a.run_sh.read_text(encoding="utf-8")
    errs = lint_script(a.run_sh, run_text) + check_pins(run_text) + lint_readme(a.readme)
    if errs:
        for e in errs:
            print("FAIL", e)
        return 1

    block = build_block(run_text)
    if BANG in block or "\t" in block or "\r" in block or not block.startswith("set +H\n"):
        print("FAIL block lint failed")
        return 1
    if sum(1 for ln in block.splitlines() if "md5sum" in ln) != 1:
        print("FAIL block must hold exactly one md5 gate line")
        return 1
    m = w1g._FORBIDDEN_HYGIENE_RE.search(block)
    if m:
        print(f"FAIL block hygiene match: {m.group(0)!r}")
        return 1

    if a.check:
        cur = a.out.read_text(encoding="utf-8") if a.out.exists() else None
        if cur == block:
            print(f"SYNC_OK {a.out.name} md5_run={hashlib.md5(run_text.encode()).hexdigest()} "
                  f"md5_block={hashlib.md5(block.encode()).hexdigest()}")
            return 0
        print(f"STALE {a.out.name} — run: python3 scripts/make_suyoung_3d_ulsec_block.py")
        return 1

    w1g.write_text_atomic(a.out, block)
    raw = a.out.read_bytes()
    print(f"WROTE_OK {a.out.name} lines={block.count(chr(10))} bytes={len(raw)} "
          f"md5={hashlib.md5(raw).hexdigest()} sha256={hashlib.sha256(raw).hexdigest()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
