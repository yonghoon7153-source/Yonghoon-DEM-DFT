"""C2a 이어가기 시험 — 바뀐 것 하나 (S11 (a)′ 의 둘째 조건 · 설계서 §12-8) 만 본다. 나머지 81 시험은 ../c2a_20261224/test_c2a.py 그대로이고 따로 돌린다.
진단 전용 · 인용 금지. RED 를 먼저 본다 (모듈이 없으면 시험이 하나씩 실패한다)."""
import importlib
import json
import os
import sys
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "c2a_20261224"
for _p in (HERE.parent / "c1_20261124", HERE.parent / "c2_20261224", Path(os.environ["C1_COPY"]).resolve(), OLD, HERE):
    sys.path.insert(0, str(_p))

import c2_knobs as K  # noqa: E402
import c2a_fit as F  # noqa: E402
import c2a_judge as J  # noqa: E402
import c2a_nodes as N  # noqa: E402


def _mod(name):
    try:
        return importlib.import_module(name)
    except ModuleNotFoundError as e:
        if e.name != name:
            raise
        return None


S = _mod("c2a_judge3")
STD = {0.0: dict(lam_K=0.0, lam_A=50.0), 1.0: dict(lam_K=50.0, lam_A=0.0), 0.5: dict(lam_K=50.0, lam_A=50.0)}


def _cmp(s, **k):
    return S.s11_compare(s, dict(STD[s], s_hat=s, chi2_min=0.0), dict(dict(STD[s], s_hat=s, chi2_min=0.0), **k))


@pytest.mark.parametrize("s, own, opposite", [(0.0, "lam_K", "lam_A"), (1.0, "lam_A", "lam_K")])
def test_pure_truth_is_judged_on_the_opposite_hypothesis_only(s, own, opposite):
    r = _cmp(s, **{own: 3.85})                                                                  # 참인 가설이 새로 배제됨 → 통과 · 뒤집힘은 남는다 (문장의 '격자 몫')
    assert r["pass"] and r["flip"] and not r["flip_used"]
    assert _cmp(s, **{own: 3.84})["flip"] is False
    r = _cmp(s, **{opposite: 3.84})                                                             # 상대 가설의 배제가 사라짐 → 실패
    assert not r["pass"] and r["flip"] and r["flip_used"]
    assert _cmp(s, **{opposite: 3.85})["pass"]
    assert not _cmp(s, **{own: 3.85, opposite: 3.84})["pass"]


@pytest.mark.parametrize("which", ["lam_K", "lam_A"])
def test_mixed_truth_still_needs_both(which):
    r = _cmp(0.5, **{which: 3.84})
    assert not r["pass"] and r["flip_used"]
    assert _cmp(0.5, **{which: 3.85})["pass"]


@pytest.mark.parametrize("s", [0.0, 0.5, 1.0])
def test_bias_limit_is_unchanged_and_chi2_is_only_recorded(s):
    assert _cmp(s, s_hat=s + 0.02)["pass"] and _cmp(s, s_hat=s - 0.02)["pass"]
    assert not _cmp(s, s_hat=s + 0.0201)["pass"] and not _cmp(s, s_hat=s - 0.0201)["pass"] and not _cmp(s, s_hat=float("nan"))["pass"]
    assert _cmp(s, chi2_min=500.0)["pass"] and _cmp(s, chi2_min=500.0)["grid_share"] and not _cmp(s, chi2_min=1.0)["grid_share"]


def test_a_truth_without_a_rule_is_refused():
    with pytest.raises(KeyError):
        S.s11_compare(0.375, dict(STD[0.5], s_hat=0.375, chi2_min=0.0), dict(STD[0.5], s_hat=0.375, chi2_min=0.0))


def _fake_noise_free(change):
    def fake(g, p, d, V, panels=K.PANELS):
        out = []
        for pn in panels:
            for name in V:
                for sg in K.SIGS:
                    st = K.s_true(name.split("/")[-1])
                    r = {"name": name, "s_true": st, "pulse": p, "dt": K.DTS[d], "sigma": sg, "panel": pn, "s_hat": st, "w_hat": -1.0, "chi2_min": 0.0, "chi2_true": 0.0, **STD[st]}
                    change(r)
                    out.append(r)
        return out
    return fake


def test_the_s11_step_really_uses_the_narrowed_rule(tmp_path, monkeypatch):
    """단계 전체 (main → run_s11 → 종료 코드 · json · 문장 조건) — 순수 truth 의 자기 가설이 뒤집힌 줄은 멈춤이 아니라 그 관측의 '격자 몫' 이다."""
    (tmp_path / "n" / "fine").mkdir(parents=True)
    for v in N.FINE:
        for t in N.FINE_TRUTHS:
            np.savez(tmp_path / "n" / "fine" / f"{v}_{t}.npz", V=np.zeros((12, 3)))
    monkeypatch.setattr(J, "s11_compare", J.s11_compare)                                        # 끝나면 원래 함수로 되돌린다
    monkeypatch.setattr(F, "load_group", lambda out, sh, wa, grid: {"shape": sh, "Wa": wa, "truth": {t: None for t in K.TRUTHS}})

    def go(truth, field, value):
        def change(r):
            if (r["name"], r["pulse"], r["panel"], r["dt"], r["sigma"]) == (f"a/{truth}", 5, "N2", 1e-4, 1e-4):
                r[field] = value
        monkeypatch.setattr(F, "noise_free", _fake_noise_free(change))
        rc = S.main(["s11", "--nodes", str(tmp_path / "n"), "--fit", str(tmp_path / "f"), "--tables", str(tmp_path / "t"), "--grid", "uw"])
        return rc, json.loads((tmp_path / "t" / "s11.json").read_text()), J.grid_conditions(json.loads((tmp_path / "f" / "s11_rows.json").read_text()))
    for truth, field in (("s1", "lam_A"), ("s0", "lam_K")):                                     # 자기 가설
        rc, j, cond = go(truth, field, 4.0)
        assert (rc, j["pass"], j["n_judged"], j["n_fail"], j["n_flip_own"], j["n_flip_opposite"]) == (0, True, 108, 0, 1, 0)
        assert cond("N2", 1e-4, 1e-4)["격자 몫"] == [5] and cond("N2", 1e-3, 1e-4)["격자 몫"] == [] and cond("N1", 1e-4, 1e-4)["격자 몫"] == []
    for truth, field in (("s1", "lam_K"), ("s0", "lam_A"), ("s0.5", "lam_K"), ("s0.5", "lam_A")):
        rc, j, _ = go(truth, field, 1.0)
        assert (rc, j["pass"], j["n_fail"], j["n_flip_opposite"]) == (3, False, 1, 1)
    rc, j, _ = go("s1", "s_hat", 1.0201)
    assert (rc, j["pass"], j["n_fail"]) == (3, False, 1)
