#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""리포의 `--selftest` 진입점이 **분류돼 있고 실제로 불리는가** — 그리고 CI 가 그것을
돌릴 **의존을 실제로 깔고 있는가**.

    python3 scripts/check_selftest_inventory.py            # 리포 실물
    python3 scripts/check_selftest_inventory.py --selftest
    python3 scripts/check_selftest_inventory.py --draft    # 등재 초안 생성 (사람이 검토)

═══ 계기 (2026-09-01, Codex R19 Q6) ═══

규칙 K 는 `check_all.sh` ↔ `discipline.yml` 을 **손으로 적은 10개 목록**으로 대조한다.
그래서 *둘 다에 없는* 검사기는 원리적으로 못 잡는다.  실측: 진입점 103개 중 **77개가
어느 쪽에도 없었다** — `check_undefined_names.py` · `network_conductivity.py` ·
`step4_dyn.py` · `predictor_engine.py` 처럼 이 리포의 결론을 떠받치는 것들이 포함된다.
돌지 않는 검사는 **없는 것과 같고**, 더 나쁘게는 "있다" 는 인상을 준다.

★ 그렇다고 77개를 전부 CI 에 넣는 것이 답은 아니다 — GPU·외부 데이터·수 분짜리가 섞여
  있다.  답은 **분류를 강제하는 것**이다: 어느 레인에 있는지, 아니면 왜 없는지를 적게 하고,
  적지 않은 것이 있으면 검사가 실패한다.  등재가 낡으면(파일이 사라지면) 그것도 실패다.

═══ 등재의 뜻 ═══

`docs/reviews/selftest_inventory.tsv` — `경로<TAB>플래그<TAB>등급<TAB>레인<TAB>담당<TAB>이유`

  등급 fast     — 초 단위, 표준 의존만.  **레인에 있어야 한다** (없으면 실패)
       gpu      — cupy/taichi/GPU 가 있어야 뜻이 있다
       external — 리포 밖 데이터·네트워크·무거운 의존(sklearn, node, LIGGGHTS dump)
       slow     — 초록이지만 분 단위 — CI 예산 밖
       broken   — 지금 빨간불.  **이유에 무엇이 깨졌는지 적는다** (숨기지 않는다)
       legacy   — 일회성/역사.  남겨 두되 돌리지 않는다

  레인 both · check_all · ci · none

⚠ 등급은 **실측**으로 정한다 (`--draft` 가 실제로 돌려 rc·소요시간을 재고 초안을 만든다).
  추정으로 적으면 등재 자체가 거짓말이 된다 — 이 리포는 그 실패를 이미 겪었다
  (`doc_refs_allowlist` 의 이유 6건이 사실과 달랐다, R19 Q5).
"""
from __future__ import annotations

import argparse
import ast
import os
import re
import subprocess
import sys
import time

INVENTORY = 'docs/reviews/selftest_inventory.tsv'
CHECK_ALL = 'scripts/check_all.sh'
WORKFLOW = '.github/workflows/discipline.yml'

CLASSES = ('fast', 'gpu', 'external', 'slow', 'broken', 'legacy')
LANES = ('both', 'check_all', 'ci', 'none')
#: 등재 7번째 칸 (선택) — 등재별 fast 레인 시간 제한 (`load_inventory` · `run_fast`).
_RE_TIMEOUT = re.compile(r'^timeout=(\d+)$')

#: ★ `fast` 는 **드라이버**가 한꺼번에 돌린다.  72개를 손으로 두 파일에 적으면 그 목록이
#:  또 낡는다 — 규칙 K 의 10개짜리 손목록이 정확히 그렇게 낡았다.  드라이버 한 줄이
#:  등재를 읽어 도니까, 새 검사기를 만들면 **등재만 하면 자동으로 돈다**.
#:  실측: `fast` 98개 합계 292 s, 그중 레인 밖 72개가 130 s — 충분히 싸다.
DRIVER = 'check_selftest_inventory.py --run-fast'

#: 그 파일이 **실제로 받는** 플래그만 찾는다.  단순히 `--selftest` 라는 글자가 있는 것과
#: 그 플래그를 받는 것은 다르다 — 실측: `mpm_webapp_payload.py` 는 `--selftest-temperature`
#: 만 받고, `mutation_sweep_20260825.py` 는 **남을** 그렇게 부를 뿐이며,
#: `additives.py` 는 `--selftest-dispersion`·`--selftest-sheath` 라 **바 `--selftest` 는
#: argparse 가 ambiguous 로 거절**한다.  그래서 플래그를 등재의 한 칸으로 둔다.
_RE_ACCEPTS = (
    re.compile(r"""add_argument\(\s*['"](--self-?test[a-z0-9-]*)['"]"""),   # argparse
    re.compile(r"""['"](--self-?test[a-z0-9-]*)['"]\s+in\s+sys\.argv"""),   # 직접 검사
    re.compile(r"""^\s*(--self-?test[a-z0-9-]*)\)""", re.M),               # sh case
    re.compile(r"""\$1['"]?\s*==?\s*['"](--self-?test[a-z0-9-]*)['"]"""),   # sh test
)

#: import 이름 → pip 배포 이름 (다른 것만).
_PIP_NAME = {'PIL': 'pillow', 'sklearn': 'scikit-learn', 'yaml': 'pyyaml',
             'cv2': 'opencv-python', 'skimage': 'scikit-image', 'pptx': 'python-pptx',
             'docx': 'python-docx', 'bs4': 'beautifulsoup4', 'OpenGL': 'pyopengl'}
#: 다른 배포가 **딸려 설치**하는 것 — 따로 적을 필요가 없다.
_PROVIDED_BY = {'jinja2': 'flask', 'werkzeug': 'flask', 'click': 'flask',
                'itsdangerous': 'flask', 'blinker': 'flask',
                'urllib3': 'requests', 'certifi': 'requests',
                'charset_normalizer': 'requests', 'idna': 'requests',
                'pyparsing': 'matplotlib', 'cycler': 'matplotlib',
                'kiwisolver': 'matplotlib', 'dateutil': 'matplotlib'}


def _repo_root(start: str | None = None) -> str:
    return os.path.dirname(os.path.dirname(os.path.abspath(start or __file__)))


# ══════════════════════════════════════════════════════════════════════
#  ① 진입점 발견
# ══════════════════════════════════════════════════════════════════════

_RE_FLAG = re.compile(r'--self-?test[a-z0-9-]*$')


def _accepted_flags_py(src: str):
    """파이썬 소스가 **실제로 받는** selftest 플래그 (AST).

    문자열 리터럴 안에 적힌 플래그는 세지 않는다 — 남의 플래그를 문서나 픽스처에
    적어 둔 것을 자기 진입점으로 오분류하지 않으려는 것이다.
    """
    got = set()
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return got
    for n in ast.walk(tree):
        #  ① `ap.add_argument('--selftest', …)`
        if (isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                and n.func.attr == 'add_argument'):
            for a in n.args:
                if isinstance(a, ast.Constant) and isinstance(a.value, str) \
                        and _RE_FLAG.match(a.value):
                    got.add(a.value)
        #  ② `'--selftest' in sys.argv`
        if isinstance(n, ast.Compare) and len(n.ops) == 1 and isinstance(n.ops[0], ast.In):
            tgt = n.comparators[0]
            is_argv = (isinstance(tgt, ast.Attribute) and tgt.attr == 'argv') or (
                isinstance(tgt, ast.Subscript)
                and isinstance(tgt.value, ast.Attribute) and tgt.value.attr == 'argv')
            if is_argv and isinstance(n.left, ast.Constant) \
                    and isinstance(n.left.value, str) and _RE_FLAG.match(n.left.value):
                got.add(n.left.value)
    return got


