#!/usr/bin/env python3
"""test_li2s_stage2_kgy.py — Li₂S 2 단계의 붙이는 줄 (작은 셀 · kgy / 큰 셀 · gabia / 장벽 · kgy — 장벽 줄은 A · B 를 읽은 뒤에 생긴다) 을 노트에서 뽑아 가짜 기계에서 끝까지 돌려 본다. 스크립트 · 러너 · 구동기 · 감시 · 올리기가 한 줄에서 이어지는지 보는 시험이다.

  python3 tools/doping/test_li2s_stage2_kgy.py [이름 …]      python3 … --show 이름 (화면 그대로)      python3 … --mutate [이름 …] (지킴 줄을 하나씩 깨 보고 빨강이 되는지)
  GITBIN=<git 2.25.1 의 bin> python3 …  (kgy 의 옛 git 으로)

가짜: pw.x (구동기의 _fake_pw_main · UMA 의 차가 그대로 나오는 에너지) · mpirun · ldd · nvidia-smi · curl · GBRV 묶음 · hostname · 원격 저장소.
진짜: 붙이는 줄 · 두 스크립트 · 러너 · 구동기 · 감시 · 봉인 · 대상 파일 · 입력 글 · 원장 · tmux · flock · git (가짜 원격에 커밋과 푸시까지).
⛔ 못 하는 것: 진짜 QE 의 시간 · 메모리 · 수렴, 진짜 GBRV 묶음의 파일 이름, 진짜 기계의 GPU 조회 글, 자격 증명을 묻는 화면은 못 본다. 진짜 저장소 · 원격에는 안 쓴다.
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
REPO = os.path.dirname(os.path.dirname(HERE))
rd = lambda p: open(p, encoding='utf-8').read()
sha = lambda b: hashlib.sha256(b if isinstance(b, bytes) else b.encode()).hexdigest()
DRV, RUN, WATCH = (f'tools/doping/{x}' for x in ('li2s_stage2.py', 'run_li2s_stage0_kgy.sh', 'watch_li2s_stage0.sh'))
SHS = {'A': 'tools/doping/li2s_stage2a_kgy.sh', 'B': 'tools/doping/li2s_stage2b_gabia.sh', 'C': 'tools/doping/li2s_stage2c_kgy.sh'}
if not os.path.exists(os.path.join(REPO, SHS['C'])):
    SHS.pop('C')
if not all(os.path.exists(os.path.join(REPO, p)) for p in SHS.values()):
    sys.exit('시작 줄이 저장소에 없다 — 앉히는 법 = tools/doping/li2s_stage2_line/README.md')
S0 = {b: rd(os.path.join(REPO, p)) for b, p in SHS.items()}
DOC = {b: re.search(r'붙이는 줄 = (\S+\.md)', s).group(1) for b, s in S0.items()}
var = lambda b, k: re.search(rf'^(?:.*; )?{k}=([^\s;]+)', S0[b], re.M).group(1)
TARGETS, SEAL, TAR_SHA = {b: var(b, 'TARGETS') for b in SHS}, var('A', 'SEAL'), var('A', 'TAR_SHA')
NAMES = {'A': ('li2s_s2a', 'li2s_s2a_kgy'), 'B': ('li2s_s2b', 'li2s_s2b_gabia'), 'C': ('li2s_s2c', 'li2s_s2c_kgy')}
PINNED = {b: [ln.split('  ')[1].rstrip('"') for ln in re.search(r'PINS="(.*?)"', s, re.S).group(1).split('\n')] for b, s in S0.items()}
LEDGER, BR = 'db/governance/decisions.json', 'claude/friendly-meitner-lldvar'
RULE, CARDID = 'D-2026-12-28-li2s-stage2-dft-check', 'D-2026-12-08-li2s-cathode-doping-screen'
OUTS = re.search(r"^OUTS = '(\S+)'", rd(os.path.join(REPO, DRV)), re.M).group(1)
IN, SHELL = 'db/inputs/li2s_cathode_doping_stage0_2026_12_08', 'db/raw/li2s_cathode_doping_stage0_2026_12_15/gabia/mp/manifest_shell.json'
FHOST = 'fake-host-77'
fences = lambda b: dict(re.findall(r'^## (\S+).*?\n.*?^```bash\n(.*?)\n```$', rd(os.path.join(REPO, DOC[b])), re.S | re.M))
OK, SHOW = [], '--show' in sys.argv


def chk(name, c, msg, out=''):
    OK.append(bool(c))
    print(f"  {'ok  ' if c else 'FAIL'} [{name}] {msg}" + ('' if c else '\n' + '\n'.join('        | ' + x[:300] for x in out.splitlines()[-14:])), flush=True)


def sh(cmd, **kw):
    return subprocess.run(cmd, shell=isinstance(cmd, str), capture_output=True, text=True, **kw)


MK = r'''
import json, os, sys
D, T = sys.argv[1:3]
sys.path.insert(0, D + '/tools/doping')
import li2s_stage2 as Z
for b, f in json.loads(sys.argv[3]).items():
    t = json.load(open(D + '/' + f, encoding='utf-8'))
    J, E = Z.jobs_of(t, b), Z.fake_E(t, b)
    json.dump({j['prefix']: E[j['job']] + (Z.RY_LAST * Z.D.RY_EV if j['kind'] == 'relax' else 0.0) for j in J}, open(f'{T}/sp{b}.json', 'w'))
    json.dump([[j['job'], j['prefix'], 'when' in j] for j in J], open(f'{T}/jobs{b}.json', 'w'))
print('TAR', Z._fake_tar(T + '/gbrv.tar.gz', Z.FAKE_Z))
'''


def seed(T, patch=()):
    """필요한 파일만 베낀 저장소 → (폴더 · {묶음: 스크립트 지문}). PP 묶음의 지문을 가짜 묶음 것으로 바꾸고 계획과 지문을 다시 낸다."""
    D = os.path.join(T, 'seed')
    rel = {p for b in SHS for p in PINNED[b]} | {LEDGER, SHELL, *SHS.values(), *DOC.values()} | {os.path.relpath(os.path.join(r, f), REPO) for r, _, fs in os.walk(os.path.join(REPO, IN)) for f in fs}
    for p in sorted(rel):
        os.makedirs(os.path.dirname(os.path.join(D, p)), exist_ok=True)
        shutil.copyfile(os.path.join(REPO, p), os.path.join(D, p))
    put = lambda p, s: open(os.path.join(D, p), 'w', encoding='utf-8').write(s)
    for p, a, b in patch:
        s = rd(os.path.join(D, p))
        assert s.count(a) == 1, (p, s.count(a), a)
        put(p, s.replace(a, b))
    env = dict(os.environ, OPENBLAS_NUM_THREADS='1', PYTHONDONTWRITEBYTECODE='1')
    r = sh([sys.executable, '-B', '-c', MK, D, T, json.dumps(TARGETS)], env=env)
    assert 'TAR ' in r.stdout, r.stdout[-400:] + r.stderr[-1200:]
    tar, out = r.stdout.split('TAR ')[1].split()[0], {}
    for p in (DRV, *SHS.values()):
        s = rd(os.path.join(D, p)); assert s.count(TAR_SHA) == 1, p; put(p, s.replace(TAR_SHA, tar))
    for b, p in SHS.items():
        r = sh([sys.executable, '-B', os.path.join(D, DRV), 'dft-plan', '--expect-seal', SEAL, '--targets', os.path.join(D, TARGETS[b]), '--bundle', b], env=env)
        assert 'PLAN_SHA=' in r.stdout, r.stdout[-400:] + r.stderr[-800:]
        s = rd(os.path.join(D, p))
        for x in PINNED[b]:
            s, n = re.subn(r'[0-9a-f]{64}(?=  ' + re.escape(x) + r'(?:"|$))', sha(open(os.path.join(D, x), 'rb').read()), s, flags=re.M)
            assert n == 1, (x, n)
        s, n = re.subn(r'PLAN=[0-9a-f]{64}', 'PLAN=' + r.stdout.split('PLAN_SHA=')[1].split()[0], s)
        assert n == 1, n
        put(p, s)
        out[b] = sha(s.replace('/data/', os.path.join(T, '@BOX@', 'data') + '/'))          # 가짜 gabia 의 자리 (상자마다 다르다 — Box 가 다시 센다)
    return D, out


class Box:
    """가짜 기계 하나 — 묶음 A 는 kgy (홈 아래 · 옛 git 도) · B 는 gabia (/data)."""

    def __init__(self, T, name, D, bundle='A', change=None):
        self.T, self.name, self.b = T, name, bundle
        self.C, self.H, self.B = os.path.join(T, name), os.path.join(T, name, 'home'), os.path.join(T, name, 'bin')
        self.data = os.path.join(self.C, 'data')
        self.K, A = (self.H + '/work', self.H + '/apps') if bundle != 'B' else (self.data + '/work', self.data + '/apps')
        self.M = self.H + '/lldvar' if bundle != 'B' else self.K + '/repo'
        self.tm, self.run = NAMES[bundle]
        self.R, self.G = f'{self.K}/runs/{self.run}', f'{self.K}/runs/{self.run}.log'
        for d in (A + '/miniforge3/envs/uma/bin', A + '/qe-7.4.1-gpu/bin', A + '/mpi/bin', A + '/mpi/lib', A + '/cuda/lib', self.K + '/runs', self.B, self.C + '/tm', self.C + '/tmp', self.H):
            os.makedirs(d, exist_ok=True)
        os.chmod(self.C + '/tm', 0o700)
        self.gpu, self.mode, self.web = (os.path.join(self.C, x) for x in ('gpu', 'mode', 'web'))
        self.set(self.gpu, '3803' if bundle != 'B' else '1'); self.set(self.mode, ''); self.set(self.web, 'good')
        self.set(A + '/mpi/lib/libmpi.so.40', ''); self.set(A + '/cuda/lib/libcufft.so.11', '')
        apps = 'echo "Process-level GPU information is restricted."; exit 1' if bundle != 'B' else 'exit 0'
        self.exe(self.B + '/nvidia-smi', f'u=$(cat {self.gpu})\ncase "$*" in *memory.used,memory.total*) echo "$u, 24576";; *memory.used,utilization.gpu*) echo "$u, 12";; *query-gpu=memory.used*) echo "$u";;\n  *query-compute-apps*) {apps};; *) echo fake;; esac')
        self.exe(self.B + '/hostname', f'case "${{1:-}}" in -I) echo "192.0.2.40 ";; *) echo {FHOST};; esac')
        self.exe(self.B + '/ldd', f"printf '\\tlibmpi.so.40 => {A}/mpi/lib/libmpi.so.40 (0x1)\\n\\tlibcufft.so.11 => {A}/cuda/lib/libcufft.so.11 (0x2)\\n'")
        self.exe(self.B + '/curl', f'echo curl >> {self.C}/curl.log; while [ $# -gt 0 ]; do [ "$1" = -o ] && o=$2; shift; done\n'
                 f'case "$(cat {self.web})" in good) cp {T}/gbrv.tar.gz "$o";; bad) echo x > "$o";; *) exit 22;; esac')
        need = '[ "${OMPI_ALLOW_RUN_AS_ROOT:-}${OMPI_ALLOW_RUN_AS_ROOT_CONFIRM:-}" = 11 ] || { echo "mpirun has detected an attempt to run as root." >&2; exit 1; }\n' if bundle == 'B' else ''
        self.exe(A + '/mpi/bin/mpirun', need + 'a=("$@"); i=0; while [ $i -lt ${#a[@]} ]; do case "${a[$i]}" in --oversubscribe) i=$((i + 1));; -np) i=$((i + 2));; *) break;; esac; done; exec "${a[@]:$i}"')
        if os.environ.get('GITBIN') and bundle != 'B':
            os.symlink(os.path.join(os.environ['GITBIN'], 'git'), self.B + '/git')
        self.exe(A + '/miniforge3/envs/uma/bin/python', f'export PYTHONDONTWRITEBYTECODE=1\nexec {sys.executable} -B "$@"')
        self.exe(A + '/qe-7.4.1-gpu/bin/pw.x', '[ "${OMP_NUM_THREADS:-}" = 1 ] || { echo "libgomp: TODO"; exit 1; }\n'
                 f'export FAKE_QE_MODE=$(cat {self.mode}) FAKE_QE_SP={self.C}/sp.json FAKE_QE_LOG={self.C}/qe.log FAKE_QE_DT=0.05 PYTHONDONTWRITEBYTECODE=1\n'
                 f"exec {sys.executable} -B -c 'import sys; sys.path.insert(0, sys.argv.pop(1)); import li2s_stage2 as Z; sys.exit(Z._fake_pw_main(sys.argv[1:]))' {T}/seed/tools/doping \"$@\"")
        self.jobs = json.loads(rd(f'{T}/jobs{bundle}.json'))
        shutil.copy(f'{T}/sp{bundle}.json', self.C + '/sp.json')
        self.set(self.H + '/.gitconfig', '[user]\n\tname = t\n\temail = t@t\n[commit]\n\tgpgsign = false\n[protocol "file"]\n\tallow = always\n')
        keep = {k: v for k, v in os.environ.items() if k in ('GIT_EXEC_PATH',) and bundle != 'B' and os.environ.get('GITBIN')}
        self.env = {'HOME': self.H, 'PATH': f'{self.B}:/usr/local/bin:/usr/bin:/bin', 'LANG': 'C.UTF-8', 'LC_ALL': 'C.UTF-8', 'GIT_CONFIG_NOSYSTEM': '1', 'TMPDIR': self.C + '/tmp', 'TMUX_TMPDIR': self.C + '/tm', 'USER': 'tester',
                    'LOGNAME': 'tester', 'OPENBLAS_NUM_THREADS': '1', 'MIN_FREE_GB': '0', 'GPU_POLL': '1', 'GPU_WAIT_MAX': '60', 'QE_POLL': '1', 'EXIT_WAIT': '20', 'SIG_WAIT': '15', 'GPU_UTIL_GAP': '0', 'GPU_SAMPLE_EVERY': '1', 'WAIT_POLL': '1', **keep}
        self.O, src = os.path.join(self.C, 'origin.git'), os.path.join(self.C, 'seed')
        shutil.copytree(D, src)
        p = os.path.join(src, SHS[bundle])
        self.set(p, rd(p).replace('/data/', self.data + '/'))
        self.sha = sha(rd(p))
        if change:
            change(src)
        g = 'git -c user.name=t -c user.email=t@t -c commit.gpgsign=false'
        r = self.sh(f'cd {src} && git init -q . && git checkout -q -b {BR} && git add -A && {g} commit -q -m base && git clone -q --bare . {self.O} && cd / && mkdir -p {self.K} '
                    + (f'&& git clone -q --no-checkout {self.O} {self.H}/Yonghoon-DEM-DFT && git -C {self.H}/Yonghoon-DEM-DFT worktree add -q --detach {self.M} HEAD' if bundle != 'B' else f'&& git clone -q --no-checkout {self.O} {self.M}'))
        assert r.returncode == 0, r.stderr
        self.src = src
        self.line = {k: v.replace(sha(S0[bundle]), self.sha).replace('/data/', self.data + '/') for k, v in fences(bundle).items()}

    set = staticmethod(lambda p, s: open(p, 'w', encoding='utf-8').write(s))

    def exe(self, p, body):
        self.set(p, '#!/usr/bin/env bash\n' + body + '\n'); os.chmod(p, 0o755)

    def sh(self, c, **env):
        return sh(['bash', '-c', c], cwd=self.H, env={**self.env, **env}, timeout=900)

    def go(self, k, **env):
        r = self.sh(self.line[k], **env)
        self.out = r.stdout + r.stderr
        if SHOW:
            print(f'---- {self.name} · {k}\n{self.out}')
        return self.out

    def watch(self):
        self.out = self.sh(re.fullmatch(r"watch -n 30 '(.*)'", self.line['watch']).group(1)).stdout
        if SHOW:
            print(self.out)
        return self.out

    def advance(self, edits, msg='다른 세션의 커밋'):
        """원격 가지를 한 커밋 앞으로 — edits = {경로: 글 → 글}."""
        for p, f in edits.items():
            q = os.path.join(self.src, p)
            os.makedirs(os.path.dirname(q), exist_ok=True)
            self.set(q, f(rd(q) if os.path.exists(q) else ''))
        r = self.sh(f'cd {self.src} && git add -A && git -c user.name=t -c user.email=t@t -c commit.gpgsign=false commit -q -m "{msg}" && git push -q {self.O} HEAD:{BR}')
        assert r.returncode == 0, r.stderr

    has = lambda self, f: os.path.exists(os.path.join(self.R, f))
    get = lambda self, f: rd(os.path.join(self.R, f)) if self.has(f) else ''
    alive = lambda self: self.sh(f'tmux has-session -t ={self.tm}').returncode == 0
    log = lambda self: rd(self.G + '/runner.log') if os.path.exists(self.G + '/runner.log') else ''

    def until(self, f, t=150):
        t0 = time.time()
        while time.time() - t0 < t:
            if f():
                return True
            time.sleep(0.3)
        return False

    def done(self, t=1500):
        ok = self.until(lambda: any(self.has(x + '.txt') for x in ('END', 'STOPPED', 'PAUSED')), t)
        return ok and self.until(lambda: not self.alive(), 60)

    def recs(self):
        s = self.get('jobs.jsonl')
        return [json.loads(x) for x in s[:s.rfind('\n') + 1].splitlines()]

    def tree(self):
        return self.sh(f'git --git-dir={self.O} ls-tree -r --name-only {BR} {OUTS}').stdout.split()

    calls = lambda self: rd(self.C + '/qe.log').splitlines() if os.path.exists(self.C + '/qe.log') else []
    prefix = lambda self, job: next(p for j, p, _ in self.jobs if j == job)

    def end(self):
        self.sh('tmux kill-server')
        for f in ('runner.pid', 'qe.pid'):
            p = self.get(f).strip()
            if p and self.T in (sh(['bash', '-c', f"tr '\\0' ' ' < /proc/{p}/cmdline"]).stdout):
                sh(['kill', p])


NUM = re.compile(r'-?\d+\.\d{3,}\s*(?:eV|Ry)(?!/bohr)|E3|E2 ')       # 화면에 나오면 안 되는 값 꼴


def quiet(w):
    """화면에서 SCF 의 남은 오차 · 힘 (Ry/bohr) 을 빼고도 에너지 꼴이 없나."""
    return not NUM.search(re.sub(r'남은 오차 \S+ Ry', '', w))


def case_full(k):
    n, must = k.name, [j for j, _, w in k.jobs if not w]
    o, early = k.go('시작'), len(k.recs())
    chk(n, '✅ 시작했다' in o and f'지문 {len(PINNED[k.b])} 개 맞음' in o and '비준돼 있다' in o and '받았다' in o and '⛔' not in o and "watch -n 30 'bash $HOME/work/li2s_stage2a_kgy.sh watch'" in o, '시작 줄 — 지문 · 비준 · PP 묶음 · 계획을 보고 tmux 에서 시작한다', o)
    chk(n, early * 2 < len(must), '첫 잡이 뜨면 바로 돌아온다 (끝까지 붙들지 않는다)', f'돌아왔을 때 끝난 잡 {early}')
    chk(n, '이미 있다' in k.go('시작') and '화면을 그대로' in k.out, '도는 동안 시작 줄을 또 붙이면 거절한다', k.out)
    chk(n, '아직 돈다' in k.go('올리기') and not k.tree(), '⛔음성: 도는 동안에는 올리지 않는다', k.out)
    w = k.watch()
    chk(n, 'Li₂S 2 단계 · DFT · 작은 셀 · kgy' in w and '1 Zn' in w and '6 Br' in w and '기준상' in w and '30' in w and quiet(w), '도는 중의 화면 — 도펀트마다의 진행 · 상한 · 에너지는 안 찍는다', w)
    chk(n, k.done() and k.has('END.txt'), '끝까지 저절로 간다', k.log() + k.get('STOPPED.txt'))
    r = k.recs()
    chk(n, sorted(x['job'] for x in r) == sorted(j for j, _, _ in k.jobs) and all(x['state'] == ('ok' if x['job'] in must else 'skipped') for x in r) and len(k.calls()) == len(must),
        f'잡마다 한 번씩 돌고 다 읽혔다 ({len(must)}) · R4 가 안 걸린 이완은 안 돈다 ({len(r) - len(must)})', str([(x['job'], x['state'], x.get('reason')) for x in r if x['state'] != 'ok'][:12]))
    w = k.watch()
    chk(n, '계산 끝' in w and '올리기 줄을 붙인다' in w and quiet(w), '끝난 화면 — 올리기로 안내한다', w)
    o = k.go('시작')
    chk(n, '✅ 이미 다 끝난 런이다' in o and k.done(120) and len(k.calls()) == len(must) and rd(k.C + '/curl.log').count('curl') == 1, '다 끝난 런에 시작 줄을 또 붙여도 새로 도는 것이 없고 묶음도 다시 안 받는다', o)
    p, keep = k.R + '/software.json', k.get('software.json')
    k.set(p, keep.replace('{', '{"where": "%s/x", ' % k.H, 1))
    chk(n, '누출 검사에 걸렸다' in k.go('올리기') and '화면을 그대로' in k.out and not k.tree(), '⛔음성: 묶음에 홈 경로가 있으면 올리지 않는다', k.out)
    k.set(p, keep.replace('{', '{"note": "by tester", ', 1))
    chk(n, '누출 검사에 걸렸다' in k.go('올리기') and '계정 이름' in k.out and not k.tree(), '⛔음성: 계정 이름이 있어도 올리지 않는다', k.out)
    k.set(p, keep)
    k.exe(k.O + '/hooks/pre-receive', 'exit 1')
    chk(n, 'push 가 안 됐다' in k.go('올리기') or '저장소가 자꾸' in k.out, '⛔음성: 푸시가 거절되면 그렇게 알린다', k.out)
    chk(n, '화면을 그대로' in k.out and not k.tree(), '⛔음성: 거절된 푸시는 저장소에 아무것도 안 남긴다', k.out)
    os.unlink(k.O + '/hooks/pre-receive')
    # 올리는 사이에 다른 세션이 먼저 올렸다 — 한 번 거절된 뒤 새 끝 위에 다시 얹는다
    k.exe(k.B + '/git', f'case " $* " in *" push "*origin*) if [ ! -e {k.C}/raced ]; then : > {k.C}/raced; bash {k.C}/race.sh; fi;; esac\nexec {os.environ["GITBIN"] + "/git" if os.environ.get("GITBIN") else "/usr/bin/git"} "$@"') if not os.environ.get('GITBIN') else None
    k.set(k.C + '/race.sh', f'cd {k.src} && echo x > other.txt && /usr/bin/git add -A && /usr/bin/git -c user.name=t -c user.email=t@t -c commit.gpgsign=false commit -q -m race && /usr/bin/git push -q {k.O} HEAD:{BR}\n')
    o, t = k.go('올리기'), None
    t = k.tree()
    d = sorted({x[len(OUTS) + 1:].split('/')[0] for x in t})
    chk(n, '✅ 올렸다' in o and len(d) == 1 and re.fullmatch(r'kgy_A_\d{4}_\d{6}', d[0]) and f'{OUTS}/{d[0]}/SHA256SUMS' in t and ('다시 얹어' in o or os.environ.get('GITBIN')), '새 폴더 하나로 올라간다 · 그 사이 저장소가 앞으로 갔으면 다시 얹어 올린다', o)
    chk(n, 'other.txt' in k.sh(f'git --git-dir={k.O} ls-tree --name-only {BR}').stdout or os.environ.get('GITBIN'), '다른 세션이 먼저 올린 것도 그대로 있다', o)
    chk(n, '이미 올라가 있다' in k.go('올리기'), '또 붙이면 이미 올라가 있다고 한다', k.out)
    X = k.C + '/x'
    os.makedirs(X); k.sh(f'git --git-dir={k.O} archive {BR} {OUTS} | tar -x -C {X}')
    py = ("import sys, json; sys.path.insert(0, sys.argv[1] + '/tools/doping'); import li2s_stage2 as Z; ctx = Z.D.load_context(sys.argv[3]); raw = sys.argv[2]; T, p, m = Z.load_run(ctx, raw); r = Z.reread(ctx, T, p, m, raw); "
          "c = Z.count(r.values()); print('읽음', c['ok'], c['not_needed'])")
    q = sh([sys.executable, '-B', '-c', py, k.T + '/seed', f'{X}/{OUTS}/{d[0]}' if d else X, SEAL])
    chk(n, f'읽음 {len(must)} {len(k.jobs) - len(must)}' in q.stdout, '올라온 묶음을 저장소에서 다시 읽어 같은 기록이 나온다', q.stdout + q.stderr)


def case_pause(k):
    n = k.name
    k.set(k.mode, k.prefix('T1_C2') + '=hang')
    o = k.go('시작')
    chk(n, '✅ 시작했다' in o and k.until(lambda: len(k.calls()) == 2, 90), '둘째 잡에서 오래 걸리는 기계', o)
    o = k.go('멈춤')
    chk(n, '✅ 멈췄다' in o and k.has('PAUSED.txt') and '잠깐 멈춤' in k.watch(), '멈추는 줄 → 지금 잡을 EXIT 로 세우고 잠깐 멈춘다', o + k.out)
    chk(n, '끝 표시가 없다' in k.go('올리기') and not k.tree(), '⛔음성: 잠깐 멈춘 런은 올리지 않는다 (이어 돌 것이다)', k.out)
    chk(n, '도는 러너가 없다' in k.go('멈춤'), '도는 것이 없으면 멈추는 줄은 그렇게 말한다', k.out)
    k.set(k.mode, '')
    k.advance({DRV: lambda s: s + '\n# 다른 일 때문에 바뀐 구동기\n'})
    o = k.go('시작')
    chk(n, '처음 시작할 때 푼 것으로 이어 돈다' in o and '✅ 시작했다' in o and k.until(lambda: len(k.recs()) >= 3, 120), '그 사이 저장소의 구동기가 바뀌었어도 처음에 푼 것으로 이어 돈다', o + k.log())
    c = [x.split()[1] for x in k.calls()]
    chk(n, c.count(k.prefix('T1_C1')) == 1 and c.count(k.prefix('T1_C2')) == 2 and next(x for x in k.recs() if x['job'] == 'T1_C2')['segments'][1:], '끝난 잡은 다시 안 돌고 멈춘 이완만 이어 돈다', str(c))
    k.sh(f'tmux kill-session -t ={k.tm}')
    k.until(lambda: k.sh(f'kill -0 $(cat {k.R}/runner.pid)').returncode != 0, 40)
    a = len(k.recs())
    o = k.go('시작')
    chk(n, '✅ 시작했다' in o and k.until(lambda: len(k.recs()) > a, 90) and len({x['job'] for x in k.recs()}) == len(k.recs()), '창이 닫혀 끊겨도 같은 줄로 이어 돈다 · 기록이 겹치지 않는다', o + k.log())
    chk(n, k.done() and '✅ 올렸다' in k.go('올리기') and k.tree(), '끝나면 처음에 푼 도구로 올린다', k.out + k.log()[-500:])


def case_r4(k):
    n = k.name
    sp = json.loads(rd(k.C + '/sp.json')); sp[k.prefix('T4_N1')] = sp[k.prefix('T4_C1')] - 0.2
    k.set(k.C + '/sp.json', json.dumps(sp))
    o = k.go('시작')
    chk(n, k.done() and k.has('END.txt') and next(x for x in k.recs() if x['job'] == 'T4_X1')['state'] == 'ok' and sum(x['flags'] == ['not_needed'] for x in k.recs()) == 8, '다른 배치가 0.05 eV 넘게 낮으면 그 배치도 이완한다 (그 하나만)', o + k.log()[-600:])


def case_crash(k):
    n = k.name
    k.set(k.mode, k.prefix('T1_C2') + '=oom')
    o = k.go('시작')
    chk(n, k.done(120) and k.has('STOPPED.txt') and '메모리' in k.get('STOPPED.txt'), '⛔음성: 메모리가 모자라면 멈춘다', o)
    o = k.go('시작')
    chk(n, '되풀이하지 않는다' in o and '화면을 그대로' in o and k.done(60) and len(k.calls()) == 2, '⛔음성: 같은 줄을 다시 붙여도 같은 오류를 되풀이하지 않는다', o)
    chk(n, '✅ 올렸다' in k.go('올리기') and len(k.recs()) == 1, '멈춘 런은 그대로 올릴 수 있다', k.out)


def case_cap(k):
    n = k.name
    k.set(k.mode, k.prefix('T1_C2') + '=hang')
    k.go('시작'); k.until(lambda: len(k.calls()) == 2, 60); k.go('멈춤'); k.done(60)
    k.set(k.mode, '')
    with open(k.R + '/segments.tsv', 'a') as fh:
        t = int(time.time()) - 120000
        fh.write(f'T1_C1\tt1_c1\t9\t{t}\t{t + 108100}\trc=0 끝\n')
    c = len(k.calls())
    o = k.go('시작')
    chk(n, k.done(60) and k.has('STOPPED.txt') and '비용 상한' in k.watch() and len(k.calls()) == c, '⛔음성: 앞서 쓴 GPU 시간이 30 시간이면 다음 잡을 시작하지 않는다', o + k.out)


def case_gpu(k):
    n = k.name
    k.set(k.gpu, '20000')
    o = k.go('시작', START_WAIT='2')
    chk(n, '처음 점검 중이다' in o and not k.calls() and 'GPU' in k.watch(), 'GPU 를 다른 잡이 쓰면 걸어 두고 기다린다', o + k.out)
    k.set(k.gpu, '3803')
    chk(n, k.until(lambda: len(k.calls()) >= 1, 60), '비면 저절로 시작한다', k.log())


def case_tar(k):
    n = k.name
    k.set(k.web, 'none')
    chk(n, '못 받았다' in k.go('시작') and '화면을 그대로' in k.out and not k.calls(), '⛔음성: PP 묶음을 못 받으면 시작하지 않는다', k.out)
    k.set(k.web, 'bad')
    chk(n, '지문이 다르다' in k.go('시작') and not k.calls() and not os.listdir(k.K + '/gbrv'), '⛔음성: 받은 묶음의 지문이 다르면 버리고 시작하지 않는다', k.out)
    k.set(k.web, 'good')
    chk(n, '✅ 시작했다' in k.go('시작') and k.until(lambda: len(k.recs()) >= 1, 60), '제대로 받으면 시작한다', k.out)


def case_big(k):
    """gabia — 앞 계산 (tmux ocheck) 을 기다렸다가 도는 큰 셀 묶음."""
    n, L = k.name, len(k.jobs)
    k.sh('tmux new-session -d -s ocheck "sleep 600"')
    o = k.go('시작')
    chk(n, '✅ 걸어 뒀다' in o and 'ocheck' in o and '⛔' not in o and k.alive() and not k.calls() and f"watch -n 30 'bash {k.K}/li2s_stage2b_gabia.sh watch'" in o, '앞 계산이 돌면 걸어 두고 기다린다', o)
    w = k.watch()
    chk(n, '큰 셀 · gabia' in w and '기다림' in w and 'ocheck' in w, '기다리는 동안의 화면', w)
    chk(n, '기다리던 것을 거뒀다' in k.go('멈춤') and not k.alive() and k.sh('tmux has-session -t =ocheck').returncode == 0, '멈추는 줄은 기다리던 것만 거둔다 (앞 계산은 그대로 둔다)', k.out)
    k.go('시작'); time.sleep(3)
    chk(n, not k.calls(), '앞 계산이 도는 동안에는 pw.x 를 띄우지 않는다', str(k.calls()))
    k.sh('tmux kill-session -t =ocheck')
    chk(n, k.until(lambda: len(k.recs()) >= 3, 120), '앞 계산이 끝나면 저절로 시작한다', k.log())
    w = k.watch()
    chk(n, 'Li₂S 2 단계 · DFT · 큰 셀 · gabia' in w and '무도핑' in w and quiet(w), '도는 중의 화면', w)
    chk(n, k.done() and k.has('END.txt') and len(k.calls()) == L == 25 and all(x['state'] == 'ok' for x in k.recs()), f'끝까지 저절로 간다 ({L} 잡)', k.log()[-800:])
    o, t = k.go('올리기'), k.tree()
    chk(n, '✅ 올렸다' in o and re.search(rf'{OUTS}/gabia_B_\d{{4}}_\d{{6}}/SHA256SUMS', '\n'.join(t)), '큰 셀 묶음도 새 폴더 하나로 올라간다', o)


def case_bar(k):
    """kgy — 장벽 묶음: 견줌 둘 → 도펀트마다 먼 홉 · 탈출 홉."""
    n, L = k.name, len(k.jobs)
    o = k.go('시작')
    chk(n, '✅ 시작했다' in o and f'지문 {len(PINNED[k.b])} 개 맞음' in o and '⛔' not in o and "watch -n 30 'bash $HOME/work/li2s_stage2c_kgy.sh watch'" in o, '시작 줄 — 지문 · 비준 · 첫 잡', o)
    w = k.watch()
    chk(n, 'Li₂S 2 단계 · DFT · 장벽 · kgy' in w and '견줌' in w and '1 Zn' in w and quiet(w), '도는 중의 화면 — 견줌과 도펀트마다의 진행 · 에너지는 안 찍는다', w)
    chk(n, k.done() and k.has('END.txt') and len(k.calls()) == L and all(x['state'] == 'ok' for x in k.recs()) and [x['job'] for x in k.recs()][:2] == ['CAL_ZR', 'CAL_CUI'], f'끝까지 저절로 간다 ({L} 잡 · 견줌이 맨 먼저)', k.log()[-900:] + k.get('STOPPED.txt'))
    o, t = k.go('올리기'), k.tree()
    d = sorted({x[len(OUTS) + 1:].split('/')[0] for x in t})
    chk(n, '✅ 올렸다' in o and len(d) == 1 and re.fullmatch(r'kgy_C_\d{4}_\d{6}', d[0]), '장벽 묶음도 새 폴더 하나로 올라간다', o)
    X = k.C + '/x'
    os.makedirs(X); k.sh(f'git --git-dir={k.O} archive {BR} {OUTS} | tar -x -C {X}')
    py = ("import sys; sys.path.insert(0, sys.argv[1] + '/tools/doping'); import li2s_stage2 as Z; ctx = Z.D.load_context(sys.argv[3]); raw = sys.argv[2]; T, p, m = Z.load_run(ctx, raw); r = Z.reread(ctx, T, p, m, raw); "
          "print('읽음', sum(x['state'] == 'ok' for x in r.values()), Z.r1(T, r))")
    q = sh([sys.executable, '-B', '-c', py, k.T + '/seed', f'{X}/{OUTS}/{d[0]}' if d else X, SEAL])
    chk(n, f'읽음 {L} None' in q.stdout, '올라온 묶음을 다시 읽어도 같고 견줌을 지난다', q.stdout + q.stderr)


def case_bar_r1(k):
    n = k.name
    sp = json.loads(rd(k.C + '/sp.json')); sp[k.prefix('CAL_CUI')] += 0.06
    k.set(k.C + '/sp.json', json.dumps(sp))
    o = k.go('시작')
    chk(n, k.done(120) and k.has('STOPPED.txt') and '규칙 R1' in k.get('STOPPED.txt') and len(k.calls()) == 2, '⛔음성: 견줌 하나가 0.05 eV 넘게 다르면 나머지를 돌리지 않고 멈춘다', o + k.log()[-400:])
    chk(n, '규칙 R1' in k.watch() and quiet(k.out), '멈춘 까닭이 화면에 나온다 (값은 안 찍는다)', k.out)
    o = k.go('시작')
    chk(n, k.done(60) and len(k.calls()) == 2 and '화면을 그대로' in o, '⛔음성: 다시 붙여도 장벽을 돌리지 않는다', o)
    chk(n, '✅ 올렸다' in k.go('올리기') and len(k.recs()) == 2, '멈춘 런은 그대로 올릴 수 있다', k.out)


def edit(rel, f):
    def g(src):
        p = os.path.join(src, rel); s = rd(p); t = f(s); assert t != s; open(p, 'w', encoding='utf-8').write(t)
    return g


def led(i, f):
    def g(s):
        d = json.loads(s)
        for x in d['decisions']:
            if x['id'] == i:
                f(x)
        return json.dumps(d, ensure_ascii=False)
    return edit(LEDGER, g)


REFUSE = {
    'r_pin': (edit(DRV, lambda s: s + '\n'), '도구나 카드가 이 스크립트가 아는 것과 다르다', '구동기가 바뀌었다'),
    'r_target': (edit(TARGETS['A'], lambda s: s + '\n'), '도구나 카드가 이 스크립트가 아는 것과 다르다', '대상 파일이 바뀌었다'),
    'r_prop': (led(RULE, lambda x: x.update(decision_state='proposed', status='proposed')), '원장에 비준된 것으로 없다', '2 단계 결정이 비준 전이다'),
    'r_rat': (led(RULE, lambda x: x.update(ratification={'state': 'pending'})), '원장에 비준된 것으로 없다', '2 단계 결정에 비준 기록이 없다'),
    'r_card': (led(CARDID, lambda x: x.update(decision_state='superseded', status='superseded')), '원장에 비준된 것으로 없다', '카드 결정이 살아 있지 않다'),
    'r_num': (led(RULE, lambda x: x['machine'].update(cap_gpu_h=48)), '입력 계획이 이 기계에서 다르게 나온다', '원장의 상한이 구동기의 수와 다르다'),
    'r_seal': (edit(IN + '/manifest.json', lambda s: s.replace('"', "'", 1)), '도구나 카드가 이 스크립트가 아는 것과 다르다', '봉인한 명단이 바뀌었다'),
    'r_sh': (edit(SHS['A'], lambda s: s + '\n'), 'FAILED', '스크립트가 문서의 지문과 다르다'),
}


def case_refuse(k):
    o = k.go('시작')
    chk(k.name, REFUSE[k.name][1] in o and '화면을 그대로' in o and '✅' not in o and not k.calls() and not k.alive(), f'⛔음성: {REFUSE[k.name][2]} → 시작하지 않는다', o)


def case_misc(k):
    n = k.name
    chk(n, '디스크가 모자란다' in k.go('시작', MIN_FREE_GB='99999999') and not k.calls(), '⛔음성: 디스크가 모자라면 시작하지 않는다', k.out)
    k.sh('tmux new-session -d -s li2s_big "sleep 60"')
    chk(n, 'li2s_big 가 이미 있다' in k.go('시작'), '⛔음성: 앞 줄의 tmux 가 살아 있으면 시작하지 않는다', k.out)
    k.sh('tmux kill-server')
    os.makedirs(k.R, exist_ok=True)
    p = subprocess.Popen(['bash', '-c', 'exec -a "bash run_li2s_stage0_kgy.sh x" sleep 60'])
    k.set(k.R + '/runner.pid', str(p.pid)); time.sleep(0.3)
    chk(n, '러너가 아직 돈다' in k.go('시작') and '아직 돈다' in k.go('올리기'), '⛔음성: 이 폴더의 러너가 살아 있으면 시작하지도 올리지도 않는다', k.out)
    p.kill(); p.wait()
    chk(n, '풀어 둔 도구가 없거나' in k.go('올리기'), '⛔음성: 한 번도 안 돈 런은 올릴 것이 없다', k.out)
    chk(n, '아직 시작하지 않았다' in k.watch() or 'S2' in k.out or '2 단계' in k.out, '시작하기 전의 화면', k.out)
    os.rename(k.H + '/apps/miniforge3/envs/uma/bin/python', k.H + '/apps/py')
    chk(n, 'uma python 이나 GPU pw.x 가 없다' in k.go('시작'), '⛔음성: uma python 이 없으면 시작하지 않는다', k.out)
    chk(n, k.sh('bash $HOME/work/li2s_stage2a_kgy.sh x').returncode == 2, '쓰는 법')


CASES = {'full': case_full, 'pause': case_pause, 'big': case_big, 'r4': case_r4, 'crash': case_crash, 'cap': case_cap, 'gpu': case_gpu, 'tar': case_tar, 'misc': case_misc, **{r: case_refuse for r in REFUSE}, **({'bar': case_bar, 'bar_r1': case_bar_r1} if 'C' in SHS else {})}
BOX = {'big': 'B', 'bar': 'C', 'bar_r1': 'C'}
A_ = SHS['A']
# (파일 · 있는 글 · 바꿀 글 · 빨강이 되어야 하는 경우)
MUT = [(A_, '    pinned "$D" || stop "도구나 카드가', '    true || stop "도구나 카드가', 'r_pin'), (A_, '    pinned "$D" || stop "도구나 카드가', '    true || stop "도구나 카드가', 'r_target'), (A_, '    pinned "$D" || stop "도구나 카드가', '    true || stop "도구나 카드가', 'r_seal'),
       (A_, "d[0].get('decision_state') == 'active' and d[0].get('status') in (None, 'active')", 'True', 'r_card'),
       (A_, " and (d[0].get('ratification') or {}).get('state') == 'ratified'", '', 'r_rat'),
       (A_, 'echo "$TAR_SHA  $TAR.part" | sha256sum -c --quiet - > /dev/null 2>&1 ||', 'true ||', 'tar'),
       (A_, '|| { rm -f "$TAR.part"; stop "GBRV 묶음을 못 받았다', '|| { rm -f "$TAR.part"; true "GBRV 묶음을 못 받았다', 'tar'),
       (A_, 'for s in $T $OTHERS; do', 'for s in $T; do', 'misc'),
       (A_, '  alive && stop "러너가 아직 돈다', '  false && stop "러너가 아직 돈다', 'misc'),
       (A_, '"$i" -ge "${MIN_FREE_GB:-$FREE_GB}" ]', '"$i" -ge 0 ]', 'misc'),
       (A_, '  rm -f "$R/state.txt" "$R/cur.txt" "$G/WAIT" || stop', '  true || stop', 'crash'),
       (A_, 'J) [ -e "$R/cur.txt" ] && break;; C|END) break;;', 'C|END) break;;', 'full'),
       (A_, ' --expect-plan "$PLAN" || stop "입력 계획이', ' --expect-plan "$PLAN" || true "입력 계획이', 'r_num'),
       (A_, '{ has $T || alive; } && stop "아직 돈다', 'false && stop "아직 돈다', 'full'),
       (A_, '&& pinned "$s" && tar -c', '&& false && tar -c', 'pause'),
       (SHS['B'], 'for w in $WAIT_FOR; do', 'for w in ; do', 'big'),
       (SHS['B'], 'OMPI_ALLOW_RUN_AS_ROOT=1 OMPI_ALLOW_RUN_AS_ROOT_CONFIRM=1', 'NOPE=1', 'big'),
       (SHS['B'], 'if [ -e "$G/WAIT" ]; then tmux kill-session', 'if false; then tmux kill-session', 'big'),
       (DRV, "bad += C.leaks(k, x.decode('utf-8', 'replace'), *who)", 'pass', 'full'),
       (DRV, 'if code == 3 and msg != D.QE_CRASH:', 'if False:', 'crash'),
       (DRV, "    if end is None:\n", '    if False:\n', 'pause'),
       (DRV, "if not re.search(r'rejected|fetch first|non-fast-forward', x):", 'if True:', 'full')]


def one(T, D, name):
    k = Box(T, name, D, BOX.get(name, 'A'), change=REFUSE[name][0] if name in REFUSE else None)
    try:
        CASES[name](k)
    except Exception as e:
        chk(name, False, f'시험이 스스로 멈췄다 — {type(e).__name__}: {str(e)[:300]}', getattr(k, 'out', ''))
    finally:
        k.end()


def suite(names, patch=(), par=4):
    n0, T = len(OK), tempfile.mkdtemp(prefix='li2s_s2_kgy_', dir=os.environ.get('TMPDIR'))
    try:
        D, _ = seed(T, patch)
        with ThreadPoolExecutor(par) as ex:
            list(ex.map(lambda x: one(T, D, x), names))
    finally:
        if os.environ.get('KEEP'):
            print('  (임시 폴더 남김:', T + ')')
        else:
            shutil.rmtree(T, ignore_errors=True)
    return OK[n0:]


def main():
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    if '--mutate' in sys.argv:
        todo = [i for i, m in enumerate(MUT) if not a or m[3] in a]
        for i in todo:
            assert rd(os.path.join(REPO, MUT[i][0])).count(MUT[i][1]) == 1, MUT[i][1]
        with ThreadPoolExecutor(int(os.environ.get('PAR', '3'))) as ex:
            R = list(ex.map(lambda i: sh([sys.executable, '-B', os.path.abspath(__file__), '--one-mutant', str(i)]), todo))
        red = 0
        for i, r in zip(todo, R):
            hit = r.returncode == 1 and 'FAIL [' in r.stdout and '시험이 스스로 멈췄다' not in r.stdout; red += hit
            print(('  빨강   ' if hit else '  ⛔ 초록 ') + f'[{MUT[i][3]}] {MUT[i][1].strip()[:90]!r}' + ('' if hit else '\n' + (r.stdout + r.stderr)[-600:]), flush=True)
        print(f'변이 {red}/{len(todo)} 빨강')
        return 0 if red == len(todo) else 1
    if '--one-mutant' in sys.argv:
        m = MUT[int(a[0])]
        return 0 if all(suite([m[3]], [m[:3]], 1)) else 1
    suite(a or list(CASES), par=int(os.environ.get('PAR', '4')))
    print(f'시험 {sum(OK)}/{len(OK)}')
    return 0 if all(OK) else 1


if __name__ == '__main__':
    sys.exit(main())
