"""Behavioral check of P1-S8-0 callers (stage1/2/3 pair-dump parsers) on a synthetic pairs.dump.

Usage: python3 -I -B check_callers.py <scripts_dir> <tmp_dir>
Writes only to <tmp_dir> (scratch).  Reads modules from <scripts_dir>.
"""
import math
import sys
from pathlib import Path

scripts = Path(sys.argv[1]).resolve()
tmp = Path(sys.argv[2]).resolve()
tmp.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(scripts))

import carbon_peel_stage1_run as s1  # noqa: E402
import carbon_peel_stage2_run as s2  # noqa: E402
import carbon_peel_stage3_run as s3  # noqa: E402


def jkr_a_from_delta(R, E, gamma, delta):
    """Independent JKR inversion: delta = a^2/R - sqrt(4*pi*gamma*a/E)  (w = 2*gamma).
    Returns the stable-branch root (largest a) by bisection on a in [a_min, a_hi]."""
    def f(a):
        return a * a / R - math.sqrt(4.0 * math.pi * gamma * a / E) - delta
    # stable branch: a >= a_c where d(delta)/da = 0 -> 2a/R = 0.5*sqrt(4 pi gamma/(E a)) ... solve numerically
    # find minimum of delta(a)
    lo, hi = 1e-9, 10.0 * R
    # golden search for min of delta(a)
    gr = (math.sqrt(5) - 1) / 2
    a_, b_ = lo, hi
    for _ in range(300):
        c_ = b_ - gr * (b_ - a_)
        d_ = a_ + gr * (b_ - a_)
        if f(c_) < f(d_):
            b_ = d_
        else:
            a_ = c_
    a_c = 0.5 * (a_ + b_)
    if f(a_c) > 0:
        return float("nan")
    x0, x1 = a_c, hi
    for _ in range(300):
        xm = 0.5 * (x0 + x1)
        if f(xm) > 0:
            x1 = xm
        else:
            x0 = xm
    return 0.5 * (x0 + x1)


def write_dump(path, A_box, pairs):
    """pairs: list of (id1,id2,t1,t2,dist,force).  Columns as in Stage 1 local dump: idx id1 id2 t1 t2 dist force."""
    L = math.sqrt(A_box)
    lines = ["ITEM: TIMESTEP", "0", "ITEM: NUMBER OF ENTRIES", str(len(pairs)),
             f"ITEM: BOX BOUNDS pp pp ff", f"0 {L}", f"0 {L}", "0 3",
             "ITEM: ENTRIES index c_p[1] c_p[2] c_p[3] c_p[4] c_p[5] c_p[6]"]
    for k, (i1, i2, t1, t2, d, fz) in enumerate(pairs):
        lines.append(f"{k+1} {i1} {i2} {t1} {t2} {d:.12f} {fz:.6f}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


A = 4.0  # um^2 (Stage 1 bed 2 x 2 um)
out = []
for (t1, t2) in [(1, 2), (1, 3)]:
    r1, r2 = s1.RADII_BY_TYPE[t1], s1.RADII_BY_TYPE[t2]
    Reff = r1 * r2 / (r1 + r2)
    _, _, _, gamma, Emix = s1.PAIR_TABLE[(t1, t2)]
    a0 = (9.0 * math.pi * gamma * Reff ** 2 / Emix) ** (1.0 / 3.0)
    d0 = a0 * a0 / (3.0 * Reff)
    for delta in (d0, 1.3e-3, 3.0e-3, 0.0):
        dist = r1 + r2 - delta
        dump = tmp / f"pairs_{t1}{t2}_{delta:.6f}.dump"
        write_dump(dump, A, [(1, 2, t1, t2, dist, 1.0)])
        a_ind = jkr_a_from_delta(Reff, Emix, gamma, delta)
        a_fun = s1.jkr_contact_radius_lammps(Reff, Emix, gamma, delta * Reff)
        exp_ratio = math.pi * a_ind * a_ind / A
        snap1 = s1.parse_pairs_dump(dump, A)[0]
        snap2 = s2.parse_pairs_dump_custom(dump, A, s1.PAIR_TABLE)[0][0]
        snap3 = s3.parse_pairs_dump_with_radii(dump, A, s1.PAIR_TABLE, r1 if t1 == 1 else 0.125)[0]
        out.append((t1, t2, delta * 1e3, a0 * 1e3, a_ind * 1e3, a_fun * 1e3,
                    exp_ratio, snap1["area_ratio_inter"], snap2["area_ratio_inter"], snap3["area_ratio_inter"]))

print("pair  delta_nm  a0_nm  a_indep_nm  a_fun(dR=delta*R)_nm  expected_ratio  stage1  stage2  stage3  s1/exp s2/exp s3/exp")
for row in out:
    t1, t2, dn, a0n, ain, afn, er, r1_, r2_, r3_ = row
    print(f"{t1}-{t2}  {dn:8.4f} {a0n:7.3f} {ain:9.4f} {afn:9.4f}   {er:.6e}  {r1_:.6e} {r2_:.6e} {r3_:.6e}  "
          f"{r1_/er:7.4f} {r2_/er:7.4f} {r3_/er:7.4f}")
