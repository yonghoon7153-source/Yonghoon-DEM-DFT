"""content.py — 웹앱 뷰 모델 · 스냅샷 로더 · 서버 계산 SVG 스파크라인 · 초보자 용어집."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

from krx_desk import comic_pipeline, db, news_youtube
from krx_desk.config import COMICS_DIR, DATA_DIR, DB_PATH, LATEST_DIR, SCHEDULE_HOUR, SCHEDULE_MINUTE

NAV_ITEMS = [
    ("home", "/", "모닝 브리핑", "i-home"),
    ("screener", "/screener", "반등 스크리너", "i-chart"),
    ("comic", "/comic", "오늘의 국장", "i-comic"),
    ("guide", "/guide", "초보자 가이드", "i-book"),
]

BEGINNER_GLOSSARY = [
    {
        "term": "고점 대비 낙폭 (5Y · 1Y · 6M · 3M · 1M)",
        "badge": "가격 위치",
        "desc": "해당 기간 중 가장 비쌌던 고점 대비 현재 주가가 몇 % 내려와 있는지 보여줍니다. 상장 기간이 5년(1,250봉) 또는 1년(250봉) 미만인 종목은 상세 화면에 실제 관측 봉 수(상장 N봉)를 함께 표시합니다.",
    },
    {
        "term": "재무 점수 (0/4 ~ 4/4 · 미수집 구분)",
        "badge": "기업 체력",
        "desc": "① 흑자 경영(영업이익·순이익 흑자), ② 실적 성장(매출 또는 영업이익 증가 — 단, 매출 증가·영업이익 감소 시 별도 경고 표시), ③ 자본 효율(ROE 5% 이상), ④ 안정·밸류(부채비율 200% 이하 & 적정 PBR/PER) 4가지 기준입니다. 재무 미수집 기업은 0점 불합격과 구분해 '미수집'으로 표시합니다.",
    },
    {
        "term": "기술 조건 (0/5 ~ 5/5 충족)",
        "badge": "스크리닝 체크",
        "desc": "① 20일 이평선 상회, ② MACD 모멘텀 개선, ③ 일봉 RSI(14) 38~74 중립~강세 구간, ④ 5일/20일 평균 거래량 비율 1.05배 이상, ⑤ 저점 높이기(Higher Low) 또는 1M 고점 근접 5가지 기술 조건의 충족 개수입니다. '5/5 충족'은 수익률이나 바닥 확정을 보장하지 않으며, 반드시 유동성·급등(🔥)·실적·공시를 함께 검증해야 합니다.",
    },
    {
        "term": "🔥 급등 주의 (단기 급등 — 쫓아가지 않기)",
        "badge": "위험 경고",
        "desc": "최근 1주(5거래일) +15% 이상 또는 3일 +12% 이상 급등한 종목에 붙습니다. 기술 조건 5/5를 충족하더라도 이미 단기 급등한 구간은 변동성이 크므로 추격 매수 자제를 권장합니다.",
    },
    {
        "term": "IN 신규 진입 / OUT 이탈 (실제 이력 비교)",
        "badge": "주간 변화",
        "desc": "직전 5거래일 전 같은 탭의 확정 명단과 비교해 새로 진입한 종목은 IN, 이탈한 종목은 OUT으로 표시합니다. 과거 확정 이력이 없는 첫 기준일에는 임의 추정 대신 '비교 대기'로 정직하게 표시합니다.",
    },
    {
        "term": "외국인 · 기관 · 개인 수급 및 상승·보합·하락",
        "badge": "시장 체온",
        "desc": "네이버 금융 경유 KRX 시장 데이터 기준으로 외국인·기관·개인 순매수와 상승·보합(전일 종가 대비 0%)·하락 종목 수를 보여줍니다. 국내 지수·외환·미국 지수는 각 시장별 관측 시각과 세션(마감/장중)을 분리 표기합니다.",
    },
]


def _safe_exists(path: Path) -> bool:
    try:
        return path.exists()
    except OSError:
        return False


def _safe_is_dir(path: Path) -> bool:
    try:
        return path.is_dir()
    except OSError:
        return False


def _get_req_cache() -> dict[Any, Any] | None:
    """Per-request verification cache stored on flask.g (zero overhead, no hard Flask dependency outside requests)."""
    try:
        from flask import g, has_request_context
        if has_request_context():
            cache = getattr(g, "_krx_release_cache", None)
            if cache is None:
                cache = {}
                g._krx_release_cache = cache
            return cache
    except Exception:
        pass
    return None


def _load_json(path: Path, default: Any) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def _file_hashes(path: Path) -> tuple[str, str]:
    h_sha = hashlib.sha256()
    h_md5 = hashlib.md5()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h_sha.update(chunk)
            h_md5.update(chunk)
    return h_sha.hexdigest(), h_md5.hexdigest()


def active_release_dir() -> Path:
    """P0-3: 교체 대상 폴더 바깥(DATA_DIR/current_release.json)의 단일 포인터를 최우선 읽어
    latest 교체 중에도 동시 GET이 빈 응답 없이 직전 불변 세대를 그대로 반환하도록 보장합니다."""
    return db.resolve_active_release_dir(DATA_DIR, LATEST_DIR)


def load_release_meta() -> dict[str, Any]:
    rel_dir = active_release_dir()
    rel = _load_json(rel_dir / "release.json", None)
    if not isinstance(rel, dict):
        rel = _load_json(LATEST_DIR / "release.json", {})
    if not isinstance(rel, dict):
        rel = {}
    return {
        "run_id": rel.get("run_id"),
        "as_of_date": rel.get("as_of_date", ""),
        "promoted_at": rel.get("promoted_at", ""),
        "analyzed_count": rel.get("analyzed_count", 0),
        "shard_count": rel.get("shard_count", 64),
    }


_REL_TAG_RE = re.compile(r"^run([1-9]\d*)(?:_([0-9A-Za-z]+))?\Z")
_REL_DIR_RE = re.compile(r"^run_([1-9]\d*)(?:_|\Z)")


def _strict_pos_int(v: Any) -> int | None:
    """Strict positive integer check rejecting bool, float, inf/nan (e.g. JSON 1e999), and strings."""
    if type(v) is int and v > 0:
        return v
    return None


def _empty_snapshot() -> dict[str, Any]:
    return {
        "meta": {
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
        "macro": {"updated_at": "", "indices": [], "breadth": {}},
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


def _effective_latest_dir() -> Path:
    """Resolve active latest dir cleanly even when tests monkeypatch DATA_DIR without overriding LATEST_DIR."""
    try:
        if LATEST_DIR.resolve().parent == DATA_DIR.resolve():
            return LATEST_DIR
    except Exception:
        pass
    return DATA_DIR / "latest"


def has_release_artifacts() -> bool:
    """True whenever any release pointer, active/in-progress promotion marker, backup/staging swap dir,
    immutable release dir, or latest artifact exists on disk (or filesystem access raises OSError -> fail-closed 503)."""
    eff_lat = _effective_latest_dir()
    for p in (
        DATA_DIR / "current_release.json",
        DATA_DIR / ".release_promoting",
        eff_lat / "snapshot.json",
        eff_lat / "release.json",
        eff_lat / "current.json",
    ):
        try:
            if p.exists():
                return True
        except OSError:
            return True
    # Codex 6.3 R14/R22 P0-1 & P1-05: Detect active/interrupted rename swap dirs, existing immutable releases,
    # OR any stat()/iterdir() OSError so routes ALWAYS fail closed with HTTP 503 instead of empty-200 or 500!
    lat_parent = eff_lat.parent
    try:
        if lat_parent.is_dir():
            swap_prefixes = (
                f".{eff_lat.name}_backup_",
                f".{eff_lat.name}_staging_",
                f".{eff_lat.name}_rollback_",
            )
            for entry in lat_parent.iterdir():
                if entry.name.startswith(swap_prefixes) or entry.name == ".release_promoting":
                    return True
    except OSError:
        return True
    releases_root = DATA_DIR / "releases"
    try:
        if releases_root.is_dir():
            for entry in releases_root.iterdir():
                if entry.is_dir() and _REL_DIR_RE.match(entry.name):
                    return True
    except OSError:
        return True
    return False


_REQUIRED_CORE_FILES = ("snapshot.json", "stocks_index.json", "featured_details.json", "briefing.json")
_ISO_DATE_RE_CONTENT = re.compile(r"^\d{4}-\d{2}-\d{2}\Z")


def _read_external_pointer_full() -> dict[str, Any] | None:
    """Codex 6.3 R20 P0-1: Single unified 4-field strict external pointer reader (exact parity with db.py)."""
    ext_ptr_path = DATA_DIR / "current_release.json"
    if not _safe_exists(ext_ptr_path):
        return None
    ptr = _load_json(ext_ptr_path, None)
    if not isinstance(ptr, dict):
        return None
    rid = _strict_pos_int(ptr.get("run_id"))
    if rid is None:
        return None
    raw_rel = ptr.get("release_dir")
    raw_as_of = ptr.get("as_of_date")
    if (
        not isinstance(raw_rel, str)
        or not raw_rel
        or raw_rel != raw_rel.strip()
        or not re.match(r"^[A-Za-z0-9_.-]+\Z", raw_rel)
        or not isinstance(raw_as_of, str)
        or not raw_as_of
        or raw_as_of != raw_as_of.strip()
        or not _ISO_DATE_RE_CONTENT.match(raw_as_of)
    ):
        return None
    m_dir = _REL_DIR_RE.match(raw_rel)
    if m_dir and int(m_dir.group(1)) != rid:
        return None
    acnt = _strict_pos_int(ptr.get("analyzed_count"))
    if acnt is None:
        return None
    return {
        "run_id": rid,
        "release_dir": raw_rel,
        "as_of_date": raw_as_of,
        "analyzed_count": acnt,
    }


def _read_external_commit_pointer() -> tuple[int, str] | None:
    """Read & strictly validate DATA_DIR/current_release.json as the single atomic commit record."""
    full = _read_external_pointer_full()
    if full is None:
        return None
    return full["run_id"], full["release_dir"]


def _is_committed_by_external_pointer(rel_dir: Path) -> bool:
    """Codex 6.3 R16 P0-2: True ONLY when current_release.json ALREADY commits this exact release dir
    (prevents a post-commit crash or Windows AV file lock on .uncommitted from bricking a committed release,
    while keeping ALL pre-commit/uncommitted stages and locked rollbacks 100% blocked)."""
    ext = _read_external_commit_pointer()
    if ext is None:
        return False
    ptr_rid, ptr_rel_name = ext
    try:
        releases_root = (DATA_DIR / "releases").resolve()
        target_rel = (releases_root / ptr_rel_name).resolve()
        cand_resolved = rel_dir.resolve()
        if cand_resolved != target_rel and cand_resolved != _effective_latest_dir().resolve():
            return False
    except Exception:
        return False
    rel_obj = _load_json(rel_dir / "release.json", None)
    if not isinstance(rel_obj, dict):
        return False
    if _strict_pos_int(rel_obj.get("run_id")) != ptr_rid:
        return False
    if str(rel_obj.get("release_dir") or "").strip() != ptr_rel_name:
        return False
    return True


def verify_release_manifest_with_obj(
    rel_dir: Path, *, check_hashes: bool = False
) -> tuple[bool, int | None, str, dict[str, Any] | None]:
    """Codex 6.3 R11–R22 P0-1, P0-2 & P1-05: Validate committed release manifest safely (all OSError/PermissionError
    caught cleanly -> False/503) and return the parsed release.json dict so callers avoid redundant reads."""
    try:
        has_uncomm = (rel_dir / ".uncommitted").exists()
    except OSError:
        return False, None, "릴리스 접근 오류(.uncommitted)", None
    if has_uncomm and not _is_committed_by_external_pointer(rel_dir):
        return False, None, "미승격(.uncommitted) 릴리스", None
    cur_path = rel_dir / "current.json"
    rel_path = rel_dir / "release.json"
    cur_obj: dict[str, Any] | None = None
    rel_obj: dict[str, Any] | None = None
    cur_rid: int | None = None
    rel_rid: int | None = None
    cur_dir_name = ""
    rel_dir_name = ""

    try:
        cur_exists = cur_path.exists()
        rel_exists = rel_path.exists()
    except OSError:
        return False, None, "매니페스트 상태 조회 오류", None

    if cur_exists:
        loaded_cur = _load_json(cur_path, None)
        if not isinstance(loaded_cur, dict):
            return False, None, "current.json 손상", None
        cur_obj = loaded_cur
        cur_rid = _strict_pos_int(cur_obj.get("run_id"))
        if cur_rid is None:
            return False, None, "current.json run_id 오류", None
        if _strict_pos_int(cur_obj.get("analyzed_count")) is None:
            return False, None, "current.json analyzed_count 오류", None
        raw_cur_as_of = cur_obj.get("as_of_date")
        if not isinstance(raw_cur_as_of, str) or not raw_cur_as_of or raw_cur_as_of != raw_cur_as_of.strip():
            return False, None, "current.json as_of_date 오류", None
        raw_cur_dir = cur_obj.get("release_dir")
        if not isinstance(raw_cur_dir, str) or not raw_cur_dir or raw_cur_dir != raw_cur_dir.strip():
            return False, None, "current.json release_dir 누락", None
        cur_dir_name = raw_cur_dir
        m_cd = _REL_DIR_RE.match(cur_dir_name)
        if m_cd and int(m_cd.group(1)) != cur_rid:
            return False, None, f"current.json run_id({cur_rid}) != release_dir({cur_dir_name})", None

    if rel_exists:
        loaded_rel = _load_json(rel_path, None)
        if not isinstance(loaded_rel, dict):
            return False, None, "release.json 손상", None
        rel_obj = loaded_rel
        rel_rid = _strict_pos_int(rel_obj.get("run_id"))
        if rel_rid is None:
            return False, None, "release.json run_id 오류", None
        if _strict_pos_int(rel_obj.get("analyzed_count")) is None:
            return False, None, "release.json analyzed_count 오류", None
        if not str(rel_obj.get("as_of_date") or "").strip():
            return False, None, "release.json as_of_date 누락", None
        rel_dir_name = str(rel_obj.get("release_dir") or "").strip()
        if not rel_dir_name:
            return False, None, "release.json release_dir 누락", None
        m_rd = _REL_DIR_RE.match(rel_dir_name)
        if m_rd and int(m_rd.group(1)) != rel_rid:
            return False, None, f"release.json run_id({rel_rid}) != release_dir({rel_dir_name})", None
        checksums = rel_obj.get("checksums")
        shard_checksums = rel_obj.get("shard_checksums")
        if not isinstance(checksums, dict) or not isinstance(shard_checksums, dict):
            return False, None, "release.json checksums/shard_checksums 누락", None
        for fname in _REQUIRED_CORE_FILES:
            if not re.match(r"^[0-9a-fA-F]{64}$", str(checksums.get(fname) or "").strip()):
                return False, None, f"release.json 핵심 체크섬 누락/형식 오류: {fname}", None
        for b_idx in range(64):
            bname = f"{b_idx:02d}.json"
            if not re.match(r"^[0-9a-fA-F]{64}$", str(shard_checksums.get(bname) or "").strip()):
                return False, None, f"release.json 샤드 체크섬 누락/형식 오류: details/{bname}", None
    else:
        return False, None, "release.json 누락", None

    if cur_obj is not None and rel_obj is not None:
        if cur_rid != rel_rid or cur_dir_name != rel_dir_name:
            return False, None, f"current.json({cur_rid}/{cur_dir_name}) != release.json({rel_rid}/{rel_dir_name})", None
        if str(cur_obj.get("as_of_date") or "") != str(rel_obj.get("as_of_date") or ""):
            return False, None, "current.json != release.json as_of_date", None
        if cur_obj.get("analyzed_count") != rel_obj.get("analyzed_count"):
            return False, None, "current.json != release.json analyzed_count", None

    if check_hashes and rel_obj is not None:
        checksums = rel_obj["checksums"]
        shard_checksums = rel_obj["shard_checksums"]
        for fname in _REQUIRED_CORE_FILES:
            exp_sha = str(checksums[fname]).strip().lower()
            fpath = rel_dir / fname
            try:
                if not fpath.exists():
                    return False, None, f"핵심 파일 누락: {fname}", None
                act_sha, _ = _file_hashes(fpath)
            except OSError:
                return False, None, f"핵심 파일 읽기 오류: {fname}", None
            if act_sha != exp_sha:
                return False, None, f"SHA-256 불일치: {fname}", None
        details_dir = rel_dir / "details"
        for b_idx in range(64):
            bname = f"{b_idx:02d}.json"
            exp_sha = str(shard_checksums[bname]).strip().lower()
            fpath = details_dir / bname
            try:
                if not fpath.exists():
                    return False, None, f"샤드 파일 누락: details/{bname}", None
                act_sha, _ = _file_hashes(fpath)
            except OSError:
                return False, None, f"샤드 파일 읽기 오류: details/{bname}", None
            if act_sha != exp_sha:
                return False, None, f"SHA-256 불일치: details/{bname}", None

    expected_rid = rel_rid if rel_rid is not None else cur_rid
    return True, expected_rid, "ok", rel_obj


def verify_release_manifest(rel_dir: Path, *, check_hashes: bool = False) -> tuple[bool, int | None, str]:
    ok, rid, msg, _ = verify_release_manifest_with_obj(rel_dir, check_hashes=check_hashes)
    return ok, rid, msg


def verify_release_file_hash(rel_dir: Path, rel_key: str, *, is_shard: bool = False) -> bool:
    """Codex 6.3 R12/R13/R21/R22 P0-2 & P1-05: Mandatory per-file SHA-256 check against release.json for ALL 68 artifacts.
    Catches ALL OSError/PermissionError (including stat/exists) cleanly so callers always return HTTP 503."""
    ok_man, _, _, rel_obj = verify_release_manifest_with_obj(rel_dir, check_hashes=False)
    if not ok_man or not isinstance(rel_obj, dict):
        return False
    tbl = rel_obj.get("shard_checksums") if is_shard else rel_obj.get("checksums")
    if not isinstance(tbl, dict):
        return False
    exp_sha = str(tbl.get(rel_key) or "").strip().lower()
    if not re.match(r"^[0-9a-f]{64}$", exp_sha):
        return False
    fpath = (rel_dir / "details" / rel_key) if is_shard else (rel_dir / rel_key)
    try:
        act_sha, _ = _file_hashes(fpath)
    except OSError:
        return False
    return act_sha == exp_sha


def _read_verified_release_json_once(
    rel_dir: Path,
    rel_key: str,
    *,
    is_shard: bool = False,
    manifest_obj: dict[str, Any] | None = None,
) -> dict[str, Any] | None:
    """Codex 6.3 R21/R22 P1-04 & P1-05: Read artifact bytes ONCE via read_bytes() (no separate stat/exists,
    zero TOCTOU between SHA-256 check and JSON parsing!). Any OSError/PermissionError/hash-mismatch/parse-error
    returns None cleanly (HTTP 503, NEVER HTTP 500 or double-read!)."""
    rel_obj = manifest_obj
    if rel_obj is None:
        ok_man, _, _, rel_obj = verify_release_manifest_with_obj(rel_dir, check_hashes=False)
        if not ok_man or not isinstance(rel_obj, dict):
            return None
    tbl = rel_obj.get("shard_checksums") if is_shard else rel_obj.get("checksums")
    if not isinstance(tbl, dict):
        return None
    exp_sha = str(tbl.get(rel_key) or "").strip().lower()
    if not re.match(r"^[0-9a-f]{64}$", exp_sha):
        return None
    fpath = (rel_dir / "details" / rel_key) if is_shard else (rel_dir / rel_key)
    try:
        raw_bytes = fpath.read_bytes()
    except OSError:
        return None
    if hashlib.sha256(raw_bytes).hexdigest() != exp_sha:
        return None
    try:
        parsed = json.loads(raw_bytes.decode("utf-8"))
    except Exception:
        return None
    return parsed if isinstance(parsed, dict) else None


def _read_verified_snapshot_once(rel_dir: Path, manifest_obj: dict[str, Any] | None = None) -> dict[str, Any] | None:
    return _read_verified_release_json_once(rel_dir, "snapshot.json", manifest_obj=manifest_obj)


def load_snapshot_strict_with_context() -> tuple[dict[str, Any], Path, str, dict[str, Any]] | None:
    """Codex 6.3 R8–R22 P0-1, P0-2 & P1-05: Request-scoped single-read strict loader returning
    (snapshot, rel_dir, raw_release_tag, manifest_obj) or None (HTTP 503).
    - Reads snapshot.json AT MOST ONCE per HTTP request (shared across route handler, context_processor, palette, APIs).
    - Catches ALL OSError/PermissionError (exists/stat/resolve/read_bytes) cleanly -> None (HTTP 503).
    - Enforces canonical db.validate_snapshot_structure (meta, macro, sectors, mandatory tabs)."""
    cache = _get_req_cache()
    cache_key = ("active_snap_ctx", str(DATA_DIR), str(LATEST_DIR))
    if cache is not None and cache_key in cache:
        return cache[cache_key]

    def _store(val: tuple[dict[str, Any], Path, str, dict[str, Any]] | None):
        if cache is not None:
            cache[cache_key] = val
        return val

    ext_ptr_path = DATA_DIR / "current_release.json"
    ptr_run_id: int | None = None
    ext_ptr_as_of = ""
    ext_ptr_acnt: int | None = None
    try:
        ext_ptr_exists = ext_ptr_path.exists()
    except OSError:
        return _store(None)

    if ext_ptr_exists:
        ptr_full = _read_external_pointer_full()
        if ptr_full is None:
            return _store(None)
        rel_name = ptr_full["release_dir"]
        ptr_run_id = ptr_full["run_id"]
        ext_ptr_as_of = ptr_full["as_of_date"]
        ext_ptr_acnt = ptr_full["analyzed_count"]
        try:
            releases_root = (DATA_DIR / "releases").resolve()
            rel_dir = (releases_root / rel_name).resolve()
        except OSError:
            return _store(None)
        if rel_dir.parent != releases_root:
            return _store(None)
    else:
        eff_lat = _effective_latest_dir()
        try:
            if (DATA_DIR / ".release_promoting").exists() or (eff_lat.parent / ".release_promoting").exists():
                return _store(None)
        except OSError:
            return _store(None)
        ok_lat, lat_rid, _, _ = verify_release_manifest_with_obj(eff_lat, check_hashes=False)
        if not ok_lat:
            return _store(None)
        rel_dir = active_release_dir()
        if lat_rid is not None:
            ptr_run_id = lat_rid

    ok_man, manifest_rid, _, rel_obj = verify_release_manifest_with_obj(rel_dir, check_hashes=False)
    if not ok_man or not isinstance(rel_obj, dict):
        return _store(None)
    if ptr_run_id is not None and manifest_rid is not None and ptr_run_id != manifest_rid:
        return _store(None)

    m_active_dir = _REL_DIR_RE.match(rel_dir.name)
    active_dir_rid = int(m_active_dir.group(1)) if m_active_dir else None
    if active_dir_rid is not None:
        if ptr_run_id is not None and ptr_run_id != active_dir_rid:
            return _store(None)
        if manifest_rid is not None and manifest_rid != active_dir_rid:
            return _store(None)

    expected_run_id = (
        ptr_run_id
        if ptr_run_id is not None
        else (manifest_rid if manifest_rid is not None else active_dir_rid)
    )

    raw = _read_verified_snapshot_once(rel_dir, manifest_obj=rel_obj)
    if not isinstance(raw, dict):
        return _store(None)
    ok_struct, _ = db.validate_snapshot_structure(
        raw,
        expected_run_id=expected_run_id,
        expected_as_of_date=(ext_ptr_as_of or None),
        expected_analyzed_count=ext_ptr_acnt,
    )
    if not ok_struct:
        return _store(None)
    meta = raw["meta"]
    analyzed_cnt = meta["analyzed_count"]
    as_of = meta["as_of_date"]
    rel_tag = meta["release_tag"]

    if _strict_pos_int(rel_obj.get("analyzed_count")) != analyzed_cnt:
        return _store(None)
    if str(rel_obj.get("as_of_date") or "").strip() != as_of:
        return _store(None)

    return _store((raw, rel_dir, rel_tag, rel_obj))


def load_snapshot_strict() -> dict[str, Any] | None:
    ctx = load_snapshot_strict_with_context()
    return ctx[0] if ctx is not None else None


def load_snapshot() -> dict[str, Any]:
    """Codex 6.3 R11/R22 P0-1 & P1-05: Always enforce strict generation/manifest validation (cached per request)."""
    strict = load_snapshot_strict()
    if strict is not None:
        return strict
    return _empty_snapshot()


def resolve_release_dir_for_tag(release_tag: str | None = None) -> Path:
    """Codex 6.3 R5 P0-C: ?r=run<N>_... 요청이 보관 중인 불변 릴리스 세대와 일치하면 해당 세대 디렉터리를 직접 반환."""
    tag = str(release_tag or "").strip()
    if tag:
        m = _REL_TAG_RE.match(tag)
        if m:
            rid = int(m.group(1))
            try:
                releases_root = (DATA_DIR / "releases").resolve()
                if releases_root.is_dir():
                    prefix = f"run_{rid}_"
                    exact = f"run_{rid}"
                    candidates = [
                        p for p in sorted(releases_root.iterdir(), key=lambda x: x.name, reverse=True)
                        if p.is_dir() and (p.name == exact or p.name.startswith(prefix))
                    ]
                    for cand_raw in candidates:
                        cand = cand_raw.resolve()
                        if cand.parent != releases_root or not (cand / "snapshot.json").exists():
                            continue
                        snap = _load_json(cand / "snapshot.json", None)
                        meta_tag = str(((snap or {}).get("meta") or {}).get("release_tag") or "").strip()
                        if not meta_tag or meta_tag == tag or not m.group(2):
                            return cand
            except OSError:
                return active_release_dir()
    return active_release_dir()


def _resolve_verified_release_bundle(release_tag: str | None = None) -> tuple[Path, str, dict[str, Any]] | None:
    """Codex 6.3 R12–R22 P0-1, P0-2, P1-04 & P1-05: Request-cached single-read resolver returning
    (rel_dir, verified_raw_release_tag, manifest_obj) or None (HTTP 503).
    Zero OSError->500 leaks on iterdir()/stat()/resolve(), zero redundant snapshot reads!"""
    cache = _get_req_cache()
    cache_key = ("rel_bundle", release_tag, str(DATA_DIR), str(LATEST_DIR))
    if cache is not None and cache_key in cache:
        return cache[cache_key]

    def _store(val: tuple[Path, str, dict[str, Any]] | None):
        if cache is not None:
            cache[cache_key] = val
        return val

    if release_tag is not None:
        tag = str(release_tag)
        if not tag or tag != tag.strip():
            return _store(None)
        m = _REL_TAG_RE.match(tag)
        if not m:
            return _store(None)
        rid = int(m.group(1))
        ext_committed = _read_external_commit_pointer()
        for pm_path in (DATA_DIR / ".release_promoting", _effective_latest_dir().parent / ".release_promoting"):
            try:
                pm_exists = pm_path.exists()
            except OSError:
                return _store(None)
            if pm_exists:
                pm_obj = _load_json(pm_path, None)
                if isinstance(pm_obj, dict) and pm_obj.get("run_id") == rid:
                    pm_dir = str(pm_obj.get("release_dir") or "").strip()
                    already_committed = (
                        ext_committed is not None
                        and ext_committed[0] == rid
                        and (not pm_dir or ext_committed[1] == pm_dir)
                    )
                    if not already_committed:
                        return _store(None)
        saw_matching_release_dir = False
        try:
            releases_root = (DATA_DIR / "releases").resolve()
            releases_is_dir = releases_root.is_dir()
            if releases_is_dir:
                prefix = f"run_{rid}_"
                exact = f"run_{rid}"
                candidates = [
                    p for p in sorted(releases_root.iterdir(), key=lambda x: x.name, reverse=True)
                    if p.is_dir() and (p.name == exact or p.name.startswith(prefix))
                ]
            else:
                candidates = []
        except OSError:
            return _store(None)

        for cand_raw in candidates:
            try:
                cand = cand_raw.resolve()
                if cand.parent != releases_root:
                    continue
                if not (cand / "snapshot.json").exists():
                    continue
                saw_matching_release_dir = True
                if (cand / ".uncommitted").exists() and not _is_committed_by_external_pointer(cand):
                    return _store(None)
            except OSError:
                return _store(None)
            ok_m, _, _, rel_obj = verify_release_manifest_with_obj(cand, check_hashes=False)
            if not ok_m or not isinstance(rel_obj, dict):
                return _store(None)
            snap = _read_verified_snapshot_once(cand, manifest_obj=rel_obj)
            if snap is None:
                return _store(None)
            ok_s, _ = db.validate_snapshot_structure(snap, expected_run_id=rid)
            if not ok_s:
                return _store(None)
            meta = snap["meta"]
            if _strict_pos_int(rel_obj.get("analyzed_count")) != meta["analyzed_count"]:
                return _store(None)
            if str(rel_obj.get("as_of_date") or "").strip() != meta["as_of_date"]:
                return _store(None)
            meta_tag = meta["release_tag"]
            short_ok = (not m.group(2)) and (meta_tag == f"run{rid}" or meta_tag.startswith(f"run{rid}_"))
            if meta_tag == tag or short_ok:
                return _store((cand, meta_tag, rel_obj))

        if saw_matching_release_dir:
            return _store(None)
        # Fallback ONLY when no matching releases/ directory exists (e.g., latest-only checkout without releases/)
        act_ctx = load_snapshot_strict_with_context()
        if act_ctx is not None:
            act_snap, act_dir, act_tag, act_man = act_ctx
            act_rid = act_snap["meta"]["run_id"]
            short_ok = (not m.group(2)) and (act_tag == f"run{rid}" or act_tag.startswith(f"run{rid}_"))
            if act_rid == rid and (act_tag == tag or short_ok):
                return _store((act_dir, act_tag, act_man))
        return _store(None)

    cur_ctx = load_snapshot_strict_with_context()
    if cur_ctx is None:
        return _store(None)
    _, cur_dir, cur_tag, cur_man = cur_ctx
    return _store((cur_dir, cur_tag, cur_man))


def _resolve_verified_release_context(release_tag: str | None = None) -> tuple[Path, str] | None:
    b = _resolve_verified_release_bundle(release_tag)
    return (b[0], b[1]) if b is not None else None


def resolve_verified_release_dir(release_tag: str | None = None) -> Path | None:
    b = _resolve_verified_release_bundle(release_tag)
    return b[0] if b is not None else None


def load_verified_release_briefing_strict(release_tag: str | None = None) -> dict[str, Any] | None:
    """Codex 6.3 R22 P0-01, P0-02 & P1-05: Single byte-once SHA-256 + JSON parse + canonical structure validation
    for release briefing.json (zero TOCTOU, rejects hot_topics=[null] with HTTP 503)."""
    b = _resolve_verified_release_bundle(release_tag)
    if b is None:
        return None
    rel_dir, _, rel_obj = b
    raw = _read_verified_release_json_once(rel_dir, "briefing.json", manifest_obj=rel_obj)
    if raw is None:
        return None
    ok_b, _ = db.validate_briefing_structure(raw)
    if not ok_b:
        return None
    if release_tag is None:
        cache = _get_req_cache()
        if cache is not None:
            cache["verified_release_briefing"] = raw
    return raw


def load_stocks_index_strict(release_tag: str | None = None) -> dict[str, Any] | None:
    b = _resolve_verified_release_bundle(release_tag)
    if b is None:
        return None
    rel_dir, exp_tag, rel_obj = b
    raw = _read_verified_release_json_once(rel_dir, "stocks_index.json", manifest_obj=rel_obj)
    if not isinstance(raw, dict):
        return None
    idx_tag = raw.get("release_tag")
    if not isinstance(idx_tag, str) or idx_tag != exp_tag:
        return None
    items = raw.get("items")
    if not isinstance(items, list) or type(raw.get("count")) is not int or raw["count"] != len(items):
        return None
    return raw


def load_featured_details_strict(release_tag: str | None = None) -> dict[str, Any] | None:
    b = _resolve_verified_release_bundle(release_tag)
    if b is None:
        return None
    rel_dir, exp_tag, rel_obj = b
    raw = _read_verified_release_json_once(rel_dir, "featured_details.json", manifest_obj=rel_obj)
    if not isinstance(raw, dict):
        return None
    for f_obj in raw.values():
        if not isinstance(f_obj, dict):
            return None
        f_tag = f_obj.get("release_tag")
        if not isinstance(f_tag, str) or f_tag != exp_tag:
            return None
    return raw


def load_detail_shard_strict(bucket: str, release_tag: str | None = None) -> dict[str, Any] | None:
    if not bucket or len(bucket) != 2 or not bucket.isdigit():
        return None
    b = _resolve_verified_release_bundle(release_tag)
    if b is None:
        return None
    rel_dir, exp_tag, rel_obj = b
    raw = _read_verified_release_json_once(rel_dir, f"{bucket}.json", is_shard=True, manifest_obj=rel_obj)
    if not isinstance(raw, dict):
        return None
    for d_obj in raw.values():
        if not isinstance(d_obj, dict):
            return None
        d_tag = d_obj.get("release_tag")
        if not isinstance(d_tag, str) or d_tag != exp_tag:
            return None
    return raw


def load_stocks_index(release_tag: str | None = None) -> dict[str, Any]:
    strict = load_stocks_index_strict(release_tag)
    if strict is not None:
        return strict
    return {"as_of_date": "-", "count": 0, "items": []}


def load_featured_details(release_tag: str | None = None) -> dict[str, Any]:
    strict = load_featured_details_strict(release_tag)
    if strict is not None:
        return strict
    return {}


def load_briefing(target_date: str | None = None) -> dict[str, Any] | None:
    """P0-6: 날짜별 만화·브리핑·교차검수를 단일 날짜 묶음으로 정합 조회.

    target_date가 명시되었는데 해당 날짜의 완성된 브리핑/만화 묶음이 없으면 None을 반환해 404 처리합니다.
    """
    raw_archive = comic_pipeline.list_comic_archive()
    archive = [a for a in raw_archive if a.get("sheet_image")]
    by_date = {a.get("date"): a for a in archive}

    verified_release_briefing: dict[str, Any] | None = None
    if target_date is None:
        cache = _get_req_cache()
        if cache is not None:
            vb = cache.get("verified_release_briefing")
            if isinstance(vb, dict):
                verified_release_briefing = vb

    briefing: dict[str, Any] | None = None
    if target_date:
        day_brief = COMICS_DIR / target_date / f"briefing_{target_date}.json"
        if not _safe_exists(day_brief) or target_date not in by_date:
            return None
        briefing = _load_json(day_brief, None)
        if not isinstance(briefing, dict) or str(briefing.get("date") or "").strip() != target_date:
            return None
    elif verified_release_briefing is not None:
        briefing = dict(verified_release_briefing)
    else:
        rel_dir = active_release_dir()
        briefing = _load_json(
            rel_dir / "briefing.json",
            {
                "date": "-",
                "generated_at": "-",
                "market_line": "",
                "hot_topics": [],
                "news": [],
                "youtube": [],
                "comic": None,
            },
        )

    # Bind matching comic manifest for the active briefing date (never mix dates!)
    selected_date = target_date or briefing.get("date")
    if not target_date and selected_date and selected_date != "-":
        cur_topics = briefing.get("hot_topics") or []
        cur_audited = bool(cur_topics) and all(bool(t.get("credibility")) for t in cur_topics)
        if not cur_audited:
            day_brief = COMICS_DIR / str(selected_date) / f"briefing_{selected_date}.json"
            if day_brief.exists():
                cand = _load_json(day_brief, None)
                cand_topics = (cand or {}).get("hot_topics") or []
                if (
                    isinstance(cand, dict)
                    and str(cand.get("date") or "").strip() == str(selected_date)
                    and cand_topics
                    and all(bool(t.get("credibility")) for t in cand_topics)
                ):
                    briefing["hot_topics"] = cand_topics
                    if cand.get("news"):
                        briefing["news"] = cand["news"]
                    if cand.get("youtube"):
                        briefing["youtube"] = cand["youtube"]
    if selected_date in by_date:
        briefing["comic"] = by_date[selected_date]
    elif not target_date and archive and not (briefing.get("comic") or {}).get("sheet_image"):
        fallback_date = archive[0].get("date")
        fb_brief = COMICS_DIR / str(fallback_date) / f"briefing_{fallback_date}.json"
        if fb_brief.exists():
            briefing = _load_json(fb_brief, briefing)
        briefing["comic"] = archive[0]

    briefing["archive"] = archive
    active_date = (briefing.get("comic") or {}).get("date") or briefing.get("date")
    briefing["date_consistent"] = bool(
        active_date and briefing.get("date") and active_date == briefing.get("date")
    )

    # Attach Codex cross-review JSON ONLY when ready_for_codex.json AND codex_review BOTH exist,
    # match active_date + revision, AND BOTH verify matching SHA-256/MD5 hashes against disk files!
    codex_review = None
    if active_date and active_date != "-":
        day_dir = COMICS_DIR / active_date
        cr_path = day_dir / f"codex_review_{active_date}.json"
        ready_path = day_dir / "ready_for_codex.json"
        sheet_p = day_dir / "sheet.jpg"
        brief_p = day_dir / f"briefing_{active_date}.json"
        if cr_path.exists() and ready_path.exists() and sheet_p.exists() and brief_p.exists():
            cand = _load_json(cr_path, None)
            ready = _load_json(ready_path, None)
            if isinstance(cand, dict) and isinstance(ready, dict):
                valid = True
                # 1) Verify ready_for_codex.json AND codex_review handshake: date, revision, AND both SHA-256 hashes!
                ready_date = str(ready.get("date") or "").strip()
                cand_date = str(cand.get("date") or "").strip()
                if ready_date != active_date or cand_date != active_date:
                    valid = False
                r_rev = ready.get("revision")
                c_rev = cand.get("reviewed_revision") if cand.get("reviewed_revision") is not None else cand.get("revision")
                try:
                    if r_rev is None or c_rev is None or int(r_rev) != int(c_rev):
                        valid = False
                except (TypeError, ValueError):
                    valid = False

                if valid:
                    s_sha, s_md5 = _file_hashes(sheet_p)
                    b_sha, b_md5 = _file_hashes(brief_p)

                    # Require ready_for_codex.json to prove BOTH current SHA-256 hashes (broken/stale handshake -> unreviewed!)
                    ready_s_sha = str(ready.get("comic_sha256") or "").strip().lower()
                    ready_b_sha = str(ready.get("briefing_sha256") or "").strip().lower()
                    ready_s_md5 = str(ready.get("comic_md5") or "").strip().lower()
                    ready_b_md5 = str(ready.get("briefing_md5") or "").strip().lower()
                    if not ready_s_sha or not ready_b_sha:
                        valid = False
                    elif ready_s_sha != s_sha or ready_b_sha != b_sha:
                        valid = False
                    if ready_s_md5 and ready_s_md5 != s_md5:
                        valid = False
                    if ready_b_md5 and ready_b_md5 != b_md5:
                        valid = False

                    # 2) Verify codex_review's own hashes against current disk files
                    nested_sha = cand.get("source_sha256") if isinstance(cand.get("source_sha256"), dict) else {}
                    nested_md5 = cand.get("source_md5") if isinstance(cand.get("source_md5"), dict) else {}

                    rec_s_sha = cand.get("comic_sha256") or nested_sha.get("comic")
                    rec_b_sha = cand.get("briefing_sha256") or nested_sha.get("briefing")
                    rec_s_md5 = cand.get("comic_md5") or nested_md5.get("comic")
                    rec_b_md5 = cand.get("briefing_md5") or nested_md5.get("briefing")

                    has_comic_hash = bool(rec_s_sha or rec_s_md5)
                    has_brief_hash = bool(rec_b_sha or rec_b_md5)
                    if not (has_comic_hash and has_brief_hash):
                        valid = False
                    if rec_s_sha and str(rec_s_sha).lower() != s_sha:
                        valid = False
                    if rec_b_sha and str(rec_b_sha).lower() != b_sha:
                        valid = False
                    if rec_s_md5 and str(rec_s_md5).lower() != s_md5:
                        valid = False
                    if rec_b_md5 and str(rec_b_md5).lower() != b_md5:
                        valid = False
                if valid:
                    codex_review = cand
    briefing["codex_review"] = codex_review
    # Attach 10-char content hash for browser/CDN cache-busting on comic image revisions (never leaks internal revision!)
    comic_obj = briefing.get("comic")
    if isinstance(comic_obj, dict) and comic_obj.get("sheet_image") and active_date and active_date != "-":
        sheet_disk = COMICS_DIR / active_date / Path(str(comic_obj["sheet_image"])).name
        if sheet_disk.exists():
            try:
                comic_obj["sheet_v"] = _file_hashes(sheet_disk)[0][:10]
            except Exception:
                pass
    news_youtube.sync_hot_topic_sources(briefing)
    return briefing


def load_detail_shard(bucket: str, release_tag: str | None = None) -> dict[str, Any]:
    strict = load_detail_shard_strict(bucket, release_tag)
    if strict is not None:
        return strict
    return {}


def sparkline_svg_points(values: list[float], width: int = 120, height: int = 34, pad: int = 3) -> str:
    """서버 계산 SVG polyline 좌표 (JS 없이도 홈 지수 차트 즉시 렌더)."""
    if not values or len(values) < 2:
        return ""
    lo = min(values)
    hi = max(values)
    span = (hi - lo) or 1.0
    step = (width - pad * 2) / (len(values) - 1)
    pts = []
    for i, v in enumerate(values):
        x = pad + i * step
        y = height - pad - ((v - lo) / span) * (height - pad * 2)
        pts.append(f"{x:.1f},{y:.1f}")
    return " ".join(pts)


def sector_heat_level(pct: float) -> str:
    """lottery.css의 9단계 OKLab 발산형 토큰 클래스 매핑 (주간 업종 변동폭 기준 세밀한 그라데이션)."""
    if pct >= 16.0:
        return "hm-p4"
    if pct >= 10.5:
        return "hm-p3"
    if pct >= 5.5:
        return "hm-p2"
    if pct >= 1.2:
        return "hm-p1"
    if pct <= -16.0:
        return "hm-n4"
    if pct <= -10.5:
        return "hm-n3"
    if pct <= -5.5:
        return "hm-n2"
    if pct <= -1.2:
        return "hm-n1"
    return "hm-0"


def fmt_int(val: Any) -> str:
    if val is None or val == "":
        return "—"
    try:
        return f"{int(round(float(val))):,}"
    except Exception:
        return str(val)


def fmt_pct(val: Any, sign: bool = False, decimals: int = 0) -> str:
    if val is None or val == "":
        return "—"
    try:
        num = float(val)
        if decimals == 0:
            r = int(round(num))
            if r == 0:
                return "0%"
            return f"{r:+}%" if sign else f"{r}%"
        return f"{num:+.{decimals}f}%" if sign else f"{num:.{decimals}f}%"
    except Exception:
        return "—"


def fmt_eok(val: Any) -> str:
    """억 원 단위 숫자를 '1조 2,340억' 또는 '5,420억' 형태로 읽기 쉽게 변환."""
    if val is None:
        return "—"
    try:
        v = int(round(float(val)))
    except Exception:
        return "—"
    sign = "+" if v > 0 else ("-" if v < 0 else "")
    av = abs(v)
    if av >= 10_000:
        jo = av // 10_000
        rem = av % 10_000
        return f"{sign}{jo:,}조 {rem:,}억" if rem else f"{sign}{jo:,}조"
    return f"{sign}{av:,}억"


def palette_items(snapshot: dict[str, Any], stocks_idx: dict[str, Any]) -> list[dict[str, str]]:
    """⌘K 빠른 검색 팔레트 항목 (페이지 + 섹터 + 상위 종목)."""
    items = [
        {"kind": "화면", "title": "모닝 브리핑 (홈)", "sub": "지수 · 수급 · 업종 히트맵 · 상위 종목 · 오늘의 국장", "href": "/"},
        {"kind": "화면", "title": "반등 신호 스크리너 (TOP 30 / 100 / 전종목)", "sub": "4,300+ 종목 재무·기술 조건 분석표", "href": "/screener"},
        {"kind": "화면", "title": "💬 오늘의 국장 · 핫이슈 · 유튜브", "sub": "오늘의 6컷 시황 만화와 팩트체크 핫이슈", "href": "/comic"},
        {"kind": "화면", "title": "초보자 가이드 · 분석 기준", "sub": "재무 4/4 · 기술 조건 5/5 · 주의사항", "href": "/guide"},
        {"kind": "화면", "title": "F&Q · 불편·질문·제안 게시판", "sub": "쓰다가 걸린 점·궁금한 것·기능 제안 남기기", "href": "/faq"},
    ]
    for sec in snapshot.get("sectors", [])[:15]:
        items.append({
            "kind": "업종",
            "title": sec["sector"],
            "sub": f"1주 {sec['avg_1w']:+.1f}% · 5/5 충족 {sec['confirmed_count']}종목",
            "href": f"/screener?sector={sec['sector']}",
        })
    return items


def recent_run_logs() -> list[dict[str, Any]]:
    if not DB_PATH.exists():
        return []
    try:
        return db.get_recent_runs(limit=8, db_path=DB_PATH)
    except Exception:
        return []


def schedule_summary() -> str:
    return f"매일 {SCHEDULE_HOUR:02d}:{SCHEDULE_MINUTE:02d} KST (Asia/Seoul)"


def safe_url(val: Any) -> str:
    """서버 렌더 외부 링크의 허용 스킴(http/https)만 통과."""
    s = str(val or "").strip()
    if re.match(r"^https?://", s, re.IGNORECASE):
        return s
    return "#"


FILTERS = {
    "fmt_int": fmt_int,
    "fmt_pct": fmt_pct,
    "fmt_eok": fmt_eok,
    "sparkline_pts": sparkline_svg_points,
    "heat_cls": sector_heat_level,
    "safe_url": safe_url,
}
