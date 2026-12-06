#!/usr/bin/env python3
"""Comprehensive offline regression, adversarial tamper, lock, and C-01 / W23-01..10 tests for carbon_peel_followup_23run_pack.py."""
from __future__ import annotations

import json
import math
import os
import stat
import subprocess
import sys
import tarfile
import tempfile
import time
import unittest
from pathlib import Path
from typing import Any
from unittest import mock

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

# 이 리포에는 carbon_peel_stage6_bonus_run · carbon_peel_stage7_physics_run 원본이 없다.
# 원본이 import 경로에 없을 때만 시험 전용 대역을 넣는다 (원본이 있는 번들 · 서버에서는 아무것도 안 한다).
import wad_followup_test_standins as _wad_standins  # noqa: E402

_wad_standins.install_if_missing()

import carbon_peel_followup_23run_pack as pack  # noqa: E402
import carbon_peel_stage6b_fcr_sweep_run as s6b  # noqa: E402

_wad_standins.patch_pack_code_hashes(pack)


MOCK_SHA_A = "a" * 64
MOCK_SHA_B = "b" * 64


# ---------------------------------------------------------------------------
# Synthetic LAMMPS Artifact Generators (100% production-schema-faithful!)
# ---------------------------------------------------------------------------
def _make_bond_dump_text(rows: list[tuple[int, int, int]]) -> str:
    hdr = (
        "ITEM: TIMESTEP\n0\n"
        f"ITEM: NUMBER OF ENTRIES\n{len(rows)}\n"
        "ITEM: BOX BOUNDS pp pp ff\n0.0 2.0\n0.0 2.0\n-0.25 4.0\n"
        "ITEM: ENTRIES index c_bprop[1] c_bprop[2] c_bprop[3]\n"
    )
    body = "".join(f"{i} {bt} {a1} {a2}\n" for i, (bt, a1, a2) in enumerate(rows, 1))
    return hdr + body


def _make_pairs_dump_text(step: int, n_inter: int, dist_inter: float = 0.190) -> str:
    rows: list[str] = []
    idx = 1
    for k in range(n_inter):
        rows.append(f"{idx} {k + 1} {200 + k} 1 2 {dist_inter:.6f} 12.5")
        idx += 1
    rows.append(f"{idx} 1 2 1 1 0.245000 5.0")
    idx += 1
    rows.append(f"{idx} 200 201 2 2 0.135000 4.0")
    return (
        f"ITEM: TIMESTEP\n{step}\n"
        f"ITEM: NUMBER OF ENTRIES\n{len(rows)}\n"
        "ITEM: BOX BOUNDS pp pp ff\n0.0 2.0\n0.0 2.0\n-0.25 4.0\n"
        "ITEM: ENTRIES index c_ploc[1] c_ploc[2] c_ploc[3] c_ploc[4] c_pdat[1] c_pdat[2]\n"
        + "\n".join(rows)
        + "\n"
    )


def _make_atoms_key_dump_text(
    dz_grip: float,
    end_step: int,
    expected_counts: dict[str, int],
    frac_agc_up_target: float,
    frac_cnf_dn_target: float = 1.0,
) -> str:
    """Create a production-size 2-frame atoms_key.dump matching exact bed population (3059 for 7C, 3063 for 6C)."""
    n_cnf = expected_counts["n_cnf"]
    n_cb = expected_counts["n_cb"]
    n_ag = expected_counts["n_ag"]
    n_agc = n_cb + n_ag
    n_tot = expected_counts["n_total"]
    assert n_tot == n_cnf + n_agc
    n_cnf_dn = int(round(frac_cnf_dn_target * n_cnf))
    n_agc_up = int(round(frac_agc_up_target * n_agc))
    thresh = 0.5 * max(dz_grip, 0.05)

    f0 = [
        "ITEM: TIMESTEP\n0\n"
        f"ITEM: NUMBER OF ATOMS\n{n_tot}\n"
        "ITEM: BOX BOUNDS pp pp ff\n0.0 2.0\n0.0 2.0\n-0.25 4.0\n"
        "ITEM: ATOMS id type x y z"
    ]
    f1 = [
        f"ITEM: TIMESTEP\n{end_step}\n"
        f"ITEM: NUMBER OF ATOMS\n{n_tot}\n"
        "ITEM: BOX BOUNDS pp pp ff\n0.0 2.0\n0.0 2.0\n-0.25 4.0\n"
        "ITEM: ATOMS id type x y z"
    ]
    aid = 0
    for i in range(1, n_cnf + 1):
        aid += 1
        z0 = 0.5
        dz = 0.0 if i <= n_cnf_dn else (thresh + 0.10)
        f0.append(f"{aid} 1 0.5 0.5 {z0:.6f}")
        f1.append(f"{aid} 1 0.5 0.5 {z0 + dz:.6f}")
    agc_idx = 0
    for tp, cnt in ((2, n_cb), (3, n_ag)):
        for _ in range(cnt):
            aid += 1
            agc_idx += 1
            z0 = 1.8
            dz = (thresh + 0.15) if agc_idx <= n_agc_up else 0.0
            f0.append(f"{aid} {tp} 0.5 0.5 {z0:.6f}")
            f1.append(f"{aid} {tp} 0.5 0.5 {z0 + dz:.6f}")
    return "\n".join(f0) + "\n" + "\n".join(f1) + "\n"


