"""Read only the small synthetic outputs in this archive and verify report counts.
Run python3 -IB J/audit_summary.py [path_to_replayed_results].
This does not touch any live logs or external service."""
from pathlib import Path
import hashlib,json,re,sys
p=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path(__file__).resolve().parents[1]
def read(f):return json.loads((p/(f+'.json')).read_bytes())
a,b,c=read("A/gt_stage2"),read("B/history"),read("C/gt_cases")
out={}
assert len(a['cases'])==45 and len(b)==55 and len(c['samples'])==48
assert len(read('B/void_gen')['generator'])==26
assert len(read('C/focus')['collection'])==30
a_push=[k for k,v in a['cases'].items() if v['actual_input_at_local_origin']]
for k in ['padded_code','padded_code_110','padded_code_r1','padded_v6','normal_qe','normal_iso']:
 assert k in a_push
for k in ['code_label','padded_control','dash_filename','clean_filename','metadata','base_present']:
 assert k not in a_push
out['stage2_cases']=len(a['cases'])
out['stage2_cases_at_local_origin_including_controls']=a_push
assert b['grep_error_done']['collect_history_pass'] and b['grep_error_progress']['collect_history_pass']
assert all(not b[k]['collect_history_pass'] for k in ['void_missing','other_sealed_out_inaccessible','void_changed','other_sidecar_dangling'])
out['history_cases']=len(b)
for k in ['code_pad','reference_quote','reference_list','hidden','hidden_noscript']:
 row=c['samples'][k]
 assert row['mock_push'] and row['extra_in_blob'] and row['rc']==0
out['theta_format_cases']=len(c['samples'])
out['theta_format_full_cases']=sum('mock_push' in v for v in c['samples'].values())
proj=read('C/gt_projection')
assert not proj['new_clean_stops']
out['extra_detected_in_static_projection']=len(proj['new_stops'])
out['theta_gs_cases_pushed']=[k for k,v in read('C/focus')['collection'].items() if v['mock_push']]
assert set(out['theta_gs_cases_pushed'])=={'clean_table','home_clean'}
pf=read('J/proof')
for k,r in [('partial',3),('zero',4),('error',4)]:
 assert pf[k]['pushed'] and pf[k]['rejected']==r and not pf['fix_'+k]['pushed']
out['proof_cases']=len(pf)
j=read('J/judge')
assert j['matching_card']['synth_gate'] and not j['gate_miss']['synth_gate']
assert j['same_id_wrong_sha']['mock_collection_pushed'] and not j['same_id_wrong_sha']['judge_reached']
assert j['registered_elsewhere']['judge_reached'] and not j['registered_elsewhere']['at_push_sha_matches_prereg']
out['judge_cases']=len(j)
v=read('J/versions')
pp=read('J/pins_preflight')
assert v['same_pin_fields_and_judge'] and v['byte_identical_after_write']
assert len(pp['code'])==6 and len(pp['in'])==v['judge_inputs_equal']==19
assert len(pp['input_drift_submit_rc'])==19 and all(pp['input_drift_submit_rc'].values())
assert len(pp['drift_rc'])==6 and all(pp['drift_rc'].values())
assert pp['CODE_SHA']==v['bd8e7d0cf']['code_sha']==v['4a09b2d70']['code_sha']
out['matched_code_inputs']=[len(pp['code']),len(pp['in'])]
out['ordered_code_digest']=pp['CODE_SHA']
assert len(read('blocks'))==9
print(json.dumps(out,ensure_ascii=False,indent=2))
