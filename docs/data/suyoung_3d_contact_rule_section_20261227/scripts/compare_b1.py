"""Frames of this machine against those of the card (block 1, job 436469), step by step.  Scratch."""
import csv, json, sys
import numpy as np
REPO = "<리포>"
CSV = REPO + "/docs/data/suyoung_3d_gpu2_b1_436469_20261223/beds_thinned.csv"


def card(name):
    return [{k: (v if k in ("bed", "phase") else float(v) if v else None) for k, v in r.items()} for r in csv.DictReader(open(CSV)) if r["bed"] == name]


def here(name, folder="run/out/beds"):
    out = []
    import glob
    for p in sorted(glob.glob(f"{folder}/{name}.part*.frames.jsonl")):
        for line in open(p):
            try:
                out.append(json.loads(line))
            except ValueError:
                break
    return out


def compare(name):
    a, b = {(r["phase"], int(r["steps"])): r for r in card(name)}, {(r["phase"], r["steps"]): r for r in here(name)}
    both = [k for k in a if k in b]
    out = {}
    for m in ("p_lid_gpa", "porosity", "solid_fraction", "lid_height_um"):
        d = np.array([b[k][m] - a[k][m] for k in both])
        out[m] = dict(frames=len(d), largest=float(np.abs(d).max()), last=float(d[-1]), at_last=both[-1][1])
    return out


if __name__ == "__main__":
    for n in ("new06", "old06"):
        print(n, json.dumps(compare(n)))
