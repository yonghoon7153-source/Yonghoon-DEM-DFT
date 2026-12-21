"""Only GU history predicates §2/4, no submit or collection. Use python3 -IB T/history.py GU_SOURCE"""
from pathlib import Path
import hashlib, json, os, re, shutil, subprocess, sys, tempfile

root = Path(sys.argv[1]).resolve()
docs = root/'kb/projects'
def fences(filename):
    doc = (docs/filename).read_text()
    return re.findall(r'^`{3}bash\n(.*?)^`{3}', doc, re.S | re.M)

sub, col, ps, jud = fences('dem_req03_theta_v1_kgy_blocks_2026_12_16.md')


digest = lambda b: hashlib.sha256(b).hexdigest()
assert [digest(x.encode())[:16] for x in (sub,col,ps,jud)] == [
    '801c2c20fc9261da','2f4e2bc8dea73e93','c0e6cc973a3afdec','86ec08ab97ef187c']
vid, vsha = re.search(r"^VOID='(gbthv1_\d+_\d+) ([a-f0-9]{64})'",sub,re.M).groups()
fixture = b'{"fixture":"void"}\n'
vfake = digest(fixture)

fromto = lambda text,a,b: text[text.index(a):text.index(b,text.index(a))]
def guard(block,stop):
    v=re.search(r"^VOID='[^']*'",block,re.M).group(0).replace(vsha,vfake)
    assert vfake in v
    ifs=fromto(block,"( IFS=$'",' && ST=' if block is sub else ' && TD=')
    tests=fromto(block," && h64()",stop)
    assert not any(cmd in tests for cmd in ('git ','kill ','/proc','new-session','--run '))
    return v+'\n'+ifs+tests+' && true )\n'
submit=guard(sub,' && echo "== ②')
collect=guard(col,' && { ! tmux has-session')

mocks = r"""
tmux() { return 1; }
grep() {
  case "$CASE:$*" in
    grep_error_done:*done.txt*|grep_error_progress:*out/progress.txt*) return 2;;
  esac
  command grep "$@"
}
sha256sum() {
  if [[ $CASE = sum_short ]]; then printf "abcd  -\n"; return 0; fi
  if [[ $CASE = sum_long ]]; then printf "%070d  -\n" 0; return 0; fi
  command sha256sum "$@"
  if [[ "$CASE" = sum_error ]]; then return 2; fi
  return 0
}
"""
history='gbthv1_20261218_090711'
target='gbthv1_20261221_063048'
case_names = """
stop_2 caller_ifs caller_errexit_pipefail
void_missing void_seal_missing void_changed void_seal_link void_out_link void_dir_link
other_sealed other_sealed_noglob other_sealed_globignore other_sealed_unlistable
other_sealed_out_inaccessible
other_done_0 other_progress other_sidecar other_sidecar_dangling
other_done_0_noglob other_done_0_globignore other_done_0_second_line
progress_unreadable progress_fifo done_fifo progress_dangling progress_dir done_dir
grep_error_done grep_error_progress sum_error other_sealed_readonly_globignore
other_sealed_ifs other_sealed_failglob other_sealed_nullglob other_sealed_globignorefail
other_sealed_broken_dir other_sealed_broken_out
other_failure_padded_rc sum_short sum_long
""".split()
def snapshot(home):
    return {p.relative_to(home): (p.lstat().st_mode,p.lstat().st_size,p.lstat().st_mtime_ns,
             os.readlink(p) if p.is_symlink() else digest(p.read_bytes()) if p.is_file() else '')
            for p in home.rglob('*')}
