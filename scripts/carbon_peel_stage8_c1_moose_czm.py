#!/usr/bin/env python3
"""
Stage 8 C1 — DFT -> DEM -> MOOSE 2D Plane-Strain CZM Multiscale Conceptual Demo:
  Demonstrates how the DEM-extracted Pouch vs Mold interface contrast
  (sigma_max ~2.8-3.0x; localized G_DEM ~2.4-2.8x; total G_grip ~6-7x including bulk/viscous
  dissipation) flips localized Li-blister failure from interfacial delamination (Ag-C | VGCF)
  under Pouch conditions to internal Ag-C cohesive failure (intralayer_AgC) under Mold conditions.

EXPLICIT SCIENTIFIC GUARDRAIL (AGY Adversarial Review & Claude Rebuttal C1 Lock):
  - 2D plane-strain conceptual mode-transition demonstration ONLY (DEVELOPMENT_DATA_ONLY).
  - Explicit scale-tier separation (NEVER mix into one Gamma tier!):
      (1) W_sep (DFT thermodynamic work of separation)
      (2) G_DEM (~0.0056-0.062 J/m^2, dry DEM lower bound without macroscopic plastic dissipation)
      (3) Practical interface peel toughness Gamma (e.g., Liao 2025 carbon/LPSCl interface)
      (4) Porous LPSCl bulk fracture toughness G_c (~5.3-6.2 J/m^2, Song 2025 — bulk, NOT interface)
  - This model maps ONLY the relative strength/toughness ratio between the interface (VGCF | Ag-C)
    and internal Ag-C cohesive plane; it makes NO absolute cell failure-load prediction.

Units:
  Length: um, Stress/Modulus: MPa, Fracture Energy G_c: MPa*um == J/m^2 (exact 1:1!).
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Any


def build_moose_czm_input(
    *,
    case_name: str,
    E_vgcf_MPa: float = 90.0,
    nu_vgcf: float = 0.25,
    E_agc_MPa: float = 500.0,
    nu_agc: float = 0.30,
    sig_inter_MPa: float = 0.30,
    tau_inter_MPa: float = 0.25,
    GI_inter_Jm2: float = 0.012,
    GII_inter_Jm2: float = 0.025,
    sig_intra_MPa: float = 0.55,
    tau_intra_MPa: float = 0.45,
    GI_intra_Jm2: float = 0.030,
    GII_intra_Jm2: float = 0.055,
    u_blister_max_um: float = 0.35,
    nx: int = 24,
    ny_each: int = 4,
) -> str:
    """Generate 2D plane-strain 3-block (VGCF | AgC_bot | AgC_top) dual-CZM MOOSE input."""
    ny_tot = 3 * ny_each
    return f"""# Stage 8 C1 2D Plane-Strain Dual-CZM Conceptual Multiscale Demo ({case_name})
# Units: um, MPa, MPa*um (= J/m^2)
[Mesh]
  use_displaced_mesh = false
  [msh]
    type = GeneratedMeshGenerator
    dim = 2
    xmin = 0.0
    xmax = 4.0
    ymin = 0.0
    ymax = 3.0
    nx = {nx}
    ny = {ny_tot}
  []
  [blk_vgcf]
    type = SubdomainBoundingBoxGenerator
    input = msh
    bottom_left = '0.0 0.0 0.0'
    top_right = '4.0 1.0 0.0'
    block_id = 1
    block_name = 'VGCF'
  []
  [blk_agc_bot]
    type = SubdomainBoundingBoxGenerator
    input = blk_vgcf
    bottom_left = '0.0 1.0 0.0'
    top_right = '4.0 2.0 0.0'
    block_id = 2
    block_name = 'AgC_bot'
  []
  [blk_agc_top]
    type = SubdomainBoundingBoxGenerator
    input = blk_agc_bot
    bottom_left = '0.0 2.0 0.0'
    top_right = '4.0 3.0 0.0'
    block_id = 3
    block_name = 'AgC_top'
  []
  [split]
    type = BreakMeshByBlockGenerator
    input = blk_agc_top
  []
[]

[GlobalParams]
  displacements = 'disp_x disp_y'
[]

[Physics]
  [SolidMechanics]
    [QuasiStatic]
      generate_output = 'cauchy_stress_yy'
      [all]
        strain = SMALL
        add_variables = true
        new_system = true
      []
    []
  []
