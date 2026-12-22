#!/usr/bin/env python3
"""Q2b: from the OUTGOING files alone, the full phi list of a held-back cell - exact, not a bound.

Reader's rule (uses verdicts.csv + the GO files of the bed, nothing else):
  run X is held at hold s · its reasons do not take it out of the W pairs (not one of: no dump, force source, exclusion, survivor, duplicate, missing, bed-wide hold)
  another main run N of the bed is GO at s with 0 breaks (its own file says so) and every third run M has breaks (its own GO file says so)
     N says `pass`              -> the only possible partner is X -> X had 0 breaks at s -> every face of X = the face in N's copy (same bed, same radii)
     N says `wcheck_na_breaks`  -> X is not free of breaks at s; with exactly one broken bond in X's own 3.0 copy: that one had already gone at 2.5 -> X@2.5 = X's 3.0 copy
Then the guess is compared with the table that stays inside.
"""
from atk import *
from q2_leak import history

A, B = HOLDS
TAKES_OUT = {"no_hold_end_dump", "force_source_unqualified", "exclusion_source", "survivor_mismatch", "duplicate_run", "run_missing", "wcheck_fail", "wcheck_tech_hold", "wcheck_normal_na", "no_S3_bond"}


def reader(files, X, s):
    """Outgoing bytes -> {(i, j): phi} of the held-back cell, or None."""
    _c, ver = t.read_csv(files["verdicts.csv"])
    bed_ = {(v["W_Jm2"], v["state"]): v for v in ver if v["P_fab_MPa"] == X[1] and v["seed"] == X[2] and v["arm"] == "main"}
    me = bed_[X[3], s]
    if me["verdict"] == "GO" or set(me["reasons"].split(";")) & TAKES_OUT:
        return None, "nothing to say"

    def whole(v, col):
        rows = t.read_csv(files[v["table_file"]])[1]
        return [int(r[col]) for r in rows if r["orient_bin"] == "all" and r["rows"] == "all_faces"]
    others = [v for (W, st), v in bed_.items() if W != X[3] and st == s]
    if any(v["verdict"] != "GO" for v in others):
        return None, "a neighbour is not GO"
    free = [v for v in others if "생존 결합 한정" not in t.read_csv(files[v["table_file"]])[1][0]["labels"]]
    if len(free) != 1:
        return None, "not exactly one unbroken neighbour"
    N = free[0]
    word = t.read_csv(files[N["table_file"]])[1][0]["s4_wcheck"]
    if word == "pass":
        rows = t.read_csv(files[N["faces_file"]])[1]
        return {(r["i"], r["j"]): r["phi_f"] for r in rows}, f"W {N['W_Jm2']} says pass -> no break in X"
    mine = bed_[X[3], B]
    if s == A and mine["verdict"] == "GO" and whole(mine, "n_break_cum_since_S3") and sum(whole(mine, "n_break_cum_since_S3")) == 1 and "런 전체 S3 뒤 파단 1 건" in t.read_csv(files[mine["table_file"]])[1][0]["labels"]:
        rows = t.read_csv(files[mine["faces_file"]])[1]
        gone = [(r["i"], r["j"]) for r in rows if r["n_broken_cum"] == "1"]
        return {(r["i"], r["j"]): r["phi_f"] for r in rows}, f"W {N['W_Jm2']} says {word}; one break in all of X -> face {gone[0]} had already gone at 2.5"
    return None, f"W {N['W_Jm2']} says {word}: at least one break"


if __name__ == "__main__":
    X = KM["0.28"]
    F_other = lambda r: r._replace(bonds=rep(r.bonds, 7, F_rc_nN=str(float(r.bonds[7].F_rc_nN) * 1.5)))           # noqa: E731   run-level hold: coefficient_mismatch
    for title, hist, change, s in (
            ("X held at both holds (coefficient_mismatch), no break in X", {}, F_other, A),
            ("same, 3.0 MPa", {}, F_other, B),
            ("X held at both holds, no S3 reference dump, no break in X", {}, lambda r: r._replace(S3_dump_sha256=None), A),
            ("X held at 2.5 only (unknown rho word) · bond 36 broke in the 2.5 interval", dict(early=(36,)), lambda r: hold(r, A, rho_class="?"), A),
            ("X held at 2.5 only (unknown rho word) · bond 36 broke in the 3.0 interval", dict(late=(36,)), lambda r: hold(r, A, rho_class="?"), A),
            ("X held at 2.5 only (unknown rho word) · bond 34 broke in the 2.5 interval", dict(early=(34,)), lambda r: hold(r, A, rho_class="?"), A)):
        runs = history(X, **hist)
        clean = pack(runs).files                               # what the held-back copy would have said
        runs[X] = change(runs[X])
        p = pack(runs)
        got, how = reader(p.files, X, s)
        truth = {(r["i"], r["j"]): r["phi_f"] for r in t.read_csv(clean[f"P100_s311_W0.28_main__{s}__faces.csv"])[1]}
        left = [n for n in p.files if n.startswith(f"P100_s311_W0.28_main__{s}")]
        print(f"{title}\n    files of that cell that left: {len(left)} · reader: {how} · phi of all {len(truth)} faces right to the last digit: {got == truth}")
