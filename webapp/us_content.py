"""us_content.py — 미장 반등 데스크 웹앱 뷰 모델 · 스냅샷/샤드/만화 아카이브 로더 · 초보자 가이드 (stdlib only)."""
from __future__ import annotations

from contextlib import contextmanager
from contextvars import ContextVar
import hashlib
import json
import re
from pathlib import Path
from typing import Any

from us_desk import db as us_db
from us_desk.config import COMICS_DIR, DATA_DIR, DB_PATH, LATEST_DIR, RELEASES_DIR, SCHEDULE_HOUR, SCHEDULE_MINUTE

US_NAV_ITEMS = [
    ("home", "/us/", "모닝 브리핑", "i-home"),
    ("screener", "/us/screener", "반등 스크리너", "i-chart"),
    ("comic", "/us/comic", "오늘의 미장", "i-comic"),
    ("guide", "/us/guide", "초보자 가이드", "i-book"),
]

US_BEGINNER_GLOSSARY = [
    {
        "term": "고점 대비 낙폭 (5Y · 1Y · 6M · 3M · 1M)",
        "badge": "가격 위치",
        "desc": "미국 주식(NASDAQ·NYSE·AMEX) 및 US ETF의 5년~1개월 액면분할 수정주가 고점 대비 현재 주가 위치를 %로 표시합니다. 상장 5년 미만 종목은 실제 관측 봉 수를 상세 화면에 병기합니다.",
    },
    {
        "term": "미장 재무 점수 (0/4 ~ 4/4 · SEC EDGAR 결합)",
        "badge": "기업 체력",
        "desc": "① 흑자 경영(EBIT·순이익 흑자), ② 실적 성장(매출 YoY 증가 또는 영업이익 증가), ③ 자본 효율(SEC 10-K GAAP ROE ≥ 5% 또는 ROA ≥ 5%, 자본잠식 제외), ④ 안정·밸류(검증된 SEC 부채비율 0~250% & 적정 PER/PBR) 4가지 기준입니다. 부채비율 미수집 종목은 4/4 만점을 부여하지 않고 미확인으로 분리 표기합니다.",
    },
    {
        "term": "기술 조건 (0/5 ~ 5/5 충족 · 유동성 $5M 기준)",
        "badge": "스크리닝 체크",
        "desc": "① 20일 이평선 상회, ② MACD 모멘텀 개선, ③ 일봉 RSI(14) 38~74 구간, ④ 5일/20일 평균 거래량 비율 1.05배 이상, ⑤ 저점 높이기 또는 1M 고점 근접 5가지 조건입니다. 유동성 기준은 20일 중앙 거래대금 $5M 이상·주가 $2 이상입니다.",
    },
    {
        "term": "월가 애널리스트 컨센서스 & SEC 공시",
        "badge": "월가·공시",
        "desc": "종목 상세에서 월가 애널리스트 평균·최고·최저 목표주가와 투자의견 점수를 함께 제공하며, 미국 증권거래위원회(SEC EDGAR) 공식 10-K/10-Q 공시 페이지로 원클릭 연결됩니다.",
    },
    {
        "term": "CNN 공포·탐욕 지수 & VIX · 미 10년 국채금리",
        "badge": "시장 체온",
        "desc": "S&P 500·나스닥·SOX 반도체 지수와 함께 CNN Fear & Greed(0~100), VIX 변동성 지수, 미 10년물 국채금리(US10Y), 달러 인덱스(DXY), NYSE·NASDAQ 등락 종목 수를 한눈에 확인합니다.",
    },
    {
        "term": "미국장 거래시간 & 차트 제공 범위 (KST 기준)",
        "badge": "거래 시간",
        "desc": "미국 정규장은 서머타임(3~11월) 22:30~05:00 KST, 동절기(11~3월) 23:30~06:00 KST입니다. 정적 공개 웹은 60일 일봉·주봉 차트를 제공하며, 로컬 데스크 실행 시 프리마켓·애프터마켓 포함 1분~60분 분봉 차트를 함께 조회합니다.",
    },
]

_ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}\Z")
_REL_TAG_RE = re.compile(r"^[A-Za-z0-9_.-]+\Z")


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_release_manifest(rel_dir: Path, check_hashes: bool = True) -> tuple[bool, int | None, str]:
    """P0-07: US 릴리스 매니페스트(release.json)·4대 JSON·64개 샤드 SHA-256 무결성 검증."""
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
    for fname in ("snapshot.json", "stocks_index.json", "featured_details.json", "briefing.json"):
        p = rel_dir / fname
        if not p.is_file():
            return False, rid, f"missing_core_file:{fname}"
        exp_h = checksums.get(fname)
        if check_hashes and (not isinstance(exp_h, str) or _sha256_file(p) != exp_h):
            return False, rid, f"checksum_mismatch:{fname}"
    for b_idx in range(64):
        bk = f"{b_idx:02d}"
        sp = rel_dir / "details" / f"{bk}.json"
        if not sp.is_file():
            return False, rid, f"missing_shard:{bk}"
        exp_sh = shard_checksums.get(bk)
        if check_hashes and (not isinstance(exp_sh, str) or _sha256_file(sp) != exp_sh):
            return False, rid, f"shard_checksum_mismatch:{bk}"
    return True, rid, "ok"


def schedule_summary() -> str:
    return f"매일 {SCHEDULE_HOUR:02d}:{SCHEDULE_MINUTE:02d} KST (미장 마감 후)"


def _load_json(path: Path, default: Any) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except Exception:
        return default


_PINNED_RELEASE_DIR: ContextVar[Path | None] = ContextVar("us_pinned_release_dir", default=None)


@contextmanager
def pin_release_dir(rel_dir: Path | None):
    """P0-G: 빌드·요청 단위 단일 US 릴리스 디렉터리 스레드 안전 고정 컨텍스트(ContextVar)."""
    token = _PINNED_RELEASE_DIR.set(rel_dir)
    try:
        yield rel_dir
    finally:
        _PINNED_RELEASE_DIR.reset(token)


def active_release_dir() -> Path:
    pinned = _PINNED_RELEASE_DIR.get()
    if pinned is not None:
        return pinned
    return us_db.resolve_active_release_dir(DATA_DIR, LATEST_DIR)


def resolve_release_dir_for_tag(tag: str | None) -> Path | None:
    """P0-G & P0-D: ?r=<release_tag> 요청 시 승격 완료(release.json 존재 & .uncommitted 없음) 불변 릴리스만 반환."""
    raw = str(tag or "").strip()
    if not raw:
        return active_release_dir()
    if not _REL_TAG_RE.match(raw):
        return None
    # P0-G: Search immutable RELEASES_DIR FIRST so ?r= never binds to mutable LATEST_DIR during promotion swap!
    m = re.match(r"^run(\d+)_", raw)
    if m and RELEASES_DIR.is_dir():
        rid_prefix = f"run_{int(m.group(1))}_"
        for d in sorted(RELEASES_DIR.iterdir(), reverse=True):
            if (
                d.is_dir()
                and d.name.startswith(rid_prefix)
                and not (d / ".uncommitted").exists()
                and (d / "release.json").is_file()
            ):
                s = _load_json(d / "snapshot.json", None)
                if isinstance(s, dict) and str((s.get("meta") or {}).get("release_tag") or "") == raw:
                    return d
    cur_dir = active_release_dir()
    if not (cur_dir / ".uncommitted").exists() and (cur_dir / "release.json").is_file():
        cur_snap = _load_json(cur_dir / "snapshot.json", None)
        if isinstance(cur_snap, dict) and str((cur_snap.get("meta") or {}).get("release_tag") or "") == raw:
            return cur_dir
    return None


