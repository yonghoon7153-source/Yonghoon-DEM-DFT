"""app.py — 국장 반등 데스크 호스트 서버 (Flask + 매일 09:00 KST APScheduler + 정적 빌드 호환).

실행:
  python webapp/app.py                        # 기본 localhost 전용 http://127.0.0.1:5380
  HOST=0.0.0.0 PORT=5380 python webapp/app.py # LAN 테스트가 필요할 때만 명시 바인딩
"""
from __future__ import annotations

import hmac
import logging
import re
import sys
import threading
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

from flask import Flask, abort, jsonify, render_template, request, send_from_directory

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

_job_lock = threading.Lock()
_job_state = {"running": False, "last_started": None, "last_finished": None, "last_error": None}
_live_macro_cache: dict = {"ts": 0.0, "data": None}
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
        )
        sched.start()
        _scheduler = sched
        logger.info("예약 스케줄러 활성화: 매일 %02d:%02d (%s)", SCHEDULE_HOUR, SCHEDULE_MINUTE, TIMEZONE)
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
    """정적 공개 배포 시 허용목록(allowlist) 필드만 노출해 내부 검수/생성기/리비전 메타를 완전 차단."""
    if b is None or not app.config.get("STATIC_FREEZE"):
        return b
    raw_comic = b.get("comic")
    safe_comic = None
    if isinstance(raw_comic, dict):
        safe_comic = {
            k: raw_comic[k]
            for k in ("date", "title", "subtitle", "topic", "panel_count", "sheet_image")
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


@app.context_processor
def _inject():
    snap = C.load_snapshot()
    next_run = None
    if _scheduler is not None:
        job = _scheduler.get_job("daily_krx_0900")
        if job and job.next_run_time:
            next_run = job.next_run_time.strftime("%Y-%m-%d %H:%M KST")
    return {
        "asset_version": _asset_version(),
        "nav": C.NAV_ITEMS,
        "macro_indices": snap.get("macro", {}).get("indices", []),
        "meta": snap.get("meta", {}),
        "schedule_text": C.schedule_summary(),
        "next_run": next_run,
        "is_static_build": bool(app.config.get("STATIC_FREEZE", False)),
    }


@app.route("/")
def home():
    snap = C.load_snapshot()
    briefing = _sanitize_public_briefing(C.load_briefing())
    return render_template("home.html", active="home", title="모닝 브리핑", S=snap, B=briefing)


@app.route("/screener")
def screener():
    snap = C.load_snapshot()
    sectors = [s["sector"] for s in snap.get("sectors", [])]
    return render_template("screener.html", active="screener", title="반등 신호 스크리너", S=snap, sectors=sectors)


def _render_comic_for_date(req_date: str | None):
    snap = C.load_snapshot()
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
    return render_template(
        "comic.html",
        active="comic",
        title="오늘의 국장 · 핫이슈 · 유튜브",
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
    snap = C.load_snapshot()
    runs = [] if app.config.get("STATIC_FREEZE") else C.recent_run_logs()
    return render_template(
        "guide.html",
        active="guide",
        title="초보자 가이드 · 분석 기준",
        S=snap,
        glossary=C.BEGINNER_GLOSSARY,
        runs=runs,
        job_state=_job_state,
    )


@app.route("/faq")
def faq():
    snap = C.load_snapshot()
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
        items = _db.list_faq_notes(db_path=DB_PATH)
        single_id = (request.args.get("id") or "").strip()
        if single_id:
            hit = next((n for n in items if str(n.get("id")) == single_id), None)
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
        open_all = [n for n in items if not n.get("resolved_at")]
        done_all = [n for n in items if n.get("resolved_at")]
        if request.args.get("meta") == "1":
            latest = max((int(n.get("updated_at") or n.get("created_at") or 0) for n in items), default=0)
            resp = jsonify({
                "enabled": True,
                "open_count": len(open_all),
                "resolved_count": len(done_all),
                "total_count": len(items),
                "counts_exact": True,
                "latest_updated_at": latest,
            })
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
            if status_param in ("open", "resolved"):
                pool = open_all if status_param == "open" else done_all
                page = pool[cursor : cursor + limit]
                next_cur = str(cursor + limit) if (cursor + limit) < len(pool) else None
                resp = jsonify({
                    "enabled": True,
                    "admin": _is_faq_admin(),
                    "admin_configured": True,
                    "status": status_param,
                    "total_count": len(items),
                    "displayed_count": len(page),
                    "open_count": len(open_all),
                    "resolved_count": len(done_all),
                    "counts_exact": True,
                    "has_more": next_cur is not None,
                    "next_cursor": next_cur,
                    "items": page,
                })
            else:
                open_page = open_all[:limit]
                done_page = done_all[:limit]
                open_next = str(limit) if len(open_all) > limit else None
                done_next = str(limit) if len(done_all) > limit else None
                combined = open_page + done_page
                resp = jsonify({
                    "enabled": True,
                    "admin": _is_faq_admin(),
                    "admin_configured": True,
                    "status": "all",
                    "total_count": len(items),
                    "displayed_count": len(combined),
                    "open_count": len(open_all),
                    "resolved_count": len(done_all),
                    "counts_exact": True,
                    "has_more": bool(open_next or done_next),
                    "open_has_more": open_next is not None,
                    "open_next_cursor": open_next,
                    "resolved_has_more": done_next is not None,
                    "resolved_next_cursor": done_next,
                    "next_cursor": open_next or done_next,
                    "open_items": open_page,
                    "resolved_items": done_page,
                    "items": combined,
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

        admin_mode = _is_faq_admin()
        final_author = author or ("운영자" if admin_mode else "")
        if payload.get("action") == "reply":
            try:
                note_id = int(payload.get("note_id") or 0)
            except (TypeError, ValueError):
                return jsonify({"error": "bad-request"}), 400
            rep = _db.add_faq_reply(note_id, final_author, body, is_admin=admin_mode, db_path=DB_PATH)
            if not rep:
                return jsonify({"error": "not-found"}), 404
            resp = jsonify({"ok": True, "reply": rep})
            resp.headers["Cache-Control"] = "no-store"
            return resp, 201

        kind = payload.get("kind") if payload.get("kind") in _FAQ_KINDS else "question"
        screen = payload.get("screen") if payload.get("screen") in _FAQ_SCREENS else ""
        note = _db.create_faq_note(kind, screen, final_author, body, is_admin=admin_mode, db_path=DB_PATH)
        resp = jsonify({"ok": True, "note": note})
        resp.headers["Cache-Control"] = "no-store"
        return resp, 201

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
    return jsonify(C.load_snapshot())


@app.route("/api/stocks.json")
def api_stocks():
    return jsonify(C.load_stocks_index())


@app.route("/api/featured_details.json")
def api_featured_details():
    return jsonify(C.load_featured_details())


@app.route("/api/details/<bucket>.json")
def api_detail_shard(bucket: str):
    if not re.match(r"^\d{2}$", bucket):
        abort(404)
    return jsonify(C.load_detail_shard(bucket))


@app.route("/api/briefing.json")
def api_briefing():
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
    return jsonify(C.load_release_meta())


@app.route("/api/palette.json")
def api_palette():
    return jsonify({"items": C.palette_items(C.load_snapshot(), C.load_stocks_index())})


@app.route("/api/live-macro")
def api_live_macro():
    """1분(60초 TTL) 실시간 지수·환율·수급 API (Cloudflare Pages Function과 동일 스키마)."""
    if app.config.get("STATIC_FREEZE"):
        return jsonify({"updated_at": "", "cache_ttl_sec": 60, "indices": [], "breadth": {}})
    import time as _t
    now = _t.time()
    if _live_macro_cache["data"] is not None and (now - _live_macro_cache["ts"]) < 60.0:
        return jsonify(_live_macro_cache["data"])
    from krx_desk import collector  # Lazy import
    data = collector.fetch_macro_and_breadth()
    data["cache_ttl_sec"] = 60
    _live_macro_cache["ts"] = now
    _live_macro_cache["data"] = data
    return jsonify(data)


@app.route("/api/stock/<code>")
def api_stock_detail(code: str):
    """전종목(4,300+) 어느 종목이든 클릭 즉시 상세 분석·60일 차트 반환."""
    code = code.strip()
    if not code or len(code) > 12:
        abort(400)
    featured = C.load_featured_details()
    if code in featured:
        return jsonify(featured[code])
    # Fast sharded lookup before SQLite
    acc = sum((i + 1) * ord(ch) for i, ch in enumerate(code)) % 64
    shard = C.load_detail_shard(f"{acc:02d}")
    if code in shard:
        return jsonify(shard[code])
    if DB_PATH.exists():
        from krx_desk import analyzer  # Lazy import
        detail = analyzer.get_stock_detail_from_db(code, db_path=DB_PATH)
        if detail:
            return jsonify(detail)
    abort(404)


@app.route("/api/stock/<code>/chart")
def api_stock_chart(code: str):
    """최신 분봉(1m · 5m · 15m · 60m) · 일봉(day) · 주봉(week) 실시간 차트 API."""
    tf = request.args.get("tf", "day").strip().lower()
    if tf not in ("1m", "5m", "15m", "60m", "day", "week"):
        abort(400)
    if app.config.get("STATIC_FREEZE"):
        return jsonify({"code": code, "timeframe": tf, "bars": []})
    try:
        from krx_desk import collector  # Lazy import
        bars = collector.fetch_stock_chart(code.strip(), timeframe=tf)
    except Exception as exc:
        logger.warning("차트 조회 실패 (%s %s): %s", code, tf, exc)
        bars = []
    return jsonify({
        "code": code.strip(),
        "timeframe": tf,
        "bars": bars,
        "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
    })


@app.route("/api/stock/<code>/news")
def api_stock_news(code: str):
    if app.config.get("STATIC_FREEZE"):
        return jsonify({"items": []})
    from krx_desk import collector  # Lazy import
    return jsonify({"items": collector.fetch_stock_recent_news(code.strip(), limit=5)})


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
        from krx_desk.config import DATA_DIR as _DATA_DIR
        _db.init_db(DB_PATH)
        _db.reconcile_active_release(db_path=DB_PATH, data_dir=_DATA_DIR)
    except Exception as exc:
        logger.warning("시작 시 릴리즈 정합성 보정 건너뜀: %s", exc)
    _start_scheduler()
    logger.info("국장 반등 데스크 서버 시작 → http://%s:%d", HOST, PORT)
    app.run(host=HOST, port=PORT, debug=False, threaded=True)


if __name__ == "__main__":
    main()
