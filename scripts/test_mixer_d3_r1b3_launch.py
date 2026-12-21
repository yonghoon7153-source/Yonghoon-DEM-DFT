"""믹서 D3 탐색 팔 R1_B3 짝 발사 묶음 — 가짜 Slurm 시험 (실제 제출 0 · 서버 0 · LIGGGHTS 0).

생성기 `scripts/make_mixer_d3_r1b3_launch.py` 가 쓰는 블록 · 실행기 · 배포 짐을 임시 폴더 안에서
가짜 sbatch · squeue · sacct · sinfo · sacctmgr · scancel · df · mpirun · lmp 로 끝까지 돌린다
(붙여넣기 → unpack → check → start → status → endcheck → collect).  관문마다 실패 시험이 있다.
개발 자료 · 판정 아님.
"""
import hashlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
GEN = REPO / 'scripts' / 'make_mixer_d3_r1b3_launch.py'
OUTDIR = REPO / 'docs' / 'reviews' / 'mixer_d3_exploration_arm_launch_20261221'
CASES = ('PRECAL_R1_B3_U', 'PRECAL_R1_B3_C')
FLOOR = 32193231348
END_STEP = 7716595
DUMP_EVERY = 32976
N_FRAMES = 234
PY = sys.executable

# ---------------------------------------------------------------- 가짜 도구 (상태 폴더 경로를 글에 박는다)
FAKE_COMMON = r'''#!{py}
import json, os, sys, time
S = {state!r}
def knobs():
    p = os.path.join(S, 'knobs.json')
    return json.load(open(p)) if os.path.exists(p) else {{}}
def jobs():
    p = os.path.join(S, 'jobs.json')
    return json.load(open(p)) if os.path.exists(p) else {{}}
def save_jobs(j):
    json.dump(j, open(os.path.join(S, 'jobs.json'), 'w'))
def log(name, rec):
    with open(os.path.join(S, name), 'a') as f:
        f.write(json.dumps(rec) + '\n')
ACTIVE = {{'RUNNING', 'PENDING', 'COMPLETING', 'CONFIGURING'}}
'''

FAKE_SBATCH = r'''
import subprocess
args = sys.argv[1:]
log('sbatch_calls.jsonl', dict(argv=args, env_keys=sorted(os.environ)))
k = knobs()
if k.get('sbatch_fail'):
    sys.stderr.write('sbatch: error: Batch job submission failed\n')
    sys.exit(1)
opts, rest = {}, []
i = 0
while i < len(args):
    a = args[i]
    if not rest and a.startswith('--') and '=' in a:
        key, val = a[2:].split('=', 1); opts[key] = val
    elif not rest and a.startswith('--'):
        opts[a[2:]] = True
    else:
        rest.append(a)
    i += 1
script, sargs = rest[0], rest[1:]
nid = os.path.join(S, 'next_id')
jid = str(int(open(nid).read()) if os.path.exists(nid) else 400001)
open(nid, 'w').write(str(int(jid) + 1))
name = opts.get('job-name', os.path.basename(script))
J = jobs()
if k.get('defer'):
    J[jid] = dict(state='RUNNING', exit='0:0', elapsed='01:00:00', name=name, cpus=int(opts.get('ntasks', 1)), workdir=opts.get('chdir', ''))
    save_jobs(J); print(jid); sys.exit(0)
cwd = opts.get('chdir', os.getcwd())
def sub(p):
    p = p.replace('%x', name).replace('%j', jid)
    return p if os.path.isabs(p) else os.path.join(cwd, p)
env = dict(os.environ, SLURM_JOB_ID=jid, SLURM_NTASKS=str(opts.get('ntasks')), SLURM_JOB_PARTITION=str(opts.get('partition')),
           SLURM_JOB_QOS=str(opts.get('qos')), SLURM_CPUS_PER_TASK=str(opts.get('cpus-per-task')),
           SLURM_JOB_NUM_NODES=str(opts.get('nodes')), SLURM_JOB_NAME=name)
with open(sub(opts['output']), 'w') as o, open(sub(opts['error']), 'w') as e:
    rc = subprocess.call(['bash', script] + sargs, cwd=cwd, env=env, stdout=o, stderr=e)
state = k.get('force_state') or ('COMPLETED' if rc == 0 else 'FAILED')
J[jid] = dict(state=state, exit='%d:0' % rc, elapsed=k.get('elapsed', '30:00:00'), name=name, cpus=int(opts.get('ntasks', 1)), workdir=cwd)
save_jobs(J)
print(jid)
'''

