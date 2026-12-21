#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""W_ad request 4 pellet registration v7 — tests for scripts/req04_weak_boundary.py.

    python3 scripts/test_req04_weak_boundary.py            # all tests
    python3 scripts/test_req04_weak_boundary.py --selftest # same (inventory entry point)
    python3 scripts/test_req04_weak_boundary.py --examples # hand examples (= the output block in the v7 map, section 4)

No server, no DEM run, no measured value: every input below is made up or is one of the two reviewers' hand examples.
Test names carry the finding: C101 = R4V6C-P101 (Codex), A103 = R4V6A-P103 (Antigravity).  `v6_*` = the rule as v6 wrote it,
kept here so that each counterexample shows the wrong answer of the old rule next to the right answer of the new one.
"""
from __future__ import annotations

import hashlib
import itertools
import math
import random
import re
import sys
import tempfile
import unittest
from fractions import Fraction as F
from pathlib import Path
from unittest import mock

_THIS_DIR = Path(__file__).resolve().parent
ROOT = _THIS_DIR.parent
sys.path.insert(0, str(_THIS_DIR))

import req04_weak_boundary as wb  # noqa: E402
from req03_trackb_bpm_mapping import map_bpm_bond  # noqa: E402

try:
    import numpy as np
except ImportError:                                            # the runner needs numpy; everything else is stdlib only
    np = None


# ───────────────────────── the rules as v6 wrote them (map sec 4 · draft L325 · L345 · L420) ─────────────────────────

def v6_q_count(v, k):
    s = sorted(v); n = len(s); i = -(-n * k // 100)            # noqa: E702
    return s[i - 1], i == 1, i == n


def v6_q_area(v, A, k):
    pairs = sorted(zip(v, range(len(v)), A)); tot = sum(A); c = 0.0      # noqa: E702
    for m, (x, _id, a) in enumerate(pairs, start=1):
        c += a
        if 100.0 * c >= k * tot:
            return x, m == 1, m == len(pairs)


def v6_components(p):
    """'법선 항만 점검됐거나 다른 세 항 가운데 하나라도 N/A 면 normal_only'."""
    ok = {c: p[c] == "pass" for c in p}
    if all(ok.values()):
        return "four"
    if (ok["Fn"] and not any(ok[c] for c in ("Fs", "taub", "taut"))) or not all(ok[c] for c in ("Fs", "taub", "taut")):
        return "normal_only"
    return "(정해지지 않음)"


# ───────────────────────── made-up run ─────────────────────────

GO = dict(handover="GO", s4_settled="yes", s4_wcheck="pass", s4_wcheck_components="four", force_source="dump_rebuild",
          force_sign_test="pass", pressure_history="MDR", omitted_repulsion_class="qualified", n_excluded_source="0",
          n_excluded_geom="1", frac_excluded_geom_S3="0.2", frac_excluded_geom_S4_increment="0",
          exclusion_reasons="boundary_bond:1", na_reason="")
HOLD = dict(GO, handover="HOLD", n_excluded_source="1", exclusion_reasons="force_source:1", na_reason="exclusion_source")


def normal(nz):
    z = float(nz)
    return (wb.canon(math.sqrt(1.0 - z * z)), "0", nz)


def make_run(W="0.11", qual=None, arm="main", a_req=("0.05", "0.1", "0.25", "0.07", "0.12"),
             broken=("hold_2p5", "", "hold_3p0", "", ""), rule=None):
    b = (rule or wb.log_radius_bins)(list(a_req), "0.5")
    faces = (wb.Face(1, 1, 2, "1.0", normal("0.9"), ("1", "1", "1"), "inner", "pore_nbr"),
             wb.Face(2, 1, 3, "1.0", normal("0.9"), ("1", "2", "1"), "inner", "bonded"),
             wb.Face(3, 2, 3, "2.0", normal("0.1"), ("2", "2", "1"), "inner", "bonded"),
             wb.Face(4, 3, 4, "0.5", normal("-0.6"), ("2", "3", "1"), "inner", "bonded"),
             wb.Face(5, 1, 4, "0.05", normal("0.6"), ("1", "3", "1"), "inner", "geo_only"),
             wb.Face(6, 4, 5, "0.4", normal("0.3"), ("3", "3", "0"), "boundary", "bonded"))
    where = (2, 3, 3, 4, 6)                                    # face 3 carries two bonds
    bonds = tuple(wb.Bond(k + 1, where[k], b.a_req[k], b.a_used[k], wb.critical_force_nN(b.a_used[k], W), broken[k])
                  for k in range(5))
    keys = dict(run_id=f"P010_s1_W{W}_{arm}", arm=arm, P_fab_MPa="10", seed="1", W_Jm2=W, a_b_rule="a_c",
                a_bin_rule="log_rel2pct", a_rel_err_max=wb.canon(float(b.rel_err_max)))
    return wb.Run(keys, faces, bonds, qual or {"hold_2p5": dict(GO), "hold_3p0": dict(HOLD)})


def two_bond_face(radii, A_GB, W="0.11", broken=("", "")):
    f = wb.Face(1, 1, 2, A_GB, ("0", "0", "1"), ("0", "0", "0"), "inner", "bonded")
    return f, [wb.Bond(k + 1, 1, wb.canon(a), wb.canon(a), wb.critical_force_nN(a, W), broken[k]) for k, a in enumerate(radii)]


# ───────────────────────── hand examples (`--examples`) = the output block in the v7 map, section 4 ─────────────────────────

def examples():
    """Every number the v7 text uses for the first time.  Same bytes on every Python version (checked against the map by a test)."""
    out = []
    say = lambda label, text: out.append(f"{label} {text}")    # noqa: E731
    aq = lambda v, A, k: wb.area_quantiles(v, A, (k,))[k]      # noqa: E731
    show = lambda q: f"{q.value:g} [{' '.join(q.flags) or '-'}]"                                  # noqa: E731
    T = lambda a, W: map_bpm_bond(a_um=a, W_Jm2=W, E_GPa=22.06, nu=0.356).T_n_max_MPa             # noqa: E731
    Frc = lambda a, W: float(wb.exact(wb.critical_force_nN(a, W))) / 1000.0                       # noqa: E731  [uN]

    v, A = [0, 1], [0.29, 2.61]
    say("01", f"area quantile 29/290 k=10: v7 {show(aq(v, A, 10))} | v6 function {v6_q_area(v, A, 10)[0]} (100*c {100.0 * A[0]!r} < {10 * (A[0] + A[1])!r})")
    v, A = [0, 1], [0.9999999999999999, 1.0]
    say("02", f"area quantile k=50, areas 0.9999999999999999 and 1: registered text {show(aq(v, A, 50))} | 15-digit text {show(aq(v, ['%.15g' % a for a in A], 50))}")
    v, A = [0.0, 0.0, 0.3, 0.5, 0.6], [0.06, 0.06, 0.30, 0.30, 0.30]
    say("03", "v6 map example k=10/50/90: " + " / ".join(show(aq(v, A, k)) for k in (10, 50, 90)))
    say("04", "exact shares k=10/50/90: " + " / ".join(show(aq(v, A, k)) for k, v, A in (
        (10, [0.0, 0.0, 0.5], [0.011, 0.011, 0.198]), (50, [0.0, 0.0, 0.0, 0.5], [0.009, 0.009, 0.009, 0.027]), (90, [0.0] * 9 + [0.5], [0.1] * 10))))
    v, A = [0.0] * 30 + [0.4] * 70, [0.003] * 30 + [0.013] * 70
    say("05", f"30 % of faces but 9 % of area at zero: count p10 {show(wb.count_quantiles(v)[10])} | area p10 {show(aq(v, A, 10))}")

    for lo, hi in ((0.005, 0.35), (0.01, 0.35), (0.05, 0.25)):
        c = wb.compare_radius_rules([lo, hi], "0.5")
        g, n = c["log"], c["linear80"]
        say("06", f"a_c {lo:g}-{hi:g} um: log bins {g['n_bins']}, weakest bond phi x{g['weakest_phi_ratio']:.4f} F x{g['weakest_F_ratio']:.4f}"
                  f" | linear 80: phi x{n['weakest_phi_ratio']:.4f} F x{n['weakest_F_ratio']:.4f} | linear bins for the same 2 %: {math.ceil((hi - lo) / (2 * 0.02 * lo) - 1e-9)}")
    say("07", "log bins at 2 %: " + ", ".join(f"{lo:g}-{hi:g} um {wb.log_radius_bins([lo, hi], '0.6').n_bins}" for lo, hi in (
        (0.0001, 0.35), (0.001, 0.35), (0.02, 0.35), (0.05, 0.35), (0.001, 0.499))) + f" | at 1 %: 0.005-0.35 um {wb.log_radius_bins([0.005, 0.35], '0.5', '0.01').n_bins}")
    say("08", f"radius within 2 %: phi and G x{1.02 ** -2:.4f}-{1.02 ** 2:.4f}, F_rc and sigma x{1.02 ** -1.5:.4f}-{1.02 ** 1.5:.4f}")
    r = {name: (0.25 / float(b)) for name, b in (("requested", 0.05), ("linear 80", wb.linear80_radius_bins([0.05, 0.25]).a_used[0]), ("log", wb.log_radius_bins([0.05, 0.25], "0.5").a_used[0]))}
    say("09", "comparison (0.25) / main (requested 0.05) phi and sigma ratio: " + " | ".join(f"{k} {x ** 2:.4f} {x ** 1.5:.4f}" for k, x in r.items()))
    say("10", "comparison / main at the requested radius, then its range inside the log bins: " + " | ".join(
        f"a_c {a:g}: phi {(0.25 / a) ** 2:.3f} ({(0.25 / a / 1.02) ** 2:.3f}-{(0.25 / a * 1.02) ** 2:.3f}) sigma {(0.25 / a) ** 1.5:.3f} ({(0.25 / a / 1.02) ** 1.5:.3f}-{(0.25 / a * 1.02) ** 1.5:.3f})"
        for a in (0.05, 0.07, 0.30)))

    say("11", f"radii (1,7) and (5,5): sum a^2 {1 + 49} and {25 + 25} | capacity {1 + 7 * math.sqrt(7):.4f} and {10 * math.sqrt(5):.4f}")
    a_eq = math.sqrt((0.10 ** 2 + 0.25 ** 2) / 2.0)
    p, q = [wb.face_record(*two_bond_face(x, "0.322"), "S3", "0.11") for x in ((0.10, 0.25), (a_eq, a_eq))]
    say("12", f"radii (0.10,0.25) and ({a_eq:.6f} twice), A_GB 0.322, W 0.11: phi {p.phi:.6f} and {q.phi:.6f} | sigma_face {p.sigma:.4f} and {q.sigma:.4f} MPa ({(q.sigma / p.sigma - 1) * 100:+.2f} %)")
    f, two = two_bond_face((0.10, 0.25), "0.322", broken=("hold_2p5", "hold_3p0"))
    say("13", "two bonds, one lost, then both: " + " | ".join(f"{s} {x.face_class} phi {x.phi:.4f} sigma {x.sigma:.2f}" for s, x in ((s, wb.face_record(f, two, s, "0.11")) for s in wb.STATES)))
    say("14", f"compression P_op 3, t_f -3, F_n -3, A_GB 1: definition {wb.k_sc_tf(-3.0, -3.0, 1.0):+g} | v7 1*3/|-3| = {wb.k_sc_tf_from_abs(1.0, 3.0, -3.0):+g} | v6 1*3/(-3) = {1.0 * 3.0 / -3.0:+g}"
              f" ;; P_op 3.0, t_f -0.06, F_n -0.012, A_GB 0.3: definition {wb.k_sc_tf(-0.012, -0.06, 0.3):.4f} | v7 {0.012 / 0.9:.5f}*50 = {wb.k_sc_tf_from_abs(0.012 / 0.9, 3.0, -0.06):.4f}")
    b = wb.break_counts([wb.Bond(k, k, "0.1", "0.1", "1", br) for k, br in enumerate(("hold_2p5", "hold_2p5", ""))], "hold_3p0")
    say("15", "S3 3 bonds, 2 lost up to the 2.5 hold, 0 more up to 3.0: interval {n_break_S4_interval}/{n_entry_alive} | since S3 {n_break_cum_since_S3}/{n_bond_S3}".format(**b))
    say("16", f"F_n/F_rc 0.6 + F_s/F_sc 0.4: B 1, 1/B 1 | normal ratio lambda {1 / 0.6:.4f}")
    say("17", f"unbonded area share, one orientation (areas 1,1; one bond lost) next to another (area 2): in the row {0.5:g} | of all faces {0.25:g}"
              f" | isotropic |n_z| >= 0.866 holds {1 - 0.866:.3f} of the faces -> x{1 / (1 - 0.866):.2f}")
    say("18", f"sum A_bond / sum A_GB, bonded faces only over all faces: 9 % unbonded area x{1 / 0.91:.4f} | 50 % x{1 / 0.5:.4f}")
    say("19", "one 0.25 um bond on a small face (W 0.11): " + " | ".join(
        f"A_GB {A_GB}: phi {x.phi:.3f}, G_face {x.phi:.3f} W, sigma {x.sigma:.1f} MPa" for A_GB, x in ((A_GB, wb.face_record(*two_bond_face((0.25,), A_GB), "S3", "0.11")) for A_GB in ("0.10", "0.059"))))
    par = []
    for a1, a2 in ((0.10, 0.25), (0.12, 0.25)):
        F1, F2 = Frc(a1, 0.11), Frc(a2, 0.11)
        peak = max(F1 * (a1 + a2) / a1, F2)                    # same opening, k = 2 E* a: the weaker bond breaks first
        par.append(f"{a1:.2f}+{a2:.2f} um: sum {F1 + F2:.3f} uN, peak {peak:.3f} uN, sum is {((F1 + F2) / peak - 1) * 100:.1f} % larger")
    say("20", "two bonds pulled together (W 0.11): " + " | ".join(par))
    say("21", f"short form 84.1*sqrt(0.25/a)*sqrt(W/0.11): relative difference {abs(T(0.25, 0.11) - 84.1) / T(0.25, 0.11):.4e}")
    say("22", "W pairs for 3, 2, 1, 0 unbroken runs of a bed: " + ", ".join(str(n * (n - 1) // 2) for n in (3, 2, 1, 0)))

    # E4 · E6: face area borrowed (0.322 um2), one bond, no break.  Rounded once, at the end, to the digits the text shows.
    A_GB, beds = 0.322, (("10 MPa", 0.05, 0.07, 3), ("100 MPa", 0.14, 0.20, 2), ("400 MPa", 0.24, 0.30, 2))
    for tag, w in (("requested radius", 1.0), ("used radius within 2 %", 1.02)):
        say("23", f"E4 load/F_rc at 3.0 MPa, {tag}: " + " ; ".join(
            f"{name} " + " | ".join(f"W {W} {3.0 * A_GB / Frc(hi * w, W):.2f}-{3.0 * A_GB / Frc(lo / w, W):.2f}" for W in (0.11, 0.56))
            for name, lo, hi, _d in beds))
    say("23", f"E4 load/F_rc at 3.0 MPa, comparison arm 0.25 um: W 0.11 {3.0 * A_GB / Frc(0.25, 0.11):.2f}")
    for tag, w in (("requested radius", 1.0), ("used radius within 2 %", 1.02)):
        for name, lo, hi, d in beds:
            phi = [math.pi * a * a / A_GB for a in (lo / w, hi * w)]
            say("24", f"E6 {name}, {tag}: phi {phi[0]:.2f}-{phi[1]:.2f} | " + " | ".join(
                f"W {W} sigma {Frc(lo / w, W) / A_GB:.0f}-{Frc(hi * w, W) / A_GB:.0f} MPa, G {W * phi[0]:.{d}f}-{W * phi[1]:.{d}f} J/m2" for W in (0.11, 0.56)))
    return out


# ───────────────────────── tests ─────────────────────────

class TestNumbers(unittest.TestCase):
    def refuse(self, reason, fn, *a, **k):
        with self.assertRaises(wb.WeakBoundaryError) as cm:
            fn(*a, **k)
        self.assertEqual(cm.exception.reason, reason)

    def test_the_text_is_the_number(self):
        self.assertEqual([wb.canon(x) for x in (0.1, 0.29, 0.9999999999999999, 3, "0.290")],
                         ["0.1", "0.29", "0.9999999999999999", "3", "0.290"])
        self.assertEqual(wb.exact(0.29), F(29, 100))           # the decimal, not the binary neighbour
        self.assertEqual(wb.exact("5.9e-02"), F(59, 1000))
        self.assertEqual(float(wb.exact(0.07123456789012345)), 0.07123456789012345)
        if np is not None:
            self.assertEqual((wb.canon(np.float64(0.1)), wb.canon(np.int64(7))), ("0.1", "7"))

    def test_refuses_text_that_python_versions_read_differently(self):
        for t in ("1_0", " 0.1", "0.1 ", "0.1\n", "\uff10.\uff11", "1/3", "", "nan", "inf", "-", "."):
            self.refuse("not_a_decimal_text", wb.exact, t)
        for x in (None, True, [1], F(1, 3)):
            self.refuse("not_a_number", wb.canon, x)
        for x in (float("nan"), float("inf")):
            self.refuse("nonfinite", wb.exact, x)
        for t in ("1e999", "1e-999", "1e99999999999999999999999"):
            self.refuse("out_of_range", wb.exact, t)


class TestAreaQuantile(unittest.TestCase):
    refuse = TestNumbers.refuse

    def test_C103_29_of_290_is_ten_percent(self):
        v, A = [0, 1], [0.29, 2.61]
        self.assertEqual(v6_q_area(v, A, 10), (1, False, True))                 # 28.999999999999996 < 29.0
        q = wb.area_quantiles(v, A)[10]
        self.assertEqual((q.value, q.flags), (0.0, ("qa_eq_min",)))

    def test_C103_fifteen_digit_copy_changes_the_answer(self):
        v, A = [0, 1], [0.9999999999999999, 1.0]
        self.assertEqual(wb.area_quantiles(v, A)[50].value, 1.0)
        self.assertEqual(wb.area_quantiles(v, ["%.15g" % a for a in A])[50].value, 0.0)     # what a 15-digit file would give
        self.assertEqual(wb.area_quantiles(v, [wb.canon(a) for a in A])[50].value, 1.0)     # our file

    def test_C103_A102_flag_belongs_to_the_merged_value(self):
        v, A = [0.0, 0.0, 0.3, 0.5, 0.6], [0.06, 0.06, 0.30, 0.30, 0.30]        # the v6 map's own example
        self.assertEqual(v6_q_area(v, A, 10), (0.0, False, False))
        q = wb.area_quantiles(v, A)
        self.assertEqual([(q[k].value, q[k].flags) for k in (10, 50, 90)],
                         [(0.0, ("qa_eq_min",)), (0.5, ()), (0.6, ("qa_eq_max",))])

    def test_A102_exact_shares_at_k10_k50_k90(self):
        for k, v, A in ((10, [0.0, 0.0, 0.5], [0.011, 0.011, 0.198]),
                        (50, [0.0, 0.0, 0.0, 0.5], [0.009, 0.009, 0.009, 0.027]),
                        (90, [0.0] * 9 + [0.5], [0.1] * 10)):
            q = wb.area_quantiles(v, A, (k,))[k]
            self.assertEqual((q.value, q.flags), (0.0, ("qa_eq_min",)), k)
        self.assertEqual(v6_q_area([0.0, 0.0, 0.5], [0.011, 0.011, 0.198], 10)[0], 0.5)     # wrong on every version

    def test_A102_face_order_does_not_matter(self):
        self.assertNotEqual(v6_q_area([0.0, 0.0, 0.5], [0.05, 0.15, 0.80], 10), v6_q_area([0.0, 0.0, 0.5], [0.15, 0.05, 0.80], 10))
        self.assertEqual(wb.area_quantiles([0.0, 0.0, 0.5], [0.05, 0.15, 0.80]), wb.area_quantiles([0.0, 0.0, 0.5], [0.15, 0.05, 0.80]))
        rng = random.Random(4)
        v = [rng.choice((0.0, 0.0, 0.1, 0.25, 0.3)) for _ in range(40)]
        A = [rng.choice((0.1, 0.2, 0.3, 0.011, 0.198)) for _ in range(40)]
        want = wb.area_quantiles(v, A), wb.count_quantiles(v)
        for _ in range(20):
            p = list(range(40)); rng.shuffle(p)                # noqa: E702
            self.assertEqual((wb.area_quantiles([v[i] for i in p], [A[i] for i in p]), wb.count_quantiles([v[i] for i in p])), want)

    def test_empty_zero_area_and_single_value(self):
        self.assertEqual({q[:3] + (q.reason,) for q in wb.area_quantiles([], []).values()}, {(None, None, (), "no_face")})
        self.assertEqual({q[:3] + (q.reason,) for q in wb.area_quantiles([0, 1], [0, 0]).values()}, {(None, None, (), "zero_area")})
        self.assertEqual({(q.value, q.flags) for q in wb.area_quantiles([0.3, "0.30"], [1, 2]).values()},
                         {(0.3, ("qa_eq_min", "qa_eq_max"))})                   # one merged value = first and last group
        q = wb.area_quantiles([-1, 0, 1], [0, 1, 9], (10,))[10]                 # a face without area is not the minimum
        self.assertEqual((q.value, q.flags), (0.0, ("qa_eq_min",)))

    def test_refuses_bad_input(self):
        self.refuse("area_negative", wb.area_quantiles, [0], [-1])
        self.refuse("length_mismatch", wb.area_quantiles, [0, 1], [1])
        self.refuse("nonfinite", wb.area_quantiles, [float("nan")], [1])
        for ks in ((0,), (100,), (50.0,), (True,), ()):
            self.refuse("bad_quantile", wb.area_quantiles, [0], [1], ks)

    def test_against_the_definition_by_enumeration(self):
        """Every small case: p_k = smallest x with 100 * area(values <= x) >= k * total (written out directly)."""
        for v in itertools.product((0, 1, 2), repeat=3):
            for A in itertools.product((1, 2, 7), repeat=3):
                q = wb.area_quantiles(v, [F(a, 10) for a in A], (10, 33, 50, 90))
                for k in q:
                    want = min(x for x in v if 100 * sum(a for y, a in zip(v, A) if y <= x) >= k * sum(A))
                    self.assertEqual(q[k].exact, want)
                    self.assertEqual(q[k].flags, (("qa_eq_min",) if want == min(v) else ()) + (("qa_eq_max",) if want == max(v) else ()))

    def test_count_rule_is_v6_unchanged(self):
        rng = random.Random(1)
        for n in list(range(1, 45)) + [100, 101]:
            v = [rng.choice((0.0, 0.1, 0.2, 0.7)) for _ in range(n)]
            q = wb.count_quantiles(v, (1, 10, 50, 90, 99))
            for k in q:
                x, lo, hi = v6_q_count(v, k)
                self.assertEqual((q[k].value, q[k].flags), (x, (("q_eq_min",) if lo else ()) + (("q_eq_max",) if hi else ())))
        self.assertEqual(wb.count_quantiles([])[50], wb.Quantile(None, None, (), "no_face"))        # no flag at n = 0

    def test_count_and_area_differ_on_purpose(self):
        v, A = [0.0] * 30 + [0.4] * 70, [0.09 / 30] * 30 + [0.91 / 70] * 70     # 30 % of faces, 9 % of area
        self.assertEqual((wb.count_quantiles(v)[10].value, wb.area_quantiles(v, A)[10].value), (0.0, 0.4))


class TestRadius(unittest.TestCase):
    refuse = TestNumbers.refuse

    @unittest.skipIf(np is None or sys.version_info < (3, 10), "the runner itself needs numpy and Python 3.10+ (Path.write_text newline)")
    def test_linear80_is_the_runner_rule(self):
        import req03_trackb_pellet_runner as runner
        rng = random.Random(7)
        for lo, hi in ((0.005, 0.35), (0.05, 0.25), (0.0001, 0.52), (0.25, 0.25)):
            a = [lo, hi] + [rng.uniform(lo, hi) for _ in range(300)]
            geom = {"positions": [[0.0, 0.0, 0.0]] * 2, "pairs": [(1, 2, 0.9, x, 0.0) for x in a], "box_final_um": 12.0, "lz_bed_um": 9.0}
            with tempfile.TemporaryDirectory() as td:
                meta = runner._write_pellet_data_and_coeffs(
                    Path(td), geom, ["w"] * len(a), [0.11] * len(a), E_GPa=22.06, nu=0.356, r_s=1.0,
                    law_form="linear_brittle_energy_equivalent", Kn_law="flat_punch", zeta_damp=0.08)[2]
            b = wb.linear80_radius_bins(a)
            ours = [map_bpm_bond(E_GPa=22.06, nu=0.356, R_um=0.5, a_um=float(u), W_Jm2=0.11) for u in b.a_used]
            self.assertEqual([(p.k_r_micro, p.f_rc_micro) for p in ours], [(r[8], r[5]) for r in meta["bond_records"]])
            self.assertEqual(b.n_types, meta["n_btypes"])

    def test_linear80_source_lines_are_still_there(self):
        src = (_THIS_DIR / "req03_trackb_pellet_runner.py").read_text(encoding="utf-8")
        for line in ("n_a_bins: int = 80,", "a_lo = max(1e-3, float(np.min(a_arr)))", "a_hi = min(0.495, float(np.max(a_arr)))",
                     "edges = np.linspace(a_lo, a_hi + 1e-9, n_a_bins + 1)", "centers = 0.5 * (edges[:-1] + edges[1:])",
                     'bidx = int(np.clip(np.searchsorted(edges, a_val, side="right") - 1, 0, n_a_bins - 1))'):
            self.assertIn(line, src)

    def test_Q3_weakest_bond_two_rules_side_by_side(self):
        for (lo, hi), phi, F_, n_log in (((0.005, 0.35), 2.05, 1.71, 108), ((0.01, 0.35), 1.47, 1.34, 90), ((0.05, 0.25), 1.05, 1.04, 41)):
            c = wb.compare_radius_rules([hi, lo], "0.5")
            self.assertEqual((round(c["linear80"]["weakest_phi_ratio"], 2), round(c["linear80"]["weakest_F_ratio"], 2)), (phi, F_))
            self.assertEqual((c["log"]["n_bins"], c["log"]["n_moved"]), (n_log, 0))
            self.assertLessEqual(c["log"]["weakest_phi_ratio"], 1.02 ** 2)
            self.assertLessEqual(c["log"]["weakest_F_ratio"], 1.02 ** 1.5)

    def test_A104_clamp_moves_weak_bonds_only_in_the_old_rule(self):
        c = wb.compare_radius_rules([1e-4, 0.35], "0.5")
        self.assertEqual((round(c["linear80"]["weakest_phi_ratio"], 1), c["linear80"]["n_moved"]), (1012.0, 1))
        self.assertEqual(c["log"]["n_moved"], 0)
        self.assertLessEqual(c["log"]["rel_err_max"], 0.02)

    def test_C107_ratio_uses_the_radius_that_was_calculated_with(self):
        def ratios(rule):
            main = rule(["0.05", "0.25"], "0.5").a_used[0]
            return float((F("0.25") / wb.exact(main)) ** 2), float(F("0.25") / wb.exact(main)) ** 1.5
        want = ratios(lambda a, R: wb.RadiusBins("none", 0, 0, tuple(a), tuple(a), F(0), ()))
        self.assertEqual([round(x, 4) for x in want], [25.0, 11.1803])
        self.assertEqual([round(x, 4) for x in ratios(lambda a, R: wb.linear80_radius_bins(a))], [23.7954, 10.7738])
        got = ratios(wb.log_radius_bins)
        self.assertTrue(25.0 / 1.02 ** 2 <= got[0] <= 25.0 * 1.02 ** 2, got)
        self.assertEqual(set(wb.log_radius_bins(["0.25"] * 5, "0.5").a_used), {"0.25"})           # comparison arm = exactly 0.25
        self.assertEqual(wb.log_radius_bins([0.07123456789012345] * 2, "0.5").a_used, ("0.07123456789012345",) * 2)

    def test_log_rule_bound_holds_for_every_bond(self):
        rng = random.Random(11)
        for lo, hi, eps in ((0.005, 0.35, "0.02"), (1e-4, 0.499, "0.02"), (0.2, 0.2001, "0.02"), (0.03, 0.3, "0.01"), (0.1, 0.1 * 1.02 ** 2, "0.02")):
            a = [lo, hi] + [math.exp(rng.uniform(math.log(lo), math.log(hi))) for _ in range(500)]
            b = wb.log_radius_bins(a, 0.6, eps)
            for r, u in zip(b.a_req, b.a_used):
                self.assertLessEqual(abs(wb.exact(u) - wb.exact(r)), F(eps) * wb.exact(r))
            self.assertEqual((b.moved, b.a_req), ((), tuple(repr(x) for x in a)))
            self.assertLessEqual(b.n_types, b.n_bins)
            need = math.log(hi / lo) / (2 * math.log(1 + float(eps)))
            self.assertIn(b.n_bins, (max(1, math.ceil(need - 1e-9)), max(1, math.ceil(need - 1e-9)) + 1))

    def test_log_rule_is_the_smallest_number_of_bins(self):
        self.assertEqual([wb.log_radius_bins([0.005, 0.35], "0.5", e).n_bins for e in ("0.02", "0.01")], [108, 214])
        self.assertEqual(math.ceil((0.35 - 0.005) / (2 * 0.02 * 0.005)), 1725)                    # equal steps for the same 2 %

    def test_log_rule_same_digits_everywhere(self):
        """Literal digits: ln and exp come from `decimal`, so machine and Python version do not matter."""
        a = [0.05, 0.0621, 0.07, 0.11, 0.2, 0.25]
        want = ("0.0509910586642", "0.06204892664", "0.0698036962253", "0.111803398875", "0.201453928003", "0.245141017415")
        b = wb.log_radius_bins(a, "0.5")
        self.assertEqual((b.n_bins, b.a_used), (41, want))
        for x, u in zip(a, b.a_used):                          # the same centres from the plain formula
            k = min(range(41), key=lambda k: abs(math.log(0.05 * 5.0 ** ((2 * k + 1) / 82.0) / x)))
            self.assertAlmostEqual(float(u) / (0.05 * 5.0 ** ((2 * k + 1) / 82.0)), 1.0, places=11)
        self.assertEqual(wb.log_radius_bins(a[::-1], "0.5").a_used, want[::-1])                   # bond order does not matter
        self.assertEqual(wb.log_radius_bins([repr(x) for x in a], "0.5").a_used, want)            # text or float

    def test_A104_bad_radius_is_refused_by_name(self):
        ok = 0.1
        for bad, why in ((None, "ac_missing"), (float("nan"), "ac_nonfinite"), (float("inf"), "ac_nonfinite"), (0.0, "ac_nonpositive"),
                         (-0.1, "ac_nonpositive"), (0.5, "ac_ge_R"), (0.52, "ac_ge_R"), ("x", "ac_not_a_number")):
            self.refuse(why, wb.log_radius_bins, [ok, bad, ok], "0.5")
        self.refuse("ac_ge_R", wb.log_radius_bins, [0.1, 0.52], ["0.6", "0.51"])                  # its own pair: min(R_i, R_j)
        self.assertEqual(wb.log_radius_bins([0.1, 0.52], ["0.6", "0.6"]).a_req, ("0.1", "0.52"))  # grown radius is allowed
        self.refuse("a_used_ge_R", wb.log_radius_bins, [0.4999, 0.51], ["0.5", "0.6"])             # bin value 0.50492 would not fit
        self.refuse("ac_no_bond", wb.log_radius_bins, [], "0.5")
        self.refuse("bad_rel_err", wb.log_radius_bins, [0.1, 0.2], "0.5", 0)
        with self.assertRaises(ValueError):                                                       # the mapping itself refuses too
            map_bpm_bond(a_um=0.5, R_um=0.5)

    def test_A104_grown_radius_changes_nothing_when_mass_is_kept(self):
        base = map_bpm_bond(a_um=0.2, W_Jm2=0.11, R_um=0.5, rho_g_cm3=1.64)
        for R in (0.53, 0.61):                                 # R = min(R_i, R_j) after compaction, density 1.64 (R0/R)^3
            p = map_bpm_bond(a_um=0.2, W_Jm2=0.11, R_um=R, rho_g_cm3=1.64 * (0.5 / R) ** 3)
            self.assertEqual((p.k_r_micro, p.f_rc_micro), (base.k_r_micro, base.f_rc_micro))
            self.assertAlmostEqual(p.T_b_ns / base.T_b_ns, 1.0, places=12)


class TestFaces(unittest.TestCase):
    refuse = TestNumbers.refuse

    def test_C107_phi_and_strength_use_the_same_radius_as_the_coefficients(self):
        r = wb.face_records(make_run(), "S3")[1]
        (b,), A = r.bonds, 1.0
        self.assertNotEqual(wb.exact(b.a_req_um), wb.exact(b.a_used_um))
        self.assertEqual(r.phi, math.pi * float(wb.exact(b.a_used_um) ** 2) / A)
        p = map_bpm_bond(E_GPa=22.06, nu=0.356, R_um=0.5, a_um=float(b.a_used_um), W_Jm2=0.11)
        self.assertAlmostEqual(r.sigma / (p.T_n_max_MPa * p.A_b_um2 / A), 1.0, places=11)        # one bond: T_n,max * phi

    def test_orientation_edges_are_the_written_numbers(self):
        self.assertEqual([wb.orient_bin(z) for z in ("0.499", "0.5", "0.865", "0.866", "-0.866", "-1", "0")],
                         ["nz_lt_0.5", "nz_0.5_0.866", "nz_0.5_0.866", "nz_ge_0.866", "nz_ge_0.866", "nz_ge_0.866", "nz_lt_0.5"])

    def test_C101_radii_1_7_and_5_5_are_different_faces(self):
        rec = {}
        for pair in ((1, 7), (5, 5)):
            f = wb.Face(1, 1, 2, "1", ("0", "0", "1"), ("0", "0", "0"), "inner", "bonded")
            all4 = [wb.Bond(k + 1, 1, str(a), str(a), wb.canon(1000.0 * a * math.sqrt(a)), "" if k in ((0, 1) if pair == (1, 7) else (2, 3)) else "hold_2p5")
                    for k, a in enumerate((1, 7, 5, 5))]
            rec[pair] = wb.face_record(f, all4, "hold_2p5", "0.11")
        a, b = rec[(1, 7)], rec[(5, 5)]
        self.assertEqual((a.key, len(a.bonds), a.n_bond_S3), (b.key, len(b.bonds), b.n_bond_S3))  # same phi, alive, broken
        self.assertEqual((round(a.sigma, 4), round(b.sigma, 4)), (19.5203, 22.3607))
        self.assertEqual([[x.bond_id for x in r.bonds] for r in (a, b)], [[1, 2], [3, 4]])

    def test_A103_same_phi_different_strength(self):
        a_eq = math.sqrt((0.10 ** 2 + 0.25 ** 2) / 2.0)
        r = [wb.face_record(*two_bond_face(p, "0.322"), "S3", "0.11") for p in ((0.10, 0.25), (a_eq, a_eq))]
        self.assertEqual([round(x.phi, 6) for x in r], [0.707346, 0.707346])
        self.assertEqual([round(x.sigma, 2) for x in r], [64.27, 68.18])
        self.assertEqual(r[0].G, 0.11 * r[0].phi)

    def test_C101_only_the_last_bond_makes_a_face_unbonded(self):
        f, two = two_bond_face((0.10, 0.25), "0.322", broken=("hold_2p5", "hold_3p0"))
        got = [wb.face_record(f, two, s, "0.11") for s in wb.STATES]
        self.assertEqual([(r.face_class, len(r.bonds), r.n_bond_S3) for r in got], [("bonded", 2, 2), ("bonded", 1, 2), ("broken", 0, 2)])
        self.assertEqual((got[2].phi, got[2].sigma, got[2].G), (0.0, 0.0, 0.0))
        self.assertTrue(got[0].phi > got[1].phi > 0.0)

    def test_A201_phi_above_one_is_not_cut(self):
        for A_GB, phi, sigma in (("0.10", 1.963, 165.2), ("0.059", 3.328, 279.9)):
            f, b = two_bond_face((0.25,), A_GB)
            r = wb.face_record(f, b, "S3", "0.11")
            self.assertEqual((round(r.phi, 3), round(r.sigma, 1), round(r.G / 0.11, 3)), (phi, sigma, phi))

    def test_refuses_records_that_do_not_fit(self):
        f, b = two_bond_face((0.10, 0.25), "0.322")
        self.refuse("s3_class_mismatch", wb.face_record, f._replace(s3_class="pore_nbr"), b, "S3", "0.11")
        self.refuse("s3_class_mismatch", wb.face_record, f, [], "S3", "0.11")
        self.refuse("bond_face_mismatch", wb.face_record, f, [b[0], b[0]], "S3", "0.11")
        self.refuse("area_nonpositive", wb.face_record, f._replace(A_GB_um2="0"), b, "S3", "0.11")
        self.refuse("bad_state", wb.face_record, f, [b[0]._replace(broken_in="S5")], "S3", "0.11")
        run = make_run()
        self.refuse("bond_face_mismatch", wb.face_records, run._replace(faces=run.faces[1:] + run.faces[1:2]), "S3")
        self.refuse("bond_face_mismatch", wb.face_records, run._replace(faces=run.faces[:-1]), "S3")


class TestTable(unittest.TestCase):
    def row(self, recs, bin_="all", pop="inner", rows="all_faces"):
        return wb.distribution_row(recs, bin_, pop, rows)

    @staticmethod
    def codex_203():
        """One orientation: areas 1 and 1 (never bonded; last bond broken).  Another: area 2, alive."""
        mk = lambda i, A, nz, cls: wb.Face(i, i, i + 1, A, normal(nz), ("0", "0", "0"), "inner", cls)      # noqa: E731
        bond = lambda i, br: wb.Bond(i, i, "0.1", "0.1", wb.critical_force_nN("0.1", "0.11"), br)          # noqa: E731
        run = make_run()
        return run._replace(faces=(mk(1, "1", "0.9", "pore_nbr"), mk(2, "1", "0.9", "bonded"), mk(3, "2", "0.1", "bonded")),
                            bonds=(bond(2, "hold_2p5"), bond(3, "")))

    def test_C203_A103_unbonded_share_is_of_the_row_it_stands_in(self):
        recs = wb.face_records(self.codex_203(), "hold_2p5")
        top, whole = self.row(recs, "nz_ge_0.866"), self.row(recs)
        self.assertEqual((top["ub_broken_area_frac"], top["ub_broken_count_frac"]), ("0.5", "0.5"))
        self.assertEqual((whole["ub_broken_area_frac"], whole["A_face_um2"], top["A_face_um2"]), ("0.25", "4.0", "2.0"))
        # 'share of the whole' follows from the two areas on the rows: 0.5 * 2 / 4
        self.assertEqual(0.5 * float(top["A_face_um2"]) / float(whole["A_face_um2"]), 0.25)

    def test_C203_zero_stays_zero_where_no_bond_is_left(self):
        recs = wb.face_records(self.codex_203(), "hold_2p5")
        every, only = self.row(recs, "nz_ge_0.866"), self.row(recs, "nz_ge_0.866", rows="bonded_faces")
        self.assertEqual([every[c] for c in ("phi_p10", "phi_p90", "phi_aw_p50", "sigma_face_p50_MPa", "G_face_aw_p90_Jm2", "phi_area_total")], ["0.0"] * 6)
        self.assertEqual((every["n_face"], every["n_face_bonded"], every["dist_na_reason"]), ("2", "0", ""))
        self.assertIn("phi_aw_p10=qa_eq_min", every["qa_flags"])
        self.assertEqual({only[c] for c in ("phi_p10", "phi_aw_p50", "phi_area_total", "sigma_face_p50_MPa", "ub_broken_area_frac")}, {"N/A"})
        self.assertEqual((only["n_face"], only["dist_na_reason"], only["q_flags"]), ("0", "no_bonded_face_in_bin;bonded_only_row", ""))

    def test_A103_bonded_row_has_its_own_area(self):
        for share, ratio in (("9", 1.0989), ("50", 2.0)):      # percent of area without a bond
            A = (share, str(100 - int(share)))
            run = self.codex_203()
            run = run._replace(faces=(run.faces[0]._replace(A_GB_um2=A[0]), run.faces[1]._replace(A_GB_um2=A[1])), bonds=(run.bonds[0]._replace(broken_in=""),))
            recs = wb.face_records(run, "hold_2p5")
            every, only = self.row(recs), self.row(recs, rows="bonded_faces")
            self.assertAlmostEqual(float(only["phi_area_total"]) / float(every["phi_area_total"]), ratio, places=4)
            self.assertEqual((only["ub_pore_nbr_area_frac"], only["dist_na_reason"], every["ub_pore_nbr_area_frac"]), ("N/A", "bonded_only_row", str(int(share) / 100)))

    def test_A201_cut_at_one_is_a_side_column(self):
        run = self.codex_203()
        f, b = two_bond_face((0.25,), "0.10")
        recs = wb.face_records(run._replace(faces=(f, run.faces[0]._replace(face_id=2, A_GB_um2="0.10")), bonds=tuple(b)), "hold_2p5")
        r = self.row(recs)
        self.assertEqual((round(float(r["phi_p90"]), 3), r["n_face_phi_gt1"]), (1.963, "1"))
        self.assertEqual((round(float(r["phi_area_total"]), 4), r["phi_area_total_cap1"]), (0.9817, "0.5"))

    def test_G_is_W_times_phi_and_two_bond_faces_are_counted(self):
        r = wb.distribution_row(wb.face_records(make_run(W="0.28"), "hold_2p5"), "all", "inner", "bonded_faces")
        for tag in ("p10", "p50", "p90", "aw_p10", "aw_p50", "aw_p90"):
            self.assertAlmostEqual(float(r[f"G_face_{tag}_Jm2"]) / float(r[f"phi_{tag}"]), 0.28, places=12)
        self.assertEqual((r["n_face"], r["n_face_multi_bond"]), ("2", "1"))

    def test_boundary_and_empty_rows(self):
        recs = wb.face_records(make_run(), "hold_2p5")
        b = self.row(recs, pop="boundary")
        self.assertEqual((b["n_face"], b["ub_pore_nbr_count_frac"], b["dist_na_reason"]), ("1", "N/A", "boundary_row"))
        e = self.row(recs, "nz_ge_0.866", pop="boundary")
        self.assertEqual((e["n_face"], e["phi_p50"], e["dist_na_reason"]), ("0", "N/A", "no_face_in_bin;boundary_row"))

    def test_A301_S3_rows_have_fixed_cells(self):
        rows = wb.table_rows(make_run(), "S3")
        self.assertEqual(len(rows), 16)
        for r in rows:
            self.assertEqual({r[c] for c in ("P_op_MPa", "s4_settled", "s4_wcheck", "n_break_S4_interval", "n_entry_alive", "face_list_ref")}, {"N/A"})
            self.assertEqual((r["n_break_cum_since_S3"], r["handover"]), ("0", "report_only"))

    def test_C106_counts_belong_to_the_row(self):
        rows = {(r["orient_bin"], r["population"]): r for r in wb.table_rows(make_run(), "hold_3p0") if r["rows"] == "all_faces"}
        got = {k: tuple(rows[k][c] for c in wb.BREAK_COLUMNS) for k in (("all", "inner"), ("nz_ge_0.866", "inner"), ("nz_lt_0.5", "inner"), ("all", "boundary"))}
        self.assertEqual(got, {("all", "inner"): ("1", "3", "2", "4"), ("nz_ge_0.866", "inner"): ("0", "0", "1", "1"),
                               ("nz_lt_0.5", "inner"): ("1", "2", "1", "2"), ("all", "boundary"): ("0", "1", "0", "1")})


class TestHandover(unittest.TestCase):
    refuse = TestNumbers.refuse

    def test_C102_only_GO_states_get_a_file(self):
        self.assertEqual(set(wb.handover_copies(make_run())), {"hold_2p5"})
        self.assertEqual(set(wb.handover_copies(make_run(qual={"hold_2p5": dict(HOLD), "hold_3p0": dict(GO)}))), {"hold_3p0"})
        self.assertEqual(set(wb.handover_copies(make_run(qual={"hold_2p5": dict(GO), "hold_3p0": dict(GO)}))), {"hold_2p5", "hold_3p0"})
        for word in ("HOLD", "N/A", "go", "report_only", ""):
            self.assertEqual(wb.handover_copies(make_run(qual={"hold_2p5": dict(GO, handover=word), "hold_3p0": {}})), {})

    def test_C102_nothing_of_the_other_state_is_in_the_copy(self):
        base = wb.handover_copies(make_run())["hold_2p5"]
        text = (base.faces_csv + base.table_csv).decode("utf-8")
        self.assertNotIn("hold_3p0", text)
        self.assertNotIn("S3,", base.faces_csv.decode("utf-8").split("\n", 1)[1].replace("n_bond_S3,", ""))
        for broken in itertools.product(("", "hold_3p0"), repeat=4):            # any other history of the HOLD interval
            other = make_run(broken=("hold_2p5",) + broken, qual={"hold_2p5": dict(GO), "hold_3p0": dict(HOLD, na_reason="something_else")})
            self.assertEqual(wb.handover_copies(other)["hold_2p5"], base)
        q = {"hold_2p5": dict(HOLD), "hold_3p0": dict(GO)}
        a = wb.handover_copies(make_run(qual=q))["hold_3p0"]
        b = wb.handover_copies(make_run(qual=dict(q, hold_2p5=dict(HOLD, na_reason="z")), broken=("hold_3p0", "", "hold_3p0", "", "")))["hold_3p0"]
        self.assertEqual(a.faces_csv, b.faces_csv)             # in which interval a bond broke is not on the face list

    def test_A101_every_required_column_and_the_sentence(self):
        need = ("omitted_repulsion_class", "force_source", "force_sign_test", "pressure_history", "n_excluded_source", "n_excluded_geom",
                "frac_excluded_geom_S3", "frac_excluded_geom_S4_increment", "exclusion_reasons", "n_break_S4_interval",
                "n_break_cum_since_S3", "n_entry_alive", "n_bond_S3", "s4_settled", "a_b_rule", "W_basis", "bonding_fraction_basis",
                "limit_statement", "handover", "face_list_ref")
        c = wb.handover_copies(make_run())["hold_2p5"]
        for blob, cols, more in ((c.table_csv, wb.TABLE_COLUMNS, need), (c.faces_csv, wb.COPY_COLUMNS, ("P_fab_MPa", "W_basis", "bonding_fraction_basis", "limit_statement"))):
            lines = blob.decode("utf-8").split("\n")
            self.assertEqual((lines[0], lines[-1]), (",".join(cols), ""))
            for line in lines[1:-1]:
                row = dict(zip(cols, line.split(",")))
                self.assertEqual([k for k in more if not row.get(k)], [])
                self.assertEqual((row["W_basis"], row["bonding_fraction_basis"], row["limit_statement"]),
                                 ("crystalline_GB_upper_bound_Xie2024", "all_contacts_bonded_upper_bound", wb.LIMIT_STATEMENT))
        self.assertEqual(wb.LIMIT_STATEMENT, "전 접촉 결합과 결정 입계 W 를 가정한 상한 쪽 시나리오다.  냉간 성형체 실측 보정과 펠릿 강도의 "
                                             "엄밀한 상한은 확인하지 않았다.")
        self.assertEqual(len(c.table_csv.decode("utf-8").split("\n")), 1 + 16 + 1)
        self.assertEqual(len(c.faces_csv.decode("utf-8").split("\n")), 1 + 6 + 1)

    def test_hash_is_the_hash_of_that_very_copy(self):
        c = wb.handover_copies(make_run())["hold_2p5"]
        self.assertEqual((c.faces_sha256, c.table_sha256), (hashlib.sha256(c.faces_csv).hexdigest(), hashlib.sha256(c.table_csv).hexdigest()))
        self.assertEqual(c.table_csv.decode("utf-8").count(f"{c.faces_name}:sha256={c.faces_sha256}"), 16)
        self.refuse("face_list_hash_mismatch", wb.read_face_copy, c.faces_csv.replace(b"inner", b"Inner", 1), c.faces_sha256)
        self.assertNotIn(b"\r", c.faces_csv + c.table_csv)

    def test_the_copy_alone_gives_the_same_numbers(self):
        both = {"hold_2p5": dict(GO), "hold_3p0": dict(GO)}
        for W in ("0.11", "0.28", "0.56"):
            run = make_run(W=W, qual=both)
            for state, c in wb.handover_copies(run).items():
                back, here = wb.read_face_copy(c.faces_csv, c.faces_sha256), wb.face_records(run, state)
                self.assertEqual(back, here)
                for bin_, pop, rows in itertools.product(wb.ORIENT_BINS, ("inner", "boundary"), ("all_faces", "bonded_faces")):
                    self.assertEqual(wb.distribution_row(back, bin_, pop, rows), wb.distribution_row(here, bin_, pop, rows))
        self.assertEqual([len(r.bonds) for r in wb.read_face_copy(*(lambda c: (c.faces_csv, c.faces_sha256))(wb.handover_copies(run)["hold_2p5"]))],
                         [0, 0, 2, 1, 0, 1])                   # face 3 keeps both of its bonds in the 2.5 MPa copy

    def test_the_reader_rebuilds_the_table_without_our_module(self):
        """Only the two files and the written definitions (own code, exact decimals): every distribution cell comes out the same."""
        c = wb.handover_copies(make_run(W="0.28"))["hold_2p5"]
        table, faces = [[dict(zip(x[0].split(","), y.split(","))) for y in x[1:-1]] for x in
                        (b.decode("utf-8").split("\n") for b in (c.table_csv, c.faces_csv))]
        for row in table:
            sel = [f for f in faces if f["population"] == row["population"] and row["orient_bin"] in ("all", f["orient_bin"])
                   and (row["rows"] == "all_faces" or f["face_class"] == "bonded")]
            self.assertEqual(int(row["n_face"]), len(sel))
            total = sum((F(f["A_GB_um2"]) for f in sel), F(0))
            self.assertEqual(float(row["A_face_um2"]), float(total))
            for name, col, unit in (("phi", "phi_f", ""), ("sigma_face", "sigma_face_MPa", "_MPa"), ("G_face", "G_face_Jm2", "_Jm2")):
                xs = sorted(F(f[col]) for f in sel)
                for k in (10, 50, 90):
                    count, area = row[f"{name}_p{k}{unit}"], row[f"{name}_aw_p{k}{unit}"]
                    if not sel:
                        self.assertEqual((count, area), ("N/A", "N/A"))
                        continue
                    self.assertEqual(F(count), xs[-(-len(xs) * k // 100) - 1])
                    self.assertEqual(F(area), min(x for x in xs if 100 * sum(F(f["A_GB_um2"]) for f in sel if F(f[col]) <= x) >= k * total))
            for cls in ("pore_nbr", "geo_only", "broken"):
                got = row[f"ub_{cls}_count_frac"], row[f"ub_{cls}_area_frac"]
                if row["rows"] == "bonded_faces" or row["population"] == "boundary" or not sel:
                    self.assertEqual(got, ("N/A", "N/A"))
                else:
                    mine = [F(f["A_GB_um2"]) for f in sel if f["face_class"] == cls]
                    self.assertEqual(tuple(map(float, got)), (len(mine) / len(sel), float(sum(mine, F(0)) / total)))

    def test_C103_an_area_keeps_its_digits_through_the_file(self):
        run = make_run()
        A = (0.9999999999999999, 1.0)
        faces = tuple(run.faces[k]._replace(face_id=k + 1, A_GB_um2=wb.canon(A[k]), n=normal("0.9")) for k in range(2))
        run = run._replace(faces=faces, bonds=(run.bonds[1]._replace(face_id=2),))
        c = wb.handover_copies(run)["hold_2p5"]
        row = wb.distribution_row(wb.read_face_copy(c.faces_csv, c.faces_sha256), "all", "inner", "all_faces")
        self.assertNotEqual(row["phi_aw_p50"], "0.0")          # 0.9999999999999999 of 1.9999999999999999 is below one half
        self.assertIn(b",0.9999999999999999,", c.faces_csv)

    def test_A102_order_and_names_of_faces_do_not_matter(self):
        run = make_run()
        want = wb.handover_copies(run)["hold_2p5"]
        self.assertEqual(wb.handover_copies(run._replace(faces=run.faces[::-1], bonds=run.bonds[::-1]))["hold_2p5"], want)
        new = {1: 40, 2: 3, 3: 17, 4: 5, 5: 90, 6: 1}
        other = run._replace(faces=tuple(f._replace(face_id=new[f.face_id]) for f in run.faces),
                             bonds=tuple(b._replace(face_id=new[b.face_id]) for b in run.bonds))
        for bin_, rows in itertools.product(wb.ORIENT_BINS, ("all_faces", "bonded_faces")):
            self.assertEqual(*[wb.distribution_row(wb.face_records(r, "hold_2p5"), bin_, "inner", rows) for r in (run, other)])

    def test_C101_shortened_bond_list_or_edited_value_is_refused(self):
        c = wb.handover_copies(make_run())["hold_2p5"]
        text = c.faces_csv.decode("utf-8")
        line = next(x for x in text.split("\n") if ",2;3," in x)
        cells = dict(zip(wb.COPY_COLUMNS, line.split(",")))
        self.assertEqual([len(cells[k].split(";")) for k in ("bond_ids", "a_req_um", "a_used_um", "F_rc_nN")], [2] * 4)
        for old, new, why in ((cells["F_rc_nN"], cells["F_rc_nN"].split(";")[0], "bond_list_collapsed"), (",2;3,", ",2,", "bond_list_collapsed"),
                              ("," + cells["sigma_face_MPa"] + ",", ",1.5,", "face_value_mismatch"), (",bonded,2;3", ",broken,2;3", "face_value_mismatch")):
            data = text.replace(line, line.replace(old, new, 1)).encode("utf-8")
            self.refuse(why, wb.read_face_copy, data, hashlib.sha256(data).hexdigest())

    def test_GO_that_contradicts_the_conditions_is_refused(self):
        for bad in (dict(s4_settled="S4_not_settled"), dict(force_sign_test="na"), dict(s4_wcheck="fail"), dict(s4_wcheck="wcheck_normal_na"),
                    dict(s4_wcheck="wcheck_tech_hold"), dict(n_excluded_source="1"), dict(exclusion_reasons=""), dict(pressure_history=""),
                    dict(frac_excluded_geom_S4_increment="0.01")):
            self.refuse("go_contradicted", wb.handover_copies, make_run(qual={"hold_2p5": dict(GO, **bad), "hold_3p0": {}}))
        for good in ("wcheck_na_breaks", "wcheck_no_pair"):
            self.assertEqual(set(wb.handover_copies(make_run(qual={"hold_2p5": dict(GO, s4_wcheck=good), "hold_3p0": {}}))), {"hold_2p5"})
        self.refuse("go_contradicted", wb.handover_copies, make_run(arm="D3"))
        run = make_run()
        self.refuse("bad_run_id", wb.handover_copies, run._replace(keys=dict(run.keys, run_id="a,b")))
        self.refuse("handover_column_missing", wb.handover_copies, run._replace(keys=dict(run.keys, seed="")))
        with mock.patch.object(wb, "read_face_copy", return_value=[]):
            self.refuse("copy_does_not_rebuild", wb.handover_copies, run)
        self.refuse("bad_cell", wb.handover_copies, run._replace(keys=dict(run.keys, a_b_rule='a"c')))

    def test_A202_three_W_runs_share_one_bond_list(self):
        same = {wb.bond_list_digest(make_run(W=w)) for w in ("0.11", "0.28", "0.56")}
        self.assertEqual(len(same), 1)
        self.assertNotIn(wb.bond_list_digest(make_run(a_req=("0.05", "0.1", "0.25", "0.07", "0.12000000000000001"))), same)


class TestSmallRules(unittest.TestCase):
    refuse = TestNumbers.refuse

    def test_C104_normal_only_needs_a_normal_that_was_compared(self):
        P = lambda *s: dict(zip(wb.COMPONENTS, s))             # noqa: E731
        case = P("na", "pass", "pass", "pass"), P("na", "pass", "pass", "na")
        self.assertEqual([v6_components(c) for c in case], ["(정해지지 않음)", "normal_only"])
        for c in case:
            self.assertEqual(wb.wcheck_status([c]), ("wcheck_normal_na", "normal_na", "N/A"))
        self.assertEqual(wb.wcheck_status([P("pass", "pass", "pass", "na")]), ("pass", "normal_only", "ok"))
        self.assertEqual(wb.wcheck_status([P("pass", "pass", "pass", "pass")] * 3), ("pass", "four", "ok"))
        self.assertEqual(wb.wcheck_status([P("na", "exceed", "pass", "pass")]), ("fail", "normal_na", "HOLD"))      # an excess is not hidden
        self.assertEqual(wb.wcheck_status([P("pass", "pass", "pass", "pass"), P("na", "pass", "pass", "pass")])[0], "wcheck_normal_na")
        self.assertEqual(wb.wcheck_status([P("nonfinite", "pass", "pass", "pass")])[0], "wcheck_tech_hold")
        self.assertEqual(wb.wcheck_status([P("pass", "pass", "pass", "pass")], same_setup=False)[2], "HOLD")

    def test_C302_no_pair_is_not_the_same_as_no_comparison(self):
        self.assertEqual(wb.wcheck_status([], n_W=1), ("wcheck_no_pair", "na", "ok"))
        self.assertEqual(wb.wcheck_status([]), ("wcheck_na_breaks", "na", "ok"))
        self.assertEqual([math.factorial(3 - k) // 2 for k in range(2)] + [0, 0], [3, 1, 0, 0])   # unbroken runs 3, 2, 1, 0 -> pairs
        self.refuse("bad_wcheck_input", wb.wcheck_status, [{"Fn": "pass"}])

    def test_C105_compression_keeps_its_sign(self):
        P_op, t_f, F_n, A = 3.0, -3.0, -3.0, 1.0
        k_abs = abs(F_n) / (P_op * A)
        self.assertEqual((wb.k_sc_tf(F_n, t_f, A), wb.k_sc_tf_from_abs(k_abs, P_op, t_f), k_abs * P_op / t_f), (1.0, 1.0, -1.0))
        self.assertEqual(wb.k_sc_tf(3.0, 3.0, 1.0), wb.k_sc_tf_from_abs(1.0, 3.0, 3.0))
        for F_n, t_f in ((-0.012, -0.06), (0.012, 0.06)):
            self.assertAlmostEqual(wb.k_sc_tf(F_n, t_f, 0.3), wb.k_sc_tf_from_abs(0.012 / (3.0 * 0.3), 3.0, t_f), places=12)
        self.refuse("sign_mismatch", wb.k_sc_tf, -1.0, 1.0, 1.0)

    def test_C106_interval_and_cumulative_are_two_pairs(self):
        bonds = [wb.Bond(k, k, "0.1", "0.1", "1", br) for k, br in enumerate(("hold_2p5", "hold_2p5", ""))]
        self.assertEqual(tuple(wb.break_counts(bonds, "hold_2p5").values()), (2, 3, 2, 3))
        self.assertEqual(tuple(wb.break_counts(bonds, "hold_3p0").values()), (0, 1, 2, 3))        # v6 wording gave 2 / 1


class TestRegistrationText(unittest.TestCase):
    """The registration (v7) and its map say exactly what the module does."""
    REG = ROOT / "docs/reviews/w_ad_req04_pellet_prereg_draft_v7_20261222.md"
    MAP = ROOT / "docs/reviews/w_ad_req04_pellet_v7_changes_20261222.md"
    V6 = ROOT / "docs/reviews/w_ad_req04_pellet_prereg_draft_v6_20261221.md"

    @staticmethod
    def names(line):
        """`phi_{p10,p50}` -> phi_p10, phi_p50 (every back-quoted name of the line, in order)."""
        out = []
        for token in re.findall(r"`([^`]+)`", line):
            parts = [p.split(",") if k % 2 else [p] for k, p in enumerate(re.split(r"\{([^}]*)\}", token))]
            out += ["".join(x) for x in itertools.product(*parts)]
        return tuple(out)

    def line(self, start):
        hits = [x for x in self.REG.read_text(encoding="utf-8").split("\n") if x.startswith(start)]
        self.assertEqual(len(hits), 1, start)
        return hits[0]

    def test_column_lists_are_the_module_lists(self):
        self.assertEqual(self.names(self.line("약한 입계 넘김 표의 열 (")), wb.TABLE_COLUMNS)
        self.assertEqual(self.names(self.line("면 사본의 열 (")), wb.COPY_COLUMNS)

    def test_limiting_sentence_and_share_sentence(self):
        text, old = self.REG.read_text(encoding="utf-8"), self.V6.read_text(encoding="utf-8")
        self.assertIn(f'"{wb.LIMIT_STATEMENT}"', text)
        share = re.search(r"이 등록의 몫 = [^\n]*?손상 길이는 내지 않는다\.", old).group(0)
        self.assertEqual((text.count(share), "문장 맞음" in text), (2, True))              # head and section 0, word for word

    def test_every_named_reason_is_in_the_text(self):
        text = self.REG.read_text(encoding="utf-8")
        for name in ("ac_missing", "ac_nonfinite", "ac_nonpositive", "ac_ge_R", "ac_source_invalid", "wcheck_normal_na", "normal_na", "normal_only",
                     "no_face", "zero_area", "qa_eq_min", "qa_eq_max", "no_bonded_face_in_bin", "no_face_in_bin", "bonded_only_row", "boundary_row",
                     "bond_list_sha256", "log_radius_bins", "linear80_radius_bins", "handover_copies", "read_face_copy", "area_quantiles"):
            self.assertIn(f"`{name}`", text)

    def test_new_numbers_in_the_text_are_what_the_module_gives(self):
        text = self.REG.read_text(encoding="utf-8")
        want = []
        rules = {r: wb.compare_radius_rules(r, "0.5") for r in ((0.005, 0.35), (0.01, 0.35), (0.05, 0.25))}
        L = {r: (c["linear80"]["weakest_phi_ratio"], c["linear80"]["weakest_F_ratio"], c["log"]["n_bins"]) for r, c in rules.items()}
        a, b, c = L.values()
        want += [f"범위 0.005–0.35 µm 이면 선형 80 = {a[0]:.2f} · {a[1]:.2f} 배 ↔ 로그 {a[2]} 구간", f"0.01–0.35 이면 {b[0]:.2f} · {b[1]:.2f} ↔ 로그 {b[2]} 구간",
                 f"0.05–0.25 이면 {c[0]:.2f} · {c[1]:.2f} ↔ 로그 {c[2]} 구간", " · ".join(str(math.ceil((hi - lo) / (0.04 * lo) - 1e-9)) for lo, hi in rules) + " 구간"]
        u = float(wb.log_radius_bins([0.05, 0.25], "0.5").a_used[0])
        want += [f"n = {c[2]} · 0.05 의 구간 값 {u:.7f} (+{(u / 0.05 - 1) * 100:.2f} %) → φ {(u / 0.05) ** 2:.3f} 배 · F_rc {(u / 0.05) ** 1.5:.3f} 배"]
        lin = float(wb.linear80_radius_bins([0.05, 0.25]).a_used[0])
        want += [f"계수 반경 {lin:.5f} 로는 {(0.25 / lin) ** 2:.2f} · {(0.25 / lin) ** 1.5:.2f}", f"{u:.6f} 로는 {(0.25 / u) ** 2:.2f} · {(0.25 / u) ** 1.5:.2f} 배"]
        span = lambda a, p: f"{(0.25 / a / 1.02) ** p:.{2 if a < 0.25 else 3}f}–{(0.25 / a * 1.02) ** p:.{2 if a < 0.25 else 3}f}"      # noqa: E731
        want += [f"{span(0.07, 2)} · {span(0.07, 1.5)} 와 {span(0.30, 2)} · {span(0.30, 1.5)} 안", f"{span(0.07, 2)} · {span(0.05, 2)} 배",
                 f"{1.02 ** -2:.3f}–{1.02 ** 2:.3f} 배", f"{1.02 ** -1.5:.3f}–{1.02 ** 1.5:.3f} 배"]
        small = [wb.face_record(*two_bond_face((0.25,), x), "S3", "0.11").phi for x in ("0.10", "0.059")]
        want += [f"A_GB 0.10 µm² → φ {small[0]:.3f} · G_face {small[0]:.3f} W · A_GB 0.059 µm² → {small[1]:.3f} · {small[1]:.3f} W"]
        Frc = lambda a, W: float(wb.critical_force_nN(a, W)) / 1000.0                             # noqa: E731
        pair = [(Frc(x, 0.11) + Frc(0.25, 0.11), max(Frc(x, 0.11) * (x + 0.25) / x, Frc(0.25, 0.11))) for x in (0.10, 0.12)]
        want += [f"합 {pair[0][0]:.2f} µN · 피크 {pair[0][1]:.2f} µN (합이 {(pair[0][0] / pair[0][1] - 1) * 100:.1f} % 크다)",
                 f"{pair[1][0]:.2f} · {pair[1][1]:.2f} ({(pair[1][0] / pair[1][1] - 1) * 100:.1f} %)"]
        a_eq = math.sqrt((0.10 ** 2 + 0.25 ** 2) / 2.0)
        two = [wb.face_record(*two_bond_face(x, "0.322"), "S3", "0.11") for x in ((0.10, 0.25), (a_eq, a_eq))]
        want += [f"({a_eq:.6f}, {a_eq:.6f}) µm", f"φ_f {two[0].phi:.6f} 이 같지만 σ_face 는 {two[0].sigma:.2f} ↔ {two[1].sigma:.2f} MPa",
                 f"1 + 7√7 = {1 + 7 * math.sqrt(7):.2f} ↔ 10√5 = {10 * math.sqrt(5):.2f}", f"{1 / 0.134:.2f} 배 갈린다", f"1/0.91 = {1 / 0.91:.4f} 배"]
        e4 = lambda lo, hi, W: f"{0.966 / Frc(hi, W):.2f}–{0.966 / Frc(lo, W):.2f}"                # noqa: E731   3.0 MPa x 0.322 um2
        w = 1.02
        want += [f"= {e4(.05, .07, .11)} (W 0.11) · {e4(.05, .07, .56)} (W 0.56) · 100 MPa = {e4(.14, .20, .11)} · {e4(.14, .20, .56)} · 400 MPa = {e4(.24, .30, .11)} · {e4(.24, .30, .56)}",
                 f"10 MPa {e4(.05 / w, .07 * w, .11)} · {e4(.05 / w, .07 * w, .56)}"]
        beds, phi, sig = ((.05, .07), (.14, .20), (.24, .30)), lambda a: math.pi * a * a / 0.322, lambda a, W: Frc(a, W) / 0.322
        three = lambda f, w=1.0: [(f(lo / w), f(hi * w)) for lo, hi in beds]                      # noqa: E731
        r2, r0 = lambda x: f"{x[0]:.2f}–{x[1]:.2f}", lambda x: f"{x[0]:.0f}–{x[1]:.0f}"
        g = lambda W, w=1.0: [f"{W * x:.3f}–{W * y:.3f}" if k == 0 else f"{W * x:.2f}–{W * y:.2f}" for k, (x, y) in enumerate(three(phi, w))]        # noqa: E731
        p0 = [r2(x) for x in three(phi)]
        want += [f"10 MPa {p0[0]} · 100 MPa {p0[1]} · 400 MPa {p0[2]}", "φ_f " + " · ".join(r2(x) for x in three(phi, w))]
        for W in (0.11, 0.56):
            want += [f"(W {W}) ≈ " + " · ".join(r0(x) for x in three(lambda a: sig(a, W))) + " MPa", f"(W {W}) " + " · ".join(r0(x) for x in three(lambda a: sig(a, W), w)) + " MPa",
                     f"(W {W}) ≈ " + " · ".join(g(W)) + " J/m²", f"(W {W}) " + " · ".join(g(W, w)) + " J/m²"]
        self.assertEqual([x for x in want if x not in text], [])

    def test_printed_examples_are_the_output_of_this_file(self):
        blocks = [b.split("```")[0] for b in self.MAP.read_text(encoding="utf-8").split("```text\n")[1:]]
        self.assertIn("\n".join(examples()) + "\n", blocks)


if __name__ == "__main__":
    if "--examples" in sys.argv:
        sys.stdout.write("\n".join(examples()) + "\n")
        sys.exit(0)
    if "--selftest" in sys.argv:
        sys.argv = [a for a in sys.argv if a != "--selftest"]
    unittest.main(verbosity=1)
