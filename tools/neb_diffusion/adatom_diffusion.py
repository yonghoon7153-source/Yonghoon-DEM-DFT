#!/usr/bin/env python3
"""Adatom surface-diffusion barrier — binding-site discovery + CI-NEB (MLIP).

Robust replacement for hand-picked NEB endpoints, written after 4 failed
Li3N attempts that all produced "downhill-into-valley" profiles (interior
image lower than the endpoints → the chosen endpoints were NOT true minima).

The fix: never guess endpoints. Discover the TRUE adatom binding sites by
relaxing the adatom from a grid of starting positions, cluster the relaxed
positions into unique sites, then run CI-NEB only between adjacent TRUE
minima. A valley-detector flags any residual pathology.

Reference (Kim & Cui, ACS Nano 2023, 17, 3168; Li3N(001)):
    adatom binding ≈ -3.44 eV (near surface N),  diffusion barrier 0.133 eV.
    LiC6/graphene Li adatom: ~0.2-0.3 eV (literature).

Stages (each checkpoints to OUTDIR so you can resume / inspect):
  relax  : relax the bare slab (bottom layers frozen)
  sites  : grid-relax the adatom → cluster → unique binding sites + energies
  neb    : CI-NEB between two chosen adjacent sites → barrier + valley check

Usage:
  python3 adatom_diffusion.py relax --slab li3n_001_init.xyz --out li3n_run \\
      --freeze_frac 0.5 --device cuda
  python3 adatom_diffusion.py sites --out li3n_run --adatom Li \\
      --height 1.8 --grid 5 --device cuda
  python3 adatom_diffusion.py neb   --out li3n_run --site_a 0 --site_b 1 \\
      --images 7 --device cuda
  python3 adatom_diffusion.py neb   --out li3n_run --site_a 0 --site_b 0 \\
      --image_b 1 0 ...          hop to the copy of the site in the next cell
  python3 adatom_diffusion.py --selftest     (ase + EMT, no UMA, under a minute)

Fixed 2026-12-24 (review GY; the reproduction is kb/reviews/claude_GY_repro_2026_12_24):
  - site_N.xyz now holds the RELAXED slab + adatom. It used to be the bare slab
    with the adatom dropped at its relaxed position, so with a free substrate the
    end points were too high and the barrier too low (0.026 eV on a gold toy).
    With --rigid nothing changes.
  - in-plane distances are true minimum images. Rounding the fractional
    coordinates gave 5.61 A for 3.80 A in a 60-degree cell.
  - sites are merged in 3D: two sites above each other stay two sites.
  - hops to the periodic copies of a site are listed and can be run.
  - relaxations that did not converge are left out and counted; a NEB that did
    not converge says so in the file and ends with code 3.

What this tool cannot do: a vacancy as the carrier, the percolation height of the
hop network, D3 on top of the MLIP, two walls held at a fixed gap. It finds only
the sites its start grid falls into, and a NEB only the path near the straight line.
"""
import argparse
import json
import os
import sys
from pathlib import Path
if sys.argv[1:] == ["--selftest"]:          # small matrices: many BLAS threads only wait for each other
    os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np


# --------------------------------------------------------------------------
# MLIP calculator
# --------------------------------------------------------------------------
def make_predictor(model="uma-s-1p1", device="cuda"):
    from fairchem.core import pretrained_mlip
    return pretrained_mlip.get_predict_unit(model, device=device)


def calc_from(predictor, task="oc20"):
    from fairchem.core.calculate.ase_calculator import FAIRChemCalculator
    return FAIRChemCalculator(predictor, task_name=task)


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------
def bottom_frozen_indices(atoms, freeze_frac, exclude_top_n=0):
    """Indices of slab atoms with z below z_min + freeze_frac*(z_max-z_min).
    exclude_top_n: ignore the topmost N atoms when measuring the slab span
    (used when an adatom is already present)."""
    z = atoms.positions[:, 2]
    if exclude_top_n > 0:
        order = np.argsort(z)
        span_idx = order[:-exclude_top_n]
    else:
        span_idx = np.arange(len(atoms))
    zmin, zmax = z[span_idx].min(), z[span_idx].max()
    zt = zmin + freeze_frac * (zmax - zmin)
    return [i for i in range(len(atoms)) if z[i] < zt], zmin, zmax, zt


def mic_vec(p, q, cell):
    """Vector p - q with the shortest in-plane periodic image; z is not periodic."""
    from ase.geometry import find_mic
    d = np.asarray(p, float)[:3] - np.asarray(q, float)[:3]
    v = find_mic([[d[0], d[1], 0.0]], np.asarray(cell, float),
                 pbc=[True, True, False])[0][0]
    return np.array([v[0], v[1], d[2]])


