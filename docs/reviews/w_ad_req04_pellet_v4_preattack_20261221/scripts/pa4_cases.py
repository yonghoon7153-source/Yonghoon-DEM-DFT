#!/usr/bin/env python3
"""PA4 (v4 pre-attack) - small hand counterexamples for the decision rules of pellet draft v4.

Results-0: every input below is synthetic (no run output is read).  Each case prints
the input, the answer that the v4 rule text gives, and what goes wrong (if anything).
Rule text = docs/reviews/w_ad_req04_pellet_prereg_draft_v4_20261221.md (sec 4-1 S4 row,
sec 6-3-1..6-3-3, sec 7-4 G-S4-1..6, sec 11 O1/O5, sec 13).

usage: OMP_NUM_THREADS=1 python3 -B pa4_cases.py > ../out/pa4_cases.txt
"""
import math
import os
import random
from fractions import Fraction as Fr

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np  # noqa: E402

L_HOLD = 10_000          # hold length (steps) - v4 sec 4-1 S4 row
REC = 100                # record interval (steps) - v4 sec 4-1 S4 row ("100 걸음마다 + 유지 끝 걸음")
HALF = L_HOLD // 2       # 5 x 10^3 steps per half


def hdr(t):
    print()
    print("=" * 78)
    print(t)
    print("=" * 78)


# ---------------------------------------------------------------------------
# v4 S4 settle rule (sec 4-1 S4 row = sec 7-4 G-S4-1), records relative to hold start s0 = 0.
# Natural reading used as default: records at 0,100,...,10000 (101 records; the hold-end record
# coincides with step 10000); front half = steps < 5000 (50 records), back half = steps >= 5000
# (51 records); window mean = mean over all records.  `mid` changes only where step 5000 goes.
# ---------------------------------------------------------------------------
def settle(steps, pp, pv, P_op, mid="back", exact=False):
    steps = list(steps)
    conv = (lambda x: Fr(x)) if exact else float
    pp = [conv(x) for x in pp]
    pv = [conv(x) for x in pv]
    P = conv(P_op)
    a = all((isinstance(x, Fr) or math.isfinite(x)) and x > 0 for x in pp + pv)
    if not a:
        return {"g": False, "n": None, "d_pp": None, "d_pv": None, "settled": False}

    def mean(v):
        return sum(v) / len(v)

    def halves(v):
        fr, bk = [], []
        for s, x in zip(steps, v):
            if s < HALF:
                fr.append(x)
            elif s > HALF:
                bk.append(x)
            else:  # s == HALF
                if mid in ("front", "both"):
                    fr.append(x)
                if mid in ("back", "both"):
                    bk.append(x)
        return mean(fr), mean(bk)

    m = mean(pp)
    lo, hi = conv("0.99") * P if exact else 0.99 * P, conv("1.01") * P if exact else 1.01 * P
    n = lo <= m <= hi
    f1, b1 = halves(pp)
    f2, b2 = halves(pv)
    d_pp = abs(b1 - f1) / m
    d_pv = abs(b2 - f2) / mean(pv)
    thr = Fr(1, 1000) if exact else 1e-3
    ok = a and n and d_pp < thr and d_pv < thr
    return {"g": a, "n": n, "mean_rel": float(m / P), "d_pp": float(d_pp), "d_pv": float(d_pv), "settled": ok}


STEPS = list(range(0, L_HOLD + 1, REC))  # 101 records


def show(label, pp, pv=None, P_op=1.0, **kw):
    pv = pp if pv is None else pv
    r = settle(STEPS, pp, pv, P_op, **kw)
    end = pp[-1] / P_op
    print(f"  {label}: (ㄱ)={r['g']} (ㄴ)={r['n']} mean/P_op={r.get('mean_rel', float('nan')):.6f} "
          f"d_pp={r['d_pp'] if r['d_pp'] is None else format(r['d_pp'], '.3e')} "
          f"d_pv={r['d_pv'] if r['d_pv'] is None else format(r['d_pv'], '.3e')} -> settled={r['settled']} "
          f"| hold-end P_plate/P_op = {end:.4f}")
    return r


