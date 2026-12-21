"""Verify recorded outcomes from this archive. Python 3.10+ standard library."""
import hashlib,json,sys
from pathlib import Path
r=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]
def load(path):return json.loads((r/(path+'.json')).read_text(encoding='utf8'))
s=load('A/gu_stage')['results']
assert len(s)==24 and all(not x['collection_push_attempts'] and x['collection_remote_unchanged'] for x in s.values())
assert all(not s[x]['collection_rc'] and not s[x]['last_push_rc'] and not s[x]['rejected'] and s[x]['folder_digest_preserved'] for x in ('normal','normal110','normal_r1','ifs','mixed_direct','all_direct'))
assert all(s[x]['collection_rc'] for x in ('find_fail','find_err0','find_zero','find_dup','find_short0','before_one'))
assert [s[x]['rejected'] for x in ('after_one','after_one0')]==[1,4]
assert s['view_moved']['displayed_version']!=s['view_moved']['uploaded_version']
assert s['compare_moved']['last_push_rc'] and not s['moved_input']['parent_retains_111_seal']
assert not s['current_different_origin']['parent_includes_original_base']
assert s['count_fail']['reports_zero_receipts']
j=load('T/judge')
assert len(j)==30 and all(v['collect_origin_unchanged'] for v in j.values())
for phase in ('collect','judge'):
 negatives=[v for k,v in j.items() if k.startswith(phase+'_')]
 assert len(negatives)==8 and all(v['pair_blocked_at_'+phase] for v in negatives)
assert j['matching_card']['synth_gate'] and j['gate_miss']['synth_gate'] is False
assert j['moved_sha']['content_match'] and not j['moved_sha']['tip_pair_match'] and j['moved_sha']['pair_blocked_at_judge']
assert not j['stale_head']['tip_pair_match'] and j['stale_head']['judge_reached']
assert j['partial_raw']['judge_reached'] and j['partial_raw']['n_raw_rows']<j['partial_raw']['n_raw_files']
h=load('T/history')
assert len(h)==40 and all(x['submit_history_pass']==x['collect_history_pass'] for x in h.values())
assert {k for k,v in h.items() if v['submit_history_pass']}=={'caller_ifs','caller_errexit_pipefail','other_failure_padded_rc','stop_2'}
f=load('F/format_check')['cases']
assert len(f)==16
for k in ('mail_autolink','mail_autolink_user'):
 assert not any(f[k][v] for v in ('theta_rc','stage2_rc','stage2_count','theta_printed','stage2_view','theta_view'))
 assert f['mail_plain'+('_user' if k.endswith('user') else '')]['stage2_rc']==1
assert not f['markup_201']['stage2_view_has_marker'] and f['markup_201']['theta_view_has_marker']
assert f['escaped_title']['stage2_printed']==f['escaped_title']['theta_printed']==[3]
for side,cases in load('J/endtoend').items():
 for n,case in cases.items():assert case['text_in_remote'] and case['line1_listed']==(n=='control')
p=load('J/remote')
for cases in p.values():
 for k in ('normal','normal_cas','rewind','deleted'):assert not cases[k]['rc'] and cases[k]['same_collection_tree']
 for k in ('wrong_digest','outside','advance','rewind_cas','deleted_cas'):assert cases[k]['rc'] and cases[k]['ref_kept']
g=load('J/generator')
for k in ('adjacent_hash_char','export_after'):assert not g['bash_assignment_matches'][k] and g['generator'][k].startswith('accepted')
v=load('J/versions')
assert v['same_pin_fields'] and v['byte_identical_after_write'] and not v['temp_check'] and v['judge_inputs_equal']==19
assert len(load('J/blocks'))==11
lc=load('J/listing')
assert not lc['core_flines_only']['different_flines_files']
print(json.dumps(dict(stage2=len(s),theta_judge=len(j),theta_history_pairs=len(h),format=len(f),push_cases=sum(map(len,p.values())),generator=len(g['generator']),gt_corpus=lc['gt_files'],source_sha_checks=load('J/versions')['same_pin_fields'],six_handoff_checks=True),indent=2))