def pbc_xy_dist(p, q, cell):
    """Minimum-image in-plane distance between two cartesian points."""
    return float(np.linalg.norm(mic_vec([*p[:2], 0.0], [*q[:2], 0.0], cell)[:2]))


def site_dist(p, q, cell):
    """Distance between two sites: shortest in-plane image and the height difference."""
    return float(np.linalg.norm(mic_vec(p, q, cell)))


def hop_list(sites, cell, cutoff):
    """Every hop shorter than cutoff between a site and any periodic copy of a site.
    b sits at pos_b + i*a1 + j*a2 for image = [i, j]; each hop is listed once."""
    cell, out = np.asarray(cell, float), []
    # far enough for any cell shape: the height of the cell over each edge
    n = [int(np.ceil(cutoff / abs(np.linalg.det(cell[:2, :2])) * np.linalg.norm(cell[1 - k, :2]))) + 1
         for k in (0, 1)]
    for a in range(len(sites)):
        for b in range(a, len(sites)):
            for i in range(-n[0], n[0] + 1):
                for j in range(-n[1], n[1] + 1):
                    if a == b and (i, j) <= (0, 0):
                        continue          # itself, or the same hop walked backwards
                    d = (np.asarray(sites[b]["pos"]) + i * cell[0] + j * cell[1]
                         - np.asarray(sites[a]["pos"]))
                    if np.linalg.norm(d) < cutoff:
                        out.append({"a": a, "b": b, "image": [i, j],
                                    "dist_A": float(np.linalg.norm(d)),
                                    "dist_xy_A": float(np.linalg.norm(d[:2]))})
    return sorted(out, key=lambda h: h["dist_A"])


def cluster_sites(results, cell, tol):
    """Merge converged relaxed positions closer than tol (3D) into sites;
    each site keeps the number of its lowest member in results."""
    clusters = []
    for k in sorted((k for k, r in enumerate(results) if r["converged"]),
                    key=lambda k: results[k]["E_eV"]):
        r = results[k]
        for c in clusters:
            if site_dist(r["adatom_pos"], c["pos"], cell) < tol:
                c["members"].append(k)
                break
        else:                               # lowest first, so the first member is the lowest
            clusters.append({"members": [k], "best": k, "E_min": r["E_eV"],
                             "pos": r["adatom_pos"]})
    return clusters


# --------------------------------------------------------------------------
# stage: relax bare slab
# --------------------------------------------------------------------------
def stage_relax(args):
    from ase.io import read, write
    from ase.optimize import BFGS
    from ase.constraints import FixAtoms

    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    slab = read(args.slab)
    frozen, zmin, zmax, zt = bottom_frozen_indices(slab, args.freeze_frac)
    print(f"[relax] {len(slab)} atoms, slab z=[{zmin:.2f},{zmax:.2f}], "
          f"freeze z<{zt:.2f} → {len(frozen)} frozen")
    slab.set_constraint(FixAtoms(indices=frozen))
    pred = make_predictor(args.model, args.device)
    slab.calc = calc_from(pred, args.task)
    e0 = slab.get_potential_energy()
    print(f"[relax] E_init = {e0:.4f} eV")
    opt = BFGS(slab, logfile=str(out / "relax_slab.log"),
               trajectory=str(out / "relax_slab.traj"))
    ok = bool(opt.run(fmax=args.fmax, steps=args.max_steps))
    e1 = slab.get_potential_energy()
    write(str(out / "slab_relaxed.xyz"), slab)
    meta = {"n_atoms": len(slab), "E_slab_eV": float(e1),
            "E_before": float(e0), "frozen_indices": frozen,
            "z_top": float(slab.positions[:, 2].max()),
            "freeze_frac": args.freeze_frac, "fmax": args.fmax,
            "converged": ok}
    (out / "slab_meta.json").write_text(json.dumps(meta, indent=2))
    if not ok:
        raise SystemExit(f"[relax] NOT CONVERGED after {args.max_steps} steps "
                         f"(fmax {args.fmax}) - raise --max_steps")
    print(f"[relax] E_slab = {e1:.4f} eV (ΔE={e1-e0:.4f}) → {out/'slab_relaxed.xyz'}")


