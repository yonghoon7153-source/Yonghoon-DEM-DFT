#!/usr/bin/env python3
"""B2O3 를 넣은 LPSCl1.6 에서 산소가 P 옆인 구조 (6월 · 원고의 모델) 와 B 옆인 구조를 같은 과정으로 만들어 DFT 에너지를 견준다 — gabia GPU 한 장.
(트랙 = 우리 DFT 기준선 B2O3 · 계산 쪽 결정 = 사용자 · 결정 D-2026-12-30-b2o3-oxygen-check · 카드 db/properties/b2o3_oxygen_check_estimand_2026_12_30.json)

  python3 tools/doping/b2o3_o_check.py --selftest
  … make --out DIR                          입력 폴더를 저장소에서 만든다 (한 번)      … check --inp DIR [--approved]
  … init --inp DIR --run R --pp DIR         … door --run R      … probe --run R --step 0|1|2
  … next --run R                            'UMA n' · 'DFT 잡' · 'STOP 까닭' · 'END 말' 가운데 하나
  … uma --run R --workers 3  [GPU]          … prep --run R --job J      … done --run R --job J      … left --run R
  … status --run R      … upload --run R --repo DIR      … read --inp DIR --raw DIR --json F   (저장소에서)

왜 이렇게 하나: 산소만 옮긴 구조와 6월 구조는 거친 과정이 달라 그대로 견줄 수 없다. 6월 구조는 산소를 놓는 모든 방법을 훑고 → 500 K 에서 Li 을 풀어 주고 → 부피를 맞추고 → DFT 로 이완한 것이다.
그래서 두 꼴을 다 그 과정에 넣는다. 셀은 6월 구조의 것 (V 2436.33 Å³) 하나로 두고, 부피의 몫은 압력으로 어림한다.
차례 (앞이 끝나야 다음이 열린다):
  ① 훑기    6월 구조의 산소를 S 로 되돌려 이완한 틀의 꼭짓점 (38 자리쯤 · P 의 32 · B 의 6) 에 산소 셋을 놓는 8,400 가지쯤을 UMA 단일점으로 훑고, 꼴마다 (B 에 붙은 산소 0 · 1 · 2 · 3 개) 낮은 것을 이완한다
  ② 어닐    낮은 것부터 0 → 500 K 5 ps · 500 K 50 ps · 500 → 0 K 10 ps (6월과 같은 과정) → 이완. P 꼴과 B 꼴은 다섯씩, 섞인 꼴은 하나씩
  ③ 되돌림  B 꼴에서 가장 낮은 구조에 산소를 P 쪽으로 다시 놓고, P 꼴에서 가장 낮은 구조에 B 쪽으로 다시 놓아 ① ② 를 한 번 더 (꼴마다 어닐 둘) — 시작한 쪽의 Li 배치가 유리한 것을 막는다
  ④ DFT     6월 구조 (DFT 로 이완된 그 좌표에서) 와 꼴마다 가장 낮은 것. 이완은 '지름길' 로 한다: DFT 단일점 하나 → 그 힘에 맞춰 기울인 UMA 로 바닥을 찾음 → 그 자리에서 DFT 단일점 …
            → 더 내려갈 양의 어림이 0.015 eV 아래가 될 때까지 (여덟 번까지). 적는 에너지는 늘 DFT 단일점의 것이다.
설정은 12월 B 자리 카드와 같다 (QE 7.4.1 GPU · PBE · 52/520 Ry · 같은 유사퍼텐셜 · k 3×3×1 · gaussian 0.01 Ry).

⛔ 이 도구가 못 하는 것
  · '산소는 B (P) 에 붙는다' 를 일반으로 말하지 못한다 — 6월 구조의 B 자리 둘 · S/Cl 배열 하나 · 조성 하나 위에서만 견준다. 산소가 B 에도 P 에도 안 붙은 자리는 보지 않는다 (6월 · 11월 두 번 다 크게 높았다).
  · 찾은 것 가운데 가장 낮은 것끼리의 차다. 바닥 상태라는 보장은 없다 — 되돌림에서 더 낮은 것이 나온 크기를 옆에 적는다.
  · 0 K 의 에너지 차다. 진동 · 배치의 몫과 합성의 속도는 모른다. '섞인다' 는 말은 산소 하나당의 차를 kT 와 견준 어림이다.
  · 이완의 끝은 어림 (남은 양) 으로 정한다 — QE 의 BFGS 문턱까지 간 것이 아니다. 남은 양의 어림은 UMA 의 곡률에 기댄다 (지난 DFT 이완 아홉으로 얼마나 맞는지 함께 잰다).
  · selftest 는 장난감 퍼텐셜과 가짜 pw.x 출력 위에서 돈다 — 진짜 UMA 와 GPU 의 속도 · 메모리 · 수렴은 못 본다.
"""
from __future__ import annotations

import argparse
import glob
import gzip
import heapq
import io
import itertools
import json
import os
import re
import shutil
import sys
import tempfile
import time
from collections import Counter
from contextlib import redirect_stdout
from datetime import datetime

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import metal_site as M  # noqa: E402  (읽기 · 쓰기 · 이완 · pw.x 출력 검사 · 문 앞 확인을 그대로 쓴다)

Stop, REPO = M.Stop, M.REPO
RULE = 'D-2026-12-30-b2o3-oxygen-check'
CARD = 'db/properties/b2o3_oxygen_check_estimand_2026_12_30.json'
JUNE = ('db/structures/b2o3_relaxV0.vasp', '0761e328b7113c42dfee61f6c9c03b7f10a610435b6c85226510a754f9fd6b6a')
COMP = dict(Li=58, P=8, B=2, S=41, O=3, Cl=16)
KNOWN = ('db/raw/b2o3_bo_stage9_dft_2026_11_20/relax', 'db/raw/b2o3_bo_relax2_es_2026_12_27/s9_relax2', 'db/raw/b2o3_site_dft_stage2_2026_12_22/relax_dft')      # 끝까지 간 DFT 이완 아홉 — 지름길이 맞는지 재는 자
RAW = 'db/raw/b2o3_o_check_2026_12_30'

K = ((3, 3, 1), (0, 0, 0))                                       # 12월 B 자리 카드의 P 자리 셀과 같은 모양 · 같은 격자
PP = dict(M.PP, B=('B.pbe-n-kjpaw_psl.1.0.0.UPF', '4a41b06dfc361efde113fc033a06b9103e6d09df58f6f167c44b47e5ed082135'),
          O=('O.pbe-n-kjpaw_psl.0.1.UPF', '7c4b6ed541f83d0afdf5c1d3a8c611340f073f3e2b11e95b7963bb2ee26929aa'))
MASS = dict(M.MASS, B=10.811, O=15.999)
CUT = {('P', 'S'): 2.6, ('P', 'O'): 1.9, ('B', 'S'): 2.35, ('B', 'O'): 1.75}      # 붙었다고 보는 거리 (Å)
BOND = {('P', 'S'): 2.06, ('P', 'O'): 1.55, ('B', 'S'): 1.83, ('B', 'O'): 1.37}   # 종을 바꿔 앉힐 때 두는 거리 (Å) — 6월 구조와 11월 구조의 결합 길이
SPRING = {('P', 'S'): 10.0, ('P', 'O'): 40.0, ('B', 'S'): 15.0, ('B', 'O'): 45.0}  # 이완을 시작할 때 넣는 뻣뻣함 (eV/Å²)
ANNEAL = dict(T=500.0, heat=5.0, hold=50.0, quench=10.0, dt=2.0, friction=0.02, fmax=0.05, steps=400)      # 6월의 tools/doping/b2o3_anneal.py 와 같은 값
N_SCAN = 700                                                     # 훑기 과제 하나의 가짓수 (UMA 단일점 1 분쯤)
N_RELAX = {0: 40, 1: 15, 2: 15, 3: 20}                           # ① 이완할 수 — 열쇠 = B 에 붙은 산소의 수
N_ANNEAL = {0: 5, 1: 1, 2: 1, 3: 5}                              # ② 어닐할 수 (0 에는 6월 구조가 들어 있다)
N_RELAX2, N_ANNEAL2 = {0: 30, 3: 20}, {0: 2, 3: 2}               # ③
FMAX_ROUGH, FMAX = 0.03, 0.01                                    # 이완의 문턱 — 고르기 · 견주기 (eV/Å)
SAME = 0.01                                                      # 이 안이면 같은 구조로 본다 (eV)
NEAR_J, NEAR_B, NEAR_M = 0.02, 0.15, 0.05                        # DFT 로 볼 것: 6월보다 이만큼 낮은 P 꼴 · 가장 낮은 B 꼴과 이 안인 둘째 · 두 꼴보다 이만큼 낮은 섞인 꼴
TOL, N_MAX, REACH = 0.015, 8, 0.5                                # 지름길 이완: 남은 양의 문턱 (eV) · 단일점 수의 끝 · 한 번에 원자가 갈 수 있는 거리 (Å)
CAP, CLOSE = 48.0, 0.1                                           # GPU 시간의 상한 · 닫는 데 남겨 두는 시간
TRY = dict(crash=4)                                              # 단일점 하나가 이만큼 끊기면 멈춘다 (SCF 가 안 되는 것은 WAYS 를 한 단씩 물러나며 센다)
MAX_S = 21600
LIMIT, WARM_T = 0.10, 823.0                                      # 가르는 문턱 (eV/B2O3 · 11월 카드와 같다) · '섞인다' 를 견줄 온도 (K)
KT = M.KB * WARM_T
B_GPA, EV_A3 = (21.7, 32.5), 160.21766                           # 부피의 몫을 어림할 부피 탄성률 (GPa · 우리 DFT 의 범위) · GPa → eV/Å³


# ---------------------------------------------------------------- 구조
def mic(v, cell):
    f = np.asarray(v, float) @ np.linalg.inv(cell)
    return (f - np.round(f)) @ cell


def owners(sym, pos, cell):
    """S · O 마다 붙어 있는 P · B — {음이온: (가장 가까운 중심, 그쪽으로 난 벡터, 붙은 중심의 수)} · 아무 데도 안 붙었으면 None."""
    pos, cell = np.asarray(pos, float), np.asarray(cell, float)
    c = [i for i, s in enumerate(sym) if s in ('P', 'B')]
    out = {}
    for a in [i for i, s in enumerate(sym) if s in ('S', 'O')]:
        v = mic(pos[a] - pos[c], cell)
        r = np.linalg.norm(v, axis=1)
        near = [j for j in range(len(c)) if r[j] < CUT[sym[c[j]], sym[a]]]
        j = min(near, key=lambda j: r[j] / CUT[sym[c[j]], sym[a]]) if near else None
        out[a] = None if j is None else (c[j], v[j], len(near))
    return out


