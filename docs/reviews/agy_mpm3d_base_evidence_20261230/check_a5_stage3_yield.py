"""Independent recomputation of Stage 3 yield (A5) from returned/out/readings/ only.

Does NOT import scripts/suyoung_3d_stage3_judge.py.
Implements the registered rule from docs/reviews/suyoung_3d_stage3_pure_se_20261223/registration_draft.md
directly on raw JSON readings and checks sensitivities.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
READINGS_DIR = REPO / "docs" / "data" / "suyoung_3d_stage3_20261229" / "returned" / "out" / "readings"
OFFICIAL_JSON = REPO / "docs" / "data" / "suyoung_3d_stage3_20261229" / "judge_stage3.json"

TARGET_POROSITY_PCT = 11.5
CUT_UM = 2.0


def inner_porosity_from_profile(rec: dict, cut_um: float = CUT_UM) -> float:
    """Compute inner porosity (%) strictly inside [cut_um, height_um - cut_um] from raw profile bins."""
    h = float(rec["height_um"])
    prof = rec["profile"]
    side = float(prof["side_um"])
    lo = cut_um
    hi = h - cut_um
    edges = prof["edges_um"]
    solids = prof["solid_um3"]
    total_solid = 0.0
    for i, s in enumerate(solids):
        a = float(edges[i])
        b = float(edges[i + 1])
        ov = max(0.0, min(b, hi) - max(a, lo))
        if ov > 0.0:
            total_solid += float(s) * (ov / (b - a))
    inner_vol = side * side * (hi - lo)
    return 100.0 * (1.0 - total_solid / inner_vol)


def whole_porosity_from_profile(rec: dict) -> float:
    """Compute whole-bed porosity (%) including below_floor and above_lid solid volume."""
    h = float(rec["height_um"])
    prof = rec["profile"]
    side = float(prof["side_um"])
    tot_solid = sum(float(s) for s in prof["solid_um3"]) + float(prof["below_floor_um3"]) + float(prof["above_lid_um3"])
    return 100.0 * (1.0 - tot_solid / (side * side * h))


def whole_in_box_porosity_from_profile(rec: dict) -> float:
    """Compute porosity (%) counting only solid strictly inside [0, height_um] (excluding behind floor/lid)."""
    h = float(rec["height_um"])
    prof = rec["profile"]
    side = float(prof["side_um"])
    in_solid = sum(float(s) for s in prof["solid_um3"])
    return 100.0 * (1.0 - in_solid / (side * side * h))


def log_linear_interp(y1: float, p1: float, y2: float, p2: float, target: float = TARGET_POROSITY_PCT) -> float:
    t = (target - p1) / (p2 - p1)
    return math.exp(math.log(y1) + t * (math.log(y2) - math.log(y1)))


def linear_interp(y1: float, p1: float, y2: float, p2: float, target: float = TARGET_POROSITY_PCT) -> float:
    t = (target - p1) / (p2 - p1)
    return y1 + t * (y2 - y1)


def round_3sig(x: float) -> float:
    return float(f"{x:.3g}")


def main() -> None:
    files = sorted(READINGS_DIR.glob("*.json"))
    recs = {}
    for f in files:
        d = json.loads(f.read_text(encoding="utf-8"))
        recs[d["run"]] = d

    print(f"Loaded {len(recs)} raw reading JSON files from returned/out/readings/\n")

    # 1. Per-run recomputation and sanity checks
    print("=== 1. Per-run raw readings vs profile-recomputed inner & whole porosity ===")
    header = (
        f"{'run':15s} {'c':>2s} {'mu':>4s} {'sy':>5s} "
        f"{'in_raw':>8s} {'in_prof':>8s} {'d_in':>9s} "
        f"{'wh_raw':>7s} {'wh_all':>7s} {'wh_box':>7s} "
        f"{'lidMPa':>7s} {'flrMPa':>7s} {'bey_f+l':>7s} {'h_um':>7s} {'still':>5s}"
    )
    print(header)
    inner_map = {}
    whole_map = {}
    whole_box_map = {}
    for name in sorted(recs):
        r = recs[name]
        sp = r["spec"]
        ip = inner_porosity_from_profile(r, CUT_UM)
        ir = float(r["inner_pct"])
        wh_raw = float(r["whole_pct"])
        wh_all = whole_porosity_from_profile(r)
        wh_box = whole_in_box_porosity_from_profile(r)
        inner_map[name] = ip
        whole_map[name] = wh_raw
        whole_box_map[name] = wh_box
        bey = float(r.get("beyond_floor_pct", 0.0)) + float(r.get("beyond_lid_pct", 0.0))
        st = r["still"]
        print(
            f"{name:15s} {sp['cells']:2d} {sp['mu']:4.1f} {sp['sy']:5.3f} "
            f"{ir:8.4f} {ip:8.4f} {ip - ir:+9.2e} "
            f"{wh_raw:7.4f} {wh_all:7.4f} {wh_box:7.4f} "
            f"{st['lid_mpa']:7.2f} {st['floor_mpa']:7.2f} {bey:7.4f} {r['height_um']:7.4f} {str(st['met']):>5s}"
        )

    # 2. Primary mu=0.5 curve & log-linear interpolation
    print("\n=== 2. Primary mu=0.5 yield curve (12 cells/d, p1..p3) ===")
    mu05_levels = [
        (0.33, ["mu05_y33_p1", "mu05_y33_p2", "mu05_y33_p3"]),
        (0.40, ["mu05_y40_p1", "mu05_y40_p2", "mu05_y40_p3"]),
        (0.49, ["mu05_y49_p1", "mu05_y49_p2", "mu05_y49_p3"]),
    ]
    means_in = {}
    means_wh = {}
    means_wb = {}
    for sy, names in mu05_levels:
        vals_in = [inner_map[n] for n in names]
        vals_wh = [whole_map[n] for n in names]
        vals_wb = [whole_box_map[n] for n in names]
        m_in = sum(vals_in) / len(vals_in)
        sd_in = math.sqrt(sum((v - m_in) ** 2 for v in vals_in) / (len(vals_in) - 1))
        means_in[sy] = m_in
        means_wh[sy] = sum(vals_wh) / len(vals_wh)
        means_wb[sy] = sum(vals_wb) / len(vals_wb)
        print(
            f"sy={sy:.2f} GPa: inner={vals_in[0]:.5f}, {vals_in[1]:.5f}, {vals_in[2]:.5f} "
            f"| mean={m_in:.6f}% (sd={sd_in:.5f}%, span={max(vals_in)-min(vals_in):.5f}%p) "
            f"| whole={means_wh[sy]:.5f}% | whole_in_box={means_wb[sy]:.5f}%"
        )

    y_log = log_linear_interp(0.40, means_in[0.40], 0.49, means_in[0.49], TARGET_POROSITY_PCT)
    y_lin = linear_interp(0.40, means_in[0.40], 0.49, means_in[0.49], TARGET_POROSITY_PCT)
    y_log_whole = log_linear_interp(0.40, means_wh[0.40], 0.49, means_wh[0.49], TARGET_POROSITY_PCT)
    y_log_wbox = log_linear_interp(0.40, means_wb[0.40], 0.49, means_wb[0.49], TARGET_POROSITY_PCT)
    print(f"\nmu=0.5 log-linear (inner -> 11.5%):       exact = {y_log:.8f} GPa -> 3 sig figs = {round_3sig(y_log):.3f} GPa")
    print(f"mu=0.5 linear     (inner -> 11.5%):       exact = {y_lin:.8f} GPa -> 3 sig figs = {round_3sig(y_lin):.3f} GPa (diff={y_lin - y_log:+.6f})")
    print(f"mu=0.5 log-linear (whole -> 11.5%):       exact = {y_log_whole:.8f} GPa -> 3 sig figs = {round_3sig(y_log_whole):.3f} GPa (diff={y_log_whole - y_log:+.6f})")
    print(f"mu=0.5 log-linear (whole_in_box -> 11.5%):exact = {y_log_wbox:.8f} GPa -> 3 sig figs = {round_3sig(y_log_wbox):.3f} GPa (diff={y_log_wbox - y_log:+.6f})")

    per_pack = [log_linear_interp(0.40, inner_map[f"mu05_y40_{p}"], 0.49, inner_map[f"mu05_y49_{p}"], TARGET_POROSITY_PCT) for p in ("p1", "p2", "p3")]
    print(f"mu=0.5 per-packing log-linear: p1={per_pack[0]:.5f}, p2={per_pack[1]:.5f}, p3={per_pack[2]:.5f} (mean={sum(per_pack)/3:.5f})")

    conf_names = ["confirm_p1", "confirm_p2", "confirm_p3"]
    conf_in = [inner_map[n] for n in conf_names]
    conf_wh = [whole_map[n] for n in conf_names]
    conf_m = sum(conf_in) / 3.0
    conf_sd = math.sqrt(sum((v - conf_m) ** 2 for v in conf_in) / 2.0)
    print(
        f"confirm (sy=0.426): inner={conf_in[0]:.5f}, {conf_in[1]:.5f}, {conf_in[2]:.5f} "
        f"| mean={conf_m:.6f}% (delta from 11.5% = {conf_m - 11.5:+.6f}%p, sd={conf_sd:.5f}%) "
        f"| whole_mean={sum(conf_wh)/3.0:.6f}%"
    )

    # 3. mu=0.0 sensitivity curve
    print("\n=== 3. mu=0.0 sensitivity curve (12 cells/d, p1 only) ===")
    p0_49 = inner_map["mu00_y49_p1"]
    p0_60 = inner_map["mu00_y60_p1"]
    y0_log = log_linear_interp(0.49, p0_49, 0.60, p0_60, TARGET_POROSITY_PCT)
    y0_lin = linear_interp(0.49, p0_49, 0.60, p0_60, TARGET_POROSITY_PCT)
    y0_wh = log_linear_interp(0.49, whole_map["mu00_y49_p1"], 0.60, whole_map["mu00_y60_p1"], TARGET_POROSITY_PCT)
    print(f"mu=0.0 inner: sy=0.49 -> {p0_49:.6f}%, sy=0.60 -> {p0_60:.6f}%")
    print(f"mu=0.0 log-linear (inner -> 11.5%): exact = {y0_log:.8f} GPa -> 3 sig figs = {round_3sig(y0_log):.3f} GPa ({(y0_log/y_log - 1)*100:+.2f}% vs mu=0.5)")
    print(f"mu=0.0 linear     (inner -> 11.5%): exact = {y0_lin:.8f} GPa -> 3 sig figs = {round_3sig(y0_lin):.3f} GPa")
    print(f"mu=0.0 log-linear (whole -> 11.5%): exact = {y0_wh:.8f} GPa -> 3 sig figs = {round_3sig(y0_wh):.3f} GPa")

    # 4. Five qualifications
    print("\n=== 4. Five qualification checks (exact differences & margins) ===")
    base = inner_map["mu05_y40_p1"]
    quals = [
        ("slow   (q_slow - mu05_y40_p1, 12c)", inner_map["q_slow"] - base, 0.5),
        ("hold2  (q_hold2 - mu05_y40_p1, 12c)", inner_map["q_hold2"] - base, 0.5),
        ("side   (q_side20 - q_side10, both 8c)", inner_map["q_side20"] - inner_map["q_side10"], 1.0),
        ("height (q_height20 - q_side10, both 8c)", inner_map["q_height20"] - inner_map["q_side10"], 1.0),
        ("grid   (q_cells16 - q_cells12, small 5um box)", inner_map["q_cells16"] - inner_map["q_cells12"], 1.0),
        ("grid8  (q_side10[8c] - mu05_y40_p1[12c], 10um)", inner_map["q_side10"] - base, None),
    ]
    for label, diff, lim in quals:
        status = ""
        if lim is not None:
            margin = lim - abs(diff)
            status = f" | limit={lim:.1f}%p | PASS={abs(diff) <= lim} | margin={margin:+.6f}%p"
        print(f"  {label:48s}: {diff:+.6f}%p{status}")

    print("  [whole porosity] height (q_height20 - q_side10):", f"{whole_map['q_height20'] - whole_map['q_side10']:+.6f}%p")
    print("  [whole porosity] side   (q_side20 - q_side10):  ", f"{whole_map['q_side20'] - whole_map['q_side10']:+.6f}%p")
    print("  [whole porosity] grid   (q_cells16 - q_cells12):", f"{whole_map['q_cells16'] - whole_map['q_cells12']:+.6f}%p")
    print("  [whole porosity] grid8  (q_side10 - mu05_y40):  ", f"{whole_map['q_side10'] - whole_map['mu05_y40_p1']:+.6f}%p")

    # 5. Sensitivity of 0.426 GPa to assumptions
    print("\n=== 5. Sensitivity of 0.426 GPa to underlying assumptions ===")
    dp_dln_y = (means_in[0.49] - means_in[0.40]) / math.log(0.49 / 0.40)
    dy_dp = y_log / dp_dln_y
    shift_grid8 = inner_map["q_side10"] - base
    shift_grid16 = inner_map["q_cells16"] - inner_map["q_cells12"]
    shift_height = inner_map["q_height20"] - inner_map["q_side10"]
    sy_8c_est = log_linear_interp(0.40, means_in[0.40] + shift_grid8, 0.49, means_in[0.49] + shift_grid8, TARGET_POROSITY_PCT)
    sy_16c_est = log_linear_interp(0.40, means_in[0.40] + shift_grid16, 0.49, means_in[0.49] + shift_grid16, TARGET_POROSITY_PCT)
    sy_h20_est = log_linear_interp(0.40, means_in[0.40] + shift_height, 0.49, means_in[0.49] + shift_height, TARGET_POROSITY_PCT)
    sy_t105 = log_linear_interp(0.40, means_in[0.40], 0.49, means_in[0.49], 10.5)
    sy_t125 = log_linear_interp(0.40, means_in[0.40], 0.49, means_in[0.49], 12.5)
    print(f"Local slope: d(porosity)/d(ln sy) = {dp_dln_y:.4f} %p | d(sy)/d(porosity) = {dy_dp:.4f} GPa/%p")
    print(f"  1) Friction mu: 0.5 -> 0.0                  : 0.426 -> {y0_log:.4f} GPa ({(y0_log/y_log - 1)*100:+.1f}%)")
    print(f"  2) Grid 12c -> 8c ({shift_grid8:+.3f}%p)          : 0.426 -> ~{sy_8c_est:.4f} GPa ({(sy_8c_est/y_log - 1)*100:+.1f}%) [extrapolated]")
    print(f"  3) Grid 12c -> 16c ({shift_grid16:+.3f}%p, 5um)    : 0.426 -> ~{sy_16c_est:.4f} GPa ({(sy_16c_est/y_log - 1)*100:+.1f}%)")
    print(f"  4) Target porosity 10.5% / 11.5% / 12.5%    : {sy_t105:.4f} ({(sy_t105/y_log-1)*100:+.1f}%) / {y_log:.4f} / {sy_t125:.4f} ({(sy_t125/y_log-1)*100:+.1f}%) GPa")
    print(f"  5) Height 10 -> 20 um ({shift_height:+.3f}%p)      : 0.426 -> ~{sy_h20_est:.4f} GPa ({(sy_h20_est/y_log - 1)*100:+.1f}%)")
    print(f"  6) Inner (cut=2um) vs Whole (incl beyond)   : {y_log:.4f} vs {y_log_whole:.4f} GPa ({(y_log_whole/y_log - 1)*100:+.2f}%)")
    print(f"  7) Whole_in_box (excl beyond floor/lid)     : {y_log_wbox:.4f} GPa ({(y_log_wbox/y_log - 1)*100:+.2f}%)")
    print("  8) Cut margin sensitivity (cut_um = 0.0, 1.0, 1.5, 2.0, 2.5, 3.0 um):")
    for cut in (0.0, 1.0, 1.5, 2.0, 2.5, 3.0):
        m40 = sum(inner_porosity_from_profile(recs[f"mu05_y40_{p}"], cut) for p in ("p1", "p2", "p3")) / 3.0
        m49 = sum(inner_porosity_from_profile(recs[f"mu05_y49_{p}"], cut) for p in ("p1", "p2", "p3")) / 3.0
        mc = sum(inner_porosity_from_profile(recs[f"confirm_{p}"], cut) for p in ("p1", "p2", "p3")) / 3.0
        yc = log_linear_interp(0.40, m40, 0.49, m49, TARGET_POROSITY_PCT)
        dh = inner_porosity_from_profile(recs["q_height20"], cut) - inner_porosity_from_profile(recs["q_side10"], cut)
        dg = inner_porosity_from_profile(recs["q_cells16"], cut) - inner_porosity_from_profile(recs["q_cells12"], cut) if cut < 2.4 else float("nan")
        print(f"     cut={cut:.1f} um: sy={yc:.5f} GPa (3sig={round_3sig(yc):.3f}) | confirm={mc:.4f}% | height_diff={dh:+.5f}%p (abs<=1.0: {abs(dh)<=1.0}) | grid16-12={dg:+.5f}%p")

    # 6. Compare against official judge_stage3.json
    print("\n=== 6. Cross-check against judge_stage3.json ===")
    off = json.loads(OFFICIAL_JSON.read_text(encoding="utf-8"))
    print("  judge_stage3.json top keys:", sorted(off.keys()))
    print("  judge_stage3.json verdict :", off.get("verdict"), "| yield:", off.get("yield_gpa"), "| mu0:", off.get("mu0_yield_gpa"))
    for k in ("yield", "mu0", "qualifications", "checks", "confirm", "runs", "search", "ending"):
        if k in off:
            val = off[k]
            if isinstance(val, dict) and len(val) <= 10:
                print(f"  off[{k!r}] = {json.dumps(val, ensure_ascii=False)}")
            elif not isinstance(val, (dict, list)):
                print(f"  off[{k!r}] = {val!r}")

    # 7. Beyond-wall solid check (A4 relevance)
    print("\n=== 7. Beyond-wall solid & engine_porosity_pct consistency ===")
    max_bey = max(r["beyond_floor_pct"] + r["beyond_lid_pct"] for r in recs.values())
    max_wh_diff = max(abs(whole_porosity_from_profile(r) - r["whole_pct"]) for r in recs.values())
    max_eng_diff = max(abs(r["engine_porosity_pct"] - r["whole_pct"]) for r in recs.values())
    max_solid_plus_wh = max(abs((r["solid_fraction"] * 100.0 + r["whole_pct"]) - 100.0) for r in recs.values())
    print(f"  Max beyond_floor_pct + beyond_lid_pct       : {max_bey:.5f}% (solid volume outside [0, h]!)")
    print(f"  Max |whole_from_profile - whole_pct|        : {max_wh_diff:.2e} %p")
    print(f"  Max |engine_porosity_pct - whole_pct|       : {max_eng_diff:.2e} %p")
    print(f"  Max |(solid_fraction*100 + whole_pct) - 100|: {max_solid_plus_wh:.5f} %p (elastic compression J<1!)")
    print("  Note: whole_pct uses V_0 (undeformed volume), solid_fraction uses V_0*det(F) (deformed volume) — both include points beyond floor/lid!")


if __name__ == "__main__":
    main()
