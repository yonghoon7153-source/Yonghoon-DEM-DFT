#!/usr/bin/env python3
"""Collects the small JSON files of the known problems into table.md and table.csv.  DEVELOPMENT_DATA_ONLY, physics_result false.

  python3 table.py [folder with the JSON files, default out/]
"""
import csv
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
MADE_WITH = {"8c173e09df6e": "f2a07ca0f", "056db0755b08": "130e29ec2"}                # engine file -> commit, for the results of the wall rule 'mirror'


def pct(q):
    return f"{100 * q:+.1f} %"


def rows(out):
    J = {p.stem: json.loads(p.read_text()) for p in sorted(Path(out).glob("*.json"))}
    J = {k: d for k, d in J.items() if "result" in d}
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
            put(what, "Hertz 5 % from 2 cells", f"worst {pct(r['worst_against_hertz'])[1:]}; F / Hertz " + ", ".join(f"{at[q][0]:.3f} at {q}" for q in pick)
                + f"; Hertz itself off by {pct(r['hertz_own_error_in_window'][0])} … {pct(r['hertz_own_error_in_window'][1])}", d["passed"]["V3 against Hertz"])
            put(what, "finite elements 5 % from 2 cells", f"worst {pct(r['worst_against_fe'])[1:]}, mean {pct(r['mean_against_fe'])}; F / F_fe " + ", ".join(f"{at[q][1]:.3f} at {q}" for q in pick)
                + f"; load begins at d = {r['load_begins_at_d_cells']:+.2f} cell", d["passed"]["V3 against finite elements"])
            if "V5" in d["passed"]:
                early = r["lid_load_at_end"] > 0                      # the first run of 'none' opened 1.5 cells, that rule still pushes there
                put("V5 press and open: " + what[3:], "work back 95 %, no pull", f"work back {100 * r['work_back']:.1f} %, lowest lid load {r['lowest_lid_load']:.1g}, "
                    + ("still under load at the end: not judged" if early else "zero after parting"), None if early else d["passed"]["V5"])
        elif k.startswith("v6_"):
            i = d["inputs"]
            put(f"V6 ball {r['motion']} on a {i['theta_deg']:g} deg slope, {i['cells_per_diameter']} cells, rule '{i['touch_rule']}'" + (", " + i["start"] if k.endswith("_drop") else ""), "acceleration 5 %",
                f"{pct(r['relative_error'])} (a / g {r['measured_over_g']:.4f}, exact {r['exact_over_g']:.4f}); rim / centre acceleration {r['rim_over_centre_acceleration']:.3f}; "
                f"stands at {r['ball_rides_at_cells']:+.2f} cell (Hertz {-r['hertz_sink_cells']:+.2f})",
                d["passed"]["V6"])
        elif k.startswith("v7_"):
            i, D, at = d["inputs"], r["D_gpa"], r["when_lid_reaches_0_30_gpa"]
            few = lambda s: ", ".join(f"{1e6 * D[q]:.3g}" for q in sorted(D) if q.startswith(s)) or "-"
            put(f"V7 small bed, other numbers and colours, rule '{i['touch_rule']}', walls '{i['wall_touch_rule']}'", "mean D(renumber) <= max D(shake)",
                f"renumbered {few('renumber')} kPa, shaken {few('shake')} kPa (rms over the pressing, end {r['end']['p_lid_gpa'] * 1e3:.0f} MPa); old rule: recoloured {few('old_recolour')} kPa, shaken "
                f"{few('old_shake')} kPa; lid height at 0.30 GPa " + ", ".join(f"{q} {at[q]['lid_height_um']:.3f} um" for q in ("base", "old_base", "old_volume") if at.get(q)), d["passed"].get("V7"))
        elif k == "v4_soft_sphere":
            o = r["against_24_cells"]
            for w in dict.fromkeys(q.split()[0] for q in o):
                put(f"V4 (extra) soft SE sphere, walls '{w}'", "12 against 24 cells 5 %", "largest change against 24 cells: " + ", ".join(f"{c} cells {100 * max(abs(q) for q in o[f'{w} {c}']):.1f} %" for c in (8, 12, 16)),
                    d["passed"][f"V4 {w}"])
        elif k == "inside_share":
            q, s = r["frame"], r["slices"]
            put("Read-out: AM share of the vertical load inside the small bed, end of the hold", "engine and NumPy agree within 1e-4", f"off by {max(abs(x) for x in r['engine_over_numpy_minus_1'].values()):.0e}; pressure lid {q['p_lid_gpa']:.3f}, "
                f"inside {q['p_inside_gpa']:.3f}, floor {q['p_floor_gpa']:.3f} GPa; AM share lid {q['am_share_lid']:.2f}, inside {q['am_share_inside']:.2f}, floor {q['am_share_floor']:.2f}; by height "
                + " ".join(f"{x['am_share']:.2f}" for x in s), d["passed"]["inside_share"])
        elif k == "old_volume_loss":
            put("finding, old program: volume of yielding SE points", "none", f"ln det F {r['drift_per_yielding_step']:+.2e} per yielding step (spread {r['spread']:.0e}), points that never yielded "
                f"{r['drift_of_points_that_never_yielded']:+.1e} in {d['inputs']['steps']} steps; {1e3 * r['believed_pressure_gpa_after_10000_yielding_steps']:.0f} MPa after 10,000 yielding steps", None)
    return add