hdr("Q1-a  control: constant P_op")
show("const", [1.0] * 101)

hdr("Q1-b  bond-break burst in the last record (dumped state = hold-end step)")
for drop in (0.03, 0.049, 0.051):
    pp = [1.0] * 100 + [1.0 - drop]
    show(f"last record -{drop*100:.1f} %", pp)
print("  -> a drop of up to ~4.9 % confined to the hold-end record passes (ㄱ)(ㄴ)(ㄷ); the dump that")
print("     feeds sec 6-3-2 is taken at that step, k_SC = F_n/(P_op A_GB) still divides by P_op.")
print("     linear-elastic bed: all F_n scale ~(1-drop) -> k_SC x(1-drop), margins x1/(1-drop).")
for drop in (0.03, 0.049):
    print(f"     drop {drop*100:.1f} % -> k_SC x{1-drop:.3f}, M_f x{1/(1-drop):.4f}")

hdr("Q1-c  sustained oscillation P = P_op (1 + A sin(2 pi t / T + phi)), p_vir = P_plate")
t = np.array(STEPS, dtype=float)
best = None
best_mod = None
Ts = np.arange(1000.0, 20001.0, 5.0)
phis = np.linspace(-np.pi, np.pi, 721)
for T in Ts:
    ph = 2 * np.pi * t[None, :] / T + phis[:, None]
    s = np.sin(ph)                         # unit-amplitude records, shape (phi, 101)
    m1 = s.mean(axis=1)
    fr = s[:, :50].mean(axis=1)
    bk = s[:, 50:].mean(axis=1)
    d1 = bk - fr
    s0 = s[:, 0]
    e1 = s[:, -1]
    with np.errstate(divide="ignore"):
        A = np.minimum.reduce([
            np.where(np.abs(s0) > 0, 0.01 / np.abs(s0), np.inf),     # hold starts in band
            np.where(np.abs(m1) > 0, 0.01 / np.abs(m1), np.inf),     # (ㄴ)
            np.where(np.abs(d1) > 0, 0.999e-3 / np.abs(d1), np.inf),  # (ㄷ) (1st order; checked below)
            np.full_like(m1, 0.95),                                  # (ㄱ) > 0 with margin
        ])
    dev = A * np.abs(e1)
    i = int(np.argmax(dev))
    if best is None or dev[i] > best[0]:
        best = (float(dev[i]), float(T), float(phis[i]), float(A[i]))
    A20 = np.minimum(A, 0.20)
    dev20 = A20 * np.abs(e1)
    j = int(np.argmax(dev20))
    if best_mod is None or dev20[j] > best_mod[0]:
        best_mod = (float(dev20[j]), float(T), float(phis[j]), float(A20[j]))
for tag, (dv, T, phi, A) in (("any A < 0.95", best), ("A <= 0.20", best_mod)):
    pp = list(1.0 + A * np.sin(2 * np.pi * t / T + phi))
    print(f"  search ({tag}): T = {T:.0f} steps, phi = {phi:+.4f} rad, A = {A:.4f}")
    r = show(f"    re-judged exactly as the rule ({tag})", pp)
    print(f"    hold-start record P/P_op = {pp[0]:.4f} (in band = {0.99 <= pp[0] <= 1.01}); "
          f"records min/max = {min(pp):.3f}/{max(pp):.3f}")
print("  -> a sustained oscillation of tens of % passes; nothing in S4 gates the hold-end record,")
print("     the amplitude, or KE (KE/W_S4 and plate balance are record-only columns).")
print("  aligned period (T divides 5000): exact cancellation for any A < 1, e.g. A = 0.5, T = 5000:")
pp = list(1.0 + 0.5 * np.sin(2 * np.pi * t / 5000.0))
show("    A=0.5 T=5000", pp)
pp = list(1.0 + 0.9 * np.sin(2 * np.pi * t / 2500.0))
show("    A=0.9 T=2500", pp)

