"""Check the independent outputs. Run in the evidence folder after POSIX probes."""
import json,hashlib
from pathlib import Path
def read(k):
    return json.loads(Path(k+'.json').read_bytes())
def check():
    assert read("history")["verified"]==31
    a=read('intake')
    assert (a['listed_checks'],a['zip_entries'],a['patch_ids'],a['matching_trees'],a['matching_files'])==(982,983,140,140,840)
    locks=read('locks')
    assert locks['block_check']=='SYNC_OK' and locks['evaluator_132_136_140_identical'] and locks['prior_136_locks_unchanged']
    assert all(not any(r.values()) for r in locks['hygiene'].values())
    red=read('red'); green=read('green')
    assert red["commit"]==locks["red"] and green["commit"]==locks["green"]
    assert red["ran"]==6 and len(red["failed"])==1 and red["failed"][0].startswith("test_06") and "exclude partial/" in red["assertion_diagnostics"][0]
    assert green['counts']=={'wave1g':20,'wave1g_block':6,'wave1f':13} and green["ran"]==39 and green["rc"]==0
    assert not green['warnings'] and all(t[2]=='ok' for t in green['per_test'])
    old=read('prior_e1'); x=read('f1'); y=read('f2'); z=read('prior_e2'); b=read('prior_runner_replay')
    assert len(b['d4_shape'])==9 and len(b['c8_verdict_check'])==11 and len(b['d3_six_arms'])==8
    assert all(o["bundle_rc"]==(0 if k.endswith("_intact") else 2) for k,o in b["d3_six_arms"].items())
    assert all((o['rc'],o['mock_submissions'])==((0,1) if n=='go' else (2,0)) for k in ('d4_shape','c8_verdict_check') for n,o in b[k].items())
    assert b['t7_controls']['paste_md5_equal'] and b['t7_controls']['bash_n_generated']==2
    assert len(b["nominal_producer_argv_matches"])==6 and all(b["nominal_producer_argv_matches"].values()) and all(b['hygiene_refusals'].values())
    assert x['d3_producer_digest']==old['d3_producer_digest']==b['d3_producer_digest']
    assert len(x['d3_producer_digest'])==3 and all((o['initial_batch_rc'],o['done'],o['strict_bundle_rc'],o['resume_calls'])==(1,0,2,3) for o in x['d3_producer_digest'].values())
    assert len(x['six_damage'])==14 and old['six_damage']==x['six_damage']
    assert all(o['rc']==2 and o['present']==[] for o in x['six_damage'].values())
    u=x['single_change']; after=u['after_resume']; part=u['partial_after_resume']
    assert u['before_resume']['rc']==2 and u['resume_rc']==0 and u['producer_calls']==1 and u['restored'] and u['disk_quarantine_byte_match']
    assert after==u['strict_after_partial'] and after['rc']==0 and after['kind']=='verified_complete'
    assert all(after[k]==v for k,v in old['single_change']['after_resume'].items())
    assert after['partial_in_tar']==after['partial_in_sums']==u['strict_tainted_byte_match_count']==0
    assert after['extra_receipts']==after['tainted_paths']==[] and after['verified_json_count']==after['n_json_receipts']==6
    assert part["partial_in_tar"]==part["partial_in_sums"]==2 and len(part['tainted_paths'])==1 and u['partial_tainted_receipt_byte_match']
    assert part["kind"]=="partial_incomplete" and part["rc"]==0
    assert all(q['all_member_hashes_ok'] and q['neutral_ownership'] for q in (part,after))
    fields=read('f1_fields')
    assert fields.pop('nested')==dict(unverified_injected=8, strict_tar_and_sums_added=0)
    assert len(fields)==4 and all(r==dict(resealed_bundle_rc=2,verify_done_retry_calls=1,verify_outputs_rc=1,clean_restored=True) for r in fields.values())
    assert y['required']==z['required'] and len(z['adjacent'])==7
    assert all(o==y['adjacent'][k] for k,o in z['adjacent'].items())
    assert [len(y[k]) for k in ('required','adjacent','scope_types')]==[32,8,12]
    assert all(o==dict(rc=2,mock_submissions=0) for k in ('required','adjacent','scope_types') for o in y[k].values())
    assert y['control']==z['control']=={"go":dict(rc=0,mock_submissions=1)}
    print("F1 F2 F3 verified")
if __name__=='__main__':
    check()
