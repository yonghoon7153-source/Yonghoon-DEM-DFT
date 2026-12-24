#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""펠릿 v8 제안 — 눌린 상태 하나 → 면마다의 결합 몫과 약한 입계 표.

    몫 (share)  = 접촉 원 가운데 그 면 안에 든 넓이 ÷ 면 넓이 — 1 을 넘지 못한다
    에너지       = W × 몫  [J/m²]
    세기         = T(a, W) × 몫  [MPa] · T = 요청 3 사상의 원판 세기 (반지름 a · `map_bpm_bond`)

- 몫 0 (open) 으로 목록에 남는 면은 둘로 나뉜다.  틈 (gap_um) 이 양수인 면 = 두 구가 실제로 떨어져 있다 (apart · 기공을 사이에 둔 이웃 · 봉인 모듈의 pore_nbr 와 같은 구분).
  틈이 음수인 면 = 닿아 있는데 힘이 없거나 · 접촉 넓이가 0 이거나 · 접촉 원이 제 면 밖에 놓였다 (셋째 구가 끼어든 자리).
- 원판 세기는 알갱이보다도 면보다도 훨씬 작은 원판의 식이다 → 표지 둘: wide = a ÷ (작은 구의 반지름) > 0.8 · covered = 몫 > 0.8 (작은 면은 a/R 가 작아도 거의 다 덮인다).
- 분위는 봉인한 판정 모듈의 함수를 그대로 부른다 (넓이 가중 · 수 기준 · 보간 없음).
"""
from __future__ import annotations

import math
import re
import sys
from functools import lru_cache
from pathlib import Path
from typing import Dict, Iterable, List, Sequence, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
import req04_v8_faces as faces_mod  # noqa: E402
import req04_weak_boundary as wb  # noqa: E402
from req03_trackb_bpm_mapping import map_bpm_bond  # noqa: E402

W_ALL = (0.11, 0.28, 0.56)                                     # 등록 v7.2 의 세 값 (그대로)
E_GPA, NU = 22.06, 0.356                                       # 등록 v7.2 L555
WIDE = 0.8                                                     # a ÷ 작은 구 반지름 · 몫 — 이 위는 원판 식의 범위 밖 (제안)
TOL = 1.0e-12
A95, REFERENCE_ONLY = 0.95, 0.01                               # 접촉 반지름 ÷ 작은 구 반지름 > 0.95 인 쌍이 그 침대의 1 % 를 넘으면 그 줄은 참고로만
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
        if kind == "contact" and share == 0.0:
            kind = "contact_beside_face"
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
                            "apart_area_frac": math.fsum(r["area"] for r in shut if r["gap_um"] > 0.0) / A if A else None,
                            "n_wide": sum(r["wide"] for r in use), "n_covered": sum(r["covered"] for r in use)}
                    for k in wb.QUANTILES:
                        line[f"share_p{k}"], line[f"share_aw_p{k}"] = share[k].value, share_aw[k].value
                        for name, q in (("energy", share), ("energy_aw", share_aw)):
                            line[f"{name}_p{k}_Jm2"] = None if q[k].value is None else W * q[k].value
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


# ───────────────────────── 요청자 표 ─────────────────────────

#: 압력 → (문헌의 충전율 · 그 값의 상태 · 등록 v7.2 §8 에 있는 글자).  맞추지 않는다 — 모형의 밀도 옆에 놓기만 한다.
LITERATURE = {
    10: (0.70, "10 MPa · 누르는 중 · 다른 조성 · 분모 1.87", "10 MPa ε ≈ 0.30"),
    100: (0.775, "100 MPa · 놓은 뒤 · 알갱이 약 10 µm · 분모 1.64", "0.775 / 0.832 / 0.889"),
    200: (0.832, "220 MPa · 놓은 뒤 · 알갱이 약 10 µm · 분모 1.64", "0.775 / 0.832 / 0.889"),
    300: (0.737, "300 MPa · 누르는 중 · 알갱이 4 µm (40 µm 는 0.871)", "26.3 % (4 µm) … 12.9 % (40 µm)"),
    400: (0.889, "400 MPa · 놓은 뒤 · 알갱이 약 10 µm · 분모 1.64 (누르는 중의 실측은 0.96 · 다른 조성 · 분모 1.87)", "400 MPa ε ≈ 0.04"),
}
NA = "N/A"
WORDS_IN_TABLE = {"main", "reference_only", "extra", "registered", "all", "bonded", NA} | set(wb.POPULATIONS) | set(wb.ORIENT_BINS)
_Q = tuple(f"{name}_p{k}{unit}" for name, unit in (("share", ""), ("share_aw", ""), ("energy", "_Jm2"), ("energy_aw", "_Jm2"), ("strength", "_MPa"), ("strength_aw", "_MPa")) for k in wb.QUANTILES)
_LIMITS = {"W_basis": wb.W_BASIS, "bonding_fraction_basis": wb.BONDING_FRACTION_BASIS, "limit_statement": wb.LIMIT_STATEMENT}
REQUESTER_COLUMNS = (("P_MPa", "stop", "use", "use_reason", "bed", "seed", "population", "orient", "rows", "W_Jm2", "n_face", "A_face_um2", "open_count_frac", "open_area_frac", "apart_area_frac", "open_gap_median_um") + _Q
                     + ("n_wide", "n_covered", "n_pairs", "n_pairs_a95", "n_pairs_over_cap", "n_contact_without_face", "settled", "density_mass", "density_union", "density_literature", "density_literature_note") + tuple(_LIMITS))
_SPREAD = ("open_area_frac", "apart_area_frac", "share_aw_p10", "share_aw_p50", "share_aw_p90", "energy_aw_p10_Jm2", "energy_aw_p50_Jm2", "strength_aw_p10_MPa", "strength_aw_p50_MPa", "strength_aw_p90_MPa", "density_mass", "density_union")     # 문헌의 밀도 = 질량 ÷ 부피 → density_mass 와 견준다 (구들이 차지한 자리 density_union 은 390 MPa 에서 0.04 작다)
SUMMARY_COLUMNS = (("P_MPa", "stop", "n_bed", "n_reference_only", "population", "rows", "W_Jm2") + tuple(f"{c}_{w}" for c in _SPREAD for w in ("min", "mid", "max")) + ("density_literature", "density_literature_note") + tuple(_LIMITS))


def use_of(kind: str, settled: bool, n_a95: int, n_pairs: int) -> Tuple[str, str]:
    """그 줄을 어떻게 쓰나 → (낱말, 까닭).  한 쌍이 넘었다고 침대를 버리지 않는다."""
    why = ([] if settled else ["유지가 가라앉지 않았다"]) + (["a/R > 0.95 인 쌍이 1 % 를 넘는다"] if n_a95 > REFERENCE_ONLY * n_pairs else [])
    return ("extra" if kind == "extra" else "reference_only" if why else "main"), " · ".join(why)


def lines_of(rows: Sequence[dict], Ws: Sequence[float] = W_ALL) -> List[dict]:
    """한 상태의 표 줄 + 실제로 떨어진 면 (틈 > 0) 의 틈의 가운데 값."""
    out = table(rows, Ws)
    for line in out:
        gaps = sorted(r["gap_um"] for r in rows if r["population"] == line["population"] and r["share"] == 0.0 and r["gap_um"] > 0.0 and (line["orient"] == "all" or wb.orient_bin(repr(r["n"][2])) == line["orient"]))
        line["open_gap_median_um"] = gaps[(len(gaps) - 1) // 2] if gaps and line["rows"] == "all" else None
    return out


def _say(x) -> str:
    return NA if x is None else x if isinstance(x, str) else ("yes" if x else "no") if isinstance(x, bool) else str(x) if isinstance(x, int) else f"{x:.6g}"


def _literature(P) -> dict:
    value, note, _ = LITERATURE.get(P, (None, "이 압력의 값이 없다", ""))
    return {"density_literature": _say(value), "density_literature_note": note}


def requester_rows(states: Iterable[dict]) -> List[Dict[str, str]]:
    """침대 × 멈춤마다 줄 전부 (글자로)."""
    out = []
    for st in sorted(states, key=lambda s: (s["P_MPa"], s["bed"])):
        for line in st["lines"]:
            row = {c: _say(line.get(c, st.get(c))) for c in REQUESTER_COLUMNS if c not in _LIMITS}
            out.append({**row, "stop": st["kind"], **_literature(st["P_MPa"]), **_LIMITS})
    return out


def summary_rows(states: Iterable[dict]) -> List[Dict[str, str]]:
    """압력 × 집단 × (면 전부 · 붙은 면) × W — 침대들의 가장 작은 값 · 가운데 값 · 가장 큰 값 (모든 방위).
    받은 침대를 모두 센다.  n_reference_only = 그 가운데 use_reason 이 적힌 침대 수 (등록 압력도 더 적은 압력도)."""
    groups: Dict[tuple, List[Tuple[dict, dict]]] = {}
    for st in states:
        for line in st["lines"]:
            if line["orient"] == "all":
                groups.setdefault((st["P_MPa"], line["population"], line["rows"], line["W_Jm2"]), []).append((st, line))
    out = []
    for (P, pop, which, W), got in sorted(groups.items()):
        row = {"P_MPa": _say(P), "stop": got[0][0]["kind"], "n_bed": str(len(got)), "n_reference_only": str(sum(bool(st.get("use_reason")) for st, _ in got)), "population": pop, "rows": which, "W_Jm2": _say(W)}
        for c in _SPREAD:
            x = sorted(v for v in (line.get(c, st.get(c)) for st, line in got) if v is not None)
            for w, v in zip(("min", "mid", "max"), (x[0], x[(len(x) - 1) // 2], x[-1]) if x else (None,) * 3):
                row[f"{c}_{w}"] = _say(v)
        out.append({**row, **_literature(P), **_LIMITS})
    return out


def csv_text(columns: Sequence[str], rows: Iterable[Dict[str, str]]) -> str:
    """따옴표가 필요 없는 CSV (UTF-8 · LF)."""
    out = [",".join(columns)]
    for row in rows:
        cells = [row[c] for c in columns]
        if any(re.search(r'[",\r\n]', x) for x in cells):
            raise TableError(f"칸에 구분 글자가 있다: {[x for x in cells if re.search(chr(44), x)][:1]}")
        out.append(",".join(cells))
    return "\n".join(out) + "\n"
