#!/usr/bin/env python3
"""
Stage 6B Overnight Follow-Up — VGCF Bond-Breakage F_cr Sweep + Exact Per-Stage & Per-Type Bond Logging:
  Directly resolves WAD17-01 (unknown stage timing & bond_type 1 vs 2 breakdown of the 43/148 drop in
  Stage 6 Arm B) and maps the bond failure threshold (1x, 2x, 4x, 8x all + 4x type2-only decoupling)
  at strictly fixed elastic stiffness (5 MPa E_sec = 111.54 MPa invariant).

Key guarantees:
  - 100% generic CLI (--lmp-bin, --workers, --out-dir); zero hardcoded hostnames/paths.
  - Exact per-stage surviving bond dumps via `compute bprop all property/local btype batom1 batom2`
    at 5 stages: init, after_form (150/1 MPa), after_oper (20 MPa), after_unload (0 MPa), end_peel.
  - Exact dR = delta * R* contact area and peak Hertz p95/max (delta/R) computed from archived
    contacts_raw/ dumps (zero old delta-only area formula!).
  - Strict non-truncation (Mold max_disp=1.20 um, Pouch 0.80 um), dup_steps == 0.
  - Supports --dry-run (pure Python) and --smoke-lmp <bin> (real short LAMMPS syntax/parser test).

Matches locked preregistration:
  docs/reviews/dft_carbon_peel_stage6_bonus_20261201/stage6b_fcr_and_b1_v025_preregistration.md
"""
from __future__ import annotations

import argparse
import concurrent.futures
import csv
import datetime
from decimal import Decimal, InvalidOperation
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import carbon_peel_stage1_run as s1
import carbon_peel_stage2_run as s2
import carbon_peel_stage5_p1_closure_run as s5
import carbon_peel_stage6_bonus_run as s6


# Base Stage 6 Arm B failure thresholds (Kr, Ks, Kt, Kb and damping gr, gs, gt, gb stay STRICTLY FIXED!)
# bond_coeff 1 (intra-fiber, 120 bonds): Kr Ks Kt Kb  Fcr Fcs Tct Tcb  gr gs gt gb
B1_STIFF = "1.9635e7 2.6432e6 2.0650e4 2.6845e4"
B1_DAMP = "180.0 65.0 0.47 0.53"
B1_THRESH_BASE = (1.2300e5, 6.0000e4, 3.8000e3, 3.8000e3)

# bond_coeff 2 (cross-link, 28 bonds): Kr Ks Kt Kb  Fcr Fcs Tct Tcb  gr gs gt gb
B2_STIFF = "7.0000e5 3.5000e5 1.7500e3 1.7500e3"
B2_DAMP = "35.0 24.0 0.12 0.15"
B2_THRESH_BASE = (1.2000e3, 5.0000e4, 5.0000e3, 5.0000e3)

STAGE_ORDER = ("init", "after_form", "after_oper", "after_unload", "end_peel")


def build_pair_bond_block_fcr(
    ptbl: dict[tuple[int, int], tuple[float, float, float, float, float]],
    t1_scale: float,
    t2_scale: float,
) -> str:
    lines = ["pair_style granular"]
    for (i, j), (E_in, eta, nu, gamma, _) in sorted(ptbl.items()):
        lines.append(
            f"pair_coeff {i} {j} jkr {E_in:.6e} {eta:.6e} {nu:.4f} {gamma:.4f} "
            f"tangential mindlin NULL 1.0 0.30 damping viscoelastic"
        )
    t1 = [v * float(t1_scale) for v in B1_THRESH_BASE]
    t2 = [v * float(t2_scale) for v in B2_THRESH_BASE]
    lines += [
        "bond_style bpm/rotational overlay/pair yes smooth no frame particle break yes",
        f"bond_coeff 1 {B1_STIFF} {t1[0]:.6e} {t1[1]:.6e} {t1[2]:.6e} {t1[3]:.6e} {B1_DAMP}",
        f"bond_coeff 2 {B2_STIFF} {t2[0]:.6e} {t2[1]:.6e} {t2[2]:.6e} {t2[3]:.6e} {B2_DAMP}",
    ]
    return "\n".join(lines)


def _bond_snapshot_block(tag: str) -> str:
    """Emit LAMMPS commands to dump exact surviving (btype, batom1, batom2) list cleanly."""
    return f"""dump db_{tag} all local 1 bonds_{tag}.dump index c_bprop[1] c_bprop[2] c_bprop[3]
run 0
undump db_{tag}
variable nb_{tag} equal $(bonds)
print "STATE_BONDS_{tag.upper()} nb=${{nb_{tag}}}" """


def _inject_compaction_dumps(compaction_lmp: str) -> str:
    """Insert exact bond & peak-contact dumps right after STATE_FORM and STATE_OPER without altering physics."""
    form_marker = 'print "STATE_FORM Ptop=${Ptop_form} Pbot=${Pbot_form} ztop=${z_form}"'
    oper_marker = 'print "STATE_OPER Ptop=${Ptop_oper} Pbot=${Pbot_oper} ztop=${z_oper}"'
    assert form_marker in compaction_lmp, "Missing STATE_FORM marker in build_compaction_lmp"
    assert oper_marker in compaction_lmp, "Missing STATE_OPER marker in build_compaction_lmp"

    form_inject = (
        form_marker
        + "\n"
        + _bond_snapshot_block("after_form")
        + "\n"
        + """compute ploc_pk all property/local patom1 patom2 ptype1 ptype2
compute pdat_pk all pair/local dist force
dump dp_pk all local 1 pairs_peak_comp.dump index c_ploc_pk[1] c_ploc_pk[2] c_ploc_pk[3] c_ploc_pk[4] c_pdat_pk[1] c_pdat_pk[2]
dump da_pk all custom 1 atoms_peak_comp.dump id type x y z radius
run 0
undump dp_pk
undump da_pk
uncompute ploc_pk
uncompute pdat_pk"""
    )
    oper_inject = oper_marker + "\n" + _bond_snapshot_block("after_oper")
    out = compaction_lmp.replace(form_marker, form_inject, 1)
    out = out.replace(oper_marker, oper_inject, 1)
    return out


