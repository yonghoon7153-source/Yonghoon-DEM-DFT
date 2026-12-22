"""A14: nine arms finished and PASS under one tool version; then a newer tool version is installed (nothing has to be rerun).  Can the
formal bundle still be made?  (the newer version = the same file with one comment line more, in a hard-link copy of the tree)"""
from common import *
step = sys.argv[1]; work = W / "out" / f"a14_{VER.replace('_swap','')}"
if step == "make":
    shutil.rmtree(work, ignore_errors=True)
    with fake_arm():
        drv.main(["--run", "--out", str(work / "out"), "--workers", "1", "--arms", "all"])
    print(VNAME, "made:", verdict(work / "out")[0], "verify rc", cli("--verify-out", "--out", str(work / "out"))[0])
else:
    kw = dict(out_dir=work / "out", run_dir=work, extra_paths=[], deny_tokens=[])
    print(VNAME, "+ one comment line:", verdict(work / "out")[0], "| verify", cli("--verify-out", "--out", str(work / "out")), "| formal", drv.make_bundle(dest=work / "f.tgz", partial=False, **kw)[1][:150])
