#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""W_ad 요청문 04 펠릿 등록 (v7) — 약한 입계 분포의 산술.  표준 라이브러리만 · 서버 · DEM 실행 없음.

    python3 scripts/req04_weak_boundary.py --selftest     # = scripts/test_req04_weak_boundary.py 전부

몫: 제작압마다 입계 면의 결합 정도 (약한 입계 분포) 를 누가 다시 세도 같은 값이 되게 하고, GO 인 런 × 구동압만 넘긴다.
    보이드 · 지지 손실 · 국부 응력 · 손상 길이는 내지 않는다.  강도 · 물성 숫자를 고르지 않는다 (받은 입력을 셀 뿐).

등록 문서 = docs/reviews/w_ad_req04_pellet_prereg_draft_v7_20261222.md (§5 · §6-3-6 · §7-3 · §7-4 · §7-5).
  수    정본 = 파일에 적힌 십진 글자 (float 은 왕복이 되는 가장 짧은 글자).  비교 · 합은 그 십진수의 정확한 분수로 한다.
  분위  넓이 가중 = 같은 값의 넓이를 합친 뒤 100 × 누적 ≥ k × 전체 (정수 비교).  수 기준 = v6 그대로 ⌈n k / 100⌉ 번째.
  반경  로그 간격 구간 · 상대 오차 상한 (기본 2 %) 을 결합마다 정확히 확인 · 끌어 옮김 없음 · a_c 가 이상하면 이름 붙은 사유로 거부.
  면    상태마다 생존 결합 ID ↔ 계수 반경 ↔ 임계 힘을 함께 둔다 — 한 면에 결합이 여럿이어도 하나로 줄이지 않는다.
  넘김  GO 인 상태만 · 상태마다 파일 하나 · 해시 = 그 파일의 바이트.

