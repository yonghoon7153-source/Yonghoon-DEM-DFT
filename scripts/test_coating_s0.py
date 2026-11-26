#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Unit & synthetic counterexample test suite for Stage S0 generator and observer.

Verifies D1-D7 + R1-R4 + all Codex S0X-01..07 findings using Python 3 stdlib only.
"""
from __future__ import annotations

import json
import math
import tempfile
from pathlib import Path

import make_coating_s0_decks as G
import observe_coating_s0 as O


def _write_fake_atom_dump(path: Path, frames):
    lines = []
    for step, rows in frames:
        lines.extend([
            'ITEM: TIMESTEP', str(step),
            'ITEM: NUMBER OF ATOMS', str(len(rows)),
            'ITEM: BOX BOUNDS ff ff pp',
            f'{-G.BOX_XY} {G.BOX_XY}', f'{-G.BOX_XY} {G.BOX_XY}', f'0.0 {G.L_Z}',
            'ITEM: ATOMS id x y z vx vy vz omegax omegay omegaz',
        ])
        for r in rows:
            lines.append(' '.join(str(x) for x in r))
    path.write_text('\n'.join(lines) + '\n', encoding='utf-8', newline='\n')


def _write_fake_local_dump(path: Path, frames, ncols: int, prefix: str):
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


def test_geometry_and_codex_s0x05_s0x07():
    sg = G.scraper_geometry()
    assert abs(sg['centerline_penetration_m'] * 1e3 - 1.324372) < 1e-5
    assert abs(sg['centerline_inner_clearance_m'] * 1e3 - 5.42835) < 1e-4
    assert abs(sg['closest_corner_inner_clearance_m'] * 1e3 - 5.22957) < 1e-4
    assert abs(sg['max_corner_radius_m'] * 1e3 - 12.64221) < 1e-4
    assert abs(sg['outer_protrusion_beyond_Rc_m'] * 1e3 - 0.14221) < 1e-4
    assert sg['max_abs_xy_m'] < G.BOX_XY
    assert abs(O.V_FREE_M3 * 1e9 - 659.734457) < 1e-4
    print('  PASS  T1 geometry & Codex S0X-05/07 exact scraper/ring bounds')


def test_bundle_generation_and_decks():
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / 's0'
        m1 = G.generate_bundle(out)
        # Re-generate in second dir to confirm 100% byte determinism
        out2 = Path(td) / 's0_b'
        m2 = G.generate_bundle(out2)
        assert m1['common_files'] == m2['common_files']
        assert m1['init_stats']['n_particles'] == 6000
        assert m1['init_stats']['min_pp_center_dist_m'] >= G.D_PARTICLE
        assert m1['init_stats']['min_chamber_surface_gap_m'] >= G.WALL_CLEARANCE
        assert m1['init_stats']['min_inner_surface_gap_m'] >= G.WALL_CLEARANCE
        assert m1['init_stats']['min_scraper_surface_gap_m'] >= G.WALL_CLEARANCE
        assert m1['init_stats']['max_init_speed_m_s'] <= G.INIT_VMAX
        assert all(abs(v) < 1e-15 for v in m1['init_stats']['mean_velocity_m_s'])

        # Check deck invariants (S0-0 dry, S0-2 no scraper, S0-5 Chen-like, processors * * 1)
        d0 = (out / 'S0-0' / 'in.s0').read_text(encoding='utf-8')
        d1 = (out / 'S0-1' / 'in.s0').read_text(encoding='utf-8')
        d2 = (out / 'S0-2' / 'in.s0').read_text(encoding='utf-8')
        d5 = (out / 'S0-5' / 'in.s0').read_text(encoding='utf-8')
        assert 'processors      * * 1' in d1 and 'hard_particles  yes' in d1 and 'boundary        f f p' in d1
        assert 'run 500' in d0 and 'run 250' in d0 and 'burst_dry_atoms.liggghts' in d0
        assert 'Scraper.stl' not in d2 and 'f_Scraper' not in d2 and 'n_meshes 2 meshes Chamber InnerPiece' in d2
        assert '0.85 0.85' in d5 and '0.4 0.5' in d5 and '0 0' in d5
        assert 'dump_modify dmp_eval' in d1 and 'first no' in d1
        assert 'snap_init.liggghts' in d1 and 'burst_w5_atoms.liggghts' in d1
    print('  PASS  T2 deterministic STL, N=6000 zero-overlap init, and 6-arm decks')


def test_codex_s0x03_burst_left_censor_and_z_periodic():
    with tempfile.TemporaryDirectory() as td:
        d = Path(td)
        ba, pp, pw = d / 'ba.dump', d / 'pp.dump', d / 'pw.dump'
        # 3 frames (k=0 seed, k=1 birth across z-periodic wrap, k=2 continued)
        # Pair (1,2) already touching at k=0 -> MUST NOT count as birth!
        # Pair (3,4) newly touching at k=1 across z=0/L_z (z3=0.0001, z4=0.00151 -> dz_mic=-0.00019 -> dist=0.00039, delta=1e-5 m)
        # Wall contact: atom 5 at x=0.01231, y=0 (r=0.01231 -> gap to Chamber 0.00019 -> delta=1e-5 m)
        atoms_k0 = [
            (1, 0.0, -0.0110, 0.0008, 0.0, 0.0, 0.0, 0, 0, 0),
            (2, 0.00039, -0.0110, 0.0008, 0.0, 0.0, 0.0, 0, 0, 0),
            (3, 0.006, 0.006, 0.0001, 0.0, 0.0, -1.0, 0, 0, 0),
            (4, 0.006, 0.00634, 0.00148, 0.0, 0.0, 1.0, 0, 0, 0),
            (5, 0.01220, 0.0, 0.0008, 1.0, 0.0, 0.0, 0, 0, 0),
        ]
        # At k=1: atom 3 at (0.006, 0.006, 0.0001), atom 4 at (0.006, 0.006, 0.00131):
        # dz = 0.00121 -> dz_mic = 0.00121 - 0.0016 = -0.00039 -> dist=0.00039, delta=1e-5 m!
        # n_34 = (0,0,-1); v4 - v3 = (0,0,+2) -> -(v4-v3).n_34 = +2.0 m/s approach!
        atoms_k1 = [
            (1, 0.0, -0.0110, 0.0008, 0.0, 0.0, 0.0, 0, 0, 0),
            (2, 0.00039, -0.0110, 0.0008, 0.0, 0.0, 0.0, 0, 0, 0),
            (3, 0.006, 0.006, 0.0001, 0.0, 0.0, -1.0, 0, 0, 0),
            (4, 0.006, 0.006, 0.00131, 0.0, 0.0, 1.0, 0, 0, 0),
            (5, 0.01231, 0.0, 0.0008, 1.5, 0.0, 0.0, 0, 0, 0),
        ]
        _write_fake_atom_dump(ba, [(500, atoms_k0), (505, atoms_k1), (510, atoms_k1)])
        pp_row_12 = [0]*6 + [1, 2, 0] + [0]*4 + [1e-5] + [0]*3
        pp_row_34 = [0]*6 + [3, 4, 1] + [0]*4 + [1e-5] + [0]*3
        _write_fake_local_dump(pp, [(500, [pp_row_12]), (505, [pp_row_12, pp_row_34]), (510, [pp_row_12, pp_row_34])], 17, 'c_pp')
        # Full 13-col pw (verified on LIGGGHTS-PUBLIC 3d5c00f wallprobe: pos(xc,xp) id(mesh,tri,atom) fn delta)
        pw_row_5_full = [0.0125, 0.0, 0.0008, 0.01231, 0.0, 0.0008, 0, 1, 5, -1.0, 0.0, 0.0, 1e-5]
        _write_fake_local_dump(pw, [(500, []), (505, [pw_row_5_full]), (510, [pw_row_5_full])], 13, 'c_pw')

        res = O.analyze_burst_window(ba, pp, pw, rpm=2000, has_scraper=True, expected_samples=3)
        assert res['births_pp_total'] == 1, f"Expected 1 pp birth (1-2 censored), got {res['births_pp_total']}"
        assert res['births_pw_total'] == 1
        assert res['observed_mesh_ids'] == [0]
        assert res['mesh_id_wall_counts'] == {'0': {'Chamber': 2}}
        assert abs(res['vn_birth_pp']['mean'] - 2.0) < 1e-12
        assert abs(res['vn_birth_pw']['mean'] - 1.5) < 1e-12
        assert res['pp_delta_max_diff_m'] < 1e-12
        assert res['pw_delta_max_diff_m'] < 1e-12
        assert abs(res['delta_d_active_pw_pct']['max'] - 2.5) < 1e-9  # 1e-5 / 4e-4 = 2.5%
        assert res['duration_frames_median'] == 2.0
        assert 2 in res['empty_bins'] and res['nu_pp_zone'][2] is None  # EMPTY_BIN guard

        # Also verify 6-col minimal pw fallback (analytic wall contact reconstruction)
        pw_row_5_min = [0, 1, 5, -1.0, 0.0, 0.0]
        _write_fake_local_dump(pw, [(500, []), (505, [pw_row_5_min]), (510, [pw_row_5_min])], 6, 'c_pw')
        res_min = O.analyze_burst_window(ba, pp, pw, rpm=2000, has_scraper=True, expected_samples=3)
        assert res_min['births_pw_total'] == 1
        assert abs(res_min['vn_birth_pw']['mean'] - 1.5) < 1e-12
        assert abs(res_min['delta_d_active_pw_pct']['max'] - 2.5) < 1e-9
    print('  PASS  T3 Codex S0X-03 burst left-censoring, z-periodic v_n/delta, 13-col & 6-col pw, EMPTY_BIN')


def test_codex_s0x04_symmetric_diff_and_s0x01_dry():
    # Counterexample from Codex gate_examples.py: a=100, b=105.1
    sym, cons = O.symmetric_rel_diff(100.0, 105.1)
    assert sym is not None and cons is not None
    assert cons > 0.05 > sym
    assert O.symmetric_rel_diff(0.0, 0.0) == (None, None)

    # S0-0 dry gate PASS at 1,000 steps (S0X-01)
    with tempfile.TemporaryDirectory() as td:
        b = Path(td) / 's0'
        G.generate_bundle(b)
        for np_v, el in ((4, 5.0), (10, 2.5), (20, 3.0)):
            rdir = b / f'S0-0_np{np_v}'
            (rdir / 'post').mkdir(parents=True)
            (rdir / 'exit_rc.txt').write_text('0\n', encoding='utf-8')
            (rdir / 'elapsed_s.txt').write_text(f'{el}\n', encoding='utf-8')
            (rdir / 'log.s0').write_text('0 6000 0 0 0 0 0\n1000 6000 1 1 1 1 1\nLoop time of 2.5 on 10 procs\n', encoding='utf-8')
            flines = ['# step f'] + [f'{st} -0.1 0.2 0 0 0 0 0 0 0.01 0 0 0' for st in range(100, 1001, 100)]
            (rdir / 'post' / 'forces.txt').write_text('\n'.join(flines) + '\n', encoding='utf-8')
            steps = list(range(500, 751, 5))
            _write_fake_atom_dump(rdir / 'post' / 'burst_dry_atoms.liggghts', [(s, [(1, 0.0, -0.011, 0.0008, 0, 0, 0, 0, 0, 0)]) for s in steps])
            _write_fake_local_dump(rdir / 'post' / 'burst_dry_pp.liggghts', [(s, []) for s in steps], 17, 'c_pp')
            _write_fake_local_dump(rdir / 'post' / 'burst_dry_pw.liggghts', [(s, []) for s in steps], 13, 'c_pw')
        rep = O.evaluate_dry(b)
        assert rep['disposition'] == 'S0_0_DRY_PASS', rep
        assert rep['recommended_np_D7'] == 10
    print('  PASS  T4 Codex S0X-01 dry 1,000-step gate PASS + NP=10 selection + S0X-04 symmetric diff')


def test_codex_s0x02_and_s0x06_dispositions():
    # Verify S0_CONTACT_PARAM_SENSITIVE & P2_UNDEFINED on synthetic prod summary via helper
    with tempfile.TemporaryDirectory() as td:
        b = Path(td) / 's0'
        G.generate_bundle(b)
        # Monkey-patch evaluate_prod_arm cleanly to test all 3 disposition branches without 200-frame dumps
        orig = O.evaluate_prod_arm
        def _mk_arm(aid, fn, ft, I_val, vn_val, er7_val, nu1=100.0, nu4=10.0, p99=0.5):
            return {
                'arm_id': aid,
                'gates': {'T1': True, 'T2': True, 'T3': p99 <= 1.0, 'T4': True, 'deck_sha_match': True},
                'log_health': {},
                'macro': {'F_n_net_mean': fn, 'F_t_net_mean': ft, 'F_n_over_F_t': (fn / ft if ft > 0 else None),
                          'P_m_W_per_kg': 1.0, 'F_n_half1': fn, 'F_n_half2': fn, 'F_n_rel_sym': 0.0, 'F_n_rel_cons': 0.0, 'F_n_arrival_0p6_s': 0.4},
                'snapshots': {'eval_frames_h1': 100, 'eval_frames_h2': 100, 'I_free_mean': I_val, 'I_half1': I_val, 'I_half2': I_val,
                              'I_rel_sym': 0.0, 'I_rel_cons': 0.0, 'I_arrival_0p6_s': 0.4, 'Er_ring7_free_mean': er7_val},
                'burst': {'vn_birth_all': {'mean': vn_val}, 'vn_window_sd': 0.01,
                          'delta_d_active_all_pct': {'p99': p99}, 'delta_r_active_all_pct': {'p99': 2*p99},
                          'duration_frames_median': 3.0, 'empty_bins_any': False,
                          'nu_pp_zone': {1: nu1, 2: 50.0, 3: 90.0, 4: nu4}, 'nu_pp_sys': 50.0, 'nu_pw_sys': 10.0, 'windows': []},
            }
        try:
            # Case A: S0_PASS
            table_pass = {
                'S0-1': _mk_arm('S0-1', 4.0, 2.0, 2.0, 1.5, 3.0),
                'S0-2': _mk_arm('S0-2', 2.0, 1.0, 1.0, 1.0, 1.0),
                'S0-3': _mk_arm('S0-3', 1.0, 0.5, 1.0, 0.8, 1.0),
                'S0-4': _mk_arm('S0-4', 9.0, 4.0, 4.0, 2.5, 5.0),
                'S0-5': _mk_arm('S0-5', 6.0, 2.0, 2.5, 1.6, 3.5),
            }
            O.evaluate_prod_arm = lambda aid, d, m: table_pass[aid]
            rA = O.evaluate_prod(b)
            assert rA['disposition'] == 'S0_PASS', rA
            assert rA['gates']['S0_5_single_arm']['P1_status'] == 'N/A'

            # Case B: S0_CONTACT_PARAM_SENSITIVE (S0-1 ratio <= 1.0 fails P2-iii, but S0-5 single-arm passes P2-iii & P3)
            table_sens = dict(table_pass)
            table_sens['S0-1'] = _mk_arm('S0-1', 1.8, 2.0, 2.0, 1.5, 3.0)
            O.evaluate_prod_arm = lambda aid, d, m: table_sens[aid]
            rB = O.evaluate_prod(b)
            assert rB['disposition'] == 'S0_CONTACT_PARAM_SENSITIVE', rB

            # Case C: P2_UNDEFINED -> S0_HOLD when F_t <= 0 (S0X-06)
            table_undef = dict(table_pass)
            table_undef['S0-1'] = _mk_arm('S0-1', 4.0, -0.5, 2.0, 1.5, 3.0)
            O.evaluate_prod_arm = lambda aid, d, m: table_undef[aid]
            rC = O.evaluate_prod(b)
            assert rC['disposition'] == 'S0_HOLD' and 'P2_UNDEFINED' in rC['undefined_flags'], rC
        finally:
            O.evaluate_prod_arm = orig
    print('  PASS  T5 Codex S0X-02 S0_CONTACT_PARAM_SENSITIVE & S0X-06 P2_UNDEFINED guards')


if __name__ == '__main__':
    test_geometry_and_codex_s0x05_s0x07()
    test_bundle_generation_and_decks()
    test_codex_s0x03_burst_left_censor_and_z_periodic()
    test_codex_s0x04_symmetric_diff_and_s0x01_dry()
    test_codex_s0x02_and_s0x06_dispositions()
    print('ALL 5 STAGE S0 TEST SUITES PASSED.')