# --------------------------------------------------------------------------
# stage: discover binding sites
# --------------------------------------------------------------------------
def stage_sites(args):
    from ase import Atom
    from ase.io import read, write
    from ase.optimize import BFGS
    from ase.constraints import FixAtoms

    out = Path(args.out)
    slab = read(str(out / "slab_relaxed.xyz"))
    meta = json.loads((out / "slab_meta.json").read_text())
    if not meta.get("converged", True):
        raise SystemExit("[sites] the bare slab did not converge - rerun relax")
    frozen = meta["frozen_indices"]
    if args.rigid:
        frozen = list(range(len(slab)))  # freeze entire substrate
        print(f"[sites] RIGID: all {len(frozen)} substrate atoms frozen")
    z_top = meta["z_top"]
    E_slab = meta["E_slab_eV"]
    cell = np.array(slab.cell)

    pred = make_predictor(args.model, args.device)

    # reference chemical potential for the adatom (single atom in a box) —
    # only affects absolute binding energy, not the diffusion barrier.
    mu = None
    if args.mu_ref_ev is not None:
        mu = args.mu_ref_ev

    print(f"[sites] grid {args.grid}x{args.grid} over surface cell, "
          f"adatom {args.adatom} at z_top+{args.height} Å")
    results, relaxed = [], []
    g = args.grid
    for i in range(g):
        for j in range(g):
            fa, fb = (i + 0.5) / g, (j + 0.5) / g
            xy = fa * cell[0] + fb * cell[1]
            ad = slab.copy()
            ad.append(Atom(args.adatom, (xy[0], xy[1], z_top + args.height)))
            ad.set_constraint(FixAtoms(indices=frozen))
            ad.calc = calc_from(pred, args.task)
            opt = BFGS(ad, logfile=None)
            ok = bool(opt.run(fmax=args.fmax, steps=args.max_steps))
            E = ad.get_potential_energy()
            pos = ad.positions[-1].copy()
            results.append({"start_frac": [fa, fb], "E_eV": float(E),
                            "adatom_pos": pos.tolist(), "converged": ok})
            relaxed.append(ad.copy())       # the whole relaxed structure
            print(f"  start({fa:.2f},{fb:.2f}) → xy=({pos[0]:.2f},{pos[1]:.2f}) "
                  f"z={pos[2]:.2f}  E={E:.4f}" + ("" if ok else "  NOT CONVERGED"))

    # cluster the relaxed adatom positions (PBC in the plane, height counts)
    tol = args.cluster_tol
    bad = sum(not r["converged"] for r in results)
    if bad:
        print(f"[sites] {bad} of {len(results)} starts did not converge - left out")
    clusters = cluster_sites(results, cell, tol)
    if not clusters:
        raise SystemExit("[sites] no start converged - raise --max_steps")

    e_global = clusters[0]["E_min"]
    print(f"\n[sites] {len(clusters)} unique binding site(s) "
          f"(cluster tol {tol} Å):")
    sites = []
    for k, c in enumerate(clusters):
        binding = (c["E_min"] - E_slab - mu) if mu is not None else None
        rel = c["E_min"] - e_global
        sites.append({
            "site_id": k, "pos": c["pos"], "E_eV": c["E_min"],
            "E_rel_to_global_eV": rel,
            "binding_eV": binding, "n_grid_hits": len(c["members"]),
        })
        bstr = f"binding={binding:.3f}" if binding is not None else "binding=n/a"
        print(f"  site {k}: xy=({c['pos'][0]:.2f},{c['pos'][1]:.2f}) z={c['pos'][2]:.2f}"
              f"  E_rel={rel:+.4f} eV  {bstr}  ({len(c['members'])} hits)")

    # save the relaxed slab+adatom of the lowest member of each site (NEB endpoints)
    for s, c in zip(sites, clusters):
        write(str(out / f"site_{s['site_id']}.xyz"), relaxed[c["best"]])

    # adjacency, periodic copies included
    print("\n[sites] adjacent site pairs (candidate hops; image = cell of b):")
    pairs = hop_list(sites, cell, args.hop_cutoff)
    for h in pairs:
        print(f"  hop {h['a']}→{h['b']} image {h['image']}: {h['dist_A']:.2f} Å  "
              f"(ΔE_site={sites[h['b']]['E_eV']-sites[h['a']]['E_eV']:+.4f} eV)")
    if not pairs:
        print(f"  none within {args.hop_cutoff} Å - the network is not connected "
              f"at this cutoff")

    (out / "sites.json").write_text(json.dumps(
        {"E_slab_eV": E_slab, "mu_ref_eV": mu, "adatom": args.adatom,
         "height": args.height, "grid": args.grid, "cluster_tol": tol,
         "n_not_converged": bad, "sites": sites, "hop_pairs": pairs,
         "all_grid_results": results}, indent=2))
    print(f"\n[sites] → {out/'sites.json'}  + site_*.xyz")
    if mu is None:
        print("  (binding energy n/a — pass --mu_ref_ev <E_Li_metal_per_atom> "
              "to compare with reference -3.44 eV)")