트랙 B 러너 · 사상 두 파일은 다른 요청의 봉인 블록이 해시로 묶고 있어 바이트 하나 바꾸지 않는다 — 사상은 불러 쓰고,
러너의 선형 80 구간은 여기서 같은 식으로 다시 만들어 (`linear80_radius_bins`) 나란히 견주기만 한다.
"""
from __future__ import annotations

import hashlib
import math
import re
import sys
from bisect import bisect_right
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
P_OP_MPA = {"S3": NA, "hold_2p5": "2.5", "hold_3p0": "3.0"}
ORIENT_BINS = ("all", "nz_ge_0.866", "nz_0.5_0.866", "nz_lt_0.5")
UB_CLASSES = ("pore_nbr", "geo_only", "broken")
W_BASIS = "crystalline_GB_upper_bound_Xie2024"
BONDING_FRACTION_BASIS = "all_contacts_bonded_upper_bound"
LIMIT_STATEMENT = ("전 접촉 결합과 결정 입계 W 를 가정한 상한 쪽 시나리오다.  "
                   "냉간 성형체 실측 보정과 펠릿 강도의 엄밀한 상한은 확인하지 않았다.")


class WeakBoundaryError(ValueError):
    """거부 — `reason` 이 등록 문서의 사유 이름이다."""

    def __init__(self, reason: str, detail: str = "") -> None:
        self.reason = reason
        super().__init__(f"{reason}: {detail}" if detail else reason)


# ───────────────────────── 1. 정본 수치 ─────────────────────────
# ASCII 십진 글자만 (밑줄 · 공백 · 분수 꼴 · 다른 문자 숫자는 파이썬 판마다 받는 것이 달라 거부한다)
_DEC = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?\Z")


def canon(x) -> str:
    """정본 글자.  float = 왕복이 되는 가장 짧은 십진 글자 · 십진 글자 = 그대로."""
    if isinstance(x, str):
        if not _DEC.match(x):
            raise WeakBoundaryError("not_a_decimal_text", repr(x))
        return x
    if x is None or isinstance(x, bool):
        raise WeakBoundaryError("not_a_number", repr(x))
    if isinstance(x, Integral):
        return str(int(x))
    if isinstance(x, Real) and not isinstance(x, Rational):
        f = float(x)
        if not math.isfinite(f):
            raise WeakBoundaryError("nonfinite", repr(f))
        return repr(f)
    raise WeakBoundaryError("not_a_number", repr(x))


def exact(x) -> Fraction:
    """정본 글자가 적은 십진수 그대로의 분수 (이진 근사가 아니다)."""
    if isinstance(x, Fraction):
        return x
    try:
        d = Decimal(canon(x))
    except DecimalException:
        raise WeakBoundaryError("out_of_range", repr(x)) from None
    if d and not -300 <= d.adjusted() <= 300:
        raise WeakBoundaryError("out_of_range", str(d))
    return Fraction(d)


def _order(x: Fraction) -> tuple:
    return float(x), x                                         # 앞 = 빠른 비교 · 같으면 뒤 = 정확한 비교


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


def _on_common_grid(fr: Sequence[Fraction]) -> List[int]:
    den = 1
    for f in fr:
        den = den // math.gcd(den, f.denominator) * f.denominator
    return [f.numerator * (den // f.denominator) for f in fr]


def area_quantiles(values, areas, ks: Iterable[int] = QUANTILES) -> Dict[int, Quantile]:
    """넓이 가중 분위: 같은 값의 넓이를 합친 묶음 x_1 < … < x_G 에서 100 × 누적 ≥ k × 전체가 처음 되는 x_g.

    보간 없음 · 면 순서와 무관 · 넓이 0 인 면은 묶음에 넣지 않는다.  qa_eq_min = 첫 묶음 · qa_eq_max = 끝 묶음.
    면 0 = N/A (no_face) · 넓이 합 0 = N/A (zero_area) — 이때 표지는 없다.  음수 · 비유한 = 거부.
    """
    ks = _check_ks(ks)
    X, A = [exact(v) for v in values], [exact(a) for a in areas]
    if len(X) != len(A):
        raise WeakBoundaryError("length_mismatch", f"{len(X)} != {len(A)}")
    if any(a < 0 for a in A):
        raise WeakBoundaryError("area_negative")
    if not any(A):
        return {k: Quantile(None, None, (), "zero_area" if A else "no_face") for k in ks}
    grid = _on_common_grid(A)
    merged: Dict[Fraction, int] = {}
    for x, a in zip(X, grid):
        if a:
            merged[x] = merged.get(x, 0) + a
    xs, total = sorted(merged, key=_order), sum(grid)
    out, cum, g = {}, 0, -1
    for k in sorted(set(ks)):
        while 100 * cum < k * total:
            g += 1
            cum += merged[xs[g]]
        flags = (("qa_eq_min",) if g == 0 else ()) + (("qa_eq_max",) if g == len(xs) - 1 else ())
        out[k] = Quantile(float(xs[g]), xs[g], flags, "")
    return out


def count_quantiles(values, ks: Iterable[int] = QUANTILES) -> Dict[int, Quantile]:
    """수 기준 분위 (v6 그대로): ⌈n k / 100⌉ 번째 값 · q_eq_min = 첫 자리 · q_eq_max = 끝 자리 · n = 0 이면 표지 없음."""
    ks = _check_ks(ks)
    xs = sorted((exact(v) for v in values), key=_order)
    n, out = len(xs), {}
    for k in ks:
        if not n:
            out[k] = Quantile(None, None, (), "no_face")
            continue
        i = -(-n * k // 100)
        flags = (("q_eq_min",) if i == 1 else ()) + (("q_eq_max",) if i == n else ())
        out[k] = Quantile(float(xs[i - 1]), xs[i - 1], flags, "")
    return out


# ───────────────────────── 3. 계수 반경 ─────────────────────────

class RadiusBins(NamedTuple):
    rule: str                                                  # log · linear80
    n_bins: int                                                # 나눈 구간 수
    n_types: int                                               # 실제로 쓰인 구간 = 결합 종류 (런 안 W 하나)
    a_req: Tuple[str, ...]                                     # 요청 반경 (정본 글자 그대로)
    a_used: Tuple[str, ...]                                    # 계수 반경 (bond_coeff 를 만든 값)
    rel_err_max: Fraction                                      # max |a_used − a_req| / a_req
    moved: Tuple[int, ...]                                     # 클램프가 끌어 옮긴 결합 (로그 규칙 = 늘 빈 칸)


def check_radii(a_req, R_lim) -> Tuple[List[str], List[Fraction], List[Fraction]]:
    """a_c 가 없음 · 비유한 · 0 이하 · R 이상이면 그 사유로 멈춘다.  결합을 빼거나 값을 끌어 옮기지 않는다.

    R_lim = 결합마다 min(R_i, R_j) (MDR 이 키운 반지름) 의 목록 또는 한 값.
    """
    a_req = list(a_req)
    lims = list(R_lim) if isinstance(R_lim, (list, tuple)) else [R_lim] * len(a_req)
    if not a_req:
        raise WeakBoundaryError("ac_no_bond")
    if len(lims) != len(a_req):
        raise WeakBoundaryError("length_mismatch", "R_lim")
    texts, vals, bad = [], [], []
    R = [exact(r) for r in lims]
    for idx, (a, r) in enumerate(zip(a_req, R)):
        if a is None:
            bad.append((idx, "ac_missing", a))
            continue
        try:
            text = canon(a)
            v = exact(text)
        except WeakBoundaryError as exc:
            bad.append((idx, "ac_nonfinite" if exc.reason == "nonfinite" else "ac_not_a_number", a))
            continue
        if v <= 0:
            bad.append((idx, "ac_nonpositive", a))
        elif v >= r:
            bad.append((idx, "ac_ge_R", a))
        texts.append(text)
        vals.append(v)
    if bad:
        idx, reason, a = bad[0]
        raise WeakBoundaryError(reason, f"결합 {idx} 의 a_c = {a!r} · 걸린 결합 {len(bad)} 개")
    return texts, vals, R


def _rel_err_max(vals: Sequence[Fraction], used: Sequence[Fraction]) -> Fraction:
    return max(abs(u - a) / a for a, u in zip(vals, used))


def log_radius_bins(a_req, R_lim, rel_err="0.02") -> RadiusBins:
    """로그 간격 구간.  구간 수 = 모든 결합이 |a_used − a_req| ≤ rel_err × a_req 를 채우는 가장 작은 수.

    n = ⌈ln(a_max/a_min) / (2 ln(1 + rel_err))⌉ (끝값이 그 침대의 실제 a_c 범위) · 구간 값 = 기하 가운데를 유효 숫자 12 자리로 ·
    두 구간의 경계 = 이웃 구간 값의 기하 평균 (a² ↔ u_k u_{k+1} 정확 비교 · 같으면 위 구간).
    ln · exp 는 decimal (바르게 반올림) 이라 기계 · 파이썬 판과 무관하다.  반경이 모두 같으면 구간 1 · 값 그대로.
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
        centers = [short.plus(ctx.exp(ctx.add(ln_lo, ctx.divide(ctx.multiply(span, 2 * k + 1), 2 * n)))).normalize() for k in range(n)]
        u = [Fraction(c) for c in centers]
        edges2 = [u[k] * u[k + 1] for k in range(n - 1)]
        index = [bisect_right(edges2, a * a) for a in vals]
        used = [u[k] for k in index]
        if all(abs(x - a) <= eps * a for a, x in zip(vals, used)):
            break
        n += 1
    if any(x >= r for x, r in zip(used, R)):
        raise WeakBoundaryError("a_used_ge_R", "R 에 너무 가까운 결합")
    out = tuple(format(centers[k], "f") for k in index)
    return RadiusBins("log", n, len(set(index)), tuple(texts), out, _rel_err_max(vals, used), ())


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
    qual: Dict[str, Dict[str, str]]                            # 상태 → QUAL_COLUMNS + handover


