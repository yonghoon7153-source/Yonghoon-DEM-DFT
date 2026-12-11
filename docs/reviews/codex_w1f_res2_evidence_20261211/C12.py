"""Check the corrected report against the registration, evaluator constants and prior Q2 evidence."""
import ast
import json
import re
from decimal import Decimal
from pathlib import Path

D = Decimal
base = Path("docs/data/suyoung_3d_wave1f_20261211")
prior = Path("docs/reviews/codex_w1f_res_evidence_20261211")
report = (base / "README.md").read_text(encoding="utf-8").splitlines()
spec = Path("docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/preregistration.md").read_text(encoding="utf-8").splitlines()
source = Path("scripts/suyoung_3d_wave1f.py").read_text(encoding="utf-8")
threshold_node = next(node.value for node in ast.parse(source).body if isinstance(node, ast.Assign)
                      and any(isinstance(t, ast.Name) and t.id == "WAVE1F_THRESHOLDS" for t in node.targets))
threshold = {k.value: D(v.args[0].value) for k,v in zip(threshold_node.keys, threshold_node.values)}
def matches(line, expr):
    found = re.search(expr, line)
    assert found, expr
    return found.groups()
def row(prefix):
    return next(line for line in report if line.startswith(prefix))
def text_limits(line):
    out = []
    for val, pct in re.findall(r'< ([\d.]+)(%?)' + chr(96), line):
        out.append(D(val) / (100 if pct else 1))
    return out

grid = row("| **" + chr(96) + "EVAL_W1F_GRID_SHIFT")
shift, refine = grid.split("<br>")
qs = row("| **" + chr(96) + "EVAL_W1F_QS")
record = {}
for name,line,reg_line in [("qs",qs,132),("ref",refine,134),("shift",shift,135)]:
    prereg_values = tuple(map(D, matches(spec[reg_line-1], r'\|ΔΦ\| < ([\d.]+).*?\|Δf_AM\| < ([\d.]+).*?rel_tau2 < ([0-9.]+)')))
    frozen_values = tuple(threshold[name + "_" + key] for key in ("d_phi","d_f_am","rel_tau2"))
    shown = text_limits(line)
    if name == "qs":
        assert shown[3:] == [threshold["pair_pressure_rel_max"]] == [D("0.10")]
        shown = shown[:3]
    assert tuple(shown) == prereg_values == frozen_values, name
    record[name] = [str(v) for v in shown]
assert "11.711%" in refine and "≥ 10.0%" in refine and "SCIENTIFIC_HOLD" in refine
assert "1.070%" in shift and "4.784%" in qs
gate = json.loads((base/"eval_w1f_grid_shift.json").read_bytes())
assert [gate[k] for k in ("mechanical_verdict", "transport_verdict")] == ["GO","SCIENTIFIC_HOLD"]
diag=json.loads((prior/"diagnostics.json").read_bytes(), parse_float=D)
expected = {k:diag["route_ii_ge8_counts"][k] for k in ("stage1","stage2_transient","stage2_steady")}
totals = dict.fromkeys(expected, 0)
rows = []
for line in report:
    if not line.startswith("| " + chr(96) + "w1f_m3_") or " MPa (" not in line:
        continue
    arm = line.split(chr(96))[1]
    counts = tuple(map(int,matches(line,r"MPa \((\d+)\) \| [\d.]+ MPa \((\d+) / \d+\) \| [\d.]+ MPa \(\d+ / (\d+)\)")))
    checked = diag["q2"][arm]["stages"]
    for key,count in zip(totals,counts):
        assert checked[key]["ge_4_8_12"][1] == count
        totals[key]+=count
    rows.append((arm,counts))
assert len(rows)==8 and totals==expected==dict(stage1=1,stage2_transient=13,stage2_steady=0)
assert max(v[1][1] for v in rows)==3 and min(v[1][1] for v in rows)==0
arm8 = "w1f_m3_mu00_v0025_8c_s101"
assert [name for name,values in rows if values[0]] == [arm8]
event, = diag["readme_q2_scope_counterexample"]
assert event == [140100,140400,D("8.28"),D("0.19002"),D("0.19830")]
assert diag["q2"][arm8]["latch_step"] == 142560 > event[1]
clean = row("- **Q2 결론").replace(chr(96),"").replace("*","")
for piece in ("≥ 8 MPa","래치 전(Stage 1) 1건","μ = 0.00","142,560","140,100 → 140,400","0.19002 → 0.19830 GPa","+8.28 MPa","μ = 0.25 7팔은 0건","직후 12프레임 과도 구간(Stage 2 과도) 13건","정상 구간(Stage 2 정상) 0건(0 / 8 팔)"):
    assert piece in clean, piece
print(json.dumps(dict(C1="CLOSED", threshold_fractions_phi_f_tau=record, qs_pressure_pair_fraction=str(threshold["pair_pressure_rel_max"]),
                      grid_gate_result=[gate["mechanical_verdict"],gate["transport_verdict"]],C2="CLOSED",
                      readme_and_prior_counts=totals, n_route_arms=len(rows),arm8_prior_evidence=list(map(str,event)),arm8_latch=142560),
                 indent=2))
