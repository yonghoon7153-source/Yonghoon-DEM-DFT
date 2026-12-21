"""run_daily.py — 미장 반등 데스크 원클릭 수집·분석·원자 승격 파이프라인 (독립 락·불변 릴리스)."""
from __future__ import annotations

import argparse
import hashlib
import json
import logging
import math
import os
import shutil
import sys
import time
import uuid
from datetime import datetime
from pathlib import Path

from . import analyzer, collector, db, news_youtube
from .config import COMICS_DIR, DATA_DIR, DB_PATH, LATEST_DIR, RELEASES_DIR, ensure_dirs

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("us_desk.run_daily")

LOCK_PATH = DATA_DIR / ".pipeline.lock"


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _is_pid_alive(pid: int) -> bool:
    """P1-I: Windows OpenProcess 실패 시 ERROR_INVALID_PARAMETER(87)만 사망으로 판정(ACCESS_DENIED=5는 생존)."""
    if pid <= 0:
        return False
    if os.name == "nt":
        try:
            import ctypes
            kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
            PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
            h = kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, int(pid))
            if not h:
                err = ctypes.get_last_error()
                # 87 = ERROR_INVALID_PARAMETER (non-existent PID). All other errors (e.g. 5 ACCESS_DENIED) assume alive!
                return err != 87
            try:
                exit_code = ctypes.c_ulong()
                if kernel32.GetExitCodeProcess(h, ctypes.byref(exit_code)):
                    return exit_code.value == 259  # STILL_ACTIVE
                return True
            finally:
                kernel32.CloseHandle(h)
        except Exception:
            return True
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    except OSError:
        return False


