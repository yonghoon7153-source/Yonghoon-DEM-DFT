#!/usr/bin/env python3
"""li2s_orbits.py — 반형석 Li₂S 도핑 셀의 결함 배치: 대칭 궤도 정규형 · Burnside 검산 · 첫 · 둘째 껍질 문법 · 먼 자리 · 홉 규칙.

왜 (2026-12-08 · 트랙 Li₂S 양극 도핑 · 1저자 = 재민 · 계산 쪽 결정 = 사용자)
  카드 db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json (active · 개정 2 그대로 비준) 의
  §11 '열거' · §2 E2 · E3 를 그대로 옮긴다. 모든 기록의 열쇠 = 궤도 ID 다 — 카드 *'규칙은 거리가 아니라 궤도 ID 에 건다'*
  (Cu–I 7.41 Å 가 대칭이 다른 두 궤도 S13 · S17 로 갈리고, 먼 자리도 7.411 Å 한 곳 대 6.987 Å 한 곳으로 갈린다 · FE 대조표).

사다리 (CLAUDE.md 코드 규율)
  tools/ 에 여러 결함 묶음의 궤도 열거기는 없다 (2026-12-08 rg: Burnside · 정규형 0 건). 가까운 것은
  tools/sei/build_neb_inputs.li_orbits · orbit_map (spglib 로 Li 한 자리의 Wyckoff 만 · 묶음 · 정규형 · 공공 규칙 없음) —
  넓히면 그 도구의 금속/절연체 · 해시 경로와 얽혀서 새 파일로 둔다. numpy 만 쓴다 (ASE 는 원자 만들기에서만 늦게 부른다).

좌표 규약 — FE 증거 스크립트 (kb/reviews/claude_FE_evidence_2026_12_08/fe_geometry_repro.py) 와 같은 짜임이다
  (그래야 S 번호 · 대표 S13 · S17 이 맞는다 · 그 스크립트를 부르지는 않는다 — 시험 기준값은 그 출력 파일에서 읽는다).
  · 정수 좌표 (a/4 단위) · 프리미티브 fcc 행벡터 P = [[0,2,2],[2,0,2],[2,2,0]] · 슈퍼셀 L = n·P (n = 3 → Li₅₄S₂₇ · n = 4 → G4 탐침)
  · S (4a) = i·P₀ + j·P₁ + k·P₂ (i, j, k 순 · 0 … n−1) · Li (8c) = S + (1,1,1) 다음 S − (1,1,1) · 4b = S + (2,2,2)
  · 도펀트 자리 = 8c → Li[0] (1,1,1) · 4b → 4b[0] (2,2,2) · 4a → S[0] (0,0,0) · Cu/I = Cu 8c Li[0] + I 4a (어느 S 든)
  · 대칭 = 그 자리를 고정하는 연산 — 48 부호 순열을 S · Li 두 부격자에 다 대 보고 고른다 (8c 24 · 4b 48 · 4a 48 · 가정 안 함)
  · 거리는 정수 d² ((a/4)² 단위) 로 비교한다 — max-min 이 정확하다. Å 는 a_conv/4 를 곱해 보고만 한다 (방법마다 격자가 달라도
    이상 격자의 규칙 결과는 같다).

궤도 ID (모든 기록의 열쇠)
  '<묶음>|n<n>|X<4a 번호들>|V<8c 번호들>' — 대칭군 안에서 (정렬한 X, 정렬한 V) 가 사전순 최소인 상 (정규형) 의 번호 ·
  번호는 자리 수에 맞춰 0 을 채운다 (문자열 순 = 정규형 순). 묶음 이름은 원소를 안 쓴다 (같은 궤도를 원소마다 같이 쓴다).

검색 집합 (카드 §2 E2 · §11 열거)
  · 그 묶음의 전체 궤도 수 (Burnside) ≤ N_cap 2,000 → 전수 · 넘으면 결정적 문법 (공공을 도펀트 첫 · 둘째 껍질에만 ·
    8c 18 자리 · 4b 32 자리) · 궤도 수 · 문법 · 잘림을 기록한다. 전수 정규형 셈과 Burnside 가 어긋나면 멈춘다.
  · 실측 (n = 3): 8c+1V 9 · 8c+2V 104 · 8c+3V 1,248 · 8c+4V 문법 149 (전수 13,543) · 4b+3V 676 · 4b+4V 문법 846 (전수 7,471) ·
    4b+5V 문법 4,354 (전수 69,315) · 4a+1V 5 · Cu/I 105 (= FE 증거 셈 · selftest ⑦ 이 그 파일에서 읽어 대조).

규칙 (카드 §2 E2 · E3 원문 그대로 옮김)
  · far_site (E2 v_far(w)): 공공 w 를 옮길 Li 자리 = 남은 결함 (도펀트 · 다른 공공) 까지 최소 거리가 가장 큰 자리 (max-min) →
    동점은 거리 합이 큰 쪽 → 궤도 ID 순 (그다음 자리 번호 — 같은 궤도끼리라 대칭으로 같은 배치) · w 자기 자리도 후보다
    (그 자리가 이미 가장 멀면 '풀어낸 상태 = C*' · is_self 로 기록 · E2 = 0).
  · far_hop (E3 (다)): 풀어낸 상태에서 옮긴 공공을 <100> 로 한 번 — 두 끝점에서 남은 결함까지 최소 거리가 가장 큰 변 ·
    동점 규칙은 E2 와 같다 (두 끝점의 거리 합 → 끝 배치의 궤도 ID → 자리 번호).
  · escape_hops (E3 (나)): C* 의 첫 껍질 공공마다 첫 → 둘째 껍질 <100> 홉만 (8c 둘레 넷째 껍질 a 거리 홉은 뺀다) ·
    C* 를 고정하는 대칭으로 같은 홉은 하나로 (중복 수 기록).
  · first_shell_hops (E3 (가)): 첫 껍질에 <100> 변이 있는 결함 (4a 자리 I_S · X_S · 4b 침입 — 첫 껍질 8 자리 · 변 12) 만 ·
    8c 는 정의 안 됨 (이분 격자 — 첫 껍질 6 자리 사이에 <100> 변 0 · Undefined 를 던진다) · 기록만 (순위에 안 쓴다).

⛔ 이 도구가 못 하는 것
  · 이완 · 에너지 — 이상 격자의 기하만 본다. 이완 뒤 자리 검사 · 값 · 문은 li2s_screen.py 다.
  · 문법은 카드가 정한 두 경우 (8c 18 자리 · 4b 32 자리 · 공공만 있는 묶음) 만 — 4a · Cu/I 묶음이 N_cap 을 넘으면 멈춘다 (카드에 문법 없음).
  · 셀 꼴은 프리미티브 n×n×n 뿐이다 (입방 슈퍼셀 · 다른 꼴은 안 본다).
  · Burnside 와 전수 정규형은 같은 대칭군을 쓴다 — 군을 잘못 고르면 둘이 같이 틀린다. 그래서 시험 기준값은 따로 짠
    FE 증거 셈 (grammar_counts_out.txt · counts_4a_out.txt · repro_out.txt) 이다.
  · Cu/I 의 탈출 홉 (근처 = N₁(Cu) ∪ N₁(I) 에서 어디로) 은 카드가 열어 둔 선택이다 — cu_i_escape 를 주지 않으면 멈춘다.
  · G4 심기 (embed) 는 C* 의 결함이 도펀트 둘째 껍질 밖에도 있으면 카드가 정하지 않았다 — beyond 를 주지 않으면 멈춘다.

  python3 tools/doping/li2s_orbits.py --selftest
  python3 tools/doping/li2s_orbits.py counts            # 묶음마다 전수 · 문법 궤도 수 (n = 3)
  python3 tools/doping/li2s_orbits.py list 8c 3 --out /tmp/zr8c_3v.json
"""
import argparse
import itertools
import json
import math
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
CARD = 'db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json'
EVIDENCE_DIR = 'kb/reviews/claude_FE_evidence_2026_12_08'
V_PRIM_DFT = 46.42437          # Å³ · db/inputs/li2s_neb_cellconv_2026_10_09/relaxed/li2s_mp-1153/01_vcrelax.out (최종 셀)
N_CAP = 2000                   # 카드 §2 E2 · §11 열거
P_ROWS = np.array([[0, 2, 2], [2, 0, 2], [2, 2, 0]])
D2_NN = 4                      # <100> 최근접 Li–Li = a/2 → (a/4 단위) d² = 4
GRAMMAR_SITES = {'8c': 18, '4b': 32}      # 카드 §2 E2 '8c 18 자리 · 4b 32 자리' (검산 — 셈이 다르면 멈춘다)
KINDS = ('8c', '4b', '4a')
OPS = [np.array([[sg[i] if perm[i] == j else 0 for j in range(3)] for i in range(3)])
       for perm in itertools.permutations(range(3)) for sg in itertools.product((-1, 1), repeat=3)]


