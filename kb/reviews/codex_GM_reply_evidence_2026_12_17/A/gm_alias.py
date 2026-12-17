"""Verify post-redaction source identities, branch race and Git transformations in offline fixtures."""
from pathlib import Path
import sys,json,tempfile,hashlib
src=Path(__file__).with_name('gm_collect.py').read_text().split('modes=')[0]
src=src.replace("real=t/'real';real.mkdir()","""real=t/'real';real.mkdir()
        if mode=='fakealias':
            real=t/'base'/'z'/'home';real.mkdir(parents=True)
            (t/'base/z/sub').mkdir()
            (t/'base/b').mkdir()
            (t/'base/b/c').symlink_to(t/'base/z/sub')
            mid=t/'base'/'b'/'c'/'..'/'home'
        if mode=='git_norm':put(t/'elsewhere','none')""")
src=src.replace("home.symlink_to(mid);mid.symlink_to(real)","""home.symlink_to(mid)
        if mode!='fakealias':mid.symlink_to(real)
        assert home.resolve()==real.resolve()""")
src=src.replace('        out=orig/', '''        if mode in ('fakealias','passwd_other'):
            other=t/'base/b/home' if mode=='fakealias' else t/'other_home'
            alien=other/'work/ibb_jobs'/target/'pseudo_local';alien.mkdir(parents=True)
            assert alien.resolve()!= (orig/'pseudo_local').resolve()
            prefix=str(alien)+'/'
        out=orig/''')
src=src.replace("        put(out,raw)","""        if mode=='git_norm':raw=raw.replace('\\n','\\r\\n')
        put(out,raw)""")
src=src.replace("        if mode=='failed_checker':",'''        if mode=='passwd_other':
            put(t/'bin'/'getent','#!/bin/bash\\necho stub:stub:0:1:none:$BOX/other_home:/bin/bash\\n',True)
        if mode=='failed_checker':''')
src=src.replace('            r=(d/', '''            rec['new_job_tag_in_path']=('~/work/ibb_jobs/'+target+'/pseudo_local/') in (d/out.name).read_text()
            rec['other_job_home_distinct']=mode in ('fakealias','passwd_other')
            sys.path.insert(0,str(root/'tools/wad'))
            import gb_rigid_separation as gr, gb_relax_parent_proofs as pr
            rec['consumer_pp_accept']=not gr._pp_source_reasons(str(d/out.name),str(d),str(d/(tag+'.in')))
            rec['consumer_proof_accept']=pr.redaction_accepts(gr,str(d),post.name,'OUT_SHA256',out.name,a)[0]
            if mode=='git_norm':
                # Standalone local repo, no commits and no remotes. Compare actual blob with input at index.
                gcmd=['/usr/bin/git','-c','core.autocrlf=input','-C',str(d)]
                def local(*args):return sp.run(gcmd+list(args),env=env,capture_output=True,check=True).stdout
                local('init','-q');local('add','-f','--','.')
                rec['index_equal']=local('show',':'+out.name)==(d/out.name).read_bytes()
            r=(d/''')
exec(compile(src,"fixture",'exec'))
res={m:c(m) for m in ['normal','fakealias','passwd_other','git_norm']}
# No checkouts, network operation or remote. A second concurrent fetch on MAIN writes only its transient FETCH_HEAD.
def race():
    with tempfile.TemporaryDirectory() as tmp:
        q=Path(tmp)
        opts=dict(HOME=tmp,PATH='/usr/bin:/bin',GIT_CONFIG_GLOBAL='/dev/null',GIT_CONFIG_NOSYSTEM='1',GIT_ALLOW_PROTOCOL='file')
        def git(*cmd):
            v=sp.run(['/usr/bin/git','-c','user.name=mock','-c','user.email=mock@example.invalid',*cmd],cwd=q,env=opts,capture_output=True,text=True,check=True)
            return v.stdout.strip()
        def call(*args):return git(*args)
        git('init','-q')
        put(q/'seal','same')
        git('add','seal');git('commit','-q','-m','expected')
        good=git('rev-parse','HEAD')
        put(q/'extra','unrelated')
        git('add','extra');git('commit','-q','-m','other branch descendant')
        other=git('rev-parse','HEAD')
        f=q/'.git/FETCH_HEAD'
        f.write_text(good+'\t\tfixture one\n')
        assert git('rev-parse','FETCH_HEAD')==good
        f.write_text(other+'\t\tfixture two\n')
        return {'FETCH_HEAD_is_different':git('rev-parse','FETCH_HEAD')!=good,
            'same_sealed_files':git('show',good+':seal')==git('show','FETCH_HEAD:seal'),
            'other_is_descendant':git('merge-base',good,'FETCH_HEAD')==good}
res['shared_fetch_head_simulation']=race()
print(json.dumps(res,indent=2))
if len(sys.argv)>2:Path(sys.argv[2]).write_text(json.dumps(res,indent=2)+'\n')
