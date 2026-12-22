from common import *
with tempfile.TemporaryDirectory(dir=W / "out") as td:
    out = Path(td) / "out"
    with fake_arm():
        rc = drv.main(["--run", "--out", str(out), "--workers", "9", "--arms", "all"])
    print(VNAME, rc, verdict(out), cli("--verify-out", "--out", str(out))[0])
    print(sorted(p.name for p in (out / AID["R1"]).iterdir()))
