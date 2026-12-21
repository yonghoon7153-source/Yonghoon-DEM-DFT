"""Offline replay of the unmodified GU push bodies in disposable file-only repositories.
Check an intervening branch change after verification but just before the final push."""
from pathlib import Path
import json, tempfile, hashlib,re,os,subprocess,sys
base=Path(sys.argv[1]).resolve()/'kb/projects'
branch='claude/evac-2026-12-16'
ref='refs/heads/'+branch
def block(glob,i,h):
    raw=next(base.glob('dem_req03_'+glob+'*.md')).read_text()
    b=re.findall(r'^\x60\x60\x60bash\n(.*?)^\x60\x60\x60',raw,re.M|re.S)[i]
    assert hashlib.sha256(b.encode()).hexdigest().startswith(h)
    return b
docs={'A':block('stage2_fetch_block',1,'b0903319a929267e'),'T':block('theta_v1_kgy_block',2,'c0e6cc973a3afdec')}
def trial(tag,which):
    a=tag=='A'
    b=docs[tag]
    i='20261221_063048'
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        w=d/'work'/('Yonghoon-DEM-DFT' if a else 'wt_gbth')
        dest='db/raw/dem_req03_gb_relax_stage2_2026_12_15/gbrlx111_123' if a else 'db/raw/dem_req03_gb_theta_v1_kgy_'+i
        cr='refs/gbrlx/collect/gbrlx111_123' if a else 'refs/gbthv1/collect/'+i
        bare=d/'offline.git'
        w.mkdir(parents=True)
        env=dict(PATH='/usr/bin:/bin',LANG='C.UTF-8',HOME=tmp,GIT_CONFIG_NOSYSTEM='1',GIT_CONFIG_GLOBAL='/dev/null',GIT_ALLOW_PROTOCOL='file',GIT_TERMINAL_PROMPT='0')
        def git(*args,wd=w,raw=False,ok=True):
            r=subprocess.run(['/usr/bin/git','-C',wd,*args],env=env,capture_output=True,check=ok)
            return r.stdout if raw else r.stdout.decode().strip()
        git('init','-q')
        git('init','-q','--bare',bare)
        git('remote','add','origin',bare)
        user='ibb' if a else 'gbthv1'
        git('config','user.name',user)
        git('config','user.email',user+'@localhost')
        def make(name,txt,message):
            f=w/name
            f.parent.mkdir(parents=True,exist_ok=True)
            f.write_text(txt+'\n')
            git('add','-A')
            git('commit','-qm',message)
            return git('rev-parse','HEAD')
        root=make('record','base','earlier commit')
        p=make('shared.txt','registered','registration commit')
        git('push','-q','origin',p+':'+ref)
        other=make('parallel','unrelated','other commit')
        git('push','-q','origin',other+':refs/heads/parallel')
        git('checkout','--detach','-q',p)
        msg='DEM 03 stage 2: 123 gbrlx111 job folder raw (RC=0, home path redacted, redaction proof 0)' if a else '\n\n'.join(x.replace('$ID',i) for x in re.findall(r'M[123]="([^"]+)"',b))
        if which=='outside':(w/'stray').write_text('stray\n')
        c=make(dest+'/done.txt','RC=0 WALL_S=10',msg)
        git('update-ref',cr,c)
        def digest(rev,wd=w):
            return hashlib.sha256(git('ls-tree','-r','--full-tree',rev,'--',dest,raw=True,wd=wd)).hexdigest()
        dg=digest(c)
        if which=='wrong_digest':dg='0'*64
        if a:b=b.replace('N=FILL_JOB_NAME; J=FILL_JOBID; D=FILL_DIGEST','N=gbrlx111; J=123; D='+dg)
        else:b='ID='+i+' DG='+dg+'\n'+b
        if which.endswith('_cas'):
            b=b.replace('push --no-follow-tags origin','push --no-follow-tags --force-with-lease="refs/heads/$B:$'+('T' if a else 'U')+'" origin')
        # Change only the isolated bare branch, at the shell boundary immediately
        # before git would contact origin. The delegated git still uses file:// only.
        proxy=d/'git'
        proxy.write_text("""#!/bin/bash
if [[ $3 == push ]]; then
  touch "$HOME/called"
  case "$CASE" in
    rewind*) /usr/bin/git -C "$HOME/offline.git" update-ref "$HD" "$BEFORE" "$WAS" || exit 4 ;;
    advance*) /usr/bin/git -C "$HOME/offline.git" update-ref "$HD" "$PAR" "$WAS" || exit 4 ;;
    deleted*) /usr/bin/git -C "$HOME/offline.git" update-ref -d "$HD" "$WAS" || exit 4 ;;
  esac
fi
exec /usr/bin/git "$@"
""")
        proxy.chmod(0o755)
        env.update(PATH=tmp+':'+env['PATH'],BEFORE=root,HD=ref,WAS=p,PAR=other,CASE=which)
        run=subprocess.run(['bash','--noprofile','--norc'],input=b.encode(),env=env,cwd=w,capture_output=True)
        new=git('rev-parse','-q','--verify',ref,wd=bare,ok=False)
        return dict(rc=run.returncode,called=(d/'called').exists(),ref_kept=bool(git('rev-parse','--verify','-q',cr,ok=False)),
            tip={c:'collected',root:'earlier',p:'parent',other:'parallel','':'absent'}.get(new,'other'),
            same_collection_tree=bool(new and digest(new,bare)==digest(c)))
cases=['normal','outside','wrong_digest','advance','rewind','deleted','rewind_cas','deleted_cas','normal_cas']
res={tag:{c:trial(tag,c) for c in cases} for tag in docs}
print(json.dumps(res,indent=2))
for r in res.values():
    assert all(r[k]['rc']==0 and r[k]['same_collection_tree'] for k in ['normal','normal_cas'])
    assert all(r[k]['rc']!=0 and r[k]['ref_kept'] for k in ['outside','wrong_digest','advance','rewind_cas','deleted_cas'])
