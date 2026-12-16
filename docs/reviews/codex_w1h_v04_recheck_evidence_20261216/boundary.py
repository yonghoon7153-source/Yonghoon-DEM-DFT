"""Independent Wave 1H A-6 controls. Synthetic files, no field run, no solver."""
from contextlib import redirect_stdout, redirect_stderr
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from unittest import mock
import io
import json
import math
import subprocess
import sys
import tempfile

sys.path.insert(0, "scripts")
import suyoung_3d_wave1h as h
import suyoung_3d_wave1g as g
import test_suyoung_3d_wave1h as t


def emit(case, **values):
    print(json.dumps(dict(case=case, **values), sort_keys=True, allow_nan=False))


def read(path):
    return json.loads(path.read_bytes())


def exact_product(tb):
    return math.prod(Fraction(str(x["tau2_bulk_fv"])) for x in tb["offsets"])


def verdict(y):
    return [y["mechanical_verdict"], y["transport_verdict"]]


def public_ok(x):
    if isinstance(x, dict):
        return all((k == "rc" and v in (0, 2)) or public_ok(v) for k, v in x.items())
    if isinstance(x, list):
        return all(map(public_ok, x))
    if x is None or type(x) is bool:
        return True
    if not isinstance(x, str) or "CANARY" in x:
        return False
    if x in ("v0.4", "PARTIAL_NPZ_NOT_CHECKED", "diagnostic_only", h.WAVE1H_LABEL, "FULL", "THIS_RUN", "NOT_CHECKED",
             "EVAL_W1H_REFINE_12C_14C", "RUN_TAU2_16", "REFUSED_RUN_STAMP", "TECH_ERROR",
             "WITHHELD_ON_TECH_ERROR", "own_window_each_arm", "stop_report_to_first_author",
             "PASS", "OK", "missing", "invalid", "s101", "s202") or x in h.WAVE1H_NEW_ARMS or x in h.WAVE1H_REUSE_12C:
        return True
    toks = x.split(":")
    while len(toks) > 1 and toks[0] in h.WAVE1H_REASON_SCOPES:
        toks.pop(0)
    return ":".join(toks) in h.WAVE1H_REASON_CODES or ":".join(toks) == "unlisted_reason"


def api():
    rid = "independent_1216"
    aa = t._four_receipts(h, t_h1=4.59, run_id=rid)
    bindings = {a: {"status": "OK", "run_id": rid} for a in (t.G1, t.G3)}
    def ev(stamp):
        return h.evaluate_w1h_refine_12c_14c(*aa, reuse_binding=bindings, reuse_inputs={t.G1: [], t.G3: []},
                                              run_id=stamp, adopted_tools=t._tool_fingerprints())
    r = aa[1]["tau2_geom16"]["offsets"][1]
    for token in ("4.59", "4.5900000000000001", "4.59000001"):
        r["tau2_bulk_fv"] = json.loads(token, parse_float=Decimal)
        y = ev(rid)
        emit("API_decimal", token=token, float_value=float(token), off=h.row_storage_off_precision_w1h(r),
             result=verdict(y), exact_digits=(Fraction(token)*10000).denominator == 1,
             scope=[y["check_scope"], y["run_stamp_scope"]])
    aa[1]["tau2_geom16"]["offsets"][1]["tau2_bulk_fv"] = 4.59
    aa[3]["tau2_geom16"]["w1h_run"]["run_id"] = "previous"
    for stamp in (rid, None):
        y = ev(stamp)
        emit("API_stale", requested=bool(stamp), scope=y["run_stamp_scope"], result=verdict(y))


def heights():
    for c, heights in ((12, ("18.020033", "18.013147")), (14, ("18.01408", "18.007195"))):
        for seed, hh in zip((101, 202), heights):
            vals = []
            for margin in ("-0.000005", "0", "0.000005"):
                z = (Decimal(hh)+Decimal(margin))*c + c//2 + 5
                vals.append(max(18*c+12, math.ceil(z)+4))
            emit("registered_grid", cells=c, seed=seed, z=vals, code=h.WAVE1H_REGISTERED_GRID_Z[c])
            assert set(vals) == {h.WAVE1H_REGISTERED_GRID_Z[c]}
    zf = 7*(1/280)
    z = zf+148.5/280
    for top in (math.nextafter(z, 0), z, math.nextafter(z, 1)):
        rec = t._four_receipts(h)[1]
        tb = rec["tau2_geom16"]
        tb["window_box"] = [zf,top]
        tb["w1h_window"] = h.window_record_w1h(zf,top,nx=280,lx_um=20.)
        n = max(4, round((top-zf)/(1/280)))
        rec.update(z_floor_box=round(zf,6),z_after_load_box=round(top,6),load_target_nz_expected=n)
        for key in ("vox_grid","tau_grid"):
            rec["voxel_load"][key]=[280,280,n]
        meta = dict(z_floor_box=zf,z_after_load=top,nx=280,ny=280)
        errs = (h.check_own_window_w1h(rec,tag="x")+h.check_window_chain_w1h(rec,npz_meta=meta,tag="x")+
                h.check_layers_w1h(rec,npz_meta=meta,tag="x")+h.check_registered_grid_w1h(rec,cells=14,npz_meta=meta,tag="x"))
        emit("half_layer", nz=n, top=top, receipt=rec["z_after_load_box"], errors=errs)
        assert not errs


