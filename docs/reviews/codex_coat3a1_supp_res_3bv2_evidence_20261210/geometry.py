"""COAT3A1-SUPP-RES-3BV2-1210 R4/R5. Run with Python -B from the pinned repo root.
Only Stage 2B disk centers come from the repository. No engine or stepping is used.
All other values follow independent arithmetic. Synthetic cases are specifications,
not observations or tests of a Stage 3B implementation.
"""
import itertools
import json
import math
from pathlib import Path
import statistics
import sys

import numpy as np

sys.path.insert(0, str(Path.cwd() / "scripts"))
from coating_mpm_cluster_stage2b import build_7disk_se_cluster_seeded

AM = np.array([0.50, 0.220])
RA, RS = 0.18, 0.03
B0, BE, BR = 0.585, 0.530, 0.605
E, NU, RHO = 1.0, 0.45, 1.0
MU = E / (2 * (1 + NU))
CP = math.sqrt(E * (1 - NU) / ((1 + NU) * (1 - 2 * NU) * RHO))
VB = 0.03 * math.sqrt(MU / RHO)
PHASES = [(B0 - BE) / VB, 1.0, (BR - BE) / VB, 2.0]
CELLS = (18, 24, 36)
SY = 0.04 * E


def check(condition):
    if not condition:
        raise ArithmeticError("Cross-check failed")


def bessel_period():
    # Independent power-series evaluation for free-disk fundamental mode.
    def residual(x):
        def j(n):
            return math.fsum((-1)**k * (x/2)**(2*k+n) /
                             (math.factorial(k) * math.factorial(n+k)) for k in range(24))
        return x*j(0) - 2*MU/(CP*CP*RHO)*j(1)
    lo, hi = 2.0, 2.6
    check(residual(lo) > 0 > residual(hi))
    for _ in range(60):
        mid = (lo + hi)/2
        if residual(mid) > 0:
            lo = mid
        else:
            hi = mid
    return 2*math.pi*RS / (CP*((lo+hi)/2))


T1 = bessel_period()
check(abs(T1 - 0.04161899064319647) < 1e-15)


def lattice(c):
    grid = 50*c//3
    # Odd integer coordinates in units of h/4. Boundary = missing axial neighbor.
    pts = {(i,j) for i in range(1-2*c, 2*c, 2) for j in range(1-2*c, 2*c, 2)
           if i*i+j*j < 4*c*c}
    edge = {(i,j) for i,j in pts if not {(i+2,j),(i-2,j),(i,j+2),(i,j-2)} <= pts}
    check((len(pts),len(edge)) == {18:(1020,100),24:(1804,132),36:(4060,200)}[c])
    check(abs(math.fsum([2*math.pi*RS/len(edge)]*len(edge))-2*math.pi*RS) < 1e-15)
    return grid, np.array(sorted(pts), dtype=float)/(4*grid), len(edge)


LATTICE = {c:lattice(c) for c in CELLS}


def geometry(seed):
    raw = build_7disk_se_cluster_seeded(AM.copy(), RA, RS, 200, seed=seed)
    centers = raw + np.array([0.0,0.003])
    def lengths(z):
        return np.array([math.dist(a,b) for a,b in itertools.combinations(z,2)])
    sep = lengths(centers)
    check(len(sep) == 21 and min(sep) > 2*RS and max(abs(sep-lengths(raw))) < 1e-15)
    span = [centers[:,0].min()-RS, centers[:,0].max()+RS]
    mgap = min(math.dist(p,AM) for p in centers) - RA - RS
    top = centers[:,1].max()+RS
    height = top - (AM[1]+RA)
    expected = {202:([0.3902,0.5772],0.005839,0.575633,0.175633,[1.892,2.446,3.589]),
                101:([0.4075,0.5925],0.005968,0.573948,0.173948,[1.881,2.437,3.620])}[seed]
    check([round(float(x),4) for x in span] == expected[0])
    check(tuple(round(float(x),6) for x in (mgap,top,height)) == expected[1:4])
    out = {"x_span":span, "mean_center_x":centers[:,0].mean(), "min_am_gap":mgap,
           "y_top0":top, "h_clust0":height, "blade_surface_gap":B0-top,
           "compression_pct":100*(top-BE)/height,"min_disk_gap":min(sep)-2*RS,
           "all_21_pair_distances_preserved_abs_tol_1e-15":True, "grids":{}}
    for k,c in enumerate(CELLS):
        grid, offset, nb = LATTICE[c]
        points = (centers[:,None,:] + offset[None,:,:]).reshape(-1,2)
        gap_am = (np.hypot(*(points-AM).T)-RA)*grid
        gap_blade = (B0 - points[:,1])*grid
        am_count, blade_count = (int(np.count_nonzero(a <= 1.5)) for a in (gap_am,gap_blade))
        check(am_count == blade_count == 0)
        check(round(float(min(gap_am)),3) == expected[4][k])
        crown, end = (AM[1]+RA)*grid, BE*grid
        check(end == round(end) and crown == round(crown))
        out["grids"][str(c)] = {"grid":grid,"n_points":len(points),"n_boundary_per_disk":nb,
          "min_am_h":gap_am.min(),"min_blade_h":gap_blade.min(),"am_particle_halo_count":am_count,
          "blade_particle_halo_count":blade_count,"crown_index":int(crown),
          "blade_end_index":int(end),"phi_b":end - round(end)}
    return out