class Undefined(ValueError):
    """카드가 정의하지 않은 양 (예: 8c 도펀트의 첫 껍질 안 경로)."""


class OpenDecision(ValueError):
    """카드가 열어 둔 선택 — 사용자 결정 없이 진행하지 않는다."""


# ---------------------------------------------------------------- 셀
class Cell:
    """프리미티브 fcc n×n×n 반형석 셀 (정수 좌표 · a/4 단위)."""

    def __init__(self, n=3):
        if int(n) != n or n < 2:
            raise ValueError(f'n 은 2 이상의 정수 ({n!r})')
        self.n = int(n)
        P = P_ROWS
        self.L = self.n * P
        self.Linv = np.linalg.inv(self.L.astype(float))
        base = np.array([i * P[0] + j * P[1] + k * P[2]
                         for i in range(self.n) for j in range(self.n) for k in range(self.n)])
        self.S = base.copy()
        self.Li = np.vstack([base + 1, base - 1])
        self.B4 = base + 2
        self.sub = {'8c': self.Li, '4a': self.S, '4b': self.B4}
        self._index = {kd: {tuple(self.reduce(p)): i for i, p in enumerate(arr)} for kd, arr in self.sub.items()}
        self._stab = {}
        self._perm = {}

    @property
    def n_li(self):
        return len(self.Li)

    @property
    def n_s(self):
        return len(self.S)

    def reduce(self, r):
        f = np.asarray(r, float) @ self.Linv
        f = f - np.floor(f + 1e-9)
        return np.rint(f @ self.L).astype(int)

    def index(self, kind, r):
        return self._index[kind][tuple(self.reduce(r))]

    def mic_vec(self, d):
        """정수 차벡터 → 최소 이미지 정수 벡터 (행마다)."""
        d = np.atleast_2d(np.asarray(d, float))
        f = d @ self.Linv
        f = f - np.rint(f)
        best_v, best_d2 = None, None
        for s in itertools.product((-1, 0, 1), repeat=3):
            c = np.rint((f + np.array(s)) @ self.L).astype(np.int64)
            v = (c * c).sum(1)
            if best_d2 is None:
                best_v, best_d2 = c, v
            else:
                m = v < best_d2
                best_v = np.where(m[:, None], c, best_v)
                best_d2 = np.minimum(v, best_d2)
        return best_v, best_d2

    def mic_vecs_all(self, d):
        """정수 차벡터 하나 → 최소 이미지 거리² 를 이루는 정수 벡터 전부 (정렬 · 주기경계 동률 포함)."""
        f = np.asarray(d, float) @ self.Linv
        f = f - np.rint(f)
        cands = []
        for s in itertools.product((-1, 0, 1), repeat=3):
            c = np.rint((f + np.array(s)) @ self.L).astype(np.int64)
            cands.append((int((c * c).sum()), tuple(int(x) for x in c)))
        md2 = min(v for v, _ in cands)
        return sorted({vec for v, vec in cands if v == md2}), md2

    def d2(self, a, B):
        """점 a 와 점들 B 사이 최소 이미지 거리² (정수 · (a/4)² 단위)."""
        return self.mic_vec(np.atleast_2d(B) - np.asarray(a))[1]

    def stabilizer(self, kind):
        """그 종류 자리 0 번을 고정하고 S · Li 부격자를 보존하는 연산 (48 개를 다 대 본다)."""
        if kind not in self._stab:
            p0 = self.sub[kind][0]
            Sset = {tuple(self.reduce(p)) for p in self.S}
            Liset = {tuple(self.reduce(p)) for p in self.Li}
            keep = []
            for R in OPS:
                if ({tuple(self.reduce(p)) for p in p0 + (self.S - p0) @ R.T} == Sset
                        and {tuple(self.reduce(p)) for p in p0 + (self.Li - p0) @ R.T} == Liset):
                    keep.append(R)
            self._stab[kind] = keep
        return self._stab[kind]

    def perms(self, kind, sublattice):
        """stabilizer(kind) 의 연산마다 그 부격자 자리 번호의 순열 (n_ops × n_sites)."""
        key = (kind, sublattice)
        if key not in self._perm:
            p0 = self.sub[kind][0]
            pts = self.sub[sublattice]
            idx = self._index[sublattice]
            rows = []
            for R in self.stabilizer(kind):
                img = p0 + (pts - p0) @ R.T
                rows.append([idx[tuple(self.reduce(p))] for p in img])
            self._perm[key] = np.array(rows, dtype=np.int64)
        return self._perm[key]

    def to_angstrom(self, d2, a_conv):
        return math.sqrt(d2) * a_conv / 4.0


def a_conv_from_prim(cell3, rtol=1e-4):
    """이완된 프리미티브 셀 (3×3 Å) → 입방 격자상수. fcc 꼴 (세 길이 같음 · 사이각 60°) 이 아니면 멈춘다."""
    c = np.asarray(cell3, float)
    if c.shape != (3, 3):
        raise ValueError('프리미티브 셀은 3×3')
    ln = np.linalg.norm(c, axis=1)
    if np.ptp(ln) > rtol * ln.mean():
        raise ValueError(f'fcc 프리미티브가 아니다 — 길이 {ln}')
    for i, j in ((0, 1), (0, 2), (1, 2)):
        cosang = float(c[i] @ c[j] / (ln[i] * ln[j]))
        if abs(cosang - 0.5) > rtol * 5:
            raise ValueError(f'fcc 프리미티브가 아니다 — 사이각 cos {cosang:.6f} (0.5 이어야)')
    V = abs(np.linalg.det(c))
    return (4.0 * V) ** (1.0 / 3.0)


# ---------------------------------------------------------------- 묶음
def _fix_count(p, subset, k):
    """순열 p 가 subset 위에서 만드는 고리 지표 다항식의 x^k 계수 (= p 로 안 바뀌는 k-부분집합 수)."""
    sub = set(int(x) for x in subset)
    if any(int(p[x]) not in sub for x in sub):
        raise RuntimeError('부분집합이 대칭으로 닫혀 있지 않다 — Burnside 를 쓸 수 없다')
    seen, cyc = set(), []
    for x in sorted(sub):
        if x in seen:
            continue
        c, cur = 0, x
        while cur not in seen:
            seen.add(cur)
            cur = int(p[cur])
            c += 1
        cyc.append(c)
    poly = [0] * (k + 1)
    poly[0] = 1
    for c in cyc:
        new = poly[:]
        for t in range(k + 1 - c):
            new[t + c] += poly[t]
        poly = new
    return poly[k]


