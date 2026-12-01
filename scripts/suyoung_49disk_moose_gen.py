#!/usr/bin/env python3
"""Generate area-preserving NxN (default 7x7 = 49 disks) 2D O-grid disk + rigid 4-wall
MOOSE mesh (.msh) and AD-Stress SEAM-MERGED open-arc mortar HHT-alpha input (.i).

Key architectural optimization:
  Instead of N*(N-1)*2 + 4*N = 112 separate Contact blocks (196 LM variables),
  merge all N collinear pairs along each column seam i (i=0..N-2) and each row seam j (j=0..N-2),
  plus 4 wall seams => ONLY 2*(N-1) + 4 = 16 Contact blocks (28 LM variables)!
  Note (AGY review P2-3): diagonal neighbors (s+1, j+1) share the same column/row seam; under
  symmetric frictional compaction their diagonal gap stays positive and inactive, whereas during
  lateral buckling (e.g. frictionless mu=0) oblique rays (+30..+45 deg) can project diagonally.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path

D = 0.1
R = D / 2.0
ALPHA = 0.6
X0, Y0 = 0.15, 0.15
PHI0 = 0.78
WALL_T = 0.01

E_DISK = 1e7
NU_DISK = 0.45
YIELD_DISK = 4e5
RHO_DISK = 1000.0
E_WALL = 1e10
NU_WALL = 0.30
C_S = math.sqrt((E_DISK / (2.0 * (1.0 + NU_DISK))) / RHO_DISK)
V0 = 0.034 * C_S  # 1.996548746349992 m/s


def signed_area(xy: list[tuple[float, float]], q: list[int]) -> float:
    s = 0.0
    for k in range(4):
        x0, y0 = xy[q[k]]
        x1, y1 = xy[q[(k + 1) % 4]]
        s += x0 * y1 - y0 * x1
    return 0.5 * s


def ogrid(cx: float, cy: float, R_nom: float, Rb: float, alpha: float, ns: int, nr: int):
    a = alpha * R_nom
    xy: list[tuple[float, float]] = []

    def add(p):
        xy.append(p)
        return len(xy) - 1

    G = [[add((cx - a + 2 * a * i / ns, cy - a + 2 * a * j / ns)) for j in range(ns + 1)] for i in range(ns + 1)]
    inner = [
        [G[ns][j] for j in range(ns + 1)],          # p=0: right
        [G[ns - i][ns] for i in range(ns + 1)],     # p=1: top
        [G[0][ns - j] for j in range(ns + 1)],      # p=2: left
        [G[i][0] for i in range(ns + 1)],           # p=3: bot
    ]
    P = []
    for p in range(4):
        cols = []
        for m in range(ns + 1):
            th = -math.pi / 4 + p * math.pi / 2 + (math.pi / 2) * m / ns
            x0, y0 = xy[inner[p][m]]
            x1, y1 = cx + Rb * math.cos(th), cy + Rb * math.sin(th)
            col = [inner[p][m]]
            for k in range(1, nr + 1):
                if m == 0 and p > 0:
                    col.append(P[p - 1][ns][k])
                elif m == ns and p == 3:
                    col.append(P[0][0][k])
                else:
                    t = k / nr
                    col.append(add(((1 - t) * x0 + t * x1, (1 - t) * y0 + t * y1)))
            cols.append(col)
        P.append(cols)
    quads = [[G[i][j], G[i + 1][j], G[i + 1][j + 1], G[i][j + 1]] for i in range(ns) for j in range(ns)]
    for p in range(4):
        for m in range(ns):
            for k in range(nr):
                quads.append([P[p][m][k], P[p][m][k + 1], P[p][m + 1][k + 1], P[p][m + 1][k]])
    for q in quads:
        if signed_area(xy, q) < 0:
            q.reverse()
    quadrant_edges = []
    for p in range(4):
        edges = [(P[p][m][nr], P[p][m + 1][nr]) for m in range(ns)]
        quadrant_edges.append(edges)
    return xy, quads, quadrant_edges


def linspace(a: float, b: float, n: int) -> list[float]:
    step = (b - a) / n
    v = [a + i * step for i in range(n + 1)]
    v[-1] = b
    return v


def wall_rect(x0: float, x1: float, y0: float, y1: float, nx: int, ny: int):
    xs = linspace(x0, x1, nx)
    ys = linspace(y0, y1, ny)
    xy = [(x, y) for y in ys for x in xs]
    quads = []
    for j in range(ny):
        for i in range(nx):
            n0 = j * (nx + 1) + i
            quads.append([n0, n0 + 1, n0 + (nx + 1) + 1, n0 + (nx + 1)])
    bot = [i for i in range(nx + 1)]
    top = [ny * (nx + 1) + i for i in range(nx + 1)]
    left = [j * (nx + 1) for j in range(ny + 1)]
    right = [j * (nx + 1) + nx for j in range(ny + 1)]
    return xy, quads, bot, top, left, right


def build_nxn_mesh_seams(n_grid: int, ns: int, nr: int, out_msh: Path, trim_corners: int = 0) -> dict:
    """Emit seam-merged open-arc physical sidesets:
      Walls:
        1000=floor_face, 1001=lid_face, 1002=left_face, 1003=right_face
        1100..1103 = wall node sets
      Disks facing walls (secondary):
        2000 = bot arcs of row j=0 (faces floor 1000)
        2001 = top arcs of row j=N-1 (faces lid 1001)
        2002 = left arcs of col i=0 (faces left 1002)
        2003 = right arcs of col i=N-1 (faces right 1003)
      Horizontal column seams s = 0..N-2 (between col s and col s+1):
        3000 + s = right arcs of col s   (secondary)
        3100 + s = left  arcs of col s+1 (primary)
      Vertical row seams r = 0..N-2 (between row r and row r+1):
        4000 + r = top arcs of row r   (secondary)
        4100 + r = bot arcs of row r+1 (primary)
    """
    n_disks = n_grid * n_grid
    width = math.sqrt(n_disks * math.pi * R * R / PHI0)
    pitch = width / n_grid
    nc = 4 * ns
    poly_ratio = (nc / (2.0 * math.pi)) * math.sin(2.0 * math.pi / nc)
    Rb = R / math.sqrt(poly_ratio)

    xy: list[tuple[float, float]] = []
    elems: list[tuple[int, int, list[int]]] = []
    total_disk_area = 0.0
    disk_quads = 0

    for i in range(n_grid):
        for j in range(n_grid):
            cx = X0 + (i + 0.5) * pitch
            cy = Y0 + (j + 0.5) * pitch
            off = len(xy)
            dxy, dq, q_edges = ogrid(cx, cy, R, Rb, ALPHA, ns, nr)
            total_disk_area += sum(signed_area(dxy, q) for q in dq)
            disk_quads += len(dq)
            xy.extend(dxy)
            for q in dq:
                elems.append((3, 1, [off + n + 1 for n in q]))
            # Map each quadrant p=0(right),1(top),2(left),3(bot) to its seam physical tag!
            tag_right = 2003 if (i == n_grid - 1) else (3000 + i)
            tag_left  = 2002 if (i == 0)          else (3100 + (i - 1))
            tag_top   = 2001 if (j == n_grid - 1) else (4000 + j)
            tag_bot   = 2000 if (j == 0)          else (4100 + (j - 1))
            tags = [tag_right, tag_top, tag_left, tag_bot]
            for p, edges in enumerate(q_edges):
                tag = tags[p]
                sub_edges = edges[trim_corners : len(edges) - trim_corners] if trim_corners > 0 else edges
                for a, b in sub_edges:
                    elems.append((1, tag, [off + a + 1, off + b + 1]))

    nw = n_grid * (2 * ns)
    wall_specs = [
        (1000, 1100, X0, X0 + width, Y0 - WALL_T, Y0, nw, 1, "top"),
        (1001, 1101, X0, X0 + width, Y0 + width, Y0 + width + WALL_T, nw, 1, "bot"),
        (1002, 1102, X0 - WALL_T, X0, Y0, Y0 + width, 1, nw, "right"),
        (1003, 1103, X0 + width, X0 + width + WALL_T, Y0, Y0 + width, 1, nw, "left"),
    ]
    for face_tag, node_tag, wx0, wx1, wy0, wy1, nx, ny, side in wall_specs:
        off = len(xy)
        wxy, wq, bot, top, left, right = wall_rect(wx0, wx1, wy0, wy1, nx, ny)
        xy.extend(wxy)
        for q in wq:
            elems.append((3, 2, [off + n + 1 for n in q]))
        edge_nodes = {"bot": bot, "top": top, "left": left, "right": right}[side]
        if side in ("top", "left"):
            edge_nodes = list(reversed(edge_nodes))
        for k in range(len(edge_nodes) - 1):
            elems.append((1, face_tag, [off + edge_nodes[k] + 1, off + edge_nodes[k + 1] + 1]))
        for k in range(len(wxy)):
            elems.append((15, node_tag, [off + k + 1]))

    lines = ["$MeshFormat", "2.2 0 8", "$EndMeshFormat", "$Nodes", str(len(xy))]
    lines += [f"{i + 1} {x!r} {y!r} 0" for i, (x, y) in enumerate(xy)]
    lines += ["$EndNodes", "$Elements", str(len(elems))]
    lines += [f"{k + 1} {et} 2 {tag} {tag} {' '.join(map(str, conn))}" for k, (et, tag, conn) in enumerate(elems)]
    lines += ["$EndElements", ""]
    blob = ("\n".join(lines)).encode("ascii")
    out_msh.write_bytes(blob)

    exact_area = n_disks * math.pi * R * R
    u_084 = width * (1.0 - PHI0 / 0.84)
    u_090 = width * (1.0 - PHI0 / 0.90)
    u_095 = width * (1.0 - PHI0 / 0.95)
    return {
        "n_grid": n_grid,
        "n_disks": n_disks,
        "ns": ns,
        "nr": nr,
        "ring_nodes": nc,
        "disk_quads": disk_quads,
        "total_nodes": len(xy),
        "total_elems": len(elems),
        "width_m": width,
        "pitch_m": pitch,
        "Rb_m": Rb,
        "measured_disk_area_m2": total_disk_area,
        "exact_disk_area_m2": exact_area,
        "area_rel_err": abs(total_disk_area - exact_area) / exact_area,
        "initial_disk_gap_m": pitch - 2.0 * Rb,
        "initial_wall_gap_m": (pitch / 2.0) - Rb,
        "true_sagitta_mm": Rb * (1.0 - math.cos(math.pi / nc)) * 1000.0,
        "targets_m": {"phi_084": u_084, "phi_090": u_090, "phi_095": u_095},
        "msh_sha256": hashlib.sha256(blob).hexdigest(),
    }


def build_moose_input_seams(
    stats: dict,
    msh_name: str,
    mu: float,
    v_lid: float,
    end_disp_m: float,
    dt_init_m: float,
    dt_max_m: float,
    hht_alpha: float,
    c_normal: float,
    c_tangential: float,
    solver_type: str,
    num_steps: int,
    out_i: Path,
    quasi_static: bool = False,
    line_search: str = "none",
    nl_max_its: int = 35,
    checkpoint: bool = False,
    unload_disp_m: float = 0.0,
) -> dict:
    n = stats["n_grid"]
    beta = 0.25 * (1.0 - hht_alpha) ** 2
    gamma = 0.5 - hht_alpha
    load_t = end_disp_m / v_lid
    end_t = (end_disp_m + unload_disp_m) / v_lid
    dt_init = dt_init_m / v_lid
    dt_max = dt_max_m / v_lid
    if unload_disp_m > 0.0:
        down_expr = f"if(t <= {load_t:.17g}, -{v_lid:.17g}*t, -{end_disp_m:.17g} + {v_lid:.17g}*(t - {load_t:.17g}))"
    else:
        down_expr = f"-{v_lid:.17g}*t"

    if quasi_static:
        kernels_blk = """[Kernels]
  [stress_x]
    type = ADStressDivergenceTensors
    variable = disp_x
    component = 0
    block = '1 2'
    use_displaced_mesh = true
  []
  [reg_x]
    type = TimeDerivative
    variable = disp_x
    block = 1
  []
  [stress_y]
    type = ADStressDivergenceTensors
    variable = disp_y
    component = 1
    block = '1 2'
    use_displaced_mesh = true
  []
  [reg_y]
    type = TimeDerivative
    variable = disp_y
    block = 1
  []