def entry_points(root: str):
    """→ 정렬된 `(경로, 플래그)` 목록.  한 파일이 여러 플래그를 받으면 각각 한 줄이다.

    ⚠ 러너(`check_all.sh`)는 제외한다 — 그것은 **레인 자신**이지 그 안의 항목이 아니다
      (`--selftest` 문자열이 잔뜩 있는 것은 남을 그렇게 부르기 때문이다).
    """
    out = set()
    for base in ('scripts', 'webapp'):
        d0 = os.path.join(root, base)
        if not os.path.isdir(d0):
            continue
        for r, ds, fs in os.walk(d0):
            ds[:] = [x for x in ds if x not in ('.git', 'node_modules', '__pycache__')]
            for f in fs:
                if not f.endswith(('.py', '.sh', '.mjs')):
                    continue
                p = os.path.relpath(os.path.join(r, f), root).replace(os.sep, '/')
                if p == CHECK_ALL:
                    continue
                try:
                    s = open(os.path.join(r, f), encoding='utf-8', errors='replace').read()
                except OSError:
                    continue
                #  ⚠ 파이썬은 **AST** 로 본다.  정규식은 *문자열 리터럴 안*의 플래그까지
                #    집는다 — 실측: 이 검사기 자신의 selftest 픽스처
                #    `w('scripts/c.py', "ap.add_argument('--selftest-temp')")` 가 이 파일을
                #    `--selftest-temp` 진입점으로 오분류했다.  59) 검사가 문자열 → AST 로
                #    올라간 것과 **같은 이유**다.
                flags = (_accepted_flags_py(s) if f.endswith('.py')
                         else {m for rx in _RE_ACCEPTS for m in rx.findall(s)})
                for fl in flags:
                    out.add((p, fl))
    return sorted(out)


def lanes(root: str):
    """→ (check_all 이 부르는 basename 집합, CI 가 부르는 basename 집합)."""
    def _names(path):
        try:
            s = open(os.path.join(root, path), encoding='utf-8', errors='replace').read()
        except OSError:
            return set()
        #  `scripts/x.py` · `webapp/x.py` · `node webapp/x.mjs` 를 그대로 집는다
        return set(re.findall(r'(?:scripts|webapp)/[A-Za-z0-9_./-]+\.(?:py|sh|mjs)', s))
    return _names(CHECK_ALL), _names(WORKFLOW)


def driver_lane(root: str) -> str:
    """드라이버(`--run-fast`)가 어느 레인에 배선돼 있나."""
    def _has(path):
        try:
            s = open(os.path.join(root, path), encoding='utf-8', errors='replace').read()
        except OSError:
            return False
        return DRIVER in ' '.join(s.split())
    a, b = _has(CHECK_ALL), _has(WORKFLOW)
    return 'both' if a and b else 'check_all' if a else 'ci' if b else 'none'


def observed_lane(p: str, in_ca: set, in_ci: set) -> str:
    a, b = p in in_ca, p in in_ci
    return 'both' if a and b else 'check_all' if a else 'ci' if b else 'none'


# ══════════════════════════════════════════════════════════════════════
#  ② 등재
# ══════════════════════════════════════════════════════════════════════

def load_inventory(root: str):
    """→ {(경로, 플래그): {klass, lane, owner, why}}."""
    fp = os.path.join(root, INVENTORY)
    out = {}
    if not os.path.exists(fp):
        return out
    for i, ln in enumerate(open(fp, encoding='utf-8'), 1):
        ln = ln.rstrip('\n')
        if not ln.strip() or ln.lstrip().startswith('#'):
            continue
        parts = [x.strip() for x in ln.split('\t')]
        if len(parts) < 6 or not all(parts[:6]):
            raise SystemExit(f'⛔ {INVENTORY}:{i} (경로,플래그,등급,레인,담당,이유) '
                             f'6칸이 필요하다 — {ln!r}')
        path, flag, klass, lane, owner, why = parts[:6]
        if not flag.startswith('--'):
            raise SystemExit(f'⛔ {INVENTORY}:{i} 플래그가 아니다 — {flag!r}')
        if klass not in CLASSES:
            raise SystemExit(f'⛔ {INVENTORY}:{i} 알 수 없는 등급 {klass!r} — {CLASSES}')
        if lane not in LANES:
            raise SystemExit(f'⛔ {INVENTORY}:{i} 알 수 없는 레인 {lane!r} — {LANES}')
        if (path, flag) in out:
            raise SystemExit(f'⛔ {INVENTORY}:{i} 중복 등재 — {path} {flag}')
        #  ★ 7번째 칸 (선택) = 등재별 시간 제한 `timeout=<초>` (10-15 Q5 · 1저자 *"권고대로"*):
        #    fast 레인 기본 180 s 에 경계로 걸리는 시험만 늘린다.  잘못 적은 칸은 기본값으로
        #    조용히 가지 않고 거부한다 · fast 가 아니면 드라이버가 안 돌리므로 뜻이 없어 거부.
        tmo = None
        if len(parts) >= 7 and parts[6]:
            m = _RE_TIMEOUT.match(parts[6])
            if not m or not 1 <= int(m.group(1)) <= 3600:
                raise SystemExit(f'⛔ {INVENTORY}:{i} 7번째 칸은 timeout=<1–3600 정수 초> — '
                                 f'{parts[6]!r}')
            if klass != 'fast':
                raise SystemExit(f'⛔ {INVENTORY}:{i} timeout 칸은 fast 등재에만 — {klass!r}')
            tmo = int(m.group(1))
        out[(path, flag)] = dict(klass=klass, lane=lane, owner=owner, why=why, timeout=tmo)
    return out


# ══════════════════════════════════════════════════════════════════════
#  ③ CI 가 돌리는 것의 **의존 폐포**
# ══════════════════════════════════════════════════════════════════════

def _swallows_import_error(node) -> bool:
    """이 `try` 의 `except` 들이 import 실패를 **삼키는가** (다시 raise 하지 않고).

    ★ 2026-09-14 (`R4-09` 후속) — 판정문: *"모든 선택적 GPU 패키지를 무조건 설치하는 것도
    맞지 않다"* · *"정적 import 감사는 완전한 실행 의존 폐포라고 부르지 말아야 한다."*
    `step3_sigma.py` 의 `cupy`·`cupyx`·`pyamg` 는 전부 `try/except ImportError` 안이고
    **등록된 fallback**(Jacobi-CG · CPU 경로)이 있다.  그것을 CI 에 요구하면 검사기가
    *"돌아가는 코드"* 를 빨간불로 만든다.
    ⚠ 면죄부가 아니다 — 핸들러가 **다시 raise** 하면 가드가 아니고(필수 의존), 같은 이름을
    가드 **밖에서도** import 하면 그쪽이 이긴다 (검사 ④i·④j).
    """
    hit = False
    for h in node.handlers:
        #  ⚠ **무조건** 다시 raise 할 때만 가드가 아니다 (핸들러 본문의 직계 문장).
        #    `if REQUIRE_GPU: raise SystemExit(...)` 처럼 **등록된 opt-in 플래그 아래**
        #    조건부로 올리는 것은 기본 경로에서 삼키므로 여전히 가드다 —
        #    `step3_sigma.py` 의 cupy 분기가 정확히 그 모양이고, 그 파일의 selftest 는
        #    `sys.modules['cupy'] = None` 로 **CPU 경로를 강제**해 실제로 통과한다.
        #    ⚠ 한계: 조건이 실제로 기본값에서 거짓인지는 정적으로 모른다.  그래서 이 검사를
        #      **완전한 실행 의존 폐포라고 부르지 않는다** (판정문 §6 의 그 문장).
        if any(isinstance(n, ast.Raise) for n in h.body):
            return False                          # 무조건 다시 올린다 = 필수 의존
        t = h.type
        if t is None:
            hit = True                            # bare except
            continue
        for e in (t.elts if isinstance(t, ast.Tuple) else [t]):
            if getattr(e, 'id', getattr(e, 'attr', '')) in (
                    'ImportError', 'ModuleNotFoundError', 'Exception', 'BaseException'):
                hit = True
    return hit