def orient_bin(nz) -> str:
    z = abs(exact(nz))
    return ORIENT_BINS[1] if z >= Fraction(866, 1000) else ORIENT_BINS[2] if z >= Fraction(1, 2) else ORIENT_BINS[3]


def alive(bond: Bond, state: str) -> bool:
    if state not in STATES or bond.broken_in not in ("",) + STATES[1:]:
        raise WeakBoundaryError("bad_state", f"{state!r} · {bond.broken_in!r}")
    return state == "S3" or not bond.broken_in or STATES.index(bond.broken_in) > STATES.index(state)


def face_record(face: Face, bonds: Sequence[Bond], state: str, W_Jm2) -> FaceRecord:
    """면 하나 · 상태 하나.  φ_f = Σ π a_used² / A_GB · σ_face = Σ F_rc / A_GB · G_face = W φ_f (생존 결합 전부 · 자르지 않음)."""
    if any(b.face_id != face.face_id for b in bonds) or len({b.bond_id for b in bonds}) != len(bonds):
        raise WeakBoundaryError("bond_face_mismatch", str(face.face_id))
    if face.s3_class not in ("bonded", "pore_nbr", "geo_only") or (face.s3_class == "bonded") != bool(bonds):
        raise WeakBoundaryError("s3_class_mismatch", str(face.face_id))
    if face.population not in ("inner", "boundary"):
        raise WeakBoundaryError("bad_population", str(face.face_id))
    A = exact(face.A_GB_um2)
    if A <= 0:
        raise WeakBoundaryError("area_nonpositive", str(face.face_id))
    live = tuple(sorted(b._replace(broken_in="") for b in bonds if alive(b, state)))       # 뒤 구간의 이력은 이 상태에 남기지 않는다
    key = sum((exact(b.a_used_um) ** 2 for b in live), Fraction(0)) / A
    cap = sum((exact(b.F_rc_nN) for b in live), Fraction(0)) / 1000 / A    # nN / µm² = kPa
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