[]"""
        time_int_blk = """  [TimeIntegrator]
    type = ImplicitEuler
  []"""
    else:
        kernels_blk = f"""[Kernels]
  [stress_x]
    type = ADDynamicStressDivergenceTensors
    variable = disp_x
    component = 0
    alpha = {hht_alpha}
    block = '1 2'
    use_displaced_mesh = true
  []
  [inertia_x]
    type = InertialForce
    variable = disp_x
    alpha = {hht_alpha}
    block = 1
  []
  [stress_y]
    type = ADDynamicStressDivergenceTensors
    variable = disp_y
    component = 1
    alpha = {hht_alpha}
    block = '1 2'
    use_displaced_mesh = true
  []
  [inertia_y]
    type = InertialForce
    variable = disp_y
    alpha = {hht_alpha}
    block = 1
  []
[]"""
        time_int_blk = f"""  [TimeIntegrator]
    type = NewmarkBeta
    beta = {beta:.17g}
    gamma = {gamma:.17g}
  []"""

    sync_ts = sorted(set(
        [stats["targets_m"][k] / v_lid for k in ("phi_084", "phi_090", "phi_095") if stats["targets_m"][k] <= end_disp_m + 1e-12]
        + [load_t, end_t]
    ))
    chk_blk = """  [chk]
    type = Checkpoint
    num_files = 4
    time_step_interval = 1
  []""" if checkpoint else ""

    contact_blocks = []
    pp_blocks = []
    pen_aux_vars = []
    pen_aux_kernels = []
    pen_pp_blocks = []
    seam_names = []

    def add_seam(name: str, primary: int, secondary: int, frictional: bool, add_force_pp: bool):
        seam_names.append(name)
        if frictional and mu > 0.0:
            cb = f"""  [{name}]
    primary = {primary}
    secondary = {secondary}
    formulation = mortar
    model = coulomb
    friction_coefficient = {mu}
    c_normal = {c_normal}
    c_tangential = {c_tangential}
    correct_edge_dropping = true
  []"""
            uo = f"lm_weightedvelocities_object_{name}"
        else:
            cb = f"""  [{name}]
    primary = {primary}
    secondary = {secondary}
    formulation = mortar
    model = frictionless
    c_normal = {c_normal}
    correct_edge_dropping = true
  []"""
            uo = f"lm_weightedgap_object_{name}"
        contact_blocks.append(cb)
        if add_force_pp:
            for comp, sfx in (("y", "fy"), ("x", "fx"), ("magnitude", "mag")):
                pp_blocks.append(f"""  [{name}_{sfx}]
    type = MortarContactForce
    weighted_gap_uo = {uo}
    component = {comp}
  []""")
        pvar = f"pen_{name}"
        pen_aux_vars.append(f"  [{pvar}]\n  []")
        pen_aux_kernels.append(f"""  [{pvar}]
    type = PenetrationAux
    variable = {pvar}
    quantity = distance
    boundary = {secondary}
    paired_boundary = {primary}
    execute_on = 'INITIAL TIMESTEP_END'
  []""")
        pen_pp_blocks.append(f"""  [max_{pvar}]
    type = NodalExtremeValue
    variable = {pvar}
    boundary = {secondary}
    value_type = max
  []""")

    # 6 horizontal column seams + 6 vertical row seams + 4 wall seams = 16 seams total!
    for s in range(n - 1):
        add_seam(f"hseam_{s}", 3100 + s, 3000 + s, True, False)
    for r in range(n - 1):
        add_seam(f"vseam_{r}", 4100 + r, 4000 + r, True, False)
    add_seam("floor_all", 1000, 2000, False, True)
    add_seam("lid_all",   1001, 2001, False, True)
    add_seam("left_all",  1002, 2002, False, True)
    add_seam("right_all", 1003, 2003, False, True)

    if solver_type == "mumps":
        petsc_in = "-pc_type -pc_factor_mat_solver_type -mat_mumps_icntl_14"
        petsc_val = "lu mumps 80"
    elif solver_type == "superlu_dist":
        petsc_in = "-pc_type -pc_factor_mat_solver_type"
        petsc_val = "lu superlu_dist"
    else:
        petsc_in = "-pc_type -pc_factor_shift_type"
        petsc_val = "lu NONZERO"

    inp = f"""[GlobalParams]
  displacements = 'disp_x disp_y'
  volumetric_locking_correction = true
