"""Review-pin metadata and file-name-only literal search. Run at the review pin."""
import os, subprocess, sys, re, hashlib
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8", newline="\n")
os.environ["GIT_NO_LAZY_FETCH"]="1"
old="7e31387a6182e237e2b3d037970704b3dd774055"
pin="b0cc396bd7c748f9ac20b864c930e886a5fa813c"
reg="docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md"
readme="docs/data/coating_stage3b0_c0_diag_20261215/README.md"
request="docs/reviews/rebuttal_coat3b0r3_v04_recheck_request_20261216.md"
exclude=[':!**/verdict_results.json',':!**/*rint*',':!**/*Rint*',':!**/*w_ad*',':!**/*wad*',':!**/*carbon_peel*',':!**/*req03*',':!**/*req04*',':!**/*wave1h*',':!**/*14c*',':!docs/reviews/coating_mpm_cluster_stage2b_20261203/results*',':!docs/reviews/*agy*v03*',':!docs/reviews/*agy*v04*',':!**/*wave1H*',':!**/*W_ad*',':!**/*trackb*']
def git(*a, data=None):
    return subprocess.check_output(["git","-c","safe.directory="+Path.cwd().as_posix(),*a],input=data)
from unittest.mock import patch
from importlib.util import spec_from_file_location, module_from_spec
from pathlib import Path
import os, sys, subprocess
os.environ["GIT_ALLOW_PROTOCOL"]="file"
os.environ["GIT_CONFIG_COUNT"]="1"
os.environ["GIT_CONFIG_KEY_0"]="safe.directory"
os.environ["GIT_CONFIG_VALUE_0"]=str(Path.cwd())
driver=Path("docs/reviews/agy_coat3b0r3_v03_recheck_evidence_20261216/verify_coat3b0r3_v03_recheck.py")

def load(name,path):
    spec=spec_from_file_location(name,path)
    mod=module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

def plus():
    return "\n".join(z[1:] for z in git("diff","-U0",old,pin,"--",reg).decode().splitlines()
                     if z.startswith("+") and not z.startswith("+++"))
def limited_refs():
    # Only the 47 added lines of the target; do not walk other reviews.
    ref=load("ref", "scripts/check_doc_refs.py")
    root=str(Path.cwd())
    shas=ref.known_shas(root)
    assert pin in shas
    got=ref.scan_text(plus(),root,shas,{x[:7] for x in shas},rel=reg)
    # Only check names of prior references, never open any of these blobs.
    paths=sorted(set(got["missing"]))
    assert all(x.startswith("docs/reviews/") and
               ("coat3b0r3" in x or "coating_stage3b0_r3" in x or x.endswith("/findings.json"))
               and "v04" not in x and ".." not in x for x in paths)
    tracked=git("ls-tree","--name-only",pin,"--",*paths).decode().splitlines() if paths else []
    missing=sorted(set(paths)-set(tracked))
    print("scan_text added lines",len(plus().splitlines()),"missing",missing,
          "bad_sha",got["bad_sha"],"bad_hash",got["bad_hash"])
    return int(bool(missing or got["bad_sha"] or got["bad_hash"]))

def scope():
    assert git("merge-base","--is-ancestor",old,pin)==b''
    print("old",old,"new",pin,"parent",git("rev-parse",pin+"^").decode().strip())
    paths=["scripts/coating_*","scripts/test_coating_*","docs/data",
           "docs/reviews/coating_stage3b0_c0_diag_20261215","docs/reviews/coating_stage3b0_r2_run_20261213"]
    assert not git("diff","--name-only",old,pin,"--",*paths,*exclude)
    print("frozen scope unchanged (section 6 exclusions)")
    print(git("diff","--numstat",old,pin,"--",reg,request,*paths,*exclude).decode(),end="")
    for r in (old,pin):
        data=git("show",r+":"+reg)
        print("registration",r[:9],len(data),hashlib.sha256(data).hexdigest())
    for f in (reg,request,readme,driver.as_posix(),driver.with_name(driver.stem+"_output.txt").as_posix()):
        assert Path(f).read_bytes()==git("show",pin+":"+f)
    assert Path(__file__).with_name("request.py").read_bytes()==b"".join(Path(request).read_bytes().splitlines(keepends=True)[79:103])
    print("request.py = L80-103; request, target, C0 README, previous verifier and baseline output match pin")
    return limited_refs()

def replay(previous):
    # The prior driver itself is immutable. Scope S0 searches/refs only.
    # --previous controls only its registration byte input, not code or results.
    hist=git("show",old+":"+reg)
    original=Path.read_bytes
    def read_file(path):
        return hist if previous and path.resolve()==Path(reg).resolve() else original(path)
    v=load("v03",driver)
    original_git=v.run_git
    def selected(*args):
        if args[0]=="grep":
            args=(*args[:args.index("--")+1],"scripts/*coat*","docs/data/coating_*",
                  "docs/collab/*coat*","docs/reviews/*coat*")
        else:
            assert args[0]=="diff" and "--" in args
        return original_git(*args,*exclude)
    run=subprocess.run
    def bounded(argv,*a,**kw):
        if argv[0]==sys.executable and Path(argv[2]).name=="check_doc_refs.py":
            argv=[sys.executable,"-I","-B",str(Path(__file__).resolve()),"--refs"]
        else:
            assert argv[0]=="git"
        return run(argv,*a,**kw)
    with patch.object(Path,"read_bytes",read_file), patch.object(v,"run_git",selected), patch.object(subprocess,"run",bounded):
        return v.main()

if __name__=="__main__":
    arg=sys.argv[1:]
    if arg==["--refs"]: sys.exit(limited_refs())
    if arg==["--scope"]: sys.exit(scope())
    assert arg in ([],["--previous"])
    sys.exit(replay(bool(arg)))
