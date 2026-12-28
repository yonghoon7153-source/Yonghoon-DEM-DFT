"""C3 시험 2 — 입자 집단 모형 (T14) · 절차 (T11) · 읽기 (T12). 설계서 DESIGN_C3_v1.md §1-2 · §3-1 · §4-1 · §4-4 · §5 · 읽기 고정 §12-2. 진단 전용 · 인용 금지.
RED 를 먼저 본다 (모듈이 없으면 시험이 하나씩 실패한다)."""
import importlib
import math
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))


def _mod(name):
    try:
        return importlib.import_module(name)
    except ModuleNotFoundError as e:
        if e.name != name:
            raise
        return None


import c3_ledger as L  # noqa: E402

P, R = _mod("c3_pop"), _mod("c3_protocol")
SOC, APP = ("0.8", "0.5", "0.2"), ("chg", "dis")
VT, H = 8.314462618 * 298.15 / 96485.33212, 3600.0
XH = L.XC["0.5"]


def _g(w=1.0, x=XH, **k):
    return P.Group(w=w, x=x, **k)


# ---------------------------------------------------------------------------------------------- T14 모형 스위치
def test_t14_constants():
    assert abs(P.A_L - 28.893103448) < 1e-6 and abs(P.I1C - 2.17291955) < 1e-7 and abs(P.C_X - 10594.18209) < 1e-4


def test_t14_exchange_current_is_the_regularised_form():
    y = lambda x: x * (1 - x)
    g = lambda x: y(x) * (y(x) ** 2 + 1e-6) ** -0.25
    for x in (0.02, L.XT, 0.5, XH, 0.9, 0.99, L.X0):
        assert abs(P.i0(x) / (0.13473163329 * g(x) / g(XH)) - 1) < 1e-9
    assert P.i0(L.X0) / (0.13473163329 * math.sqrt(y(L.X0)) / math.sqrt(y(XH))) < 0.5              # 다듬지 않은 √ 와는 두 배 넘게 다르다


@pytest.mark.parametrize("r", [0.0, 0.3, 10.0, 100.0])
@pytest.mark.parametrize("k", [2.7e-7, 1e-4, 0.27, 2.7])
def test_t14_surface_solver_residual(k, r):
    for d in (1.3, 0.3, 1e-3, 1e-9, 0.0, -1e-9, -1e-3, -0.3, -1.3):
        j = P.surface_j(d, k, r)
        assert abs(r * j + 2 * VT * math.asinh(j / k) - d) <= 1e-12 and j * d >= 0
        assert P.surface_j(d, 0.0, r) == 0.0


def test_t14_surface_solver_known_values():
    assert abs(P.surface_j(0.05, 0.2, 0.0) - 0.2 * math.sinh(0.05 / (2 * VT))) < 1e-15             # 저항이 없으면 그대로의 식
    j = 0.013
    assert abs(P.surface_j(30.0 * j + 2 * VT * math.asinh(j / 0.27), 0.27, 30.0) - j) < 1e-14


def test_t14_surface_value_is_the_one_the_model_uses():
    x = 0.4 + 0.3 * P.grid(80)["r"] ** 2
    s = P.run([_g(x=x, f=0.0), _g(x=XH)], T=1.0)
    assert abs(P.surf(x) - s["xs"][0][0]) <= 1e-12


def test_t14_area_goes_as_one_over_radius_and_charge_does_not_depend_on_it():
    assert [P.area_ratio(v) for v in (0.5, 1.0, 2.0)] == [2.0, 1.0, 0.5]
    for q in (0.5, 1.0, 2.0):
        s = P.run([_g(R=q)], I=0.1, T=1 * H)
        assert abs(s["q"] - 0.1) < 1e-10 and abs(P.mean(s["groups"][0].x) - (XH - 0.1 * L.W)) < 1e-9


