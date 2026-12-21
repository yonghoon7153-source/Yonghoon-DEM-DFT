#!/usr/bin/env python3
"""Build the md5-gated paste block & the code bundle for the Suyoung 3D unload-section CPU section run.

    python3 -B scripts/make_suyoung_3d_ulsec_section_block.py                     # write section_block.txt
    python3 -B scripts/make_suyoung_3d_ulsec_section_block.py --check             # CHECK_OK, or exit 1 (stale / lint)
    python3 -B scripts/make_suyoung_3d_ulsec_section_block.py --make-code-tgz P   # write section_code.tgz to P

The CPU job runs the section tool (scripts/suyoung_3d_unload_section.py) once with --no-render on the state file
of the finished GPU job (receipt + state already in the server run folder out_ulsec/).  Development data only
(grid not converged); not a physics verdict.  The block writes section_run.sh into the existing run folder, checks
its md5, writes the md5 stamp that check compares, and runs unpack + check only; it never submits.

Fail-closed lint (runner): bash shebang on line 1, 0 other bang characters, 0 TAB, 0 CR, no BOM, final newline,
no heredoc delimiter collision, no md5 gate word, bash -n, zero private alias/path/IP matches.  Pins: the runner
pin table = 4 producer files (= the GPU runner pins = Wave 1G pin table for the 3 producers) + the section tool, each
equal to the current repo file; input pins (receipt sha256, state bytes / sha256, expected cells) equal the return
record of the GPU job; the bundle sha256 pin equals the byte-reproducible bundle built here (one member, neutral
owner, fixed mtime, gzip with stored deflate blocks so the bytes do not depend on the zlib version).
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import tarfile
import zlib

SCRIPTS = Path(__file__).resolve().parent
ROOT = SCRIPTS.parent
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import suyoung_3d_wave1g as w1g  # noqa: E402

BLOCK_DIR = ROOT / "docs" / "reviews" / "suyoung_3d_unload_section_20261221"
DEFAULT_RUN_SH = BLOCK_DIR / "section_run.sh"
DEFAULT_BLOCK = BLOCK_DIR / "section_block.txt"
DEFAULT_GUIDE = BLOCK_DIR / "SECTION_RUN.md"
GPU_RUN_SH = BLOCK_DIR / "ulsec_run.sh"
RET_DIR = ROOT / "docs" / "data" / "suyoung_3d_unload_section_20261221" / "return_434737"
DELIM = "SECTION_RUNNER_EOF"
BANG = chr(33)
SHEBANG = "#" + BANG + "/bin/bash"
ARM = "ulsec_m3_mu25_v0025_8c_s101"
TOOL_FILE = "suyoung_3d_unload_section.py"
PRODUCER_FILES = (
    "suyoung_3d_am_benchmark.py",
    "suyoung_3d_stage4_dev.py",
    "additives.py",
    "suyoung_3d_wave1g.py",
)
TGZ_MEMBER = "scripts/" + TOOL_FILE
TAR_MTIME = 1797811200  # 2026-12-21T00:00:00Z — fixed so the bundle is byte-reproducible
# Input pins = the finished GPU job (return record docs/data/.../return_434737).
RECEIPT_SHA256 = "cc95c9ea2161635197a40138e5ff63f7a1b7f033d2e31aeaf5db69732ade60df"
STATE_BYTES = 267066228
STATE_SHA256 = "546de3e90c48b55d14f7f7aff3b34e921b7e4e5a974be9c747e6e2bb67005b57"
EXPECT_CELLS = 8
# Fixed job shape lines that must appear exactly once in the runner.
JOB_SHAPE_LINES = (
    'SLURM_PARTITION="cpu"',
    'SLURM_QOS="cpu-60"',
    "QOS_CPU_MAX=60",
    "CPUS_PER_TASK=2",
    'MEM_LIMIT="8G"',
    'TIME_LIMIT="01:00:00"',
)
GPU_PY_LINE = 'GPU_PY="$HOME/gpu-venv/bin/python"'  # SELF-237: every GPU_PY assignment (runner + job) is this line
PIN_LINE_RE = re.compile(r"^([0-9a-f]{64})  code/scripts/([A-Za-z0-9_.]+)$", re.M)
TGZ_PIN_RE = re.compile(r'^SECTION_TGZ_SHA256="([0-9a-f]{64})"$', re.M)


def _sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _md5(b: bytes) -> str:
    return hashlib.md5(b).hexdigest()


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
    for ln in JOB_SHAPE_LINES:
        if text.splitlines().count(ln) != 1:
            errs.append(f"{path.name}: fixed job shape line must appear exactly once: {ln}")
    gpy = [ln for ln in text.splitlines() if ln.lstrip().startswith("GPU_PY=")]
    if not gpy or any(ln.strip() != GPU_PY_LINE for ln in gpy):
        errs.append(f"{path.name}: every GPU_PY assignment must be the fixed line {GPU_PY_LINE}")
    bash = shutil.which("bash")
    if bash and not sys.platform.startswith("win"):
        r = subprocess.run([bash, "-n", str(path)], capture_output=True, text=True)
        if r.returncode != 0:
            errs.append(f"{path.name}: bash -n failed: {r.stderr.strip()}")
    return errs


def check_pins(text: str) -> list[str]:
    """Runner pin table == 4 producer files + the section tool, each == the current repo file; producer pins ==
    the GPU runner pins == the Wave 1G pin table."""
    errs: list[str] = []
    found = PIN_LINE_RE.findall(text)
    names = [fn for _, fn in found]
    want = sorted(PRODUCER_FILES + (TOOL_FILE,))
    if sorted(names) != want or len(set(names)) != len(names):
        errs.append(f"runner pin table names {sorted(names)} != {want} (each exactly once)")
        return errs
    pins = {fn: sha for sha, fn in found}
    for fn in want:
        fp = SCRIPTS / fn
        if not fp.is_file():
            errs.append(f"missing repo file scripts/{fn}")
            continue
        if pins[fn] != _sha(fp.read_bytes()):
            errs.append(f"runner pin for {fn} != current repo file")
    for fn, sha in w1g.WAVE1G_PRODUCER_SHA256.items():
        if pins.get(fn) != sha:
            errs.append(f"runner producer pin {fn} != Wave 1G pin table")
    if GPU_RUN_SH.is_file():
        gpu = {fn: sha for sha, fn in PIN_LINE_RE.findall(GPU_RUN_SH.read_text(encoding="utf-8"))}
        if {fn: pins[fn] for fn in PRODUCER_FILES} != gpu:
            errs.append("runner producer pins != the GPU runner (ulsec_run.sh) pins")
    else:
        errs.append("GPU runner ulsec_run.sh missing (producer pins cannot be compared)")
    return errs


def check_input_pins(text: str) -> list[str]:
    """Input pin lines (exactly once each) == constants == the return record of the finished GPU job."""
    errs: list[str] = []
    lines = text.splitlines()
    for ln in (f'RECEIPT_SHA256="{RECEIPT_SHA256}"', f'STATE_BYTES="{STATE_BYTES}"',
               f'STATE_SHA256="{STATE_SHA256}"', f'EXPECT_CELLS="{EXPECT_CELLS}"'):
        if lines.count(ln) != 1:
            errs.append(f"runner input pin line must appear exactly once: {ln}")
    rp = RET_DIR / "out_ulsec" / (ARM + ".json")
    sp = RET_DIR / "state_npz_record.txt"
    if not (rp.is_file() and sp.is_file()):
        errs.append("return record (receipt / state_npz_record.txt) missing — input pins cannot be cross-checked")
        return errs
    rb = rp.read_bytes()
    if _sha(rb) != RECEIPT_SHA256:
        errs.append("return record receipt sha256 != RECEIPT_SHA256")
    try:
        rec = json.loads(rb.decode("utf-8"))
    except Exception:
        errs.append("return record receipt is not JSON")
        return errs
    if rec.get("state_npz_sha256") != STATE_SHA256:
        errs.append("receipt state_npz_sha256 != STATE_SHA256")
    if rec.get("cells_per_d_se") != EXPECT_CELLS:
        errs.append("receipt cells_per_d_se != EXPECT_CELLS")
    if rec.get("name") != ARM:
        errs.append("receipt name != ARM")
    for k in ("physics_result", "stage3_go", "three_dimensional_go"):
        if rec.get(k) is not False:
            errs.append(f"receipt {k} is not false")
    srec = dict(ln.split("=", 1) for ln in sp.read_text(encoding="utf-8").splitlines() if "=" in ln)
    if srec.get("npz_bytes") != str(STATE_BYTES):
        errs.append("state_npz_record npz_bytes != STATE_BYTES")
    if srec.get("npz_sha256") != STATE_SHA256:
        errs.append("state_npz_record npz_sha256 != STATE_SHA256")
    return errs


def tgz_sha256_pin(text: str) -> str:
    """The bundle sha256 pinned in the runner (exactly one SECTION_TGZ_SHA256 line)."""
    found = TGZ_PIN_RE.findall(text)
    if len(found) != 1:
        raise ValueError(f"runner must hold exactly one SECTION_TGZ_SHA256 line (found {len(found)})")
    return found[0]


def _gzip_stored(data: bytes) -> bytes:
    """gzip member with stored (uncompressed) deflate blocks: header mtime 0, no name, OS 255 — the bytes depend only
    on the input, never on the zlib version."""
    out = bytearray(b"\x1f\x8b\x08\x00\x00\x00\x00\x00\x00\xff")
    n = len(data)
    if n == 0:
        out += b"\x01\x00\x00\xff\xff"
    pos = 0
    while pos < n:
        chunk = data[pos:pos + 65535]
        pos += len(chunk)
        out += bytes([1 if pos >= n else 0]) + struct.pack("<HH", len(chunk), len(chunk) ^ 0xFFFF) + chunk
    out += struct.pack("<II", zlib.crc32(data) & 0xFFFFFFFF, n & 0xFFFFFFFF)
    return bytes(out)


def code_tgz_bytes() -> bytes:
    """section_code.tgz = the section tool only (scripts/suyoung_3d_unload_section.py), uid/gid 0, empty owner
    names, mode 0644, fixed mtime."""
    data = (SCRIPTS / TOOL_FILE).read_bytes()
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w", format=tarfile.USTAR_FORMAT) as tf:
        ti = tarfile.TarInfo(TGZ_MEMBER)
        ti.size = len(data)
        ti.mtime = TAR_MTIME
        ti.mode = 0o644
        ti.type = tarfile.REGTYPE
        ti.uid = 0
        ti.gid = 0
        ti.uname = ""
        ti.gname = ""
        tf.addfile(ti, io.BytesIO(data))
    return _gzip_stored(buf.getvalue())


def runner_with_pins(text: str, *, receipt_sha256: str, state_bytes: int, state_sha256: str, expect_cells: int,
                     tgz_sha256: str | None = None) -> str:
    """Test helper: the runner with its input pins (and optionally the bundle pin) replaced; every other byte equal."""
    subs = [
        (f'RECEIPT_SHA256="{RECEIPT_SHA256}"', f'RECEIPT_SHA256="{receipt_sha256}"'),
        (f'STATE_BYTES="{STATE_BYTES}"', f'STATE_BYTES="{int(state_bytes)}"'),
        (f'STATE_SHA256="{STATE_SHA256}"', f'STATE_SHA256="{state_sha256}"'),
        (f'EXPECT_CELLS="{EXPECT_CELLS}"', f'EXPECT_CELLS="{int(expect_cells)}"'),
    ]
    if tgz_sha256 is not None:
        cur = tgz_sha256_pin(text)
        subs.append((f'SECTION_TGZ_SHA256="{cur}"', f'SECTION_TGZ_SHA256="{tgz_sha256}"'))
    lines = text.split("\n")
    for old, new in subs:
        idx = [i for i, ln in enumerate(lines) if ln == old]
        if len(idx) != 1:
            raise ValueError(f"pin line must appear exactly once: {old}")
        lines[idx[0]] = new
    return "\n".join(lines)


def build_block(run_sh_text: str) -> str:
    md5_run = _md5(run_sh_text.encode("utf-8"))
    body = run_sh_text.split("\n", 1)[1]
    tgz = tgz_sha256_pin(run_sh_text)
    # The block's folder variable has its own name: a RUN_DIR / ULSEC_RUN_DIR left in the shell by another paste
    # block is never read.  The runner is written only into a folder that already holds the GPU job inputs
    # (out_ulsec/) and the code folder (code/scripts/); otherwise nothing is written anywhere.
    lines = [
        "set +H",
        "# Suyoung 3D unload-section CPU section paste block (development data only, grid not converged)",
        "# writes section_run.sh into the GPU run folder, verifies its md5, writes the md5 stamp, runs unpack + check"
        " only; it never submits",
        f"# expects section_code.tgz (sha256 {tgz}) in the run folder or in this folder",
        'SECTION_RUN_DIR="${SECTION_RUN_DIR:-$PWD/ulsec_run_20261221}"',
        'if [ -d "$SECTION_RUN_DIR/out_ulsec" ] && [ -d "$SECTION_RUN_DIR/code/scripts" ]; then '
        'SECTION_RUN_SH="$SECTION_RUN_DIR/section_run.sh"; else SECTION_RUN_SH=/dev/null; '
        'echo "RUN_FOLDER_MISSING ulsec_run_20261221 with out_ulsec/ and code/scripts/ not found (paste from the folder'
        ' that holds it, or set SECTION_RUN_DIR) — nothing written"; fi',
        "printf '#\\041/bin/bash\\n' > \"$SECTION_RUN_SH\"",
        f"cat >> \"$SECTION_RUN_SH\" <<'{DELIM}'",
    ]
    gate = (
        f'if [ "$SECTION_RUN_SH" = "$SECTION_RUN_DIR/section_run.sh" ] && '
        f'[ "$(md5sum < "$SECTION_RUN_SH" | cut -c1-32)" = {md5_run} ]; '
        f"then printf '%s\\n' {md5_run} > \"$SECTION_RUN_DIR/.section_run.md5\" "
        '&& chmod +x "$SECTION_RUN_SH" && bash "$SECTION_RUN_SH" unpack && bash "$SECTION_RUN_SH" check; '
        'else echo "PASTE_CORRUPTED md5 mismatch or run folder missing — nothing executed"; fi'
    )
    return "\n".join(lines) + "\n" + body + DELIM + "\n" + gate + "\n"


def lint_block(block: str) -> list[str]:
    errs: list[str] = []
    if BANG in block or "\t" in block or "\r" in block or not block.startswith("set +H\n"):
        errs.append("block lint failed (bang / TAB / CR / first line set +H)")
    gate = [ln for ln in block.splitlines() if "md5sum" in ln]
    if len(gate) != 1:
        errs.append("block must hold exactly one md5 gate line")
    elif "start" in gate[0] or "sbatch" in block.split(DELIM)[0]:
        errs.append("the block must not submit")
    m = w1g._FORBIDDEN_HYGIENE_RE.search(block)
    if m:
        errs.append(f"block hygiene match: {m.group(0)!r}")
    return errs


def lint_guide(path: Path, wants: tuple[str, ...]) -> list[str]:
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
    txt = raw.decode("utf-8", errors="replace")
    m = w1g._FORBIDDEN_HYGIENE_RE.search(txt)
    if m:
        errs.append(f"{path.name}: forbidden alias/path match")
    for w in wants:
        if w not in txt:
            errs.append(f"{path.name}: must state {w}")
    return errs


def make_code_tgz(out_tgz: Path, run_sh: Path = DEFAULT_RUN_SH) -> int:
    pins_ok, _, perrs0 = w1g.verify_producer_pins(SCRIPTS)
    if not pins_ok:
        for e in perrs0:
            print("FAIL", e, file=sys.stderr)
        return 2
    text = run_sh.read_text(encoding="utf-8")
    perrs = check_pins(text)
    if perrs:
        for e in perrs:
            print("FAIL", e, file=sys.stderr)
        return 2
    data = code_tgz_bytes()
    try:
        pin = tgz_sha256_pin(text)
    except ValueError as exc:
        print("FAIL", exc, file=sys.stderr)
        return 2
    if _sha(data) != pin:
        print("FAIL bundle sha256 != runner SECTION_TGZ_SHA256 pin (rebuild the runner pin)", file=sys.stderr)
        return 2
    out_tgz.parent.mkdir(parents=True, exist_ok=True)
    tmp = out_tgz.with_name(out_tgz.name + ".part")
    tmp.write_bytes(data)
    tmp.replace(out_tgz)
    hyg = w1g.scan_archive_and_tree_hygiene(tgz_path=out_tgz)
    if not hyg["ok"]:
        out_tgz.unlink(missing_ok=True)
        kinds = sorted({":".join(str(v).split(":")[:2]) for v in hyg.get("violations", [])})
        print("FAIL code bundle hygiene:", kinds, file=sys.stderr)
        return 2
    tool_pin = {fn: sha for sha, fn in PIN_LINE_RE.findall(text)}[TOOL_FILE]
    with tarfile.open(out_tgz, "r:gz") as tf:
        mems = tf.getmembers()
        names = [m.name for m in mems]
        ok = names == [TGZ_MEMBER]
        if ok:
            m = mems[0]
            fh = tf.extractfile(m)
            body = fh.read() if fh is not None else b""
            ok = (m.isreg() and (m.uid, m.gid, m.uname, m.gname, m.mode) == (0, 0, "", "", 0o644)
                  and m.mtime == TAR_MTIME and _sha(body) == tool_pin)
    if not ok:
        out_tgz.unlink(missing_ok=True)
        print(f"FAIL member check {names}", file=sys.stderr)
        return 2
    print(f"PACKED_OK {out_tgz.name} ({out_tgz.stat().st_size} B) sha256={_sha(out_tgz.read_bytes())} "
          f"members={','.join(names)}")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--run-sh", type=Path, default=DEFAULT_RUN_SH)
    ap.add_argument("--out", type=Path, default=DEFAULT_BLOCK)
    ap.add_argument("--guide", type=Path, default=DEFAULT_GUIDE)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--make-code-tgz", type=Path, default=None)
    a = ap.parse_args(argv)

    if a.make_code_tgz is not None:
        return make_code_tgz(a.make_code_tgz, a.run_sh)

    run_text = a.run_sh.read_text(encoding="utf-8")
    errs = lint_script(a.run_sh, run_text) + check_pins(run_text) + check_input_pins(run_text)
    try:
        tgz_pin = tgz_sha256_pin(run_text)
    except ValueError as exc:
        errs.append(str(exc))
        tgz_pin = ""
    tgz_sha = _sha(code_tgz_bytes())
    if tgz_pin != tgz_sha:
        errs.append(f"runner SECTION_TGZ_SHA256 pin != bundle sha256 {tgz_sha}")
    if errs:
        for e in errs:
            print("FAIL", e)
        return 1
    block = build_block(run_text)
    berrs = lint_block(block)
    if berrs:
        for e in berrs:
            print("FAIL", e)
        return 1
    md5_run = _md5(run_text.encode("utf-8"))
    md5_block = _md5(block.encode("utf-8"))

    if a.check:
        bad = []
        cur = a.out.read_text(encoding="utf-8") if a.out.exists() else None
        if cur != block:
            bad.append(f"STALE {a.out.name} — run: python3 -B scripts/make_suyoung_3d_ulsec_section_block.py")
        bad += ["FAIL " + e for e in lint_guide(a.guide, (md5_run, md5_block, tgz_sha))]
        if bad:
            for e in bad:
                print(e)
            return 1
        print(f"CHECK_OK runner_md5={md5_run} block_md5={md5_block} tgz_sha256={tgz_sha}")
        return 0

    w1g.write_text_atomic(a.out, block)
    raw = a.out.read_bytes()
    print(f"WROTE_OK {a.out.name} lines={block.count(chr(10))} bytes={len(raw)} md5={_md5(raw)} "
          f"runner_md5={md5_run} tgz_sha256={tgz_sha}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
