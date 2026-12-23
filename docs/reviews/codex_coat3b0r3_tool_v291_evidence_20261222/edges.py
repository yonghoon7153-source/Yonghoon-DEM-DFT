"""Offline only. Run from the repository root with the test helpers and one thread."""
import contextlib, errno, io, json, os, subprocess, sys, tempfile
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path.cwd()))
from scripts import test_coating_mpm_stage3b0_r3 as t

t.setUpModule()
d = t._drv()
ids = {tag: s['arm_id'] for tag, s in d.spec_by_tag().items()}
def one(tag):
    return ('rerun', '--arm', ids[tag], *t._V28_GO)


# One directory rename only. All record and hash bytes remain present.
for variant in ('control','unknown','registered'):
    with tempfile.TemporaryDirectory() as td:
        sl, run, out, env = t._v29_folder(d, Path(td), t._v28_done(
            d,[x for x in t.TAGS if x != 'R7'], vals=t.s202_values()))
        sl.over(t._V28_LAUNCH,'COMPLETED')
        tag = 'R7'
        if variant != 'control':
            target = ids['R7'] if variant=='registered' else 'S3B0R3_OTHER'
            snap = t._v28_snap(out/ids['R8'])
            (out/ids['R8']).rename(out/target)
            assert snap == t._v28_snap(out/target)
            tag = 'R8'
        if variant == 'registered':
            rr = d.load_out(out)[ids['R7']][0]['run_record']
            print('run_record_problems',d.run_record_problems(rr, arm_id=ids['R7'],folder_attempt=1))
        q = t._rsh(env,*one(tag))
        n = 0
        if sl.submitted():
            rc, msg = t._v28_job(d,sl,'700001')
            n = msg.count('[START]')
        print(variant, 'requested',tag,'runner',q.returncode,'standin_starts',n,'verdict',t._v28_verdict(d,out))
# CK291-02: command 1 pauses just before mv. A second login cannot see
# command 1's process. Compare normal restoration with stopping after mv.
for stop in (False,True):
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        sl, run, out, env = t._v29_folder(d,root,None)
        cmd = t._V28_START
        mark = run/'jobid.txt'
        assert t._rsh(env,*cmd).returncode == 0
        sl.over('700001','CANCELLED')
        a,b = root/'a',root/'b'
        a.mkdir()
        b.mkdir()
        t._mkexe(b/'ps','exit 1\n')
        t._mkexe(a/'mv',r'''
case "$*" in
*jobid.txt.over_700001*)
    touch "$S/ready"
    for ((i=0;i<1500;i++)); do
        if test -f "$S/go"; then break; fi
        sleep 0.02
    done
    test -f "$S/go" || exit 9
    /bin/mv "$@" || exit 8
    touch "$S/moved"
    for ((i=0;i<1500;i++)); do
        if test -f "$S/finish"; then exit 0; fi
        sleep 0.02
    done
    exit 9 ;;
esac
exec /bin/mv "$@"
''')
        env1 = dict(env, PATH=f"{a}:{env['PATH']}", S=str(sl.d))
        env2 = dict(env, PATH=f"{b}:{env['PATH']}")
        p = subprocess.Popen(['bash',str(t.RUNNER),*cmd], env=env1,
                             stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
        try:
            assert t._v291_until((sl.d/'ready').exists)
            assert t._rsh(env2,'release').returncode == 0
            assert t._rsh(env2,*cmd).returncode == 0
            assert mark.read_text().strip() == '700002'
            t._v291_node_lost(d,sl,'700002')
            sl.over('700002','TIMEOUT')
            (sl.d/'go').touch()
            assert t._v291_until((sl.d/'moved').exists)
            if stop:
                p.kill()  # only our own paused fake command, never a job
        finally:
            (sl.d/'finish').touch()
            p.communicate(timeout=30)
        status = t._rsh(env2,'status').returncode
        value = d.load_accounting(out).get('700002')
        r = t._rsh(env2,*one('R1'))
        print('stop_after_mv',stop,'old_rc',p.returncode,'active',d.marker_number(mark),
              'aside',d.marker_number(run/'jobid.txt.over_700001'),'status',status,'seen',value,
              'rerun',r.returncode,'partial',t._rsh(env2,'bundle-partial').returncode)
