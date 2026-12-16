"""Independent checks of the v0.5 input and publication boundary. Synthetic H arms only."""
from contextlib import redirect_stdout, redirect_stderr
from decimal import Decimal as D
from fractions import Fraction as F
from pathlib import Path
from unittest.mock import patch
from copy import deepcopy
import tempfile, io, sys, json, math
import numpy as np

sys.path.insert(0,"scripts")
import suyoung_3d_wave1h as h
import suyoung_3d_wave1g as g
import test_suyoung_3d_wave1h as t

def log(case,**data):
    print(json.dumps(dict(case=case,**data),sort_keys=True,allow_nan=False))
def verdict(v):
    return dict(gates=[v["mechanical_verdict"],v["transport_verdict"]],both_go=v["both_go"],
                next=v['next_step'],codes=v['tech_reasons'],scope=v['check_scope'],run=v['run_stamp_scope'])
def evaluate(argv,root):
    with redirect_stdout(io.StringIO()) as out,redirect_stderr(io.StringIO()) as err:
        rc=h.main(argv)
    pub=(root/"eval.json").read_bytes()
    assert not err.getvalue() and "CANARY" not in out.getvalue() and b"CANARY" not in pub
    v=json.loads(pub)
    assert v["physics_result"] is v["stage3_go"] is v["three_dimensional_go"] is False
    assert v["contact_area_role"]=="diagnostic_only" and v["contact_area_gated"] is False
    assert rc==json.loads(out.getvalue())["rc"]
    return dict(rc=rc,**verdict(v))
def cases(root,argv):
    def src(key):
        return Path(argv[argv.index("--"+key)+1])
    def literal(key,token,meta=False):
        f=src("h1-receipt")
        old=f.read_bytes()
        rec=json.loads(old)
        if meta:
            rec["CANARY"]={"extra":["TOKEN"]}
        else:
            rec[key]="TOKEN"
        raw=json.dumps(rec).replace('"TOKEN"',token)
        f.write_bytes(raw.encode())
        try:
            _,twin,err=h.load_json_strict_twin_w1h(f)
            assert not err
            result=evaluate(argv,root)
            typed=twin[key] if not meta else twin["CANARY"]["extra"][0]
            log("CLI",key=key,token=token,twin=type(typed).__name__,short=repr(float(token)),
                same=D(repr(float(token)))==D(token),**result)
            return result
        finally:
            f.write_bytes(old)
    ctl=evaluate(argv,root)
    assert ctl['both_go'] and ctl['scope']=='FULL'
    log("control",**ctl)
    pairs=[('1000000000000000100','1000000000000000100.0','10000000000000001e2'),
           ('1000000000000000128','1000000000000000128.0','1000000000000000128e0'),
           ('100000000000000000000000','1e23'),('9007199254740993','9007199254740993.0'),
           ('1','1.00','1e0')]
    for tokens in pairs:
        assert len(set(map(D,tokens)))==1
        for token in tokens:
            literal('w_ext_load',token)
    for tok in ('1000000000000000100','1000000000000000100.0','-1e-400','0e-400'):
        literal('extra',tok,True)
    for tok in ('-1e-400','-0','-0.00','0.0099990000','9999e-6','0.01'):
        literal('ke_am_over_wext_target',tok)
    # Capture the real call made for the control, with file identity checks and reuse proofs.
    with patch.object(h,'evaluate_w1h_refine_12c_14c',wraps=h.evaluate_w1h_refine_12c_14c) as fun:
        assert evaluate(argv,root)==ctl
        rawargs,kw=fun.call_args
    assert not kw['input_errors']
    def direct(label,change,token):
        a=deepcopy(rawargs)
        change(a[1],token)
        extra=dict(kw,detail_sink={})
        with patch.object(g,'_check_arm_mechanical',wraps=g._check_arm_mechanical) as mech, \
             patch.object(g,'classify_w1g_arm_completion',wraps=g.classify_w1g_arm_completion) as status, \
             patch.object(g,'_tau2_pair_rel_w1g',wraps=g._tau2_pair_rel_w1g) as tau:
            y=h.evaluate_w1h_refine_12c_14c(*a,**extra)
        v=verdict(y)
        assert 'CANARY' not in json.dumps(v)
        log("API",field=label,source=str(token),kind=type(token).__name__,float64=repr(float(token)),
            raw=h.raw_number_code_w1h(token),mechanical_read=any(c.args[0] is a[1] for c in mech.call_args_list),
            completion_read=any(c.args[1] is a[1] for c in status.call_args_list),
            tau_calls=[call.kwargs['prefix'] for call in tau.call_args_list],
            detail_rel=extra['detail_sink']['seeds']['s101']['rel_tau2_geom16'] is not None,**v)
    ke="ke_am_over_wext_target"
    def set_ke(obj,value):
        obj[ke]=value
    print("longdouble mantissa:",np.finfo(np.longdouble).nmant)
    for val in [D("-1e-400"),D("0.0100"),D("0"),F(1,1000),np.array(D("-1e-400"))]:
        direct(ke,set_ke,val)
    if np.finfo(np.longdouble).nmant>52:
        for tok in ('-1e-400','-1e-6','0.0099999999999999999','0.01'):
            v=np.longdouble(tok)
            assert v<0 if tok.startswith('-') else v>0
            direct(ke,set_ke,v)
    for val in [D("0.3000"),.30]:
        direct("target_gpa",lambda o,x:o.update(target_gpa=x),val)
    for val in [1000000000000000100,D('1000000000000000100.0')]:
        direct("w_ext_load",lambda o,x:o.update(w_ext_load=x),val)
    # Exact transport tie at 4.59/5.10, then a change of one row only.
    rid=t.TEST_RUN_ID
    for num in [4.59,D("4.5900000000000001"),np.longdouble("4.5900000000000001"),
                np.array(D("4.5900000000000001"))]:
        a=t._four_receipts(h,t_h1=4.59,run_id=rid)
        row=a[1]["tau2_geom16"]["offsets"][1]
        row["tau2_bulk_fv"]=num
        y=h.evaluate_w1h_refine_12c_14c(*a,reuse_binding={z:dict(status="OK",run_id=rid) for z in (t.G1,t.G3)},
             reuse_inputs={t.G1:[],t.G3:[]},run_id=rid)
        log("API row",value=str(num),type=type(num).__name__,float64=repr(float(num)),
            off=h.row_storage_off_precision_w1h(row),**verdict(y))
    assert evaluate(argv,root)==ctl
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)
        av,pins,_=t._cli_full_setup(h,root)
        with patch.object(h,"WAVE1H_REUSE_12C",pins),patch.object(g,"probe_live_ram_budget",return_value=t.RAM):
            cases(root,av)
