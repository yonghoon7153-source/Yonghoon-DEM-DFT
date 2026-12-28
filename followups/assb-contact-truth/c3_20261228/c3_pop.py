"""C3 입자 집단 반쪽전지 — PyBaMM 26.8 의 식 언어로 직접 적은 작은 모형 (두께 방향 · 이중층 없음). 설계서 DESIGN_C3_v1.md §1-2 · §1-4 · 부록 A. 진단 전용 · 인용 금지.
무리 p 마다: 구 확산 (반지름 r/R 로 정규화) · j_p = 2 f_p i0(x_s) sinh(eta_p/2V_T) · eta_p + r_p j_p + U(x_s) = phi · 묶음 Σ w_p (R_ref/R_p) j_p = i.
부호: 충전이 +. 전류는 1C (활물질 전체 기준) 의 배수, 전하 q 는 이상 용량 W 의 배수, 시간은 초."""
from __future__ import annotations

import functools
import math
import sys
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np
import pybamm
from scipy.optimize import brentq

import c3_ledger as L

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "c1_20261124"))
import c1_truth as tr  # noqa: E402

pybamm.set_logging_level("ERROR")
H, VT = 3600.0, tr.VT
A_L = 3 * tr.EPS_CAM0 * tr.L_PE / tr.R_P                          # 전극 면적당 입자 표면적 (기준 반지름 · 활물질 전체)
I1C = float(L.REG["I_1C_A"]) / (tr.AREA * A_L)                    # 1C 의 입자 표면적당 전류 [A m-2]
C_X = tr.F * tr.C_MAX * tr.R_P / 3                                # 조성 1 을 바꾸는 전하 (입자 표면적당) [C m-2]
K0 = float(tr.base_inputs(shape="G05", Wa=10.0, x_mid=float(L.REG["x_mid"]))["k0"])
T_CAP = 200 * H                                                   # 끝나지 않는 구간은 해법 실패로 센다 (§12-2 의 13)
STRETCH = 4.0
SOLVER = {"dt_init": 1e-9, "max_error_test_failures": 50}        # 끊겨 있던 무리에 1 V 안팎이 걸린 채 붙이기 시작하면 해법이 고른 첫 걸음 (~1e-7 s) 이 너무 크다


class Failed(RuntimeError):
    """해법 실패 (끝나지 않음 포함)"""


@dataclass(frozen=True)
class Group:
    """무리 하나: w 몫 · x 조성 (한 값 또는 반경 분포) · R · D 는 기준의 배수 · f 접촉 면적 배율 (0 = 끊김) · r 직렬 저항 [Ω m2, 입자 표면적 기준]"""
    w: float
    x: object
    R: float = 1.0
    D: float = 1.0
    f: float = 1.0
    r: float = 0.0


def i0(x):
    """교환전류 — PyBaMM 26.8 이 다듬은 꼴 y (y^2 + δ^2)^(-1/4), y = x (1 - x)"""
    y = x * (1 - x)
    return K0 * y * (y * y + tr.REG_DELTA ** 2) ** -0.25


def area_ratio(R: float) -> float:
    """비표면적의 배수 a_p/a — 반지름에 반비례"""
    return 1.0 / R


def surface_j(d: float, k: float, r: float) -> float:
    """j = k sinh[(d - r j)/2V_T] 의 근 (k = 2 f i0). eta = d - r j 로 놓은 볼록한 식을 바깥쪽에서 뉴턴으로 — 한쪽으로만 다가가 늘 닿는다."""
    if k == 0.0 or d == 0.0:
        return 0.0
    s, d = math.copysign(1.0, d), abs(d)
    if r == 0.0:
        return s * k * math.sinh(d / (2 * VT))
    e = d
    for _ in range(200):
        a = e / (2 * VT)
        step = (e + r * k * math.sinh(a) - d) / (1 + r * k * math.cosh(a) / (2 * VT))
        e -= step
        if abs(step) <= 1e-17 + 1e-16 * d:
            break
    e = min(max(e, 0.0), d)
    j1, j2 = k * math.sinh(e / (2 * VT)), (d - e) / r                # 저항이 거의 다 먹으면 둘째가, 아니면 첫째가 정확하다
    return s * min((j1, j2), key=lambda j: abs(r * j + 2 * VT * math.asinh(j / k) - d))


# ------------------------------------------------------------------------------------------------ 격자
def _submesh():
    return pybamm.MeshGenerator(pybamm.Exponential1DSubMesh, submesh_params={"side": "right", "stretch": STRETCH})


@functools.lru_cache(maxsize=None)
def grid(npts: int) -> dict:
    m = model(1, npts, 1e-9)["mesh"]["particle 0"]
    e = np.asarray(m.edges)
    v = e[1:] ** 3 - e[:-1] ** 3
    return {"r": np.asarray(m.nodes), "vol": v / v.sum()}


