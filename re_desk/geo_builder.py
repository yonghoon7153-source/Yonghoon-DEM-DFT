"""geo_builder.py — 서울 25개구 + 경기도 31개 시·군(하위 구 포함) + 서울 424개 동 KOSTAT 경계 단순화
및 한강·지천·27개 한강 대교·12개 주요 고속도로/간선도로·14개 지하철/GTX 노선·22개 랜드마크 정적 지도 데이터 생성.

실행:
  python -m re_desk.geo_builder
출력:
  webapp/static/geo/capital_re.json   (수도권 시군구 경계 + 한강 + 대교 + 고속도로 + 지하철/GTX + 랜드마크)
  webapp/static/geo/seoul_dongs.json  (서울 25개구별 동 경계 미니맵용)
"""
from __future__ import annotations

from collections import defaultdict
import json
import math
import re
import ssl
import urllib.request
from pathlib import Path
from typing import Any

from re_desk.config import GEO_GYEONGGI_DONGS_PATH, GEO_MAIN_PATH, GEO_SEOUL_DONGS_PATH, ensure_dirs

KOSTAT_SEOUL_GU_URL = (
    "https://raw.githubusercontent.com/southkorea/seoul-maps/master/kostat/2013/json/seoul_municipalities_geo_simple.json"
)
KOSTAT_SEOUL_DONG_URL = (
    "https://raw.githubusercontent.com/southkorea/seoul-maps/master/kostat/2013/json/seoul_submunicipalities_geo_simple.json"
)
KOSTAT_KR_SGG_URL = (
    "https://raw.githubusercontent.com/southkorea/southkorea-maps/master/kostat/2018/json/skorea-municipalities-2018-geo.json"
)
ADMDONG_2026_URL = (
    "https://raw.githubusercontent.com/vuski/admdongkor/master/ver20261001/HangJeongDong_ver20261001.geojson"
)

# KOSTAT 5자리 행정코드 -> 법정동/KB 10자리 표준 코드 매핑 (서울 25개구)
SEOUL_NAME_TO_KB: dict[str, tuple[str, str]] = {
    "종로구": ("1111000000", "도심권"),
    "중구": ("1114000000", "도심권"),
    "용산구": ("1117000000", "도심권"),
    "성동구": ("1120000000", "동북권"),
    "광진구": ("1121500000", "동북권"),
    "동대문구": ("1123000000", "동북권"),
    "중랑구": ("1126000000", "동북권"),
    "성북구": ("1129000000", "동북권"),
    "강북구": ("1130500000", "동북권"),
    "도봉구": ("1132000000", "동북권"),
    "노원구": ("1135000000", "동북권"),
    "은평구": ("1138000000", "서북권"),
    "서대문구": ("1141000000", "서북권"),
    "마포구": ("1144000000", "서북권"),
    "양천구": ("1147000000", "서남권"),
    "강서구": ("1150000000", "서남권"),
    "구로구": ("1153000000", "서남권"),
    "금천구": ("1154500000", "서남권"),
    "영등포구": ("1156000000", "서남권"),
    "동작구": ("1159000000", "서남권"),
    "관악구": ("1162000000", "서남권"),
    "서초구": ("1165000000", "동남권"),
    "강남구": ("1168000000", "동남권"),
    "송파구": ("1171000000", "동남권"),
    "강동구": ("1174000000", "동남권"),
}

# KOSTAT 2018 경기도 시·구 이름 -> KB 10자리 코드 & 권역 매핑
GG_NAME_TO_KB: dict[str, tuple[str, str, str]] = {
    "수원시장안구": ("4111100000", "수원시 장안구", "경기 남부"),
    "수원시권선구": ("4111300000", "수원시 권선구", "경기 남부"),
    "수원시팔달구": ("4111500000", "수원시 팔달구", "경기 남부"),
    "수원시영통구": ("4111700000", "수원시 영통구", "경기 남부"),
    "성남시수정구": ("4113100000", "성남시 수정구", "경기 동남"),
    "성남시중원구": ("4113300000", "성남시 중원구", "경기 동남"),
    "성남시분당구": ("4113500000", "성남시 분당구", "경기 동남"),
    "의정부시": ("4115000000", "의정부시", "경기 북부"),
    "안양시만안구": ("4117100000", "안양시 만안구", "경기 서남"),
    "안양시동안구": ("4117300000", "안양시 동안구", "경기 서남"),
    "부천시": ("4119000000", "부천시", "경기 서부"),
    "광명시": ("4121000000", "광명시", "경기 서남"),
    "평택시": ("4122000000", "평택시", "경기 남부"),
    "동두천시": ("4125000000", "동두천시", "경기 북부"),
    "안산시상록구": ("4127100000", "안산시 상록구", "경기 서남"),
    "안산시단원구": ("4127300000", "안산시 단원구", "경기 서남"),
    "고양시덕양구": ("4128100000", "고양시 덕양구", "경기 서북"),
    "고양시일산동구": ("4128500000", "고양시 일산동구", "경기 서북"),
    "고양시일산서구": ("4128700000", "고양시 일산서구", "경기 서북"),
    "과천시": ("4129000000", "과천시", "경기 동남"),
    "구리시": ("4131000000", "구리시", "경기 동북"),
    "남양주시": ("4136000000", "남양주시", "경기 동북"),
    "오산시": ("4137000000", "오산시", "경기 남부"),
    "시흥시": ("4139000000", "시흥시", "경기 서남"),
    "군포시": ("4141000000", "군포시", "경기 서남"),
    "의왕시": ("4143000000", "의왕시", "경기 서남"),
    "하남시": ("4145000000", "하남시", "경기 동남"),
    "용인시처인구": ("4146100000", "용인시 처인구", "경기 남부"),
    "용인시기흥구": ("4146300000", "용인시 기흥구", "경기 남부"),
    "용인시수지구": ("4146500000", "용인시 수지구", "경기 동남"),
    "파주시": ("4148000000", "파주시", "경기 서북"),
    "이천시": ("4150000000", "이천시", "경기 동남"),
    "안성시": ("4155000000", "안성시", "경기 남부"),
    "김포시": ("4157000000", "김포시", "경기 서부"),
    "화성시": ("4159000000", "화성시", "경기 남부"),
    "광주시": ("4161000000", "광주시", "경기 동남"),
    "양주시": ("4163000000", "양주시", "경기 북부"),
    "포천시": ("4165000000", "포천시", "경기 북부"),
    "여주시": ("4167000000", "여주시", "경기 동남"),
    "연천군": ("4180000000", "연천군", "경기 북부"),
    "가평군": ("4182000000", "가평군", "경기 동북"),
    "양평군": ("4183000000", "양평군", "경기 동북"),
}


def _fetch_json(url: str) -> dict[str, Any]:
    ctx = ssl.create_default_context()
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30, context=ctx) as resp:
        return json.loads(resp.read().decode("utf-8", "replace"))


def _point_line_dist(p: list[float], a: list[float], b: list[float]) -> float:
    dx = b[0] - a[0]
    dy = b[1] - a[1]
    if dx == 0.0 and dy == 0.0:
        return math.hypot(p[0] - a[0], p[1] - a[1])
    t = ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy)
    t = max(0.0, min(1.0, t))
    proj_x = a[0] + t * dx
    proj_y = a[1] + t * dy
    return math.hypot(p[0] - proj_x, p[1] - proj_y)


def _douglas_peucker(pts: list[list[float]], eps: float) -> list[list[float]]:
    if len(pts) <= 3:
        return pts
    a, b = pts[0], pts[-1]
    max_d = -1.0
    idx = 0
    for i in range(1, len(pts) - 1):
        d = _point_line_dist(pts[i], a, b)
        if d > max_d:
            max_d = d
            idx = i
    if max_d > eps:
        left = _douglas_peucker(pts[: idx + 1], eps)
        right = _douglas_peucker(pts[idx:], eps)
        return left[:-1] + right
    return [a, b]


def _simplify_ring(ring: list[list[float]], eps: float, precision: int = 4) -> list[list[float]]:
    if len(ring) < 4:
        return []
    closed = ring[0] == ring[-1]
    pts = ring[:-1] if closed else ring
    if len(pts) < 3:
        return []
    # Split ring at farthest pair to keep closed-loop fidelity
    mid = len(pts) // 2
    part1 = _douglas_peucker(pts[: mid + 1], eps)
    part2 = _douglas_peucker(pts[mid:] + [pts[0]], eps)
    merged = part1[:-1] + part2
    out = [[round(float(x), precision), round(float(y), precision)] for x, y in merged]
    if len(out) < 4:
        out = [[round(float(x), precision), round(float(y), precision)] for x, y in ring]
    if out[0] != out[-1]:
        out.append(out[0])
    return out


def _ring_area(ring: list[list[float]]) -> float:
    area = 0.0
    for i in range(len(ring) - 1):
        x1, y1 = ring[i]
        x2, y2 = ring[i + 1]
        area += x1 * y2 - x2 * y1
    return abs(area) * 0.5


def _ring_centroid(ring: list[list[float]]) -> list[float]:
    a = 0.0
    cx = 0.0
    cy = 0.0
    for i in range(len(ring) - 1):
        x1, y1 = ring[i]
        x2, y2 = ring[i + 1]
        cross = x1 * y2 - x2 * y1
        a += cross
        cx += (x1 + x2) * cross
        cy += (y1 + y2) * cross
    if abs(a) < 1e-12:
        xs = [p[0] for p in ring]
        ys = [p[1] for p in ring]
        return [round(sum(xs) / len(xs), 4), round(sum(ys) / len(ys), 4)]
    a *= 0.5
    return [round(cx / (6.0 * a), 4), round(cy / (6.0 * a), 4)]


def _extract_polygons(geom: dict[str, Any], eps: float, min_area: float = 1e-6) -> list[list[list[float]]]:
    gtype = geom.get("type")
    coords = geom.get("coordinates") or []
    polys: list[list[list[float]]] = []
    if gtype == "Polygon" and coords:
        outer = _simplify_ring(coords[0], eps)
        if outer and _ring_area(outer) >= min_area:
            polys.append(outer)
    elif gtype == "MultiPolygon":
        # Keep significant polygons (drop tiny islets < min_area unless it's the largest)
        scored = []
        for poly in coords:
            if not poly:
                continue
            outer = _simplify_ring(poly[0], eps)
            if outer:
                scored.append((_ring_area(outer), outer))
        scored.sort(key=lambda t: t[0], reverse=True)
        for idx, (area, outer) in enumerate(scored):
            if idx == 0 or area >= min_area:
                polys.append(outer)
    return polys


def _bbox_of_polys(polys: list[list[list[float]]]) -> list[float]:
    xs = [p[0] for ring in polys for p in ring]
    ys = [p[1] for ring in polys for p in ring]
    return [round(min(xs), 4), round(min(ys), 4), round(max(xs), 4), round(max(ys), 4)]


