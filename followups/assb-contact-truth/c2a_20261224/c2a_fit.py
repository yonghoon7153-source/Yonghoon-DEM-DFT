"""C2a 적합 — 대리 (마디 스플라인) 위의 분할 프로파일 · 근최적 구간 · 다중 시작 · 두 갈래 폭 · CRB · 잡음 0 점검.
설계서 DESIGN_C2_v1.md §2-3 – §2-7 · §5 (S10 · S11) · §12-5 · §12-6 의 2 – 9 · 12. 진단 전용 · 인용 금지.

셈의 꼴: 한 단위 = (칸 · 펄스 · Δt · 판). 마디와 자료에서 기준 마디 (u 0 · w −1) 를 빼고, 군더더기 회귀자를 **표본 공간에서** 사영해 뺀 뒤
D̃ = Q·R 로 줄인다. χ²(u, w) = (‖q − R c(u, w)‖² + ‖ỹ − Q q‖²) / σ² — 표본 수와 무관하고, 잔차를 직접 빼므로 Gram 꼴보다 상쇄가 적다
(Gram 꼴 yy − 2 b·c + cᵀGc 와 같은 값 · 시험 Ta3). 촘촘한 (s, w) 격자를 훑은 뒤 가장 낮은 칸에서 도함수로 다듬는다."""
from __future__ import annotations

import argparse
import os
import sys
import time
from multiprocessing import get_context
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "c2_20261224"))
sys.path.insert(0, str(HERE.parent / "c1_20261124"))
sys.path.insert(0, str(Path(os.environ["C1_COPY"]).resolve()))
sys.path.insert(0, str(HERE))

import c1_analyze as ca  # noqa: E402
import c1_grid as cg  # noqa: E402
import c1_memguard as mg  # noqa: E402
import c1_observe as ob  # noqa: E402
import c1_truth as tr  # noqa: E402
import c2_knobs as K  # noqa: E402
import c2_width as W  # noqa: E402
import c2a_nodes as N  # noqa: E402

CHI1, CHI2, J_TOL = 3.84, 5.99, 0.01                          # 1 차원 95 % · 2 차원 95 % · 참고 표기 'J 의 1 %'
U_LO, U_HI, W_LO, W_HI = -2.0, 0.5, -1.5, -0.5
BOX_LO, BOX_HI = np.array([U_LO, W_LO]), np.array([U_HI, W_HI])
S_GRID = np.arange(1001) / 200.0 - 1.0                        # [−1, 4] · 간격 0.005 (0 · 0.375 · 0.5 · 1 이 정확히 격자점)
W_GRID = np.arange(201) / 200.0 - 1.5
NT_PULSE = tr.grid_after_step(10.0).size                      # 펄스 쪽 표본 수 (5,951)
NM = {"xatol": 1e-7, "fatol": 1e-12, "maxiter": 4000, "maxfev": 4000}   # C2b · 본 연구 _NM_OPTIONS 와 같은 설정
SPREAD, REACH = 0.05, 0.01
_TINY = 1e-10                                                 # 다듬기를 끝내는 예상 χ² 감소


# -------------------------------------------------------------------------------------------- 표본 · 회귀자 · 자료
def sampling(dt: float, n_pulse: int, I: float):
    """C1 관측 표본 지표 (계단 뒤 t > 0) 와 전류 회귀자 (펄스 중 I · 휴지 중 0)."""
    _, ip, ir, idx = ca.obs_index(dt, n_pulse)
    return idx, np.concatenate([np.full(ip.size, float(I)), np.zeros(ir.size)])


def regressors(panel: str, i_t) -> np.ndarray:
    """V_모형 = V(u, w) + X·β · β = (ΔR0, ΔV₀): X 의 첫 열 = −I (방전 전류가 저항만큼 전압을 내린다) · 둘째 열 = 1."""
    i_t = np.asarray(i_t, float)
    cols = [-i_t, np.ones_like(i_t)][: {"N0": 0, "N1": 1, "N2": 2}[panel]]
    return np.column_stack(cols) if cols else np.zeros((i_t.size, 0))


def data_block(v_obs, truth: str, cell: str, dt: float):
    """한 truth · 칸 · Δt 의 자료 (표본 × (σ 둘 × 실현 20)). 판 셋이 이 한 묶음을 같이 쓴다 (짝 실현)."""
    Y, sig, ms = [], [], []
    for s in K.SIGS:
        for m in range(K.M):
            Y.append(ob.noisy(v_obs, s, K.noise_seed(truth, cell, dt, s, m)))
            sig.append(s)
            ms.append(m)
    return np.column_stack(Y), np.array(sig), np.array(ms)


# -------------------------------------------------------------------------------------------- 축: 바깥 변수 a (격자) · 안 변수 b (최소화)
class _AxisS:                                                 # a = s · b = w · u = s·w — 상자 u ∈ [−2, 0.5] 가 w 의 범위를 자른다
    grid, nt = S_GRID, 81

    @staticmethod
    def rng(s):
        s = np.asarray(s, float)
        lo = np.full(s.shape, W_LO)
        p, n = s > 0, s < 0
        lo[p] = np.maximum(W_LO, U_LO / s[p])
        lo[n] = np.maximum(W_LO, U_HI / s[n])
        return np.minimum(lo, W_HI), np.full(s.shape, W_HI)

    @staticmethod
    def uw(a, b):
        return a * b, b

    @staticmethod
    def slope(a):
        return a, np.ones_like(a)


