#!/usr/bin/env python3
"""
Adversarial audit suite for tools/sib/red_orca.py, red_starts.py, SET.json, red_start.sh, zn_orca.py, zn_funnel.py.
Runs strictly pure-Python tests on synthetic ORCA outputs and synthetic records inside <WORK_DIR>/.
NEVER runs real ORCA/xTB/DFT/MLIP, NEVER modifies any repository, NEVER touches kb/reviews/.
"""
import os as _os
_REPO_ROOT = _os.environ.get("REPO_ROOT", ".")
_BASE_DIR = _os.environ.get("BASE_DIR", _REPO_ROOT)
_OUT_DIR = _os.environ.get("OUT_DIR", ".")
_WORK_DIR = _os.environ.get("WORK_DIR", _OUT_DIR)
import copy
import hashlib
import json
import math
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

REPO = Path(_REPO_ROOT)
sys.path.insert(0, str(REPO / "tools" / "sib"))
sys.path.insert(0, str(REPO / "tools" / "zn"))

import red_orca as R
import zn_orca as Z
from zn_funnel import mode_vector

TMP = Path(_WORK_DIR)
if TMP.exists():
    shutil.rmtree(TMP)
TMP.mkdir(parents=True)

RESULTS = []

def record(tid, title, triggered, detail):
    RESULTS.append((tid, title, triggered, detail))
    tag = "REPRODUCED_SILENT_BUG" if triggered else "NOT_TRIGGERED"
    print(f"[{tag}] {tid}: {title}")
    print(f"    -> {detail}")

# Load real SET.json (read-only) for authentic species definitions
SET_ROOT = REPO / "db" / "inputs" / "sib_reduction_2026_12_30"
REAL_SET = json.loads((SET_ROOT / "SET.json").read_text(encoding="utf-8"))
REAL_SP = {s["name"]: s for s in REAL_SET["species"]}
REAL_ST = {x["id"]: x for x in REAL_SET["starts"]}

# Helper to build synthetic ORCA 6.1.1 output matching a given Run job
def make_fake_out(
    inp_text,
    atoms,
    E=-500.0,
    E_note="",
    E_hf=-499.5,
    version="6.1.1",
    normal=True,
    converged=True,
    solv=True,
    eps_lines=(30.0,),
    smd=False,
    opt=False,
    freq=None,
    mode_vec_pair=(3, 4),
    mode_vec_scale=0.6,
    include_normal_modes=True,
    spins=None,
    T_K=298.15,
    quasi="True",
    E_th=None,
    G=None,
    srot=0.01,
    srot1=0.01,
    echo_override=None,
    extra_text="",
):
    lines = []
    lines.append(f"                         Program Version {version}  -  RELEASE   -")
    lines.append("=" * 80)
    lines.append("                                       INPUT FILE")
    lines.append("=" * 80)
    lines.append("NAME = test.inp")
    echo_lines = (echo_override if echo_override is not None else inp_text).rstrip("\n").split("\n")
    for i, ln in enumerate(echo_lines, 1):
        lines.append(f"|{i:3d}> {ln}")
    lines.append(f"|{len(echo_lines)+1:3d}> ")
    lines.append(f"|{len(echo_lines)+2:3d}>                          ****END OF INPUT****")
    lines.append("=" * 80)
    if solv:
        for ep in eps_lines:
            lines.append("--------------------\nCPCM SOLVATION MODEL\n--------------------\nCPCM parameters:")
            if isinstance(ep, str):
                lines.append(f"  Epsilon                                         ... {ep}")
            else:
                lines.append(f"  Epsilon                                         ... {ep:12.4f}")
            lines.append("  Epsilon function type                           ...         CPCM")
    if smd:
        lines.append("SMD-CDS (non-electrostatic) energy : -0.005 Eh")
    if extra_text:
        lines.append(extra_text)
    if opt:
        lines.append("         *                GEOMETRY OPTIMIZATION CYCLE   1            *")
        if converged:
            lines.append("                    ***        THE OPTIMIZATION HAS CONVERGED     ***")
            lines.append("               *** FINAL ENERGY EVALUATION AT THE STATIONARY POINT ***")
    lines.append("---------------------------------\nCARTESIAN COORDINATES (ANGSTROEM)\n---------------------------------")
    for el, p in atoms:
        lines.append(f"  {el:<2s} {p[0]:12.6f} {p[1]:12.6f} {p[2]:12.6f}")
    lines.append("")
    lines.append(f"Total Energy       :  {E_hf:24.14f} Eh            -1000.00000 eV")
    if spins is not None:
        lines.append("------------------------------------------\nLOEWDIN ATOMIC CHARGES AND SPIN POPULATIONS\n------------------------------------------")
        for i, ((el, _), sp) in enumerate(zip(atoms, spins)):
            lines.append(f"{i:4d} {el:<2s}:   {0.1:9.6f}   {sp:9.6f}")
        lines.append("Sum of atomic charges : 0.0\n")
    note_str = f"   {E_note}" if E_note else ""
    lines.append(f"-------------------------   --------------------\nFINAL SINGLE POINT ENERGY {E:22.12f}{note_str}\n-------------------------   --------------------")
    if freq is not None:
        n = len(atoms)
        lines.append("-----------------------\nVIBRATIONAL FREQUENCIES\n-----------------------\n")
        for k, v in enumerate(freq):
            lines.append(f"{k:6d}: {v:11.2f} cm**-1")
        if include_normal_modes:
            V = [[0.0] * (3 * n) for _ in range(3 * n)]
            for k in range(3 * n):
                V[k][(k + 5) % (3 * n)] = 1.0
            if min(freq) < 0:
                idx = freq.index(min(freq))
                V[idx] = [0.0] * (3 * n)
                if mode_vec_pair is not None:
                    i, j = mode_vec_pair
                    u = [atoms[i][1][q] - atoms[j][1][q] for q in range(3)]
                    r = math.hypot(*u) or 1.0
                    for q in range(3):
                        V[idx][3 * i + q] = mode_vec_scale * u[q] / r
                        V[idx][3 * j + q] = -mode_vec_scale * u[q] / r
            lines.append("\n------------\nNORMAL MODES\n------------\n")
            for c0 in range(0, 3 * n, 6):
                cols = range(c0, min(c0 + 6, 3 * n))
                lines.append("          " + "".join(f"{k:11d}" for k in cols))
                for a_i in range(3 * n):
                    lines.append(f"{a_i:7d}  " + "".join(f"{V[k][a_i]:11.6f}" for k in cols))
        eth = E if E_th is None else E_th
        gval = (E + 0.05) if G is None else G
        lines.append(f"\n--------------------------\nTHERMOCHEMISTRY AT {T_K:.2f}K\n--------------------------")
        lines.append(f"Quasi RRHO          ...     {quasi}")
        lines.append(f"Electronic energy                ... {eth:14.8f} Eh")
        lines.append(f"Zero point energy                ...     0.08000000 Eh")
        lines.append(f"Total Enthalpy                    ... {eth + 0.085:14.8f} Eh")
        lines.append(f"Rotational entropy                ... {srot:15.8f} Eh")
        lines.append(f"|  sn= 1 | S(rot)= {srot1:16.8f} Eh   1.0 kcal/mol|")
        lines.append(f"Final Gibbs free energy         ... {gval:14.8f} Eh")
    if normal:
        lines.append("                             ****ORCA TERMINATED NORMALLY****")
        lines.append("TOTAL RUN TIME: 0 days 0 hours 0 minutes 1 seconds 1 msec")
    return "\n".join(lines) + "\n"