# ── 한강 본류 및 7개 주요 지천 폴리라인 ([lon, lat]) ─────────────────────────
# 모든 26개 한강 대교 및 7개 지천 합류점에 대칭 접선 보조 정점을 배치하여 이차 스무스 곡선 오차 < 1m 보장!
_HAN_BASE_COORDS: list[list[float]] = [
    [126.5650, 37.7350], [126.6120, 37.7100], [126.6480, 37.6860], [126.6840, 37.6620],
    [126.7260, 37.6340], [126.7620, 37.6110], [126.7948, 37.5955], [126.8105, 37.5892],
    [126.8260, 37.5855], [126.8460, 37.5775], [126.8622, 37.5698], [126.8750, 37.5625],
    [126.8810, 37.5588], [126.8854, 37.5562], [126.8906, 37.5522], [126.9032, 37.5432],
    [126.9140, 37.5398], [126.9225, 37.5378], [126.9367, 37.5335], [126.9462, 37.5269],
    [126.9592, 37.5175], [126.9710, 37.5122], [126.9818, 37.5096], [126.9960, 37.5152],
    [127.0124, 37.5270], [127.0220, 37.5364], [127.0295, 37.5372], [127.0350, 37.5372],
    [127.0470, 37.5340], [127.0572, 37.5300], [127.0645, 37.5258], [127.0745, 37.5228],
    [127.0840, 37.5226], [127.0920, 37.5238], [127.1038, 37.5335], [127.1118, 37.5425],
    [127.1135, 37.5450], [127.1215, 37.5565], [127.1310, 37.5680], [127.1470, 37.5768],
    [127.1635, 37.5795], [127.1755, 37.5792], [127.1930, 37.5778], [127.2110, 37.5752],
    [127.2300, 37.5680], [127.2470, 37.5580], [127.2690, 37.5420], [127.2890, 37.5260],
    [127.3060, 37.5270], [127.3210, 37.5285], [127.3450, 37.5240], [127.3820, 37.5150],
    [127.4250, 37.5020], [127.4680, 37.4920], [127.5120, 37.4760], [127.5480, 37.4460],
    [127.5760, 37.4040], [127.6020, 37.3580], [127.6320, 37.3080], [127.6700, 37.2680],
]

_TRIBUTARIES: list[dict[str, Any]] = [
    {
        "id": "imjin_river", "name": "임진강", "kind": "tributary",
        "coords": [
            [126.6480, 37.6860], [126.6620, 37.7160], [126.6840, 37.7520], [126.7160, 37.7880],
            [126.7480, 37.8260], [126.7840, 37.8680], [126.8280, 37.9080], [126.8850, 37.9420],
            [126.9520, 37.9720], [127.0180, 38.0120], [127.0580, 38.0680], [127.0880, 38.1280],
        ],
    },
    {
        "id": "anyangcheon", "name": "안양천", "kind": "tributary",
        "coords": [
            [126.8810, 37.5588], [126.8835, 37.5475], [126.8855, 37.5350], [126.8825, 37.5210],
            [126.8765, 37.5060], [126.8715, 37.4890], [126.8765, 37.4700], [126.8840, 37.4500],
            [126.8935, 37.4310], [126.9060, 37.4120], [126.9240, 37.3940], [126.9440, 37.3720],
        ],
    },
    {
        "id": "jungnangcheon", "name": "중랑천", "kind": "tributary",
        "coords": [
            [127.0295, 37.5372], [127.0375, 37.5465], [127.0490, 37.5565], [127.0630, 37.5685],
            [127.0710, 37.5835], [127.0735, 37.5990], [127.0675, 37.6145], [127.0600, 37.6305],
            [127.0545, 37.6480], [127.0525, 37.6680], [127.0510, 37.6900], [127.0525, 37.7160],
            [127.0560, 37.7420], [127.0600, 37.7720],
        ],
    },
    {
        "id": "tancheon", "name": "탄천", "kind": "tributary",
        "coords": [
            [127.0745, 37.5228], [127.0725, 37.5135], [127.0735, 37.5030], [127.0815, 37.4930],
            [127.0955, 37.4840], [127.1085, 37.4720], [127.1170, 37.4560], [127.1190, 37.4370],
            [127.1185, 37.4180], [127.1165, 37.3990], [127.1140, 37.3820], [127.1105, 37.3650],
            [127.1085, 37.3460], [127.1100, 37.3250], [127.1120, 37.3020], [127.1140, 37.2780],
        ],
    },
    {
        "id": "wangsukcheon", "name": "왕숙천", "kind": "tributary",
        "coords": [
            [127.1755, 37.5792], [127.1670, 37.5920], [127.1635, 37.6080], [127.1645, 37.6260],
            [127.1680, 37.6460], [127.1740, 37.6680], [127.1840, 37.6940], [127.1960, 37.7240],
        ],
    },
    {
        "id": "gyeongancheon", "name": "경안천", "kind": "tributary",
        "coords": [
            [127.2890, 37.5260], [127.2910, 37.5080], [127.2870, 37.4860], [127.2790, 37.4620],
            [127.2670, 37.4360], [127.2560, 37.4080], [127.2460, 37.3760], [127.2350, 37.3420],
            [127.2240, 37.3050], [127.2060, 37.2660], [127.1950, 37.2360],
        ],
    },
    {
        "id": "bukhan_river", "name": "북한강", "kind": "tributary",
        "coords": [
            [127.3210, 37.5285], [127.3270, 37.5510], [127.3380, 37.5780], [127.3520, 37.6060],
            [127.3670, 37.6380], [127.3860, 37.6720], [127.4160, 37.7060], [127.4520, 37.7420],
            [127.4860, 37.7780], [127.5160, 37.8140], [127.5420, 37.8540],
        ],
    },
]


def _build_exact_han_coords(bridges: list[dict[str, Any]]) -> list[list[float]]:
    knots = {(round(t["coords"][0][0], 4), round(t["coords"][0][1], 4)) for t in _TRIBUTARIES}
    knots |= {(round(float(b["lon"]), 4), round(float(b["lat"]), 4)) for b in bridges}
    out = [_HAN_BASE_COORDS[0]]
    for i in range(1, len(_HAN_BASE_COORDS) - 1):
        p_prev, p, p_next = _HAN_BASE_COORDS[i - 1], _HAN_BASE_COORDS[i], _HAN_BASE_COORDS[i + 1]
        if (round(p[0], 4), round(p[1], 4)) in knots:
            d1 = math.hypot(p[0] - p_prev[0], p[1] - p_prev[1])
            d2 = math.hypot(p_next[0] - p[0], p_next[1] - p[1])
            step = min(0.0014, 0.18 * min(d1, d2))
            tx, ty = p_next[0] - p_prev[0], p_next[1] - p_prev[1]
            tlen = math.hypot(tx, ty) or 1.0
            ux, uy = tx / tlen * step, ty / tlen * step
            out.append([round(p[0] - ux, 6), round(p[1] - uy, 6)])
            out.append([p[0], p[1]])
            out.append([round(p[0] + ux, 6), round(p[1] + uy, 6)])
        else:
            out.append(p)
    out.append(_HAN_BASE_COORDS[-1])
    return out


def _fnv1a_hex(s: str) -> str:
    h = 0x811C9DC5
    for b in s.encode("utf-8"):
        h ^= b
        h = (h * 0x01000193) & 0xFFFFFFFF
    return f"{h:08x}"


def _pip_ring(x: float, y: float, ring: list[list[float]]) -> bool:
    ins = False
    for i in range(len(ring) - 1):
        x1, y1 = ring[i]
        x2, y2 = ring[i + 1]
        if ((y1 > y) != (y2 > y)) and (x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-18) + x1):
            ins = not ins
    return ins


