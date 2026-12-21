"""re_content.py — 수도권 부동산 데스크 웹앱 뷰 모델 · 릴리스 무결성/논리 검증 · 만화 아카이브 · 2026-12 초보자 가이드 (stdlib only)."""
from __future__ import annotations

from contextlib import contextmanager
from contextvars import ContextVar
from datetime import date, datetime
from decimal import Decimal
import hashlib
import json
import re
from pathlib import Path
from typing import Any

from re_desk.config import (
    COMICS_DIR,
    DATA_DIR,
    GEO_MAIN_PATH,
    LATEST_DIR,
    OFFICIAL_PARTIAL_2026_12_CODES,
    OFFICIAL_REGION_META,
    OFFICIAL_REGION_SIDO_ZONE,
    OFFICIAL_REGULATED_2026_12_CODES,
    POLICY_RULES,
    RELEASES_DIR,
    SCHEDULE_HOUR,
    SCHEDULE_MINUTE,
)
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
    ptr_path = DATA_DIR / "current_release.json"
    if ptr_path.exists():
        ptr = _load_json(ptr_path, None)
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
        # R2-P1-04 (R7): current_release.json이 존재하지만 읽기 장애·손상 시 승격 중일 수 있는 LATEST_DIR로 폴백 금지(fail-closed)!
        return DATA_DIR / ".unreadable_pointer"
    if (DATA_DIR / ".release_promoting").exists():
        return DATA_DIR / ".no_active_release_promoting"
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
    if not is_valid_calendar_date(kb_week_date) or kb_week_date > man_date:
        return False, f"invalid_kb_week_date:{kb_week_date!r}"

    # R2-P0-04 (R3): macro 기준일·양수 월간가·비율 정합성 검증
    smacro = snap.get("macro") if isinstance(snap.get("macro"), dict) else {}
    if str(smacro.get("kb_week_date") or "").strip() != kb_week_date:
        return False, f"macro_kb_week_date_mismatch:{smacro.get('kb_week_date')!r}!={kb_week_date!r}"
    for mkey in ("seoul_avg_sale_eok", "gangnam_avg_sale_eok", "gangbuk_avg_sale_eok", "gg_avg_sale_eok"):
        if not _is_pos_finite(smacro.get(mkey)):
            return False, f"macro_invalid_price:{mkey}={smacro.get(mkey)!r}"
    for opt_mkey in ("seoul_avg_jeonse_eok", "gg_avg_jeonse_eok", "seoul_simple_price_ratio", "gg_simple_price_ratio"):
        if smacro.get(opt_mkey) is not None and not _is_pos_finite(smacro.get(opt_mkey)):
            return False, f"macro_invalid_opt_value:{opt_mkey}={smacro.get(opt_mkey)!r}"
    for ym_key in ("kb_sale_month", "kb_jeonse_month"):
        ym_val = str(smacro.get(ym_key) or "").strip()
        if ym_val:
            if not re.match(r"^\d{4}-\d{2}\Z", ym_val) or not is_valid_calendar_date(ym_val + "-01") or ym_val > man_date[:7]:
                return False, f"macro_invalid_month:{ym_key}={ym_val!r}"

    # 브리핑 기준일 및 만화 내부 날짜 일치 검증 (동일 세대 내 날짜 불일치 차단!)
    brief_date = str(brief.get("as_of_date") or "").strip()
    if brief_date != man_date:
        return False, f"briefing_date_mismatch:briefing={brief_date!r} manifest={man_date!r}"
    b_comic = brief.get("comic") if isinstance(brief.get("comic"), dict) else {}
    for ck in ("date", "episode_date"):
        cv = str(b_comic.get(ck) or "").strip()
        if cv and cv != man_date:
            return False, f"comic_date_mismatch:{ck}={cv!r} manifest={man_date!r}"
    c_img = str(b_comic.get("sheet_image") or "").strip()
    if "/re/comics/" in c_img:
        c_parts = c_img.split("/re/comics/", 1)[1].split("/")
        if c_parts and c_parts[0] != man_date:
            return False, f"comic_image_date_mismatch:{c_parts[0]!r}!={man_date!r}"

    # 포인터 존재 시 포인터 및 당일 아카이브 브리핑 해시 일치 검증
    if check_pointer:
        ptr = _load_json(DATA_DIR / "current_release.json", None)
        if isinstance(ptr, dict):
            if ptr.get("run_id") != man_rid or ptr.get("release_tag") != man_tag or str(ptr.get("as_of_date") or "") != man_date:
                return False, f"pointer_mismatch:ptr={ptr.get('run_id')}/{ptr.get('release_tag')}/{ptr.get('as_of_date')} man={man_rid}/{man_tag}/{man_date}"
        day_brief_p = COMICS_DIR / man_date / f"briefing_{man_date}.json"
        if day_brief_p.is_file() and (rel_dir / "briefing.json").is_file():
            if hashlib.sha256(day_brief_p.read_bytes()).hexdigest() != hashlib.sha256((rel_dir / "briefing.json").read_bytes()).hexdigest():
                return False, f"day_archive_briefing_mismatch:{man_date}"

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
    # R2-P0-04 (R3): 검색색인 중복·복제 차단 (동일 항목 329개 복제 방지!)
    seen_search_keys: set[tuple[str, str, str, str, str]] = set()
    for se in search_entries:
        if not isinstance(se, dict) or not str(se.get("label") or "").strip() or not _KB_CODE_RE.match(str(se.get("kb") or "")):
            return False, "regions_search_entry_invalid"
        sk = (
            str(se.get("kind") or ""),
            str(se.get("label") or ""),
            str(se.get("kb") or ""),
            str(se.get("dong") or ""),
            str(se.get("complex") or ""),
        )
        if sk in seen_search_keys:
            return False, f"regions_search_entry_duplicate:{sk[1]}"
        seen_search_keys.add(sk)

    _CANONICAL_REG_TXT = "투기과열·조정대상지역 (2026-12 유지 · 무주택 LTV 40% / 생애최초 70%)"
    _CANONICAL_PARTIAL_TXT = "일부 규제지역 — 화성시 동탄구만 투기과열·조정대상지역 지정 (동탄 외 지역 비규제 · 상세 주소 확인 필요)"
    _CANONICAL_NON_REG_TXT = "비규제지역 (수도권 스트레스 DSR 3.0%p · 무주택 LTV 70%)"

    def _check_reg_consistency(kb: str, obj: dict[str, Any], scope: str) -> str | None:
        exp_reg = (
            "regulated"
            if kb in OFFICIAL_REGULATED_2026_12_CODES
            else ("partial" if kb in OFFICIAL_PARTIAL_2026_12_CODES else "non_regulated")
        )
        reg_status = obj.get("reg_status")
        if reg_status != exp_reg:
            return f"{scope}_reg_status_policy_mismatch:{kb}:{reg_status!r}!=expected:{exp_reg}"
        spec = obj.get("speculative_zone")
        adj = obj.get("adjusted_zone")
        reg_txt = str(obj.get("regulation") or "").strip()
        toheo = str(obj.get("toheoje_note") or "").strip()
        if reg_status == "regulated":
            if spec is not True or adj is not True or "투기과열" not in reg_txt or "비규제" in reg_txt:
                return f"{scope}_reg_flag_label_mismatch:{kb}:regulated"
            # R2-P0-04 (R7): 규제지역 공식 문구 완전 일치(생애최초 70%→40%·무주택 40%→70% 등 모든 수치 변조 원천 차단!)
            if toheo:
                if reg_txt != f"투기과열·조정대상지역 ({toheo})" or "LTV" in reg_txt or "%" in reg_txt:
                    return f"{scope}_reg_ltv_text_mismatch:{kb}:{reg_txt!r}"
            else:
                if reg_txt != _CANONICAL_REG_TXT:
                    return f"{scope}_reg_ltv_text_mismatch:{kb}:{reg_txt!r}"
        elif reg_status == "partial":
            if spec is not True or adj is not True or reg_txt != _CANONICAL_PARTIAL_TXT:
                return f"{scope}_reg_flag_label_mismatch:{kb}:partial:{reg_txt!r}"
        else:
            if spec is not False or adj is not False or reg_txt != _CANONICAL_NON_REG_TXT:
                return f"{scope}_reg_flag_label_mismatch:{kb}:non_regulated:{reg_txt!r}"
        return None

    idx_by_code: dict[str, dict[str, Any]] = {}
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
        if not _is_pos_finite(it.get("sale_eok")) or not _is_pos_finite(it.get("jeonse_eok")) or not _is_pos_finite(it.get("complex_min_eok")):
            return False, f"index_invalid_price:{kb}"
        c_prices = it.get("complex_prices_eok")
        if not isinstance(c_prices, list) or len(c_prices) == 0 or not all(_is_pos_finite(p) for p in c_prices):
            return False, f"index_invalid_complex_prices:{kb}"
        if it.get("reg_status") not in ("regulated", "partial", "non_regulated"):
            return False, f"index_invalid_reg_status:{kb}:{it.get('reg_status')!r}"
        # R2-P0-04 (R7): KB 지역코드별 독립 공식 지역명·시·도·권역 3중 완전 대조 (지역명·시도·권역 상호 교환 전건 차단!)
        exp_meta = OFFICIAL_REGION_META.get(kb)
        if exp_meta is None:
            return False, f"index_unknown_official_kb_code:{kb}"
        if (it.get("name"), it.get("sido"), it.get("zone")) != exp_meta:
            return False, f"index_sido_zone_policy_mismatch:{kb}:got={(it.get('name'), it.get('sido'), it.get('zone'))!r}!=expected:{exp_meta!r}"
        reg_err = _check_reg_consistency(kb, it, "index")
        if reg_err:
            return False, reg_err
        if it.get("sido") == "서울":
            idx_seoul += 1
        elif it.get("sido") == "경기":
            idx_gg += 1
        idx_dong_total += int(it.get("dong_count") or 0)
        idx_cx_total += int(it.get("complex_count") or 0)
        idx_codes.add(kb)
        idx_by_code[kb] = it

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

    # 16개 상세 샤드 전체 코드·버킷·세대·동/단지·색인↔상세 상호대조·시계열 단조성·양수 검증
    shard_codes: set[str] = set()
    actual_dong_total = 0
    actual_cx_total = 0
    expected_search_dongs: set[tuple[str, str]] = set()
    expected_search_cxs: set[tuple[str, str, str]] = set()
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
            if not _is_pos_finite(dv.get("sale_eok")) or not _is_pos_finite(dv.get("jeonse_eok")):
                return False, f"shard_invalid_price:{k}"
            # R2-P0-04 (R4): 독립 규제기준·플래그·라벨 및 색인↔상세 전체 지표 완전 상호 대조!
            shard_reg_err = _check_reg_consistency(k, dv, "shard")
            if shard_reg_err:
                return False, shard_reg_err
            idx_row = idx_by_code.get(k)
            if idx_row is None:
                return False, f"shard_missing_in_index:{k}"
            for eq_key in (
                "reg_status", "speculative_zone", "adjusted_zone", "regulation", "toheoje_note",
                "sido", "name", "zone",
                "sale_idx", "jeonse_idx", "sale_eok", "jeonse_eok", "jeonse_ratio", "gap_eok", "pyeong_man",
                "wow_sale_pct", "wow_jeonse_pct", "m1_sale_pct", "y1_sale_pct", "dd_2y_pct",
                "signal_score", "signal_label",
            ):
                if idx_row.get(eq_key) != dv.get(eq_key):
                    return False, f"index_vs_shard_mismatch:{k}:{eq_key}:idx={idx_row.get(eq_key)!r}!=shard={dv.get(eq_key)!r}"

            dongs = dv.get("dongs")
            if not isinstance(dongs, list) or len(dongs) == 0:
                return False, f"shard_empty_dongs:{k}"
            cx_prices_actual: list[float] = []
            for d_item in dongs:
                if not isinstance(d_item, dict) or not _is_pos_finite(d_item.get("sale_eok")) or not _is_pos_finite(d_item.get("jeonse_eok")):
                    return False, f"shard_invalid_dong_price:{k}"
                dname = str(d_item.get("name") or "").strip()
                expected_search_dongs.add((k, dname))
                cxs = d_item.get("complexes")
                if not isinstance(cxs, list) or len(cxs) == 0:
                    return False, f"shard_empty_complexes:{k}"
                for cx in cxs:
                    if not isinstance(cx, dict) or not _is_pos_finite(cx.get("sale_eok")) or not _is_pos_finite(cx.get("jeonse_eok")):
                        return False, f"shard_invalid_complex_price:{k}:{cx.get('name') if isinstance(cx, dict) else ''}"
                    cx_prices_actual.append(float(cx["sale_eok"]))
                    expected_search_cxs.add((k, dname, str(cx.get("name") or "").strip()))
            cx_prices_sorted = sorted(cx_prices_actual)
            if len(dongs) != int(idx_row.get("dong_count") or -1) or len(cx_prices_sorted) != int(idx_row.get("complex_count") or -1):
                return False, f"index_vs_shard_counts_mismatch:{k}"
            idx_cprices = sorted(float(p) for p in (idx_row.get("complex_prices_eok") or []))
            if len(idx_cprices) != len(cx_prices_sorted) or any(abs(a - b) > 1e-4 for a, b in zip(idx_cprices, cx_prices_sorted)):
                return False, f"index_vs_shard_complex_prices_mismatch:{k}"
            if abs(float(idx_row.get("complex_min_eok") or 0) - cx_prices_sorted[0]) > 1e-4:
                return False, f"index_vs_shard_complex_min_mismatch:{k}"

            actual_dong_total += len(dongs)
            actual_cx_total += len(cx_prices_sorted)

            dates_52w = dv.get("dates_52w")
            s_ser = dv.get("sale_series_52w")
            j_ser = dv.get("jeonse_series_52w")
            if (
                not isinstance(dates_52w, list) or len(dates_52w) == 0
                or not isinstance(s_ser, list) or not isinstance(j_ser, list)
                or not (len(dates_52w) == len(s_ser) == len(j_ser))
                or str(dates_52w[-1]) != kb_week_date
                or not all(is_valid_calendar_date(str(dt)) and str(dt) <= man_date for dt in dates_52w)
            ):
                return False, f"shard_invalid_series:{k}"
            # R2-P0-04 (R5): 시계열 날짜 엄격 단조증가 + 전체 비결측 원소 양수·유한값 + 최신 원소 지수 일치 + 직전 주 지수↔wow 재계산 검증!
            if any(str(dates_52w[idx]) <= str(dates_52w[idx - 1]) for idx in range(1, len(dates_52w))):
                return False, f"shard_non_monotonic_series_dates:{k}"
            if any(v is not None and not _is_pos_finite(v) for v in s_ser):
                return False, f"shard_invalid_sale_series_value:{k}"
            if any(v is not None and not _is_pos_finite(v) for v in j_ser):
                return False, f"shard_invalid_jeonse_series_value:{k}"
            if not _is_pos_finite(s_ser[-1]) or not _is_pos_finite(j_ser[-1]):
                return False, f"shard_invalid_series_latest:{k}"
            if abs(float(s_ser[-1]) - float(dv["sale_idx"])) > 1e-3 or abs(float(j_ser[-1]) - float(dv["jeonse_idx"])) > 1e-3:
                return False, f"shard_series_vs_idx_mismatch:{k}"
            if len(dates_52w) >= 2:
                gap_1w = (date.fromisoformat(str(dates_52w[-1])) - date.fromisoformat(str(dates_52w[-2]))).days
                if 5 <= gap_1w <= 9:
                    for ser_vals, w_key in ((s_ser, "wow_sale_pct"), (j_ser, "wow_jeonse_pct")):
                        prev_v, cur_v, rep_w = ser_vals[-2], ser_vals[-1], dv.get(w_key)
                        if prev_v is not None and rep_w is not None:
                            d_cur = Decimal(str(cur_v))
                            d_prev = Decimal(str(prev_v))
                            d_calc = ((d_cur - d_prev) / d_prev) * Decimal("100")
                            d_rep = Decimal(str(rep_w))
                            if (d_cur > d_prev and d_rep < 0) or (d_cur < d_prev and d_rep > 0):
                                return False, f"shard_series_wow_sign_mismatch:{k}:{w_key}"
                            if abs(d_rep - d_calc) > Decimal("0.06"):
                                return False, f"shard_series_wow_mismatch:{k}:{w_key}:rep={rep_w}!=calc={float(d_calc):.3f}"
            shard_codes.add(k)

    if shard_codes != idx_codes:
        return False, f"shard_vs_index_mismatch:missing={sorted(idx_codes - shard_codes)[:3]} extra={sorted(shard_codes - idx_codes)[:3]}"
    if actual_dong_total != idx_dong_total or actual_cx_total != idx_cx_total:
        return False, f"shard_dong_complex_mismatch:shards={actual_dong_total}/{actual_cx_total} idx={idx_dong_total}/{idx_cx_total}"
    actual_search_dongs = {(str(e.get("kb") or ""), str(e.get("dong") or "")) for e in search_entries if e.get("kind") == "동·생활권"}
    actual_search_cxs = {(str(e.get("kb") or ""), str(e.get("dong") or ""), str(e.get("complex") or "")) for e in search_entries if e.get("kind") == "아파트"}
    if not expected_search_dongs.issubset(actual_search_dongs) or not expected_search_cxs.issubset(actual_search_cxs):
        return False, "search_entries_coverage_incomplete"

    # R2-P0-04 (R5): snapshot 4대 순위표 중복·길이·정렬·상위 구성 완전 재계산 교차 검증!
    ranking_specs = (
        ("top_gainers_seoul", [r for r in idx_by_code.values() if r.get("sido") == "서울" and r.get("wow_sale_pct") is not None], "wow_sale_pct", True),
        ("top_gainers_gg", [r for r in idx_by_code.values() if r.get("sido") == "경기" and r.get("wow_sale_pct") is not None], "wow_sale_pct", True),
        ("top_jeonse_ratio", list(idx_by_code.values()), "jeonse_ratio", True),
        ("top_pullback", [r for r in idx_by_code.values() if r.get("dd_2y_pct") is not None], "dd_2y_pct", False),
    )
    for list_key, eligible_rows, score_key, desc in ranking_specs:
        lst = snap.get(list_key)
        if not isinstance(lst, list):
            return False, f"snapshot_list_invalid:{list_key}"
        exp_len = min(8, len(eligible_rows))
        if len(lst) != exp_len:
            return False, f"snapshot_list_length_mismatch:{list_key}:got={len(lst)}!=expected={exp_len}"
        seen_ekb: set[str] = set()
        actual_scores: list[float] = []
        for entry in lst:
            if not isinstance(entry, dict):
                return False, f"snapshot_list_entry_not_dict:{list_key}"
            ekb = str(entry.get("kb_code") or "")
            if ekb in seen_ekb:
                return False, f"snapshot_list_duplicate_code:{list_key}:{ekb}"
            seen_ekb.add(ekb)
            idx_ref = idx_by_code.get(ekb)
            if idx_ref is None:
                return False, f"snapshot_list_unknown_code:{list_key}:{ekb}"
            if list_key == "top_gainers_seoul" and (entry.get("sido") != "서울" or entry.get("wow_sale_pct") is None):
                return False, f"snapshot_invalid_seoul_gainer:{ekb}"
            if list_key == "top_gainers_gg" and (entry.get("sido") != "경기" or entry.get("wow_sale_pct") is None):
                return False, f"snapshot_invalid_gg_gainer:{ekb}"
            if list_key == "top_pullback" and entry.get("dd_2y_pct") is None:
                return False, f"snapshot_invalid_pullback:{ekb}"
            # R2-P0-04 & R7-P1-01 (R7): 순위표 필수 14개 필드 존재·자료형·값 필수 검증 + 복사된 전체 필드 완전 일치!
            for skey in ("sido", "name", "zone", "reg_status", "speculative_zone", "adjusted_zone", "regulation", "toheoje_note", "sale_eok", "jeonse_eok", "jeonse_ratio", "wow_sale_pct", "y1_sale_pct", "dd_2y_pct"):
                if skey not in entry or entry.get(skey) != idx_ref.get(skey):
                    return False, f"snapshot_vs_index_mismatch:{list_key}:{ekb}:{skey}:{entry.get(skey)!r}!={idx_ref.get(skey)!r}"
            if not _is_pos_finite(entry.get("sale_eok")) or not _is_pos_finite(entry.get("jeonse_eok")):
                return False, f"snapshot_list_invalid_price:{list_key}:{ekb}"
            for skey, sval in entry.items():
                if skey in idx_ref and sval != idx_ref.get(skey):
                    return False, f"snapshot_vs_index_field_mismatch:{list_key}:{ekb}:{skey}:{sval!r}!={idx_ref.get(skey)!r}"
            actual_scores.append(float(entry[score_key]))
        expected_scores = sorted((float(r[score_key]) for r in eligible_rows), reverse=desc)[:exp_len]
        if actual_scores != expected_scores:
            return False, f"snapshot_list_order_or_top_mismatch:{list_key}"

    # R2-P0-04 (R5): zone_summary 권역 중복·누락·sido·소속·최고 변동률 선도·평균 완전 재계산 검증!
    zlist = snap.get("zone_summary")
    zone_rows_by_name: dict[str, list[dict[str, Any]]] = {}
    for r in idx_by_code.values():
        zone_rows_by_name.setdefault(str(r.get("zone") or ""), []).append(r)
    if not isinstance(zlist, list) or len(zlist) != len(zone_rows_by_name):
        return False, "snapshot_zone_summary_count_mismatch"
    seen_zones: set[str] = set()
    for z in zlist:
        if not isinstance(z, dict):
            return False, "snapshot_zone_entry_not_dict"
        zname = str(z.get("zone") or "")
        if zname in seen_zones or zname not in zone_rows_by_name:
            return False, f"snapshot_zone_duplicate_or_unknown:{zname}"
        seen_zones.add(zname)
        zrows = zone_rows_by_name[zname]
        if int(z.get("count") or 0) != len(zrows):
            return False, f"snapshot_zone_rows_mismatch:{zname}"
        if z.get("sido") != zrows[0].get("sido"):
            return False, f"snapshot_zone_sido_mismatch:{zname}:{z.get('sido')!r}!={zrows[0].get('sido')!r}"
        z_codes = {str(x["kb_code"]) for x in zrows}
        valid_zw_rows = [x for x in zrows if x["wow_sale_pct"] is not None]
        if not valid_zw_rows:
            if z.get("leader_kb_code") is not None or z.get("leader_name") is not None or z.get("leader_wow_pct") is not None:
                return False, f"snapshot_zone_spurious_leader_when_missing:{zname}"
        else:
            lkb = str(z.get("leader_kb_code") or "")
            if lkb not in z_codes:
                return False, f"snapshot_zone_leader_outside_zone:{zname}:{lkb}"
            lref = idx_by_code[lkb]
            max_zw = max(x["wow_sale_pct"] for x in valid_zw_rows)
            if lref.get("wow_sale_pct") != max_zw:
                return False, f"snapshot_zone_leader_not_max:{zname}:{lkb}:{lref.get('wow_sale_pct')}!={max_zw}"
            if z.get("leader_name") != lref.get("name") or z.get("leader_wow_pct") != lref.get("wow_sale_pct"):
                return False, f"snapshot_zone_leader_mismatch:{zname}:{lkb}"
        exp_sale = round(sum(float(x["sale_eok"]) for x in zrows) / len(zrows), 2)
        exp_jr = round(sum(float(x["jeonse_ratio"]) for x in zrows) / len(zrows), 1)
        valid_zw = [x["wow_sale_pct"] for x in valid_zw_rows]
        exp_zw = round(sum(valid_zw) / len(valid_zw), 2) if valid_zw else None
        if z.get("avg_sale_eok") != exp_sale or z.get("avg_jeonse_ratio") != exp_jr or z.get("avg_wow_pct") != exp_zw:
            return False, f"snapshot_zone_avg_mismatch:{zname}"

    s_valid_wows = [r["wow_sale_pct"] for r in idx_by_code.values() if r.get("sido") == "서울" and r.get("wow_sale_pct") is not None]
    g_valid_wows = [r["wow_sale_pct"] for r in idx_by_code.values() if r.get("sido") == "경기" and r.get("wow_sale_pct") is not None]
    exp_s_rise = sum(1 for v in s_valid_wows if v > 0) if s_valid_wows else None
    exp_s_fall = sum(1 for v in s_valid_wows if v < 0) if s_valid_wows else None
    exp_g_rise = sum(1 for v in g_valid_wows if v > 0) if g_valid_wows else None
    exp_g_fall = sum(1 for v in g_valid_wows if v < 0) if g_valid_wows else None
    if smacro.get("seoul_rising_count") != exp_s_rise or smacro.get("gg_rising_count") != exp_g_rise:
        return False, f"macro_rising_count_mismatch:s={smacro.get('seoul_rising_count')}!={exp_s_rise},g={smacro.get('gg_rising_count')}!={exp_g_rise}"
    if smacro.get("seoul_falling_count") != exp_s_fall or smacro.get("gg_falling_count") != exp_g_fall:
        return False, f"macro_falling_count_mismatch:s={smacro.get('seoul_falling_count')}!={exp_s_fall},g={smacro.get('gg_falling_count')}!={exp_g_fall}"

    # R2-P0-04 (R5/R6): snapshot.rates ↔ rates.bonds ↔ macro_indices 티커 및 공식 policy_rules 정합성 전수 검증!
    srates = snap.get("rates")
    if not isinstance(srates, dict):
        return False, "snapshot_rates_missing"
    if srates.get("policy_rules") != POLICY_RULES:
        return False, "rates_policy_rules_mismatch"
    if isinstance(srates, dict):
        sbonds = srates.get("bonds") if isinstance(srates.get("bonds"), dict) else {}
        for rk in ("kr1y", "kr3y", "kr5y", "kr10y"):
            rv = srates.get(rk)
            bv = (sbonds.get(rk) or {}).get("value") if isinstance(sbonds.get(rk), dict) else None
            if rv is not None and not _is_pos_finite(rv):
                return False, f"rates_invalid_value:{rk}={rv!r}"
            if bv is not None and not _is_pos_finite(bv):
                return False, f"rates_bond_invalid_value:{rk}={bv!r}"
            if rv is not None and bv is not None and abs(float(rv) - float(bv)) > 1e-4:
                return False, f"rates_vs_bond_mismatch:{rk}:{rv}!={bv}"
        m_idxs = snap.get("macro_indices") if isinstance(snap.get("macro_indices"), list) else []
        tk_by_id = {str(x.get("id") or ""): x for x in m_idxs if isinstance(x, dict)}
        tk_checks = (
            ("SEOUL_AVG", smacro.get("seoul_avg_sale_eok")),
            ("GG_AVG", smacro.get("gg_avg_sale_eok")),
            ("BOK_RATE", srates.get("bok_base_rate")),
            ("KR5Y", srates.get("kr5y")),
            ("COFIX", srates.get("cofix_new")),
        )
        for tk_id, exp_val in tk_checks:
            if tk_id in tk_by_id and exp_val is not None:
                got_val = tk_by_id[tk_id].get("close")
                if got_val is None or abs(float(got_val) - float(exp_val)) > 1e-4:
                    return False, f"macro_ticker_mismatch:{tk_id}:{got_val}!={exp_val}"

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