class Family:
    """도펀트 하나 (종류 kind 의 0 번 자리 · 고정) + (anion=True 면 4a 음이온 하나 · Cu/I) + Li 공공 k_v 개."""

    def __init__(self, cell, kind, k_v, anion=False):
        if kind not in KINDS:
            raise ValueError(f'자리 종류는 {KINDS} ({kind!r})')
        if anion and kind != '8c':
            raise ValueError('음이온 짝 (Cu/I 꼴) 은 8c 양이온 도펀트와만')
        if int(k_v) != k_v or k_v < 0:
            raise ValueError(f'k_v 는 0 이상의 정수 ({k_v!r})')
        self.cell, self.kind, self.k_v, self.k_x = cell, kind, int(k_v), (1 if anion else 0)
        self.p0 = cell.sub[kind][0]
        self.ops = cell.stabilizer(kind)
        self.pLi = cell.perms(kind, '8c')
        self.pS = cell.perms(kind, '4a')
        self.v_cand = [i for i in range(cell.n_li) if not (kind == '8c' and i == 0)]
        self.x_cand = list(range(cell.n_s)) if anion else []
        self.label = f"{kind}{'+4a' if anion else ''}+{self.k_v}V"
        self.width = len(str(max(cell.n_li, cell.n_s) - 1))
        d2 = cell.d2(self.p0, cell.Li)
        self.d2_li = d2
        lev = sorted({int(x) for x in d2 if x > 0})
        self.shell_d2 = lev
        self.shell_of = np.array([lev.index(int(x)) + 1 if x > 0 else 0 for x in d2])

    # -- 정규형
    def _check(self, x, v):
        x, v = tuple(int(i) for i in x), tuple(int(i) for i in v)
        if len(x) != self.k_x or len(set(x)) != len(x) or any(i not in self.x_cand for i in x):
            raise ValueError(f'{self.label}: 음이온 자리 {x} 가 틀렸다')
        if len(v) != self.k_v or len(set(v)) != len(v) or any(i not in self.v_cand for i in v):
            raise ValueError(f'{self.label}: 공공 자리 {v} 가 틀렸다 (개수 {self.k_v} · 중복 없음 · 도펀트 자리 아님)')
        return x, v

    def canon(self, x, v):
        x, v = self._check(x, v)
        best = None
        for g in range(len(self.ops)):
            key = (tuple(sorted(int(i) for i in self.pS[g][list(x)])) if x else (),
                   tuple(sorted(int(i) for i in self.pLi[g][list(v)])) if v else ())
            if best is None or key < best:
                best = key
        return best

    def fmt(self, c):
        w = self.width
        return (f"{self.label}|n{self.cell.n}|X{'.'.join(f'{i:0{w}d}' for i in c[0]) or '-'}"
                f"|V{'.'.join(f'{i:0{w}d}' for i in c[1]) or '-'}")

    def orbit_id(self, x, v):
        return self.fmt(self.canon(x, v))

    def config_stabilizer(self, x, v):
        x, v = self._check(x, v)
        return [g for g in range(len(self.ops))
                if set(int(i) for i in self.pS[g][list(x)]) == set(x) and set(int(i) for i in self.pLi[g][list(v)]) == set(v)]

    # -- 셈
    def grammar_sites(self):
        """카드 문법: 공공을 도펀트 첫 · 둘째 껍질에만 (8c 18 · 4b 32)."""
        if self.k_x or self.kind not in GRAMMAR_SITES:
            raise OpenDecision(f'{self.label}: 카드에 문법이 없다 (8c · 4b 의 공공만 있는 묶음만 정했다)')
        sites = [i for i in self.v_cand if 1 <= self.shell_of[i] <= 2]
        if len(sites) != GRAMMAR_SITES[self.kind]:
            raise RuntimeError(f'{self.label}: 첫 · 둘째 껍질이 {len(sites)} 자리 — 카드 {GRAMMAR_SITES[self.kind]} 와 다르다')
        return sites

    def burnside(self, v_subset=None):
        vs = self.v_cand if v_subset is None else list(v_subset)
        tot = 0
        for g in range(len(self.ops)):
            f = _fix_count(self.pLi[g], vs, self.k_v)
            if self.k_x:
                f *= _fix_count(self.pS[g], self.x_cand, self.k_x)
            tot += f
        if tot % len(self.ops):
            raise RuntimeError('Burnside 합이 군 크기로 안 나뉜다')
        return tot // len(self.ops)

    def brute(self, v_subset=None, max_raw=2_000_000):
        """전수 정규형 → [(정규형, 궤도 크기)] (정규형 순) · 원 배치 수."""
        vs = sorted(self.v_cand if v_subset is None else v_subset)
        if self.k_x:
            seen = {}
            for x in itertools.combinations(self.x_cand, self.k_x):
                for v in itertools.combinations(vs, self.k_v):
                    c = self.canon(x, v)
                    seen[c] = seen.get(c, 0) + 1
            raw = math.comb(len(self.x_cand), self.k_x) * math.comb(len(vs), self.k_v)
            return sorted(seen.items()), raw
        raw = math.comb(len(vs), self.k_v)
        if self.k_v == 0:
            return [(((), ()), 1)], 1
        if raw > max_raw:
            raise RuntimeError(f'{self.label}: 원 배치 {raw:,} — 전수 정규형은 {max_raw:,} 까지만 (Burnside 만 쓴다)')
        combos = np.array(list(itertools.combinations(vs, self.k_v)), dtype=np.int64)
        M = self.cell.n_li
        best = None
        for g in range(len(self.ops)):
            img = np.sort(self.pLi[g][combos], axis=1)
            code = np.zeros(len(img), dtype=np.int64)
            for c in range(self.k_v):
                code = code * M + img[:, c]
            best = code if best is None else np.minimum(best, code)
        uniq, counts = np.unique(best, return_counts=True)
        out = []
        for code, cnt in zip(uniq.tolist(), counts.tolist()):
            t = []
            for _ in range(self.k_v):
                t.append(code % M)
                code //= M
            out.append((((), tuple(reversed(t))), int(cnt)))
        return out, raw


def enumerate_family(cell, kind, k_v, anion=False, n_cap=N_CAP):
    """카드 검색 집합: 전체 궤도 ≤ n_cap 이면 전수 · 넘으면 문법. Burnside 와 전수 정규형이 어긋나면 멈춘다."""
    fam = Family(cell, kind, k_v, anion)
    n_full = fam.burnside()
    if n_full <= n_cap:
        subset, mode = None, 'full'
    else:
        subset, mode = fam.grammar_sites(), 'grammar_shells_1_2'
    n_b = fam.burnside(subset)
    reps, raw = fam.brute(subset)
    if len(reps) != n_b:
        raise RuntimeError(f'{fam.label}: Burnside {n_b} 와 전수 정규형 {len(reps)} 가 어긋난다')
    if sum(s for _, s in reps) != raw:
        raise RuntimeError(f'{fam.label}: 궤도 크기 합 ≠ 원 배치 수')
    orbits = [{'orbit_id': fam.fmt(c), 'X': list(c[0]), 'V': list(c[1]), 'size': s,
               'V_shells': [int(fam.shell_of[i]) for i in c[1]]} for c, s in reps]
    return {'family': fam.label, 'n': cell.n, 'mode': mode, 'n_cap': n_cap, 'n_full_orbits': n_full,
            'n_searched_orbits': len(orbits), 'n_raw_searched': raw,
            'grammar': (None if subset is None else f'공공을 도펀트 첫 · 둘째 껍질 {len(subset)} 자리에만'),
            'truncated': subset is not None, 'orbits': orbits}


# ---------------------------------------------------------------- 홉 · 먼 자리
def _li_nbrs(cell, i):
    return [int(u) for u in np.nonzero(cell.d2(cell.Li[i], cell.Li) == D2_NN)[0]]


