"""GT read-only precheck and §2/§4 history fragments, no runner invocation.

No process enumeration, GPU queries, tmux, job, or git. Mock Bash functions
and an allowlist of file utilities only. Every HOME and seal is synthetic.
The collection fragment gets one additional good target in every case.
Boolean fragment results mean only that the history guard allowed continuation.
"""
from pathlib import Path
import hashlib, json, os, re, shutil, subprocess, sys, tempfile

root = Path(sys.argv[1]).resolve()
docs = root/'kb/projects'
def fences(filename):
    doc = (docs/filename).read_text()
    return re.findall(r'^`{3}bash\n(.*?)^`{3}', doc, re.S | re.M)

sub, col, _ = fences('dem_req03_theta_v1_kgy_blocks_2026_12_16.md')
pre, = fences('dem_req03_theta_v1_kgy_precheck_2026_12_18.md')

digest = lambda b: hashlib.sha256(b).hexdigest()
assert [digest(x.encode())[:16] for x in (sub,col,pre)] == [
    '781839b5a3a2d80c','f126e98aca496fec','899dd027ce9b9245']
vid, vsha = re.search(r'VID=(gbthv1_\d+_\d+); VS=([a-f0-9]{64});',pre).groups()
fixture = b'{"fixture":"void"}\n'
vfake = digest(fixture)
pre = pre.replace(vsha,vfake)
fromto = lambda text,a,b: text[text.index(a):text.index(b,text.index(a))]
def guard(block,stop):
    v=re.search(r"^VOID='[^']*'",block,re.M).group(0).replace(vsha,vfake)
    assert vfake in v
    ifs=fromto(block,"( IFS=$'",' && ST=' if block is sub else ' && TD=')
    tests=fromto(block,' && echo "== ①',stop)
    assert not any(cmd in tests for cmd in ('git ','kill ','/proc','new-session','--run '))
    return v+'\n'+ifs+tests+' && true )\n'
submit=guard(sub,' && echo "== ②')
collect=guard(col,' && { ! tmux has-session')

mocks = r"""
id() { if [[ $CASE = id_error ]]; then return 1; fi; echo 1234; }
pgrep() {
  if [[ "$1" = -f ]]; then return 1; fi
  [[ "$1" = -u && "$2" = 1234 && "$3" = -x && "$4" = 'pw\.x|neb\.x|mpirun|'* ]] || return 2
  case "$CASE" in
    qe_visible) echo 4242; return 0 ;;
    qe_during_samples) if [[ -f "$FIXTURE/visible" ]]; then echo 4242; return 0; fi; return 1 ;;
    pgrep_error|pgrep_error_pipefail) return 3 ;;
    pgrep_unavailable) return 127 ;;
    *) return 1 ;;
  esac
}
tmux() {
  [[ "$1" = has-session && "$2" = -t ]] || return 2
  if [[ "$CASE" = tmux_error ]]; then return 127; fi
  if [[ "$CASE" = tmux_visible && "$3" = '=li2s_s05' ]]; then return 0; fi
  if [[ "$CASE" = tmux_rc1_unknown ]]; then echo 'error querying session' >&2; return 1; fi
  if [[ "$CASE" = tmux_conn_error ]]; then echo 'error connecting to mock (Connection refused)' >&2; return 1; fi
  if [[ "$CASE" = tmux_session_error ]]; then echo "can't find session" >&2; return 2; fi
  echo 'no server running' >&2
  return 1
}
nvidia-smi() {
  if [[ $CASE = qe_during_samples ]]; then : > "$FIXTURE/visible"; fi
  case "$CASE" in
    two_gpu) printf '4152, 62\n4152, 59\n'; return 0;;
    nul_gpu) printf '4152, 6\0002\n'; return 0;;
    gpu_error) echo '4152, 62';return 3;;
    gpu_one_end) printf '4152, 62\n\n';return 0;;
  esac
  if [[ $CASE = display_101 ]]; then echo '4152, 101'; else echo '4152, 62'; fi
}
sleep() { :; }
grep() {
  case "$CASE:$*" in
    grep_error_done:*done.txt*|grep_error_progress:*out/progress.txt*) return 2;;
  esac
  command grep "$@"
}
sha256sum() {
  command sha256sum "$@"
  if [[ "$CASE" = sum_error ]]; then return 2; fi
  return 0
}
"""
history='gbthv1_20261218_090711'
target='gbthv1_20261221_063048'
case_names = """
stop_2 paused ended phase_running qe_visible tmux_visible qe_during_samples
pgrep_error pgrep_unavailable id_error tmux_error pgrep_error_pipefail
caller_ifs caller_errexit_pipefail display_101
void_missing void_seal_missing void_changed void_seal_link void_out_link void_dir_link
other_sealed other_sealed_noglob other_sealed_globignore other_sealed_unlistable
other_sealed_out_inaccessible
other_done_0 other_progress other_sidecar other_sidecar_dangling
other_done_0_noglob other_done_0_globignore other_done_0_second_line
progress_unreadable tmux_rc1_unknown tmux_conn_error tmux_session_error
two_gpu nul_gpu gpu_error gpu_one_end progress_dangling progress_dir done_dir
grep_error_done grep_error_progress sum_error other_sealed_readonly_globignore
other_sealed_ifs other_sealed_failglob other_sealed_nullglob other_sealed_globignorefail
other_sealed_broken_dir other_sealed_broken_out
other_failure_padded_rc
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
        l5=runs/'li2s_s05_kgy_run1'
        l5.mkdir(parents=True)
        phase={'paused':'PAUSED','ended':'END','phase_running':'J'}.get(case,'STOP')
        (l5/'state.txt').write_text('PHASE='+phase+'\n')
        (l5/({'PAUSED':'PAUSED','END':'END'}.get(phase,'STOPPED')+'.txt')).write_text('fixture\ntest\n')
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
        hist.mkdir()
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
        p=call(pre)
        result={'checkmark':'✅ 확인 끝' in p.stdout,
                'qe_claim_zero':'우리 QE · MPI 프로세스 0' in p.stdout,
                'stop_message':'⛔ 걸림' in p.stdout,
                'stderr':bool(p.stderr),'rc':p.returncode,
                'submit_history_pass':call(submit).returncode==0}
        if case in ('display_101','gpu_error','nul_gpu','two_gpu','gpu_one_end'):
            result['advisory_warning']='GPU ⚠ 3' in p.stdout
        if case=='qe_during_samples':
            result['fixture_qe_visible_after']=call(r"""pgrep -u 1234 -x 'pw\.x|neb\.x|mpirun|mpiexec'""").returncode==0
        (runs/target/'out').mkdir(parents=True)
        (runs/target/seal).write_bytes(b'{"fixture":"target"}\n')
        (runs/target/'done.txt').write_text('RC=0 WALL_S=1\n')
        result['collect_history_pass']=call(collect).returncode==0
        return result
out={k:trial(k) for k in case_names}
for key in ('stop_2','paused','ended','caller_ifs'):
    assert out[key]['checkmark'] and out[key]['submit_history_pass'] and out[key]['collect_history_pass']
for key in ('phase_running','qe_visible','tmux_visible','other_sealed','void_missing','void_changed','void_seal_link'):
    assert not out[key]['checkmark'] and out[key]['stop_message']
print(json.dumps(out,indent=2))