FAKE_SQUEUE = r'''
args = sys.argv[1:]
log('squeue_calls.jsonl', dict(argv=args))
fmt = args[args.index('-o') + 1] if '-o' in args else '%i|%j|%T|%C'
k = knobs(); J = jobs()
rows = []
for r in k.get('queue', []):
    rows.append(dict(zip(['i', 'j', 'T', 'C', 'q', 'P', 'Z'], r)))
for jid, j in sorted(J.items()):
    if j['state'] in ACTIVE:
        rows.append(dict(i=jid, j=j['name'], T=j['state'], C=str(j['cpus']), q='cpu-60', P='cpu', Z=j['workdir'], M='1:00:00', l='3-00:00:00'))
if '-j' in args:
    want = args[args.index('-j') + 1]
    rows = [r for r in rows if r['i'] == want]
    if not rows and want not in J:
        sys.stderr.write('slurm_load_jobs error: Invalid job id specified\n'); sys.exit(1)
def fill(r):
    out = fmt
    for key in 'ijTCqPZMl':
        out = out.replace('%' + key, str(r.get(key, '')))
    return out
for r in rows:
    print(fill(r))
'''

FAKE_SACCT = r'''
args = sys.argv[1:]
log('sacct_calls.jsonl', dict(argv=args))
jid = args[args.index('-j') + 1]
J = jobs()
if jid in J:
    j = J[jid]
    print('%s|%s|%s|%s|2026-12-22T01:00:00|2026-12-23T07:00:00' % (jid, j['state'], j['exit'], j['elapsed']))
    print('%s.batch|%s|%s|%s|2026-12-22T01:00:00|2026-12-23T07:00:00' % (jid, j['state'], j['exit'], j['elapsed']))
'''

FAKE_SINFO = r'''
log('sinfo_calls.jsonl', dict(argv=sys.argv[1:]))
print(knobs().get('sinfo', 'cpu*|up|14-00:00:00'))
'''

FAKE_SACCTMGR = r'''
args = sys.argv[1:]
log('sacctmgr_calls.jsonl', dict(argv=args))
k = knobs()
if 'qos' in args:
    print(k.get('qos', 'cpu-60||cpu=60,gres/gpu:a100=0,gres/gpu:rtx3090=0'))
elif 'assoc' in args:
    print(k.get('assoc', os.environ.get('USER', '') + '|cpu-60,rtx3090-5|7-00:00:00'))
'''

FAKE_SCANCEL = r'''
log('scancel_calls.jsonl', dict(argv=sys.argv[1:]))
'''

FAKE_DF = r'''
args = sys.argv[1:]
k = knobs()
path = args[-1]
if '-Pi' in args:
    print('Filesystem Inodes IUsed IFree IUse% Mounted on')
    print('fakefs 100000000 10 99999990 1%% %s' % path)
else:
    print('Filesystem 1-blocks Used Available Capacity Mounted on')
    print('fakefs 999999999999999 10 %d 1%% %s' % (int(k.get('df_avail', 10 ** 14)), path))
'''

FAKE_LDD = r'''
log('ldd_calls.jsonl', dict(argv=sys.argv[1:], env_keys=sorted(os.environ)))
if knobs().get('ldd_missing'):
    print('\tlibmpi.so.40 => not found')
    print('\tlibc.so.6 => /lib/libc.so.6 (0x0000)')
else:
    sys.stderr.write('\tnot a dynamic executable\n')
    sys.exit(1)
'''

FAKE_MPIRUN = r'''
args = sys.argv[1:]
log('mpirun_calls.jsonl', dict(argv=args, ntasks=os.environ.get('SLURM_NTASKS')))
if not (len(args) == 8 and args[:5] == ['--oversubscribe', '--bind-to', 'none', '-np', '20'] and args[6:] == ['-in', 'in.mixer']):
    sys.stderr.write('fake mpirun: argv contract broken\n'); sys.exit(7)
os.execv(args[5], [args[5], '-in', 'in.mixer'])
'''