def is_snapshot_serving_valid(rel_dir: Path, data: dict[str, Any]) -> bool:
    """R2-P0-04 (R7): 승격 후 활성 snapshot.json 변조(LTV 0.70 등) 시 손상된 금융 데이터의 런타임 공개 차단."""
    snap_path = rel_dir / "snapshot.json"
    man_path = rel_dir / "release.json"
    if man_path.is_file():
        man = _load_json(man_path, None)
        if not isinstance(man, dict):
            return False
        checksums = man.get("checksums")
        if isinstance(checksums, dict) and isinstance(checksums.get("snapshot.json"), str):
            try:
                if _sha256_file(snap_path) != checksums["snapshot.json"]:
                    return False
            except OSError:
                return False
    rates = data.get("rates")
    if isinstance(rates, dict):
        if "policy_rules" in rates and rates.get("policy_rules") != POLICY_RULES:
            return False
        bonds = rates.get("bonds")
        if isinstance(bonds, dict) and rates.get("kr5y") is not None and isinstance(bonds.get("kr5y"), dict) and bonds["kr5y"].get("value") is not None:
            if not _is_pos_finite(rates.get("kr5y")) or abs(float(rates["kr5y"]) - float(bonds["kr5y"]["value"])) > 1e-4:
                return False
    return True