def _empty_snapshot() -> dict[str, Any]:
    return {
        "meta": {
            "market_desk": "us",
            "currency": "USD",
            "generated_at": "아직 수집 전",
            "as_of_date": "-",
            "prev_compare_date": "-",
            "total_symbols_db": 0,
            "analyzed_count": 0,
            "corp_liquid_count": 0,
            "market_counts": {},
            "confirmed_5_5_count": 0,
            "fin_and_rebound_count": 0,
            "surge_warn_count": 0,
        },
        "macro": {"updated_at": "", "indices": [], "breadth": {}, "fear_greed": {}},
        "sectors": [],
        "tabs": {
            "top30": [],
            "weekly_surge": [],
            "weekly_changes": [],
            "top100": [],
            "watch_candidates": [],
            "etf_rebound": [],
        },
    }


def has_release_artifacts() -> bool:
    for p in (DATA_DIR / "current_release.json", LATEST_DIR / "snapshot.json"):
        if p.exists():
            return True
    return False


def load_snapshot(rel_dir: Path | None = None) -> dict[str, Any]:
    rel = rel_dir if rel_dir is not None else active_release_dir()
    obj = _load_json(rel / "snapshot.json", None)
    return obj if isinstance(obj, dict) else _empty_snapshot()


def load_stocks_index(rel_dir: Path | None = None) -> dict[str, Any]:
    rel = rel_dir if rel_dir is not None else active_release_dir()
    obj = _load_json(rel / "stocks_index.json", None)
    return obj if isinstance(obj, dict) else {"as_of_date": "-", "count": 0, "items": []}


def load_featured_details(rel_dir: Path | None = None) -> dict[str, Any]:
    rel = rel_dir if rel_dir is not None else active_release_dir()
    obj = _load_json(rel / "featured_details.json", None)
    return obj if isinstance(obj, dict) else {}


def load_detail_shard(bucket: str, rel_dir: Path | None = None) -> dict[str, Any]:
    if not re.match(r"^\d{2}\Z", bucket):
        return {}
    rel = rel_dir if rel_dir is not None else active_release_dir()
    obj = _load_json(rel / "details" / f"{bucket}.json", None)
    return obj if isinstance(obj, dict) else {}


def load_release_meta(rel_dir: Path | None = None) -> dict[str, Any]:
    rel = rel_dir if rel_dir is not None else active_release_dir()
    obj = _load_json(rel / "release.json", None)
    if not isinstance(obj, dict):
        obj = {}
    return {
        "run_id": obj.get("run_id"),
        "as_of_date": obj.get("as_of_date", ""),
        "promoted_at": obj.get("promoted_at", ""),
        "analyzed_count": obj.get("analyzed_count", 0),
        "shard_count": obj.get("shard_count", 64),
    }


def list_comic_archive() -> list[dict[str, Any]]:
    if not COMICS_DIR.is_dir():
        return []
    out: list[dict[str, Any]] = []
    for d in sorted(COMICS_DIR.iterdir(), key=lambda p: p.name, reverse=True):
        if not d.is_dir() or not _ISO_DATE_RE.match(d.name):
            continue
        sheet_file = None
        for ext in ("sheet.jpg", "sheet.jpeg", "sheet.png", "sheet.webp"):
            cand = d / ext
            if cand.is_file():
                sheet_file = cand
                break
        if sheet_file is None:
            continue
        man = _load_json(d / "manifest.json", {})
        if not isinstance(man, dict):
            man = {}
        try:
            sv = hashlib.sha256(sheet_file.read_bytes()).hexdigest()[:10]
        except Exception:
            sv = ""
        out.append({
            "date": d.name,
            "title": str(man.get("title") or f"{d.name} 오늘의 미장 6컷"),
            "subtitle": str(man.get("subtitle") or ""),
            "topic": str(man.get("topic") or "미국증시"),
            "panel_count": int(man.get("panel_count") or 6),
            "sheet_image": f"/us/comics/{d.name}/{sheet_file.name}",
            "sheet_v": sv,
        })
    return out


