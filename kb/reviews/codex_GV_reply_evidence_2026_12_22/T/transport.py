"""Offline contract regression. Linux, file-only Git. All remotes are scratch directories.
Uses complete fenced push blocks, not just a reimplementation. Test data only.
The mock inspection code is obtained in an initial EOF run, then fed to the same
fixture in a separate subprocess. No credentials, user repositories or real jobs.
"""
from pathlib import Path
import sys,os,subprocess as sp,hashlib,re,json,tempfile,shutil
root=Path(sys.argv[1] if len(sys.argv)>1 else 'source').resolve()
h=lambda b:hashlib.sha256(b).hexdigest()
def push_block(kind):
    stem='dem_req03_stage2_fetch_block_v2_2026_12_15.md' if kind=='s' else 'dem_req03_theta_v1_kgy_blocks_2026_12_16.md'
    b=(root/'kb/projects'/stem).read_bytes()
    blocks=[v.split(b'\n'+b'\x60'*3,1)[0]+b'\n' for v in b.split(b'\x60'*3+b'bash\n')[1:]]
    target=blocks[1 if kind=='s' else 2]
    assert h(target).startswith('f8f44d03466603b7' if kind=='s' else '0d22dd450a64a2eb')
    return target.decode()
def run(kind,case,tmp):
    stage=kind=='s'
    script=push_block(kind)
    home=tmp/'fakehome'
    work=home/'work'/('Yonghoon-DEM-DFT' if stage else 'wt_gbth')
    work.mkdir(parents=True)
    env={'PATH':'/usr/bin:/bin','HOME':str(home),'GIT_CONFIG_GLOBAL':'/dev/null','GIT_CONFIG_NOSYSTEM':'1',
         'GIT_ALLOW_PROTOCOL':'file','GIT_TERMINAL_PROMPT':'0','LANG':'C.UTF-8','TMPDIR':str(tmp),'PYTHONDONTWRITEBYTECODE':'1'}
    def git(*a,repo=work,fail=True,inp=None):
        z=sp.run(['git','-C',str(repo),*map(str,a)],env=env,input=inp,stdout=sp.PIPE,stderr=sp.PIPE,timeout=15)
        if fail and z.returncode:raise RuntimeError('fixture git failed '+str(z.returncode))
        return z.stdout
    def oid(*a,**k):return git(*a,**k).decode().strip()
    def write(f,data):
        q=work/f;q.parent.mkdir(exist_ok=True,parents=True);q.write_bytes(data)
    B='claude/friendly-meitner-lldvar'
    branch='refs/heads/'+B
    git('init','-q','-b',B)
    who='ibb' if stage else 'gbthv1'
    git('config','user.name',who)
    git('config','user.email',re.search(r'('+who+r'@[a-zA-Z0-9.]+)',script)[1])
    meta='db/inputs/dem_req03_gb_relax_2026_12_08/111_0.45/SHA256SUMS' if stage else 'db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json'
    ix='20261221_123400'
    nm='gbrlx111'
    job='510111'
    key=nm+'_'+job
    dst='db/raw/dem_req03_gb_relax_stage2_2026_12_15/'+key if stage else 'db/raw/dem_req03_gb_theta_v1_kgy_'+ix
    ref='refs/gbrlx/collect/'+key if stage else 'refs/gbthv1/collect/'+ix
    raw=b'{"fixture":"ok"}\n'
    spec={'런':'gbthv1_'+ix,'봉인_sha256':h(raw),'status':'active'}
    def card():return json.dumps({'V1_기록_봉인 dummy':spec},ensure_ascii=False).encode()+b'\n'
    seal=h(b'input').encode()+b'  fixture.in\n'
    write(meta,seal if stage else card())
    git('add','-A');git('commit','-qm','base')
    base=oid('rev-parse','HEAD')
    A=tmp/'read.git';B2=tmp/'other.git'
    git('clone','--bare','-q',work,A)
    git('remote','add','origin',A)
    if case in ('different_push_destination','two_push_destinations'):
        git('clone','--bare','-q',A,B2)
        if case=='two_push_destinations':git('remote','set-url','--push','--add','origin',A)
        git('remote','set-url','--push','--add','origin',B2)
    data={'done.txt':b'RC=0 WALL_S=1\n','run.log':b'complete\n'}
    if stage:
        data['SHA256SUMS']=seal
        data['03_gb_relax.out']=b'fixture\n'
        msg='DEM 03 stage 2: '+job+' '+nm+' job folder raw (RC=0, home path redacted, redaction proof 0)'
    else:
        data['v1_uma_energies.json']=raw
        data['progress.json']=b'{}\n'
        names=dict(re.findall(r'(M[23])="([^"]+)"',script))
        msg='DEM 03 theta V1 (kgy RTX 3090): UMA single-point seal and run records (run '+ix+', home path redacted)\n\n'+names['M2']+'\n\n'+names['M3']
    if case=='literal_in_unshown_file':
        if stage:data['03_gb_relax.out']=b'machine 192.0.2.17\n'
        else:data['progress.json']=b'{"machine":"192.0.2.17"}\n'
    if case=='raw_mismatch':
        data['RAW_SHA256SUMS']=b'partial\n'
    else:
        data['RAW_SHA256SUMS']=''.join(h(b)+'  '+n+'\n' for n,b in sorted(data.items())).encode()
    for k,v in data.items():write(dst+'/'+k,v)
    git('add','-A');git('commit','-qm',msg)
    local=oid('rev-parse','HEAD')
    git('update-ref',ref,local)
    dig=h(git('ls-tree','-r','--full-tree',local,'--',dst))
    git('switch','-q','-c','scratch',base)
    if case in ('tip_advance','changed_seal','folder_exists','changed_pair','advance_during_push'):
        if case=='changed_pair':
            spec['봉인_sha256']=h(b'replacement');write(meta,card())
        if case=='changed_seal':
            spec['status']='revoked';write(meta,b'changed\n' if stage else card())
        if case=='folder_exists':write(dst+'/preexisting.txt',b'old\n')
        write('elsewhere',b'new\n');git('add','-A');git('commit','-qm','advance')
        if case=='advance_during_push':
            # Advance this temporary branch between the tip check and the local transport.
            ahead=oid('rev-parse','HEAD')
            git('push','-q',A,'HEAD:refs/heads/other')
            env.update(AREPO=str(A),DEST=branch,ADVANCE=ahead,BEFORE=base)
            script='''git(){
    if [ "$3" = push ]; then
        command git -C "$AREPO" update-ref "$DEST" "$ADVANCE" "$BEFORE" || return 47
    fi
    command git "$@"
}
'''+script
        else:git('push','-q',A,'HEAD:'+branch)
    tip=oid('rev-parse',branch,repo=A)
    if case=='ref_cleanup_failure':(work/'.git'/(ref+'.lock')).write_bytes(b'')
    if stage:script=script.replace('N=FILL_JOB_NAME; J=FILL_JOBID; D=FILL_DIGEST','N='+nm+'; J='+job+'; D='+dig)
    else:env.update(ID=ix,DG=dig)
    def invoke(stdin):
        z=sp.run(['bash','--noprofile','--norc','-c',script],input=stdin,cwd=tmp,env=env,stdout=sp.PIPE,stderr=sp.STDOUT,timeout=25)
        return z.returncode,z.stdout.decode(errors='replace')
    eof,out=invoke(b'')
    assert eof and oid('rev-parse',branch,repo=A)==tip
    m=re.search(r'여덟 글자 ([a-f0-9]{8}) ',out)
    if case=='raw_mismatch':assert not m
    elif not m:raise RuntimeError('missing fixture prompt '+kind+' '+case)
    rc,log=invoke((m[1]+'\n').encode()) if m else (eof,out)
    tip2=oid('rev-parse',branch,repo=A)
    if case=='advance_during_push':
        assert tip2==ahead and rc!=0 and 'stale info' in log
        assert oid('rev-parse',ref)==local
        print(json.dumps(dict(track=kind,case=case,rc=rc,lease_refused=True,concurrent_commit_kept=True,local_ref_left=True),sort_keys=True),flush=True)
        return
    def changed(remote,old):
        x=oid('rev-parse',branch,repo=remote)
        if x==old:return False
        assert oid('rev-parse',x+'^',repo=remote)==old
        assert oid('rev-parse',x+':'+dst,repo=remote)==oid('rev-parse',local+':'+dst)
        return True
    left=bool(oid('rev-parse','--verify','-q',ref,fail=False))
    result=dict(track=kind,case=case,prompt=bool(m),eof_stopped=bool(eof),rc=rc,read_repo_advanced=changed(A,tip),
                other_repo_advanced=changed(B2,base) if B2.exists() else False,local_ref_left=left,
                literal_in_view=('192.0.2.17' in out) if case=='literal_in_unshown_file' else None,
                states_push_failure=('push 실패' in log) if case=='ref_cleanup_failure' else None)
    a,b=result['read_repo_advanced'],result['other_repo_advanced']
    assert a==(case in ('clean','tip_advance','two_push_destinations','ref_cleanup_failure','literal_in_unshown_file'))
    assert b==(case in ('different_push_destination','two_push_destinations'))
    if case=='literal_in_unshown_file':assert not result['literal_in_view']
    assert bool(rc)==left
    print(json.dumps(result,sort_keys=True),flush=True)
    assert (case in ('raw_mismatch','changed_seal','changed_pair','folder_exists','ref_cleanup_failure'))==bool(rc)
for k in ['s','t']:
    for name in ['clean','tip_advance','changed_seal','folder_exists','raw_mismatch',
                 'different_push_destination','two_push_destinations','ref_cleanup_failure','literal_in_unshown_file','advance_during_push']+(['changed_pair'] if k=='t' else []):
        with tempfile.TemporaryDirectory() as td:run(k,name,Path(td))
