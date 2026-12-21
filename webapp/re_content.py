"""re_content.py — 수도권 부동산 데스크 웹앱 뷰 모델 · 릴리스 무결성/논리 검증 · 만화 아카이브 · 2026-12 초보자 가이드 (stdlib only)."""
from __future__ import annotations

from contextlib import contextmanager
from contextvars import ContextVar
from datetime import datetime
import hashlib
import json
import re
from pathlib import Path
from typing import Any

from re_desk.config import COMICS_DIR, DATA_DIR, GEO_MAIN_PATH, LATEST_DIR, POLICY_RULES, RELEASES_DIR, SCHEDULE_HOUR, SCHEDULE_MINUTE
from re_desk.db import detail_bucket

RE_NAV_ITEMS = [
    ("home", "/re/", "수도권 지도·시황", "i-map"),
    ("screener", "/re/screener", "구·동 스크리너", "i-chart"),
    ("comic", "/re/comic", "오늘의 부동산", "i-comic"),
    ("guide", "/re/guide", "부동산·대출 가이드", "i-book"),
]

RE_BEGINNER_GLOSSARY = [
    {
        "term": "수도권 스트레스 DSR (3.00%p · 2026-12 기준)",
        "badge": "대출 한도 핵심",
        "desc": "금융위 10·15 대책 및 2026-12 가계부채 관리방안에 따라 수도권·규제지역 구입 목적 주담대는 스트레스 금리 하한 3.00%p와 만기 30년 이내 제한이 적용됩니다. 30년 만기 기준 5년 주기형은 40%(+1.20%p), 5년 혼합형은 80%(+2.40%p), 변동형은 100%(+3.00%p)가 심사금리에 가산됩니다(만기·고정기간별 상이).",
    },
    {
        "term": "주택가격별 주담대 상한 (6억 · 4억 · 2억) & LTV",
        "badge": "자기자본·한도",
        "desc": "수도권·규제지역 일반 구입 목적 주담대는 시가 15억 이하 최대 6억, 15억 초과~25억 이하 최대 4억, 25억 초과 최대 2억의 총액 상한이 적용됩니다. LTV는 규제지역(서울 25구·경기 15개 시·구) 일반 무주택 40%, 비규제 무주택 및 수도권 생애최초는 70%입니다.",
    },
    {
        "term": "KB 공식 전세가율 vs 평균가격 단순비율",
        "badge": "통계 해석",
        "desc": "KB부동산 공식 전세가율(서울 2026-11 기준 약 50.4%)은 개별 단지의 전세/매매 비율을 세대수 가중평균한 값입니다. 반면 평균 전세가 ÷ 평균 매매가(44.8%)는 고가 아파트 가중치가 큰 단순비율이므로 두 지표를 구분해 해석해야 합니다.",
    },
    {
        "term": "3대 업무지구 (CBD · GBD · YBD) + 판교·반도체 축",
        "badge": "입지 기본기",
        "desc": "수도권 주거 선호의 핵심은 고소득 일자리 접근성입니다. 광화문(CBD)·강남(GBD)·여의도(YBD)·판교 테크노밸리·경기 남부 반도체 클러스터까지 철도(신분당·GTX-A·2·7·9호선 등)로 30~40분 내 연결되는 입지일수록 실거주 수요가 탄탄합니다.",
    },
    {
        "term": "규제지역(투기과열·조정) 및 토지거래허가구역",
        "badge": "규제 체크",
        "desc": "2026-12-18 국토부 발표 기준 서울 25구 전역과 경기 15개 시·구(과천·광명·하남·의왕·구리·성남 3구·수원 장안/팔달/영통·용인 수지/기흥·안양 동안·화성 동탄구)가 규제지역으로 유지됩니다. 압구정·삼성·청담·대치·잠실·여의도·목동·성수 등 토허제 구역은 계약 전 허가와 2년 실거주 의무가 적용됩니다.",
    },
    {
        "term": "COFIX(코픽스) vs 금융채 5년물 금리",
        "badge": "금리 기준",
        "desc": "변동형 주담대는 은행연합회 신규취급액 COFIX(2026-11 기준 3.74%)에 연동되고, 5년 주기형·혼합형은 금융채 5년물(국고채 5년물과 동조)에 연동됩니다. 금리 변동폭은 %가 아닌 %p(퍼센트포인트) 단위로 읽으세요.",
    },
]