def load_snapshot(rel_dir: Path | None = None) -> dict[str, Any]:
    """R2-P1-06 & R2-P0-04 (R7): 빈 객체({})·불완전 메타데이터·변조 스냅샷 시 미준비(503) 안전 반환(HTTP 500 0건)."""
    d = rel_dir or active_release_dir()
    data = _load_json(d / "snapshot.json", None)
    base = _empty_snapshot()
    if not isinstance(data, dict):
        return base
    meta = data.get("meta")
    if not isinstance(meta, dict) or type(meta.get("run_id")) is not int or meta.get("run_id", 0) <= 0:
        return base
    if not is_snapshot_serving_valid(d, data):
        return base
    merged = {
        **base,
        **data,
        "meta": {**base["meta"], **meta},
        "macro": {**base["macro"], **(data.get("macro") if isinstance(data.get("macro"), dict) else {})},
        "rates": {**base["rates"], **(data.get("rates") if isinstance(data.get("rates"), dict) else {})},
        "macro_indices": data.get("macro_indices") if isinstance(data.get("macro_indices"), list) else [],
        "zone_summary": data.get("zone_summary") if isinstance(data.get("zone_summary"), list) else [],
        "top_gainers_seoul": data.get("top_gainers_seoul") if isinstance(data.get("top_gainers_seoul"), list) else [],
        "top_gainers_gg": data.get("top_gainers_gg") if isinstance(data.get("top_gainers_gg"), list) else [],
        "top_jeonse_ratio": data.get("top_jeonse_ratio") if isinstance(data.get("top_jeonse_ratio"), list) else [],
        "top_pullback": data.get("top_pullback") if isinstance(data.get("top_pullback"), list) else [],
    }
    return merged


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


