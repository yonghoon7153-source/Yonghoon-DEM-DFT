"""R3. Run with python -B r3.py REPO. JSON report on stdout. No solver calls."""
import contextlib
import copy
import hashlib
import io
import json
import math
import os
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

sys.dont_write_bytecode = True
root = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(root / 'scripts'))
import coating_mpm_stage3b_r2 as r

b = r.s3b
L, NEG, C = 'G3B0-R2-L', 'G3B0-R2-NEG', 'G3B0-R2-C'
P, H = '3B0_R2_PASS', '3B0_R2_HOLD'
specs = {s['arm_id']: s for s in r.build_stage3b0_r2_specs()}
base = 'S3B0R2_C36_MU50_DT36_S202'
fine = base.replace('DT36', 'DT36H')
mid = base.replace('C36', 'C24')
lo = mid.replace('C24', 'C18')
dt24 = mid.replace('DT36', 'DT24')
dt24h = dt24.replace('DT24', 'DT24H')
seed = base.replace('S202', 'S101')
counts = {
    52660: (27481, 3339, 15162, 6678),
    105319: (54962, 6678, 30324, 13355),
    35107: (18321, 2226, 10108, 4452),
    70213: (36641, 4452, 20216, 8904),
    157978: (82442, 10017, 45486, 20033),
}
phases = ['PINCH', 'DWELL', 'RELEASE', 'HOLD_FREE']
times = [.145 / .017616606585441105, 1., .080 / .017616606585441105, 2.]
m = 3e-14
raw = 'min_am_jn_node_raw'
blade = 'blade_projection_diag'
agg = 'max_registered_identity_rel_residual'
corr = 'L_c_jn_corrected_per_disk'
directions = 'n_distinct_am_dir_dwell_end_per_disk'
pos = 'n_pos_am_nodes_dwell_end_per_disk'
ke = 'ke_apic_release_start_per_disk'
sep = 'per_disk_separation'
ex = 'exited_disks'
rows = []


def check(name, want, got, **context):
    rows.append(dict(test=name, expected=want, observed=got, ok=want == got, **context))