def bond_list_digest(run: Run) -> str:
    """같은 침대의 W 세 런은 이 값이 같아야 한다 (결합 ID · i · j · 요청 반경 · 계수 반경 — W · F_rc 는 넣지 않는다)."""
    ij = {f.face_id: (f.i, f.j) for f in run.faces}
    lines = ["%d,%d,%d,%s,%s" % ((b.bond_id,) + ij[b.face_id] + (b.a_req_um, b.a_used_um)) for b in sorted(run.bonds)]
    return hashlib.sha256("\n".join(lines).encode("ascii")).hexdigest()


# ───────────────────────── 5. 약한 입계 넘김 표 ─────────────────────────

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
BREAK_COLUMNS = ("n_break_S4_interval", "n_entry_alive", "n_break_cum_since_S3", "n_bond_S3")
TABLE_COLUMNS = (RUN_KEYS + ("state", "P_op_MPa", "orient_bin", "population", "rows") + DIST_COLUMNS + BREAK_COLUMNS
                 + QUAL_COLUMNS + ("W_basis", "bonding_fraction_basis", "limit_statement", "handover", "na_reason", "face_list_ref"))


def distribution_row(records: Sequence[FaceRecord], bin_: str, population: str, rows: str, W_Jm2) -> Dict[str, str]:
    """표 한 줄의 분포 칸.  분모 = 그 줄의 면 (방위 구간 · 집단 안) — 전체 면이 아니다.

    all_faces = 결합 없는 면도 0 으로 남긴다 · bonded_faces = 결합 있는 면만 (ub 칸 = N/A · 면 0 이면 분포 칸만 N/A).
    """
    if bin_ not in ORIENT_BINS or population not in ("inner", "boundary") or rows not in ("all_faces", "bonded_faces"):
        raise WeakBoundaryError("bad_row_key", f"{bin_} · {population} · {rows}")
    sel = [r for r in records if r.face.population == population and bin_ in ("all", r.orient_bin)]
    use = sel if rows == "all_faces" else [r for r in sel if r.bonds]
    out = dict.fromkeys(DIST_COLUMNS, NA)
    A = sum((r.area for r in use), Fraction(0))
    out.update(n_face=str(len(use)), A_face_um2=canon(float(A)), n_face_bonded=str(sum(1 for r in sel if r.bonds)),
               n_face_phi_gt1=str(sum(1 for r in use if r.phi > 1.0)), n_face_multi_bond=str(sum(1 for r in use if len(r.bonds) > 1)),
               q_flags="", qa_flags="")
    why = []
    if use:
        W, areas, qf, qaf = exact(W_Jm2), [r.area for r in use], [], []
        for name, unit, vals, val in (("phi", "", [r.key for r in use], lambda q: math.pi * float(q)),
                                      ("sigma_face", "_MPa", [r.capacity for r in use], float),
                                      ("G_face", "_Jm2", [r.key for r in use], lambda q: math.pi * float(W * q))):
            for tag, qs, sink in (("", count_quantiles(vals), qf), ("_aw", area_quantiles(vals, areas), qaf)):
                for k in QUANTILES:
                    out[f"{name}{tag}_p{k}{unit}"] = canon(val(qs[k].exact))
                    sink.extend(f"{name}{tag}_p{k}={f}" for f in qs[k].flags)
        out["q_flags"], out["qa_flags"] = ";".join(qf), ";".join(qaf)
        disks = [r.key * r.area for r in use]                  # Σ a_used² (면마다)
        out["phi_area_total"] = canon(math.pi * float(sum(disks, Fraction(0)) / A))
        out["phi_area_total_cap1"] = canon(math.fsum(min(math.pi * float(d), float(a)) for d, a in zip(disks, areas)) / float(A))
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
            out[f"ub_{c}_area_frac"] = canon(float(sum(ub, Fraction(0)) / A))
    out["dist_na_reason"] = ";".join(why)
    return out


