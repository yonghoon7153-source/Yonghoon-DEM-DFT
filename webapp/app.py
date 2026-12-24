"""app.py — 국장 반등 데스크 호스트 서버 (Flask + 매일 09:00 KST APScheduler + 정적 빌드 호환).

실행:
  python webapp/app.py                        # 기본 localhost 전용 http://127.0.0.1:5380
  HOST=0.0.0.0 PORT=5380 python webapp/app.py # LAN 테스트가 필요할 때만 명시 바인딩
"""
from __future__ import annotations

import hashlib
import hmac
import json
import logging
import re
import sqlite3
import sys
import threading
import time
from datetime import datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from flask import Flask, Response, abort, g, jsonify, render_template, request, send_from_directory

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from krx_desk.config import (  # noqa: E402
    ADMIN_TOKEN,
    COMICS_DIR,
    DB_PATH,
    ENABLE_SCHEDULER,
    HOST,
    PORT,
    SCHEDULE_HOUR,
    SCHEDULE_MINUTE,
    TIMEZONE,
)
import content as C  # noqa: E402
import us_content as UC  # noqa: E402
import re_content as RC  # noqa: E402
from us_desk.config import (  # noqa: E402
    COMICS_DIR as US_COMICS_DIR,
    DB_PATH as US_DB_PATH,
    SCHEDULE_HOUR as US_SCHEDULE_HOUR,
    SCHEDULE_MINUTE as US_SCHEDULE_MINUTE,
)
from re_desk.config import (  # noqa: E402
    COMICS_DIR as RE_COMICS_DIR,
    SCHEDULE_HOUR as RE_SCHEDULE_HOUR,
    SCHEDULE_MINUTE as RE_SCHEDULE_MINUTE,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("krx_desk.webapp")

app = Flask(__name__)
app.config["TEMPLATES_AUTO_RELOAD"] = True
app.config["SEND_FILE_MAX_AGE_DEFAULT"] = 0
app.jinja_env.trim_blocks = True
app.jinja_env.lstrip_blocks = True
app.jinja_env.filters.update(C.FILTERS)


def _fmt_price_filter(val: Any, currency: str = "KRW", with_unit: bool = False) -> str:
    if val is None:
        return "—"
    try:
        v = float(val)
    except (TypeError, ValueError):
        return "—"
    if str(currency or "KRW").upper() == "USD":
        if abs(v) < 1.0 and v != 0:
            return f"${v:,.4f}"
        return f"${v:,.2f}"
    s = f"{int(round(v)):,}"
    return f"{s}원" if with_unit else s


def _fmt_macro_val_filter(val: Any, unit: str = "pt", with_krw_suffix: bool = False) -> str:
    if val is None:
        return "—"
    try:
        v = float(val)
    except (TypeError, ValueError):
        return "—"
    u = str(unit or "pt")
    if u == "%":
        return f"{v:,.2f}%"
    if u == "억":
        return f"{v:,.2f}억"
    if u == "$":
        return f"${v:,.2f}"
    if u == "pt":
        return f"{v:,.2f}"
    return f"{v:,.1f}원" if with_krw_suffix else f"{v:,.1f}"


app.jinja_env.filters["fmt_price"] = _fmt_price_filter
app.jinja_env.filters["fmt_macro_val"] = _fmt_macro_val_filter

_job_lock = threading.Lock()
_job_state = {"running": False, "last_started": None, "last_finished": None, "last_error": None}
_us_job_lock = threading.Lock()
_us_job_state = {"running": False, "last_started": None, "last_finished": None, "last_error": None}
_re_job_lock = threading.Lock()
_re_job_state = {"running": False, "last_started": None, "last_finished": None, "last_error": None}
_re_live_rates_cache: dict = {"ts": 0.0, "data": None}
_re_live_rates_lock = threading.Lock()
_live_macro_cache: dict = {"ts": 0.0, "data": None}
_us_live_macro_cache: dict = {"ts": 0.0, "data": None}
_us_live_macro_lock = threading.Lock()
_scheduler = None
_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_FAQ_HIDDEN_RE = re.compile(r"[\x00-\x08\x0b-\x1f\x7f-\x9f\u200b-\u200f\u202a-\u202e\u2060-\u2064\u2066-\u2069\ufeff]")
_FAQ_KINDS = frozenset({"issue", "question", "idea"})
_FAQ_SCREENS = frozenset({"", "home", "screener", "comic", "guide"})
_FAQ_MAX_BODY = 600
_FAQ_MAX_NAME = 20


def _clean_faq_text(val, max_len: int, multiline: bool) -> str | None:
    t = val if isinstance(val, str) else ""
    t = t.replace("\r\n", "\n").replace("\r", "\n").replace("\t", " ")
    t = _FAQ_HIDDEN_RE.sub("", t)
    t = re.sub(r"\n{3,}", "\n\n", t) if multiline else t.replace("\n", " ")
    t = t.strip()
    return None if len(t) > max_len else t


def _is_same_origin_req() -> bool:
    origin = request.headers.get("Origin") or request.headers.get("Referer") or ""
    if not origin:
        return True
    parsed = urlparse(origin)
    host_parsed = urlparse(request.host_url)
    return parsed.netloc == host_parsed.netloc


def _is_faq_admin() -> bool:
    provided = request.headers.get("X-Admin-Key", "").strip()
    if ADMIN_TOKEN and provided and hmac.compare_digest(provided, ADMIN_TOKEN):
        return True
    remote = (request.remote_addr or "").strip()
    return remote in ("127.0.0.1", "::1", "localhost") and not ADMIN_TOKEN


def _run_background_refresh(fast: bool = False) -> bool:
    if not _job_lock.acquire(blocking=False):
        return False
    _job_state["running"] = True
    _job_state["last_started"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    _job_state["last_error"] = None

    def _worker():
        try:
            from krx_desk import run_daily  # Lazy import so static freeze needs Flask only
            run_daily.run_pipeline(fast=fast)
            _job_state["last_finished"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        except Exception as exc:
            logger.exception("백그라운드 갱신 오류: %s", exc)
            _job_state["last_error"] = str(exc)
        finally:
            _job_state["running"] = False
            _job_lock.release()

    t = threading.Thread(target=_worker, name="krx-daily-refresh", daemon=True)
    t.start()
    return True


def _run_us_background_refresh(fast: bool = False) -> bool:
    if not _us_job_lock.acquire(blocking=False):
        return False
    _us_job_state["running"] = True
    _us_job_state["last_started"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    _us_job_state["last_error"] = None

    def _worker():
        try:
            from us_desk import run_daily as us_run_daily  # Lazy import
            us_run_daily.run_pipeline(fast=fast)
            _us_job_state["last_finished"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        except Exception as exc:
            logger.exception("미장 백그라운드 갱신 오류: %s", exc)
            _us_job_state["last_error"] = str(exc)
        finally:
            _us_job_state["running"] = False
            _us_job_lock.release()

    t = threading.Thread(target=_worker, name="us-daily-refresh", daemon=True)
    t.start()
    return True


def _run_re_background_refresh(fast: bool = False) -> bool:
    if not _re_job_lock.acquire(blocking=False):
        return False
    _re_job_state["running"] = True
    _re_job_state["last_started"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    _re_job_state["last_error"] = None

    def _worker():
        try:
            from re_desk import run_daily as re_run_daily  # Lazy import
            re_run_daily.run_pipeline(fast=fast)
            _re_job_state["last_finished"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        except Exception as exc:
            logger.exception("부동산 백그라운드 갱신 오류: %s", exc)
            _re_job_state["last_error"] = str(exc)
        finally:
            _re_job_state["running"] = False
            _re_job_lock.release()

    t = threading.Thread(target=_worker, name="re-daily-refresh", daemon=True)
    t.start()
    return True


def _start_scheduler() -> None:
    global _scheduler
    if not ENABLE_SCHEDULER or _scheduler is not None:
        return
    try:
        from apscheduler.schedulers.background import BackgroundScheduler
        from apscheduler.triggers.cron import CronTrigger

        sched = BackgroundScheduler(timezone=TIMEZONE)
        sched.add_job(
            lambda: _run_background_refresh(fast=False),
            trigger=CronTrigger(hour=SCHEDULE_HOUR, minute=SCHEDULE_MINUTE, timezone=TIMEZONE),
            id="daily_krx_0900",
            replace_existing=True,
            max_instances=1,
            coalesce=True,
            misfire_grace_time=300,
        )
        sched.add_job(
            lambda: _run_us_background_refresh(fast=False),
            trigger=CronTrigger(hour=US_SCHEDULE_HOUR, minute=US_SCHEDULE_MINUTE, timezone=TIMEZONE),
            id="daily_us_0730",
            replace_existing=True,
            max_instances=1,
            coalesce=True,
            misfire_grace_time=300,
        )
        sched.add_job(
            lambda: _run_re_background_refresh(fast=False),
            trigger=CronTrigger(hour=RE_SCHEDULE_HOUR, minute=RE_SCHEDULE_MINUTE, timezone=TIMEZONE),
            id="daily_re_1010",
            replace_existing=True,
            max_instances=1,
            coalesce=True,
            misfire_grace_time=300,
        )
        sched.start()
        _scheduler = sched
        logger.info(
            "예약 스케줄러 활성화: 국장 %02d:%02d · 미장 %02d:%02d · 부동산 %02d:%02d (%s)",
            SCHEDULE_HOUR, SCHEDULE_MINUTE, US_SCHEDULE_HOUR, US_SCHEDULE_MINUTE,
            RE_SCHEDULE_HOUR, RE_SCHEDULE_MINUTE, TIMEZONE,
        )
    except Exception as exc:
        logger.warning("APScheduler 시작 실패: %s", exc)


@app.after_request
def _sec_headers(resp):
    resp.headers.setdefault("X-Content-Type-Options", "nosniff")
    resp.headers.setdefault("Referrer-Policy", "same-origin")
    resp.headers.setdefault("X-Frame-Options", "DENY")
    resp.headers.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=(), payment=(), usb=()")
    resp.headers.setdefault(
        "Content-Security-Policy",
        "default-src 'self'; img-src 'self' data: https://i.ytimg.com; "
        "style-src 'self' 'unsafe-inline'; script-src 'self'; "
        "connect-src 'self'; object-src 'none'; form-action 'self'; "
        "base-uri 'none'; frame-ancestors 'none'",
    )
    return resp


def _asset_version() -> str:
    try:
        paths = []
        for sub in ("css", "js"):
            d = Path(app.static_folder) / sub
            if d.is_dir():
                paths.extend(d.glob("*"))
        return str(int(max(p.stat().st_mtime for p in paths)))
    except Exception:
        return "1"


def _sanitize_public_briefing(b: dict | None) -> dict | None:
    """허용목록(allowlist) 필드만 노출해 내부 검수/생성기/리비전 메타를 정적 배포와 동적 Flask API 모두에서 완전 차단."""
    if b is None:
        return None
    raw_comic = b.get("comic")
    safe_comic = None
    if isinstance(raw_comic, dict):
        safe_comic = {
            k: raw_comic[k]
            for k in ("date", "title", "subtitle", "topic", "panel_count", "sheet_image", "sheet_v")
            if k in raw_comic
        }
    safe_archive = []
    for ar in b.get("archive") or []:
        if isinstance(ar, dict) and ar.get("date") and ar.get("sheet_image"):
            safe_archive.append({
                "date": ar.get("date"),
                "title": ar.get("title", ""),
                "sheet_image": ar.get("sheet_image"),
            })
    return {
        "date": b.get("date", "-"),
        "generated_at": b.get("generated_at", ""),
        "market_line": b.get("market_line", ""),
        "market_flow": b.get("market_flow"),
        "hot_topics": b.get("hot_topics") or [],
        "news": b.get("news") or [],
        "youtube": b.get("youtube") or [],
        "comic": safe_comic,
        "archive": safe_archive,
        "date_consistent": bool(b.get("date_consistent", False)),
    }


def _is_authorized_refresh() -> bool:
    """P0-8: /api/refresh 접근 통제 (ADMIN_TOKEN 일치, 또는 로컬 루프백 + 전체 Origin(scheme+netloc) 일치)."""
    provided = request.headers.get("X-Admin-Token", "").strip()
    if ADMIN_TOKEN and provided and hmac.compare_digest(provided, ADMIN_TOKEN):
        return True
    remote = (request.remote_addr or "").strip()
    if remote not in ("127.0.0.1", "::1", "localhost"):
        return False
    origin = (request.headers.get("Origin") or request.headers.get("Referer") or "").strip()
    if not origin:
        return False
    parsed = urlparse(origin)
    host_parsed = urlparse(request.host_url)
    return (parsed.scheme, parsed.netloc) == (host_parsed.scheme, host_parsed.netloc)


PUBLIC_BASE_URL = "https://todaykospi.bmlwork.kr"


def _og_image_version() -> str:
    try:
        og_path = Path(app.static_folder) / "og-card.png"
        if og_path.is_file():
            return hashlib.sha256(og_path.read_bytes()).hexdigest()[:10]
    except Exception:
        pass
    return _asset_version()


@app.context_processor
def _inject():
    req_path = request.path or "/"
    is_us = req_path == "/us" or req_path.startswith("/us/")
    is_re = req_path == "/re" or req_path.startswith("/re/")
    snap = getattr(g, "_page_snapshot", None)
    if snap is None:
        if is_re:
            snap = RC.load_snapshot()
        elif is_us:
            snap = UC.load_snapshot()
        else:
            snap = C.load_snapshot()
    next_run = None
    if _scheduler is not None:
        job_id = "daily_re_1010" if is_re else ("daily_us_0730" if is_us else "daily_krx_0900")
        job = _scheduler.get_job(job_id)
        if job and job.next_run_time:
            next_run = job.next_run_time.strftime("%Y-%m-%d %H:%M KST")
    meta = snap.get("meta") if isinstance(snap.get("meta"), dict) else {}
    macro_obj = snap.get("macro") if isinstance(snap.get("macro"), dict) else {}
    og_v = _og_image_version()
    og_url = f"{PUBLIC_BASE_URL}{req_path if req_path.startswith('/') else '/' + req_path}"

    # Preserve sub-section when toggling across 국장 / 미장 / 부동산 desks (normalize trailing slash!)
    norm_path = req_path.rstrip("/") or "/"
    if is_re:
        sub = norm_path[3:] or "/"
    elif is_us:
        sub = norm_path[3:] or "/"
    else:
        sub = norm_path
    if sub.startswith("/comic/"):
        kr_switch_url, us_switch_url, re_switch_url = "/comic", "/us/comic", "/re/comic"
    elif sub in ("/screener", "/comic", "/guide"):
        kr_switch_url, us_switch_url, re_switch_url = sub, f"/us{sub}", f"/re{sub}"
    else:
        kr_switch_url, us_switch_url, re_switch_url = "/", "/us/", "/re/"

    if is_re:
        market_desk = "re"
        api_prefix = "/api/re"
        desk_currency = "KRW"
        desk_brand_title = "수도권 부동산 데스크"
        desk_og_alt = "수도권 부동산 데스크 — 서울 25구·경기 42시구 인터랙티브 지도, 동·아파트 단지, 주담대 DSR 시뮬레이터 및 6컷 웹툰"
        nav_items = RC.RE_NAV_ITEMS
        macro_indices = snap.get("macro_indices") or []
        schedule_text = RC.schedule_summary()
        default_desc = "서울 25구·경기 42시구 지도, 한강·지하철·동별 주요 단지, 스트레스 DSR 3단계 대출 시뮬레이터 한눈에"
    elif is_us:
        market_desk = "us"
        api_prefix = "/api/us"
        desk_currency = "USD"
        desk_brand_title = "미장 반등 데스크"
        desk_og_alt = "미장 반등 데스크 — S&P500·나스닥 지수, CNN 공포·탐욕, 업종 히트맵 및 6컷 미국증시 시황 웹툰"
        nav_items = UC.US_NAV_ITEMS
        macro_indices = macro_obj.get("indices", [])
        schedule_text = UC.schedule_summary()
        default_desc = "매일 아침 미장 마감 후, S&P500·나스닥 반등 신호·6컷 웹툰 한눈에"
    else:
        market_desk = "kr"
        api_prefix = "/api"
        desk_currency = "KRW"
        desk_brand_title = "국장 반등 데스크"
        desk_og_alt = "국장 반등 데스크 — 코스피·코스닥 지수, 업종 히트맵, AI 핫이슈 및 6컷 시황 웹툰 모닝 브리핑"
        nav_items = C.NAV_ITEMS
        macro_indices = macro_obj.get("indices", [])
        schedule_text = C.schedule_summary()
        default_desc = "매일 아침 9시, 반등 신호·업종 히트맵, 6컷 웹툰 한눈에"

    return {
        "asset_version": _asset_version(),
        "market_desk": market_desk,
        "api_prefix": api_prefix,
        "desk_currency": desk_currency,
        "desk_brand_title": desk_brand_title,
        "desk_og_alt": desk_og_alt,
        "kr_switch_url": kr_switch_url,
        "us_switch_url": us_switch_url,
        "re_switch_url": re_switch_url,
        "nav": nav_items,
        "macro_indices": macro_indices,
        "meta": meta,
        "schedule_text": schedule_text,
        "next_run": next_run,
        "is_static_build": bool(app.config.get("STATIC_FREEZE", False)),
        "og_url": og_url,
        "og_image_url": f"{PUBLIC_BASE_URL}/static/og-card.png?v={og_v}",
        "og_default_description": default_desc,
    }


def _unavailable_html_503() -> Response:
    resp = Response(
        "<!doctype html><html lang=\"ko\"><head><meta charset=\"utf-8\">"
        "<title>데이터 일시 점검 — 국장 반등 데스크</title></head>"
        "<body style=\"font-family:sans-serif;padding:48px 24px;text-align:center;\">"
        "<h1>최신 시세 데이터를 점검 중입니다</h1>"
        "<p>일시적인 세대 정합성 점검 중입니다. 잠시 후 새로고침해 주세요.</p>"
        "</body></html>",
        status=503,
        mimetype="text/html",
    )
    resp.headers["Cache-Control"] = "no-store"
    return resp


def _unavailable_json_503(err_code: str = "release-unavailable"):
    resp = jsonify({"error": err_code})
    resp.status_code = 503
    resp.headers["Cache-Control"] = "no-store"
    return resp


def _load_page_snapshot_or_503(*, verify_briefing: bool = False):
    """Codex 6.3 R11/R12/R22 P0-1, P0-2 & P1-05: Request-cached single-read strict validation for SSR HTML routes.
    Reuses the exact verified snapshot in _inject() (ZERO duplicate snapshot reads, ZERO 200-with-0-stocks fallback!)."""
    ctx = C.load_snapshot_strict_with_context()
    if ctx is not None:
        snap = ctx[0]
        if verify_briefing:
            vb = C.load_verified_release_briefing_strict()
            if vb is None:
                return None, _unavailable_html_503()
            g._verified_release_briefing = vb
        g._page_snapshot = snap
        return snap, None
    if C.has_release_artifacts():
        return None, _unavailable_html_503()
    empty = C._empty_snapshot()
    g._page_snapshot = empty
    return empty, None


@app.route("/")
def home():
    snap, err_resp = _load_page_snapshot_or_503(verify_briefing=True)
    if err_resp is not None:
        return err_resp
    briefing = _sanitize_public_briefing(C.load_briefing())
    return render_template(
        "home.html",
        active="home",
        title="모닝 브리핑",
        og_title="국장 반등 데스크 — 모닝 브리핑",
        og_description="매일 아침 9시, 반등 신호·업종 히트맵, 6컷 웹툰 한눈에",
        S=snap,
        B=briefing,
    )


@app.route("/screener")
def screener():
    snap, err_resp = _load_page_snapshot_or_503()
    if err_resp is not None:
        return err_resp
    sec_by_mkt = (snap.get("meta") or {}).get("sectors_by_market") or {}
    sectors = sec_by_mkt.get("ALL") or [s["sector"] for s in snap.get("sectors", [])]
    return render_template(
        "screener.html",
        active="screener",
        title="반등 신호 스크리너",
        og_title="국장 반등 데스크 — 반등 스크리너",
        og_description="코스피·코스닥·ETF 전종목 반등 신호, 재무·기술 한눈에",
        S=snap,
        sectors=sectors,
    )


def _render_comic_for_date(req_date: str | None):
    snap, err_resp = _load_page_snapshot_or_503(verify_briefing=(req_date is None))
    if err_resp is not None:
        return err_resp
    if req_date and not _DATE_RE.match(req_date):
        abort(400)
    raw_briefing = C.load_briefing(target_date=req_date)
    if raw_briefing is None:
        abort(404)
    briefing = _sanitize_public_briefing(raw_briefing)
    selected_comic = briefing.get("comic")
    active_date = briefing.get("date")
    api_url = (
        f"/api/briefing/{active_date}.json"
        if (active_date and _DATE_RE.match(str(active_date)))
        else "/api/briefing.json"
    )
    comic_og_title = "국장 반등 데스크 — 6컷 시황 웹툰"
    comic_og_desc = "오늘 증시 주요 뉴스·유튜브 팩트체크, 6컷 웹툰 1분 요약"
    return render_template(
        "comic.html",
        active="comic",
        title="오늘의 국장 · 핫이슈 · 유튜브",
        og_title=comic_og_title,
        og_description=comic_og_desc,
        S=snap,
        B=briefing,
        comic=selected_comic,
        briefing_api_url=api_url,
    )


@app.route("/comic")
def comic():
    req_date = request.args.get("date", "").strip() or None
    return _render_comic_for_date(req_date)


@app.route("/comic/<date_str>/")
def comic_by_date(date_str: str):
    return _render_comic_for_date(date_str.strip())


@app.route("/guide")
def guide():
    snap, err_resp = _load_page_snapshot_or_503()
    if err_resp is not None:
        return err_resp
    runs = [] if app.config.get("STATIC_FREEZE") else C.recent_run_logs()
    return render_template(
        "guide.html",
        active="guide",
        title="초보자 가이드 · 분석 기준",
        S=snap,
        glossary=C.BEGINNER_GLOSSARY,
        term_dict=C.KR_TERM_DICTIONARY,
        term_dict_cats=C.KR_TERM_DICT_CATEGORIES,
        term_quick_kws=C.KR_TERM_QUICK_KWS,
        runs=runs,
        job_state=_job_state,
    )


@app.route("/faq")
def faq():
    snap, err_resp = _load_page_snapshot_or_503()
    if err_resp is not None:
        return err_resp
    return render_template(
        "faq.html",
        active="faq",
        title="F&Q · 의견·질문·제안",
        S=snap,
    )


@app.route("/api/faq", methods=["GET", "POST", "PATCH", "DELETE"])
def api_faq():
    """로컬 호스트 서버용 F&Q API (Cloudflare Pages Function functions/api/faq.js와 동일 계약)."""
    from krx_desk import db as _db  # Standard-lib sqlite3 only

    if app.config.get("STATIC_FREEZE"):
        return jsonify({"enabled": False, "items": []})

    if request.method == "GET":
        single_id = (request.args.get("id") or "").strip()
        if single_id:
            try:
                nid_int = int(single_id)
            except ValueError:
                return jsonify({"error": "bad-request"}), 400
            if nid_int <= 0:
                return jsonify({"error": "bad-request"}), 400
            hit = _db.get_faq_note(nid_int, db_path=DB_PATH)
            if not hit:
                return jsonify({"error": "not-found"}), 404
            resp = jsonify({
                "enabled": True,
                "admin": _is_faq_admin(),
                "admin_configured": True,
                "note": hit,
            })
            resp.headers["Cache-Control"] = "no-store"
            return resp
        if request.args.get("meta") == "1":
            meta = _db.get_faq_meta(db_path=DB_PATH)
            resp = jsonify({"enabled": True, **meta})
        else:
            status_param = (request.args.get("status") or "all").strip().lower()
            try:
                limit = max(1, min(100, int(request.args.get("limit") or 50)))
            except ValueError:
                limit = 50
            try:
                cursor = max(0, int(request.args.get("cursor") or 0))
            except ValueError:
                cursor = 0
            page = _db.query_faq_page(status=status_param, limit=limit, cursor=cursor, db_path=DB_PATH)
            resp = jsonify({
                "enabled": True,
                "admin": _is_faq_admin(),
                "admin_configured": True,
                **page,
            })
        resp.headers["Cache-Control"] = "no-store"
        return resp

    if not _is_same_origin_req():
        return jsonify({"error": "forbidden"}), 403

    if request.method == "POST":
        if (request.content_length or 0) > 8192:
            return jsonify({"error": "too-long"}), 413
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "bad-request"}), 400
        # Honeypot trap
        if isinstance(payload.get("website"), str) and payload["website"].strip():
            return jsonify({"ok": True}), 201
        body = _clean_faq_text(payload.get("body"), _FAQ_MAX_BODY, True)
        author = _clean_faq_text(payload.get("name"), _FAQ_MAX_NAME, False)
        if body is None or author is None:
            return jsonify({"error": "too-long"}), 400
        if not body:
            return jsonify({"error": "empty"}), 400

        raw_req_id = str(payload.get("request_id") or request.headers.get("X-Request-Id") or "").strip()
        req_id = raw_req_id if re.match(r"^[0-9a-zA-Z_-]{6,64}$", raw_req_id) else ""
        caller_id = (request.remote_addr or "local").strip()

        admin_mode = _is_faq_admin()
        final_author = author or ("운영자" if admin_mode else "")
        if payload.get("action") == "reply":
            try:
                note_id = int(payload.get("note_id") or 0)
            except (TypeError, ValueError):
                return jsonify({"error": "bad-request"}), 400
            rep_req_key = f"{caller_id}:reply:{note_id}:{req_id}" if req_id else None
            rep, is_dup = _db.add_faq_reply(
                note_id,
                final_author,
                body,
                is_admin=admin_mode,
                db_path=DB_PATH,
                request_key=rep_req_key,
                return_duplicate=True,
            )
            if not rep:
                return jsonify({"error": "not-found"}), 404
            out_body = {"ok": True, "reply": rep}
            if is_dup:
                out_body["idempotent"] = True
            resp = jsonify(out_body)
            resp.headers["Cache-Control"] = "no-store"
            return resp, (200 if is_dup else 201)

        kind = payload.get("kind") if payload.get("kind") in _FAQ_KINDS else "question"
        screen = payload.get("screen") if payload.get("screen") in _FAQ_SCREENS else ""
        note_req_key = f"{caller_id}:note:{req_id}" if req_id else None
        note, is_dup = _db.create_faq_note(
            kind,
            screen,
            final_author,
            body,
            is_admin=admin_mode,
            db_path=DB_PATH,
            request_key=note_req_key,
            return_duplicate=True,
        )
        out_body = {"ok": True, "note": note}
        if is_dup:
            out_body["idempotent"] = True
        resp = jsonify(out_body)
        resp.headers["Cache-Control"] = "no-store"
        return resp, (200 if is_dup else 201)

    if not _is_faq_admin():
        return jsonify({"error": "forbidden"}), 403

    if request.method == "PATCH":
        payload = request.get_json(silent=True) or {}
        try:
            note_id = int(payload.get("id") or 0)
        except (TypeError, ValueError):
            return jsonify({"error": "bad-request"}), 400
        if note_id <= 0 or not isinstance(payload.get("resolved"), bool):
            return jsonify({"error": "bad-request"}), 400
        updated = _db.set_faq_resolved(note_id, bool(payload["resolved"]), db_path=DB_PATH)
        if not updated:
            return jsonify({"error": "not-found"}), 404
        resp = jsonify({"ok": True, "note": updated})
        resp.headers["Cache-Control"] = "no-store"
        return resp

    if request.method == "DELETE":
        try:
            note_id = int(request.args.get("id") or 0)
            reply_id = int(request.args.get("reply_id") or 0)
        except ValueError:
            return jsonify({"error": "bad-request"}), 400
        if note_id <= 0:
            return jsonify({"error": "bad-request"}), 400
        ok = _db.delete_faq_item(note_id, reply_id=reply_id or None, db_path=DB_PATH)
        if not ok:
            return jsonify({"error": "not-found"}), 404
        resp = jsonify({"ok": True})
        resp.headers["Cache-Control"] = "no-store"
        return resp


# ── JSON APIs (both live server & static freeze.py compatible) ──────────────
@app.route("/api/snapshot.json")
def api_snapshot():
    snap = C.load_snapshot_strict()
    if snap is None:
        resp = jsonify({"error": "snapshot-unavailable"})
        resp.status_code = 503
        resp.headers["Cache-Control"] = "no-store"
        return resp
    return jsonify(snap)


@app.route("/api/stocks.json")
def api_stocks():
    rel_tag = request.args.get("r")
    data = C.load_stocks_index_strict(release_tag=rel_tag)
    if data is None:
        if C.has_release_artifacts() or rel_tag is not None:
            return _unavailable_json_503("stocks-unavailable")
        return jsonify({"as_of_date": "-", "count": 0, "items": []})
    return jsonify(data)


@app.route("/api/featured_details.json")
def api_featured_details():
    rel_tag = request.args.get("r")
    data = C.load_featured_details_strict(release_tag=rel_tag)
    if data is None:
        if C.has_release_artifacts() or rel_tag is not None:
            return _unavailable_json_503("featured-unavailable")
        return jsonify({})
    return jsonify(data)


@app.route("/api/details/<bucket>.json")
def api_detail_shard(bucket: str):
    if not re.match(r"^\d{2}$", bucket):
        abort(404)
    rel_tag = request.args.get("r")
    data = C.load_detail_shard_strict(bucket, release_tag=rel_tag)
    if data is None:
        if C.has_release_artifacts() or rel_tag is not None:
            return _unavailable_json_503("shard-unavailable")
        return jsonify({})
    return jsonify(data)


@app.route("/api/briefing.json")
def api_briefing():
    if C.has_release_artifacts():
        if C.load_verified_release_briefing_strict() is None:
            return _unavailable_json_503("briefing-unavailable")
    return jsonify(_sanitize_public_briefing(C.load_briefing()))


@app.route("/api/briefing/<date_str>.json")
def api_briefing_by_date(date_str: str):
    if not _DATE_RE.match(date_str):
        abort(404)
    raw = C.load_briefing(target_date=date_str)
    if raw is None:
        abort(404)
    return jsonify(_sanitize_public_briefing(raw))


@app.route("/api/release.json")
def api_release():
    ctx = C.load_snapshot_strict_with_context()
    if ctx is not None:
        rel = ctx[3]
        return jsonify({
            "run_id": rel.get("run_id"),
            "as_of_date": rel.get("as_of_date", ""),
            "promoted_at": rel.get("promoted_at", ""),
            "analyzed_count": rel.get("analyzed_count", 0),
            "shard_count": rel.get("shard_count", 64),
        })
    if C.has_release_artifacts():
        return _unavailable_json_503("release-unavailable")
    return jsonify(C.load_release_meta())


@app.route("/api/palette.json")
def api_palette():
    if C.has_release_artifacts():
        snap = C.load_snapshot_strict()
        idx = C.load_stocks_index_strict()
        if snap is None or idx is None:
            return _unavailable_json_503("palette-unavailable")
        return jsonify({"items": C.palette_items(snap, idx)})
    return jsonify({"items": C.palette_items(C.load_snapshot(), C.load_stocks_index())})


_live_macro_lock = threading.Lock()


@app.route("/api/live-macro")
def api_live_macro():
    """1분(60초 TTL) 실시간 지수·환율·수급 API (단일 비행 락으로 캐시 만료 시 중복 외부 호출 방지)."""
    if app.config.get("STATIC_FREEZE"):
        return jsonify({"updated_at": "", "cache_ttl_sec": 60, "indices": [], "breadth": {}})
    now = time.time()
    if _live_macro_cache["data"] is not None and (now - _live_macro_cache["ts"]) < 60.0:
        return jsonify(_live_macro_cache["data"])
    with _live_macro_lock:
        now = time.time()
        if _live_macro_cache["data"] is not None and (now - _live_macro_cache["ts"]) < 60.0:
            return jsonify(_live_macro_cache["data"])
        from krx_desk import collector  # Lazy import
        if not _EXTERNAL_FETCH_SEM.acquire(timeout=6.0):
            if _live_macro_cache["data"] is not None:
                return jsonify(_live_macro_cache["data"])
            return jsonify({"updated_at": "", "cache_ttl_sec": 60, "indices": [], "breadth": {}, "throttled": True}), 429
        try:
            data = collector.fetch_macro_and_breadth()
        finally:
            _EXTERNAL_FETCH_SEM.release()
        data["cache_ttl_sec"] = 60
        _live_macro_cache["ts"] = time.time()
        _live_macro_cache["data"] = data
        return jsonify(data)


_enrich_locks_guard = threading.Lock()
_enrich_locks: dict[str, threading.Lock] = {}
_enrich_neg_cache: dict[tuple[str, str], float] = {}
# Codex 6.3 P1-11: Global concurrency semaphore & per-minute sliding-window rate limiter for outbound fetches
_EXTERNAL_FETCH_SEM = threading.BoundedSemaphore(4)
_rate_limit_lock = threading.Lock()
_rate_limit_hits: dict[str, list[float]] = {}


def _allow_external_fetch(bucket: str, max_per_min: int = 30) -> bool:
    now = time.time()
    cutoff = now - 60.0
    with _rate_limit_lock:
        hits = [t for t in _rate_limit_hits.get(bucket, []) if t > cutoff]
        if len(hits) >= max_per_min:
            _rate_limit_hits[bucket] = hits
            return False
        hits.append(now)
        _rate_limit_hits[bucket] = hits
        return True


def _resolve_known_symbol_name(code: str) -> str | None:
    """종목 코드가 실제 수집 유니버스(대표·샤드·인덱스·DB)에 존재하는지 검증하고 종목명 반환."""
    featured = C.load_featured_details()
    if code in featured:
        return str(featured[code].get("name") or "")
    acc = sum((i + 1) * ord(ch) for i, ch in enumerate(code)) % 64
    shard = C.load_detail_shard(f"{acc:02d}")
    if code in shard:
        return str(shard[code].get("name") or "")
    idx_payload = C.load_stocks_index()
    idx_items = idx_payload.get("items", []) if isinstance(idx_payload, dict) else (idx_payload or [])
    for it in idx_items:
        if isinstance(it, dict) and it.get("code") == code:
            return str(it.get("name") or "")
    if DB_PATH.exists():
        try:
            with sqlite3.connect(DB_PATH, timeout=5.0) as conn:
                row = conn.execute("SELECT name FROM symbols WHERE code = ?", (code,)).fetchone()
                if row:
                    return str(row[0] or "")
        except Exception:
            pass
    return None


def _get_enrich_lock(code: str) -> threading.Lock:
    with _enrich_locks_guard:
        lk = _enrich_locks.get(code)
        if lk is None:
            lk = threading.Lock()
            _enrich_locks[code] = lk
        return lk


def _apply_fin_and_prof_to_detail(detail: dict[str, Any], fin_row: dict[str, Any] | None, prof_row: dict[str, Any] | None) -> dict[str, Any]:
    """SQLite 최신 재무/프로필 행을 상세 응답에 반영하며 점수·체크·기간·상태를 일관되게 재계산."""
    from krx_desk import analyzer  # Lazy import

    out = dict(detail)
    if fin_row:
        has_fin_data = any(
            fin_row.get(k) is not None
            for k in ("op_income", "net_income", "revenue_yoy", "roe", "debt_ratio", "per", "pbr")
        )
        fin_for_score = fin_row if has_fin_data else None
        fin_score, fin_checks = analyzer.score_financials(fin_for_score, is_etf=False)
        fin_period = str(fin_row.get("fin_period") or "").strip() if has_fin_data else ""
        fin_basis = (str(fin_row.get("fin_basis") or "확정").strip() if fin_period else "기간 미확인") if has_fin_data else ""
        op_declined = bool(
            fin_row.get("op_income") is not None
            and fin_row.get("op_income_prev") is not None
            and fin_row["op_income"] < fin_row["op_income_prev"]
        )
        rev_up_op_down = bool(
            op_declined and fin_row.get("revenue_yoy") is not None and fin_row["revenue_yoy"] > 0
        )
        out["fin_score"] = fin_score
        out["fin_status"] = "collected" if has_fin_data else "uncollected"
        out["fin_period"] = fin_period
        out["fin_basis"] = fin_basis
        out["op_profit_declined"] = op_declined
        out["rev_up_op_down"] = rev_up_op_down
        out["fin_checks"] = fin_checks
        out["fin_metrics"] = {
            "per": (fin_row.get("per") if fin_row.get("per") and fin_row.get("per") > 0 else None),
            "pbr": (fin_row.get("pbr") if fin_row.get("pbr") and fin_row.get("pbr") > 0 else None),
            "roe": fin_row.get("roe"),
            "debt_ratio": fin_row.get("debt_ratio"),
            "revenue_yoy": fin_row.get("revenue_yoy"),
            "op_income": fin_row.get("op_income"),
            "op_income_prev": fin_row.get("op_income_prev"),
            "net_income": fin_row.get("net_income"),
            "div_yield": fin_row.get("div_yield"),
            "fin_period": fin_period,
            "fin_basis": fin_basis,
        }
        parsed_stmt = analyzer._parse_statement_row(fin_row)
        if parsed_stmt:
            out["fin_statement"] = parsed_stmt
    if prof_row:
        parsed_prof = analyzer._parse_profile_row(prof_row)
        if parsed_prof:
            merged_prof = dict(out.get("profile") or {})
            for k, v in parsed_prof.items():
                if v:
                    merged_prof[k] = v
            out["profile"] = merged_prof
            out["products"] = analyzer._short_products(merged_prof) or out.get("products", "")
    return out


def _maybe_enrich_stock_detail_live(code: str, detail: dict[str, Any]) -> dict[str, Any]:
    """로컬 호스트 서버 전용: DB 캐시를 우선 반영하고, 미수집 시 종목별 락으로 중복 없이 즉석 보강."""
    if app.config.get("STATIC_FREEZE") or detail.get("is_etf") or detail.get("is_etn") or not DB_PATH.exists():
        return detail
    prof = detail.get("profile") or {}
    need_stmt = not detail.get("fin_statement")
    need_ov = not prof.get("overview")
    if not need_stmt and not need_ov:
        return detail
    try:
        import time as _t
        from krx_desk import collector, db  # Lazy import

        lk = _get_enrich_lock(code)
        with lk:
            with db.get_conn(DB_PATH) as conn:
                fin_r = conn.execute("SELECT * FROM financials WHERE code = ?", (code,)).fetchone()
                try:
                    prof_r = conn.execute("SELECT * FROM company_profiles WHERE code = ?", (code,)).fetchone()
                except Exception:
                    prof_r = None
            fin_dict = dict(fin_r) if fin_r else None
            prof_dict = dict(prof_r) if prof_r else None

            out = _apply_fin_and_prof_to_detail(detail, fin_dict, prof_dict)
            now_t = _t.time()
            still_need_stmt = not out.get("fin_statement")
            still_need_ov = not (out.get("profile") or {}).get("overview")
            updated_fin = False
            updated_prof = False

            if still_need_stmt and (now_t - _enrich_neg_cache.get((code, "fin"), 0.0)) > 600.0:
                if _allow_external_fetch("enrich_fin", max_per_min=30) and _EXTERNAL_FETCH_SEM.acquire(timeout=4.0):
                    try:
                        fin_res = collector.fetch_stock_financials_naver(code)
                    finally:
                        _EXTERNAL_FETCH_SEM.release()
                    if fin_res:
                        db.upsert_financials([fin_res], db_path=DB_PATH)
                        updated_fin = True
                    if not (fin_res and fin_res.get("statement_json")):
                        _enrich_neg_cache[(code, "fin")] = now_t

            if still_need_ov and (now_t - _enrich_neg_cache.get((code, "ov"), 0.0)) > 600.0:
                if _allow_external_fetch("enrich_ov", max_per_min=30) and _EXTERNAL_FETCH_SEM.acquire(timeout=4.0):
                    try:
                        ov_res = collector.fetch_company_overview_and_valuation(code)
                    finally:
                        _EXTERNAL_FETCH_SEM.release()
                    if ov_res:
                        db.upsert_company_profiles([ov_res], db_path=DB_PATH)
                        updated_prof = True
                    if not (ov_res and ov_res.get("overview")):
                        _enrich_neg_cache[(code, "ov")] = now_t

            if updated_fin or updated_prof:
                with db.get_conn(DB_PATH) as conn:
                    if updated_fin:
                        fin_r2 = conn.execute("SELECT * FROM financials WHERE code = ?", (code,)).fetchone()
                        fin_dict = dict(fin_r2) if fin_r2 else fin_dict
                    if updated_prof:
                        prof_r2 = conn.execute("SELECT * FROM company_profiles WHERE code = ?", (code,)).fetchone()
                        prof_dict = dict(prof_r2) if prof_r2 else prof_dict
                out = _apply_fin_and_prof_to_detail(detail, fin_dict, prof_dict)
            return out
    except Exception:
        return detail


@app.route("/api/stock/<code>")
def api_stock_detail(code: str):
    """전종목(4,300+) 어느 종목이든 클릭 즉시 상세 분석·60일 차트·기업개요·요약재무제표 반환 (R12 P0-2 SHA-256 검증 적용)."""
    code = code.strip()
    if not code or not re.match(r"^[0-9A-Za-z]{4,12}$", code):
        abort(400)
    is_loopback = (request.remote_addr or "") in ("127.0.0.1", "::1", "")
    r_tag = request.args.get("r")
    acc = sum((i + 1) * ord(ch) for i, ch in enumerate(code)) % 64
    bkt = f"{acc:02d}"

    # Codex 6.3 R12/R13/R22 P0-2 & P1-05: Resolve verified release ONCE (snapshot.json read ONCE total!),
    # then verify briefing/stocks_index/featured/requested shard each via single byte-once read (ZERO TOCTOU, ZERO re-read!).
    bundle = C._resolve_verified_release_bundle(r_tag)
    if bundle is None:
        if C.has_release_artifacts() or r_tag is not None:
            return _unavailable_json_503("release-unavailable")
        if DB_PATH.exists():
            from krx_desk import analyzer  # Lazy import
            detail = analyzer.get_stock_detail_from_db(code, db_path=DB_PATH)
            if detail:
                return jsonify(_maybe_enrich_stock_detail_live(code, detail) if is_loopback else detail)
        abort(404)

    if C.load_verified_release_briefing_strict(release_tag=r_tag) is None:
        return _unavailable_json_503("release-integrity-failed")

    idx_payload = C.load_stocks_index_strict(release_tag=r_tag)
    if idx_payload is None:
        return _unavailable_json_503("release-integrity-failed")

    featured = C.load_featured_details_strict(release_tag=r_tag)
    if featured is None:
        return _unavailable_json_503("release-integrity-failed")

    shard = C.load_detail_shard_strict(bkt, release_tag=r_tag)
    if shard is None:
        return _unavailable_json_503("release-shard-unavailable")

    if code in featured:
        return jsonify(_maybe_enrich_stock_detail_live(code, featured[code]) if is_loopback else featured[code])

    if code in shard:
        return jsonify(_maybe_enrich_stock_detail_live(code, shard[code]) if is_loopback else shard[code])

    # Codex 6.3 R7/R12 P0-2: Never serve unpromoted live SQLite prices disguised under a promoted release!
    idx_codes = {
        str(it.get("code", ""))
        for it in (idx_payload.get("items") or [])
        if isinstance(it, dict) and it.get("code")
    }
    if code in idx_codes:
        return _unavailable_json_503("release-shard-unavailable")
    if r_tag:
        abort(404)
    if DB_PATH.exists():
        from krx_desk import analyzer  # Lazy import
        detail = analyzer.get_stock_detail_from_db(code, db_path=DB_PATH)
        if detail:
            return jsonify(_maybe_enrich_stock_detail_live(code, detail) if is_loopback else detail)
    abort(404)


@app.route("/api/stock/<code>/chart")
def api_stock_chart(code: str):
    """최신 분봉(1m · 5m · 15m · 60m) · 일봉(day) · 주봉(week) 실시간 차트 API."""
    c = code.strip()
    if not c or not re.match(r"^[0-9A-Za-z]{4,12}$", c):
        abort(400)
    tf = request.args.get("tf", "day").strip().lower()
    if tf not in ("1m", "5m", "15m", "60m", "day", "week"):
        abort(400)
    if app.config.get("STATIC_FREEZE"):
        return jsonify({"code": c, "timeframe": tf, "bars": []})
    if (request.remote_addr or "") not in ("127.0.0.1", "::1", ""):
        abort(403)
    if _resolve_known_symbol_name(c) is None:
        abort(404)
    if not _allow_external_fetch("chart", max_per_min=45):
        return jsonify({"code": c, "timeframe": tf, "bars": [], "throttled": True}), 429
    try:
        from krx_desk import collector  # Lazy import
        if not _EXTERNAL_FETCH_SEM.acquire(timeout=4.0):
            return jsonify({"code": c, "timeframe": tf, "bars": [], "throttled": True}), 429
        try:
            bars = collector.fetch_stock_chart(c, timeframe=tf)
        finally:
            _EXTERNAL_FETCH_SEM.release()
    except Exception as exc:
        logger.warning("차트 조회 실패 (%s %s): %s", c, tf, exc)
        bars = []
    return jsonify({
        "code": c,
        "timeframe": tf,
        "bars": bars,
        "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
    })


@app.route("/api/stock/<code>/news")
def api_stock_news(code: str):
    if app.config.get("STATIC_FREEZE"):
        return jsonify({"items": []})
    c = code.strip()
    if not c or not re.match(r"^[0-9A-Za-z]{4,12}$", c):
        abort(400)
    if (request.remote_addr or "") not in ("127.0.0.1", "::1", ""):
        return jsonify({"items": []})
    stock_name = _resolve_known_symbol_name(c)
    if stock_name is None:
        abort(404)
    if not _allow_external_fetch("news", max_per_min=30):
        return jsonify({"items": [], "throttled": True}), 429
    from krx_desk import collector  # Lazy import
    if not _EXTERNAL_FETCH_SEM.acquire(timeout=4.0):
        return jsonify({"items": [], "throttled": True}), 429
    try:
        items = collector.fetch_stock_recent_news(c, limit=5, name=stock_name)
    finally:
        _EXTERNAL_FETCH_SEM.release()
    return jsonify({"items": items})


@app.route("/api/status")
def api_status():
    if app.config.get("STATIC_FREEZE"):
        abort(404)
    snap = C.load_snapshot()
    return jsonify({
        "job": _job_state,
        "meta": snap.get("meta", {}),
        "schedule": C.schedule_summary(),
        "runs": C.recent_run_logs()[:5],
    })


@app.route("/api/refresh", methods=["POST"])
def api_refresh():
    """로컬 호스트 서버 전용 수동 갱신 (루프백 + Same-Origin 또는 ADMIN_TOKEN 필수)."""
    if app.config.get("STATIC_FREEZE"):
        return jsonify({"error": "정적 배포 환경에서는 서버 갱신을 지원하지 않습니다."}), 405
    if not _is_authorized_refresh():
        return jsonify({"error": "로컬 관리자 권한이 필요합니다."}), 403
    fast = bool((request.get_json(silent=True) or {}).get("fast", False))
    started = _run_background_refresh(fast=fast)
    if not started:
        return jsonify({"status": "already_running", "job": _job_state}), 202
    return jsonify({"status": "started", "fast": fast, "job": _job_state}), 202


@app.route("/comics/<path:filename>")
def serve_comic_asset(filename: str):
    # Only allow public comic sheet images
    if not re.match(r"^\d{4}-\d{2}-\d{2}/sheet\.(jpg|jpeg|png|webp)$", filename):
        abort(404)
    return send_from_directory(COMICS_DIR, filename)


# ── 미장 반등 데스크 (US Market Desk) HTML & API 라우트 ────────────────────
_US_TICKER_RE = re.compile(r"^[0-9A-Za-z._ -]{1,12}$")


def _canon_us_code(raw: str) -> str:
    from us_desk.config import canonical_us_ticker
    return canonical_us_ticker(raw)


@app.route("/us")
@app.route("/us/")
def us_home():
    # P0-G: Pin a single US release directory for the entire HTML request so snapshot + briefing + base.html never mix generations!
    rd = UC.active_release_dir()
    with UC.pin_release_dir(rd):
        snap = UC.load_snapshot(rel_dir=rd)
        g._page_snapshot = snap
        briefing = _sanitize_public_briefing(UC.load_briefing(rel_dir=rd, strict_release=True))
        return render_template(
            "home.html",
            active="home",
            title="미장 모닝 브리핑",
            og_title="미장 반등 데스크 — 모닝 브리핑",
            og_description="S&P500·나스닥·CNN 공포탐욕, 미국주 반등 신호와 6컷 미장 웹툰 한눈에",
            S=snap,
            B=briefing,
        )


@app.route("/us/screener")
def us_screener():
    rd = UC.active_release_dir()
    with UC.pin_release_dir(rd):
        snap = UC.load_snapshot(rel_dir=rd)
        g._page_snapshot = snap
        sectors = [s["sector"] for s in snap.get("sectors", [])]
        return render_template(
            "screener.html",
            active="screener",
            title="미장 반등 신호 스크리너",
            og_title="미장 반등 데스크 — 반등 스크리너",
            og_description="NASDAQ·NYSE·AMEX·미국 ETF 전종목 반등 신호, SEC 재무·기술 한눈에",
            S=snap,
            sectors=sectors,
        )


def _render_us_comic_for_date(req_date: str | None):
    if req_date and not _DATE_RE.match(req_date):
        abort(400)
    rd = UC.active_release_dir()
    with UC.pin_release_dir(rd):
        snap = UC.load_snapshot(rel_dir=rd)
        g._page_snapshot = snap
        raw_briefing = UC.load_briefing(target_date=req_date, rel_dir=rd, strict_release=True)
        if raw_briefing is None:
            abort(404)
        briefing = _sanitize_public_briefing(raw_briefing)
        selected_comic = briefing.get("comic")
        active_date = briefing.get("date")
        base_api = (
            f"/api/us/briefing/{active_date}.json"
            if (active_date and _DATE_RE.match(str(active_date)))
            else "/api/us/briefing.json"
        )
        rel_tag = str((snap.get("meta") or {}).get("release_tag") or "").strip()
        api_url = f"{base_api}?r={rel_tag}" if (rel_tag and not app.config.get("STATIC_FREEZE")) else base_api
        return render_template(
            "comic.html",
            active="comic",
            title="오늘의 미장 · 핫이슈 · 유튜브",
            og_title="미장 반등 데스크 — 6컷 미국증시 웹툰",
            og_description="월가 주요 뉴스·유튜브 팩트체크, 6컷 미장 시황 웹툰 1분 요약",
            S=snap,
            B=briefing,
            comic=selected_comic,
            briefing_api_url=api_url,
        )


@app.route("/us/comic")
def us_comic():
    req_date = request.args.get("date", "").strip() or None
    return _render_us_comic_for_date(req_date)


@app.route("/us/comic/<date_str>/")
def us_comic_by_date(date_str: str):
    return _render_us_comic_for_date(date_str.strip())


@app.route("/us/guide")
def us_guide():
    rd = UC.active_release_dir()
    with UC.pin_release_dir(rd):
        snap = UC.load_snapshot(rel_dir=rd)
        g._page_snapshot = snap
        runs = [] if app.config.get("STATIC_FREEZE") else UC.recent_run_logs()
        return render_template(
            "guide.html",
            active="guide",
            title="미장 초보자 가이드 · 분석 기준",
            S=snap,
            glossary=UC.US_BEGINNER_GLOSSARY,
            term_dict=UC.US_TERM_DICTIONARY,
            term_dict_cats=UC.US_TERM_DICT_CATEGORIES,
            term_quick_kws=UC.US_TERM_QUICK_KWS,
            runs=runs,
            job_state=_us_job_state,
        )


@app.route("/us/comics/<path:filename>")
def serve_us_comic_asset(filename: str):
    if not re.match(r"^\d{4}-\d{2}-\d{2}/sheet\.(jpg|jpeg|png|webp)$", filename):
        abort(404)
    return send_from_directory(US_COMICS_DIR, filename)


def _us_req_rel_dir() -> Path:
    """P0-G: ?r=<release_tag> 파라미터가 지정된 경우 해당 세대만 엄격 반환(불일치 시 409 Conflict)."""
    req_tag = request.args.get("r", "").strip()
    if req_tag:
        rd = UC.resolve_release_dir_for_tag(req_tag)
        if rd is None:
            abort(409)
        return rd
    return UC.active_release_dir()


@app.route("/api/us/snapshot.json")
def api_us_snapshot():
    return jsonify(UC.load_snapshot(rel_dir=_us_req_rel_dir()))


@app.route("/api/us/stocks.json")
def api_us_stocks():
    return jsonify(UC.load_stocks_index(rel_dir=_us_req_rel_dir()))


@app.route("/api/us/featured_details.json")
def api_us_featured_details():
    return jsonify(UC.load_featured_details(rel_dir=_us_req_rel_dir()))


@app.route("/api/us/details/<bucket>.json")
def api_us_detail_shard(bucket: str):
    if not re.match(r"^\d{2}$", bucket):
        abort(404)
    return jsonify(UC.load_detail_shard(bucket, rel_dir=_us_req_rel_dir()))


@app.route("/api/us/briefing.json")
def api_us_briefing():
    rd = _us_req_rel_dir()
    return jsonify(_sanitize_public_briefing(UC.load_briefing(rel_dir=rd, strict_release=bool(request.args.get("r", "").strip()))))


@app.route("/api/us/briefing/<date_str>.json")
def api_us_briefing_by_date(date_str: str):
    if not _DATE_RE.match(date_str):
        abort(404)
    rd = _us_req_rel_dir()
    raw = UC.load_briefing(
        target_date=date_str,
        rel_dir=rd,
        strict_release=bool(request.args.get("r", "").strip()),
    )
    if raw is None:
        abort(404)
    return jsonify(_sanitize_public_briefing(raw))


@app.route("/api/us/release.json")
def api_us_release():
    return jsonify(UC.load_release_meta(rel_dir=_us_req_rel_dir()))


@app.route("/api/us/palette.json")
def api_us_palette():
    rd = _us_req_rel_dir()
    return jsonify({"items": UC.palette_items(UC.load_snapshot(rel_dir=rd), UC.load_stocks_index(rel_dir=rd))})


@app.route("/api/us/live-macro")
def api_us_live_macro():
    if app.config.get("STATIC_FREEZE"):
        return jsonify({"updated_at": "", "cache_ttl_sec": 60, "indices": [], "breadth": {}, "fear_greed": {}})
    _us_req_rel_dir()
    now = time.time()
    if _us_live_macro_cache["data"] is not None and (now - _us_live_macro_cache["ts"]) < 60.0:
        return jsonify(_us_live_macro_cache["data"])
    with _us_live_macro_lock:
        now = time.time()
        if _us_live_macro_cache["data"] is not None and (now - _us_live_macro_cache["ts"]) < 60.0:
            return jsonify(_us_live_macro_cache["data"])
        from us_desk import collector as us_collector
        if not _EXTERNAL_FETCH_SEM.acquire(timeout=6.0):
            if _us_live_macro_cache["data"] is not None:
                return jsonify(_us_live_macro_cache["data"])
            return jsonify({"updated_at": "", "cache_ttl_sec": 60, "indices": [], "breadth": {}, "throttled": True}), 429
        try:
            data = us_collector.fetch_us_macro_and_sentiment(db_path=US_DB_PATH)
        finally:
            _EXTERNAL_FETCH_SEM.release()
        data["cache_ttl_sec"] = 60
        _us_live_macro_cache["ts"] = time.time()
        _us_live_macro_cache["data"] = data
        return jsonify(data)


def _lookup_us_detail(code: str, rel_dir: Path | None = None) -> dict[str, Any] | None:
    canon = _canon_us_code(code)
    if not canon:
        return None
    rd = rel_dir if rel_dir is not None else UC.active_release_dir()
    featured = UC.load_featured_details(rel_dir=rd)
    for cand in (canon, code.strip().upper(), canon.replace(".", " ")):
        if cand in featured:
            return featured[cand]
    for cand in (canon, code.strip().upper(), canon.replace(".", " ")):
        acc = sum((i + 1) * ord(ch) for i, ch in enumerate(cand)) % 64
        shard = UC.load_detail_shard(f"{acc:02d}", rel_dir=rd)
        if cand in shard:
            return shard[cand]
    return None


@app.route("/api/us/stock/<code>")
def api_us_stock_detail(code: str):
    raw_c = code.strip().upper()
    if not raw_c or not _US_TICKER_RE.match(raw_c):
        abort(400)
    rd = _us_req_rel_dir()
    detail = _lookup_us_detail(raw_c, rel_dir=rd)
    if not detail:
        abort(404)
    return jsonify(detail)


@app.route("/api/us/stock/<code>/chart")
def api_us_stock_chart(code: str):
    raw_c = code.strip().upper()
    if not raw_c or not _US_TICKER_RE.match(raw_c):
        abort(400)
    c = _canon_us_code(raw_c)
    tf = request.args.get("tf", "day").strip().lower()
    tf_map = {"1m": "1m", "5m": "5m", "15m": "15m", "60m": "60m", "day": "1d", "week": "1wk"}
    if tf not in tf_map:
        abort(400)
    if app.config.get("STATIC_FREEZE"):
        return jsonify({"code": c, "timeframe": tf, "bars": []})
    if (request.remote_addr or "") not in ("127.0.0.1", "::1", ""):
        abort(403)
    rd = _us_req_rel_dir()
    if _lookup_us_detail(c, rel_dir=rd) is None:
        abort(404)
    if not _allow_external_fetch("us_chart", max_per_min=45):
        return jsonify({"code": c, "timeframe": tf, "bars": [], "throttled": True}), 429
    from us_desk import collector as us_collector
    if not _EXTERNAL_FETCH_SEM.acquire(timeout=4.0):
        return jsonify({"code": c, "timeframe": tf, "bars": [], "throttled": True}), 429
    try:
        res = us_collector.fetch_us_intraday_chart(c, interval=tf_map[tf])
        bars = res.get("bars") or []
    finally:
        _EXTERNAL_FETCH_SEM.release()
    return jsonify({
        "code": c,
        "timeframe": tf,
        "bars": bars,
        "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
    })


@app.route("/api/us/stock/<code>/news")
def api_us_stock_news(code: str):
    if app.config.get("STATIC_FREEZE"):
        return jsonify({"items": []})
    c = code.strip().upper()
    if not c or not _US_TICKER_RE.match(c):
        abort(400)
    if (request.remote_addr or "") not in ("127.0.0.1", "::1", ""):
        return jsonify({"items": []})
    rd = _us_req_rel_dir()
    detail = _lookup_us_detail(c, rel_dir=rd)
    if detail is None:
        abort(404)
    if not _allow_external_fetch("us_news", max_per_min=30):
        return jsonify({"items": [], "throttled": True}), 429
    from us_desk import collector as us_collector
    if not _EXTERNAL_FETCH_SEM.acquire(timeout=4.0):
        return jsonify({"items": [], "throttled": True}), 429
    try:
        items = us_collector.fetch_us_stock_news(c, reuters_code=str(detail.get("reuters_code") or c), max_items=6)
    finally:
        _EXTERNAL_FETCH_SEM.release()
    return jsonify({"items": items})


@app.route("/api/us/refresh", methods=["POST"])
def api_us_refresh():
    if app.config.get("STATIC_FREEZE"):
        return jsonify({"error": "정적 배포 환경에서는 서버 갱신을 지원하지 않습니다."}), 405
    if not _is_authorized_refresh():
        return jsonify({"error": "로컬 관리자 권한이 필요합니다."}), 403
    fast = bool((request.get_json(silent=True) or {}).get("fast", False))
    started = _run_us_background_refresh(fast=fast)
    if not started:
        return jsonify({"status": "already_running", "job": _us_job_state}), 202
    return jsonify({"status": "started", "fast": fast, "job": _us_job_state}), 202


# ═══════════════════════════════════════════════════════════════════════════
# 수도권 부동산 데스크 (/re/* · /api/re/*)
# ═══════════════════════════════════════════════════════════════════════════

def _re_canonical_json_bytes(payload) -> bytes:
    """R2-P1-05: Flask 동적 응답과 freeze.py 정적 산출물이 바이트·SHA-256까지 100% 일치하는 정규 직렬화."""
    return (json.dumps(payload, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def _re_json_response(payload, status: int = 200):
    resp = app.response_class(_re_canonical_json_bytes(payload), status=status, mimetype="application/json; charset=utf-8")
    return resp


def _re_sanitize_briefing(b: dict | None) -> dict:
    from re_desk.news_youtube import sanitize_kei_inbox_public
    if not isinstance(b, dict):
        return {}
    raw_comic = b.get("comic") if isinstance(b.get("comic"), dict) else {}
    safe_comic = {
        k: raw_comic[k]
        for k in ("date", "title", "subtitle", "storyline_summary", "sheet_image", "sheet_v", "episode_date")
        if k in raw_comic
    }
    if isinstance(raw_comic.get("panels"), list):
        safe_comic["panels"] = [p.strip() for p in raw_comic["panels"] if isinstance(p, str) and p.strip()]
    safe_stories = []
    if isinstance(b.get("stories"), list):
        for st in b["stories"]:
            if not isinstance(st, dict):
                continue
            item = dict(st)
            item["story_arc"] = [a for a in (st.get("story_arc") if isinstance(st.get("story_arc"), list) else []) if isinstance(a, dict)]
            item["watch_areas"] = [w for w in (st.get("watch_areas") if isinstance(st.get("watch_areas"), list) else []) if isinstance(w, dict)]
            safe_stories.append(item)
    return {
        "as_of_date": b.get("as_of_date", "-"),
        "generated_at": b.get("generated_at", ""),
        "headline": b.get("headline", ""),
        "summary_3lines": [x for x in (b.get("summary_3lines") if isinstance(b.get("summary_3lines"), list) else []) if isinstance(x, str)],
        "stories": safe_stories,
        "comic": safe_comic,
        "news": [x for x in (b.get("news") if isinstance(b.get("news"), list) else []) if isinstance(x, dict)],
        "youtube": [x for x in (b.get("youtube") if isinstance(b.get("youtube"), list) else []) if isinstance(x, dict)],
        "kei_inbox": sanitize_kei_inbox_public(b.get("kei_inbox")),
        "archive": [x for x in (b.get("archive") if isinstance(b.get("archive"), list) else []) if isinstance(x, dict)],
    }


@app.route("/re")
@app.route("/re/")
def re_home():
    rel_dir = RC.active_release_dir()
    snap = RC.load_snapshot(rel_dir=rel_dir)
    g._page_snapshot = snap
    re_ready = bool((snap.get("meta") or {}).get("run_id"))
    briefing = _re_sanitize_briefing(RC.load_briefing(rel_dir=rel_dir) or {})
    html = render_template(
        "re_home.html",
        active="home",
        title="수도권 지도·시황",
        snap=snap,
        briefing=briefing,
        re_ready=re_ready,
        og_title="수도권 부동산 데스크 — 서울 25구·경기 42시구 인터랙티브 지도",
        og_description="한강·대교·고속도로·지하철 노선 ON/OFF, 동별 주요 아파트 단지, 수도권 3.0%p 스트레스 DSR 대출 시뮬레이터 한눈에",
    )
    return html, (200 if re_ready else 503)


@app.route("/re/screener")
@app.route("/re/screener/")
def re_screener():
    rel_dir = RC.active_release_dir()
    snap = RC.load_snapshot(rel_dir=rel_dir)
    g._page_snapshot = snap
    re_ready = bool((snap.get("meta") or {}).get("run_id"))
    html = render_template(
        "re_screener.html",
        active="screener",
        title="구·동 비교 스크리너",
        snap=snap,
        og_title="수도권 구·동 비교 스크리너 — 서울 25구·경기 42시구",
        og_description="84㎡ 추정 매매·전세·전세가율·갭·KB 주간 상승률·강남 출퇴근 시간으로 수도권 지역을 한눈에 비교",
    )
    return html, (200 if re_ready else 503)


@app.route("/re/comic")
@app.route("/re/comic/")
@app.route("/re/comic/<date_str>/")
def re_comic(date_str: str | None = None):
    if date_str is not None and not RC.is_valid_calendar_date(date_str):
        abort(404)
    rel_dir = RC.active_release_dir()
    snap = RC.load_snapshot(rel_dir=rel_dir)
    g._page_snapshot = snap
    briefing = RC.load_briefing(target_date=date_str, rel_dir=rel_dir)
    if briefing is None:
        abort(404)
    safe_briefing = _re_sanitize_briefing(briefing)
    return render_template(
        "re_comic.html",
        active="comic",
        title="오늘의 부동산",
        snap=snap,
        briefing=safe_briefing,
        og_title="오늘의 부동산 — 6컷 웹툰 & 스토리 브리핑",
        og_description="금리·대출·규제·서울·경기 핵심 이슈 스토리 TOP 5와 6컷 부동산 만화, 주요 유튜브 요약",
    )


@app.route("/re/guide")
@app.route("/re/guide/")
def re_guide():
    rel_dir = RC.active_release_dir()
    snap = RC.load_snapshot(rel_dir=rel_dir)
    g._page_snapshot = snap
    re_ready = bool((snap.get("meta") or {}).get("run_id"))
    html = render_template(
        "re_guide.html",
        active="guide",
        title="부동산·대출 가이드",
        snap=snap,
        glossary=RC.RE_BEGINNER_GLOSSARY,
        term_dict=RC.RE_TERM_DICTIONARY,
        term_dict_cats=RC.RE_TERM_DICT_CATEGORIES,
        checklists=RC.RE_SAFETY_CHECKLIST,
        og_title="초보자 부동산·대출 가이드 — 용어 설명집·스트레스 DSR·LTV·전세안전",
        og_description="매매·전세·LTV·DSR·등기부등본·취득세 36개 용어 설명집, 수도권 3.0%p 스트레스 DSR, 정책대출, HUG 전세보증 안전 가이드",
    )
    return html, (200 if re_ready else 503)


@app.route("/re/comics/<path:filename>")
def serve_re_comic_asset(filename: str):
    p = Path(filename)
    if len(p.parts) != 2 or not RC.is_valid_calendar_date(p.parts[0]) or p.parts[1] not in ("sheet.jpg", "sheet.jpeg", "sheet.png", "sheet.webp"):
        abort(404)
    # R8-P1-02: 포인터·매니페스트·해시검증 브리핑 3자 기준일 대조 실패 또는 미래 날짜 시 fail-closed 404 차단!
    rel_dir = RC.active_release_dir()
    base_dt, _ = RC.resolve_authoritative_as_of_date(rel_dir=rel_dir)
    if not base_dt or p.parts[0] > base_dt:
        abort(404)
    return send_from_directory(RE_COMICS_DIR, filename)


@app.route("/api/re/snapshot.json")
def api_re_snapshot():
    rel_dir = RC.active_release_dir()
    bundle, _ = RC.load_verified_release_bundle(rel_dir=rel_dir, check_pointer=False)
    if bundle is None:
        return _re_json_response({"error": "snapshot_unavailable_or_invalid"}, status=503)
    return _re_json_response(RC.merge_snapshot_defaults(bundle["snapshot"]))


@app.route("/api/re/regions.json")
def api_re_regions():
    """R8-P0-01: 단일 읽기 SHA-256·논리 무결성 검증 통과 릴리스만 공개(변조 시 HTTP 503 차단!)."""
    rel_dir = RC.active_release_dir()
    bundle, _ = RC.load_verified_release_bundle(rel_dir=rel_dir, check_pointer=False)
    if bundle is None:
        return _re_json_response({"error": "regions_unavailable_or_invalid"}, status=503)
    return _re_json_response(bundle["regions_index"])


@app.route("/api/re/details/<bucket>.json")
def api_re_detail_shard(bucket: str):
    if not re.match(r"^\d{2}$", bucket):
        abort(404)
    rel_dir = RC.active_release_dir()
    bundle, _ = RC.load_verified_release_bundle(rel_dir=rel_dir, check_pointer=False)
    if bundle is None:
        return _re_json_response({"error": "shard_unavailable_or_invalid"}, status=503)
    shard = bundle["shards"].get(bucket)
    if shard is None:
        abort(404)
    return _re_json_response(shard)


@app.route("/api/re/region/<kb_code>")
def api_re_region_detail(kb_code: str):
    if not re.match(r"^\d{10}$", kb_code):
        abort(400)
    rel_dir = RC.active_release_dir()
    bundle, _ = RC.load_verified_release_bundle(rel_dir=rel_dir, check_pointer=False)
    if bundle is None:
        return _re_json_response({"error": "region_unavailable_or_invalid"}, status=503)
    detail = (bundle["shards"].get(RC.detail_bucket(kb_code)) or {}).get(kb_code)
    if not detail:
        abort(404)
    return _re_json_response(detail)


@app.route("/api/re/briefing.json")
def api_re_briefing():
    rel_dir = RC.active_release_dir()
    bundle, _ = RC.load_verified_release_bundle(rel_dir=rel_dir, check_pointer=False)
    if bundle is None:
        return _re_json_response({"error": "briefing_unavailable_or_invalid"}, status=503)
    return _re_json_response(_re_sanitize_briefing(RC.build_briefing_view(bundle["briefing"], rel_dir=rel_dir)))


@app.route("/api/re/briefing/<date_str>.json")
def api_re_briefing_by_date(date_str: str):
    if not RC.is_valid_calendar_date(date_str):
        abort(404)
    rel_dir = RC.active_release_dir()
    raw = RC.load_briefing(target_date=date_str, rel_dir=rel_dir)
    if raw is None:
        abort(404)
    return _re_json_response(_re_sanitize_briefing(raw))


@app.route("/api/re/release.json")
def api_re_release():
    """R8-P0-01: 단일 읽기 검증 번들에서 직접 19/19 공개 해시 산출 (재읽기 TOCTOU·변조 해시 발급 0건!)."""
    rel_dir = RC.active_release_dir()
    bundle, _ = RC.load_verified_release_bundle(rel_dir=rel_dir, check_pointer=False)
    if bundle is None:
        return _re_json_response({}, status=503)
    src_man = bundle["manifest"]
    pub_checksums = {
        "snapshot.json": hashlib.sha256(_re_canonical_json_bytes(RC.merge_snapshot_defaults(bundle["snapshot"]))).hexdigest(),
        "regions.json": hashlib.sha256(_re_canonical_json_bytes(bundle["regions_index"])).hexdigest(),
        "briefing.json": hashlib.sha256(
            _re_canonical_json_bytes(_re_sanitize_briefing(RC.build_briefing_view(bundle["briefing"], rel_dir=rel_dir)))
        ).hexdigest(),
    }
    pub_shards = {
        f"{i:02d}": hashlib.sha256(_re_canonical_json_bytes(bundle["shards"][f"{i:02d}"])).hexdigest()
        for i in range(16)
    }
    return _re_json_response({
        "run_id": src_man.get("run_id"),
        "as_of_date": src_man.get("as_of_date"),
        "release_tag": src_man.get("release_tag"),
        "region_count": src_man.get("region_count"),
        "generated_at": src_man.get("generated_at"),
        "checksums": pub_checksums,
        "shard_checksums": pub_shards,
        "comic_checksums": src_man.get("comic_checksums") or {},
    })


@app.route("/api/re/live-rates")
def api_re_live_rates():
    if app.config.get("STATIC_FREEZE"):
        return jsonify({"ok": False, "valid_count": 0, "is_fallback": True, "observed_at": "", "updated_at": "", "source": "", "bonds": {}})
    now = time.time()
    if _re_live_rates_cache["data"] is not None and (now - _re_live_rates_cache["ts"]) < 60.0:
        cached = _re_live_rates_cache["data"]
        resp = jsonify(cached)
        if not cached.get("ok"):
            resp.status_code = 502
            resp.headers["Cache-Control"] = "no-store"
        return resp
    with _re_live_rates_lock:
        now = time.time()
        if _re_live_rates_cache["data"] is not None and (now - _re_live_rates_cache["ts"]) < 60.0:
            cached = _re_live_rates_cache["data"]
            resp = jsonify(cached)
            if not cached.get("ok"):
                resp.status_code = 502
                resp.headers["Cache-Control"] = "no-store"
            return resp
        from re_desk import collector as re_collector
        rates = re_collector.fetch_korean_rates()
        # P1-10: 실측 성공 채권만 bonds에 포함 (전부 실패 시 502 + ok:false + is_fallback:true — Edge 함수와 100% 동일!)
        live_bonds = {
            b["id"]: b
            for b in (rates.get("bonds") or {}).values()
            if isinstance(b, dict) and not b.get("is_fallback")
        }
        valid_count = len(live_bonds)
        ok = valid_count > 0
        obs_times = [b.get("observed_at") for b in live_bonds.values() if b.get("observed_at")]
        latest_obs = max(obs_times) if obs_times else ""
        payload = {
            "ok": ok,
            "valid_count": valid_count,
            "is_fallback": not ok,
            "observed_at": latest_obs,
            "updated_at": rates.get("as_of", ""),
            "source": "네이버금융 채권" if ok else "수집 실패",
            "bonds": live_bonds,
        }
        if ok:
            _re_live_rates_cache["ts"] = time.time()
            _re_live_rates_cache["data"] = payload
        resp = jsonify(payload)
        if not ok:
            resp.status_code = 502
            resp.headers["Cache-Control"] = "no-store"
        return resp


@app.route("/api/re/refresh", methods=["POST"])
def api_re_refresh():
    if app.config.get("STATIC_FREEZE"):
        return jsonify({"error": "정적 배포 환경에서는 서버 갱신을 지원하지 않습니다."}), 405
    if not _is_authorized_refresh():
        return jsonify({"error": "로컬 관리자 권한이 필요합니다."}), 403
    fast = bool((request.get_json(silent=True) or {}).get("fast", False))
    started = _run_re_background_refresh(fast=fast)
    if not started:
        return jsonify({"status": "already_running", "job": _re_job_state}), 202
    return jsonify({"status": "started", "fast": fast, "job": _re_job_state}), 202


@app.route("/favicon.svg")
def favicon():
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">'
        '<rect width="32" height="32" rx="7" fill="#175d8d"/>'
        '<path d="M6 21l6-6 4.5 3.5L26 10" fill="none" stroke="#fff" stroke-width="2.6" '
        'stroke-linecap="round" stroke-linejoin="round"/>'
        '<circle cx="26" cy="10" r="2.2" fill="#ef8a80"/>'
        "</svg>"
    )
    return app.response_class(svg, mimetype="image/svg+xml")


@app.errorhandler(404)
def not_found(_e):
    return render_template("404.html", active=None, title="페이지를 찾을 수 없습니다"), 404


def main() -> None:
    try:
        from krx_desk import db as _db
        from krx_desk.config import DATA_DIR as _DATA_DIR, LATEST_DIR as _LATEST_DIR
        _db.init_db(DB_PATH)
        _db.reconcile_runtime_state(db_path=DB_PATH, data_dir=_DATA_DIR, latest_dir=_LATEST_DIR, hold_lock=True)
    except Exception as exc:
        logger.warning("시작 시 릴리즈·미러 정합성 보정 건너뜀: %s", exc)
    _start_scheduler()
    logger.info("국장 반등 데스크 서버 시작 → http://%s:%d", HOST, PORT)
    app.run(host=HOST, port=PORT, debug=False, threaded=True)


if __name__ == "__main__":
    main()
