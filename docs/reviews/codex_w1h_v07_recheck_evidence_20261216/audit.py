"""Compare the pinned objects and the recorded runs. No result-tree traversal."""
import ast, hashlib, json, os, subprocess, sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8',newline='\n')
os.environ.update(GIT_NO_LAZY_FETCH="1",GIT_ALLOW_PROTOCOL="file")
def git(*args):
    return subprocess.check_output(["git","-c","safe.directory="+Path.cwd().as_posix(),*args])
def sha(b):
    return hashlib.sha256(b).hexdigest()
E=Path(__file__).resolve().parent
O=E/"posix"
P=E.with_name(E.name.replace("v07","v06"))/"posix"
reg="docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/preregistration_draft.md"
prior,red,green,regpin,pin=("4934665d8","2bb61c9b1","a1bb22b0c","eec6b6ffe","5b0a0ba95")
tool="scripts/suyoung_3d_wave1h.py"
test="scripts/test_suyoung_3d_wave1h.py"
assert git("rev-parse",pin).decode().strip()=="5b0a0ba95f16fbc6e195ff664945f4baeacb3f74"
def blob(ref,name):
    return git("show",ref+":"+name)
def defs(b):
    return {n.name:ast.dump(n) for n in ast.walk(ast.parse(b)) if isinstance(n,ast.FunctionDef)}
for a,b in [(prior,red),(red,green),(green,regpin),(regpin,pin)]:
    subprocess.run(["git","-c","safe.directory="+Path.cwd().as_posix(),"merge-base","--is-ancestor",a,b],check=True)
    print("step",a,b)
    print(git("diff","--numstat",a,b,"--",tool,test,reg).decode(),end="")
    x,y=defs(blob(a,test)),defs(blob(b,test))
    print("tests",sorted(k for k in x.keys()|y.keys() if k.startswith("test_") and x.get(k)!=y.get(k)))
    print("tool/test hashes",sha(blob(b,tool)),sha(blob(b,test)))
x,y=defs(blob(prior,tool)),defs(blob(pin,tool))
print("tool methods changed",sorted(k for k in x.keys()|y.keys() if x.get(k)!=y.get(k)))
assert blob(prior,tool)==blob(red,tool)
assert blob(prior,reg)==blob(red,reg) and blob(pin,reg).startswith(blob(prior,reg))
assert all(blob(green,p)==blob(pin,p) for p in (tool,test))
for line in (O/"pins.sha256").read_text().splitlines():
    val,p=line.split()
    assert p in (tool,test,"scripts/suyoung_3d_wave1g.py","scripts/suyoung_3d_am_benchmark.py","scripts/suyoung_3d_stage4_dev.py","scripts/additives.py")
    assert sha(blob(pin,p))==val==sha(Path(p).read_bytes())
    if p in (tool,test):
        assert val.encode() in blob(pin,reg)
    else:
        assert blob(prior,p)==blob(pin,p)
    print("pin ok",p,val)
for ref in (prior,pin):
    print("data tree",ref,git("rev-parse",ref+":docs/data").decode().strip())
assert git("rev-parse",prior+":docs/data")==git("rev-parse",pin+":docs/data")
# Aggregate name and status only. Never open other tracks.
exclusions=["*rint*","*verdict_results*","*w_ad*","*wad*","*carbon_peel*","*req03*","*stage2b*","*stage_2b*","*.json","*out_w1h*","*watch*","*monitor*"]
print(git("diff","--name-status","--no-renames",prior,pin,"--","scripts",*[
    ":(exclude,icase)"+s for s in exclusions]).decode(),end="")
check=json.loads((O/"check.stdout").read_bytes())
assert check["status"]=="CHECK_W1H_OK" and check["tool_version"]=="v0.7"
assert check["plan_sha256"]=="9854bf4d195f7fffcbca86d7cc26a94575773e0fdd1d993e56296aa791e8bd56"
for k in ("physics_result","stage3_go","three_dimensional_go","z_alignment_tested","contact_area_gated"):
    assert check[k] is False
assert check["contact_area_role"]=="diagnostic_only"
for name in ("red","quick","heavy","frozen"):
    lines=(O/(name+".stderr")).read_text(encoding="utf8").splitlines()
    print(name, lines[-3], lines[-1], "warnings", sum("Warning:" in s for s in lines))
for k in ("api","cli","numbers","streams","legacy","count","trace","probe","boundary","compare","binding"):
    a=(P/(k+".stdout")).read_bytes()
    b=(O/(k+".stdout")).read_bytes()
    u,v=a.splitlines(keepends=True),b.splitlines(keepends=True)
    assert len(u)==len(v)
    print(k,"rows",len(u),"different", [i for i,(r,s) in enumerate(zip(u,v),1) if r!=s])
    if k in ("legacy","probe","boundary"): assert a==b
    if k in ("count","trace"):
        assert u[1:]==v[1:]
for k in ("api","cli","numbers"):
    u=(P/(k+".stdout")).read_bytes().splitlines()
    v=(O/(k+".stdout")).read_bytes().splitlines()
    for i,(r,s) in enumerate(zip(u,v),1):
        if r==s: continue
        if r[:1]!=b"{": continue
        x,y=json.loads(r),json.loads(s)
        diff=sorted(n for n in x.keys()|y.keys() if x.get(n)!=y.get(n))
        print(k,i,y.get("case",""),diff)
        if k=="cli": assert diff==["rc"] and x["rc"]==120 and y["rc"]==2
for k in ("fields","fields06"):
    lines=(O/(k+".stdout")).read_text().splitlines()
    rows={r['test']:r for r in map(json.loads,lines[1:])}
    for n in ("ok","tuple","negative","record-tiny","count-fraction","ratio","unload-map"):
        print(k,n,rows[n].get('both'),rows[n].get('completion'),rows[n].get('exception'))
    assert rows["ok"]["both"] and not rows["negative"]["both"]
    for t in ("source---h1-receipt","source---r101-recomputed-t16"):
        assert rows[t]["rc"]==2 and rows[t]["withheld"]
    assert rows["record-tiny"]["both"]==(k=="fields")
    assert rows["tuple"]["both"]==(k=="fields06")
old=(O/"full06.stdout").read_bytes().splitlines()
new=(O/"pipes.stdout").read_bytes().splitlines()[-6:]
assert len(old)==6 and old[1::2]==new[1::2]
print("nonblocking full differences",[i for i,(r,s) in enumerate(zip(old,new),1) if r!=s])
queue=(O/"queue.stdout").read_text().splitlines()[1:]
print("queue cases",len(queue),"predicate differs",sum(x.endswith("DIFF") for x in queue))
print("AUDIT_OK")
