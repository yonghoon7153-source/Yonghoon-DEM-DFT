"""Check the Stage 1 decision contract in the revised draft and prior audit evidence."""
import json
import re
import sys
from decimal import Decimal
from pathlib import Path

reviews = Path(sys.argv[1] if len(sys.argv) > 1 else ".") / "docs/reviews"
draft = reviews / "suyoung_3d_wave1g_10c12c_conv_20261211/preregistration_draft.md"
prior = reviews / "codex_w1g_prereg_evidence_20261211/gate_contract.json"
lines = draft.read_text(encoding="utf-8-sig").splitlines()
old = json.loads(prior.read_text(encoding="utf-8-sig"))

def row(name, *pieces):
    matches = [(i, line) for i, line in enumerate(lines, 1)
               if all(piece in line for piece in pieces)]
    assert len(matches) == 1, (name, len(matches))
    return matches[0][0]

clauses = {
    "origin_dual_percolation": row("matched_numeric", "원점", "abs_diff =", "!= 0.0", "TECH_ERROR"),
    "origin_dual_nonpercolation": row("both_null", "원점", "abs_diff = null", "MATCH_NON_PERCOLATING", "SCIENTIFIC_HOLD"),
    "origin_disagrees": row("mismatch", "cpu_perc != gpu_perc", "TECH_ERROR"),
    "offset_nonpercolates": row("nonperc_offset", "16/16", "원점 포함", "tau2_geom16 = null", "SCIENTIFIC_HOLD"),
    "roll_dual_percolation": row("roll_numeric", "롤**", "se_percolating == True", "WITHIN_TOL_FULL_F64", "TECH_ERROR"),
    "roll_dual_nonpercolation": row("roll_both_null", "rel_tau2_raw = null", "SCIENTIFIC_HOLD_NON_PERCOLATING", "<= 1e-6"),
    "roll_topology_or_fraction_disagrees": row("roll_mismatch", "base_perc != roll_perc", "> 1e-6", "TECH_ERROR"),
    "mixed_technical_first": row("priority", "fv_converged == False", "최우선", "`TECH_ERROR` > `SCIENTIFIC_HOLD` > `GO`"),
}
old_origin = old["origin_nonpercolating"]
assert old_origin["offset_aggregate"]["tau2_geom16"] is None
assert old_origin["offset_aggregate"]["n_percolating"] == 15
assert old_origin["offset_zero_cpu_gpu_difference"] == "UNDEFINED_BOTH_NULL"
assert old_origin["c1r"] == "SCIENTIFIC_HOLD_NON_PERCOLATING"
assert old_origin["another_offset_nonconverged"] == "TECH_ERROR"

start = next(i for i, line in enumerate(lines)
             if "Stage 1 공식 `transport_verdict`" in line)
states = {"GO": 0, "SCIENTIFIC_HOLD": 1, "TECH_ERROR": 2}
records = []
for i, line in enumerate(lines[start+2:start+8], start+3):
    cells = [s.strip() for s in line.strip().strip("|").split("|")]
    assert len(cells) == 5
    options = [[x for x in re.findall(r"`([A-Z_]+)`", c) if x in states]
               for c in cells[:4]]
    first, second, mech, result = options
    assert first and second and len(mech) == 1 and result
    eligible = "자격 충족" in cells[-1]
    assert eligible != ("차단" in cells[-1])
    for a in first:
        for b in second:
            assert max([a,b], key=states.get) == result[0]
            assert eligible == (result[0] == "GO" and mech == ["GO"])
    if eligible:
        assert "별도 1저자 승인" in cells[-1]
    records.append({"line":i, "transport":result[0], "stage2_eligible":eligible})
assert [r["stage2_eligible"] for r in records] == [True,False,False,False,False,False]
boundary = [Decimal(x["ratio"]) for x in old["stage1_seed_outcomes"]]
assert boundary == [Decimal("0.02"), Decimal("0.10")]
assert all(x < Decimal("0.10") for x in boundary) is False
assert old["stage1_and"] == records[1]["transport"]
print(json.dumps({"assessment":"CLOSED","scope":"document contract with prior counterexample; implementation pending",
                  "clauses":clauses,"stage2_rows":records,
                  "prior_two_seed_ratio":[str(x) for x in boundary],
                  "prior_16_offsets_percolating":15},sort_keys=True,indent=2))