def test_t14_isolated_group_carries_nothing():
    s = P.run([_g(0.9), _g(0.1, x=L.XT, f=0.0)], I=0.1, T=1 * H)
    b, iso = s["groups"]
    assert np.max(np.abs(iso.x - L.XT)) <= 1e-12
    assert abs(P.mean(b.x) - (XH - 0.1 * L.W / 0.9)) < 1e-9
    s = P.run(s["groups"], T=1 * H)
    assert np.max(np.abs(s["groups"][1].x - L.XT)) <= 1e-12 and abs(s["q"]) < 1e-12


def test_t14_series_resistance_is_per_particle_area():
    s = P.run([_g(r=100.0, D=1000.0)], V=3.5, T=600.0)
    drive = float(L.U(XH)) - 3.5
    dx = P.mean(s["groups"][0].x) - XH
    assert abs(dx / (drive / (100.0 + VT / P.i0(XH)) * 600.0 / P.C_X) - 1) < 0.01 and dx > 0         # 전류 = 구동 전압 ÷ (접촉 저항 + 반응 저항) — 입자 표면적당


def test_t14_resistance_and_reaction_factor_slow_a_group_down():
    for kw in (dict(r=30.0), dict(f=1e-4)):
        s = P.run([_g(0.9, x=L.X0), _g(0.1, x=L.X0, **kw)], I=0.1, T=2 * H)
        b, w = (L.X0 - P.mean(g.x) for g in s["groups"])
        assert 0 < w < 0.5 * b and abs(0.9 * b + 0.1 * w - 0.2 * L.W) < 1e-9


def test_t14_rest_exchanges_lithium_through_the_common_potential():
    s = P.run([_g(0.9, x=0.6), _g(0.1, x=0.7)], T=200 * H)
    xm = 0.9 * 0.6 + 0.1 * 0.7
    assert max(abs(P.mean(g.x) - xm) for g in s["groups"]) < 1e-8 and abs(s["phi"][-1] - float(L.U(xm))) < 1e-7 and abs(s["q"]) < 1e-12


def test_t14_start_potential_matches_the_solver():
    gs = [_g(0.85, x=0.5), _g(0.05, x=L.XT, r=30.0), _g(0.1, x=0.8, f=1e-3)]
    for kw in (dict(I=0.1), dict(I=-0.05), dict(V=3.9), dict()):
        phi, cur = P.start(gs, **kw)
        s = P.run(gs, T=1.0, **kw)
        assert abs(s["phi"][0] - phi) < 1e-9 and abs(s["cur"][0] - cur) < 1e-9
        assert abs(cur - kw["I"]) < 1e-12 if "I" in kw else abs(phi - kw["V"]) < 1e-12 if "V" in kw else abs(cur) < 1e-12


def test_t14_limits_stop_the_segment_and_a_segment_already_past_the_limit_has_no_length():
    s = P.run([_g(x=L.X0)], I=0.1, V_hi=3.9)
    assert s["stop"] == "V_hi" and abs(s["phi"][-1] - 3.9) < 1e-7 and abs(s["q"] - 0.1 * s["T"] / H) < 1e-9
    s2 = P.run(s["groups"], V=3.9, cut=0.05)
    assert s2["stop"] == "cut" and abs(s2["cur"][-1] - 0.05) < 1e-7 and s2["q"] > 0
    s3 = P.run(s2["groups"], V=3.9, cut=0.08)
    assert s3["T"] == 0.0 and s3["q"] == 0.0 and s3["stop"] == "cut" and all(np.array_equal(a.x, b.x) for a, b in zip(s3["groups"], s2["groups"]))
    assert P.run(s2["groups"], I=0.1, V_hi=3.9)["T"] == 0.0
    s4 = P.run(s2["groups"], I=-0.1, V_lo=3.7)
    assert s4["stop"] == "V_lo" and s4["q"] < 0
    s5 = P.run(s4["groups"], V=3.7, cut=0.05)
    assert s5["stop"] == "cut" and abs(s5["cur"][-1] + 0.05) < 1e-7