hdr("Q1-d  slow linear drift over the hold (caught = rule withstands)")
for sl in (0.0019, 0.0021):
    pp = [1.0 + sl * (s / L_HOLD - 0.5) for s in STEPS]
    show(f"drift {sl*100:.2f} % over hold", pp)

hdr("Q1-e  p_vir <= 0 / NaN / missing record / one side settled (rule withstands)")
show("p_vir record = 0", [1.0] * 101, [1.0] * 50 + [0.0] + [1.0] * 50)
show("p_vir record = -1e-9", [1.0] * 101, [1.0] * 50 + [-1e-9] + [1.0] * 50)
show("NaN record", [1.0] * 50 + [float("nan")] + [1.0] * 50)
show("P_plate settled, p_vir drifts 0.4 %", [1.0] * 101, [1.0 + 0.004 * (s / L_HOLD - 0.5) for s in STEPS])
r = settle(STEPS[:60], [1.0] * 60, [1.0] * 60, 1.0)
print(f"  run stopped at step 5900 (60 records): '결측 없음' must be judged against the expected list (derivable: 1e4 hold);")
print(f"    judged on what exists -> settled={r['settled']} (front 50 / back 10 records) -> must be N/A by (ㄱ);")
print("    a judge that averages only what exists would pass it; the expected count (101 or 100+1) is not written - see Q1-g.")

hdr("Q1-f  +-1 % knife edge in float vs exact (P_op = 2.5 and 3.0 MPa)")
for P in (2.5, 3.0):
    for f in ("0.99", "1.01"):
        x = float(Fr(f) * Fr(str(P)))      # nearest double to the exact band edge, as printed %.15g
        printed = float(f"{x:.15g}")
        rf = settle(STEPS, [printed] * 101, [printed] * 101, P)["n"]
        rx = settle(STEPS, [f"{printed:.15g}"] * 101, [f"{printed:.15g}"] * 101, str(P), exact=True)["n"]
        print(f"  P_op={P} edge {f}: float {float(f)}*{P} = {float(f)*P!r}; records all {printed!r}: "
              f"(ㄴ) float={rf} exact={rx}")
print("  -> closed band, but v4 gives no comparison arithmetic for (ㄴ) (it does for quantiles: integer).")

hdr("Q1-g  record membership: where does the step-5000 record go? (same trace, two answers)")
pp = [1.0] * 101
pp[50] = 1.06  # step 5000
for mid in ("back", "front", "both", "none"):
    show(f"mid record 1.06 -> {mid:5s}", pp, mid=mid)
print("  v4: 'p̄₁ · p̄₂ = 창 앞 · 뒤 5 × 10³ 걸음 평균' + '기록 = 100 걸음마다 + 유지 끝 걸음' -")
print("  inclusive/exclusive ends, record origin (global multiples of 100 vs s0-relative) and")
print("  whether the hold-end record is extra when s0 is not a multiple of 100 are not fixed.")
s0 = 123_456
glob = [s for s in range(s0, s0 + L_HOLD + 1) if s % REC == 0]
extra = (s0 + L_HOLD) % REC != 0
print(f"  example s0 = {s0}: global-multiple records inside [s0, s0+1e4] = {len(glob)} (+ hold-end extra = {extra});"
      f" front {sum(1 for s in glob if s < s0 + HALF)} / back {sum(1 for s in glob if s >= s0 + HALF) + int(extra)}")

hdr("Q1-h  record mean vs step mean (aliasing at the record period)")
steps_all = np.arange(0, L_HOLD + 1)
for A, ph in ((0.015, 0.0), (0.015, np.pi)):
    p_all = 1.0 + A * np.cos(2 * np.pi * steps_all / 100.0 + ph)
    rec = p_all[::REC]
    print(f"  period 100 steps, A={A}, phase={ph:.2f}: record mean = {rec.mean():.5f} "
          f"(ㄴ {0.99 <= rec.mean() <= 1.01}) vs step mean = {p_all.mean():.5f} (ㄴ {0.99 <= p_all.mean() <= 1.01})")