def first_shell_edges(cell, kind):
    """첫 껍질 안 <100> 변. 8c 는 정의 안 됨 (이분 격자) — Undefined. 4a · 4b 는 변 12."""
    if kind == '8c':
        raise Undefined('8c 도펀트의 첫 껍질 안 경로는 정의 안 됨 — 첫 껍질 6 자리 사이에 <100> 변이 없다 (이분 격자 · 카드 §2 E3 (가))')
    fam = Family(cell, kind, 0)
    n1 = [i for i in range(cell.n_li) if fam.shell_of[i] == 1]
    edges = [(a, b) for a, b in itertools.combinations(n1, 2) if cell.d2(cell.Li[a], cell.Li[[b]])[0] == D2_NN]
    if len(edges) != 12:
        raise RuntimeError(f'{kind} 첫 껍질 변 {len(edges)} — 12 이어야')
    return edges


def _defect_points(fam, x, v_except):
    pts = [fam.p0] + [fam.cell.S[i] for i in x] + [fam.cell.Li[i] for i in v_except]
    return np.array(pts)


def _dist_tables(fam, defects, sites):
    D2 = np.stack([fam.cell.d2(p, fam.cell.Li[sites]) for p in defects])
    return D2.min(0), np.sqrt(D2).sum(0)


def _dedupe_hops(fam, x, v, hops):
    stab = fam.config_stabilizer(x, v)
    groups = {}
    for a, b in hops:
        key = min((int(fam.pLi[g][a]), int(fam.pLi[g][b])) for g in stab)
        groups.setdefault(key, []).append((a, b))
    out = []
    for key in sorted(groups):
        a, b = min(groups[key])
        vv = sorted([i for i in v if i != a] + [b])
        out.append({'from': a, 'to': b, 'multiplicity': len(groups[key]),
                    'final': {'X': list(x), 'V': vv}, 'final_orbit': fam.orbit_id(x, vv)})
    return out


def _first_second(fam, ref_point):
    d2 = fam.cell.d2(ref_point, fam.cell.Li)
    lev = sorted({int(t) for t in d2 if t > 0})
    return ({i for i in range(fam.cell.n_li) if d2[i] == lev[0]},
            {i for i in range(fam.cell.n_li) if d2[i] == lev[1]})


CU_I_ESCAPE_OPTIONS = ('union', 'per_defect', 'cu_only')


def escape_hops(fam, x, v, cu_i_escape=None):
    """E3 (나) 탈출: C* 의 첫 껍질 공공마다 첫 → 둘째 껍질 <100> 홉 (넷째 껍질 a 거리 홉 · 첫 껍질 안 홉은 뺀다).

    Cu/I (음이온 짝) 는 '근처 = N₁(Cu) ∪ N₁(I)' (카드 §2 E2) 에서 어디로 뛰는 것을 탈출로 볼지 카드가 안 정했다 —
    cu_i_escape: 'union' (N₁ 합집합 → (N₂(Cu) ∪ N₂(I)) − N₁ 합집합) · 'per_defect' (N₁(Cu) → N₂(Cu) 와 N₁(I) → N₂(I) 를 따로) ·
    'cu_only' (8c 도펀트 둘레만). 안 주면 OpenDecision.
    """
    x, v = fam._check(x, v)
    cell = fam.cell
    occ_ok = lambda u: u not in v and not (fam.kind == '8c' and u == 0)
    pairs = []
    if fam.k_x:
        if cu_i_escape not in CU_I_ESCAPE_OPTIONS:
            raise OpenDecision(f'Cu/I 탈출 홉 규칙이 카드에 없다 — cu_i_escape ∈ {CU_I_ESCAPE_OPTIONS} 를 사용자가 정한다')
        n1c, n2c = _first_second(fam, fam.p0)
        n1i, n2i = _first_second(fam, cell.S[x[0]])
        n1i.discard(0)
        if cu_i_escape == 'union':
            pairs = [(n1c | n1i, (n2c | n2i) - (n1c | n1i))]
        elif cu_i_escape == 'per_defect':
            pairs = [(n1c, n2c - n1i), (n1i, n2i - n1c)]
        else:
            pairs = [(n1c, n2c)]
    else:
        n1 = {i for i in range(cell.n_li) if fam.shell_of[i] == 1}
        n2 = {i for i in range(cell.n_li) if fam.shell_of[i] == 2}
        pairs = [(n1, n2)]
    hops = set()
    for N1, N2 in pairs:
        for a in v:
            if a not in N1:
                continue
            for b in _li_nbrs(cell, a):
                if b in N2 and occ_ok(b):
                    hops.add((a, b))
    return _dedupe_hops(fam, x, v, sorted(hops))


def first_shell_hops(fam, x, v):
    """E3 (가) 첫 껍질 안 — 4a · 4b 결함 (I_S · X_S · 4b 침입) 둘레 8 자리 · 변 12 위의 공공 홉. 8c 만 있으면 Undefined. 기록만."""
    x, v = fam._check(x, v)
    cell = fam.cell
    centers = []
    if fam.kind in ('4a', '4b'):
        centers.append(fam.kind)
    if fam.k_x:
        centers.append(('4a', x[0]))
    if not centers:
        first_shell_edges(cell, '8c')            # → Undefined
    hops = set()
    for c in centers:
        ref = fam.p0 if not isinstance(c, tuple) else cell.S[c[1]]
        n1, _ = _first_second(fam, ref)
        if fam.kind == '8c':
            n1.discard(0)
        for a in v:
            if a not in n1:
                continue
            for b in _li_nbrs(cell, a):
                if b in n1 and b not in v and not (fam.kind == '8c' and b == 0):
                    hops.add((a, b))
    return _dedupe_hops(fam, x, v, sorted(hops))


def far_site(fam, x, v, w, a_conv=None):
    """E2 v_far(w): 공공 w 를 옮길 자리 — 남은 결함 (도펀트 · 다른 공공) 까지 최소 거리가 가장 큰 Li 자리.
    동점 → 거리 합이 큰 쪽 → 풀어낸 배치의 궤도 ID 순 → 자리 번호. w 자기 자리도 후보 (is_self)."""
    x, v = fam._check(x, v)
    if w not in v:
        raise ValueError(f'w={w} 는 공공이 아니다')
    others = [i for i in v if i != w]
    cand = [i for i in range(fam.cell.n_li) if i not in others and not (fam.kind == '8c' and i == 0)]
    dmin2, dsum = _dist_tables(fam, _defect_points(fam, x, others), cand)
    top = int(dmin2.max())
    tied = [k for k in range(len(cand)) if dmin2[k] == top]
    smax = max(dsum[k] for k in tied)
    tied2 = [k for k in tied if dsum[k] >= smax - 1e-9]
    keyed = sorted((fam.orbit_id(x, sorted(others + [cand[k]])), cand[k], k) for k in tied2)
    oid, site, k = keyed[0]
    scale = (a_conv / 4.0) if a_conv else None
    return {'w': int(w), 'site': int(site), 'is_self': int(site) == int(w),
            'tied_after_sum': [{'site': int(t[1]), 'orbit': t[0]} for t in keyed],
            'd_min2_units': top, 'd_min_A': (math.sqrt(top) * scale if scale else None),
            'd_sum_A': (float(dsum[k]) * scale if scale else None),
            'n_tied_maxmin': len(tied), 'n_tied_after_sum': len(tied2),
            'released': {'X': list(x), 'V': sorted(others + [int(site)])}, 'released_orbit': oid}


