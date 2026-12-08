#!/usr/bin/env python3
"""REQ03B-XCHK-1208 intake — our own QC-only check of agy finding REQ03B-XCHK-P1-01 (ledger RQ3BX-P101).

Independent of agy's verify script.  No LAMMPS run, no server, no strength/energy values.

Reads from the agy raw-output ZIP (AGY_REQ03B-TRACES-1208) only:
  - pellet_54/geometries/*.json  (geometry caches)
  - pellet_54/per_run_json/*.json -> run_id + the 6 allowlisted QC fields; the parsed record is
    dropped right after those keys are copied (no other key is accessed or printed)
Rebuilds, with the repo runner's own functions (build_54_matrix, _assign_bond_formats,
_write_pellet_data_and_coeffs), the LAMMPS inputs of all 54 runs and groups runs whose pre-break
inputs are identical (atoms, bond list order, per-bond stiffness and damping as written to LAMMPS,
loading/control parameters).  Within a group only the break thresholds and bond-type labels may differ.
Then: bed-volume lateral ratio = sigma_lat_max_frac * (Lz_bed + 6) / Lz_bed, class maxima,
the 1/k staircase of the distinct values per class, and runs whose full inputs are identical.

usage: python3 -I own_qc_check.py <AGY_REQ03B-TRACES-1208.zip>
"""
import hashlib
import json
import sys
import tempfile
import zipfile
from collections import defaultdict
from pathlib import Path

ALLOW = ("sigma_lat_max_frac", "lateral_control_unmet", "P_fab_MPa", "compression_basis", "geom_seed", "L0_um")
ZIP_SIZE = 4310632
ZIP_SHA256 = "0d66f1cc509561d263e165d12f8be0ebbbb78b8a6aa7c0d263d9f218c9a065d7"