def build_stage6b_peel_deck(
    spec: dict[str, Any],
    bed: dict[str, Any],
    ptbl: dict[tuple[int, int], tuple[float, float, float, float, float]],
    smoke_mode: bool = False,
) -> str:
    branch = spec["pressure_branch"]
    P_form = float(spec["P_form_MPa"])
    P_oper = float(spec["P_oper_MPa"])
    v_pull = float(spec["velocity_mps"])
    max_disp = float(spec["max_disp_um"])
    t1_scale = float(spec["type1_thresh_scale"])
    t2_scale = float(spec["type2_thresh_scale"])
    save_traj = bool(spec.get("save_traj", True))
    dt = 5.0e-6
    A_app = bed["A_app_um2"]
    area_scale = A_app / 4.0
    f_stop_nN = (10.0 if branch == "mold" else 5.0) * area_scale
    peak_thr_nN = (150.0 if branch == "mold" else 50.0) * area_scale
    bot_ids_str = " ".join(str(i) for i in bed["bot_grip_ids"])
    pb_block = build_pair_bond_block_fcr(ptbl, t1_scale=t1_scale, t2_scale=t2_scale)

    if smoke_mode:
        compaction_lmp = f"""run 20
variable Ptop_form equal $(v_Ptop)
variable Pbot_form equal $(v_Pbot)
variable z_form equal $(v_ztop)
print "STATE_FORM Ptop=${{Ptop_form}} Pbot=${{Pbot_form}} ztop=${{z_form}}"
{_bond_snapshot_block("after_form")}
compute ploc_pk all property/local patom1 patom2 ptype1 ptype2
compute pdat_pk all pair/local dist force
dump dp_pk all local 1 pairs_peak_comp.dump index c_ploc_pk[1] c_ploc_pk[2] c_ploc_pk[3] c_ploc_pk[4] c_pdat_pk[1] c_pdat_pk[2]
dump da_pk all custom 1 atoms_peak_comp.dump id type x y z radius
run 0
undump dp_pk
undump da_pk
uncompute ploc_pk
uncompute pdat_pk
run 20
variable Ptop_oper equal $(v_Ptop)
variable Pbot_oper equal $(v_Pbot)
variable z_oper equal $(v_ztop)
print "STATE_OPER Ptop=${{Ptop_oper}} Pbot=${{Pbot_oper}} ztop=${{z_oper}}"
{_bond_snapshot_block("after_oper")}
"""
        unload_block = """thermo_style custom step v_Pbot ke bonds
variable Ptop delete
unfix wtop
uncompute ftop
run 20
unfix fdrag
run 20"""
        n_chunk_steps = 40
        max_chunks = 1
        print_every = 10
        pair_every = 20
        traj_line = ""
    else:
        compaction_lmp = _inject_compaction_dumps(s2.build_compaction_lmp(branch, P_form, P_oper))
        unload_block = """# Mode B: smooth unload to 0 MPa & free-contact equilibrium
variable z_base equal $(v_ztop)
variable s0 equal $(step)
variable v_p equal 0.40
variable i delete
variable i loop 300
label u_loop
  run 500 pre yes post no
  variable zcur equal $(v_ztop)
  variable pcur equal $(v_Ptop)
  variable scur equal $(step)
  variable z_base equal ${zcur}
  variable s0 equal ${scur}
  variable v_p equal 0.40
  if "${pcur} <= 1.0e-5" then "jump SELF u_done"
next i
jump SELF u_loop
label u_done

variable z_base equal $(v_ztop)
variable s0 equal $(step)
variable v_p equal 1.00
run 2000
thermo_style custom step v_Pbot ke bonds
variable Ptop delete
unfix wtop
uncompute ftop

run 30000
unfix fdrag
run 35000"""
        n_chunk_steps = 20000
        max_chunks = int(math.ceil(max_disp / (v_pull * n_chunk_steps * dt)))
        print_every = 200
        pair_every = 2000
        traj_line = "dump dtraj all custom 4000 peel_traj.lammpstrj id type x y z radius" if save_traj else ""

    return f"""units micro
dimension 3
boundary p p f
atom_style bpm/sphere
atom_modify map yes
newton on off
comm_modify vel yes cutoff 0.55
special_bonds lj/coul 1.0 1.0 1.0

read_data bed.data extra/bond/per/atom 8 extra/special/per/atom 16
set group all quat 1 0 0 0

group cnf_grp type 1
group agc_grp type 2 3
group bot_grip id {bot_ids_str}

{pb_block}

neighbor 0.15 bin
neigh_modify delay 0 every 1 check yes

compute bprop all property/local btype batom1 batom2

variable z_base equal {bed['z_top_start']:.8f}
variable s0 equal 0
variable v_p equal 0.0
variable ztop equal "v_z_base + v_v_p * (step - v_s0) * dt"

fix wbot all wall/gran granular hertz/material 2.0e7 2.0e5 0.30 tangential mindlin NULL 1.0 0.0 damping viscoelastic zplane 0.0 NULL contacts
fix wtop all wall/gran granular hertz/material 2.0e7 2.0e5 0.30 tangential mindlin NULL 1.0 0.0 damping viscoelastic zplane NULL v_ztop contacts
fix fdrag all viscous 0.12
fix int all nve/bpm/sphere

compute ftop all reduce sum f_wtop[4]
compute fbot all reduce sum f_wbot[4]
variable Ptop equal "-c_ftop / ({A_app:.4f} * 1000.0)"
variable Pbot equal "c_fbot / ({A_app:.4f} * 1000.0)"

timestep {dt:.8e}
thermo 20000
thermo_style custom step v_ztop v_Ptop v_Pbot ke bonds

{_bond_snapshot_block("init")}

{compaction_lmp}

{unload_block}

compute zmax_agc agc_grp reduce max z
compute zmax_cnf cnf_grp reduce max z
run 0

variable z_agc_top_eq equal $(c_zmax_agc)
variable z_cnf_top_eq equal $(c_zmax_cnf)
variable z_grip_cut equal "v_z_agc_top_eq - 0.25"
variable z_int_eq equal "v_z_cnf_top_eq - 0.10"
variable z_tb_lo equal "v_z_int_eq - 0.30"
variable z_tb_hi equal "v_z_int_eq + 0.45"
variable z_bb_lo equal "v_z_int_eq - 0.55"
variable z_bb_hi equal "v_z_int_eq + 0.35"

region r_top_grip block INF INF INF INF ${{z_grip_cut}} INF
group tmp_tg region r_top_grip
group top_grip intersect tmp_tg agc_grp

region r_top_band block INF INF INF INF ${{z_tb_lo}} ${{z_tb_hi}}
group tmp_tb region r_top_band
group tmp_tb2 intersect tmp_tb agc_grp
group top_band subtract tmp_tb2 top_grip

region r_bot_band block INF INF INF INF ${{z_bb_lo}} ${{z_bb_hi}}
group tmp_bb region r_bot_band
group tmp_bb2 intersect tmp_bb cnf_grp
group bot_band subtract tmp_bb2 bot_grip

group grips union top_grip bot_grip
group free_grp subtract all grips

variable ke_eq equal $(ke)
variable pbot_eq equal $(v_Pbot)
variable nb_post_comp equal $(bonds)
print "STATE_ZERO z_agc_top=${{z_agc_top_eq}} z_cnf_top=${{z_cnf_top_eq}} z_int=${{z_int_eq}} ke=${{ke_eq}} Pbot=${{pbot_eq}} nb=${{nb_post_comp}}"
{_bond_snapshot_block("after_unload")}

thermo_style custom step ke bonds
variable Pbot delete
unfix int
unfix wbot
uncompute fbot
fix wfloor all wall/gran granular hertz/material 2.0e7 2.0e5 0.30 tangential mindlin NULL 1.0 0.0 damping viscoelastic zplane -0.05 NULL

reset_timestep 0
velocity all set 0.0 0.0 0.0

compute fz_top top_grip reduce sum fz
compute fz_bot bot_grip reduce sum fz
compute z_tb top_band reduce ave z
compute z_bb bot_band reduce ave z
compute z_tg top_grip reduce ave z

run 0
variable z_tb0 equal $(c_z_tb)
variable z_bb0 equal $(c_z_bb)
variable z_tg0 equal $(c_z_tg)
variable disp_band equal "(c_z_tb - c_z_bb) - (v_z_tb0 - v_z_bb0)"
variable disp_grip equal "c_z_tg - v_z_tg0"
variable F_top equal "-c_fz_top"
variable F_bot equal "c_fz_bot"
variable t_us equal "step * dt"

fix ftrace all print {print_every} "$(step) ${{t_us}} ${{disp_band}} ${{disp_grip}} ${{F_top}} ${{F_bot}} $(ke)" file pull_trace.txt screen no title "step time_us disp_band_um disp_grip_um F_top_nN F_bot_nN ke"
compute ploc all property/local patom1 patom2 ptype1 ptype2
compute pdat all pair/local dist force
dump dp_s0 all local 1 pairs_step0.dump index c_ploc[1] c_ploc[2] c_ploc[3] c_ploc[4] c_pdat[1] c_pdat[2]
dump da_s0 all custom 1 atoms_step0.dump id type x y z radius
dump dpair all local {pair_every} pairs.dump index c_ploc[1] c_ploc[2] c_ploc[3] c_ploc[4] c_pdat[1] c_pdat[2]
dump datom all custom {n_chunk_steps} atoms_key.dump id type x y z
{traj_line}

# Snapshot static step 0 before engaging top_grip velocity
run 0
undump dp_s0
undump da_s0

fix int_free free_grp nve/bpm/sphere
fix f_bot bot_grip move linear 0.0 0.0 0.0
fix f_top top_grip move linear 0.0 0.0 {v_pull:.8f}

variable peak_seen equal 0
variable zero_streak equal 0
variable c loop {max_chunks}
label pull_loop
  run {n_chunk_steps}
  variable dg_now equal $(v_disp_grip)
  variable ft_now equal $(v_F_top)
  variable abs_ft equal "abs(v_ft_now)"
  if "${{ft_now}} > {peak_thr_nN:.1f}" then "variable peak_seen equal 1"
  variable zs_next equal "v_zero_streak + 1"
  variable zs_val equal $(v_zs_next)
  if "${{peak_seen}} == 1 && ${{dg_now}} >= 0.25 && ${{abs_ft}} < {f_stop_nN:.1f}" then &
    "variable zero_streak equal ${{zs_val}}" &
  else &
    "variable zero_streak equal 0"
  if "${{zero_streak}} >= 2" then "jump SELF pull_done"
next c
jump SELF pull_loop
label pull_done

{_bond_snapshot_block("end_peel")}
"""


