"""Independent, standard-library-only audit of card sections 2, 2-4 and 4.

Run python gates.py for JSON on stdout. Optionally pass the pinned repo root
as the only argument to check the transcribed controls, sites and constants.
All score fixtures are synthetic. No structures, model outputs or jobs.
"""
import json
import math
import statistics
import sys
from fractions import Fraction
from itertools import permutations, product
from pathlib import Path

G = ("Ag1", "Mg2", "Si4")
B = ("Zn2", "Y3", "La3", "Nd3", "In3", "Ga3", "Sb5", "Ta5")
A = ("Al3",)
IDS = G + B + A
Z = dict(zip(IDS, (47, 12, 14, 30, 39, 57, 60, 49, 31, 51, 73, 13)))
Q = {k: int(k[-1]) for k in IDS}
SAME = [(x, y) for x in G + A for y in B if Q[x] == Q[y]]
HEAVY = [(x, y) for x in G for y in B if Z[x] > Z[y]]
SITES = {1: ("Li",), 2: ("Li",), 3: ("Li","P"), 4: ("Li","P"),
         5: ("P",), 6: ("P",), 7: ("P",)}


def count_orders(bad=B, pair_only=A):
    """Place positives and pair-only first. Each remaining negative has a
    lower bound on rank. Allowed slots are nested. Fill tightest bounds
    first, multiplying the available slot counts to count all completions.
    No dynamic programming or import of the repository implementation.
    """
    special = G + pair_only
    n = len(special) + len(bad)
    total = math.factorial(n)
    counts = dict.fromkeys(("a", "b", "c", "ab", "abc"), 0)
    for indices in permutations(range(n), len(special)):
        r = dict(zip(special, indices))
        free = sorted(set(range(n)) - set(indices))
        u = sum(i < r[x] for i in free for x in G)

        def ways(pairs):
            limits = sorted((max((r[x] for x, y in pairs if y == k and x in r),
                                 default=-1) for k in bad), reverse=True)
            return math.prod(max(0, sum(j > t for j in free) - h)
                             for h, t in enumerate(limits))

        wb = ways(SAME)
        counts["b"] += wb
        counts["c"] += ways(HEAVY)
        if u <= 3:
            counts["a"] += math.factorial(len(bad))
            counts["ab"] += wb
            counts["abc"] += ways(SAME + HEAVY)
    return {"n": n, "all": total, "counts": counts,
            "fractions": {k: str(Fraction(v, total)) for k, v in counts.items()}}


def test(s):
    u = sum((s[x] > s[y]) + 0.5 * (s[x] == s[y]) for x in G for y in B)
    b = sum(s[x] < s[y] for x, y in SAME)
    c = sum(s[x] < s[y] for x, y in HEAVY)
    return {"U": u, "strict_b": b, "strict_c": c,
            "passes": u <= 3 and b == 6 and c == 3}


def mix(site, q):
    def s(*counts):
        return -sum(i * math.log(i / sum(counts)) for i in counts if i)
    if site == "Li":
        h = s(1, q - 1, 24 - q)
    else:
        h = s(1, 3)
        slots = 28 if q <= 5 else 24
        h += s(abs(5 - q), slots - abs(5 - q))
    return 8.617333e-5 * 823 * h


ts = {site + str(q): mix(site, q) for q, sites in SITES.items() for site in sites}


def adjust(rows, lam):
    """Synthetic scores by site in SITES order, minimized within each column."""
    def value(k, row):
        sites = SITES[int(k[-1])]
        if isinstance(row, (int, float)):
            row = [row] * len(sites)
        assert len(sites) == len(row)
        return min(a - lam * ts[site + k[-1]] for a, site in zip(row, sites))
    return {k: value(k, v) for k, v in rows.items()}


def structured_null(scores):
    """Uniformly permute whole score rows only among controls with equal q."""
    blocks = [[k for k in IDS if Q[k] == q] for q in sorted(set(Q.values()))]
    total = hits = 0
    for assignments in product(*(permutations(block) for block in blocks)):
        row = {x: scores[y] for block, perm in zip(blocks, assignments)
               for x, y in zip(block, perm)}
        total += 1
        hits += all(test(adjust(row, lam))["passes"] for lam in (0, 1))
    return {"hits": hits, "total": total, "fraction": str(Fraction(hits, total))}


def grade(s, k, w=0.1, omit=None):
    g = max(s[x] for x in G if x != omit)
    b = min(s[x] for x in B if x != omit)
    lo, hi = min(g, b - w), max(b, g + w)
    assert hi - lo >= w - 1e-12
    return "soluble-side" if s[k] <= lo else "poor-side" if s[k] >= hi else "undecided"


