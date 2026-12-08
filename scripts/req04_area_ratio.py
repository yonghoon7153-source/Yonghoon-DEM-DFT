#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""요청문_04 — 트랙 B G-O 기하 캐시에서 A_contact · A_bond · A_GB 와 그 비를 센다.

후처리만이다 (LAMMPS · 시뮬레이션 없음).  방법 문서 = docs/reviews/w_ad_req04_area_ratio_method_20261208.md.

    python3 scripts/req04_area_ratio.py --selftest
    python3 scripts/req04_area_ratio.py go_s101_L12.json go_s202_L12.json ... --out result.json

입력 = `scripts/req03_trackb_pellet_runner.py` 의 기하 캐시 JSON
  positions [x, y, z] (µm) · pairs [i1, j1, r0_um, a_um, nz] (1 부터) · box_final_um (= Lx = Ly, x · y 주기) · lz_bed_um.
  반지름은 모두 R = 0.5 µm (캐시에 반지름 칸이 없다 — 러너의 R_target).

정의 (방법 문서 §2):
  A_contact = π (R² − (r0/2)²)      두 같은 구의 겹침 원 (렌즈 경계 원)
  A_bond    = π a²                  캐시의 a 그대로.  러너는 bond_coeff 에 a 를 80 칸으로 양자화한 칸 가운데 값을
                                    넣는다 (러너 L379–L404) → 그 차이는 `bond_bin_ratio` 로 따로 센다.
  A_GB      = 두 입자 사이 Voronoi 면 (반지름이 같아 Laguerre = Voronoi) · x, y 주기 · z 는 침대 경계면
              (z_lo = 0 · z_hi = lz_bed = 맨 위 구의 꼭대기) 에 거울 상을 둬서 닫는다 → 경계면에 닿는 칸 = '경계 칸'.
  A_bond_in = 결합 원판 ∩ 그 Voronoi 면 (셋째 구가 두 구와 함께 겹치면 원판이 면 밖으로 나갈 수 있다)
  대안 A_GB,surf = ½ (4πR²/Z_b,i + 4πR²/Z_b,j)   입자 표면 몫 · Z_b = 결합 배위수
  자름면 결합 분율 φ_b(z) = Σ_{두 중심이 z 의 양쪽} A_bond (raw) · A_bond |n_z| (proj) · A_bond |n_z|³ (affine) ÷ (Lx Ly)
              raw = 요청 정의 · proj = 결합 축 힘이 자름면에 넘기는 투영 넓이 (모든 결합이 같은 견인일 때 σ = t · φ_proj)
              · affine = 결합 늘음 ∝ n_z² (ν_eff → 0) 일 때 첫 파단 쪽 가중 (σ = T · φ_affine 이 그 어림의 첫 파단)
              짝 = 같은 자름면의 Voronoi 면 투영 합 φ_GB,proj(z) (= 1 이어야 한다 — 검산)

★ 이 침대의 한정 (방법 문서 §6): G-O 기하 침대는 겹친 쌍을 **모두** 결합으로 잇는다 (A_bond = A_contact) →
  결합 분율은 실제 냉간 압착 펠릿의 **상한** 쪽이다 · 제작압이 없는 기하 대리다 · 힘이 없어 응력 집중 계수는 낼 수 없다.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys

import numpy as np
from scipy.spatial import ConvexHull, Voronoi

R_DEFAULT = 0.5
N_A_BINS = 80  # 러너 _write_pellet_data_and_coeffs 의 n_a_bins


# ───────────────────────── 기하 도우미 ─────────────────────────

