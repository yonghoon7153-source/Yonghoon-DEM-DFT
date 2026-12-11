"""Cross-check the recorded observations. Run in the evidence directory."""
import json, hashlib
from pathlib import Path
def get(k):return json.loads(Path(k+'.json').read_bytes())
a=get('intake')
assert a['zip_entries']==659 and a['listed_checks']==658 and a['matching_trees']==a['patch_ids']==101 and a['matching_files']==555
h=get('history')
assert h['prefix_match']==97 and len(h['review_patch_ids'])==21 and all(a['stack_to_source_and_patch_id'][int(k)-1][2]==v for k,v in h['review_patch_ids'].items())
f=get('f1_replay')
assert f['matched']==f['n']==61 and sum(r['cache_skip'] for r in f['rows'])==13 and f['max_clock_error']<2e-11
l=get('launcher4')
assert l['block_md5']=='a102367f45fb54b727fed4a92ce48788' and l['neutral_code_headers']==l['n_files']==18
assert not any(l[k] for k in ['code_archive_alias_in_member_contents','generator_check','pack_rc','production_calls','bang'])
for mode in ('local','slurm'):
    r=l[mode]
    assert r['script_matches'] and not any(r[k] for k in ['block_rc','bash_n','check_rc','mock_bundle_rc','valid_hold_bundle_rc','partial_rc'])
    assert r['refusal_rc']==[2]*3
    assert all(r[k]==2 for k in ['truncated_rc','false_pass_rc','false_hold_rc','empty_python_rc','bad_role_bundle_rc','wrong_dir_bundle_rc'])
    assert len(r['event_transport'])==20
    for key,row in r['event_transport'].items():assert row==([0,'3B0_PASS'] if '_fp_' in key else [2,'3B0_HOLD'])
    assert len(r['postcheck'])==5 and all(v['rc']==2 for v in r['postcheck'].values())
    assert len(r['post_archive'])==2 and all(v['rc']==2 and all(v.values()) for v in r['post_archive'].values())
    for k in ('bundle','valid_hold','partial'):
        u=r[k]
        assert u['class']==('partial_or_unverified' if k=='partial' else 'verified_complete')
        assert u['verdict']==('3B0_PASS' if k=='bundle' else '3B0_HOLD')
        assert u['neutral_return_headers']==u['total_files']==10 and u['receipt_count']==u['consistent_identity_count']==7
        assert u['alias_hits']==u['check_rc']==0 and u['checks']==9 and u['self_listed'] is False
assert len(l['slurm']['quota_matrix'])==11
for name,row in l['slurm']['quota_matrix'].items():assert row==([0,0,1] if name in ('empty','53') else [2,2,0])
q=get('gate4_controls')
assert q['publication_holds']==11 and not q['prior_pass_retained'] and q['raw_cases']==3 and len(q['residual_controls'])==9
o=get('opening4')
v=[o[k] for k in ('1','2','4')]
assert [r['steps'] for r in v]==[900,1800,3600]
assert sum(r['n_shared'] for r in v)==6297 and all(r['max_abs_next_force_discrepancy']==0 for r in v)
assert all(abs(r['work_reported']/r['work_trap']-1)<1e-12 for r in v)
assert all(o[k]['work_reported']==0 and o[k]['rel_error_reported']==1 for k in ('disabled','muted'))
assert [round(r['signed_pct_trap'],6) for r in v]==[.009958,.002787,-.000080]
assert [round(r['five_terms_sum_pct'],6) for r in v]==[.092826,.137935,.088513]
assert all(abs(r['five_terms_sum_pct']+r['signed_pct_v22_left'])<1e-10 for r in v)
n=get('normal2')
assert all(n[mu]['cases']==455 and n[mu]['all_gap_cases_with_impulse']==n[mu]['local_gt5']==0 for mu in ('mu0','mu50'))
assert get('holes2')['block']['pass'] and get('tail_step')['deadband']['reported_min']==-1e-15
ex=get('exit_probe')
assert ex['release_all']['status']=='COMPLETE_ALL_EXITED' and ex['adhesive_exit_injected']['events'][0]['energy_coh_abs_error']==0
assert all(ex[ph]['n_unobserved']==7 for ph in ['PINCH','DWELL'])
k=get('locks4')
assert len(k['locked'])==10 and len(k['unchanged'])==9 and k['compat']['byte_equal'] and k['pins_ok']==18
assert k['red_then_green'] and k['before_impl']['rc']==1
t=Path('suite_sanitized.log').read_text(encoding='utf-8')
assert t.count('\ntest_')==93 and 'Ran 94 tests' in t and t.rstrip().endswith('OK')
print(json.dumps(dict(F1_cache_and_gate=61,F1_bundle=40,F2_pre_and_post_mutations=8,F3_stale_pass=0,F4_signed_pct=[r['signed_pct_trap'] for r in v],F4_scalar_minus_vector_pct=[r['pct_scalar_minus_vector_traps_direct'] for r in v],F4_old_ref_minus_left_pct=[r['five_terms_sum_pct'] for r in v],F5_controls=9,F5_raw_cases=3,F6_regressions=94,review_patch_ids=21,production_calls=0),indent=2))