def table_rows(run: Run, state: str, face_list_ref: str = NA, recs: Optional[List[FaceRecord]] = None) -> List[Dict[str, str]]:
    """런 × 상태 하나의 표 (방위 4 × 집단 2 × 행 둘 = 16 줄).  S3 = 대조 칸 (report_only · S4 칸은 N/A)."""
    recs, q = recs or face_records(run, state), run.qual.get(state, {})
    where = {r.face.face_id: r for r in recs}
    out = []
    for bin_ in ORIENT_BINS:
        for pop in ("inner", "boundary"):
            mine = [b for b in run.bonds if where[b.face_id].face.population == pop and bin_ in ("all", where[b.face_id].orient_bin)]
            brk = {k: str(v) for k, v in break_counts(mine, state).items()}
            if state == "S3":
                brk.update(n_break_S4_interval=NA, n_entry_alive=NA)
            for rows in ("all_faces", "bonded_faces"):
                row = {c: run.keys.get(c, "") for c in RUN_KEYS}
                row.update(state=state, P_op_MPa=P_OP_MPA[state], orient_bin=bin_, population=pop, rows=rows)
                row.update(distribution_row(recs, bin_, pop, rows, run.keys["W_Jm2"]))
                row.update(brk)
                row.update({c: NA if state == "S3" else q.get(c, "") for c in QUAL_COLUMNS})
                row.update(W_basis=W_BASIS, bonding_fraction_basis=BONDING_FRACTION_BASIS, limit_statement=LIMIT_STATEMENT,
                           handover="report_only" if state == "S3" else q.get("handover", ""),
                           na_reason=q.get("na_reason", ""), face_list_ref=face_list_ref)
                out.append(row)
    return out


