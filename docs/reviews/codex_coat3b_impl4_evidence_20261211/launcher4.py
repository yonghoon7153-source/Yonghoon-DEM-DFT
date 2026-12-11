"""Isolated Linux E2E from the pinned repo root. Never invokes a production solver or a scheduler."""
import sys,os,hashlib,tempfile,subprocess,json,tarfile,shutil,re,time
from pathlib import Path
root=Path.cwd()
blockdir=root/'docs/reviews/coating_stage3b0_run_20261210'
block=blockdir/'s3b0_block.txt'
maker=root/'scripts/make_coating_stage3b0_block.py'
result={}
def executable(p,lines):
    p.write_text('#!/bin/bash\nset -eu\n'+lines+'\n')
    p.chmod(0o700)
def run(cmd,env,cwd=None):
    proc=subprocess.run(list(map(str,cmd)),env=env,cwd=cwd,capture_output=True,text=True,timeout=150)
    return proc.returncode,proc.stdout
with tempfile.TemporaryDirectory(prefix='isolated_c3b_') as t:
    home=Path(t)
    runpath=home/'coating_stage3b0_run_20261210'
    code=runpath/'code'
    stage=runpath/'out'
    bindir=home/'mock'
    bindir.mkdir()
    env=dict(HOME=t,USER='test',PATH=str(bindir)+':/usr/bin:/bin',PYTHONDONTWRITEBYTECODE='1',
             RUN_MODE='local',HOST_ROLE='cpu_workstation',PY_VENV=str(bindir/'py'),
             REAL_INTERPRETER=sys.executable,LC_ALL='C.UTF-8',OPENBLAS_NUM_THREADS='1')
    executable(bindir/'py',r'''
if [[ "$1" = "-c" ]]; then
    if [[ "$2" == *'subprocess.Popen'* ]]; then
        echo local_stub >> "$HOME/dispatch"
        echo 99999999
        exit 0
    fi
    exec "$REAL_INTERPRETER" "$@"
fi
if [[ "$2" = "--check-3b0" || "$2" = "--dry-bench" ]]; then
    exec "$REAL_INTERPRETER" "$@"
fi
exit 91''')
    executable(bindir/'ps','if [[ "$Q" == noproc ]]; then exit 23; fi; echo dummy')
    executable(bindir/'free','echo "Mem: 96 5 70 0 21 80"')
    executable(bindir/'sinfo','if [[ "$Q" == noinfo ]]; then exit 23; fi; echo "cpu|up|2-00:00:00|1|idle|0/60/0/60"')
    executable(bindir/'squeue',r'''
if [[ "$Q" = broken ]]; then exit 23; fi
if [[ "$Q" = brokenquota && "$*" == *"%q %C"* ]]; then exit 23; fi
if [[ "$*" == *"%q %C"* ]]; then
  case "$Q" in
    empty) : ;;
    absent) echo "cpu-60" ;;
    extra) echo "cpu-60 5 extra" ;;
    *) echo "cpu-60 $Q" ;;
  esac
fi
if [[ "$*" = *" -n "* && "$Q" = duplicate ]]; then echo "test"; fi
exit 0''')
    executable(bindir/'sbatch',r'''
[[ "$1" = "--parsable" ]]
bash -n "$2"
echo fake_submission >> "$HOME/dispatch"
echo 10000000''')
    env["Q"]="0"
    for n in ('sbatch','squeue','sinfo','ps','free'):
        assert Path(shutil.which(n,path=env["PATH"]))==bindir/n
    result["block_md5"]=hashlib.md5(block.read_bytes()).hexdigest()
    result["bang"]=block.read_bytes().count(b'!')
    result["generator_check"]=run([sys.executable,maker,'--check'],env)[0]
    tg=home/'code.tgz'
    result["pack_rc"]=run([sys.executable,maker,'--make-code-tgz',tg],env)[0]
    with tarfile.open(tg) as tf:
        mem=tf.getmembers()
        result["neutral_code_headers"]=sum((m.uid,m.gid,m.uname,m.gname,m.mtime)==(0,0,"root","root",1765324800) for m in mem)
        result["code_archive_alias_in_member_contents"]=sum(any(word in tf.extractfile(m).read().lower() for word in (b'hi'+b't2',b'i'+b'bb',b'k'+b'gy',b'ga'+b'bia')) for m in mem)
        assert len(mem)==18 and all(m.isfile() and not Path(m.name).is_absolute() and '..' not in Path(m.name).parts and tf.extractfile(m).read()==(root/m.name).read_bytes() for m in mem)
        tf.extractall(code,filter='data')
    result["n_files"]=len(mem)
    script=runpath/'s3b0_run.sh'
    flags=['--confirm-first-author-go','--confirm-dft-notified']
    sys.path.insert(0,str(root/'scripts'))
    import coating_mpm_stage3b as m
    import test_coating_mpm_stage3b as f
    for mode,role in [('local','cpu_workstation'),('slurm','cpu_cluster')]:
        env.update(RUN_MODE=mode,HOST_ROLE=role)
        def sh(*a,**kw):
            return run(['bash',script,*a],{**env,**kw})
        r=result[mode]={}
        rc,s=run(['bash',block],env)
        r['block_rc']=rc
        r['script_matches']=script.read_bytes()==(blockdir/script.name).read_bytes()
        r['check_rc']=sh('check')[0]
        r['bash_n']=run(['bash','-n',script],env)[0]
        r['refusal_rc']=[sh('start',*x)[0] for x in [[],flags[:1],flags[1:]]]
        r['invalid_role_check']=sh('check',HOST_ROLE='unknown_role')[0]
        r['mock_start_without_dry_receipt_rc']=sh('start',*flags)[0]
        r['dispatch_stub_calls']=(home/'dispatch').read_text().splitlines().count('local_stub' if mode=='local' else 'fake_submission')
        if mode=='slurm':
            r['job_syntax']=run(['bash','-n',runpath/'s3b0_slurm.sbatch'],env)[0]
            r['quota54_plus7_rc']=sh('start',*flags,Q='54')[0]
            r['quota53_plus7_rc']=sh('check',Q='53')[0]
            r['duplicate_name_rc']=sh('check',Q='duplicate')[0]
            r['queue_query_failure_rc']=sh('check',Q='broken')[0]
            r['query_failure_start_rc']=sh('start',*flags,Q='broken')[0]
            r['quota_only_failure_rc']=sh('start',*flags,Q='brokenquota')[0]
            r['info_failure_rc']=sh('start',*flags,Q='noinfo')[0]
            r['bad_quota_text_rc']=sh('check',Q='missing')[0]
            r['submit_count_after_nonzero_errors']=(home/'dispatch').read_text().splitlines().count('fake_submission')
            r['malformed_quota_start_rc']=sh('start',*flags,Q='missing')[0]
            r['submit_count_after_malformed_text']=(home/'dispatch').read_text().splitlines().count('fake_submission')
            def dispatched(): return (home/'dispatch').read_text().splitlines().count('fake_submission')
            r['quota_matrix']={}
            for token in ['missing','NaN','-1','3.5','absent','extra','empty','53','54','broken','brokenquota']:
                old=dispatched()
                c=sh('check',Q=token)[0]
                s=sh('start',*flags,Q=token)[0]
                r['quota_matrix'][token]=[c,s,dispatched()-old]
        if mode=='local':
            r['ps_failure_rc']=sh('start',*flags,Q='noproc')[0]
            rc,s=sh('dry-bench')
            r['dry_rc']=rc
            if rc==0: r['dry']=json.loads(s.split('=== Running')[-1].split('\n',1)[1])
        stage.mkdir(exist_ok=True)
        ids=json.loads(run([sys.executable,code/'scripts/coating_mpm_stage3b.py','--check-3b0'],env)[1])['arm_ids']
        recs=f._make_synthetic_3b0_results()
        assert set(ids)==set(recs)
        summ=m.evaluate_stage3b0_suite(recs)
        assert summ['verdict']=='3B0_PASS'
        def save(d,sm):
            for n,item in d.items():
                (stage/n).mkdir(exist_ok=True)
                (stage/n/'arm_receipt.json').write_text(json.dumps(item,allow_nan=False))
            (stage/'stage3b0_summary.json').write_text(json.dumps(sm,allow_nan=False))
        save(recs,summ)
        def inspect(name='stage3b0_receipt.tgz'):
            with tarfile.open(runpath/name) as tf, tempfile.TemporaryDirectory(dir=t) as o:
                tf.extractall(o,filter='data')
                e=json.loads((Path(o)/'env_host.json').read_text())
                lst=(Path(o)/'SHA256SUMS.txt').read_text()
                return {'class':e.get('bundle_class'),'verdict':e.get('recomputed_verdict'),'environment_matches':e['host_role']==role and e['run_mode']==mode,'cpu_counts_positive':e['nproc_count']>0 and e['os_cpu_count']>0,
                    'receipt_count':len(list(Path(o).glob('*/arm_receipt.json'))),'self_listed':'SHA256SUMS.txt' in lst,'checks':len(lst.splitlines()),
                    'check_rc':run(['sha256sum','-c','--quiet','SHA256SUMS.txt'],env,cwd=o)[0],
                    'neutral_return_headers':sum(m.isfile() and m.uid==0 and m.gid==0 and m.uname in ('','root') and m.gname in ('','root') for m in tf.getmembers()),'total_files':sum(m.isfile() for m in tf.getmembers()),
                    'alias_hits':sum(any(word in tf.extractfile(m).read().lower() for word in (b'hi'+b't2',b'i'+b'bb',b'k'+b'gy',b'ga'+b'bia')) for m in tf.getmembers() if m.isfile()),
                    'consistent_identity_count':sum(json.loads(p.read_bytes()).get("arm_id")==p.parent.name for p in Path(o).glob('*/arm_receipt.json'))}
        r['mock_bundle_rc']=sh('bundle')[0]
        r['bundle']=inspect()
        r['bad_role_bundle_rc']=sh('bundle',HOST_ROLE='unregistered_role')[0]
        if r['bad_role_bundle_rc']==0:r['bad_role_was_copied']=not inspect()['environment_matches']
        (stage/ids[0]).rename(stage/'other')
        r['wrong_dir_bundle_rc']=sh('bundle')[0]
        if r['wrong_dir_bundle_rc']==0:r['wrong_dir_bundle']=inspect()
        (stage/'other').rename(stage/ids[0])
        badp=stage/ids[0]/'arm_receipt.json'
        temp=badp.read_bytes()
        badp.write_text(json.dumps({'arm_id':ids[1],'synthetic':True}))
        r['bad_id_rc']=sh('bundle')[0]
        r['bad_id_no_venv_rc']=sh('bundle',PY_VENV='')[0]
        if r['bad_id_no_venv_rc']==0:r['bad_id_no_venv_bundle']=inspect()
        badp.write_bytes(temp)
        r['empty_python_rc']=sh('bundle',PY_VENV='')[0]
        r['bad_python_rc']=sh('bundle',PY_VENV=str(bindir/'no_interpreter'))[0]
        raw=json.loads(temp)
        raw['steps_done']=1
        badp.write_text(json.dumps(raw))
        r['truncated_rc']=sh('bundle')[0]
        r['partial_rc']=sh('bundle-partial')[0]
        r['partial']=inspect('stage3b0_partial_receipt.tgz')
        badp.write_bytes(temp)
        orig=recs[ids[0]]['I_pinch']
        recs[ids[0]]['I_pinch']=orig*2.5
        ev=m.evaluate_stage3b0_suite(recs)
        r['mutated_verdict']=ev['verdict']
        assert ev['verdict']=='3B0_HOLD' and ev['gates']['G3B0-L']
        save(recs,summ)
        r['false_pass_rc']=sh('bundle')[0]
        save(recs,ev)
        r['valid_hold_bundle_rc']=sh('bundle')[0]
        if r['valid_hold_bundle_rc']==0:r['valid_hold']=inspect()
        recs[ids[0]]['I_pinch']=orig
        save(recs,dict(summ,verdict='3B0_HOLD'))
        r['false_hold_rc']=sh('bundle')[0]
        import copy
        r['postcheck']={}
        for key in ('exit_minus_0.2dt','exit_minus_1dt','numeric_text_v','contradictory_gates','contradictory_flag'):
            items=copy.deepcopy(recs)
            sm=copy.deepcopy(summ)
            arm=items['S3B0_C36_MU50_DT36_S202']
            ex=arm['exited_disks']['6']
            if key.startswith('exit_minus_'):
                ex['exit_time']-=(.2 if '0.2' in key else 1.)*m.build_stage3b_phases(arm['dt_eff'])[-1][2]
            if key=='numeric_text_v':ex['com_v'][0]=str(ex['com_v'][0])
            if key=='contradictory_gates':sm['gates']['G3B0-L']=False
            if key=='contradictory_flag':sm['physics_result']=True
            save(items,sm)
            code_rc=sh('bundle')[0]
            test=r['postcheck'][key]={'rc':code_rc,'evaluator':m.evaluate_stage3b0_suite(items)['verdict']}
            if not code_rc:
                scan=inspect()
                test.update(archive_class=scan['class'],archive_recomputed=scan['verdict'],all_hashes_ok=scan['check_rc']==0)
                with tarfile.open(runpath/'stage3b0_receipt.tgz') as tfile:
                    packaged=json.loads(tfile.extractfile('./stage3b0_summary.json').read())
                    test.update(gate_L=packaged['gates']['G3B0-L'],physics_result_in_synthetic_summary=packaged['physics_result'])
        
        save(recs,summ)
        r['event_transport']={}
        for event in ('exit','separation'):
            for case in ('minus020','minus0249','string_time','string_step','string_v','overflow_time','overflow_step','overflow_v','fp_neg','fp_pos'):
                items=copy.deepcopy(recs)
                rr=items['S3B0_C36_MU50_DT36_S202']
                ent=rr['exited_disks']['6'] if event=='exit' else rr['per_disk_separation'][0]
                kt,ks,kv=event+'_time',event+'_step','com_v' if event=='exit' else 'separation_com_v'
                period=m.build_stage3b_phases(rr['dt_eff'])[-1 if event=='exit' else -2][2]
                if case.startswith('minus'):ent[kt]-=(.2 if case=='minus020' else .249)*period
                elif case.startswith('fp_'):ent[kt]+=(-1. if case=='fp_neg' else 1.)*2.e-11
                else:
                    conv=str if case.startswith('string') else lambda x:10**310
                    if case.endswith('_v'):ent[kv][0]=conv(ent[kv][0])
                    elif case.endswith('_time'):ent[kt]=conv(ent[kt])
                    else:ent[ks]=conv(ent[ks])
                save(items,summ)
                rc,log=sh('bundle')
                r['event_transport'][event+'_'+case]=[rc,m.evaluate_stage3b0_suite(items)['verdict']]
                assert rc==(0 if case.startswith('fp_') else 2),(event,case,rc,log[-120:])
        # After real tar creation, change one member, rebuild hashes, then repackage.
        save(recs,summ)
        executable(bindir/'tar',r'''
/usr/bin/tar "$@"
if [[ "$1" = "--owner=0" && "$4" = "-czf" && -n "$INJECT" ]]; then
   tmp=$(mktemp -d "$HOME/alter.XXXXXX")
   /usr/bin/tar -xzf "$5" -C "$tmp"
   (cd "$tmp"
    "$REAL_INTERPRETER" -c 'import json,sys,pathlib
p=pathlib.Path("stage3b0_summary.json")
d=json.loads(p.read_bytes())
if sys.argv[1]=="scope": d["physics_result"]=True
else: d["gates"]["G3B0-L"]=False
p.write_text(json.dumps(d))' "$INJECT"
    sha256sum */arm_receipt.json env_host.json stage3b0_summary.json > SHA256SUMS.txt
    sha256sum -c --quiet SHA256SUMS.txt)
   /usr/bin/tar --owner=0 --group=0 --numeric-owner -czf "$5" -C "$tmp" .
   echo ok > "$HOME/fired"
fi''')
        r['post_archive']={}
        for case in ('scope','gate'):
            marker=home/'fired'
            marker.unlink(missing_ok=True)
            rc,msg=sh('bundle',INJECT=case)
            row={'rc':rc,'injected_and_hashes_valid':marker.exists(),'post_content_bad':'post-archive verification failed' in msg and 'content=BAD' in msg,
                 'tar_absent':not (runpath/'stage3b0_receipt.tgz').exists()}
            r['post_archive'][case]=row
            assert rc==2 and all(row.values()), (row,msg[-140:])
        (bindir/'tar').unlink()
        save(recs,summ)
    result['production_calls']=0
print(json.dumps(result,ensure_ascii=True,indent=2,sort_keys=True))

