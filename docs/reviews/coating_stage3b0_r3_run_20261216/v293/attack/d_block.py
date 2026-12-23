"""D: the paste block.  The generator's own check; the block pasted into an interactive-like bash with a home folder of its own writes the
runner; its bytes are the repository's; what a paste cut at any line does; bangs, tabs, carriage returns, here-documents, line lengths.
Nothing but the runner's 'check' is started, with a stand-in for Slurm that is not there (it stops at 'slurm commands not available').

    python3 d_block.py --tree new
"""
from __future__ import annotations

import argparse
import hashlib
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import common


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", default="new")
    a = ap.parse_args()
    d = common.tree(a.tree)
    kit = d / common.KIT
    runner, block = kit / "r3_run.sh", (kit / "r3_block.txt").read_text(encoding="utf-8")
    bad = 0

    def say(ok: bool, what: str) -> None:
        nonlocal bad
        bad += not ok
        print("ok " if ok else "BAD", what)
    p = subprocess.run([sys.executable, "-B", str(d / "scripts" / "make_coating_stage3b0_r3_block.py"), "--check"], capture_output=True, text=True)
    say(p.returncode == 0, f"generator --check: rc={p.returncode} {(p.stdout + p.stderr).strip()[:200]}")
    say(chr(33) not in block, f"bangs in the block: {block.count(chr(33))}")
    say("\t" not in block and "\r" not in block, "no tab, no carriage return")
    say(all(ord(c) >= 32 or c == "\n" for c in block), "no control characters")
    say(block.splitlines()[0] == "set +H", "first line = set +H")
    outer = [ln for ln in block.splitlines() if re.search(r"<<'S3R3_RUN_EOF'", ln)]
    say(len(outer) == 1 and block.count("\nS3R3_RUN_EOF\n") == 1, "one quoted here-document, closed once")
    unq = [ln for ln in runner.read_text(encoding="utf-8").splitlines() if re.search(r"<<-?\s*[A-Za-z_]", ln)]
    print("    here-documents inside the runner that are expanded there (wanted):", unq)
    say(max(len(ln.encode()) for ln in block.splitlines()) < 4096, f"longest line {max(len(ln.encode()) for ln in block.splitlines())} bytes (a terminal takes 4095)")
    env = {k: v for k, v in os.environ.items() if not k.startswith("S3R3_")}
    env["PATH"] = "/usr/bin:/bin"
    with tempfile.TemporaryDirectory() as td:
        home = Path(td)
        p = subprocess.run(["bash"], input=block, env=dict(env, HOME=td), capture_output=True, text=True, timeout=300)
        got = home / "coating_r3_20261216" / "r3_run.sh"
        say(got.is_file() and got.read_bytes() == runner.read_bytes(), "pasted into bash: the installed runner has the repository's bytes")
        say(got.is_file() and os.access(got, os.X_OK) == os.access(runner, os.X_OK), "and may be started")
        say("STOP md5" not in p.stdout, f"its check ran (rc {p.returncode}): {p.stdout.strip().splitlines()[-1][:120] if p.stdout.strip() else p.stderr[-200:]}")
        files = sorted(x.relative_to(home).as_posix() for x in home.rglob("*") if x.is_file())
        say(files == ["coating_r3_20261216/.s3r3_stage_marker", "coating_r3_20261216/r3_run.sh"], f"files written: {files}")
    lines = block.splitlines(keepends=True)
    md5 = hashlib.md5(runner.read_bytes()).hexdigest()
    say(md5 in lines[-1], f"the gate asks for the repository's md5 {md5}")
    ran = 0
    for k in range(7, len(lines), 97):          # a paste that lost its middle: from line k on 40 lines are missing
        with tempfile.TemporaryDirectory() as td:
            cut = "".join(lines[:k] + lines[min(k + 40, len(lines) - 2):])
            p = subprocess.run(["bash"], input=cut, env=dict(env, HOME=td), capture_output=True, text=True, timeout=300)
            ran += "STOP md5 mismatch" not in p.stdout
    say(ran == 0, f"a paste that lost 40 lines somewhere never starts the runner ({ran} started)")
    print(f"tree={a.tree} bad={bad}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