RE_SAFETY_CHECKLIST = [
    {
        "step": "01",
        "title": "수도권 3.0%p 스트레스 DSR · 시가별 한도(6·4·2억) 먼저 점검",
        "detail": "마음에 드는 단지부터 보지 말고, 보유 현금과 연소득·기존 부채를 넣어 실제 주담대 가능액과 집값 연동 부대비용(취득세·중개보수·등기비, 통상 집값의 약 2~4% 가정)을 차감한 현실 매수 예산을 먼저 확정하세요.",
    },
    {
        "step": "02",
        "title": "등기부등본(갑구·을구) · 건축물대장 3회 확인",
        "detail": "계약금 입금 직전, 잔금 직전, 전입신고 당일 총 3번 등기부등본을 발급해 소유자 일치 여부, 근저당권(채권최고액), 가압류·신탁 여부를 확인하세요. 위반건축물은 대출·보증 가입이 거절됩니다.",
    },
    {
        "step": "03",
        "title": "HUG 전세보증보험 공식 가입 요건 직접 조회",
        "detail": "HUG 전세보증금반환보증(아파트 기준)은 ① 주택가격 산정(KB·한국부동산원 시세 우선, 시세 부재 시 공시가격×140%) → ② 보증한도(주택가격×90% − 선순위채권 = 공시가격 기준 시 공시가격×126% − 선순위채권) → ③ 선순위채권 별도 제한(주택가격 60% 이내) 및 보증금 상한(수도권 7억 이하)을 모두 충족해야 가입 가능합니다. 계약 전 HUG 공식 홈페이지 또는 안심전세 앱에서 개별 주소로 직접 확인하세요.",
    },
    {
        "step": "04",
        "title": "규제지역(LTV 40%) · 부분 지정 지역 주소 확인",
        "detail": "서울 전역과 경기 14개 시·구는 전역 규제지역이며, 화성시는 동탄구만 규제지역으로 부분 지정돼 있습니다. 같은 시라도 동·번지에 따라 LTV·대출 한도·토지거래허가 여부가 다르므로 계약 전 관할 구청·은행 심사로 확정하세요.",
    },
    {
        "step": "05",
        "title": "낮·밤 현장 임장 & 2~3년 인근 입주 물량 체크",
        "detail": "지도상 역세권이라도 경사·소음·주차난을 현장에서 직접 확인하고, 인근 2~3년 신규 입주 물량과 네이버 부동산·국토부 실거래가 공개시스템의 최근 실거래·호가를 교차 검증하세요.",
    },
]

_ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}\Z")
_REL_TAG_RE = re.compile(r"^[A-Za-z0-9_.-]+\Z")
_KB_CODE_RE = re.compile(r"^\d{10}\Z")

_PINNED_RELEASE_DIR: ContextVar[Path | None] = ContextVar("re_pinned_release_dir", default=None)


@contextmanager
def pin_release_dir(rel_dir: Path | None):
    token = _PINNED_RELEASE_DIR.set(rel_dir)
    try:
        yield
    finally:
        _PINNED_RELEASE_DIR.reset(token)


def is_valid_calendar_date(date_str: str) -> bool:
    if not _ISO_DATE_RE.match(str(date_str or "")):
        return False
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _load_json(path: Path, default: Any) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except Exception:
        return default


def schedule_summary() -> str:
    return f"매일 {SCHEDULE_HOUR:02d}:{SCHEDULE_MINUTE:02d} KST (KB 주간·금리·큐레이션)"


