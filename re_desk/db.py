"""db.py — 수도권 부동산 데스크 SQLite + 크로스-프로세스 락 + 원자적/복구가능 릴리스 승격 유틸 (stdlib only)."""
from __future__ import annotations

from contextlib import contextmanager
import hashlib
import json
import os
import re
import shutil
import sqlite3
import tempfile
import threading
import time
from datetime import datetime
from pathlib import Path
from typing import Any

from re_desk.config import DATA_DIR, DB_PATH, LATEST_DIR, LOCK_PATH, RELEASES_DIR, ensure_dirs

_PUBLISH_LOCKS_GUARD = threading.Lock()
_PUBLISH_THREAD_LOCKS: dict[str, threading.Lock] = {}
_ISO_DATE_RE_DB = re.compile(r"^\d{4}-\d{2}-\d{2}\Z")

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS re_runs (
    run_id        INTEGER PRIMARY KEY AUTOINCREMENT,
    as_of_date    TEXT NOT NULL,
    kb_week_date  TEXT,
    kb_month_date TEXT,
    region_count  INTEGER NOT NULL DEFAULT 0,
    inbox_used    INTEGER NOT NULL DEFAULT 0,
    status        TEXT NOT NULL DEFAULT 'running',
    created_at    TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS re_regions (
    run_id          INTEGER NOT NULL,
    kb_code         TEXT NOT NULL,
    sido            TEXT NOT NULL,
    name            TEXT NOT NULL,
    zone            TEXT NOT NULL,
    sale_idx        REAL,
    jeonse_idx      REAL,
    wow_sale_pct    REAL,
    wow_jeonse_pct  REAL,
    m1_sale_pct     REAL,
    y1_sale_pct     REAL,
    dd_2y_pct       REAL,
    sale_eok        REAL,
    jeonse_eok      REAL,
    jeonse_ratio    REAL,
    gap_eok         REAL,
    pyeong_man      INTEGER,
    signal_score    INTEGER,
    signal_label    TEXT,
    PRIMARY KEY (run_id, kb_code)
);

CREATE TABLE IF NOT EXISTS re_rates (
    run_id       INTEGER NOT NULL,
    rate_id      TEXT NOT NULL,
    name         TEXT NOT NULL,
    value        REAL,
    change_bp    REAL,
    as_of        TEXT,
    source       TEXT,
    PRIMARY KEY (run_id, rate_id)
);
"""


def detail_bucket(kb_code: str) -> str:
    """10자리 KB 코드 -> 00..15 샤드 버킷 (Python·JS 단일 표준)."""
    h = hashlib.md5(str(kb_code).encode("utf-8")).hexdigest()
    return f"{int(h[:4], 16) % 16:02d}"


def connect(db_path: Path | None = None) -> sqlite3.Connection:
    ensure_dirs()
    p = db_path or DB_PATH
    conn = sqlite3.connect(str(p), timeout=30.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA synchronous=NORMAL;")
    conn.executescript(SCHEMA_SQL)
    return conn


@contextmanager
def pipeline_lock(lock_path: Path | None = None):
    """P1-14: 크로스-프로세스 비차단 락 (동시 실행 시 acquired=False 반환)."""
    ensure_dirs()
    lp = lock_path or LOCK_PATH
    fh = open(lp, "a+b")
    acquired = False
    try:
        try:
            if os.name == "nt":
                import msvcrt
                fh.seek(0)
                msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            acquired = True
        except OSError:
            acquired = False
        yield acquired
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


def _get_thread_lock_for_path(lp: Path) -> threading.Lock:
    key = str(lp.resolve())
    with _PUBLISH_LOCKS_GUARD:
        lk = _PUBLISH_THREAD_LOCKS.get(key)
        if lk is None:
            lk = threading.Lock()
            _PUBLISH_THREAD_LOCKS[key] = lk
        return lk


@contextmanager
def release_publish_lock(lock_path: Path | None = None, *, blocking: bool = False):
    """R8-P1-03: 릴리스 승격(promote_release)과 정적 배포(freeze.py DIST 교체) 간 배타적 공통 잠금(스레드+프로세스 동시 보호)."""
    lp = lock_path or (DATA_DIR / "release_publish.lock")
    try:
        lp.parent.mkdir(parents=True, exist_ok=True)
    except OSError:
        yield False
        return
    tlock = _get_thread_lock_for_path(lp)
    if not tlock.acquire(blocking=blocking):
        yield False
        return
    fh = None
    file_locked = False
    try:
        try:
            fh = open(lp, "a+b")
            if os.name == "nt":
                import msvcrt
                fh.seek(0)
                msvcrt.locking(fh.fileno(), msvcrt.LK_LOCK if blocking else msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                flags = fcntl.LOCK_EX if blocking else (fcntl.LOCK_EX | fcntl.LOCK_NB)
                fcntl.flock(fh.fileno(), flags)
            file_locked = True
        except OSError:
            file_locked = False
        yield file_locked
    finally:
        if file_locked and fh is not None:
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
        if fh is not None:
            try:
                fh.close()
            except OSError:
                pass
        tlock.release()


def _collect_confirmed_comic_checksums(as_of_date: str, comics_dir: Path | None = None) -> dict[str, dict[str, str]]:
    """R8-P1-04: Git 추적 release.json에 기록할 확정 만화 시트(dt <= as_of_date) SHA-256 맵 수집."""
    cdir = comics_dir or (DATA_DIR / "comics")
    out: dict[str, dict[str, str]] = {}
    if not cdir.is_dir():
        return out
    for item in sorted(cdir.iterdir()):
        if not item.is_dir() or not _ISO_DATE_RE_DB.match(item.name):
            continue
        try:
            datetime.strptime(item.name, "%Y-%m-%d")
        except ValueError:
            continue
        if as_of_date and item.name > as_of_date:
            continue
        for ext in ("sheet.jpg", "sheet.jpeg", "sheet.png", "sheet.webp"):
            sp = item / ext
            if sp.is_file():
                out[item.name] = {"file": ext, "sha256": sha256_file(sp)}
                break
    return out


def atomic_write_json(path: Path, payload: Any) -> str:
    """LF 정규화 + fsync 원자적 교체 후 SHA-256 hex 반환."""
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    raw = text.encode("utf-8")
    digest = hashlib.sha256(raw).hexdigest()
    fd, tmp_name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=str(path.parent))
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(raw)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp_name, str(path))
    except Exception:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise
    return digest


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _read_run_id_from_json(path: Path) -> int:
    if not path.is_file():
        return 0
    try:
        obj = json.loads(path.read_text(encoding="utf-8-sig"))
        return int(obj.get("run_id") or 0) if isinstance(obj, dict) else 0
    except Exception:
        return 0


def _current_pointer_run_id() -> int:
    """R2-P1-04: 포인터 누락·손상 시에도 latest/release.json·유효 releases/run_*·DB done 이력 중 최댓값으로 역행 원천 차단."""
    best = _read_run_id_from_json(DATA_DIR / "current_release.json")
    best = max(best, _read_run_id_from_json(LATEST_DIR / "release.json"))
    if RELEASES_DIR.is_dir():
        for d in RELEASES_DIR.iterdir():
            if d.is_dir() and d.name.startswith("run_") and not (d / ".uncommitted").exists():
                best = max(best, _read_run_id_from_json(d / "release.json"))
    if DB_PATH.is_file():
        try:
            conn = sqlite3.connect(str(DB_PATH), timeout=5)
            try:
                row = conn.execute("SELECT MAX(run_id) FROM re_runs WHERE status='done'").fetchone()
                if row and row[0]:
                    best = max(best, int(row[0]))
            finally:
                conn.close()
        except Exception:
            pass
    return best


def allocate_run_id(
    conn: sqlite3.Connection,
    *,
    as_of_date: str,
    kb_week_date: str,
    kb_month_date: str,
    region_count: int,
    inbox_used: int,
    created_at: str,
) -> int:
    """R2-P1-04 (R5): 빈 DB 복구 시 활성 최댓값+1 할당 + 직전 장애로 잔존한 running 이력 자동 failed 정리."""
    conn.execute("UPDATE re_runs SET status='failed' WHERE status='running'")
    prev_active = _current_pointer_run_id()
    row = conn.execute("SELECT COALESCE(MAX(run_id), 0) FROM re_runs").fetchone()
    db_max = int(row[0] or 0) if row else 0
    next_id = max(prev_active, db_max) + 1
    conn.execute(
        "INSERT INTO re_runs (run_id, as_of_date, kb_week_date, kb_month_date, region_count, inbox_used, status, created_at) "
        "VALUES (?, ?, ?, ?, ?, ?, 'running', ?)",
        (next_id, as_of_date, kb_week_date, kb_month_date, region_count, inbox_used, created_at),
    )
    return next_id


def _replace_dir_retry(src: Path, dst: Path) -> None:
    """Windows Defender 실시간 스캔 직후 일시적 WinError 5(PermissionError) 재시도 보호."""
    for i in range(6):
        try:
            os.replace(str(src), str(dst))
            return
        except PermissionError:
            if i == 5:
                raise
            time.sleep(0.08 * (i + 1))


def _restore_dir_from_backup(target: Path, backup: Path) -> bool:
    """백업에서 latest를 끝까지 복원 시도 (rename 실패 시 rmtree + copytree 폴백)."""
    if not backup.exists():
        return False
    failed_tmp = target.parent / f".latest_failed_{os.getpid()}"
    if target.exists():
        try:
            if failed_tmp.exists():
                shutil.rmtree(failed_tmp, ignore_errors=True)
            os.replace(str(target), str(failed_tmp))
        except OSError:
            shutil.rmtree(target, ignore_errors=True)
    if not target.exists():
        try:
            os.replace(str(backup), str(target))
        except OSError:
            try:
                shutil.copytree(backup, target, dirs_exist_ok=True)
            except OSError:
                return False
    if failed_tmp.exists():
        shutil.rmtree(failed_tmp, ignore_errors=True)
    return target.exists()


def promote_release(
    run_id: int,
    as_of_date: str,
    release_tag: str,
    snapshot: dict[str, Any],
    regions_payload: dict[str, Any],
    region_details: dict[str, dict[str, Any]],
    briefing: dict[str, Any],
    validator: Any = None,
    post_promote_sync: Any = None,
    comic_checksums: dict[str, dict[str, str]] | None = None,
) -> dict[str, Any]:
    """불변 releases/run_<id> 생성 → 필수 논리 무결성 검증 → latest/·포인터·후속 동기화 원자적 롤백 보장 승격."""
    ensure_dirs()
    with release_publish_lock(blocking=False) as pub_acquired:
        if not pub_acquired:
            raise BlockingIOError("정적 배포 또는 다른 릴리스 승격이 진행 중입니다(release_publish.lock 경합).")
        return _promote_release_locked(
            run_id=run_id,
            as_of_date=as_of_date,
            release_tag=release_tag,
            snapshot=snapshot,
            regions_payload=regions_payload,
            region_details=region_details,
            briefing=briefing,
            validator=validator,
            post_promote_sync=post_promote_sync,
            comic_checksums=comic_checksums,
        )


def _promote_release_locked(
    run_id: int,
    as_of_date: str,
    release_tag: str,
    snapshot: dict[str, Any],
    regions_payload: dict[str, Any],
    region_details: dict[str, dict[str, Any]],
    briefing: dict[str, Any],
    validator: Any = None,
    post_promote_sync: Any = None,
    comic_checksums: dict[str, dict[str, str]] | None = None,
) -> dict[str, Any]:
    promo_flag = DATA_DIR / ".release_promoting"
    if promo_flag.exists():
        raise RuntimeError("직전 승격 미복구 상태(.release_promoting 존재) — 복구 완료 전 신규 승격 차단")
    prev_rid = _current_pointer_run_id()
    if prev_rid > 0 and run_id <= prev_rid:
        raise RuntimeError(f"단조 증가 위반: 신규 run_id({run_id}) <= 현재 활성/이전 run_id({prev_rid})")

    # R2-P0-04: validator 생략 시에도 기본 논리 무결성 검증기 자동 강제 (우회 승격 원천 차단!)
    eff_validator = validator
    if eff_validator is None:
        from webapp.re_content import verify_release_logical_integrity
        eff_validator = lambda d: verify_release_logical_integrity(d, check_pointer=False)

    rel_dir = RELEASES_DIR / f"run_{run_id:04d}"
    if rel_dir.exists():
        shutil.rmtree(rel_dir, ignore_errors=True)
    rel_dir.mkdir(parents=True, exist_ok=True)
    marker = rel_dir / ".uncommitted"
    marker.write_text(f"{run_id}\n", encoding="utf-8")

    # 16개 샤드(00..15)에 67개 구·시 상세(release_tag·run_id 포함) 분배
    details_dir = rel_dir / "details"
    details_dir.mkdir(parents=True, exist_ok=True)
    shards: dict[str, dict[str, Any]] = {f"{i:02d}": {} for i in range(16)}
    for kb_code, detail in region_details.items():
        bk = detail_bucket(kb_code)
        detail_with_tag = {
            **detail,
            "run_id": run_id,
            "release_tag": release_tag,
            "detail_bucket": bk,
        }
        shards[bk][kb_code] = detail_with_tag

    shard_checksums: dict[str, str] = {}
    for bk, bucket in shards.items():
        shard_checksums[bk] = atomic_write_json(details_dir / f"{bk}.json", bucket)

    checksums = {
        "snapshot.json": atomic_write_json(rel_dir / "snapshot.json", snapshot),
        "regions_index.json": atomic_write_json(rel_dir / "regions_index.json", regions_payload),
        "briefing.json": atomic_write_json(rel_dir / "briefing.json", briefing),
    }

    region_items = regions_payload.get("items") if isinstance(regions_payload, dict) else []
    eff_comic_checksums = (
        comic_checksums
        if comic_checksums is not None
        else _collect_confirmed_comic_checksums(as_of_date)
    )
    manifest = {
        "run_id": run_id,
        "as_of_date": as_of_date,
        "release_tag": release_tag,
        "region_count": len(region_items),
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "checksums": checksums,
        "shard_checksums": shard_checksums,
        "comic_checksums": eff_comic_checksums,
    }
    atomic_write_json(rel_dir / "release.json", manifest)

    # R2-P0-04: latest 교체 직전 동일 세대 논리 무결성 검증 (실패 시 uncommitted 유지 및 승격 차단!)
    if callable(eff_validator):
        ok_logic, logic_reason = eff_validator(rel_dir)
        if not ok_logic:
            raise RuntimeError(f"승격 직전 논리 무결성 검증 실패: {logic_reason}")

    # R2-P1-04 (R5/R6): 기존 포인터 백업을 먼저 확보하고, .uncommitted 제거 실패 시 절대 무시하지 않고 즉시 승격 중단!
    ptr_path = DATA_DIR / "current_release.json"
    prev_ptr_bytes: bytes | None = ptr_path.read_bytes() if ptr_path.is_file() else None

    if marker.exists():
        marker.unlink()
    if marker.exists():
        raise RuntimeError(f".uncommitted 표식 제거 실패로 승격 중단: {marker}")

    # P1-14 + R2-P1-03/04 (R5): latest 교체 → post_promote_sync(브리핑·ready·DB확정) → 포인터 최종 원자 전환!
    # Flask는 current_release.json이 최종 전환되기 전까지 직전 불변 releases/run_XXXX를 읽으므로 중간 세대 노출 0건!
    promo_flag.write_text(f"{run_id}\n", encoding="utf-8")
    stage_latest = DATA_DIR / f".latest_staging_{os.getpid()}"
    old_latest = DATA_DIR / f".latest_old_{os.getpid()}"
    moved_old = False
    swapped = False
    ptr_written = False
    had_latest = LATEST_DIR.exists()
    sync_rollback_fn = None

    def _rollback_all() -> bool:
        restored_ok = True
        if ptr_written:
            try:
                if prev_ptr_bytes is not None:
                    fd, tmp_p = tempfile.mkstemp(prefix=".ptr_rb_", suffix=".tmp", dir=str(DATA_DIR))
                    with os.fdopen(fd, "wb") as fh:
                        fh.write(prev_ptr_bytes)
                        fh.flush()
                        os.fsync(fh.fileno())
                    os.replace(tmp_p, str(ptr_path))
                elif ptr_path.is_file():
                    ptr_path.unlink()
            except OSError:
                restored_ok = False
        if callable(sync_rollback_fn):
            try:
                if sync_rollback_fn() is False:
                    restored_ok = False
            except Exception:
                restored_ok = False
        if (swapped or moved_old) and had_latest:
            if not _restore_dir_from_backup(LATEST_DIR, old_latest):
                restored_ok = False
            elif prev_rid > 0 and _read_run_id_from_json(LATEST_DIR / "release.json") != prev_rid:
                restored_ok = False
        elif swapped and not had_latest and LATEST_DIR.exists():
            shutil.rmtree(LATEST_DIR, ignore_errors=True)
        return restored_ok

    try:
        if stage_latest.exists():
            shutil.rmtree(stage_latest, ignore_errors=True)
        if old_latest.exists():
            shutil.rmtree(old_latest, ignore_errors=True)
        try:
            shutil.copytree(rel_dir, stage_latest)
            if had_latest:
                _replace_dir_retry(LATEST_DIR, old_latest)
                moved_old = True
        except Exception:
            # LATEST_DIR이 아직 변경되지 않은 초기 스테이징/교체 실패 → 표식 즉시 정리!
            try:
                marker.write_text(f"{run_id}\n", encoding="utf-8")
            except OSError:
                pass
            if not moved_old:
                try:
                    promo_flag.unlink()
                except OSError:
                    pass
            raise

        try:
            _replace_dir_retry(stage_latest, LATEST_DIR)
            swapped = True
        except Exception:
            try:
                marker.write_text(f"{run_id}\n", encoding="utf-8")
            except OSError:
                pass
            if (not had_latest) or _restore_dir_from_backup(LATEST_DIR, old_latest):
                try:
                    promo_flag.unlink()
                except OSError:
                    pass
            raise

        try:
            # 1) 포인터 전환 전에 날짜별 브리핑·ready·DB 완료 훅 실행 (중간 상태의 외부 노출 차단!)
            if callable(post_promote_sync):
                ret_rb = post_promote_sync(manifest)
                if callable(ret_rb):
                    sync_rollback_fn = ret_rb
            # 2) 모든 파일·DB 동기화 완료 후 current_release.json 포인터를 마지막에 원자 전환!
            atomic_write_json(
                ptr_path,
                {
                    "run_id": run_id,
                    "as_of_date": as_of_date,
                    "release_tag": release_tag,
                    "release_dir": f"releases/run_{run_id:04d}",
                    "promoted_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                },
            )
            ptr_written = True
        except Exception as exc:
            # 동기화 또는 포인터 저장 실패 시 일괄 원복 — 원복 자체가 실패하면 .release_promoting 유지!
            try:
                marker.write_text(f"{run_id}\n", encoding="utf-8")
            except OSError:
                pass
            hook_rb_failed = bool(getattr(exc, "_rollback_failed", False))
            rb_ok = _rollback_all() and not hook_rb_failed
            if rb_ok:
                if old_latest.exists():
                    shutil.rmtree(old_latest, ignore_errors=True)
                try:
                    promo_flag.unlink()
                except OSError:
                    pass
            raise

        if old_latest.exists():
            shutil.rmtree(old_latest, ignore_errors=True)
        try:
            promo_flag.unlink()
        except OSError:
            pass
    except Exception:
        if stage_latest.exists():
            shutil.rmtree(stage_latest, ignore_errors=True)
        raise

    return manifest