def far_hop(fam, x, v, moved, a_conv=None):
    """E3 (다) 먼 경로: 풀어낸 배치 (x, v) 에서 옮긴 공공 moved 를 <100> 로 한 번.
    두 끝점에서 남은 결함까지 최소 거리의 작은 쪽이 가장 큰 변 → 두 끝점 거리 합 → 끝 배치 궤도 ID → 자리 번호."""
    x, v = fam._check(x, v)
    if moved not in v:
        raise ValueError(f'moved={moved} 는 공공이 아니다')
    others = [i for i in v if i != moved]
    defects = _defect_points(fam, x, others)
    nb = [u for u in _li_nbrs(fam.cell, moved) if u not in v and not (fam.kind == '8c' and u == 0)]
    if not nb:
        raise RuntimeError('옮긴 공공 둘레에 비어 있지 않은 <100> 이웃이 없다')
    dmx, dsx = _dist_tables(fam, defects, [moved])
    dmu, dsu = _dist_tables(fam, defects, nb)
    mins = [min(int(dmx[0]), int(dmu[k])) for k in range(len(nb))]
    top = max(mins)
    tied = [k for k in range(len(nb)) if mins[k] == top]
    sums = {k: float(dsx[0] + dsu[k]) for k in tied}
    smax = max(sums.values())
    tied2 = [k for k in tied if sums[k] >= smax - 1e-9]
    keyed = sorted((fam.orbit_id(x, sorted(others + [nb[k]])), nb[k], k) for k in tied2)
    oid, to, k = keyed[0]
    tied_out = [{'to': int(t[1]), 'orbit': t[0]} for t in keyed]
    scale = (a_conv / 4.0) if a_conv else None
    return {'from': int(moved), 'to': int(to), 'min_endpoint_d2_units': top,
            'd_from_A': (math.sqrt(int(dmx[0])) * scale if scale else None),
            'd_to_A': (math.sqrt(int(dmu[k])) * scale if scale else None),
            'n_tied': len(tied), 'n_tied_after_sum': len(tied2), 'tied_after_sum': tied_out,
            'initial': {'X': list(x), 'V': list(v)}, 'final': {'X': list(x), 'V': sorted(others + [int(to)])},
            'final_orbit': oid}


def vacancy_near_sets(fam, x, v):
    """C* 공공이 어느 껍질 · 어느 결함 근처인지 (카드 §2 E2 'C* 공공의 껍질 · Cu/I 는 N₁(Cu) ∪ N₁(I) 어느 쪽인지')."""
    x, v = fam._check(x, v)
    out = []
    n1c, _ = _first_second(fam, fam.p0)
    n1i = None
    if fam.k_x:
        n1i, _ = _first_second(fam, fam.cell.S[x[0]])
    for a in v:
        r = {'site': int(a), 'shell_wrt_dopant': int(fam.shell_of[a])}
        if fam.k_x:
            r['in_N1_Cu'] = a in n1c
            r['in_N1_I'] = a in n1i
        out.append(r)
    return out


# ---------------------------------------------------------------- 원자 · 심기
def site_positions(cell, a_conv):
    """모든 이상 자리 (Å) — 8c · 4a · 4b."""
    s = a_conv / 4.0
    return {k: np.asarray(cell.sub[k], float) * s for k in KINDS}


def build_atoms(fam, x, v, a_conv, dopant, anion=None, host=('Li', 'S')):
    """배치 → (ase.Atoms, 자리표). 자리표[i] = (종류, 번호). 원자 순서 = S 부격자 → Li 부격자 → 4b (결정적).
    NEB 끝점은 이걸로 따로 만들지 말고 hop_endpoint 로 원자 하나만 옮긴다 (원자 순서가 같아야 한다)."""
    from ase import Atoms
    x, v = fam._check(x, v)
    if fam.k_x and not anion:
        raise ValueError('음이온 짝 묶음은 anion 원소가 있어야')
    cell = fam.cell
    s = a_conv / 4.0
    syms, pos, smap = [], [], []
    for i, p in enumerate(cell.S):
        if fam.kind == '4a' and i == 0:
            syms.append(dopant)
        elif i in x:
            syms.append(anion)
        else:
            syms.append(host[1])
        pos.append(p * s)
        smap.append(('4a', i))
    for i, p in enumerate(cell.Li):
        if i in v:
            continue
        syms.append(dopant if (fam.kind == '8c' and i == 0) else host[0])
        pos.append(p * s)
        smap.append(('8c', i))
    if fam.kind == '4b':
        syms.append(dopant)
        pos.append(cell.B4[0] * s)
        smap.append(('4b', 0))
    at = Atoms(symbols=syms, positions=np.array(pos, float), cell=cell.L * s, pbc=True)
    return at, smap


def hop_endpoint(atoms, smap, fam, from_vac, to_vac, a_conv):
    """공공이 from_vac → to_vac 로 옮긴 끝점: to_vac 자리의 Li 하나를 from_vac 자리로 (최소 이미지 · 감싸지 않음)."""
    k = smap.index(('8c', int(to_vac)))
    vec, _ = fam.cell.mic_vec(fam.cell.Li[int(from_vac)] - fam.cell.Li[int(to_vac)])
    out = atoms.copy()
    out.positions[k] = atoms.positions[k] + vec[0] * (a_conv / 4.0)
    sm = list(smap)
    sm[k] = ('8c', int(from_vac))
    return out, sm, k


EMBED_BEYOND_OPTIONS = ('vector', 'refuse')


def embed(fam_small, x, v, cell_big, beyond=None):
    """G4: C* 의 국소 배치 (도펀트 둘레 둘째 껍질까지) 를 큰 셀에 그대로 심는다 (최소 이미지 상대 벡터).
    둘째 껍질 밖 결함은 카드가 안 정했다 — beyond: 'vector' (같은 상대 벡터로 심기) · 'refuse'. 안 주면 OpenDecision.
    대칭 불변성 (P1-1): 먼저 작은 셀 정규형 (x_c, v_c) 으로 맞춘 뒤, 주기경계 최소 이미지 동률을 결함군 전체에서
    전개해 (1) 작은 셀 결함쌍 거리² 보존 오차 최소 (2) 큰 셀 정규 궤도 ID 최소로 유일하게 고른다."""
    x, v = fam_small._check(x, v)
    x_c, v_c = fam_small.canon(x, v)
    cs = fam_small.cell
    lim = fam_small.shell_d2[1]
    vx_lists, d2x = zip(*(cs.mic_vecs_all(cs.S[i] - fam_small.p0) for i in x_c)) if x_c else ((), ())
    vv_lists, d2v = zip(*(cs.mic_vecs_all(cs.Li[i] - fam_small.p0) for i in v_c)) if v_c else ((), ())
    far = [int(v_c[i]) for i in range(len(v_c)) if d2v[i] > lim] + [int(x_c[i]) for i in range(len(x_c)) if d2x[i] > lim]
    if far:
        if beyond not in EMBED_BEYOND_OPTIONS:
            raise OpenDecision(f'C* 결함 {far} 가 도펀트 둘째 껍질 밖이다 — 카드가 심는 법을 안 정했다 (beyond ∈ {EMBED_BEYOND_OPTIONS})')
        if beyond == 'refuse':
            raise OpenDecision(f'둘째 껍질 밖 결함 {far} — 심지 않는다 (사용자 결정 refuse)')
    fb = Family(cell_big, fam_small.kind, fam_small.k_v, anion=bool(fam_small.k_x))
    pts_small = [cs.S[i] for i in x_c] + [cs.Li[i] for i in v_c]
    d2_pairs_small = [int(cs.d2(pts_small[a], pts_small[b])[0]) for a, b in itertools.combinations(range(len(pts_small)), 2)]
    all_lists = list(vx_lists) + list(vv_lists)
    nx = len(x_c)
    cands = []
    for comb in itertools.product(*all_lists):
        xb = [cell_big.index('4a', fb.p0 + np.array(r)) for r in comb[:nx]]
        vb = [cell_big.index('8c', fb.p0 + np.array(r)) for r in comb[nx:]]
        if len(set(xb)) != nx or len(set(vb)) != len(v_c) or (fb.kind == '8c' and 0 in vb):
            continue
        pts_big = [cell_big.S[i] for i in xb] + [cell_big.Li[i] for i in vb]
        d2_pairs_big = [int(cell_big.d2(pts_big[a], pts_big[b])[0]) for a, b in itertools.combinations(range(len(pts_big)), 2)]
        pair_err = sum(abs(a - b) for a, b in zip(d2_pairs_big, d2_pairs_small))
        canon_big = fb.canon(xb, vb)
        oid_big = fb.fmt(canon_big)
        cands.append((pair_err, oid_big, canon_big, tuple(sorted(d2_pairs_big))))
    if not cands:
        raise RuntimeError('큰 셀 심기 후보가 비었다 (결함 자리 충돌)')
    cands.sort(key=lambda t: (t[0], t[1]))
    pair_err, oid_big, (xb_c, vb_c), pair_sq_big = cands[0]
    distinct_orbits = sorted({(t[1], t[0], t[3]) for t in cands}, key=lambda u: (u[1], u[0]))
    near = [i for i in range(len(v_c)) if d2v[i] <= lim]
    if near:
        d2_new = sorted(int(t) for t in cell_big.d2(fb.p0, cell_big.Li[list(vb_c)]))
        d2_exp = sorted(int(t) for t in d2v)
        if d2_new[:len(near)] != d2_exp[:len(near)]:
            raise RuntimeError('심은 뒤 도펀트–공공 거리 (둘째 껍질 안) 가 바뀌었다')
    return fb, tuple(xb_c), tuple(vb_c), {
        'beyond_second_shell': far, 'policy': beyond if far else None,
        'small_orbit': fam_small.fmt((x_c, v_c)), 'big_orbit': oid_big,
        'pair_d2_mismatch': pair_err, 'pair_d2_big': list(pair_sq_big),
        'n_candidate_liftings': len(cands),
        'distinct_big_orbits': [{'orbit_id': o, 'pair_d2_mismatch': e, 'pair_d2': list(p)} for o, e, p in distinct_orbits],
        'selection_rule': 'small_canon -> all_mic_cluster_liftings -> min(pair_d2_mismatch, big_orbit_id)',
    }


