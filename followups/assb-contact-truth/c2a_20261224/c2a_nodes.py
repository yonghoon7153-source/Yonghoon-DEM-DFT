"""C2a 마디 · 확인점 · 정밀 묶음 · 오적합 truth 의 풀이와 텐서곱 스플라인 가중치.
설계서 DESIGN_C2_v1.md §2-5 · §5 (S10 · S11) · §6 (③ · ④ · ⑦) · §12-5 (S10′) · §12-6 의 7 · 13. 진단 전용 · 인용 금지.

사용: python -B c2a_nodes.py <plumb|nodes|check|fine|mis> --out <dir> [--shape G05|G2 --Wa 10|0.1] [--grid std|u|w|uw] [--variant a|b --truth s0]
묶음마다 바로 <out>/<nodes|check|fine|mis>/<이름>.npz (V (12, n_t) · li (12) · n_pulse — C1 c1a 와 같은 꼴) 로 쓴다.
종료 코드: 0 정상 · 3 = 중단 규칙 ③ (Li 수지) · ④ (해법 실패 비율) · 4 = ⑦ (벽시계 · 디스크). 환경변수 C1_COPY · C1_T0."""
from __future__ import annotations

import argparse
import itertools
import os
import re
import shutil
import sys
import time
from pathlib import Path

import numpy as np
from scipy.interpolate import CubicSpline

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "c1_20261124"))
sys.path.insert(0, str(HERE))

import c1_grid as cg  # noqa: E402
import c1_memguard as mg  # noqa: E402
import c1_truth as tr  # noqa: E402
import c2_knobs as K  # noqa: E402

SPK = HERE.parent / "c1_20261124" / "spikes6"
LI_LIMIT, FAIL_FRAC = cg.LI_LIMIT, cg.FAIL_FRAC               # 1e-6 · 5 %
DISK_MIN = 2_000_000_000
TIME_MIN = 60.0
PLANNED = 220 + 24 + 6                                       # 마디 · 확인점 · 정밀 묶음
EXTRA = {"std": 0, "u": 200 + 16, "w": 176 + 8, "uw": 536 + 24}   # S10′ 가 켜지면 더해지는 묶음 (마디 + 새 확인점)
STEP = {"std": (4, 4), "u": (8, 4), "w": (4, 8), "uw": (8, 8)}     # 1 을 몇으로 나누나 (u · w)
FINE = {"a": {"var_pts": cg.VAR_FINE, "rtol": cg.TOL_FINE, "atol": cg.TOL_FINE},                               # S11 (a) NU(160) · x 80 · 1e-10
        "b": {"var_pts": {"x_s": 160, "x_p": 160, "r_p": 80}, "rtol": 1e-9, "atol": 1e-9}}                      # S11 (b) NU(80) · x 160 · 1e-9
FINE_GROUP = ("G05", 0.1)                                    # C1 수렴 셀
FINE_TRUTHS = ("s0", "s0.5", "s1")
CHECK_U, CHECK_W = [(-0.125, -1.0), (-0.375, -1.0), (-0.625, -1.0), (-0.875, -1.0)], [(-0.5, -0.875), (-0.5, -1.125)]
NEW_U, NEW_W = [(-0.0625, -1.0), (-0.3125, -1.0), (-0.5625, -1.0), (-0.9375, -1.0)], [(-0.5, -0.9375), (-0.5, -1.0625)]