FAKE_LMP = r'''
mode = knobs().get('lmp_mode', 'ok')
deck = open('in.mixer').read()
assert 'read_restart' not in deck
runs = [int(x) for x in __import__('re').findall(r'(?m)^run\s+(\d+)', deck)]
os.makedirs('post'); os.makedirs('restart')
end = sum(runs) if mode == 'ok' else 7000000
lines = ['LIGGGHTS (Version LIGGGHTS-PUBLIC 3.8.0, fake)']
step = 0
for n in runs:
    lines.append('Setting up run ...')
    lines.append('Step Atoms KinEng rke Volume ')
    start = step
    step = min(step + n, end)
    s = start
    while True:
        lines.append('%8d %8d 1.0e-09 0 2.0e-08 ' % (s, 100000))
        if s >= step:
            break
        s = min(s + 5000 * (1 + (s // 5000) % 7), step)
    lines.append('Loop time of 12.5 on 20 procs for %d steps with 100000 atoms' % (step - start))
    lines.append('')
    if step >= end:
        break
open('log.liggghts', 'w').write('\n'.join(lines) + '\n')
for i in range(1, end // 32976 + 1):
    open('post/mix_%d.liggghts' % (i * 32976), 'w').write('ITEM: TIMESTEP\n%d\n' % (i * 32976))
for n in ('a.bin', 'b.bin', 'settled.bin'):
    open('restart/' + n, 'wb').write(b'x' * 64)
print('fake liggghts done', end)
sys.exit(1 if mode == 'crash' else 0)
'''

FAKES = dict(sbatch=FAKE_SBATCH, squeue=FAKE_SQUEUE, sacct=FAKE_SACCT, sinfo=FAKE_SINFO, sacctmgr=FAKE_SACCTMGR,
             scancel=FAKE_SCANCEL, df=FAKE_DF, mpirun=FAKE_MPIRUN, lmp=FAKE_LMP, ldd=FAKE_LDD)


