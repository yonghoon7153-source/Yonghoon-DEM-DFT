"""A15: a status round on a full disk: the accounting answers TIMEOUT, but the round's line cannot be stored."""
from common import *
mnt = W / "mnt"
subprocess.run(["mount", "-t", "tmpfs", "-o", "size=1024k", "tmpfs", str(mnt)], check=True)
try:
    with tempfile.TemporaryDirectory(dir=W / "out") as td:
        td = Path(td)
        fake = T._FakeSlurm(td); run = mnt / "run"; run.mkdir()
        (run / ".s3r3_stage_marker").write_text(T.REGISTRATION + "\n"); (run / "jobid.txt").write_text("999123\n")
        fake.set("jrc", "1"); out = run / "out"; out.mkdir()
        env = T._renv(td, fake, run)
        T._mkexe(fake.bin / "sacct", 'echo "TIMEOUT|"\n')
        a = T._rsh(env, "status"); one = drv.load_accounting(out)
        subprocess.run(["bash", "-c", f"cat /dev/zero > {mnt}/other_dump 2>/dev/null"])
        b = T._rsh(env, "status"); two = drv.load_accounting(out)
        (mnt / "other_dump").unlink()
        c = T._rsh(env, "status"); three = drv.load_accounting(out)
        print(VNAME, "before:", one, "| disk full:", b.stdout.strip().splitlines()[-1][:52], two, "| freed:", three)
finally:
    subprocess.run(["umount", str(mnt)], check=True)