def has_release_artifacts() -> bool:
    return (DATA_DIR / "current_release.json").is_file() or (LATEST_DIR / "release.json").is_file()


def active_release_dir() -> Path:
    pinned = _PINNED_RELEASE_DIR.get()
    if pinned is not None:
        return pinned
    ptr = _load_json(DATA_DIR / "current_release.json", None)
    if isinstance(ptr, dict):
        rel = ptr.get("release_dir")
        if isinstance(rel, str) and rel:
            cand = (DATA_DIR / rel).resolve()
            try:
                cand.relative_to(RELEASES_DIR.resolve())
                if cand.is_dir() and not (cand / ".uncommitted").exists():
                    return cand
            except ValueError:
                pass
    return LATEST_DIR


def verify_release_manifest(rel_dir: Path, check_hashes: bool = True) -> tuple[bool, int | None, str]:
    man_path = rel_dir / "release.json"
    if not man_path.is_file():
        return False, None, f"missing_release_json:{man_path}"
    if (rel_dir / ".uncommitted").exists():
        return False, None, f"uncommitted_release:{rel_dir.name}"
    man = _load_json(man_path, None)
    if not isinstance(man, dict):
        return False, None, "release_json_not_dict"
    rid = man.get("run_id")
    if type(rid) is not int or rid <= 0:
        return False, None, f"invalid_run_id:{rid!r}"
    checksums = man.get("checksums")
    shard_checksums = man.get("shard_checksums")
    if not isinstance(checksums, dict) or not isinstance(shard_checksums, dict):
        return False, rid, "missing_checksum_maps"
    for fname in ("snapshot.json", "regions_index.json", "briefing.json"):
        p = rel_dir / fname
        if not p.is_file():
            return False, rid, f"missing_core_file:{fname}"
        exp_h = checksums.get(fname)
        if check_hashes and (not isinstance(exp_h, str) or _sha256_file(p) != exp_h):
            return False, rid, f"checksum_mismatch:{fname}"
    for i in range(16):
        bk = f"{i:02d}"
        sp = rel_dir / "details" / f"{bk}.json"
        if not sp.is_file():
            return False, rid, f"missing_shard:{bk}"
        exp_sh = shard_checksums.get(bk)
        if check_hashes and (not isinstance(exp_sh, str) or _sha256_file(sp) != exp_sh):
            return False, rid, f"shard_checksum_mismatch:{bk}"
    return True, rid, "ok"


def _is_pos_finite(v: Any) -> bool:
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return False
    return v == v and v > 0.0 and v != float("inf")


