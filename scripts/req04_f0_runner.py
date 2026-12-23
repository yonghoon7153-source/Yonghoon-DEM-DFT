#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""W_ad 요청문_04 ③ 펠릿 — F0 실행기 (400 MPa 에 닿는가 · 힘 판독이 맞는가).

몫: 보이드 연속체가 '어느 입계부터 손상되나' 를 답할 때 쓸 약한 입계 분포를, 이 DEM 이 기술적으로 낼 수 있는지 먼저 본다.
등록 = docs/reviews/w_ad_req04_pellet_prereg_draft_v7_20261222.md (v7.2 · 12-23 봉인).  숫자마다 그 글의 줄을 단다 (`REG`).

    python3 scripts/req04_f0_runner.py plan                                   # 숫자 · 등록에 없는 선택 · 기대 걸음 (아무것도 안 돈다)
    python3 scripts/req04_f0_runner.py check --lmp <실행본>                    # 봉인 · 숫자 · 실행본 점검 (등록 런 없음)
    python3 scripts/req04_f0_runner.py known --lmp <실행본> --out <새 폴더>      # 다른 숫자로 알려진 답 시험 (등록 런 없음)
    python3 scripts/req04_f0_runner.py f01 --lmp <실행본> --out <폴더> --choices <파일> --go "1저자 GO 2026-12-24" --cap-hours 1 --cap-gb 4
    (f02 … f07 도 같은 꼴 · 선택 파일과 다르게 정한 칸은 `--set 칸=값` · 넘음이 아닌 앞 항목을 두고 가려면 `--despite f04` 처럼 이름을 댄다)
    python3 scripts/req04_f0_runner.py status --out <폴더>  ·  bundle --out <폴더>

