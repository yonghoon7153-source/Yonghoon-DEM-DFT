#!/usr/bin/env python3
"""Collects the small JSON files of the known problems into table.md and table.csv.  DEVELOPMENT_DATA_ONLY, physics_result false.

  python3 table.py [folder with the JSON files, default out/]
"""
import csv
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def pct(q):
    return f"{100 * q:+.1f} %"


def rows(out):
    J = {p.stem: json.loads(p.read_text()) for p in sorted(Path(out).glob("*.json"))}
    add = []

    def put(problem, line, result, passed):
        add.append(dict(problem=problem, line=line, result=result, passed={True: "yes", False: "NO", None: "-"}[passed]))
    for k, d in J.items():
        r = d["result"]
        if k == "v0_flight":
            put(f"V0 flight and spin, {r['steps']} steps, {r['turns']:.2f} turn", "momentum 1e-5, shape 0.02 cell", f"momentum {r['momentum_change']:.1e}, spin {r['spin_change']:.1e}, shape {r['shape_cells']:.4f} cell, "
                f"surface points {r['surface_points_cells']:.4f} cell, kinetic energy {pct(r['kinetic_energy_change'])}", d["passed"]["V0"])
        elif k == "v1_nodes":
            lines = {"A": "exact answer 1e-4", "B given order": "renumbering 1e-5", "B heaviest first": "renumbering 1e-5", "C": "2D solver 1e-4", "D": "manufactured 1e-4"}
            for part, q in r.items():
                put(f"V1 {part}, {q['nodes']} nodes", lines[part], f"worst {q['worst']:.1e}; unsolved {q['unsolved']} (off by up to {q['worst_of_unsolved']:.1e}), several answers {q['several_answers']}",
                    q["worst"] <= (1e-5 if part.startswith("B") else 1e-4))
        elif k.startswith("v2_"):
            i = d["inputs"]
            put(f"V2 confined block, {i['height_cells']} cells high, walls '{i['wall_touch_rule']}'", "stress 1 %", f"lid {pct(r['lid_worst'])[1:]}, floor {pct(r['floor_worst'])[1:]} (worst); walls give way "
                f"{r['walls_give_way_cells']['e=0.02']:.3f} cell at 2 % strain; ledger left over {pct(r['ledger_left_over'])}", d["passed"]["V2"])
        elif k.startswith("v3_"):
            i = d["inputs"]
            what = f"V3 {'one sphere between plates' if '_one_' in k else 'two spheres'}, {i['cells_per_diameter']} cells, rule '{i['wall_touch_rule'] if '_one_' in k else i['touch_rule']}'" + (
                f", lid Mach {i['mach']:g}" if i["mach"] != 0.01 else "")
            at = r["at_cells"]
            pick = [q for q in ("2", "4", "8") if q in at]
            put(what, "Hertz 5 % from 2 cells", f"worst {pct(r['worst_against_hertz'])}; F / Hertz " + ", ".join(f"{at[q][0]:.3f} at {q}" for q in pick)
                + f"; Hertz itself off by {pct(r['hertz_own_error_in_window'][0])} … {pct(r['hertz_own_error_in_window'][1])}", d["passed"]["V3 against Hertz"])
            put(what, "finite elements 5 % from 2 cells", f"worst {pct(r['worst_against_fe'])}, mean {pct(r['mean_against_fe'])}; F / F_fe " + ", ".join(f"{at[q][1]:.3f} at {q}" for q in pick)
                + f"; load begins at d = {r['load_begins_at_d_cells']:+.2f} cell", d["passed"]["V3 against finite elements"])
            if "V5" in d["passed"]:
                put("V5 press and open: " + what[3:], "work back 95 %, no pull", f"work back {100 * r['work_back']:.1f} %, lowest lid load {r['lowest_lid_load']:.1g}, after parting {r['lid_load_at_end']:.1g}", d["passed"]["V5"])
        elif k.startswith("v6_"):
            i = d["inputs"]
            put(f"V6 ball {r['motion']} on a {i['theta_deg']:g} deg slope, {i['cells_per_diameter']} cells, rule '{i['touch_rule']}'" + (", " + i["start"] if k.endswith("_drop") else ""), "acceleration 5 %",
                f"{pct(r['relative_error'])} (a / g {r['measured_over_g']:.4f}, exact {r['exact_over_g']:.4f}); rim / centre acceleration {r['rim_over_centre_acceleration']:.3f}; "
                f"stands at {r['ball_rides_at_cells']:+.2f} cell (Hertz {-r['hertz_sink_cells']:+.2f})",
                d["passed"]["V6"])
        elif k.startswith("v7_"):
            i, D = d["inputs"], r["D_gpa"]
            mean = lambda s: sum(D[q] for q in D if q.startswith(s)) / max(1, sum(q.startswith(s) for q in D))
            put(f"V7 small bed, other numbers and colours, rule '{i['touch_rule']}'", "mean D(renumber) <= max D(shake)", f"renumbered {1e3 * mean('renumber'):.3f} MPa, shaken up to "
                f"{1e3 * max(D[q] for q in D if q.startswith('shake')):.3f} MPa (rms over the pressing to {r['end']['p_lid_gpa'] * 1e3:.0f} MPa); old rule: recoloured {1e3 * mean('old_recolour'):.2f} MPa, "
                f"shaken {1e3 * mean('old_shake'):.3f} MPa", d["passed"].get("V7"))
    return add


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "out"
    r = rows(out)
    with open(out / "table.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(r[0]))
        w.writeheader()
        w.writerows(r)
    text = "| problem | line | result | passed |\n|---|---|---|---|\n" + "\n".join("| " + " | ".join(str(q[k]).replace("|", "/") for k in ("problem", "line", "result", "passed")) + " |" for q in r) + "\n"
    (out / "table.md").write_text("DEVELOPMENT_DATA_ONLY, physics_result false.\n\n" + text)
    print(text)


if __name__ == "__main__":
    main()
