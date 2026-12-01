"""bvlain 0.25.1 feasibility probe for card cascade_axes_bundle3c_space_estimand_2026_12_01.json.

This is a one-off evidence record, not a pipeline tool (no --selftest). It
  (1) audits the parameter tables shipped in the bvlain wheel (which Li+ - anion pairs exist,
      data-file hashes) without unpickling arbitrary code (restricted unpickler: numpy only), and
  (2) runs bvlain on FICTITIOUS toy structures only — never on a reference material or a
      bundle-3C design product:
        toy A  'KLiTe'  half-Heusler-type arrangement (Te 4a · K 4b · Li 4c), a = 7.2 A
        toy B  'K2LiP'  L2_1-type arrangement (P 4a · Li 4b · K 8c), a = 7.6 A (P3- has no Li+ row)
      checks: runs at resolution 0.10 A; conventional vs primitive cell; BVAnalyzer path vs explicit
      oxidation states; the two failure paths (P3- forbidden by default · missing Morse row).

What this probe cannot do: it says nothing about any product or reference value, about the
eV scale relative to the softBV program, or about memory for large cells (one toy size only).

Run (fresh venv with `pip install bvlain==0.25.1`, lock = bvse_venv_freeze_2026_12_01.txt):
    <venv>/bin/python -I bvlain_feasibility_probe_2026_12_01.py > bvlain_feasibility_probe_2026_12_01_out.json
bvlain prints its own error line to stdout ('Oops. No BVSE data ...'); this probe captures it.
"""
import contextlib
import hashlib
import io
import json
import os
import pickle
import resource
import sys
import time

import numpy as np
from ase.data import chemical_symbols
from pymatgen.core import Lattice, Structure

import bvlain
from bvlain import Lain

RES, RCUT, K, ENCUT = 0.10, 10.0, 100, 5.0
DATA = os.path.join(os.path.dirname(bvlain.__file__), "data")


class Restricted(pickle.Unpickler):
    ALLOWED = {("numpy", "dtype"), ("numpy.core.multiarray", "scalar"),
               ("numpy._core.multiarray", "scalar")}

    def find_class(self, module, name):
        if (module, name) not in self.ALLOWED:
            raise pickle.UnpicklingError(f"blocked global {module}.{name}")
        return super().find_class(module, name)


def load(name):
    with open(os.path.join(DATA, name), "rb") as f:
        return Restricted(f).load()


def audit():
    rec = {"bvlain_version": bvlain.__version__, "data_sha256_16": {}}
    for fn in sorted(os.listdir(DATA)):
        p = os.path.join(DATA, fn)
        if os.path.isfile(p):
            rec["data_sha256_16"][fn] = hashlib.sha256(open(p, "rb").read()).hexdigest()[:16]
    cat = load("cation.pkl")
    anions, npairs = set(), 0
    for byq in cat.values():
        for fw in byq.values():
            for za, byqa in fw.items():
                for qa in byqa:
                    anions.add(f"{chemical_symbols[za]}{int(qa):+d}")
                    npairs += 1
    rec["mobile_cation_entries"] = sum(len(v) for v in cat.values())
    rec["cation_anion_pairs"] = npairs
    rec["framework_anions_all_mobile_cations"] = sorted(anions)
    li = cat[3][1]
    rec["li_plus_pairs"] = {
        f"{chemical_symbols[z]}{int(q):+d}": {k: round(float(v), 4) for k, v in p.items()}
        for z, byq in sorted(li.items()) for q, p in byq.items()}
    need = ["S-2", "P-3", "Cl-1", "O-2", "F-1", "Br-1", "I-1", "N-3", "Se-2"]
    rec["required_anion_coverage"] = {a: a in rec["li_plus_pairs"] for a in need}
    return rec


def toy_klite(a=7.2):
    return Structure(Lattice.cubic(a), ["Te"] * 4 + ["K"] * 4 + ["Li"] * 4,
                     [[0, 0, 0], [0, .5, .5], [.5, 0, .5], [.5, .5, 0],
                      [.5, .5, .5], [.5, 0, 0], [0, .5, 0], [0, 0, .5],
                      [.25, .25, .25], [.25, .75, .75], [.75, .25, .75], [.75, .75, .25]])


def toy_k2lip(a=7.6):
    fcc = [[0, 0, 0], [0, .5, .5], [.5, 0, .5], [.5, .5, 0]]
    sp, xyz = [], []
    for p in fcc:
        sp.append("P"); xyz.append(p)
    for p in fcc:
        sp.append("Li"); xyz.append([(c + .5) % 1 for c in p])
    for p in fcc:
        for s in (.25, .75):
            sp.append("K"); xyz.append([(c + s) % 1 for c in p])
    return Structure(Lattice.cubic(a), sp, xyz)


def run(label, st, forbidden=("O-", "P3-"), explicit_oxi=None):
    rec = {"label": label, "n_sites": len(st), "abc_A": [round(x, 4) for x in st.lattice.abc],
           "angles_deg": [round(x, 2) for x in st.lattice.angles]}
    t0 = time.time()
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            calc = Lain(verbose=False)
            if explicit_oxi is not None:
                s2 = st.copy()
                s2.add_oxidation_state_by_element(explicit_oxi)
                calc.read_structure(s2, oxi_check=False)
            else:
                calc.read_structure(st.copy(), oxi_check=True, forbidden_species=list(forbidden))
            calc.bvse_distribution(mobile_ion="Li1+", r_cut=RCUT, resolution=RES, k=K,
                                   use_softbv_covalent_radii=True)
            rec["grid"] = [int(n) for n in calc.size]
            rec["actual_spacing_A"] = [round(L / (n - 1), 4)
                                       for L, n in zip(calc.cell.cellpar()[:3], calc.size)]
            rec["framework_contains_Li"] = bool((calc.atoms.numbers == 3).any())
            rec["barriers_eV"] = {k: float(v) for k, v in calc.percolation_barriers(encut=ENCUT).items()}
        rec["status"] = "ok"
    except Exception as e:  # noqa: BLE001 — the failure path is part of the probe
        rec["status"] = f"failed: {type(e).__name__}: {str(e)[:120]}"
    rec["bvlain_stdout"] = [ln for ln in buf.getvalue().splitlines() if ln.strip()]
    rec["wall_s"] = round(time.time() - t0, 2)
    rec["peak_rss_MB_process"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1)
    return rec


def main():
    out = {"probe": "bvlain_feasibility_probe_2026_12_01",
           "python": sys.version.split()[0], "numpy": np.__version__,
           "settings": {"mobile_ion": "Li1+", "resolution": RES, "r_cut": RCUT, "k": K,
                        "encut": ENCUT, "use_softbv_covalent_radii": True, "f": 0.74},
           "audit": audit()}
    A = toy_klite()
    out["toy_runs"] = [
        run("A_conventional_BVAnalyzer", A),
        run("A_primitive_BVAnalyzer", A.get_primitive_structure()),
        run("A_conventional_explicit_oxidation_states", A, explicit_oxi={"Li": 1, "K": 1, "Te": -2}),
        run("B_default_forbidden_species_O-_P3-", toy_k2lip()),
        run("B_P3-_allowed", toy_k2lip(), forbidden=("O-",)),
    ]
    json.dump(out, sys.stdout, indent=1, ensure_ascii=False)
    print()


if __name__ == "__main__":
    main()