# --------------------------------------------------------------------------
# stage: CI-NEB between two true sites
# --------------------------------------------------------------------------
def stage_neb(args):
    from ase.io import read, write
    from ase.mep import NEB
    from ase.optimize import BFGS, FIRE
    from ase.constraints import FixAtoms

    out = Path(args.out)
    meta = json.loads((out / "slab_meta.json").read_text())
    frozen = meta["frozen_indices"]
    init = read(str(out / f"site_{args.site_a}.xyz"))
    final = read(str(out / f"site_{args.site_b}.xyz"))
    if args.rigid:
        frozen = list(range(len(init) - 1))  # all but adatom (last)
        print(f"[neb] RIGID: all {len(frozen)} substrate atoms frozen")
    print(f"[neb] {args.site_a}→{args.site_b}, {args.images} images")
    name = f"{args.site_a}_{args.site_b}"
    if args.image_b is None and args.site_a == args.site_b:
        raise SystemExit("[neb] a hop from a site to itself needs --image_b I J "
                         "(see hop_pairs in sites.json)")
    if args.image_b is not None:
        name += "_image_%d_%d" % tuple(args.image_b)

    from ase.constraints import FixedPlane
    ad_idx = len(init) - 1  # adatom is last atom
    images = [init.copy() for _ in range(args.images - 1)] + [final.copy()]
    for im in images:
        cons = [FixAtoms(indices=frozen)]
        if args.constrain_z:
            # adatom may move only in xy (z pinned) → no incorporation dive,
            # NEB still finds the curved in-plane minimum-energy path
            cons.append(FixedPlane(ad_idx, direction=[0, 0, 1]))
        im.set_constraint(cons)
    neb = NEB(images, k=args.spring_k, climb=False, method="improvedtangent",
              allow_shared_calculator=False)
    neb.interpolate(mic=True, apply_constraint=False)
    if args.image_b is not None:            # mic would fold this hop back onto the nearest copy
        c = np.array(init.cell)
        step = (final.positions[ad_idx] + args.image_b[0] * c[0] + args.image_b[1] * c[1]
                - init.positions[ad_idx])
        for k, im in enumerate(images):
            im.positions[ad_idx] = init.positions[ad_idx] + step * k / (args.images - 1)
    if args.constrain_z:
        # force all interpolated images to the endpoint adatom height
        z_ad = init.positions[ad_idx, 2]
        for im in images:
            im.positions[ad_idx, 2] = z_ad
        print(f"[neb] adatom z constrained to {z_ad:.2f} Å (planar diffusion)")

    pred = make_predictor(args.model, args.device)
    for im in images:
        im.calc = calc_from(pred, args.task)

    Opt = BFGS if args.optimizer == "bfgs" else FIRE
    # Phase 1: regular
    print(f"[neb] phase 1 (regular, max {args.steps1})")
    opt = Opt(neb, logfile=str(out / "neb.log"),
              trajectory=str(out / "neb.traj"))
    opt.run(fmax=args.fmax, steps=args.steps1)
    # Phase 2: climbing image
    print(f"[neb] phase 2 (CI, max {args.steps2})")
    neb.climb = True
    opt = Opt(neb, logfile=str(out / "neb.log"),
              trajectory=str(out / "neb.traj"))
    ok = bool(opt.run(fmax=args.fmax, steps=args.steps2))

    energies = [im.get_potential_energy() for im in images]
    e0 = energies[0]
    rel = [e - e0 for e in energies]
    imax = int(np.argmax(rel))
    barrier_fwd = rel[imax] - rel[0]
    barrier_rev = rel[imax] - rel[-1]
    interior_min = min(rel[1:-1]) if args.images > 2 else 0.0

    # valley detector
    valley = interior_min < min(rel[0], rel[-1]) - args.valley_tol
    asym = abs(rel[0] - rel[-1])

    print(f"\n[neb] === profile ===")
    for i, r in enumerate(rel):
        mark = " ← TS" if i == imax else ""
        print(f"  img {i}: {r:+.4f} eV{mark}")
    print(f"\n  forward barrier : {barrier_fwd:.4f} eV")
    print(f"  reverse barrier : {barrier_rev:.4f} eV")
    print(f"  endpoint asym   : {asym:.4f} eV")
    if valley:
        vidx = 1 + int(np.argmin(rel[1:-1]))
        print(f"  ⚠ VALLEY DETECTED: interior img {vidx} ({interior_min:+.4f}) "
              f"below endpoints → endpoints are NOT true minima.")
        print(f"     → re-run 'sites' (finer grid) or add the valley image as a "
              f"new site and NEB to it.")
    else:
        print(f"  ✓ no valley")

    write(str(out / f"neb_path_{name}.xyz"), images)
    res = {"site_a": args.site_a, "site_b": args.site_b, "image_b": args.image_b,
           "converged": ok,
           "n_images": args.images, "energies_eV": energies,
           "rel_energies_eV": rel, "barrier_fwd_eV": barrier_fwd,
           "barrier_rev_eV": barrier_rev, "ts_image": imax,
           "endpoint_asymmetry_eV": asym, "valley_detected": bool(valley),
           "interior_min_eV": interior_min, "fmax": args.fmax,
           "model": args.model, "task": args.task}
    (out / f"neb_result_{name}.json").write_text(json.dumps(res, indent=2))
    print(f"\n[neb] → neb_result_{name}.json")
    if not ok:
        print(f"[neb] NOT CONVERGED after {args.steps2} climbing steps (fmax {args.fmax}) - "
              f"the numbers above are not a barrier; raise --steps2")
        raise SystemExit(3)