def setup_job(run, x, lev, out_text, extra_rec=None, final_xyz=None):
    n, core_inp = run.text(x, lev)
    d = Path(run.work) / n
    d.mkdir(parents=True, exist_ok=True)
    exe_inp = Z.exec_text(core_inp, 4, 2000)
    (d / f"{n}.inp").write_text(exe_inp, encoding="ascii")
    out_p = d / f"{n}.out"
    out_p.write_text(out_text, encoding="utf-8")
    rec = {
        "schema": "sib_red_receipt/v1",
        "job": n,
        "state": "done",
        "rc": 0,
        "out_sha256": R.sha(str(out_p)),
    }
    if extra_rec:
        rec.update(extra_rec)
    (d / "receipt.json").write_text(json.dumps(rec), encoding="utf-8")
    if final_xyz is not None:
        (d / f"{n}_final.xyz").write_text(R.xyz_text(final_xyz, n), encoding="ascii")
    return rec


print("=" * 78)
print("PART 1: INPUT GENERATION, SEALING, PROBE & red_start.sh PINS")
print("=" * 78)

# ADV-01a: CORE["Na"] injected into c3/x3/x4
na_ec_atoms = R.read_xyz(str(SET_ROOT / "starts" / "na_ec__b1.xyz"))
c3_inp = R.input_text("na_ec__b1.c3", "c3", 0, 2, na_ec_atoms, core=True)
x3_inp = R.input_text("na_ec__b1.x3", "x3", 0, 2, na_ec_atoms, core=True)
x4_inp = R.input_text("na_ec__b1.x4", "x4", 0, 2, na_ec_atoms, core=True)
vf_inp = R.input_text("na_ec__b1.vf", "vf", 0, 2, na_ec_atoms, core=True)
has_core_in_ref = all("newgto Na" in s for s in (c3_inp, x3_inp, x4_inp))
no_ncore = all("NewNCore" not in s and "FrozenCore" not in s for s in (c3_inp, x3_inp, x4_inp))
record(
    "ADV-01a",
    "c3/x3/x4 inject stripped def2-TZVPP CORE['Na'] & leave ORCA default FrozenCore=2 (Na 2s2p correlated with core-only valence basis, no T->Q on Na)",
    has_core_in_ref and no_ncore,
    f"newgto Na in (c3,x3,x4)={has_core_in_ref}; FrozenCore/NewNCore absent={no_ncore}; "
    f"c3 line1={c3_inp.splitlines()[1]!r}",
)

# ADV-01b: vf has no %moinp and after() deletes .gbw
src_red = (REPO / "tools" / "sib" / "red_orca.py").read_text(encoding="utf-8")
gbw_del = r"\.(tmp|gbw|" in src_red
no_moinp = "moinp" not in vf_inp.lower() and "moinp" not in src_red.lower()
record(
    "ADV-01b",
    "vf (full-basis SP) passes no %moinp and after() deletes .gbw -> fresh SCF guess can collapse to state a (Na0)",
    gbw_del and no_moinp,
    f"after() deletes .gbw={gbw_del}, %moinp anywhere in red_orca.py={not no_moinp}",
)

# ADV-01c: probe() omits 't', 'E_hf', 'eps' value check, 'SMD' check, and runs probe.z with Na
probe_src = src_red[src_red.index("def probe("):src_red.index("def go(")]
probe_has_t = '"t"' in probe_src or "'t'" in probe_src
probe_has_ehf = "E_hf" in probe_src or "Total Energy" in probe_src
probe_has_eps_val = "Epsilon" in probe_src
probe_has_smd = "smd" in probe_src
probe_z_inp = R.input_text("probe.z", "z", 0, 2, [("Na", [0,0,0]), ("O", [2.05,1.12,0]), ("C", [2.5,0,0]), ("O", [2.05,-1.12,0])])
record(
    "ADV-01c",
    "probe() docstring claims TS verification, but omits 't'/mode_vector, E_hf, Epsilon numeric value, SMD check; runs probe.z with Na+newgto Na",
    (not probe_has_t) and (not probe_has_ehf) and (not probe_has_eps_val) and (not probe_has_smd) and ("newgto Na" in probe_z_inp),
    f"probe has t={probe_has_t}, E_hf={probe_has_ehf}, Epsilon={probe_has_eps_val}, smd={probe_has_smd}, probe.z injects newgto Na={'newgto Na' in probe_z_inp}",
)

# ADV-01d: red_start.sh PINS check against 7f405becf checkout
sh_txt = (REPO / "tools" / "sib" / "red_start.sh").read_text(encoding="utf-8")
pins_m = re.search(r'PINS="(.*?)"', sh_txt, re.S)
pin_status = {}
for ln in pins_m.group(1).splitlines():
    h, rel = ln.split()
    p = REPO / rel
    pin_status[rel] = "MISSING" if not p.exists() else ("OK" if hashlib.sha256(p.read_bytes()).hexdigest() == h else "MISMATCH")
print("  [INFO] red_start.sh PINS in 7f405becf checkout:", pin_status)


print("\n" + "=" * 78)
print("PART 2: SYNTHETIC ORCA OUTPUT PARSING SILENT BUGS (read / parse_out / spin_block / mode_vector)")
print("=" * 78)

work_p2 = TMP / "work_p2"
work_p2.mkdir()
run_real = R.Run(str(SET_ROOT), str(work_p2), look="read")
x_b1 = REAL_ST["na_ec__b1"]
x_p1 = REAL_ST["na_ec__p1"]
x_t1 = REAL_ST["na_ec__t1_e1"]
x_z1 = REAL_ST["g0_fec__ze1"]
ec_b_atoms = R.read_xyz(str(SET_ROOT / "starts" / "na_ec__b1.xyz"))
ec_t_atoms = R.read_xyz(str(SET_ROOT / "starts" / "na_ec__t1_e1.xyz"))
g0_fec_atoms = R.read_xyz(str(SET_ROOT / "starts" / "g0_fec__ze1.xyz"))
n_ec = len(ec_b_atoms)
spin_b_ok = [0.0, 0.2, 0.8, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0] # Na=0, C2=0.8, O1=0.2 (mol=1.0)
hi_freq_ec = [0.0]*6 + [100.0 + 50.0*i for i in range(3*n_ec - 6)]

# First seed valid na_ec__b1.g so SP jobs can read geom and state 'b'
inp_b1_g = run_real.text(x_b1, "g")[1]
out_b1_g = make_fake_out(inp_b1_g, ec_b_atoms, E=-500.0, opt=True, freq=hi_freq_ec, spins=spin_b_ok)
rec_b1_g = setup_job(run_real, x_b1, "g", out_b1_g, final_xyz=ec_b_atoms)
r_b1_g = run_real.row(x_b1, "g")
assert r_b1_g and r_b1_g["ok"] and r_b1_g["state"] == "b", f"Seed failed: {r_b1_g}"

# ADV-02a: Wavefunction not fully converged! (E_note ignored)
inp_b1_v = run_real.text(x_b1, "v")[1]
out_unconv = make_fake_out(inp_b1_v, ec_b_atoms, E=-500.5, E_note="(Wavefunction not fully converged!)", spins=spin_b_ok)
rec_unconv = setup_job(run_real, x_b1, "v", out_unconv)
r_unconv = run_real.read(x_b1, "v", rec_unconv)
record(
    "ADV-02a",
    "Unconverged SCF warning '(Wavefunction not fully converged!)' on rc=0 normal termination silently accepted",
    r_unconv["ok"],
    f"parse_out E_note={Z.parse_out(out_unconv)['E_note']!r}, read() returned ok={r_unconv['ok']}, E={r_unconv['E']}",
)

# ADV-02b: Wrong charge & multiplicity in .out echo (* xyz -2 4 instead of 0 2)
bad_echo = inp_b1_v.replace("* xyz 0 2", "* xyz -2 4")
out_bad_qm = make_fake_out(inp_b1_v, ec_b_atoms, E=-500.5, spins=spin_b_ok, echo_override=bad_echo)
rec_bad_qm = setup_job(run_real, x_b1, "v", out_bad_qm)
r_bad_qm = run_real.read(x_b1, "v", rec_bad_qm)
record(
    "ADV-02b",
    "Wrong charge/multiplicity in ORCA .out echoed input ('* xyz -2 4' vs '0 2') ignored because p['echo'] is never checked",
    r_bad_qm["ok"],
    f"echo contains '* xyz -2 4'={'* xyz -2 4' in Z.parse_out(out_bad_qm)['echo']}, read() ok={r_bad_qm['ok']}",
)