class _AxisW:                                                 # a = w · b = u
    grid, nt = W_GRID, 101

    @staticmethod
    def rng(w):
        w = np.asarray(w, float)
        return np.full(w.shape, U_LO), np.full(w.shape, U_HI)

    @staticmethod
    def uw(a, b):
        return b, a

    @staticmethod
    def slope(a):
        return np.ones_like(a), np.zeros_like(a)


AX_S, AX_W = _AxisS(), _AxisW()
_SCAN = {}


def _scan_weights(basis, ax):
    """격자 가중치 행렬 (바깥 × 안, 마디) — 모든 단위가 같이 쓴다."""
    key = (basis.u.size, basis.w.size, ax is AX_S)
    if key not in _SCAN:
        lo, hi = ax.rng(ax.grid)
        b = lo[:, None] + np.linspace(0.0, 1.0, ax.nt)[None, :] * (hi - lo)[:, None]
        a = np.repeat(ax.grid, ax.nt)
        _SCAN[key] = (b, basis.weights(*ax.uw(a, b.ravel())))
    return _SCAN[key]


class Unit:
    """(칸 · 펄스 · Δt · 판) 하나. Vn = 마디 × 표본."""

    def __init__(self, Vn, i_t, panel: str, basis):
        self.basis, self.v0 = basis, Vn[basis.ref]
        self._raw = (Vn - self.v0).T                          # 표본 × 마디 (기준 마디의 열은 0)
        self.X = regressors(panel, i_t)
        self.Qx = np.linalg.qr(self.X)[0]
        self.D = self._project(self._raw)
        self.Q, self.R = np.linalg.qr(self.D)
        self._scanned = {}

    def _project(self, A):
        """군더더기 회귀자의 공간을 표본 공간에서 뺀다 (두 번 — 반올림을 지운다)."""
        for _ in range(2 if self.X.shape[1] else 0):
            A = A - self.Qx @ (self.Qx.T @ A)
        return A

    def reduce(self, Y):
        """자료 (표본 × N) → q (N × m) · 대리로 설명할 수 없는 몫 ‖ỹ − Q q‖² (N)."""
        E = self._project(Y - self.v0[:, None])
        q = self.Q.T @ E
        r = E - self.Q @ q
        return q.T, np.einsum("ij,ij->j", r, r)

    def gram(self, y):
        """Gram 꼴 (시험 Ta3 전용): G = D̃ᵀD̃ · b = D̃ᵀỹ · ỹ·ỹ."""
        e = self._project((y - self.v0)[:, None])[:, 0]
        return self.D.T @ self.D, self.D.T @ e, float(e @ e)

    def sq(self, q, u, w):
        """점마다 ‖q − R c(u, w)‖² [V²]. q 는 한 줄이거나 점마다 한 줄."""
        e = q - self.basis.weights(u, w) @ self.R.T
        return np.einsum("ij,ij->i", e, e)

    def beta(self, Y, u, w):
        """군더더기 추정값 (N × 회귀자 수): 자료 열마다 (u, w) 에서 닫힌 꼴."""
        E = Y - self.v0[:, None] - self._raw @ self.basis.weights(u, w).T
        return np.linalg.lstsq(self.X, E, rcond=None)[0].T

    def derivs(self, ax, a, b, q, s2):
        """f = ‖q − p‖² / σ² 와 안 변수 b 에 대한 1 · 2 차 도함수."""
        u, w = ax.uw(a, b)
        du, dw = ax.slope(a)
        B, P = self.basis.bu, self.basis.bw
        b0, b1, b2 = B(u), B(u, 1) * du[:, None], B(u, 2) * (du * du)[:, None]
        p0, p1, p2 = P(w), P(w, 1) * dw[:, None], P(w, 2) * (dw * dw)[:, None]

        def kr(x, y):
            return (x[:, :, None] * y[:, None, :]).reshape(x.shape[0], -1)
        Rt = self.R.T
        e = q - kr(b0, p0) @ Rt
        d1 = (kr(b1, p0) + kr(b0, p1)) @ Rt
        d2 = (kr(b2, p0) + 2.0 * kr(b1, p1) + kr(b0, p2)) @ Rt
        dot = lambda x, y: np.einsum("ij,ij->i", x, y)        # noqa: E731
        return dot(e, e) / s2, -2.0 * dot(e, d1) / s2, 2.0 * (dot(d1, d1) - dot(e, d2)) / s2

    def crb(self, u: float, w: float, sigma: float) -> float:
        """대리의 국소 Fisher 정보 (군더더기는 사영으로 이미 프로파일) → s 의 표준편차 (델타법). 참고 전용."""
        J = np.column_stack([self.basis.weights(u, w, 1, 0)[0] @ self.R.T, self.basis.weights(u, w, 0, 1)[0] @ self.R.T]) / sigma
        try:
            C = np.linalg.inv(J.T @ J)
        except np.linalg.LinAlgError:
            return float("nan")
        g = np.array([1.0 / w, -u / w ** 2])
        v = float(g @ C @ g)
        return float(np.sqrt(v)) if np.isfinite(v) and v >= 0 else float("nan")