[]
[Mesh]
  [file]
    type = FileMeshGenerator
    file = {msh_name}
  []
[]
[Variables]
  [disp_x]
  []
  [disp_y]
  []
[]
{kernels_blk}
[BCs]
  [walls_x]
    type = DirichletBC
    variable = disp_x
    boundary = '1100 1101 1102 1103'
    value = 0
  []
  [fixed_y]
    type = DirichletBC
    variable = disp_y
    boundary = '1100 1102 1103'
    value = 0
  []
  [moving_y]
    type = FunctionDirichletBC
    variable = disp_y
    boundary = 1101
    function = down
  []
[]
[Functions]
  [down]
    type = ParsedFunction
    expression = '{down_expr}'
  []
[]
[Materials]
  [strain]
    type = ADComputeFiniteStrain
    block = '1 2'
  []
  [disk_tensor]
    type = ADComputeIsotropicElasticityTensor
    youngs_modulus = {E_DISK:.17g}
    poissons_ratio = {NU_DISK:.17g}
    block = 1
  []
  [j2]
    type = ADIsotropicPlasticityStressUpdate
    yield_stress = {YIELD_DISK:.17g}
    hardening_constant = 0
    block = 1
  []
  [disk_stress]
    type = ADComputeMultipleInelasticStress
    inelastic_models = j2
    block = 1
  []
  [density]
    type = GenericConstantMaterial
    prop_names = density
    prop_values = {RHO_DISK:.17g}
    block = 1
  []
  [wall_tensor]
    type = ADComputeIsotropicElasticityTensor
    youngs_modulus = {E_WALL:.17g}
    poissons_ratio = {NU_WALL:.17g}
    block = 2
  []
  [wall_stress]
    type = ADComputeFiniteStrainElasticStress
    block = 2
  []