def _is_valid_briefing_nested(obj: dict[str, Any]) -> bool:
    """R2-P1-10 (R5): stories·story_arc·watch_areas·news·youtube·summary_3lines 중첩 자료형 검증."""
    if not isinstance(obj, dict):
        return False
    if "comic" in obj and obj["comic"] is not None and not isinstance(obj["comic"], dict):
        return False
    if "summary_3lines" in obj and obj["summary_3lines"] is not None:
        if not isinstance(obj["summary_3lines"], list) or not all(isinstance(x, str) for x in obj["summary_3lines"]):
            return False
    if "stories" in obj and obj["stories"] is not None:
        if not isinstance(obj["stories"], list):
            return False
        for st in obj["stories"]:
            if not isinstance(st, dict):
                return False
            if "story_arc" in st:
                if not isinstance(st["story_arc"], list) or not all(isinstance(a, dict) for a in st["story_arc"]):
                    return False
            if "watch_areas" in st:
                if not isinstance(st["watch_areas"], list) or not all(isinstance(w, dict) for w in st["watch_areas"]):
                    return False
    for list_k in ("news", "youtube"):
        if list_k in obj and obj[list_k] is not None:
            if not isinstance(obj[list_k], list) or not all(isinstance(x, dict) for x in obj[list_k]):
                return False
    return True