def test_t14_ramp_ends_at_the_new_contact():
    s = P.run([_g(0.9), _g(0.05, x=L.XT, f=0.0), _g(0.05, r=30.0)], T=60.0, to=[(1.0, 0.0), (0.1, 0.0), (1.0, 0.0)])
    assert [(g.f, g.r) for g in s["groups"]] == [(1.0, 0.0), (0.1, 0.0), (1.0, 0.0)]
    assert P.mean(s["groups"][1].x) > L.XT and abs(s["q"]) < 1e-12
    assert abs(P.start(s["groups"])[0] - s["phi"][-1]) < 1e-8                                        # 구간 끝의 전위가 새 접촉 (배율과 저항 둘 다) 으로 셈한 값과 같다


# ---------------------------------------------------------------------------------------------- T11 절차
def test_t11_steps_of_the_readout_procedure():
    z = {"0.8": 0.8026, "0.5": 0.5064, "0.2": 0.2103}                                              # §12-2 의 14
    assert all(abs(R.Z[s] - z[s]) < 5.1e-5 and abs(L.X0 - R.Z[s] * L.W - L.XC[s]) < 1e-15 for s in SOC)
    pre = [("I", 0.1, 4.3), ("V", 4.3, 0.01, None), ("I", -0.05, 3.57), ("I", -0.05, 3.0)]
    assert R.steps_a() == 3 * pre
    assert R.steps_b("chg") == [("V", 3.0, None, 10)] and R.steps_b("dis") == pre[:2] + [("V", 4.3, None, 10)]
    for s in SOC:
        (k, i, q), = R.steps_c("chg", s, 0.89)
        assert (k, i) == ("Q", 0.1) and abs(q - R.Z[s] * 0.89) < 1e-15
        (k, i, q), = R.steps_c("dis", s, 0.89)
        assert (k, i) == ("Q", -0.1) and abs(q - (1 - R.Z[s]) * 0.89) < 1e-15
    assert R.steps_d(2) == [("R", 2)] and R.steps_d(10) == [("R", 10)] and R.RAMP_S == 60.0
    assert R.steps_f() == [("R", 2 - 60 / 3600), ("R", 8)]                                          # t₂ 는 붙이기 시작부터: 2 h · 10 h
    assert R.steps_g("chg") == [("I", 0.05, 4.3), ("V", 4.3, 0.01, None)] and R.steps_g("dis") == pre[2:]
    assert R.steps_h("chg") == pre[2:] and R.steps_h("dis") == pre


def test_t11_slow_particle_operations():
    std, d3 = [("I", 0.1, 4.3), ("V", 4.3, 0.01, 10)], lambda c: [("I", -c, 3.0)]
    want = {"O1": (std, d3(0.2)), "O2": (std, d3(0.1)), "O3": (std, d3(0.05)), "O4": (std, d3(0.025)),
            "O5": (std, d3(0.1) + [("R", 1)] + d3(0.05)), "O6": (std, d3(0.1) + [("R", 10)] + d3(0.05)),
            "O7": (std, d3(0.1) + [("V", 3.0, 0.01, 24)]), "O8": (std, [("I", -0.1, 2.6), ("V", 2.6, None, 24)]),
            "O9": (std[:1], d3(0.1)), "O10": (std, d3(0.1) + [("V", 3.0, None, 24)]),
            "O11": ([("I", 0.025, 4.3), ("V", 4.3, 0.01, 10)], d3(0.025)), "O12": ([("I", 0.1, 4.3), ("V", 4.3, None, 24)], [("I", -0.1, 2.6), ("V", 2.6, None, 24)])}
    assert R.OPS == want