_STRICT_INT_RE = re.compile(r"^[+-]?[0-9]+$")
_LAMMPS_BOX_BC_CODES = frozenset({"pp", "ff", "fs", "fm", "sf", "ss", "sm", "mf", "ms", "mm"})


def _parse_strict_int_token(tok: str) -> int:
    """Parse an exact ASCII base-10 integer token (rejecting floats, underscores, or non-numeric garbage, 3D-W02/3F-W01)."""
    s = tok.strip()
    if not s or not _STRICT_INT_RE.fullmatch(s):
        raise ValueError(f"invalid strict integer token: {tok!r}")
    return int(s)


def _parse_strict_nonneg_int_value(raw: Any) -> tuple[int | None, bool, str]:
    """Validate an engine marker bond count with exact Decimal arithmetic before any float conversion (3E-W02).

    Accepts exact finite non-negative integer strings/ints/floats (e.g. '108', '108.0', 108, 108.0);
    rejects booleans, NaN/Inf, negative/signed values (including '-0', '-1e-400'), and any non-zero
    fractional part (including '108.000000000000001' or '1e-400') without raising.
    """
    if isinstance(raw, bool) or raw is None:
        return None, False, "invalid_engine_marker_type"
    if isinstance(raw, int):
        if raw < 0:
            return None, False, "negative_engine_marker"
        return int(raw), True, "ok"
    if isinstance(raw, str):
        s = raw.strip()
        if not s:
            return None, False, "empty_engine_marker"
        if "_" in s:
            return None, False, "non_numeric_engine_marker"
        try:
            d = Decimal(s)
        except InvalidOperation:
            return None, False, "non_numeric_engine_marker"
        if not d.is_finite():
            return None, False, "nonfinite_engine_marker"
        if d.is_signed():
            return None, False, "negative_engine_marker"
        tup = d.as_tuple()
        digits = tup.digits
        exp = tup.exponent
        assert isinstance(exp, int)
        if exp < 0:
            frac_len = -exp
            if frac_len >= len(digits):
                if any(dg != 0 for dg in digits):
                    return None, False, "non_integer_engine_marker"
                return 0, True, "ok"
            if any(dg != 0 for dg in digits[-frac_len:]):
                return None, False, "non_integer_engine_marker"
            int_digits = digits[:-frac_len]
            i = 0
            while i < len(int_digits) - 1 and int_digits[i] == 0:
                i += 1
            sig = int_digits[i:]
            if len(sig) > 18:
                return None, False, "out_of_range_engine_marker"
            return int("".join(str(dg) for dg in sig)), True, "ok"
        if all(dg == 0 for dg in digits):
            return 0, True, "ok"
        i = 0
        while i < len(digits) - 1 and digits[i] == 0:
            i += 1
        sig = digits[i:]
        if len(sig) + exp > 18:
            return None, False, "out_of_range_engine_marker"
        return int("".join(str(dg) for dg in sig)) * (10 ** exp), True, "ok"
    if isinstance(raw, float):
        if not math.isfinite(raw):
            return None, False, "nonfinite_engine_marker"
        if raw < 0.0 or math.copysign(1.0, raw) < 0.0:
            return None, False, "negative_engine_marker"
        if not raw.is_integer():
            return None, False, "non_integer_engine_marker"
        return int(raw), True, "ok"
    return None, False, "non_numeric_engine_marker"


