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
P=E.with_name(E.name.replace("v06","v05"))/"posix"
reg="docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/preregistration_draft.md"
prior,red,green,regpin,pin=("c969bc0b7","a748e9e70","cefa148dd","9c0b7bf48","3dcd5d45f")
tool="scripts/suyoung_3d_wave1h.py"
test="scripts/test_suyoung_3d_wave1h.py"
assert git("rev-parse",pin).decode().strip()=="3dcd5d45f96daae8e69b712a0c807bc61938fed9"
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
assert check["status"]=="CHECK_W1H_OK" and check["tool_version"]=="v0.6"
assert check["plan_sha256"]=="77b8bf06b609ae9008cd111ed5df73100d71420e4a0bc8805e0d4c25ee6f0bb7"
for k in ("physics_result","stage3_go","three_dimensional_go","z_alignment_tested","contact_area_gated"):
    assert check[k] is False
assert check["contact_area_role"]=="diagnostic_only"
for name in ("red","quick","heavy","frozen"):
    lines=(O/(name+".stderr")).read_text(encoding="utf8").splitlines()
    print(name, lines[-3], lines[-1], "warnings", sum("Warning:" in s for s in lines))
for k in ("numbers","streams","legacy","count","trace","probe","boundary","compare","binding"):
    a=(P/(("cmp05" if k=="compare" else k)+".stdout")).read_bytes()
    b=(O/(k+".stdout")).read_bytes()
    u,v=a.splitlines(keepends=True),b.splitlines(keepends=True)
    assert len(u)==len(v)
    print(k,"rows",len(u),"different", [i for i,(r,s) in enumerate(zip(u,v),1) if r!=s])
    if k in ("legacy","probe","boundary"): assert a==b
    if k in ("count","trace"):
        assert u[1:]==v[1:]
for k in ("api","cli"):
    print(k,sha((O/(k+".stdout")).read_bytes()))
old=(O/"api05.stdout").read_bytes().splitlines()
new=(O/"api.stdout").read_bytes().splitlines()
assert len(old)==len(new)
print("added probe differences", [i for i,(r,s) in enumerate(zip(old,new),1) if r!=s])
assert old[5]==new[5] and old[18]==new[18]
print("AUDIT_OK")