def test_t11_slow_particle_runs():
    runs = R.b_runs()
    assert len(runs) == 186 and len({r["id"] for r in runs}) == 186
    main = [r for r in runs if r["w"] == 0.1]
    assert Counter(r["kind"] for r in main) == {"fw": 96, "rw": 72} and {r["value"] for r in main if r["kind"] == "fw"} == {1.0, 0.1, 0.01, 1e-3, 1e-4, 1e-5, 1e-6, 0.0}
    assert {r["value"] for r in main if r["kind"] == "rw"} == {0.3, 1.0, 3.0, 10.0, 30.0, 100.0}
    chk = [r for r in runs if r["w"] == 0.2]
    assert sorted({(r["kind"], r["value"]) for r in chk}) == [("fw", 1e-4), ("fw", 0.01), ("rw", 3.0), ("rw", 30.0)] and {r["op"] for r in chk} == {"O2", "O8", "O12"} and len(chk) == 12
    ref = [r for r in runs if r["w"] == 0.0]
    assert sorted((r["op"], round(r["scale"], 12)) for r in ref) == sorted((o, s) for o in ("O2", "O8", "O12") for s in (1.0, round(1 / 0.9, 12)))
    g = R.b_groups(dict(kind="rw", value=30.0, w=0.1))
    assert [(x.w, x.f, x.r, x.x) for x in g] == [(0.9, 1.0, 0.0, L.X0), (0.1, 1.0, 30.0, L.X0)]
    g = R.b_groups(dict(kind="fw", value=1e-3, w=0.2))
    assert [(x.w, x.f, x.r) for x in g] == [(0.8, 1.0, 0.0), (0.2, 1e-3, 0.0)]
    assert [(x.w, x.f, x.r) for x in R.b_groups(dict(kind="none", value=None, w=0.0))] == [(1.0, 1.0, 0.0)]


def test_t11_scaled_reference_scales_currents_and_the_cutoff_current():
    c, d = R.scaled(R.OPS["O12"], 2.0)
    assert c == [("I", 0.2, 4.3), ("V", 4.3, None, 24)] and d == [("I", -0.2, 2.6), ("V", 2.6, None, 24)]
    assert R.scaled(R.OPS["O7"], 2.0) == ([("I", 0.2, 4.3), ("V", 4.3, 0.02, 10)], [("I", -0.2, 3.0), ("V", 3.0, 0.02, 24)])


def test_t11_truth_list_has_the_registered_counts():
    t = R.truths()
    n = Counter(x["group"] for x in t)
    assert n == {"G1": 192, "G2": 18, "G3": 24, "G4": 12, "G5": 24, "G6": 12, "N0": 12, "N1": 12, "N2": 108, "N3": 12, "N4": 18}
    assert len({x["id"] for x in t}) == 444
    base = {R.base_id(x) for x in t}
    own = {x["id"] for x in t if x["group"] == "N0" or (x["group"] == "N4" and x["body"] == "one")}
    assert len(own) == 18 and own <= base and len(base - own) == 126                                 # 안 누른 가지를 따로 푸는 것
    assert Counter(b.split("|")[0] for b in base - own) == {"G4": 6, "N2": 108, "N4": 12}


def test_t11_truth_contents():
    t = {x["id"]: x for x in R.truths()}
    by = lambda g: [x for x in t.values() if x["group"] == g]
    assert {(x["ret"][0][:3], x["app"], x["soc"], x["t1"]) for x in by("G1")} == {((r, c, f), a, s, h) for r in (0.002, 0.01, 0.05, 0.1) for c in (L.XT, L.X0) for f in (1.0, 0.1) for a in APP for s in SOC for h in (2, 10)}
    assert {(x["ret"][0][0], x["ret"][0][1], x["app"], x["soc"]) for x in by("G2")} == {(0.05, L.XC[k], a, s) for k in SOC for a in APP for s in SOC}
    mix = {tuple((r, c) for r, c, *_ in x["ret"]) for x in by("G3") if not x["cancel"]}
    assert mix == {((0.05, L.X0), (0.05, L.XT)), ((0.02, L.X0), (0.08, L.XT)), ((0.08, L.X0), (0.02, L.XT))} and sum(x["cancel"] for x in by("G3")) == 6
    assert {(x["qb"], x["app"]) for x in by("G4")} == {(0.7, "chg"), (0.95, "chg")}
    assert {(x["D"], x["ret"][0][3]) for x in by("G5")} == {(0.1, 2.0), (0.1, 0.5)}
    assert all(x["fbody"] == 2.0 and x["ret"][0][2] == 1.0 for x in by("G6")) and all(x["fbody"] == 10.0 and not x["ret"] for x in by("N1"))
    slow = {x["slow"] for x in by("N2")}
    assert slow == {("rw", v) for v in (1.0, 3.0, 10.0, 30.0, 100.0)} | {("fw", v) for v in (0.01, 1e-3, 1e-4, 1e-6)}
    assert {(x["slow"], x["fbody"]) for x in by("N3")} == {(("rw", 10.0), 10.0), (("fw", 1e-4), 10.0)}
    assert Counter((x["body"], x["D"], x["fbody"]) for x in by("N4")) == {("one", 0.1, 1.0): 6, ("two", 1.0, 10.0): 6, ("two", 0.1, 10.0): 6}
    assert all(x["t1"] == 10 for g in ("G2", "G3", "G4", "G5", "G6", "N3", "N4") for x in by(g)) and all(x["qb"] == 0.9 for x in t.values() if x["group"] != "G4")
    assert all(not x["ret"] for g in ("N0", "N1", "N2", "N3", "N4") for x in by(g))


