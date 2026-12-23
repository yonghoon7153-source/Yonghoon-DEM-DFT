#!/usr/bin/env python3
"""freeze.py — Cloudflare Pages(todaykospi.bmlwork.kr)용 정적 사이트 생성기.

특징:
1. Flask + 표준 라이브러리만으로 클린 CI 환경에서 빌드 가능 (NumPy/Pandas 미설치 OK).
2. 스테이징 디렉터리(.dist_staging)에 전체 빌드·검증 완료 후 dist/로 원자적 교체 (실패 시 기존본 보존).
3. 전종목(4,392개) 64개 샤드 상세 JSON(/api/details/00..63.json) 및 날짜별 아카이브(/comic/YYYY-MM-DD/) 포함.
4. 내부 검수 메타(codex_review, storyboard, ready_for_codex, 로컬 경로) 완전 차단 + 엄격 보안 헤더(_headers).
"""
from __future__ import annotations

from contextlib import ExitStack, contextmanager
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import app as A  # noqa: E402
import content as C  # noqa: E402
import us_content as UC  # noqa: E402
import re_content as RC  # noqa: E402
from krx_desk import news_youtube  # noqa: E402
from krx_desk.config import COMICS_DIR, LATEST_DIR  # noqa: E402
from us_desk.config import COMICS_DIR as US_COMICS_DIR  # noqa: E402
from re_desk import db as re_db  # noqa: E402
from re_desk.config import COMICS_DIR as RE_COMICS_DIR  # noqa: E402

DIST = HERE / "dist"
STAGING = HERE / f".dist_staging_{os.getpid()}"
STATIC = HERE / "static"

ROUTES = {
    "/": "index.html",
    "/screener": "screener.html",
    "/comic": "comic.html",
    "/guide": "guide.html",
    "/faq": "faq.html",
}

US_ROUTES = {
    "/us/": "us/index.html",
    "/us/screener": "us/screener.html",
    "/us/comic": "us/comic.html",
    "/us/guide": "us/guide.html",
}

RE_ROUTES = {
    "/re/": "re/index.html",
    "/re/screener": "re/screener.html",
    "/re/comic": "re/comic.html",
    "/re/guide": "re/guide.html",
}

RE_API_EXPORTS = (
    "snapshot.json",
    "regions.json",
    "briefing.json",
    "release.json",
)

API_EXPORTS = (
    "snapshot.json",
    "stocks.json",
    "featured_details.json",
    "briefing.json",
    "palette.json",
    "release.json",
)


def headers_file(csp: str) -> str:
    public_csp = csp + "; upgrade-insecure-requests" if "upgrade-insecure-requests" not in csp else csp
    return (
        "# Cloudflare Pages hardened security & cache headers (todaykospi.bmlwork.kr)\n"
        "/*\n"
        "  Strict-Transport-Security: max-age=31536000; includeSubDomains\n"
        "  X-Content-Type-Options: nosniff\n"
        "  Referrer-Policy: same-origin\n"
        "  X-Frame-Options: DENY\n"
        "  Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=(), usb=()\n"
        "  Cross-Origin-Opener-Policy: same-origin\n"
        f"  Content-Security-Policy: {public_csp}\n"
        "/static/js/*\n"
        "  Cache-Control: public, max-age=300, must-revalidate\n"
        "  Cross-Origin-Resource-Policy: same-origin\n"
        "/static/css/*\n"
        "  Cache-Control: public, max-age=300, must-revalidate\n"
        "  Cross-Origin-Resource-Policy: same-origin\n"
        "/static/fonts/*\n"
        "  Cache-Control: public, max-age=31536000, immutable\n"
        "  Cross-Origin-Resource-Policy: same-origin\n"
        "/static/og-card.png\n"
        "  Cache-Control: public, max-age=300, must-revalidate\n"
        "  Cross-Origin-Resource-Policy: cross-origin\n"
        "/api/*\n"
        "  Cache-Control: public, max-age=300\n"
        "  Cross-Origin-Resource-Policy: same-origin\n"
        "/comics/*\n"
        "  Cache-Control: public, max-age=300, must-revalidate\n"
        "  Cross-Origin-Resource-Policy: same-origin\n"
        "/us/comics/*\n"
        "  Cache-Control: public, max-age=300, must-revalidate\n"
        "  Cross-Origin-Resource-Policy: same-origin\n"
        "/re/comics/*\n"
        "  Cache-Control: public, max-age=300, must-revalidate\n"
        "  Cross-Origin-Resource-Policy: same-origin\n"
        "/static/geo/*\n"
        "  Cache-Control: public, max-age=3600\n"
        "  Cross-Origin-Resource-Policy: same-origin\n"
    )


def robots_file() -> str:
    return (
        "User-agent: *\n"
        "Allow: /\n"
        "Disallow: /api/\n"
    )


def _git_head_sha() -> str:
    try:
        out = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        sha = (out.stdout or "").strip()
        return sha if re.match(r"^[0-9a-fA-F]{7,40}$", sha) else ""
    except Exception:
        return ""