# ADV-02c: Epsilon ... inf (r['eps'] is None -> dielectric check skipped!)
out_inf_eps = make_fake_out(inp_b1_v, ec_b_atoms, E=-500.5, eps_lines=("inf",), spins=spin_b_ok)
rec_inf_eps = setup_job(run_real, x_b1, "v", out_inf_eps)
r_inf_eps = run_real.read(x_b1, "v", rec_inf_eps)
record(
    "ADV-02c",
    "Non-numeric 'Epsilon ... inf' leaves r['eps']=None and silently bypasses dielectric check on eps=30.0 job",
    r_inf_eps["ok"] and r_inf_eps["eps"] is None,
    f"read() returned ok={r_inf_eps['ok']}, eps={r_inf_eps['eps']!r}",
)

# ADV-02d: Multiple Epsilon lines — FIRST is 30.0, LAST (actual) is 80.4 -> re.search matches FIRST!
out_two_eps = make_fake_out(inp_b1_v, ec_b_atoms, E=-500.5, eps_lines=(30.0, 80.4), spins=spin_b_ok)
rec_two_eps = setup_job(run_real, x_b1, "v", out_two_eps)
r_two_eps = run_real.read(x_b1, "v", rec_two_eps)
record(
    "ADV-02d",
    "re.search reads FIRST 'Epsilon ...' (30.0) instead of LAST (80.4) -> wrong dielectric accepted",
    r_two_eps["ok"] and r_two_eps["eps"] == 30.0,
    f"read() returned ok={r_two_eps['ok']}, parsed eps={r_two_eps['eps']} while last block was 80.4",
)

# ADV-02e: Gas job (vg) with CPCM solvation block present
inp_b1_vg = run_real.text(x_b1, "vg")[1]
out_gas_solv = make_fake_out(inp_b1_vg, ec_b_atoms, E=-500.1, solv=True, eps_lines=(30.0,), spins=spin_b_ok)
rec_gas_solv = setup_job(run_real, x_b1, "vg", out_gas_solv)
r_gas_solv = run_real.read(x_b1, "vg", rec_gas_solv)
record(
    "ADV-02e",
    "Gas-phase job ('vg') containing CPCM SOLVATION MODEL (eps=30) silently accepted as gas energy",
    r_gas_solv["ok"],
    f"read('vg') returned ok={r_gas_solv['ok']}, eps={r_gas_solv['eps']}",
)

# ADV-02f: G0 'z' job (SMD(ACETONE)) missing ALL solvation (ran gas-phase!)
inp_z1 = run_real.text(x_z1, "z")[1]
n_g0 = len(g0_fec_atoms)
hi_freq_g0 = [0.0]*6 + [100.0 + 40.0*i for i in range(3*n_g0 - 6)]
spin_g0 = [0.0]*n_g0; spin_g0[2] = 1.0
out_z_nosolv = make_fake_out(inp_z1, g0_fec_atoms, E=-400.0, opt=True, solv=False, smd=False, freq=hi_freq_g0, spins=spin_g0)
rec_z_nosolv = setup_job(run_real, x_z1, "z", out_z_nosolv, final_xyz=g0_fec_atoms)
r_z_nosolv = run_real.read(x_z1, "z", rec_z_nosolv)
record(
    "ADV-02f",
    "G0 'z' (SMD(ACETONE)) job with NO CPCM/SMD solvation block at all silently passes (LEV['z'][1] is None)",
    r_z_nosolv["ok"] and r_z_nosolv["state"] == "z",
    f"parse_out solv={Z.parse_out(out_z_nosolv)['solv']}, smd={Z.parse_out(out_z_nosolv)['smd']}, read() ok={r_z_nosolv['ok']}, state={r_z_nosolv['state']}",
)

# ADV-02g: Wrong T (500 K), Quasi RRHO=False, E_th != E by 0.5 Eh
out_bad_th = make_fake_out(inp_b1_g, ec_b_atoms, E=-500.0, opt=True, freq=hi_freq_ec, spins=spin_b_ok, T_K=500.0, quasi="False", E_th=-499.5, G=-499.45)
rec_bad_th = setup_job(run_real, x_b1, "g", out_bad_th)
r_bad_th = run_real.read(x_b1, "g", rec_bad_th)
record(
    "ADV-02g",
    "Thermochemistry at T=500 K, Quasi RRHO=False, and E_th differing from E by 0.5 Eh silently accepted",
    r_bad_th["ok"],
    f"read() ok={r_bad_th['ok']}, dG={r_bad_th['dG']:.4f} Eh (corrupted by 0.5 Eh E_th-E mismatch!)",
)

# ADV-02h: 올린_사본: True skips out_sha256 integrity check completely
out_tampered = make_fake_out(inp_b1_v, ec_b_atoms, E=-510.0, spins=spin_b_ok) # shifted by -10 Eh!
rec_uploaded = setup_job(run_real, x_b1, "v", out_unconv, extra_rec={"올린_사본": True})
# Now tamper the .out file AFTER receipt was written
(Path(run_real.work) / "na_ec__b1.v" / "na_ec__b1.v.out").write_text(out_tampered, encoding="utf-8")
r_tamp = run_real.read(x_b1, "v", rec_uploaded)
record(
    "ADV-02h",
    "rec['올린_사본']=True disables out_sha256 check with no fallback hash -> post-upload tampered .out (-10 Eh) silently accepted",
    r_tamp["ok"] and r_tamp["E"] == -510.0,
    f"sha mismatch ignored, read() returned ok={r_tamp['ok']}, forged E={r_tamp['E']}",
)

# ADV-02i: Compensating negative/positive Löwdin spins
# Case 1: na_ec b with Na=-0.40, C2=+1.40 -> metal_spin=-0.40, mol_spin=+1.40
spin_neg_ec = [-0.40, 0.0, 1.40] + [0.0]*(n_ec - 3)
out_neg_ec = make_fake_out(inp_b1_g, ec_b_atoms, E=-500.0, opt=True, freq=hi_freq_ec, spins=spin_neg_ec)
rec_neg_ec = setup_job(run_real, x_b1, "g", out_neg_ec)
r_neg_ec = run_real.read(x_b1, "g", rec_neg_ec)
# Case 2: na2_pf6 SP with Na0=+0.60, Na1=-0.55 -> signed sum metal_spin=+0.05 < 0.5!
x_salt_t = REAL_ST["na2_pf6__t1_f6"]
salt_atoms = R.read_xyz(str(SET_ROOT / "starts" / "na2_pf6__t1_f6.xyz"))
n_salt = len(salt_atoms)
freq_salt_t = [0.0]*6 + [-350.0] + [120.0 + 30.0*i for i in range(3*n_salt - 7)]
inp_salt_t = run_real.text(x_salt_t, "t")[1]
out_salt_t = make_fake_out(inp_salt_t, salt_atoms, E=-900.0, opt=True, freq=freq_salt_t, mode_vec_pair=REAL_SP["na2_pf6"]["bonds"]["f6"][:2], spins=[0.0, 0.0, 0.5, 0.5] + [0.0]*(n_salt-4))
setup_job(run_real, x_salt_t, "t", out_salt_t, final_xyz=salt_atoms)
inp_salt_v = run_real.text(x_salt_t, "v")[1]
spin_cancel_na2 = [0.60, -0.55, 0.95] + [0.0]*(n_salt - 3)
out_salt_v = make_fake_out(inp_salt_v, salt_atoms, E=-900.1, spins=spin_cancel_na2)
rec_salt_v = setup_job(run_real, x_salt_t, "v", out_salt_v)
r_salt_v = run_real.read(x_salt_t, "v", rec_salt_v)
record(
    "ADV-02i",
    "Signed spin sums mask spin polarization: Na=-0.40/C=+1.40 accepted as 'b'; na2_pf6 Na0=+0.60/Na1=-0.55 sums to +0.05 and passes SP!",
    (r_neg_ec["ok"] and r_neg_ec["state"] == "b") and r_salt_v["ok"],
    f"na_ec(-0.40/+1.40): ok={r_neg_ec['ok']}, state={r_neg_ec['state']}; na2_pf6(+0.60/-0.55): ok={r_salt_v['ok']}, 금속_스핀={r_salt_v['금속_스핀']}",
)