def _one(**k):
    return next(x for x in R.truths() if all(x[a] == b for a, b in k.items()))


def test_t11_front_groups():
    g = R.front(_one(group="G1"))
    assert [(x.w, x.x, x.R, x.D, x.f, x.r) for x in g] == [(0.9, L.X0, 1.0, 1.0, 1.0, 0.0)]
    for app, start in (("chg", L.XT), ("dis", L.X0)):
        g = R.front(_one(group="N2", app=app, slow=("rw", 30.0)))
        assert [(round(x.w, 12), x.x, x.f, x.r) for x in g] == [(0.85, L.X0, 1.0, 0.0), (0.05, start, 1.0, 30.0)]
        g = R.front(_one(group="N3", app=app, slow=("fw", 1e-4)))
        assert [(round(x.w, 12), x.x, x.f, x.r) for x in g] == [(0.85, L.X0, 1.0, 0.0), (0.05, start, 1e-4, 0.0)]
    g = R.front(_one(group="N4", body="two", D=0.1))
    assert [(x.w, x.R, x.D) for x in g] == [(0.45, 0.5, 0.1), (0.45, 2.0, 0.1)]
    assert [(x.w, x.D) for x in R.front(_one(group="G4", qb=0.95))] == [(0.95, 1.0)] and [(x.w, x.D) for x in R.front(_one(group="G5"))] == [(0.9, 0.1)]


def test_t11_pressing_changes_only_what_it_should():
    t = next(x for x in R.truths() if x["group"] == "G1" and x["ret"][0][:3] == (0.05, L.XT, 0.1))
    g, to = R.press(t, R.front(t), 0.6)
    assert [(x.w, x.x if np.isscalar(x.x) else None, x.f, x.r, x.R, x.D) for x in g][1] == (0.05, L.XT, 0.0, 0.0, 1.0, 1.0) and to == [(1.0, 0.0), (0.1, 0.0)]
    t = _one(group="G6")
    assert R.press(t, R.front(t), 0.6)[1] == [(2.0, 0.0), (1.0, 0.0)]
    t = next(x for x in R.truths() if x["group"] == "G5" and x["ret"][0][3] == 2.0)
    g, to = R.press(t, R.front(t), 0.6)
    assert (g[1].R, g[1].D, g[1].f) == (2.0, 0.1, 0.0) and to == [(1.0, 0.0), (1.0, 0.0)]
    for s in (("rw", 30.0), ("fw", 1e-3)):
        t = _one(group="N2", slow=s)
        g, to = R.press(t, R.front(t), 0.6)
        assert len(g) == 2 and to == [(1.0, 0.0), (1.0, 0.0)]
    t = _one(group="N3")
    assert R.press(t, R.front(t), 0.6)[1] == [(10.0, 0.0), (10.0, 0.0)]
    t = _one(group="N0")
    assert R.press(t, R.front(t), 0.6)[1] == [(1.0, 0.0)]
    t = _one(group="N4", body="two")
    assert R.press(t, R.front(t), 0.6)[1] == [(10.0, 0.0), (10.0, 0.0)]