def make(s):
    """Independent fixture with one domain exit and six separated disks."""
    steps = s['planned_steps']
    n = counts[steps]
    t0 = sum(times[:2])
    step = sum(n[:2]) + 2
    t = t0 + times[2] * 2 / n[2]
    ed = dict(disk_id=0, exit_time=t, exit_phase='RELEASE', exit_step=step,
              com_v=[.01, 0], ke_trans_d=1e-7, ke_affine_d=1e-7, ke_apic_d=2e-7,
              u_el_d=1e-7, e_coh_d=0., delta_e_exit_d=3e-7)
    events = [dict(disk_id=0, outcome_category='DOMAIN_EXIT', exit_step=step,
                   exit_phase='RELEASE')]
    for i in range(1, 7):
        events.append(dict(disk_id=i, outcome_category='SEPARATED', separation_step=step,
                          separation_phase='RELEASE', separation_time=t,
                          separation_com_v=[0., .01], separation_ke=1e-7))
    diag = {p: dict(steps=k, n_jbn_positive=1 if i < 2 else 0,
                    max_jbn=1e-5 if i < 2 else 0.) for i, (p, k) in enumerate(zip(phases, n))}
    diag.update(n_hold_free_jbn_pos=0, max_hold_free_jbn=0.)
    ledger = dict(max_w_b=.001, max_Pi=1e-8, sum_pos_subproj=0., cum_D_xfer=0.,
                  cum_D_pl=0., cum_D_coh=0., cum_E_exit=3e-7,
                  max_identity_rel_residual=m, max_registered_identity_rel_residual=m,
                  max_registered_step_identity_rel_residual=m / 2,
                  max_registered_cum_identity_rel_residual=m,
                  d_xfer_sign_ok=True, d_pl_sign_ok=True, d_coh_sign_ok=True)
    w = s['w_ad']
    grid = s['cells'] * 50 // 3
    length = .18 * math.radians(10)
    arr = [.02] + [0.] * 6
    return dict(
        arm_id=s['arm_id'], registration=s['registration'], study_scope=s['study_scope'],
        label=r.LABEL, design_decision_note=r.DESIGN_DECISION_NOTE, posthoc_amendment=True,
        amendment_id='G3B0-R2-C1', physics_result=False, stage3_go=False, three_dimensional_go=False,
        se_se_normal_mode=b.SE_SE_NORMAL_MODE_STAGE3B, y_blade0=.585, y_b_end_r2=.44, y_rel_end_r2=.52,
        status='COMPLETE', pinch_dwell_completed=True, steps_done=steps, sim_time=sum(times),
        tail_window_steps=math.ceil(.20809495321598235 * n[3] / 2), cells=s['cells'], grid=grid,
        h=1 / grid, seed=s['seed'], mu=.5, w_ad=w, w_star=s['w_star'], sigma_c=s['sigma_c'],
        contact_mode='legacy_node', dt_nominal=s['dt_nominal'], dt_eff=s['dt_eff'],
        adhesion=dict(enabled=w > 0, n_sub=s['n_sub'], T_coh_over_dt_eff=s['T_coh_over_dt_eff']),
        min_j_bn=0., min_am_jn_node=0., min_am_jn_node_raw=0., max_abs_y_blade_err_dwell=0.,
        bar_theta_react_total_deg=dict(eps_half=0., eps=0., eps_double=0.),
        n_attached=0, n_separated=6, n_domain_exit=1, n_unobserved=0,
        per_disk_categories=['DOMAIN_EXIT'] + ['SEPARATED'] * 6,
        per_disk_separation=events, exited_disks={'0': ed}, ledger_summary=ledger,
        n_pos_am_nodes_dwell_end_per_disk=[2] + [0] * 6,
        n_distinct_am_dir_dwell_end_per_disk=[2] + [0] * 6,
        L_c_jn_per_disk_raw=arr.copy(), L_c_jn_per_disk=arr.copy(),
        L_c_jn_corrected_per_disk=arr.copy(), L_c_jn_total_raw=.02,
        L_c_jn_total=.02, L_c_jn_corrected_total=.02,
        L_c_theta_total=length, theta_react_dwell_end_deg=dict(eps=10.),
        u_el_release_start_per_disk=[1e-6, 3e-6] + [0.] * 5,
        ke_apic_release_start_per_disk=[1e-8] + [0.] * 6, ke_release_start_sum_consistent=True,
        pinched_disk_ids_dwell_end=[0], n_pinched_dwell_end=1, u_el_total_release_start_cluster=4e-6,
        u_el_pinched_release_start=1e-6, ke_pinched_release_start=1e-8,
        ke_over_e_tot_pinched_release_start=1 / 101, Lambda_jn_pinched_el=w * .02 / 1e-6,
        Lambda_theta_pinched_el=w * length / 1e-6, ke_release_start_cluster=1e-8,
        e_tot_release_start_cluster=4.01e-6, ke_over_e_tot_release_start=1 / 401,
        Lambda_jn=w * .02 / 4.01e-6, Lambda_theta=w * length / 4.01e-6,
        blade_projection_diag=diag, per_disk_tail_am_jn_max=[0.] * 7,
        P_bar_W=100., P_bar_W_half=110., P_bar_W_double=95., P_dwell=100., I_pinch=100.)


good = {aid: make(s) for aid, s in specs.items()}


def verify(rec, spec=specs[base]):
    return r._verify_arm_spec_and_ledger_r2(rec, spec, require_tcoh_20=spec['w_ad'] > 0)


def evaluate(rec, aid=base):
    return r.evaluate_stage3b0_r2_suite({**good, aid: rec})


def mutate(rec, path, val):
    out = copy.deepcopy(rec)
    cursor = out
    keys = path.split('.')
    for k in keys[:-1]:
        cursor = cursor[int(k) if isinstance(cursor, list) else k]
    k = int(keys[-1]) if isinstance(cursor, list) else keys[-1]
    if val is ...:
        del cursor[k]
    else:
        cursor[k] = val
    return out