# ADV-02j: Severe <S^2> spin contamination & high T1 diagnostic on DLPNO-CCSD(T) c3
inp_b1_c3 = run_real.text(x_b1, "c3")[1]
out_c3_bad = make_fake_out(
    inp_b1_c3, ec_b_atoms, E=-500.8, E_hf=-499.0, solv=False, spins=None,
    extra_text="Expectation value of <S**2>     :     1.850000\nIdeal value S*(S+1) for S=0.5   :     0.750000\nT1 diagnostic                                   ...  0.085000\n"
)
rec_c3_bad = setup_job(run_real, x_b1, "c3", out_c3_bad)
r_c3_bad = run_real.read(x_b1, "c3", rec_c3_bad)
record(
    "ADV-02j",
    "DLPNO-CCSD(T) c3 with <S^2>=1.85 (ideal 0.75), T1=0.085, AND missing spin block silently accepted",
    r_c3_bad["ok"],
    f"read('c3') returned ok={r_c3_bad['ok']}, E={r_c3_bad['E']}, E_hf={r_c3_bad['E_hf']}",
)

# ADV-02k: Missing NORMAL MODES crashes read() with uncaught Refuse
inp_t1 = run_real.text(x_t1, "t")[1]
freq_ec_t = [0.0]*6 + [-350.0] + [100.0 + 40.0*i for i in range(3*n_ec - 7)]
out_no_nm = make_fake_out(inp_t1, ec_t_atoms, E=-500.0, opt=True, freq=freq_ec_t, include_normal_modes=False, spins=spin_b_ok)
rec_no_nm = setup_job(run_real, x_t1, "t", out_no_nm)
crashed_refuse = False
crash_msg = ""
try:
    run_real.read(x_t1, "t", rec_no_nm)
except Z.Refuse as e:
    crashed_refuse = True
    crash_msg = str(e)
record(
    "ADV-02k",
    "Missing NORMAL MODES in 't' output raises uncaught Refuse in mode_vector(), crashing Runner.go()/read instead of failing job cleanly",
    crashed_refuse,
    f"Uncaught Refuse: {crash_msg}",
)


print("\n" + "=" * 78)
print("PART 3: STATE CLASSIFICATION, TS TRAPS, STAGE-2 SPECTATOR EC, VC, G0, PF6-")
print("=" * 78)

# ADV-03a: Stage 2 [Na(DMC)(EC)3]+ spectator-EC spin trap on TS 't' (BOTH state_of AND SP read!)
# Build a Stage-2 synthetic species with 1 Na, 1 target EC (atoms 1..10), and 3 spectator ECs (atoms 11..40)
ec_base = R.ECX["t"] # 11 atoms: 0=Na, 1..10=EC
s2_atoms = list(ec_base)
env_groups = []
for copy_i in range(3):
    start_idx = len(s2_atoms)
    for el, p in ec_base[1:]:
        s2_atoms.append((el, [p[0] + 6.0*(copy_i+1), p[1], p[2]]))
    env_groups.append(list(range(start_idx, len(s2_atoms))))
s2_sp = {
    "name": "na_dmc_s2",
    "cation": "Na",
    "atoms": [e for e, _ in s2_atoms],
    "metal": [0],
    "mol": list(range(1, 11)),
    "env": env_groups,
    "carbonyl": [1, 2, 3, 6],
    "bonds": {"c1": [2, 3, 1.33], "e1": [3, 4, 1.44], "c2": [2, 6, 1.33], "e2": [6, 5, 1.44]},
    "core": True,
}
# Spin sits 100% on spectator EC #1 (index 12)! metal_spin=0, mol_spin=0, env_spin=1.0!
spin_spectator = [0.0]*len(s2_atoms)
spin_spectator[12] = 1.0
sh_s2 = R.shape(s2_sp, s2_atoms, spin_spectator)
# Mode vector stretching e1
vec_s2 = [[0.0]*3 for _ in range(len(s2_atoms))]
P_s2 = [p for _, p in s2_atoms]
vec_s2[3] = [P_s2[3][q] - P_s2[4][q] for q in range(3)]
st_s2_t, msg_s2_t = R.state_of(s2_sp, {"kind": "t", "bond": "e1", "mult": 2}, sh_s2, [-350.0, 50.0], vec_s2, s2_atoms)
# Also verify SP read() logic on Stage-2 TS!
# Create a mini sealed Stage-2 set to run Run.read() end-to-end
s2_set = TMP / "s2_set"
(s2_set / "starts").mkdir(parents=True)
(s2_set / "starts" / "na_dmc_s2__t1_e1.xyz").write_text(R.xyz_text(s2_atoms, "t1"), encoding="ascii")
s2_doc = {
    "schema": "sib_red_set/v1", "단계": 2, "rule": R.RULE,
    "species": [s2_sp],
    "starts": [{"id": "na_dmc_s2__t1_e1", "species": "na_dmc_s2", "kind": "t", "bond": "e1", "q": 0, "mult": 2}],
}
(s2_set / "SET.json").write_text(json.dumps(s2_doc), encoding="utf-8")
R.seal(str(s2_set))
s2_work = TMP / "s2_work"; s2_work.mkdir()
run_s2 = R.Run(str(s2_set), str(s2_work), look="read")
x_s2_t = s2_doc["starts"][0]
freq_s2 = [0.0]*6 + [-350.0] + [100.0 + 10.0*i for i in range(3*len(s2_atoms) - 7)]
out_s2_t = make_fake_out(run_s2.text(x_s2_t, "t")[1], s2_atoms, E=-1400.0, opt=True, freq=freq_s2, mode_vec_pair=(3, 4), spins=spin_spectator)
setup_job(run_s2, x_s2_t, "t", out_s2_t, final_xyz=s2_atoms)
r_s2_t = run_s2.row(x_s2_t, "t")
out_s2_v = make_fake_out(run_s2.text(x_s2_t, "v")[1], s2_atoms, E=-1400.2, spins=spin_spectator)
rec_s2_v = setup_job(run_s2, x_s2_t, "v", out_s2_v)
r_s2_v = run_s2.read(x_s2_t, "v", rec_s2_v)
record(
    "ADV-03a",
    "STAGE-2 SPECTATOR-EC SPIN TRAP ON TS: spin 100% on spectator EC (mol_spin=0.0, env_spin=1.0) passes BOTH state_of() AND SP read()!",
    st_s2_t == "t:e1" and r_s2_t["ok"] and r_s2_v["ok"],
    f"sh={ {k: sh_s2[k] for k in ('금속_스핀','분자_스핀','환경_스핀')} }; t.ok={r_s2_t['ok']} state={r_s2_t['state']}; v.ok={r_s2_v['ok']} v.분자_스핀={r_s2_v['분자_스핀']}",
)

# ADV-03b: State-a TS (metal_spin=1.0) & Mixed a+b TS (metal_spin=0.48, mol_spin=0.52)
spin_a_only = [1.0] + [0.0]*(n_ec - 1)
spin_mixed = [0.48, 0.0, 0.52] + [0.0]*(n_ec - 3)
out_t_state_a = make_fake_out(inp_t1, ec_t_atoms, E=-500.0, opt=True, freq=freq_ec_t, mode_vec_pair=REAL_SP["na_ec"]["bonds"]["e1"][:2], spins=spin_a_only)
rec_t_a = setup_job(run_real, x_t1, "t", out_t_state_a, final_xyz=ec_t_atoms)
r_t_a = run_real.read(x_t1, "t", rec_t_a)

