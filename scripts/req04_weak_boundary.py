#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""W_ad 요청문 04 펠릿 등록 (v7.2) — 약한 입계 분포의 산술과 넘김 판정.  표준 라이브러리만 · 서버 · DEM 실행 없음.

    python3 scripts/req04_weak_boundary.py --selftest     # = scripts/test_req04_weak_boundary.py 전부

몫: 제작압마다 입계 면의 결합 정도 (약한 입계 분포) 를 누가 다시 세도 같은 값이 되게 하고, GO 인 런 × 구동압만 넘긴다.
    보이드 · 지지 손실 · 국부 응력 · 손상 길이는 내지 않는다.  강도 · 물성 숫자를 고르지 않는다 (받은 입력을 셀 뿐).

등록 문서 = docs/reviews/w_ad_req04_pellet_prereg_draft_v7_20261222.md (§5 · §6-3-6 · §7-3 · §7-4 · §7-5).
  수    정본 = 왕복이 되는 가장 짧은 십진 글자 하나 (0.050 → 0.05).  비교 · 합은 그 십진수의 정확한 분수로 한다.
  분위  넓이 가중 = 같은 값의 넓이를 합친 뒤 100 × 누적 ≥ k × 전체 (정수 비교).  수 기준 = v6 그대로 ⌈n k / 100⌉ 번째.
  반경  로그 간격 구간 · 상대 오차 상한 (2 %) 을 결합마다 정확히 확인 · 끌어 옮김 없음 · a_c 가 이상하면 사유를 모두 세어 거부.
  면    상태마다 생존 결합 ID ↔ 계수 반경 ↔ 임계 힘을 함께 둔다 — 한 면에 결합이 여럿이어도 하나로 줄이지 않는다.
        빠진 면 = 칸의 닫힘 (필요 검사) + 면적 도구가 따로 적어 둔 원목록의 면 수 · 지문과의 대조.
  판정  GO · HOLD · N/A 는 사람이 적지 않는다.  잰 값 (압력 기록 · 힘 시험 짝 · 결합 힘 · 면 · 결합 · 파단 사건 · 실행 설정) 에서 §7-4 의
        조건 전부를 세어, 넘김 계획의 칸 (36 런 × 2 유지) 마다 판정과 사유를 모두 적는다 (`decide`).
        결함은 런을 침대 점검에서 빼지 못한다 — 침대 전체에 거는 결함은 런마다 따로 세고, 있는데 견줄 수 없는 덤프는 '못 봄' 으로 침대에 건다.
        힘 성분은 한 런의 한 유지에서 생존 결합 전부에 있거나 하나도 없다 — 일부에만 있으면 상한 덤프다.  받은 걸음은 한 검사 (`_step`) 를 지나 파이썬 정수가 된 뒤에만 쓴다.
  넘김  파일은 그 판정이 GO 인 칸에서만 나온다 (`package`) — 칸마다 면 사본 · 표 · 결과 문장, 그리고 모든 칸의 판정 목록 하나.
        판정 목록에는 판정과 사유까지만 적는다 — 사유마다의 수와 낱낱의 이름은 안에 두는 목록에만 (넘기지 않는 칸의 값이 되살아나지 않게).
        생존 결합과 덤프에 대한 세 사유는 밖에 한 낱말 (`ONE_WORD`) 로 적는다.