# ───────────────────────── 6. 넘김 사본 (GO 인 런 × 유지만) ─────────────────────────

COPY_COLUMNS = ("run_id", "arm", "P_fab_MPa", "seed", "W_Jm2", "a_b_rule", "state", "P_op_MPa",
                "face_id", "i", "j", "population", "orient_bin", "A_GB_um2", "n_x", "n_y", "n_z", "c_x_um", "c_y_um", "c_z_um",
                "n_bond_S3", "n_alive", "n_broken_cum", "face_class", "bond_ids", "a_req_um", "a_used_um", "F_rc_nN",
                "phi_f", "sigma_face_MPa", "G_face_Jm2", "W_basis", "bonding_fraction_basis", "limit_statement")
_MAY_BE_BLANK = ("bond_ids", "a_req_um", "a_used_um", "F_rc_nN",                       # 결합 없는 면
                 "q_flags", "qa_flags", "dist_na_reason", "na_reason", "exclusion_reasons")


class HandoverCopy(NamedTuple):
    state: str
    faces_name: str
    faces_csv: bytes
    faces_sha256: str
    table_name: str
    table_csv: bytes
    table_sha256: str


def _csv(columns: Sequence[str], rows: Iterable[Dict[str, str]]) -> bytes:
    """따옴표가 필요 없는 CSV (UTF-8 · LF).  빈칸이면 안 되는 칸이 비었거나 구분 글자가 들어 있으면 거부."""
    lines = [",".join(columns)]
    for row in rows:
        cells = []
        for c in columns:
            v = row.get(c, "")
            if not isinstance(v, str) or re.search(r'[,"\r\n]', v):
                raise WeakBoundaryError("bad_cell", f"{c} = {v!r}")
            if not v and c not in _MAY_BE_BLANK:
                raise WeakBoundaryError("handover_column_missing", c)
            cells.append(v)
        lines.append(",".join(cells))
    return ("\n".join(lines) + "\n").encode("utf-8")


def go_blockers(run: Run, state: str) -> List[str]:
    """`handover` = GO 라고 적혀 있어도 §7-4 조건과 어긋나면 그 사유들.  빈 목록일 때만 넘긴다 (모르는 글자 = 막음)."""
    q = run.qual.get(state, {})
    if state not in STATES[1:] or q.get("handover") != "GO":
        return ["not_GO"]
    out = ["internal_only"] if run.keys.get("arm") not in ("main", "comp_fixed025") else []
    out += [f"handover_column_missing:{c}" for c in QUAL_COLUMNS if c != "exclusion_reasons" and not q.get(c)]
    if q.get("s4_settled") != "yes":
        out.append("S4_not_settled")
    if q.get("force_sign_test") != "pass":
        out.append("force_source_unqualified")
    if q.get("s4_wcheck") not in ("pass", "wcheck_na_breaks", "wcheck_no_pair"):
        out.append("wcheck")
    if q.get("n_excluded_source") != "0":
        out.append("exclusion_source")
    if q.get("n_excluded_geom") != "0" and not q.get("exclusion_reasons"):
        out.append("exclusion_unreported")
    if q.get("frac_excluded_geom_S4_increment") != "0":
        out.append("geom_increment_defect")
    return out


