"""Offline GT V1 collection fixture, python3 -IB C/focus.py PATH_TO_SOURCE. Linux + Git + bash.
Synthetic temporary fixtures. No remote configured. Git fetch/push mocked.
No GPUs or actual predictions. Collection uses a temporary alternate VOID hash for a
stand-in seal."""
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
report={'source':'bd8e7d0cf','sha256':{k:sha(x.encode()) for k,x in [('doc',doc),('runner',rn),('submit',submit),('collect',collect),('judge',judge)]}}
assert report['sha256']['collect'].startswith('f126e98aca496fec')
assert report['sha256']['submit'].startswith('781839b5a3a2d80c')
assert report['sha256']['runner']==pins['RUN_SHA'] and pins['RUN_SHA'].startswith('e26c1da775374e9c')
assert pins['CODE_SHA'].startswith('54c3da6244a69d5d')
voidid,voidsha=re.search(r"^VOID='gbthv1_([0-9_]+) ([0-9a-f]{64})'$",collect,re.M).groups()
assert all(("VOID='gbthv1_"+voidid+" "+voidsha+"'") in s for s in [submit,collect,judge])
strict="IFS=$'\\n\\t'\n"
assert report['sha256']['judge'].startswith('9a5819908f2797a4')
gitmock=r'''
case " $* " in
    *" fetch "*) echo "$*" >> "$BOX/fetch"
      commit=$(cat "$BOX/base")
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
        # Substitute just the digest for a synthetic VOID seal.
        historical=j.parent/('gbthv1_'+voidid)
        void=historical/'out/v1_uma_energies.json'
        vdata=nxt
        vs=sha(vdata.encode())
        test=collect.replace(voidsha,vs)
        put(void,vdata)
        put(historical/'done.txt','RC=0 WALL_S=1\n')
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

        res['ip_stopped']='IP 주소 남음' in x.stdout
        res['format_stopped']='해석 못 한 서식 · 제어 글자 남음' in x.stdout
        if mode in ('clean','void_real_line') and not reached:
            raise AssertionError(x.stdout[-200:]+x.stderr[-200:])
        if not reached and not res["leak_check_stopped"]: raise AssertionError("fixture rejected before/after leak scan")
        res['guard_stopped']='다 못 푼 서식' in x.stdout
        res['account_stopped']='계정 이름 남음' in x.stdout
        res['host_stopped']='호스트 이름 남음' in x.stdout
        return res