# -------------------------------------------------------------------------------------------- 마디 · 확인점
def grid_axes(g: str = "std"):
    nu, nw = STEP[g]
    return np.arange(-2 * nu, nu // 2 + 1) / nu, np.arange(-3 * nw // 2, -nw // 2 + 1) / nw


def node_list(g: str = "std") -> list:
    """std: truth 셋 → A 선 (u = w) → K 선 (u = 0) → 나머지. 다른 격자: std 에 없는 점만 (S10′ 의 추가분)."""
    U, W = grid_axes("std")
    first = [K.truth_uw(t) for t in ("s0", "s0.5", "s1")] + [(float(w), float(w)) for w in W if w != -1.0] + \
            [(0.0, float(w)) for w in W if w != -1.0]
    std = first + [p for p in ((float(u), float(w)) for u, w in itertools.product(U, W)) if p not in first]
    if g == "std":
        return std
    return [p for p in ((float(u), float(w)) for u, w in itertools.product(*grid_axes(g))) if p not in std]


def checkpoints(g: str = "std") -> list:
    """S10 의 확인점. 대체 (S10′) 뒤에는 옛 점이 마디가 되므로 새 칸의 가운데로 옮긴다 (§12-6 의 7)."""
    return {"std": CHECK_U + CHECK_W, "u": NEW_U, "w": NEW_W, "uw": NEW_U + NEW_W}[g]


def node_name(shape: str, Wa: float, u: float, w: float) -> str:
    return f"{shape}_Wa{Wa:g}_u{u + 0.0:+.4f}_w{w + 0.0:+.4f}"


def parse_name(name: str) -> tuple:
    m = re.fullmatch(r"(G05|G2)_Wa([0-9.]+)_u([+-][0-9.]+)_w([+-][0-9.]+)", name)
    return m[1], float(m[2]), float(m[3]) + 0.0, float(m[4]) + 0.0


class Basis:
    """u · w 마디 위 텐서곱 3 차 스플라인 (not-a-knot) 의 가중치: V(u, w) = Σ_k c_k(u, w)·V_k · k = iu·n_w + iw."""

    def __init__(self, u_nodes, w_nodes):
        self.u, self.w = np.asarray(u_nodes, float), np.asarray(w_nodes, float)
        self._bu = CubicSpline(self.u, np.eye(self.u.size), bc_type="not-a-knot")
        self._bw = CubicSpline(self.w, np.eye(self.w.size), bc_type="not-a-knot")
        self.ref = int(np.flatnonzero(self.u == 0.0)[0]) * self.w.size + int(np.flatnonzero(self.w == -1.0)[0])

    def bu(self, u, d: int = 0):
        return self._bu(np.asarray(u, float), d)

    def bw(self, w, d: int = 0):
        return self._bw(np.asarray(w, float), d)

    def weights(self, u, w, du: int = 0, dw: int = 0) -> np.ndarray:
        a, b = np.atleast_2d(self.bu(np.atleast_1d(u), du)), np.atleast_2d(self.bw(np.atleast_1d(w), dw))
        return (a[:, :, None] * b[:, None, :]).reshape(a.shape[0], -1)


# -------------------------------------------------------------------------------------------- 풀이
def bundle(model, solver, sim, d, R, pulses=None):
    """12 펄스 묶음 (C1 run_bundle 그대로). pulses 를 주면 그것만 (배관 전용)."""
    if pulses is None:
        return cg.run_bundle(model, solver, sim, d, R)
    V, li = [], []
    for s, amp, sgn in pulses:
        r = tr.run_pulse_lean(model, solver, sim, d, x_start=R["soc_x"][str(s)], I_A=R["pulse_I_A"][amp + sgn])
        V.append(r["V"])
        li.append(r["li_rel_with_dl"])
    return np.array(V), np.array(li), r["n_pulse"]


def budget_left() -> float:
    return cg.budget_left()


def disk_free(path) -> float:
    return float(shutil.disk_usage(path).free)


def li_bad(li) -> bool:
    return not bool(np.all(np.asarray(li) <= LI_LIMIT))       # 비유한도 위반으로 센다


def fail_over(n_fail: int, planned: int) -> bool:
    return bool(n_fail > FAIL_FRAC * planned)


def read_records(root) -> list:
    return [r for p in sorted(Path(root).rglob("*_runs.jsonl")) for r in cg.read_jsonl(p)]


def solve_list(items, mss, R, out, *, tag: str, planned: int, count_root=None) -> int:
    """items = [(이름, 입력 사전)] 를 차례로 풀어 묶음마다 바로 쓴다. 이미 있는 것은 건너뛴다 (이어 돌리기)."""
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    log = out / f"{tag}_runs.jsonl"
    for name, d in items:
        dst = out / f"{name}.npz"
        if dst.exists():
            continue
        if budget_left() < TIME_MIN or disk_free(out) < DISK_MIN:
            cg.append_jsonl(log, {"run": name, "status": "stop_rule7"})
            print(f"STOP ⑦ (벽시계 · 디스크) — {name} 앞에서 멈춤", flush=True)
            return 4
        t0 = time.time()
        try:
            V, li, n_pulse = bundle(*mss, d, R)
        except Exception as e:                                # 해법 실패 — 조용히 빼지 않는다
            cg.append_jsonl(log, {"run": name, "status": "solver_fail", "error": repr(e)[:300]})
            n_fail = len({r["run"] for r in read_records(count_root or out) if r["status"] == "solver_fail"})
            print(f"해법 실패 — {name} (지금까지 {n_fail})", flush=True)
            if fail_over(n_fail, planned):
                print(f"STOP ④ — 실패 {n_fail} / 계획 {planned}", flush=True)
                return 3
            continue
        tmp = out / f"{name}.tmp.npz"
        np.savez_compressed(tmp, V=V, li=li, n_pulse=n_pulse)
        os.replace(tmp, dst)
        cg.append_jsonl(log, {"run": name, "status": "ok", "elapsed_s": round(time.time() - t0, 2), "li_max": float(np.max(li)),
                              "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())})
        if li_bad(li):
            print(f"STOP ③ (Li 수지 > {LI_LIMIT:g}) — {name}", flush=True)
            return 3
    return 0


def _build(shape, **kw):
    return tr.build_model(shape, **kw)


def plumb(a, R) -> int:
    """배관 점검: 마디 2 · 펄스 2 · 실현 2 + 가장 무거운 실제 경우 (NU(160) · 1e-10 Tafel 펄스). 결과는 버리고 숫자를 찍지 않는다."""
    import c1_analyze as ca
    import c1_observe as ob
    tmp = Path(a.out) / "plumb"
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    base = tr.base_inputs(shape="G05", Wa=0.1, x_mid=R["x_mid"])
    mss = _build("G05")
    two = [K.PULSES[0], K.PULSES[3]]                         # 선형 + · Tafel −
    for u, w in ((0.0, -1.0), (-1.0, -1.0)):
        V, li, n_pulse = bundle(*mss, K.knobs_uw(u, w, base=base), R, pulses=two)
        np.savez_compressed(tmp / f"{node_name('G05', 0.1, u, w)}.npz", V=V, li=li, n_pulse=n_pulse)
        z = np.load(tmp / f"{node_name('G05', 0.1, u, w)}.npz")
        for dt in K.DTS:
            idx = ca.obs_index(dt, int(z["n_pulse"]))[3]
            for m in range(2):
                y = ob.noisy(z["V"][0][idx], 1e-4, K.noise_seed("s0", K.cell_name("G05", 0.1, two[0]), dt, 1e-4, m))
                assert y.shape == idx.shape and np.all(np.isfinite(y))
    del mss
    fine = _build("G05", output_variables=list(tr.PULSE_KEEP), **FINE["a"])
    V, li, _ = bundle(*fine, K.knobs_uw(-1.0, -1.0, base=base), R, pulses=[K.PULSES[2]])
    assert np.all(np.isfinite(V)) and np.all(np.isfinite(li))
    shutil.rmtree(tmp)
    print("배관 점검: 예외 없음 (결과 버림)", flush=True)
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("plumb", "nodes", "check", "fine", "mis"))
    ap.add_argument("--out", required=True)
    ap.add_argument("--shape", choices=tr.SHAPES)
    ap.add_argument("--Wa", type=float)
    ap.add_argument("--grid", default="std", choices=tuple(STEP))
    ap.add_argument("--variant", choices=tuple(FINE))
    ap.add_argument("--truth", choices=FINE_TRUTHS)
    a = ap.parse_args(argv)
    R = cg.reg(SPK)
    root = Path(a.out)
    if a.cmd == "plumb":
        return plumb(a, R)
    planned = PLANNED + EXTRA[a.grid]
    if a.cmd == "fine":
        sh, wa = FINE_GROUP
        base = tr.base_inputs(shape=sh, Wa=wa, x_mid=R["x_mid"])
        items = [(f"{a.variant}_{a.truth}", K.knobs_uw(*K.truth_uw(a.truth), base=base))]
        mss = _build(sh, output_variables=list(tr.PULSE_KEEP), **FINE[a.variant])
        return solve_list(items, mss, R, root / "fine", tag=f"{a.variant}_{a.truth}", planned=planned, count_root=root)
    base = tr.base_inputs(shape=a.shape, Wa=a.Wa, x_mid=R["x_mid"])
    if a.cmd == "mis":
        items = [(f"{k}_{a.shape}_Wa{a.Wa:g}", K.mis_inputs(k, base=base)) for k in ("M2", "M1")]
    else:
        pts = node_list(a.grid) if a.cmd == "nodes" else checkpoints(a.grid)
        items = [(node_name(a.shape, a.Wa, u, w), K.knobs_uw(u, w, base=base)) for u, w in pts]
    tag = f"{a.shape}_Wa{a.Wa:g}" + ("" if a.grid == "std" else f"_{a.grid}")
    return solve_list(items, _build(a.shape), R, root / a.cmd, tag=tag, planned=planned, count_root=root)


if __name__ == "__main__":
    rc = main()
    sys.exit(mg.rusage_exit_hook() or rc)
