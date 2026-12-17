"""Local v0.7 API re-evaluation. No NPZ substitution or changes to thresholds, tools or receipts."""
import sys, json, hashlib, copy
from pathlib import Path
sys.path.insert(0,str(Path(sys.argv[1])/"scripts"))
import suyoung_3d_wave1h as h
H=Path("docs/data/suyoung_3d_wave1h_12c14c_20261217/return_420783")
P=H/"post_v07"
G=Path("docs/data/suyoung_3d_wave1g_stage1_20261214/return_406783")
pub=json.loads((P/"eval_w1h.json").read_bytes())
detail=json.loads((P/"eval_w1h.detail.json").read_bytes())
adopted,errors=h.verify_manifest_w1h(H/"w1h_manifest_v07.sha256")
assert not errors and adopted==pub["adopted_tools"]==detail["adopted_tools"]
rid=(P/"run_id.txt").read_text().strip()
assert rid==pub["run_id"]==detail["run_id"]
assert pub["plan_sha256"]==h.wave1h_plan_sha256()
assert h.WAVE1H_TOOL_VERSION=="v0.7"
print("version",h.WAVE1H_TOOL_VERSION,"run",rid,"manifest OK, plan",h.wave1h_plan_sha256())
def scan(where,**kw):
    d=h.scan_hygiene_w1h(**kw)
    print(where,d["status"],d["rc"],d["n_violations"])
scan("sealed_content",root_dir=H)
if len(sys.argv)>2:
    tgz=Path(sys.argv[2])
    assert hashlib.sha256(tgz.read_bytes()).hexdigest()=="95b47e28e0b52c45dce5ad8f08e8b46c3eeff880cf7256303ad1efc109ddb5a5"
    import tarfile, tempfile, subprocess, collections
    def cli(path,want):
        p=subprocess.run([sys.executable,"-B",h.__file__,"HYGIENE_CHECK","--tgz",str(path)],capture_output=True)
        assert p.returncode==want
        summary=json.loads(p.stdout)
        assert summary["rc"]==want
        kinds=collections.Counter(v.split(":")[0] for v in summary["violations"])
        assert kinds==({"member_uname":78,"member_gname":78} if want else {})
        # Emit only counts. No raw violations, owner/group values or archive in the evidence.
        print("archive" if want else "neutral control",summary["status"],p.returncode,summary["n_violations"],dict(sorted(kinds.items())))
    cli(tgz,2)
    with tempfile.TemporaryDirectory() as tmp:
        dst=Path(tmp)/tgz.name
        def inventory(path):
            with tarfile.open(path,"r:gz") as tf:
                return [(m.name,m.type,hashlib.sha256(tf.extractfile(m).read()).digest() if m.isfile() else None) for m in tf]
        with tarfile.open(tgz,"r:gz") as src,tarfile.open(dst,"w:gz") as tar:
            for m in src:
                n=copy.deepcopy(m)
                n.uname=n.gname=""
                n.uid=n.gid=0
                for key in ("uid","gid","uname","gname"):
                    n.pax_headers.pop(key,None)
                assert m.isfile() or m.isdir()
                tar.addfile(n,src.extractfile(m) if m.isfile() else None)
        assert len(inventory(dst))==78 and inventory(dst)==inventory(tgz)
        cli(dst,0)
def load(p,kind):
    obj,twin,err=h.load_json_strict_twin_w1h(p)
    assert err is None
    assert not h.raw_number_errors_w1h(twin,kind=kind)
    assert not h.raw_rows_off_precision_w1h(twin,kind=kind)
    assert not p.with_name(p.name+".refused.json").exists()
    return obj
ri,rb={},{}
recs=[]
for tag,n,m in h.WAVE1H_SEED_PAIRS:
    a=G/"out_wave1g"/(n+".json")
    b=H/"inputs"/("t16_"+n+".json")
    ri[n]=h.verify_reuse_12c_inputs(n,receipt_path=a,t16_path=b)
    t=load(b,"t16")
    recomp=load(P/("t16_recompute_"+n+".json"),"recomputed_t16")
    rb[n]=h.check_reuse_binding_w1h(t,recomp,arm_name=n,adopted_tools=adopted,run_id=rid)
    assert ri[n]==[] and rb[n]["status"]=="OK" and rb[n]==detail["reuse_binding"][n]
    assert h.check_reuse_binding_w1h(t,recomp,arm_name=n,adopted_tools=adopted,run_id=rid+"x")["status"]=="TECH_ERROR"
    print(tag,"reuse/input",ri[n],rb[n]["status"],rb[n]["n_fields_compared"],"mismatched run refused")
    recs.extend([h.assemble_eval_input_w1h(load(a,"receipt"),t),
                 h.assemble_eval_input_w1h(load(H/"out_w1h"/(m+".json"),"receipt"),load(P/("t16_"+m+".json"),"t16"))])
def evaluate(a,d):
    return h.evaluate_w1h_refine_12c_14c(*a,reuse_inputs=ri,reuse_binding=rb,adopted_tools=adopted,input_errors={},run_id=rid,detail_sink=d)
sink={}
got=evaluate(recs,sink)
def leaves(x,p=""):
    if type(x)==dict and x:
        for k,v in x.items():yield from leaves(v,p+"/"+k)
    elif type(x)==list and x:
        for i,v in enumerate(x):yield from leaves(v,p+"/"+str(i))
    else:yield p,json.dumps(x,allow_nan=False)
for label,v,r in (("published",got,pub),("detail",sink,detail)):
    a,b=dict(leaves(v)),dict(leaves(r))
    assert set(a)==set(b)
    diff={k for k in a if a[k]!=b[k]}
    print(label,"leaves",len(a),"equal",len(a)-len(diff),"different",sorted(diff))
    for k in sorted(diff):
        if k.endswith("check_scope"):
            assert a[k]=='"PARTIAL_NPZ_NOT_CHECKED"' and b[k]=='"FULL"'
        elif "/npz_checked/" in k:
            assert a[k]=="false" and b[k]=="true"
        else:print("delta",k,str(a[k])[:80],str(b[k])[:80])
    assert len(diff)==9 and all("/npz_checked/" in k or k=="/check_scope" for k in diff)
    print(label,v["check_scope"],v["mechanical_verdict"],v["transport_verdict"],v["mech_reasons"],v["tech_reasons"],v["next_step"])
assert h._public_eval_record_w1h(detail)==pub
print("sealed detail -> publication exact")
assert got["tech_reasons"]==got["transport_reasons"]==[] and got["mech_reasons"]==["s202:d_f_am"]
assert got["mechanical_verdict"]=="SCIENTIFIC_HOLD" and got["transport_verdict"]=="GO" and not got["both_go"]
assert got["run_stamp_scope"]=="THIS_RUN" and not got["numbers_withheld"]
# Small calibrated mechanical controls on in-memory copies only.
for token,want in [(0.5799,"GO"),(0.5800,"SCIENTIFIC_HOLD"),(0.5801,"SCIENTIFIC_HOLD")]:
    x=copy.deepcopy(recs)
    x[3]["f_am_top_hold_end"]=token
    v=evaluate(x,{})
    print("synthetic H2",token,v["mechanical_verdict"],v["transport_verdict"],v["tech_reasons"],v["mech_reasons"])
    assert v["mechanical_verdict"]==want and v["transport_verdict"]=="GO" and not v["tech_reasons"]
print("OK")
