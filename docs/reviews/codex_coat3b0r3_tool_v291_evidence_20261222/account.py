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


# A fake accounting service with constant answers. Only timing is controlled.
hook = r'''
j=$(printf "%s" "$*" | sed "s/.*-j //; s/ .*//")
D="$JOBDIR"
gate() {
    for ((i=0;i<1200;i++)); do
        if test -f "$D/$1"; then return 0; fi
        sleep 0.02
    done
    exit 8
}
if test "$SIDE:$j" = "status:700001"; then
    touch "$D/waiting"
    gate first
    cat "$D/state_$j"
    touch "$D/second"
    gate finish
else
    cat "$D/state_$j"
    if test "$SIDE:$j" = "rerun:999123"; then
        touch "$D/first"
        gate second
    fi
fi
'''
# Subshells share $$ but have distinct BASHPID: model two logins with equal numeric PIDs.
# Control: two ordinary bash invocations with different PIDs, same order.
pair = r'''
invoke() {
    if test "$COMMON" = 1; then source "$RUNNER" "$@"; else bash "$RUNNER" "$@"; fi
}
( export SIDE=status; invoke status ) >"$JOBDIR/status.log" 2>&1 &
back=$!
for ((i=0;i<1000;i++)); do
    if test -f "$JOBDIR/waiting"; then break; fi
    sleep 0.02
done
( export SIDE=rerun; invoke rerun --arm "$ARM" --confirm-first-author-go --confirm-dft-notified ) >"$JOBDIR/fast.log" 2>&1
ret=$?
touch "$JOBDIR/finish"
wait "$back"
echo "$ret $?"
'''
for common in (0, 1):
    with tempfile.TemporaryDirectory() as td:
        suite = t._v28_done(d, t.TAGS[1:8], vals=t.s202_values())
        suite.update(t._v28_cut(d, ['R1'], env=d.env_record()))
        sl, run, out, env = t._v28_folder(d, Path(td), suite)
        sl.over(t._V28_LAUNCH, 'FAILED')
        p = t._rsh(env, *one('R9'))
        assert p.returncode == 0, p.stdout[-600:]
        rc, said = t._v28_job(d, sl, '700001')
        assert '[START]' in said, said[-500:]
        sl.over('700001', 'TIMEOUT')
        p = t._rsh(env, *one('R1'))
        assert p.returncode == 2, p.stdout[-600:]
        print('common_pid', bool(common), 'serial_rerun_rc', p.returncode,
              'truth', d.load_accounting(out), 'before', t._v28_verdict(d, out))
        t._mkexe(sl.fake.bin/'sacct', hook)
        env.update(COMMON=str(common), RUNNER=str(t.RUNNER), JOBDIR=str(sl.d), ARM=ids['R1'])
        p = subprocess.run(['bash','-c',pair], env=env, capture_output=True, text=True, timeout=85)
        assert (sl.d/'second').exists() and p.returncode == 0, p.stderr
        print('overlap_rc(rerun,status)', p.stdout.strip(), 'submissions', sl.submitted())
        if '700002' in sl.submitted():
            rc, said = t._v28_job(d, sl, '700002')
            rr = json.loads((out/ids['R1']/'attempt_2'/d.RUN_RECORD_NAME).read_text())
            print('standin_starts', said.count('[START]'), 'prior_in_record', rr['earlier_job_states'],
                  'verdict', t._v28_verdict(d, out))
            sl.over('700002', 'COMPLETED')
            assert t._rsh(env,'status').returncode == 0
            print('fresh', d.load_accounting(out), 'verdict_after_clean_query', t._v28_verdict(d, out))
            print('summary_rc', t._rsh(env,'summary').returncode, 'bundle_rc', t._rsh(env,'bundle').returncode)