def parse_bond_engine_markers(text: str) -> dict[str, dict[str, Any]]:
    """Parse STATE_BONDS_* lines strictly: validate EVERY nb= token on every line with exact Decimal rules (3E-W02)."""
    out: dict[str, dict[str, Any]] = {}
    valid_keys = {f"STATE_BONDS_{st.upper()}" for st in STAGE_ORDER}

    def _record(key: str, nb_tok: str | None, val: int | None, ok: bool, rsn: str) -> None:
        if key not in out:
            out[key] = {"nb": val if ok else None, "marker_valid": ok, "marker_reason": rsn, "raw_tokens": [nb_tok]}
            return
        prev = out[key]
        prev["raw_tokens"].append(nb_tok)
        if not ok:
            prev["nb"] = None
            prev["marker_valid"] = False
            prev["marker_reason"] = rsn
        elif prev["marker_valid"] and prev["nb"] != val:
            prev["nb"] = None
            prev["marker_valid"] = False
            prev["marker_reason"] = "conflicting_duplicate_engine_marker"

    for raw_ln in text.splitlines():
        s = raw_ln.strip()
        if not s.startswith("STATE_BONDS_"):
            continue
        parts = s.split()
        key = parts[0]
        if key not in valid_keys:
            continue
        nb_toks = [tok[3:] for tok in parts[1:] if tok.startswith("nb=")]
        if not nb_toks:
            _record(key, None, None, False, "missing_nb_token")
        else:
            for nb_tok in nb_toks:
                val, ok, rsn = _parse_strict_nonneg_int_value(nb_tok)
                _record(key, nb_tok, val, ok, rsn)
    return out


def try_parse_bond_dump(path: Path) -> tuple[set[tuple[int, int, int]] | None, bool, str]:
    """Strictly parse a single-snapshot LAMMPS local bond dump (index c_bprop[1] c_bprop[2] c_bprop[3]).

    R2-6B03 / 3D-W01 / 3D-W02 / 3E-W01 / 3F-W01 fail-closed contract:
      - Consumes strictly in order with exact header token matching:
        ITEM: TIMESTEP -> ITEM: NUMBER OF ENTRIES -> ITEM: BOX BOUNDS (exact box-type header & exact
        per-line column width with finite lo <= hi bounds) -> ITEM: ENTRIES (exact 'ENTRIES' token) ->
        exact declared unique data rows -> EOF.
      - Distinguishes a syntactically valid 0-bond dump from missing, 0-byte, truncated,
        overlong, duplicate-bond, or malformed files.
      - Maps semantic bond columns by header name (c_bprop[1..3] or btype/batom1/batom2) in any
        order, requires exact per-row column count matching the header, parses type/IDs/index
        as strict integers, and rejects duplicate bond keys so len(bonds) == n_entries.
    Returns (bonds_set_or_None, parse_ok, reason_str).
    """
    if not path.is_file():
        return None, False, "missing_file"
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return None, False, "unreadable_file"
    if not text.strip():
        return None, False, "empty_file"
    lines = text.splitlines()
    n = len(lines)
    idx = 0

    def _skip_blank() -> None:
        nonlocal idx
        while idx < n and not lines[idx].strip():
            idx += 1

    # 1) Strict ITEM: TIMESTEP + single exact integer timestep
    _skip_blank()
    if idx >= n or lines[idx].split() != ["ITEM:", "TIMESTEP"]:
        return None, False, "unexpected_or_missing_timestep_header"
    if idx + 1 >= n:
        return None, False, "missing_timestep_value"
    ts_parts = lines[idx + 1].split()
    if len(ts_parts) != 1:
        return None, False, "invalid_timestep_value"
    try:
        _parse_strict_int_token(ts_parts[0])
    except ValueError:
        return None, False, "invalid_timestep_value"
    idx += 2

    # 2) Strict ITEM: NUMBER OF ENTRIES + single non-negative integer
    _skip_blank()
    if idx >= n or lines[idx].split() != ["ITEM:", "NUMBER", "OF", "ENTRIES"]:
        return None, False, "unexpected_or_missing_number_of_entries"
    if idx + 1 >= n:
        return None, False, "missing_number_of_entries_value"
    ne_parts = lines[idx + 1].split()
    if len(ne_parts) != 1:
        return None, False, "invalid_number_of_entries"
    try:
        n_entries = _parse_strict_int_token(ne_parts[0])
    except ValueError:
        return None, False, "invalid_number_of_entries"
    if n_entries < 0:
        return None, False, "negative_number_of_entries"
    idx += 2

    # 3) Strict ITEM: BOX BOUNDS (exact header tokens + exact box-type column width & finite lo<=hi bounds, 3F-W01)
    _skip_blank()
    if idx >= n:
        return None, False, "unexpected_or_missing_box_bounds"
    box_toks = lines[idx].split()
    if len(box_toks) < 3 or box_toks[:3] != ["ITEM:", "BOX", "BOUNDS"]:
        return None, False, "unexpected_or_missing_box_bounds"
    box_rest = box_toks[3:]
    if len(box_rest) == 3 and all(c in _LAMMPS_BOX_BC_CODES for c in box_rest):
        expected_box_cols = 2
    elif len(box_rest) == 6 and box_rest[:3] == ["xy", "xz", "yz"] and all(c in _LAMMPS_BOX_BC_CODES for c in box_rest[3:]):
        expected_box_cols = 3
    else:
        return None, False, "invalid_box_bounds_header"
    if idx + 3 >= n:
        return None, False, "truncated_box_bounds"
    for b_off in (1, 2, 3):
        bparts = lines[idx + b_off].split()
        if len(bparts) != expected_box_cols:
            return None, False, "malformed_box_bounds"
        if any("_" in tok for tok in bparts):
            return None, False, "non_numeric_box_bounds"
        try:
            bvals = [float(tok) for tok in bparts]
        except ValueError:
            return None, False, "non_numeric_box_bounds"
        if not all(math.isfinite(v) for v in bvals):
            return None, False, "nonfinite_box_bounds"
        if bvals[0] > bvals[1]:
            return None, False, "inverted_box_bounds"
    idx += 4

    # 4) Strict ITEM: ENTRIES immediately after BOX BOUNDS (exact 'ENTRIES' token; rejects ENTRIES_WRONG & pre-header rows, 3E-W01/3F-W01!)
    _skip_blank()
    if idx >= n:
        return None, False, "unexpected_record_before_entries"
    ent_toks = lines[idx].split()
    if len(ent_toks) < 2 or ent_toks[0] != "ITEM:" or ent_toks[1] != "ENTRIES":
        return None, False, "unexpected_record_before_entries"
    hdr_cols = ent_toks[2:]
    if len(hdr_cols) < 4 or len(set(hdr_cols)) != len(hdr_cols):
        return None, False, "invalid_entries_columns"
    if all(c in hdr_cols for c in ("c_bprop[1]", "c_bprop[2]", "c_bprop[3]")):
        i_bt = hdr_cols.index("c_bprop[1]")
        i_a1 = hdr_cols.index("c_bprop[2]")
        i_a2 = hdr_cols.index("c_bprop[3]")
    elif all(c in hdr_cols for c in ("btype", "batom1", "batom2")):
        i_bt = hdr_cols.index("btype")
        i_a1 = hdr_cols.index("batom1")
        i_a2 = hdr_cols.index("batom2")
    else:
        return None, False, "missing_required_bond_column_names"
    i_idx = hdr_cols.index("index") if "index" in hdr_cols else None
    idx += 1

    # 5) Require exact n_entries parseable unique bond rows (no truncation, no duplicates, no trailing rows, 3E-W01)
    if idx + n_entries > n:
        return None, False, "truncated_entries_rows"
    bonds: set[tuple[int, int, int]] = set()
    for _ in range(n_entries):
        parts = lines[idx].split()
        idx += 1
        if len(parts) != len(hdr_cols):
            return None, False, "malformed_entry_row"
        try:
            if i_idx is not None:
                _parse_strict_int_token(parts[i_idx])
            bt = _parse_strict_int_token(parts[i_bt])
            a1 = _parse_strict_int_token(parts[i_a1])
            a2 = _parse_strict_int_token(parts[i_a2])
        except ValueError:
            return None, False, "non_integer_entry_row"
        if a1 > a2:
            a1, a2 = a2, a1
        bkey = (bt, a1, a2)
        if bkey in bonds:
            return None, False, "duplicate_bond_entry"
        bonds.add(bkey)

    # 6) Reject any non-empty trailing rows after declared NUMBER OF ENTRIES (single-snapshot contract)
    if any(ln.strip() for ln in lines[idx:]):
        return None, False, "extra_trailing_rows_after_entries"
    return bonds, True, ("ok_zero_bonds" if n_entries == 0 else "ok")