def _plane_basis(normal: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    n = normal / np.linalg.norm(normal)
    trial = np.array([1.0, 0.0, 0.0]) if abs(n[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
    u = np.cross(n, trial)
    u /= np.linalg.norm(u)
    v = np.cross(n, u)
    return n, u, v


def face_polygon_2d(verts: np.ndarray, normal: np.ndarray, origin: np.ndarray) -> np.ndarray:
    """볼록 면의 꼭짓점 (k×3) 을 면 평면 2 차원 좌표로 · 반시계 순서로 (원점 = origin 의 사영)."""
    _n, u, v = _plane_basis(normal)
    c = verts.mean(axis=0)
    d = verts - c
    ang = np.arctan2(d @ v, d @ u)
    order = np.argsort(ang)
    rel = verts[order] - origin
    return np.column_stack([rel @ u, rel @ v])


def polygon_area_2d(p: np.ndarray) -> float:
    x, y = p[:, 0], p[:, 1]
    return 0.5 * float(abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))))


def _tri_circle_signed(r: float, ax: float, ay: float, bx: float, by: float) -> float:
    """원 (중심 0 · 반지름 r) ∩ 삼각형 (0, A, B) 의 부호 있는 넓이."""
    def cross(px, py, qx, qy):
        return px * qy - py * qx

    def sector(px, py, qx, qy):
        return 0.5 * r * r * math.atan2(cross(px, py, qx, qy), px * qx + py * qy)

    ina = ax * ax + ay * ay <= r * r
    inb = bx * bx + by * by <= r * r
    if ina and inb:
        return 0.5 * cross(ax, ay, bx, by)
    dx, dy = bx - ax, by - ay
    aa = dx * dx + dy * dy
    if aa <= 0.0:
        return 0.0
    bb = 2.0 * (ax * dx + ay * dy)
    cc = ax * ax + ay * ay - r * r
    disc = bb * bb - 4.0 * aa * cc
    if disc <= 0.0:
        return sector(ax, ay, bx, by)
    s = math.sqrt(disc)
    t1 = (-bb - s) / (2.0 * aa)
    t2 = (-bb + s) / (2.0 * aa)
    p1x, p1y = ax + t1 * dx, ay + t1 * dy
    p2x, p2y = ax + t2 * dx, ay + t2 * dy
    if ina:  # 안 → 밖: t2 에서 나간다
        return 0.5 * cross(ax, ay, p2x, p2y) + sector(p2x, p2y, bx, by)
    if inb:  # 밖 → 안: t1 에서 들어온다
        return sector(ax, ay, p1x, p1y) + 0.5 * cross(p1x, p1y, bx, by)
    if 0.0 < t1 < 1.0 and 0.0 < t2 < 1.0:
        return sector(ax, ay, p1x, p1y) + 0.5 * cross(p1x, p1y, p2x, p2y) + sector(p2x, p2y, bx, by)
    return sector(ax, ay, bx, by)


def circle_polygon_area(r: float, poly_rel: np.ndarray) -> float:
    """원 (중심 = 2 차원 원점) ∩ 볼록 다각형 (반시계 꼭짓점, 원 중심 기준 좌표) 의 넓이 (정확식)."""
    tot = 0.0
    k = len(poly_rel)
    for m in range(k):
        ax, ay = poly_rel[m]
        bx, by = poly_rel[(m + 1) % k]
        tot += _tri_circle_signed(r, float(ax), float(ay), float(bx), float(by))
    return abs(tot)


def _safe_div(a: float, b: float) -> float:
    return float(a) / float(b) if b else float("nan")


def _quantiles(x: np.ndarray) -> dict:
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    if x.size == 0:
        return {"n": 0}
    q = np.quantile(x, [0.10, 0.50, 0.90])
    return {"n": int(x.size), "p10": float(q[0]), "median": float(q[1]), "p90": float(q[2]),
            "mean": float(np.mean(x)), "min": float(np.min(x)), "max": float(np.max(x))}


# ───────────────────────── 테셀레이션 ─────────────────────────

