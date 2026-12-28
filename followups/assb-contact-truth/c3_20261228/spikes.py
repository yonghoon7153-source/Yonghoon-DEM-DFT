"""C3 배관 점검 S0–S10 (설계서 DESIGN_C3_v1.md §6 · 읽기 고정 §12-2 의 25). 진단 전용 · 인용 금지. 사용: spikes.py <S0 … S10 · P1> <결과 폴더>
전압은 3.5 V 이상에서만 견준다. rc 0 = 조건 통과 (진단은 늘 0) · 3 = 멈춤 조건에 걸림."""
from __future__ import annotations

import hashlib
import importlib.metadata as md
import json
import math
import sys
import time
from dataclasses import replace
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import c3_ledger as L  # noqa: E402
import c3_pop as P  # noqa: E402
import c3_protocol as R  # noqa: E402
import c1_truth as tr  # noqa: E402

H, V_CMP = 3600.0, 3.5
SHA = {
    "c1_20261124/c1_truth.py": "8b081311d8db4e083001d8f6fe6e50b66bb23b67ab3bce7c453395ab7a8671e4",
    "c1_20261124/c1_memguard.py": "a21d15677bad3e403208d1d246385596e03275a474a03619c783b6da025ea821",
    "c1_20261124/run_step.sh": "533bc84aa9ed97de16061814143fccb8ac076ee1b2f555206b80a7245e98ca00",
    "c1_20261124/spikes6/s6_registered.json": "17f70b60524e882742bafd3a1f49d47aae2b813a321bbb0a1d4a02564397d4b4",
    "c1_20261124/run6_tables/c1a_verdicts.csv": "e4e3b578966a7717165062aca1b6ceecf4d7130180084319ca85860bff45cbd8",
    "c1_20261124/run6_tables/c1a_zmap.csv": "b1378f10500865628330a51d302101109c0d7a57a148c7718b596ee3a41c0d63",
    "c2_20261224/c2b_ocv.py": "fd103d6de580254ca90b26e36ba513408c4f48dbf9c82768262536483369cfbc",
}
VERS = {"pybamm": "26.8.0.0", "pybammsolvers": "0.9.1", "casadi": "3.7.2", "numpy": "2.4.6", "scipy": "1.17.1", "pandas": "3.0.5"}


def s0():
    got = {k: hashlib.sha256((HERE.parent / k).read_bytes()).hexdigest() for k in SHA}
    ver = {k: md.version(k) for k in VERS}
    return {"sha": got, "versions": ver, "python": sys.version.split()[0]}, got == SHA and ver == VERS and sys.version.startswith("3.11.18")


# ------------------------------------------------------------------------------------------------ 내장 단일 입자 · 두 상
def _builtin(options, extra, r_names):
    """C1 의 매개값으로 내장 반쪽전지를 만들어 (model, solver) 를 준다. 전류는 입력."""
    import pybamm
    pv = pybamm.ParameterValues(tr.PV_NAME)
    pv.update({"Exchange-current density for lithium metal electrode [A.m-2]": tr.J0_LI, "Lithium metal partial molar volume [m3.mol-1]": 1.3e-05}, check_already_exists=False)
    pv.update({"Negative electrode double-layer capacity [F.m-2]": tr.CDL_LI, "Cation transference number": 1.0, "Thermodynamic factor": 1.0, "Electrolyte diffusivity [m2.s-1]": tr.D_E,
               "Electrolyte conductivity [S.m-1]": 1.0, "Initial concentration in electrolyte [mol.m-3]": tr.CE0, "Current function [A]": "[input]", "Lower voltage cut-off [V]": 0.0, "Upper voltage cut-off [V]": 10.0,
               "Ambient temperature [K]": tr.T_K, "Initial temperature [K]": tr.T_K, "Reference temperature [K]": tr.T_K})
    pv.update(extra, check_already_exists=False)
    m = pybamm.lithium_ion.SPM(options)
    sub = dict(m.default_submesh_types)
    vp = dict(m.default_var_pts)
    for dom, r in r_names.items():
        sub[dom], vp[r] = P._submesh(), 80
    sim = pybamm.Simulation(m, parameter_values=pv, solver=pybamm.IDAKLUSolver(rtol=1e-9, atol=1e-9), var_pts=vp, submesh_types=sub)
    sim.build()
    return sim.built_model, sim.solver


