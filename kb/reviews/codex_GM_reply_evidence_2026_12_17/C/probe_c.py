"""Offline GM V1 check, python3 -B probe_c.py PATH_TO_SOURCE. Linux + Git + bash.
Synthetic temporary fixtures. No remote configured. Git fetch/push mocked.
No GPUs or actual predictions."""
from pathlib import Path
import hashlib, json, tempfile, subprocess, os, re, sys, shutil
root=Path(sys.argv[1]).resolve()
doc=(root/'kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md').read_text()
rr='tools/wad/run_gb_theta_uma_kgy.sh'
rn=(root/rr).read_text()
def lines(s,a,b): return '\n'.join(s.splitlines()[a-1:b])+'\n'
def sha(b): return hashlib.sha256(b).hexdigest()
def put(p,s):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(s)
def stub(p,s):
    put(p,'#!/bin/bash\n'+s+'\n')
    p.chmod(0o700)
submit=lines(doc,83,135)
collect=lines(doc,190,326)
retry=lines(doc,187,187).strip()[1:-1]
dst='db/raw/dem_req03_gb_theta_v1_kgy_20260101_000000'
inputs='db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25'
pins={k:re.search('^'+k+'=([0-9a-f]{64})$',collect,re.M).group(1) for k in ['DRV_SHA','RUN_SHA','CK']}
report={'source':'951ee1440','sha256':{k:sha(x.encode()) for k,x in [('doc',doc),('runner',rn),('submit',submit),('collect',collect)]}}
assert report['sha256']['collect'].startswith('88dc318975be9bae')
assert report['sha256']['submit'].startswith('75c4150feef77ee9')
assert report['sha256']['runner']==pins['RUN_SHA']
gitmock=r'''
case " $* " in
    *" fetch "*) echo "$*" >> "$BOX/fetch"
      if [ "$MODE" = swap ] && [ -e "$BOX/newseal" ]; then
        cp "$BOX/newseal" "$JDLOCAL/out/v1_uma_energies.json"
        cp "$BOX/newside" "$JDLOCAL/out/v1_uma_energies.json.sha256"
      fi
      commit=$(cat "$BOX/base")
      if [ "$MODE" = concurrent ] && [ "$(wc -l < "$BOX/fetch")" = 2 ]; then commit=$(cat "$BOX/other"); fi
      echo "$commit" > "$CWD/.git/FETCH_HEAD"; exit;;
    *" push "*) echo "$*" >> "$BOX/push"; exit;;
    *" clone "*|*" pull "*|*" ls-remote "*) exit 71;;
    *) exec /usr/bin/git "$@";;
esac'''
def fixture(p,mode,aliases=True):
    real=p/'actual'
    real.mkdir()
    middle=p/'intermediate'
    middle.symlink_to(real)
    home=p/'home#link'
    home.symlink_to(middle)
    j=real/'work/runs/gbthv1_20260101_000000'
    w=real/'work/wt_gbth'
    w.mkdir(parents=True)
    cli=p/'bin'
    env=dict(BOX=str(p),HOME=str(home)+'/' if aliases else str(real),USER='synthetic_acct',LANG='C.UTF-8',LC_ALL='C.UTF-8',TMPDIR=str(p),PATH=str(cli)+':/usr/bin:/bin',MODE=mode,JDLOCAL=str(j),CWD=str(w),GIT_ALLOW_PROTOCOL='file',GIT_CONFIG_GLOBAL='/dev/null',GIT_CONFIG_NOSYSTEM='1',GIT_AUTHOR_NAME='fakeacc',GIT_COMMITTER_NAME='fakeacc',GIT_AUTHOR_EMAIL='fakeacc@local',GIT_COMMITTER_EMAIL='fakeacc@local',HF_HUB_OFFLINE='1',CK_MOCK=pins['CK'])
    def git(*args):
        return subprocess.check_output(['/usr/bin/git','-C',str(w),*args],env=env,text=True,stderr=subprocess.PIPE).strip()
    git('init','-q')
    git('config','user.name','fakeacc')
    git('config','user.email','fakeacc@local')
    git('config','core.excludesFile',str(p/'ignore'))
    put(p/'ignore','*.log\n')
    stub(cli/'git',gitmock)
    stub(cli/'tmux','exit 1')
    stub(cli/'pgrep','exit 1')
    stub(cli/'id','echo "$USER"')
    stub(cli/'getent','echo "u:x:1000:1000::$HOME:/bin/bash"')
    stub(cli/'hostname','''case "$1" in
      -s) [ "$MODE" != short_hostname_failure ] || exit 1; echo syntheticnode;;
      -I) [ "$MODE" != ip_query_failure ] || exit 1; echo 2001:db8::77;;
      *) echo syntheticnode.example.invalid;; esac''')
    def sh(body,limit=18):
        return subprocess.run(['/bin/bash','--noprofile','--norc','-c',body],env=env,cwd=p,capture_output=True,text=True,timeout=limit)
    return w,j,real,cli,env,git,sh
