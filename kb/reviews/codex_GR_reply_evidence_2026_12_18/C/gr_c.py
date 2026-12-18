"""Offline GR V1 check, python3 -B C/gr_c.py PATH_TO_SOURCE. Linux + Git + bash.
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
submit,collect,judge=re.findall(r'^\x60\x60\x60bash\n(.*?)^\x60\x60\x60',doc,re.S|re.M)
dst='db/raw/dem_req03_gb_theta_v1_kgy_20260101_000000'
inputs='db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25'
pins={k:re.search('^'+k+'=([0-9a-f]{64})$',collect,re.M).group(1) for k in ['DRV_SHA','RUN_SHA','CK','CODE_SHA']}
report={'source':'7aa627448','sha256':{k:sha(x.encode()) for k,x in [('doc',doc),('runner',rn),('submit',submit),('collect',collect),('judge',judge)]}}
assert report['sha256']['collect'].startswith('4f98bba2429ac494')
assert report['sha256']['submit'].startswith('13f7a135d831f350')
assert report['sha256']['runner']==pins['RUN_SHA']
assert report['sha256']['judge'].startswith('2fa049b190c25325')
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
    env=dict(BOX=str(p),HOME=str(home)+'/' if aliases else str(real),USER='synthetic_acct',LANG='C.UTF-8',LC_ALL='C.UTF-8',TMPDIR=str(p),PATH=str(cli)+':/usr/bin:/bin',MODE=mode,JDLOCAL=str(j),CWD=str(w),GIT_ALLOW_PROTOCOL='file',GIT_CONFIG_GLOBAL='/dev/null',GIT_CONFIG_NOSYSTEM='1',GIT_AUTHOR_NAME='fakeacc',GIT_COMMITTER_NAME='fakeacc',GIT_AUTHOR_EMAIL='fakeacc@example.invalid',GIT_COMMITTER_EMAIL='fakeacc@example.invalid',HF_HUB_OFFLINE='1',CK_MOCK=pins['CK'])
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
      -s) [ "$MODE" != short_hostname_failure ] || exit 1; echo syntheticnode;;
      -I) [ "$MODE" != ip_query_failure ] || exit 1; [ "$MODE" != own_v4_port ] || echo 192.0.2.8; echo 2001:db8::77;;
      *) echo syntheticnode.example.invalid;; esac''')
    def sh(body,limit=18):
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
        if mode=='crlf':
            git('config','core.autocrlf','input')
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
        if mode=='account_exception':
            env.update(USER='kgy')
        if mode=='node_extra':
            q=j/'node.txt';put(q,q.read_text().replace(pins['DRV_SHA'],pins['DRV_SHA']+'0'))
        if mode=='escaped':
            put(j/'run.log','peer:2001:db8::77\n')
        if mode=='disambiguated':
            put(j/'done.txt',done+'\nRC=4 mock\n')
        if mode=='unterminated_rc':
            put(j/'done.txt',done+'\nRC=4')
        if mode=='unterminated_first':
            put(j/'done.txt','RC=4\n'+done)
        if mode=='double_mode':
            put(j/'node.txt',node(base).replace('MODE=v1-run ','MODE=v1-run MODE=other '))
        if mode=='duplicate_node':
            put(j/'node.txt',node(base)+node(base))
        if mode=='unknown_commit':
            put(j/'node.txt',node('0'*40))
        if mode=='dangling_stop':
            (j/'STOPPED.txt').symlink_to(j/'never')
        if mode=='truncated_done':put(j/'done.txt',done)
        if mode=='bad_time':put(j/'done.txt',done.replace('2026-01-01T00:00:00+0900','T').replace('2026-01-01T00:00:27+0900','-')+'\n')
        if mode=='mode_trailing':put(j/'node.txt',node(base).replace('OFFLINE=1','OFFLINE=1 trailing'))
        if mode=='mode_hidden':put(j/'node.txt',node(base)+'MODE=other')
        if mode=='done_nul':put(j/'done.txt',done+'\0\n')
        if mode=='duplicate_json':
            put(j/'out/progress.json',r'{"message":"peer 192\u002e0.2.8","message":"ok"}'+'\n')
        if mode=='invalid_json':put(j/'out/progress.json','{')
        if mode=='progress_sidecar':put(j/'out/v1_uma_energies.json.sha256',side+'\n')
        if mode=='json_ansi':
            put(j/'out/progress.json',json.dumps({'message':extra})+'\n')
            put(j/'run.log','fake\n')
        if mode=='progress_double':
            put(j/'out/progress.txt',f'sealed_sha256={h}\nverdict=봉인 끝\nverdict=failed\n')
        if mode=='tags':
            git('config','push.followTags','true')
        x=sh("""trap 'touch "$BOX/prior_trap"' EXIT; TMP="$BOX/never"\n"""+collect)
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
            if mode=='double_mode':res['modes_in_blob']=git('show','HEAD:'+dst+'/node.txt').count('MODE=')
            if mode=='json_ansi':res['extra_in_json']=json.loads(git('show','HEAD:'+dst+'/progress.json'))['message']==extra
        if mode=='swap' and not reached: raise RuntimeError(x.stdout[-300:]+x.stderr[-200:])
        return res
report['collection']={k:collection(k,v) for k,v in dict(
  truncated_done='',bad_time='',mode_trailing='',mode_hidden='',done_nul='',duplicate_json='',invalid_json='',progress_sidecar='',
  md_single='peer 192.0._2.8_', md_double='peer 192.0.__2.8__', md_first='peer _192.0._2.8',md6='peer 2001:db8:_:77_',md_own='peer 2001:db8:_:77_',
  html_comment_inner='<!--peer 192.0.<b>2.8</b> -->', html_entity='peer 192.0.&#50;.8',zero_word='peer 192.0.\u20602.8',
  dotted_empty='peer=192.0..2.8', uscore_zone='peer_2001:db8::9%eth0', color8='peer 192.0.\u009b32m2.8',
  cr='peer 192.0.\r2.8', osc='peer 192.0.\x1b]8;;link\x07\x1b]8;;\x072.8',
  overbar='peer 192.0.\u03012.8', alpha='peer e\u0301', ip_heading='peer 192.0.2.8/26',
  swap='',account='abc_synthetic_acct',ipv4='192.0.2.19.', ipv6='[2001:db8::77]', upper_ipv6='[2001:DB8::77]',
  long_ipv6='[2001:0db8:0000:0000:0000:0000:0000:0077]', ip_query_failure='[2001:db8::77]', short_hostname_failure='syntheticnode',
  ipv6zone='2001:db8::88%eth0', unlisted='2001:db8::88', labelled='peer:2001:db8::88', own_labelled='peer:2001:db8::77',zone_labelled='peer:2001:db8::88%eth0',
  filename_style='node_2001:db8::88.txt',styled='peer 2001:db8:\x1b[31m:88\x1b[0m',inline='peer 2001:db8:**:88**', embedded4='peer 2001:db8::ffff:192.0.2.22',
  account_exception='run_gb_theta_uma_kgy.sh.bak', crlf='CRLF\r\n',disambiguated='', node_extra='', concurrent='',trailer='',mode_flip='',fetch_stops_after_ref='',
  unterminated_rc='',unterminated_first='',double_mode='',duplicate_node='',unknown_commit='',dangling_stop='',progress_double='',tags='',
  dottedport='peer 192.0.2.8.22',own_v4_port='peer 192.0.2.8.22',
  bracket4='peer=<192.0.\x1b[31m2.8\x1b[0m>',bracket6='peer=<2001:db8:\x1b[31m:77\x1b[0m>',bracket6_plain='peer=<2001:db8::77>',bracket6_md='peer=<2001:db8:**:77**>',rebase_ok='',
  dot_prefix='peer=192.0.2.19.22',dotted_before='1.192.0.2.8',dotted_sentence='192.0.2.8.',colon_port='192.0.2.8:22',
  html_code='peer 192.0.<u>2.8</u>',html_comment='peer 192.0.<!-- hello -->2.8',
  html_bracket='<192.0.<b>2.8</b>>', html_join='peer 192.0.<b>2</b>.8',
  ansi='192.0.\x1b[34m2.8',ansi_charset='192.0.\x1b(B2.8',zero_width='192.0.\u200b2.8',
  json_ansi='192.0.\x1b[32m2.8', 
  ipv6_ext='peer=2001:db8::7.conf',ipv6_port='[2001:db8::7]:22',
  cpp='std::vector c10::Error 12:45:30 3.11.15',ipv6_style='2001:db8:\x1b(B:7').items()}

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
        env.update(ID=gid,SHA=h)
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
        a=sh('cd "$CWD"\n'+judge)
        if mode=='ok' and not (p/'mock_judge').exists():raise RuntimeError(a.stdout[-420:]+a.stderr[-220:])
        args=(p/'mock_judge').read_text() if (p/'mock_judge').exists() else ''
        return dict(copy=json.loads((p/"judge_copy").read_text()) if args else None,mock_judge_called=bool(args),driver_pin_arg=('--driver_sha256 '+pins['DRV_SHA']) in args,ck_pin_arg=('--ckpt_sha256 '+pins['CK']) in args,refs_left=len(git('for-each-ref','refs/gbthv1').splitlines()))
report['cloud_shell_only']={m:cloudy(m) for m in ('ok','unpublished','other_branch','extra','changed_working','changed_commit','annotation','duplicate','ledger_drift','other_driver','ledger_other_field','local_driver_drift','missing_commit','short_pins','unmatched_blob','swap_paths','dup_path','line_suffix','dirty_all','missing_ref')}
report['tag']='The cloud check replaces v1-judge with a stub that records the invocation and rejects. Git fetch/push are local stubs.'
print(json.dumps(report,indent=2))