def _j0(k):
    return lambda c_e, c_s, c_max, T: k * ((c_s / c_max) * (1 - c_s / c_max)) ** 0.5


def _play_builtin(model, solver, plan, var):
    """plan = [(전류 [C, 충전 +], 시간 [s])] → 구간마다 (t, 전압) — 60 s 마다"""
    sol, out = None, []
    for i, T in plan:
        t = np.unique(np.r_[np.arange(0, T, 60.0), T])
        inp = {"Current function [A]": -i * float(L.REG["I_1C_A"])}
        if sol is None:
            sol = solver.solve(model, t_eval=[0, T], t_interp=t, inputs=inp)
            s, n0 = sol, 0
        else:
            n0 = len(sol.t)
            sol = solver.step(sol, model, dt=T, t_interp=t, inputs=inp)
        v = np.asarray(sol[var].entries)
        v = v if v.ndim == 1 else v.mean(axis=0)
        out.append((np.asarray(sol.t)[n0:] - (0 if n0 == 0 else sol.t[n0 - 1]), v[n0:]))
    return out


def _ours(groups, plan):
    out = []
    for i, T in plan:
        s = P.run(groups, I=i or None, T=T, dt_out=60.0)
        groups = s["groups"]
        out.append((s["t"], s["phi"]))
    return out


def _compare(a, b):
    """같은 시각끼리의 최대 전압 차 (3.5 V 이상 · 구간의 첫 점은 뺀다)"""
    worst, n = 0.0, 0
    for (ta, va), (tb, vb) in zip(a, b):
        ia, ib = {round(float(t), 6): k for k, t in enumerate(ta) if t > 0}, {round(float(t), 6): k for k, t in enumerate(tb) if t > 0}
        for t in ia.keys() & ib.keys():
            if va[ia[t]] >= V_CMP and vb[ib[t]] >= V_CMP:
                worst, n = max(worst, abs(va[ia[t]] - vb[ib[t]])), n + 1
    return worst, n


def _plan(groups):
    """C/10 충전 (4.3 V) → 휴지 1 h → C/10 방전 (3.0 V) → 휴지 1 h 의 시간을 우리 모형에서 정한다"""
    plan = []
    for i, lim, T in ((0.1, {"V_hi": 4.3}, None), (0.0, {}, H), (-0.1, {"V_lo": 3.0}, None), (0.0, {}, H)):
        s = P.run(groups, I=i or None, T=T, **lim)
        groups = s["groups"]
        plan.append((i, s["T"]))
    return plan


def s1():
    g = [P.Group(1.0, L.X0)]
    plan = _plan(g)
    m, sv = _builtin({"working electrode": "positive"}, {"Positive electrode exchange-current density [A.m-2]": _j0(P.K0), "Initial concentration in positive electrode [mol.m-3]": L.X0 * tr.C_MAX,
                                                         "Positive electrode porosity": tr.EPS_SE, "Positive electrode active material volume fraction": tr.EPS_CAM0}, {"positive particle": "r_p"})
    dv, n = _compare(_ours(g, plan), _play_builtin(m, sv, plan, "X-averaged positive electrode surface potential difference [V]"))
    return {"max_dV": dv, "points": n, "plan_h": [T / H for _, T in plan], "limit": 1e-5}, dv <= 1e-5 and n > 500


def s2():
    one, two = [P.Group(0.9, L.X0)], [P.Group(0.54, L.X0), P.Group(0.36, L.X0)]
    plan = _plan(one)
    dv, n = _compare(_ours(one, plan), _ours(two, plan))
    return {"max_dV": dv, "points": n, "limit": 1e-6}, dv <= 1e-6 and n > 500


