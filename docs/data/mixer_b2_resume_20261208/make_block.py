#!/usr/bin/env python3
"""Build the md5-gated ibb paste block for the mixer B2 resume tool (DEM1 paste conventions).

  python3 docs/data/mixer_b2_resume_20261208/make_block.py           # (re)write block.txt
  python3 docs/data/mixer_b2_resume_20261208/make_block.py --check   # rebuild in memory, rc 1 if block.txt is stale

The block (first line `set +H`, no bang, no tab, no CR, every heredoc delimiter quoted) writes three files into
~/mixer_b2_resume_20261208/ — the tool and its wrapper as plain text, scripts/make_mixer_resume.py as base64 (its
source has bang characters, which an interactive paste must not carry) — then checks the md5 of all three and runs
`find` (read only) only if they all match.
"""
import argparse
import base64
import hashlib
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
DEST = "~/mixer_b2_resume_20261208"
PARTS = (
    ("mixer_b2_resume.py", HERE / "mixer_b2_resume.py", "MB2R_PY_EOF", "text"),
    ("mb2r.sh", HERE / "mb2r.sh", "MB2R_SH_EOF", "text"),
    ("make_mixer_resume.py", REPO / "scripts/make_mixer_resume.py", "MB2R_B64_EOF", "base64"),
)
BAD = (b"\x21", b"\t", b"\r")


def build():
    lines = ["set +H", "mkdir -p " + DEST]
    md5s = []
    for name, src, delim, mode in PARTS:
        data = src.read_bytes()
        if mode == "text":
            for b in BAD:
                if b in data:
                    raise SystemExit("%s holds a forbidden byte %r (DEM1: no bang, no tab, no CR)" % (src.name, b))
            text = data.decode("utf-8")
            if not text.endswith("\n") or text.endswith("\n\n"):
                raise SystemExit("%s must end with exactly one newline (heredoc round trip)" % src.name)
            if delim in text.split("\n"):
                raise SystemExit("%s holds the delimiter line %s" % (src.name, delim))
            lines += ["cat > %s/%s <<'%s'" % (DEST, name, delim), text[:-1], delim]
        else:
            body = base64.encodebytes(data).decode("ascii").rstrip("\n")
            lines += ["base64 -d > %s/%s <<'%s'" % (DEST, name, delim), body, delim]
        md5s.append((name, hashlib.md5(data).hexdigest()))
    cond = " && ".join('[ "$(md5sum < %s/%s | cut -c1-32)" = %s ]' % (DEST, n, h) for n, h in md5s)
    lines.append('if %s; then bash %s/mb2r.sh find; else echo "⛔ 붙여넣기가 깨짐 (md5 다름) — 아무것도 안 함"; fi' % (cond, DEST))
    block = "\n".join(lines) + "\n"
    for b in BAD:
        if b in block.encode("utf-8"):
            raise SystemExit("block holds a forbidden byte %r" % b)
    return block


def main():
    ap = argparse.ArgumentParser(description="build the md5-gated ibb paste block")
    ap.add_argument("--check", action="store_true", help="compare with the committed block.txt")
    a = ap.parse_args()
    block = build()
    out = HERE / "block.txt"
    if a.check:
        cur = out.read_text(encoding="utf-8") if out.is_file() else ""
        if not cur == block:
            print("block.txt is stale — run make_block.py")
            return 1
        print("block.txt is fresh (%d lines, %d bytes)" % (block.count("\n"), len(block.encode("utf-8"))))
        return 0
    out.write_text(block, encoding="utf-8")
    md5 = hashlib.md5(block.encode("utf-8")).hexdigest()
    print("wrote %s · %d lines · %d bytes · longest line %d · md5 %s" % (
        out.name, block.count("\n"), len(block.encode("utf-8")), max(len(x) for x in block.split("\n")), md5))
    return 0


if __name__ == "__main__":
    sys.exit(main())
