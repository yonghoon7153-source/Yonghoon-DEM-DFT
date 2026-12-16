"""V04 Q1-Q4. All H records are synthetic. Outputs omit local names and raw exception streams."""
import contextlib
from decimal import Decimal
from fractions import Fraction as F
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest import mock

sys.path.insert(0, "scripts")
import test_suyoung_3d_wave1h as t
import suyoung_3d_wave1h as h
import suyoung_3d_wave1g as g


def log(kind, **v):
    print(json.dumps(dict(case=kind, **v), sort_keys=True, allow_nan=False))


def literal(rec, key, token):
    rec[key] = "_number_"
    src = json.dumps(rec)
    assert src.count('"_number_"') == 1
    return src.replace('"_number_"', token).encode()


def main_eval(root, args):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = h.main(args)
    assert err.getvalue() == ""
    console = json.loads(out.getvalue())
    assert rc == console["rc"] and "CANARY" not in out.getvalue()
    assert not any(word in out.getvalue() for word in ('"GO"', "SCIENTIFIC_HOLD"))
    pub = json.loads((root/"eval.json").read_bytes())
    detail = json.loads((root/"eval.detail.json").read_bytes())
    assert pub["physics_result"] is pub["stage3_go"] is pub["three_dimensional_go"] is False
    assert pub["contact_area_gated"] is False and pub["contact_area_role"] == "diagnostic_only"
    if rc == 2:
        assert pub["numbers_withheld"] and not pub["both_go"]
        assert pub["mechanical_verdict"] == pub["transport_verdict"] == "TECH_ERROR"
        assert all(r["rel_tau2_geom16"] is None for r in pub["seeds"].values())
    return rc, pub, detail


def exact_ok(key, token, left):
    # Independent decimal rational test for the one varied number. All other gates pass at baseline.
    x = F(token)
    if key.startswith("ke_"):
        return 0 <= x < F("0.01")
    ref = F(left[key])
    if key.startswith("p_"):
        # Only one plate moves. Its mate has passed, so the mean satisfies the same bound if both pass.
        return abs(x-F("0.30")) < F("0.045") and abs(x-ref) < F("0.03")
    return abs(x-ref) < F("0.01" if key.startswith("phi") else "0.05")


def mechanical(root, args):
    paths = lambda name: Path(args[args.index("--" + name + "-receipt")+1])
    for side, fixed in [("h1","r101"), ("h2","r202")]:
        src = paths(side)
        orig = src.read_bytes()
        left = json.loads(paths(fixed).read_bytes(), parse_float=str)
        tests = {
            "ke_am_over_wext_target": ["-0.000001", "-3e-324", "-1e-324", "-0.0", "0", "0.009999",
                                        "0.0099999999999999999","0.01","0.010001"],
            "ke_se_over_wext_target": ["-1e-324","0.0099999999999999999"],
        }
        for key in ("phi_deformed_j_load","f_am_top_hold_end","p_top_at_target_gpa",
                    "p_bot_at_target_gpa","p_top_hold_last25_gpa","p_bot_hold_last25_gpa"):
            step = Decimal("0.01" if key.startswith("phi") else "0.05" if key.startswith("f_") else "0.03")
            b = Decimal(left[key]) + step
            if key.startswith("p_"):
                b = min(b, Decimal("0.345"))
            tests[key] = [str(b-Decimal("0.00001")),str(b-Decimal("1e-19")),str(b),str(b+Decimal("1e-19"))]
        for key, tokens in tests.items():
            for token in tokens:
                src.write_bytes(literal(json.loads(orig),key,token))
                raw = json.loads(src.read_bytes(),parse_float=str,parse_int=str)[key]
                assert raw == token
                rc,pub,_ = main_eval(root,args)
                expected = exact_ok(key,token,left)
                approx = exact_ok(key,str(float(token)),left)
                log("mechanical", side=side, key=key, token=token, parsed=str(float(token)),
                    base=left[key] if not key.startswith("ke_") else None,
                    source_ok=expected, float_ok=approx, rc=rc, both_go=pub["both_go"],
                    scope=pub["check_scope"], stamp=pub["run_stamp_scope"],
                    mechanical=pub["mechanical_verdict"], transport=pub["transport_verdict"],
                    reason=pub["tech_reasons"]+pub["mech_reasons"], next_step=pub["next_step"])
                assert rc==0 and pub["check_scope"]=="FULL" and pub["run_stamp_scope"]=="THIS_RUN"
                assert pub["transport_verdict"]=="GO" and pub["both_go"]==approx
                assert not pub["tech_reasons"]
        src.write_bytes(orig)
        assert main_eval(root,args)[1]["both_go"]


