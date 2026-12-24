"""C2a 노브 — (u, w) → C1 입력 사전 · truth 넷 · 오적합 truth 둘 · 칸 이름 · 잡음 열쇠.
설계서 DESIGN_C2_v1.md §1-1 · §2-1 – §2-3 · §2-10 · §12-6 의 2 · 3. 진단 전용 · 인용 금지.

u = log₂ f_A (면적 몫) · v = log₂ f_k (`j₀` 몫) · w = u + v = log₂ P. k₀ × 2^w · c_dl × 2^u · 나머지 그대로 (R3 · R5)."""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "c1_20261124"))

import c1_truth as tr  # noqa: E402

TRUTHS = ("s0", "s0.5", "s1", "s0.375")                      # 앞 셋 = 마디 위 · 마지막 = 마디 밖 대조 (문장에 안 씀)
_TRUTH_UW = {"s0": (0.0, -1.0), "s0.5": (-0.5, -1.0), "s1": (-1.0, -1.0), "s0.375": (-0.375, -1.0)}
GROUPS = tuple((sh, wa) for wa in (10.0, 0.1) for sh in ("G05", "G2"))                      # 셀 넷 (모양 · Wa)
PULSES = [(s, amp, sgn) for s in (0.8, 0.5, 0.2) for amp in ("lin", "taf") for sgn in ("+", "-")]   # = c1_grid.PULSES (시험이 확인)
DTS = (1e-4, 1e-3, 1e-2, 1e-1, 1.0)
SIGS = (1e-4, 1e-3)
PANELS = ("N0", "N1", "N2")                                  # 없음 · ΔR0 · ΔR0 + ΔV₀
M = 20
M1_BETA = 0.5


def truth_uw(name: str) -> tuple:
    return _TRUTH_UW[name]


def s_true(name: str) -> float:
    u, w = _TRUTH_UW[name]
    return abs(u / w)


def knobs_uw(u: float, w: float, *, base: dict, beta: float = 1.0) -> dict:
    """(u, w) 의 입력 사전. beta ≠ 1 은 M1 (R5 부분 성립 — 이중층이 β·u 만큼만 움직인다) 전용."""
    d = tr.knob_inputs("K", 1.0, base=base)                  # 신품 사전을 C1 의 길로 만든다 (θ · LAM · σ_s 배수 = 1)
    d["k0"] = base["k0"] * 2.0 ** w
    d["c_dl"] = base["c_dl"] * 2.0 ** (beta * u)
    return d


def mis_inputs(kind: str, *, base: dict) -> dict:
    """§2-10: M2 = C1 의 AD 팔 f 0.5 · M1 = 순수 면적 (s 1 · P 0.5) 인데 c_dl × f_A^0.5."""
    if kind == "M2":
        return tr.knob_inputs("AD", 0.5, base=base)
    if kind == "M1":
        return knobs_uw(-1.0, -1.0, base=base, beta=M1_BETA)
    raise ValueError(kind)


def cell_name(shape: str, Wa: float, pulse) -> str:
    s, amp, sgn = pulse
    return f"{shape}|Wa{Wa:g}|SOC{s}|{amp}{sgn}"


def cells() -> list:
    return [cell_name(sh, wa, p) for sh, wa in GROUPS for p in PULSES]


def noise_key(truth: str, cell: str, dt: float, sigma: float, m: int) -> str:
    """판 (N0 · N1 · N2) 은 열쇠에 없다 — 셋이 같은 실현을 짝으로 쓴다."""
    return f"c2a|{truth}|{cell}|dt{dt:g}|sv{sigma:g}|m{m}"


def noise_seed(truth: str, cell: str, dt: float, sigma: float, m: int) -> int:
    return tr.seed_for(noise_key(truth, cell, dt, sigma, m))
