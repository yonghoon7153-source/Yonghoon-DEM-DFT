#!/usr/bin/env python3
"""test_li2s_stage2_kgy.py — Li₂S 2 단계의 붙이는 줄 (문서) 을 뽑아 가짜 kgy 에서 끝까지 돌려 본다. 러너 · 구동기 · 감시 · 올리기가 한 줄에서 이어지는지 보는 시험이다.

  python3 tools/doping/test_li2s_stage2_kgy.py [이름 …]      python3 … --show 이름 (화면 그대로)      python3 … --mutate [이름 …] (지킴 줄을 하나씩 깨 보고 빨강이 되는지)
  GITBIN=<git 2.25.1 의 bin> python3 …  (kgy 의 옛 git 으로)      S2_TOY=<저장해 둘 파일> python3 …  (장난감 1 단계를 다시 만들지 않는다)

가짜: 1 단계 결과 (장난감 순위에서 뽑은 도펀트 둘 · 안쪽 대조 하나 — 진짜 대상 파일의 자리에 넣는다) · pw.x (구동기의 _fake_pw_main) · mpirun · ldd · nvidia-smi · curl · GBRV 묶음 · hostname ·
      fairchem 의 판 글 · 원장의 비준 (사본에서만) · 원격 저장소.
진짜: 붙이는 줄 · li2s_stage2_kgy.sh · 러너 · 구동기 · 감시 · 봉인 · 입력 글 · tmux · flock · git (가짜 원격에 커밋과 푸시까지).
⛔ 못 하는 것: 진짜 QE 의 시간 · 메모리 · 수렴, 진짜 GBRV 묶음의 파일 이름, kgy 의 GPU 조회 글, 자격 증명을 묻는 화면은 못 본다. 진짜 저장소 · 원격에는 안 쓴다.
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
SH, DRV, RUN, WATCH = (f'tools/doping/{x}' for x in ('li2s_stage2_kgy.sh', 'li2s_stage2.py', 'run_li2s_stage0_kgy.sh', 'watch_li2s_stage0.sh'))
if not os.path.exists(os.path.join(REPO, SH)):
    sys.exit('시작 줄이 아직 저장소에 없다 — 미리 해 보려면: bash tools/doping/li2s_stage2_line/rehearse.sh <새 임시 폴더>   (앉히는 차례 = tools/doping/li2s_stage2_line/README.md)')
S0 = rd(os.path.join(REPO, SH))
var = lambda k: re.search(rf'^(?:.*; )?{k}=([^\s;]+)', S0, re.M).group(1)
DOC, TARGETS, OUTS, IN, SEAL = re.search(r'붙이는 줄 = (\S+\.md)', S0).group(1), var('TARGETS'), var('OUTS'), var('IN'), var('SEAL')
CARD, PRE = 'db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json', 'db/properties/li2s_cathode_doping_stage2_prereg_2026_12_28.json'
LEDGER, BR = 'db/governance/decisions.json', 'claude/friendly-meitner-lldvar'
RULE, CARDID = 'D-2026-12-28-li2s-stage2-dft-check', 'D-2026-12-08-li2s-cathode-doping-screen'
SHELL = 'db/raw/li2s_cathode_doping_stage0_2026_12_15/gabia/mp/manifest_shell.json'
FHOST, TMUX = 'kgy-fake-host', 'li2s_s2'
fences = lambda: dict(re.findall(r'^## (\S+).*?\n.*?^```bash\n(.*?)\n```$', rd(os.path.join(REPO, DOC)), re.S | re.M))
OK, SHOW = [], '--show' in sys.argv


def chk(name, c, msg, out=''):
    OK.append(bool(c))
    print(f"  {'ok  ' if c else 'FAIL'} [{name}] {msg}" + ('' if c else '\n' + '\n'.join('        | ' + x[:300] for x in out.splitlines()[-14:])), flush=True)


def sh(cmd, **kw):
    return subprocess.run(cmd, shell=isinstance(cmd, str), capture_output=True, text=True, **kw)


TOY = r'''
import json, os, sys
root, seed, T = sys.argv[1:4]
sys.path.insert(0, root + '/tools/doping')
import li2s_stage2 as Z, li2s_stage1 as P
seal = sys.argv[4]
toy, src1, run = Z._toy_run(seal, keep=os.environ.get('S2_TOY'))
ctx = Z.D.load_context(seal)
t = json.loads(json.dumps(Z.make_targets(toy, src1, run, P.read_out(run, {'pass': True}, {'state': 'pass'}), Z.F.Sources(ctx), ('toy', '0' * 64))))
t['targets'], t['controls'] = t['targets'][:2], t['controls'][:1]
used = {d['material_id'] for x in t['targets'] for d in x['win']}
t['phases'] = [p for p in t['phases'] if p['id'] in used]
Z.D._write_json(sys.argv[5], t)
J, E = Z.jobs_of(t), Z._fake_E(ctx, t)
json.dump({j['prefix']: E[j['job']] + (Z.RY_LAST * Z.D.RY_EV if j['kind'] == 'relax' else 0.0) for j in J if j['job'] in E}, open(T + '/sp.json', 'w'))
json.dump({j['job']: j['prefix'] for j in J}, open(T + '/prefix.json', 'w'))
json.dump({j['prefix']: t['undoped_gap']['value'] + 0.05 for j in J if j['kind'] in ('scf', 'nscf')}, open(T + '/gap.json', 'w'))
print('TAR', Z._fake_tar(T + '/gbrv.tar.gz', Z.FAKE_Z))
'''


def seed(T, patch=()):
    """필요한 파일만 베낀 저장소 → (폴더 · 스크립트 지문). 대상 파일은 장난감 것으로, PP 묶음의 지문은 가짜 묶음 것으로 바꾸고 계획과 지문을 다시 낸다."""
    D = os.path.join(T, 'seed')
    rel = [os.path.relpath(os.path.join(r, f), REPO) for top in ('tools/doping', 'tools/sei', 'tools/cascade', 'tools/lib', IN) for r, _, fs in os.walk(os.path.join(REPO, top)) for f in fs
           if '__pycache__' not in r and not f.endswith('.pyc') and not re.match(r'_mut\d*_', f)]
    for p in sorted({*rel, CARD, PRE, LEDGER, SHELL, DOC}):
        os.makedirs(os.path.dirname(os.path.join(D, p)), exist_ok=True)
        shutil.copyfile(os.path.join(REPO, p), os.path.join(D, p))
    put = lambda p, s: open(os.path.join(D, p), 'w', encoding='utf-8').write(s)
    put('.gitignore', '__pycache__/\n*.pyc\n')
    for p, a, b in patch:
        s = rd(os.path.join(D, p))
        assert s.count(a) == 1, (p, s.count(a), a)
        put(p, s.replace(a, b))
    d = json.loads(rd(os.path.join(D, LEDGER)))
    for x in d['decisions']:
        if x['id'] in (RULE, CARDID):
            x.update(decision_state='active', status='active', ratification={'state': 'ratified'})
    put(LEDGER, json.dumps(d, ensure_ascii=False))
    env = dict(os.environ, OPENBLAS_NUM_THREADS='1', PYTHONDONTWRITEBYTECODE='1')
    r = sh([sys.executable, '-B', '-c', TOY, REPO, D, T, SEAL, os.path.join(D, TARGETS)], env=env)
    assert 'TAR ' in r.stdout, r.stdout[-400:] + r.stderr[-1200:]
    tar, real = r.stdout.split('TAR ')[1].split()[0], var('TAR_SHA')
    for p in (DRV, SH):
        s = rd(os.path.join(D, p)); assert s.count(real) == 1, p; put(p, s.replace(real, tar))
    r = sh([sys.executable, '-B', os.path.join(D, DRV), 'dft-plan', '--expect-seal', SEAL, '--targets', os.path.join(D, TARGETS)], env=env)
    assert 'PLAN_SHA=' in r.stdout, r.stdout[-400:] + r.stderr[-800:]
    s = rd(os.path.join(D, SH))
    s = re.sub(r'^  "\S+  ([^"]+)"$', lambda m: f'  "{sha(open(os.path.join(D, m.group(1).replace("$IN", IN)), "rb").read())}  {m.group(1)}"', s, flags=re.M)
    s, n = re.subn(r'PLAN=[0-9a-f]{64}', 'PLAN=' + r.stdout.split('PLAN_SHA=')[1].split()[0], s)
    assert n == 1, n
    put(SH, s)
    return D, sha(s)


class Kgy:
    def __init__(self, T, name, D, script_sha, change=None):
        self.T, self.name = T, name
        self.C, self.H, self.B = os.path.join(T, name), os.path.join(T, name, 'home'), os.path.join(T, name, 'bin')
        self.W, self.R = os.path.join(self.H, 'work/wt_li2s_s0'), os.path.join(self.H, 'work/runs/li2s_s2_kgy_run1')
        A = os.path.join(self.H, 'apps')
        for d in (A + '/miniforge3/envs/uma/bin', A + '/qe-7.4.1-gpu/bin', A + '/mpi/bin', A + '/mpi/lib', A + '/cuda/lib', self.H + '/work/runs', self.B, self.C + '/tm', self.C + '/tmp',
                  self.C + '/stub/fairchem_core-2.21.0.dist-info', self.C + '/stub/ase-3.29.0.dist-info'):
            os.makedirs(d)
        os.chmod(self.C + '/tm', 0o700)
        for n, v in (('fairchem-core', '2.21.0'), ('ase', '3.29.0')):
            self.set(f"{self.C}/stub/{n.replace('-', '_')}-{v}.dist-info/METADATA", f'Metadata-Version: 2.1\nName: {n}\nVersion: {v}\n')
        self.gpu, self.mode, self.force, self.web = (os.path.join(self.C, x) for x in ('gpu', 'mode', 'force.json', 'web'))
        self.set(self.gpu, '3803'); self.set(self.mode, ''); self.set(self.force, '{}'); self.set(self.web, 'good')
        self.set(A + '/mpi/lib/libmpi.so.40', ''); self.set(A + '/cuda/lib/libcufft.so.11', '')
        self.exe(self.B + '/nvidia-smi', f'u=$(cat {self.gpu})\ncase "$*" in *memory.used,memory.total*) echo "$u, 24576";; *memory.used,utilization.gpu*) echo "$u, 12";; *query-gpu=memory.used*) echo "$u";;\n'
                 '  *query-compute-apps*) echo "Process-level GPU information is restricted."; exit 1;; *) echo fake;; esac')
        self.exe(self.B + '/hostname', f'case "${{1:-}}" in -I) echo "192.0.2.40 ";; *) echo {FHOST};; esac')
        self.exe(self.B + '/ldd', f"printf '\\tlibmpi.so.40 => {A}/mpi/lib/libmpi.so.40 (0x1)\\n\\tlibcufft.so.11 => {A}/cuda/lib/libcufft.so.11 (0x2)\\n'")
        self.exe(self.B + '/tar', f'[ -n "${{FAKE_TAR_SLEEP:-}}" ] && sleep "$FAKE_TAR_SLEEP"\nexec {shutil.which("tar")} "$@"')      # 떠 가기가 느린 기계 — 앞 런의 표시가 그동안 남아 있다
        self.exe(self.B + '/curl', f'echo curl >> {self.C}/curl.log; while [ $# -gt 0 ]; do [ "$1" = -o ] && o=$2; shift; done\n'
                 f'case "$(cat {self.web})" in good) cp {T}/gbrv.tar.gz "$o";; bad) echo x > "$o";; *) exit 22;; esac')
        self.exe(A + '/mpi/bin/mpirun', 'a=("$@"); i=0; while [ $i -lt ${#a[@]} ]; do case "${a[$i]}" in --oversubscribe) i=$((i + 1));; -np) i=$((i + 2));; *) break;; esac; done; exec "${a[@]:$i}"')
        if os.environ.get('GITBIN'):
            os.symlink(os.path.join(os.environ['GITBIN'], 'git'), self.B + '/git')
        self.exe(A + '/miniforge3/envs/uma/bin/python', f'export PYTHONPATH={self.C}/stub PYTHONDONTWRITEBYTECODE=1\nexec {sys.executable} -B "$@"')
        self.exe(A + '/qe-7.4.1-gpu/bin/pw.x', '[ "${OMP_NUM_THREADS:-}" = 1 ] || { echo "libgomp: TODO"; exit 1; }\n'
                 f'export FAKE_QE_MODE=$(cat {self.mode}) FAKE_QE_FORCE={self.force} FAKE_QE_SP={self.C}/sp.json FAKE_QE_GAP={T}/gap.json FAKE_QE_LOG={self.C}/qe.log FAKE_QE_DT=0.05 PYTHONDONTWRITEBYTECODE=1\n'
                 f"exec {sys.executable} -B -c 'import sys; sys.path.insert(0, sys.argv.pop(1)); import li2s_stage2 as Z; sys.exit(Z._fake_pw_main(sys.argv[1:]))' {T}/seed/tools/doping \"$@\"")
        shutil.copy(T + '/sp.json', self.C + '/sp.json')
        self.set(self.H + '/.gitconfig', '[user]\n\tname = t\n\temail = t@t\n[commit]\n\tgpgsign = false\n[protocol "file"]\n\tallow = always\n')
        self.env = {'HOME': self.H, 'PATH': f'{self.B}:/usr/local/bin:/usr/bin:/bin', 'LANG': 'C.UTF-8', 'LC_ALL': 'C.UTF-8', 'GIT_CONFIG_NOSYSTEM': '1', 'TMPDIR': self.C + '/tmp', 'TMUX_TMPDIR': self.C + '/tm',
                    'OPENBLAS_NUM_THREADS': '1', 'MIN_FREE_GB': '0', 'GPU_POLL': '1', 'GPU_WAIT_MAX': '60', 'QE_POLL': '1', 'EXIT_WAIT': '20', 'SIG_WAIT': '15', 'GPU_UTIL_GAP': '0', 'GPU_SAMPLE_EVERY': '1'}
        self.O, src = os.path.join(self.C, 'origin.git'), D
        if change:
            src = os.path.join(self.C, 'seed'); shutil.copytree(D, src); change(src)
        g = 'git -c user.name=t -c user.email=t@t -c commit.gpgsign=false'
        r = self.sh(f'cp -a {src} {self.C}/s && cd {self.C}/s && git init -q . && git checkout -q -b {BR} && git add -A && {g} commit -q -m base && git clone -q --bare . {self.O} && cd / && rm -rf {self.C}/s '
                    f'&& git clone -q --no-checkout {self.O} {self.H}/Yonghoon-DEM-DFT && git -C {self.H}/Yonghoon-DEM-DFT worktree add -q --detach {self.H}/lldvar HEAD')
        assert r.returncode == 0, r.stderr
        self.line = {k: v.replace(sha(S0), script_sha) for k, v in fences().items()}

    set = staticmethod(lambda p, s: open(p, 'w', encoding='utf-8').write(s))

    def exe(self, p, body):
        self.set(p, '#!/usr/bin/env bash\n' + body + '\n'); os.chmod(p, 0o755)

    def sh(self, c, **env):
        return sh(['bash', '-c', c], cwd=self.H, env={**self.env, **env}, timeout=600)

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

    has = lambda self, f: os.path.exists(os.path.join(self.R, f))
    get = lambda self, f: rd(os.path.join(self.R, f)) if self.has(f) else ''
    alive = lambda self: self.sh(f'tmux has-session -t ={TMUX}').returncode == 0

    def until(self, f, t=150):
        t0 = time.time()
        while time.time() - t0 < t:
            if f():
                return True
            time.sleep(0.3)
        return False

    def done(self, t=900):
        ok = self.until(lambda: any(self.has(x + '.txt') for x in ('END', 'STOPPED', 'PAUSED')), t)
        return ok and self.until(lambda: not self.alive(), 40)

    def recs(self):
        s = self.get('jobs.jsonl')
        return [json.loads(x) for x in s[:s.rfind('\n') + 1].splitlines()]

    def tree(self):
        return self.sh(f'git --git-dir={self.O} ls-tree -r --name-only {BR} {OUTS}').stdout.split()

    calls = lambda self: rd(self.C + '/qe.log').splitlines() if os.path.exists(self.C + '/qe.log') else []
    prefix = lambda self, job: json.loads(rd(self.T + '/prefix.json'))[job]

    def end(self):
        self.sh('tmux kill-server')
        for f in ('runner.pid', 'qe.pid'):
            p = self.get(f).strip()
            if p and self.T in (sh(['bash', '-c', f"tr '\\0' ' ' < /proc/{p}/cmdline"]).stdout):
                sh(['kill', p])


NUM = re.compile(r'-?\d+\.\d{3,}\s*(?:eV|Ry)|E3|E2 |띠틈 \d')       # 화면에 나오면 안 되는 값 꼴


def case_full(k):
    n = k.name
    o, early = k.go('시작'), len(k.recs())
    chk(n, '✅ 시작했다' in o and '지문 20 개 맞음' in o and '비준돼 있다' in o and '받았다' in o and '⛔' not in o and "watch -n 30 'bash $HOME/work/wt_li2s_s0" in o, '시작 줄 — 지문 · 비준 · PP 묶음 · 계획을 보고 tmux 에서 시작한다', o)
    chk(n, early * 2 < len(json.loads(rd(k.T + '/prefix.json'))), '첫 잡이 뜨면 바로 돌아온다 (끝까지 붙들지 않는다)', f'돌아왔을 때 끝난 잡 {early}')
    chk(n, '이미 있다' in k.go('시작') and '화면을 그대로' in k.out, '도는 동안 시작 줄을 또 붙이면 거절한다', k.out)
    w = k.watch()
    chk(n, '2 단계' in w and '견줌' in w and '상한' in w and not NUM.search(w), '도는 중의 화면 — 단계 · 묶음 · 상한 · 값은 안 찍는다', w)
    chk(n, k.done() and k.has('END.txt'), '끝까지 저절로 간다', k.get('runner.log') + k.get('STOPPED.txt'))
    r, P = k.recs(), json.loads(rd(k.T + '/prefix.json'))
    chk(n, sorted(x['job'] for x in r) == sorted(P) and all(x['state'] in ('ok', 'flagged') for x in r) and len(k.calls()) == len(P), f'잡마다 한 번씩 돌고 다 읽혔다 ({len(r)})', str([(x['job'], x['state'], x.get('reason')) for x in r if x['state'] != 'ok']))
    w = k.watch()
    chk(n, '계산 끝' in w and not NUM.search(w), '끝난 화면 — 판정 줄 · 값은 안 찍는다', w)
    o = k.go('시작')
    chk(n, '✅ 이미 다 끝난 런이다' in o and k.done(120) and len(k.calls()) == len(P) and rd(k.C + '/curl.log').count('curl') == 1, '다 끝난 런에 시작 줄을 또 붙여도 새로 도는 것이 없고 묶음도 다시 안 받는다', o)
    p, keep = k.R + '/software.json', k.get('software.json')
    k.set(p, keep.replace('{', '{"where": "%s/x", ' % k.H, 1))
    o = k.go('올리기')
    chk(n, '홈 경로' in o and '화면을 그대로' in o and not k.tree(), '⛔음성: 묶음에 홈 경로가 있으면 올리지 않는다', o)
    k.set(p, keep.replace('{', '{"note": "on %s", ' % FHOST, 1))
    chk(n, '기계 이름' in k.go('올리기') and not k.tree(), '⛔음성: 기계 이름이 있어도 올리지 않는다', k.out)
    k.set(p, keep)
    k.exe(k.O + '/hooks/pre-receive', 'exit 1')
    chk(n, '푸시가 안 됐다' in k.go('올리기') and not k.tree(), '⛔음성: 푸시가 거절되면 그렇게 알린다', k.out)
    os.unlink(k.O + '/hooks/pre-receive')
    o, t = k.go('올리기'), k.tree()
    chk(n, '푸시만 다시' in o and '✅ 올렸다' in o and f'{OUTS}/kgy_END_{len(P)}/SHA256SUMS' in t, '다시 붙이면 푸시만 다시 한다 — 새 폴더 하나로 올라간다', o)
    chk(n, '이미 올라가 있다' in k.go('올리기'), '또 붙이면 이미 올라가 있다고 한다', k.out)
    X = k.C + '/x'
    os.makedirs(X); k.sh(f'git --git-dir={k.O} archive {BR} {OUTS} | tar -x -C {X}')
    q = k.sh(f'{k.H}/apps/miniforge3/envs/uma/bin/python {k.W}/{DRV} read --expect-seal {SEAL} --targets {k.W}/{TARGETS} --raw {X}/{OUTS}/kgy_END_{len(P)} --out {k.C}/v.json')
    v = json.loads(rd(k.C + '/v.json')) if q.returncode == 0 else {}
    chk(n, q.returncode == 0 and [x.get('verdict') for x in (v.get('dopants') or v.get('targets') or [])] == ['확인', '확인'], '올라온 묶음을 저장소에서 읽어 도펀트마다의 판정까지 간다 (가짜 값이 UMA 와 같으니 둘 다 확인)', q.stdout + q.stderr + str(list(v)))


def case_pause(k):
    n = k.name
    k.set(k.mode, k.prefix('CAL_CUI') + '=hang')
    o = k.go('시작')
    chk(n, '✅ 시작했다' in o and k.until(lambda: len(k.calls()) == 2, 60), '둘째 잡에서 오래 걸리는 기계', o)
    chk(n, '아직 돌거나' in k.go('올리기') and not k.tree(), '⛔음성: 도는 동안에는 올리지 않는다', k.out)
    o = k.go('멈춤')
    chk(n, '멈추라고 적어 뒀다' in o and k.done(60) and k.has('PAUSED.txt') and '잠깐 멈춤' in k.watch(), '멈추는 줄 → 지금 잡을 EXIT 로 세우고 잠깐 멈춘다', o + k.out)
    chk(n, '아직 돌거나' in k.go('올리기'), '잠깐 멈춘 런은 올리지 않는다 (이어 돌 것이다)', k.out)
    chk(n, '도는 러너가 없다' in k.go('멈춤'), '도는 것이 없으면 멈추는 줄은 그렇게 말한다', k.out)
    k.set(k.mode, '')
    o = k.go('시작', FAKE_TAR_SLEEP='7')
    chk(n, '이어 돈다' in o and '✅ 시작했다' in o and k.until(lambda: len(k.recs()) >= 4, 90), '같은 시작 줄로 이어 돈다', o + k.get('runner.log'))
    c = [x.split()[1] for x in k.calls()]
    chk(n, c.count(k.prefix('CAL_ZR')) == 1 and c.count(k.prefix('CAL_CUI')) == 2, '끝난 잡은 다시 안 돌고 멈춘 잡만 다시 돈다', str(c))
    k.sh(f'tmux kill-session -t ={TMUX}')
    k.until(lambda: not k.sh(f'p=$(cat {k.R}/runner.pid); kill -0 $p').returncode == 0, 40)
    a = len(k.recs())
    o = k.go('시작')
    chk(n, '✅ 시작했다' in o and k.until(lambda: len(k.recs()) > a, 60) and len({x['job'] for x in k.recs()}) == len(k.recs()), '창이 닫혀 끊겨도 같은 줄로 이어 돈다 · 기록이 겹치지 않는다', o + k.get('runner.log'))


def case_r1(k):
    n = k.name
    sp = json.loads(rd(k.C + '/sp.json')); sp[k.prefix('CAL_ZR')] += 0.2
    k.set(k.C + '/sp.json', json.dumps(sp))
    o = k.go('시작')
    chk(n, k.done(120) and k.has('STOPPED.txt') and 'R1' in k.watch() and len(k.recs()) == 2, '⛔음성: 견줌이 0.05 eV 넘게 어긋나면 장벽을 재기 전에 멈춘다', o + k.out)
    o = k.go('시작')
    chk(n, '규칙 R1 에 걸려' in o and '✅' not in o and len(k.calls()) == 2, '⛔음성: 그 런은 시작 줄로 이어 돌리지 않는다', o)
    o = k.go('올리기')
    chk(n, '✅ 올렸다' in o and f'{OUTS}/kgy_STOP_2/SHA256SUMS' in k.tree(), '규칙에 걸려 멈춘 런은 그대로 올린다', o)


def case_r2(k):
    n = k.name
    k.set(k.force, json.dumps({k.prefix(j): 0.6 for j in json.loads(rd(k.T + '/prefix.json')) if re.fullmatch(r'T[12]_ESC1', j)}))
    o = k.go('시작')
    chk(n, k.done(600) and k.has('STOPPED.txt') and 'R2' in k.watch() and not any(x['job'].startswith('VC_') for x in k.recs()), '⛔음성: 두 도펀트에서 안장점에 힘이 크게 남으면 멈춘다', o + k.out)
    o = k.go('시작')
    chk(n, '규칙 R2 에 걸려' in o and '✅' not in o, '⛔음성: 그 런도 이어 돌리지 않는다', o)


def case_crash(k):
    n = k.name
    k.set(k.mode, k.prefix('CAL_CUI') + '=oom')
    o = k.go('시작')
    chk(n, k.done(120) and k.has('STOPPED.txt') and '메모리' in k.get('STOPPED.txt') and '화면을 그대로' in o + k.go('시작', FAKE_TAR_SLEEP='7'), '⛔음성: 메모리가 모자라면 멈춘다', o)
    chk(n, '되풀이하지 않는다' in k.out and k.done(60) and len(k.calls()) == 2, '⛔음성: 같은 줄을 다시 붙여도 같은 오류를 되풀이하지 않는다 (앞 런의 멈춤 글을 이번 것으로 읽지도 않는다)', k.out)


def case_cap(k):
    n = k.name
    k.set(k.mode, k.prefix('CAL_CUI') + '=hang')
    k.go('시작'); k.until(lambda: len(k.calls()) == 2, 60); k.go('멈춤'); k.done(60)
    k.set(k.mode, '')
    with open(k.R + '/segments.tsv', 'a') as fh:
        t = int(time.time()) - 220000
        fh.write(f'CAL_ZR\tcal_zr\t9\t{t}\t{t + 216100}\trc=0 끝\n')
    c = len(k.calls())
    o = k.go('시작')
    chk(n, k.done(60) and k.has('STOPPED.txt') and '비용 상한' in k.watch() and len(k.calls()) == c, '⛔음성: 앞서 쓴 GPU 시간이 60 시간이면 다음 잡을 시작하지 않는다', o + k.out)


def case_gpu(k):
    n = k.name
    k.set(k.gpu, '20000')
    o = k.go('시작', START_WAIT='2')
    chk(n, '처음 점검 중이다' in o and not k.calls() and 'GPU' in k.watch(), 'GPU 를 다른 잡이 쓰면 걸어 두고 기다린다', o + k.out)
    k.set(k.gpu, '3803')
    chk(n, k.until(lambda: len(k.calls()) >= 1, 60), '비면 저절로 시작한다', k.get('runner.log'))


def case_tar(k):
    n = k.name
    k.set(k.web, 'none')
    chk(n, '못 받았다' in k.go('시작') and '화면을 그대로' in k.out and not k.calls(), '⛔음성: PP 묶음을 못 받으면 시작하지 않는다', k.out)
    k.set(k.web, 'bad')
    chk(n, '지문이 다르다' in k.go('시작') and not k.calls() and not os.listdir(k.H + '/work/gbrv'), '⛔음성: 받은 묶음의 지문이 다르면 버리고 시작하지 않는다', k.out)
    k.set(k.web, 'good')
    chk(n, '✅ 시작했다' in k.go('시작') and k.until(lambda: len(k.recs()) >= 1, 60), '제대로 받으면 시작한다', k.out)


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
    'r_target': (edit(TARGETS, lambda s: s + '\n'), '도구나 카드가 이 스크립트가 아는 것과 다르다', '대상 파일이 바뀌었다'),
    'r_prereg': (edit(PRE, lambda s: s.replace('0.05', '0.06', 1)), '도구나 카드가 이 스크립트가 아는 것과 다르다', '등록 카드가 바뀌었다'),
    'r_prop': (led(RULE, lambda x: x.update(decision_state='proposed', status='proposed')), '원장에 비준된 것으로 없다', '2 단계 결정이 비준 전이다'),
    'r_rat': (led(RULE, lambda x: x.update(ratification={'state': 'pending'})), '원장에 비준된 것으로 없다', '2 단계 결정에 비준 기록이 없다'),
    'r_card': (led(CARDID, lambda x: x.update(decision_state='superseded', status='superseded')), '원장에 비준된 것으로 없다', '카드 결정이 살아 있지 않다'),
    'r_num': (led(RULE, lambda x: x['machine'].update(cap_gpu_h=48)), '입력 계획이 이 기계에서 다르게 나온다', '원장의 상한이 구동기의 수와 다르다'),
    'r_sh': (edit(SH, lambda s: s + '\n'), 'FAILED', '스크립트가 문서의 지문과 다르다'),
}


def case_refuse(k):
    o = k.go('시작')
    chk(k.name, REFUSE[k.name][1] in o and '화면을 그대로' in o and '✅' not in o and not k.calls() and not k.alive(), f'⛔음성: {REFUSE[k.name][2]} → 시작하지 않는다', o)


def case_misc(k):
    n = k.name
    chk(n, '디스크가 모자란다' in k.go('시작', MIN_FREE_GB='99999999') and not k.calls(), '⛔음성: 디스크가 모자라면 시작하지 않는다', k.out)
    k.sh('tmux new-session -d -s li2s_s1 "sleep 60"')
    chk(n, 'li2s_s1 가 이미 있다' in k.go('시작'), '⛔음성: 1 단계의 tmux 가 살아 있으면 시작하지 않는다', k.out)
    k.sh('tmux kill-server')
    d = k.H + '/work/runs/li2s_s1_kgy'; os.makedirs(d)
    p = subprocess.Popen(['bash', '-c', 'exec -a "bash li2s_stage1_kgy.sh _run" sleep 60'])
    k.set(d + '/runner.pid', str(p.pid)); time.sleep(0.3)
    chk(n, '러너가 아직 돈다' in k.go('시작'), '⛔음성: 1 단계의 러너가 살아 있으면 시작하지 않는다', k.out)
    p.kill(); p.wait()
    chk(n, '적힌 잡이 없다' in k.go('올리기') or '아직 돌거나' in k.out, '⛔음성: 한 번도 안 돈 런은 올릴 것이 없다', k.out)
    os.rename(k.H + '/apps/miniforge3/envs/uma/bin/python', k.H + '/apps/py')
    chk(n, 'uma python 이나 GPU pw.x 가 없다' in k.go('시작'), '⛔음성: uma python 이 없으면 시작하지 않는다', k.out)
    chk(n, k.sh('bash $HOME/work/li2s_stage2_kgy.sh').returncode == 2, '쓰는 법')


CASES = {'full': case_full, 'r2': case_r2, 'pause': case_pause, 'r1': case_r1, 'crash': case_crash, 'cap': case_cap, 'gpu': case_gpu, 'tar': case_tar, 'misc': case_misc, **{r: case_refuse for r in REFUSE}}
# (파일 · 있는 글 · 바꿀 글 · 빨강이 되어야 하는 경우)
PINCHK = "  ( cd \"$W\" && printf '%s\\n' \"${PINS[@]}\" | sha256sum -c --quiet - ) || stop \"도구나 카드가 이 스크립트가 아는 것과 다르다 — 시작하지 않았다\""
MUT = [(SH, PINCHK, '  :', 'r_pin'), (SH, PINCHK, '  :', 'r_target'), (SH, PINCHK, '  :', 'r_prereg'),
       (SH, "d[0].get('decision_state') == 'active' and d[0].get('status') in (None, 'active')", 'True', 'r_card'),
       (SH, " and (d[0].get('ratification') or {}).get('state') == 'ratified'", '', 'r_rat'),
       (SH, 'RULES="D-2026-12-08-li2s-cathode-doping-screen D-2026-12-28-li2s-stage2-dft-check"', 'RULES="D-2026-12-28-li2s-stage2-dft-check"', 'r_card'),
       (SH, "&& grep -qE '^R[12] — ' \"$R/STOPPED.txt\" && stop", '&& false && stop', 'r1'),
       (SH, 'echo "$TAR_SHA  $TAR.part" | sha256sum -c --quiet - > /dev/null 2>&1 ||', 'true ||', 'tar'),
       (SH, '|| { rm -f "$TAR.part"; stop "GBRV 묶음을 못 받았다', '|| { rm -f "$TAR.part"; true "GBRV 묶음을 못 받았다', 'tar'),
       (SH, 'leaks; echo', 'echo', 'full'),
       (SH, '  grep -qawF -e "$h" "$z"; [ $? -eq 1 ] ||', '  true ||', 'full'),
       (SH, '[ "$s" = END ] || [ -e "$R/STOPPED.txt" ] || stop', 'true || stop', 'pause'),
       (SH, 'for s in "$T" li2s_s1 li2s_s08 li2s_s06; do', 'for s in "$T"; do', 'misc'),
       (SH, 'alive "$s" && stop "러너가 아직 돈다', 'false && stop "러너가 아직 돈다', 'misc'),
       (SH, '"$i" -ge "${MIN_FREE_GB:-$FREE_GB}" ]', '"$i" -ge 0 ]', 'misc'),
       (SH, '  rm -f "$R/state.txt" "$R/cur.txt" || stop', '  true || stop', 'crash'),
       (SH, 'J) [ -e "$R/cur.txt" ] && break;; C|END) break;;', 'C|END) break;;', 'full'),
       (SH, ' --expect-plan "$PLAN" || stop "입력 계획이', ' --expect-plan "$PLAN" || true "입력 계획이', 'r_num'),
       (DRV, "abs(r['result']['energy_eV'] - c['E_ini_eV'] - c['escape_eV']) > CAL_EV", 'False', 'r1'),
       (DRV, 'if len(r2) >= 2:', 'if len(r2) >= 9:', 'r2'),
       (DRV, 'if code == 3 and msg != D.QE_CRASH:', 'if False:', 'crash')]


def one(T, D, s, name):
    k = Kgy(T, name, D, s, change=REFUSE[name][0] if name in REFUSE else None)
    try:
        CASES[name](k)
    except Exception as e:
        chk(name, False, f'시험이 스스로 멈췄다 — {type(e).__name__}: {str(e)[:300]}', getattr(k, 'out', ''))
    finally:
        k.end()


def suite(names, patch=(), par=4):
    n0, T = len(OK), tempfile.mkdtemp(prefix='li2s_s2_kgy_', dir=os.environ.get('TMPDIR'))
    try:
        D, s = seed(T, patch)
        with ThreadPoolExecutor(par) as ex:
            list(ex.map(lambda x: one(T, D, s, x), names))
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
        with ThreadPoolExecutor(3) as ex:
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
    suite(a or list(CASES))
    print(f'시험 {sum(OK)}/{len(OK)}')
    return 0 if all(OK) else 1


if __name__ == '__main__':
    sys.exit(main())