def list_comic_archive(rel_dir: Path | None = None) -> list[dict[str, Any]]:
    """R2-P1-04 (R5): 현재 고정/활성 릴리스 날짜 항목은 불변 briefing.json을 우선 사용해 승격 중 세대 혼합 차단."""
    items: list[dict[str, Any]] = []
    if not COMICS_DIR.is_dir():
        return items
    d = rel_dir or active_release_dir()
    raw_base = _load_json(d / "briefing.json", None)
    base_b = raw_base if isinstance(raw_base, dict) else {}
    base_dt = str(base_b.get("as_of_date") or "").strip()
    # R2-P1-04 (R7): 활성 기준일을 읽지 못하거나 유효하지 않으면 fail-closed (미확정 미래 날짜 노출 0건!)
    if not is_valid_calendar_date(base_dt):
        return items

    for day_dir in sorted(COMICS_DIR.iterdir(), reverse=True):
        if not day_dir.is_dir() or not is_valid_calendar_date(day_dir.name):
            continue
        dt = day_dir.name
        # R2-P1-04 (R6): 활성/고정 릴리스 기준일보다 미래(다음 날짜 미확정 승격 중·실패 잔존) 디렉터리 노출 원천 차단!
        if dt > base_dt:
            continue
        sheet_name = None
        for cand in ("sheet.jpg", "sheet.jpeg", "sheet.png", "sheet.webp"):
            if (day_dir / cand).is_file():
                sheet_name = cand
                break
        if not sheet_name:
            continue
        if dt == base_dt and base_b:
            b = base_b
        else:
            raw_b = _load_json(day_dir / f"briefing_{dt}.json", None)
            b = raw_b if isinstance(raw_b, dict) else {}
        comic_obj = b.get("comic") if isinstance(b.get("comic"), dict) else {}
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
    """R2-P1-04 & R2-P1-10 (R5): 당일 날짜는 불변 릴리스 briefing.json 고정(승격 중 미확정 노출·정적 세대 혼합 0건) + 중첩 구조 손상 404/무500."""
    d = rel_dir or active_release_dir()
    raw_base = _load_json(d / "briefing.json", {})
    base = raw_base if isinstance(raw_base, dict) else {}
    archive = list_comic_archive(rel_dir=d)

    def _safe_stories(raw: Any) -> list[dict[str, Any]]:
        if not isinstance(raw, list):
            return []
        out: list[dict[str, Any]] = []
        for st in raw:
            if not isinstance(st, dict):
                continue
            item = dict(st)
            item["story_arc"] = [a for a in (st.get("story_arc") if isinstance(st.get("story_arc"), list) else []) if isinstance(a, dict)]
            item["watch_areas"] = [w for w in (st.get("watch_areas") if isinstance(st.get("watch_areas"), list) else []) if isinstance(w, dict)]
            out.append(item)
        return out

    if target_date is not None:
        if not is_valid_calendar_date(target_date):
            return None
        matched = next((a for a in archive if a["date"] == target_date), None)
        day_brief_path = COMICS_DIR / target_date / f"briefing_{target_date}.json"
        base_dt = str(base.get("as_of_date") or "").strip()
        # R2-P1-04 (R7): 활성 기준일을 확인하지 못하거나 기준일 이후 날짜인 경우 무조건 fail-closed (HTTP 404)!
        if not is_valid_calendar_date(base_dt) or target_date > base_dt:
            return None

        def _comic_dates_match(obj: dict[str, Any], want: str) -> bool:
            raw_c = obj.get("comic")
            if raw_c is not None and not isinstance(raw_c, dict):
                return False
            c = raw_c if isinstance(raw_c, dict) else {}
            for ck in ("date", "episode_date"):
                cv = str(c.get(ck) or "").strip()
                if cv and cv != want:
                    return False
            return True

        is_pinned_or_promoting = (_PINNED_RELEASE_DIR.get() is not None) or (DATA_DIR / ".release_promoting").exists()

        if target_date == base_dt and _comic_dates_match(base, target_date) and _is_valid_briefing_nested(base):
            # R2-P1-04 (R5): 승격 중·정적 빌드 고정 중에는 변경 가능한 날짜별 파일을 읽지 않고 불변 릴리스 briefing.json만 반환!
            # 평시 조회에서도 날짜별 아카이브 JSON이 손상(구문·배열·null·중첩 타입·타일)된 경우에는 404 차단!
            if not is_pinned_or_promoting and day_brief_path.exists():
                day_b = _load_json(day_brief_path, None)
                if (
                    not isinstance(day_b, dict)
                    or str(day_b.get("as_of_date") or "").strip() != target_date
                    or not _comic_dates_match(day_b, target_date)
                    or not _is_valid_briefing_nested(day_b)
                ):
                    return None
            src = base
        elif day_brief_path.exists():
            day_b = _load_json(day_brief_path, None)
            if (
                not isinstance(day_b, dict)
                or str(day_b.get("as_of_date") or "").strip() != target_date
                or not _comic_dates_match(day_b, target_date)
                or not _is_valid_briefing_nested(day_b)
            ):
                return None
            src = day_b
        else:
            return None

        raw_src_comic = src.get("comic")
        comic = dict(raw_src_comic) if isinstance(raw_src_comic, dict) else {}
        if matched:
            comic["date"] = target_date
            comic["episode_date"] = target_date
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
            "summary_3lines": [x for x in (src.get("summary_3lines") if isinstance(src.get("summary_3lines"), list) else []) if isinstance(x, str)],
            "stories": _safe_stories(src.get("stories")),
            "comic": comic,
            "news": [x for x in (src.get("news") if isinstance(src.get("news"), list) else []) if isinstance(x, dict)],
            "youtube": [x for x in (src.get("youtube") if isinstance(src.get("youtube"), list) else []) if isinstance(x, dict)],
            "kei_inbox": src.get("kei_inbox"),
            "archive": archive,
        }

    dt = str(base.get("as_of_date") or "").strip()
    # 당일 브리핑에는 당일 날짜와 일치하는 만화 이미지만 결합 (당일 이미지 미생성 시 과거 이미지를 당일 만화처럼 결합 금지!)
    matched = next((a for a in archive if a["date"] == dt), None) if dt else None
    raw_base_comic = base.get("comic")
    comic = dict(raw_base_comic) if isinstance(raw_base_comic, dict) else {}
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
        "summary_3lines": [x for x in (base.get("summary_3lines") if isinstance(base.get("summary_3lines"), list) else []) if isinstance(x, str)],
        "stories": _safe_stories(base.get("stories")),
        "comic": comic,
        "news": [x for x in (base.get("news") if isinstance(base.get("news"), list) else []) if isinstance(x, dict)],
        "youtube": [x for x in (base.get("youtube") if isinstance(base.get("youtube"), list) else []) if isinstance(x, dict)],
        "kei_inbox": base.get("kei_inbox"),
        "archive": archive,
    }
