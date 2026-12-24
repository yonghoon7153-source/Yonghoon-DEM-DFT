#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""펠릿 v8 제안 (한 번에 눌러 가며 멈춤마다 입계 면과 접촉 원을 견줌) 의 시험 — LAMMPS 없이.

    python3 scripts/test_req04_v8.py              # 전부
    python3 scripts/test_req04_v8.py --selftest   # 같은 것 (등재 진입점)

입력은 모두 지어낸 것이거나 손으로 푼 답이다.  봉인한 면적 도구와 견주는 시험은 scipy 가 있을 때만 돈다.
"""
from __future__ import annotations

import math
import random
import sys
import tempfile
import types
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))

import req04_f0_runner as R  # noqa: E402
import req04_v8_faces as F  # noqa: E402
import req04_v8_judge as J  # noqa: E402
import req04_v8_press as P  # noqa: E402
import req04_v8_pull as Q  # noqa: E402
import req04_v8_table as T  # noqa: E402
import req04_weak_boundary as wb  # noqa: E402
from test_req04_f0_runner import FakeBed  # noqa: E402

try:
    import numpy as np
    import req04_area_ratio as AR
except ImportError:                                            # 표준 라이브러리만 있는 기계
    np = AR = None


def rel(a, b):
    return abs(a - b) / max(abs(b), 1e-300)


def random_bed(seed, n=130, L=4.8, H=3.4, r=(0.40, 0.55), gap=0.45):
    """서로 너무 가깝지 않은 무작위 구 (반지름이 저마다 다르다)."""
    rng, out = random.Random(seed), {}
    while len(out) < n:
        p = (rng.random() * L, rng.random() * L, 0.25 + rng.random() * (H - 0.5))
        if all(math.dist(R.minimum_image(tuple(p[k] - q[k] for k in range(3)), L, L), (0, 0, 0)) > gap for q in out.values()):
            out[len(out) + 1] = p + (rng.uniform(*r),)
    return out


def columns(R1, R2, z1, z2, a=1.1, n=3):
    """n × n 기둥마다 구 둘 (아래 R1 · 위 R2) — 면의 자리와 부피를 손으로 안다."""
    s = {}
    for i in range(n):
        for j in range(n):
            s[2 * (i * n + j) + 1] = ((i + 0.3) * a, (j + 0.6) * a, z1, R1)
            s[2 * (i * n + j) + 2] = ((i + 0.3) * a, (j + 0.6) * a, z2, R2)
    return s, n * a


class Tessellation(unittest.TestCase):
    def test_unequal_pair_by_hand(self):
        """면은 두 중심의 가운데가 아니라 h = (d² + R₁² − R₂²) / 2d 에 선다 · 넓이 = 기둥 단면 · 부피 = 단면 × 높이."""
        s, L = columns(0.40, 0.55, 0.6, 1.4)
        c = F.tessellate(s, L, 2.2)
        h = (0.64 + 0.16 - 0.3025) / 1.6
        up = [f for f in c.faces if f.j == f.i + 1 and f.i % 2 == 1]
        self.assertEqual(len(up), 9)
        for f in up:
            self.assertAlmostEqual(f.h, h, places=13)
            self.assertAlmostEqual(f.area, 1.21, places=12)
            self.assertAlmostEqual(f.n[2], 1.0, places=14)
            self.assertAlmostEqual(f.c[2], 0.6 + h, places=12)
            self.assertAlmostEqual(c.volume[f.i], 1.21 * (0.6 + h), places=12)
            self.assertAlmostEqual(c.volume[f.j], 1.21 * (2.2 - 0.6 - h), places=12)
        self.assertEqual({round(x[0], 10) for k, x in c.plate.items() if k % 2 == 1}, {1.21})          # 아래 구만 아래 판에
        self.assertEqual({round(x[1], 10) for k, x in c.plate.items() if k % 2 == 1}, {0.0})

    def test_closure_and_cut_planes(self):
        """부피 합 = 상자 · 칸마다 Σ A n = 0 · 어느 높이로 잘라도 투영 넓이의 합이 꼭 1."""
        for seed in (1, 2, 3):
            s = random_bed(seed)
            c = F.tessellate(s, 4.8, 3.4)
            self.assertLess(c.checks["volume_closure"], 1e-12)
            self.assertLess(c.checks["cell_closure_max"], 1e-12)
            self.assertLess(c.checks["plate_area_closure"], 1e-12)
            self.assertEqual(c.checks["n_empty_cells"], 0)
            z = sorted(p[2] for p in s.values())
            for cut in (z[5] + 1e-6, z[20] + 1e-6, 1.7, z[-6] - 1e-6):
                self.assertAlmostEqual(F.cut_plane(c, s, cut, 4.8), 1.0, places=11)
            gone = c._replace(faces=[f for f in c.faces if f != max(c.faces, key=lambda f: f.area * abs(f.n[2]))])      # 면 하나를 빼면 어느 자름면에서든 드러난다
            self.assertGreater(max(abs(F.cut_plane(gone, s, 0.5 * (a + b), 4.8) - 1.0) for a, b in zip(z, z[1:])), 1e-3)

    def test_a_big_sphere_takes_more(self):
        """한 구의 반지름만 키우면 그 칸만 커지고 부피 합은 그대로다."""
        s = random_bed(4)
        a = F.tessellate(s, 4.8, 3.4)
        s2 = dict(s)
        s2[7] = s[7][:3] + (s[7][3] + 0.03,)
        b = F.tessellate(s2, 4.8, 3.4)
        self.assertGreater(b.volume[7], a.volume[7])
        self.assertTrue(all(b.volume[i] <= a.volume[i] + 1e-12 for i in s if i != 7))

    def test_periodic_images(self):
        """x · y 로 통째로 옮겨도 (상자를 넘어 감아도) 면의 넓이가 같다."""
        s = random_bed(5)
        moved = {i: ((p[0] + 1.37) % 4.8, (p[1] + 2.91) % 4.8) + p[2:] for i, p in s.items()}
        a, b = ({(f.i, f.j): f.area for f in F.tessellate(q, 4.8, 3.4).faces} for q in (s, moved))
        self.assertEqual({k for k, x in a.items() if x > 1e-9}, {k for k, x in b.items() if x > 1e-9})
        self.assertLess(max(abs(a[k] - b.get(k, 0.0)) for k in a), 1e-11)

    def test_far_neighbours_are_not_missed(self):
        """큰 빈 곳이 있으면 먼 이웃까지 찾는다: 처음 거리를 아주 짧게 잡아도 같은 답."""
        s = {i: p for i, p in random_bed(6).items() if i % 3}
        a, b = F.tessellate(s, 4.8, 3.4, reach=0.9), F.tessellate(s, 4.8, 3.4, reach=5.0)
        self.assertLess(a.checks["volume_closure"], 1e-12)
        self.assertEqual([(f.i, f.j) for f in a.faces], [(f.i, f.j) for f in b.faces])
        self.assertLess(max(abs(x.area - y.area) for x, y in zip(a.faces, b.faces)), 1e-12)

    @unittest.skipIf(AR is None, "scipy 가 없다")
    def test_equal_spheres_reproduce_the_sealed_tool(self):
        s = {i: p[:3] + (0.5,) for i, p in random_bed(7).items()}
        mine = {(f.i, f.j): f.area for f in F.tessellate(s, 4.8, 3.4).faces if f.area > 1e-9}
        old = AR.tessellate(np.array([s[i][:3] for i in sorted(s)]), 4.8, 4.8, 0.0, 3.4)
        theirs = {(a + 1, b + 1): f["area"] for (a, b), f in old["faces"].items() if f["area"] > 1e-9}
        self.assertEqual(set(mine), set(theirs))
        self.assertLess(max(rel(mine[k], theirs[k]) for k in mine), 1e-9)
        vol = F.tessellate(s, 4.8, 3.4).volume
        self.assertLess(max(rel(vol[i + 1], float(v)) for i, v in enumerate(old["vol_hull"])), 1e-10)

    def test_gives_up_instead_of_grinding(self):
        """이웃을 찾는 거리는 10 µm 까지만 늘린다 — 닫히지 않는 침대에서 끝없이 돌지 않고 말한다."""
        seen, real = [], F._try
        self.addCleanup(setattr, F, "_try", real)
        F._try = lambda s, L, H, reach: seen.append(reach)
        with self.assertRaises(F.FacesError):
            F.tessellate(random_bed(8), 4.8, 3.4)
        self.assertTrue(all(b > a for a, b in zip(seen, seen[1:])) and seen[0] == 2.5 and seen[-1] <= F.REACH_MAX == 10.0)

    def test_bad_input_is_refused(self):
        s = random_bed(8)
        for bad in ({}, {1: s[1]}, {**s, 3: (0.1, 0.1, float("nan"), 0.5)}, {**s, 3: (0.1, 0.1, 1.0, 0.0)}, {**s, 3: (0.1, 0.1, 9.0, 0.5)}, {**s, 3: s[4]}):
            with self.assertRaises(F.FacesError, msg=len(bad)):
                F.tessellate(bad, 4.8, 3.4)


class CircleInFace(unittest.TestCase):
    SQ = ((-1.0, -1.0), (1.0, -1.0), (1.0, 1.0), (-1.0, 1.0))

    def test_closed_forms(self):
        pi = math.pi
        self.assertAlmostEqual(F.circle_inside(self.SQ, 0.7), pi * 0.49, places=13)                   # 원이 면 안에
        self.assertAlmostEqual(F.circle_inside(self.SQ, 1.5), 4.0, places=13)                         # 면이 원 안에
        r = 1.2                                                                                       # 네 변에서 활꼴이 하나씩 잘린다
        seg = r * r * math.acos(1 / r) - math.sqrt(r * r - 1)
        self.assertAlmostEqual(F.circle_inside(self.SQ, r), pi * r * r - 4 * seg, places=12)
        far = tuple((x + 5.0, y) for x, y in self.SQ)                                                 # 원의 중심이 면 밖 · 닿지 않음
        self.assertAlmostEqual(F.circle_inside(far, 1.0), 0.0, places=13)
        half = ((0.0, -3.0), (3.0, -3.0), (3.0, 3.0), (0.0, 3.0))                                     # 변이 중심을 지난다
        self.assertAlmostEqual(F.circle_inside(half, 1.0), pi / 2, places=13)
        self.assertEqual(F.circle_inside(self.SQ, 0.0), 0.0)

    @staticmethod
    def distance(poly):
        """원점에서 다각형의 변까지 가장 짧은 거리 (시험이 따로 센다)."""
        best = math.inf
        for (a, b), (c, d) in zip(poly, list(poly[1:]) + [poly[0]]):
            u, v = c - a, d - b
            t = min(1.0, max(0.0, -(a * u + b * v) / (u * u + v * v)))
            best = min(best, math.hypot(a + t * u, b + t * v))
        return best

    def test_beside_the_face_is_exactly_zero(self):
        """중심이 면 밖이고 변이 모두 반지름 넘게 떨어져 있으면 꼭 0 (반올림 찌꺼기가 남지 않는다) · 변이나 꼭짓점이 맞닿기만 해도 0."""
        faces = F.tessellate(random_bed(9), 4.8, 3.4).faces[:200]
        for k, f in enumerate(faces):
            size = max(math.hypot(*p) for p in f.poly)
            for turn in (0.3, 2.1, 4.4):
                shift = (3.0 * size + 1.0 + 0.01 * k) * math.cos(turn), (3.0 * size + 1.0 + 0.01 * k) * math.sin(turn)
                poly = tuple((x + shift[0], y + shift[1]) for x, y in f.poly)
                d = self.distance(poly)
                for r in (0.05, 0.3, 0.999 * d):
                    self.assertEqual(F.circle_inside(poly, r), 0.0)
                    self.assertEqual(F.circle_inside(poly[::-1], r), 0.0)
        for r in (0.1, 0.4, 0.7):
            self.assertEqual(F.circle_inside(((r, -1.0), (r + 1.0, -1.0), (r + 1.0, 1.0), (r, 1.0)), r), 0.0)            # 변에 맞닿음
            self.assertEqual(F.circle_inside(((r, 0.0), (r + 1.0, -1.0), (r + 2.0, 0.0), (r + 1.0, 1.0)), r), 0.0)       # 꼭짓점에 맞닿음

    def test_a_tiny_real_overlap_is_kept(self):
        """절단값이 없다: 깊이 h 만큼만 들어가도 활꼴의 넓이 (4/3) h √(2 r h) (1 − 3h/20r) 가 나온다."""
        for r in (0.1, 0.4):
            for h, tol in ((1e-3, 1e-5), (1e-6, 1e-6), (1e-9, 2e-2)):
                got = F.circle_inside(((r - h, -1.0), (r + 1.0, -1.0), (r + 1.0, 1.0), (r - h, 1.0)), r)
                want = 4.0 / 3.0 * h * math.sqrt(2.0 * r * h) * (1.0 - 3.0 * h / (20.0 * r))
                self.assertLess(rel(got, want), tol, (r, h))
        inside = ((-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5))                             # 중심이 면 안이면 변이 멀어도 원 전체가 든다
        self.assertAlmostEqual(F.circle_inside(inside, 0.2), math.pi * 0.04, places=15)

    @unittest.skipIf(AR is None, "scipy 가 없다")
    def test_same_as_the_sealed_function(self):
        for f in F.tessellate(random_bed(9), 4.8, 3.4).faces[:150]:
            for r in (0.1, 0.3, 0.5, 0.9):
                self.assertAlmostEqual(F.circle_inside(f.poly, r), AR.circle_polygon_area(r, np.array(f.poly)), places=12)


class Shares(unittest.TestCase):
    def setUp(self):
        self.s, self.L = columns(0.45, 0.55, 0.6, 1.4)
        self.c = F.tessellate(self.s, self.L, 2.2)

    def rows(self, contacts):
        rows, info = T.face_rows(self.c, self.s, contacts)
        return {(r["i"], r["j"]): r for r in rows}, info

    def test_share_by_hand(self):
        """면 (1.21) 안의 원 = π a² / 1.21 · 면보다 큰 원 = 꼭 1 · 힘 없는 쌍 · 면적 0 인 쌍 · 접촉 없는 면 = 0 으로 남는다."""
        pi = math.pi
        got, info = self.rows([(1, 2, 0.8, 5.0, pi * 0.04), (3, 4, 0.8, 5.0, pi * 0.40 ** 2), (5, 6, 0.8, 5.0, 0.0), (7, 8, 0.8, 0.0, pi * 0.04)])
        self.assertAlmostEqual(got[1, 2]["share"], pi * 0.04 / 1.21, places=12)
        self.assertAlmostEqual(got[3, 4]["share"], pi * 0.16 / 1.21, places=12)
        self.assertEqual((got[5, 6]["share"], got[5, 6]["kind"]), (0.0, "force_without_area"))
        self.assertEqual((got[7, 8]["share"], got[7, 8]["kind"]), (0.0, "touch_without_force"))
        self.assertEqual((got[9, 10]["share"], got[9, 10]["kind"]), (0.0, "no_contact"))
        self.assertEqual(len(got), sum(f.area > 0 for f in self.c.faces))
        self.assertEqual((info["n_contact"], info["n_force_without_area"], info["n_touch_without_force"], info["n_contact_without_face"]), (2, 1, 1, 0))
        self.assertFalse(got[1, 2]["wide"])
        self.assertTrue(got[3, 4]["wide"])                                                             # 0.40 / 0.45 > 0.8

    def test_a_gap_is_not_an_open_boundary(self):
        """접촉 없는 면에는 두 구 사이의 틈을 적는다 (닿아 있으면 음수) — 받는 쪽이 기공과 열린 입계를 가를 수 있게."""
        got, _ = self.rows([(1, 2, 0.8, 5.0, 0.1)])
        self.assertAlmostEqual(got[1, 2]["gap_um"], 0.8 - 0.45 - 0.55, places=12)
        side = next(r for (i, j), r in got.items() if i % 2 == 1 and j % 2 == 1)                      # 아래 줄의 옆 이웃: 1.1 떨어져 있다
        self.assertAlmostEqual(side["gap_um"], 1.1 - 0.9, places=12)

    def test_the_part_that_sticks_out_does_not_count(self):
        """면 (0.7 × 0.7) 보다 작지만 네 변을 넘는 원: 몫 = (원 − 활꼴 넷) ÷ 면 — '원 넓이 ÷ 면, 1 에서 자름' 과 다르다."""
        s, L = columns(0.45, 0.55, 0.6, 1.4, a=0.7, n=5)
        r, d = 0.37, 0.35
        cap = r * r * math.acos(d / r) - d * math.sqrt(r * r - d * d)
        rows, _ = T.face_rows(F.tessellate(s, L, 2.2), s, [(1, 2, 0.8, 1.0, math.pi * r * r)])
        got = next(x["share"] for x in rows if (x["i"], x["j"]) == (1, 2))
        self.assertAlmostEqual(got, (math.pi * r * r - 4 * cap) / 0.49, places=11)
        self.assertGreater(math.pi * r * r / 0.49 - got, 0.02)

    def test_two_flags_for_the_disc_law(self):
        """작은 면은 a/R 가 0.8 밑이어도 거의 다 덮인다 — 그것도 원판 식의 범위 밖이라 표지가 따로 있어야 한다."""
        s, L = columns(0.45, 0.55, 0.6, 1.4, a=0.7, n=5)
        rows, _ = T.face_rows(F.tessellate(s, L, 2.2), s, [(1, 2, 0.8, 1.0, math.pi * 0.355 ** 2), (3, 4, 0.8, 1.0, math.pi * 0.2 ** 2)])
        got = {(r["i"], r["j"]): (r["wide"], r["covered"]) for r in rows}
        self.assertEqual((got[1, 2], got[3, 4]), ((False, True), (False, False)))
        line = next(x for x in T.table(rows, (0.28,)) if (x["population"], x["orient"], x["rows"]) == ("boundary", "all", "all"))
        self.assertEqual((line["n_wide"], line["n_covered"]), (0, 1))

    def test_a_contact_beside_its_face_is_not_bonded(self):
        """셋째 구가 끼어들어 접촉 원이 제 면 밖에 놓인 쌍 셋 (Codex 의 배열 · 격자 4 × 4 × 4 에 구 하나): 몫 = 꼭 0 → 붙은 면의 수 · 넓이 · 약한 쪽 분위에 들지 않는다."""
        u = 1.002
        s = {1 + x + 4 * y + 16 * z: ((x + 0.5) * u, (y + 0.5) * u, (z + 0.5) * u, 0.51 if 1 + x + 4 * y + 16 * z in (22, 23) else 0.50) for x in range(4) for y in range(4) for z in range(4)}
        s[65] = (2 * u + 0.02, 1.5 * u + 0.47, 1.5 * u + 0.08, 0.60)
        con = []
        for i in s:
            for j in s:
                if i < j:
                    d = R._norm(R.minimum_image(tuple(s[j][k] - s[i][k] for k in range(3)), 4 * u, 4 * u))
                    if d < s[i][3] + s[j][3]:
                        h = (d * d + s[i][3] ** 2 - s[j][3] ** 2) / (2.0 * d)
                        con.append((i, j, d, 1.0, math.pi * (s[i][3] ** 2 - h * h)))
        cells = F.tessellate(s, 4 * u, 4 * u)
        rows, _ = T.face_rows(cells, s, con)
        self.assertEqual(T.closed(cells, rows)["failed"], [])
        beside = {(r["i"], r["j"]) for r in rows if r["kind"] == "contact_beside_face"}
        self.assertEqual(beside, {(22, 23), (22, 26), (23, 27)})
        self.assertEqual({r["share"] for r in rows if (r["i"], r["j"]) in beside}, {0.0})
        line = next(x for x in T.table(rows, (0.28,)) if (x["population"], x["orient"], x["rows"]) == ("inner", "all", "bonded"))
        self.assertEqual(line["n_face"], 10)
        self.assertAlmostEqual(line["A_face_um2"], 8.97804, places=5)
        self.assertAlmostEqual(line["strength_aw_p10_MPa"], 3.35447, places=5)

    def test_never_above_one(self):
        wide = [f for f in self.c.faces if f.area > 0]
        f = min(wide, key=lambda f: f.area)
        rows, _ = T.face_rows(self.c, self.s, [(f.i, f.j, f.d, 1.0, math.pi * 0.44 ** 2)])
        for r in rows:
            self.assertTrue(0.0 <= r["share"] <= 1.0)
        big, _ = T.face_rows(F.tessellate(random_bed(3), 4.8, 3.4), random_bed(3), [(f.i, f.j, f.d, 1.0, 0.44) for f in F.tessellate(random_bed(3), 4.8, 3.4).faces])
        self.assertEqual(max(r["share"] for r in big), 1.0)

    def test_contact_without_a_face_is_counted(self):
        """닿아 있어도 셋째 구에 가려 면이 없는 쌍은 목록에 넣을 면이 없다 → 수와 넓이를 적는다."""
        _, info = self.rows([(1, 18, 0.8, 1.0, 0.05)])
        self.assertEqual((info["n_contact_without_face"], info["area_contact_without_face_um2"]), (1, 0.05))

    def test_strength_and_energy(self):
        """세기 = 사상의 T(a, W) × 몫 = 원이 다 안에 들면 봉인 모듈의 F_rc ÷ 면 넓이 · 에너지 = W × 몫."""
        a = 0.2
        for W in ("0.11", "0.28", "0.56"):
            F_rc = float(wb.critical_force_nN(repr(a), W))
            self.assertLess(rel(T.disc_strength_MPa(a, float(W)), F_rc / (math.pi * a * a) / 1e3), 1e-9)
            row = {"a_um": a, "share": math.pi * a * a / 1.21}
            G, sigma = T.energy_and_strength(row, float(W))
            self.assertLess(rel(G, float(W) * row["share"]), 1e-15)
            self.assertLess(rel(sigma, F_rc / 1.21 / 1e3), 1e-9)
        self.assertEqual(T.energy_and_strength({"a_um": 0.0, "share": 0.0}, 0.28), (0.0, 0.0))

    def test_bad_contacts_are_refused(self):
        for bad in ([(1, 99, 0.8, 1.0, 0.1)], [(1, 2, 0.8, float("nan"), 0.1)], [(1, 2, 0.8, 1.0, -0.1)], [(2, 1, 0.8, 1.0, 0.1)], [(1, 2, 0.8, 1.0, 0.1)] * 2):
            with self.assertRaises(T.TableError, msg=bad):
                T.face_rows(self.c, self.s, bad)


class Table(unittest.TestCase):
    def setUp(self):
        self.s = random_bed(3)
        self.c = F.tessellate(self.s, 4.8, 3.4)
        rng = random.Random(5)
        self.con = [(f.i, f.j, f.d, 1.0, rng.uniform(0.0, 0.3)) for f in self.c.faces if f.d < self.s[f.i][3] + self.s[f.j][3]]
        self.rows, self.info = T.face_rows(self.c, self.s, self.con)

    def test_quantiles_are_the_sealed_ones(self):
        t = T.table(self.rows, (0.28,))
        for line in t:
            mine = [r for r in self.rows if r["population"] == line["population"] and (line["orient"] == "all" or wb.orient_bin(repr(r["n"][2])) == line["orient"]) and (line["rows"] == "all" or r["share"] > 0)]
            self.assertEqual(line["n_face"], len(mine))
            q = wb.area_quantiles([r["share"] for r in mine], [r["area"] for r in mine])
            for k in wb.QUANTILES:
                self.assertEqual(line[f"share_aw_p{k}"], q[k].value)
            c = wb.count_quantiles([r["share"] for r in mine])
            self.assertEqual(line["share_p50"], c[50].value)
            hard = [T.energy_and_strength(r, 0.28)[1] for r in mine]
            self.assertEqual((line["strength_aw_p50_MPa"], line["strength_p90_MPa"]), (wb.area_quantiles(hard, [r["area"] for r in mine])[50].value, wb.count_quantiles(hard)[90].value))

    def test_a_face_belongs_to_the_plates_from_either_side(self):
        """둘 가운데 어느 쪽이든 판에 닿은 칸이면 그 면은 '판 쪽' 이다."""
        near = {i for i, x in self.c.plate.items() if any(x)}
        first, second = (sum(1 for r in self.rows if (r["i"] in near, r["j"] in near) == k) for k in ((True, False), (False, True)))
        self.assertGreater(min(first, second), 20)
        for r in self.rows:
            self.assertEqual(r["population"], "boundary" if r["i"] in near or r["j"] in near else "inner")

    def test_rows_add_up(self):
        t = [x for x in T.table(self.rows, (0.11, 0.56)) if x["orient"] == "all"]
        for W in (0.11, 0.56):
            n = {(x["population"], x["rows"]): x["n_face"] for x in t if x["W_Jm2"] == W}
            self.assertEqual(n["inner", "all"] + n["boundary", "all"], len(self.rows))
            self.assertEqual(n["inner", "bonded"] + n["boundary", "bonded"], sum(r["share"] > 0 for r in self.rows))
        for x in t:
            if x["rows"] == "all":
                mine = [r for r in self.rows if r["population"] == x["population"]]
                self.assertAlmostEqual(x["open_count_frac"], sum(r["share"] == 0 for r in mine) / len(mine), places=14)
                self.assertAlmostEqual(x["open_area_frac"], sum(r["area"] for r in mine if r["share"] == 0) / sum(r["area"] for r in mine), places=12)
        a, b = ([x for x in t if x["W_Jm2"] == W and x["rows"] == "bonded" and x["population"] == "inner"][0] for W in (0.11, 0.56))
        self.assertLess(rel(b["strength_aw_p50_MPa"] / a["strength_aw_p50_MPa"], math.sqrt(0.56 / 0.11)), 1e-12)             # T ∝ √W
        self.assertEqual(a["share_aw_p50"], b["share_aw_p50"])

    def test_a_lost_contact_is_found(self):
        """겹친 두 구가 접촉 목록에 없으면 목록이 새어 나간 것이다 · 자리와 접촉의 거리가 다르면 서로 다른 순간의 파일이다."""
        self.assertGreater(len(self.con), 100)
        rows, _ = T.face_rows(self.c, self.s, self.con[1:])
        self.assertEqual(T.closed(self.c, rows)["failed"], ["overlaps_are_listed"])
        i, j, d, force, A = self.con[0]
        with self.assertRaises(T.TableError):
            T.face_rows(self.c, self.s, [(i, j, d + 1.0e-6, force, A)] + self.con[1:])

    def test_checks_say_what_is_closed(self):
        ok = T.closed(self.c, self.rows)
        self.assertEqual(ok["failed"], [])
        broken = [dict(r) for r in self.rows]
        broken[3]["share"] = 1.0000001
        self.assertIn("share_between_0_and_1", T.closed(self.c, broken)["failed"])
        self.assertIn("faces_in_table", T.closed(self.c, self.rows[1:])["failed"])
        ghost = [dict(r) for r in self.rows]
        next(r for r in ghost if r["kind"] == "no_contact")["share"] = 0.1
        self.assertIn("nothing_without_a_contact", T.closed(self.c, ghost)["failed"])


class Pressing(unittest.TestCase):
    def test_stops_and_speeds(self):
        """10 MPa 까지 0.2 m/s · 그 위 0.5 m/s · 멈춤은 오르는 차례로만."""
        self.assertEqual(P.plan((10, 100, 400)), [(10, 0.2), (100, 0.5), (400, 0.5)])
        self.assertEqual(P.plan((10, 30, 100, 200, 300, 400)), [(10, 0.2), (30, 0.5), (100, 0.5), (200, 0.5), (300, 0.5), (400, 0.5)])
        for bad in ((), (100, 10), (10, 10), (0, 10), (10, float("nan"))):
            with self.assertRaises(R.Refuse, msg=bad):
                P.plan(bad)

    def test_one_way_press_through_the_stops(self):
        """멈춤마다 등록 유지 · 그 끝에서 한 번 적고 · 판은 등록 속도를 넘지 않으며 · 제하가 없다."""
        bed, seen = FakeBed(C=3000.0, dt=2.0e-5), []
        num = dict(R.registered_numbers(), hold_S1_steps=2000)
        out = P.press_through(bed, P.plan((10, 100, 400)), num, 15448.0, 10 ** 7, lambda target, hold: seen.append((target, bed.state.step, bed.state.P_top_MPa)))
        self.assertEqual([s[0] for s in seen], [10, 100, 400])
        for (target, step, p), h in zip(seen, out["holds"]):
            self.assertEqual((h["n_records"], h["end_step"]), (21, step))
            self.assertTrue(0.995 * target <= h["P_min_MPa"] and h["P_max_MPa"] <= 1.01 * target)
        self.assertGreaterEqual(min(v for _, v, _ in bed.moves), -0.5)
        first = [v for step, v, _ in bed.moves if step <= seen[0][1]]
        self.assertGreaterEqual(min(first), -0.2)
        self.assertGreater(seen[0][2], 9.9)
        heights = [r["H_um"] for r in out["rows"]]
        self.assertLess(max(b - a for a, b in zip(heights, heights[1:])), 1e-3)

    def test_a_dip_right_after_the_start_does_not_void_a_bed(self):
        """세기 시작은 목표압의 ±0.5 % 에 처음 든 기록 — 바로 다음 기록이 0.4 % 내려앉아도 ±1 % 를 벗어나지 않는다.  ±1 % 에 들자마자 세면 같은 침대가 떨어진다."""
        def in_band(enter):
            hit = {}

            def noise(step):
                if step % 100 == 0 and "at" not in hit and bed.still(bed.H) >= (1.0 - enter) * 100.0:
                    hit["at"] = step
                return -0.4 if hit.get("at") == step - 100 else 0.0
            bed = FakeBed(C=3000.0, dt=2.0e-6, noise=noise)
            keep, P.ENTER = P.ENTER, enter
            try:
                out = P.press_through(bed, [(100, 0.5)], dict(R.registered_numbers(), hold_S1_steps=2000), 15448.0, 10 ** 8, lambda *a: None)
            finally:
                P.ENTER = keep
            self.assertIn("at", hit)
            return out["holds"][0]["in_band"]
        self.assertEqual((P.ENTER, in_band(0.005), in_band(0.01)), (0.005, True, False))

    @staticmethod
    def trace(values, KE=0.0):
        """정한 판 압력을 그대로 내놓는 가짜 침대: 첫 기록 9.95 (유지의 시작) · 그 뒤 values 에 적힌 것 · 나머지 10."""
        def state(step, p):
            return R.BedState(step, 4.0, p, p, (p, p, p), KE, 0.0)
        bed = types.SimpleNamespace(A=1.0, dt=2.0e-5, state=state(0, 9.8), H=4.0)

        def advance(v, n):
            step = bed.state.step + n
            bed.state = state(step, 9.95 if step == 100 else values.get(step, 10.0) if step > 100 else 9.8)
            return bed.state
        bed.advance = advance
        return bed

    def pressed(self, values, KE=0.0):
        """누르는 쪽의 판정 · 파일에서 다시 센 판정기의 판정 · 준 기록과 파일에서 읽은 기록."""
        case, given = P.Case("rehearsal", 65, 4.0, (("x", 777),), (10,), ()), []
        with tempfile.TemporaryDirectory() as t:
            book = R.RecordFile(Path(t) / "records.tsv", R.RECORD_COLUMNS)

            def note(st, row):
                given.append((st.step, st.P_top_MPa, st.KE_fJ))
                book.add(row)
            out = P.press_through(self.trace(values, KE), [(10, 0.2)], P.small_numbers(65, 4.0), P.Z_PLATE, 10 ** 6, lambda *a: None, note)
            book.close()
            text = (Path(t) / "records.tsv").read_text(encoding="utf-8")
        rows = [dict(zip(R.RECORD_COLUMNS, ln.split("\t"))) for ln in text.splitlines()[1:]]
        read = [(int(r["step"]), float(r["P_top_MPa"]), float(r["KE_fJ"])) for r in rows]
        h = out["holds"][0]
        return h["in_band"] and h["quiet"], not J.holds_from_records(text, case, P.numbers_of(case))[10], given, read, h

    def test_records_come_back_to_the_last_digit(self):
        values = {200: 10.100000000000001, 300: 9.9 + 1e-15, 400: 10.0 / 3.0 * 3.0000000000000004, 500: math.pi * 3.2}
        _, _, given, read, _ = self.pressed(values, KE=1.0 / 3.0)
        self.assertEqual(read, given)

    def test_one_rule_for_the_press_and_the_judge(self):
        """±1 % 의 양끝은 안 · 한 자리라도 넘으면 밖 — 누르는 쪽과 판정기가 언제나 같은 말을 한다 (Codex 의 네 값 + 아래 끝)."""
        up, down = 10.0 * (1.0 + 0.01), 10.0 * (1.0 - 0.01)
        for value, want in ((up, True), (math.nextafter(up, 99.0), False), (10.10000000000002, False), (10.10001, False), (down, True), (math.nextafter(down, 0.0), False), (9.89999, False)):
            press, judge, *_ = self.pressed({200: value})
            self.assertEqual((press, judge), (want, want), repr(value))
        self.assertEqual(self.pressed({200: math.nan})[:2], (False, False))                      # 수가 아닌 기록은 받지 않는다
        self.assertEqual(self.pressed({}, KE=math.nan)[:2], (False, False))
        work = self.pressed({})[4]["KE_over_W_last"]                                             # 운동에너지 ÷ 일도 같은 식 · 같은 일
        self.assertEqual(work, 0.0)
        W = 1.0 / self.pressed({}, KE=1.0)[4]["KE_over_W_last"]
        rng = random.Random(8)
        for _ in range(60):
            KE = 1.0e-4 * W * (1.0 + rng.choice((-3, -2, -1, 0, 1, 2, 3)) * 1.2e-16)
            press, judge, *_ = self.pressed({200: 10.0 * (1.01 + rng.choice((-2, -1, 0, 1, 2)) * 1.2e-16)}, KE)
            self.assertEqual(press, judge)
        self.assertEqual([self.pressed({}, k * 1.0e-4 * W)[:2] for k in (0.99, 1.01)], [(True, True), (False, False)])

    def test_registered_beds_wait_for_a_registration(self):
        """v8 은 아직 등록 글이 없다 → 봉인한 시드로는 시작하지 않는다 · 작은 시험은 봉인한 시드 · 등록 압력을 거부한다."""
        with tempfile.TemporaryDirectory() as t:
            for argv in (["bed", "--seed", "100003", "--lmp", "/bin/true", "--out", t + "/x", "--go", "1저자 GO 2026-12-24"],
                         ["small", "--seed", "100003", "--stops", "20,100", "--lmp", "/bin/true", "--out", t + "/x"],
                         ["small", "--seed", "777", "--stops", "20,400", "--n", "2112", "--lmp", "/bin/true", "--out", t + "/x"]):
                with self.assertRaises(R.Refuse, msg=argv):
                    P.run(argv)
                self.assertFalse((Path(t) / "x").exists())

    def test_state_files_come_back_bit_for_bit(self):
        with tempfile.TemporaryDirectory() as t:
            atoms = {1: (0.1, 0.2, 1.0 / 3.0, 0.5), 2: (math.pi / 4, 0.7, 1.1, 0.5000000000000001)}
            con = [(1, 2, 0.9, 12.345678901234567, 0.1)]
            P.write_state(Path(t), 20, atoms, con, {"H_um": 2.0, "P_top_MPa": 20.0})
            a, c, st = P.read_state(Path(t), 20)
            self.assertEqual((a, c, st["H_um"]), (atoms, con, 2.0))
            (Path(t) / "P020_atoms.tsv").write_text("id\n", encoding="utf-8")
            with self.assertRaises(R.Refuse):
                P.read_state(Path(t), 20)


class Pulling(unittest.TestCase):
    """결합한 상태에서 곧장 당기는 점검 (S6 · 있어도 되고 없어도 되는 것)."""

    def test_separated_means_no_path_of_bonds(self):
        bonds = [(1, 2), (2, 3), (3, 4), (4, 5)]
        self.assertTrue(Q.connected(bonds, {1}, {5}))
        self.assertFalse(Q.connected([b for b in bonds if b != (3, 4)], {1}, {5}))
        self.assertTrue(Q.connected(bonds[:2] + [(3, 9), (9, 5)], {1}, {5}))
        self.assertFalse(Q.connected([], {1}, {5}))

    def test_reading_of_the_curve(self):
        """꼭대기가 끝자락에 있으면 꼭대기가 아니다 · 이어져 있으면 '변형 상한' · 끊겼으면 '분리'."""
        up_down = [(k, 1.0 - abs(k - 20) / 20.0, 100 - k) for k in range(41)]
        self.assertEqual(Q.read_curve(up_down, False), {"peak": True, "end": "separated", "bonds_lost_before_peak": 20, "stress_end_over_peak": 0.0})
        self.assertEqual(Q.read_curve(up_down, True)["end"], "strain_limit")
        rising = [(k, float(k), 100) for k in range(41)]
        self.assertFalse(Q.read_curve(rising, True)["peak"])
        held = up_down[:-1] + [(40, 0.02, 60)]                                    # 길은 끊겼는데 힘이 피크의 1 % 넘게 남았다 → '완전 분리' 가 아니다 (등록 6-2)
        self.assertEqual(Q.read_curve(held, False)["end"], "cut_but_loaded")

    def test_events_against_the_record_before(self):
        """첫 파단 · 손상 개시 · 연속 파단면 = 그 사건 바로 앞 기록의 응력 · 사건이 없으면 None."""
        curve = [(0, 0.0, 10), (100, 5.0, 10), (200, 9.0, 8), (300, 4.0, 5)]
        bonds = [(k, k + 1) for k in range(1, 11)]
        events = [(150, 2, 3), (150, 3, 4), (260, 5, 6), (270, 7, 8), (280, 8, 9)]
        got = Q.event_stresses(curve, bonds, events, {1}, {11})
        self.assertEqual(got, {"first": 5.0, "onset": 9.0, "cut": 5.0})           # 5 개째 파단 = 280 걸음 · 줄 하나로 이은 사슬은 첫 파단에서 이미 끊긴다
        self.assertEqual(Q.event_stresses(curve, bonds, [], {1}, {11}), {"first": None, "onset": None, "cut": None})

    def test_registered_rules(self):
        """등록 v7.2 의 S6: 그립 1.0 µm · 변형 0.10 · 75,000 걸음 ÷ 빠르기 · 20 걸음마다 · 배율 0.999–1.001."""
        doc = (R.ROOT / R.REG_DOC).read_text(encoding="utf-8").split("\n")
        for value, line, text in ((Q.GRIP_UM, 207, "1.0 µm"), (Q.STRAIN, 208, "0.10"), (Q.STEPS, 651, "75,000 / rate_scale"), (Q.CTL, 205, "20 걸음마다")):
            self.assertIn(text, doc[line - 1])
        self.assertEqual((Q.GRIP_UM, Q.STRAIN, Q.STEPS, Q.CTL, Q.CLIP), (1.0, 0.10, 75000, 20, (0.999, 1.001)))
        self.assertAlmostEqual(Q.pull_speed(8.0, 5.0e-6, 1.0), 0.10 * 7.0 / (75000 * 5.0e-6), places=9)
        self.assertAlmostEqual(Q.pull_speed(8.0, 5.0e-6, 0.5), 0.5 * Q.pull_speed(8.0, 5.0e-6, 1.0), places=12)


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.argv.remove("--selftest")
    unittest.main()