# ---------------------------------------------------------------- 시험 기준값 (FE 증거 출력)
def evidence_counts(root=ROOT):
    """FE 증거 출력 파일 → {(묶음, 모드): 궤도 수}. 파일이 없거나 형식이 다르면 멈춘다 (조용히 건너뛰지 않는다)."""
    d = os.path.join(root, EVIDENCE_DIR)
    g = open(os.path.join(d, 'grammar_counts_out.txt'), encoding='utf-8').read()
    a4 = open(os.path.join(d, 'counts_4a_out.txt'), encoding='utf-8').read()
    rp = open(os.path.join(d, 'repro_out.txt'), encoding='utf-8').read()
    out = {}
    for kind, k, full, shells in re.findall(r'(8c|4b) \+ (\d)V: all orbits ([\d,]+) \(raw [\d,]+\) · shells 1-2 only ([\d,]+)', g):
        out[(f'{kind}+{k}V', 'full')] = int(full.replace(',', ''))
        out[(f'{kind}+{k}V', 'shells')] = int(shells.replace(',', ''))
    for k, n in re.findall(r'4a \+ (\d)V: orbits ([\d,]+)', a4):
        out[(f'4a+{k}V', 'full')] = int(n.replace(',', ''))
    m = re.search(r'orbits Cu_Li\+I_S\+V_Li: brute ([\d,]+)', rp)
    if m:
        out[('8c+4a+1V', 'full')] = int(m.group(1).replace(',', ''))
    cui = {}
    for dci, rep, mm, cnt in re.findall(r'Cu-I ([\d.]+) A \(orbit rep S(\d+)\):.*?max-min ([\d.]+) A x(\d+)', rp):
        cui[int(rep)] = (float(dci), float(mm), int(cnt))
    if len(out) < 18 or not cui:
        raise RuntimeError(f'FE 증거 출력을 다 못 읽었다 ({len(out)} 개 · Cu–I {len(cui)} 줄)')
    return out, cui


CARD_COUNTS = {('8c+3V', 'full'): 1248, ('4b+4V', 'full'): 7471, ('8c+4a+1V', 'full'): 105, ('4a+1V', 'full'): 5}


