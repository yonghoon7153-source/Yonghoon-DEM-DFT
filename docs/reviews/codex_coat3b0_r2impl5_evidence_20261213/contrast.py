"""Read flat JSON results from F1-F4. Arguments: prior tree root, folder with replay outputs."""
from pathlib import Path
import sys,hashlib,json
tree=Path(sys.argv[1]).resolve()
here=Path(sys.argv[2])
prior=tree/'docs/reviews/codex_coat3b0_r2impl4_evidence_20261213'
def read(n,folder=here):return json.loads((folder/(n+'.json')).read_bytes())
def by(n,folder=here):return {o['case']:o for o in read(n,folder)['cases']}
def check(ok,cond):assert ok,cond
ident=read('identity')['replay_script_hashes']
for n,meta in read('replay_f1').items():
    assert meta['script_sha']==ident[n] and meta['rc']==meta['stderr_bytes']==0
    assert hashlib.sha256((here/(n+'.json')).read_bytes()).hexdigest()==meta['json_sha']
for n,meta in read('block_e3').items():
    assert meta['sha256']==ident[n] and meta['rc']==0
    assert (here/(n+'.json')).read_bytes()==(prior/(n+'.json')).read_bytes()
good='3B0_R2_PASS'
hold='3B0_R2_HOLD'
rows=[]
for old,now in zip(read('bands',prior)['cases'],read('bands')['cases'],strict=True):
    assert old['normal']==now['normal']
    a=now['normal']
    assert a['cached'] and a['verdict']==a['env_verdict']==hold and a['neutral'] and a['manifest_exact'] and a['sha256sum_rc']==a['bundle_rc']==0
    b=now['mutated']
    assert not b['cached'] and not b['consistent'] and b['child_calls']==0 and b['verdict']==hold
    assert not b['gates']['G3B0-R2-L'] and not b['archive_present'] and b['bundle_rc']==2
    rows.append(['up',now['peak'],old['mutated']['verdict'],b['verdict'],b['cli'],b['bundle_rc']])
assert rows[1][2]==good
assert read('bounds')['controls_verified']==42 and read('bounds')['above_rejected']==126
for old,now in zip(read('bound_export',prior),read('bound_export'),strict=True):
    assert old['windows']==now['windows']
    x,y,z=now['archive_tests']
    assert [x['verdict'],y['verdict'],z['verdict']]==[good,hold,hold]
    assert x['published'] and y['published'] and x['rc']==y['rc']==0
    assert not z['published'] and z['rc']==2 and not z['gates']['G3B0-R2-L']
    name='lower_only_W_'+str(now['k'])
    assert by('bounds',prior)[name]['verdict']==good and old['archive_tests'][-1]['rc']==0
    v=by('bounds')[name]
    assert v['verdict']==hold and not v['cached'] and v['child_stub_entries']==0
    rows.append(['down',now['k'],good,hold,None,z['rc']])
for old,now in zip(read('pinch_lower',prior),read('pinch_lower'),strict=True):
    assert old['true_windows']==now['true_windows'] and old['altered']['eval_verdict']==good
    m=now['altered']
    assert not m['cache_reused'] and not m['child_stub_calls'] and not m['valid'] and m['eval_verdict']==hold
    rows.append(['middle',now['k'],good,hold,None,None])
assert len(rows)==6
assert [v['cached'] for v in read('dwell')['cases']]==[True,True,True,True,False,True,False]
assert all(v['verified'] for v in read('window')['cases']) and len(read('window')['cases'])==3
assert sum(sum(x['all_rejected'].values()) for x in read('sparse')['summary_mutations'])==508
for k,v in by('sparse').items():
    assert v['valid']==v['cache_reused']==v['consistent']==(k in ('constant','one_pulse','zero_dwell_hold'))
    assert v['child_stub_calls']==int(k=='constant')
cb=by('current_block')
assert all(v['passed'] for v in cb.values())
assert [v['passed'] for v in read('current_block')['groups'].values()]==[55,12,1]
ms=[k for k,r in cb.items() if r['group']=='marker']
assert len(ms)==5
assert all(cb[k]['rc']==2 and not (cb[k]['sbatch_mock'] or cb[k]['spawn_mock']) for k in ms)
assert {k for k in ms if by('current_block',prior)[k]['sbatch_mock']}=={'marker_interior_space','marker_interior_lf'}
for v in read('marker_bytes')['cases']:
    permit=v['case'].endswith('_4f4b0a')
    assert v['rc']==(0 if permit else 2) and v['sbatch_mock']+v['spawn_mock']==int(permit)
assert read('marker_bytes')['matched']==20
assert cb['SYNC_OK']['embedded_md5']=='6983d65a5343dbab38db7287605a16f6' and cb['pin_list']['matched']==21
for k in ['hygiene_sh','hygiene_txt']:
    assert all(cb[k][j]==0 for j in ['CR','BOM','TAB','body_bang','official_alias_regex','ip_user_path'])
assert all(a['rc']==2 and a['source_unchanged'] and a['saved_unchanged'] and not a['success_label'] for a in read('rollback')['cases'] if 'saved_unchanged' in a)
assert sum('saved_unchanged' in a for a in read('rollback')['cases'])==16
for n,ver in [('normal_pass',good),('normal_hold',hold)]:
    x=by('block_plus')[n]
    assert x['rc']==0 and x['neutral'] and x['manifest_exact'] and x['manifest_rows']==9 and x['files']==10 and x['env_verdict']==x['summary_verdict']==ver
assert read('edges')['checks']==154
red=read('regress')['red']
assert red['rc']==1 and len(red['failed'])==1 and 'RI-02 upward bypass not rejected' in red['exceptions'][0]
for key,n in [('new',11),('legacy',94)]:
    r=read('regress')[key]
    assert r['rc']==r['warnings']==r['skipped']==0 and r['ran']==n
assert read('intake')['matching_trees']==167 and read('history')['verified']==39
assert read('locks')['part_A_byte_identity']==11 and read('locks')['shared_records']==3
out=dict(header=['direction','peak_or_k','prior_verdict','current_verdict','eval_cli_rc_if_reported','bundle_rc_if_tested'],rows=rows,marker_cases=ms,block_replay_unchanged=['link','export_check','rollback','block_plus'],regression=105,warning_count=0)
(here/'contrast.json').write_bytes((json.dumps(out,indent=2)+'\n').encode())
print(rows)