def test_t11_exact_cancellation_uses_the_actual_composition():
    t = next(x for x in R.truths() if x["group"] == "G3" and x["cancel"] and x["soc"] == "0.8")
    xc = L.XC["0.8"] + 0.004
    ret = R.returned(t, xc)
    assert abs(sum(r for r, _ in ret) - 0.10) < 1e-15 and abs(sum(r * s for r, s in ret) - 0.10 * xc) < 1e-15 and {s for _, s in ret} == {L.XT, L.X0}
    assert abs(L.step_mV(0.9, xc, ret)) < 1e-9 and abs(L.step_mV(0.9, L.XC["0.8"], ret)) > 0.5
    assert [(x.w, x.x) for x in R.press(t, R.front(t), xc)[0][1:]] == ret


def test_t11_play_follows_the_steps():
    g, rec = R.play([_g(x=0.7)], [("I", 0.1, 3.8), ("V", 3.8, 0.05, None), ("R", 2), ("V", 3.7, None, 1.5), ("Q", 0.1, 0.03), ("I", -0.05, 3.7)])
    assert [r["step"][0] for r in rec] == ["I", "V", "R", "V", "Q", "I"]
    assert rec[0]["stop"] == "V_hi" and rec[1]["stop"] == "cut" and rec[2]["T"] == 2 * H and rec[3]["T"] == 1.5 * H and rec[5]["stop"] == "V_lo"
    assert abs(rec[4]["q"] - 0.03) < 1e-10 and abs(rec[4]["T"] - 0.03 / 0.1 * H) < 1e-6 and rec[3]["q"] < 0 and rec[5]["q"] < 0
    assert abs(sum(r["q"] for r in rec) * L.W + (P.mean(g[0].x) - 0.7)) < 1e-9
    with pytest.raises(R.Unreached):                                                                 # 전하를 다 넣기 전에 한계에 닿으면 실패다
        R.play([_g(x=0.35)], [("Q", 0.1, 0.5)])


# ---------------------------------------------------------------------------------------------- T12 읽기
def test_t12_cycle_capacities_and_the_cut():
    rec = [dict(step=s, q=q, T=1.0, stop="", cur=c) for s, q, c in [(("I", 0.1, 4.3), 0.8, 0.1), (("V", 4.3, 0.01, None), 0.05, 0.01), (("I", -0.05, 3.57), -0.7, -0.05), (("I", -0.05, 3.0), -0.12, -0.05)]]
    assert R.q_charge(rec) == pytest.approx(0.85, abs=1e-15) and R.q_discharge(rec) == pytest.approx(0.82, abs=1e-15) and R.q_cut(rec) == pytest.approx(0.70, abs=1e-15)


def test_t12_observables_subtract_the_unpressed_branch():
    p = dict(V1=3.8000, V2=3.8021, V10=3.8033, g=0.42, Qa=0.94, Qb=0.89, Qa357=0.86, Qb357=0.81, g357=0.40)
    u = dict(V1=3.8000, V2=3.7999, V10=3.7995, g=0.38, g357=0.37)
    o = R.observe(p, u)
    assert o["D2"] == pytest.approx(2.2, abs=1e-9) and o["D10"] == pytest.approx(3.8, abs=1e-9) and o["Grem"] == pytest.approx(0.04) and o["G"] == pytest.approx(0.05) and o["G357"] == pytest.approx(0.05)


def test_t12_cut_at_357_is_the_charge_when_the_voltage_passes_it():
    _, rec = R.play([_g(x=0.8)], [("I", -0.05, 3.57), ("I", -0.05, 3.0)])
    s = P.run([_g(x=0.8)], I=-0.05, V_lo=3.0, n_out=4000)
    q = np.interp(-3.57, -s["phi"], -0.05 * s["t"] / H)
    assert abs(R.q_cut(rec) + q) < 1e-6 and abs(R.q_discharge(rec) + s["q"]) < 1e-8 and R.q_discharge(rec) - R.q_cut(rec) > 0.01


