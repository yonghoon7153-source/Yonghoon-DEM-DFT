"""Check nested C1R on the approved 12c fixture, and count visits without timing."""
from fields import h,t,TextMap,Tagged,log,Decimal,deepcopy,json
from unittest.mock import patch
def binding():
    sealed=json.loads((t.STAGE1_DIR/"post_stage1"/("t16_"+t.G1+".json")).read_text(encoding="utf8"))
    p=h.WAVE1H_REUSE_12C[t.G1]
    for tag,token in (("zero",Decimal("0")),("tiny",Decimal("1e-400")),
                      ("tuple",Tagged(("1e-400",))),("text-as-record",Decimal("1e-400"))):
        y=deepcopy(sealed)
        y["w1h_provenance"]=t._full_provenance(t.G1+".npz",p["npz_sha256"],p["npz_bytes"])
        y["w1h_test_only"]=False
        y["c1r_roll"].update(status="EXACT_FULL_F64",rel_tau2_raw=token,abs_phi_raw=0.0)
        if tag=="text-as-record":
            wrapper=TextMap("CANARY")
            wrapper.get=y["c1r_roll"].get
            wrapper.items=y["c1r_roll"].items
            y["c1r_roll"]=wrapper
        z=h.check_reuse_binding_w1h(sealed,y,arm_name=t.G1)
        log(tag,status=z["status"],reasons=z["reasons"][:4])
def walk():
    base=h.raw_number_code_w1h
    def counter(x):
        nonlocal hits
        hits+=1
        return base(x)
    with patch.object(h,"raw_number_code_w1h",counter):
        for depth in (1,4,8,12,16):
            hits=0
            x=0
            for _ in range(depth):x=[x,x]
            errors=h.raw_number_errors_w1h(x,kind="types")
            log("shared",containers=depth,leaves=hits,errors=len(errors))
        hits=0
        x=[0]; x.append(x)
        log("cycle",errors=h.raw_number_errors_w1h(x,kind="types"),hits=hits)
        hits=0
        y=1
        for _ in range(10000):y=[y]
        log("deep",errors=h.raw_number_errors_w1h(y,kind="types"),hits=hits)
if __name__=="__main__":
    print(h.WAVE1H_TOOL_VERSION)
    binding()
    if h.WAVE1H_TOOL_VERSION=="v0.7":walk()
