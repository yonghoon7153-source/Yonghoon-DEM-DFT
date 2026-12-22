"""Offline GV P3/P5. Usage: python3 -IB S/stage2_checks.py SOURCE_1957613ef SOURCE_39c993af3
Uses disposable Git without remotes. All transport and scheduler calls are stubs.
Only placeholders and the synthetic input pin change. Two size cases also
scale the cap to 4096 bytes (4097-byte synthetic log). No job or real push.
"""
import hashlib, os, re, subprocess as sp, sys, tempfile, json
from pathlib import Path

def sha(b):return hashlib.sha256(b).hexdigest()
def read(tree,heading,expect):
    doc=(Path(tree)/'kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md').read_bytes().decode()
    block=doc.split('\n## '+heading+'\n',1)[1].split(chr(96)*3+'bash\n',1)[1].split(chr(96)*3,1)[0]
    assert sha(block.encode()).startswith(expect),(expect,sha(block.encode()))
    return block
current=read(sys.argv[1],'블록','31e07e2d44790a0e')
previous=read(sys.argv[2],'블록','b940f561ac8b974b')
push=read(sys.argv[1],'push 블록','f8f44d03466603b7')
job='510111'
name='gbrlx111'
ref='refs/gbrlx/collect/'+name+'_'+job
dst='db/raw/dem_req03_gb_relax_stage2_2026_12_15/'+name+'_'+job
sub='db/inputs/dem_req03_gb_relax_2026_12_08/111_0.45'
template=next(x for x in current.splitlines() if 'gbrlx111) I=' in x)
pin=re.search(r'111_0[.]45; EXP=([0-9a-f]{64})',template).group(1)
runtime=re.search('RT=([a-f0-9]{64})',current).group(1)
wrapper=r'''
squeue(){ return 0; }
sacct(){ echo ok; }
hostname(){ echo example.invalid; }
getent(){ return 1; }
find(){
  case "$FAILURE" in
    size_error) if [[ " $* " = *" -size "* ]];then echo fail > "$HOME/triggered"; return 7; fi;;
    skipped_error) if [[ " $* " = *" %f(%y)"* ]];then echo fail > "$HOME/triggered"; return 7; fi;;
    raw_error) if [[ "$PWD" == "$G" && " $* " = *" -printf "* ]];then echo fail > "$HOME/triggered"; return 7; fi;;
  esac
  command find "$@"
}
git(){
  case "$3" in
    ls-files) if [[ "$FAILURE" == list_error && "$4" == -z ]]; then echo fail > "$HOME/triggered"; return 7; fi;;
    fetch) command git -C "$2" update-ref "$(printf '%s' "$6" | cut -d: -f2)" HEAD; return;;
    ls-remote) printf '%s\t%s\n' "$(command git -C "$2" rev-parse HEAD)" "$5"; return;;
    push) printf '%s\n' "$@" > "$HOME/asked"; return 42;;
  esac
  command git "$@"
}
'''
def run(case):
    with tempfile.TemporaryDirectory() as td:
        home=Path(td)
        main=home/'work/Yonghoon-DEM-DFT'
        main.mkdir(parents=True)
        jd=home/'work/ibb_jobs'/(name+'_'+job)
        jd.mkdir(parents=True)
        env=dict(PATH='/usr/bin:/bin',LANG='C.UTF-8',HOME=td,USER='exampleuser',FAILURE=case,GIT_CONFIG_NOSYSTEM='1',GIT_ALLOW_PROTOCOL='',GIT_NO_LAZY_FETCH='1',GIT_TERMINAL_PROMPT='0')
        def git(*args):
            return sp.check_output(['git',*args],env=env,cwd=main,stderr=sp.PIPE)
        def call(blk,stdin=''):
            x=sp.run(['bash','-c',wrapper+'\n'+blk.replace('FILL_JOB_NAME',name).replace('FILL_JOBID',job)],cwd=home,env=env,capture_output=True,input=stdin.encode())
            if '--debug' in sys.argv:print((x.stdout+x.stderr).decode(),file=sys.stderr)
            return x.returncode,x.stdout.decode()
        git('init','-q')
        git('config','user.name','tester')
        git('config','user.email','fixture@example.invalid')
        inp=b'ATOMIC_SPECIES\nLi 7 fake.UPF\n\n'
        pseudo=b'fixture\n'
        sums=(sha(inp)+'  03_gb_relax.in\n').encode()
        pp=(sha(pseudo)+'  fake.UPF\n').encode()
        out=('PseudoPot. # 1 for Li read from file:\n'+str(jd)+'/pseudo_local/fake.UPF\n').encode()
        receipt=('STEP=03_gb_relax\nRC=0\nIN_SHA256='+sha(inp)+'\nPP_SHA256='+sha(pp)+'\nOUT_SHA256='+sha(out)+'\nRUNTIME_SHA256='+runtime+'\n').encode()
        stuff={'03_gb_relax.in':inp,'03_gb_relax.out':out,'03_gb_relax.receipt':receipt,'manifest.json':b'{}\n',
               'SHA256SUMS':sums,'PSEUDO_SHA256':pp,'done.txt':b'RC=0 WALL_S=4\n','chain.log':b'end\n'}
        if case.startswith('size_'):stuff['chain.log']=b'x'*4096+b'\n'
        if case=='old_bad_char':stuff['chain.log']='café\n'.encode()
        if case=='nonjson':stuff['manifest.json']=b'bad'
        for n,b in stuff.items():(jd/n).write_bytes(b)
        (jd/'pseudo_local').mkdir()
        (jd/'pseudo_local/fake.UPF').write_bytes(pseudo)
        (main/sub).mkdir(parents=True)
        seal=main/sub/'SHA256SUMS'
        seal.write_bytes(sums)
        def commit():
            git('add','.')
            git('commit','-qm','fixture')
            return git('rev-parse','HEAD').decode().strip()
        parent=commit()
        block=(previous if case.startswith('old') else current).replace(pin,sha(sums))
        if case.startswith('size_'):block=block.replace('CAP=52428800','CAP=4096')
        rc,log=call(block)
        trig=(home/'triggered').exists()
        exists=bool(git('for-each-ref',ref))
        result=dict(case=case,collect_rc=rc,local_ref=exists,worktree_remains=(home/'work'/('wt_fetch'+job)).exists(),injected=trig)
        if not exists:
            assert case in ('size_control','raw_error','nonjson') and rc!=0
            assert result['worktree_remains']==(case=='raw_error')  # step 5 stop is documented
            return result
        assert rc==0
        record=git('show',ref+':'+dst+'/collect_'+job+'.txt').decode()
        result['lists_pseudo_dir']='pseudo_local(d)' in record
        if case.endswith('_error'):
            assert trig
            if case=='size_error':result.update(cap=4096,committed_bytes=len(git('show',ref+':'+dst+'/chain.log')))
        d=sha(git('ls-tree','-r','--full-tree',ref,'--',dst))
        assert 'D='+d in log
        if case not in ('old_same',):
            (main/'more.txt').write_text('another session\n')
            if case=='old_seal_changed':seal.write_text('new version\n')
            if case=='old_folder_exists':
                (main/dst).mkdir(parents=True)
                (main/dst/'other.txt').write_text('other data\n')
            tip=commit()
        else:tip=parent
        blk=push.replace('FILL_DIGEST',d)
        rc,log=call(blk)
        assert rc!=0 and not (home/'asked').exists()
        if case=='old_bad_char':
            assert 'U+00E9' in log
            result['reason']='U+00E9'
            return result
        code=re.search('여덟 글자 ([0-9a-f]{8}) ',log).group(1)
        rc,log=call(blk,code+'\n')
        called=(home/'asked').exists()
        result['reached_push_stub']=called
        assert rc!=0 and called==(case not in ('old_seal_changed','old_folder_exists'))
        if called:
            req=(home/'asked').read_text().splitlines()
            selected=req[-1].split(':')[0]
            result['tree_identical']=sha(git('ls-tree','-r','--full-tree',selected,'--',dst))==d
            result['direct_parent']=git('rev-parse',selected+'^').decode().strip()==tip
            assert result['tree_identical'] and result['direct_parent']
        assert git('for-each-ref',ref)
        return result
for case in ['old_same','old_advanced','old_seal_changed','old_folder_exists','old_bad_char','new_advanced','raw_error','nonjson','size_control','size_error','skipped_error','list_error']:
    print(json.dumps(run(case),sort_keys=True),flush=True)
# Check the exact unmodified size line at the real cap without moving large data.
size_line=next(line for line in current.splitlines() if 'BIG=$(cd' in line).strip().removeprefix('&& ').rstrip('\\').strip()
cap=int(re.search('CAP=([0-9]+)', current).group(1))
for failure in ('none','size_error'):
    with tempfile.TemporaryDirectory() as td:
        with open(Path(td)/'chain.log','wb') as f:f.truncate(cap+1)
        env=dict(PATH='/usr/bin:/bin',LANG='C.UTF-8',HOME=td,S=td,FAILURE=failure,CAP=str(cap))
        out=sp.run(['bash','-c',wrapper+'\n'+size_line],cwd=td,env=env,capture_output=True)
        assert (out.returncode==0)==(failure=='size_error')
        print(json.dumps(dict(case='unscaled_size_line_'+failure,cap=cap,bytes=cap+1,line_rc=out.returncode),sort_keys=True))