out_t_mixed = make_fake_out(inp_t1, ec_t_atoms, E=-500.0, opt=True, freq=freq_ec_t, mode_vec_pair=REAL_SP["na_ec"]["bonds"]["e1"][:2], spins=spin_mixed)
rec_t_mix = setup_job(run_real, x_t1, "t", out_t_mixed, final_xyz=ec_t_atoms)
r_t_mix = run_real.read(x_t1, "t", rec_t_mix)
run_real.memo.pop("na_ec__t1_e1.t", None)
run_real.row(x_t1, "t") # caches mixed t
inp_t1_v = run_real.text(x_t1, "v")[1]
out_t_mix_v = make_fake_out(inp_t1_v, ec_t_atoms, E=-500.2, spins=spin_mixed)
rec_t_mix_v = setup_job(run_real, x_t1, "v", out_t_mix_v)
r_t_mix_v = run_real.read(x_t1, "v", rec_t_mix_v)
record(
    "ADV-03b",
    "TS state_of() ignores spin completely: State-a TS (Na spin=1.0) accepted by state_of(); mixed a+b TS (Na=0.48, mol=0.52) passes BOTH t AND SP v!",
    r_t_a["ok"] and r_t_mix["ok"] and r_t_mix_v["ok"],
    f"Na=1.0 TS: ok={r_t_a['ok']} state={r_t_a['state']}; mixed(0.48/0.52) TS: t.ok={r_t_mix['ok']}, v.ok={r_t_mix_v['ok']}",
)

# ADV-03c: Conformational / Na-sliding TS (-120 cm^-1) with 0.001 Å stretch (and 0.000 Å zero stretch!)
vec_tiny = [[0.0]*3 for _ in range(n_ec)]
vec_tiny[0] = [0.999, 0.0, 0.0] # 99.9% Na+ sliding!
# Add 0.001 projection along e1
P_ec_t = [p for _, p in ec_t_atoms]
i_e1, j_e1, _ = REAL_SP["na_ec"]["bonds"]["e1"]
u_e1 = [P_ec_t[i_e1][q] - P_ec_t[j_e1][q] for q in range(3)]
nu_e1 = math.hypot(*u_e1)
vec_tiny[i_e1] = [0.001 * u_e1[q] / nu_e1 for q in range(3)]
st_tiny, w_tiny = R.state_of(REAL_SP["na_ec"], x_t1, R.shape(REAL_SP["na_ec"], ec_t_atoms, spin_b_ok), [-120.0, 50.0], vec_tiny, ec_t_atoms)
vec_zero = [[0.0]*3 for _ in range(n_ec)]
vec_zero[0] = [1.0, 0.0, 0.0] # 100% pure Na translation, ZERO bond stretch on ALL bonds!
st_zero, w_zero = R.state_of(REAL_SP["na_ec"], x_t1, R.shape(REAL_SP["na_ec"], ec_t_atoms, spin_b_ok), [-120.0, 50.0], vec_zero, ec_t_atoms)
record(
    "ADV-03c",
    "G4 TS mode classifier has NO minimum bond-stretch threshold & NO IRC: pure Na+ sliding (-120 cm^-1, 0.001 or 0.000 bond projection) accepted as bond-breaking TS!",
    st_tiny == "t:e1" and st_zero.startswith("t:"),
    f"0.001 stretch -> {st_tiny!r} (warn={w_tiny!r}); 0.000 stretch (100% Na motion!) -> {st_zero!r} (warn={w_zero!r})",
)

# ADV-03d: Concerted FEC C-O + C-F TS collapsed to single bond label
fec_sp = REAL_SP["na_fec"]
fec_t_atoms = R.read_xyz(str(SET_ROOT / "starts" / "na_fec__t1_f.xyz"))
P_fec = [p for _, p in fec_t_atoms]
vec_conc = [[0.0]*3 for _ in range(len(fec_t_atoms))]
for bname, mag in (("c2", 0.51), ("f", 0.49)):
    i, j, _ = fec_sp["bonds"][bname]
    u = [P_fec[i][q] - P_fec[j][q] for q in range(3)]
    nu = math.hypot(*u)
    for q in range(3):
        vec_conc[i][q] += mag * u[q] / nu
st_conc, w_conc = R.state_of(fec_sp, REAL_ST["na_fec__t1_f"], R.shape(fec_sp, fec_t_atoms, [0.0, 0.2, 0.8] + [0.0]*(len(fec_t_atoms)-3)), [-380.0, 50.0], vec_conc, fec_t_atoms)
record(
    "ADV-03d",
    "Concerted FEC (c2=0.51 + f=0.49) TS collapsed to single bond name 't:c2' — loses concerted C-F character",
    st_conc == "t:c2",
    f"state_of returned {st_conc!r}, msg={w_conc!r}",
)

# ADV-03e: VC•- with spin on C=C (mol_spin=1.0) and nearly-planar carbonyl (352°) falsely rejected as 'x'
vc_sp = REAL_SP["na_vc"]
vc_p_atoms = R.read_xyz(str(SET_ROOT / "starts" / "na_vc__p1.xyz")) # carbonyl angle ~360°
# Slightly pyramidize carbonyl carbon c by 0.14 Å to get ~352°
vc_352 = copy.deepcopy(vc_p_atoms)
o, c, a_i, b_i = vc_sp["carbonyl"]
# Normal to (o, a_i, b_i) plane
def cross(u, v): return [u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0]]
u1 = [vc_352[a_i][1][q] - vc_352[o][1][q] for q in range(3)]
u2 = [vc_352[b_i][1][q] - vc_352[o][1][q] for q in range(3)]
nrm = cross(u1, u2); nn = math.hypot(*nrm); nrm = [x/nn for x in nrm]
for shift in [0.01 * k for k in range(1, 50)]:
    cand = copy.deepcopy(vc_p_atoms)
    cand[c] = (cand[c][0], [cand[c][1][q] + shift * nrm[q] for q in range(3)])
    ang = R.shape(vc_sp, cand)["각"]
    if 351.0 <= ang <= 354.0:
        vc_352 = cand
        break
spin_vc_cc = [0.0]*len(vc_352); spin_vc_cc[4] = 0.5; spin_vc_cc[5] = 0.5 # C=C ring carbons, mol_spin=1.0!
sh_vc = R.shape(vc_sp, vc_352, spin_vc_cc)
st_vc, msg_vc = R.state_of(vc_sp, {"kind": "b", "bond": None, "mult": 2}, sh_vc, [50.0, 80.0])
record(
    "ADV-03e",
    "VC•- radical with mol_spin=1.0 on C=C and carbonyl angle 352° (>350° flat_deg) falsely rejected as 'x'",
    st_vc == "x" and sh_vc["분자_스핀"] == 1.0,
    f"carbonyl ang={sh_vc['각']:.2f}°, mol_spin={sh_vc['분자_스핀']}, state_of={st_vc!r} ({msg_vc})",
)

# ADV-03f: G0 planar diffuse anion (360°) AND g0_dfdmc/g0_tfdmc unmonitored C-F bond broken (2.5 Å) both pass as 'z'
g0_fec_neutral = R.read_xyz(str(SET_ROOT / "starts" / "g0_fec__z1.xyz")) # planar 360°!
sh_g0_planar = R.shape(REAL_SP["g0_fec"], g0_fec_neutral, [0.0, 0.0, 1.0] + [0.0]*(len(g0_fec_neutral)-3))
st_g0_planar, _ = R.state_of(REAL_SP["g0_fec"], REAL_ST["g0_fec__ze1"], sh_g0_planar, [50.0, 80.0])

