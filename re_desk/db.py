"""db.py — 수도권 부동산 데스크 SQLite + 크로스-프로세스 락 + 원자적/복구가능 릴리스 승격 유틸 (stdlib only)."""
from __future__ import annotations

from contextlib import contextmanager
import hashlib
import json
import os
import shutil
import sqlite3
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Any

from re_desk.config import DATA_DIR, DB_PATH, LATEST_DIR, LOCK_PATH, RELEASES_DIR, ensure_dirs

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


def promote_release(
    run_id: int,
    as_of_date: str,
    release_tag: str,
    snapshot: dict[str, Any],
    regions_payload: dict[str, Any],
    region_details: dict[str, dict[str, Any]],
    briefing: dict[str, Any],
    validator: Any = None,
) -> dict[str, Any]:
    """불변 releases/run_<id> 생성 → 단조 증가·논리 무결성 검증 → latest/ 롤백 보장 교체 → current_release.json 교체."""
    ensure_dirs()
    prev_rid = _current_pointer_run_id()
    if prev_rid > 0 and run_id <= prev_rid:
        raise RuntimeError(f"단조 증가 위반: 신규 run_id({run_id}) <= 현재 활성/이전 run_id({prev_rid})")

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
    manifest = {
        "run_id": run_id,
        "as_of_date": as_of_date,
        "release_tag": release_tag,
        "region_count": len(region_items),
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "checksums": checksums,
        "shard_checksums": shard_checksums,
    }
    atomic_write_json(rel_dir / "release.json", manifest)

    # R2-P0-04: latest 교체 직전 동일 세대 논리 무결성 검증 (실패 시 uncommitted 유지 및 승격 차단!)
    if callable(validator):
        ok_logic, logic_reason = validator(rel_dir)
        if not ok_logic:
            raise RuntimeError(f"승격 직전 논리 무결성 검증 실패: {logic_reason}")

    try:
        marker.unlink()
    except OSError:
        pass

    # P1-14 + R2-P1-04: 롤백 가능한 latest 교체 + 복원 실패 시에도 latest 부재 방지
    promo_flag = DATA_DIR / ".release_promoting"
    promo_flag.write_text(f"{run_id}\n", encoding="utf-8")
    stage_latest = DATA_DIR / f".latest_staging_{os.getpid()}"
    old_latest = DATA_DIR / f".latest_old_{os.getpid()}"
    swapped = False
    had_latest = LATEST_DIR.exists()
    try:
        if stage_latest.exists():
            shutil.rmtree(stage_latest, ignore_errors=True)
        if old_latest.exists():
            shutil.rmtree(old_latest, ignore_errors=True)
        shutil.copytree(rel_dir, stage_latest)

        if had_latest:
            os.replace(str(LATEST_DIR), str(old_latest))
        try:
            os.replace(str(stage_latest), str(LATEST_DIR))
            swapped = True
        except Exception:
            if had_latest and old_latest.exists() and not LATEST_DIR.exists():
                try:
                    os.replace(str(old_latest), str(LATEST_DIR))
                except OSError:
                    shutil.copytree(old_latest, LATEST_DIR, dirs_exist_ok=True)
            raise

        try:
            atomic_write_json(
                DATA_DIR / "current_release.json",
                {
                    "run_id": run_id,
                    "as_of_date": as_of_date,
                    "release_tag": release_tag,
                    "release_dir": f"releases/run_{run_id:04d}",
                    "promoted_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                },
            )
        except Exception:
            # 포인터 저장 실패 시 latest를 반드시 직전 세대로 복구 (os.replace 실패 시 copytree 폴백!)
            if swapped and had_latest and old_latest.exists():
                failed_new = DATA_DIR / f".latest_failed_{os.getpid()}"
                try:
                    if LATEST_DIR.exists():
                        os.replace(str(LATEST_DIR), str(failed_new))
                    os.replace(str(old_latest), str(LATEST_DIR))
                    if failed_new.exists():
                        shutil.rmtree(failed_new, ignore_errors=True)
                except OSError:
                    if not LATEST_DIR.exists() and old_latest.exists():
                        try:
                            shutil.copytree(old_latest, LATEST_DIR)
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
