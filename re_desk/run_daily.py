"""run_daily.py — 수도권 부동산 데스크 일일 수집·결측 차단 검증·동/단지 공간 매핑·원자적 승격 파이프라인.

실행:
  python -m re_desk.run_daily          # 전체 갱신 (실패 시 직전 정상 릴리스 보존, 락 경합 시 exit 2)
  python -m re_desk.run_daily --fast   # 동일
"""
from __future__ import annotations

import argparse
import json
import logging
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

from re_desk.catalog import REGION_CATALOG, REGULATION_POLICY_META
from re_desk.collector import fetch_kb_monthly_avg_prices, fetch_kb_weekly_index, fetch_korean_rates
from re_desk.config import COMICS_DIR, GEO_GYEONGGI_DONGS_PATH, GEO_MAIN_PATH, GEO_SEOUL_DONGS_PATH, POLICY_RULES, ensure_dirs
from re_desk.db import (
    _collect_confirmed_comic_checksums,
    allocate_run_id,
    atomic_write_json,
    connect,
    detail_bucket,
    pipeline_lock,
    promote_release,
    sha256_file,
)
from re_desk.news_youtube import (
    build_default_stories,
    fetch_re_news,
    fetch_re_youtube,
    find_pii_leaks,
    load_kei_drive_inbox,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("re_desk.run_daily")

# 서울 법정동 -> KOSTAT 행정동 명시 매핑 (다대다 경계 일치 보강)
_SEOUL_ADMIN_DONG_ALIASES: dict[str, dict[str, str]] = {
    "1162000000": {  # 관악구
        "보라매동": "봉천동", "은천동": "봉천동", "성현동": "봉천동", "중앙동": "봉천동",
        "청림동": "봉천동", "행운동": "봉천동", "청룡동": "봉천동", "낙성대동": "봉천동",
        "인헌동": "봉천동", "남현동": "봉천동",
        "신림동": "신림동", "서원동": "신림동", "신원동": "신림동", "서림동": "신림동",
        "신사동": "신림동", "난곡동": "신림동", "난향동": "신림동", "조원동": "신림동",
        "대학동": "신림동", "삼성동": "신림동", "미성동": "신림동",
    },
    "1150000000": {  # 강서구
        "가양1동": "마곡동", "발산1동": "마곡동", "공항동": "마곡동", "방화1동": "마곡동",
        "염창동": "염창동·화곡동", "등촌1동": "염창동·화곡동", "등촌2동": "염창동·화곡동",
        "등촌3동": "염창동·화곡동", "화곡1동": "염창동·화곡동", "화곡본동": "염창동·화곡동",
        "우장산동": "염창동·화곡동",
    },
    "1156000000": {  # 영등포구
        "여의동": "여의도동",
        "당산1동": "당산동·문래동", "당산2동": "당산동·문래동", "문래동": "당산동·문래동",
        "신길1동": "신길동", "신길3동": "신길동", "신길4동": "신길동", "신길5동": "신길동",
        "신길6동": "신길동", "신길7동": "신길동",
    },
    "1171000000": {  # 송파구
        "잠실2동": "잠실동", "잠실3동": "잠실동", "잠실본동": "잠실동", "잠실7동": "잠실동",
        "잠실4동": "신천동", "잠실6동": "잠실동",
        "가락본동": "가락동", "가락1동": "가락동", "가락2동": "가락동", "석촌동": "가락동",
        "문정1동": "문정동", "문정2동": "문정동",
    },
    "1141000000": {  # 서대문구
        "충현동": "북아현동", "북아현동": "북아현동",
        "남가좌1동": "남가좌동(가재울)", "남가좌2동": "남가좌동(가재울)", "북가좌2동": "남가좌동(가재울)",
    },
    "1114000000": {  # 중구
        "중림동": "만리동·중림동", "회현동": "만리동·중림동",
        "신당동": "신당동", "다산동": "신당동", "약수동": "신당동", "청구동": "신당동",
        "신당5동": "신당동", "동화동": "신당동", "황학동": "신당동",
    },
    "1130500000": {  # 강북구
        "미아동": "미아동", "삼양동": "미아동", "송중동": "미아동", "삼각산동": "미아동",
        "송천동": "번동·수유동", "번1동": "번동·수유동", "번2동": "번동·수유동",
        "수유1동": "번동·수유동", "수유2동": "번동·수유동", "수유3동": "번동·수유동",
    },
}


def _pip_ring(x: float, y: float, ring: list[list[float]]) -> bool:
    inside = False
    for i in range(len(ring) - 1):
        x1, y1 = ring[i]
        x2, y2 = ring[i + 1]
        if ((y1 > y) != (y2 > y)) and (x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-18) + x1):
            inside = not inside
    return inside


def _pip_polys(x: float, y: float, polys: list[list[list[float]]]) -> bool:
    return any(_pip_ring(x, y, r) for r in polys)


_ADMIN_DONG_RE = re.compile(r"^(.+?)(?:제?\d+(?:[·\.]\d+)*|본)?(동|읍|면|가)$")


def _parse_admin_key(name: str) -> tuple[str, str] | None:
    s = re.sub(r"\([^)]*\)", "", str(name or "")).strip()
    m = _ADMIN_DONG_RE.match(s)
    if not m:
        return None
    stem = m.group(1).strip()
    suf = m.group(2)
    return (stem, suf) if len(stem) >= 2 else None


