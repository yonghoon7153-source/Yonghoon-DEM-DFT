#!/usr/bin/env python3
"""V7: a small packed bed with other body numbers and colours.  DEVELOPMENT_DATA_ONLY, physics_result false.  Written before the
first run (only the number of frames comes from pilot runs of the base bed: pressure at the end 0.3 - 0.6 GPa).

Bed      old program's packing, box 4 x 4 x 5.5 um, 4 AM spheres of 2 um + 24 SE spheres of 1 um (80:20 wt %), 6 cells per SE diameter,
         seed 101, registered materials and friction; lid at constant speed (Mach 0.02 of the SE wave), 360 frames of 20 steps, so all
         runs have the same lid height in every frame.  With the old touch rule the grains push about two cells early and the same pressure
         comes much sooner: 280 frames there (a first run to 360 went to 5 GPa and stopped)
Runs     base;  renumber 1-3: other numbers of the bodies within each material, points stored in the new order, colours painted from
         the new numbers;  shake 1-3: every coordinate moved by -1, 0 or +1 float32 step, numbers as in the base
         old rule: base with the old program's colours, and the same with the colours permuted within AM and within SE (this only
         changes the order in which the old rule takes the pairs), and one shaken run;  old_volume: old rule and colours, but with the
         volume-safe return mapping of the new engine (what the volume loss of the old float32 mapping does to this bed)
Measured D = root mean square over all frames of the difference of the lid pressure from the base run (GPa); reported: AM share of the lid
         load and floor pressure in the last frames, lid height and porosity when the lid pressure (mean of 5 frames) first reaches 0.30 GPa
Lines    [design V7] new rule: mean of D over the renumbered runs <= largest D of the shaken runs (judged with three of each)
"""
import argparse
import json

import numpy as np

import common

BED = dict(cells_per_d_se=6, seed=101, lx_um=4.0, ly_um=4.0, lz_um=5.5, d_am_um=2.0, n_am_target=4)
MACH, FRAMES, FRAMES_OLD_TOUCH = 0.02, 360, 280
RUNS = ("base", "renumber1", "renumber2", "renumber3", "shake1", "shake2", "shake3", "old_base", "old_recolour1", "old_recolour2", "old_shake1", "old_volume")


def run(kind, touch, wall_touch, out, arch, threads):
    from dataclasses import replace
    eng = common.engine()
    eng.start(arch, threads)
    legacy = kind.startswith("old")
    bed = eng.bed_from_packing(old_colours=legacy, **BED)
    seed = int(kind[-1]) if kind[-1].isdigit() else 0
    if "renumber" in kind:
        bed = eng.renumber(bed, seed)
    if "shake" in kind:
        bed = eng.shake(bed, seed)
    if "recolour" in kind:
        rng, k_am = np.random.default_rng(seed), bed.n_colours[0]
        new = np.concatenate([rng.permutation(k_am), k_am + rng.permutation(bed.n_colours[1])])
        bed = replace(bed, colours=new[bed.colours].astype(np.int32))
    sim = eng.Engine(bed, **(dict(contact_rule="legacy_pairwise") if legacy else dict(touch_rule=touch, wall_touch_rule=wall_touch, n_colours=(4, 16))))
    if kind == "old_volume":
        sim.old_mapping = False
        sim.F.fill(0.0)
    clk, n_am, rows = eng.clock(bed, platen_mach=MACH), bed.info["n_am"], []
    for i in range(FRAMES_OLD_TOUCH if legacy or touch == "none" else FRAMES):
        sim.run(20, -clk["v_wall"])
        try:
            fr = sim.frame()
        except eng.EngineStop as exc:
            print(kind, "stopped at frame", i + 1, exc, flush=True)
            break
        lid = fr["lid_by_body_gpa"]
        rows.append((fr["lid_height_um"], fr["p_lid_gpa"], fr["p_floor_gpa"], np.nan if legacy else lid[:n_am].sum() / max(lid.sum(), 1e-30), fr["nodes_two"], fr["nodes_three_or_more"],
                     fr["iterated"], fr["unsolved"], fr["worst_change"], fr["sweeps_mean"], fr["recolourings"], fr["remainder"] / max(fr["w_lid"], 1e-30)))
        if i % 20 == 19:
            print(kind, i + 1, " ".join(f"{q:.4g}" for q in rows[-1]), flush=True)
    solid = bed.solid_volume() / bed.area * bed.lx_um                        # height of the bed without pores, um
    np.savetxt(f"{out}/v7_{kind}_pair-{touch}_wall-{wall_touch}.csv", np.array(rows), delimiter=",", fmt="%.8g",
               header=f"# solid_height_um {solid:.8f}\nlid_height_um,p_lid_gpa,p_floor_gpa,am_share_lid,nodes_two,nodes_three_or_more,iterated,unsolved,worst_change,sweeps_mean,recolourings,remainder_over_w_lid", comments="")