# -------------------------------------------------------------------------------------------- 안 변수의 최소화 (도함수 · 안전장치)
def inner_min(U: Unit, ax, a, b, lo, hi, q, s2, *, open_ends: bool):
    """점마다 b ∈ [lo, hi] 에서 f 의 국소 최소. 뉴턴 걸음이 구간을 벗어나면 이분 (open_ends 면 상자 끝을 먼저 본다).
    반환: b* · f* · 끝내 수렴하지 못한 점의 표시."""
    b, lo, hi = b.copy(), lo.copy(), hi.copy()
    n = b.size
    best_b, best_f, bad = b.copy(), np.full(n, np.inf), np.zeros(n, bool)
    seen_lo, seen_hi = np.full(n, not open_ends), np.full(n, not open_ends)
    act = np.arange(n)
    for _ in range(90):
        x = b[act]
        f, g, h = U.derivs(ax, a[act], x, q[act], s2[act])
        up = f < best_f[act]
        best_f[act[up]], best_b[act[up]] = f[up], x[up]
        l, r = lo[act], hi[act]
        done = ((h > 0) & (g * g <= 2.0 * _TINY * h)) | ((x <= l) & (g >= 0)) | ((x >= r) & (g <= 0)) | (r - l <= 4e-16)
        l, r = np.where(g > 0, l, x), np.where(g > 0, x, r)   # 기울기 부호로 구간을 좁힌다
        with np.errstate(divide="ignore", invalid="ignore"):
            t = np.where(h > 0, x - g / h, np.where(g > 0, -np.inf, np.inf))
        out_l, out_r = t <= l, t >= r
        go_l, go_r = out_l & ~seen_lo[act], out_r & ~seen_hi[act]
        t = np.where(out_l | out_r, 0.5 * (l + r), t)
        t = np.where(go_l, l, np.where(go_r, r, t))
        seen_lo[act[go_l]] = True
        seen_hi[act[go_r]] = True
        lo[act], hi[act], b[act] = l, r, t
        act = act[~done]
        if act.size == 0:
            break
    bad[act] = True
    return best_b, best_f, bad


def scan(U: Unit, ax, q):
    """격자에서 바깥 점마다 가장 낮은 안 격자점의 번호 (바깥 × N)."""
    b, C = _scan_weights(U.basis, ax)
    if ax not in U._scanned:
        P = C @ U.R.T
        U._scanned[ax] = (P, np.einsum("ij,ij->i", P, P))
    P, pp = U._scanned[ax]
    out = np.empty((ax.grid.size, q.shape[0]), int)
    for i in range(0, q.shape[0], 40):
        F = pp[:, None] - 2.0 * (P @ q[i:i + 40].T)
        out[:, i:i + 40] = np.argmin(F.reshape(ax.grid.size, ax.nt, -1), axis=1)
    return b, out


def profile(U: Unit, ax, q, s2):
    """바깥 격자점마다 안 변수를 최소화한 값 (N × 바깥) · 그 자리 · 수렴 못 한 수 (N)."""
    b, j = scan(U, ax, q)
    G, N_ = ax.grid.size, q.shape[0]
    vals, bs, bad = np.empty((N_, G)), np.empty((N_, G)), np.zeros(N_, int)
    ig = np.arange(G)
    for i in range(0, N_, 8):
        k = np.arange(i, min(i + 8, N_))
        jj = j[:, k].T.ravel()
        row = np.tile(ig, k.size)
        idx = np.repeat(k, G)
        x, f, nb = inner_min(U, ax, ax.grid[row], b[row, jj], b[row, np.maximum(jj - 1, 0)], b[row, np.minimum(jj + 1, ax.nt - 1)],
                             q[idx], s2[idx], open_ends=False)
        vals[k], bs[k] = f.reshape(k.size, G), x.reshape(k.size, G)
        bad[k] = nb.reshape(k.size, G).sum(axis=1)
    return vals, bs, bad


def _outer_eval(U, ax, q, s2, bs):
    """아무 바깥 값에서나 부를 수 있는 프로파일: fun(k, a) → f. 안 변수는 이웃 두 격자점의 해를 이은 점에서 출발하고, 두 해가 멀면 (안쪽 훑기 두 칸 넘게 —
    한 칸 안에서 가장 낮은 골이 바뀔 수 있다) 두 해에서도 저마다 출발해 가장 낮은 것을 고른다."""
    def fun(k, a, full=False):
        t = np.clip((a - ax.grid[0]) / (ax.grid[1] - ax.grid[0]), 0, ax.grid.size - 1)
        i = np.minimum(t.astype(int), ax.grid.size - 2)
        lo, hi = ax.rng(a)
        ends = np.clip(bs[k, i], lo, hi), np.clip(bs[k, i + 1], lo, hi)
        b, f, bad = inner_min(U, ax, a, np.clip(bs[k, i] + (t - i) * (bs[k, i + 1] - bs[k, i]), lo, hi), lo, hi, q[k], s2[k], open_ends=True)
        m = np.flatnonzero(np.abs(bs[k, i + 1] - bs[k, i]) > 2.0 * (hi - lo) / (ax.nt - 1))
        for b0 in ends if m.size else ():
            b1, f1, bad1 = inner_min(U, ax, a[m], b0[m], lo[m], hi[m], q[k[m]], s2[k[m]], open_ends=True)
            up = f1 < f[m]
            b[m[up]], f[m[up]], bad[m[up]] = b1[up], f1[up], bad1[up]
        return (f, b, bad) if full else f
    return fun