def tests():
    check('lock pins', (True, []), r._verify_locked_upstream_hashes())
    prov = r.collect_stage3b_r2_provenance(allow_no_git=True)
    for key, size in [('pinned_7_sources', 7), ('code_hashes', 10), ('stage3b_r2_code_hashes', 11)]:
        stored = prov[key]
        check(key, size, sum(hashlib.sha256((root / k).read_bytes()).hexdigest() == v
                             for k, v in stored.items()))
    check('baseline', P, r.evaluate_stage3b0_r2_suite(good)['verdict'])
    for name, value, expected in [('minus', m - 8e-16, False), ('plus', m + 8e-16, False),
                                  ('near', m * (1 + 1e-13), True), ('far', m * (1 + 2e-12), False)]:
        rec = mutate(good[base], 'ledger_summary.' + agg, value)
        gl = b._verify_finite_gl(rec['ledger_summary'])
        result = verify(rec)
        check('B02 ' + name, [expected, True], [result['pass'], result['gate_GL'] == gl])
    cond = r.build_stage3b1_r2_specs(include_cond_w1e4=True)[-1]
    for spec in [specs[k] for k in (base, fine, dt24, dt24h)] + [cond]:
        n = counts[spec['planned_steps']]
        rec = make(spec)
        check(str(sum(n)) + ' phases', list(n), [p[1] for p in r.build_stage3b_r2_phases(spec['dt_eff'])])
        for i in (2, 3):
            for j in (1, n[i]):
                step = sum(n[:i]) + j
                t = sum(times[:i]) + times[i] * j / n[i]
                rec[ex]['0'].update(exit_phase=phases[i], exit_step=step, exit_time=t)
                rec[sep][0].update(exit_phase=phases[i], exit_step=step)
                rec[sep][1].update(separation_phase=phases[i], separation_step=step, separation_time=t)
                name = f"{sum(n)} {phases[i]} {j}"
                check(name, True, verify(rec, spec)['pass'])
                for k in [ex + '.0.exit_time', sep + '.1.separation_time']:
                    bad = mutate(rec, k, t - .20 * times[i] / n[i])
                    check(name + ' shift ' + k, False, verify(bad, spec)['pass'])
    original = b.build_stage3b0_specs()
    folder = root / 'docs/data/coating_stage3b0_20261213'
    sealed = {s['arm_id']: r._load_json_strict(folder / s['arm_id'] / 'arm_receipt.json')
              for s in original}
    renamed = {k.replace('S3B0_', 'S3B0R2_'): v for k, v in sealed.items()}
    for k, v in [('sealed ids', sealed), ('sealed remap', renamed)]:
        check(k, H, r.evaluate_stage3b0_r2_suite(v)['verdict'])
    for s in original:
        aid = s['arm_id'].replace('S3B0_', 'S3B0R2_')
        check('v2.3 to r2 ' + aid, False, verify(renamed[aid], specs[aid])['pass'])
        back = b._verify_arm_spec_and_ledger(good[aid], s, require_tcoh_20=False)
        check('r2 to v2.3 ' + aid, False, back['pass'])
    check('null', False, verify(None)['pass'])
    check('null suite', H, evaluate(None)['verdict'])
    for path, val in [
        ('steps_done', 34656), ('sim_time', 10.3794), ('status', []), ('physics_result', True),
        ('per_disk_separation.1.separation_com_v.1', '0'), ('exited_disks.0.com_v.0', '0'),
        ('per_disk_separation.1.separation_com_v.0', 10**400), ('exited_disks.0.com_v.0', 10**400),
        ('per_disk_separation.0.exit_step', 1), ('exited_disks.0.exit_phase', 'DWELL'),
        ('ledger_summary.cum_E_exit', 0.), ('ledger_summary.sum_pos_subproj', 1e-300),
        ('L_c_jn_per_disk_raw.0', .03), ('L_c_jn_total_raw', .05),
        (corr + '.0', 0.), (corr + '.1', 1e-18), ('L_c_jn_corrected_total', .04),
        (directions + '.0', 3), ('pinched_disk_ids_dwell_end', [1]), ('n_pinched_dwell_end', 2),
        ('u_el_pinched_release_start', 4e-6), ('u_el_total_release_start_cluster', 1e-6),
        ('ke_pinched_release_start', 0), ('ke_over_e_tot_pinched_release_start', 0),
        ('Lambda_jn_pinched_el', 1.), ('Lambda_theta_pinched_el', 1.),
        (blade + '.n_hold_free_jbn_pos', 1), (blade + '.HOLD_FREE.max_jbn', 1.),
        (blade + '.HOLD_FREE', ...), (raw, -1e-17),
    ]:
        bad = mutate(good[base], path, val)
        result = verify(bad)
        check('reject ' + path + ' ' + type(val).__name__, [False, H],
              [result['pass'], evaluate(bad)['verdict']], errors=result['errors'])

    for field in ('P_bar_W', 'P_dwell'):
        for label, n, expected in [('5pct', 95., P), ('5.0001pct', 94.9999, H)]:
            for aid in [base, dt24]:
                suite = copy.deepcopy(good)
                for k in ([lo, mid, base] if aid == base else [dt24]):
                    suite[k][field] = n
                ev = r.evaluate_stage3b0_r2_suite(suite)
                check('pair ' + aid + field + label, expected, ev['verdict'])
            suite = copy.deepcopy(good)
            suite[lo][field], suite[mid][field] = 84., n
            check('grid ' + field + label, expected, r.evaluate_stage3b0_r2_suite(suite)['verdict'])
    for scale, triple in [('ordinary', [.095, .096, .1]), ('tiny', [9.5e-33, 9.6e-33, 1e-32])]:
        # Same GC-1 ratios at both scales. The DT36H comparison is exactly equal.
        suite = copy.deepcopy(good)
        for k, v in zip([lo, mid, base, fine], triple + [triple[-1]]):
            suite[k]['P_dwell'] = v
        ev = r.evaluate_stage3b0_r2_suite(suite)
        grid = ev['details'][C]['grid_18_24_36']['P_dwell']
        ratio = abs((triple[1] - triple[0]) / (triple[2] - triple[1]))
        check('GC-1 ratio ' + scale, [H, False, False, False],
              [ev['verdict'], ev['gates'][C], grid['sat_ok'], grid['ord_ok']],
              ratio_recomputed=ratio, grid=grid)
    for aid, rec in good.items():
        for field in ['P_bar_W_half', 'P_bar_W', 'P_bar_W_double', 'P_dwell',
                      'L_c_jn_corrected_total', 'n_pinched_dwell_end']:
            for v in [0, -1, float('nan')]:
                ev = evaluate(mutate(rec, field, v), aid)
                check(f'{aid} {field} {v}', [H, False], [ev['verdict'], ev['gates'][C]])
        for v in [-1, float('nan'), 130.]:
            ev = evaluate(mutate(rec, 'I_pinch', v), aid)
            check(f'{aid} I_pinch {v}', P if v == 130. else H, ev['verdict'])
    for aid, key in [(fine, 'dt36_pair'), (dt24h, 'dt24_pair'), (base, 'grid_18_24_36')]:
        ev = evaluate(mutate(good[aid], 'I_pinch', 0.), aid)
        diag = ev['details'][C]['I_pinch_collapse_diag'][key]
        check('zero denominator ' + key, [P, None, 'ZERO_DENOMINATOR'],
              [ev['verdict'], diag['rel_diff'], diag['reason']])
    for aid in [base, seed]:
        for field in ['per_disk_tail_am_jn_max.0', 'bar_theta_react_total_deg.eps']:
            ev = evaluate(mutate(good[aid], field, 1e-100), aid)
            check(aid + ' ' + field, [H, False], [ev['verdict'], ev['gates'][NEG]])