def family(sym, pos, cell):
    """산소 셋이 붙은 곳 → 'P' (셋 다 P 에만) · 'B' (셋 다 B 에만) · 'M' (섞임 · 다리 · 안 붙은 것이 있음)."""
    w = owners(sym, pos, cell)
    k = Counter('0' if w[a] is None else 'X' if w[a][2] > 1 else sym[w[a][0]] for a in w if sym[a] == 'O')
    return 'P' if k == {'P': 3} else 'B' if k == {'B': 3} else 'M'


def corners(sym, pos, cell):
    """산소를 놓을 수 있는 꼭짓점 — P 나 B 에 붙은 S · O 의 번호 → [(번호, 중심의 원소)] (번호 차례)."""
    w = owners(sym, pos, cell)
    return [(a, sym[w[a][0]]) for a in sorted(w) if w[a] is not None]


def placements(sym, pos, cell, kinds):
    """산소 셋을 꼭짓점에 놓는 방법 — B 쪽에 놓는 수가 kinds 에 있는 것만 · 늘 같은 차례."""
    c = corners(sym, pos, cell)
    b = {a for a, e in c if e == 'B'}
    return [t for t in itertools.combinations([a for a, _ in c], 3) if len(b & set(t)) in kinds]


def place(sym, pos, cell, t):
    """산소를 꼭짓점 t 에, 나머지 꼭짓점과 옛 산소 자리에는 S 를 — 종이 바뀐 꼭짓점만 결합 길이를 새 종에 맞춘다. t = () 면 산소가 없는 (모두 S 인) 틀이다."""
    w = owners(sym, pos, cell)
    s, x = list(sym), np.array(pos, float)
    for a in w:
        new = 'O' if a in t else 'S'
        if new == s[a]:
            continue
        s[a] = new
        if w[a] is not None:
            c, v, _ = w[a]
            x[a] = x[c] + v / np.linalg.norm(v) * BOND[sym[c], new]
    return s, x


def june(root=REPO):
    from ase.io import read
    p = os.path.join(root, JUNE[0])
    if M.sha_file(p) != JUNE[1]:
        raise Stop('6월 구조 파일이 도구가 아는 것과 다르다')
    a = read(p)
    d = dict(sym=a.get_chemical_symbols(), pos=np.round(a.get_positions(), 8).tolist(), cell=np.round(a.cell.array, 8).tolist(), src=JUNE[0], sha256=JUNE[1])
    if Counter(d['sym']) != COMP or family(d['sym'], d['pos'], d['cell']) != 'P' or len(corners(d['sym'], d['pos'], d['cell'])) != 38:
        raise Stop('6월 구조의 조성이나 꼴이 도구가 아는 것과 다르다')
    return d


def known(root=REPO):
    """끝까지 간 DFT 이완 아홉 → 처음 구조 · 첫 힘 · 내려간 양 · 끝 구조 (지름길의 어림과 견줄 자)."""
    out = []
    for f in sorted(x for d in KNOWN for x in glob.glob(os.path.join(root, d, '**', 'scf.out*'), recursive=True)):
        t = (gzip.open if f.endswith('.gz') else open)(f, 'rt', errors='replace').read()
        i = open(os.path.join(os.path.dirname(f), 'scf.in'), encoding='utf-8').read()
        n = int(re.search(r'nat\s*=\s*(\d+)', i).group(1))
        cell = np.array([[float(v) for v in ln.split()] for ln in i.split('CELL_PARAMETERS')[1].split('\n')[1:4]])
        L = [ln.split() for ln in i.split('ATOMIC_POSITIONS')[1].split('\n')[1:1 + n]]
        x0 = np.array([[float(v) for v in r[1:4]] for r in L]) @ cell
        E = [float(v) * M.RY_EV for v in re.findall(r'^!\s+total energy\s+=\s+(-?\d+\.\d+)', t, re.M)]
        F = np.array([[float(v) for v in r] for r in re.findall(r'atom\s+\d+ type\s+\d+\s+force =\s+(\S+)\s+(\S+)\s+(\S+)', t.split('Forces acting on atoms')[1])[:n]]) * M.RY_EV / M.BOHR_A
        q = t.split('ATOMIC_POSITIONS')[-1].split('\n')
        x1 = np.array([[float(v) for v in ln.split()[1:4]] for ln in q[1:1 + n]])
        x1 = x1 @ cell if 'crystal' in q[0] else x1
        if len(E) < 30 or F.shape != (n, 3) or x1.shape != (n, 3) or 'bfgs converged' not in t:
            raise Stop(f'{f} 를 끝난 이완으로 읽지 못했다')
        out.append(dict(name=os.path.basename(os.path.dirname(f)), sym=[r[0] for r in L], cell=np.round(cell, 8).tolist(), pos=np.round(x0, 6).tolist(), F=np.round(F, 6).tolist(), drop=round(E[0] - E[-1], 6), end=np.round(x1, 6).tolist()))
    if len(out) != 9:
        raise Stop(f'끝난 이완이 아홉이 아니라 {len(out)} 개다')
    return out


# ---------------------------------------------------------------- 이완 · 어닐 · 지름길
def stiff(at):
    """이완을 시작할 때 넣는 헤시안의 어림 — 원자마다의 용수철 (Li 2.5 · 그 밖 4) + P · B 와 그 이웃을 잇는 용수철. 문턱은 같고 걸음 수만 준다."""
    sym, x, cell = at.get_chemical_symbols(), at.get_positions(), at.cell.array
    H = np.diag(np.repeat([2.5 if s == 'Li' else 4.0 for s in sym], 3))
    for a, w in owners(sym, x, cell).items():
        if w is None:
            continue
        c, v, _ = w
        k = np.eye(3) + (SPRING[sym[c], sym[a]] - 1.0) * np.outer(v, v) / (v @ v)
        for i, j, s in ((a, a, 1), (c, c, 1), (a, c, -1), (c, a, -1)):
            H[3 * i:3 * i + 3, 3 * j:3 * j + 3] += s * k
    return H


def optimize(at, fmax, steps=1500, maxstep=0.2, extra=None, reach=None):
    """이온만 이완 (셀 고정) → (걸음 수, 남은 최대 힘, 갈 수 있는 거리에 닿았나). extra = 헤시안에 더할 것 · reach = 처음 자리에서 원자가 갈 수 있는 거리."""
    from ase.optimize import BFGS
    x0, n = at.get_positions(), 0
    for ms in (maxstep, maxstep / 4):
        o = BFGS(at, logfile=None, maxstep=ms)
        H = stiff(at) if extra is None else stiff(at) + extra
        w, U = np.linalg.eigh((H + H.T) / 2)
        o.H0 = (U * np.maximum(w, 0.5)) @ U.T
        for _ in o.irun(fmax=fmax, steps=steps):
            if reach is not None and np.linalg.norm(at.get_positions() - x0, axis=1).max() > reach:
                return n + int(o.get_number_of_steps()), float(np.linalg.norm(at.get_forces(), axis=1).max()), True
        n += int(o.get_number_of_steps())
        fm = float(np.linalg.norm(at.get_forces(), axis=1).max())
        if fm < fmax * 1.0001:
            break
    return n, fm, False


def anneal(at, seed, A=None):
    """6월의 도구와 같은 어닐 — 0 → T (heat) · T (hold) · T → 0 (quench) · FIRE 0.05. 셀은 그대로. 에너지를 찍는 줄은 버린다 (화면에 값을 안 낸다)."""
    from ase import units
    from ase.md.langevin import Langevin
    from ase.md.velocitydistribution import MaxwellBoltzmannDistribution
    from ase.optimize import FIRE
    from b2o3_anneal import ramp
    A = A or ANNEAL
    r = np.random.RandomState(seed)
    MaxwellBoltzmannDistribution(at, temperature_K=A['T'] * 0.5, rng=r)
    dyn = Langevin(at, A['dt'] * units.fs, temperature_K=A['T'], friction=A['friction'] / units.fs, rng=r)
    with redirect_stdout(io.StringIO()):
        ramp(dyn, at, 0.0, A['T'], A['heat'], A['dt'], None, 'heat')
        ramp(dyn, at, A['T'], A['T'], A['hold'], A['dt'], None, 'anneal')
        ramp(dyn, at, A['T'], 0.0, A['quench'], A['dt'], None, 'quench')
        FIRE(at, logfile=None).run(fmax=A['fmax'], steps=A['steps'])


def tilted(calc, x0, q, B):
    """UMA 에 일차 · 이차 항을 더한 것: V(x) = U(x) + q·(x − x0) + ½ (x − x0)·B·(x − x0)."""
    from ase.calculators.calculator import Calculator, all_changes

    class _T(Calculator):
        implemented_properties = ['energy', 'forces']

        def calculate(self, atoms=None, properties=('energy',), system_changes=all_changes):
            super().calculate(atoms, properties, system_changes)
            a = atoms.copy()
            a.calc = calc
            d = (atoms.get_positions() - x0).ravel()
            g = q + B @ d
            self.results = dict(energy=float(a.get_potential_energy()) + float(d @ q) + 0.5 * float(d @ (B @ d)), forces=a.get_forces() - g.reshape(-1, 3))
    return _T()


def shortcut(calc, sym, cell, data, tol=None, reach=None):
    """DFT 단일점들 (좌표 · 에너지 · 힘) 에 맞춘 UMA 로 다음 자리를 찾는다 → dict(pos, pred = 더 내려갈 양의 어림 (eV), base, state).
    가장 낮은 단일점에서 힘이 DFT 와 같도록 기울이고, 다른 단일점들과의 힘의 차에서 곡률의 차를 배운다 (SR1). state: done (남은 양이 문턱 아래) · step (다음 단일점) · edge (갈 수 있는 거리에 닿아 멈춤)."""
    tol, reach = TOL if tol is None else tol, REACH if reach is None else reach
    E = [d['E'] for d in data]
    b = int(np.argmin(E))
    X = [np.asarray(d['pos'], float) for d in data]
    at = M.atoms(sym, X[b], cell)
    at.calc = calc
    q = []
    for x, d in zip(X, data):
        at.set_positions(x)
        q.append((at.get_forces() - np.asarray(d['F'], float)).ravel())            # 기울기의 차 (DFT − UMA)
    B = np.zeros((3 * len(sym),) * 2)
    for i in sorted((i for i in range(len(data)) if i != b), key=lambda i: -np.linalg.norm(X[i] - X[b])):
        d = (X[i] - X[b]).ravel()
        r = q[i] - q[b] - B @ d
        c = float(r @ d)
        if abs(c) > 1e-8 * np.linalg.norm(r) * np.linalg.norm(d):
            B += np.outer(r, r) / c
    if b != len(data) - 1:                                       # 마지막 걸음이 더 높은 데로 갔다 — 그 반만 가 본다
        reach = min(reach, 0.5 * float(np.linalg.norm(X[-1] - X[b], axis=1).max()))
    at = M.atoms(sym, X[b], cell)
    at.calc = tilted(calc, X[b], q[b], B)
    e0 = float(at.get_potential_energy())
    n, fm, edge = optimize(at, FMAX, extra=B, reach=reach)
    pred = e0 - float(at.get_potential_energy())
    return dict(pos=np.round(at.get_positions(), 8).tolist(), pred=float(pred), base=b, steps=n, fmax=fm, move=float(np.linalg.norm(at.get_positions() - X[b], axis=1).max()),
                state='edge' if edge else 'done' if pred < tol else 'step')


