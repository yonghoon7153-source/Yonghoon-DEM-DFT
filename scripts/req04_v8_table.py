#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""펠릿 v8 제안 — 눌린 상태 하나 → 면마다의 결합 몫과 약한 입계 표.

    몫 (share)  = 접촉 원 가운데 그 면 안에 든 넓이 ÷ 면 넓이 — 1 을 넘지 못한다
    에너지       = W × 몫  [J/m²]
    세기         = T(a, W) × 몫  [MPa] · T = 요청 3 사상의 원판 세기 (반지름 a · `map_bpm_bond`)

- 접촉 없는 면 · 힘은 있는데 면적이 0 인 쌍 · 닿았지만 힘이 없는 쌍은 몫 0 으로 목록에 남는다.  줄마다 두 구 사이의 틈 (gap_um · 닿으면 음수) 을 적는다 —
  틈이 양수인 면은 '결합 안 된 입계' 가 아니라 기공을 사이에 둔 이웃이다 (봉인 모듈의 pore_nbr 와 같은 구분).
- 원판 세기는 알갱이보다도 면보다도 훨씬 작은 원판의 식이다 → 표지 둘: wide = a ÷ (작은 구의 반지름) > 0.8 · covered = 몫 > 0.8 (작은 면은 a/R 가 작아도 거의 다 덮인다).
- 분위는 봉인한 판정 모듈의 함수를 그대로 부른다 (넓이 가중 · 수 기준 · 보간 없음).
"""
from __future__ import annotations

import math
import sys
from functools import lru_cache
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
import req04_v8_faces as faces_mod  # noqa: E402
import req04_weak_boundary as wb  # noqa: E402
from req03_trackb_bpm_mapping import map_bpm_bond  # noqa: E402

W_ALL = (0.11, 0.28, 0.56)                                     # 등록 v7.2 의 세 값 (그대로)
E_GPA, NU = 22.06, 0.356                                       # 등록 v7.2 L555
WIDE = 0.8                                                     # a ÷ 작은 구 반지름 · 몫 — 이 위는 원판 식의 범위 밖 (제안)
TOL = 1.0e-12
SAME = 1.0e-9                                                  # µm — 자리에서 센 거리와 접촉 목록의 거리가 이보다 다르면 같은 순간이 아니다


class TableError(ValueError):
    """접촉 목록이 꼴이 아니다."""


def face_rows(cells: faces_mod.Cells, spheres: Dict[int, Tuple[float, float, float, float]], contacts: Sequence[Tuple[int, int, float, float, float]]) -> Tuple[List[dict], dict]:
    """면마다 한 줄 + 목록에 넣을 수 없는 것들의 수.  contacts = (i < j, 거리, 법선력, 접촉 면적 p13) — 속도 0 에서 읽은 것."""
    seen: Dict[Tuple[int, int], Tuple[float, float]] = {}
    apart = {(f.i, f.j): f.d for f in cells.faces}
    for i, j, dist, F, A in contacts:
        if i not in spheres or j not in spheres or not i < j or (i, j) in seen or not all(map(math.isfinite, (dist, F, A))) or A < 0.0:
            raise TableError(f"접촉 ({i}, {j}) 이 꼴이 아니다")
        if abs(apart.get((i, j), dist) - dist) > SAME:
            raise TableError(f"접촉 ({i}, {j}) 의 거리가 자리와 다르다 — 자리와 접촉이 같은 순간의 것이 아니다")
        seen[i, j] = (F, A)
    rows, left = [], dict(seen)
    for f in cells.faces:
        F, A = left.pop((f.i, f.j), (None, 0.0))
        kind = "no_contact" if F is None else "touch_without_force" if F <= 0.0 else "force_without_area" if A == 0.0 else "contact"
        a = math.sqrt(A / math.pi) if kind == "contact" else 0.0
        share = faces_mod.circle_inside(f.poly, a) / f.area
        if share > 1.0 + TOL:
            raise TableError(f"면 ({f.i}, {f.j}) 의 몫이 1 을 넘는다: {share}")
        ratio = a / min(spheres[f.i][3], spheres[f.j][3])
        rows.append({"i": f.i, "j": f.j, "area": f.area, "n": f.n, "c": f.c, "kind": kind, "population": "boundary" if any(cells.plate[f.i]) or any(cells.plate[f.j]) else "inner",
                     "gap_um": f.d - spheres[f.i][3] - spheres[f.j][3], "a_um": a, "a_over_R": ratio, "wide": ratio > WIDE, "covered": share > WIDE, "share": min(1.0, share), "circle_um2": math.pi * a * a})
    real = [(F, A) for F, A in left.values() if F > 0.0 and A > 0.0]
    return rows, {"n_contact": sum(1 for F, A in seen.values() if F > 0.0 and A > 0.0), "n_force_without_area": sum(1 for F, A in seen.values() if F > 0.0 and A == 0.0),
                  "n_touch_without_force": sum(1 for F, _ in seen.values() if F <= 0.0), "n_contact_without_face": len(real), "area_contact_without_face_um2": math.fsum(A for _, A in real)}


@lru_cache(maxsize=None)
def disc_strength_MPa(a_um: float, W_Jm2: float) -> float:
    """요청 3 사상의 T_n,max — 반지름 a 와 W 로만 정해진다 (구 반지름은 a 보다 크기만 하면 된다)."""
    return map_bpm_bond(E_GPa=E_GPA, nu=NU, R_um=2.0 * a_um, a_um=a_um, W_Jm2=W_Jm2).T_n_max_MPa


def energy_and_strength(row: dict, W: float) -> Tuple[float, float]:
    return (W * row["share"], disc_strength_MPa(row["a_um"], W) * row["share"]) if row["share"] > 0.0 else (0.0, 0.0)


def table(rows: Sequence[dict], Ws: Sequence[float] = W_ALL) -> List[dict]:
    """집단 (안쪽 · 판에 닿은 칸) × 방위 넷 × (면 전부 · 결합 있는 면) × W — 한 줄의 분모는 그 줄의 면이다."""
    out = []
    bins = {id(r): wb.orient_bin(repr(r["n"][2])) for r in rows}
    for pop in wb.POPULATIONS:
        for orient in wb.ORIENT_BINS:
            mine = [r for r in rows if r["population"] == pop and orient in ("all", bins[id(r)])]
            for which in ("all", "bonded"):
                use = mine if which == "all" else [r for r in mine if r["share"] > 0.0]
                areas = [r["area"] for r in use]
                A = math.fsum(areas)
                shut = [r for r in use if r["share"] == 0.0]
                share, share_aw = wb.count_quantiles([r["share"] for r in use]), wb.area_quantiles([r["share"] for r in use], areas)
                for W in Ws:
                    S = [energy_and_strength(r, W)[1] for r in use]
                    s, s_aw = wb.count_quantiles(S), wb.area_quantiles(S, areas)
                    line = {"population": pop, "orient": orient, "rows": which, "W_Jm2": W, "n_face": len(use), "A_face_um2": A,
                            "open_count_frac": len(shut) / len(use) if use else None, "open_area_frac": math.fsum(r["area"] for r in shut) / A if A else None,
                            "n_wide": sum(r["wide"] for r in use), "n_covered": sum(r["covered"] for r in use)}
                    for k in wb.QUANTILES:
                        line[f"share_p{k}"], line[f"share_aw_p{k}"] = share[k].value, share_aw[k].value
                        line[f"energy_aw_p{k}_Jm2"] = None if share_aw[k].value is None else W * share_aw[k].value
                        line[f"strength_p{k}_MPa"], line[f"strength_aw_p{k}_MPa"] = s[k].value, s_aw[k].value
                    out.append(line)
    return out


def closed(cells: faces_mod.Cells, rows: Sequence[dict]) -> dict:
    """닫힘 점검 — 값이 아니라 셈이 맞는지만 본다."""
    c = cells.checks
    area = math.fsum(f.area for f in cells.faces)
    tests = {"volumes_fill_the_box": c["volume_closure"] <= TOL, "every_cell_closes": c["cell_closure_max"] <= TOL, "plates_are_covered": c["plate_area_closure"] <= TOL, "no_empty_cell": c["n_empty_cells"] == 0,
             "share_between_0_and_1": all(0.0 <= r["share"] <= 1.0 for r in rows), "faces_in_table": len(rows) == len(cells.faces),
             "areas_add_up": abs(math.fsum(r["area"] for r in rows) - area) <= TOL * area,
             "inside_not_more_than_circle": all(r["share"] * r["area"] <= r["circle_um2"] * (1.0 + 1e-9) + 1e-15 for r in rows),
             "nothing_without_a_contact": all(r["share"] == 0.0 for r in rows if r["kind"] != "contact"),
             "overlaps_are_listed": all(r["gap_um"] > -SAME for r in rows if r["kind"] == "no_contact")}
    return dict(c, failed=sorted(k for k, ok in tests.items() if not ok))