# -------------------------------------------------------------------------------------------- 바깥 변수의 최소 · 구간
def local_minima(vals, kmax: int = 8):
    """격자 국소 최소 (자료 번호, 격자 번호) — 자료마다 낮은 것부터 kmax 개까지."""
    v = np.pad(vals, ((0, 0), (1, 1)), constant_values=np.inf)
    k, j = np.nonzero((v[:, 1:-1] <= v[:, :-2]) & (v[:, 1:-1] < v[:, 2:]))
    keep = []
    for n in range(vals.shape[0]):
        m = np.flatnonzero(k == n)
        keep.append(m[np.argsort(vals[n, j[m]], kind="stable")[:kmax]])
    m = np.concatenate(keep)
    return k[m], j[m]


def refine_minima(fun, grid, vals):
    """국소 최소마다 [앞 칸, 뒤 칸] 에서 황금 분할 → (자료 번호, 바깥 값, f)."""
    k, j = local_minima(vals)
    a, d = grid[np.maximum(j - 1, 0)], grid[np.minimum(j + 1, grid.size - 1)]
    r = (np.sqrt(5.0) - 1.0) / 2.0
    b, c = d - r * (d - a), a + r * (d - a)
    fb, fc = fun(k, b), fun(k, c)
    bx, bf = grid[j].copy(), vals[k, j].copy()
    for _ in range(44):
        left = fb < fc
        a, d = np.where(left, a, b), np.where(left, c, d)
        nb, nc = np.where(left, d - r * (d - a), c), np.where(left, b, a + r * (d - a))
        fn = fun(k, np.where(left, nb, nc))
        fb, fc = np.where(left, fn, fc), np.where(left, fb, fn)
        b, c = nb, nc
        for x, f in ((b, fb), (c, fc)):
            up = f < bf
            bx, bf = np.where(up, x, bx), np.where(up, f, bf)
    return k, bx, bf


def find_roots(fun, k, a, fa, b, fb, thr, f0, itmax: int = 80):
    """fun(k, x) = thr 의 근을 [a 안, b 밖] 에서. 제곱근 눈금 (포물선이면 한 걸음) 의 할선 + 이분 안전장치."""
    h = lambda f: np.sqrt(np.maximum(f - f0, 0.0)) - np.sqrt(np.maximum(thr - f0, 0.0))        # noqa: E731
    a, b, ha, hb = a.copy(), b.copy(), h(fa), h(fb)
    x, act = 0.5 * (a + b), np.arange(a.size)
    width = np.abs(b - a)
    x = np.where(ha == 0, a, x)
    act = act[ha[act] != 0]
    for it in range(itmax):
        if act.size == 0:
            break
        A, Bb, Ha, Hb = a[act], b[act], ha[act], hb[act]
        t = A - Ha * (Bb - A) / (Hb - Ha)
        slow = np.abs(Bb - A) > 0.5 * width[act]
        t = np.where((it % 3 == 2) & slow, 0.5 * (A + Bb), t)
        if it % 3 == 2:
            width[act] = np.abs(Bb - A)
        f = fun(k[act], t)
        ht = np.sqrt(np.maximum(f - f0[act], 0.0)) - np.sqrt(np.maximum(thr[act] - f0[act], 0.0))
        ins = f <= thr[act]
        a[act], ha[act] = np.where(ins, t, A), np.where(ins, ht, Ha)
        b[act], hb[act] = np.where(ins, Bb, t), np.where(ins, Hb, ht)
        x[act] = t
        done = (np.abs(f - thr[act]) <= 1e-9 * np.maximum(1.0, thr[act] - f0[act])) | (np.abs(b[act] - a[act]) <= 1e-14)
        act = act[~done]
    return x


def near_sets(xs, fs, thr, f0, fun) -> list:
    """자료마다 · 문턱마다 {x : f(x) ≤ 문턱} 의 조각 — 끝은 부호가 바뀌는 칸에서 근 찾기 · 상자 끝에 닿으면 표시.
    xs[k] = 격자 + 다듬은 국소 최소 (오름차순) · fs[k] = 그 값 · thr (N × T) · f0 = 전역 최소 (N)."""
    out = [[None] * thr.shape[1] for _ in xs]
    todo = []
    for k, (x, f) in enumerate(zip(xs, fs)):
        for t in range(thr.shape[1]):
            i = np.flatnonzero(f <= thr[k, t])
            rec = {"pieces": [], "wall_lo": False, "wall_hi": False}
            out[k][t] = rec
            if i.size == 0:
                continue
            cut = np.flatnonzero(np.diff(i) > 1)
            for i0, i1 in zip(np.r_[i[0], i[cut + 1]], np.r_[i[cut], i[-1]]):
                rec["pieces"].append([float(x[i0]), float(x[i1])])
                p = rec["pieces"][-1]
                if i0 == 0:
                    rec["wall_lo"] = True
                else:
                    todo.append((k, t, p, 0, x[i0], f[i0], x[i0 - 1], f[i0 - 1]))
                if i1 == x.size - 1:
                    rec["wall_hi"] = True
                else:
                    todo.append((k, t, p, 1, x[i1], f[i1], x[i1 + 1], f[i1 + 1]))
    if todo:
        k, t = np.array([r[0] for r in todo]), np.array([r[1] for r in todo])
        a, fa, b, fb = (np.array([r[c] for r in todo], float) for c in (4, 5, 6, 7))
        x = find_roots(fun, k, a, fa, b, fb, thr[k, t], f0[k])
        for r, v in zip(todo, x):
            r[2][r[3]] = float(v)
    for recs in out:
        for rec in recs:
            rec["pieces"] = [tuple(p) for p in rec["pieces"]]
    return out


def overlap01(pieces) -> float:
    return W.overlap(pieces, 0.0, 1.0)