def collection(mode,extra=''):
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)
        w,j,real,cli,env,git,sh=fixture(p,mode)
        git('commit','-q','--allow-empty','-m','clean base')
        base=git('rev-parse','HEAD')
        put(p/'base',base)
        if mode=='concurrent':
            put(w/dst/'extra.txt','simulated remote addition\n')
            git('add','.')
            git('commit','-q','-m','synthetic concurrent addition')
            put(p/'other',git('rev-parse','HEAD'))
            git('checkout','-q','--detach',base)
        if mode=='trailer':
            stub(w/'.git/hooks/commit-msg',"""sed -i 's/^Claude-Session: .*/Signed-off-by: synthetic_acct <synthetic_acct@example.invalid>/' "$1" """)
        shutil.copytree(root/inputs,j/'in')
        def pair(token):
            data=json.dumps(dict(driver_sha256=pins['DRV_SHA'],calc=dict(checkpoint_sha256=pins['CK']),token=token))+'\n'
            return data,sha(data.encode())+'  v1_uma_energies.json\n'
        data,side=pair('first')
        h=sha(data.encode())
        put(j/'out/v1_uma_energies.json',data)
        put(j/'out/v1_uma_energies.json.sha256',side)
        nxt,nt=pair('second')
        put(p/'newseal',nxt)
        put(p/'newside',nt)
        put(j/'out/progress.txt',f'sealed_sha256={h}\nverdict=봉인 끝\n')
        put(j/'done.txt','RC=0 mock\n')
        put(j/'run.pid','2147483646\n')
        put(j/'node.txt',f"MODE=v1-run x\ncommit mock · 드라이버 sha256 {pins['DRV_SHA']}\n실행기 sha256 {pins['RUN_SHA']}\n")
        for fn in ['run.log','preflight.log','gates.txt','chain.log']: put(j/fn,'fake\n')
        put(j/'run.log',f"alias {p}/intermediate/abc and {p}/home#link/log\n{extra}\n")
        x=sh("""trap 'touch "$BOX/prior_trap"' EXIT; TMP="$BOX/never"\n"""+collect)
        reached=(p/'push').exists()
        res=dict(rc=x.returncode,mock_push=reached,prior_trap=(p/'prior_trap').exists(),leak_check_stopped='가린 뒤에도 남았다' in x.stdout)
        if reached:
            log=git('show','HEAD:'+dst+'/run.log')
            res.update(
                alias_redacted='alias ~/abc and ~/log' in log,
                extra_in_blob=bool(extra) and extra in log,
                inherited_name_absent='fakeacc' not in git('log','-1','--format=%an|%ae|%cn|%ce'),
                synthetic_trailer='synthetic_acct' in git('log','-1','--format=%B'),
                branches_ok=all(x.endswith('origin claude/evac-2026-12-16') for x in (p/'fetch').read_text().splitlines()) and (p/'push').read_text().strip().endswith('HEAD:refs/heads/claude/evac-2026-12-16'),
                extra_file_in_tree='extra.txt' in git('ls-tree','-r','--name-only','HEAD',dst),
                logs=sum(s.endswith('.log') for s in git('ls-tree','-r','--name-only','HEAD',dst).splitlines()),
                seal_matches_S1=sha((git('show','HEAD:'+dst+'/v1_uma_energies.json')+'\n').encode())==h,
                live_seal_changed=sha((j/'out/v1_uma_energies.json').read_bytes())!=h)
        if mode=='swap' and not reached: raise RuntimeError('mock failed: '+x.stdout[-240:]+x.stderr[-200:])
        if mode=='swap':
            put(w/'unrelated.txt','synthetic unrelated change\n')
            git('add','.')
            git('commit','-q','-m','unrelated local commit')
            y=sh('env -u GIT_AUTHOR_NAME -u GIT_AUTHOR_EMAIL -u GIT_COMMITTER_NAME -u GIT_COMMITTER_EMAIL git -C "$CWD" -c user.name=gbthv1 -c user.email=gbthv1@localhost commit -q --allow-empty -m "new head" && '+retry)
            res['retry_with_unrelated_head']=dict(rc=y.returncode,commits=int(git('rev-list','--count',base+'..HEAD')),mock_push=len((p/'push').read_text().splitlines())==2)
        return res