@contextmanager
def _freeze_file_lock(timeout_sec: float = 60.0):
    """P1-L: 직접 실행되는 freeze / --freeze 호출 간 dist/ 교체 경합을 막는 크로스-프로세스 파일 락."""
    lock_path = HERE / ".freeze.lock"
    fh = open(lock_path, "a+b")
    acquired = False
    deadline = time.monotonic() + timeout_sec
    try:
        while True:
            try:
                if os.name == "nt":
                    import msvcrt
                    fh.seek(0)
                    msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl
                    fcntl.flock(fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                acquired = True
                break
            except OSError:
                if time.monotonic() >= deadline:
                    raise SystemExit("정적 빌드 실패: 다른 freeze 빌드가 60초 이상 진행 중입니다 (.freeze.lock)")
                time.sleep(0.25)
        yield
    finally:
        if acquired:
            try:
                if os.name == "nt":
                    import msvcrt
                    fh.seek(0)
                    msvcrt.locking(fh.fileno(), msvcrt.LK_UNLCK, 1)
                else:
                    import fcntl
                    fcntl.flock(fh.fileno(), fcntl.LOCK_UN)
            except OSError:
                pass
        fh.close()


def build_dist() -> Path:
    with _freeze_file_lock():
        return _build_dist_unlocked()


def _build_dist_unlocked() -> Path:
    A.app.config["STATIC_FREEZE"] = True
    re_pub_stack = ExitStack()
    try:
        # Codex 6.3 R11/R12/R15 P0-1: When external pointer is absent, block build during active promotion
        # (.release_promoting) AND validate LATEST_DIR manifest & hashes FIRST!
        eff_lat = C._effective_latest_dir()
        if not (C.DATA_DIR / "current_release.json").exists():
            if (C.DATA_DIR / ".release_promoting").exists() or (eff_lat.parent / ".release_promoting").exists():
                raise SystemExit("정적 빌드 실패: 릴리스 승격 진행 중(.release_promoting)으로 빌드 중단")
            ok_lat, lat_rid, lat_msg = C.verify_release_manifest(eff_lat, check_hashes=True)
            if not ok_lat:
                raise SystemExit(f"정적 빌드 실패: latest 매니페스트/SHA-256 무결성 검증 실패 ({lat_msg})")
        else:
            lat_rid = None
        rel_dir = C.active_release_dir()
        ok_man, man_rid, man_msg = C.verify_release_manifest(rel_dir, check_hashes=True)
        if not ok_man:
            raise SystemExit(f"정적 빌드 실패: 릴리스 매니페스트/SHA-256 무결성 검증 실패 ({man_msg})")
        if lat_rid is not None and man_rid is not None and lat_rid != man_rid:
            raise SystemExit(f"정적 빌드 실패: latest 세대({lat_rid}) != 활성 릴리스 세대({man_rid})")
        snap_strict = C.load_snapshot_strict()
        if snap_strict is None:
            raise SystemExit("정적 빌드 실패: 활성 스냅샷 엄격 세대·메타 검증 실패")
        snap_meta = snap_strict.get("meta") or {}
        expected_run_id = snap_meta.get("run_id")
        raw_exp_tag = snap_meta.get("release_tag")
        if not isinstance(raw_exp_tag, str) or not raw_exp_tag or raw_exp_tag != raw_exp_tag.strip() or not C._REL_TAG_RE.match(raw_exp_tag):
            raise SystemExit(f"정적 빌드 실패: snapshot.meta.release_tag 형식/공백 오류 ({raw_exp_tag!r})")
        expected_rel_tag = raw_exp_tag
        expected_analyzed = int(snap_meta.get("analyzed_count") or 0)
        if man_rid is not None and expected_run_id != man_rid:
            raise SystemExit(
                f"정적 빌드 실패: 매니페스트 세대({man_rid}) != 스냅샷 세대({expected_run_id})"
            )

        client = A.app.test_client()
        if STAGING.exists():
            shutil.rmtree(STAGING)
        STAGING.mkdir(parents=True)

        csp = None
        for route, filename in ROUTES.items():
            resp = client.get(route)
            if resp.status_code != 200:
                raise SystemExit(f"{route} -> HTTP {resp.status_code}")
            csp = csp or resp.headers["Content-Security-Policy"]
            (STAGING / filename).write_bytes(resp.data)

        r404 = client.get("/__not_found__")
        if r404.status_code != 404:
            raise SystemExit(f"404 page returned {r404.status_code}")
        (STAGING / "404.html").write_bytes(r404.data)

        # Core API JSON exports
        api_dir = STAGING / "api"
        api_dir.mkdir()
        for name in API_EXPORTS:
            r = client.get(f"/api/{name}")
            if r.status_code != 200:
                raise SystemExit(f"/api/{name} -> HTTP {r.status_code}")
            if name == "release.json":
                rel_obj = json.loads(r.data.decode("utf-8"))
                if rel_obj.get("run_id") != expected_run_id:
                    raise SystemExit(
                        f"정적 빌드 실패: release.json run_id({rel_obj.get('run_id')}) != snapshot run_id({expected_run_id})"
                    )
                base_sha = _git_head_sha()
                if base_sha:
                    rel_obj["base_commit"] = base_sha
                (api_dir / name).write_text(
                    json.dumps(rel_obj, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8",
                )
            else:
                (api_dir / name).write_bytes(r.data)

        # P0-7 & R11 P0-1: Export & STRICTLY validate ALL 64 stock detail shards (00..63), exact code-set, bucket placement, AND release_tag!
        src_details = rel_dir / "details"
        if not src_details.is_dir():
            raise SystemExit(f"정적 빌드 실패: 상세 샤드 디렉터리 없음 ({src_details})")
        dst_details = api_dir / "details"
        dst_details.mkdir()
        stocks_payload = json.loads((api_dir / "stocks.json").read_text(encoding="utf-8"))
        raw_st_tag = stocks_payload.get("release_tag")
        if not isinstance(raw_st_tag, str) or raw_st_tag != expected_rel_tag:
            raise SystemExit(
                f"정적 빌드 실패: stocks.json 세대 태그 불일치/공백 ({raw_st_tag!r} != {expected_rel_tag!r})"
            )
        stocks_items = stocks_payload.get("items")
        if not isinstance(stocks_items, list) or len(stocks_items) != expected_analyzed:
            raise SystemExit(
                f"정적 빌드 실패: stocks.json 항목 수({len(stocks_items) if isinstance(stocks_items, list) else -1}) != analyzed_count({expected_analyzed})"
            )
        if type(stocks_payload.get("count")) is not int or stocks_payload.get("count") != expected_analyzed:
            raise SystemExit(
                f"정적 빌드 실패: stocks.json count({stocks_payload.get('count')!r}) != analyzed_count({expected_analyzed})"
            )
        expected_codes: set[str] = set()
        for it in stocks_items:
            raw_cd_it = it.get("code") if isinstance(it, dict) else None
            if not isinstance(raw_cd_it, str) or not raw_cd_it or raw_cd_it != raw_cd_it.strip() or raw_cd_it in expected_codes:
                raise SystemExit(f"정적 빌드 실패: stocks.json 코드 누락/공백/중복 ({raw_cd_it!r})")
            expected_codes.add(raw_cd_it)

        featured_payload = json.loads((api_dir / "featured_details.json").read_text(encoding="utf-8"))
        if isinstance(featured_payload, dict):
            for f_code, f_obj in featured_payload.items():
                raw_f_tag = f_obj.get("release_tag") if isinstance(f_obj, dict) else None
                if not isinstance(raw_f_tag, str) or raw_f_tag != expected_rel_tag:
                    raise SystemExit(
                        f"정적 빌드 실패: featured_details({f_code}) 세대 태그 불일치/공백 ({raw_f_tag!r} != {expected_rel_tag!r})"
                    )

        shard_codes: set[str] = set()

        def _detail_bucket(code_str: str) -> str:
            acc = sum((idx + 1) * ord(ch) for idx, ch in enumerate(code_str)) % 64
            return f"{acc:02d}"

        for b_idx in range(64):
            bkey = f"{b_idx:02d}"
            bname = f"{bkey}.json"
            shard_file = src_details / bname
            if not shard_file.exists():
                raise SystemExit(f"정적 빌드 실패: 필수 상세 샤드 누락 details/{bname}")
            shutil.copy2(shard_file, dst_details / bname)
            sdata = json.loads(shard_file.read_text(encoding="utf-8"))
            if not isinstance(sdata, dict):
                raise SystemExit(f"정적 빌드 실패: 상세 샤드 형식 오류 details/{bname}")
            for code_k, detail_v in sdata.items():
                exp_bkt = _detail_bucket(str(code_k))
                if exp_bkt != bkey:
                    raise SystemExit(f"정적 빌드 실패: 샤드 버킷 위치 불일치 code={code_k} actual={bkey} expected={exp_bkt}")
                if isinstance(detail_v, dict) and detail_v.get("code") and str(detail_v["code"]) != str(code_k):
                    raise SystemExit(f"정적 빌드 실패: 샤드 내부 코드 불일치 key={code_k} body={detail_v.get('code')}")
                raw_d_tag = detail_v.get("release_tag") if isinstance(detail_v, dict) else None
                if not isinstance(raw_d_tag, str) or raw_d_tag != expected_rel_tag:
                    raise SystemExit(
                        f"정적 빌드 실패: 상세 샤드({bname}/{code_k}) 세대 태그 불일치/공백 ({raw_d_tag!r} != {expected_rel_tag!r})"
                    )
            dup = shard_codes.intersection(sdata.keys())
            if dup:
                raise SystemExit(f"정적 빌드 실패: 상세 샤드 코드 중복 {sorted(dup)[:5]}")
            shard_codes.update(sdata.keys())
        if shard_codes != expected_codes:
            missing = sorted(expected_codes - shard_codes)[:5]
            extra = sorted(shard_codes - expected_codes)[:5]
            raise SystemExit(f"정적 빌드 실패: 샤드↔색인 코드 불일치 missing={missing} extra={extra}")

        # P0-6 & P0-7: Export date-bundled archive HTML (/comic/YYYY-MM-DD/index.html) & JSON (/api/briefing/YYYY-MM-DD.json)
        briefing_meta = C.load_briefing()
        archive = briefing_meta.get("archive") or []
        briefing_dir = api_dir / "briefing"
        briefing_dir.mkdir(exist_ok=True)
        for ar in archive:
            dt = str(ar.get("date", "")).strip()
            if not re.match(r"^\d{4}-\d{2}-\d{2}$", dt):
                continue
            r_html = client.get(f"/comic/{dt}/")
            if r_html.status_code == 200:
                day_page_dir = STAGING / "comic" / dt
                day_page_dir.mkdir(parents=True, exist_ok=True)
                (day_page_dir / "index.html").write_bytes(r_html.data)
            r_json = client.get(f"/api/briefing/{dt}.json")
            if r_json.status_code == 200:
                (briefing_dir / f"{dt}.json").write_bytes(r_json.data)

        (STAGING / "favicon.svg").write_bytes(client.get("/favicon.svg").data)
        shutil.copytree(STATIC, STAGING / "static")

        # P1-9: Whitelist ONLY public rendered comic sheet images (NEVER copy storyboard/codex_review/ready_for_codex/svg!)
        if COMICS_DIR.exists():
            dst_comics = STAGING / "comics"
            dst_comics.mkdir(exist_ok=True)
            for item in COMICS_DIR.iterdir():
                if not item.is_dir() or not re.match(r"^\d{4}-\d{2}-\d{2}$", item.name):
                    continue
                for ext in ("sheet.jpg", "sheet.jpeg", "sheet.png", "sheet.webp"):
                    src_img = item / ext
                    if src_img.exists():
                        (dst_comics / item.name).mkdir(parents=True, exist_ok=True)
                        shutil.copy2(src_img, dst_comics / item.name / ext)

        # ── US Market Desk (/us/* + /api/us/* + STRICT manifest/64-shard/precision/pinning validation + /us/comics/*) ──
        us_has_rel = UC.has_release_artifacts()
        us_rel_dir = UC.active_release_dir()
        if us_has_rel:
            if (UC.DATA_DIR / ".release_promoting").exists():
                raise SystemExit("정적 빌드 실패: 미장 릴리스 승격 진행 중(.release_promoting)으로 빌드 중단")
            ok_uman, us_man_rid, us_man_msg = UC.verify_release_manifest(us_rel_dir, check_hashes=True)
            if not ok_uman:
                raise SystemExit(f"정적 빌드 실패: 미장 릴리스 매니페스트/SHA-256 무결성 검증 실패 ({us_man_msg})")
            us_snap_strict = UC.load_snapshot(rel_dir=us_rel_dir)
            us_smeta = us_snap_strict.get("meta") or {}
            us_exp_rid = us_smeta.get("run_id")
            us_exp_tag = us_smeta.get("release_tag")
            if us_man_rid is not None and us_exp_rid != us_man_rid:
                raise SystemExit(f"정적 빌드 실패: 미장 매니페스트 세대({us_man_rid}) != 스냅샷 세대({us_exp_rid})")
            if not isinstance(us_exp_tag, str) or not us_exp_tag or us_exp_tag != us_exp_tag.strip() or not UC._REL_TAG_RE.match(us_exp_tag):
                raise SystemExit(f"정적 빌드 실패: 미장 snapshot.meta.release_tag 오류 ({us_exp_tag!r})")
            us_exp_analyzed = int(us_smeta.get("analyzed_count") or 0)
            if us_exp_analyzed <= 0:
                raise SystemExit(f"정적 빌드 실패: 미장 analyzed_count 비정상 ({us_exp_analyzed})")

        # P0-G: Pin ONE immutable US release directory across ALL Flask HTML + API exports + shard validations!
        with UC.pin_release_dir(us_rel_dir):
            for us_route, us_rel_out in US_ROUTES.items():
                r_us = client.get(us_route)
                if r_us.status_code != 200:
                    raise SystemExit(f"{us_route} -> HTTP {r_us.status_code}")
                out_p = STAGING / us_rel_out
                out_p.parent.mkdir(parents=True, exist_ok=True)
                out_p.write_bytes(r_us.data)

            us_api_dir = api_dir / "us"
            us_api_dir.mkdir(parents=True, exist_ok=True)
            for name in API_EXPORTS:
                r_uapi = client.get(f"/api/us/{name}")
                if r_uapi.status_code != 200:
                    raise SystemExit(f"/api/us/{name} -> HTTP {r_uapi.status_code}")
                if name == "release.json" and us_has_rel:
                    u_rel_obj = json.loads(r_uapi.data.decode("utf-8"))
                    if u_rel_obj.get("run_id") != us_exp_rid:
                        raise SystemExit(
                            f"정적 빌드 실패: 미장 release.json run_id({u_rel_obj.get('run_id')}) != snapshot({us_exp_rid})"
                        )
                    base_sha = _git_head_sha()
                    if base_sha:
                        u_rel_obj["base_commit"] = base_sha
                    (us_api_dir / name).write_bytes(
                        (json.dumps(u_rel_obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
                    )
                else:
                    (us_api_dir / name).write_bytes(r_uapi.data)

            us_src_details = us_rel_dir / "details"
            us_dst_details = us_api_dir / "details"
            us_dst_details.mkdir(parents=True, exist_ok=True)
            if us_has_rel:
                if not us_src_details.is_dir():
                    raise SystemExit(f"정적 빌드 실패: 미장 상세 샤드 디렉터리 없음 ({us_src_details})")
                us_st_payload = json.loads((us_api_dir / "stocks.json").read_text(encoding="utf-8"))
                if us_st_payload.get("release_tag") != us_exp_tag:
                    raise SystemExit(f"정적 빌드 실패: 미장 stocks.json 세대 태그 불일치 ({us_st_payload.get('release_tag')!r} != {us_exp_tag!r})")
                us_st_items = us_st_payload.get("items")
                if not isinstance(us_st_items, list) or len(us_st_items) != us_exp_analyzed or us_st_payload.get("count") != us_exp_analyzed:
                    raise SystemExit(f"정적 빌드 실패: 미장 stocks.json 종목 수 불일치 ({len(us_st_items) if isinstance(us_st_items, list) else -1} != {us_exp_analyzed})")
                us_idx_close: dict[str, float] = {}
                for it in us_st_items:
                    cd_u = it.get("code") if isinstance(it, dict) else None
                    cl_u = it.get("close") if isinstance(it, dict) else None
                    if not isinstance(cd_u, str) or not cd_u or cd_u != cd_u.strip() or cd_u in us_idx_close:
                        raise SystemExit(f"정적 빌드 실패: 미장 stocks.json 코드 누락/공백/중복 ({cd_u!r})")
                    if cl_u is None or not math.isfinite(float(cl_u)) or float(cl_u) <= 0:
                        raise SystemExit(f"정적 빌드 실패: 미장 stocks.json 종가 비정상 ({cd_u}: {cl_u!r})")
                    us_idx_close[cd_u] = float(cl_u)
                us_exp_codes = set(us_idx_close.keys())

                us_feat_payload = json.loads((us_api_dir / "featured_details.json").read_text(encoding="utf-8"))
                if not isinstance(us_feat_payload, dict):
                    raise SystemExit("정적 빌드 실패: 미장 featured_details.json 형식 오류")
                for fc_u, fo_u in us_feat_payload.items():
                    if not isinstance(fo_u, dict):
                        raise SystemExit(f"정적 빌드 실패: 미장 featured_details({fc_u}) 객체 비정상")
                    ft_u = fo_u.get("release_tag")
                    if ft_u != us_exp_tag:
                        raise SystemExit(f"정적 빌드 실패: 미장 featured_details({fc_u}) 세대 태그 불일치 ({ft_u!r} != {us_exp_tag!r})")

                us_shard_codes: set[str] = set()
                for b_idx in range(64):
                    bkey = f"{b_idx:02d}"
                    bname = f"{bkey}.json"
                    sf = us_src_details / bname
                    if not sf.exists():
                        raise SystemExit(f"정적 빌드 실패: 미장 필수 상세 샤드 누락 details/{bname}")
                    shutil.copy2(sf, us_dst_details / bname)
                    sdata_u = json.loads(sf.read_text(encoding="utf-8"))
                    if not isinstance(sdata_u, dict):
                        raise SystemExit(f"정적 빌드 실패: 미장 샤드 형식 오류 details/{bname}")
                    for ck_u, dv_u in sdata_u.items():
                        if _detail_bucket(str(ck_u)) != bkey:
                            raise SystemExit(f"정적 빌드 실패: 미장 샤드 버킷 불일치 code={ck_u} actual={bkey}")
                        if not isinstance(dv_u, dict):
                            raise SystemExit(f"정적 빌드 실패: 미장 샤드({bname}/{ck_u}) 상세 객체 null/비정상")
                        if dv_u.get("code") and str(dv_u["code"]) != str(ck_u):
                            raise SystemExit(f"정적 빌드 실패: 미장 샤드 코드 불일치 key={ck_u} body={dv_u.get('code')}")
                        if dv_u.get("release_tag") != us_exp_tag:
                            raise SystemExit(f"정적 빌드 실패: 미장 샤드({bname}/{ck_u}) 세대 태그 불일치")
                        cl_u = dv_u.get("close")
                        if cl_u is None or not math.isfinite(float(cl_u)) or float(cl_u) <= 0:
                            raise SystemExit(f"정적 빌드 실패: 미장 상세 종가 누락/0 이하 ({ck_u}: {cl_u!r})")
                        ch_u = dv_u.get("chart")
                        if not isinstance(ch_u, list) or len(ch_u) == 0:
                            raise SystemExit(f"정적 빌드 실패: 미장 상세 차트 비어 있음 ({ck_u})")
                        lc_u = ch_u[-1].get("c") if isinstance(ch_u[-1], dict) else None
                        if lc_u is None or not math.isfinite(float(lc_u)) or float(lc_u) <= 0 or abs(float(lc_u) - float(cl_u)) > 1e-6:
                            raise SystemExit(f"정적 빌드 실패: 미장 차트 종가 정밀도 불일치 ({ck_u}: close={cl_u}, chart={lc_u})")
                        if ck_u in us_idx_close and abs(us_idx_close[ck_u] - float(cl_u)) > 1e-6:
                            raise SystemExit(f"정적 빌드 실패: 미장 색인↔샤드 종가 불일치 ({ck_u}: idx={us_idx_close[ck_u]}, shard={cl_u})")
                        if ck_u in us_feat_payload:
                            # P0-G: Enforce 100% equality between featured_details and detail shard (blocks empty chart / mutated close!)
                            if us_feat_payload[ck_u] != dv_u:
                                raise SystemExit(f"정적 빌드 실패: 미장 대표상세↔샤드 불일치 ({ck_u})")
                    dup_u = us_shard_codes.intersection(sdata_u.keys())
                    if dup_u:
                        raise SystemExit(f"정적 빌드 실패: 미장 샤드 코드 중복 {sorted(dup_u)[:5]}")
                    us_shard_codes.update(sdata_u.keys())
                if us_shard_codes != us_exp_codes:
                    raise SystemExit(
                        f"정적 빌드 실패: 미장 샤드↔색인 코드 불일치 missing={sorted(us_exp_codes - us_shard_codes)[:5]}"
                    )
                extra_feat_u = set(us_feat_payload.keys()) - us_shard_codes
                if extra_feat_u:
                    raise SystemExit(f"정적 빌드 실패: 미장 샤드에 없는 대표상세 코드 {sorted(extra_feat_u)[:5]}")

            us_brief_meta = UC.load_briefing() or {}
            us_archive = us_brief_meta.get("archive") or []
            us_brief_dir = us_api_dir / "briefing"
            us_brief_dir.mkdir(exist_ok=True)
            # P1-10: Export active briefing date JSON even if today's US comic is not published yet
            us_dates_to_export: set[str] = set()
            act_ud = str(us_brief_meta.get("date") or "").strip()
            if re.match(r"^\d{4}-\d{2}-\d{2}$", act_ud):
                us_dates_to_export.add(act_ud)
            for ar in us_archive:
                dt = str(ar.get("date", "")).strip()
                if re.match(r"^\d{4}-\d{2}-\d{2}$", dt):
                    us_dates_to_export.add(dt)
            for dt in sorted(us_dates_to_export):
                r_uh = client.get(f"/us/comic/{dt}/")
                if r_uh.status_code == 200:
                    dp = STAGING / "us" / "comic" / dt
                    dp.mkdir(parents=True, exist_ok=True)
                    (dp / "index.html").write_bytes(r_uh.data)
                r_uj = client.get(f"/api/us/briefing/{dt}.json")
                if r_uj.status_code == 200:
                    (us_brief_dir / f"{dt}.json").write_bytes(r_uj.data)

        if US_COMICS_DIR.exists():
            dst_us_comics = STAGING / "us" / "comics"
            dst_us_comics.mkdir(parents=True, exist_ok=True)
            for item in US_COMICS_DIR.iterdir():
                if not item.is_dir() or not re.match(r"^\d{4}-\d{2}-\d{2}$", item.name):
                    continue
                for ext in ("sheet.jpg", "sheet.jpeg", "sheet.png", "sheet.webp"):
                    src_img = item / ext
                    if src_img.exists():
                        (dst_us_comics / item.name).mkdir(parents=True, exist_ok=True)
                        shutil.copy2(src_img, dst_us_comics / item.name / ext)

        # ── Seoul & Gyeonggi Real Estate Desk (/re/* + /api/re/* + 16 shards + /re/comics/*) ──
        # R8-P1-03: 릴리스 승격(promote_release)과 정적 빌드·DIST 최종 교체 간 공통 배타 잠금 유지!
        pub_acquired = re_pub_stack.enter_context(
            re_db.release_publish_lock(lock_path=RC.DATA_DIR / "release_publish.lock", blocking=False)
        )
        if not pub_acquired:
            raise SystemExit("정적 빌드 실패: 부동산 릴리스 승격과 잠금 경합(release_publish.lock) — 승격 완료 후 재실행 필요")

        re_has_rel = RC.has_release_artifacts()
        re_rel_dir = RC.active_release_dir()
        if not re_has_rel:
            raise SystemExit("정적 빌드 실패: 부동산 활성 릴리스(current_release.json / latest/release.json)가 없습니다")
        if (RC.DATA_DIR / ".release_promoting").exists():
            raise SystemExit("정적 빌드 실패: 부동산 릴리스 승격 진행 중(.release_promoting)")
        # R8-P0-01 + R8-P1-04: 20개 릴리스 파일을 단일 바이트 읽기로 검증하고, Git 추적 comic_checksums까지 함께 대조!
        re_bundle, re_bun_err = RC.load_verified_release_bundle(re_rel_dir, check_pointer=True, check_comics=True)
        if re_bundle is None:
            raise SystemExit(f"정적 빌드 실패: 부동산 릴리스 매니페스트/SHA-256/논리/시트 검증 실패 ({re_bun_err})")

        # R2-P1-03 + R8-P1-04: 검증 완료된 단일 읽기 매니페스트·날짜·만화 시트(dt <= as_of_date)를 선스냅샷!
        src_re_man_pre = re_bundle["manifest"]
        re_man_rid = src_re_man_pre["run_id"]
        re_as_of_pre = str(src_re_man_pre.get("as_of_date") or "").strip()

        def _snapshot_re_comics(max_date: str) -> dict[tuple[str, str], tuple[bytes, str, int]]:
            snap_map: dict[tuple[str, str], tuple[bytes, str, int]] = {}
            if not RE_COMICS_DIR.exists():
                return snap_map
            for item in sorted(RE_COMICS_DIR.iterdir()):
                if not item.is_dir() or not RC.is_valid_calendar_date(item.name):
                    continue
                if max_date and item.name > max_date:
                    continue
                for ext in ("sheet.jpg", "sheet.jpeg", "sheet.png", "sheet.webp"):
                    src_img = item / ext
                    if src_img.is_file():
                        raw_b = src_img.read_bytes()
                        snap_map[(item.name, ext)] = (raw_b, hashlib.sha256(raw_b).hexdigest(), int(src_img.stat().st_mtime))
            return snap_map

        pre_comic_snap = _snapshot_re_comics(re_as_of_pre)

        def _verify_comic_snap_against_confirmed(snap_map: dict[tuple[str, str], tuple[bytes, str, int]]) -> None:
            """R2-P1-03 + R8-P1-04: Git 추적 release.json[comic_checksums] 필수 양방향 대조 + 로컬 ready/동기화 시트 교차 검증!"""
            exp_brief_sha = str((src_re_man_pre.get("checksums") or {}).get("briefing.json") or "").strip().lower()
            man_cc = src_re_man_pre.get("comic_checksums")
            if not isinstance(man_cc, dict):
                raise SystemExit("정적 빌드 실패: 부동산 릴리스 매니페스트에 확정 만화 시트 해시(comic_checksums) 누락")
            # 1) Git 추적 매니페스트에 선언된 모든 확정 시트가 존재하고 해시가 일치해야 함 (누락·변조 원천 차단!)
            for exp_dt, exp_meta in man_cc.items():
                if not isinstance(exp_meta, dict):
                    raise SystemExit(f"정적 빌드 실패: 매니페스트 comic_checksums({exp_dt}) 형식 오류")
                exp_file = str(exp_meta.get("file") or "")
                exp_csha = str(exp_meta.get("sha256") or "").strip().lower()
                snap_entry = snap_map.get((exp_dt, exp_file))
                if snap_entry is None:
                    raise SystemExit(f"정적 빌드 실패: 매니페스트 확정 만화 시트 누락({exp_dt}/{exp_file})")
                if snap_entry[1].lower() != exp_csha:
                    raise SystemExit(
                        f"정적 빌드 실패: 만화 시트({exp_dt}/{exp_file}) 해시({snap_entry[1][:12]}) != 매니페스트 확정 해시({exp_csha[:12]})"
                    )
            # 2) 스냅샷에 포함된 모든 시트가 매니페스트에 선언·일치해야 함 (미등록 시트 혼입 차단!) + 로컬 ready·동기화 파일 교차 검증!
            for (c_dt, c_ext), (_raw_b, c_sha, _mt) in snap_map.items():
                exp_meta = man_cc.get(c_dt)
                if not isinstance(exp_meta, dict) or exp_meta.get("file") != c_ext or str(exp_meta.get("sha256") or "").lower() != c_sha.lower():
                    raise SystemExit(
                        f"정적 빌드 실패: 만화 시트({c_dt}/{c_ext}) 해시({c_sha[:12]})가 매니페스트 확정 해시와 불일치 또는 미등록"
                    )
                c_dir = RE_COMICS_DIR / c_dt
                ready_p = c_dir / "ready_for_codex.json"
                if ready_p.is_file():
                    try:
                        r_obj = json.loads(ready_p.read_text(encoding="utf-8-sig"))
                    except Exception as exc:
                        raise SystemExit(f"정적 빌드 실패: 부동산 ready_for_codex.json({c_dt}) 파싱 오류: {exc}")
                    if not isinstance(r_obj, dict):
                        raise SystemExit(f"정적 빌드 실패: 부동산 ready_for_codex.json({c_dt}) 형식 오류")
                    r_csha = str(r_obj.get("comic_sha256") or "").strip().lower()
                    if r_csha and r_csha != c_sha:
                        raise SystemExit(
                            f"정적 빌드 실패: 만화 시트({c_dt}/{c_ext}) 해시({c_sha[:12]}) != 확정 ready 해시({r_csha[:12]})"
                        )
                    if c_dt == re_as_of_pre:
                        if r_obj.get("run_id") != re_man_rid:
                            raise SystemExit(
                                f"정적 빌드 실패: 확정 ready run_id({r_obj.get('run_id')}) != 활성 릴리스({re_man_rid})"
                            )
                        r_bsha = str(r_obj.get("briefing_sha256") or "").strip().lower()
                        if exp_brief_sha and r_bsha and r_bsha != exp_brief_sha:
                            raise SystemExit(
                                f"정적 빌드 실패: 확정 ready briefing 해시({r_bsha[:12]}) != 활성 매니페스트({exp_brief_sha[:12]})"
                            )
                alt_p = c_dir / f"{c_dt}_6cut_comic.jpg"
                if alt_p.is_file():
                    alt_sha = hashlib.sha256(alt_p.read_bytes()).hexdigest().lower()
                    if alt_sha != c_sha:
                        raise SystemExit(
                            f"정적 빌드 실패: 만화 시트({c_dt}/{c_ext}) 해시({c_sha[:12]}) != 확정 만화({alt_p.name}) 해시({alt_sha[:12]})"
                        )

        _verify_comic_snap_against_confirmed(pre_comic_snap)

        # R8-P0-01: 단일 읽기 검증 번들(re_bundle)을 고정하여 디스크 재읽기·검증 후 재오염(TOCTOU)을 원천 차단!
        with RC.pin_verified_bundle(re_rel_dir, re_bundle):
            for re_route, re_rel_out in RE_ROUTES.items():
                r_re = client.get(re_route)
                if r_re.status_code != 200:
                    raise SystemExit(f"{re_route} -> HTTP {r_re.status_code}")
                out_p = STAGING / re_rel_out
                out_p.parent.mkdir(parents=True, exist_ok=True)
                out_p.write_bytes(r_re.data)

            re_api_dir = api_dir / "re"
            re_api_dir.mkdir(parents=True, exist_ok=True)
            pub_checksums: dict[str, str] = {}
            for name in ("snapshot.json", "regions.json", "briefing.json"):
                r_rapi = client.get(f"/api/re/{name}")
                if r_rapi.status_code != 200:
                    raise SystemExit(f"/api/re/{name} -> HTTP {r_rapi.status_code}")
                norm_bytes = A._re_canonical_json_bytes(json.loads(r_rapi.data.decode("utf-8")))
                (re_api_dir / name).write_bytes(norm_bytes)
                pub_checksums[name] = hashlib.sha256(norm_bytes).hexdigest()

            re_dst_details = re_api_dir / "details"
            re_dst_details.mkdir(parents=True, exist_ok=True)
            pub_shard_checksums: dict[str, str] = {}
            for b_idx in range(16):
                bk = f"{b_idx:02d}"
                bname = f"{bk}.json"
                shard_obj = re_bundle["shards"].get(bk)
                if not isinstance(shard_obj, dict):
                    raise SystemExit(f"정적 빌드 실패: 부동산 검증 샤드 누락 details/{bname}")
                shard_bytes = A._re_canonical_json_bytes(shard_obj)
                (re_dst_details / bname).write_bytes(shard_bytes)
                pub_shard_checksums[bk] = hashlib.sha256(shard_bytes).hexdigest()

            # P1-13 + R8-P0-01: 검증된 메모리 번들에서만 공개 배포 전용 매니페스트(dist/api/re/release.json) 생성!
            pub_re_man = {
                "run_id": src_re_man_pre.get("run_id"),
                "as_of_date": src_re_man_pre.get("as_of_date"),
                "release_tag": src_re_man_pre.get("release_tag"),
                "region_count": src_re_man_pre.get("region_count"),
                "generated_at": src_re_man_pre.get("generated_at"),
                "checksums": pub_checksums,
                "shard_checksums": pub_shard_checksums,
                "comic_checksums": src_re_man_pre.get("comic_checksums") or {},
            }
            base_sha = _git_head_sha()
            if base_sha:
                pub_re_man["base_commit"] = base_sha
            (re_api_dir / "release.json").write_bytes(
                (json.dumps(pub_re_man, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
            )

            re_brief = RC.load_briefing(rel_dir=re_rel_dir) or {}
            re_archive = re_brief.get("archive") or []
            re_brief_dir = re_api_dir / "briefing"
            re_brief_dir.mkdir(exist_ok=True)
            for ar in re_archive:
                dt = str(ar.get("date", "")).strip()
                if not RC.is_valid_calendar_date(dt) or (re_as_of_pre and dt > re_as_of_pre):
                    continue
                r_rh = client.get(f"/re/comic/{dt}/")
                if r_rh.status_code == 200:
                    dp = STAGING / "re" / "comic" / dt
                    dp.mkdir(parents=True, exist_ok=True)
                    (dp / "index.html").write_bytes(r_rh.data)
                r_rj = client.get(f"/api/re/briefing/{dt}.json")
                if r_rj.status_code == 200:
                    (re_brief_dir / f"{dt}.json").write_bytes(r_rj.data)

            # R2-P1-04 (R5): 정적 빌드 중 날짜별 당일 브리핑과 최신 브리핑의 동일 세대 바이트 일치 검증!
            re_as_of = str(src_re_man_pre.get("as_of_date") or "").strip()
            re_dated_b = re_brief_dir / f"{re_as_of}.json"
            if re_dated_b.is_file():
                dated_sha = hashlib.sha256(re_dated_b.read_bytes()).hexdigest()
                if dated_sha != pub_checksums.get("briefing.json"):
                    raise SystemExit(
                        f"정적 빌드 실패: 부동산 당일 브리핑({re_as_of})과 briefing.json 세대 불일치 "
                        f"({dated_sha[:12]} != {str(pub_checksums.get('briefing.json'))[:12]})"
                    )

        # 선스냅샷된 만화 시트 바이트만 복사 (dt > re_as_of_pre 미래 날짜 혼입 차단!)
        if pre_comic_snap:
            dst_re_comics = STAGING / "re" / "comics"
            dst_re_comics.mkdir(parents=True, exist_ok=True)
            for (dt, ext), (raw_b, _sha, _mt) in pre_comic_snap.items():
                (dst_re_comics / dt).mkdir(parents=True, exist_ok=True)
                (dst_re_comics / dt / ext).write_bytes(raw_b)

        # R2-P1-03 + R8-P0-01: 빌드 도중 동시 승격·시트 교체·릴리스 파일 사후 변조 감지 시 즉시 중단!
        def _assert_re_freeze_consistent() -> None:
            if (RC.DATA_DIR / ".release_promoting").exists():
                raise SystemExit("정적 빌드 실패: 빌드 종료 시점 부동산 승격 미완료(.release_promoting)")
            post_ptr = RC._load_json(RC.DATA_DIR / "current_release.json", None)
            post_lat = RC._load_json(RC.LATEST_DIR / "release.json", None)
            if isinstance(post_ptr, dict) and post_ptr.get("run_id") != re_man_rid:
                raise SystemExit(
                    f"정적 빌드 실패: 빌드 도중 부동산 활성 포인터 세대 변경 감지 ({re_man_rid} -> {post_ptr.get('run_id')})"
                )
            if isinstance(post_lat, dict) and post_lat.get("run_id") != re_man_rid:
                raise SystemExit(
                    f"정적 빌드 실패: 빌드 도중 부동산 latest 릴리스 세대 변경 감지 ({re_man_rid} -> {post_lat.get('run_id')})"
                )
            for rel_name, exp_sha in re_bundle["file_sha256"].items():
                fp = re_rel_dir / rel_name
                cur_b = RC._safe_read_bytes(fp)
                if cur_b is None or hashlib.sha256(cur_b).hexdigest() != exp_sha:
                    raise SystemExit(
                        f"정적 빌드 실패: 검증 이후 부동산 릴리스 파일 변조/소실 감지 ({rel_name}) — 배포 차단"
                    )
            post_comic_snap = _snapshot_re_comics(re_as_of_pre)
            if {k: (v[1], v[2]) for k, v in post_comic_snap.items()} != {k: (v[1], v[2]) for k, v in pre_comic_snap.items()}:
                raise SystemExit("정적 빌드 실패: 빌드 도중 부동산 만화 시트 변경 감지 — 세대 혼합 방지를 위해 중단")
            _verify_comic_snap_against_confirmed(post_comic_snap)

        _assert_re_freeze_consistent()

        # R2-P1-12: RE 공개 브리핑 JSON AND 최종 RE HTML 개인정보·내부메타 독립 전수 검증
        from re_desk.news_youtube import find_pii_leaks
        re_check_jsons = [re_api_dir / "briefing.json", re_api_dir / "snapshot.json"]
        if (re_api_dir / "briefing").is_dir():
            re_check_jsons.extend(sorted((re_api_dir / "briefing").glob("*.json")))
        for rj in re_check_jsons:
            if not rj.is_file():
                continue
            rtxt = rj.read_text(encoding="utf-8")
            for forbidden in ('"codex_review"', '"generator"', '"local_dir"', "C:\\Users\\", "G:\\내 드라이브"):
                if forbidden in rtxt:
                    raise SystemExit(f"RE 공개 JSON({rj.relative_to(STAGING)})에 내부 메타({forbidden}) 포함")
            rleaks = find_pii_leaks(json.loads(rtxt))
            if rleaks:
                raise SystemExit(f"RE 공개 JSON({rj.relative_to(STAGING)})에 개인정보/안전위반 패턴 검출: {rleaks[:3]}")

        re_html_root = STAGING / "re"
        if re_html_root.is_dir():
            for rh in sorted(re_html_root.rglob("*.html")):
                htxt = rh.read_text(encoding="utf-8")
                hleaks = find_pii_leaks(htxt)
                if hleaks:
                    raise SystemExit(f"RE 공개 HTML({rh.relative_to(STAGING)})에 개인정보/내부경로 패턴 검출: {hleaks[:3]}")

        (STAGING / "_headers").write_text(headers_file(csp or "default-src 'self'"), encoding="utf-8")
        (STAGING / "robots.txt").write_text(robots_file(), encoding="utf-8")

        # Security & integrity guards BEFORE swapping into dist/
        for html_file in STAGING.rglob("*.html"):
            txt = html_file.read_text(encoding="utf-8")
            if re.search(r"<script(?![^>]*\bsrc=)[^>]*>", txt, re.I):
                raise SystemExit(f"{html_file} 안에 인라인 <script>가 발견되었습니다 (CSP 위반)")
            if re.search(r"\son[a-z]{2,20}\s*=", txt, re.I):
                raise SystemExit(f"{html_file} 안에 인라인 이벤트 핸들러(on*=)가 발견되었습니다 (CSP 위반)")
            if "C:\\Users\\" in txt or "Codex 독립 교차검수" in txt:
                raise SystemExit(f"{html_file} 안에 내부 메타/로컬 경로가 포함되었습니다")

        for leaked in ("storyboard.json", "ready_for_codex.json"):
            if list(STAGING.rglob(leaked)):
                raise SystemExit(f"내부 파일 {leaked}이(가) 공개 산출물에 포함되었습니다")

        # Public briefing JSON leak, future-timestamp, & card-source consistency guards (KR + US)!
        briefing_jsons = [api_dir / "briefing.json", us_api_dir / "briefing.json"]
        if (api_dir / "briefing").is_dir():
            briefing_jsons.extend(sorted((api_dir / "briefing").glob("*.json")))
        if (us_api_dir / "briefing").is_dir():
            briefing_jsons.extend(sorted((us_api_dir / "briefing").glob("*.json")))
        for bjson in briefing_jsons:
            if not bjson.exists():
                continue
            btxt = bjson.read_text(encoding="utf-8")
            for forbidden in ('"codex_review"', '"generator"', '"revision"', '"local_dir"', "nano_banana", "C:\\Users\\"):
                if forbidden in btxt:
                    raise SystemExit(f"공개 브리핑 JSON({bjson.relative_to(STAGING)})에 내부 메타({forbidden})가 포함되었습니다")
            bobj = json.loads(btxt)
            ts_bad = news_youtube.validate_briefing_timestamps(bobj, tolerance_minutes=0)
            if ts_bad:
                raise SystemExit(f"공개 브리핑 JSON({bjson.relative_to(STAGING)})에 생성 시각 이후 미래 기사/영상 {len(ts_bad)}건 발견: {ts_bad[0]}")
            news_set = {str(n.get("url") or "").strip() for n in (bobj.get("news") or []) if n.get("url")}
            yt_set = {str(v.get("video_id") or "").strip() for v in (bobj.get("youtube") or []) if v.get("video_id")}
            for tp in bobj.get("hot_topics") or []:
                if not isinstance(tp.get("news_urls"), list) or not isinstance(tp.get("video_ids"), list):
                    raise SystemExit(f"카드({tp.get('topic')}) 출처 배열(news_urls/video_ids) 누락 ({bjson.relative_to(STAGING)})")
                missing_u = [u for u in tp["news_urls"] if str(u).strip() not in news_set]
                if missing_u or int(tp.get("news_count", -1)) != len(tp["news_urls"]):
                    raise SystemExit(f"카드({tp.get('topic')}) 뉴스 출처 불일치: count={tp.get('news_count')} urls={len(tp['news_urls'])} missing={missing_u[:2]}")
                missing_v = [v for v in tp["video_ids"] if str(v).strip() not in yt_set]
                if missing_v or int(tp.get("video_count", -1)) != len(tp["video_ids"]):
                    raise SystemExit(f"카드({tp.get('topic')}) 영상 출처 불일치: count={tp.get('video_count')} vids={len(tp['video_ids'])} missing={missing_v[:2]}")

        # R2-P1-03 (R7): 최종 DIST 교체 직전(_headers 등 완료 후) 한 번 더 세대·시트 일관성 재검증!
        _assert_re_freeze_consistent()

        # Atomic directory swap with Windows Defender retry guard AND guaranteed rollback on failure
        def _rename_retry(src: Path, dst: Path) -> None:
            for i in range(6):
                try:
                    src.rename(dst)
                    return
                except PermissionError:
                    if i == 5:
                        raise
                    time.sleep(0.25 * (i + 1))

        backup = HERE / f".dist_old_{os.getpid()}"
        if backup.exists():
            shutil.rmtree(backup)
        had_dist = DIST.exists()
        if had_dist:
            _rename_retry(DIST, backup)
        try:
            _rename_retry(STAGING, DIST)
        except Exception:
            # Rollback immediately so DIST never disappears if 2nd rename fails!
            if had_dist and backup.exists() and not DIST.exists():
                try:
                    _rename_retry(backup, DIST)
                except Exception:
                    pass
            raise
        if backup.exists():
            shutil.rmtree(backup, ignore_errors=True)

        files = [p for p in DIST.rglob("*") if p.is_file()]
        total_mb = sum(p.stat().st_size for p in files) / (1024 * 1024)
        if hasattr(sys.stdout, "reconfigure"):
            try:
                sys.stdout.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass
        print(f"dist/ 빌드 완료 - 파일 {len(files)}개, 총 {total_mb:.2f} MB")
        return DIST
    finally:
        re_pub_stack.close()
        A.app.config["STATIC_FREEZE"] = False
        if STAGING.exists():
            shutil.rmtree(STAGING, ignore_errors=True)


if __name__ == "__main__":
    build_dist()
