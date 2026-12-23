"""overlap.py of the Codex verdict (docs/reviews/codex_coat3b0r3_tool_v291_evidence_20261222/), the same story for v2.9.2 and v2.9.3.
Changed: the story hooks the one call that puts an attempt folder under its name (v2.9.2: Path.mkdir, v2.9.3: os.rename of the
worker's own folder) instead of mkdir; B's folder lands by B's own call instead of a mkdir by hand; B's line has the last word
--line-end where the tool knows it; the third value of the undo call is shown as 'mark' when it is a path.
Offline only. Run from the repository root with the test helpers and one thread."""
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


# Two approved command types: single-arm retry and nine-arm software change.
# B is the already admitted old single-arm process. A and C request the change
# after the old key becomes unavailable for new submissions. Serial callbacks fix the order between the three jobs.
import builtins
real_print = print

def trial(fault, full):
    with tempfile.TemporaryDirectory() as td:
        suite = t._v28_done(d, t.TAGS[:-1], vals=t.s202_values(),env=t._V2_OLD_ENV)
        suite.update(t._v28_cut(d, ['R9'], env=t._V2_OLD_ENV))
        sl, run, out, env = t._v29_folder(d, Path(td), suite)
        a, b, c = '700001', '800001', '700002'
        at = out/ids['R9']/'attempt_2'
        mark = run/('rerun_'+ids['R9']+'_attempt_2.jobid')
        sl.queued(b, 'RUNNING')
        assert t._rsh(env,'status').returncode == 0
        mkdir0, rename0, undo0, env0 = Path.mkdir, os.rename, d._undo_start, d.env_record
        lands = []
        log = []
        def job():
            return os.environ.get('SLURM_JOB_ID')
        def software(*args, **kwargs):
            e = env0(*args, **kwargs)
            return dict(e, **t._V2_OLD_ENV) if job() == b else e
        def undo(path, reserve, made):
            if job() == a and path == at:
                # B's mkdir lands before A cleans up, response to B still in flight.
                if fault == 'EIO':
                    lands.pop()()
                assert at.is_dir()
                r = undo0(path, reserve, made)
                log.append(['A_undo', 'mark' if isinstance(made, Path) else made, 'B_dir_survives', at.is_dir()])
                return r
            return undo0(path, reserve, made)
        def named(path, real):
            if job()==a and path!=at:
                raise OSError(errno.EIO, 'synthetic')
            if path == at:
                if job() == a:
                    if fault == 'EIO':
                        raise OSError(errno.EIO, 'synthetic')
                    lands.pop()()  # B lands first, A is refused
                    return real()
                if job() == b:
                    assert not path.exists()
                    lands.append(real)
                    p = t._rsh(env, *t._V28_CHANGE)
                    assert p.returncode == 0, p.stdout[-500:]
                    sl.queued(a,'RUNNING')
                    rc, said = t._v28_job(d, sl, a)
                    log.append(['A',rc, said.count('nothing computed'), said.count('[START]')])
                    sl.over(a, 'COMPLETED')
                    if not path.exists():
                        p = t._rsh(env, *t._V28_CHANGE)
                        assert p.returncode == 0, p.stdout[-400:]
                        rc, said = t._v28_job(d, sl, c)
                        assert rc == 0 and '[DONE]' in said, said[-600:]
                        rr = json.loads((at/d.RUN_RECORD_NAME).read_text())
                        log.append(['C_finished',rr['job_id'],(at/d.RECEIPT_NAME).is_file(),
                                    t._v28_verdict(d,out)])
                        sl.over(c, 'COMPLETED')
                    return None  # deliver successful response to B
            return real()
        def mkdir(path, *args, **kwargs):
            real = lambda: mkdir0(path, *args, **kwargs)
            return named(path, real) if path.name=='attempt_2' and not kwargs.get('exist_ok', False) else real()
        def rename(src, dst, *args, **kwargs):
            real = lambda: rename0(src, dst, *args, **kwargs)
            return named(Path(dst), real) if Path(dst).name=='attempt_2' else real()
        def say(*args, **kwargs):
            if full and job()==b and args and str(args[0]).startswith('[START] '+ids['R9']):
                raise OSError(errno.ENOSPC, 'synthetic stdout')
            return real_print(*args, **kwargs)
        s = io.StringIO()
        with t._v27_arm(d, job=b), mock.patch.object(d, 'env_record', software), \
                mock.patch.object(Path,'mkdir', mkdir), mock.patch.object(os,'rename', rename), mock.patch.object(d,'_undo_start',undo), \
                mock.patch.object(builtins,'print',say), contextlib.redirect_stdout(s), contextlib.redirect_stderr(s):
            rc = d.main(['--run','--out',str(out),'--workers','1','--attempt','2','--arms',ids['R9'],'--mark',str(mark),
                         *(['--line-end'] if hasattr(d,'OWNER_NAME') else [])])
        assert rc == 0 and log, s.getvalue()[-600:]
        rr = at/d.RUN_RECORD_NAME
        print(fault, 'B_log_full', full, 'B_mark',mark.read_text().strip(), log)
        print('B_R9_DONE', '[DONE] '+ids['R9'] in s.getvalue(), 'job_left',
              json.loads(rr.read_text())['job_id'] if rr.exists() else None,
              'receipt_exists', (at/d.RECEIPT_NAME).exists(), 'note_exists',d.record_hashes_path(at).exists(),
              'final', t._v28_verdict(d,out))
for err, full in [('EEXIST',False), ('EIO',False), ('EIO',True)]:
    trial(err,full)
