"""All of it: states, ranking of the cuts, figures, numbers.json.  Scratch for the seminar figure; DEVELOPMENT_DATA_ONLY, physics_result false.

  python3 finish.py rank                         table of the cuts, contact sheet of the best ones
  python3 finish.py draw AXIS AT X0              figures and numbers.json for one cut (AXIS 0: plane x = AT, 1: plane y = AT; X0: where the window starts on the periodic side)
"""
import glob, hashlib, json, os, sys
import numpy as np
from PIL import Image
from grains import Bed, State, area, FAR
from cuts import shares
from choose import table, ranked, sheet
from compose import figure_a, figure_a_grid, figure_b, side_by_side
from figure import give_shades
from bed_numbers import panels_of, shapes, surface_check, compare, card, here, sha

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = HERE + "/run/out/beds"
REPO = "<리포>"
NAMES = dict(old="old06", new="new06")


def state_file(name, phase):
    f = sorted(glob.glob(f"{RUN}/{name}.part*.state_end_{phase}.npz"))
    return f[-1] if f else None


def load():
    bed = Bed(HERE + "/bed06_s101.npz")
    S = dict(poured=State(bed))
    for r, name in NAMES.items():
        for c, phase in (("held", "hold"), ("released", "unload")):
            S[f"{r}_{c}"] = State(bed, state_file(name, phase))
    return bed, S


def save_states(bed, S):
    os.makedirs(HERE + "/states", exist_ok=True)
    kind = np.array(["AM" if q else "SE" for q in bed.is_am])
    for k, s in S.items():
        np.savez_compressed(f"{HERE}/states/{k}.npz", x_um=s.x.astype(np.float32), grain=bed.body.astype(np.int16), grain_material=kind, surface_um=s.mx.astype(np.float32), surface_grain=bed.mbody.astype(np.int16),
                            surface_point_far_from_its_grain=(s.far > FAR), lid_height_um=s.lid, step=s.steps, box_um=np.array([bed.lx, bed.ly]), grain_radius_as_poured_um=bed.radius_um, cell_um=bed.cell,
                            note=np.array("height above the floor in the third column; every grain in one piece, so x and y may lie outside 0..4 um (periodic sides)"))


def window(S, axis, at, keys):
    """Where to open the periodic picture: the place at which the least grain is cut through (sum over the panels of the height of grains there)."""
    W, best = S[keys[0]].bed.period[1 - axis], []
    for x0 in np.arange(0, W, 0.05):
        cut = 0.0
        for k in keys:
            s = S[k]
            for b in range(s.bed.n):
                for q in s.loops(b, axis, at):
                    for sh in (-W, 0, W):
                        x = q[:, 0] + sh - x0
                        i = np.flatnonzero(np.sign(x) != np.sign(np.roll(x, -1)))
                        if len(i) >= 2:
                            z = q[i, 1]
                            cut += float(np.ptp(z)) * (1.5 if s.bed.is_am[b] else 1.0)
        best.append((round(cut, 3), round(float(x0), 3)))
    return sorted(best)


def rank():
    bed = Bed(HERE + "/bed06_s101.npz")
    S = dict(poured=State(bed), old_held=State(bed, state_file(NAMES["old"], "hold")), new_held=State(bed, state_file(NAMES["new"], "hold")))
    mean, rows = ranked(table(S))
    json.dump(dict(mean=mean, rows=rows), open(HERE + "/cuts_ranked.json", "w"), indent=0)
    print("mean over all cuts", json.dumps({k: {m: round(v, 4) for m, v in q.items()} for k, q in mean.items()}))
    for i, r in enumerate(rows[:14]):
        print(i, "xy"[r["axis"]], r["at"], "off", r["off"], {k: (r[k]["empty"], r[k]["am"], r[k]["am_large"], r[k]["se_grains"]) for k in ("poured", "old_held", "new_held")})
    pick, seen = [], []
    for r in rows:                                                       # neighbours of a plane already picked show nearly the same
        if all(not (r["axis"] == q["axis"] and abs(r["at"] - q["at"]) < 0.18) for q in pick):
            pick.append(r)
        if len(pick) == 7:
            break
    sheet(S, pick, ["poured", "old_held", "new_held"], HERE + "/cuts_sheet.png")
    for r in pick:
        print("xy"[r["axis"]], r["at"], "window", window(S, r["axis"], r["at"], ("old_held", "new_held"))[:3])


