"""run_daily.py — 매일 09:00 KST 국장 전종목(3,000+) 수집 · 반등분석 · 뉴스/유튜브 브리핑 실행기.

사용법:
  python -m krx_desk.run_daily                 # 전체 파이프라인 실행 (증분 수집 -> 재무 -> 분석 -> 브리핑)
  python -m krx_desk.run_daily --freeze        # 완료 후 Cloudflare Pages용 정적 사이트(webapp/dist/)까지 빌드
  python -m krx_desk.run_daily --fast          # OHLCV 생략, 거시지표·뉴스·재분석만 빠르게 갱신
"""
from __future__ import annotations

import argparse
import hashlib
import json
import logging
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

from . import analyzer, collector, comic_pipeline, db, news_youtube
from .config import DATA_DIR, DB_PATH, LATEST_DIR, ROOT_DIR


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _rename_retry(src: Path, dst: Path) -> None:
    for i in range(6):
        try:
            src.rename(dst)
            return
        except PermissionError:
            if i == 5:
                raise
            time.sleep(0.25 * (i + 1))


def _promote_release(
    stage_dir: Path,
    latest_dir: Path,
    run_id: int,
    as_of_date: str,
    snapshot: dict | None = None,
    db_path: Path = DB_PATH,
) -> dict:
    """P0-3: 검증 완료된 불변 스테이징 릴리스(4대 JSON + 64개 샤드 전체 + 코드 일치 검증)를 원자 승격.

    - 파일별 덮어쓰기를 금지하고, 완성된 스테이징 본을 전수 검증(SHA-256 + 64샤드 코드셋 일치)한 뒤
      1) DB 랭킹 확정 커밋,
      2) 미러 디렉터리(.latest_staging) 전체 검증 후 롤백 보장 디렉터리 스왑 + 단일 current.json 포인터 기록.
    - 어느 단계에서 실패하더라도 기존 latest_dir 완성본이 100% 그대로 유지됩니다.
    """
    required = ("snapshot.json", "stocks_index.json", "featured_details.json", "briefing.json")
    checksums: dict[str, str] = {}
    for fname in required:
        p = stage_dir / fname
        if not p.exists() or p.stat().st_size < 10:
            raise RuntimeError(f"릴리스 검증 실패: 누락 또는 빈 파일 {fname}")
        checksums[fname] = _sha256_file(p)

    snap_check = json.loads((stage_dir / "snapshot.json").read_text(encoding="utf-8"))
    analyzed_cnt = int(snap_check.get("meta", {}).get("analyzed_count", 0))
    if analyzed_cnt <= 0:
        raise RuntimeError("릴리스 검증 실패: analyzed_count == 0")

    stocks_check = json.loads((stage_dir / "stocks_index.json").read_text(encoding="utf-8"))
    index_codes = {str(it.get("code", "")) for it in stocks_check.get("items", []) if it.get("code")}
    if len(index_codes) != analyzed_cnt:
        raise RuntimeError(f"릴리스 검증 실패: stocks_index({len(index_codes)}) != analyzed_count({analyzed_cnt})")

    # Verify ALL 64 deterministic detail shards (00..63) and exact code-set equality
    stage_details = stage_dir / "details"
    shard_codes: set[str] = set()
    shard_checksums: dict[str, str] = {}
    for b_idx in range(64):
        bname = f"{b_idx:02d}.json"
        sp = stage_details / bname
        if not sp.exists():
            raise RuntimeError(f"릴리스 검증 실패: 상세 샤드 누락 details/{bname}")
        shard_checksums[bname] = _sha256_file(sp)
        sdata = json.loads(sp.read_text(encoding="utf-8"))
        if not isinstance(sdata, dict):
            raise RuntimeError(f"릴리스 검증 실패: 상세 샤드 형식 오류 details/{bname}")
        dup = shard_codes.intersection(sdata.keys())
        if dup:
            raise RuntimeError(f"릴리스 검증 실패: 샤드 코드 중복 {sorted(dup)[:5]}")
        shard_codes.update(sdata.keys())

    if shard_codes != index_codes:
        missing = sorted(index_codes - shard_codes)[:5]
        extra = sorted(shard_codes - index_codes)[:5]
        raise RuntimeError(f"릴리스 검증 실패: 샤드↔색인 코드 불일치 missing={missing} extra={extra}")

    manifest = {
        "run_id": run_id,
        "release_dir": stage_dir.name,
        "as_of_date": as_of_date,
        "promoted_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "analyzed_count": analyzed_cnt,
        "shard_count": 64,
        "checksums": checksums,
        "shard_checksums": shard_checksums,
    }
    (stage_dir / "release.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Commit daily rankings ONLY AFTER staging & 64-shard integrity validation succeeds
    if snapshot and snapshot.get("tabs"):
        db.save_rankings(as_of_date, "top30", snapshot["tabs"].get("top30", []), db_path=db_path)
        db.save_rankings(as_of_date, "top100", snapshot["tabs"].get("top100", []), db_path=db_path)

    # Build a complete mirror directory next to latest_dir, then atomically swap with rollback guard
    parent = latest_dir.parent
    parent.mkdir(parents=True, exist_ok=True)
    mirror_dir = parent / f".{latest_dir.name}_staging_{run_id}"
    backup_dir = parent / f".{latest_dir.name}_backup_{run_id}"
    if mirror_dir.exists():
        shutil.rmtree(mirror_dir)
    if backup_dir.exists():
        shutil.rmtree(backup_dir)

    try:
        shutil.copytree(stage_dir, mirror_dir)
        # Write immutable release pointer inside the staged mirror so local readers pin one generation
        pointer = {
            "run_id": run_id,
            "release_dir": stage_dir.name,
            "as_of_date": as_of_date,
            "promoted_at": manifest["promoted_at"],
            "analyzed_count": analyzed_cnt,
        }
        (mirror_dir / "current.json").write_text(json.dumps(pointer, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        had_prev = latest_dir.exists()
        if had_prev:
            _rename_retry(latest_dir, backup_dir)
        try:
            _rename_retry(mirror_dir, latest_dir)
        except Exception:
            # Rollback: restore previous complete latest_dir immediately so readers never see a missing/mixed dir
            if had_prev and backup_dir.exists() and not latest_dir.exists():
                _rename_retry(backup_dir, latest_dir)
            raise
    finally:
        if mirror_dir.exists():
            shutil.rmtree(mirror_dir, ignore_errors=True)
        if backup_dir.exists() and latest_dir.exists():
            shutil.rmtree(backup_dir, ignore_errors=True)

    return manifest

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("krx_desk.run_daily")


def run_pipeline(
    fast: bool = False,
    ohlcv_workers: int = 24,
    fin_workers: int = 16,
    fin_max_candidates: int = 1200,
    freeze: bool = False,
    db_path: Path = DB_PATH,
) -> dict:
    t0 = time.time()
    db.init_db(db_path)
    lock_path = db.acquire_batch_lock()
    if lock_path is None:
        logger.warning("다른 배치 작업이 이미 실행 중입니다 (data/run_daily.lock 활성). 중복 실행 중단.")
        return {"status": "locked", "message": "이미 실행 중인 배치가 있습니다."}

    run_id = db.log_run_start(db_path)
    stage_dir = DATA_DIR / "releases" / f"run_{run_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    stage_dir.mkdir(parents=True, exist_ok=True)

    try:
        # 1. Universe (KOSPI + KOSDAQ + KONEX + ETF = ~4,400+ symbols)
        if not fast:
            logger.info("[1/5] KRX 전종목 유니버스(KOSPI·KOSDAQ·KONEX·ETF) 수집 중...")
            universe = collector.fetch_universe()
            db.upsert_symbols(universe, db_path)
            codes = [u["code"] for u in universe]
            corp_codes_by_mcap = [
                u["code"]
                for u in sorted(
                    [u for u in universe if not u["is_etf"]],
                    key=lambda x: x.get("market_cap", 0),
                    reverse=True,
                )
            ]

            # 2. Incremental 5Y OHLCV
            logger.info("[2/5] 전종목(%d개) 일봉 OHLCV 증분 수집 중...", len(codes))
            ohlcv_stats = collector.collect_ohlcv_incremental(
                codes,
                workers=ohlcv_workers,
                db_path=db_path,
                progress_cb=lambda done, total: logger.info("  OHLCV 진행: %d / %d", done, total),
            )
            logger.info("  OHLCV 통계: %s", ohlcv_stats)

            # 3. Smart Financials — P0-3: pre_snap runs PURELY IN MEMORY (write_outputs=False)
            logger.info("[3/5] 주요 기업 재무제표(4/4 기준) 캐시 기반 수집 중...")
            pre_snap = analyzer.run_full_analysis(macro_data=None, db_path=db_path, write_outputs=False)
            priority_codes: list[str] = []
            seen: set[str] = set()
            for tab_key in ("top100", "top30", "watch_candidates"):
                for item in pre_snap["tabs"].get(tab_key, []):
                    if item["code"] not in seen:
                        priority_codes.append(item["code"])
                        seen.add(item["code"])
            for code in corp_codes_by_mcap:
                if code not in seen:
                    priority_codes.append(code)
                    seen.add(code)
                if len(priority_codes) >= fin_max_candidates:
                    break
            fin_stats = collector.collect_financials_smart(
                priority_codes, max_age_days=14, workers=fin_workers, db_path=db_path
            )
            logger.info("  재무 수집 통계: %s", fin_stats)
        else:
            logger.info("[Fast 모드] 기존 SQLite 시세·재무 데이터로 빠른 재분석 진행")

        # 4. Macro indices + Market Breadth + Full Analysis written ONLY to stage_dir
        logger.info("[4/5] 국내·글로벌 지수/수급 수집 및 전종목 반등신호 최종 분석 중...")
        macro = collector.fetch_macro_and_breadth()
        snapshot = analyzer.run_full_analysis(
            macro_data=macro,
            db_path=db_path,
            write_outputs=True,
            output_dir=stage_dir,
            commit_rankings=False,
        )

        # 5. Morning News + YouTube Hot Briefing (preserve audited briefing ONLY if ALL hot topics are audited)
        logger.info("[5/5] 오늘 핫뉴스 · 경제 유튜브 수집 및 브리핑 정합성 검증 중...")
        briefing_path = LATEST_DIR / "briefing.json"
        prev_briefing = None
        if briefing_path.exists():
            try:
                prev_briefing = json.loads(briefing_path.read_text(encoding="utf-8-sig"))
            except Exception:
                prev_briefing = None

        as_of_date = snapshot.get("meta", {}).get("as_of_date", "")
        prev_topics = (prev_briefing or {}).get("hot_topics") or []
        prev_audited = bool(
            prev_briefing
            and len(prev_topics) > 0
            and all(bool(t.get("credibility")) for t in prev_topics)
            and prev_briefing.get("date") == as_of_date
        )

        if prev_audited and prev_briefing is not None:
            briefing = prev_briefing
            briefing["market_line"] = news_youtube._format_market_line(snapshot)
            briefing["market_flow"] = {
                "source": "네이버 금융 경유 KRX 시장 데이터 (m.stock.naver.com/api/index/*/integration)",
                "as_of_date": as_of_date,
                "updated_at": snapshot.get("macro", {}).get("updated_at", ""),
                "indices": [
                    {
                        "id": i["id"],
                        "name": i["name"],
                        "close": i.get("close"),
                        "change_pct": i.get("change_pct"),
                        "trade_date": i.get("trade_date", ""),
                        "observed_at": i.get("observed_at", ""),
                        "session": i.get("session", ""),
                    }
                    for i in snapshot.get("macro", {}).get("indices", [])
                ],
                "breadth_and_investor_flow_eok": snapshot.get("macro", {}).get("breadth", {}),
            }
            logger.info("기존 검수 완료 브리핑(%s) 및 렌더링 만화 보존", briefing.get("date"))
        else:
            briefing = news_youtube.collect_morning_briefing(snapshot=snapshot)
            storyboard = comic_pipeline.build_storyboard(briefing=briefing, snapshot=snapshot)
            manifest_path = comic_pipeline.save_storyboard(storyboard)
            api_manifest = comic_pipeline.try_generate_with_gemini_api(briefing["date"])
            if api_manifest:
                briefing["comic"] = api_manifest
            else:
                briefing["comic"] = json.loads(manifest_path.read_text(encoding="utf-8"))

        (stage_dir / "briefing.json").write_text(
            json.dumps(briefing, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

        # P0-3: Validate & promote full release atomically to data/latest/ (commits rankings only after validation)
        release_info = _promote_release(
            stage_dir,
            LATEST_DIR,
            run_id=run_id,
            as_of_date=as_of_date,
            snapshot=snapshot,
            db_path=db_path,
        )

        # Prune old release staging dirs (keep latest 5)
        rel_root = DATA_DIR / "releases"
        if rel_root.is_dir():
            old_dirs = sorted([p for p in rel_root.iterdir() if p.is_dir()], key=lambda p: p.stat().st_mtime, reverse=True)
            for old in old_dirs[5:]:
                shutil.rmtree(old, ignore_errors=True)

        if freeze:
            logger.info("Cloudflare Pages 정적 빌드(webapp/freeze.py) 실행 중...")
            subprocess.run([sys.executable, str(ROOT_DIR / "webapp" / "freeze.py")], check=True)

        elapsed = round(time.time() - t0, 1)
        meta = snapshot["meta"]
        msg = (
            f"완료 ({elapsed}s) — DB {meta['total_symbols_db']}개 중 {meta['analyzed_count']}개 분석, "
            f"5/5 충족 {meta['confirmed_5_5_count']}개, 뉴스 {len(briefing['news'])}건, 유튜브 {len(briefing['youtube'])}편"
        )
        db.log_run_finish(
            run_id,
            status="ok",
            symbols_count=meta["total_symbols_db"],
            analyzed_count=meta["analyzed_count"],
            message=msg,
            db_path=db_path,
        )
        logger.info(msg)
        return {"snapshot_meta": meta, "briefing_date": briefing["date"], "release": release_info, "elapsed_sec": elapsed}

    except Exception as exc:
        logger.exception("파이프라인 실행 오류: %s", exc)
        db.log_run_finish(run_id, status="error", message=str(exc), db_path=db_path)
        raise
    finally:
        db.release_batch_lock(lock_path)


def main() -> int:
    parser = argparse.ArgumentParser(description="KRX 전종목 반등신호 & 모닝 브리핑 배치 실행기")
    parser.add_argument("--fast", action="store_true", help="OHLCV 수집을 건너뛰고 거시지표·뉴스·재분석만 실행")
    parser.add_argument("--freeze", action="store_true", help="완료 후 Cloudflare Pages 정적 파일(webapp/dist/) 빌드")
    parser.add_argument("--fin-limit", type=int, default=1200, help="재무제표 우선 수집 최대 종목 수")
    parser.add_argument("--workers", type=int, default=24, help="OHLCV 병렬 워커 수")
    args = parser.parse_args()
    res = run_pipeline(
        fast=args.fast,
        ohlcv_workers=args.workers,
        fin_max_candidates=args.fin_limit,
        freeze=args.freeze,
    )
    if isinstance(res, dict) and res.get("status") == "locked":
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