[]

[Physics/SolidMechanics/CohesiveZone]
  [czm_ik]
    boundary = 'VGCF_AgC_bot AgC_bot_AgC_top'
  []
[]

[BCs]
  [bot_x]
    type = DirichletBC
    variable = disp_x
    boundary = bottom
    value = 0.0
  []
  [bot_y]
    type = DirichletBC
    variable = disp_y
    boundary = bottom
    value = 0.0
  []
  [side_x]
    type = DirichletBC
    variable = disp_x
    boundary = 'left right'
    value = 0.0
  []
  [top_blister_y]
    type = FunctionDirichletBC
    variable = disp_y
    boundary = top
    function = '{u_blister_max_um:.6f} * t * (0.75 + 0.25 * exp(-((x - 2.0)/1.2)^2))'
  []
[]

[Materials]
  [stress]
    type = ComputeLagrangianLinearElasticStress
  []
  [el_vgcf]
    type = ComputeIsotropicElasticityTensor
    youngs_modulus = {E_vgcf_MPa:.4f}
    poissons_ratio = {nu_vgcf:.4f}
    block = 'VGCF'
  []
  [el_agc]
    type = ComputeIsotropicElasticityTensor
    youngs_modulus = {E_agc_MPa:.4f}
    poissons_ratio = {nu_agc:.4f}
    block = 'AgC_bot AgC_top'
  []
  [czm_mat_inter]
    type = BiLinearMixedModeTraction
    boundary = 'VGCF_AgC_bot'
    penalty_stiffness = 2.0e3
    GI_c = {GI_inter_Jm2:.6f}
    GII_c = {GII_inter_Jm2:.6f}
    normal_strength = {sig_inter_MPa:.6f}
    shear_strength = {tau_inter_MPa:.6f}
    displacements = 'disp_x disp_y'
    eta = 2.0
    viscosity = 2.0e-3
  []
  [czm_mat_intra]
    type = BiLinearMixedModeTraction
    boundary = 'AgC_bot_AgC_top'
    penalty_stiffness = 2.0e3
    GI_c = {GI_intra_Jm2:.6f}
    GII_c = {GII_intra_Jm2:.6f}
    normal_strength = {sig_intra_MPa:.6f}
    shear_strength = {tau_intra_MPa:.6f}
    displacements = 'disp_x disp_y'
    eta = 2.0
    viscosity = 2.0e-3
  []
[]

[AuxVariables]
  [dmg_inter]
    order = CONSTANT
    family = MONOMIAL
  []
  [dmg_intra]
    order = CONSTANT
    family = MONOMIAL
  []
[]

[AuxKernels]
  [ak_dmg_inter]
    type = MaterialRealAux
    variable = dmg_inter
    property = damage
    boundary = 'VGCF_AgC_bot'
  []
  [ak_dmg_intra]
    type = MaterialRealAux
    variable = dmg_intra
    property = damage
    boundary = 'AgC_bot_AgC_top'
  []
[]

[Postprocessors]
  [avg_dmg_inter]
    type = SideAverageValue
    variable = dmg_inter
    boundary = 'VGCF_AgC_bot'
  []
  [avg_dmg_intra]
    type = SideAverageValue
    variable = dmg_intra
    boundary = 'AgC_bot_AgC_top'
  []
  [uy_vgcf_top]
    type = SideExtremeValue
    variable = disp_y
    boundary = 'VGCF_AgC_bot'
    value_type = max
  []
  [uy_agc_bot_lo]
    type = SideExtremeValue
    variable = disp_y
    boundary = 'AgC_bot_VGCF'
    value_type = max
  []
  [uy_agc_bot_hi]
    type = SideExtremeValue
    variable = disp_y
    boundary = 'AgC_bot_AgC_top'
    value_type = max
  []
  [uy_agc_top_lo]
    type = SideExtremeValue
    variable = disp_y
    boundary = 'AgC_top_AgC_bot'
    value_type = max
  []
  [avg_sig_yy_top_MPa]
    type = SideAverageValue
    variable = cauchy_stress_yy
    boundary = top
  []
[]

[Preconditioning]
  [smp]
    type = SMP
    full = true
  []
[]