def verify_release_logical_integrity(rel_dir: Path, check_pointer: bool = True) -> tuple[bool, str]:
    """R2-P0-04: 포인터·매니페스트·스냅샷·색인·브리핑·지도·16개 샤드의 동일 세대 내부 정합성 전수 검증."""
    man = _load_json(rel_dir / "release.json", None)
    snap = _load_json(rel_dir / "snapshot.json", None)
    reg_raw = _load_json(rel_dir / "regions_index.json", None)
    brief = _load_json(rel_dir / "briefing.json", None)
    if not all(isinstance(x, dict) for x in (man, snap, reg_raw, brief)):
        return False, "core_payload_format_invalid"

    man_rid = man.get("run_id")
    man_tag = man.get("release_tag")
    man_date = str(man.get("as_of_date") or "").strip()
    smeta = snap.get("meta") if isinstance(snap.get("meta"), dict) else {}
    snap_rid = smeta.get("run_id")
    snap_tag = smeta.get("release_tag")
    snap_date = str(smeta.get("as_of_date") or "").strip()
    kb_week_date = str(smeta.get("kb_week_date") or "").strip()

    if type(man_rid) is not int or man_rid <= 0 or snap_rid != man_rid:
        return False, f"run_id_mismatch:manifest={man_rid} snapshot={snap_rid}"
    if not isinstance(man_tag, str) or not _REL_TAG_RE.match(man_tag) or snap_tag != man_tag:
        return False, f"release_tag_mismatch:manifest={man_tag!r} snapshot={snap_tag!r}"
    if not is_valid_calendar_date(man_date) or snap_date != man_date:
        return False, f"as_of_date_mismatch:manifest={man_date!r} snapshot={snap_date!r}"
    if not is_valid_calendar_date(kb_week_date):
        return False, f"invalid_kb_week_date:{kb_week_date!r}"

    # 브리핑 기준일 일치 검증 (동일 세대 내 날짜 불일치 차단!)
    brief_date = str(brief.get("as_of_date") or "").strip()
    if brief_date != man_date:
        return False, f"briefing_date_mismatch:briefing={brief_date!r} manifest={man_date!r}"

    # 포인터 존재 시 포인터 run_id/release_tag/as_of_date 일치 검증
    if check_pointer:
        ptr = _load_json(DATA_DIR / "current_release.json", None)
        if isinstance(ptr, dict):
            if ptr.get("run_id") != man_rid or ptr.get("release_tag") != man_tag or str(ptr.get("as_of_date") or "") != man_date:
                return False, f"pointer_mismatch:ptr={ptr.get('run_id')}/{ptr.get('release_tag')}/{ptr.get('as_of_date')} man={man_rid}/{man_tag}/{man_date}"

    # regions_index 메타·카운트·날짜·검색색인 검증
    if reg_raw.get("run_id") != man_rid or reg_raw.get("release_tag") != man_tag:
        return False, f"regions_index_generation_mismatch:{reg_raw.get('run_id')}/{reg_raw.get('release_tag')}"
    if str(reg_raw.get("as_of_date") or "").strip() != man_date:
        return False, f"regions_index_date_mismatch:{reg_raw.get('as_of_date')!r}!={man_date!r}"
    if str(reg_raw.get("kb_week_date") or "").strip() != kb_week_date:
        return False, f"regions_index_kb_date_mismatch:{reg_raw.get('kb_week_date')!r}!={kb_week_date!r}"

    items = reg_raw.get("items")
    if not isinstance(items, list) or len(items) == 0:
        return False, "regions_index_empty"
    if (
        reg_raw.get("count") != len(items)
        or len(items) != int(man.get("region_count") or -1)
        or len(items) != int(smeta.get("region_count") or -1)
    ):
        return False, f"region_count_mismatch:items={len(items)} reg_cnt={reg_raw.get('count')} man={man.get('region_count')} snap={smeta.get('region_count')}"

    search_entries = reg_raw.get("search_entries")
    if not isinstance(search_entries, list) or len(search_entries) == 0:
        return False, "regions_search_entries_empty"

    idx_codes: set[str] = set()
    idx_seoul = 0
    idx_gg = 0
    idx_dong_total = 0
    idx_cx_total = 0
    for it in items:
        kb = it.get("kb_code") if isinstance(it, dict) else None
        if not isinstance(kb, str) or not _KB_CODE_RE.match(kb) or kb in idx_codes:
            return False, f"invalid_or_dup_region_code:{kb!r}"
        if it.get("detail_bucket") != detail_bucket(kb):
            return False, f"index_bucket_mismatch:{kb}:{it.get('detail_bucket')}!={detail_bucket(kb)}"
        if not _is_pos_finite(it.get("sale_idx")) or not _is_pos_finite(it.get("jeonse_idx")):
            return False, f"index_invalid_kb_values:{kb}"
        if it.get("sido") == "서울":
            idx_seoul += 1
        elif it.get("sido") == "경기":
            idx_gg += 1
        idx_dong_total += int(it.get("dong_count") or 0)
        idx_cx_total += int(it.get("complex_count") or 0)
        idx_codes.add(kb)

    if smeta.get("seoul_count") != idx_seoul or smeta.get("gg_count") != idx_gg:
        return False, f"sido_count_mismatch:snap={smeta.get('seoul_count')}/{smeta.get('gg_count')} idx={idx_seoul}/{idx_gg}"
    if smeta.get("dong_count") != idx_dong_total or smeta.get("complex_count") != idx_cx_total:
        return False, f"dong_complex_count_mismatch:snap={smeta.get('dong_count')}/{smeta.get('complex_count')} idx={idx_dong_total}/{idx_cx_total}"

    # 지도 경계 코드 집합과 정확 일치 검증
    if GEO_MAIN_PATH.is_file():
        geo = _load_json(GEO_MAIN_PATH, {})
        geo_codes = {str(r.get("kb_code") or "") for r in (geo.get("regions") or []) if isinstance(r, dict)}
        if geo_codes != idx_codes:
            return False, f"geo_vs_index_mismatch:geo={len(geo_codes)} idx={len(idx_codes)}"

    # 16개 상세 샤드 전체 코드 합집합·중복·버킷 배치·세대·동/단지·지수·시계열 정합성 검증
    shard_codes: set[str] = set()
    actual_dong_total = 0
    actual_cx_total = 0
    for i in range(16):
        bk = f"{i:02d}"
        sdata = _load_json(rel_dir / "details" / f"{bk}.json", None)
        if not isinstance(sdata, dict):
            return False, f"shard_not_dict:{bk}"
        for k, dv in sdata.items():
            if not _KB_CODE_RE.match(str(k)):
                return False, f"shard_bad_key:{bk}/{k}"
            if detail_bucket(k) != bk:
                return False, f"shard_wrong_bucket:{k} in {bk} expected {detail_bucket(k)}"
            if k in shard_codes:
                return False, f"shard_duplicate_code:{k}"
            if not isinstance(dv, dict):
                return False, f"shard_entry_not_dict:{k}"
            if dv.get("kb_code") != k:
                return False, f"shard_inner_code_mismatch:{k}!={dv.get('kb_code')}"
            if dv.get("detail_bucket") != bk:
                return False, f"shard_inner_bucket_mismatch:{k}:{dv.get('detail_bucket')}!={bk}"
            if dv.get("run_id") != man_rid or dv.get("release_tag") != man_tag:
                return False, f"shard_generation_mismatch:{k}:{dv.get('run_id')}/{dv.get('release_tag')}"
            if not _is_pos_finite(dv.get("sale_idx")) or not _is_pos_finite(dv.get("jeonse_idx")):
                return False, f"shard_invalid_kb_index:{k}"
            dongs = dv.get("dongs")
            if not isinstance(dongs, list) or len(dongs) == 0:
                return False, f"shard_empty_dongs:{k}"
            cx_in_region = 0
            for d_item in dongs:
                cxs = d_item.get("complexes") if isinstance(d_item, dict) else None
                if not isinstance(cxs, list) or len(cxs) == 0:
                    return False, f"shard_empty_complexes:{k}"
                cx_in_region += len(cxs)
            actual_dong_total += len(dongs)
            actual_cx_total += cx_in_region
            dates_52w = dv.get("dates_52w")
            s_ser = dv.get("sale_series_52w")
            j_ser = dv.get("jeonse_series_52w")
            if (
                not isinstance(dates_52w, list) or len(dates_52w) == 0
                or not isinstance(s_ser, list) or not isinstance(j_ser, list)
                or not (len(dates_52w) == len(s_ser) == len(j_ser))
                or str(dates_52w[-1]) != kb_week_date
                or not all(is_valid_calendar_date(str(dt)) for dt in dates_52w)
            ):
                return False, f"shard_invalid_series:{k}"
            shard_codes.add(k)

    if shard_codes != idx_codes:
        return False, f"shard_vs_index_mismatch:missing={sorted(idx_codes - shard_codes)[:3]} extra={sorted(shard_codes - idx_codes)[:3]}"
    if actual_dong_total != idx_dong_total or actual_cx_total != idx_cx_total:
        return False, f"shard_dong_complex_mismatch:shards={actual_dong_total}/{actual_cx_total} idx={idx_dong_total}/{idx_cx_total}"
    if len(search_entries) < actual_dong_total + actual_cx_total:
        return False, f"search_entries_incomplete:{len(search_entries)}<{actual_dong_total + actual_cx_total}"

    return True, "ok"


