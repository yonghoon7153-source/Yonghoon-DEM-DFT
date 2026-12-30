"""Independent Stage 4 judge built purely from registration_draft.md s2-s4 (Part C).

Tests >= 18 fabricated edge-case scenarios comparing our independent implementation
(both exact-fraction and literal-rounded-text modes) against scripts/suyoung_3d_stage4_run.py
(weigh, walk, why_not_read, packings_for) and scripts/make_suyoung_3d_stage4_block.py.
"""
from __future__ import annotations

import copy
import math
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "scripts"))
import make_suyoung_3d_stage4_block as mk  # noqa: E402
import suyoung_3d_stage4_run as rn  # noqa: E402


# --- Independent implementation strictly from registration_draft.md s2-s4 ---
def independent_weigh(
    seen: dict[str, dict],
    *,
    rounded_text: bool = False,
    old_inclusive: bool = True,
    grains_pair_mode: str = "12-14",
) -> dict:
    """Implements registration_draft.md s3-s4 independently without importing stage4 logic."""
    packs = ("s202", "s101")
    grids = (8, 12, 14)

    if rounded_text:
        f12, f8, f_edge = 1.56, 2.33, 0.22
        p_lim = (0.028, 0.056, 0.084)
    else:
        f12, f8, f_edge = 14.0 / 9.0, 7.0 / 3.0, 2.0 / 9.0
        t95 = {3: 4.303, 5: 2.776, 8: 2.365}
        p_lim = tuple(0.05 * math.sqrt(2.0 * n) / t95[n] for n in (3, 5, 8))

    def valid(q: dict) -> bool:
        return (
            "share" in q
            and isinstance(q["share"], (int, float))
            and math.isfinite(q["share"])
            and isinstance(q["solid"], (int, float))
            and math.isfinite(q["solid"])
            and all(isinstance(g, (int, float)) and math.isfinite(g) for g in q["grains"])
        )

    got = {k: v for k, v in seen.items() if valid(v)}
    base_keys = [f"{p}_c{c}" for c in grids for p in packs]
    lost = [k for k in base_keys if k not in got]

    rep_pairs = [
        ("s202_c8_x", "s202_c8"),
        ("s202_c8_y", "s202_c8"),
        ("s202_c8_xy", "s202_c8"),
        ("s101_c8_xy", "s101_c8"),
        ("s202_c12_xy", "s202_c12"),
    ]
    rep_diffs = []
    for rk, bk in rep_pairs:
        if rk in got and bk in got:
            rep_diffs.append(got[rk]["share"] - got[bk]["share"])
    rep_lost = len(rep_pairs) - len(rep_diffs)

    # Old 12-14 line (reported even on HOLD when available)
    old_ok = {}
    for p in packs:
        k12, k14 = f"{p}_c12", f"{p}_c14"
        if k12 in got and k14 in got:
            ds = abs(got[k14]["share"] - got[k12]["share"])
            dsol = abs(got[k14]["solid"] - got[k12]["solid"])
            if old_inclusive:
                old_ok[p] = (ds <= 0.05) and (dsol <= 0.01)
            else:
                old_ok[p] = (ds < 0.05) and (dsol < 0.01)
        else:
            old_ok[p] = None

    # Friction and speed arms (always against s202_c8)
    arms = {}
    if "s202_c8" in got:
        b = got["s202_c8"]
        for rk in ("s202_c8_mu00", "s202_c8_am025"):
            if rk in got:
                ds = abs(got[rk]["share"] - b["share"])
                dsol = abs(got[rk]["solid"] - b["solid"])
                # registration s4: "AM 몫 0.05 · 고체 몫 0.01 을 넘김" -> met means <=
                arms[rk] = (ds <= 0.05) and (dsol <= 0.01)
            else:
                arms[rk] = None
        if "s202_c8_slow" in got:
            ds = abs(got["s202_c8_slow"]["share"] - b["share"])
            dsol = abs(got["s202_c8_slow"]["solid"] - b["solid"])
            arms["s202_c8_slow"] = (ds <= 0.025) and (dsol <= 0.005)
        else:
            arms["s202_c8_slow"] = None

    if lost or rep_lost >= 3:
        return dict(ending="HOLD", grid=None, packings=None, many=None, se_told=False, old_ok=old_ok, arms=arms)

    scatter = math.sqrt(sum(d * d for d in rep_diffs) / len(rep_diffs))
    if not (scatter < 0.016):
        return dict(ending="SCATTER", grid=None, packings=8, many=None, se_told=False, old_ok=old_ok, arms=arms, scatter=scatter)

    err8, err12, in_line = {}, {}, {}
    for p in packs:
        s8, s12, s14 = got[f"{p}_c8"]["share"], got[f"{p}_c12"]["share"], got[f"{p}_c14"]["share"]
        d_max = max(abs(s12 - s8), abs(s14 - s8), abs(s14 - s12))
        d8_14 = abs(s14 - s8)
        d12_14 = abs(s14 - s12)
        edge = f_edge * d8_14 + 2.0 * scatter
        line = d12_14 < edge
        in_line[p] = line
        e8 = (d_max + 2.0 * scatter) * f8
        e12 = (d_max + 2.0 * scatter) * f12
        if not line:
            e8 = max(e8, d12_14 * 10.5)
            e12 = max(e12, d12_14 * 7.0)
        err8[p], err12[p] = e8, e12

    if all(err8[p] <= 0.05 for p in packs):
        ending, grid = "EIGHT", 8
    elif all(err12[p] <= 0.05 for p in packs):
        ending, grid = "TWELVE", 12
    else:
        ending, grid = "GRID", 12

    # packings recommendation
    if ending == "EIGHT":
        packings = 8
    elif ending == "TWELVE":
        gap = abs(got["s202_c12"]["share"] - got["s101_c12"]["share"])
        if gap <= p_lim[0]:
            packings = 3
        elif gap <= p_lim[1]:
            packings = 5
        elif gap <= p_lim[2]:
            packings = 8
        else:
            packings = None
    else:
        packings = None  # filled after many

    # few vs many grains when GRID
    many = None
    if ending == "GRID":
        bad_packs = [p for p in packs if err12[p] > 0.05]
        many_flags = []
        for p in bad_packs:
            if grains_pair_mode == "12-14":
                c_pair = (12, 14)
            else:
                c_pair = max(
                    ((8, 12), (8, 14), (12, 14)),
                    key=lambda ab: abs(got[f"{p}_c{ab[1]}"]["share"] - got[f"{p}_c{ab[0]}"]["share"]),
                )
            ga = got[f"{p}_c{c_pair[0]}"]["grains"]
            gb = got[f"{p}_c{c_pair[1]}"]["grains"]
            ds = [b - a for a, b in zip(ga, gb)]
            s2 = sum(d * d for d in ds)
            neff = (sum(abs(d) for d in ds) ** 2) / s2 if s2 > 0 else 0.0
            many_flags.append(neff > 5.0)
        many = any(many_flags)
        packings = None if many else 8

    # SE share readability
    se_told = False
    if ending in ("EIGHT", "TWELVE"):
        errs = err8 if grid == 8 else err12
        se_told = all(
            (1.0 - got[f"{p}_c{grid}"]["share"]) > 0
            and errs[p] <= 0.10 * (1.0 - got[f"{p}_c{grid}"]["share"])
            for p in packs
        )

    return dict(
        ending=ending,
        grid=grid,
        packings=packings,
        many=many,
        se_told=se_told,
        old_ok=old_ok,
        arms=arms,
        scatter=scatter,
        err8=err8,
        err12=err12,
        in_line=in_line,
    )


