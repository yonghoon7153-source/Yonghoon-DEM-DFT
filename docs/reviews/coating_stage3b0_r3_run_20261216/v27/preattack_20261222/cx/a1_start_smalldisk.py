"""A1: nine workers start on a nearly full disk (real tmpfs of SIZE kB, stand-in arm function).  Which arms are left with an
empty attempt folder ('nothing computed')?  Then the disk is freed: can such an arm still make its first run?"""
from common import *
mnt = W / "mnt"
for size in [int(x) for x in sys.argv[1:]]:
    subprocess.run(["mount", "-t", "tmpfs", "-o", f"size={size}k", "tmpfs", str(mnt)], check=True)
    try:
        out = mnt / "out"
        buf = io.StringIO()
        with fake_arm(quiet=False):
            with contextlib.redirect_stdout(io.StringIO()):
                try:
                    rc = drv.main(["--run", "--out", str(out), "--workers", "9", "--arms", "all"])
                except BaseException as e:  # noqa: BLE001
                    rc = f"RAISED:{type(e).__name__}:{e}"
        n = {}
        for t in TAGS:
            d = out / AID[t]
            at = d / "attempt_1"
            if not d.is_dir():
                k = "no arm folder"
            elif not at.is_dir():
                k = "no attempt"
            else:
                files = sorted(p.name for p in at.iterdir())
                k = f"attempt_1 {files} note={(d / 'attempt_1.record_hashes.json').is_file()}"
            n.setdefault(k, []).append(t)
        subprocess.run(["mount", "-o", "remount,size=64m", str(mnt)], check=True)     # the disk is freed
        v = None
        try:
            v = verdict(out)
        except Exception as e:  # noqa: BLE001
            v = f"{type(e).__name__}"
        print(f"--- {VNAME} size={size}k rc={rc}")
        for k, ts in n.items():
            print("   ", k, ts)
        for t in TAGS:
            at = out / AID[t] / "attempt_1"
            if at.is_dir() and not (at / "run_record.json").is_file():
                print("    burnt arm", t, state(out, t))
                with fake_arm():
                    print("      --run --attempt 1 after the disk is freed:", cli("--run", "--out", str(out), "--workers", "1", "--attempt", "1", "--arms", AID[t])[0],
                          "| --attempt 2:", cli("--run", "--out", str(out), "--workers", "1", "--attempt", "2", "--arms", AID[t])[0])
                break
    finally:
        subprocess.run(["umount", str(mnt)], check=True)