def _imports(src: str, deep: bool):
    """→ (가드 **밖** import, 가드 **안** import).  이름 단위, 최상위 패키지만."""
    plain, guarded = set(), set()
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return plain, guarded

    def add(node, g):
        tgt = guarded if g else plain
        if isinstance(node, ast.Import):
            for a in node.names:
                tgt.add(a.name.split('.')[0])
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            tgt.add(node.module.split('.')[0])

    def walk(node, g):
        for child in ast.iter_child_nodes(node):
            if isinstance(child, ast.Try) and _swallows_import_error(child):
                for n in child.body:
                    add(n, True); walk(n, True)
                for n in child.handlers + child.orelse + child.finalbody:
                    add(n, g); walk(n, g)
                continue
            add(child, g)
            walk(child, g)

    if deep:
        walk(tree, False)
    else:
        for n in tree.body:
            if isinstance(n, ast.Try) and _swallows_import_error(n):
                for m in n.body:
                    add(m, True); walk(m, True)
                for m in n.handlers + n.orelse + n.finalbody:
                    add(m, False); walk(m, False)
            elif isinstance(n, (ast.Try, ast.If, ast.With)):
                add(n, False); walk(n, False)
            else:
                add(n, False)
    return plain, guarded


def _toplevel_imports(src: str):
    """모듈 **최상위**(try·if·with 블록 포함) 의 **가드 밖** import 만.

    함수 안 지연 import 는 세지 않는다 (모듈을 import 해도 그 경로가 돈다는 보장이 없다).
    ⚠ `try/except ImportError` 로 **삼켜지는** import 도 세지 않는다 — 등록된 fallback 이
      있는 선택 의존이라 CI 에 요구하면 돌아가는 코드를 빨간불로 만든다 (`_swallows_import_error`).
    """
    return _imports(src, deep=False)[0]


def _all_imports(src: str):
    """AST 전체의 **가드 밖** import (깊이 무관).  **진입점 파일**에 쓴다 — 그 파일은 통째로
    도니까 `main()` 안의 `import app` 도 실제로 실행된다.

    ⚠ 이것이 없으면 웹앱 테스트의 의존을 통째로 놓친다: 다섯 테스트가 전부
      `def main(): import app` 꼴이라 최상위만 보면 flask 가 안 보이고, 그래서 CI 가
      flask 를 안 깔아도 검사가 초록이었다 (R19 Q6 P2 의 바로 그 상태).
    ⚠ 반대 방향의 과조임도 실재했다 — 가드를 안 보면 `step3_sigma.py` 의 `cupy`·`cupyx`·
      `pyamg` 를 CI 에 요구하게 된다 (4라운드 `R4-09` 후속).  그 셋은 `try/except ImportError`
      안이고 등록된 CPU fallback 이 있다.
    """
    return _imports(src, deep=True)[0]


def import_closure(root: str, starts, top_starts=()):
    """리포 안 모듈을 따라가며 모은 **외부** 의존.

    진입점은 전체 AST 를, 거기서 도달한 모듈은 **최상위**만 본다 (모듈을 import 하면
    최상위는 반드시 돌지만 함수 안까지 돈다는 보장은 없다).

    `top_starts` = **드라이버가 펴서 돌리는** 진입점 (`--run-fast`).  이들도 `python <파일>
    --selftest` 로 실제로 도니까 폐포에 **들어와야 하지만**, 세는 범위는 최상위뿐이다 —
    `--selftest` 경로가 함수 안의 GPU import 까지 탄다는 보장이 없기 때문이다
    (전체 AST 로 세면 cupy·taichi·mph 까지 CI 에 요구하게 된다).
    """
    local = {}
    for base in ('scripts', 'webapp'):
        d0 = os.path.join(root, base)
        if os.path.isdir(d0):
            for f in os.listdir(d0):
                if f.endswith('.py'):
                    local[f[:-3]] = os.path.join(base, f)
    std = set(getattr(sys, 'stdlib_module_names', ()))
    starts = list(starts)
    queue = [(r, True) for r in starts] + [(r, False) for r in top_starts]
    #  ★★ `seen` 은 파일이 아니라 **(파일, 검사 모드)** 다 (2026-09-14, `R4-09`).
    #    초판은 집합이라 파일만 봤고, 큐가 LIFO 라 **약한 모드(top-only)가 먼저** 꺼내져
    #    같은 파일의 **강한 모드(전체 AST)가 생략**됐다 — 확장을 넣자 실 리포에서
    #    `adjustText`·`cupy`·`cupyx`·`pyamg` 가 direct 검사에서 **사라졌다**.
    #    범위를 늘린 변경이 기존 검사 강도를 **깎은** 것이다.  ⇒ 강한 쪽으로 병합한다.
    seen, third = {}, set()
    while queue:
        rel, is_start = queue.pop()
        if not rel.endswith('.py'):
            continue
        prev = seen.get(rel)                       # None 처음 · True 강한 모드로 봄 · False 약한 모드만
        if prev is True or (prev is False and not is_start):
            continue
        seen[rel] = bool(is_start) or bool(prev)
        fp = os.path.join(root, rel)
        if not os.path.exists(fp):
            continue
        _src = open(fp, encoding='utf-8', errors='replace').read()
        for m in (_all_imports(_src) if is_start else _toplevel_imports(_src)):
            if m in std or m.startswith('_'):
                continue
            if m in local:
                queue.append((local[m], False))
            else:
                third.add(m)
    return third


def ci_installed(root: str):
    """워크플로가 `pip install` 하는 배포 이름들."""
    try:
        s = open(os.path.join(root, WORKFLOW), encoding='utf-8', errors='replace').read()
    except OSError:
        return set()
    got = set()
    for m in re.finditer(r'pip install([^\n]*)', s):
        for tok in m.group(1).split():
            if tok.startswith('-'):
                continue
            got.add(re.split(r'[=<>\[]', tok)[0].lower())
    return got


def driver_expanded_starts(root: str, inv=None):
    """드라이버(`--run-fast`)가 **펴서** 돌리는 진입점 파일들.

    ★★ 2026-09-14 — 여기가 사각지대였다 (CLAUDE.md 규율 ⑤ *"후보를 고르는 코드가 곧
    사각지대"*).  `ci_python_targets` 는 워크플로 **본문에 이름이 적힌** 스크립트만 찾는데,
    워크플로는 드라이버 한 줄로 등재된 `fast` **116 파일**을 돌린다.  그 116개의 import 는
    폐포 밖이었고, 그래서 `run_network_full_corrections.py` 의 최상위 `import pandas` 가
    안 보였다 — 검사기는 *"CI 의존 폐포를 계산한다"* 고 적어 놓고 **초록**이었으며 CI 는
    `ModuleNotFoundError: No module named 'pandas'` 로 **빨간불**이었다 (run 532~535).
    드라이버가 CI 레인에 없으면 빈 목록을 준다 (그때는 실제로 안 도니까).
    """
    if driver_lane(root) not in ('ci', 'both'):
        return []          # CI 레인에 없으면 실제로 안 돈다
    inv = load_inventory(root) if inv is None else inv
    return sorted({p for (p, _fl), r in inv.items() if r['klass'] == 'fast'})


def ci_python_targets(root: str):
    """CI 가 `python …` 으로 부르는 리포 안 스크립트."""
    try:
        s = open(os.path.join(root, WORKFLOW), encoding='utf-8', errors='replace').read()
    except OSError:
        return []
    return sorted(set(re.findall(r'python3?\s+((?:scripts|webapp)/[A-Za-z0-9_./-]+\.py)', s)))


