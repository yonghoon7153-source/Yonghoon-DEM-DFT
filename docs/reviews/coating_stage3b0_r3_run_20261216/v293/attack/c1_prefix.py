"""C1: every prefix of all three batch files (from its first byte on, not only of the run line), the same prefixes filled up with NUL
bytes to the whole length (a file whose last block never came), and every prefix with the last line of another file behind it, are read
by bash as Slurm would have it read.  The interpreter in them is a stand-in that writes its arguments down; what it was given goes to the
tool's main() here, with the stand-in arm function.  Must hold: only the whole file (its last line end may be missing) computes; nothing
else computes an arm, takes the marker or writes a file.

    python3 c1_prefix.py --tree new
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
from pathlib import Path

import common
from b1_pairs import kind


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", default="new")
    a = ap.parse_args()
    t, drv = common.load(a.tree)
    cut_all = t._v28_cut(drv, t.TAGS, env=drv.env_record())      # every arm may run once more: a line for 'all' would run nine
    total_wrong = 0
    for n, label in ((0, "launch"), (1, "one"), (2, "nine")):
        s = kind(t, drv, n)
        if label == "one":
            shutil.rmtree(s.out)
            t._v2_write(drv, s.out, cut_all)
        cmd = t._v29_kinds(drv)[n][2]
        p = s.sh(*cmd)
        assert (p.returncode, s.slurm.submitted()) == (0, ["700001"]), p.stdout[-500:]
        for f in s.run.glob("*.jobid"):
            f.unlink()
        if label == "launch":
            (s.run / "jobid.txt").unlink()
        real = s.slurm.script("700001")
        fake, cuts = s.root / "interp", s.root / "cuts"
        cuts.mkdir()
        t._mkexe(fake, 'printf "%s\\0" "$@" > "$CUT.args"\n')
        txt = real.replace(f'"{s.env["S3R3_PY"]}" -I ', f'"{fake}" -I ')
        assert txt.count(f'"{fake}"') == 1 and s.env["S3R3_PY"] not in txt
        data = txt.encode()
        names = {}
        for k in range(len(data) + 1):
            for how, blob in (("cut", data[:k]), ("cut, NUL behind it", data[:k] + b"\0" * (len(data) - k)),
                              ("cut, then the end word on a line of its own", data[:k] + b"\n--line-end\n"),
                              ("cut, then the end word", data[:k] + b" --line-end\n")):
                f = cuts / f"{k:05d}_{len(names):07d}"
                f.write_bytes(blob)
                names[f.name] = (k, how)
        subprocess.run(["bash", "-c", 'for f in "$1"/*; do case "$f" in *.args) continue ;; esac; CUT="$f" /bin/bash "$f"; done', "x", str(cuts)],
                       capture_output=True, timeout=3000, stdin=subprocess.DEVNULL)
        keep, before = s.root / "keep", t._v28_snap(s.run)
        shutil.copytree(s.run, keep)
        known, wrong, whole = {}, [], 0
        ran = []

        def make(sp, att):
            ran.append(sp["tag"])
            return t.make_receipt(drv, sp["tag"], vals=t.s202_values()[sp["tag"]], attempt=att)
        started = 0
        for name, (k, how) in names.items():
            f = cuts / f"{name}.args"
            if not f.exists():
                continue
            started += 1
            argv = tuple(f.read_text(encoding="utf-8", errors="replace").split("\0")[:-1])
            if argv not in known:
                ran.clear()
                args = list(argv[2:])
                if "--workers" in args[:-1]:
                    args[args.index("--workers") + 1] = "1"
                with t._v27_arm(drv, make, job="700001"):
                    try:
                        rc = drv.main(args)
                    except SystemExit as exc:
                        rc = exc.code if isinstance(exc.code, int) else 1
                now = t._v28_snap(s.run)
                known[argv] = (rc, len(ran), now != before)
                if now != before:
                    shutil.rmtree(s.run)
                    shutil.copytree(keep, s.run)
            rc, arms, changed = known[argv]
            is_whole = k >= len(data) - 1 and how != "cut, then the end word"
            if is_whole:
                whole += (rc, arms) == (0, 1 if label == "one" else 9)
            elif rc == 0 or arms or changed:
                wrong.append((how, k - len(data), data[max(0, k - 45):k].decode(errors="replace"), rc, arms))
        kinds: dict = {}
        for how, back, tail, rc, arms in wrong:
            kinds.setdefault(how, []).append((back, tail, rc, arms))
        print(f"{label:7s} files read by bash={len(names)} interpreter started={started} different lines={len(known)} whole ones that ran={whole} wrong={len(wrong)}")
        for how, lst in kinds.items():
            print(f"     {how}: {len(lst)}, e.g. (bytes before the end, text, exit code, arms) {lst[:3]}")
        total_wrong += sum(1 for w in wrong if w[0] in ("cut", "cut, NUL behind it"))
        s.close()
    print(f"tree={a.tree} cut lines that did something: {total_wrong}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
