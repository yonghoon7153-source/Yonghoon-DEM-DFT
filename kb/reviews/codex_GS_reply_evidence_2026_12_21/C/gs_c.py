"""Offline GS V1 check, python3 -IB C/gs_c.py PATH_TO_SOURCE. Linux + Git + bash.
Synthetic temporary fixtures. No remote configured. Git fetch/push mocked.
No GPUs or actual predictions. Collection uses a temporary alternate VOID hash for a
stand-in seal except where marked. Section 5 uses its original VOID list by default."""
from pathlib import Path
import hashlib, json, tempfile, subprocess, re, sys, shutil
root=Path(sys.argv[1]).resolve()
doc=(root/'kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md').read_text()
rr='tools/wad/run_gb_theta_uma_kgy.sh'
rn=(root/rr).read_text()
def sha(b): return hashlib.sha256(b).hexdigest()
def put(p,s):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(s)
def stub(p,s):
    put(p,'#!/bin/bash\n'+s+'\n')
    p.chmod(0o700)
submit,collect,judge=re.findall(r'^\x60\x60\x60bash\n(.*?)^\x60\x60\x60',doc,re.S|re.M)
dst='db/raw/dem_req03_gb_theta_v1_kgy_20260101_000000'
inputs='db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25'
pins={k:re.search('^'+k+'=([0-9a-f]{64})$',collect,re.M).group(1) for k in ['DRV_SHA','RUN_SHA','CK','CODE_SHA']}
report={'source':'4a09b2d70','sha256':{k:sha(x.encode()) for k,x in [('doc',doc),('runner',rn),('submit',submit),('collect',collect),('judge',judge)]}}
assert report['sha256']['collect'].startswith('331538d71971cdf2')
assert report['sha256']['submit'].startswith('c382d2de11c1db4e')
assert report['sha256']['runner']==pins['RUN_SHA'] and pins['RUN_SHA'].startswith('e26c1da775374e9c')
assert pins['CODE_SHA'].startswith('54c3da6244a69d5d')
voidid,voidsha=re.search(r"^VOID='gbthv1_([0-9_]+) ([0-9a-f]{64})'$",collect,re.M).groups()
assert all(("VOID='gbthv1_"+voidid+" "+voidsha+"'") in s for s in [submit,collect,judge])
strict="IFS=$'\\n\\t'\n"
assert report['sha256']['judge'].startswith('9a5819908f2797a4')
gitmock=r'''
case " $* " in
    *" fetch "*) echo "$*" >> "$BOX/fetch"
      if [ "$MODE" = swap ] && [ -e "$BOX/newseal" ]; then
        cp "$BOX/newseal" "$JDLOCAL/out/v1_uma_energies.json"
        cp "$BOX/newside" "$JDLOCAL/out/v1_uma_energies.json.sha256"
      fi
      commit=$(cat "$BOX/base")
      if { [ "$MODE" = concurrent ] || [ "$MODE" = rebase_ok ]; } && [ "$(wc -l < "$BOX/fetch")" = 2 ]; then commit=$(cat "$BOX/other"); fi
      fr=${!#}; fr=${fr#*:}; /usr/bin/git -C "$CWD" update-ref "$fr" "$commit" || exit
      printf '%040d\n' 0 > "$CWD/.git/FETCH_HEAD"
      [ "$MODE" = fetch_stops_after_ref ] && exit 1
      exit 0;;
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
    env=dict(BOX=str(p),HOME=str(home)+'/' if aliases else str(real),USER='synthetic_acct',LANG='C.UTF-8',LC_ALL='C.UTF-8',TMPDIR=str(p),PATH=str(cli)+':/usr/bin:/bin',MODE=mode,JDLOCAL=str(j),CWD=str(w),GIT_ALLOW_PROTOCOL='file',GIT_CONFIG_GLOBAL='/dev/null',GIT_CONFIG_NOSYSTEM='1',GIT_AUTHOR_NAME='fakeacc',GIT_COMMITTER_NAME='fakeacc',GIT_AUTHOR_EMAIL='fakeacc@example.invalid',GIT_COMMITTER_EMAIL='fakeacc@example.invalid',HF_HUB_OFFLINE='1',CUDA_VISIBLE_DEVICES='',PYTHONDONTWRITEBYTECODE='1')
    def git(*args):
        return subprocess.check_output(['/usr/bin/git','-C',str(w),*args],env=env,text=True,stderr=subprocess.PIPE).strip()
    git('init','-q')
    git('config','user.name','fakeacc')
    git('config','user.email','fakeacc@example.invalid')
    git('config','core.excludesFile',str(p/'ignore'))
    put(p/'ignore','*.log\n')
    stub(cli/'git',gitmock)
    stub(cli/'tmux','exit 1')
    stub(cli/'pgrep','exit 1')
    stub(cli/'id','echo "$USER"')
    stub(cli/'getent','echo "u:x:1000:1000::$HOME:/bin/bash"')
    stub(cli/'hostname','''case "$1" in
      -s) echo syntheticnode;;
      -I) echo 2001:db8::77;;
      *) echo syntheticnode.example.invalid;; esac''')
    def sh(body,limit=45):
        return subprocess.run(['/bin/bash','--noprofile','--norc','-c',body],env=env,cwd=p,capture_output=True,text=True,timeout=limit)
    return w,j,real,cli,env,git,sh
docpath='kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md'
pcl=re.search(r"^PIN_CODE='([^']+)'$",submit,re.M).group(1)
assert sha((pcl+'\n').encode())==pins['CODE_SHA']
for row in pcl.splitlines():
    h,f=row.split()
    assert sha((root/f).read_bytes())==h
def node(commit,drv=pins['DRV_SHA'],code=pins['CODE_SHA']):
    return f"MODE=v1-run PLANE=- CPU=1 HF_HUB_OFFLINE=1\ncommit {commit} · 드라이버 sha256 {drv}\n실행기 sha256 {pins['RUN_SHA']}\n코드 사본 sha256 목록 {code} (블록 핀 · 시작 직전 다시 대조)\n"
done='RC=0 WALL_S=27 START=2026-01-01T00:00:00+0900 END=2026-01-01T00:00:27+0900 PREFLIGHT_RC=0 DRIVER_RC=0'
def collection(mode,extra=''):
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)
        w,j,real,cli,env,git,sh=fixture(p,mode)
        git('commit','-q','--allow-empty','-m','clean base')
        base=git('rev-parse','HEAD')
        put(p/'base',base)
        if mode in ('concurrent','rebase_ok'):
            put((w/dst if mode=='concurrent' else w)/'extra.txt','simulated remote addition\n')
            git('add','.')
            git('commit','-q','-m','synthetic concurrent addition')
            put(p/'other',git('rev-parse','HEAD'))
            git('checkout','-q','--detach',base)
        if mode=='trailer':
            stub(w/'.git/hooks/commit-msg',"""sed -i 's/^Claude-Session: .*/Signed-off-by: synthetic_acct <synthetic_acct@example.invalid>/' "$1" """)
        if mode=='mode_flip':
            stub(w/'.git/hooks/pre-commit','git update-index --chmod=+x -- '+dst+'/run.log')
        shutil.copytree(root/inputs,j/'in')
        def pair(token):
            data=json.dumps(dict(driver_sha256=pins['DRV_SHA'],calc=dict(checkpoint_sha256=pins["CK"],loaded_checkpoint_sha256=pins["CK"],checkpoint=dict(sha256=pins["CK"],source="loaded_calc")),token=token))+'\n'
            return data,sha(data.encode())+'  v1_uma_energies.json\n'
        data,side=pair('first')
        h=sha(data.encode())
        put(j/'out/v1_uma_energies.json',data)
        put(j/'out/v1_uma_energies.json.sha256',side)
        nxt,nt=pair('second')
        put(p/'newseal',nxt)
        put(p/'newside',nt)
        put(j/'out/progress.txt',f'sealed_sha256={h}\nverdict=봉인 끝\n')
        put(j/'done.txt',done+'\n')
        put(j/'run.pid','2147483646\n')
        put(j/'node.txt',node(base))
        for fn in ['run.log','preflight.log','gates.txt','chain.log']: put(j/fn,'fake\n')
        put(j/'run.log',f"alias {p}/intermediate/abc and {p}/home#link/log\n{extra}\n")
        if mode=='unterminated_rc':
            put(j/'done.txt',done+'\nRC=4')
        if mode=='duplicate_node':
            put(j/'node.txt',node(base)+node(base))
        if mode=='unknown_commit':
            put(j/'node.txt',node('0'*40))
        if mode=='dangling_stop':
            (j/'STOPPED.txt').symlink_to(j/'never')
        if mode=='done_nul':put(j/'done.txt',done+'\0\n')
        if mode=='tags':
            git('config','push.followTags','true')
        # Substitute just the digest for a synthetic VOID seal. Use original
        # block for the missing/invalid tests, plus an emulated digest control.
        historical=j.parent/('gbthv1_'+voidid)
        void=historical/'out/v1_uma_energies.json'
        vdata=data if mode.startswith('sha_pair') else nxt
        vs=sha(vdata.encode())
        test=collect.replace(voidsha,vs)
        if mode=='void_missing':
            test=collect
        elif mode=='void_no_seal':
            put(historical/'done.txt','RC=2\n')
            test=collect
        else:
            put(void,vdata)
            put(historical/'done.txt','RC=0\n')
        if mode=='void_real_line':
            stub(cli/'sha256sum','''if [ "$#" = 0 ] && [ "$(readlink -f /proc/$$/fd/0)" = "'''+str(void)+'''" ]; then echo "'''+voidsha+'''  -"; exit; fi
