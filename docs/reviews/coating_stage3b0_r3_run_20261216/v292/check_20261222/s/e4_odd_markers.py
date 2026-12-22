"""EXP 4.  (a) The runner's marker_number (its own text, in bash) and the tool's on the same files.  (b) A marker / folder in an odd state before a submission: is
the submission made, computed once, and can the stage be ended by commands (and, where the state itself forbids it, does it go on when that is taken away)?   argv: a | b [kind]"""
from c291 import *
if sys.argv[1] == "a":
    fn = re.search(r"^marker_number\(\) \{\n.*?^\}\n", SRC, re.S | re.M).group(0)
    C0 = [b"", b"\n", b" ", b" \n", b"\t\n", b"\r\n", b"700001", b"700001\n", b"700001\r\n", b"700001\r", b" 700001 \n", b"\t700001\t\n", b"700001\n700002\n", b"\n700001\n", b" \n700001\n", b"700001 700002\n",
          b"700001 x\n", b"x700001\n", b"0700001\n", b"0\n", b"000000000001\n", b"123456789012\n", b"1234567890123\n", b"+700001\n", b"-1\n", b"7e5\n", b"700001.0\n", b"0x10\n", b"700001;cluster\n", b"700001_1\n", b"700001+0\n",
          b"\0\0\0\0\0\0\0", b"700001\0\n", b"\0" + b"700001\n", b"700\0" + b"001\n", b"\xef\xbb\xbf700001\n", "７０００01\n".encode(), "٧٠٠\n".encode(), b"\xff\xfe7\n", b"\x0b700001\n", b"\x0c700001\n", b"700001\x0b\n", b"700001\xc2\xa0\n", b"\xa0700001\n",
          b"700001\r700002\n", b"7" * 5000 + b"\n", b" " * 5000 + b"700001\n", b"Submitted batch job 700001\n", b"job 700001\n", b"\\700001\n", b"%s\n", b"$700001\n", b"'700001'\n", b"700001\x1a", b"\x1b[0m700001\n"]
    rng = __import__("random").Random(5); alpha = [b"7", b"0", b"1", b" ", b"\t", b"\r", b"\n", b"\0", b"x", b"\x0b", b"\xc2\xa0", b".", b"-"]
    C0 += [b"".join(rng.choice(alpha) for _ in range(rng.randint(0, 9))) for _ in range(400)]
    diff = 0; num = 0
    with tmp() as td:
        d = Path(td) / "m"; d.mkdir()
        for i, c in enumerate(C0): (d / f"f{i}").write_bytes(c)
        for loc_ in ("C", "C.UTF-8"):
            p = subprocess.run(["bash", "-c", fn + f'for i in $(seq 0 {len(C0) - 1}); do printf "%s:%s\\n" "$i" "$(marker_number "$1/f$i" 2>/dev/null)"; done', "x", str(d)], capture_output=True, text=True, env=dict(os.environ, LC_ALL=loc_))
            sh = dict(l.split(":", 1) for l in p.stdout.splitlines() if ":" in l)
            for i, c in enumerate(C0):
                py = drv.marker_number(d / f"f{i}") or ""; num += bool(py)
                if sh.get(str(i)) != py: diff += 1; print("  differ:", loc_, c[:40], "runner", repr(sh.get(str(i))), "tool", repr(py))
        # no such file, a folder, a loop of links, a dead link
        (d / "dir").mkdir(); (d / "dead").symlink_to(d / "nowhere"); (d / "loop").symlink_to(d / "loop"); (d / "good").symlink_to(d / "f7")
        for name in ("none", "dir", "dead", "loop", "good"):
            p = subprocess.run(["bash", "-c", fn + 'marker_number "$1"', "x", str(d / name)], capture_output=True, text=True)
            try: py = drv.marker_number(d / name)
            except OSError as exc: py = type(exc).__name__
            print(f"  {name}: runner {p.stdout.strip()!r} rc {p.returncode}, tool {py!r}")
    print(f"(a) {2 * len(C0)} readings of {len(C0)} files ({num} of them a number), different: {diff}")