def _build_admin_dong_map(
    kb_code: str,
    dongs_out: list[dict[str, Any]],
    adm_dpolys: list[dict[str, Any]],
) -> dict[str, str]:
    """P1-03 + R7-P2-03: 서울 25구 + 경기 42시·구 행정동 폴리곤 -> 카탈로그 동 100% 일치 매핑(동·읍·면 접미사 엄격 구분 + 단지 핀 위치 최우선)."""
    if not adm_dpolys or not dongs_out:
        return {}
    mapping: dict[str, str] = {}
    aliases = _SEOUL_ADMIN_DONG_ALIASES.get(kb_code) or {}

    # 카탈로그 동별 (어간, 행정접미사) 토큰 색인 — 고덕면≠고덕동, 별내면≠별내동 원천 분리!
    tok_to_dongs: dict[tuple[str, str], list[str]] = {}
    for d in dongs_out:
        clean_d = re.sub(r"\([^)]*\)", "", str(d.get("name") or "")).strip()
        for raw_part in re.split(r"[·,/]+", clean_d):
            part = raw_part.strip()
            if not part:
                continue
            key = _parse_admin_key(part)
            if key:
                tok_to_dongs.setdefault(key, [])
                if d["name"] not in tok_to_dongs[key]:
                    tok_to_dongs[key].append(d["name"])
            elif len(part) >= 2:
                # 예: '하왕십리' 같은 접미사 생략 표기 호환
                tok_to_dongs.setdefault((part, "동"), [])
                if d["name"] not in tok_to_dongs[(part, "동")]:
                    tok_to_dongs[(part, "동")].append(d["name"])

    # 1순위: 명시적 법정동↔행정동 테이블 및 접미사 일치 매칭
    for dp in adm_dpolys:
        aname = str(dp.get("name") or "")
        if aname in aliases:
            mapping[aname] = aliases[aname]
            continue
        ak = _parse_admin_key(aname)
        if ak and ak in tok_to_dongs and len(tok_to_dongs[ak]) == 1:
            mapping[aname] = tok_to_dongs[ak][0]
        elif kb_code.startswith("11"):
            stem = aname.rstrip("0123456789동본")
            for d in dongs_out:
                if stem and len(stem) >= 2 and stem in d["name"]:
                    mapping[aname] = d["name"]
                    break

    # 2순위 (최우선 오버라이드): 실제 아파트 단지 좌표가 속한 행정동 폴리곤은 해당 단지의 동으로 강제 일치!
    # → 핀을 누르든, 핀 바로 아래 동 폴리곤을 누르든 서울·경기 67개 지역 모두 100% 동일한 동이 선택됨!
    for d in dongs_out:
        for cx in d.get("complexes") or []:
            lon, lat = float(cx["lon"]), float(cx["lat"])
            for dp in adm_dpolys:
                if _pip_polys(lon, lat, dp.get("polys") or []):
                    mapping[str(dp["name"])] = d["name"]
                    break
    return mapping


def _fmt_kb_date(raw: str) -> str:
    s = str(raw or "").strip()
    if len(s) == 8 and s.isdigit():
        try:
            dt = datetime.strptime(s, "%Y%m%d")
            return dt.strftime("%Y-%m-%d") if 2000 <= dt.year <= 2100 else ""
        except ValueError:
            return ""
    if len(s) == 10 and s[4] == "-" and s[7] == "-":
        try:
            dt = datetime.strptime(s, "%Y-%m-%d")
            return dt.strftime("%Y-%m-%d") if 2000 <= dt.year <= 2100 else ""
        except ValueError:
            return ""
    if len(s) == 6 and s.isdigit():
        try:
            dt = datetime.strptime(s + "01", "%Y%m%d")
            return dt.strftime("%Y-%m") if 2000 <= dt.year <= 2100 else ""
        except ValueError:
            return ""
    if len(s) == 7 and s[4] == "-":
        try:
            dt = datetime.strptime(s + "-01", "%Y-%m-%d")
            return dt.strftime("%Y-%m") if 2000 <= dt.year <= 2100 else ""
        except ValueError:
            return ""
    return ""


def _compute_signal(
    wow_sale: float | None,
    m1_sale: float | None,
    wow_jeonse: float | None,
    jeonse_ratio: float,
    dd_2y: float | None,
) -> tuple[int, str, list[str]]:
    score = 0
    reasons: list[str] = []
    if wow_sale is not None and wow_sale > 0.03:
        score += 1
        reasons.append(f"주간 매매 상승 ({wow_sale:+.2f}%)")
    if m1_sale is not None and m1_sale > 0.15:
        score += 1
        reasons.append(f"최근 4주 매매 상승 ({m1_sale:+.2f}%)")
    if wow_jeonse is not None and wow_jeonse > 0.02:
        score += 1
        reasons.append(f"주간 전세 동반 강세 ({wow_jeonse:+.2f}%)")
    if jeonse_ratio >= 54.0:
        score += 1
        reasons.append(f"단지·지역 참고 전세가율 하방 지지 ({jeonse_ratio:.1f}%)")
    if dd_2y is not None and dd_2y >= -2.5:
        score += 1
        reasons.append("2년 고점 근접·강세 유지")
    elif dd_2y is not None and dd_2y <= -5.0 and (wow_sale or 0.0) > 0:
        score += 1
        reasons.append(f"고점 대비 {dd_2y:.1f}% 눌림 후 반등 시도")

    if score >= 4:
        label = "상승·강세"
    elif score == 3:
        label = "회복·실수요"
    elif score == 2:
        label = "보합·관망"
    else:
        label = "조정·눌림"
    return score, label, reasons


def _load_curated_briefing(as_of_date: str) -> dict[str, Any] | None:
    """R2-P1-10 (R3): 큐레이션 JSON의 내부 기준일과 comic 날짜가 모두 as_of_date와 일치할 때만 채택."""
    p = COMICS_DIR / as_of_date / f"briefing_{as_of_date}.json"
    if not p.is_file():
        return None
    try:
        d = json.loads(p.read_text(encoding="utf-8-sig"))
    except Exception:
        return None
    if not isinstance(d, dict):
        return None
    inner_dt = str(d.get("as_of_date") or "").strip()
    if inner_dt and inner_dt != as_of_date:
        return None
    comic = d.get("comic")
    if isinstance(comic, dict):
        for k in ("date", "episode_date"):
            v = str(comic.get(k) or "").strip()
            if v and v != as_of_date:
                return None
        simg = str(comic.get("sheet_image") or "").strip()
        if "/re/comics/" in simg:
            parts = simg.split("/re/comics/", 1)[1].split("/")
            if parts and parts[0] != as_of_date:
                return None
    return d


