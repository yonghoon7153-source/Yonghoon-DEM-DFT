"""Review-pin metadata and file-name-only literal search. Run at the review pin."""
import os, subprocess, sys, re, hashlib
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8", newline="\n")
os.environ["GIT_NO_LAZY_FETCH"]="1"
old="a360abd40d009f1641c008b53633dc2d60e81ecd"
pin="7e31387a6182e237e2b3d037970704b3dd774055"
reg="docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md"
readme="docs/data/coating_stage3b0_c0_diag_20261215/README.md"
request="docs/reviews/rebuttal_coat3b0r3_v03_recheck_request_20261216.md"
exclude=[':!**/verdict_results.json',':!**/*rint*',':!**/*Rint*',':!**/*w_ad*',':!**/*wad*',':!**/*carbon_peel*',':!**/*req03*',':!**/*req04*',':!**/*wave1h*',':!**/*14c*',':!docs/reviews/coating_mpm_cluster_stage2b_20261203/results*',':!docs/reviews/*agy*v03*',':!docs/reviews/*agy*recheck*20261216*']
def git(*a, data=None):
    return subprocess.check_output(["git","-c","safe.directory="+Path.cwd().as_posix(),*a],input=data)
def diff(a,b,*args):
    return git("diff","--numstat",a,b,"--",*args,*exclude).decode().strip()
print(old,pin)
print("target scope",diff(old,pin,"scripts/coating_*","scripts/test_coating_*","docs/data",reg,request))
for name in (reg,readme):
    d=git('diff','--no-ext-diff','-U0',old,pin,'--',name)
    print("diff -U0 sha256",hashlib.sha256(d).hexdigest(),name)
    x,y=(git("show",r+":"+name) for r in (old,pin))
    assert Path(name).read_bytes()==y
    if name==readme:
        assert y.startswith(x) and y[len(x):].count(b"\n")==15
        print("README unchanged prefix bytes",len(x),"extra lines",15)
assert not diff(old,pin,"scripts/coating_*","scripts/test_coating_*","docs/data/coating_*",":!"+readme,"docs/reviews/coating_stage3b0_c0_diag_20261215","docs/reviews/coating_stage3b0_r2_run_20261213")
print("frozen coating modules, tests, two runners, geometry and data except README: unchanged")
search=["scripts/coating_*","scripts/test_coating_*","scripts/*coat*","docs/data/coating_*","docs/collab/*coat*","docs/reviews/*coat*",*exclude]
hits=git("grep","-lE",r"""_S404\b|seed["']?[ =:]+404\b|\bs404\b""",pin,"--",*search).decode().splitlines()
prior=git("grep","-lE",r"""_S404\b|seed["']?[ =:]+404\b|\bs404\b""","e61f54f08","--",*search).decode().splitlines()
delta={x.split(":",1)[1] for x in hits}-{x.split(":",1)[1] for x in prior}
assert delta=={readme, request} and len(prior)==11 and len(hits)==13
print("coating filename-only s404 matches e61f54f08 and pin",len(prior),len(hits))
for line in hits:
    print(line.split(":",1)[1])
for f in ("stage3a","stage3b","impact_pilot","stage3b_r2","stage3b0_c0_diag"):
    path="scripts/coating_mpm_"+f+".py"
    b=git("show",pin+":"+path)
    assert Path(path).read_bytes()==b==git("show",old+":"+path)
    print(hashlib.sha256(b).hexdigest(),path)
b=Path(request).read_bytes()
assert b==git("show",pin+":"+request)
assert Path(__file__).with_name("request.py").read_bytes()==b"".join(b.splitlines(keepends=True)[94:191])
print("request code L95-191 byte-identical")