트랙 B 러너 · 사상 두 파일은 다른 요청의 봉인 블록이 해시로 묶고 있어 바이트 하나 바꾸지 않는다 — 사상은 불러 쓰고,
러너의 선형 80 구간은 여기서 같은 식으로 다시 만들어 (`linear80_radius_bins`) 나란히 견주기만 한다.
"""
from __future__ import annotations

import functools
import hashlib
import itertools
import math
import re
import sys
from bisect import bisect_right
from collections import Counter
from collections.abc import Mapping
from decimal import ROUND_HALF_EVEN, Context, Decimal, DecimalException
from fractions import Fraction
from numbers import Integral, Rational, Real
from pathlib import Path
from typing import Dict, Iterable, List, NamedTuple, Optional, Sequence, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
from req03_trackb_bpm_mapping import map_bpm_bond  # noqa: E402  (읽기만)

NA = "N/A"
QUANTILES = (10, 50, 90)
STATES = ("S3", "hold_2p5", "hold_3p0")                       # 대조 칸 · 2.5 MPa 유지 끝 · 3.0 MPa 유지 끝
HOLDS = STATES[1:]
P_OP_MPA = {"S3": NA, "hold_2p5": "2.5", "hold_3p0": "3.0"}
ORIENT_BINS = ("all", "nz_ge_0.866", "nz_0.5_0.866", "nz_lt_0.5")
POPULATIONS = ("inner", "boundary")
ROWS = ("all_faces", "bonded_faces")
UB_CLASSES = ("pore_nbr", "geo_only", "broken")
ARMS = {"main": ("a_c", ("0.11", "0.28", "0.56")), "comp_fixed025": ("fixed_0.25", ("0.11",))}     # 넘기는 팔 → 반경 규칙 · W
INTERNAL_ARMS = ("D2", "D3", "aux_zeta0")                     # 내부 진단 · 장부 전용 — 넘기지 않는다
P_FAB_MPA = ("10", "100", "400")
SEEDS_PER_P = 3
N_PARTICLES = 2112                                             # §4-1 S0
A_BIN_RULE = "log_rel2pct"
AREA_BASIS = "GB_face_S3_Laguerre"
W_BASIS = "crystalline_GB_upper_bound_Xie2024"
BONDING_FRACTION_BASIS = "all_contacts_bonded_upper_bound"
UNIT_TOL = Fraction(1, 10 ** 12)                               # |n|² = 1 과 칸 닫힘의 허용 (O24)
LIMIT_STATEMENT = ("전 접촉 결합과 결정 입계 W 를 가정한 상한 쪽 시나리오다.  "
                   "냉간 성형체 실측 보정과 펠릿 강도의 엄밀한 상한은 확인하지 않았다.")


class WeakBoundaryError(ValueError):
    """거부 — `reason` = 사유 이름 · `counts` = 낱낱의 이름 → 수 (걸린 것을 하나로 줄이지 않는다)."""

    def __init__(self, reason: str, detail: str = "", counts: Optional[Dict[str, int]] = None) -> None:
        self.reason, self.counts = reason, dict(counts or {})
        more = " · ".join([detail] * bool(detail) + [f"{k}:{v}" for k, v in sorted(self.counts.items())])
        super().__init__(f"{reason}: {more}" if more else reason)


# ───────────────────────── 1. 정본 수치 ─────────────────────────
# ASCII 십진 글자만 (밑줄 · 공백 · 분수 꼴 · 다른 문자 숫자는 파이썬 판마다 받는 것이 달라 거부한다)
_DEC = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?\Z")
_NOT_FINITE = re.compile(r"[+-]?(?:nan|inf|infinity)\Z", re.IGNORECASE)


def canon(x) -> str:
    """정본 글자 — 값마다 하나 (0.050 → 0.05 · 3 → 3.0 · −0 → 0.0).  배정밀도로 왕복되지 않는 글자 (유효 숫자 18 자리 …) 는 거부."""
    if isinstance(x, float):
        f = float(x)
        if not math.isfinite(f):
            raise WeakBoundaryError("nonfinite", repr(f))
    elif isinstance(x, str):
        if _NOT_FINITE.match(x):
            raise WeakBoundaryError("nonfinite", x)
        if not _DEC.match(x):
            raise WeakBoundaryError("not_a_decimal_text", repr(x))
        try:
            d = Decimal(x)
        except DecimalException:
            raise WeakBoundaryError("out_of_range", repr(x)) from None
        f = float(d) if not d or -300 <= d.adjusted() <= 300 else math.inf
        if math.isfinite(f) and Decimal(repr(f)) != d:
            raise WeakBoundaryError("not_canonical", x)
    elif isinstance(x, bool):
        raise WeakBoundaryError("not_a_number", repr(x))
    elif isinstance(x, Integral):
        f = float(int(x))
        if int(f) != int(x):
            raise WeakBoundaryError("not_canonical", str(x))
    elif isinstance(x, Real) and not isinstance(x, Rational):
        return canon(float(x))
    else:
        raise WeakBoundaryError("not_a_number", repr(x))
    if f and not 1e-300 <= abs(f) < 1e301:
        raise WeakBoundaryError("out_of_range", str(x))
    return repr(f) if f else "0.0"


def exact(x) -> Fraction:
    """정본 글자가 적은 십진수 그대로의 분수 (이진 근사가 아니다)."""
    return x if isinstance(x, Fraction) else _exact(x if isinstance(x, str) else canon(x))


@functools.lru_cache(maxsize=1 << 18)
def _exact(text: str) -> Fraction:
    return Fraction(Decimal(canon(text)))


# ───────────────────────── 2. 분위 ─────────────────────────

class Quantile(NamedTuple):
    value: Optional[float]                                     # None = N/A
    exact: Optional[Fraction]
    flags: Tuple[str, ...]
    reason: str                                                # '' · no_face · zero_area


def _check_ks(ks: Iterable[int]) -> Tuple[int, ...]:
    ks = tuple(ks)
    if not ks or any(isinstance(k, bool) or not isinstance(k, int) or not 1 <= k <= 99 for k in ks):
        raise WeakBoundaryError("bad_quantile", repr(ks))
    return ks


def _on_common_grid(fr: Sequence[Fraction]) -> Tuple[List[int], int]:
    """분수들 → (공통 눈금의 정수, 눈금의 분모)."""
    den = 1
    for f in fr:
        den = den // math.gcd(den, f.denominator) * f.denominator
    return [f.numerator * (den // f.denominator) for f in fr], den


def _sum(fr: Iterable[Fraction]) -> Fraction:
    """정확한 합 (공통 눈금에서 정수로 더한다).  빈 합 = 0."""
    grid, den = _on_common_grid(list(fr))
    return Fraction(sum(grid), den)


def _value(x) -> float:
    """값 하나.  서로 다른 배정밀도 수는 정본 글자도 다르고 크기 차례도 같다 — 값끼리는 배정밀도로 견줘도 정확하다 (넓이의 합은 아니다).

    실수로 받든 글자로 받든 같은 범위 · 같은 0 이다 (−0.0 → 0.0 · 1e−305 = 거부).  첫 갈래는 `float(canon(x))` 와 같고 빠를 뿐이다.
    """
    return x + 0.0 if type(x) is float and (x == 0 or 1e-300 <= abs(x) < 1e301) else float(canon(x))


def area_quantiles(values, areas, ks: Iterable[int] = QUANTILES) -> Dict[int, Quantile]:
    """넓이 가중 분위: 같은 값의 넓이를 합친 묶음 x_1 < … < x_G 에서 100 × 누적 ≥ k × 전체가 처음 되는 x_g.

    보간 없음 · 면 순서와 무관 · 넓이 0 인 면은 묶음에 넣지 않는다.  qa_eq_min = 첫 묶음 · qa_eq_max = 끝 묶음.
    면 0 = N/A (no_face) · 넓이 합 0 = N/A (zero_area) — 이때 표지는 없다.  음수 · 비유한 = 거부.
    """
    ks = _check_ks(ks)
    X, A = [_value(v) for v in values], [exact(a) for a in areas]
    if len(X) != len(A):
        raise WeakBoundaryError("length_mismatch", f"{len(X)} != {len(A)}")
    if any(a < 0 for a in A):
        raise WeakBoundaryError("area_negative")
    if not any(A):
        return {k: Quantile(None, None, (), "zero_area" if A else "no_face") for k in ks}
    grid, _den = _on_common_grid(A)
    merged: Dict[float, int] = {}
    for x, a in zip(X, grid):
        if a:
            merged[x] = merged.get(x, 0) + a
    xs, total = sorted(merged), sum(grid)
    out, cum, g = {}, 0, -1
    for k in sorted(set(ks)):
        while 100 * cum < k * total:
            g += 1
            cum += merged[xs[g]]
        flags = (("qa_eq_min",) if g == 0 else ()) + (("qa_eq_max",) if g == len(xs) - 1 else ())
        out[k] = Quantile(xs[g], exact(xs[g]), flags, "")
    return out


def count_quantiles(values, ks: Iterable[int] = QUANTILES) -> Dict[int, Quantile]:
    """수 기준 분위 (v6 그대로): ⌈n k / 100⌉ 번째 값 · q_eq_min = 첫 자리 · q_eq_max = 끝 자리 · n = 0 이면 표지 없음."""
    ks = _check_ks(ks)
    xs = sorted(_value(v) for v in values)
    n, out = len(xs), {}
    for k in ks:
        if not n:
            out[k] = Quantile(None, None, (), "no_face")
            continue
        i = -(-n * k // 100)
        flags = (("q_eq_min",) if i == 1 else ()) + (("q_eq_max",) if i == n else ())
        out[k] = Quantile(xs[i - 1], exact(xs[i - 1]), flags, "")
    return out


# ───────────────────────── 3. 계수 반경 ─────────────────────────

class RadiusBins(NamedTuple):
    rule: str                                                  # log · linear80
    n_bins: int                                                # 나눈 구간 수
    n_types: int                                               # 실제로 쓰인 구간 = 결합 종류 (런 안 W 하나)
    a_req: Tuple[str, ...]                                     # 요청 반경 (정본 글자)
    a_used: Tuple[str, ...]                                    # 계수 반경 (bond_coeff 를 만든 값 · 정본 글자)
    rel_err_max: Fraction                                      # max |a_used − a_req| / a_req
    moved: Tuple[int, ...]                                     # 클램프가 끌어 옮긴 결합 (로그 규칙 = 늘 빈 칸)


def check_radii(a_req, R_lim) -> Tuple[List[str], List[Fraction], List[Fraction]]:
    """a_c 가 없음 · 수 아님 · 비유한 · 0 이하 · R 이상인 결합을 사유마다 세고, 하나라도 있으면 멈춘다 (빼거나 끌어 옮기지 않는다).

    R_lim = 결합마다 min(R_i, R_j) (MDR 이 키운 반지름) 의 목록 또는 한 값.
    """
    a_req = list(a_req)
    lims = list(R_lim) if isinstance(R_lim, (list, tuple)) else [R_lim] * len(a_req)
    if not a_req:
        raise WeakBoundaryError("ac_no_bond")
    if len(lims) != len(a_req):
        raise WeakBoundaryError("length_mismatch", "R_lim")
    texts, vals, R, bad = [], [], [exact(r) for r in lims], {}
    for a, r in zip(a_req, R):
        try:
            text = canon(a)
            v = exact(text)
            why = "ac_nonpositive" if v <= 0 else "ac_ge_R" if v >= r else ""
        except WeakBoundaryError as exc:
            text, v = "", Fraction(0)
            why = "ac_missing" if a is None else "ac_nonfinite" if exc.reason == "nonfinite" else "ac_not_a_number"
        if why:
            bad[why] = bad.get(why, 0) + 1
        texts.append(text)
        vals.append(v)
    if bad:
        raise WeakBoundaryError("ac_source_invalid", counts=bad)
    return texts, vals, R


def _rel_err_max(vals: Sequence[Fraction], used: Sequence[Fraction]) -> Fraction:
    return max(abs(u - a) / a for a, u in zip(vals, used))


def log_radius_bins(a_req, R_lim, rel_err="0.02") -> RadiusBins:
    """로그 간격 구간.  구간 수 = 모든 결합이 |a_used − a_req| ≤ rel_err × a_req 를 채우는 가장 작은 수.

    n 을 ⌊ln(a_max/a_min) / (2 ln(1 + rel_err))⌋ (1 보다 작으면 1) 에서 시작해, 하나라도 어긋나면 하나씩 늘린다 (끝값 = 그 침대의 실제 범위).
    구간 값 = 기하 가운데를 유효 숫자 12 자리로 · 경계 = 이웃 구간 값의 기하 평균 (a² ↔ u_k u_{k+1} 정확 비교 · 같으면 위 구간).
    ln · exp 는 decimal (바르게 반올림) 이라 기계 · 파이썬 판과 무관하다.  반경이 모두 같으면 구간 1 · 값 그대로.
    구간 값이 그 결합의 R 이상이 되면 `ac_source_invalid` (a_used_ge_R) — a_c 가 R 에 2 % 안으로 붙은 결합이다.
    """
    texts, vals, R = check_radii(a_req, R_lim)
    eps = exact(rel_err)
    if not 0 < eps < 1:
        raise WeakBoundaryError("bad_rel_err", str(rel_err))
    lo, hi = min(vals), max(vals)
    if lo == hi:
        return RadiusBins("log", 1, 1, tuple(texts), tuple(texts), Fraction(0), ())
    ctx, short = Context(prec=50, rounding=ROUND_HALF_EVEN), Context(prec=12, rounding=ROUND_HALF_EVEN)
    ln_lo = ctx.ln(Decimal(texts[vals.index(lo)]))
    span = ctx.subtract(ctx.ln(Decimal(texts[vals.index(hi)])), ln_lo)
    step = ctx.multiply(2, ctx.ln(ctx.add(1, Decimal(canon(rel_err)))))
    n = max(1, int(ctx.divide(span, step)))
    while True:
        centers = [short.plus(ctx.exp(ctx.add(ln_lo, ctx.divide(ctx.multiply(span, 2 * k + 1), 2 * n)))) for k in range(n)]
        u = [Fraction(c) for c in centers]
        edges2 = [u[k] * u[k + 1] for k in range(n - 1)]
        index = [bisect_right(edges2, a * a) for a in vals]
        used = [u[k] for k in index]
        if all(abs(x - a) <= eps * a for a, x in zip(vals, used)):
            break
        n += 1
    near = sum(1 for x, r in zip(used, R) if x >= r)
    if near:
        raise WeakBoundaryError("ac_source_invalid", counts={"a_used_ge_R": near})
    names = [canon(str(c)) for c in centers]
    return RadiusBins("log", n, len(set(index)), tuple(texts), tuple(names[k] for k in index), _rel_err_max(vals, used), ())


def linear80_radius_bins(a_req, n_a_bins: int = 80) -> RadiusBins:
    """트랙 B 러너의 선형 80 구간 그대로 (`_write_pellet_data_and_coeffs` L384–L396 · numpy linspace 와 같은 셈 차례).

    나란히 견주는 데만 쓴다 — 이 등록의 계수에는 쓰지 않는다 (a_lo = max(1e-3, 최소) · a_hi = min(0.495, 최대) 가 결합을 끌어 옮긴다).
    """
    texts = [canon(a) for a in a_req]
    a = [float(t) for t in texts]
    a_lo, a_hi = max(1e-3, min(a)), min(0.495, max(a))
    stop = a_hi + 1e-9
    if not a_lo < stop:
        raise WeakBoundaryError("linear80_degenerate")
    step = (stop - a_lo) / n_a_bins
    edges = [k * step + a_lo for k in range(n_a_bins)] + [stop]
    index = [min(max(bisect_right(edges, x) - 1, 0), n_a_bins - 1) for x in a]
    used = [0.5 * (edges[k] + edges[k + 1]) for k in index]
    vals = [exact(t) for t in texts]
    moved = tuple(i for i, x in enumerate(a) if x < a_lo or x > stop)
    return RadiusBins("linear80", n_a_bins, len(set(index)), tuple(texts), tuple(repr(u) for u in used),
                      _rel_err_max(vals, [exact(u) for u in used]), moved)


def compare_radius_rules(a_req, R_lim, rel_err="0.02") -> Dict[str, dict]:
    """두 규칙을 나란히: 가장 약한 (= 가장 작은 a_c) 결합의 φ · F_rc 가 몇 배가 되나 · 결합 종류 · 끌려 옮겨진 결합 수."""
    out = {}
    for b in (log_radius_bins(a_req, R_lim, rel_err), linear80_radius_bins(a_req)):
        vals = [exact(t) for t in b.a_req]
        i = vals.index(min(vals))
        ratio = float(exact(b.a_used[i]) / vals[i])
        out[b.rule] = {"n_bins": b.n_bins, "n_types": b.n_types, "rel_err_max": float(b.rel_err_max),
                       "weakest_a_req": b.a_req[i], "weakest_a_used": b.a_used[i],
                       "weakest_phi_ratio": ratio ** 2, "weakest_F_ratio": ratio ** 1.5, "n_moved": len(b.moved)}
    return out


def critical_force_nN(a_used, W_Jm2, R_um: float = 0.5, E_GPa: float = 22.06, nu: float = 0.356) -> str:
    """그 계수 반경의 F_rc 글자 (사상 L177–L180 · bond_coeff 가 쓰는 `%.12e` · LAMMPS micro 힘 단위 = nN)."""
    p = map_bpm_bond(E_GPa=E_GPa, nu=nu, R_um=float(R_um), a_um=float(a_used), W_Jm2=float(W_Jm2))
    return "%.12e" % p.f_rc_micro


# ───────────────────────── 4. 면 기록 ─────────────────────────

class Bond(NamedTuple):
    bond_id: int
    face_id: int
    a_req_um: str
    a_used_um: str
    F_rc_nN: str
    broken_in: str = ""                                        # '' = 3.0 유지 끝까지 생존 · 'hold_2p5' · 'hold_3p0' = 끊긴 구간


class Face(NamedTuple):
    face_id: int
    i: int
    j: int
    A_GB_um2: str
    n: Tuple[str, str, str]
    c: Tuple[str, str, str]
    population: str                                            # inner · boundary
    s3_class: str                                              # bonded · pore_nbr · geo_only (S3 때)


class FaceRecord(NamedTuple):
    face: Face
    bonds: Tuple[Bond, ...]                                    # 이 상태의 생존 결합 (ID 순)
    n_bond_S3: int
    face_class: str                                            # bonded · pore_nbr · geo_only · broken
    orient_bin: str
    area: Fraction
    key: Fraction                                              # Σ a_used² / A_GB  (φ_f = π × key)
    capacity: Fraction                                         # Σ F_rc / A_GB  [MPa]
    phi: float
    sigma: float
    G: float


class Run(NamedTuple):
    keys: Dict[str, str]                                       # RUN_KEYS
    faces: Tuple[Face, ...]
    bonds: Tuple[Bond, ...]


def orient_bin(nz) -> str:
    z = abs(exact(nz))
    return ORIENT_BINS[1] if z >= Fraction(866, 1000) else ORIENT_BINS[2] if z >= Fraction(1, 2) else ORIENT_BINS[3]


def alive(bond: Bond, state: str) -> bool:
    if state not in STATES or bond.broken_in not in ("",) + HOLDS:
        raise WeakBoundaryError("bad_state", f"{state!r} · {bond.broken_in!r}")
    return not bond.broken_in or STATES.index(bond.broken_in) > STATES.index(state)


def face_record(face: Face, bonds: Sequence[Bond], state: str, W_Jm2) -> FaceRecord:
    """면 하나 · 상태 하나.  φ_f = Σ π a_used² / A_GB · σ_face = Σ F_rc / A_GB · G_face = W φ_f (생존 결합 전부 · 자르지 않음)."""
    if any(b.face_id != face.face_id for b in bonds) or len({b.bond_id for b in bonds}) != len(bonds):
        raise WeakBoundaryError("bond_face_mismatch", str(face.face_id))
    if face.s3_class not in ("bonded", "pore_nbr", "geo_only") or (face.s3_class == "bonded") != bool(bonds):
        raise WeakBoundaryError("s3_class_mismatch", str(face.face_id))
    if face.population not in POPULATIONS:
        raise WeakBoundaryError("bad_population", str(face.face_id))
    A = exact(face.A_GB_um2)
    if A <= 0:
        raise WeakBoundaryError("area_nonpositive", str(face.face_id))
    live = tuple(sorted(b._replace(broken_in="") for b in bonds if alive(b, state)))       # 뒤 구간의 이력은 이 상태에 남기지 않는다
    key = _sum(exact(b.a_used_um) ** 2 for b in live) / A
    cap = _sum(exact(b.F_rc_nN) for b in live) / 1000 / A      # nN / µm² = kPa
    cls = "bonded" if live else "broken" if bonds else face.s3_class       # 마지막 생존 결합이 끊겼을 때만 broken
    return FaceRecord(face, live, len(bonds), cls, orient_bin(face.n[2]), A, key, cap,
                      math.pi * float(key), float(cap), math.pi * float(exact(W_Jm2) * key))


def face_records(run: Run, state: str) -> List[FaceRecord]:
    by_face: Dict[int, List[Bond]] = {}
    for b in run.bonds:
        by_face.setdefault(b.face_id, []).append(b)
    ids = [f.face_id for f in run.faces]
    if len(set(ids)) != len(ids) or len({b.bond_id for b in run.bonds}) != len(run.bonds) or set(by_face) - set(ids):
        raise WeakBoundaryError("bond_face_mismatch", "겹친 ID 또는 면 없는 결합")
    return [face_record(f, by_face.get(f.face_id, []), state, run.keys["W_Jm2"]) for f in sorted(run.faces)]


def break_counts(bonds: Iterable[Bond], state: str) -> Dict[str, int]:
    """두 짝을 섞지 않는다: 이번 구간 파단 / 구간 진입 생존 · S3 뒤 누적 파단 / S3 결합."""
    bonds = list(bonds)
    cum = sum(1 for b in bonds if not alive(b, state))
    now = sum(1 for b in bonds if b.broken_in == state)
    return {"n_break_S4_interval": now, "n_entry_alive": len(bonds) - (cum - now),
            "n_break_cum_since_S3": cum, "n_bond_S3": len(bonds)}


def open_cells(cells: Dict[int, bool], faces: Iterable[Tuple[int, int, str, Sequence[str]]], tol: Fraction = UNIT_TOL) -> List[int]:
    """닫히지 않는 칸 (= 면이 목록에서 빠졌다).  cells = {입자: 경계 칸인가} · faces = (i, j, A, n · i → j).

    칸 하나의 면을 다 더하면 Σ A n = 0 이다 (바깥쪽 법선).  경계 칸은 판에 닿은 면이 목록에 없으므로 x · y 성분만 본다.
    닫힘은 정본 십진수의 정확한 분수로 정한다: 성분마다 10¹² × |Σ A n| ≤ Σ A 면 닫힌 칸이다 (같으면 닫힘 · 합성 침대 셋 · 2,112 점 · 면 47,541 의 오차는 3 × 10⁻¹⁵ 이하).
    면이 하나도 없는 칸도 열린 칸이다.
    """
    part = {p: ([], [], [], []) for p in cells}
    for i, j, A, n in faces:
        a = exact(A)
        v = [a * exact(x) for x in n]
        for p, sign in ((i, 1), (j, -1)):
            for k in range(3):
                part[p][k].append(sign * v[k])
            part[p][3].append(a)
    out = []
    for p, sums in sorted(part.items()):
        total = _sum(sums[3])
        if not total or any(abs(_sum(sums[k])) > tol * total for k in range(2 if cells[p] else 3)):
            out.append(p)
    return out


# ───────────────────────── 5. 약한 입계 표 ─────────────────────────

RUN_KEYS = ("run_id", "arm", "P_fab_MPa", "seed", "W_Jm2", "a_b_rule", "a_bin_rule", "a_rel_err_max")
QUAL_COLUMNS = ("s4_settled", "s4_wcheck", "s4_wcheck_components", "force_source", "force_sign_test", "pressure_history",
                "omitted_repulsion_class", "n_excluded_source", "n_excluded_geom", "frac_excluded_geom_S3",
                "frac_excluded_geom_S4_increment", "exclusion_reasons")
DIST_COLUMNS = (("n_face", "A_face_um2", "n_face_bonded")
                + tuple(f"phi_p{k}" for k in QUANTILES) + tuple(f"phi_aw_p{k}" for k in QUANTILES)
                + ("phi_area_total", "phi_area_total_cap1", "n_face_phi_gt1", "n_face_multi_bond")
                + tuple(f"ub_{c}_{w}_frac" for c in UB_CLASSES for w in ("count", "area"))
                + tuple(f"sigma_face_p{k}_MPa" for k in QUANTILES) + tuple(f"sigma_face_aw_p{k}_MPa" for k in QUANTILES)
                + tuple(f"G_face_p{k}_Jm2" for k in QUANTILES) + tuple(f"G_face_aw_p{k}_Jm2" for k in QUANTILES)
                + ("q_flags", "qa_flags", "dist_na_reason"))
INSIDE_COLUMNS = ("n_break_S4_interval", "n_entry_alive")     # 안의 표에만 — 3.0 표에 두면 HOLD 인 2.5 칸의 파단 수가 드러난다
BREAK_COLUMNS = INSIDE_COLUMNS + ("n_break_cum_since_S3", "n_bond_S3")
CELL_COLUMNS = ("area_basis", "n_bed_GO", "labels")
LIMIT_COLUMNS = ("W_basis", "bonding_fraction_basis", "limit_statement")
TABLE_COLUMNS = (RUN_KEYS + ("state", "P_op_MPa", "orient_bin", "population", "rows") + DIST_COLUMNS + BREAK_COLUMNS
                 + QUAL_COLUMNS + CELL_COLUMNS + LIMIT_COLUMNS + ("handover", "na_reason", "face_list_ref"))
OUT_TABLE_COLUMNS = tuple(c for c in TABLE_COLUMNS if c not in INSIDE_COLUMNS)
LIMITS = dict(zip(LIMIT_COLUMNS, (W_BASIS, BONDING_FRACTION_BASIS, LIMIT_STATEMENT)))


def distribution_row(records: Sequence[FaceRecord], bin_: str, population: str, rows: str) -> Dict[str, str]:
    """표 한 줄의 분포 칸.  분모 = 그 줄의 면 (방위 구간 · 집단 안) — 전체 면이 아니다.

    all_faces = 결합 없는 면도 0 으로 남긴다 · bonded_faces = 결합 있는 면만 (ub 칸 = N/A · 면 0 이면 분포 칸만 N/A).
    분위는 사본에 적히는 세 값 (φ_f · σ_face · G_face) 의 글자로 센다 → 사본의 세 열과 A_GB 만으로 같은 분위가 나온다.
    """
    if bin_ not in ORIENT_BINS or population not in POPULATIONS or rows not in ROWS:
        raise WeakBoundaryError("bad_row_key", f"{bin_} · {population} · {rows}")
    sel = [r for r in records if r.face.population == population and bin_ in ("all", r.orient_bin)]
    use = sel if rows == "all_faces" else [r for r in sel if r.bonds]
    out = dict.fromkeys(DIST_COLUMNS, NA)
    A = _sum(r.area for r in use)
    out.update(n_face=str(len(use)), A_face_um2=canon(float(A)), n_face_bonded=str(sum(1 for r in sel if r.bonds)),
               n_face_phi_gt1=str(sum(1 for r in use if r.phi > 1.0)), n_face_multi_bond=str(sum(1 for r in use if len(r.bonds) > 1)),
               q_flags="", qa_flags="")
    why = []
    if use:
        areas, qf, qaf = [r.area for r in use], [], []
        for name, unit, vals in (("phi", "", [r.phi for r in use]), ("sigma_face", "_MPa", [r.sigma for r in use]),
                                 ("G_face", "_Jm2", [r.G for r in use])):
            for tag, qs, sink in (("", count_quantiles(vals), qf), ("_aw", area_quantiles(vals, areas), qaf)):
                for k in QUANTILES:
                    out[f"{name}{tag}_p{k}{unit}"] = canon(qs[k].value)
                    sink.extend(f"{name}{tag}_p{k}={f}" for f in qs[k].flags)
        out["q_flags"], out["qa_flags"] = ";".join(qf), ";".join(qaf)
        disks = [r.key * r.area for r in use]                  # Σ a_used² (면마다)
        whole = math.pi * float(_sum(disks) / A)
        cut = whole                                            # φ_f > 1 인 면이 없으면 자를 것도 없다 — 두 열은 글자까지 같다
        if any(r.phi > 1 for r in use):
            cut = min(whole, float(_sum(min(Fraction(math.pi * float(d)), a) for d, a in zip(disks, areas)) / A))              # 끝까지 정확한 분수 → 1 을 넘지 않는다
        out["phi_area_total"], out["phi_area_total_cap1"] = canon(whole), canon(cut)           # 절삭은 이 보조 열만 · φ_f 는 자르지 않는다
    else:
        why.append("no_bonded_face_in_bin" if sel else "no_face_in_bin")
    if rows == "bonded_faces":
        why.append("bonded_only_row")
    elif population == "boundary":
        why.append("boundary_row")
    elif use:
        for c in UB_CLASSES:
            ub = [r.area for r in use if r.face_class == c]
            out[f"ub_{c}_count_frac"] = canon(float(Fraction(len(ub), len(use))))
            out[f"ub_{c}_area_frac"] = canon(float(_sum(ub) / A))
    out["dist_na_reason"] = ";".join(why)
    return out


def table_rows(run: Run, state: str, recs: Optional[List[FaceRecord]] = None, qual: Optional[Dict[str, str]] = None,
               cell: Optional[Dict[str, str]] = None) -> List[Dict[str, str]]:
    """런 × 상태 하나의 표 (방위 4 × 집단 2 × 행 둘 = 16 줄 · 안의 열 전부).  S3 = 대조 칸 (report_only · S4 칸은 N/A)."""
    recs = face_records(run, state) if recs is None else recs
    where = {r.face.face_id: r for r in recs}
    more = dict(dict.fromkeys(QUAL_COLUMNS + ("n_bed_GO", "labels", "face_list_ref"), NA), area_basis=AREA_BASIS,
                handover="report_only", na_reason="", **LIMITS)
    more.update(qual or {})
    more.update(cell or {})
    out = []
    for bin_ in ORIENT_BINS:
        for pop in POPULATIONS:
            mine = [b for b in run.bonds if where[b.face_id].face.population == pop and bin_ in ("all", where[b.face_id].orient_bin)]
            brk = {k: str(v) for k, v in break_counts(mine, state).items()}
            if state == "S3":
                brk.update(dict.fromkeys(INSIDE_COLUMNS, NA))
            for rows in ROWS:
                row = {c: run.keys[c] for c in RUN_KEYS}
                row.update(state=state, P_op_MPa=P_OP_MPA[state], orient_bin=bin_, population=pop, rows=rows)
                row.update(distribution_row(recs, bin_, pop, rows))
                row.update(brk)
                row.update(more)
                out.append(row)
    return out


# ───────────────────────── 6. 잰 값 → 자격 (§7-4) ─────────────────────────
# 입력은 모두 잰 값이다.  GO · HOLD · pass 같은 판정 글자를 받는 칸은 없다.

COMPONENTS = ("Fn", "Fs", "taub", "taut")
FORCE_SOURCES = {"bond_local_force": ("Fn", "Fn_moving", "engpot0"), "dump_rebuild": COMPONENTS}       # 힘 출처 (둘 다 감쇠 뺀 탄성) → 있어야 하는 시험 짝
PRESSURE_HISTORY = ("MDR", "G-O 대리")
RHO_CLASSES = ("none", "qualified", "pure_bond_network")
RECORD_EVERY, HOLD_STEPS = 100, 10000                          # §4-1 S4 — 기록 101 = 0, 100, … 10,000 걸음
_SHA = re.compile(r"[0-9a-f]{64}\Z")


class Particle(NamedTuple):
    pid: int
    R_um: str                                                  # 그 침대에서 쓴 반지름 (MDR 이 키운 값)
    boundary: bool                                             # 위 · 아래 판에 닿는 칸 (면적 도구의 boundary_cell · numpy 의 참/거짓도 받는다)


class RawFace(NamedTuple):
    face_id: int
    i: int                                                     # i < j
    j: int
    A_GB_um2: str
    d_um: str                                                  # S3 의 두 중심 거리 (< R_i + R_j 인데 결합이 없으면 기하 겹침만인 쌍)
    n: Tuple[str, str, str]                                    # i → j 단위 법선
    c: Tuple[str, str, str]


class RawBond(NamedTuple):
    bond_id: int
    i: int
    j: int
    a_req_um: Optional[str]                                    # 요청 반경 (S2 끝 MDR 접촉)
    a_used_um: Optional[str]                                   # 실행한 bond_coeff 를 만든 값
    F_rc_nN: Optional[str]                                     # 실행한 bond_coeff 의 값


class Hold(NamedTuple):
    records: Sequence[Tuple[int, str, str]]                    # (걸음, P_plate, p_vir) [MPa · 압축 양] — 그 구간의 기록 전부 · 유지 끝까지
    dump_step: Optional[int]                                   # 유지 끝 덤프의 걸음
    dump_sha256: Optional[str]
    forces: Dict[int, Sequence[Optional[str]]]                 # 그 덤프의 결합마다 (F_n 인장 양 · F_s · τ_b · τ_t) · 성분은 생존 결합 전부에 있거나 하나도 없다 — 못 읽은 것 = None (일부만 None 이면 상한 덤프 · NaN 은 못 읽음이 아니라 비유한 값 · 줄을 빼면 '덤프에 없는 결합')
    rho_class: str                                             # ρ 등급 (§7-1)


class RunInput(NamedTuple):
    arm: str
    P_fab_MPa: str
    seed: str
    W_Jm2: str
    particles: Sequence[Particle]
    faces: Sequence[RawFace]                                   # S3 의 Laguerre 면 전부 (넓이 0 인 면도 그대로)
    bonds: Sequence[RawBond]                                   # S3 에서 만든 결합 전부 (면 없는 결합도 그대로)
    breaks: Sequence[Tuple[int, int]]                          # (결합 ID, 걸음) — store/local 파단 사건 전부
    S3_step: int
    S3_dump_sha256: Optional[str]
    holds: Dict[str, Hold]
    setup: Tuple[str, int, str]                                # (실행본 sha256, MPI 분할 수, dt)
    force_source: str
    pressure_history: str
    face_list: Optional[Tuple[int, str]] = None                # 면적 도구가 면을 만든 자리에서 따로 적은 (면 수, `face_list_sha256`) — 위 faces 에서 다시 센 값을 넣지 않는다


class Tests(NamedTuple):
    """F0 시험의 숫자 (통과 · 실패 글자가 아니다)."""
    force: Dict[str, Sequence[Tuple[str, str, str]]]           # 힘 출처 → (성분 · 알려진 값 · 읽은 값) 짝들 · 성분 = Fn … taut · engpot0 · Fn_moving
    laguerre: Tuple[str, str]                                  # 면적 도구의 다분산 단위 시험: 부피 닫힘 (상대) · 자름면 φ_GB,proj


# 사유 이름 · 종류 · 뜻 — §7-4 의 사유 표와 글자까지 같다 (시험이 대조한다)
REASONS = (
    ("run_missing", "N/A", "계획에 있는 런인데 입력이 없다"),
    ("not_in_plan", "N/A", "넘김 계획 (주 27 · 비교 9 런) 에 없는 팔 · 제작압 · 시드 · W 다"),
    ("internal_only", "N/A", "D2 · D3 · ζ_damp = 0 보조 런이다"),
    ("S4_not_settled", "N/A", "그 유지가 (ㄱ)–(ㄹ) 가운데 하나라도 못 채웠다 (G-S4-1)"),
    ("prior_hold_unsettled", "N/A", "같은 런의 2.5 MPa 유지가 미정착이다 (3.0 칸에만 · G-S4-1)"),
    ("force_source_unqualified", "N/A", "실제로 쓴 힘 출처의 시험 결과가 pass 가 아니다 (G-S4-2)"),
    ("no_S3_reference_dump", "N/A", "S3 기준 덤프가 없거나, 그 지문이 다른 덤프의 지문과 같다 (한 파일을 두 번 읽은 것으로 본다) (G-S4-2)"),
    ("no_hold_end_dump", "N/A", "유지 끝 걸음의 덤프가 없거나, 그 지문이 다른 덤프의 지문과 같다 (한 파일을 두 번 읽은 것으로 본다) (G-S4-2)"),
    ("area_source_invalid", "N/A", "면적 도구의 단위 시험을 못 넘었거나, 계수 반경이 없거나 §5 규칙의 값이 아니다 (G-S4-3)"),
    ("wcheck_normal_na", "N/A", "그 런이 든 W 짝에서 법선 F_n 을 견주지 못했다 (G-S4-4 ②)"),
    ("no_S3_bond", "N/A", "S3 결합 원목록이 비어 있다 (G-S4-6)"),
    ("ac_source_invalid", "HOLD", "요청 반경이 없음 · 수 아님 · 비유한 · 0 이하 · min(R_i · R_j) 이상이거나 구간 값이 min(R_i · R_j) 이상인 결합이 있다 (G-S4-3)"),
    ("coefficient_mismatch", "HOLD", "결합의 F_rc 가 그 W 와 §5 규칙의 계수 반경으로 다시 센 값과 다르다 (G-S4-3)"),
    ("face_list_open", "HOLD", "면 목록이 온전하지 않다 — 닫히지 않는 칸이 있거나, 면 수 · 지문이 따로 적은 원목록과 다르거나, 그 원목록 기록이 없다 (G-S4-3)"),
    ("wcheck_fail", "HOLD", "그 침대의 W 짝에서 어느 성분이든 차가 0.5 % 를 넘었다 (G-S4-4 ①)"),
    ("wcheck_tech_hold", "HOLD", "그 침대의 W 세 런이 실행본 · MPI 분할 · dt · 결합 목록 가운데 하나라도 다르거나, 비교 팔까지 네 런의 입자 표 · 면 목록이 하나라도 다르다 · 면 목록이 다른 침대와 같다 (한 침대를 두 이름으로 읽었다) · "
     "주 팔 런에 비유한 힘이 있거나, 덤프가 있는데 그 힘을 견줄 수 없거나 (읽히지 않음 · 한 성분이 생존 결합의 일부에만 있음 · 파단 사건과 어긋남 · 한 파일을 두 번 읽음), 입력이 둘 이상이다 · "
     "비교 팔은 자기 실행 설정이 안 적혔거나 실행본 · MPI 분할 · 결합 (번호 · i · j) 이 주 팔과 다르거나, 한 쌍에 결합이 둘인데 확인할 주 팔이 없다 (G-S4-4)"),
    ("exclusion_source", "HOLD", "유지 끝에 살아 있는 결합 가운데 덤프에 줄은 있는데 법선 힘을 못 읽은 것이 있다 (출처 사유 · G-S4-6)"),
    ("bond_missing_in_dump", "HOLD", "파단 사건으로는 살아 있는 결합의 줄이 유지 끝 덤프에 없다 (G-S4-6)"),
    ("survivor_mismatch", "HOLD", "파단 사건으로 센 생존 결합에 없는 결합이 유지 끝 덤프에 있다 (끊긴 결합의 줄이 값 없이 남은 것은 세지 않는다 · G-S4-6)"),
    ("survivor_dump_fault", "HOLD", "밖의 판정 목록에만 — 위 세 사유 (`exclusion_source` · `bond_missing_in_dump` · `survivor_mismatch`) 가운데 하나라도 있으면 이 한 낱말로 적는다 (어느 것인지 · 몇 가지인지는 안의 목록에만 · §7-5)"),
    ("duplicate_run", "HOLD", "같은 계획 칸의 입력이 둘 이상이다"),
    ("input_defect", "HOLD", "이 표에 없는 거부 — 입력이 등록한 꼴이 아니다 (낱낱의 이름은 안에 두는 판정 목록의 `reason_counts`)"),
)
_KIND = {name: kind for name, kind, _ in REASONS}
_RANK = {name: k for k, (name, _, _) in enumerate(REASONS)}
ONE_WORD = dict.fromkeys(("exclusion_source", "bond_missing_in_dump", "survivor_mismatch"), "survivor_dump_fault")                      # 안의 사유 → 밖의 낱말 (둘이 따로 나가면 서로 다른 생존 결합이 둘은 있었다는 말이 된다)


def settle(records: Sequence[Tuple[int, str, str]], P_op, start: Optional[int] = None) -> Tuple[Optional[int], List[str]]:
    """S4 정착 (§4-1) → (유지 끝 걸음, 못 채운 조건).  못 채운 조건이 비면 정착이다.

    s₀ = P_plate 가 처음 P_op ± 1 % 에 든 기록 걸음 · 창 = s₀ + 100 k (k = 0 … 100) · 앞 반쪽 k 0–50 · 뒤 반쪽 k 50–100.
    (ㄱ) 기록 101 이 다 있고 (더도 없고) 유한 · > 0 · (ㄴ) 창 평균 P_plate 가 ± 1 % 안 · (ㄷ) P_plate · p_vir 각각 반쪽 평균 차 ÷ 창 평균 < 10⁻³ ·
    (ㄹ) 끝 기록의 P_plate 가 ± 1 % 안.  대역에 든 적이 없으면 유지가 시작되지 않은 것이다 (no_band_entry).
    걸음이 아닌 걸음이 하나라도 있으면 거부한다 (`record_step` — 유지가 어디서 끝나는지 모른다).
    s₀ 앞의 기록에서 P_plate 를 못 읽어도 (ㄱ) 이다 — 거기서 이미 대역에 들었는지 알 수 없다 (p_vir 는 창 안에서만 본다).  앞줄이 빠진 것도 같다: start = 이 구간이 시작하는 걸음
    (앞 단계의 끝) 이면 첫 기록은 늦어도 start + 100 에 있어야 한다 — 더 늦으면 (ㄱ).  start = None 이면 앞줄은 보지 않는다 (`decide` 는 늘 넣는다).
    """
    low, high = exact(P_op) * Fraction(99, 100), exact(P_op) * Fraction(101, 100)
    rows = [(_step(step), _number(p)[0], _number(v)[0]) for step, p, v in records]             # 걸음은 여기서부터 파이썬 정수다 · 못 읽은 수 = None
    odd = sum(1 for r in rows if r[0] is None) + (start is not None and _step(start) is None)
    if odd:
        raise WeakBoundaryError("record_step", counts={"not_a_step": odd})
    start = _step(start)
    first = next((m for m, r in enumerate(rows) if r[1] is not None and low <= r[1] <= high), None)
    if first is None:
        return None, ["no_band_entry"]
    win, end = rows[first:], rows[first][0] + HOLD_STEPS
    if (len(win) != HOLD_STEPS // RECORD_EVERY + 1 or any(b[0] - a[0] != RECORD_EVERY for a, b in zip(rows, rows[1:]))
            or start is not None and rows[0][0] - start > RECORD_EVERY
            or any(r[1] is None for r in rows) or any(r[2] is None or r[1] <= 0 or r[2] <= 0 for r in win)):
        return end, ["(ㄱ)"]

    def mean(col: int, a: int, b: int) -> Fraction:
        return _sum(r[col] for r in win[a:b + 1]) / (b - a + 1)

    why = [] if low <= mean(1, 0, 100) <= high else ["(ㄴ)"]
    for col, name in ((1, "P_plate"), (2, "p_vir")):
        if abs(mean(col, 50, 100) - mean(col, 0, 50)) >= mean(col, 0, 100) / 1000:
            why.append(f"(ㄷ) {name}")
    if not low <= win[100][1] <= high:
        why.append("(ㄹ)")
    return end, why


def force_test(source: str, pairs: Sequence[Tuple[str, str, str]]) -> str:
    """`force_sign_test` = 실제로 쓴 힘 출처의 시험 결과 (§8-2 F0-1 · O5): pass · fail · na.

    알려진 값이 0 이 아닌 짝마다 부호가 같고 |읽은 값 − 알려진 값| ≤ 10⁻⁶ |알려진 값|.  법선은 인장 · 압축 짝이 둘 다 있어야 하고, 덤프 재구성은
    네 성분 모두, 직접 경로는 주기 경계를 건너는 결합의 0 걸음 engpot = 0 짝 (engpot0) 과 상대속도만 다른 짝 (Fn_moving · 감쇠가 섞이면 어긋난다) 이
    있어야 한다.  있어야 할 짝이 없으면 na (모르는 출처도 na).
    """
    seen, bad = set(), False
    for comp, known, read in pairs:
        try:
            k, r = exact(known), exact(read)
        except WeakBoundaryError:
            bad = True
            continue
        if comp == "engpot0":
            seen.add(comp)
            bad = bad or r != 0
        elif k:
            seen.add(comp)
            seen.add((comp, k > 0))
            bad = bad or abs(r - k) > abs(k) / 10 ** 6         # 부호가 다르면 차가 |k| 보다 커서 여기서 함께 걸린다
    need = set(FORCE_SOURCES.get(source, ("",))) | {("Fn", True), ("Fn", False)}
    return "fail" if bad else "pass" if need <= seen else "na"


def compare_pair(x: Dict[int, tuple], y: Dict[int, tuple], inner: Iterable[int]) -> Dict[str, str]:
    """파단 0 인 두 런의 유지 끝 힘 → 성분마다 pass · exceed · na.

    성분은 런마다 생존 결합 전부에 있거나 하나도 없다 (일부에만 있는 덤프는 `_end_state` 가 막아 여기까지 오지 않는다).  두 런 가운데 하나에라도 없는 성분은 견주지 않는다 = na.
    max |c(x) − c(y)| (안쪽 · 경계 낀 결합 모두) ≤ 0.5 % × D · D = 두 런의 안쪽 결합 |c| 의 최대 (등록값 그대로) · D = 0 이면 na.
    """
    out, inside = {}, set(inner)
    for k, comp in enumerate(COMPONENTS):
        both = {b: (x[b][k], y[b][k]) for b in x}
        if any(None in p for p in both.values()):
            out[comp] = "na"
            continue
        D = max((max(map(abs, p)) for b, p in both.items() if b in inside), default=0)
        out[comp] = "na" if not D else "exceed" if max(abs(p - q) for p, q in both.values()) * 200 > D else "pass"
    return out


def _failed_parts(pairs: Iterable[Dict[str, str]]) -> str:
    """실패일 때의 성분 칸: 넘은 성분과 견주지 못한 성분을 따로 (`exceed:Fn;na:Fs`)."""
    return ";".join(f"{word}:{c}" for word in ("exceed", "na") for c in COMPONENTS if any(p[c] == word for p in pairs))


def wcheck_status(pairs: Sequence[Dict[str, str]], has_partner_arm: bool = True) -> Tuple[str, str]:
    """런 하나 · 유지 하나의 W 점검 → (s4_wcheck, s4_wcheck_components).  pairs = **그 런이 든** 짝마다 {성분: pass · exceed · na}.

    짝이 없으면 통과가 아니다: 비교 팔 (W 하나) = wcheck_no_pair · 주 팔 = wcheck_na_breaks (그 런에 파단이 있거나 무파단 상대가 없다).
    차례 = 넘음 (fail) → 법선을 못 견줌 (wcheck_normal_na) → 통과 (four · normal_only).  `normal_only` 는 법선 통과가 전제다 — 실패에는 쓰지 않고,
    넘은 성분과 견주지 못한 성분을 따로 적는다.
    """
    if any(set(p) != set(COMPONENTS) or set(p.values()) - {"pass", "exceed", "na"} for p in pairs):
        raise WeakBoundaryError("bad_wcheck_input")
    if not pairs:
        return ("wcheck_na_breaks" if has_partner_arm else "wcheck_no_pair"), "na"
    na = {c for p in pairs for c in COMPONENTS if p[c] == "na"}
    part = "normal_na" if "Fn" in na else "normal_only" if na else "four"
    if any("exceed" in p.values() for p in pairs):
        return "fail", _failed_parts(pairs)
    return ("wcheck_normal_na" if part == "normal_na" else "pass"), part


def bond_list_sha256(bonds: Iterable[RawBond]) -> str:
    """같은 침대의 W 세 런은 이 값이 같아야 한다 (결합 ID · i · j · 요청 반경 · 계수 반경 — W · F_rc 는 넣지 않는다 · 순서와 글자 꼴 (0.05 · 0.050) 무관)."""
    lines = sorted((b.bond_id, "%d,%d,%d,%s,%s" % (b.bond_id, b.i, b.j, _text(b.a_req_um), _text(b.a_used_um))) for b in bonds)
    return hashlib.sha256("\n".join(x for _, x in lines).encode("utf-8")).hexdigest()


def face_list_sha256(faces: Iterable[RawFace]) -> str:
    """S3 면 원목록의 지문 (번호 · i · j · A_GB · d · n · c · 번호 차례 · 목록의 순서와 글자 꼴 무관).  면적 도구가 면을 만든 자리에서 이 함수로 적어 둔다."""
    rows = sorted((f.face_id, ",".join([str(f.face_id), str(f.i), str(f.j)] + [_text(x) for x in (f.A_GB_um2, f.d_um, *f.n, *f.c)])) for f in faces)
    return hashlib.sha256("\n".join(x for _, x in rows).encode("utf-8")).hexdigest()


def particle_table_sha256(particles: Iterable[Particle]) -> str:
    """침대의 입자 표 (번호 · 반지름 · 경계 칸) 의 지문 (번호 차례 · 목록의 순서와 글자 꼴 무관)."""
    rows = sorted((p.pid, f"{p.pid},{_text(p.R_um)},{int(bool(p.boundary))}") for p in particles)
    return hashlib.sha256("\n".join(x for _, x in rows).encode("utf-8")).hexdigest()


def _is_id(x) -> bool:
    """입자 · 면 · 결합의 번호 = 양의 정수 · 많아야 18 자리 (사본을 읽는 쪽과 같은 범위 · 참 · 거짓, 글자, 1.0 은 번호가 아니다)."""
    return isinstance(x, Integral) and not isinstance(x, bool) and 0 < x < 10 ** 18


def _is_step(x) -> bool:
    """걸음 = 0 이상의 정수 (NaN · inf · 5000.0 · 글자 · 참/거짓은 걸음이 아니다)."""
    return isinstance(x, Integral) and not isinstance(x, bool) and x >= 0


def _step(x) -> Optional[int]:
    """받은 걸음 하나 → 파이썬 정수 · 걸음이 아니면 None.  S3 · 파단 사건 · 압력 기록 · 유지 끝 덤프의 걸음은 모두 여기를 지난 뒤에만 더하고 빼고 견준다 (좁은 정수형은 더하면 넘친다: 16 비트로 57,700 + 10,000 = 2,164)."""
    return int(x) if _is_step(x) else None


def _is_flag(x) -> bool:
    """참 · 거짓 (numpy 의 것도)."""
    return isinstance(x, bool) or getattr(getattr(x, "dtype", None), "kind", "") == "b" and getattr(x, "ndim", 1) == 0


def _is_sha(x) -> bool:
    return isinstance(x, str) and bool(_SHA.match(x))


def _number(x) -> Tuple[Optional[Fraction], str]:
    """수 하나를 읽는다 → (값 · 못 읽었으면 None, '' · nonfinite · unreadable).  None = 못 읽었다고 적은 칸 ('' 로 돌린다).

    비유한 = nan · inf 와 배정밀도로 적을 수 없게 큰 수 (계산이 터진 것) · 나머지 (빈 글자 · 낱말 · 25 자리 …) 는 읽을 수 없는 글자다.
    """
    if x is None:
        return None, ""
    try:
        return exact(x), ""
    except WeakBoundaryError as exc:
        blown = exc.reason == "nonfinite" or exc.reason == "out_of_range" and abs(float(x)) > 1
        return None, "nonfinite" if blown else "unreadable"


def _force_row(row) -> List[Tuple[Optional[Fraction], str]]:
    """덤프의 결합 한 줄 → 칸마다 `_number`.  네 칸이 아니면 어느 칸이 빠졌는지 모른다 (견줄 수 없는 줄)."""
    if row is None:
        return [(None, "")] * 4
    try:
        return [_number(x) for x in (row if not isinstance(row, (str, bytes, Mapping)) else ())]
    except TypeError:
        return []


def _text(x) -> str:
    """정본 글자 · 수로 읽지 못하면 있는 그대로 (둘을 견줄 때만 쓴다)."""
    try:
        return canon(x)
    except WeakBoundaryError:
        return repr(x)


def _same(x, text: str) -> bool:
    try:
        return exact(x) == exact(text)
    except WeakBoundaryError:
        return False


def _positive(x) -> bool:
    try:
        return exact(x) > 0
    except WeakBoundaryError:
        return False


class Checked:
    """런 하나를 잰 결과.  `why[유지][사유][낱낱] = 수` — 사유는 더하기만 한다 (하나로 줄이거나 지우지 않는다)."""

    def __init__(self, ri: RunInput) -> None:
        self.ri = ri
        self.why: Dict[str, Dict[str, Dict[str, int]]] = {s: {} for s in HOLDS}
        self.qual = {s: dict.fromkeys(QUAL_COLUMNS, NA) for s in HOLDS}
        self.end: Dict[str, Optional[int]] = dict.fromkeys(HOLDS)                          # 유지 끝 걸음
        self.cells: Dict[int, bool] = {}                       # 입자 → 경계 칸인가
        self.R: Dict[int, Fraction] = {}
        self.faces: Optional[Dict[Tuple[int, int], Optional[Face]]] = None                 # (i, j) → 면 (None = 넓이 0) · 못 읽은 면이 있으면 전체가 None
        self.digest: Optional[str] = None                      # bond_list_sha256
        self.table: Optional[str] = None                       # particle_table_sha256 (None = 읽히지 않는 줄이 있다)
        self.face_mark: Optional[Tuple[int, str]] = None       # 받은 면 목록에서 다시 센 (면 수, 지문)
        self.original: Optional[Tuple[int, str]] = None        # 면적 도구가 따로 적은 (면 수, 지문)
        self.paired = False                                    # 결합 목록의 번호와 쌍이 모두 제대로다 (아니면 어느 결합이 안쪽인지 몰라 힘을 견줄 수 없다)
        self.twins: List[Tuple[tuple, List[int]]] = []         # 같은 쌍에 요청 반경까지 같은 결합들 = ((i, j), 번호 묶음) (비교 팔 — 겹친 것인지는 주 팔의 반경으로 본다)
        self.n_bonds: Tuple[str, str] = (NA, NA)               # S3 결합 원목록의 길이 · 그 가운데 (넓이 > 0 인) 면이 있는 결합 수
        self.broken: Dict[int, str] = {}                       # S3 결합 전부 → 끊긴 구간 ('' = 3.0 유지 끝까지 생존)
        self.geo: Dict[int, List[str]] = {}                    # S3 결합 전부 → 기하 사유
        self.run: Optional[Run] = None                         # 표 · 사본을 만드는 면 · 결합 (다 읽혔을 때만)
        self.rows: Dict[str, Dict[int, list]] = {}             # 유지 → 받은 힘 표의 줄 전부 (`_force_row`)
        self.forces: Dict[str, Dict[int, tuple]] = {}          # 유지 → 생존 결합마다 힘 네 성분 (없는 성분 = 모든 결합에서 None)
        self.unseen = set(HOLDS)                               # 아직 견줄 수 있게 읽지 못한 유지.  글이 빼는 것 (유지 끝 덤프 없음 · 결합 없음 · 자격 없는 힘 출처의 빈 힘) 이면 지운다 — 남으면 '있는데 못 봄'
        self.bed: Dict[str, int] = {}                          # 이 런의 입력이 말하는 침대 전체의 결함 (주 팔일 때 `_check_bed` 가 침대에 건다)

    def add(self, reason: str, detail: str = "", n: int = 1, states: Sequence[str] = HOLDS) -> None:
        for s in states:
            box = self.why[s].setdefault(reason, {})
            box[detail] = box.get(detail, 0) + n

    def defect(self, name: str, n: int = 1) -> None:
        """`input_defect` 는 런의 결함이다 — 어느 유지에서 나왔든 두 칸에 다 건다 (§7-4)."""
        self.add("input_defect", name, n)

    def bed_fault(self, name: str, n: int = 1) -> None:
        self.bed[name] = self.bed.get(name, 0) + n

    def word(self, column: str, value: str, known: Iterable[str], states: Sequence[str] = HOLDS) -> None:
        """정해 둔 낱말만 표에 적는다."""
        ok = value in known
        for s in states:
            self.qual[s][column] = value if ok else "unknown"
        if not ok:
            self.defect(f"unknown_{column}")

    def dead(self, state: str) -> List[int]:
        """S3 뒤 그 유지 끝까지 끊긴 결합."""
        return [b for b, where in self.broken.items() if where and STATES.index(where) <= STATES.index(state)]


def check_run(ri: RunInput, tests: Tests, n_particles: int = N_PARTICLES) -> Checked:
    """런 하나의 G-S4-1 · 2 · 3 · 6 (W 점검은 침대에서 · `_check_bed`).  걸음마다 따로 재서, 하나가 걸려도 나머지 사유를 마저 센다 (읽다가 끊긴 걸음의 뒤쪽 사유는 못 센다)."""
    c = Checked(ri)
    for step in (_sources, _forces, _settling, _particles, _faces, _bonds, _end_state):
        try:
            step(c, tests, n_particles)
        except WeakBoundaryError as exc:
            c.defect(exc.reason, sum(exc.counts.values()) or 1)
        except (ArithmeticError, AttributeError, IndexError, KeyError, TypeError, ValueError) as exc:
            c.defect(type(exc).__name__)
    return c


def _sources(c: Checked, tests: Tests, _n: int) -> None:
    ri = c.ri
    word = force_test(ri.force_source, tests.force.get(ri.force_source, ()))
    c.word("force_source", ri.force_source, FORCE_SOURCES)
    c.word("pressure_history", ri.pressure_history, PRESSURE_HISTORY)
    for s in HOLDS:
        c.qual[s]["force_sign_test"] = word
    if word != "pass":
        c.add("force_source_unqualified", word)
    if not _is_step(ri.S3_step):
        c.defect("S3_step")
    if not _is_sha(ri.S3_dump_sha256):
        c.add("no_S3_reference_dump")
    closure, proj = tests.laguerre
    if not 0 <= exact(closure) <= Fraction(1, 10 ** 12) or abs(exact(proj) - 1) * 20000 >= 1:                # 1.0000 = 넷째 자리까지
        c.add("area_source_invalid", "laguerre_unit_test")


def _forces(c: Checked, _tests: Tests, _n: int) -> None:
    """받은 힘 글자 전부 (견줄 수 있는 덤프인지는 아직 따지지 않는다).  꼴이 아닌 줄 · 글자는 그 런의, 비유한 값은 침대 전체의 결함이다 — 덤프가 다른 까닭으로 못 쓰이게 되어도 센다."""
    for s in HOLDS:
        h = c.ri.holds.get(s)
        if h is None or h.forces is None:                      # 힘 표가 없다: 그 유지 끝 덤프도 없으면 그것이 까닭이고 (`no_hold_end_dump`), 덤프가 있으면 `_end_state` 가 적는다
            continue
        if not isinstance(h.forces, Mapping):
            c.defect("forces_not_a_table")
            continue
        c.rows[s] = {b: _force_row(row) for b, row in h.forces.items()}
        torn = sum(1 for row in c.rows[s].values() if len(row) != 4)
        if torn:
            c.defect("force_row", torn)
        kinds = Counter(kind for row in c.rows[s].values() for _x, kind in row)
        if kinds["nonfinite"]:
            c.defect("nonfinite_force", kinds["nonfinite"])
            c.bed_fault("nonfinite_force", kinds["nonfinite"])
        if kinds["unreadable"]:                                # 읽을 수 없는 글자 = 그 런의 결함 · 그 값은 없는 것으로 친다 (일부 결합에만 남은 성분은 `_end_state` 가 상한 덤프로 본다)
            c.defect("force_not_a_number", kinds["unreadable"])


def _settling(c: Checked, _tests: Tests, _n: int) -> None:
    start = _step(c.ri.S3_step)
    prior, before = False, start
    for s in HOLDS:
        h = c.ri.holds.get(s) or Hold((), None, None, {}, RHO_CLASSES[0])
        c.end[s], why = settle(h.records, P_OP_MPA[s], start)
        for w in why:
            c.add("S4_not_settled", w, states=(s,))
        if prior:                                              # 2.5 가 미정착이면 3.0 도 (미정착에만 연쇄)
            c.add("prior_hold_unsettled", states=(s,))
        c.qual[s]["s4_settled"] = "prior_hold_unsettled" if prior else "S4_not_settled" if why else "yes"
        c.word("omitted_repulsion_class", h.rho_class, RHO_CLASSES, (s,))
        prior = bool(why)
        at = _step(h.dump_step)
        odd = at is None and h.dump_step is not None
        if odd:                                                # 덤프의 걸음이 걸음이 아니다 — 유지 끝의 덤프인지 모른다 (`unseen` 에 남는다)
            c.defect("dump_step")
        if c.end[s] is None or not _is_sha(h.dump_sha256) or not odd and at != c.end[s]:
            c.add("no_hold_end_dump", states=(s,))
            c.unseen.discard(s)                                # 유지 끝 걸음의 덤프가 없다 — 견줄 것이 없다
        if h.records:
            if before is not None and _step(h.records[0][0]) < before:                                       # 앞 단계가 끝나기 전의 기록이 섞였다 (같은 걸음 = 앞 단계의 끝 상태라 괜찮다)
                c.defect("record_order")
            before = _step(h.records[-1][0])
        start = c.end[s]                                       # 다음 구간은 이 유지의 끝 (s₀ + 10,000) 에서 시작한다 · 모르면 앞줄을 볼 수 없다 (그 칸은 이미 prior_hold_unsettled)


def _particles(c: Checked, _tests: Tests, n_particles: int) -> None:
    for p in c.ri.particles:
        if not _is_id(p.pid) or p.pid in c.cells or not _is_flag(p.boundary) or not _positive(p.R_um):
            c.defect("particle")
        else:
            c.cells[p.pid], c.R[p.pid] = bool(p.boundary), exact(p.R_um)
    if len(c.ri.particles) != n_particles:
        c.defect("particle_count")
    if len(c.cells) == len(c.ri.particles):
        c.table = particle_table_sha256(c.ri.particles)


def _faces(c: Checked, _tests: Tests, _n: int) -> None:
    bonded = {(b.i, b.j) for b in c.ri.bonds or ()}
    out: Dict[Tuple[int, int], Optional[Face]] = {}
    ids, bad = set(), False
    for f in c.ri.faces:
        name = ""
        try:
            A, d, n, ctr = canon(f.A_GB_um2), exact(f.d_um), tuple(map(canon, f.n)), tuple(map(canon, f.c))
            if not (_is_id(f.face_id) and _is_id(f.i) and _is_id(f.j)):
                name = "face_id"
            elif f.i not in c.cells or f.j not in c.cells or not f.i < f.j or (f.i, f.j) in out or f.face_id in ids:
                name = "face_pair"
            elif exact(A) < 0 or d <= 0 or exact(A) and not 1e-280 < float(A) < 1e280:                      # 끝의 둘 = 용량 · φ 를 배정밀도로 적을 수 없는 넓이 (실제 면이 아니다)
                name = "face_area"
            elif len(n) != 3 or len(ctr) != 3:
                name = "face_vector"
            elif abs(sum(exact(x) ** 2 for x in n) - 1) > UNIT_TOL:
                name = "normal_not_unit"
        except WeakBoundaryError as exc:
            name = f"face_{exc.reason}"
        if name:
            c.defect(name)
            bad = True
            continue
        ids.add(f.face_id)
        cls = "bonded" if (f.i, f.j) in bonded else "geo_only" if d < c.R[f.i] + c.R[f.j] else "pore_nbr"
        pop = "boundary" if c.cells[f.i] or c.cells[f.j] else "inner"
        out[f.i, f.j] = Face(f.face_id, f.i, f.j, A, n, ctr, pop, cls) if exact(A) else None                 # 유효 면 = 넓이 > 0 인 면만
    if not bad:
        c.faces = out
        shut = open_cells(c.cells, ((f.i, f.j, f.A_GB_um2, f.n) for f in out.values() if f))
        if shut:
            c.add("face_list_open", "open_cell", len(shut))
    if "face_id" not in c.why[HOLDS[0]].get("input_defect", {}):
        c.face_mark = len(c.ri.faces), face_list_sha256(c.ri.faces)
    # 닫힘은 필요 검사일 뿐이다 (함께 빠진 면의 A n 이 서로 상쇄되면 모른다) → 면적 도구가 따로 적은 면 수 · 지문과 견준다
    try:
        count, digest = c.ri.face_list
    except (TypeError, ValueError):
        count = digest = None
    if not _is_id(count) or not _is_sha(digest):
        c.add("face_list_open", "original_missing")
        return
    c.original = int(count), digest
    if count != len(c.ri.faces):
        c.add("face_list_open", "original_count", abs(c.original[0] - len(c.ri.faces)))
    if c.face_mark and digest != c.face_mark[1]:
        c.add("face_list_open", "original_sha256")


def _bonds(c: Checked, _tests: Tests, _n: int) -> None:
    ri = c.ri
    if not ri.bonds:                                           # 0 의 검사는 원목록의 길이에 건다 — 면에 걸린 결합 수는 따로 적는다
        c.digest, c.n_bonds = bond_list_sha256(ri.bonds), ("0", "0")
        c.add("no_S3_bond")
        c.unseen.clear()                                       # 견줄 결합이 없다
        return
    c.n_bonds = (str(len(ri.bonds)), NA)
    order, ids, sound = [], set(), True                        # sound = 번호와 쌍이 모두 제대로다 — 아니면 표 · 사본을 만들지 않는다 (`run` 이 빈다)
    for b in ri.bonds:
        if _is_id(b.bond_id) and _is_id(b.i) and _is_id(b.j):
            order.append(b)
        else:
            c.defect("bond_id")
            sound = False
    if sound:
        c.digest = bond_list_sha256(order)
    order.sort(key=lambda b: b.bond_id)
    for b in order:
        if b.bond_id in ids or b.i not in c.cells or b.j not in c.cells or not b.i < b.j:
            c.defect("bond_pair")
            sound = False
        ids.add(b.bond_id)
    c.paired = sound
    same: Dict[tuple, List[int]] = {}
    for b in order:                                            # 결합 = MDR 이 힘을 내는 쌍 하나 → 같은 쌍 · 같은 요청 반경이 둘이면 한 결합을 두 번 적은 것이다
        if _number(b.a_req_um)[0] is not None:
            same.setdefault((b.i, b.j, exact(b.a_req_um)), []).append(b.bond_id)
    c.twins = [(k[:2], x) for k, x in same.items() if len(x) > 1]
    if c.twins and ARMS[ri.arm][0] != "fixed_0.25":            # 비교 팔은 요청 반경이 모두 같아 여기서 가릴 수 없다 → `_check_bed`
        c.defect("bond_twice", sum(len(x) - 1 for _ij, x in c.twins))
        sound = False
    s3 = _step(ri.S3_step)                                     # S3 걸음을 모르면 그것이 결함이다 (사건마다 다시 세지 않는다)
    steps: Dict[int, List[int]] = {}
    for e in ri.breaks:                                        # 등록한 꼴이 아닌 사건은 파단으로 치지 않는다 — 그 결합이 살아 있는지는 덤프가 말한다
        at = _step(e[1]) if isinstance(e, (tuple, list)) and len(e) == 2 and _is_id(e[0]) and e[0] in ids else None
        if at is not None and (s3 is None or at > s3):
            steps.setdefault(e[0], []).append(at)
        else:
            c.defect("break_event")
    broken: Dict[int, str] = {}
    for b, at in steps.items():
        same_step = len(set(at)) == 1                          # 한 파단이 걸음까지 같게 두 번 적혔으면 끊긴 것은 맞다 (목록의 결함만 센다) · 걸음이 다르면 어느 쪽도 믿지 않는다
        if len(at) > 1:
            c.defect("break_event", len(at) - same_step)
        if same_step:
            broken[b] = next((s for s in HOLDS if c.end[s] is not None and at[0] <= c.end[s]), "")
    c.broken = {b.bond_id: broken.get(b.bond_id, "") for b in order}
    if not {p for b in order for p in (b.i, b.j)} <= set(c.cells):
        return
    if c.faces is not None:
        c.n_bonds = (c.n_bonds[0], str(sum(1 for b in order if c.faces.get((b.i, b.j)))))

    lim, rule = [min(c.R[b.i], c.R[b.j]) for b in order], ARMS[ri.arm][0]
    if rule == "fixed_0.25" and any(not _same(b.a_req_um, "0.25") for b in order):
        c.add("area_source_invalid", "a_req_not_0.25", sum(1 for b in order if not _same(b.a_req_um, "0.25")))
    try:
        bins = log_radius_bins([b.a_req_um for b in order], lim)
    except WeakBoundaryError as exc:
        if exc.reason != "ac_source_invalid":
            raise
        for name, n in exc.counts.items():
            c.add(exc.reason, name, n)
        return
    F_rc: Dict[str, str] = {}
    kept = []
    for b, q, u, r in zip(order, bins.a_req, bins.a_used, lim):
        if not _same(b.a_used_um, u):
            c.add("area_source_invalid", "a_used_missing" if b.a_used_um is None else "a_used_not_the_rule")
        if u not in F_rc:
            F_rc[u] = critical_force_nN(u, ri.W_Jm2, float(r))
        if not _same(b.F_rc_nN, F_rc[u]):
            c.add("coefficient_mismatch")
        if c.faces is not None:
            face = c.faces.get((b.i, b.j))
            c.geo[b.bond_id] = (["boundary_bond"] if c.cells[b.i] or c.cells[b.j] else []) + (
                [] if face else ["zero_area"] if (b.i, b.j) in c.faces else ["no_face"])
            if face:
                kept.append(Bond(b.bond_id, face.face_id, q, u, F_rc[u], c.broken[b.bond_id]))
    if c.faces is not None and sound:
        keys = dict(run_id=run_id(ri.arm, ri.P_fab_MPa, ri.seed, ri.W_Jm2), arm=ri.arm, P_fab_MPa=ri.P_fab_MPa, seed=ri.seed, W_Jm2=ri.W_Jm2,
                    a_b_rule=rule, a_bin_rule=A_BIN_RULE, a_rel_err_max=canon(float(bins.rel_err_max)))
        c.run = Run(keys, tuple(f for f in c.faces.values() if f), tuple(kept))


def _end_state(c: Checked, _tests: Tests, _n: int) -> None:
    """유지 끝 덤프의 힘 ↔ 파단 사건으로 센 생존 결합.  견줄 수 있게 읽은 유지와 글이 빼는 유지 (시험을 못 넘은 출처가 힘도 비웠다) 만 `unseen` 에서 지운다.

    힘 성분은 생존 결합 전부에 있거나 하나도 없다: 일부에만 있으면 상한 덤프다 (그 런의 입력 결함 · 주 팔이면 침대 · §7-4)."""
    if not c.broken or not _is_step(c.ri.S3_step) or c.ri.force_source not in FORCE_SOURCES:
        return
    for s in HOLDS:
        if "no_hold_end_dump" in c.why[s] or c.end[s] is None or _step(c.ri.holds[s].dump_step) != c.end[s]:                      # 덤프가 없다 · 압력 기록이나 덤프의 걸음이 꼴이 아니라 유지 끝의 덤프인지 모른다 (뒤의 둘은 `unseen` 에 남는다)
            continue
        given, rows = c.ri.holds[s].forces, c.rows.get(s)
        if "force_source_unqualified" in c.why[s] and (given is None or rows is not None and all(row == [(None, "")] * 4 for row in rows.values())):
            c.unseen.discard(s)                                # 힘 출처가 시험을 못 넘었고 힘도 비어 있다 — 견줄 것이 없다 (그 런의 칸은 그 사유로 이미 넘기지 않는다)
            continue
        if rows is None:
            if given is None:
                c.defect("forces_not_a_table")
            continue
        dead = set(c.dead(s))
        live = set(c.broken) - dead
        lost, torn = live - set(rows), {b for b in rows if len(rows[b]) != 4}
        here = live & set(rows) - torn
        unread = [{b for b in here if rows[b][k][0] is None and rows[b][k][1] != "nonfinite"} for k in range(4)]                   # 성분마다: 줄은 있는데 값을 못 읽은 생존 결합 (비유한은 못 읽은 것이 아니다)
        part = {comp: len(x) for comp, x in zip(COMPONENTS, unread) if 0 < len(x) < len(here)}                                   # 생존 결합의 일부에만 있는 성분 = 상한 덤프 (전부에 있거나 하나도 없어야 한다)
        missing = unread[0]                                    # 법선 힘을 못 읽었다
        still = {b for b in dead & set(rows) if b in torn or any(x is not None or kind for x, kind in rows[b])}   # 끊긴 결합의 줄이 값 없이 남은 것은 덤프에 없는 것과 같다
        for name, n in (("broken_bond_in_dump", len(still)), ("unknown_bond_in_dump", len(set(rows) - set(c.broken)))):
            if n:
                c.add("survivor_mismatch", name, n, (s,))
        if lost:
            c.add("bond_missing_in_dump", n=len(lost), states=(s,))
        if missing:
            c.add("exclusion_source", "force_source", len(missing), (s,))
        for comp, n in part.items():
            c.defect(f"partly_read_{comp}", n)
        if torn or part:                                       # 견줄 수 없다 (`unseen` 에 남는다)
            pass
        elif lost or still:                                    # 파단 사건과 덤프가 서로 다르다 → 이 런이 무파단인지 정할 수 없다
            c.bed_fault("events_against_dump", len(lost) + len(still))
            c.unseen.discard(s)
        elif c.paired:
            c.forces[s] = {b: tuple(x for x, _kind in rows[b]) for b in live}
            c.unseen.discard(s)
        if c.run is None:
            continue
        no_force = lost | missing | torn & live
        count: Dict[str, int] = {}
        for b, why in c.geo.items():
            for name in why + (["force_source"] if b in no_force else []):
                count[name] = count.get(name, 0) + 1
        only_geo = sum(1 for b, why in c.geo.items() if why and b not in no_force)                            # 출처 사유가 하나라도 있으면 출처 무리
        c.qual[s].update(n_excluded_source=str(len(no_force)), n_excluded_geom=str(only_geo),
                         frac_excluded_geom_S3=canon(float(Fraction(sum(1 for why in c.geo.values() if why), len(c.geo)))),
                         frac_excluded_geom_S4_increment="0.0",        # 기하 사유는 S3 의 면 · 칸 하나로만 센다 → 정의상 0
                         exclusion_reasons=";".join(f"{k}:{v}" for k, v in sorted(count.items())))


# ───────────────────────── 7. 칸마다 판정 · 파일 ─────────────────────────

class Plan(NamedTuple):
    seeds: Dict[str, Tuple[str, ...]]                          # 제작압 → 충전 시드 셋 (봉인 커밋의 숫자 · 침대 9 가 모두 다르다)
    n_particles: int = N_PARTICLES


class Cell(NamedTuple):
    key: Tuple[str, str, str, str]                             # 팔 · 제작압 · 시드 · W
    state: str
    verdict: str                                               # GO · HOLD · N/A
    why: Dict[str, Dict[str, int]]
    checked: Optional[Checked]
    n_bed_GO: int                                              # 같은 팔 · 제작압 · W · 유지에서 GO 인 침대 수


class Package(NamedTuple):
    files: Dict[str, bytes]                                    # 밖으로 나가는 것 전부 (이름 → 바이트) · 판정 목록 포함
    inside: bytes                                              # 안의 표 (세 상태 · HOLD 칸 포함) — 보내지 않는다
    inside_verdicts: bytes                                     # 안의 판정 목록 (사유마다 낱낱의 이름과 수 · S3 결합 수 둘) — 보내지 않는다


def run_id(arm: str, P_fab: str, seed: str, W: str) -> str:
    return f"P{int(P_fab):03d}_s{seed}_W{W}_{arm}"


def plan_keys(plan: Plan) -> List[Tuple[str, str, str, str]]:
    """넘김 계획 = 제작압 3 × 시드 3 × (주 팔 W 3 + 비교 팔 W 1) = 36 런."""
    seeds = [s for P in P_FAB_MPA for s in plan.seeds.get(P, ())]
    if (set(plan.seeds) != set(P_FAB_MPA) or any(len(plan.seeds[P]) != SEEDS_PER_P for P in P_FAB_MPA)
            or len(set(seeds)) != len(seeds) or not all(re.match(r"[0-9]+\Z", s) for s in seeds)):
        raise WeakBoundaryError("bad_plan", repr(plan.seeds))
    return [(arm, P, s, W) for P in P_FAB_MPA for s in plan.seeds[P] for arm, (_rule, Ws) in ARMS.items() for W in Ws]


def _same_dumps(got: Dict[tuple, List[Checked]]) -> None:
    """한 파일이 두 자리에 있다 (지문이 같다).  덤프에는 그 걸음과 결합마다의 문턱 (W 와 반경의 값) 이 들어 있어 (§4-1) 두 덤프의 바이트는 보통 다르다 → 하나는 없는 것으로 보고,
    어느 쪽인지는 모른다.  (두 팔의 내용이 정말 같으면 — W 0.11 · 요청 반경이 모두 0.25 · 같은 걸음 — 따로 만든 두 파일도 여기 걸린다: 지문으로는 가릴 수 없어 막는 한계다.)  결합이 하나도 없는 런끼리는 문턱이 없으니 보지 않는다 (그 칸들은 `no_S3_bond` 로 이미 넘기지 않는다)."""
    seats: Dict[str, Dict[tuple, List[Checked]]] = {}
    for k, cs in got.items():
        for c in cs:
            holds = c.ri.holds if isinstance(c.ri.holds, Mapping) else {}
            for where, sha in [("S3", c.ri.S3_dump_sha256)] + [(s, getattr(holds.get(s), "dump_sha256", None)) for s in HOLDS]:
                if _is_sha(sha):
                    seats.setdefault(sha, {}).setdefault((k, where), []).append(c)
    for at in seats.values():
        for (_k, where), cs in at.items() if len(at) > 1 and any(c.ri.bonds for cs in at.values() for c in cs) else ():
            for c in cs:
                c.add("no_S3_reference_dump" if where == "S3" else "no_hold_end_dump", "same_dump_twice", states=HOLDS if where == "S3" else (where,))
                c.bed_fault("same_dump_twice")


def _check_bed(main: List[Checked], comp: List[Checked], names: int = 0) -> None:
    """침대 하나의 G-S4-4 (names = 이 침대의 면 목록을 쓰는 침대 이름의 수).  **결함은 런을 이 점검에서 빼지 못한다**: 침대 전체에 거는 것 (넘음 · 비유한 힘 · 설정과 목록의 어긋남) 은 런마다 · 짝마다 따로 세어 모두 모으고,
    주 팔의 덤프가 있는데 견줄 수 없으면 (`unseen` · 사건과 어긋남 · 같은 파일 · 입력이 둘) 못 본 것도 침대에 건다.  글이 런을 짝에서 빼는 것은 다섯뿐이다 (§7-4) —
    런이 없음 · 유지 끝 덤프가 없음 · 파단이 있음 · 힘 출처 시험을 못 넘음 · 결합이 없음.  넘음 · 기술 HOLD 는 그 침대의 모든 칸 (주 팔 세 런 · 비교 팔 · 두 유지) 에 걸고,
    비교 팔 자신의 실행 설정과 결합은 그 두 칸에만 건다.
    """
    tech: Dict[str, int] = {}
    fail: Dict[str, int] = {}
    setups = [_setup(c.ri.setup) for c in main]
    alike = [("bond_list", [c.digest for c in main])] + list(zip(("executable", "mpi", "dt"), zip(*setups)))
    if main:                                                   # 입자 표 · 면 목록은 비교 팔까지 — 다르면 어느 쪽이 이 침대인지 모른다
        alike += [("particle_table", [c.table for c in main + comp]), ("face_list", [c.face_mark for c in main + comp])]
    for name, seen in alike:
        if len(set(seen)) > 1 or None in seen:                 # 다르거나 적히지 않았다 · 읽히지 않는다
            tech[name] = len(set(seen))
    originals = {c.original for c in main + comp} - {None}     # 안 적힌 것은 그 런의 `face_list_open`
    if main and len(originals) > 1:
        tech["face_list_original"] = len(originals)
    if names > 1:                                              # 침대는 제작압과 시드마다 따로 채운다 — 면 목록이 같으면 저장해 둔 한 침대를 두 이름으로 읽은 것이고, 어느 이름이 맞는지 모른다
        tech["bed_under_two_names"] = names
    for c in main:
        for name, n in list(c.bed.items()) + [("forces_not_compared", len(c.unseen))]:
            if n:
                tech[name] = tech.get(name, 0) + n
    if len({c.ri.W_Jm2 for c in main}) < len(main):
        tech["duplicate_run"] = len(main) - len({c.ri.W_Jm2 for c in main})
    words, seen_pairs = {}, []
    ident = {id(c): (c.digest, c.table, *_setup(c.ri.setup)) for c in main}
    for s in HOLDS:
        clean = [c for c in main if s in c.forces and not c.dead(s) and not {"force_source_unqualified", "no_hold_end_dump"} & set(c.why[s])]                # 견줄 수 있는 런 = 파단 0 · 유지 끝 덤프 · 자격 있는 힘
        whole = {id(c) for c in clean if not c.why[s]}         # 짝에 들어 통과를 받을 수 있는 런 = 자기 사유가 하나도 없는 런 (막은 런이 짝이었다는 것이 이웃의 글자로 새지 않는다)
        pairs = []
        for a, b in itertools.combinations(clean, 2):
            if a.ri.W_Jm2 == b.ri.W_Jm2 or ident[id(a)] != ident[id(b)] or None in ident[id(a)]:                  # 같은 침대 · 같은 결합 · 같은 설정의 서로 다른 W 끼리만 (침대에 다른 결함이 있어도 그 짝은 본다)
                continue
            inner = [x.bond_id for x in a.ri.bonds if not (a.cells[x.i] or a.cells[x.j])]
            pair = compare_pair(a.forces[s], b.forces[s], inner)
            seen_pairs.append(pair)
            for name in (k for k, v in pair.items() if v == "exceed"):                     # 확정된 넘음은 다른 사유로 막힌 런에서도 넘음이다
                fail[f"{s}/{name}/W{a.ri.W_Jm2}-W{b.ri.W_Jm2}"] = 1
            if {id(a), id(b)} <= whole:
                pairs.append(({id(a), id(b)}, pair))
        for c in main:
            words[id(c), s] = wcheck_status([pair for who, pair in pairs if id(c) in who])
    lists = [{b.bond_id: ((b.i, b.j), exact(b.a_req_um) if _positive(b.a_req_um) else None) for b in m.ri.bonds} for m in main if m.digest]                 # 빈 목록도 목록이다 · 양수로 읽히지 않는 요청 반경 = None
    for c in comp:                                             # 짝 잠금 (§5): 주 팔과 같은 결합 (번호 · i · j) · 반경만 0.25
        double = sum(len(ids) - 1 for ij, ids in c.twins if not any(len({m[b][1] for b in ids if m.get(b, ("",))[0] == ij} - {None}) == len(ids) for m in lists))
        if double and lists:                                   # 주 팔에서 같은 번호 · 같은 쌍의 결합이 서로 다른 (읽히는) 반경이면 정말 둘이다 · 아니면 한 결합을 두 번 적은 것이다
            c.defect("bond_twice", double)
    for c in main + comp:
        held = dict(tech)
        if c in comp:                                          # 비교 팔의 실행 설정: 적혀 있고, 실행본 · MPI 분할은 주 팔과 같다 (dt 는 결합망마다 정하므로 다를 수 있다 · §2 L9)
            for m, (name, mine) in enumerate(zip(("executable", "mpi", "dt"), _setup(c.ri.setup))):
                if mine is None or name not in ("dt", *tech) and any(x[m] != mine for x in setups):
                    held[f"comparison_{name}"] = 1
            mine = {b.bond_id: (b.i, b.j) for b in c.ri.bonds or ()} if c.digest else None
            if mine is not None and "bond_list" not in tech and any({b: x[0] for b, x in m.items()} != mine for m in lists):
                held["comparison_bond_list"] = 1
            if c.twins and not lists:                          # 한 쌍에 결합이 둘인데 (반경이 모두 0.25 라) 정말 둘인지 말해 줄 주 팔이 없다
                held["comparison_pair_unconfirmed"] = sum(len(ids) - 1 for _ij, ids in c.twins)
        for reason, box in (("wcheck_tech_hold", held), ("wcheck_fail", fail)):
            for name, n in box.items():
                c.add(reason, name, n)
        for s in HOLDS:
            word, part = wcheck_status([], has_partner_arm=False) if c in comp else words[id(c), s]
            if word == "wcheck_normal_na":
                c.add(word, states=(s,))
            c.qual[s].update(s4_wcheck="wcheck_tech_hold" if held else "fail" if fail else word,
                             s4_wcheck_components=_failed_parts(seen_pairs) if fail else part)    # fail 은 침대 단위라 성분 칸도 침대 단위로 적는다


def _setup(setup) -> Tuple[Optional[str], Optional[int], Optional[str]]:
    """(실행본 sha256, MPI 분할 수, dt) — 꼴이 아닌 칸 = None."""
    try:
        exe, mpi, dt = setup
    except (TypeError, ValueError):
        return None, None, None
    return (exe if _is_sha(exe) else None, mpi if _is_id(mpi) else None, canon(dt) if _positive(dt) else None)


def decide(plan: Plan, runs: Iterable[RunInput], tests: Tests) -> List[Cell]:
    """넘김 계획의 칸마다 판정 하나 (36 런 × 2 유지 = 72) + 계획 밖에서 받은 런의 칸.  판정은 여기서만 나온다.

    사유가 하나도 없으면 GO · HOLD 사유가 하나라도 있으면 HOLD · 나머지 = N/A.  걸린 사유는 모두 적는다.
    """
    keys = plan_keys(plan)
    found: Dict[tuple, List[RunInput]] = {k: [] for k in keys}
    extra = []
    for ri in runs:
        k = (ri.arm, ri.P_fab_MPa, ri.seed, ri.W_Jm2)
        (found[k] if all(isinstance(x, str) for x in k) and k in found else extra).append(ri)
    got = {k: [check_run(ri, tests, plan.n_particles) for ri in v] for k, v in found.items()}                 # 같은 칸의 입력이 둘이어도 둘 다 본다
    _same_dumps(got)
    beds = {(P, seed): [(k[0] == "main", c) for k, cs in got.items() if k[1:3] == (P, seed) for c in cs] for P in P_FAB_MPA for seed in plan.seeds[P]}
    marks = {bed: {c.face_mark for _is_main, c in here} for bed, here in beds.items()}
    names = Counter(mark for own in marks.values() if len(own) == 1 for mark in own if mark and mark[0])                     # 침대의 런 모두가 같은 목록을 쓸 때만 그 침대의 목록이다
    for bed, here in beds.items():
        same = names[next(iter(marks[bed]))] if len(marks[bed]) == 1 else 0
        _check_bed([c for is_main, c in here if is_main], [c for is_main, c in here if not is_main], same)
    rows = []
    for k in keys:
        for s in HOLDS:
            c = got[k][0] if len(got[k]) == 1 else None
            why = c.why[s] if c else {"duplicate_run": {"": len(got[k])}} if got[k] else {"run_missing": {"": 1}}
            for x in got[k] if not c else ():                  # 어느 입력이 그 런인지 모른다 → 자기 사유는 적지 않고 침대의 사유만 함께 적는다
                why.update({name: box for name, box in x.why[s].items() if name in ("wcheck_fail", "wcheck_tech_hold")})
            rows.append((k, s, _verdict(why), why, c))
    for ri in sorted(extra, key=lambda ri: [str(x) for x in (ri.arm, ri.P_fab_MPa, ri.seed, ri.W_Jm2)]):                    # 들어온 차례와 무관하게
        k = tuple(str(x) or NA for x in (ri.arm, ri.P_fab_MPa, ri.seed, ri.W_Jm2))
        why = {"internal_only" if ri.arm in INTERNAL_ARMS else "not_in_plan": {"": 1}}
        rows += [(k, s, _verdict(why), why, None) for s in HOLDS]
    go: Dict[tuple, int] = {}
    for (arm, P, _seed, W), s, verdict, _why, _c in rows:
        go[arm, P, W, s] = go.get((arm, P, W, s), 0) + (verdict == "GO")
    return [Cell(k, s, verdict, why, c, go[k[0], k[1], k[3], s]) for k, s, verdict, why, c in rows]


def _verdict(why: Dict[str, Dict[str, int]]) -> str:
    kinds = {_KIND[name] for name in why}
    return "HOLD" if "HOLD" in kinds else NA if kinds else "GO"


LABELS = (                                                     # 표지 — §7-5 의 표지 표와 글자까지 같다 (시험이 대조한다)
    ("output", "출력 (예비)"),
    ("comparison", "반경 규칙을 바꾼 짝 비교"),
    ("proxy", "압력 · 제하 이력 없음 · 요청 ③ 미충족"),
    ("few_beds", "n = {n}"),
    ("no_check", "점검 없음 (그 런이 든 W 짝이 없다)"),
    ("normal_only", "normal_only (법선만 확인 · 전단 쪽은 확인 안 됨 · 결합 생존은 네 성분에 다 기댄다)"),
    ("no_repulsion", "반발력을 뺀 결합망 값 (ρ 등급 {n})"),
    ("survivors", "생존 결합 한정 (런 전체 S3 뒤 파단 {n} 건)"),
    ("phi_gt1", "φ > 1 인 면 {n} 개 (런 전체 · 결합 넓이의 합이 면보다 크다 · G_face > W · 자르지 않은 값)"),
    ("multi_bond", "결합이 둘 이상인 면 {n} 개 (σ_face = 용량의 합 · 함께 내는 피크의 위쪽)"),
    ("zero_area", "넓이 0 인 면 {n} 개를 뺐다"),
    ("no_face", "면이 없는 S3 결합 {n} 개는 φ · σ_face · G_face 와 줄마다의 결합 수 · 파단 수에 들지 않았다"),
)


def cell_labels(cell: Cell, recs: Sequence[FaceRecord]) -> List[str]:
    """그 칸 (런 × 유지) 의 표지.  수 {n} 은 모두 칸 전체의 수다 (문장 한 줄의 방위 · 집단 안의 수가 아니다)."""
    c, s = cell.checked, cell.state
    rho = c.qual[s]["omitted_repulsion_class"]
    n = dict(output=1, comparison=cell.key[0] == "comp_fixed025", proxy=c.qual[s]["pressure_history"] != "MDR",
             few_beds=cell.n_bed_GO if cell.n_bed_GO < SEEDS_PER_P else 0, no_check=c.qual[s]["s4_wcheck"] in ("wcheck_na_breaks", "wcheck_no_pair"),
             normal_only=c.qual[s]["s4_wcheck_components"] == "normal_only", no_repulsion="" if rho == RHO_CLASSES[0] else rho, phi_gt1=sum(r.phi > 1 for r in recs),
             survivors=len(c.dead(s)), multi_bond=sum(1 for r in recs if len(r.bonds) > 1), zero_area=sum(1 for f in c.faces.values() if f is None),
             no_face=sum(1 for why in c.geo.values() if {"no_face", "zero_area"} & set(why)))
    return [text.format(n=n[name]) for name, text in LABELS if n[name]]


COPY_COLUMNS = ("run_id", "arm", "P_fab_MPa", "seed", "W_Jm2", "a_b_rule", "state", "P_op_MPa",
                "face_id", "i", "j", "population", "orient_bin", "A_GB_um2", "n_x", "n_y", "n_z", "c_x_um", "c_y_um", "c_z_um",
                "n_bond_S3", "n_alive", "n_broken_cum", "face_class", "bond_ids", "a_req_um", "a_used_um", "F_rc_nN",
                "phi_f", "sigma_face_MPa", "G_face_Jm2", "pressure_history", "omitted_repulsion_class") + CELL_COLUMNS + LIMIT_COLUMNS
_ONE_VALUE = COPY_COLUMNS[:8] + ("pressure_history", "omitted_repulsion_class") + CELL_COLUMNS + LIMIT_COLUMNS                      # 사본 하나의 모든 줄에서 같은 열
FILE_COLUMNS = ("faces_file", "faces_sha256", "table_file", "table_sha256", "sentences_file", "sentences_sha256")
VERDICT_COLUMNS = ("run_id", "arm", "P_fab_MPa", "seed", "W_Jm2", "state", "P_op_MPa", "verdict", "reasons", "n_bed_GO") + FILE_COLUMNS
INSIDE_VERDICT_COLUMNS = VERDICT_COLUMNS[:9] + ("reason_counts", "n_bond_S3_list", "n_bond_S3_on_face") + VERDICT_COLUMNS[9:]       # 셋은 안에만 — 결측 수로 HOLD 칸의 파단 수가 되살아난다
VERDICT_FILE = "verdicts.csv"
_MAY_BE_BLANK = ("bond_ids", "a_req_um", "a_used_um", "F_rc_nN",                       # 결합 없는 면
                 "q_flags", "qa_flags", "dist_na_reason", "na_reason", "exclusion_reasons",
                 "reasons", "reason_counts") + FILE_COLUMNS                            # GO 는 사유가 없고 · 넘기지 않는 칸은 파일이 없다


def _csv(columns: Sequence[str], rows: Iterable[Dict[str, str]]) -> bytes:
    """따옴표가 필요 없는 CSV (UTF-8 · LF).  빈칸이면 안 되는 칸이 비었거나 구분 글자가 들어 있으면 거부."""
    lines = [",".join(columns)]
    for row in rows:
        blank = [c for c in columns if not row.get(c) and c not in _MAY_BE_BLANK]
        if blank:
            raise WeakBoundaryError("column_missing", " · ".join(blank))
        line = ",".join(row.get(c, "") for c in columns)
        if line.count(",") != len(columns) - 1 or re.search(r'["\r\n]', line):
            raise WeakBoundaryError("bad_cell", line[:120])
        lines.append(line)
    return ("\n".join(lines) + "\n").encode("utf-8")


def _copy_rows(run: Run, state: str, recs: Sequence[FaceRecord], more: Dict[str, str]) -> Iterable[Dict[str, str]]:
    for r in recs:
        f, live = r.face, r.bonds
        row = {c: run.keys[c] for c in COPY_COLUMNS[:6]}
        row.update(more)
        row.update(state=state, P_op_MPa=P_OP_MPA[state], face_id=str(f.face_id), i=str(f.i), j=str(f.j), population=f.population,
                   orient_bin=r.orient_bin, A_GB_um2=f.A_GB_um2, n_bond_S3=str(r.n_bond_S3), n_alive=str(len(live)),
                   n_broken_cum=str(r.n_bond_S3 - len(live)), face_class=r.face_class,
                   bond_ids=";".join(str(b.bond_id) for b in live), a_req_um=";".join(b.a_req_um for b in live),
                   a_used_um=";".join(b.a_used_um for b in live), F_rc_nN=";".join(b.F_rc_nN for b in live),
                   phi_f=canon(r.phi), sigma_face_MPa=canon(r.sigma), G_face_Jm2=canon(r.G))
        row.update(zip(("n_x", "n_y", "n_z", "c_x_um", "c_y_um", "c_z_um"), f.n + f.c))
        yield row


# 결과 문장 — §6-3-6 의 틀과 글자까지 같다 (시험이 대조한다).  두 행 (전 면 · 결합 있는 면) 과 두 가중 (수 · 넓이) 이 늘 함께 나온다.
SENTENCE = ("보이드 연속체가 방전 중 어느 입계부터 손상되나를 판단할 입력으로, 제작압 {P_fab} MPa 침대의 구동압 {P_op} MPa 유지 끝 (지지 상태 · 보이드 없음) "
            "결합망의 입계 면 ({population} · {orient}) 에서 결합 몫 φ 의 p10 · 중앙 · p90 = 전 면 {n_all} 개 (결합 없는 면의 φ = 0) {phi_all} (수 기준) · {phi_aw_all} (넓이 가중) "
            "/ 결합 있는 면 {n_bonded} 개 {phi_bonded} (수 기준) · {phi_aw_bonded} (넓이 가중) · 결합 없는 면 = 수 {ub_count} · 넓이 {ub_area} · "
            "면 기준 결합 용량 σ_face 중앙 = 전 면 {sigma_all} (수 기준) · {sigma_aw_all} (넓이 가중) / 결합 있는 면 {sigma_bonded} (수 기준) · {sigma_aw_bonded} (넓이 가중) MPa "
            "(W {W} J/m² · 입력 × 기하 × 생존 · 상한 쪽) · S3 뒤 누적 파단 {n_break} / S3 결합 {n_bond} (시드 {seed} · 반경 규칙 {rule} · 계수 구간 = 로그 2 % · {labels}).  {limit}")
_WORDS = {"inner": "안쪽 면", "boundary": "경계 낀 면", "all": "모든 방위", "nz_ge_0.866": "|n_z| ≥ 0.866", "nz_0.5_0.866": "0.5 ≤ |n_z| < 0.866",
          "nz_lt_0.5": "|n_z| < 0.5", "a_c": "a_c", "fixed_0.25": "0.25 µm 고정"}


def _three(*texts: str) -> str:
    """정본 글자들을 유효 숫자 3 자리로 (끝에서 한 번만 반올림 · 반은 짝수 쪽)."""
    short = Context(prec=3, rounding=ROUND_HALF_EVEN)
    return " · ".join(t if t == NA else format(short.normalize(Decimal(t)), "f") for t in texts)


def _percent(part: Fraction, whole: Fraction) -> str:
    """몫 → 백분율 글자: 정확한 분수에서 유효 숫자 3 자리로 한 번만 반올림 (반은 짝수 쪽).

    0 과 100 은 정확히 없을 때 · 전부일 때만 적는다 — 유효 숫자로 줄이므로 양수는 0 이 되지 않고, 전부가 아닌데 100 이 되면 100 이 아닌 글자가 될 때까지 자리를 늘린다.
    """
    x = part * 100 / whole
    if x in (0, 100):
        return f"{int(x)} %"
    for digits in itertools.count(3):
        ctx = Context(prec=digits, rounding=ROUND_HALF_EVEN)
        d = ctx.divide(Decimal(x.numerator), Decimal(x.denominator))
        if d != 100:
            return format(ctx.quantize(d, Decimal((0, (1,), d.adjusted() - digits + 1))), "f") + " %"           # 자릿수를 채워 적는다 (50 → 50.0)


def sentences(rows: Sequence[Dict[str, str]], recs: Sequence[FaceRecord]) -> str:
    """표 16 행 → 결과 문장 8 줄 (방위 4 × 집단 2).  결합 없는 면 몫은 안쪽 면에만 (경계 낀 면 = N/A · 표와 같다)."""
    at = {(r["orient_bin"], r["population"], r["rows"]): r for r in rows}
    out = []
    for pop, bin_ in itertools.product(POPULATIONS, ORIENT_BINS):
        a, b = at[bin_, pop, "all_faces"], at[bin_, pop, "bonded_faces"]
        sel = [r for r in recs if r.face.population == pop and bin_ in ("all", r.orient_bin)]
        bare = [r for r in sel if not r.bonds]
        share = [NA, NA]
        if sel and pop == "inner":
            share = [_percent(Fraction(len(bare)), Fraction(len(sel))), _percent(_sum(r.area for r in bare), _sum(r.area for r in sel))]
        cells = {}
        for tag, r in (("all", a), ("bonded", b)):
            for aw in ("", "_aw"):
                cells[f"phi{aw}_{tag}"] = _three(*(r[f"phi{aw}_p{k}"] for k in QUANTILES))
                cells[f"sigma{aw}_{tag}"] = _three(r[f"sigma_face{aw}_p50_MPa"])
        out.append(SENTENCE.format(P_fab=a["P_fab_MPa"], P_op=a["P_op_MPa"], population=_WORDS[pop], orient=_WORDS[bin_], n_all=a["n_face"],
                                   n_bonded=b["n_face"], ub_count=share[0], ub_area=share[1], W=a["W_Jm2"], n_break=a["n_break_cum_since_S3"],
                                   n_bond=a["n_bond_S3"], seed=a["seed"], rule=_WORDS[a["a_b_rule"]], labels=a["labels"].replace(";", " · "),
                                   limit=LIMIT_STATEMENT, **cells))
    return "\n".join(out) + "\n"


def _cell_files(cell: Cell, recs: List[FaceRecord]) -> Dict[str, bytes]:
    """GO 인 칸 하나의 세 파일.  그 유지의 값과 S3 에서 고정한 기하만 있다 — 다른 유지의 판독은 없다."""
    c, s = cell.checked, cell.state
    q, base = c.qual[s], f"{c.run.keys['run_id']}__{s}"
    more = dict(area_basis=AREA_BASIS, n_bed_GO=str(cell.n_bed_GO), labels=";".join(cell_labels(cell, recs)))
    faces = _csv(COPY_COLUMNS, _copy_rows(c.run, s, recs, dict(q, **more, **LIMITS)))
    sha = hashlib.sha256(faces).hexdigest()
    if read_face_copy(faces, sha, len(recs)) != recs:          # 내보내기 전에 사본만으로 다시 세어 본다
        raise WeakBoundaryError("copy_does_not_rebuild", base)
    rows = table_rows(c.run, s, recs, q, dict(more, handover=cell.verdict, face_list_ref=f"{base}__faces.csv:sha256={sha}"))
    return {f"{base}__faces.csv": faces, f"{base}__table.csv": _csv(OUT_TABLE_COLUMNS, rows),
            f"{base}__sentences.txt": sentences(rows, recs).encode("utf-8")}


def package(plan: Plan, runs: Iterable[RunInput], tests: Tests) -> Package:
    """잰 값 → 나갈 파일 전부.  파일은 `decide` 가 GO 로 센 칸에서만, 판정 목록은 모든 칸에 한 줄 (넘기지 않는 칸 = 사유) 이다.

    판정 = 사유가 없음 · GO 의 파일은 여기서 바로 만들므로, 자격이 있는 칸이 사유 없이 빠지거나 자격이 없는 칸의 파일이 생길 길이 없다.
    GO 인 칸의 파일을 만들다 걸리면 모듈 결함이다 — 한 칸만 빼지 않고 묶음 전체를 멈춘다.
    """
    files: Dict[str, bytes] = {}
    lines, kept, inside, seen = [], [], [], set()
    for cell in decide(plan, runs, tests):
        c, s = cell.checked, cell.state
        why = sorted(cell.why, key=_RANK.get)
        counts = [f"{name}{'/' * bool(d)}{d}:{n}" for name in why for d, n in sorted(cell.why[name].items())]
        in_plan = not {"not_in_plan", "internal_only"} & set(why)
        line = dict(zip(VERDICT_COLUMNS[1:5], (re.sub(r'[,;"\r\n]', "_", x) for x in cell.key)), run_id=run_id(*cell.key) if in_plan else NA, state=s,
                    P_op_MPa=P_OP_MPA[s], verdict=cell.verdict, reasons=";".join(dict.fromkeys(ONE_WORD.get(x, x) for x in why)), reason_counts=";".join(counts), n_bed_GO=str(cell.n_bed_GO),
                    **dict(zip(("n_bond_S3_list", "n_bond_S3_on_face"), c.n_bonds if c else (NA, NA))))
        recs = face_records(c.run, s) if c and c.run and c.end[s] is not None else None
        gone = {}                                              # GO 인 칸만: 나간 표지와 사본의 이름 (나머지 줄은 N/A)
        if cell.verdict == "GO":
            blobs = _cell_files(cell, recs)
            files.update(blobs)
            for col, name in zip(FILE_COLUMNS[::2], blobs):
                line.update({col: name, col.replace("_file", "_sha256"): hashlib.sha256(blobs[name]).hexdigest()})
            gone = dict(labels=";".join(cell_labels(cell, recs)), face_list_ref=f"{line['faces_file']}:sha256={line['faces_sha256']}")
        lines.append(line)
        kept.append(dict(line, reasons=";".join(why)))         # 안의 목록에는 사유의 이름 그대로
        if c and c.run:
            if cell.key not in seen:
                inside += table_rows(c.run, "S3")
                seen.add(cell.key)
            if recs is not None:
                inside += table_rows(c.run, s, recs, c.qual[s], dict(gone, handover=cell.verdict, na_reason=";".join(why), n_bed_GO=str(cell.n_bed_GO)))
    files[VERDICT_FILE] = _csv(VERDICT_COLUMNS, lines)
    return Package(files, _csv(TABLE_COLUMNS, inside), _csv(INSIDE_VERDICT_COLUMNS, kept))


def _whole_number(text: str, least: int) -> int:
    """사본의 정수 칸 — 숫자 글자만 (부호 · 공백 · 밑줄 · 다른 문자의 숫자 없음 · 많아야 18 자리) · least 이상."""
    if not re.match(r"[0-9]{1,18}\Z", text) or int(text) < least:
        raise WeakBoundaryError("face_row_range", repr(text))
    return int(text)


def read_face_copy(data: bytes, sha256: str, n_face: Optional[int] = None) -> List[FaceRecord]:
    """면 사본 하나만으로 다시 센다: 해시 → 열 → 한 칸의 줄인가 → 줄마다 범위 (번호 ≥ 1 · 수 ≥ 0 · i < j · |n| = 1) 와 목록에서 다시 센 φ_f · σ_face · G_face →
    겹친 면 (번호 · 한 쌍 i · j) · 결합 → 빠진 면 (면 수 · 열린 칸).

    sha256 = 판정 목록 (`verdicts.csv`) 의 `faces_sha256` · n_face = 그 칸의 표에서 방위 all · 행 all_faces 두 줄 (inner · boundary) 의 `n_face` 합.
    받은 파일에서 다시 센 지문만 넣고 n_face 를 빼면 사본 하나로는 모르는 누락이 있다 — A n 이 서로 상쇄되는 면이 함께 빠진 것 · 경계 입자로만 둘러싸인
    안쪽 입자의 z 쪽 면 (사본에는 입자의 경계 표시가 없어 안쪽 면의 양 끝만 안쪽 입자로 안다).
    """
    if hashlib.sha256(data).hexdigest() != sha256:
        raise WeakBoundaryError("face_list_hash_mismatch")
    lines = data.decode("utf-8").split("\n")
    if lines[0] != ",".join(COPY_COLUMNS) or lines[-1] != "":
        raise WeakBoundaryError("face_list_columns")
    out, one, bond_ids = [], None, []
    for text in lines[1:-1]:
        cells = text.split(",")
        if len(cells) != len(COPY_COLUMNS):
            raise WeakBoundaryError("face_list_columns", text[:80])
        c = dict(zip(COPY_COLUMNS, cells))
        same = [c[k] for k in _ONE_VALUE]
        one = one or same
        if same != one:
            raise WeakBoundaryError("face_list_mixed", text[:80])
        lists = [c[k].split(";") if c[k] else [] for k in ("bond_ids", "a_req_um", "a_used_um", "F_rc_nN")]
        fid, i, j = (_whole_number(c[k], 1) for k in ("face_id", "i", "j"))
        n0, n_alive, dead = (_whole_number(c[k], 0) for k in ("n_bond_S3", "n_alive", "n_broken_cum"))
        if not i < j:
            raise WeakBoundaryError("face_row_range", f"면 {fid}")
        if {len(x) for x in lists} != {n_alive} or n0 != n_alive + dead:
            raise WeakBoundaryError("bond_list_collapsed", f"면 {fid}")
        if abs(sum(exact(c[k]) ** 2 for k in ("n_x", "n_y", "n_z")) - 1) > UNIT_TOL:
            raise WeakBoundaryError("normal_not_unit", f"면 {fid}")
        live = [Bond(_whole_number(b, 1), fid, a, u, f) for b, a, u, f in zip(*lists)]
        bond_ids += [b.bond_id for b in live]
        lost = [Bond(-1 - m, fid, "1.0", "1.0", "1.0", "hold_2p5") for m in range(dead)]    # 자리만 (값은 쓰이지 않는다)
        s3 = c["face_class"] if c["face_class"] in ("pore_nbr", "geo_only") else "bonded"
        face = Face(fid, i, j, c["A_GB_um2"], (c["n_x"], c["n_y"], c["n_z"]),
                    (c["c_x_um"], c["c_y_um"], c["c_z_um"]), c["population"], s3)
        r = face_record(face, live + lost, c["state"], c["W_Jm2"])
        if (canon(r.phi), canon(r.sigma), canon(r.G), r.face_class, r.orient_bin) != (
                c["phi_f"], c["sigma_face_MPa"], c["G_face_Jm2"], c["face_class"], c["orient_bin"]):
            raise WeakBoundaryError("face_value_mismatch", f"면 {fid}")
        out.append(r)
    if len({r.face.face_id for r in out}) != len(out) or len({(r.face.i, r.face.j) for r in out}) != len(out):               # 한 쌍의 면은 하나다
        raise WeakBoundaryError("face_list_duplicate")
    if len(set(bond_ids)) != len(bond_ids):
        raise WeakBoundaryError("bond_id_twice")
    if n_face is not None and len(out) != n_face:
        raise WeakBoundaryError("face_list_count", f"{len(out)} != {n_face}")
    inside = {p for r in out if r.face.population == "inner" for p in (r.face.i, r.face.j)}
    cells_ = {p: p not in inside for r in out for p in (r.face.i, r.face.j)}
    if not out or open_cells(cells_, ((r.face.i, r.face.j, r.face.A_GB_um2, r.face.n) for r in out)):
        raise WeakBoundaryError("face_list_open")
    return out


# ───────────────────────── 8. 부호 (보고 전용 판독의 작은 규칙) ─────────────────────────

def k_sc_tf(F_n: float, t_f: float, A_GB: float) -> float:
    """t_f 기준 하중 집중의 정의식 F_n / (t_f A_GB) — 인장 · 압축 두 행 모두 F_n 과 t_f 의 부호가 같아 양수다."""
    if F_n * t_f <= 0:
        raise WeakBoundaryError("sign_mismatch")
    return F_n / (t_f * A_GB)


def k_sc_tf_from_abs(k_sc_abs: float, P_op: float, t_f: float) -> float:
    """(나) 의 양의 값 |F_n| / (P_op A_GB) 에서 옮길 때 = k × P_op / |t_f| (v6 의 P_op / t_f 는 압축에서 부호가 뒤집힌다)."""
    return k_sc_abs * P_op / abs(t_f)


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        import unittest

        import test_req04_weak_boundary as _t
        sys.exit(0 if unittest.main(module=_t, argv=[sys.argv[0]], exit=False).result.wasSuccessful() else 1)
    sys.exit("쓰는 법: --selftest (시험 = scripts/test_req04_weak_boundary.py)")
