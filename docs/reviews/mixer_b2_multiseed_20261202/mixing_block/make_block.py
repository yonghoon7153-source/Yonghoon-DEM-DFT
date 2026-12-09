#!/usr/bin/env python3
"""Build the md5-gated ibb block of the mixer B2 mixing-index (M) report (DEM1 paste conventions).

  python3 docs/reviews/mixer_b2_multiseed_20261202/mixing_block/make_block.py            # (re)write block.txt
  python3 docs/reviews/mixer_b2_multiseed_20261202/mixing_block/make_block.py --check    # rc 1 if block.txt is stale
  python3 docs/reviews/mixer_b2_multiseed_20261202/mixing_block/make_block.py --out F    # write elsewhere (tests)

The block (first line `set +H`; no bang, no tab, no CR; every heredoc delimiter quoted) writes into
~/mixer_b2_mixing_20261209/ the M tool, its wrapper and the committed 12-08 readout tool (whose machinery the M tool
reuses; sha256 checked here and again by the M tool) as text, and observer.tgz as base64 — the same nine approved
observer modules as the 12-08 readout block (its make_block.observer_tgz, byte-identical) — then checks the md5 of the
four written files, unpacks observer.tgz, checks the md5 of the nine modules and only then runs `mb2mix.sh check`
(read only).  Any md5 difference: nothing runs.  The block is large (observer modules + readout tool) — move it to
ibb as a file and run `bash ~/block_mb2mix.txt`.
"""
import argparse
import base64
import hashlib
import importlib.util
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
RB_DIR = HERE.parent / "readout_block"
DEST = "~/mixer_b2_mixing_20261209"
RB_SHA256 = "d7f1b04d29b56b043fd985a069c3231f8f440bc51273b52d4d50ea288b12d4f6"
BAD = (b"\x21", b"\t", b"\r")


def readout_make_block():
    spec = importlib.util.spec_from_file_location("mb2read_make_block", str(RB_DIR / "make_block.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def build():
    mb = readout_make_block()
    tool, tool_text = mb.text_part(HERE / "mixer_b2_mixing.py", "MB2MIX_PY_EOF")
    sh, sh_text = mb.text_part(HERE / "mb2mix.sh", "MB2MIX_SH_EOF")
    rb, rb_text = mb.text_part(RB_DIR / "mixer_b2_readout.py", "MB2MIX_RB_EOF")
    if not hashlib.sha256(rb).hexdigest() == RB_SHA256:
        raise SystemExit("readout_block/mixer_b2_readout.py is not the committed 12-08 readout tool — refusing to ship it")
    tgz = mb.observer_tgz()
    lines = ["set +H", "mkdir -p %s/observer" % DEST,
             "cat > %s/mixer_b2_mixing.py <<'MB2MIX_PY_EOF'" % DEST, tool_text, "MB2MIX_PY_EOF",
             "cat > %s/mb2mix.sh <<'MB2MIX_SH_EOF'" % DEST, sh_text, "MB2MIX_SH_EOF",
             "cat > %s/mixer_b2_readout.py <<'MB2MIX_RB_EOF'" % DEST, rb_text, "MB2MIX_RB_EOF",
             "base64 -d > %s/observer.tgz <<'MB2MIX_TGZ_EOF'" % DEST,
             base64.encodebytes(tgz).decode("ascii").rstrip("\n"), "MB2MIX_TGZ_EOF"]
    md5 = lambda b: hashlib.md5(b).hexdigest()
    gate = ['[ "$(md5sum < %s/%s | cut -c1-32)" = %s ]' % (DEST, n, md5(b))
            for n, b in (("mixer_b2_mixing.py", tool), ("mb2mix.sh", sh), ("mixer_b2_readout.py", rb),
                         ("observer.tgz", tgz))]
    gate.append("tar -xzf %s/observer.tgz -C %s/observer" % (DEST, DEST))
    gate += ['[ "$(md5sum < %s/observer/%s.py | cut -c1-32)" = %s ]' % (DEST, n, md5(mb.module_bytes(n)))
             for n in sorted(mb.APPROVED)]
    lines.append("if %s; then bash %s/mb2mix.sh check; else echo \"⛔ 붙여넣기가 깨짐 (md5 다름) — check 를 돌리지 않는다 "
                 "(아무것도 내지 않았다)\"; fi" % (" && ".join(gate), DEST))
    block = "\n".join(lines) + "\n"
    for b in BAD:
        if b in block.encode("utf-8"):
            raise SystemExit("block holds a forbidden byte %r" % b)
    return block


def main():
    ap = argparse.ArgumentParser(description="build the md5-gated ibb block of the mixer B2 mixing-index (M) report")
    ap.add_argument("--check", action="store_true", help="compare with the committed block.txt")
    ap.add_argument("--out", help="write the block here instead of block.txt")
    a = ap.parse_args()
    block = build()
    if a.check:
        cur = (HERE / "block.txt").read_text(encoding="utf-8") if (HERE / "block.txt").is_file() else ""
        if not cur == block:
            print("block.txt is stale — run make_block.py")
            return 1
        print("block.txt is fresh (%d lines, %d bytes, md5 %s)" % (block.count("\n"), len(block.encode("utf-8")),
                                                                  hashlib.md5(block.encode("utf-8")).hexdigest()))
        return 0
    out = Path(a.out) if a.out else HERE / "block.txt"
    out.write_text(block, encoding="utf-8")
    print("wrote %s · %d lines · %d bytes · longest line %d · md5 %s" % (
        out.name, block.count("\n"), len(block.encode("utf-8")), max(len(x) for x in block.split("\n")),
        hashlib.md5(block.encode("utf-8")).hexdigest()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