# Break unmonitored C1-F0 bond in g0_dfdmc to 2.5 Å!
df_atoms = R.read_xyz(str(SET_ROOT / "starts" / "g0_dfdmc__ze1.xyz"))
# Verify F0-C1 is NOT in REAL_SP['g0_dfdmc']['bonds']
df_bonds = REAL_SP["g0_dfdmc"]["bonds"]
df_broken = copy.deepcopy(df_atoms)
# Push F0 away from C1 to 2.50 Å
u_cf = [df_broken[0][1][q] - df_broken[1][1][q] for q in range(3)]
nu_cf = math.hypot(*u_cf)
df_broken[0] = (df_broken[0][0], [df_broken[1][1][q] + 2.50 * u_cf[q] / nu_cf for q in range(3)])
sh_df_broken = R.shape(REAL_SP["g0_dfdmc"], df_broken)
st_df_broken, _ = R.state_of(REAL_SP["g0_dfdmc"], REAL_ST["g0_dfdmc__ze1"], sh_df_broken, [50.0, 80.0])
record(
    "ADV-03f",
    "G0 'z' misses (1) planar diffuse anion (360° accepted as 'z') and (2) unmonitored C1-F0 broken to 2.50 Å in g0_dfdmc (red_starts.py:54 overwrote out['f']!)",
    st_g0_planar == "z" and st_df_broken == "z" and sh_df_broken["끊김"] == [],
    f"g0_fec planar(ang={sh_g0_planar['각']:.1f}°) -> {st_g0_planar!r}; g0_dfdmc bonds['f']={df_bonds['f']} (missing C1-F0!), broken C1-F0=2.50 Å -> 끊김={sh_df_broken['끊김']} -> {st_df_broken!r}",
)

# ADV-03g: na2_pf6 unbroken 'o' start misclassified as 'b', injecting U1 into salt potentials!
salt_p_atoms = R.read_xyz(str(SET_ROOT / "starts" / "na2_pf6__p1.xyz"))
spin_pf6 = [0.0, 0.0, 1.0] + [0.0]*(len(salt_p_atoms) - 3)
sh_salt_b = R.shape(REAL_SP["na2_pf6"], salt_p_atoms, spin_pf6)
st_salt_b, _ = R.state_of(REAL_SP["na2_pf6"], REAL_ST["na2_pf6__o1_f6"], sh_salt_b, [50.0, 80.0])
pot_salt_b = R.potentials(
    REAL_SP["na2_pf6"],
    {
        "p": [{"dG": 0.0, "v": 0.0}],
        "b": [{"dG": 0.0, "v": -0.02, "lam": 0.08}],
        "t:f6": [{"dG": 0.0, "v": -0.01}],
    },
    "v", 0.5, 1.0,
)
record(
    "ADV-03g",
    "Unbroken na2_pf6 'o' start (q=0, mult=2) classified as 'b' (sh['각'] is None), causing potentials() to compute U1 for PF6- against estimand §3",
    st_salt_b == "b" and pot_salt_b["U1"] is not None and pot_salt_b["U_on"] == pot_salt_b["U1"],
    f"state_of(na2_pf6__o1_f6 unbroken)={st_salt_b!r}; potentials U1={pot_salt_b['U1']:.3f}, U2={pot_salt_b['U2']:.3f}, U_on={pot_salt_b['U_on']:.3f}",
)


print("\n" + "=" * 78)
print("PART 4: G5 MULTI-METAL, STAGE-2 SPECTATOR & CONFORMER i=1 BYPASSES")
print("=" * 78)

class MockRun:
    def __init__(self, sp, starts=None):
        self.sp = sp
        self.starts = starts or {}
    @staticmethod
    def row(x, lv):
        return x.get(lv)

# ADV-04a: Multi-metal na2_pf6 with Na1 dissociated to 15 Å -> G5 ok=True!
salt_dissoc = copy.deepcopy(salt_p_atoms)
salt_dissoc[1] = ("Na", [15.0, 0.0, 0.0]) # Na1 far away!
sh_salt_d = R.shape(REAL_SP["na2_pf6"], salt_dissoc)
mr_salt = MockRun({"na2_pf6": REAL_SP["na2_pf6"]})
g5_salt = R.gates(mr_salt, {}, {"na2_pf6": {"p": [{"꼴": sh_salt_d, "G_g": 0.0}]}})["G5"]
min_d_na1 = min(R.dist(salt_dissoc[1][1], p) for el, p in salt_dissoc if el in ("O", "F"))
record(
    "ADV-04a",
    "G5 / shape() only inspects metal[0]: na2_pf6 with Na1 dissociated to 15 Å passes G5 (ok=True)!",
    g5_salt["ok"] and min_d_na1 > 10.0,
    f"Na0 min dist={sh_salt_d['금속_이웃'][0]}, Na1 actual min dist={min_d_na1:.2f} Å, G5={g5_salt}",
)

# ADV-04b: Stage 2 [Na(DMC)(EC)3]+ with target X dissociated to 10 Å while Na touches spectator EC -> G5 ok=True!
s2_dissoc = copy.deepcopy(s2_atoms)
# Move target X (indices 1..10) +10 Å away, keep spectator EC1 near Na (index 0)
for idx in range(1, 11):
    el, p = s2_dissoc[idx]
    s2_dissoc[idx] = (el, [p[0] + 10.0, p[1], p[2]])
# Put spectator EC1's carbonyl O (index 11) at 2.1 Å from Na0
na_p = s2_dissoc[0][1]
s2_dissoc[11] = ("O", [na_p[0] + 2.1, na_p[1], na_p[2]])
sh_s2_d = R.shape(s2_sp, s2_dissoc)
mr_s2 = MockRun({"na_dmc_s2": s2_sp})
g5_s2 = R.gates(mr_s2, {}, {"na_dmc_s2": {"p": [{"꼴": sh_s2_d, "G_g": 0.0}]}})["G5"]
min_d_target = min(R.dist(na_p, s2_dissoc[i][1]) for i in s2_sp["mol"] if s2_dissoc[i][0] in ("O", "F"))
record(
    "ADV-04b",
    "Stage-2 G5 / shape() scans O/F over ALL atoms including spectator ECs: target X floats 10 Å away while Na touches spectator EC -> G5 ok=True!",
    g5_s2["ok"] and min_d_target > 7.0,
    f"shape() 금속_이웃={sh_s2_d['금속_이웃'][0]} (spectator!), min Na-target O dist={min_d_target:.2f} Å, G5={g5_s2}",
)