# ══════════════════════════════════════════════════════════════════════
#  ④ 검사
# ══════════════════════════════════════════════════════════════════════

def run(root: str, verbose: bool = True):
    eps = entry_points(root)
    inv = load_inventory(root)
    in_ca, in_ci = lanes(root)
    drv = driver_lane(root)
    errs = []

    for p, fl in eps:
        if (p, fl) not in inv:
            errs.append(f'등재 없음 (분류되지 않은 진입점): {p} {fl}')
    for p, fl in inv:
        if (p, fl) in eps:
            continue
        why = ('파일이 없다' if not os.path.exists(os.path.join(root, p))
               else f'{fl} 를 더는 받지 않는다')
        errs.append(f'낡은 등재 ({why}): {p} {fl}')

    lane_bad = []
    for (p, fl), row in inv.items():
        if (p, fl) not in eps:
            continue
        obs = observed_lane(p, in_ca, in_ci)
        if obs != row['lane']:
            lane_bad.append(f'레인 불일치: {p}  등재={row["lane"]}  실제={obs}')
        #  ★ fast 인데 아무 데서도 안 불리면 그것이 바로 Q6 가 지적한 상태다.
        #    단 **드라이버가 양쪽에 배선돼 있으면** 그것이 돌려 준다.
        if row['klass'] == 'fast' and obs == 'none' and drv != 'both':
            lane_bad.append(f'fast 인데 어디서도 안 불린다: {p} {fl}  '
                            f'(드라이버 `{DRIVER}` 도 {drv})')
    errs += lane_bad

    #  ── CI 의존 폐포 ──────────────────────────────────────────────────
    targets = ci_python_targets(root)
    need = import_closure(root, targets, driver_expanded_starts(root, inv))
    have = ci_installed(root)
    missing = sorted(m for m in need
                     if _PIP_NAME.get(m, m).lower() not in have
                     and _PROVIDED_BY.get(m, '') not in have)
    for m in missing:
        errs.append(f'CI 가 {m} 를 깔지 않는다 (pip: {_PIP_NAME.get(m, m)}) — '
                    f'깨끗한 러너에서 import 부터 죽는다')

    if verbose:
        print(f'진입점 {len(eps)}개 · 등재 {len(inv)}개')
        by = {}
        for k in eps:
            kl = inv.get(k, {}).get('klass', '(미등재)')
            by[kl] = by.get(kl, 0) + 1
        print('  등급별: ' + ' · '.join(f'{k} {v}' for k, v in sorted(by.items())))
        _ln = [observed_lane(p, in_ca, in_ci) for p, _ in eps]
        print(f'  레인:   both {_ln.count("both")} · 한쪽 '
              f'{_ln.count("check_all") + _ln.count("ci")} · 없음 {_ln.count("none")}')
        print(f'  드라이버 `{DRIVER}` → {drv}'
              + ('' if drv == 'both' else '   ⛔ 양쪽에 있어야 fast 가 실제로 돈다'))
        print(f'  CI 대상 {len(targets)}개 → 외부 의존 {len(need)}종 '
              f'({", ".join(sorted(need)) or "없음"})')
        if errs:
            print(f'\n⛔ {len(errs)}건')
            for e in errs[:40]:
                print(f'  {e}')
            if len(errs) > 40:
                print(f'  … 외 {len(errs) - 40}건')
    return (1 if errs else 0), errs


# ══════════════════════════════════════════════════════════════════════
#  ⑤ 초안 — **실제로 돌려서** 등급을 정한다
# ══════════════════════════════════════════════════════════════════════

def changed_files(root: str, rev: str = 'HEAD'):
    """`rev` 뒤로 바뀐 파일 + 아직 넣지 않은 새 파일."""
    git = lambda *a: subprocess.run(['git', *a, '-z'], cwd=root, capture_output=True, text=True, check=True).stdout.split('\0')
    return sorted({x for x in git('diff', '--name-only', rev) + git('ls-files', '-o', '--exclude-standard') if x})


def related(root: str, changed, keys):
    """`keys` 가운데 `changed` 를 읽는 자기검사 (2026-12-27 · SELF-281: 도구와 짝인 글을 바꾸고 그 시험을 돌리지 않아 밤 게이트가 막힐 뻔했다).

    읽는다 = 시험이나 그것이 import 하는 리포 모듈이 ① 바뀐 파일 자신이거나 ② 그 경로 · 파일 이름 · 폴더 이름을 코드의 문자열로 적는다 (설명 글 · 주석은 세지 않는다).  흔한 이름 (README.md · docs) 은 경로로만 센다.
    이 그물에 걸리지 않는 것 = 이름을 조각내 만드는 시험 · 트리 전체를 훑는 검사 → 밤 게이트가 본다.  트리가 깨끗해야 통과하는 시험 (wsl_network_smoke) 이 걸리면 커밋한 뒤에 돌린다."""
    changed, words = set(changed), set()
    for c in changed:
        folder, name = os.path.split(c)
        words.add(c)
        words.update(w for w in (name, os.path.basename(folder)) if len(w) >= 9 and w.lower() not in ('readme.md', 'verdict.md') and ('_' in w or name.endswith('.py') and w == name))
        if name.endswith('.py'):
            words.add(name)
    local = {f[:-3]: f'{b}/{f}' for b in ('scripts', 'webapp') if os.path.isdir(os.path.join(root, b)) for f in os.listdir(os.path.join(root, b)) if f.endswith('.py')}
    src = {}

    def text(rel):
        if rel not in src:
            fp = os.path.join(root, rel)
            src[rel] = open(fp, encoding='utf-8', errors='replace').read() if os.path.exists(fp) else ''
        return src[rel]

    said = {}

    def strings(rel):
        """코드의 문자열만 (설명 글 · 주석 빼고).  파이썬이 아니거나 못 읽는 파일은 글 전체."""
        if rel not in said:
            try:
                tree = ast.parse(text(rel)) if rel.endswith('.py') else None
            except SyntaxError:
                tree = None
            if tree is None:
                said[rel] = text(rel)
            else:
                told = {id(n.value) for n in ast.walk(tree) if isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant)}
                said[rel] = '\n'.join(n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in told)
        return said[rel]

    calls = {}

    def called(rel):
        if rel not in calls:
            calls[rel] = [local[m] for m in (_all_imports(text(rel)) if rel.endswith('.py') else ()) if m in local]
        return calls[rel]

    def reached(start):
        seen, queue = set(), [start]
        while queue:
            rel = queue.pop()
            if rel not in seen:
                seen.add(rel)
                queue += called(rel)
        return seen
    hit = {}

    def reads(rel):
        if rel not in hit:
            hit[rel] = rel in changed or any(w in strings(rel) for w in words)
        return hit[rel]
    return [key for key in keys if any(map(reads, reached(key[0])))]


def gate_tests(root: str):
    """check_all.sh 가 파일 이름만으로 부르는 시험 (test_* · 인자 없음) — 웹앱 시험 65 개는 등재표가 아니라 여기에 있다 (모두 1 분쯤 · 2026-12-27).
    같은 꼴의 `scripts/test_*` 는 몇 분씩 걸리는 것이 많아 고르지 않는다 → 밤 게이트의 몫이다."""
    fp = os.path.join(root, CHECK_ALL)
    if not os.path.exists(fp):
        return []
    pat = re.compile(r"run '[^']*'\s+python3\s+(webapp/test_\S+\.py)\s*(?:#.*)?$")
    return sorted({(m.group(1), '') for m in map(pat.match, open(fp, encoding='utf-8').read().splitlines()) if m})