def test_t12_slow_particle_map_reads():
    rec = [dict(step=s, q=q, T=1.0, stop="", cur=c) for s, q, c in [(("I", 0.1, 4.3), 0.80, 0.1), (("V", 4.3, 0.01, 10), 0.08, 0.01), (("I", -0.1, 3.0), -0.7, -0.1), (("R", 10), 0.0, 0.0), (("I", -0.05, 3.0), -0.09, -0.05)]]
    c = R.b_read(rec[:2], rec[2:])
    assert c["Qc"] == pytest.approx(0.88) and c["Qd"] == pytest.approx(0.79) and c["CE"] == pytest.approx(0.79 / 0.88) and c["cv_share"] == pytest.approx(0.08 / 0.88) and c["end_cur"] == -0.05


def test_t12_crossings_are_grid_intervals():
    v = [0.3, 1.0, 3.0, 10.0, 30.0, 100.0]
    m = [0.02, 0.18, 0.53, 0.96, 0.94, 0.97]
    assert R.crossing(v, m, 0.05) == (0.3, 1.0) and R.crossing(v, m, 0.5) == (1.0, 3.0)
    assert R.crossing(v, m, 0.95) == (30.0, 100.0)                                                    # 그보다 느린 시험값이 모두 0.95 이상인 자리
    assert R.crossing(v, [0.1, 0.5, 0.96, 0.97, 0.98, 0.99], 0.05) == (None, 0.3) and R.crossing(v, [0.1, 0.5, 0.96, 0.97, 0.98, 0.99], 0.95) == (1.0, 3.0)
    assert R.crossing(v, [0.0, 0.0, 0.0, 0.3, 0.69, 0.91], 0.95) == (100.0, None)


# ---------------------------------------------------------------------------------------------- 끝에서 끝까지 한 번
def test_one_truth_end_to_end():
    ts = [x for x in R.truths() if x["app"] == "chg" and x["soc"] == "0.5" and x["t1"] == 2]
    hit = next(x for x in ts if x["group"] == "G1" and x["ret"][0][:3] == (0.05, L.XT, 1.0))
    none = next(x for x in ts if x["group"] == "N0")
    res = R.solve_family([hit, none])
    a, b = res[hit["id"]], res[none["id"]]
    assert a["error"] is None and b["error"] is None
    step = L.step_mV(0.9, a["xc"], [(0.05, L.XT)])
    assert abs(a["xc"] - L.XC["0.5"]) < 0.01 and abs(a["D10"] - step) < 0.05 and 0.9 * step < a["D2"] <= step + 0.05
    assert abs(a["G"] - 0.05) < 2e-3 and abs(a["Grem"]) < 2e-3
    assert abs(b["D2"]) < 1e-6 and abs(b["D10"]) < 1e-6 and abs(b["G"]) < 1e-3 and abs(b["Grem"]) < 1e-9
    q, qa, z = a["Qb"], a["Qa"], R.Z["0.5"]
    hours = 3 * (q / 0.1 + q / 0.05) + 10 + z * q / 0.1 + 2 + 10 + (1 - z) * q / 0.05 + qa / 0.05        # 정전압 구간 (한 번에 1 h 안쪽 넷) 을 뺀 손셈
    assert a["li"] < 1e-6 and b["li"] < 1e-6 and hours < a["time_s"] / H < hours + 5
    assert abs(a["trace"][0][0]) == 0.0 and a["trace"][0][-1] == 10 * H and np.all(np.diff(a["trace"][0]) > 0) and a["trace"][1][-1] == a["V10"]