def cli(root, av, paths):
    def run(args=None):
        out,err = io.StringIO(),io.StringIO()
        with redirect_stdout(out),redirect_stderr(err):
            rc = h.main([str(x) for x in (av if args is None else args)])
        c = json.loads(out.getvalue())
        assert not err.getvalue() and public_ok(c)
        assert not any(word in out.getvalue() for word in ('"GO"','SCIENTIFIC_HOLD','CANARY'))
        y = read(root/"eval.json")
        assert rc == c["rc"]
        if rc:
            assert rc == 2 and verdict(y)==["TECH_ERROR"]*2 and y["numbers_withheld"]
            assert public_ok(y), "non-code in TECH record"
        return rc, y, c
    def field(what):
        return Path(av[av.index(what)+1])
    rc,normal,ok_stdout = run()
    assert rc == 0 and normal["both_go"] and normal["check_scope"]=="FULL"
    emit("CLI_control", scope=[normal["check_scope"], normal["run_stamp_scope"]], result=verdict(normal))
    for key,path in paths.items():
        original=path.read_bytes()
        for kind in ("absent", "old", "sha", "beside"):
            d = json.loads(original)
            refusal = Path(str(path)+".refused.json")
            if kind == "absent":
                del d["w1h_run"]
            if kind == "old":
                d["w1h_run"]["run_id"]="CANARY_prior"
            if kind == "sha":
                d["w1h_run"]["wave1h_tool_sha256"]="0"*64
            if kind == "beside":
                refusal.write_bytes(b"CANARY")
            else:
                path.write_bytes(json.dumps(d).encode())
            rc,y,_=run()
            assert rc==2
            emit("stale",key=key,mutation=kind,rc=rc,reasons=y["tech_reasons"])
            path.write_bytes(original)
            if kind=="beside":
                refusal.unlink()
    i = av.index("--run-id")
    for selected in (av[:i]+av[i+2:],av[:i+1]+["bad\n"]+av[i+2:]):
        rc,y,_=run(selected)
        emit("CLI_stamp",rc=rc,reasons=y["tech_reasons"])
        assert rc==2
    yfile=paths["h2_t16"]
    before=yfile.read_bytes()
    rc,text=t._run_main(h,["RUN_TAU2_16","--arm",t.H2,"--npz",field("--h2-npz"),
                           "--expect-npz-sha256",t._sha(field("--h2-npz")),"--out",yfile])
    refused=Path(str(yfile)+".refused.json")
    rc2,yy,_=run()
    emit("failed_retry",rc=rc,eval_rc=rc2,original_unchanged=yfile.read_bytes()==before,
         refusal=read(refused)["status"],reasons=yy["tech_reasons"])
    assert rc==rc2==2 and public_ok(json.loads(text)) and public_ok(read(refused))
    refused.unlink()
    assert run()[1]["both_go"]
    pf=paths["h1_t16"]
    pr=field("--h1-receipt")
    orig=pf.read_bytes()
    ro=pr.read_bytes()
    for k in (0,1):
        for change in ("window_box","w1h_window","both"):
            tb=json.loads(orig)
            for part,container in (("window_box",tb),("w1h_window",tb["w1h_window"])):
                if change in (part,"both"):
                    wb=container["window_box"]
                    wb[k]=math.nextafter(wb[k],1.)
            pf.write_bytes(json.dumps(tb).encode())
            rc,y,_=run()
            emit("window_ulp",end=k,altered=change,rc=rc,reason=y["tech_reasons"])
            assert rc==2 and any("window_chain" in e for e in y["tech_reasons"])
    pf.write_bytes(orig)
    corrupt=json.loads(ro)
    corrupt.update(label="../CANARY:0.061390",phi_deformed_j_load=.81)
    pr.write_bytes(json.dumps(corrupt).encode())
    rc,y,console=run()
    detail=(root/"eval.detail.json").read_text(encoding="utf8")
    emit("TECH_public",codes_only=public_ok(y) and public_ok(console),raw_in_detail="CANARY" in detail,
         omitted=all(seed["rel_tau2_geom16"] is None for seed in y["seeds"].values()),rc=rc)
    assert rc==2 and "CANARY" in detail
    pr.write_bytes(ro)

    # G1 values are read unchanged. Only H1 below is synthesized. Position 1 is not the origin.
    a=exact_product(json.loads(field("--r101-t16").read_bytes(),parse_float=Decimal))
    offsets=[0]*7+[1,-127,-82,98,112,-108,-60,74,95]
    emit("recipe",g1_product=str(a),h1_four_digit_units=[45900+i for i in offsets])
    before_text=None
    for token in ("4.5899","4.5900","459e-2","4.5899999999999990","4.5899999999999998","4.59"):
        tb=json.loads(orig)
        for r,off in zip(tb["offsets"],offsets):
            v=(45900+off)/10000
            r.update(tau2_bulk_fv=v,sigma_se_rel_fv=round(.3125/v,6))
        if token=="4.5899":
            tb["offsets"][1]["tau2_bulk_fv"]=4.5899
            tb["offsets"][1]["sigma_se_rel_fv"]=round(.3125/4.5899,6)
        tb.update(g.aggregate_tau2_geom16_w1g(tb["offsets"]))
        rec=json.loads(ro)
        rec["voxel_load"].update(tau2_bulk_fv=4.59,sigma_se_rel_fv=round(.3125/4.59,6))
        pr.write_bytes(json.dumps(rec).encode())
        tb["offsets"][1]["tau2_bulk_fv"]="TOKEN"
        text=json.dumps(tb).replace('"TOKEN"',token)
        pf.write_bytes(text.encode())
        if token.endswith("9990"):
            before_text=text
        if token.endswith("9998"):
            assert len(text)==len(before_text) and sum(u!=v for u,v in zip(text,before_text))==1
        unrounded=json.loads(text,parse_float=Decimal)
        loaded,err=h.load_json_strict_w1h(pf)
        assert err is None
        b=exact_product(unrounded)
        c=exact_product(loaded)
        assert a>b and a>c
        # Exactly positive iff transport meets the strict registered threshold.
        gap_raw=b*10**16-a*9**16
        gap_loaded=c*10**16-a*9**16
        valid=(Fraction(token)*10000).denominator==1
        expected="TECH_ERROR" if not valid else ("GO" if gap_raw>0 else "SCIENTIFIC_HOLD")
        rc,y,console=run()
        emit("raw_decimal",token=token,valid_digits=valid,parsed=loaded["offsets"][1]["tau2_bulk_fv"],
             raw_margin=str(gap_raw),parsed_margin=str(gap_loaded),expected=expected,rc=rc,result=verdict(y),
             combined=y["both_go"],tech=y["tech_reasons"],scope=[y["check_scope"],y["run_stamp_scope"]],
             same_console_as_go=console==ok_stdout)
    pf.write_bytes(orig)
    pr.write_bytes(ro)
    assert run()[1]["both_go"]