def touches(end_vals, chi2_min):
    """2 차원 95 % 집합이 w 마디 끝에 닿는가 (§12-6 의 8): min_u χ²(u, w 끝) ≤ χ²_min + 5.99."""
    return np.asarray(end_vals) <= chi2_min + CHI2


FIELDS = ("chi2_min", "s_hat", "w_hat", "W_s", "W_s2", "W_j1", "n_pieces", "lo", "hi", "wall", "lam_K", "lam_A", "chi2_true", "cover",
          "w_lo", "w_hi", "W_w", "W_w2", "touch_lo", "touch_hi", "dR0", "dV0", "axis_gap", "n_bad")


def _augment(grid, vals, k, x, f, extra=None):
    """격자 + 다듬은 국소 최소 (+ 다른 축에서 온 최소) 를 자료마다 오름차순으로."""
    xs, fs = [], []
    for n in range(vals.shape[0]):
        m = k == n
        gx, gf = np.r_[grid, x[m]], np.r_[vals[n], f[m]]
        if extra is not None:
            gx, gf = np.r_[gx, extra[0][n]], np.r_[gf, extra[1][n]]
        o = np.lexsort((gf, gx))
        gx, gf = gx[o], gf[o]
        u = np.r_[True, np.diff(gx) > 0]                      # 같은 자리는 낮은 값 하나만
        xs.append(gx[u])
        fs.append(gf[u])
    return xs, fs


def fit_block(U: Unit, Y, sig, *, s_true=None, keep: bool = False) -> dict:
    """자료 열마다 §2-7 의 지표. χ² 는 대리로 설명할 수 없는 몫까지 넣은 온전한 값이다."""
    sig = np.asarray(sig, float)
    s2 = sig ** 2
    q, rp2 = U.reduce(Y)
    off = rp2 / s2
    n = q.shape[0]
    # 분할 축 — χ²_prof(s)
    vS, bS, badS = profile(U, AX_S, q, s2)
    funS = _outer_eval(U, AX_S, q, s2, bS)
    kS, xS, fS = refine_minima(funS, S_GRID, vS)
    f0, sh = np.full(n, np.inf), np.empty(n)
    for k, x, f in zip(kS, xS, fS):
        if f < f0[k]:
            f0[k], sh[k] = f, x
    _, wh, bad1 = funS(np.arange(n), sh, full=True)
    thr = np.column_stack([f0 + CHI1, f0 + CHI2, (f0 + off) * (1.0 + J_TOL) ** 2 - off])
    xs, fs = _augment(S_GRID, vS, kS, xS, fS)
    I = near_sets(xs, fs, thr, f0, funS)
    # 곱 축 — min_u χ²(u, w)
    vW, bW, badW = profile(U, AX_W, q, s2)
    funW = _outer_eval(U, AX_W, q, s2, bW)
    kW, xW, fW = refine_minima(funW, W_GRID, vW)
    fw0 = np.array([fW[kW == k].min() for k in range(n)])
    xs, fs = _augment(W_GRID, vW, kW, xW, fW, extra=(wh, f0))
    IW = near_sets(xs, fs, thr[:, :2], f0, funW)
    b = U.beta(Y, sh * wh, wh)
    nan = np.full(n, np.nan)
    if s_true is None:
        ct = nan
    else:
        ct = vS[np.arange(n), np.round((np.asarray(s_true) + 1.0) * 200).astype(int)]
    o = {"chi2_min": f0 + off, "s_hat": sh, "w_hat": wh,
         "W_s": np.array([overlap01(r[0]["pieces"]) for r in I]), "W_s2": np.array([overlap01(r[1]["pieces"]) for r in I]),
         "W_j1": np.array([overlap01(r[2]["pieces"]) for r in I]), "n_pieces": np.array([float(len(r[0]["pieces"])) for r in I]),
         "lo": np.array([r[0]["pieces"][0][0] for r in I]), "hi": np.array([r[0]["pieces"][-1][1] for r in I]),
         "wall": np.array([float(r[0]["wall_lo"]) + 2.0 * float(r[0]["wall_hi"]) for r in I]),
         "lam_K": vS[:, 200] - f0, "lam_A": vS[:, 400] - f0, "chi2_true": ct + off, "cover": ct - f0 <= CHI1,
         "w_lo": np.array([r[0]["pieces"][0][0] for r in IW]), "w_hi": np.array([r[0]["pieces"][-1][1] for r in IW]),
         "W_w": np.array([sum(h - l for l, h in r[0]["pieces"]) for r in IW]), "W_w2": np.array([sum(h - l for l, h in r[1]["pieces"]) for r in IW]),
         "touch_lo": touches(vW[:, 0], f0), "touch_hi": touches(vW[:, -1], f0),
         "dR0": b[:, 0] if b.shape[1] > 0 else nan, "dV0": b[:, 1] if b.shape[1] > 1 else nan,
         "axis_gap": fw0 - f0, "n_bad": badS + badW + bad1}
    if keep:
        o["prof_s"], o["prof_w"] = vS + off[:, None], vW + off[:, None]
        o["pieces"] = [r[0]["pieces"] for r in I]
    return o