# ---------------------------------------------------------------- 실행 폴더의 기록
class Run:
    def __init__(self, uma, dft, inp, cost, bad=()):
        self.uma, self.dft, self.inp, self.cost, self.bad = uma, dft, inp, cost, list(bad)
        self.allow = set(inp['rules'].get('allow', []))

    def ok(self, pre):
        """이름이 pre 로 시작하고 끝까지 간 구조들 — 낮은 것부터."""
        return sorted((r for t, r in self.uma.items() if t.startswith(pre) and r['state'] == 'ok'), key=lambda r: (r['E'], r['task']))

    def sps(self, T):
        """대상 T 의 단일점들 — 차례대로."""
        out = []
        while f'{T}/{len(out)}' in self.dft:
            out.append(self.dft[f'{T}/{len(out)}'])
        return out

    def hours(self):
        return sum(self.cost.values())


def distinct(rs, n, skip=()):
    """에너지가 SAME 안이면 같은 구조로 보고 낮은 것부터 n 개 (skip 과 같은 것도 뺀다)."""
    out, seen = [], [r['E'] for r in skip]
    for r in rs:
        if all(abs(r['E'] - e) >= SAME for e in seen):
            out.append(r)
            seen.append(r['E'])
        if len(out) == n:
            break
    return out


FAM = {0: 'P', 1: 'M', 2: 'M', 3: 'B'}