def _empty_snapshot() -> dict[str, Any]:
    return {
        "meta": {
            "run_id": 0,
            "as_of_date": "-",
            "kb_week_date": "",
            "kb_month_date": "",
            "release_tag": "",
            "generated_at": "-",
            "region_count": 0,
            "seoul_count": 0,
            "gg_count": 0,
            "dong_count": 0,
            "complex_count": 0,
            "inbox_active": False,
            "policy_rules_version": POLICY_RULES["version"],
        },
        "macro_indices": [],
        "macro": {
            "kb_sale_month": "",
            "kb_month_date": "",
            "seoul_avg_sale_eok": None,
            "gangnam_avg_sale_eok": None,
            "gangbuk_avg_sale_eok": None,
            "gg_avg_sale_eok": None,
            "seoul_simple_price_ratio": None,
            "seoul_kb_official_jeonse_ratio": POLICY_RULES["kb_official_seoul_jeonse_ratio_pct"],
            "seoul_rising_count": 0,
            "gg_rising_count": 0,
        },
        "rates": {
            "ok": False,
            "valid_count": 0,
            "is_fallback": True,
            "bok_base_rate": None,
            "cofix_new": None,
            "cofix_month": "",
            "stress_dsr_capital": POLICY_RULES["stress_dsr_capital_pp"],
            "kr1y": None,
            "kr3y": None,
            "kr5y": None,
            "kr10y": None,
            "bonds": {},
            "mortgage_bands": [],
            "policy_loans": [],
            "policy_rules": POLICY_RULES,
        },
        "zone_summary": [],
        "top_gainers_seoul": [],
        "top_gainers_gg": [],
        "top_jeonse_ratio": [],
        "top_pullback": [],
    }