exec /usr/bin/sha256sum "$@"''')
            test=collect
        if mode=='void_bad_bytes':
            put(void,vdata+' ')
        if mode=='void_id':
            test=collect
        if mode in ('void_link','void_broken_link'):
            void.unlink()
            void.symlink_to(p/('newseal' if mode=='void_link' else 'missing'))
        if mode in ('void_dir_link','void_out_link'):
            target=historical if mode=='void_dir_link' else historical/'out'
            target.rename(p/'preserved')
            target.symlink_to(p/'preserved')
        if mode=='void_as_dir':
            void.unlink();void.mkdir()
        if mode.startswith('history_'):
            old=j.parent/'gbthv1_20260102_000000'
            for f in ['STOPPED.txt','chain.log','gates.txt','run.pid']:
                put(old/f,'synthetic\n')
            put(old/'done.txt','RC=2 WALL_S=1\n')
            if mode=='history_rc0':
                put(old/'done.txt',done+'\n')
            if mode=='history_progress':
                put(old/'out/progress.txt','verdict=봉인 끝\n')
            if mode=='history_sha':
                put(old/'out/v1_uma_energies.json.sha256',side)
            if mode=='history_broken_sha':
                (old/'out').mkdir()
                (old/'out/v1_uma_energies.json.sha256').symlink_to(p/'missing')
            if mode.startswith('history_seal'):
                put(old/'out/v1_uma_energies.json',nxt)
            if mode=='history_broken_seal':
                (old/'out').mkdir()
                (old/'out/v1_uma_energies.json').symlink_to(p/'missing')
        if mode=='regular_stop':
            put(j/'STOPPED.txt','synthetic\n')
        if mode=='linked_stop':
            (j/'STOPPED.txt').symlink_to(p/'base')
        if mode=='void_id':
            shutil.rmtree(historical)
            j.rename(historical)
        if mode.endswith('strictifs'):
            test=strict+test
        if mode=='ifs_empty':
            test="IFS=''\n"+test
        if mode=='ifs_custom':
            test="IFS=':'\n"+test
        x=sh("""trap 'touch "$BOX/prior_trap"' EXIT; TMP="$BOX/never"\n"""+test)
        reached=(p/'push').exists()
        res=dict(rc=x.returncode,mock_push=reached,prior_trap=(p/'prior_trap').exists(),leak_check_stopped='가린 뒤에도 남았다' in x.stdout)
        res['refs_left']=len(git('for-each-ref','--format=%(refname)','refs/gbthv1').splitlines())
        if reached:
            log=git('show','HEAD:'+dst+'/run.log')
            res.update(
                alias_redacted='alias ~/abc and ~/log' in log,
                extra_in_blob=bool(extra) and extra in log,
                inherited_name_absent='fakeacc' not in git('log','-1','--format=%an|%ae|%cn|%ce'),
                synthetic_trailer='synthetic_acct' in git('log','-1','--format=%B'),
                branches_ok=all('origin +refs/heads/claude/evac-2026-12-16:refs/gbthv1/' in x for x in (p/'fetch').read_text().splitlines()) and (p/'push').read_text().strip().endswith(git('rev-parse','HEAD')+':refs/heads/claude/evac-2026-12-16'),
                extra_file_in_tree='extra.txt' in git('ls-tree','-r','--name-only','HEAD',dst),
                file_mode=git('ls-tree','HEAD',dst+'/run.log').split()[0],
                logs=sum(s.endswith('.log') for s in git('ls-tree','-r','--name-only','HEAD',dst).splitlines()),
                seal_matches_S1=sha((git('show','HEAD:'+dst+'/v1_uma_energies.json')+'\n').encode())==h,
                live_seal_changed=sha((j/'out/v1_uma_energies.json').read_bytes())!=h)

        if reached:
            res['no_follow_tags']='--no-follow-tags' in (p/'push').read_text()
            if mode=='rebase_ok':res['rebased_on_new_head']=git('rev-parse','HEAD^')==(p/'other').read_text()
            if mode.startswith('unterminated'):res['rc4_in_blob']='RC=4' in git('show','HEAD:'+dst+'/done.txt')
        if mode=='swap' and not reached: raise RuntimeError(x.stdout[-300:]+x.stderr[-200:])
        res['real_void_line']=test==collect
        res['void_match']='회수하지 않는다 · 빼고 센다' in x.stdout
        res['void_rejection']='무효 런의 봉인이다' in x.stdout or '무효 봉인이 아니다' in x.stdout
        res['count_stopped']='폴더가 하나가 아니다' in x.stdout
        res['stop_marker']='STOPPED.txt 가 있다' in x.stdout
        res['history_record']='봉인 없이 성공 기록이 남은' in x.stdout
        res['ip_stopped']='IP 주소 남음' in x.stdout
        res['format_stopped']='해석 못 한 서식 · 제어 글자 남음' in x.stdout
        if mode in ('clean','void_real_line') and not reached:
            raise AssertionError(x.stdout[-200:]+x.stderr[-200:])
        return res
def cloudy(mode):
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)
        w,j,real,cli,env,git,sh=fixture(p,mode)
        branch='claude/evac-2026-12-16'
        gid='20260101_000000'
        ledger='db/properties/uma_checkpoint_provenance_2026_09_13.json'
        card='db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json'
        git('checkout','-q','-b',branch)
        led_val=pins['CK']
        def store_led(v):put(w/ledger,json.dumps({'기준_체크포인트':{'sha256':v}})+'\n')
        store_led(led_val)
        for row in pcl.splitlines():
            _,f=row.split()
            put(w/f,(root/f).read_text())
        refs='db/raw/dem_req03_gb_sep_010_398866'
        dft='db/properties/dem_req03_gb_separation_010_result_2026_12_08'
        required=[s.split()[1] for s in pcl.splitlines()]+[ledger,dft+'.json',dft+'_points.csv']
        for x in required[-2:]:
            put(w/x,'synthetic reference\n')
        for x in sorted((root/refs).iterdir()):
            if x.name in ('manifest.json','SHA256SUMS') or x.suffix=='.in':
                key=refs+'/'+x.name
                required.append(key)
                if mode=='missing_ref' and key.endswith('17_kp_d10p00.in'):continue
                (w/key).parent.mkdir(exist_ok=True,parents=True)
                shutil.copy2(x,w/key)
        assert len(required)==28
        put(p/'expected.json',json.dumps({q:sha((w/q).read_bytes()) for q in required if (w/q).is_file()}))
        newpcl=pcl if mode!='short_pins' else '\n'.join(pcl.splitlines()[:2])
        if mode=='swap_paths':newpcl='\n'.join(pcl.splitlines()[:2]+pcl.splitlines()[:1:-1])
        if mode=='dup_path':newpcl+='\n'+pcl.splitlines()[-1]
        if mode=='line_suffix':newpcl+=' x'
        put(w/docpath,doc.replace(pcl,newpcl))
        if mode=='unmatched_blob':put(w/rr,'changed\n')
        git('add','-f','.');git('commit','-q','-m','initial')
        rootcommit=git('rev-parse','HEAD')
        expected_driver='9'*64 if mode=='other_driver' else pins['DRV_SHA']
        ck='a'*64 if mode in ('ledger_drift','annotation') else pins['CK']
        meta=dict(driver_sha256=expected_driver,calc=dict(checkpoint_sha256=ck,loaded_checkpoint_sha256=ck,checkpoint=dict(sha256=ck,source='loaded_calc')))
        if mode=='annotation':meta['annotation']={'checkpoint_sha256':pins['CK']}
        data=json.dumps(meta)+'\n'
        if mode=='duplicate':data='{"driver_sha256":"0",'+data[1:]
        d=w/dst
        h=sha(data.encode())
        nm='v1_uma_energies.json'
        put(d/nm,data);put(d/(nm+'.sha256'),h+'  '+nm+'\n')
        put(d/'node.txt',node('0'*40 if mode=='missing_commit' else rootcommit,expected_driver,sha((newpcl+'\n').encode())))
        put(d/'done.txt',done+'\n')
        put(d/'RAW_SHA256SUMS',''.join(sha(f.read_bytes())+'  '+f.name+'\n' for f in sorted(d.iterdir())))
        git('add','-f',dst)
        env.update(GIT_AUTHOR_NAME='gbthv1',GIT_COMMITTER_NAME='gbthv1')
        git('commit','-q','-m','collection')
        cc=git('rev-parse','HEAD')
        put(p/'base',rootcommit if mode=='unpublished' else cc)
        put(w/card,json.dumps({'pin':h}))
        put(w/'kb/open_items.md',h)
        git('add','kb/open_items.md',card);git('commit','-q','-m','registered')
        if mode=='ledger_drift':store_led(ck)
        if mode=='ledger_other_field':put(w/ledger,json.dumps({'기준_체크포인트':{'sha256':ck},'note':'other'})+'\n')
        if mode=='local_driver_drift':put(w/'tools/wad/gb_theta_uma.py','print("synthetic changed working driver")\n')
        if mode=='dirty_all':
            for x in required:
                if x!=ledger:put(w/x,'dirty reference\n')
        if mode=='extra':put(d/'untracked','extra')
        if mode=='other_branch':git('checkout','-q','-b','other')
        if mode=='changed_working':put(d/'node.txt','changed')
        if mode=='changed_commit':
            put(d/'node.txt','changed');git('add','-f',dst);git('commit','-q','-m','changed')
        env.update(ID=voidid if mode.startswith('void_id') else gid,
                   SHA=voidsha if mode.startswith('void_sha') else h)
        test=judge.replace(voidsha,h) if mode.startswith('sha_pair') else judge
        if mode.endswith('strictifs'):test=strict+test
        if mode=='ifs_empty':test="IFS=''\n"+test
        if mode=='ifs_custom':test="IFS=':'\n"+test
        put(p/'check_copy.py',"""from pathlib import Path
import sys,os,hashlib,json
p=Path(os.environ['BOX'])
actual=Path(sys.argv[1]).resolve().parents[2]
expected=json.loads((p/'expected.json').read_text())
matched=[k for k,v in expected.items() if (actual/k).is_file() and hashlib.sha256((actual/k).read_bytes()).hexdigest()==v]
(p/'judge_copy').write_text(json.dumps({'copied':actual!=Path(os.environ['CWD']).resolve(),'matches':len(matched),'expected':28}))
""")
        stub(cli/'python3','''if [ "$3" = v1-judge ]; then echo "$*" > "$BOX/mock_judge"; /usr/bin/python3 -I "$BOX/check_copy.py" "$2";exit 2; fi