def boundary_demo():
    """12 sampled cells agree across draws, one Y3-Li cell varies.
    X3 represents a hypothetical otherwise eligible candidate. Sites Li,P.
    """
    diffs = [0.0] * 12 + [0.8]
    assert statistics.median(diffs) == 0
    result = {}
    for name, y in (("draw1", -0.55), ("draw2", 0.25), ("mean", -0.15)):
        rows = dict.fromkeys(B, 2.0)
        rows.update(Ag1=-1.5, Mg2=-0.5, Si4=(1.0, 0.0), Al3=-1.2,
                    Y3=(y, 1.0), X3=(-0.55, 1.0))
        reports = []
        for lam in (0, 1):
            s = adjust(rows, lam)
            t = test(s)
            assert t["passes"]
            base = grade(s, "X3")
            reports.append(dict(lam=lam, U=t["U"], G4_pass=t["passes"], grade=base,
                                deletions_changing_grade=[k for k in G+B
                                                          if grade(s, "X3", omit=k) != base]))
        result[name] = reports
    assert all(row["grade"] == "soluble-side" and not row["deletions_changing_grade"]
               for row in result["mean"])
    assert all(row["grade"] == "undecided" for row in result["draw1"])
    return {"median_abs_difference": 0.0, "max_abs_difference": 0.8, "w": 0.1,
            "X3_synthetic": result}


def main():
    orders = count_orders()
    assert orders["fractions"] == dict(a="7/165", b="1/12", c="1/4",
                                      ab="331/30240", abc="1501/166320")
    best = min(test({k: order.index(Q[k]) for k in IDS})["U"]
               for order in permutations(sorted(set(Q.values()))))
    gap = test({k: min(abs(Q[k] - v) for v in (1, 5)) for k in IDS})
    assert best == 0.5 and gap["U"] == 6.0 and test(Z)["U"] == 3
    toy = {k: Z[k]*Q[k] for k in IDS}
    scaled = {k: v/20 for k, v in toy.items()}
    endpoints = [test(adjust(scaled, lam)) for lam in (0, 1)]
    assert all(t["U"] == 0 and t["passes"] for t in endpoints)
    # Al calibrates five mandatory comparisons but is not explicitly excluded
    # in the draft pick rule. Consider only the grade, not other gates.
    al_stable = all(grade(adjust(scaled, lam), "Al3", omit=k) == "soluble-side"
                    for lam in (0, 1) for k in (None,) + G + B)
    assert al_stable
    perm = structured_null(scaled)
    assert perm["fraction"] == "1/12"
    rows = dict.fromkeys(B, 1.0)
    rows.update(Ag1=-1, Mg2=-0.9, Si4=(0.23, 0.0), Zn2=0.03, Al3=-0.8,
                Y3=-0.1, Ga3=-0.1, In3=-0.1)
    middle = [dict(lam=lam, **test(adjust(rows, lam))) for lam in (0, 0.5, 1)]
    assert [t["U"] for t in middle] == [3, 4, 3]
    if len(sys.argv) > 1:
        db = Path(sys.argv[1]) / "db" / "properties"
        card = json.loads((db / "space_htcs_estimand_2026_12_22.json").read_text("utf-8"))
        machine = next(v for k, v in card.items() if k.startswith("machine"))
        ctl = machine["controls"]
        assert [x["id"] for x in ctl[:12]] == list(IDS)
        assert [x["class"] for x in ctl[:12]] == ["녹음"]*3 + ["거의 안 녹음"]*8 + ["짝 시험만"]
        for key, pairs in (("same_q_pairs", SAME), ("heavy_pairs", HEAVY)):
            assert set(map(tuple, machine["G4"][key])) == set(pairs)
        assert machine["G4"]["u_max"] == 3
        assert machine["TS_eV_per_M"] == {k: round(v, 2) for k, v in ts.items()}
        designs = json.loads((db/"space_htcs_designs.json").read_text("utf-8"))["designs"]
        for d in designs:
            assert tuple(x["site"] for x in d["cells"]) == SITES[d["q"]]
        eligible = [d["M"] for d in designs if d["shortlist_ok"]]
        assert "Al" in eligible
        assert sorted({m for m in eligible if eligible.count(m) > 1}) == [
            "Ce", "Eu", "Ge", "Sb", "Sn"]
    print(json.dumps({
        "scope": "Strict uniform order in ONE column. All numeric fixtures are synthetic.",
        "exact": orders,
        "counterfactual_remove_Sb5_only_U_le_3": count_orders(tuple(x for x in B if x != "Sb5")),
        "counterfactual_remove_Al3_only_U_le_3": count_orders(pair_only=()),
        "controls": {"best_charge_only_U": best, "min_charge_gap": gap, "Z": test(Z)},
        "q_times_Z": {"scores": toy, "same_score_on_both_sites_divide_by_20_then_apply_TS":
                      endpoints, "within_q_shuffle_both_columns": perm,
                      "Al3_grade_soluble_both_after_any_single_deletion_w_0.10": al_stable},
        "TS_from_formula": {k: round(v, 8) for k, v in ts.items()},
        "Ag_strict_0K_gap_needed_at_823_for_fixed_competing_site":
            {k: round(ts[k] - ts["Li1"], 8) for k in ("Li2", "P3", "Li3")},
        "synthetic_intermediate_mixing": {"input_Li_then_P_if_tuple": rows, "results": middle},
        "synthetic_G1_and_grade": boundary_demo()
    }, ensure_ascii=True, indent=2))


if __name__ == "__main__":
    main()