def s7():
    """진단 — 본체 0.9 + 느린 무리 0.1 (f_w 1e-2). 내장은 대수 꼴 표면 전위 · SEI 없음"""
    body, slow = P.Group(0.9, L.X0), P.Group(0.1, L.X0, f=1e-2)
    plan = _plan([body, slow])
    pv = {"Positive electrode porosity": tr.EPS_SE}
    for ph, g in (("Primary", body), ("Secondary", slow)):
        pv |= {f"{ph}: Positive electrode exchange-current density [A.m-2]": _j0(P.K0 * g.f), f"{ph}: Initial concentration in positive electrode [mol.m-3]": L.X0 * tr.C_MAX,
               f"{ph}: Maximum concentration in positive electrode [mol.m-3]": tr.C_MAX, f"{ph}: Positive particle diffusivity [m2.s-1]": tr.D_S0, f"{ph}: Positive electrode OCP [V]": tr.OCP_FUN,
               f"{ph}: Positive electrode active material volume fraction": tr.EPS_CAM0 * g.w, f"{ph}: Positive particle radius [m]": tr.R_P, f"{ph}: Positive electrode OCP entropic change [V.K-1]": 0.0,
               f"{ph}: Positive electrode density [kg.m-3]": 3262.0}
    try:
        m, sv = _builtin({"working electrode": "positive", "particle phases": ("1", "2"), "surface form": "algebraic", "SEI": "none"}, pv, {"positive primary particle": "r_p_prim", "positive secondary particle": "r_p_sec"})
        dv, n = _compare(_ours([body, slow], plan), _play_builtin(m, sv, plan, "X-averaged positive electrode surface potential difference [V]"))
        return {"max_dV": dv, "points": n, "within_1e-4": dv <= 1e-4, "note": "진단"}, True
    except Exception as e:                                          # noqa: BLE001 — 진단: 까닭을 적고 조건으로 남긴다
        return {"error": f"{type(e).__name__}: {str(e)[:400]}", "note": "내장 두 상과 대조 안 됨"}, True


# ------------------------------------------------------------------------------------------------ 다시 붙이기의 끝값 · 시간
def _pressed_state(app, soc):
    g, ra = R.play([P.Group(0.9, L.X0)], R.steps_a())
    g, _ = R.play(g, R.steps_b(app))
    g, _ = R.play(g, R.steps_c(app, soc, R.q_discharge(ra[-4:])) + R.steps_d(10))
    return g


def _six():
    """S3 의 여섯: 충전된 채 끊긴 것은 충전 접근에서 · 신품 그대로 끊긴 것은 방전 접근에서 돌아온다"""
    return [(app, soc, comp) for app, comp in (("chg", L.XT), ("dis", L.X0)) for soc in R.SOCS]


def s3():
    rows = []
    for app, soc, comp in _six():
        g = _pressed_state(app, soc)
        xc = P.mean(g[0].x)
        s = P.run(g + [P.Group(0.05, comp, f=0.0)], T=60.0, to=[(1.0, 0.0), (1.0, 0.0)])
        s = P.run(s["groups"], T=100 * H)
        want = float(L.U(L.x_mix(0.9, xc, [(0.05, comp)])))
        rows.append(dict(app=app, soc=soc, comp=comp, xc=xc, V=float(s["phi"][-1]), formula=want, dV=float(s["phi"][-1]) - want, step_mV=L.step_mV(0.9, xc, [(0.05, comp)])))
    w = max(abs(r["dV"]) for r in rows)
    return {"rows": rows, "max_dV": w, "limit": 1e-5}, w <= 1e-5


def s4():
    """구간마다의 수지와, 절차 전체의 수지 (순 전하 ↔ 조성 변화 · 흘린 전하 전체로 나눔)"""
    out, worst = [], 0.0
    for app, soc, comp in _six():
        t = next(x for x in R.truths() if x["group"] == "G1" and (x["app"], x["soc"], x["t1"]) == (app, soc, 10) and x["ret"][0][:3] == (0.05, comp, 1.0))
        g0 = R.front(t)
        g, ra = R.play(g0, R.steps_a())
        g, rb = R.play(g, R.steps_b(app))
        g, rc = R.play(g, R.steps_c(app, soc, R.q_discharge(ra[-4:])) + R.steps_d(10))
        g1, to = R.press(t, g, P.mean(g[0].x))
        s = P.run(g1, T=60.0, to=to)
        g2, rd = R.play(s["groups"], R.steps_f() + R.steps_g(app) + R.steps_h(app))
        rec = ra + rb + rc + rd
        li0 = sum(x.w * P.mean(x.x) for x in g0) + 0.05 * comp
        net, through = sum(r["q"] for r in rec) + s["q"], sum(abs(r["q"]) for r in rec)
        whole = abs(sum(x.w * P.mean(x.x) for x in g2) - li0 + net * L.W) / (through * L.W)
        seg = max([r["li"] for r in rec] + [s["li"]])
        out.append(dict(app=app, soc=soc, segment_max=seg, whole=whole))
        worst = max(worst, seg, whole)
    return {"rows": out, "max": worst, "limit": 1e-6}, worst <= 1e-6