else:
    kind = int(sys.argv[2])
    def imm(p, on): subprocess.run(["chattr", "+i" if on else "-i", str(p)], capture_output=True)
    odd = {"nothing odd": (lambda f: None, None),
           "an empty marker": (lambda f: f.mark.touch(), None), "blanks only": (lambda f: f.mark.write_text("  \n"), None), "text": (lambda f: f.mark.write_text("no number yet\n"), None),
           "zero bytes": (lambda f: f.mark.write_bytes(b"\0" * 7), None), "a dead link": (lambda f: f.mark.symlink_to(f.td / "nowhere"), None),
           "a link to an empty file": (lambda f: ((f.td / "e").touch(), f.mark.symlink_to(f.td / "e")), None),
           "an empty marker that may not be written (mode 000)": (lambda f: (f.mark.touch(), f.mark.chmod(0)), None),
           "a folder of the marker's name": (lambda f: f.mark.mkdir(), lambda f: f.mark.rmdir()),
           "a turn folder just left": (lambda f: f.mark.with_name(f".{f.mark.name}.turn").mkdir(), None),
           "an empty marker and a turn folder just left": (lambda f: (f.mark.touch(), f.mark.with_name(f".{f.mark.name}.turn").mkdir()), "older"),
           "an empty marker and a turn folder of an hour ago": (lambda f: (f.mark.touch(), f.mark.with_name(f".{f.mark.name}.turn").mkdir(), os.utime(f.mark.with_name(f".{f.mark.name}.turn"), (time.time() - 3600,) * 2)), None),
           "an empty marker and a turn folder dated an hour ahead": (lambda f: (f.mark.touch(), f.mark.with_name(f".{f.mark.name}.turn").mkdir(), os.utime(f.mark.with_name(f".{f.mark.name}.turn"), (time.time() + 3600,) * 2)), "older"),
           "an older marker of a finished number set aside before (over_700001)": (lambda f: f.mark.with_name(f.mark.name + ".over_700001").write_text("700001\n"), None),
           "an older job's number with blanks": (lambda f: (f.mark.write_text(" 700000 \r\n"), f.slurm.over("700000", "CANCELLED")), None),
           "an older job's number, two lines": (lambda f: (f.mark.write_text("700000\n699999\n"), f.slurm.over("700000", "TIMEOUT")), None),
           "an older job's number, its name aside taken by a folder": (lambda f: (f.mark.write_text("700000\n"), f.slurm.over("700000", "TIMEOUT"), f.mark.with_name(f.mark.name + ".over_700000").mkdir()), lambda f: f.mark.with_name(f.mark.name + ".over_700000").rmdir()),
           "the marker is the older job's under two names (hard link over_700000)": (lambda f: (f.mark.write_text("700000\n"), f.slurm.over("700000", "TIMEOUT"), os.link(f.mark, f.mark.with_name(f.mark.name + ".over_700000"))), None)}
    t00 = time.time()
    for name, (make, undo) in odd.items():
        if time.time() - t00 > 78: print("(time is up)"); break
        with tmp() as td:
            f = F(td, kind); make(f); p = f.sh(*f.cmd); said = [l for l in p.stdout.splitlines() if l.startswith(("STOP", "SUBMITTED"))][-1:] or ["?"]
            state = f"marker {f.number() if not f.mark.is_dir() else 'folder'} lock {f.lock()}"
            for j in f.jobs():
                if (f.d / f"queue_{j}").exists(): f.job(j)
            ran = {j: f.said(j)[:100] for j in f.jobs()}
            end = f.close()
            if end and undo:
                how = "that taken away" if undo != "older" else "ten minutes later"
                if undo == "older": os.utime(f.mark.with_name(f".{f.mark.name}.turn"), (time.time() - 600,) * 2) if f.mark.with_name(f".{f.mark.name}.turn").exists() else None
                else: undo(f)
                first, end = end, f.close(); end = f"[{first[:110]}] -> {how}: {end or 'ends in ' + f.end}"
            print(f"  {name}: rc {p.returncode} {said[0][:75]} | {state} | jobs {ran} | {'' if end else 'ends in ' + f.end}{end} {f.faults() or ''}", flush=True)