# --------------------------------------------------------------------------
# stage: DRAG scan (reference method — adatom xy pinned along path, substrate
# relaxed). Robust when the adatom would otherwise incorporate into the slab,
# which makes free NEB collapse. Matches Kim & Cui's "threshold energies
# needed to adsorb Li adatom across the diffusion pathway".
# --------------------------------------------------------------------------
def stage_drag(args):
    from ase import Atom
    from ase.io import read, write
    from ase.optimize import BFGS
    from ase.constraints import FixAtoms, FixedLine

    out = Path(args.out)
    meta = json.loads((out / "slab_meta.json").read_text())
    frozen = list(meta["frozen_indices"])
    A = read(str(out / f"site_{args.site_a}.xyz"))
    B = read(str(out / f"site_{args.site_b}.xyz"))
    if args.rigid:
        frozen = list(range(len(A) - 1))  # all substrate atoms
        print(f"[drag] RIGID: all {len(frozen)} substrate atoms frozen")
    posA = A.positions[-1].copy()
    posB = B.positions[-1].copy()
    z_ads = args.ad_z if args.ad_z is not None else float(posA[2])
    dxy = mic_vec(posB, posA, np.array(A.cell))[:2]   # nearest copy of B
    slab = A[:-1]  # substrate only (adatom is last)
    ad_idx = len(slab)
    print(f"[drag] {args.site_a}→{args.site_b}, {args.n_points} points, "
          f"adatom z={'relaxed-in-z' if args.relax_z else f'fixed {z_ads:.2f}'}")
    print(f"[drag] xyA=({posA[0]:.2f},{posA[1]:.2f}) xyB=({posB[0]:.2f},{posB[1]:.2f})  "
          f"dist={np.hypot(*dxy):.2f} Å")

    pred = make_predictor(args.model, args.device)
    energies, zs, xys, conv = [], [], [], []
    for k in range(args.n_points):
        t = k / (args.n_points - 1)
        xy = posA[:2] + t * dxy
        atoms = slab.copy()
        atoms.append(Atom(args.adatom, (xy[0], xy[1], z_ads)))
        if args.relax_z:
            # adatom may move only along z (xy pinned); substrate free
            cons = [FixAtoms(indices=frozen),
                    FixedLine(ad_idx, direction=[0, 0, 1])]
        else:
            # adatom fully pinned (xyz); substrate free — rigid "threshold E"
            cons = [FixAtoms(indices=frozen + [ad_idx])]
        atoms.set_constraint(cons)
        atoms.calc = calc_from(pred, args.task)
        opt = BFGS(atoms, logfile=None)
        conv.append(bool(opt.run(fmax=args.fmax, steps=args.max_steps)))
        E = atoms.get_potential_energy()
        energies.append(E); zs.append(float(atoms.positions[-1, 2]))
        xys.append([float(xy[0]), float(xy[1])])
        print(f"  pt {k}/{args.n_points-1} t={t:.2f} xy=({xy[0]:.2f},{xy[1]:.2f}) "
              f"z={atoms.positions[-1,2]:.2f}  E={E:.4f}"
              + ("" if conv[-1] else "  NOT CONVERGED"))

    e0 = energies[0]
    rel = [e - e0 for e in energies]
    imax = int(np.argmax(rel))
    barrier_fwd = rel[imax] - rel[0]
    barrier_rev = rel[imax] - rel[-1]
    asym = abs(rel[0] - rel[-1])
    print(f"\n[drag] === profile ===")
    for k, r in enumerate(rel):
        mark = " ← max" if k == imax else ""
        print(f"  pt {k}: {r:+.4f} eV  (z={zs[k]:.2f}){mark}")
    print(f"\n  forward barrier : {barrier_fwd:.4f} eV")
    print(f"  reverse barrier : {barrier_rev:.4f} eV")
    print(f"  endpoint asym   : {asym:.4f} eV")
    # diving check: did the adatom drop far below its start height?
    if min(zs) < z_ads - args.dive_tol:
        print(f"  ⚠ adatom dropped to z={min(zs):.2f} (start {z_ads:.2f}) — "
              f"incorporation leaking in; use rigid mode (omit --relax_z) or raise floor")
    else:
        print(f"  ✓ adatom stayed on surface (z {min(zs):.2f}–{max(zs):.2f})")

    res = {"mode": "drag", "converged": conv, "relax_z": args.relax_z, "site_a": args.site_a,
           "site_b": args.site_b, "n_points": args.n_points, "z_ads": z_ads,
           "energies_eV": energies, "rel_energies_eV": rel, "z_path": zs,
           "xy_path": xys, "barrier_fwd_eV": barrier_fwd,
           "barrier_rev_eV": barrier_rev, "endpoint_asymmetry_eV": asym,
           "max_point": imax, "model": args.model, "task": args.task}
    (out / f"drag_result_{args.site_a}_{args.site_b}.json").write_text(
        json.dumps(res, indent=2))
    print(f"\n[drag] → drag_result_{args.site_a}_{args.site_b}.json")
    if not all(conv):
        print(f"[drag] {conv.count(False)} of {len(conv)} points did NOT CONVERGE - "
              f"the numbers above are not a barrier; raise --max_steps")
        raise SystemExit(3)