def _copy_rows(run: Run, state: str, recs: Sequence[FaceRecord]) -> Iterable[Dict[str, str]]:
    for r in recs:
        f, live = r.face, r.bonds
        row = {c: run.keys.get(c, "") for c in COPY_COLUMNS[:6]}
        row.update(state=state, P_op_MPa=P_OP_MPA[state], face_id=str(f.face_id), i=str(f.i), j=str(f.j), population=f.population,
                   orient_bin=r.orient_bin, A_GB_um2=canon(f.A_GB_um2), n_bond_S3=str(r.n_bond_S3), n_alive=str(len(live)),
                   n_broken_cum=str(r.n_bond_S3 - len(live)), face_class=r.face_class,
                   bond_ids=";".join(str(b.bond_id) for b in live), a_req_um=";".join(canon(b.a_req_um) for b in live),
                   a_used_um=";".join(canon(b.a_used_um) for b in live), F_rc_nN=";".join(canon(b.F_rc_nN) for b in live),
                   phi_f=canon(r.phi), sigma_face_MPa=canon(r.sigma), G_face_Jm2=canon(r.G),
                   W_basis=W_BASIS, bonding_fraction_basis=BONDING_FRACTION_BASIS, limit_statement=LIMIT_STATEMENT)
        row.update(zip(("n_x", "n_y", "n_z", "c_x_um", "c_y_um", "c_z_um"), map(canon, f.n + f.c)))
        yield row


def handover_copies(run: Run) -> Dict[str, HandoverCopy]:
    """GO 인 유지마다 (면 사본 · 그 유지의 표) 한 벌.  GO 가 아닌 유지는 파일 자체가 없다.

    면 사본에는 그 유지의 값과 S3 에서 고정한 기하 (면 · 넓이 · 법선 · 중심 · S3 결합 수) 만 있다 — 다른 유지의 판독은 없다.
    표의 `face_list_ref` = 면 사본의 이름 + 그 바이트의 sha256 (압축을 푼 CSV).
    """
    if not re.match(r"[A-Za-z0-9_.-]+\Z", run.keys.get("run_id", "")):
        raise WeakBoundaryError("bad_run_id", repr(run.keys.get("run_id")))
    out = {}
    for state in STATES[1:]:
        if run.qual.get(state, {}).get("handover") != "GO":
            continue
        why = go_blockers(run, state)
        if why:
            raise WeakBoundaryError("go_contradicted", " · ".join(why))
        base = f"{run.keys['run_id']}__{state}"
        recs = face_records(run, state)
        faces = _csv(COPY_COLUMNS, _copy_rows(run, state, recs))
        fsha = hashlib.sha256(faces).hexdigest()
        if read_face_copy(faces, fsha) != recs:                # 내보내기 전에 사본만으로 다시 세어 본다
            raise WeakBoundaryError("copy_does_not_rebuild")
        table = _csv(TABLE_COLUMNS, table_rows(run, state, f"{base}__faces.csv:sha256={fsha}", recs))
        out[state] = HandoverCopy(state, f"{base}__faces.csv", faces, fsha, f"{base}__table.csv", table,
                                  hashlib.sha256(table).hexdigest())
    return out


def read_face_copy(data: bytes, sha256: str) -> List[FaceRecord]:
    """면 사본 하나만으로 다시 센다: 해시 → 열 → 줄마다 목록에서 φ_f · σ_face · G_face 를 다시 세어 적힌 글자와 같은지 본다."""
    if hashlib.sha256(data).hexdigest() != sha256:
        raise WeakBoundaryError("face_list_hash_mismatch")
    lines = data.decode("utf-8").split("\n")
    if lines[0] != ",".join(COPY_COLUMNS) or lines[-1] != "":
        raise WeakBoundaryError("face_list_columns")
    out = []
    for text in lines[1:-1]:
        cells = text.split(",")
        if len(cells) != len(COPY_COLUMNS):
            raise WeakBoundaryError("face_list_columns", text[:80])
        c = dict(zip(COPY_COLUMNS, cells))
        lists = [c[k].split(";") if c[k] else [] for k in ("bond_ids", "a_req_um", "a_used_um", "F_rc_nN")]
        fid, n0, dead = int(c["face_id"]), int(c["n_bond_S3"]), int(c["n_broken_cum"])
        if {len(x) for x in lists} != {int(c["n_alive"])} or n0 != int(c["n_alive"]) + dead:
            raise WeakBoundaryError("bond_list_collapsed", f"면 {fid}")
        live = [Bond(int(b), fid, a, u, f) for b, a, u, f in zip(*lists)]
        lost = [Bond(-1 - m, fid, "1", "1", "1", "hold_2p5") for m in range(dead)]          # 자리만 (값은 쓰이지 않는다)
        s3 = c["face_class"] if c["face_class"] in ("pore_nbr", "geo_only") else "bonded"
        face = Face(fid, int(c["i"]), int(c["j"]), c["A_GB_um2"], (c["n_x"], c["n_y"], c["n_z"]),
                    (c["c_x_um"], c["c_y_um"], c["c_z_um"]), c["population"], s3)
        r = face_record(face, live + lost, c["state"], c["W_Jm2"])
        if (canon(r.phi), canon(r.sigma), canon(r.G), r.face_class, r.orient_bin) != (
                c["phi_f"], c["sigma_face_MPa"], c["G_face_Jm2"], c["face_class"], c["orient_bin"]):
            raise WeakBoundaryError("face_value_mismatch", f"면 {fid}")
        out.append(r)
    return out


