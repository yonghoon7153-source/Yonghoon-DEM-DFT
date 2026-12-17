"""PA counterexamples: type errors / non-finite numbers in NEG and nonzero cells (corrupted records).
Registration: type error = TECH-tool; FAIL only for a valid value.  Synthetic receipts only."""
import sys, json, math, tempfile, contextlib, io
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import T, d, emit, short
vals = T.s202_values()
INF = float("inf")

def setp(path, v):
    def m(c):
        o = c
        ks = path.split(".")
        for k in ks[:-1]:
            o = o[int(k)] if isinstance(o, list) else o[k]
        last = ks[-1]
        if isinstance(o, list):
            o[int(last)] = v
        else:
            o[last] = v
    return m

def suite_verdict(tag, rec):
    recs = {t: (rec if t == tag else T.make_receipt(d, t, vals=vals[t])) for t in T.TAGS}
    ev = d.evaluate_r3(T.suite_input(d, recs))
    return ev["verdict"], ev.get("reasons")

cases = [
    ("R7", "bar_theta_react_total_deg.eps", "0.0"),
    ("R7", "bar_theta_react_total_deg.eps", False),
    ("R7", "bar_theta_react_total_deg.eps", INF),
    ("R7", "per_disk_tail_am_jn_max.3", "0"),
    ("R7", "per_disk_tail_am_jn_max.3", True),
    ("R7", "per_disk_tail_am_jn_max.3", INF),
    ("R1", "n_pinched_dwell_end", "1"),
    ("R1", "n_pinched_dwell_end", 1.5),
    ("R1", "n_pinched_dwell_end", True),
    ("R1", "L_c_jn_corrected_total", "0.01"),
    ("R1", "L_c_jn_corrected_total", True),
    ("R1", "L_c_jn_corrected_total", INF),
    ("R1", "n_attached", "0"),
]
for tag, path, v in cases:
    try:
        rec = T.make_receipt(d, tag, vals=vals[tag], core_mut=setp(path, v), records=[])
        r = T.classify(d, tag, rec)
        ver, rs = suite_verdict(tag, rec)
        emit("C11_type_or_nonfinite_in_gate_cell", tag=tag, path=path, value=repr(v), arm=short(r), gates=r.get("gates"),
             suite_verdict=ver, suite_reasons=rs, expected="TECH_TOOL / 3B0_R3_TECH_HOLD")
    except Exception as e:
        emit("C11_type_or_nonfinite_in_gate_cell", tag=tag, path=path, value=repr(v), error=type(e).__name__ + ":" + str(e)[:150])

# on-disk form: a strict-JSON-valid literal 1e999 parses to +inf (parse_constant only sees NaN/Infinity tokens)
with tempfile.TemporaryDirectory() as td:
    root = Path(td)
    suite = {t: [T._v2_att(d, t, 1)] for t in T.TAGS}
    T._v2_write(d, root, suite)
    aid = d.spec_by_tag()["R7"]["arm_id"]
    p = root / aid / "attempt_1" / d.RECEIPT_NAME
    j = json.loads(p.read_text(encoding="utf-8"))
    old = json.dumps(j["core_result_raw"]["bar_theta_react_total_deg"]["eps"])
    txt = p.read_text(encoding="utf-8")
    key = '"eps": ' + old
    n = txt.count(key)
    txt = txt.replace(key, '"eps": 1e999', 1)
    p.write_text(txt, encoding="utf-8")
    loaded = d.load_out(root)[aid][0]["receipt"]
    eps_loaded = loaded["core_result_raw"]["bar_theta_react_total_deg"]["eps"] if isinstance(loaded, dict) else loaded
    summ = d.make_summary(root, wall_s=0)
    with contextlib.redirect_stdout(io.StringIO()):
        vrc = d.main(["--verify-out", "--out", str(root)])
    emit("C11d_on_disk_1e999_eps", occurrences=n, eps_loaded=repr(eps_loaded), verdict=summ["verdict"], reasons=summ.get("reasons"),
         r7=(summ.get("arms") or {}).get(aid, {}).get("class"), verify_rc=vrc)