report['collection']={k:collection(k,v) for k,v in dict(
    swap='',account='abc_synthetic_acct', ipv4='192.0.2.19', ipv6='[2001:db8::77]', upper_ipv6='[2001:DB8::77]',
    long_ipv6='[2001:0db8:0000:0000:0000:0000:0000:0077]', ip_query_failure='[2001:db8::77]', short_hostname_failure='syntheticnode',
    concurrent='',trailer='').items()}
def dispatch(mode):
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)
        w,j,home,cli,env,git,sh=fixture(p,mode,False)
        (home/'lldvar').symlink_to(w)
        helpers=[]
        for digest,f in re.findall(r'([0-9a-f]{64})  (tools/wad/\S+)',submit.replace("'"," ")):
            helpers.append(f)
            assert sha((root/f).read_bytes())==digest
            (w/f).parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(root/f,w/f)
        assert len(helpers)==6
        shutil.copytree(root/inputs,w/inputs)
        git('add','.')
        git('commit','-q','-m','synthetic pinned inputs')
        put(p/'base',git('rev-parse','HEAD'))
        put(home/'.cache/fairchem/uma-s-1p1.pt','tiny mock\n')
        stub(cli/'stat','''if [[ "$*" == *uma-s-1p1.pt* ]]; then echo 1173759575; else exec /usr/bin/stat "$@"; fi''')
        stub(cli/'sha256sum','''if [[ "$*" == *uma-s-1p1.pt* ]]; then echo "$CK_MOCK  mock"; else exec /usr/bin/sha256sum "$@"; fi''')
        stub(cli/'nvidia-smi','''if [[ $1 == --query-gpu=* ]]; then echo '0, RTX 3090, 1, 24576'; elif [ "$MODE" = na ]; then echo '[N/A]'; fi''')
        stub(cli/'tmux','''if [[ $1 != new-session ]]; then exit 1; fi
# Synchronous local simulation only, fake runner dependencies.
cmd=$(printf '%s' "$@" | sed 's/^.*env HOME=/env HOME=/')
touch "$BOX/tmux"
bash -c "$cmd" > "$BOX/inner" 2>&1
exit 0''')
        stub(home/'apps/miniforge3/envs/uma/bin/python','''case "$*" in
 *make_calc_bound*) echo bind_ckpt="$CK_MOCK"; echo bind_fairchem=2.21.0; echo bind_weights_match=True
   touch "$BOX/bind"
   if [ "$MODE" = drift ]; then echo '# independent edit while checking' >> "$CWD/tools/wad/relax_uma_d3.py"; fi;;
 *--device*) touch "$BOX/would_run"; exit 4;;
 *--preflight*) touch "$BOX/preflight";;
 *torch*) printf '%s\n' python=3.11.15 torch=2.8.0 fairchem-core=2.21.0 ase=3.29.0 numpy=2.4.6 cuda=1;;
 *) exit 7;; esac''')
        if mode=='bad_home':
            (home/'work').rename(home/'other')
            (home/'work').symlink_to(home/'other')
        out=sh(submit,40)
        x={k:(p/k).exists() for k in ['bind','tmux','preflight','would_run']}
        x.update(block_rc=out.returncode,helper_changed=sha((w/'tools/wad/relax_uma_d3.py').read_bytes())!=sha((root/'tools/wad/relax_uma_d3.py').read_bytes()),branch_ok='origin claude/evac-2026-12-16' in (p/'fetch').read_text())
        if mode=='normal' and not x['would_run']: raise RuntimeError(out.stdout[-260:]+out.stderr[-120:]+str(x))
        return x