def build_points(pos: np.ndarray, Lx: float, Ly: float, z_lo: float, z_hi: float, margin: float):
    """원 점 + x, y 주기 상 (여유 margin 안) + z 경계면 거울 상.  kind: 0 원 · 1 주기 상 · 2 거울 상."""
    n = len(pos)
    pts, own, kind = [pos], [np.arange(n)], [np.zeros(n, int)]
    for sx in (-1, 0, 1):
        for sy in (-1, 0, 1):
            if sx == 0 and sy == 0:
                continue
            q = pos + np.array([sx * Lx, sy * Ly, 0.0])
            m = (q[:, 0] >= -margin) & (q[:, 0] <= Lx + margin) & (q[:, 1] >= -margin) & (q[:, 1] <= Ly + margin)
            pts.append(q[m])
            own.append(np.nonzero(m)[0])
            kind.append(np.ones(int(m.sum()), int))
    P = np.vstack(pts)
    O = np.concatenate(own)
    K = np.concatenate(kind)
    lo = P[:, 2] < z_lo + margin
    hi = P[:, 2] > z_hi - margin
    Plo = P[lo].copy()
    Plo[:, 2] = 2.0 * z_lo - Plo[:, 2]
    Phi = P[hi].copy()
    Phi[:, 2] = 2.0 * z_hi - Phi[:, 2]
    P2 = np.vstack([P, Plo, Phi])
    O2 = np.concatenate([O, O[lo], O[hi]])
    K2 = np.concatenate([K, np.full(int(lo.sum()), 2), np.full(int(hi.sum()), 2)])
    return P2, O2, K2


def tessellate(pos: np.ndarray, Lx: float, Ly: float, z_lo: float, z_hi: float, margin: float = 3.0) -> dict:
    """Voronoi 면 (원 입자 쌍마다 하나) · 경계 칸 · 칸 부피 검산."""
    n = len(pos)
    P2, O2, K2 = build_points(pos, Lx, Ly, z_lo, z_hi, margin)
    vor = Voronoi(P2)
    faces: dict[tuple[int, int], dict] = {}
    boundary_area = np.zeros(n)
    vol_facesum = np.zeros(n)
    n_self_image = 0
    max_other_mirror_area = 0.0
    max_dup_rel = 0.0
    for (p, q), rv in zip(vor.ridge_points, vor.ridge_vertices):
        kp, kq = int(K2[p]), int(K2[q])
        if kp != 0 and kq != 0:
            continue
        if -1 in rv:
            raise RuntimeError("원 입자 칸의 면이 무한대 — margin 을 늘릴 것")
        verts = vor.vertices[rv]
        nvec = P2[q] - P2[p]
        dist = float(np.linalg.norm(nvec))
        mid = 0.5 * (P2[p] + P2[q])
        poly = face_polygon_2d(verts, nvec, mid)
        area = polygon_area_2d(poly)
        for e, ke in ((p, kp), (q, kq)):
            if ke == 0:
                vol_facesum[O2[e]] += area * dist / 6.0
        if kp != 0:
            p, q, kp, kq = q, p, kq, kp
            nvec = -nvec
        ip, iq = int(O2[p]), int(O2[q])
        if kq == 2:
            if iq == ip:
                boundary_area[ip] += area
            else:
                max_other_mirror_area = max(max_other_mirror_area, area)
            continue
        if iq == ip:
            n_self_image += 1
            continue
        key = (min(ip, iq), max(ip, iq))
        nz = float(nvec[2] / dist) * (1.0 if ip < iq else -1.0)
        rec = {"area": area, "dist": dist, "nz": nz, "poly_rel_mid": poly}
        if key in faces:
            a0 = faces[key]["area"]
            max_dup_rel = max(max_dup_rel, abs(a0 - area) / max(a0, 1e-300))
        else:
            faces[key] = rec
    vol_hull = np.zeros(n)
    for i in range(n):
        reg = vor.regions[vor.point_region[i]]
        if -1 in reg or len(reg) == 0:
            raise RuntimeError(f"입자 {i + 1} 의 칸이 닫히지 않았다")
        vol_hull[i] = ConvexHull(vor.vertices[reg]).volume
    box_vol = Lx * Ly * (z_hi - z_lo)
    return {
        "faces": faces,
        "boundary_cell": boundary_area > 1e-12,
        "boundary_area": boundary_area,
        "vol_hull": vol_hull,
        "vol_facesum": vol_facesum,
        "check": {
            "n_points_tessellated": int(len(P2)),
            "box_volume_um3": box_vol,
            "sum_cell_volume_hull_um3": float(vol_hull.sum()),
            "volume_closure_rel": float(abs(vol_hull.sum() - box_vol) / box_vol),
            "max_cell_hull_vs_facesum_rel": float(np.max(np.abs(vol_hull - vol_facesum) / vol_hull)),
            "boundary_plane_area_rel": float(abs(boundary_area.sum() - 2.0 * Lx * Ly) / (2.0 * Lx * Ly)),
            "n_self_image_faces": n_self_image,
            "max_face_area_with_other_mirror_um2": max_other_mirror_area,
            "max_duplicate_face_rel": max_dup_rel,
        },
    }


