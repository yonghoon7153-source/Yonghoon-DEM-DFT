"""Independent paired integrity probes. Run: python -B adj_gate.py INPUT_TREE > adj_gate.json"""
import contextlib, copy, io, json, math, sys, tempfile
from pathlib import Path
from unittest.mock import patch

root = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(root / 'scripts'))
import test_coating_mpm_stage3b_r2 as tests

r = tests.r2
aid = 'S3B0R2_C36_MU50_DT36_S202'
spec = next(s for s in r.build_stage3b0_r2_specs() if s['arm_id'] == aid)
P, H = '3B0_R2_PASS', '3B0_R2_HOLD'
L, NEG, C = 'G3B0-R2-L', 'G3B0-R2-NEG', 'G3B0-R2-C'
suite = tests._make_valid_3b0_r2_suite()
dt = (1.0 / 3339)
denom = dt * 0.04 * 0.06 * 3.0
assert dt == r.build_stage3b_r2_phases(spec['dt_eff'])[1][2]
assert r.cm.D_SE == .06 and r.cm.SIGMA_Y == .04
base_ev = r.evaluate_stage3b0_r2_suite(suite)
assert base_ev['verdict'] == P
rows = []


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, allow_nan=False), encoding='utf-8')


def check_prereq(folder, summary):
    write(folder / 'stage3b0_r2_summary.json', summary)
    write(folder / 'stage3b1_r2_summary.json', {'verdict': '3B1_R2_PASS'})
    with patch.object(r, '_run_one_3b_r2_worker', side_effect=RuntimeError('blocked_mock')) as mock:
        rc = r.main(['--run-3b1-r2', '--out', str(folder), '--base-3b0-r2-dir', str(folder),
                     '--allow-no-git', '--workers', '1'])
    report = json.loads((folder / 'stage3b1_r2_summary.json').read_bytes())
    return dict(mock_worker_entry_count=mock.call_count, final_rc=rc, reason=report.get('reason'))


def probe_arm(case, key, value, note, *, no_dwell=False):
    rec = copy.deepcopy(suite[aid])
    if no_dwell:
        rec['blade_projection_diag']['DWELL'].update(n_jbn_positive=0, max_jbn=0.0)
        rec['P_dwell'] = 0.0
    if key:
        obj = rec
        parts = key.split('.')
        for p in parts[:-1]:
            obj = obj[p]
        if value is None:
            del obj[parts[-1]]
        else:
            obj[parts[-1]] = value
    write(folder / aid / 'arm_receipt.json', rec)
    result = r._verify_arm_spec_and_ledger_r2(rec, spec, require_tcoh_20=False)
    with patch.object(r.cm, 'load_engine', side_effect=RuntimeError('blocked_mock')) as mock:
        try:
            r._run_one_3b_r2_worker((spec, str(folder)))
        except RuntimeError as exc:
            assert str(exc) == 'blocked_mock'
    ev = r.evaluate_stage3b0_r2_suite({**suite, aid: rec})
    rc = r.main(['--run-3b0-r2', '--evaluate-only', '--out', str(folder), '--allow-no-git'])
    pub = json.loads((folder / 'stage3b0_r2_summary.json').read_bytes())
    assert ev['verdict'] == pub['verdict']
    summary_ok = r.verify_stage3b0_r2_summary_consistency(pub, ev)['pass']
    detail = rec['blade_projection_diag']['DWELL']
    rows.append(dict(case=case, note=note, change=[key, value], P_dwell=rec['P_dwell'],
                     DWELL=detail, P_dwell_upper_bound=detail['max_jbn'] / denom,
                     receipt_valid=result['pass'], reused_cache=mock.call_count == 0,
                     published=pub['verdict'], cli_rc=rc, summary_accepted=summary_ok,
                     prereq=check_prereq(folder, pub)))


def probe_report(case, section, key, field, value):
    summary = copy.deepcopy(base_ev)
    target = summary['details'][section]
    if key is not None:
        for part in key.split('.'):
            target = target[part]
    prior = target[field]
    if value is None:
        del target[field]
    else:
        target[field] = value
    check = r.verify_stage3b0_r2_summary_consistency(summary, base_ev)
    rows.append(dict(case=case, section=section, key=key, field=field, correct=prior,
                     altered=value, summary_accepted=check['pass'], prereq=check_prereq(folder, summary)))


with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()), \
        contextlib.redirect_stderr(io.StringIO()), \
        patch.object(r, 'run_stage3b_r2_cluster_arm', side_effect=AssertionError) as solver:
    folder = Path(tmp)
    for name, rec in suite.items():
        write(folder / name / 'arm_receipt.json', rec)
    probe_arm('positive', '', None, 'unchanged official synthetic control')
    probe_arm('tail_negative_control', 'tail_window_steps', 1, 'must fail')
    probe_arm('dwell_zero', '', None, 'consistent zero DWELL -> scientific HOLD', no_dwell=True)
    probe_arm('dwell_zero_then_nonzero', 'P_dwell', .49,
              'same record with no positive impulses yet nonzero pressure', no_dwell=True)
    probe_arm('dwell_bounded_positive', 'blade_projection_diag.DWELL.max_jbn', 1.1e-6, 'bound contains .49')
    probe_arm('dwell_bounded_impossible', 'blade_projection_diag.DWELL.max_jbn', 1e-6,
              'single edit. upper bound is below .49')
    probe_arm('tail_cohesion', 'per_disk_tail_active_coh_max', [1]+[0]*6,
              'W=0 and SEPARATED but active cohesion contradicts frozen classifier')
    probe_arm('n_unobserved_missing', 'n_unobserved', None, 'absence versus explicit zero')
    probe_arm('fraction', 'ke_over_e_tot_release_start', .99, 'differs from KE_cluster / E_tot_cluster')
    probe_arm('Lambda', 'Lambda_theta', .1, 'W=0 but nonzero cluster Lambda')
    write(folder / aid / 'arm_receipt.json', suite[aid])
    probe_report('controlled_required', C, 'dt36_pair.P_dwell', 'pass', False)
    probe_report('summary_half_window', C, 'nonzero_pinch_per_arm.' + aid, 'P_bar_W_half', 0.)
    probe_report('summary_dwell', C, 'nonzero_pinch_per_arm.' + aid, 'P_dwell', 0.)
    probe_report('summary_neg', NEG, aid, 'n_attached', 7)
    probe_report('summary_ledger', L, aid, 'pass', False)
    assert solver.call_count == 0
    assert r.s3b.classify_disk_3cat(False, [0.], [1]) == 'ATTACHED'

gc = {}
for triple in ([84., 95., 100.], [.095, .096, .1], [95., 99., 100.]):
    actual = [r._eval_gc1_scale_invariant(*[math.ldexp(x, k) for x in triple])['pass']
              for k in range(-990, 991, 15)]
    assert len(set(actual)) == 1
    gc[str(triple)] = dict(power_of_two_tests=len(actual), passed_gate=actual[0])
print(json.dumps(dict(arm_id=aid, mock_only=True, solver_calls=0,
                      prereq_note='Entry counts indicate permission. A mock raises immediately after entry.',
                      force_divisor=denom, ratio=suite[aid]['ke_release_start_cluster'] /
                      suite[aid]['e_tot_release_start_cluster'], cases=rows, scaling=gc), indent=2))