print("  bond period estimate for context [추정]: dt = T_b,min/200 -> a 100-step record interval is T_b/2")
print("  (v4 sec 12 [v4 · H3] line), so a coherent bond-scale ringing sits near the record frequency.")

hdr("Q1-i  first-entry start + fixed 1e4 hold: exponential approach and record noise (false N/A)")
def d_exp(tau, amp=0.0099):
    pp = [1.0 - amp * math.exp(-s / tau) for s in STEPS]
    return settle(STEPS, pp, pp, 1.0)
lo_, hi_ = 10.0, 20000.0
for _ in range(60):
    midt = 0.5 * (lo_ + hi_)
    if d_exp(midt)["settled"]:
        lo_ = midt
    else:
        hi_ = midt
print(f"  enter band at 0.9901 P_op, exp approach: settled for tau < {lo_:.0f} steps, N/A above")
for tau in (300, 600, 1000, 3000):
    r = d_exp(tau)
    print(f"    tau={tau:5d}: d_pp={r['d_pp']:.3e} settled={r['settled']}")
sd = math.sqrt(1 / 50 + 1 / 51)
print(f"  iid record noise sigma_r (fraction of P_op): sd(d) = sigma_r*{sd:.4f}")
rng = np.random.default_rng(20261221)
for sr in (0.0025, 0.005, 0.01):
    z = 1e-3 / (sd * sr)
    p_an = math.erfc(z / math.sqrt(2))
    x = 1.0 + sr * rng.standard_normal((20000, 101))
    d = np.abs(x[:, 50:].mean(1) - x[:, :50].mean(1)) / x.mean(1)
    p_mc = float((d >= 1e-3).mean())
    p_two = 1 - (1 - p_an) ** 2
    print(f"    sigma_r={sr*100:.2f} %: P(one hold N/A by (ㄷ) on P_plate alone) analytic {p_an:.3f} / MC {p_mc:.3f};"
          f" P(2.5 or 3.0 N/A, independent) {p_two:.3f}")
print("  -> no hold extension, retry 0 (sec 4-1 L152), Q2 cascade; F0 has no bonded S4 hold trial")
print("     (F0-3 = unbonded 400 MPa; F0-6 expected-step table = S0 · S2 · S3 · S5).")

hdr("Q2  labels (2.5 -> 3.0 cascade)")
def q2(h25_ok, h30_ok):
    lab25 = "yes" if h25_ok else "S4_not_settled"
    if h25_ok:
        return lab25, ("yes" if h30_ok else "S4_not_settled"), ""
    cand = ["prior_hold_unsettled"] + ([] if h30_ok else ["S4_not_settled"])
    return lab25, "/".join(cand), ("two labels fit one field" if len(cand) > 1 else "")
for a, b in ((True, True), (True, False), (False, True), (False, False)):
    print(f"  2.5 settled={a!s:5s} 3.0 settled={b!s:5s} -> {q2(a, b)}")
print("  2.5 hold without records -> (ㄱ) missing -> S4_not_settled -> 3.0 prior_hold_unsettled (consistent)")
print("  v4 condition reads '2.5 MPa 유지가 N/A 면' (any N/A?) while ratified Q2 reads '2.5 미정착'")

hdr("Q3  quantile rule: integer vs float ceil, n = 1/p boundary, ties, n = 1, seed median")
def q_int(n, k):
    return (n * k + 99) // 100
mism = [(n, k) for k in (1, 10, 50, 90, 99) for n in range(1, 200001) if math.ceil(n * (k / 100)) != q_int(n, k)]
print(f"  float ceil(n*p) != integer ceil(n*k/100) for n<=200000, k in (1,10,50,90,99): {len(mism)} cases, "
      f"first: {mism[:6]}")