# ───────────────────────── 쌍 · 자름면 통계 ─────────────────────────

def runner_bond_bin_a(a: np.ndarray, n_bins: int = N_A_BINS) -> np.ndarray:
    """러너 L379–L392 와 같은 칸 나눔 → 쌍마다 LAMMPS bond_coeff 에 들어간 a (칸 가운데)."""
    a_lo = max(1e-3, float(np.min(a)))
    a_hi = min(0.495, float(np.max(a)))
    edges = np.linspace(a_lo, a_hi + 1e-9, n_bins + 1)
    centers = 0.5 * (edges[:-1] + edges[1:])
    bidx = np.clip(np.searchsorted(edges, a, side="right") - 1, 0, n_bins - 1)
    return centers[bidx]


def analyse(pos: np.ndarray, pairs_i: np.ndarray, pairs_j: np.ndarray, r0: np.ndarray, a: np.ndarray,
            Lx: float, Ly: float, z_lo: float, z_hi: float, R: float = R_DEFAULT, margin: float = 3.0,
            dz: float = 0.02, interior_pad: float = 2.0) -> dict:
    n = len(pos)
    tes = tessellate(pos, Lx, Ly, z_lo, z_hi, margin)
    faces, bcell = tes["faces"], tes["boundary_cell"]
    nb = len(pairs_i)

    # 결합 배위수 (대안 면적용)
    zb = np.bincount(pairs_i, minlength=n) + np.bincount(pairs_j, minlength=n)

    A_contact = math.pi * (R * R - 0.25 * r0 * r0)
    A_bond = math.pi * a * a
    a_bin = runner_bond_bin_a(a)
    A_gb = np.full(nb, np.nan)
    A_in = np.full(nb, np.nan)
    interior = np.zeros(nb, bool)
    has_face = np.zeros(nb, bool)
    for k in range(nb):
        i, j = int(pairs_i[k]), int(pairs_j[k])
        f = faces.get((min(i, j), max(i, j)))
        if f is None:
            continue
        has_face[k] = True
        A_gb[k] = f["area"]
        A_in[k] = circle_polygon_area(float(a[k]), f["poly_rel_mid"])
        interior[k] = (not bcell[i]) and (not bcell[j])
    A_surf = 0.5 * (4.0 * math.pi * R * R / np.maximum(zb[pairs_i], 1) + 4.0 * math.pi * R * R / np.maximum(zb[pairs_j], 1))

    # 결합 없는 면 (같은 칸 이웃인데 결합 없음) — 안쪽 면 전체 결합 분율
    bonded_keys = {(min(int(i), int(j)), max(int(i), int(j))) for i, j in zip(pairs_i, pairs_j)}
    face_keys = list(faces.keys())
    f_area = np.array([faces[kk]["area"] for kk in face_keys])
    f_int = np.array([(not bcell[kk[0]]) and (not bcell[kk[1]]) for kk in face_keys])
    f_bonded = np.array([kk in bonded_keys for kk in face_keys])
    pos_face_tol = 1e-9

    def group(mask):
        ratio = A_bond[mask] / A_gb[mask]
        return {
            "n_pairs": int(mask.sum()),
            "A_contact_um2": _quantiles(A_contact[mask]),
            "A_bond_um2": _quantiles(A_bond[mask]),
            "A_GB_um2": _quantiles(A_gb[mask]),
            "A_bond_over_A_GB": _quantiles(ratio),
            "A_contact_over_A_GB": _quantiles(A_contact[mask] / A_gb[mask]),
            "amplification_A_GB_over_A_bond": _quantiles(1.0 / ratio),
            "A_bond_in_face_over_A_GB": _quantiles(A_in[mask] / A_gb[mask]),
            "disc_inside_face_frac": _quantiles(A_in[mask] / A_bond[mask]),
            "n_disc_larger_than_face": int(np.sum(A_bond[mask] > A_gb[mask])),
            "alt_A_bond_over_A_surfshare": _quantiles(A_bond[mask] / A_surf[mask]),
            "alt_amplification_A_surfshare_over_A_bond": _quantiles(A_surf[mask] / A_bond[mask]),
        }

    m_int = has_face & interior
    m_bnd = has_face & ~interior

    # 자름면 (침대 안쪽: 경계면에서 interior_pad 이상)
    zc = np.arange(z_lo + interior_pad, z_hi - interior_pad + 0.5 * dz, dz)
    zi, zj = pos[pairs_i, 2], pos[pairs_j, 2]
    zmin_b, zmax_b = np.minimum(zi, zj), np.maximum(zi, zj)
    nz_b = np.abs(zj - zi) / r0
    fi = np.array([kk[0] for kk in face_keys])
    fj = np.array([kk[1] for kk in face_keys])
    nz_f = np.abs(np.array([faces[kk]["nz"] for kk in face_keys]))
    zmin_f, zmax_f = np.minimum(pos[fi, 2], pos[fj, 2]), np.maximum(pos[fi, 2], pos[fj, 2])
    A_plane = Lx * Ly
    phi_raw, phi_proj, phi_aff, phi_gb, phi_ratio = [], [], [], [], []
    for z in zc:
        mb = (zmin_b < z) & (zmax_b > z)
        mf = (zmin_f < z) & (zmax_f > z)
        s_raw = float(np.sum(A_bond[mb]))
        s_proj = float(np.sum(A_bond[mb] * nz_b[mb]))
        s_aff = float(np.sum(A_bond[mb] * nz_b[mb] ** 3))
        s_gb = float(np.sum(f_area[mf] * nz_f[mf]))
        phi_raw.append(s_raw / A_plane)
        phi_proj.append(s_proj / A_plane)
        phi_aff.append(s_aff / A_plane)
        phi_gb.append(s_gb / A_plane)
        phi_ratio.append(s_proj / s_gb if s_gb > 0 else float("nan"))

    def zstats(v):
        v = np.asarray(v, float)
        return {"mean": float(np.mean(v)), "min": float(np.min(v)), "max": float(np.max(v)),
                "p10": float(np.quantile(v, 0.1)), "p90": float(np.quantile(v, 0.9))}

    return {
        "n_particles": int(n),
        "n_bonds_cache": int(nb),
        "n_r0_ge_2R": int(np.sum(r0 >= 2.0 * R)),
        "max_abs_a_cache_minus_a_contact_um": float(np.max(np.abs(a - np.sqrt(np.maximum(R * R - 0.25 * r0 * r0, 0.0))))),
        "n_bonds_without_voronoi_face": int(np.sum(~has_face)),
        "n_boundary_cells": int(np.sum(bcell)),
        "tessellation_check": tes["check"],
        "bond_bin_ratio_A_LAMMPS_over_A_cache": _quantiles((a_bin[a > 0] / a[a > 0]) ** 2),
        "interior": group(m_int),
        "boundary_involved": group(m_bnd),
        "interior_faces_all": {
            "n_faces": int(f_int.sum()),
            "n_faces_positive_area": int(np.sum(f_int & (f_area > pos_face_tol))),
            "n_faces_bonded": int(np.sum(f_int & f_bonded)),
            "area_frac_of_faces_bonded": _safe_div(np.sum(f_area[f_int & f_bonded]), np.sum(f_area[f_int])),
            "sum_A_bond_over_sum_A_GB_all_faces": _safe_div(np.sum(A_bond[m_int]), np.sum(f_area[f_int])),
            "A_GB_um2_all_faces": _quantiles(f_area[f_int & (f_area > pos_face_tol)]),
            "A_GB_um2_unbonded_faces": _quantiles(f_area[f_int & ~f_bonded & (f_area > pos_face_tol)]),
        },
        "cut_planes": {
            "z_range_um": [float(zc[0]), float(zc[-1])], "dz_um": dz, "n_planes": int(len(zc)),
            "phi_bond_raw": zstats(phi_raw),
            "phi_bond_proj_abs_nz": zstats(phi_proj),
            "phi_bond_affine_nz3": zstats(phi_aff),
            "phi_GB_proj_check_should_be_1": zstats(phi_gb),
            "bond_over_GB_proj_on_plane": zstats(phi_ratio),
        },
    }


