#!/usr/bin/env python3
"""Build the md5-gated ibb block for the mixer B2 n = 3 readout (DEM1 paste conventions).

  python3 docs/reviews/mixer_b2_multiseed_20261202/readout_block/make_block.py            # (re)write block.txt
  python3 docs/reviews/mixer_b2_multiseed_20261202/readout_block/make_block.py --check    # rc 1 if block.txt is stale
  python3 docs/reviews/mixer_b2_multiseed_20261202/readout_block/make_block.py --out F    # write elsewhere (tests)

The block (first line `set +H`; no bang, no tab, no CR; every heredoc delimiter quoted) writes into
~/mixer_b2_readout_20261208/ the tool and its wrapper as text and observer.tgz as base64 — the nine approved observer
modules (scripts/mixer_precal_observe.py, sha256 named by the registration, and its eight bound dependencies; seven of
them and the observer from scripts/ here, make_mixer_resume.py from commit 974181de3 because scripts/ now holds the
12-08 version) — then checks the md5 of the three written files, unpacks observer.tgz, checks the md5 of the nine
modules and only then runs `mb2read.sh check` (read only).  Any md5 difference: nothing runs.
The block is large (observer modules) — move it to ibb as a file and run `bash ~/block_mb2read.txt`.
"""
import argparse
import base64
import gzip
import hashlib
import io
from pathlib import Path
import subprocess
import sys
import tarfile

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
DEST = "~/mixer_b2_readout_20261208"
APPROVED = {
    "mixer_precal_observe": "bb2f322987fa6eb2e49159e6cc1447f5264036fc9cd84b3f4d59a60ffbc63710",
    "mixer_precal_prepare": "6e2eb695b702f71c4bfb1bc32c6bf8643e7f0b0a93df59ec6f4310aeca5514c6",
    "mixer_contact_reader": "6cba281e6c72ca8317117542a0e706d75ce8eea63ed9094e7e7292c2c1f6b6de",
    "measure_mixing_index": "4375ec56c39ac997b9eca4d0bf30feb8ded06456a722329550230c1e0867c31a",
    "measure_bed_aspect": "b3ab8d59561f0a28d920f0e81cb590ca98391a3b81410ca619bf97f0e63d7880",
    "make_mixer_deck": "dc253bc8319077bc1e41635ae30ec588eb4a14c899db075e064192c4ef9cf6f7",
    "mixer_deck_readback": "791f72e96bd72d1ad118d347e5dbfdc5fd67e8b30e2ee602c6fbf7109f37091a",
    "mixer_deck_diff": "3642fd8bec56c6d55fbb602950338be248792bb4ea5d25ab95b981bc2fe335b3",
    "make_mixer_resume": "b0930cd7704fa2298578c147ccdb5f4e38780c867193a221783affc2cd82279e",
}
MMR_COMMIT = "974181de3"
BAD = (b"\x21", b"\t", b"\r")


def module_bytes(name):
    if name == "make_mixer_resume":
        data = subprocess.run(["git", "-C", str(REPO), "show", MMR_COMMIT + ":scripts/make_mixer_resume.py"],
                              stdout=subprocess.PIPE, check=True).stdout
    else:
        data = (REPO / "scripts" / (name + ".py")).read_bytes()
    got = hashlib.sha256(data).hexdigest()
    if not got == APPROVED[name]:
        raise SystemExit("%s.py sha256 %s is not the approved B value — refusing to ship it" % (name, got[:12]))
    return data


def observer_tgz():
    buf = io.BytesIO()
    with gzip.GzipFile(fileobj=buf, mode="wb", mtime=0, filename="") as gz:
        with tarfile.open(fileobj=gz, mode="w", format=tarfile.USTAR_FORMAT) as t:
            for name in sorted(APPROVED):
                data = module_bytes(name)
                ti = tarfile.TarInfo(name + ".py")
                ti.size = len(data)
                ti.mode = 0o600
                ti.mtime = 0
                t.addfile(ti, io.BytesIO(data))
    return buf.getvalue()


def text_part(path, delim):
    data = path.read_bytes()
    for b in BAD:
        if b in data:
            raise SystemExit("%s holds a forbidden byte %r (DEM1: no bang, no tab, no CR)" % (path.name, b))
    text = data.decode("utf-8")
    if not text.endswith("\n") or text.endswith("\n\n"):
        raise SystemExit("%s must end with exactly one newline (heredoc round trip)" % path.name)
    if delim in text.split("\n"):
        raise SystemExit("%s holds the delimiter line %s" % (path.name, delim))
    return data, text[:-1]


def build():
    tool, tool_text = text_part(HERE / "mixer_b2_readout.py", "MB2READ_PY_EOF")
    sh, sh_text = text_part(HERE / "mb2read.sh", "MB2READ_SH_EOF")
    tgz = observer_tgz()
    lines = ["set +H", "mkdir -p %s/observer" % DEST,
             "cat > %s/mixer_b2_readout.py <<'MB2READ_PY_EOF'" % DEST, tool_text, "MB2READ_PY_EOF",
             "cat > %s/mb2read.sh <<'MB2READ_SH_EOF'" % DEST, sh_text, "MB2READ_SH_EOF",
             "base64 -d > %s/observer.tgz <<'MB2READ_TGZ_EOF'" % DEST,
             base64.encodebytes(tgz).decode("ascii").rstrip("\n"), "MB2READ_TGZ_EOF"]
    md5 = lambda b: hashlib.md5(b).hexdigest()
    gate = ['[ "$(md5sum < %s/%s | cut -c1-32)" = %s ]' % (DEST, n, md5(b))
            for n, b in (("mixer_b2_readout.py", tool), ("mb2read.sh", sh), ("observer.tgz", tgz))]
    gate.append("tar -xzf %s/observer.tgz -C %s/observer" % (DEST, DEST))
    gate += ['[ "$(md5sum < %s/observer/%s.py | cut -c1-32)" = %s ]' % (DEST, n, md5(module_bytes(n)))
             for n in sorted(APPROVED)]
    lines.append("if %s; then bash %s/mb2read.sh check; else echo \"⛔ 붙여넣기가 깨짐 (md5 다름) — check 를 돌리지 않는다 "
                 "(아무것도 내지 않았다)\"; fi" % (" && ".join(gate), DEST))
    block = "\n".join(lines) + "\n"
    for b in BAD:
        if b in block.encode("utf-8"):
            raise SystemExit("block holds a forbidden byte %r" % b)
    return block


def main():
    ap = argparse.ArgumentParser(description="build the md5-gated ibb block of the mixer B2 n = 3 readout")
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
