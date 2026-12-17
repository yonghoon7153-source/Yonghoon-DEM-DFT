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
O=Path(sys.argv[1]) if len(sys.argv)>1 else E/"posix"
reg="docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/preregistration_draft.md"
prior,red,green,regpin,pin=("55fb4ba53","09c033b4b","39a1518eb","7672602ca","d9191cc18")
tool="scripts/suyoung_3d_wave1h.py"
test="scripts/test_suyoung_3d_wave1h.py"
assert git("rev-parse",pin).decode().strip()=="d9191cc183bf9236b2c7ca34ec608611672fbc0e"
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
exclusions=["*rint*","*verdict_results*","*w_ad*","*wad*","*carbon_peel*","*req03*","*stage2b*","*stage_2b*","*.json","*out_w1h*","*watch*","*monitor*","*post_v07*","*t16_w1h*","*stdout*","*detail*","*eval_w1h*"]
print(git("diff","--name-status","--no-renames",prior,pin,"--","scripts",*[
    ":(exclude,icase)"+s for s in exclusions]).decode(),end="")
check=json.loads((O/"check.stdout").read_bytes())
assert check["status"]=="CHECK_W1H_OK" and check["tool_version"]=="v0.8"
assert check["plan_sha256"]=="9854bf4d195f7fffcbca86d7cc26a94575773e0fdd1d993e56296aa791e8bd56"
for k in ("physics_result","stage3_go","three_dimensional_go","z_alignment_tested","contact_area_gated"):
    assert check[k] is False
assert check["contact_area_role"]=="diagnostic_only"
server=reg.rsplit("/",1)[0]+"/v07_fix_evidence_20261216/server_block"
assert git("rev-parse",prior+":"+server)==git("rev-parse",pin+":"+server)
print("server tree",git("rev-parse",pin+":"+server).decode().strip())
for name in ("w1h_v07_block_1_prepare_fix1.txt","w1h_v07_block_4_eval_after_go.txt"):
    assert blob(pin,server+"/"+name)==Path(server,name).read_bytes()
    print(name,sha(blob(pin,server+"/"+name)))
print("A-11 append",len(blob(pin,reg)[len(blob(prior,reg)):].splitlines()))
for p in (tool,test):
    ast.parse(blob(pin,p),feature_version=(3,10))
    print(p,"3.10 grammar OK")
for name in ("red","hybrid","reverse","quick","heavy","frozen"):
    lines=(O/(name+".stderr")).read_text(encoding="utf8").splitlines()
    print(name,lines[-3],lines[-1],"warnings",sum("Warning:" in s for s in lines))
    assert not any("Warning:" in s for s in lines)
    expected={"red":(77,"FAILED (failures=2, errors=2, skipped=2)"),"hybrid":(78,"FAILED (failures=3, errors=2, skipped=2)"),"reverse":(74,"FAILED (failures=1, skipped=2)"),"quick":(78,"OK (skipped=2)"),"heavy":(78,"OK"),"frozen":(20,"OK")}[name]
    assert lines[-3].startswith(f"Ran {expected[0]} tests") and lines[-1]==expected[1]
for tag in ["v07","v08"]:
    rc=(O/tag/"rc.txt").read_text().splitlines()
    assert len(rc)==17 and rc[-1]=="done" and all(x.endswith(" rc=0") for x in rc[:-1])
    print(tag,"16/16")
    assert all(not x.read_bytes() for x in (O/tag).glob("*.stderr"))
    lines=(O/tag/"pipes.stdout").read_text().splitlines()
    print("pipes both closed rc2 empty",sum("closed both" in s and "2 empty" in s for s in lines))
for f in sorted((O/"v07").glob("*.stdout")):
    a,b=f.read_bytes(),(O/"v08"/f.name).read_bytes()
    aa,bb=a.splitlines(keepends=True),b.splitlines(keepends=True)
    diff=[i+1 for i,pair in enumerate(zip(aa,bb)) if pair[0]!=pair[1]]
    print(f.name,len(aa),len(bb),"different common lines",diff)
    if f.stem in ("boundary","cli","numbers","pipes","probe","streams","verify"):assert a==b
    if f.stem in ("binding","compare","count","trace"):assert diff==[1] and aa[1:]==bb[1:]
    if f.stem=="api":
        x,y=json.loads(aa[12]),json.loads(bb[12])
        assert diff==[1,13] and x["case"]=="str-scalar"
        assert dict(x,completion_h1=False,mechanical_h1=False)==y
    if f.stem=="fields":assert diff==[1,7,8,9,10,12,17,18]
    if f.stem=="check":
        x,y=json.loads(a),json.loads(b)
        assert diff==[11,19] and dict(x,tool_version="v0.8",wave1h_tool_sha256=sha(blob(pin,tool)))==y
    if f.stem=="nested_walk":assert diff==[1,5]
a,b=[(O/("paired_"+n+".stdout")).read_bytes().splitlines(keepends=True) for n in ("hybrid","v08")]
assert len(a)==len(b)==30 and [i for i in range(len(a)) if a[i]!=b[i]]==[23]
assert a[23].startswith(b"manifest07 0 GO GO") and b[23].startswith(b"manifest07 2 TECH_ERROR TECH_ERROR ['manifest:manifest_tool_mismatch']")
print("paired plan/vocabulary match; matched tool cases 21/21, subprocess 6/6; old manifest 0 -> 2")
for tag in ("v07","v08"):
    lines=(O/("cases_"+tag+".stdout")).read_text().splitlines()[1:]
    rec=dict(s.split(" ",1) for s in lines)
    print(tag,"probe cases",len(rec))
    for key,raw in rec.items():
        if key.startswith(("record-tiny-","t16-record-","nf-","ds-")):
            item=json.loads(raw)
            assert item["withheld"]==(tag=="v08") and item["m"]==item["t"]==("TECH_ERROR" if tag=="v08" else "GO")
        if key.startswith("bind-") and key!="bind-control" and not key.startswith("bind-badroot"):
            assert json.loads(raw)["status"]==("TECH_ERROR" if tag=="v08" else "OK")
print("OK")