def dt(c):
    return 0.35/(LATTICE[c][0]*CP)


def schedule(step):
    n = [math.ceil(t/step) for t in PHASES]
    exact = [t/k for t,k in zip(PHASES,n)]
    check(max(exact) <= step)
    return {"dt_eff":step, "n_by_phase":n, "sum_phase_ceil":sum(n),
            "ceil_of_total":math.ceil(sum(PHASES)/step), "total_div_dt":sum(PHASES)/step,
            "n_tail":math.ceil(5*T1/exact[-1]), "max_dt_phase":max(exact)}


STEPS = {name:schedule(dt(c)/divisor) for name,c,divisor in
         [("DT36",36,1),("DT36H",36,2),("DT24",24,1),("DT24H",24,2),("DT36third",36,3)]}
for key, draft in zip(STEPS, (34654,69308,23103,46205,103962)):
    STEPS[key]["draft"] = draft
    STEPS[key]["excess_over_draft"] = STEPS[key]["sum_phase_ceil"]-draft


def hours(n, scale=1):
    return [n*rate*scale/3600 for rate in (0.608,0.760)]


def baseline_costs():
    rows = []
    for i,(c,key,seed) in enumerate([(18,"DT36",202),(24,"DT36",202),(36,"DT36",202),
                                    (24,"DT24",202),(24,"DT24H",202),(36,"DT36H",202),
                                    (36,"DT36",101)],1):
        n = STEPS[key]["sum_phase_ceil"]
        scale = len(LATTICE[c][1])/len(LATTICE[36][1])
        rows.append({"arm":i, "c":c, "schedule":key, "seed":seed, "n":n,
                     "hours_if_linear_particle_scaling":hours(n,scale)})
    return rows


def sweep():
    # Columns match Table 3B-1 arm order, last row is conditional only.
    rows = []
    for i,(w,r,seed,divisor,draft_n,draft_ratio) in enumerate([
        (3e-4,.5,202,1,2,30.60), (1e-3,.5,202,1,1,27.94), (3e-3,.5,202,1,1,48.39),
        (1e-2,.5,202,1,1,88.34), (3e-2,.5,202,1,1,153.01), (1e-3,1,202,1,2,27.94),
        (3e-3,1,202,1,1,24.19), (3e-3,.5,101,1,1,48.39), (3e-3,.5,202,2,1,96.77),
        (1e-4,.5,202,1,3,26.50)],1):
        _,offset,nb = LATTICE[36]
        mp = RHO*math.pi*RS**2/len(offset)
        ap = 2*math.pi*RS/nb
        wad = w*SY*2*RS
        stiffness = 2.5*(r*SY)**2/wad
        tc = 2*math.pi*math.sqrt(mp/(ap*stiffness))
        base = dt(36)/divisor
        nsub = max(1,math.ceil(20*base/tc))
        effective = base/nsub
        ratio = tc/effective
        check(nsub == draft_n and round(ratio,2) == draft_ratio and ratio >= 20)
        sc = schedule(effective)
        count = sc["sum_phase_ceil"]
        rows.append({"arm":i if i <= 9 else "1b_optional", "seed":seed, "Wstar":w,
                     "sigma_ratio":r, "dt_base":base, "n_sub":nsub,"dt_eff":effective,
                     "T_coh":tc, "T_coh_over_dt_eff":ratio, "substeps":count,
                     "min_T_coh_over_actual_dt_phase":tc/sc["max_dt_phase"],
                     "hours_at_draft_rates":hours(count)})
    check(max(row["n_sub"] for row in rows[:9]) == 2)
    check(min(row["T_coh_over_dt_eff"] for row in rows[:9]) >= 24.19)
    return rows