def lists(run, name, host, kinds):
    """훑기 과제의 목록과 (다 끝났으면) 꼴마다 낮은 차례."""
    n = len(placements(host['sym'], host['pos'], run.inp['june']['cell'], kinds))
    t = [f'{name}/{i}' for i in range(-(-n // N_SCAN))]
    if any(x not in run.uma for x in t):
        return t, None
    best = {k: sorted((e, i) for x in t for e, i in run.uma[x]['low'].get(str(k), [])) for k in kinds}
    return t, best


def rounds(run):
    """지금 열려 있는 UMA 과제 (①–③) → (단계, [이름]) · 다 끝났으면 None."""
    U = run.uma

    def miss(t):
        return [x for x in t if x not in U]
    t = miss(['j'] + [f'c/{i}' for i in range(len(run.inp['known']))])
    if 'j' in t:
        return '1', t[:1] + t[1:]
    j = U['j']
    if 'h1' not in U:
        return '1', t + ['h1']
    s, best = lists(run, 's1', U['h1'], (0, 1, 2, 3))
    if miss(s) or t:
        return '1', t + miss(s)
    r = [f'r1/{k}.{n}' for k in best for n in range(min(N_RELAX[k], len(best[k])))]
    if miss(r):
        return '1', miss(r)
    a = ['a1/j'] + [f'a1/{x["task"][3:]}' for k in N_ANNEAL for x in distinct([y for y in run.ok(f'r1/{k}.') if y['fam'] == FAM[k]], N_ANNEAL[k] - (k == 0), [j] if k == 0 else [])]
    if miss(a):
        return '2', miss(a)
    if low(run, 'B') is None or low(run, 'P') is None:
        return '3', []
    if miss(['h2', 'h3']):
        return '3', miss(['h2', 'h3'])
    s2, b2 = lists(run, 's2', U['h2'], (0,))
    s3, b3 = lists(run, 's3', U['h3'], (3,))
    if miss(s2 + s3):
        return '3', miss(s2 + s3)
    r = [f'r2/{k}.{n}' for k, b in ((0, b2), (3, b3)) for n in range(min(N_RELAX2[k], len(b[k])))]
    if miss(r):
        return '3', miss(r)
    a = [f'a2/{x["task"][3:]}' for k in N_ANNEAL2 for x in distinct([y for y in run.ok(f'r2/{k}.') if y['fam'] == FAM[k]], N_ANNEAL2[k])]
    if miss(a):
        return '3', miss(a)
    return None


def low(run, fam, pre='a1/', n=1):
    """어닐을 마친 것 가운데 그 꼴에서 낮은 것 — 하나 (없으면 None) 또는 서로 다른 n 개."""
    r = distinct([x for x in run.ok(pre) if x['fam'] == fam], n)
    return (r[0] if r else None) if n == 1 else r


def targets(run):
    """DFT 로 볼 구조 — [(이름, 시작 구조의 기록)] · 차례대로. J = 6월 구조 (DFT 로 이완된 좌표) · B1 B2 · P1 · M1."""
    al = lambda f, n=1: distinct([x for x in run.ok('a') if x['fam'] == f], n)
    ej = run.uma['j']['E']
    p, b, m = al('P'), al('B', 2), al('M')
    T = [('J', None)] + ([('B1', b[0])] if b else [])
    if p and p[0]['E'] < ej - NEAR_J:
        T.append(('P1', p[0]))
    if len(b) > 1 and b[1]['E'] < b[0]['E'] + NEAR_B:
        T.append(('B2', b[1]))
    ep = min([ej] + [x['E'] for x in p])
    if m and m[0]['E'] < min([ep] + [x['E'] for x in b]) - NEAR_M:
        T.append(('M1', m[0]))
    return T


def geometry(run, T, n):
    """대상 T 의 n 번째 단일점의 (원자 이름, 좌표)."""
    if n:
        g = run.uma[f'g/{T}.{n - 1}']
        return g['sym'], g['pos']
    r = dict(targets(run))[T]
    r = run.inp['june'] if r is None else r
    return r['sym'], r['pos']


def next_step(run):
    """→ (UMA · DFT · STOP · END, 과제들 · 잡 · 까닭, 단계)"""
    w = rounds(run)
    st = w[0] if w else '4'
    if run.hours() >= CAP - CLOSE and 'cap' not in run.allow:
        return 'STOP', f'GPU 시간이 상한 {CAP:g} 시간에 닿았다', st
    if w:
        if not w[1]:
            return 'STOP', '어닐 뒤에 산소 셋이 다 B (또는 P) 에 붙어 있는 구조가 없다', st
        return 'UMA', w[1], st
    for T, _ in targets(run):
        s = run.sps(T)
        n = len(s)
        if n:
            g = run.uma.get(f'g/{T}.{n - 1}')
            if g is None:
                return 'UMA', [f'g/{T}.{n - 1}'], st
            if g['state'] == 'done' or n >= N_MAX:
                continue
        j = f'{T}/{n}'
        why = tries(run, j)[1]
        return ('STOP', why, st) if why else ('DFT', j, st)
    return 'END', f'다 끝났다 — 대상 {len(targets(run))} 개 · DFT 단일점 {len(run.dft)} 번', st


def tries(run, job, has=False):
    """이 단일점을 어떤 길로 푸나 → (WAYS 의 이름, 그만둘 까닭 또는 ''). has = 이어받을 전하가 있나 (없으면 앞데우기부터). SCF 가 안 되면 한 단씩 물러나고, 빠른 길 (next) 이 한 번이라도 안 됐으면 다른 단일점에서도 안 쓴다."""
    b = [x for x in run.bad if x['job'] == job]
    no, n = {x['way'] for x in b if x['kind'] == 'scf'}, sum(x['kind'] == 'crash' for x in b)
    if n >= TRY['crash']:
        return '', f'{job}: pw.x 가 {n} 번 끊겼다'
    if any(x['way'] == 'next' and x['kind'] == 'scf' for x in run.bad):
        no.add('next')
    way = next((w for w in (('next', 'nextl') if has else ('warm',)) + ('first', 'soft') if w not in no), '')
    return way, '' if way and not {'first', 'soft'} <= no else f'{job}: 섞는 법을 바꿔도 SCF 가 수렴하지 않는다'


# ---------------------------------------------------------------- UMA 과제 하나
def job_of(run, t):
    """과제 이름 → 일꾼에게 줄 것 (작은 사전 하나로 다 준다)."""
    I = run.inp
    J, cell = I['june'], I['june']['cell']
    a, _, b = t.partition('/')
    d = dict(task=t, cell=cell)
    if a == 'j':
        return dict(d, do='relax', sym=J['sym'], pos=J['pos'], fmax=FMAX)
    if a == 'c':
        k = I['known'][int(b)]
        return dict(d, do='known', sym=k['sym'], cell=k['cell'], data=[dict(pos=k['pos'], E=0.0, F=k['F'])], end=k['end'], name=k['name'])
    if a == 'g':
        T = b.rpartition('.')[0]
        s = run.sps(T)
        return dict(d, do='short', sym=s[0]['sym'], data=[dict(pos=x['pos'], E=x['E'], F=x['F']) for x in s])
    if a[0] == 'h':                                              # 산소를 모두 S 로 되돌린 틀 — 여기에 산소를 놓아야 옛 산소 자리만 좁은 것이 순위를 흔들지 않는다
        h = run.uma['j'] if a == 'h1' else low(run, dict(h2='B', h3='P')[a])
        s, x = place(h['sym'], h['pos'], cell, ())
        return dict(d, do='relax', sym=s, pos=x.tolist(), fmax=FMAX_ROUGH)
    host = run.uma[{'s1': 'h1', 'r1': 'h1', 's2': 'h2', 's3': 'h3'}.get(a) or ('h2' if b[0] == '0' else 'h3')] if a[0] in 'sr' else None
    if a[0] == 's':
        return dict(d, do='scan', sym=host['sym'], pos=host['pos'], kinds={'s1': (0, 1, 2, 3), 's2': (0,), 's3': (3,)}[a], part=int(b), keep={'s1': N_RELAX, 's2': N_RELAX2, 's3': N_RELAX2}[a])
    if a[0] == 'r':
        k, n = (int(x) for x in b.split('.'))
        name, kinds = ('s1', (0, 1, 2, 3)) if a == 'r1' else ('s2', (0,)) if k == 0 else ('s3', (3,))
        i = lists(run, name, host, kinds)[1][k][n][1]
        s, x = place(host['sym'], host['pos'], cell, placements(host['sym'], host['pos'], cell, kinds)[i])
        return dict(d, do='relax', sym=s, pos=x.tolist(), fmax=FMAX_ROUGH)
    src = run.uma['j'] if b == 'j' else run.uma[f'r{a[1]}/{b}']
    return dict(d, do='anneal', sym=src['sym'], pos=src['pos'], fmax=FMAX, seed=M.seed_of('b2o3_o_check ' + t))


def uma_work(J, calc):
    """과제 하나 → 기록. state: ok · unconverged (이완이 문턱에 못 닿음) · overlap (원자가 겹쳤다) — 뒤의 둘은 고르기에서 빠진다."""
    t0 = time.time()
    r = dict(task=J['task'], state='ok', steps=0)
    if J['do'] == 'scan':
        P = placements(J['sym'], J['pos'], J['cell'], J['kinds'])
        c = dict(corners(J['sym'], J['pos'], J['cell']))
        best = {k: [] for k in J['kinds']}
        lo = J['part'] * N_SCAN
        for i in range(lo, min(lo + N_SCAN, len(P))):
            s, x = place(J['sym'], J['pos'], J['cell'], P[i])
            at = M.atoms(s, x, J['cell'])
            at.calc = calc
            e, k = float(at.get_potential_energy()), sum(c[a] == 'B' for a in P[i])
            heapq.heappush(best[k], (-e, -i))
            if len(best[k]) > J['keep'][k]:
                heapq.heappop(best[k])
            r['steps'] += 1
        r['low'] = {str(k): sorted((round(-e, 5), -i) for e, i in v) for k, v in best.items()}
        return dict(r, wall_s=round(time.time() - t0, 1))
    if J['do'] in ('short', 'known'):
        g = shortcut(calc, J['sym'], J['cell'], J['data'], reach=9.0 if J['do'] == 'known' else None)
        r.update(steps=g['steps'], pred=round(g['pred'], 6), move=round(g['move'], 3), fmax=round(g['fmax'], 4))
        if J['do'] == 'known':
            rms = lambda x: round(float(np.sqrt((np.linalg.norm(mic(np.asarray(x) - np.asarray(J['end']), np.asarray(J['cell'], float)), axis=1) ** 2).mean())), 4)
            r.update(name=J['name'], rms0=rms(J['data'][0]['pos']), rms1=rms(g['pos']))
        else:
            r.update(state=g['state'], base=g['base'], sym=J['sym'], pos=g['pos'])
        return dict(r, wall_s=round(time.time() - t0, 1))
    at = M.atoms(J['sym'], J['pos'], J['cell'])
    at.calc = calc
    if J['do'] == 'anneal':
        anneal(at, J['seed'])
    n, fm, _ = optimize(at, J['fmax'])
    x = np.round(at.get_positions(), 6)
    st = 'overlap' if M.closest(at) < 1.2 else 'ok' if fm < J['fmax'] * 1.0001 else 'unconverged'
    r.update(state=st, steps=n, fmax=round(fm, 4), E=round(float(at.get_potential_energy()), 6), sym=J['sym'], pos=x.tolist(), fam=family(J['sym'], x, J['cell']))
    return dict(r, wall_s=round(time.time() - t0, 1))


# ---------------------------------------------------------------- 입력 폴더 · 원장
def ledger_ok(root=REPO):
    L = {x['id']: x for x in M.read_json(os.path.join(root, 'db/governance/decisions.json'))['decisions']}
    d = L.get(RULE)
    if not d or d.get('status') != 'active' or d.get('decision_state') != 'active':
        return False, f'{RULE} 가 active 가 아니다'
    if not os.path.exists(os.path.join(root, CARD)) or d.get('card_sha256') != M.sha_file(os.path.join(root, CARD)):
        return False, '카드의 지문이 원장에 적힌 것과 다르다'
    if d.get('machine') != machine():
        return False, '원장의 수가 도구의 수와 다르다'
    return True, f"{RULE} · active · 카드 {d['card_sha256'][:12]}…"


def machine():
    """결과 전에 정한 수 — 원장의 machine 칸이 이것과 같아야 시작한다."""
    return dict(cap_gpu_h=CAP, on_exceed='stop_and_ask', limit_eV=LIMIT, warm_K=WARM_T, anneal_ps=[ANNEAL['heat'], ANNEAL['hold'], ANNEAL['quench']], anneal_K=ANNEAL['T'], n_anneal=[N_ANNEAL[0], N_ANNEAL[3]], n_anneal_back=[N_ANNEAL2[0], N_ANNEAL2[3]],
                left_eV=TOL, max_single_points=N_MAX, k=list(K[0]))


def make(out, root=REPO):
    if os.path.exists(out):
        raise Stop(f'{out} 가 이미 있다')
    os.makedirs(out)
    M.write_json(os.path.join(out, 'june.json'), june(root))
    with open(os.path.join(out, 'known.json'), 'w', encoding='utf-8') as fh:
        json.dump(known(root), fh, ensure_ascii=False, separators=(',', ':'))
        fh.write('\n')
    M.write_json(os.path.join(out, 'door.json'), M.door_of(root))
    M.write_json(os.path.join(out, 'rules.json'), dict(allow=[], decision=RULE, card=CARD))
    M.write_sums(out)


def load_inp(d):
    M.check_sums(d)
    return {k: M.read_json(os.path.join(d, k + '.json')) for k in ('june', 'known', 'door', 'rules')}


def check(inp, root=REPO):
    with tempfile.TemporaryDirectory() as t:
        make(os.path.join(t, 'x'), root)
        a, b = (open(os.path.join(d, 'SHA256SUMS')).read() for d in (inp, os.path.join(t, 'x')))
    if a != b:
        raise Stop('다시 만든 입력과 다르다')


def load_run(R, inp=None):
    inp = inp or load_inp(os.path.join(R, 'inp'))
    cost = Counter()
    for c in M.jsonl(os.path.join(R, 'cost.jsonl')):
        cost[c['stage']] += c['s'] / 3600
    got = {}
    for f, key in (('uma.jsonl', 'task'), ('dft.jsonl', 'job')):
        got[f] = {}
        for r in M.jsonl(os.path.join(R, f)):
            if r[key] in got[f]:
                raise Stop(f'{r[key]} 의 기록이 둘이다')
            got[f][r[key]] = r
    return Run(got['uma.jsonl'], got['dft.jsonl'], inp, cost, M.jsonl(os.path.join(R, 'bad.jsonl')))


# ---------------------------------------------------------------- gabia
def init(inp, R, pp_dir):
    """실행 폴더 — 입력 사본 · 유사퍼텐셜 여섯 (12월 B 자리 카드의 파일 그대로)."""
    import hashlib
    load_inp(inp)
    if os.path.exists(os.path.join(R, 'run.json')):
        old, new = (M.check_sums(d) for d in (os.path.join(R, 'inp'), inp))
        if {k: v for k, v in old.items() if k != 'rules.json'} != {k: v for k, v in new.items() if k != 'rules.json'}:
            raise Stop('실행 폴더가 다른 입력으로 만들어졌다')
        J, tool = M.read_json(os.path.join(R, 'run.json')), M.sha_file(os.path.abspath(__file__))
        if J['tool'] != tool and 'tool:' + tool[:8] not in M.read_json(os.path.join(inp, 'rules.json')).get('allow', []):
            raise Stop(f'이 폴더는 다른 판의 도구로 돌던 것이다 — 바뀐 도구 ({tool[:8]}) 로 이어도 되는지 먼저 정한다')
        if old != new:
            for f in ('rules.json', 'SHA256SUMS'):
                shutil.copyfile(os.path.join(inp, f), os.path.join(R, 'inp', f + '.new'))
            for f in ('rules.json', 'SHA256SUMS'):
                os.replace(os.path.join(R, 'inp', f + '.new'), os.path.join(R, 'inp', f))
        for e, x in J['pp'].items():
            if M.sha_file(os.path.join(R, 'pseudo', x['file'])) != x['sha256']:
                raise Stop(f'{e} 의 유사퍼텐셜이 바뀌었다')
        return '있던 폴더에서 이어서 한다'
    if os.path.exists(R):
        raise Stop(f'{R} 가 이미 있는데 우리 기록이 없다')
    t = R + '.making'
    shutil.rmtree(t, ignore_errors=True)
    os.makedirs(os.path.join(t, 'pseudo'))
    pp = {}
    for e in COMP:
        f, s = PP[e]
        p = os.path.join(pp_dir, f)
        if not os.path.exists(p) or M.sha_file(p) != s:
            raise Stop(f'{e} 의 유사퍼텐셜 {f} 가 없거나 12월에 쓴 파일과 다르다')
        shutil.copyfile(p, os.path.join(t, 'pseudo', f))
        pp[e] = dict(file=f, sha256=s, md5=hashlib.md5(open(p, 'rb').read()).hexdigest(), z=M.zval(p))
    n = sum(round(pp[e]['z']) * c for e, c in COMP.items())
    if n % 2:
        raise Stop(f'전자 수가 홀수다 ({n})')
    shutil.copytree(inp, os.path.join(t, 'inp'))
    M.write_json(os.path.join(t, 'run.json'), dict(schema='b2o3_o_check/v1', decision=RULE, pp=pp, n_el=n, tool=M.sha_file(os.path.abspath(__file__)), made=datetime.now().astimezone().isoformat(timespec='seconds')))
    os.replace(t, R)
    return '새 폴더를 만들었다'


def upf_rho(path):
    """유사퍼텐셜 파일의 원자 전하 → (r, 적분 무게를 곱한 4πr²ρ) — 10 bohr 까지 · 심프슨 (pw.x 와 같은 셈)."""
    t = open(path, encoding='utf-8', errors='replace').read()
    r, w, f = (np.array(re.search(rf'<{x}(?:\s[^>]*)?>(.*?)</{x}>', t, re.S).group(1).split(), float) for x in ('PP_R', 'PP_RAB', 'PP_RHOATOM'))
    n = min(int(np.searchsorted(r, 10.0)) + 1, len(r))
    n -= 1 - n % 2
    s = np.ones(n)
    s[1:-1:2], s[2:-1:2] = 4, 2
    return r[:n], f[:n] * w[:n] * s / 3


def atoms_rho(mill, b, vol, sym, frac, files):
    """원자 전하를 그 자리에 놓아 더한 것의 푸리에 계수 — Σ_a ρ_a(|G|) e^(−iG·τ) / Ω (e/bohr³)."""
    g = np.linalg.norm(mill @ b, axis=1)
    q = np.linspace(0, g.max(), max(2, int(g.max() / 0.002)))
    lo, hi, out = mill.min(0), mill.max(0), np.zeros(len(mill), complex)
    for e in dict.fromkeys(sym):
        r, w = upf_rho(files[e])
        h = np.concatenate([np.sinc(np.outer(c, r) / np.pi) @ w for c in np.array_split(q, 1 + len(q) // 500)])
        s = np.zeros(len(mill), complex)
        for f in np.asarray(frac, float)[[i for i, x in enumerate(sym) if x == e]]:
            p = [np.exp(-2j * np.pi * f[k] * np.arange(lo[k], hi[k] + 1)) for k in range(3)]
            s += p[0][mill[:, 0] - lo[0]] * p[1][mill[:, 1] - lo[1]] * p[2][mill[:, 2] - lo[2]]
        out += s * np.interp(g, q, h) / vol
    return out


def read_rho(path, cell, n_el):
    """pw.x 가 쓴 전하 (charge-density.dat) → (기록 넷, 밀러 지수, 역격자, 부피, 계수). 아는 꼴이 아니면 ValueError."""
    raw, rec, i = open(path, 'rb').read(), [], 0
    while i < len(raw):
        n = int.from_bytes(raw[i:i + 4], 'little', signed=True)
        if n < 0 or len(rec) > 4 or raw[i + 4 + n:i + 8 + n] != raw[i:i + 4]:
            raise ValueError('기록의 길이')
        rec.append(raw[i + 4:i + 4 + n])
        i += n + 8
    if [len(x) for x in rec[:2]] != [12, 72] or len(rec) != 4:
        raise ValueError('기록의 수')
    _, ng, ns = np.frombuffer(rec[0], '<i4')
    if ns != 1 or len(rec[2]) != 12 * ng or len(rec[3]) != 16 * ng:
        raise ValueError('파수의 수')
    b, mill, rho = np.frombuffer(rec[1], '<f8').reshape(3, 3), np.frombuffer(rec[2], '<i4').reshape(-1, 3), np.frombuffer(rec[3], '<c16')
    a = np.asarray(cell, float) / M.BOHR_A
    if np.abs(b @ a.T - 2 * np.pi * np.eye(3)).max() > 1e-3:
        raise ValueError('역격자')
    vol, q0 = float(abs(np.linalg.det(a))), rho[(mill == 0).all(axis=1)]
    if len(q0) != 1 or abs(q0[0] * vol - n_el) > 1e-3 * n_el:
        raise ValueError('전자 수')
    return rec, mill, b, vol, rho


def carry(path, sym, cell, x0, x1, files, n_el):
    """앞 단일점의 전하를 새 좌표로 옮긴다: ρ − Σρ_원자(x0) + Σρ_원자(x1). pw.x 가 이완의 걸음 사이에 하는 셈 (pot_extrapolation = 'atomic') 과 같다 — 안 옮기면 원자의 안쪽 전자가 옛 자리에 남아
    긴 셀에서 큰 전기장이 생긴다 (12-30 에 진짜 pw.x 로 쟀다: 첫 SCF 오차 235 → 0.08 Ry). 좌표는 입력에 적은 것 (Å) 그대로."""
    rec, mill, b, vol, rho = read_rho(path, cell, n_el)
    inv = np.linalg.inv(np.asarray(cell, float))
    new = rho + atoms_rho(mill, b, vol, sym, np.asarray(x1, float) @ inv, files) - atoms_rho(mill, b, vol, sym, np.asarray(x0, float) @ inv, files)
    with open(path + '.new', 'wb') as fh:
        for x in rec[:3] + [new.astype('<c16').tobytes()]:
            fh.write(len(x).to_bytes(4, 'little') + x + len(x).to_bytes(4, 'little'))
    os.replace(path + '.new', path)


def qe_in(sym, pos, cell, pp, way, k=K):
    """pw.x 입력 — 단일점 하나 (힘 · 응력까지). way = WAYS 의 이름."""
    mode, beta, most, file = WAYS[way]
    el = list(dict.fromkeys(sym))
    L = ['&CONTROL', "  calculation = 'scf'", "  prefix = 'x'", "  outdir = './tmp'", f"  pseudo_dir = '{M.PDIR}'", '  tstress = .true.', '  tprnfor = .true.', "  disk_io = 'low'", f'  max_seconds = {MAX_S}', '/',
         '&SYSTEM', '  ibrav = 0', f'  nat = {len(sym)}', f'  ntyp = {len(el)}', f"  ecutwfc = {M.DFT['ecutwfc']}", f"  ecutrho = {M.DFT['ecutrho']}", "  occupations = 'smearing'", "  smearing = 'gaussian'",
         f"  degauss = {M.DFT['degauss']}", '  nspin = 1', '  nosym = .true.', '/', '&ELECTRONS', f"  conv_thr = {M.DFT['conv_thr']:.1e}", f"  mixing_mode = '{mode}'", f'  mixing_beta = {beta}', f'  electron_maxstep = {most}']
    L += ["  startingpot = 'file'", "  startingwfc = 'file'"] if file else []
    L += ['/', 'ATOMIC_SPECIES'] + [f'  {e} {MASS[e]:.4f} {pp[e]}' for e in el]
    L += ['CELL_PARAMETERS angstrom'] + ['  ' + ' '.join(f'{x:.10f}' for x in v) for v in np.asarray(cell, float)]
    L += ['ATOMIC_POSITIONS angstrom'] + [f'  {e} ' + ' '.join(f'{x:.8f}' for x in p) for e, p in zip(sym, np.asarray(pos, float))]
    return '\n'.join(L + ['K_POINTS automatic', '  ' + ' '.join(str(x) for x in (*k[0], *k[1]))]) + '\n'


# 이름 = (섞기, 세기, SCF 반복의 끝, 앞의 전하에서 시작하나)
WAYS = dict(warm=('local-TF', 0.2, 15, False),                   # 원자 전하에서 열다섯 번만 — 12월의 첫 SCF 93 – 106 번 가운데 거친 앞부분은 8 – 12 번이고 나머지는 느린 꼬리였다. 덜 풀린 채 끊는 것이 정해 둔 일이다 (pw.x 는 끊기면 섞은 전하를 남긴다)
            next=('plain', 0.3, 60, True),                       # 이어받은 전하에서 — 긴 셀에서도 이완 걸음 하나가 열두 번에 끝난다 (12-30 에 진짜 pw.x 로 쟀다). 안 되면 물러난다
            nextl=('local-TF', 0.2, 200, True),                  # 이어받은 전하에서 · 12월의 섞기
            first=('local-TF', 0.2, 200, False),                 # 원자 전하에서 끝까지 · 12월에 이 셀에서 되던 것 (백 번 안팎)
            soft=('local-TF', 0.1, 200, False))
WARM_OK = 1.0                                                    # 앞데우기를 끊은 자리의 SCF 오차가 이 아래여야 이어받는다 (Ry · 12월에는 열다섯 번이면 0.4 아래였다)


def tdir(R, job):
    return os.path.join(R, 'dft', job.split('/')[0])


def close_cost(R, job):
    """돌던 단일점의 시간을 적는다 — 러너가 끊겼으면 출력이 마지막으로 쓰인 때까지."""
    d = tdir(R, job)
    p, o = os.path.join(d, 'T0'), os.path.join(d, 'x.out')
    if os.path.exists(p):
        t0 = float(open(p).read())
        M.add_line(os.path.join(R, 'cost.jsonl'), dict(stage='4', what=job, s=round(max(0.0, (os.path.getmtime(o) if os.path.exists(o) else t0) - t0), 1)))
        os.remove(p)


def prep(R, job):
    """다음 단일점의 입력을 쓴다 → 폴더. 이미 끝난 출력이 있으면 None (done 이 적는다)."""
    run = load_run(R)
    kind, what, _ = next_step(run)
    if kind != 'DFT' or what != job:
        raise Stop(f'지금 돌 잡은 {job} 가 아니다 ({kind} {what if kind == "DFT" else ""})')
    d, T, n = tdir(R, job), job.split('/')[0], int(job.split('/')[1])
    os.makedirs(d, exist_ok=True)
    if os.path.exists(os.path.join(d, 'x.out')):
        r = settle(R, run, job)
        if r == 'ok':
            return None
        run = load_run(R)
        kind, what, _ = next_step(run)
        if kind == 'STOP':
            raise Stop(what)
    sv, last, from_ = os.path.join(d, 'tmp', 'x.save'), os.path.join(d, 'last.save'), os.path.join(d, 'last.json')
    has = os.path.exists(from_) and os.path.isdir(last)          # 이어받을 전하가 있나 (폴더가 지워졌으면 앞데우기부터)
    way = tries(run, job, has)[0]
    sym, pos = geometry(run, T, n)
    J = M.read_json(os.path.join(R, 'run.json'))
    if WAYS[way][3]:
        os.makedirs(sv, exist_ok=True)
        for f in os.listdir(last):                               # 전하는 끝까지 간 것으로 되돌려 놓는다 (안 된 시도가 덮어썼을 수 있다)
            shutil.copyfile(os.path.join(last, f), os.path.join(sv, f))
        x0 = M.read_json(from_)['pos']
        if J.get('carry') and np.abs(np.asarray(x0) - np.asarray(pos)).max() > 1e-9:
            try:
                carry(os.path.join(sv, 'charge-density.dat'), sym, run.inp['june']['cell'], x0, pos, {e: os.path.join(R, 'pseudo', x['file']) for e, x in J['pp'].items()}, J['n_el'])
            except (ValueError, OSError) as e:                   # 옮기지 못해도 된다 — 첫 오차가 클 뿐 같은 답으로 간다
                print(f'⚠ {job}: 전하를 옮기지 못했다 ({e}) — 그대로 잇는다', file=sys.stderr)
    else:
        shutil.rmtree(os.path.join(d, 'tmp'), ignore_errors=True)
    with open(os.path.join(d, 'x.in'), 'w', encoding='utf-8') as fh:
        fh.write(qe_in(sym, pos, run.inp['june']['cell'], {e: x['file'] for e, x in J['pp'].items()}, way))
    with open(os.path.join(d, 'T0'), 'w') as fh:
        fh.write(f'{int(time.time())}\n')                       # 내림 — 상한에서 닫힌 단일점이 1 초 모자라 한 번 더 시작하지 않게
    return d


def settle(R, run, job):
    """단일점의 출력을 읽어 적는다 → ok · warm (앞데우기가 끝났다) · scf · crash · time. 입력이 규칙과 다르면 Stop."""
    import li2s_stage0_run as D
    d, T, n = tdir(R, job), job.split('/')[0], int(job.split('/')[1])
    close_cost(R, job)
    pp = M.read_json(os.path.join(R, 'run.json'))['pp']
    it, ot = (open(os.path.join(d, x), encoding='utf-8', errors='replace').read() if os.path.exists(os.path.join(d, x)) else '' for x in ('x.in', 'x.out'))
    sym, pos = geometry(run, T, n)
    cell = run.inp['june']['cell']
    way = next((w for w in WAYS if it == qe_in(sym, pos, cell, {e: x['file'] for e, x in pp.items()}, w)), None)
    if way is None:
        raise Stop(f'{job}: 입력이 지금 규칙으로 다시 만든 것과 다르다')
    r = M.judge(ot, *M.read_in(it), K, False, [pp[e]['md5'] for e in dict.fromkeys(sym)])
    q, a = D.parse_qe_relax(ot), [float(v) for v in re.findall(r'estimated scf accuracy\s+<\s+(\S+)', ot)]
    warm = way == 'warm' and r['kind'] == 'scf' and bool(a) and a[-1] < WARM_OK and os.path.exists(os.path.join(d, 'tmp', 'x.save', 'charge-density.dat'))      # 정해 둔 자리에서 끊겼다 — 이어서 푼다
    if r['st'] == 'stop':
        raise Stop(f"{job}: {r['why']}")
    tail = f"{n}.warm{sum(x['job'] == job for x in M.jsonl(os.path.join(R, 'warm.jsonl'))) + 1}" if warm else str(n) if r['st'] == 'ok' else f"{n}.bad{sum(x['job'] == job for x in run.bad) + 1}"
    for f in ('in', 'out'):
        if os.path.exists(os.path.join(d, 'x.' + f)):
            os.replace(os.path.join(d, 'x.' + f), os.path.join(d, f'{tail}.{f}'))
    if r['st'] != 'ok' and not warm:
        if r['kind'] != 'time':                                  # 멈추라고 했거나 시간이 다 된 것은 세지 않는다
            M.add_line(os.path.join(R, 'bad.jsonl'), dict(job=job, kind='scf' if r['kind'] == 'scf' else 'crash', way=way, why=r['why']))
        return 'scf' if r['kind'] == 'scf' else r['kind']
    sv, last, from_ = os.path.join(d, 'tmp', 'x.save'), os.path.join(d, 'last.save'), os.path.join(d, 'last.json')
    if os.path.exists(from_):
        os.remove(from_)                                         # 옛 전하의 표지부터 치운다 — 도중에 꺼지면 앞데우기부터 다시 한다
    shutil.rmtree(last, ignore_errors=True)
    if os.path.isdir(sv):                                        # 다음 단일점이 읽을 전하 — 파동함수 (몇 GB) 는 그대로 두고 작은 것만 따로 둔다
        os.makedirs(last)
        for f in os.listdir(sv):
            if not f.startswith('wfc') and os.path.isfile(os.path.join(sv, f)):
                shutil.copyfile(os.path.join(sv, f), os.path.join(last, f))
        M.write_json(from_, dict(job=job, way=way, pos=np.round(np.asarray(pos, float), 8).tolist()))
    if warm:
        M.add_line(os.path.join(R, 'warm.jsonl'), dict(job=job, n_iter=len(a), acc_Ry=a[-1], wall_s=r['wall_s']))
        return 'warm'
    F = np.asarray(q['forces_Ry_bohr'], float) * M.RY_EV / M.BOHR_A
    M.add_line(os.path.join(R, 'dft.jsonl'), dict(job=job, E=r['E'], P=r['P'], fmax=r['fmax'], ts=r['ts'], n_iter=q['n_iter'], wall_s=r['wall_s'], ram=r['ram'], way=way, sym=list(sym), pos=np.round(np.asarray(pos, float), 8).tolist(), F=np.round(F, 6).tolist(),
                                                  sha=[M.sha_file(os.path.join(d, f'{n}.{f}')) for f in ('in', 'out')]))
    return 'ok'


def done(R, job):
    run = load_run(R)
    if job in run.dft:
        return f'{job} 는 이미 적혀 있다'
    r = settle(R, run, job)
    run = load_run(R)
    if r == 'warm':
        return f"{job} 앞데우기 끝 · SCF 반복 {M.jsonl(os.path.join(R, 'warm.jsonl'))[-1]['n_iter']} — 이어서 푼다"
    if r != 'ok':
        return f"{job}: {dict(scf='SCF 가 수렴하지 않았다', time='끝나기 전에 멈췄다').get(r, 'pw.x 가 끊겼다')} — 다시 한다"
    x = run.dft[job]
    kind, what, _ = next_step(run)
    if kind != 'STOP' and not (kind == 'UMA' and what == [f"g/{job.replace('/', '.')}"]):      # STOP = 마침 상한에 닿았다 — 까닭은 다음 next 가 말한다
        raise Stop(f'{job} 뒤에 올 것이 이상하다 ({kind})')
    return f"{job} 끝 · SCF 반복 {x['n_iter']} · {(x['wall_s'] or 0) / 60:.0f} 분"


def sweep(R, run):
    """끝난 대상의 파동함수 · 전하 (몇 GB) 를 지운다 — 다시 쓰지 않는다."""
    for T, _ in (targets(run) if rounds(run) is None else []):
        s = run.sps(T)
        g = run.uma.get(f'g/{T}.{len(s) - 1}') if s else None
        if g and (g['state'] == 'done' or len(s) >= N_MAX):
            for f in ('tmp', 'last.save'):
                shutil.rmtree(os.path.join(R, 'dft', T, f), ignore_errors=True)
            if os.path.exists(os.path.join(R, 'dft', T, 'last.json')):
                os.remove(os.path.join(R, 'dft', T, 'last.json'))


def left_s(run):
    return 10 ** 9 if 'cap' in run.allow else int(max(0.0, CAP - CLOSE - run.hours()) * 3600)


def probe(R, step):
    """시작 전에 pw.x 를 두 번 — Li2S 세 원자 (1 분 안팎 · 판정에 안 쓴다). 둘째는 Li 하나를 0.03 Å 움직이고 첫째의 전하를 옮겨 시작한다: 이 기계가 쓰는 전하 파일을 도구가 아는지 본다.
    step 0 · 1 = 입력을 쓰고 폴더를 준다 · 2 = 끝을 보고 옮겨도 되는지를 run.json 에 적는다."""
    root = os.path.join(R, 'probe')
    d, J = os.path.join(root, 'Li2S__p'), M.read_json(os.path.join(R, 'run.json'))
    a, k = 5.7 / 2, ((4, 4, 4), (0, 0, 0))
    cell, sym = [[0, a, a], [a, 0, a], [a, a, 0]], ['Li', 'Li', 'S']
    pos = [[a / 2] * 3, [3 * a / 2] * 3, [0.0] * 3]
    x1 = [[a / 2 + 0.03, a / 2, a / 2]] + pos[1:]
    pp = {e: x['file'] for e, x in J['pp'].items()}
    out = lambda n: open(os.path.join(d, n), encoding='utf-8', errors='replace').read()

    def ok(n):
        r = M.judge(out(n + '.out') if os.path.exists(os.path.join(d, n + '.out')) else '', *M.read_in(out(n + '.in')), k, False, [J['pp'][e]['md5'] for e in ('Li', 'S')])
        if r['st'] != 'ok':
            raise Stop('pw.x 확인: ' + r['why'])
        return r
    if step == 0:
        shutil.rmtree(root, ignore_errors=True)
        os.makedirs(d)
        way, x = 'first', pos
    elif step == 1:
        ok('x')
        for f in ('in', 'out'):
            os.replace(os.path.join(d, 'x.' + f), os.path.join(d, '0.' + f))
        why = ''
        try:
            carry(os.path.join(d, 'tmp', 'x.save', 'charge-density.dat'), sym, cell, pos, x1, {e: os.path.join(R, 'pseudo', f) for e, f in pp.items()}, sum(round(J['pp'][e]['z']) for e in sym))
        except (ValueError, OSError) as e:
            why = f'{type(e).__name__} {e}'
        M.write_json(os.path.join(d, 'carry.json'), dict(why=why))
        way, x = 'next', x1
    else:
        one = os.path.exists(os.path.join(d, '0.out'))
        s = ok('0' if one else 'x')['wall_s'] + ok('x')['wall_s']      # 첫째에서 끊겼으면 여기서 그 까닭을 말하고 멈춘다
        if not one:
            raise Stop('pw.x 확인: 둘째 계산을 시작하지 못했다')
        why, a1 = M.read_json(os.path.join(d, 'carry.json'))['why'], [float(v) for v in re.findall(r'estimated scf accuracy\s+<\s+(\S+)', out('x.out'))]
        if not why and not (a1 and a1[0] < 1e-3):
            why = f'첫 오차 {a1[0] if a1 else "없음"} Ry'
        J.update(carry=not why, carry_why=why)
        M.write_json(os.path.join(R, 'run.json'), J)
        shutil.rmtree(root)
        return f'pw.x 확인 지남 ({s:.0f} 초) · 전하 옮기기 ' + ('확인 지남' if not why else f'는 쓰지 않는다 ({why})')
    with open(os.path.join(d, 'x.in'), 'w', encoding='utf-8') as fh:
        fh.write(qe_in(sym, x, cell, pp, way, k))
    return d


_CALC = None
HANG_S = 3 * 3600                # 이만큼 아무 과제도 안 끝나면 일꾼이 매달린 것으로 보고 끊는다 (가장 긴 과제 = 어닐 하나가 혼자면 50 분 · 셋이 나눠 쓰면 두 시간 안쪽)


def _worker_init():
    global _CALC
    import threading
    boss = os.getppid()

    def watch():
        while os.getppid() == boss:
            time.sleep(3)
        os._exit(1)
    threading.Thread(target=watch, daemon=True).start()
    _CALC = M._load()


def _worker(J):
    return uma_work(J, _CALC)


def cmd_uma(R, make_calc, log=print, workers=1):
    """열린 UMA 과제를 이어서 다 한다 — 하나 끝날 때마다 적는다. STOP 파일이 있으면 돌던 과제를 버리고 끝낸다 (다음에 처음부터 다시)."""
    last, run = time.time(), load_run(R)
    kind, what, st = next_step(run)
    if kind != 'UMA':
        return kind
    calc = make_calc()
    M.door(run.inp, calc, log)
    halt = lambda: os.path.exists(os.path.join(R, 'STOP'))

    def keep(r):
        nonlocal last
        M.add_line(os.path.join(R, 'uma.jsonl'), r)
        run.uma[r['task']] = r
        now = time.time()
        M.add_line(os.path.join(R, 'cost.jsonl'), dict(stage=st, what=r['task'], s=round(now - last, 1)))
        run.cost[st] += (now - last) / 3600
        last = now
        log(f"{r['task']} · {r['steps']} 걸음 · {r['wall_s']:.0f} 초" + ({'unconverged': ' · ⚠ 수렴 안 함', 'overlap': ' · ⚠ 원자가 겹쳤다'}.get(r['state'], '')))
    ex, todo, bad = None, set(), True
    try:
        if workers > 1 and len(what) > 1:
            from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
            from multiprocessing import get_context
            del calc
            ex = ProcessPoolExecutor(workers, mp_context=get_context('spawn'), initializer=_worker_init)
        while kind == 'UMA':
            if ex is None:
                for t in what:
                    if halt():
                        return '멈춤'
                    keep(uma_work(job_of(run, t), calc))
                    if next_step(run)[0] == 'STOP':
                        break
            else:
                todo = {ex.submit(_worker, job_of(run, t)) for t in what}
                while todo:
                    if halt():
                        return '멈춤'
                    fin, todo = wait(todo, timeout=3, return_when=FIRST_COMPLETED)
                    if not fin and time.time() - last > HANG_S:
                        raise RuntimeError(f'{HANG_S / 3600:.0f} 시간 동안 끝난 과제가 없다 — 일꾼을 끊고 다시 시작한다')
                    for f in fin:
                        keep(f.result())
                    if fin and next_step(run)[0] == 'STOP':
                        for f in todo:
                            f.cancel()
                        for f in [x for x in todo if not x.cancelled()]:
                            keep(f.result())
                        todo = set()
                        break
            kind, what, st = next_step(run)
        bad = False
        return kind
    finally:
        if ex is not None:
            if bad:
                for p in list((ex._processes or {}).values()):
                    p.terminate()
                if todo:
                    M.add_line(os.path.join(R, 'cost.jsonl'), dict(stage=st, what='버린 과제', s=round(time.time() - last, 1)))
            ex.shutdown(wait=True, cancel_futures=True)


STAGE = {'1': '① 산소를 놓는 방법 훑기', '2': '② 어닐', '3': '③ 되돌림', '4': '④ DFT'}


def status(R):
    """화면 — 에너지는 찍지 않는다."""
    run = load_run(R)
    kind, what, st = next_step(run)
    n = lambda p: sum(t.startswith(p) for t in run.uma)
    L = [f"단계     {STAGE[st]}" + (f' · UMA 과제 {len(what)} 개 남음 ({what[0]} …)' if kind == 'UMA' else f' · 단일점 {what}' if kind == 'DFT' else f' · {"멈춤 — " if kind == "STOP" else ""}{what}'),
         f"UMA      틀 {n('h')}/3 · 훑기 {n('s')} 묶음 · 이완 {n('r')} · 어닐 {n('a')} (모두 16 안팎) · 지난 이완과 견줌 {n('c')}/9"]
    if rounds(run) is None:
        for T, _ in targets(run):
            s, g = run.sps(T), [run.uma[f'g/{T}.{i}'] for i in range(N_MAX) if f'g/{T}.{i}' in run.uma]
            w = '끝' if g and len(g) == len(s) and (g[-1]['state'] == 'done' or len(s) >= N_MAX) else '진행' if s or what == f'{T}/0' else '대기'
            L.append(f"  [{w}] {T:<3} 단일점 {len(s)}" + (f" · 더 내려갈 양의 어림 {g[-1]['pred']:.3f} eV (문턱 {TOL})" if g else '') + (f" · 최대 힘 {s[-1]['fmax']:.2f} eV/Å" if s else ''))
    bad = sum(r['state'] in ('unconverged', 'overlap') for r in run.uma.values())
    L.append(f'시간     GPU {run.hours():.1f} / {CAP:g} 시간' + (f' · ⚠ 버린 UMA 이완 {bad}' if bad else '') + (f' · 다시 한 단일점 {len(run.bad)}' if run.bad else ''))
    return '\n'.join(L)


def export(R, out):
    """올릴 묶음 — 기록 · 끝난 단일점의 입력과 출력 (gz) · 지문."""
    if os.path.exists(out):
        raise Stop(f'{out} 가 이미 있다')
    run = load_run(R)
    os.makedirs(os.path.join(out, 'dft'))
    shutil.copyfile(os.path.join(R, 'run.json'), os.path.join(out, 'run.json'))
    shutil.copyfile(os.path.join(R, 'inp', 'rules.json'), os.path.join(out, 'rules.json'))
    for f in ('uma.jsonl', 'dft.jsonl', 'cost.jsonl', 'bad.jsonl', 'warm.jsonl'):
        if os.path.exists(os.path.join(R, f)):
            M.gz(os.path.join(R, f), os.path.join(out, f + '.gz'))
    for j in run.dft:
        T, n = j.split('/')
        for f in ('in', 'out'):
            M.gz(os.path.join(R, 'dft', T, f'{n}.{f}'), os.path.join(out, 'dft', f'{T}_{n}.{f}.gz'))
    kind, what, st = next_step(run)
    M.write_json(os.path.join(out, 'state.json'), dict(kind=kind, stage=st, what=what if isinstance(what, str) else len(what), n_uma=len(run.uma), n_dft=len(run.dft)))
    M.write_sums(out)
    return len(run.uma), len(run.dft)


def upload(R, repo, say=print, no_push=False):
    """묶기 → 누출 검사 → 가지 끝 판 위에 새 폴더 하나만 더한 커밋 → push (GitHub 아이디 · 토큰을 묻는다). 저장소의 작업 파일은 안 건드린다."""
    import getpass
    import socket
    sys.path.insert(0, os.path.join(REPO, 'tools', 'zn'))
    import zn_collect as C
    who = (os.path.expanduser('~'), getpass.getuser(), socket.gethostname())
    try:
        with tempfile.TemporaryDirectory() as t:
            d = os.path.join(t, 'up')
            nu, nd = export(R, d)
            files, bad = {}, []
            for a, _, fs in os.walk(d):
                for f in fs:
                    k = os.path.relpath(os.path.join(a, f), d)
                    files[k] = open(os.path.join(a, f), 'rb').read()
                    x = gzip.decompress(files[k]) if f.endswith('.gz') else files[k]
                    bad += C.leaks(k, x.decode('utf-8', 'replace'), *who)
            st = M.read_json(os.path.join(d, 'state.json'))
        if bad:
            raise Stop('누출 검사에 걸렸다 — ' + ' · '.join(bad[:5]))
        mb = sum(map(len, files.values())) / 1e6
        if mb > 95 or max(map(len, files.values())) > 40e6:
            raise Stop(f'묶음이 너무 크다 ({mb:.0f} MB)')
        say(f'   UMA {nu} · DFT 단일점 {nd} · 파일 {len(files)} · {mb:.1f} MB · 누출 0')
        g = C.Git(repo)
        g('fetch', '-q', *(['--depth', '1'] if g.out('rev-parse', '--is-shallow-repository') == 'true' else []), 'origin', C.BR)
        tip = g.out('rev-parse', 'FETCH_HEAD')
        mine = g.out('hash-object', '--stdin', inp=files['SHA256SUMS'])
        for meta, p in [x.split('\t', 1) for x in g.out('ls-tree', '-r', tip, RAW + '/').split('\n') if x]:
            if p.endswith('/SHA256SUMS') and meta.split()[2] == mine:
                say(f'✅ 같은 내용이 이미 올라가 있다 — {os.path.dirname(p)}')
                return None
        name = 'gabia_' + datetime.now().strftime('%m%d_%H%M%S')
        root = C.graft(g, tip, RAW.split('/') + [name], C.tree_of(g, {k: g.out('hash-object', '-w', '--stdin', inp=x) for k, x in files.items()}))
        c = g.out('commit-tree', root, '-p', tip, '-m', f"raw: B2O3 산소 자리의 확인 계산 회수 — gabia · UMA {nu} · DFT 단일점 {nd} · {dict(END='끝', STOP='멈춤').get(st['kind'], '도중')} (값 판독 전)")
        diff = [x for x in g.out('diff-tree', '-r', '--name-status', tip, c).split('\n') if x]
        if len(diff) != len(files) or not all(x.startswith(f'A\t{RAW}/{name}/') for x in diff):
            raise Stop("만든 커밋이 '새 폴더 하나 더하기' 가 아니다 — 올리지 않는다")
        say(f'   {RAW}/{name} · 커밋 {c[:12]}')
        if no_push:
            return c
        say('== push — GitHub 아이디와 토큰을 묻는다 (토큰은 화면에 안 보인다)')
        sys.stdout.flush()
        p = g('push', 'origin', f'{c}:refs/heads/{C.BR}', tty=True, check=False)
        if p.returncode:
            x = (p.stdout or b'').decode('utf-8', 'replace')
            raise Stop('그 사이 저장소가 앞으로 갔다 — 같은 줄을 한 번 더 붙인다' if re.search(r'rejected|fetch first|non-fast-forward', x) else
                       '아이디나 토큰이 안 맞는다 — 같은 줄을 다시 붙인다 (계산 결과는 그대로 있다)' if re.search(r'Authentication failed|Invalid username|could not read|terminal prompts disabled|403', x) else
                       'push 가 안 됐다 — ' + C.redact(x.strip()[-300:], C.masks(*who))[0])
        say(f'✅ 올렸다 — {c[:12]} · {RAW}/{name}')
        return c
    except C.Stop as e:
        raise Stop(str(e)) from None


# ---------------------------------------------------------------- 저장소에서 읽기
def unpack(raw, inp, R):
    """올라온 묶음 → 실행 폴더의 꼴 (기록과 단일점의 입출력)."""
    M.check_sums(raw)
    shutil.copytree(inp, os.path.join(R, 'inp'))
    if M.read_json(os.path.join(raw, 'rules.json')) != M.read_json(os.path.join(inp, 'rules.json')):
        shutil.copyfile(os.path.join(raw, 'rules.json'), os.path.join(R, 'inp', 'rules.json'))
        M.write_sums(os.path.join(R, 'inp'))
    shutil.copyfile(os.path.join(raw, 'run.json'), os.path.join(R, 'run.json'))
    for f in ('uma.jsonl', 'dft.jsonl', 'cost.jsonl', 'bad.jsonl'):
        if os.path.exists(os.path.join(raw, f + '.gz')):
            with open(os.path.join(R, f), 'wb') as fh:
                fh.write(gzip.open(os.path.join(raw, f + '.gz')).read())
    return load_run(R)


def recheck(run, raw):
    """단일점의 기록이 올라온 출력에서 다시 읽은 것과 같은가 · 좌표가 규칙대로 이어졌나."""
    import li2s_stage0_run as D
    pp = M.read_json(os.path.join(raw, 'run.json'))['pp']
    cell = run.inp['june']['cell']
    for j, x in run.dft.items():
        T, n = j.split('/')
        it, ot = (gzip.open(os.path.join(raw, 'dft', f'{T}_{n}.{f}.gz')).read().decode('utf-8', 'replace') for f in ('in', 'out'))
        sym, pos = geometry(run, T, int(n))
        if it != qe_in(sym, pos, cell, {e: v['file'] for e, v in pp.items()}, x['way']):
            raise Stop(f'{j}: 입력이 규칙으로 다시 만든 것과 다르다')
        r = M.judge(ot, *M.read_in(it), K, False, [pp[e]['md5'] for e in dict.fromkeys(sym)])
        F = np.asarray(D.parse_qe_relax(ot)['forces_Ry_bohr'], float) * M.RY_EV / M.BOHR_A
        if r['st'] != 'ok' or abs(r['E'] - x['E']) > 1e-6 or np.abs(F - np.asarray(x['F'])).max() > 1e-5:
            raise Stop(f'{j}: 기록이 출력과 다르다')


def value(run, T):
    """대상 하나의 끝 → 에너지 (가장 낮은 단일점 − 남은 양의 어림) · 남은 양 · 압력 · 부피의 몫 (B 의 양 끝)."""
    s = run.sps(T)
    g = run.uma.get(f'g/{T}.{len(s) - 1}')
    if not s or g is None:
        return None
    b = min(s, key=lambda x: x['E'])
    V = float(abs(np.linalg.det(np.asarray(run.inp['june']['cell'], float))))
    dv = [-(b['P'] ** 2) * V / (2 * B) / EV_A3 for B in B_GPA]
    return dict(E=b['E'] - g['pred'], E_sp=b['E'], left=g['pred'], state='done' if g['state'] == 'done' else 'limit', n=len(s), P=b['P'], fmax=b['fmax'], dV=dv, fam=family(b['sym'], b['pos'], run.inp['june']['cell']), path=[round(x['E'] - b['E'], 4) for x in s])


SAY = {'tie': '6월 구조의 셀에서 같은 과정을 거치게 했을 때, 산소 셋이 P 옆인 구조와 B 옆인 구조는 DFT 에너지로 가르지 못한다 (B2O3 하나당 차이 {d:.2f} eV · 문턱 {L:.2f})',
       'warm': '6월 구조의 셀에서 같은 과정을 거치게 했을 때, 산소 셋이 {w} 옆인 구조가 B2O3 하나당 {d:.2f} eV 낮다. 산소 하나당으로는 {o:.3f} eV 라서 {T:.0f} K 의 열에너지 ({k:.3f} eV) 보다 작다 — 합성 온도에서는 두 꼴이 섞일 수 있다',
       'low': '6월 구조의 셀에서 같은 과정을 거치게 했을 때, 산소 셋이 {w} 옆인 구조가 B2O3 하나당 {d:.2f} eV 낮다 (산소 하나당 {o:.3f} eV · {T:.0f} K 의 열에너지 {k:.3f} eV)'}


def verdict(p, b, dv, left):
    """P 꼴의 에너지 p · B 꼴의 에너지 b · 부피의 몫의 차 (B 의 양 끝 · B − P) · 두 쪽의 남은 양의 합 → (말의 열쇠, 낮은 쪽, D). 셈을 바꿔도 (부피의 몫 · 남은 양) 같은 말일 때만 그 말을 하고, 아니면 약한 쪽의 말을 한다."""
    def one(D):
        return 'tie' if abs(D) < LIMIT else 'warm' if abs(D) < 3 * KT else 'low'
    D = b - p
    all_D = [D + x + y for x in (0.0, *dv) for y in (-left, 0.0, left)]
    k = min((one(x) for x in all_D), key=('tie', 'warm', 'low').index)
    if min(all_D) < 0 < max(all_D):
        k = 'tie'
    return k, 'B' if D < 0 else 'P', D


def read_out(run):
    """기록 → 판독 (문장은 결과 전에 정한 것만)."""
    kind, what, st = next_step(run)
    out = dict(schema='b2o3_o_check_read/v1', state=kind, what=what if isinstance(what, str) else len(what), gpu_h=round(run.hours(), 2), units='eV · 셀 하나 = B2O3 하나')
    U, ej = run.uma, run.uma['j']['E'] if 'j' in run.uma else None
    if ej is not None:
        out['uma'] = {f: [dict(task=x['task'], dE=round(x['E'] - ej, 4)) for x in distinct([y for y in run.ok('a') if y['fam'] == f], 4)] for f in 'PBM'}
        for f in 'PB':                                           # 되돌림에서 더 내려간 양 — 찾기가 덜 됐는지의 어림
            a, c = low(run, f), low(run, f, 'a2/')
            out['uma'][f'{f}_back'] = round(c['E'] - a['E'], 4) if a and c else None
    c = [U[f'c/{i}'] for i in range(len(run.inp['known'])) if f'c/{i}' in U]
    if c:
        t = {k['name']: k['drop'] for k in run.inp['known']}
        e = [x['pred'] - t[x['name']] for x in c]
        out['shortcut'] = dict(rows=[dict(name=x['name'], true=t[x['name']], guess=x['pred'], rms0=x['rms0'], rms1=x['rms1']) for x in c], rms=round(float(np.sqrt(np.mean(np.square(e)))), 4), ratio=round(float(np.median([x['pred'] / t[x['name']] for x in c])), 3))
    if kind == 'UMA' and st != '4':
        return out
    V = {T: value(run, T) for T, _ in targets(run)}
    V = {T: v for T, v in V.items() if v}
    out['dft'] = {T: dict(v, dE=round(v['E'] - V['J']['E'], 4)) for T, v in V.items()} if 'J' in V else {}
    if kind != 'END':
        return out
    fam = {f: min((v for v in V.values() if v['fam'] == f), key=lambda v: v['E'], default=None) for f in 'PBM'}
    if not fam['P'] or not fam['B']:
        out['text'] = '이완하는 동안 꼴이 바뀌어 두 꼴을 견줄 짝이 없다'
        return out
    p, b = fam['P'], fam['B']
    k, w, D = verdict(p['E'], b['E'], [x - y for x, y in zip(b['dV'], p['dV'])], p['left'] + b['left'])
    out['D'] = dict(E=round(D, 4), per_O=round(D / 3, 4), with_volume=[round(D + x - y, 4) for x, y in zip(b['dV'], p['dV'])], left=round(p['left'] + b['left'], 4), key=k)
    out['text'] = SAY[k].format(w=w, d=abs(D), o=abs(D) / 3, L=LIMIT, T=WARM_T, k=KT)
    out['notes'] = [f'{T} 는 이완이 문턱까지 안 갔다 (남은 양의 어림 {v["left"]:.3f} eV)' for T, v in V.items() if v['state'] == 'limit'] + (['섞인 꼴이 두 꼴보다 낮다'] if fam['M'] and fam['M']['E'] < min(p['E'], b['E']) else []) + \
                   [f'{f} 꼴은 되돌림에서 {-out["uma"][f + "_back"]:.2f} eV 더 내려갔다 — 더 낮은 것이 남아 있을 수 있다' for f in 'PB' if (out['uma'].get(f + '_back') or 0) < -LIMIT]
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description='B2O3 산소 자리의 확인 계산')
    ap.add_argument('cmd', nargs='?', choices=('make', 'check', 'init', 'door', 'probe', 'next', 'left', 'prep', 'uma', 'done', 'status', 'export', 'upload', 'read'))
    for a in ('--out', '--inp', '--run', '--pp', '--job', '--raw', '--json', '--repo'):
        ap.add_argument(a)
    ap.add_argument('--workers', type=int, default=1)
    ap.add_argument('--step', type=int, choices=(0, 1, 2), default=0)
    for a in ('--approved', '--no_push', '--selftest'):
        ap.add_argument(a, action='store_true')
    a = ap.parse_args(argv)
    if a.selftest:
        import b2o3_o_check_test as X
        return X.selftest()
    try:
        if a.cmd == 'make':
            make(a.out)
            print('만들었다')
        elif a.cmd == 'check':
            if a.approved:
                ok, why = ledger_ok()
                if not ok:
                    raise Stop(why)
                print('✅', why)
                load_inp(a.inp)
            else:
                check(a.inp)
            print('✅ 입력 폴더가 맞다')
        elif a.cmd == 'init':
            print('✅', init(a.inp, a.run, a.pp))
        elif a.cmd == 'door':
            M.door(load_inp(os.path.join(a.run, 'inp')), M._load())
        elif a.cmd == 'probe':
            print(probe(a.run, a.step))
        elif a.cmd == 'next':
            run = load_run(a.run)
            sweep(a.run, run)
            kind, what, _ = next_step(run)
            print(kind, len(what) if kind == 'UMA' else what)
        elif a.cmd == 'left':
            print(left_s(load_run(a.run)))
        elif a.cmd == 'prep':
            print(prep(a.run, a.job) or '끝난 출력이 있다')
        elif a.cmd == 'uma':
            print(cmd_uma(a.run, M._load, lambda *x: print(*x, flush=True), a.workers))
        elif a.cmd == 'done':
            print(done(a.run, a.job))
        elif a.cmd == 'status':
            print(status(a.run))
        elif a.cmd == 'export':
            print('UMA %d · DFT %d' % export(a.run, a.out))
        elif a.cmd == 'upload':
            upload(a.run, a.repo, no_push=a.no_push)
        elif a.cmd == 'read':
            with tempfile.TemporaryDirectory() as t:
                run = unpack(a.raw, a.inp, os.path.join(t, 'run'))
                recheck(run, a.raw)
                r = M.plain(read_out(run))
            M.write_json(a.json, r)
            print(r['state'], '·', r.get('text', r['what']))
        else:
            ap.print_help()
            return 2
    except Stop as e:
        print('⛔', e)
        return 3
    return 0


if __name__ == '__main__':
    sys.exit(main())
