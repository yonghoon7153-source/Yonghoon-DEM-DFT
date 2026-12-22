"""Offline synthetic theta collection -> current pre-push -> mock decision.
Requires bash, git, coreutils, Python 3. No network, no submission, no calculations.
Supply the current and old document via arguments (or use ../source and ../old).
Only collection test fixture pins and void list are replaced. A git wrapper intercepts
the outgoing command. No data leaves the fresh temp folder, even in a positive test.
"""
from pathlib import Path
import tempfile, os, hashlib, subprocess, json, sys, re
here=Path(__file__).resolve().parent
DOC='kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md'
CARD='db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json'
OIT='kb/open_items.md'
LED='db/properties/uma_checkpoint_provenance_2026_09_13.json'
CSV='db/properties/dem_req03_gb_separation_010_result_2026_12_08'
B='claude/friendly-meitner-lldvar'
OLDB='claude/evac-2026-12-16'
ID='20261221_010101'
TAG='gbthv1_'+ID
D='db/raw/dem_req03_gb_theta_v1_kgy_'+ID
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
def fence(md,k,x):
    b=md.read_bytes().decode().split('## '+k+' ',1)[1].split(chr(96)*3+'bash\n',1)[1].split(chr(96)*3,1)[0]
    assert sha(b).startswith(x)
    return b
NEW=Path(sys.argv[1]) if len(sys.argv)>1 else here.parent/'source'/DOC
OLD=Path(sys.argv[2]) if len(sys.argv)>2 else here.parent/'old'/DOC
collect=fence(NEW,'4.','3653a2b472a84b68')
old=fence(OLD,'4.','2f4e2bc8dea73e93')
pub=fence(NEW,'4-1.','0d22dd450a64a2eb')
judge=fence(NEW,'5.','fd6ab14db1e8c64b')
def put(f,s):
    f.parent.mkdir(exist_ok=True,parents=True)
    f.write_text(s,encoding='utf8')
def shim(b,n,s):
    put(b/n,'#!/bin/bash\n'+s+'\n')
    (b/n).chmod(0o755)
def call(*a,where,stdin='',ok=True,more=None):
    r=subprocess.run(a,cwd=where,env={**env,**(more or {})},input=stdin,text=True,encoding='utf-8',stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=30)
    if ok and r.returncode:raise RuntimeError(f'setup failure rc={r.returncode}')
    return r
def git(where,*args):
    return call('/usr/bin/git','-c','user.name=fixture','-c','user.email=source@example.invalid',*args,where=where).stdout.strip()
def save(w):
    git(w,'add','-A')
    git(w,'commit','-q','-m','fixture')
    return git(w,'rev-parse','HEAD')