def edge_cases():
    """Literal v2 rule on synthetic angles. Distinguish zero span from no support."""
    cut = math.degrees(4/(600*RA))
    def angle(series):
        s = sorted(series)
        return sum(b-a for a,b in zip(s,s[1:]) if b-a <= cut)
    def mono(counts, angles):
        return (len(counts) == 6 and len(angles) == 3 and counts[0] == 0 and counts[-1] >= 1
                and all(type(x) is int and 0 <= x <= 7 for x in counts)
                and all(a <= b for a,b in zip(counts,counts[1:]))
                and all(len(seq) == 6 and all(math.isfinite(x) and x >= 0 for x in seq)
                        and all(b >= a-1 for a,b in zip(seq,seq[1:])) for seq in angles))
    n = [0,1,1,2,2,2]
    exact = [0,4,3,2,1,0]
    over = [0,4,2.999999,2,1,0]
    check(mono(n,[exact]*3) and not mono(n,[exact,over,exact]))
    check(not mono([0,1,0,2,2,2],[exact]*3))
    # A discontinuity at +/-180 degrees splits a connected group in a linear sort.
    wrap = [-179.5,179.5]
    # Loss of one disk is a transfer to the exit ledger, not dissipation.
    translational, affine, elastic, cohesive = 2,1,3,4
    exit_energy = translational+affine+elastic+cohesive
    active_before, active_after = 25,15
    residual = (active_after-active_before)+exit_energy
    check(residual == 0)
    return {"synthetic_only":True,"gap_cut_deg_36":cut,
            "singleton_occupied_deg":angle([0]), "two_arcs_0_1_10_11_deg":angle([0,1,10,11]),
            "at_cut_occupied_deg":angle([0,cut]), "above_cut_occupied_deg":angle([0,cut+1e-8]),
            "minus_plus_179p5_linear_deg":angle(wrap), "minus_plus_179p5_circular_deg":1.0,
            "median_of_0_0_2_deg":statistics.median([0,0,2]),
            "mono_adjacent_drop_1_deg_all_widths":mono(n,[exact]*3),
            "mono_drop_1p000001_deg_one_width":mono(n,[exact,over,exact]),
            "mono_decreasing_count":mono([0,1,0,2,2,2],[exact]*3),
            "adjacent_rule_permits_peak_to_last_drop_deg":max(exact)-exact[-1],
            "relative_difference_105_vs_100_denominator_105":5/105,
            "relative_difference_105_vs_100_denominator_100":5/100,
            "relative_difference_100_vs_95_denominator_100":5/100,
            "relative_difference_100_vs_95_denominator_95":5/95,
            "exit_example":{"active_before":active_before,"active_after":active_after,
              "translational":translational, "affine":affine, "elastic":elastic, "cohesive":cohesive,
              "no_other_work_or_dissipation":True,"correct_transfer":exit_energy,
              "residual":residual, "residual_if_APIC_KE_plus_affine":residual+affine,
              "residual_if_missing_transfer":residual-exit_energy}}


def rounded(v):
    # Enough digits for timing and ratios while removing sub-ULP platform noise.
    if isinstance(v,dict):
        return {k:rounded(x) for k,x in v.items()}
    if isinstance(v,(list,tuple)):
        return [rounded(x) for x in v]
    if isinstance(v,(float,np.floating)):
        return float(format(v,'.12g'))
    return v


def main():
    geo = {str(seed):geometry(seed) for seed in (202,101)}
    rows = sweep()
    nmax = max(r["substeps"] for r in rows[:9])
    blade_travel = 30*(B0-BE)/STEPS["DT36"]["n_by_phase"][0]
    result = {
        "scope":"DEVELOPMENT_DATA_ONLY", "physics_result":False, "stage3_go":False,
        "three_dimensional_go":False, "production_steps":0, "benchmark_performed":False,
        "geometry":geo, "particle_halo_definition":"material point to surface distance <= 1.5 h",
        "time":{"phase_order":["PINCH","DWELL","RELEASE","HOLD_FREE"],
                "T_by_phase":PHASES,"T_total":sum(PHASES),"C_p":CP,"V_b":VB,
                "T1":T1,"W_half_W_W_double":[m*T1 for m in (5,10,20)],
                "old_5pct_pinch_window_for_comparison":0.05*PHASES[0],
                "schedule_rule":"sum ceil(T_phase / dt_eff), dt_phase = T_phase / n_phase",
                "schedules":STEPS},
        "3B0":baseline_costs(), "3B1":rows[:9],"3B1b":rows[-1],
        "3B1_min_ratio":min(r["T_coh_over_dt_eff"] for r in rows[:9]),
        "3B1_max_n_sub":max(r["n_sub"] for r in rows[:9]),
        "budget":{"assumed_s_per_36c_substep":[.608,.760],
                  "coarse_rates":"Illustrative only. No coarse scaling law in draft.",
                  "no_overhead_limit_s_per_substep_36h":36*3600/nmax,
                  "no_overhead_limit_s_per_substep_optional_48h":48*3600/rows[-1]["substeps"],
                  "max_main_hours":hours(nmax)[1],
                  "max_main_36h_time_factor":36/hours(nmax)[1],
                  "blade_displacement_30_steps_36c_DT36":blade_travel,
                  "remaining_min_surface_gap_after_30_static_steps":
                      min(g["blade_surface_gap"] for g in geo.values())-blade_travel,
                  "dry_check":"30 initial steps alone cannot represent loaded contact cost."},
        "edge_cases":edge_cases()}
    sys.stdout.buffer.write((json.dumps(rounded(result),indent=2,sort_keys=True,
                                        allow_nan=False)+"\n").encode("ascii"))


if __name__ == "__main__":
    main()