[]
[Contact]
{chr(10).join(contact_blocks)}
[]
[AuxVariables]
{chr(10).join(pen_aux_vars)}
[]
[AuxKernels]
{chr(10).join(pen_aux_kernels)}
[]
[Postprocessors]
  [lid_y]
    type = AverageNodalVariableValue
    variable = disp_y
    boundary = 1001
  []
  [nl_its]
    type = NumNonlinearIterations
  []
{chr(10).join(pp_blocks)}
{chr(10).join(pen_pp_blocks)}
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
  petsc_options_iname = '{petsc_in}'
  petsc_options_value = '{petsc_val}'
  l_max_its = 50
  nl_rel_tol = 1e-6
  nl_abs_tol = 1e-5
  nl_max_its = {nl_max_its}
  line_search = {line_search}
  end_time = {end_t:.17g}
  dtmin = 1e-7
  dtmax = {dt_max:.17g}
  num_steps = {num_steps}
  [TimeStepper]
    type = IterationAdaptiveDT
    dt = {dt_init:.17g}
    optimal_iterations = 16
    iteration_window = 5
    growth_factor = 1.5
    cutback_factor = 0.5
  []
  abort_on_solve_fail = false
{time_int_blk}
[]
[Outputs]
  file_base = out
  [csv]
    type = CSV
    precision = 17
    sync_times = '{' '.join(f'{t:.17g}' for t in sync_ts)}'
  []
  [exodus]
    type = Exodus
    sync_only = true
    sync_times = '{' '.join(f'{t:.17g}' for t in sync_ts)}'
  []
{chk_blk}
[]
"""
    blob = inp.replace("\r\n", "\n").encode("utf-8")
    out_i.write_bytes(blob)
    return {
        "n_seams": len(seam_names),
        "mu": mu,
        "v_lid_m_s": v_lid,
        "v_over_V0": v_lid / V0,
        "hht_alpha": hht_alpha,
        "newmark_beta": beta,
        "newmark_gamma": gamma,
        "c_normal": c_normal,
        "c_tangential": c_tangential,
        "end_disp_m": end_disp_m,
        "end_time_s": end_t,
        "dt_init_m": dt_init_m,
        "dt_max_m": dt_max_m,
        "solver_type": solver_type,
        "input_sha256": hashlib.sha256(blob).hexdigest(),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n-grid", type=int, default=7)
    ap.add_argument("--ns", type=int, default=8)
    ap.add_argument("--nr", type=int, default=2)
    ap.add_argument("--mu", type=float, default=0.5)
    ap.add_argument("--v-factor", type=float, default=1.0)
    ap.add_argument("--end-disp-m", type=float, default=0.1265)
    ap.add_argument("--dt-init-m", type=float, default=0.00025)
    ap.add_argument("--dt-max-m", type=float, default=0.00175)
    ap.add_argument("--hht-alpha", type=float, default=-0.05)
    ap.add_argument("--c-normal", type=float, default=1e6)
    ap.add_argument("--c-tangential", type=float, default=1e6)
    ap.add_argument("--solver", default="mumps", choices=["mumps", "superlu_dist", "lu"])
    ap.add_argument("--num-steps", type=int, default=800)
    ap.add_argument("--quasi-static", action="store_true")
    ap.add_argument("--trim-corners", type=int, default=0)
    ap.add_argument("--line-search", default="none")
    ap.add_argument("--nl-max-its", type=int, default=35)
    ap.add_argument("--checkpoint", action="store_true")
    ap.add_argument("--unload-disp-m", type=float, default=0.0)
    ap.add_argument("--out-dir", type=Path, required=True)
    a = ap.parse_args()

    a.out_dir.mkdir(parents=True, exist_ok=True)
    msh_path = a.out_dir / "disks.msh"
    inp_path = a.out_dir / "disks.i"
    mstats = build_nxn_mesh_seams(a.n_grid, a.ns, a.nr, msh_path, trim_corners=a.trim_corners)
    mstats["trim_corners"] = a.trim_corners
    istats = build_moose_input_seams(
        stats=mstats,
        msh_name="disks.msh",
        mu=a.mu,
        v_lid=V0 * a.v_factor,
        end_disp_m=a.end_disp_m,
        dt_init_m=a.dt_init_m,
        dt_max_m=a.dt_max_m,
        hht_alpha=a.hht_alpha,
        c_normal=a.c_normal,
        c_tangential=a.c_tangential,
        solver_type=a.solver,
        num_steps=a.num_steps,
        out_i=inp_path,
        quasi_static=a.quasi_static,
        line_search=a.line_search,
        nl_max_its=a.nl_max_its,
        checkpoint=a.checkpoint,
        unload_disp_m=a.unload_disp_m,
    )
    istats["quasi_static"] = a.quasi_static
    istats["line_search"] = a.line_search
    istats["nl_max_its"] = a.nl_max_its
    istats["checkpoint"] = a.checkpoint
    istats["unload_disp_m"] = a.unload_disp_m
    meta = {**mstats, **istats}
    (a.out_dir / "meta.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(meta, indent=2))


if __name__ == "__main__":
    main()