def make_seen(
    s202=(0.940, 0.944, 0.945),
    s101=(0.930, 0.934, 0.935),
    rep_shift=(0.002, -0.002, 0.002, -0.002, 0.002),
    sol_s202=(0.854, 0.850, 0.851),
    sol_s101=(0.854, 0.850, 0.851),
    mu00=(0.940, 0.854),
    am025=(0.940, 0.854),
    slow=(0.940, 0.854),
    g_s202=None,
    g_s101=None,
) -> dict[str, dict]:
    g8, g12, g14 = g_s202 if g_s202 else ([1.0 / 16] * 16, [1.0 / 16] * 16, [1.0 / 16] * 16)
    h8, h12, h14 = g_s101 if g_s101 else ([1.0 / 16] * 16, [1.0 / 16] * 16, [1.0 / 16] * 16)
    return {
        "s202_c8": dict(share=s202[0], solid=sol_s202[0], grains=list(g8)),
        "s202_c12": dict(share=s202[1], solid=sol_s202[1], grains=list(g12)),
        "s202_c14": dict(share=s202[2], solid=sol_s202[2], grains=list(g14)),
        "s101_c8": dict(share=s101[0], solid=sol_s101[0], grains=list(h8)),
        "s101_c12": dict(share=s101[1], solid=sol_s101[1], grains=list(h12)),
        "s101_c14": dict(share=s101[2], solid=sol_s101[2], grains=list(h14)),
        "s202_c8_x": dict(share=s202[0] + rep_shift[0], solid=sol_s202[0], grains=list(g8)),
        "s202_c8_y": dict(share=s202[0] + rep_shift[1], solid=sol_s202[0], grains=list(g8)),
        "s202_c8_xy": dict(share=s202[0] + rep_shift[2], solid=sol_s202[0], grains=list(g8)),
        "s101_c8_xy": dict(share=s101[0] + rep_shift[3], solid=sol_s101[0], grains=list(h8)),
        "s202_c12_xy": dict(share=s202[1] + rep_shift[4], solid=sol_s202[1], grains=list(g12)),
        "s202_c8_mu00": dict(share=mu00[0], solid=mu00[1], grains=list(g8)),
        "s202_c8_am025": dict(share=am025[0], solid=am025[1], grains=list(g8)),
        "s202_c8_slow": dict(share=slow[0], solid=slow[1], grains=list(g8)),
    }