# ───────────────────────── 7. 짝 점검 · 부호 (등록 문장의 작은 규칙) ─────────────────────────

COMPONENTS = ("Fn", "Fs", "taub", "taut")


def wcheck_status(pairs: Sequence[Dict[str, str]], n_W: int = 3, same_setup: bool = True) -> Tuple[str, str, str]:
    """침대 하나의 W 점검 → (s4_wcheck, s4_wcheck_components, 주 산출 처분 'ok' · 'N/A' · 'HOLD').

    pairs = 두 런 모두 파단 0 인 짝마다 {성분: 'pass' · 'exceed' · 'na' · 'nonfinite'}.
    차례 = 기술 중지 → 짝 없음 → 넘음 → 법선을 못 견줌 → 네 항 · 법선만.  `normal_only` 는 법선 통과가 전제다.
    """
    if any(set(p) != set(COMPONENTS) or set(p.values()) - {"pass", "exceed", "na", "nonfinite"} for p in pairs):
        raise WeakBoundaryError("bad_wcheck_input")
    seen = {c: {p[c] for p in pairs} for c in COMPONENTS}
    if not same_setup or any("nonfinite" in s for s in seen.values()):
        return "wcheck_tech_hold", "na", "HOLD"
    if n_W < 2:
        return "wcheck_no_pair", "na", "ok"
    if not pairs:
        return "wcheck_na_breaks", "na", "ok"
    partial = "four" if not any("na" in s for s in seen.values()) else "normal_na" if "na" in seen["Fn"] else "normal_only"
    if any("exceed" in s for s in seen.values()):
        return "fail", partial, "HOLD"
    if partial == "normal_na":
        return "wcheck_normal_na", partial, "N/A"
    return "pass", partial, "ok"


def k_sc_tf(F_n: float, t_f: float, A_GB: float) -> float:
    """t_f 기준 하중 집중의 정의식 F_n / (t_f A_GB) — 인장 · 압축 두 행 모두 F_n 과 t_f 의 부호가 같아 양수다."""
    if F_n * t_f <= 0:
        raise WeakBoundaryError("sign_mismatch")
    return F_n / (t_f * A_GB)


def k_sc_tf_from_abs(k_sc_abs: float, P_op: float, t_f: float) -> float:
    """(나) 의 양의 값 |F_n| / (P_op A_GB) 에서 옮길 때 = k × P_op / |t_f| (v6 의 P_op / t_f 는 압축에서 부호가 뒤집힌다)."""
    return k_sc_abs * P_op / abs(t_f)


if __name__ == "__main__":
    if "--selftest" not in sys.argv:
        sys.exit("쓰는 법: --selftest (시험 = scripts/test_req04_weak_boundary.py)")
    import unittest

    import test_req04_weak_boundary as _t
    sys.exit(0 if unittest.main(module=_t, argv=[sys.argv[0]], exit=False).result.wasSuccessful() else 1)