def sha_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, str(path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class World:
    """임시 세계 — 가짜 홈 · 가짜 Slurm · 시험 묶음 (시험용 런타임 기준 = 가짜 lmp · mpirun 의 sha256)."""

    def __init__(self, tmp, reg_commit='0123456789abcdef0123456789abcdef01234567'):
        self.t = Path(tmp)
        self.bin = self.t / 'fakebin'; self.home = self.t / 'home'; self.state = self.t / 'state'
        for d in (self.bin, self.home, self.state):
            d.mkdir()
        for name, body in FAKES.items():
            p = self.bin / name
            p.write_text(FAKE_COMMON.format(py=PY, state=str(self.state)) + body)
            p.chmod(0o755)
        ref = dict(schema='mixer_e0_ibb_runtime_reference/1', binary_sha256=sha_file(self.bin / 'lmp'),
                   mpi_sha256=sha_file(self.bin / 'mpirun'), libraries={}, packages=[])
        self.ref = self.t / 'runtime_reference_test.json'
        self.ref.write_text(json.dumps(ref, indent=1) + '\n')
        self.outputs = self.t / 'outputs'; self.pack_dir = self.t / 'pack'
        cmd = [PY, '-B', str(GEN), '--outputs', str(self.outputs), '--out', str(self.pack_dir),
               '--runtime-reference', str(self.ref)]
        if reg_commit:
            cmd += ['--reg-commit', reg_commit]
        r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True,
                           env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'))
        if r.returncode:
            raise AssertionError('generator failed: ' + r.stdout + r.stderr)
        self.executor = self.outputs / 'd3_r1b3.py'
        self.block = self.outputs / 'd3_r1b3_block.txt'
        self.pack = self.pack_dir / 'd3_r1b3_pack.tar'
        self.root = self.home / 'mixer_d3_r1b3'

    def knobs(self, **kw):
        p = self.state / 'knobs.json'
        cur = json.loads(p.read_text()) if p.exists() else {}
        cur.update(kw)
        p.write_text(json.dumps(cur))

    def env(self, **extra):
        e = dict(PATH=str(self.bin) + os.pathsep + os.path.dirname(PY) + os.pathsep + '/usr/bin:/bin',
                 HOME=str(self.home), USER='tester', LOGNAME='tester', LANG='C.UTF-8',
                 D3_LMP=str(self.bin / 'lmp'), D3_MPIRUN=str(self.bin / 'mpirun'), PYTHONDONTWRITEBYTECODE='1')
        e.update(extra)
        return {k: v for k, v in e.items() if v is not None}

    def paste(self, block_text=None, **env):
        shutil.copy(str(self.pack), str(self.home / 'd3_r1b3_pack.tar'))
        text = block_text if block_text is not None else self.block.read_text()
        return subprocess.run(['bash', '--norc', '--noprofile', '-s'], input=text, stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT, universal_newlines=True, env=self.env(**env), cwd=str(self.home))

    def exe(self, *args, **env):
        return subprocess.run([PY, '-I', '-B', str(self.home / 'd3_r1b3.py')] + list(args), stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT, universal_newlines=True, env=self.env(**env), cwd=str(self.home))

    def calls(self, name):
        p = self.state / name
        return [json.loads(l) for l in p.read_text().splitlines()] if p.exists() else []

    def tree(self):
        return sorted((str(p.relative_to(self.t)), p.stat().st_size, p.stat().st_mtime_ns)
                      for p in self.t.rglob('*') if p.is_file() and 'state' not in p.parts)


class Base(unittest.TestCase):
    def world(self, **kw):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        return World(tmp.name, **kw)

    def ready(self, **kw):
        w = self.world(**kw)
        r = w.paste()
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn('UNPACK OK', r.stdout)
        self.assertIn('CHECK PASS', r.stdout)
        return w


# ---------------------------------------------------------------- 생성기 · 커밋된 산출물
class GeneratorTests(Base):
    def test_check_committed_outputs(self):
        r = subprocess.run([PY, '-B', str(GEN), '--check'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                           universal_newlines=True, env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'))
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn('CHECK OK', r.stdout)

    def test_check_detects_drift(self):
        tmp = tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup)
        copy = Path(tmp.name) / 'outputs'
        shutil.copytree(str(OUTDIR), str(copy))
        p = copy / 'd3_r1b3.py'
        p.write_text(p.read_text().replace('개발 자료', '개발 자뇨', 1))
        r = subprocess.run([PY, '-B', str(GEN), '--check', '--outputs', str(copy)], stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, universal_newlines=True, env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'))
        self.assertNotEqual(r.returncode, 0, r.stdout)

    def test_committed_block_is_paste_safe_and_public_safe(self):
        block = (OUTDIR / 'd3_r1b3_block.txt').read_text()
        lines = block.split('\n')
        self.assertEqual(lines[0], 'set +H')
        self.assertNotIn(chr(33), block)          # 느낌표 (붙여넣기 history 확장)
        self.assertNotIn('\t', block)
        self.assertNotIn('\r', block)
        self.assertEqual(sum(1 for l in lines if l == 'D3_R1B3_EOF'), 1)
        self.assertNotIn('/home/', block)
        self.assertIsNone(re.search(r'\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b', block))
        body = block.split("cat > ~/d3_r1b3.py <<'D3_R1B3_EOF'\n", 1)[1].split('\nD3_R1B3_EOF\n', 1)[0] + '\n'
        md5 = hashlib.md5(body.encode()).hexdigest()
        self.assertIn('= %s ]' % md5, block)
        self.assertEqual(body.encode(), (OUTDIR / 'd3_r1b3.py').read_bytes())
        man = json.loads((OUTDIR / 'launch_manifest.json').read_text())
        self.assertEqual(man['block_md5_body'], md5)
        self.assertEqual(man['registration']['sha256'], '741c8537993f7f5ad6e57fc6e7c9e82932938e50f1f1d9aa23cd0e186e71eb6e')
        self.assertEqual(man['registration']['label'], '개발 자료 · 결과 전 등록')

    def test_pins_equal_g3_and_g2(self):
        mod = load_module(OUTDIR / 'd3_r1b3.py', 'd3exec_pins')
        files = mod.PINS['files']
        want = {
            'cases/PRECAL_R1_B3_U/in.mixer': 'caa3cda3179602a16215295ac170737124919e42d43aa58ad5a31670c7576745',
            'cases/PRECAL_R1_B3_U/deck_meta.json': 'd0135c16fd7372c0d5e7a9ad56d198cd097434cba6a0da24c88561c8eb1ed5fd',
            'cases/PRECAL_R1_B3_C/in.mixer': '26bf0b8c9f90225be813025650678b8e16697cbab415981201e07f1259431d62',
            'cases/PRECAL_R1_B3_C/deck_meta.json': '755215549c0288d9c2770bcd313fd388b8111733d139c8c6025fbcf9da32777c',
        }
        for c in CASES:
            want['cases/%s/Drum.stl' % c] = 'fe821a8ab6db0d94151e9d84bf19cc1fad77abb417cd640bf4577c2f87279730'
            want['cases/%s/Front.stl' % c] = '443f9c3c859b2562dc041cde2af712fdfc4ab0225032ebb9420267c781843c81'
            want['cases/%s/Back.stl' % c] = '2e7b962d14ced968d8178456feaf2f6a4856edd4b151070c23a8ac1588a461e5'
        for k, v in want.items():
            self.assertEqual(files[k], v, k)
        self.assertEqual(mod.PINS['expect']['end_step'], END_STEP)
        self.assertEqual(mod.PINS['expect']['n_frames'], N_FRAMES)
        self.assertEqual(mod.PINS['expect']['time_seconds'], 259200)
        self.assertEqual(mod.PINS['expect']['disk_floor_per_arm'], FLOOR)


# ---------------------------------------------------------------- 실행기 함수 (러너 · 덱 검사)
class LintTests(Base):
    def setUp(self):
        self.w = self.world()
        self.m = load_module(self.w.executor, 'd3exec_lint')
        self.runner = (self.w.root.parent / 'x')  # 자리만
        with tarfile.open(str(self.w.pack)) as t:
            self.text = t.extractfile('mixer_d3_r1b3/cases/PRECAL_R1_B3_U/run.sbatch').read().decode()
            self.deck = t.extractfile('mixer_d3_r1b3/cases/PRECAL_R1_B3_U/in.mixer').read().decode()

    def test_runner_ok(self):
        self.assertEqual(self.m.lint_runner(self.text, 'PRECAL_R1_B3_U'), [])
        self.assertIn('#SBATCH --ntasks=20', self.text)
        self.assertIn('#SBATCH --time=72:00:00', self.text)
        self.assertIn('--oversubscribe --bind-to none -np 20', self.text)

    def test_np_mismatch(self):
        for bad in (self.text.replace('-np 20', '-np 16'), self.text.replace('--ntasks=20', '--ntasks=16'),
                    self.text.replace('#SBATCH --ntasks=20', '#SBATCH -n 16')):
            self.assertTrue(self.m.lint_runner(bad, 'PRECAL_R1_B3_U'), bad[:80])

    def test_time_not_72h(self):
        for t in ('48:00:00', '2-00:00:00', '3-00:00:01', '71:59:59', 'UNLIMITED'):
            self.assertTrue(self.m.lint_runner(self.text.replace('--time=72:00:00', '--time=' + t), 'PRECAL_R1_B3_U'), t)
        self.assertEqual(self.m.lint_runner(self.text.replace('--time=72:00:00', '--time=3-00:00:00'), 'PRECAL_R1_B3_U'), [])

    def test_other_directives(self):
        for old, new in (('--qos=cpu-60', '--qos=cpu-40'), ('--partition=cpu', '--partition=a100'),
                         ('#SBATCH --no-requeue\n', ''), ('--nodes=1', '--nodes=2')):
            self.assertTrue(self.m.lint_runner(self.text.replace(old, new), 'PRECAL_R1_B3_U'), old)
        self.assertTrue(self.m.lint_runner(self.text + '#SBATCH --array=0-1\n', 'PRECAL_R1_B3_U'))
        self.assertTrue(self.m.lint_runner(self.text.replace('PRECAL_R1_B3_U', 'PRECAL_R1_B3_C'), 'PRECAL_R1_B3_U'))

    def test_no_resume(self):
        self.assertEqual(self.m.lint_deck(self.deck), [])
        self.assertTrue(self.m.lint_deck('read_restart restart/a.bin\n' + self.deck))
        self.assertTrue(self.m.lint_runner(self.text + 'echo read_restart\n', 'PRECAL_R1_B3_U'))
        src = self.w.executor.read_text()
        self.assertNotIn("'resume'", src)

    def test_wall_seconds(self):
        ws = self.m.wall_seconds
        self.assertEqual(ws('72:00:00'), 259200)
        self.assertEqual(ws('3-00:00:00'), 259200)
        self.assertEqual(ws('14-00:00:00'), 14 * 86400)
        self.assertEqual(ws(''), None)
        self.assertEqual(ws('UNLIMITED'), float('inf'))


# ---------------------------------------------------------------- 끝까지 (붙여넣기 → 회수)
class EndToEndTests(Base):
    def test_happy_path(self):
        w = self.ready()
        r = w.exe('start')
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn('START DONE', r.stdout)
        calls = w.calls('sbatch_calls.jsonl')
        self.assertEqual(len(calls), 2)
        for c, case in zip(calls, CASES):
            d = str(w.root / 'cases' / case)
            self.assertEqual(c['argv'], ['--parsable', '--no-requeue', '--partition=cpu', '--qos=cpu-60', '--nodes=1',
                                         '--ntasks=20', '--cpus-per-task=1', '--time=72:00:00', '--job-name=' + case,
                                         '--output=' + d + '/logs/%x_%j.out', '--error=' + d + '/logs/%x_%j.err',
                                         '--chdir=' + d, '--export=ALL', d + '/run.sbatch',
                                         str(w.bin / 'lmp'), str(w.bin / 'mpirun')])
            self.assertFalse([k for k in c['env_keys'] if k.startswith(('SLURM_', 'SBATCH_', 'D3_'))])
        mp = w.calls('mpirun_calls.jsonl')
        self.assertEqual(len(mp), 2)
        self.assertTrue(all(m['ntasks'] == '20' for m in mp))
        before = w.tree()
        s = w.exe('status')
        self.assertEqual(s.returncode, 0, s.stdout)
        self.assertIn('PRECAL_R1_B3_U', s.stdout)
        self.assertIn('234/234', s.stdout)
        self.assertEqual(before, w.tree())       # 읽기 전용
        e = w.exe('endcheck')
        self.assertEqual(e.returncode, 0, e.stdout)
        self.assertEqual(e.stdout.count('TECH_COMPLETE'), 3, e.stdout)   # 두 팔 + 짝 줄
        c = w.exe('collect')
        self.assertEqual(c.returncode, 0, c.stdout)
        tgz = w.root / 'returns' / 'd3_r1b3_return.tar.gz'
        self.assertTrue(tgz.is_file())
        side = (w.root / 'returns' / 'd3_r1b3_return.tar.gz.sha256').read_text().split()
        self.assertEqual(side[0], sha_file(tgz))
        with tarfile.open(str(tgz)) as t:
            names = t.getnames()
            self.assertTrue(all(m.isfile() for m in t.getmembers()))
            self.assertFalse([n for n in names if '/post/' in n or '/restart/' in n or n.endswith('.bin')])
            ret = json.loads(t.extractfile('d3_r1b3_return/return.json').read())
            sums = t.extractfile('d3_r1b3_return/SHA256SUMS').read().decode().splitlines()
            for line in sums:
                h, n = line.split('  ', 1)
                self.assertEqual(hashlib.sha256(t.extractfile('d3_r1b3_return/' + n).read()).hexdigest(), h, n)
            pm = t.extractfile('d3_r1b3_return/PRECAL_R1_B3_U/post_manifest.tsv').read().decode().splitlines()
        self.assertEqual(len(pm), N_FRAMES + 1)
        self.assertEqual(ret['labels'], ['DEVELOPMENT_DATA_ONLY', 'PRECAL_MAP', 'NOT_A_VERDICT'])
        self.assertEqual(ret['arms']['PRECAL_R1_B3_U']['verdict'], 'TECH_COMPLETE')
        self.assertEqual(w.calls('scancel_calls.jsonl'), [])
        again = w.exe('start')
        self.assertNotEqual(again.returncode, 0)
        self.assertEqual(len(w.calls('sbatch_calls.jsonl')), 2)      # 자동 재제출 없음
        self.assertNotEqual(w.exe('collect').returncode, 0)            # 회수 덮어쓰기 없음

    def test_timeout_is_technical_missing(self):
        w = self.ready()
        w.knobs(force_state='TIMEOUT', lmp_mode='short', elapsed='3-00:00:12')
        self.assertEqual(w.exe('start').returncode, 0)
        e = w.exe('endcheck')
        self.assertEqual(e.returncode, 0, e.stdout)
        self.assertIn('TECH_MISSING', e.stdout)
        self.assertIn('72 h', e.stdout)
        self.assertEqual(len(w.calls('sbatch_calls.jsonl')), 2)
        self.assertEqual(w.calls('scancel_calls.jsonl'), [])
        self.assertEqual(w.exe('collect').returncode, 0)

    def test_short_log_is_technical_missing(self):
        w = self.ready()
        w.knobs(lmp_mode='short')
        self.assertEqual(w.exe('start').returncode, 0)
        e = w.exe('endcheck')
        self.assertIn('TECH_MISSING', e.stdout)
        self.assertIn('end_step', e.stdout)

    def test_crash_is_technical_missing(self):
        w = self.ready()
        w.knobs(lmp_mode='crash')
        self.assertEqual(w.exe('start').returncode, 0)
        e = w.exe('endcheck')
        self.assertIn('TECH_MISSING', e.stdout)
        self.assertNotIn('ARM PRECAL_R1_B3_U TECH_COMPLETE', e.stdout)

    def test_not_terminal(self):
        w = self.ready()
        w.knobs(defer=True)
        self.assertEqual(w.exe('start').returncode, 0)
        e = w.exe('endcheck')
        self.assertEqual(e.returncode, 3, e.stdout)
        self.assertIn('NOT_TERMINAL', e.stdout)
        c = w.exe('collect')
        self.assertEqual(c.returncode, 3, c.stdout)
        self.assertFalse((w.root / 'returns').exists())

    def test_sbatch_failure_holds_without_retry(self):
        w = self.ready()
        w.knobs(sbatch_fail=True)
        r = w.exe('start')
        self.assertNotEqual(r.returncode, 0, r.stdout)
        self.assertEqual(len(w.calls('sbatch_calls.jsonl')), 1)       # C 는 내지 않는다
        w.knobs(sbatch_fail=False)
        self.assertNotEqual(w.exe('start').returncode, 0)
        self.assertEqual(len(w.calls('sbatch_calls.jsonl')), 1)


# ---------------------------------------------------------------- 관문마다 실패 (제출 0)
class GateTests(Base):
    def assertHold(self, w, r, word):
        self.assertNotEqual(r.returncode, 0, r.stdout)
        self.assertIn(word, r.stdout)
        self.assertEqual(w.calls('sbatch_calls.jsonl'), [])

    def test_block_md5_broken(self):
        w = self.world()
        text = w.block.read_text().replace('개발 자료', '개발 자뇨', 1)
        r = w.paste(text)
        self.assertIn('붙여넣기가 깨짐', r.stdout)
        self.assertFalse(w.root.exists())
        self.assertEqual(w.calls('sbatch_calls.jsonl'), [])

    def test_pack_sha_mismatch(self):
        w = self.world()
        with open(str(w.pack), 'ab') as f:
            f.write(b'\0')
        r = w.paste()
        self.assertIn('HOLD', r.stdout)
        self.assertIn('pack', r.stdout)
        self.assertFalse(w.root.exists())

    def test_deck_byte_changed(self):
        w = self.ready()
        p = w.root / 'cases' / 'PRECAL_R1_B3_C' / 'in.mixer'
        b = bytearray(p.read_bytes()); b[100] ^= 1; p.write_bytes(bytes(b))
        self.assertHold(w, w.exe('check'), 'cases/PRECAL_R1_B3_C/in.mixer')
        self.assertHold(w, w.exe('start'), 'START REFUSED')

    def test_registration_sha(self):
        w = self.ready()
        p = next((w.root / 'registration').iterdir())
        p.write_text(p.read_text() + ' ')
        self.assertHold(w, w.exe('check'), 'registration')
        self.assertHold(w, w.exe('start'), 'START REFUSED')

    def test_registration_commit_unset(self):
        w = self.world(reg_commit=None)
        r = w.paste()
        self.assertIn('CHECK HOLD', r.stdout)
        self.assertIn('reg_commit', r.stdout)
        self.assertHold(w, w.exe('start'), 'START REFUSED')

    def test_same_name_job(self):
        w = self.ready()
        w.knobs(queue=[['399999', 'PRECAL_R1_B3_C', 'RUNNING', '20', 'cpu-60', 'cpu', '/elsewhere']])
        self.assertHold(w, w.exe('check'), 'same_name')

    def test_cpu_sum(self):
        w = self.ready()
        w.knobs(queue=[['399998', 'other', 'RUNNING', '40', 'cpu-60', 'cpu', '/x']])
        self.assertHold(w, w.exe('check'), 'cpu_sum')
        w.knobs(queue=[['399998', 'other', 'RUNNING', '20', 'cpu-60', 'cpu', '/x']])
        self.assertEqual(w.exe('check').returncode, 0)            # 20 + 40 = 60 ≤ 60
        w.knobs(queue=[['399998', 'other', 'WEIRD', '1', 'cpu-60', 'cpu', '/x']])
        self.assertHold(w, w.exe('check'), 'queue')

    def test_disk_floor(self):
        w = self.ready()
        w.knobs(df_avail=2 * FLOOR - 1)
        self.assertHold(w, w.exe('check'), 'disk')
        w.knobs(df_avail=2 * FLOOR)
        self.assertEqual(w.exe('check').returncode, 0)

    def test_output_folder_exists(self):
        for name in ('post', 'restart', 'log.liggghts', 'job_start.json'):
            w = self.ready()
            p = w.root / 'cases' / 'PRECAL_R1_B3_U' / name
            (p.mkdir() if name in ('post', 'restart') else p.write_text('x'))
            self.assertHold(w, w.exe('check'), 'fresh')

    def test_live_time_limits(self):
        for key, val in (('assoc', 'tester|cpu-60|2-00:00:00'), ('qos', 'cpu-60|48:00:00|cpu=60'),
                         ('sinfo', 'cpu*|up|2-00:00:00'), ('sinfo', 'cpu*|down|14-00:00:00'),
                         ('assoc', 'tester|rtx3090-5|7-00:00:00'), ('qos', 'cpu-60||cpu=40')):
            w = self.ready()
            w.knobs(**{key: val})
            self.assertHold(w, w.exe('check'), 'scheduler')

    def test_runtime_identity(self):
        w = self.ready()
        other = w.t / 'other_lmp'
        other.write_text('not the binary\n')
        self.assertHold(w, w.exe('check', D3_LMP=str(other)), 'runtime')
        self.assertHold(w, w.exe('check', D3_MPIRUN=None), 'runtime')

    def test_libraries_not_found(self):
        # 잡과 같은 제한 환경에서 ldd 가 'not found' 를 내면 제출하지 않는다 (한 번뿐인 start 를 잃지 않게)
        w = self.ready()
        w.knobs(ldd_missing=True)
        self.assertHold(w, w.exe('check'), 'libs')
        calls = w.calls('ldd_calls.jsonl')
        self.assertTrue(calls)
        self.assertFalse([k for c in calls for k in c['env_keys'] if k.startswith(('D3_', 'SLURM_', 'LD_'))])

    def test_scheduler_env_present(self):
        w = self.ready()
        self.assertHold(w, w.exe('check', SLURM_JOB_ID='123'), 'scheduler_env')

    def test_root_override_refused(self):
        # 잡은 제한된 환경 (D3_ 변수 없음) 에서 HOME 으로 자리를 찾는다 → 다른 자리는 처음부터 거부
        w = self.world()
        other = w.home / 'elsewhere'
        r = w.paste(D3_ROOT=str(other))
        self.assertIn('HOLD', r.stdout)
        self.assertNotIn('CHECK PASS', r.stdout)
        self.assertFalse(other.exists())
        self.assertFalse(w.root.exists())

    def test_unpack_refuses_foreign_root(self):
        w = self.world()
        w.root.mkdir()
        (w.root / 'stray').write_text('x')
        r = w.paste()
        self.assertIn('HOLD', r.stdout)
        self.assertNotIn('CHECK PASS', r.stdout)


if __name__ == '__main__':
    unittest.main()