print(f"  e.g. 30*0.1 = {30*0.1!r} -> float ceil {math.ceil(30*0.1)} vs integer {q_int(30, 10)} (v4 mandates integer: withstands)")
print("  ratified Q3 flag 'n < 1/p' vs v4 q_eq_min (ceil(nk/100) = 1  <=>  n*k <= 100):")
diff = [(n, k) for k in (1, 10, 50, 90, 99) for n in range(1, 1001) if (n * k < 100) != (q_int(n, k) == 1)]
print(f"    differ exactly at {diff}  (n*k = 100)")
for n, k in diff:
    print(f"    n={n} p={k}%: position ceil = {q_int(n, k)} (= min); empirical CDF at x_(1) = 1/n = {Fr(1, n)} = p"
          f" -> x_(1) is the exact type-1 p-quantile (resolved); literal ratified flag = off, v4 = on")
print("  v4 q_eq_max (ceil = n <=> n < 100/(100-k)) - not in ratified Q3 nor fix plan H4:")
for k in (1, 10, 50, 90, 99):
    ns = [n for n in range(1, 200) if q_int(n, k) == n]
    print(f"    k={k:2d}: n in {ns[:3]}..{ns[-1]} ({len(ns)} values)")
vals = sorted([3.0, 3.0, 5.0, 7.0] + [9.0] * 16)  # n = 20, a tie at the minimum
k = 10
pos = q_int(len(vals), k)
print(f"  ties: n=20 values (two equal minima), p10 -> position {pos}, value {vals[pos-1]} = min value {vals[0]}:"
      f" ratified '= 최소값' (value) -> flag; v4 '최소값 자리 (ceil = 1)' (position) -> no flag")
print(f"  n=1: every quantile column = the single value; q_eq_min and q_eq_max both on (withstands)")
seeds = [12.0, 16.0]
print(f"  seed-level median with one seed N/A (n=2 beds, sec 7-2 '중앙값'): v4 quantile rule -> "
      f"{sorted(seeds)[q_int(2, 50)-1]} (lower) vs usual median {sum(seeds)/2} (sec 7-2 does not say which)")

hdr("Q4  exclusions: one reason field with two reasons; 100 % excluded; S3/S4 counting")
def g_s4_6(reasons):
    """reasons: list of the single recorded exclusion_reason per excluded bond."""
    src = {"no_force_source", "no_area_source"}
    if any(r in src for r in reasons):
        return "HOLD (exclusion_source)"
    return "report count/fraction (no cap)"
bond_both = ("no_force_source", "no_face")  # the same bond has a source reason and a geometric reason
for rec in bond_both:
    print(f"  bond with both reasons, field records '{rec}' -> {g_s4_6([rec])}")
print("  -> same bond, two cell verdicts (HOLD / not); v4 fixes no precedence ('사유는 하나씩').")
print("  all bonds geometric-excluded -> valid = 0 -> N/A (withstands)")
print("  S4 increment: faces (A_GB, n_f) are fixed at S3 (sec 6-3-2/6-3-3), so 'no face' and 'zero denominator'")
print("  cannot newly appear at S4 unless geometry is re-evaluated -> 'S4 증가분' is vacuous or undefined;")
print("  boundary-straddling bonds are a geometric 'exclusion' and also a reported population row (inner/boundary).")

hdr("Q5  t_f threshold: exact 0.01, units, sign")
for P in (2.5, 3.0):
    thr_f = 0.01 * P
    lit = {2.5: 0.025, 3.0: 0.030}[P]
    tf_rec = float(f"{lit:.15g}")
    print(f"  P_op={P}: 0.01*P_op in float = {thr_f!r}; a record t_f printed as {tf_rec!r} -> "
          f"float test t_f >= 0.01*P_op: {tf_rec >= thr_f} (tension row) / exact: {Fr(str(tf_rec)) >= Fr(1, 100) * Fr(str(P))}"
          f" / against the literal {lit}: {tf_rec >= lit}")
print("  units: LAMMPS 'units micro' stress = pg/(um us^2) = 1e-15 kg / (1e-6 m * 1e-12 s^2) = "
      f"{1e-15 / (1e-6 * 1e-12):g} Pa (kPa; runner L907 comment '~12 GPa in micro kPa')")