def put(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value) if not isinstance(value, str) else value, encoding='utf-8')


class CacheMiss(Exception):
    pass


def cached(folder, value):
    dest = folder / base / 'arm_receipt.json'
    put(dest, value)
    with patch.object(r.cm, 'load_engine', side_effect=CacheMiss):
        try:
            return r._run_one_3b_r2_worker((specs[base], str(folder)))[0] == base
        except CacheMiss:
            return False


def publish(folder, stage=0, run=False, prior=None):
    summary = folder / f'stage3b{stage}_r2_summary.json'
    put(summary, prior or dict(verdict=f'3B{stage}_R2_PASS'))
    cli = [f'--run-3b{stage}-r2', '--workers', '1', '--out', str(folder), '--allow-no-git']
    if stage:
        cli.extend(['--base-3b0-r2-dir', str(folder)])
    if not run:
        cli.append('--evaluate-only')
    atomic = []
    original = Path.replace

    def observe(src, dst):
        if dst == summary:
            atomic.append(src.parent == dst.parent and r._load_json_strict(dst).get('verdict')
                          == f'3B{stage}_R2_PASS' and r._load_json_strict(src).get('verdict')
                          == f'3B{stage}_R2_HOLD')
        return original(src, dst)

    with patch.object(Path, 'replace', observe):
        try:
            code = r.main(cli)
        except Exception as e:
            code = type(e).__name__
    out = r._load_json_strict(summary)
    return [code, out.get('verdict'), out.get('reason'), atomic == [True]]