def run_fast(root: str, timeout: int = 180, workers: int = 6, since: str | None = None):
    """등재된 `fast` 를 전부 돌린다 — 이것이 레인이다.

    ★ 손목록 대신 **등재를 읽어** 돈다.  새 검사기를 만들면 등재만 하면 자동으로 돌고,
      목록이 낡을 자리가 없다 (규칙 K 의 10개짜리 손목록이 낡은 것이 계기다).
    since: 그 커밋 뒤로 바뀐 파일을 읽는 것만 (커밋 전 점검 · 전수는 여전히 게이트가 돈다).
    """
    import concurrent.futures as cf
    inv = load_inventory(root)
    eps = set(entry_points(root))
    todo = sorted(k for k, v in inv.items() if v['klass'] == 'fast' and k in eps)
    if not todo and since is None:
        print('⛔ 등재에 fast 가 하나도 없다 — 등재가 비었거나 경로가 어긋났다')
        return 1
    if since is not None:
        changed = changed_files(root, since)
        named = {p for p, _ in todo}
        todo = related(root, changed, todo + [k for k in gate_tests(root) if k[0] not in named])
        print(f'바뀐 파일 {len(changed)} → 읽는 자기검사 {len(todo)}: ' + ' · '.join(p for p, _ in todo))
        if not todo:
            return 0

    def one(key):
        p, fl = key
        cmd = (['bash', p] if p.endswith('.sh')
               else ['node', p] if p.endswith('.mjs') else [sys.executable, p])
        lim = inv.get(key, {}).get('timeout') or timeout     # 등재별 제한이 있으면 그것이 우선
        t = time.time()
        try:
            r = subprocess.run(cmd + ([fl] if fl else []), cwd=root, capture_output=True,
                               text=True, timeout=lim)
            rc, out = r.returncode, r.stdout + r.stderr
        except subprocess.TimeoutExpired:
            rc, out = 124, f'{lim}s TIMEOUT'
        except OSError as e:
            rc, out = 127, str(e)
        return key, rc, time.time() - t, out

    bad, t0 = [], time.time()
    with cf.ThreadPoolExecutor(max_workers=workers) as ex:
        for (p, fl), rc, sec, out in ex.map(one, todo):
            if rc:
                bad.append((p, fl, rc, out))
                print(f'  ✗ {p} {fl}  rc={rc}')
            elif sec > 20:
                print(f'  · {p} {fl}  {sec:.0f}s (느려졌다 — 등재를 slow 로 옮길 것)')
    if since is not None and bad:                    # 함께 돌면 캐시 파일을 서로 지우는 시험이 있다 → 게이트처럼 혼자서 한 번 더
        again = [(k, one(k)) for k in [(p, fl) for p, fl, _, _ in bad]]
        for (p, fl), (_, rc, sec, _out) in again:
            print(f'  · {p} {fl}  혼자서 다시 → ' + ('통과 (함께 돌 때만 실패)' if rc == 0 else f'rc={rc}'))
        bad = [(p, fl, rc, out) for (p, fl), (_, rc, _s, out) in again if rc]
    print(f'fast 자기검사 {len(todo) - len(bad)}/{len(todo)} 통과  '
          f'({time.time() - t0:.0f}s)')
    for p, fl, rc, out in bad:
        print(f'\n── {p} {fl}  rc={rc} ' + '─' * 30)
        for ln in [x for x in out.splitlines() if x.strip()][-12:]:
            print('   ' + ln[:160])
    return 1 if bad else 0


def draft(root: str, timeout: int = 90, workers: int = 6):
    import concurrent.futures as cf
    eps = entry_points(root)
    in_ca, in_ci = lanes(root)

    def probe(key):
        p, fl = key
        cmd = (['bash', p] if p.endswith('.sh')
               else ['node', p] if p.endswith('.mjs') else [sys.executable, p])
        t = time.time()
        try:
            r = subprocess.run(cmd + [fl], cwd=root, capture_output=True,
                               text=True, timeout=timeout)
            rc, out = r.returncode, r.stdout + r.stderr
        except subprocess.TimeoutExpired:
            rc, out = 124, 'TIMEOUT'
        except OSError as e:
            rc, out = 127, str(e)
        return key, rc, time.time() - t, out

    rows = []
    with cf.ThreadPoolExecutor(max_workers=workers) as ex:
        for (p, fl), rc, sec, out in ex.map(probe, eps):
            if rc == 124:
                klass, why = 'slow', f'{timeout}s 안에 안 끝난다 (실측)'
            elif rc != 0:
                first = next((ln.strip() for ln in out.splitlines()
                              if 'Error' in ln or 'error' in ln), '')[:110]
                klass = 'external' if ('ModuleNotFoundError' in out
                                       or 'FileNotFoundError' in out) else 'broken'
                why = f'rc={rc} · {first}' if first else f'rc={rc}'
            elif sec > 20:
                klass, why = 'slow', f'초록이나 {sec:.0f}s (실측)'
            else:
                klass, why = 'fast', f'초록 {sec:.1f}s (실측)'
            rows.append((p, fl, klass, observed_lane(p, in_ca, in_ci), 'claude', why))
    for r in sorted(rows):
        print('\t'.join(r))