def _make_pull_trace_text(
    peak_sigma_MPa: float,
    end_sigma_MPa: float,
    n_chunks: int = 26,
    v_pull: float = 0.10,
    include_exact_chunk_dup: bool = False,
    stay_above_stop: bool = False,
) -> tuple[str, int]:
    """Create a production-cadence & kinematically exact Mode-B pull_trace.txt (step=0,200,...,n_chunks*20000)."""
    last_step = n_chunks * pack.PEEL_CHUNK_STEPS
    n_steps = last_step // pack.PEEL_PRINT_EVERY
    lines = ["step time_us disp_band_um disp_grip_um F_top_nN F_bot_nN ke"]
    peak_step = min(max(pack.PEEL_CHUNK_STEPS, (n_chunks // 3) * pack.PEEL_CHUNK_STEPS), last_step)
    drop_step = (n_chunks - 1) * pack.PEEL_CHUNK_STEPS if (not stay_above_stop and n_chunks >= 26) else (last_step + 1)
    mid_floor_sig = max(0.025, end_sigma_MPa)
    for i in range(n_steps + 1):
        st = i * pack.PEEL_PRINT_EVERY
        t_us = st * pack.PEEL_DT_US
        dg = v_pull * t_us
        db = 0.8 * dg
        if i == 0:
            sig = 0.0
        elif st <= peak_step:
            sig = peak_sigma_MPa * (st / peak_step)
        elif st < drop_step:
            frac = (st - peak_step) / max(1, drop_step - peak_step)
            sig = peak_sigma_MPa * (1.0 - frac) + mid_floor_sig * frac
        else:
            sig = end_sigma_MPa
        f_top = sig * 4000.0
        f_bot = f_top * 0.995
        row_ln = f"{st} {t_us:.8f} {db:.7f} {dg:.7f} {f_top:.6f} {f_bot:.6f} 0.001000"
        lines.append(row_ln)
        if include_exact_chunk_dup and st == pack.PEEL_CHUNK_STEPS:
            lines.append(row_ln)
    return "\n".join(lines) + "\n", last_step


def _make_shear_trace_text(
    mode_tag: str,
    v_pull: float,
    max_disp: float,
    tau_peak: float = 0.92,
    end_tau: float = 0.07,
    override_end_step: int | None = None,
    mix45_early_stop_step: int | None = None,
) -> str:
    """Create a production-cadence 9-column Stage 8 shear_trace.txt (step=0,200,...,end_step)."""
    lines = ["step time_us ux_um uz_um Fx_top_nN Fz_top_nN Fx_bot_nN Fz_bot_nN ke"]
    if mode_tag == "mix45":
        vx = v_pull * math.sqrt(0.5)
        cap_chunks = int(math.ceil(max_disp / (v_pull * pack.SHEAR_CHUNK_STEPS * pack.SHEAR_DT_US)))
        cap_steps = cap_chunks * pack.SHEAR_CHUNK_STEPS
        if override_end_step is not None:
            end_step = override_end_step
        elif mix45_early_stop_step is not None:
            end_step = mix45_early_stop_step
        else:
            # Default clean early stop at 1,100,000 steps (u_tot = 0.275 um >= 0.25, 2 consecutive low-force chunks!)
            end_step = 1_100_000
        n_pts = end_step // pack.SHEAR_PRINT_EVERY
        # Keep F_tot > 150 nN near chunk 20000..400000, drop < 10 nN strictly on the last 2 chunks!
        drop_step = end_step - pack.SHEAR_CHUNK_STEPS if end_step < cap_steps else end_step + 1
        for i in range(n_pts + 1):
            st = i * pack.SHEAR_PRINT_EVERY
            t_us = st * pack.SHEAR_DT_US
            ux = vx * t_us
            uz = ux
            if i == 0:
                fx = fz = 0.0
            elif st < drop_step:
                # Peak > 150 nN at early chunks, stays >= 20 nN until drop_step so early stop triggers ONLY at end_step!
                fx = 1800.0 if st <= 200_000 else 100.0
                fz = 1600.0 if st <= 200_000 else 80.0
            else:
                fx = 1.5
                fz = 1.5
            lines.append(f"{st} {t_us:.6f} {ux:.6f} {uz:.6f} {fx:.6f} {fz:.6f} {fx:.6f} {fz:.6f} 0.001")
    else:
        full_steps = int(math.ceil(max_disp / (v_pull * pack.SHEAR_DT_US)))
        end_step = override_end_step if override_end_step is not None else full_steps
        n_pts = end_step // pack.SHEAR_PRINT_EVERY
        peak_i = max(1, n_pts // 8)
        tail_i = int(0.75 * n_pts)
        for i in range(n_pts + 1):
            st = i * pack.SHEAR_PRINT_EVERY
            t_us = st * pack.SHEAR_DT_US
            ux = v_pull * t_us
            uz = 0.35 * (ux / max(max_disp, 1e-6))
            if i == 0:
                tau = 0.0
                sig = 0.0
            elif i <= peak_i:
                tau = tau_peak * (i / peak_i)
                sig = 0.02 * tau_peak * (1.0 if i % 2 == 0 else -1.0)
            elif i < tail_i:
                f2 = (i - peak_i) / max(1, tail_i - peak_i)
                tau = tau_peak * (1.0 - f2) + end_tau * f2
                sig = 0.02 * tau_peak * (1.0 if i % 2 == 0 else -1.0)
            else:
                tau = end_tau
                sig = 0.015 * tau_peak * (1.0 if i % 2 == 0 else -1.0)
            fx = tau * 4000.0
            fz = sig * 4000.0
            lines.append(f"{st} {t_us:.6f} {ux:.6f} {uz:.6f} {fx:.6f} {fz:.6f} {fx:.6f} {fz:.6f} 0.001")
    return "\n".join(lines) + "\n"


def _build_mock_lammps_runner(call_counter: list[str], sleep_s: float = 0.0, settle_sleep_s: float = 0.0):
    """Drop-in replacement for pack._run_lammps_with_deadline emitting production-exact outputs."""
    full_bonds = [(1, 100 + i, 101 + i) for i in range(120)] + [(2, 1 + i, 50 + i) for i in range(28)]

    def _fake_run(lmp_bin: str, deck_filename: str, cwd: Path, deadline_monotonic: float | None):
        sl = settle_sleep_s if deck_filename == "in.settle" else sleep_s
        if sl > 0.0:
            t_end = time.monotonic() + sl
            while time.monotonic() < t_end:
                if deadline_monotonic is not None and time.monotonic() >= deadline_monotonic:
                    return -9, "", "timeout", sl, True
                time.sleep(min(0.01, max(0.0, t_end - time.monotonic())))
        if deadline_monotonic is not None and time.monotonic() >= deadline_monotonic:
            return -9, "", "timeout", sl, True

        deck_txt = (cwd / deck_filename).read_text(encoding="utf-8")
        call_counter.append(f"{cwd.name}:{deck_filename}")

        if deck_filename == "in.settle":
            # Read init_cnf.data atoms and emit valid settled.dump
            data_lines = (cwd / "init_cnf.data").read_text(encoding="utf-8").splitlines()
            ai = data_lines.index("Atoms # bpm/sphere") + 2
            bi = data_lines.index("Bonds")
            atom_rows = []
            for ln in data_lines[ai:bi]:
                p = ln.split()
                if len(p) >= 8:
                    atom_rows.append(f"{p[0]} {p[2]} {p[1]} {p[5]} {p[6]} {p[7]}")
            dump_txt = (
                "ITEM: TIMESTEP\n10000\n"
                f"ITEM: NUMBER OF ATOMS\n{len(atom_rows)}\n"
                "ITEM: BOX BOUNDS pp pp ff\n0.0 2.0\n0.0 2.0\n-0.25 4.0\n"
                "ITEM: ATOMS id type mol x y z\n"
                + "\n".join(atom_rows)
                + "\n"
            )
            (cwd / "settled.dump").write_text(dump_txt, encoding="utf-8", newline="\n")
            return 0, "SETTLE_OK\n", "", 0.01, False

        if deck_filename == "in.shear":
            is_mix45 = "ftot_now" in deck_txt
            mode_tag = "mix45" if is_mix45 else "mode2_freez"
            v_pull = 0.05 if is_mix45 else 0.025
            max_disp = 1.60 if is_mix45 else 0.80
            tr_txt = _make_shear_trace_text(mode_tag, v_pull=v_pull, max_disp=max_disp)
            (cwd / "shear_trace.txt").write_text(tr_txt, encoding="utf-8", newline="\n")
            last = tr_txt.splitlines()[-1].split()
            ux_end, uz_end, fx_end, fz_end = last[2], last[3], last[4], last[5]
            stdout = "\n".join(
                [
                    "STATE_FORM Ptop=148.5 Pbot=147.9 ztop=2.45",
                    "STATE_OPER Ptop=20.1 Pbot=19.9 ztop=2.55",
                    "STATE_GRIP ngrip=835 z_p95=2.82 z_raw_max=2.91 z_cut=2.57 z_hi=2.97",
                    "STATE_ZERO z_agc_top=2.82 z_cnf_top=1.55 ke=0.002 Pbot=0.0001",
                    f"STATE_DONE ux={ux_end} uz={uz_end} Fx={fx_end} Fz={fz_end}",
                ]
            ) + "\n"
            return 0, stdout, "", 0.02, False

        is_6c = "bonds_after_form.dump" in deck_txt
        if is_6c:
            is_pouch = "Phase 0a (Pouch)" in deck_txt
            if is_pouch:
                p_form, p_oper, sig_pk, end_sig = 0.98, 0.98, 0.28, 0.0005
                b_after = full_bonds
                f_up, f_cnf = 0.98, 1.0
            else:
                p_form, p_oper = 146.2, 20.1
                if "4.800000e+03" in deck_txt:  # 4x
                    sig_pk, end_sig, b_after, f_up, f_cnf = 0.62, 0.0008, full_bonds, 0.68, 1.0
                elif "2.400000e+03" in deck_txt:  # 2x
                    sig_pk, end_sig, b_after, f_up, f_cnf = 0.52, 0.0008, full_bonds[:-15], 0.72, 1.0
                else:  # 1x
                    sig_pk, end_sig, b_after, f_up, f_cnf = 0.21, 0.0005, full_bonds[:-35], 0.95, 0.40
            (cwd / "bonds_init.dump").write_text(_make_bond_dump_text(full_bonds), encoding="utf-8", newline="\n")
            for st_name in ("after_form", "after_oper", "after_unload", "end_peel"):
                (cwd / f"bonds_{st_name}.dump").write_text(_make_bond_dump_text(b_after), encoding="utf-8", newline="\n")
            tr_txt, last_st = _make_pull_trace_text(sig_pk, end_sig, n_chunks=26, include_exact_chunk_dup=True)
            (cwd / "pull_trace.txt").write_text(tr_txt, encoding="utf-8", newline="\n")
            (cwd / "pairs_peak_comp.dump").write_text(_make_pairs_dump_text(0, 40, 0.185), encoding="utf-8", newline="\n")
            p0 = _make_pairs_dump_text(0, 30, 0.192)
            p1 = _make_pairs_dump_text(last_st, 18, 0.193)
            (cwd / "pairs_step0.dump").write_text(p0, encoding="utf-8", newline="\n")
            (cwd / "pairs.dump").write_text(p0 + p1, encoding="utf-8", newline="\n")
            (cwd / "atoms_key.dump").write_text(
                _make_atoms_key_dump_text(0.26, last_st, pack.EXPECTED_ATOM_COUNTS_6C, f_up, f_cnf),
                encoding="utf-8",
                newline="\n",
            )
            stdout = "\n".join(
                [
                    f"STATE_BONDS_INIT nb={len(full_bonds)}",
                    f"STATE_FORM Ptop={p_form + 0.1:.3f} Pbot={p_form - 0.1:.3f} ztop=2.50",
                    f"STATE_BONDS_AFTER_FORM nb={len(b_after)}",
                    f"STATE_OPER Ptop={p_oper + 0.05:.3f} Pbot={p_oper - 0.05:.3f} ztop=2.55",
                    f"STATE_BONDS_AFTER_OPER nb={len(b_after)}",
                    "STATE_GRIP ngrip=612 z_raw_max=2.85 z_cut=2.60",
                    f"STATE_ZERO z_agc_top=2.85 z_cnf_top=1.50 z_int=1.40 ke=0.001 Pbot=0.0002 nb={len(b_after)}",
                    f"STATE_BONDS_AFTER_UNLOAD nb={len(b_after)}",
                    f"STATE_BONDS_END_PEEL nb={len(b_after)}",
                ]
            ) + "\n"
            return 0, stdout, "", 0.02, False

        # Track 7C
        p_tgt = 35.0
        for cand_p in (20.0, 25.0, 30.0, 35.0):
            if f"B2 P_lam={cand_p:.1f} MPa" in deck_txt:
                p_tgt = cand_p
                break
        f_up = 0.88 if p_tgt <= 20.0 else (0.85 if p_tgt <= 25.0 else (0.72 if p_tgt <= 30.0 else 0.68))
        sig_pk = 0.61 if p_tgt <= 25.0 else 0.58
        tr_txt, last_st = _make_pull_trace_text(sig_pk, 0.0005, n_chunks=26, include_exact_chunk_dup=True)
        (cwd / "pull_trace.txt").write_text(tr_txt, encoding="utf-8", newline="\n")
        (cwd / "pairs_peak_comp.dump").write_text(_make_pairs_dump_text(0, 35, 0.188), encoding="utf-8", newline="\n")
        p0 = _make_pairs_dump_text(0, 28, 0.192)
        p1 = _make_pairs_dump_text(last_st, 20, 0.193)
        (cwd / "pairs.dump").write_text(p0 + p1, encoding="utf-8", newline="\n")
        (cwd / "atoms_key.dump").write_text(
            _make_atoms_key_dump_text(0.26, last_st, pack.EXPECTED_ATOM_COUNTS_7C, f_up, 1.0),
            encoding="utf-8",
            newline="\n",
        )
        p_act = p_tgt * 0.99
        stdout = "\n".join(
            [
                "STATE_BONDS_INIT nb=136",
                f"STATE_FORM Ptop={p_act + 0.1:.4f} Pbot={p_act - 0.1:.4f} ztop=2.60",
                f"STATE_OPER Ptop={p_act + 0.1:.4f} Pbot={p_act - 0.1:.4f} ztop=2.60",
                "STATE_GRIP ngrip=740 z_p95=2.84 z_raw_max=2.92 z_cut=2.59 z_hi=2.99",
                "STATE_ZERO z_agc_top=2.84 z_cnf_top=1.55 z_int=1.45 ke=0.001 Pbot=0.0001 nb=136",
                "STATE_BONDS_END nb=136",
            ]
        ) + "\n"
        return 0, stdout, "", 0.02, False

    return _fake_run


def _write_fake_nw_caches(nw_dir: Path, lmp_bin_sha: str = pack.MOCK_SKIP_QUALIFY_SHA256) -> None:
    """Create manifest-bound settled nonwoven caches (canonical s101 + seed-unique s202/s303 + manifest)."""
    nw_dir.mkdir(parents=True, exist_ok=True)
    real_s101 = pack.REPO_ROOT / pack.DEFAULT_NW_S101_REL
    s101_dst = nw_dir / "_settled_nonwoven_cnf_s101.json"
    s101_dst.write_bytes(real_s101.read_bytes())
    manifest: dict[str, Any] = {
        "pack_version": pack.PACK_VERSION,
        "seeds": {
            "s101": {
                "seed": 101,
                "origin": "CANONICAL_AUDITED_STAGE6_S101",
                "init_cnf_sha256": pack.compute_init_cnf_sha256(101),
                "settled_file_sha256": pack.CANONICAL_NW_S101_SHA256,
                "settled_geom_sha256": pack.CANONICAL_NW_S101_GEOM_SHA256,
                "lammps_bin_sha256": lmp_bin_sha,
            }
        },
    }
    for sd in (202, 303):
        nw0 = dict(pack.s6.build_nonwoven_initial_cnf(seed=sd))
        nw0["bot_grip_ids"] = pack.compute_canonical_bot_grip_ids(nw0["atoms"])
        nw0["n_cross_bonds"] = 20
        nw0["settled_height_um"] = 1.63
        p = nw_dir / f"_settled_nonwoven_cnf_s{sd}.json"
        p.write_text(json.dumps(nw0) + "\n", encoding="utf-8")
        manifest["seeds"][f"s{sd}"] = {
            "seed": sd,
            "origin": "IMPORTED_MANIFEST_VERIFIED_CACHE",
            "init_cnf_sha256": pack.compute_init_cnf_sha256(sd),
            "settled_file_sha256": pack._sha256_file(p),
            "settled_geom_sha256": pack.compute_settled_nw_geometry_sha256(nw0),
            "lammps_bin_sha256": lmp_bin_sha,
        }
    (nw_dir / pack.NW_MANIFEST_NAME).write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


def _refresh_arm_artifact_hashes(arm_dir: Path, rec: dict[str, Any]) -> None:
    art_sha: dict[str, str] = {}
    for fp in sorted(arm_dir.rglob("*"), key=lambda x: x.relative_to(arm_dir).as_posix()):
        if fp.is_file() and fp.name != "receipt.json":
            art_sha[fp.relative_to(arm_dir).as_posix()] = pack._sha256_file(fp)
    rec["artifact_sha256s"] = art_sha
    (arm_dir / "receipt.json").write_text(json.dumps(rec, indent=2) + "\n", encoding="utf-8")


def _make_valid_prior_b1_peer(sd: int, tau: float = 0.94153, g_ii: float = 0.106601, bin_sha: str = MOCK_SHA_A) -> dict[str, Any]:
    return {
        "case_id": f"S8_mode2_freez_mold20_s{sd}_v0p05_p95",
        "seed": sd,
        "shear_mode": "mode2_freez",
        "pressure_branch": "mold",
        "P_form_MPa": 150.0,
        "P_oper_MPa": 20.0,
        "velocity_mps": 0.05,
        "max_disp_um": 0.80,
        "ux_end_um": 0.80,
        "n_rows": 16001,
        "n_atoms": 3059,
        "A_app_um2": 4.0,
        "W_CC_Jm2": 0.332,
        "W_AgC_Jm2": 0.493,
        "E_CB_GPa": 5.0,
        "E_CNF_GPa": 20.0,
        "unload_protocol": "Mode_B_unload_to_0MPa_before_shear",
        "p95_grip": True,
        "n_top_grip": 844,
        "truncated": False,
        "tail_flat_ok": True,
        "gate_status": "GATE_FAIL_DILATANCY_OR_TAIL_THRESHOLD",
        "study_status": "EXPLORATORY_POST_STRUCTURAL_HOLD",
        "prereg_b1_disposition": "STRUCTURAL_HOLD_FINAL",
        "dup_steps": 0,
        "has_nonfinite": False,
        "has_malformed": False,
        "tau_max_MPa": tau,
        "G_II_excess_protocol_J_m2": g_ii,
        "lammps_bin_sha256_16": bin_sha[:16],
        "timestamp_utc": "2026-12-04T00:00:00+00:00",
    }


class TestWadFollowup23RunPack(unittest.TestCase):
    def test_01_spec_matrix_isolation_and_check_only(self) -> None:
        specs = pack.build_followup_23run_specs()
        self.assertEqual(len(specs), 23)
        self.assertEqual(len({s["case_id"] for s in specs}), 23)
        self.assertEqual([s["track_id"] for s in specs[:3]], [pack.TRACK_8B1] * 3)
        self.assertEqual(sum(1 for s in specs if s["track_id"] == pack.TRACK_7C), 12)
        self.assertEqual(sum(1 for s in specs if s["track_id"] == pack.TRACK_6C), 8)
        self.assertEqual(sum(1 for s in specs if s["track_id"] == pack.TRACK_8B1), 3)
        for sp in specs:
            self.assertLessEqual(float(sp["P_form_MPa"]), 150.0)
            if sp["track_id"] == pack.TRACK_7C:
                self.assertTrue(sp["p95_grip"])
                self.assertEqual(sp["min_ngrip"], 300)
                self.assertEqual(sp["max_disp_um"], 1.40)
                self.assertEqual(sp["expected_atom_counts"]["n_total"], 3059)
            elif sp["track_id"] == pack.TRACK_6C:
                self.assertIn(sp["seed"], (202, 303))
                self.assertIn(sp["condition_tag"], pack.CONDITIONS_6C)
                self.assertEqual(sp["min_ngrip"], 100)
                self.assertEqual(sp["expected_atom_counts"]["n_total"], 3063)
            else:
                self.assertEqual(sp["study_status"], "EXPLORATORY_POST_STRUCTURAL_HOLD")
                self.assertEqual(sp["prereg_b1_disposition"], "STRUCTURAL_HOLD_FINAL")
                self.assertTrue(sp["p95_grip"])
                self.assertEqual(sp["min_ngrip"], 300)
        chk = pack.run_check_only(qualify_lmp=False, lmp_bin="lmp_serial")
        self.assertEqual(chk["status"], "PASS")
        self.assertEqual(chk["n_specs_total"], 23)
        self.assertEqual(chk["production_steps_run"], 0)
        self.assertEqual(chk["canonical_nw_s101_sha256"], pack.CANONICAL_NW_S101_SHA256)

    def test_02_track_7c_c01_bracketing_greyzone_nonmonotone_and_truncation(self) -> None:
        def _arm(sd: int, pf: float, f_up: float, brk: str, *, p_act: float | None = None, trunc: bool = False, lmp_sha: str = MOCK_SHA_A) -> dict[str, Any]:
            return {
                "case_id": f"S7C_plam{int(pf)}_B_s{sd}_p95",
                "seed": sd,
                "lammps_bin_sha256": lmp_sha,
                "P_fab_target_MPa": pf,
                "P_fab_actual_MPa": pf * 0.99 if p_act is None else p_act,
                "Pbot_after_unload_MPa": 0.0001,
                "grip_method": "z_p95_binary_search_ngrip_ge_300",
                "n_top_grip": 720,
                "truncated": trunc,
                "break_location": brk,
                "frac_agc_moved_up_exact": f_up,
                "frac_cnf_stayed_bot_exact": 1.0,
                "interfacial_contact_loss_frac": 0.25,
                "sigma_max_MPa": 0.60,
                "end_sigma_MPa": 0.02 if trunc else 0.001,
                "closing_stress_pct": 3.33 if trunc else 0.17,
                "G_dem_J_m2": 0.032,
                "G_dem_grip_J_m2": 0.080,
                "dup_steps": 0,
                "nonfinite_count": 0,
                "exact_dR_step0": {"A_real_over_A_app_exact_dR": 0.035},
                "exact_dR_peak_comp": {"p95_delta_over_R_all": 0.18, "max_delta_over_R_all": 0.42},
            }

        arms = [
            _arm(101, 20.0, 0.88, "mixed"),
            _arm(101, 25.0, 0.84, "mixed"),
            _arm(101, 30.0, 0.73, "intralayer_AgC"),
            _arm(101, 35.0, 0.69, "intralayer_AgC"),
            _arm(202, 20.0, 0.80224, "mixed"),
            _arm(202, 25.0, 0.74, "intralayer_AgC"),
            _arm(202, 30.0, 0.71, "intralayer_AgC"),
            _arm(202, 35.0, 0.68, "intralayer_AgC"),
            _arm(303, 20.0, 0.86, "mixed"),
            _arm(303, 25.0, 0.78, "intralayer_AgC"),
            _arm(303, 30.0, 0.72, "intralayer_AgC"),
            _arm(303, 35.0, 0.67, "intralayer_AgC"),
        ]
        ev = pack.evaluate_track_7c({a["case_id"]: a for a in arms})
        self.assertEqual(ev["per_seed"]["s101"]["status"], "STRICT_5MPa_BRACKET_QUALIFIED")
        self.assertEqual(ev["per_seed"]["s101"]["bracket_nominal_MPa"], [25.0, 30.0])
        self.assertEqual(ev["per_seed"]["s101"]["bracket_half_width_nominal_MPa"], 2.5)
        self.assertEqual(
            ev["per_seed"]["s101"]["half_width_semantics"],
            "BRACKETING_INTERVAL_HALF_WIDTH_ONLY_NOT_CI_OR_ESTIMATION_ERROR",
        )
        self.assertEqual(ev["per_seed"]["s202"]["status"], "UNBRACKETED_GREY_ZONE_ENDPOINT")
        self.assertIsNone(ev["per_seed"]["s202"]["bracket_nominal_MPa"])
        self.assertEqual(ev["per_seed"]["s303"]["status"], "WIDENED_BRACKET_DUE_TO_GREY_ZONE")
        self.assertEqual(ev["per_seed"]["s303"]["bracket_nominal_MPa"], [20.0, 30.0])
        self.assertIsNone(ev["three_seed_bracket_envelope_nominal_MPa"])

        # Non-monotone, truncated, and out-of-tolerance pressure MUST yield bracket=None
        nonmono = [_arm(101, 20.0, 0.88, "mixed"), _arm(101, 25.0, 0.72, "intralayer_AgC"), _arm(101, 30.0, 0.85, "mixed"), _arm(101, 35.0, 0.69, "intralayer_AgC")]
        self.assertEqual(pack.evaluate_track_7c({a["case_id"]: a for a in nonmono})["per_seed"]["s101"]["status"], "NON_MONOTONE_OR_UNCLASSIFIABLE")

        trunc_l = [_arm(101, 20.0, 0.88, "mixed", trunc=True), _arm(101, 25.0, 0.85, "mixed"), _arm(101, 30.0, 0.72, "intralayer_AgC"), _arm(101, 35.0, 0.69, "intralayer_AgC")]
        ev_tr = pack.evaluate_track_7c({a["case_id"]: a for a in trunc_l})
        self.assertEqual(ev_tr["per_seed"]["s101"]["status"], "INCOMPLETE_OR_INVALID_LADDER")
        self.assertIsNone(ev_tr["per_seed"]["s101"]["arms"][0]["G_dem_J_m2_untruncated"])

        bad_p = [_arm(101, 20.0, 0.88, "mixed", p_act=21.1001), _arm(101, 25.0, 0.85, "mixed"), _arm(101, 30.0, 0.72, "intralayer_AgC"), _arm(101, 35.0, 0.69, "intralayer_AgC")]
        self.assertEqual(pack.evaluate_track_7c({a["case_id"]: a for a in bad_p})["per_seed"]["s101"]["status"], "INCOMPLETE_OR_INVALID_LADDER")

    def test_03_track_6c_missing_marker_and_dump_rejected_on_resume_and_analyze(self) -> None:
        with tempfile.TemporaryDirectory(prefix="wad23_t03_") as td:
            out_dir = Path(td) / "out"
            calls: list[str] = []
            with mock.patch.object(pack, "_run_lammps_with_deadline", side_effect=_build_mock_lammps_runner(calls)):
                rc = pack.main(["--mode", "run-all", "--out-dir", str(out_dir), "--tracks", pack.TRACK_6C, "--workers", "2", "--skip-lmp-qualify", "--confirm-design-go"])
            self.assertEqual(rc, 0)
            self.assertEqual(len(calls), 8)
            self.assertFalse((out_dir / pack.CANONICAL_SUMMARY_NAME).exists())
            sub_sum = json.loads((out_dir / "wad_followup_subset_track_6c_multiseed_summary.json").read_text(encoding="utf-8"))
            t6 = sub_sum["evaluation"]["track_6c_multiseed"]
            self.assertEqual(t6["n_verified_arms"], 8)
            self.assertTrue(t6["per_seed"]["s202"]["conditions"]["mold_4x"]["strict_gt_2p0x_met"])

            cid_a = "S6C_fcr1x_mold20_s202"
            arm_a = out_dir / "arms" / cid_a
            rec_a = json.loads((arm_a / "receipt.json").read_text(encoding="utf-8"))
            m_txt = (arm_a / "engine_state_markers.txt").read_text(encoding="utf-8")
            (arm_a / "engine_state_markers.txt").write_text("\n".join(ln for ln in m_txt.splitlines() if not ln.startswith("STATE_BONDS_AFTER_FORM")) + "\n", encoding="utf-8")
            _refresh_arm_artifact_hashes(arm_a, rec_a)

            cid_b = "S6C_fcr2x_all_mold20_s202"
            (out_dir / "arms" / cid_b / "bonds_raw" / "bonds_after_oper.dump").unlink()

            cid_c = "S6C_fcr4x_all_mold20_s303"
            (out_dir / "arms" / cid_c / "bonds_raw" / "bonds_after_unload.dump").write_text("", encoding="utf-8")

            self.assertEqual(pack.main(["--mode", "analyze-only", "--out-dir", str(out_dir), "--tracks", pack.TRACK_6C]), 0)
            an = json.loads((out_dir / pack.OFFLINE_ANALYSIS_NAME).read_text(encoding="utf-8"))
            self.assertEqual(an["n_verified_arms"], 5)
            self.assertIsNone(an["unverified_diagnostics"][cid_a]["live_bond_stage_type_audit"]["stages"]["after_form"]["lammps_bonds_var"])
            self.assertIsNone(an["unverified_diagnostics"][cid_b]["live_bond_stage_type_audit"]["transitions"]["after_form_to_after_oper"]["broken_total"])
            self.assertIsNone(an["unverified_diagnostics"][cid_c]["live_vgcf_bond_stats"]["nbonds_broken_comp"])

            calls_resume: list[str] = []
            with mock.patch.object(pack, "_run_lammps_with_deadline", side_effect=_build_mock_lammps_runner(calls_resume)):
                rc2 = pack.main(["--mode", "run-all", "--out-dir", str(out_dir), "--tracks", pack.TRACK_6C, "--workers", "2", "--skip-lmp-qualify", "--confirm-design-go"])
            self.assertEqual(rc2, 0)
            self.assertEqual(len(calls_resume), 3)

    def test_04_full_23run_canonical_idempotency_and_co_tamper_rejection(self) -> None:
        with tempfile.TemporaryDirectory(prefix="wad23_t04_") as td:
            out_dir = Path(td) / "out"
            nw_dir = Path(td) / "nw"
            _write_fake_nw_caches(nw_dir)

            self.assertEqual(pack.main(["--mode", "run-all", "--out-dir", str(out_dir), "--skip-lmp-qualify"]), 1)
            self.assertFalse(out_dir.exists())

            calls: list[str] = []
            with mock.patch.object(pack, "_run_lammps_with_deadline", side_effect=_build_mock_lammps_runner(calls)):
                rc = pack.main(["--mode", "run-all", "--out-dir", str(out_dir), "--nw-cache-dir", str(nw_dir), "--workers", "4", "--skip-lmp-qualify", "--confirm-design-go"])
            self.assertEqual(rc, 0)
            self.assertEqual(len(calls), 23)
            sum_p = out_dir / pack.CANONICAL_SUMMARY_NAME
            summary = json.loads(sum_p.read_text(encoding="utf-8"))
            self.assertEqual(summary["status"], "COMPLETE")
            self.assertEqual(summary["n_verified_arms"], 23)
            self.assertEqual(summary["evaluation"]["track_7c_bridge"]["three_seed_bracket_envelope_nominal_MPa"], [25.0, 30.0])

            calls2: list[str] = []
            with mock.patch.object(pack, "_run_lammps_with_deadline", side_effect=_build_mock_lammps_runner(calls2)):
                rc2 = pack.main(["--mode", "run-all", "--out-dir", str(out_dir), "--nw-cache-dir", str(nw_dir), "--workers", "4", "--skip-lmp-qualify", "--confirm-design-go"])
            self.assertEqual(rc2, 0)
            self.assertEqual(len(calls2), 0)
            orig_summary_bytes = sum_p.read_bytes()

            # 5 co-tamper vectors (update receipt + artifact hashes)
            arm_t1 = out_dir / "arms" / "S7C_plam25_B_s101_p95"
            r1 = json.loads((arm_t1 / "receipt.json").read_text(encoding="utf-8"))
            r1["sigma_max_MPa"] = 9.99999
            _refresh_arm_artifact_hashes(arm_t1, r1)

            arm_t2 = out_dir / "arms" / "S7C_plam30_B_s101_p95"
            r2 = json.loads((arm_t2 / "receipt.json").read_text(encoding="utf-8"))
            r2["break_location"] = "mixed"
            r2["frac_agc_moved_up_exact"] = 0.91
            _refresh_arm_artifact_hashes(arm_t2, r2)

            arm_t3 = out_dir / "arms" / "S7C_plam20_B_s202_p95"
            r3 = json.loads((arm_t3 / "receipt.json").read_text(encoding="utf-8"))
            r3["P_fab_target_MPa"] = 25.0
            _refresh_arm_artifact_hashes(arm_t3, r3)

            arm_t4 = out_dir / "arms" / "S7C_plam35_B_s303_p95"
            csv_p = arm_t4 / "peel_curve_S7C_plam35_B_s303_p95.csv"
            csv_lines = csv_p.read_text(encoding="utf-8").splitlines()
            cols = csv_lines[-1].split(",")
            cols[6] = "999"
            csv_lines[-1] = ",".join(cols)
            csv_p.write_text("\n".join(csv_lines) + "\n", encoding="utf-8")
            _refresh_arm_artifact_hashes(arm_t4, json.loads((arm_t4 / "receipt.json").read_text(encoding="utf-8")))

            arm_t5 = out_dir / "arms" / "S8_mix45_mold20_s101_v0p05_p95_ext"
            mp5 = arm_t5 / "engine_state_markers.txt"
            mp5.write_text(mp5.read_text(encoding="utf-8").replace("Fx=1.500000", "Fx=40000.000000"), encoding="utf-8")
            _refresh_arm_artifact_hashes(arm_t5, json.loads((arm_t5 / "receipt.json").read_text(encoding="utf-8")))

            self.assertEqual(pack.main(["--mode", "analyze-only", "--out-dir", str(out_dir)]), 0)
            self.assertEqual(sum_p.read_bytes(), orig_summary_bytes)
            an = json.loads((out_dir / pack.OFFLINE_ANALYSIS_NAME).read_text(encoding="utf-8"))
            self.assertEqual(an["n_verified_arms"], 18)

    def test_05_os_kernel_lock_live_contention_and_crash_recovery(self) -> None:
        with tempfile.TemporaryDirectory(prefix="wad23_t05_") as td:
            out_dir = Path(td) / "out"
            ready_file = Path(td) / "ready.flag"
            crash_file = Path(td) / "crash.flag"
            holder_code = f"""
import os, sys, time
from pathlib import Path
sys.path.insert(0, {str(SCRIPT_DIR)!r})
import wad_followup_test_standins as _w
_w.install_if_missing()
import carbon_peel_followup_23run_pack as pack
lk = pack.OutDirLock(Path({str(out_dir)!r}), "HOLDER")
lk.__enter__()
Path({str(ready_file)!r}).write_text("LOCKED", encoding="utf-8")
while not Path({str(crash_file)!r}).exists():
    time.sleep(0.05)
os._exit(67)
"""
            proc = subprocess.Popen([sys.executable, "-c", holder_code])
            try:
                t0 = time.monotonic()
                while not ready_file.exists():
                    if time.monotonic() - t0 > 10.0:
                        raise RuntimeError("Lock holder failed to signal ready")
                    time.sleep(0.05)
                self.assertEqual(pack.main(["--mode", "analyze-only", "--out-dir", str(out_dir)]), 1)
                self.assertFalse((out_dir / pack.OFFLINE_ANALYSIS_NAME).exists())
                self.assertEqual(pack.main(["--mode", "run-all", "--out-dir", str(out_dir), "--skip-lmp-qualify", "--confirm-design-go"]), 1)
                crash_file.write_text("NOW", encoding="utf-8")
                self.assertEqual(proc.wait(timeout=10.0), 67)
                self.assertTrue((out_dir / pack.LOCK_FILENAME).is_file())
                self.assertEqual(pack.main(["--mode", "analyze-only", "--out-dir", str(out_dir)]), 0)
                self.assertTrue((out_dir / pack.OFFLINE_ANALYSIS_NAME).is_file())
            finally:
                if proc.poll() is None:
                    proc.kill()
                    proc.wait()

    def test_06_time_limit_partial_recovery_and_stale_staging_quarantine(self) -> None:
        with tempfile.TemporaryDirectory(prefix="wad23_t06_") as td:
            out_dir = Path(td) / "out"
            stale = out_dir / ".staging" / "S6C_stale_leftover"
            stale.mkdir(parents=True)
            (stale / "partial.txt").write_text("half written", encoding="utf-8")
            calls: list[str] = []
            with mock.patch.object(pack, "_run_lammps_with_deadline", side_effect=_build_mock_lammps_runner(calls, sleep_s=0.25)):
                rc = pack.main(["--mode", "run-all", "--out-dir", str(out_dir), "--tracks", pack.TRACK_6C, "--workers", "1", "--limit-s", "0.40", "--skip-lmp-qualify", "--confirm-design-go"])
            self.assertEqual(rc, 2)
            sub_sum = json.loads((out_dir / "wad_followup_subset_track_6c_multiseed_summary.json").read_text(encoding="utf-8"))
            self.assertEqual(sub_sum["status"], "PARTIAL_TIME_LIMIT")
            self.assertGreaterEqual(sub_sum["n_verified_arms"], 1)
            self.assertFalse(stale.exists())

    def test_07_prior_archive_order_independence_and_conflict_rejection(self) -> None:
        with tempfile.TemporaryDirectory(prefix="wad23_t07_") as td:
            tp = Path(td)
            out_dir = tp / "out"
            nw_dir = tp / "nw"
            _write_fake_nw_caches(nw_dir, lmp_bin_sha=MOCK_SHA_A)

            calls: list[str] = []
            with mock.patch.object(pack, "_run_lammps_with_deadline", side_effect=_build_mock_lammps_runner(calls)):
                rc = pack.main(["--mode", "run-all", "--out-dir", str(out_dir), "--nw-cache-dir", str(nw_dir), "--tracks", pack.TRACK_8B1, "--workers", "2", "--skip-lmp-qualify", "--mock-lmp-sha256", MOCK_SHA_A, "--confirm-design-go"])
            self.assertEqual(rc, 0)

            rec_202 = _make_valid_prior_b1_peer(202, tau=0.94153, g_ii=0.106601)
            rec_303 = _make_valid_prior_b1_peer(303, tau=0.95263, g_ii=0.111643)
            j_a = tp / "_done_S8_mode2_freez_mold20_s202_v0p05_p95.json"
            j_a.write_text(json.dumps(rec_202, sort_keys=True) + "\n", encoding="utf-8")
            t_b = tp / "prior_b.tar.gz"
            with tarfile.open(t_b, "w:gz") as tf:
                p_sum = tp / "stage8_b1_multiseed_pack_summary.json"
                p_sum.write_text(json.dumps({"cases": [rec_202, rec_303]}, sort_keys=True) + "\n", encoding="utf-8")
                tf.add(p_sum, arcname="out_stage8_b1/stage8_b1_multiseed_pack_summary.json")

            self.assertEqual(pack.main(["--mode", "analyze-only", "--out-dir", str(out_dir), "--prior-archive", str(j_a), "--prior-archive", str(t_b)]), 0)
            ev1 = json.loads((out_dir / pack.OFFLINE_ANALYSIS_NAME).read_text(encoding="utf-8"))["evaluation"]
            rp202 = ev1["track_8b1_ext_exploratory"]["optional_same_seed_rate_pairs_from_prior_archive"]["s202"]
            self.assertTrue(rp202["peer_valid"])
            self.assertIsNotNone(rp202["delta_tau_max_pct"])

            self.assertEqual(pack.main(["--mode", "analyze-only", "--out-dir", str(out_dir), "--prior-archive", str(t_b), "--prior-archive", str(j_a)]), 0)
            ev2 = json.loads((out_dir / pack.OFFLINE_ANALYSIS_NAME).read_text(encoding="utf-8"))["evaluation"]
            self.assertEqual(ev1, ev2)

            (out_dir / pack.OFFLINE_ANALYSIS_NAME).unlink()
            j_bad = tp / "conflict.json"
            j_bad.write_text(json.dumps(dict(rec_202, tau_max_MPa=0.50000), sort_keys=True) + "\n", encoding="utf-8")
            for pair in ([str(j_bad), str(t_b)], [str(t_b), str(j_bad)]):
                self.assertEqual(pack.main(["--mode", "analyze-only", "--out-dir", str(out_dir), "--prior-archive", pair[0], "--prior-archive", pair[1]]), 1)
                self.assertFalse((out_dir / pack.OFFLINE_ANALYSIS_NAME).exists())

    def test_08_qualify_lammps_binary_pass_and_w23_09_nb10_rejection(self) -> None:
        """W23-09: strict integer marker parsing rejects nb=10 when dump has 1 bond; verifies 3-atom non-degenerate rigid deck."""
        with self.assertRaises(RuntimeError):
            pack.qualify_lammps_binary("/nonexistent/path/to/lmp_serial")

        def _make_fake_lmp(tp: Path, name: str, marker_line: str) -> Path:
            if os.name == "nt":
                fp = tp / f"{name}.cmd"
                fp.write_text(
                    "@echo off\r\n"
                    "if \"%1\"==\"-help\" (echo LAMMPS - 2 Aug 2023 & exit /b 0)\r\n"
                    "(\r\n"
                    "  echo ITEM: TIMESTEP\r\n  echo 0\r\n  echo ITEM: NUMBER OF ENTRIES\r\n  echo 1\r\n"
                    "  echo ITEM: BOX BOUNDS pp pp ff\r\n  echo 0 2\r\n  echo 0 2\r\n  echo -0.25 4\r\n"
                    "  echo ITEM: ENTRIES index c_bprop[1] c_bprop[2] c_bprop[3]\r\n  echo 1 1 1 2\r\n"
                    ") > bonds_qual.dump\r\n"
                    f"echo {marker_line}\r\nexit /b 0\r\n",
                    encoding="utf-8",
                )
                return fp
            fp = tp / f"{name}.sh"
            fp.write_text(
                "#!/bin/sh\n"
                "if [ \"$1\" = \"-help\" ]; then echo 'LAMMPS - 2 Aug 2023'; exit 0; fi\n"
                "cat <<'EOF' > bonds_qual.dump\n"
                "ITEM: TIMESTEP\n0\nITEM: NUMBER OF ENTRIES\n1\nITEM: BOX BOUNDS pp pp ff\n0 2\n0 2\n-0.25 4\n"
                "ITEM: ENTRIES index c_bprop[1] c_bprop[2] c_bprop[3]\n1 1 1 2\nEOF\n"
                f"echo '{marker_line}'\nexit 0\n",
                encoding="utf-8",
                newline="\n",
            )
            fp.chmod(fp.stat().st_mode | stat.S_IEXEC)
            return fp

        with tempfile.TemporaryDirectory(prefix="wad23_t08_") as td:
            tp = Path(td)
            f_ok = _make_fake_lmp(tp, "ok", "STATE_QUAL_BONDS nb=1")
            q = pack.qualify_lammps_binary(str(f_ok))
            self.assertTrue(q["qualified"])
            self.assertEqual(q["non_degenerate_rigid_atoms"], 3)
            self.assertEqual(q["qual_bond_count"], 1)
            self.assertEqual(q["production_steps_run"], 0)
            # W23-09 exact counterexample: nb=10 MUST be rejected (not matched by substring "nb=1"!)
            f_nb10 = _make_fake_lmp(tp, "nb10", "STATE_QUAL_BONDS nb=10")
            with self.assertRaises(RuntimeError):
                pack.qualify_lammps_binary(str(f_nb10))
            f_nb2 = _make_fake_lmp(tp, "nb2", "STATE_QUAL_BONDS nb=2")
            with self.assertRaises(RuntimeError):
                pack.qualify_lammps_binary(str(f_nb2))

    # -----------------------------------------------------------------------
    # Explicit Regression Tests Reproducing Codex R1 W23-01 .. W23-10
    # -----------------------------------------------------------------------
    def test_09_w23_01_endpoint_atom_drop_dup_type_step_rejected(self) -> None:
        """W23-01: dropping stationary Ag-C atoms in end frame MUST NOT shift f_up or 7C bracket; arm excluded & bracket null."""
        with tempfile.TemporaryDirectory(prefix="wad23_w01_") as td:
            out_dir = Path(td) / "out"
            nw_dir = Path(td) / "nw"
            _write_fake_nw_caches(nw_dir)
            calls: list[str] = []
            with mock.patch.object(pack, "_run_lammps_with_deadline", side_effect=_build_mock_lammps_runner(calls)):
                self.assertEqual(
                    pack.main(["--mode", "run-all", "--out-dir", str(out_dir), "--nw-cache-dir", str(nw_dir), "--tracks", pack.TRACK_7C, "--workers", "4", "--skip-lmp-qualify", "--confirm-design-go"]),
                    0,
                )
            cid = "S7C_plam30_B_s101_p95"
            arm_dir = out_dir / "arms" / cid
            ep_p = arm_dir / f"atoms_key_endpoints_{cid}.dump"
            lines = ep_p.read_text(encoding="utf-8").splitlines()
            # Drop 500 stationary Ag-C rows from frame 1 and update frame 1 NUMBER OF ATOMS header!
            ts_idx = [i for i, ln in enumerate(lines) if ln.strip() == "ITEM: TIMESTEP"]
            self.assertEqual(len(ts_idx), 2)
            f0_lines = lines[: ts_idx[1]]
            f1_lines = lines[ts_idx[1] :]
            # Update NUMBER OF ATOMS in f1 (line 3 of f1) from 3059 -> 2559 and drop last 500 rows
            f1_hdr = f1_lines[:9]
            f1_rows = f1_lines[9:-500]
            f1_hdr[3] = str(len(f1_rows))
            ep_p.write_text("\n".join(f0_lines + f1_hdr + f1_rows) + "\n", encoding="utf-8")
            rec = json.loads((arm_dir / "receipt.json").read_text(encoding="utf-8"))
            rec["frac_agc_moved_up_exact"] = 0.86
            rec["break_location"] = "mixed"
            _refresh_arm_artifact_hashes(arm_dir, rec)

            self.assertEqual(pack.main(["--mode", "analyze-only", "--out-dir", str(out_dir), "--tracks", pack.TRACK_7C]), 0)
            an = json.loads((out_dir / pack.OFFLINE_ANALYSIS_NAME).read_text(encoding="utf-8"))
            self.assertIn(cid, an["unverified_diagnostics"])
            self.assertTrue(
                any("atoms_endpoint_id_set_mismatch" in r for r in an["unverified_diagnostics"][cid]["reasons"]),
                an["unverified_diagnostics"][cid]["reasons"],
            )
            self.assertIsNone(an["evaluation"]["track_7c_bridge"]["per_seed"]["s101"]["bracket_nominal_MPa"])
            self.assertEqual(an["evaluation"]["track_7c_bridge"]["per_seed"]["s101"]["status"], "INCOMPLETE_OR_INVALID_LADDER")

    def test_10_w23_02_conflicting_duplicate_step_rejected_both_orders(self) -> None:
        """W23-02: conflicting duplicate step rows MUST be rejected in BOTH orders; exact chunk dup allowed & counted.

        W23-02b (12-07) 뒤에도 뜻이 그대로다: 아래 가짜 충돌 (2440 vs 12000 nN · 차 9560 nN) 은 남는 줄의 곡선 최대
        기준으로 약 3.9 배 (2440 줄이 남을 때) · 약 0.80 배 (12000 줄이 남을 때) 라 두 순서 모두 새 허용폭 (1e-2) 밖이다.
        허용폭 안의 끝자리 차이는 test_17 · test_wad_w2302b_refinalize 가 본다.
        """
        with tempfile.TemporaryDirectory(prefix="wad23_w02_") as td:
            tp = Path(td)
            base_txt, _ = _make_pull_trace_text(0.61, 0.0005, n_chunks=2, include_exact_chunk_dup=True)
            p_ok = tp / "ok.txt"
            p_ok.write_text(base_txt, encoding="utf-8")
            rows, stats, ok, rsn = pack.parse_pull_trace_strict(p_ok)
            self.assertTrue(ok, rsn)
            assert stats is not None
            self.assertEqual(stats["raw_trace_exact_dup_steps"], 1)
            self.assertEqual(stats["raw_trace_conflicting_dup_steps"], 0)

            # Inject conflicting force at chunk boundary step 20000 in BOTH orders ([low, high] and [high, low])
            lines = base_txt.splitlines()
            dup_idxs = [i for i, ln in enumerate(lines) if ln.startswith("20000 ")]
            self.assertEqual(len(dup_idxs), 2)
            row_a = lines[dup_idxs[0]]
            parts_b = row_a.split()
            parts_b[4] = "12000.000000"  # 3.00 MPa conflict!
            row_b = " ".join(parts_b)
            for first_r, second_r in ((row_a, row_b), (row_b, row_a)):
                mod = list(lines)
                mod[dup_idxs[0]] = first_r
                mod[dup_idxs[1]] = second_r
                p_bad = tp / "bad_conflict.txt"
                p_bad.write_text("\n".join(mod) + "\n", encoding="utf-8")
                _, _, ok_b, rsn_b = pack.parse_pull_trace_strict(p_bad)
                self.assertFalse(ok_b)
                self.assertIn("conflicting_duplicate_step", rsn_b)

            # Non-chunk-boundary duplicate at step 1200 MUST also be rejected!
            mod2 = list(lines)
            idx_1200 = next(i for i, ln in enumerate(mod2) if ln.startswith("1200 "))
            mod2.insert(idx_1200 + 1, mod2[idx_1200])
            p_bad2 = tp / "bad_nonchunk.txt"
            p_bad2.write_text("\n".join(mod2) + "\n", encoding="utf-8")
            _, _, ok_nc, rsn_nc = pack.parse_pull_trace_strict(p_bad2)
            self.assertFalse(ok_nc)
            self.assertIn("non_chunk_boundary_duplicate_step", rsn_nc)

    def test_11_w23_03_6c_strict_gt_2x_raw_force_precision_tie_above_below(self) -> None:
        """W23-03: raw peak force F_mold > 2*F_pouch scored in exact Decimal BEFORE display rounding."""
        def _mk_6c_rec(cid: str, f_peak_nN: float, lmp_sha: str = MOCK_SHA_A) -> dict[str, Any]:
            sig = f_peak_nN / 4000.0
            return {
                "case_id": cid,
                "lammps_bin_sha256": lmp_sha,
                "A_app_um2_exact": 4.0,
                "F_top_max_nN_exact": f_peak_nN,
                "sigma_max_MPa_exact": sig,
                "sigma_max_MPa": round(sig, 5),  # 0.560004 rounds to 0.56000!
                "end_sigma_MPa": 0.0005,
                "closing_stress_pct": 0.1,
                "truncated": False,
                "P_form_achieved_MPa": 146.0,
                "P_oper_achieved_MPa": 20.0,
                "Pbot_after_unload_MPa": 0.0001,
                "n_top_grip": 600,
                "G_dem_J_m2": 0.025,
                "G_dem_grip_J_m2": 0.060,
                "break_location": "intralayer_AgC",
                "frac_agc_moved_up_exact": 0.70,
                "frac_cnf_stayed_bot_exact": 1.0,
                "interfacial_contact_loss_frac": 0.20,
                "vgcf_bond_stats": {"nbonds_broken_comp": 0, "nbonds_broken_peel": 0},
                "bond_stage_type_audit": {
                    "transitions": {
                        k: {"broken_total": 0, "broken_type1_intra": 0, "broken_type2_cross": 0}
                        for k in ("init_to_after_form", "after_form_to_after_oper", "after_oper_to_after_unload", "after_unload_to_end_peel")
                    }
                },
            }

        # Exact Codex counterexample: pouch = 0.280000 MPa (1120.0 nN);
        #   mold_2x = 0.560004 MPa (2240.016 nN -> 2.0000142857x > 2, despite rounded 0.56000/0.28000 == 2.00000!)
        #   mold_4x = 0.560000 MPa (2240.000 nN -> exact tie == 2 -> False!)
        #   mold_1x = 0.559996 MPa (2239.984 nN -> just below -> False!)
        vmap = {
            "S6C_fcr1x_pouch1_s202": _mk_6c_rec("S6C_fcr1x_pouch1_s202", 1120.0),
            "S6C_fcr1x_mold20_s202": _mk_6c_rec("S6C_fcr1x_mold20_s202", 2239.984),
            "S6C_fcr2x_all_mold20_s202": _mk_6c_rec("S6C_fcr2x_all_mold20_s202", 2240.016),
            "S6C_fcr4x_all_mold20_s202": _mk_6c_rec("S6C_fcr4x_all_mold20_s202", 2240.000),
        }
        ev = pack.evaluate_track_6c(vmap, {})
        c202 = ev["per_seed"]["s202"]["conditions"]
        self.assertIs(c202["mold_2x"]["strict_gt_2p0x_met"], True)
        self.assertGreater(c202["mold_2x"]["sigma_ratio_vs_same_seed_pouch_exact"], 2.0)
        self.assertIs(c202["mold_4x"]["strict_gt_2p0x_met"], False)  # exact 2.0 tie -> False!
        self.assertIs(c202["mold_1x"]["strict_gt_2p0x_met"], False)  # just below 2.0 -> False!

    def test_12_w23_04_8b1_half_stroke_and_state_done_fx_and_mix45_premature_stop_rejected(self) -> None:
        """W23-04: half-stroke 0.40 um freez, tampered STATE_DONE Fx, and premature mix45 MUST all be rejected."""
        specs_by_id = {sp["case_id"]: sp for sp in pack.build_followup_23run_specs()}
        sp_fz = specs_by_id["S8_mode2_freez_mold20_s202_v0p025_p95"]
        sp_m45 = specs_by_id["S8_mix45_mold20_s101_v0p05_p95_ext"]
        with tempfile.TemporaryDirectory(prefix="wad23_w04_") as td:
            tp = Path(td)
            # 1) Half-stroke 3,200,000 steps (0.40 um) mode2_freez -> REJECTED!
            p_half = tp / "half.txt"
            p_half.write_text(_make_shear_trace_text("mode2_freez", 0.025, 0.80, override_end_step=3_200_000), encoding="utf-8")
            _, ok_h, rsn_h = pack.verify_8b1_shear_trace_strict(p_half, sp_fz, None)
            self.assertFalse(ok_h)
            self.assertIn("b1_incomplete_stroke_steps", rsn_h)

            # 2) Full-stroke 6,400,000 steps (0.80 um) with tampered STATE_DONE Fx=40000 vs 280 -> REJECTED!
            p_full = tp / "full.txt"
            txt_full = _make_shear_trace_text("mode2_freez", 0.025, 0.80)
            p_full.write_text(txt_full, encoding="utf-8")
            last = txt_full.splitlines()[-1].split()
            good_done = {"ux": float(last[2]), "uz": float(last[3]), "Fx": float(last[4]), "Fz": float(last[5])}
            _, ok_g, rsn_g = pack.verify_8b1_shear_trace_strict(p_full, sp_fz, good_done)
            self.assertTrue(ok_g, rsn_g)
            bad_done = dict(good_done, Fx=40000.0)
            _, ok_fx, rsn_fx = pack.verify_8b1_shear_trace_strict(p_full, sp_fz, bad_done)
            self.assertFalse(ok_fx)
            self.assertIn("b1_state_done_Fx_mismatch", rsn_fx)

            # 3) Premature mix45 stopping at 400,000 steps (u_tot=0.10 < 0.25, predicate NOT met!) -> REJECTED!
            p_prem = tp / "prem_mix45.txt"
            p_prem.write_text(_make_shear_trace_text("mix45", 0.05, 1.60, override_end_step=400_000), encoding="utf-8")
            _, ok_pm, rsn_pm = pack.verify_8b1_shear_trace_strict(p_prem, sp_m45, None)
            self.assertFalse(ok_pm)
            self.assertIn("b1_mix45_premature_stop_without_predicate", rsn_pm)

    def test_13_w23_05_nw_cache_missing_and_s101_copied_as_s202_rejected(self) -> None:
        """W23-05: missing s202 nw_cache MUST invalidate s202 arms; s101 bytes copied as s202 MUST be rejected."""
        with tempfile.TemporaryDirectory(prefix="wad23_w05_") as td:
            tp = Path(td)
            out_dir = tp / "out"
            nw_dir = tp / "nw"
            _write_fake_nw_caches(nw_dir)

            # 1) Copy canonical s101 bytes as s202 -> MUST fail fail-closed!
            bad_nw = tp / "bad_nw"
            bad_nw.mkdir()
            s101_bytes = (pack.REPO_ROOT / pack.DEFAULT_NW_S101_REL).read_bytes()
            (bad_nw / "_settled_nonwoven_cnf_s202.json").write_bytes(s101_bytes)
            with self.assertRaises(RuntimeError):
                pack._load_and_validate_nw_json(bad_nw / "_settled_nonwoven_cnf_s202.json", 202)
            with self.assertRaises(RuntimeError):
                pack.prepare_settled_nonwoven_caches([202], "lmp_serial", MOCK_SHA_A, tp / "o2", bad_nw, 1, None)

            # 2) Run valid 7C, then delete out_dir/nw_cache/_settled_nonwoven_cnf_s202.json -> s202 MUST become unverified!
            calls: list[str] = []
            with mock.patch.object(pack, "_run_lammps_with_deadline", side_effect=_build_mock_lammps_runner(calls)):
                self.assertEqual(
                    pack.main(["--mode", "run-all", "--out-dir", str(out_dir), "--nw-cache-dir", str(nw_dir), "--tracks", pack.TRACK_7C, "--workers", "4", "--skip-lmp-qualify", "--confirm-design-go"]),
                    0,
                )
            (out_dir / "nw_cache" / "_settled_nonwoven_cnf_s202.json").unlink()
            self.assertEqual(pack.main(["--mode", "analyze-only", "--out-dir", str(out_dir), "--tracks", pack.TRACK_7C]), 0)
            an = json.loads((out_dir / pack.OFFLINE_ANALYSIS_NAME).read_text(encoding="utf-8"))
            self.assertEqual(an["n_verified_arms"], 8)  # 4 s202 arms disqualified!
            self.assertIsNone(an["evaluation"]["track_7c_bridge"]["per_seed"]["s202"]["bracket_nominal_MPa"])

    def test_14_w23_06_resume_engine_sha_mismatch_preserves_old_and_offline_mixed_blocked(self) -> None:
        """W23-06: resuming with a different qualified engine SHA MUST NOT reuse old-engine arms & preserves them cleanly."""
        with tempfile.TemporaryDirectory(prefix="wad23_w06_") as td:
            tp = Path(td)
            out_dir = tp / "out"
            nw_b = tp / "nw_b"
            nw_a = tp / "nw_a"
            _write_fake_nw_caches(nw_b, lmp_bin_sha=MOCK_SHA_B)
            _write_fake_nw_caches(nw_a, lmp_bin_sha=MOCK_SHA_A)

            # 1) Initial run under engine SHA B
            calls_b: list[str] = []
            qual_b = {"qualified": True, "lammps_bin": "lmp_B", "lammps_bin_sha256": MOCK_SHA_B, "lammps_version": "B"}
            with mock.patch.object(pack, "qualify_lammps_binary", return_value=qual_b), \
                 mock.patch.object(pack, "_run_lammps_with_deadline", side_effect=_build_mock_lammps_runner(calls_b)):
                rc1 = pack.main(["--mode", "run-all", "--out-dir", str(out_dir), "--nw-cache-dir", str(nw_b), "--tracks", pack.TRACK_6C, "--workers", "2", "--confirm-design-go"])
            self.assertEqual(rc1, 0)
            self.assertEqual(len(calls_b), 8)

            # 2) Resume under DIFFERENT qualified engine SHA A -> MUST NOT reuse SHA B arms; preserves them & reruns 8!
            calls_a: list[str] = []
            qual_a = {"qualified": True, "lammps_bin": "lmp_A", "lammps_bin_sha256": MOCK_SHA_A, "lammps_version": "A"}
            with mock.patch.object(pack, "qualify_lammps_binary", return_value=qual_a), \
                 mock.patch.object(pack, "_run_lammps_with_deadline", side_effect=_build_mock_lammps_runner(calls_a)):
                rc2 = pack.main(["--mode", "run-all", "--out-dir", str(out_dir), "--nw-cache-dir", str(nw_a), "--tracks", pack.TRACK_6C, "--workers", "2", "--confirm-design-go"])
            self.assertEqual(rc2, 0)
            self.assertEqual(len(calls_a), 8)
            preserved = list((out_dir / "_preserved_prior_engine").rglob("receipt.json"))
            self.assertEqual(len(preserved), 8)
            sub_sum = json.loads((out_dir / "wad_followup_subset_track_6c_multiseed_summary.json").read_text(encoding="utf-8"))
            self.assertEqual(sub_sum["evaluation"]["track_6c_multiseed"]["distinct_lammps_bin_sha256"], [MOCK_SHA_A])

            # 3) Also test nw_cache manifest engine SHA vs arm engine SHA mismatch offline (W23-05/06)
            out_7c = tp / "out_7c"
            calls_7b: list[str] = []
            with mock.patch.object(pack, "qualify_lammps_binary", return_value=qual_b), \
                 mock.patch.object(pack, "_run_lammps_with_deadline", side_effect=_build_mock_lammps_runner(calls_7b)):
                self.assertEqual(
                    pack.main(["--mode", "run-all", "--out-dir", str(out_7c), "--nw-cache-dir", str(nw_b), "--tracks", pack.TRACK_7C, "--workers", "4", "--confirm-design-go"]),
                    0,
                )
            mp7 = out_7c / "nw_cache" / pack.NW_MANIFEST_NAME
            m_obj = json.loads(mp7.read_text(encoding="utf-8"))
            m_obj["seeds"]["s202"]["lammps_bin_sha256"] = MOCK_SHA_A
            mp7.write_text(json.dumps(m_obj, indent=2) + "\n", encoding="utf-8")
            self.assertEqual(pack.main(["--mode", "analyze-only", "--out-dir", str(out_7c), "--tracks", pack.TRACK_7C]), 0)
            an7 = json.loads((out_7c / pack.OFFLINE_ANALYSIS_NAME).read_text(encoding="utf-8"))
            self.assertEqual(an7["n_verified_arms"], 8)
            self.assertIsNone(an7["evaluation"]["track_7c_bridge"]["per_seed"]["s202"]["bracket_nominal_MPa"])

            # 4) Offline evaluator check: mixed binaries in a 7C ladder -> MIXED_LAMMPS_BINARY_IN_LADDER, bracket=None!
            def _mk7(pf: float, f_up: float, brk: str, sha: str) -> dict[str, Any]:
                return {
                    "case_id": f"S7C_plam{int(pf)}_B_s101_p95", "seed": 101, "lammps_bin_sha256": sha,
                    "P_fab_target_MPa": pf, "P_fab_actual_MPa": pf * 0.99, "Pbot_after_unload_MPa": 0.0,
                    "grip_method": "z_p95_binary_search_ngrip_ge_300", "n_top_grip": 720, "truncated": False,
                    "break_location": brk, "frac_agc_moved_up_exact": f_up, "frac_cnf_stayed_bot_exact": 1.0,
                    "interfacial_contact_loss_frac": 0.25, "sigma_max_MPa": 0.60, "end_sigma_MPa": 0.001,
                    "closing_stress_pct": 0.17, "G_dem_J_m2": 0.03, "G_dem_grip_J_m2": 0.07, "dup_steps": 0,
                    "nonfinite_count": 0, "exact_dR_step0": {"A_real_over_A_app_exact_dR": 0.03},
                    "exact_dR_peak_comp": {"p95_delta_over_R_all": 0.18, "max_delta_over_R_all": 0.40},
                }
            mixed_7c = {
                a["case_id"]: a for a in [
                    _mk7(20.0, 0.88, "mixed", MOCK_SHA_A),
                    _mk7(25.0, 0.85, "mixed", MOCK_SHA_A),
                    _mk7(30.0, 0.72, "intralayer_AgC", MOCK_SHA_B),
                    _mk7(35.0, 0.69, "intralayer_AgC", MOCK_SHA_A),
                ]
            }
            ev_mix = pack.evaluate_track_7c(mixed_7c)
            self.assertEqual(ev_mix["per_seed"]["s101"]["status"], "MIXED_LAMMPS_BINARY_IN_LADDER")
            self.assertIsNone(ev_mix["per_seed"]["s101"]["bracket_nominal_MPa"])

    def test_15_w23_07_8b1_contradictory_single_prior_peer_rejected(self) -> None:
        """W23-07: single prior peer with s303/0.05/mode2 case_id but s202/0.025/mix45 body MUST yield null rate deltas."""
        with tempfile.TemporaryDirectory(prefix="wad23_w07_") as td:
            tp = Path(td)
            out_dir = tp / "out"
            nw_dir = tp / "nw"
            _write_fake_nw_caches(nw_dir)
            calls: list[str] = []
            with mock.patch.object(pack, "_run_lammps_with_deadline", side_effect=_build_mock_lammps_runner(calls)):
                self.assertEqual(
                    pack.main(["--mode", "run-all", "--out-dir", str(out_dir), "--nw-cache-dir", str(nw_dir), "--tracks", pack.TRACK_8B1, "--workers", "2", "--skip-lmp-qualify", "--confirm-design-go"]),
                    0,
                )
            bad_peer = _make_valid_prior_b1_peer(303)
            bad_peer["seed"] = 202
            bad_peer["velocity_mps"] = 0.025
            bad_peer["shear_mode"] = "mix45"
            p_bad = tp / "_done_S8_mode2_freez_mold20_s303_v0p05_p95.json"
            p_bad.write_text(json.dumps(bad_peer) + "\n", encoding="utf-8")

            self.assertEqual(pack.main(["--mode", "analyze-only", "--out-dir", str(out_dir), "--prior-archive", str(p_bad)]), 0)
            an = json.loads((out_dir / pack.OFFLINE_ANALYSIS_NAME).read_text(encoding="utf-8"))
            rp303 = an["evaluation"]["track_8b1_ext_exploratory"]["optional_same_seed_rate_pairs_from_prior_archive"]["s303"]
            self.assertIs(rp303["peer_valid"], False)
            self.assertIsNone(rp303["delta_tau_max_pct"])
            self.assertIsNone(rp303["delta_G_II_excess_pct"])

    def test_16_w23_08_settle_deadline_and_w23_10_tested_range_labels(self) -> None:
        """W23-08: settling respects global --limit-s cleanly (rc=2). W23-10: ALL_HIGH/LOW_IN_TESTED_RANGE."""
        # W23-08: tight limit-s=0.06 while settling sleeps 0.50s -> returns rc=2 promptly (well under 0.45s!)
        with tempfile.TemporaryDirectory(prefix="wad23_w08_") as td:
            out_dir = Path(td) / "out"
            calls: list[str] = []
            t0 = time.monotonic()
            with mock.patch.object(pack, "_run_lammps_with_deadline", side_effect=_build_mock_lammps_runner(calls, settle_sleep_s=0.50)):
                rc = pack.main(["--mode", "run-all", "--out-dir", str(out_dir), "--tracks", pack.TRACK_8B1, "--workers", "2", "--limit-s", "0.06", "--skip-lmp-qualify", "--confirm-design-go"])
            elapsed = time.monotonic() - t0
            self.assertEqual(rc, 2)
            self.assertLess(elapsed, 0.45)

        # Verify settle_nonwoven_cnf_with_deadline uses exact s6 flexible drape bond_coeff 1 (0.25x Ks/Kt/Kb)
        captured_decks: list[str] = []
        base_runner = _build_mock_lammps_runner([])
        def _capture_settle(lmp_bin: str, deck_filename: str, cwd: Path, deadline_monotonic: float | None):
            captured_decks.append((cwd / deck_filename).read_text(encoding="utf-8"))
            return base_runner(lmp_bin, deck_filename, cwd, deadline_monotonic)
        with mock.patch.object(pack, "_run_lammps_with_deadline", side_effect=_capture_settle):
            nw_test = pack.settle_nonwoven_cnf_with_deadline("lmp_serial", 202, None)
        self.assertEqual(len(captured_decks), 1)
        self.assertIn("bond_coeff 1 1.9635e7 1.8880e6 1.4750e4 1.9175e4 0 0 0 0 180.0 55.0 0.40 0.45", captured_decks[0])
        self.assertEqual(nw_test["n_cnf"], 116)

        # W23-10: ALL_HIGH_IN_TESTED_RANGE & ALL_LOW_IN_TESTED_RANGE (never NO_TRANSITION_ABOVE_35MPa)
        def _mk7(sd: int, pf: float, f_up: float, brk: str) -> dict[str, Any]:
            return {
                "case_id": f"S7C_plam{int(pf)}_B_s{sd}_p95", "seed": sd, "lammps_bin_sha256": MOCK_SHA_A,
                "P_fab_target_MPa": pf, "P_fab_actual_MPa": pf * 0.99, "Pbot_after_unload_MPa": 0.0,
                "grip_method": "z_p95_binary_search_ngrip_ge_300", "n_top_grip": 720, "truncated": False,
                "break_location": brk, "frac_agc_moved_up_exact": f_up, "frac_cnf_stayed_bot_exact": 1.0,
                "interfacial_contact_loss_frac": 0.25, "sigma_max_MPa": 0.60, "end_sigma_MPa": 0.001,
                "closing_stress_pct": 0.17, "G_dem_J_m2": 0.03, "G_dem_grip_J_m2": 0.07, "dup_steps": 0,
                "nonfinite_count": 0, "exact_dR_step0": {"A_real_over_A_app_exact_dR": 0.03},
                "exact_dR_peak_comp": {"p95_delta_over_R_all": 0.18, "max_delta_over_R_all": 0.40},
            }
        all_hl = {
            a["case_id"]: a for a in (
                [_mk7(101, pf, 0.88, "mixed") for pf in pack.PRESSURES_7C]
                + [_mk7(202, pf, 0.70, "intralayer_AgC") for pf in pack.PRESSURES_7C]
            )
        }
        ev = pack.evaluate_track_7c(all_hl)
        self.assertEqual(ev["per_seed"]["s101"]["status"], "ALL_HIGH_IN_TESTED_RANGE")
        self.assertIsNone(ev["per_seed"]["s101"]["bracket_nominal_MPa"])
        self.assertEqual(ev["per_seed"]["s202"]["status"], "ALL_LOW_IN_TESTED_RANGE")
        self.assertIsNone(ev["per_seed"]["s202"]["bracket_nominal_MPa"])

    # -----------------------------------------------------------------------
    # Explicit Regression Tests Reproducing Codex R2 Findings R2-A .. R2-F
    # -----------------------------------------------------------------------
    def test_17_r2_a_chunk_dup_sub_epsilon_conflict_rejected_both_orders(self) -> None:
        """R2-A as amended by W23-02b (12-07, post-hoc rule change registered before values were opened).

        옛 R2-A: 청크 경계 중복은 Decimal 완전 같음만 (2240.000000000 vs 2240.000000001 nN 도 거부).
        실제 LAMMPS 는 조각 시작 때 힘을 다시 계산해 끝자리가 달라 ibb job 395821 의 7C · 6C 20 팔이 전부
        이 규칙에 걸렸다 (등록 문서 docs/reviews/wad_23run_w2302b_amendment_20261207/registration.md).
          (1) W23-02b (기본): 같은 1e-9 nN 차 (곡선 최대의 4.5e-13) = 허용폭 안 -> 받아들임 · 첫 줄 유지 · 기록
          (2) 옛 규칙 W23-02 (재현 전용 dup_rule="W23-02"): 여전히 두 순서 모두 거부 (R2-A 원 반례 보존)
          (3) 가짜 '충돌' 을 새 허용폭 밖 (곡선 최대의 1.01e-2) 으로 옮기면 W23-02b 도 두 순서 모두 거부
          (4) 끝자리 0 만 다른 같은 값 (2240.0 vs 2240.000000000) = 완전 같음으로 셈
        """
        specs_by_id = {sp["case_id"]: sp for sp in pack.build_followup_23run_specs()}
        sp_6c = specs_by_id["S6C_fcr2x_all_mold20_s202"]
        peel_params = pack.get_peel_stop_params(sp_6c, A_app_um2=4.0)
        with tempfile.TemporaryDirectory(prefix="wad23_r2a_") as td:
            tp = Path(td)
            base_txt, _ = _make_pull_trace_text(0.56, 0.0005, n_chunks=26, include_exact_chunk_dup=True)
            lines = base_txt.splitlines()
            dup_idxs = [i for i, ln in enumerate(lines) if ln.startswith("20000 ")]
            self.assertEqual(len(dup_idxs), 2)
            parts = lines[dup_idxs[0]].split()
            p_a = list(parts)
            p_b = list(parts)
            p_a[4] = "2240.000000000"
            p_b[4] = "2240.000000001"
            row_a, row_b = " ".join(p_a), " ".join(p_b)

            def _write(first_r: str, second_r: str) -> Path:
                mod = list(lines)
                mod[dup_idxs[0]] = first_r
                mod[dup_idxs[1]] = second_r
                fp = tp / "sub_eps.txt"
                fp.write_text("\n".join(mod) + "\n", encoding="utf-8")
                return fp

            for first_r, second_r in ((row_a, row_b), (row_b, row_a)):
                fp = _write(first_r, second_r)
                # (1) W23-02b default: accepted, first line kept, counted as tolerant duplicate
                rows_ok, st_ok, ok, rsn = pack.parse_pull_trace_strict(fp, peel_stop_params=peel_params)
                self.assertTrue(ok, rsn)
                assert rows_ok is not None and st_ok is not None
                self.assertEqual(st_ok["raw_trace_tolerant_dup_steps"], 1)
                self.assertEqual(st_ok["raw_trace_exact_dup_steps"], 0)
                kept = next(r for r in rows_ok if int(r["step"]) == 20000)["F_top_nN_raw_str"]
                self.assertEqual(kept, first_r.split()[4])
                # (2) legacy W23-02 keeps the original R2-A rejection in BOTH orders
                _, _, ok_l, rsn_l = pack.parse_pull_trace_strict(fp, peel_stop_params=peel_params, dup_rule="W23-02")
                self.assertFalse(ok_l)
                self.assertIn("conflicting_duplicate_step:20000:F_top_nN", rsn_l)

            # (3) conflict moved OUTSIDE the W23-02b tolerance (1.01e-2 x curve max 2240 nN) -> rejected both orders
            p_c = list(parts)
            p_c[4] = f"{float(parts[4]) + 0.0101 * 2240.0:.9f}"
            row_c = " ".join(p_c)
            for first_r, second_r in ((lines[dup_idxs[0]], row_c), (row_c, lines[dup_idxs[0]])):
                fp = _write(first_r, second_r)
                _, _, ok_c, rsn_c = pack.parse_pull_trace_strict(fp, peel_stop_params=peel_params)
                self.assertFalse(ok_c)
                self.assertIn("conflicting_duplicate_step:20000:F_top_nN", rsn_c)

            # (4) Identical Decimal value with equivalent trailing zeros (2240.0 vs 2240.000000000) IS an exact duplicate
            p_eq = list(parts)
            p_eq[4] = "2240.0"
            mod_eq = list(lines)
            mod_eq[dup_idxs[0]] = row_a
            mod_eq[dup_idxs[1]] = " ".join(p_eq)
            fp_eq = tp / "exact_eq.txt"
            fp_eq.write_text("\n".join(mod_eq) + "\n", encoding="utf-8")
            _, stats_eq, ok_eq, rsn_eq = pack.parse_pull_trace_strict(fp_eq, peel_stop_params=peel_params)
            self.assertTrue(ok_eq, rsn_eq)
            assert stats_eq is not None
            self.assertEqual(stats_eq["raw_trace_exact_dup_steps"], 1)

    def test_18_r2_b_receipt_1ulp_peak_tamper_rejected_and_raw_scoring_invariant(self) -> None:
        """R2-B: 1-ULP receipt peak tamper (2240.0 -> 2240.0000000000005 nN) MUST be rejected; exact 2.0 tie stays False."""
        with tempfile.TemporaryDirectory(prefix="wad23_r2b_") as td:
            out_dir = Path(td) / "out"
            base_runner = _build_mock_lammps_runner([])

            def _tie_runner(lmp_bin: str, deck_filename: str, cwd: Path, deadline_monotonic: float | None):
                rc, out, err, wall, to = base_runner(lmp_bin, deck_filename, cwd, deadline_monotonic)
                if deck_filename == "in.peel" and "2.400000e+03" in (cwd / deck_filename).read_text(encoding="utf-8"):
                    # Exact 2.000000x tie: pouch=0.28 MPa (1120 nN), mold_2x=0.56 MPa (2240.0 nN)
                    tr_txt, _ = _make_pull_trace_text(0.56, 0.0008, n_chunks=26, include_exact_chunk_dup=True)
                    (cwd / "pull_trace.txt").write_text(tr_txt, encoding="utf-8", newline="\n")
                return rc, out, err, wall, to

            with mock.patch.object(pack, "_run_lammps_with_deadline", side_effect=_tie_runner):
                rc = pack.main(["--mode", "run-all", "--out-dir", str(out_dir), "--tracks", pack.TRACK_6C, "--workers", "2", "--skip-lmp-qualify", "--mock-lmp-sha256", MOCK_SHA_A, "--confirm-design-go"])
            self.assertEqual(rc, 0)
            self.assertEqual(pack.main(["--mode", "analyze-only", "--out-dir", str(out_dir), "--tracks", pack.TRACK_6C]), 0)
            an0 = json.loads((out_dir / pack.OFFLINE_ANALYSIS_NAME).read_text(encoding="utf-8"))
            self.assertEqual(an0["n_verified_arms"], 8)
            self.assertIs(an0["evaluation"]["track_6c_multiseed"]["per_seed"]["s202"]["conditions"]["mold_2x"]["strict_gt_2p0x_met"], False)

            # Tamper ONLY receipt["F_top_max_nN_exact"] by 1 ULP: 2240.0 -> 2240.0000000000005 (pull_trace unchanged!)
            cid = "S6C_fcr2x_all_mold20_s202"
            arm_dir = out_dir / "arms" / cid
            rec = json.loads((arm_dir / "receipt.json").read_text(encoding="utf-8"))
            self.assertEqual(rec["F_top_max_nN_exact"], 2240.0)
            rec["F_top_max_nN_exact"] = 2240.0000000000005
            _refresh_arm_artifact_hashes(arm_dir, rec)

            self.assertEqual(pack.main(["--mode", "analyze-only", "--out-dir", str(out_dir), "--tracks", pack.TRACK_6C]), 0)
            an1 = json.loads((out_dir / pack.OFFLINE_ANALYSIS_NAME).read_text(encoding="utf-8"))
            self.assertEqual(an1["n_verified_arms"], 7)
            self.assertIn(cid, an1["unverified_diagnostics"])
            self.assertIn("raw_peel_exact_field_mismatch:F_top_max_nN_exact", an1["unverified_diagnostics"][cid]["reasons"])

    def test_19_r2_c_mix45_interior_uz_tamper_rejected_while_mode2_freez_allowed(self) -> None:
        """R2-C: +0.100 um interior uz tamper on mix45 MUST be rejected (endpoints unchanged); mode2_freez free z stays valid."""
        specs_by_id = {sp["case_id"]: sp for sp in pack.build_followup_23run_specs()}
        sp_m45 = specs_by_id["S8_mix45_mold20_s101_v0p05_p95_ext"]
        sp_fz = specs_by_id["S8_mode2_freez_mold20_s202_v0p025_p95"]
        with tempfile.TemporaryDirectory(prefix="wad23_r2c_") as td:
            tp = Path(td)
            txt = _make_shear_trace_text("mix45", 0.05, 1.60)
            lines = txt.splitlines()
            idx_200200 = next(i for i, ln in enumerate(lines) if ln.startswith("200200 "))
            parts = lines[idx_200200].split()
            parts[3] = f"{float(parts[3]) + 0.100:.6f}"  # exact Codex R2-C counterexample (+0.100 um)
            lines[idx_200200] = " ".join(parts)
            p_bad = tp / "mix45_bad_uz.txt"
            p_bad.write_text("\n".join(lines) + "\n", encoding="utf-8")
            last = lines[-1].split()
            good_done = {"ux": float(last[2]), "uz": float(last[3]), "Fx": float(last[4]), "Fz": float(last[5])}
            _, ok_b, rsn_b = pack.verify_8b1_shear_trace_strict(p_bad, sp_m45, good_done)
            self.assertFalse(ok_b)
            self.assertIn("shear_mix45_uz_kinematic_mismatch:step_200200", rsn_b)

            # mode2_freez has physically free z-dilation -> arbitrary finite uz MUST still pass!
            fz_txt = _make_shear_trace_text("mode2_freez", 0.025, 0.80)
            fz_lines = fz_txt.splitlines()
            idx_f = next(i for i, ln in enumerate(fz_lines) if ln.startswith("200200 "))
            fparts = fz_lines[idx_f].split()
            fparts[3] = f"{float(fparts[3]) + 0.100:.6f}"
            fz_lines[idx_f] = " ".join(fparts)
            p_fz = tp / "freez_dilate.txt"
            p_fz.write_text("\n".join(fz_lines) + "\n", encoding="utf-8")
            flast = fz_lines[-1].split()
            fz_done = {"ux": float(flast[2]), "uz": float(flast[3]), "Fx": float(flast[4]), "Fz": float(flast[5])}
            _, ok_fz, rsn_fz = pack.verify_8b1_shear_trace_strict(p_fz, sp_fz, fz_done)
            self.assertTrue(ok_fz, rsn_fz)

    def test_20_r2_d_reformatted_s101_json_as_s202_and_cross_seed_geom_copy_rejected(self) -> None:
        """R2-D: re-serialized canonical s101 JSON (different file SHA, same geometry) as s202 MUST be rejected on intake & offline."""
        with tempfile.TemporaryDirectory(prefix="wad23_r2d_") as td:
            tp = Path(td)
            # 1) Exact Codex R2-D counterexample: compact re-serialized s101 JSON offered as s202 with matching manifest!
            s101_obj = json.loads((pack.REPO_ROOT / pack.DEFAULT_NW_S101_REL).read_text(encoding="utf-8"))
            reformatted_bytes = json.dumps(s101_obj, sort_keys=True, separators=(",", ":")).encode("utf-8")
            reformatted_file_sha = pack._sha256_bytes(reformatted_bytes)
            self.assertNotEqual(reformatted_file_sha, pack.CANONICAL_NW_S101_SHA256)

            forged_nw = tp / "forged_nw"
            forged_nw.mkdir()
            (forged_nw / "_settled_nonwoven_cnf_s101.json").write_bytes((pack.REPO_ROOT / pack.DEFAULT_NW_S101_REL).read_bytes())
            (forged_nw / "_settled_nonwoven_cnf_s202.json").write_bytes(reformatted_bytes)
            forged_manifest = {
                "pack_version": pack.PACK_VERSION,
                "seeds": {
                    "s101": {
                        "seed": 101,
                        "origin": "CANONICAL_AUDITED_STAGE6_S101",
                        "init_cnf_sha256": pack.compute_init_cnf_sha256(101),
                        "settled_file_sha256": pack.CANONICAL_NW_S101_SHA256,
                        "settled_geom_sha256": pack.CANONICAL_NW_S101_GEOM_SHA256,
                        "lammps_bin_sha256": MOCK_SHA_A,
                    },
                    "s202": {
                        "seed": 202,
                        "origin": "IMPORTED_MANIFEST_VERIFIED_CACHE",
                        "init_cnf_sha256": pack.compute_init_cnf_sha256(202),
                        "settled_file_sha256": reformatted_file_sha,
                        "settled_geom_sha256": pack.CANONICAL_NW_S101_GEOM_SHA256,
                        "lammps_bin_sha256": MOCK_SHA_A,
                    },
                },
            }
            (forged_nw / pack.NW_MANIFEST_NAME).write_text(json.dumps(forged_manifest, indent=2) + "\n", encoding="utf-8")

            with self.assertRaises(RuntimeError):
                pack._load_and_validate_nw_json(forged_nw / "_settled_nonwoven_cnf_s202.json", 202)
            with self.assertRaises(RuntimeError):
                pack.prepare_settled_nonwoven_caches([101, 202], "lmp_serial", MOCK_SHA_A, tp / "out_intake", forged_nw, 1, None)
            _, _, _, ok_v, rsn_v = pack.validate_nw_cache_entry(forged_nw, 202, expected_lammps_bin_sha256=MOCK_SHA_A)
            self.assertFalse(ok_v)
            self.assertIn("collides with canonical s101 geometry", rsn_v)

            # 2) Cross-seed re-serialized geometry copy (s202 geometry copied as s303) MUST also be rejected!
            cross_nw = tp / "cross_nw"
            _write_fake_nw_caches(cross_nw, lmp_bin_sha=MOCK_SHA_A)
            s202_obj = json.loads((cross_nw / "_settled_nonwoven_cnf_s202.json").read_text(encoding="utf-8"))
            s303_dup_bytes = json.dumps(s202_obj, sort_keys=True, separators=(",", ":")).encode("utf-8")
            (cross_nw / "_settled_nonwoven_cnf_s303.json").write_bytes(s303_dup_bytes)
            cm = json.loads((cross_nw / pack.NW_MANIFEST_NAME).read_text(encoding="utf-8"))
            cm["seeds"]["s303"]["settled_file_sha256"] = pack._sha256_bytes(s303_dup_bytes)
            cm["seeds"]["s303"]["settled_geom_sha256"] = pack.compute_settled_nw_geometry_sha256(s202_obj)
            (cross_nw / pack.NW_MANIFEST_NAME).write_text(json.dumps(cm, indent=2) + "\n", encoding="utf-8")
            _, _, _, ok_c, rsn_c = pack.validate_nw_cache_entry(cross_nw, 303, expected_lammps_bin_sha256=MOCK_SHA_A)
            self.assertFalse(ok_c)
            self.assertIn("collision", rsn_c)

    def test_21_r2_e_prior_8b1_engine_mismatch_bad_hex_bad_timestamp_rejected(self) -> None:
        """R2-E: prior 8B1 engine mismatch (A vs B), non-hex digest, and unparseable timestamp MUST yield peer_valid=False & null deltas."""
        with tempfile.TemporaryDirectory(prefix="wad23_r2e_") as td:
            tp = Path(td)
            out_dir = tp / "out"
            nw_dir = tp / "nw"
            _write_fake_nw_caches(nw_dir, lmp_bin_sha=MOCK_SHA_A)
            calls: list[str] = []
            with mock.patch.object(pack, "_run_lammps_with_deadline", side_effect=_build_mock_lammps_runner(calls)):
                self.assertEqual(
                    pack.main(["--mode", "run-all", "--out-dir", str(out_dir), "--nw-cache-dir", str(nw_dir), "--tracks", pack.TRACK_8B1, "--workers", "2", "--skip-lmp-qualify", "--mock-lmp-sha256", MOCK_SHA_A, "--confirm-design-go"]),
                    0,
                )

            # Case 1: Valid format engine B != current engine A -> MUST be rejected (peer_valid=False, deltas=None)!
            p_diff = tp / "_done_diff.json"
            p_diff.write_text(json.dumps(_make_valid_prior_b1_peer(303, bin_sha=MOCK_SHA_B)) + "\n", encoding="utf-8")
            self.assertEqual(pack.main(["--mode", "analyze-only", "--out-dir", str(out_dir), "--prior-archive", str(p_diff)]), 0)
            rp1 = json.loads((out_dir / pack.OFFLINE_ANALYSIS_NAME).read_text(encoding="utf-8"))["evaluation"]["track_8b1_ext_exploratory"]["optional_same_seed_rate_pairs_from_prior_archive"]["s303"]
            self.assertIs(rp1["peer_valid"], False)
            self.assertIs(rp1["engine_matched"], False)
            self.assertIsNone(rp1["delta_tau_max_pct"])
            self.assertIsNone(rp1["delta_G_II_excess_pct"])

            # Case 2: Non-hex digest "not-a-sha-digest" & unparseable timestamp "unknown" -> MUST be rejected!
            bad_prov = _make_valid_prior_b1_peer(303, bin_sha=MOCK_SHA_A)
            bad_prov["lammps_bin_sha256_16"] = "not-a-sha-digest"
            bad_prov["timestamp_utc"] = "unknown"
            p_bad = tp / "_done_badprov.json"
            p_bad.write_text(json.dumps(bad_prov) + "\n", encoding="utf-8")
            self.assertEqual(pack.main(["--mode", "analyze-only", "--out-dir", str(out_dir), "--prior-archive", str(p_bad)]), 0)
            rp2 = json.loads((out_dir / pack.OFFLINE_ANALYSIS_NAME).read_text(encoding="utf-8"))["evaluation"]["track_8b1_ext_exploratory"]["optional_same_seed_rate_pairs_from_prior_archive"]["s303"]
            self.assertIs(rp2["peer_valid"], False)
            self.assertIsNone(rp2["delta_tau_max_pct"])
            self.assertIsNone(rp2["delta_G_II_excess_pct"])

            # Case 3: Full 64-hex mismatch where first 16 chars match but tail differs -> MUST be rejected!
            tail_diff_sha = MOCK_SHA_A[:16] + ("f" * 48)
            bad_full = _make_valid_prior_b1_peer(303, bin_sha=MOCK_SHA_A)
            bad_full["lammps_bin_sha256"] = tail_diff_sha
            p_td = tp / "_done_taildiff.json"
            p_td.write_text(json.dumps(bad_full) + "\n", encoding="utf-8")
            self.assertEqual(pack.main(["--mode", "analyze-only", "--out-dir", str(out_dir), "--prior-archive", str(p_td)]), 0)
            rp3 = json.loads((out_dir / pack.OFFLINE_ANALYSIS_NAME).read_text(encoding="utf-8"))["evaluation"]["track_8b1_ext_exploratory"]["optional_same_seed_rate_pairs_from_prior_archive"]["s303"]
            self.assertIs(rp3["peer_valid"], False)
            self.assertIsNone(rp3["delta_tau_max_pct"])

            # Case 4: Matching 64-hex & valid UTC timestamp -> peer_valid=True & non-null deltas!
            good_full = _make_valid_prior_b1_peer(303, bin_sha=MOCK_SHA_A)
            good_full["lammps_bin_sha256"] = MOCK_SHA_A
            p_ok = tp / "_done_ok.json"
            p_ok.write_text(json.dumps(good_full) + "\n", encoding="utf-8")
            self.assertEqual(pack.main(["--mode", "analyze-only", "--out-dir", str(out_dir), "--prior-archive", str(p_ok)]), 0)
            rp4 = json.loads((out_dir / pack.OFFLINE_ANALYSIS_NAME).read_text(encoding="utf-8"))["evaluation"]["track_8b1_ext_exploratory"]["optional_same_seed_rate_pairs_from_prior_archive"]["s303"]
            self.assertIs(rp4["peer_valid"], True)
            self.assertIs(rp4["engine_matched"], True)
            self.assertIsNotNone(rp4["delta_tau_max_pct"])
            self.assertIsNotNone(rp4["delta_G_II_excess_pct"])

    def test_22_r2_f_peel_premature_stop_0p020um_rejected_and_valid_early_or_cap_pass(self) -> None:
        """R2-F: 7C/6C premature stop at 40,000 steps (0.020 um < 0.25 um) MUST fail fresh & offline; valid early-stop & cap pass."""
        specs_by_id = {sp["case_id"]: sp for sp in pack.build_followup_23run_specs()}
        sp_7c = specs_by_id["S7C_plam30_B_s101_p95"]
        sp_6c = specs_by_id["S6C_fcr2x_all_mold20_s202"]
        with tempfile.TemporaryDirectory(prefix="wad23_r2f_") as td:
            tp = Path(td)
            # 1) Exact Codex R2-F counterexample: 40,000 steps (0.020 um at v=0.10 m/s) -> REJECTED!
            tr_short, _ = _make_pull_trace_text(0.58, 0.0005, n_chunks=2, v_pull=0.10)
            p_short = tp / "short_7c.txt"
            p_short.write_text(tr_short, encoding="utf-8")
            _, _, ok_s7, rsn_s7 = pack.parse_pull_trace_strict(p_short, peel_stop_params=pack.get_peel_stop_params(sp_7c))
            self.assertFalse(ok_s7)
            self.assertIn("peel_premature_stop_without_predicate", rsn_s7)
            _, _, ok_s6, rsn_s6 = pack.parse_pull_trace_strict(p_short, peel_stop_params=pack.get_peel_stop_params(sp_6c))
            self.assertFalse(ok_s6)
            self.assertIn("peel_premature_stop_without_predicate", rsn_s6)

            # 2) Valid early-stop at 520,000 steps (0.260 um, 2 low-force chunks >= 0.25 um after peak) -> PASS!
            tr_ok, _ = _make_pull_trace_text(0.58, 0.0005, n_chunks=26, v_pull=0.10, include_exact_chunk_dup=True)
            p_ok = tp / "ok_early.txt"
            p_ok.write_text(tr_ok, encoding="utf-8")
            _, st_ok, ok_e, rsn_e = pack.parse_pull_trace_strict(p_ok, peel_stop_params=pack.get_peel_stop_params(sp_7c))
            self.assertTrue(ok_e, rsn_e)
            assert st_ok is not None
            self.assertEqual(st_ok["peel_completion_mode"], "EARLY_STOP_PREDICATE_MET")

            # 3) Valid full cap completion at 2,800,000 steps (1.40 um, force never triggers early-stop) -> PASS!
            tr_cap, _ = _make_pull_trace_text(0.58, 0.05, n_chunks=140, v_pull=0.10, stay_above_stop=True)
            p_cap = tp / "ok_cap.txt"
            p_cap.write_text(tr_cap, encoding="utf-8")
            _, st_cap, ok_c, rsn_c = pack.parse_pull_trace_strict(p_cap, peel_stop_params=pack.get_peel_stop_params(sp_7c))
            self.assertTrue(ok_c, rsn_c)
            assert st_cap is not None
            self.assertEqual(st_cap["peel_completion_mode"], "REACHED_MAX_DISP_CAP")

            # 4) End-to-end fresh RUN_ALL rejection when mock engine stops 7C 30 MPa s101 prematurely at 40,000 steps!
            out_dir = tp / "out_7c"
            nw_dir = tp / "nw_7c"
            _write_fake_nw_caches(nw_dir, lmp_bin_sha=MOCK_SHA_A)
            base_runner = _build_mock_lammps_runner([])

            def _premature_7c_runner(lmp_bin: str, deck_filename: str, cwd: Path, deadline_monotonic: float | None):
                rc, out, err, wall, to = base_runner(lmp_bin, deck_filename, cwd, deadline_monotonic)
                if "S7C_plam30_B_s101_p95" in cwd.name:
                    tr_p, last_p = _make_pull_trace_text(0.58, 0.0005, n_chunks=2, v_pull=0.10)
                    (cwd / "pull_trace.txt").write_text(tr_p, encoding="utf-8", newline="\n")
                    p0 = _make_pairs_dump_text(0, 28, 0.192)
                    p1 = _make_pairs_dump_text(last_p, 20, 0.193)
                    (cwd / "pairs.dump").write_text(p0 + p1, encoding="utf-8", newline="\n")
                    (cwd / "atoms_key.dump").write_text(
                        _make_atoms_key_dump_text(0.02, last_p, pack.EXPECTED_ATOM_COUNTS_7C, 0.72, 1.0),
                        encoding="utf-8",
                        newline="\n",
                    )
                return rc, out, err, wall, to

            with mock.patch.object(pack, "_run_lammps_with_deadline", side_effect=_premature_7c_runner):
                rc_f = pack.main(["--mode", "run-all", "--out-dir", str(out_dir), "--nw-cache-dir", str(nw_dir), "--tracks", pack.TRACK_7C, "--workers", "4", "--skip-lmp-qualify", "--mock-lmp-sha256", MOCK_SHA_A, "--confirm-design-go"])
            self.assertEqual(rc_f, 1)  # FAILED_INCOMPLETE because S7C_plam30_B_s101_p95 refused publication!
            sub = json.loads((out_dir / "wad_followup_subset_track_7c_bridge_summary.json").read_text(encoding="utf-8"))
            self.assertEqual(sub["n_verified_arms"], 11)
            self.assertIsNone(sub["evaluation"]["track_7c_bridge"]["per_seed"]["s101"]["bracket_nominal_MPa"])

    def test_23_r3_01_density_perturbation_and_sub_bed_precision_duplicate_rejected(self) -> None:
        """R3-01: copying s101 as s202 with atom-1 density 1.6 -> 1.6000001 (or sub-1e-8 coord tweak) MUST be rejected fresh, resume & offline."""
        with tempfile.TemporaryDirectory(prefix="wad23_r301_") as td:
            tp = Path(td)
            s101_bytes = (pack.REPO_ROOT / pack.DEFAULT_NW_S101_REL).read_bytes()
            s101_obj = json.loads(s101_bytes.decode("utf-8"))
            s202_init = pack.s6.build_nonwoven_initial_cnf(seed=202)

            # Exact Codex R3-01 counterexample: s101 coords/bonds/grips + s202 angles_deg + atom 1 rho 1.6 -> 1.6000001
            rho_forged = json.loads(s101_bytes.decode("utf-8"))
            rho_forged["angles_deg"] = list(s202_init["angles_deg"])
            rho_forged["atoms"][0][6] = 1.6000001
            # Pure engine-input geometry SHA MUST stay identical to canonical s101!
            self.assertEqual(pack.compute_settled_nw_geometry_sha256(rho_forged), pack.CANONICAL_NW_S101_GEOM_SHA256)

            # Also test sub-bed.data coordinate noise (+4e-9 < half of 1e-8) -> STILL identical geometry SHA!
            coord_forged = json.loads(s101_bytes.decode("utf-8"))
            coord_forged["angles_deg"] = list(s202_init["angles_deg"])
            coord_forged["atoms"][0][2] = float(coord_forged["atoms"][0][2]) + 4.0e-9
            self.assertEqual(pack.compute_settled_nw_geometry_sha256(coord_forged), pack.CANONICAL_NW_S101_GEOM_SHA256)

            # 1) Fresh intake rejection
            nw_bad = tp / "nw_bad"
            _write_fake_nw_caches(nw_bad, lmp_bin_sha=MOCK_SHA_A)
            p_s202 = nw_bad / "_settled_nonwoven_cnf_s202.json"
            p_s202.write_text(json.dumps(rho_forged) + "\n", encoding="utf-8")
            m_bad = json.loads((nw_bad / pack.NW_MANIFEST_NAME).read_text(encoding="utf-8"))
            m_bad["seeds"]["s202"]["settled_file_sha256"] = pack._sha256_file(p_s202)
            m_bad["seeds"]["s202"]["settled_geom_sha256"] = pack.compute_settled_nw_geometry_sha256(rho_forged)
            (nw_bad / pack.NW_MANIFEST_NAME).write_text(json.dumps(m_bad, indent=2) + "\n", encoding="utf-8")

            with self.assertRaises(RuntimeError):
                pack._load_and_validate_nw_json(p_s202, 202)
            with self.assertRaises(RuntimeError):
                pack.prepare_settled_nonwoven_caches([101, 202, 303], "lmp_serial", MOCK_SHA_A, tp / "out_fresh", nw_bad, 1, None)

            # 2) Valid 7C publish first, then swap s202 nw_cache to rho_forged -> offline analyze-only & resume MUST exclude s202 & null 3-seed bracket!
            nw_ok = tp / "nw_ok"
            _write_fake_nw_caches(nw_ok, lmp_bin_sha=MOCK_SHA_A)
            out_dir = tp / "out_7c"
            calls: list[str] = []
            with mock.patch.object(pack, "_run_lammps_with_deadline", side_effect=_build_mock_lammps_runner(calls)):
                self.assertEqual(
                    pack.main(["--mode", "run-all", "--out-dir", str(out_dir), "--nw-cache-dir", str(nw_ok), "--tracks", pack.TRACK_7C, "--workers", "4", "--skip-lmp-qualify", "--mock-lmp-sha256", MOCK_SHA_A, "--confirm-design-go"]),
                    0,
                )
            # Positive control: valid 3-seed bracket present
            self.assertEqual(pack.main(["--mode", "analyze-only", "--out-dir", str(out_dir)]), 0)
            off_ok = json.loads((out_dir / pack.OFFLINE_ANALYSIS_NAME).read_text(encoding="utf-8"))
            self.assertEqual(off_ok["n_verified_arms"], 12)
            self.assertIsNotNone(off_ok["evaluation"]["track_7c_bridge"]["three_seed_bracket_envelope_nominal_MPa"])

            # Tamper published out_dir/nw_cache s202 with rho_forged and matching file/geom hashes in manifest & s202 receipts
            out_s202 = out_dir / "nw_cache" / "_settled_nonwoven_cnf_s202.json"
            out_s202.write_text(json.dumps(rho_forged) + "\n", encoding="utf-8")
            new_fsha = pack._sha256_file(out_s202)
            new_gsha = pack.compute_settled_nw_geometry_sha256(rho_forged)
            mp = out_dir / "nw_cache" / pack.NW_MANIFEST_NAME
            mo = json.loads(mp.read_text(encoding="utf-8"))
            mo["seeds"]["s202"]["settled_file_sha256"] = new_fsha
            mo["seeds"]["s202"]["settled_geom_sha256"] = new_gsha
            mp.write_text(json.dumps(mo, indent=2) + "\n", encoding="utf-8")
            for pf in (20, 25, 30, 35):
                rp = out_dir / "arms" / f"S7C_plam{pf}_B_s202_p95" / "receipt.json"
                ro = json.loads(rp.read_text(encoding="utf-8"))
                ro["nw_settled_sha256"] = new_fsha
                ro["nw_settled_geom_sha256"] = new_gsha
                rp.write_text(json.dumps(ro, indent=2) + "\n", encoding="utf-8")

            self.assertEqual(pack.main(["--mode", "analyze-only", "--out-dir", str(out_dir)]), 0)
            off_bad = json.loads((out_dir / pack.OFFLINE_ANALYSIS_NAME).read_text(encoding="utf-8"))
            # Manifest cross-seed geometry collision (s101 == s202) invalidates the tainted cache fail-closed (0/12 verified)!
            self.assertEqual(off_bad["n_verified_arms"], 0)
            self.assertIsNone(off_bad["evaluation"]["track_7c_bridge"]["per_seed"]["s202"]["bracket_nominal_MPa"])
            self.assertIsNone(off_bad["evaluation"]["track_7c_bridge"]["three_seed_bracket_envelope_nominal_MPa"])

    def test_24_r3_02_missing_nw_engine_sha_and_forged_s101_origin_rejected(self) -> None:
        """R3-02: deleting s202 manifest lammps_bin_sha256 (offline) OR giving s202 s101-only origin with null engine (intake/offline) MUST reject s202 & null 3-seed bracket."""
        with tempfile.TemporaryDirectory(prefix="wad23_r302_") as td:
            tp = Path(td)
            nw_ok = tp / "nw_ok"
            _write_fake_nw_caches(nw_ok, lmp_bin_sha=MOCK_SHA_A)
            out_dir = tp / "out_7c"
            calls: list[str] = []
            with mock.patch.object(pack, "_run_lammps_with_deadline", side_effect=_build_mock_lammps_runner(calls)):
                self.assertEqual(
                    pack.main(["--mode", "run-all", "--out-dir", str(out_dir), "--nw-cache-dir", str(nw_ok), "--tracks", pack.TRACK_7C, "--workers", "4", "--skip-lmp-qualify", "--mock-lmp-sha256", MOCK_SHA_A, "--confirm-design-go"]),
                    0,
                )
            n_initial_calls = len(calls)
            # Same-engine resume positive control: 0 mock calls!
            with mock.patch.object(pack, "_run_lammps_with_deadline", side_effect=_build_mock_lammps_runner(calls)):
                self.assertEqual(
                    pack.main(["--mode", "run-all", "--out-dir", str(out_dir), "--nw-cache-dir", str(nw_ok), "--tracks", pack.TRACK_7C, "--workers", "4", "--skip-lmp-qualify", "--mock-lmp-sha256", MOCK_SHA_A, "--confirm-design-go"]),
                    0,
                )
            self.assertEqual(len(calls), n_initial_calls)

            # Case 1 (exact Codex R3-02 offline counterexample): delete ONLY s202.lammps_bin_sha256 in nw_cache_manifest.json
            mp = out_dir / "nw_cache" / pack.NW_MANIFEST_NAME
            orig_manifest_txt = mp.read_text(encoding="utf-8")
            mo = json.loads(orig_manifest_txt)
            del mo["seeds"]["s202"]["lammps_bin_sha256"]
            mp.write_text(json.dumps(mo, indent=2) + "\n", encoding="utf-8")

            self.assertEqual(pack.main(["--mode", "analyze-only", "--out-dir", str(out_dir)]), 0)
            off1 = json.loads((out_dir / pack.OFFLINE_ANALYSIS_NAME).read_text(encoding="utf-8"))
            self.assertEqual(off1["n_verified_arms"], 8)
            self.assertIsNone(off1["evaluation"]["track_7c_bridge"]["per_seed"]["s202"]["bracket_nominal_MPa"])
            self.assertIsNone(off1["evaluation"]["track_7c_bridge"]["three_seed_bracket_envelope_nominal_MPa"])

            # Direct verify_arm_bundle check with nw_lammps_bin_sha256=None MUST also fail-closed!
            specs_by_id = {sp["case_id"]: sp for sp in pack.build_followup_23run_specs()}
            sp_202 = specs_by_id["S7C_plam25_B_s202_p95"]
            sp_sha = pack.compute_arm_spec_sha256(sp_202, pack.collect_code_hashes())
            arm_dir = out_dir / "arms" / "S7C_plam25_B_s202_p95"
            rec_202 = json.loads((arm_dir / "receipt.json").read_text(encoding="utf-8"))
            ok_d, rsn_d, _, _ = pack.verify_arm_bundle(
                arm_dir,
                sp_202,
                sp_sha,
                expected_nw_sha256=rec_202["nw_settled_sha256"],
                expected_nw_geom_sha256=rec_202["nw_settled_geom_sha256"],
                nw_lammps_bin_sha256=None,
            )
            self.assertFalse(ok_d)
            self.assertIn("missing_or_invalid_nw_cache_lammps_bin_sha256", rsn_d)

            # Case 2 (exact Codex R3-02 intake counterexample): s202 given s101-only origin + null engine SHA -> MUST be refused (zero backfill)!
            nw_forged_orig = tp / "nw_forged_orig"
            _write_fake_nw_caches(nw_forged_orig, lmp_bin_sha=MOCK_SHA_A)
            mp_ext = nw_forged_orig / pack.NW_MANIFEST_NAME
            m_ext = json.loads(mp_ext.read_text(encoding="utf-8"))
            m_ext["seeds"]["s202"]["origin"] = "CANONICAL_AUDITED_STAGE6_S101"
            m_ext["seeds"]["s202"]["lammps_bin_sha256"] = None
            mp_ext.write_text(json.dumps(m_ext, indent=2) + "\n", encoding="utf-8")

            with self.assertRaises(RuntimeError):
                pack.prepare_settled_nonwoven_caches([101, 202, 303], "lmp_serial", MOCK_SHA_A, tp / "out_forged", nw_forged_orig, 1, None)
            _, _, _, ok_orig, rsn_orig = pack.validate_nw_cache_entry(nw_forged_orig, 202, expected_lammps_bin_sha256=None)
            self.assertFalse(ok_orig)
            self.assertIn("invalid_origin_for_seed", rsn_orig)

            # Restore valid manifest -> positive control 12/12 + 3-seed bracket restored!
            mp.write_text(orig_manifest_txt, encoding="utf-8")
            self.assertEqual(pack.main(["--mode", "analyze-only", "--out-dir", str(out_dir)]), 0)
            off_restored = json.loads((out_dir / pack.OFFLINE_ANALYSIS_NAME).read_text(encoding="utf-8"))
            self.assertEqual(off_restored["n_verified_arms"], 12)
            self.assertIsNotNone(off_restored["evaluation"]["track_7c_bridge"]["three_seed_bracket_envelope_nominal_MPa"])

    def test_25_r4_01_failed_resume_retires_stale_complete_and_publishes_consistent_aborted(self) -> None:
        """R4-01: when resume aborts (e.g. deleted s202.lammps_bin_sha256), stale COMPLETE 23/23 MUST be retired and replaced with FAILED_ABORTED 18/23 + null bracket, then recover cleanly to 23/23."""
        with tempfile.TemporaryDirectory(prefix="wad23_r401_") as td:
            tp = Path(td)
            nw_ok = tp / "nw_ok"
            _write_fake_nw_caches(nw_ok, lmp_bin_sha=MOCK_SHA_A)
            out_dir = tp / "out_full"
            calls: list[str] = []
            with mock.patch.object(pack, "_run_lammps_with_deadline", side_effect=_build_mock_lammps_runner(calls)):
                self.assertEqual(
                    pack.main(["--mode", "run-all", "--out-dir", str(out_dir), "--nw-cache-dir", str(nw_ok), "--workers", "4", "--skip-lmp-qualify", "--mock-lmp-sha256", MOCK_SHA_A, "--confirm-design-go"]),
                    0,
                )
            self.assertEqual(json.loads((out_dir / pack.CANONICAL_SUMMARY_NAME).read_text(encoding="utf-8"))["status"], "COMPLETE")

            # Exact Codex R4-01 counterexample: delete ONLY s202.lammps_bin_sha256 in out_dir/nw_cache/nw_cache_manifest.json and pass out_dir/nw_cache as --nw-cache-dir on resume!
            mp = out_dir / "nw_cache" / pack.NW_MANIFEST_NAME
            mo = json.loads(mp.read_text(encoding="utf-8"))
            del mo["seeds"]["s202"]["lammps_bin_sha256"]
            mp.write_text(json.dumps(mo, indent=2) + "\n", encoding="utf-8")

            n_before = len(calls)
            with mock.patch.object(pack, "_run_lammps_with_deadline", side_effect=_build_mock_lammps_runner(calls)):
                rc_fail = pack.main(["--mode", "run-all", "--out-dir", str(out_dir), "--nw-cache-dir", str(out_dir / "nw_cache"), "--workers", "4", "--skip-lmp-qualify", "--mock-lmp-sha256", MOCK_SHA_A, "--confirm-design-go"])
            self.assertEqual(rc_fail, 1)
            self.assertEqual(len(calls), n_before)

            # Top-level summary, receipt, and report MUST NOT contain stale COMPLETE 23/23!
            s_ab = json.loads((out_dir / pack.CANONICAL_SUMMARY_NAME).read_text(encoding="utf-8"))
            r_ab = json.loads((out_dir / pack.CANONICAL_RECEIPT_NAME).read_text(encoding="utf-8"))
            self.assertEqual(s_ab["status"], "FAILED_ABORTED")
            self.assertEqual(r_ab["status"], "FAILED_ABORTED")
            self.assertEqual(s_ab["n_verified_arms"], 18)
            self.assertEqual(r_ab["n_verified_arms"], 18)
            self.assertEqual(r_ab["summary_sha256"], pack._sha256_file(out_dir / pack.CANONICAL_SUMMARY_NAME))
            self.assertEqual(r_ab["report_sha256"], pack._sha256_file(out_dir / pack.CANONICAL_REPORT_NAME))
            self.assertIsNone(s_ab["evaluation"]["track_7c_bridge"]["per_seed"]["s202"]["bracket_nominal_MPa"])
            self.assertIsNone(s_ab["evaluation"]["track_7c_bridge"]["three_seed_bracket_envelope_nominal_MPa"])
            self.assertTrue((out_dir / "_superseded_published").is_dir())

            # Restore valid nw_cache_dir and resume -> recovers cleanly to COMPLETE 23/23 (running only the 5 missing s202 arms)!
            with mock.patch.object(pack, "_run_lammps_with_deadline", side_effect=_build_mock_lammps_runner(calls)):
                rc_rec = pack.main(["--mode", "run-all", "--out-dir", str(out_dir), "--nw-cache-dir", str(nw_ok), "--workers", "4", "--skip-lmp-qualify", "--mock-lmp-sha256", MOCK_SHA_A, "--confirm-design-go"])
            self.assertEqual(rc_rec, 0)
            self.assertEqual(len(calls), n_before + 5)
            s_ok = json.loads((out_dir / pack.CANONICAL_SUMMARY_NAME).read_text(encoding="utf-8"))
            self.assertEqual(s_ok["status"], "COMPLETE")
            self.assertEqual(s_ok["n_verified_arms"], 23)
            self.assertIsNotNone(s_ok["evaluation"]["track_7c_bridge"]["three_seed_bracket_envelope_nominal_MPa"])

    def test_26_r4_02_periodic_shifted_and_translated_cnf_duplicate_rejected(self) -> None:
        """R4-02: shifting s101 CNF by +Lx (periodic image) OR rigid lateral periodic translation MUST yield identical geom SHA and be rejected as s202."""
        with tempfile.TemporaryDirectory(prefix="wad23_r402_") as td:
            tp = Path(td)
            s101_raw = (pack.REPO_ROOT / pack.DEFAULT_NW_S101_REL).read_text(encoding="utf-8")
            s202_init = pack.s6.build_nonwoven_initial_cnf(seed=202)

            # 1) Exact Codex R4-02 counterexample: x <- x + Lx
            shift_lx = json.loads(s101_raw)
            shift_lx["angles_deg"] = list(s202_init["angles_deg"])
            for a in shift_lx["atoms"]:
                a[2] = float(a[2]) + float(shift_lx["Lx"])
            self.assertEqual(pack.compute_settled_nw_geometry_sha256(shift_lx), pack.CANONICAL_NW_S101_GEOM_SHA256)

            # 2) Rigid lateral periodic translation inside [0, Lx) x [0, Ly) -> STILL identical geom SHA!
            rigid_tr = json.loads(s101_raw)
            rigid_tr["angles_deg"] = list(s202_init["angles_deg"])
            for a in rigid_tr["atoms"]:
                a[2] = (float(a[2]) + 0.37) % float(rigid_tr["Lx"])
                a[3] = (float(a[3]) + 0.81) % float(rigid_tr["Ly"])
            self.assertEqual(pack.compute_settled_nw_geometry_sha256(rigid_tr), pack.CANONICAL_NW_S101_GEOM_SHA256)

            for tag, obj in (("shift_lx", shift_lx), ("rigid_tr", rigid_tr)):
                nw_bad = tp / f"nw_{tag}"
                _write_fake_nw_caches(nw_bad, lmp_bin_sha=MOCK_SHA_A)
                p_s202 = nw_bad / "_settled_nonwoven_cnf_s202.json"
                p_s202.write_text(json.dumps(obj) + "\n", encoding="utf-8")
                m_bad = json.loads((nw_bad / pack.NW_MANIFEST_NAME).read_text(encoding="utf-8"))
                m_bad["seeds"]["s202"]["settled_file_sha256"] = pack._sha256_file(p_s202)
                m_bad["seeds"]["s202"]["settled_geom_sha256"] = pack.compute_settled_nw_geometry_sha256(obj)
                (nw_bad / pack.NW_MANIFEST_NAME).write_text(json.dumps(m_bad, indent=2) + "\n", encoding="utf-8")

                with self.assertRaises(RuntimeError):
                    pack._load_and_validate_nw_json(p_s202, 202)
                _, _, _, ok_v, _ = pack.validate_nw_cache_entry(nw_bad, 202, expected_lammps_bin_sha256=MOCK_SHA_A)
                self.assertFalse(ok_v)
                with self.assertRaises(RuntimeError):
                    pack.prepare_settled_nonwoven_caches([101, 202, 303], "lmp_serial", MOCK_SHA_A, tp / f"out_{tag}", nw_bad, 1, None)

    def test_27_r4_03_trailing_newline_in_hex_sha_rejected(self) -> None:
        """R4-03: 64-hex or 16-hex SHA followed by a trailing LF (65/17 chars) MUST be rejected everywhere."""
        self.assertTrue(pack._is_valid_full_sha256(MOCK_SHA_A))
        self.assertFalse(pack._is_valid_full_sha256(MOCK_SHA_A + "\n"))
        self.assertFalse(pack._is_valid_full_sha256("\n" + MOCK_SHA_A))
        self.assertTrue(pack._is_valid_legacy_sha16(MOCK_SHA_A[:16]))
        self.assertFalse(pack._is_valid_legacy_sha16(MOCK_SHA_A[:16] + "\n"))
        with tempfile.TemporaryDirectory(prefix="wad23_r403_") as td:
            nw_dir = Path(td) / "nw"
            _write_fake_nw_caches(nw_dir, lmp_bin_sha=MOCK_SHA_A + "\n")
            _, _, _, ok_v, rsn_v = pack.validate_nw_cache_entry(nw_dir, 202, expected_lammps_bin_sha256=None)
            self.assertFalse(ok_v)
            self.assertIn("missing_or_invalid_lammps_bin_sha256", rsn_v)

    def test_28_r4_01_subset_coexistence_and_mid_quarantine_kill_tar_verified(self) -> None:
        """R4-01 (R5 closure): (a) stale subset 7C COMPLETE 12/12 MUST be retired on canonical abort (0 stale COMPLETE in tar); (b) hard kill right after 1st quarantine move MUST leave top-level IN_PROGRESS_INCOMPLETE 18/23 + null bracket (never stale COMPLETE 23/23) in tar."""
        import tarfile

        with tempfile.TemporaryDirectory(prefix="wad23_r401_r5_") as td:
            tp = Path(td)
            nw_ok = tp / "nw_ok"
            _write_fake_nw_caches(nw_ok, lmp_bin_sha=MOCK_SHA_A)

            # Part (a): Complete 23/23 -> publish 7C subset 12/12 in SAME out_dir -> delete s202 engine SHA -> canonical resume aborts -> inspect real tar!
            out_a = tp / "out_sub"
            calls_a: list[str] = []
            with mock.patch.object(pack, "_run_lammps_with_deadline", side_effect=_build_mock_lammps_runner(calls_a)):
                self.assertEqual(
                    pack.main(["--mode", "run-all", "--out-dir", str(out_a), "--nw-cache-dir", str(nw_ok), "--workers", "4", "--skip-lmp-qualify", "--mock-lmp-sha256", MOCK_SHA_A, "--confirm-design-go"]),
                    0,
                )
                self.assertEqual(
                    pack.main(["--mode", "run-all", "--out-dir", str(out_a), "--nw-cache-dir", str(nw_ok), "--tracks", pack.TRACK_7C, "--workers", "4", "--skip-lmp-qualify", "--mock-lmp-sha256", MOCK_SHA_A, "--confirm-design-go"]),
                    0,
                )
            self.assertTrue((out_a / "wad_followup_subset_track_7c_bridge_summary.json").is_file())

            mp_a = out_a / "nw_cache" / pack.NW_MANIFEST_NAME
            mo_a = json.loads(mp_a.read_text(encoding="utf-8"))
            del mo_a["seeds"]["s202"]["lammps_bin_sha256"]
            mp_a.write_text(json.dumps(mo_a, indent=2) + "\n", encoding="utf-8")

            with mock.patch.object(pack, "_run_lammps_with_deadline", side_effect=_build_mock_lammps_runner(calls_a)):
                rc_ab = pack.main(["--mode", "run-all", "--out-dir", str(out_a), "--nw-cache-dir", str(out_a / "nw_cache"), "--workers", "4", "--skip-lmp-qualify", "--mock-lmp-sha256", MOCK_SHA_A, "--confirm-design-go"])
            self.assertEqual(rc_ab, 1)

            tar_a = tp / "ret_a.tar.gz"
            with tarfile.open(tar_a, "w:gz") as tf:
                tf.add(out_a, arcname=out_a.name)
            ext_a = tp / "ext_a"
            with tarfile.open(tar_a, "r:gz") as tf:
                tf.extractall(ext_a)
            root_a = ext_a / out_a.name
            # ZERO top-level subset files may survive alongside canonical FAILED_ABORTED!
            self.assertEqual(list(root_a.glob("wad_followup_subset_*")), [])
            sum_a = json.loads((root_a / pack.CANONICAL_SUMMARY_NAME).read_text(encoding="utf-8"))
            rec_a = json.loads((root_a / pack.CANONICAL_RECEIPT_NAME).read_text(encoding="utf-8"))
            self.assertEqual(sum_a["status"], "FAILED_ABORTED")
            self.assertEqual(rec_a["status"], "FAILED_ABORTED")
            self.assertEqual(sum_a["n_verified_arms"], 18)
            self.assertIsNone(sum_a["evaluation"]["track_7c_bridge"]["per_seed"]["s202"]["bracket_nominal_MPa"])
            self.assertIsNone(sum_a["evaluation"]["track_7c_bridge"]["three_seed_bracket_envelope_nominal_MPa"])
            self.assertEqual(rec_a["summary_sha256"], pack._sha256_file(root_a / pack.CANONICAL_SUMMARY_NAME))
            self.assertEqual(rec_a["report_sha256"], pack._sha256_file(root_a / pack.CANONICAL_REPORT_NAME))

            # Part (b): Complete 23/23 -> delete s202 engine SHA -> simulate hard kill (SystemExit(67)) right AFTER 1st quarantine move!
            out_b = tp / "out_kill"
            calls_b: list[str] = []
            with mock.patch.object(pack, "_run_lammps_with_deadline", side_effect=_build_mock_lammps_runner(calls_b)):
                self.assertEqual(
                    pack.main(["--mode", "run-all", "--out-dir", str(out_b), "--nw-cache-dir", str(nw_ok), "--workers", "4", "--skip-lmp-qualify", "--mock-lmp-sha256", MOCK_SHA_A, "--confirm-design-go"]),
                    0,
                )
            mp_b = out_b / "nw_cache" / pack.NW_MANIFEST_NAME
            mo_b = json.loads(mp_b.read_text(encoding="utf-8"))
            del mo_b["seeds"]["s202"]["lammps_bin_sha256"]
            mp_b.write_text(json.dumps(mo_b, indent=2) + "\n", encoding="utf-8")

            orig_q = pack._quarantine_dir
            q_moves = {"n": 0}

            def _kill_after_first_quarantine(src_dir: Path, out_dir: Path, tag: str, reason: str) -> Path:
                dst = orig_q(src_dir, out_dir, tag, reason)
                q_moves["n"] += 1
                raise SystemExit(67)

            with mock.patch.object(pack, "_quarantine_dir", side_effect=_kill_after_first_quarantine):
                with self.assertRaises(SystemExit) as cm_exit:
                    pack.main(["--mode", "run-all", "--out-dir", str(out_b), "--nw-cache-dir", str(out_b / "nw_cache"), "--workers", "4", "--skip-lmp-qualify", "--mock-lmp-sha256", MOCK_SHA_A, "--confirm-design-go"])
            self.assertEqual(cm_exit.exception.code, 67)
            self.assertEqual(q_moves["n"], 1)

            tar_b = tp / "ret_b.tar.gz"
            with tarfile.open(tar_b, "w:gz") as tf:
                tf.add(out_b, arcname=out_b.name)
            ext_b = tp / "ext_b"
            with tarfile.open(tar_b, "r:gz") as tf:
                tf.extractall(ext_b)
            root_b = ext_b / out_b.name
            # Exactly 22 active arm dirs remain on disk, ZERO stale COMPLETE at top level, top-level says IN_PROGRESS_INCOMPLETE 18/23 + null!
            self.assertEqual(len(list((root_b / "arms").glob("*/receipt.json"))), 22)
            self.assertEqual(list(root_b.glob("wad_followup_subset_*")), [])
            sum_b = json.loads((root_b / pack.CANONICAL_SUMMARY_NAME).read_text(encoding="utf-8"))
            rec_b = json.loads((root_b / pack.CANONICAL_RECEIPT_NAME).read_text(encoding="utf-8"))
            self.assertEqual(sum_b["status"], "IN_PROGRESS_INCOMPLETE")
            self.assertEqual(rec_b["status"], "IN_PROGRESS_INCOMPLETE")
            self.assertEqual(sum_b["n_verified_arms"], 18)
            self.assertEqual(rec_b["n_verified_arms"], 18)
            self.assertIsNone(sum_b["evaluation"]["track_7c_bridge"]["per_seed"]["s202"]["bracket_nominal_MPa"])
            self.assertIsNone(sum_b["evaluation"]["track_7c_bridge"]["three_seed_bracket_envelope_nominal_MPa"])
            self.assertEqual(rec_b["summary_sha256"], pack._sha256_file(root_b / pack.CANONICAL_SUMMARY_NAME))
            self.assertEqual(rec_b["report_sha256"], pack._sha256_file(root_b / pack.CANONICAL_REPORT_NAME))
            # Offline analyze-only on extracted tar agrees 18/23 + null!
            self.assertEqual(pack.main(["--mode", "analyze-only", "--out-dir", str(root_b)]), 0)
            off_b = json.loads((root_b / pack.OFFLINE_ANALYSIS_NAME).read_text(encoding="utf-8"))
            self.assertEqual(off_b["n_verified_arms"], 18)
            self.assertIsNone(off_b["evaluation"]["track_7c_bridge"]["three_seed_bracket_envelope_nominal_MPa"])

    def test_29_r4_02_half_ulp_rigid_translation_and_boundary_free_periodic_dup_rejected(self) -> None:
        """R4-02 (R5 closure): half-ULP rigid shifts (0.370000004/5/6, 0.81), arbitrary shifts, and boundary-engineered sibling copies MUST be rejected in fresh intake, resume, and offline; 3 distinct seeds pass."""
        with tempfile.TemporaryDirectory(prefix="wad23_r402_r5_") as td:
            tp = Path(td)
            s101_raw = (pack.REPO_ROOT / pack.DEFAULT_NW_S101_REL).read_text(encoding="utf-8")
            s202_init = pack.s6.build_nonwoven_initial_cnf(seed=202)
            s303_init = pack.s6.build_nonwoven_initial_cnf(seed=303)

            # 1) Exact Codex R5 counterexample + neighbors + arbitrary non-dyadic translation MUST ALL match canonical s101 geom SHA & max_periodic_rel_coord_diff_um < 1e-12!
            s101_obj = json.loads(s101_raw)
            for dx, dy in (
                (0.370000004, 0.81),
                (0.370000005, 0.81),
                (0.370000006, 0.81),
                (1.234567891, 0.987654321),
            ):
                shifted = json.loads(s101_raw)
                shifted["angles_deg"] = list(s202_init["angles_deg"])
                for a in shifted["atoms"]:
                    a[2] = (float(a[2]) + dx) % float(shifted["Lx"])
                    a[3] = (float(a[3]) + dy) % float(shifted["Ly"])
                self.assertEqual(pack.compute_settled_nw_geometry_sha256(shifted), pack.CANONICAL_NW_S101_GEOM_SHA256)
                self.assertLess(pack.max_periodic_rel_coord_diff_um(shifted, s101_obj), 1e-12)

            # 2) Full end-to-end fresh intake, resume, and offline check on exact Codex R5 (0.370000005, 0.81) shift!
            half_ulp = json.loads(s101_raw)
            half_ulp["angles_deg"] = list(s202_init["angles_deg"])
            for a in half_ulp["atoms"]:
                a[2] = (float(a[2]) + 0.370000005) % float(half_ulp["Lx"])
                a[3] = (float(a[3]) + 0.81) % float(half_ulp["Ly"])

            nw_half = tp / "nw_half"
            _write_fake_nw_caches(nw_half, lmp_bin_sha=MOCK_SHA_A)
            p_s202 = nw_half / "_settled_nonwoven_cnf_s202.json"
            p_s202.write_text(json.dumps(half_ulp) + "\n", encoding="utf-8")
            m_half = json.loads((nw_half / pack.NW_MANIFEST_NAME).read_text(encoding="utf-8"))
            m_half["seeds"]["s202"]["settled_file_sha256"] = pack._sha256_file(p_s202)
            m_half["seeds"]["s202"]["settled_geom_sha256"] = pack.compute_settled_nw_geometry_sha256(half_ulp)
            (nw_half / pack.NW_MANIFEST_NAME).write_text(json.dumps(m_half, indent=2) + "\n", encoding="utf-8")

            calls_new: list[str] = []
            with mock.patch.object(pack, "_run_lammps_with_deadline", side_effect=_build_mock_lammps_runner(calls_new)):
                rc_new = pack.main(["--mode", "run-all", "--out-dir", str(tp / "out_new"), "--nw-cache-dir", str(nw_half), "--tracks", pack.TRACK_7C, "--workers", "2", "--skip-lmp-qualify", "--mock-lmp-sha256", MOCK_SHA_A, "--confirm-design-go"])
            self.assertEqual(rc_new, 1)
            self.assertEqual(len(calls_new), 0)

            # Build valid 7C 12/12 with 3 distinct seeds first, then tamper published s202 with half_ulp -> offline & resume MUST reject s202 & null 3-seed envelope!
            nw_ok = tp / "nw_ok"
            _write_fake_nw_caches(nw_ok, lmp_bin_sha=MOCK_SHA_A)
            out_ok = tp / "out_ok"
            calls_ok: list[str] = []
            with mock.patch.object(pack, "_run_lammps_with_deadline", side_effect=_build_mock_lammps_runner(calls_ok)):
                self.assertEqual(
                    pack.main(["--mode", "run-all", "--out-dir", str(out_ok), "--nw-cache-dir", str(nw_ok), "--tracks", pack.TRACK_7C, "--workers", "4", "--skip-lmp-qualify", "--mock-lmp-sha256", MOCK_SHA_A, "--confirm-design-go"]),
                    0,
                )
            self.assertEqual(pack.main(["--mode", "analyze-only", "--out-dir", str(out_ok), "--tracks", pack.TRACK_7C]), 0)
            off_good = json.loads((out_ok / pack.OFFLINE_ANALYSIS_NAME).read_text(encoding="utf-8"))
            self.assertEqual(off_good["n_verified_arms"], 12)
            self.assertIsNotNone(off_good["evaluation"]["track_7c_bridge"]["three_seed_bracket_envelope_nominal_MPa"])

            # Swap s202 in published out_ok/nw_cache to half_ulp and update s202 arm receipts to match -> offline MUST null s202 & 3-seed bracket!
            out_s202 = out_ok / "nw_cache" / "_settled_nonwoven_cnf_s202.json"
            out_s202.write_text(json.dumps(half_ulp) + "\n", encoding="utf-8")
            fsha_h = pack._sha256_file(out_s202)
            gsha_h = pack.compute_settled_nw_geometry_sha256(half_ulp)
            mo_ok = json.loads((out_ok / "nw_cache" / pack.NW_MANIFEST_NAME).read_text(encoding="utf-8"))
            mo_ok["seeds"]["s202"]["settled_file_sha256"] = fsha_h
            mo_ok["seeds"]["s202"]["settled_geom_sha256"] = gsha_h
            (out_ok / "nw_cache" / pack.NW_MANIFEST_NAME).write_text(json.dumps(mo_ok, indent=2) + "\n", encoding="utf-8")
            for pf in (20, 25, 30, 35):
                rp = out_ok / "arms" / f"S7C_plam{pf}_B_s202_p95" / "receipt.json"
                ro = json.loads(rp.read_text(encoding="utf-8"))
                ro["nw_settled_sha256"] = fsha_h
                ro["nw_settled_geom_sha256"] = gsha_h
                rp.write_text(json.dumps(ro, indent=2) + "\n", encoding="utf-8")

            self.assertEqual(pack.main(["--mode", "analyze-only", "--out-dir", str(out_ok), "--tracks", pack.TRACK_7C]), 0)
            off_tainted = json.loads((out_ok / pack.OFFLINE_ANALYSIS_NAME).read_text(encoding="utf-8"))
            self.assertEqual(off_tainted["n_verified_arms"], 0)
            self.assertIsNone(off_tainted["evaluation"]["track_7c_bridge"]["per_seed"]["s202"]["bracket_nominal_MPa"])
            self.assertIsNone(off_tainted["evaluation"]["track_7c_bridge"]["three_seed_bracket_envelope_nominal_MPa"])

            # 3) Adversarial sibling s202->s303 copy sitting ON a 0.5e-6 rounding boundary + tiny 2e-7 um jitter (breaks ANY quantized hash!) -> Layer 2 boundary-free continuous check STILL rejects!
            nw_sib = tp / "nw_sib"
            _write_fake_nw_caches(nw_sib, lmp_bin_sha=MOCK_SHA_A)
            s202_sib = json.loads((nw_sib / "_settled_nonwoven_cnf_s202.json").read_text(encoding="utf-8"))
            s303_adv = json.loads(json.dumps(s202_sib))
            s303_adv["angles_deg"] = list(s303_init["angles_deg"])
            for a in s303_adv["atoms"]:
                a[2] = (float(a[2]) + 0.370000005) % float(s303_adv["Lx"])
                a[3] = (float(a[3]) + 0.81) % float(s303_adv["Ly"])
            # Nudge atom 2 by +6e-7 um so even 1e-6 quantized hash differs, while physical geometry is identical within 0.6 pm (< 1e-4 um)!
            s303_adv["atoms"][1][2] = (float(s303_adv["atoms"][1][2]) + 6.0e-7) % float(s303_adv["Lx"])
            self.assertNotEqual(pack.compute_settled_nw_geometry_sha256(s202_sib), pack.compute_settled_nw_geometry_sha256(s303_adv))
            p_s303 = nw_sib / "_settled_nonwoven_cnf_s303.json"
            p_s303.write_text(json.dumps(s303_adv) + "\n", encoding="utf-8")
            m_sib = json.loads((nw_sib / pack.NW_MANIFEST_NAME).read_text(encoding="utf-8"))
            m_sib["seeds"]["s303"]["settled_file_sha256"] = pack._sha256_file(p_s303)
            m_sib["seeds"]["s303"]["settled_geom_sha256"] = pack.compute_settled_nw_geometry_sha256(s303_adv)
            (nw_sib / pack.NW_MANIFEST_NAME).write_text(json.dumps(m_sib, indent=2) + "\n", encoding="utf-8")
            _, _, _, ok_sib, rsn_sib = pack.validate_nw_cache_entry(nw_sib, 303, expected_lammps_bin_sha256=MOCK_SHA_A)
            self.assertFalse(ok_sib)
            self.assertIn("periodic_geom_collision", rsn_sib)

    def test_30_r6_01_bot_grip_recompute_and_coord_only_dup_rejection(self) -> None:
        """Codex R6-01: canonical lowest-24 bot_grip_ids verification + coordinate-only periodic equivalence."""
        with tempfile.TemporaryDirectory() as td:
            tp = Path(td)
            real_s101 = json.loads((pack.REPO_ROOT / pack.DEFAULT_NW_S101_REL).read_text(encoding="utf-8"))
            s202_init = pack.s6.build_nonwoven_initial_cnf(seed=202)

            # Confirm canonical s101 matches producer lowest-24 (z, id) rule (atom 36 in, atom 24 out)
            exp_s101_bg = pack.compute_canonical_bot_grip_ids(real_s101["atoms"])
            self.assertEqual(real_s101["bot_grip_ids"], exp_s101_bg)
            self.assertIn(36, exp_s101_bg)
            self.assertNotIn(24, exp_s101_bg)

            # Case 1 (exact Codex R6-01): copy s101 atoms & bonds to s202, swap bot_grip_ids 36 -> 24
            dup_grip = json.loads(json.dumps(real_s101))
            dup_grip["angles_deg"] = list(s202_init["angles_deg"])
            dup_grip["bot_grip_ids"] = sorted([24 if i == 36 else i for i in real_s101["bot_grip_ids"]])
            # Layer 2 coordinate-only periodic distance MUST be 0.0 um even though bot_grip_ids differ!
            self.assertEqual(pack.max_periodic_rel_coord_diff_um(dup_grip, real_s101), 0.0)

            nw_bad1 = tp / "nw_r601_grip"
            _write_fake_nw_caches(nw_bad1, lmp_bin_sha=MOCK_SHA_A)
            p_s202_1 = nw_bad1 / "_settled_nonwoven_cnf_s202.json"
            p_s202_1.write_text(json.dumps(dup_grip) + "\n", encoding="utf-8")
            m1 = json.loads((nw_bad1 / pack.NW_MANIFEST_NAME).read_text(encoding="utf-8"))
            m1["seeds"]["s202"]["settled_file_sha256"] = pack._sha256_file(p_s202_1)
            m1["seeds"]["s202"]["settled_geom_sha256"] = pack.compute_settled_nw_geometry_sha256(dup_grip)
            (nw_bad1 / pack.NW_MANIFEST_NAME).write_text(json.dumps(m1, indent=2) + "\n", encoding="utf-8")

            # Direct validator rejects with bot_grip_ids mismatch
            with self.assertRaises(RuntimeError) as ctx1:
                pack._load_and_validate_nw_json(p_s202_1, 202)
            self.assertIn("bot_grip_ids mismatch", str(ctx1.exception))

            # New run-all MUST fail rc=1 with 0 mock invocations
            out_new1 = tp / "out_new1"
            calls_new1: list[str] = []
            with mock.patch.object(pack, "_run_lammps_with_deadline", side_effect=_build_mock_lammps_runner(calls_new1)):
                rc_new1 = pack.main(
                    [
                        "--mode", "run-all",
                        "--out-dir", str(out_new1),
                        "--nw-cache-dir", str(nw_bad1),
                        "--tracks", pack.TRACK_7C,
                        "--workers", "2",
                        "--skip-lmp-qualify",
                        "--mock-lmp-sha256", MOCK_SHA_A,
                        "--confirm-design-go",
                    ]
                )
            self.assertEqual(rc_new1, 1)
            self.assertEqual(len(calls_new1), 0)

            # Build legitimate 12/12 7C run, then inject R6-01 grip-swapped s202 into published cache -> offline & resume MUST reject!
            nw_ok = tp / "nw_ok"
            _write_fake_nw_caches(nw_ok, lmp_bin_sha=MOCK_SHA_A)
            out_ok = tp / "out_ok"
            calls_ok: list[str] = []
            with mock.patch.object(pack, "_run_lammps_with_deadline", side_effect=_build_mock_lammps_runner(calls_ok)):
                self.assertEqual(
                    pack.main(
                        [
                            "--mode", "run-all",
                            "--out-dir", str(out_ok),
                            "--nw-cache-dir", str(nw_ok),
                            "--tracks", pack.TRACK_7C,
                            "--workers", "4",
                            "--skip-lmp-qualify",
                            "--mock-lmp-sha256", MOCK_SHA_A,
                            "--confirm-design-go",
                        ]
                    ),
                    0,
                )
            self.assertEqual(len(calls_ok), 12)
            # Same-engine resume positive control: 0 invocations, 12/12
            calls_res_ok: list[str] = []
            with mock.patch.object(pack, "_run_lammps_with_deadline", side_effect=_build_mock_lammps_runner(calls_res_ok)):
                self.assertEqual(
                    pack.main(
                        [
                            "--mode", "run-all",
                            "--out-dir", str(out_ok),
                            "--nw-cache-dir", str(nw_ok),
                            "--tracks", pack.TRACK_7C,
                            "--workers", "4",
                            "--skip-lmp-qualify",
                            "--mock-lmp-sha256", MOCK_SHA_A,
                            "--confirm-design-go",
                        ]
                    ),
                    0,
                )
            self.assertEqual(len(calls_res_ok), 0)

            # Tamper out_ok s202 cache + arm receipts with R6-01 dup_grip -> offline & resume MUST exclude s202 & null 3-seed envelope!
            out_s202 = out_ok / "nw_cache" / "_settled_nonwoven_cnf_s202.json"
            out_s202.write_text(json.dumps(dup_grip) + "\n", encoding="utf-8")
            fsha1 = pack._sha256_file(out_s202)
            gsha1 = pack.compute_settled_nw_geometry_sha256(dup_grip)
            mo = json.loads((out_ok / "nw_cache" / pack.NW_MANIFEST_NAME).read_text(encoding="utf-8"))
            mo["seeds"]["s202"]["settled_file_sha256"] = fsha1
            mo["seeds"]["s202"]["settled_geom_sha256"] = gsha1
            (out_ok / "nw_cache" / pack.NW_MANIFEST_NAME).write_text(json.dumps(mo, indent=2) + "\n", encoding="utf-8")
            for pf in (20, 25, 30, 35):
                rp = out_ok / "arms" / f"S7C_plam{pf}_B_s202_p95" / "receipt.json"
                ro = json.loads(rp.read_text(encoding="utf-8"))
                ro["nw_settled_sha256"] = fsha1
                ro["nw_settled_geom_sha256"] = gsha1
                rp.write_text(json.dumps(ro, indent=2) + "\n", encoding="utf-8")

            self.assertEqual(pack.main(["--mode", "analyze-only", "--out-dir", str(out_ok), "--tracks", pack.TRACK_7C]), 0)
            off1 = json.loads((out_ok / pack.OFFLINE_ANALYSIS_NAME).read_text(encoding="utf-8"))
            self.assertEqual(off1["n_verified_arms"], 4)
            self.assertIsNone(off1["evaluation"]["track_7c_bridge"]["per_seed"]["s202"]["bracket_nominal_MPa"])
            self.assertIsNone(off1["evaluation"]["track_7c_bridge"]["three_seed_bracket_envelope_nominal_MPa"])

            calls_res_bad: list[str] = []
            with mock.patch.object(pack, "_run_lammps_with_deadline", side_effect=_build_mock_lammps_runner(calls_res_bad)):
                rc_res_bad = pack.main(
                    [
                        "--mode", "run-all",
                        "--out-dir", str(out_ok),
                        "--nw-cache-dir", str(nw_bad1),
                        "--tracks", pack.TRACK_7C,
                        "--workers", "2",
                        "--skip-lmp-qualify",
                        "--mock-lmp-sha256", MOCK_SHA_A,
                        "--confirm-design-go",
                    ]
                )
            self.assertEqual(rc_res_bad, 1)
            self.assertEqual(len(calls_res_bad), 0)

            # Case 2 (defense-in-depth): identical s101 coords + canonical bot_grip_ids, but 1 cross-bond deleted -> Layer 2 coord-only check STILL rejects!
            dup_bond = json.loads(json.dumps(real_s101))
            dup_bond["angles_deg"] = list(s202_init["angles_deg"])
            dup_bond["bonds"] = dup_bond["bonds"][:-1]
            self.assertNotEqual(pack.compute_settled_nw_geometry_sha256(dup_bond), pack.CANONICAL_NW_S101_GEOM_SHA256)
            self.assertEqual(pack.max_periodic_rel_coord_diff_um(dup_bond, real_s101), 0.0)
            p_bond = tp / "_settled_nonwoven_cnf_s202_bond.json"
            p_bond.write_text(json.dumps(dup_bond) + "\n", encoding="utf-8")
            with self.assertRaises(RuntimeError) as ctx2:
                pack._load_and_validate_nw_json(p_bond, 202)
            self.assertIn("periodically matches canonical s101", str(ctx2.exception))

            # Case 3: legitimate distinct s202 coords with 1 bot_grip_ids swapped out of lowest 24 -> rejected!
            s202_legit = json.loads((nw_ok / "_settled_nonwoven_cnf_s202.json").read_text(encoding="utf-8"))
            bad_bg = list(s202_legit["bot_grip_ids"])
            replacement_id = next(i for i in range(1, 117) if i not in bad_bg)
            bad_bg[-1] = replacement_id
            s202_legit["bot_grip_ids"] = sorted(bad_bg)
            p_legit_bad = tp / "_settled_nonwoven_cnf_s202_badbg.json"
            p_legit_bad.write_text(json.dumps(s202_legit) + "\n", encoding="utf-8")
            with self.assertRaises(RuntimeError) as ctx3:
                pack._load_and_validate_nw_json(p_legit_bad, 202)
            self.assertIn("bot_grip_ids mismatch", str(ctx3.exception))


if __name__ == "__main__":
    unittest.main()