def side_by_side(out):
    """V3: both touch rules next to each other, force / force of the finite elements."""
    J = [json.loads(p.read_text()) for p in sorted(Path(out).glob("v3_*.json"))]
    J.sort(key=lambda d: ("_two_" in d["problem"], d["inputs"]["cells_per_diameter"], -d["inputs"]["mach"], d["inputs"]["wall_touch_rule"] + d["inputs"]["touch_rule"]))
    text = "| problem | cells | rule | lid Mach | load begins at d | F / F_fe at d = 1 | 2 | 3 | 4 cells | worst, d >= 2 | mean, d >= 2 | work back |\n|" + "---|" * 12 + "\n"
    for d in J:
        i, r = d["inputs"], d["result"]
        one = "_one_" in d["problem"]
        q = lambda k: f"{r['at_cells'][k][1]:.3f}" if k in r["at_cells"] else "-"
        text += (f"| {'one sphere, walls' if one else 'two spheres'}{'' if i.get('guide', True) else ', no guide'} | {i['cells_per_diameter']} | {i['wall_touch_rule'] if one else i['touch_rule']} | {i['mach']:g} | "
                 f"{r['load_begins_at_d_cells']:+.2f} | {q('1')} | {q('2')} | {q('3')} | {q('4')} | {pct(r['worst_against_fe'])[1:]} | {pct(r['mean_against_fe'])} | "
                 + (f"{100 * r['work_back']:.1f} %" if "work_back" in r else "-") + " |\n")
    return text


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "out"
    r = rows(out)
    with open(out / "table.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(r[0]))
        w.writeheader()
        w.writerows(r)
    text = "| problem | line | result | passed |\n|---|---|---|---|\n" + "\n".join("| " + " | ".join(str(q[k]).replace("|", "/") for k in ("problem", "line", "result", "passed")) + " |" for q in r) + "\n"
    text += "\nV3, both touch rules side by side\n\n" + side_by_side(out)
    if (out / "mirror_history").is_dir():
        made = {json.loads(p.read_text())["engine_sha256"][:12] for p in (out / "mirror_history").glob("*.json")}
        text += ("\nHistory: wall rule 'mirror', taken out of the engine in v2.1 (it fed energy into a held bed and let AM reach the wall through the SE).  Made with the engine of the commits "
                 + ", ".join(f"{MADE_WITH[q]} (sha256 {q}...)" for q in sorted(made)) + "\n\n| problem | line | result | passed |\n|---|---|---|---|\n"
                 + "\n".join("| " + " | ".join(str(q[k]).replace("|", "/") for k in ("problem", "line", "result", "passed")) + " |" for q in rows(out / "mirror_history")) + "\n")
    (out / "table.md").write_text("DEVELOPMENT_DATA_ONLY, physics_result false.\n\n" + text)
    print(text)


if __name__ == "__main__":
    main()