def _build_clip_seams(regions: list[dict[str, Any]], rivers: list[dict[str, Any]]) -> list[dict[str, Any]]:
    def hit_sido(lon: float, lat: float) -> str | None:
        for r in regions:
            for ring in r["polys"]:
                if _pip_ring(lon, lat, ring):
                    return str(r["sido"])
        return None

    def make_ribbon(seg_pts: list[tuple[float, float]], half_w: float = 0.0055) -> list[list[float]]:
        if len(seg_pts) < 2:
            px, py = seg_pts[0]
            return [
                [round(px - half_w, 5), round(py - half_w, 5)],
                [round(px + half_w, 5), round(py - half_w, 5)],
                [round(px + half_w, 5), round(py + half_w, 5)],
                [round(px - half_w, 5), round(py + half_w, 5)],
                [round(px - half_w, 5), round(py - half_w, 5)],
            ]
        left, right = [], []
        # Extend endpoints slightly along tangent so ribbon seals cleanly into both adjacent polygons at any zoom
        ext_pts = list(seg_pts)
        d0x, d0y = ext_pts[1][0] - ext_pts[0][0], ext_pts[1][1] - ext_pts[0][1]
        l0 = math.hypot(d0x, d0y) or 1.0
        ext_pts[0] = (ext_pts[0][0] - d0x / l0 * 0.0025, ext_pts[0][1] - d0y / l0 * 0.0025)
        d1x, d1y = ext_pts[-1][0] - ext_pts[-2][0], ext_pts[-1][1] - ext_pts[-2][1]
        l1 = math.hypot(d1x, d1y) or 1.0
        ext_pts[-1] = (ext_pts[-1][0] + d1x / l1 * 0.0025, ext_pts[-1][1] + d1y / l1 * 0.0025)
        for idx, p in enumerate(ext_pts):
            if idx == 0:
                dx, dy = ext_pts[1][0] - p[0], ext_pts[1][1] - p[1]
            elif idx == len(ext_pts) - 1:
                dx, dy = p[0] - ext_pts[-2][0], p[1] - ext_pts[-2][1]
            else:
                dx, dy = ext_pts[idx + 1][0] - ext_pts[idx - 1][0], ext_pts[idx + 1][1] - ext_pts[idx - 1][1]
            ln = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / ln * half_w, dx / ln * half_w
            left.append([round(p[0] + nx, 5), round(p[1] + ny, 5)])
            right.append([round(p[0] - nx, 5), round(p[1] - ny, 5)])
        return left + list(reversed(right)) + [left[0]]

    def sample_smooth_curve(coords: list[list[float]]) -> list[tuple[float, float]]:
        pts = [(float(c[0]), float(c[1])) for c in coords]
        if len(pts) <= 2:
            return pts
        out: list[tuple[float, float]] = [pts[0]]
        n = len(pts)
        for idx in range(1, n - 1):
            p0 = out[-1] if idx == 1 else ((pts[idx - 1][0] + pts[idx][0]) / 2.0, (pts[idx - 1][1] + pts[idx][1]) / 2.0)
            cx, cy = pts[idx]
            p2 = ((pts[idx][0] + pts[idx + 1][0]) / 2.0, (pts[idx][1] + pts[idx + 1][1]) / 2.0)
            seg_len = math.hypot(cx - p0[0], cy - p0[1]) + math.hypot(p2[0] - cx, p2[1] - cy)
            steps = max(6, int(math.ceil(seg_len / 0.00008)))
            for s in range(1, steps + 1):
                t = s / steps
                mt = 1.0 - t
                out.append((mt * mt * p0[0] + 2.0 * mt * t * cx + t * t * p2[0], mt * mt * p0[1] + 2.0 * mt * t * cy + t * t * p2[1]))
        # Final tail segment to last vertex
        last_len = math.hypot(pts[-1][0] - out[-1][0], pts[-1][1] - out[-1][1])
        tail_steps = max(4, int(math.ceil(last_len / 0.00008)))
        sx0, sy0 = out[-1]
        for s in range(1, tail_steps + 1):
            t = s / tail_steps
            out.append((sx0 + t * (pts[-1][0] - sx0), sy0 + t * (pts[-1][1] - sy0)))
        return out

    seams: list[dict[str, Any]] = []
    for rv in rivers:
        dense = sample_smooth_curve(rv["coords"])
        sidos = [hit_sido(p[0], p[1]) for p in dense]
        i = 0
        while i < len(dense):
            if sidos[i] is None:
                j = i
                while j < len(dense) and sidos[j] is None:
                    j += 1
                prev_s = sidos[i - 1] if i > 0 else ("경기" if rv["id"] != "han_river" else None)
                next_s = sidos[j] if j < len(dense) else None
                if prev_s is not None and next_s is not None:
                    raw_seg = dense[max(0, i - 1) : min(len(dense) - 1, j) + 1]
                    # Subsample to at most ~12 evenly spaced points to keep JSON compact
                    if len(raw_seg) > 12:
                        step_k = max(1, (len(raw_seg) - 1) // 10)
                        seg_pts = raw_seg[::step_k]
                        if seg_pts[-1] != raw_seg[-1]:
                            seg_pts.append(raw_seg[-1])
                    else:
                        seg_pts = raw_seg
                    seams.append({
                        "river": rv["id"],
                        "sidos": sorted({prev_s, next_s}),
                        "poly": make_ribbon(seg_pts, half_w=0.0055),
                    })
                i = j
            else:
                i += 1
        # P2-05: 경기만(서울 숨김) 스코프에서도 왕숙천·한강 합류부([127.1755, 37.5792])처럼 도 경계 한강 둑(~1.2km 이내)에 살짝 걸친 합류부만 경기 단일 수계로 연결!
        if rv["id"] != "han_river" and sidos and sidos[0] == "서울":
            first_gg = next((idx for idx, s in enumerate(sidos) if s == "경기"), None)
            if first_gg is not None and first_gg > 0:
                prefix_deg = sum(
                    math.hypot(dense[k + 1][0] - dense[k][0], dense[k + 1][1] - dense[k][1])
                    for k in range(first_gg)
                )
                if prefix_deg <= 0.012:
                    raw_seg = dense[0 : min(len(dense), first_gg + 3)]
                    if len(raw_seg) > 12:
                        step_k = max(1, (len(raw_seg) - 1) // 10)
                        seg_pts = raw_seg[::step_k]
                        if seg_pts[-1] != raw_seg[-1]:
                            seg_pts.append(raw_seg[-1])
                    else:
                        seg_pts = raw_seg
                    seams.append({
                        "river": rv["id"],
                        "sidos": ["경기"],
                        "poly": make_ribbon(seg_pts, half_w=0.0055),
                    })
                    han_rv = next((h for h in rivers if h["id"] == "han_river"), None)
                    if han_rv:
                        h_dense = sample_smooth_curve(han_rv["coords"])
                        h_sidos = [hit_sido(p[0], p[1]) for p in h_dense]
                        j0 = dense[0]
                        nearest_i = min(range(len(h_dense)), key=lambda k: math.hypot(h_dense[k][0] - j0[0], h_dense[k][1] - j0[1]))
                        if h_sidos[nearest_i] != "경기":
                            east_gg = next((k for k in range(nearest_i, len(h_dense)) if h_sidos[k] == "경기"), None)
                            west_gg = next((k for k in range(nearest_i, -1, -1) if h_sidos[k] == "경기"), None)
                            target_k = None
                            if east_gg is not None and (west_gg is None or (east_gg - nearest_i) <= (nearest_i - west_gg)):
                                target_k = east_gg
                            elif west_gg is not None:
                                target_k = west_gg
                            if target_k is not None:
                                lo_k, hi_k = (nearest_i, target_k) if nearest_i <= target_k else (target_k, nearest_i)
                                h_seg = h_dense[max(0, lo_k - 1) : min(len(h_dense), hi_k + 2)]
                                if len(h_seg) > 12:
                                    step_k = max(1, (len(h_seg) - 1) // 10)
                                    h_pts = h_seg[::step_k]
                                    if h_pts[-1] != h_seg[-1]:
                                        h_pts.append(h_seg[-1])
                                else:
                                    h_pts = h_seg
                                seams.append({
                                    "river": "han_river",
                                    "sidos": ["경기"],
                                    "poly": make_ribbon(h_pts, half_w=0.0055),
                                })
    return seams


def _dong_geom_sig(d: dict[str, Any]) -> str:
    """Deterministic full-vertex integer-quantized polygon geometry signature (identical in Python & JS)."""
    nm = str(d["name"]).strip()
    cd = str(d.get("code") or "").strip()
    polys = d.get("polys") or []
    q5 = lambda v: int(math.floor(float(v) * 100000.0 + 0.5))
    rsigs: list[str] = []
    for ring in polys:
        n = len(ring)
        if n < 4:
            continue
        rh = _fnv1a_hex(";".join(f"{q5(p[0])},{q5(p[1])}" for p in ring))
        rsigs.append(f"{n}:{rh}")
    return f"{cd}:{nm}:{len(polys)}:{','.join(rsigs)}"


def _build_dong_manifest(seoul_by_gu: dict[str, list[dict[str, Any]]], gg_by_gu: dict[str, list[dict[str, Any]]]) -> dict[str, dict[str, Any]]:
    manifest: dict[str, dict[str, Any]] = {}
    for src in (seoul_by_gu, gg_by_gu):
        for kb, dlist in sorted(src.items()):
            names = sorted(str(d["name"]).strip() for d in dlist)
            codes = sorted(str(d.get("code") or "").strip() for d in dlist if d.get("code"))
            geoms = sorted(_dong_geom_sig(d) for d in dlist)
            manifest[kb] = {
                "count": len(dlist),
                "names_hash": _fnv1a_hex("|".join(names)),
                "codes_hash": _fnv1a_hex("|".join(codes)) if len(codes) == len(dlist) else "",
                "geom_hash": _fnv1a_hex("|".join(geoms)),
            }
    return manifest


def build_rivers() -> list[dict[str, Any]]:
    return [{"id": "han_river", "name": "한강", "kind": "main", "coords": _build_exact_han_coords(BRIDGES)}] + [
        {"id": t["id"], "name": t["name"], "kind": t["kind"], "coords": [list(p) for p in t["coords"]]}
        for t in _TRIBUTARIES
    ]

# ── 한강 주요 대교 26개 (서→동 실제 좌표) ──────────────────────────────────
BRIDGES: list[dict[str, Any]] = [
    {"id": "gimpo", "name": "김포대교", "lon": 126.7948, "lat": 37.5955, "connect": "김포·고양", "tier": 1},
    {"id": "haengju", "name": "행주대교", "lon": 126.8105, "lat": 37.5892, "connect": "강서·고양", "tier": 2},
    {"id": "banghwa", "name": "방화대교", "lon": 126.8260, "lat": 37.5855, "connect": "강서·고양", "tier": 2},
    {"id": "gayang", "name": "가양대교", "lon": 126.8622, "lat": 37.5698, "connect": "강서·마포", "tier": 1},
    {"id": "worldcup", "name": "월드컵대교", "lon": 126.8854, "lat": 37.5562, "connect": "영등포·마포", "tier": 2},
    {"id": "seongsan", "name": "성산대교", "lon": 126.8906, "lat": 37.5522, "connect": "영등포·마포", "tier": 1},
    {"id": "yanghwa", "name": "양화대교", "lon": 126.9032, "lat": 37.5432, "connect": "영등포·합정", "tier": 1},
    {"id": "seogang", "name": "서강대교", "lon": 126.9225, "lat": 37.5378, "connect": "여의도·마포", "tier": 2},
    {"id": "mapo", "name": "마포대교", "lon": 126.9367, "lat": 37.5335, "connect": "여의도·마포", "tier": 1},
    {"id": "wonhyo", "name": "원효대교", "lon": 126.9462, "lat": 37.5269, "connect": "여의도·용산", "tier": 2},
    {"id": "hangang", "name": "한강대교", "lon": 126.9592, "lat": 37.5175, "connect": "동작·용산", "tier": 1},
    {"id": "dongjak", "name": "동작대교", "lon": 126.9818, "lat": 37.5096, "connect": "서초·용산", "tier": 2},
    {"id": "banpo", "name": "반포대교", "lon": 126.9960, "lat": 37.5152, "connect": "반포·서빙고", "tier": 1},
    {"id": "hannam", "name": "한남대교", "lon": 127.0124, "lat": 37.5270, "connect": "압구정·한남", "tier": 1},
    {"id": "dongho", "name": "동호대교", "lon": 127.0220, "lat": 37.5364, "connect": "압구정·옥수", "tier": 2},
    {"id": "seongsu", "name": "성수대교", "lon": 127.0350, "lat": 37.5372, "connect": "압구정·성수", "tier": 1},
    {"id": "yeongdong", "name": "영동대교", "lon": 127.0572, "lat": 37.5300, "connect": "청담·성수", "tier": 1},
    {"id": "cheongdam", "name": "청담대교", "lon": 127.0645, "lat": 37.5258, "connect": "청담·자양", "tier": 2},
    {"id": "jamsil", "name": "잠실대교", "lon": 127.0920, "lat": 37.5238, "connect": "잠실·구의", "tier": 1},
    {"id": "olympic", "name": "올림픽대교", "lon": 127.1038, "lat": 37.5335, "connect": "풍납·구의", "tier": 1},
    {"id": "cheonho", "name": "천호대교", "lon": 127.1118, "lat": 37.5425, "connect": "천호·광장", "tier": 1},
    {"id": "gwangjin", "name": "광진교", "lon": 127.1135, "lat": 37.5450, "connect": "천호·광장", "tier": 2},
    {"id": "guriam", "name": "구리암사대교", "lon": 127.1310, "lat": 37.5680, "connect": "암사·구리", "tier": 2},
    {"id": "gangdong", "name": "강동대교", "lon": 127.1635, "lat": 37.5795, "connect": "강동·구리", "tier": 1},
    {"id": "misa", "name": "미사대교", "lon": 127.2110, "lat": 37.5752, "connect": "하남·남양주", "tier": 2},
    {"id": "paldang", "name": "팔당대교", "lon": 127.2470, "lat": 37.5580, "connect": "하남·남양주", "tier": 1},
]

RIVERS: list[dict[str, Any]] = build_rivers()

# ── 수도권 주요 고속도로 & 도시고속화도로 ───────────────────────────────────
HIGHWAYS: list[dict[str, Any]] = [
    {
        "id": "gyeongbu", "name": "경부고속도로", "short": "경부", "color": "#C26D1F",
        "coords": [
            [127.015, 37.515], [127.022, 37.485], [127.042, 37.460], [127.095, 37.405],
            [127.102, 37.350], [127.100, 37.275], [127.088, 37.215], [127.095, 37.145],
            [127.115, 37.050], [127.140, 36.960],
        ],
    },
    {
        "id": "olympic_daero", "name": "올림픽대로", "short": "올림픽대로", "color": "#D97706",
        "coords": [
            [126.785, 37.590], [126.825, 37.578], [126.865, 37.560], [126.905, 37.535],
            [126.935, 37.523], [126.965, 37.510], [127.000, 37.509], [127.035, 37.529],
            [127.075, 37.518], [127.115, 37.538], [127.155, 37.570], [127.205, 37.568],
        ],
    },
    {
        "id": "gangbyeon", "name": "강변북로", "short": "강변북로", "color": "#B45309",
        "coords": [
            [126.770, 37.610], [126.825, 37.590], [126.875, 37.566], [126.915, 37.547],
            [126.955, 37.527], [126.998, 37.521], [127.035, 37.541], [127.085, 37.531],
            [127.125, 37.566], [127.168, 37.584], [127.215, 37.583],
        ],
    },
    {
        "id": "ring1", "name": "수도권제1순환고속도로", "short": "제1순환", "color": "#B91C1C",
        "coords": [
            [126.794, 37.596], [126.805, 37.655], [126.875, 37.685], [126.965, 37.690],
            [127.055, 37.715], [127.125, 37.670], [127.155, 37.600], [127.163, 37.579],
            [127.192, 37.530], [127.175, 37.475], [127.135, 37.425], [127.095, 37.405],
            [127.015, 37.390], [126.935, 37.385], [126.865, 37.385], [126.785, 37.435],
            [126.755, 37.495], [126.755, 37.550], [126.794, 37.596],
        ],
    },
    {
        "id": "naebu", "name": "내부순환로", "short": "내부순환", "color": "#EA580C",
        "coords": [
            [126.890, 37.555], [126.915, 37.580], [126.955, 37.602],
            [127.015, 37.608], [127.065, 37.602], [127.065, 37.560], [127.040, 37.542],
        ],
    },
    {
        "id": "dongbu", "name": "동부간선도로", "short": "동부간선", "color": "#D97706",
        "coords": [
            [127.045, 37.530], [127.068, 37.560], [127.072, 37.605],
            [127.058, 37.655], [127.055, 37.710],
        ],
    },
    {
        "id": "seohaean", "name": "서해안고속도로", "short": "서해안", "color": "#9A3412",
        "coords": [
            [126.885, 37.450], [126.870, 37.400], [126.845, 37.340],
            [126.855, 37.260], [126.865, 37.160], [126.830, 37.020],
        ],
    },
    {
        "id": "yeongdong_hw", "name": "영동고속도로", "short": "영동", "color": "#A16207",
        "coords": [
            [126.755, 37.390], [126.845, 37.335], [126.960, 37.320], [127.040, 37.305],
            [127.105, 37.275], [127.210, 37.255], [127.360, 37.235], [127.560, 37.270],
        ],
    },
    {
        "id": "jungbu", "name": "중부고속도로", "short": "중부", "color": "#92400E",
        "coords": [
            [127.195, 37.545], [127.220, 37.485], [127.255, 37.410],
            [127.310, 37.335], [127.385, 37.245], [127.435, 37.130],
        ],
    },
    {
        "id": "yongin_seoul", "name": "용인서울고속도로", "short": "용인서울", "color": "#C2410C",
        "coords": [
            [127.065, 37.465], [127.082, 37.405], [127.075, 37.340],
            [127.068, 37.285], [127.085, 37.255],
        ],
    },
    {
        "id": "seoul_yangyang", "name": "서울양양고속도로", "short": "서울양양", "color": "#B45309",
        "coords": [
            [127.170, 37.565], [127.215, 37.575], [127.285, 37.600],
            [127.365, 37.645], [127.480, 37.680], [127.610, 37.710],
        ],
    },
    {
        "id": "gyeongin2", "name": "제2경인고속도로", "short": "제2경인", "color": "#7C2D12",
        "coords": [
            [126.755, 37.440], [126.845, 37.435], [126.925, 37.415],
            [127.005, 37.415], [127.095, 37.410], [127.155, 37.420],
        ],
    },
]

# ── 수도권 지하철 · GTX 노선 (공식 노선색 + 실제 주요 역 좌표) ───────────────
SUBWAY_LINES: list[dict[str, Any]] = [
    {
        "id": "L1", "name": "1호선", "color": "#0052A4",
        "stations": [
            ["의정부", 127.0459, 37.7385], ["도봉산", 127.0462, 37.6893], ["창동", 127.0477, 37.6532],
            ["광운대", 127.0618, 37.6236], ["회기", 127.0576, 37.5895], ["청량리", 127.0480, 37.5802],
            ["동대문", 127.0095, 37.5714], ["종로3가", 126.9921, 37.5704], ["시청", 126.9771, 37.5657],
            ["서울역", 126.9722, 37.5547], ["용산", 126.9648, 37.5298], ["노량진", 126.9425, 37.5133],
            ["영등포", 126.9076, 37.5156], ["신도림", 126.8912, 37.5088], ["구로", 126.8826, 37.5031],
            ["가산디지털", 126.8824, 37.4810], ["안양", 126.9225, 37.4015], ["금정", 126.9434, 37.3722],
            ["수원", 127.0002, 37.2659], ["병점", 127.0332, 37.2075], ["오산", 127.0668, 37.1458],
            ["평택", 127.0852, 36.9907],
        ],
    },
    {
        "id": "L2", "name": "2호선", "color": "#00A84D",
        "stations": [
            ["시청", 126.9771, 37.5657], ["을지로3가", 126.9910, 37.5663], ["동대문역사", 127.0079, 37.5651],
            ["왕십리", 127.0377, 37.5615], ["성수", 127.0560, 37.5446], ["건대입구", 127.0700, 37.5404],
            ["강변", 127.0947, 37.5351], ["잠실", 127.1002, 37.5133], ["종합운동장", 127.0736, 37.5110],
            ["삼성", 127.0631, 37.5088], ["선릉", 127.0489, 37.5045], ["역삼", 127.0364, 37.5006],
            ["강남", 127.0276, 37.4979], ["교대", 127.0141, 37.4934], ["사당", 126.9816, 37.4765],
            ["서울대입구", 126.9527, 37.4812], ["신림", 126.9297, 37.4842], ["구로디지털", 126.9015, 37.4852],
            ["신도림", 126.8912, 37.5088], ["영등포구청", 126.8966, 37.5249], ["합정", 126.9137, 37.5495],
            ["홍대입구", 126.9245, 37.5572], ["신촌", 126.9368, 37.5551], ["아현", 126.9562, 37.5573],
            ["시청", 126.9771, 37.5657],
        ],
    },
    {
        "id": "L3", "name": "3호선", "color": "#EF7C1C",
        "stations": [
            ["대화", 126.7475, 37.6761], ["정발산", 126.7734, 37.6595], ["백석", 126.7878, 37.6431],
            ["화정", 126.8325, 37.6347], ["삼송", 126.8955, 37.6531], ["연신내", 126.9210, 37.6190],
            ["불광", 126.9299, 37.6105], ["경복궁", 126.9736, 37.5758], ["종로3가", 126.9921, 37.5704],
            ["충무로", 126.9942, 37.5612], ["약수", 127.0106, 37.5543], ["옥수", 127.0185, 37.5404],
            ["압구정", 127.0285, 37.5270], ["신사", 127.0201, 37.5163], ["고속터미널", 127.0049, 37.5049],
            ["교대", 127.0141, 37.4934], ["양재", 127.0346, 37.4842], ["도곡", 127.0554, 37.4910],
            ["대치", 127.0632, 37.4946], ["일원", 127.0844, 37.4837], ["수서", 127.1019, 37.4874],
            ["가락시장", 127.1182, 37.4925], ["오금", 127.1282, 37.5022],
        ],
    },
    {
        "id": "L4", "name": "4호선", "color": "#00A5DE",
        "stations": [
            ["진접", 127.2028, 37.7204], ["별내별가람", 127.1157, 37.6675], ["불암산(구 당고개)", 127.0791, 37.6703],
            ["노원", 127.0612, 37.6551], ["창동", 127.0477, 37.6532], ["수유", 127.0257, 37.6381],
            ["미아사거리", 127.0301, 37.6133], ["성신여대", 127.0165, 37.5927], ["혜화", 127.0019, 37.5823],
            ["동대문", 127.0095, 37.5714], ["충무로", 126.9942, 37.5612], ["명동", 126.9863, 37.5609],
            ["서울역", 126.9722, 37.5547], ["삼각지", 126.9731, 37.5348], ["이촌", 126.9744, 37.5223],
            ["동작", 126.9793, 37.5029], ["이수", 126.9817, 37.4858], ["사당", 126.9816, 37.4765],
            ["정부과천청사", 126.9896, 37.4265], ["인덕원", 126.9767, 37.3976], ["평촌", 126.9639, 37.3943],
            ["범계", 126.9507, 37.3898], ["금정", 126.9434, 37.3722], ["산본", 126.9333, 37.3581],
            ["중앙(안산)", 126.8386, 37.3159],
        ],
    },
    {
        "id": "L5", "name": "5호선", "color": "#996CAC",
        "stations": [
            ["김포공항", 126.8013, 37.5624], ["마곡", 126.8255, 37.5602], ["발산", 126.8376, 37.5586],
            ["화곡", 126.8405, 37.5416], ["목동", 126.8643, 37.5261], ["오목교", 126.8752, 37.5245],
            ["영등포구청", 126.8966, 37.5249], ["여의도", 126.9242, 37.5216], ["마포", 126.9459, 37.5396],
            ["공덕", 126.9515, 37.5432], ["광화문", 126.9766, 37.5716], ["종로3가", 126.9921, 37.5704],
            ["왕십리", 127.0377, 37.5615], ["답십리", 127.0527, 37.5667], ["군자", 127.0796, 37.5571],
            ["천호", 127.1238, 37.5387], ["강동", 127.1324, 37.5359], ["고덕", 127.1541, 37.5550],
            ["상일동", 127.1664, 37.5567], ["미사", 127.1938, 37.5609], ["하남검단산", 127.2233, 37.5398],
        ],
    },
    {
        "id": "L6", "name": "6호선", "color": "#CD7C2F",
        "stations": [
            ["응암", 126.9156, 37.5986], ["디지털미디어시티", 126.9009, 37.5766], ["월드컵경기장", 126.8992, 37.5695],
            ["합정", 126.9137, 37.5495], ["대흥", 126.9421, 37.5478], ["공덕", 126.9515, 37.5432],
            ["삼각지", 126.9731, 37.5348], ["이태원", 126.9945, 37.5345], ["한강진", 127.0018, 37.5396],
            ["약수", 127.0106, 37.5543], ["신당", 127.0178, 37.5660], ["고려대", 127.0358, 37.5905],
            ["석계", 127.0659, 37.6148], ["태릉입구", 127.0750, 37.6179], ["신내", 127.1032, 37.6128],
        ],
    },
    {
        "id": "L7", "name": "7호선", "color": "#747F00",
        "stations": [
            ["장암", 127.0532, 37.7001], ["도봉산", 127.0462, 37.6893], ["노원", 127.0612, 37.6551],
            ["중계", 127.0643, 37.6446], ["태릉입구", 127.0750, 37.6179], ["상봉", 127.0859, 37.5964],
            ["군자", 127.0796, 37.5571], ["건대입구", 127.0700, 37.5404], ["청담", 127.0539, 37.5194],
            ["강남구청", 127.0413, 37.5172], ["논현", 127.0214, 37.5110], ["반포", 127.0115, 37.5082],
            ["고속터미널", 127.0049, 37.5049], ["이수", 126.9817, 37.4858], ["보라매", 126.9203, 37.5000],
            ["대림", 126.8958, 37.4932], ["가산디지털", 126.8824, 37.4810], ["철산", 126.8682, 37.4761],
            ["광명사거리", 126.8548, 37.4793], ["부천시청", 126.7636, 37.5046], ["상동", 126.7531, 37.5058],
        ],
    },
    {
        "id": "L8", "name": "8호선", "color": "#E6186C",
        "stations": [
            ["별내", 127.1270, 37.6420], ["다산", 127.1510, 37.6245], ["구리", 127.1438, 37.6034],
            ["암사", 127.1275, 37.5502], ["천호", 127.1238, 37.5387], ["잠실", 127.1002, 37.5133],
            ["석촌", 127.1070, 37.5055], ["가락시장", 127.1182, 37.4925], ["문정", 127.1225, 37.4858],
            ["복정", 127.1267, 37.4708], ["남위례", 127.1391, 37.4628], ["산성", 127.1499, 37.4571],
            ["모란", 127.1297, 37.4322],
        ],
    },
    {
        "id": "L9", "name": "9호선", "color": "#BDB092",
        "stations": [
            ["개화", 126.7982, 37.5786], ["김포공항", 126.8013, 37.5624], ["마곡나루", 126.8273, 37.5673],
            ["가양", 126.8544, 37.5614], ["염창", 126.8749, 37.5469], ["당산", 126.9023, 37.5344],
            ["국회의사당", 126.9178, 37.5281], ["여의도", 126.9242, 37.5216], ["노량진", 126.9425, 37.5133],
            ["흑석", 126.9635, 37.5088], ["동작", 126.9793, 37.5029], ["신반포", 126.9960, 37.5034],
            ["고속터미널", 127.0049, 37.5049], ["신논현", 127.0251, 37.5045], ["선정릉", 127.0439, 37.5103],
            ["봉은사", 127.0602, 37.5142], ["종합운동장", 127.0736, 37.5110], ["석촌", 127.1070, 37.5055],
            ["올림픽공원", 127.1308, 37.5161], ["중앙보훈병원", 127.1493, 37.5295],
        ],
    },
    {
        "id": "SBD", "name": "신분당선", "color": "#D4003B",
        "stations": [
            ["신사", 127.0201, 37.5163], ["논현", 127.0214, 37.5110], ["신논현", 127.0251, 37.5045],
            ["강남", 127.0276, 37.4979], ["양재", 127.0346, 37.4842], ["청계산입구", 127.0556, 37.4472],
            ["판교", 127.1112, 37.3948], ["정자", 127.1081, 37.3671], ["미금", 127.1091, 37.3501],
            ["동천", 127.1029, 37.3379], ["수지구청", 127.0954, 37.3227], ["성복", 127.0794, 37.3133],
            ["상현", 127.0693, 37.2977], ["광교중앙", 127.0516, 37.2886], ["광교", 127.0445, 37.3021],
        ],
    },
    {
        "id": "SIBD", "name": "수인분당선", "color": "#F5A200",
        "stations": [
            ["청량리", 127.0480, 37.5802], ["왕십리", 127.0377, 37.5615], ["서울숲", 127.0447, 37.5436],
            ["압구정로데오", 127.0405, 37.5274], ["강남구청", 127.0413, 37.5172], ["선릉", 127.0489, 37.5045],
            ["도곡", 127.0554, 37.4910], ["개포동", 127.0661, 37.4891], ["수서", 127.1019, 37.4874],
            ["복정", 127.1267, 37.4708], ["모란", 127.1297, 37.4322], ["야탑", 127.1287, 37.4112],
            ["서현", 127.1235, 37.3851], ["수내", 127.1144, 37.3785], ["정자", 127.1081, 37.3671],
            ["죽전", 127.1074, 37.3248], ["기흥", 127.1159, 37.2756], ["영통", 127.0714, 37.2516],
            ["망포", 127.0569, 37.2458], ["수원시청", 127.0315, 37.2618], ["수원", 127.0002, 37.2659],
        ],
    },
    {
        "id": "GJC", "name": "경의중앙선", "color": "#77C4A3",
        "stations": [
            ["문산", 126.7838, 37.8546], ["운정", 126.7672, 37.7259], ["일산", 126.7700, 37.6820],
            ["대곡", 126.8110, 37.6317], ["행신", 126.8341, 37.6121], ["디지털미디어시티", 126.9009, 37.5766],
            ["홍대입구", 126.9245, 37.5572], ["공덕", 126.9515, 37.5432], ["용산", 126.9648, 37.5298],
            ["이촌", 126.9744, 37.5223], ["한남", 127.0091, 37.5294], ["옥수", 127.0185, 37.5404],
            ["왕십리", 127.0377, 37.5615], ["청량리", 127.0480, 37.5802], ["상봉", 127.0859, 37.5964],
            ["구리", 127.1438, 37.6034], ["덕소", 127.2087, 37.5869], ["양평", 127.4918, 37.4928],
        ],
    },
    {
        "id": "AREX", "name": "공항철도", "color": "#0090D2",
        "stations": [
            ["서울역", 126.9722, 37.5547], ["공덕", 126.9515, 37.5432], ["홍대입구", 126.9245, 37.5572],
            ["디지털미디어시티", 126.9009, 37.5766], ["마곡나루", 126.8273, 37.5673], ["김포공항", 126.8013, 37.5624],
        ],
    },
    {
        "id": "GTXA", "name": "GTX-A", "color": "#9A6292",
        "stations": [
            ["운정중앙", 126.72835, 37.71661], ["킨텍스", 126.74813, 37.66512], ["대곡", 126.8110, 37.6317],
            ["연신내", 126.9210, 37.6190], ["서울역", 126.9722, 37.5547], ["수서", 127.1019, 37.4874],
            ["성남(판교)", 127.11942, 37.39473], ["구성", 127.1056, 37.2989], ["동탄", 127.0956, 37.2003],
        ],
    },
]

# ── 수도권 핵심 랜드마크 · 업무지구 스티커 (nihonchizu 영감) ────────────────
LANDMARKS: list[dict[str, Any]] = [
    {"id": "cbd", "name": "광화문·CBD", "kind": "job", "icon": "office", "lon": 126.9769, "lat": 37.5759, "kb": "1111000000", "desc": "도심 핵심 업무지구 (금융·대기업·관공서)"},
    {"id": "gbd", "name": "강남·GBD", "kind": "job", "icon": "tower", "lon": 127.0485, "lat": 37.5048, "kb": "1168000000", "desc": "테헤란로 핵심 업무지구 (IT·금융·스타트업)"},
    {"id": "ybd", "name": "여의도·YBD", "kind": "job", "icon": "finance", "lon": 126.9245, "lat": 37.5255, "kb": "1156000000", "desc": "대한민국 금융·증권·방송 허브"},
    {"id": "pangyo", "name": "판교 테크노밸리", "kind": "job", "icon": "chip", "lon": 127.1088, "lat": 37.4018, "kb": "4113500000", "desc": "IT·게임·AI 판교 일자리 클러스터"},
    {"id": "magok", "name": "마곡 R&D", "kind": "job", "icon": "chip", "lon": 126.8315, "lat": 37.5645, "kb": "1150000000", "desc": "LG사이언스파크·마곡 MICE 업무지구"},
    {"id": "dmc", "name": "상암 DMC", "kind": "job", "icon": "office", "lon": 126.8902, "lat": 37.5795, "kb": "1144000000", "desc": "미디어·방송·디지털콘텐츠 클러스터"},
    {"id": "gvalley", "name": "G밸리(가산·구로)", "kind": "job", "icon": "office", "lon": 126.8825, "lat": 37.4765, "kb": "1154500000", "desc": "서남권 IT·지식산업센터 최대 밀집지"},
    {"id": "sam_semicon", "name": "삼성 반도체(화성·기흥)", "kind": "job", "icon": "chip", "lon": 127.0750, "lat": 37.2225, "kb": "4159000000", "desc": "경기 남부 반도체 메가 클러스터 핵심축"},
    {"id": "pyeongtaek_semi", "name": "삼성 평택캠퍼스", "kind": "job", "icon": "chip", "lon": 127.0580, "lat": 37.0410, "kb": "4122000000", "desc": "고덕국제신도시·반도체 생산 거점"},
    {"id": "namsan", "name": "남산타워", "kind": "spot", "icon": "pin", "lon": 126.9882, "lat": 37.5478, "kb": "1117000000", "desc": "서울 중심 조망·용산공원 인접"},
    {"id": "lotte", "name": "롯데월드타워", "kind": "spot", "icon": "tower", "lon": 127.1025, "lat": 37.5125, "kb": "1171000000", "desc": "잠실 랜드마크·2·8호선 교통 요충지"},
    {"id": "seoulforest", "name": "서울숲·성수", "kind": "spot", "icon": "park", "lon": 127.0375, "lat": 37.5444, "kb": "1120000000", "desc": "한강변 하이엔드 주거·성수 신흥 업무지"},
    {"id": "banpo_park", "name": "반포 한강공원", "kind": "spot", "icon": "park", "lon": 126.9958, "lat": 37.5105, "kb": "1165000000", "desc": "래미안 원베일리·아크로리버파크 한강벨트"},
    {"id": "mokdong", "name": "목동 학군·재건축", "kind": "spot", "icon": "pin", "lon": 126.8715, "lat": 37.5315, "kb": "1147000000", "desc": "서남권 대표 학군·14개 신시가지 재건축"},
    {"id": "gwacheon_gov", "name": "정부과천청사", "kind": "spot", "icon": "office", "lon": 126.9896, "lat": 37.4265, "kb": "4129000000", "desc": "준강남 신축·GTX-C 예정 핵심 거점"},
    {"id": "ilsan_lake", "name": "일산 호수공원", "kind": "spot", "icon": "park", "lon": 126.7660, "lat": 37.6562, "kb": "4128500000", "desc": "1기 신도시 선도지구·GTX-A 킨텍스역 인접"},
    {"id": "gwanggyo_lake", "name": "광교 호수공원", "kind": "spot", "icon": "park", "lon": 127.0650, "lat": 37.2835, "kb": "4111700000", "desc": "경기도청 신청사·신분당선 광교 핵심 주거지"},
    {"id": "suwon_hwaseong", "name": "수원 화성", "kind": "spot", "icon": "pin", "lon": 127.0150, "lat": 37.2870, "kb": "4111500000", "desc": "수원 원도심 정비사업·수원역 GTX-C 예정"},
    {"id": "dongtan_lake", "name": "동탄 호수공원", "kind": "spot", "icon": "park", "lon": 127.1055, "lat": 37.1695, "kb": "4159000000", "desc": "동탄2신도시 남부·GTX-A/SRT 동탄역 생활권"},
    {"id": "hanam_starfield", "name": "하남 미사·스타필드", "kind": "spot", "icon": "pin", "lon": 127.2238, "lat": 37.5455, "kb": "4145000000", "desc": "5호선 연장·한강변 미사강변도시"},
    {"id": "gimpo_airport", "name": "김포공항", "kind": "spot", "icon": "airport", "lon": 126.7944, "lat": 37.5587, "kb": "1150000000", "desc": "5·9호선·공항철도·김포골드·서해선 5중 환승"},
    {"id": "yongin_cluster", "name": "용인 반도체 산단", "kind": "job", "icon": "chip", "lon": 127.2550, "lat": 37.1850, "kb": "4146100000", "desc": "처인구 남사·원삼 국가 반도체 메가 산단"},
]


def _clean_topo_ring(coords: list[list[float]], prec: int = 5) -> list[tuple[float, float]]:
    pts = [(round(float(c[0]), prec), round(float(c[1]), prec)) for c in coords]
    out: list[tuple[float, float]] = []
    for pt in pts:
        if not out or out[-1] != pt:
            out.append(pt)
    if len(out) >= 2 and out[0] == out[-1]:
        out.pop()
    changed = True
    while changed and len(out) >= 3:
        changed = False
        nxt: list[tuple[float, float]] = []
        n = len(out)
        for i in range(n):
            if out[(i - 1) % n] == out[(i + 1) % n]:
                changed = True
                continue
            nxt.append(out[i])
        out = nxt
    if len(out) < 3:
        return []
    out.append(out[0])
    return out


def _simplify_dongs_topology(
    by_gu_raw: dict[str, list[dict[str, Any]]],
    default_eps: float = 0.0006,
    min_ring_area: float = 1e-6 * (1 + 1e-6),
    protect_points: list[tuple[float, float]] | None = None,
) -> dict[str, list[dict[str, Any]]]:
    """행정동 경계 전체를 단일 전역 공유-아크 위상 그래프로 단순화해 구·동 간 겹침·자체교차·되돌림 엣지 0건 및 보호 좌표 소속 보존 보장."""
    def _pip_r(x: float, y: float, ring: list[tuple[float, float]]) -> bool:
        ins = False
        for idx in range(len(ring) - 1):
            x1, y1 = ring[idx]
            x2, y2 = ring[idx + 1]
            if ((y1 > y) != (y2 > y)) and (x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-18) + x1):
                ins = not ins
        return ins
    def _orient(a: tuple[float, float], b: tuple[float, float], c: tuple[float, float]) -> float:
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    def _on_seg(a: tuple[float, float], b: tuple[float, float], p: tuple[float, float]) -> bool:
        return (
            min(a[0], b[0]) - 1e-12 <= p[0] <= max(a[0], b[0]) + 1e-12
            and min(a[1], b[1]) - 1e-12 <= p[1] <= max(a[1], b[1]) + 1e-12
        )

    def _segs_bad(a: tuple[float, float], b: tuple[float, float], c: tuple[float, float], d: tuple[float, float]) -> bool:
        if max(a[0], b[0]) < min(c[0], d[0]) - 1e-12 or max(c[0], d[0]) < min(a[0], b[0]) - 1e-12:
            return False
        if max(a[1], b[1]) < min(c[1], d[1]) - 1e-12 or max(c[1], d[1]) < min(a[1], b[1]) - 1e-12:
            return False
        o1, o2 = _orient(a, b, c), _orient(a, b, d)
        o3, o4 = _orient(c, d, a), _orient(c, d, b)
        eps = 1e-13
        if ((o1 > eps and o2 < -eps) or (o1 < -eps and o2 > eps)) and ((o3 > eps and o4 < -eps) or (o3 < -eps and o4 > eps)):
            return True
        if a == c or a == d or b == c or b == d:
            if abs(o1) <= eps and abs(o2) <= eps:
                if a == c:
                    return (b[0] - a[0]) * (d[0] - c[0]) + (b[1] - a[1]) * (d[1] - c[1]) > 0
                if a == d:
                    return (b[0] - a[0]) * (c[0] - d[0]) + (b[1] - a[1]) * (c[1] - d[1]) > 0
                if b == c:
                    return (a[0] - b[0]) * (d[0] - c[0]) + (a[1] - b[1]) * (d[1] - c[1]) > 0
                if b == d:
                    return (a[0] - b[0]) * (c[0] - d[0]) + (a[1] - b[1]) * (c[1] - d[1]) > 0
            return False
        return (
            (abs(o1) <= eps and _on_seg(a, b, c))
            or (abs(o2) <= eps and _on_seg(a, b, d))
            or (abs(o3) <= eps and _on_seg(c, d, a))
            or (abs(o4) <= eps and _on_seg(c, d, b))
        )

    def _dp_pts(pts: list[tuple[float, float]], eps: float) -> list[tuple[float, float]]:
        if len(pts) <= 2 or eps <= 0.0:
            return list(pts)
        a, b = pts[0], pts[-1]
        max_d, idx = -1.0, 0
        for i in range(1, len(pts) - 1):
            d = _point_line_dist([pts[i][0], pts[i][1]], [a[0], a[1]], [b[0], b[1]])
            if d > max_d:
                max_d, idx = d, i
        if max_d > eps:
            return _dp_pts(pts[: idx + 1], eps)[:-1] + _dp_pts(pts[idx:], eps)
        return [a, b]

    all_dongs: list[dict[str, Any]] = []
    for kb in sorted(by_gu_raw.keys()):
        for d in by_gu_raw[kb]:
            if d["rings"]:
                all_dongs.append({"kb": kb, "code": d["code"], "name": d["name"], "rings": d["rings"]})

    all_verts = {p for d in all_dongs for r in d["rings"] for p in r[:-1]}
    vgrid: dict[tuple[int, int], list[tuple[float, float]]] = defaultdict(list)
    for v in all_verts:
        vgrid[(int(math.floor(v[0] / 0.005)), int(math.floor(v[1] / 0.005)))].append(v)
    tol = 3.5e-5
    for d in all_dongs:
        snapped = []
        for r in d["rings"]:
            nr: list[tuple[float, float]] = []
            for i in range(len(r) - 1):
                a, b = r[i], r[i + 1]
                nr.append(a)
                dx, dy = b[0] - a[0], b[1] - a[1]
                lsq = dx * dx + dy * dy
                if lsq <= 1e-14:
                    continue
                mnx, mxx = min(a[0], b[0]), max(a[0], b[0])
                mny, mxy = min(a[1], b[1]), max(a[1], b[1])
                ins_pts = []
                for gx in range(int(math.floor((mnx - tol) / 0.005)), int(math.floor((mxx + tol) / 0.005)) + 1):
                    for gy in range(int(math.floor((mny - tol) / 0.005)), int(math.floor((mxy + tol) / 0.005)) + 1):
                        for v in vgrid.get((gx, gy), ()):
                            if v == a or v == b:
                                continue
                            t = ((v[0] - a[0]) * dx + (v[1] - a[1]) * dy) / lsq
                            if 0.0001 < t < 0.9999 and math.hypot(v[0] - (a[0] + t * dx), v[1] - (a[1] + t * dy)) <= tol:
                                ins_pts.append((t, v))
                for _, v in sorted(ins_pts, key=lambda x: x[0]):
                    if nr[-1] != v:
                        nr.append(v)
            nr.append(nr[0])
            cleaned = _clean_topo_ring([[p[0], p[1]] for p in nr])
            if cleaned:
                snapped.append(cleaned)
        d["rings"] = snapped

    nbrs: dict[tuple[float, float], set[tuple[float, float]]] = defaultdict(set)
    owners: dict[tuple[tuple[float, float], tuple[float, float]], set[tuple[int, int]]] = defaultdict(set)
    for di, d in enumerate(all_dongs):
        for ri, r in enumerate(d["rings"]):
            for i in range(len(r) - 1):
                u, v = r[i], r[i + 1]
                if u == v:
                    continue
                nbrs[u].add(v)
                nbrs[v].add(u)
                owners[(u, v) if u < v else (v, u)].add((di, ri))
    juncs = {
        v for v, ns in nbrs.items()
        if len(ns) != 2 or owners[(v, list(ns)[0]) if v < list(ns)[0] else (list(ns)[0], v)] != owners[(v, list(ns)[1]) if v < list(ns)[1] else (list(ns)[1], v)]
    }
    arcs: dict[tuple[tuple[float, float], ...], list[tuple[float, float]]] = {}
    ring_refs = []
    for d in all_dongs:
        dr = []
        for r in d["rings"]:
            pts = r[:-1]
            n = len(pts)
            jidx = [i for i, p in enumerate(pts) if p in juncs]
            refs = []
            if not jidx:
                mi = min(range(n), key=lambda i: pts[i])
                rot = pts[mi:] + pts[:mi]
                mid = n // 2
                segs_iter = (rot[: mid + 1], rot[mid:] + [rot[0]])
            else:
                s0 = jidx[0]
                rot = pts[s0:] + pts[:s0]
                rj = [i for i, p in enumerate(rot) if p in juncs] + [n]
                segs_iter = tuple(rot[rj[k] : rj[k + 1]] + [rot[rj[k + 1] % n]] for k in range(len(rj) - 1))
            for seg in segs_iter:
                if len(seg) < 2:
                    continue
                rev = tuple(seg) > tuple(reversed(seg))
                ck = tuple(reversed(seg)) if rev else tuple(seg)
                arcs[ck] = list(ck)
                refs.append((ck, rev))
            dr.append(refs)
        ring_refs.append(dr)

    aeps = {k: default_eps for k in arcs}
    # P2-04: 단순화 전 원천 폴리곤 소속 보호 좌표(212개 대표 단지) 기록 → 단순화로 인한 동 소속 변이 0건 보장!
    orig_pt_owners: list[tuple[float, float, int]] = []
    if protect_points:
        for px_, py_ in protect_points:
            for di, d in enumerate(all_dongs):
                if any(_pip_r(px_, py_, r) for r in d["rings"]):
                    orig_pt_owners.append((px_, py_, di))
                    break
    for _ in range(14):
        asimp = {k: _dp_pts(pts, aeps[k]) for k, pts in arcs.items()}
        bad: set[tuple[tuple[float, float], ...]] = set()
        segs_list = []
        grid: dict[tuple[int, int], list[int]] = defaultdict(list)
        for ak, pts in asimp.items():
            for i in range(len(pts) - 1):
                a, b = pts[i], pts[i + 1]
                if a == b:
                    continue
                si = len(segs_list)
                mnx, mxx = min(a[0], b[0]), max(a[0], b[0])
                mny, mxy = min(a[1], b[1]), max(a[1], b[1])
                segs_list.append((ak, i, a, b, mnx, mny, mxx, mxy))
                for gx in range(int(math.floor(mnx / 0.008)), int(math.floor(mxx / 0.008)) + 1):
                    for gy in range(int(math.floor(mny / 0.008)), int(math.floor(mxy / 0.008)) + 1):
                        grid[(gx, gy)].append(si)
        seen_p: set[tuple[int, int]] = set()
        for bkt in grid.values():
            for ii in range(len(bkt)):
                s1 = bkt[ii]
                ak1, i1, a1, b1, mnx1, mny1, mxx1, mxy1 = segs_list[s1]
                for jj in range(ii + 1, len(bkt)):
                    s2 = bkt[jj]
                    pk = (s1, s2) if s1 < s2 else (s2, s1)
                    if pk in seen_p:
                        continue
                    seen_p.add(pk)
                    ak2, i2, a2, b2, mnx2, mny2, mxx2, mxy2 = segs_list[s2]
                    if mxx1 < mnx2 - 1e-12 or mxx2 < mnx1 - 1e-12 or mxy1 < mny2 - 1e-12 or mxy2 < mny1 - 1e-12:
                        continue
                    if ak1 == ak2 and abs(i1 - i2) == 1:
                        if _segs_bad(a1, b1, a2, b2):
                            bad.add(ak1)
                        continue
                    if _segs_bad(a1, b1, a2, b2):
                        bad.add(ak1)
                        bad.add(ak2)
        for di in range(len(all_dongs)):
            for refs in ring_refs[di]:
                rr: list[tuple[float, float]] = []
                for ak, is_rev in refs:
                    sg = list(reversed(asimp[ak])) if is_rev else asimp[ak]
                    rr.extend(sg[1:] if rr else sg)
                pts_r = rr[:-1] if len(rr) > 1 and rr[0] == rr[-1] else rr
                nr_len = len(pts_r)
                if nr_len < 3 or _ring_area([[p[0], p[1]] for p in pts_r + [pts_r[0]]]) <= min_ring_area:
                    for ak, _ in refs:
                        bad.add(ak)
                    continue
                for k_i in range(nr_len):
                    if pts_r[(k_i - 1) % nr_len] == pts_r[(k_i + 1) % nr_len]:
                        for ak, _ in refs:
                            bad.add(ak)
                        break
        if orig_pt_owners:
            for px_, py_, di in orig_pt_owners:
                still_in = False
                for refs in ring_refs[di]:
                    rr_p: list[tuple[float, float]] = []
                    for ak, is_rev in refs:
                        sg = list(reversed(asimp[ak])) if is_rev else asimp[ak]
                        rr_p.extend(sg[1:] if rr_p else sg)
                    if rr_p and rr_p[0] != rr_p[-1]:
                        rr_p.append(rr_p[0])
                    if len(rr_p) >= 4 and _pip_r(px_, py_, rr_p):
                        still_in = True
                        break
                if not still_in:
                    for refs in ring_refs[di]:
                        for ak, _ in refs:
                            bad.add(ak)
        if not bad:
            break
        prog = False
        for ak in bad:
            if aeps[ak] > 0.0:
                aeps[ak] = 0.0 if aeps[ak] <= 0.00004 else aeps[ak] * 0.45
                prog = True
        if not prog:
            break

    asimp = {k: _dp_pts(pts, aeps[k]) for k, pts in arcs.items()}
    by_gu_out: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for di, d in enumerate(all_dongs):
        polys = []
        for refs in ring_refs[di]:
            rr: list[list[float]] = []
            for ak, is_rev in refs:
                sg = list(reversed(asimp[ak])) if is_rev else asimp[ak]
                rr.extend([[p[0], p[1]] for p in (sg[1:] if rr else sg)])
            if rr and rr[0] != rr[-1]:
                rr.append(rr[0])
            cleaned_rr = _clean_topo_ring(rr)
            if cleaned_rr:
                polys.append([[p[0], p[1]] for p in cleaned_rr])
        if polys:
            by_gu_out[d["kb"]].append({
                "code": d["code"],
                "name": d["name"],
                "centroid": _ring_centroid(polys[0]),
                "polys": polys,
            })
    return {kb: by_gu_out[kb] for kb in sorted(by_gu_out.keys())}


def _dissolve_dongs_to_regions(unified_by_gu: dict[str, list[dict[str, Any]]]) -> dict[str, list[list[list[float]]]]:
    """단일 공유-아크 행정동 위상 그래프에서 내부 경계 반변(u->v / v->u)을 상쇄해 67개 구·시 외곽 경계(0교차·0자체교차·0겹침) 생성."""
    def _signed_area(pts: list[tuple[float, float]]) -> float:
        return 0.5 * sum(pts[i][0] * pts[i + 1][1] - pts[i + 1][0] * pts[i][1] for i in range(len(pts) - 1))

    reg_raw: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for kb, dlist in sorted(unified_by_gu.items()):
        edge_cnt: dict[tuple[tuple[float, float], tuple[float, float]], int] = defaultdict(int)
        for d in dlist:
            for r in d.get("polys") or []:
                pts = [(float(p[0]), float(p[1])) for p in r]
                if len(pts) < 4:
                    continue
                if _signed_area(pts) < 0:
                    pts = list(reversed(pts))
                for i in range(len(pts) - 1):
                    u, v = pts[i], pts[i + 1]
                    if u == v:
                        continue
                    if edge_cnt[(v, u)] > 0:
                        edge_cnt[(v, u)] -= 1
                    else:
                        edge_cnt[(u, v)] += 1
        out_adj: dict[tuple[float, float], list[tuple[float, float]]] = defaultdict(list)
        for (u, v), cnt in edge_cnt.items():
            for _ in range(cnt):
                out_adj[u].append(v)
        outer_rings: list[list[tuple[float, float]]] = []
        while any(out_adj.values()):
            u0 = next(u for u, vs in out_adj.items() if vs)
            v0 = out_adj[u0].pop()
            cyc = [u0, v0]
            while cyc[-1] != u0:
                cur, prev = cyc[-1], cyc[-2]
                cands = out_adj[cur]
                if not cands:
                    break
                if len(cands) == 1:
                    nxt = cands.pop()
                else:
                    in_ang = math.atan2(prev[1] - cur[1], prev[0] - cur[0])
                    best_i = min(
                        range(len(cands)),
                        key=lambda idx: (math.atan2(cands[idx][1] - cur[1], cands[idx][0] - cur[0]) - in_ang) % (2 * math.pi),
                    )
                    nxt = cands.pop(best_i)
                cyc.append(nxt)
            if cyc[-1] == u0 and _signed_area(cyc) > 1e-6:
                cleaned = _clean_topo_ring([[p[0], p[1]] for p in cyc])
                if cleaned:
                    outer_rings.append(cleaned)
        reg_raw[kb].append({"code": kb, "name": kb, "rings": outer_rings})
    reg_simp = _simplify_dongs_topology(reg_raw, default_eps=0.0014, min_ring_area=1e-6 * (1 + 1e-6))
    out: dict[str, list[list[list[float]]]] = {}
    for kb, dl in reg_simp.items():
        polys = sorted(dl[0]["polys"], key=lambda p: _ring_area(p), reverse=True)
        out[kb] = polys
    return out


def build_capital_topology_from_geojson(
    admdong_raw: dict[str, Any],
) -> tuple[dict[str, list[dict[str, Any]]], dict[str, list[dict[str, Any]]], dict[str, list[list[list[float]]]]]:
    """2026-10-01 전국 행정동 GeoJSON에서 서울 25구(427동) + 경기 42시·구(602동) + 67개 구·시 개요 경계를
    단일 통합 공유-아크 위상 그래프로 생성(시·도 경계·구·동 간 겹침·교차·자체교차 0건 보장)."""
    prefix_map = {kb[:5]: kb for kb, _, _ in GG_NAME_TO_KB.values()}
    for p in ("41192", "41194", "41196"):
        prefix_map[p] = "4119000000"
    for p in ("41591", "41593", "41595", "41597"):
        prefix_map[p] = "4159000000"
    for kb, _ in SEOUL_NAME_TO_KB.values():
        prefix_map[kb[:5]] = kb

    by_gu_raw: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for feat in admdong_raw.get("features") or []:
        props = feat.get("properties") or {}
        cd2 = str(props.get("adm_cd2") or "").strip()
        kb = prefix_map.get(cd2[:5])
        if not kb:
            continue
        adm_nm = str(props.get("adm_nm") or "").strip().split()[-1]
        geom = feat.get("geometry") or {}
        raw_polys = [geom.get("coordinates")] if geom.get("type") == "Polygon" else (geom.get("coordinates") or [])
        rings = [
            r for poly in raw_polys if poly
            for r in (_clean_topo_ring(poly[0]),)
            if r and _ring_area([[p[0], p[1]] for p in r]) > 1.1e-6
        ]
        if not rings:
            cands = [_clean_topo_ring(p[0]) for p in raw_polys if p]
            best = max(cands, key=lambda r: _ring_area([[p[0], p[1]] for p in r]) if r else 0.0, default=[])
            if best and _ring_area([[p[0], p[1]] for p in best]) > 1e-6 * (1 + 1e-6):
                rings = [best]
        if rings:
            by_gu_raw[kb].append({"code": cd2, "name": adm_nm, "rings": rings})

    from re_desk.catalog import REGION_CATALOG
    protect_pts = [
        (float(cx["lon"]), float(cx["lat"]))
        for info in REGION_CATALOG.values()
        for dg in info.get("dongs") or []
        for cx in dg.get("complexes") or []
    ]
    unified = _simplify_dongs_topology(by_gu_raw, default_eps=0.00055, min_ring_area=1e-6 * (1 + 1e-6), protect_points=protect_pts)
    seoul_by_gu = {kb: unified[kb] for kb in sorted(unified.keys()) if kb.startswith("11")}
    gg_by_gu = {kb: unified[kb] for kb in sorted(unified.keys()) if kb.startswith("41")}
    regions_polys = _dissolve_dongs_to_regions(unified)
    return seoul_by_gu, gg_by_gu, regions_polys


def build_seoul_dongs_from_geojson(
    dongs_raw: dict[str, Any],
    seoul_gu_by_kostat_prefix: dict[str, str] | None = None,
) -> dict[str, list[dict[str, Any]]]:
    """행정동 GeoJSON(2026 adm_cd2 또는 KOSTAT 2013)에서 서울 25구 행정동을 공유-아크 위상 보존 단순화(0겹침·0자체교차)로 생성."""
    prefix_map: dict[str, str] = {}
    for kb, _ in SEOUL_NAME_TO_KB.values():
        prefix_map[kb[:5]] = kb
    if seoul_gu_by_kostat_prefix:
        prefix_map.update(seoul_gu_by_kostat_prefix)
    by_gu_raw: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for feat in dongs_raw.get("features") or []:
        props = feat.get("properties") or {}
        d_code = str(props.get("adm_cd2") or props.get("code") or "").strip()
        if not d_code:
            continue
        kb_code = prefix_map.get(d_code[:5])
        if not kb_code or not kb_code.startswith("11"):
            continue
        raw_nm = str(props.get("adm_nm") or props.get("name") or "").strip()
        d_name = raw_nm.split()[-1] if raw_nm else ""
        geom = feat.get("geometry") or {}
        raw_polys = [geom.get("coordinates")] if geom.get("type") == "Polygon" else (geom.get("coordinates") or [])
        rings = [
            r for poly in raw_polys if poly
            for r in (_clean_topo_ring(poly[0]),)
            if r and _ring_area([[p[0], p[1]] for p in r]) > 1.1e-6
        ]
        if not rings:
            cands = [_clean_topo_ring(p[0]) for p in raw_polys if p]
            best = max(cands, key=lambda r: _ring_area([[p[0], p[1]] for p in r]) if r else 0.0, default=[])
            if best and _ring_area([[p[0], p[1]] for p in best]) > 1e-6 * (1 + 1e-6):
                rings = [best]
        if rings:
            by_gu_raw[kb_code].append({"code": d_code, "name": d_name, "rings": rings})
    return _simplify_dongs_topology(by_gu_raw, default_eps=0.00055, min_ring_area=1e-6 * (1 + 1e-6))


def build_gyeonggi_dongs_from_geojson(admdong_raw: dict[str, Any]) -> dict[str, list[dict[str, Any]]]:
    """2026-10-01 행정동 GeoJSON에서 경기 42시·구 602개 행정동을 공유 아크 위상 보존 단순화(0겹침·0자체교차)로 생성."""
    prefix_map = {kb[:5]: kb for kb, _, _ in GG_NAME_TO_KB.values()}
    for p in ("41192", "41194", "41196"):
        prefix_map[p] = "4119000000"
    for p in ("41591", "41593", "41595", "41597"):
        prefix_map[p] = "4159000000"

    by_gu_raw: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for feat in admdong_raw.get("features") or []:
        props = feat.get("properties") or {}
        cd2 = str(props.get("adm_cd2") or "").strip()
        if not cd2.startswith("41"):
            continue
        kb = prefix_map.get(cd2[:5])
        if not kb:
            continue
        adm_nm = str(props.get("adm_nm") or "").strip().split()[-1]
        geom = feat.get("geometry") or {}
        raw_polys = [geom.get("coordinates")] if geom.get("type") == "Polygon" else (geom.get("coordinates") or [])
        rings = [
            r for poly in raw_polys if poly
            for r in (_clean_topo_ring(poly[0]),)
            if r and _ring_area([[p[0], p[1]] for p in r]) > 1.1e-6
        ]
        if not rings:
            cands = [_clean_topo_ring(p[0]) for p in raw_polys if p]
            best = max(cands, key=lambda r: _ring_area([[p[0], p[1]] for p in r]) if r else 0.0, default=[])
            if best and _ring_area([[p[0], p[1]] for p in best]) > 1e-6 * (1 + 1e-6):
                rings = [best]
        by_gu_raw[kb].append({"code": cd2, "name": adm_nm, "rings": rings})
    return _simplify_dongs_topology(by_gu_raw, default_eps=0.0006, min_ring_area=1e-6 * (1 + 1e-6))


def assemble_capital_geo(
    regions: list[dict[str, Any]],
    dongs_by_gu: dict[str, list[dict[str, Any]]],
    gg_dongs_by_gu: dict[str, list[dict[str, Any]]],
) -> dict[str, Any]:
    """Assemble capital_re.json payload deterministically (single source of truth for builder & parity checks)."""
    all_xs = [r["bbox"][0] for r in regions] + [r["bbox"][2] for r in regions]
    all_ys = [r["bbox"][1] for r in regions] + [r["bbox"][3] for r in regions]
    seoul_only = [r for r in regions if r["sido"] == "서울"]
    s_xs = [r["bbox"][0] for r in seoul_only] + [r["bbox"][2] for r in seoul_only]
    s_ys = [r["bbox"][1] for r in seoul_only] + [r["bbox"][3] for r in seoul_only]
    rivers = build_rivers()
    clip_seams = _build_clip_seams(regions, rivers)
    dong_manifest = _build_dong_manifest(dongs_by_gu, gg_dongs_by_gu)
    return {
        "meta": {
            "source": "통계청(KOSTAT) 2026 통합 행정동 경계(서울 427동 · 경기 602동 · 67시·구 통합 위상) + 수도권 교통·지형 레이어",
            "seoul_boundary_year": 2026,
            "gyeonggi_boundary_year": 2026,
            "seoul_count": len(seoul_only),
            "gyeonggi_count": len(regions) - len(seoul_only),
            "bounds_all": [round(min(all_xs), 4), round(min(all_ys), 4), round(max(all_xs), 4), round(max(all_ys), 4)],
            "bounds_seoul": [round(min(s_xs), 4), round(min(s_ys), 4), round(max(s_xs), 4), round(max(s_ys), 4)],
            "dong_manifest": dong_manifest,
        },
        "regions": regions,
        "rivers": rivers,
        "clip_seams": clip_seams,
        "bridges": BRIDGES,
        "highways": HIGHWAYS,
        "subway_lines": SUBWAY_LINES,
        "landmarks": LANDMARKS,
    }


def build_geo_assets(admdong_path: Path | None = None) -> tuple[Path, Path, Path]:
    ensure_dirs()
    if admdong_path and admdong_path.is_file():
        admdong_raw = json.loads(admdong_path.read_text(encoding="utf-8"))
    else:
        print("[geo_builder] 2026-10-01 전국 행정동(서울 427동 + 경기 602동) 경계 다운로드...")
        admdong_raw = _fetch_json(ADMDONG_2026_URL)

    dongs_by_gu, gg_dongs_by_gu, regions_polys = build_capital_topology_from_geojson(admdong_raw)

    regions: list[dict[str, Any]] = []
    # 1. 서울 25개구
    for name, (kb_code, zone) in SEOUL_NAME_TO_KB.items():
        polys = regions_polys.get(kb_code)
        if not polys:
            continue
        regions.append({
            "kb_code": kb_code,
            "kostat_code": kb_code[:5],
            "sido": "서울",
            "name": name,
            "short": re.sub(r"구$", "", name) if len(name) > 2 else name,
            "zone": zone,
            "centroid": _ring_centroid(polys[0]),
            "bbox": _bbox_of_polys(polys),
            "polys": polys,
        })

    # 2. 경기도 42시·구
    seen_gg: set[str] = set()
    for kb_code, display_name, zone in GG_NAME_TO_KB.values():
        if kb_code in seen_gg:
            continue
        seen_gg.add(kb_code)
        polys = regions_polys.get(kb_code)
        if not polys:
            continue
        if " " in display_name:
            parts = display_name.split()
            city_s = re.sub(r"시$", "", parts[0])
            gu_s = re.sub(r"구$", "", parts[-1])
            short = f"{city_s} {gu_s}" if city_s in ("수원", "안산", "안양", "성남", "고양", "용인") else gu_s
            if gu_s in ("분당", "수지", "기흥", "처인", "일산동", "일산서", "덕양"):
                short = gu_s
        else:
            short = re.sub(r"[시군]$", "", display_name)
        regions.append({
            "kb_code": kb_code,
            "kostat_code": kb_code[:5],
            "sido": "경기",
            "name": display_name,
            "short": short,
            "zone": zone,
            "centroid": _ring_centroid(polys[0]),
            "bbox": _bbox_of_polys(polys),
            "polys": polys,
        })

    seoul_only = [r for r in regions if r["sido"] == "서울"]
    main_payload = assemble_capital_geo(regions, dongs_by_gu, gg_dongs_by_gu)
    rivers = main_payload["rivers"]
    GEO_MAIN_PATH.write_text(json.dumps(main_payload, ensure_ascii=False, separators=(",", ":")), encoding="utf-8", newline="\n")
    GEO_SEOUL_DONGS_PATH.write_text(
        json.dumps({"by_gu": dongs_by_gu}, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
        newline="\n",
    )
    GEO_GYEONGGI_DONGS_PATH.write_text(
        json.dumps({"by_gu": gg_dongs_by_gu}, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
        newline="\n",
    )
    print(
        f"[geo_builder] 완료: {GEO_MAIN_PATH.name} ({GEO_MAIN_PATH.stat().st_size / 1024:.1f} KB, "
        f"서울 {len(seoul_only)}구 + 경기 {len(regions) - len(seoul_only)}시·구, 수계 {len(rivers)}개), "
        f"{GEO_SEOUL_DONGS_PATH.name} ({sum(len(v) for v in dongs_by_gu.values())}동), "
        f"{GEO_GYEONGGI_DONGS_PATH.name} ({sum(len(v) for v in gg_dongs_by_gu.values())}동)"
    )
    return GEO_MAIN_PATH, GEO_SEOUL_DONGS_PATH, GEO_GYEONGGI_DONGS_PATH


if __name__ == "__main__":
    build_geo_assets()
