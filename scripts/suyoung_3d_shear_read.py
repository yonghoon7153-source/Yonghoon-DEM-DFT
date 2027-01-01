#!/usr/bin/env python3
"""May a shear arm of stage 5 be read?  The reading conditions of the registration, from the frames and the receipt of a run.  DEVELOPMENT_DATA_ONLY, physics_result false.

    python3 scripts/suyoung_3d_shear_read.py RUN.json [--twin TWIN.json]           the table of one run (RUN.json is the receipt of scripts/suyoung_3d_shear_dev.py; its frames lie beside it)
    python3 scripts/suyoung_3d_shear_read.py --keep FOLDER RUN.json ...            the frames of the holds as small CSV files (the columns below), and the receipts beside them

The conditions are those of docs/reviews/suyoung_3d_stage5_shear_20261230/registration_draft.md 3, by their numbers there; the lines stand here once (LINES).  A run that misses one is not read.
  0  at the end of each pressing the lid, the floor and the inside carry 100 to 110 % of the load aimed at
  1  while the lid goes sideways, and only then: the mean load of the inside within 5 % of the load aimed at, and within 3 % of the twin (the same bed, not sheared) in the same steps.  A frame in
     which the motion ends counts for the part of it in which the lid moved
  2  mean of the last tenth of each hold within 2 % of the load aimed at, and two arms that are compared within 2 % of each other.  Hold A only from 4,000 steps after the motion on
  3  after the first 40 frames of a hold: outside 80 to 120 % in at most 5 % of the frames; the lid never off the bed
  4  the bed got at least 0.3 of the shear that the lid made
  5  the whole shear asked for was made
  6  the lid stands still at the end (the stop rule of stages 3 and 4), and no grain is as large as the bed is high
Not looked at here: whether the arms differ.  This file never compares porosity, coverage or conduction of two arms.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path
import shutil
import sys

LINES = dict(end=(1.00, 1.10), moving=0.05, twin=0.03, last=0.02, apart=0.02, after_steps=4000, first_frames=40, band=(0.80, 1.20), outside=0.05, bed=0.3)
STILL = dict(steps=10000, pressure=(0.99, 1.01), apart=0.01, porosity_pct=0.1)          # stages 3 and 4: 297 to 303 and 3 MPa apart at 300 MPa
COLUMNS = ("steps", "stage", "phase", "p_lid_gpa", "p_inside_gpa", "p_floor_gpa", "way_um", "lid_height_um", "porosity")


# --- frames ---------------------------------------------------------------------------------------------------------------------------------------------------------------------

def frames_of(path):
    """Rows with the COLUMNS, from .frames.jsonl of the tool or from a CSV written by --keep."""
    path = Path(path)
    if path.suffix == ".csv":
        with open(path, newline="", encoding="utf-8") as fh:
            return [{k: (v if k in ("stage", "phase") else int(v) if k == "steps" else float(v)) for k, v in q.items()} for q in csv.DictReader(fh)]
    out = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            q = json.loads(line)
            way = q["side_travel_um"]
            out.append(dict(steps=int(q["steps"]), stage=str(q["stage"]), phase=q["phase"], way_um=math.hypot(*way) if isinstance(way, list) else float(way),
                            **{k: float(q[k]) for k in ("p_lid_gpa", "p_inside_gpa", "p_floor_gpa", "lid_height_um", "porosity")}))
    return out


def run_of(receipt):
    """(receipt, schedule of its last part, frames of all its parts that lie beside it)."""
    receipt = Path(receipt)
    j = json.loads(receipt.read_text(encoding="utf-8"))
    small = receipt.with_suffix(".holds.csv")
    if small.is_file():
        return j, j["parts"][-1]["schedule"], frames_of(small)
    rows = {}
    for q in j["parts"]:
        f = receipt.with_name(q["frames"]) if q.get("frames") else None
        if f is not None and f.is_file():                                                 # an arm branches off: of the run it came from only the steps up to there are its own
            rows.update({r["steps"]: r for r in frames_of(f) if q["first_step"] <= r["steps"] <= q["used_to_step"]})
    return j, j["parts"][-1]["schedule"], [rows[k] for k in sorted(rows)]


def hold(rows, stage):
    return [q for q in rows if q["stage"] == stage and q["phase"] == "hold"]


def moved(rows, stage):
    """[(row, share of its steps in which the lid went sideways)] of a hold; only rows with a share above 0."""
    h = hold(rows, stage)
    if not h:
        return []
    before = [q["way_um"] for q in rows if q["steps"] < h[0]["steps"]]
    last, steps = before[-1] if before else 0.0, []
    for q in h:
        steps.append(q["way_um"] - last)
        last = q["way_um"]
    on = sorted(v for v in steps if v > 1e-12)
    if not on:
        return []
    full = on[len(on) // 2]
    return [(q, min(1.0, v / full)) for q, v in zip(h, steps) if v > 1e-12]


def mean(pairs):
    """Weighted mean of [(value, weight)]; nan when empty."""
    w = sum(b for _, b in pairs)
    return sum(a * b for a, b in pairs) / w if w > 0 else math.nan


# --- the conditions ---------------------------------------------------------------------------------------------------------------------------------------------------------------

def line(no, what, value, met, words):
    return dict(no=no, what=what, value=value, met=bool(met), words=words)


def last_tenth(rows, stage, lines=LINES):
    """Mean inside load of the last tenth of a hold; hold A only from so many steps after the motion on.  (nan, 0) when nothing is left."""
    h, m = hold(rows, stage), moved(rows, stage)
    end = h[-max(1, round(0.1 * len(h))):] if h else []
    if stage == "A" and m:
        end = [q for q in end if q["steps"] >= m[-1][0]["steps"] + lines["after_steps"]]
    return mean([(q["p_inside_gpa"], 1.0) for q in end]), len(end)


def stands_still(rows, target, rule=STILL):
    """The stop rule of stages 3 and 4 on the last frames of a hold: (met, {lid, floor, porosity moved})."""
    if not rows or rows[-1]["steps"] - rows[0]["steps"] < rule["steps"]:
        return False, dict(steps=rows[-1]["steps"] - rows[0]["steps"] if rows else 0)
    w = [q for q in rows if q["steps"] > rows[-1]["steps"] - rule["steps"]]
    lid, floor = (mean([(q[k], 1.0) for q in w]) / target for k in ("p_lid_gpa", "p_floor_gpa"))
    change = 100.0 * (max(q["porosity"] for q in w) - min(q["porosity"] for q in w))
    lo, hi = rule["pressure"]
    return lo <= lid <= hi and lo <= floor <= hi and abs(lid - floor) <= rule["apart"] and change <= rule["porosity_pct"], dict(lid=lid, floor=floor, porosity_moved_pct=change)


def conditions(receipt, schedule, rows, twin=None, lines=LINES, still=STILL):
    """All conditions of one run.  twin: the rows of the same bed without shear (for 1 and 2), or None for the twin itself."""
    out = []
    for q in schedule["stages"]:
        s, aim, h = q["stage"], q["target_gpa"], hold(rows, q["stage"])
        name = f"hold {s} ({1000 * aim:g} MPa)"
        if not h:
            out.append(line("-", f"{name}: no frames", math.nan, False, "nothing to read"))
            continue
        end = q.get("load_end_gpa")
        if end is not None:
            v = [end[k] / aim for k in sorted(end)] if isinstance(end, dict) else [x / aim for x in end]
            out.append(line("0", f"{name}: end of the pressing", v, all(lines["end"][0] <= x <= lines["end"][1] for x in v), "lid, floor, inside over the load aimed at"))
        m = moved(rows, s)
        if m:
            v = mean([(a["p_inside_gpa"], b) for a, b in m]) / aim
            out.append(line("1", f"{name}: inside while the lid goes sideways", v - 1, abs(v - 1) <= lines["moving"], "from the load aimed at"))
            if twin is not None:
                other = {r["steps"]: r["p_inside_gpa"] for r in hold(twin, s)}
                same = [(other[a["steps"]], b) for a, b in m if a["steps"] in other]
                if len(same) < 0.9 * len(m):
                    out.append(line("1", f"{name}: the twin has no frames in the same steps", len(same) / len(m), False, "share of the frames found"))
                else:
                    u = v * aim / mean(same)
                    out.append(line("1", f"{name}: the same, from the twin", u - 1, abs(u - 1) <= lines["twin"], "from the bed that is not sheared, same steps"))
            out.append(line("4", f"{name}: shear that the bed got", q["bed_shear_moving"] / q["shear"], q["bed_shear_moving"] / q["shear"] >= lines["bed"], "of the shear that the lid made"))
        out.append(line("5", f"{name}: shear made", q["shear"], q["done"], f"asked {q['asked']:g}"))
        v, n = last_tenth(rows, s, lines)
        out.append(line("2", f"{name}: last tenth of the hold", v / aim - 1, n > 0 and abs(v / aim - 1) <= lines["last"], f"{n} frames"))
        if twin is not None:
            u = last_tenth(twin, s, lines)[0]
            out.append(line("2", f"{name}: the same, from the twin", v / u - 1, abs(v / u - 1) <= lines["apart"], "two arms that are compared"))
        late = h[lines["first_frames"]:]
        far = sum(not lines["band"][0] <= r["p_inside_gpa"] / aim <= lines["band"][1] for r in late) / max(1, len(late))
        off = sum(r["p_lid_gpa"] <= 0.01 * aim for r in late)
        out.append(line("3", f"{name}: frames outside 80 to 120 %", far, bool(late) and far <= lines["outside"] and off == 0, f"lid off the bed in {off} frames"))
    b = schedule["stages"][-1]
    met, how = stands_still(hold(rows, b["stage"]), b["target_gpa"], still)
    out.append(line("6", "the lid stands still at the end", how, met, f"stop rule of stages 3 and 4, {still['steps']} steps"))
    return out


def table(rows):
    """Lines of text."""
    def say(v):
        if isinstance(v, dict):
            return " ".join(f"{k} {x:.4g}" for k, x in v.items())
        if isinstance(v, (list, tuple)):
            return " ".join(f"{x:.3f}" for x in v)
        return f"{v:+.3f}" if isinstance(v, float) else str(v)
    return [f"{'ok  ' if q['met'] else 'NOT '} {q['no']}  {q['what']}: {say(q['value'])}  ({q['words']})" for q in rows]


# --- command line -----------------------------------------------------------------------------------------------------------------------------------------------------------------

def holds_csv(rows):
    """The frames of the holds as CSV text, for a file NAME.holds.csv beside NAME.json: run_of() takes it in place of the frames."""
    return "\n".join([",".join(COLUMNS)] + [",".join(str(q[k]) if k in ("steps", "stage", "phase") else f"{q[k]:.6g}" for k in COLUMNS) for q in rows if q["phase"] == "hold"]) + "\n"


def keep(folder, receipts):
    folder.mkdir(parents=True, exist_ok=True)
    for f in map(Path, receipts):
        _, _, rows = run_of(f)
        (folder / f"{f.stem}.holds.csv").write_text(holds_csv(rows), encoding="utf-8", newline="\n")
        shutil.copyfile(f, folder / f.name)
        print(f"{f.stem}: {sum(q['phase'] == 'hold' for q in rows)} frames of its holds")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("receipts", nargs="+", type=Path)
    ap.add_argument("--twin", type=Path, default=None, help="receipt of the same bed without shear")
    ap.add_argument("--keep", type=Path, default=None, metavar="FOLDER", help="write the frames of the holds as CSV instead")
    ap.add_argument("--still-steps", type=int, default=STILL["steps"], help="window of the stop rule (a small bed with a short hold needs a shorter one)")
    a = ap.parse_args(argv)
    if a.keep is not None:
        return keep(a.keep, a.receipts)
    twin = None if a.twin is None else run_of(a.twin)[2]
    bad = 0
    for f in a.receipts:
        j, s, rows = run_of(f)
        got = conditions(j, s, rows, twin, still=dict(STILL, steps=a.still_steps))
        miss = sorted({q["no"] for q in got if not q["met"]})
        bad += bool(miss)
        print(f"{j['name']}: " + ("may be read" if not miss else f"NOT READ, conditions {', '.join(miss)}"))
        print("\n".join("  " + q for q in table(got)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
