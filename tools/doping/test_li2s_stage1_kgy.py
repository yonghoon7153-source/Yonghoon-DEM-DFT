#!/usr/bin/env python3
"""test_li2s_stage1_kgy.py — Li₂S 1 단계의 붙이는 줄 (kb/projects/li2s_stage1_kgy_line_2026_12_28.md → li2s_stage1_kgy.sh) 을 문서에서 뽑아 가짜 kgy 에서 끝까지 돌려 본다.

  python3 tools/doping/test_li2s_stage1_kgy.py [이름 …]      python3 … --show 이름 (화면 그대로)      python3 … --mutate (지킴 줄을 하나씩 깨 보고 빨강이 되는지)
  python3 tools/doping/test_li2s_stage1_kgy.py --repin        도구 · 등록 카드를 고친 뒤: 스크립트의 지문 · 계획과 문서의 지문, 카드의 계획 지문을 다시 적는다 (시작한 뒤에는 쓰지 않는다)
  GITBIN=<git 2.25.1 의 bin> python3 …                         (kgy 의 옛 git 으로)

가짜: UMA (구동기의 _fake_main — 작은 명단 · 장난감 계산기) · nvidia-smi · hostname · 원격 저장소. 진짜: 스크립트 · 구동기의 단계 · 기록 · 묶기 · 판독, tmux, git (가짜 원격에 실제 커밋 · 푸시).
⛔ 못 하는 것: 진짜 UMA 의 에너지 · 메모리 · 속도와 kgy 의 GPU 조회 글, 자격 증명을 묻는 화면은 못 본다. 진짜 저장소 · 원격에는 안 쓴다.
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
DOC, SH, DRV = 'kb/projects/li2s_stage1_kgy_line_2026_12_28.md', 'tools/doping/li2s_stage1_kgy.sh', 'tools/doping/li2s_stage1.py'
CARD, PRE = 'db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json', 'db/properties/li2s_cathode_doping_stage1_prereg_2026_12_28.json'
LEDGER, BR, CAPID = 'db/governance/decisions.json', 'claude/friendly-meitner-lldvar', 'D-2026-12-28-li2s-stage1-uma-cap'
RAW = ['db/raw/li2s_cathode_doping_stage0_2026_12_15/gabia', 'db/raw/li2s_cathode_doping_stage0_2026_12_16/kgy_s0', 'db/raw/li2s_cathode_doping_stage0_2026_12_17/kgy_s03',
       'db/raw/li2s_cathode_doping_stage0_2026_12_24/g0', 'db/raw/li2s_cathode_doping_stage0_2026_12_24/g1', 'db/inputs/li2s_cathode_doping_stage0_2026_12_08']
FHOST, OUTS = 'kgy-fake-host', 'db/raw/li2s_cathode_doping_stage1_2026_12_28'
rd = lambda p: open(p, encoding='utf-8').read()
sha = lambda b: hashlib.sha256(b if isinstance(b, bytes) else b.encode()).hexdigest()
fences = lambda: dict(re.findall(r'^## (\S+).*?\n.*?^```bash\n(.*?)\n```$', rd(os.path.join(REPO, DOC)), re.S | re.M))
OK, SHOW = [], '--show' in sys.argv


def chk(name, c, msg, out=''):
    OK.append(bool(c))
    print(f"  {'ok  ' if c else 'FAIL'} [{name}] {msg}" + ('' if c else '\n' + '\n'.join('        | ' + x for x in out.splitlines()[-12:])), flush=True)


def sh(cmd, **kw):
    return subprocess.run(cmd, shell=isinstance(cmd, str), capture_output=True, text=True, **kw)


def seed(T, patch=()):
    """필요한 파일만 베낀 저장소 → (폴더 · 스크립트 지문). 명단이 작으니 계획 지문만 장난감 것으로 바꾸고 지문을 다시 낸다."""
    D = os.path.join(T, 'seed')
    ls = sh(['git', 'ls-files', '-co', '--exclude-standard', '--', 'tools/doping', 'tools/sei', 'tools/cascade', 'tools/lib', *RAW], cwd=REPO).stdout.split('\n')
    for p in sorted({*filter(None, ls), CARD, PRE, LEDGER, DOC, '.gitignore'}):
        os.makedirs(os.path.dirname(os.path.join(D, p)), exist_ok=True)
        shutil.copyfile(os.path.join(REPO, p), os.path.join(D, p))
    for rel, a, b in patch:
        s = rd(os.path.join(D, rel))
        assert s.count(a) == 1, (rel, s.count(a), a)
        open(os.path.join(D, rel), 'w', encoding='utf-8').write(s.replace(a, b))
    os.environ.update(FAKE_S1_CACHE=os.path.join(T, 'toy.pkl'))
    r = sh([sys.executable, '-B', '-c', f"import sys; sys.path.insert(0, {os.path.join(D, 'tools/doping')!r}); import li2s_stage1 as T; T._fake_main(['plan', '--expect-seal', T.D._read_json(T.S.ROOT + '/' + T.D.MANIFEST_REL)['seal']['sha256']]); "
            "import pickle, os; print('PLAN', T.F.canon_sha(pickle.load(open(os.environ['FAKE_S1_CACHE'], 'rb'))[2]))"], env=dict(os.environ, OPENBLAS_NUM_THREADS='1'))
    assert 'PLAN ' in r.stdout, r.stderr[-800:]
    s = repin_text(rd(os.path.join(D, SH)), D, r.stdout.split('PLAN ')[1].split()[0])
    open(os.path.join(D, SH), 'w', encoding='utf-8').write(s)
    return D, sha(s)


def repin_text(s, root, plan):
    IN = re.search(r'^IN=(\S+)$', s, re.M).group(1)
    s = re.sub(r'^  "\S+  ([^"]+)"$', lambda m: f'  "{sha(open(os.path.join(root, m.group(1).replace("$IN", IN)), "rb").read())}  {m.group(1)}"', s, flags=re.M)
    return re.sub(r'PLAN=\S+', f'PLAN={plan}', s, count=1)


class Kgy:
    def __init__(self, T, name, D, script_sha, how='', change=None):
        self.T, self.name = T, name
        self.C = os.path.join(T, name)
        self.H = os.path.join(self.C, 'home')
        self.B = os.path.join(self.C, 'bin')
        self.W, self.R = os.path.join(self.H, 'work/wt_li2s_s0'), os.path.join(self.H, 'work/runs/li2s_s1_kgy')
        for d in (self.H + '/apps/miniforge3/envs/uma/bin', self.H + '/work/runs', self.B, self.C + '/tm', self.C + '/tmp'):
            os.makedirs(d)
        os.chmod(self.C + '/tm', 0o700)
        self.gpu = os.path.join(self.C, 'gpu')
        self.how = os.path.join(self.C, 'how')
        self.set(self.gpu, '3803'); self.set(self.how, how)
        self.exe(self.B + '/nvidia-smi', f'u=$(cat {self.gpu})\ncase "$*" in *memory.used,memory.total*) echo "$u, 24576";; *memory.used,utilization.gpu*) echo "$u, 12";; *query-gpu=memory.used*) echo "$u";;\n'
                 '  *query-compute-apps*) echo "Process-level GPU information is restricted."; exit 1;; *) echo fake;; esac')
        self.exe(self.B + '/hostname', f'case "${{1:-}}" in -I) echo "192.0.2.40 ";; *) echo {FHOST};; esac')
        if os.environ.get('GITBIN'):
            os.symlink(os.path.join(os.environ['GITBIN'], 'git'), self.B + '/git')
        self.exe(self.H + '/apps/miniforge3/envs/uma/bin/python', f'export PYTHONDONTWRITEBYTECODE=1 FAKE_S1=$(cat {self.how}) FAKE_S1_CACHE={T}/toy.pkl\n'
                 f'case "$1" in */li2s_stage1.py) s=$1; shift; exec {sys.executable} -B -c \'import sys; sys.path.insert(0, sys.argv.pop(1)); import li2s_stage1 as T; sys.exit(T._fake_main(sys.argv[1:]))\' "${{s%/*}}" "$@";; esac\nexec {sys.executable} "$@"')
        self.set(self.H + '/.gitconfig', '[user]\n\tname = t\n\temail = t@t\n[commit]\n\tgpgsign = false\n[protocol "file"]\n\tallow = always\n')
        self.env = {'HOME': self.H, 'PATH': f'{self.B}:/usr/local/bin:/usr/bin:/bin', 'LANG': 'C.UTF-8', 'LC_ALL': 'C.UTF-8', 'GIT_CONFIG_NOSYSTEM': '1', 'TMPDIR': self.C + '/tmp', 'TMUX_TMPDIR': self.C + '/tm',
                    'OPENBLAS_NUM_THREADS': '1', 'MIN_FREE_GB': '0', 'GPU_POLL': '1', 'GPU_UTIL_GAP': '0', 'RETRY_WAIT': '0', 'START_WAIT': '12'}
        self.O = os.path.join(self.C, 'origin.git')
        src = D
        if change:
            src = os.path.join(self.C, 'seed'); shutil.copytree(D, src); change(src)
        g = 'git -c user.name=t -c user.email=t@t -c commit.gpgsign=false'
        r = self.sh(f'cp -a {src} {self.C}/s && cd {self.C}/s && git init -q . && git checkout -q -b {BR} && git add -A && {g} commit -q -m base && git clone -q --bare . {self.O} && cd / && rm -rf {self.C}/s '
                    f'&& git clone -q --no-checkout {self.O} {self.H}/Yonghoon-DEM-DFT && git -C {self.H}/Yonghoon-DEM-DFT worktree add -q --detach {self.H}/lldvar HEAD')
        assert r.returncode == 0, r.stderr
        real, fs = sha(rd(os.path.join(REPO, SH))), fences()
        self.line = {k: v.replace(real, script_sha) for k, v in fs.items()}

    set = staticmethod(lambda p, s: open(p, 'w', encoding='utf-8').write(s))

    def exe(self, p, body):
        self.set(p, '#!/usr/bin/env bash\n' + body + '\n'); os.chmod(p, 0o755)

    def sh(self, c, **env):
        return sh(['bash', '-c', c], cwd=self.H, env={**self.env, **env}, timeout=280)

    def go(self, k, **env):
        r = self.sh(self.line[k], **env)
        self.out = r.stdout + r.stderr
        if SHOW:
            print(f'---- {self.name} · {k}\n{self.out}')
        return self.out

    def watch(self):
        c = re.fullmatch(r"watch -n 30 '(.*)'", self.line['watch']).group(1)
        self.out = self.sh(c).stdout
        if SHOW:
            print(self.out)
        return self.out

    has = lambda self, f: os.path.exists(os.path.join(self.R, f))
    get = lambda self, f: rd(os.path.join(self.R, f)) if self.has(f) else ''

    def until(self, f, t=150):
        t0 = time.time()
        while time.time() - t0 < t:
            if f():
                return True
            time.sleep(0.2)
        return False

    def done(self, t=170):
        ok = self.until(lambda: any(self.has(x + '.txt') for x in ('END', 'STOPPED', 'PAUSED')), t)
        return ok and self.until(lambda: self.sh('tmux has-session -t =li2s_s1').returncode != 0, 20)

    def recs(self):
        out = []
        for f in sorted(os.listdir(self.R + '/rec')) if self.has('rec') else []:
            if f.endswith('.jsonl'):
                s = rd(f'{self.R}/rec/{f}')
                out += [json.loads(x) for x in s[:s.rfind('\n') + 1].splitlines()]
        return out

    def tree(self):
        return self.sh(f'git --git-dir={self.O} ls-tree -r --name-only {BR} {OUTS}').stdout.split()

    def end(self):
        self.sh('tmux kill-server')
        for p in (self.get('runner.pid').strip(),):
            if p:
                sh(['kill', p])


def case_full(k):
    n = k.name
    chk(n, '아직 시작하지 않았다' in k.sh('mkdir -p $HOME/work; cp ' + os.path.join(k.T, 'seed', SH) + " $HOME/work/li2s_stage1_kgy.sh; bash $HOME/work/li2s_stage1_kgy.sh watch").stdout, '시작 전의 화면')
    o = k.go('시작')
    chk(n, '✅ 걸어 뒀다' in o and '지문 14 개 맞음' in o and '비준돼 있다' in o and '⛔' not in o and "watch -n 30 'bash $HOME/work/li2s_stage1_kgy.sh watch'" in o, '시작 줄 — 지문 · 비준 · 계획을 보고 tmux 에서 시작한다', o)
    chk(n, '이미 있다' in k.go('시작') or k.has('END.txt'), '도는 동안 시작 줄을 또 붙이면 거절한다', k.out)
    chk(n, k.done() and k.has('END.txt'), '조각 둘로 끝까지 저절로 간다', k.get('log/runner.log') + k.get('STOPPED.txt'))
    log = k.get('log/runner.log')
    chk(n, [m for m in re.findall(r'\] ([URNB]) 단계', log)][:4] == ['U', 'R', 'N', 'B'], '단계 차례 U → R → N → B', log)
    r = k.recs()
    chk(n, len(r) == len({x['task'] for x in r}) and {x['shard'] for x in r} == {'0/2', '1/2'}, f'과제마다 기록 하나 · 두 조각이 나눠 했다 ({len(r)})')
    w = k.watch()
    chk(n, w.count('[끝]') == 4 and '상한 72 시간' in w and '끝     |' in w and re.search(r'기록   \| ' + str(len(r)) + ' 줄', w) and 'MiB 최대' in w, '끝난 뒤의 화면 — 단계 넷 끝 · 기록 · 시간 · GPU', w)
    o = k.go('시작')
    chk(n, '✅ 걸어 뒀다' in o and k.done() and k.has('END.txt') and len(k.recs()) == len(r), '다 끝난 런에 시작 줄을 또 붙여도 새로 도는 것이 없다', o)
    k.set(k.R + '/software.json', json.dumps({'where': k.H + '/x'}))
    o = k.go('올리기')
    chk(n, '홈 경로' in o and '화면을 그대로' in o and not k.tree(), '⛔음성: 묶음에 홈 경로가 있으면 올리지 않는다', o)
    k.set(k.R + '/software.json', json.dumps({'note': 'on ' + FHOST}))
    chk(n, '기계 이름' in k.go('올리기') and not k.tree(), '⛔음성: 기계 이름이 있어도 올리지 않는다', k.out)
    k.set(k.R + '/software.json', '{}')
    k.exe(k.O + '/hooks/pre-receive', 'exit 1')
    chk(n, '푸시가 안 됐다' in k.go('올리기') and not k.tree(), '⛔음성: 푸시가 거절되면 그렇게 알린다', k.out)
    os.unlink(k.O + '/hooks/pre-receive')
    o = k.go('올리기')
    t = k.tree()
    chk(n, '푸시만 다시' in o and '✅ 올렸다' in o and f'{OUTS}/kgy_END_0/SHA256SUMS' in t and len(t) >= 9, '다시 붙이면 푸시만 다시 한다 — 새 폴더 하나로 올라간다', o)
    chk(n, '이미 올라가 있다' in k.go('올리기'), '또 붙이면 이미 올라가 있다고 한다', k.out)
    X = k.C + '/x'
    os.makedirs(X); k.sh(f'git --git-dir={k.O} archive {BR} {OUTS} | tar -x -C {X}')
    py = k.H + '/apps/miniforge3/envs/uma/bin/python'
    q = k.sh(f"{py} {k.W}/{DRV} read --expect-seal {re.search('SEAL=(\\S+);', rd(os.path.join(REPO, SH))).group(1)} --raw {X}/{OUTS}/kgy_END_0 --out {k.C}/rank.json")
    chk(n, q.returncode == 0 and re.search(r'순위 \d · 보류 \d', q.stdout) and json.loads(rd(k.C + '/rank.json'))['ranking']['g2_mode'] == 'active', '올라온 묶음을 저장소에서 읽어 순위까지 간다', q.stdout + q.stderr)


def case_stop(k):
    n = k.name
    o = k.go('시작')
    chk(n, '✅ 걸어 뒀다' in o and k.until(lambda: len(k.recs()) >= 30, 60), '느린 계산으로 시작한다', o)
    w = k.watch()
    chk(n, '[진행] 대조' in w and '[대기] 이동 경로' in w and '조각 0 |' in w and '조각 1 |' in w and '도는 중' in w and '초째' in w and '시간 더' in w, '도는 중의 화면 — 지금 단계 · 조각마다 과제 · 남은 시간 어림', w)
    chk(n, '아직 돈다' in k.go('올리기') and not k.tree(), '⛔음성: 도는 동안에는 올리지 않는다', k.out)
    k.set(k.how, '')
    o = k.go('멈춤')
    chk(n, '멈추라고 적어 뒀다' in o and k.done(60) and k.has('PAUSED.txt') and '잠깐 멈춤' in k.watch(), '멈추는 줄 → 돌던 과제만 마치고 잠깐 멈춘다', o + k.out)
    a = k.recs()
    chk(n, 30 <= len(a) < 280 and k.go('올리기') and '✅ 올렸다' in k.out and any('/kgy_U_' in p for p in k.tree()), '멈춘 채로도 올릴 수 있다 (폴더 이름에 단계와 남은 과제)', k.out)
    p = k.R + '/rec/U.s0of2.jsonl'
    with open(p, 'a', encoding='utf-8') as fh:
        fh.write('{"task": "cfg:Mg')
    o = k.go('시작')
    b = k.done() and k.has('END.txt') and k.recs()
    chk(n, b and '반쯤 쓰인' in o and b[:0] == [] and len(b) == len({x['task'] for x in b}) and {x['task'] for x in a} <= {x['task'] for x in b} and os.path.exists(p + '.torn'), '같은 시작 줄로 이어 끝까지 · 반쯤 쓰인 줄은 떼고 그 과제만 다시', o + k.get('log/runner.log'))
    chk(n, '✅ 올렸다' in k.go('올리기') and any('/kgy_END_0/' in p for p in k.tree()) and any('/kgy_U_' in p for p in k.tree()), '끝난 뒤 다시 올리면 다른 폴더로 간다', k.out)
    chk(n, '도는 러너가 없다' in k.go('멈춤'), '도는 것이 없으면 멈추는 줄은 그렇게 말한다', k.out)


def case_door(k):
    o = k.go('시작')
    chk(k.name, '문 앞 확인' in o and '러너가 멈췄다' in o and '화면을 그대로' in o and k.done(20) and not k.recs(), '⛔음성: 0 단계와 에너지가 다르면 과제를 하나도 안 하고 멈춘다', o)
    chk(k.name, '문 앞 확인' in k.watch() and '꺼져 있음' in k.out, '멈춘 까닭이 화면에 나온다', k.out)


def case_half(k):
    o = k.go('시작')
    chk(k.name, k.done(60) and k.has('STOPPED.txt') and '문 앞 확인' in k.watch() and 1 <= len(k.recs()) < 60, '⛔음성: 한 조각이 멈추면 다른 조각도 돌던 과제까지만 하고 선다', o + k.get('log/runner.log') + f'기록 {len(k.recs())}')


def case_oom1(k):
    o = k.go('시작')
    chk(k.name, k.done() and k.has('END.txt') and k.get('log/runner.log').count('] U 단계') == 2 and re.search(r'U 단계 — 남은 과제 \d+ · 조각 1', k.get('log/runner.log')) and re.search(r'R 단계 — 남은 과제 \d+ · 조각 2', k.get('log/runner.log')),
        '메모리가 모자란 과제만 한 조각으로 다시 돌고, 다음 단계는 다시 두 조각', o + k.get('log/runner.log'))


def case_oom2(k):
    o = k.go('시작')
    chk(k.name, k.done(90) and k.has('STOPPED.txt') and '한 조각으로도 나아가지 않는다' in k.watch() and len(k.recs()) > 250, '⛔음성: 한 조각으로도 메모리가 모자라면 멈춘다 (나머지는 다 했다)', o + k.get('log/runner.log'))


def case_crash(k):
    o = k.go('시작')
    chk(k.name, k.done() and k.has('END.txt') and '코드 137 로 죽었다 (1 번째)' in k.get('log/runner.log') and k.get('log/runner.log').count('] U 단계') == 1 and len(k.recs()) == len({x['task'] for x in k.recs()}), '조각이 갑자기 죽으면 그 조각만 다시 떠서 이어 간다', o + k.get('log/runner.log'))


def case_cap(k):
    k.sh(f'mkdir -p {k.R}/clock && echo "$(( $(date +%s) - 259300 )) $(( $(date +%s) - 60 ))" > {k.R}/clock/1.txt')
    o = k.go('시작')
    chk(k.name, k.done(60) and k.has('STOPPED.txt') and '상한 72 시간에 닿았다' in k.watch() and not k.recs() and re.search(r'쓴 시간 72\.', k.out), '⛔음성: 앞서 쓴 시간이 72 시간이면 새 과제를 시작하지 않는다', o + k.out)


def case_gpu(k):
    k.set(k.gpu, '20000')
    o = k.go('시작', START_WAIT='1')
    chk(k.name, '✅ 걸어 뒀다' in o and 'GPU 가 비기를 기다린다' in o and not k.recs() and 'GPU 가 비기를' in k.watch(), 'GPU 를 다른 잡이 쓰면 걸어 두고 기다린다', o)
    k.set(k.gpu, '3803')
    chk(k.name, k.until(lambda: len(k.recs()) > 5, 40), '비면 저절로 시작한다', k.get('log/runner.log'))


def edit(rel, f):
    def g(src):
        p = os.path.join(src, rel); s = rd(p); t = f(s); assert t != s; open(p, 'w', encoding='utf-8').write(t)
    return g


def led(f):
    def g(s):
        d = json.loads(s)
        for x in d['decisions']:
            if x['id'] == CAPID:
                f(x)
        return json.dumps(d, ensure_ascii=False)
    return edit(LEDGER, g)


REFUSE = {
    'r_pin': (edit(DRV, lambda s: s + '\n'), '도구나 카드가 이 스크립트가 아는 것과 다르다', '구동기가 바뀌었다'),
    'r_card': (edit(PRE, lambda s: s.replace('72 시간', '80 시간')), '도구나 카드가 이 스크립트가 아는 것과 다르다', '등록 카드가 바뀌었다'),
    'r_prop': (led(lambda x: x.update(decision_state='proposed', status='proposed')), '원장에 비준된 것으로 없다', '상한 결정이 비준 전이다'),
    'r_rat': (led(lambda x: x.update(ratification={'state': 'pending'})), '원장에 비준된 것으로 없다', '상한 결정에 비준 기록이 없다'),
    'r_cap': (led(lambda x: x['machine'].update(cap_wall_h_one_gpu=48)), '원장에 비준된 것으로 없다', '원장의 상한이 다른 수다'),
    'r_sh': (edit(SH, lambda s: s + '\n'), 'FAILED', '스크립트가 문서의 지문과 다르다'),
}


def case_refuse(k):
    o = k.go('시작')
    chk(k.name, REFUSE[k.name][1] in o and '화면을 그대로' in o and not k.has('rec') and k.sh('tmux has-session -t =li2s_s1').returncode != 0, f'⛔음성: {REFUSE[k.name][2]} → 시작하지 않는다', o)


def case_misc(k):
    n = k.name
    chk(n, '디스크가 모자란다' in k.go('시작', MIN_FREE_GB='99999999') and not k.has('rec'), '⛔음성: 디스크가 모자라면 시작하지 않는다', k.out)
    k.sh('tmux new-session -d -s li2s_s08 "sleep 60"')
    chk(n, 'li2s_s08 가 이미 있다' in k.go('시작'), '⛔음성: 앞 단계의 tmux 가 살아 있으면 시작하지 않는다', k.out)
    k.sh('tmux kill-server')
    os.rename(k.H + '/apps/miniforge3/envs/uma/bin/python', k.H + '/apps/py')
    chk(n, 'uma python 이 없다' in k.go('시작'), '⛔음성: uma python 이 없으면 시작하지 않는다', k.out)
    chk(n, k.sh('bash $HOME/work/li2s_stage1_kgy.sh').returncode == 2, '쓰는 법')


CASES = {'full': (case_full, ''), 'stop': (case_stop, 'slow'), 'door': (case_door, 'door'), 'half': (case_half, 'half'), 'oom1': (case_oom1, 'oom1'), 'oom2': (case_oom2, 'oom2'), 'crash': (case_crash, 'crash'), 'cap': (case_cap, ''),
         'gpu': (case_gpu, ''), 'misc': (case_misc, ''), **{r: (case_refuse, '') for r in REFUSE}}
# (파일 · 있는 글 · 바꿀 글 · 빨강이 되어야 하는 경우)
MUT = [(SH, "  ( cd \"$W\" && printf '%s\\n' \"${PINS[@]}\" | sha256sum -c --quiet - ) || stop \"도구나 카드가 이 스크립트가 아는 것과 다르다 — 시작하지 않았다\"", '  :', 'r_pin'),
       (SH, " and (d[0].get('ratification') or {}).get('state') == 'ratified'", '', 'r_rat'),
       (SH, "if by[sys.argv[4]][0]['machine']['cap_wall_h_one_gpu'] != int(sys.argv[2]):", 'if False:', 'r_cap'),
       (SH, "d[0].get('decision_state') == 'active' and d[0].get('status') in (None, 'active')", 'True', 'r_prop'),
       (SH, 'leaks; echo', 'echo', 'full'),
       (SH, '  grep -qawF -e "$h" "$z"; [ $? -eq 1 ] ||', '  true ||', 'full'),
       (SH, '  [ "$rc" = 3 ] && : > "$R/STOP"; return', '  return', 'half'),
       (SH, "      *' 4 '*) n=1;;  ", "      *' 4 '*) n=2;;  ", 'oom1'),
       (SH, '[ $ran = 1 ] && fin STOPPED', '[ $ran = 9 ] && fin STOPPED', 'oom2'),
       (SH, '    case $rc in 0|3|4|5|6) break;; esac', '    case $rc in *) break;; esac', 'crash'),
       (SH, '    until _gpu_free_q; do', '    until true; do', 'gpu'),
       (SH, 'alive && stop "러너가 아직 돈다 — 끝난 뒤에', 'false && stop "러너가 아직 돈다 — 끝난 뒤에', 'stop'),
       (SH, '"$i" -ge "${MIN_FREE_GB:-$FREE_GB}" ]', '"$i" -ge 0 ]', 'misc'),
       (DRV, '    if mine:\n        door(run, calc)\n', '', 'door'),
       (DRV, "        if used_s(run.R) >= CAP['hours'] * 3600:", '        if False:', 'cap'),
       (DRV, "        if os.path.exists(os.path.join(run.R, 'STOP')):", '        if False:', 'stop')]


def one(T, D, s, name):
    if name in REFUSE:
        change = REFUSE[name][0]
        k = Kgy(T, name, D, s, change=change)
    else:
        k = Kgy(T, name, D, s, CASES[name][1])
    try:
        CASES[name][0](k)
    except Exception as e:
        chk(name, False, f'시험이 스스로 멈췄다 — {type(e).__name__}: {str(e)[:300]}', getattr(k, 'out', ''))
    finally:
        k.end()


def suite(names, patch=(), par=4):
    n0 = len(OK)
    T = tempfile.mkdtemp(prefix='li2s_s1_kgy_', dir=os.environ.get('TMPDIR'))
    try:
        D, s = seed(T, patch)
        with ThreadPoolExecutor(par) as ex:
            list(ex.map(lambda x: one(T, D, s, x), names))
    finally:
        shutil.rmtree(T, ignore_errors=True)
    return OK[n0:]


def repin():
    sys.path.insert(0, HERE)
    import li2s_stage1 as L
    ctx = L.D.load_context(L.D._read_json(os.path.join(REPO, L.D.MANIFEST_REL))['seal']['sha256'])
    plan = L.F.canon_sha(L.make_plan(ctx, L.Sources(ctx)))
    p = os.path.join(REPO, PRE); c = rd(p)
    c = re.sub(r'("계획_지문": *)"[^"]*"', rf'\1"{plan}"', c); open(p, 'w', encoding='utf-8').write(c)
    p = os.path.join(REPO, SH); old, t = sha(rd(p)), repin_text(rd(p), REPO, plan); open(p, 'w', encoding='utf-8').write(t)
    p = os.path.join(REPO, DOC)
    if os.path.exists(p):
        d = rd(p); d = re.sub(r'(echo ")\S{4,64}(  \$F" \| sha256sum)', rf'\g<1>{sha(t)}\2', d); open(p, 'w', encoding='utf-8').write(d)
    print('계획', plan[:12], '· 스크립트', old[:12], '→', sha(t)[:12])


def main():
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    if '--repin' in sys.argv:
        return repin()
    if '--mutate' in sys.argv:
        todo = [i for i, m in enumerate(MUT) if not a or m[3] in a]
        for i in todo:
            assert rd(os.path.join(REPO, MUT[i][0])).count(MUT[i][1]) == 1, MUT[i][1]
        with ThreadPoolExecutor(3) as ex:
            R = list(ex.map(lambda i: sh([sys.executable, '-B', os.path.abspath(__file__), '--one-mutant', str(i)]), todo))
        red = 0
        for i, r in zip(todo, R):
            hit = r.returncode == 1 and 'FAIL [' in r.stdout and '시험이 스스로 멈췄다' not in r.stdout; red += hit
            print(('  빨강   ' if hit else '  ⛔ 초록 ') + f'[{MUT[i][3]}] {MUT[i][1].strip()[:90]!r}' + ('' if hit else '\n' + (r.stdout + r.stderr)[-600:]), flush=True)
        print(f'변이 {red}/{len(todo)} 빨강'); return 0 if red == len(todo) else 1
    if '--one-mutant' in sys.argv:
        m = MUT[int(a[0])]; return 0 if all(suite([m[3]], [m[:3]], 1)) else 1
    suite(a or list(CASES))
    print(f'시험 {sum(OK)}/{len(OK)}')
    return 0 if all(OK) else 1


if __name__ == '__main__':
    sys.exit(main())