# -------------------------------------------------------------------------------------------- 다중 시작 국소 적합 (Nelder–Mead)
class Scalar:
    """(u, w) 한 점의 ‖q − p‖² / σ² 를 빠르게 — 대리는 마디 칸마다 두 변수 3 차 다항식이므로 계수 16 개를 미리 만든다."""

    def __init__(self, U: Unit, q, sigma: float):
        B = U.basis
        cu, cw = B._bu.c, B._bw.c                             # (4, 칸, 마디) · 높은 차수부터
        T = U.R.reshape(U.R.shape[0], B.u.size, B.w.size)
        self.A = np.einsum("mij,aki,blj->klabm", T, cu[::-1], cw[::-1]).reshape(B.u.size - 1, B.w.size - 1, 16, -1) / sigma
        self.q = np.asarray(q, float) / sigma
        self.u, self.w = B.u.tolist(), B.w.tolist()
        self.iu, self.iw = 1.0 / (B.u[1] - B.u[0]), 1.0 / (B.w[1] - B.w[0])

    def __call__(self, x):
        u, w = float(x[0]), float(x[1])
        i = min(max(int((u - self.u[0]) * self.iu), 0), len(self.u) - 2)
        j = min(max(int((w - self.w[0]) * self.iw), 0), len(self.w) - 2)
        a, b = u - self.u[i], w - self.w[j]
        a2, b2 = a * a, b * b
        a3, b3 = a2 * a, b2 * b
        r = self.q - np.array([1.0, b, b2, b3, a, a * b, a * b2, a * b3, a2, a2 * b, a2 * b2, a2 * b3, a3, a3 * b, a3 * b2, a3 * b3]) @ self.A[i, j]
        return float(r @ r)


def multistart(f: Scalar, seed: int, n: int = 8) -> list:
    """시작점 n = 상자 안 라틴 초입방 · warm start 없음 (truth 도 프로파일의 해도 쓰지 않는다)."""
    rows = []
    for i, x0 in enumerate(W.lhs(n, BOX_LO, BOX_HI, seed)):
        r = minimize(f, x0, method="Nelder-Mead", bounds=list(zip(BOX_LO, BOX_HI)), options=NM)
        rows.append({"i": i, "warm": False, "start": x0.tolist(), "chi2": float(r.fun), "coord": [float(r.x[0] / r.x[1])],
                     "x": [float(r.x[0]), float(r.x[1])], "nfev": int(r.nfev)})
    return rows


def classify(rows) -> dict:
    return W.classify_multistart(rows, spread_tol=SPREAD * (1.0 + 1e-9))


def reached(s_nm: float, chi_nm: float, s_prof: float, chi_prof: float) -> bool:
    """§2-7 '실제 적합의 도달' — 자리 0.01 이내 · χ² 차 0.01 이내 (반올림 몫 1e-9)."""
    return bool(abs(s_nm - s_prof) <= REACH + 1e-9 and chi_nm - chi_prof <= REACH + 1e-9)


# -------------------------------------------------------------------------------------------- 마디 파일 → 셀 하나
def load_group(out, shape: str, Wa: float, grid: str = "std") -> dict:
    """마디 V (마디 × 12 × n_t) 를 기저의 차례로 · truth 넷의 정확한 해. 파일이 하나라도 없으면 멈춘다."""
    out = Path(out)
    B = N.Basis(*N.grid_axes(grid))
    V, npl = [], set()
    for u in B.u:
        for w in B.w:
            z = np.load(out / "nodes" / f"{N.node_name(shape, Wa, float(u), float(w))}.npz")
            V.append(z["V"])
            npl.add(int(z["n_pulse"]))
    V = np.array(V)
    if npl != {NT_PULSE} or not np.all(np.isfinite(V)):
        raise ValueError("마디의 n_pulse 가 다르거나 비유한 값이 있다")
    truth = {}
    for t in K.TRUTHS:
        u, w = K.truth_uw(t)
        f = f"{N.node_name(shape, Wa, u, w)}.npz"
        p = out / "nodes" / f if (out / "nodes" / f).exists() else out / "check" / f
        truth[t] = np.load(p)["V"]
    return {"shape": shape, "Wa": Wa, "grid": grid, "basis": B, "V": V, "n_pulse": npl.pop(), "truth": truth}


def current(p: int) -> float:
    _, amp, sgn = K.PULSES[p]
    return float(cg.reg(N.SPK)["pulse_I_A"][amp + sgn])


def units(g: dict, p: int, dt: float, panels=K.PANELS):
    idx, i_t = sampling(dt, g["n_pulse"], current(p))
    Vn = g["V"][:, p][:, idx]
    return idx, i_t, {k: Unit(Vn, i_t, k, g["basis"]) for k in panels}


def fit_task(g: dict, p: int, d: int, *, truths=K.TRUTHS, panels=K.PANELS) -> dict:
    """펄스 p · Δt 번호 d 의 본 적합: 지표마다 (truth × σ × 판 × 실현) 배열 + CRB (truth × σ × 판)."""
    dt = K.DTS[d]
    idx, _, us = units(g, p, dt, panels)
    cell = K.cell_name(g["shape"], g["Wa"], K.PULSES[p])
    blocks = [data_block(g["truth"][t][p][idx], t, cell, dt) for t in truths]
    Y, sig = np.column_stack([b[0] for b in blocks]), np.concatenate([b[1] for b in blocks])
    st = np.repeat([K.s_true(t) if t in K.TRUTHS else np.nan for t in truths], len(K.SIGS) * K.M)
    shp = (len(truths), len(K.SIGS), len(panels), K.M)
    out = {f: np.empty(shp) for f in FIELDS}
    out["crb"] = np.empty(shp[:3])
    for j, pn in enumerate(panels):
        o = fit_block(us[pn], Y, sig, s_true=st if np.all(np.isfinite(st)) else None)
        for f in FIELDS:
            out[f][:, :, j] = np.asarray(o[f], float).reshape(len(truths), len(K.SIGS), K.M)
        for i, t in enumerate(truths):
            u, w = K.truth_uw(t) if t in K.TRUTHS else (np.nan, np.nan)
            for s, sg in enumerate(K.SIGS):
                out["crb"][i, s, j] = us[pn].crb(u, w, sg) if np.isfinite(u) else np.nan
    return out