def mean(x) -> float:
    return float(x) if np.isscalar(x) else float(np.dot(grid(len(x))["vol"], x))


def surf(x):
    """표면 값 — 유한 부피법의 직선 외삽 (모형이 쓰는 것과 같음). 2 차원이면 열마다."""
    if np.isscalar(x):
        return float(x)
    r = grid(len(x))["r"]
    return x[-1] + (1 - r[-1]) / (r[-1] - r[-2]) * (x[-1] - x[-2])


# ------------------------------------------------------------------------------------------------ 모형 (무리 수마다 하나)
@functools.lru_cache(maxsize=None)
def model(n: int, npts: int, tol: float) -> dict:
    m, In = pybamm.BaseModel(), pybamm.InputParameter
    phi, q = pybamm.Variable("phi"), pybamm.Variable("q")
    geo, sub, pts, met, xs_, eta_, total = {}, {}, {}, {}, [], [], pybamm.Scalar(0)
    for p in range(n):
        dom = f"particle {p}"
        rr = pybamm.SpatialVariable("r", domain=[dom], coord_sys="spherical polar")
        x, eta = pybamm.Variable(f"x{p}", domain=dom), pybamm.Variable(f"eta{p}")
        ramp = pybamm.t / In("T_ramp")
        f, r = In(f"f{p}") + In(f"df{p}") * ramp, In(f"r{p}") + In(f"dr{p}") * ramp
        s = pybamm.surf(x)
        y = s * (1 - s)
        j = 2 * f * K0 * y * (y * y + tr.REG_DELTA ** 2) ** -0.25 * pybamm.sinh(eta / (2 * VT))
        m.algebraic[eta] = eta + r * j + tr.OCP_FUN(s) - phi
        m.rhs[x] = In(f"D{p}") * pybamm.div(pybamm.grad(x))                                          # D/R^2
        m.boundary_conditions[x] = {"left": (pybamm.Scalar(0), "Neumann"), "right": (-In(f"b{p}") * j, "Neumann")}   # b = R/(F c_max D)
        m.initial_conditions[x], m.initial_conditions[eta] = In(f"X{p}", domain=dom, expected_size=npts), In(f"E{p}")
        total = total + In(f"w{p}") * In(f"a{p}") * j
        geo[dom], sub[dom], pts[rr], met[dom] = {rr: {"min": pybamm.Scalar(0), "max": pybamm.Scalar(1)}}, _submesh(), npts, pybamm.FiniteVolume()
        xs_.append(x), eta_.append(eta)
    m.algebraic[phi] = In("cv") * (phi - In("Vset")) + (1 - In("cv")) * (total - In("i"))
    m.rhs[q] = total / (C_X * L.W)
    m.initial_conditions[phi], m.initial_conditions[q] = In("P"), pybamm.Scalar(0)
    m.events = [pybamm.Event("V_hi", In("V_hi") - phi), pybamm.Event("V_lo", phi - In("V_lo")), pybamm.Event("cut", In("sg") * total - In("cut"))]
    mesh = pybamm.Mesh(geo, sub, pts)
    disc = pybamm.Discretisation(mesh, met)
    disc.process_model(m)
    sl = lambda v: disc.y_slices[v][0]
    return {"model": m, "solver": pybamm.IDAKLUSolver(rtol=tol, atol=tol, options=SOLVER), "mesh": mesh, "x": [sl(v) for v in xs_], "eta": [sl(v).start for v in eta_], "phi": sl(phi).start, "q": sl(q).start}


# ------------------------------------------------------------------------------------------------ 시작 전위와 한 구간
def _at(groups, phi: float):
    """전위 phi 에서 무리마다 (j_p, eta_p) 와 셀 전류 (A m-2)"""
    js, es, tot = [], [], 0.0
    for g in groups:
        s = surf(g.x)
        d = phi - float(L.U(s))
        j = surface_j(d, 2 * g.f * i0(s), g.r)
        js.append(j), es.append(d - g.r * j)
        tot += g.w * area_ratio(g.R) * j
    return js, es, tot


def start(groups, I: float | None = None, V: float | None = None):
    """구간이 시작할 때의 (전위, 셀 전류 [C]) — 표면 식을 따로 푼다"""
    if V is None:
        want = (I or 0.0) * I1C
        us = [float(L.U(surf(g.x))) for g in groups if g.f > 0]
        lo, hi, pad = min(us), max(us), 0.01
        while _at(groups, lo - pad)[2] > want or _at(groups, hi + pad)[2] < want:
            pad *= 2
            if pad > 1e3:
                raise Failed("시작 전위를 못 찾음")
        V = brentq(lambda v: _at(groups, v)[2] - want, lo - pad, hi + pad, xtol=1e-15, rtol=1e-15, maxiter=500)
    return V, _at(groups, V)[2] / I1C