def _run_pipeline_locked(fast: bool = False) -> dict[str, Any]:
    ensure_dirs()
    as_of_date = datetime.now().strftime("%Y-%m-%d")
    generated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    if not GEO_MAIN_PATH.is_file() or not GEO_SEOUL_DONGS_PATH.is_file() or not GEO_GYEONGGI_DONGS_PATH.is_file():
        from re_desk.geo_builder import build_geo_assets
        build_geo_assets()

    geo_main = json.loads(GEO_MAIN_PATH.read_text(encoding="utf-8"))
    geo_centroids = {r["kb_code"]: r["centroid"] for r in geo_main.get("regions") or []}
    seoul_dongs_by_gu = json.loads(GEO_SEOUL_DONGS_PATH.read_text(encoding="utf-8")).get("by_gu") or {}
    gg_dongs_by_gu = json.loads(GEO_GYEONGGI_DONGS_PATH.read_text(encoding="utf-8")).get("by_gu") or {}
    all_dongs_by_gu = {**seoul_dongs_by_gu, **gg_dongs_by_gu}

    logger.info("[re_desk] 1/5 KB부동산 주간 매매·전세 지수(서울 25구 + 경기 42시·구) 수집...")
    kb_s_sale = fetch_kb_weekly_index("1100000000", "01")
    kb_s_jnse = fetch_kb_weekly_index("1100000000", "02")
    kb_g_sale = fetch_kb_weekly_index("4100000000", "01")
    kb_g_jnse = fetch_kb_weekly_index("4100000000", "02")
    kb_avg = fetch_kb_monthly_avg_prices()

    # R2-P0-03 (R4): 전체 기간 날짜축(dates_all 및 dates_all_iso 모두) 일치·미래일 차단·0 초과 지수·월간 양수/기준월 검증!
    for label, ds in (("서울매매", kb_s_sale), ("서울전세", kb_s_jnse), ("경기매매", kb_g_sale), ("경기전세", kb_g_jnse)):
        if ds.get("error"):
            raise RuntimeError(f"KB {label} 파싱 실패({ds.get('error')}) — 승격 중단")

    def _full_dates(ds: dict[str, Any], label: str) -> list[str]:
        raw = ds.get("dates_all") if ds.get("dates_all") is not None else (ds.get("dates_52w") or [])
        norm = [_fmt_kb_date(d) for d in raw]
        raw_iso = ds.get("dates_all_iso")
        if raw_iso is not None:
            norm_iso = [_fmt_kb_date(d) for d in raw_iso]
            if norm_iso != norm:
                raise RuntimeError(f"KB {label} dates_all vs dates_all_iso 내부 불일치 — 승격 중단")
        return norm

    all_s_sale = _full_dates(kb_s_sale, "서울매매")
    all_s_jnse = _full_dates(kb_s_jnse, "서울전세")
    all_g_sale = _full_dates(kb_g_sale, "경기매매")
    all_g_jnse = _full_dates(kb_g_jnse, "경기전세")
    if not all_s_sale or not all(all_s_sale) or not (all_s_sale == all_s_jnse == all_g_sale == all_g_jnse):
        raise RuntimeError(
            f"KB 주간 전체 날짜배열 불일치/유효성 오류 (서울매매={len(all_s_sale)}/{all_s_sale[-1:]!r} "
            f"서울전세={len(all_s_jnse)}/{all_s_jnse[-1:]!r} 경기매매={len(all_g_sale)}/{all_g_sale[-1:]!r} "
            f"경기전세={len(all_g_jnse)}/{all_g_jnse[-1:]!r}) — 승격 중단"
        )
    kb_week_date = all_s_sale[-1]
    if kb_week_date > as_of_date:
        raise RuntimeError(f"KB 주간 기준일이 미래 날짜({kb_week_date} > {as_of_date}) — 승격 중단")

    if kb_avg.get("error"):
        raise RuntimeError(f"KB 월간 평균가 파싱 실패({kb_avg.get('error')}) — 승격 중단")
    kb_sale_month = _fmt_kb_date(kb_avg.get("sale_month") or "")
    kb_jeonse_month = _fmt_kb_date(kb_avg.get("jeonse_month") or "")
    today_ym = as_of_date[:7]
    if not kb_sale_month or kb_sale_month > today_ym:
        raise RuntimeError(f"KB 월간 매매 기준월 오류({kb_avg.get('sale_month')!r} / max {today_ym}) — 승격 중단")
    if kb_avg.get("jeonse_month") and (not kb_jeonse_month or kb_jeonse_month > today_ym):
        raise RuntimeError(f"KB 월간 전세 기준월 오류({kb_avg.get('jeonse_month')!r} / max {today_ym}) — 승격 중단")
    kb_month_date = kb_sale_month or kb_jeonse_month
    dates_52w = all_s_sale[-52:]

    sale_map = {**kb_s_sale.get("by_code", {}), **kb_g_sale.get("by_code", {})}
    jnse_map = {**kb_s_jnse.get("by_code", {}), **kb_g_jnse.get("by_code", {})}

    def _valid_idx(v: Any) -> bool:
        return isinstance(v, (int, float)) and not isinstance(v, bool) and v == v and v > 0.0 and v != float("inf")

    missing_kb = [
        kb for kb in REGION_CATALOG
        if not sale_map.get(kb) or not _valid_idx(sale_map[kb].get("latest"))
        or not jnse_map.get(kb) or not _valid_idx(jnse_map[kb].get("latest"))
        or (sale_map[kb].get("latest_date") and sale_map[kb].get("latest_date") != kb_week_date)
        or (jnse_map[kb].get("latest_date") and jnse_map[kb].get("latest_date") != kb_week_date)
    ]
    if missing_kb:
        raise RuntimeError(
            f"KB 주간 매매·전세 지수 필수 데이터 누락/0이하/기준일 불일치({len(missing_kb)}개 지역, 예: {missing_kb[:5]}) — 승격 중단"
        )
    sale_avg_map = kb_avg.get("sale") or {}
    jnse_avg_map = kb_avg.get("jeonse") or {}
    for req_name in ("서울", "경기", "강남11개구", "강북14개구"):
        entry = sale_avg_map.get(req_name)
        if not isinstance(entry, dict) or not _valid_idx(entry.get("eok")):
            raise RuntimeError(f"KB 월간 평균 매매가({req_name}) 누락 또는 0 이하 — 승격 중단")
    for opt_name in ("서울", "경기"):
        j_entry = jnse_avg_map.get(opt_name)
        if isinstance(j_entry, dict) and j_entry.get("eok") is not None and not _valid_idx(j_entry.get("eok")):
            raise RuntimeError(f"KB 월간 평균 전세가({opt_name}) 0 이하 비정상 — 승격 중단")

    logger.info("[re_desk] 2/5 네이버금융 국고채 금리 및 2026-12 대출 규정 수집...")
    rates = fetch_korean_rates()

    logger.info("[re_desk] 3/5 뉴스 RSS · 부동산 유튜브 · Codex Dots Drive 인박스 수집...")
    news_items = fetch_re_news(limit=24)
    yt_videos = fetch_re_youtube(per_channel=3)
    inbox_data = load_kei_drive_inbox(as_of_date)
    if inbox_data:
        logger.info("[re_desk] Drive 인박스 검증 통과: %s건", inbox_data.get("item_count", 0))

    logger.info("[re_desk] 4/5 67개 구·시 및 동·주요 아파트 단지 지표 통합...")
    regions_index: list[dict[str, Any]] = []
    region_details: dict[str, dict[str, Any]] = {}
    search_entries: list[dict[str, Any]] = []

    for kb_code, cat in REGION_CATALOG.items():
        s_kb = sale_map[kb_code]
        j_kb = jnse_map[kb_code]
        bkt = detail_bucket(kb_code)

        sale_idx = s_kb["latest"]
        jnse_idx = j_kb["latest"]
        wow_sale = s_kb.get("wow_pct")
        wow_jnse = j_kb.get("wow_pct")
        m1_sale = s_kb.get("m1_pct")
        m1_jnse = j_kb.get("m1_pct")
        y1_sale = s_kb.get("y1_pct")
        y1_jnse = j_kb.get("y1_pct")
        dd_2y = s_kb.get("dd_2y_pct")

        adj_sale = 1.0 + max(-0.08, min(0.08, (m1_sale or 0.0) / 100.0))
        adj_jnse = 1.0 + max(-0.08, min(0.08, (m1_jnse or 0.0) / 100.0))
        sale_eok = round(float(cat["base_sale_eok"]) * adj_sale, 2)
        jnse_eok = round(float(cat["base_jeonse_eok"]) * adj_jnse, 2)
        jnse_ratio = round((jnse_eok / sale_eok) * 100.0, 1) if sale_eok > 0 else 0.0
        gap_eok = round(max(0.0, sale_eok - jnse_eok), 2)
        pyeong_man = int(round(float(cat["base_pyeong_man"]) * adj_sale))

        sig_score, sig_label, sig_reasons = _compute_signal(wow_sale, m1_sale, wow_jnse, jnse_ratio, dd_2y)

        dongs_out = []
        all_cx_prices: list[float] = []
        for d in cat.get("dongs") or []:
            cxs = []
            for cx in d.get("complexes") or []:
                c_sale = round(float(cx["sale_eok"]) * adj_sale, 2)
                c_jnse = round(float(cx["jeonse_eok"]) * adj_jnse, 2)
                all_cx_prices.append(c_sale)
                cxs.append({
                    **cx,
                    "sale_eok": c_sale,
                    "jeonse_eok": c_jnse,
                    "jeonse_ratio": round((c_jnse / c_sale) * 100.0, 1) if c_sale > 0 else 0.0,
                    "gap_eok": round(max(0.0, c_sale - c_jnse), 2),
                })
                # P1-05: 209+ 전체 아파트 단지 검색 색인 추가!
                search_entries.append({
                    "kind": "아파트",
                    "label": cx["name"],
                    "sub": f"{cat['name']} {d['name']} · {c_sale:.1f}억",
                    "kb": kb_code,
                    "dong": d["name"],
                    "complex": cx["name"],
                })
            d_sale = round(float(d["sale_eok"]) * adj_sale, 2)
            d_jnse = round(float(d["jeonse_eok"]) * adj_jnse, 2)
            dongs_out.append({
                "name": d["name"],
                "sale_eok": d_sale,
                "jeonse_eok": d_jnse,
                "jeonse_ratio": round((d_jnse / d_sale) * 100.0, 1) if d_sale > 0 else 0.0,
                "gap_eok": round(max(0.0, d_sale - d_jnse), 2),
                "commute": d["commute"],
                "summary": d["summary"],
                "complexes": cxs,
            })
            # P1-05: 117 전체 동/생활권 검색 색인 추가!
            search_entries.append({
                "kind": "동·생활권",
                "label": f"{cat['name']} {d['name']}",
                "sub": f"참고 {d_sale:.1f}억 · 단지 {len(cxs)}개",
                "kb": kb_code,
                "dong": d["name"],
                "complex": None,
            })

        centroid = geo_centroids.get(kb_code) or [127.0, 37.5]
        admin_dong_map = _build_admin_dong_map(kb_code, dongs_out, all_dongs_by_gu.get(kb_code) or [])

        idx_row = {
            "kb_code": kb_code,
            "detail_bucket": bkt,
            "sido": cat["sido"],
            "name": cat["name"],
            "zone": cat["zone"],
            "sale_eok": sale_eok,
            "jeonse_eok": jnse_eok,
            "jeonse_ratio": jnse_ratio,
            "gap_eok": gap_eok,
            "pyeong_man": pyeong_man,
            "price_ref_date": cat.get("price_ref_date", "2026-12"),
            "price_basis": "지역 추정 참고가(KB 4주 지수 연동)",
            "complex_prices_eok": sorted(all_cx_prices),
            "complex_min_eok": min(all_cx_prices) if all_cx_prices else sale_eok,
            "complex_max_eok": max(all_cx_prices) if all_cx_prices else sale_eok,
            "sale_idx": sale_idx,
            "jeonse_idx": jnse_idx,
            "wow_sale_pct": round(wow_sale, 2) if wow_sale is not None else None,
            "wow_jeonse_pct": round(wow_jnse, 2) if wow_jnse is not None else None,
            "m1_sale_pct": round(m1_sale, 2) if m1_sale is not None else None,
            "y1_sale_pct": round(y1_sale, 2) if y1_sale is not None else None,
            "dd_2y_pct": round(dd_2y, 2) if dd_2y is not None else None,
            "signal_score": sig_score,
            "signal_label": sig_label,
            "reg_status": cat["reg_status"],
            "speculative_zone": cat["speculative_zone"],
            "adjusted_zone": cat["adjusted_zone"],
            "toheoje_note": cat["toheoje_note"],
            "regulation": cat["regulation"],
            "reg_verified_date": cat["reg_verified_date"],
            "reg_source_url": cat["reg_source_url"],
            "commute_gbd": cat["commute_gbd"],
            "commute_cbd": cat["commute_cbd"],
            "commute_ybd": cat["commute_ybd"],
            "lines": cat["lines"],
            "dong_count": len(dongs_out),
            "complex_count": len(all_cx_prices),
            "top_dong": dongs_out[0]["name"] if dongs_out else "",
            "top_complex": dongs_out[0]["complexes"][0]["name"] if (dongs_out and dongs_out[0]["complexes"]) else "",
        }
        regions_index.append(idx_row)

        region_details[kb_code] = {
            **idx_row,
            "m1_jeonse_pct": round(m1_jnse, 2) if m1_jnse is not None else None,
            "y1_jeonse_pct": round(y1_jnse, 2) if y1_jnse is not None else None,
            "highways": cat["highways"],
            "bridges": cat["bridges"],
            "beginner_tip": cat["beginner_tip"],
            "signal_reasons": sig_reasons,
            "dates_52w": dates_52w,
            "sale_series_52w": s_kb.get("series") or [],
            "jeonse_series_52w": j_kb.get("series") or [],
            "admin_dong_map": admin_dong_map,
            "dongs": dongs_out,
            "naver_land_url": f"https://new.land.naver.com/complexes?ms={centroid[1]:.4f},{centroid[0]:.4f},14&a=APT&e=RETAIL",
            "naver_search_url": f"https://search.naver.com/search.naver?query={cat['name']}+아파트+시세+실거래가",
        }

    regions_index.sort(key=lambda r: (r["wow_sale_pct"] if r["wow_sale_pct"] is not None else -999.0, r["y1_sale_pct"] if r["y1_sale_pct"] is not None else -999.0), reverse=True)
    seoul_rows = [r for r in regions_index if r["sido"] == "서울"]
    gg_rows = [r for r in regions_index if r["sido"] == "경기"]

    kb_s_sale_avg = kb_avg["sale"]["서울"]
    kb_s_jnse_avg = (kb_avg.get("jeonse") or {}).get("서울") or {}
    kb_gb_sale_avg = (kb_avg.get("sale") or {}).get("강북14개구") or {}
    kb_gn_sale_avg = (kb_avg.get("sale") or {}).get("강남11개구") or {}
    kb_gg_sale_avg = kb_avg["sale"]["경기"]
    kb_gg_jnse_avg = (kb_avg.get("jeonse") or {}).get("경기") or {}

    # R2-P0-03: 매매 기준월과 전세 기준월이 일치할 때만 단순 평균비율 산출 (서로 다른 기준월 혼합 금지!)
    same_avg_month = bool(kb_sale_month and kb_jeonse_month and kb_sale_month == kb_jeonse_month)
    seoul_simple_ratio = (
        round((kb_s_jnse_avg["eok"] / kb_s_sale_avg["eok"]) * 100.0, 1)
        if same_avg_month and kb_s_jnse_avg.get("eok") and kb_s_sale_avg.get("eok")
        else None
    )
    gg_simple_ratio = (
        round((kb_gg_jnse_avg["eok"] / kb_gg_sale_avg["eok"]) * 100.0, 1)
        if same_avg_month and kb_gg_jnse_avg.get("eok") and kb_gg_sale_avg.get("eok")
        else None
    )

    seoul_valid_wow = [r for r in seoul_rows if r["wow_sale_pct"] is not None]
    gg_valid_wow = [r for r in gg_rows if r["wow_sale_pct"] is not None]
    macro_summary = {
        "kb_week_date": kb_week_date,
        "kb_month_date": kb_month_date,
        "kb_sale_month": kb_sale_month,
        "kb_jeonse_month": kb_jeonse_month,
        "seoul_avg_sale_eok": kb_s_sale_avg.get("eok"),
        "seoul_avg_sale_mom": kb_s_sale_avg.get("mom_pct"),
        "seoul_avg_jeonse_eok": kb_s_jnse_avg.get("eok"),
        "seoul_avg_jeonse_mom": kb_s_jnse_avg.get("mom_pct"),
        # P1-08: 평균가격 단순비율과 KB 공식 세대수가중 전세가율(50.4%)을 명확히 분리 표기!
        "seoul_simple_price_ratio": seoul_simple_ratio,
        "seoul_kb_official_jeonse_ratio": POLICY_RULES["kb_official_seoul_jeonse_ratio_pct"],
        "seoul_kb_official_jeonse_ratio_month": POLICY_RULES["kb_official_seoul_jeonse_ratio_month"],
        "gangbuk_avg_sale_eok": kb_gb_sale_avg.get("eok"),
        "gangbuk_avg_sale_mom": kb_gb_sale_avg.get("mom_pct"),
        "gangnam_avg_sale_eok": kb_gn_sale_avg.get("eok"),
        "gangnam_avg_sale_mom": kb_gn_sale_avg.get("mom_pct"),
        "gg_avg_sale_eok": kb_gg_sale_avg.get("eok"),
        "gg_avg_sale_mom": kb_gg_sale_avg.get("mom_pct"),
        "gg_avg_jeonse_eok": kb_gg_jnse_avg.get("eok"),
        "gg_avg_jeonse_mom": kb_gg_jnse_avg.get("mom_pct"),
        "gg_simple_price_ratio": gg_simple_ratio,
        # R2-P0-03 (R4): 전 지역 주간 변동률 결측 시 '0곳 상승'으로 위장하지 않고 None 보존!
        "seoul_rising_count": sum(1 for r in seoul_valid_wow if r["wow_sale_pct"] > 0) if seoul_valid_wow else None,
        "seoul_falling_count": sum(1 for r in seoul_valid_wow if r["wow_sale_pct"] < 0) if seoul_valid_wow else None,
        "gg_rising_count": sum(1 for r in gg_valid_wow if r["wow_sale_pct"] > 0) if gg_valid_wow else None,
        "gg_falling_count": sum(1 for r in gg_valid_wow if r["wow_sale_pct"] < 0) if gg_valid_wow else None,
    }

    # 티커 스트립용 (금리 변동은 %p 단위 명시!)
    macro_indices = [
        {"id": "SEOUL_AVG", "name": "서울 아파트 평균", "close": macro_summary["seoul_avg_sale_eok"], "change_pct": macro_summary["seoul_avg_sale_mom"], "chg_unit": "%", "unit": "억", "source": f"KB월간({kb_sale_month})", "observed_at": kb_sale_month, "session": "월간"},
        {"id": "GG_AVG", "name": "경기 아파트 평균", "close": macro_summary["gg_avg_sale_eok"], "change_pct": macro_summary["gg_avg_sale_mom"], "chg_unit": "%", "unit": "억", "source": f"KB월간({kb_sale_month})", "observed_at": kb_sale_month, "session": "월간"},
        {"id": "SEOUL_JR", "name": "서울 KB전세가율", "close": macro_summary["seoul_kb_official_jeonse_ratio"], "change_pct": None, "chg_unit": "%p", "unit": "%", "source": f"KB공식({macro_summary['seoul_kb_official_jeonse_ratio_month']})", "observed_at": macro_summary["seoul_kb_official_jeonse_ratio_month"], "session": "월간"},
        {"id": "BOK_RATE", "name": "기준금리", "close": rates["bok_base_rate"], "change_pct": None, "chg_unit": "%p", "unit": "%", "source": "한국은행", "observed_at": rates["bok_rate_date"], "session": "정책"},
        {"id": "KR5Y", "name": "국고채 5년", "close": rates["kr5y"], "change_pct": rates["bonds"]["kr5y"]["change"], "chg_unit": "%p", "unit": "%", "source": rates["bonds"]["kr5y"]["source"], "observed_at": rates["bonds"]["kr5y"]["observed_at"], "session": "실시간"},
        {"id": "COFIX", "name": "신규 COFIX", "close": rates["cofix_new"], "change_pct": rates["cofix_new_chg_pp"], "chg_unit": "%p", "unit": "%", "source": f"은행연합회({rates['cofix_month']})", "observed_at": rates["cofix_month"], "session": "월간"},
    ]

    # DB 기록 (빈 DB 복구 시에도 최신 run_id+1 자동 할당; 이후 모든 단계 예외 시 status='failed' 보장!)
    conn = connect()
    try:
        run_id = allocate_run_id(
            conn,
            as_of_date=as_of_date,
            kb_week_date=kb_week_date,
            kb_month_date=kb_month_date,
            region_count=len(regions_index),
            inbox_used=1 if inbox_data else 0,
            created_at=generated_at,
        )
        for r in regions_index:
            conn.execute(
                "INSERT INTO re_regions VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (
                    run_id, r["kb_code"], r["sido"], r["name"], r["zone"],
                    r["sale_idx"], r["jeonse_idx"], r["wow_sale_pct"], r["wow_jeonse_pct"],
                    r["m1_sale_pct"], r["y1_sale_pct"], r["dd_2y_pct"],
                    r["sale_eok"], r["jeonse_eok"], r["jeonse_ratio"], r["gap_eok"],
                    r["pyeong_man"], r["signal_score"], r["signal_label"],
                ),
            )
        for b in rates["bonds"].values():
            conn.execute(
                "INSERT INTO re_rates VALUES (?,?,?,?,?,?,?)",
                (run_id, b["id"], b["name"], b["value"], b["change"], b["observed_at"], b["source"]),
            )
        conn.commit()
    finally:
        conn.close()

    def _mark_run_failed() -> None:
        try:
            conn_f = connect()
            try:
                conn_f.execute("UPDATE re_runs SET status='failed' WHERE run_id=?", (run_id,))
                conn_f.commit()
            finally:
                conn_f.close()
        except Exception as fb_exc:
            logger.warning("[re_desk] run_id=%d 실패 상태 DB 기록 중 오류: %s", run_id, fb_exc)

    try:
        release_tag = f"re_run_{run_id:04d}_{as_of_date.replace('-', '')}"

        # R2-P0-03 (R4): 주간 변동률 결측(None) 지역은 상승 순위에서 완전 제외 (전 지역 결측 시 빈 리스트!)
        top_gainers_seoul = sorted(seoul_valid_wow, key=lambda r: r["wow_sale_pct"], reverse=True)[:8]
        top_gainers_gg = sorted(gg_valid_wow, key=lambda r: r["wow_sale_pct"], reverse=True)[:8]
        pullback_valid = [r for r in regions_index if r["dd_2y_pct"] is not None]
        top_pullback = sorted(pullback_valid, key=lambda r: r["dd_2y_pct"])[:8]

        curated = _load_curated_briefing(as_of_date)
        stories = build_default_stories(as_of_date, rates, macro_summary, top_gainers_gg, inbox_data, news_items)

        comic_meta = (curated or {}).get("comic") or {
            "date": as_of_date,
            "episode_date": as_of_date,
            "title": "한강뷰 꿈꾸다 DSR 3.0%p에 한강 건넌 날",
            "subtitle": "수도권 스트레스 DSR 3.0%p · 시가별 6·4·2억 한도 · 5년 주기형 실전 편",
            "storyline_summary": "현금 4억·연봉 1억 신혼부부가 2026-12 수도권 3.0%p 스트레스 DSR과 규제지역 LTV를 계산하며 5년 주기형으로 예산 내 역세권 단지를 찾는 6컷 스토리",
            "panels": [],
        }

        def _fmt_mom(v: Any) -> str:
            return f"({float(v):+.2f}%)" if isinstance(v, (int, float)) else ""

        if macro_summary["seoul_rising_count"] is not None and macro_summary["gg_rising_count"] is not None:
            weekly_summary_line = (
                f"KB 주간({kb_week_date}) 서울 25구 중 {macro_summary['seoul_rising_count']}곳, "
                f"경기 42시·구 중 {macro_summary['gg_rising_count']}곳 상승 — 서울 25구·경기 15개 규제지역 유지(2026-12-18)."
            )
        else:
            weekly_summary_line = (
                f"KB 주간({kb_week_date}) 직전 주 비교 관측 결측으로 주간 상승 순위 집계 대기 — "
                "서울 25구·경기 15개 규제지역 유지(2026-12-18)."
            )

        briefing = {
            "as_of_date": as_of_date,
            "generated_at": generated_at,
            "headline": f"서울 평균 {macro_summary['seoul_avg_sale_eok']:.2f}억 · 국고채 5년 {rates['kr5y']:.2f}% — 수도권 입지·금리·규제 브리핑",
            "summary_3lines": [
                f"KB 월간({kb_sale_month}) 아파트 평균 매매가 서울 {macro_summary['seoul_avg_sale_eok']:.2f}억{_fmt_mom(macro_summary.get('seoul_avg_sale_mom'))} · 경기 {macro_summary['gg_avg_sale_eok']:.2f}억{_fmt_mom(macro_summary.get('gg_avg_sale_mom'))}.",
                weekly_summary_line,
                f"기준금리 {rates['bok_base_rate']:.2f}% · 신규 COFIX {rates['cofix_new']:.2f}% · 수도권 스트레스 DSR {POLICY_RULES['stress_dsr_capital_pp']:.2f}%p 및 시가별 6·4·2억 한도 적용 중.",
            ],
            "stories": stories,
            "comic": comic_meta,
            "news": news_items,
            "youtube": yt_videos,
            "kei_inbox": inbox_data,
        }

        # P1-15: 승격 전 독립 PII 누출 검사
        leaks = find_pii_leaks(briefing)
        if leaks:
            raise RuntimeError(f"공개 브리핑 PII/로컬경로 검출로 승격 중단: {leaks[:5]}")

        zone_map: dict[str, list[dict[str, Any]]] = {}
        for r in regions_index:
            zone_map.setdefault(r["zone"], []).append(r)
        zone_summary = []
        for zname, rows in zone_map.items():
            valid_wow_rows = [x for x in rows if x["wow_sale_pct"] is not None]
            valid_wows = [x["wow_sale_pct"] for x in valid_wow_rows]
            # R2-P0-03 (R5): 전 지역 주간 변동률이 결측이면 평균·선도 지역·클릭 코드 모두 None 보존 (허위 선도 지역 미생성!)
            avg_wow: float | None = round(sum(valid_wows) / len(valid_wows), 2) if valid_wows else None
            avg_sale = round(sum(x["sale_eok"] for x in rows) / len(rows), 2)
            avg_jr = round(sum(x["jeonse_ratio"] for x in rows) / len(rows), 1)
            if valid_wow_rows:
                lead = max(valid_wow_rows, key=lambda x: (x["wow_sale_pct"], x["y1_sale_pct"] if x["y1_sale_pct"] is not None else -999.0))
                leader_name: str | None = lead["name"]
                leader_kb_code: str | None = lead["kb_code"]
                leader_wow_pct: float | None = lead["wow_sale_pct"]
            else:
                leader_name = None
                leader_kb_code = None
                leader_wow_pct = None
            zone_summary.append({
                "zone": zname,
                "sido": rows[0]["sido"],
                "count": len(rows),
                "avg_wow_pct": avg_wow,
                "avg_sale_eok": avg_sale,
                "avg_jeonse_ratio": avg_jr,
                "leader_name": leader_name,
                "leader_kb_code": leader_kb_code,
                "leader_wow_pct": leader_wow_pct,
            })
        zone_summary.sort(key=lambda z: z["avg_wow_pct"] if z["avg_wow_pct"] is not None else -999.0, reverse=True)

        snapshot = {
            "meta": {
                "run_id": run_id,
                "as_of_date": as_of_date,
                "kb_week_date": kb_week_date,
                "kb_month_date": kb_month_date,
                "release_tag": release_tag,
                "generated_at": generated_at,
                "region_count": len(regions_index),
                "seoul_count": len(seoul_rows),
                "gg_count": len(gg_rows),
                "dong_count": sum(r["dong_count"] for r in regions_index),
                "complex_count": sum(r["complex_count"] for r in regions_index),
                "inbox_active": bool(inbox_data),
                "regulation_policy": REGULATION_POLICY_META,
                "policy_rules_version": POLICY_RULES["version"],
            },
            "macro_indices": macro_indices,
            "macro": macro_summary,
            "rates": rates,
            "zone_summary": zone_summary,
            "top_gainers_seoul": top_gainers_seoul,
            "top_gainers_gg": top_gainers_gg,
            "top_jeonse_ratio": sorted(regions_index, key=lambda r: r["jeonse_ratio"], reverse=True)[:8],
            "top_pullback": top_pullback,
        }

        regions_payload = {
            "run_id": run_id,
            "release_tag": release_tag,
            "as_of_date": as_of_date,
            "kb_week_date": kb_week_date,
            "count": len(regions_index),
            "items": regions_index,
            "search_entries": search_entries,
        }

        from webapp.re_content import verify_release_logical_integrity

        # R2-P1-03 & R2-P1-04 (R4): 포인터 최종 전환 직전 날짜별 브리핑·ready·DB 'done'을 원자 동기화!
        # 어느 한 단계라도 실패하면 전체 롤백(롤백 실패 시 .release_promoting 유지), 중간 상태 노출 0건!
        def _sync_day_archive_and_ready(_manifest: dict[str, Any]):
            import os as _os
            import tempfile as _tf
            day_dir = COMICS_DIR / as_of_date
            sheet_p = day_dir / "sheet.jpg"
            alt_comic_p = day_dir / f"{as_of_date}_6cut_comic.jpg"
            day_brief_p = day_dir / f"briefing_{as_of_date}.json"
            ready_path = day_dir / "ready_for_codex.json"

            has_sheet = sheet_p.is_file()
            has_brief = day_brief_p.is_file()
            has_ready = ready_path.is_file()

            prev_brief_bytes = day_brief_p.read_bytes() if has_brief else None
            prev_ready_bytes = ready_path.read_bytes() if has_ready else None
            db_marked_done = False

            def _restore_file_bytes(fp: Path, prev_b: bytes | None) -> bool:
                try:
                    if prev_b is not None:
                        fd, tmp_p = _tf.mkstemp(prefix=".re_rb_", suffix=".tmp", dir=str(fp.parent))
                        with _os.fdopen(fd, "wb") as fh:
                            fh.write(prev_b)
                            fh.flush()
                            _os.fsync(fh.fileno())
                        _os.replace(tmp_p, str(fp))
                    elif fp.is_file():
                        fp.unlink()
                    return True
                except OSError:
                    return False

            def _rollback_sync() -> bool:
                ok = True
                if has_sheet or has_brief or has_ready:
                    if not _restore_file_bytes(day_brief_p, prev_brief_bytes):
                        ok = False
                    if not _restore_file_bytes(ready_path, prev_ready_bytes):
                        ok = False
                if db_marked_done:
                    try:
                        conn_rb = connect()
                        try:
                            conn_rb.execute("UPDATE re_runs SET status='failed' WHERE run_id=?", (run_id,))
                            conn_rb.commit()
                        finally:
                            conn_rb.close()
                    except Exception:
                        ok = False
                return ok

            try:
                if has_sheet or has_brief or has_ready:
                    # R2-P1-04 (R5): 공개 만화 아카이브가 사용하는 sheet.jpg 필수 (대체 파일명으로 우회 승격 차단!)
                    if not has_sheet:
                        raise RuntimeError(
                            f"공개 만화 시트({sheet_p.name}) 누락 — 아카이브·ready 세대 불일치 방지를 위해 승격 중단"
                        )
                    sheet_hash = sha256_file(sheet_p)
                    if alt_comic_p.is_file() and sha256_file(alt_comic_p) != sheet_hash:
                        raise RuntimeError(
                            f"공개 시트({sheet_p.name})와 동기화 만화({alt_comic_p.name}) SHA-256 불일치 — 승격 중단"
                        )
                    man_c = (_manifest.get("comic_checksums") or {}).get(as_of_date)
                    if not isinstance(man_c, dict) or man_c.get("sha256") != sheet_hash:
                        raise RuntimeError(
                            f"승격 중 만화 시트({sheet_p.name}) 해시 변경 감지 — 매니페스트 불일치로 승격 중단"
                        )
                    b_hash = atomic_write_json(day_brief_p, briefing)
                    if has_ready:
                        ready_obj = json.loads(ready_path.read_text(encoding="utf-8-sig"))
                        if not isinstance(ready_obj, dict):
                            raise RuntimeError("ready_for_codex.json 구조가 dict가 아닙니다")
                        ready_obj["date"] = as_of_date
                        ready_obj["run_id"] = run_id
                        ready_obj["release_tag"] = release_tag
                        ready_obj["briefing_sha256"] = b_hash
                        ready_obj["comic_sha256"] = sheet_hash
                        ready_obj["updated_at"] = generated_at
                        atomic_write_json(ready_path, ready_obj)

                # 포인터 전환 직전에 DB status='done' 확정 (DB 연결 장애 시 전체 롤백되어 'running' 잔존 및 세대 불일치 차단!)
                conn_done = connect()
                try:
                    conn_done.execute("UPDATE re_runs SET status='done' WHERE run_id=?", (run_id,))
                    conn_done.commit()
                    db_marked_done = True
                finally:
                    conn_done.close()
            except Exception as sync_exc:
                if not _rollback_sync():
                    setattr(sync_exc, "_rollback_failed", True)
                raise

            return _rollback_sync

        logger.info("[re_desk] 5/5 불변 릴리스 승격 (run_id=%d, %d개 구·시)...", run_id, len(regions_index))
        manifest = promote_release(
            run_id=run_id,
            as_of_date=as_of_date,
            release_tag=release_tag,
            snapshot=snapshot,
            regions_payload=regions_payload,
            region_details=region_details,
            briefing=briefing,
            validator=lambda d: verify_release_logical_integrity(d, check_pointer=False),
            post_promote_sync=_sync_day_archive_and_ready,
            comic_checksums=_collect_confirmed_comic_checksums(as_of_date, comics_dir=COMICS_DIR),
        )
    except Exception:
        _mark_run_failed()
        raise

    logger.info(
        "[re_desk] 완료: run_id=%d, 서울 %d구 + 경기 %d시·구 (%d개 동 · %d개 주요 단지 · %d개 검색 항목), 뉴스 %d건, 유튜브 %d건",
        run_id, len(seoul_rows), len(gg_rows),
        snapshot["meta"]["dong_count"], snapshot["meta"]["complex_count"], len(search_entries),
        len(news_items), len(yt_videos),
    )
    return manifest


def run_pipeline(fast: bool = False) -> dict[str, Any]:
    with pipeline_lock() as acquired:
        if not acquired:
            raise BlockingIOError("다른 re_desk.run_daily 배치가 실행 중입니다.")
        return _run_pipeline_locked(fast=fast)


def main() -> int:
    parser = argparse.ArgumentParser(description="수도권 부동산 데스크 일일 데이터 수집·승격")
    parser.add_argument("--fast", action="store_true", help="빠른 갱신 모드")
    args = parser.parse_args()
    try:
        run_pipeline(fast=args.fast)
        return 0
    except BlockingIOError as exc:
        logger.warning("%s (exit 2)", exc)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
