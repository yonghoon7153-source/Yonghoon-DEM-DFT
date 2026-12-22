"""EXP 8.  The run folder under other names, other umasks, a read-only marker, a submission that is ended by commands given under another path of the same folder."""
from c291 import *
kind = int(sys.argv[1])
for name in ("a path with blanks", "through a link", "submitted by the link, ended by the folder", "submitted by the folder, ended by the link", "relative", "with a slash at the end", "umask 077", "umask 000", "umask 027, marker read-only", "umask 022, folder of the job's user only"):
    with tmp() as td:
        root = Path(td) / ("a b (c)" if name == "a path with blanks" else "w"); root.mkdir(); um = re.search(r"umask (\d+)", name)
        old = os.umask(int(um.group(1), 8)) if um else None
        try:
            f = F(root, kind); real = f.env["S3R3_RUN_DIR"]; ln = root / "link"; ln.symlink_to(f.run); base = dict(f.env); cwd = None
            other = {"through a link": (str(ln), str(ln)), "submitted by the link, ended by the folder": (str(ln), real), "submitted by the folder, ended by the link": (real, str(ln)),
                     "relative": ("./run", "run"), "with a slash at the end": (real + "/", real)}.get(name, (real, real))
            assert "S3R3_OUT_DIR" not in base, base.get("S3R3_OUT_DIR")
            here = os.getcwd()
            if name == "relative": os.chdir(root)
            try:
                f.env = dict(base, S3R3_RUN_DIR=other[0]); p = f.submit("lost"); j = f.jobs()[-1]; m1 = f.number()     # the answer is lost: found by its name
                if m1 is None: print("   ", [l for l in p.stdout.splitlines() if "STOP" in l][-1:])
                f.slurm.over(j, "CANCELLED"); f.env = dict(base, S3R3_RUN_DIR=other[1]); p2 = f.submit("late"); r = f.sh("release")
                if "read-only" in name and f.mark.exists(): f.mark.chmod(0o400)
                j2 = f.jobs()[-1]; rc = f.job(j2); st = f.sh("status")
                f.env = dict(base, S3R3_RUN_DIR=other[0]); end = f.close()
            finally: os.chdir(here)
            print(f"  {name}: lost -> marker {m1}; again, late -> rc {p2.returncode}, release rc {r.returncode}; job {j2} rc {rc} {f.said(j2)[:60] if rc else ''} marker {f.number()} mode {oct(f.mark.stat().st_mode & 0o777)}; status {last(st)[:70]} | {end or 'ends in ' + f.end} {f.faults() or ''}", flush=True)
        finally:
            if old is not None: os.umask(old)