# ADV-04c: Conformer i=1 dissociated (5.0 Å) is lowest at TZVPPD (v/m), used in potentials(), while G5 checks only i=0 (2.2 Å)!
tab_c1 = {
    "na_ec": {
        "p": [
            {"id": "p1", "dG": 0.0, "G_g": -500.000, "v": -500.000, "m": -500.000, "v10": -500.000, "v65": -500.000, "vf": -500.000, "꼴": {"금속_이웃": ["O1 2.20"]}},
            {"id": "p2", "dG": 0.0, "G_g": -499.999, "v": -500.020, "m": -500.020, "꼴": {"금속_이웃": ["O1 5.00"]}}, # dissociated, NO v10/v65/vf!
        ],
        "b": [
            {"id": "b1", "dG": 0.0, "G_g": -500.080, "v": -500.080, "m": -500.080, "v10": -500.080, "v65": -500.080, "vf": -500.080, "lam": -499.95, "꼴": {"금속_이웃": ["O1 2.20"]}},
            {"id": "b2", "dG": 0.0, "G_g": -500.079, "v": -500.100, "m": -500.100, "꼴": {"금속_이웃": ["O1 5.50"]}}, # dissociated, NO v10/v65/vf/lam!
        ],
        "t:e1": [{"id": "t1", "dG": 0.0, "G_g": -500.060, "v": -500.060, "m": -500.060, "v10": -500.060, "v65": -500.060, "vf": -500.060, "꼴": {"금속_이웃": ["O1 2.20"]}}],
    }
}
mr_c1 = MockRun({"na_ec": REAL_SP["na_ec"]})
g5_c1 = R.gates(mr_c1, {}, tab_c1)["G5"]
pot_v = R.potentials(REAL_SP["na_ec"], tab_c1["na_ec"], "v", 0.5, 1.0)
pot_v10 = R.potentials(REAL_SP["na_ec"], tab_c1["na_ec"], "v10", 0.5, 1.0)
# Notice at v, p2 (-500.020) and b2 (-500.100) are chosen (both dissociated at 5.0/5.5 Å!), AND lam_in uses b1['lam'] - p2['v'] (mixed conformers b1 & p2!)
# Meanwhile at v10, p1 and b1 are chosen! And G5 checks ONLY p1/b1 and returns ok=True!
record(
    "ADV-04c",
    "Conformer i=1 reordering desync: dissociated i=1 wins at TZVPPD v/m while G5, v10/v65, 속껍질, G2, and lam_in silently use i=0 (and lam_in mixes b1 with p2!)",
    g5_c1["ok"] and abs(pot_v["lam_in"] - (-499.95 - (-500.020)) * R.EV) < 1e-6 and abs(pot_v["U2"] - pot_v10["U2"]) > 0.5,
    f"G5={g5_c1['ok']} (missed 5.0/5.5 Å in p2/b2!); v.U2={pot_v['U2']:.3f} vs v10.U2={pot_v10['U2']:.3f} (0.54 V artificial jump from conformer swap!); lam_in={pot_v['lam_in']:.3f} eV mixes b1.lam with p2.v!",
)


print("\n" + "=" * 78)
print("PART 5: THERMODYNAMICS, CBS, GATE BYPASSES & NaN/Inf SILENT PASSES")
print("=" * 78)

# ADV-05a: Negative lam_in & negative total lambda <= 0 silently accepted by u_electron()
pot_neglam = R.potentials(
    REAL_SP["na_ec"],
    {
        "p": [{"dG": 0.0, "v": -500.000}],
        "b": [{"dG": 0.0, "v": -500.080, "lam": -500.100}], # lam_in = -0.10 Eh = -2.72 eV! Total lam = -2.22 eV < 0!
        "t:e1": [{"dG": 0.0, "v": -500.060}],
    },
    "v", 0.5, 1.0,
)
record(
    "ADV-05a",
    "Negative lam_in (-2.72 eV) and negative total lambda (-2.22 eV <= 0) silently accepted by u_electron() returning E1 + delta",
    pot_neglam["lam_in"] < -2.0 and pot_neglam["U1"] is not None and abs(pot_neglam["U1"] - (pot_neglam["E1"] + R.delta(1.0))) < 1e-9,
    f"lam_in={pot_neglam['lam_in']:.3f} eV, total lam={pot_neglam['lam_in']+0.5:.3f} eV, U1={pot_neglam['U1']:.3f} V (no error!)",
)

# ADV-05b: cc_energy() ignores c3_hf != x3_hf (mismatched UHF states / QRO vs UHF reference)
cc_mismatch = R.cc_energy({"c3": -501.0, "c3_hf": -500.0, "x3": -500.3, "x3_hf": -499.5, "x4": -500.4, "x4_hf": -499.6})
record(
    "ADV-05b",
    "cc_energy() never checks c3_hf == x3_hf (0.5 Eh UHF state mismatch silently accepted!) and mixes UHF Total Energy with QRO DLPNO-CCSD(T)",
    cc_mismatch is not None and math.isfinite(cc_mismatch),
    f"c3_hf=-500.0 vs x3_hf=-499.5 (0.5 Eh = 13.6 eV mismatch!) -> cc_energy() silently returned {cc_mismatch:.6f} Eh",
)

# ADV-05c: 속껍질 gate silently bypassed when vf collapses to state a (dropped from sh -> ok=True or gate omitted!)
tab_vf_collapse = {
    "na_ec": {
        "p": [{"G_g": 0.0, "v": 0.0, "vf": 0.0, "꼴": {"금속_이웃": ["O1 2.20"]}}],
        "b": [{"G_g": -0.05, "v": -0.05, "꼴": {"금속_이웃": ["O1 2.20"]}}], # vf collapsed to state a -> omitted!
        "t:e1": [{"G_g": -0.03, "v": -0.03, "vf": -0.03, "꼴": {"금속_이웃": ["O1 2.20"]}}],
    }
}
g_vf1 = R.gates(MockRun({"na_ec": REAL_SP["na_ec"]}), {}, tab_vf_collapse)
# And if t:e1 vf also collapses:
tab_vf_all = copy.deepcopy(tab_vf_collapse); tab_vf_all["na_ec"]["t:e1"][0].pop("vf")
g_vf2 = R.gates(MockRun({"na_ec": REAL_SP["na_ec"]}), {}, tab_vf_all)
record(
    "ADV-05c",
    "속껍질 gate silently bypassed when vf collapses to Na0: partial collapse reports ok=True omitting 'na_ec b'; total collapse removes '속껍질' gate entirely!",
    g_vf1["속껍질"]["ok"] and ("na_ec b" not in g_vf1["속껍질"]["값"]) and ("속껍질" not in g_vf2),
    f"partial collapse -> 속껍질={g_vf1['속껍질']}; total collapse -> keys={list(g_vf2.keys())}",
)

# ADV-05d: G2 vacuous truth (P == {} -> ok=True with 0 pairs!) AND G2-failed functional STILL included in pair()!
cc_mk = lambda e, v, m: {"G_g": e, "c3": e, "c3_hf": 0.0, "x3": 0.0, "x3_hf": 0.0, "x4": 0.0, "x4_hf": 0.0, "vg": e + v/R.EV, "mg": e + m/R.EV, "꼴": {"금속_이웃": ["O1 2.20"]}}
tab_g2_vac = {
    "na_ec": {"p": [cc_mk(0, 0, 0)], "b": [cc_mk(-1, 0.99, 0.99)]},      # only 'b' has CC!
    "na_fec": {"p": [cc_mk(0, 0, 0)], "t:f": [cc_mk(-2, -0.99, -0.99)]}, # only 't' has CC!
}
g2_vac = R.gates(MockRun({"na_ec": REAL_SP["na_ec"], "na_fec": REAL_SP["na_fec"]}), {}, tab_g2_vac)["G2"]

# Now test G2-failed functional 'm' (0.50 V pair error!) still vetoing/corrupting pair()!
tab_g2_fail_m = {
    "na_ec": {"p": [cc_mk(0, 0, 0)], "b": [cc_mk(-1, 0.0, 0.0)]},
    "na_fec": {"p": [cc_mk(0, 0, 0)], "b": [cc_mk(-2, 0.02, 0.50)]}, # v err=0.02 (PASS), m err=0.50 (FAIL!)
}
g2_fm = R.gates(MockRun({"na_ec": REAL_SP["na_ec"], "na_fec": REAL_SP["na_fec"]}), {}, tab_g2_fail_m)["G2"]
# In pair(), suppose v/v10/v65 all give na_fec ahead of na_ec by +0.40 V, while G2-FAILED m gives -0.10 V!
res_A = {c: {"U_on": 0.50} for c in R.COMBO}
res_B = {c: {"U_on": (0.90 if c[0] != "m" else 0.40)} for c in R.COMBO} # B ahead by +0.40 on v/v10/v65, -0.10 on FAILED m
pair_fm = R.pair(res_A, res_B)
# Conversely, suppose v gives +0.05 V (below 0.15 V threshold!), while G2-FAILED m gives +0.45 V -> average main=+0.25 > 0.15 -> FALSE '앞이 먼저'!
res_A2 = {c: {"U_on": (0.55 if c[0] != "m" else 0.95)} for c in R.COMBO}
res_B2 = {c: {"U_on": 0.50} for c in R.COMBO}
pair_fm2 = R.pair(res_A2, res_B2)
record(
    "ADV-05d",
    "G2 vacuous-truth pass (0 pairs -> ok=True!) AND G2-disqualified functional 'm' (0.50 V error) is NOT dropped from pair(), vetoing or fabricating verdicts!",
    g2_vac["ok"] and g2_vac["값"]["v"]["짝"] == {} and (not g2_fm["값"]["m"]["ok"]) and pair_fm["판정"] == "가르지 못한다" and pair_fm2["판정"] == "앞이 먼저",
    f"vacuous G2={g2_vac['ok']} pairs={g2_vac['값']['v']['짝']}; m_ok={g2_fm['값']['m']['ok']} yet pair(v=+0.40,m=-0.10)={pair_fm['판정']!r} & pair(v=+0.05,m=+0.45)={pair_fm2['판정']!r} (main={pair_fm2['main']:.2f})",
)