def console_errors(root):
    # The raw exception text may contain local filesystem details; report only the marker's presence.
    tool=Path("scripts/suyoung_3d_wave1h.py").resolve()
    p=root/"CANARY"
    p.touch()
    for kind in ("RUN_TAU2_16","EVAL_W1H"):
        args=["--arm",t.H1,"--npz","absent.npz"] if kind=="RUN_TAU2_16" else [
            item for role in ("r101","r202","h1","h2")
            for flag in (["receipt","npz","t16","recomputed-t16"] if role[0]=="r" else ["receipt","npz","t16"])
            for item in ("--"+role+"-"+flag,"absent")]
        for destination in ("ordinary.json","CANARY/out.json"):
            r=subprocess.run([sys.executable,"-B",str(tool),kind,*args,"--out",destination],
                             cwd=root,capture_output=True,check=False)
            emit("write_error",cmd=kind,blocked_parent=destination.startswith("CANARY"),rc=r.returncode,
                 stdout_empty=not r.stdout,traceback=b"Traceback" in r.stderr,marker_in_stderr=b"CANARY" in r.stderr)


if __name__=="__main__":
    api()
    heights()
    emit("allowlist",scopes=len(h.WAVE1H_REASON_SCOPES),codes=len(h.WAVE1H_REASON_CODES),
         unknown=h.reason_code_w1h("s101_14c:CANARY=0.061390"))
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)
        argv, pins, files=t._cli_full_setup(h,root)
        with mock.patch.object(h,"WAVE1H_REUSE_12C",pins), mock.patch.object(g,"probe_live_ram_budget",return_value=t.RAM):
            cli(root,argv,files)
        console_errors(root)
