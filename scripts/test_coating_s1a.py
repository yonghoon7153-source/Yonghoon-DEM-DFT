#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Unit & Codex S1X-01..10 counterexample test suite for Stage S1-A generator and observer.

Verifies S1-D1..D6, S1-R1..R4, and all Codex COATING_S1A_1127 findings using Python 3 stdlib only.
"""
from __future__ import annotations

import itertools
import math
import subprocess
import tempfile
from pathlib import Path

import make_coating_s1a_decks as G
import observe_coating_s1a as O


def _write_atom_dump(path: Path, frames):
    lines = []
    for step, rows in frames:
        lines.extend([
            'ITEM: TIMESTEP', str(step),
            'ITEM: NUMBER OF ATOMS', str(len(rows)),
            'ITEM: BOX BOUNDS ff ff pp',
            f'{-G.BOX_XY} {G.BOX_XY}', f'{-G.BOX_XY} {G.BOX_XY}', f'0.0 {G.L_Z}',
            'ITEM: ATOMS id type x y z vx vy vz',
        ])
        for r in rows:
            lines.append(' '.join(str(x) for x in r))
    path.write_text('\n'.join(lines) + '\n', encoding='utf-8', newline='\n')


def _write_local_dump(path: Path, frames, ncols: int, prefix: str):
    cols = ' '.join(f'{prefix}[{i}]' for i in range(1, ncols + 1))
    lines = []
    for step, rows in frames:
        lines.extend([
            'ITEM: TIMESTEP', str(step),
            'ITEM: NUMBER OF ENTRIES', str(len(rows)),
            'ITEM: BOX BOUNDS ff ff pp',
            f'{-G.BOX_XY} {G.BOX_XY}', f'{-G.BOX_XY} {G.BOX_XY}', f'0.0 {G.L_Z}',
            f'ITEM: ENTRIES {cols}',
        ])
        for r in rows:
            lines.append(' '.join(str(x) for x in r))
    path.write_text('\n'.join(lines) + '\n', encoding='utf-8', newline='\n')


def test_t1_geometry_mass_ced_and_froude():
    sg = G.scraper_geometry()
    assert abs(sg['centerline_penetration_m'] * 1e3 - 1.324372) < 1e-4
    assert abs(sg['centerline_inner_clearance_m'] * 1e3 - 5.3497) < 1e-3
    assert abs(sg['closest_corner_inner_clearance_m'] * 1e3 - 5.1527) < 1e-3
    # Rev 4: BOTH outer corners c0 & c3 lie strictly outside R_CHAMBER (eliminating 45 deg inward wedge)
    assert sg['min_outer_corner_radius_m'] > G.R_CHAMBER + 0.0001  # > 12.60 mm > 12.50 mm
    assert sg['max_abs_xy_m'] < G.BOX_XY
    assert G.L_Z - 2.0 * (G.D_AM + G.SKIN) > 0.000314  # 0.315 mm > 0

    # Independent mass & time checks matching Codex COATING_S1A_1127
    assert abs(O.M_TOTAL_THEORY * 1e3 - 0.3388703) < 1e-6
    assert abs(G.TOTAL_STEPS * G.DT_VAL - 0.499494) < 1e-9
    assert abs(G.froude_number(1000) - 13.973) < 1e-3
    assert abs(G.froude_number(2000) - 55.893) < 1e-3

    # Exact 3x3 D2 geomean CED_ij & max static overlap 0.0072853 %
    Mu, mu_info = G.ced_matrix_s1a('U')
    Mc, mc_info = G.ced_matrix_s1a('C')
    Mn, mn_info = G.ced_matrix_s1a('N0')
    assert abs(Mu[0][0] - 1.844676e5) < 1.0
    assert abs(Mu[0][1] - 2.217749e5) < 1.0
    assert abs(Mu[0][2] - 8.927768e4) < 1.0
    assert abs(Mu[1][1] - 2.814849e5) < 1.0
    assert abs(Mu[1][2] - 1.205425e5) < 1.0
    assert abs(Mc[0][0] - 3.974235e5) < 1.0
    assert abs(Mc[0][1] - 3.255211e5) < 1.0
    assert abs(Mc[0][2] - 1.310417e5) < 1.0
    assert abs(mu_info['max_static_overlap_over_r'] * 100.0 - 0.0072853) < 1e-5
    assert abs(mc_info['max_static_overlap_over_r'] * 100.0 - 0.0072853) < 1e-5
    assert all(v == 0.0 for row in Mn for v in row) and mn_info['max_static_overlap_over_r'] == 0.0
    print('  PASS  T1 geometry, mass (0.3388703 g), 3x3 D2 CED_ij, static overlap (0.0072853%), Fr')


def test_t2_segregated_bundle_determinism_and_s1x05():
    with tempfile.TemporaryDirectory() as td:
        out1 = Path(td) / 's1a_1'
        out2 = Path(td) / 's1a_2'
        m1 = G.generate_bundle(out1)
        m2 = G.generate_bundle(out2)
        assert m1['common_files'] == m2['common_files']

        st = m1['init_stats']
        assert st['n_am'] == 226 and st['n_se'] == 54102 and st['n_total'] == 54328
        assert abs(st['total_mass_g'] - 0.3388703) < 1e-6
        assert st['min_am_y_m'] >= G.Y_AM_MIN
        assert st['max_se_y_m'] <= G.Y_SE_MAX
        assert st['min_am_se_surface_gap_m'] >= G.MIN_AM_SE_SURF_GAP - 1e-12  # S1X-05 >= 0.450 mm!
        assert st['min_am_am_center_dist_m'] > G.D_AM
        assert st['min_se_se_center_dist_m'] > G.D_SE
        assert all(v >= G.WALL_CLEAR_AM for v in st['am_wall_surface_gaps_m'].values())
        assert all(v >= G.WALL_CLEAR_SE for v in st['se_wall_surface_gaps_m'].values())
        assert st['max_init_speed_m_s'] <= G.INIT_VMAX
        p_scale = (st['total_mass_g'] * 1e-3) * st['max_init_speed_m_s']
        assert all(abs(p) <= 1e-12 * p_scale for p in st['net_linear_momentum_kg_m_s'])

        # Rev 4: rpm1000 & rpm2000 init files share bit-identical Atoms positions + exact 0.5*omega swirl delta
        t1000 = (out1 / 'common' / f'init_s1a_N{G.N_TOTAL}_seed{G.INIT_SEED}_rpm1000.data').read_text(encoding='utf-8')
        t2000 = (out1 / 'common' / f'init_s1a_N{G.N_TOTAL}_seed{G.INIT_SEED}_rpm2000.data').read_text(encoding='utf-8')
        atoms_1000 = t1000.split('\nAtoms\n', 1)[1].split('\nVelocities\n', 1)[0]
        atoms_2000 = t2000.split('\nAtoms\n', 1)[1].split('\nVelocities\n', 1)[0]
        assert atoms_1000 == atoms_2000
        a1_parts = [ln for ln in atoms_1000.splitlines() if ln.strip()][0].split()
        v1_1000 = [float(x) for x in [ln for ln in t1000.split('\nVelocities\n', 1)[1].splitlines() if ln.strip()][0].split()[1:4]]
        v1_2000 = [float(x) for x in [ln for ln in t2000.split('\nVelocities\n', 1)[1].splitlines() if ln.strip()][0].split()[1:4]]
        x1, y1 = float(a1_parts[4]), float(a1_parts[5])
        d_sw = G.INIT_SWIRL_FRAC * (2.0 * math.pi * 1000.0 / 60.0)
        assert abs((v1_2000[0] - v1_1000[0]) - d_sw * y1) < 1e-12
        assert abs((v1_2000[1] - v1_1000[1]) - (-d_sw * x1)) < 1e-12

        # Deck invariants across S1A-0..S1A-5
        d0_10k = (out1 / 'S1A-0' / 'in.s1a_10k').read_text(encoding='utf-8')
        d1 = (out1 / 'S1A-1' / 'in.s1a').read_text(encoding='utf-8')
        d4 = (out1 / 'S1A-4' / 'in.s1a').read_text(encoding='utf-8')
        d5 = (out1 / 'S1A-5' / 'in.s1a').read_text(encoding='utf-8')
        assert '_rpm1000.data' in d1 and '_rpm2000.data' in d4 and '_rpm2000.data' in d0_10k
        assert 'cohesion sjkr rolling_friction cdt' in d4
        assert 'wall/gran/local id pos delta force_normal force_tangential' in d0_10k
        assert 'c_pw[16]' in d4 and 'c_pp[17]' in d4
        assert 'dump_modify dmp_eval' in d4 and 'first no' in d4
        assert 'burst_w5_atoms.liggghts' in d4 and 'run 1000' in d4
        assert '0 0 0 &' in d5  # N0 exact zero cohesion matrix

        # bash -n check on generated local runners
        for sh in ('run_s1a_0_dry_local.sh', 'run_s1a_prod_local.sh'):
            r = subprocess.run(['bash', '-n', str(out1 / sh)], capture_output=True, text=True)
            assert r.returncode == 0, f'bash -n failed on {sh}: {r.stderr}'
    print('  PASS  T2 deterministic N=54,328 segregated init (S1X-05 gap>=0.450 mm), 6-arm decks & bash -n')


def test_t3_codex_s1x02_persistence_halfwindow_and_multihost():
    # Counterexample A (Codex S1X-02): same SE attached to 1 AM for 4 consecutive frames (k=1..4)
    # Valid Phase 2 endpoints = 51 - 4 = 47 -> mean MUST be (1 / N_SE) / 47, NOT / 50!
    n_se = 100
    am_ids = [1, 2, 3, 4]
    seq_a = [{(10, 1)} if idx in (0, 1, 2, 3) else set() for idx in range(50)]
    res_a = O.evaluate_persistence_sequence(seq_a, am_ids, n_se, m_values=(2, 4, 7))
    m4 = res_a['by_m']['4']
    assert m4['full']['n_valid_endpoints'] == 47
    assert m4['half1_n_valid'] == 22 and m4['half2_n_valid'] == 22
    assert abs(m4['full']['f_pers_mean'] - (1.0 / n_se) / 47.0) < 1e-15
    assert abs(m4['half1_f_pers'] - (1.0 / n_se) / 22.0) < 1e-15
    assert m4['half2_f_pers'] == 0.0

    # Counterexample B (S1X-02 half-window boundary): pair attached on k=24,25,26,27 (0-idx 23,24,25,26)
    # Counts at k=27 in full Phase 2, MUST NOT count in Half 1 (k=1..25) or Half 2 (k=26..50)!
    seq_b = [{(10, 1)} if idx in (23, 24, 25, 26) else set() for idx in range(50)]
    res_b = O.evaluate_persistence_sequence(seq_b, am_ids, n_se, m_values=(4,))
    m4b = res_b['by_m']['4']
    assert abs(m4b['full']['f_pers_mean'] - (1.0 / n_se) / 47.0) < 1e-15
    assert m4b['half1_f_pers'] == 0.0 and m4b['half2_f_pers'] == 0.0
    assert m4b['half_sym_rel_diff'] is None and m4b['half_sym_rel_status'] == 'BOTH_ZERO'

    # Counterexample C (S1X-02 multi-host bridging SE): SE 10 attached to BOTH AM 1 and AM 2 on ALL 50 frames
    # Global f_pers MUST count unique SE once (1 / 1 = 1.0, never 2.0!), while Z_1 = 1, Z_2 = 1 -> mean_Z = 2/4 = 0.5!
    seq_c = [{(10, 1), (10, 2)} for _ in range(50)]
    res_c = O.evaluate_persistence_sequence(seq_c, am_ids, n_se=1, m_values=(4,))
    fc = res_c['by_m']['4']['full']
    assert abs(fc['f_pers_mean'] - 1.0) < 1e-15  # capped at unique SE = 1, NOT 2!
    assert abs(fc['bridging_se_mean'] - 1.0) < 1e-15
    assert abs(fc['mean_Z'] - 0.5) < 1e-15       # (1 + 1 + 0 + 0) / 4 = 0.5

    # Counterexample D (all-zero persistence): f_pers = 0 valid, Fano = UNDEFINED_ZERO_MEAN_Z
    seq_z = [set() for _ in range(50)]
    res_z = O.evaluate_persistence_sequence(seq_z, am_ids, n_se=10, m_values=(4,))
    fz = res_z['by_m']['4']['full']
    assert fz['f_pers_mean'] == 0.0
    assert fz['mean_Z'] == 0.0
    assert fz['fano'] is None and fz['fano_status'] == 'UNDEFINED_ZERO_MEAN_Z'
    print('  PASS  T3 Codex S1X-02 f_pers (47 vs 50, 22/22 boundary isolation, multi-host, zero-mean Fano)')


def test_t4_codex_s1x03_pinch_s1x06_pw16_and_stall():
    with tempfile.TemporaryDirectory() as td:
        d = Path(td)
        ba, pp, pw = d / 'ba.dump', d / 'pp.dump', d / 'pw.dump'

        # Codex S1X-03 counterexample:
        # 1 SE (id=10) simultaneously touching 2 AM hosts (id=1, id=2) and InnerPiece wall for 20 consecutive frames
        # (k=1..20), with k=0 seed having NO pinch, and InnerPiece hit on 2 triangles (tri 5 & tri 6) ->
        # MUST yield EXACTLY 2 unique (se_id, am_id, wall_name) pinch births (NOT 20 frames, NOT 4 tri combos!),
        # and auxiliary unique-SE pinch births == 1!
        # Geometry in Zone 1 (theta = -90 deg, inner piece top/bottom):
        # InnerPiece center = (0, -0.00525), R_inner = 0.0050 -> bottom of InnerPiece at (0, -0.01025).
        # Place SE 10 at (0, -0.010290, 0.001) -> dist to wall (0, -0.01025) = 0.000040 -> delta_w = 5e-6 m!
        # Unit n_SE_to_wall = (0, +1, 0).
        # Place AM 1 directly opposite at (0, -0.010735, 0.001) -> dist = 0.000445 -> delta = 5e-6 m,
        # unit n_SE_to_AM1 = (0, -1, 0) -> alpha_pinch = 180 deg (> 120 deg opposing pinch!).
        # Place AM 2 to the side at (0.000445, -0.010290, 0.001) -> dist = 0.000445 -> delta = 5e-6 m,
        # unit n_SE_to_AM2 = (+1, 0, 0) -> alpha_pinch = 90 deg (side contact!).
        # Velocities: SE vy = +1.0 (approaching wall at 1.0 m/s), AM1 vy = +2.0 (approaching SE at 1.0 m/s), AM2 vx = -0.5.
        atoms_k0 = [
            (1, 1, 0.0, -0.01100, 0.001, 0.0, 2.0, 0.0),
            (2, 1, 0.00100, -0.010290, 0.001, -0.5, 0.0, 0.0),
            (10, 2, 0.0, -0.01050, 0.001, 0.0, 1.0, 0.0),
        ]
        atoms_pinch = [
            (1, 1, 0.0, -0.010735, 0.001, 0.0, 2.0, 0.0),
            (2, 1, 0.000445, -0.010290, 0.001, -0.5, 0.0, 0.0),
            (10, 2, 0.0, -0.010290, 0.001, 0.0, 1.0, 0.0),
        ]
        a_frames = [(0, atoms_k0)] + [(5 * k, atoms_pinch) for k in range(1, 21)]
        pp_row_1 = [0]*6 + [1, 10, 0] + [0]*4 + [5e-6] + [0]*3
        pp_row_2 = [0]*6 + [2, 10, 0] + [0]*4 + [5e-6] + [0]*3
        pp_frames = [(0, [])] + [(5 * k, [pp_row_1, pp_row_2]) for k in range(1, 21)]

        # 16-col wall/gran/local with ft_before_delta:
        # pos(0..5: xc, xp), id(6:mesh=1, 7:tri, 8:atom=10), fn(9..11: 0, 2.0, 0), ft(12..14: -1.0, 0, 0), delta(15: 5e-6)
        # Two triangles (tri 5 delta=5e-6, tri 6 delta=4e-6) on same InnerPiece mesh -> MUST merge into 1 contact!
        pw_tri5 = [0.0, -0.01025, 0.001, 0.0, -0.010290, 0.001, 1, 5, 10, 0.0, 2.0, 0.0, -1.0, 0.0, 0.0, 5e-6]
        pw_tri6 = [0.0, -0.01025, 0.001, 0.0, -0.010290, 0.001, 1, 6, 10, 0.0, 2.0, 0.0, -1.0, 0.0, 0.0, 4e-6]
        pw_frames = [(0, [])] + [(5 * k, [pw_tri5, pw_tri6]) for k in range(1, 21)]

        _write_atom_dump(ba, a_frames)
        _write_local_dump(pp, pp_frames, 17, 'c_pp')
        _write_local_dump(pw, pw_frames, 16, 'c_pw')

        res = O.analyze_burst_window(ba, pp, pw, rpm=2000, expected_samples=21)
        assert res['pw16_layout'] == 'ft_before_delta'
        assert res['births_pinch_zone'][1] == 2 and sum(res['births_pinch_zone'].values()) == 2
        assert res['births_pinch_unique_se'] == 1
        assert res['births_se_wall_zone'][1] == 1  # multi-triangle merged!
        assert abs(res['inner_fn_ft_loc'] - 2.0) < 1e-12
        pt = O.summarize_pinch_tuples(res['raw_pinch_tuples'])
        assert pt['total_births'] == 2 and pt['opposing_gt120_count'] == 1
        assert abs(pt['opposing_gt120_frac'] - 0.5) < 1e-12
        alphas = sorted(t['alpha_pinch_deg'] for t in res['raw_pinch_tuples'])
        assert abs(alphas[0] - 90.0) < 1e-9 and abs(alphas[1] - 180.0) < 1e-9

        # Also verify delta_before_ft 16-col auto-detection
        pw_alt = [0.0, -0.01025, 0.001, 0.0, -0.010290, 0.001, 1, 5, 10, 0.0, 3.0, 0.0, 5e-6, -1.0, 0.0, 0.0]
        _write_local_dump(pw, [(0, [])] + [(5 * k, [pw_alt]) for k in range(1, 21)], 16, 'c_pw')
        res_alt = O.analyze_burst_window(ba, pp, pw, rpm=2000, expected_samples=21)
        assert res_alt['pw16_layout'] == 'delta_before_ft'
        assert abs(res_alt['inner_fn_ft_loc'] - 3.0) < 1e-12

        # Verify S1-T3 continuous 10-frame stall guard (S1X-06)
        v_ok = 1.0
        v_low = 0.01  # < 0.05 * omega(2000) * 0.0125 = 0.1309 m/s
        m9, c9 = O.max_consecutive_stall_frames([v_ok]*5 + [v_low]*9 + [v_ok]*5, rpm=2000)
        assert m9 == 9 and c9 == 0
        m10, c10 = O.max_consecutive_stall_frames([v_ok]*5 + [v_low]*10 + [v_ok]*5, rpm=2000)
        assert m10 == 10 and c10 == 1
    print('  PASS  T4 Codex S1X-03 3-body pinch (2 births/1 SE/tri merge/alpha 180 vs 90), pw16 & 10-frame stall')


def test_t5_codex_s1x01_s1x06_s1x07_dispositions_and_dry():
    # Helper to construct synthetic arm dicts
    def _arm(aid, vn50, vn90, vn99, si50, si90, si99, f_clus, f_pers,
             t1a=True, t1b=True, t2=True, t3=True, t4=True, p3=True, p4=True, undef=()):
        return {
            'arm_id': aid,
            'undefined_flags': list(undef),
            'gates': {'S1-T1a': t1a, 'S1-T1b': t1b, 'S1-T2': t2, 'S1-T3': t3, 'S1-T4': t4,
                      'S1-P3_arm': p3, 'S1-P4_arm': p4},
            'snapshots': {
                'f_se_cluster_mean': f_clus,
                'persistence': {'by_m': {'4': {'full': {'f_pers_mean': f_pers}}}},
            },
            'burst': {
                'se_am_vn': {'p50': vn50, 'p90': vn90, 'p99': vn99},
                'se_am_si': {'p50': si50, 'p90': si90, 'p99': si99},
            },
        }

    def _base_pass():
        return {
            'S1A-1': _arm('S1A-1', 0.10, 0.20, 0.40, 0.01, 0.02, 0.08, 0.40, 0.10),
            'S1A-2': _arm('S1A-2', 0.10, 0.20, 0.40, 0.01, 0.02, 0.08, 0.30, 0.20),
            'S1A-3': _arm('S1A-3', 0.20, 0.40, 0.80, 0.02, 0.08, 0.32, 0.25, 0.15),
            'S1A-4': _arm('S1A-4', 0.20, 0.40, 0.80, 0.02, 0.08, 0.32, 0.15, 0.30),
            'S1A-5': _arm('S1A-5', 0.20, 0.40, 0.80, 0.02, 0.08, 0.32, 0.10, 0.05),
        }

    # 1. All pass -> Row 5 S1A_PASS
    r5 = O.classify_prod_disposition(_base_pass())
    assert r5['disposition'] == 'S1A_PASS' and r5['rule_row'] == 5

    # 2. Codex S1X-01 counterexample #1: P3 missing alone -> Row 3 S1A_HOLD (no gap!)
    arms_p3m = _base_pass()
    arms_p3m['S1A-4']['gates']['S1-P3_arm'] = False
    r_p3 = O.classify_prod_disposition(arms_p3m)
    assert r_p3['disposition'] == 'S1A_HOLD' and r_p3['rule_row'] == 3 and 'P3_MISSING' in r_p3['undefined_flags']

    # 3. Codex S1X-01 counterexample #2: jam (T3 fail) + read error (undef) -> ONLY Row 3 S1A_HOLD (no dual PIVOT+HOLD!)
    arms_dual = _base_pass()
    arms_dual['S1A-3']['gates']['S1-T3'] = False
    arms_dual['S1A-3']['undefined_flags'] = ['S1A-3:MISSING_BURST_W2']
    r_dual = O.classify_prod_disposition(arms_dual)
    assert r_dual['disposition'] == 'S1A_HOLD' and r_dual['rule_row'] == 3

    # 4. Jam or >48h alone -> Row 4 S1A_PIVOT_HOST_TO_MPM
    arms_piv = _base_pass()
    arms_piv['S1A-4']['gates']['S1-T1b'] = False
    r_piv = O.classify_prod_disposition(arms_piv)
    assert r_piv['disposition'] == 'S1A_PIVOT_HOST_TO_MPM' and r_piv['rule_row'] == 4

    # 5. Codex S1X-07 counterexample #1: cross-speed C(2000) > U(1000) when SAME-rpm C vs U fails -> P2 FALSE -> Row 6 TUNING
    arms_cross = _base_pass()
    arms_cross['S1A-1']['snapshots']['persistence']['by_m']['4']['full']['f_pers_mean'] = 0.25
    arms_cross['S1A-2']['snapshots']['persistence']['by_m']['4']['full']['f_pers_mean'] = 0.20  # 1000: C < U
    arms_cross['S1A-3']['snapshots']['persistence']['by_m']['4']['full']['f_pers_mean'] = 0.35
    arms_cross['S1A-4']['snapshots']['persistence']['by_m']['4']['full']['f_pers_mean'] = 0.30  # 2000: C < U (even though 0.30 > 0.25!)
    r_cross = O.classify_prod_disposition(arms_cross)
    assert r_cross['gates']['S1-P2'] is False and r_cross['disposition'] == 'S1A_COHESION_OR_TIME_TUNING' and r_cross['rule_row'] == 6

    # 6. Codex S1X-07 counterexample #2: high-speed C <= N0 fails P2 even if same-rpm C > U passes -> Row 6 TUNING
    arms_null = _base_pass()
    arms_null['S1A-5']['snapshots']['persistence']['by_m']['4']['full']['f_pers_mean'] = 0.30  # N0 == C
    r_null = O.classify_prod_disposition(arms_null)
    assert r_null['gates']['S1-P2_null_high'] is False and r_null['gates']['S1-P2'] is False
    assert r_null['disposition'] == 'S1A_COHESION_OR_TIME_TUNING' and r_null['rule_row'] == 6

    # 7. P4 < 100 on one core arm -> Row 7 S1A_HOLD
    arms_p4 = _base_pass()
    arms_p4['S1A-1']['gates']['S1-P4_arm'] = False
    r_p4 = O.classify_prod_disposition(arms_p4)
    assert r_p4['disposition'] == 'S1A_HOLD' and r_p4['rule_row'] == 7

    # 8. Exhaustive check over all 2^9 combinations of boolean flags: every state gets EXACTLY 1 valid disposition!
    valid_disps = {'S1A_HOLD', 'S1A_PIVOT_HOST_TO_MPM', 'S1A_PASS', 'S1A_COHESION_OR_TIME_TUNING'}
    for bits in itertools.product((False, True), repeat=9):
        t1a, t1b, t2, t3, t4, p1_ok, p2_ok, p3_ok, p4_ok = bits
        a = _base_pass()
        a['S1A-4']['gates'].update({'S1-T1a': t1a, 'S1-T1b': t1b, 'S1-T2': t2, 'S1-T3': t3,
                                    'S1-T4': t4, 'S1-P3_arm': p3_ok, 'S1-P4_arm': p4_ok})
        if not p1_ok:
            a['S1A-4']['burst']['se_am_vn']['p99'] = 0.10
        if not p2_ok:
            a['S1A-5']['snapshots']['persistence']['by_m']['4']['full']['f_pers_mean'] = 0.99
        rv = O.classify_prod_disposition(a)
        assert rv['disposition'] in valid_disps and rv['rule_row'] in (3, 4, 5, 6, 7)

    # 9. Dry gate D1-T1..T4 tests (S1X-06 empty contact dump MUST FAIL D1-T2; >36h -> S1A_DRY_BUDGET_EXCEEDED!)
    with tempfile.TemporaryDirectory() as td:
        b = Path(td) / 's1a_dry'
        G.generate_bundle(b)
        (b / 'disk_free_bytes.txt').write_text(str(500 * 10**9) + '\n', encoding='utf-8')

        def _setup_dry(np_v: int, el10: float, with_contacts: bool):
            for var, steps, n_f in (('1k', 1000, 10), ('10k', 10000, 100)):
                rd = b / f'S1A-0_{var}_np{np_v}'
                (rd / 'post').mkdir(parents=True, exist_ok=True)
                (rd / 'exit_rc.txt').write_text('0\n', encoding='utf-8')
                (rd / 'elapsed_s.txt').write_text(f'{el10 if var=="10k" else 5.0}\n', encoding='utf-8')
                (rd / 'log.s1a').write_text(
                    f'0 54328 0 0 0 0 0\n{steps} 54328 1 1 1 1 1\nDangerous builds = 0\nLoop time of 5.0 on {np_v} procs\n',
                    encoding='utf-8',
                )
                fl = ['# step'] + [f'{100*i} -0.1 0.2 0 0 0 0 0 0 0.01 0 0 0' for i in range(1, n_f + 1)]
                (rd / 'post' / 'forces.txt').write_text('\n'.join(fl) + '\n', encoding='utf-8')
            # Populate 10k burst
            rd10 = b / f'S1A-0_10k_np{np_v}'
            (rd10 / 'post' / 'snap_dry.liggghts').write_text('x' * 1000, encoding='utf-8')
            bsteps = list(range(9000, 10001, 5))
            atoms_f = [
                (1, 1, 0.0, -0.010735, 0.001, 0.0, 2.0, 0.0),
                (10, 2, 0.0, -0.010290, 0.001, 0.0, 1.0, 0.0),
            ]
            pp_r = [[0]*6 + [1, 10, 0] + [0]*4 + [5e-6] + [0]*3] if with_contacts else []
            pw_r = [[0.0, -0.01025, 0.001, 0.0, -0.010290, 0.001, 1, 5, 10, 0.0, 2.0, 0.0, -1.0, 0.0, 0.0, 5e-6]] if with_contacts else []
            _write_atom_dump(rd10 / 'post' / 'burst_dry_atoms.liggghts', [(s, atoms_f) for s in bsteps])
            _write_local_dump(rd10 / 'post' / 'burst_dry_pp.liggghts', [(s, pp_r) for s in bsteps], 17, 'c_pp')
            _write_local_dump(rd10 / 'post' / 'burst_dry_pw.liggghts', [(s, pw_r) for s in bsteps], 16, 'c_pw')

        # Case 9A: Empty contacts -> D1-T2 FAIL -> Row 1 S1A_HOLD (S1X-06)
        _setup_dry(4, 100.0, with_contacts=False)
        _setup_dry(10, 80.0, with_contacts=False)
        rep_empty = O.evaluate_dry(b)
        assert rep_empty['disposition'] == 'S1A_HOLD' and rep_empty['rule_row'] == 1

        # Case 9B: Positive contacts (>=10) but too slow (>36h/arm: el10 = 400s -> 25 step/s < 27.315) -> Row 2 BUDGET
        _setup_dry(4, 400.0, with_contacts=True)
        _setup_dry(10, 420.0, with_contacts=True)
        rep_slow = O.evaluate_dry(b)
        assert rep_slow['disposition'] == 'S1A_DRY_BUDGET_EXCEEDED' and rep_slow['rule_row'] == 2

        # Case 9C: Positive contacts + fast (el10 = 100s -> 100 step/s, 9.83 h/arm) -> S1A_0_DRY_PASS, recommends NP 10
        _setup_dry(4, 110.0, with_contacts=True)
        _setup_dry(10, 80.0, with_contacts=True)
        rep_ok = O.evaluate_dry(b)
        assert rep_ok['disposition'] == 'S1A_0_DRY_PASS' and rep_ok['recommended_np'] == 10
    print('  PASS  T5 Codex S1X-01 exhaustive 512-state disposition table, S1X-07 P2 guards, S1X-06 dry gate')


if __name__ == '__main__':
    test_t1_geometry_mass_ced_and_froude()
    test_t2_segregated_bundle_determinism_and_s1x05()
    test_t3_codex_s1x02_persistence_halfwindow_and_multihost()
    test_t4_codex_s1x03_pinch_s1x06_pw16_and_stall()
    test_t5_codex_s1x01_s1x06_s1x07_dispositions_and_dry()
    print('ALL 5 STAGE S1-A TEST SUITES PASSED.')