def load_geometry(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        raw = f.read()
    g = json.loads(raw)
    pos = np.asarray(g["positions"], float)
    pr = g["pairs"]
    return {
        "pos": pos,
        "i": np.array([p[0] for p in pr], int) - 1,
        "j": np.array([p[1] for p in pr], int) - 1,
        "r0": np.array([p[2] for p in pr], float),
        "a": np.array([p[3] for p in pr], float),
        "Lx": float(g["box_final_um"]), "Ly": float(g["box_final_um"]),
        "z_lo": 0.0, "z_hi": float(g["lz_bed_um"]),
        "meta": {k: g[k] for k in g if k not in ("positions", "pairs")},
        "sha256": hashlib.sha256(raw.encode("utf-8")).hexdigest(),
    }


# ───────────────────────── 자기 시험 ─────────────────────────

def selftest() -> int:
    fails = []

    def chk(name, got, want, tol):
        ok = abs(got - want) <= tol * max(1.0, abs(want))
        print(f"  [{'OK' if ok else 'FAIL'}] {name}: got {got:.12g} want {want:.12g}")
        if not ok:
            fails.append(name)

    print("T1 원 ∩ 다각형 (한 변 2 인 정사각형 · 원 중심 = 사각형 중심)")
    sq = np.array([[-1.0, -1.0], [1.0, -1.0], [1.0, 1.0], [-1.0, 1.0]])
    chk("r 0.5 (원이 안)", circle_polygon_area(0.5, sq), math.pi * 0.25, 1e-12)
    chk("r 1 (내접)", circle_polygon_area(1.0, sq), math.pi, 1e-12)
    chk("r 2 (사각형이 안)", circle_polygon_area(2.0, sq), 4.0, 1e-12)
    r = 1.2
    seg = r * r * math.acos(1.0 / r) - 1.0 * math.sqrt(r * r - 1.0)
    chk("r 1.2 (네 변이 자름)", circle_polygon_area(r, sq), math.pi * r * r - 4.0 * seg, 1e-12)
    off = sq + np.array([1.0, 0.0])  # 원 중심이 왼쪽 변 위 → 반원 몫
    chk("r 0.5 · 중심이 변 위 (반)", circle_polygon_area(0.5, off), 0.5 * math.pi * 0.25, 1e-12)

    print("T2 두 구 (x, y 주기 0.9 · z 로 쌓임 · 면 = 0.81)")
    s, R = 0.9, 0.5
    pos = np.array([[0.45, 0.45, 0.5], [0.45, 0.45, 0.5 + s]])
    z_hi = 0.5 + s + 0.5
    res = analyse(pos, np.array([0]), np.array([1]), np.array([s]), np.array([math.sqrt(R * R - s * s / 4)]),
                  s, s, 0.0, z_hi, R=R, margin=3.0, dz=0.01, interior_pad=0.9)
    tc = res["tessellation_check"]
    chk("부피 닫힘", tc["volume_closure_rel"], 0.0, 1e-12)
    chk("경계면 넓이 = 2 Lx Ly", tc["boundary_plane_area_rel"], 0.0, 1e-12)
    g = res["boundary_involved"]
    chk("A_GB = s²", g["A_GB_um2"]["median"], s * s, 1e-12)
    chk("A_bond / A_GB", g["A_bond_over_A_GB"]["median"], math.pi * (R * R - s * s / 4) / (s * s), 1e-12)
    chk("A_contact = A_bond", g["A_contact_over_A_GB"]["median"], g["A_bond_over_A_GB"]["median"], 1e-12)
    chk("원판 전부 면 안", g["disc_inside_face_frac"]["median"], 1.0, 1e-12)
    cp = res["cut_planes"]
    chk("자름면 φ_raw (가운데 평면)", cp["phi_bond_raw"]["mean"], math.pi * (R * R - s * s / 4) / (s * s), 1e-12)
    chk("자름면 φ_GB,proj = 1", cp["phi_GB_proj_check_should_be_1"]["mean"], 1.0, 1e-12)

    print("T3 세 구 쌓임 (가운데 칸 = 안쪽 · 1–3 면 없음)")
    pos3 = np.array([[0.45, 0.45, 0.5], [0.45, 0.45, 0.5 + s], [0.45, 0.45, 0.5 + 2 * s]])
    a3 = math.sqrt(R * R - s * s / 4)
    res3 = analyse(pos3, np.array([0, 1, 0]), np.array([1, 2, 2]), np.array([s, s, 2 * s]),
                   np.array([a3, a3, 0.0]), s, s, 0.0, 0.5 + 2 * s + 0.5, R=R, margin=3.0, dz=0.01, interior_pad=0.5)
    chk("부피 닫힘", res3["tessellation_check"]["volume_closure_rel"], 0.0, 1e-12)
    chk("경계 칸 수 = 2", res3["n_boundary_cells"], 2, 0)
    chk("면 없는 결합 = 1 (1–3)", res3["n_bonds_without_voronoi_face"], 1, 0)
    chk("면 있는 쌍의 A_GB = s²", res3["boundary_involved"]["A_GB_um2"]["median"], s * s, 1e-12)

    print("T4 FCC 안쪽 면 = (√2/8) a0² (마름모 십이면체) · 부피 닫힘")
    a0 = 1.2
    base = np.array([[0, 0, 0], [0.5, 0.5, 0], [0.5, 0, 0.5], [0, 0.5, 0.5]]) * a0
    pts = []
    for ix in range(3):
        for iy in range(3):
            for iz in range(4):
                pts.append(base + np.array([ix, iy, iz]) * a0)
    P = np.vstack(pts) + np.array([0.0, 0.0, 0.5])
    rng = np.random.default_rng(7)
    P = P + rng.normal(0.0, 1e-7, P.shape)
    L = 3 * a0
    zl, zh = float(P[:, 2].min()) - 0.5, float(P[:, 2].max()) + 0.5
    tes = tessellate(P, L, L, zl, zh, margin=3.0)
    chk("부피 닫힘", tes["check"]["volume_closure_rel"], 0.0, 1e-9)
    chk("칸 부피: 볼록 껍질 ↔ 면 합", tes["check"]["max_cell_hull_vs_facesum_rel"], 0.0, 1e-9)
    want = math.sqrt(2.0) / 8.0 * a0 * a0
    bc = tes["boundary_cell"]
    nn = []
    for (i, j), f in tes["faces"].items():
        if bc[i] or bc[j]:
            continue
        if abs(f["dist"] - a0 / math.sqrt(2.0)) < 1e-4:
            nn.append(f["area"])
    nn = np.array(nn)
    print(f"  안쪽 최근접 면 {nn.size} 개")
    chk("안쪽 최근접 면 넓이 (최대 편차)", float(np.max(np.abs(nn - want))), 0.0, 1e-5)
    if nn.size < 12:
        fails.append("FCC 안쪽 면 수 부족")

    print("T5 양자화 칸 (러너와 같은 식) — 칸 가운데는 칸 안")
    aa = np.linspace(0.01, 0.28, 1001)
    ab = runner_bond_bin_a(aa)
    w = (min(0.495, 0.28) + 1e-9 - max(1e-3, 0.01)) / N_A_BINS
    over = max(0.0, float(np.max(np.abs(ab - aa))) - 0.5 * w)
    chk("|a_bin − a| 가 칸 반폭을 넘는 양", over, 0.0, 1e-12)

    print(f"selftest: {'PASS' if not fails else 'FAIL ' + str(fails)}")
    return 0 if not fails else 1


def main() -> int:
    ap = argparse.ArgumentParser(description="요청문_04 — 기하 캐시의 A_contact · A_bond · A_GB 비 (후처리만)")
    ap.add_argument("geoms", nargs="*", help="기하 캐시 JSON (러너 geometries/go_s*_L*.json)")
    ap.add_argument("--out", help="결과 JSON")
    ap.add_argument("--margin", type=float, default=3.0, help="주기 · 거울 상 여유 (µm)")
    ap.add_argument("--dz", type=float, default=0.02, help="자름면 간격 (µm)")
    ap.add_argument("--interior-pad", type=float, default=2.0, help="자름면: 경계면에서 뗄 거리 (µm)")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        return selftest()
    if not args.geoms:
        ap.error("기하 캐시 JSON 을 하나 이상 주거나 --selftest")
    out = {"tool": "scripts/req04_area_ratio.py", "label": "개발 자료 · 1차 어림 (요청문_04)",
           "margin_um": args.margin, "dz_um": args.dz, "interior_pad_um": args.interior_pad, "beds": {}}
    for path in args.geoms:
        g = load_geometry(path)
        z = g["pos"][:, 2]
        if abs(z.min() - R_DEFAULT) > 1e-9 or abs(z.max() + R_DEFAULT - g["z_hi"]) > 1e-9:
            print(f"⚠ {path}: z 범위가 [R, lz_bed − R] 와 다르다 (min {z.min()}, max {z.max()})")
        res = analyse(g["pos"], g["i"], g["j"], g["r0"], g["a"], g["Lx"], g["Ly"], g["z_lo"], g["z_hi"],
                      margin=args.margin, dz=args.dz, interior_pad=args.interior_pad)
        name = path.rsplit("/", 1)[-1]
        res["input_sha256"] = g["sha256"]
        res["meta"] = g["meta"]
        out["beds"][name] = res
        it = res["interior"]
        print(f"== {name}  N={res['n_particles']}  bonds={res['n_bonds_cache']}  interior pairs={it['n_pairs']}  "
              f"closure={res['tessellation_check']['volume_closure_rel']:.2e}")
        for key in ("A_bond_over_A_GB", "A_contact_over_A_GB", "amplification_A_GB_over_A_bond",
                    "A_bond_in_face_over_A_GB", "alt_A_bond_over_A_surfshare"):
            q = it[key]
            print(f"   {key:40s} p10 {q['p10']:.4f}  median {q['median']:.4f}  p90 {q['p90']:.4f}")
        cp = res["cut_planes"]
        print(f"   phi_bond_raw mean {cp['phi_bond_raw']['mean']:.4f} [{cp['phi_bond_raw']['min']:.4f}, {cp['phi_bond_raw']['max']:.4f}]  "
              f"proj {cp['phi_bond_proj_abs_nz']['mean']:.4f}  GB-proj check {cp['phi_GB_proj_check_should_be_1']['mean']:.4f}")
    if args.out:
        with open(args.out, "w", encoding="utf-8", newline="\n") as f:
            json.dump(out, f, indent=2, ensure_ascii=False)
            f.write("\n")
        print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
