"""A1b: as A1, but the stand-in arm 'computes' for 1.5 s, so the reserves of all workers are held together (as in a real run)."""
from common import *
mnt = W / "mnt"
def slow(sp, att):
    time.sleep(1.5)
    return T.make_receipt(drv, sp["tag"], vals=VALS[sp["tag"]], attempt=att)
burnt_total = {}
for size in [int(x) for x in sys.argv[1:]]:
    subprocess.run(["mount", "-t", "tmpfs", "-o", f"size={size}k", "tmpfs", str(mnt)], check=True)
    try:
        out = mnt / "out"
        log = io.StringIO()
        with fake_arm(slow, quiet=False), contextlib.redirect_stdout(log):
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
        print(f"--- {VNAME} size={size}k rc={rc}")
        for k, ts in n.items():
            print("   ", k, ts)
        for t in TAGS:
            at = out / AID[t] / "attempt_1"
            if at.is_dir() and not (at / "run_record.json").is_file():
                burnt_total[size] = burnt_total.get(size, 0) + 1
                print("    burnt arm", t, state(out, t), "left:", sorted(p.name for p in (out / AID[t]).iterdir()))
                with fake_arm():
                    print("      --run --attempt 1 after the disk is freed:", cli("--run", "--out", str(out), "--workers", "1", "--attempt", "1", "--arms", AID[t]))
                    print("      --run --attempt 2:", cli("--run", "--out", str(out), "--workers", "1", "--attempt", "2", "--arms", AID[t]))
    finally:
        subprocess.run(["umount", str(mnt)], check=True)
print("burnt arms by size:", burnt_total)
