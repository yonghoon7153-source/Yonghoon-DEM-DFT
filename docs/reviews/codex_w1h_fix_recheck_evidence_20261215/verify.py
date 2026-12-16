"""W1H v0.2, local files and synthetic evaluator cases only. No particle integration."""
import contextlib
import io
import json
import math
import random
import sys
import tempfile
from copy import deepcopy
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, "scripts")
import suyoung_3d_wave1g as g
import suyoung_3d_wave1h as h
import test_suyoung_3d_wave1h as t


def emit(case, **fields):
    print(json.dumps(dict(case=case, **fields), sort_keys=True, allow_nan=False))


def cli(*argv):
    data = io.StringIO()
    with contextlib.redirect_stdout(data):
        rc = h.main([str(v) for v in argv])
    return rc, json.loads(data.getvalue())


def exact_row(row):
    # Cross multiply in half-ULPs of the three registered decimal formats.
    a, b, c = (Fraction(str(row[key])) * (10 ** n) for key, n in (
        ("phi_se_voxel", 5), ("sigma_se_rel_fv", 6), ("tau2_bulk_fv", 4)))
    if any(v.denominator != 1 for v in (a, b, c)):
        return "off_precision"
    a, b, c = int(a), int(b), int(c)
    if max(0, 2*a-1)*200000 > (2*c+1)*(2*b+1) or (2*c-1)*(2*b-1) > (2*a+1)*200000:
        return "disjoint"
    return "overlap"


def row_controls():
    rng = random.Random(1215)
    ok = mismatches = 0
    for _ in range(2048):
        p, s = rng.uniform(.18,.45), rng.uniform(.02,.15)
        a, b = round(p,5), round(s,6)
        lo, hi = (a-.000005)/(b+.0000005), (a+.000005)/(b-.0000005)
        for v in (p/s, hi, hi+.0001, lo, lo-.0001):
            row = dict(se_percolating=True, fv_converged=True, phi_se_voxel=a,
                       sigma_se_rel_fv=b, tau2_bulk_fv=round(v,4))
            actual = h.row_storage_consistent_w1h(row)
            ok += int(actual)
            mismatches += int(actual != (exact_row(row)=="overlap"))
    emit("integer_interval_reference", checks=10240, accepted=ok, mismatches=mismatches)
    assert mismatches == 0
    files = sorted(t.STAGE1_DIR.glob("out_wave1g/w1g_m3_*.json"))
    files += sorted(t.STAGE1_DIR.glob("post_stage1/t16_w1g*.json"))
    files.append(Path("docs/data/suyoung_3d_wave1f_20261211/tau2_geom16_all8.json"))
    counts = {"F":0, "G":0}
    for f in files:
        stack = [json.loads(f.read_bytes())]
        while stack:
            x = stack.pop()
            if isinstance(x, list):
                stack.extend(x)
            elif isinstance(x, dict):
                stack.extend(x.values())
                if (x.get("se_percolating") is True and x.get("fv_converged") is True
                        and {"phi_se_voxel","sigma_se_rel_fv","tau2_bulk_fv"} <= x.keys()):
                    assert exact_row(x)=="overlap" and h.row_storage_consistent_w1h(x) is True
                    counts["F" if f==files[-1] else "G"] += 1
    emit("sealed_compatible", counts=counts)


