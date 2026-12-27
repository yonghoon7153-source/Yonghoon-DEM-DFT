"""Numbers behind the panels.  Scratch for the seminar figure; development data, no physics result."""
import glob, hashlib, json
import numpy as np
from compare_b1 import card, here, compare
from shape import shape_of, facing

FREE = 1e-4                                                        # GPa: 'the lid is free' in the engine


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def panels_of(name, bed, held, released, folder="run/out/beds"):
    """Porosity and solid fraction at the end of the hold and after the opening.
    Under load the bed is as high as the lid stands.  Opened, it is as high as the lid stood when it carried load for the last time."""
    fr = here(name, folder)
    h = [r for r in fr if r["phase"] == "hold"][-1]
    t = [r for r in fr if r["phase"] == "load"][-1]
    out = dict(target_reached={k: t[k] for k in ("steps", "lid_height_um", "p_lid_gpa", "p_floor_gpa", "porosity", "solid_fraction")},
               held={k: h.get(k) for k in ("steps", "lid_height_um", "p_lid_gpa", "p_floor_gpa", "porosity", "solid_fraction", "beyond_floor_pct", "beyond_lid_pct", "same_colour_nodes", "surface_points_lost", "am_share_inside")})
    u = [r for r in fr if r["phase"] == "unload"]
    if u and released is not None:
        loaded = [i for i, r in enumerate(u) if r["p_lid_gpa"] > FREE]
        i = loaded[-1] if loaded else 0
        nxt = u[min(i + 1, len(u) - 1)]
        z = 0.5 * (u[i]["lid_height_um"] + nxt["lid_height_um"])
        A = bed.lx * bed.ly
        det = released.det
        solid = float((bed.body_pvol[bed.body] * det).sum() * bed.lx ** 3)
        top = lambda s: float(max(np.percentile(s.x[bed.is_am[bed.body], 2], 99.5), np.percentile(s.x[~bed.is_am[bed.body], 2], 99.5)))
        back = top(released) / top(held)
        under = lambda f: next(r for i, r in enumerate(u) if all(q["p_lid_gpa"] < f * 0.30 for q in u[i:]))
        out["opening"] = {**{f"lid_pressure_stays_under_{100 * f:g}_pct_of_0.30_GPa": dict(lid_height_um=under(f)["lid_height_um"], rise_pct=100 * (under(f)["lid_height_um"] / h["lid_height_um"] - 1), porosity=under(f)["porosity"]) for f in (0.10, 0.01)},
                          "energy_at_the_end_of_the_hold_GPa_x_lx3": dict(work_of_the_lid=h["w_lid"], elastic_in_the_grains=h["e_elastic"], remainder_of_the_account=h["remainder"], words="a negative remainder means that energy was made")}
        out["released"] = dict(steps=u[-1]["steps"], bed_height_um=z, lid_height_at_the_end_um=u[-1]["lid_height_um"], porosity=1 - bed.volume0.sum() / (A * z), solid_fraction=solid / (A * z),
                               springback_pct_from_the_lid=100 * (z / h["lid_height_um"] - 1), springback_pct_from_the_points=100 * (back - 1),
                               porosity_with_the_height_from_the_points=1 - bed.volume0.sum() / (A * h["lid_height_um"] * back), lid_pressure_at_the_end_gpa=u[-1]["p_lid_gpa"], same_colour_nodes=u[-1]["same_colour_nodes"])
    return out


def shapes(S, bed):
    """[least, median, largest] over the grains.  sphericity: 1 = ball (surface of the ball of the same volume / surface of the grain); longest_over_shortest: half axes of the mass."""
    out = {}
    lo = np.arange(-0.5, 2.0, 0.25)
    for k, s in S.items():
        q = {name: [shape_of(s, b) for b in np.flatnonzero(m)] for name, m in (("AM", bed.is_am), ("SE", ~bed.is_am))}
        g, a = facing(s)
        out[k] = dict(**{f"{name}_{m}": [round(float(f([r[m] for r in v])), 3) for f in (np.min, np.median, np.max)] for name, v in q.items() for m in v[0]},
                      SE_surface_touching_a_neighbour=round(float(a[g < 0.25].sum() / a.sum()), 3), SE_surface_by_distance_to_the_next_grain={f"{q:g} to {q + 0.25:g} cells": round(float(a[(g >= q) & (g < q + 0.25)].sum() / a.sum()), 3) for q in lo},
                      median_distance_of_SE_surface_within_2_cells_um=round(float(np.sort(g[g < 2])[np.searchsorted(np.cumsum(a[g < 2][np.argsort(g[g < 2])]), 0.5 * a[g < 2].sum())] * bed.cell), 3) if (g < 2).any() else None,
                      surface_points_left_out=int(s.left_out.sum()))
    return out


def surface_check(S, bed):
    """Volume inside the drawn surface against the volume the engine carries in the points of the same grain."""
    out = {}
    for k, s in S.items():
        r = np.array([s.volume(b) for b in range(bed.n)]) / bed.volume0
        if s.steps:
            r = r / np.array([s.det[bed.pts_of[b]].mean() for b in range(bed.n)])
        out[k] = dict(least=round(float(r.min()), 3), median=round(float(np.median(r)), 3), most=round(float(r.max()), 3))
    return out