exec /usr/bin/python3 "$@"''')
        a=sh('cd "$CWD"\n'+test)
        if mode=='ok' and not (p/'mock_judge').exists():raise RuntimeError(a.stdout[-420:]+a.stderr[-220:])
        args=(p/'mock_judge').read_text() if (p/'mock_judge').exists() else ''
        return dict(fetched=(p/'fetch').exists(),void_rejected='무효 런이다' in a.stdout,copy=json.loads((p/"judge_copy").read_text()) if args else None,mock_judge_called=bool(args),driver_pin_arg=('--driver_sha256 '+pins['DRV_SHA']) in args,ck_pin_arg=('--ckpt_sha256 '+pins['CK']) in args,refs_left=len(git('for-each-ref','refs/gbthv1').splitlines()))
def process():
    report['collection']={m:collection(m) for m in (
        'clean','void_real_line','void_missing','void_no_seal','void_bad_bytes','void_id',
        'void_link','void_broken_link','void_dir_link','void_out_link','void_as_dir',
        'regular_stop','linked_stop','dangling_stop','history_gate','history_rc0',
        'history_progress','history_sha','history_broken_sha','history_seal',
        'history_broken_seal','clean_strictifs','ifs_custom','ifs_empty',
        'sha_pair','sha_pair_strictifs','swap','rebase_ok','mode_flip','trailer','concurrent','tags',
        'fetch_stops_after_ref','unknown_commit','done_nul','duplicate_node','unterminated_rc')}
    c=report['collection']
    for name in ('clean','void_real_line','history_gate','clean_strictifs','ifs_empty','ifs_custom','swap','rebase_ok','tags'):
        assert c[name]['mock_push'] and c[name]['void_match'] and c[name]['seal_matches_S1'], name
    for name in ('void_missing','void_no_seal','void_bad_bytes','void_id','void_link','void_broken_link','void_as_dir','sha_pair','sha_pair_strictifs'):
        assert c[name]['void_rejection'] and not c[name]['mock_push'], name
    for name in ('regular_stop','linked_stop','dangling_stop'):
        assert c[name]['stop_marker'] and not c[name]['mock_push'], name
    for name in ('history_rc0','history_progress','history_sha'):
        assert c[name]['history_record'] and not c[name]['mock_push'], name
    for name in ('history_seal','history_broken_seal'):
        assert c[name]['count_stopped'] and not c[name]['mock_push'], name
    report['cloud_shell_only']={m:cloudy(m) for m in (
        'ok','clean_strictifs','ifs_custom','ifs_empty','void_id','void_id_strictifs','void_sha','void_sha_strictifs',
        'sha_pair_strictifs','unpublished','other_branch','extra','changed_working','changed_commit','annotation',
        'duplicate','ledger_drift','other_driver','ledger_other_field','local_driver_drift','missing_commit',
        'short_pins','unmatched_blob','swap_paths','dup_path','line_suffix','dirty_all','missing_ref')}
    for name,z in report['cloud_shell_only'].items():
        if name.startswith(('void_','sha_pair')):
            assert z['void_rejected'] and not z['fetched'] and not z['mock_judge_called'], name
        elif name in ('ok','clean_strictifs','ifs_custom','ifs_empty','ledger_other_field','local_driver_drift','dirty_all'):
            assert z['mock_judge_called'] and z['copy']['matches']==28 and z['driver_pin_arg'] and z['ck_pin_arg'], name
        elif name!='missing_ref':
            assert not z['mock_judge_called'], name
    report['notes']=[
      'Git fetch and push are local stubs. All repositories and seals are synthetic.',
      'Collection substitutes only a synthetic digest in VOID unless real_void_line is true.',
      'void_real_line emulates sha256sum on the stand-in VOID seal only. void_id puts different bytes under the real name.',
      'Section 5 substitutes the digest only in sha_pair_strictifs. The mock judge verifies copies, records arguments and returns 2.',
      'For a missing reference see judge_real.json. Shell copy selects existing files, then the actual judge refuses the incomplete set.']
    print(json.dumps(report,indent=2))
if __name__=='__main__':
    process()