def extract_official(w: dict) -> dict:
    return dict(
        ending=w["ending"],
        grid=w["grid"],
        packings=w["packings"],
        many=w["many"],
        se_told=w["se_told"],
        old_ok={k: (v["met"] if v else None) for k, v in w["old"].items()},
        arms={
            "s202_c8_mu00": w["friction"]["s202_c8_mu00"]["met"] if w["friction"].get("s202_c8_mu00") else None,
            "s202_c8_am025": w["friction"]["s202_c8_am025"]["met"] if w["friction"].get("s202_c8_am025") else None,
            "s202_c8_slow": w["speed"]["s202_c8_slow"]["met"] if w["speed"].get("s202_c8_slow") else None,
        },
        in_line={k: (v["share"]["in_line"] if v else None) for k, v in w["left"].items()},
    )


def main() -> None:
    plan = mk.plan()
    print("=== Stage 4 plan lines from make_suyoung_3d_stage4_block.plan() ===")
    print("grids:", plan["walk"]["grids"])
    print("lines:", plan["walk"]["lines"])
    print("read_if:", plan["read_if"])
    print()

    # Build 18 targeted adversarial cases
    cases: list[tuple[str, dict, dict | None]] = []

    # 1. Clean EIGHT
    cases.append(("C01_clean_EIGHT", make_seen(s202=(0.940, 0.944, 0.945), s101=(0.930, 0.934, 0.935), rep_shift=(0.002,) * 5), None))

    # 2. Exactly on EIGHT boundary (exact 7/3 vs rounded 2.33):
    #    Choose far = 0.02144 (d8_14 = 0.02144, d12_14 = 0.002, r = 0.0 -> in_line = True)
    #    7/3 * 0.02144 = 0.0500267 (> 0.05 -> TWELVE), 2.33 * 0.02144 = 0.0499552 (<= 0.05 -> EIGHT)!
    cases.append((
        "C02_boundary_8_exact_vs_rounded_2.33",
        make_seen(s202=(0.920, 0.93944, 0.94144), s101=(0.930, 0.934, 0.935), rep_shift=(0.0,) * 5),
        None,
    ))

    # 3. Exactly on TWELVE boundary (exact 14/9 vs rounded 1.56):
    #    d8_14 = 0.03210, d12_14 = 0.004, r = 0.0 -> 14/9 * 0.03210 = 0.049933 (<= 0.05 -> TWELVE)
    #    1.56 * 0.03210 = 0.050076 (> 0.05 -> GRID)!
    cases.append((
        "C03_boundary_12_exact_vs_rounded_1.56",
        make_seen(s202=(0.900, 0.92810, 0.93210), s101=(0.930, 0.934, 0.935), rep_shift=(0.0,) * 5),
        None,
    ))

    # 4. In-line edge boundary (exact 2/9 = 0.22222 vs rounded 0.22):
    #    d8_14 = 0.040, d12_14 = 0.00885, r = 0.0 -> 2/9 * 0.040 = 0.008889 (in_line=True -> err12=0.0622)
    #    Wait: make err12 pass if in_line, fail if out_of_line!
    #    Take d8_14 = 0.0320, r = 0 -> (14/9)*0.032 = 0.04978 <= 0.05.
    #    edge exact = (2/9)*0.032 = 0.007111, rounded = 0.22*0.032 = 0.007040.
    #    Take d12_14 = 0.00708 -> 7*0.00708 = 0.04956 (still <=0.05). Need d12_14 > 0.05/7 = 0.0071429!
    #    Try d8_14 = 0.03214, r = 0: (14/9)*0.03214 = 0.0499955 <= 0.05.
    #    exact edge = (2/9)*0.03214 = 0.00714222 (< 0.00714286!). Try with small r!
    #    With d8_14 = 0.030, r = 0.0005: far = 0.031 -> (14/9)*0.031 = 0.04822 <= 0.05!
    #    exact edge = (2/9)*0.030 + 0.001 = 0.0076667; rounded = 0.22*0.030 + 0.001 = 0.007600.
    #    Take d12_14 = 0.00763 -> exact: in_line=True -> err12=0.04822 (TWELVE);
    #    rounded: in_line=False -> 7*0.00763 = 0.05341 (GRID)!!
    cases.append((
        "C04_inline_edge_exact_2over9_vs_0.22",
        make_seen(s202=(0.900, 0.92237, 0.93000), s101=(0.930, 0.934, 0.935), rep_shift=(0.0005,) * 5),
        None,
    ))

    # 5. Out-of-line 3 points flipping TWELVE -> GRID via 7 * |14-12|
    cases.append((
        "C05_out_of_line_flips_to_GRID",
        make_seen(s202=(0.920, 0.920, 0.928), s101=(0.930, 0.934, 0.935), rep_shift=(0.001,) * 5),
        None,
    ))

    # 6. Exact zero diff and zero scatter -> in_line = 0 < 0 -> False!
    cases.append((
        "C06_all_zero_diff_and_zero_scatter",
        make_seen(s202=(0.950, 0.950, 0.950), s101=(0.940, 0.940, 0.940), rep_shift=(0.0,) * 5),
        None,
    ))

    # 7. Scatter exactly 0.016 -> SCATTER (strict < 0.016)
    cases.append((
        "C07_scatter_exactly_0.016",
        make_seen(rep_shift=(0.016,) * 5),
        None,
    ))

    # 8. Scatter just below 0.016 (0.0159) -> fails EIGHT and TWELVE because 2*0.0159*14/9 = 0.04947 + d_max -> GRID if d_max>0.00035
    cases.append((
        "C08_scatter_just_below_0.016",
        make_seen(s202=(0.940, 0.9401, 0.9402), s101=(0.930, 0.9301, 0.9302), rep_shift=(0.0159,) * 5),
        None,
    ))

    # 9. Repeats lost = 2 (allowed -> not HOLD) vs 3 (HOLD)
    s_lost2 = make_seen()
    del s_lost2["s202_c8_x"]
    del s_lost2["s202_c8_y"]
    cases.append(("C09_repeats_lost_2_allowed", s_lost2, None))

    s_lost3 = copy.deepcopy(s_lost2)
    del s_lost3["s202_c8_xy"]
    cases.append(("C10_repeats_lost_3_HOLD", s_lost3, None))

    # 10. Base run missing -> HOLD; fit == NO_ROOM -> 14c held -> HOLD
    s_nobase = make_seen()
    del s_nobase["s101_c14"]
    cases.append(("C11_base_missing_HOLD", s_nobase, None))

    s_noroom = make_seen()
    del s_noroom["s202_c14"]
    del s_noroom["s101_c14"]
    cases.append(("C12_fit_NO_ROOM_HOLD", s_noroom, {"status": "NO_ROOM"}))

    # 11. Old 12-14 line EXACTLY on 0.05 (share) and 0.01 (solid) in exact IEEE-754 arithmetic:
    #     0.10 - 0.05 == 0.05 and 0.02 - 0.01 == 0.01 are bit-for-bit exact in IEEE-754 float64!
    assert (0.10 - 0.05) == 0.05 and (0.02 - 0.01) == 0.01
    cases.append((
        "C13_old_line_exact_0.05_and_0.01",
        make_seen(
            s202=(0.05, 0.05, 0.10),
            sol_s202=(0.01, 0.01, 0.02),
            s101=(0.930, 0.934, 0.935),
            rep_shift=(0.001,) * 5,
        ),
        None,
    ))

    # 12. GRID few vs many grains PAIR-SELECTION MISMATCH!!
    #     s202 fails 12c because 12-14 = 0.008 (out of line -> 7*0.008 = 0.056 > 0.05).
    #     Meanwhile 8-14 = 0.012 > 0.008!
    #     Suppose 8->14 changed ONLY 1 grain (neff = 1.0 <= 5 -> FEW),
    #     while 12->14 changed ALL 16 grains equally (neff = 16.0 > 5 -> MANY)!!
    #     Wait: make g8 -> g12 move grain 0 by +0.020, and g12 -> g14 move ALL 16 grains by +0.0005 each (sum=+0.008):
    #       Then |s14 - s8| = |+0.020 + 0.008| = 0.028 > |s12 - s8| = 0.020 > |s14 - s12| = 0.008.
    #       Wait: check neff(g8, g14): d0 = 0.0205, d1..15 = 0.0005 -> sum|d| = 0.028, sum(d^2) = 0.000424 -> neff = 1.85 <= 5 (FEW!)
    #       Check neff(g12, g14): d0..15 = 0.0005 -> neff = 16.0 > 5 (MANY!!)
    #       And check in_line: 2/9 * 0.028 + 2*0 = 0.00622 < 0.008 -> OUT OF LINE!
    #       err12 = max(14/9 * 0.028 = 0.04356, 7 * 0.008 = 0.056) = 0.056 > 0.05 -> GRID!
    #       Official picks worst = max(pairs) = 8-14 -> neff = 1.85 -> many=False -> "12c x 8 packings"!
    #       Whereas the pair that actually broke 12c (12-14) has neff = 16.0 -> many=True -> "STOP / DO NOT REPORT"!
    g8_c14 = [1.0 / 16] * 16
    g12_c14 = [1.0 / 16 + 0.020] + [1.0 / 16] * 15
    g14_c14 = [v + 0.0005 for v in g12_c14]
    cases.append((
        "C14_GRID_worst_pair_8_14_FEW_vs_12_14_MANY",
        make_seen(
            s202=(0.900, 0.920, 0.928),
            s101=(0.930, 0.934, 0.935),
            rep_shift=(0.0,) * 5,
            g_s202=(g8_c14, g12_c14, g14_c14),
        ),
        None,
    ))

    # 13. Reverse pair-selection: 8-14 has MANY (16 grains) while 12-14 has FEW (1 grain)
    g8_c15 = [1.0 / 16] * 16
    g12_c15 = [1.0 / 16 + 0.00125] * 16  # sum diff = +0.020
    g14_c15 = list(g12_c15)
    g14_c15[0] += 0.008  # 12->14 single grain (+0.008), 8->14 has neff ~ 7.7 (>5)
    cases.append((
        "C15_GRID_worst_pair_8_14_MANY_vs_12_14_FEW",
        make_seen(
            s202=(0.900, 0.920, 0.928),
            s101=(0.930, 0.934, 0.935),
            rep_shift=(0.0,) * 5,
            g_s202=(g8_c15, g12_c15, g14_c15),
        ),
        None,
    ))

    # 14. packings_for boundary: between literal 0.028 and T95 exact 0.02846 (also 0.0562, 0.0842)
    cases.append((
        "C16_TWELVE_packings_gap_0.0282_vs_0.028",
        make_seen(s202=(0.920, 0.9450, 0.9482), s101=(0.892, 0.9168, 0.9200), rep_shift=(0.001,) * 5),
        None,
    ))
    cases.append((
        "C17_TWELVE_packings_gap_0.0842_vs_0.084",
        make_seen(s202=(0.920, 0.9450, 0.9482), s101=(0.836, 0.8608, 0.8640), rep_shift=(0.001,) * 5),
        None,
    ))

    # 15. SE 10% threshold & exact arm boundaries (friction 0.05 / 0.01, speed 0.025 / 0.005)
    cases.append((
        "C18_exact_arm_boundaries_and_SE_10pct",
        make_seen(
            s202=(0.940, 0.941, 0.9415),
            s101=(0.930, 0.931, 0.9315),
            rep_shift=(0.0002,) * 5,
            mu00=(0.990, 0.864),     # exact +0.05 share, +0.01 solid -> should be inside (<=)
            am025=(0.9901, 0.854),   # just outside -> exceeded
            slow=(0.965, 0.859),     # exact +0.025 share, +0.005 solid -> inside (<=)
        ),
        None,
    ))

    # 16. NaN share in one base run -> treated as unreadable -> HOLD
    s_nan = make_seen()
    s_nan["s101_c12"]["share"] = float("nan")
    cases.append(("C19_NaN_in_base_run_HOLD", s_nan, None))

    # Run all cases
    print(f"{'Case':42s} | {'Official':20s} | {'Indep(exact)':20s} | {'Indep(round)':20s} | Mismatches")
    print("-" * 135)
    mismatches_summary = []
    for name, seen, fit in cases:
        seen_in = rn.held_back(plan, seen, fit) if fit else seen
        w_off = rn.weigh(plan, seen_in)
        off = extract_official(w_off)
        ind_ex = independent_weigh(seen_in, rounded_text=False, old_inclusive=True, grains_pair_mode="12-14")
        ind_rd = independent_weigh(seen_in, rounded_text=True, old_inclusive=True, grains_pair_mode="12-14")

        def fmt(d):
            return f"{d['ending']}/p={d['packings']}/m={d['many']}/se={d['se_told']}"

        diffs = []
        for k in ("ending", "grid", "packings", "many", "se_told", "old_ok", "arms"):
            if off[k] != ind_ex[k]:
                diffs.append(f"EX.{k}:{off[k]}!={ind_ex[k]}")
        for k in ("ending", "packings"):
            if off[k] != ind_rd[k]:
                diffs.append(f"RD.{k}:{off[k]}!={ind_rd[k]}")
        if off["in_line"] != ind_ex.get("in_line") and off["ending"] not in ("HOLD", "SCATTER"):
            diffs.append(f"in_line:{off['in_line']}!={ind_ex.get('in_line')}")
        if name == "C06_all_zero_diff_and_zero_scatter":
            diffs.append(f"NOTE_in_line={off['in_line']}")

        print(f"{name:42s} | {fmt(off):20s} | {fmt(ind_ex):20s} | {fmt(ind_rd):20s} | {'; '.join(diffs) or 'MATCH'}")
        if diffs:
            mismatches_summary.append((name, diffs))

    # Extra check: why_not_read zero-division crash test!
    print("\n=== Extra: why_not_read() edge-case crash tests ===")
    for label, mean, end, share, inside in [
        ("end_p_inside_zero", dict(share=0.9, solid=0.85, p_inside_gpa=0.3, p_lid_gpa=0.3), dict(am_share_inside=0.9, p_inside_gpa=0.0), 0.9, 0.3),
        ("mean_p_lid_zero", dict(share=0.9, solid=0.85, p_inside_gpa=0.3, p_lid_gpa=0.0), dict(am_share_inside=0.9, p_inside_gpa=0.3), 0.9, 0.3),
        ("recount_pressure_0.2pct", dict(share=0.9, solid=0.85, p_inside_gpa=0.3, p_lid_gpa=0.3), dict(am_share_inside=0.9, p_inside_gpa=0.300), 0.9, 0.3006),
        ("normal_pass", dict(share=0.9, solid=0.85, p_inside_gpa=0.3, p_lid_gpa=0.3), dict(am_share_inside=0.9, p_inside_gpa=0.300), 0.9005, 0.3002),
    ]:
        try:
            res = rn.why_not_read(plan, mean, end, share, inside)
            print(f"  {label:26s} -> returned: {res!r}")
        except Exception as exc:
            print(f"  {label:26s} -> CRASH: {type(exc).__name__}: {exc}")

    # Extra check: EIGHT with large between-packing gap (> 0.0846)
    print("\n=== Extra: EIGHT with large between-packing gap (0.10) ===")
    s_e8 = make_seen(s202=(0.940, 0.944, 0.945), s101=(0.840, 0.844, 0.845), rep_shift=(0.001,) * 5)
    w_e8 = rn.weigh(plan, s_e8)
    print("  ending:", w_e8["ending"], "| packings:", w_e8["packings"], "| enough:", w_e8["enough"])
    print("  next:", w_e8["next"][:2])

    print(f"\nTotal cases with discrepancies/notes: {len(mismatches_summary)} / {len(cases)}")


if __name__ == "__main__":
    main()