def mis_task(g: dict, p: int, d: int, V_mis: dict) -> dict:
    """§2-10 의 M2 · M1 truth 를 같은 대리로 맞춘다 (판정 없음). 잡음 열쇠의 truth 자리는 'M2' · 'M1'."""
    return fit_task(dict(g, truth=V_mis), p, d, truths=("M2", "M1"))


def _ms_seed(truth, cell, dt, sigma, m) -> int:
    return tr.seed_for(K.noise_key(truth, cell, dt, sigma, m) + "|ms")


def ms_task(g: dict, p: int, d: int, prof: dict, *, two_way: bool) -> dict:
    """N1 의 다중 시작 (truth × σ × 실현) 과 — 실현 0 · σ_V 1 mV 에서 — 두 갈래 폭 대조."""
    dt = K.DTS[d]
    idx, _, us = units(g, p, dt, ("N1",))
    U, jp = us["N1"], K.PANELS.index("N1")
    cell = K.cell_name(g["shape"], g["Wa"], K.PULSES[p])
    shp = (len(K.TRUTHS), len(K.SIGS), K.M)
    names = ("cls", "n_near", "spread", "chi2", "s", "w", "reached", "nfev_med", "nfev_max", "below")
    out = {f: np.empty(shp) for f in names}
    tw = []
    code = {"unique_min": 0, "flat_valley": 1, "multimodal": 2, "other": 3}
    for i, t in enumerate(K.TRUTHS):
        Y, sig, ms = data_block(g["truth"][t][p][idx], t, cell, dt)
        q, rp2 = U.reduce(Y)
        for c in range(Y.shape[1]):
            s, m = K.SIGS.index(sig[c]), int(ms[c])
            f = Scalar(U, q[c], sig[c])
            rows = multistart(f, _ms_seed(t, cell, dt, sig[c], m))
            k = classify(rows)
            best = min(rows, key=lambda r: r["chi2"])
            off = rp2[c] / sig[c] ** 2
            cp, sp = prof["chi2_min"][i, s, jp, m], prof["s_hat"][i, s, jp, m]
            nf = [r["nfev"] for r in rows]
            for f_, v in zip(names, (code[k["cls"]], k["n_near"], k["spread_near"], best["chi2"] + off, best["coord"][0], best["x"][1],
                                     reached(best["coord"][0], best["chi2"] + off, sp, cp), np.median(nf), max(nf), cp - (best["chi2"] + off))):
                out[f_][i, s, m] = v
            if two_way and m == 0 and sig[c] == 1e-3:
                x0 = np.array([sp * prof["w_hat"][i, s, jp, m], prof["w_hat"][i, s, jp, m]])
                rec = {"truth": t, "cell": cell, "dt": dt, "lo": prof["lo"][i, s, jp, m], "hi": prof["hi"][i, s, jp, m]}
                seeds = [np.array(r["x"]) for r in sorted(rows, key=lambda r: r["chi2"])]
                try:
                    z = W.two_way_width(lambda x: f(x) + off, lambda x: x[0] / x[1], np.clip(x0, BOX_LO, BOX_HI), cp, CHI1, BOX_LO, BOX_HI,
                                        seeds=seeds, seed=_ms_seed(t, cell, dt, sig[c], m) % 100000)
                    rec.update({"tw_lo": z["min"], "tw_hi": z["max"], "a_span": z["a"]["span"], "b_span": z["b"]["span"], "error": ""})
                except RuntimeError as e:
                    rec.update({"tw_lo": np.nan, "tw_hi": np.nan, "a_span": np.nan, "b_span": np.nan, "error": str(e)[:160]})
                tw.append(rec)
    out["two_way"] = tw
    return out


# -------------------------------------------------------------------------------------------- 잡음 0 점검 (S10 · ②(a) · S11 · ②(b)′ 의 z)
def s10_rows(out, g: dict, grid: str) -> list:
    """확인점마다 · 펄스마다 ‖V_정확 − V_대리‖² / (0.1 mV)² (Δt 0.1 ms 표본 · 군더더기를 빼지 않은 전압 차 그대로)."""
    rows = []
    for u, w in N.checkpoints(grid):
        V = np.load(Path(out) / "check" / f"{N.node_name(g['shape'], g['Wa'], u, w)}.npz")["V"]
        c = g["basis"].weights(u, w)[0]
        for p in range(len(K.PULSES)):
            idx, _ = sampling(1e-4, g["n_pulse"], 1.0)
            e = V[p][idx] - c @ g["V"][:, p][:, idx]
            rows.append({"shape": g["shape"], "Wa": g["Wa"], "u": u, "w": w, "pulse": p, "err": float(e @ e) / 1e-8, "max_abs_V": float(np.max(np.abs(e)))})
    return rows