# ---------------------------------------------------------------- selftest
def _selftest():
    ok = []

    def chk(c, m):
        ok.append(bool(c))
        print(('  ✓ ' if c else '  ✗ ') + m)

    def raises(fn, exc=Exception):
        try:
            fn()
        except exc:
            return True
        except Exception:                       # 다른 예외면 틀린 거부
            return False
        return False

    cell = Cell(3)
    a = (4 * V_PRIM_DFT) ** (1 / 3)
    chk(cell.n_li == 54 and cell.n_s == 27 and abs(a - 5.7052) < 1e-3, f'셀 Li₅₄S₂₇ · a = {a:.4f} Å')
    chk([len(cell.stabilizer(k)) for k in KINDS] == [24, 48, 48], '자리 고정 대칭 (시험으로 고름): 8c 24 · 4b 48 · 4a 48')
    prim = np.array([[3.493689521, 0.000000539, 2.017083350], [1.164563011, 3.293881765, 2.017083350],
                     [-0.000000004, -0.000000002, 4.034165701]])
    chk(abs(a_conv_from_prim(prim) - a) < 1e-4, '10-09 vc-relax 셀 → fcc 확인 · a_conv 같음')
    bad = prim.copy()
    bad[2] *= 1.01
    chk(raises(lambda: a_conv_from_prim(bad), ValueError), '음성: 뒤틀린 셀 (한 길이 +1 %) 은 fcc 가 아니라 멈춘다')

    # ① 이분 거부
    chk(raises(lambda: first_shell_edges(cell, '8c'), Undefined), '① 8c 첫 껍질 안 경로 → 거부 (정의 안 됨)')
    chk(len(first_shell_edges(cell, '4a')) == 12 and len(first_shell_edges(cell, '4b')) == 12, '① 4a · 4b 첫 껍질 변 12')
    f8 = Family(cell, '8c', 1)
    v1 = [i for i in range(54) if f8.shell_of[i] == 1][0]
    chk(raises(lambda: first_shell_hops(f8, (), (v1,)), Undefined), '① 음성: 8c 배치의 (가) 홉 요청도 거부')
    f4b = Family(cell, '4b', 1)
    u1 = [i for i in range(54) if f4b.shell_of[i] == 1][0]
    chk(len(first_shell_hops(f4b, (), (u1,))) >= 1, '① 4b 배치의 (가) 홉은 나온다 (첫 껍질 안 이웃 3)')

    # ⑦ 정규형 불변 · Burnside = 기준값
    ev, cui = evidence_counts()
    chk(all(ev.get(k) == n for k, n in CARD_COUNTS.items()), '⑦ FE 증거 출력 = 카드 숫자 (1,248 · 7,471 · 105 · 5)')
    want = dict(ev)
    got = {}
    for kind, ks in (('8c', (1, 2, 3, 4)), ('4b', (2, 3, 4, 5))):
        for k in ks:
            fam = Family(cell, kind, k)
            got[(f'{kind}+{k}V', 'full')] = fam.burnside()
            got[(f'{kind}+{k}V', 'shells')] = fam.burnside(fam.grammar_sites())
    for k in (1, 2):
        got[(f'4a+{k}V', 'full')] = Family(cell, '4a', k).burnside()
    fcu = Family(cell, '8c', 1, anion=True)
    got[('8c+4a+1V', 'full')] = fcu.burnside()
    chk(all(got.get(k) == n for k, n in want.items()) and len(want) == len(got),
        f'⑦ Burnside {len(got)} 칸 = FE 증거 셈 (8c 1–4V · 4b 2–5V 전수 · 문법 · 4a 1–2V · Cu/I)')
    # 전수 정규형 = Burnside (8c+3V 1,248 · 4b+4V 7,471 · Cu/I 105 · 4a+1V 5 · 문법 846 · 149)
    rz8 = enumerate_family(cell, '8c', 3)
    rz4 = Family(cell, '4b', 4).brute()[0]
    rcu = enumerate_family(cell, '8c', 1, anion=True)
    r4a = enumerate_family(cell, '4a', 1)
    rg4 = enumerate_family(cell, '4b', 4)
    rg8 = enumerate_family(cell, '8c', 4)
    chk(rz8['n_searched_orbits'] == 1248 and rz8['mode'] == 'full' and len(rz4) == 7471 and rcu['n_searched_orbits'] == 105
        and r4a['n_searched_orbits'] == 5, '⑦ 전수 정규형 셈 = Burnside (1,248 · 7,471 · 105 · 5)')
    chk(rg4['mode'] == 'grammar_shells_1_2' and rg4['n_searched_orbits'] == 846 and rg4['n_full_orbits'] == 7471
        and rg8['n_searched_orbits'] == 149 and rg8['n_full_orbits'] == 13543 and rg4['truncated'],
        '⑦ N_cap 2,000 을 넘으면 문법 (4b+4V 846 / 7,471 · 8c+4V 149 / 13,543) · 잘림 기록')
    # 대칭으로 옮긴 같은 배치 = 같은 ID · 다른 배치 = 다른 ID
    fz = Family(cell, '8c', 3)
    rng = np.random.default_rng(7)
    same = True
    for _ in range(30):
        v = tuple(sorted(rng.choice(fz.v_cand, 3, replace=False).tolist()))
        g = int(rng.integers(len(fz.ops)))
        vg = tuple(sorted(int(i) for i in fz.pLi[g][list(v)]))
        same &= fz.orbit_id((), v) == fz.orbit_id((), vg)
    chk(same, '⑦ 대칭 연산으로 옮긴 배치 30 개 = 같은 궤도 ID')
    ids = {o['orbit_id'] for o in rz8['orbits']}
    chk(len(ids) == 1248, '⑦ 음성: 서로 다른 궤도 1,248 개의 ID 가 다 다르다')
    v0 = tuple(rz8['orbits'][0]['V'])
    v_other = tuple(rz8['orbits'][1]['V'])
    chk(fz.orbit_id((), v0) != fz.orbit_id((), v_other), '⑦ 음성: 다른 배치 = 다른 ID')
    # 대칭이 아닌 연산 (8c 자리 고정 군 밖) 으로 옮기면 같은 ID 를 보장하지 않는다 — 군 밖 연산이 섞이면 잡힌다
    nonstab = [R for R in OPS if not any((R == S).all() for S in fz.ops)]
    chk(len(nonstab) == 24, '⑦ 8c 고정 군 밖 연산 24 개 (군을 48 로 잘못 쓰면 셈이 1,248 이 아니다)')
    chk(raises(lambda: fz.orbit_id((), (1, 1, 2)), ValueError) and raises(lambda: fz.orbit_id((), (0, 1, 2)), ValueError),
        '⑦ 음성: 중복 공공 · 도펀트 자리 공공은 거부')
    _bs = Family.burnside
    try:
        Family.burnside = lambda self, v_subset=None: _bs(self, v_subset) + 1
        chk(raises(lambda: enumerate_family(cell, '4a', 1), RuntimeError), '⑦ 음성: Burnside 와 전수 정규형 셈이 어긋나면 멈춘다 (Burnside 를 +1 로 속임)')
    finally:
        Family.burnside = _bs

    # ⑪ Cu–I 7.41 Å 두 궤도 → 서로 다른 먼 자리
    d_cu_s = cell.d2(cell.Li[0], cell.S)
    s741 = [s for s in range(27) if abs(math.sqrt(d_cu_s[s]) * a / 4 - 7.411) < 2e-3]
    reps = sorted({min(int(fcu.pS[g][s]) for g in range(len(fcu.ops))) for s in s741})
    chk(reps == [13, 17], f'⑪ Cu–I 7.41 Å 는 두 궤도 · 대표 S13 · S17 (얻음 {reps})')
    res = {}
    for s in reps:
        vtry = [i for i in fcu.v_cand][0]
        fs = far_site(fcu, (s,), (vtry,), vtry, a_conv=a)
        res[s] = (round(fs['d_min_A'], 3), fs['n_tied_maxmin'])
    chk(res.get(13) == (7.411, 1) and res.get(17) == (6.987, 1) and cui.get(13, (0, 0, 0))[1:] == (7.411, 1)
        and cui.get(17, (0, 0, 0))[1:] == (6.987, 1), f'⑪ 먼 자리 S13 7.411 Å 한 곳 · S17 6.987 Å 한 곳 (= 증거) {res}')
    chk(far_site(fcu, (13,), (vtry,), vtry)['released_orbit'] != far_site(fcu, (17,), (vtry,), vtry)['released_orbit'],
        '⑪ 음성: 두 궤도의 풀어낸 배치 ID 가 다르다 (거리로 묶으면 같아 보인다)')
    # Cu–I 6.217 Å (S2): max-min 동점 2 → 거리 합으로 하나
    f62 = far_site(fcu, (2,), (vtry,), vtry, a_conv=a)
    chk(f62['n_tied_maxmin'] == 2 and abs(f62['d_min_A'] - 6.987) < 1e-3
        and len({t['orbit'] for t in f62['tied_after_sum']}) == 1,
        'E2 동점: Cu–I 6.217 Å (S2) max-min 동점 2 (= 증거 ×2) · 거리 합도 같고 대칭으로 같은 자리 → 결과 하나')
    t3 = far_site(fz, (), (1, 2, 3), 1)
    chk(t3['n_tied_maxmin'] == 4 and t3['n_tied_after_sum'] == 1, 'E2 동점 → 거리 합이 가른다 (8c+3V V01.02.03 · w 1: 4 → 1)')
    f2 = Family(cell, '8c', 2)
    t2 = far_site(f2, (), (1, 2), 1)
    chk(len(t2['tied_after_sum']) == 2 and len({t['orbit'] for t in t2['tied_after_sum']}) == 2
        and t2['released_orbit'] == min(t['orbit'] for t in t2['tied_after_sum']),
        'E2 동점 → 거리가 다 같아도 궤도가 다르면 궤도 ID 순 (8c+2V V01.02 · w 1 · 규칙은 궤도 ID 에)')

    # 홉 규칙
    vz = tuple(sorted([i for i in range(54) if fz.shell_of[i] == 1][:3]))
    eh = escape_hops(fz, (), vz)
    chk(all(fz.shell_of[h['from']] == 1 and fz.shell_of[h['to']] == 2 for h in eh) and eh,
        '(나) 탈출 = 첫 → 둘째 껍질만')
    n_raw = sum(h['multiplicity'] for h in eh)
    nb4 = sum(1 for vv in vz for b in _li_nbrs(cell, vv) if fz.shell_of[b] == 4)
    chk(nb4 == 3 and all(fz.shell_of[h['to']] != 4 for h in eh) and n_raw == sum(
        1 for vv in vz for b in _li_nbrs(cell, vv) if fz.shell_of[b] == 2 and b not in vz),
        '(나) 음성: 넷째 껍질 a 거리 홉 (공공마다 1) 은 뺐다 · 중복 수 합 = 원 홉 수')
    chk(raises(lambda: escape_hops(fcu, (13,), (fcu.v_cand[0],)), OpenDecision), '(나) 음성: Cu/I 탈출 규칙 없이 부르면 멈춘다')
    # E2 / E3 (다) 규칙 (8c+1V: 공공 하나 → 가장 먼 8.558 Å 한 곳 · 그 둘레 <100> 이웃 6 개가 다 5.705 Å)
    f1 = Family(cell, '8c', 1)
    w = [i for i in range(54) if f1.shell_of[i] == 1][0]
    fs = far_site(f1, (), (w,), w, a_conv=a)
    chk(abs(fs['d_min_A'] - 8.558) < 1e-3 and fs['n_tied_maxmin'] == 1 and not fs['is_self'], 'E2 v_far: 8c+1V 는 8.558 Å 한 곳')
    fh = far_hop(f1, (), tuple(fs['released']['V']), fs['site'], a_conv=a)
    chk(abs(fh['d_to_A'] - 5.705) < 1e-3 and fh['n_tied'] == 6, 'E3 (다): 그 자리의 <100> 이웃 6 개 동점 (5.705 Å) → 규칙으로 하나')
    h14, h32 = far_hop(f1, (), (14,), 14), far_hop(f1, (), (32,), 32)
    chk(h14['n_tied'] == 5 and h14['n_tied_after_sum'] == 1, 'E3 (다) 동점 → 두 끝점 거리 합이 가른다 (8c+1V V14: 5 → 1)')
    chk(len({t['orbit'] for t in h32['tied_after_sum']}) == 2 and h32['final_orbit'] == min(t['orbit'] for t in h32['tied_after_sum']),
        'E3 (다) 동점 → 거리 합도 같고 끝 배치 궤도가 다르면 궤도 ID 순 (8c+1V V32 · 둘 남음)')
    fs_self = far_site(f1, (), (fs['site'],), fs['site'])
    chk(fs_self['is_self'] and fs_self['released_orbit'] == f1.orbit_id((), (fs['site'],)), 'E2: 이미 가장 먼 공공은 제자리 (is_self)')
    # 심기 (G4)
    c4 = Cell(4)
    vz_in = tuple(sorted([i for i in range(54) if fz.shell_of[i] in (1, 2)][:3]))
    fb, xb, vb, info = embed(fz, (), vz_in, c4)
    chk(len(vb) == 3 and not info['beyond_second_shell'], 'G4 심기: 둘째 껍질 안 배치는 그대로 (거리 보존 검사)')
    vfar = tuple(sorted([i for i in range(54) if fz.shell_of[i] == 1][:2] + [int(np.argmax(fz.d2_li))]))
    chk(raises(lambda: embed(fz, (), vfar, c4), OpenDecision), 'G4 음성: 둘째 껍질 밖 결함이 있으면 결정 없이 멈춘다')
    chk(raises(lambda: embed(fz, (), vfar, c4, beyond='refuse'), OpenDecision), 'G4 음성: beyond=refuse 면 멈춘다')
    # P1-1: 대칭 동등 3³ 입력 ((1,2,4) vs (12,15,21) 및 군 전체 24 상) → 동일 4³ 궤도 · 동일 공공쌍 거리²
    emb_a = embed(fz, (), (1, 2, 4), c4, beyond='vector')
    emb_b = embed(fz, (), (12, 15, 21), c4, beyond='vector')
    d2_a = sorted(int(c4.d2(c4.Li[i], c4.Li[[j]])[0]) for i, j in itertools.combinations(emb_a[2], 2))
    d2_b = sorted(int(c4.d2(c4.Li[i], c4.Li[[j]])[0]) for i, j in itertools.combinations(emb_b[2], 2))
    all24 = set()
    for g_ in range(len(fz.ops)):
        img_ = tuple(sorted(int(i) for i in fz.pLi[g_][[1, 2, 4]]))
        fb_, xb_, vb_, inf_ = embed(fz, (), img_, c4, beyond='vector')
        d2_ = tuple(sorted(int(c4.d2(c4.Li[i], c4.Li[[j]])[0]) for i, j in itertools.combinations(vb_, 2)))
        all24.add((fb_.orbit_id(xb_, vb_), vb_, d2_))
    chk(fz.orbit_id((), (1, 2, 4)) == fz.orbit_id((), (12, 15, 21))
        and emb_a[0].orbit_id(emb_a[1], emb_a[2]) == emb_b[0].orbit_id(emb_b[1], emb_b[2])
        and d2_a == d2_b == [8, 24, 32] and len(all24) == 1 and len(emb_a[3]['distinct_big_orbits']) == 2,
        'G4 P1-1 심기 대칭 불변: (1,2,4) · (12,15,21) 및 24 상 전부 동일 4³ 궤도 (V001.003.005 · 쌍 거리² [8,24,32])')
    vfar_imgs = {embed(fz, (), tuple(sorted(int(i) for i in fz.pLi[g_][list(vfar)])), c4, beyond='vector')[3]['big_orbit']
                 for g_ in range(len(fz.ops))}
    fci_ = Family(cell, '8c', 1, anion=True)
    x_far = [i for i in range(cell.n_s) if cell.d2(fci_.p0, cell.S[[i]])[0] == 27][0]
    v_sh5 = [i for i in range(cell.n_li) if fci_.shell_of[i] == 5][0]
    cui_imgs = {embed(fci_, (int(fci_.pS[g_][x_far]),), (int(fci_.pLi[g_][v_sh5]),), c4, beyond='vector')[3]['big_orbit']
                for g_ in range(len(fci_.ops))}
    chk(len(vfar_imgs) == 1 and len(cui_imgs) == 1,
        'G4 P1-1 심기 대칭 불변: 최원 공공(shell 7) · Cu/I 원거리 음이온+shell 5 도 24 상 전부 동일 4³ 궤도')
    chk(raises(lambda: Family(cell, '4a', 2).grammar_sites(), OpenDecision)
        and raises(lambda: Family(cell, '8c', 1, anion=True).grammar_sites(), OpenDecision),
        '문법 음성: 4a · Cu/I 묶음은 카드에 문법이 없어 멈춘다')
    # 원자 만들기 (ase 가 있을 때만 — 없으면 그 칸은 실패로 센다)
    try:
        at, sm = build_atoms(fz, (), vz, a, 'Zr')
        chk(len(at) == 81 - 3 and at.get_chemical_symbols().count('Zr') == 1 and sm.count(('8c', 0)) == 1,
            '원자: Zr_Li + 3V → 78 원자 · Zr 1')
        at2, sm2, kmv = hop_endpoint(at, sm, fz, eh[0]['from'], eh[0]['to'], a)
        dmv = np.linalg.norm(at2.positions[kmv] - at.positions[kmv])
        chk(abs(dmv - a / 2) < 1e-9 and len(at2) == len(at), 'NEB 끝점: 원자 하나만 a/2 옮김 (최소 이미지 · 순서 같음)')
    except ImportError:
        chk(False, '원자 만들기 — ase 없음')
    print(f'selftest: {sum(ok)}/{len(ok)}')
    return 0 if all(ok) else 1