def _selftest():
    import tempfile
    ok, bad = 0, []

    def chk(name, cond, extra=''):
        nonlocal ok
        if cond:
            ok += 1
        else:
            bad.append(f'{name} {extra}')

    root = tempfile.mkdtemp(prefix='inv_')
    for d in ('scripts', 'webapp', 'docs/reviews', '.github/workflows'):
        os.makedirs(os.path.join(root, d), exist_ok=True)

    def w(rel, s):
        open(os.path.join(root, rel), 'w', encoding='utf-8').write(s)

    w('scripts/a.py', "import argparse\nap.add_argument('--selftest')\n")
    w('scripts/b.py', "if '--selftest' in sys.argv: pass\n")
    w('scripts/c.py', "ap.add_argument('--selftest-temp')\n")
    w('scripts/plain.py', 'x = 1\n')
    #  ⚠ 남을 `--selftest` 로 **부르기만** 하는 파일 — 진입점이 아니다 (실측:
    #    `mutation_sweep_20260825.py` 가 이 모양이라 초판이 오분류했다)
    w('scripts/caller.py', "run(['python3', 'scripts/a.py', '--selftest'])\n")
    w(CHECK_ALL, 'python3 scripts/a.py --selftest\n')
    w(WORKFLOW, '  - run: python scripts/a.py --selftest\n'
                '  - run: python -m pip install --quiet numpy\n')

    eps = entry_points(root)
    chk('① 진입점을 찾는다 (argparse·sys.argv 두 형태)',
        eps == [('scripts/a.py', '--selftest'), ('scripts/b.py', '--selftest'),
                ('scripts/c.py', '--selftest-temp')], str(eps))
    chk('★① 플래그가 다르면 그 플래그를 적는다 (바 --selftest 가 아니다)',
        ('scripts/c.py', '--selftest-temp') in eps, str(eps))
    chk('① `--selftest` 없는 파일은 안 센다',
        not any(p == 'scripts/plain.py' for p, _ in eps))
    chk('★① 남을 그렇게 **부르기만** 하는 파일은 진입점이 아니다',
        not any(p == 'scripts/caller.py' for p, _ in eps), str(eps))
    chk('★① 러너 자신은 진입점이 아니다 (남을 그렇게 부를 뿐)',
        not any(p == CHECK_ALL for p, _ in eps))
    ca, ci = lanes(root)
    chk('② 레인을 읽는다', 'scripts/a.py' in ca and 'scripts/a.py' in ci, f'{ca} {ci}')
    chk('② 실제 레인 판정', observed_lane('scripts/a.py', ca, ci) == 'both'
        and observed_lane('scripts/b.py', ca, ci) == 'none')

    w(INVENTORY, 'scripts/a.py\t--selftest\tfast\tboth\tclaude\t초록\n')
    rc, errs = run(root, verbose=False)
    chk('★③ 미등재 진입점을 잡는다', rc == 1 and any('scripts/b.py' in e for e in errs), str(errs))

    w(INVENTORY, 'scripts/a.py\t--selftest\tfast\tboth\tclaude\t초록\n'
                 'scripts/b.py\t--selftest\tlegacy\tnone\tclaude\t역사 기록용\n'
                 'scripts/c.py\t--selftest-temp\tlegacy\tnone\tclaude\t다른 플래그\n')
    rc, errs = run(root, verbose=False)
    chk('③ 전부 등재되면 통과', rc == 0, str(errs))

    w(INVENTORY, 'scripts/a.py\t--selftest\tfast\tboth\tclaude\t초록\n'
                 'scripts/b.py\t--selftest\tfast\tnone\tclaude\t초록\n'
                 'scripts/c.py\t--selftest-temp\tlegacy\tnone\tclaude\t다른 플래그\n')
    rc, errs = run(root, verbose=False)
    chk('★③ fast 인데 아무 레인에도 없으면 잡는다',
        rc == 1 and any('fast 인데' in e for e in errs), str(errs))

    w(INVENTORY, 'scripts/a.py\t--selftest\tfast\tci\tclaude\t초록\n'
                 'scripts/b.py\t--selftest\tlegacy\tnone\tclaude\t역사\n'
                 'scripts/c.py\t--selftest-temp\tlegacy\tnone\tclaude\t다른 플래그\n')
    rc, errs = run(root, verbose=False)
    chk('★③ 레인 불일치를 잡는다 (등재 ci · 실제 both)',
        rc == 1 and any('레인 불일치' in e for e in errs), str(errs))

    w(INVENTORY, 'scripts/a.py\t--selftest\tfast\tboth\tclaude\t초록\n'
                 'scripts/b.py\t--selftest\tlegacy\tnone\tclaude\t역사\n'
                 'scripts/c.py\t--selftest-temp\tlegacy\tnone\tclaude\t다른 플래그\n'
                 'scripts/gone.py\t--selftest\tfast\tnone\tclaude\t없어진 것\n')
    rc, errs = run(root, verbose=False)
    chk('★③ 사라진 파일의 등재를 잡는다',
        rc == 1 and any('낡은 등재' in e and 'gone' in e for e in errs), str(errs))

    for bad_row, label in (('scripts/a.py\t--selftest\tfast\tboth\tclaude\n', '칸이 모자란 등재'),
                           ('scripts/a.py\t--selftest\tquick\tboth\tclaude\t초록\n', '알 수 없는 등급'),
                           ('scripts/a.py\t--selftest\tfast\teverywhere\tclaude\t초록\n', '알 수 없는 레인'),
                           ('scripts/a.py\t--selftest\tfast\tboth\tclaude\t초록\n'
                            'scripts/a.py\tfast\tboth\tclaude\t또\n', '중복 등재')):
        w(INVENTORY, bad_row)
        try:
            load_inventory(root)
            chk(f'★③ {label} 를 거부', False, '통과해 버렸다')
        except SystemExit:
            chk(f'★③ {label} 를 거부', True)

    #  ── ④ CI 의존 폐포 ────────────────────────────────────────────────
    w('scripts/a.py', "import argparse\nimport helper\nap.add_argument('--selftest')\n")
    w('scripts/helper.py', 'import numpy\nimport flask\n')
    w(INVENTORY, 'scripts/a.py\t--selftest\tfast\tboth\tclaude\t초록\n'
                 'scripts/b.py\t--selftest\tlegacy\tnone\tclaude\t역사\n'
                 'scripts/c.py\t--selftest-temp\tlegacy\tnone\tclaude\t다른 플래그\n')
    need = import_closure(root, ['scripts/a.py'])
    chk('★④ 리포 안 모듈을 **따라가** 외부 의존을 모은다 (a → helper → flask)',
        need == {'numpy', 'flask'}, str(need))
    rc, errs = run(root, verbose=False)
    chk('★★④ CI 가 안 까는 의존을 잡는다 (깨끗한 러너에서 import 부터 죽는다)',
        rc == 1 and any('flask' in e for e in errs), str(errs))
    w(WORKFLOW, '  - run: python scripts/a.py --selftest\n'
                '  - run: python -m pip install --quiet numpy flask\n')
    rc, errs = run(root, verbose=False)
    chk('④ 깔면 통과', rc == 0, str(errs))
    w('scripts/helper.py', 'import numpy\nfrom PIL import Image\n')
    rc, errs = run(root, verbose=False)
    chk('★④ import 이름과 pip 이름이 다른 것도 안다 (PIL → pillow)',
        rc == 1 and any('pillow' in e for e in errs), str(errs))
    w('scripts/helper.py', 'def f():\n    import flask\n    return flask\n')
    need = import_closure(root, ['scripts/a.py'])
    chk('④ 함수 안 지연 import 는 세지 않는다 (CI 가 그 경로를 안 탄다)',
        'flask' not in need, str(need))

    #  ── ④b **드라이버가 펴는 것도 폐포 안** (2026-09-14, 실사고 재현) ────────────────
    #    워크플로에 이름이 적힌 것은 드라이버 한 줄뿐인데, 그 한 줄이 등재된 `fast` 를
    #    전부 돌린다.  옛 판은 `ci_python_targets` (= 워크플로 본문 정규식) 만 봐서 그
    #    116개의 import 를 **한 번도 안 봤다** → `pandas` 누락이 CI 에서만 빨간불이었다
    #    (run 532~535).  규율 ⑤: 후보를 고르는 코드가 곧 사각지대다.
    w('scripts/d.py', 'import pandas\n')          # 드라이버만 돌리는 진입점
    w(INVENTORY, 'scripts/d.py\t--selftest\tfast\tci\tclaude\t초록\n')
    w(WORKFLOW, '  - run: python scripts/check_selftest_inventory.py --run-fast\n'
                '  - run: python -m pip install --quiet numpy\n')
    chk('★★④b 드라이버가 펴서 돌리는 진입점이 폐포에 들어온다 (옛 판은 못 봤다)',
        driver_expanded_starts(root) == ['scripts/d.py'] and
        'pandas' in import_closure(root, ci_python_targets(root),
                                   driver_expanded_starts(root)),
        f'확장={driver_expanded_starts(root)} · 타깃={ci_python_targets(root)}')
    rc, errs = run(root, verbose=False)
    chk('★★④b CI 가 안 까는 그 의존을 **실제로 잡는다**',
        rc == 1 and any('pandas' in e for e in errs), str(errs))
    #  ④c **판별력** — 옛 판(확장 없이)은 같은 픽스처에서 초록이다
    chk('★④c 판별력: 확장을 빼면 그 의존이 안 보인다 (= 옛 판의 false-green)',
        'pandas' not in import_closure(root, ci_python_targets(root)),
        '확장 없이도 보였다 — 이 검사는 판별력이 없다')
    #  ④d 드라이버가 CI 레인에 **없으면** 확장하지 않는다 (안 도는 것을 요구하지 않는다)
    w(WORKFLOW, '  - run: python -m pip install --quiet numpy\n')
    chk('④d 드라이버가 CI 에 없으면 확장하지 않는다', driver_expanded_starts(root) == [])
    #  ★★ ④f **범위를 늘리면 기존 검사가 약해져서는 안 된다** (2026-09-14, 4라운드 `R4-09`).
    #     어제 넣은 확장이 바로 그 결함을 만들었다: 큐가 LIFO 라 **약한 모드(top-only)가 먼저**
    #     꺼내지고 `seen` 이 파일만 봐서 **강한 모드(전체 AST)가 생략**됐다.  실 리포에서
    #     `adjustText`·`cupy`·`cupyx`·`pyamg` 네 이름이 direct 에서 **사라졌다**.
    #     ⇒ 파일별 검사 모드를 **강한 쪽으로 병합**한다.
    w('scripts/e.py', 'import argparse\n\n\ndef go():\n    import r4_only_inside_a_function\n')
    _direct_only = import_closure(root, ['scripts/e.py'])
    _both = import_closure(root, ['scripts/e.py'], ['scripts/e.py'])
    chk('★★④f 확장에 같은 파일이 들어와도 direct 의 **전체 AST** 검사가 살아 있다 (R4-09)',
        'r4_only_inside_a_function' in _direct_only
        and 'r4_only_inside_a_function' in _both,
        f'direct만={sorted(_direct_only)} · direct+확장={sorted(_both)}')
    chk('④g 확장에만 있는 파일은 여전히 최상위만 센다 (④e 와 모순되지 않는다)',
        'r4_only_inside_a_function' not in import_closure(root, [], ['scripts/e.py']))
    #  ★★ ④h~④j **가드된 선택 의존을 CI 에 요구하지 않는다** (`R4-09` 후속).
    #     판정문: *"모든 선택적 GPU 패키지를 무조건 설치하는 것도 맞지 않다."*
    #     실물: `step3_sigma.py` 의 cupy·cupyx·pyamg 는 전부 try/except 안이고 등록된 CPU
    #     fallback 이 있는데, 가드를 안 보면 검사기가 **돌아가는 코드를 빨간불로** 만든다.
    w('scripts/g.py', 'import argparse\ntry:\n    import r4_optional_pkg\n'
                      'except ImportError:\n    r4_optional_pkg = None\n')
    chk('★★④h try/except ImportError 로 **삼키는** import 는 요구하지 않는다',
        'r4_optional_pkg' not in import_closure(root, ['scripts/g.py']))
    w('scripts/g.py', 'import argparse\nimport r4_optional_pkg\ntry:\n    import r4_optional_pkg\n'
                      'except ImportError:\n    pass\n')
    chk('★④i 같은 이름을 가드 **밖에서도** import 하면 요구한다 (가드는 면죄부가 아니다)',
        'r4_optional_pkg' in import_closure(root, ['scripts/g.py']))
    w('scripts/g.py', 'import argparse\ntry:\n    import r4_optional_pkg\n'
                      'except ImportError:\n    raise\n')
    chk('★④j 핸들러가 **무조건** 다시 raise 하면 가드가 아니다 (필수 의존)',
        'r4_optional_pkg' in import_closure(root, ['scripts/g.py']))
    w('scripts/g.py', 'import argparse\nREQUIRE = False\ntry:\n    import r4_optional_pkg\n'
                      'except Exception:\n    if REQUIRE:\n        raise SystemExit(1)\n'
                      '    r4_optional_pkg = None\n')
    chk('④j2 **조건부** raise (등록된 opt-in 플래그) 는 여전히 가드다 — step3_sigma 의 cupy 모양',
        'r4_optional_pkg' not in import_closure(root, ['scripts/g.py']))
    #  ④e 드라이버 확장은 **최상위만** 센다 — `--selftest` 가 함수 안 GPU import 까지
    #     탄다는 보장이 없다.  전체 AST 로 세면 cupy·taichi 를 CI 에 요구하게 된다.
    w('scripts/d.py', 'import pandas\n\n\ndef gpu():\n    import cupy\n    return cupy\n')
    w(WORKFLOW, '  - run: python scripts/check_selftest_inventory.py --run-fast\n'
                '  - run: python -m pip install --quiet numpy pandas\n')
    _need = import_closure(root, ci_python_targets(root), driver_expanded_starts(root))
    chk('★④e 확장 진입점은 최상위만 — 함수 안 cupy 를 CI 에 요구하지 않는다',
        'pandas' in _need and 'cupy' not in _need, str(sorted(_need)))

    #  ★★ ⑤ 등재별 시간 제한 (10-15 Q5 · 1저자 *"권고대로"*) — fast 레인 기본 180 s 에
    #     경계로 걸리는 시험 하나 (`run_network_194_parallel.py` 혼자 166–169 s) 만 등재
    #     7번째 칸 `timeout=<초>` 로 늘린다.  시험 내용 · 레인 · 등급은 그대로다.
    import contextlib
    import io
    r5 = tempfile.mkdtemp(prefix='inv5_')
    for d in ('scripts', 'docs/reviews'):
        os.makedirs(os.path.join(r5, d), exist_ok=True)

    def w5(rel, s):
        open(os.path.join(r5, rel), 'w', encoding='utf-8').write(s)

    w5('scripts/slow.py', "import sys\nimport time\nif '--selftest' in sys.argv:\n"
                          "    time.sleep(1.5)\n")
    row = 'scripts/slow.py\t--selftest\tfast\tboth\tclaude\t시험'
    w5(INVENTORY, row + '\ttimeout=300\n')
    _inv5 = load_inventory(r5).get(('scripts/slow.py', '--selftest'), {})
    chk('★⑤a 7번째 칸 timeout=300 을 읽는다', _inv5.get('timeout') == 300, repr(_inv5))
    w5(INVENTORY, row + '\n')
    _inv5 = load_inventory(r5).get(('scripts/slow.py', '--selftest'), {})
    chk('⑤b 7번째 칸이 없으면 등재 제한 없음 (None = 드라이버 기본값)',
        'timeout' in _inv5 and _inv5.get('timeout') is None, repr(_inv5))
    for _badcol in ('timeout=abc', 'timeout=0', 'timeout=5000', 't=300', 'timeout=30.5'):
        w5(INVENTORY, row + '\t' + _badcol + '\n')
        try:
            load_inventory(r5)
            _raised = False
        except SystemExit:
            _raised = True
        chk(f'⑤c 잘못된 7번째 칸 {_badcol!r} 은 거부한다 (조용히 기본값으로 가지 않는다)', _raised)
    w5(INVENTORY, row.replace('\tfast\t', '\tslow\t') + '\ttimeout=300\n')
    try:
        load_inventory(r5)
        _raised = False
    except SystemExit:
        _raised = True
    chk('⑤c2 timeout 칸은 fast 등재에만 (드라이버가 돌리지 않는 등급엔 뜻이 없다)', _raised)
    w5(INVENTORY, row + '\n')
    with contextlib.redirect_stdout(io.StringIO()) as _o:
        _rc = run_fast(r5, timeout=1, workers=1)
    chk('★⑤d 등재 제한이 없으면 드라이버 기본값 (1 s) 에서 1.5 s 시험은 시간 초과 (rc 1)',
        _rc == 1 and '1s TIMEOUT' in _o.getvalue(), _o.getvalue()[-200:])
    w5(INVENTORY, row + '\ttimeout=5\n')
    with contextlib.redirect_stdout(io.StringIO()) as _o:
        _rc = run_fast(r5, timeout=1, workers=1)
    chk('★⑤e 등재 제한 5 s 면 같은 시험이 통과 (rc 0) — 드라이버 기본값보다 등재가 우선',
        _rc == 0, _o.getvalue()[-200:])

    #  ── ⑥ --related: 바꾼 파일을 읽는 시험만 (2026-12-27 · SELF-281) ──
    r6 = tempfile.mkdtemp(); os.makedirs(os.path.join(r6, 'scripts')); _st = "ap.add_argument('--selftest')\n"
    for _n, _src in (('reads.py', "P = 'docs/reviews/campaign_20260101/plan.md'\n"), ('globs.py', "D = 'campaign_20260101'\n"), ('helper.py', 'X = 1\n'),
                     ('uses.py', 'import helper\n'), ('far.py', 'import uses\n'), ('calls.py', "C = ['python3', 'scripts/helper.py']\n"), ('other.py', "R = 'README.md'\n"),
                     ('told.py', '"""campaign_20260101 만 설명에 적는다"""\n#  campaign_20260101\ndef f():\n    """campaign_20260101"""\n')):
        with open(os.path.join(r6, 'scripts', _n), 'w', encoding='utf-8') as _f:
            _f.write(_src + ('' if _n == 'helper.py' else _st))
    _keys = [(f'scripts/{_n}.py', '--selftest') for _n in ('reads', 'globs', 'uses', 'far', 'calls', 'other', 'told')]
    _hit = lambda *c: sorted(k[0][8:-3] for k in related(r6, c, _keys))
    chk('★⑥a 바뀐 글을 이름으로 읽는 시험과 그 폴더를 훑는 시험이 걸린다', _hit('docs/reviews/campaign_20260101/plan.md') == ['globs', 'reads'], str(_hit('docs/reviews/campaign_20260101/plan.md')))
    chk('★⑥b 바뀐 모듈을 import 하거나 (여러 다리 건너도) 이름으로 부르는 시험이 걸린다', _hit('scripts/helper.py') == ['calls', 'far', 'uses'], str(_hit('scripts/helper.py')))
    chk('⑥a2 설명 글과 주석에만 적힌 이름은 읽는 것이 아니다', 'told' not in _hit('docs/reviews/campaign_20260101/plan.md'))
    chk('⑥c 흔한 이름 (README.md) 은 그 이름만으로 걸리지 않는다', _hit('docs/reviews/other_20260202/README.md') == [], str(_hit('docs/reviews/other_20260202/README.md')))
    chk('⑥d 시험 자신이 바뀌면 걸린다 · 바뀐 것이 없으면 빈 목록', _hit('scripts/other.py') == ['other'] and _hit() == [])
    #  게이트에 파일 이름으로 직접 적힌 시험 (웹앱 시험 등 · 등재표 밖) 도 본다 · 함께 돌려 실패한 것은 혼자서 한 번 더
    os.makedirs(os.path.join(r6, 'webapp')); os.makedirs(os.path.join(r6, 'docs', 'reviews'))
    _w6 = lambda rel, x: open(os.path.join(r6, rel), 'w', encoding='utf-8').write(x)
    _w6('scripts/check_all.sh', "run 'web: page' python3 webapp/test_page.py  # 메모\nrun 'web: once' python3 webapp/test_once.py\nrun 'x' python3 webapp/test_args.py --quick\nrun 'y' python3 scripts/reads.py --selftest\nrun 'long' python3 scripts/test_long.py\n")
    _w6('webapp/test_page.py', "P = 'campaign_20260101'\n"); _w6('webapp/test_args.py', "P = 'campaign_20260101'\n")
    _w6('webapp/test_once.py', "import os, sys\nP = 'campaign_20260101'\nf = __file__ + '.seen'\nif not os.path.exists(f):\n    open(f, 'w').close(); sys.exit(1)\n")
    chk('★⑥g 게이트에 직접 적힌 시험을 찾는다 (웹앱 시험만 · 인자가 붙은 줄과 오래 걸리는 scripts/test_* 는 빼고)', gate_tests(r6) == [('webapp/test_once.py', ''), ('webapp/test_page.py', '')], str(gate_tests(r6)))
    _git = lambda *a: subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@t', *a], cwd=r6, capture_output=True, text=True, check=True)
    _git('init', '-q'); _git('add', '-A'); _git('commit', '-qm', 'one')
    with open(os.path.join(r6, 'scripts', 'helper.py'), 'a', encoding='utf-8') as _f:
        _f.write('Y = 2\n')
    with open(os.path.join(r6, '새 글.md'), 'w', encoding='utf-8') as _f:
        _f.write('x\n')
    chk('★⑥e 바뀐 파일 = 고친 것 + 아직 넣지 않은 새 파일 (한글 이름도)', changed_files(r6) == ['scripts/helper.py', '새 글.md'], str(changed_files(r6)))
    _w6(INVENTORY, ''); os.makedirs(os.path.join(r6, 'docs', 'reviews', 'campaign_20260101')); _w6('docs/reviews/campaign_20260101/plan.md', 'x\n')
    with contextlib.redirect_stdout(io.StringIO()) as _o:
        _rc = run_fast(r6, workers=2, since='HEAD')
    chk('★⑥h 바뀐 글을 읽는 웹앱 시험이 돌고, 함께 돌 때만 실패한 것은 혼자서 다시 돌려 통과로 센다 (그렇게 적는다)',
        _rc == 0 and 'webapp/test_page.py' in _o.getvalue() and '혼자서 다시' in _o.getvalue(), _o.getvalue()[-300:])
    _w6('webapp/test_page.py', "P = 'campaign_20260101'\nraise SystemExit(1)\n")
    with contextlib.redirect_stdout(io.StringIO()) as _o:
        _rc = run_fast(r6, workers=2, since='HEAD')
    chk('★⑥i 혼자서도 실패하면 실패다', _rc == 1 and 'webapp/test_page.py' in _o.getvalue(), _o.getvalue()[-300:])
    _real = _repo_root()
    if os.path.exists(os.path.join(_real, INVENTORY)):
        _all = [k for k, v in load_inventory(_real).items() if v['klass'] == 'fast']
        _got = related(_real, ['docs/reviews/suyoung_3d_stage4_grid_20261224/registration_draft.md'], _all)
        chk('★⑥f 이 리포: 단계 ④ 등록 글을 바꾸면 단계 ④ 시험이 걸린다 (12-27 에 놓친 것) · 전부가 걸리지는 않는다',
            ('scripts/test_suyoung_3d_stage4.py', '--selftest') in _got and len(_got) < len(_all) // 4, f'{len(_got)}/{len(_all)}')

    _keep, _rc = (globals()['run'], globals()['run_fast']), []
    try:
        globals()['run_fast'] = lambda *a, **k: 0
        for _left in (0, 1):
            globals()['run'] = lambda *a, _left=_left, **k: (_left, None)
            _rc.append(main(['--related', 'HEAD']))
    finally:
        globals()['run'], globals()['run_fast'] = _keep
    chk('★⑥g 올리기 전의 --related 가 등재를 빠뜨린 자기검사도 잡는다 (2027-01-01 · SELF-293)', _rc == [0, 1], _rc)

    print(f'check_selftest_inventory selftest: {ok}/{ok + len(bad)} PASS')
    for b in bad:
        print('  ✗', b)
    return 1 if bad else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--root', default=None)
    ap.add_argument('--quiet', action='store_true')
    ap.add_argument('--selftest', action='store_true')
    ap.add_argument('--draft', action='store_true',
                    help='진입점을 실제로 돌려 등재 초안을 찍는다 (사람이 검토해 커밋)')
    ap.add_argument('--run-fast', action='store_true',
                    help='등재된 fast 를 전부 돌린다 (check_all·CI 가 이것을 부른다)')
    ap.add_argument('--related', nargs='?', const='HEAD', metavar='REV',
                    help='REV (기본 HEAD) 뒤로 바뀐 파일을 읽는 fast 만 돌린다 — 커밋한 뒤 올리기 전에 HEAD~1 로')
    ap.add_argument('--timeout', type=int, default=90)
    a = ap.parse_args(argv)
    if a.selftest:
        return _selftest()
    root = a.root or _repo_root()
    if a.run_fast:
        return run_fast(root)
    if a.related is not None:
        rc, (left, _) = run_fast(root, workers=4, since=a.related), run(root, verbose=False)
        if left:                                                    # 새로 만든 자기검사를 등재하지 않으면 밤 게이트의 마지막에서야 걸린다 (2027-01-01 · SELF-293)
            print('⛔ 등재를 빠뜨렸거나 낡은 자기검사가 있다 — python3 scripts/check_selftest_inventory.py 로 본다')
        return rc or left
    if a.draft:
        draft(root, a.timeout)
        return 0
    rc, _ = run(root, verbose=not a.quiet)
    print('\n' + ('✗ 분류되지 않았거나 낡은 항목이 있다' if rc else '✓ 전부 분류돼 있다'))
    return rc


if __name__ == '__main__':
    raise SystemExit(main())