# --------------------------------------------------------------------------
# selftest — ase + EMT on toy metals; no UMA. Numbers are only for the code path.
# --------------------------------------------------------------------------
def selftest():
    import contextlib
    import io
    import itertools
    import tempfile
    from ase.build import fcc100
    from ase.calculators.emt import EMT
    from ase.io import read, write
    from ase.mep import NEB
    from ase.optimize import BFGS
    global make_predictor, calc_from
    kept = make_predictor, calc_from
    make_predictor, calc_from = (lambda *a, **k: None), (lambda *a, **k: EMT())
    bad, n = [], 0

    def chk(ok, what):
        nonlocal n
        n += 1
        if not ok:
            bad.append(what)

    def code(fn, a):
        """(exit code or message, printed text) — 0 when the stage simply returned."""
        txt = io.StringIO()
        with contextlib.redirect_stdout(txt):
            try:
                fn(a)
                return 0, txt.getvalue()
            except SystemExit as e:
                return e.code, txt.getvalue()

    # 1. minimum image against brute force, in ordinary and skewed cells
    rng = np.random.default_rng(3)
    for ang in (90, 60, 120, 35):
        c = np.array([[9.0, 0, 0], [8.0 * np.cos(np.radians(ang)), 8.0 * np.sin(np.radians(ang)), 0], [0, 0, 30.0]])
        worst = 0.0
        for _ in range(60):
            p, q = (rng.random(3) @ c * 2 for _ in range(2))
            ref = min(np.linalg.norm((p - q + i * c[0] + j * c[1])[:2]) for i, j in itertools.product(range(-5, 6), repeat=2))
            worst = max(worst, abs(pbc_xy_dist(p, q, c) - ref))
        chk(worst < 1e-9, f"minimum image wrong in a {ang}-degree cell by {worst:.2f} A")
    c60 = np.array([[4.26 * 2, 0, 0], [4.26, 4.26 * 3 ** .5, 0], [0, 0, 30.0]])
    chk(abs(site_dist([0, 0, 0], [0, 0, 2.7], c60) - 2.7) < 1e-9, "height does not count in the site distance")

    # 2. merging: height, energy order, starts that did not converge
    r = [{"adatom_pos": [1, 1, 10.0], "E_eV": -1.0, "converged": True}, {"adatom_pos": [1.05, 1.05, 12.7], "E_eV": -3.0, "converged": True},
         {"adatom_pos": [1.1, 1.0, 10.1], "E_eV": -2.0, "converged": True}, {"adatom_pos": [5, 5, 10.0], "E_eV": -9.0, "converged": False}]
    cl = cluster_sites(r, np.diag([8.6, 8.6, 30.0]), 0.6)
    chk([c["best"] for c in cl] == [1, 2] and [len(c["members"]) for c in cl] == [1, 2], "merging of sites: %s" % cl)

    # 3. hops: a square net of one site has two hops at the short distance and two diagonal ones; a 60-degree net has three
    one = [{"pos": [0.3, 0.2, 5.0]}]
    sq = hop_list(one, np.diag([3.0, 3.0, 20.0]), 3.5)
    chk(sorted(h["image"] for h in sq) == [[0, 1], [1, 0]], "square net, short hops: %s" % sq)
    chk(len(hop_list(one, np.diag([3.0, 3.0, 20.0]), 4.5)) == 4, "square net with diagonals")
    chk(len(hop_list(one, np.array([[3.0, 0, 0], [1.5, 1.5 * 3 ** .5, 0], [0, 0, 20.0]]), 3.2)) == 3, "60-degree net")
    two = hop_list([{"pos": [0, 0, 5.0]}, {"pos": [1.5, 1.5, 5.0]}], np.diag([3.0, 3.0, 20.0]), 2.5)
    chk(sorted(h["image"] for h in two) == [[-1, -1], [-1, 0], [0, -1], [0, 0]] and {(h["a"], h["b"]) for h in two} == {(0, 1)}, "two sites, four hops: %s" % two)
    skew = np.array([[3.0, 0, 0], [30.0, 3.0, 0], [0, 0, 20.0]])          # the same square net written with a long vector
    chk(len(hop_list(one, skew, 3.5)) == 2, "square net in a long skewed cell")

    base = dict(model="emt", device="cpu", task="toy", freeze_frac=0.5, fmax=0.01, max_steps=300, rigid=False, mu_ref_ev=None,
                adatom="Au", height=2.0, cluster_tol=0.6, hop_cutoff=4.0, images=7, image_b=None, constrain_z=False, spring_k=0.1,
                optimizer="bfgs", steps1=200, steps2=200, valley_tol=0.02, n_points=5, ad_z=None, relax_z=True, dive_tol=1.0)
    with tempfile.TemporaryDirectory() as td:
        d = Path(td) / "au"
        d.mkdir()
        write(d / "s.xyz", fcc100("Au", (2, 2, 4), vacuum=8.0, periodic=True))
        ns = lambda **k: argparse.Namespace(**{**base, "slab": str(d / "s.xyz"), "out": str(d), "grid": 2, **k})
        chk(code(stage_relax, ns(max_steps=1))[0] not in (0, None) and "NOT" in str(code(stage_relax, ns(max_steps=1))[0]), "an unconverged slab went through")
        chk("rerun relax" in str(code(stage_sites, ns())[0]), "sites ran on an unconverged slab")
        chk(code(stage_relax, ns())[0] == 0, "relax failed")
        chk("no start converged" in str(code(stage_sites, ns(max_steps=1))[0]), "sites made from unconverged starts")
        chk(code(stage_sites, ns())[0] == 0, "sites failed")
        js = json.loads((d / "sites.json").read_text())
        # 4. the saved end points are the relaxed structures
        x = read(d / "site_0.xyz")
        x.calc = EMT()
        chk(abs(x.get_potential_energy() - js["sites"][0]["E_eV"]) < 1e-3, "site_0.xyz is %.3f eV above the relaxed energy" % (x.get_potential_energy() - js["sites"][0]["E_eV"]))
        chk(np.sqrt((x.get_forces() ** 2).sum(1)).max() < 0.011, "site_0.xyz still has forces")
        chk(len(js["sites"]) >= 2 and js["n_not_converged"] == 0, "toy sites: %d" % len(js["sites"]))
        # 5. the barrier equals an independent NEB between end points relaxed here
        h = next(h for h in js["hop_pairs"] if h["a"] != h["b"])
        a = ns(site_a=h["a"], site_b=h["b"])
        chk(code(stage_neb, a)[0] == 0, "neb failed")
        got = json.loads((d / f"neb_result_{h['a']}_{h['b']}.json").read_text())
        im = [read(d / f"site_{h['a']}.xyz") for _ in range(6)] + [read(d / f"site_{h['b']}.xyz")]
        for q in im:
            q.calc = EMT()
        for q in (im[0], im[-1]):
            BFGS(q, logfile=None).run(fmax=0.01, steps=300)
        nb = NEB(im, k=0.1, method="improvedtangent", allow_shared_calculator=False)
        nb.interpolate(mic=True)
        BFGS(nb, logfile=None).run(fmax=0.02, steps=300)
        nb.climb = True
        BFGS(nb, logfile=None).run(fmax=0.01, steps=300)
        e = [q.get_potential_energy() for q in im]
        chk(got["converged"] is True and abs(got["barrier_fwd_eV"] - (max(e) - e[0])) < 0.005, "barrier %.3f, independent %.3f" % (got["barrier_fwd_eV"], max(e) - e[0]))
        # 6. a NEB that ran out of steps says so
        rc, txt = code(stage_neb, ns(site_a=h["a"], site_b=h["b"], steps1=1, steps2=1))
        chk(rc == 3 and "NOT CONVERGED" in txt and json.loads((d / f"neb_result_{h['a']}_{h['b']}.json").read_text())["converged"] is False, "an unconverged NEB looked fine (rc %s)" % rc)
        # 7. a hop to the site's own copy: refused without the image, real with it
        chk("--image_b" in str(code(stage_neb, ns(site_a=0, site_b=0))[0]), "a hop from a site to itself was accepted")
        chk(code(stage_neb, ns(site_a=0, site_b=0, image_b=[1, 0]))[0] == 0, "hop to the next cell failed")
        im = read(d / "neb_path_0_0_image_1_0.xyz", ":")
        moved = im[-1].positions[-1] - im[0].positions[-1]
        chk(np.allclose(moved, im[0].cell[0], atol=1e-6) and json.loads((d / "neb_result_0_0_image_1_0.json").read_text())["barrier_fwd_eV"] > 0.1, "the hop to the next cell did not move by one lattice vector: %s" % moved)
        # 8. drag takes the nearest copy and reports points that did not converge
        rc, _ = code(stage_drag, ns(site_a=h["a"], site_b=h["b"]))
        dr = json.loads((d / f"drag_result_{h['a']}_{h['b']}.json").read_text())
        A, B = (np.array(js["sites"][k]["pos"]) for k in (h["a"], h["b"]))
        L = np.linalg.norm(np.subtract(dr["xy_path"][-1], dr["xy_path"][0]))
        chk(rc == 0 and abs(L - pbc_xy_dist(A, B, np.array(im[0].cell))) < 1e-6, "drag path is %.2f A long" % L)
        far = read(d / f"site_{h['b']}.xyz")                              # the same site written one cell away
        far.positions[-1] += np.array(far.cell[0])
        write(d / "site_7.xyz", far)
        code(stage_drag, ns(site_a=h["a"], site_b=7))
        dr = json.loads((d / f"drag_result_{h['a']}_7.json").read_text())
        chk(abs(np.linalg.norm(np.subtract(dr["xy_path"][-1], dr["xy_path"][0])) - L) < 1e-6, "drag walked to a far copy")
        chk(code(stage_drag, ns(site_a=h["a"], site_b=h["b"], max_steps=1))[0] == 3, "drag points that did not converge looked fine")
        # 9. rigid: end points keep the bare relaxed slab, as before
        chk(code(stage_sites, ns(rigid=True))[0] == 0, "rigid sites failed")
        s0, x = read(d / "slab_relaxed.xyz"), read(d / "site_0.xyz")
        chk(np.allclose(s0.positions, x.positions[:-1], atol=1e-6), "rigid mode moved the slab")
    make_predictor, calc_from = kept
    print("selftest %d/%d" % (n - len(bad), n) + "".join("\n  FAIL " + b for b in bad))
    return 1 if bad else 0