def load_snapshot(rel_dir: Path | None = None) -> dict[str, Any]:
    d = rel_dir or active_release_dir()
    data = _load_json(d / "snapshot.json", None)
    return data if isinstance(data, dict) else _empty_snapshot()


def load_regions_payload(rel_dir: Path | None = None) -> dict[str, Any]:
    d = rel_dir or active_release_dir()
    data = _load_json(d / "regions_index.json", None)
    if isinstance(data, dict) and isinstance(data.get("items"), list):
        return data
    if isinstance(data, list):
        return {"run_id": 0, "release_tag": "", "count": len(data), "items": data, "search_entries": []}
    return {"run_id": 0, "release_tag": "", "count": 0, "items": [], "search_entries": []}


def load_regions_index(rel_dir: Path | None = None) -> list[dict[str, Any]]:
    return load_regions_payload(rel_dir=rel_dir).get("items") or []


def load_region_detail(kb_code: str, rel_dir: Path | None = None) -> dict[str, Any] | None:
    if not _KB_CODE_RE.match(kb_code):
        return None
    d = rel_dir or active_release_dir()
    bk = detail_bucket(kb_code)
    shard = _load_json(d / "details" / f"{bk}.json", None)
    if isinstance(shard, dict) and kb_code in shard:
        return shard[kb_code]
    return None


def list_comic_archive() -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    if not COMICS_DIR.is_dir():
        return items
    for day_dir in sorted(COMICS_DIR.iterdir(), reverse=True):
        if not day_dir.is_dir() or not is_valid_calendar_date(day_dir.name):
            continue
        sheet_name = None
        for cand in ("sheet.jpg", "sheet.jpeg", "sheet.png", "sheet.webp"):
            if (day_dir / cand).is_file():
                sheet_name = cand
                break
        if not sheet_name:
            continue
        dt = day_dir.name
        b = _load_json(day_dir / f"briefing_{dt}.json", {})
        comic_obj = b.get("comic") if isinstance(b, dict) and isinstance(b.get("comic"), dict) else {}
        stat = (day_dir / sheet_name).stat()
        items.append({
            "date": dt,
            "title": comic_obj.get("title") or b.get("headline") or f"{dt} 수도권 부동산 6컷",
            "subtitle": comic_obj.get("subtitle") or "",
            "sheet_image": f"/re/comics/{dt}/{sheet_name}",
            "sheet_v": str(int(stat.st_mtime)),
        })
    return items