report['dispatch']={m:dispatch(m) for m in ['normal','drift','na']}
def cloud_sentinel():
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)
        w,j,real,cli,env,git,sh=fixture(p,'cloud',False)
        git('symbolic-ref','HEAD','refs/heads/other-local-branch')
        env['ID']='20260101_000000'
        env['SHA']=h=sha(b'{"checkpoint_sha256": "'+pins['CK'].encode()+b'"}\n')
        put(w/'kb/open_items.md',h+'\n')
        put(w/'db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json',json.dumps({'sha':h}))
        put(w/'db/properties/uma_checkpoint_provenance_2026_09_13.json',json.dumps({'기준_체크포인트':{'sha256':pins['CK']}}))
        git('add','.')
        git('commit','-q','-m','synthetic citations only')
        sealed='v1_uma_energies.json'
        put(w/dst/sealed,json.dumps({'checkpoint_sha256':pins['CK']})+'\n')
        put(w/dst/(sealed+'.sha256'),h+'  '+sealed+'\n')
        put(w/dst/'RAW_SHA256SUMS',h+'  '+sealed+'\n')
        stub(cli/'python3','''if [[ "$*" == *v1-judge* ]]; then touch "$BOX/would_judge"; exit 2; fi
exec /usr/bin/python3 "$@"''')
        x=sh('cd "$CWD"\n'+lines(doc,343,362))
        return dict(mock_judge_invoked=(p/'would_judge').exists(),mock_judge_refused=x.returncode!=0,committed_run_files=bool(git('ls-tree','-r','HEAD',dst)),other_branch=git('symbolic-ref','--short','HEAD')=='other-local-branch')
report['cloud_shell_only']=cloud_sentinel()
def runner_controls():
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)
        w,j,home,cli,env,git,sh=fixture(p,'runner_controls',False)
        (home/'work').rename(home/'other')
        (home/'work').symlink_to(home/'other')
        body=lines(rn,37,183)
        probe=sh(body+'\nhome_ok\n')
        out=dict(R19_missing_runs_and_work_symlink_rejected=probe.returncode!=0 and not j.parent.exists())
        stub(cli/'nvidia-smi','''if [[ $1 == --query-gpu=* ]]; then echo '0, RTX 3090, 1, 24576'; else echo "$APPS"; fi''')
        for label,apps in [('noapps',''),('small','101, 1'),('busy','109, 1077'),('no_comma','[N/A]'),('denied','Insufficient Permissions')]:
            env['APPS']=apps
            out['R17_'+label+'_admitted']=sh(body+'\ngpu_ok').returncode==0
        # Accelerated timeout, delay 300 ms, no network, no unbounded wait.
        mock='''trap "" TERM
sleep 0.30
touch "$BOX/after_deadline"'''
        stub(cli/'nvidia-smi',mock)
        stub(home/'apps/miniforge3/envs/uma/bin/python',mock.replace('after_deadline','after_bind_deadline'))
        gpu=sh(body+'\nSMI_T=0.08; gpu_ok')
        load=sh(body+'\nBIND_T=0.08; bind_ok')
        out.update(smi_mock_ran_beyond_deadline=(p/'after_deadline').exists(),bind_mock_ran_beyond_deadline=(p/'after_bind_deadline').exists(),both_rejected=gpu.returncode==load.returncode==1)
        put(j/'out/v1_uma_energies.json','{}\n')
        put(j/'out/v1_uma_energies.json.sha256',sha(b'{}\n')+'  v1_uma_energies.json\n')
        put(j/'out/progress.txt','mode=v1-run\n')
        put(j/'done.txt','RC=4 synthetic\n')
        put(j/'STOPPED.txt','STOP: synthetic\n')
        watch=root/'tools/wad/watch_gb_theta_uma_ibb.sh'
        env['WATCH_MOCK_PATH']=str(watch)
        observe='bash "$WATCH_MOCK_PATH" --kgy 20260101_000000'
        a=sh(observe)
        out['R18_stopped_warning_without_green']='봉인은 있지만 실행기가 멈췄다' in a.stdout and 'V1 봉인 ✓' not in a.stdout
        (j/'STOPPED.txt').unlink()
        put(j/'done.txt','RC=0 synthetic\n')
        out['R18_positive_control']='V1 봉인 ✓' in sh(observe).stdout
        return out
report['controls']=runner_controls()
print(json.dumps(report,indent=2))
