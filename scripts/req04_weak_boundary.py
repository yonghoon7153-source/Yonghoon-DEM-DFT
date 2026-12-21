#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""(빨간 시험용 바닥) W_ad 요청문 04 펠릿 등록 v6 의 셈 규칙을 적힌 그대로 옮긴 판 — 다음 커밋이 v7 규칙으로 바꾼다.

  넓이 가중 분위 = v6 지도 §4 의 `q_area` · 수 기준 = 같은 절의 `q_count` · 실수 글자 = `%.15g` (v6 §6-3-6)
  계수 반경 = v6 L307 이 가리킨 트랙 B 러너의 선형 80 구간 (L384–L396 · 클램프 포함) · a_c 는 비양수만 막는다 (v6 O18)
  면 목록 · 넘김 사본 · W 점검 · 부호 · 파단 수 = v6 에는 함수가 없다 (시험이 오류로 남는다)
"""
from __future__ import annotations

from bisect import bisect_right
from fractions import Fraction
from typing import NamedTuple, Optional, Tuple


class WeakBoundaryError(ValueError):
    def __init__(self, reason: str, detail: str = "") -> None:
        self.reason = reason
        super().__init__(f"{reason}: {detail}")


class Quantile(NamedTuple):
    value: Optional[float]
    exact: Optional[Fraction]
    flags: Tuple[str, ...]
    reason: str


class RadiusBins(NamedTuple):
    rule: str
    n_bins: int
    n_types: int
    a_req: Tuple[str, ...]
    a_used: Tuple[str, ...]
    rel_err_max: Fraction
    moved: Tuple[int, ...]


def canon(x) -> str:
    return "%.15g" % float(x)


def exact(x) -> Fraction:
    return Fraction(float(x))


def area_quantiles(values, areas, ks=(10, 50, 90)):
    v, A, out = list(values), [float(a) for a in areas], {}
    for k in ks:
        pairs = sorted(zip(v, range(len(v)), A)); tot = sum(A); c = 0.0      # noqa: E702
        for m, (x, _id, a) in enumerate(pairs, start=1):
            c += a
            if 100.0 * c >= k * tot:
                flags = (("qa_eq_min",) if m == 1 else ()) + (("qa_eq_max",) if m == len(pairs) else ())
                out[k] = Quantile(float(x), exact(x), flags, "")
                break
    return out


def count_quantiles(values, ks=(10, 50, 90)):
    s, out = sorted(float(v) for v in values), {}
    for k in ks:
        n = len(s); i = -(-n * k // 100)                                     # noqa: E702
        out[k] = Quantile(s[i - 1], exact(s[i - 1]), (("q_eq_min",) if i == 1 else ()) + (("q_eq_max",) if i == n else ()), "")
    return out


def linear80_radius_bins(a_req, n_a_bins: int = 80) -> RadiusBins:
    a = [float(x) for x in a_req]
    a_lo, a_hi = max(1e-3, min(a)), min(0.495, max(a))
    stop = a_hi + 1e-9
    step = (stop - a_lo) / n_a_bins
    edges = [k * step + a_lo for k in range(n_a_bins)] + [stop]
    index = [min(max(bisect_right(edges, x) - 1, 0), n_a_bins - 1) for x in a]
    used = [0.5 * (edges[k] + edges[k + 1]) for k in index]
    err = max(abs(exact(u) - exact(x)) / exact(x) for x, u in zip(a, used))
    return RadiusBins("linear80", n_a_bins, len(set(index)), tuple(map(canon, a)), tuple(map(canon, used)), err,
                      tuple(i for i, x in enumerate(a) if x < a_lo or x > stop))


def log_radius_bins(a_req, R_lim, rel_err="0.02") -> RadiusBins:
    if any(float(x) <= 0 for x in a_req):
        raise WeakBoundaryError("ac_nonpositive")
    return linear80_radius_bins(a_req)
