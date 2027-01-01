#!/usr/bin/env python3
"""도펀트 금속이 앉는 자리 (P 자리 ↔ Li 자리) 를 가르는 계산의 도구 — 시작 배치 · UMA 찾기와 진동 · DFT 입력과 줄 세우기 · 판독.
(트랙 cascade · 논문 2 · 1저자 = 사용자 · 카드 db/properties/cascade_metal_site_dft_estimand_2026_12_29.json · 결정 D-2026-12-29-cascade-metal-site-dft 와 그 개정 1 – 4 (…-amend1 … -amend4) ·
 카드의 말을 도구가 어떻게 읽는지 = db/properties/cascade_metal_site_dft_prereg_2026_12_29.json)

  python3 tools/doping/metal_site.py --selftest
  python3 tools/doping/metal_site.py make   --out <입력 폴더>                          저장소에서 한 번 — 시작 배치와 결정 파일
  python3 tools/doping/metal_site.py check  --inp D [--approved]                       지문 · 시작 배치를 다시 만들어 같은지 · 비준
  python3 tools/doping/metal_site.py init   --inp D --run R --pp <폴더> --tar <GBRV>   gabia — 실행 폴더와 PP
  python3 tools/doping/metal_site.py door   --run R | probe --run R [--look]           시작 전 확인 — UMA 가 11 월과 같은 값을 내나 · pw.x 한 번 (수 초)
  python3 tools/doping/metal_site.py next   --run R | prep --run R --job J             다음에 할 일 한 줄 (UMA · DFT · STOP · END) · DFT 의 입력 쓰기
  python3 tools/doping/metal_site.py uma    --run R                                    지금 열린 UMA 과제를 다 하고 끝난다
  python3 tools/doping/metal_site.py done   --run R --job J                            pw.x 가 끝난 뒤 그 출력을 읽어 적는다
  python3 tools/doping/metal_site.py status --run R | upload --run R --repo M          화면 · 올리기 (누출 검사 뒤 새 폴더 하나만 더한 커밋)
  python3 tools/doping/metal_site.py read   --inp D --raw <올라온 묶음> --json F       저장소 — 출력에서 다시 읽고 판정

차례: LiCl 부피 → 눈금 (Li7PS6 배치 찾기 · 호스트 · 흔든 β) → 대조 Zn · Ge → 양 끝 Al · La → 가운데 Ga · In · Y. 단계마다 카드 4 절의 확인을 먼저 보고,
어긋나면 STOP 과 까닭을 낸다 (다음 단계로 넘어가지 않는다). 같은 셈 (next_step · metal) 을 gabia 의 러너와 저장소의 판독이 함께 쓴다.
배치 찾기 (셀마다 · 개정 1 ㄹ): 시작 12 개가 한 묶음 — 이완 (r) → 낮은 여섯을 온도 여섯에 하나씩 놓은 사슬 (h · 한 걸음 = Li 하나를 빈자리로 옮기고 이완) → 서른 걸음마다 이웃한 온도끼리 배치를 바꾸며 여덟 세대 →
서로 다른 두 묶음이 찾은 가장 낮은 값이 도핑 셀 0.10 · 눈금의 셀 0.20 eV 안이면 그만, 아니면 두 자리에 12 개씩 더한다 (48 까지).
과제 이름 = <셀>/<글자><번호>: r x X 시작 번호 · h y Y 세대 한 자리 + 묶음의 첫 번호와 온도 단 · v 단단한 이완과 그 부피의 진동 · z 압력이 없는 부피에서 낸 진동 (개정 2 · 자유에너지는 이것만 쓴다 · DFT 가 고른 구조에서 낸다) · t 금속만 뺀 호스트 · b 416 원자 (x y 는 S 와 Cl 의 첫 무늬를, X Y 는 둘째 무늬를 바꾼 셀). DFT 잡 u1 · u2 = 그 두 무늬에서 UMA 로 가장 낮은 배치의 이완 (개정 4).

⛔ 이 도구가 못 하는 것
  · pw.x 를 돌리지 않고 GPU 가 비었는지 보지 않는다 (러너 tools/doping/metal_site_gabia.sh 의 몫).
  · 찾은 것 가운데 가장 낮은 배치가 정말 바닥인지 모른다. 두 묶음이 맞아도 둘 다 놓친 것이 있을 수 있다.
  · S 와 Cl 을 섞은 셀은 무늬 둘만, 무늬마다 UMA 로 가장 낮은 배치 하나만 DFT 로 본다. 실제 시료의 무늬 모두를 대신하지 못한다.
  · Li 배치의 몫을 재지 않는다 — 두 자리를 같은 잣대로 센 값의 양 끝에서 다 성립하는 말만 한다. 고온꼴의 몫과 Kam 2023 의 값도 개정 1 의 숫자를 그대로 쓴다.
  · selftest 의 퍼텐셜과 QE 출력은 가짜다 — UMA 의 정확도 · 실제 수렴 · 시간 · 메모리는 못 본다.
"""
from __future__ import annotations

import argparse
import copy
import gzip
import hashlib
import io
import itertools
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
from collections import Counter
from contextlib import contextmanager
from datetime import datetime

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
for _p in (HERE, os.path.join(REPO, 'tools', 'sei')):
    if _p not in sys.path:
        sys.path.insert(0, _p)

CARD = 'db/properties/cascade_metal_site_dft_estimand_2026_12_29.json'
CARD_SHA = '55d33af04603b555a2a0582f493d864182c6412e03176daba95a2b1cb88e1ccf'
RULE = 'D-2026-12-29-cascade-metal-site-dft'
AMEND = RULE + '-amend1'                                                          # 결과 전 개정 (반박 HA 를 반영한 글 · 사용자 확인 12-29)
AMEND2 = RULE + '-amend2'                                                         # 눈금을 본 뒤, 금속 전의 개정 (반박 HB 를 반영한 글 · 사용자 확인 12-31)
AMEND3 = RULE + '-amend3'                                                         # 허수 모드를 어디서 보고 멈추나 — 셀 안의 것만 (사용자 확인 01-01)
AMEND4 = RULE + '-amend4'                                                         # S 와 Cl 을 섞은 셀 여덟을 DFT 로 확인한다 (사용자 확인 01-01)
HOST = ('db/structures/comp1_V0_k444.xyz', '9754324ccf5961d8cf71a4033dd141d74e3e28b9ab629ba785e094a210826332')
REF = ('db/properties/b2o3_site_dft_stage2_read_2026_12_22.json', '10ea0508bcd0200a1b6dfc9badd6c73caeb81fb391fbd5372f18feed82e73a04')     # Li2S 의 DFT 값 (같은 PP · 컷오프 · 번짐)
REF_OUT = 'db/raw/b2o3_site_dft_stage2_2026_12_22/ref_dft'                       # 그 기준상들의 출력 (Li2S · β 의 구조)

# ---------------------------------------------------------------- 카드에서 옮긴 수 (시험이 카드의 글과 견준다)
Q = {'Zn': 2, 'Al': 3, 'Ga': 3, 'In': 3, 'Y': 3, 'La': 3, 'Ge': 4}               # 금속의 산화수
STAGES = {'A': ('Zn', 'Ge'), 'B': ('Al', 'La'), 'C': ('Ga', 'In', 'Y')}
COUNT = {2: {723: (-0.21, 0.46), 823: (-0.33, 0.43)}, 3: {723: (-0.09, 0.46), 823: (-0.16, 0.46)}, 4: {723: (0.02, 0.47), 823: (-0.01, 0.50)}}      # 두 자리를 같은 잣대로 센 배치의 몫 (P 자리 − Li 자리 · eV) 의 양 끝 — 두 끝에서 다 성립하는 말만 한다 (개정 1 ㄷ)
HIGHT = {723: -0.0659, 823: -0.0954}                                             # h — 고온꼴 Li3PS4 가 β 보다 낮은 만큼 (화학식 하나) · 아래 셋과 함께 Kam 2023 의 SI 그림 S7 한 벌 (개정 1 ㄱ)
X_KAM = {0: 0.199, 723: 0.1465, 823: 0.1370}                                     # β-Li3PS4 + 2 Li2S → Li7PS6 (화학식당 · 에너지와 진동 — 배치의 몫 없이)
C7_KAM = {723: -0.2723, 823: -0.3411}                                            # Li7PS6 의 배치의 몫
DVIB_KAM, DVIB_TOL = -0.062, 0.10                                                # 0 K → 823 K 에서 진동의 몫이 바뀌는 양
SHIFT_BOTH, SHIFT_STOP = 0.40, 0.60                                              # 맞춤이 클 때
G_KAM = {T: -X_KAM[T] - C7_KAM[T] + HIGHT[T] for T in (723, 823)}                 # g(T) = 0.0599 · 0.1087 — Li7PS6 이 Li3PS4 + 2 Li2S 보다 낮은 만큼
G_GAP = {723: 0.12, 823: 0.22}                                                    # G = 2 g(T)
COUNT_HOST = (-0.34, -0.06)                                                      # 호스트의 Li 배치의 몫의 양 끝 (823 K · 화학식마다 · 온도에 비례) — 작은 쪽은 카드의 값, 큰 쪽은 Kam 이 Li7PS6 에서 낸 값 (호스트는 Li 이 더 적어서 그보다 클 까닭이 없다 · 개정 1 ㄷ)
COUNT_PAIR = {723: -0.46, 823: -0.58}                                            # ⑩ 두 대조의 배치의 몫의 차 (Zn − Ge) — 두 금속을 같은 법으로 센 것 가운데 가장 작은 값 (개정 1 ㅊ)
E_MIN, E_ADD = 0.25, 0.05
W_REST = math.sqrt(.12 ** 2 + 3 * .10 ** 2 + 2 * .05 ** 2 + .15 ** 2)              # 판정 폭 0.27 — 카드의 W 0.30 에서 배치의 몫 0.20 을 빼고 (양 끝으로 따로 본다) 찾기의 몫 0.15 를 더한 것 (개정 1 ㄷ · ㄹ)
W_MAX = 0.47                                                                     # 판정 폭이 이보다 크면 멈춘다 (카드가 허용한 커짐 0.20 (0.30 → 0.50) 을 더한 값)
APART = 0.30                                                                     # ⑩ 두 대조의 D* 가 이만큼 벌어져야 이 눈금으로 금속을 가를 수 있다 (개정 1 ㅊ)
EPS_FLOOR = -0.15                                                                # ⑥-2 호스트의 ε (823 K) 의 아래 선
B_GPA = (21.7, 32.5)
P_MAX = 2.0
P_GAUGE = 0.5                                                                    # 눈금의 셀 (Li7PS6 · 호스트 · β) 은 압력이 이보다 크면 부피를 한 걸음 옮겨 DFT 에너지를 낸다 (GPa · 개정 2)
STEP_N = 4                                                                       # 부피를 옮길 셀이 이보다 많으면 멈추고 묻는다 (카드 4b)
SAME_EV = dict(cell=0.10, ref=0.20)                                              # ① 서로 다른 묶음 둘이 찾은 가장 낮은 에너지의 차 — 도핑 셀 · 눈금의 두 셀 (화학식이 넷이라 한 식에 0.05) (개정 1 ㄹ)
ALIKE = 0.01                                                                     # 에너지가 이 안이면 같은 구조로 본다 (eV)
SECOND_EV, K_EV, SIZE_EV, SWAP_EV, TIE_EV, IMAG_THZ = 0.30, 0.02, 0.10, 0.10, 0.10, 0.5
CAP_ALL, CAP_A = 150.0, 50.0                                                     # GPU 시간
CLOSE_H = 0.1                                                                    # 상한보다 이만큼 (여섯 분) 앞에서 새로 시작하지 않는다 — 돌던 것을 닫는 데도 시간이 들어서, 모두 합쳐 상한 안에 들게
MIX, CAP_MIX = 'mix', 6.0                                                         # allow 의 부호 — 판정이 막힌 자리를 지나 S 와 Cl 을 섞은 셀로 간다 · 그 일의 GPU 상한 (시간 · 눈금과 대조의 상한과 따로 센다)
MIX_BIG, MIX_SMALL = 0.50, 0.10                                                   # eV · 두 무늬 가운데 더 크게 바뀐 것이 이보다 크면 '무늬에 달렸다' 로 닫는다 · 이보다 작으면 다시 판정한다 · 그 사이면 값만 적는다
K_MAIN, K_DENSE = ((2, 2, 2), (1, 1, 1)), ((3, 3, 3), (0, 0, 0))
K_REF = dict(LiCl=((6, 6, 6), (1, 1, 1)), Li2S=((6, 6, 6), (1, 1, 1)), beta=((4, 3, 2), (0, 0, 0)))      # 기준 결정 — 도핑 셀의 간격 (0.312 Å⁻¹) 에 맞춘 것 (개정 1 ㅇ)
FLOOR2 = 1.0                                                                     # 진동의 바닥을 이만큼으로 바꿔도 줄이 같아야 한다 (THz · 개정 1 ㅁ)
EOS_EV, STEP_A = 0.02, 1.0                                                       # 부피 한 걸음 (개정 1 ㅅ): 두 부피의 에너지가 상태방정식과 맞아야 하는 폭 · 원자가 이보다 많이 움직이면 다른 배치다
DFT = dict(ecutwfc=52.0, ecutrho=520.0, degauss=0.01, conv_thr=1e-8, mixing_beta=0.3, soft_beta=0.1, electron_maxstep=200, forc_conv_thr=1e-3, etot_conv_thr=1e-5, nstep=200)

PP = {'Li': ('li_pbe_v1.4.uspp.F.UPF', '02cc4b3810e28a43b570277840d9631ca24f634d922928200c047b72c0a86bf5'),       # B 카드와 같은 파일 (지문 = ref_plan.json)
      'S': ('s_pbe_v1.4.uspp.F.UPF', '84ad731864187f416f714e961c3ad2f04dcbf811618e724d277885c18cb470df'),
      'Cl': ('cl_pbe_v1.4.uspp.F.UPF', '5b1ebdea1e5ba743fba0100806206287e1f7f00460c7e6f19791446beaee0655'),
      'P': ('P.pbe-n-rrkjus_psl.1.0.0.UPF', '2d112dfec2e2d9b75a971574d9116aa92249988177791659bbcd2ba15f23c20c')}
TAR_SHA = '4ebfeaa4c9d916c1ac2da6e89ec888fdffce096714f1956db01fea5ec9c9e4f0'     # GBRV all_pbe_UPF_v1.5.tar.gz (금속 일곱을 여기서 꺼낸다)
MASS = {'Li': 6.94, 'P': 30.974, 'S': 32.06, 'Cl': 35.45, 'Zn': 65.38, 'Al': 26.982, 'Ga': 69.723, 'In': 114.818, 'Y': 88.906, 'La': 138.905, 'Ge': 72.630}
RY_EV, BOHR_A, KB, H_EVTHZ = 13.605693122994, 0.529177210903, 8.617333262e-5, 4.135667696e-3
THZ = 15.633302                                                                  # sqrt(eV/Å²/amu) → THz


# ---------------------------------------------------------------- 셀 · 과제 이름
CRYST = ('Li2S', 'beta', 'LiCl')                                 # 기준 결정 — 진동은 한 칸 (화학식 넷) 을 키워서 낸다
REPS = dict(Li2S=(3, 3, 3), LiCl=(3, 3, 3), beta=(3, 2, 1))      # 힘을 받는 셀의 크기 (한 변 13 – 19 Å) · 나머지 (한 변 10.06 Å) 는 2×2×2
SWAP = ('Zn', 'Ge', 'Al', 'La')                                  # ⑨ 를 보는 금속
SWAP2 = ('Zn', 'Ge')                                             # ⑨ 의 둘째 무늬까지 보는 금속 (대조 둘 · 개정 1 ㅈ)
KCHK = ('Zn', 'Ge', 'La')                                        # ⑤ 를 보는 금속
FU = {'Li7': 4, 'host': 4, 'beta': 4, 'LiCl': 1, 'Li2S': 1}      # DFT 셀의 화학식 수
N0, NX, NMAX = 24, 12, 48                                        # 시작 배치: 처음 · 묶음 하나 (더할 때도 하나씩) · 끝


def pair(m):
    return (f'{m}_P', f'{m}_Li')


def cell_info(name):
    """'Zn_P' → (금속, 자리) · 'Li7' · 'host' → (None, None)."""
    m = name.split('_')
    return (m[0], m[1]) if len(m) == 2 else (None, None)


class Stop(RuntimeError):
    """멈추고 묻는다 · 또는 입력이 틀렸다"""


def sha_file(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def sha_txt(t):
    return hashlib.sha256(t.encode('utf-8')).hexdigest()


def canon(o):
    return sha_txt(json.dumps(o, ensure_ascii=False, sort_keys=True, separators=(',', ':')))


def write_json(p, o):
    with open(p + '.tmp', 'w', encoding='utf-8') as fh:
        json.dump(o, fh, ensure_ascii=False, indent=1)
        fh.write('\n')
    os.replace(p + '.tmp', p)


def read_json(p):
    return json.load(open(p, encoding='utf-8'))


def jsonl(p):
    """줄마다 하나 — 끊겨서 반만 쓰인 마지막 줄은 버린다 (가운데가 깨졌으면 Stop)."""
    if not os.path.exists(p):
        return []
    L, out = open(p, encoding='utf-8').read().split('\n'), []

    def bad(x):
        raise Stop(f'{os.path.basename(p)}: 수가 아닌 값 ({x}) 이 있다')
    for i, ln in enumerate(L):
        if not ln:
            continue
        try:
            out.append(json.loads(ln, parse_constant=bad))
        except ValueError:
            if i == len(L) - 1:
                break
            raise Stop(f'{os.path.basename(p)} 의 {i + 1} 째 줄이 깨졌다')
    return out


def add_line(p, o):
    """한 줄 더하기 — 앞이 끊긴 줄로 끝나 있으면 그 꼬리를 잘라 낸 뒤에."""
    s = json.dumps(o, ensure_ascii=False, allow_nan=False)        # 수가 아닌 값은 적지 않고 멈춘다
    if os.path.exists(p):
        with open(p, 'rb+') as fh:
            b = fh.read()
            if b and not b.endswith(b'\n'):
                fh.truncate(b.rfind(b'\n') + 1)
    with open(p, 'a', encoding='utf-8') as fh:
        fh.write(s + '\n')
        fh.flush()
        os.fsync(fh.fileno())


# ---------------------------------------------------------------- 시작 배치 (저장소에서 한 번 만든다)
RMIN = 1.70                                                      # 이보다 가까운 두 자리에는 양이온이 함께 앉지 않는다 (Å · 짝 자리 1.78 Å 은 호스트에서도 함께 찬다)
VOID_LI, VOID_P = 1.9, 2.2                                       # 더 들어갈 Li 의 자리: 호스트의 Li 과 P 에서 이만큼 떨어진 사면체 가운데 (Å)
JIT = 0.05                                                       # 시작 배치를 흔드는 크기 (Å) — 대칭에 묶인 안장점에서 멈추지 않게
BETA_JIT = 0.05                                                  # 카드: β 의 원자를 0.05 Å 안에서 흔든다


def seed_of(name):
    return int(hashlib.sha256(('metal_site ' + name).encode()).hexdigest()[:8], 16)


def jitter(n, name, amp):
    """이름에서 정한 씨앗으로 고르게 흔든 양 (Å · 원자마다 amp 안)."""
    d = np.random.default_rng(seed_of('jitter ' + name)).uniform(-1, 1, (n, 3))
    return amp * d / np.maximum(1.0, np.linalg.norm(d, axis=1))[:, None]


class Host:
    """호스트 셀 — 원자를 우리 차례 (P 넷 · 음이온 스물넷 · Li 스물넷) 로 놓고, 더 들어갈 Li 의 자리와 점전하 행렬을 낸다."""

    def __init__(self, root=REPO):
        from ase.io import read
        from scipy.spatial import Delaunay
        from b2o3_enumerate import ewald_matrix
        p = os.path.join(root, HOST[0])
        if sha_file(p) != HOST[1]:
            raise Stop('호스트 구조의 지문이 다르다')
        a = read(p)
        s, x = np.array(a.get_chemical_symbols()), a.get_positions()
        o = [i for t in ('P', 'S', 'Cl', 'Li') for i in range(len(a)) if s[i] == t]
        self.sym, self.X, self.cell = s[o].tolist(), x[o], a.cell.array
        self.inv = np.linalg.inv(self.cell)
        if Counter(self.sym) != Counter(P=4, S=20, Cl=4, Li=24):
            raise Stop('호스트의 조성이 다르다')
        an = self.X[4:28]
        sh = np.array(list(itertools.product((-1, 0, 1), repeat=3))) @ self.cell
        P = (an[None] + sh[:, None]).reshape(-1, 3)
        f = P @ self.inv
        P = P[((f > -0.45) & (f < 1.45)).all(1)]
        c = np.array([P[t].mean(0) for t in Delaunay(P).simplices])
        g = c @ self.inv
        c = c[((g >= -1e-9) & (g < 1 - 1e-9)).all(1)]
        c = c[np.lexsort(np.round((c @ self.inv) % 1.0, 6).T[::-1])]
        self.V = c[self.dist(c, self.X[:4]).min(1) > VOID_P]     # 양이온이 앉을 수 있는 사면체 자리 (116)
        self.W = self.V[self.dist(self.V, self.X[28:]).min(1) > VOID_LI]                    # 그 가운데 호스트의 Li 에서 떨어진 것 (36)
        v = self.dist(self.V, self.V)
        self.near = (v < RMIN) & ~np.eye(len(v), dtype=bool)
        self.home = self.dist(self.X[28:], self.V).argmin(1)     # 호스트의 Li 이 앉은 자리와 그 짝 (면 하나를 나눠 가진 이웃 · 1.78 Å)
        self.mate = np.array([int(np.where((v[i] > RMIN) & (v[i] < 1.86))[0][0]) for i in self.home])
        self.free_s = [i for i in range(4, 28) if self.sym[i] == 'S' and self.dist(self.X[i:i + 1], self.X[:4]).min() > 3.0]
        self.cl = [i for i in range(4, 28) if self.sym[i] == 'Cl']
        if [len(self.V), len(self.W), len(set(self.home)), len(self.free_s), len(self.cl)] != [116, 36, 24, 4, 4]:
            raise Stop('호스트의 자리 수가 다르다')
        self.M = ewald_matrix(np.vstack([self.X, self.W]), self.cell)
        self.q0 = np.array([5.0] * 4 + [-2.0 if t == 'S' else -1.0 for t in self.sym[4:28]] + [1.0] * 24 + [0.0] * len(self.W))

    def dist(self, A, B):
        f = (np.asarray(A)[:, None] - np.asarray(B)[None]) @ self.inv
        f -= np.round(f)
        return np.linalg.norm(f @ self.cell, axis=-1)

    def e(self, q):
        return float(q @ self.M @ q)

    def all_ways(self, key):
        """그 셀의 배치를 다 세어 점전하 에너지 순으로 → [(에너지, 금속 자리 (P 번호 · Li 번호), 뺀 Li 이나 더한 자리)]."""
        out = []
        if key.endswith('_Li'):
            z = int(key[1])
            for i in range(24):
                q = self.q0.copy()
                q[28 + i] = z
                e0, phi, rest = self.e(q), 2 * self.M @ q, [j for j in range(24) if j != i]
                for c in itertools.combinations(rest, z - 1):
                    ix = 28 + np.array(c)
                    out.append((e0 - phi[ix].sum() + self.M[np.ix_(ix, ix)].sum(), i, c))
        else:
            z = 5 if key == 'Li7' else int(key[1])
            n = 4 if key == 'Li7' else 5 - z
            near = self.dist(self.W, self.W) < VOID_LI
            for ip in range(1 if key == 'Li7' else 4):
                q = self.q0.copy()
                if key == 'Li7':
                    q[4:28] = -2.0
                else:
                    q[ip] = z
                e0, phi = self.e(q), 2 * self.M @ q
                for c in itertools.combinations(range(len(self.W)), n):
                    if any(near[a, b] for a, b in itertools.combinations(c, 2)):
                        continue
                    ix = 52 + np.array(c)
                    out.append((e0 + phi[ix].sum() + self.M[np.ix_(ix, ix)].sum(), ip, c))
        return sorted((round(float(e), 3), i, c) for e, i, c in out)

    def cations(self, key, i, c):
        """배치 → (금속이 바꾼 P 의 번호, 양이온 좌표 — Li 자리 모형이면 금속이 맨 앞)."""
        li = self.X[28:]
        if key.endswith('_Li'):
            return 0, [li[i].tolist()] + [li[j].tolist() for j in range(24) if j != i and j not in c]
        return i, li.tolist() + [self.W[j].tolist() for j in c]

    def draw(self, key, g):
        """고르게 뽑은 배치 하나 — Li 스물넷은 저마다 제 자리나 짝 자리에 (반반), 더 들어갈 것은 남은 사면체에 고르게, 뺄 것과 금속의 자리도 고르게."""
        li = key.endswith('_Li')
        z = 5 if key in ('Li7', 'host') else int(key[1])
        n = {'Li7': 28, 'host': 24}.get(key) or (25 - z if li else 29 - z)
        for _ in range(10000):
            free, occ = np.ones(len(self.V), bool), []
            for i in g.permutation(24):
                if len(occ) == n:
                    break
                w = [self.home[i], self.mate[i]]
                for j in w if g.random() < 0.5 else w[::-1]:
                    if free[j]:
                        occ.append(int(j))
                        free[self.near[j]] = free[j] = False
                        break
            while len(occ) < n and free.any():
                j = int(g.choice(np.where(free)[0]))
                occ.append(j)
                free[self.near[j]] = free[j] = False
            if len(occ) == n:
                occ = [occ[i] for i in g.permutation(n)]         # Li 자리 모형의 금속은 맨 앞
                return (0 if li or key in ('Li7', 'host') else int(g.integers(4))), self.V[occ].tolist()
        raise Stop('겹치지 않는 배치를 못 뽑았다')

    def starts(self, key, n=NMAX):
        """시작 배치 n 개 — 짝수 번 = 점전하 에너지가 낮은 것부터 (같은 에너지는 하나만 · 모자라면 되풀이) · 홀수 번 = 고르게 뽑은 것. 호스트는 0 번이 받은 구조이고 나머지가 고르게 뽑은 것."""
        w = [(0.0, 0, ())] if key == 'host' else self.all_ways(key)
        lo, seen, g = [], set(), np.random.default_rng(seed_of('draw ' + key))
        for again in range(n):
            for x in w:
                if len(lo) < n // 2 and (again or x[0] not in seen):
                    seen.add(x[0])
                    lo.append(x)
        out = []
        for k in range(n):
            if k % 2 == 0 and (k == 0 or key != 'host'):
                e, i, c = lo[k // 2]
                ip, cat = self.cations(key, i, c)
                s = dict(kind='low', e=round(e - w[0][0], 3))
            else:
                ip, cat = self.draw(key, g)
                s = dict(kind='draw')
            out.append(dict(s, ip=ip, cat=np.round(cat, 6).tolist(), jit=np.round(jitter(28 + len(cat), f'{key} {k}', JIT), 6).tolist()))
        return out, len(w), len({x[0] for x in w})

    def swap(self):
        """⑨ — 자유 S 둘과 Cl 둘을 맞바꾸는 서른여섯 가지는 점전하 에너지로 세 무리 (2 · 32 · 2 가지) 다 → [가장 낮은 무리의 하나, 서른둘이 속한 흔한 무리의 하나] (저마다 맞바꿀 짝 둘)."""
        w = []
        for a in itertools.combinations(self.free_s, 2):
            for b in itertools.combinations(self.cl, 2):
                q = self.q0.copy()
                q[list(a)], q[list(b)] = -1.0, -2.0
                w.append((round(self.e(q), 2), [[a[0], b[0]], [a[1], b[1]]]))
        n = Counter(e for e, _ in w)
        if sorted(n.values()) != [2, 2, 32]:
            raise Stop('S 와 Cl 을 바꾸는 무늬의 무리가 셋이 아니다')
        return [next(p for e, p in sorted(w) if e == k) for k in (min(n), max(n, key=n.get))]


def beta_cell(root=REPO):
    """β Li3PS4 (mp-985583) — B 카드가 같은 설정으로 이완한 마지막 구조 → (원자, 좌표, 셀)."""
    t = open(os.path.join(root, REF_OUT, 'Li3PS4_mp-985583', 'scf.out'), encoding='utf-8', errors='replace').read()
    t = t[t.index('Begin final coordinates'):t.index('End final coordinates')]
    L = t.split('\n')
    i = next(k for k, x in enumerate(L) if x.startswith('CELL_PARAMETERS (angstrom)'))
    cell = np.array([[float(x) for x in L[i + 1 + n].split()] for n in range(3)])
    j = next(k for k, x in enumerate(L) if x.startswith('ATOMIC_POSITIONS (crystal)'))
    rows = [x.split() for x in L[j + 1:j + 33]]
    return [r[0] for r in rows], np.array([[float(x) for x in r[1:4]] for r in rows]) @ cell, cell


def fcc_cell(a, n, frac):
    """입방 결정의 n×n×n 셀 — frac = [(원소, 분율 좌표)] (면심 네 점마다)."""
    sym, pos = [], []
    for s in itertools.product(range(n), repeat=3):
        for f in ((0, 0, 0), (0, .5, .5), (.5, 0, .5), (.5, .5, 0)):
            for e, b in frac:
                sym.append(e)
                pos.append([(s[i] + f[i] + b[i]) * a for i in range(3)])
    return dict(sym=sym, pos=np.round(pos, 6).tolist(), cell=(np.eye(3) * a * n).tolist())


def make_cells(h, root=REPO):
    ref = read_json(os.path.join(root, REF[0]))
    if sha_file(os.path.join(root, REF[0])) != REF[1]:
        raise Stop('기준상 판독의 지문이 다르다')
    e = ref['reference_used']['E_eV_per_fu']['Li2S']
    bs, bx, bc = beta_cell(root)
    v = 46.48146                                                 # Li2S 화학식당 부피 (Å³ · 같은 판독의 이완한 셀)
    return dict(cell=h.cell.tolist(), frame_sym=h.sym[:28], frame_pos=np.round(h.X[:28], 6).tolist(), voids=np.round(h.V, 6).tolist(), swap=h.swap(),
                host=dict(sym=h.sym, pos=np.round(h.X + jitter(52, 'host', JIT), 6).tolist(), cell=h.cell.tolist()),
                beta=dict(sym=bs, pos=np.round(bx + jitter(32, 'beta', BETA_JIT), 6).tolist(), cell=bc.tolist()),
                Li2S=fcc_cell((4 * v) ** (1 / 3), 1, [('S', (0, 0, 0)), ('Li', (.25, .25, .25)), ('Li', (.75, .75, .75))]),
                LiCl=fcc_cell(5.15, 1, [('Li', (0, 0, 0)), ('Cl', (.5, 0, 0))]), LiCl_a=5.15,
                Li2S_prim=dict(sym=['S', 'Li', 'Li'], pos=[[k * (4 * v) ** (1 / 3)] * 3 for k in (0.0, 0.25, 0.75)], cell=((np.ones((3, 3)) - np.eye(3)) * (4 * v) ** (1 / 3) / 2).tolist()), Li2S_old_eV=e)


KEYS = ('Li7', 'host', 'q2_P', 'q2_Li', 'q3_P', 'q3_Li', 'q4_P', 'q4_Li')


def key_of(c):
    m, s = cell_info(c)
    return c if m is None else f'q{Q[m]}_{s}'


# ---------------------------------------------------------------- UMA · 이완 · 옮겨 찾기 · 진동
FMAX, FMAX_TIGHT, RELAX_STEPS = 0.01, 0.003, 1500                # eV/Å · 찾기 · 진동을 내기 전 · 걸음 상한
HOP = dict(fmax=0.05, steps=80, maxstep=0.25, gap=1.75, far=1.2, keep=5)     # Li 하나씩 옮기는 찾기 — 이완의 문턱과 걸음 · 빈 자리의 기준 (양이온까지 · 지금 자리에서, Å) · 남길 구조 수
TOUCH = 1.7                                                      # 두 원자가 이보다 가까우면 버린다 (Å) — 겹친 원자에서 모델이 내는 값은 믿을 수 없다 (가장 짧은 결합 P–S 가 2.0)
RUNGS = (823.0, 624.0, 473.0, 358.0, 271.0, 205.0)              # 온도 사다리의 여섯 단 (K · 이웃한 비 1.32)
STIFF = dict(Li=2.5, other=4.0, bond=10.0, side=1.0, reach=2.7)  # 이완을 시작할 때 넣는 뻣뻣함 (eV/Å²) · 결합으로 보는 거리 (Å)
DISP, PUSH_A, PUSH_MAX = 0.01, 0.20, 3                           # 카드: 0.01 Å 씩 밀어 냄 · 허수 방향으로 미는 크기 · 몇 번까지
SAME_THZ = 0.15                                                  # 키운 셀의 Γ 와 작은 셀의 진동수가 이만큼은 같아야 한다 (THz)
P_FREE, V_FAR, FREE_MAX = 0.02, 0.15, 12                          # 진동을 내는 셀 (개정 2): 남겨도 되는 압력 (GPa) · 부피가 이보다 많이 바뀌어야 하면 멈춘다 · 옮기는 횟수
DOOR_EV = 0.002                                                  # 문 앞 확인 — 11 월 gabia 의 UMA 에너지와의 차


def stiff(at):
    """이완을 시작할 때 넣는 헤시안의 어림 (힘을 부르지 않는다): 원자마다의 용수철 (Li 2.5 · 그 밖 4 eV/Å²) + P · 금속과 2.7 Å 안의 음이온을 잇는 용수철 (결합 쪽 10 · 옆 1).
    BFGS 가 주는 처음 값 (모두 70) 은 Li 에게 너무 뻣뻣해서 걸음이 세 배 넘게 든다. 이완의 문턱은 같으니 바뀌는 것은 바닥까지 가는 길의 길이뿐이다."""
    sym, x, cell = at.get_chemical_symbols(), at.get_positions(), at.cell.array
    inv, H = np.linalg.inv(cell), np.diag(np.repeat([STIFF['Li'] if s == 'Li' else STIFF['other'] for s in sym], 3))
    an = [i for i, s in enumerate(sym) if s in ('S', 'Cl')]
    for i in [i for i, s in enumerate(sym) if s not in ('Li', 'S', 'Cl')]:
        d = (x[an] - x[i]) @ inv
        d = (d - np.round(d)) @ cell
        for j, v, r in zip(an, d, np.linalg.norm(d, axis=1)):
            if r < STIFF['reach']:
                k = STIFF['side'] * np.eye(3) + (STIFF['bond'] - STIFF['side']) * np.outer(v, v) / r ** 2
                for a, b, s in ((i, i, 1), (j, j, 1), (i, j, -1), (j, i, -1)):
                    H[3 * a:3 * a + 3, 3 * b:3 * b + 3] += s * k
    return H


def optimize(at, fmax, steps=RELAX_STEPS, maxstep=0.2):
    """이온만 이완 (셀 고정) → (걸음 수, 남은 최대 힘). 큰 셀은 LBFGS (헤시안을 통째로 안 쥔다). 걸음 상한까지 갔으면 걸음을 줄여 한 번 더 한다 (사슬 안의 짧은 이완은 빼고)."""
    from ase.optimize import BFGS, LBFGS
    n = 0
    for ms in (maxstep, maxstep / 4)[:1 if steps < RELAX_STEPS else 2]:
        o = (LBFGS if len(at) > 200 else BFGS)(at, logfile=None, maxstep=ms)
        if len(at) <= 200:
            o.H0 = stiff(at)
        o.run(fmax=fmax, steps=steps)
        n += int(o.get_number_of_steps())
        fm = float(np.linalg.norm(at.get_forces(), axis=1).max())
        if fm < fmax * 1.0001:
            break
    return n, fm


def closest(at):
    """가장 가까운 두 원자의 거리 (Å)."""
    x, inv = at.get_positions(), np.linalg.inv(at.cell.array)
    d = (x[:, None] - x[None]) @ inv
    r = np.linalg.norm((d - np.round(d)) @ at.cell.array, axis=-1)
    return float(r[np.triu_indices(len(x), 1)].min())


def pressure(at):
    """GPa · 누르는 쪽이 + (QE 의 P= 와 같은 부호)."""
    from ase import units
    s = np.asarray(at.get_stress(voigt=True))
    return float(-s[:3].mean() / units.GPa)


def hop(at, seed, voids, frame, moves, T):
    """온도 T 에서 Li 하나를 빈 사면체로 옮기고 이완해 메트로폴리스로 받아들이기를 moves 번 (basin hopping)
    → (낮은 구조 다섯까지 [dict(E, P, fmax, steps, pos)], 받아들인 수, 이완 걸음, 지나온 에너지, 끝난 자리). 금속 · P · 음이온은 손으로 옮기지 않는다 (이완할 때는 다 움직인다)."""
    g, sym = np.random.default_rng(seed), at.get_chemical_symbols()
    cell, inv = at.cell.array, np.linalg.inv(at.cell.array)
    li, cat = [i for i, s in enumerate(sym) if s == 'Li'], [i for i, s in enumerate(sym) if s not in ('S', 'Cl')]
    an = [i for i, s in enumerate(sym) if s in ('S', 'Cl')]
    voids, frame = np.asarray(voids, float), np.asarray(frame, float)

    def mic(d):
        f = d @ inv
        return (f - np.round(f)) @ cell

    def relax(x):
        q = at.copy()
        q.set_positions(x)
        q.calc = at.calc
        k, _ = optimize(q, HOP['fmax'], HOP['steps'], HOP['maxstep'])
        return q.get_positions(), float(q.get_potential_energy()), k, closest(q)
    x, e, n, _ = relax(at.get_positions())
    seen, acc, trace = [(e, x)], 0, [round(e, 4)]
    kT = KB * T
    for _ in range(moves):
        trace.append(trace[-1])
        v = voids + mic(x[an] - frame).mean(0)                   # 뼈대가 통째로 밀린 만큼
        i = int(g.choice(li))
        gap, sx = (np.linalg.norm(mic(v[:, None] - x[a][None]), axis=-1).min(1) for a in ([j for j in cat if j != i], an))
        away = np.linalg.norm(mic(v - x[i]), axis=1)
        ok = np.where((gap > HOP['gap']) & (sx > TOUCH) & (away > HOP['far']))[0]
        u = g.random(2)                                          # 난수는 늘 같은 수만큼 쓴다
        if not len(ok):
            continue
        y = x.copy()
        y[i] = v[ok[int(u[0] * len(ok))]]
        y, f, k, d = relax(y)
        n += k
        if d > TOUCH and (f <= e or u[1] < math.exp(-(f - e) / kT)):
            x, e, acc = y, f, acc + 1
            trace[-1] = round(e, 4)
            if all(abs(e - a) > 0.002 for a, _ in seen):
                seen = sorted(seen + [(e, x)], key=lambda s: s[0])[:HOP['keep']]
    out = []
    for _, y in seen:
        q = at.copy()
        q.set_positions(y)
        q.calc = at.calc
        k, fm = optimize(q, FMAX)
        n += k
        if closest(q) > TOUCH:                                   # 처음 구조와 마저 푼 구조도 본다 — 겹친 원자에서 모델이 내는 낮은 값에 속지 않게
            out.append(dict(E=float(q.get_potential_energy()), P=pressure(q), fmax=fm, steps=k, pos=np.round(q.get_positions(), 6).tolist()))
    if not out:
        raise Stop('옮겨 찾기가 남긴 구조가 모두 원자가 겹친 꼴이다')
    return out, acc, n, trace, x


def hessian(at, reps=(1, 1, 1), disp=DISP):
    """한 칸 (at) 의 원자마다 ±disp 로 밀고, reps 배로 키운 셀에서 받은 힘의 차 → Φ[3N, 칸, 3N] (eV/Å²). 계산기는 at 의 것을 쓴다."""
    big, n, m = at.repeat(reps), len(at), int(np.prod(reps))
    big.calc = at.calc
    x0, H = big.get_positions(), np.empty((3 * n, m, 3 * n))
    for i in range(n):
        for c in range(3):
            f = []
            for sg in (1, -1):
                x = x0.copy()
                x[i, c] += sg * disp
                big.set_positions(x)
                f.append(np.asarray(big.get_forces(), float))
            H[3 * i + c] = -(f[0] - f[1]).reshape(m, 3 * n) / (2 * disp)
    return H


def dynmat(H, reps, masses, q):
    """파수 q (정수 셋 — reps 로 나눈 것) 의 동역학 행렬 (에르미트로 맞춤 · eV/Å²/amu). 키운 셀에 맞는 파수라서 이웃 칸을 어느 쪽으로 세든 같다."""
    R = np.array(list(itertools.product(*(range(r) for r in reps))))
    D = np.tensordot(np.exp(-2j * np.pi * (R / np.array(reps)) @ np.array(q, float)), H, (0, 1))
    w = np.repeat(1 / np.sqrt(masses), 3)
    return 0.5 * (D + D.conj().T) * w[:, None] * w[None]


def thz(w):
    """ω² (eV/Å²/amu) → THz · 허수는 음수로."""
    return np.sign(w) * np.sqrt(np.abs(w)) * THZ


def modes(D, masses):
    """Γ 의 동역학 행렬 → (진동수 THz 3N−3 개, 그 모드의 원자 변위). 셀이 통째로 움직이는 셋은 먼저 덜어 낸다."""
    n, D = len(masses), np.real(D)
    T = np.zeros((3 * n, 3))
    for c in range(3):
        T[c::3, c] = np.sqrt(masses)
    T /= np.linalg.norm(T, axis=0)
    P = np.eye(3 * n) - T @ T.T
    w, v = np.linalg.eigh(P @ D @ P)
    ov = ((T.T @ v) ** 2).sum(0)
    drop = np.argsort(-ov)[:3]
    if ov[drop].min() < 0.99:
        raise Stop('통째로 움직이는 모드 셋을 못 갈랐다')
    k = np.setdiff1d(np.arange(3 * n), drop)
    f, u = thz(w[k]), v[:, k] / np.sqrt(np.repeat(masses, 3))[:, None]
    o = np.argsort(f)
    return f[o], u[:, o].T.reshape(len(k), n, 3)


def bands(H, reps, masses):
    """파수 점마다의 진동수 (THz · 낮은 것부터) — 첫 줄이 Γ (통째로 움직이는 셋을 던 3N−3 개), 나머지는 3N 개씩."""
    return [modes(dynmat(H, reps, masses, q), masses)[0] if not any(q) else thz(np.linalg.eigvalsh(dynmat(H, reps, masses, q))) for q in itertools.product(*(range(r) for r in reps))]


def apart_thz(a, b):
    """같은 모드를 두 셀에서 낸 진동수의 차 (THz · 가장 크게 어긋난 것). 제곱의 차를 두 배의 진동수로 나눈다 — 0.5 THz 아래는 힘의 작은 잡음에도 크게 흔들려서 (0 근처면 부호까지) 0.5 로 나눈다."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    s, f = lambda x: np.sign(x) * x ** 2, np.maximum(IMAG_THZ, np.maximum(np.abs(a), np.abs(b)))
    return float((np.abs(s(a) - s(b)) / (2 * f)).max())


def rest(at, free, v0):
    """이온을 단단히 이완 → (걸음 수, 남은 힘). free 면 압력이 없어질 때까지 셀을 같은 비로 늘이거나 줄여 가며 (모양은 그대로) — 다음 부피는 앞의 두 점을 잇는 곧은 금에서, 처음에는 어림한 탄성률로."""
    n, old = 0, None
    for _ in range(FREE_MAX):
        k, fm = optimize(at, FMAX_TIGHT)
        n += k
        v, p = float(at.get_volume()), pressure(at)
        if not free or abs(p) <= P_FREE:
            return n, fm
        w = v - p * (v - old[0]) / (p - old[1]) if old and (v - old[0]) * (p - old[1]) < 0 else v * (1 + p * 2 / sum(B_GPA))
        old, w = (v, p), min(max(w, 0.9 * v), 1.1 * v)
        if abs(w / v0 - 1) > V_FAR:
            raise Stop(f'압력을 없애려면 부피를 {100 * V_FAR:.0f} % 넘게 바꿔야 한다')
        at.set_cell(at.cell.array * (w / v) ** (1 / 3), scale_atoms=True)
    raise Stop(f'셀을 {FREE_MAX} 번 옮겨도 압력이 안 없어진다')


def vib_task(at, calc, reps, free=False):
    """단단히 이완 (free 면 압력이 없는 부피까지) → 작은 셀의 진동에 0.5 THz 넘는 허수가 있으면 그 방향으로 양쪽에 밀어 이완해 낮은 쪽으로 (많아야 세 번) → 키운 셀에서 받은 힘으로 파수 점마다의 진동수 → 기록할 것."""
    at.calc = calc
    ms = np.array([MASS[s] for s in at.get_chemical_symbols()])
    v0, s0 = float(at.get_volume()), at.get_scaled_positions(wrap=False)
    n, fm = rest(at, free, v0)
    push = []
    for r in range(PUSH_MAX + 1):
        x0 = at.get_positions()
        f, u = modes(dynmat(hessian(at), (1, 1, 1), ms, (0, 0, 0)), ms)
        at.set_positions(x0)
        if f[0] >= -IMAG_THZ or r == PUSH_MAX:
            break
        e0, best = float(at.get_potential_energy()), None
        d = u[0] / np.linalg.norm(u[0], axis=1).max() * PUSH_A
        for sg in (1, -1):
            at.set_positions(x0 + sg * d)
            k, g = optimize(at, FMAX_TIGHT)
            n += k
            e = float(at.get_potential_energy())
            if best is None or e < best[0]:
                best = (e, at.get_positions(), g)
        push.append({'imag_THz': round(float(-f[0]), 3), 'dE_eV': round(best[0] - e0, 4)})
        at.set_positions(best[1])
        fm = best[2]
        if free:
            k, fm = rest(at, free, v0)
            n += k
    e = float(at.get_potential_energy())
    F = bands(hessian(at, reps), reps, ms)
    if apart_thz(F[0], f) > SAME_THZ:                             # 큰 셀의 Γ 는 작은 셀의 진동과 같은 양이다 — 다르면 힘을 내는 쪽이 셀 크기를 탄다
        raise Stop(f'키운 셀의 Γ 진동수가 작은 셀과 {apart_thz(F[0], f):.2f} THz 다르다')
    d = at.get_scaled_positions(wrap=False) - s0
    d = (d - np.round(d)) @ at.cell.array
    far = float(np.linalg.norm(d - np.median(d, axis=0), axis=1).max())
    state = 'unconverged' if fm >= FMAX_TIGHT * 1.0001 else 'ok' if not free else 'imag' if F[0].min() < -IMAG_THZ else 'moved' if far > STEP_A else 'ok'      # 밀 수 있는 것은 셀 안의 모드 (Γ) 뿐이다 — 다른 파수 점의 허수는 세어 적는다 (stand)
    return dict(dict(dV=float(at.get_volume()) / v0 - 1, moved=far) if free else {}, state=state, E=e, P=pressure(at), fmax=fm, steps=n, reps=list(reps), freq_THz=[[round(float(x), 4) for x in b] for b in F], push=push)




# ---------------------------------------------------------------- DFT · 입력 · 출력
MAX_S = 6 * 3600                 # 한 번에 도는 시간 (초) — 넘으면 pw.x 가 스스로 멈추고, 다음 조각이 마지막 구조에서 잇는다
SEG_MAX = 8                      # 한 잡에 쓰는 시간의 상한 (여섯 시간 조각 여덟 개만큼) — 넘으면 멈추고 묻는다
TRY = dict(crash=3, crash_all=10, relax=4, scf=2)                # 다시 하는 횟수 — SCF 하나도 못 끝내고 이어서 끊긴 것 · 끊긴 것 모두 · 걸음 상한이나 BFGS 멈춤 · SCF 가 수렴하지 않은 것
TS_MAX = 1e-5                    # Ry · 부분 점유의 표지 (−TS)
POS_TOL = 1e-4                   # Å · pw.x 가 읽은 좌표 ↔ 입력


PDIR = '../../pseudo'            # 입력이 놓인 자리에서 본 PP 폴더 — 잡도 시작 전 확인도 <실행 폴더>/<무엇>/<잡>/ 에서 돈다 (12-29: 잡에만 한 단 짧은 길이 들어가 첫 잡이 readpp 로 멈췄다)


def qe_input(sym, pos, cell, k, relax, pp, soft=False):
    """pw.x 입력 글 — 카드 3b 의 설정. pp = {원소: 파일}. soft = 앞 조각에서 SCF 가 수렴하지 않았다 — 전하를 섞는 비율만 낮춘다 (수렴한 값은 같다)."""
    el = list(dict.fromkeys(sym))
    n, s = k
    ctl = ["&CONTROL", f"  calculation = '{'relax' if relax else 'scf'}'", "  prefix = 'x'", "  outdir = './tmp'", f"  pseudo_dir = '{PDIR}'",
           "  tstress = .true.", "  tprnfor = .true.", "  disk_io = 'low'", f"  max_seconds = {MAX_S}"]
    if relax:
        ctl += [f"  nstep = {DFT['nstep']}", f"  etot_conv_thr = {DFT['etot_conv_thr']:.1e}", f"  forc_conv_thr = {DFT['forc_conv_thr']:.1e}"]
    sysn = ["/", "&SYSTEM", "  ibrav = 0", f"  nat = {len(sym)}", f"  ntyp = {len(el)}", f"  ecutwfc = {DFT['ecutwfc']}", f"  ecutrho = {DFT['ecutrho']}",
            "  occupations = 'smearing'", "  smearing = 'gaussian'", f"  degauss = {DFT['degauss']}", "  nspin = 1", "  nosym = .true.",
            "/", "&ELECTRONS", f"  conv_thr = {DFT['conv_thr']:.1e}", "  mixing_mode = 'plain'", f"  mixing_beta = {DFT['soft_beta' if soft else 'mixing_beta']}",
            f"  electron_maxstep = {DFT['electron_maxstep']}", "/"]
    ion = ["&IONS", "  ion_dynamics = 'bfgs'", "/"] if relax else []
    L = ctl + sysn + ion + ['ATOMIC_SPECIES'] + [f'  {e} {MASS[e]:.4f} {pp[e]}' for e in el]
    L += ['CELL_PARAMETERS angstrom'] + ['  ' + ' '.join(f'{x:.10f}' for x in v) for v in np.asarray(cell, float)]
    L += ['ATOMIC_POSITIONS angstrom'] + [f'  {e} ' + ' '.join(f'{x:.8f}' for x in p) for e, p in zip(sym, np.asarray(pos, float))]
    L += ['K_POINTS automatic', '  ' + ' '.join(str(x) for x in (*n, *s))]
    return '\n'.join(L) + '\n'


def last_positions(text, nat):
    """이완 출력의 마지막 ATOMIC_POSITIONS (angstrom) → (nat, 3) · 없으면 None. 끊겨서 덜 쓰인 블록은 건너뛴다."""
    out = None
    for m in re.finditer(r'^ATOMIC_POSITIONS \(angstrom\)[ \t]*\n', text, re.M):
        rows = []
        for ln in text[m.end():].split('\n')[:nat]:
            t = ln.split()
            try:
                rows.append([float(x) for x in t[1:4]])
            except ValueError:
                break
            if len(t) < 4:
                break
        if len(rows) == nat and all(len(r) == 3 for r in rows):
            out = rows
    return out


def n_kpts(k):
    """nosym · 시간 뒤집기만 쓴 k 점 수 (자동 격자)."""
    n, s = k
    seen, c = set(), 0
    for i in itertools.product(*(range(x) for x in n)):
        a = tuple((2 * i[j] + s[j]) % (2 * n[j]) for j in range(3))
        if a in seen:
            continue
        seen |= {a, tuple(-x % (2 * n[j]) for j, x in enumerate(a))}
        c += 1
    return c


def judge(text, sym, pos, cell, k, relax, md5):
    """pw.x 출력 한 조각 ↔ 입력 → dict(st = ok · more (이어서) · stop, kind, why, E (eV), P (GPa), fmax (eV/Å), pos, n_scf, wall_s, ts).
    설정이 입력과 다르거나 · PP 가 다르거나 · 부분 점유가 보이면 stop. 끊긴 것 (crash) · SCF 가 수렴하지 않은 것 (scf) · 걸음 상한이나 BFGS 멈춤 (relax) · 시간이나 부탁으로 멈춘 것 (time) 은
    more 이고, 몇 번까지 다시 하는지는 run_job 이 센다. 이완이면 거기까지 간 구조에서 이어진다."""
    import li2s_stage0_run as D
    r = D.parse_qe_relax(text)
    kind = D.classify_relax(r) if relax else None
    out = dict(st='more', kind='crash', why='', E=None, P=None, fmax=None, pos=None, n_scf=len(r['bang_Ry']), wall_s=r['wall_s'], ts=None, ram=r['ram'])

    def stop(w):
        return dict(out, st='stop', why=w)
    broke = 'GPU 메모리가 모자랐다' if r['oom'] else f"QE 오류 {r['error']}" if r['error'] else ''
    if not r['header_done']:
        return dict(out, why=broke or '머리글 전에 끊겼다')
    bad = []
    if r['version'] != '7.4.1' or not r['gpu']:
        bad.append(f"판 {r['version']} · GPU {r['gpu']}")
    if r['nat'] != len(sym) or r['symbols'] != list(sym):
        bad.append('원자')
    elif np.abs(np.asarray(r['positions_A']) - np.asarray(pos)).max() > POS_TOL or np.abs(np.asarray(r['axes_A']) - np.asarray(cell)).max() > POS_TOL:
        bad.append('좌표나 축')
    if r['n_k'] != n_kpts(k):
        bad.append(f"k 점 {r['n_k']} ≠ {n_kpts(k)}")
    for lab, pat, want in (('컷오프', r'kinetic-energy cutoff\s*=\s*([\d.]+)', DFT['ecutwfc']), ('전하 컷오프', r'charge density cutoff\s*=\s*([\d.]+)', DFT['ecutrho']),
                           ('번짐', r'[Gg]aussian smearing, width \(Ry\)=\s*([\d.]+)', DFT['degauss']), ('SCF 문턱', r'scf convergence threshold\s*=\s*([\d.E+-]+)', DFT['conv_thr'])):
        m = re.search(pat, text)
        if not m or abs(float(m.group(1)) - want) > 1e-6 * want:
            bad.append(lab)
    if sorted(re.findall(r'MD5 check sum:\s*([0-9a-f]{32})', text)) != sorted(md5):
        bad.append('PP 지문')
    if bad:
        return stop('입력과 다르다: ' + ' · '.join(bad))
    if relax and kind != 'conv':
        out.update(pos=last_positions(text, len(sym)))
    if r['scf_noconv']:
        return dict(out, kind='scf', why='SCF 가 수렴하지 않았다')
    if broke:
        return dict(out, why=broke)
    if not relax:
        if not (r['job_done'] and len(r['bang_Ry']) == 1 and len(r['forces_Ry_bohr']) == len(sym) and r['P_kbar'] is not None):
            return dict(out, kind='time' if r['stopped'] else 'crash', why='끝나기 전에 끊겼다')
    elif kind != 'conv':
        k, w = {'exhaust': ('relax', '걸음 상한'), 'bfgs_failed': ('relax', 'BFGS 가 멈췄다'), 'stopped': ('time', '시간이 다 됐거나 멈추라고 했다')}.get(kind, ('crash', '끝 표시 없이 끊겼다'))
        return dict(out, kind=k, why=w)
    elif len(r['forces_Ry_bohr']) != len(sym) or r['P_kbar'] is None:
        return stop('끝난 이완에 마지막 힘이나 응력이 없다')
    ts = [abs(float(x)) for x in re.findall(r'smearing contrib\. \(-TS\)\s*=\s*([-\d.]+)\s*Ry', text)]
    if not ts or ts[-1] >= TS_MAX:
        return stop(f'부분 점유가 보인다 (−TS = {ts[-1] if ts else "없음"} Ry)')
    p = last_positions(text, len(sym)) if relax else [list(map(float, x)) for x in pos]
    if p is None:
        return stop('마지막 구조를 못 읽었다')
    return dict(out, st='ok', E=r['bang_Ry'][-1] * RY_EV, P=r['P_kbar'] / 10, fmax=float(np.linalg.norm(r['forces_Ry_bohr'], axis=1).max() * RY_EV / BOHR_A), pos=p, ts=ts[-1])


def bm3(V, E):
    """Birch–Murnaghan 3 차 맞춤 → (V0, E0, B0 GPa, 가장 큰 잔차 eV) — x = V^(−2/3) 의 3 차식."""
    x = np.asarray(V, float) ** (-2 / 3)
    c = np.polyfit(x, np.asarray(E, float), 3)
    d1 = np.polyder(c)
    r = [z.real for z in np.roots(d1) if abs(z.imag) < 1e-12 and np.polyval(np.polyder(d1), z.real) > 0 and x.min() < z.real < x.max()]
    if len(r) != 1:
        raise Stop('부피 곡선의 바닥이 훑은 범위 안에 없다')
    v0 = r[0] ** -1.5
    d2 = np.polyval(np.polyder(d1), r[0]) * (2 / 3 * v0 ** (-5 / 3)) ** 2
    return float(v0), float(np.polyval(c, r[0])), float(v0 * d2 * 160.21766), float(np.abs(np.polyval(c, x) - E).max())


def fvib(freq, T, floor=IMAG_THZ):
    """진동 자유에너지 (eV · 셀 하나 · 양자 식) = 파수 점들의 평균. floor (THz) 아래의 모드는 허수든 실수든 floor 로 둔다 — 허수만 그렇게 하면 진동수가 0 을 지날 때 값이 뛴다.
    Γ 에서 던 병진 셋의 자리는 다른 파수 점들의 가장 낮은 세 모드의 평균으로 채운다."""
    def f(v):
        e = np.maximum(np.asarray(v, float), floor) * H_EVTHZ
        return e / 2 if T == 0 else e / 2 + KB * T * np.log1p(-np.exp(-e / (KB * T)))
    if len(freq) < 2:
        raise Stop('파수 점이 하나뿐이라 병진 셋의 자리를 못 채운다')
    s = [f(v) for v in freq]
    return float(sum(x.sum() for x in s) + np.mean([x[:3].sum() for x in s[1:]])) / len(freq)


def unlike(p):
    """낮은 차례로 놓인 [(E, …)] 에서 앞의 것과 에너지가 ALIKE 안인 것을 뺀다."""
    out = []
    for x in p:
        if all(abs(x[0] - y[0]) > ALIKE for y in out):
            out.append(x)
    return out


class Run:
    """끝난 기록만 들고 있는 그릇 — uma = {과제: 기록} · dft = {잡: 기록} · 규칙."""

    def __init__(self, uma, dft, rules, cost=None, cells=None):
        self.uma, self.dft, self.rules, self.cells = uma, dft, rules, cells
        self.cost, self._F = cost or {}, {}
        self._pool, self._chk, self._search = {}, {}, {}          # 다 끝난 것만 담아 둔다 (기록은 늘기만 한다)

    @property
    def li2s(self):
        """Li2S 의 DFT 에너지 (eV/화학식) — 도핑 셀의 간격에 맞춘 격자로 새로 낸 것."""
        return self.dft['Li2S/p0']['E']

    # ---- UMA 찾기
    def pool(self, c, n, kinds='rh'):
        """시작 배치 n 개까지에서 나온 이완한 구조 → [(E, 번호, 구조의 이름)] 낮은 차례. 이름 = 'Zn_P/r07' (시작 7 의 이완) · 'Zn_P/h003#1' (첫 세대 · 첫 묶음 · 넷째 단의 사슬이 남긴 둘째) ·
        'Zn_P/h212#0' (셋째 세대 · 둘째 묶음 · 첫 단) — 번호 = 뒤 두 자리 (÷ 12 의 몫이 묶음 · 나머지가 단). S 와 Cl 을 바꾼 셀은 x · X (이완) 와 y · Y (사슬)."""
        if (c, n, kinds) in self._pool:
            return self._pool[c, n, kinds]
        out, full = [], True
        for b, k, j in ((b, k, j) for b in kinds for k, j in ([(k, f'{k:02d}') for k in range(n)] if b in 'rxX' else
                                                              [(lo + i, f'{100 * g + lo + i:03d}') for g in range(self.rules['gens']) for lo in range(0, n, NX) for i in range(len(RUNGS))])):
            t = f'{c}/{b}{j}'
            r = self.uma.get(t)
            if r is None:
                full = False
                continue
            if 'q' in r:
                out += [(q['E'], k, f'{t}#{i}') for i, q in enumerate(r['q']) if q['fmax'] < FMAX * 1.0001]
            elif r['state'] == 'ok':
                out.append((r['E'], k, t))
        out.sort()
        if full:
            self._pool[c, n, kinds] = out
        return out

    def chains(self, cells, n, a, b):
        """열린 사다리 — 묶음 (시작 12 개) 마다 세대를 차례로: 온도 여섯 단에 사슬 하나씩 (번호 = 세대 한 자리 + 묶음의 첫 번호 + 단). a → b = 이완 → 사슬의 글자 (r → h · x → y · X → Y)."""
        out = []
        for lo in range(0, n, NX):
            for c in cells:
                for g in range(self.rules['gens']):
                    t = [x for i in range(len(RUNGS)) if (x := f'{c}/{b}{100 * g + lo + i:03d}') not in self.uma]
                    if t:                                        # 이 묶음은 앞 세대가 다 끝나야 다음 세대를 연다
                        out += t
                        break
        return out

    def ladder(self, c, b, lo, g):
        """세대 g 를 시작할 때 단마다 어느 사슬의 끝을 이어받나 → [과제 이름] (높은 온도부터). 앞 세대가 끝난 뒤 이웃한 단 (세대마다 번갈아 짝을 짓는다) 의 배치를 메트로폴리스로 바꾼다."""
        w = [f'{c}/{b}{100 * (g - 1) + lo + i:03d}' for i in range(len(RUNGS))]
        r = np.random.default_rng(seed_of(f'swap {c} {b} {lo} {g}'))
        for i in range((g - 1) % 2, len(RUNGS) - 1, 2):
            u, (x, y) = r.random(), (self.uma[t]['trace'][-1] for t in w[i:i + 2])
            if math.log(u) < (1 / RUNGS[i] - 1 / RUNGS[i + 1]) / KB * (x - y):
                w[i], w[i + 1] = w[i + 1], w[i]
        return w

    def source(self, t):
        """사슬이 출발하는 구조의 이름 — 첫 세대는 그 묶음의 이완한 시작 가운데 낮은 여섯 (가장 낮은 것이 가장 찬 단 · 모자라면 되풀이), 그다음 세대는 바꾸고 난 앞 세대의 끝."""
        c, j = t.split('/')
        a, (g, k) = dict(h='r', y='x', Y='X')[j[0]], divmod(int(j[1:]), 100)
        lo, i = k // NX * NX, k % NX
        if g:
            return self.ladder(c, j[0], lo, g)[i] + '#end'
        p = [x for x in self.pool(c, lo + NX, a) if x[1] >= lo][:len(RUNGS)]
        if not p:
            raise Stop(f'{c}: 시작 {lo} – {lo + NX - 1} 이 하나도 끝까지 이완되지 않았다')
        return p[(len(RUNGS) - 1 - i) % len(p)][2]

    def struct(self, name):
        """구조의 이름 → 기록 dict(sym, pos, E, P)."""
        t, _, i = name.partition('#')
        r = self.uma[t]
        return dict(sym=r['sym'], pos=r['end'], E=r['trace'][-1]) if i == 'end' else dict(r['q'][int(i)], sym=r['sym']) if i else r

    def check1(self, c, n):
        """① 가장 낮은 값을 서로 다른 묶음 둘 (시작 12 개씩 · 저마다의 이완과 사슬) 이 함께 찾았나. gap = 묶음마다의 가장 낮은 값 가운데 둘째 − 첫째."""
        if (c, n) in self._chk:
            return self._chk[c, n]
        low = {}
        for e, k, _ in self.pool(c, n):
            low.setdefault(k // NX, e)                           # 낮은 차례라 처음 나온 것이 그 묶음의 가장 낮은 값
        v, tol = sorted(low.values()), SAME_EV['ref' if c in GCELLS else 'cell']
        gap = v[1] - v[0] if len(v) > 1 else None
        out = dict(ok=gap is not None and gap <= tol, n=n, E0=v[0] if v else None, gap=gap, blocks={k: low[k] - v[0] for k in sorted(low)})
        if (c, n, 'rh') in self._pool:
            self._chk[c, n] = out
        return out

    def search(self, cells):
        """두 자리의 찾기 → (열린 과제, 쓴 시작 수, {셀: ①})."""
        if cells in self._search:
            return ([],) + self._search[cells]                   # 빈 목록은 늘 새것 (받는 쪽이 거기에 더한다)
        n = N0
        while True:
            o = [t for i in range(n) for c in cells if (t := f'{c}/r{i:02d}') not in self.uma] or self.chains(cells, n, 'r', 'h')
            if o:
                return o, n, None
            chk = {c: self.check1(c, n) for c in cells}
            if all(x['ok'] for x in chk.values()) or n >= NMAX:
                self._search[cells] = n, chk
                return [], n, chk
            n += NX

    def lowest(self, c, n):
        """DFT 로 넘길 낮은 구조 셋의 이름 — 가장 낮은 것 · 다른 묶음이 찾은 가장 낮은 것 · 나머지에서 가장 낮은 것 (에너지가 ALIKE 안이면 같은 구조로 본다)."""
        p = self.pool(c, n)
        out = p[:1]
        for other in (True, False):
            out += [x for x in p if (x[1] // NX != p[0][1] // NX or not other) and all(abs(x[0] - y[0]) > ALIKE for y in out)][:1]
        return [x[2] for x in out]

    def vib(self, c):
        """그 셀의 진동 기록들 (낮은 것부터)."""
        return sorted((self.uma[t] for i in range(3) if (t := f'{c}/v{i}') in self.uma), key=lambda r: r['E'])

    def hosts(self, c):
        """⑧ 도핑 구조마다 만든 호스트 (t) 가운데 쓸 수 있는 가장 낮은 것 → [(호스트의 에너지, t 의 이름)] 낮은 차례. 쓸 수 있다 = 이완할 때 Li 이 SAME_A 넘게 안 움직였다 (도핑 셀과 Li 무늬가 같다)."""
        best = {}
        for k in range(NDOP * NPAT):
            r = self.uma.get(t := f'{c}/t{k:02d}')
            if r and r['state'] == 'ok' and r['moved'] <= SAME_A:
                best[k // NPAT] = min(best.get(k // NPAT, (math.inf, '')), (r['E'], t))
        return sorted(best.values())

    def size(self, c):
        """⑧ 그 셀 → dict(tried = 해 본 416 원자의 수, done, dE = E(416) − 7 E(그 호스트) − E(도핑 셀) (압력 보정), moved = 416 원자에서 가장 많이 움직인 거리, 못 재면 None)."""
        p = self.hosts(c)[:SIZE_TRY]
        out = dict(put=p, tried=0, done=not p, dE=None, moved=[])

        def e(r, v):
            return r['E'] - sum(r['P'] ** 2 * v / (2 * b) for b in B_GPA) / len(B_GPA) / 160.21766
        for i, (_, t) in enumerate(p):
            b, h = self.uma.get(f'{c}/b{i}'), self.uma[t]
            if b is None:
                break
            s = self.struct(h['src'])
            d = far(b, s, h)
            out['moved'].append(d)
            out.update(tried=i + 1, done=i + 1 == len(p))
            if b['state'] == 'ok' and d <= SAME_A:
                out.update(done=True, dE=e(b, b['V']) - 7 * e(h, h['V']) - e(s, h['V']))
                break
        return out

    # ---- DFT
    def sp(self, c):
        return sorted((self.dft[j]['E'], i) for i in range(3) if (j := f'{c}/s{i}') in self.dft)

    def final(self, c):
        """이완한 것 가운데 낮은 것 → 기록 · 없으면 None."""
        x = [self.dft[j] for i in range(3) if (j := f'{c}/x{i}') in self.dft]
        return min(x, key=lambda r: r['E']) if x else None

    def E(self, c, B=None, dense=False):
        """셀의 DFT 에너지 (eV/셀) · 압력 보정 −P²V/(2B) (B = None 이면 두 값의 가운데, 0 이면 보정 없이). 부피를 한 걸음 옮긴 셀은 두 부피에서 맞춘 상태방정식의 바닥을 쓴다 (B 를 안 쓴다)."""
        r, w = self.final(c), self.dft.get(c + '/w0')
        e = r['E'] + (self.dft[c + '/kd']['E'] - r['E'] if dense else 0.0)
        if B == 0:
            return e
        if w:
            return e + eos2(r, w)[1] - r['E']
        s = [r['P'] ** 2 * r['V'] / (2 * b) / 160.21766 for b in (B_GPA if B is None else (B,))]
        return e - sum(s) / len(s)

    def shaken(self, c):
        """자유에너지에 쓰는 진동 기록의 이름 — DFT 가 고른 구조를 압력이 없는 부피로 옮겨 낸 것 (개정 2)."""
        return f"{c}/z{0 if c in CRYST else self.final(c)['src']}"

    def F(self, c, T, floor=IMAG_THZ):
        """진동 자유에너지 (eV · 도핑 셀은 셀마다, 그 밖은 화학식마다 — 한 칸에 화학식 넷)."""
        k = (self.shaken(c), T, floor)
        if k not in self._F:
            self._F[k] = fvib(self.uma[k[0]]['freq_THz'], T, floor) / (1 if cell_info(c)[0] else 4)
        return self._F[k]


NDOP, NPAT = 8, 12                                               # ⑧ 호스트를 만들어 보는 도핑 구조의 수 (낮은 것부터) · 구조마다 해 보는 Li 무늬의 수
SIZE_TRY, SAME_A = 3, 1.0                                        # ⑧ 416 원자로 해 보는 후보의 수 · 이보다 많이 움직인 원자가 있으면 다른 배치로 넘어간 것이다 (Å)


def far(b, s, h):
    """416 원자의 구조 b 에서 가장 많이 움직인 원자의 거리 (Å) — 작은 셀의 구조 s 하나와 호스트 h 일곱을 이어 붙인 데서 · 통째로 밀린 것은 뺀다."""
    c = np.eye(3) * (b['V'] ** (1 / 3) / 2)                       # 정육면체
    x = np.vstack([np.asarray(s['pos'])] + [np.asarray(h['pos']) + np.asarray(t) @ c for t in list(itertools.product((0, 1), repeat=3))[1:]])
    d = (np.asarray(b['pos']) - x) @ np.linalg.inv(2 * c)
    d = (d - np.round(d)) @ (2 * c)
    return float(np.linalg.norm(d - np.median(d, axis=0), axis=1).max())


def eos2(a, b):
    """같은 배치를 두 부피에서 이완한 기록 → (V0, E0, B0 GPa, b 의 에너지가 곡선에서 벗어난 양). B' = 4 인 Birch–Murnaghan: P = 3B/2·(x⁷ − x⁵) · E = E0 + 9VB/8·(x² − 1)² · x = (V0/V)^⅓ — 두 압력에서 V0 와 B 를, a 의 에너지에서 E0 를 낸다."""
    va, vb, pa, pb = a['V'], b['V'], a['P'], b['P']
    p = lambda v0, v: (v0 / v) ** (7 / 3) - (v0 / v) ** (5 / 3)
    if abs(vb / va - 1) < 1e-6 or (pa - pb) * (vb - va) <= 0:
        raise Stop('부피를 옮겨도 압력이 거꾸로 바뀌거나 그대로다')
    f = lambda v0: pa * p(v0, vb) - pb * p(v0, va)               # 0 이 되는 V0 — 압력이 0 인 부피
    g = va + pa * (vb - va) / (pa - pb)                          # 곧은 금으로 어림한 자리
    from scipy.optimize import brentq
    for w in (0.03, 0.06, 0.12, 0.2, 0.3):                       # 무른 셀이 많이 늘어나 있으면 (P < 0) 바닥이 곧은 금에서 멀다
        lo, hi = g * (1 - w), g * (1 + w)
        if f(lo) * f(hi) <= 0:
            break
    else:
        raise Stop('두 부피의 압력으로 바닥의 부피를 못 정한다')
    v0 = brentq(f, lo, hi, xtol=1e-9)
    v = va if abs(pa) > abs(pb) else vb
    B = (pa if v == va else pb) / 1.5 / p(v0, v)
    h = lambda q: 9 * v0 * B / 160.21766 / 8 * ((v0 / q) ** (2 / 3) - 1) ** 2
    e0 = a['E'] - h(va)
    return float(v0), float(e0), float(B), float(b['E'] - e0 - h(vb))


def licl(run):
    """LiCl 의 부피 일곱 점 → (V0, E0, B0, 잔차)."""
    j = [run.dft[f'LiCl/p{i}'] for i in range(7)]
    return bm3([x['V'] for x in j], [x['E'] for x in j])


def gauge(run, B=None, dense=False, floor=IMAG_THZ):
    """⑥ 눈금 · ⑥-2 호스트의 ε → 값과 걸린 것."""
    e = {'beta': run.E('beta', B) / FU['beta'], 'Li2S': run.li2s, 'LiCl': licl(run)[1], 'Li7': run.E('Li7', B, dense) / FU['Li7'], 'host': run.E('host', B, dense) / FU['host']}
    X, Xv, eps = {}, {}, {}
    for T in (0, 723, 823):
        f = {c: run.F(c, T, floor) for c in e}
        Xv[T] = f['Li7'] - f['beta'] - 2 * f['Li2S']
        X[T] = e['Li7'] - e['beta'] - 2 * e['Li2S'] + Xv[T]
        if T:
            r = [(e['beta'] + f['beta'] + HIGHT[T]) + (e['Li2S'] + f['Li2S']) + (e['LiCl'] + f['LiCl']) - (e['host'] + f['host'] + x) for x in (y * T / 823.0 for y in COUNT_HOST)]
            u = [x - 0.5 * (X_KAM[T] - X[T]) for x in r]
            eps[T] = dict(raw=sorted(r), lo=min(u), hi=max(u))   # 큰 쪽은 E 에, 작은 쪽은 모자란지 보는 데
    shift = {T: 2 * (X_KAM[T] - X[T]) for T in (723, 823)}
    dv, big = Xv[823] - Xv[0], max(abs(x) for x in shift.values())
    stop = []
    if big > SHIFT_STOP:
        stop.append(f'⑥ 눈금 맞춤이 {big:.2f} eV 로 {SHIFT_STOP} 을 넘는다')
    if abs(dv - DVIB_KAM) > DVIB_TOL:
        stop.append(f'⑥ 진동의 몫이 바뀌는 양이 {dv:+.3f} eV 로 {DVIB_KAM} 에서 {DVIB_TOL} 넘게 다르다')
    add = 2 * max(0.0, EPS_FLOOR - eps[823]['lo'])
    if W_REST + add > W_MAX + 1e-9:
        stop.append(f'눈금만으로 판정 폭 W 가 {W_REST + add:.2f} eV 로 {W_MAX} 을 넘는다')
    return dict(X=X, X_energy=e['Li7'] - e['beta'] - 2 * e['Li2S'], X_vib=Xv, shift=shift, both=big > SHIFT_BOTH, dvib=dv, eps=eps,
                add_W=add, W=W_REST + add, needs_host=any(eps[T]['lo'] <= G_KAM[T] / 2 for T in (723, 823)), stop=stop)


def claims(D, W, E, G):
    """D 하나가 성립시키는 말 → 집합. Li* = 어느 식으로 넣어도 Li 자리 · Li = Li 자리 식에서 Li 자리 · P = P 자리 식에서 P 자리 · P* = 어느 식으로 넣어도 P 자리."""
    s, t = set(), 1e-9                                           # 경계에 놓인 값은 말하지 않는다
    if D > W + E + t:
        s.add('Li*')
    if D > W + t:
        s.add('Li')
    if D < -(W + G) - t:
        s.add('P')
    if D < -(W + 4 * E) - t:
        s.add('P*')
    return s


def line_of(cl):
    """성립한 말의 집합 → 카드 4b 의 줄 번호."""
    return 1 if 'Li*' in cl else 2 if 'Li' in cl else 5 if 'P*' in cl else 4 if 'P' in cl else 3


def swap_dD(run, m):
    """⑨ (S 와 Cl 두 쌍을 바꾼 셀의 D) − (안 바꾼 셀의 D) · UMA 에너지만 → 무늬마다의 값. 같은 시작들 (본 찾기가 쓴 수) 을 같은 길 (이완 → 사다리) 로 찾은 것끼리 견준다."""
    n = run.search(pair(m))[1]
    low = lambda k: [run.pool(c, n, k)[0][0] for c in pair(m)]
    b = low('rh')
    return [(a[0] - a[1]) - (b[0] - b[1]) for a in map(low, ('xy', 'XY')[:2 if m in SWAP2 else 1])]


def swap_far(run, m):
    """⑨ 두 무늬 가운데 더 크게 벗어난 것의 크기 (eV)."""
    return max(map(abs, swap_dD(run, m)))


def size_dD(run, m):
    """⑧ 셀 크기의 몫 = P 자리의 Δ − Li 자리의 Δ (UMA · 압력을 보정한 에너지). 한 자리라도 못 쟀으면 None."""
    a, b = (run.size(c)['dE'] for c in pair(m))
    return None if a is None or b is None else a - b


def metal(run, m, B=None, dense=False, floor=IMAG_THZ, swap=None):
    """금속 하나 → D · 온도의 몫 · 눈금을 맞춘 값 · 줄. B = 두 셀 (P 자리 · Li 자리) 의 부피 탄성률 (None 이면 두 값의 가운데 — 눈금의 셀은 늘 가운데). swap = S 와 Cl 의 무늬마다 D 가 바뀌는 양 (None 이면 UMA 로 잰 것 · 개정 4 의 DFT 값을 넣을 때만 준다)."""
    g = gauge(run, None, dense, floor)
    P, L = pair(m)
    q, (bp, bl) = Q[m], B or (None, None)
    ref = run.E('beta') / FU['beta'] - 4 * run.li2s
    D0 = run.E(P, bp, dense) - run.E(L, bl, dense) + ref
    size = size_dD(run, m)
    used = size is not None and abs(size) > SIZE_EV
    D = D0 + (size if used else 0.0)
    sw = swap if swap is not None else swap_dD(run, m) if m in SWAP else None
    if sw is not None:
        add9 = max(0.0, max(map(abs, sw)) - SWAP_EV)
    else:                                                       # 가운데 셋 — 양 끝 (Al · La) 의 몫 가운데 큰 것
        add9 = max(max(0.0, swap_far(run, x) - SWAP_EV) for x in STAGES['B'])
    W = W_REST + g['add_W'] + add9
    at, cl, one = {}, None, []
    for T in (723, 823):
        v = run.F(P, T, floor) + run.F('beta', T, floor) - run.F(L, T, floor) - 4 * run.F('Li2S', T, floor)
        DT = [D + v + a + HIGHT[T] for a in COUNT[q][T]]        # 배치의 몫의 양 끝 — 두 끝에서 다 성립하는 말만 남긴다
        Ds = [x + g['shift'][T] for x in DT]
        E, G = max(E_MIN, g['eps'][T]['hi'] + E_ADD), G_GAP[T]
        k = [claims(x, W, E, G) & (claims(y, W, E, G) if g['both'] else claims(x, W, E, G)) for x, y in zip(Ds, DT)]
        c = k[0] & k[1]
        cl = c if cl is None else cl & c
        one.append(k)
        at[T] = dict(vib=v, arr=list(COUNT[q][T]), D_T=DT, D_star=Ds, E=E, G=G, claims=sorted(c))
    v0 = run.F(P, 0, floor) + run.F('beta', 0, floor) - run.F(L, 0, floor) - 4 * run.F('Li2S', 0, floor)
    ends = [line_of(one[0][i] & one[1][i]) for i in (0, 1)]      # 끝 하나만 볼 때의 줄 — 둘이 다르면 배치의 몫이 말을 가른다
    return dict(metal=m, q=q, D0=D0, D0_raw=run.E(P, 0, dense) - run.E(L, 0, dense) + run.E('beta', 0) / FU['beta'] - 4 * run.li2s, vib0=v0,
                size=size, size_used=used, swap=sw, W=W, at=at, line=line_of(cl), line_by_end=ends, P_GPa={c: run.final(c)['P'] for c in (P, L)})


def k_dD(run, m):
    """⑤ (3×3×3 단일점의 D) − (2×2×2 의 D)."""
    a, b = (run.dft[c + '/kd']['E'] - run.final(c)['E'] for c in pair(m))
    return a - b


def k_gauge(run):
    """⑤ 눈금의 두 셀 (Li7PS6 · 호스트) 에서 촘촘한 격자가 바꾸는 양 → (맞춤 2·(X_Kam − X) 의 변화, 눈금을 맞춘 ε 의 변화) eV."""
    a, h = ((run.dft[c + '/kd']['E'] - run.final(c)['E']) / FU[c] for c in ('Li7', 'host'))
    return -2 * a, a / 2 - h


GCELLS = ('Li7', 'host', 'beta', 'Li2S', 'LiCl')                 # 눈금에 드는 셀


def stand(r):
    """기록의 지위. 'imag' 는 셀 안의 모드 (Γ) 에 0.5 THz 넘는 허수가 남았을 때뿐이다. 다른 파수 점의 허수는 이웃 셀끼리 어긋나게 흔들리는 것이라 이 셀 안에서는 밀 수 없다 — 수를 적고 0.5 THz 로 센다 (개정 1 ㅁ · 개정 3).
    12-31 의 판은 모든 파수 점을 보고 'imag' 라고 적었다. 그래서 적힌 말을 그대로 믿지 않고 진동수에서 다시 정한다."""
    if r['state'] != 'imag' or min(r['freq_THz'][0]) < -IMAG_THZ:
        return r['state']
    return 'moved' if r['moved'] > STEP_A else 'ok'


def shaky(run, cells):
    """진동의 기록 가운데 못 쓰는 것 → [(부호, 말)]. 찾기의 것 (r h x y) 은 pool 이, 셀 크기의 것 (t b) 은 size 가 거른다."""
    why = dict(imag=f'셀 안에 {IMAG_THZ} THz 넘는 허수 모드가 남는다 (많아야 {PUSH_MAX} 번 민다)', moved=f'부피를 옮기자 원자가 {STEP_A} Å 넘게 움직였다 (다른 배치다)')
    return [('state:' + t, f"{t}: {why.get(stand(r), '이완이 끝까지 가지 않았다')}") for t, r in sorted(run.uma.items()) if t.split('/')[0] in cells and t.split('/')[1][0] in 'vz' and stand(r) != 'ok']


def step_bad(run, c):
    """부피를 한 걸음 옮긴 셀을 쓸 수 있나 → 못 쓰는 까닭 ('' 이면 된다)."""
    a, b = run.final(c), run.dft[c + '/w0']
    try:
        r = eos2(a, b)[3]
    except Stop as e:
        return f'{c}: {e}'
    x = np.asarray(a['pos'], float) * (b['V'] / a['V']) ** (1 / 3)
    d = np.asarray(b['pos'], float) - x
    if cell_info(c)[0] or c in ('Li7', 'host'):                  # 정육면체 셀 — 셀을 건너간 원자를 접는다
        L = b['V'] ** (1 / 3)
        d -= np.round(d / L) * L
    far = float(np.linalg.norm(d - np.median(d, axis=0), axis=1).max())
    return (f"{c}: 부피를 옮긴 뒤에도 압력이 {b['P']:+.1f} GPa 다" if abs(b['P']) > P_MAX else f'{c}: 두 부피의 에너지가 상태방정식에서 {r:+.3f} eV 벗어난다' if abs(r) > EOS_EV else
            f'{c}: 부피를 옮기자 원자가 {far:.1f} Å 움직였다 (다른 배치다)' if far > STEP_A else '')


def step_cells(run, m=None, dense=False):
    """부피를 한 걸음 옮길 셀 — 압력이 2 GPa 를 넘는 것 · (금속이면) B 를 무엇으로 잡느냐에 줄이 갈릴 때는 두 셀 다."""
    if m is None:
        return [c for c in ('Li7', 'host', 'beta') if abs(run.final(c)['P']) > P_GAUGE]
    split = (any(c + '/w0' in run.dft and abs(run.final(c)['P']) <= P_MAX for c in pair(m))      # 줄이 갈려서 하나를 옮겼으면 다른 하나도 옮긴다 (어느 셀부터 했느냐에 달리지 않게)
             or len({metal(run, m, B=b, dense=dense)['line'] for b in itertools.product(B_GPA, repeat=2)}) > 1)
    return [c for c in pair(m) if split or abs(run.final(c)['P']) > P_MAX]


def press_stop(run, cells):
    """④ 부피를 옮긴 셀 가운데 못 쓰는 것 → [(부호, 말)]."""
    return [('4:' + c, '④ ' + w) for c in cells if c + '/w0' in run.dft and (w := step_bad(run, c))]


def strayed(run, c):
    """DFT 가 끝난 구조에서 금속이 넣은 자리를 떠났나 → (참 · 거짓, 말)."""
    f, h = run.final(c), np.asarray(run.cells['frame_pos'], float)
    return left_site(f['sym'], f['pos'], run.cells['cell'], h[4:28], h[:4], c.split('_')[1])


def unfit(run, m):
    """그 금속의 기록 가운데 못 쓰는 것 → 말들. 실행은 이것에서 멈추고, 판독과 대조는 말하지 않는다 — 셋이 같은 것을 본다 (개정 2 ㄴ)."""
    return [x for _, x in shaky(run, pair(m)) + press_stop(run, pair(m))]


def judge_metal(run, m, dense=False, swap=None):
    """판정 → (metal() 의 값, 멈출 까닭). hold = 말하지 않는 까닭 ('' 이면 말한다) — 48 번을 찾아도 두 묶음이 안 맞는 것 · 진동의 바닥을 1.0 THz 로 바꾸면 줄이 달라지는 것 · 금속이 넣은 자리를 떠난 것 (멈추지는 않는다 — 대조와 양 끝이면 다음 걸음이 거기서 묻는다)."""
    r = metal(run, m, dense=dense, swap=swap)
    stop = []
    if r['W'] > W_MAX + 1e-9:
        stop.append(f"{m}: 판정 폭 W 가 {r['W']:.2f} eV 로 {W_MAX} 을 넘는다")
    r['line_floor2'] = metal(run, m, dense=dense, floor=FLOOR2, swap=swap)['line']
    away = [f"{'P' if c.endswith('_P') else 'Li'} 자리에 넣은 것: {how}" for c in pair(m) for gone, how in [strayed(run, c)] if gone]
    bad = unfit(run, m)
    r['hold'] = (f"금속이 넣은 자리에 있지 않다 ({' / '.join(away)})" if away else
                 f"못 쓰는 기록이 있다 ({' / '.join(bad)})" if bad else
                 '찾기를 48 번까지 늘려도 두 묶음의 답이 안 맞는다' if not all(x['ok'] for x in run.search(pair(m))[2].values()) else
                 '진동을 다루는 법에 달렸다' if r['line_floor2'] != r['line'] else '')
    return r, stop


def controls(z, g):
    """⑩ 대조 Zn · Ge (judge_metal 의 값) → 어긋난 것. 두 대조의 차에는 배치의 몫을 두 금속에 같은 법으로 센 것 가운데 차가 가장 작아지는 값을 쓴다."""
    out = [f"⑩ 대조 {r['metal']} 을 판정하지 못했다 ({r['hold']})" for r in (z, g) if r['hold']]
    if z['line'] in (4, 5):
        out.append('⑩ Zn 이 P 자리 쪽 줄에 들었다')
    if g['line'] in (1, 2):
        out.append('⑩ Ge 가 Li 자리 쪽 줄에 들었다')
    d = min((z['at'][T]['D_star'][0] - z['at'][T]['arr'][0]) - (g['at'][T]['D_star'][0] - g['at'][T]['arr'][0]) + COUNT_PAIR[T] for T in (723, 823))
    if d < APART - 1e-9:
        out.append(f'⑩ 두 대조의 D* 가 {d:+.2f} eV 벌어졌다 (Zn − Ge) — {APART:.2f} 보다 작으면 이 눈금으로 금속을 가를 힘이 없다')
    return out


def left_site(sym, pos, cell, pos0, host_p, site):
    """금속이 설계한 자리를 떠났나 → (참 · 거짓, 말). pos0 = 음이온 스물넷의 처음 좌표, host_p = 4b 자리들."""
    inv = np.linalg.inv(cell)

    def mic(d):
        f = d @ inv
        return (f - np.round(f)) @ cell
    m = [i for i, s in enumerate(sym) if s in Q]
    fr = [i for i, s in enumerate(sym) if s in ('S', 'Cl')]
    drift = mic(np.asarray(pos)[fr] - np.asarray(pos0)).mean(0)
    x = np.asarray(pos)[m[0]] - drift
    d = np.linalg.norm(mic(x - np.asarray(host_p)), axis=1)
    if site == 'P':
        return bool(d.min() > 1.0), f'가장 가까운 4b 에서 {d.min():.2f} Å'
    pp = [i for i, s in enumerate(sym) if s == 'P']
    out = max(np.linalg.norm(mic(np.asarray(pos)[i] - drift - np.asarray(host_p)), axis=1).min() for i in pp)
    return bool(d.min() < 1.0 or out > 1.0), f'4b 까지 {d.min():.2f} Å · P 가 움직인 가장 먼 거리 {out:.2f} Å'


# ---------------------------------------------------------------- 입력 폴더 · 실행 폴더
LEN = (0.97, 0.98, 0.99, 1.0, 1.01, 1.02, 1.03)                  # LiCl 의 길이 비 일곱
FILES = ('starts.json', 'cells.json', 'door.json', 'rules.json', 'SHA256SUMS')


def check_sums(d, names=None):
    """SHA256SUMS 와 실제 파일 — 빠지거나 · 남거나 · 다르면 Stop."""
    want = {}
    for ln in open(os.path.join(d, 'SHA256SUMS'), encoding='utf-8'):
        h, n = ln.rstrip('\n').split('  ', 1)
        want[n] = h
    have = {os.path.relpath(os.path.join(a, f), d).replace(os.sep, '/') for a, _, fs in os.walk(d) for f in fs} - {'SHA256SUMS'}
    if have != set(want):
        raise Stop(f'파일이 목록과 다르다: 없음 {sorted(set(want) - have)[:3]} · 남음 {sorted(have - set(want))[:3]}')
    for n, h in want.items():
        if sha_file(os.path.join(d, n)) != h:
            raise Stop(f'{n} 의 지문이 다르다')
    return want


def write_sums(d):
    n = sorted(os.path.relpath(os.path.join(a, f), d).replace(os.sep, '/') for a, _, fs in os.walk(d) for f in fs if f != 'SHA256SUMS')
    with open(os.path.join(d, 'SHA256SUMS'), 'w', encoding='utf-8') as fh:
        fh.write(''.join(f'{sha_file(os.path.join(d, x))}  {x}\n' for x in n))


def load_inp(d):
    check_sums(d)
    return {k: read_json(os.path.join(d, k + '.json')) for k in ('starts', 'cells', 'door', 'rules')}


def dft_dir(R, job):
    return os.path.join(R, 'dft', job.replace('/', '__'))


def load_run(R, inp=None):
    inp = inp or load_inp(os.path.join(R, 'inp'))
    cost = Counter()
    for c in jsonl(os.path.join(R, 'cost.jsonl')):
        cost[c['stage']] += c['s'] / 3600
    uma = {}
    for r in jsonl(os.path.join(R, 'uma.jsonl')):
        if r['task'] in uma:
            raise Stop(f"{r['task']} 의 기록이 둘이다")
        uma[r['task']] = r
    dft = {}
    for r in jsonl(os.path.join(R, 'dft.jsonl')):
        if r['job'] in dft:
            raise Stop(f"{r['job']} 의 기록이 둘이다")
        dft[r['job']] = r
    run = Run(uma, dft, inp['rules'], cost, inp['cells'])
    whole(run)
    return run, inp


def whole(run):
    """기록이 온전한가 (개정 2 ㄴ) — 진동: 늘린 배수 · 파수 점의 수 · 모드의 수 (Γ 는 병진 셋을 뺀 3N − 3) · 낮은 차례 · 수인가. 사다리: 그 단의 온도 · 옮긴 횟수 · 지나온 길의 길이. 하나라도 다르면 Stop."""
    M = run.rules['hop_moves']
    for t, r in run.uma.items():
        c, j = t.split('/')
        if j[0] in 'vz':
            reps, f, n = REPS.get(c, (2, 2, 2)), r['freq_THz'], r['n']
            if list(r['reps']) != list(reps) or [len(x) for x in f] != [3 * n - 3] + [3 * n] * (int(np.prod(reps)) - 1):
                raise Stop(f'{t}: 진동 기록의 배수 · 파수 점 · 모드의 수가 맞지 않는다')
            if any(not all(map(math.isfinite, x)) or x != sorted(x) for x in f):
                raise Stop(f'{t}: 진동수가 낮은 차례가 아니거나 수가 아니다')
        elif j[0] in 'hyY':
            if r['T'] != RUNGS[int(j[1:]) % 100 % NX] or r['moves'] != M or len(r['trace']) != M + 1:
                raise Stop(f'{t}: 사다리 기록의 온도 · 옮긴 횟수 · 길이가 맞지 않는다')


def stage_of(name):
    """셀 이름이나 잡 이름 → 단계 (시간을 어디에 달아 두나). 섞은 셀의 DFT (u) 는 D 에 따로 단다."""
    name, _, j = name.partition('/')
    if j[:1] == 'u':
        return 'D'
    m = cell_info(name)[0]
    return next((s for s, ms in STAGES.items() if m in ms), 'G')


def with_symbols(inp, c, ip, swap=0):
    """그 셀의 원자 이름 — 차례: 4b 넷 · 음이온 스물넷 · (Li 자리 모형이면 금속) · Li."""
    m, site = cell_info(c)
    fr = list(inp['cells']['frame_sym'])
    if c == 'Li7':
        fr = ['S' if s == 'Cl' else s for s in fr]
    if swap:                                                     # 1 · 2 = 첫 무늬 · 둘째 무늬
        for a, b in inp['cells']['swap'][swap - 1]:
            fr[a], fr[b] = fr[b], fr[a]
    if site == 'P':
        fr[ip] = m
    n = {'Li7': 28, 'host': 24}.get(c) or (24 + 5 - Q[m] if site == 'P' else 24 - Q[m])
    return fr + ([m] if site == 'Li' else []) + ['Li'] * n


def start_of(inp, c, k, swap=0):
    """시작 배치 k → (원자 이름, 좌표). 좌표 = 뼈대 + 양이온 (이미 흔들어 둔 것)."""
    s = inp['starts'][key_of(c)][k]
    sym = with_symbols(inp, c, s['ip'], swap)
    pos = np.asarray(inp['cells']['frame_pos'] + s['cat'], float) + np.asarray(s['jit'], float)
    if len(sym) != len(pos):
        raise Stop(f'{c} 시작 {k} 의 원자 수가 맞지 않는다')
    return sym, pos


# ---------------------------------------------------------------- 다음에 할 일
def uma_gauge(run):
    """눈금에 드는 UMA 과제 — Li7PS6 과 호스트는 저마다 배치를 찾는다 (한 셀이 모자라도 다른 셀에 더 주지 않는다 — 견주는 두 자리가 아니다)."""
    o, chk = [], {}
    for c in ('Li7', 'host'):
        a, n, k = run.search((c,))
        o += a or [f'{c}/{x}' for x in [f'v{i}' for i in range(len(run.lowest(c, n)))] if f'{c}/{x}' not in run.uma]
        chk.update(k or {})
    return o + [c + '/v0' for c in CRYST if c + '/v0' not in run.uma], chk


def uma_metal(run, m):
    """금속 하나의 UMA 과제 — 찾기 → 진동 → 416 원자 → S/Cl 을 바꾼 셀."""
    o, n, chk = run.search(pair(m))
    if o:
        return o, None
    for c in pair(m):
        o += [f'{c}/{x}' for x in [f'v{i}' for i in range(len(run.lowest(c, n)))] if f'{c}/{x}' not in run.uma]
    if o:
        return o, chk
    o = [t for c in pair(m) for t in size_open(run, c, n)]
    for a, b in ('xy', 'XY')[:(m in SWAP) + (m in SWAP2)]:
        x = [f'{c}/{a}{i:02d}' for i in range(n) for c in pair(m) if f'{c}/{a}{i:02d}' not in run.uma]
        o += x or run.chains(pair(m), n, a, b)
    return o, chk


def size_open(run, c, n):
    """⑧ 그 셀에 남은 과제 — 낮은 도핑 구조 여덟에서 만든 호스트 (t · 무늬 열둘씩) → 호스트가 낮은 것부터 416 원자로 (b · Li 이 다른 배치로 넘어가면 다음 후보 · 셋까지)."""
    o = [f'{c}/t{i:02d}' for i in range(NPAT * len(unlike(run.pool(c, n))[:NDOP])) if f'{c}/t{i:02d}' not in run.uma]
    return o or ([] if run.size(c)['done'] else [f"{c}/b{run.size(c)['tried']}"])


def dft_open(run, c, dense):
    """그 셀에 남은 DFT 잡 하나 (차례대로) · 없으면 None."""
    if c in ('LiCl', 'Li2S'):
        return next((f'{c}/p{i}' for i in range(7 if c == 'LiCl' else 1) if f'{c}/p{i}' not in run.dft), None)
    if c == 'beta':
        o = next((j for j in ('beta/x0', 'beta/x1') if j not in run.dft), None)
        if o:
            return o
    else:
        n = len(run.vib(c))
        for i in range(n):
            if f'{c}/s{i}' not in run.dft:
                return f'{c}/s{i}'
        s = run.sp(c)
        if f'{c}/x0' not in run.dft:
            return f'{c}/x0'
        if len(s) > 1 and s[1][0] - s[0][0] <= SECOND_EV and f'{c}/x1' not in run.dft:
            return f'{c}/x1'
    if c != 'beta' and (dense or c in ('Li7', 'host') or cell_info(c)[0] in KCHK) and f'{c}/kd' not in run.dft:
        return f'{c}/kd'
    return None


def mix_jobs():
    """섞은 셀의 DFT 잡 여덟 — 금속마다 두 자리 × 두 무늬. 먼저 알고 싶은 Ge 부터."""
    return [f'{c}/u{k}' for m in reversed(STAGES['A']) for c in pair(m) for k in (1, 2)]


def mix_src(run, c, k):
    """S 와 Cl 을 맞바꾼 무늬 k (1 · 2) 에서 UMA 로 찾은 가장 낮은 배치의 이름 — ⑨ 가 UMA 로 견준 그 구조다."""
    return run.pool(c, run.search(pair(cell_info(c)[0]))[1], ('xy', 'XY')[k - 1])[0][2]


def need_dense(run):
    """⑤ 가 걸렸나 — 눈금이나 잰 금속 가운데 하나라도 0.02 eV 를 넘으면 모든 셀을 촘촘한 격자로."""
    if all(c + '/kd' in run.dft for c in ('Li7', 'host')) and max(map(abs, k_gauge(run))) > K_EV:
        return True
    return any(all(c + '/kd' in run.dft for c in pair(m)) and abs(k_dD(run, m)) > K_EV for m in KCHK)


def freed(run, cells):
    """DFT 가 고른 구조를 압력이 없는 부피로 옮겨 낼 진동 가운데 아직 없는 것 (개정 2)."""
    return [t for c in cells if (t := run.shaken(c)) not in run.uma]


def next_step(run):
    """→ (종류, 내용, 단계). 종류 = UMA (과제들) · DFT (잡) · STOP ([(부호, 말)]) · END (말).
    rules.json 의 allow 에 적힌 부호의 멈춤은 지나간다 (사용자가 정한 뒤에만 적는다)."""
    allow = set(run.rules.get('allow', []))
    dense = need_dense(run)

    def stop(items):
        return [x for x in items if x[0] not in allow]

    def capped(kind, what, st):
        a, t = run.cost.get('G', 0) + run.cost.get('A', 0), sum(run.cost.values())
        s = []
        if t >= CAP_ALL - CLOSE_H:
            s.append(('cap_all', f'GPU 시간이 모두 {t:.1f} 시간으로 상한 {CAP_ALL:.0f} 에 닿았다'))
        if st in 'GA' and a >= CAP_A - CLOSE_H:
            s.append(('cap_A', f'눈금과 대조에 쓴 GPU 시간이 {a:.1f} 시간으로 상한 {CAP_A:.0f} 에 닿았다'))
        if st == 'D' and run.cost.get('D', 0) >= CAP_MIX - CLOSE_H:
            s.append(('cap_mix', f"섞은 셀에 쓴 GPU 시간이 {run.cost['D']:.1f} 시간으로 상한 {CAP_MIX:.0f} 에 닿았다"))
        s = stop(s)
        return ('STOP', s, st) if s else (kind, what, st)

    # 눈금
    j = dft_open(run, 'LiCl', False) or dft_open(run, 'Li2S', False)
    if j:
        return capped('DFT', j, 'G')
    o, chk = uma_gauge(run)
    if o:
        return capped('UMA', o, 'G')
    s = stop([(f'1:{c}', f'① {w} 의 가장 낮은 배치가 48 번 안에 자리 잡지 않았다') for c, w in (('Li7', 'Li7PS6'), ('host', '호스트')) if not chk[c]['ok']])
    if s:
        return 'STOP', s, 'G'
    s = stop(shaky(run, GCELLS))
    if s:
        return 'STOP', s, 'G'
    for c in ('Li7', 'host', 'beta'):
        j = dft_open(run, c, dense)
        if j:
            return capped('DFT', j, 'G')
    o = freed(run, GCELLS)                                       # 못 쓰는 것이 나오면 다음에 물을 때 위의 shaky 가 멈춘다
    if o:
        return capped('UMA', o, 'G')
    w = step_cells(run)
    j = next((c + '/w0' for c in w if c + '/w0' not in run.dft), None)
    if j:
        return capped('DFT', j, 'G')
    s = stop(press_stop(run, w)) or stop([('6', x) for x in gauge(run, dense=dense)['stop']]) or stop([('gauge', '눈금 단계가 끝났다 — 눈금의 값과 굳힌 W · E 를 보이고 확인받은 뒤에 금속으로 간다')])
    if s:
        return 'STOP', s, 'G'
    lines = {}
    for st, ms in STAGES.items():
        if st == 'B':                                            # 대조까지만 하고 늘 멈춘다 (개정 2 ㄷ)
            s = stop([('pair', '대조 Zn · Ge 가 끝났다 — 두 금속의 값과 줄을 보이고 확인받은 뒤에 다음 금속으로 간다')])
            if s:
                return 'STOP', s, 'A'
        if st == 'C' and (None in (lines['Al'], lines['La']) or lines['Al'] == lines['La']):
            s = stop([('same_line', ('Al 과 La 가운데 판정하지 못한 것이 있다' if None in (lines['Al'], lines['La']) else f"Al 과 La 가 같은 줄 (줄 {lines['Al']}) 에 들었다") + ' — 가운데 셋을 할지 묻는다')])
            if s:
                return 'STOP', s, st
        for m in ms:
            o = uma_metal(run, m)[0]
            if o:
                return capped('UMA', o, st)
        s = stop([x for m in ms for x in shaky(run, pair(m))])
        if s:
            return 'STOP', s, st
        for m in ms:
            for c in pair(m):
                j = dft_open(run, c, dense)
                if j:
                    return capped('DFT', j, st)
        o = freed(run, [c for m in ms for c in pair(m)])
        if o:
            return capped('UMA', o, st)
        bad = []
        for m in ms:
            j = next((c + '/w0' for c in step_cells(run, m, dense) if c + '/w0' not in run.dft), None)
            if j:
                s = stop([('4n', f"④ 부피를 옮겨야 하는 셀이 {STEP_N} 개를 넘는다 (다음은 {j.split('/')[0]})")]) if sum(x.endswith('/w0') for x in run.dft) >= STEP_N else []
                return ('STOP', s, st) if s else capped('DFT', j, st)
            bad += press_stop(run, pair(m))
        bad = stop(bad)
        if bad:
            return 'STOP', bad, st
        if st == 'A' and MIX in allow:                           # 개정 4 — 판정으로 가지 않고 S 와 Cl 을 섞은 셀을 DFT 로 본 뒤 끝낸다
            j = next((x for x in mix_jobs() if x not in run.dft), None)
            return capped('DFT', j, 'D') if j else ('END', 'S 와 Cl 을 섞은 셀 여덟이 다 끝났다', 'D')
        J = {m: judge_metal(run, m, dense) for m in ms}
        for m, (r, w) in J.items():
            lines[m] = None if r['hold'] else r['line']
            bad += [('W:' + m, x) for x in w]
        if st == 'A':
            bad += [('10', x) for x in controls(J['Zn'][0], J['Ge'][0])]
        bad = stop(bad)
        if bad:
            return 'STOP', bad, st
    R = {m: metal(run, m, dense=dense) for m in Q}
    late = [m for m, r in R.items() if r['size_used'] and line_without_size(run, m, dense) != r['line']]
    say = [f"판정이 셀 크기에 달린 금속: {', '.join(late)} (크기의 몫은 UMA 로만 쟀다)"] * bool(late)
    half = [m for m, r in R.items() if r['line_by_end'][0] != r['line_by_end'][1]]
    say += [f"Li 배치의 몫이 정해지면 줄이 달라질 수 있는 금속: {', '.join(half)} (이 몫을 따로 잴지는 새로 묻는다)"] * bool(half)
    return 'END', ' · '.join(['다 끝났다'] + say), 'C'


def line_without_size(run, m, dense):
    """셀 크기의 몫을 넣지 않았을 때의 줄."""
    global SIZE_EV
    old, SIZE_EV = SIZE_EV, 1e9
    try:
        return metal(run, m, dense=dense)['line']
    finally:
        SIZE_EV = old


# ---------------------------------------------------------------- UMA 과제 하나
def atoms(sym, pos, cell):
    from ase import Atoms
    return Atoms(list(sym), positions=np.asarray(pos, float), cell=np.asarray(cell, float), pbc=True)


def uma_job(run, inp, t):
    """과제의 시작 구조 — 일꾼에게 넘길 것 전부 (기록을 보는 것은 여기까지)."""
    c, j = t.split('/')
    k, J = int(j[1:]), dict(task=t, cell=inp['cells']['cell'], out={'task': t})
    if j[0] in 'rxX':
        J['sym'], J['pos'] = start_of(inp, c, k, 'rxX'.index(j[0]))
    elif j[0] in 'hyY':
        src = run.source(t)
        r = run.struct(src)
        J.update(sym=r['sym'], pos=r['pos'], moves=run.rules['hop_moves'], T=RUNGS[k % 100 % NX], voids=inp['cells']['voids'], frame=inp['cells']['frame_pos'][4:])
        J['out']['src'] = src
    elif j[0] == 'v':
        J['reps'] = REPS.get(c, (2, 2, 2))
        if c in CRYST:
            x = crystal(inp, run, c)
            J.update(sym=x['sym'], pos=x['pos'], cell=x['cell'])
        else:
            src = run.lowest(c, run.search((c,) if c in ('Li7', 'host') else pair(cell_info(c)[0]))[1])[k]
            r = run.struct(src)
            J.update(sym=r['sym'], pos=r['pos'])
            J['out']['src'] = src
    elif j[0] == 'z':                                            # 단단히 이완한 그 구조에서 — 셀은 UMA 의 압력이 없는 부피로 옮긴다
        r = run.uma[f'{c}/v{k}']
        J.update(reps=REPS.get(c, (2, 2, 2)), sym=r['sym'], pos=r['pos'])
        if c in CRYST:
            J['cell'] = crystal(inp, run, c)['cell']
        J['out']['src'] = f'{c}/v{k}'
    elif j[0] == 'b':
        t0, c0 = run.size(c)['put'][k][1], np.asarray(inp['cells']['cell'], float)
        h = run.uma[t0]
        v = run.struct(h['src'])
        J.update(sym=list(v['sym']), pos=np.asarray(v['pos'], float), cell=(2 * c0).tolist())
        for s in list(itertools.product((0, 1), repeat=3))[1:]:
            J['sym'] = J['sym'] + list(h['sym'])
            J['pos'] = np.vstack([J['pos'], np.asarray(h['pos']) + np.asarray(s) @ c0])
        J['out']['src'] = t0
    elif j[0] == 't':
        src = unlike(run.pool(c, run.search(pair(cell_info(c)[0]))[1]))[k // NPAT][2]
        w = twins(inp['cells'], run.struct(src), c, NPAT)
        sym, pos = w[k % NPAT % len(w)]
        J.update(sym=sym, pos=pos)
        J['out']['src'] = src
    else:
        raise Stop(f'모르는 과제 {t}')
    return dict(J, sym=list(J['sym']), pos=np.asarray(J['pos'], float).tolist())


def uma_work(J, calc):
    """시작 구조 → 이완 · 사슬 · 진동 → 기록 (다른 기록을 안 본다 — 일꾼 여럿이 나눠 해도 답이 같다)."""
    t0, j, out = time.time(), J['task'].split('/')[1], dict(J['out'])
    at = atoms(J['sym'], J['pos'], J['cell'])
    at.calc = calc
    pos = None
    if j[0] in 'vz':
        out.update(vib_task(at, calc, J['reps'], j[0] == 'z'))
    elif j[0] in 'hyY':
        q, acc, n, tr, end = hop(at, seed_of(J['task']), J['voids'], J['frame'], J['moves'], J['T'])
        b = min(q, key=lambda x: x['E'])
        out.update(moves=J['moves'], T=J['T'], accepted=acc, trace=tr, end=np.round(end, 6).tolist(), state='ok', E=b['E'], P=b['P'], fmax=b['fmax'], steps=n, q=q)
        pos = b['pos']
    else:
        n, fm = optimize(at, FMAX)
        out.update(state='unconverged' if fm >= FMAX * 1.0001 else 'overlap' if closest(at) <= TOUCH else 'ok', E=float(at.get_potential_energy()), P=pressure(at), fmax=fm, steps=n)
        if j[0] == 't':                                          # 시작한 자리에서 가장 많이 움직인 원자 (통째로 밀린 것은 뺀다)
            d = (at.get_positions() - np.asarray(J['pos'])) @ np.linalg.inv(at.cell.array)
            d = (d - np.round(d)) @ at.cell.array
            out['moved'] = float(np.linalg.norm(d - np.median(d, axis=0), axis=1).max())
    if not (math.isfinite(out['E']) and math.isfinite(out['fmax'])):
        raise Stop(f"{J['task']}: 에너지나 힘이 수가 아니다")
    out.update(n=len(at), V=float(at.get_volume()), sym=J['sym'], pos=pos or np.round(at.get_positions(), 6).tolist(), wall_s=round(time.time() - t0, 1))
    return out


def twins(cells, s, c, n):
    """⑧ 도핑 구조 s 에서 금속만 빼고 전하를 맞춘 호스트의 시작 구조 — 점전하 에너지가 낮은 n 개 → [(원자 이름, 좌표)]. 이웃 칸의 Li 무늬가 도핑 셀과 같아야 416 원자로 이을 때 이음새가 안 생긴다.
    P 자리: 금속을 P 로 되돌리고 더 든 Li (5 − q) 개를 뺀다. Li 자리: 금속을 Li 로 되돌리고 빈 사면체에 Li (q − 1) 개를 놓는다."""
    from b2o3_enumerate import ewald_matrix
    m, site = cell_info(c)
    sym, x = list(s['sym']), np.asarray(s['pos'], float)
    cell, im = np.asarray(cells['cell'], float), sym.index(m)
    inv = np.linalg.inv(cell)

    def mic(d):
        f = d @ inv
        return (f - np.round(f)) @ cell
    fr = ['P' if i == im else sym[i] for i in range(28)]
    li = [i for i in range(len(sym)) if sym[i] == 'Li'] + ([im] if site == 'Li' else [])
    X, k, sg = np.vstack([x[:28], x[li]]), 5 - Q[m], -1
    if site == 'Li':
        v = np.asarray(cells['voids'], float) + mic(x[4:28] - np.asarray(cells['frame_pos'], float)[4:28]).mean(0)
        gap, sx = (np.linalg.norm(mic(v[:, None] - a[None]), axis=-1).min(1) for a in (np.vstack([X[:4], X[28:]]), X[4:28]))
        X, k, sg = np.vstack([X, v[(gap > HOP['gap']) & (sx > TOUCH)]]), Q[m] - 1, 1
    n0 = 28 + len(li)
    q = np.array([dict(P=5.0, S=-2.0, Cl=-1.0)[e] for e in fr] + [1.0] * len(li) + [0.0] * (len(X) - n0))
    M = ewald_matrix(X, cell)
    w = np.array(list(itertools.combinations(range(28, n0) if sg < 0 else range(n0, len(X)), k)))
    if not len(w):
        raise Stop(f'{c}: 호스트로 되돌릴 Li 자리가 모자란다')
    e = sg * 2 * (M @ q)[w].sum(1) + M[w[:, :, None], w[:, None, :]].sum((1, 2))
    out = []
    for i in np.lexsort((np.arange(len(w)), np.round(e, 6)))[:n]:
        o = [j for j in range(28, n0) if sg > 0 or j not in w[i]] + (w[i].tolist() if sg > 0 else [])
        out.append((fr + ['Li'] * 24, X[list(range(28)) + o]))
    return out


def do_uma(run, inp, calc, t):
    """과제 하나를 여기서 한다."""
    return uma_work(uma_job(run, inp, t), calc)


def crystal(inp, run, c):
    """결정 · 호스트의 시작 구조 (UMA 셀)."""
    x = inp['cells'][c]
    if c != 'LiCl':
        return x
    a = (4 * licl(run)[0]) ** (1 / 3)                            # DFT 로 낸 부피
    s = a / x['cell'][0][0]
    return dict(sym=x['sym'], pos=(np.asarray(x['pos']) * s).tolist(), cell=(np.asarray(x['cell']) * s).tolist())


# ---------------------------------------------------------------- DFT 잡 하나
def job_def(run, inp, job):
    """잡 이름 → dict(sym, pos, cell, k, relax, src)."""
    c, j = job.split('/')
    cell = inp['cells']['cell']
    if c == 'LiCl':
        a = inp['cells']['LiCl_a'] * LEN[int(j[1:])]
        return dict(sym=['Li', 'Cl'], pos=[[0.0, 0.0, 0.0], [a / 2] * 3], cell=[[0, a / 2, a / 2], [a / 2, 0, a / 2], [a / 2, a / 2, 0]], k=K_REF['LiCl'], relax=False, src=None)
    if c == 'Li2S':
        x = inp['cells']['Li2S_prim']
        return dict(sym=x['sym'], pos=x['pos'], cell=x['cell'], k=K_REF['Li2S'], relax=False, src=None)
    if j == 'kd':
        f = run.final(c)
        return dict(sym=f['sym'], pos=f['pos'], cell=cell, k=K_DENSE, relax=False, src=f['src'])
    if j == 'w0':                                                # 부피를 V(1 + P/B) 로 한 걸음 — 구조를 그대로 늘리거나 줄여서 이온만 다시 이완한다 (다섯 점 대신 · 개정 1 ㅅ)
        f = run.final(c)
        s = (1 + f['P'] * 2 / sum(B_GPA)) ** (1 / 3)
        x = inp['cells']['beta']['cell'] if c == 'beta' else cell
        return dict(sym=f['sym'], pos=(np.asarray(f['pos'], float) * s).tolist(), cell=(np.asarray(x, float) * s).tolist(), k=K_REF['beta'] if c == 'beta' else K_MAIN, relax=True, src=f['src'])
    if c == 'beta':
        x = inp['cells']['beta'] if j == 'x0' else run.uma['beta/v0']
        return dict(sym=x['sym'], pos=x['pos'], cell=inp['cells']['beta']['cell'], k=K_REF['beta'], relax=True, src=None)
    if j[0] == 'u':                                              # S 와 Cl 을 두 쌍 맞바꾼 무늬 (개정 4) — 같은 셀 · 같은 설정으로 이온만 이완한다
        src = mix_src(run, c, int(j[1:]))
        v = run.struct(src)
        return dict(sym=v['sym'], pos=v['pos'], cell=cell, k=K_MAIN, relax=True, src=src)
    i = int(j[1:]) if j[0] == 's' else run.sp(c)[int(j[1:])][1]
    v = run.uma[f'{c}/v{i}']
    return dict(sym=v['sym'], pos=v['pos'], cell=cell, k=K_MAIN, relax=j[0] == 'x', src=i)


def segments(d):
    """끝난 조각의 (입력, 출력) 이름 — 차례대로 · 마지막은 지금 것."""
    n = len([x for x in os.listdir(d) if re.fullmatch(r'x\.out\.\d+', x)]) if os.path.isdir(d) else 0
    out = [(f'x.in.{i + 1}', f'x.out.{i + 1}') for i in range(n)]
    return out + ([('x.in', 'x.out')] if os.path.exists(os.path.join(d, 'x.out')) else [])


def read_in(text):
    """우리 입력 → (원자 이름, 좌표, 셀)."""
    L = text.split('\n')
    nat = int(re.search(r'nat = (\d+)', text).group(1))
    i, k = L.index('CELL_PARAMETERS angstrom'), L.index('ATOMIC_POSITIONS angstrom')
    rows = [x.split() for x in L[k + 1:k + 1 + nat]]
    return [r[0] for r in rows], [[float(x) for x in r[1:]] for r in rows], [[float(x) for x in L[i + 1 + n].split()] for n in range(3)]


def run_job(R, inp, run, job):
    """잡의 출력들을 읽어 → (상태, 까닭, 기록 또는 None, 다음 입력의 (좌표, soft)). 상태 = ok · new · more · stop.
    끊기면 거기까지 간 구조에서 이어서 한다. SCF 가 수렴하지 않으면 섞는 비율을 한 번 낮춘다. 되풀이가 TRY 나 시간의 상한에 닿으면 stop."""
    d, D = dft_dir(R, job), job_def(run, inp, job)
    pp = read_json(os.path.join(R, 'run.json'))['pp']
    md5 = [pp[e]['md5'] for e in dict.fromkeys(D['sym'])]
    S, pos, scf, wall, last, seen, dry = segments(d), D['pos'], 0, 0.0, {}, Counter(), 0
    for a, b in S:
        it, ot = (open(os.path.join(d, x), encoding='utf-8', errors='replace').read() for x in (a, b))
        want = qe_input(D['sym'], pos, D['cell'], D['k'], D['relax'], {e: pp[e]['file'] for e in pp}, soft=seen['scf'] > 0)
        if it != want:
            return 'stop', f'{job}: {a} 가 지금 규칙으로 다시 만든 입력과 다르다', None, None
        last = judge(ot, *(read_in(it)), D['k'], D['relax'], md5)
        scf, wall = scf + last['n_scf'], wall + (last['wall_s'] or 0)
        if last['st'] == 'stop':
            return 'stop', f"{job}: {last['why']}", None, None
        if last['st'] == 'ok':
            rec = dict(job=job, E=last['E'], P=last['P'], V=float(abs(np.linalg.det(D['cell']))), fmax=last['fmax'], ts=last['ts'], src=D['src'], sym=D['sym'],
                       pos=np.round(last['pos'], 6).tolist(), n_scf=scf, wall_s=wall, ram=last['ram'], tries=dict(seen), segs=[sha_file(os.path.join(d, y)) for x in S for y in x])
            return 'ok', '', rec, None
        seen[last['kind']] += 1
        dry = 0 if last['n_scf'] else dry + (last['kind'] == 'crash')
        if D['relax'] and last['pos'] is not None:
            pos = np.round(last['pos'], 8).tolist()
    end = (f'시간을 {wall / 3600:.0f} 시간 쓰고도 끝나지 않는다' if wall >= SEG_MAX * MAX_S else f'SCF 하나를 못 끝내고 {dry} 번 이어서 끊겼다' if dry >= TRY['crash'] else
           f"{seen['crash']} 번 끊겼다" if seen['crash'] >= TRY['crash_all'] else f"이완을 {seen['relax']} 번 이어서 해도 안 끝난다" if seen['relax'] >= TRY['relax'] else
           '섞는 비율을 낮춰도 SCF 가 수렴하지 않는다' if seen['scf'] >= TRY['scf'] else '')
    if end:
        return 'stop', f"{job}: {end} (마지막: {last['why']})", None, None
    return ('more' if S else 'new'), last.get('why', ''), None, (pos, seen['scf'] > 0)


def prep(R, job):
    """잡의 다음 입력을 쓴다 → 폴더. 이미 끝난 출력이 있으면 None (done 이 적는다)."""
    run, inp = load_run(R)
    kind, what, _ = next_step(run)
    if kind != 'DFT' or what != job:
        raise Stop(f'지금 돌 잡은 {job} 가 아니다 ({kind} {what if kind == "DFT" else ""})')
    d = dft_dir(R, job)
    os.makedirs(d, exist_ok=True)
    close_cost(R, job)
    st, why, rec, nx = run_job(R, inp, run, job)
    if st == 'stop':
        raise Stop(why)
    if st == 'ok':
        return None
    write_next(R, inp, run, job, nx)
    with open(os.path.join(d, 'T0'), 'w') as fh:
        fh.write(f'{time.time():.0f}\n')
    return d


def write_next(R, inp, run, job, nx):
    """앞 조각을 번호로 치우고 다음 입력을 쓴다 — nx = (좌표, soft)."""
    d = dft_dir(R, job)
    if os.path.exists(os.path.join(d, 'x.out')):
        n = len(segments(d))
        for f in ('x.in', 'x.out'):
            os.replace(os.path.join(d, f), os.path.join(d, f'{f}.{n}'))
    shutil.rmtree(os.path.join(d, 'tmp'), ignore_errors=True)
    D = job_def(run, inp, job)
    pp = read_json(os.path.join(R, 'run.json'))['pp']
    with open(os.path.join(d, 'x.in'), 'w', encoding='utf-8') as fh:
        fh.write(qe_input(D['sym'], nx[0], D['cell'], D['k'], D['relax'], {e: pp[e]['file'] for e in pp}, soft=nx[1]))


def left_s(run):
    """지금 단계에서 상한까지 남은 GPU 시간 (초) — 러너가 돌던 이완을 상한에서 멈추게 한다."""
    st, allow = next_step(run)[2], set(run.rules.get('allow', []))
    h = [CAP_ALL - sum(run.cost.values())] if 'cap_all' not in allow else []
    if st in 'GA' and 'cap_A' not in allow:
        h.append(CAP_A - run.cost.get('G', 0) - run.cost.get('A', 0))
    if st == 'D' and 'cap_mix' not in allow:
        h.append(CAP_MIX - run.cost.get('D', 0))
    return math.ceil(max(0.0, round(min(h) - CLOSE_H, 9)) * 3600) if h else 10 ** 9


def close_cost(R, job):
    """돌던 잡의 시간을 적는다 — 러너가 끊겼으면 출력이 마지막으로 쓰인 때까지."""
    d = dft_dir(R, job)
    p = os.path.join(d, 'T0')
    if not os.path.exists(p):
        return
    t0, o = float(open(p).read()), os.path.join(d, 'x.out')
    t1 = os.path.getmtime(o) if os.path.exists(o) else t0
    add_line(os.path.join(R, 'cost.jsonl'), dict(stage=stage_of(job), what=job, s=round(max(0.0, t1 - t0), 1)))
    os.remove(p)


def done(R, job):
    """pw.x 가 끝난 뒤 — 시간을 적고, 끝났으면 기록한다 → 한 줄."""
    run, inp = load_run(R)
    close_cost(R, job)
    if job in run.dft:
        return f'{job} 는 이미 적혀 있다'
    st, why, rec, _ = run_job(R, inp, run, job)
    if st == 'stop':
        raise Stop(why)
    if st != 'ok':
        return f'{job}: {why} — 이어서 한다'
    add_line(os.path.join(R, 'dft.jsonl'), rec)
    shutil.rmtree(os.path.join(dft_dir(R, job), 'tmp'), ignore_errors=True)
    return f"{job} 끝 · SCF {rec['n_scf']} 번 · {rec['wall_s'] / 60:.0f} 분"


# ---------------------------------------------------------------- 저장소 · 비준 · 입력 만들기
RULE_KEYS = ('gens', 'hop_moves')                            # rules.json 의 수 (allow 는 사용자가 정한 멈춤을 지나갈 때만 채운다)
DOOR = ('db/raw/b2o3_bo_stage11a_phonon_2026_11_23/s11a_relax', 'cfg0015_E-2254.436_O-bo4')      # 11 월에 gabia 에서 같은 UMA 로 이완한 구조와 그 에너지


def ledger_ok(root=REPO, rules=None):
    """결정이 active 이고 카드의 지문이 원장에 적힌 것 (그리고 여기 박아 둔 것) 과 같은가 → (참 · 거짓, 말). rules 를 주면 (시작할 때) 개정 1 · 2 · 3 도 (섞은 셀로 가는 판이면 4 도) active 이고 그 수가 도구와 rules.json 의 것과 같은지까지 본다."""
    L = {x['id']: x for x in read_json(os.path.join(root, 'db/governance/decisions.json'))['decisions']}
    mix = rules is not None and MIX in rules.get('allow', [])
    for i in (RULE, AMEND, AMEND2, AMEND3) + (AMEND4,) * mix if rules is not None else (RULE,):
        if i not in L or L[i].get('status') != 'active' or L[i].get('decision_state') != 'active':
            return False, f'{i} 가 active 가 아니다'
    d = L[RULE]
    s = sha_file(os.path.join(root, CARD))
    if s != CARD_SHA or d.get('card_sha256') != s:
        return False, '카드의 지문이 원장이나 도구에 적힌 것과 다르다'
    if d.get('machine') != dict(cap_gpu_h=int(CAP_ALL), cap_gpu_h_controls=int(CAP_A), on_exceed='stop_and_ask'):
        return False, '원장의 상한이 도구의 상한과 다르다'
    if rules is not None and L[AMEND].get('machine') != machine(rules):
        return False, '개정 1 의 수가 입력 폴더의 규칙과 다르다'
    if rules is not None and L[AMEND2].get('machine') != machine2():
        return False, '개정 2 의 수가 도구와 다르다'
    if rules is not None and L[AMEND3].get('machine') != machine3():
        return False, '개정 3 의 수가 도구와 다르다'
    if mix and L[AMEND4].get('machine') != machine4():
        return False, '개정 4 의 수가 도구와 다르다'
    return True, f"{RULE} · active{'' if rules is None else ' · 개정 1 · 2 · 3' + ' · 4' * mix + ' active'} · 카드 {s[:12]}…"


def machine(rules):
    """개정 1 이 정한 수 — 원장의 machine 칸이 이것과 글자까지 같아야 시작한다."""
    return dict({k: rules.get(k) for k in RULE_KEYS}, rungs_K=list(RUNGS), agree_eV=SAME_EV['cell'], agree_ref_eV=SAME_EV['ref'], arrangement_eV={str(q): {str(T): list(v) for T, v in x.items()} for q, x in COUNT.items()}, host_arrangement_eV_per_fu=list(COUNT_HOST), pair_arrangement_eV={str(T): v for T, v in COUNT_PAIR.items()},
                X_Kam={str(T): v for T, v in X_KAM.items()}, C7_Kam={str(T): v for T, v in C7_KAM.items()}, h={str(T): v for T, v in HIGHT.items()}, G={str(T): v for T, v in G_GAP.items()}, dvib_Kam=DVIB_KAM,
                W=round(W_REST, 4), W_max=W_MAX, apart_eV=APART, floor_THz=[IMAG_THZ, FLOOR2], swap2=list(SWAP2))


def machine2():
    """개정 2 가 정한 수 — 진동을 내는 셀에 남겨도 되는 압력 · 눈금의 셀이 부피를 옮기는 압력 · 차례를 말하는 차 · 어디까지 하고 늘 멈추나."""
    return dict(vibration_P_left_GPa=P_FREE, gauge_step_GPa=P_GAUGE, order_eV=TIE_EV, metals=list(STAGES['A']), then='stop_and_ask')


def machine3():
    """개정 3 이 정한 것 — 멈추게 하는 허수 모드의 자리와, 다른 파수 점의 것을 세는 법."""
    return dict(imag_stop_at='gamma_of_the_cell', imag_stop_THz=IMAG_THZ, elsewhere='count_and_floor', floor_THz=[IMAG_THZ, FLOOR2])


def machine4():
    """개정 4 가 정한 것 — 돌 잡 여덟 · 상한 · 결과를 읽는 두 선."""
    return dict(jobs=mix_jobs(), cap_gpu_h=CAP_MIX, big_eV=MIX_BIG, small_eV=MIX_SMALL, then='read_and_ask')


def door_of(root):
    """문 앞 확인에 쓸 구조와 에너지."""
    from ase.io import read
    r = next(x for x in read_json(os.path.join(root, DOOR[0], 'anneal_results.json'))['results'] if x['name'] == DOOR[1])
    a = read(os.path.join(root, DOOR[0], DOOR[1], 'post_relax.xyz'))
    return dict(sym=a.get_chemical_symbols(), pos=a.get_positions().tolist(), cell=a.cell.array.tolist(), E=r['E_post_relax'], what=f'{DOOR[1]} · uma-s-1p1/omat · gabia 2026-11-22')


def make(out, rules, root=REPO):
    """입력 폴더를 만든다 (저장소에서 한 번 · 카드가 비준된 뒤에만 — 시작은 개정 1 까지 비준돼야 한다)."""
    ok, why = ledger_ok(root)
    if not ok:
        raise Stop(why)
    if set(rules) != set(RULE_KEYS) | {'allow'}:
        raise Stop('규칙의 이름이 도구가 아는 것과 다르다')
    if os.path.exists(out):
        raise Stop(f'{out} 가 이미 있다')
    h = Host(root)
    st, n = {}, {}
    for k in KEYS:
        st[k], a, b = h.starts(k)
        n[k] = [a, b]
    os.makedirs(out)
    write_json(os.path.join(out, 'cells.json'), make_cells(h, root))
    with open(os.path.join(out, 'starts.json'), 'w', encoding='utf-8') as fh:
        json.dump(st, fh, ensure_ascii=False, separators=(',', ':'))
        fh.write('\n')
    write_json(os.path.join(out, 'door.json'), door_of(root))
    write_json(os.path.join(out, 'rules.json'), dict(rules, decision=RULE, card=CARD, card_sha256=CARD_SHA))
    write_sums(out)
    return n


def check(inp, root=REPO):
    """입력 폴더를 저장소에서 다시 만들어 글자까지 같은지 본다."""
    rules = {k: v for k, v in load_inp(inp)['rules'].items() if k not in ('decision', 'card', 'card_sha256')}
    with tempfile.TemporaryDirectory() as t:
        make(os.path.join(t, 'x'), rules, root)
        a, b = (open(os.path.join(d, 'SHA256SUMS')).read() for d in (inp, os.path.join(t, 'x')))
    if a != b:
        raise Stop('다시 만든 입력과 다르다: ' + ' · '.join(x.split('  ')[1] for x in set(a.split('\n')) ^ set(b.split('\n')) if x))


# ---------------------------------------------------------------- gabia
def zval(p):
    from build_neb_inputs import zval as z
    return z(p)


def init(inp, R, pp_dir, tar, want_tar=None):
    """실행 폴더 — 입력 사본 · PP 열하나 (넷은 B 카드의 파일, 금속 일곱은 GBRV 묶음에서) · 전자 수가 짝수인지."""
    import li2s_stage0_run as D
    from li2s_stage2 import pp_from_tar
    a = open(os.path.join(inp, 'SHA256SUMS')).read()
    I = load_inp(inp)
    if os.path.exists(os.path.join(R, 'run.json')):
        old = os.path.join(R, 'inp')
        b = check_sums(old)
        new = check_sums(inp)
        if {k: v for k, v in b.items() if k != 'rules.json'} != {k: v for k, v in new.items() if k != 'rules.json'}:
            raise Stop('실행 폴더가 다른 입력으로 만들어졌다')
        r0, r1 = read_json(os.path.join(old, 'rules.json')), I['rules']
        if {k: v for k, v in r0.items() if k != 'allow'} != {k: v for k, v in r1.items() if k != 'allow'}:
            raise Stop('읽는 규칙이 바뀌었다 — 도는 폴더에는 allow 만 더할 수 있다')
        J, tool = read_json(os.path.join(R, 'run.json')), sha_file(os.path.abspath(__file__))
        if J['tools'][-1]['sha256'] != tool:
            if 'tool:' + tool[:8] not in r1.get('allow', []):
                raise Stop(f'이 폴더는 다른 판의 도구로 돌던 것이다 — 바뀐 도구 ({tool[:8]}) 로 이어도 되는지 먼저 정한다')
            J['tools'].append(dict(sha256=tool, uma=len(jsonl(os.path.join(R, 'uma.jsonl'))), dft=len(jsonl(os.path.join(R, 'dft.jsonl')))))
            write_json(os.path.join(R, 'run.json'), J)
        have = {r['job'] for r in jsonl(os.path.join(R, 'dft.jsonl'))}
        for j in [x[5:] for x in r1.get('allow', []) if x.startswith('redo:') and x not in r0.get('allow', [])]:      # 멈춘 잡을 처음부터 다시 — 앞의 출력은 옆으로 치운다
            if j in have:
                raise Stop(f'{j} 는 이미 끝난 잡이라 다시 하지 않는다')
            if os.path.isdir(dft_dir(R, j)):
                close_cost(R, j)
                k = os.path.join(R, 'dft_old', os.path.basename(dft_dir(R, j)))
                os.makedirs(k, exist_ok=True)
                os.replace(dft_dir(R, j), os.path.join(k, str(len(os.listdir(k)) + 1)))
        if r0 != r1:
            for f in ('rules.json', 'SHA256SUMS'):
                shutil.copyfile(os.path.join(inp, f), os.path.join(old, f + '.new'))
            for f in ('rules.json', 'SHA256SUMS'):
                os.replace(os.path.join(old, f + '.new'), os.path.join(old, f))
        for e, x in read_json(os.path.join(R, 'run.json'))['pp'].items():
            if sha_file(os.path.join(R, 'pseudo', x['file'])) != x['sha256']:
                raise Stop(f'{e} 의 PP 가 바뀌었다')
        return '있던 폴더에서 이어서 한다'
    if os.path.exists(R):
        raise Stop(f'{R} 가 이미 있는데 우리 기록이 없다')
    t = R + '.making'
    shutil.rmtree(t, ignore_errors=True)
    os.makedirs(os.path.join(t, 'pseudo'))
    pp = {}
    for e, (f, s) in PP.items():
        if not os.path.exists(os.path.join(pp_dir, f)) or sha_file(os.path.join(pp_dir, f)) != s:
            raise Stop(f'{e} 의 PP {f} 가 없거나 B 카드에서 쓴 파일과 다르다')
        shutil.copyfile(os.path.join(pp_dir, f), os.path.join(t, 'pseudo', f))
        pp[e] = dict(file=f, sha256=s)
    try:
        got = pp_from_tar(tar, list(Q), os.path.join(t, 'pseudo'), want_tar or TAR_SHA)
    except D.Stop as e:
        raise Stop(str(e)) from None
    pp.update({e: dict(file=x['file'], sha256=x['sha256']) for e, x in got.items()})
    for e, x in pp.items():
        p = os.path.join(t, 'pseudo', x['file'])
        x.update(md5=hashlib.md5(open(p, 'rb').read()).hexdigest(), z=zval(p))
        if x['z'] is None or abs(x['z'] - round(x['z'])) > 1e-6:
            raise Stop(f'{e} 의 원자가 전자 수를 못 읽었다')
    for c in ['Li7', 'host'] + [c for m in Q for c in pair(m)]:
        n = sum(round(pp[s]['z']) for s in with_symbols(I, c, 0))
        if n % 2:
            raise Stop(f'{c} 의 전자 수가 홀수다 ({n})')
    shutil.copytree(inp, os.path.join(t, 'inp'))
    write_json(os.path.join(t, 'run.json'), dict(schema='metal_site_run/v1', inp=sha_txt(a), decision=RULE, card_sha256=CARD_SHA, pp=pp, tools=[dict(sha256=sha_file(os.path.abspath(__file__)), uma=0, dft=0)], made=datetime.now().astimezone().isoformat(timespec='seconds')))
    os.replace(t, R)
    return '새 폴더를 만들었다'


def door(inp, calc, log=print):
    """문 앞 확인 — 11 월에 gabia 에서 낸 UMA 에너지가 그대로 나오나 (판이 다르면 시작하지 않는다)."""
    d = inp['door']
    at = atoms(d['sym'], d['pos'], d['cell'])
    at.calc = calc
    e = abs(float(at.get_potential_energy()) - d['E'])
    if not e <= DOOR_EV:
        raise Stop(f'문 앞 확인: 11 월에 낸 UMA 에너지와 {e:.4f} eV 다르다 — 같은 모델이 아니다')
    log(f'문 앞 확인 지남 (차 {e:.1e} eV)')


def probe(R, look=False):
    """시작 전에 pw.x 를 한 번 — LiCl 두 원자 SCF (수 초 · 판정에 안 쓴다). 입력도 폴더의 깊이도 본 잡과 같다. look 이면 그 출력을 본 계산과 같은 눈으로 본다."""
    run, inp = load_run(R)
    d, D, pp = os.path.join(R, 'probe', 'LiCl__p3'), job_def(run, inp, 'LiCl/p3'), read_json(os.path.join(R, 'run.json'))['pp']
    if look:
        r = judge(open(os.path.join(d, 'x.out'), encoding='utf-8', errors='replace').read(), *read_in(open(os.path.join(d, 'x.in'), encoding='utf-8').read()), D['k'], False, [pp[e]['md5'] for e in D['sym']])
        if r['st'] != 'ok':
            raise Stop('pw.x 확인: ' + r['why'])
        shutil.rmtree(os.path.dirname(d))
        return f"pw.x 확인 지남 ({r['wall_s']:.0f} 초)"
    shutil.rmtree(os.path.dirname(d), ignore_errors=True)
    os.makedirs(d)
    with open(os.path.join(d, 'x.in'), 'w', encoding='utf-8') as fh:
        fh.write(qe_input(D['sym'], D['pos'], D['cell'], D['k'], False, {e: pp[e]['file'] for e in pp}))
    return d


_CALC = None
HANG_S = 7200                    # 이만큼 아무 과제도 안 끝나면 일꾼이 매달린 것으로 보고 끊는다 (가장 긴 과제가 GPU 에서 30 분 안쪽이다)


def _load():
    from run_anneal import load_uma_calc
    return load_uma_calc('cuda', 'omat')


def _worker_init():
    global _CALC
    import threading
    boss = os.getppid()

    def watch():                                                 # 본체가 죽으면 일꾼도 끝낸다 — GPU 메모리를 쥔 채 남지 않게
        while os.getppid() == boss:
            time.sleep(3)
        os._exit(1)
    threading.Thread(target=watch, daemon=True).start()
    _CALC = _load()


def _worker(J):
    return uma_work(J, _CALC)


def cmd_uma(R, make_calc, t0=None, log=print, workers=1):
    """열린 UMA 과제를 이어서 다 한다 — 하나 끝날 때마다 적는다. workers > 1 이면 일꾼 여럿이 GPU 한 장을 나눠 쓴다 (답은 같다).
    STOP 파일이 있으면 돌던 과제를 버리고 끝낸다 (다음에 처음부터 다시)."""
    last = t0 or time.time()
    run, inp = load_run(R)
    kind, what, st = next_step(run)
    if kind != 'UMA':
        return kind
    calc = make_calc()
    door(inp, calc, log)

    def halt():
        return os.path.exists(os.path.join(R, 'STOP'))

    def keep(r, st):
        nonlocal last
        add_line(os.path.join(R, 'uma.jsonl'), r)
        run.uma[r['task']] = r
        now = time.time()
        add_line(os.path.join(R, 'cost.jsonl'), dict(stage=st, what=r['task'], s=round(now - last, 1)))
        run.cost[st] = run.cost.get(st, 0) + (now - last) / 3600
        last = now
        log(f"{r['task']} · {r['steps']} 걸음 · {r['wall_s']:.0f} 초" + ('' if r['state'] == 'ok' else f" · ⚠ {dict(unconverged='수렴 안 함', overlap='원자가 겹쳤다', imag='허수 모드가 남았다', moved='다른 배치로 넘어갔다').get(r['state'], r['state'])}"))
    ex, todo, bad = None, set(), True
    try:
        if workers > 1:
            from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
            from multiprocessing import get_context
            del calc
            ex = ProcessPoolExecutor(workers, mp_context=get_context('spawn'), initializer=_worker_init)
        while kind == 'UMA':
            if ex is None:
                for t in what:
                    if halt():
                        return '멈춤'
                    keep(uma_work(uma_job(run, inp, t), calc), st)
                    if next_step(run)[0] == 'STOP':
                        break
            else:
                todo = {ex.submit(_worker, uma_job(run, inp, t)) for t in what}
                while todo:
                    if halt():
                        return '멈춤'
                    fin, todo = wait(todo, timeout=3, return_when=FIRST_COMPLETED)
                    if not fin and time.time() - last > HANG_S:
                        raise RuntimeError(f'{HANG_S / 3600:.0f} 시간 동안 끝난 과제가 없다 — 일꾼을 끊고 다시 시작한다')
                    for f in fin:
                        keep(f.result(), st)
                    if fin and next_step(run)[0] == 'STOP':       # 상한에 닿았다 — 돌던 것까지만 적고 끝낸다
                        for f in todo:
                            f.cancel()
                        for f in [x for x in todo if not x.cancelled()]:
                            keep(f.result(), st)
                        todo = set()
                        break
            kind, what, st = next_step(run)
        bad = False
        return kind
    finally:
        if ex is not None:
            if bad:                                              # 멈추라고 했거나 탈이 났다 — 돌던 것을 버린다 (쓴 시간은 적는다)
                for p in list((ex._processes or {}).values()):
                    p.terminate()
                if todo:
                    add_line(os.path.join(R, 'cost.jsonl'), dict(stage=st, what='버린 과제', s=round(time.time() - last, 1)))
            ex.shutdown(wait=True, cancel_futures=True)


def status(R):
    """화면 — 값 (에너지) 은 찍지 않는다."""
    return status_of(load_run(R)[0])


def status_of(run):
    kind, what, st = next_step(run)
    L = [f"{'셀':<8}{'시작':>6}{'사슬':>6}{'진동':>5}{'맞춘 부피':>5}{'크기':>6}{'바꾼 셀':>6}{'단일점':>6}{'이완':>5}{'촘촘한 k':>7}{'부피':>5}{'섞은 셀':>6}"]
    for c in ['Li7', 'host', 'beta', 'Li2S', 'LiCl'] + [c for m in ('Zn', 'Ge', 'Al', 'La', 'Ga', 'In', 'Y') for c in pair(m)]:
        u = Counter(t.split('/')[1][0] for t in run.uma if t.startswith(c + '/'))
        d = Counter(re.sub(r'\d', '', j.split('/')[1]) for j in run.dft if j.startswith(c + '/'))
        if u or d:
            L.append(f"{c:<10}" + ''.join(f'{x or "·":>7}' for x in (u['r'], u['h'], u['v'], u['z'], u['t'] + u['b'], sum(u[k] for k in 'xyXY'), d['s'] + d['p'], d['x'], d['kd'], d['w'], d['u'])))
    n = sum(stand(r) != 'ok' for r in run.uma.values())
    h = {s: run.cost.get(s, 0) for s in 'GABCD'}
    L.append(f"GPU 시간 {sum(h.values()):.1f} / {CAP_ALL:.0f} (눈금과 대조 {h['G'] + h['A']:.1f} / {CAP_A:.0f}" + (f" · 섞은 셀 {h['D']:.1f} / {CAP_MIX:.0f}" if MIX in run.rules.get('allow', []) else '') + ')' + (f' · ⚠ 버린 UMA 이완 {n}' if n else ''))
    name = {'G': '눈금', 'A': '대조 (Zn · Ge)', 'B': '양 끝 (Al · La)', 'C': '가운데 (Ga · In · Y)', 'D': '섞은 셀 (S 와 Cl)'}[st]
    L.append(f'지금 단계: {name} · ' + (f'UMA {len(what)} 개 남음 ({what[0]} …)' if kind == 'UMA' else f'DFT {what}' if kind == 'DFT' else
                                     '멈춤 — ' + ' / '.join(x for _, x in what) if kind == 'STOP' else what))
    return '\n'.join(L)


def gz(src, dst):
    with open(src, 'rb') as a, open(dst, 'wb') as b, gzip.GzipFile(filename='', mode='wb', fileobj=b, mtime=0) as g:
        shutil.copyfileobj(a, g)


def export(R, out):
    """올릴 묶음 — 기록 · 끝난 잡의 입력과 출력 (gz) · 지문. 값은 화면에 찍지 않는다."""
    if os.path.exists(out):
        raise Stop(f'{out} 가 이미 있다')
    run, _ = load_run(R)
    os.makedirs(os.path.join(out, 'dft'))
    shutil.copyfile(os.path.join(R, 'run.json'), os.path.join(out, 'run.json'))
    shutil.copyfile(os.path.join(R, 'inp', 'rules.json'), os.path.join(out, 'rules.json'))
    for f in ('uma.jsonl', 'dft.jsonl', 'cost.jsonl'):
        if os.path.exists(os.path.join(R, f)):
            gz(os.path.join(R, f), os.path.join(out, f + '.gz'))
    for j in run.dft:
        d = dft_dir(R, j)
        for a, b in segments(d):
            os.makedirs(os.path.join(out, 'dft', os.path.basename(d)), exist_ok=True)
            for f in (a, b):
                gz(os.path.join(d, f), os.path.join(out, 'dft', os.path.basename(d), f + '.gz'))
    kind, what, st = next_step(run)
    write_json(os.path.join(out, 'state.json'), dict(kind=kind, stage=st, what=[x for _, x in what] if kind == 'STOP' else (what if isinstance(what, str) else len(what)),
                                                     n_uma=len(run.uma), n_dft=len(run.dft)))
    write_sums(out)
    return len(run.uma), len(run.dft)


RAW = 'db/raw/cascade_metal_site_2026_12_29'                      # 결과가 올라가는 자리 (안에 gabia_<날짜>)


def upload(R, repo, say=print, no_push=False):
    """묶기 → 누출 검사 → 가지 끝 판 위에 새 폴더 하나만 더한 커밋 → push (GitHub 아이디 · 토큰을 묻는다). 저장소의 작업 파일 · 색인 · HEAD 는 안 건드린다."""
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
            st = read_json(os.path.join(d, 'state.json'))
        if bad:
            raise Stop('누출 검사에 걸렸다 — ' + ' · '.join(bad[:5]))
        mb = sum(map(len, files.values())) / 1e6
        if mb > 95 or max(map(len, files.values())) > 40e6:
            raise Stop(f'묶음이 너무 크다 ({mb:.0f} MB)')
        say(f'   UMA {nu} · DFT {nd} · 파일 {len(files)} · {mb:.1f} MB · 누출 0')
        g = C.Git(repo)
        g('fetch', '-q', *(['--depth', '1'] if g.out('rev-parse', '--is-shallow-repository') == 'true' else []), 'origin', C.BR)
        tip = g.out('rev-parse', 'FETCH_HEAD')
        have = [x.split('\t', 1) for x in g.out('ls-tree', '-r', tip, RAW + '/').split('\n') if x]
        mine = g.out('hash-object', '--stdin', inp=files['SHA256SUMS'])
        for meta, p in have:
            if p.endswith('/SHA256SUMS') and meta.split()[2] == mine:
                say(f'✅ 같은 내용이 이미 올라가 있다 — {os.path.dirname(p)}')
                return None
        name = 'gabia_' + datetime.now().strftime('%m%d_%H%M%S')
        blobs = {k: g.out('hash-object', '-w', '--stdin', inp=x) for k, x in files.items()}
        root = C.graft(g, tip, RAW.split('/') + [name], C.tree_of(g, blobs))
        word = dict(END='끝', STOP='멈춤 (묻는 때)').get(st['kind'], '도중')
        c = g.out('commit-tree', root, '-p', tip, '-m', f"raw: 논문 2 금속 자리 계산 회수 — gabia · UMA {nu} · DFT {nd} · 단계 {st['stage']} · {word} (값 판독 전)")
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
HEAD_KO = 'Li6PS5Cl 화학식 넷에 금속 하나를 넣은 두 셀을, 전하는 Li 수로 맞추고, 찾은 것 가운데 가장 낮은 배치끼리 견주면'      # 개정 1 ㄴ — 모든 판정 문장의 머리
IF_KO = {2: '한 상으로 남아 있고 금속 황화물 (MPS4 따위) 이 섞이지 않았을 때', 4: 'Cl 이 더 적은 아지로다이트가 생기지 않는다고 할 때'}          # 줄마다 붙는 조건
SHARE_KO = 'Li 배치의 몫이 정해지면 달라질 수 있다 (센 값의 양 끝에서 저마다 줄 {} · {})'
HOST2_KO = '호스트가 갈라지지 않는다고 놓고 두 셀을 견준 값이다 ({} K 에서는 센 범위가 다 갈라지는 쪽이다)'      # ε 의 큰 끝도 g/2 보다 작을 때 (개정 2 ㅁ)
HOST_KO = '호스트가 이 온도에서 평형이라고 볼 때 (실험은 550 °C 에서 단상으로 만든다)'      # 우리가 낸 ε 이 g/2 보다 작으면 붙는다 (개정 1 ㄱ)
LINE_KO = {1: '어느 식으로 달아 넣어도 Li 자리 쪽이 낮다', 2: 'Li 자리 식으로 넣었을 때 Li 자리 쪽이 낮다. P 자리 식으로 넣었을 때는 가르지 못한다', 3: '이 계산으로는 가르지 못한다',
           4: 'P 자리 식으로 넣었을 때 P 자리 쪽이 낮다. Li 자리 식으로 넣었을 때는 가르지 못한다', 5: '어느 식으로 달아 넣어도 P 자리 쪽이 낮다'}


def unpack(raw, inp, R):
    """올라온 묶음 → 실행 폴더의 꼴."""
    check_sums(raw)
    for a, _, fs in os.walk(raw):
        for f in fs:
            p = os.path.join(a, f)
            q = os.path.join(R, os.path.relpath(p, raw))
            os.makedirs(os.path.dirname(q), exist_ok=True)
            if f.endswith('.gz'):
                with gzip.open(p, 'rb') as x, open(q[:-3], 'wb') as y:
                    shutil.copyfileobj(x, y)
            else:
                shutil.copyfile(p, q)
    shutil.copytree(inp, os.path.join(R, 'inp'))
    m = read_json(os.path.join(R, 'run.json'))
    r = read_json(os.path.join(R, 'rules.json'))
    os.remove(os.path.join(R, 'rules.json'))
    mine = read_json(os.path.join(inp, 'rules.json'))
    if {k: v for k, v in r.items() if k != 'allow'} != {k: v for k, v in mine.items() if k != 'allow'}:
        raise Stop('묶음의 규칙이 저장소의 규칙과 다르다')
    if m['card_sha256'] != CARD_SHA or m['decision'] != RULE:
        raise Stop('다른 카드의 묶음이다')
    want = {e: s for e, (_, s) in PP.items()}
    if {e: m['pp'][e]['sha256'] for e in want} != want or set(m['pp']) != set(PP) | set(Q):
        raise Stop('묶음의 PP 가 B 카드의 것과 다르다')


def replay(run):
    """빈 그릇에서 규칙대로 다시 밟는다 → 규칙이 부르지 않은 기록 (한 자리만 더 찾은 것 따위)."""
    r = Run({}, {}, run.rules, None, run.cells)
    while True:
        kind, what, _ = next_step(r)
        new = {t: run.uma[t] for t in what if t in run.uma} if kind == 'UMA' else {what: run.dft[what]} if kind == 'DFT' and what in run.dft else {}
        if not new:
            return sorted((set(run.uma) - set(r.uma)) | (set(run.dft) - set(r.dft)))
        (r.uma if kind == 'UMA' else r.dft).update(new)


def recheck(R):
    """기록을 출력에서 다시 만들고, 규칙대로 다시 밟아 남는 기록이 없는지 본다 — 하나라도 다르면 Stop. → (run, inp)"""
    run, inp = load_run(R)
    for j, r in run.dft.items():
        st, why, rec, _ = run_job(R, inp, run, j)
        if st != 'ok' or rec != r:
            raise Stop(f"{j}: 출력에서 다시 읽은 것과 기록이 다르다 ({why or '값'})")
    odd = replay(run)
    if odd:
        raise Stop(f'규칙이 부르지 않은 기록이 있다: {odd[:4]}')
    for t, r in run.uma.items():
        c, j = t.split('/')
        if j[0] in 'hyY' and r['src'] != run.source(t):
            raise Stop(f'{t}: 규칙이 정한 구조에서 출발하지 않았다')
        if j[0] == 'z' and r['src'] != f'{c}/v{j[1:]}':
            raise Stop(f'{t}: 단단히 이완한 그 구조의 진동이 아니다')
    for c in ['Li7', 'host'] + [c for m in Q for c in pair(m)]:
        v = sorted(t for t in run.uma if t.startswith(c + '/v'))
        if v:
            low = run.lowest(c, run.search((c,) if c in ('Li7', 'host') else pair(cell_info(c)[0]))[1])
            if [run.uma[t]['src'] for t in v] != low[:len(v)]:
                raise Stop(f'{c}: 진동을 낸 구조가 가장 낮은 셋이 아니다')
    for t, r in run.uma.items():
        c = t.split('/')[0]
        want = {'Li2S': 12, 'LiCl': 8, 'beta': 32}.get(c)
        if '/b' in t:
            want = 7 * 52 + len(with_symbols(inp, c, 0))
        elif '/t' in t:
            want = 52
        elif want is None:
            want = len(with_symbols(inp, c, 0))
        if r['n'] != want or len(r['pos']) != want or len(r['sym']) != want:
            raise Stop(f'{t}: 원자 수가 다르다')
    return run, inp


def ready(run, m):
    """그 금속의 계산이 다 있나."""
    return all(f'{c}/x0' in run.dft and dft_open(run, c, need_dense(run)) is None for c in pair(m)) and not uma_metal(run, m)[0] and not freed(run, pair(m))


def gvib(run):
    """눈금에 쓴 진동 기록의 이름."""
    return {c: run.shaken(c) for c in GCELLS}


def soft(v):
    """진동 기록 하나 → 모든 파수 점에서 가장 낮은 진동수 (Γ 점의 것도) · 파수 점마다의 0.5 THz 아래 모드 수 · 그 가운데 허수 · Γ 이 아닌 점에 남은 0.5 THz 넘는 허수 · 바닥을 1.0 THz 로 바꿀 때 바뀌는 자유에너지 (823 K · eV)."""
    f = [np.asarray(x) for x in v['freq_THz']]
    return dict(points=len(f), lowest_THz=float(min(x.min() for x in f)), lowest_gamma_THz=float(f[0].min()), below=[int((x < IMAG_THZ).sum()) for x in f], imag=sum(int((x < 0).sum()) for x in f), left=sum(int((x < -IMAG_THZ).sum()) for x in f),
                lift_eV=fvib(v['freq_THz'], 823, FLOOR2) - fvib(v['freq_THz'], 823))


MOVE_A = 1.0                                                     # 이보다 많이 움직였으면 표에 적는다 (Å)


def moved(run, c):
    """UMA 의 구조 → DFT 가 끝난 구조에서 가장 많이 움직인 원자의 거리 (Å · 통째로 밀린 것은 뺀다). 진동은 UMA 의 구조에서 냈으니 크면 두 값이 다른 구조의 것이다."""
    f = run.final(c)
    cell = np.eye(3) * f['V'] ** (1 / 3)                         # 도핑 셀 · 호스트 · Li7PS6 은 정육면체다
    d = (np.asarray(f['pos']) - np.asarray(run.uma[f"{c}/v{f['src']}"]['pos'])) @ np.linalg.inv(cell)
    d = (d - np.round(d)) @ cell
    return float(np.linalg.norm(d - np.median(d, axis=0), axis=1).max())


def read_out(run, inp):
    """다 읽은 결과 — 기록할 dict."""
    dense = need_dense(run)
    kind, what, st = next_step(run)
    out = dict(state=dict(kind=kind, stage=st, what=what if kind != 'STOP' else [list(x) for x in what]) if kind != 'UMA' else dict(kind=kind, stage=st, what=f'{len(what)} 개'),
               dense_k=dense, gpu_h={k: round(v, 2) for k, v in sorted(run.cost.items())}, rules={k: inp['rules'][k] for k in sorted(inp['rules'])})
    if any(c + '/x0' not in run.dft or dft_open(run, c, dense) for c in ('Li7', 'host', 'beta')) or freed(run, GCELLS):
        return out
    g = gauge(run, dense=dense)
    v0, _, b0, res = licl(run)
    out['gauge'] = dict(X_eV_per_fu=g['X'], X_energy=g['X_energy'], X_vib=g['X_vib'], X_Kam=X_KAM, shift=g['shift'], both_needed=g['both'], dvib_0_823=g['dvib'], eps_host=g['eps'], needs_host=g['needs_host'], E={T: max(E_MIN, g['eps'][T]['hi'] + E_ADD) for T in (723, 823)}, add_W=g['add_W'], W=g['W'], stop=g['stop'],
                        free={c: dict(dV=run.uma[t]['dV'], P_left_GPa=run.uma[t]['P'], moved_A=run.uma[t]['moved']) for c, t in gvib(run).items()},
                        steps={c: step_of(run, c) for c in ('Li7', 'host', 'beta') if c + '/w0' in run.dft}, Li2S_vs_old_mesh=run.li2s - inp['cells']['Li2S_old_eV'],
                        LiCl=dict(a=(4 * v0) ** (1 / 3), B0_GPa=b0, fit_residual_eV=res), P_GPa={c: run.final(c)['P'] for c in ('Li7', 'host', 'beta')},
                        X_energy_raw=gauge(run, 0, dense)['X_energy'], shift_by_B={b: gauge(run, b, dense)['shift'] for b in B_GPA}, k_change=dict(zip(('shift', 'eps'), k_gauge(run))), W_by_grid={k: gauge(run, dense=k == '3x3x3')['W'] for k in ('2x2x2', '3x3x3')}, host_out=[T for T in (723, 823) if g['eps'][T]['hi'] < G_KAM[T] / 2],
                        search={c: run.search((c,))[2][c] for c in ('Li7', 'host')}, soft={c: soft(run.uma[t]) for c, t in gvib(run).items()}, shaky=[x for _, x in shaky(run, GCELLS)], moved_A={c: moved(run, c) for c in ('Li7', 'host')})
    rows = {}
    for m in Q:
        if not ready(run, m):
            continue
        n, chk = run.search(pair(m))[1:]
        r, stop = judge_metal(run, m, dense)
        stop += unfit(run, m)
        r['checks'] = dict(starts=n, search=chk, search_ok=all(x['ok'] for x in chk.values()), stop=stop, k_dD=k_dD(run, m) if all(c + '/kd' in run.dft for c in pair(m)) else None, line_without_size=line_without_size(run, m, dense),
                           line_by_B={f'{a} · {b}': metal(run, m, B=(a, b), dense=dense)['line'] for a, b in itertools.product(B_GPA, repeat=2)}, steps={c: step_of(run, c) for c in pair(m) if c + '/w0' in run.dft})
        r['size_text'] = '셀 크기의 몫은 재지 못했다 (416 원자에서 다른 배치로 넘어갔다)' if r['size'] is None else '셀 크기를 탄다' if r['size_used'] else '셀 크기에 거의 안 달렸다'
        r['checks']['size'] = {c: dict(moved_A=run.size(c)['moved'], dE=run.size(c)['dE'], src=[x for _, x in run.size(c)['put'][:run.size(c)['tried']]]) for c in pair(m)}
        r['structures'] = {}
        for c in pair(m):
            f, v = run.final(c), run.vib(c)
            gone, how = strayed(run, c)
            r['structures'][c] = dict(left=gone, how=how, order_uma=[x['task'] for x in v], order_dft=[f'{c}/v{i}' for _, i in run.sp(c)], push=[x['push'] for x in v],
                                      soft=soft(run.uma[run.shaken(c)]), free=dict(dV=run.uma[run.shaken(c)]['dV'], moved_A=run.uma[run.shaken(c)]['moved']), P_GPa=f['P'], fmax=f['fmax'], moved_A=moved(run, c), moved_far=moved(run, c) > MOVE_A)
        away = [f"{'P' if c.endswith('_P') else 'Li'} 자리에 넣은 것: {x['how']}" for c, x in r['structures'].items() if x['left']]      # 카드 3 절: 설계한 자리로 부르지 않는다
        r['soft_text'] = ' · '.join(f"{c.split('_')[1]} 자리 셀은 이웃 셀끼리 어긋나는 허수 모드 {x['soft']['left']} 개를 {IMAG_THZ} THz 로 셌다" for c, x in r['structures'].items() if x['soft']['left'])
        r['text'] = ('값만 적는다 — 판정의 말을 쓰지 않는다' if stop else f"금속이 넣은 자리에 있지 않다 ({' / '.join(away)}) — 자리의 이름으로 말하지 않고 값만 적는다" if away else
                     f"값만 적는다 — {r['hold']}" if r['hold'] else say(r['line'], HOST2_KO.format(' · '.join(map(str, out['gauge']['host_out']))) if out['gauge']['host_out'] else g['needs_host'], r['line_by_end']))
        if stop or away or r['hold']:
            r['line'] = None
        rows[m] = r
    out['metals'] = rows
    out['mix'] = mix_out(run, dense)
    if 'Zn' in rows and 'Ge' in rows:
        out['controls'] = controls(*(judge_metal(run, m, dense)[0] for m in ('Zn', 'Ge')))
    if 'controls' in out:                                         # 말의 조건 (개정 2 ㄷ): 두 온도 · 두 끝에서 다 자리가 갈릴 때만 '방향을 되살렸다'
        z, a = rows['Zn'], rows['Ge']
        both = not out['controls'] and None not in (z['line'], a['line']) and set(z['line_by_end']) <= {1, 2} and set(a['line_by_end']) <= {4, 5}
        out['controls_text'] = '두 대조의 자리를 되살렸다 (Zn 은 Li 자리 쪽 · Ge 는 P 자리 쪽)' if both else '두 대조가 어긋나지 않는다. 자리를 되살렸다고는 말하지 않는다' if not out['controls'] else '대조가 서지 않는다'
    tri = {m: {T: r['D0'] + (r['size'] if r['size_used'] else 0) + r['at'][T]['vib'] for T in (723, 823)} for m, r in rows.items() if r['q'] == 3 and r['line'] is not None}
    out['trivalent_left_out'] = [m for m, r in rows.items() if r['q'] == 3 and r['line'] is None]
    out['trivalent_order'] = {T: [[m, round(tri[m][T], 3)] for m in sorted(tri, key=lambda m: tri[m][T])] for T in (723, 823)}
    gap = {(a, b): [tri[a][T] - tri[b][T] for T in (723, 823)] for a, b in itertools.combinations(tri, 2)}
    out['trivalent_clear'] = [[a, b] if max(g) < 0 else [b, a] for (a, b), g in gap.items() if max(g) < -TIE_EV - 1e-9 or min(g) > TIE_EV + 1e-9]      # [낮은 쪽, 높은 쪽] — 두 온도에서 같은 쪽으로 0.10 넘게 벌어진 짝만 (개정 2 ㄹ)
    out['trivalent_ties'] = [[a, b] for a, b in gap if [a, b] not in out['trivalent_clear'] and [b, a] not in out['trivalent_clear']]
    return out


def eased(r, B=None):
    """이온만 이완한 기록의 에너지에서 압력의 몫 −P²V/(2B) 을 뺀 것 (eV/셀 · Run.E 가 쓰는 식)."""
    s = [r['P'] ** 2 * r['V'] / (2 * b) / 160.21766 for b in (B_GPA if B is None else (B,))]
    return r['E'] - sum(s) / len(s)


def s_around(r, cell, far=2.8):
    """금속에서 far Å 안에 있는 S 와 Cl 의 거리 (가까운 것부터) → [(원소, Å)]."""
    i = next(k for k, s in enumerate(r['sym']) if s in Q)
    x = np.asarray(r['pos'], float)
    f = (x - x[i]) @ np.linalg.inv(np.asarray(cell, float))
    d = np.linalg.norm((f - np.round(f)) @ np.asarray(cell, float), axis=1)
    return [(r['sym'][k], round(float(d[k]), 2)) for k in np.argsort(d) if r['sym'][k] in ('S', 'Cl') and d[k] <= far]


MIX_KO = {'big': 'S 와 Cl 이 섞인 무늬에 따라 두 자리의 차가 {:.2f} eV 바뀐다 (DFT). 정돈된 셀 하나로는 이 금속의 자리를 정하지 못한다', 'between': 'S 와 Cl 이 섞인 무늬에 따라 두 자리의 차가 {:.2f} eV 바뀐다 (DFT). 값만 적는다',
          'small': 'S 와 Cl 의 무늬에 거의 안 달렸다 (DFT 로 {:.2f} eV)'}


def mix_out(run, dense=False):
    """개정 4 — 섞은 셀의 DFT 를 읽는다 → {금속: 무늬마다 두 자리의 차가 바뀌는 양 (DFT · UMA) · 셀마다의 몫 · 둘레의 S 와 Cl · 어느 갈래인가 · 말}. 다 안 끝났으면 {}.
    갈래는 두 무늬 가운데 더 크게 바뀐 쪽으로 정한다. 작으면 무늬의 몫을 DFT 값으로 바꿔 다시 판정한다. 금속이 자리를 떠났거나 압력이 P_MAX 를 넘은 셀이 하나라도 있으면 그 금속은 읽지 않는다."""
    if MIX not in run.rules.get('allow', []) or any(j not in run.dft for j in mix_jobs()):
        return {}
    out, h = {}, np.asarray(run.cells['frame_pos'], float)
    for m in reversed(STAGES['A']):
        c2 = P, L = pair(m)
        own = {c: [eased(run.dft[f'{c}/u{k}']) - eased(run.final(c)) for k in (1, 2)] for c in c2}
        dD = [a - b for a, b in zip(own[P], own[L])]
        why = [f'{c}/u{k}: {w}' for c in c2 for k in (1, 2) for r in [run.dft[f'{c}/u{k}']]
               for w in [x for ok, x in ((not left_site(r['sym'], r['pos'], run.cells['cell'], h[4:28], h[:4], c.split('_')[1])[0], '금속이 넣은 자리를 떠났다'), (abs(r['P']) <= P_MAX, f"압력이 {r['P']:+.1f} GPa 다")) if not ok]]
        big = max(map(abs, dD))
        kind = None if why else 'big' if big > MIX_BIG + 1e-9 else 'small' if big < MIX_SMALL - 1e-9 else 'between'
        o = dict(dD_dft=dD, dD_uma=swap_dD(run, m), by_cell=own, src={c: [run.dft[f'{c}/u{k}']['src'] for k in (1, 2)] for c in c2}, P_GPa={c: [run.dft[f'{c}/u{k}']['P'] for k in (1, 2)] for c in c2},
                 around={c: [s_around(r, run.cells['cell']) for r in [run.final(c)] + [run.dft[f'{c}/u{k}'] for k in (1, 2)]] for c in c2}, kind=kind, why=why, text='읽지 않는다 — ' + ' / '.join(why) if why else MIX_KO[kind].format(big))
        o['D_star_mixed'] = {T: [[x + d for x in metal(run, m, dense=dense)['at'][T]['D_star']] for d in dD] for T in (723, 823)}      # 섞은 무늬에서 읽었다면의 값 — 판정에는 안 쓴다
        if kind == 'small':                                      # 무늬의 몫이 작다 — DFT 값으로 폭을 다시 세어 판정한다
            g = gauge(run, dense=dense)
            r, stop = judge_metal(run, m, dense, swap=dD)
            out_of = [T for T in (723, 823) if g['eps'][T]['hi'] < G_KAM[T] / 2]
            o.update(W=r['W'], line=None if stop or r['hold'] else r['line'], again='값만 적는다 — ' + ' · '.join(stop + [r['hold']] * bool(r['hold'])) if stop or r['hold'] else
                     say(r['line'], HOST2_KO.format(' · '.join(map(str, out_of))) if out_of else g['needs_host'], r['line_by_end']))
        out[m] = o
    return out


def step_of(run, c):
    """부피를 한 걸음 옮긴 셀 → 두 부피의 압력 · 맞춘 바닥의 부피 · 탄성률 · 곡선에서 벗어난 양 · 못 쓰는 까닭."""
    a, b = run.final(c), run.dft[c + '/w0']
    why = step_bad(run, c)
    v0, e0, B0, res = eos2(a, b) if (a['P'] - b['P']) * (b['V'] - a['V']) > 0 else (None,) * 4
    return dict(P_GPa=[a['P'], b['P']], V=[a['V'], b['V']], V0=v0, B0_GPa=B0, residual_eV=res, bad=why)


def say(line, needs_host, ends=(0, 0)):
    """판정 문장 — 머리 + 조건 + 줄의 말 (개정 1 ㄴ). 줄 셋은 말하지 않는다는 말이라 머리와 조건이 없다. ends = 배치의 몫의 끝 하나만 볼 때의 줄 — 둘이 다르면 그 말을 덧붙인다 (개정 1 ㄷ)."""
    more = '. ' + SHARE_KO.format(*ends) if ends[0] != ends[1] else ''
    if line == 3:
        return LINE_KO[3] + more
    c = [x for x in (IF_KO.get(line), needs_host if isinstance(needs_host, str) else HOST_KO if needs_host else None) if x]
    return f"{HEAD_KO}, {LINE_KO[line]}" + (f" ({' · '.join(c)})" if c else '') + more


def read_raw(inp, raw, root=REPO):
    with tempfile.TemporaryDirectory() as t:
        R = os.path.join(t, 'run')
        os.makedirs(R)
        unpack(raw, inp, R)
        run, x = recheck(R)
        late = sorted(t for t, r in run.uma.items() if stand(r) != r['state'])      # 12-31 의 판이 멈추라고 적은 것 가운데 개정 3 이 살린 것
        if late:
            ok, why = ledger_ok(root, x['rules'])
            if not ok:
                raise Stop(f"{' · '.join(late)}: 셀 밖의 허수 모드 때문에 멈춘 기록이다 — 개정 3 이 있어야 읽는다 ({why})")
        return dict(read_out(run, x), imag_outside_the_cell=late)


def plain(o):
    """json 에 넣을 꼴 (수는 6 자리)."""
    if isinstance(o, dict):
        return {str(k): plain(v) for k, v in o.items()}
    if isinstance(o, (list, tuple, set)):
        return [plain(v) for v in (sorted(o) if isinstance(o, set) else o)]
    if isinstance(o, (float, np.floating)):
        return round(float(o), 6)
    return int(o) if isinstance(o, np.integer) else bool(o) if isinstance(o, np.bool_) else o


def main(argv=None):
    ap = argparse.ArgumentParser(description='도펀트 금속이 앉는 자리 — 계산의 도구')
    ap.add_argument('cmd', nargs='?', choices=('make', 'check', 'init', 'door', 'probe', 'next', 'left', 'prep', 'uma', 'done', 'status', 'export', 'upload', 'read'))
    for a in ('--out', '--inp', '--run', '--pp', '--tar', '--job', '--raw', '--json', '--rules', '--repo'):
        ap.add_argument(a)
    ap.add_argument('--workers', type=int, default=1)
    for a in ('--approved', '--look', '--no_push'):
        ap.add_argument(a, action='store_true')
    ap.add_argument('--selftest', action='store_true')
    ap.add_argument('--part', type=int, choices=(1, 2, 3, 4))
    a = ap.parse_args(argv)
    t0 = time.time()
    if a.selftest:
        return selftest(a.part)
    try:
        if a.cmd == 'make':
            print('만들었다 · 배치의 가짓수 [모두, 서로 다른 에너지]:', make(a.out, read_json(a.rules)))
        elif a.cmd == 'check':
            if a.approved:
                ok, why = ledger_ok(rules=load_inp(a.inp)['rules'])
                if not ok:
                    raise Stop(why)
                print('✅', why)
            check(a.inp) if not a.approved else check_sums(a.inp)
            print('✅ 입력 폴더가 맞다')
        elif a.cmd == 'init':
            print('✅', init(a.inp, a.run, a.pp, a.tar))
        elif a.cmd == 'door':
            door(load_inp(os.path.join(a.run, 'inp')), _load())
        elif a.cmd == 'probe':
            print(probe(a.run, a.look))
        elif a.cmd == 'next':
            kind, what, st = next_step(load_run(a.run)[0])
            print(kind, what if kind == 'DFT' else len(what) if kind == 'UMA' else ' / '.join(x for _, x in what) if kind == 'STOP' else what)
        elif a.cmd == 'left':
            print(left_s(load_run(a.run)[0]))
        elif a.cmd == 'prep':
            print(prep(a.run, a.job) or '끝난 출력이 있다')
        elif a.cmd == 'uma':
            print(cmd_uma(a.run, _load, t0, lambda *x: print(*x, flush=True), a.workers))
        elif a.cmd == 'done':
            print(done(a.run, a.job))
        elif a.cmd == 'status':
            print(status(a.run))
        elif a.cmd == 'export':
            print('UMA %d · DFT %d' % export(a.run, a.out))
        elif a.cmd == 'upload':
            upload(a.run, a.repo, no_push=a.no_push)
        elif a.cmd == 'read':
            r = plain(read_raw(a.inp, a.raw))
            write_json(a.json, r)
            print(json.dumps(r['state'], ensure_ascii=False))
            for m, x in r.get('metals', {}).items():
                d = {T: ' … '.join(f'{y:+.2f}' for y in x['at'][T]['D_star']) for T in ('723', '823')}
                print(f"{m}: 0 K {x['D0'] + x['vib0']:+.2f} · 723 K {d['723']} · 823 K {d['823']} eV · W {x['W']:.2f} · {x['text']}")
            for m, x in r.get('mix', {}).items():
                print(f"{m} · 섞은 무늬 둘에서 바뀌는 양: DFT {' · '.join(f'{v:+.2f}' for v in x['dD_dft'])} · UMA {' · '.join(f'{v:+.2f}' for v in x['dD_uma'])} eV · {x['text']}" + (f" → {x['again']}" if 'again' in x else ''))
        else:
            ap.print_help()
            return 2
    except Stop as e:
        print('⛔', e)
        return 3
    return 0
# ---------------------------------------------------------------- selftest — 가짜 세계
_MU = {'Li': -204.0, 'S': -317.7358107864108, 'P': -180.0, 'Cl': -440.0, 'Zn': -6000.0, 'Al': -60.0, 'Ga': -5000.0, 'In': -4000.0, 'Y': -1100.0, 'La': -900.0, 'Ge': -3000.0}
_FREQ = {'Li7': 4.879}                                           # 나머지는 5 THz — 눈금 반응의 진동의 몫이 0 → 823 K 에서 −0.062 eV 바뀌게


def _bm4(v0, B):
    """B' = 4 인 Birch–Murnaghan → (P(V) GPa, E(V) − E0 eV)."""
    x = lambda v: (v0 / v) ** (1 / 3)
    return (lambda v: 1.5 * B * (x(v) ** 7 - x(v) ** 5)), (lambda v: 9 * v0 * B / 160.21766 / 8 * (x(v) ** 2 - 1) ** 2)


class _World:
    """셀마다 에너지 · 압력 · 진동수를 정해 두고 과제와 잡의 답을 낸다. ex = {셀: DFT 에 더할 에너지 (eV/셀)}."""

    def __init__(self, inp, ex=None, P=None, B=None, dk=None, size=None, swap=None, delta=None, freq=None, ued=None, bad=None, jump=(), res=None, slip=None, stray=None, mix=None):
        self.mix = mix or {}                                      # 섞은 셀의 DFT 에너지에 더할 것 {셀: (무늬 1, 무늬 2)} (eV/셀)
        self.inp, self.ex, self.P, self.B, self.dk, self.res = inp, ex or {}, P or {}, B or {}, dk or {}, res or {}
        self.size, self.sw, self.delta, self.fr, self.ued = size or {}, swap or {}, delta or {}, dict(_FREQ, **(freq or {})), ued or {}
        self.stray = stray or {}                                  # DFT 가 이완하면서 금속이 옮겨 가는 거리 (Å)
        self.bad, self.jump, self.slip = bad or {}, set(jump), slip or {}      # jump = 416 원자에서 다른 배치로 넘어가 버리는 것 · slip = 부피를 옮길 때 원자 하나가 움직이는 거리

    def base(self, sym):
        return float(sum(_MU[s] for s in sym))

    def swp(self, c, i):
        v = self.sw.get(c, 0.0) if i else 0.0
        return v[i - 1] if isinstance(v, tuple) else v

    def freqs(self, c, n, reps):
        """진동수 — 하나 (모두 같다) 또는 (흔한 것, 무른 것의 수, 무른 것)."""
        v = self.fr.get(c, 5.0)
        a, k, b = v if isinstance(v, tuple) else (v, 0, v)
        return [[b] * k + [a] * (3 * n - k - 3 * (i == 0)) for i in range(int(np.prod(reps)))]

    def uma(self, run, t):
        c, j = t.split('/')
        a, k, box, D = j[0], int(j[1:]), np.asarray(self.inp['cells']['cell'], float), self.delta.get(c, {})
        r = dict(task=t, state=self.bad.get(t, 'ok'), P=0.0, fmax=0.002, steps=10, wall_s=1.0)
        mine = lambda: run.search((c,) if c in GCELLS else pair(cell_info(c)[0]))[1]
        if a in 'rxX':
            i = 'rxX'.index(a)
            sym, pos = start_of(self.inp, c, k, i)
            r['E'] = self.base(sym) + self.ued.get(c, 0.0) + D.get(a + str(k), {2: 0.0, 14: 0.02, 26: 0.0, 38: 0.0}.get(k, 0.1 + 0.013 * k)) + self.swp(c, i)
        elif a in 'hyY':
            r['src'] = run.source(t)
            g, q = divmod(k, 100)
            lo, i = q // NX * NX, q % NX
            e0, _, name = next(x for x in run.pool(c, lo + NX, 'rxX'['hyY'.index(a)]) if x[1] >= lo)      # 그 묶음의 가장 낮은 시작
            s, dn = run.struct(name), min([0.0] + [v for x, v in D.items() if x[0] == a and int(x[1:]) % 100 // NX * NX == lo])
            sym, pos = s['sym'], np.asarray(s['pos'])
            M = run.rules['hop_moves']
            r.update(E=e0 + D.get(a + str(k), 0.0), moves=M, T=RUNGS[i], accepted=M // 2, end=run.struct(r['src'])['pos'], trace=[round(run.struct(r['src'])['E'], 4)] + [round(e0 + dn + 0.005, 4)] * M)
            r['q'] = [dict(E=r['E'] + v, P=0.0, fmax=0.002, steps=5, pos=s['pos']) for v in (0.0, 0.05)]
        elif a == 'v':
            reps = REPS.get(c, (2, 2, 2))
            if c in CRYST:
                x = crystal(self.inp, run, c)
                sym, pos, box, r['E'] = x['sym'], x['pos'], np.asarray(x['cell'], float), self.base(x['sym'])
            else:
                r['src'] = run.lowest(c, mine())[k]
                s = run.struct(r['src'])
                sym, pos, r['E'] = s['sym'], s['pos'], s['E']
            r.update(freq_THz=[[f + 2.0 for f in x] for x in self.freqs(c, len(sym), reps)], reps=list(reps), push=[])      # 늘어난 셀의 진동 — 판정에 쓰이면 값이 크게 어긋난다
        elif a == 'z':
            r['src'], reps = f'{c}/v{k}', REPS.get(c, (2, 2, 2))
            s = run.uma[r['src']]
            sym, pos, r['E'] = s['sym'], s['pos'], s['E']
            if c in CRYST:
                box = np.asarray(crystal(self.inp, run, c)['cell'], float)
            r.update(freq_THz=self.freqs(c, len(sym), reps), reps=list(reps), push=[], dV=-0.03, moved=0.1)
            if str(r['state']).startswith('imag'):                # imag = 셀 안의 허수 · imag_out = 다른 파수 점에만 · imag_far = 다른 파수 점에만인데 자리까지 떠났다
                r['freq_THz'][0 if r['state'] == 'imag' else -1][0] = -0.6
                r.update(state='imag', moved=1.4 if r['state'] == 'imag_far' else 0.1)
        elif a == 't':
            r['src'] = unlike(run.pool(c, mine()))[k // NPAT][2]
            sym, pos = self.inp['cells']['host']['sym'], self.inp['cells']['host']['pos']
            r.update(E=self.base(sym) + 0.3 + {4: 0.0, 17: 0.01, 30: 0.02}.get(k, 0.1 + 0.001 * k), moved=1.4 if t in self.jump else 0.2)
        else:
            r['src'] = run.size(c)['put'][k][1]
            y = run.uma[r['src']]
            s = run.struct(y['src'])
            sym = list(s['sym']) + 7 * list(y['sym'])
            pos = np.vstack([s['pos']] + [np.asarray(y['pos']) + np.asarray(v) @ box for v in list(itertools.product((0, 1), repeat=3))[1:]]) + 1.0
            r['E'], box = s['E'] + 7 * y['E'] + self.size.get(c, 0.0), 2 * box
            if t in self.jump:
                pos[200] += [0, 1.2, 0]
        r.update(n=len(sym), V=float(abs(np.linalg.det(box))), sym=list(sym), pos=pos if isinstance(pos, list) else np.round(pos, 6).tolist())
        return r

    def dft_E(self, run, job):
        """→ (eV, GPa)"""
        c, j = job.split('/')
        D = job_def(run, self.inp, job)
        e = self.base(D['sym']) + self.ex.get(c, 0.0)
        if c == 'LiCl':
            return e + 0.5 * (LEN[int(j[1])] - 1.0) ** 2 * 100, 0.0
        if j == 'w0':                                             # 진짜 상태방정식을 따라간다 (탄성률은 이 세계의 것 · 기본 27 GPa)
            a, B = run.final(c), self.B.get(c, 27.0)
            lo, hi = a['V'] * 0.8, a['V'] * 1.3
            for _ in range(80):
                m = (lo + hi) / 2
                lo, hi = (m, hi) if _bm4(m, B)[0](a['V']) < a['P'] else (lo, m)
            p, u = _bm4(lo, B)
            v = abs(np.linalg.det(np.asarray(D['cell'], float)))
            return a['E'] + u(v) - u(a['V']) + self.res.get(c, 0.0), p(v)
        if j[0] == 's':
            e += 0.5 + 0.1 * D['src']
        elif j[0] == 'u':
            e += self.mix.get(c, (0.0, 0.0))[int(j[1:]) - 1]
        elif j == 'x1':
            e += 0.05
        elif j == 'kd':
            e += self.dk.get(c, 0.0)
        return e, self.P.get(c, 0.0)

    def dft(self, run, job):
        D = job_def(run, self.inp, job)
        e, p = self.dft_E(run, job)
        x = np.array(D['pos'], float)
        if job.endswith('/w0') and job[:-3] in self.slip:
            x[-1] += [0, self.slip[job[:-3]], 0]
        if job.split('/')[0] in self.stray and job.split('/')[1][0] == 'x':
            x[next(i for i, s in enumerate(D['sym']) if s in Q)] += [self.stray[job.split('/')[0]], 0, 0]
        return dict(job=job, E=e, P=p, V=float(abs(np.linalg.det(D['cell']))), fmax=0.01, ts=0.0, src=D['src'], sym=D['sym'], pos=np.round(x, 6).tolist(), n_scf=10, wall_s=3600.0, ram='', segs=[])


def _simulate(w, rules, limit=4000, hours=None):
    """기억 안에서 끝까지 → (run, 끝난 꼴, 내용, 단계, 지나온 차례)."""
    run = Run({}, {}, rules, {}, w.inp['cells'])
    seq = []
    for _ in range(limit):
        kind, what, st = next_step(run)
        if kind == 'UMA':
            for t in what:
                run.uma[t] = w.uma(run, t)
            seq += what
        elif kind == 'DFT':
            run.dft[what] = w.dft(run, what)
            seq.append(what)
        else:
            return run, kind, what, st, seq
        if hours:
            run.cost[st] = run.cost.get(st, 0) + hours
    raise AssertionError('끝나지 않는다')


def _f1(nu, T):
    """진동자 하나의 자유에너지 — 시험이 따로 셈하는 길 (eV)."""
    x = nu * 1e12 * 6.62607015e-34 / 1.602176634e-19
    k = 1.380649e-23 / 1.602176634e-19 * T
    return x / 2 + (k * math.log(1 - math.exp(-x / k)) if T else 0.0)


def _fake_pw(text, E_eV, P_GPa, md5, move=0.0, stop=None, **bad):
    """우리 입력 → pw.x 7.4.1 꼴의 출력. stop = 걸음 수 (그 걸음까지만 쓰고 끊긴 것) · bad = 일부러 틀리게 할 것."""
    sym, pos, cell = read_in(text)
    pos, cell = np.asarray(pos), np.asarray(cell)
    if bad.get('shift'):
        pos = pos + np.eye(3)[0] * 0.01
    relax, el = "'relax'" in text, list(dict.fromkeys(sym))
    n, s = (lambda v: (tuple(v[:3]), tuple(v[3:])))([int(x) for x in text.split('K_POINTS automatic\n')[1].split()])
    alat = np.linalg.norm(cell[0]) / BOHR_A
    L = [f"     Program PWSCF v.{bad.get('version', '7.4.1')} starts on 30Dec2026 at 10: 0: 0 ", '']
    if not bad.get('cpu'):
        L += ['     GPU acceleration is ACTIVE.  1 visible GPUs per MPI rank', '']
    L += ['     bravais-lattice index     =            0', f'     lattice parameter (alat)  = {alat:12.4f}  a.u.', f'     number of atoms/cell      = {len(sym):12d}',
          f"     kinetic-energy cutoff     = {bad.get('ecut', 52.0):12.4f}  Ry", '     charge density cutoff     =     520.0000  Ry', '     scf convergence threshold =      1.0E-08']
    if relax:
        L += ['     nstep                     =          200', '']
    L += [f'     celldm(1)={alat:11.6f}  celldm(2)=   0.000000  celldm(3)=   0.000000', '', '     crystal axes: (cart. coord. in units of alat)']
    L += [f'               a({i + 1}) = ( {v[0]:10.6f} {v[1]:10.6f} {v[2]:10.6f} )  ' for i, v in enumerate(cell / (alat * BOHR_A))]
    for i, m in enumerate(md5):
        L += [f'     PseudoPot. # {i + 1:1d} for {el[i]} read from file:', f'     ../pseudo/{el[i]}.UPF', f"     MD5 check sum: {'0' * 32 if bad.get('pp') and i == 0 else m}"]
    L += ['', '     site n.     atom                  positions (alat units)']
    L += [f'     {i + 1:5d}           {a:2s}  tau({i + 1:4d}) = ( {p[0]:11.7f}  {p[1]:11.7f}  {p[2]:11.7f}  )' for i, (a, p) in enumerate(zip(sym, pos / (alat * BOHR_A)))]
    L += ['', f"     number of k points= {n_kpts((n, s)) + bad.get('dk', 0):5d}  Gaussian smearing, width (Ry)=  0.0100", '', '     Estimated max dynamical RAM per process >       6.10 GB', '']

    def scf(e, x, conv=True):
        o = ['     iteration #  1     ecut=    52.00 Ry     beta= 0.30', '']
        if not conv:
            return o + ['     convergence NOT achieved after 200 iterations: stopping', '']
        o += [f'!    total energy              = {e / RY_EV:17.8f} Ry', f"     smearing contrib. (-TS)   = {bad.get('ts', -0.0):17.8f} Ry", '     convergence has been achieved in   1 iterations', '',
              '     Forces acting on atoms (cartesian axes, Ry/au):', '']
        o += [f'     atom {i + 1:4d} type  1   force =     0.00010000    0.00000000    0.00000000' for i in range(len(sym))]
        o += ['', '     Total force =     0.000700     Total SCF correction =     0.000001', '',
              f'          total   stress  (Ry/bohr**3)                   (kbar)     P=  {P_GPa * 10:12.4f}'] + [f'   0.00000000   0.00000000   0.00000000  {P_GPa * 10:12.2f}        0.00        0.00'] * 3 + ['']
        return o
    if bad.get('error'):
        return '\n'.join(L + ['     Error in routine cdiaghg (1):', '     problems computing cholesky', '']) + '\n'
    if not relax:
        L += scf(E_eV, pos, not bad.get('noconv'))
    else:
        for i in range(1, 4):
            x = pos + np.eye(3)[1] * move * i / 3
            L += scf(E_eV + 0.3 * (3 - i), x, not (bad.get('noconv') and i == 2))
            if i < 3:
                L += [f'     number of scf cycles    = {i:3d}', f'     number of bfgs steps    = {i - 1:3d}', '', 'ATOMIC_POSITIONS (angstrom)']
                L += [f'{a:2s}  ' + ' '.join(f'{v:16.10f}' for v in p) for a, p in zip(sym, pos + np.eye(3)[1] * move * (i + 1) / 3)] + ['']
            if stop == i and bad.get('end'):                         # 스스로 멈춘 것 — 시간 · 걸음 상한 · BFGS
                w = dict(time='     Maximum CPU time exceeded', exhaust='     The maximum number of steps has been reached.', bfgs='     bfgs failed after   3 scf cycles and   2 bfgs steps, convergence not achieved')[bad['end']]
                return '\n'.join(L + [w, '', f"     PWSCF        :   10m 2.40s CPU   {bad.get('wall', '20m 3.40s')} WALL", '', '   JOB DONE.', '']) + '\n'
            if stop == i:
                return '\n'.join(L + (['     Error in routine cdiaghg (1):', '     problems computing cholesky', ''] if bad.get('late') else [])) + '\n' + '     iteration #  1     ecut= '
        L += ['     bfgs converged in   3 scf cycles and   2 bfgs steps', '     (criteria: energy <  1.0E-05 Ry, force <  1.0E-03 Ry/Bohr)', '', '     End of BFGS Geometry Optimization', '',
              f'     Final energy             = {E_eV / RY_EV:17.8f} Ry', 'Begin final coordinates', '', 'ATOMIC_POSITIONS (angstrom)']
        L += [f'{a:2s}  ' + ' '.join(f'{v:16.10f}' for v in p) for a, p in zip(sym, pos + np.eye(3)[1] * move)] + ['End final coordinates', '']
    if stop:
        return '\n'.join(L[:-30]) + '\n'
    return '\n'.join(L + ['     PWSCF        :   10m 2.40s CPU   20m 3.40s WALL', '', '   JOB DONE.', '']) + '\n'


def _toy_pot(kind, **k):
    """작은 퍼텐셜 — 'cos' (원자마다 같은 우물 — 한 우물에 둘이 들어가기도 해서 이걸 쓰는 시험은 TOUCH 를 끈다) · 'rel' (두 원자의 상대 좌표 u 의 함수 → 에너지와 기울기) · 'fn' (좌표 전체의 함수 → 에너지와 힘) · 'box' (좌표와 셀 길이의 함수)."""
    from ase.calculators.calculator import Calculator, all_changes

    class _Pot(Calculator):
        implemented_properties = ['energy', 'forces', 'stress']
        n = 0

        def calculate(self, atoms=None, properties=('energy',), system_changes=all_changes):
            super().calculate(atoms, properties, system_changes)
            type(self).n += 1
            x = atoms.get_positions()
            if kind == 'cos':
                L = np.array([next((v / m for m in (1, 2, 3, 4) for b in k.get('base', ()) if abs(v / m - b) < 0.02), v) for v in atoms.cell.lengths()])      # 늘린 셀이면 작은 셀의 길이로 — 우물의 간격이 같게
                w = 2 * np.pi * np.round(L / 2.5) / L
                e, f = 0.3 * (1 - np.cos(w * x)).sum(), -0.3 * w * np.sin(w * x)
            elif kind == 'fn':
                e, f = k['f'](x)
            elif kind == 'box':
                e, f = k['f'](x, atoms.cell.lengths())
            else:
                e, g = k['f'](x[1] - x[0])
                f = np.zeros_like(x)
                f[0], f[1] = g, -np.asarray(g)
            p = k['P'](*(atoms.get_volume(), x)[:k['P'].__code__.co_argcount - len(k['P'].__defaults__ or ())]) / 160.21766208 if 'P' in k else 0.01      # GPa → eV/Å³ · 부피 (와 좌표) 의 함수
            self.results = dict(energy=float(e), forces=np.asarray(f, float), stress=np.array([-p] * 3 + [0.0] * 3))
    return _Pot()


def _fake_tar(path, z):
    with tarfile.open(path, 'w:gz') as tf:
        for el, v in z.items():
            b = f'<UPF version="2.0.1">\n<PP_HEADER element="{el}" z_valence="{v:.2f}"/>\n</UPF>\n'.encode()
            i = tarfile.TarInfo(f'pbe/{el.lower()}_pbe_v1.4.uspp.F.UPF')
            i.size = len(b)
            tf.addfile(i, io.BytesIO(b))


_BASE = {'Li7': 1.2, 'host': -0.24, 'Zn_P': 0.98, 'Ge_P': -0.90, 'Al_P': 0.0, 'La_P': 1.30, 'Ga_P': 0.36, 'In_P': 0.44, 'Y_P': 0.80}      # 눈금 +0.30 eV/화학식 (에너지만)


def selftest(part=None):
    """네 토막 (구조와 UMA · 판정의 셈 · 멈추는 때 · 폴더) 을 한꺼번에 돌린다. part 를 주면 그 토막만."""
    if part is None:
        ps = [subprocess.Popen([sys.executable, '-B', '-W', 'ignore', os.path.abspath(__file__), '--selftest', '--part', str(i)], stdout=subprocess.PIPE, text=True) for i in (1, 2, 3, 4)]
        out = [p.communicate()[0].rstrip('\n') for p in ps]
        n = [re.search(r'(\d+)/(\d+)$', o) for o in out]
        print('\n'.join(o.rsplit('\n', 1)[0] if m else o + '\n  ✗ 이 토막이 끝까지 가지 못했다' for o, m in zip(out, n)))
        print(f'{sum(int(m.group(1)) for m in n if m)}/{sum(int(m.group(2)) for m in n if m)}')
        return int(any(p.returncode for p in ps) or None in n)
    res = []

    def t(name, ok):
        res.append(bool(ok))
        print(('  ✓ ' if ok else '  ✗ ') + name, flush=True)
        if not ok and os.environ.get('MS_STOP_FIRST'):          # 일부러 깨 볼 때 — 첫 빨강에서 끝낸다
            sys.exit(1)

    def stops(name, fn, word):
        try:
            fn()
            t(f'{name} (멈추지 않았다)', False)
        except Stop as e:
            t(name if word in str(e) else f'{name} — 다른 까닭: {e}', word in str(e))

    h = Host()
    st = {k: h.starts(k)[0] for k in KEYS}
    inp = dict(starts=st, cells=make_cells(h), rules=dict(gens=3, hop_moves=20, allow=['gauge', 'pair']))
    {1: _test_parts, 2: _test_judge, 3: _test_stops, 4: _test_disk}[part](t, stops, h, inp)
    print(f'{sum(res)}/{len(res)}')
    return 0 if all(res) else 1


def _test_parts(t, stops, h, inp):
    """카드와 개정의 수 · 시작 배치 · 진동 · 이완 · 옮겨 찾기 · UMA 과제."""
    global TOUCH, PUSH_MAX, STEP_A
    st = inp['starts']
    # ---- 카드 · 개정 1 과 같은 수인가
    card = open(os.path.join(REPO, CARD), encoding='utf-8').read()
    t('카드의 지문', sha_txt(card) == CARD_SHA)
    for s in ('W = 0.30 eV 로 시작한다', '0.40 eV 를 넘으면', '0.60 을 넘으면 멈추고 묻는다', 'B = 21.7 과 32.5 GPa',
              'ecutwfc 52 · ecutrho 520 Ry · gaussian 0.01 Ry · nspin 1 · nosym · conv_thr 1e-8 · mixing plain 0.3 · electron_maxstep 200'):
        t(f'카드에 있는 글: {s[:34]}…', s in card)
    am = next((x for x in read_json(os.path.join(REPO, 'db/governance/decisions.json'))['decisions'] if x['id'] == AMEND), {})
    text = am.get('rules_text', '')
    for s in ('| +0.199 | +0.1465 | +0.1370 | +0.07 |', '| — | −0.2723 | −0.3411 | — |', '| — | −0.0659 | −0.0954 | −0.07 |', '| — | 0.0599 | 0.1087 | 0.11 |', 'G = 2g = 0.12 (723 K) · 0.22 (823 K)', '기준은 −0.062 이고, 허용 차 ± 0.10',
              '온도 여섯 (823 · 624 · 473 · 358 · 271 · 205 K)', '서른 걸음마다 이웃한 온도끼리 배치를 바꾸고, 이것을 여덟 번 되풀이한다', '| Zn | −0.21 … +0.46 | −0.33 … +0.43 |', '| −0.09 … +0.46 | −0.16 … +0.46 |', '| Ge | +0.02 … +0.47 | −0.01 … +0.50 |',
              '양 끝에서 모두 성립하는 말만', '판정 폭 W 는 0.27 에서 시작하고, 멈추는 선은 0.47', '−0.06 일 때와 −0.34 eV/화학식일 때 (823 K · 723 K 는 온도에 비례)', '(723 K −0.46 · 823 K −0.58 eV)', "'Li 배치의 몫이 정해지면 달라질 수 있다'",
              '도핑 셀은 0.10 eV, Li₇PS₆ 과 호스트는 셀마다 0.20 eV', '넷 (시작 48 개) 까지', '2 × 2 × 2 로 늘린 셀', '허수가 0.5 THz 를 넘으면', '(세 번까지)', '바닥을 1.0 THz 로 바꿔 줄이 달라지면', '한 변 13 – 19 Å',
              '배치 여덟까지에서', '열둘까지 만들어', '1.0 Å 넘게 안 움직인 것만', '(셋까지)', 'V(1 + P/B)', "(B′ = 4)", 'Li₂S 6 × 6 × 6 · β-Li₃PS₄ 4 × 3 × 2 · LiCl 6 × 6 × 6 (옮긴 격자)', 'D*(Zn) − D*(Ge) 가 0.30 eV 보다 작으면'):
        t(f'개정 1 에 있는 글: {s[:40]}…', s in text)
    t('원장의 수가 도구와 같다 (개정 1 의 machine)', am.get('machine') == machine(dict(gens=8, hop_moves=30)))
    t('손으로 옮긴 수: g · G · 카드 밖의 나머지 폭', all(abs(G_KAM[T] - x) < 1e-9 for T, x in ((723, 0.0599), (823, 0.1087))) and abs(W_REST ** 2 - 0.0719) < 1e-12 and round(math.sqrt(0.0719 - 0.15 ** 2 + 0.20 ** 2), 2) == 0.30 and abs(W_MAX - round(W_REST, 2) - (0.50 - 0.30)) < 1e-9)

    # ---- 시작 배치
    chg = {'Li': 1, 'P': 5, 'S': -2, 'Cl': -1, **Q}
    same = {}
    for c in ['Li7', 'host'] + [c for m in Q for c in pair(m)]:
        x = [start_of(inp, c, k) for k in range(NMAX)]
        ok = all(sum(chg[s] for s in a) == 0 for a, _ in x) and len({tuple(a) for a, _ in x}) <= (4 if c.endswith('_P') else 1)
        d = [h.dist(p, p) + 9 * np.eye(len(p)) for _, p in x]
        same[c] = ok and min(float(v.min()) for v in d) > 1.6
    t('시작 배치: 짝수 번은 점전하 에너지가 낮은 것 · 홀수 번은 고르게 뽑은 것 (묶음마다 여섯씩)', all([s['kind'] for s in v] == ['low', 'draw'] * (NMAX // 2) for k, v in st.items() if k != 'host'))
    t('시작 배치: 호스트는 0 번이 받은 구조이고 나머지는 고르게 뽑은 것 (Li 스물넷)', [s['kind'] for s in st['host']] == ['low'] + ['draw'] * (NMAX - 1) and np.abs(start_of(inp, 'host', 0)[1] - h.X).max() <= JIT + 1e-6
      and start_of(inp, 'host', 5)[0] == h.sym and min(np.sort(h.dist(start_of(inp, 'host', k)[1][28:], h.X[28:]).min(1))[-1] for k in range(1, NMAX)) > 1.5)
    t('시작 배치: 모든 셀이 중성이고 원자가 1.6 Å 안으로 붙지 않는다', all(same.values()))
    t('시작 배치: 셀마다 원자 수 (P 자리 55 · 54 · 53 · Li 자리 51 · 50 · 49 · Li7PS6 56)', [len(start_of(inp, c, 0)[0]) for c in ('Zn_P', 'Al_P', 'Ge_P', 'Zn_Li', 'Al_Li', 'Ge_Li', 'Li7', 'host')] == [55, 54, 53, 51, 50, 49, 56, 52])
    t('시작 배치: 짝수 번은 점전하 에너지가 낮은 차례', all([x['e'] for x in st[k][0::2]] == sorted(x['e'] for x in st[k][0::2]) and st[k][0]['e'] == 0 for k in KEYS if k not in ('q4_P', 'host')))
    t('시작 배치: 같은 배치가 되풀이되지 않는다 (흔든 것까지)', all(len({canon([x['cat'], x['jit']]) for x in st[k]}) == NMAX for k in KEYS))
    a = h.all_ways('q3_Li')
    q = h.q0.copy()
    q[28 + a[7][1]] = 3
    q[[28 + j for j in a[7][2]]] = 0
    t('시작 배치: 빠른 셈의 점전하 에너지 = 바로 셈한 것', abs(h.e(q) - a[7][0]) < 1.1e-3)
    s0, s1, s2 = (start_of(inp, 'Al_P', 0, swap=i) for i in (0, 1, 2))
    ch = [[i for i, (x, y) in enumerate(zip(s0[0], s[0])) if x != y] for s in (s1, s2)]
    t('⑨ 의 셀: 자유 S 둘과 Cl 둘만 바뀌고 좌표는 그대로다 (두 무늬 다)', all(len(x) == 4 and sorted(s0[0][i] for i in x) == ['Cl', 'Cl', 'S', 'S'] and set(x) <= set(h.free_s + h.cl) for x in ch) and np.array_equal(s0[1], s1[1]) and np.array_equal(s0[1], s2[1]) and ch[0] != ch[1])
    e = {}
    for a in itertools.combinations(h.free_s, 2):
        for b in itertools.combinations(h.cl, 2):
            q = h.q0.copy()
            q[list(a)], q[list(b)] = -1.0, -2.0
            e[tuple(sorted(a + b))] = round(h.e(q), 2)
    n = Counter(e.values())
    t('⑨ 의 무늬: 첫째는 점전하 에너지가 가장 낮은 무리 (둘뿐) · 둘째는 서른둘이 속한 무리', [n[e[tuple(x)]] for x in ch] == [2, 32] and e[tuple(ch[0])] == min(e.values()))
    t('흔들기는 이름으로 정해지고 크기를 넘지 않는다', np.array_equal(jitter(9, 'x', .05), jitter(9, 'x', .05)) and not np.array_equal(jitter(9, 'x', .05), jitter(9, 'y', .05)) and np.linalg.norm(jitter(99, 'x', .05), axis=1).max() <= .05 + 1e-12)

    # ---- DFT 입력의 설정 (카드 3b 를 손으로 옮긴 것과)
    pos, cell = [[0, 0, 0], [2.5] * 3], np.eye(3) * 5
    nl = [dict(re.findall(r'^  (\w+) = (.+)$', qe_input(['Li', 'Cl'], pos, cell, K_MAIN, r, {'Li': 'a.UPF', 'Cl': 'b.UPF'}), re.M)) for r in (True, False)]
    both = {'prefix': "'x'", 'outdir': "'./tmp'", 'pseudo_dir': "'../../pseudo'", 'tstress': '.true.', 'tprnfor': '.true.', 'disk_io': "'low'", 'max_seconds': '21600', 'ibrav': '0', 'nat': '2', 'ntyp': '2',
            'ecutwfc': '52.0', 'ecutrho': '520.0', 'occupations': "'smearing'", 'smearing': "'gaussian'", 'degauss': '0.01', 'nspin': '1', 'nosym': '.true.',
            'conv_thr': '1.0e-08', 'mixing_mode': "'plain'", 'mixing_beta': '0.3', 'electron_maxstep': '200'}
    t('입력: 카드 3b 의 설정 그대로 (이완 · 단일점)', nl == [{**both, 'calculation': "'relax'", 'nstep': '200', 'etot_conv_thr': '1.0e-05', 'forc_conv_thr': '1.0e-03', 'ion_dynamics': "'bfgs'"}, {**both, 'calculation': "'scf'"}])
    gap = lambda cell, k: max(np.linalg.norm(b) / n for b, n in zip(2 * np.pi * np.linalg.inv(np.asarray(cell, float)).T, k[0]))
    p = inp['cells']['Li2S_prim']['cell']
    t('기준 결정의 k 간격이 도핑 셀의 것 (0.312 Å⁻¹) 보다 성기지 않다', abs(gap(h.cell, K_MAIN) - 0.3124) < 1e-3 and gap(p, K_REF['Li2S']) < 0.32 and gap(inp['cells']['beta']['cell'], K_REF['beta']) < 0.313 and gap(np.array(job_def(Run({}, {}, {}), inp, 'LiCl/p6')['cell']), K_REF['LiCl']) < 0.36)

    # ---- 진동 · 이완
    mu = 1 / (1 / MASS['Li'] + 1 / MASS['S'])
    at = atoms(['Li', 'S'], [[1, 1, 1], [3, 1, 1]], np.eye(3) * 20)
    at.calc = _toy_pot('rel', f=lambda r: (1.5 * (np.linalg.norm(r) - 2) ** 2, 3 * (np.linalg.norm(r) - 2) * r / np.linalg.norm(r)))
    ms = np.array([MASS['Li'], MASS['S']])
    f, _ = modes(dynmat(hessian(at), (1, 1, 1), ms, (0, 0, 0)), ms)
    want = math.sqrt(3 * 1.602176634e-19 * 1e20 / (mu * 1.66053906660e-27)) / (2 * math.pi) / 1e12
    t('진동: 용수철 하나의 진동수를 바로 셈한 값과 (원자 둘 · 모드 셋)', len(f) == 3 and abs(f[-1] - want) < 2e-3 * want and abs(f[0]) < 0.05)

    def chain(x, L, k=2.0, a=4.0):                                # x 쪽으로만 이어진 두 원자 사슬 (용수철이 어느 방향으로나 같다) — 답을 아는 진동
        n, e, f = len(x) // 2, 0.0, np.zeros_like(x)
        A, B = np.arange(n) * 2, np.arange(n) * 2 + 1
        for s in (1, -1):
            u = x[B][None] - x[A][:, None] - s * np.array([a / 2, 0, 0])
            u -= L * np.round(u / L)
            i, j = np.where(np.linalg.norm(u, axis=-1) < 0.5)
            e += 0.5 * k * (u[i, j] ** 2).sum()
            np.add.at(f, A[i], k * u[i, j])
            np.add.at(f, B[j], -k * u[i, j])
        return e, f
    at = atoms(['Li', 'S'], [[0, 0, 0], [2.0, 0, 0]], np.eye(3) * 4.0)
    at.calc = _toy_pot('box', f=chain)
    F = bands(hessian(at, (2, 2, 1)), (2, 2, 1), ms)
    w = lambda x: math.sqrt(x) * THZ
    up, edge = [w(4 / mu)] * 3, [w(4 / MASS['S'])] * 3 + [w(4 / MASS['Li'])] * 3
    t('진동: 두 원자 사슬 — Γ 셋 · 사슬 방향의 끝은 2k/m 둘 · 옆 방향은 Γ 와 같고 0 이 셋 더 (파수의 차례까지)', [len(x) for x in F] == [3, 6, 6, 6] and np.allclose(F[0], up, atol=1e-6) and np.allclose(F[1], [0, 0, 0] + up, atol=1e-3)
      and np.allclose(F[2], edge, atol=1e-6) and np.allclose(F[3], edge, atol=1e-6))

    def dw(c):                                                    # 안장점 (u = 0) 에서 두 우물로 — 깊이가 다르다 (−0.0309 · −0.0835 eV)
        def f(r):
            u = r - np.array([2.0, 0, 0])
            return -0.4 * u[0] ** 2 + c * u[0] ** 3 + 0.8 * u[0] ** 4 + u[1] ** 2 + u[2] ** 2, np.array([-0.8 * u[0] + 3 * c * u[0] ** 2 + 3.2 * u[0] ** 3, 2 * u[1], 2 * u[2]])
        return f
    vv = [vib_task(atoms(['Li', 'S'], [[1, 1, 1], [3, 1, 1]], np.eye(3) * 20), _toy_pot('rel', f=dw(c)), (2, 1, 1)) for c in (0.2, -0.2)]
    t('⑦ 허수 진동: 양쪽으로 밀어 보고 낮은 쪽으로 간다 (깊은 우물이 어느 쪽에 있든)', all(abs(x['E'] + 0.08353) < 1e-4 for x in vv))
    v = vv[0]
    t('⑦ 허수 진동: 안장점에서 밀어 바닥으로 내려간다 · 파수 점마다 적는다', len(v['push']) == 1 and v['freq_THz'][0][0] > 0 and v['push'][0]['imag_THz'] > 3 and v['state'] == 'ok' and [len(x) for x in v['freq_THz']] == [3, 6] and v['reps'] == [2, 1, 1])
    t('⑦ 밀어서 얻은 에너지를 적는다', v['push'][0]['dE_eV'] is not None and abs(v['push'][0]['dE_eV'] + 0.0835) < 1e-3)
    r0 = np.array([2.0, 0, 0])
    sad = lambda r: (-0.0022 * (r - r0)[0] ** 2 + ((r - r0)[1:] ** 2).sum(), np.array([-0.0044 * (r - r0)[0], 2 * (r - r0)[1], 2 * (r - r0)[2]]))
    v = vib_task(atoms(['Li', 'S'], [[1, 1, 1], [3, 1, 1]], np.eye(3) * 20), _toy_pot('rel', f=sad), (2, 1, 1))
    t(f"⑦ 0.5 THz 아래의 허수 ({v['freq_THz'][0][0]:.2f} THz) 는 밀지 않는다", v['push'] == [] and -0.5 < v['freq_THz'][0][0] < -0.3)
    d = [apart_thz([x, 2.0], [y, 2.0]) for x, y in ((3.0, 3.3), (-3.0, 0.6), (0.1, -0.1), (0.45, 0.2), (0.6, 0.3))]
    t('진동수의 차: 0.5 THz 위는 그대로에 가깝고 (3.0 과 3.3 → 0.29), 0 근처의 잡음은 부호가 바뀌어도 작게 센다 (0.1 과 −0.1 → 0.02)', np.allclose(d, [(3.3 ** 2 - 9) / 6.6, (9 + .36) / 6, .02 / 1, (.2025 - .04) / 1, (.36 - .09) / 1.2]))
    stops('진동: 키운 셀의 Γ 가 작은 셀과 다르면 멈춘다', lambda: vib_task(atoms(['Li', 'S'], [[0, 0, 0], [2.0, 0, 0]], np.eye(3) * 4.0), _toy_pot('box', f=lambda x, L: chain(x, L, 2.0 if len(x) == 2 else 2.2)), (2, 1, 1)), '작은 셀과')
    t('압력의 부호: 누르는 쪽이 +', abs(pressure(at) - 0.01 * 160.21766) < 1e-3)
    f3 = [sorted(np.random.default_rng(i).uniform(1, 9, 6 if i else 3).tolist()) for i in range(4)]
    want = lambda T: (sum(_f1(x, T) for v in f3 for x in v) + sum(_f1(x, T) for v in f3[1:] for x in v[:3]) / 3) / 4
    t('진동 자유에너지 = 진동자 하나씩 따로 셈한 합 ÷ 파수 점의 수 (0 K · 823 K) · Γ 의 병진 셋의 자리는 이웃 파수 점의 가장 낮은 셋의 평균', all(abs(fvib(f3, T) - want(T)) < 1e-6 for T in (0, 723.0, 823.0)))
    t('0.5 THz 아래는 허수든 실수든 0.5 THz 로 둔다 (0 을 지날 때 값이 뛰지 않는다) · 바닥을 바꿀 수 있다', all(abs(fvib([[x, 5.0], [5.0] * 5], 823.0, fl) - (_f1(max(fl, 0.5), 823.0) + 9 * _f1(5.0, 823.0)) / 2) < 1e-6 for x in (-0.6, -0.01, 0.01, 0.49) for fl in (0.5, 1.0))
      and abs(fvib([[0.51], [5.0] * 4], 823.0) - (_f1(0.51, 823.0) + 7 * _f1(5.0, 823.0)) / 2) < 1e-6)
    stops('파수 점이 하나뿐이면 멈춘다', lambda: fvib([[5.0] * 3], 823.0), '하나뿐')
    x = soft(dict(freq_THz=[[-0.7, -0.2, 0.25, 5.0], [-0.9, 0.4, 0.6, 5.0, 5.0, 5.0, 5.0]]))
    lift = lambda v: _f1(1.0, 823) - _f1(v, 823)
    t('작은 진동수를 센다 (파수 점마다 0.5 아래 셋 · 둘 · 허수 셋 · 0.5 를 넘는 허수 둘) · 바닥을 1.0 으로 올려서 바뀐 값', [x[k] for k in ('points', 'below', 'imag', 'left', 'lowest_THz', 'lowest_gamma_THz')] == [2, [3, 2], 3, 2, -0.9, -0.7] and abs(x['lift_eV'] - (7 * lift(0.5) + 2 * lift(0.6)) / 2) < 1e-6)
    x = np.linspace(.94, 1.06, 7)
    V0, B0 = 34.0, 30 / 160.21766
    E = [9 * V0 * B0 / 16 * (((1 / s) ** (2 / 3) - 1) ** 3 * 4.2 + ((1 / s) ** (2 / 3) - 1) ** 2 * (6 - 4 * (1 / s) ** (2 / 3))) for s in x]
    r = bm3(x * V0, E)
    t('부피 곡선: 정한 V0 · B0 가 그대로 나온다', abs(r[0] - V0) < 1e-3 and abs(r[2] - 30) < 0.05 and abs(r[1]) < 1e-6)
    stops('부피 곡선: 바닥이 없으면 멈춘다', lambda: bm3(x * V0, -np.asarray(E)), '바닥')
    stops('부피 곡선: 바닥이 훑은 범위 밖이면 멈춘다', lambda: bm3(x * V0 * 1.0, [(s - 1.2) ** 2 for s in x]), '바닥')
    p, u = _bm4(1000.0, 28.0)
    a, b = (dict(V=v, P=p(v), E=u(v) - 7.0) for v in (930.0, 995.0))
    r = eos2(a, b)
    t('부피 한 걸음: 두 부피의 압력과 에너지에서 V0 · E0 · B0 가 그대로 나온다 (어느 쪽에서 떠나도)', np.allclose(r, (1000.0, -7.0, 28.0, 0.0), atol=1e-3) and np.allclose(eos2(b, a), (1000.0, -7.0, 28.0, 0.0), atol=1e-3) and abs(p(930.0) - 28 * 0.0838) < 0.05)
    t('부피 한 걸음: 둘째 점의 에너지가 곡선에서 벗어난 만큼을 낸다', abs(eos2(a, dict(b, E=b['E'] + 0.03))[3] - 0.03) < 1e-6)
    far_ = []
    for B0, P0 in itertools.product((20.0, 21.7, 27.1, 32.5), (-2.75, -2.2, -1.0, 0.8, 2.2, 4.0)):      # 무른 셀 · 많이 눌리거나 늘어난 셀까지 — 규칙대로 한 걸음 (V(1 + P/27.1)) 옮긴 것
        x0, x1 = 700.0, 1500.0
        for _ in range(100):                                      # 압력이 P0 인 부피를 1000 으로 두는 V0
            m = (x0 + x1) / 2
            x0, x1 = (m, x1) if _bm4(m, B0)[0](1000.0) < P0 else (x0, m)
        pp, ee = _bm4(x0, B0)
        v2 = 1000.0 * (1 + P0 / 27.1)
        far_.append(np.abs(np.array(eos2(dict(V=1000.0, P=P0, E=ee(1000.0) - 3), dict(V=v2, P=pp(v2), E=ee(v2) - 3))) - (x0, -3, B0, 0)).max())
    t('부피 한 걸음: 무른 셀이 많이 늘어나 있어도 바닥을 찾는다 (탄성률 20 – 32.5 · 압력 −2.75 – 4 GPa)', max(far_) < 1e-4)
    stops('부피 한 걸음: 부피를 늘렸는데 압력이 오르면 멈춘다', lambda: eos2(a, dict(b, P=a['P'] + 0.1)), '거꾸로')

    # ---- 이완을 시작할 때 넣는 뻣뻣함
    s, x = start_of(inp, 'Zn_P', 0)
    H = stiff(atoms(s, x, h.cell))
    B = np.abs(H).reshape(55, 3, 55, 3).max((1, 3)) * (1 - np.eye(55))
    a, b = np.where(np.triu(B) > 0)
    own = np.repeat([2.5 if x == 'Li' else 4.0 for x in s], 3)
    t('뻣뻣함 어림: 대칭 · 가장 무른 쪽이 Li 의 2.5 · P 와 금속이 저마다 S 넷과만 이어진다 · 통째로 밀면 결합은 안 늘어난다', np.allclose(H, H.T) and abs(np.linalg.eigvalsh(H)[0] - 2.5) < 1e-9 and Counter(s[i] for i in a) == {'Zn': 4, 'P': 12}
      and {s[i] for i in b} == {'S'} and np.allclose(H @ np.ones(165), own))
    x0, kk = np.arange(12.0).reshape(4, 3) * 2.2, np.array([2.5, 2.5, 4.0, 4.0])[:, None]
    well = atoms(['Li', 'Li', 'S', 'Cl'], x0 + np.random.default_rng(3).uniform(-0.1, 0.1, (4, 3)), np.eye(3) * 30)
    well.calc = _toy_pot('fn', f=lambda x: (0.5 * (kk * (x - x0) ** 2).sum(), -kk * (x - x0)))
    n, fm = optimize(well, 1e-4)
    t('뻣뻣함 어림: 어림과 같은 우물이면 두 걸음 안에 바닥에 닿는다 (ASE 의 처음 값이면 여러 걸음)', n <= 2 and fm < 1e-4 and np.abs(well.get_positions() - x0).max() < 1e-4)

    # ---- 압력이 없는 부피에서 내는 진동 (개정 2) — 답을 아는 결정 (EMT 의 알루미늄) 을 늘여 놓고
    from ase.build import bulk
    from ase.calculators.emt import EMT
    al = lambda s: (lambda x: (x.set_cell(x.cell.array * s, scale_atoms=True), x)[1])(bulk('Al', cubic=True))
    r = {(s, f): vib_task(al(s), EMT(), (2, 2, 2), f) for s in (0.965, 1.0, 1.02) for f in (False, True)}
    lo = lambda s, f: np.sort(np.concatenate(r[s, f]['freq_THz']))
    V = [bulk('Al', cubic=True).get_volume() * s ** 3 * (1 + r[s, True]['dV']) for s in (0.965, 1.0, 1.02)]
    t(f"부피 맞추기: 늘이거나 줄여 놓아도 같은 부피로 돌아온다 ({V[0]:.2f} · {V[1]:.2f} · {V[2]:.2f} Å³) · 남은 압력은 0.02 GPa 안", max(V) - min(V) < 0.05 and all(abs(r[s, True]['P']) <= P_FREE for s in (0.965, 1.0, 1.02)) and r[1.02, True]['dV'] < -0.03 < 0.03 < r[0.965, True]['dV'])
    t(f"부피 맞추기: 진동수도 같아진다 · 늘어난 셀의 것은 다르다 ({fvib(r[1.02, False]['freq_THz'], 823) - fvib(r[1.02, True]['freq_THz'], 823):+.3f} eV)", max(abs(lo(a, True) - lo(1.0, True)).max() for a in (0.965, 1.02)) < 0.03 and fvib(r[1.02, False]['freq_THz'], 823) - fvib(r[1.02, True]['freq_THz'], 823) < -0.05 and 'dV' not in r[1.02, False])
    stops('부피 맞추기: 부피를 15 % 넘게 바꿔야 하면 멈춘다', lambda: vib_task(al(1.09), EMT(), (1, 1, 1), True), '15 %')
    stops('부피 맞추기: 셀을 옮겨도 압력이 그대로면 멈춘다', lambda: vib_task(atoms(['Li', 'S'], [[5.0, 5, 5], [1.0, 1, 1]], np.eye(3) * 10), _toy_pot('fn', f=lambda y: (0.0, 0 * y), P=lambda v: 0.05), (1, 1, 1), True), '안 없어진다')
    seen = []
    x = atoms(['Li', 'S'], [[5.0, 5, 5], [1.0, 1, 1]], np.eye(3) * 10)
    x.calc = _toy_pot('fn', f=lambda y: (0.0, 0 * y), P=lambda v: seen.append(v) or 27.0 * (950.0 / v - 1))      # 힘이 없으니 원자는 셀을 따라서만 움직인다
    rest(x, True, 1000.0)
    t('부피 맞추기: 셀과 함께 원자도 같은 비로 옮긴다 · 첫걸음부터 압력이 줄어드는 쪽으로 간다', abs(x.get_volume() - 950) < 1 and np.allclose(x.get_scaled_positions(), [[.5] * 3, [.1] * 3]) and 949 < min(seen) and max(seen) < 1000.1)
    well = lambda y, L: (lambda u, w: (5 * (u[2] ** 2 - 0.09) ** 2 + u[0] ** 2 + u[1] ** 2 + (w ** 2).sum(), np.vstack([[-2 * u[0], -2 * u[1], -20 * u[2] * (u[2] ** 2 - 0.09)], -2 * w])))(y[0] - np.asarray(L) / 2, y[1] - np.asarray(L) / 10)      # Li 이 두 우물 (±0.3 Å) 사이의 꼭대기에서 시작한다
    r = vib_task(atoms(['Li', 'S'], [[5.0, 5, 5], [1.0, 1, 1]], np.eye(3) * 10), _toy_pot('box', f=well, P=lambda v, y: 27.0 * ((980.0 if abs(y[0][2] - v ** (1 / 3) / 2) < 0.1 else 950.0) / v - 1)), (1, 1, 1), True)
    t('부피 맞추기: 허수 방향으로 밀어 다른 구조가 되면 그 구조의 부피로 다시 맞춘다', len(r['push']) == 1 and abs(r['dV'] + 0.05) < 2e-3 and abs(r['P']) <= P_FREE and r['state'] == 'ok')
    hill = _toy_pot('fn', f=lambda y: (-0.15 * float(((y[0] - 5.0) ** 2).sum()), np.vstack([0.3 * (y[0] - 5.0), 0 * y[1]])), P=lambda v: 0.0)      # Li 이 꼭대기에 앉아 있다 — 힘은 0 인데 허수 모드가 셋
    top = lambda f: vib_task(atoms(['Li', 'S'], [[5.0, 5, 5], [1.0, 1, 1]], np.eye(3) * 10), hill, (1, 1, 1), f)['state']
    push, step = PUSH_MAX, STEP_A
    try:
        PUSH_MAX = 0
        a = [top(True), top(False)]
        PUSH_MAX, STEP_A = push, -1.0
        b = [vib_task(al(1.02), EMT(), (1, 1, 1), f)['state'] for f in (True, False)]
    finally:
        PUSH_MAX, STEP_A = push, step
    t('부피 맞추기: 밀어도 허수 모드가 남았거나 원자가 정한 거리보다 많이 움직였으면 그렇게 적는다 (자유에너지에 안 쓰는 기록은 해당 없다)', a == ['imag', 'ok'] and b == ['moved', 'ok'])

    def row(y, k1=1.0, j1=0.6):                                   # x 쪽으로 늘어선 칸마다 S 하나와 Li 하나 — Li 은 제 S 에 매여 있고 (k1), 이웃 칸의 Li 과 반대로 움직이려 한다 (j1)
        u = (y[0::2] - y[1::2]) - [4.0, 4.0, 4.0]
        g = k1 * u + j1 * (np.roll(u, 1, 0) + np.roll(u, -1, 0))
        return 0.5 * k1 * float((u ** 2).sum()) + j1 * float((u * np.roll(u, -1, 0)).sum()), np.stack([-g, g], 1).reshape(-1, 3)
    r = vib_task(atoms(['Li', 'S'], [[5.0, 5, 5], [1.0, 1, 1]], np.eye(3) * 10), _toy_pot('fn', f=row, P=lambda v: 0.0), (2, 1, 1), True)
    t('진동: 셀 안은 안정하고 이웃 칸끼리 어긋날 때만 허수면 밀지도 멈추지도 않는다 (개정 3) · 수를 적는다', r['state'] == 'ok' and r['push'] == [] and r['freq_THz'][0][0] > 1 and r['freq_THz'][1][0] < -2 and soft(r)['left'] == 3)
    far3 = dict(r, state='imag', moved=STEP_A + 0.1)
    low3 = dict(r, state='imag', freq_THz=[[-0.51] + r['freq_THz'][0][1:], r['freq_THz'][1]])
    t('12-31 의 판이 적은 imag 를 진동수에서 다시 정한다 — 셀 밖만이면 산다 · 자리를 떠났으면 moved · 셀 안이면 그대로 · 다른 말은 안 건드린다',
      [stand(x) for x in (dict(r, state='imag'), far3, low3, dict(low3, freq_THz=[[-0.49] + r['freq_THz'][0][1:], r['freq_THz'][1]]), dict(r, state='unconverged'), dict(r, state='moved'))] == ['ok', 'moved', 'imag', 'ok', 'unconverged', 'moved'])

    # ---- Li 을 하나씩 옮기는 찾기 — 답을 아는 우물 여덟 (깊이 0.30 – 0.51 eV) 에 Li 둘 · 금속 자리에는 들어가면 안 되는 깊은 우물
    pits = np.array(list(itertools.product((3.0, 7.0), repeat=3)) + [[5.0, 5.0, 5.0], [1.0, 1.0, 2.5]])      # 아홉째 = 금속 자리 · 열째 = S 에서 1.5 Å
    depth, fix = np.array([0.30 + 0.03 * i for i in range(8)] + [5.0, 5.0]), np.array([[1.0, 1, 1], [9, 9, 9], [5, 5, 5]])
    wells = np.vstack([pits[:9], [[1.0, 1.0, 3.1], [1.0, 1.0, 1.4]]])                                      # 빈 자리 — 뒤 둘은 S 곁의 깊은 우물로 미끄러지는 자리와 S 에 겹치는 자리

    def field(x):
        f, e = np.zeros_like(x), 0.0
        d = x[:3] - fix
        e, f[:3] = 5 * (d ** 2).sum(), -10 * d
        for i in (3, 4):
            u = x[i] - pits
            a = depth * np.exp(-(u ** 2).sum(1) / 0.72)
            e, f[i] = e - a.sum(), -(a[:, None] * u).sum(0) / 0.36
        r = x[4] - x[3]
        c = 2 * math.exp(-np.linalg.norm(r) / 0.4)
        f[3], f[4] = f[3] - c * r / np.linalg.norm(r) / 0.4, f[4] + c * r / np.linalg.norm(r) / 0.4
        return e + c, f
    at = atoms(['S', 'Cl', 'Zn', 'Li', 'Li'], np.vstack([fix, wells[:2]]), np.eye(3) * 10)
    at.calc = _toy_pot('fn', f=field)
    q, acc, _, tr, end = hop(at, 5, wells, fix[:2], 60, RUNGS[0])
    x = np.asarray(q[0]['pos'])
    t('옮겨 찾기: 가장 깊은 두 우물을 찾는다 (답을 아는 것)', abs(q[0]['E'] + depth[6] + depth[7]) < 2e-3 and {int(np.linalg.norm(wells - p, axis=1).argmin()) for p in x[3:]} == {6, 7})
    t('옮겨 찾기: 금속과 음이온은 제자리 · 금속에 겹치는 자리에는 넣지 않는다', np.abs(x[:3] - fix).max() < 0.05 and min(tr) > -1.1)
    t('옮겨 찾기: 낮은 차례 · 서로 다른 구조 다섯까지 · 다 풀린 것', len(q) == 5 and all(b['E'] - a['E'] > 0.002 for a, b in zip(q, q[1:])) and all(abs(np.linalg.norm(field(np.asarray(a['pos']))[1], axis=1).max() - a['fmax']) < 1e-4 and a['fmax'] < FMAX * 1.0001 for a in q))      # 적힌 힘을 그 자리에서 다시 잰다
    t('옮겨 찾기: 걸음마다의 에너지 (처음 것까지) 와 끝난 자리를 준다 — 다음 세대가 이어받는 것', len(tr) == 61 and abs(field(np.asarray(end))[0] - tr[-1]) < 1e-3 and 0 < acc < 60)
    off = np.array([1.2, -0.9, 0.7])                              # 셀이 통째로 밀린 것 — 빈 사면체도 따라가야 한다
    at = atoms(['S', 'Cl', 'Zn', 'Li', 'Li'], np.vstack([fix, wells[:2]]) + off, np.eye(3) * 10)
    at.calc = _toy_pot('fn', f=lambda y: field(y - off))
    q2 = hop(at, 5, wells, fix[:2], 60, RUNGS[0])[0]
    t('옮겨 찾기: 셀이 통째로 밀려 있어도 같은 우물을 찾는다', abs(q2[0]['E'] - q[0]['E']) < 1e-3 and np.abs(np.asarray(q2[0]['pos']) - off - x).max() < 0.02)
    one = atoms(['S', 'Cl', 'Zn', 'Li'], np.vstack([fix, wells[:1]]), np.eye(3) * 10)
    one.calc = _toy_pot('fn', f=lambda x: (lambda e, f: (e, f[:4]))(*field(np.vstack([x, [[500.0, 0, 0]]]))))
    got = []
    for T, n in ((823.0, 700), (358.0, 1100)):
        tr = hop(one, 7, wells, fix[:2], n, T)[3]
        p = np.exp(depth[:8] / (KB * T))
        got.append((T, float(np.mean(tr[100:])), float(-(p * depth[:8]).sum() / p.sum())))
    t('옮겨 찾기: 받아들이는 규칙이 그 단의 온도의 볼츠만 분포를 낸다 (' + ' · '.join(f'{T:.0f} K {a:.3f} / {b:.3f}' for T, a, b in got) + ' eV)', all(abs(a - b) < 0.01 for _, a, b in got) and got[0][2] - got[1][2] > 0.02)
    t('옮겨 찾기: 지금 있는 자리로는 옮기지 않는다', hop(one, 7, wells[:1], fix[:2], 5, RUNGS[0])[1] == 0)
    far, near = [], []

    def watched(y):
        far.append(np.abs(y[2] - fix[2]).max())
        near.append(np.linalg.norm(y[3] - y[0]))
        e, f = field(np.vstack([y, [[500.0, 0, 0]]]))
        return e, f[:4]
    one.calc = _toy_pot('fn', f=watched)
    tr = hop(one, 7, wells, fix[:2], 40, RUNGS[0])[3]
    t('옮겨 찾기: 손으로 옮기는 것은 Li 뿐이다 (금속은 풀리는 동안에도 제자리 곁에 있다)', len(far) > 40 and max(far) < 0.3)
    t('옮겨 찾기: 음이온에 겹치는 자리에는 넣지 않고, 풀다가 1.7 Å 안으로 붙은 구조는 버린다 (거기 깊은 우물이 있어도)', 1.4 < min(near) < 1.7 and min(tr) > -0.6)
    bad = atoms(['S', 'Cl', 'Zn', 'Li'], np.vstack([fix, pits[9:]]), np.eye(3) * 10)   # Li 가 S 곁 (1.5 Å) 의 깊은 우물에서 시작한다
    bad.calc = one.calc
    q3 = hop(bad, 7, wells[:8], fix[:2], 40, 1e6)[0]
    t('옮겨 찾기: 처음부터 원자가 겹친 구조는 가장 낮아도 남기지 않는다', len(q3) > 1 and all(np.linalg.norm(np.asarray(a['pos'])[3] - fix[0]) > 1.7 for a in q3))
    stops('옮겨 찾기: 남은 구조가 다 겹친 꼴이면 멈춘다', lambda: hop(bad, 7, wells[:8], fix[:2], 0, RUNGS[0]), '겹친')
    trail = []

    def flat(y):                                                   # 어디나 같은 에너지 — 옮긴 것은 다 받아들여진다
        if not trail or np.linalg.norm(trail[-1] - y[3]) > 1e-9:
            trail.append(y[3].copy())
        return 0.0, np.zeros_like(y)
    one.calc = _toy_pot('fn', f=flat)
    hop(one, 7, wells[:8], fix[:2], 900, RUNGS[0])
    step = np.linalg.norm(np.diff(trail[:901], axis=0), axis=1)     # 입방체의 꼭짓점 여덟: 4.0 Å 에 셋 · 더 멀리 넷 → 3/7
    t(f'옮겨 찾기: 빈자리는 멀고 가까움을 가리지 않고 고르게 고른다 (가까운 셋의 몫 {np.mean(step < 4.5):.3f} · 셈 0.429)', len(step) == 900 and abs(np.mean(step < 4.5) - 3 / 7) < 0.05)
    one.calc = _toy_pot('fn', f=watched)
    ways = [hop(one, s, wells, fix[:2], 40, RUNGS[0])[3] for s in (7, 7, 8)]
    t('옮겨 찾기: 같은 씨앗이면 같은 길 · 다른 씨앗이면 다른 길', ways[0] == ways[1] != ways[2])

    # ---- ⑧ 도핑 구조에서 만든 호스트
    d = lambda a, b: np.linalg.norm((lambda f: (f - np.round(f)) @ h.cell)((np.asarray(a)[:, None] - np.asarray(b)[None]) @ h.inv), axis=-1)
    from b2o3_enumerate import ewald_matrix
    chg = dict(Li=1.0, P=5.0, S=-2.0, Cl=-1.0)
    ew = lambda s, x: float((v := np.array([chg[a] for a in s])) @ ewald_matrix(np.asarray(x), h.cell) @ v)
    ok, e0 = True, {}
    for c in ('Zn_P', 'Al_P', 'Ge_P', 'Zn_Li', 'Al_Li', 'Ge_Li'):
        s, x = start_of(inp, c, 3)
        x = x + 0.4                                               # 통째로 밀린 구조에서도
        im, w = s.index(c[:2]), twins(inp['cells'], dict(sym=s, pos=x), c, 12)
        li = [i for i, a in enumerate(s) if a == 'Li']
        e0[c] = [ew(*y) for y in w]
        ok &= len(w) == 12 and all(a == h.sym for a, _ in w) and len({tuple(np.round(y, 3).ravel()) for _, y in w}) == 12 and e0[c] == sorted(e0[c]) or max(-np.diff(e0[c]).min(), 0) < 1e-4
        for _, y in w:
            kept = [i for i in li if d(x[i:i + 1], y[28:]).min() < 1e-6]
            new = [j for j in range(28, 52) if d(y[j:j + 1], x).min() > 1e-6]
            ok &= np.abs(np.delete(y[:28], im, 0) - np.delete(x[:28], im, 0)).max() < 1e-9 if c.endswith('_P') else np.abs(y[:28] - x[:28]).max() < 1e-9
            ok &= d(y[im:im + 1], x[im:im + 1])[0, 0] < 1e-9 if c.endswith('_P') else bool(d(x[im:im + 1], y[28:]).min() < 1e-9)      # P 가 금속의 자리에 · Li 이 금속의 자리에
            ok &= (len(kept), len(new)) == ((24, 0) if c.endswith('_P') else (len(li), Q[c[:2]] - 1))
            ok &= not new or bool(d(y[new], np.delete(y, new, 0)).min() > 1.7 and d(y[new], y[:4]).min() > 1.75)
    t('⑧ 호스트: 금속만 빼고 전하를 맞춘다 (P 자리면 더 든 Li 을 빼고 · Li 자리면 빈자리를 채운다) · 나머지 원자는 도핑 셀 그대로 · 점전하 에너지가 낮은 차례로 열둘', ok)
    s, x = start_of(inp, 'Zn_Li', 3)
    v = np.asarray(inp['cells']['voids']) + (lambda f: (f - np.round(f)) @ h.cell)((x[4:28] - h.X[4:28]) @ h.inv).mean(0)
    base = np.vstack([x[:28], x[28:]])
    v = v[(d(v, np.vstack([base[:4], base[28:]])).min(1) > 1.75) & (d(v, base[4:28]).min(1) > 1.7)]
    ex = sorted(ew(h.sym, np.vstack([base, [p]])) for p in v)
    t(f'⑧ 호스트: 빈자리 {len(v)} 곳을 다 바로 셈한 것 가운데 낮은 열둘과 같다', np.allclose(ex[:12], [ew(*y) for y in twins(inp['cells'], dict(sym=s, pos=x), 'Zn_Li', 12)], atol=2e-3))

    # ---- UMA 과제 (작은 퍼텐셜로)
    pot = _toy_pot('cos')
    two = [uma_work(dict(task='Zn_P/r00', cell=(np.eye(3) * 20).tolist(), out=dict(task='Zn_P/r00'), sym=['Li', 'S'], pos=[[1, 1, 1], [3.0, 1, 1]]),
                    _toy_pot('rel', f=lambda r, d=d: (1.5 * (np.linalg.norm(r) - d) ** 2, 3 * (np.linalg.norm(r) - d) * r / np.linalg.norm(r))))['state'] for d in (1.65, 1.75)]
    t('이완: 두 원자가 1.7 Å 안으로 겹치면 버린다 · 이웃 셀에 걸친 거리도 본다', two == ['overlap', 'ok'] and abs(closest(atoms(['Li', 'S'], [[0.2, 1, 1], [19.0, 1, 1]], np.eye(3) * 20)) - 1.2) < 1e-9)
    t('이완: 원자가 겹친 구조는 버린다 (작은 퍼텐셜은 한 우물에 둘을 넣는다)', do_uma(Run({}, {}, inp['rules'], None, inp['cells']), inp, pot, 'Zn_P/r03')['state'] == 'overlap')
    touch, TOUCH = TOUCH, -1.0
    w, run = _World(inp), Run({}, {}, inp['rules'], None, inp['cells'])
    for i in range(7):
        run.dft[f'LiCl/p{i}'] = w.dft(run, f'LiCl/p{i}')
    run.dft['Li2S/p0'] = w.dft(run, 'Li2S/p0')
    for c in ('Li7', 'host'):                                     # 눈금의 찾기를 가짜로
        while o := run.search((c,))[0]:
            run.uma.update({x: w.uma(run, x) for x in o})
    for k in range(24):
        for c in pair('Zn'):
            run.uma[f'{c}/r{k:02d}'] = w.uma(run, f'{c}/r{k:02d}')
    r = do_uma(run, inp, pot, 'Zn_P/r03')
    s, x = start_of(inp, 'Zn_P', 3)
    at = atoms(s, x, h.cell)
    at.calc = pot
    t('시작 배치의 이완: 우물 바닥까지 내려가고 셀은 그대로다', r['state'] == 'ok' and r['E'] < 1e-3 < at.get_potential_energy() and r['n'] == 55 and abs(r['V'] - np.linalg.det(h.cell)) < 1e-6 and abs(r['P'] - 1.602) < 1e-2)
    J = uma_job(run, inp, 'Zn_P/h002')
    J = dict(J, moves=3)
    r1, r2 = uma_work(J, pot), uma_work(J, pot)
    t('사슬: 같은 이름이면 같은 결과 · 조성은 그대로 · 그 단의 온도 · 걸음마다의 에너지와 끝난 자리를 적는다', r1['pos'] == r2['pos'] and r1['end'] == r2['end'] and r1['sym'] == run.uma['Zn_P/r02']['sym'] and r1['T'] == 473.0 and len(r1['trace']) == 4 and len(r1['end']) == 55 and r1['E'] < 1e-3 and r1['src'] == run.source('Zn_P/h002'))
    for cells in (pair('Zn'),):
        while o := run.search(cells)[0]:
            run.uma.update({x: w.uma(run, x) for x in o})
    t('사슬: 단의 온도는 세대가 바뀌어도 같다', all(uma_job(run, inp, f'Zn_P/h{100 * g + lo + i:03d}')['T'] == RUNGS[i] for g in range(3) for lo in (0, 12) for i in range(6)))
    J = uma_job(run, inp, 'Zn_P/h203')
    e = run.uma[J['out']['src'].split('#')[0]]
    t('사슬: 다음 세대는 앞 세대가 끝난 자리에서 이어서 한다 (가장 낮은 구조가 아니라)', J['out']['src'].endswith('#end') and J['out']['src'].startswith('Zn_P/h10') and np.array_equal(J['pos'], e['end']) and J['T'] == 358.0 and J['moves'] == 20)
    run.uma['host/v0'], run.uma['Zn_P/v0'] = (do_uma(run, inp, pot, x) for x in ('host/v0', 'Zn_P/v0'))
    v = run.uma['Zn_P/v0']
    t('진동 과제: 파수 점 여덟 · 모드 수 (Γ 만 3N − 3) · 어디서 왔는지', [len(x) for x in v['freq_THz']] == [162] + [165] * 7 and v['src'] == run.lowest('Zn_P', 24)[0] and [len(x) for x in run.uma['host/v0']['freq_THz']] == [153] + [156] * 7)
    t('⑧ 의 차례: 도핑 구조 여덟 × Li 무늬 열둘이 다 끝나야 416 원자를 연다', size_open(run, 'Zn_P', 24) == [f'Zn_P/t{i:02d}' for i in range(96)] and [uma_job(run, inp, f'Zn_P/t{i:02d}')['out']['src'] for i in (0, 11, 12, 95)] == [unlike(run.pool('Zn_P', 24))[i][2] for i in (0, 0, 1, 7)])
    for i in range(96):
        run.uma[f'Zn_P/t{i:02d}'] = do_uma(run, inp, pot, f'Zn_P/t{i:02d}') if i % 12 < 2 else w.uma(run, f'Zn_P/t{i:02d}')
    r = run.uma['Zn_P/t00']
    v = (lambda f: (f - np.round(f)) @ h.cell)((np.array(r['pos']) - np.array(uma_job(run, inp, 'Zn_P/t00')['pos'])) @ h.inv)
    t('⑧ 호스트의 이완: 조성은 호스트 · 시작한 자리에서 가장 많이 움직인 거리를 적는다', r['n'] == 52 and r['sym'] == h.sym and abs(r['moved'] - np.linalg.norm(v - np.median(v, axis=0), axis=1).max()) < 1e-4 and size_open(run, 'Zn_P', 24) == ['Zn_P/b0'])
    b = do_uma(run, inp, pot, 'Zn_P/b0')
    t('416 원자 셀: 도핑 셀 하나와 그 짝인 호스트 셀 일곱 (419 원자 · 부피 여덟 배) · 호스트가 가장 낮은 짝부터', b['src'] == run.hosts('Zn_P')[0][1] == min((run.uma[f'Zn_P/t{i:02d}']['E'], f'Zn_P/t{i:02d}') for i in range(96) if run.uma[f'Zn_P/t{i:02d}']['moved'] <= 1.0)[1]
      and b['n'] == 55 + 7 * 52 and abs(b['V'] / np.linalg.det(h.cell) - 8) < 1e-6 and Counter(b['sym'])['Zn'] == 1)
    J = uma_job(run, inp, 'Zn_P/b0')
    x = np.array(J['pos'])
    y = np.linalg.norm((lambda f: (f - np.round(f)) @ (2 * h.cell))((x[:, None] - x[None]) @ np.linalg.inv(2 * h.cell)), axis=-1) + 9 * np.eye(len(x))
    s = run.struct(run.uma[b['src']]['src'])
    t('⑧ 416 원자: 도핑 셀의 좌표가 그대로 들어 있고 겹치는 원자가 없다', len(J['sym']) == 419 and J['cell'] == (2 * h.cell).tolist() and np.allclose(x[:55], s['pos']) and np.allclose(x[55:107] - x[107:159], np.array([0, 0, 1]) @ h.cell - np.array([0, 1, 0]) @ h.cell) and y.min() > 1.0)
    c = crystal(inp, run, 'LiCl')
    wide = crystal(inp, Run({}, {j: dict(v, V=v['V'] * 1.06) for j, v in run.dft.items()}, {}), 'LiCl')
    t('LiCl 의 진동 셀은 DFT 로 낸 부피를 쓴다 (부피가 6 % 크면 셀도 6 % 크다)', abs(np.linalg.det(np.asarray(c['cell'])) / 4 - licl(run)[0]) < 1e-3 and abs(np.linalg.det(np.asarray(wide['cell'])) / np.linalg.det(np.asarray(c['cell'])) - 1.06) < 1e-4)
    a = [uma_job(run, inp, c + '/v0') for c in CRYST]
    t('기준 결정: 한 칸 (화학식 넷) 을 한 변 13 Å 넘게 키워서 힘을 받는다', [len(x['sym']) for x in a] == [12, 32, 8] and all(min(np.linalg.norm(np.asarray(x['cell']), axis=1) * x['reps']) > 12.9 for x in a))
    r = do_uma(run, inp, pot, 'LiCl/v0')
    for c, k in (('Zn_P', 0), ('LiCl', 0)):
        z = uma_work(uma_job(run, inp, f'{c}/z{k}'), _toy_pot('cos', base=(10.055,), P=lambda v, v0=run.uma.get(f'{c}/v{k}', r)['V']: 27.0 * (0.98 * v0 / v - 1))) if c == 'Zn_P' else None
        if z:
            t('부피를 맞춘 진동 과제: 단단히 이완한 그 구조에서 시작한다 · 셀을 같은 비로 옮긴다 · 어디서 왔는지', z['src'] == 'Zn_P/v0' and abs(z['V'] / run.uma['Zn_P/v0']['V'] - 0.98) < 2e-3 and abs(z['dV'] + 0.02) < 2e-3 and [len(x) for x in z['freq_THz']] == [162] + [165] * 7)
    run.uma['Zn_P/v1'] = dict(run.uma['Zn_P/v0'], pos=(np.asarray(run.uma['Zn_P/v0']['pos']) + 0.1).tolist())
    J = uma_job(run, inp, 'Zn_P/z1')
    t('부피를 맞춘 진동: 번호가 같은 이완한 구조에서 시작한다', J['out']['src'] == 'Zn_P/v1' and J['pos'] == run.uma['Zn_P/v1']['pos'])
    run.uma['LiCl/v0'] = r
    J = uma_job(run, inp, 'LiCl/z0')
    t('기준 결정의 부피를 맞춘 진동: 그 결정의 셀에서 시작한다', J['cell'] == crystal(inp, run, 'LiCl')['cell'] and J['reps'] == REPS['LiCl'] and J['pos'] == r['pos'] and J['out']['src'] == 'LiCl/v0')
    t('기준 결정의 진동: 파수 점 27', [len(x) for x in r['freq_THz']] == [21] + [24] * 26 and r['state'] == 'ok')
    TOUCH = touch


_ENDS = {'Zn': {723: (-0.21, 0.46), 823: (-0.33, 0.43)}, 'Ge': {723: (0.02, 0.47), 823: (-0.01, 0.50)}, **{m: {723: (-0.09, 0.46), 823: (-0.16, 0.46)} for m in ('Al', 'Ga', 'In', 'Y', 'La')}}      # 개정 1 ㄷ 의 표를 손으로 옮긴 것


def _expect(run, inp, ex, m, T, freq=None, size=0.0, k=0):
    """D*(T) 를 도구와 다른 길로 셈한다 (진동자 하나씩 · 반응식 그대로 · 논문의 수는 손으로 옮긴 것). k = 배치의 몫의 끝 (0 작은 쪽 · 1 큰 쪽)."""
    fr = dict(_FREQ, **(freq or {}))
    nP, nL = len(with_symbols(inp, m + '_P', 0)), len(with_symbols(inp, m + '_Li', 0))
    f = lambda c, n: 3 * n * _f1(fr.get(c, 5.0), T)
    vib = f(m + '_P', nP) + f('beta', 8) - f(m + '_Li', nL) - 4 * f('Li2S', 3)
    D = ex.get(m + '_P', 0.0) - ex.get(m + '_Li', 0.0) + ex.get('beta', 0.0) / 4 + size
    X = ex.get('Li7', 0.0) / 4 - ex.get('beta', 0.0) / 4 + f('Li7', 14) - f('beta', 8) - 2 * f('Li2S', 3)
    return D + vib + _ENDS[m][T][k] + (-0.0954 if T == 823 else -0.0659) + 2 * ((0.1370 if T == 823 else 0.1465) - X)


def _quick(run, **add):
    """DFT 에너지에 셀마다 더한 사본 (eV/셀)."""
    return Run(run.uma, {j: dict(v, E=v['E'] + add.get(j.split('/')[0], 0.0)) for j, v in run.dft.items()}, run.rules, None, run.cells)


@contextmanager
def _gauge_as(**k):
    """눈금의 값을 바꿔치기한다 — 줄을 정하는 식만 볼 때."""
    global gauge
    real = gauge
    gauge = lambda *a, **b: dict(real(*a, **b), **k)
    try:
        yield
    finally:
        gauge = real


def _test_judge(t, stops, h, inp):
    """판정의 셈 — 사슬의 차례 · 눈금 · 줄 · 말."""
    rules, base = inp['rules'], _BASE
    t('다섯 줄의 경계 (W 0.30 · E 0.25 · G 0.22)', [line_of(claims(d, .30, .25, .22)) for d in (.56, .54, .31, .29, -.51, -.53, -1.29, -1.31)] == [1, 2, 2, 3, 3, 4, 4, 5])
    t('경계에 놓인 값은 말하지 않는다', [line_of(claims(d, .30, .25, .22)) for d in (.55, .30, -.52, -1.30)] == [2, 3, 3, 4])
    w = _World(inp, base)
    run, kind, what, st, seq = _simulate(w, rules)
    t('끝까지: 눈금 → 대조 → 양 끝 → 가운데 → END', kind == 'END' and what.startswith('다 끝났다 · Li 배치의 몫이 정해지면') and what.split(': ')[1].startswith('Zn, Ga, In, Y (') and st == 'C')
    first = {s: min(i for i, x in enumerate(seq) if stage_of(x.split('/')[0]) == s and not x.startswith(('LiCl/p', 'Li2S/p'))) for s in 'GABC'}
    t('단계의 차례', first['G'] < first['A'] < first['B'] < first['C'] and seq[:8] == [f'LiCl/p{i}' for i in range(7)] + ['Li2S/p0'] and max(i for i, x in enumerate(seq) if stage_of(x.split('/')[0]) == 'A') < first['B'])
    n = lambda c: Counter(x.split('/')[1][0] for x in run.uma if x.startswith(c + '/'))
    t('과제의 수: 시작 24 · 사슬 = 묶음 둘 × 세대 셋 × 온도 여섯 · 진동 3 · 부피를 맞춘 진동 1 · 호스트 96 과 416 원자 1 · 바꾼 셀도 같은 수로 (넷 · 대조는 두 무늬)',
      n('Li7') == n('host') == Counter(r=24, h=36, v=3, z=1) and all(n(c) == Counter(dict(r=24, h=36, v=3, z=1, t=96, b=1, **(dict(x=24, y=36) if m in SWAP else {}), **(dict(X=24, Y=36) if m in ('Zn', 'Ge') else {}))) for m in Q for c in pair(m))
      and [n(c) for c in ('beta', 'Li2S', 'LiCl')] == [Counter(v=1, z=1)] * 3)
    i = {x: k for k, x in enumerate(seq)}
    t('차례: 앞 세대가 다 끝나야 다음 세대 · 찾기가 끝나야 진동 · 그다음 416 원자', all(max(i[f'Zn_P/h{100 * g + k:03d}'] for k in range(6)) < min(i[f'Zn_P/h{100 * g + 100 + k:03d}'] for k in range(6)) for g in (0, 1)) and i['Zn_P/h217'] < i['Zn_P/v0'] < i['Zn_P/t00'] < i['Zn_P/b0'])
    e = {k: run.uma[f'Zn_P/r{k:02d}']['E'] for k in range(24)}
    lo = [sorted(range(a, a + 12), key=e.get)[:6][::-1] for a in (0, 12)]
    t('사슬: 첫 세대는 그 묶음의 낮은 여섯에서 — 가장 낮은 것이 가장 찬 단에', [run.uma[f'Zn_P/h{a + k:03d}']['src'] for a in (0, 12) for k in range(6)] == [f'Zn_P/r{k:02d}' for x in lo for k in x] and [run.uma[f'Zn_P/h{k:03d}']['T'] for k in range(6)] == [823.0, 624.0, 473.0, 358.0, 271.0, 205.0])
    got = {g: [run.uma[f'Zn_P/h{100 * g + k:03d}']['src'] for k in range(6)] for g in (1, 2)}
    t('사슬: 다음 세대는 앞 세대의 여섯이 끝난 자리를 하나씩 이어받는다 (바뀌어도 하나씩)', all(sorted(v) == [f'Zn_P/h{100 * (g - 1) + k:03d}#end' for k in range(6)] for g, v in got.items()))

    # ---- 이웃한 단의 바꾸기 — 볼츠만 비로
    def lad(E, g=1):
        r = Run({f'Zn_P/h{100 * (g - 1) + k:03d}': dict(trace=[0.0, x]) for k, x in enumerate(E)}, {}, rules)
        return [int(x[-1]) for x in r.ladder('Zn_P', 'h', 0, g)]
    t('바꾸기: 뜨거운 단이 더 낮으면 늘 바꾼다 · 세대마다 짝을 번갈아 짓는다', (lad([0, 5, 0, 5, 0, 5]), lad([9, 0, 5, 0, 5, 9], 2)) == ([1, 0, 3, 2, 5, 4], [0, 2, 1, 4, 3, 5]))
    t('바꾸기: 뜨거운 단이 한참 높으면 바꾸지 않는다', lad([5, 0, 5, 0, 5, 0]) == [0, 1, 2, 3, 4, 5])
    r = Run({f'Zn_P/h{k:03d}': dict(trace=[0.0, x]) for k, x in enumerate([0, 5, 0, 5, 0, 5])}, {}, rules)
    t('사슬: 다음 세대는 바꾸고 난 차례대로 이어받는다', [r.source(f'Zn_P/h{100 + k:03d}') for k in range(6)] == [f'Zn_P/h{k:03d}#end' for k in (1, 0, 3, 2, 5, 4)])
    t('사슬: S 와 Cl 을 바꾼 셀의 사슬은 그 무늬의 이완에서 출발한다', all(run.uma[f'Zn_P/{h}{a + k:03d}']['src'].startswith(f'Zn_P/{x}') for h, x in (('h', 'r'), ('y', 'x'), ('Y', 'X')) for a in (0, 12) for k in range(6)))
    r = Run({'Zn_P/r00': dict(state='ok', E=1.0)}, {}, rules)
    one = r.pool('Zn_P', 12)
    r.uma['Zn_P/r01'] = dict(state='ok', E=0.5)
    t('덜 끝난 찾기의 목록은 담아 두지 않는다 (새 기록이 오면 다시 센다)', [x[2] for x in one] == ['Zn_P/r00'] and [x[2] for x in r.pool('Zn_P', 12)] == ['Zn_P/r01', 'Zn_P/r00'])
    want = math.exp((1 / 624.0 - 1 / 823.0) / 8.617333262e-5 * -0.20)
    one = [Run({f'c{k}/h{i:03d}': dict(trace=[0.2 if i == 0 else 0.0]) for i in range(6)}, {}, rules).ladder(f'c{k}', 'h', 0, 1)[0][-1] == '1' for k in range(1500)]
    t(f'바꾸기: 0.20 eV 높은 것은 볼츠만 비만큼만 바꾼다 ({np.mean(one):.3f} · 셈 {want:.3f})', abs(np.mean(one) - want) < 0.04 and 0.2 < want < 0.6)

    # ---- 눈금 · D* · 줄
    g = gauge(run)
    err = max(abs(metal(run, m)['at'][T]['D_star'][k] - _expect(run, inp, base, m, T, k=k)) for m in Q for T in (723, 823) for k in (0, 1))
    t(f'D* 를 따로 셈한 값과 (금속 일곱 · 온도 둘 · 배치의 몫의 양 끝 · 가장 큰 차 {err:.1e})', err < 1e-6 and all(len(metal(run, m)['at'][T]['D_star']) == 2 for m in Q for T in (723, 823)))
    t('줄: Zn 2 · Ge 4 · Al 3 · La 1 · Ga 3 · In 3 · Y 2', [metal(run, m)['line'] for m in ('Zn', 'Ge', 'Al', 'La', 'Ga', 'In', 'Y')] == [2, 4, 3, 1, 3, 3, 2])
    X = {T: 0.30 + 42 * (_f1(4.879, T) - _f1(5.0, T)) for T in (723, 823)}
    eps = {T: licl(run)[1] - _MU['Li'] - _MU['Cl'] + (8 + 3 + 2 - 13) * 3 * _f1(5.0, T) + 0.06 + a - 0.5 * (b - X[T]) for T, a, b in ((723, -0.0659, 0.1465), (823, -0.0954, 0.1370))}
    t('호스트의 ε 을 따로 셈한 값과 (배치의 몫 −0.06 과 −0.34 · 온도에 비례)', all(abs(g['eps'][T]['lo'] - eps[T] - 0.06 * T / 823) < 1e-6 and abs(g['eps'][T]['hi'] - eps[T] - 0.34 * T / 823) < 1e-6 for T in (723, 823)) and not g['needs_host'] and g['add_W'] == 0)
    t('진동의 몫이 0 → 823 K 에서 바뀌는 양', abs(g['dvib'] - 42 * ((_f1(4.879, 823) - _f1(5, 823)) - (_f1(4.879, 0) - _f1(5, 0)))) < 1e-6 and abs(g['dvib'] + 0.062) < 2e-3 and g['stop'] == [])
    fr = {'Zn_P': 4.6, 'beta': 4.9, 'Li2S': 5.2, 'Li7': 4.9}
    r2 = _simulate(_World(inp, base, freq=fr), dict(rules, allow=['gauge', 'pair', '6', '10', 'same_line']))[0]
    t('진동의 몫의 부호: 셀마다 진동수가 달라도 따로 셈한 값과 같다', all(abs(metal(r2, 'Zn')['at'][T]['D_star'][0] - _expect(r2, inp, base, 'Zn', T, fr)) < 1e-6 for T in (723, 823)))
    a = metal(run, 'Zn')
    raw = {T: run.E('beta') / 4 + run.F('beta', T) + x + run.li2s + run.F('Li2S', T) + licl(run)[1] + run.F('LiCl', T) - run.E('host') / 4 - run.F('host', T) + 0.34 * T / 823 for T, x in ((723, -0.0659), (823, -0.0954))}
    t('D* + 4 ε* = D_T + 4 ε (눈금의 몫이 지워진다)', all(abs(a['at'][T]['D_star'][0] + 4 * g['eps'][T]['hi'] - a['at'][T]['D_T'][0] - 4 * raw[T]) < 1e-9 for T in (723, 823)))
    x = _quick(run, Li2S=0.3)
    t('D* 와 ε* 는 Li2S 의 에너지에 기대지 않는다', all(abs(metal(x, 'Zn')['at'][T]['D_star'][0] - a['at'][T]['D_star'][0]) < 1e-9 and abs(gauge(x)['eps'][T]['lo'] - g['eps'][T]['lo']) < 1e-9 for T in (723, 823)) and abs(metal(x, 'Zn')['at'][823]['D_T'][0] - a['at'][823]['D_T'][0] + 1.2) < 1e-9)
    x = {d: gauge(_quick(run, host=d)) for d in (0.0, 0.10, 0.18, 0.30, 0.60)}      # Li2S 가 u 만큼 모자랄 때: Li7PS6 이 안 생기려면 2u ≥ g, 호스트가 서려면 u ≤ ε
    room = lambda e, g: any(2 * u >= g and u <= e for u in np.arange(0, 0.5, 1e-4))
    t('ε 이 g/2 보다 작으면 네 상이 함께 설 구간이 비고, 그때는 (두 온도 가운데 하나라도) 모든 말에 조건이 붙는다', [v['needs_host'] for v in x.values()] == [not all(room(v['eps'][T]['lo'], q) for T, q in ((723, 0.0599), (823, 0.1087))) for v in x.values()] and {v['needs_host'] for v in x.values()} == {True, False})
    a = gauge(_quick(run, host=1.2))
    t('⑥-2 ε 이 −0.15 아래면 모자란 만큼의 두 배를 W 에 더한다', abs(a['add_W'] - 2 * (-0.15 - a['eps'][823]['lo'])) < 1e-9 and a['add_W'] > 0.1 and abs(metal(_quick(run, host=1.2), 'Zn')['W'] - math.sqrt(0.0719) - a['add_W']) < 1e-9)

    # ---- 압력 · E · W · 두 값 다 보기
    r = Run(run.uma, dict(run.dft), rules, None, inp['cells'])
    for c, p in (('Zn_P', 1.5), ('Zn_Li', -1.0)):
        for k in ('x0', 'x1'):
            r.dft[f'{c}/{k}'] = dict(run.dft[f'{c}/{k}'], P=p)
    V = np.linalg.det(h.cell)
    want = -(1.5 ** 2 - 1.0) * V / 2 / 160.21766 * (1 / 21.7 + 1 / 32.5) / 2
    t('④ 압력 보정 −P²V/(2B) · 두 B 의 가운데', abs(metal(r, 'Zn')['D0'] - metal(run, 'Zn')['D0'] - want) < 1e-9 and abs(metal(r, 'Zn')['D0_raw'] - metal(run, 'Zn')['D0']) < 1e-9)
    want = -(1.5 ** 2 / 21.7 - 1.0 / 32.5) * V / 2 / 160.21766
    t('④ 두 셀에 다른 B 를 넣을 수 있다 (P 자리 21.7 · Li 자리 32.5)', abs(metal(r, 'Zn', B=(21.7, 32.5))['D0'] - metal(run, 'Zn')['D0'] - want) < 1e-9)
    x = {T: metal(run, 'La')['at'][T]['D_star'][0] for T in (723, 823)}      # 작은 쪽 끝
    e = lambda a, b: {723: dict(lo=a, hi=a), 823: dict(lo=b, hi=b)}
    with _gauge_as(eps=e(0.0, 0.30)):
        a = metal(run, 'La')
    t('E = 0.25 와 우리 ε (큰 쪽) + 0.05 가운데 큰 것 (온도마다)', abs(a['at'][823]['E'] - 0.35) < 1e-12 and a['at'][723]['E'] == 0.25)
    with _gauge_as(eps=e(0.0, x[823] - math.sqrt(0.0719) - 0.05 + 0.01)):
        a = metal(run, 'La')
    t('두 온도에서 다 성립하는 말만 — 한쪽만 ① 이면 ②', [v['claims'] for v in a['at'].values()] == [['Li', 'Li*'], ['Li']] and a['line'] == 2)
    dt = {T: metal(run, 'Ge')['at'][T]['D_T'][1] for T in (723, 823)}      # 큰 쪽 끝 — P 자리의 말은 여기서 걸린다

    def at(x, y, both=False):
        with _gauge_as(shift={723: x - dt[723], 823: y - dt[823]}, both=both):
            return metal(run, 'Ge')['line']
    w0 = math.sqrt(0.0719)
    t('④ 의 위 선은 온도마다 다르다 (W + G = 0.39 · 0.49)', [at(-w0 - a, -w0 - b) for a, b in ((.121, .221), (.119, .221), (.121, .219))] == [4, 3, 3])
    t('맞춤이 크면 D* 만으로는 말하지 않는다 (D* 는 ① 인데 D_T 는 음수)', max(dt.values()) < -0.2 and [at(1.60, 1.60), at(1.60, 1.60, True)] == [1, 3])
    lift = lambda d: gauge(_quick(run, Li7=d))
    far = min(g['shift'].values())                   # 맞춤 = 상수 − (Li7PS6 셀의 에너지) / 2 · 더 먼 쪽
    t('맞춤이 0.40 을 넘는지는 눈금이 정한다 (0.39 는 아니고 0.41 은 그렇다)', [lift(2 * (far + x))['both'] for x in (0.39, 0.41)] == [False, True])

    # ---- 배치의 몫의 양 끝
    z = {m: metal(run, m) for m in Q}
    t('W 는 0.27 에서 시작한다 · 끝 하나만 볼 때의 줄도 낸다 (Zn 은 큰 쪽에서 ① · Ga 는 큰 쪽에서 ②)', all(abs(v['W'] - w0) < 1e-12 for v in z.values()) and {m: v['line_by_end'] for m, v in z.items()} == {'Zn': [2, 1], 'Ge': [4, 4], 'Al': [3, 3], 'La': [1, 1], 'Ga': [3, 2], 'In': [3, 2], 'Y': [2, 1]})
    alone = {}
    for k in (0, 1):                                             # 끝 하나만 있는 것처럼 — 두 끝을 같은 값으로
        old = copy.deepcopy(COUNT)
        try:
            for q in COUNT:
                COUNT[q] = {T: (v[k], v[k]) for T, v in old[q].items()}
            alone[k] = {m: metal(run, m) for m in Q}
        finally:
            COUNT.update(old)
    t('두 끝에서 다 성립하는 말만 남는다 — 끝마다 따로 본 말의 교집합', all(set(z[m]['at'][T]['claims']) == set(alone[0][m]['at'][T]['claims']) & set(alone[1][m]['at'][T]['claims']) for m in Q for T in (723, 823)) and all(z[m]['line_by_end'] == [alone[0][m]['line'], alone[1][m]['line']] for m in Q))
    a = {m: judge_metal(run, m)[0] for m in ('Zn', 'Ge')}
    want = min(ex_ - 0.30 + c for ex_, c in ((_expect(run, inp, base, 'Zn', T) + (0.21 if T == 723 else 0.33) - _expect(run, inp, base, 'Ge', T) + (0.02 if T == 723 else -0.01), -0.46 if T == 723 else -0.58) for T in (723, 823)))
    low = {m: copy.deepcopy(v) for m, v in a.items()}
    for T in (723, 823):
        low['Zn']['at'][T]['D_star'] = [v - want - 0.001 for v in low['Zn']['at'][T]['D_star']]
    t(f'⑩ 두 대조의 차에는 같은 법으로 센 몫의 가장 작은 값을 쓴다 (남는 여유 {want:.3f})', controls(a['Zn'], a['Ge']) == [] and want > 0 and [('0.30' in x) for x in controls(low['Zn'], a['Ge'])] == [True])
    t('⑩ 대조의 줄: Zn 이 P 쪽 (④ · ⑤) 이거나 Ge 가 Li 쪽 (① · ②) 이면 어긋난 것이다 — 스물다섯 짝을 다 본다',
      all([w in x for x in [' '.join(controls(dict(a['Zn'], line=i), dict(a['Ge'], line=j)))] for w in ('Zn 이 P 자리', 'Ge 가 Li 자리')] == [i in (4, 5), j in (1, 2)] for i in range(1, 6) for j in range(1, 6)))

    # ---- S/Cl · 셀 크기
    r = _simulate(_World(inp, base, swap={'Zn_P': (0.05, 0.25), 'Zn_Li': (0.03, 0.03), 'Al_P': -0.17, 'La_Li': 0.13}), rules)[0]
    t('⑨ 두 무늬 가운데 더 벗어난 쪽에서 0.10 을 넘는 만큼 W 에 더한다 (Zn 0.22 → +0.12 · Al −0.17 → +0.07 · La −0.13 → +0.03)', np.allclose(swap_dD(r, 'Zn'), [0.02, 0.22]) and np.allclose([metal(r, m)['W'] - w0 for m in ('Zn', 'Al', 'La')], [0.12, 0.07, 0.03]) and len(swap_dD(r, 'Al')) == 1)
    t('⑨ 가운데 셋은 Al · La 가운데 큰 몫', all(abs(metal(r, m)['W'] - w0 - 0.07) < 1e-9 for m in STAGES['C']))
    r = _simulate(_World(inp, base, delta={'Zn_P': {'r14': -0.04}, 'Ge_Li': {'y2': -0.2}, 'Al_P': {'h2': -0.04, 'y2': -0.04}, 'La_Li': {'h103': -0.04, 'y103': -0.04}}), rules)[0]
    t('⑨ 같은 길로 찾은 것끼리 견준다 (둘째 묶음까지 · 사슬이 낮춘 값을 쓴다 · 뒤 세대까지)', np.allclose([swap_far(r, m) for m in ('Zn', 'Ge', 'Al', 'La')], [0.04, 0.2, 0, 0], atol=1e-9))
    r, _, what, *_ = _simulate(_World(inp, base, size={'La_P': -0.45, 'Al_P': 0.09}), rules)
    t('⑧ 0.10 을 넘으면 바뀐 만큼을 값에 넣는다 (La −0.45 는 넣고 Al +0.09 는 안 넣는다)', abs(metal(r, 'La')['at'][823]['D_star'][0] - _expect(r, inp, base, 'La', 823, size=-0.45)) < 1e-6 and abs(metal(r, 'Al')['at'][823]['D_star'][0] - _expect(r, inp, base, 'Al', 823)) < 1e-6)
    t('⑧ 판정이 셀 크기에 달린 금속을 끝에 알린다', 'La' in what and 'UMA 로만' in what and line_without_size(r, 'La', False) == 1 != metal(r, 'La')['line'])
    q = Run(dict(run.uma), run.dft, rules, run.cost, run.cells)
    b, d0, corr = 'Zn_P/b0', run.size('Zn_P')['dE'], lambda P, V: P ** 2 * V / 2 * (1 / 21.7 + 1 / 32.5) / 2 / 160.21766
    q.uma[b] = dict(q.uma[b], P=2.0)
    one = q.size('Zn_P')['dE'] - d0
    for k in (f'Zn_P/t{i:02d}' for i in range(NDOP * NPAT)):
        q.uma[k] = dict(q.uma[k], P=2.0)
    h = q.size('Zn_P')['dE'] - d0
    t(f'⑧ 416 원자 셀과 그 호스트의 압력도 고쳐서 견준다 ({one:+.3f} · {h:+.3f})', abs(one + corr(2.0, q.uma[b]['V'])) < 1e-9 and abs(h - one - 7 * corr(2.0, q.uma['Zn_P/t00']['V'])) < 1e-9)

    # ---- 말
    t('말: 머리와 조건 (② MPS4 · ④ Cl 이 적은 상 · ① 은 조건 없음 · ③ 은 말하지 않는다)', say(1, False) == f'{HEAD_KO}, {LINE_KO[1]}' and 'MPS4' in say(2, False) and 'Cl 이 더 적은' in say(4, False) and say(3, True) == LINE_KO[3] and HOST_KO not in say(2, False) and HOST_KO in say(1, True) and HOST_KO in say(2, True) and 'MPS4' in say(2, True) and say(5, False) == f'{HEAD_KO}, {LINE_KO[5]}')
    x = read_out(run, inp)
    t('read: 판정의 말에 머리가 붙고, 두 끝의 줄이 다르면 그 말도 붙는다 · 금속의 순서는 두 온도에서 다 0.10 넘게 벌어진 짝만', x['metals']['Zn']['text'] == say(2, False) + '. Li 배치의 몫이 정해지면 달라질 수 있다 (센 값의 양 끝에서 저마다 줄 2 · 1)' and x['metals']['Al']['text'] == LINE_KO[3] and '줄 3 · 2' in x['metals']['Ga']['text'] and x['metals']['La']['text'] == say(1, False) and [m for m, _ in x['trivalent_order'][823]] == ['Al', 'Ga', 'In', 'Y', 'La'] and x['trivalent_ties'] == [['Ga', 'In']]
      and x['controls'] == [] and x['gauge']['needs_host'] is False)
    q = _quick(run)
    q.uma = {k: dict(v, freq_THz=[[1.06 * f for f in x] for x in v['freq_THz']]) if k.startswith('Al_P/z') else v for k, v in run.uma.items()}
    gap = lambda r, T: dict(r['trivalent_order'][T])['Al'] - dict(r['trivalent_order'][T])['Ga']
    y = read_out(_quick(q, Ga_P=gap(read_out(q, inp), 723) - 0.06), inp)
    t(f'금속의 순서: 한 온도에서라도 0.10 안이면 말하지 않는다 (차 {gap(y, 723):.2f} · {gap(y, 823):.2f})', gap(y, 723) < 0.10 < gap(y, 823) and ['Al', 'Ga'] in y['trivalent_ties'])

    z = read_out(run, inp)
    away = lambda r, a, b: [dict(r['trivalent_order'][T])[a] - dict(r['trivalent_order'][T])[b] for T in (723, 823)]
    q2 = _quick(q, Ga_P=sum(away(read_out(q, inp), 'Al', 'Ga')) / 2)
    y = read_out(q2, inp)
    g = away(y, 'Al', 'Ga')
    t(f'금속의 순서: 두 온도에서 부호가 뒤집히면 가르지 못한 짝이다 (차 {g[0]:+.2f} · {g[1]:+.2f})', g[0] * g[1] < 0 and ['Al', 'Ga'] in y['trivalent_ties'] and not any({'Al', 'Ga'} == set(p) for p in y['trivalent_clear']))
    y = read_out(_quick(q, Ga_P=min(away(read_out(q, inp), 'Al', 'Ga')) - 0.3), inp)
    t('금속의 순서: 두 온도에서 같은 쪽으로 벌어지면 낮은 쪽부터 적는다', ['Ga', 'Al'] in y['trivalent_clear'] and min(away(y, 'Al', 'Ga')) > 0.10)
    t('금속의 순서: 짝마다 갈린 것과 못 가른 것 가운데 하나에만 든다', all(len(v['trivalent_clear']) + len(v['trivalent_ties']) == 10 for v in (y, z)) and z['trivalent_left_out'] == [])
    f = lambda n, D: dict(metal=n, hold='', line=3, at={T: dict(D_star=(D + COUNT[Q[n]][T][0],) * 2, arr=COUNT[Q[n]][T]) for T in (723, 823)})
    t('⑩ 문턱에 걸친 차는 값의 끝자리와 상관없이 지나간다', not any(controls(f('Zn', a), f('Ge', b)) for a, b in ((.44, -.44), (.33, -.55), (.55, -.33), (.41, -.47), (.28, -.60), (.5, -.38))) and all(controls(f('Zn', a - .002), f('Ge', b)) for a, b in ((.44, -.44), (.41, -.47))))
    t('말: 대조의 자리를 되살렸다는 말은 두 끝에서 다 갈릴 때만', z['controls_text'] == '두 대조의 자리를 되살렸다 (Zn 은 Li 자리 쪽 · Ge 는 P 자리 쪽)' and set(z['metals']['Zn']['line_by_end']) <= {1, 2} and set(z['metals']['Ge']['line_by_end']) <= {4, 5})
    D = lambda m: metal(run, m)['at'][823]['D_star'][0] - COUNT[Q[m]][823][0]
    y = read_out(_quick(run, Zn_P=.45 - D('Zn'), Ge_P=-.45 - D('Ge')), inp)
    t('말: 둘 다 가르지 못하면 어긋나지 않는다고만 한다', y['controls'] == [] and y['metals']['Zn']['line'] == y['metals']['Ge']['line'] == 3 and '말하지 않는다' in y['controls_text'])
    y = read_out(_quick(run, Zn_P=-.6 - D('Zn')), inp)
    t('말: 대조가 어긋나면 서지 않는다고 한다', y['controls'] and y['controls_text'] == '대조가 서지 않는다')
    y = read_out(_quick(run, Zn_P=.45 - D('Zn')), inp)
    t('말: 하나만 가르지 못해도 자리를 되살렸다고 하지 않는다 (Zn)', y['controls'] == [] and y['metals']['Zn']['line'] == 3 and set(y['metals']['Ge']['line_by_end']) <= {4, 5} and '말하지 않는다' in y['controls_text'])
    y = read_out(_quick(run, Ge_P=-.45 - D('Ge')), inp)
    t('말: 하나만 가르지 못해도 자리를 되살렸다고 하지 않는다 (Ge)', y['controls'] == [] and y['metals']['Ge']['line'] == 3 and set(y['metals']['Zn']['line_by_end']) <= {1, 2} and '말하지 않는다' in y['controls_text'])
    real = controls
    try:
        globals()['controls'] = lambda *a: [('10', '걸렸다')]
        t('말: 대조에 걸린 것이 있으면 줄이 다 갈려 있어도 되살렸다고 하지 않는다', read_out(run, inp)['controls_text'] == '대조가 서지 않는다')
    finally:
        globals()['controls'] = real
    q3 = _quick(run)
    q3.uma = {k: dict(v, state='stuck') if k.startswith('Al_P/z') else v for k, v in run.uma.items()}
    y = read_out(q3, inp)
    t('금속의 순서: 못 쓰는 기록이 든 금속은 차례에 넣지 않고 뺀 것으로 적는다', y['metals']['Al']['line'] is None and y['trivalent_left_out'] == ['Al'] and all('Al' not in dict(y['trivalent_order'][T]) and len(y['trivalent_order'][T]) == 4 for T in (723, 823)) and not any('Al' in p for p in y['trivalent_clear'] + y['trivalent_ties']))
    q4 = Run(run.uma, {j: dict(v, E=v['E'] + 3.0 * (j == 'host/kd')) for j, v in run.dft.items()}, run.rules, None, run.cells)
    y = read_out(q4, inp)['gauge']
    t('read: 두 격자의 여유 W 를 바꿔 적지 않는다', gauge(q4)['W'] != gauge(q4, dense=True)['W'] and y['W_by_grid'] == {'2x2x2': gauge(q4)['W'], '3x3x3': gauge(q4, dense=True)['W']})
    t('read: 여유 W 를 두 격자에서 다 적는다', set(z['gauge']['W_by_grid']) == {'2x2x2', '3x3x3'} and z['gauge']['W_by_grid']['2x2x2'] == gauge(run)['W'] and z['gauge']['W_by_grid']['3x3x3'] == gauge(run, dense=True)['W'])
    w = next(v for v in np.arange(0.2, 3.0, 0.1) if read_out(_quick(run, host=v), inp)['gauge']['host_out'])
    y = read_out(_quick(run, host=w), inp)
    t('말: 센 범위가 다 호스트가 갈라지는 쪽이면 그 온도를 적는다', y['gauge']['host_out'] and '갈라지지 않는다고 놓고' in y['metals']['La']['text'] and str(y['gauge']['host_out'][-1]) in y['metals']['La']['text'] and HOST_KO not in y['metals']['La']['text'] and z['gauge']['host_out'] == [])

    def pressed(x):                                               # 두 셀을 똑같이 눌러 둔다 — 탄성률이 같으면 고침이 지워지고 다르면 남는다
        q = _quick(run, Ga_P=x)
        q.dft = {j: dict(v, P=1.9) if j.startswith(('Ga_P/x', 'Ga_Li/x')) else v for j, v in q.dft.items()}
        return q
    lines = lambda q, bb: len({metal(q, 'Ga', B=b)['line'] for b in bb})
    q = next(q for q in map(pressed, np.arange(-0.6, 0.61, 0.05)) if lines(q, [(b, b) for b in B_GPA]) == 1 < lines(q, itertools.product(B_GPA, repeat=2)))
    t('④ 두 셀의 탄성률이 서로 다를 때만 줄이 갈려도 부피를 옮긴다 (네 조합을 다 본다)', step_cells(q, 'Ga') == list(pair('Ga')) and step_cells(run, 'Ga') == [])
    y = read_out(_quick(run, host=0.6), inp)['metals']
    t('read: 호스트가 평형이 아니면 말마다 조건이 붙는다', y['Zn']['text'].startswith(say(2, True)) and HOST_KO in y['La']['text'] and y['Al']['text'] == LINE_KO[3])
    json.dumps(plain(x))


def _test_stops(t, stops, h, inp):
    """멈추고 묻는 때 · 더 찾기 · 말하지 않는 때."""
    rules, base, V = inp['rules'], _BASE, np.linalg.det(h.cell)
    cnt = lambda r, k: sum(x.startswith(k) for x in r.uma)

    def ends(name, w, code, where, extra=None, hours=None, also=None):
        r, kind, what, st, seq = _simulate(w, dict(rules, **(extra or {})), hours=hours)
        ok = kind == 'STOP' and what[0][0] == code and st == where and (also is None or also(r, seq))
        t(name + ('' if ok else f' — {kind} {what} {st}'), ok)
        return r
    G0, G = ['gauge'], ['gauge', 'pair']
    ends('눈금 단계가 끝나면 멈춘다 — 금속은 확인받은 뒤에', _World(inp, base), 'gauge', 'G', dict(allow=[]), also=lambda r, s: {x.split('/')[0] for x in s} == {'LiCl', 'Li2S', 'beta', 'Li7', 'host'} and 'host/kd' in r.dft)
    r = ends('⑥ 맞춤이 0.60 을 넘으면 멈춘다 · 대조를 시작하지 않는다', _World(inp, dict(base, Li7=2.4)), '6', 'G', also=lambda r, s: not any(x.startswith(('Zn', 'Ge')) for x in s))
    ends('⑥ 반대쪽으로 0.60 을 넘어도', _World(inp, dict(base, Li7=-0.6)), '6', 'G')
    ends('⑥ 진동의 몫이 0.10 넘게 다르면 멈춘다', _World(inp, base, freq={'Li7': 5.08}), '6', 'G')
    r = _simulate(_World(inp, dict(base, Li7=1.9)), rules)[0]
    t('⑥ 맞춤이 0.40 과 0.60 사이면 멈추지 않고 두 값 다에서 성립하는 말만 쓴다', gauge(r)['both'] and 0.40 < max(map(abs, gauge(r)['shift'].values())) < 0.60 and metal(r, 'La')['line'] == line_of(set.intersection(*(claims(x[k][i], metal(r, 'La')['W'], x['E'], x['G']) for x in metal(r, 'La')['at'].values() for k in ('D_T', 'D_star') for i in (0, 1)))))

    # ---- ① 찾기를 더 하는 때
    d48 = {f'r{k}': 1.5 - 0.03 * k for k in range(48)}            # 뒤로 갈수록 낮다 — 묶음마다 0.36 eV 씩
    n = lambda r, c: [cnt(r, f'{c}/{k}') for k in 'rh']
    ends('① Li7PS6 이 48 번 안에 자리 잡지 않으면 멈춘다', _World(inp, base, delta={'Li7': d48}), '1:Li7', 'G', also=lambda r, s: n(r, 'Li7') == [48, 72] and n(r, 'host') == [24, 36] and cnt(r, 'host/v') == 3)
    ends('① 호스트도', _World(inp, base, delta={'host': d48}), '1:host', 'G', also=lambda r, s: cnt(r, 'host/r') == 48)
    r = [_simulate(_World(inp, base, delta={'Li7': {'r14': x}, 'host': {'r14': x}}), dict(rules, allow=[]))[0] for x in (0.18, 0.22)]
    t('① 눈금의 두 셀은 셀마다 0.20 까지', [[cnt(x, 'Li7/r'), cnt(x, 'host/r')] for x in r] == [[24, 24], [36, 36]] and r[0].check1('host', 24)['ok'] and not r[1].check1('host', 24)['ok'])
    r, kind, what, st, _ = _simulate(_World(inp, base, delta={'Zn_P': d48}), rules)
    t('① Zn 한 자리만 모자라도 두 자리에 똑같이 더하고, 끝내 안 맞으면 대조를 판정하지 못해 멈춘다', kind == 'STOP' and st == 'A' and what[0][0] == '10' and '판정하지 못했다' in what[0][1] and all(n(r, c) == [48, 72] for c in pair('Zn')) and n(r, 'Ge_P') == [24, 36])
    r, kind, *_ = _simulate(_World(inp, base, delta={'Ga_P': d48}), rules)
    x = read_out(r, inp)['metals']
    t('① 끝내 안 맞은 금속은 값만 적고 말하지 않는다 (폭을 넓혀 말하지 않는다)', kind == 'END' and x['Ga']['line'] is None and x['Ga']['text'].startswith('값만 적는다 — 찾기를 48 번까지') and x['In']['line'] == 3 and not x['Ga']['checks']['search_ok'])
    ends('① 양 끝 (Al · La) 가운데 하나를 판정하지 못하면 가운데 셋 앞에서 묻는다', _World(inp, base, delta={'La_Li': d48}), 'same_line', 'C', also=lambda r, s: not any(x.startswith(('Ga', 'In', 'Y')) for x in s))
    r = [_simulate(_World(inp, base, delta={'Zn_P': {'r14': y}}), rules)[0] for y in (0.09, 0.11)]
    t('① 도핑 셀은 0.10 까지', [cnt(x, 'Zn_P/r') for x in r] == [24, 36])
    late = {f'r{k}': {18: 0.0, 30: 0.04}.get(k, 0.2 if k < 12 else 0.3) for k in range(48)}
    r, kind, *_ = _simulate(_World(inp, base, delta={'Zn_P': late}), rules)
    t('① 두 묶음의 가장 낮은 값이 0.10 넘게 다르면 12 개씩 더한다 (셋째 묶음이 맞아 36 에서 멎는다) · ⑨ 의 셀도 같은 수로', kind == 'END' and all(n(r, c) == [36, 54] and [cnt(r, f'{c}/{k}') for k in 'xyXY'] == [36, 54] * 2 for c in pair('Zn')) and n(r, 'Ge_P') == [24, 36])
    one = dict({f'r{k}': 0.0 if k in (3, 5, 7) else 0.2 + 0.03 * k for k in range(48)}, h3=-0.01)
    r = _simulate(_World(inp, base, delta={'Ga_P': one}), rules)[0]
    c1 = r.check1('Ga_P', 48)
    t('① 한 묶음 안에서만 되풀이된 값은 세지 않는다', not c1['ok'] and abs(c1['gap'] - 0.57) < 1e-9 and list(c1['blocks']) == [0, 1, 2, 3])
    c1 = _simulate(_World(inp, base, delta={'Ga_P': dict(one, h12=-0.52)}), rules)[0].check1('Ga_P', 24)
    t('① 사슬이 찾은 값도 그 묶음의 것으로 센다', c1['ok'] and abs(c1['gap'] - 0.05) < 1e-9)
    c1 = Run({k: v for k, v in r.uma.items() if k[:6] in ('Ga_P/r', 'Ga_P/h') and int(k[6:]) % 100 < NX}, {}, r.rules).check1('Ga_P', 24)
    t('① 묶음 하나의 답만으로는 맞았다고 하지 않는다', not c1['ok'] and c1['gap'] is None and list(c1['blocks']) == [0])

    # ---- DFT 로 넘기는 셋 · 둘
    run = _simulate(_World(inp, base), rules)[0]
    e = run.uma['Zn_P/r02']['E']
    q = lambda *x: [dict(run.uma['Zn_P/h002']['q'][0], E=e + v) for v in x]
    big = lambda **k: Run({**run.uma, **{f'Zn_P/{a}': dict(run.uma[f'Zn_P/{a}'], q=v) for a, v in k.items()}}, run.dft, rules, None, inp['cells'])
    lw = big(h002=q(-.06, -.04, -.02))
    t('② 낮은 셋: 가장 낮은 것 · 다른 묶음의 가장 낮은 것 · 나머지에서 가장 낮은 것', lw.lowest('Zn_P', 24)[0] == 'Zn_P/h002#0' and int(lw.lowest('Zn_P', 24)[1].split('#')[0][-2:]) >= 12 and lw.lowest('Zn_P', 24)[2] == 'Zn_P/h002#1')
    lw = big(h002=q(-.06), h112=q(-.055, .03, .034)).lowest('Zn_P', 24)
    t('② 0.01 eV 안의 것은 같은 구조로 보고 한 번만 넘긴다 (두 묶음이 같은 바닥을 찾았을 때)', lw[0] == 'Zn_P/h002#0' and 'Zn_P/h112#0' not in lw and len(lw) == 3)
    un = Run({**run.uma, 'Zn_P/r05': dict(run.uma['Zn_P/r05'], state='unconverged', E=e - 9), 'Zn_P/r06': dict(run.uma['Zn_P/r06'], state='overlap', E=e - 9), 'Zn_P/h002': dict(run.uma['Zn_P/h002'], q=[dict(q(-8.0)[0], fmax=0.05)] + q(0.0))}, {}, rules)
    t('찾기: 다 풀리지 않았거나 원자가 겹친 구조는 세지 않는다', abs(un.pool('Zn_P', 24)[0][0] - run.pool('Zn_P', 24)[0][0]) < 1e-9)
    t("구조의 이름: '#1' 은 그 사슬이 남긴 둘째 구조 · '#end' 는 끝난 자리", run.struct('Zn_P/h002#1')['E'] > run.struct('Zn_P/h002#0')['E'] and run.struct('Zn_P/h002#end')['pos'] is run.uma['Zn_P/h002']['end'] and run.struct('Zn_P/h002#end')['E'] == run.uma['Zn_P/h002']['trace'][-1])
    v = [dict(sym=['Li'], pos=[[0.1 * i, 0, 0]], freq_THz=[[4.0 + i] * 3, [4.0 + i] * 6], n=2, E=0.0) for i in range(3)]
    hand = Run({f'Zn_P/{a}{i}': dict(x, freq_THz=[[f + 9 * (a == 'v') for f in y] for y in x['freq_THz']]) for a in 'vz' for i, x in enumerate(v)}, {f'Zn_P/s{i}': dict(E=e) for i, e in enumerate((-1.0, -3.0, -2.0))}, rules)
    t('③ 이완은 단일점이 낮은 차례로 시작한다 (UMA 의 차례가 아니라)', [job_def(hand, inp, f'Zn_P/x{i}')['src'] for i in (0, 1)] == [1, 2] and job_def(hand, inp, 'Zn_P/x0')['pos'] == v[1]['pos'])
    hand.dft.update({'Zn_P/x0': dict(E=-3.0, src=1), 'Zn_P/x1': dict(E=-3.1, src=2)})
    t('진동의 몫은 마지막에 고른 구조를 압력이 없는 부피로 옮겨 낸 것이다 (단단히 이완한 셀의 것이 아니라)', abs(hand.F('Zn_P', 823) - 6 * _f1(6.0, 823)) < 1e-9)
    t('DFT: 단일점 셋 → 이완 둘 (둘째가 0.30 안) · 촘촘한 k 는 눈금의 두 셀과 Zn · Ge · La 만', {'Li7/kd', 'host/kd', 'Li2S/p0', 'beta/x1'} <= set(run.dft) and not {'beta/kd', 'LiCl/kd'} & set(run.dft) and all(sorted(j.split('/')[1] for j in run.dft if j.startswith(c + '/')) == sorted(['s0', 's1', 's2', 'x0', 'x1'] + (['kd'] if m in KCHK else [])) for m in Q for c in pair(m)))
    t('k 격자: 셀마다 밀린 2×2×2 · 촘촘한 것 3×3×3 · β 4×3×2 · Li2S 와 LiCl 밀린 6×6×6', {j: job_def(run, inp, j)['k'] for j in ('Zn_P/s0', 'Zn_Li/x0', 'Li7/x0', 'host/x0', 'Zn_P/kd', 'beta/x0', 'LiCl/p3', 'Li2S/p0')} ==
      {**{j: ((2, 2, 2), (1, 1, 1)) for j in ('Zn_P/s0', 'Zn_Li/x0', 'Li7/x0', 'host/x0')}, 'Zn_P/kd': ((3, 3, 3), (0, 0, 0)), 'beta/x0': ((4, 3, 2), (0, 0, 0)), 'LiCl/p3': ((6, 6, 6), (1, 1, 1)), 'Li2S/p0': ((6, 6, 6), (1, 1, 1))})

    # ---- ⑩ 대조 · 같은 줄 · 진동의 바닥
    ends('⑩ Zn 이 P 자리 쪽 줄이면 멈추고 양 끝을 하지 않는다', _World(inp, dict(base, Zn_P=-0.45)), '10', 'A', also=lambda r, s: not any(x.startswith(('Al', 'La')) for x in s))
    ends('⑩ 대조의 금속이 넣은 자리를 떠났으면 대조를 판정하지 못한다', _World(inp, base, stray={'Zn_P': 1.3}), '10', 'A', also=lambda r, s: '넣은 자리에 있지 않다' in judge_metal(r, 'Zn')[0]['hold'] and judge_metal(r, 'Ge')[0]['hold'] == '')
    ends('양 끝의 금속이 넣은 자리를 떠났으면 가운데 셋 앞에서 묻는다', _World(inp, base, stray={'La_P': 1.3}), 'same_line', 'C', also=lambda r, s: not any(x.startswith(('Ga', 'In', 'Y')) for x in s))
    ends('⑩ Ge 가 Li 자리 쪽 줄이면 멈춘다', _World(inp, dict(base, Ge_P=0.70, Zn_P=1.4)), '10', 'A')
    r = [_simulate(_World(inp, dict(base, Zn_P=base['Ge_P'] + x)), rules) for x in (0.86, 0.90)]
    t('⑩ 두 대조의 D* 가 0.30 넘게 벌어지지 않으면 멈춘다 (줄로는 걸리지 않아도 · 배치의 몫의 차 −0.58 을 넣고)', r[0][1] == 'STOP' and r[0][2][0][0] == '10' and '가를 힘이 없다' in r[0][2][0][1] and r[1][1] == 'END')
    ends('Al 과 La 가 같은 줄이면 가운데 셋 앞에서 멈춘다', _World(inp, dict(base, La_P=0.30)), 'same_line', 'C', also=lambda r, s: not any(x.startswith(('Ga', 'In', 'Y')) for x in s))
    t('allow 에 적힌 멈춤만 지나간다', _simulate(_World(inp, dict(base, La_P=0.30)), dict(rules, allow=G + ['same_line']))[1] == 'END')
    r, kind, *_ = _simulate(_World(inp, base, stray={'Zn_P': 1.3}), dict(rules, allow=G + ['10']))
    t('판정하지 못한 대조를 지나가라고 적었으면 가운데 셋은 Al 과 La 의 줄만 보고 간다', kind == 'END' and bool(judge_metal(r, 'Zn')[0]['hold']) and 'Y_P/x0' in r.dft)
    fr = {'Y_P': (5.0, 3, 0.6)}
    r, kind, *_ = _simulate(_World(inp, dict(base, Y_P=1.15), freq=fr), rules)
    x, y = read_out(r, inp)['metals']['Y'], [metal(r, 'Y', floor=f) for f in (0.5, 1.0)]
    t(f"진동의 바닥을 1.0 THz 로 바꾸면 줄이 달라지는 금속은 말하지 않는다 (823 K 의 값 {y[0]['at'][823]['D_star'][0]:.2f} → {y[1]['at'][823]['D_star'][0]:.2f})", kind == 'END' and y[0]['line'] != y[1]['line'] == x['line_floor2'] and x['line'] is None and '진동을 다루는 법' in x['text'] and x['structures']['Y_P']['soft']['below'] == [0] * 8)

    # ---- ④ 압력
    r, kind, *_ = _simulate(_World(inp, base, P={'La_P': 2.3, 'Li7': -2.4}, B={'La_P': 24.0}), rules)
    E0 = lambda c, P, B: (lambda lo: (r.final(c)['E'] - _bm4(lo, B)[1](V)))(min(np.arange(V * 0.85, V * 1.2, 0.02), key=lambda v: abs(_bm4(v, B)[0](V) - P)))
    t('④ 압력이 2 GPa 를 넘으면 부피를 한 걸음 옮겨, 두 부피로 맞춘 바닥의 에너지를 쓴다 (다섯 점 대신)', kind == 'END' and {j for j in r.dft if j.endswith('/w0')} == {'La_P/w0', 'Li7/w0'} and abs(r.E('La_P') - E0('La_P', 2.3, 24.0)) < 2e-3 and abs(r.E('Li7') - E0('Li7', -2.4, 27.0)) < 2e-3 and r.E('La_P', 0) == r.final('La_P')['E'] and r.E('La_P', 21.7) == r.E('La_P', 32.5))
    D = job_def(r, inp, 'La_P/w0')
    t('④ 옮기는 부피는 V(1 + P/B) · 이온만 다시 이완한다', abs(np.linalg.det(np.asarray(D['cell'])) / V - (1 + 2.3 * 2 / (21.7 + 32.5))) < 1e-9 and D['relax'] and np.allclose(np.asarray(D['pos']) / (1 + 2.3 * 2 / 54.2) ** (1 / 3), r.final('La_P')['pos']) and job_def(r, inp, 'La_P/w0')['k'] == K_MAIN)
    x = read_out(r, inp)
    t('read: 옮긴 셀의 두 압력 · 바닥의 부피 · 탄성률을 적는다', x['metals']['La']['checks']['steps']['La_P']['B0_GPa'] == eos2(r.final('La_P'), r.dft['La_P/w0'])[2] and abs(x['metals']['La']['checks']['steps']['La_P']['B0_GPa'] - 24.0) < 0.05 and x['metals']['La']['checks']['steps']['La_P']['bad'] == '' and set(x['gauge']['steps']) == {'Li7'})
    # ---- 대조까지만 (개정 2 ㄷ) · 못 쓰는 기록 (ㄴ)
    r = ends('대조가 끝나면 늘 멈춘다 — 양 끝의 금속을 시작하지 않는다', _World(inp, base), 'pair', 'A', dict(allow=G0), also=lambda r, s: {x.split('_')[0] for x in s if '_' in x.split('/')[0]} == {'Zn', 'Ge'} and ready(r, 'Zn') and ready(r, 'Ge'))
    t('대조에서 멈춘 기록을 읽는다', set(read_out(r, inp)['metals']) == {'Zn', 'Ge'} and read_out(r, inp)['state']['what'][0][0] == 'pair')
    r = ends('④ 대조의 두 부피가 어긋나면 멈춘다', _World(inp, base, P={'Zn_P': 2.2}, res={'Zn_P': 0.05}), '4:Zn_P', 'A')
    x = read_out(r, inp)
    t('read: 부피 확인이 어긋난 금속은 판정하지 않는다 · 대조도 서지 않는다', x['metals']['Zn']['line'] is None and x['metals']['Zn']['text'].startswith('값만 적는다') and '벗어난다' in ' '.join(x['metals']['Zn']['checks']['stop']) and ('controls' not in x or any('Zn 을 판정하지 못했다' in c for c in x['controls'])))
    r = _simulate(_World(inp, base, P={'Zn_P': 2.2}, res={'Zn_P': 0.05}), dict(rules, allow=G + ['4:Zn_P']))
    t('그 멈춤을 지나가라고 적어도 대조가 막는다', r[1] == 'STOP' and r[3] == 'A' and r[2][0][0] == '10' and '못 쓰는 기록' in r[2][0][1])
    ends('④ 부피를 옮긴 뒤에도 2 GPa 를 넘으면 멈춘다 (어림보다 훨씬 무르거나 딱딱할 때)', _World(inp, base, P={'La_P': 5.5}, B={'La_P': 90.0}), '4:La_P', 'B')
    ends('④ 두 부피의 에너지가 상태방정식에서 0.02 eV 넘게 벗어나면 멈춘다', _World(inp, base, P={'La_P': 2.3}, res={'La_P': 0.03}), '4:La_P', 'B')
    ends('④ 부피를 옮기자 원자가 1 Å 넘게 움직이면 멈춘다 (다른 배치다)', _World(inp, base, P={'La_P': 2.3}, slip={'La_P': 1.2}), '4:La_P', 'B')
    w5 = lambda **k: _World(inp, base, P={c: 2.3 for c in ('host', 'La_P', 'La_Li', 'Al_P', 'Al_Li')}, **k)
    ends('④ 부피를 옮겨야 하는 셀이 넷을 넘으면 멈춘다 (눈금의 셀까지 세어 다섯째에서)', w5(), '4n', 'B', also=lambda r, s: sum(j.endswith('/w0') for j in r.dft) == 4)
    r, kind, *_ = _simulate(w5(), dict(rules, allow=G + ['4n']))
    t('… 지나가기로 정하면 다섯째도 옮긴다', kind == 'END' and sum(j.endswith('/w0') for j in r.dft) == 5)
    r = [_simulate(_World(inp, base, P={c: p}), dict(rules, allow=[]))[0].dft for c in ('Li7', 'host') for p in (-0.55, -0.45, 1.09)]
    t('④ 눈금의 셀은 0.5 GPa 부터 부피를 옮긴다 · 도핑 셀은 2 GPa 부터', [sorted(j for j in x if j.endswith('/w0')) for x in r] == [['Li7/w0'], [], ['Li7/w0'], ['host/w0'], [], ['host/w0']] and not any(j.endswith('/w0') for j in _simulate(_World(inp, base, P={'La_P': 1.09}), rules)[0].dft))
    ends('④ 눈금의 셀도', _World(inp, base, P={'host': -2.3}, res={'host': -0.03}), '4:host', 'G')
    d = min(metal(run, 'La')['at'][T]['D_star'][0] - metal(run, 'La')['at'][T]['E'] - metal(run, 'La')['W'] for T in (723, 823))
    p = math.sqrt(d * 4 * 160.21766 / (V * (1 / 21.7 + 1 / 32.5)))      # 두 B 의 가운데 보정이 값을 ① 의 선에 갖다 놓는 압력
    a = {k: _simulate(_World(inp, dict(base, La_P=base['La_P'] + k), P={'La_P': 1.9}), rules)[0] for k in (0.0, 0.5 * V / 160.21766 * 1.9 ** 2 * (1 / 21.7 + 1 / 32.5) / 2 - d)}
    t('④ 압력이 작아도 B 를 무엇으로 잡느냐에 (네 조합) 줄이 갈리면 두 셀 다 한 걸음 옮긴다', [{j for j in x.dft if j.endswith('/w0')} for x in a.values()] == [set(), {'La_P/w0', 'La_Li/w0'}] and step_bad(list(a.values())[1], 'La_P') == '')
    x = read_out(list(a.values())[0], inp)['metals']['La']['checks']['line_by_B']
    t('read: 네 조합의 줄을 적는다', set(x) == {'21.7 · 21.7', '21.7 · 32.5', '32.5 · 21.7', '32.5 · 32.5'} and set(x.values()) == {2})

    # ---- 폭 · 상한 · 촘촘한 격자 · 못 쓰는 기록
    ends('W 가 0.47 을 넘으면 멈춘다 (0.27 + 0.21)', _World(inp, base, swap={'Zn_P': 0.31}), 'W:Zn', 'A')
    r = _simulate(_World(inp, base, swap={'Al_P': 0.35}), dict(rules, allow=G + ['W:Al', 'W:Ga', 'W:In', 'W:Y']))[0]
    x = read_out(r, inp)['metals']
    t('… 지나가기로 정해도 그 금속은 값만 적고 판정의 말을 쓰지 않는다', x['Al']['line'] is None and x['Al']['W'] > 0.47 and x['Al']['text'].startswith('값만') and x['La']['line'] is not None)
    ends('⑥-2 호스트의 ε 이 −0.15 아래면 두 배를 W 에 — 눈금만으로 0.47 을 넘치면 눈금에서 멈춘다', _World(inp, dict(base, host=1.8)), '6', 'G', dict(allow=[]), also=lambda r, s: any('판정 폭 W' in x for x in gauge(r)['stop']) and abs(gauge(r)['W'] - W_REST - gauge(r)['add_W']) < 1e-12)
    t('… 0.46 은 지나간다 (0.27 + 0.19)', _simulate(_World(inp, base, swap={'Zn_P': 0.29}), rules)[1] == 'END')
    ends('눈금과 대조가 50 시간에 닿으면 멈춘다', _World(inp, base), 'cap_A', 'G', hours=2.5)
    r, kind, what, st, _ = _simulate(_World(inp, base), dict(rules, allow=G + ['cap_A']), hours=1.6)
    t('모두 150 시간에 닿으면 멈춘다', kind == 'STOP' and what[0][0] == 'cap_all' and 149.9 <= sum(r.cost.values()) < 152)
    r, kind, _, _, seq = _simulate(_World(inp, base, dk={'La_P': 0.05, 'Li7': 0.4}), rules)
    t('⑤ 0.02 를 넘으면 모든 셀을 촘촘한 격자로 다시 낸다 (β · 결정은 빼고)', kind == 'END' and need_dense(r) and all(f'{c}/kd' in r.dft for c in ['Li7', 'host'] + [c for m in Q for c in pair(m)]) and 'beta/kd' not in r.dft)
    t('⑤ 그 값으로 읽는다 (La +0.05 · 눈금 −0.2)', abs(metal(r, 'La', dense=True)['at'][823]['D_star'][0] - _expect(r, inp, dict(base, La_P=base['La_P'] + 0.05, Li7=1.6), 'La', 823)) < 1e-6)
    a = [need_dense(_simulate(_World(inp, base, dk=d), dict(rules, allow=[]))[0]) for d in (dict(Li7=0.03), dict(Li7=0.05), dict(host=0.07), dict(host=0.1))]
    t('⑤ 눈금의 셀에서 넘어도 모든 셀을 촘촘하게 (맞춤은 Li7PS6 셀의 반 · ε 은 호스트 셀의 4 분의 1)', a == [False, True, False, True])
    a = [need_dense(_simulate(_World(inp, base, dk=d), rules)[0]) for d in (dict(Ge_Li=0.03), dict(Zn_P=0.05, Zn_Li=0.05))]
    t('⑤ 금속 하나만 넘어도 모든 셀을 촘촘하게 · 두 자리가 똑같이 움직이면 넘은 것이 아니다', a == [True, False])
    ends('진동을 낸 이완이 끝까지 가지 않았으면 멈춘다 (눈금)', _World(inp, base, bad={'Li7/v1': 'unconverged'}), 'state:Li7/v1', 'G', also=lambda r, s: not any(x.startswith('Li7/s') for x in s))
    for a, w in (('unconverged', '끝까지'), ('imag', '허수 모드'), ('moved', '다른 배치')):
        ends(f'압력이 없는 부피의 진동을 못 쓰면 멈춘다 — {w}', _World(inp, base, bad={'host/z0': a}), 'state:host/z0', 'G', also=lambda r, s: w in shaky(r, GCELLS)[0][1])
    ends('… 금속에서도', _World(inp, base, bad={'Ge_P/z0': 'imag'}), 'state:Ge_P/z0', 'A')
    ends('다른 파수 점에만 허수가 있어도 자리를 떠났으면 멈춘다', _World(inp, base, bad={'Ge_P/z0': 'imag_far'}), 'state:Ge_P/z0', 'A', also=lambda r, s: '다른 배치' in shaky(r, ('Ge_P',))[0][1])
    a, b = (_simulate(_World(inp, base, bad=x), rules) for x in ({'Ge_P/z0': 'imag_out', 'host/z0': 'imag_out'}, {}))
    t('다른 파수 점에만 허수가 있는 기록은 멈추지 않는다 (개정 3) · 같은 일을 하고 끝까지 간다 · 그 모드는 0.5 THz 로 센다', a[1] == b[1] == 'END' and a[4] == b[4] and all(a[0].uma[x]['state'] == 'imag' for x in ('Ge_P/z0', 'host/z0'))
      and abs(a[0].F('Ge_P', 823) - b[0].F('Ge_P', 823) - (_f1(0.5, 823.0) - _f1(5.0, 823.0)) / 7) < 1e-9 and all(stand(r) == 'ok' for r in a[0].uma.values()) and '버린' not in status_of(a[0]))      # 8 이 아니라 7 — Γ 의 빈 세 자리를 다른 일곱 점의 낮은 세 모드의 평균으로 채우기 때문이다
    o = read_out(a[0], inp)['metals']
    t('읽은 결과에 몇 개를 그렇게 셌는지 적는다', o['Ge']['soft_text'] == 'P 자리 셀은 이웃 셀끼리 어긋나는 허수 모드 1 개를 0.5 THz 로 셌다' and o['Zn']['soft_text'] == '' and o['Ge']['structures']['Ge_P']['soft']['left'] == 1)
    _test_mix(t, inp, rules, base)
    q = _simulate(_World(inp, base), rules)
    n = [x for x in q[4] if x.split('/')[1][0] == 'z']
    t('압력이 없는 부피의 진동은 DFT 가 고른 구조에서만 낸다 (셀마다 하나) · DFT 의 이완이 끝난 뒤에', sorted(n) == sorted(f'{c}/z0' for c in [*GCELLS, *(c for m in Q for c in pair(m))]) and all(q[4].index(f'{c}/x0') < q[4].index(f'{c}/z0') for c in ['Li7', 'host', 'beta', 'Zn_P', 'Y_Li']))
    r, kind, what, *_ = _simulate(_World(inp, base, bad={'Zn_Li/v0': 'unconverged'}), dict(rules, allow=G + ['state:Zn_Li/v0']))
    t('못 쓰는 진동을 지나가라고 적어도 대조가 막는다', kind == 'STOP' and [x[0] for x in what] == ['10'] and '못 쓰는 기록' in what[0][1])
    r, kind, *_ = _simulate(_World(inp, base, bad={'Zn_Li/v0': 'unconverged'}), dict(rules, allow=G + ['state:Zn_Li/v0', '10']))
    x = read_out(r, inp)['metals']
    t('… 지나가기로 정해도 그 금속은 값만 적는다', kind == 'END' and x['Zn']['line'] is None and x['Zn']['text'].startswith('값만') and '끝까지' in x['Zn']['checks']['stop'][0] and x['Ge']['line'] == 4)

    # ---- ⑧ 셀 크기
    r = _simulate(_World(inp, base, size={'La_P': -0.45}, jump=('La_P/b0', 'Zn_P/b0', 'Zn_P/b2', 'Zn_P/t04'), bad={'La_P/b1': 'overlap', 'Zn_P/b1': 'unconverged', 'Zn_P/t17': 'overlap'}), rules)[0]
    b = lambda c: sorted(x.split('/')[1] for x in r.uma if x.startswith(c + '/b'))
    x = read_out(r, inp)['metals']
    t('⑧ 416 원자에서 다른 배치로 넘어가거나 안 풀렸으면 다음 후보로 (셋까지) · 호스트가 낮은 짝부터', [b('La_P'), b('La_Li'), b('Zn_P')] == [['b0', 'b1', 'b2'], ['b0'], ['b0', 'b1', 'b2']] and [r.uma[f'La_P/b{i}']['src'] for i in range(3)] == ['La_P/t04', 'La_P/t17', 'La_P/t30'])
    t('⑧ 이완하다 Li 이 1 Å 넘게 움직였거나 겹친 호스트는 쓰지 않는다', [r.uma[f'Zn_P/b{i}']['src'] for i in range(3)][0] == 'Zn_P/t30' and not {'Zn_P/t04', 'Zn_P/t17'} & {r.uma[f'Zn_P/b{i}']['src'] for i in range(3)})
    t('⑧ 셀 크기의 몫 = 큰 셀 − 호스트 일곱 − 도핑 셀 (두 자리의 차)', abs(size_dD(r, 'La') + 0.45) < 1e-6 and x['La']['size_text'] == '셀 크기를 탄다' and x['Al']['size_text'] == '셀 크기에 거의 안 달렸다')
    t('⑧ 셋 다 안 되면 재지 못했다고 적고 값을 고치지 않는다', size_dD(r, 'Zn') is None and x['Zn']['size'] is None and x['Zn']['size_text'].startswith('셀 크기의 몫은 재지 못했다') and x['Zn']['line'] == 2 and x['Zn']['checks']['size']['Zn_P']['moved_A'][0] > 1.1)

    # ---- 읽을 때 적는 것
    q = Run({k: v for k, v in run.uma.items() if k != 'Zn_P/z0'}, run.dft, rules, None, inp['cells'])
    t('read: 부피를 맞춘 진동이 아직 없는 금속은 읽지 않는다', not ready(q, 'Zn') and ready(q, 'Ge') and set(read_out(q, inp)['metals']) == set(Q) - {'Zn'})
    q = Run({k: v for k, v in run.uma.items() if k != 'Li7/z0'}, run.dft, rules, None, inp['cells'])
    t('read: 눈금의 부피를 맞춘 진동이 없으면 눈금의 값을 내지 않는다', 'gauge' not in read_out(q, inp) and 'gauge' in read_out(run, inp))
    r = Run(run.uma, dict(run.dft), rules, None, inp['cells'])
    for k in ('Y_P/x0', 'Y_P/x1'):
        p = np.array(r.dft[k]['pos'])
        p[r.dft[k]['sym'].index('Y')] += [1.3, 0, 0]
        r.dft[k] = dict(r.dft[k], pos=p.tolist())
    x = read_out(r, inp)['metals']
    t('금속이 넣은 자리에서 1.0 Å 넘게 벗어났으면 자리의 이름으로 말하지 않는다', x['Y']['line'] is None and x['Y']['text'].startswith('금속이 넣은 자리에 있지 않다') and x['Al']['text'] == LINE_KO[3] and x['Y']['at'][823]['D_star'] == metal(r, 'Y')['at'][823]['D_star'])
    r = _simulate(_World(inp, base, P={'Li7': 0.45, 'host': -0.4}, freq={'Zn_P': (5.0, 2, 0.3)}), dict(rules, allow=G + ['6', '10', 'same_line']))[0]
    for k in ('Zn_P/x0', 'Zn_P/x1'):
        p = np.array(r.dft[k]['pos']) + 2.0                          # 통째로 밀린 것은 세지 않는다
        p[40] += [0, 1.4, 0]
        r.dft[k] = dict(r.dft[k], pos=p.tolist())
    x = read_out(r, inp)
    y, z = x['gauge'], x['metals']['Zn']['structures']
    t('read: 눈금의 압력 · 보정 전 값 · 두 B 의 맞춤 · ① · 촘촘한 격자의 변화 · 옛 격자의 Li2S 와의 차가 적힌다', y['P_GPa'] == {'Li7': 0.45, 'host': -0.4, 'beta': 0.0} and y['free']['Li7'] == dict(dV=-0.03, P_left_GPa=0.0, moved_A=0.1) and set(y['free']) == set(GCELLS) and abs(y['W'] - W_REST - y['add_W']) < 1e-9 and abs(y['X_energy_raw'] - y['X_energy'] - 0.45 ** 2 * V / 8 / 160.21766 * (1 / 21.7 + 1 / 32.5) / 2) < 1e-9
      and y['shift_by_B'][21.7][823] > y['shift'][823] > y['shift_by_B'][32.5][823] and y['search']['Li7']['ok'] and y['k_change'] == {'shift': 0.0, 'eps': 0.0} and y['shaky'] == [] and abs(y['Li2S_vs_old_mesh']) < 1e-9)
    t('read: UMA 에서 DFT 로 가며 1 Å 넘게 움직인 원자가 있으면 적는다 · 작은 진동수의 수 (파수 점마다)', abs(z['Zn_P']['moved_A'] - 1.4) < 1e-5 and z['Zn_P']['moved_far'] and not z['Zn_Li']['moved_far'] and z['Zn_P']['soft']['below'] == [2] * 8 and z['Zn_Li']['soft']['below'] == [0] * 8)
    c = lambda **k: left_s(Run(run.uma, {j: d for j, d in run.dft.items() if not j.startswith(k.get('no', '-'))}, dict(rules, allow=G + k.get('allow', [])), dict(G=10.0, A=30.0, B=k.get('B', 5.0)), inp['cells']))
    t('상한까지 남은 시간: 대조는 50 시간 · 그 뒤는 150 시간에서 · 넘어가기로 한 상한은 뺀다', [c(no='Zn'), c(no='La'), c(no='Zn', B=108.0), c(no='Zn', allow=['cap_A']), c(no='Zn', B=200.0), c(no='Zn', allow=['cap_A', 'cap_all'])] == [35640, 377640, 6840, 377640, 0, 10 ** 9])
    y = lambda h: next_step(Run(run.uma, {j: d for j, d in run.dft.items() if not j.startswith('Zn')}, dict(rules, allow=G), h, inp['cells']))[0]
    t('상한 여섯 분 앞에서부터 새로 시작하지 않는다', [y(dict(A=49.89)), y(dict(A=49.91)), y(dict(A=49.0, B=100.89)), y(dict(A=49.0, B=100.91))] == ['DFT', 'STOP', 'DFT', 'STOP'])

    # ---- 금속이 자리를 떠났나
    s, p = start_of(inp, 'Al_P', 0)
    fp = np.asarray(inp['cells']['frame_pos'])
    p0 = np.vstack([fp, p[28:]])
    ip = s.index('Al')
    q = p0.copy()
    q[ip] += [1.3, 0, 0]
    al = lambda x, site, y=s: left_site(y, x, h.cell, fp[4:28], fp[:4], site)[0]
    t('P 자리: 1.0 Å 넘게 벗어나면 떠난 것 · 셀이 통째로 밀린 것은 아니다', al(q, 'P') and not al(p0 + 3.0, 'P') and not al(p0, 'P'))
    s2, _ = start_of(inp, 'Al_Li', 0)
    p2 = np.vstack([fp, np.asarray(inp['starts']['q3_Li'][0]['cat'])])
    q2 = p2.copy()
    q2[28], q2[0] = p2[0], p2[0] + [2.4, 0, 0]
    q3 = p2.copy()
    q3[0] += [1.5, 0, 0]                                          # 금속은 제자리인데 P 가 밀려났다
    t('Li 자리: 금속이 P 를 밀어내고 들어가면 떠난 것 · P 만 밀려나도', al(q2, 'Li', s2) and not al(p2, 'Li', s2) and al(q3, 'Li', s2))


def _test_mix(t, inp, rules, base):
    """개정 4 — S 와 Cl 을 섞은 셀 여덟: 언제 도나 · 무엇에서 출발하나 · 상한 · 읽는 법."""
    X = dict(rules, allow=['gauge', 'pair', MIX])
    r, kind, what, st, seq = _simulate(_World(inp, base, mix={'Ge_P': (-0.05, -0.05), 'Ge_Li': (-1.25, -1.15), 'Zn_P': (-0.29, -0.30), 'Zn_Li': (-0.26, -0.31)}), X)
    t('섞은 셀: 대조의 계산이 다 끝난 뒤에 여덟을 차례대로 돌고 끝낸다 · 다음 금속으로 안 간다', (kind, st) == ('END', 'D') and seq[-8:] == mix_jobs() == [f'{c}/u{k}' for c in ('Ge_P', 'Ge_Li', 'Zn_P', 'Zn_Li') for k in (1, 2)]
      and not any(x.startswith(('Al', 'La')) for x in seq) and '여덟이 다 끝났다' in what and replay(r) == [])
    b = _simulate(_World(inp, base, swap={'Ge_Li': (-1.2, -1.1)}), dict(rules, allow=['gauge']))
    t('섞은 셀: 표지가 없으면 하나도 안 돌고, 폭이 넘은 자리에서 전처럼 멈춘다', not any('/u' in x for x in b[4]) and b[1] == 'STOP' and b[2][0][0] == 'W:Ge')

    def lowest(c, k):                                             # 그 무늬의 기록 (시작과 사슬) 가운데 가장 낮은 에너지 — 도구의 pool 을 안 쓰고
        return min(e for n, v in r.uma.items() if n.startswith(c + '/') and n.split('/')[1][0] in ('xy', 'XY')[k - 1] for e in [v['E']] + [q['E'] for q in v.get('q', [])])
    J = {j: job_def(r, inp, j) for j in mix_jobs()}
    t('섞은 셀: 그 무늬에서 UMA 로 가장 낮은 배치에서 출발한다 · S 와 Cl 이 두 쌍 바뀌어 있다 · 셀과 k 격자는 그대로고 이온만 이완한다',
      all(abs(r.struct(D['src'])['E'] - lowest(j.split('/')[0], int(j[-1]))) < 1e-9 and D['sym'] == with_symbols(inp, j.split('/')[0], 0, int(j[-1])) != with_symbols(inp, j.split('/')[0], 0) and D['cell'] == inp['cells']['cell'] and D['k'] == K_MAIN and D['relax'] for j, D in J.items())
      and all(sum(a != b for a, b in zip(D['sym'], with_symbols(inp, j.split('/')[0], 0))) == 4 for j, D in J.items()))

    def cut(cost, gone=('Zn_Li/u2',), allow=()):
        return Run(r.uma, {k: v for k, v in r.dft.items() if k not in gone}, dict(X, allow=X['allow'] + list(allow)), cost, r.cells)
    a = [next_step(cut(c)) for c in (dict(D=5.89), dict(D=5.91), dict(A=49.95), dict(A=40.0, B=104.0, D=5.0, C=0.95))]
    t('섞은 셀: 상한 6 시간은 따로 센다 (대조의 상한에는 안 걸리고 모두 합친 상한에는 걸린다)', [x[0] for x in a] == ['DFT', 'STOP', 'DFT', 'STOP'] and a[0][1] == 'Zn_Li/u2' and a[1][1][0][0] == 'cap_mix' and a[3][1][0][0] == 'cap_all' and {x[2] for x in a} == {'D'})
    t('섞은 셀: 남은 시간', [left_s(cut(dict(D=5.0))), left_s(cut(dict(D=5.0, A=44.0, B=100.5))), left_s(cut(dict(D=5.99), allow=['cap_mix']))] == [3240, 1440, round((150 - 5.99 - 0.1) * 3600)])
    t('섞은 셀의 시간은 D 에 단다', [stage_of(x) for x in ('Ge_P/u1', 'Ge_P/x1', 'Ge_P', 'host/x0', 'LiCl/p0', 'Al_P/u1')] == ['D', 'A', 'A', 'G', 'G', 'D'])
    s = status_of(cut(dict(G=4.0, A=16.0, D=0.5), gone=()))
    t('섞은 셀: 화면에 센 것과 따로 센 시간이 나온다', '섞은 셀 0.5 / 6' in s and '20.5 / 150' in s and '20.0 / 50' in s and re.search(r'^Ge_P .* 2$', s, re.M) and re.search(r'^host .* ·$', s, re.M) and '지금 단계: 섞은 셀' in s and '섞은 셀 0.0 / 6' not in status_of(b[0]))

    o = read_out(r, inp)['mix']
    t('섞은 셀: 두 자리의 차가 바뀌는 양 · 셀마다의 몫 · 갈래', np.allclose(o['Ge']['dD_dft'], [1.20, 1.10]) and np.allclose(o['Zn']['dD_dft'], [-0.03, 0.01]) and np.allclose(o['Ge']['by_cell']['Ge_Li'], [-1.25, -1.15]) and [o[m]['kind'] for m in ('Ge', 'Zn')] == ['big', 'small']
      and '1.20 eV 바뀐다 (DFT)' in o['Ge']['text'] and '정하지 못한다' in o['Ge']['text'] and 'again' not in o['Ge'] and 'again' in o['Zn'])
    D0 = metal(r, 'Ge')['at'][823]['D_star']
    t('섞은 셀: 섞은 무늬에서 읽었다면의 값을 따로 적는다', np.allclose(o['Ge']['D_star_mixed'][823], [[x + 1.20 for x in D0], [x + 1.10 for x in D0]]))
    q = _simulate(_World(inp, base, swap={'Ge_Li': (-1.2, -1.1)}), X)[0]
    a, z = read_out(q, inp), metal(_simulate(_World(inp, base), rules)[0], 'Ge')
    t('섞은 셀: UMA 로는 크고 DFT 로는 작으면 폭을 DFT 값으로 다시 세어 판정한다 · 처음 판독은 그대로 둔다', a['metals']['Ge']['line'] is None and a['metals']['Ge']['W'] > 1 and a['mix']['Ge']['kind'] == 'small' and a['mix']['Ge']['line'] == z['line'] != 3
      and abs(a['mix']['Ge']['W'] - z['W']) < 1e-9 and LINE_KO[z['line']] in a['mix']['Ge']['again'] and np.allclose(a['mix']['Ge']['dD_uma'], [1.2, 1.1]))

    def put(**k):                                                 # 섞은 셀의 기록 하나씩만 고쳐 읽는다 (Ge 의 P 자리 · 두 무늬)
        d = dict(r.dft)
        for j in mix_jobs()[:4]:
            d[j] = dict(d[j], E=r.final(j.split('/')[0])['E'])
        for j, v in k.items():
            n = f'Ge_{j[:-1]}/u{j[-1]}'
            d[n] = dict(d[n], **v)
        return mix_out(Run(r.uma, d, r.rules, None, r.cells))['Ge']
    E = r.final('Ge_P')['E']
    t('섞은 셀: 두 무늬 가운데 크게 바뀐 쪽의 크기로 갈린다 · 선에 놓인 값은 사이로 친다', [put(P1=dict(E=E + a), P2=dict(E=E + b))['kind'] for a, b in ((0.51, 0), (0, -0.51), (0.50, 0.2), (0.11, 0), (0, -0.10), (0.09, -0.09), (0, 0))] == ['big', 'big', 'between', 'between', 'between', 'small', 'small'])
    a = put(P1=dict(P=1.5))
    V = r.dft['Ge_P/u1']['V']
    t('섞은 셀: 압력의 몫을 처음 셀과 똑같이 뺀다', abs(a['dD_dft'][0] + 1.5 ** 2 * V / 160.21766 / 2 * (1 / 21.7 + 1 / 32.5) / 2) < 1e-6 and a['dD_dft'][1] == 0)
    far = np.array(r.dft['Ge_Li/u2']['pos'])
    far[r.dft['Ge_Li/u2']['sym'].index('Ge')] = np.asarray(inp['cells']['frame_pos'])[0]
    a, c = put(P1=dict(P=2.1)), put(Li2=dict(pos=far.tolist()))
    t('섞은 셀: 압력이 2 GPa 를 넘거나 금속이 자리를 떠난 셀이 있으면 그 금속은 읽지 않는다', a['kind'] is None and 'Ge_P/u1: 압력이 +2.1 GPa' in a['text'] and c['kind'] is None and 'Ge_Li/u2: 금속이 넣은 자리를 떠났다' in c['text'] and 'again' not in a)
    t('섞은 셀: 여덟이 다 있을 때만 읽는다 · 표지가 없어도 안 읽는다', mix_out(cut({})) == {} and mix_out(Run(r.uma, r.dft, rules, None, r.cells)) == {})
    x = s_around(dict(sym=['S', 'Ge', 'Cl', 'Li', 'S'], pos=[[9.9, 0, 0], [0.1, 0, 0], [0.1, 2.5, 0], [1, 0, 0], [0.1, 0, 3.0]]), np.eye(3) * 10)
    t('금속 둘레의 S 와 Cl 을 센다 (셀을 건너서도 · 2.8 Å 까지)', x == [('S', 0.2), ('Cl', 2.5)])


def _test_disk(t, stops, h, inp):
    """폴더에 쓰고 읽는 길 — init · prep · done · export · read, 끊김과 어긋남 · 원장."""
    global PP, TOUCH, recheck, unpack
    keep, base, touch = PP, _BASE, TOUCH
    try:
        with tempfile.TemporaryDirectory() as tmp:
            I, R, up = (os.path.join(tmp, x) for x in ('inp', 'run', 'pp'))
            os.makedirs(I)
            os.makedirs(up)
            for k in ('cells', 'starts'):
                write_json(os.path.join(I, k + '.json'), inp[k])
            write_json(os.path.join(I, 'door.json'), dict(sym=['Li'], pos=[[0, 0, 0]], cell=(np.eye(3) * 10).tolist(), E=0.0))
            write_json(os.path.join(I, 'rules.json'), dict(inp['rules'], decision=RULE, card=CARD, card_sha256=CARD_SHA))
            write_sums(I)
            PP = {}
            for e, (f, _) in keep.items():
                p = os.path.join(up, f)
                open(p, 'w').write(f'<PP_HEADER element="{e}" z_valence="{dict(Li=3, S=6, Cl=7, P=5)[e]}.00"/>')
                PP[e] = (f, sha_file(p))
            tar = os.path.join(tmp, 'x.tar.gz')
            z = {'Zn': 20, 'Al': 3, 'Ga': 19, 'In': 13, 'Y': 11, 'La': 11, 'Ge': 14}
            _fake_tar(tar, z)
            stops('init: 금속 PP 묶음의 지문이 다르면 멈춘다', lambda: init(I, R, up, tar), '지문')
            bad = os.path.join(tmp, 'odd.tar.gz')
            _fake_tar(bad, dict(z, Al=4))
            stops('init: 전자 수가 홀수면 멈춘다', lambda: init(I, R, up, bad, sha_file(bad)), '홀수')
            shutil.rmtree(R + '.making', ignore_errors=True)
            t('init: 실행 폴더를 만든다 (PP 열하나)', init(I, R, up, tar, sha_file(tar)) == '새 폴더를 만들었다' and len(read_json(os.path.join(R, 'run.json'))['pp']) == 11)
            t('init: 다시 불러도 이어서 한다', '이어서' in init(I, R, up, tar, sha_file(tar)))
            I2 = os.path.join(tmp, 'inp2')
            shutil.copytree(I, I2)
            open(os.path.join(I2, 'extra.txt'), 'w').close()
            stops('지문 목록에 없는 파일이 섞이면 멈춘다', lambda: check_sums(I2), '남음')
            os.remove(os.path.join(I2, 'extra.txt'))
            write_json(os.path.join(I2, 'rules.json'), dict(read_json(os.path.join(I, 'rules.json')), allow=['gauge', 'x']))
            write_sums(I2)
            init(I2, R, up, tar, sha_file(tar))
            t('init: allow 를 더한 규칙은 받아들인다', load_inp(os.path.join(R, 'inp'))['rules']['allow'] == ['gauge', 'x'])
            write_json(os.path.join(I2, 'rules.json'), dict(read_json(os.path.join(I, 'rules.json')), hop_moves=9))
            write_sums(I2)
            stops('init: 읽는 규칙을 도중에 바꾸지 못한다', lambda: init(I2, R, up, tar, sha_file(tar)), '규칙')
            I = os.path.join(R, 'inp')
            pp = read_json(os.path.join(R, 'run.json'))['pp']
            w = _World(inp, base)

            def pw(job, run=None, **k):
                d = dft_dir(R, job)
                x = open(os.path.join(d, 'x.in')).read()
                run = run or load_run(R)[0]
                e, p = w.dft_E(run, job)
                D = job_def(run, inp, job)
                open(os.path.join(d, 'x.out'), 'w').write(_fake_pw(x, e, p, [pp[a]['md5'] for a in dict.fromkeys(D['sym'])], **k))

            def seen(d):                                                 # pw.x 처럼 — 입력이 놓인 자리에서 그 길로 PP 를 열어 본다
                x = open(os.path.join(d, 'x.in'), encoding='utf-8').read()
                q = os.path.join(d, re.search(r"^  pseudo_dir = '(.+)'$", x, re.M).group(1))
                return {e: os.path.isfile(os.path.join(q, f)) and sha_file(os.path.join(q, f)) == pp[e]['sha256'] for e, f in re.findall(r'^  ([A-Z][a-z]?) [\d.]+ (\S+)$', x, re.M)}

            # ---- 이완 하나로 끊김과 어긋남을 본다 (LiCl 다음의 UMA 를 채워 넣고)
            n_cut, tried = 0, False
            for step in range(400):
                run = load_run(R)[0]
                kind, what, st = next_step(run)
                if st not in 'GA' or kind not in ('UMA', 'DFT'):
                    break
                if kind == 'UMA':
                    with open(os.path.join(R, 'uma.jsonl'), 'a', encoding='utf-8') as fh:
                        for x in what:
                            run.uma[x] = w.uma(run, x)
                            fh.write(json.dumps(run.uma[x], ensure_ascii=False) + '\n')
                    continue
                d = prep(R, what)
                if what == 'LiCl/p0':
                    a = probe(R)
                    t('prep · probe: 입력이 놓인 자리에서 PP 파일이 열린다 (본 잡과 시작 전 확인이 같은 길로)', seen(d) == seen(a) == {'Li': True, 'Cl': True} and os.path.relpath(R, a) == os.path.relpath(R, d))
                    for name, k, word in (('GPU 가 아니다', dict(cpu=1), 'GPU'), ('판이 다르다', dict(version='7.3'), '판'), ('컷오프가 다르다', dict(ecut=60.0), '컷오프'), ('PP 가 다르다', dict(pp=1), 'PP'),
                                          ('k 점 수가 다르다', dict(dk=1), 'k 점'), ('좌표가 다르다', dict(shift=1), '좌표'), ('부분 점유', dict(ts=-0.002), '부분 점유')):
                        pw(what, **k)
                        stops('done: ' + name, lambda: done(R, what), word)
                    pw(what)
                    out = os.path.join(d, 'x.out')
                    full, cut = open(out).read(), []
                    for word in ('Forces acting on atoms', 'total   stress', 'JOB DONE'):
                        open(out, 'w').write(full[:full.index(word)])
                        cut.append(done(R, what))
                    t('done: 에너지까지 나왔어도 힘 · 응력 · 끝 표시가 없는 단일점은 받지 않는다', all('끊겼다' in x for x in cut) and what not in load_run(R)[0].dft)
                    pw(what, stop=1)
                    t('done: 끊긴 단일점은 처음부터 다시', '이어서' in done(R, what) and prep(R, what) == d and os.path.exists(os.path.join(d, 'x.out.1')) and not os.path.exists(os.path.join(d, 'x.out')))
                    beta = lambda: re.search(r'mixing_beta = ([\d.]+)', open(os.path.join(d, 'x.in')).read()).group(1)
                    pw(what, noconv=1)
                    a = done(R, what)
                    prep(R, what)
                    t('SCF 가 수렴하지 않으면 섞는 비율만 낮춰 한 번 더 한다', '수렴하지 않았다 — 이어서' in a and beta() == '0.1')
                    pw(what, noconv=1)
                    stops('그래도 수렴하지 않으면 멈춘다', lambda: done(R, what), '섞는 비율을 낮춰도')
                    stops('… 다시 시작해도 같은 자리에서 멈춘다', lambda: prep(R, what), '섞는 비율을 낮춰도')
                    def again(*al):                                    # 새 입력 폴더 (allow 만 다르다) 로 이어 하기
                        I4 = os.path.join(tmp, 'inp4')
                        shutil.rmtree(I4, ignore_errors=True)
                        shutil.copytree(os.path.join(R, 'inp'), I4)
                        write_json(os.path.join(I4, 'rules.json'), dict(read_json(os.path.join(I4, 'rules.json')), allow=['gauge', *al]))
                        write_sums(I4)
                        return init(I4, R, up, tar, sha_file(tar))
                    again('redo:' + what)
                    prep(R, what)
                    t('redo: 멈춘 잡의 출력을 옆으로 치우고 처음부터 다시 한다', os.path.isfile(os.path.join(R, 'dft_old', 'LiCl__p0', '1', 'x.out')) and not os.path.exists(os.path.join(d, 'x.out.1')) and beta() == '0.3')
                    for i in range(3):
                        pw(what, error=1)
                        if i < 2:
                            a = done(R, what)
                            prep(R, what)
                    stops('SCF 하나도 못 끝내고 세 번 이어서 끊기면 멈춘다', lambda: done(R, what), '3 번 이어서 끊겼다')
                    t('… 그 앞의 둘은 다시 했다', 'QE 오류 cdiaghg — 이어서' in a)
                    again('redo:' + what)
                    t('redo: 같은 부호는 한 번만 듣는다 (이미 치운 뒤에 온 출력은 그대로)', os.path.isdir(d) and not os.path.exists(os.path.join(R, 'dft_old', 'LiCl__p0', '2')))
                    again()
                    again('redo:' + what)
                    t('redo: 부호를 지웠다가 다시 적으면 한 번 더', os.path.isfile(os.path.join(R, 'dft_old', 'LiCl__p0', '2', 'x.out')) and not os.path.isdir(d))
                    prep(R, what)
                if what == 'LiCl/p1':
                    again()
                    stops('redo: 끝난 잡은 다시 하지 않는다', lambda: again('redo:LiCl/p0'), '이미 끝난')
                    J = read_json(os.path.join(R, 'run.json'))
                    me = J['tools'][0]['sha256']
                    write_json(os.path.join(R, 'run.json'), dict(J, tools=[dict(J['tools'][0], sha256='f' * 64)]))
                    stops('init: 다른 판의 도구로 돌던 폴더는 그냥 잇지 않는다', again, '다른 판의 도구')
                    again('tool:' + me[:8])
                    t('init: 정한 뒤에는 잇고, 어디부터 새 판인지 적는다', [(x['sha256'][:8], x['dft']) for x in read_json(os.path.join(R, 'run.json'))['tools']] == [('f' * 8, 0), (me[:8], 1)])
                    again()
                if what == 'Li7/x0':
                    tried = True
                    pw(what, move=0.3, stop=2)
                    a = done(R, what)
                    prep(R, what)
                    p1, p2 = (np.asarray(read_in(open(os.path.join(d, f)).read())[1]) for f in ('x.in.1', 'x.in'))
                    t('이완이 끊기면 마지막 구조에서 잇는다', '이어서' in a and abs((p2 - p1)[:, 1] - 0.3).max() < 1e-6)
                    x = open(os.path.join(d, 'x.in')).read()
                    open(os.path.join(d, 'x.in'), 'w').write(x.replace('mixing_beta = 0.3', 'mixing_beta = 0.2'))
                    pw(what, move=0.1)
                    stops('입력이 고쳐졌으면 멈춘다', lambda: done(R, what), '다시 만든 입력')
                    os.remove(os.path.join(d, 'x.out'))
                    prep(R, what)
                    keep_d = d + '.keep'
                    shutil.copytree(d, keep_d)

                    run = load_run(R)[0]

                    def turn(n, **k):                                  # 같은 꼴로 n 번 끊긴다 → (n 번째의 답, 그다음의 답)
                        shutil.rmtree(d)
                        shutil.copytree(keep_d, d)
                        for i in range(n):
                            pw(what, run, **k)
                            a = run_job(R, inp, run, what)
                            if a[0] == 'more':
                                write_next(R, inp, run, what, a[3])
                        pw(what, run, **k)
                        return a[:2], run_job(R, inp, run, what)[:2]
                    y = lambda f: np.asarray(read_in(open(os.path.join(d, f)).read())[1])[0, 1]
                    a = turn(1, move=0.3, stop=2, late=1)
                    t('이완이 오류로 끊겨도 거기까지 간 구조에서 잇는다', a[0] == ('more', 'QE 오류 cdiaghg') == a[1] and abs(y('x.in') - y('x.in.2') - 0.3) < 1e-6)
                    a = turn(8, move=0.01, stop=1)                      # 앞서 끊긴 하나까지 아홉
                    t('SCF 를 하나라도 끝낸 뒤 끊긴 것은 열 번까지 잇는다', a[0][0] == 'more' and a[1][0] == 'stop' and '10 번 끊겼다' in a[1][1])
                    a = turn(3, move=0.01, stop=2, end='exhaust')
                    t('걸음 상한 · BFGS 멈춤은 네 번까지', a[0] == ('more', '걸음 상한') and '4 번 이어서 해도 안 끝난다' in a[1][1] and '4 번 이어서' in turn(3, move=0.01, stop=2, end='bfgs')[1][1])
                    a = turn(7, move=0.01, stop=2, end='time', wall='6h 0m')
                    t('시간은 48 시간까지 · 짧게 멈춘 것은 세지 않는다', a[0][0] == 'more' and '48 시간 쓰고도' in a[1][1] and turn(11, move=0.01, stop=2, end='time', wall='2m30.00s')[1][0] == 'more')
                    shutil.rmtree(d)
                    os.replace(keep_d, d)
                    stops('다른 잡을 먼저 돌리지 못한다', lambda: prep(R, 'host/x0'), '지금 돌 잡은')
                pw(what, move=0.05 if '/x' in what else 0.0)
                done(R, what)
            run, _ = load_run(R)
            t('폴더로 A 단계까지 (이완 · 단일점 · 시간)', tried and {'Zn_P/x0', 'Ge_Li/x1', 'Zn_Li/kd'} <= set(run.dft) and (kind, st) == ('STOP', 'A') and [x[0] for x in what] == ['pair'])
            t('시간을 단계마다 적는다 · 잡마다 한 줄', set(run.cost) == {'G', 'A'} and Counter(x['what'] for x in jsonl(os.path.join(R, 'cost.jsonl')))['Zn_P/x0'] == 1)
            o = os.path.join(tmp, 'up')
            n = export(R, o)
            t('export: 기록과 같은 수', n == (len(run.uma), len(run.dft)) and '실행' not in status(R) and 'eV' not in status(R))
            r = read_raw(I, o)
            t('read: 올린 묶음에서 다시 읽은 값이 실행 폴더에서 셈한 값과 같다', set(r['metals']) == {'Zn', 'Ge'} and all(abs(r['metals'][m]['at'][T]['D_star'][k] - _expect(run, inp, base, m, T, k=k)) < 2e-5 for m in ('Zn', 'Ge') for T in (723, 823) for k in (0, 1)) and r['controls'] == [])
            t('read: 줄과 말', r['metals']['Zn']['line'] == 2 and r['metals']['Zn']['text'].startswith(say(2, False) + '. Li 배치의 몫이') and r['metals']['Ge']['line'] == 4 and r['metals']['Zn']['structures']['Zn_P']['left'] is False)
            json.dumps(plain(r))
            R1 = os.path.join(tmp, 'odd')
            unpack(o, I, R1)
            u = open(os.path.join(R1, 'uma.jsonl'), encoding='utf-8').read()
            add_line(os.path.join(R1, 'uma.jsonl'), dict(run.uma['Zn_P/r02'], task='Zn_P/r24'))
            stops('read: 규칙이 부르지 않은 찾기가 섞이면 걸린다 (한 자리만 더 찾은 것)', lambda: recheck(R1), '부르지 않은')

            def odd(name, **k):                                    # 기록 하나의 칸만 고친다
                L = [json.loads(x) for x in u.split('\n') if x]
                open(os.path.join(R1, 'uma.jsonl'), 'w', encoding='utf-8').write(''.join(json.dumps(dict(x, **k) if x['task'] == name else x, ensure_ascii=False) + '\n' for x in L))
                return lambda: recheck(R1)
            stops('read: 사슬이 다른 구조에서 출발했으면 걸린다', odd('Zn_P/h114', src=run.uma['Zn_P/h113']['src']), '정한 구조에서 출발하지')
            stops('read: 진동을 낸 구조가 정한 셋이 아니면 걸린다', odd('Zn_P/v1', src=run.uma['Zn_P/v0']['src']), '가장 낮은 셋이 아니다')
            stops('read: 원자 수가 다르면 걸린다', odd('Zn_P/r02', n=33), '원자 수')
            f0 = run.uma['host/z0']['freq_THz']
            for lab, k in (('모드 하나가 빠지면', dict(freq_THz=[f0[0], f0[1][1:]] + f0[2:])), ('파수 점 하나가 빠지면', dict(freq_THz=f0[:-1])), ('Γ 에 병진 셋이 남아 있으면', dict(freq_THz=[[0.0] * 3 + f0[0]] + f0[1:])), ('늘린 배수가 다르면', dict(reps=[1, 1, 1]))):
                stops(f'read: 진동 기록에서 {lab} 걸린다', odd('host/z0', **k), '모드의 수가 맞지 않는다')
            stops('read: 진동수가 낮은 차례가 아니면 걸린다', odd('host/z0', freq_THz=[f0[0][:-1] + [0.1]] + f0[1:]), '낮은 차례가 아니')
            for lab, k in (('옮긴 횟수가 다르면', dict(moves=1)), ('그 단의 온도가 아니면', dict(T=300.0)), ('지나온 길이 짧으면', dict(trace=run.uma['Zn_P/h100']['trace'][:-1]))):
                stops(f'read: 사다리 기록에서 {lab} 걸린다', odd('Zn_P/h100', **k), '길이가 맞지 않는다')
            stops('read: 부피를 맞춘 진동이 다른 구조의 것이면 걸린다', odd('Zn_P/z0', src='Zn_P/v1'), '그 구조의 진동이 아니다')
            stops('기록에 수가 아닌 값이 있으면 걸린다 (진동수)', odd('host/z0', freq_THz=[[float('nan')] + x[1:] for x in run.uma['host/z0']['freq_THz']]), '수가 아닌 값 (NaN)')
            open(os.path.join(R1, 'uma.jsonl'), 'w', encoding='utf-8').write(u)
            t('다시 밟기: 끝까지 간 기록에는 남는 것이 없다', replay(run) == [])
            add_line(os.path.join(R1, 'cost.jsonl'), dict(stage='G', what='x', s=6e5))
            open(os.path.join(R1, 'cost.jsonl'), 'a', encoding='utf-8').write('{"stage": "G", "what": "x", "s": Infinity}\n')
            stops('쓴 시간에 수가 아닌 값이 있어도 걸린다 (상한이 조용히 풀리지 않는다)', lambda: load_run(R1), '수가 아닌 값 (Infinity)')
            c = open(os.path.join(R1, 'cost.jsonl'), encoding='utf-8').read()
            open(os.path.join(R1, 'cost.jsonl'), 'w', encoding='utf-8').write(c[:c.rindex('{"stage"')])
            try:
                add_line(os.path.join(R1, 'cost.jsonl'), dict(stage='G', what='y', s=float('nan')))
                x = False
            except ValueError:
                x = 'y' not in {v['what'] for v in jsonl(os.path.join(R1, 'cost.jsonl'))}
            t('수가 아닌 값은 적지도 않는다', x)
            t('화면: 대조가 끝나 멈춘 것이 나온다', '멈춤 — ' in status(R1) and '확인받은 뒤에 다음 금속으로' in status(R1))
            i1 = os.path.join(R1, 'inp')
            write_json(os.path.join(i1, 'rules.json'), dict(read_json(os.path.join(i1, 'rules.json')), allow=['gauge', 'pair']))
            write_sums(i1)
            t('화면: 멈춘 까닭이 나온다', '멈춤 — ' in status(R1) and '상한 150 에 닿았다' in status(R1))
            real, sep = os.path.relpath, os.sep
            try:
                os.path.relpath, os.sep = lambda *a: real(*a).replace('/', '\\'), '\\'
                x = check_sums(o)
            except Stop:
                x = None
            finally:
                os.path.relpath, os.sep = real, sep
            t('경로를 거꾸로 적는 운영체제에서도 목록이 맞는다', bool(x) and x == check_sums(o))
            stops('read: 다른 규칙의 묶음', lambda: read_raw(I2, o), '저장소의 규칙과')
            f = os.path.join(o, 'dft', 'Zn_P__x0', 'x.out.gz')
            x = gzip.open(f, 'rt').read()
            e = re.findall(r'^!    total energy              = +([-\d.]+) Ry', x, re.M)[-1]
            with gzip.open(f, 'wt') as fh:
                fh.write(x.replace(e, f'{float(e) - 0.1:.8f}'))
            stops('read: 출력만 바뀌면 지문에서 걸린다', lambda: read_raw(I, o), '지문')
            write_sums(o)
            stops('read: 지문까지 고쳐도 기록과 달라서 걸린다', lambda: read_raw(I, o), '기록이 다르다')
            p = os.path.join(R, 'uma.jsonl')
            open(p, 'a').write('{"task": "Ga_P/r0')
            a = len(load_run(R)[0].uma)
            add_line(p, dict(run.uma['Zn_P/r00'], task='Ga_P/r00'))
            t('끊겨서 반만 쓰인 줄은 버리고 잇는다', a == len(run.uma) and len(load_run(R)[0].uma) == a + 1)

            # ---- UMA 과제를 도는 길 (작은 퍼텐셜 · 문 앞 확인 · STOP)
            R2 = os.path.join(tmp, 'run2')
            short = os.path.join(tmp, 'inp3')
            shutil.copytree(os.path.join(tmp, 'inp'), short)
            write_json(os.path.join(short, 'rules.json'), dict(read_json(os.path.join(short, 'rules.json')), gens=2, hop_moves=2))
            write_sums(short)
            init(short, R2, up, tar, sha_file(tar))
            put = lambda D: [add_line(os.path.join(D, 'dft.jsonl'), w.dft(Run({}, {}, inp['rules']), j)) for j in [f'LiCl/p{i}' for i in range(7)] + ['Li2S/p0']]
            put(R2)
            pot = _toy_pot('cos', base=[h.cell[0, 0]] + [v for c in CRYST for v in np.linalg.norm(crystal(inp, load_run(R2)[0], c)['cell'], axis=1)])
            TOUCH = -1.0                                          # 작은 퍼텐셜은 한 우물에 둘을 넣는다
            open(os.path.join(R2, 'STOP'), 'w').close()
            t('STOP 파일이 있으면 과제 앞에서 멈춘다', cmd_uma(R2, lambda: pot, log=lambda *x: None) == '멈춤' and not os.path.exists(os.path.join(R2, 'uma.jsonl')))
            os.remove(os.path.join(R2, 'STOP'))
            k = cmd_uma(R2, lambda: pot, log=lambda *x: None)
            r2 = load_run(R2)[0]
            t('UMA 를 이어서 돌면 다음은 DFT', k == 'DFT' and {'Li7/v0', 'host/v0', 'beta/v0', 'Li2S/v0', 'LiCl/v0'} <= set(r2.uma) and 'Zn_P/r00' not in r2.uma and r2.cost['G'] > 0)

            class _Off(type(pot)):
                def calculate(self, *a, **k):
                    super().calculate(*a, **k)
                    self.results['energy'] += 0.01
            R3 = os.path.join(tmp, 'run3')
            init(os.path.join(tmp, 'inp'), R3, up, tar, sha_file(tar))
            put(R3)
            stops('문 앞 확인: 0.01 eV 다르면 시작하지 않는다', lambda: cmd_uma(R3, lambda: _Off(), log=lambda *x: None), '문 앞')
            open(os.path.join(R3, 'inp', 'cells.json'), 'a').write(' ')
            stops('실행 폴더의 입력이 바뀌면 멈춘다', lambda: load_run(R3), '지문')
    finally:
        PP, TOUCH = keep, touch
    ok, why = ledger_ok()
    t(f'원장: {why}', ok)
    with tempfile.TemporaryDirectory() as tmp:
        for f in ('db/governance/decisions.json', CARD):
            os.makedirs(os.path.join(tmp, os.path.dirname(f)), exist_ok=True)
        d = read_json(os.path.join(REPO, 'db/governance/decisions.json'))
        e = next(x for x in d['decisions'] if x['id'] == RULE)
        good = dict(inp['rules'], allow=[])
        m, m2 = machine(good), machine2()
        t('원장의 개정 2 의 수가 도구와 같다', next((x.get('machine') for x in d['decisions'] if x['id'] == AMEND2), None) == m2)
        m3, m4 = machine3(), machine4()
        t('원장의 개정 4 의 수가 도구와 같다', next((x.get('machine') for x in d['decisions'] if x['id'] == AMEND4), None) == m4)
        t('원장의 개정 3 의 수가 도구와 같다', next((x.get('machine') for x in d['decisions'] if x['id'] == AMEND3), None) == m3)

        def led(start=False, amend=None, second={}, third={}, fourth=None, mixed=False, **k):
            c = open(os.path.join(REPO, CARD), encoding='utf-8').read() + k.pop('card', '')
            open(os.path.join(tmp, CARD), 'w', encoding='utf-8').write(c)
            am = [] if amend is None else [dict(dict(id=AMEND, status='active', decision_state='active', machine=m), **amend)]
            am += [] if second is None else [dict(dict(id=AMEND2, status='active', decision_state='active', machine=m2), **second)]
            am += [] if third is None else [dict(dict(id=AMEND3, status='active', decision_state='active', machine=m3), **third)]
            am += [] if fourth is None else [dict(dict(id=AMEND4, status='active', decision_state='active', machine=m4), **fourth)]
            write_json(os.path.join(tmp, 'db/governance/decisions.json'), dict(decisions=[dict(e, **k)] + am))
            return ledger_ok(tmp, dict(good, allow=[MIX] * mixed) if start else None)[0]
        t('원장: 비준 전 · 카드가 바뀜 · 상한이 다름이면 만들지 않는다', led() and not led(status='proposed') and not led(card=' ') and not led(machine=dict(cap_gpu_h=200, cap_gpu_h_controls=50, on_exceed='stop_and_ask')))
        t('원장: 개정 1 이 없거나 · 비준 전이거나 · 수가 다르면 시작하지 않는다 (만들기는 된다)', led(True, {}) and not led(True) and not led(True, dict(status='proposed')) and not led(True, dict(decision_state='proposed'))
          and all(not led(True, dict(machine=dict(m, **{k: 9}))) for k in m) and led())
        t('원장: 개정 2 가 없거나 · 비준 전이거나 · 수가 다르면 시작하지 않는다 (만들기는 된다)', not led(True, {}, None) and not led(True, {}, dict(status='proposed')) and not led(True, {}, dict(decision_state='proposed'))
          and all(not led(True, {}, dict(machine=dict(m2, **{k: 9}))) for k in m2) and led(False, None, None))
        t('원장: 개정 3 이 없거나 · 비준 전이거나 · 수가 다르면 시작하지 않는다 (만들기는 된다)', led(True, {}) and not led(True, {}, {}, None) and not led(True, {}, {}, dict(status='proposed')) and not led(True, {}, {}, dict(decision_state='proposed'))
          and all(not led(True, {}, {}, dict(machine=dict(m3, **{k: 9}))) for k in m3) and led(False, None, None, None))
        t('원장: 섞은 셀로 가는 판은 개정 4 가 비준되고 수가 같아야 시작한다 · 다른 판은 그것 없이도 된다', led(True, {}, {}, {}, {}, True) and not led(True, {}, {}, {}, None, True) and not led(True, {}, {}, {}, dict(status='proposed'), True) and not led(True, {}, {}, {}, dict(decision_state='proposed'), True)
          and all(not led(True, {}, {}, {}, dict(machine=dict(m4, **{k: 9})), True) for k in m4) and led(True, {}, {}, {}, None))
        r3 = _simulate(_World(inp, dict(_BASE), bad={'host/z0': 'imag_out'}), good)[0]
        keep = recheck, unpack
        try:
            recheck, unpack = (lambda R: (r3, dict(inp, rules=good))), (lambda *a: None)
            led(True, {}, {}, None)
            stops('read: 셀 밖의 허수 때문에 멈췄던 기록은 개정 3 이 있어야 읽는다', lambda: read_raw('x', 'y', tmp), '개정 3 이 있어야 읽는다')
            led(True, {})
            t('read: 개정 3 이 있으면 읽고, 어느 기록이었는지 적는다', read_raw('x', 'y', tmp)['imag_outside_the_cell'] == ['host/z0'])
            r3.uma['host/z0']['state'] = 'ok'
            led(True, {}, {}, None)
            t('read: 그런 기록이 없으면 앞 판의 결정으로도 읽는다', read_raw('x', 'y', tmp)['imag_outside_the_cell'] == [])
        finally:
            recheck, unpack = keep
        stops('make: 모르는 규칙이 섞이면 만들지 않는다', lambda: make(os.path.join(tmp, 'x'), dict(good, hops=2)), '규칙의 이름')


if __name__ == '__main__':
    sys.exit(main())