def trial(case):
    with tempfile.TemporaryDirectory() as td:
        base=Path(td)
        tools=base/'tools'
        tools.mkdir()
        for utility in 'tr sed cut wc head grep sha256sum readlink basename'.split():
            (tools/utility).symlink_to(shutil.which(utility))
        home=base/'home'
        runs=home/'work/runs'
        seal='out/v1_uma_energies.json'
        void=runs/vid
        if case!='void_missing':
            (void/'out').mkdir(parents=True)
            (void/'done.txt').write_text('RC=0 WALL_S=1\n')
            if case!='void_seal_missing':
                (void/seal).write_bytes(b'other\n' if case=='void_changed' else fixture)
            links={'void_dir_link':void,'void_out_link':void/'out','void_seal_link':void/seal}
            if case in links:
                item=links[case]
                item.rename(base/'saved')
                item.symlink_to(base/'saved')
        hist=runs/history
        hist.mkdir(parents=True)
        if case!='stop_2': (hist/'out').mkdir()
        rc='RC=2 WALL_S=1\n'
        if case.startswith(('other_sealed','other_sidecar')) or case in ('other_progress','progress_unreadable'):
            rc='RC=4 WALL_S=1\n'
        if case=='other_done_0_second_line':
            rc+='RC=0 WALL_S=1\n'
        elif case=='other_failure_padded_rc':rc='RC=00 WALL_S=1\n'
        elif case.startswith('other_done_0') or case=='grep_error_done':
            rc='RC=0 WALL_S=1\n'
        (hist/'done.txt').write_text(rc)
        (hist/'STOPPED.txt').write_text('STOP: fixture\n')
        if case=='stop_2':
            for name in ('gates.txt','run.pid','chain.log'): (hist/name).write_text('fixture\n')
        if case.startswith('other_sealed'):
            (hist/seal).write_bytes(b'{"fixture":"other"}\n')
        if case in ('other_progress','progress_unreadable','grep_error_progress'):
            (hist/'out/progress.txt').write_text('verdict=봉인 끝\n')
        if case=='progress_fifo':os.mkfifo(hist/'out/progress.txt')
        if case=='done_fifo':
            (hist/'done.txt').unlink()
            os.mkfifo(hist/'done.txt')
        if case=='done_dir':
            (hist/'done.txt').rename(base/'saved_done')
            (hist/'done.txt').mkdir()
        if case=='progress_dir':
            (hist/'out/progress.txt').mkdir()
        if case=='progress_dangling':
            (hist/'out/progress.txt').symlink_to(base/'absent')
        if case=='other_sealed_broken_dir': (runs/'gbthv1_broken').symlink_to(base/'absent')
        if case=='other_sealed_broken_out': (runs/'gbthv1_broken/out').parent.mkdir(); (runs/'gbthv1_broken/out').symlink_to(base/'absent')
        if case=='other_sidecar':
            (hist/(seal+'.sha256')).write_text('stand-in\n')
        if case=='other_sidecar_dangling':
            (hist/(seal+'.sha256')).symlink_to(base/'absent')
        opt={'caller_ifs':"IFS=$'\\n\\t'",'caller_errexit_pipefail':'set -eo pipefail',
             'pgrep_error_pipefail':'set -o pipefail'}.get(case,':')
        if case.endswith('_noglob'): opt='set -f'
        if case.endswith('_globignore'):
            opt='GLOBIGNORE="'+':'.join(str(hist)+suffix for suffix in ('','/','/'+seal))+'"'
        if case.endswith('readonly_globignore'):opt='readonly '+opt
        if case.endswith('_failglob'):opt='shopt -s failglob'
        if case.endswith('_nullglob'):opt='shopt -s nullglob'
        if case=='other_sealed_globignorefail':opt='GLOBIGNORE=*; shopt -s failglob'
        if case=='other_sealed_ifs':opt="IFS=$'\\n\\t'"
        # Remove DAC overrides only inside a child process for permission tests.
        perms={'other_sealed_unlistable':(runs,0o300),
               'other_sealed_out_inaccessible':(hist/'out',0),
               'progress_unreadable':(hist/'out/progress.txt',0)}
        def call(code):
            command=['/bin/bash','--norc','--noprofile','-c',mocks+'\n'+opt+'\n'+code]
            env=dict(HOME=str(home),PATH=str(tools),CASE=case,FIXTURE=str(base),LANG='C.UTF-8')
            before=snapshot(home)
            if case in perms:
                path,mode=perms[case]
                initial=path.stat().st_mode
                path.chmod(mode)
                if os.geteuid()==0:
                    command=[shutil.which('setpriv'),'--bounding-set=-dac_override,-dac_read_search','--']+command
            try:
                cp=subprocess.run(command,cwd=home,env=env,capture_output=True,text=True,timeout=10)
            finally:
                if case in perms: path.chmod(initial)
            assert before==snapshot(home)
            assert cp.returncode in (0,1,2), (case,cp.returncode,cp.stderr)
            return cp
        result={'submit_history_pass':call(submit).returncode==0}
        (runs/target/'out').mkdir(parents=True)
        (runs/target/seal).write_bytes(b'{"fixture":"target"}\n')
        (runs/target/'done.txt').write_text('RC=0 WALL_S=1\n')
        result['collect_history_pass']=call(collect).returncode==0
        return result
out={k:trial(k) for k in case_names}
print(json.dumps(out,indent=2))
expected={'stop_2','caller_ifs','caller_errexit_pipefail','other_failure_padded_rc'}
for n,r in out.items():assert all(o==(n in expected) for o in r.values()), (n,r)