# ADV-05e: ALL gates FAIL (G0, G2, G3, G5, 속껍질 all False), yet analyse()['짝'] still emits '뒤가 먼저'!
# Build a MockRun-like minimal check using analyse() logic directly + full gates()
mr_allfail = MockRun(
    {
        "g0_fec": REAL_SP["g0_fec"], "g0_mfdmc": REAL_SP["g0_mfdmc"], "g0_dfdmc": REAL_SP["g0_dfdmc"], "g0_tfdmc": REAL_SP["g0_tfdmc"],
        "na_ec": REAL_SP["na_ec"], "na_fec": REAL_SP["na_fec"], "li_ec": REAL_SP["li_ec"], "li_fec": REAL_SP["li_fec"],
    },
    starts={
        f"g0_{n}": [{"q": 0, "z": {"ok": True, "state": "z", "G": 0.0}}, {"q": -1, "z": {"ok": True, "state": "z", "G": -1.0}}]
        for n in R.RULE["g0"]
    },
)
tab_af = {
    "na_ec": {"p": [dict(cc_mk(0, 0, 0), v=0.0, vf=0.0, 꼴={"금속_이웃": ["O1 4.50"]})], "b": [dict(cc_mk(-1, 0.0, 0.0), v=-1.0, vf=-1.2, 꼴={"금속_이웃": ["O1 4.50"]})]},
    "na_fec": {"p": [dict(cc_mk(0, 0, 0), v=0.0, vf=0.0, 꼴={"금속_이웃": ["O1 4.50"]})], "b": [dict(cc_mk(-2, 0.5, 0.5), v=-2.0, vf=-2.2, 꼴={"금속_이웃": ["O1 4.50"]})]},
}
res_af = {
    "na_ec": {c: {"U_on": 0.10} for c in R.COMBO},
    "na_fec": {c: {"U_on": 0.60} for c in R.COMBO},
    "li_ec": {c: {"U_on": 0.80} for c in R.COMBO},
    "li_fec": {c: {"U_on": 0.20} for c in R.COMBO}, # reversed Li order + >0.15 Na/Li shift!
}
gates_af = R.gates(mr_allfail, res_af, tab_af)
pair_af = R.pair(res_af["na_ec"], res_af["na_fec"])
all_gates_failed = all(not g["ok"] for g in gates_af.values()) and len(gates_af) == 6
record(
    "ADV-05e",
    "Gates are completely disconnected from verdicts: ALL 6 gates FAIL (G0, G2, G3x2, G5, 속껍질), yet pair() still emits '뒤가 먼저'!",
    all_gates_failed and pair_af["판정"] == "뒤가 먼저",
    f"gate_oks={ {k: v['ok'] for k, v in gates_af.items()} }, pair={pair_af['판정']!r} (main={pair_af['main']:.2f})",
)

# ADV-05f: NaN & Inf silent bypasses across G0, G5, 속껍질, G3 (both), and pair()!
nan = float("nan")
inf = float("inf")
mr_nan = MockRun(
    {
        "g0_fec": REAL_SP["g0_fec"], "g0_mfdmc": REAL_SP["g0_mfdmc"], "g0_dfdmc": REAL_SP["g0_dfdmc"], "g0_tfdmc": REAL_SP["g0_tfdmc"],
        "na_ec": REAL_SP["na_ec"], "na_fec": REAL_SP["na_fec"], "li_ec": REAL_SP["li_ec"], "li_fec": REAL_SP["li_fec"],
    },
    starts={
        f"g0_{n}": [{"q": 0, "z": {"ok": True, "state": "z", "G": 0.0}}, {"q": -1, "z": {"ok": True, "state": "z", "G": nan}}]
        for n in R.RULE["g0"]
    },
)
tab_nan = {
    "na_ec": {
        "p": [{"G_g": 0.0, "v": 0.0, "vf": 0.0, "꼴": {"금속_이웃": ["O1 nan"]}}],
        "b": [{"G_g": -0.1, "v": -0.1, "vf": -0.1, "꼴": {"금속_이웃": ["O1 nan"]}}],
    },
    "na_fec": {
        "p": [{"G_g": 0.0, "v": 0.0, "vf": 0.0, "꼴": {"금속_이웃": ["O1 2.20"]}}],
        "b": [{"G_g": -0.1, "v": -0.1, "vf": nan, "꼴": {"금속_이웃": ["O1 2.20"]}}],
    },
}
res_nan = {
    "li_ec": {c: {"U_on": (0.20 if c[0] != "m" else nan)} for c in R.COMBO},
    "li_fec": {c: {"U_on": (0.60 if c[0] != "m" else nan)} for c in R.COMBO},
    "na_ec": {c: {"U_on": (-0.13 if c[0] != "m" else nan)} for c in R.COMBO},
}
g_nan = R.gates(mr_nan, res_nan, tab_nan)
pair_inf = R.pair({c: {"U_on": inf} for c in R.COMBO}, {c: {"U_on": 0.5} for c in R.COMBO})
nan_passed = {k: v["ok"] for k, v in g_nan.items()}
record(
    "ADV-05f",
    "NaN & Inf bypass 5 of 6 gates AND pair(): G0, G5, 속껍질, G3(Li), G3(Na↔Li) ALL return ok=True on NaN; +inf emits '앞이 먼저'!",
    all(nan_passed.get(k) is True for k in ("G0", "G5", "속껍질", "G3 FEC ↔ EC (Li)", "G3 EC (Na ↔ Li)")) and pair_inf["판정"] == "앞이 먼저",
    f"NaN gate results={nan_passed}; pair(+inf, 0.5)={pair_inf['판정']!r} (main={pair_inf['main']})",
)

# ADV-05g: Stage 2 not implemented anywhere in red_starts.py or red_orca.py
src_starts = (REPO / "tools" / "sib" / "red_starts.py").read_text(encoding="utf-8")
has_s2_builder = ('"단계": 2' in src_starts) or ('"단계":2' in src_starts) or ("(EC)3" in src_starts) or ('"env": [' in src_starts and '"env": []' not in src_starts)
has_s2_exch = "교환" in src_red or "stage1" in src_red.lower()
record(
    "ADV-05g",
    "Stage 2 ([Na(X)(EC)3]+, [Na(X)(PC)3]+, exchange ΔG, Stage 1+2 sign consistency) is completely unimplemented in red_starts.py & red_orca.py",
    (not has_s2_builder) and (not has_s2_exch),
    f"red_starts.py has Stage 2/env builder={has_s2_builder}; red_orca.py has exchange ΔG/Stage1+2 cross-check={has_s2_exch}",
)

print("\n" + "=" * 78)
n_trig = sum(1 for _, _, t, _ in RESULTS if t)
print(f"SUMMARY: {n_trig}/{len(RESULTS)} adversarial silent-bug cases REPRODUCED.")
print("=" * 78)