[Executioner]
  type = Transient
  solve_type = NEWTON
  line_search = bt
  petsc_options_iname = '-pc_type -pc_factor_mat_solver_type'
  petsc_options_value = 'lu mumps'
  automatic_scaling = true
  nl_max_its = 30
  nl_rel_tol = 1e-8
  nl_abs_tol = 1e-9
  start_time = 0.0
  end_time = 1.0
  dtmin = 1e-4
  [TimeStepper]
    type = IterationAdaptiveDT
    dt = 0.05
    optimal_iterations = 10
    growth_factor = 1.5
    cutback_factor = 0.5
  []
[]

[Outputs]
  csv = true
  exodus = true
[]
"""


def run_one_moose_case(moose_bin: str, name: str, params: dict[str, Any], out_dir: Path) -> dict[str, Any]:
    case_dir = out_dir / name
    case_dir.mkdir(parents=True, exist_ok=True)
    inp = build_moose_czm_input(case_name=name, **params)
    inp_path = case_dir / "czm.i"
    inp_path.write_text(inp, encoding="utf-8")
    t0 = time.perf_counter()
    proc = subprocess.run([moose_bin, "-i", str(inp_path)], cwd=str(case_dir), capture_output=True, text=True)
    wall = time.perf_counter() - t0
    if proc.returncode != 0:
        raise RuntimeError(f"MOOSE CZM {name} failed (rc={proc.returncode}):\n{proc.stdout[-1500:]}\n{proc.stderr[:1500]}")
    csv_path = case_dir / "czm_out.csv"
    with csv_path.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    last = rows[-1]
    dmg_inter = float(last["avg_dmg_inter"])
    dmg_intra = float(last["avg_dmg_intra"])
    j_inter = max(0.0, float(last["uy_agc_bot_lo"]) - float(last["uy_vgcf_top"]))
    j_intra = max(0.0, float(last["uy_agc_top_lo"]) - float(last["uy_agc_bot_hi"]))
    sig_pk = max(float(r["avg_sig_yy_top_MPa"]) for r in rows)
    if j_inter > 2.0 * max(j_intra, 1e-6):
        mode = "interface_delamination"
    elif j_intra > 2.0 * max(j_inter, 1e-6):
        mode = "intralayer_AgC"
    else:
        mode = "mixed_or_intact"
    return {
        "case": name,
        "wall_s": round(wall, 2),
        "n_steps": len(rows) - 1,
        "peak_top_stress_MPa": round(sig_pk, 4),
        "final_avg_dmg_inter": round(dmg_inter, 4),
        "final_avg_dmg_intra": round(dmg_intra, 4),
        "final_max_jump_inter_um": round(j_inter, 5),
        "final_max_jump_intra_um": round(j_intra, 5),
        "dominant_failure_mode": mode,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Stage 8 C1 MOOSE 2D Plane-Strain Dual-CZM Multiscale Demo.")
    ap.add_argument("--moose-bin", default=os.environ.get("MOOSE_BIN", "combined-opt"))
    ap.add_argument("--out-dir", type=Path, default=Path("stage8_c1_moose_out"))
    ap.add_argument("--smoke", action="store_true", help="Run fast Pouch vs Mold 2-case conceptual smoke verification.")
    args = ap.parse_args()

    # Representative DEM-anchored relative contrast:
    #   sigma_max ~2.8-3.0x, localized G_DEM ~2.4-2.8x (NOT G_grip ~6-7x which includes bulk/viscous dissipation!)
    # Internal Ag-C cohesive strength lies between Pouch interface and Mold interface -> mode flip!
    pouch_params = dict(
        sig_inter_MPa=0.30, tau_inter_MPa=0.25, GI_inter_Jm2=0.012, GII_inter_Jm2=0.025,
        sig_intra_MPa=0.55, tau_intra_MPa=0.45, GI_intra_Jm2=0.024, GII_intra_Jm2=0.050,
        u_blister_max_um=0.18, nx=16 if args.smoke else 32, ny_each=3 if args.smoke else 5,
    )
    mold_params = dict(
        sig_inter_MPa=0.87, tau_inter_MPa=0.72, GI_inter_Jm2=0.032, GII_inter_Jm2=0.068,
        sig_intra_MPa=0.55, tau_intra_MPa=0.45, GI_intra_Jm2=0.024, GII_intra_Jm2=0.050,
        u_blister_max_um=0.18, nx=16 if args.smoke else 32, ny_each=3 if args.smoke else 5,
    )

    guardrail = (
        "DEVELOPMENT_DATA_ONLY conceptual 2D plane-strain mode-flip demo only (NO absolute failure load; "
        "manuscript/report status = HOLD until B1 production + full parameter provenance). "
        "Mode switching is determined by parameter placement (sig_inter < sig_intra for Pouch vs sig_inter > sig_intra for Mold); "
        "Mold interface strength is a DEM LOWER BOUND only (DEM broke intralayer). "
        "G_DEM (~0.0056-0.062 J/m2, Mold/Pouch ~2.4-2.8x; G_grip ~6-7x includes bulk) != Liao 2025 practical interface Gamma "
        "!= Song 2025 porous LPSCl bulk G_c (~5.3-6.2 J/m2)."
    )

    parameter_source_table = {
        "E_vgcf_MPa": {"value": 90.0, "source": "Fig. S12 macroscopic VGCF 5 MPa secant modulus (literature target, NOT DEM)"},
        "E_agc_MPa": {"value": 500.0, "source": "assumed_unverified [미확인] continuum modulus"},
        "sig_inter_MPa_pouch": {"value": 0.30, "source": "Stage 1-3 DEM pouch binder=none/1x sigma_max (0.21-0.31 MPa)"},
        "sig_inter_MPa_mold": {"value": 0.87, "source": "DEM_LOWER_BOUND_ONLY (DEM broke intralayer at 0.58-0.83 MPa; placed above sig_intra to illustrate mode flip)"},
        "sig_intra_MPa": {"value": 0.55, "source": "Mold anchored to Stage 1-3 intralayer_AgC (0.54-0.61 MPa); applying same value to Pouch is assumed_unverified [미확인]"},
        "GI_inter_Jm2_pouch": {"value": 0.012, "source": "Stage 1-3 DEM pouch G_DEM (~0.011 J/m2)"},
        "GI_inter_Jm2_mold": {"value": 0.032, "source": "Illustrative 2.67x vs Pouch (consistent with localized G_DEM ratio ~2.4-2.8x; DEM Mold G_DEM is intralayer lower bound)"},
        "GI_intra_Jm2": {"value": 0.024, "source": "Stage 1-3 DEM Mold G_DEM intralayer lower bound (~0.026 J/m2)"},
        "tau_and_GII": {"value": "tau_inter=0.25/0.72, tau_intra=0.45, GII=0.025/0.068/0.050", "source": "NO_DEM_SOURCE_YET [미확인] (B1 production on HOLD; illustrative placeholders only)"},
    }

    if args.smoke:
        with tempfile.TemporaryDirectory(prefix="s8_c1_smoke_") as td:
            tdir = Path(td)
            r_p = run_one_moose_case(args.moose_bin, "Pouch_demo", pouch_params, tdir)
            r_m = run_one_moose_case(args.moose_bin, "Mold_demo", mold_params, tdir)
            assert r_p["dominant_failure_mode"] == "interface_delamination", f"Unexpected Pouch mode: {r_p}"
            assert r_m["dominant_failure_mode"] == "intralayer_AgC", f"Unexpected Mold mode: {r_m}"
            print(json.dumps({
                "smoke_c1": "PASS",
                "conceptual_demo_scope": "2D_plane_strain_mode_transition_conceptual_demo",
                "manuscript_status": "HOLD_LOCAL_DEV_ONLY",
                "no_absolute_failure_load_claim": True,
                "scale_gap_guardrail": guardrail,
                "parameter_source_table": parameter_source_table,
                "Pouch_demo": r_p,
                "Mold_demo": r_m,
            }, indent=2, ensure_ascii=False))
            return

    args.out_dir.mkdir(parents=True, exist_ok=True)
    r_p = run_one_moose_case(args.moose_bin, "Pouch_2D_CZM", pouch_params, args.out_dir)
    r_m = run_one_moose_case(args.moose_bin, "Mold_2D_CZM", mold_params, args.out_dir)
    summary = {
        "stage": "Stage 8 C1 MOOSE 2D Plane-Strain Dual-CZM Conceptual Multiscale Demo",
        "manuscript_status": "HOLD_LOCAL_DEV_ONLY",
        "no_absolute_failure_load_claim": True,
        "scale_gap_guardrail": guardrail,
        "parameter_source_table": parameter_source_table,
        "cases": [r_p, r_m],
    }
    (args.out_dir / "stage8_c1_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
