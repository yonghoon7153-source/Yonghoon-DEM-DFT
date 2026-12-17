"""GM 951ee1440. Offline synthetic 111 on pinned input files, fake Git/Slurm only.
Usage: Linux, python3 -B gm_collect.py path_to_source [report.json]."""
import tempfile,hashlib,json,re,shutil,sys,subprocess as sp
from pathlib import Path
root=Path(sys.argv[1]).resolve()
doc=root/"kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md"
h=lambda b:hashlib.sha256(b).hexdigest()
sha=lambda f:h(f.read_bytes())
body=doc.read_text(encoding="utf-8").split("\x60\x60\x60bash\n",1)[1].split("\x60\x60\x60",1)[0]
assert h(body.encode()).startswith('1ded8b1bda8c7329') or h(body.rstrip("\n").encode()).startswith('1ded8b1bda8c7329')
inputs=root/'db/inputs/dem_req03_gb_relax_2026_12_08/111_0.45'
assert sha(inputs/'SHA256SUMS')=='42f4aa1e56ef222b345bfd722c134055554ad23b773718bbd98621d7d7f1f4c2'
body=body.replace('N=FILL_JOB_NAME; J=FILL_JOBID','N=gbrlx111; J=555555')
rt=re.search("RT=([a-f0-9]{64})",body)[1]
gitstub=r'''#!/bin/bash
case " $* " in
 *" fetch "*)
  echo "$*" | awk '{print $NF}' > "$BOX/fetched"
  if [ "$MODE" = live_change ]; then echo CHANGED >> "$ORIG/01_rigid_d08p00.out"; fi
  if [ "$MODE" = live_pp ]; then echo CHANGED >> "$ORIG/pseudo_local/pp"; fi
  if [ "$MODE" = transient ]; then
    cp "$ORIG/01_rigid_d08p00.out" "$BOX/prev"
    echo CHANGED >> "$ORIG/01_rigid_d08p00.out"
  fi
  ;;
 *" show "*) cat "$ORIG/SHA256SUMS";;
 *" cat-file "*) exit 1;;
 *" worktree add "*) if [ "$MODE" = transient ]; then mv "$BOX/prev" "$ORIG/01_rigid_d08p00.out"; fi;;
 *" diff --cached --name-only "*) find "$DST_TEST" -type f -printf "%f\n";;
 *" commit "*)
  for k in GIT_AUTHOR_NAME GIT_AUTHOR_EMAIL GIT_COMMITTER_NAME GIT_COMMITTER_EMAIL;do
    if printenv "$k" >/dev/null; then touch "$BOX/bad_author";fi
  done
  ;;
 *" log -1 --format=%an "*) echo 'ibb <ibb@localhost> ibb <ibb@localhost>';;
 *" push "*) echo "$*" | awk '{print $NF}' > "$BOX/mock_push";;
 *" worktree remove "*) touch "$BOX/removed";;
esac
exit 0
'''
def put(f,s,isprog=False):
    f.parent.mkdir(exist_ok=True,parents=True)
    f.write_text(s,encoding='utf-8')
    if isprog:f.chmod(0o755)