def s5():
    T, rows, ok = R.truths(), [], {}
    for tag, sel, dlim, qlim in (("a", lambda x: x["group"] == "G1" and x["ret"][0][:3] == (0.05, L.X0, 1.0), 0.02, 2e-5), ("b", lambda x: x["group"] == "G5" and x["ret"][0][1] == L.X0 and x["ret"][0][3] == 2.0, 0.1, 1e-4)):
        good = True
        for app in R.APPS:
            t = next(x for x in T if sel(x) and (x["app"], x["soc"], x["t1"]) == (app, "0.8", 10))
            a, b = R.solve_family([t])[t["id"]], R.solve_family([t], npts=160, tol=1e-10)[t["id"]]
            if a["error"] or b["error"]:
                rows.append(dict(case=tag, app=app, error=[a["error"], b["error"]]))
                good = False
                continue
            d = {k: a[k] - b[k] for k in ("D2", "D10", "Grem", "G", "Qb", "Qa", "xc")}
            rows.append(dict(case=tag, app=app, **{f"d_{k}": v for k, v in d.items()}, D10=a["D10"], G=a["G"]))
            good &= max(abs(d["D2"]), abs(d["D10"])) <= dlim and max(abs(d[k]) for k in ("Grem", "G", "Qb", "Qa")) <= qlim
        ok[tag] = bool(good)
    return {"rows": rows, "pass": ok, "limits": {"a": [0.02, 2e-5], "b": [0.1, 1e-4]}, "note": "(b) 실패는 멈춤이 아니라 G5 · N4 의 느린 확산 줄을 판정에서 뺌"}, ok["a"]


def s9():
    rows, worst = [], 0.0
    for app, soc, comp in _six():
        g, D = _pressed_state(app, soc), {}
        u = P.run(g, T=2 * H)["phi"][-1]
        for T in (10.0, 60.0, 600.0):
            s = P.run(g + [P.Group(0.05, comp, f=0.0)], T=T, to=[(1.0, 0.0), (1.0, 0.0)])
            D[T] = 1e3 * float(P.run(s["groups"], T=2 * H - T)["phi"][-1] - u)
        d = max(abs(D[10.0] - D[60.0]), abs(D[600.0] - D[60.0]))
        rows.append(dict(app=app, soc=soc, D10s=D[10.0], D60s=D[60.0], D600s=D[600.0], spread=d))
        worst = max(worst, d)
    return {"rows": rows, "max_mV": worst, "limit": 0.01, "pass": worst <= 0.01, "note": "실패는 멈춤이 아니라 '붙이는 시간 60 s' 를 조건으로"}, True