def test_slow_group_family_reads_the_body_and_the_third_cycle():
    """느린 무리가 있으면 첫 사이클과 셋째 사이클 · 본체와 전체 평균 · 유지 끝과 시험 상태가 서로 다르다 — 어느 것을 읽는지 본다"""
    t = _one(group="N2", app="chg", soc="0.5", t1=2, slow=("rw", 10.0))
    res = R.solve_family([t])
    a, u = res[t["id"]], res[R.base_id(t)]
    g, ra = R.play(R.front(t), R.steps_a())
    Qs = [R.q_discharge(ra[4 * k:4 * k + 4]) for k in range(3)]
    assert abs(a["Qb"] - Qs[2]) < 1e-9 and min(abs(Qs[2] - Qs[0]), abs(Qs[2] - Qs[1])) > 1e-5
    g, _ = R.play(g, R.steps_b("chg"))
    hold = P.mean(g[1].x)
    g, _ = R.play(g, R.steps_c("chg", "0.5", Qs[2]) + R.steps_d(2))
    body, slow = (P.mean(x.x) for x in g)
    assert abs(a["xhold"] - hold) < 1e-9 and abs(a["xc"] - body) < 1e-9 and abs(body - slow) > 0.02 and abs(hold - slow) > 1e-3
    assert a["D10"] == pytest.approx(1e3 * ((a["V10"] - a["V1"]) - (u["V10"] - u["V1"])), abs=1e-9) and a["D10"] < -1.0 and abs(u["V10"] - u["V1"]) > 1e-4
    xm = (0.85 * body + 0.05 * slow) / 0.9
    assert abs(a["V10"] - float(L.U(xm))) < 3e-4                                                    # 느린 무리가 본체와 같아지면 새 평균 조성으로 간다


def test_discharge_approach_reads_the_other_side():
    t = next(x for x in R.truths() if x["group"] == "G1" and x["app"] == "dis" and x["soc"] == "0.5" and x["t1"] == 2 and x["ret"][0][:3] == (0.05, L.X0, 1.0))
    a = R.solve_family([t])[t["id"]]
    assert abs(a["D10"] - L.step_mV(0.9, a["xc"], [(0.05, L.X0)])) < 0.05 and a["D10"] < -15 and abs(a["G"] - 0.05) < 2e-3 and abs(a["Grem"]) < 2e-3
    assert 0 < a["Qa357"] < a["Qa"] and 0 < a["Qb357"] < a["Qb"]


def test_a_failing_truth_is_reported_and_does_not_hide_the_others():
    ok = _one(group="N0", app="chg", soc="0.5", t1=2)
    bad = dict(next(x for x in R.truths() if x["group"] == "G1" and x["app"] == "chg" and x["soc"] == "0.5" and x["t1"] == 2), id="망가뜨린 것", ret=[(0.05, 1.5, 1.0, 1.0)])
    res = R.solve_family([bad, ok])
    assert res["망가뜨린 것"]["error"] and res[ok["id"]]["error"] is None


def test_lithium_ledger_error_is_measured():
    a, b = [_g(0.9, x=0.6), _g(0.1, x=0.5)], [_g(0.9, x=0.6 - 0.1 * L.W / 0.9), _g(0.1, x=0.5)]
    assert P.li_error(a, b, 0.1) < 1e-12 and abs(P.li_error(a, b, 0.11) - 0.01 / 0.11) < 1e-12 and abs(P.li_error(a, a, 1e-4) - 0.01) < 1e-12


def test_slow_particle_map_one_run():
    a = R.b_solve(next(r for r in R.b_runs() if r["id"].startswith("O2|w0.1|fw0|")))
    b = R.b_solve(next(r for r in R.b_runs() if r["op"] == "O2" and r["kind"] == "none" and r["scale"] > 1))
    assert a["error"] is None and b["error"] is None and len(a["cycles"]) == 3
    assert all(abs(x["Qd"] - 0.9 * y["Qd"]) < 1e-6 and abs(x["Qc"] - 0.9 * y["Qc"]) < 1e-6 for x, y in zip(a["cycles"], b["cycles"]))     # §7 ② (b) 의 짝
    assert all(abs(x["x_slow"] - L.X0) < 1e-10 for x in a["cycles"]) and 0.85 < a["cycles"][2]["Qd"] < 0.9