def main():
    if sys.argv[1:] == ["--selftest"]:
        return selftest()
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)

    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--out", required=True)
    common.add_argument("--model", default="uma-s-1p1")
    common.add_argument("--task", default="oc20")
    common.add_argument("--device", default="cuda")
    common.add_argument("--fmax", type=float, default=0.03)
    common.add_argument("--max_steps", type=int, default=300)
    common.add_argument("--rigid", action="store_true",
                        help="freeze ALL substrate atoms (only adatom moves) — "
                             "rigid surface, prevents reconstruction/incorporation. "
                             "Matches reference 'bulk fixed, adatom relaxes' setup.")

    pr = sub.add_parser("relax", parents=[common])
    pr.add_argument("--slab", required=True)
    pr.add_argument("--freeze_frac", type=float, default=0.5)

    ps = sub.add_parser("sites", parents=[common])
    ps.add_argument("--adatom", default="Li")
    ps.add_argument("--height", type=float, default=1.8)
    ps.add_argument("--grid", type=int, default=5)
    ps.add_argument("--cluster_tol", type=float, default=0.6,
                    help="xy distance (Å) to merge relaxed positions into one site")
    ps.add_argument("--hop_cutoff", type=float, default=4.0,
                    help="max site-site distance (Å) considered an adjacent hop")
    ps.add_argument("--mu_ref_ev", type=float, default=None,
                    help="reference Li chemical potential (eV/atom) for binding energy")

    pn = sub.add_parser("neb", parents=[common])
    pn.add_argument("--site_a", type=int, required=True)
    pn.add_argument("--site_b", type=int, required=True)
    pn.add_argument("--image_b", type=int, nargs=2, default=None, metavar=("I", "J"),
                    help="site_b in the cell I*a1 + J*a2 (default: the nearest copy)")
    pn.add_argument("--images", type=int, default=7)
    pn.add_argument("--spring_k", type=float, default=0.1)
    pn.add_argument("--steps1", type=int, default=20)
    pn.add_argument("--steps2", type=int, default=60)
    pn.add_argument("--optimizer", choices=["bfgs", "fire"], default="fire")
    pn.add_argument("--valley_tol", type=float, default=0.01,
                    help="interior dips more than this below endpoints → valley flag")
    pn.add_argument("--constrain_z", action="store_true",
                    help="pin adatom z (move only in xy) — prevents incorporation "
                         "dive, NEB still finds curved in-plane MEP")

    pd = sub.add_parser("drag", parents=[common])
    pd.add_argument("--site_a", type=int, required=True)
    pd.add_argument("--site_b", type=int, required=True)
    pd.add_argument("--adatom", default="Li")
    pd.add_argument("--n_points", type=int, default=9)
    pd.add_argument("--ad_z", type=float, default=None,
                    help="fixed adatom height (default: site_a adatom z)")
    pd.add_argument("--relax_z", action="store_true",
                    help="let adatom relax along z (xy still pinned); default rigid xyz")
    pd.add_argument("--dive_tol", type=float, default=1.0,
                    help="flag if adatom z drops more than this below z_ads")

    args = ap.parse_args()
    {"relax": stage_relax, "sites": stage_sites,
     "neb": stage_neb, "drag": stage_drag}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