def io_tests(folder):
    for aid, val in good.items():
        put(folder / aid / 'arm_receipt.json', val)
    source = good[base]
    dest = folder / base / 'arm_receipt.json'
    duplicate = json.dumps(source).replace('"max_Pi":', '"max_Pi":0.0,"max_Pi":')
    check('cache good', True, cached(folder, source))
    for name, value in [('duplicate', duplicate), ('truncated', '{'), ('null', None),
                        ('bad status', dict(source, status=[])), ('wrong arm', good[seed]),
                        ('broken aggregate', mutate(source, 'ledger_summary.' + agg, m + 8e-16))]:
        check('cache ' + name, False, cached(folder, value))
        rc, verdict, _, atomic = publish(folder)
        check('evaluate ' + name, [H, True], [verdict, atomic], rc=rc)
    put(dest, source)
    check('valid CLI', [0, P, None, False], publish(folder))
    for stage in [0, 1]:
        verdict = f'3B{stage}_R2_HOLD'
        with patch.object(r, '_verify_locked_upstream_hashes', return_value=(False, ['synthetic'])):
            check('lock mismatch ' + str(stage), [2, verdict, 'LOCKED_UPSTREAM_SHA256_MISMATCH', True],
                  publish(folder, stage))
    with patch.object(r, 'collect_stage3b_r2_provenance', side_effect=RuntimeError):
        check('exception', [2, H, 'EVALUATION_EXCEPTION:RuntimeError', True], publish(folder))
    with patch.object(r, '_run_one_3b_r2_worker', side_effect=RuntimeError) as worker:
        outcome = publish(folder, 1, run=True)
        check('published exception HOLD with otherwise valid receipts blocks launch',
              0, worker.call_count, outcome=outcome)
        worker.reset_mock()
        put(dest, dict(source, P_bar_W=0.))
        check('recomputed HOLD blocks launch',
              [2, '3B1_R2_HOLD', 'PREREQ_3B0_R2_HOLD', True], publish(folder, 1, run=True))
        check('no worker on recomputed HOLD', 0, worker.call_count)
    put(dest, source)
    read = Path.read_bytes

    def fault(p):
        if p == root / 'scripts/coating_mpm_stage3b.py':
            raise PermissionError
        return read(p)

    with patch.object(Path, 'read_bytes', fault):
        code, verdict, reason, atomic = publish(folder)
        check('pin read failure', [2, H, True], [code, verdict, atomic], reason=reason)
    with patch.object(r, 'evaluate_stage3b0_r2_suite', side_effect=OverflowError):
        check('evaluator exception', [2, H, 'EVALUATION_EXCEPTION:OverflowError', True], publish(folder))
    with patch.object(r, '_run_one_3b_r2_worker', side_effect=RuntimeError):
        check('worker exception', [2, H, 'EVALUATION_EXCEPTION:RuntimeError', True], publish(folder, run=True))
    for path, val in [
        (raw, ...), ('grid', 300), ('tail_window_steps', 1), ('max_abs_y_blade_err_dwell', .1),
        (blade + '.PINCH', ...), (blade + '.HOLD_FREE.steps', -1),
        (blade + '.DWELL.n_jbn_positive', -2), (blade + '.HOLD_FREE.max_jbn', 1e-16),
        ('ke_release_start_sum_consistent', False), (ke + '.1', 1.),
        ('L_c_jn_per_disk_raw.0', .02 + 5e-13), (pos + '.1', 1),
        ('Lambda_jn_pinched_el', -5e-13), ('Lambda_theta_pinched_el', 5e-13),
        ('theta_react_dwell_end_deg.eps', 0.),
    ]:
        rec = mutate(source, path, val)
        ev = evaluate(rec)
        hit = cached(folder, rec)
        rc, verdict, _, _ = publish(folder)
        check('integrity ' + path, [False, False, H, H],
              [verify(rec)['pass'], hit, ev['verdict'], verdict],
              gates=ev['gates'], rc=rc, change='delete' if val is ... else val)
    for name, record in [('negative w_ad', dict(source, w_ad=-.001)),
                         ('finite sum overflow', dict(source, L_c_jn_per_disk_raw=[1e308] * 7))]:
        try:
            outcome = evaluate(record)['verdict']
        except Exception as error:
            outcome = type(error).__name__
        put(dest, record)
        check('direct rejection ' + name, H, outcome, cli=publish(folder))
    put(dest, source)
    summary = evaluate(source)
    summary['arm_statuses'] = {k: v['status'] for k, v in good.items()}
    for path, val in [('physics_result', True), ('gates.' + C, False),
                      ('arm_statuses.' + base, 'COMPLETE_ALL_EXITED'),
                      ('details.' + C + '.I_pinch_collapse_diag', ...)]:
        bad = mutate(summary, path, val)
        check('summary ' + path, False, r.verify_stage3b0_r2_summary_consistency(bad, evaluate(source))['pass'])


with tempfile.TemporaryDirectory() as td, contextlib.redirect_stdout(io.StringIO()), \
        contextlib.redirect_stderr(io.StringIO()), patch.dict(os.environ), \
        patch.object(b, '_run_multifield_7disk_core', side_effect=AssertionError) as engine, \
        patch.object(r, 'run_stage3b_r2_cluster_arm', side_effect=AssertionError) as runner:
    tests()
    io_tests(Path(td))
    check('core and runner invocations', [0, 0], [engine.call_count, runner.call_count])

failed = [x['test'] for x in rows if not x['ok']]
report = dict(section='R3', total=len(rows), matched=len(rows) - len(failed),
              differences=len(failed), unexpected=failed, cases=rows)
print(json.dumps(report, indent=2, allow_nan=False))