def rows(root, args):
    for role in ("h1-receipt","h2-receipt","h1-t16","h2-t16","r101-recomputed-t16","r202-recomputed-t16",
                 "r101-receipt","r202-receipt","r101-t16","r202-t16"):
        path = Path(args[args.index("--"+role)+1])
        orig = path.read_bytes()
        tag = "s101" if role.startswith(("h1","r101")) else "s202"
        for key in ("tau2_bulk_fv","phi_se_voxel","sigma_se_rel_fv"):
            obj = json.loads(orig)
            row = obj["voxel_load"] if role.endswith("receipt") else obj["offsets"][11]
            v = row[key]
            assert v > 0
            tok = str(Decimal(str(v))+Decimal("1e-24"))
            assert float(tok)==v
            row[key] = "_raw_"
            source = json.dumps(obj).replace('"_raw_"',tok).encode()
            path.write_bytes(source)
            with mock.patch.object(h, "read_npz_identity_w1h", wraps=h.read_npz_identity_w1h) as track:
                rc,pub,detail = main_eval(root,args)
            codes = pub["tech_reasons"]
            seed = detail["seeds"][tag]
            log("source_row", role=role, key=key, rc=rc, scope=pub["check_scope"], checked=pub["npz_checked"],
                identity_calls=track.call_count, binding=pub["reuse_binding"][t.G1 if tag=="s101" else t.G3]["status"],
                detail_rel_present=seed["rel_tau2_geom16"] is not None, codes=codes)
            assert rc==2 and any("row_storage_raw_off_precision" in x for x in codes)
            if "recomputed" in role:
                assert any("reuse_binding_not_ok" in x for x in codes)
            else:
                assert pub["check_scope"]=="PARTIAL_NPZ_NOT_CHECKED" and seed["rel_tau2_geom16"] is None
            path.write_bytes(orig)
    assert main_eval(root,args)[1]["both_go"]


def api():
    for v in (Decimal("45900e-4"),Decimal("4.5900000000000001"),F(459,100),"4.59",False,4.59):
        rid = "independent"
        rec = t._four_receipts(h, t_h1=4.59, run_id=rid)
        rec[1]["tau2_geom16"]["offsets"][15]["tau2_bulk_fv"] = v
        sink = {}
        with mock.patch.object(g, "_tau2_pair_rel_w1g", wraps=g._tau2_pair_rel_w1g) as pair:
            y = h.evaluate_w1h_refine_12c_14c(*rec, reuse_binding={a:dict(status="OK",run_id=rid) for a in (t.G1,t.G3)},
                reuse_inputs={t.G1:[], t.G3:[]}, run_id=rid, detail_sink=sink)
        calls = [c.kwargs["prefix"] for c in pair.call_args_list]
        present = sink["seeds"]["s101"]["rel_tau2_geom16"] is not None
        valid = isinstance(v,(float,Decimal)) and not isinstance(v,bool) and (F(str(v))*10000).denominator==1
        log("api", token=repr(v), valid=valid, transport_calls=calls, detail_rel_present=present,
            verdict=y["transport_verdict"], codes=y["tech_reasons"])
        assert (calls==["s101:","s202:"] and present and y["transport_verdict"]=="SCIENTIFIC_HOLD") if valid else (
            calls==["s202:"] and not present and y["transport_verdict"]=="TECH_ERROR")


def outputs(root):
    tool = Path("scripts/suyoung_3d_wave1h.py").resolve()
    cmd = [sys.executable, "-B", str(tool)]
    (root/"CANARY").write_bytes(b"x")
    eval_args = [arg for side in ("r101","r202","h1","h2")
                 for flag in (["npz","receipt","t16","recomputed-t16"] if side.startswith("r") else ["npz","receipt","t16"])
                 for arg in ("--"+side+"-"+flag,"missing")]
    for step,args in [("EVAL_W1H",eval_args),("RUN_TAU2_16",["--arm",t.H1,"--npz","missing.npz"])]:
        for dest in ("CANARY/x.json", ".", ""):
            r = subprocess.run([*cmd,step,*args,"--out",dest],cwd=root,capture_output=True)
            data = json.loads(r.stdout) if r.stdout else {}
            log("path", step=step, dest=dest, rc=r.returncode, status=data.get("status"),
                code=data.get("reason_codes"), traceback=b"Traceback" in r.stderr,
                path_in_err=os.fsencode(str(tool)) in r.stderr, empty_stderr=not r.stderr)
    # Reader goes away before a buffered stdout flush. Do not emit the interpreter's exception text.
    rd, wr = os.pipe()
    os.close(rd)
    try:
        r = subprocess.run([*cmd,"--check-w1h"],cwd=root,stdout=wr,stderr=subprocess.PIPE)
    finally:
        os.close(wr)
    log("pipe", rc=r.returncode, fixed=b"OUTPUT_WRITE_FAILED" in r.stderr,
        finalization=b"Exception ignored" in r.stderr, has_path=os.fsencode(str(tool)) in r.stderr)


if __name__=="__main__":
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        args, pins, _ = t._cli_full_setup(h,root)
        with mock.patch.object(h,"WAVE1H_REUSE_12C",pins), mock.patch.object(g,"probe_live_ram_budget",return_value=t.RAM):
            assert main_eval(root,args)[1]["both_go"]
            mechanical(root,args)
            rows(root,args)
        api()
        outputs(root)
