"""geo_builder.py — 서울 25개구 + 경기도 31개 시·군(하위 구 포함) + 서울 424개 동 KOSTAT 경계 단순화
및 한강·지천·27개 한강 대교·12개 주요 고속도로/간선도로·14개 지하철/GTX 노선·22개 랜드마크 정적 지도 데이터 생성.

실행:
  python -m re_desk.geo_builder
출력:
  webapp/static/geo/capital_re.json   (수도권 시군구 경계 + 한강 + 대교 + 고속도로 + 지하철/GTX + 랜드마크)
  webapp/static/geo/seoul_dongs.json  (서울 25개구별 동 경계 미니맵용)
"""
from __future__ import annotations

import json
import math
import re
import ssl
import urllib.request
from pathlib import Path
from typing import Any

from re_desk.config import GEO_MAIN_PATH, GEO_SEOUL_DONGS_PATH, ensure_dirs

KOSTAT_SEOUL_GU_URL = (
    "https://raw.githubusercontent.com/southkorea/seoul-maps/master/kostat/2013/json/seoul_municipalities_geo_simple.json"
)
KOSTAT_SEOUL_DONG_URL = (
    "https://raw.githubusercontent.com/southkorea/seoul-maps/master/kostat/2013/json/seoul_submunicipalities_geo_simple.json"
)
KOSTAT_KR_SGG_URL = (
    "https://raw.githubusercontent.com/southkorea/southkorea-maps/master/kostat/2018/json/skorea-municipalities-2018-geo.json"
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


# ── 한강 본류 및 주요 지천 폴리라인 ([lon, lat]) ─────────────────────────────
RIVERS: list[dict[str, Any]] = [
    {
        "id": "han_river",
        "name": "한강",
        "kind": "main",
        "width": 6.5,
        "coords": [
            [126.645, 37.685], [126.685, 37.658], [126.730, 37.630], [126.774, 37.602],
            [126.808, 37.590], [126.826, 37.585], [126.854, 37.571], [126.879, 37.559],
            [126.890, 37.552], [126.903, 37.544], [126.921, 37.539], [126.937, 37.530],
            [126.949, 37.526], [126.959, 37.519], [126.982, 37.511], [126.996, 37.515],
            [127.012, 37.527], [127.022, 37.536], [127.035, 37.537], [127.057, 37.531],
            [127.064, 37.526], [127.092, 37.524], [127.103, 37.534], [127.114, 37.547],
            [127.121, 37.558], [127.131, 37.572], [127.152, 37.579], [127.185, 37.577],
            [127.216, 37.575], [127.247, 37.558], [127.285, 37.528], [127.320, 37.527],
            [127.382, 37.518], [127.450, 37.492],
        ],
    },
    {
        "id": "bukhan_river",
        "name": "북한강",
        "kind": "tributary",
        "width": 3.4,
        "coords": [
            [127.320, 37.527], [127.345, 37.580], [127.375, 37.655],
            [127.425, 37.720], [127.515, 37.785], [127.545, 37.845],
        ],
    },
    {
        "id": "anyangcheon",
        "name": "안양천",
        "kind": "tributary",
        "width": 2.2,
        "coords": [
            [126.885, 37.552], [126.881, 37.525], [126.875, 37.495],
            [126.877, 37.460], [126.900, 37.425], [126.925, 37.392],
        ],
    },
    {
        "id": "jungnangcheon",
        "name": "중랑천",
        "kind": "tributary",
        "width": 2.2,
        "coords": [
            [127.032, 37.537], [127.055, 37.556], [127.068, 37.590],
            [127.060, 37.630], [127.055, 37.675], [127.050, 37.740],
        ],
    },
    {
        "id": "tancheon",
        "name": "탄천",
        "kind": "tributary",
        "width": 2.2,
        "coords": [
            [127.070, 37.520], [127.082, 37.492], [127.108, 37.450],
            [127.118, 37.395], [127.112, 37.345], [127.110, 37.295],
        ],
    },
    {
        "id": "imjin_river",
        "name": "임진강",
        "kind": "tributary",
        "width": 3.0,
        "coords": [
            [126.645, 37.685], [126.705, 37.775], [126.765, 37.855],
            [126.860, 37.930], [127.005, 38.015], [127.065, 38.095],
        ],
    },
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


def build_geo_assets() -> tuple[Path, Path]:
    ensure_dirs()
    print("[geo_builder] KOSTAT 서울 25개구 경계 다운로드...")
    seoul_raw = _fetch_json(KOSTAT_SEOUL_GU_URL)
    print("[geo_builder] KOSTAT 전국 시군구(경기도) 경계 다운로드...")
    kr_raw = _fetch_json(KOSTAT_KR_SGG_URL)
    print("[geo_builder] KOSTAT 서울 424개 동 경계 다운로드...")
    dongs_raw = _fetch_json(KOSTAT_SEOUL_DONG_URL)

    regions: list[dict[str, Any]] = []
    seoul_gu_by_kostat_prefix: dict[str, str] = {}

    # 1. 서울 25개구
    for feat in seoul_raw.get("features") or []:
        props = feat.get("properties") or {}
        name = str(props.get("name") or "").strip()
        kostat_code = str(props.get("code") or "").strip()
        if name not in SEOUL_NAME_TO_KB:
            continue
        kb_code, zone = SEOUL_NAME_TO_KB[name]
        polys = _extract_polygons(feat.get("geometry") or {}, eps=0.0007, min_area=1e-6)
        if not polys:
            continue
        centroid = _ring_centroid(polys[0])
        bbox = _bbox_of_polys(polys)
        seoul_gu_by_kostat_prefix[kostat_code] = kb_code
        regions.append({
            "kb_code": kb_code,
            "kostat_code": kostat_code,
            "sido": "서울",
            "name": name,
            "short": re.sub(r"구$", "", name) if len(name) > 2 else name,
            "zone": zone,
            "centroid": centroid,
            "bbox": bbox,
            "polys": polys,
        })

    # 2. 경기도 시·군·구 (KOSTAT code starts with '31' in 2018 KOSTAT)
    seen_gg = set()
    for feat in kr_raw.get("features") or []:
        props = feat.get("properties") or {}
        kostat_code = str(props.get("code") or "").strip()
        if not kostat_code.startswith("31"):
            continue
        raw_name = str(props.get("name") or "").strip().replace(" ", "")
        if raw_name not in GG_NAME_TO_KB:
            continue
        kb_code, display_name, zone = GG_NAME_TO_KB[raw_name]
        if kb_code in seen_gg:
            continue
        seen_gg.add(kb_code)
        polys = _extract_polygons(feat.get("geometry") or {}, eps=0.0022, min_area=2e-5)
        if not polys:
            continue
        centroid = _ring_centroid(polys[0])
        bbox = _bbox_of_polys(polys)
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
            "kostat_code": kostat_code,
            "sido": "경기",
            "name": display_name,
            "short": short,
            "zone": zone,
            "centroid": centroid,
            "bbox": bbox,
            "polys": polys,
        })

    # Compute overall bounds
    all_xs = [r["bbox"][0] for r in regions] + [r["bbox"][2] for r in regions]
    all_ys = [r["bbox"][1] for r in regions] + [r["bbox"][3] for r in regions]
    seoul_only = [r for r in regions if r["sido"] == "서울"]
    s_xs = [r["bbox"][0] for r in seoul_only] + [r["bbox"][2] for r in seoul_only]
    s_ys = [r["bbox"][1] for r in seoul_only] + [r["bbox"][3] for r in seoul_only]

    main_payload = {
        "meta": {
            "source": "통계청(KOSTAT) 행정구역 경계 (서울 2013 · 경기 2018) + 수도권 교통·지형 레이어",
            "seoul_boundary_year": 2013,
            "gyeonggi_boundary_year": 2018,
            "seoul_count": len(seoul_only),
            "gyeonggi_count": len(regions) - len(seoul_only),
            "bounds_all": [round(min(all_xs), 4), round(min(all_ys), 4), round(max(all_xs), 4), round(max(all_ys), 4)],
            "bounds_seoul": [round(min(s_xs), 4), round(min(s_ys), 4), round(max(s_xs), 4), round(max(s_ys), 4)],
        },
        "regions": regions,
        "rivers": RIVERS,
        "bridges": BRIDGES,
        "highways": HIGHWAYS,
        "subway_lines": SUBWAY_LINES,
        "landmarks": LANDMARKS,
    }
    GEO_MAIN_PATH.write_text(json.dumps(main_payload, ensure_ascii=False, separators=(",", ":")), encoding="utf-8", newline="\n")

    # 3. 서울 25개구별 동 경계 (미니맵용)
    dongs_by_gu: dict[str, list[dict[str, Any]]] = {}
    for feat in dongs_raw.get("features") or []:
        props = feat.get("properties") or {}
        d_code = str(props.get("code") or "").strip()
        d_name = str(props.get("name") or "").strip()
        gu_prefix = d_code[:5]
        kb_code = seoul_gu_by_kostat_prefix.get(gu_prefix)
        if not kb_code:
            continue
        polys = _extract_polygons(feat.get("geometry") or {}, eps=0.0005, min_area=5e-7)
        if not polys:
            continue
        dongs_by_gu.setdefault(kb_code, []).append({
            "code": d_code,
            "name": d_name,
            "centroid": _ring_centroid(polys[0]),
            "polys": polys,
        })

    GEO_SEOUL_DONGS_PATH.write_text(
        json.dumps({"by_gu": dongs_by_gu}, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
        newline="\n",
    )
    print(
        f"[geo_builder] 완료: {GEO_MAIN_PATH.name} ({GEO_MAIN_PATH.stat().st_size / 1024:.1f} KB, "
        f"서울 {len(seoul_only)}구 + 경기 {len(regions) - len(seoul_only)}시·구), "
        f"{GEO_SEOUL_DONGS_PATH.name} ({GEO_SEOUL_DONGS_PATH.stat().st_size / 1024:.1f} KB, "
        f"{sum(len(v) for v in dongs_by_gu.values())}개 동)"
    )
    return GEO_MAIN_PATH, GEO_SEOUL_DONGS_PATH


if __name__ == "__main__":
    build_geo_assets()