def noise_free(g: dict, p: int, d: int, V_by_name: dict, *, panels=K.PANELS) -> list:
    """잡음 0 자료 (이름 → 12 × n_t 전압) 를 대리로 맞춘 결과 — σ_V 는 가중으로만 쓴다."""
    dt = K.DTS[d]
    idx, _, us = units(g, p, dt, panels)
    names = list(V_by_name)
    Y = np.column_stack([V_by_name[k][p][idx] for k in names for _ in K.SIGS])
    sig = np.tile(K.SIGS, len(names))
    st = np.repeat([K.s_true(k.split("/")[-1]) for k in names], len(K.SIGS))
    rows = []
    for pn in panels:
        o = fit_block(us[pn], Y, sig, s_true=st)
        for c in range(Y.shape[1]):
            rows.append({"name": names[c // len(K.SIGS)], "s_true": float(st[c]), "pulse": p, "dt": dt, "sigma": float(sig[c]), "panel": pn,
                         **{f: float(o[f][c]) for f in ("s_hat", "w_hat", "chi2_min", "chi2_true", "lam_K", "lam_A", "lo", "hi", "W_s", "n_bad")}})
    return rows


LOGF5 = np.log(2.0) * np.array([-1.5, -1.25, -1.0, -0.75, -0.5])


def node_z(g: dict, p: int, dt: float, sigma: float, panel: str) -> float:
    """규칙 ②(b)′: C2 자신의 A 선 (u = w) · K 선 (u = 0) 다섯 마디로 c1_observe.z_cell (f = 0.5 = 셋째 마디). N0 ↔ 'ΔR0 없음' · N1 ↔ '자유'."""
    B = g["basis"]
    idx, i_t = sampling(dt, g["n_pulse"], current(p))
    at = lambda u, w: g["V"][int(np.flatnonzero(B.u == u)[0]) * B.w.size + int(np.flatnonzero(B.w == w)[0]), p][idx]          # noqa: E731
    ws = (-1.5, -1.25, -1.0, -0.75, -0.5)
    return ob.z_cell(np.array([at(w, w) for w in ws]), np.array([at(0.0, w) for w in ws]), LOGF5, idx=2, i_t=i_t, sigma=sigma,
                     dR0={"N0": "none", "N1": "free"}[panel])


# -------------------------------------------------------------------------------------------- 구동 (셀 × 펄스 × Δt 의 과제를 4 병렬로)
_G = {}


def _init_groups(out, grid, mis=False):
    for sh, wa in K.GROUPS:
        _G[(sh, wa)] = load_group(out, sh, wa, grid)
        if mis:
            _G[(sh, wa)]["mis"] = {k: np.load(Path(out) / "mis" / f"{k}_{sh}_Wa{wa:g}.npz")["V"] for k in ("M2", "M1")}


def _paths(root, kind, sh, wa, p, d):
    return Path(root) / kind / f"{sh}_Wa{wa:g}_p{p:02d}_d{d}.npz"


def _work(job):
    kind, root, sh, wa, p, d = job
    dst = _paths(root, kind, sh, wa, p, d)
    if dst.exists():
        return 0.0, True
    if N.budget_left() < N.TIME_MIN or N.disk_free(root) < N.DISK_MIN:
        return 0.0, False
    t0 = time.time()
    g = _G[(sh, wa)]
    if kind == "prof":
        r = fit_task(g, p, d)
    elif kind == "mis":
        r = mis_task(g, p, d, g["mis"])
    elif kind == "ms":
        z = np.load(_paths(root, "prof", sh, wa, p, d))
        r = ms_task(g, p, d, {k: z[k] for k in ("chi2_min", "s_hat", "w_hat", "lo", "hi")}, two_way=d in (0, 1, 3))
        r["two_way"] = np.array([[t["truth"], t["cell"], repr(t["dt"]), *(repr(float(t[k])) for k in ("lo", "hi", "tw_lo", "tw_hi", "a_span", "b_span")), t["error"]]
                                 for t in r["two_way"]] or np.empty((0, 10)), dtype=str)
    else:
        raise ValueError(kind)
    r["elapsed_s"] = time.time() - t0
    tmp = dst.with_suffix(".tmp.npz")
    np.savez_compressed(tmp, **r)
    os.replace(tmp, dst)
    return time.time() - t0, True


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("prof", "ms", "mis"))
    ap.add_argument("--nodes", required=True, help="마디 · 확인점 폴더의 부모")
    ap.add_argument("--out", required=True)
    ap.add_argument("--grid", default="std")
    ap.add_argument("--jobs", type=int, default=4)
    a = ap.parse_args(argv)
    (Path(a.out) / a.cmd).mkdir(parents=True, exist_ok=True)
    _init_groups(a.nodes, a.grid, mis=a.cmd == "mis")
    for ax in (AX_S, AX_W):
        _scan_weights(next(iter(_G.values()))["basis"], ax)
    jobs = [(a.cmd, a.out, sh, wa, p, d) for d in range(len(K.DTS)) for p in range(len(K.PULSES)) for sh, wa in K.GROUPS]
    t0, n = time.time(), 0
    with get_context("fork").Pool(a.jobs) as pool:
        for sec, ok in pool.imap_unordered(_work, jobs):
            if not ok:
                print(f"STOP ⑦ (벽시계 · 디스크) — 끝난 과제 {n} / {len(jobs)}", flush=True)
                pool.terminate()
                return 4
            n += 1
            if n % 24 == 0:
                print(f"{a.cmd}: 과제 {n} / {len(jobs)} · {time.time() - t0:.0f} s", flush=True)
    return 0


if __name__ == "__main__":
    rc = main()
    sys.exit(mg.rusage_exit_hook() or rc)
