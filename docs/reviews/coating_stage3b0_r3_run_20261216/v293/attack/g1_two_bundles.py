"""G1: two 'bundle' commands at once on two login nodes that gave them the same process number (two PID namespaces, both processes are
number 1 there).  The archive's temporary name is made from the process number alone (write_neutral_tgz).  The two machines differ in
their memory, so the two archives differ (env_host.json).  A has opened the temporary file when B opens it too; A finishes, checks the
archive and says BUNDLED with its sha256; then B writes.

    python3 g1_two_bundles.py --tree new
"""
from __future__ import annotations

import argparse
import hashlib
import os
import subprocess
import sys
import tarfile
import tempfile
import time
from pathlib import Path

import common


def side(name: str, tree: str, root: Path) -> int:
    t, drv = common.load(tree)
    drv._mem_total_gb = lambda: {"A": 187, "B": 754}[name]
    real = drv.gzip.GzipFile

    def wait(f: str) -> None:
        t0 = time.time()
        while not (root / f).exists() and time.time() - t0 < 60:
            time.sleep(0.01)

    def gz(*a, **kw):
        if kw.get("mode") == "wb":
            (root / f"{name}_open").touch()
            wait("B_open" if name == "A" else "A_done")
        return real(*a, **kw)
    drv.gzip.GzipFile = gz
    if name == "B":
        wait("A_open")
    rc = drv.main(["--make-bundle", "--out", str(root / "run" / "out"), "--run-dir", str(root / "run"), "--dest", str(root / "run" / "r3_receipt.tgz")])
    print(f"   {name}: process number {os.getpid()}, exit code {rc}", flush=True)
    if name == "A":
        (root / "A_done").touch()
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", default="new")
    ap.add_argument("--side", default="")
    ap.add_argument("--root", default="")
    a = ap.parse_args()
    if a.side:
        return side(a.side, a.tree, Path(a.root))
    t, drv = common.load(a.tree)
    with tempfile.TemporaryDirectory(dir="/dev/shm" if os.path.isdir("/dev/shm") else None) as td:
        root = Path(td)
        out = root / "run" / "out"
        t._v2_write(drv, out, {x: [t._v2_att(drv, x, 1, vals=t.s202_values(), env=drv.env_record())] for x in t.TAGS})
        drv.make_summary(out, wall_s=1)
        ps = [subprocess.Popen(["unshare", "-pf", "--mount-proc", sys.executable, "-B", __file__, "--tree", a.tree, "--side", s, "--root", td], stdout=subprocess.PIPE, text=True) for s in "AB"]
        said = [p.communicate(timeout=300)[0] for p in ps]
        print("".join(said).strip())
        dest = root / "run" / "r3_receipt.tgz"
        now = hashlib.sha256(dest.read_bytes()).hexdigest()
        told = [w.split("=")[1] for w in said[0].split() if w.startswith("sha256=")]
        print("   sha256 that A told: ", told, "\n   sha256 of the archive:", now, "->", "the same" if told == [now] else "ANOTHER FILE")
        try:
            with tarfile.open(dest) as tf:
                mem = [ln.strip() for ln in tf.extractfile("env_host.json").read().decode().splitlines() if "mem_total" in ln]
            print("   the archive that lies there is readable, written on the machine with", mem)
        except Exception as exc:  # noqa: BLE001
            print("   the archive that lies there cannot be read:", type(exc).__name__)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