def run(label,body):
    global env
    with tempfile.TemporaryDirectory(prefix='gvtest_') as x:
        tmp=Path(x)
        fake=tmp/'bin'
        env={'HOME':x,'PATH':str(fake)+':/usr/bin:/bin','USER':'sampleaccount','LANG':'C.UTF-8',
             'GIT_CONFIG_NOSYSTEM':'1','GIT_CONFIG_GLOBAL':'/dev/null','GIT_ALLOW_PROTOCOL':'file','TMPDIR':x,
             'GIT_TERMINAL_PROMPT':'0','GIT_AUTHOR_DATE':'2026-12-20T03:00:00Z','GIT_COMMITTER_DATE':'2026-12-20T03:00:00Z'}
        shim(fake,'git','''for token in "$@";do if [ "$token" = push ];then
        gitdir=$2; incoming=${!#}; candidate=${incoming%%:*}
        /usr/bin/git -C "$gitdir" rev-parse "$candidate^{commit}" > "$HOME/reached"
        exit 91
        fi;done
        exec /usr/bin/git "$@"''')
        shim(fake,'id','echo sampleaccount')
        shim(fake,'getent','echo "a:b:c:d:e:$HOME:z"')
        shim(fake,'tmux','exit 1')
        shim(fake,'hostname','case "$1" in -I) echo "192.0.2.42 2001:db8::42";; -s) echo samplehost;; *) echo samplehost.example.invalid;; esac')
        top=tmp/'seed'; top.mkdir()
        git(top,'init','-q','-b',B)
        paths=re.search("^PIN_PATHS='([^']+)'",judge,re.M)[1].split()
        assert len(paths)==6
        code={}
        for i,f in enumerate(paths):
            s='# synthetic placeholder\n'
            if i==1:
                s='import sys,pathlib\nassert sys.argv[1]=="v1-judge"\npathlib.Path(sys.argv[sys.argv.index("--json")+1]).write_text("{}")\nprint("mock judge")\n'
            code[f]=sha(s)
            put(top/f,s)
        pin=''.join(f'{h}  {f}\n' for f,h in code.items())
        put(top/DOC,"PIN_CODE='"+pin.rstrip()+"'\n")
        ck=sha('mock')
        put(top/LED,json.dumps({'기준_체크포인트':{'sha256':ck}}))
        put(top/(CSV+'.json'),'{}')
        put(top/(CSV+'_points.csv'),'header\n')
        for f in ['manifest.json','SHA256SUMS','00_dummy.in']:
            put(top/'db/raw/dem_req03_gb_sep_010_398866'/f,'{}\n')
        drv=code[paths[1]];rn=code[paths[0]]
        seal=json.dumps({'driver_sha256':drv,'calc':{'checkpoint_sha256':ck,'checkpoint':{'sha256':ck,'source':'loaded_calc'},'loaded_checkpoint_sha256':ck}})
        key=sha(seal)
        def card(dir,st):
            put(dir/CARD,json.dumps({'V1_기록_봉인':{'런':TAG,'봉인_sha256':key,'status':st}}))
        card(top,'active')
        put(top/OIT,key+'\n')
        sc=save(top)
        git(top,'branch',OLDB,sc)
        W=tmp/'work/wt_gbth'
        git(tmp,'clone','-q',str(top),str(W))
        job=tmp/'work/runs'/TAG
        rawin=re.search("^PIN_IN='([^']+)'",body,re.M)[1]
        body=body.replace(rawin,'\n'.join(sha('test')+'  '+row.split()[1] for row in rawin.splitlines()))
        for row in rawin.splitlines():put(job/'in'/row.split()[1],'test')
        for k,v in [('DRV_SHA',drv),('RUN_SHA',rn),('CODE_SHA',sha(pin)),('CK',ck),('VOID',"''")]:
            body,n=re.subn('^'+k+'=.*$',k+'='+v,body,flags=re.M)
            assert n==1
        put(job/'done.txt','RC=0 WALL_S=60 START=2026-12-21T01:01:01+0900 END=2026-12-21T01:02:01+0900 PREFLIGHT_RC=0 DRIVER_RC=0\n')
        put(job/'node.txt',f'commit {sc} · 드라이버 sha256 {drv}\n실행기 sha256 {rn}\n코드 사본 sha256 목록 {sha(pin)} (블록 핀 · 시작 직전 다시 대조)\nMODE=v1-run PLANE=- CPU=8 HF_HUB_OFFLINE=1\n')
        put(job/'out/v1_uma_energies.json',seal)
        put(job/'out/v1_uma_energies.json.sha256',key+'  v1_uma_energies.json\n')
        put(job/'out/progress.txt','verdict=봉인 끝\nsealed_sha256='+key+'\n')
        for f in ['chain.log','run.log','preflight.log','gates.txt','gpumem.csv','gpu_util.csv']:
            put(job/f,'sample\n')
        put(job/'out/progress.json','{}')
        res=call('bash','-c',body,where=W,ok=False)
        assert not res.returncode,('collect',res.returncode,[i[:25] for i in res.stdout.splitlines()[-5:]])
        dg=re.findall(r'DG=([0-9a-f]{64})',res.stdout)[-1]
        lr='refs/gbthv1/collect/'+ID
        assert len(git(W,'ls-tree','-r','--name-only',lr,'--',D).splitlines())==13
        put(top/'unrelated','update\n');u=save(top)
        def push_preflight(yes=''):
            return call('bash','-c',pub,where=W,stdin=yes,ok=False,more={'ID':ID,'DG':dg})
        first=push_preflight()
        assert first.returncode and not (tmp/'reached').exists()
        textcode=re.search('여덟 글자 ([a-f0-9]{8})',first.stdout)[1]
        second=push_preflight(textcode+'\n')
        assert (tmp/'reached').exists() and second.returncode
        new=(tmp/'reached').read_text().strip()
        assert git(W,'rev-parse',new+'^')==u
        assert git(W,'rev-parse',new+':'+D)==git(W,'rev-parse',lr+':'+D)
        print(label,'13 files | closed stdin refused | advanced parent | identical subtree | reached local interception')
        if label=='current':return
        (tmp/'reached').unlink()
        card(top,'revoked')
        save(top)
        refused=push_preflight(textcode+'\n')
        assert refused.returncode and 'status' in refused.stdout and not (tmp/'reached').exists()
        print(label,'new push on newer revoked card: refused')
        git(top,'fetch','-q',str(W),new)
        # Model a freshly received collection in two ephemeral local clones.
        bare=tmp/'fixtures.git'
        git(tmp,'clone','--bare','-q',str(W),str(bare))
        git(bare,'fetch','-q',str(W),new)
        git(bare,'update-ref','refs/heads/'+B,new)
        def clone(tag):
            w=tmp/tag
            git(tmp,'clone','-q','-b',B,str(bare),str(w))
            return w
        def decide(tag,wd):
            r=call('bash','-c',judge,where=wd,ok=False,more={'ID':ID,'SHA':key})
            folders=list(wd.glob(D+'_judge_*/v1_gates.json'))
            status=(r.returncode,'mock judge' in r.stdout,len(folders))
            print('§5',tag,'rc, mock_called, output_count =',status)
            return status
        assert decide('both active',clone('a'))==(0,True,1)
        # A malformed pre-existing manifest, without using any push procedure.
        # Isolated judge check. Do not infer that the current push would accept it.
        for mode in ['missing','bare_filename']:
            ext=clone(mode)
            sums=ext/D/'RAW_SHA256SUMS'
            rows=sums.read_text().splitlines()
            keep=[s for s in rows if not s.endswith('  chain.log')]
            assert len(keep)==len(rows)-1
            if mode=='bare_filename':keep.append('chain.log')
            put(sums,'\n'.join(keep)+'\n')
            git(ext,'add',D)
            git(ext,'-c','user.name=gbthv1','commit','--amend','--no-edit','-q')
            bad=git(ext,'rev-parse','HEAD')
            git(bare,'fetch','-q',str(ext),bad)
            git(bare,'update-ref','refs/heads/'+B,bad)
            if mode=='bare_filename':
                rc=[call('sha256sum','-c','--quiet',*opts,'RAW_SHA256SUMS',where=ext/D,ok=False).returncode
                    for opts in ([],['--strict'])]
                assert rc==[0,1]
                print('sha256sum missing digest: rc normal, --strict =',rc)
            assert decide('malformed fixture, '+mode,ext)==((0,True,1) if mode=='bare_filename' else (1,False,0))
            git(bare,'update-ref','refs/heads/'+B,new)
        unchanged=clone('untouched')
        change=clone('change')
        put(change/D/'chain.log','different in remote history')
        updated=save(change)
        git(bare,'fetch','-q',str(change),updated)
        git(bare,'update-ref','refs/heads/'+B,updated)
        assert decide('HEAD clean, remote folder changed',unchanged)==(0,True,1)
        assert decide('HEAD and remote folder changed',clone('fresh'))==(1,False,0)
        git(bare,'update-ref','refs/heads/'+B,new)
        older=clone('b')
        edit=clone('edit')
        card(edit,'revoked')
        upd=save(edit)
        git(bare,'fetch','-q',str(edit),upd)
        git(bare,'update-ref','refs/heads/'+B,upd)
        assert git(older,'rev-parse','HEAD')==new
        assert git(bare,'rev-parse','refs/heads/'+B)==upd
        assert decide('local active, fresh fetch revoked',older)==(0,True,1)
        assert decide('both revoked',clone('c'))==(1,False,0)
run('old',old)
run('current',collect)
