#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""펠릿 v8 제안 — 눌린 침대의 입계 면: 반지름이 저마다 다른 구의 Laguerre 면 (x · y 주기 · 위아래는 판) 과, 접촉 원이 그 면 안에 든 넓이.

표준 라이브러리만 쓴다.  봉인한 면적 도구 (`req04_area_ratio.py`) 는 크기가 같은 구만 다룬다 — 같은 크기에서는 두 도구가 같은 면을 낸다 (시험).

- 면 = 두 구에서 잰 멱거리 |x − x_i|² − R_i² 가 같은 평면 가운데 다른 어느 구보다도 가까운 부분.  두 구가 겹치면 그 평면은 겹침 원이 놓인 바로 그 평면이다.
- 면 하나 = 다각형 하나.  다각형의 좌표 원점 = 두 중심을 잇는 선이 면을 뚫는 자리 = 접촉 원의 중심.
- 빠뜨린 이웃이 없음을 칸마다 확인한다: 칸의 가장 먼 꼭짓점보다 바깥의 구만 안 본 것이 아니면 찾는 거리를 늘려 다시 한다.
"""
from __future__ import annotations

import math
from typing import Dict, List, NamedTuple, Sequence, Tuple

REACH_MAX = 10.0                                               # µm — 이웃을 찾는 거리의 끝.  이보다 먼 이웃이 있어야 닫히는 칸은 눌린 침대가 아니다
AREA_FLOOR = 1.0e-12                                           # µm² — 꼭짓점에서 스치기만 한 '면' (반올림 크기) 은 면으로 치지 않는다


class FacesError(ValueError):
    """입력이 꼴이 아니거나 면을 닫지 못했다."""


class Face(NamedTuple):
    i: int                                                     # i < j
    j: int
    area: float                                                # µm²
    n: Tuple[float, float, float]                              # 단위 법선 i → j
    c: Tuple[float, float, float]                              # 면의 무게중심 (i 쪽 상자 기준)
    d: float                                                   # 두 중심 거리
    h: float                                                   # i 의 중심에서 면까지 (중심이 면을 넘어가 있으면 음수)
    poly: Tuple[Tuple[float, float], ...]                      # 면 안의 좌표 (원점 = 접촉 원의 중심)


class Cells(NamedTuple):
    faces: List[Face]
    volume: Dict[int, float]
    plate: Dict[int, Tuple[float, float]]                      # 입자 → (아래 판, 위 판) 에 닿은 넓이
    checks: Dict[str, float]


def _clip(poly: List[Tuple[float, float]], a: float, b: float, c: float) -> List[Tuple[float, float]]:
    """볼록 다각형에서 a s + b t ≤ c 인 쪽만 남긴다."""
    out = []
    ps, pt = poly[-1]
    fp = a * ps + b * pt - c
    for s, t in poly:
        f = a * s + b * t - c
        if fp * f < 0.0:
            x = fp / (fp - f)
            out.append((ps + (s - ps) * x, pt + (t - pt) * x))
        if f <= 0.0:
            out.append((s, t))
        ps, pt, fp = s, t, f
    return out


def _area_centre(poly: Sequence[Tuple[float, float]]) -> Tuple[float, float, float]:
    A = cs = ct = 0.0
    s0, t0 = poly[0]
    for (a, b), (c, d) in zip(poly[1:], poly[2:]):             # 첫 꼭짓점에서 부채꼴로 (큰 좌표끼리의 뺄셈을 피한다)
        w = (a - s0) * (d - t0) - (c - s0) * (b - t0)
        A += w
        cs += w * (a + c - 2.0 * s0)
        ct += w * (b + d - 2.0 * t0)
    return (0.5 * abs(A), s0 + cs / (3.0 * A), t0 + ct / (3.0 * A)) if A else (0.0, s0, t0)


def _basis(n):
    x = (1.0, 0.0, 0.0) if abs(n[0]) < 0.9 else (0.0, 1.0, 0.0)
    u = (n[1] * x[2] - n[2] * x[1], n[2] * x[0] - n[0] * x[2], n[0] * x[1] - n[1] * x[0])
    q = math.sqrt(u[0] ** 2 + u[1] ** 2 + u[2] ** 2)
    u = (u[0] / q, u[1] / q, u[2] / q)
    return u, (n[1] * u[2] - n[2] * u[1], n[2] * u[0] - n[0] * u[2], n[0] * u[1] - n[1] * u[0])


def _check(spheres, L: float, H: float) -> None:
    if len(spheres) < 2 or not (math.isfinite(L) and math.isfinite(H) and L > 0 and H > 0):
        raise FacesError("구가 둘보다 적거나 상자가 꼴이 아니다")
    for i, p in spheres.items():
        if len(p) != 4 or not all(isinstance(x, float) and math.isfinite(x) for x in p) or p[3] <= 0.0 or not 0.0 <= p[2] <= H:
            raise FacesError(f"구 {i} 의 자리나 반지름이 꼴이 아니다")


def _neighbours(spheres, L: float, reach: float):
    """입자마다 reach 안의 모든 이웃 (주기 상마다 따로): (면까지의 거리 h, 중심 거리 d, 번호, 벡터, 반지름) — 가까운 면부터."""
    s = 1.0
    grid: Dict[Tuple[int, int, int], list] = {}
    k = int(math.ceil(reach / L))
    for j, (x, y, z, R) in spheres.items():
        x, y = x % L, y % L
        for a in range(-k, k + 1):
            for b in range(-k, k + 1):
                X, Y = x + a * L, y + b * L
                if -reach <= X <= L + reach and -reach <= Y <= L + reach:
                    grid.setdefault((math.floor(X / s), math.floor(Y / s), math.floor(z / s)), []).append((X, Y, z, R, j, a, b))
    m = int(math.ceil(reach / s))
    out = {}
    for i, (x, y, z, R) in spheres.items():
        x, y = x % L, y % L
        g = (math.floor(x / s), math.floor(y / s), math.floor(z / s))
        found = []
        for a in range(-m, m + 1):
            for b in range(-m, m + 1):
                for c in range(-m, m + 1):
                    for X, Y, Z, S, j, sx, sy in grid.get((g[0] + a, g[1] + b, g[2] + c), ()):
                        if j == i and sx == 0 and sy == 0:
                            continue
                        v = (X - x, Y - y, Z - z)
                        d2 = v[0] * v[0] + v[1] * v[1] + v[2] * v[2]
                        if d2 <= reach * reach:
                            if d2 < 1.0e-12:
                                raise FacesError(f"두 구의 중심이 같다: {i} · {j}")
                            d = math.sqrt(d2)
                            found.append(((d2 + R * R - S * S) / (2.0 * d), d, j, v, S))
        found.sort(key=lambda q: q[0])
        out[i] = found
    return out


def _polygon(near, skip, Ri: float, base, u, v, first) -> List[Tuple[float, float]]:
    """x_i + base + s u + t v 평면 위에서 i 의 칸에 드는 다각형.  first = 판이 거는 반평면들."""
    B = 1.0e3
    poly = [(-B, -B), (B, -B), (B, B), (-B, B)]
    for a, b, c in first:
        poly = _clip(poly, a, b, c)
        if len(poly) < 3:
            return []
    off = base[0] ** 2 + base[1] ** 2 + base[2] ** 2
    far = 2.0 * B * B
    for h, _d, _j, r, S in near:
        if r is skip:
            continue
        if h > 0.0 and h * h >= off + far:                     # 이 뒤의 면은 다각형의 어느 점에도 닿지 못한다 (base 는 면에 수직이라 가장 먼 점까지 = √(off + far))
            break
        a, b = 2.0 * (r[0] * u[0] + r[1] * u[1] + r[2] * u[2]), 2.0 * (r[0] * v[0] + r[1] * v[1] + r[2] * v[2])
        c = r[0] * r[0] + r[1] * r[1] + r[2] * r[2] - S * S + Ri * Ri - 2.0 * (r[0] * base[0] + r[1] * base[1] + r[2] * base[2])
        poly = _clip(poly, a, b, c)
        if len(poly) < 3:
            return []
        far = max(s * s + t * t for s, t in poly)
    return poly


def tessellate(spheres: Dict[int, Tuple[float, float, float, float]], L: float, H: float, reach: float = 2.5) -> Cells:
    """구 {번호: (x, y, z, R)} → 면 · 칸 부피 · 판에 닿은 넓이 · 닫힘 점검."""
    _check(spheres, L, H)
    while reach <= REACH_MAX:
        got = _try(spheres, L, H, reach)
        if got is not None:
            return got
        reach *= 1.4
    raise FacesError(f"{REACH_MAX:g} µm 안의 이웃만으로 닫히지 않는 칸이 있다 — 구가 너무 성기거나 자리가 잘못됐다")


def _try(spheres, L: float, H: float, reach: float):
    near = _neighbours(spheres, L, reach)
    big = max(p[3] for p in spheres.values())
    radius = dict.fromkeys(spheres, 0.0)                       # 칸의 가장 먼 꼭짓점까지 (제곱)
    volume, plate = dict.fromkeys(spheres, 0.0), {}
    total = {i: [0.0, 0.0, 0.0, 0.0] for i in spheres}         # Σ A n 세 성분 · Σ A
    faces: List[Face] = []
    for i, (x, y, z, Ri) in spheres.items():
        x, y = x % L, y % L
        ends = []
        for base, down in (((0.0, 0.0, -z), True), ((0.0, 0.0, H - z), False)):
            poly = _polygon(near[i], None, Ri, base, (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), ())
            A = _area_centre(poly)[0] if poly else 0.0
            ends.append(A if A > AREA_FLOOR else 0.0)
            if A > 0.0:
                radius[i] = max(radius[i], max(s * s + t * t for s, t in poly) + base[2] ** 2)
                volume[i] += A * abs(base[2]) / 3.0
                total[i][2] += -A if down else A
                total[i][3] += A
        plate[i] = (ends[0], ends[1])
        for h, d, j, r, Rj in near[i]:
            if j < i:
                continue
            n = (r[0] / d, r[1] / d, r[2] / d)
            u, v = _basis(n)
            base = (h * n[0], h * n[1], h * n[2])
            first = ((-u[2], -v[2], z + base[2]), (u[2], v[2], H - z - base[2]))
            poly = _polygon(near[i], r, Ri, base, u, v, first)
            if not poly:
                continue
            A, cs, ct = _area_centre(poly)
            if A <= 0.0:
                continue
            if j == i:
                raise FacesError(f"구 {i} 가 자기 주기 상과 맞닿는다 — 상자가 너무 작다")
            far = max(s * s + t * t for s, t in poly)
            radius[i], radius[j] = max(radius[i], far + h * h), max(radius[j], far + (d - h) ** 2)
            volume[i] += A * h / 3.0
            volume[j] += A * (d - h) / 3.0
            for k in range(3):
                total[i][k] += A * n[k]
                total[j][k] -= A * n[k]
            total[i][3] += A
            total[j][3] += A
            if A > AREA_FLOOR:
                faces.append(Face(i, j, A, n, tuple((x, y, z)[k] + base[k] + cs * u[k] + ct * v[k] for k in range(3)), d, h, tuple(poly)))
    for i, p in spheres.items():                               # 안 본 구 (중심 거리 > reach) 의 면은 이 거리보다 멀다 → 칸 전체가 그 안에 있어야 빠뜨린 것이 없다
        if math.sqrt(radius[i]) > (reach * reach + p[3] ** 2 - big * big) / (2.0 * reach):
            return None
    seen = set()
    for f in faces:
        if (f.i, f.j) in seen:
            raise FacesError(f"한 쌍이 주기 상 둘로 맞닿는다: {f.i} · {f.j} — 상자가 너무 작다")
        seen.add((f.i, f.j))
    box = L * L * H
    checks = {"volume_closure": abs(math.fsum(volume.values()) - box) / box,
              "cell_closure_max": max((max(abs(x) for x in t[:3]) / t[3] for t in total.values() if t[3] > 0.0), default=0.0),
              "plate_area_closure": max(abs(math.fsum(p[k] for p in plate.values()) / (L * L) - 1.0) for k in (0, 1)),
              "n_empty_cells": sum(1 for t in total.values() if t[3] == 0.0), "n_faces": len(faces), "reach_um": reach}
    faces.sort(key=lambda f: (f.i, f.j))
    return Cells(faces, volume, plate, checks)


def cut_plane(cells: Cells, spheres: Dict[int, Tuple[float, float, float, float]], z: float, L: float) -> float:
    """높이 z 에서 자른 두 무리 (중심이 아래 · 위) 를 가르는 면들의 투영 넓이 ÷ 상자 바닥 = 꼭 1 이어야 한다 (면이 하나라도 빠지면 어긋난다)."""
    below = {i for i, p in spheres.items() if p[2] < z}
    out = [f.area * f.n[2] * (1.0 if f.i in below else -1.0) for f in cells.faces if (f.i in below) != (f.j in below)]
    out += [cells.plate[i][1] if i in below else cells.plate[i][0] for i in spheres]
    return math.fsum(out) / (L * L)


def _slice(r: float, ax: float, ay: float, bx: float, by: float) -> float:
    """삼각형 (원점 · a · b) 과 원 (원점 · 반지름 r) 의 겹친 넓이 (부호 있음)."""
    def pie(px, py, qx, qy):
        return 0.5 * r * r * math.atan2(px * qy - py * qx, px * qx + py * qy)
    ina, inb = ax * ax + ay * ay <= r * r, bx * bx + by * by <= r * r
    if ina and inb:
        return 0.5 * (ax * by - ay * bx)
    dx, dy = bx - ax, by - ay
    A, B, C = dx * dx + dy * dy, ax * dx + ay * dy, ax * ax + ay * ay - r * r
    D = B * B - A * C
    if A == 0.0 or D <= 0.0:
        return pie(ax, ay, bx, by)
    q = math.sqrt(D)
    t1, t2 = (-B - q) / A, (-B + q) / A
    p1, p2 = (ax + t1 * dx, ay + t1 * dy), (ax + t2 * dx, ay + t2 * dy)
    if ina:
        return 0.5 * (ax * p2[1] - ay * p2[0]) + pie(p2[0], p2[1], bx, by)
    if inb:
        return pie(ax, ay, p1[0], p1[1]) + 0.5 * (p1[0] * by - p1[1] * bx)
    if t1 >= 1.0 or t2 <= 0.0:
        return pie(ax, ay, bx, by)
    return pie(ax, ay, p1[0], p1[1]) + 0.5 * (p1[0] * p2[1] - p1[1] * p2[0]) + pie(p2[0], p2[1], bx, by)


def _beside(poly: Sequence[Tuple[float, float]], r: float) -> bool:
    """원의 중심이 다각형 밖이고 모든 변이 반지름 이상 떨어져 있나 (맞닿기만 한 것도 그렇다)."""
    sides = set()
    for (ax, ay), (bx, by) in zip(poly, list(poly[1:]) + [poly[0]]):
        dx, dy = bx - ax, by - ay
        q = dx * dx + dy * dy
        t = min(1.0, max(0.0, -(ax * dx + ay * dy) / q)) if q > 0.0 else 0.0
        if (ax + t * dx) ** 2 + (ay + t * dy) ** 2 < r * r:
            return False
        turn = ax * by - ay * bx
        if turn != 0.0:
            sides.add(turn > 0.0)
    return len(sides) == 2                                     # 중심이 안이면 모든 변을 한쪽으로 돈다


def circle_inside(poly: Sequence[Tuple[float, float]], r: float) -> float:
    """원 (중심 = 원점 · 반지름 r) 가운데 볼록 다각형 안에 든 넓이 (정확식).
    원이 면에 닿지 않으면 꼭 0 이다 — 부호 있는 부채꼴의 합은 0 이어야 할 때 10⁻¹⁸ 쯤의 찌꺼기를 남겨, '붙은 면' 으로 잘못 세게 한다."""
    if r <= 0.0 or len(poly) < 3 or _beside(poly, r):
        return 0.0
    return abs(math.fsum(_slice(r, a[0], a[1], b[0], b[1]) for a, b in zip(poly, list(poly[1:]) + [poly[0]])))