def parse_bond_dump(path: Path) -> set[tuple[int, int, int]]:
    """Strict wrapper around try_parse_bond_dump raising ValueError on truncated/malformed dumps."""
    bonds, ok, reason = try_parse_bond_dump(path)
    if not ok or bonds is None:
        raise ValueError(f"Invalid LAMMPS bond dump {path}: {reason}")
    return bonds


def analyze_bond_stages(tdir: Path, states: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """Compute exact per-stage surviving counts & per-transition broken counts by bond type (1=intra, 2=cross).

    R2-6B03 / 3E-W01 / 3E-W02 strict fail-closed contract:
      - Distinguishes valid 0-bond dumps from missing, 0-byte, truncated, duplicate-bond, or malformed dumps.
      - Validates independent engine STATE_BONDS_* markers strictly (exact non-negative integer; rejects
        NaN/Inf, fractional values like 108.49, and conflicting duplicate markers without crashing).
      - Propagates None to transitions & top-level vgcf_bond_stats on invalid dumps, marker mismatches,
        or invalid/conflicting engine markers.
    """
    sets: dict[str, set[tuple[int, int, int]] | None] = {}
    counts: dict[str, dict[str, Any]] = {}
    for st in STAGE_ORDER:
        p = tdir / f"bonds_{st}.dump"
        dump_present = p.is_file()
        bset, parse_ok, parse_reason = try_parse_bond_dump(p) if dump_present else (None, False, "missing_file")
        sets[st] = bset if parse_ok else None
        st_entry = states.get(f"STATE_BONDS_{st.upper()}")
        marker_present = isinstance(st_entry, dict) and (
            ("marker_valid" in st_entry) or ("nb" in st_entry and st_entry.get("nb") is not None)
        )
        marker_valid: bool | None = None
        marker_reason = "missing"
        lmp_nb: int | None = None
        if marker_present and isinstance(st_entry, dict):
            if "marker_valid" in st_entry:
                marker_valid = bool(st_entry["marker_valid"])
                marker_reason = str(st_entry.get("marker_reason", "ok" if marker_valid else "invalid"))
                if marker_valid:
                    lmp_nb, marker_valid, marker_reason = _parse_strict_nonneg_int_value(st_entry.get("nb"))
            else:
                lmp_nb, marker_valid, marker_reason = _parse_strict_nonneg_int_value(st_entry.get("nb"))

        if parse_ok and bset is not None:
            t1 = sum(1 for bt, _, _ in bset if bt == 1)
            t2 = sum(1 for bt, _, _ in bset if bt == 2)
            other = len(bset) - t1 - t2
            tot: int | None = len(bset)
        else:
            t1 = t2 = other = tot = None

        if not dump_present:
            matches: bool | None = None
            scope = "unverified_missing_dump"
        elif not parse_ok:
            matches = None
            scope = "unverified_invalid_dump"
        elif not marker_present:
            matches = None
            scope = "unverified_missing_engine_marker"
        elif marker_valid is not True or lmp_nb is None:
            matches = None
            scope = "unverified_invalid_engine_marker"
        else:
            matches = (tot == lmp_nb)
            scope = "independent_engine_marker_verified" if matches else "mismatch_dump_vs_engine_marker"

        counts[st] = {
            "dump_file_present": dump_present,
            "dump_parse_ok": parse_ok,
            "dump_parse_reason": parse_reason,
            "total": tot,
            "type1_intra": t1,
            "type2_cross": t2,
            "other": other,
            "lammps_bonds_var": lmp_nb,
            "engine_marker_present": marker_present,
            "engine_marker_valid": marker_valid,
            "engine_marker_reason": marker_reason,
            "dump_matches_lammps": matches,
            "verification_scope": scope,
        }

    transitions: dict[str, dict[str, int | None]] = {}
    for a, b in zip(STAGE_ORDER[:-1], STAGE_ORDER[1:]):
        sa, sb = sets[a], sets[b]
        ca, cb = counts[a], counts[b]
        bad_a = (sa is None) or (ca["dump_matches_lammps"] is False) or (ca["engine_marker_valid"] is False)
        bad_b = (sb is None) or (cb["dump_matches_lammps"] is False) or (cb["engine_marker_valid"] is False)
        if bad_a or bad_b:
            transitions[f"{a}_to_{b}"] = {
                "broken_total": None,
                "broken_type1_intra": None,
                "broken_type2_cross": None,
                "gained_unexpected": None,
            }
        else:
            assert sa is not None and sb is not None
            lost = sa - sb
            gained = sb - sa
            transitions[f"{a}_to_{b}"] = {
                "broken_total": len(lost),
                "broken_type1_intra": sum(1 for bt, _, _ in lost if bt == 1),
                "broken_type2_cross": sum(1 for bt, _, _ in lost if bt == 2),
                "gained_unexpected": len(gained),
            }
    return {"stages": counts, "transitions": transitions}


def _verified_stage_total(stage_rec: dict[str, Any] | None) -> int | None:
    """Return verified stage bond count iff dump parsed cleanly and engine marker did NOT fail or mismatch (3D-W03, 3E-W02)."""
    if not isinstance(stage_rec, dict):
        return None
    if stage_rec.get("dump_parse_ok") is not True:
        return None
    if stage_rec.get("dump_matches_lammps") is False:
        return None
    if stage_rec.get("engine_marker_valid") is False:
        return None
    tot = stage_rec.get("total")
    return int(tot) if (isinstance(tot, int) and not isinstance(tot, bool)) else None


def derive_vgcf_bond_stats_from_audit(bond_audit: dict[str, Any]) -> dict[str, int | None]:
    """Derive top-level vgcf_bond_stats coherently from verified bond_stage_type_audit (3D-W03).

    Propagates None whenever an endpoint dump failed parsing or mismatched the independent engine
    marker (preventing both int-None TypeError crashes and false broken counts like 148 on mismatch).
    """
    st_c = bond_audit.get("stages", {}) if isinstance(bond_audit, dict) else {}
    n_init = _verified_stage_total(st_c.get("init"))
    n_post = _verified_stage_total(st_c.get("after_unload"))
    n_end = _verified_stage_total(st_c.get("end_peel"))
    brk_comp = max(0, n_init - n_post) if (n_init is not None and n_post is not None) else None
    brk_peel = max(0, n_post - n_end) if (n_post is not None and n_end is not None) else None
    return {
        "nbonds_vgcf_init": n_init,
        "nbonds_vgcf_post_comp": n_post,
        "nbonds_vgcf_end": n_end,
        "nbonds_broken_comp": brk_comp,
        "nbonds_broken_peel": brk_peel,
    }


def normalize_stage6b_reused_receipt(prev: dict[str, Any], out_dir: Path, cid: str) -> dict[str, Any]:
    """Return a non-mutating derived copy of a reused receipt, recomputing audit & top-level bond stats from disk (R2-6B03, 3D-W03).

    Preserves the verbatim archived receipt untouched on disk AND records its historical audit &
    top-level stats under `archived_bond_stage_type_audit_verbatim` / `archived_vgcf_bond_stats_verbatim`,
    while deriving BOTH live `bond_stage_type_audit` and live `vgcf_bond_stats` coherently from
    the raw `bonds_raw/<cid>/bonds_*.dump` and `engine_state_markers.txt` files on disk.
    """
    derived = json.loads(json.dumps(prev))
    bdir = out_dir / "bonds_raw" / cid
    marker_file = bdir / "engine_state_markers.txt"
    raw_states = parse_bond_engine_markers(marker_file.read_text(encoding="utf-8")) if marker_file.is_file() else {}

    if "bond_stage_type_audit" in prev:
        derived["archived_bond_stage_type_audit_verbatim"] = json.loads(json.dumps(prev["bond_stage_type_audit"]))
    if "vgcf_bond_stats" in prev:
        derived["archived_vgcf_bond_stats_verbatim"] = json.loads(json.dumps(prev["vgcf_bond_stats"]))
    live_audit = analyze_bond_stages(bdir, raw_states)
    derived["bond_stage_type_audit"] = live_audit
    derived["vgcf_bond_stats"] = derive_vgcf_bond_stats_from_audit(live_audit)
    derived["audit_schema_version"] = "r2_6b03_v5"
    derived["derived_on_reuse"] = True
    return derived


def compute_exact_contact_metrics(
    pairs_path: Path,
    A_app_um2: float,
    ptbl: dict[tuple[int, int], tuple[float, float, float, float, float]],
) -> dict[str, Any]:
    """Exact dR = delta * R* contact area & Hertz delta/R quantiles (abs(fn) > 1e-12, method='nearest')."""
    snaps, _ = s2.parse_pairs_dump_custom(pairs_path, A_app_um2, ptbl)
    snap = next(iter(snaps.values())) if snaps else {}
    # Also compute p95/max delta/R across all active contacts (abs(fn) > 1e-12)
    dR_ratios: list[float] = []
    lines = pairs_path.read_text(encoding="utf-8").splitlines()
    idx = 0
    n = len(lines)
    while idx < n:
        if lines[idx].strip() == "ITEM: NUMBER OF ENTRIES":
            n_entries = int(lines[idx + 1].strip())
            idx += 2
            while idx < n and not lines[idx].startswith("ITEM: ENTRIES"):
                idx += 1
            idx += 1
            for _ in range(n_entries):
                parts = lines[idx].split()
                idx += 1
                if len(parts) < 7:
                    continue
                fn = float(parts[6])
                if abs(fn) <= 1e-12:
                    continue
                t1, t2 = int(parts[3]), int(parts[4])
                dist = float(parts[5])
                r1, r2 = s1.RADII_BY_TYPE[t1], s1.RADII_BY_TYPE[t2]
                delta = max(0.0, (r1 + r2) - dist)
                dR_ratios.append(delta / min(r1, r2))
            break
        idx += 1
    arr = np.array(dR_ratios, dtype=float)
    return {
        "n_active_all": int(len(arr)),
        "n_inter": int(snap.get("n_inter", 0)),
        "A_real_over_A_app_exact_dR": round(float(snap.get("area_ratio_inter", 0.0)), 6),
        "p95_delta_over_R_all": round(float(np.quantile(arr, 0.95, method="nearest")), 5) if len(arr) else 0.0,
        "max_delta_over_R_all": round(float(np.max(arr)), 5) if len(arr) else 0.0,
    }


def build_stage6b_specs() -> list[dict[str, Any]]:
    w_base = {
        "W_scenario": "DFT_CC_0p332_AgC_0p493",
        "W_CC_Jm2": 0.332,
        "W_AgC_Jm2": 0.493,
        "W_label": "DFT_2body_basal_CC_0.332__graphite3L_AgC_0.493",
        "mode": "B",
        "binder": "none",
        "seed": 101,
        "velocity_mps": 0.10,
        "E_CB_GPa": 5.0,
        "E_CNF_GPa": 10.0,
        "save_traj": True,
    }

    def note(tag: str) -> str:
        return (
            f"결합제: 계면·Ag-C 결합제 없음 (binder=none, Stage 6B {tag} · 5시점 유형별 결합 원덤프 로깅); "
            f"축척: 실제 입자 1:1 (2x2 um, A_app=4 um^2); 강성: E_CB=5.0/E_CNF=10.0 GPa (5 MPa E_sec=111.54 MPa 불변); "
            f"실물 표면: W_CC=0.332/W_AgC=0.493 (DFT 2체 기저면 한정 · 45 C 가정 [미확인] · W 역보정 0건 · W_ad!=G_DEM); "
            f"JKR 절단: LAMMPS granular jkr 힘 제어 (0.6931x); dR=delta*R* 정확 면적"
        )

    return [
        {
            "case_id": "S6B_fcr1x_pouch1_s101", "supersedes": "S6_vgcfbreak_pouch1_B_s101_audit",
            "pressure_branch": "pouch", "P_form_MPa": 1.0, "P_oper_MPa": 1.0, "max_disp_um": 0.80,
            "type1_thresh_scale": 1.0, "type2_thresh_scale": 1.0,
            "limits_note": note("fcr1x_pouch1"), **w_base,
        },
        {
            "case_id": "S6B_fcr1x_mold20_s101", "supersedes": "S6_vgcfbreak_mold20_B_s101_audit",
            "pressure_branch": "mold", "P_form_MPa": 150.0, "P_oper_MPa": 20.0, "max_disp_um": 1.20,
            "type1_thresh_scale": 1.0, "type2_thresh_scale": 1.0,
            "limits_note": note("fcr1x_mold20"), **w_base,
        },
        {
            "case_id": "S6B_fcr2x_all_mold20_s101", "supersedes": "new_fcr_sweep_2x",
            "pressure_branch": "mold", "P_form_MPa": 150.0, "P_oper_MPa": 20.0, "max_disp_um": 1.20,
            "type1_thresh_scale": 2.0, "type2_thresh_scale": 2.0,
            "limits_note": note("fcr2x_all_mold20"), **w_base,
        },
        {
            "case_id": "S6B_fcr4x_all_mold20_s101", "supersedes": "new_fcr_sweep_4x",
            "pressure_branch": "mold", "P_form_MPa": 150.0, "P_oper_MPa": 20.0, "max_disp_um": 1.20,
            "type1_thresh_scale": 4.0, "type2_thresh_scale": 4.0,
            "limits_note": note("fcr4x_all_mold20"), **w_base,
        },
        {
            "case_id": "S6B_fcr8x_all_mold20_s101", "supersedes": "new_fcr_sweep_8x",
            "pressure_branch": "mold", "P_form_MPa": 150.0, "P_oper_MPa": 20.0, "max_disp_um": 1.20,
            "type1_thresh_scale": 8.0, "type2_thresh_scale": 8.0,
            "limits_note": note("fcr8x_all_mold20"), **w_base,
        },
        {
            "case_id": "S6B_t2only_4x_mold20_s101", "supersedes": "new_t2only_4x_decoupling",
            "pressure_branch": "mold", "P_form_MPa": 150.0, "P_oper_MPa": 20.0, "max_disp_um": 1.20,
            "type1_thresh_scale": 1.0, "type2_thresh_scale": 4.0,
            "limits_note": note("t2only_4x_mold20"), **w_base,
        },
    ]


def run_one_case(spec: dict[str, Any], lmp_bin: str, out_dir: Path, smoke_mode: bool = False) -> dict[str, Any]:
    cid = spec["case_id"]
    ckpt = out_dir / f"_done_{cid}.json"
    if ckpt.exists() and not smoke_mode:
        print(f"[SKIP-CKPT] {cid}", flush=True)
        prev = json.loads(ckpt.read_text(encoding="utf-8"))
        return normalize_stage6b_reused_receipt(prev, out_dir, cid)

    bed = s1.build_stage1_bed(seed=spec["seed"], include_agc=True)
    ptbl = s2.build_pair_table_custom(
        W_cc=spec["W_CC_Jm2"], W_agc=spec["W_AgC_Jm2"],
        E_cb_gpa=spec["E_CB_GPa"], E_cnf_gpa=spec["E_CNF_GPa"],
    )
    deck = build_stage6b_peel_deck(spec, bed, ptbl, smoke_mode=smoke_mode)

    t0 = time.perf_counter()
    with tempfile.TemporaryDirectory(prefix=f"s6b_{cid}_") as td:
        tdir = Path(td)
        s1.write_lammps_data(bed, tdir / "bed.data")
        (tdir / "in.peel").write_text(deck, encoding="utf-8")
        proc = subprocess.run([lmp_bin, "-log", "none", "-in", "in.peel"], cwd=td, capture_output=True, text=True)
        wall = time.perf_counter() - t0
        if proc.returncode != 0:
            raise RuntimeError(f"{cid} failed (rc={proc.returncode}):\n{proc.stdout[-2500:]}\n{proc.stderr[-1500:]}")

        states = s6.parse_states(proc.stdout)
        bond_markers = parse_bond_engine_markers(proc.stdout)
        bond_audit = analyze_bond_stages(tdir, bond_markers)
        st_c = bond_audit["stages"]
        bond_stats = derive_vgcf_bond_stats_from_audit(bond_audit)
        exact_peak = compute_exact_contact_metrics(tdir / "pairs_peak_comp.dump", bed["A_app_um2"], ptbl)
        exact_step0 = compute_exact_contact_metrics(tdir / "pairs_step0.dump", bed["A_app_um2"], ptbl)

        if smoke_mode:
            return {
                "smoke_status": "PASS",
                "case_id": cid,
                "wall_s": round(wall, 2),
                "bond_audit": bond_audit,
                "exact_peak": exact_peak,
                "exact_step0": exact_step0,
            }

        res = s5.postprocess_stage5(spec, bed, ptbl, states, tdir, out_dir, wall, bond_stats=bond_stats)
        res["type1_thresh_scale"] = spec["type1_thresh_scale"]
        res["type2_thresh_scale"] = spec["type2_thresh_scale"]
        res["type2_Fcr_nN"] = round(B2_THRESH_BASE[0] * spec["type2_thresh_scale"], 2)
        res["vgcf_bond_stats"] = bond_stats
        res["bond_stage_type_audit"] = bond_audit
        res["exact_dR_peak_comp"] = exact_peak
        res["exact_dR_step0"] = exact_step0
        res["timestamp_utc"] = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")

        # Archive raw dumps & raw engine STATE_* markers for independent verification (R2-6B03)
        bdir = out_dir / "bonds_raw" / cid
        bdir.mkdir(parents=True, exist_ok=True)
        for st in STAGE_ORDER:
            src = tdir / f"bonds_{st}.dump"
            if src.exists():
                shutil.copy2(src, bdir / f"bonds_{st}.dump")
        marker_lines = [ln for ln in proc.stdout.splitlines() if ln.strip().startswith("STATE_")]
        (bdir / "engine_state_markers.txt").write_text("\n".join(marker_lines) + ("\n" if marker_lines else ""), encoding="utf-8")
        cdir = out_dir / "contacts_raw"
        cdir.mkdir(parents=True, exist_ok=True)
        for fn in ("pairs_peak_comp.dump", "atoms_peak_comp.dump", "pairs_step0.dump", "atoms_step0.dump"):
            src = tdir / fn
            if src.exists():
                shutil.copy2(src, cdir / f"{fn[:-5]}_{cid}.dump")
        traj_src = tdir / "peel_traj.lammpstrj"
        if traj_src.exists():
            tdir_out = out_dir / "trajectories"
            tdir_out.mkdir(parents=True, exist_ok=True)
            shutil.copy2(traj_src, tdir_out / f"peel_traj_{cid}.lammpstrj")

    ckpt.write_text(json.dumps(res, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tr = bond_audit["transitions"]
    print(
        f"[DONE] {cid}: sig={res['sigma_max_MPa']:.4f} MPa, G_DEM={res['G_dem_J_m2']*1e3:.2f}, "
        f"G_grip={res['G_dem_grip_J_m2']*1e3:.2f}, loc={res['break_location']}, trunc={res['truncated']}, "
        f"brk(form/oper/unld/peel)=({tr['init_to_after_form']['broken_total']}/"
        f"{tr['after_form_to_after_oper']['broken_total']}/"
        f"{tr['after_oper_to_after_unload']['broken_total']}/"
        f"{tr['after_unload_to_end_peel']['broken_total']}), "
        f"t1/t2_end=({st_c['end_peel']['type1_intra']}/{st_c['end_peel']['type2_cross']}), wall={wall:.1f}s",
        flush=True,
    )
    return res


def dry_run_self_test() -> None:
    bed = s1.build_stage1_bed(seed=101, include_agc=True)
    specs = build_stage6b_specs()
    assert len(specs) == 6
    for sp in specs:
        ptbl = s2.build_pair_table_custom(E_cb_gpa=sp["E_CB_GPa"], E_cnf_gpa=sp["E_CNF_GPa"])
        deck = build_stage6b_peel_deck(sp, bed, ptbl)
        for st in STAGE_ORDER:
            assert f"bonds_{st}.dump" in deck and f"STATE_BONDS_{st.upper()}" in deck
        assert "pairs_peak_comp.dump" in deck and "pairs_step0.dump" in deck
        assert B1_STIFF in deck and B2_STIFF in deck  # stiffness strictly invariant!
    # Synthetic bond dump parser test
    with tempfile.TemporaryDirectory(prefix="s6b_dry_") as td:
        tdir = Path(td)
        def _wb(st: str, rows: list[tuple[int, int, int]]) -> None:
            hdr = f"ITEM: TIMESTEP\n0\nITEM: NUMBER OF ENTRIES\n{len(rows)}\nITEM: BOX BOUNDS pp pp ff\n0 2\n0 2\n0 4\nITEM: ENTRIES index c_bprop[1] c_bprop[2] c_bprop[3]\n"
            body = "".join(f"{i+1} {bt} {a} {b}\n" for i, (bt, a, b) in enumerate(rows))
            (tdir / f"bonds_{st}.dump").write_text(hdr + body, encoding="utf-8")
        r0 = [(1, 1, 2), (1, 2, 3), (2, 1, 10)]
        r1 = [(1, 1, 2), (2, 1, 10)]  # broke 1 type1 in form
        r2 = [(1, 1, 2)]              # broke 1 type2 in oper
        _wb("init", r0); _wb("after_form", r1); _wb("after_oper", r2); _wb("after_unload", r2); _wb("end_peel", r2)
        states = {f"STATE_BONDS_{k.upper()}": {"nb": float(v)} for k, v in [("init", 3), ("after_form", 2), ("after_oper", 1), ("after_unload", 1), ("end_peel", 1)]}
        aud = analyze_bond_stages(tdir, states)
        assert aud["transitions"]["init_to_after_form"]["broken_type1_intra"] == 1
        assert aud["transitions"]["after_form_to_after_oper"]["broken_type2_cross"] == 1
        assert all(aud["stages"][s]["dump_matches_lammps"] is True for s in STAGE_ORDER)
        # R2-6B03 negative check: empty engine state table MUST return None/False, never True
        aud_empty = analyze_bond_stages(tdir, {})
        assert all(aud_empty["stages"][s]["lammps_bonds_var"] is None for s in STAGE_ORDER)
        assert all(aud_empty["stages"][s]["engine_marker_present"] is False for s in STAGE_ORDER)
        assert all(aud_empty["stages"][s]["dump_matches_lammps"] is None for s in STAGE_ORDER)
    print(json.dumps({"dry_run": "PASS", "n_specs": len(specs), "cases": [s["case_id"] for s in specs]}, indent=2))


def main() -> None:
    ap = argparse.ArgumentParser(description="Stage 6B VGCF F_cr sweep + per-stage/type bond audit.")
    ap.add_argument("--lmp-bin", default=os.environ.get("LAMMPS_BIN", "lmp_serial"))
    ap.add_argument("--out-dir", type=Path, default=Path("stage6b_fcr_out"))
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--smoke-lmp", action="store_true", help="Run real 20-step LAMMPS smoke check on 1 case.")
    args = ap.parse_args()

    if args.dry_run:
        dry_run_self_test()
        return

    if args.smoke_lmp:
        sp = build_stage6b_specs()[1]  # S6B_fcr1x_mold20_s101
        res = run_one_case(sp, args.lmp_bin, args.out_dir, smoke_mode=True)
        assert all(res["bond_audit"]["stages"][s]["dump_matches_lammps"] for s in STAGE_ORDER), res
        assert res["bond_audit"]["stages"]["init"]["type1_intra"] == 120
        assert res["bond_audit"]["stages"]["init"]["type2_cross"] == 28
        print(json.dumps(res, indent=2))
        return

    args.out_dir.mkdir(parents=True, exist_ok=True)
    specs = build_stage6b_specs()
    t0 = time.perf_counter()
    results = []
    with concurrent.futures.ProcessPoolExecutor(max_workers=args.workers) as ex:
        futs = [ex.submit(run_one_case, sp, args.lmp_bin, args.out_dir, False) for sp in specs]
        for fut in futs:
            results.append(fut.result())

    order = {sp["case_id"]: i for i, sp in enumerate(specs)}
    results.sort(key=lambda r: order[r["case_id"]])
    summary = {
        "stage": "Stage 6B F_cr Sweep + Per-Stage/Type Bond Audit",
        "label": "DEVELOPMENT_DATA_ONLY",
        "n_cases": len(results),
        "total_wall_s": round(time.perf_counter() - t0, 2),
        "runs": results,
    }
    (args.out_dir / "stage6b_fcr_summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(f"=== ALL {len(results)}/6 STAGE 6B CASES COMPLETE (wall={summary['total_wall_s']:.1f}s) ===", flush=True)


if __name__ == "__main__":
    main()
