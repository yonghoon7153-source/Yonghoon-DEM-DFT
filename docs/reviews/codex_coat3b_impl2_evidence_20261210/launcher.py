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
if [[ "$*" == *"%q %C"* ]]; then echo "cpu-60 $Q"; fi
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
        if mode=='local':
            r['ps_failure_rc']=sh('start',*flags,Q='noproc')[0]
            rc,s=sh('dry-bench')
            r['dry_rc']=rc
            if rc==0: r['dry']=json.loads(s.split('=== Running')[-1].split('\n',1)[1])
        stage.mkdir(exist_ok=True)
        ids=json.loads(run([sys.executable,code/'scripts/coating_mpm_stage3b.py','--check-3b0'],env)[1])['arm_ids']
        for n in ids:
            (stage/n).mkdir(exist_ok=True)
            (stage/n/'arm_receipt.json').write_text(json.dumps({'arm_id':n,'synthetic':True}))
        (stage/'stage3b0_summary.json').write_text('{"mock":true}')
        def inspect():
            with tarfile.open(runpath/'stage3b0_receipt.tgz') as tf, tempfile.TemporaryDirectory(dir=t) as o:
                tf.extractall(o,filter='data')
                e=json.loads((Path(o)/'env_host.json').read_text())
                lst=(Path(o)/'SHA256SUMS.txt').read_text()
                return {'environment_matches':e['host_role']==role and e['run_mode']==mode,'cpu_counts_positive':e['nproc_count']>0 and e['os_cpu_count']>0,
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
        # Active summary + registered path but damaged receipt. Does bundle validate content?
        badp.write_text(json.dumps({'arm_id':ids[0],'status':'COMPLETE','steps_done':1}))
        r['truncated_arm_in_id_only_handoff_rc']=sh('bundle')[0]
        badp.write_bytes(temp)
    result['production_calls']=0
print(json.dumps(result,ensure_ascii=True,indent=2,sort_keys=True))