def draw(axis, at, x0):
    bed, S = load()
    save_states(bed, S)
    num = {r: panels_of(NAMES[r], bed, S[f"{r}_held"], S[f"{r}_released"]) for r in NAMES}
    por = dict(poured=1 - bed.volume0.sum() / (bed.lx * bed.ly * bed.lid0), **{f"{r}_{c}": num[r][c]["porosity"] for r in NAMES for c in ("held", "released")})
    words = {k: f"Porosity {100 * v:.0f} %" for k, v in por.items()} | dict(old="Old contact rule", new="New contact rule")
    order = ("poured", "old_held", "old_released", "new_held", "new_released")
    pairs = side_by_side([S[k] for k in order], axis, at)
    shades, least = give_shades([b for b in range(bed.n) if not bed.is_am[b]], pairs)
    seen = sorted({b for k in order for b in shares(S[k], axis, at, S[k].lid)["grains"] if not bed.is_am[b]})
    cut = (axis, at, x0)
    for f, stem in ((figure_a, "figA_bed_old_new"), (figure_a_grid, "figA_bed_old_new_2x3"), (figure_b, "figB_bed_held")):
        sh = f(S, cut, shades, words, seen)
        print(stem, "cm", round(sh.w, 2), "x", round(sh.h, 2))
        sh.save(f"{HERE}/{stem}")
        im = Image.open(f"{HERE}/{stem}.png")
        im.resize((im.width // 2, im.height // 2), Image.LANCZOS).save(f"{HERE}/run/tmp/{stem}_half.png")
    ranks = json.load(open(HERE + "/cuts_ranked.json"))
    here_ = {k: shares(S[k], axis, at, S[k].lid if "released" not in k else num[k[:3]]["released"]["bed_height_um"]) for k in order}
    receipts = {r: json.load(open(f"{RUN}/{NAMES[r]}.json")) for r in NAMES}
    clocks = {r: json.load(open(f"{HERE}/run/out/clock/{NAMES[r]}.json")) for r in NAMES}
    b1 = {}
    for r, n in NAMES.items():
        c = card(n)[-1]
        q = num[r]["held"]
        b1[n] = dict(block_1={k: c[k] for k in ("steps", "p_lid_gpa", "lid_height_um", "porosity", "solid_fraction")}, here={k: q[k] for k in ("steps", "p_lid_gpa", "lid_height_um", "porosity", "solid_fraction")},
                     difference_of_the_solid_fraction=q["solid_fraction"] - c["solid_fraction"], within_0_01=abs(q["solid_fraction"] - c["solid_fraction"]) < 0.01, step_by_step=compare(n))
    p0 = receipts["new"]["parts"][0]
    doc = dict(
        label="DEVELOPMENT_DATA_ONLY / SUYOUNG3D_ENGINE_V2 / SEMINAR_FIGURE_20261227", physics_result=False,
        bed=dict(what="small composite bed of GPU block 1 (new06, old06), pressed again on the processor", active_material_grains=4, active_material_diameter_um=2.0, electrolyte_grains=24, electrolyte_diameter_um=1.0, seed=101,
                 box_um=[bed.lx, bed.ly], sides="periodic", start_height_um=bed.lid0, pack_sha256=str(bed.pack), material_points=len(bed.x), surface_points=len(bed.mx),
                 start="grains placed at random without touching, no gravity: not a settled powder"),
        grid=dict(cells_per_electrolyte_grain=6, cell_um=bed.cell, nodes=receipts["new"]["grid"]),
        materials={k: v for k, v in p0["settings"].items() if k.startswith("material_")}, friction_AM_SE_by_material=p0["settings"]["friction"], friction_words="AM-AM 0.25, AM-SE 0.25, SE-SE 0; floor and lid without friction",
        lid=dict(target_gpa=0.30, speed="0.0025 x pressure wave speed of the electrolyte, a quarter of it from 0.75 x target on", hold_steps=num["new"]["held"]["steps"] - num["new"]["target_reached"]["steps"], damping_hold=0.05, damping_opening=0.05),
        rules=dict(old="contact step of the old program (contact_rule legacy_pairwise, touch none, wall touch none; run with gpu2_run.py bed --old-rule as in block 1): grains push on each other as soon as they share a grid node; velocity fields given out once at the start",
                   new="contact step of engine v2 (simultaneous, touch local_gap, wall touch local_gap): grains push on each other only when their surfaces meet"),
        porosity_words="1 - grain volume before pressing / volume between floor and lid.  After the opening: height of the lid when it carried load for the last time.  solid_fraction counts the grains as compressed",
        panels=dict(poured=dict(porosity=por["poured"], solid_fraction=1 - por["poured"], lid_height_um=bed.lid0, steps=0), **{f"{r}_{c}": num[r][c] for r in NAMES for c in ("held", "released")}, **{f"{r}_target_reached": num[r]["target_reached"] for r in NAMES}),
        opening={r: num[r]["opening"] for r in NAMES},
        printed=words, against_block_1=b1,
        block_1_solid_fraction_by_grid=dict(cells_per_electrolyte_grain=[6, 8, 12, 16], old=[0.648, 0.696, 0.742, None], new=[0.879, 0.853, 0.849, 0.849], source="docs/data/suyoung_3d_gpu2_b1_436469_20261223/README.md"),
        limits=["28 grains, 6 cells per electrolyte grain, one packing, one cut: a picture of the two rules, not a porosity to quote",
                "the old rule's porosity depends on the grid (block 1: solid fraction 0.648 / 0.696 / 0.742 at 6 / 8 / 12 cells); the new rule's hardly from 8 cells on",
                "the electrolyte grains of the old bed are not round: they are as deformed as those of the new one (see shape); what differs is that they do not touch",
                "after the opening with the old rule the lid came free only 41 % higher: grains pushed apart, not springback; its 54 % depends on when the lid is called free (39 % at a tenth of the pressure, 46 % at a hundredth), that of the new rule hardly (13, 14, 15 %)",
                "no gravity, no cohesion; electrolyte friction 0 and yield stress 0.30 GPa as in block 1, not the value found later for the pure electrolyte",
                "the lid pressure sags from 0.30 to 0.28 GPa during the short hold, as in block 1",
                "ragged edges and the thin spikes of some electrolyte grains in the old bed are in the material points too; their cause was not looked into"],
        runs={NAMES[r]: dict(status=receipts[r]["status"], parts=len(receipts[r]["parts"]), steps=receipts[r]["parts"][-1]["last_step"], wall_s=sum(p["wall_s"] for p in receipts[r]["parts"]), s_per_step=receipts[r]["parts"][-1]["s_per_step"], cpu_threads=receipts[r]["parts"][-1]["cpu_threads"],
                             schedule=receipts[r]["parts"][-1]["schedule"], transfer=clocks[r]["transfer"], fast_math=clocks[r]["fast_math"]) for r in NAMES},
        cut=dict(plane=f"{'xy'[axis]} = {at} um", window_starts_um=x0, why="place in a ranking by likeness to the whole bed (empty, AM and SE share of the cut against the mean of all 160 cuts, worse of the two pressed beds; cuts with two large AM sections and five SE grains or more come first)",
                 place_of_160=1 + next(i for i, q in enumerate(ranks["rows"]) if q["axis"] == axis and abs(q["at"] - at) < 1e-6), largest_departure_from_the_mean=next(q["off"] for q in ranks["rows"] if q["axis"] == axis and abs(q["at"] - at) < 1e-6),
                 first_place=dict(plane=f"{'xy'[ranks['rows'][0]['axis']]} = {ranks['rows'][0]['at']} um", largest_departure_from_the_mean=ranks["rows"][0]["off"], why_not="cuts through the ragged rim of one electrolyte grain of the old bed (5 pieces under 0.03 um2)"),
                 shares_of_this_cut=here_, mean_shares_of_all_cuts=ranks["mean"],
                 words="empty share of the drawn surfaces is a little larger than the porosity: overlapping surfaces and what reaches behind floor and lid count once or not at all"),
        shape=shapes(S, bed), surface_volume_over_engine_volume=surface_check(S, bed), least_colour_distance_of_neighbours_lab=least,
        code=dict(engine_sha256=sha(REPO + "/scripts/suyoung_3d_engine_v2.py"), runner_sha256=sha(REPO + "/scripts/suyoung_3d_engine_gpu2_run.py"), repository_commit="b18725934",
                  engine_of_block_1_sha256="39245fcc429d49211950a4f3fa26f7d5b10c79b1805a73975cb06708695bdf95", words="the engine file has since got a choice of the transfer; 'single' (used here) is that of block 1", versions=["Python 3.10.20", "NumPy 1.26.4", "Taichi 1.7.3", "x64 processor"]),
        states={k: f"states/{k}.npz" for k in order}, figures=["figA_bed_old_new", "figA_bed_old_new_2x3", "figB_bed_held"])
    json.dump(doc, open(HERE + "/numbers.json", "w"), indent=1, ensure_ascii=False)
    print(json.dumps(words, ensure_ascii=False))


if __name__ == "__main__":
    os.chdir(HERE)
    if sys.argv[1] == "rank":
        rank()
    else:
        draw(int(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]))