def load_briefing(
    target_date: str | None = None,
    rel_dir: Path | None = None,
    strict_release: bool = False,
) -> dict[str, Any] | None:
    archive = list_comic_archive()
    rel = rel_dir if rel_dir is not None else active_release_dir()
    raw = None
    if target_date:
        if not _ISO_DATE_RE.match(target_date):
            return None
        # P0-G: ALWAYS prioritize the pinned/active release's immutable briefing.json when its date matches target_date
        # so HTML cards and /api/us/briefing/<date>.json NEVER mix generations even if shared comic archive changes!
        cands = (
            (rel / "briefing.json", COMICS_DIR / target_date / f"briefing_{target_date}.json")
            if strict_release
            else (
                rel / "briefing.json",
                COMICS_DIR / target_date / f"briefing_{target_date}.json",
                LATEST_DIR / "briefing.json",
            )
        )
        for cand in cands:
            obj = _load_json(cand, None)
            if isinstance(obj, dict) and str(obj.get("date") or "") == target_date:
                raw = obj
                break
        selected_comic = next((a for a in archive if a["date"] == target_date), None)
        if raw is None and selected_comic is None:
            return None
        if raw is None:
            raw = {"date": target_date, "generated_at": "", "market_line": "", "hot_topics": [], "news": [], "youtube": []}
    else:
        raw = _load_json(rel / "briefing.json", None)
        if not isinstance(raw, dict):
            raw = {"date": "-", "generated_at": "", "market_line": "", "hot_topics": [], "news": [], "youtube": []}
        bdate = str(raw.get("date") or "")
        selected_comic = next((a for a in archive if a["date"] == bdate), None) or (archive[0] if archive else None)

    out = dict(raw)
    out["comic"] = selected_comic
    out["archive"] = archive
    out["date_consistent"] = bool(selected_comic and selected_comic.get("date") == out.get("date"))
    return out


def palette_items(snap: dict[str, Any], idx_payload: dict[str, Any]) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = [
        {"kind": "페이지", "title": "미장 모닝 브리핑", "sub": "S&P500 · 나스닥 · 공포·탐욕 · 6컷 미장 만화", "href": "/us/"},
        {"kind": "페이지", "title": "미장 반등 스크리너", "sub": "NASDAQ · NYSE · AMEX · US ETF 전종목 필터", "href": "/us/screener"},
        {"kind": "페이지", "title": "오늘의 미장 6컷 만화", "sub": "미국 증시 핫이슈 · CNBC/서학개미 유튜브", "href": "/us/comic"},
        {"kind": "페이지", "title": "미장 초보자 가이드", "sub": "SEC 재무 4/4 · 기술 5/5 · 프리/애프터마켓 안내", "href": "/us/guide"},
        {"kind": "전환", "title": "국장 반등 데스크로 전환", "sub": "KOSPI · KOSDAQ · 국내 ETF 데스크", "href": "/"},
    ]
    for sec in (snap.get("sectors") or [])[:16]:
        items.append({
            "kind": "업종",
            "title": f"미장 업종: {sec['sector']}",
            "sub": f"{sec['count']}종목 · 1주 {sec['avg_1w']:+.1f}% · 5/5 {sec['confirmed_count']}개",
            "href": f"/us/screener?sector={sec['sector']}",
        })
    return items


def recent_run_logs(limit: int = 12) -> list[dict[str, Any]]:
    if not DB_PATH.exists():
        return []
    try:
        with us_db.get_conn(DB_PATH) as conn:
            rows = conn.execute(
                "SELECT id, started_at, finished_at, status, symbols_count, analyzed_count, message FROM run_logs ORDER BY id DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return [dict(r) for r in rows]
    except Exception:
        return []