def main():
    repo = Path(__file__).resolve().parents[3]
    zp = Path(sys.argv[1])
    h = hashlib.sha256()
    with zp.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    assert zp.stat().st_size == ZIP_SIZE and h.hexdigest() == ZIP_SHA256, "not the registered ZIP"
    print(f"ZIP ok: {ZIP_SIZE} B")

    sys.path.insert(0, str(repo / "scripts"))
    import req03_trackb_pellet_runner as R  # noqa: E402

    specs = {s["run_id"]: s for s in R.build_54_matrix()}
    assert len(specs) == 54

    geoms, qc = {}, {}
    with zipfile.ZipFile(zp) as z:
        for n in sorted(z.namelist()):
            if n.startswith("pellet_54/geometries/") and n.endswith(".json"):
                g = json.loads(z.read(n))
                geoms[(int(g["geom_seed"]), float(g["L0_um"]))] = g
            elif n.startswith("pellet_54/per_run_json/") and n.endswith(".json"):
                raw = json.loads(z.read(n))
                rec = {"run_id": raw["run_id"]}
                for k in ALLOW:
                    rec[k] = raw[k]
                del raw
                qc[rec["run_id"]] = rec
    assert len(qc) == 54 and set(qc) == set(specs)
    print("geometries:", sorted(geoms))

    sig_of, brk_of, detail = {}, {}, {}
    with tempfile.TemporaryDirectory() as scratch:
        for rid in sorted(specs):
            s = specs[rid]
            gkey = (int(s["geom_seed"]), float(s.get("L0_um", 12.0)))
            g = geoms[gkey]
            assert int(qc[rid]["geom_seed"]) == gkey[0] and float(qc[rid]["L0_um"]) == gkey[1], rid
            E = s.get("E_GPa", 22.06)
            nu = s.get("nu", 0.356)
            Kn = s.get("Kn_law", "flat_punch")
            fids, ws = R._assign_bond_formats(g["pairs"], s["arm"], s.get("assign_seed", 1),
                                              W_scale=s.get("W_scale", 1.0))
            with tempfile.TemporaryDirectory(dir=scratch) as td_s:
                data_p, coeff_lines, meta = R._write_pellet_data_and_coeffs(
                    Path(td_s), g, fids, ws, E_GPa=E, nu=nu, r_s=s.get("r_s", 1.0),
                    law_form=s.get("law_form", "linear_brittle_energy_equivalent"), Kn_law=Kn, zeta_damp=0.08,
                )
                data_txt = data_p.read_text(encoding="utf-8")
            head, rest = data_txt.split("\nAtoms # bpm/sphere\n\n", 1)
            atoms_txt, bonds_txt = rest.split("\nBonds\n\n", 1)
            head_lines = [ln for ln in head.splitlines() if "bond types" not in ln]
            blines = [ln.split() for ln in bonds_txt.splitlines() if ln.strip()]
            bond_ij = [(b[0], b[2], b[3]) for b in blines]
            bt_per_bond = [int(b[1]) for b in blines]
            cols = {int(ln.split()[1]): ln.split()[2:] for ln in coeff_lines}
            elastic = [tuple(cols[bt][0:4] + cols[bt][8:12]) for bt in bt_per_bond]  # k_r k_s k_t k_b g_r g_s g_t g_b
            brk = [tuple(cols[bt][4:8]) for bt in bt_per_bond]                        # f_rc f_sc tau_tc tau_bc
            load_tag = ("unload" if s.get("unload_eps") is not None else "load", s.get("rate_scale", 1.0))
            dt_tag = (Kn, "sqrt(22.06/E)" if E > 23.0 else "1")   # dt_us = one precheck value per Kn_law
            K_lat = 1.2e7 * (E / 22.06)
            H_eff = g["lz_bed_um"] - 1.0
            hh = hashlib.sha256(repr((gkey, head_lines, atoms_txt, bond_ij, elastic, load_tag, dt_tag,
                                      repr(K_lat), repr(H_eff), E, nu)).encode())
            sig_of[rid] = hh.hexdigest()[:16]
            brk_of[rid] = hashlib.sha256(repr(brk).encode()).hexdigest()[:16]
            detail[rid] = (gkey, E, Kn, load_tag, len(bond_ij))

    groups = defaultdict(list)
    for rid, sg in sig_of.items():
        groups[sg].append(rid)
    print("dynamics classes (identical pre-break LAMMPS input):", len(groups))

    lat = {}
    for rid, rec in qc.items():
        lz = float(geoms[(int(rec["geom_seed"]), float(rec["L0_um"]))]["lz_bed_um"])
        lat[rid] = float(rec["sigma_lat_max_frac"]) * (lz + 6.0) / lz
    print("QC: P_fab N/A all:", all(r["P_fab_MPa"] == "N/A (G-O porosity proxy)" for r in qc.values()),
          "| basis 400:", all(r["compression_basis"] == "last_record_every_400_steps" for r in qc.values()),
          "| reported unmet:", sum(1 for r in qc.values() if r["lateral_control_unmet"]))
    print("direct > 1 % (bed basis):", sum(1 for v in lat.values() if v > 0.01), "/ 54")

    proven = na = 0
    order = sorted(groups.items(), key=lambda kv: tuple(map(str, detail[kv[1][0]][:4])))
    for _sg, rids in order:
        rids = sorted(rids)
        mx = max(lat[r] for r in rids)
        n_dir = sum(1 for r in rids if lat[r] > 0.01)
        nbrk = len({brk_of[r] for r in rids})
        if mx > 0.01:
            proven += len(rids)
            st = "FAIL(same trajectory)"
        else:
            na += len(rids)
            st = "N/A"
        d = detail[rids[0]]
        print(f"  class geom={d[0]} E={d[1]} Kn={d[2]} run={d[3]} bonds={d[4]} | n={len(rids)} direct>1%={n_dir} "
              f"| distinct break-threshold sets={nbrk} | max={mx*100:.4f}% | {st}")
        vals = sorted({round(lat[r] * 100, 4) for r in rids}, reverse=True)
        if len(vals) >= 3:
            best = None
            for k0 in range(2, 20):
                prods = [v * (k0 + i) for i, v in enumerate(vals)]
                spread = (max(prods) - min(prods)) / (sum(prods) / len(prods))
                if best is None or spread < best[1]:
                    best = (k0, spread, prods)
            print(f"      plateaus={vals}")
            print(f"      best 1/k fit: k = {best[0]}..{best[0]+len(vals)-1}, v*k spread = {best[1]*100:.2f} % "
                  f"(v*k = {[round(p, 3) for p in best[2]]})")
        below = [r for r in rids if lat[r] <= 0.01]
        if mx > 0.01 and below:
            print(f"      <=1 % in this class ({len(below)}): " + ", ".join(f"{r} {lat[r]*100:.4f}%" for r in below))
    print(f"RESULT: proven fail = {proven}/54 | N/A = {na}/54 | confirmed pass = 0/54")

    dup = defaultdict(list)
    for rid in specs:
        dup[(sig_of[rid], brk_of[rid])].append(rid)
    for _k, v in sorted(dup.items()):
        if len(v) > 1:
            v = sorted(v)
            same = len({repr(qc[r]["sigma_lat_max_frac"]) for r in v}) == 1
            print("  identical full input (dynamics + break thresholds):", v, "| sigma_lat_max_frac equal:", same)


if __name__ == "__main__":
    main()