def load_briefing(target_date: str | None = None, rel_dir: Path | None = None) -> dict[str, Any] | None:
    """R2-P1-10: 날짜별 아카이브는 해당 날짜의 briefing JSON(내부 as_of_date 일치)과 이미지 정합성을 엄격 검증 (타일 혼입 0건)."""
    d = rel_dir or active_release_dir()
    base = _load_json(d / "briefing.json", {})
    if not isinstance(base, dict):
        base = {}
    archive = list_comic_archive()

    if target_date is not None:
        if not is_valid_calendar_date(target_date):
            return None
        matched = next((a for a in archive if a["date"] == target_date), None)
        day_b = _load_json(COMICS_DIR / target_date / f"briefing_{target_date}.json", None)
        base_dt = str(base.get("as_of_date") or "").strip()

        # 날짜별 브리핑 JSON이 있으면 내부 as_of_date가 반드시 target_date와 일치해야 함!
        valid_day_b = isinstance(day_b, dict) and str(day_b.get("as_of_date") or "").strip() == target_date
        if valid_day_b:
            src = day_b
        elif base_dt == target_date:
            src = base
        else:
            # 이미지 파일만 있고 해당 날짜 브리핑이 없거나 내부 날짜가 불일치하면 최신 브리핑 혼입 금지 -> 404!
            return None

        comic = dict(src.get("comic") or {})
        if matched:
            comic["date"] = matched["date"]
            comic["episode_date"] = matched["date"]
            comic["sheet_image"] = matched["sheet_image"]
            comic["sheet_v"] = matched["sheet_v"]
            comic.setdefault("title", matched["title"])
            comic.setdefault("subtitle", matched["subtitle"])
        else:
            comic.pop("sheet_image", None)
            comic.pop("sheet_v", None)
        return {
            "as_of_date": target_date,
            "generated_at": src.get("generated_at") or "",
            "headline": src.get("headline") or "",
            "summary_3lines": src.get("summary_3lines") or [],
            "stories": src.get("stories") or [],
            "comic": comic,
            "news": src.get("news") or [],
            "youtube": src.get("youtube") or [],
            "kei_inbox": src.get("kei_inbox"),
            "archive": archive,
        }

    dt = str(base.get("as_of_date") or "").strip()
    # 당일 브리핑에는 당일 날짜와 일치하는 만화 이미지만 결합 (당일 이미지 미생성 시 과거 이미지를 당일 만화처럼 결합 금지!)
    matched = next((a for a in archive if a["date"] == dt), None) if dt else None
    comic = dict(base.get("comic") or {})
    if matched:
        comic["date"] = matched["date"]
        comic["episode_date"] = matched["date"]
        comic["sheet_image"] = matched["sheet_image"]
        comic["sheet_v"] = matched["sheet_v"]
        comic.setdefault("title", matched["title"])
        comic.setdefault("subtitle", matched["subtitle"])
    else:
        comic.pop("sheet_image", None)
        comic.pop("sheet_v", None)
    return {
        "as_of_date": base.get("as_of_date") or "-",
        "generated_at": base.get("generated_at") or "",
        "headline": base.get("headline") or "",
        "summary_3lines": base.get("summary_3lines") or [],
        "stories": base.get("stories") or [],
        "comic": comic,
        "news": base.get("news") or [],
        "youtube": base.get("youtube") or [],
        "kei_inbox": base.get("kei_inbox"),
        "archive": archive,
    }