def judge(touch, wall_touch, out):
    tab = {}
    for k in RUNS:
        try:
            f = f"{out}/v7_{k}_pair-{touch}_wall-{wall_touch}.csv"
            tab[k] = np.genfromtxt(f, delimiter=",", names=True, skip_header=1)
            solid = float(open(f).readline().split()[-1])
        except OSError:
            continue

    def at_300(q):
        p = np.convolve(q["p_lid_gpa"], np.ones(5) / 5.0, "valid")
        if p.max() < 0.30:
            return None
        h = float(q["lid_height_um"][2:-2][np.argmax(p >= 0.30)])
        return dict(lid_height_um=h, porosity=1.0 - solid / h)
    rms = lambda k, base: float(np.sqrt(np.mean((tab[k]["p_lid_gpa"] - tab[base]["p_lid_gpa"]) ** 2)))
    top = lambda k, base: float(np.abs(tab[k]["p_lid_gpa"] - tab[base]["p_lid_gpa"]).max())
    D = {k: rms(k, "old_base" if k.startswith("old") else "base") for k in tab if k not in ("base", "old_base")}
    M = {k: top(k, "old_base" if k.startswith("old") else "base") for k in D}
    ren, shk = [D[k] for k in D if k.startswith("renumber")], [D[k] for k in D if k.startswith("shake")]
    b = tab["base"]
    late, first = {k: float(tab[k]["p_lid_gpa"][-40:].mean()) for k in tab}, {k: at_300(tab[k]) for k in tab}
    res = dict(D_gpa=D, largest_difference_gpa=M, p_lid_last40_gpa=late, when_lid_reaches_0_30_gpa=first, end=dict(lid_height_um=float(b["lid_height_um"][-1]), p_lid_gpa=float(b["p_lid_gpa"][-20:].mean()),
               p_floor_gpa=float(b["p_floor_gpa"][-20:].mean())), am_share_last20={k: float(tab[k]["am_share_lid"][-20:].mean()) for k in tab if not k.startswith("old")},
               nodes_three_or_more_share=float((b["nodes_three_or_more"] / np.maximum(b["nodes_two"] + b["nodes_three_or_more"], 1))[-20:].mean()),
               unsolved_share=float(b["unsolved"].sum() / max(b["iterated"].sum(), 1)), worst_unsolved_change=float(b["worst_change"].max()), sweeps_mean=float(b["sweeps_mean"][-20:].mean()),
               recolourings=float(b["recolourings"][-1]))
    common.write(f"v7_numbering_pair-{touch}_wall-{wall_touch}", out, dict(bed=BED, mach=MACH, frames=FRAMES, touch_rule=touch, wall_touch_rule=wall_touch),
                 "mean D(renumber) <= max D(shake)", res, {"V7": bool(np.mean(ren) <= max(shk))} if min(len(ren), len(shk)) >= 3 else {})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", nargs="*", default=[], choices=RUNS)
    ap.add_argument("--judge", action="store_true")
    ap.add_argument("--touch", choices=("none", "local_gap"), required=True)
    ap.add_argument("--wall-touch", choices=("none", "local_gap", "mirror"), required=True)
    ap.add_argument("--arch", default="cpu")
    ap.add_argument("--threads", type=int, default=1)
    ap.add_argument("--out", default=str(common.HERE / "out"))
    a = ap.parse_args()
    import os
    os.makedirs(a.out, exist_ok=True)
    for k in a.run:
        run(k, a.touch, a.wall_touch, a.out, a.arch, a.threads)
    if a.judge:
        judge(a.touch, a.wall_touch, a.out)


if __name__ == "__main__":
    main()