tf_kpa = 2500.0          # t_f left in kPa
P_op = 2.5               # MPa
print(f"  t_f left in kPa ({tf_kpa}) vs P_op in MPa ({P_op}): |t_f| >= 0.01 P_op -> {abs(tf_kpa) >= 0.01*P_op};"
      f" ratio P_op/|t_f| = {P_op/tf_kpa:g} <= 100 -> {P_op/tf_kpa <= 100}; k_SC,f off by x{1e3:g}"
      " (no guard ties t_f to P_plate or p_vir)")
print("  sign: pressure-convention tensor (compression +) -> every t_f flips sign; tension bonds fall to reason (3)")
print("  'sign mismatch', compression bonds to (3) too -> both rows empty, counts only; no check that dump")
print("  sigma_zz equals -p_vir of the same step.")

hdr("G-S4-4  W-independence check: break escape, 3-of-4 terms, denominators")
for arm, nW in (("main", 3), ("D1", 2)):
    pairs = nW * (nW - 1) // 2
    need = nW - 1  # runs with >=1 break needed so that every pair has a broken run
    print(f"  {arm}: {nW} W runs -> {pairs} pairs; check disappears when >= {need} run(s) have one S4 break"
          f" -> 'wcheck_na_breaks', '통과 수에 넣지 않고 GO 를 막지도 않는다' (no check at all, GO not blocked)")
print("  a W-leak defect (W into stiffness/damping/dt) that breaks one bond in a D1 run therefore removes the")
print("  only check meant to catch it; its breaks are handed as n_break_S4 (with a flag).")
print("  terms: s4_wcheck_components has two named states (four / normal_only); with tau_t N/A (D_c = 0, e.g.")
print("  no twist in the pair) and F_n, F_s, tau_b checked, neither state applies -> (라) 1/B and (사) B>=0.5")
print("  handover undefined (two answers).")
Dc_inner, boundary_diff = 1.0, 0.006
print(f"  numerator max over inner+boundary, denominator inner only: boundary diff {boundary_diff} vs D_c {Dc_inner}"
      f" -> {boundary_diff/Dc_inner*100:.1f} % > 0.5 % HOLD even if the boundary bond carries 10x the inner max"
      f" (own relative diff {boundary_diff/10:.4f} = {boundary_diff/10*100:.2f} %)")

hdr("O5 / reconstruction test: zero known components and a reconstruction that drops rotation")
known = {"F_n": 1.0, "F_s": 0.0, "tau_b": 0.0, "tau_t": 0.0}   # pure normal test pair (sign-test pair)
bad = {"F_n": 1.0, "F_s": 0.0, "tau_b": 0.0, "tau_t": 0.0}     # reconstruction ignoring quaternions/shear
honest = {"F_n": 1.0, "F_s": 1e-21, "tau_b": 0.0, "tau_t": 0.0}  # honest float residue in a zero component
def o5(read, ref, zero_rule):
    out = {}
    for c in ref:
        if ref[c] == 0.0:
            if zero_rule == "component":
                out[c] = "excluded"
                continue
            out[c] = "pass" if read[c] == 0.0 else "fail (rel = inf)"
            continue
        rel = abs(read[c] - ref[c]) / abs(ref[c])
        out[c] = "pass" if rel <= 1e-6 else f"fail ({rel:.1e})"
    return out
for name, rd in (("drops rotation", bad), ("honest residue", honest)):
    for zr in ("component", "bond"):
        print(f"  {name:15s} zero-rule={zr:9s}: {o5(rd, known, zr)}")
fn_frac, fs_frac = 0.3, 0.4
print(f"  production bond F_n/F_rc={fn_frac}, F_s/F_sc={fs_frac}: true B >= {fn_frac+fs_frac:.1f} vs rotation-dropped"
      f" B = {fn_frac:.1f}; 1/B {1/(fn_frac+fs_frac):.2f} vs {1/fn_frac:.2f}; B >= 0.5 counted: True vs False")