def run(root):
    t._write_manifest(root/"manifest")
    tools, errs = h.verify_manifest_w1h(root/"manifest")
    assert not errs
    binding, pins, ref = {}, {}, []
    for arm in (t.G1,t.G3):
        spec = h.WAVE1H_REUSE_12C[arm]
        rp, tp = [Path(spec[k]) for k in ("sealed_receipt_relpath","sealed_t16_relpath")]
        rc, check = cli("VERIFY_REUSE","--arm",arm,"--receipt",rp,"--t16",tp)
        pins[arm] = check["errors"]
        assert not pins[arm] and rc==0 and check["status"]=="PARTIAL_OK_NPZ_NOT_CHECKED"
        receipt, sealed = (h.load_json_strict_w1h(f)[0] for f in (rp,tp))
        ref.append(h.assemble_eval_input_w1h(receipt, sealed))
        # Dry replay. External original 12c NPZ is not supplied.
        replay = deepcopy(sealed)
        replay.update(w1h_test_only=False, w1h_provenance=t._full_provenance(
            arm+".npz", spec["npz_sha256"], spec["npz_bytes"]))
        binding[arm] = h.check_reuse_binding_w1h(sealed,replay,arm_name=arm,adopted_tools=tools)
        assert binding[arm]["status"]=="OK"
        emit("binding_replay", seed=spec["seed"], scope=check["status"],
             n=binding[arm]["n_fields_compared"], binding=binding[arm]["status"])
    p, q = root/"H1.npz", root/"H2.npz"

    def make(value=4.9, bottom=None):
        _, x, _, y = t._four_receipts(h, t_h1=value)
        for r,path in ((x,p),(y,q)):
            r["grid"][2] = 269
            z = bottom if path==p and bottom is not None else r["z_floor_box"]
            top = r["z_after_load_box"]
            t._write_state_npz(path,r,z_floor=z)
            t._link_npz(r,path)
            r["z_after_load_box"]=round(top,6)
            r["z_floor_box"]=round(r["z_floor_box"],6)
            r["dx_um"]=round(1/14,5)
            tb=r["tau2_geom16"]
            tb["window_box"]=[z,top]
            tb["w1h_window"]=h.window_record_w1h(z,top,nx=280,lx_um=20.)
            tb.update(g.aggregate_tau2_geom16_w1g(tb["offsets"]))
        return [deepcopy(ref[0]), x, deepcopy(ref[1]), y]

    def evaluate(arms):
        # Use the same strict loader and origin check as EVAL_W1H for synthetic H.
        files = t._write_14c_files(root,arms[1],arms[3])
        recs=list(arms)
        for i,tag in ((1,"h1"),(3,"h2")):
            recs[i]=h.assemble_eval_input_w1h(*[h.load_json_strict_w1h(f)[0] for f in files[tag]])
        return h.evaluate_w1h_refine_12c_14c(*recs,reuse_binding=binding,reuse_inputs=pins,
                    npz_h1=p,npz_h2=q,ram_preflight_override=t.RAM,adopted_tools=tools)

    def report(tag, arms, **extra):
        r=evaluate(arms)
        emit(tag, scope=r["check_scope"], M=r["mechanical_verdict"], T=r["transport_verdict"],
             both_go=r["both_go"], tech=r["tech_reasons"], rel=r["seeds"]["s101"]["rel_tau2_geom16"], **extra)
        return r

    a=make()
    assert report("clean",a)["both_go"]
    for first,last in ((.799,.785),(.785,.799)):
        files=t._write_14c_files(root,a[1],a[3])
        f=files["h2"][0]
        rec=json.loads(f.read_bytes())
        del rec["phi_deformed_j_load"]
        f.write_text(json.dumps(rec)[:-1]+f',"phi_deformed_j_load":{first},"phi_deformed_j_load":{last}'+'}',encoding="utf-8")
        _,reason=h.load_json_strict_w1h(f)
        rc,res=cli(*t._eval_cli_argv(root,files,manifest=root/"manifest"))
        detected="s202_14c:receipt:json_duplicate_key" in res["tech_reasons"]
        emit("duplicate",first=first,reason=reason,cli_rc=rc,explicit_reason=detected)
        # Other inputs (external states) absent: the exit code alone is not the proof.
        assert reason=="json_duplicate_key" and rc==2 and detected
    for payload in ('{"n":[{"a":1,"\\u0061":2}]}','[1e400]','[NaN]'):
        f.write_text(payload,encoding="utf-8")
        emit("loader",payload=payload,reason=h.load_json_strict_w1h(f)[1])
    n=0
    for i in range(4):
        for k in h.WAVE1H_REQUIRED_GATE_FIELDS:
            for v in ("absent",None,True,"0.1",float("nan"),float("inf"),[],{}):
                b=deepcopy(a)
                if v=="absent":
                    del b[i][k]
                else:
                    b[i][k]=v
                y=t._eval4(h,*b)
                assert y["mechanical_verdict"]==y["transport_verdict"]=="TECH_ERROR"
                assert any("required_field:"+k in e for e in y["tech_reasons"])
                n+=1
    emit("required_fields", count=n,all_tech=True)
    for k in ("mu_se_se","mu_am_am","arch","damp_load_dev_zeta"):
        b=deepcopy(a)
        b[1][k]="cpu" if k=="arch" else .125
        assert report("constant_"+k,b)["mechanical_verdict"]=="TECH_ERROR"
    b=deepcopy(a)
    b[1]["phi_deformed_j_load"]=.81
    del b[3]["ke_am_over_wext_target"]
    y=evaluate(b)
    emit("technical_metadata",M=y["mechanical_verdict"],T=y["transport_verdict"],
         delta_in_reasons=any("0.061390" in e for e in y["mech_reasons"]))
    b=deepcopy(a)
    b[1]["label"]="../CANARY"
    y=evaluate(b)
    emit("refusal", tech=y["mechanical_verdict"],canary_in_reasons=any("CANARY" in e for e in y["tech_reasons"]))

    # First control: sealed s101 vs synthetic H1. Only a single non-origin field changes.
    b=make(4.59)
    tb=b[1]["tau2_geom16"]
    for i,v in enumerate((4.5762,4.5819,4.6122),1):
        tb["offsets"][i].update(tau2_bulk_fv=v,sigma_se_rel_fv=round(.3125/v,6))
    tb.update(g.aggregate_tau2_geom16_w1g(tb["offsets"]))
    def product(rec):
        return math.prod(Fraction(str(row["tau2_bulk_fv"])) for row in rec["tau2_geom16"]["offsets"])
    pa=product(b[0])
    for v in (4.5762,4.57620001,4.5762):
        row=tb["offsets"][1]
        row["tau2_bulk_fv"]=v
        pb=product(b[1])
        report("precision",b,value=v,producer_4dp=round(v,4),row_check=h.row_storage_consistent_w1h(row),
               oracle=exact_row(row), mean_field=tb["tau2_geom16"],exact_pass=min(pa,pb)*10**16>max(pa,pb)*9**16)
    b=make(4.59)
    tb=b[1]["tau2_geom16"]
    for v in (4.5902,4.59022):
        row=tb["offsets"][1]
        row.update(tau2_bulk_fv=v,sigma_se_rel_fv=.06808)
        tb.update(g.aggregate_tau2_geom16_w1g(tb["offsets"]))
        report("precision_refreshed",b,value=v,producer_4dp=round(v,4),oracle=exact_row(row))
    # Second control: NPZ, its hashes, and the independently recorded window stay fixed per pair.
    for z in (.025,.026,.027):
        b=make(bottom=z)
        tb=b[1]["tau2_geom16"]
        meta, errs=h.read_npz_identity_w1h(p)
        assert not errs
        for bot in ([z,.025] if z!=.025 else [z]):
            tb["window_box"][0]=bot
            report("floor",b,npz=meta["z_floor_box"],t16=bot,record=tb["w1h_window"]["window_box"][0],
                   nz_npz=h.bed_layers_w1h(meta["z_floor_box"],meta["z_after_load"],280),
                   nz_t16=h.bed_layers_w1h(*tb["window_box"],280),
                   delta_dx=round(280*(z-bot),8),input_sha=b[1]["state_npz_sha256"])


if __name__=="__main__":
    row_controls()
    with tempfile.TemporaryDirectory() as work:
        run(Path(work))
