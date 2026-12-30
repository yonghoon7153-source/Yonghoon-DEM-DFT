#!/usr/bin/env python3
"""test_b2o3_o_check_gabia.py — B2O3 산소 자리 확인 계산의 붙이는 줄 (문서) 을 뽑아 가짜 gabia 에서 돌려 본다. 확인 · 시작 · 러너 · 도구 · 화면 · 멈추기 · 올리기가 이어지는지 보는 시험이다. (뼈대 = test_metal_site_gabia.py)

  python3 tools/doping/test_b2o3_o_check_gabia.py [이름 …]      python3 … --show 이름 (화면 그대로)

가짜: UMA 와 pw.x (b2o3_o_check_test.py 의 장난감 세계 · fairchem 의 이름만) · mpirun · ldd · nvidia-smi · 원격 저장소. 이완과 어닐의 수 · 길이는 줄인다.
진짜: 붙이는 줄 · b2o3_o_check_gabia.sh · b2o3_o_check.py · 입력 폴더 · 원장 · tmux · git (가짜 원격에 커밋과 push 까지).
⛔ 못 하는 것: 진짜 UMA · QE 의 시간 · 메모리 · 수렴, GPU 조회의 진짜 글은 못 본다. 진짜 저장소와 원격에는 안 쓴다.
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.environ.get('OC_REPO') or os.path.dirname(os.path.dirname(HERE))
SH, DRV, DOC, TOY = 'tools/doping/b2o3_o_check_gabia.sh', 'tools/doping/b2o3_o_check.py', 'kb/projects/b2o3_oxygen_check_line_2026_12_30.md', 'tools/doping/b2o3_o_check_test.py'
BR, LEDGER, IN = 'claude/friendly-meitner-lldvar', 'db/governance/decisions.json', 'db/inputs/b2o3_o_check_2026_12_30'
RAW, RULE = 'db/raw/b2o3_o_check_2026_12_30', 'D-2026-12-30-b2o3-oxygen-check'
sys.path.insert(0, os.path.join(REPO, 'tools', 'doping'))
import b2o3_o_check_test as TOYS  # noqa: E402  (장난감 세계 · 가짜 유사퍼텐셜)
rd = lambda p: open(p, encoding='utf-8').read()
sha = lambda b: hashlib.sha256(b if isinstance(b, bytes) else b.encode()).hexdigest()
OK, SHOW = [], '--show' in sys.argv


def chk(name, c, msg, out=''):
    OK.append(bool(c))
    print(f"  {'ok  ' if c else 'FAIL'} [{name}] {msg}" + ('' if c else '\n' + '\n'.join('        | ' + x[:260] for x in out.splitlines()[-16:])), flush=True)


def put(p, s, x=False):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8').write(s)
    if x:
        os.chmod(p, 0o755)


WORLD = r'''
import os, sys
sys.path.insert(0, os.environ['FAKE_TREE'] + '/tools/doping')
import b2o3_o_check_test as T
X = T.X
inp = X.load_inp(os.environ['FAKE_TREE'] + '/db/inputs/b2o3_o_check_2026_12_30')
W = T.World(inp, e_b=0.05, gap=-0.05)
'''
FAIR = WORLD + r'''
import time
if 'FAKE_DOOR' in os.environ:
    W.door = dict(W.door, E=float(os.environ['FAKE_DOOR']))
class pretrained_mlip:
    @staticmethod
    def get_predict_unit(name, device):
        assert (name, device) == ('uma-s-1p1', 'cuda')
        f = os.environ['FAKE'] + '/uma_absent'
        if os.path.exists(f):
            if os.environ['HF_HUB_OFFLINE'] == '1':
                raise RuntimeError('LocalEntryNotFoundError: offline mode is enabled')
            os.remove(f)
def FAIRChemCalculator(p, task_name):
    assert task_name == 'omat'
    f = os.environ['FAKE'] + '/uma_crash'
    if os.path.exists(f) and __import__('multiprocessing').parent_process():
        open(f).read() == 'always' or os.remove(f); os._exit(7)
    time.sleep(float(os.environ.get('FAKE_SLEEP', 0)))
    return W.uma()
'''
PW = WORLD + r'''
import re, time, hashlib
M = X.M
F = os.environ['FAKE']
assert os.environ.get('OMP_NUM_THREADS') == '1' and os.environ.get('OPAL_PREFIX', '').endswith('/mpi') and sys.argv[1:] == ['-nk', '1', '-in', 'x.in'], sys.argv
if open(F + '/smi').read().strip() != '4' or os.path.exists(F + '/uma_on'):
    sys.exit('GPU 를 같이 쓴다')
x = open('x.in').read()
job = 'probe' if os.path.basename(os.path.dirname(os.getcwd())) == 'probe' else os.path.basename(os.getcwd())
sym = M.read_in(x)[0]
pd = re.search(r"^  pseudo_dir = '(.+)'$", x, re.M).group(1)          # 진짜 pw.x 처럼 — 적힌 길로만 찾는다
pp = [os.path.join(pd, re.search(r'^  %s [\d.]+ (\S+)$' % s, x, re.M).group(1)) for s in dict.fromkeys(sym)]
for f in pp:
    if not os.path.isfile(f):
        print(T.fake_out(W, x, ['0'] * len(pp)).split('     bravais-lattice')[0] + f'     Error in routine readpp (1):\n     file {f} not found\n\n     stopping ...'); sys.exit(1)
md5 = [hashlib.md5(open(f, 'rb').read()).hexdigest() for f in pp]
if "startingpot = 'file'" in x and not (os.path.exists('tmp/x.save/charge-density.dat') and os.path.exists('tmp/x.save/wfc1.dat')):
    sys.exit('읽을 전하가 없다')
os.makedirs('tmp/x.save', exist_ok=True)
hit = lambda n: os.path.exists(F + '/' + n) and open(F + '/' + n).read().strip() == job
if hit('pw_hang'):
    os.remove(F + '/pw_hang')
    import signal
    signal.signal(signal.SIGTERM, signal.SIG_IGN)
    print(T.fake_out(W, x, md5)[:400], flush=True)
    time.sleep(600)
if hit('pw_slow'):
    while not os.path.exists('tmp/x.EXIT'):
        time.sleep(0.2)
    os.remove(F + '/pw_slow')
    print(re.split('!    total|     convergence NOT', T.fake_out(W, x, md5))[0] + '\n     Program stopped by user request\n'); sys.exit(0)      # 진짜 pw.x 도 멈추라고 하면 '수렴 안 함' 을 안 쓴다
bad = dict(error=1) if hit('pw_bad') else dict(noconv=1) if hit('pw_noconv') and "'plain'" in x else {}
o = T.fake_out(W, x, md5, **bad)
if not bad:
    T.fake_save('.', *M.read_in(x), job)
print(o, end='')
sys.exit(1 if 'error' in bad else 0)
'''


def ledger(D, new):
    """저장소 사본의 원장에서 결정을 고친다."""
    p = os.path.join(D, LEDGER)
    d = json.loads(rd(p))
    L = {x['id']: x for x in d['decisions']}
    for i, k in new.items():
        L[i] = dict(L.get(i, {}), **k)
    d['decisions'] = list(L.values())
    put(p, json.dumps(d, ensure_ascii=False, indent=2) + '\n')


SMALL = [(DRV, a, b) for a, b in ((r'N_SCAN = 700', 'N_SCAN = 3000'), (r'N_RELAX = {0: 40, 1: 15, 2: 15, 3: 20}', 'N_RELAX = {0: 4, 1: 1, 2: 1, 3: 3}'), (r'N_ANNEAL = {0: 5, 1: 1, 2: 1, 3: 5}', 'N_ANNEAL = {0: 2, 1: 1, 2: 1, 3: 2}'),
                                  (r'N_RELAX2, N_ANNEAL2 = {0: 30, 3: 20}, {0: 2, 3: 2}', 'N_RELAX2, N_ANNEAL2 = {0: 2, 3: 2}, {0: 1, 3: 1}'), ('heat=5.0, hold=50.0, quench=10.0', 'heat=0.01, hold=0.02, quench=0.01'))]


def seed(T, patch=()):
    """필요한 파일만 베낀 저장소 → (폴더, 붙이는 줄). 수를 줄이고 · 가짜 유사퍼텐셜의 지문으로 바꾸고 지문을 다시 낸다."""
    D, root = os.path.join(T, 'seed'), os.path.join(T, 'data')
    s0 = rd(os.path.join(REPO, SH))
    pins = re.search(r'^PINS="(.*?)"$', s0, re.S | re.M).group(1).split('\n')
    names = [x[66:] for x in pins]
    chk(T[-6:], all(sha(open(os.path.join(REPO, n), 'rb').read()) == x[:64] for n, x in zip(names, pins)), '스크립트에 박힌 지문이 저장소의 파일과 같다')
    for n in [x for x in names if not x.endswith('SHA256SUMS')] + [LEDGER, TOY] + [f'{IN}/{f}' for f in os.listdir(os.path.join(REPO, IN))]:
        os.makedirs(os.path.dirname(os.path.join(D, n)), exist_ok=True)
        shutil.copyfile(os.path.join(REPO, n), os.path.join(D, n))
    drv = rd(os.path.join(D, DRV))
    ms = rd(os.path.join(D, 'tools/doping/metal_site.py'))
    pp = dict(re.findall(r"'?(Li|S|Cl|P)'?: \('(\S+?)', '[0-9a-f]{64}'\)", ms)) | dict(re.findall(r"(B|O)=\('(\S+?)', '[0-9a-f]{64}'\)", drv))
    chk(T[-6:], len(pp) == 6, '유사퍼텐셜 여섯')
    for e, f in pp.items():
        b = TOYS.fake_upf(e)
        put(os.path.join(root, 'work/pseudo', f), b)
        ms, drv = (re.sub(rf"(\('{re.escape(f)}', ')[0-9a-f]{{64}}", lambda m: m.group(1) + sha(b), t) for t in (ms, drv))
    put(os.path.join(D, 'tools/doping/metal_site.py'), ms)
    put(os.path.join(D, DRV), drv)
    for n, a, b in SMALL + list(patch):
        x = rd(os.path.join(D, n))
        assert x.count(a) >= 1, (n, a)
        put(os.path.join(D, n), x.replace(a, b))
    m = subprocess.run([sys.executable, '-B', '-c', f"import sys, json; sys.path.insert(0, '{D}/tools/doping'); import b2o3_o_check as X; print(json.dumps(X.machine()))"], capture_output=True, text=True)
    ledger(D, {RULE: dict(machine=json.loads(m.stdout))})
    s = s0
    for x in pins:
        s = s.replace(x, sha(open(os.path.join(D, x[66:]), 'rb').read()) + x[64:])
    s = s.replace('/data/', root + '/')
    put(os.path.join(D, SH), s)
    doc = rd(os.path.join(REPO, DOC))
    line = re.search(r'^```bash\n(set \+H.*?)\n```$', doc, re.S | re.M).group(1)
    chk(T[-6:], line.count(sha(s0)) == 1 and '\n' not in line and doc.count(sha(s0)) == 2, '문서의 줄이 이 스크립트의 지문을 확인한다')
    return D, line.replace(sha(s0), sha(s)).replace('/data/', root + '/')


class Box:
    """가짜 gabia 하나 — 저장소 사본 · 원격 · 프로그램 · tmux 소켓을 따로 둔다."""

    def __init__(self, name, patch=()):
        self.name = name
        self.T = T = tempfile.mkdtemp(prefix='oc_', dir=os.environ.get('TMPDIR'))
        D, self.line = seed(T, patch)
        self.F, self.K = os.path.join(T, 'fake'), os.path.join(T, 'data/work')
        B, A = os.path.join(T, 'bin'), os.path.join(T, 'data/apps')
        git = dict(GIT_CONFIG_GLOBAL='/dev/null', GIT_CONFIG_NOSYSTEM='1', GIT_ALLOW_PROTOCOL='file', GIT_AUTHOR_NAME='t', GIT_AUTHOR_EMAIL='t@t', GIT_COMMITTER_NAME='t', GIT_COMMITTER_EMAIL='t@t')
        self.env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_CONFIG')} | git | dict(
            PATH=B + ':' + os.environ['PATH'], HOME=os.path.join(T, 'home'), TMUX_TMPDIR=os.path.join(T, 'tm'), FAKE=self.F, FAKE_TREE=D, POLL='0.2', GPU_POLL='1', RETRY_WAIT='1', MIN_GB='0', MIN_MEM='1', NT='1')
        for k in ('TMUX', 'OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'):        # 스크립트가 스스로 정하는지 본다
            self.env.pop(k, None)
        for d in ('home', 'tm', 'fake'):
            os.makedirs(os.path.join(T, d))
        put(self.F + '/smi', '4\n')
        put(B + '/nvidia-smi', f'#!/bin/sh\ncase "$*" in *compute-apps*) cat {self.F}/apps 2>/dev/null; exit 0;; *name,*) echo "Fake A6000, $(cat {self.F}/smi) MiB";; *memory.used,memory.total*) echo "$(cat {self.F}/smi), 49140";; *) cat {self.F}/smi;; esac\n', True)
        put(B + '/ldd', f'#!/bin/sh\nprintf "\\tlibmpi.so.40 => {A}/mpi/lib/libmpi.so.40 (0x0)\\n\\tlibc.so.6 => /lib/x86_64-linux-gnu/libc.so.6 (0x0)\\n"\n', True)
        put(A + '/mpi/lib/libmpi.so.40', '')
        put(A + '/mpi/bin/mpirun', '#!/bin/bash\n[ "$OMPI_ALLOW_RUN_AS_ROOT$OMPI_ALLOW_RUN_AS_ROOT_CONFIRM" = 11 ] || { echo root; exit 1; }\nwhile [ "${1##*/}" != pw.x ]; do shift; done\nexec "$@"\n', True)
        put(self.F + '/pw.py', PW)
        put(self.F + '/site/fairchem/core/__init__.py', FAIR)
        put(self.F + '/site/fairchem/__init__.py', '')
        put(A + '/qe-7.4.1-gpu/bin/pw.x', f'#!/bin/bash\nexec {sys.executable} -B -W ignore {self.F}/pw.py "$@"\n', True)
        put(A + '/miniforge3/envs/uma/bin/python', f'#!/bin/bash\n[ -z "$OPAL_PREFIX" ] || {{ echo "QE 의 환경이 새어 나왔다"; exit 1; }}\ncase "$*" in *b2o3_o_check.py\\ uma*) touch {self.F}/uma_on; PYTHONPATH={self.F}/site {sys.executable} -B -W ignore "$@"; r=$?; rm -f {self.F}/uma_on; exit $r;; esac\nPYTHONPATH={self.F}/site exec {sys.executable} -B -W ignore "$@"\n', True)
        self.git('init', '-q', '-b', BR, D)
        self.git('-C', D, 'add', '-A')
        self.git('-C', D, 'commit', '-q', '-m', 'seed')
        self.git('clone', '-q', '--bare', D, T + '/origin.git')
        self.git('clone', '-q', T + '/origin.git', self.K + '/repo')
        self.G, self.R, self.me = self.K + '/runs/b2o3_o_check_2026_12_30.log', self.K + '/runs/b2o3_o_check_2026_12_30', self.K + '/b2o3_o_check_gabia.sh'

    def git(self, *a):
        p = subprocess.run(['git', *a], env=self.env, capture_output=True, text=True)
        assert p.returncode == 0, (a, p.stderr)
        return p.stdout

    def sh(self, cmd, t=150, **env):
        p = subprocess.run(['bash', '-c', cmd], env={**self.env, **env}, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=t, cwd=self.T, stdin=subprocess.DEVNULL)
        if SHOW:
            print(p.stdout)
        return p.returncode, p.stdout

    def start(self, **env):
        return self.sh(self.line, **env)

    def push(self):
        D = self.env['FAKE_TREE']
        self.git('-C', D, 'commit', '-qam', 'x')
        self.git('-C', D, 'push', '-q', self.T + '/origin.git', BR)

    def do(self, what, **k):
        return self.sh(f'bash {self.me} {what}', **k)

    def until(self, fn, t=450):
        t0 = time.time()
        while time.time() - t0 < t:
            if fn():
                return True
            time.sleep(0.3)
        return False

    def has(self, f):
        return os.path.exists(os.path.join(self.G, f))

    def logs(self):
        return '\n'.join(f'--- {f}\n' + rd(os.path.join(self.G, f))[-1500:] for f in ('runner.log', 'uma.log', 'err.log', 'STOPPED.txt') if self.has(f))

    def close(self):
        subprocess.run(['tmux', 'kill-server'], env=self.env, capture_output=True)
        shutil.rmtree(self.T, ignore_errors=True)


def full(n):
    """처음부터 끝까지 — 도중에 GPU 를 남이 쓰면 기다리고, 끝나면 올리고, 올린 것을 저장소의 판독이 읽는다."""
    b = Box(n)
    try:
        b.sh('tmux new-session -d -s zn3b "sleep 300"')
        rc, o = b.start()
        chk(n, rc == 0 and '✅ 시작했다' in o and 'pw.x 확인 지남' in o and '문 앞 확인 지남' in o, 'CPU 의 다른 계산 (tmux zn3b) 이 돌아도 확인하고 바로 시작한다', o)
        rc, o = b.do('watch')
        chk(n, '[진행]' in o and '단계' in o, '화면: 도는 중', o)
        put(b.F + '/smi', '20000\n')
        ok = b.until(lambda: b.has('now.txt') and 'GPU 가 비기를 기다린다' in rd(b.G + '/now.txt'))
        chk(n, ok, '도는 중에 GPU 를 남이 쓰면 비기를 기다린다', b.logs())
        put(b.F + '/smi', '4\n')
        ok = b.until(lambda: b.has('STOPPED.txt') or b.has('END.txt'))
        chk(n, ok and b.has('END.txt') and '다 끝났다' in rd(b.G + '/END.txt'), '끝까지 간다', b.logs())
        J = [json.loads(z) for z in rd(b.R + '/dft.jsonl').splitlines()]
        U = [json.loads(z) for z in rd(b.R + '/uma.jsonl').splitlines()]
        chk(n, J[0]['job'] == 'J/0' and {z['job'].split('/')[0] for z in J} >= {'J', 'B1'} and len({z['task'] for z in U}) == len(U) and sum(z['task'].startswith('a') for z in U) == 8, '6월 구조부터 DFT 로 보고, 어닐은 정한 수만큼 했다', str([z['job'] for z in J]))
        rc, o = b.do('watch')
        chk(n, '[끝]' in o and '올리는 줄' in o and re.search(r'GPU \d', o) and not re.search(r'-\d{3,}\.\d', o), '화면: 끝 · 시간 · 에너지는 안 찍는다', o)
        rc, o = b.start()
        chk(n, b.until(lambda: b.has('END.txt')) and len(rd(b.R + '/dft.jsonl').splitlines()) == len(J), '같은 줄을 다시 붙여도 새로 돌리는 것이 없다', o + b.logs())
        rc, o = b.do('upload')
        chk(n, rc == 0 and '✅ 올렸다' in o, '올린다', o)
        tree = b.git('-C', b.T + '/origin.git', 'ls-tree', '-r', '--name-only', BR, RAW + '/').split()
        chk(n, len(tree) >= 8 and b.git('-C', b.K + '/repo', 'status', '--porcelain') == '', '원격에 새 폴더가 있고 저장소의 작업 폴더는 그대로다', str(tree[:5]))
        rc, o = b.do('upload')
        chk(n, rc == 0 and '이미 올라가 있다' in o, '두 번 올리지 않는다', o)
        b.git('clone', '-q', b.T + '/origin.git', b.T + '/look')
        up = b.T + '/look/' + os.path.dirname(tree[0]).split('/dft')[0]
        rc, o = b.sh(f'{sys.executable} -B -W ignore {b.env["FAKE_TREE"]}/{DRV} read --inp {b.env["FAKE_TREE"]}/{IN} --raw {up} --json {b.T}/r.json')
        r = json.loads(rd(b.T + '/r.json')) if rc == 0 else {}
        chk(n, rc == 0 and r['state'] == 'END' and r['D']['key'] in ('tie', 'warm', 'low') and r['text'].startswith('6월 구조의 셀에서'), '올린 묶음을 저장소의 판독이 출력에서 다시 읽는다', o)
        f = b.R + '/dft/J/0.out'
        put(f, rd(f) + '/root/secret\n')
        rc, o = b.do('upload')
        chk(n, rc != 0 and '누출' in o, '홈 폴더가 든 출력은 올리지 않는다', o)
    finally:
        b.close()


def pause(n):
    """도는 단일점을 세웠다가 다시 한다 · 그 사이에 공용 도구가 바뀌어도 처음 푼 것으로 잇는다."""
    b = Box(n)
    try:
        put(b.F + '/pw_slow', 'J')
        rc, o = b.start()
        chk(n, rc == 0 and '✅ 시작했다' in o, '시작한다', o)
        rc, o = b.start()
        chk(n, 'tmux ocheck 가 이미 있다' in o and '화면을 그대로' in o, '도는 중에는 새로 시작하지 않는다', o)
        rc, o = b.do('upload')
        chk(n, rc != 0 and '아직 돈다' in o, '도는 중에는 올리지 않는다', o)
        chk(n, b.until(lambda: os.path.exists(b.R + '/dft/J/tmp')), '느린 단일점까지 왔다', b.logs())
        rc, o = b.do('watch')
        chk(n, '[진행] DFT J/0' in o, '화면: 지금 단일점', o)
        rc, o = b.do('stop')
        chk(n, rc == 0 and '✅ 멈췄다' in o and b.has('PAUSED.txt') and not os.path.exists(b.R + '/bad.jsonl'), '세운다 (pw.x 는 EXIT 로 · 실패로 세지 않는다)', o + b.logs())
        rc, o = b.do('watch')
        chk(n, '[잠깐 멈춤]' in o, '화면: 잠깐 멈춤', o)
        put(b.env['FAKE_TREE'] + '/tools/doping/li2s_screen.py', rd(b.env['FAKE_TREE'] + '/tools/doping/li2s_screen.py') + '\nraise SystemExit("바뀐 공용 도구")\n')
        b.push()
        rc, o = b.start()
        chk(n, rc == 0 and '처음 시작할 때 푼 것으로 이어 돈다' in o and '있던 폴더에서 이어서 한다' in o and '✅ 시작했다' in o, '그 사이에 저장소의 공용 도구가 바뀌어도 처음 푼 도구로 이어 돈다', o)
        chk(n, b.until(lambda: b.has('END.txt') or b.has('STOPPED.txt')) and b.has('END.txt'), '이어서 끝까지 간다', b.logs())
    finally:
        b.close()


def crash(n):
    """일꾼이 죽으면 다시 하고 · 빠른 섞기가 안 되면 물러나고 · pw.x 가 자꾸 오류를 내면 까닭을 적고 멈춘다."""
    b = Box(n)
    try:
        put(b.F + '/uma_crash', '')
        put(b.F + '/uma_absent', '')
        put(b.F + '/pw_noconv', 'J')
        put(b.F + '/pw_bad', 'B1')
        rc, o = b.start()
        chk(n, '한 번 받는다' in o and '문 앞 확인 지남' in o and '✅ 시작했다' in o, '모델 파일이 사본에 없으면 한 번 받아서 이어 간다', o)
        chk(n, b.until(lambda: b.has('STOPPED.txt') or b.has('END.txt')) and b.has('STOPPED.txt'), '멈춘다', b.logs())
        x, g = rd(b.G + '/STOPPED.txt') if b.has('STOPPED.txt') else '', rd(b.G + '/runner.log')
        chk(n, 'B1/0' in x and '4 번 끊겼다' in x, 'pw.x 가 네 번 끊기면 까닭을 적고 멈춘다', x)
        J = [json.loads(z) for z in rd(b.R + '/dft.jsonl').splitlines()]
        chk(n, [z['way'] for z in J if z['job'].startswith('J/')][:2] == ['nextl', 'nextl'] and 'SCF 가 수렴하지 않았다 — 다시 한다' in g and '앞데우기 끝' in g, '빠른 섞기가 안 되면 12월의 섞기로 다시 했다', g)
        chk(n, not os.path.exists(b.F + '/uma_crash') and '로 끝났다' in g and os.path.exists(b.R + '/uma.jsonl'), '죽은 일꾼은 다시 띄워 이어 갔다', g)
        os.remove(b.F + '/pw_bad')
        rc, o = b.do('upload')
        chk(n, rc == 0 and '✅ 올렸다' in o, '멈춘 채로도 올린다', o)
    finally:
        b.close()


def dead(n):
    """UMA 가 뜰 때마다 죽으면 끝없이 되풀이하지 않고 멈춘다."""
    b = Box(n)
    try:
        put(b.F + '/uma_crash', 'always')
        b.start(RETRY_WAIT='0')
        chk(n, b.until(lambda: b.has('STOPPED.txt')) and '10 번 되풀이했다' in rd(b.G + '/STOPPED.txt'), '같은 자리에서 열 번 돌면 멈춘다', b.logs())
        chk(n, not os.path.exists(b.R + '/uma.jsonl') and not os.path.exists(b.R + '/dft.jsonl'), '아무것도 적지 않았다', b.logs())
    finally:
        b.close()


def hang(n):
    """굳은 pw.x 는 그 프로그램만 끊고 다시 한다 · 상한에 닿으면 도는 단일점을 닫고 멈춘다."""
    b = Box(n)
    try:
        put(b.F + '/pw_hang', 'J')
        b.env.update(HANG='14', HANG_KILL='2')
        b.sh('tmux new-session -d -s other "sleep 300"')
        rc, o = b.start()
        chk(n, b.until(lambda: b.has('STOPPED.txt') or b.has('END.txt')) and b.has('END.txt'), '굳은 단일점을 끊고 다시 해서 끝까지 간다', o + b.logs())
        g = rd(b.G + '/runner.log')
        chk(n, g.count('끝나 끊는다') == 1 and 'J/0: 7 시간이' in g and os.path.exists(b.R + '/dft/J/0.bad1.out') and b.sh('tmux has-session -t other')[0] == 0 and not b.sh(f'pgrep -f {b.F}/pw.py')[1].strip(), '끊은 것은 그 잡뿐이고 남은 프로세스가 없다', g)
        rows = [x for x in rd(b.R + '/dft.jsonl').splitlines() if json.loads(x)['job'].startswith('J/')]
        put(b.R + '/dft.jsonl', '\n'.join(rows) + '\n')
        put(b.R + '/uma.jsonl', '\n'.join(x for x in rd(b.R + '/uma.jsonl').splitlines() if not re.match(r'g/[^J]', json.loads(x)['task'])) + '\n')
        c = rd(b.R + '/cost.jsonl')
        put(b.R + '/cost.jsonl', c + json.dumps(dict(stage='4', s=47.9 * 3600 - 9 - sum(json.loads(x)['s'] for x in c.splitlines()), what='시험')) + '\n')
        for f in os.listdir(b.R + '/dft'):
            if f != 'J':
                shutil.rmtree(b.R + '/dft/' + f)
        put(b.F + '/pw_slow', 'B1')
        rc, o = b.start()
        chk(n, b.until(lambda: b.has('STOPPED.txt')) and '상한 48' in rd(b.G + '/STOPPED.txt') and not os.path.exists(b.F + '/pw_slow') and not any(json.loads(x)['job'].startswith('B1') for x in rd(b.R + '/dft.jsonl').splitlines()), '상한에 닿으면 도는 단일점을 스스로 닫게 하고 멈춘다 (다 푼 것으로 적지 않는다)', o + b.logs())
    finally:
        b.close()


def refuse(n):
    """시작하지 않아야 하는 때 — 까닭을 말하고, 아무것도 걸지 않는다."""
    def one(word, pre):
        b = Box(n, () if pre else [('tools/doping/metal_site.py', "\nPDIR = '../../pseudo'", "\nPDIR = '../pseudo'")])      # 유사퍼텐셜의 길이 한 단 짧으면 시작 전 확인에서 걸린다
        try:
            if pre:
                pre(b)
            rc, o = b.start()
            chk(n, word in o and '화면을 그대로' in o and not b.has('runner.log') and not os.path.exists(b.R + '/uma.jsonl'), word, o)
        finally:
            b.close()
    J = [('GPU 가 비어 있지 않다', lambda b: put(b.F + '/smi', '20000\n')), ('12월에 쓴 파일과 다르다', lambda b: put(b.K + '/pseudo/B.pbe-n-kjpaw_psl.1.0.0.UPF', 'x')),
         ('같은 모델이 아니다', lambda b: b.env.update(FAKE_DOOR='0.0')), ('pw.x 확인', lambda b: put(b.F + '/pw_bad', 'probe')),
         ('남은 메모리가 모자란다', lambda b: b.env.update(MIN_MEM='99999')), ('이 줄이 맞는 기계인가', lambda b: shutil.rmtree(b.T + '/data/apps/qe-7.4.1-gpu')),
         ('QE 오류 readpp', None)]
    with ThreadPoolExecutor(3) as ex:
        list(ex.map(lambda j: one(*j), J))
    b = Box(n)
    try:
        ledger(b.env['FAKE_TREE'], {RULE: dict(status='proposed', decision_state='proposed')})
        b.push()
        rc, o = b.start()
        chk(n, f'{RULE} 가 active 가 아니다' in o and '화면을 그대로' in o and not b.has('runner.log'), '비준 전이면 시작하지 않는다', o)
        L = {x['id']: x for x in json.loads(rd(b.env['FAKE_TREE'] + '/' + LEDGER))['decisions']}
        ledger(b.env['FAKE_TREE'], {RULE: dict(status='active', decision_state='active', machine=dict(L[RULE]['machine'], limit_eV=0.3))})
        b.push()
        rc, o = b.start()
        chk(n, '원장의 수가 도구의 수와 다르다' in o and not b.has('runner.log'), '비준한 문턱이 도구의 것과 다르면 시작하지 않는다', o)
        t = rd(b.env['FAKE_TREE'] + '/' + DRV)
        put(b.env['FAKE_TREE'] + '/' + DRV, t + '\n')
        b.push()
        rc, o = b.start()
        chk(n, '지문이 안 맞는다' in o and not b.has('runner.log'), '도구가 바뀌었으면 시작하지 않는다', o)
    finally:
        b.close()


CASES = dict(full=full, pause=pause, crash=crash, dead=dead, hang=hang, refuse=refuse)
if __name__ == '__main__':
    names = [a for a in sys.argv[1:] if not a.startswith('--')] or list(CASES)
    with ThreadPoolExecutor(1 if SHOW else 2) as ex:
        list(ex.map(lambda x: CASES[x](x), names))
    print(f'{sum(OK)}/{len(OK)}')
    sys.exit(0 if all(OK) else 1)