class _PipelineLock:
    def __init__(self, path: Path):
        self.path = path
        self.fd: int | None = None

    def acquire(self) -> bool:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if self.path.exists():
            try:
                raw_txt = self.path.read_text(encoding="utf-8", errors="ignore").strip().splitlines()
                owner_pid = int(raw_txt[0].strip()) if raw_txt and raw_txt[0].strip().isdigit() else -1
                age = time.time() - self.path.stat().st_mtime
                # P1-07: Only reclaim stale lock if owner PID is genuinely dead (or unparseable and >30m old)
                if (owner_pid > 0 and not _is_pid_alive(owner_pid)) or (owner_pid <= 0 and age > 1800):
                    self.path.unlink(missing_ok=True)
            except OSError:
                pass
        try:
            self.fd = os.open(str(self.path), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(self.fd, f"{os.getpid()}\n{datetime.now().isoformat()}\n".encode("utf-8"))
            return True
        except FileExistsError:
            return False

    def release(self) -> None:
        if self.fd is not None:
            try:
                os.close(self.fd)
            except OSError:
                pass
            self.fd = None
        try:
            self.path.unlink(missing_ok=True)
        except OSError:
            pass


def _mirror_release_to_latest(stage_dir: Path, latest_dir: Path) -> None:
    """P0-D: 불변 릴리스를 latest/에 원자적으로 미러링 (고유 백업명으로 재시도 시 기존 백업 보존)."""
    parent = latest_dir.parent
    uid = uuid.uuid4().hex[:6]
    tmp_latest = parent / f".{latest_dir.name}_staging_{os.getpid()}_{uid}"
    if tmp_latest.exists():
        shutil.rmtree(tmp_latest)
    shutil.copytree(stage_dir, tmp_latest)
    (tmp_latest / ".uncommitted").unlink(missing_ok=True)
    backup_latest = parent / f".{latest_dir.name}_backup_{os.getpid()}_{uid}"
    moved_old = False
    if latest_dir.exists():
        latest_dir.rename(backup_latest)
        moved_old = True
    try:
        tmp_latest.rename(latest_dir)
    except Exception:
        restored = False
        if moved_old and backup_latest.exists() and not latest_dir.exists():
            try:
                backup_latest.rename(latest_dir)
                restored = True
            except Exception:
                restored = False
        if tmp_latest.exists():
            shutil.rmtree(tmp_latest, ignore_errors=True)
        if restored and backup_latest.exists():
            shutil.rmtree(backup_latest, ignore_errors=True)
        raise
    if backup_latest.exists():
        shutil.rmtree(backup_latest, ignore_errors=True)


def reconcile_incomplete_promotion(
    data_dir: Path = DATA_DIR,
    latest_dir: Path = LATEST_DIR,
    db_path: Path = DB_PATH,
) -> bool:
    """P0-D: .release_promoting 마커가 남아 있으면 current_release.json 기준으로 DB·latest·.uncommitted를 안전 복구."""
    marker = data_dir / ".release_promoting"
    if not marker.exists():
        return False
    ptr_path = data_dir / "current_release.json"
    if not ptr_path.is_file():
        marker.unlink(missing_ok=True)
        return False
    try:
        ptr = json.loads(ptr_path.read_text(encoding="utf-8"))
        rid = int(ptr["run_id"])
        rel_name = str(ptr["release_dir"])
        as_of = str(ptr["as_of_date"])
        rel_dir = data_dir / "releases" / rel_name
        if not rel_dir.is_dir():
            return False
        (rel_dir / ".uncommitted").unlink(missing_ok=True)
        db.activate_ranking_release(rid, as_of, rel_name, db_path=db_path)
        _mirror_release_to_latest(rel_dir, latest_dir)
        marker.unlink(missing_ok=True)
        logger.info("미완료 미장 승격 복구 완료: run_id=%d (%s)", rid, rel_name)
        return True
    except Exception as exc:
        logger.warning("미완료 미장 승격 복구 보류: %s", exc)
        return False


def _promote_us_release(
    stage_dir: Path,
    latest_dir: Path,
    run_id: int,
    as_of_date: str,
    snapshot: dict,
    db_path: Path = DB_PATH,
    allow_small_universe: bool = False,
    state_ref: dict | None = None,
) -> dict:
    """스테이징 릴리스의 4대 JSON + 64개 샤드 무결성·USD 종가 정밀도를 검증한 뒤 불변 릴리스로 원자 승격."""
    required = ("snapshot.json", "stocks_index.json", "featured_details.json", "briefing.json")
    checksums: dict[str, str] = {}
    for fname in required:
        p = stage_dir / fname
        if not p.exists() or p.stat().st_size < 10:
            raise RuntimeError(f"미장 릴리스 검증 실패: 누락 또는 빈 파일 {fname}")
        obj = json.loads(p.read_text(encoding="utf-8"))
        if not isinstance(obj, dict):
            raise RuntimeError(f"미장 릴리스 검증 실패: JSON 루트 객체 아님 {fname}")
        checksums[fname] = _sha256_file(p)

    ok_struct, err_struct = db.validate_snapshot_structure(
        snapshot, expected_run_id=run_id, expected_as_of_date=as_of_date
    )
    if not ok_struct:
        raise RuntimeError(f"미장 릴리스 검증 실패: snapshot 구조 오류 ({err_struct})")

    expected_rel_tag = str((snapshot.get("meta") or {}).get("release_tag") or "").strip()
    if not expected_rel_tag:
        raise RuntimeError("미장 릴리스 검증 실패: snapshot.meta.release_tag 누락")

    idx_obj = json.loads((stage_dir / "stocks_index.json").read_text(encoding="utf-8"))
    if str(idx_obj.get("release_tag") or "").strip() != expected_rel_tag:
        raise RuntimeError("미장 릴리스 검증 실패: stocks_index.release_tag 불일치")
    idx_close_map: dict[str, float] = {}
    for it in (idx_obj.get("items") or []):
        if not isinstance(it, dict) or not it.get("code"):
            raise RuntimeError("미장 릴리스 검증 실패: stocks_index 항목 형식 오류")
        cd_it = str(it["code"])
        cl_it = it.get("close")
        if cl_it is None or not math.isfinite(float(cl_it)) or float(cl_it) <= 0:
            raise RuntimeError(f"미장 릴리스 검증 실패: stocks_index 종가 비정상 ({cd_it}: {cl_it})")
        idx_close_map[cd_it] = float(cl_it)
    idx_codes = set(idx_close_map.keys())

    feat_obj = json.loads((stage_dir / "featured_details.json").read_text(encoding="utf-8"))
    if not isinstance(feat_obj, dict):
        raise RuntimeError("미장 릴리스 검증 실패: featured_details 형식 오류")
    for fc, fd in feat_obj.items():
        if not isinstance(fd, dict):
            raise RuntimeError(f"미장 릴리스 검증 실패: featured_details 항목 비정상 ({fc})")
        if str(fd.get("release_tag") or "").strip() != expected_rel_tag:
            raise RuntimeError(f"미장 릴리스 검증 실패: featured_details 세대 태그 불일치 ({fc})")

    details_dir = stage_dir / "details"
    shard_checksums: dict[str, str] = {}
    shard_codes: set[str] = set()
    for i in range(64):
        bk = f"{i:02d}"
        sp = details_dir / f"{bk}.json"
        if not sp.exists():
            raise RuntimeError(f"미장 릴리스 검증 실패: 샤드 누락 {bk}.json")
        sdata = json.loads(sp.read_text(encoding="utf-8"))
        if not isinstance(sdata, dict):
            raise RuntimeError(f"미장 릴리스 검증 실패: 샤드 객체 아님 {bk}.json")
        for ck, det in sdata.items():
            if analyzer.detail_bucket(str(ck)) != bk:
                raise RuntimeError(f"미장 릴리스 검증 실패: 샤드 버킷 불일치 {ck} in {bk}.json")
            # P0-G: Reject null/non-dict detail, empty chart, non-positive close, or any precision mismatch (>1e-6)
            if not isinstance(det, dict):
                raise RuntimeError(f"미장 릴리스 검증 실패: 상세 객체 null/비정상 ({ck})")
            if str(det.get("release_tag") or "").strip() != expected_rel_tag:
                raise RuntimeError(f"미장 릴리스 검증 실패: 상세 세대 태그 불일치 ({ck})")
            cl = det.get("close")
            if cl is None or not math.isfinite(float(cl)) or float(cl) <= 0:
                raise RuntimeError(f"미장 릴리스 검증 실패: 상세 종가 누락/0 이하 ({ck}: {cl})")
            ch = det.get("chart")
            if not isinstance(ch, list) or len(ch) == 0:
                raise RuntimeError(f"미장 릴리스 검증 실패: 상세 차트 비어 있음 ({ck})")
            last_c = ch[-1].get("c") if isinstance(ch[-1], dict) else None
            if last_c is None or not math.isfinite(float(last_c)) or float(last_c) <= 0:
                raise RuntimeError(f"미장 릴리스 검증 실패: 차트 최종 종가 0 이하 ({ck}: {last_c})")
            if abs(float(last_c) - float(cl)) > 1e-6:
                raise RuntimeError(f"미장 릴리스 검증 실패: 상세 종가({cl}) != 차트 종가({last_c}) ({ck})")
            if ck in idx_close_map and abs(idx_close_map[ck] - float(cl)) > 1e-6:
                raise RuntimeError(f"미장 릴리스 검증 실패: 색인 종가({idx_close_map[ck]}) != 상세 종가({cl}) ({ck})")
            if ck in feat_obj:
                # P0-G: Enforce 100% structural equality between featured_details and detail shard (blocks empty chart / mutated close!)
                if feat_obj[ck] != det:
                    raise RuntimeError(f"미장 릴리스 검증 실패: 대표 상세↔샤드 불일치 ({ck})")
        dup = shard_codes.intersection(sdata.keys())
        if dup:
            raise RuntimeError(f"미장 릴리스 검증 실패: 샤드 중복 코드 {sorted(dup)[:5]}")
        shard_codes.update(sdata.keys())
        shard_checksums[bk] = _sha256_file(sp)

    if idx_codes != shard_codes:
        raise RuntimeError(
            f"미장 릴리스 검증 실패: 색인({len(idx_codes)}) != 샤드({len(shard_codes)})"
        )
    extra_feat = set(feat_obj.keys()) - shard_codes
    if extra_feat:
        raise RuntimeError(f"미장 릴리스 검증 실패: 샤드에 없는 대표 상세 코드 {sorted(extra_feat)[:5]}")

    analyzed_cnt = int(snapshot["meta"]["analyzed_count"])
    if analyzed_cnt != len(idx_codes):
        raise RuntimeError(f"미장 릴리스 검증 실패: analyzed_count({analyzed_cnt}) != 색인({len(idx_codes)})")

    # P0-E: Enforce per-exchange coverage on BOTH total AND non-stale(fresh) stocks at promotion gate!
    if not allow_small_universe:
        mkt_cnts = snapshot.get("meta", {}).get("market_counts") or {}
        p_nas = int(mkt_cnts.get("NASDAQ") or 0)
        p_nys = int(mkt_cnts.get("NYSE") or 0)
        p_amx = int(mkt_cnts.get("AMEX") or 0)
        p_etf = int(mkt_cnts.get("ETF") or 0)
        if analyzed_cnt < 500 or p_nas < 100 or p_nys < 100 or p_amx < 20 or p_etf < 20:
            raise RuntimeError(
                f"미장 릴리스 검증 실패: 거래소별 커버리지 부족 (전체 {analyzed_cnt} · NASDAQ {p_nas} · NYSE {p_nys} · AMEX {p_amx} · ETF {p_etf})"
            )
        fresh_cnts = snapshot.get("meta", {}).get("fresh_market_counts")
        if not isinstance(fresh_cnts, dict):
            raise RuntimeError("미장 릴리스 검증 실패: fresh_market_counts 누락")
        f_tot = sum(int(v or 0) for v in fresh_cnts.values())
        f_nas = int(fresh_cnts.get("NASDAQ") or 0)
        f_nys = int(fresh_cnts.get("NYSE") or 0)
        f_amx = int(fresh_cnts.get("AMEX") or 0)
        f_etf = int(fresh_cnts.get("ETF") or 0)
        if f_tot < 500 or f_nas < 100 or f_nys < 100 or f_amx < 20 or f_etf < 20:
            raise RuntimeError(
                f"미장 릴리스 검증 실패: 스테일 제외 최신 거래소 커버리지 부족 (전체 {f_tot} · NASDAQ {f_nas} · NYSE {f_nys} · AMEX {f_amx} · ETF {f_etf})"
            )

    parent = latest_dir.parent
    # P0-E: Prevent date regression AND depleted universe promotion against BOTH current_release.json AND latest/release.json!
    for prev_meta_p in (parent / "current_release.json", latest_dir / "release.json"):
        if not prev_meta_p.is_file():
            continue
        try:
            prev_ptr = json.loads(prev_meta_p.read_text(encoding="utf-8"))
            prev_as_of = str(prev_ptr.get("as_of_date") or "").strip()
            if prev_as_of and len(prev_as_of) == 10 and as_of_date < prev_as_of:
                raise RuntimeError(
                    f"미장 릴리스 검증 실패: 기준 거래일 후퇴 ({as_of_date} < 직전 {prev_as_of})"
                )
            if not allow_small_universe:
                prev_cnt = int(prev_ptr.get("analyzed_count") or 0)
                if prev_cnt >= 200 and analyzed_cnt < max(100, int(prev_cnt * 0.50)):
                    raise RuntimeError(
                        f"미장 릴리스 검증 실패: 분석 종목 급감 ({analyzed_cnt} < 직전 {prev_cnt}의 50%)"
                    )
        except RuntimeError:
            raise
        except Exception:
            pass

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
    uncommitted = stage_dir / ".uncommitted"
    uncommitted.write_text(f"{run_id}\n", encoding="utf-8")
    db.atomic_write_json(stage_dir / "release.json", manifest)

    # P0-D: Stage non-active DB rankings FIRST -> atomic current_release.json pointer swap is the SINGLE commit point!
    # Keep .uncommitted intact until AFTER pointer swap so a crash before commit NEVER exposes an uncommitted tag!
    tabs = snapshot.get("tabs") or {}
    db.stage_ranking_version(
        run_id=run_id,
        as_of_date=as_of_date,
        tab_bundles={"top30": tabs.get("top30") or [], "top100": tabs.get("top100") or []},
        db_path=db_path,
    )

    promoting_marker = parent / ".release_promoting"
    promoting_marker.write_text(f"{run_id}\n{stage_dir.name}\n", encoding="utf-8")
    try:
        db.atomic_write_json(parent / "current_release.json", {
            "run_id": run_id,
            "release_dir": stage_dir.name,
            "as_of_date": as_of_date,
            "promoted_at": manifest["promoted_at"],
            "analyzed_count": analyzed_cnt,
        })
    except Exception:
        promoting_marker.unlink(missing_ok=True)
        raise

    # Pointer committed! Immediately mark promoted & remove .uncommitted so stage_dir is active and NEVER deleted!
    if state_ref is not None:
        state_ref["promoted"] = True
    uncommitted.unlink(missing_ok=True)

    # Post-commit activation (DB active_releases + latest/ mirror). If either fails, KEEP .release_promoting for startup reconciliation!
    db.activate_ranking_release(
        run_id=run_id,
        as_of_date=as_of_date,
        release_dir=stage_dir.name,
        db_path=db_path,
    )
    _mirror_release_to_latest(stage_dir, latest_dir)
    promoting_marker.unlink(missing_ok=True)

    db.prune_old_releases(stage_dir.parent, keep_names={stage_dir.name}, max_keep=8)
    return manifest


def run_pipeline(
    fast: bool = False,
    ohlcv_workers: int = 24,
    fin_workers: int = 8,
    fin_max_candidates: int = 450,
    freeze: bool = False,
    db_path: Path = DB_PATH,
    allow_small_universe: bool = False,
) -> dict:
    ensure_dirs()
    db.init_db(db_path)

    lock = _PipelineLock(LOCK_PATH)
    if not lock.acquire():
        logger.warning("이미 다른 미장 파이프라인이 실행 중입니다 (lock=%s)", LOCK_PATH)
        return {"skipped_locked": True}

    t0 = time.time()
    run_id: int | None = None
    stage_dir: Path | None = None
    promo_state: dict[str, bool] = {"promoted": False}

    try:
        # P0-D: Reconcile any prior post-commit incomplete promotion before starting a new run
        reconcile_incomplete_promotion(DATA_DIR, LATEST_DIR, db_path=db_path)

        # P1-07 & P0-D: Acquire run_id, create stage_dir, and mark .uncommitted IMMEDIATELY BEFORE writing ANY artifact!
        run_id = db.log_run_start(db_path)
        stage_dir = RELEASES_DIR / f"run_{run_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        stage_dir.mkdir(parents=True, exist_ok=True)
        (stage_dir / ".uncommitted").write_text(f"{run_id}\n", encoding="utf-8")

        active_codes_filter: set[str] | None = None
        if not fast:
            logger.info("[1/5] 미장 유니버스(NASDAQ·NYSE·AMEX·US ETF + SEC CIK) 수집 중...")
            # P0-E: Validate BOTH universe coverage AND OHLCV exchange coverage BEFORE persisting symbols.last_seen_date to DB!
            universe = collector.collect_universe(db_path=db_path, persist=False)
            if not allow_small_universe:
                nas_cnt = sum(1 for u in universe if u.get("market") == "NASDAQ")
                nys_cnt = sum(1 for u in universe if u.get("market") == "NYSE")
                amx_cnt = sum(1 for u in universe if u.get("market") == "AMEX")
                etf_cnt = sum(1 for u in universe if u.get("market") == "ETF")
                if len(universe) < 500 or nas_cnt < 100 or nys_cnt < 100 or amx_cnt < 20 or etf_cnt < 20:
                    raise RuntimeError(
                        f"미장 유니버스 거래소 커버리지 부족 (전체 {len(universe)} · NASDAQ {nas_cnt} · NYSE {nys_cnt} · AMEX {amx_cnt} · ETF {etf_cnt}) — 기존 정상 릴리스 유지"
                    )

            logger.info("[2/5] 미장 전종목(%d개) 5년 일봉 OHLCV 증분 수집 중...", len(universe))
            ohlcv_stats = collector.collect_ohlcv_incremental(
                universe,
                workers=ohlcv_workers,
                db_path=db_path,
                progress_cb=lambda done, tot: logger.info("  미장 OHLCV 진행: %d / %d", done, tot),
            )
            logger.info("  미장 OHLCV 통계: succeeded=%d failed=%d rows=%d", ohlcv_stats["succeeded"], ohlcv_stats["failed"], ohlcv_stats["rows"])
            succ_codes = set(ohlcv_stats.get("succeeded_codes") or [])
            if not allow_small_universe:
                # P0-E: Use math.ceil for strict >= 70.0% OHLCV success rate (1393/1991=69.96% rejected, 1394/1991=70.02% accepted)
                min_ok = max(200, math.ceil(len(universe) * 0.70))
                nas_ok = sum(1 for u in universe if u.get("market") == "NASDAQ" and u.get("code") in succ_codes)
                nys_ok = sum(1 for u in universe if u.get("market") == "NYSE" and u.get("code") in succ_codes)
                amx_ok = sum(1 for u in universe if u.get("market") == "AMEX" and u.get("code") in succ_codes)
                etf_ok = sum(1 for u in universe if u.get("market") == "ETF" and u.get("code") in succ_codes)
                if len(succ_codes) < min_ok or nas_ok < 100 or nys_ok < 100 or amx_ok < 20 or etf_ok < 20:
                    raise RuntimeError(
                        f"미장 OHLCV 거래소별 수집 성공률 부족 (전체 {len(succ_codes)}/{len(universe)} · NASDAQ {nas_ok} · NYSE {nys_ok} · AMEX {amx_ok} · ETF {etf_ok}) — 기존 정상 릴리스 유지"
                    )
            db.upsert_symbols(universe, db_path=db_path)
            # P0-E: Analyze ONLY symbols that freshly succeeded in this run so stale DB rows never disguise a failed fetch!
            active_codes_filter = succ_codes if succ_codes else {str(u["code"]) for u in universe}

            logger.info("[3/5] 주요 미국 기업 재무제표(Naver+SEC XBRL)·월가 컨센서스·기업개요 수집 중...")
            pre_snap = analyzer.run_full_analysis(
                macro_data=None, db_path=db_path, write_outputs=False, active_codes=active_codes_filter
            )
            sym_by_code = {u["code"]: u for u in universe}
            priority: list[dict] = []
            seen: set[str] = set()
            for tab_k in ("top30", "weekly_surge", "top100", "watch_candidates"):
                for it in (pre_snap["tabs"].get(tab_k) or []):
                    cd = it["code"]
                    if cd not in seen and cd in sym_by_code and not sym_by_code[cd].get("is_etf"):
                        priority.append(sym_by_code[cd])
                        seen.add(cd)
            corp_by_mcap = sorted(
                [u for u in universe if not u.get("is_etf")],
                key=lambda x: x.get("market_cap", 0),
                reverse=True,
            )
            for u in corp_by_mcap:
                if u["code"] not in seen:
                    priority.append(u)
                    seen.add(u["code"])
                if len(priority) >= fin_max_candidates:
                    break
            fin_stats = collector.collect_financials_and_profiles_smart(
                priority,
                max_age_days=14,
                workers=fin_workers,
                sec_limit=fin_max_candidates,
                db_path=db_path,
            )
            logger.info("  미장 재무·프로필 통계: %s", fin_stats)
        else:
            logger.info("[Fast 모드] 기존 us_market.db 최신 활성 유니버스(last_seen_date)로 빠른 재분석 진행")
            with db.get_conn(db_path) as conn:
                ms_row = conn.execute("SELECT MAX(last_seen_date) FROM symbols").fetchone()
                max_seen_d = str(ms_row[0] or "") if ms_row else ""
                if max_seen_d:
                    seen_rows = conn.execute(
                        "SELECT code, market FROM symbols WHERE last_seen_date = ?", (max_seen_d,)
                    ).fetchall()
                    active_codes_filter = {str(r[0]) for r in seen_rows}
                    if not allow_small_universe:
                        f_nas = sum(1 for r in seen_rows if str(r[1]) == "NASDAQ")
                        f_nys = sum(1 for r in seen_rows if str(r[1]) == "NYSE")
                        f_amx = sum(1 for r in seen_rows if str(r[1]) == "AMEX")
                        f_etf = sum(1 for r in seen_rows if str(r[1]) == "ETF")
                        if len(seen_rows) < 500 or f_nas < 100 or f_nys < 100 or f_amx < 20 or f_etf < 20:
                            raise RuntimeError(
                                f"미장 Fast 모드 유니버스 거래소 커버리지 부족 (전체 {len(seen_rows)} · NASDAQ {f_nas} · NYSE {f_nys} · AMEX {f_amx} · ETF {f_etf}) — 기존 정상 릴리스 유지"
                            )

        logger.info("[4/5] 미국 10대 거시 지표 · CNN 공포·탐욕 · 전종목 반등 분석 중...")
        macro = collector.fetch_us_macro_and_sentiment(db_path=db_path)
        snapshot = analyzer.run_full_analysis(
            macro_data=macro,
            db_path=db_path,
            write_outputs=True,
            output_dir=stage_dir,
            commit_rankings=False,
            run_id=run_id,
            active_codes=active_codes_filter,
        )

        logger.info("[5/5] 미국 증시 핫뉴스 · 글로벌/서학개미 유튜브 수집 중...")
        as_of_date = snapshot["meta"]["as_of_date"]
        today_kst = datetime.now().strftime("%Y-%m-%d")
        active_rel = db.resolve_active_release_dir(DATA_DIR, LATEST_DIR)

        prev_briefing = None
        for cand_bp in (
            COMICS_DIR / today_kst / f"briefing_{today_kst}.json",
            active_rel / "briefing.json",
            LATEST_DIR / "briefing.json",
        ):
            if not cand_bp.exists():
                continue
            try:
                cand_obj = json.loads(cand_bp.read_text(encoding="utf-8-sig"))
                topics = (cand_obj or {}).get("hot_topics") or []
                if isinstance(cand_obj, dict) and cand_obj.get("date") == today_kst and topics and all(bool(t.get("credibility")) for t in topics):
                    prev_briefing = cand_obj
                    break
            except Exception:
                continue

        if prev_briefing is not None:
            briefing = dict(prev_briefing)
            briefing["as_of_date"] = as_of_date
            briefing["market_line"] = news_youtube._format_us_market_line(snapshot)
            # P1-E: Sync market_flow (indices/breadth/fear_greed) from the current snapshot so briefing matches snapshot 100%!
            briefing["market_flow"] = news_youtube._build_us_market_flow(snapshot)
            logger.info("기존 검수 완료 미장 브리핑(%s) 보존", briefing.get("date"))
        else:
            briefing = news_youtube.collect_us_morning_briefing(snapshot=snapshot)
        db.atomic_write_json(stage_dir / "briefing.json", briefing)

        manifest = _promote_us_release(
            stage_dir=stage_dir,
            latest_dir=LATEST_DIR,
            run_id=run_id,
            as_of_date=as_of_date,
            snapshot=snapshot,
            db_path=db_path,
            allow_small_universe=allow_small_universe,
            state_ref=promo_state,
        )

        # P0-D: Post-promotion logging & optional freeze MUST NOT trigger deletion of promoted stage_dir
        elapsed = time.time() - t0
        msg = (
            f"미장 완료 ({elapsed:.1f}s) — DB {snapshot['meta']['total_symbols_db']}개 중 "
            f"{snapshot['meta']['analyzed_count']}개 분석, 5/5 충족 {snapshot['meta']['confirmed_5_5_count']}개, "
            f"뉴스 {len(briefing.get('news', []))}건, 유튜브 {len(briefing.get('youtube', []))}편"
        )
        try:
            db.log_run_end(
                run_id,
                status="ok",
                symbols_count=snapshot["meta"]["total_symbols_db"],
                analyzed_count=snapshot["meta"]["analyzed_count"],
                message=msg,
                db_path=db_path,
            )
        except Exception as log_exc:
            logger.warning("미장 run_logs 완료 기록 실패(승격은 유지): %s", log_exc)
        logger.info(msg)

        if freeze:
            # P1-14: Actually perform static freeze when --freeze is requested
            from webapp import freeze as web_freeze
            web_freeze.build_dist()

        return {"run_id": run_id, "manifest": manifest, "snapshot": snapshot, "briefing": briefing}
    except Exception as exc:
        logger.exception("미장 파이프라인 실패: %s", exc)
        if run_id is not None and not promo_state["promoted"]:
            try:
                db.log_run_end(run_id, status="error", message=str(exc)[:500], db_path=db_path)
            except Exception:
                pass
        # P0-D: NEVER delete stage_dir if pointer already committed (promo_state["promoted"]) or if it matches active release!
        if stage_dir is not None and not promo_state["promoted"]:
            try:
                active_now = db.resolve_active_release_dir(DATA_DIR, LATEST_DIR)
                if stage_dir.resolve() != active_now.resolve():
                    shutil.rmtree(stage_dir, ignore_errors=True)
            except Exception:
                pass
        raise
    finally:
        lock.release()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="미장 반등 데스크 전종목 수집·분석 배치")
    parser.add_argument("--fast", action="store_true", help="기존 SQLite 데이터로 빠른 재분석")
    parser.add_argument("--workers", type=int, default=24, help="OHLCV 병렬 워커 수")
    parser.add_argument("--fin-workers", type=int, default=8, help="재무 수집 병렬 워커 수")
    parser.add_argument("--fin-max", type=int, default=450, help="재무 수집 상위 후보 수")
    parser.add_argument("--freeze", action="store_true", help="정적 빌드 함께 수행")
    args = parser.parse_args(argv)
    res = run_pipeline(
        fast=args.fast,
        ohlcv_workers=args.workers,
        fin_workers=args.fin_workers,
        fin_max_candidates=args.fin_max,
        freeze=args.freeze,
    )
    if res.get("skipped_locked"):
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
