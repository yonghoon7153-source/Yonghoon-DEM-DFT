#!/usr/bin/env python3
"""test_metal_site_gabia.py — 금속 자리 계산의 붙이는 줄 (문서) 을 뽑아 가짜 gabia 에서 돌려 본다. 확인 · 시작 · 러너 · 도구 · 화면 · 멈추기 · 올리기가 이어지는지 보는 시험이다.

  python3 tools/doping/test_metal_site_gabia.py [이름 …]      python3 … --show 이름 (화면 그대로)

가짜: UMA (작은 퍼텐셜 · fairchem 의 이름만) · pw.x (도구의 _fake_pw) · mpirun · ldd · nvidia-smi · curl · GBRV 묶음 · 원격 저장소. 배치를 찾는 사슬은 짧게 줄이고, 겹친 원자를 버리는 문턱은 끈다 (작은 퍼텐셜은 한 우물에 둘을 넣는다).
진짜: 붙이는 줄 · metal_site_gabia.sh · metal_site.py · 입력 폴더 · 원장 · tmux · git (가짜 원격에 커밋과 push 까지).
⛔ 못 하는 것: 진짜 UMA · QE 의 시간 · 메모리 · 수렴, GPU 조회의 진짜 글, 진짜 GBRV 묶음의 파일 이름은 못 본다. 진짜 저장소와 원격에는 안 쓴다.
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
REPO = os.environ.get('MS_REPO') or os.path.dirname(os.path.dirname(HERE))
SH, DRV, DOC = 'tools/doping/metal_site_gabia.sh', 'tools/doping/metal_site.py', 'kb/projects/cascade_metal_site_line_2026_12_29.md'
BR, LEDGER, IN = 'claude/friendly-meitner-lldvar', 'db/governance/decisions.json', 'db/inputs/cascade_metal_site_2026_12_29'
RAW = 'db/raw/cascade_metal_site_2026_12_29'
RULE = 'D-2026-12-29-cascade-metal-site-dft'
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


FAIR = r'''
import json, os, time
import numpy as np
from ase.calculators.calculator import Calculator, all_changes
DOOR = float(os.environ['FAKE_DOOR'])
C = json.load(open(os.environ['FAKE_TREE'] + '/db/inputs/cascade_metal_site_2026_12_29/cells.json'))
BASE = [np.linalg.norm(v) for k in ('host', 'beta', 'Li2S', 'LiCl') for v in np.array(C[k]['cell'])]
def waves(L):                                                    # 한 변에 드는 물결의 수 — 셀을 몇 배로 늘려도 같은 퍼텐셜이게
    b = next((b for b in BASE if abs(L / b - max(1, round(L / b))) < 2e-3), L)
    return max(1, round(L / b)) * max(1, round(b / 2.5))
class pretrained_mlip:
    @staticmethod
    def get_predict_unit(name, device):
        assert (name, device) == ('uma-s-1p1', 'cuda')
        f = os.environ['FAKE'] + '/uma_absent'
        if os.path.exists(f):
            if os.environ['HF_HUB_OFFLINE'] == '1':
                raise RuntimeError('LocalEntryNotFoundError: offline mode is enabled')
            os.remove(f)
class FAIRChemCalculator(Calculator):
    implemented_properties = ['energy', 'forces', 'stress']
    def __init__(self, p, task_name):
        assert task_name == 'omat'
        super().__init__()
        f = os.environ['FAKE'] + '/uma_crash'
        if os.path.exists(f) and __import__('multiprocessing').parent_process():
            open(f).read() == 'always' or os.remove(f); os._exit(7)
    def calculate(self, atoms=None, properties=('energy',), system_changes=all_changes):
        super().calculate(atoms, properties, system_changes)
        time.sleep(float(os.environ.get('FAKE_SLEEP', 0)))
        x, L = atoms.get_positions(), atoms.cell.lengths()
        w = 2 * np.pi * np.array([waves(v) for v in L]) / L
        e = (1.9 / w ** 2 * (1 - np.cos(w * x))).sum()          # 우물의 뻣뻣함이 어느 셀 · 어느 쪽에서나 같다 (진동의 몫이 반응에서 지워진다)
        if len(atoms) == 128 and 'B' in atoms.get_chemical_symbols():
            e = DOOR
        self.results = dict(energy=float(e), forces=-1.9 / w * np.sin(w * x), stress=np.zeros(6))
'''
PW = r'''
import os, re, sys, time
sys.path.insert(0, os.environ['FAKE_TREE'] + '/tools/doping')
import metal_site as t, json
F = os.environ['FAKE']
assert os.environ.get('OMP_NUM_THREADS') == '1' and os.environ.get('OPAL_PREFIX', '').endswith('/mpi') and sys.argv[1:] == ['-nk', '1', '-in', 'x.in'], sys.argv
if open(F + '/smi').read().strip() != '4' or os.path.exists(F + '/uma_on'):
    sys.exit('GPU 를 같이 쓴다')
x = open('x.in').read()
os.makedirs('tmp', exist_ok=True)
job = 'probe' if os.path.basename(os.path.dirname(os.getcwd())) == 'probe' else os.path.basename(os.getcwd())
sym, pos, cell = t.read_in(x)
e = sum(t._MU[s] for s in sym) + (0.5 * (cell[0][1] / 2.575 - 1) ** 2 * 100 if len(sym) == 2 else 0.0)
pd = re.search(r"^  pseudo_dir = '(.+)'$", x, re.M).group(1)          # 진짜 pw.x 처럼 — 적힌 길로만 찾는다 (12-29: 가짜가 알아서 맞는 폴더를 읽어, 틀린 길을 못 잡았다)
pp = [os.path.join(pd, re.search(r'^  %s [\d.]+ (\S+)$' % s, x, re.M).group(1)) for s in dict.fromkeys(sym)]
for f in pp:
    if not os.path.isfile(f):
        print(t._fake_pw(x, e, 0.1, ['0'] * len(pp)).split('     bravais-lattice')[0] + f'     Error in routine readpp (1):\n     file {f} not found\n\n     stopping ...'); sys.exit(1)
md5 = [__import__('hashlib').md5(open(f, 'rb').read()).hexdigest() for f in pp]
kw = {}
if os.path.exists(F + '/pw_bad') and open(F + '/pw_bad').read().strip() == job:
    kw = dict(error=1)
if os.path.exists(F + '/pw_hang') and open(F + '/pw_hang').read().strip() == job:
    os.remove(F + '/pw_hang')
    import signal
    signal.signal(signal.SIGTERM, signal.SIG_IGN)
    print(t._fake_pw(x, e, 0.1, md5, move=0.0)[:400], flush=True)
    time.sleep(600)
if os.path.exists(F + '/pw_slow') and open(F + '/pw_slow').read().strip() == job:
    while not os.path.exists('tmp/x.EXIT'):
        time.sleep(0.2)
    os.remove(F + '/pw_slow')
    print(t._fake_pw(x, e, 0.1, md5, move=0.3, stop=2) + '\n     Program stopped by user request\n'); sys.exit(0)
print(t._fake_pw(x, e, 0.1, md5, move=0.05 if "'relax'" in x else 0.0, **kw), end='')
sys.exit(1 if kw else 0)
'''


def ledger(D, new):
    """저장소 사본의 원장에서 결정을 고친다 (없으면 더한다)."""
    p = os.path.join(D, LEDGER)
    d = json.loads(rd(p))
    L = {x['id']: x for x in d['decisions']}
    for i, k in new.items():
        L[i] = dict(L.get(i, {}), **k)
    d['decisions'] = list(L.values())
    put(p, json.dumps(d, ensure_ascii=False, indent=2) + '\n')


def shipped():
    """도구가 부르는 저장소 모듈이 다 실려 가는가 → 빠진 것. 도구는 함수 안의 import 까지, 나머지는 파일 맨 위의 것만 따라간다 (12-29: 셀 크기 단계에서만 부르는 모듈 하나가 빠져 있었다)."""
    pins = {x[66:] for x in re.search(r'^PINS="(.*?)"$', rd(os.path.join(REPO, SH)), re.S | re.M).group(1).split('\n')}
    at = {f[:-3]: os.path.join('tools', d, f) for d in os.listdir(os.path.join(REPO, 'tools')) if os.path.isdir(os.path.join(REPO, 'tools', d)) for f in os.listdir(os.path.join(REPO, 'tools', d)) if f.endswith('.py')}
    need, todo = set(), [DRV]
    while todo:
        p = todo.pop()
        need.add(p)
        todo += [at[m] for m in re.findall(r'^' + r'[ \t]*' * (p == DRV) + r'(?:from|import) ([A-Za-z_]\w*)', rd(os.path.join(REPO, p)), re.M) if m in at and at[m] not in need]
    return sorted(need - pins)


def seed(T, patch=()):
    """필요한 파일만 베낀 저장소 → (폴더, 붙이는 줄). 사슬을 줄인 규칙 · 가짜 PP 의 지문으로 바꾸고 지문을 다시 낸다."""
    D, root = os.path.join(T, 'seed'), os.path.join(T, 'data')
    s0 = rd(os.path.join(REPO, SH))
    pins = re.search(r'^PINS="(.*?)"$', s0, re.S | re.M).group(1).split('\n')
    names = [x[66:] for x in pins]
    chk(T[-6:], all(sha(open(os.path.join(REPO, n), 'rb').read()) == x[:64] for n, x in zip(names, pins)), '스크립트에 박힌 지문이 저장소의 파일과 같다')
    chk(T[-6:], shipped() == [], '도구가 부르는 저장소 모듈이 다 실려 간다', str(shipped()))
    for n in [x for x in names if not x.endswith('SHA256SUMS')] + [LEDGER] + [f'{IN}/{f}' for f in os.listdir(os.path.join(REPO, IN))]:
        os.makedirs(os.path.dirname(os.path.join(D, n)), exist_ok=True)
        shutil.copyfile(os.path.join(REPO, n), os.path.join(D, n))
    sys.path.insert(0, os.path.join(REPO, 'tools/doping'))
    import metal_site as t
    # 규칙: 사슬만 줄이고, 비준된 개정 1 의 수를 그것에 맞춘다
    r = json.loads(rd(os.path.join(D, IN, 'rules.json')))
    r.update(gens=2, hop_moves=2, allow=[])
    put(os.path.join(D, IN, 'rules.json'), json.dumps(r, ensure_ascii=False, indent=1) + '\n')
    ledger(D, {RULE + '-amend1': dict(id=RULE + '-amend1', status='active', decision_state='active', machine=json.loads(json.dumps(t.machine(r))))})
    # PP: 네 파일과 금속 묶음을 가짜로
    drv, z = rd(os.path.join(D, DRV)), dict(Li=3, S=6, Cl=7, P=5)
    pp = dict(re.findall(r"'(Li|S|Cl|P)': \('(\S+?)', '[0-9a-f]{64}'\)", drv))
    chk(T[-6:], len(pp) == 4, 'B 카드의 PP 넷')
    for e, f in pp.items():
        b = f'<UPF>\n<PP_HEADER element="{e}" z_valence="{z[e]}.00"/>\n</UPF>\n'
        put(os.path.join(root, 'work/pseudo', f), b)
        drv = re.sub(rf"('{e}': \('{re.escape(f)}', ')[0-9a-f]{{64}}", lambda m: m.group(1) + sha(b), drv)
    assert drv.count('\nTOUCH = 1.7 ') == 1
    put(os.path.join(D, DRV), drv.replace('\nTOUCH = 1.7 ', '\nTOUCH = -1.0 '))
    t._fake_tar(os.path.join(T, 'gbrv.tar.gz'), {'Zn': 20, 'Al': 3, 'Ga': 19, 'In': 13, 'Y': 11, 'La': 11, 'Ge': 14})
    tar = sha(open(os.path.join(T, 'gbrv.tar.gz'), 'rb').read())
    put(os.path.join(D, DRV), rd(os.path.join(D, DRV)).replace(t.TAR_SHA, tar))
    for n, a, b in patch:
        x = rd(os.path.join(D, n))
        assert x.count(a) >= 1, (n, a)
        put(os.path.join(D, n), x.replace(a, b))
    t.write_sums(os.path.join(D, IN))
    # 스크립트: 새 지문 · 폴더만 가짜 자리로
    s = s0.replace(t.TAR_SHA, tar)
    for x in pins:
        s = s.replace(x, sha(open(os.path.join(D, x[66:]), 'rb').read()) + x[64:])
    s = s.replace('/data/', root + '/')
    put(os.path.join(D, SH), s)
    doc = rd(os.path.join(REPO, DOC))
    line = re.search(r'^```bash\n(set \+H.*?)\n```$', doc, re.S | re.M).group(1)
    chk(T[-6:], line.count(sha(s0)) == 1 and '\n' not in line, '문서의 줄이 이 스크립트의 지문을 확인한다')
    return D, line.replace(sha(s0), sha(s)).replace('/data/', root + '/'), json.loads(rd(os.path.join(D, IN, 'door.json')))['E']


class Box:
    """가짜 gabia 하나 — 저장소 사본 · 원격 · 프로그램 · tmux 소켓을 따로 둔다."""

    def __init__(self, name, patch=()):
        self.name = name
        self.T = T = tempfile.mkdtemp(prefix='ms_', dir=os.environ.get('TMPDIR'))
        D, self.line, door = seed(T, patch)
        self.F, self.K = os.path.join(T, 'fake'), os.path.join(T, 'data/work')
        B, A = os.path.join(T, 'bin'), os.path.join(T, 'data/apps')
        git = dict(GIT_CONFIG_GLOBAL='/dev/null', GIT_CONFIG_NOSYSTEM='1', GIT_ALLOW_PROTOCOL='file', GIT_AUTHOR_NAME='t', GIT_AUTHOR_EMAIL='t@t', GIT_COMMITTER_NAME='t', GIT_COMMITTER_EMAIL='t@t')
        self.env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_CONFIG')} | git | dict(
            PATH=B + ':' + os.environ['PATH'], HOME=os.path.join(T, 'home'), TMUX_TMPDIR=os.path.join(T, 'tm'), FAKE=self.F, FAKE_TREE=D, FAKE_DOOR=repr(door), POLL='0.2', GPU_POLL='1', RETRY_WAIT='1', MIN_GB='0', MIN_MEM='1', NT='1')
        for k in ('TMUX', 'OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'):        # 스크립트가 스스로 정하는지 본다
            self.env.pop(k, None)
        for d in ('home', 'tm', 'fake'):
            os.makedirs(os.path.join(T, d))
        put(self.F + '/smi', '4\n')
        put(B + '/nvidia-smi', f'#!/bin/sh\ncase "$*" in *compute-apps*) cat {self.F}/apps 2>/dev/null; exit 0;; *name,*) echo "Fake A6000, $(cat {self.F}/smi) MiB";; *memory.used,memory.total*) echo "$(cat {self.F}/smi), 49140";; *) cat {self.F}/smi;; esac\n', True)
        put(B + '/ldd', f'#!/bin/sh\nprintf "\\tlibmpi.so.40 => {A}/mpi/lib/libmpi.so.40 (0x0)\\n\\tlibc.so.6 => /lib/x86_64-linux-gnu/libc.so.6 (0x0)\\n"\n', True)
        put(B + '/curl', f'#!/bin/sh\nwhile [ $# -gt 0 ]; do [ "$1" = -o ] && o=$2; shift; done\ncp {T}/gbrv.tar.gz "$o"\n', True)
        put(A + '/mpi/lib/libmpi.so.40', '')
        put(A + '/mpi/bin/mpirun', '#!/bin/bash\n[ "$OMPI_ALLOW_RUN_AS_ROOT$OMPI_ALLOW_RUN_AS_ROOT_CONFIRM" = 11 ] || { echo root; exit 1; }\nwhile [ "${1##*/}" != pw.x ]; do shift; done\nexec "$@"\n', True)
        put(self.F + '/pw.py', PW)
        put(self.F + '/site/fairchem/core/__init__.py', FAIR)
        put(self.F + '/site/fairchem/__init__.py', '')
        put(A + '/qe-7.4.1-gpu/bin/pw.x', f'#!/bin/bash\nexec {sys.executable} -B -W ignore {self.F}/pw.py "$@"\n', True)
        put(A + '/miniforge3/envs/uma/bin/python', f'#!/bin/bash\n[ -z "$OPAL_PREFIX" ] || {{ echo "QE 의 환경이 새어 나왔다"; exit 1; }}\ncase "$*" in *metal_site.py\\ uma*) touch {self.F}/uma_on; PYTHONPATH={self.F}/site {sys.executable} -B -W ignore "$@"; r=$?; rm -f {self.F}/uma_on; exit $r;; esac\nPYTHONPATH={self.F}/site exec {sys.executable} -B -W ignore "$@"\n', True)
        self.git('init', '-q', '-b', BR, D)
        self.git('-C', D, 'add', '-A')
        self.git('-C', D, 'commit', '-q', '-m', 'seed')
        self.git('clone', '-q', '--bare', D, T + '/origin.git')
        self.git('clone', '-q', T + '/origin.git', self.K + '/repo')
        self.G, self.R, self.me = self.K + '/runs/metal_site_2026_12_29.log', self.K + '/runs/metal_site_2026_12_29', self.K + '/metal_site_gabia.sh'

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
        self.git('-C', D, 'pull', '-q', '--no-rebase', '--no-edit', self.T + '/origin.git', BR)      # 올린 뒤에는 원격이 앞서 있다
        self.git('-C', D, 'push', '-q', self.T + '/origin.git', BR)

    def allow(self, *codes):
        """사용자가 정한 뒤처럼 — 지나갈 멈춤을 규칙에 적고 지문을 다 다시 낸 판을 저장소에 올린다 (도구를 고쳤으면 그것까지). 붙이는 줄은 새 스크립트의 것."""
        import metal_site as t
        D = self.env['FAKE_TREE']
        r = json.loads(rd(os.path.join(D, IN, 'rules.json')))
        put(os.path.join(D, IN, 'rules.json'), json.dumps(dict(r, allow=list(codes)), ensure_ascii=False, indent=1) + '\n')
        t.write_sums(os.path.join(D, IN))
        a = rd(os.path.join(D, SH))
        b = re.sub(r'^((?:PINS=")?)[0-9a-f]{64}(  )(\S+?)("?)$', lambda m: m.group(1) + sha(open(os.path.join(D, m.group(3)), 'rb').read()) + m.group(2) + m.group(3) + m.group(4), a, flags=re.M)
        assert a != b and self.line.count(sha(a)) == 1
        put(os.path.join(D, SH), b)
        self.line = self.line.replace(sha(a), sha(b))
        self.push()

    def do(self, what, **k):
        return self.sh(f'bash {self.me} {what}', **k)

    def until(self, fn, t=150):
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
    """눈금 단계가 끝나면 멈추고, 지나가기로 정한 판의 줄을 붙이면 같은 폴더에서 대조로 넘어가고, 대조가 어긋나서 멈추고, 올린다 (작은 퍼텐셜이라 Zn 과 Ge 의 값이 뜻이 없다). 도중에 GPU 를 남이 쓰면 기다린다."""
    b = Box(n)
    try:
        b.sh('tmux new-session -d -s zn4 "sleep 300"')
        rc, o = b.start()
        chk(n, rc == 0 and '✅ 시작했다' in o and 'pw.x 확인 지남' in o and '문 앞 확인 지남' in o, 'CPU 의 다른 계산 (tmux zn4) 이 돌아도 확인하고 바로 시작한다', o)
        put(b.F + '/smi', '20000\n')
        ok = b.until(lambda: b.has('now.txt') and 'GPU 가 비기를 기다린다' in rd(b.G + '/now.txt'), 60)
        J = rd(b.R + '/dft.jsonl') if os.path.exists(b.R + '/dft.jsonl') else ''
        time.sleep(1.5)
        chk(n, ok and J == (rd(b.R + '/dft.jsonl') if J else '') and '[진행]' in b.do('watch')[1], '도는 중에 GPU 를 남이 쓰면 비기를 기다린다', b.logs())
        put(b.F + '/smi', '4\n')
        ok = b.until(lambda: b.has('STOPPED.txt') or b.has('END.txt'))
        x = rd(b.G + '/STOPPED.txt') if b.has('STOPPED.txt') else ''
        J = [json.loads(z)['job'] for z in rd(b.R + '/dft.jsonl').splitlines()]
        chk(n, ok and '눈금 단계가 끝났다' in x and J[:7] == [f'LiCl/p{i}' for i in range(7)] and {z.split('/')[0] for z in J} == {'LiCl', 'Li2S', 'Li7', 'host', 'beta'}, '눈금 단계가 끝나면 멈춘다 — 금속은 하나도 시작하지 않았다', b.logs())
        k = len(rd(b.R + '/uma.jsonl').splitlines())
        rc, o = b.start()
        chk(n, b.until(lambda: b.has('STOPPED.txt')) and '눈금 단계가 끝났다' in rd(b.G + '/STOPPED.txt') and len(rd(b.R + '/uma.jsonl').splitlines()) == k, '확인받기 전에는 같은 줄을 다시 붙여도 금속으로 넘어가지 않는다', o + b.logs())
        b.allow('gauge')
        rc, o = b.start()
        chk(n, rc == 0 and '있던 폴더에서 이어서 한다' in o and '✅ 시작했다' in o, '지나가기로 정한 판의 줄을 붙이면 같은 폴더에서 이어 돈다', o)
        ok = b.until(lambda: b.has('STOPPED.txt') or b.has('END.txt'), 200)
        x = rd(b.G + '/STOPPED.txt') if b.has('STOPPED.txt') else ''
        chk(n, ok and '⑩' in x, '대조까지 돌고, 어긋난 대조에서 멈춘다', b.logs())
        rc, o = b.do('watch')
        chk(n, '[멈춤]' in o and '⑩' in o and 'Li7' in o and re.search(r'GPU 시간 \d', o) and not re.search(r'-\d{3,}\.\d', o), '화면: 멈춘 까닭 · 표 · 시간 · 에너지는 안 찍는다', o)
        J = [json.loads(z) for z in rd(b.R + '/dft.jsonl').splitlines()]
        U = [json.loads(z) for z in rd(b.R + '/uma.jsonl').splitlines()]
        chk(n, [z['job'] for z in J][:7] == [f'LiCl/p{i}' for i in range(7)] and {z['job'] for z in J} >= {'Li7/x0', 'host/x0', 'beta/x0', 'beta/x1', 'Zn_P/kd', 'Ge_Li/x0'} and not any(z['job'].startswith(('Al', 'La')) for z in J) and len({z['task'] for z in U}) == len(U) >= 28 * 5, '눈금과 대조의 과제와 잡이 다 적혔고 다음 단계로 넘어가지 않았다', str([z['job'] for z in J]))
        rc, o = b.start()
        chk(n, b.until(lambda: b.has('STOPPED.txt')) and len(rd(b.R + '/dft.jsonl').splitlines()) == len(J), '같은 줄을 다시 붙이면 새로 돌리는 것 없이 같은 자리에서 멈춘다', o + b.logs())
        rc, o = b.do('upload')
        chk(n, rc == 0 and '✅ 올렸다' in o, '올린다', o)
        tree = b.git('-C', b.T + '/origin.git', 'ls-tree', '-r', '--name-only', BR, RAW + '/').split()
        chk(n, len(tree) > 30 and b.git('-C', b.K + '/repo', 'status', '--porcelain') == '', '원격에 새 폴더가 있고 저장소의 작업 폴더는 그대로다', str(tree[:5]))
        rc, o = b.do('upload')
        chk(n, rc == 0 and '이미 올라가 있다' in o, '두 번 올리지 않는다', o)
        b.git('clone', '-q', b.T + '/origin.git', b.T + '/look')
        up = b.T + '/look/' + os.path.dirname(tree[0]).split('/dft')[0]
        rc, o = b.sh(f'{sys.executable} -B -W ignore {b.env["FAKE_TREE"]}/{DRV} read --inp {b.env["FAKE_TREE"]}/{IN} --raw {up} --json {b.T}/r.json')
        r = json.loads(rd(b.T + '/r.json')) if rc == 0 else {}
        chk(n, rc == 0 and r['state']['kind'] == 'STOP' and r['gauge']['needs_host'] in (True, False) and set(r['metals']) == {'Zn', 'Ge'} and r['controls'] == [r['state']['what'][0][1]], '올린 묶음을 저장소의 판독이 출력에서 다시 읽는다', o)
        import metal_site as tool
        b.allow('gauge', 'mix')
        rc, o = b.start()
        chk(n, rc == 0 and '개정 1 · 2 · 3 · 4 active' in o and '있던 폴더에서 이어서 한다' in o and '✅ 시작했다' in o, '섞은 셀로 가는 판의 줄을 붙이면 같은 폴더에서 이어 돈다', o)
        ok = b.until(lambda: b.has('STOPPED.txt') or b.has('END.txt'), 200)
        K = [json.loads(z)['job'] for z in rd(b.R + '/dft.jsonl').splitlines()]
        rc, o = b.do('watch')
        chk(n, ok and b.has('END.txt') and K == [z['job'] for z in J] + tool.mix_jobs() and len(rd(b.R + '/uma.jsonl').splitlines()) == len(U), '섞은 셀 여덟만 차례대로 더 돌고 끝난다 (UMA 는 더 안 돈다)', b.logs() + str(K[len(J):]))
        chk(n, '[끝] S 와 Cl 을 섞은 셀 여덟이 다 끝났다' in o and re.search(r'섞은 셀 \d+\.\d / 6', o) and not re.search(r'-\d{3,}\.\d', o) and {json.loads(z)['stage'] for z in rd(b.R + '/cost.jsonl').splitlines() if '/u' in z} == {'D'}, '화면: 끝 · 섞은 셀의 시간을 따로 센다 · 에너지는 안 찍는다', o)
        rc, o = b.do('upload')
        new = sorted({x.split('/')[3] for x in b.git('-C', b.T + '/origin.git', 'ls-tree', '-r', '--name-only', BR, RAW + '/').split()} - {tree[0].split('/')[3]})
        chk(n, rc == 0 and '✅ 올렸다' in o and len(new) == 1, '새 폴더 하나로 올린다', o)
        b.git('-C', b.T + '/look', 'pull', '-q')
        rc, o = b.sh(f'{sys.executable} -B -W ignore {b.env["FAKE_TREE"]}/{DRV} read --inp {b.env["FAKE_TREE"]}/{IN} --raw {b.T}/look/{RAW}/{new[0]} --json {b.T}/r2.json')
        r = json.loads(rd(b.T + '/r2.json')) if rc == 0 else {}
        chk(n, rc == 0 and r['state']['kind'] == 'END' and set(r['mix']) == {'Zn', 'Ge'} and all(len(x['dD_dft']) == 2 and x['text'] for x in r['mix'].values()) and '섞은 무늬 둘에서 바뀌는 양' in o, '올린 묶음에서 섞은 셀의 판독이 나온다', o)
        f = b.R + '/dft/host__x0/x.out'
        put(f, rd(f) + '/root/secret\n')
        rc, o = b.do('upload')
        chk(n, rc != 0 and '누출' in o, '홈 폴더가 든 출력은 올리지 않는다', o)
    finally:
        b.close()


def pause(n):
    """도는 이완을 세웠다가 마지막 구조에서 잇는다 · UMA 도 세운다."""
    b = Box(n)
    try:
        put(b.F + '/pw_slow', 'Li7__x0')
        rc, o = b.start(FAKE_SLEEP='0.0')
        chk(n, rc == 0 and '✅ 시작했다' in o, '시작한다', o)
        rc, o = b.start()
        chk(n, 'tmux metal 가 이미 있다' in o and '화면을 그대로' in o, '도는 중에는 새로 시작하지 않는다', o)
        rc, o = b.do('upload')
        chk(n, rc != 0 and '아직 돈다' in o, '도는 중에는 올리지 않는다', o)
        chk(n, b.until(lambda: os.path.exists(b.R + '/dft/Li7__x0/tmp')), '느린 이완까지 왔다', b.logs())
        rc, o = b.do('watch')
        chk(n, '[진행] DFT Li7/x0' in o, '화면: 지금 잡', o)
        rc, o = b.do('stop')
        chk(n, rc == 0 and '✅ 멈췄다' in o and b.has('PAUSED.txt'), '세운다 (pw.x 는 EXIT 로)', o + b.logs())
        rc, o = b.do('watch')
        chk(n, '[잠깐 멈춤]' in o, '화면: 잠깐 멈춤', o)
        put(b.env['FAKE_TREE'] + '/tools/doping/li2s_stage2.py', rd(b.env['FAKE_TREE'] + '/tools/doping/li2s_stage2.py') + '\nraise SystemExit("바뀐 공용 도구")\n')
        b.push()
        rc, o = b.start()
        chk(n, rc == 0 and '처음 시작할 때 푼 것으로 이어 돈다' in o and '✅ 시작했다' in o, '그 사이에 저장소의 공용 도구가 바뀌어도 처음 푼 도구로 이어 돈다', o)
        chk(n, b.until(lambda: b.has('STOPPED.txt')), '이어 돈다', b.logs())
        d = b.R + '/dft/Li7__x0/'
        p = [[float(v) for v in x.split()[2:3]] for f in ('x.in.1', 'x.in') for x in rd(d + f).split('ATOMIC_POSITIONS angstrom\n')[1].split('\n')[:1]]
        chk(n, os.path.exists(d + 'x.out.1') and abs(p[1][0] - p[0][0] - 0.3) < 1e-6, '이완은 마지막 구조에서 이어졌다', str(p))
    finally:
        b.close()


def crash(n):
    """일꾼이 죽으면 다시 하고, pw.x 가 오류를 내면 까닭을 적고 멈춘다."""
    b = Box(n)
    try:
        put(b.F + '/uma_crash', '')
        put(b.F + '/uma_absent', '')
        put(b.F + '/pw_bad', 'Li7__s0')
        rc, o = b.start()
        chk(n, '한 번 받는다' in o and '문 앞 확인 지남' in o and '✅ 시작했다' in o, '모델 파일이 사본에 없으면 한 번 받아서 이어 간다', o)
        chk(n, b.until(lambda: b.has('STOPPED.txt')), '멈춘다', b.logs())
        x, g = rd(b.G + '/STOPPED.txt') if b.has('STOPPED.txt') else '', rd(b.G + '/runner.log')
        chk(n, 'Li7/s0' in x and 'QE 오류' in x, 'pw.x 의 오류가 까닭에 적힌다', x)
        chk(n, not os.path.exists(b.F + '/uma_crash') and '로 끝났다' in g and os.path.exists(b.R + '/uma.jsonl'), '죽은 일꾼은 다시 띄워 이어 갔다', g)
    finally:
        b.close()



def mend(n):
    """첫 잡이 도구의 잘못으로 멈췄을 때 — 도구를 고친 판의 줄을 붙이면 멈춘 잡을 옆으로 치우고 처음부터 다시 해서 끝까지 간다. 그냥 바뀐 도구로는 잇지 않는다."""
    b = Box(n)
    try:
        put(b.F + '/pw_bad', 'LiCl__p0')
        b.start()
        chk(n, b.until(lambda: b.has('STOPPED.txt')) and '3 번 이어서 끊겼다' in rd(b.G + '/STOPPED.txt') and not os.path.exists(b.R + '/dft.jsonl'), '첫 잡이 세 번 이어서 끊기면 멈춘다', b.logs())
        f = b.env['FAKE_TREE'] + '/' + DRV
        put(f, rd(f) + '\n# 고친 판\n')
        new = sha(open(f, 'rb').read())[:8]
        b.allow()
        rc, o = b.start()
        chk(n, '다른 판의 도구로 돌던 것이다' in o and new in o and '화면을 그대로' in o and '✅ 시작했다' not in o, '도구가 바뀐 줄은 그 판을 적어 두지 않으면 시작하지 않는다', o)
        os.remove(b.F + '/pw_bad')
        b.allow('tool:' + new, 'redo:LiCl/p0')
        rc, o = b.start()
        chk(n, rc == 0 and '있던 폴더에서 이어서 한다' in o and '✅ 시작했다' in o, '고친 판을 적은 줄이면 같은 폴더에서 이어 돈다', o)
        ok = b.until(lambda: b.has('STOPPED.txt') or b.has('END.txt'))
        J = [json.loads(z)['job'] for z in rd(b.R + '/dft.jsonl').splitlines()] if os.path.exists(b.R + '/dft.jsonl') else []
        old = b.R + '/dft_old/LiCl__p0/1'
        chk(n, ok and '눈금 단계가 끝났다' in rd(b.G + '/STOPPED.txt') and J[:7] == [f'LiCl/p{i}' for i in range(7)] and os.path.exists(old + '/x.out') and not os.path.exists(b.R + '/dft/LiCl__p0/x.out.1'), '멈춘 잡을 처음부터 다시 하고 눈금 단계의 끝까지 간다 (앞의 출력은 옆에 남는다)', b.logs())
        chk(n, [x['sha256'][:8] == new for x in json.loads(rd(b.R + '/run.json'))['tools']] == [False, True], '어느 판으로 돌았는지 적혀 있다')
        rc, o = b.do('upload')
        chk(n, rc == 0 and '✅ 올렸다' in o, '올린다', o)
    finally:
        b.close()


def dead(n):
    """UMA 가 뜰 때마다 죽으면 끝없이 되풀이하지 않고 멈춘다."""
    b = Box(n)
    try:
        put(b.F + '/uma_crash', 'always')
        b.start(RETRY_WAIT='0')
        chk(n, b.until(lambda: b.has('STOPPED.txt')) and '10 번 되풀이했다' in rd(b.G + '/STOPPED.txt'), '같은 자리에서 열 번 돌면 멈춘다', b.logs())
        chk(n, not os.path.exists(b.R + '/uma.jsonl') and os.path.exists(b.R + '/dft.jsonl'), 'LiCl 까지는 했고 UMA 는 하나도 못 했다', b.logs())
    finally:
        b.close()


def refuse(n):
    """시작하지 않아야 하는 때 — 까닭을 말하고, 아무것도 걸지 않는다."""
    def one(word, pre):
        b = Box(n, () if pre else [(DRV, "\nPDIR = '../../pseudo'", "\nPDIR = '../pseudo'")])      # PP 의 길이 한 단 짧으면 시작 전 확인에서 걸린다 — 본 잡과 같은 길로 확인하니까
        try:
            if pre:
                pre(b)
            rc, o = b.start()
            chk(n, word in o and '화면을 그대로' in o and not b.has('runner.log') and not os.path.exists(b.R + '/uma.jsonl'), word, o)
        finally:
            b.close()
    J = [('GPU 가 비어 있지 않다', lambda b: put(b.F + '/smi', '20000\n')), ('B 카드에서 쓴 파일과 다르다', lambda b: put(b.K + '/pseudo/li_pbe_v1.4.uspp.F.UPF', 'x')),
         ('받은 GBRV 묶음의 지문이 다르다', lambda b: put(b.T + '/gbrv.tar.gz', 'x')), ('같은 모델이 아니다', lambda b: b.env.update(FAKE_DOOR='0.0')), ('pw.x 확인', lambda b: put(b.F + '/pw_bad', 'probe')),
         ('남은 메모리가 모자란다', lambda b: b.env.update(MIN_MEM='99999')), ('이 줄이 맞는 기계인가', lambda b: shutil.rmtree(b.T + '/data/apps/qe-7.4.1-gpu')),
         ('QE 오류 readpp', None)]
    with ThreadPoolExecutor(3) as ex:
        list(ex.map(lambda j: one(*j), J))
    b = Box(n)
    try:
        no = dict(status='proposed', decision_state='proposed')
        for i, what in ((RULE + '-amend1', '개정 1 이 비준 전이면 시작하지 않는다'), (RULE, '비준이 풀려 있으면 시작하지 않는다')):
            ledger(b.env['FAKE_TREE'], {i: no})
            b.push()
            rc, o = b.start()
            chk(n, f'{i} 가 active 가 아니다' in o and '화면을 그대로' in o and not b.has('runner.log'), what, o)
        L = {x['id']: x for x in json.loads(rd(b.env['FAKE_TREE'] + '/' + LEDGER))['decisions']}
        ok = dict(status='active', decision_state='active')
        ledger(b.env['FAKE_TREE'], {RULE: ok, RULE + '-amend1': dict(ok, machine=dict(L[RULE + '-amend1']['machine'], W=0.3))})
        b.push()
        rc, o = b.start()
        chk(n, '개정 1 의 수가 입력 폴더의 규칙과 다르다' in o and not b.has('runner.log'), '비준한 판정 폭이 도구의 것과 다르면 시작하지 않는다', o)
        put(b.K + '/metal_site_gabia.sh', 'x')
        t = rd(b.env['FAKE_TREE'] + '/' + DRV)
        put(b.env['FAKE_TREE'] + '/' + DRV, t + '\n')
        b.push()
        rc, o = b.start()
        chk(n, '지문이 안 맞는다' in o and not b.has('runner.log'), '도구가 바뀌었으면 시작하지 않는다', o)
    finally:
        b.close()


def hang(n):
    """굳은 pw.x 는 그 프로그램만 끊고 다시 한다 · 상한에 닿으면 도는 이완을 닫고 멈춘다."""
    b = Box(n)
    try:
        put(b.F + '/pw_hang', 'Li7__s0')
        b.env.update(HANG='12', HANG_KILL='2')                    # tmux 서버가 뜨기 전에 — 러너의 환경은 서버의 것이다
        b.sh('tmux new-session -d -s other "sleep 300"')
        rc, o = b.start()
        chk(n, b.until(lambda: b.has('STOPPED.txt')) and '눈금 단계가 끝났다' in rd(b.G + '/STOPPED.txt'), '굳은 잡을 끊고 다시 해서 끝까지 간다', o + b.logs())
        g = rd(b.G + '/runner.log')
        chk(n, g.count('끝나 끊는다') == 1 and 'Li7/s0: 7 시간이' in g and os.path.exists(b.R + '/dft/Li7__s0/x.out.1') and b.sh('tmux has-session -t other')[0] == 0 and not b.sh(f'pgrep -f {b.F}/pw.py')[1].strip(), '끊은 것은 그 잡뿐이고 남은 프로세스가 없다', g)
        os.remove(b.R + '/dft/Li7__x0/x.out')
        rows = [x for x in rd(b.R + '/dft.jsonl').splitlines() if json.loads(x)['job'] != 'Li7/x0' and not json.loads(x)['job'].startswith(('Li7/kd', 'host', 'beta'))]
        put(b.R + '/dft.jsonl', '\n'.join(rows) + '\n')
        shutil.rmtree(b.R + '/dft/Li7__x0')
        c = rd(b.R + '/cost.jsonl')
        put(b.R + '/cost.jsonl', c + json.dumps(dict(stage='G', s=49.9 * 3600 - 8 - sum(json.loads(x)['s'] for x in c.splitlines()), what='시험')) + '\n')
        put(b.F + '/pw_slow', 'Li7__x0')
        rc, o = b.start()
        chk(n, b.until(lambda: b.has('STOPPED.txt')) and '상한 50' in rd(b.G + '/STOPPED.txt') and not os.path.exists(b.F + '/pw_slow') and not any(json.loads(x)['job'] == 'Li7/x0' for x in rd(b.R + '/dft.jsonl').splitlines()), '상한에 닿으면 도는 이완을 스스로 닫게 하고 멈춘다 (다 푼 것으로 적지 않는다)', o + b.logs())
    finally:
        b.close()


CASES = dict(full=full, pause=pause, crash=crash, mend=mend, dead=dead, hang=hang, refuse=refuse)
if __name__ == '__main__':
    names = [a for a in sys.argv[1:] if not a.startswith('--')] or list(CASES)
    with ThreadPoolExecutor(1 if SHOW else 2) as ex:
        list(ex.map(lambda x: CASES[x](x), names))
    print(f'{sum(OK)}/{len(OK)}')
    sys.exit(0 if all(OK) else 1)