def c(mode):
    with tempfile.TemporaryDirectory() as tmp:
        t=Path(tmp)
        home=t/'logical#home'
        mid=t/'alias';real=t/'real';real.mkdir()
        home.symlink_to(mid);mid.symlink_to(real)
        target="gbrlx111_555555"
        orig=real/"work/ibb_jobs"/target
        wt=real/"work/wt_fetch555555";d=wt/"db/raw/dem_req03_gb_relax_stage2_2026_12_15"/target
        if mode=='leftover':put(wt/'saved','do not discard')
        shutil.copytree(inputs,orig)
        put(orig/'done.txt','RC=0 WALL_S=1\n')
        put(orig/'pseudo_local/pp','fake\n')
        pp=orig/'PSEUDO_SHA256';put(pp,sha(orig/'pseudo_local/pp')+'  pp\n')
        name='testacct';host='head-12.node.invalid'
        tag='01_rigid_d08p00'
        prefix=f"{mid}/work/ibb_jobs/{target}/pseudo_local/"
        if mode=='otherjob':prefix=prefix.replace(target,'gbrlx111_444444')
        out=orig/(tag+'.out')
        raw=''.join(f" PseudoPot.  # {i} for {k} read from file:\n {prefix}{k}.UPF\n" for i,k in enumerate(['Li','Cl','P','S'],1))
        put(out,raw)
        post=orig/(tag+'.receipt')
        a=sha(out)
        put(post,f"STEP={tag}\nRC=0\nIN_SHA256={sha(orig/(tag+'.in'))}\nPP_SHA256={sha(pp)}\nOUT_SHA256={a}\nRUNTIME_SHA256={rt}\n")
        extra={'alias':str(mid)+'/work/x','ip4':'192.0.2.91','ip6':'[2001:db8::cd:33]:22','alias_badprefix':str(home)+'_other/foo',
               'acct':'prefix_'+name+'_backup','hostname':host,'upper':host.upper(),'compute':'gpu-node-38','adjacent':str(home)+'@backup/x',
               'dot_ip':'192.0.2.91.','email':name+'@'+host,'ipv6raw':'2001:db8:33::ac:123','ip6file':'2001:db8:33::ac:123',
               'four_part':'Open MPI v4.1.6.0','cuda_version':'CUDA 12.4.1', 'driver':'nvidia 535.183.01','qe':'Quantum ESPRESSO 7.4.1'}
        if mode=='filename':put(orig/(name+'_ignore.txt'),"hello")
        if mode in extra: put(orig/('node.txt' if mode=='compute' else 'run.log'),extra[mode]+'\n')
        if mode=='ip6file':put(orig/(extra[mode]+'.txt'),"hello")
        for prog,code in {'git':gitstub,'squeue':'exit 0','hostname':"echo "+host,'sacct':'echo mock','getent':'echo stub:stub:0:1:none:$HOME:/bin/bash'}.items():
            put(t/'bin'/prog,code if prog=='git' else '#!/bin/bash\n'+code+'\n',True)
        if mode=='failed_checker':
            put(t/'bin'/'python3','#!/bin/bash\ncase "$3" in check) exit 2;; esac\nexec /usr/bin/python3 "$@"\n',True)
        env=dict(HOME=str(home)+'/',PATH=str(t/'bin')+':/usr/bin:/bin',LANG='C.UTF-8',TMPDIR=tmp,
                 USER=name,GIT_ALLOW_PROTOCOL='file',BOX=tmp,DST_TEST=str(d),MODE=mode,ORIG=str(orig),
                 GIT_AUTHOR_NAME='acc',GIT_COMMITTER_NAME='acc',GIT_AUTHOR_EMAIL='a@example.invalid',GIT_COMMITTER_EMAIL='a@example.invalid')
        e=sp.run(['/bin/bash','--noprofile','--norc','-c',body],cwd=tmp,env=env,capture_output=True,text=True,timeout=15)
        rec={'rc':e.returncode,'mock_push':(t/'mock_push').is_file()}
        if mode=='normal' and not rec['mock_push']:raise RuntimeError(e.stdout[-320:]+e.stderr[-320:])
        if mode=='leftover':rec.update(saved=(wt/'saved').is_file(),removed=(t/'removed').is_file())
        if d.is_dir():
            r=(d/'redaction_proof.txt').read_text()
            rec.update(matches_first_snapshot=(d/out.name).read_text()==raw.replace(str(mid),'~'),
                       bound_proved=('raw='+a+' red='+sha(d/out.name) in r),
                       git_env_cleared=not (t/'bad_author').exists(), 
                       raw_ok=sp.run(['sha256sum','-c','--quiet','RAW_SHA256SUMS'],capture_output=True,cwd=d,env=env).returncode==0,
                       pp_live_bad='PP_LOCAL=bad' in (d/'collect_555555.txt').read_text())
            if mode in extra:rec['marker_present']=any(extra[mode] in x.read_text() or extra[mode] in x.name for x in d.iterdir())
            if mode=='normal':
                rec.update(fetch=(t/'fetched').read_text().strip(),push=(t/'mock_push').read_text().strip())
        if not rec['mock_push']:rec['last_phase']=re.findall('^== (.)',e.stdout,re.M)[-1:]
        return rec
modes='normal transient live_change live_pp alias ip4 ip6 ipv6raw ip6file dot_ip hostname upper compute alias_badprefix adjacent acct filename email failed_checker leftover otherjob four_part cuda_version driver qe'.split()
report={'doc_sha256':sha(doc),'sealed_input':sha(inputs/'SHA256SUMS'),'modes':{m:c(m) for m in modes}}
print(json.dumps(report,indent=2))
if len(sys.argv)>2:Path(sys.argv[2]).write_text(json.dumps(report,indent=2)+'\n')