def li_error(before, after, q: float) -> float:
    """Li 수지의 어긋남 — 조성이 잃은 양과 흘린 전하의 차 ÷ 흘린 전하 (전하가 용량의 1 % 에 못 미치면 1 % 로 나눈다)"""
    return abs(sum(b.w * mean(b.x) - a.w * mean(a.x) for a, b in zip(before, after)) / L.W + q) / max(abs(q), 0.01)


def run(groups, *, I: float | None = None, V: float | None = None, T: float | None = None, V_hi=None, V_lo=None, cut=None, to=None, dt_out=None, n_out=None, npts: int = 80, tol: float = 1e-9) -> dict:
    """한 구간: 정전류 I [C] · 정전압 V · 둘 다 없으면 휴지. 끝 = T [s] 또는 한계 (V_hi · V_lo · 전류 절댓값 cut [C]). to = 무리마다 끝의 (f, r) — 구간 동안 시간에 비례해 바뀐다.
    시작이 이미 한계를 지났으면 길이 0."""
    groups = [replace(g, x=np.full(npts, g.x) if np.isscalar(g.x) else np.asarray(g.x, float)) for g in groups]
    phi0, cur0 = start(groups, I, V)
    done = "V_hi" if V_hi is not None and phi0 >= V_hi else "V_lo" if V_lo is not None and phi0 <= V_lo else "cut" if cut is not None and abs(cur0) <= cut else None
    if done or T == 0:
        return {"groups": groups, "t": np.zeros(1), "phi": np.array([phi0]), "cur": np.array([cur0]), "q": 0.0, "T": 0.0, "stop": done or "T", "xs": [np.array([surf(g.x)]) for g in groups], "li": 0.0}
    M, end = model(len(groups), npts, tol), T_CAP if T is None else T
    to = to or [(g.f, g.r) for g in groups]
    _, es, _ = _at(groups, phi0)
    inp = {"T_ramp": end, "cv": 0.0 if V is None else 1.0, "Vset": 0.0 if V is None else V, "i": (I or 0.0) * I1C, "V_hi": 1e3 if V_hi is None else V_hi, "V_lo": -1e3 if V_lo is None else V_lo,
           "sg": math.copysign(1.0, cur0), "cut": -1e30 if cut is None else cut * I1C, "P": phi0}
    for p, (g, (f1, r1)) in enumerate(zip(groups, to)):
        R, D = g.R * tr.R_P, g.D * tr.D_S0
        inp |= {f"X{p}": g.x, f"E{p}": es[p], f"w{p}": g.w, f"a{p}": area_ratio(g.R), f"D{p}": D / R ** 2, f"b{p}": R / (tr.F * tr.C_MAX * D), f"f{p}": g.f, f"df{p}": f1 - g.f, f"r{p}": g.r, f"dr{p}": r1 - g.r}
    grid_t = np.array([0.0, end]) if dt_out is None and n_out is None else np.linspace(0, end, n_out) if n_out else np.unique(np.r_[np.arange(0, end, dt_out), end])
    try:
        sol = M["solver"].solve(M["model"], t_eval=[0.0, end], t_interp=grid_t, inputs=inp)
    except (pybamm.SolverError, RuntimeError, ValueError) as e:
        raise Failed(f"{type(e).__name__}: {str(e)[:200]}") from e
    t, y = np.asarray(sol.t), np.asarray(sol.y)
    stop = "T"
    if t[-1] < end * (1 - 1e-12):
        ev = [("V_hi", None if V_hi is None else abs(y[M["phi"], -1] - V_hi)), ("V_lo", None if V_lo is None else abs(y[M["phi"], -1] - V_lo)), ("cut", None if cut is None else 0.0)]
        ev = [(k, d) for k, d in ev if d is not None and d < 1e-6]
        if not ev:
            raise Failed(f"구간이 {t[-1]:.6g} s 에서 까닭 없이 끝남")
        stop = ev[0][0]
    elif T is None:
        raise Failed("200 h 안에 끝나지 않음")
    xs = [surf(y[s]) for s in M["x"]]
    cur = sum(g.w * area_ratio(g.R) * 2 * (g.f + (f1 - g.f) * t / end) * i0(x) * np.sinh(y[e] / (2 * VT)) for g, (f1, _), x, e in zip(groups, to, xs, M["eta"])) / I1C
    out = [replace(g, x=y[s, -1].copy(), f=f1, r=r1) if stop == "T" else replace(g, x=y[s, -1].copy()) for g, s, (f1, r1) in zip(groups, M["x"], to)]
    q = float(y[M["q"], -1])
    return {"groups": out, "t": t, "phi": y[M["phi"]].copy(), "cur": cur, "q": q, "T": float(t[-1]), "stop": stop, "xs": xs, "li": li_error(groups, out, q)}