- F0 의 등록 런은 `--go` (1저자의 말과 날짜) · 자원 상한 · 등록에 없는 선택 파일이 모두 있을 때만 시작한다.  앞 항목이 넘음이 아니면 거부한다.
- 빠진 값 · 비유한 값 · 이미 있는 폴더 = 거부 (rc 2).  도는 중 실패 = 기술 중지 (rc 3) — 스스로 다시 돌리지 않는다.
- 단위 = LAMMPS micro: 길이 µm · 시간 µs · 질량 pg · 힘 nN · 압력 kPa · 에너지 fJ · 속도 µm/µs = m/s · 감쇠 pg/µs.
"""
from __future__ import annotations

import argparse
import datetime
import gzip
import hashlib
import json
import math
import os
import platform
import queue
import random
import re
import shutil
import subprocess
import sys
import threading
import time
import traceback
from pathlib import Path
from typing import Dict, Iterable, List, NamedTuple, Optional, Sequence, Tuple

_HERE = Path(__file__).resolve().parent
ROOT = _HERE.parent
sys.path.insert(0, str(_HERE))

import check_req04_seal  # noqa: E402
import req04_f0_judge as judge_mod  # noqa: E402
import req04_weak_boundary as wb  # noqa: E402
from req03_trackb_bpm_mapping import hertz_force_micro, map_bpm_bond  # noqa: E402

REG_DOC = "docs/reviews/w_ad_req04_pellet_prereg_draft_v7_20261222.md"
CHOICES_FILE = "docs/reviews/w_ad_req04_f0_runner_20261223/choices_proposed.json"
PIN_COMMIT = "098ffdefa525"                                    # 등록 L162 의 상류 핀 (= stable_30Sep2026_update1)
PIN_VERSION = "30 Sep 2026 - Update 1"
PIN_LMP_SHA256 = "228499ff3f0e7efa6c12d0d0a7026bcd087cb0adb643d4549e89235969e6bb67"      # 요청 3 (트랙 B) 이 쓴 실행본


PYTHON_NOW = sys.version_info[:2]


class Refuse(Exception):
    """시작하지 않는다 — 입력이 등록이나 계약과 다르다 (rc 2)."""


class TechnicalStop(Exception):
    """도는 중 기술 중지 — 고쳐서 1저자가 다시 승인할 때까지 멈춘다 (rc 3)."""


# ───────────────────────── 1. 등록 숫자 (값 · 등록 글의 줄 · 그 줄에 있는 글자) ─────────────────────────

class Reg(NamedTuple):
    value: object
    line: int
    text: str


REG: Dict[str, Reg] = {
    # 재료 · 결합 (§3-1)
    "R0_um": Reg(0.5, 141, "R 0.5 µm 단분산"),
    "rho": Reg(1.64, 141, "ρ 1.64"),
    "r_s": Reg(1.0, 142, "r_s 1 [가정]"),
    "a_fixed_um": Reg(0.25, 144, "고정 a_b = 0.25 µm"),
    # S0 (§4-1)
    "N": Reg(2112, 191, "2,112"),
    "L_um": Reg(12.0, 192, "12.0 µm"),
    "phi0": Reg(0.55, 193, "0.55 ± 0.02"),
    "phi0_tol": Reg(0.02, 193, "± 0.02"),
    # S1 · S2
    "v_S1": Reg({10: 0.2, 100: 0.5, 400: 0.5}, 195, "10 MPa → 0.2 m/s · 100 · 400 MPa → 0.5 m/s"),
    "band": Reg(0.01, 196, "P_fab ± 1 %"),
    "hold_S1_steps": Reg(20000, 196, "2 × 10⁴ 걸음"),
    "ke_ratio": Reg(1e-4, 196, "KE/W_comp ≤ 10⁻⁴"),
    "v_S2": Reg(0.2, 197, "0.2 m/s"),
    "sig_S2_MPa": Reg(0.05, 198, "≤ 0.05 MPa"),
    "settle_S2_steps": Reg(5000, 198, "5 × 10³ 걸음 연속"),
    # S4 (F0-7)
    "P_op_MPa": Reg((2.5, 3.0), 179, "2.5 → 3.0 MPa"),
    "v_S4": Reg(0.1, 201, "0.1 m/s"),
    "hold_S4_steps": Reg(10000, 202, "1 × 10⁴ 걸음"),
    "record_every": Reg(100, 202, "100 걸음마다"),
    "zeta_damp": Reg(0.08, 210, "0.08 (주)"),
    "step_cap_factor": Reg(3, 212, "기대 걸음의 3 배"),
    "retries": Reg(0, 212, "재시도 0"),
    # F0 전 기준표 (§8-1)
    "E_GPa": Reg(22.06, 555, "22.06 GPa"),
    "nu": Reg(0.356, 555, "0.356"),
    "Y_GPa": Reg(0.20, 556, "0.20 GPa"),
    "dgamma": Reg(0.0, 557, "| 0 |"),
    "psi_b": Reg(0.08, 558, "| ψ_b | 0.08 |"),
    "mu_t": Reg(0.3, 559, "0.3 (벽 = 위 · 아래 판 0)"),
    "mu_wall": Reg(0.0, 559, "벽 = 위 · 아래 판 0"),
    "mu_roll": Reg(0.0, 560, "| µ_roll | 0 |"),
    "kt_num": Reg(2, 561, "(2/7) E R₀"),
    "kt_den": Reg(7, 561, "(2/7) E R₀"),
    "t_p": Reg(50, 562, "| t_p | 50 |"),
    "eta_factor": Reg(1.0e4, 563, "η_n = 1e4 ρ R_mean² v_p kg/s"),
    "x_gt": Reg(1.0, 563, "x_γ,t = 1.0"),
    "overlap_max": Reg(0.95, 564, "δ^max_geo / R ≤ 0.95"),
    "dt_factor": Reg(0.08, 567, "Δt = 0.08√(m/k)"),
    "bin_rel": Reg(0.02, 568, "≤ 0.02 a_c,req"),
    "slope_low": Reg(0.5, 571, "100 % → 50 %"),
    "slope_low_check": Reg(0.7, 571, "100 % → 70 %"),
    "slope_points": Reg(4, 571, "4 점 미만"),
    "phi_window": Reg({10: (0.60, 0.78), 100: (0.68, 0.86), 400: (0.78, 0.96)}, 572, "φ [0.60, 0.78] · [0.68, 0.86] · [0.78, 0.96]"),
    # F0 단계 (§8-2) · 열린 것 (§11)
    "hertz_tol": Reg(0.01, 582, "Hertz 상대오차 ≤ 1 %"),
    "energy_tol": Reg(1e-3, 586, "요동 ≤ 10⁻³"),
    "dt_div": Reg((200, 400), 586, "T_b,min/200 (예비 /400)"),
    "W_F07": Reg(0.28, 587, "W 0.28"),
    "plate_clip": Reg(0.001, 649, "최대 ±0.1 %"),
    "force_tol": Reg(1e-6, 653, "상대 ≤ 10⁻⁶"),
}

DEMO_SEED = 777


def registered_numbers() -> dict:
    return check_numbers({k: r.value for k, r in REG.items()})


def demo_numbers() -> dict:
    """점검용 숫자 — 등록한 침대 · 물성 · 압력이 아니다 (코드가 맞는지만 본다)."""
    num = {k: r.value for k, r in REG.items()}
    num.update(R0_um=0.4, rho=2.0, a_fixed_um=0.18, N=60, L_um=3.2, phi0=0.52, v_S1={25: 0.6, 60: 1.0}, eta_factor=2.5e3, hold_S1_steps=2000, v_S2=0.8,
               settle_S2_steps=1000, P_op_MPa=(4.0, 5.0), v_S4=0.3, E_GPa=15.0, nu=0.30, Y_GPa=0.15, psi_b=0.10, mu_t=0.4,
               phi_window={25: (0.0, 1.0), 60: (0.0, 1.0)}, W_F07=0.40)
    return check_numbers(num)


def _finite(name: str, x) -> None:
    if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x):
        raise Refuse(f"숫자가 아니거나 유한하지 않다: {name} = {x!r}")


def check_numbers(num: dict) -> dict:
    """빠진 칸 · 남는 칸 · 수가 아닌 값 · 비유한 값을 거부한다 (기본값으로 채우지 않는다)."""
    missing, extra = sorted(set(REG) - set(num)), sorted(set(num) - set(REG))
    if missing or extra:
        raise Refuse(f"숫자 표가 맞지 않다: 빠짐 {missing} · 남음 {extra}")
    for k, v in num.items():
        if isinstance(v, dict):
            for p, x in v.items():
                _finite(f"{k} 의 압력", p)
                for y in (x if isinstance(x, tuple) else (x,)):
                    _finite(f"{k}[{p}]", y)
        elif isinstance(v, tuple):
            for y in v:
                _finite(k, y)
        else:
            _finite(k, v)
    for k in ("R0_um", "rho", "L_um", "E_GPa", "Y_GPa", "v_S2", "v_S4", "dt_factor", "record_every"):
        if num[k] <= 0:
            raise Refuse(f"양수여야 한다: {k} = {num[k]!r}")
    if not 0 < num["nu"] < 0.5 or not 0 < num["phi0"] < 0.64:
        raise Refuse("nu 나 phi0 가 범위 밖이다")
    return num


GPA, MPA = 1.0e6, 1.0e3                                        # → kPa


def derive(num: dict, P_MPa) -> dict:
    """등록 숫자에서 나오는 값 (LAMMPS micro 단위).  제작압이 표에 없으면 거부한다."""
    if P_MPa not in num["v_S1"]:
        raise Refuse(f"판 속도가 정해지지 않은 제작압 {P_MPa!r}")
    R0, v = num["R0_um"], num["v_S1"][P_MPa]
    vol = 4.0 / 3.0 * math.pi * R0 ** 3
    m = num["rho"] * vol                                       # g/cm³ = pg/µm³
    kappa = num["E_GPa"] / (3.0 * (1.0 - 2.0 * num["nu"]))
    dt = num["dt_factor"] * math.sqrt(m / (kappa * GPA * R0))
    H0 = num["N"] * vol / (num["phi0"] * num["L_um"] ** 2)
    steps = H0 * (1.0 - num["phi0"]) / (v * dt) + num["hold_S1_steps"]
    # 고체의 음향 임피던스 √(ρ M) · M = 구속 탄성률 — 어떤 침대의 ρc 도 이보다 크지 않다 (판 비례 계수의 잣대) [kPa ÷ (µm/µs)]
    M = num["E_GPa"] * (1.0 - num["nu"]) / ((1.0 + num["nu"]) * (1.0 - 2.0 * num["nu"]))
    return {"P_fab_MPa": P_MPa, "v_S1": v, "Z_solid": math.sqrt(num["rho"] * M * GPA), "m_pg": m, "V0_um3": vol, "kappa_GPa": kappa, "dt_us": dt, "H0_um": H0,
            "eta": num["eta_factor"] * (num["rho"] * 1e3) * (R0 * 1e-6) ** 2 * v * 1e9,        # kg/s → pg/µs
            "k_t": num["kt_num"] / num["kt_den"] * num["E_GPa"] * GPA * R0,
            "steps_S1": steps, "cap_S1": num["step_cap_factor"] * steps}


def need_python() -> None:
    """등록 런 · 알려진 답 시험은 파이썬 3.10 부터 — F0-1 이 부르는 T1–T8 프로그램 (고치지 않는 파일) 이 그렇다."""
    if PYTHON_NOW < (3, 10):
        raise Refuse(f"파이썬 3.10 이상이어야 한다 (지금 {PYTHON_NOW[0]}.{PYTHON_NOW[1]})")


def seal_faults(root: Path) -> List[str]:
    try:
        return check_req04_seal.faults(Path(root))
    except (OSError, ValueError) as exc:
        return [f"봉인 기록을 읽지 못했다: {type(exc).__name__}"]


def seed_for(P_MPa: int, bed: int) -> int:
    """봉인한 시드 표에서만 읽는다."""
    rows = [x.split("\t") for x in (ROOT / check_req04_seal.SEAL / "seeds.tsv").read_text(encoding="utf-8").splitlines()[1:]]
    hit = [int(s) for p, b, s in rows if p == str(P_MPa) and b == str(bed)]
    if len(hit) != 1:
        raise Refuse(f"시드 표에 없는 침대: 제작압 {P_MPa} · 침대 {bed}")
    return hit[0]


# ───────────────────────── 2. 등록에 없는 선택 (파일로만 받는다) ─────────────────────────

CHOICE_KEYS = {
    "two_sphere_close_um": lambda x: _positive(x),
    "two_sphere_speed_m_s": lambda x: _positive(x),
    "two_sphere_print_every": lambda x: _whole(x, 1),
    "s0_grow": lambda x: _positive(x) and x < 0.05,
    "ctl_every": lambda x: _whole(x, 1) and 100 % x == 0,
    "ctl_Z_over_solid": lambda x: _positive(x),
    "plate_slowdown": lambda x: x in ("from_start", "after_band"),
    "zero_area_contact": lambda x: x in ("hold", "leave_unbonded"),
    "s4_plate": lambda x: x in ("touching_ride",),
    "s4_Z_over_solid": lambda x: _positive(x),
    "energy_check_break": lambda x: x in ("yes", "no"),
    "mc_points": lambda x: _whole(x, 1000),
    "mc_seed": lambda x: _whole(x, 1),
}


def _positive(x) -> bool:
    return not isinstance(x, bool) and isinstance(x, (int, float)) and math.isfinite(x) and x > 0


def _whole(x, least: int) -> bool:
    return isinstance(x, int) and not isinstance(x, bool) and x >= least


def check_choices(values: dict) -> dict:
    missing, extra = sorted(set(CHOICE_KEYS) - set(values)), sorted(set(values) - set(CHOICE_KEYS))
    if missing or extra:
        raise Refuse(f"선택 파일이 맞지 않다: 빠짐 {missing} · 남음 {extra}")
    for k, ok in CHOICE_KEYS.items():
        if not ok(values[k]):
            raise Refuse(f"선택 값이 허용 밖이다: {k} = {values[k]!r}")
    return dict(values)


def load_choices(path: Path, sets: Sequence[str] = ()) -> dict:
    """선택 파일 + start 줄의 `--set 칸=값` (1저자가 파일과 다르게 정한 것 · 영수증에 남는다)."""
    try:
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
        values = {k: v["value"] for k, v in raw["choices"].items()}
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        raise Refuse(f"선택 파일을 읽지 못했다: {type(exc).__name__}: {exc}")
    named = set()
    for word in sets:
        key, eq, text = word.partition("=")
        if not eq or key not in CHOICE_KEYS or key in named:
            raise Refuse(f"--set 은 '칸=값' 하나씩이다 (모르는 칸 · 두 번 적은 칸은 거부): {word!r}")
        named.add(key)
        try:
            values[key] = json.loads(text)
        except ValueError:
            values[key] = text
    return check_choices(values)


def demo_choices() -> dict:
    return check_choices({"two_sphere_close_um": 0.10, "two_sphere_speed_m_s": 0.05, "two_sphere_print_every": 5, "s0_grow": 0.01, "ctl_every": 20,
                          "ctl_Z_over_solid": 1.0, "plate_slowdown": "from_start", "zero_area_contact": "leave_unbonded", "s4_plate": "touching_ride", "s4_Z_over_solid": 0.35, "energy_check_break": "no", "mc_points": 20000, "mc_seed": 11})


# ───────────────────────── 3. 손으로 풀 수 있는 식 ─────────────────────────

def hertz_pair_nN(delta_um: float, R_um: float, E_GPa: float, nu: float) -> float:
    """같은 두 구 · 전체 겹침 δ 의 Hertz 힘 (사상 모듈의 식 그대로)."""
    return hertz_force_micro(delta_um, R_um, E_GPa, nu)


def mdr_elastic_nN(side_um: float, R_um: float, E_GPa: float, nu: float) -> float:
    """항복 전 MDR 한 쪽 힘 (강체 평면 상대 · A = 4R · B = 2R — `gran_sub_mod_normal.cpp` 의 탄성 가지)."""
    if side_um <= 0.0:
        return 0.0
    E = E_GPa * GPA / (1.0 - nu * nu)
    A, B, x = 4.0 * R_um, 2.0 * R_um, side_um / (4.0 * R_um)
    return 0.25 * E * A * B * (math.acos(1.0 - 2.0 * x) - (2.0 - 4.0 * x) * math.sqrt(x - x * x))


def yield_side_um(R_um: float, E_GPa: float, nu: float, Y_GPa: float, expo: float) -> float:
    """Hertz 평균 압력 = Y (1.75 e^(−expo δ/R) + 1) 이 되는 한 쪽 변위 (expo 4.4 = 식 A.14 · 1.1 = 식 A.22 인쇄본)."""
    def gap(d):
        return 4.0 * E_GPa / (1.0 - nu * nu) * math.sqrt(d / R_um) / (3.0 * math.pi) - Y_GPa * (1.75 * math.exp(-expo * d / R_um) + 1.0)
    lo, hi = 0.0, R_um
    if gap(hi) <= 0:
        raise ValueError("항복하지 않는다")
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if gap(mid) < 0 else (lo, mid)
    return 0.5 * (lo + hi)


def side_overlaps(delta: float, Ri: float, Rj: float) -> Tuple[float, float]:
    """캡 전 두 쪽 기하 겹침 (카드 식 (3) · (4) · LAMMPS 소스와 같은 꼴) — 교차 원이 자르는 뚜껑 높이."""
    r = Ri + Rj - delta
    if not (delta >= 0.0 and r > 0.0):
        raise ValueError(f"겹침이 범위 밖이다: δ {delta} · R {Ri} · {Rj}")
    return delta * (delta - 2.0 * Rj) / (-2.0 * r), delta * (delta - 2.0 * Ri) / (-2.0 * r)


def minimum_image(d: Sequence[float], Lx: float, Ly: float) -> Tuple[float, float, float]:
    x, y, z = d
    x += Lx if x < -0.5 * Lx else -Lx if x > 0.5 * Lx else 0.0
    y += Ly if y < -0.5 * Ly else -Ly if y > 0.5 * Ly else 0.0
    return x, y, z


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _norm(a):
    return math.sqrt(_dot(a, a))


def qmul(a, b):
    return (a[0] * b[0] - a[1] * b[1] - a[2] * b[2] - a[3] * b[3], a[0] * b[1] + a[1] * b[0] + a[2] * b[3] - a[3] * b[2],
            a[0] * b[2] - a[1] * b[3] + a[2] * b[0] + a[3] * b[1], a[0] * b[3] + a[1] * b[2] - a[2] * b[1] + a[3] * b[0])


def qconj(q):
    return (q[0], -q[1], -q[2], -q[3])


def qunit(q):
    n = math.sqrt(sum(x * x for x in q))
    return tuple(x / n for x in q)


def rotate(q, v):
    return qmul(qmul(q, (0.0,) + tuple(v)), qconj(q))[1:]


def bond_components(ri, rf, q1, q2, k_r: float, k_s: float, k_t: float, k_b: float) -> Tuple[float, float, float, float, float]:
    """기준 벡터 rᵢ (S3 · 번호 낮은 쪽 → 높은 쪽) 와 지금 자세 → (F_n 인장 양 · F_s · τ_b · τ_t · 저장 에너지) — 감쇠 없는 탄성 몫.

    LAMMPS `bond_bpm_rotational.cpp` 의 average_frame_forces 와 같은 정의 (평균 틀 · 두 입자의 비틀림과 굽힘을 나눠 더함).
    작은 각은 acos 대신 atan2 로 잰다 (반올림 때문에 작은 각의 자릿수가 사라지지 않게).
    """
    q1, q2 = qunit(q1), qunit(q2)
    if sum(a * b for a, b in zip(q1, q2)) < 0:
        q2 = tuple(-x for x in q2)
    qc = qunit(tuple(a + b for a, b in zip(q1, q2)))
    rc = rotate(qconj(qc), rf)
    r0, r = _norm(ri), _norm(rc)
    gamma = math.atan2(_norm(_cross(ri, rc)), _dot(ri, rc))
    e = tuple(x / r for x in rc)                               # 결합 축 (평균 틀)

    def split(q):
        """축 둘레 비틀림의 반각 · 남은 흔들림 (벡터 몫)."""
        q3 = _dot(q[1:], e)
        half = math.atan2(q3, q[0])
        tw = (math.cos(half),) + tuple(math.sin(half) * x for x in e)
        return half, qmul(qconj(tw), q)
    qu = qunit(qmul(qconj(qc), q2))                            # 평균 틀에서 본 입자 2 의 자세 (입자 1 은 그 역)
    t2, s2 = split(qu)
    t1, s1 = split(qconj(qu))
    psi = 2.0 * abs(t2 - t1)
    sw = qmul(s2, qconj(s1))
    theta = 2.0 * math.atan2(_norm(sw[1:]), abs(sw[0]))
    Fn, Fs, tb, tt = k_r * (r - r0), k_s * r * gamma, k_b * theta, k_t * psi
    return Fn, Fs, tb, tt, 0.5 * (Fn * (r - r0) + Fs * r * gamma + tb * theta + tt * psi)


# ───────────────────────── 4. LAMMPS 를 부르는 두 길 ─────────────────────────

def _rss_gb(pid: int) -> float:
    """그 프로세스가 지금 쓰는 메모리 (GB) — 못 읽으면 0."""
    try:
        with open(f"/proc/{pid}/status") as f:
            for ln in f:
                if ln.startswith("VmRSS"):
                    return int(ln.split()[1]) / 1048576.0
    except (OSError, ValueError):
        pass
    return 0.0


def _env() -> dict:
    env = dict(os.environ)
    env["OMP_NUM_THREADS"] = "1"
    return env


def run_deck(cmd: Sequence[str], folder: Path, name: str, text: str, deadline: float, expect_error: bool = False) -> str:
    """덱 하나를 끝까지 돌리고 화면 글을 돌려준다.  실패 · 시간 넘김 = 기술 중지 (expect_error 면 거부되는지를 본다)."""
    folder.mkdir(parents=True, exist_ok=True)
    write_text(folder / name, text)
    try:
        p = subprocess.run(list(cmd) + ["-log", name + ".log", "-in", name], cwd=folder, env=_env(), stdin=subprocess.DEVNULL,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True, timeout=max(1.0, deadline - time.time()))
    except subprocess.TimeoutExpired:
        raise TechnicalStop(f"자원 상한 (시간) 에 닿았다: {name}")
    except OSError as exc:
        raise TechnicalStop(f"실행본을 못 띄웠다: {exc}")
    write_text(folder / (name + ".out"), p.stdout)
    bad = p.returncode != 0 or "ERROR" in p.stdout
    if bad and not expect_error:
        tail = [x for x in p.stdout.splitlines() if "ERROR" in x][:2] or p.stdout.splitlines()[-2:]
        raise TechnicalStop(f"LAMMPS 가 멈췄다 ({name} · rc {p.returncode}): " + " / ".join(tail))
    return p.stdout


class Session:
    """LAMMPS 를 표준입력으로 몬다: 명령 묶음을 보내고 끝 표지를 기다린다.  보낸 명령은 모두 `session.in` 에 남는다 (그대로 다시 돌릴 수 있다)."""

    def __init__(self, cmd: Sequence[str], folder: Path, deadline: float, cap_gb: float):
        self.folder, self.deadline, self.cap_gb, self.n, self.peak_gb = Path(folder), deadline, cap_gb, 0, 0.0
        self.folder.mkdir(parents=True, exist_ok=True)
        self.log = open(self.folder / "session.in", "w", encoding="utf-8", newline="\n")
        self.screen = open(self.folder / "session.out", "w", encoding="utf-8", newline="\n")
        try:
            self.p = subprocess.Popen(list(cmd) + ["-log", "log.lammps", "-nonbuf"], cwd=self.folder, env=_env(), stdin=subprocess.PIPE,
                                      stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True, bufsize=1)
        except OSError as exc:
            self.log.close()
            self.screen.close()
            raise TechnicalStop(f"실행본을 못 띄웠다: {exc}")
        self.lines: "queue.Queue[Optional[str]]" = queue.Queue()
        self.reader = threading.Thread(target=self._pump, daemon=True)
        self.reader.start()

    def _pump(self) -> None:
        for ln in self.p.stdout:
            self.lines.put(ln)
        self.lines.put(None)

    def do(self, text: str) -> List[str]:
        """명령 묶음 하나 → 그동안의 화면 줄."""
        self.n += 1
        token = f"@@F0 {self.n}"
        self.log.write(text.rstrip("\n") + "\n")
        self.log.flush()
        try:
            self.p.stdin.write(text.rstrip("\n") + f'\nprint "{token}"\n')
            self.p.stdin.flush()
        except (BrokenPipeError, OSError):
            pass                                               # 아래에서 끝난 것을 읽는다
        out: List[str] = []
        while True:
            left = self.deadline - time.time()
            if left <= 0:
                self.kill()
                raise TechnicalStop("자원 상한 (시간) 에 닿았다")
            try:
                ln = self.lines.get(timeout=min(left, 5.0))
            except queue.Empty:
                self._memory()
                continue
            if ln is None:
                self.p.wait()
                raise TechnicalStop(f"LAMMPS 가 끝났다 (rc {self.p.returncode}): " + " / ".join(x.strip() for x in out[-3:]))
            if ln.strip() == token:
                self._memory()
                return out
            self.screen.write(ln)
            if ln.startswith("ERROR"):
                self.kill()
                raise TechnicalStop("LAMMPS 가 멈췄다: " + ln.strip())
            out.append(ln)

    def _memory(self) -> None:
        self.peak_gb = max(self.peak_gb, _rss_gb(self.p.pid))
        if self.peak_gb > self.cap_gb:
            self.kill()
            raise TechnicalStop(f"자원 상한 (메모리 {self.cap_gb:g} GB) 을 넘었다: {self.peak_gb:.2f} GB")

    def read(self, names: Sequence[str]) -> List[float]:
        """thermo · compute · variable 값을 유효 숫자 17 자리로 읽는다.  유한하지 않으면 기술 중지."""
        out = self.do('print "=F0= ' + " ".join(f"$({n}:%.17g)" for n in names) + '"')
        got = [ln.split()[1:] for ln in out if ln.startswith("=F0= ")]
        if len(got) != 1 or len(got[0]) != len(names):
            raise TechnicalStop("값을 읽지 못했다: " + " ".join(names))
        vals = []
        for n, t in zip(names, got[0]):
            try:
                v = float(t)
            except ValueError:
                v = float("nan")
            if not math.isfinite(v):
                self.kill()
                raise TechnicalStop(f"유한하지 않은 값: {n} = {t}")
            vals.append(v)
        return vals

    def kill(self) -> None:
        if self.p.poll() is None:
            self.p.kill()                                      # 이 실행기가 띄운 프로세스만
            self.p.wait()

    def close(self) -> None:
        try:
            self.p.stdin.close()
            self.p.wait(timeout=30)
        except (OSError, subprocess.TimeoutExpired):
            self.kill()
        self.reader.join(timeout=5)
        self.p.stdout.close()
        self.log.close()
        self.screen.close()


class Frame(NamedTuple):
    step: int
    box: Tuple[Tuple[float, float], Tuple[float, float], Tuple[float, float]]
    columns: Tuple[str, ...]
    rows: List[Tuple[float, ...]]

    def by_id(self) -> Dict[int, Dict[str, float]]:
        k = self.columns.index("id")
        return {int(r[k]): dict(zip(self.columns, r)) for r in self.rows}


def read_dump(path: Path) -> List[Frame]:
    """LAMMPS 덤프 (custom · local) — 모자란 줄 · 비유한 값은 기술 중지."""
    try:
        ls = Path(path).read_text(encoding="utf-8").split("\n")
    except OSError as exc:
        raise TechnicalStop(f"덤프를 못 읽었다: {exc}")
    out, i = [], 0
    try:
        while i < len(ls) and ls[i].strip():
            if ls[i].strip() != "ITEM: TIMESTEP":
                raise ValueError(ls[i])
            step, n = int(ls[i + 1]), int(ls[i + 3])
            box = tuple(tuple(float(x) for x in ls[i + 5 + k].split()[:2]) for k in range(3))
            cols = tuple(ls[i + 8].split()[2:])
            rows = [tuple(float(x) for x in ls[i + 9 + k].split()) for k in range(n)]
            if any(len(r) != len(cols) for r in rows):
                raise ValueError("칸 수가 다르다")
            if any(not math.isfinite(x) for r in rows for x in r):
                raise ValueError("유한하지 않은 값")
            out.append(Frame(step, box, cols, rows))
            i += 9 + n
    except (ValueError, IndexError) as exc:
        raise TechnicalStop(f"덤프가 상했다 {Path(path).name}: {exc}")
    if not out:
        raise TechnicalStop(f"빈 덤프 {Path(path).name}")
    return out


def g17(x: float) -> str:
    return "%.17g" % x


def g15(x: float) -> str:
    return "%.15g" % x


# ───────────────────────── 5. 폴더 · 영수증 · GO ─────────────────────────

def new_folder(path: Path) -> Path:
    path = Path(path)
    if path.exists():
        raise Refuse(f"이미 있는 폴더다 (덮어쓰지 않는다): {path}")
    path.mkdir(parents=True)
    return path


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def write_text(path: Path, text: str) -> None:
    """줄 끝은 어디서나 LF (파이썬 3.8 부터 · `Path.write_text` 의 newline 은 3.10 부터다)."""
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def write_json(path: Path, obj) -> None:
    tmp = Path(str(path) + ".tmp")
    write_text(tmp, json.dumps(obj, ensure_ascii=False, indent=1, allow_nan=False) + "\n")
    os.replace(tmp, path)


def gzip_same(path: Path) -> None:
    """같은 내용이면 같은 바이트인 gzip (이름 · 시각을 적지 않는다)."""
    with open(path, "rb") as fi, open(str(path) + ".gz", "wb") as fo:
        with gzip.GzipFile(filename="", mode="wb", fileobj=fo, compresslevel=6, mtime=0) as z:
            shutil.copyfileobj(fi, z)
    os.unlink(path)


def write_sums(folder: Path) -> None:
    files = sorted(p for p in Path(folder).rglob("*") if p.is_file() and p.name != "SHA256SUMS")
    write_text(Path(folder) / "SHA256SUMS", "".join(f"{sha256(p)}  {p.relative_to(folder).as_posix()}\n" for p in files))


def verified(item_folder: Path, names: Sequence[str]) -> Dict[str, str]:
    """그 항목이 끝날 때 남긴 지문 (SHA256SUMS) 과 견준다 → {이름: sha256}.  목록이 없거나 다르면 기술 중지 (등록 L548 ⑤)."""
    folder = Path(item_folder)
    try:
        sums = {n: h for h, n in (ln.split("  ", 1) for ln in (folder / "SHA256SUMS").read_text(encoding="utf-8").splitlines())}
        now = {n: sha256(folder / n) for n in names}
    except (OSError, ValueError):
        raise TechnicalStop(f"{folder.name}: 지문 목록이나 파일이 없다")
    off = [n for n in names if sums.get(n) != now[n]]
    if off:
        raise TechnicalStop(f"{folder.name}: 그 항목이 남긴 지문과 다르다: {' · '.join(off)}")
    return now


def readings_of(item_folder: Path) -> dict:
    """앞 항목의 읽은 값 — 지문이 맞을 때만."""
    verified(item_folder, ["readings.json"])
    return json.loads((Path(item_folder) / "readings.json").read_text(encoding="utf-8"))


def machine_facts() -> dict:
    """실행 기계 — 이름 없이 코어 · 메모리 · C 라이브러리만 (등록 L548 ②)."""
    mem = {}
    try:
        with open("/proc/meminfo") as f:
            mem = {ln.split(":")[0]: round(int(ln.split()[1]) / 1048576.0, 1) for ln in f if ln.startswith(("MemTotal", "MemAvailable"))}
    except (OSError, ValueError, IndexError):
        pass
    return {"cores": os.cpu_count(), "mem_total_gb": mem.get("MemTotal", 0.0), "mem_available_gb": mem.get("MemAvailable", 0.0), "system": platform.system(), "machine": platform.machine(),
            "libc": " ".join(platform.libc_ver())}


CODE_FILES = ("scripts/req04_f0_runner.py", "scripts/req04_f0_judge.py", "scripts/req04_weak_boundary.py", "scripts/req03_trackb_bpm_mapping.py",
              "scripts/req03_trackb_twosphere.py", "scripts/check_req04_seal.py", REG_DOC)


def lammps_facts(cmd: Sequence[str], folder: Path) -> dict:
    """실행본이 스스로 말하는 것: 판 · 커밋 표지 · 패키지 · 지문."""
    exe = shutil.which(cmd[-1]) or cmd[-1]
    if not os.path.isfile(exe):
        raise Refuse(f"실행본이 없다: {cmd[-1]}")
    try:
        text = subprocess.run([exe, "-h"], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True, timeout=60,
                              env=_env(), cwd=str(folder)).stdout
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise Refuse(f"실행본이 답하지 않는다: {exc}")
    m = re.search(r"Massively Parallel Simulator - (.+)", text)
    git = re.search(r"Git info \((.*)\)", text)
    pk = re.search(r"Installed packages:\s*\n\s*\n(.*?)\n\s*\n", text, re.S)
    digest = sha256(Path(exe))
    return {"version": m.group(1).strip() if m else "", "git": git.group(1).strip() if git else "", "packages": pk.group(1).split() if pk else [],
            "sha256": digest, "is_pin_binary": digest == PIN_LMP_SHA256, "is_pin_version": bool(m) and m.group(1).strip() == PIN_VERSION}


def read_go(text) -> str:
    """'1저자 GO YYYY-MM-DD' 꼴만 받는다."""
    m = re.match(r"1저자 GO (\d{4})-(\d{2})-(\d{2})\Z", text or "")
    try:
        if m:
            datetime.date(*(int(x) for x in m.groups()))
            return text
    except ValueError:
        pass
    raise Refuse('등록 런은 1저자의 GO 가 있어야 시작한다: --go "1저자 GO YYYY-MM-DD"')


ORDER = ("f01", "f02", "f03", "f04", "f05", "f06", "f07")


def require_before(out: Path, item: str, despite: Sequence[str] = ()) -> None:
    """앞 항목이 모두 등록 숫자로 넘음이어야 다음 항목을 시작한다.  despite = 1저자가 '못 넘음 · N/A 인데도 가자' 고 이름을 댄 앞 항목 (기술 중지는 안 된다)."""
    unknown = sorted(set(despite) - set(ORDER[:ORDER.index(item)]))
    if unknown:
        raise Refuse(f"--despite 에 앞 항목이 아닌 이름이 있다: {unknown}")
    for before in ORDER[:ORDER.index(item)]:
        p = Path(out) / before / "verdict.json"
        try:
            v = json.loads(p.read_text(encoding="utf-8"))
            ok = v["item"] == before and v["case"] == "registered" and (v["state"] == judge_mod.MET or before in despite and v["state"] in (judge_mod.NOT_MET, judge_mod.NA))
            word = v["state"]
            verified(p.parent, ["verdict.json"])
        except (OSError, ValueError, KeyError, TypeError):
            ok, word = False, "판정이 없다"
        except TechnicalStop as exc:
            ok, word = False, str(exc)
        if not ok:
            raise Refuse(f"앞 항목 {before} 이 넘음이 아니다 ({word}) — 1저자가 정한 뒤에 간다")


class Context:
    """한 항목이 쓰는 것 모두: 숫자 · 선택 · 실행본 · 폴더 · 상한."""

    def __init__(self, item: str, case: str, num: dict, choices: dict, lmp: str, folder: Path, cap_hours: float, cap_gb: float, mpi: str = "", go: str = ""):
        self.item, self.case, self.num, self.choices, self.folder, self.go = item, case, num, choices, Path(folder), go
        self.lmp = os.path.abspath(shutil.which(lmp) or lmp)
        self.cmd = [self.lmp]
        self.mpi = mpi.split()
        self.cap_gb, self.cap_hours, self.start = cap_gb, cap_hours, time.time()
        self.deadline = self.start + 3600.0 * cap_hours
        self.facts = lammps_facts(self.cmd, self.folder)
        self.extra: dict = {}

    def deck(self, sub: str, name: str, text: str, **kw) -> str:
        return run_deck(self.cmd, self.folder / sub, name, text, self.deadline, **kw)

    def receipt(self, state: str) -> dict:
        return {"item": self.item, "case": self.case, "state": state, "go": self.go,
                "started_utc": datetime.datetime.fromtimestamp(self.start, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "wall_seconds": round(time.time() - self.start, 1), "cap_hours": self.cap_hours, "cap_gb": self.cap_gb, "retries": 0,
                "lammps": self.facts, "machine": machine_facts(), "mpi": " ".join(self.mpi), "python": platform.python_version(),
                "code_sha256": {f: sha256(ROOT / f) for f in CODE_FILES}, "numbers": _plain(self.num), "choices": self.choices, **self.extra}


def _plain(num: dict) -> dict:
    return {k: ({str(p): x for p, x in v.items()} if isinstance(v, dict) else v) for k, v in num.items()}


# ───────────────────────── 6. 덱 조각 ─────────────────────────

HEAD_MDR = ("units micro\ndimension 3\nboundary {b}\natom_style sphere 1\natom_modify map array\nnewton off\ncomm_modify vel yes cutoff {cut}\n")
HEAD_BPM = ("units micro\ndimension 3\nboundary {b}\natom_style bpm/sphere\natom_modify map array\nnewton off\ncomm_modify vel yes cutoff {cut}\n"
            "special_bonds lj 0.0 1.0 1.0 coul 1.0 1.0 1.0\n")


def mdr_model(num: dict, d: dict, mu: float) -> str:
    """MDR 접촉 한 벌 — η_n 은 여섯째 계수 + `damping mdr 2` (속도에 곧바로 곱하는 감쇠 [pg/µs]) · x_γ,t 는 접선 둘째 계수."""
    if num["dgamma"] != 0 or num["mu_roll"] != 0:
        raise Refuse("점착 · 구름 마찰은 이 등록에서 0 이다")
    return (f"mdr {g17(num['E_GPa'] * GPA)} {g17(num['nu'])} {g17(num['Y_GPa'] * GPA)} 0.0 {g17(num['psi_b'])} {g17(d['eta'])} damping mdr 2 "
            f"tangential linear_history {g17(d['k_t'])} {g17(num['x_gt'])} {g17(mu)}")


def mdr_pair_line(num: dict, d: dict) -> str:
    return "pair_style granular\npair_coeff * * " + mdr_model(num, d, num["mu_t"])


BPM_STYLE = "bond_style bpm/rotational overlay/pair no smooth no break yes frame average"      # 등록 §3-3 (L160)


class BondType(NamedTuple):
    a_um: str
    k: Tuple[float, float, float, float]                       # k_r · k_s · k_t · k_b
    crit: Tuple[float, float, float, float]                    # F_rc · F_sc · τ_tc · τ_bc
    damp: Tuple[float, float, float, float]                    # 법선 · 전단 · 비틀림 · 굽힘
    u_c_um: float
    T_b_us: float

    def line(self, t: int) -> str:
        return f"bond_coeff {t} " + " ".join("%.12e" % x for x in self.k + self.crit + self.damp)


def bond_type(num: dict, a_um: str, W: float, zeta: float) -> BondType:
    """트랙 B 사상 그대로 (사상 모듈).  강성 · 문턱은 a 와 W 로만 정해지고 주기는 보존된 질량을 쓴다 (등록 §5) —
    그래서 사상에 넘기는 R 은 a 보다 크기만 하면 된다 (질량을 지키는 밀도와 함께).  감쇠의 회전 관성은 R₀ 구 하나로 둔다."""
    a = float(a_um)
    R = num["R0_um"] if a < num["R0_um"] else 2.0 * a
    p = map_bpm_bond(E_GPa=num["E_GPa"], nu=num["nu"], R_um=R, a_um=a, W_Jm2=W, rho_g_cm3=num["rho"] * (num["R0_um"] / R) ** 3, r_s=num["r_s"])
    I_red = 0.2 * p.m_particle_pg * num["R0_um"] ** 2
    damp = tuple(2.0 * zeta * math.sqrt(m * k) for m, k in ((p.m_red_pg, p.k_r_micro), (p.m_red_pg, p.k_s_micro), (I_red, p.k_t_micro), (I_red, p.k_b_micro)))
    return BondType(a_um, (p.k_r_micro, p.k_s_micro, p.k_t_micro, p.k_b_micro), (p.f_rc_micro, p.f_sc_micro, p.tau_tc_micro, p.tau_bc_micro),
                    damp, p.u_c_um, p.T_b_ns * 1e-3)


# ───────────────────────── 7. F0-1 — 빌드 · 힘 판독 ─────────────────────────

def _quat(axis, angle):
    n = _norm(axis)
    s = math.sin(0.5 * angle) / n
    return (math.cos(0.5 * angle), axis[0] * s, axis[1] * s, axis[2] * s)


def bond_cases(num: dict) -> dict:
    """주기 경계를 건너는 결합 여섯과 안쪽 하나 — 기준 자세와 힘을 받은 자세 (손으로 푼 변위)."""
    R0, a = num["R0_um"], num["a_fixed_um"]
    with_damp = bond_type(num, repr(a), num["W_F07"], num["zeta_damp"])
    no_damp = bond_type(num, repr(a), num["W_F07"], 0.0)
    r0 = 2.0 * math.sqrt(R0 * R0 - a * a)
    L = 8.0 * R0
    u = 0.3 * with_damp.u_c_um
    I = (1.0, 0.0, 0.0, 0.0)
    g, w, b = 1.0e-3, 1.0e-3, math.radians(40.0)
    er = (math.cos(g), math.sin(g), 0.0)
    ax = tuple(math.cos(b) * er[k] + math.sin(b) * (0.0, 0.0, 1.0)[k] for k in range(3))
    v = 0.05
    # 이름: (경계를 건너나 · 낮은 번호가 왼쪽인가 · 종류 · 지금의 r · 자세 둘 · 상대속도)
    cases = {"tension": (True, True, 1, (r0 + u, 0.0, 0.0), I, I, 0.0), "compression": (True, True, 1, (r0 - u, 0.0, 0.0), I, I, 0.0),
             "tension_flipped": (True, False, 1, (-(r0 + u), 0.0, 0.0), I, I, 0.0), "tension_moving": (True, True, 1, (r0 + u, 0.0, 0.0), I, I, v),
             "four_modes": (True, True, 2, tuple((r0 + u) * x for x in er), _quat(ax, -0.5 * w), _quat(ax, 0.5 * w), 0.0),
             "inside_tension": (False, True, 1, (r0 + u, 0.0, 0.0), I, I, 0.0)}
    return {"L": L, "r0": r0, "u": u, "types": {1: with_damp, 2: no_damp}, "cases": cases}


def bond_deck(num: dict) -> Tuple[str, str, dict]:
    """(자료 글 · 덱 · 자리표)."""
    c = bond_cases(num)
    L, r0 = c["L"], c["r0"]
    atoms, bonds, moves, place = [], [], [], {}
    for k, (name, (cross, left_low, t, r, q1, q2, v)) in enumerate(c["cases"].items()):
        lo, hi = 2 * k + 1, 2 * k + 2
        y, z = L * (0.25 + 0.5 * (k % 2)), L * (k + 1)
        x1 = (L - 0.5 * r0 if left_low else 0.5 * r0) if cross else 0.5 * L - 0.5 * r0
        ref = (r0, 0.0, 0.0) if left_low else (-r0, 0.0, 0.0)
        p1, p2 = (x1, y, z), (x1 + ref[0], y, z)
        now = (x1 + r[0], y + r[1], z + r[2])
        wrap = lambda p: (p[0] % L, p[1], p[2])  # noqa: E731
        atoms += [f"{lo} 1 1 {g17(2 * num['R0_um'])} {g17(num['rho'])} " + " ".join(map(g17, wrap(p1))),
                  f"{hi} 1 1 {g17(2 * num['R0_um'])} {g17(num['rho'])} " + " ".join(map(g17, wrap(p2)))]
        bonds.append(f"{k + 1} {t} {lo} {hi}")
        q = wrap(now)
        moves.append(f"set atom {hi} x {g17(q[0])} y {g17(q[1])} z {g17(q[2])}")
        for i, qq in ((lo, q1), (hi, q2)):
            if qq[0] != 1.0:
                ang = 2.0 * math.degrees(math.atan2(_norm(qq[1:]), qq[0]))
                n = _norm(qq[1:])
                moves.append(f"set atom {i} quat {g17(qq[1] / n)} {g17(qq[2] / n)} {g17(qq[3] / n)} {g17(ang)}")
        if v:
            moves.append(f"group mv id {hi}\nvelocity mv set {g17(v * (1.0 if left_low else -1.0))} 0.0 0.0")
        place[name] = {"bond": k + 1, "i": lo, "j": hi, "type": t, "r": r, "r0": r0, "v": v, "cross": cross}
    n = len(c["cases"])
    data = (f"f0 bond cases\n\n{2 * n} atoms\n{n} bonds\n1 atom types\n2 bond types\n2 extra bond per atom\n4 extra special per atom\n\n0 {g17(L)} xlo xhi\n0 {g17(L)} ylo yhi\n0 {g17(L * (n + 1))} zlo zhi\n\n"
            "Atoms # bpm/sphere\n\n" + "\n".join(atoms) + "\n\nBonds\n\n" + "\n".join(bonds) + "\n")
    cut = 1.5 * r0 + 0.5 * num["R0_um"]
    cols = "id x y z c_q[1] c_q[2] c_q[3] c_q[4] vx vy vz omegax omegay omegaz"
    deck = (HEAD_BPM.format(b="p p f", cut=g17(2.0 * cut)) + "read_data bonds.data\nset group all quat 1 0 0 0\n"
            f"pair_style zero {g17(cut)}\npair_coeff * *\n{BPM_STYLE}\n" + "\n".join(c["types"][t].line(t) for t in (1, 2)) +
            f"\nneighbor {g17(0.2 * num['R0_um'])} bin\ntimestep {g17(c['types'][1].T_b_us / num['dt_div'][0])}\n"
            "compute q all property/atom quatw quati quatj quatk\ncompute bl all bond/local dist engpot force\ncompute bp all property/local batom1 batom2 btype\n"
            "compute pv all pressure NULL virial\nthermo_style custom step pe c_pv[1] c_pv[2] c_pv[3]\nrun 0 post no\n"
            f"write_dump all custom ref.dump {cols} modify sort id format float %.15g\n"
            "write_dump all local ref_bond.dump c_bp[1] c_bp[2] c_bp[3] c_bl[1] c_bl[2] c_bl[3] modify format float %.17g\n" + "\n".join(moves) + "\nrun 0 post no\n"
            f"write_dump all custom now.dump {cols} modify sort id format float %.15g\n"
            "write_dump all custom now_force.dump id fx fy fz tqx tqy tqz modify sort id format float %.17g\n"
            "write_dump all local now_bond.dump c_bp[1] c_bp[2] c_bp[3] c_bl[1] c_bl[2] c_bl[3] modify format float %.17g\n"
            'print "pvir $(c_pv[1]:%.17g) $(c_pv[2]:%.17g) $(c_pv[3]:%.17g)" file now_virial.txt\n')
    return data, deck, {"place": place, "types": c["types"], "L": L, "r0": r0, "u": c["u"]}


def _local(path: Path) -> Dict[Tuple[int, int], Tuple[float, float, float]]:
    """bond/local 덤프 → {(낮은 번호, 높은 번호): (길이, engpot, force)}."""
    f, = read_dump(path)
    return {(int(min(r[0], r[1])), int(max(r[0], r[1]))): (r[3], r[4], r[5]) for r in f.rows}


def known_from_atoms(f1, t1, f2, t2, rhat) -> Tuple[float, float, float, float]:
    """LAMMPS 가 두 입자에 준 힘 · 돌림힘에서 네 성분을 푼다 (다시 만드는 식을 쓰지 않는 길).

    입자 1 (낮은 번호) 의 힘 = F_n r̂ + F_s ŝ · 돌림힘 T₁ = T_전단 + M · T₂ = T_전단 − M · M = 굽힘 + 비틀림.
    """
    Fn = _dot(f1, rhat)
    Fs = _norm(tuple(f1[k] - Fn * rhat[k] for k in range(3)))
    M = tuple(0.5 * (t1[k] - t2[k]) for k in range(3))
    tt = _dot(M, rhat)
    return Fn, Fs, _norm(tuple(M[k] - tt * rhat[k] for k in range(3))), abs(tt)


def rebuild(ref: Frame, now: Frame, i: int, j: int, k: Sequence[float]) -> Tuple[float, float, float, float, float]:
    """기준 덤프 + 지금 덤프 → 결합 (i, j) 의 네 성분과 에너지."""
    a, b = ref.by_id(), now.by_id()
    lo, hi = min(i, j), max(i, j)

    def vec(t, box):
        return minimum_image(tuple(t[hi][c] - t[lo][c] for c in "xyz"), box[0][1] - box[0][0], box[1][1] - box[1][0])

    def quat(t):
        return tuple(t[c] for c in ("c_q[1]", "c_q[2]", "c_q[3]", "c_q[4]"))
    return bond_components(vec(a, ref.box), vec(b, now.box), quat(b[lo]), quat(b[hi]), *k)


def f01_bonds(ctx: Context) -> Tuple[dict, dict]:
    """힘 부호 · 0 걸음 engpot · 재구성 정확도 — (판정용 짝, 기록)."""
    data, deck, info = bond_deck(ctx.num)
    d = ctx.folder / "bond"
    d.mkdir(parents=True, exist_ok=True)
    write_text(d / "bonds.data", data)
    ctx.deck("bond", "in.bonds", deck)
    ref, = read_dump(d / "ref.dump")
    now, = read_dump(d / "now.dump")
    force, = read_dump(d / "now_force.dump")
    F = force.by_id()
    b0, b1 = _local(d / "ref_bond.dump"), _local(d / "now_bond.dump")
    direct: List[Tuple[str, str, str]] = []
    again: List[Tuple[str, str, str]] = []
    rec = {}
    for name, p in info["place"].items():
        t = info["types"][p["type"]]
        i, j = p["i"], p["j"]
        r = _norm(p["r"])
        known_Fn = t.k[0] * (r - p["r0"])                      # 손으로 준 변위에서 (인장 양)
        dist, eng, raw = b1[(i, j)]
        comp = "Fn_moving" if p["v"] else "Fn"
        if name != "four_modes":
            direct.append((comp, repr(known_Fn), repr(-raw)))  # 문서의 부호: 당기는 힘이 음 → 인장 양으로 뒤집어 읽는다
        got = rebuild(ref, now, i, j, t.k)
        rhat = tuple(x / r for x in p["r"])
        f = lambda n, c: tuple(F[n][x] for x in c)  # noqa: E731
        atoms = known_from_atoms(f(i, ("fx", "fy", "fz")), f(i, ("tqx", "tqy", "tqz")), f(j, ("fx", "fy", "fz")), f(j, ("tqx", "tqy", "tqz")), rhat)
        again.append(("Fn", repr(known_Fn), repr(got[0])))
        if name == "four_modes":
            again += [(c, repr(atoms[k]), repr(got[k])) for k, c in ((1, "Fs"), (2, "taub"), (3, "taut"))]
        if p["cross"]:
            direct.append(("engpot0", "0", repr(b0[(i, j)][1])))
        rec[name] = {"known_Fn_nN": known_Fn, "bond_local_force_raw": raw, "bond_local_dist_um": dist, "bond_local_engpot_fJ": eng,
                     "engpot_step0_fJ": b0[(i, j)][1], "rebuilt_Fn_Fs_taub_taut": got[:4], "rebuilt_energy_fJ": got[4], "from_atom_forces_Fn_Fs_taub_taut": atoms,
                     "pair_force_sum_nN": _norm(tuple(F[i][c] + F[j][c] for c in ("fx", "fy", "fz"))), "r_um": r, "r0_um": p["r0"], "relative_speed_m_s": p["v"], "crosses_boundary": p["cross"]}
    pv = [float(x) for x in (d / "now_virial.txt").read_text(encoding="utf-8").split()[1:]]
    rec["virial_kPa"] = pv
    return {"bond_local_force": direct, "dump_rebuild": again}, {"cases": rec, "info": info, "ref": ref, "now": now}


def dump_text(kind: str, frame: Frame, bonds: Sequence[dict], extra: Dict[str, str]) -> str:
    """S3 기준 덤프 · 유지 끝 덤프 (등록 L200 · L204 의 목록) — 실수 `%.15g`."""
    out = [f"# {kind}", f"step {frame.step}"] + [f"{k} {v}" for k, v in extra.items()]
    out.append("box " + " ".join(g15(x) for lim in frame.box for x in lim))
    cols = [c for c in frame.columns if c != "id"]
    out.append("atoms id " + " ".join(cols))
    t = frame.by_id()
    out += [f"{i} " + " ".join(g15(t[i][c]) for c in cols) for i in sorted(t)]
    keys = ("r0_um", "a_req_um", "a_used_um", "k_r", "k_s", "k_t", "k_b", "F_rc", "F_sc", "tau_bc", "tau_tc", "g_r", "g_s", "g_t", "g_b")
    out.append("bonds id i j type " + " ".join(keys))
    out += [f"{b['id']} {b['i']} {b['j']} {b['type']} " + " ".join(b[k] if isinstance(b[k], str) else g15(b[k]) for k in keys) for b in bonds]
    return "\n".join(out) + "\n"


def check_dump_text(text: str, n_atoms: int, n_bonds: int) -> bool:
    """등록한 목록이 다 있고 · 줄 수가 맞고 · 걸음이 정수고 · 모든 실수가 유한한가."""
    ls = text.split("\n")
    try:
        step = [x for x in ls if x.startswith("step ")][0].split()[1]
        a, b = [k for k, x in enumerate(ls) if x.startswith("atoms id ")][0], [k for k, x in enumerate(ls) if x.startswith("bonds id ")][0]
        rows, brows = ls[a + 1:b], ls[b + 1:-1]
        nums = [float(x) for r in rows + brows for x in r.split()]
        return (step.isdigit() and len(rows) == n_atoms and len(brows) == n_bonds and all(len(r.split()) == len(ls[a].split()) - 1 for r in rows)
                and all(len(r.split()) == len(ls[b].split()) - 1 for r in brows) and all(map(math.isfinite, nums)))
    except (IndexError, ValueError):
        return False


def bond_row(k: int, i: int, j: int, t: int, bt: BondType, r0: float, a_req: str) -> dict:
    return dict(zip(("id", "i", "j", "type", "r0_um", "a_req_um", "a_used_um", "k_r", "k_s", "k_t", "k_b", "F_rc", "F_sc", "tau_tc", "tau_bc", "g_r", "g_s", "g_t", "g_b"),
                    (k, i, j, t, r0, a_req, bt.a_um) + bt.k + bt.crit + bt.damp))


def f01_store_local(ctx: Context) -> dict:
    """결합 하나를 끊어 store/local 이 몇 줄을 적는지 (프로세서가 둘이면 경계를 건너는 결합으로)."""
    num, bt = ctx.num, bond_type(ctx.num, repr(ctx.num["a_fixed_um"]), ctx.num["W_F07"], 0.0)
    R0 = num["R0_um"]
    r0, L, dt = 2.0 * math.sqrt(R0 ** 2 - num["a_fixed_um"] ** 2), 8.0 * R0, bt.T_b_us / num["dt_div"][0]
    n = 200
    v = 1.6 * bt.u_c_um / (n * dt)
    ranks = 2 if ctx.mpi else 1
    deck = (HEAD_BPM.format(b="p p f", cut=g17(3.0 * r0)) + (f"processors {ranks} 1 1\n" if ranks > 1 else "") +
            f"region box block 0 {g17(L)} 0 {g17(L)} 0 {g17(L)}\ncreate_box 1 box bond/types 1 extra/bond/per/atom 2 extra/special/per/atom 4\n"
            f"create_atoms 1 single {g17(0.5 * L - 0.5 * r0)} {g17(0.5 * L)} {g17(0.5 * L)}\ncreate_atoms 1 single {g17(0.5 * L + 0.5 * r0)} {g17(0.5 * L)} {g17(0.5 * L)}\n"
            f"set group all diameter {g17(2 * R0)} density {g17(num['rho'])}\nset group all quat 1 0 0 0\npair_style zero {g17(1.2 * r0)}\npair_coeff * *\n"
            + BPM_STYLE.replace("overlay/pair", "store/local brk 1 time id1 id2 overlay/pair") + "\n" + bt.line(1) +
            f"\nneighbor {g17(0.2 * R0)} bin\ncreate_bonds single/bond 1 1 2\ngroup g2 id 2\ntimestep {g17(dt)}\nvelocity g2 set {g17(v)} 0.0 0.0\nfix m g2 move linear {g17(v)} 0.0 0.0\n"
            f"dump b all local 1 broken.dump f_brk[1] f_brk[2] f_brk[3]\nthermo_style custom step bonds\nthermo {n}\nrun {n}\n"
            'print "bonds $(bonds:%.0f)" file bonds.txt\n')
    cmd = ctx.mpi + ["2"] + ctx.cmd if ranks > 1 else ctx.cmd
    out = run_deck(cmd, ctx.folder / "store_local", "in.break", deck, ctx.deadline)
    grid = "2 by 1 by 1 MPI processor grid" in out
    frames = read_dump(ctx.folder / "store_local" / "broken.dump")
    left = int((ctx.folder / "store_local" / "bonds.txt").read_text(encoding="utf-8").split()[1])
    return {"ranks": 2 if grid else 1, "crosses_rank_boundary": grid, "n_broken": 1 - left, "n_lines": sum(len(f.rows) for f in frames)}


def f01_event_energy(ctx: Context) -> bool:
    """store/local 에 저장 에너지 칸을 달아 본다 — 거부하면 파단 직전 저장량을 남길 길이 없다."""
    bt = bond_type(ctx.num, repr(ctx.num["a_fixed_um"]), ctx.num["W_F07"], 0.0)
    deck = (HEAD_BPM.format(b="p p f", cut="3.0") + "region box block 0 5 0 5 0 5\ncreate_box 1 box bond/types 1 extra/bond/per/atom 2 extra/special/per/atom 4\n"
            "pair_style zero 1.0\npair_coeff * *\n" + BPM_STYLE.replace("overlay/pair", "store/local brk 1 time id1 id2 engpot overlay/pair") + "\n" + bt.line(1) + '\nprint "F0 accepted"\n')
    return "F0 accepted" in ctx.deck("event_energy", "in.engpot", deck, expect_error=True).splitlines()


def f01_mdr(ctx: Context) -> Tuple[dict, dict]:
    """MDR 쪽 길: η_n · x_γ,t 가 들어가는 자리와 단위 · 접촉 면적 · 두 쪽 겹침 · 힘을 내는 쌍 가리기 · 판."""
    num = ctx.num
    P = max(num["v_S1"])
    d = derive(num, P)
    R0, dt, E, nu = num["R0_um"], d["dt_us"], num["E_GPa"], num["nu"]
    dy = yield_side_um(R0, E, nu, num["Y_GPa"], 4.4)
    side = 0.4 * dy                                            # 항복 전
    n = 20
    v = 0.02                                                   # 다가오는 속도
    vt = 0.3 * num["mu_t"] * mdr_elastic_nN(side, R0, E, nu) / (num["x_gt"] * d["eta"] + d["k_t"] * n * dt)      # 옆 속도 — 마찰 한계의 30 % 까지만
    R2 = 1.2 * R0                                              # 다른 반지름 짝
    big = 0.05 * R0                                            # 항복을 크게 넘는 겹침 (눌렀다 놓는 짝)
    L = 10.0 * R0
    y = [L * (k + 0.5) for k in range(5)]
    close = 2.0 * side + v * n * dt                            # 다가오는 짝: n 걸음 뒤에 꼭 2·side 가 되게
    ctr = {1: (2.0 * R0 - 2.0 * side + v * n * dt, y[0]), 2: (2.0 * R0 - 2.0 * side, y[1]), 3: (R0 + R2 - 2.0 * side, y[2]), 4: (2.0 * R0, y[3]), 5: (2.0 * R0, y[4])}
    atoms = []
    for k in range(1, 6):
        x, yy = ctr[k]
        atoms += [f"{2 * k - 1} 1 {g17(2 * R0)} {g17(num['rho'])} 0 {g17(yy)} 0", f"{2 * k} 1 {g17(2 * (R2 if k == 3 else R0))} {g17(num['rho'])} {g17(x)} {g17(yy)} 0"]
    folder = ctx.folder / "mdr"
    folder.mkdir(parents=True, exist_ok=True)
    write_text(folder / "mdr.data", f"f0 mdr cases\n\n10 atoms\n1 atom types\n\n{g17(-L)} {g17(L)} xlo xhi\n0 {g17(5 * L)} ylo yhi\n{g17(-L)} {g17(L)} zlo zhi\n\nAtoms # sphere\n\n"
                                     + "\n".join(atoms) + "\n")
    m, vb = 2000, big / (2000 * dt)                            # 4 · 5 번 짝을 big 만큼 누른다
    back = 1000                                                # 5 번은 그 반을 되돌린다
    out = "c_pp[1] c_pp[2] c_pl[1] c_pl[2] c_pl[3] c_pl[4]"
    deck = (HEAD_MDR.format(b="f f f", cut=g17(4.0 * R0)) + "read_data mdr.data\n" + mdr_pair_line(num, d) +
            f"\nneighbor {g17(0.4 * R0)} bin\nneigh_modify delay 0 every 1 check yes\ntimestep {g17(dt)}\n"
            "group odd id 1 3 5 7 9\ngroup a2 id 2\ngroup b2 id 4\ngroup c2 id 6\ngroup d2 id 8 10\ngroup e2 id 10\ngroup still union odd c2\n"
            f"velocity a2 set {g17(-v)} 0 0\nvelocity b2 set 0 0 {g17(vt)}\n"
            f"fix f0 still move linear 0 0 0\nfix f1 a2 move linear {g17(-v)} 0 0\nfix f2 b2 move linear 0 0 {g17(vt)}\nfix f3 d2 move linear 0 0 0\nrun 0 post no\n"
            "compute pl all pair/local dist force p4 p13 cutoff radius\ncompute pp all property/local patom1 patom2 cutoff radius\n"
            f"run {n} post no\nwrite_dump all local elastic.dump {out} modify format float %.17g\n"
            f"unfix f1\nunfix f2\nunfix f3\nvelocity a2 set 0 0 0\nvelocity b2 set 0 0 0\ngroup rest union a2 b2\nfix f1 rest move linear 0 0 0\n"
            f"velocity d2 set {g17(-vb)} 0 0\nfix f3 d2 move linear {g17(-vb)} 0 0\nrun {m} post no\nunfix f3\nvelocity d2 set 0 0 0\ngroup d1 id 8\nfix f3 d1 move linear 0 0 0\n"
            f"velocity e2 set {g17(vb)} 0 0\nfix f4 e2 move linear {g17(vb)} 0 0\nrun {back} post no\nunfix f4\nvelocity e2 set 0 0 0\nfix f4 e2 move linear 0 0 0\nrun 1 post no\n"
            f"write_dump all local plastic.dump {out} modify format float %.17g\n")
    ctx.deck("mdr", "in.mdr", deck)

    def table(name):
        f, = read_dump(folder / name)
        return {(int(min(r[0], r[1])), int(max(r[0], r[1]))): r[2:] for r in f.rows}
    e, p = table("elastic.dump"), table("plastic.dump")
    dist, F, _, A = e[(1, 2)]
    s1 = 0.5 * (2.0 * R0 - dist)
    eta_read = F - mdr_elastic_nN(s1, R0, E, nu)
    eta_pairs = [("normal", repr(d["eta"] * v), repr(eta_read))]
    eta_pairs.append(("tangential", repr(num["x_gt"] * d["eta"] * vt), repr(e[(3, 4)][2] - d["k_t"] * n * dt * vt)))
    area_pairs = [("elastic", repr(math.pi * s1 * R0), repr(A))]
    dist3, _, _, A3 = e[(5, 6)]
    d1, d2 = side_overlaps(R0 + R2 - dist3, R0, R2)
    overlap_pairs = [("side", repr(A3), repr(0.5 * math.pi * (d1 * R0 + d2 * R2)))]
    pressed, released = p[(7, 8)], p[(9, 10)]
    flag = {"n_pressed": 1, "n_flagged_pressed": int(pressed[1] > 0), "n_released": int(released[0] < 2.0 * R0), "n_flagged_released": int(released[1] > 0)}
    rec = {"delta_Y_side_um": dy, "elastic_side_um": s1, "speed_m_s": v, "side_speed_m_s": vt, "eta_pg_per_us": d["eta"], "k_t": d["k_t"], "pressed_dist_force_fs_area": pressed, "released_dist_force_fs_area": released,
           "approach_start_overlap_um": close - v * n * dt, "limit_friction_nN": num["mu_t"] * e[(3, 4)][1]}
    return {"eta_pairs": eta_pairs, "area_pairs": area_pairs, "overlap_pairs": overlap_pairs, "active_contact_flag": flag}, rec


def f01_plates(ctx: Context) -> dict:
    """실제 경계 — 구 하나를 두 MDR 판 사이에서 누른다 (x · y 주기 · 위 판이 움직인다): 두 판의 힘이 같고 항복 전 닫힌식과 맞나."""
    num = ctx.num
    d = derive(num, max(num["v_S1"]))
    R0, dt = num["R0_um"], d["dt_us"]
    side = 0.4 * yield_side_um(R0, num["E_GPa"], num["nu"], num["Y_GPa"], 4.4)
    L, H = 6.0 * R0, 2.0 * R0
    n = 4000
    vz = 2.0 * side / (n * dt)
    wall = "granular " + mdr_model(num, d, num["mu_wall"])
    deck = (HEAD_MDR.format(b="p p f", cut=g17(4.0 * R0)) + f"region box block 0 {g17(L)} 0 {g17(L)} {g17(-R0)} {g17(H + R0)}\ncreate_box 1 box\ncreate_atoms 1 single {g17(0.5 * L)} {g17(0.5 * L)} {g17(R0)}\n"
            f"set group all diameter {g17(2 * R0)} density {g17(num['rho'])}\n" + mdr_pair_line(num, d) + f"\nneighbor {g17(0.4 * R0)} bin\ntimestep {g17(dt)}\n"
            f"variable zt equal {g17(-vz)}*step*dt\nregion rb plane 0 0 0 0 0 1 side in units box\nregion rt plane 0 0 {g17(H)} 0 0 -1 side in units box move NULL NULL v_zt\n"
            f"fix wb all wall/gran/region {wall} region rb contacts\nfix wt all wall/gran/region {wall} region rt contacts\nfix in all nve/sphere\nfix vis all viscous {g17(0.2 * math.sqrt(d['m_pg'] * d['k_t']))}\n"
            f"run {n} post no\nvariable zt equal {g17(-2.0 * side)}\nrun {3 * n} post no\ncompute ft all reduce sum f_wt[4]\ncompute fb all reduce sum f_wb[4]\ncompute at all reduce sum f_wt[9]\nrun 0 post no\n"
            'print "$(c_ft:%.17g) $(c_fb:%.17g) $(c_at:%.17g) $(z[1]:%.17g)" file plates.txt\n')
    ctx.deck("plates", "in.plates", deck)
    ft, fb, at, z = (float(x) for x in (ctx.folder / "plates" / "plates.txt").read_text(encoding="utf-8").split())
    want = mdr_elastic_nN(side, R0, num["E_GPa"], num["nu"])
    return {"F_top_nN": ft, "F_bottom_nN": fb, "closed_form_nN": want, "contact_area_top_um2": at, "closed_form_area_um2": math.pi * side * R0, "z_um": z}


def bond_virial_sign(ctx: Context) -> bool:
    """당겨진 결합 하나의 비리얼 압력이 양인가 — LAMMPS 의 다른 힘은 음이 표준이다 (판을 섞으면 두 부호가 한 값에 더해진다)."""
    bt, R0 = bond_type(ctx.num, repr(ctx.num["a_fixed_um"]), ctx.num["W_F07"], 0.0), ctx.num["R0_um"]
    r0 = 2.0 * math.sqrt(R0 ** 2 - ctx.num["a_fixed_um"] ** 2)
    L, u = 8.0 * R0, 0.3 * bt.u_c_um
    deck = (HEAD_BPM.format(b="p p f", cut=g17(3.0 * r0)) + f"region box block 0 {g17(L)} 0 {g17(L)} 0 {g17(L)}\ncreate_box 1 box bond/types 1 extra/bond/per/atom 2 extra/special/per/atom 4\n"
            f"create_atoms 1 single 1 1 1\ncreate_atoms 1 single 1 1 {g17(1 + r0)}\nset group all diameter {g17(2 * R0)} density {g17(ctx.num['rho'])}\nset group all quat 1 0 0 0\npair_style zero {g17(1.2 * r0)}\npair_coeff * *\n"
            f"{BPM_STYLE}\n{bt.line(1)}\nneighbor {g17(0.2 * R0)} bin\ncreate_bonds single/bond 1 1 2\ntimestep {g17(bt.T_b_us / 200)}\nrun 0 post no\nset atom 2 z {g17(1 + r0 + u)}\ncompute pv all pressure NULL virial\n"
            "thermo_style custom step c_pv[3]\nrun 0 post no\n" + 'print "$(c_pv[3]:%.17g) $(vol:%.17g)" file sign.txt\n')
    ctx.deck("sign", "in.sign", deck)
    p, vol = (float(x) for x in (ctx.folder / "sign" / "sign.txt").read_text(encoding="utf-8").split())
    want = bt.k[0] * u * (r0 + u) / vol
    if abs(abs(p) / want - 1.0) > 1e-6:
        raise TechnicalStop(f"결합 비리얼의 크기가 손 답과 다르다: {p} · {want}")
    return p > 0


def f01_t18(ctx: Context) -> Optional[dict]:
    """핀과 다른 실행본이면 요청 3 의 T1–T8 (18 건) 을 그대로 돌린다."""
    out = ctx.folder / "t18"
    p = subprocess.run([sys.executable, str(_HERE / "req03_trackb_twosphere.py"), "--lmp", ctx.lmp, "--out-dir", str(out)], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, universal_newlines=True, env=dict(_env(), PYTHONDONTWRITEBYTECODE="1"), timeout=max(1.0, ctx.deadline - time.time()))
    write_text(ctx.folder / "t18.out", p.stdout)
    try:
        r = json.loads((out / "req03_trackB_twosphere_results.json").read_text(encoding="utf-8"))
        return {"n_cases": int(r["n_cases"]), "n_pass": int(r["n_pass"])}
    except (OSError, ValueError, KeyError):
        return {"n_cases": 0, "n_pass": 0}


def item_f01(ctx: Context) -> dict:
    num = ctx.num
    facts = ctx.facts
    d = derive(num, max(num["v_S1"]))
    bt = bond_type(num, repr(num["a_fixed_um"]), num["W_F07"], num["zeta_damp"])
    probe_mdr = HEAD_MDR.format(b="p p f", cut="3.0") + "region box block 0 5 0 5 0 5\ncreate_box 1 box\n" + mdr_pair_line(num, d) + '\nprint "F0 accepted"\n'
    probe_bpm = (HEAD_BPM.format(b="p p f", cut="3.0") + "region box block 0 5 0 5 0 5\ncreate_box 1 box bond/types 1 extra/bond/per/atom 2 extra/special/per/atom 4\npair_style zero 1.0\npair_coeff * *\n"
                 + BPM_STYLE + "\n" + bt.line(1) + '\nprint "F0 accepted"\n')
    ok = {k: "F0 accepted" in ctx.deck("build", "in." + k, t, expect_error=True).splitlines() for k, t in (("mdr", probe_mdr), ("bpm", probe_bpm))}
    r: dict = {"item": "f01", "build": {"packages": facts["packages"], "mdr_line_ok": ok["mdr"], "bpm_line_ok": ok["bpm"], "is_pin_binary": facts["is_pin_binary"],
                                        "version": facts["version"], "is_pin_version": facts["is_pin_version"]}}
    if not all(ok.values()):
        return r
    r["twosphere_T1_T8"] = f01_t18(ctx)
    pairs, bonds = f01_bonds(ctx)
    r["force_pairs"] = pairs
    rows = [bond_row(p["bond"], p["i"], p["j"], p["type"], bonds["info"]["types"][p["type"]], p["r0"], repr(num["a_fixed_um"])) for p in bonds["info"]["place"].values()]
    ref_text = dump_text("S3 기준 덤프", bonds["ref"], rows, {})
    write_text(ctx.folder / "S3_reference.txt", ref_text)
    pv = bonds["cases"]["virial_kPa"]
    hold_text = dump_text("유지 끝 덤프", bonds["now"], rows, {"S3_reference_sha256": sha256(ctx.folder / "S3_reference.txt"), "stress_kPa_lammps_sign": " ".join(map(g15, pv))})
    write_text(ctx.folder / "hold_end.txt", hold_text)
    n = len(bonds["now"].rows)
    r["S3_reference_dump"], r["hold_end_dump"] = check_dump_text(ref_text, n, len(rows)), check_dump_text(hold_text, n, len(rows))
    mdr, rec = f01_mdr(ctx)
    r.update(mdr)
    r["store_local"] = f01_store_local(ctx)
    r["event_energy_recordable"] = f01_event_energy(ctx)
    r["damping_work_output"] = False                           # 소스에 감쇠 일을 쌓는 칸도 내보내는 낱말도 없다 (bond_bpm_rotational.cpp · bond_bpm.cpp)
    r["records"] = {"bond_cases": bonds["cases"], "mdr": rec, "plates": f01_plates(ctx),
                    "bond_virial_tension_positive": bond_virial_sign(ctx)}
    return r


# ───────────────────────── 8. F0-2 — 두 구 ─────────────────────────

def two_sphere_deck(num: dict, d: dict, close_um: float, speed: float, every: int) -> Tuple[str, int]:
    """한 구를 두고 다른 구를 일정한 속도로 밀어 넣었다가 같은 속도로 되돌린다."""
    R0 = num["R0_um"]
    n = int(math.ceil(close_um / (speed * d["dt_us"]) / every)) * every
    v = close_um / (n * d["dt_us"])
    line = '"$(step) $(z[1]:%.17g) $(z[2]:%.17g) $(fz[1]:%.17g) $(fz[2]:%.17g) $(c_F:%.17g) $(c_A:%.17g) $(c_r1:%.17g) $(c_r2:%.17g)"'
    deck = (HEAD_MDR.format(b="f f f", cut=g17(4.0 * R0)) + f"region box block {g17(-4 * R0)} {g17(4 * R0)} {g17(-4 * R0)} {g17(4 * R0)} {g17(-4 * R0)} {g17(6 * R0)}\ncreate_box 1 box\n"
            f"create_atoms 1 single 0 0 0\ncreate_atoms 1 single 0 0 {g17(2 * R0)}\nset group all diameter {g17(2 * R0)} density {g17(num['rho'])}\n" + mdr_pair_line(num, d) +
            f"\nneighbor {g17(0.4 * R0)} bin\nneigh_modify delay 0 every 1 check yes\ntimestep {g17(d['dt_us'])}\ngroup a id 1\ngroup b id 2\n"
            f"velocity b set 0 0 {g17(-v)}\nfix ma a move linear 0 0 0\nfix mb b move linear 0 0 {g17(-v)}\nrun 0 post no\n"
            "compute pl all pair/local force p13 cutoff radius\ncompute F all reduce sum c_pl[1] inputs local\ncompute A all reduce sum c_pl[2] inputs local\n"
            "compute r all property/atom radius\ncompute r1 a reduce max c_r\ncompute r2 b reduce max c_r\n"
            f"fix out all print {every} {line} file load.txt screen no title \"step z1_um z2_um fz1_nN fz2_nN F_pair_nN area_um2 R1_um R2_um\"\nthermo 0\nrun {n} post no\nunfix out\n"
            f"unfix mb\nvelocity b set 0 0 {g17(v)}\nfix mb b move linear 0 0 {g17(v)}\n"
            f"fix out all print {every} {line} file unload.txt screen no title \"step z1_um z2_um fz1_nN fz2_nN F_pair_nN area_um2 R1_um R2_um\"\nrun {n} post no\n")
    return deck, n


def _slope(xy: Sequence[Tuple[float, float]]) -> float:
    n = len(xy)
    mx, my = sum(x for x, _ in xy) / n, sum(y for _, y in xy) / n
    sxx = sum((x - mx) ** 2 for x, _ in xy)
    return sum((x - mx) * (y - my) for x, y in xy) / sxx if sxx > 0 else float("nan")


def _area_under(xy: Sequence[Tuple[float, float]]) -> float:
    return sum(0.5 * (a[1] + b[1]) * (b[0] - a[0]) for a, b in zip(xy, xy[1:]))


def reduce_two_sphere(rows: Sequence[tuple], num: dict, eta: float, v_close: float) -> dict:
    """(가지 · 걸음 · 거리 · 힘 · 면적 · 두 반지름) 줄들 → 판정이 읽을 값.

    힘 = LAMMPS 가 준 쌍 법선력 (감쇠 포함).  Hertz 는 감쇠를 뺀 접촉 힘으로 견준다 (다가오는 속도가 정해져 있어 감쇠 = η v).
    항복 변위는 면적 기록에서 되찾는다: 항복 뒤 면적 = π(2δR − δ²) + π(δ_Y² − δ_Y R) (δ = 한 쪽).
    """
    R0, E, nu = num["R0_um"], num["E_GPa"], num["nu"]
    n_bad = sum(1 for r in rows if not all(math.isfinite(x) for x in r[1:]))
    out: dict = {"eta_pg_per_us": eta, "v_close_m_s": v_close, "n_rows": len(rows), "n_nonfinite": n_bad}
    if n_bad:
        return out
    load = [(2.0 * R0 - r[2], r[3], r[4]) for r in rows if r[0] == "load"]
    unload = [(2.0 * R0 - r[2], r[3], r[4]) for r in rows if r[0] == "unload"]
    peak = load[-1]
    F_max = peak[1]
    out.update(F_max_nN=F_max, delta_max_um=peak[0], a_c_at_peak_um=math.sqrt(max(0.0, peak[2]) / math.pi), R_max_um=max(max(r[5], r[6]) for r in rows))
    # 항복
    dY, spread = None, None
    found = []
    for d, _, A in load:
        s = 0.5 * d
        if s > 0 and abs(A - math.pi * s * R0) > 1e-7 * math.pi * s * R0:
            q = (2.0 * s * R0 - s * s) - A / math.pi
            disc = R0 * R0 - 4.0 * q
            if disc >= 0:
                found.append(0.5 * (R0 - math.sqrt(disc)))
        if len(found) == 5:
            break
    if found:
        dY, spread = sorted(found)[len(found) // 2], max(found) - min(found)
    out.update(delta_Y_side_um=dY, delta_Y_spread_um=spread)
    try:
        a14, a22 = (yield_side_um(R0, E, nu, num["Y_GPa"], x) for x in (4.4, 1.1))
        out.update(delta_Y_A14_side_um=a14, delta_Y_A22_side_um=a22, delta_Y_closer_to=None if dY is None else "A.14" if abs(dY - a14) <= abs(dY - a22) else "A.22")
    except ValueError:
        out.update(delta_Y_A14_side_um=None, delta_Y_A22_side_um=None, delta_Y_closer_to=None)
    # Hertz (탄성 구간 = 닿은 뒤부터 잰 항복 변위까지)
    top = peak[0] if dY is None else 2.0 * dY
    el = [(d, F) for d, F, _ in load if 0.0 < d < top]
    worst = worst_raw = 0.0
    for d, F in el:
        h = hertz_pair_nN(d, R0, E, nu)
        worst, worst_raw = max(worst, abs((F - eta * v_close) / h - 1.0)), max(worst_raw, abs(F / h - 1.0))
    out.update(n_elastic_rows=len(el), hertz_rel_err_max=worst, hertz_rel_err_max_with_damping=worst_raw)
    # 기울기 · 일 · 남은 겹침
    zero = next((k for k, (_, F, _) in enumerate(unload) if F <= 0.0), None)
    down = [(peak[0], F_max)] + [(d, F) for d, F, _ in (unload if zero is None else unload[:zero])]
    if zero is not None:                                       # 힘이 0 이 되는 자리 (두 기록 사이는 곧게)
        (d0, F0), (d1, F1) = down[-1], unload[zero][:2]
        cross = d0 + (d1 - d0) * F0 / (F0 - F1) if F0 != F1 else d1
        down.append((cross, 0.0))
    out["residual_overlap_um"] = down[-1][0] if zero is not None else 0.0
    for tag, low in (("50", num["slope_low"]), ("70", num["slope_low_check"])):
        up = [(d, F) for d, F, _ in load if F >= low * F_max]
        dn = [(d, F) for d, F in down if F >= low * F_max]
        out[f"n_load_{tag}"], out[f"n_unload_{tag}"] = len(up), len(dn)
        out[f"slope_load_{tag}_nN_per_um"] = _slope(up) if len(up) >= 2 else None
        out[f"slope_unload_{tag}_nN_per_um"] = _slope(dn) if len(dn) >= 2 else None
    W = _area_under([(d, F) for d, F, _ in load])
    back = -_area_under(down)
    out.update(W_load_fJ=W, W_recovered_fJ=back, D_fJ=W - back)
    return out


def _read_print(path: Path, phase: str) -> List[tuple]:
    rows = []
    for ln in Path(path).read_text(encoding="utf-8").splitlines()[1:]:
        st, z1, z2, f1, f2, F, A, r1, r2 = (float(x) for x in ln.split())
        rows.append((phase, st, z2 - z1, F, A, r1, r2, f1, f2))
    return rows


def item_f02(ctx: Context) -> dict:
    num, ch = ctx.num, ctx.choices
    runs = []
    speeds = sorted(set(num["v_S1"].values()))
    if len(speeds) != 2:
        raise Refuse("η_n 두 값이 나오는 판 속도가 둘이어야 한다")
    for v_p in speeds:
        P = min(p for p, v in num["v_S1"].items() if v == v_p)
        d = derive(num, P)
        sub = f"eta_{d['eta']:.0f}"
        deck, n = two_sphere_deck(num, d, ch["two_sphere_close_um"], ch["two_sphere_speed_m_s"], ch["two_sphere_print_every"])
        ctx.deck(sub, "in.two", deck)
        folder = ctx.folder / sub
        rows = _read_print(folder / "load.txt", "load") + _read_print(folder / "unload.txt", "unload")
        v = ch["two_sphere_close_um"] / (n * d["dt_us"])
        r = reduce_two_sphere([x[:7] for x in rows], num, d["eta"], v)
        biggest = max((abs(x[7]) for x in rows if math.isfinite(x[7])), default=0.0)
        r["equal_and_opposite_rel"] = max((abs(x[7] + x[8]) for x in rows if math.isfinite(x[7] + x[8])), default=0.0) / biggest if biggest else None
        r["steps_each_way"] = n
        runs.append(r)
        for name in ("load.txt", "unload.txt"):
            gzip_same(folder / name)
    return {"item": "f02", "runs": runs}


# ───────────────────────── 9. S0–S2 침대 (F0-3 · F0-4) ─────────────────────────

class BedState(NamedTuple):
    """한 순간의 침대.  압력은 압축이 양 [MPa] · 비리얼 분모 = L² × 판 사이 높이 (등록 §6-5 의 V_bed · 판 접촉 몫은 들지 않는다)."""
    step: int
    H_um: float
    P_top_MPa: float
    P_bot_MPa: float
    p_vir_MPa: Tuple[float, float, float]
    KE_fJ: float                                               # 병진 + 회전
    KE_rot_fJ: float = 0.0


def plate_speed(P_MPa: float, target_MPa: float, H_um: float, Z: float, v_max: float, dt_us: float, n: int, clip: float) -> float:
    """위 판 비례 되먹임 (O1) → 판 속도 [µm/µs · 위가 양]: (잰 압력 − 목표압) ÷ Z · 그 단계의 등록 속도와 '제어 걸음마다 높이의 ±0.1 %' 를 넘지 않는다."""
    v = (P_MPa - target_MPa) * MPA / Z
    top = min(v_max, clip * H_um / (n * dt_us))
    return max(-top, min(top, v))


def _row(st: BedState, phase: str, v: float, W: float) -> dict:
    return {"step": st.step, "phase": phase, "H_um": st.H_um, "P_top_MPa": st.P_top_MPa, "P_bot_MPa": st.P_bot_MPa, "p_vir_xx_MPa": st.p_vir_MPa[0],
            "p_vir_yy_MPa": st.p_vir_MPa[1], "p_vir_zz_MPa": st.p_vir_MPa[2], "KE_fJ": st.KE_fJ, "KE_rot_fJ": st.KE_rot_fJ, "v_plate_m_s": v, "W_top_fJ": W}


def drive_press_hold(bed, target: float, v_press: float, hold_steps: int, band: float, every: int, ctl: int, Z: float, clip: float, slowdown: str,
                     cap_steps: float, on_record=None) -> dict:
    """S1: 등록 속도로 누르고 · 목표압 ± band 에 처음 든 기록 걸음부터 hold_steps 걸음 유지.

    slowdown = from_start: 되먹임을 처음부터 켠다 (등록 속도가 위 끝이라 목표압 바로 앞에서만 느려진다) · after_band: 압력이 대역 아래 끝에 처음 닿을 때부터 켠다
    (기록이 아니라 읽을 때마다 본다 — 단단한 침대는 기록 100 걸음 사이에 대역을 건너뛸 수 있고, 그러면 끝없이 누르게 된다).
    기록은 every 걸음마다 (S1 시작부터 센 걸음).  상한에 닿으면 기술 중지 (늘리지 않는다).
    """
    st, start, rows, W, s0, dP, touched = bed.state, bed.state.step, [], 0.0, None, 0.0, False
    lo, hi = target * (1.0 - band), target * (1.0 + band)
    while s0 is None or st.step < s0 + hold_steps:
        touched = touched or st.P_top_MPa >= lo
        follow = slowdown == "from_start" or touched
        v = plate_speed(st.P_top_MPa, target, st.H_um, Z, v_press, bed.dt, ctl, clip) if follow else -v_press
        # 되먹임이 판 속도를 바꿀 수 있는 자리나 대역 가까이에서는 짧게 끊어 본다 (멀리서는 속도가 어차피 등록값 그대로다)
        gap = target - st.P_top_MPa
        near = s0 is not None or gap <= (Z * v_press / MPA if follow else band * target) + 2.0 * dP
        n = ctl if near else every - (st.step - start) % every
        if st.step + n - start > cap_steps:
            raise TechnicalStop(f"단계 상한 {cap_steps:.0f} 걸음에 닿았다 (목표 {target:g} · 지금 {st.P_top_MPa:.4g} MPa)")
        old, st = st, bed.advance(v, n)
        W += 0.5 * (old.P_top_MPa + st.P_top_MPa) * MPA * bed.A * (-v) * n * bed.dt
        if (st.step - start) % every == 0:
            if s0 is None and lo <= st.P_top_MPa <= hi:
                s0 = st.step
            dP = max(0.0, st.P_top_MPa - rows[-1]["P_top_MPa"]) if rows else 0.0
            rows.append(_row(st, "press" if s0 is None else "hold", v, W))
            if on_record:
                on_record(st, rows[-1])
    held = [r for r in rows if r["phase"] == "hold"]
    P = [r["P_top_MPa"] for r in held]
    return {"rows": rows, "reached": True, "W_comp_fJ": W, "steps": st.step - start,
            "hold": {"start_step": s0, "end_step": st.step, "n_records": len(held), "n_expected": hold_steps // every + 1, "P_min_MPa": min(P), "P_max_MPa": max(P),
                     "P_mean_MPa": sum(P) / len(P), "P_last_MPa": P[-1], "KE_over_W_last": held[-1]["KE_fJ"] / W if W > 0 else float("inf")}}


def drive_unload(bed, v_up: float, sig_tol: float, ke_ratio: float, W_comp: float, settle_steps: int, every: int, max_records: Optional[int] = None, on_record=None) -> dict:
    """S2: 판 압력이 sig_tol 보다 크면 등록 속도로 올리고 · 아니면 세운다 (내리지 않는다).
    끝 = 기록마다 |σ_zz| ≤ sig_tol ∧ KE/W_comp ≤ ke_ratio 가 settle_steps 걸음 연속."""
    st, start, rows, first = bed.state, bed.state.step, [], None
    while first is None or st.step - first < settle_steps:
        v = v_up if st.P_top_MPa > sig_tol else 0.0
        st = bed.advance(v, every)
        rows.append(_row(st, "unload", v, W_comp))
        if on_record:
            on_record(st, rows[-1])
        good = abs(st.p_vir_MPa[2]) <= sig_tol and abs(st.P_top_MPa) <= sig_tol and st.KE_fJ <= ke_ratio * W_comp
        first = (st.step if first is None else first) if good else None
        if max_records is not None and len(rows) >= max_records:
            raise TechnicalStop(f"S2 가 {max_records} 기록 안에 가라앉지 않았다")
    return {"rows": rows, "finished": True, "settled_steps": st.step - first, "steps": st.step - start}


class OverlapTracker:
    """쌍마다 지금까지의 가장 큰 겹침 (LAMMPS 의 deltamax 와 같은 뜻) 을 기록마다 갱신해, 캡 전 두 쪽 겹침 ÷ 반지름의 최대를 잡는다.

    LAMMPS 는 이 값을 내보내지 않는다 → 위치와 반지름에서 카드 식 (3) · (4) 로 다시 센다.  기록 (100 걸음) 사이의 꼭대기는 놓칠 수 있다 — 그 사이 판이 움직인 거리 (`plate_travel_per_record_um`) 를 같이 적는다.
    """

    def __init__(self, Lx: float, Ly: float):
        self.Lx, self.Ly = Lx, Ly
        self.pairs: Dict[Tuple[int, int], float] = {}
        self.worst = {"side_over_R": 0.0, "step": None, "pair": None}

    def _touching(self, atoms: Dict[int, Tuple[float, float, float, float]]):
        cell = 2.0 * max(a[3] for a in atoms.values())
        nx, ny = max(1, int(self.Lx / cell)), max(1, int(self.Ly / cell))
        grid: Dict[Tuple[int, int, int], List[int]] = {}
        where = {}
        for i, (x, y, z, _) in atoms.items():
            c = (int(x % self.Lx / self.Lx * nx) % nx, int(y % self.Ly / self.Ly * ny) % ny, int(math.floor(z / cell)))
            where[i] = c
            grid.setdefault(c, []).append(i)
        xs, ys = sorted({-1 % nx, 0, 1 % nx}), sorted({-1 % ny, 0, 1 % ny})
        hx, hy = 0.5 * self.Lx, 0.5 * self.Ly
        for i, (x, y, z, r) in atoms.items():
            cx, cy, cz = where[i]
            for ox in xs:
                for oy in ys:
                    for oz in (-1, 0, 1):
                        for j in grid.get(((cx + ox) % nx, (cy + oy) % ny, cz + oz), ()):
                            if j <= i:
                                continue
                            bx, by, bz, s = atoms[j]
                            dx, dy, dz = bx - x, by - y, bz - z
                            dx += self.Lx if dx < -hx else -self.Lx if dx > hx else 0.0
                            dy += self.Ly if dy < -hy else -self.Ly if dy > hy else 0.0
                            d2 = dx * dx + dy * dy + dz * dz
                            if d2 < (r + s) * (r + s):
                                yield i, j, r + s - math.sqrt(d2), r, s

    def add(self, step: int, atoms: Dict[int, Tuple[float, float, float, float]]) -> None:
        now = {}
        for i, j, delta, r, s in self._touching(atoms):
            top = max(delta, self.pairs.get((i, j), 0.0))
            now[(i, j)] = top
            di, dj = side_overlaps(top, r, s)
            x = max(di / r, dj / s)
            if x > self.worst["side_over_R"]:
                self.worst = {"side_over_R": x, "step": step, "pair": [i, j]}
        self.pairs = now


def union_fraction(spheres: Sequence[Tuple[float, float, float, float]], Lx: float, Ly: float, H: float, n: int, seed: int) -> dict:
    """충전율 = 구들의 합집합 ÷ (L_x L_y × 판 사이 높이) — 몬테카를로 (x · y 주기 · z 0–H 안의 점만 · 등록 §6-1)."""
    cell = max(s[3] for s in spheres)
    nx, ny, nz = max(1, int(Lx / cell)), max(1, int(Ly / cell)), max(1, int(H / cell))
    ax, ay, az = Lx / nx, Ly / ny, H / nz
    grid: Dict[int, List[Tuple[float, float, float, float]]] = {}
    for x, y, z, r in spheres:
        x, y = x % Lx, y % Ly
        for ix in range(int(math.floor((x - r) / ax)), int(math.floor((x + r) / ax)) + 1):
            for iy in range(int(math.floor((y - r) / ay)), int(math.floor((y + r) / ay)) + 1):
                sx, sy = x - (ix // nx) * Lx, y - (iy // ny) * Ly      # 그 칸에서 보이는 주기 상
                for iz in range(max(0, int(math.floor((z - r) / az))), min(nz - 1, int(math.floor((z + r) / az))) + 1):
                    grid.setdefault(((ix % nx) * ny + iy % ny) * nz + iz, []).append((sx, sy, z, r * r))
    rng, inside = random.Random(seed), 0
    rnd = rng.random
    for _ in range(n):
        px, py, pz = rnd() * Lx, rnd() * Ly, rnd() * H
        for x, y, z, rr in grid.get((min(nx - 1, int(px / ax)) * ny + min(ny - 1, int(py / ay))) * nz + min(nz - 1, int(pz / az)), ()):
            if (px - x) * (px - x) + (py - y) * (py - y) + (pz - z) * (pz - z) <= rr:
                inside += 1
                break
    phi = inside / n
    return {"phi": phi, "standard_error": math.sqrt(max(phi * (1.0 - phi), 1.0 / n) / n), "n_points": n, "seed": seed}


def s0_positions(seed: int, N: int, L: float, H: float, R: float) -> List[Tuple[float, float, float]]:
    """시드로 정해지는 무작위 자리 (파이썬 `random.Random` · 판에서 R 만큼 안쪽)."""
    rng = random.Random(seed)
    return [(rng.random() * L, rng.random() * L, R + rng.random() * (H - 2.0 * R)) for _ in range(N)]


def contact_summary(rows: Sequence[Tuple[int, int, float, float, float]], radii: Dict[int, float]) -> dict:
    """제하 끝 접촉 (i · j · 거리 · 법선력 · MDR 면적) → 결합 대상 (힘을 내는 쌍) 의 등가 원반경 범위 (등록 §4-3 · §6-1 · §8-2 F0-4).
    반경 규칙은 봉인 모듈 그대로 (로그 2 % · 선형 80 은 나란한 셈)."""
    act = [(i, j, math.sqrt(A / math.pi)) for i, j, _, F, A in rows if F > 0.0]
    out = {"n_touching": len(rows), "n_active": len(act), "n_touching_without_force": len(rows) - len(act)}
    lim = [min(radii[i], radii[j]) for i, j, _ in act]
    a = [x for _, _, x in act]
    out["n_a_ge_R"] = sum(1 for x, r in zip(a, lim) if x >= r)
    out["n_a_nonpositive"] = sum(1 for x in a if x <= 0.0)
    s = sorted(a)
    out.update({k: (s[min(len(s) - 1, int(math.ceil(p * len(s))) - 1 if p else 0)] if s else None) for k, p in (("a_min_um", 0.0), ("a_p01_um", 0.01), ("a_median_um", 0.5), ("a_max_um", 1.0))})
    out["n_log_bins"], out["radius_rules"], out["radius_reject"] = None, None, None
    if a:
        try:
            out["radius_rules"] = wb.compare_radius_rules([repr(x) for x in a], [repr(r) for r in lim])
            out["n_log_bins"] = out["radius_rules"]["log"]["n_bins"]
        except wb.WeakBoundaryError as exc:
            out["radius_reject"] = str(exc)                    # 등록 §5: 하나라도 걸리면 그 침대의 S3 = 기술 HOLD (F0-4 는 기록만)
    return out


#: MDR 입자 이력 — LAMMPS 재시작 파일을 읽으면 이 칸들이 버려진다 (`Unused restart file peratom fix info`).  재시작 파일 옆에 따로 적어 두고 되돌려 넣어야 같은 답이 난다.
MDR_COLUMNS = ("Ro", "Vcaps", "Vgeo", "Velas", "eps_bar", "dRnumerator", "dRdenominator", "Acon0", "Acon1", "Atot", "Atot_sum", "ddelta_bar", "psi", "history_setup_flag",
               "sigmaxx", "sigmayy", "sigmazz", "dRavg")


def atoms_data(title: str, atoms: Dict[int, Tuple[float, float, float]], R: float, rho: float, L: float, H: float) -> str:
    return (f"{title}\n\n{len(atoms)} atoms\n1 atom types\n\n0 {g17(L)} xlo xhi\n0 {g17(L)} ylo yhi\n{g17(-R)} {g17(H + R)} zlo zhi\n\nAtoms # sphere\n\n"
            + "".join(f"{i} 1 {g17(2.0 * R)} {g17(rho)} {g17(x % L)} {g17(y % L)} {g17(z)}\n" for i, (x, y, z) in sorted(atoms.items())))


def s0_pack(ctx: Context, folder: Path, d: dict, seed: int) -> Tuple[Dict[int, Tuple[float, float, float]], dict]:
    """S0: 무작위 자리에서 서로 밀어 내 겹침을 없앤다 (기하만 · 마찰 0 · 등록 물성과 무관한 용수철).  끝 = R₀ 로 잰 겹침이 쌍 · 판 모두 0."""
    num = ctx.num
    R0, L, H, N = num["R0_um"], num["L_um"], d["H0_um"], num["N"]
    R = R0 * (1.0 + ctx.choices["s0_grow"])
    k = 0.1 * num["E_GPa"] * GPA * R0
    m = num["rho"] * 4.0 / 3.0 * math.pi * R ** 3
    dt = 0.05 * math.sqrt(m / k)
    s = Session(ctx.cmd, folder, ctx.deadline, ctx.cap_gb)
    try:
        write_text(folder / "start.data", atoms_data(f"f0 S0 start seed {seed}", dict(enumerate(s0_positions(seed, N, L, H, R), 1)), R, num["rho"], L, H))
        law = f"hooke {g17(k)} {g17(0.5 * math.sqrt(m * k))} damping velocity tangential linear_nohistory 0.0 0.0"
        s.do(HEAD_MDR.format(b="p p f", cut=g17(5.0 * R0)) + f"read_data start.data\nneighbor {g17(0.5 * R0)} bin\nneigh_modify delay 0 every 1 check yes\npair_style granular\npair_coeff * * {law}\n"
             f"region rb plane 0 0 0 0 0 1 side in units box\nregion rt plane 0 0 {g17(H)} 0 0 -1 side in units box\n"
             f"fix wb all wall/gran/region granular {law} region rb\nfix wt all wall/gran/region granular {law} region rt\nfix in all nve/sphere\nfix vis all viscous {g17(0.05 * math.sqrt(m * k))}\n"
             f"timestep {g17(dt)}\nthermo_modify norm no lost error\nthermo 0\nrun 0 post no")
        s.do("compute pl all pair/local dist cutoff radius\ncompute near all reduce min c_pl inputs local\ncompute zlo all reduce min z\ncompute zhi all reduce max z\nthermo_style custom step c_near c_zlo c_zhi")
        for _ in range(400):
            s.do("run 250 post no")
            step, near, zlo, zhi = s.read(["step", "c_near", "c_zlo", "c_zhi"])
            if near >= 2.0 * R0 and zlo >= R0 and zhi <= H - R0:      # 닿는 쌍이 없으면 near 는 아주 큰 수다
                break
        else:
            raise TechnicalStop("S0 겹침이 사라지지 않았다")
        s.do("write_dump all custom packed.dump id x y z modify sort id format float %.17g")
    finally:
        s.close()
    f, = read_dump(folder / "packed.dump")
    atoms = {int(r[0]): (r[1] % L, r[2] % L, r[3]) for r in f.rows}
    if len(atoms) != N:
        raise TechnicalStop(f"S0 입자 수가 다르다: {len(atoms)} / {N}")
    t = OverlapTracker(L, L)
    t.add(0, {i: a + (R0,) for i, a in atoms.items()})
    if t.pairs or min(a[2] for a in atoms.values()) < R0 or max(a[2] for a in atoms.values()) > H - R0:
        raise TechnicalStop("S0 끝에 겹침이 남았다")
    phi0 = N * d["V0_um3"] / (L * L * H)
    if abs(phi0 - num["phi0"]) > num["phi0_tol"]:
        raise TechnicalStop(f"S0 충전율이 등록 범위 밖이다: {phi0}")
    return atoms, {"seed": seed, "steps": int(step), "phi0": phi0, "H0_um": H, "nearest_pair_um": near if near < 1e10 else None}


class LammpsBed:
    """S1–S2 를 도는 LAMMPS 한 프로세스.  판 높이는 이 객체가 정하고 LAMMPS 변수로 넘긴다."""

    def __init__(self, ctx: Context, folder: Path, d: dict, atoms: Dict[int, Tuple[float, float, float]]):
        num = ctx.num
        self.num, self.d, self.dt, self.L, self.H0, self.H = num, d, d["dt_us"], num["L_um"], d["H0_um"], d["H0_um"]
        self.A, self.folder = self.L ** 2, folder
        self.s = Session(ctx.cmd, folder, ctx.deadline, ctx.cap_gb)
        R0 = num["R0_um"]
        write_text(folder / "start.data", atoms_data("f0 S1 start", atoms, R0, num["rho"], self.L, self.H0))
        self.s.do(HEAD_MDR.format(b="p p f", cut=g17(4.0 * R0)) + f"read_data start.data\nneighbor {g17(0.5 * R0)} bin\nneigh_modify delay 0 every 1 check yes\n" + mdr_pair_line(num, d))
        self._finish_setup(f"timestep {g17(self.dt)}")
        self.state = self._look()

    def _finish_setup(self, first: str) -> None:
        wall = "granular " + mdr_model(self.num, self.d, self.num["mu_wall"])
        self.s.do(f"{first}\nvariable zt equal {g17(self.H - self.H0)}\nregion rb plane 0 0 0 0 0 1 side in units box\nregion rt plane 0 0 {g17(self.H0)} 0 0 -1 side in units box move NULL NULL v_zt\n"
                  f"fix wb all wall/gran/region {wall} region rb contacts\nfix wt all wall/gran/region {wall} region rt contacts\nfix in all nve/sphere\nthermo_modify norm no lost error\nthermo 0\nrun 0 post no")
        self.s.do("compute ft all reduce sum f_wt[4]\ncompute fb all reduce sum f_wb[4]\ncompute pv all pressure NULL virial\ncompute ke all ke\ncompute er all erotate/sphere\n"
                  "compute pl all pair/local dist force p13 cutoff radius\ncompute pp all property/local patom1 patom2 cutoff radius\n"
                  "thermo_style custom step c_ft c_fb c_pv[1] c_pv[2] c_pv[3] c_ke c_er vol\nrun 0 post no")

    def _look(self) -> BedState:
        step, ft, fb, xx, yy, zz, ke, er, vol = self.s.read(["step", "c_ft", "c_fb", "c_pv[1]", "c_pv[2]", "c_pv[3]", "c_ke", "c_er", "vol"])
        k = vol / (self.A * self.H) / MPA
        return BedState(int(step), self.H, -ft / self.A / MPA, fb / self.A / MPA, (xx * k, yy * k, zz * k), ke + er, er)

    def advance(self, v: float, n: int) -> BedState:
        z = self.H - self.H0
        self.s.do(f"variable zt equal {g17(z)}+{g17(v)}*(step-{self.state.step})*dt\nrun {n} post no")
        self.H += v * n * self.dt
        self.state = self._look()
        return self.state

    def atoms(self) -> Dict[int, Tuple[float, float, float, float]]:
        self.s.do("write_dump all custom now.dump id x y z radius modify sort id format float %.17g")
        f, = read_dump(self.folder / "now.dump")
        return {int(r[0]): (r[1], r[2], r[3], r[4]) for r in f.rows}

    def save(self, name: str) -> None:
        """재시작 파일 + 그것이 버리는 입자 이력."""
        self.s.do(f"write_restart {name}.restart\nwrite_dump all custom {name}.history id {' '.join('d_' + c for c in MDR_COLUMNS)} modify sort id format float %.17g")

    def freeze(self) -> List[Tuple[int, int, float, float, float]]:
        """S3 의 첫 일 (속도 · 각속도 0) 을 하고 그 순간의 접촉을 적는다 — 속도가 0 이라 힘에 감쇠가 없다."""
        self.s.do("velocity all set 0.0 0.0 0.0\nset group all omega 0.0 0.0 0.0\nrun 0 post no\n"
                  "write_dump all local contacts.dump c_pp[1] c_pp[2] c_pl[1] c_pl[2] c_pl[3] modify format float %.17g")
        f, = read_dump(self.folder / "contacts.dump")
        return [(int(min(r[0], r[1])), int(max(r[0], r[1])), r[2], r[3], r[4]) for r in f.rows]

    def close(self) -> None:
        self.s.close()


def resume_bed(ctx: Context, folder: Path, d: dict, saved: Path, H: float) -> LammpsBed:
    """저장한 상태에서 잇는다 — 재시작 파일을 읽은 뒤 버려진 입자 이력 열여덟 칸을 되돌려 넣는다.  실행기가 스스로 부르지 않는다 (재시도 0)."""
    bed = LammpsBed.__new__(LammpsBed)
    num = ctx.num
    bed.num, bed.d, bed.dt, bed.L, bed.H0, bed.H, bed.A, bed.folder = num, d, d["dt_us"], num["L_um"], d["H0_um"], H, num["L_um"] ** 2, folder
    bed.s = Session(ctx.cmd, folder, ctx.deadline, ctx.cap_gb)
    hist, = read_dump(Path(str(saved) + ".history"))
    rows = sorted(hist.rows)
    text = f"newton off\natom_modify map array\nread_restart {saved}.restart\nneighbor {g17(0.5 * num['R0_um'])} bin\nneigh_modify delay 0 every 1 check yes\ncomm_modify vel yes cutoff {g17(4.0 * num['R0_um'])}\n"
    for k, c in enumerate(MDR_COLUMNS, 1):
        write_text(folder / f"h_{c}.txt", f"{len(rows)}\n" + "".join(f"{int(r[0])} {g17(r[k])}\n" for r in rows))
        text += f"variable h_{c} atomfile h_{c}.txt\nset group all d_{c} v_h_{c}\n"
    bed.s.do(text)
    bed._finish_setup("")
    bed.state = bed._look()
    return bed


RECORD_COLUMNS = ("step", "phase", "H_um", "P_top_MPa", "P_bot_MPa", "p_vir_xx_MPa", "p_vir_yy_MPa", "p_vir_zz_MPa", "KE_fJ", "KE_rot_fJ", "v_plate_m_s", "W_top_fJ")


class RecordFile:
    """기록을 도는 동안 한 줄씩 남긴다 (끊겨도 거기까지는 남고 · 진행을 밖에서 볼 수 있다)."""

    def __init__(self, path: Path, columns: Sequence[str]):
        self.columns, self.f = columns, open(path, "w", encoding="utf-8", newline="\n")
        self.f.write("\t".join(columns) + "\n")

    def add(self, r: dict) -> None:
        self.f.write("\t".join(r[c] if isinstance(r[c], str) else g15(r[c]) for c in self.columns) + "\n")
        self.f.flush()

    def close(self) -> None:
        self.f.close()


def write_rows(path: Path, columns: Sequence[str], rows: Iterable[dict]) -> None:
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\t".join(columns) + "\n")
        for r in rows:
            f.write("\t".join(r[c] if isinstance(r[c], str) else g15(r[c]) for c in columns) + "\n")


def bed_slopes(press: Sequence[dict], unload: Sequence[dict], low: float) -> dict:
    """가압 · 제하 가지의 기울기 dP/dH [MPa/µm] — 최대 하중의 low 배까지 (기록만 · 통과 선 없음)."""
    top = max(press, key=lambda r: r["P_top_MPa"])
    P = top["P_top_MPa"]
    up = [(-r["H_um"], r["P_top_MPa"]) for r in press if r["step"] <= top["step"] and r["P_top_MPa"] >= low * P]
    dn = [(-r["H_um"], r["P_top_MPa"]) for r in unload if r["P_top_MPa"] >= low * P]
    return {"n_load": len(up), "n_unload": len(dn), "load_MPa_per_um": _slope(up) if len(up) >= 4 else None, "unload_MPa_per_um": _slope(dn) if len(dn) >= 4 else None}


def run_bed(ctx: Context, folder: Path, P: int, seed: int) -> dict:
    """침대 하나를 S0–S2 로 돌린다 → 판정이 읽을 값과 기록."""
    num, ch, t0 = ctx.num, ctx.choices, time.time()
    d = derive(num, P)
    every = num["record_every"]
    atoms, s0 = s0_pack(ctx, folder / "S0", d, seed)
    t1 = time.time()
    bed = LammpsBed(ctx, folder / "S1_S2", d, atoms)
    track = OverlapTracker(num["L_um"], num["L_um"])
    book = RecordFile(folder / "records.tsv", RECORD_COLUMNS)

    def look(st, row):
        book.add(row)
        track.add(st.step, bed.atoms())
    try:
        s1 = drive_press_hold(bed, float(P), d["v_S1"], num["hold_S1_steps"], num["band"], every, ch["ctl_every"], ch["ctl_Z_over_solid"] * d["Z_solid"], num["plate_clip"], ch["plate_slowdown"], d["cap_S1"], look)
        t2 = time.time()
        held = bed.atoms()
        H_hold = bed.H
        bed.save("hold_end")
        s2 = drive_unload(bed, num["v_S2"], num["sig_S2_MPa"], num["ke_ratio"], s1["W_comp_fJ"], num["settle_S2_steps"], every, None, look)
        t3 = time.time()
        bed.save("S2_end")
        contacts = bed.freeze()
        free = bed.atoms()
        H_free = bed.H
        last = bed.state
    finally:
        bed.close()
        book.close()
    radii = {i: a[3] for i, a in free.items()}
    write_rows(folder / "S2_end_atoms.tsv", ("id", "x_um", "y_um", "z_um", "R_um"),
               ({"id": str(i), "x_um": g17(a[0]), "y_um": g17(a[1]), "z_um": g17(a[2]), "R_um": g17(a[3])} for i, a in sorted(free.items())))
    write_rows(folder / "S2_end_contacts.tsv", ("i", "j", "dist_um", "F_n_nN", "area_um2"),
               ({"i": str(i), "j": str(j), "dist_um": g17(x), "F_n_nN": g17(F), "area_um2": g17(A)} for i, j, x, F, A in sorted(contacts)))
    first = next(r for r in s1["rows"] if r["phase"] == "hold")
    ch_mc = (ch["mc_points"], ch["mc_seed"])
    phi_hold, phi_free = (union_fraction(list(a.values()), num["L_um"], num["L_um"], H, *ch_mc) for a, H in ((held, H_hold), (free, H_free)))
    mass = num["N"] * d["V0_um3"] / num["L_um"] ** 2
    steps_mdr = s1["steps"] + s2["steps"]
    # 유한하지 않은 값 · 잃어버린 입자는 읽는 자리에서 기술 중지가 된다 → 여기까지 왔으면 0 이다
    out = {"item": "f03", "P_fab_MPa": P, "seed": seed, "n_nonfinite": 0, "reached": s1["reached"], "hold": s1["hold"], "unload_finished": s2["finished"], "S2_settled_steps": s2["settled_steps"],
           "overlap": {"path": "records", "max_side_over_R": track.worst["side_over_R"], "step": track.worst["step"], "pair": track.worst["pair"], "record_every": every, "plate_travel_per_record_um": d["v_S1"] * every * d["dt_us"]},
           "phi_after_unload": phi_free["phi"], "phi_under_load": phi_hold["phi"], "phi_detail": {"under_load": phi_hold, "after_unload": phi_free, "radius": "MDR 이 바꾼 반지름", "box": "L² × 판 사이 높이"},
           "phi_mass_under_load": mass / H_hold, "phi_mass_after_unload": mass / H_free,
           "H_hold_um": H_hold, "H_S2_um": H_free, "recovery_pct": 100.0 * (H_free / H_hold - 1.0), "residual_p_vir_xx_yy_MPa": list(last.p_vir_MPa[:2]), "P_top_S2_end_MPa": last.P_top_MPa,
           "I_fab": d["v_S1"] / first["H_um"] * 2.0 * num["R0_um"] * math.sqrt(num["rho"] * 1e3 / (float(P) * 1e6)), "W_comp_fJ": s1["W_comp_fJ"],
           "R_max_um": max(radii.values()), "R_min_um": min(radii.values()), "contacts_S2_end": contact_summary(contacts, radii),
           "slope_50": bed_slopes(s1["rows"], s2["rows"], num["slope_low"]), "slope_70": bed_slopes(s1["rows"], s2["rows"], num["slope_low_check"]),
           "S0": s0, "steps": {"S0": s0["steps"], "S1": s1["steps"], "S2": s2["steps"]},
           "seconds": {"S0": round(t1 - t0, 1), "S1": round(t2 - t1, 1), "S2": round(t3 - t2, 1)}, "particle_steps_per_s": num["N"] * steps_mdr / max(1e-9, t3 - t1), "peak_gb": bed.s.peak_gb}
    for p in ("S1_S2/session.out", "S1_S2/log.lammps", "S1_S2/session.in", "S0/log.lammps"):
        if (folder / p).exists():
            gzip_same(folder / p)
    for p in ("S1_S2/now.dump",):
        if (folder / p).exists():
            os.unlink(folder / p)
    return out


def item_f03(ctx: Context) -> dict:
    """400 MPa 침대 · 시드 1 (등록 L583)."""
    P = max(ctx.num["v_S1"])
    return run_bed(ctx, ctx.folder, P, seed_for(P, 1) if ctx.case == "registered" else DEMO_SEED)


def item_f04(ctx: Context) -> dict:
    """10 · 100 MPa 침대 (시드 1) 를 나란히 돌리고, 400 MPa 는 F0-3 의 같은 침대를 읽는다 (다시 돌리지 않는다)."""
    top = max(ctx.num["v_S1"])
    before = readings_of(ctx.folder.parent / "f03")
    if before.get("P_fab_MPa") != top or before.get("item") != "f03":
        raise Refuse("F0-3 의 읽은 값이 아니다")
    got: Dict[int, object] = {}

    def one(P):
        try:
            got[P] = run_bed(ctx, ctx.folder / f"P{P}", P, seed_for(P, 1) if ctx.case == "registered" else DEMO_SEED)
        except BaseException as exc:                           # 다른 침대의 기록을 잃지 않게 여기서 받는다
            got[P] = exc
    ts = [threading.Thread(target=one, args=(P,)) for P in sorted(ctx.num["v_S1"]) if P != top]
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    for P, r in got.items():
        if isinstance(r, BaseException):
            raise r if isinstance(r, (TechnicalStop, Refuse)) else TechnicalStop(f"{P} MPa 침대: {type(r).__name__}: {r}")
    return {"item": "f04", "beds": [got[P] for P in sorted(got)] + [before]}


# ───────────────────────── 10. 결합 만들기 (S3) · F0-5 넘김 · F0-6 dt · F0-7 S4 유지 ─────────────────────────

BPM_ATOM_COLUMNS = "id x y z c_q[1] c_q[2] c_q[3] c_q[4] vx vy vz omegax omegay omegaz"


def build_bonds(num: dict, atoms: Dict[int, Tuple[float, float, float, float]], contacts: Sequence[Tuple[int, int, float, float, float]], Lx: float, Ly: float, W: float, zero_area: str) -> dict:
    """제하 끝 접촉 → 결합 표 (등록 §4-3 · §5): 힘을 내는 쌍만 · 요청 반경 = √(면적/π) · 계수 반경 = 봉인 모듈의 로그 2 % 구간.

    zero_area = hold: 면적이 0 인 쌍이 하나라도 있으면 `ac_source_invalid` 로 멈춘다 (등록 그대로) · leave_unbonded: 결합하지 않고 수만 적는다 (결과 전 개정이 있을 때만).
    """
    active = sorted((i, j, A) for i, j, _, F, A in contacts if F > 0.0)
    n_zero = sum(1 for _, _, A in active if A <= 0.0)
    share = sum(F for *_, F, A in contacts if F > 0.0 and A <= 0.0) / max(sum(F for *_, F, _ in contacts if F > 0.0), 1e-300)
    if zero_area == "leave_unbonded":
        active = [x for x in active if x[2] > 0.0]
    a_req = [repr(math.sqrt(max(A, 0.0) / math.pi)) for _, _, A in active]
    lim = [repr(min(atoms[i][3], atoms[j][3])) for i, j, _ in active]
    try:
        bins = wb.log_radius_bins(a_req, lim, repr(num["bin_rel"]))
    except wb.WeakBoundaryError as exc:
        raise TechnicalStop(f"S3 기술 HOLD ({exc}) — 빼거나 끌어 옮기지 않는다 → 1저자")
    names = sorted(set(bins.a_used), key=float)
    types = [bond_type(num, a, W, num["zeta_damp"]) for a in names]
    bonds = []
    for k, ((i, j, _), req, used) in enumerate(zip(active, a_req, bins.a_used), 1):
        d = minimum_image(tuple(atoms[j][c] - atoms[i][c] for c in range(3)), Lx, Ly)
        t = names.index(used) + 1
        bonds.append(bond_row(k, i, j, t, types[t - 1], _norm(d), req))
    return {"bonds": bonds, "types": types, "T_b_min_us": min(t.T_b_us for t in types), "n_bins": bins.n_bins, "rel_err_max": float(bins.rel_err_max), "n_force_without_area": n_zero, "force_share_without_area": share,
            "n_touching_without_force": sum(1 for c in contacts if not c[3] > 0.0)}


def bonded_data(num: dict, atoms: Dict[int, Tuple[float, float, float, float]], b: dict, L: float, H: float) -> str:
    """bpm/sphere 자료 — 위치 · 반지름은 그대로, 밀도로 질량을 지킨다 (ρ = 1.64 (R₀/R)³ · 등록 L585)."""
    R0, rho, pad = num["R0_um"], num["rho"], 2.0 * num["R0_um"]
    most = max((sum(1 for x in b["bonds"] if i in (x["i"], x["j"])) for i in ({x["i"] for x in b["bonds"]} | {x["j"] for x in b["bonds"]})), default=1) if len(b["bonds"]) < 200 else 40
    return (f"f0 bonded bed\n\n{len(atoms)} atoms\n{len(b['bonds'])} bonds\n1 atom types\n{len(b['types'])} bond types\n{most} extra bond per atom\n{2 * most} extra special per atom\n\n"
            f"0 {g17(L)} xlo xhi\n0 {g17(L)} ylo yhi\n{g17(-pad)} {g17(H + pad)} zlo zhi\n\nAtoms # bpm/sphere\n\n"
            + "\n".join(f"{i} 1 1 {g17(2.0 * a[3])} {g17(rho * (R0 / a[3]) ** 3)} {g17(a[0])} {g17(a[1])} {g17(a[2])}" for i, a in sorted(atoms.items()))
            + "\n\nBonds\n\n" + "\n".join(f"{x['id']} {x['type']} {x['i']} {x['j']}" for x in b["bonds"]) + "\n")


def bonded_head(num: dict, atoms, b: dict, extra_style: str = "", breakable: str = "yes") -> str:
    """결합 침대의 덱 머리 — pair zero (결합만 하중) · 결합 법칙은 등록 §3-3 그대로."""
    top = 2.0 * max(a[3] for a in atoms.values())
    style = BPM_STYLE.replace("overlay/pair", extra_style + "overlay/pair").replace("break yes", "break " + breakable)
    return (HEAD_BPM.format(b="p p f", cut=g17(2.5 * top)) + "read_data bonded.data\nset group all quat 1 0 0 0\n" + f"pair_style zero {g17(1.2 * top)}\npair_coeff * *\n{style}\n"
            + "\n".join(t.line(k) for k, t in enumerate(b["types"], 1)) + f"\nneighbor {g17(0.4 * num['R0_um'])} bin\nneigh_modify delay 0 every 1 check yes\ncompute q all property/atom quatw quati quatj quatk\n"
            "compute bp all property/local batom1 batom2 btype\n")


def compressive(c_pvir: float, tension_positive: bool) -> float:
    """LAMMPS 비리얼 압력 → 압축이 양인 압력.  핀 판의 bpm/rotational 은 인장을 양으로 적는다 (F0-1 이 잰 부호를 넘겨받는다)."""
    return -c_pvir if tension_positive else c_pvir


def settle_words(records: Sequence[Tuple[int, str, str]], P_op: float, start: int) -> List[str]:
    """S4 정착 (ㄱ)–(ㄹ) — 봉인 모듈이 센다.  빈 목록 = 정착."""
    return wb.settle(records, repr(float(P_op)), start)[1]


def drive_s4(bed, P_ops: Sequence[float], v: float, hold_steps: int, band: float, every: int, ctl: int, Z: float, clip: float, slowdown: str, cap_steps: float, on_hold_end=None, on_record=None) -> dict:
    """구동압 유지 둘을 잇달아: 처음 대역에 든 기록부터 hold_steps 걸음 · 늘리지 않는다 (등록 §4-1 S4) · 상한은 두 유지를 합쳐 건다."""
    holds, rows, stage = [], [], bed.state.step
    for P in P_ops:
        begin = bed.state.step
        out = drive_press_hold(bed, P, v, hold_steps, band, every, ctl, Z, clip, slowdown, cap_steps - (begin - stage), on_record)
        h = out["hold"]
        for r in out["rows"]:
            r["phase"] = f"{r['phase']}_{P:g}"
        rows += out["rows"]
        recs = [(r["step"], repr(r["P_top_MPa"]), repr(r["p_vir_zz_MPa"])) for r in out["rows"]]
        missed = settle_words(recs, P, begin)
        win = [r for r in out["rows"] if r["step"] >= h["start_step"]]
        mean = lambda k, a, b: sum(x[k] for x in win[a:b]) / (b - a)  # noqa: E731
        spread = lambda k: math.sqrt(sum((x[k] - mean(k, 0, len(win))) ** 2 for x in win) / len(win))  # noqa: E731
        half = len(win) // 2
        holds.append(dict(h, P_op_MPa=P, interval_start_step=begin, steps_to_band=h["start_step"] - begin, missed=missed, W_fJ=out["W_comp_fJ"],
                          window={"P_plate_mean_MPa": mean("P_top_MPa", 0, len(win)), "P_plate_std_MPa": spread("P_top_MPa"), "p_vir_mean_MPa": mean("p_vir_zz_MPa", 0, len(win)),
                                  "p_vir_std_MPa": spread("p_vir_zz_MPa"),
                                  "P_plate_half_drift_rel": abs(mean("P_top_MPa", half, len(win)) - mean("P_top_MPa", 0, half + 1)) / mean("P_top_MPa", 0, len(win)),
                                  "p_vir_half_drift_rel": abs(mean("p_vir_zz_MPa", half, len(win)) - mean("p_vir_zz_MPa", 0, half + 1)) / abs(mean("p_vir_zz_MPa", 0, len(win)))}))
        if on_hold_end:
            on_hold_end(P)
    return {"holds": holds, "rows": rows}


def load_bed(folder: Path) -> Tuple[Dict[int, Tuple[float, float, float, float]], List[Tuple[int, int, float, float, float]]]:
    """저장한 S2 끝 상태 (자리 · 반지름 · 접촉) — 유효 숫자 17 자리라 비트까지 그대로 읽힌다."""
    def table(name):
        ls = (Path(folder) / name).read_text(encoding="utf-8").splitlines()
        return [ln.split("\t") for ln in ls[1:]]
    try:
        atoms = {int(r[0]): tuple(float(x) for x in r[1:5]) for r in table("S2_end_atoms.tsv")}
        contacts = [(int(r[0]), int(r[1]), float(r[2]), float(r[3]), float(r[4])) for r in table("S2_end_contacts.tsv")]
    except (OSError, ValueError, IndexError) as exc:
        raise Refuse(f"S2 끝 상태를 읽지 못했다: {exc}")
    return atoms, contacts


def bed_folders(ctx: Context) -> Dict[int, Tuple[Path, dict]]:
    """제작압마다 (S2 끝 상태의 폴더, 그 침대의 읽은 값) — 그 상태의 두 파일이 침대를 만든 항목의 지문과 같을 때만."""
    out, got = ctx.folder.parent, {}
    for b in readings_of(out / "f04")["beds"]:
        P = b["P_fab_MPa"]
        item, sub = (out / "f03", "") if P == max(ctx.num["v_S1"]) else (out / "f04", f"P{P}/")
        got[P] = (item / sub, b)
        ctx.extra.setdefault("S2_end_sha256", {})[str(P)] = verified(item, [sub + "S2_end_atoms.tsv", sub + "S2_end_contacts.tsv"])
    return got


def prepare(ctx: Context, P: int, where: Path, bed: dict, sub: Path) -> Tuple[dict, dict]:
    """S3 를 만들 재료: 자리 · 결합 표 · 자료 파일."""
    atoms, contacts = load_bed(where)
    L = ctx.num["L_um"]
    b = build_bonds(ctx.num, atoms, contacts, L, L, ctx.num["W_F07"], ctx.choices["zero_area_contact"])
    sub.mkdir(parents=True, exist_ok=True)
    write_text(sub / "bonded.data", bonded_data(ctx.num, atoms, b, L, bed["H_S2_um"]))
    table = sub / "bond_table.tsv"
    write_rows(table, ("id", "i", "j", "type", "r0_um", "a_req_um", "a_used_um"), ({k: (g17(x[k]) if k == "r0_um" else str(x[k])) for k in ("id", "i", "j", "type", "r0_um", "a_req_um", "a_used_um")} for x in b["bonds"]))
    first = ctx.folder.parent / "f05" / sub.name / table.name
    if ctx.item != "f05" and not (first.is_file() and first.read_bytes() == table.read_bytes()):
        raise TechnicalStop(f"{P} MPa: F0-5 가 만든 결합 표와 다르다 — 같은 침대와 같은 선택이어야 한다")
    return atoms, b


def item_f05(ctx: Context) -> dict:
    """MDR 침대 → bpm/sphere: LAMMPS 가 다시 내놓은 자리 · 반지름 · 쌍을 저장한 상태와 비트까지 견준다."""
    out = []
    for P, (where, bed) in sorted(bed_folders(ctx).items()):
        sub = ctx.folder / f"P{P}"
        atoms, b = prepare(ctx, P, where, bed, sub)
        deck = (bonded_head(ctx.num, atoms, b) + f"timestep {g17(b['T_b_min_us'] / ctx.num['dt_div'][0])}\ncompute pe all pe\ncompute fm all reduce max fx fy fz\nthermo_style custom step c_pe c_fm[1] c_fm[2] c_fm[3]\nrun 0 post no\n"
                "write_dump all custom back.dump id x y z radius mass modify sort id format float %.17g\nwrite_dump all local back_bonds.dump c_bp[1] c_bp[2] c_bp[3] modify format float %.17g\n"
                f"write_dump all custom S3.dump {BPM_ATOM_COLUMNS} modify sort id format float %.15g\n"
                'print "$(c_pe:%.17g) $(c_fm[1]:%.17g) $(c_fm[2]:%.17g) $(c_fm[3]:%.17g)" file zero.txt\n')
        run_deck(ctx.cmd, sub, "in.handover", deck, ctx.deadline)
        back, = read_dump(sub / "back.dump")
        t = back.by_id()
        lost = [i for i in atoms if i not in t]
        moved = sum(1 for i, a in atoms.items() if i in t and (t[i]["x"], t[i]["y"], t[i]["z"]) != a[:3])
        grown = sum(1 for i, a in atoms.items() if i in t and t[i]["radius"] != a[3])
        pairs, = read_dump(sub / "back_bonds.dump")
        got = sorted((int(min(r[0], r[1])), int(max(r[0], r[1])), int(r[2])) for r in pairs.rows)
        want = sorted((x["i"], x["j"], x["type"]) for x in b["bonds"])
        table = [ln.split("\t") for ln in (sub / "bond_table.tsv").read_text(encoding="utf-8").splitlines()[1:]]
        again = wb.log_radius_bins([r[5] for r in table], [repr(min(atoms[int(r[1])][3], atoms[int(r[2])][3])) for r in table], repr(ctx.num["bin_rel"]))
        texts = sum(1 for r, u in zip(table, again.a_used) if r[6] != u) + abs(len(table) - len(b["bonds"]))
        zero = [float(x) for x in (sub / "zero.txt").read_text(encoding="utf-8").split()]
        S3, = read_dump(sub / "S3.dump")
        write_text(sub / "S3_reference.txt", dump_text("S3 기준 덤프", S3, b["bonds"], {}))
        m0 = ctx.num["rho"] * 4.0 / 3.0 * math.pi * ctx.num["R0_um"] ** 3
        out.append({"P_fab_MPa": P, "n_atoms": len(atoms) - len(lost), "n_bonds": len(got), "n_position_bits_differ": moved + len(lost), "n_radius_bits_differ": grown + len(lost), "pairs_equal": got == want,
                    "n_a_text_differ": texts, "energy_at_creation_fJ": zero[0], "largest_force_at_creation_nN": max(map(abs, zero[1:])), "mass_rel_err_max": max(abs(r["mass"] / m0 - 1.0) for r in t.values()),
                    "n_bond_types": len(b["types"]), "n_bins": b["n_bins"], "T_b_min_ns": b["T_b_min_us"] * 1e3, "n_touching_without_force": b["n_touching_without_force"], "n_force_without_area": b["n_force_without_area"],
                    "force_share_without_area": b["force_share_without_area"]})
    return {"item": "f05", "beds": out}


def energy_trial(ctx: Context, sub: Path, atoms, b: dict, div: int) -> dict:
    """감쇠 0 · 하중 0 · 10⁴ 걸음의 전체 에너지 요동 (트랙 B 러너의 등록 r2 §3-6 점검과 같은 꼴 · 처음 속도 = 10⁵ K · 시드 12345).

    주 팔에는 아주 작은 결합이 있어 이 속도로도 끊긴다 — 끊김이 버린 에너지가 요동에 섞인다.  energy_check_break = no 면 끊기지 않게 두고 dt 만 본다."""
    quiet = dict(b, types=[t._replace(damp=(0.0, 0.0, 0.0, 0.0)) for t in b["types"]])
    dt, n = b["T_b_min_us"] / div, 10000
    deck = (bonded_head(ctx.num, atoms, quiet, breakable=ctx.choices["energy_check_break"]) + f"fix in all nve/bpm/sphere\ntimestep {g17(dt)}\nrun 0 post no\nvelocity all create 1.0e5 12345 dist gaussian\ncompute ke all ke\ncompute er all erotate/sphere\ncompute pe all pe\n"
            "variable et equal c_ke+c_er+c_pe\nthermo_style custom step c_ke c_er c_pe bonds\nfix out all print 100 \"$(step) $(c_ke:%.17g) $(c_er:%.17g) $(c_pe:%.17g) $(v_et:%.17g) $(bonds:%.0f)\" file energy.txt screen no "
            f"title \"step ke_fJ erot_fJ pe_fJ total_fJ bonds\"\nthermo 100\nrun {n}\n")
    folder = sub / f"div{div}"
    folder.mkdir(parents=True)
    shutil.copy(sub / "bonded.data", folder / "bonded.data")
    t0 = time.time()
    text = run_deck(ctx.cmd, folder, "in.energy", deck, ctx.deadline)
    took = time.time() - t0
    os.unlink(folder / "bonded.data")
    rows = [[float(x) for x in ln.split()] for ln in (folder / "energy.txt").read_text(encoding="utf-8").splitlines()[1:]]
    e = [r[4] for r in rows]
    if len(rows) < n // 100 or not all(map(math.isfinite, e)) or min(e) <= 0:
        raise TechnicalStop("에너지 기록이 모자라거나 유한하지 않다")
    m = re.search(r"([\d.]+) timesteps/s", text)
    return {"div": div, "dt_ps": dt * 1e6, "fluct": (max(e) - min(e)) / min(e), "n_bonds_broken": int(rows[0][5] - rows[-1][5]), "steps_per_s": float(m.group(1)) if m else n / took}


def item_f06(ctx: Context) -> dict:
    """결합망마다 dt 를 고르고 · 걸음/초 · 메모리 · 출력량을 적는다.  S5 · D2 · D3 의 걸음은 여기서 재지 않는다 (`not_measured`)."""
    out = []
    for P, (where, bed) in sorted(bed_folders(ctx).items()):
        sub = ctx.folder / f"P{P}"
        atoms, b = prepare(ctx, P, where, bed, sub)
        trials = []
        for div in ctx.num["dt_div"]:
            trials.append(energy_trial(ctx, sub, atoms, b, div))
            if trials[-1]["fluct"] <= ctx.num["energy_tol"]:
                break
        out.append({"P_fab_MPa": P, "trials": trials, "T_b_min_ns": b["T_b_min_us"] * 1e3, "n_bonds": len(b["bonds"]), "steps_measured": bed["steps"], "seconds_measured": bed["seconds"],
                    "particle_steps_per_s_mdr": bed["particle_steps_per_s"], "peak_gb_mdr": bed["peak_gb"], "output_bytes_bed": sum(p.stat().st_size for p in where.rglob("*") if p.is_file())})
    return {"item": "f06", "beds": out, "not_measured": ["S5 단계 걸음", "D2 의 S2 · D3 의 S3–S6 처리율", "ζ_damp = 0 보조 런"]}


class BondedBed:
    """S3 → S4 를 도는 결합 침대.  판에 닿아 있던 입자는 판과 함께 z 로 움직이고 (옆으로는 자유 · 마찰 없음), 판 힘 = 그 입자들이 결합에서 받은 z 힘의 합."""

    def __init__(self, ctx: Context, folder: Path, atoms, b: dict, H: float, dt: float, tension_positive: bool):
        num = ctx.num
        self.num, self.folder, self.H, self.dt, self.sign, self.b = num, folder, H, dt, tension_positive, b
        self.L = num["L_um"]
        self.A = self.L ** 2
        up = [i for i, a in atoms.items() if a[2] + a[3] >= H]
        down = [i for i, a in atoms.items() if a[2] - a[3] <= 0.0]
        if not up or not down:
            raise TechnicalStop("S3 에서 판에 닿은 입자가 없다")
        self.riders = (len(up), len(down))
        self.s = Session(ctx.cmd, folder, ctx.deadline, ctx.cap_gb)
        ids = lambda x: " ".join(map(str, sorted(x)))  # noqa: E731
        self.s.do(bonded_head(num, atoms, b, f"store/local brk {num['record_every']} time id1 id2 ") + f"group top id {ids(up)}\ngroup bot id {ids(down)}\nfix in all nve/bpm/sphere\nfix ft top setforce NULL NULL 0.0\nfix fb bot setforce NULL NULL 0.0\n"
                  f"timestep {g17(dt)}\nvelocity all set 0.0 0.0 0.0\nthermo_modify norm no lost error\nthermo 0\nrun 0 post no")
        self.s.do("compute pv all pressure NULL virial\ncompute ke all ke\ncompute er all erotate/sphere\ncompute pe all pe\nthermo_style custom step f_ft[3] f_fb[3] c_pv[1] c_pv[2] c_pv[3] c_pv[4] c_pv[5] c_pv[6] c_ke c_er c_pe vol bonds\n"
                  f"dump brk all local {num['record_every']} broken.dump f_brk[1] f_brk[2] f_brk[3]\nrun 0 post no")
        self.v = None
        self.state = self._look()

    def _look(self) -> BedState:
        step, ft, fb, xx, yy, zz, ke, er, vol = self.s.read(["step", "f_ft[3]", "f_fb[3]", "c_pv[1]", "c_pv[2]", "c_pv[3]", "c_ke", "c_er", "vol"])
        k = vol / (self.A * self.H) / MPA
        return BedState(int(step), self.H, ft / self.A / MPA, -fb / self.A / MPA, tuple(compressive(x, self.sign) * k for x in (xx, yy, zz)), ke + er, er)

    def advance(self, v: float, n: int) -> BedState:
        text = f"velocity top set NULL NULL {g17(v)}\n" if v != self.v else ""
        self.v = v
        self.s.do(text + f"run {n} post no")
        self.H += v * n * self.dt
        self.state = self._look()
        return self.state

    def hold_end(self, P: float, reference: Path) -> dict:
        """유지 끝 덤프 (등록 L204): 자리 · 자세 · 속도 · 상자 · 살아 있는 결합 · 침대 응력텐서 여섯 (인장 양 · MPa) · 기준 덤프의 지문."""
        name = f"hold_{P:g}"
        self.s.do(f"write_dump all custom {name}.dump {BPM_ATOM_COLUMNS} modify sort id format float %.15g\nwrite_dump all local {name}_bonds.dump c_bp[1] c_bp[2] c_bp[3] modify format float %.17g")
        pv = self.s.read([f"c_pv[{k}]" for k in range(1, 7)] + ["vol"])
        k = pv[6] / (self.A * self.H) / MPA
        stress = [-compressive(x, self.sign) * k for x in pv[:6]]
        f, = read_dump(self.folder / f"{name}.dump")
        alive, = read_dump(self.folder / f"{name}_bonds.dump")
        left = {(int(min(r[0], r[1])), int(max(r[0], r[1]))) for r in alive.rows}
        bonds = [x for x in self.b["bonds"] if (x["i"], x["j"]) in left]
        write_text(self.folder / f"{name}.txt", dump_text("유지 끝 덤프", f, bonds, {"P_op_MPa": g15(P), "S3_reference_sha256": sha256(reference), "stress_MPa_tension_positive_xx_yy_zz_xy_xz_yz": " ".join(map(g15, stress))}))
        return {"n_bonds_alive": len(bonds), "stress_MPa": stress}


def rebuild_all(num: dict, reference: Frame, now: Frame, bonds: Sequence[dict]) -> List[Tuple[float, float, float, float, float]]:
    """덤프 둘에서 결합마다 (F_n 인장 양 · F_s · τ_b · τ_t · B) — B = |F_n|/F_rc + F_s/F_sc + τ_b/τ_bc + τ_t/τ_tc (등록 §3-3)."""
    a, c = reference.by_id(), now.by_id()
    Lx, Ly = now.box[0][1] - now.box[0][0], now.box[1][1] - now.box[1][0]
    out = []
    for x in bonds:
        i, j = x["i"], x["j"]
        ri, rf = (minimum_image(tuple(t[j][k] - t[i][k] for k in "xyz"), Lx, Ly) for t in (a, c))
        q1, q2 = (tuple(c[k][f"c_q[{m}]"] for m in (1, 2, 3, 4)) for k in (i, j))
        Fn, Fs, tb, tt, _ = bond_components(ri, rf, q1, q2, x["k_r"], x["k_s"], x["k_t"], x["k_b"])
        out.append((Fn, Fs, tb, tt, abs(Fn) / x["F_rc"] + Fs / x["F_sc"] + tb / x["tau_bc"] + tt / x["tau_tc"]))
    return out


def item_f07(ctx: Context) -> dict:
    """결합 침대 S4 유지 기술 시험 (등록 L587) — 통과 선 없음."""
    if ctx.choices["s4_plate"] != "touching_ride":
        raise Refuse("S4 에서 판이 결합 침대를 미는 법이 정해지지 않았다")
    num, ch, out = ctx.num, ctx.choices, []
    sign = readings_of(ctx.folder.parent / "f01")["records"]["bond_virial_tension_positive"]
    divs = {}
    for b in readings_of(ctx.folder.parent / "f06")["beds"]:
        good = [t["div"] for t in b["trials"] if t["fluct"] <= num["energy_tol"]]
        if not good:
            raise TechnicalStop(f"{b['P_fab_MPa']} MPa 결합망: 에너지 점검을 넘은 dt 가 없다 — 그 망은 중지 (등록 L586)")
        divs[b["P_fab_MPa"]] = good[0]
    for P, (where, bed) in sorted(bed_folders(ctx).items()):
        sub = ctx.folder / f"P{P}"
        atoms, b = prepare(ctx, P, where, bed, sub)
        d = derive(num, P)
        dt = b["T_b_min_us"] / divs[P]
        run = BondedBed(ctx, sub, atoms, b, bed["H_S2_um"], dt, bool(sign))
        book = RecordFile(sub / "records.tsv", RECORD_COLUMNS)
        try:
            run.s.do(f"write_dump all custom S3.dump {BPM_ATOM_COLUMNS} modify sort id format float %.15g")
            S3, = read_dump(sub / "S3.dump")
            ref = sub / "S3_reference.txt"
            write_text(ref, dump_text("S3 기준 덤프", S3, b["bonds"], {}))
            ends: Dict[str, dict] = {}
            back_um = bed["H_S2_um"] - bed["H_hold_um"]
            cap = num["step_cap_factor"] * (max(back_um, 0.0) / (num["v_S4"] * dt) + len(num["P_op_MPa"]) * num["hold_S4_steps"])      # L212 (O3)
            got = drive_s4(run, num["P_op_MPa"], num["v_S4"], num["hold_S4_steps"], num["band"], num["record_every"], ch["ctl_every"], ch["s4_Z_over_solid"] * d["Z_solid"], num["plate_clip"], ch["plate_slowdown"], cap,
                           lambda p: ends.update({repr(float(p)): run.hold_end(p, ref)}), lambda st, row: book.add(row))
        finally:
            run.s.close()
            book.close()
        broken = [(int(r[0]), int(r[1]), int(r[2])) for f in read_dump(sub / "broken.dump") for r in f.rows]
        holds = {}
        for h in got["holds"]:
            key = repr(float(h["P_op_MPa"]))
            end, = read_dump(sub / f"hold_{h['P_op_MPa']:g}.dump")
            left = {(x["i"], x["j"]) for x in b["bonds"]} - {(min(i, j), max(i, j)) for t, i, j in broken if t <= h["end_step"]}
            alive = [x for x in b["bonds"] if (x["i"], x["j"]) in left]
            B = [x[4] for x in rebuild_all(num, S3, end, alive)]
            holds[key] = dict(h, **ends[key], n_broken_in_interval=sum(1 for t, _, _ in broken if h["interval_start_step"] < t <= h["end_step"]), n_broken_so_far=sum(1 for t, _, _ in broken if t <= h["end_step"]),
                              survivors_agree=ends[key]["n_bonds_alive"] == len(alive), B_max_at_end=max(B, default=0.0), n_B_half_at_end=sum(1 for x in B if x >= 0.5))
        out.append({"P_fab_MPa": P, "finished": True, "dt_ps": dt * 1e6, "n_bonds_S3": len(b["bonds"]), "riders_top_bottom": list(run.riders), "holds": holds, "peak_gb": run.s.peak_gb})
        for name in ("session.out", "log.lammps", "session.in", "broken.dump"):
            if (sub / name).exists():
                gzip_same(sub / name)
    return {"item": "f07", "beds": out}


# ───────────────────────── 11. 사람이 읽는 기록 줄 (판정 아님) ─────────────────────────

def _bed_notes(b: dict) -> List[str]:
    c, h = b["contacts_S2_end"], b["hold"]
    a = lambda k: "없음" if c[k] is None else f"{c[k]:.4f}"  # noqa: E731
    lin = (c["radius_rules"] or {}).get("linear80", {})
    return [f"{b['P_fab_MPa']} MPa (시드 {b['seed']}) · 유지 {h['P_min_MPa']:.4g}–{h['P_max_MPa']:.4g} MPa · 걸음 S0 {b['steps']['S0']} · S1 {b['steps']['S1']} · S2 {b['steps']['S2']} · {sum(b['seconds'].values()) / 60:.0f} 분 · {b['peak_gb']:.2f} GB",
            f"   φ (구들의 합집합) 누른 채 {b['phi_under_load']:.4f} · 뺀 뒤 {b['phi_after_unload']:.4f} ± {b['phi_detail']['after_unload']['standard_error']:.4f} · 높이 되돌아옴 {b['recovery_pct']:.2f} % · 남은 옆 응력 {b['residual_p_vir_xx_yy_MPa'][0]:.3g} · {b['residual_p_vir_xx_yy_MPa'][1]:.3g} MPa · I_fab {b['I_fab']:.2e}",
            f"   요청 반경 [µm] 최소 {a('a_min_um')} · p01 {a('a_p01_um')} · 중앙 {a('a_median_um')} · 최대 {a('a_max_um')} · 힘을 내는 쌍 {c['n_active']} / 닿은 쌍 {c['n_touching']} · 반지름 이상 {c['n_a_ge_R']} · 면적 0 {c['n_a_nonpositive']}"
            f" · 로그 구간 {c['n_log_bins']}" + (f" · 선형 80 {json.dumps(lin, ensure_ascii=False)}" if lin else "") + (f" · ⚠ S3 거부 사유 {c['radius_reject']}" if c["radius_reject"] else "")]


def notes(item: str, r: dict) -> List[str]:
    """등록이 '적는다' 고 한 값 (L581–L587).  통과 선이 없는 값이라 판정에는 들지 않는다."""
    if item == "f01":
        t = r.get("twosphere_T1_T8")
        return [f"실행본 {r['build']['version']} · T1–T8 " + (f"{t['n_pass']} / {t['n_cases']}" if t else "안 돌림")]
    if item == "f02":
        return [f"η_n {x['eta_pg_per_us']:.0f} pg/µs · δ_Y 한 쪽 {x['delta_Y_side_um']} µm (A.14 {x['delta_Y_A14_side_um']} · A.22 {x['delta_Y_A22_side_um']} → {x['delta_Y_closer_to']}) · 소산 {x['D_fJ']:.6g} / 한 일 {x['W_load_fJ']:.6g} fJ · 꼭대기 접촉 반지름 {x['a_c_at_peak_um']:.4f} µm"
                for x in r["runs"]]
    if item in ("f03", "f04"):
        return [ln for b in (r["beds"] if item == "f04" else [r]) for ln in _bed_notes(b)]
    if item == "f05":
        return [f"{b['P_fab_MPa']} MPa · 구 {b['n_atoms']} · 결합 {b['n_bonds']} (종류 {b['n_bond_types']}) · 힘 없이 닿은 쌍 {b['n_touching_without_force']} · 면적 0 이라 결합하지 않은 쌍 {b['n_force_without_area']} (힘의 {b['force_share_without_area']:.2%}) · 가장 짧은 주기 {b['T_b_min_ns']:.4g} ns" for b in r["beds"]]
    if item == "f06":
        return [f"{b['P_fab_MPa']} MPa · " + " · ".join(f"T_b,min/{t['div']}: 요동 {t['fluct']:.2e} · dt {t['dt_ps']:.3g} ps · {t['steps_per_s']:.0f} 걸음/초 · 끊김 {t['n_bonds_broken']}" for t in b["trials"])
                + f" · 잰 걸음 {b['steps_measured']} · MDR {b['particle_steps_per_s_mdr']:.3g} 입자·걸음/초 · 기록 {b['output_bytes_bed'] / 1e6:.1f} MB" for b in r["beds"]] + ["재지 않은 것: " + " · ".join(r["not_measured"])]
    return [f"{b['P_fab_MPa']} MPa · {p} MPa 유지: 대역까지 {h['steps_to_band']} 걸음 · 판 압력 평균 {h['window']['P_plate_mean_MPa']:.5g} ± {h['window']['P_plate_std_MPa']:.2g} · 반쪽 차 판 {h['window']['P_plate_half_drift_rel']:.1e} · 비리얼 {h['window']['p_vir_half_drift_rel']:.1e} · 끊김 {h['n_broken_in_interval']} · 남은 결합 {h['n_bonds_alive']}"
            for b in r["beds"] for p, h in b["holds"].items()]


# ───────────────────────── 명령줄 ─────────────────────────

ITEMS = {"f01": item_f01, "f02": item_f02, "f03": item_f03, "f04": item_f04, "f05": item_f05, "f06": item_f06, "f07": item_f07}


def run_item(ctx: Context) -> dict:
    """항목 하나를 돌리고 읽은 값 · 판정 · 영수증 · 지문을 남긴다."""
    state = "technical_stop"
    try:
        readings = ITEMS[ctx.item](ctx)
        write_json(ctx.folder / "readings.json", readings)
        verdict = judge_mod.judge(ctx.item, readings)
        verdict["notes"] = notes(ctx.item, readings) if verdict["criteria"] else []
    except TechnicalStop as exc:
        verdict = {"item": ctx.item, "state": judge_mod.STOP, "reason": str(exc), "criteria": [], "flags": [], "paths": {}}
    except Exception as exc:                                   # 판정 파일 없이 죽지 않는다.  자세한 줄은 화면 (기록 밖) 에만 — 개인 경로가 들어 있을 수 있다
        traceback.print_exc()
        why = str(exc) if isinstance(exc, Refuse) else type(exc).__name__
        verdict = {"item": ctx.item, "state": judge_mod.STOP, "reason": f"실행기가 멈췄다: {why} ({traceback.extract_tb(exc.__traceback__)[-1].name})", "criteria": [], "flags": [], "paths": {}}
    verdict["case"] = ctx.case
    state = verdict["state"]
    write_json(ctx.folder / "verdict.json", verdict)
    write_json(ctx.folder / "receipt.json", ctx.receipt(state))
    write_sums(ctx.folder)
    return verdict


def need_file(path: str, what: str) -> str:
    p = shutil.which(path) or path
    if not os.path.isfile(p):
        raise Refuse(f"{what} 이 없다: {path}")
    return p


def start_registered(a) -> int:
    """등록 런 하나 (F0-1 … ).  모자란 것이 있으면 폴더도 만들지 않는다."""
    go = read_go(a.go)
    need_python()
    for name, x in (("--cap-hours", a.cap_hours), ("--cap-gb", a.cap_gb)):
        if x is None or not math.isfinite(x) or x <= 0:
            raise Refuse(f"잠정 자원 상한이 있어야 한다: {name}")
    if not a.choices or not a.lmp or not a.out:
        raise Refuse("--choices · --lmp · --out 이 모두 있어야 한다")
    choices = load_choices(Path(a.choices), a.sets)
    faults = seal_faults(ROOT)
    if faults:
        raise Refuse("봉인이 그대로가 아니다: " + " / ".join(faults))
    num = registered_numbers()
    despite = [x for x in (a.despite or "").split(",") if x]
    require_before(Path(a.out), a.item, despite)
    need_file(a.lmp, "실행본")
    folder = new_folder(Path(a.out) / a.item)
    ctx = Context(a.item, "registered", num, choices, a.lmp, folder, a.cap_hours, a.cap_gb, a.mpi or "", go)
    ctx.extra.update(despite=despite, choices_set_on_start_line=a.sets)
    verdict = run_item(ctx)
    print("\n".join(judge_mod.lines(verdict) + (["  기록 (판정 아님):"] + ["    " + x for x in verdict["notes"]] if verdict.get("notes") else [])))
    return {judge_mod.MET: 0, judge_mod.NOT_MET: 1, judge_mod.NA: 1, judge_mod.STOP: 3}[verdict["state"]]


def show_plan() -> int:
    num = registered_numbers()
    print(f"등록 숫자 {len(REG)} 칸 (글 = {REG_DOC})")
    for k, r in REG.items():
        print(f"  L{r.line:<4} {k:<16} {r.value}")
    print("나오는 값 (제작압마다):")
    for P in sorted(num["v_S1"]):
        d = derive(num, P)
        print(f"  {P:>4} MPa · dt {d['dt_us'] * 1e6:.2f} ps · η_n {d['eta']:.0f} pg/µs · 고체 √(ρM) {d['Z_solid']:.0f} kPa/(m/s) · k_t {d['k_t']:.6g} nN/µm · H₀ {d['H0_um']:.2f} µm · S1 기대 걸음 {d['steps_S1']:.3g} (상한 {d['cap_S1']:.3g}) · 시드 1 = {seed_for(P, 1)}")
    raw = json.loads((ROOT / CHOICES_FILE).read_text(encoding="utf-8"))
    load_choices(ROOT / CHOICES_FILE)
    print(f"등록에 없는 선택 ({CHOICES_FILE} · {raw['status']}):")
    for k, v in raw["choices"].items():
        print(f"  {k} = {v['value']} {v['unit']} — {v['why']}")
    return 0


def show_status(out: Path) -> int:
    """항목마다 판정 · 도는 침대의 마지막 기록 한 줄."""
    for item in ORDER:
        d = out / item
        if not d.is_dir():
            print(f"  {item}  –  아직")
            continue
        try:
            v = json.loads((d / "verdict.json").read_text(encoding="utf-8"))
            print(f"  {item}  {judge_mod.WORDS[v['state']]}" + (f" — {v['reason']}" if v.get("reason") else "") + (f" · 표지 {' · '.join(v['flags'])}" if v.get("flags") else ""))
            continue
        except (OSError, ValueError, KeyError):
            print(f"  {item}  …  도는 중이거나 끊겼다 (판정 파일이 없다)")
        for p in sorted(d.rglob("records.tsv")):
            ls = p.read_text(encoding="utf-8").splitlines()
            if len(ls) > 1:
                r = dict(zip(ls[0].split("\t"), ls[-1].split("\t")))
                print(f"       {p.parent.relative_to(out)}: {r['phase']} · 걸음 {r['step']} · 높이 {float(r['H_um']):.4f} µm · 판 압력 {float(r['P_top_MPa']):.4g} MPa · 마지막 기록 {time.time() - p.stat().st_mtime:.0f} 초 전")
    return 0


def make_bundle(out: Path) -> int:
    """돌려받을 묶음 하나 (재시작 파일 제외) — 같은 내용이면 같은 바이트."""
    import tarfile
    dst = out.parent / (out.name + "_bundle.tar.gz")
    if dst.exists():
        raise Refuse(f"이미 있는 묶음이다: {dst.name}")

    def plain(t):
        t.uid = t.gid = t.mtime = 0
        t.uname = t.gname = ""
        return t
    with open(dst, "wb") as fo, gzip.GzipFile(filename="", mode="wb", fileobj=fo, compresslevel=6, mtime=0) as z, tarfile.open(fileobj=z, mode="w") as tar:
        for p in sorted(out.rglob("*")):
            if p.is_file() and p.suffix != ".restart":
                tar.add(p, arcname=f"{out.name}/{p.relative_to(out).as_posix()}", filter=plain)
    print(f"묶음 {dst.name} · {dst.stat().st_size / 1e6:.1f} MB · sha256 {sha256(dst)}")
    return 0


def show_check(a) -> int:
    need_python()
    bad = seal_faults(ROOT)
    print("봉인: " + ("그대로" if not bad else " / ".join(bad)))
    registered_numbers()
    load_choices(ROOT / CHOICES_FILE)
    doc = (ROOT / REG_DOC).read_text(encoding="utf-8").split("\n")
    off = [k for k, r in REG.items() if r.text not in doc[r.line - 1]]
    print(f"등록 숫자 {len(REG)} 칸: " + ("줄과 글자가 모두 맞다" if not off else f"어긋남 {off}"))
    m = machine_facts()
    print(f"기계: 코어 {m['cores']} · 메모리 {m['mem_total_gb']:g} GB (남은 {m['mem_available_gb']:g}) · {m['libc']} · 파이썬 {platform.python_version()}")
    if a.lmp:
        f = lammps_facts([need_file(a.lmp, "실행본")], Path.cwd())
        print(f"실행본: {f['version']} · 패키지 {len(f['packages'])} ({'GRANULAR · BPM 있음' if {'GRANULAR', 'BPM'} <= set(f['packages']) else 'GRANULAR 나 BPM 이 없다'}) · sha256 {f['sha256'][:12]}… · "
              + ("트랙 B 와 같은 파일" if f["is_pin_binary"] else "트랙 B 의 파일이 아니다 → F0-1 에서 T1–T8 을 돌린다") + ("" if f["is_pin_version"] else f" · ⚠ 핀 판 ({PIN_VERSION}) 이 아니다"))
        bad = bad or not {"GRANULAR", "BPM"} <= set(f["packages"])
    return 1 if bad or off else 0


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("item", choices=["plan", "check", "known", "status", "bundle"] + list(ORDER))
    ap.add_argument("--lmp", help="LAMMPS 실행본")
    ap.add_argument("--mpi", default="", help='두 프로세서 시험에만 쓰는 앞말 (예: "mpiexec -n") · 없으면 그 시험은 N/A')
    ap.add_argument("--out", help="결과 폴더 (항목마다 새 폴더를 만든다)")
    ap.add_argument("--choices", help="등록에 없는 선택 파일")
    ap.add_argument("--go", help='1저자의 말: "1저자 GO YYYY-MM-DD"')
    ap.add_argument("--set", action="append", default=[], dest="sets", metavar="칸=값", help="선택 파일과 다르게 정한 칸 (예: plate_slowdown=from_start) — 1저자의 결정 · 영수증에 남는다")
    ap.add_argument("--despite", default="", help="넘음이 아닌 앞 항목을 두고 가는 1저자의 결정 (예: f04 · 쉼표로 잇는다) — 영수증에 남는다")
    ap.add_argument("--cap-hours", type=float, help="잠정 자원 상한 (시간)")
    ap.add_argument("--cap-gb", type=float, help="잠정 자원 상한 (메모리 GB)")
    a = ap.parse_args(argv)
    try:
        if a.item == "plan":
            return show_plan()
        if a.item == "check":
            return show_check(a)
        if a.item in ("status", "bundle"):
            if not a.out or not Path(a.out).is_dir():
                raise Refuse("--out 폴더가 없다")
            return show_status(Path(a.out)) if a.item == "status" else make_bundle(Path(a.out))
        if a.item == "known":
            from req04_f0_known import main as known_main
            return known_main(a)
        return start_registered(a)
    except Refuse as exc:
        print(f"거부: {exc}", file=sys.stderr)
        return 2
    except TechnicalStop as exc:
        print(f"기술 중지: {exc}", file=sys.stderr)
        return 3


if __name__ == "__main__":
    sys.exit(main())