def main():
    if '--selftest' in sys.argv[1:]:
        return _selftest()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    c = sub.add_parser('counts')
    c.add_argument('--n', type=int, default=3)
    l = sub.add_parser('list')
    l.add_argument('kind', choices=KINDS)
    l.add_argument('k_v', type=int)
    l.add_argument('--anion', action='store_true', help='Cu/I 꼴 (8c 양이온 + 4a 음이온 + 공공)')
    l.add_argument('--n', type=int, default=3)
    l.add_argument('--out', required=True)
    a = ap.parse_args()
    cell = Cell(a.n)
    if a.cmd == 'counts':
        for kind, ks in (('8c', (0, 1, 2, 3, 4)), ('4b', (3, 4, 5)), ('4a', (0, 1))):
            for k in ks:
                fam = Family(cell, kind, k)
                n_full = fam.burnside()
                gram = fam.burnside(fam.grammar_sites()) if n_full > N_CAP else None
                print(f'  {fam.label:10s} 전수 {n_full:>7,}' + (f' · 문법 {gram:,}' if gram is not None else ''))
        print(f"  {Family(cell, '8c', 1, True).label:10s} 전수 {Family(cell, '8c', 1, True).burnside():>7,}")
        return 0
    res = enumerate_family(cell, a.kind, a.k_v, a.anion)
    with open(a.out, 'w', encoding='utf-8') as fh:
        json.dump(res, fh, ensure_ascii=False, indent=1)
    print(f"{res['family']} n{a.n}: {res['mode']} · 궤도 {res['n_searched_orbits']:,} (전수 {res['n_full_orbits']:,}) → {a.out}")
    return 0


if __name__ == '__main__':
    sys.exit(main())