# ------------------------------------------------------------------------------------------------ 두께 방향 (C1 의 DFN) — 진단
def s6(which=("10", "0.1")):
    rows = []
    for Wa in which:
        m, sv, sim = tr.build_model("G05", var_pts={"x_s": 80, "x_p": 80, "r_p": 80})
        base = dict(tr.base_inputs(shape="G05", Wa=float(Wa), x_mid=float(L.REG["x_mid"])), c0=L.X0 * tr.C_MAX, V_lo=0.0, V_hi=10.0)
        inp = lambda I, k=1.0: tr.to_pybamm_inputs(sim, dict(base, I=I, k0=base["k0"] * k))
        for soc in R.SOCS:
            Tc = R.Z[soc] / 0.1 * H
            s = sv.solve(m, t_eval=[0, Tc], t_interp=np.array([0.0, Tc]), inputs=inp(-0.1 * float(L.REG["I_1C_A"])))
            s = sv.step(s, m, dt=2 * H, t_interp=np.array([0.0, 2 * H]), inputs=inp(0.0))
            out = {}
            for k in (1.0, 10.0):
                a = sv.step(s, m, dt=2 * H, t_interp=np.array([0.0, 2 * H]), inputs=inp(0.0, k))
                b = sv.step(a, m, dt=8 * H, t_interp=np.array([0.0, 8 * H]), inputs=inp(0.0, k))
                out[k] = (float(a["Voltage [V]"].entries[-1]), float(b["Voltage [V]"].entries[-1]))
            g = P.run([P.Group(1.0, L.X0)], I=0.1, T=Tc)["groups"]
            g = P.run(g, T=2 * H)["groups"]
            ours = {}
            for k in (1.0, 10.0):
                gk = [replace(x, f=k) for x in g]
                a = P.run(gk, T=2 * H)
                ours[k] = (float(a["phi"][-1]), float(P.run(a["groups"], T=8 * H)["phi"][-1]))
            rows.append(dict(Wa=Wa, soc=soc, rest12h_dfn_minus_ours_mV=1e3 * (out[1.0][1] - ours[1.0][1]), rest4h_dfn_minus_ours_mV=1e3 * (out[1.0][0] - ours[1.0][0]),
                             D2_dfn_mV=1e3 * (out[10.0][0] - out[1.0][0]), D10_dfn_mV=1e3 * (out[10.0][1] - out[1.0][1]), D2_ours_mV=1e3 * (ours[10.0][0] - ours[1.0][0]), D10_ours_mV=1e3 * (ours[10.0][1] - ours[1.0][1])))
    w = max(max(abs(r["rest12h_dfn_minus_ours_mV"]), abs(r["D10_dfn_mV"] - r["D10_ours_mV"])) for r in rows)
    return {"rows": rows, "max_10h_mV": w, "over_0.05": w > 0.05, "note": "진단"}, True


# ------------------------------------------------------------------------------------------------ 비용 · 느린 접촉의 식
def s8():
    T, fam = R.truths(), {}
    for t in T:
        fam.setdefault(R.front_key(t), []).append(t)
    key = max(fam, key=lambda k: len(fam[k]))
    P.model(1, 80, 1e-9), P.model(2, 80, 1e-9)
    t0 = time.time()
    R.solve_family(fam[key])
    dt = time.time() - t0
    t0 = time.time()
    R.b_solve(next(r for r in R.b_runs() if r["op"] == "O12" and r["value"] == 10.0))
    db = time.time() - t0
    proj = dt / len(fam[key]) * 570 + db * 186
    return {"families": len(fam), "largest_family": [str(key), len(fam[key]), dt], "one_O12_s": db, "projected_serial_s": proj, "projected_4proc_s": proj / 4}, proj / 4 < 3 * H


def s10():
    from scipy.integrate import solve_ivp
    U = lambda x: -0.8090 * x + 4.4875 - 0.0428 * math.tanh(18.5138 * (x - 0.5542)) - 17.7326 * math.tanh(15.7890 * (x - 0.3117)) + 17.5842 * math.tanh(15.9308 * (x - 0.3120)) + 1e-4 * (1 / x + 1 / (x - 1))
    VT, CX, xmid = 0.025692579, 96485.33212 * 63104 * 5.22e-6 / 3, 0.6258441079
    g = lambda x: x * (1 - x) * ((x * (1 - x)) ** 2 + 1e-6) ** -0.25
    k0 = 0.13473163329 / g(xmid)
    rows, worst = [], 0.0
    for r, f in ((10.0, 1.0), (0.0, 1e-4)):
        def j(x):
            k, d = 2 * f * k0 * g(x), 3.5 - U(x)
            if r == 0:
                return k * math.sinh(d / (2 * VT))
            lo, hi = min(0.0, d / r), max(0.0, d / r)                # 두 저항이 직렬 — 이분법
            for _ in range(200):
                m = 0.5 * (lo + hi)
                lo, hi = (m, hi) if r * m + 2 * VT * math.asinh(m / k) < d else (lo, m)
            return 0.5 * (lo + hi)
        ode = solve_ivp(lambda t, y: [-j(y[0]) / CX], (0, 10 * H), [L.XC["0.5"]], method="Radau", rtol=1e-11, atol=1e-13, t_eval=[H, 3 * H, 10 * H])
        gs, got = [P.Group(0.1, L.XC["0.5"], D=1000.0, f=f, r=r)], []
        for T in (1, 2, 7):
            s = P.run(gs, V=3.5, T=T * H)
            gs = s["groups"]
            got.append(P.mean(gs[0].x))
        d = [a - b for a, b in zip(got, ode.y[0])]
        rows.append(dict(r=r, f=f, ours=got, separate=list(map(float, ode.y[0])), diff=d))
        worst = max(worst, max(map(abs, d)))
    return {"rows": rows, "max_dx": worst, "limit": 1e-5}, worst <= 1e-5