print("  G-S4-4 compares two W runs read by the same reconstruction -> both zero -> passes.")

hdr("Arithmetic cross-checks (v4 numbers)")
print(f"  acos(0.866) = {math.degrees(math.acos(0.866)):.4f} deg; sqrt(3)/2 = {math.sqrt(3)/2:.7f}")
rho, R0 = 1640.0, 0.5e-6
for vp in (0.2, 0.5):
    eta = 1e4 * rho * R0 ** 2 * vp
    print(f"  eta_n(v_p={vp}) = {eta:.3e} kg/s = {eta*1e9:.0f} pg/us")
m = rho * 4.0 / 3.0 * math.pi * R0 ** 3
for E, nu in ((22.06e9, 0.356),):
    kap = E / (3 * (1 - 2 * nu))
    k = kap * R0
    dt = 0.08 * math.sqrt(m / k)
    print(f"  m={m:.4e} kg; kappa(E={E/1e9},nu={nu})={kap/1e9:.2f} GPa; k={k:.0f} N/m; dt={dt*1e12:.2f} ps;"
          f" zeta(0.2,0.5)={1e4*rho*R0**2*0.2/(2*math.sqrt(m*k)):.3f},{1e4*rho*R0**2*0.5/(2*math.sqrt(m*k)):.3f}")
a, b = 100.0, 100.5
print(f"  sec 13 diff-denominator line: d/mean={abs(a-b)/((a+b)/2):.6f} d/a={abs(a-b)/a:.6f} "
      f"relative change {((abs(a-b)/a)/(abs(a-b)/((a+b)/2))-1)*100:.3f} %")

hdr("Q3 (ratified 12-21 15:45: q_eq_min = n <= 1/p incl. equality + upper-tail q_eq_max) - does v4 L255 implement it?")
KS = (1, 10, 50, 90, 99)
bad = []
for k in KS:
    for n in range(0, 100001):
        pos = q_int(n, k)                      # v4: integer ceil(n k / 100)
        pos_f = math.ceil(n * (k / 100))       # a float implementation
        min_ceil, min_ineq = (pos == 1), (Fr(n) <= Fr(100, k))
        max_ceil, max_ineq = (pos == n), (Fr(n) < Fr(100, 100 - k))
        rat_min = (n >= 1) and (Fr(n) <= Fr(100, k))           # ratified: n <= 1/p (cell non-empty)
        rat_max = (n >= 1) and (Fr(n) < Fr(100, 100 - k))      # ratified upper tail
        row = (k, n)
        if pos != pos_f:
            bad.append(row + ("float ceil differs",))
        if n >= 1 and (min_ceil != min_ineq or max_ceil != max_ineq):
            bad.append(row + ("ceil form != inequality form",))
        if n >= 1 and (min_ceil != rat_min or max_ceil != rat_max):
            bad.append(row + ("v4 != ratified",))
print(f"  n = 1..100000, k in {KS}: mismatches (float ceil / two forms / ratified) = {len(bad)} {bad[:5]}")
for k in KS:
    n0 = 0
    print(f"  n = 0, k = {k:2d}: position {q_int(n0, k)} (no element); ceil-form min {q_int(n0, k) == 1} / ineq-form min "
          f"{0 <= 100 / k}; ceil-form max {q_int(n0, k) == n0} / ineq-form max {0 < 100 / (100 - k)} -> cell N/A (L255),"
          " flags at n = 0 not written")
edges = [(100, 1), (10, 10), (2, 50), (2, 50), (10, 90), (100, 99), (1, 50), (1, 99), (99, 99), (9, 90)]
for n, k in edges:
    pos = q_int(n, k)
    print(f"  edge n={n:3d} k={k:2d}: n*k/100 = {Fr(n*k, 100)} -> position {pos}; q_eq_min {pos == 1}; q_eq_max {pos == n}")
for n in (2, 4, 6, 100):
    print(f"  median k=50, even n={n}: position {q_int(n, 50)} = lower middle {n // 2} -> {q_int(n, 50) == n // 2}")