def p1():
    """읽기 고정 §12-2 의 24 — 끝까지 안 돌아오는 끊긴 무리를 식에 넣은 것과 뺀 것이 같은가 (3.5 V 이상 1e-6 V · 용량 1e-6)"""
    rows, worst = [], [0.0, 0.0]
    for app, soc, comp, slow in (("chg", "0.5", L.XT, None), ("dis", "0.8", L.X0, None), ("chg", "0.2", None, ("rw", 10.0))):
        t = next(x for x in R.truths() if (x["app"], x["soc"], x["t1"], x["slow"]) == (app, soc, 10, slow) and (x["group"] == "N2" or (x["group"] == "G1" and x["ret"][0][:3] == (0.05, comp, 1.0))))
        got = []
        for dead in ([], [P.Group(0.05, L.XT, f=0.0), P.Group(0.05, L.X0, f=0.0)]):
            g, ra = R.play(R.front(t) + dead, R.steps_a(), dt_out=600.0)
            g, rb = R.play(g, R.steps_b(app), dt_out=600.0)
            g, rc = R.play(g, R.steps_c(app, soc, R.q_discharge(ra[-4:])) + R.steps_d(10), dt_out=600.0)
            n = len(g) - len(dead)
            xc = P.mean(g[0].x)
            gp, to = R.press(t, g[:n], xc)
            s = P.run(gp + g[n:], T=60.0, to=to + [(0.0, 0.0)] * len(dead), dt_out=5.0)
            g, rd = R.play(s["groups"], R.steps_f() + R.steps_g(app) + R.steps_h(app), dt_out=600.0)
            rec = ra + rb + rc + rd
            got.append(([(r["t"], r["v"]) for r in rec] + [(s["t"], s["phi"])], [r["q"] for r in rec] + [s["q"]], [P.mean(x.x) for x in g[len(gp):]]))
        dv, n = _compare(got[0][0], got[1][0])
        dq = max(abs(a - b) for a, b in zip(got[0][1], got[1][1]))
        rows.append(dict(id=t["id"], dV=dv, dQ=dq, points=n, x_dead=got[1][2]))
        worst = [max(worst[0], dv), max(worst[1], dq)]
    return {"rows": rows, "max_dV": worst[0], "max_dQ": worst[1], "limit": [1e-6, 1e-6]}, worst[0] <= 1e-6 and worst[1] <= 1e-6 and min(r["points"] for r in rows) > 500


def main() -> int:
    name, out = sys.argv[1], Path(sys.argv[2])
    t0 = time.time()
    res, ok = {"S0": s0, "S1": s1, "S2": s2, "S3": s3, "S4": s4, "S5": s5, "S6": s6, "S6a": lambda: s6(("10",)), "S6b": lambda: s6(("0.1",)), "S7": s7, "S8": s8, "S9": s9, "S10": s10, "P1": p1}[name]()
    res = {"spike": name, "ok": bool(ok), "elapsed_s": round(time.time() - t0, 2), **res}
    out.mkdir(parents=True, exist_ok=True)
    txt = json.dumps(res, ensure_ascii=False, indent=1, default=float)
    (out / f"{name.lower()}.json").write_text(txt + "\n", encoding="utf-8")
    print(txt)
    return 0 if ok else 3


if __name__ == "__main__":
    sys.exit(main())
