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
from .config import COMICS_DIR, DATA_DIR, DB_PATH, LATEST_DIR, ROOT_DIR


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


def _unlink_retry(path: Path) -> None:
    for i in range(6):
        try:
            if path.exists():
                path.unlink()
            return
        except PermissionError:
            if i == 5:
                raise
            time.sleep(0.15 * (i + 1))


def _promote_release(
    stage_dir: Path,
    latest_dir: Path,
    run_id: int,
    as_of_date: str,
    snapshot: dict | None = None,
    db_path: Path = DB_PATH,
) -> dict:
    """P0-3: 검증 완료된 불변 스테이징 릴리스(4대 JSON 파싱/스키마 + 64개 샤드 버킷 위치 전수 검증)를 원자 승격.

    - 4대 JSON(snapshot/stocks_index/featured_details/briefing) 모두 파싱·스키마 검증을 통과해야 승격합니다.
    - 모든 종목이 정확한 `detail_bucket(code)` 샤드에 배치되었는지 전수 검사합니다.
    - 활성 포인터(`current_release.json`)를 교체 대상 폴더(`latest_dir`) 바깥(`latest_dir.parent`)에 두어,
      `latest_dir` 교체 중 동시 GET 요청도 빈 응답 없이 항상 직전 불변 세대를 읽습니다.
    - DB 랭킹 커밋과 외부 포인터 활성화는 `latest_dir` 스왑이 100% 성공한 뒤에만 수행되므로,
      중간 실패·롤백 시 파일과 DB 랭킹 모두 직전 세대와 완벽히 일치합니다.
    """
    required = ("snapshot.json", "stocks_index.json", "featured_details.json", "briefing.json")
    checksums: dict[str, str] = {}
    parsed: dict[str, dict] = {}
    for fname in required:
        p = stage_dir / fname
        if not p.exists() or p.stat().st_size < 10:
            raise RuntimeError(f"릴리스 검증 실패: 누락 또는 빈 파일 {fname}")
        try:
            obj = json.loads(p.read_text(encoding="utf-8"))
        except Exception as exc:
            raise RuntimeError(f"릴리스 검증 실패: JSON 문법 오류 {fname}: {exc}") from exc
        if not isinstance(obj, dict):
            raise RuntimeError(f"릴리스 검증 실패: JSON 루트 객체 아님 {fname}")
        parsed[fname] = obj
        checksums[fname] = _sha256_file(p)

    # Strict schema checks for snapshot & briefing
    snap_check = parsed["snapshot.json"]
    # Codex 6.3 R11 P1-3: Single source of truth — reject any divergence between caller snapshot arg and staged snapshot.json!
    if snapshot is not None:
        try:
            norm_snapshot_arg = json.loads(json.dumps(snapshot, ensure_ascii=False))
        except Exception as exc:
            raise RuntimeError(f"릴리스 검증 실패: snapshot 인자 직렬화 오류: {exc}") from exc
        if norm_snapshot_arg != snap_check:
            raise RuntimeError("릴리스 검증 실패: 전달된 snapshot 인자와 스테이징 snapshot.json 불일치")
    snap_meta = snap_check.get("meta") or {}
    snap_tabs = snap_check.get("tabs") or {}
    # Codex 6.3 R11/R22 P0-02 & P1-1: Enforce canonical snapshot structure (meta, macro, sectors, mandatory tabs)
    ok_snap_struct, snap_struct_err = db.validate_snapshot_structure(
        snap_check,
        expected_run_id=run_id,
        expected_as_of_date=as_of_date,
    )
    if not ok_snap_struct:
        raise RuntimeError(f"릴리스 검증 실패: snapshot.json 구조 오류 ({snap_struct_err})")
    analyzed_cnt = snap_meta["analyzed_count"]

    # Codex 6.3 R6 P0-3: Inspect previous active release UNCONDITIONALLY so a 4,418 -> 499 collapse CANNOT bypass promotion guards!
    prev_analyzed = 0
    prev_corp_liq = 0
    for prev_snap_path in (
        db.resolve_active_release_dir(latest_dir.parent, latest_dir) / "snapshot.json",
        latest_dir / "snapshot.json",
    ):
        if prev_snap_path.exists():
            try:
                prev_meta = (json.loads(prev_snap_path.read_text(encoding="utf-8")).get("meta") or {})
                prev_analyzed = max(prev_analyzed, int(prev_meta.get("analyzed_count", 0) or 0))
                prev_corp_liq = max(prev_corp_liq, int(prev_meta.get("corp_liquid_count", 0) or 0))
            except Exception:
                pass

    is_full_market_context = analyzed_cnt >= 500 or prev_analyzed >= 500 or prev_corp_liq >= 500
    if is_full_market_context:
        raw_corp_liq = snap_meta.get("corp_liquid_count")
        if type(raw_corp_liq) is not int or raw_corp_liq < 0:
            raise RuntimeError(
                f"릴리스 검증 실패: snapshot.meta.corp_liquid_count 엄격 정수 오류 ({raw_corp_liq!r})"
            )
        corp_liq = raw_corp_liq
        top30_n = len(snap_tabs.get("top30") or [])
        top100_n = len(snap_tabs.get("top100") or [])
        if analyzed_cnt < 500 or corp_liq < 500 or top30_n < 10 or top100_n < 30:
            raise RuntimeError(
                f"릴리스 검증 실패: 핵심 법인주 모집단/순위 급감 (analyzed={analyzed_cnt}, "
                f"corp_liquid={corp_liq}, top30={top30_n}, top100={top100_n})"
            )
        if prev_analyzed >= 500 and analyzed_cnt < int(prev_analyzed * 0.5):
            raise RuntimeError(
                f"릴리스 검증 실패: 직전 릴리스 대비 분석 종목 급감 ({analyzed_cnt} < {prev_analyzed}의 50%)"
            )
        if prev_corp_liq >= 500 and corp_liq < int(prev_corp_liq * 0.5):
            raise RuntimeError(
                f"릴리스 검증 실패: 직전 릴리스 대비 적격 법인주 급감 ({corp_liq} < {prev_corp_liq}의 50%)"
            )

    brief_check = parsed["briefing.json"]
    # Codex 6.3 R22 P0-02: Enforce canonical briefing structure (rejects hot_topics=[null] / non-dict elements!)
    ok_brief_struct, brief_struct_err = db.validate_briefing_structure(brief_check)
    if not ok_brief_struct:
        raise RuntimeError(f"릴리스 검증 실패: briefing.json 구조 오류 ({brief_struct_err})")

    # Codex 6.3 R6/R10/R11/R18 P0-2/P0-A/P1-1/P1-4: Strictly require raw non-padded release_tag (NO .strip() masking!)
    raw_snap_tag = snap_meta.get("release_tag")
    expected_rel_tag = ""
    if raw_snap_tag is not None:
        if not isinstance(raw_snap_tag, str) or not raw_snap_tag or raw_snap_tag != raw_snap_tag.strip():
            raise RuntimeError(f"릴리스 검증 실패: snapshot.meta.release_tag 형식/공백 오류 ({raw_snap_tag!r})")
        expected_rel_tag = raw_snap_tag
    if is_full_market_context:
        if "run_id" not in snap_meta or type(snap_meta.get("run_id")) is not int or snap_meta.get("run_id") != run_id:
            raise RuntimeError(
                f"릴리스 검증 실패: snapshot.meta.run_id 누락/불일치 (got={snap_meta.get('run_id')!r} expected={run_id})"
            )
        if not expected_rel_tag:
            raise RuntimeError("릴리스 검증 실패: snapshot.meta.release_tag 누락")
    elif "run_id" in snap_meta:
        if type(snap_meta.get("run_id")) is not int or snap_meta.get("run_id") != run_id:
            raise RuntimeError(
                f"릴리스 검증 실패: snapshot.meta.run_id 불일치 (got={snap_meta.get('run_id')!r} expected={run_id})"
            )
    if expected_rel_tag:
        import re as _re_tag
        _m_rel = _re_tag.match(r"^run([1-9]\d*)(?:_[0-9A-Za-z]+)?\Z", expected_rel_tag)
        if _m_rel:
            if int(_m_rel.group(1)) != run_id:
                raise RuntimeError(
                    f"릴리스 검증 실패: release_tag 세대 번호 불일치 (tag={expected_rel_tag!r} run_id={run_id})"
                )
        elif is_full_market_context:
            raise RuntimeError(f"릴리스 검증 실패: release_tag 형식 오류 ({expected_rel_tag!r})")

    stocks_check = parsed["stocks_index.json"]
    items_list = stocks_check.get("items")
    if not isinstance(items_list, list):
        raise RuntimeError("릴리스 검증 실패: stocks_index.json items 누락")
    if expected_rel_tag:
        raw_idx_tag = stocks_check.get("release_tag")
        if not isinstance(raw_idx_tag, str) or raw_idx_tag != expected_rel_tag:
            raise RuntimeError(
                f"릴리스 검증 실패: stocks_index 세대 태그 불일치/누락/공백 (got={raw_idx_tag!r} expected={expected_rel_tag!r})"
            )
    if is_full_market_context or ("count" in stocks_check):
        raw_idx_cnt = stocks_check.get("count")
        if type(raw_idx_cnt) is not int or raw_idx_cnt != len(items_list):
            raise RuntimeError(
                f"릴리스 검증 실패: stocks_index.count 엄격 정수/길이 불일치 (count={raw_idx_cnt!r} len={len(items_list)})"
            )
    if stocks_check.get("as_of_date") and str(stocks_check.get("as_of_date")).strip() != as_of_date:
        raise RuntimeError(
            f"릴리스 검증 실패: stocks_index.as_of_date 불일치 ({stocks_check.get('as_of_date')!r} != {as_of_date!r})"
        )
    if len(items_list) != analyzed_cnt:
        raise RuntimeError(
            f"릴리스 검증 실패: stocks_index items 길이({len(items_list)}) != analyzed_count({analyzed_cnt})"
        )
    import math as _math_chk

    def _is_finite_num(val: object) -> bool:
        return type(val) is not bool and isinstance(val, (int, float)) and _math_chk.isfinite(val)

    def _strict_json_equal(a: object, b: object) -> bool:
        """Codex 6.3 R17 P1-1: Deep JSON equality that NEVER treats bool equal to int/float (True != 1, False != 0.0)."""
        if (type(a) is bool) != (type(b) is bool):
            return False
        if isinstance(a, dict) and isinstance(b, dict):
            if a.keys() != b.keys():
                return False
            return all(_strict_json_equal(a[k], b[k]) for k in a)
        if isinstance(a, list) and isinstance(b, list):
            if len(a) != len(b):
                return False
            return all(_strict_json_equal(x, y) for x, y in zip(a, b))
        return a == b

    # Load DB symbols metadata once when available for independent classification (is_etf/is_etn/is_spac),
    # int32-cap volume reconciliation, & change_source/change_pct checks
    db_sym_meta: dict[str, dict[str, Any]] = {}
    if is_full_market_context and db_path.exists():
        try:
            with db.get_conn(db_path) as _conn_sym:
                for _r_sym in _conn_sym.execute(
                    "SELECT code, name, market, sector, is_etf, market_cap, close, change_pct, volume, trading_value, updated_at FROM symbols"
                ).fetchall():
                    db_sym_meta[str(_r_sym["code"])] = {
                        "code": str(_r_sym["code"]),
                        "name": str(_r_sym["name"] or ""),
                        "market": str(_r_sym["market"] or ""),
                        "sector": str(_r_sym["sector"] or ""),
                        "is_etf": int(_r_sym["is_etf"] or 0),
                        "market_cap": int(_r_sym["market_cap"] or 0),
                        "close": _r_sym["close"],
                        "change_pct": _r_sym["change_pct"],
                        "volume": _r_sym["volume"],
                        "trading_value": _r_sym["trading_value"],
                        "updated_at": str(_r_sym["updated_at"] or ""),
                    }
        except Exception as exc:
            raise RuntimeError(f"릴리스 검증 실패: 심볼 메타 원장 조회 오류: {exc}") from exc

    index_codes: set[str] = set()
    for it in items_list:
        if not isinstance(it, dict):
            raise RuntimeError("릴리스 검증 실패: stocks_index 항목 형식 오류")
        raw_idx_cd = it.get("code")
        if not isinstance(raw_idx_cd, str) or not raw_idx_cd or raw_idx_cd != raw_idx_cd.strip():
            raise RuntimeError(f"릴리스 검증 실패: stocks_index 항목 code 형식/공백 오류 ({raw_idx_cd!r})")
        cd_i = raw_idx_cd
        if cd_i in index_codes:
            raise RuntimeError(f"릴리스 검증 실패: stocks_index 중복 코드 검출 ({cd_i})")
        index_codes.add(cd_i)
    if len(index_codes) != analyzed_cnt:
        raise RuntimeError(f"릴리스 검증 실패: stocks_index({len(index_codes)}) != analyzed_count({analyzed_cnt})")

    featured_check = parsed["featured_details.json"]
    for f_code, f_obj in featured_check.items():
        if not isinstance(f_code, str) or not f_code or f_code != f_code.strip():
            raise RuntimeError(f"릴리스 검증 실패: featured_details 키 공백/형식 오류 ({f_code!r})")
        if isinstance(f_obj, dict) and f_obj.get("code") is not None and f_obj.get("code") != f_code:
            raise RuntimeError(f"릴리스 검증 실패: featured_details 내부 코드 불일치 key={f_code!r} body={f_obj.get('code')!r}")
        if expected_rel_tag:
            raw_f_tag = f_obj.get("release_tag") if isinstance(f_obj, dict) else None
            if not isinstance(raw_f_tag, str) or raw_f_tag != expected_rel_tag:
                raise RuntimeError(
                    f"릴리스 검증 실패: featured_details({f_code}) 세대 태그 불일치/누락/공백 (got={raw_f_tag!r} expected={expected_rel_tag!r})"
                )

    # Verify ALL 64 deterministic detail shards (00..63), code-set equality, bucket placement, release_tag,
    # AND collect details_by_code for R12/R16 P1-1/P1-2/P1-3 cross-artifact verification!
    stage_details = stage_dir / "details"
    shard_codes: set[str] = set()
    shard_checksums: dict[str, str] = {}
    details_by_code: dict[str, dict[str, Any]] = {}
    chart_ret_raw_by_code: dict[str, float] = {}
    chart_liq_by_code: dict[str, tuple[float, float, int, bool]] = {}
    verified_cls_by_code: dict[str, tuple[bool, bool, bool]] = {}  # (is_etf, is_etn, is_spac)
    for b_idx in range(64):
        bkey = f"{b_idx:02d}"
        bname = f"{bkey}.json"
        sp = stage_details / bname
        if not sp.exists():
            raise RuntimeError(f"릴리스 검증 실패: 상세 샤드 누락 details/{bname}")
        shard_checksums[bname] = _sha256_file(sp)
        try:
            sdata = json.loads(sp.read_text(encoding="utf-8"))
        except Exception as exc:
            raise RuntimeError(f"릴리스 검증 실패: 상세 샤드 JSON 오류 details/{bname}: {exc}") from exc
        if not isinstance(sdata, dict):
            raise RuntimeError(f"릴리스 검증 실패: 상세 샤드 형식 오류 details/{bname}")
        for code, detail_obj in sdata.items():
            if not isinstance(code, str) or not code or code != code.strip():
                raise RuntimeError(f"릴리스 검증 실패: 상세 샤드({bname}) 키 공백/형식 오류 ({code!r})")
            expected_bkt = analyzer.detail_bucket(code)
            if expected_bkt != bkey:
                raise RuntimeError(
                    f"릴리스 검증 실패: 샤드 버킷 불일치 code={code} actual={bkey} expected={expected_bkt}"
                )
            if isinstance(detail_obj, dict) and detail_obj.get("code") is not None and detail_obj.get("code") != code:
                raise RuntimeError(f"릴리스 검증 실패: 샤드 내부 코드 불일치 key={code!r} body={detail_obj.get('code')!r}")
            if expected_rel_tag:
                raw_d_tag = detail_obj.get("release_tag") if isinstance(detail_obj, dict) else None
                if not isinstance(raw_d_tag, str) or raw_d_tag != expected_rel_tag:
                    raise RuntimeError(
                        f"릴리스 검증 실패: 상세 샤드({bname}/{code}) 세대 태그 불일치/누락/공백 (got={raw_d_tag!r} expected={expected_rel_tag!r})"
                    )
            if isinstance(detail_obj, dict):
                details_by_code[code] = detail_obj
                if is_full_market_context:
                    for req_d_fld in ("code", "release_tag", "as_of", "close", "last_vol", "chart"):
                        if req_d_fld not in detail_obj or detail_obj.get(req_d_fld) is None:
                            raise RuntimeError(
                                f"릴리스 검증 실패: 상세 필수 필드 누락 code={code} field={req_d_fld}"
                            )
                    if not _is_finite_num(detail_obj.get("close")) or type(detail_obj.get("last_vol")) is not int or detail_obj["last_vol"] < 0:
                        raise RuntimeError(
                            f"릴리스 검증 실패: 상세 close/last_vol 타입 오류 code={code}"
                        )
                    if type(detail_obj.get("fin_score")) is not int or type(detail_obj.get("rebound_score")) is not int:
                        raise RuntimeError(
                            f"릴리스 검증 실패: 상세 점수 타입 오류 code={code}"
                        )
                    for req_ret_fld in ("ret_1w", "ret_1w_raw", "change_1d", "change_source"):
                        if req_ret_fld not in detail_obj:
                            raise RuntimeError(
                                f"릴리스 검증 실패: 상세 수익률/출처 필드 누락 code={code} field={req_ret_fld}"
                            )
                    d_chg_src_raw = detail_obj.get("change_source")
                    if d_chg_src_raw not in ("official", "ohlcv", "held"):
                        raise RuntimeError(
                            f"릴리스 검증 실패: 상세 change_source 허용값 오류 code={code} ({d_chg_src_raw!r})"
                        )
                    if d_chg_src_raw != "held" and not _is_finite_num(detail_obj.get("change_1d")):
                        raise RuntimeError(
                            f"릴리스 검증 실패: 상세 change_1d 유한 숫자 오류 code={code} ({detail_obj.get('change_1d')!r})"
                        )
                    if d_chg_src_raw == "held" and detail_obj.get("change_1d") is not None:
                        raise RuntimeError(
                            f"릴리스 검증 실패: 상세 change_source='held'에 비null change_1d ({detail_obj.get('change_1d')!r})"
                        )
                    # Codex 6.3 R19 P1-4: ALL 6 classification/eligibility booleans MUST be present and exact bool!
                    for bfld in ("is_etf", "is_etn", "is_spac", "is_stale", "is_low_liquidity", "has_price_discontinuity"):
                        if bfld not in detail_obj or type(detail_obj.get(bfld)) is not bool:
                            raise RuntimeError(
                                f"릴리스 검증 실패: 상세 분류/적격 필드 누락/불리언 오류 code={code} field={bfld} ({detail_obj.get(bfld)!r})"
                            )
                    if not detail_obj.get("has_price_discontinuity"):
                        if not _is_finite_num(detail_obj.get("ret_1w")) or not _is_finite_num(detail_obj.get("ret_1w_raw")):
                            raise RuntimeError(
                                f"릴리스 검증 실패: 상세 주간수익률 유한 숫자 오류 code={code} "
                                f"(ret_1w={detail_obj.get('ret_1w')!r} raw={detail_obj.get('ret_1w_raw')!r})"
                            )
                        if abs(round(float(detail_obj["ret_1w_raw"]), 1) - float(detail_obj["ret_1w"])) > 1e-9:
                            raise RuntimeError(
                                f"릴리스 검증 실패: 상세 ret_1w↔ret_1w_raw 반올림 불일치 code={code} "
                                f"(ret_1w={detail_obj['ret_1w']!r} raw={detail_obj['ret_1w_raw']!r})"
                            )
                    if not isinstance(detail_obj.get("chart"), list) or len(detail_obj["chart"]) == 0:
                        raise RuntimeError(f"릴리스 검증 실패: 상세 차트 배열 누락 code={code}")
                # Check detail <-> chart[-1] price/volume/date/chg equality & per-bar OHLCV schema!
                d_chart = detail_obj.get("chart")
                if isinstance(d_chart, list) and len(d_chart) > 0 and isinstance(d_chart[-1], dict):
                    if is_full_market_context:
                        # Codex 6.3 R17/R18 P1-2 & P1-3: Require valid OHLCV, strict OHLC bounds (l <= o,c <= h),
                        # and strictly ascending bar dates on EVERY chart bar!
                        prev_bar_d = ""
                        for b_pos, bar_o in enumerate(d_chart):
                            if not isinstance(bar_o, dict):
                                raise RuntimeError(f"릴리스 검증 실패: {code}(chart_bar_type idx={b_pos})")
                            bar_d = bar_o.get("d")
                            if not isinstance(bar_d, str) or not bar_d or bar_d != bar_d.strip():
                                raise RuntimeError(f"릴리스 검증 실패: {code}(chart_bar_date idx={b_pos})")
                            if prev_bar_d and bar_d <= prev_bar_d:
                                raise RuntimeError(f"릴리스 검증 실패: {code}(chart_bar_date_order idx={b_pos} {prev_bar_d}>={bar_d})")
                            prev_bar_d = bar_d
                            for pf in ("o", "h", "l", "c"):
                                if not _is_finite_num(bar_o.get(pf)) or float(bar_o[pf]) <= 0:
                                    raise RuntimeError(f"릴리스 검증 실패: {code}(chart_bar_{pf} idx={b_pos} val={bar_o.get(pf)!r})")
                            bo, bh, bl, bc = float(bar_o["o"]), float(bar_o["h"]), float(bar_o["l"]), float(bar_o["c"])
                            if not (bl <= bh and bl <= bo <= bh and bl <= bc <= bh):
                                raise RuntimeError(
                                    f"릴리스 검증 실패: {code}(chart_ohlc_range idx={b_pos} o={bo} h={bh} l={bl} c={bc})"
                                )
                            if type(bar_o.get("v")) is not int or bar_o["v"] < 0:
                                raise RuntimeError(f"릴리스 검증 실패: {code}(chart_bar_v idx={b_pos} val={bar_o.get('v')!r})")
                    ch_last = d_chart[-1]
                    if "last_vol" in detail_obj and ch_last.get("v") is not None:
                        dv_chk = int(detail_obj["last_vol"])
                        cv_chk = int(ch_last["v"])
                        if dv_chk == 2_147_483_647 or cv_chk == 2_147_483_647:
                            raise RuntimeError(
                                f"릴리스 검증 실패: {code}(unresolved_int32_vol {dv_chk}/{cv_chk})"
                            )
                        if cv_chk != dv_chk:
                            raise RuntimeError(
                                f"릴리스 검증 실패: {code}(chart_vol_mismatch {cv_chk}!={dv_chk})"
                            )
                    if "as_of" in detail_obj and ch_last.get("d") is not None:
                        if str(ch_last["d"]).strip() != str(detail_obj["as_of"]).strip():
                            raise RuntimeError(
                                f"릴리스 검증 실패: {code}(chart_date_mismatch {ch_last['d']}!={detail_obj['as_of']})"
                            )
                    if "close" in detail_obj and ch_last.get("c") is not None:
                        if int(round(float(ch_last["c"]))) != int(round(float(detail_obj["close"]))):
                            raise RuntimeError(
                                f"릴리스 검증 실패: {code}(chart_close_mismatch {ch_last['c']}!={detail_obj['close']})"
                            )
                    # Codex 6.3 R17/R18/R19/R20 P1-2: chart[-1].chg parity (supports legitimate change_source='held' with change_1d=None)
                    if is_full_market_context and (("chg" in ch_last) or detail_obj.get("change_source") == "official"):
                        if detail_obj.get("change_source") == "held":
                            if ch_last.get("chg") is not None:
                                raise RuntimeError(
                                    f"릴리스 검증 실패: {code}(chart_chg_mismatch ch={ch_last.get('chg')!r} d=None)"
                                )
                        elif not _is_finite_num(ch_last.get("chg")) or not _strict_json_equal(ch_last.get("chg"), detail_obj.get("change_1d")):
                            raise RuntimeError(
                                f"릴리스 검증 실패: {code}(chart_chg_mismatch ch={ch_last.get('chg')!r} d={detail_obj.get('change_1d')!r})"
                            )
                    # Codex 6.3 R17/R18/R19/R20: Independently recompute ret_1w_raw (strict 1e-4) & 20-bar liquidity
                    if is_full_market_context:
                        if len(d_chart) < 20:
                            raise RuntimeError(f"릴리스 검증 실패: {code}(chart_len_lt_20 len={len(d_chart)})")
                        if not detail_obj.get("has_price_discontinuity"):
                            c_1w_bar = float(d_chart[-6]["c"])
                            c_now_bar = float(ch_last["c"])
                            exp_ret_raw = ((c_now_bar - c_1w_bar) / c_1w_bar) * 100.0
                            if abs(exp_ret_raw - float(detail_obj["ret_1w_raw"])) > 1e-4:
                                raise RuntimeError(
                                    f"릴리스 검증 실패: {code}(chart_ret_1w_mismatch exp={exp_ret_raw:.6f} got={detail_obj['ret_1w_raw']!r})"
                                )
                            chart_ret_raw_by_code[code] = exp_ret_raw

                        # Independently verify 20-bar avg_tval20, median_tval20, zero_vol_days_20d, and is_low_liquidity!
                        last20_bars = d_chart[-20:]
                        tvals20 = [float(b["c"]) * float(b["v"]) for b in last20_bars]
                        calc_avg20 = sum(tvals20) / len(tvals20)
                        st_tvals = sorted(tvals20)
                        n_tv = len(st_tvals)
                        calc_med20 = st_tvals[n_tv // 2] if (n_tv % 2 == 1) else (st_tvals[n_tv // 2 - 1] + st_tvals[n_tv // 2]) / 2.0
                        calc_zdays = sum(1 for b in last20_bars if int(b["v"]) <= 0)
                        calc_low_liq = bool(calc_med20 < 500_000_000 or int(detail_obj["last_vol"]) <= 0 or float(detail_obj["close"]) < 1000)
                        chart_liq_by_code[code] = (calc_avg20, calc_med20, calc_zdays, calc_low_liq)

                        if "avg_tval20" in detail_obj:
                            if not _is_finite_num(detail_obj["avg_tval20"]) or abs(calc_avg20 - float(detail_obj["avg_tval20"])) > max(1000.0, calc_avg20 * 1e-4):
                                raise RuntimeError(f"릴리스 검증 실패: {code}(avg_tval20_mismatch calc={calc_avg20} got={detail_obj['avg_tval20']!r})")
                        if "median_tval20" in detail_obj:
                            if not _is_finite_num(detail_obj["median_tval20"]) or abs(calc_med20 - float(detail_obj["median_tval20"])) > max(1000.0, calc_med20 * 1e-4):
                                raise RuntimeError(f"릴리스 검증 실패: {code}(median_tval20_mismatch calc={calc_med20} got={detail_obj['median_tval20']!r})")
                        if "zero_vol_days_20d" in detail_obj:
                            if type(detail_obj["zero_vol_days_20d"]) is not int or detail_obj["zero_vol_days_20d"] != calc_zdays:
                                raise RuntimeError(f"릴리스 검증 실패: {code}(zero_vol_days_mismatch calc={calc_zdays} got={detail_obj['zero_vol_days_20d']!r})")
                        if detail_obj["is_low_liquidity"] is not calc_low_liq:
                            raise RuntimeError(f"릴리스 검증 실패: {code}(is_low_liquidity_mismatch calc={calc_low_liq} got={detail_obj['is_low_liquidity']!r})")
                        if detail_obj["is_stale"] is not (str(detail_obj["as_of"]).strip() != as_of_date):
                            raise RuntimeError(f"릴리스 검증 실패: {code}(is_stale_mismatch)")
        dup = shard_codes.intersection(sdata.keys())
        if dup:
            raise RuntimeError(f"릴리스 검증 실패: 샤드 코드 중복 {sorted(dup)[:5]}")
        shard_codes.update(sdata.keys())

    if shard_codes != index_codes:
        missing = sorted(index_codes - shard_codes)[:5]
        extra = sorted(shard_codes - index_codes)[:5]
        raise RuntimeError(f"릴리스 검증 실패: 샤드↔색인 코드 불일치 missing={missing} extra={extra}")

    # Phase 2 (Codex 6.3 R8–R11 & R20): Verify strict bool is_intraday_snapshot, DB presence,
    # intraday/closing consistency, >=500 analyzed closing observations, and out-of-analysis INT32_MAX caps!
    INT32_MAX = 2_147_483_647
    raw_intraday = snap_meta.get("is_intraday_snapshot")
    closing_syms: dict[str, tuple[int, int]] = {}
    closing_mismatches: list[str] = []
    sym_int32_flagged: set[str] = set()
    if is_full_market_context:
        if type(raw_intraday) is not bool:
            raise RuntimeError(
                f"릴리스 검증 실패: is_intraday_snapshot 불리언 타입 오류 ({raw_intraday!r})"
            )
        q_upd = str(snap_meta.get("quotes_updated_at") or "").strip()
        if q_upd and len(q_upd) >= 16:
            expected_intraday = (q_upd[:10] == as_of_date and q_upd[11:16] < "15:35")
            if raw_intraday is not expected_intraday:
                raise RuntimeError(
                    f"릴리스 검증 실패: quotes_updated_at({q_upd})와 is_intraday_snapshot({raw_intraday}) 모순"
                )
        if raw_intraday is True:
            if not q_upd or len(q_upd) < 16 or q_upd[:10] != as_of_date or q_upd[11:16] >= "15:35":
                raise RuntimeError(
                    f"릴리스 검증 실패: 장중 플래그(is_intraday_snapshot=True)에 유효한 장중 관측 시각 누락/모순 ({q_upd!r})"
                )
            if not db_path.exists():
                raise RuntimeError(f"릴리스 검증 실패: 장중/마감 일관성 검증용 SQLite DB 부재 ({db_path})")
            try:
                with db.get_conn(db_path) as conn:
                    post_close_cnt = sum(
                        1
                        for (supd,) in conn.execute(
                            "SELECT updated_at FROM symbols WHERE close > 0 AND volume > 0"
                        ).fetchall()
                        if db.is_closing_quote_for_bar(as_of_date, supd)
                    )
            except Exception as exc:
                raise RuntimeError(f"릴리스 검증 실패: 장중/마감 관측 시세 조회 실패: {exc}") from exc
            if post_close_cnt >= 500:
                raise RuntimeError(
                    f"릴리스 검증 실패: DB에 {as_of_date} 15:35 이후 마감 관측 시세({post_close_cnt}건)가 존재하나 "
                    f"is_intraday_snapshot=True로 모순 표기됨"
                )
        else:
            if not db_path.exists():
                raise RuntimeError(f"릴리스 검증 실패: 마감 검증용 SQLite DB 부재 ({db_path})")
            try:
                with db.get_conn(db_path) as conn:
                    for sc, scl, svol, supd in conn.execute(
                        "SELECT code, close, volume, updated_at FROM symbols WHERE close > 0 AND volume > 0"
                    ).fetchall():
                        if db.is_closing_quote_for_bar(as_of_date, supd):
                            closing_syms[str(sc)] = (int(scl), int(svol))
                    for sc_cap, supd_cap in conn.execute(
                        "SELECT code, updated_at FROM symbols WHERE volume = ?",
                        (INT32_MAX,),
                    ).fetchall():
                        if db.is_quote_date_compatible_for_bar(as_of_date, supd_cap):
                            sc_str = str(sc_cap)
                            sym_int32_flagged.add(sc_str)
                            closing_mismatches.append(f"{sc_str}(symbols_int32_cap {INT32_MAX})")
                    for (dc_cap,) in conn.execute(
                        "SELECT code FROM daily_ohlcv WHERE trade_date = ? AND volume = ?",
                        (as_of_date, INT32_MAX),
                    ).fetchall():
                        closing_mismatches.append(f"{dc_cap}(ohlcv_int32_cap {INT32_MAX})")
            except Exception as exc:
                raise RuntimeError(f"릴리스 검증 실패: 마감 관측 시세(symbols) 조회 실패: {exc}") from exc
            if len(closing_syms) < 500:
                raise RuntimeError(
                    f"릴리스 검증 실패: 마감 스냅샷({as_of_date})에 15:35 이후 관측 시세 부족 ({len(closing_syms)}건 < 500)"
                )
            matched_pre_cnt = len(set(closing_syms.keys()) & index_codes)
            if matched_pre_cnt < 500:
                raise RuntimeError(
                    f"릴리스 검증 실패: 마감 스냅샷({as_of_date})의 분석 대조 가능 마감 관측 부족 "
                    f"({matched_pre_cnt}건 < 500, 전체 관측 {len(closing_syms)}건)"
                )
            if closing_mismatches:
                raise RuntimeError(
                    f"릴리스 검증 실패: 마감 시세({as_of_date}) 일봉 미확정/불일치 {len(closing_mismatches)}건 "
                    f"(예: {closing_mismatches[:5]})"
                )

    # Phase 3 (Codex 6.3 R18/R19/R20 P1-2, P1-3 & P1-4): Unified Authoritative SQLite Ledger Reconciliation!
    # - Mandatory symbols row for EVERY analyzed stock (zero bypass via deleting symbols row!)
    # - Mandatory >=25-bar daily_ohlcv ledger for EVERY analyzed stock (zero partial-DB fallback bypass!)
    # - Full 60-bar O/H/L/C/V + trade_date 1:1 direct comparison against daily_ohlcv (with int32-cap reconciliation)
    # - DB-derived bidirectional price discontinuity (in-chart + 61st-bar edge)
    # - DB-derived change_source & change_1d (official / ohlcv / held+None)
    if is_full_market_context:
        try:
            with db.get_conn(db_path) as _ledger_conn:
                for _cd_d, _d_obj in details_by_code.items():
                    if _cd_d not in db_sym_meta:
                        raise RuntimeError(f"릴리스 검증 실패: {_cd_d}(missing_symbol_ledger)")
                    sym_rec = db_sym_meta[_cd_d]
                    sym_nm = sym_rec["name"]
                    sym_mkt = sym_rec["market"]
                    sym_etf = sym_rec["is_etf"]
                    exp_etn = (sym_mkt == "ETN") or ("ETN" in sym_nm.upper())
                    exp_etf = (not exp_etn) and (bool(sym_etf) or sym_mkt == "ETF")
                    exp_spac = analyzer._is_spac_or_preferred(sym_nm, _cd_d)
                    exp_norm_mkt = "ETN" if exp_etn else ("ETF" if exp_etf else sym_mkt)
                    raw_sym_sec = sym_rec["sector"] or "기타"
                    exp_norm_sec = (
                        raw_sym_sec.replace("ETF·", "ETN·", 1)
                        if exp_etn and raw_sym_sec.startswith("ETF·")
                        else (raw_sym_sec if not exp_etn else (raw_sym_sec if raw_sym_sec.startswith("ETN·") else "ETN·기타"))
                    )
                    if _d_obj["is_etf"] is not exp_etf:
                        raise RuntimeError(f"릴리스 검증 실패: {_cd_d}(is_etf_mismatch exp={exp_etf} got={_d_obj['is_etf']!r})")
                    if _d_obj["is_etn"] is not exp_etn:
                        raise RuntimeError(f"릴리스 검증 실패: {_cd_d}(is_etn_mismatch exp={exp_etn} got={_d_obj['is_etn']!r})")
                    if _d_obj["is_spac"] is not exp_spac:
                        raise RuntimeError(f"릴리스 검증 실패: {_cd_d}(is_spac_mismatch exp={exp_spac} got={_d_obj['is_spac']!r})")
                    if str(_d_obj.get("name") or "") != sym_nm:
                        raise RuntimeError(f"릴리스 검증 실패: {_cd_d}(name_ledger_mismatch exp={sym_nm!r} got={_d_obj.get('name')!r})")
                    if str(_d_obj.get("market") or "") != exp_norm_mkt:
                        raise RuntimeError(f"릴리스 검증 실패: {_cd_d}(market_ledger_mismatch exp={exp_norm_mkt!r} got={_d_obj.get('market')!r})")
                    if str(_d_obj.get("sector") or "") != exp_norm_sec:
                        raise RuntimeError(f"릴리스 검증 실패: {_cd_d}(sector_ledger_mismatch exp={exp_norm_sec!r} got={_d_obj.get('sector')!r})")
                    verified_cls_by_code[_cd_d] = (exp_etf, exp_etn, exp_spac)

                    _db_rows_desc = _ledger_conn.execute(
                        "SELECT trade_date, open, high, low, close, volume FROM daily_ohlcv WHERE code = ? AND trade_date <= ? ORDER BY trade_date DESC LIMIT 61",
                        (_cd_d, as_of_date),
                    ).fetchall()
                    if len(_db_rows_desc) < 25:
                        raise RuntimeError(
                            f"릴리스 검증 실패: {_cd_d}(ohlcv_ledger_lt_25 rows={len(_db_rows_desc)})"
                        )
                    _exp_win = list(reversed(_db_rows_desc[:60]))
                    _ch = _d_obj["chart"]
                    if len(_ch) != len(_exp_win):
                        raise RuntimeError(
                            f"릴리스 검증 실패: {_cd_d}(chart_len_mismatch got={len(_ch)} expected={len(_exp_win)})"
                        )
                    if [str(b["d"]) for b in _ch] != [str(r["trade_date"]) for r in _exp_win]:
                        raise RuntimeError(
                            f"릴리스 검증 실패: {_cd_d}(chart_dates_mismatch first={_ch[0]['d']} expected={_exp_win[0]['trade_date']})"
                        )
                    for k_b, (b_ch, r_db) in enumerate(zip(_ch, _exp_win)):
                        if (
                            abs(float(b_ch["o"]) - float(r_db["open"])) > 1e-4
                            or abs(float(b_ch["h"]) - float(r_db["high"])) > 1e-4
                            or abs(float(b_ch["l"]) - float(r_db["low"])) > 1e-4
                            or abs(float(b_ch["c"]) - float(r_db["close"])) > 1e-4
                        ):
                            raise RuntimeError(
                                f"릴리스 검증 실패: {_cd_d}(chart_ohlc_ledger_mismatch idx={k_b} d={r_db['trade_date']})"
                            )
                        exp_v = int(r_db["volume"])
                        if k_b == len(_exp_win) - 1 and exp_v == INT32_MAX:
                            sym_v64 = int(sym_rec.get("volume") or 0)
                            sym_u_raw = str(sym_rec.get("updated_at") or "").strip()
                            sym_c_i = int(sym_rec.get("close") or 0)
                            sym_tv_i = int(sym_rec.get("trading_value") or 0)
                            lo_f, hi_f = float(r_db["low"]), float(r_db["high"])
                            tval_ok = (sym_tv_i <= 0) or (sym_v64 * lo_f <= sym_tv_i * 1.15 and sym_v64 * hi_f >= sym_tv_i * 0.85)
                            if (
                                sym_v64 > INT32_MAX
                                and db.is_quote_date_compatible_for_bar(str(r_db["trade_date"]), sym_u_raw)
                                and sym_c_i == int(round(float(r_db["close"])))
                                and tval_ok
                            ):
                                exp_v = sym_v64
                        if type(b_ch.get("v")) is not int or b_ch["v"] != exp_v:
                            raise RuntimeError(
                                f"릴리스 검증 실패: {_cd_d}(chart_vol_ledger_mismatch idx={k_b} got={b_ch['v']!r} expected={exp_v})"
                            )

                    # Compute discontinuity & daily change directly from verified SQLite ledger closes!
                    _in_ch_jump = any(
                        abs((float(_exp_win[k]["close"]) - float(_exp_win[k - 1]["close"])) / float(_exp_win[k - 1]["close"]) * 100.0) > 35.0
                        for k in range(1, len(_exp_win))
                    )
                    _edge_jump = False
                    if len(_db_rows_desc) > 60 and _db_rows_desc[60]["close"] and float(_db_rows_desc[60]["close"]) > 0:
                        _p61 = float(_db_rows_desc[60]["close"])
                        _edge_jump = abs((float(_exp_win[0]["close"]) - _p61) / _p61 * 100.0) > 35.0
                    _exp_disc = _in_ch_jump or _edge_jump
                    if _d_obj["has_price_discontinuity"] is not _exp_disc:
                        if _exp_disc:
                            raise RuntimeError(
                                f"릴리스 검증 실패: {_cd_d}(price_discontinuity_flag_false in_chart={_in_ch_jump} edge61={_edge_jump})"
                            )
                        raise RuntimeError(f"릴리스 검증 실패: {_cd_d}(false_price_discontinuity_flag)")

                    # Independently derive expected change_source & change_1d from DB symbols + DB OHLCV closes!
                    db_c_last = float(_exp_win[-1]["close"])
                    db_c_prev = float(_exp_win[-2]["close"])
                    db_d_last = str(_exp_win[-1]["trade_date"])
                    exp_off = analyzer._resolve_official_chg_1d(sym_rec, db_c_last, bar_date=db_d_last)
                    raw_chg_ex = ((db_c_last - db_c_prev) / db_c_prev) * 100.0
                    if exp_off is not None:
                        exp_src = "official"
                        exp_chg: float | None = round(float(exp_off), 2)
                    elif abs(raw_chg_ex) > 35.0:
                        exp_src = "held"
                        exp_chg = None
                    else:
                        exp_src = "ohlcv"
                        exp_chg = round(raw_chg_ex, 2)
                    d_chg_src = _d_obj["change_source"]
                    if d_chg_src != exp_src:
                        raise RuntimeError(
                            f"릴리스 검증 실패: {_cd_d}(change_source_mismatch got={d_chg_src!r} expected={exp_src!r})"
                        )
                    if exp_chg is None:
                        if _d_obj.get("change_1d") is not None:
                            raise RuntimeError(
                                f"릴리스 검증 실패: {_cd_d}(held_change_1d_nonnull got={_d_obj.get('change_1d')!r})"
                            )
                    elif abs(exp_chg - float(_d_obj["change_1d"])) > 1e-6:
                        tok = "official_change_1d_mismatch" if exp_src == "official" else "ohlcv_change_1d_mismatch"
                        raise RuntimeError(
                            f"릴리스 검증 실패: {_cd_d}({tok} db={exp_chg} got={_d_obj['change_1d']!r})"
                        )
        except RuntimeError:
            raise
        except Exception as exc:
            raise RuntimeError(f"릴리스 검증 실패: 가격 단절 원장(daily_ohlcv.trade_date) 조회 오류: {exc}") from exc

    # Codex 6.3 R18/R19 P1-2 & P1-4: Independently recompute eligible corporate population from DB/chart-verified
    # classification booleans & cross-check corp_liquid_count AND per-stock stocks_index.is_corp_eligible!
    expected_corp_eligible_codes: set[str] | None = None
    if is_full_market_context:
        expected_corp_eligible_codes = set()
        for _cd_e, _d_e in details_by_code.items():
            _v_etf, _v_etn, _v_spac = verified_cls_by_code.get(_cd_e, (True, True, True))
            if (
                _v_etf
                or _v_etn
                or _v_spac
                or (str(_d_e.get("as_of") or "").strip() != as_of_date)
                or _d_e["has_price_discontinuity"]
                or int(_d_e.get("last_vol") or 0) <= 0
            ):
                continue
            _liq_e = chart_liq_by_code.get(_cd_e)
            if _liq_e is not None and _liq_e[0] >= analyzer.MIN_AVG_TRADING_VALUE_KRW:
                expected_corp_eligible_codes.add(_cd_e)
        if snap_meta.get("corp_liquid_count") != len(expected_corp_eligible_codes):
            raise RuntimeError(
                f"릴리스 검증 실패: corp_liquid_count 독립 재계산 불일치 "
                f"(meta={snap_meta.get('corp_liquid_count')!r} expected={len(expected_corp_eligible_codes)})"
            )

    # Codex 6.3 R12/R13/R16/R17/R18 P1-1/P1-2: Enforce full-market schema, strict non-bool numeric types,
    # per-stock is_corp_eligible parity, and deep strict equality across snapshot tabs <-> stocks_index <-> featured <-> shards!
    for idx_it in items_list:
        cd_i = idx_it["code"]
        d_obj = details_by_code.get(cd_i)
        if not isinstance(d_obj, dict):
            raise RuntimeError(f"릴리스 검증 실패: 색인 종목 상세 누락 code={cd_i}")
        if is_full_market_context:
            for req_idx_fld in ("close", "as_of", "fin_score", "rebound_score"):
                if req_idx_fld not in idx_it or idx_it.get(req_idx_fld) is None:
                    raise RuntimeError(
                        f"릴리스 검증 실패: 색인 필수 필드 누락 code={cd_i} field={req_idx_fld}"
                    )
                val_i = idx_it.get(req_idx_fld)
                if req_idx_fld == "close" and not _is_finite_num(val_i):
                    raise RuntimeError(
                        f"릴리스 검증 실패: 색인 {req_idx_fld} 유한 숫자 타입 오류 code={cd_i} ({val_i!r})"
                    )
                if req_idx_fld in ("fin_score", "rebound_score") and type(val_i) is not int:
                    raise RuntimeError(
                        f"릴리스 검증 실패: 색인 {req_idx_fld} 정수 타입 오류 code={cd_i} ({val_i!r})"
                    )
                if not _strict_json_equal(val_i, d_obj.get(req_idx_fld)):
                    raise RuntimeError(
                        f"릴리스 검증 실패: 색인↔상세 {req_idx_fld} 불일치 code={cd_i} "
                        f"(idx={val_i!r} != detail={d_obj.get(req_idx_fld)!r})"
                    )
            # Codex 6.3 R20 P1-2: Allow legitimate change_1d=None in stocks_index ONLY when change_source == 'held'!
            if "change_1d" not in idx_it:
                raise RuntimeError(f"릴리스 검증 실패: 색인 필수 필드 누락 code={cd_i} field=change_1d")
            idx_chg1d = idx_it.get("change_1d")
            if d_obj.get("change_source") == "held":
                if idx_chg1d is not None:
                    raise RuntimeError(
                        f"릴리스 검증 실패: 색인 change_1d 불일치(held는 None 필수) code={cd_i} ({idx_chg1d!r})"
                    )
            else:
                if idx_chg1d is None:
                    raise RuntimeError(f"릴리스 검증 실패: 색인 필수 필드 누락 code={cd_i} field=change_1d")
                if not _is_finite_num(idx_chg1d):
                    raise RuntimeError(
                        f"릴리스 검증 실패: 색인 change_1d 유한 숫자 타입 오류 code={cd_i} ({idx_chg1d!r})"
                    )
                if not _strict_json_equal(idx_chg1d, d_obj.get("change_1d")):
                    raise RuntimeError(
                        f"릴리스 검증 실패: 색인↔상세 change_1d 불일치 code={cd_i} "
                        f"(idx={idx_chg1d!r} != detail={d_obj.get('change_1d')!r})"
                    )
            if "ret_1w" not in idx_it:
                raise RuntimeError(f"릴리스 검증 실패: 색인 ret_1w 누락 code={cd_i}")
            idx_ret1w = idx_it.get("ret_1w")
            if idx_ret1w is not None and not _is_finite_num(idx_ret1w):
                raise RuntimeError(f"릴리스 검증 실패: 색인 ret_1w 유한 숫자 타입 오류 code={cd_i} ({idx_ret1w!r})")
            if not _strict_json_equal(idx_ret1w, d_obj.get("ret_1w")):
                raise RuntimeError(
                    f"릴리스 검증 실패: 색인↔상세 ret_1w 불일치 code={cd_i} "
                    f"(idx={idx_ret1w!r} != detail={d_obj.get('ret_1w')!r})"
                )
            if expected_corp_eligible_codes is not None:
                raw_corp_elig = idx_it.get("is_corp_eligible")
                exp_corp_elig = cd_i in expected_corp_eligible_codes
                if type(raw_corp_elig) is not bool or raw_corp_elig is not exp_corp_elig:
                    raise RuntimeError(
                        f"릴리스 검증 실패: 색인 is_corp_eligible 불일치/누락 code={cd_i} "
                        f"(idx={raw_corp_elig!r} expected={exp_corp_elig!r})"
                    )
            for flg in ("is_low_liquidity", "is_stale", "has_price_discontinuity", "is_etf", "is_etn"):
                if flg not in idx_it or type(idx_it.get(flg)) is not bool or idx_it[flg] is not d_obj[flg]:
                    raise RuntimeError(
                        f"릴리스 검증 실패: 색인↔상세 {flg} 누락/불일치 code={cd_i} "
                        f"(idx={idx_it.get(flg)!r} != detail={d_obj.get(flg)!r})"
                    )
            if "change_source" in idx_it and idx_it.get("change_source") != d_obj.get("change_source"):
                raise RuntimeError(
                    f"릴리스 검증 실패: 색인↔상세 change_source 불일치 code={cd_i} "
                    f"(idx={idx_it.get('change_source')!r} != detail={d_obj.get('change_source')!r})"
                )
        for fld in ("name", "market", "sector", "close", "as_of", "last_vol", "fin_score", "rebound_score", "change_1d", "ret_1w"):
            if fld in idx_it:
                v_i = idx_it.get(fld)
                if fld in ("close", "last_vol", "change_1d", "ret_1w") and v_i is not None and not _is_finite_num(v_i):
                    raise RuntimeError(f"릴리스 검증 실패: 색인 {fld} 유한 숫자 타입 오류 code={cd_i} ({v_i!r})")
                if fld in ("close", "last_vol", "fin_score", "rebound_score") and v_i is not None and type(v_i) is not int:
                    raise RuntimeError(f"릴리스 검증 실패: 색인 {fld} 정수 타입 오류 code={cd_i} ({v_i!r})")
                if fld not in d_obj or not _strict_json_equal(v_i, d_obj.get(fld)):
                    raise RuntimeError(
                        f"릴리스 검증 실패: 색인↔상세 {fld} 누락/불일치 code={cd_i} "
                        f"(idx={v_i!r} != detail={d_obj.get(fld)!r})"
                    )
            elif is_full_market_context and fld in ("name", "market", "sector"):
                raise RuntimeError(f"릴리스 검증 실패: 색인 필수 식별필드 누락 code={cd_i} field={fld}")

    featured_raw = parsed["featured_details.json"]
    if isinstance(featured_raw, dict):
        for f_code, f_obj in featured_raw.items():
            d_obj = details_by_code.get(f_code)
            if not isinstance(d_obj, dict):
                raise RuntimeError(f"릴리스 검증 실패: featured_details 미등록 코드 ({f_code})")
            if not isinstance(f_obj, dict):
                raise RuntimeError(f"릴리스 검증 실패: featured_details 항목 형식 오류 ({f_code})")
            if is_full_market_context:
                # Codex 6.3 R16/R17 P1-1/P1-2: Strict type-preserving deep equality (catches False==0.0 / True==1.0!)
                if not _strict_json_equal(f_obj, d_obj):
                    diff_keys = sorted(
                        k for k in (set(f_obj.keys()) | set(d_obj.keys()))
                        if (k in f_obj) != (k in d_obj) or not _strict_json_equal(f_obj.get(k), d_obj.get(k))
                    )[:5]
                    raise RuntimeError(
                        f"릴리스 검증 실패: featured↔상세 불일치 code={f_code} fields={diff_keys}"
                    )
            else:
                for fld in ("close", "last_vol", "as_of", "fin_score", "rebound_score", "ret_1w", "ret_1w_raw", "change_1d", "chart"):
                    if (fld in f_obj) or (fld in d_obj):
                        if (fld not in f_obj) or (fld not in d_obj) or not _strict_json_equal(f_obj.get(fld), d_obj.get(fld)):
                            raise RuntimeError(
                                f"릴리스 검증 실패: featured↔상세 {fld} 누락/불일치 code={f_code}"
                            )

    # Codex 6.3 R14/R15/R16/R17 P1-1, P1-2 & P1-3: Strict code whitespace, all-tab uniqueness,
    # contiguous 1..N ranks, mandatory return-field strict types & equality, AND independent chart-based recomputation
    # of weekly_surge threshold (15% / 10% fallback), raw returns, liquidity, meta count, & exact ordered population!
    if "tabs" in snap_check and not isinstance(snap_check.get("tabs"), dict):
        raise RuntimeError("릴리스 검증 실패: snapshot.tabs 형식 오류")
    if isinstance(snap_tabs, dict):
        active_member_tabs = ("top30", "top100", "weekly_surge", "watch_candidates", "etf_rebound")
        ranked_tabs = ("top30", "top100", "weekly_surge", "watch_candidates")
        expected_surge_thr: float = float(analyzer.SURGE_1W_PCT)
        expected_surge_codes: list[str] | None = None

        if is_full_market_context:
            # Independently recompute eligible weekly_surge pool & threshold from VERIFIED CHART + DB VALUES!
            corp_eligible_details = []
            for cd_e in (expected_corp_eligible_codes or set()):
                liq_t = chart_liq_by_code.get(cd_e)
                if liq_t is None:
                    continue
                c_avg20, c_med20, _, c_low_liq = liq_t
                if c_low_liq or cd_e not in chart_ret_raw_by_code:
                    continue
                corp_eligible_details.append((cd_e, chart_ret_raw_by_code[cd_e], c_med20, c_avg20))

            exp_pool = [t for t in corp_eligible_details if t[1] >= float(analyzer.SURGE_1W_PCT)]
            expected_surge_thr = float(analyzer.SURGE_1W_PCT)
            if len(exp_pool) < 10:
                exp_pool = [t for t in corp_eligible_details if t[1] >= 10.0]
                expected_surge_thr = 10.0
            exp_pool.sort(key=lambda t: (t[1], t[2], t[3]), reverse=True)
            expected_surge_codes = [t[0] for t in exp_pool]

            surge_thr_raw = snap_meta.get("weekly_surge_threshold")
            if not _is_finite_num(surge_thr_raw) or abs(float(surge_thr_raw) - expected_surge_thr) > 1e-9:
                raise RuntimeError(
                    f"릴리스 검증 실패: weekly_surge_threshold 변조/불일치 "
                    f"(got={surge_thr_raw!r} expected={expected_surge_thr!r})"
                )
            surge_cnt_meta = snap_meta.get("weekly_surge_count")
            ws_rows_chk = snap_tabs.get("weekly_surge")
            if not isinstance(ws_rows_chk, list):
                raise RuntimeError("릴리스 검증 실패: snapshot.tabs.weekly_surge 배열 누락")
            if type(surge_cnt_meta) is not int or surge_cnt_meta != len(ws_rows_chk) or surge_cnt_meta != len(expected_surge_codes):
                raise RuntimeError(
                    f"릴리스 검증 실패: weekly_surge_count 불일치 "
                    f"(meta={surge_cnt_meta!r} tab={len(ws_rows_chk)} expected={len(expected_surge_codes)})"
                )
            surge_thr = expected_surge_thr
        else:
            surge_thr_raw = snap_meta.get("weekly_surge_threshold")
            if surge_thr_raw is not None:
                if not _is_finite_num(surge_thr_raw) or float(surge_thr_raw) not in (float(analyzer.SURGE_1W_PCT), 10.0):
                    raise RuntimeError(
                        f"릴리스 검증 실패: weekly_surge_threshold 허용 범위 위반 ({surge_thr_raw!r})"
                    )
                surge_thr = float(surge_thr_raw)
            else:
                surge_thr = float(analyzer.SURGE_1W_PCT)
            if "weekly_surge_count" in snap_meta:
                ws_cnt_raw = snap_meta.get("weekly_surge_count")
                ws_list_raw = snap_tabs.get("weekly_surge") or []
                if type(ws_cnt_raw) is not int or ws_cnt_raw != len(ws_list_raw):
                    raise RuntimeError(
                        f"릴리스 검증 실패: weekly_surge_count 불일치 (meta={ws_cnt_raw!r} tab={len(ws_list_raw)})"
                    )

        for tname, trows in snap_tabs.items():
            if not isinstance(trows, list):
                raise RuntimeError(f"릴리스 검증 실패: 스냅샷 탭({tname}) 배열 형식 오류")
            seen_tab_codes: set[str] = set()
            prev_surge_ret: float | None = None
            for r_idx, row in enumerate(trows):
                if not isinstance(row, dict):
                    raise RuntimeError(f"릴리스 검증 실패: 스냅샷 탭({tname}) 항목 형식 오류 (idx={r_idx})")
                raw_code = row.get("code")
                if not isinstance(raw_code, str) or not raw_code or raw_code != raw_code.strip():
                    raise RuntimeError(f"릴리스 검증 실패: 스냅샷 탭({tname}) 종목코드 형식/공백 오류 (idx={r_idx}, code={raw_code!r})")
                r_cd = raw_code
                if r_cd in seen_tab_codes:
                    raise RuntimeError(f"릴리스 검증 실패: 스냅샷 탭({tname}) 중복 종목코드 ({r_cd})")
                seen_tab_codes.add(r_cd)
                d_obj = details_by_code.get(r_cd)
                if d_obj is None:
                    if tname in active_member_tabs:
                        raise RuntimeError(f"릴리스 검증 실패: 스냅샷 탭({tname}) 미등록 코드 ({r_cd})")
                    if is_full_market_context:
                        for req_out_fld in ("name", "close"):
                            if req_out_fld not in row or row.get(req_out_fld) in (None, ""):
                                raise RuntimeError(
                                    f"릴리스 검증 실패: 스냅샷({tname}) 필수 필드 누락 code={r_cd} field={req_out_fld}"
                                )
                    continue
                if is_full_market_context:
                    # Codex 6.3 R21 P1-03: Enforce DB-verified corp eligibility on top30/top100/watch_candidates
                    # and DB-verified ETF status on etf_rebound!
                    if tname in ("top30", "top100", "watch_candidates") and expected_corp_eligible_codes is not None:
                        if r_cd not in expected_corp_eligible_codes:
                            raise RuntimeError(
                                f"릴리스 검증 실패: 스냅샷({tname}) 부적격 종목 편입 code={r_cd}"
                            )
                    elif tname == "etf_rebound":
                        v_etf_r, _, _ = verified_cls_by_code.get(r_cd, (False, False, False))
                        if not v_etf_r or d_obj.get("is_stale") or d_obj.get("has_price_discontinuity"):
                            raise RuntimeError(
                                f"릴리스 검증 실패: 스냅샷(etf_rebound) 비ETF/부적격 종목 편입 code={r_cd}"
                            )
                    req_fields: tuple[str, ...] = ("name", "market", "close", "change_1d", "fin_score", "rebound_score")
                    if tname in ("top30", "top100", "watch_candidates"):
                        req_fields = ("rank", "name", "market", "close", "change_1d", "fin_score", "rebound_score")
                    elif tname == "weekly_surge":
                        req_fields = ("rank", "name", "market", "close", "change_1d", "ret_1w", "fin_score", "rebound_score")
                    elif tname == "weekly_changes":
                        req_fields = ("name", "close", "change_1d")
                    for req_t_fld in req_fields:
                        val_t = row.get(req_t_fld)
                        if req_t_fld == "change_1d" and tname == "weekly_changes" and d_obj.get("change_source") == "held":
                            if req_t_fld not in row or val_t is not None:
                                raise RuntimeError(
                                    f"릴리스 검증 실패: 스냅샷({tname}) change_1d 불일치(held는 None 필수) code={r_cd}"
                                )
                            continue
                        if req_t_fld not in row or val_t is None or (isinstance(val_t, str) and not val_t.strip()):
                            raise RuntimeError(
                                f"릴리스 검증 실패: 스냅샷({tname}) 필수 필드 누락 code={r_cd} field={req_t_fld}"
                            )
                    if "ret_1w" not in row:
                        raise RuntimeError(
                            f"릴리스 검증 실패: 스냅샷({tname}) ret_1w 키 누락 code={r_cd}"
                        )
                    if tname in ranked_tabs:
                        expected_rank = r_idx + 1
                        if type(row.get("rank")) is not int or row["rank"] != expected_rank:
                            raise RuntimeError(
                                f"릴리스 검증 실패: 스냅샷({tname}) rank 연속성/유일성 오류 code={r_cd} "
                                f"rank={row.get('rank')!r} expected={expected_rank}"
                            )
                if tname == "weekly_surge":
                    if "rank" in row or is_full_market_context:
                        expected_rank = r_idx + 1
                        if type(row.get("rank")) is not int or row["rank"] != expected_rank:
                            raise RuntimeError(
                                f"릴리스 검증 실패: 스냅샷(weekly_surge) rank 연속성/유일성 오류 code={r_cd} "
                                f"rank={row.get('rank')!r} expected={expected_rank}"
                            )
                    if "ret_1w" not in row or "ret_1w" not in d_obj:
                        raise RuntimeError(
                            f"릴리스 검증 실패: 스냅샷(weekly_surge)↔상세 ret_1w 누락 code={r_cd}"
                        )
                    rv = row.get("ret_1w")
                    if not _is_finite_num(rv):
                        raise RuntimeError(
                            f"릴리스 검증 실패: 스냅샷(weekly_surge) ret_1w 유한 숫자 오류 code={r_cd} ({rv!r})"
                        )
                    rv_f = float(rv)
                    if rv_f < surge_thr:
                        raise RuntimeError(
                            f"릴리스 검증 실패: 스냅샷(weekly_surge) 편입 기준 미달 code={r_cd} ({rv_f} < {surge_thr})"
                        )
                    if "ret_1w_raw" in d_obj:
                        raw_v = d_obj.get("ret_1w_raw")
                        if not _is_finite_num(raw_v) or float(raw_v) < surge_thr:
                            raise RuntimeError(
                                f"릴리스 검증 실패: 스냅샷(weekly_surge) ret_1w_raw 기준 미달/오류 code={r_cd} ({raw_v!r} < {surge_thr})"
                            )
                        if abs(round(float(raw_v), 1) - rv_f) > 1e-9:
                            raise RuntimeError(
                                f"릴리스 검증 실패: 스냅샷(weekly_surge) ret_1w↔ret_1w_raw 불일치 code={r_cd} ({rv_f!r} vs {raw_v!r})"
                            )
                    if ("change_1d" in row) or ("change_1d" in d_obj) or is_full_market_context:
                        if ("change_1d" not in row) or ("change_1d" not in d_obj) or not _is_finite_num(row.get("change_1d")):
                            raise RuntimeError(
                                f"릴리스 검증 실패: 스냅샷(weekly_surge) change_1d 누락/형식 오류 code={r_cd}"
                            )
                    if prev_surge_ret is not None and rv_f > prev_surge_ret + 1e-9:
                        raise RuntimeError(
                            f"릴리스 검증 실패: 스냅샷(weekly_surge) 수익률 내림차순 위반 code={r_cd} ({rv_f} > {prev_surge_ret})"
                        )
                    prev_surge_ret = rv_f

                for fld in ("name", "market", "sector", "close", "as_of", "last_vol", "fin_score", "rebound_score", "ret_1w", "change_1d"):
                    must_match = is_full_market_context and fld in ("name", "market", "sector", "close", "fin_score", "rebound_score", "ret_1w", "change_1d") and (
                        tname != "weekly_changes" or fld in ("name", "market", "sector", "close", "ret_1w", "change_1d")
                    )
                    if must_match:
                        if fld not in row or fld not in d_obj:
                            raise RuntimeError(
                                f"릴리스 검증 실패: 스냅샷({tname})↔상세 {fld} 누락 code={r_cd}"
                            )
                    if fld in row and fld in d_obj:
                        rv_c = row.get(fld)
                        dv_c = d_obj.get(fld)
                        if fld in ("close", "last_vol", "ret_1w", "change_1d") and rv_c is not None:
                            if not _is_finite_num(rv_c):
                                raise RuntimeError(
                                    f"릴리스 검증 실패: 스냅샷({tname}) {fld} 유한 숫자 오류 code={r_cd} ({rv_c!r})"
                                )
                        if fld in ("close", "last_vol", "fin_score", "rebound_score") and rv_c is not None and type(rv_c) is not int:
                            raise RuntimeError(
                                f"릴리스 검증 실패: 스냅샷({tname}) {fld} 정수 타입 오류 code={r_cd} ({rv_c!r})"
                            )
                        if not _strict_json_equal(rv_c, dv_c):
                            raise RuntimeError(
                                f"릴리스 검증 실패: 스냅샷({tname})↔상세 {fld} 불일치 code={r_cd} "
                                f"(tab={rv_c!r} != detail={dv_c!r})"
                            )
                    elif fld in ("ret_1w", "change_1d") and (fld in row) and (fld not in d_obj):
                        raise RuntimeError(
                            f"릴리스 검증 실패: 상세 샤드 {fld} 누락 code={r_cd} (tab={tname})"
                        )

        if expected_surge_codes is not None:
            actual_surge_codes = [row["code"] for row in (snap_tabs.get("weekly_surge") or [])]
            if actual_surge_codes != expected_surge_codes:
                missing_s = sorted(set(expected_surge_codes) - set(actual_surge_codes))[:5]
                extra_s = sorted(set(actual_surge_codes) - set(expected_surge_codes))[:5]
                raise RuntimeError(
                    f"릴리스 검증 실패: weekly_surge 독립 재계산 명단/정렬 불일치 "
                    f"(actual={len(actual_surge_codes)} expected={len(expected_surge_codes)} "
                    f"missing={missing_s} extra={extra_s})"
                )

        # Codex 6.3 R22 P1-04: Independently recompute candidate pools, sort keys, and EXACT expected row counts
        # for top30, top100, watch_candidates, and etf_rebound from verified DB/chart details!
        if is_full_market_context and expected_corp_eligible_codes is not None:
            def _tab_avg20(cd_k: str) -> int:
                return int(chart_liq_by_code[cd_k][0])

            def _tab_mcap(cd_k: str) -> int:
                return int((db_sym_meta.get(cd_k) or {}).get("market_cap") or 0)

            def _verify_recomputed_tab(
                t_label: str,
                pool_codes: list[str],
                key_fn,
                limit_n: int,
            ) -> None:
                pool_set = set(pool_codes)
                sorted_pool = sorted(pool_codes, key=key_fn, reverse=True)
                exp_n = min(limit_n, len(sorted_pool))
                actual_codes = [row["code"] for row in (snap_tabs.get(t_label) or [])]
                if len(actual_codes) != exp_n:
                    raise RuntimeError(
                        f"릴리스 검증 실패: {t_label} 기대 행 수 불일치 "
                        f"(actual={len(actual_codes)} expected={exp_n}, pool={len(sorted_pool)})"
                    )
                bad_members = [c for c in actual_codes if c not in pool_set]
                if bad_members:
                    raise RuntimeError(
                        f"릴리스 검증 실패: {t_label} 탭 선정 기준 위반 종목 혼입 ({bad_members[:5]})"
                    )
                if [key_fn(c) for c in actual_codes] != [key_fn(c) for c in sorted_pool[:exp_n]]:
                    raise RuntimeError(
                        f"릴리스 검증 실패: {t_label} 독립 재계산 정렬/상위 선정 불일치"
                    )

            corp_sorted_pool = sorted(expected_corp_eligible_codes)
            top30_pool_cds = [
                c for c in corp_sorted_pool
                if (
                    type(details_by_code[c].get("rebound_score")) is int
                    and details_by_code[c]["rebound_score"] >= 3
                    and _is_finite_num(details_by_code[c].get("dd_1y"))
                    and _is_finite_num(details_by_code[c].get("dd_5y"))
                    and (float(details_by_code[c]["dd_1y"]) <= -10.0 or float(details_by_code[c]["dd_5y"]) <= -25.0)
                )
            ]
            _verify_recomputed_tab(
                "top30",
                top30_pool_cds,
                lambda c: (
                    int(details_by_code[c]["fin_score"]),
                    int(details_by_code[c]["rebound_score"]),
                    0 if details_by_code[c].get("is_surge") else 1,
                    _tab_mcap(c),
                    _tab_avg20(c),
                ),
                30,
            )

            top100_pool_cds = [
                c for c in corp_sorted_pool
                if (
                    type(details_by_code[c].get("rebound_score")) is int
                    and details_by_code[c]["rebound_score"] >= 3
                )
            ]
            _verify_recomputed_tab(
                "top100",
                top100_pool_cds,
                lambda c: (
                    int(details_by_code[c]["rebound_score"]),
                    int(details_by_code[c]["fin_score"]),
                    0 if details_by_code[c].get("is_surge") else 1,
                    _tab_avg20(c),
                ),
                100,
            )

            watch_pool_cds = [
                c for c in corp_sorted_pool
                if (
                    type(details_by_code[c].get("fin_score")) is int
                    and details_by_code[c]["fin_score"] >= 3
                    and type(details_by_code[c].get("rebound_score")) is int
                    and details_by_code[c]["rebound_score"] in (1, 2)
                    and _is_finite_num(details_by_code[c].get("dd_1y"))
                    and _is_finite_num(details_by_code[c].get("dd_5y"))
                    and (float(details_by_code[c]["dd_1y"]) <= -15.0 or float(details_by_code[c]["dd_5y"]) <= -30.0)
                )
            ]
            _verify_recomputed_tab(
                "watch_candidates",
                watch_pool_cds,
                lambda c: (
                    int(details_by_code[c]["fin_score"]),
                    -float(details_by_code[c]["dd_1y"]),
                    _tab_mcap(c),
                ),
                60,
            )

            etf_pool_cds = [
                c for c, d_e in details_by_code.items()
                if (
                    verified_cls_by_code.get(c, (False, False, False))[0]
                    and not d_e.get("is_stale")
                    and not d_e.get("has_price_discontinuity")
                    and int(d_e.get("last_vol") or 0) > 0
                    and type(d_e.get("rebound_score")) is int
                    and d_e["rebound_score"] >= 4
                    and c in chart_liq_by_code
                    and _tab_avg20(c) >= 500_000_000
                )
            ]
            _verify_recomputed_tab(
                "etf_rebound",
                etf_pool_cds,
                lambda c: (
                    int(details_by_code[c]["rebound_score"]),
                    _tab_avg20(c),
                ),
                20,
            )

    # Phase 4b: Closing price/date/volume cross-check against verified 15:35+ symbols observations!
    if is_full_market_context and raw_intraday is False:
        matched_closing_cnt = 0
        for cd2, d2 in details_by_code.items():
            d_as_of = str(d2.get("as_of") or "").strip()
            d_cl = int(round(float(d2.get("close") or 0)))
            d_vol = int(d2.get("last_vol") or 0)
            chart_arr = d2.get("chart")
            has_chart = isinstance(chart_arr, list) and len(chart_arr) > 0 and isinstance(chart_arr[-1], dict)
            chart_last_d = str(chart_arr[-1].get("d") or "").strip() if has_chart else ""
            chart_last_v = int(chart_arr[-1].get("v") or 0) if has_chart else -1
            chart_last_c = int(round(float(chart_arr[-1].get("c") or 0))) if has_chart else -1
            if d_vol == INT32_MAX or chart_last_v == INT32_MAX:
                closing_mismatches.append(f"{cd2}(unresolved_int32_vol {d_vol}/{chart_last_v})")
                continue
            if not has_chart:
                closing_mismatches.append(f"{cd2}(missing_chart)")
                continue
            if chart_last_d != d_as_of:
                closing_mismatches.append(f"{cd2}(chart_date_mismatch {chart_last_d}!={d_as_of})")
                continue
            if chart_last_v != d_vol:
                closing_mismatches.append(f"{cd2}(chart_vol_mismatch {chart_last_v}!={d_vol})")
                continue
            if chart_last_c != d_cl:
                closing_mismatches.append(f"{cd2}(chart_close_mismatch {chart_last_c}!={d_cl})")
                continue
            if cd2 not in closing_syms:
                continue
            matched_closing_cnt += 1
            s_cl, s_vol = closing_syms[cd2]
            if s_vol == INT32_MAX:
                if cd2 not in sym_int32_flagged:
                    closing_mismatches.append(f"{cd2}(symbols_int32_cap {s_vol})")
            elif d_as_of != as_of_date:
                closing_mismatches.append(f"{cd2}(stale_date {d_as_of}!={as_of_date})")
            elif chart_last_d != as_of_date:
                closing_mismatches.append(f"{cd2}(chart_stale_date {chart_last_d}!={as_of_date})")
            elif s_vol > 0 and d_vol < s_vol:
                closing_mismatches.append(f"{cd2}(stale_vol {d_vol}<{s_vol}, close {d_cl}/{s_cl})")
            elif d_cl != s_cl and d_vol == s_vol:
                closing_mismatches.append(f"{cd2}(close {d_cl}!={s_cl} at vol {d_vol})")
        if matched_closing_cnt < 500:
            raise RuntimeError(
                f"릴리스 검증 실패: 마감 스냅샷({as_of_date})의 분석 대조 가능 마감 관측 부족 "
                f"({matched_closing_cnt}건 < 500, 전체 관측 {len(closing_syms)}건)"
            )
        if closing_mismatches:
            raise RuntimeError(
                f"릴리스 검증 실패: 마감 시세({as_of_date}) 일봉 미확정/불일치 {len(closing_mismatches)}건 "
                f"(예: {closing_mismatches[:5]})"
            )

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
    # Codex 6.3 R15 P0-1: Mark stage_dir as .uncommitted BEFORE writing release.json so ?r=run<N>_... CANNOT serve it until Phase 2 commits!
    uncommitted_marker = stage_dir / ".uncommitted"
    uncommitted_marker.write_text(f"{run_id}\n", encoding="utf-8")
    (stage_dir / "release.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # External active pointer lives OUTSIDE latest_dir so concurrent GETs never see latest_dir missing during rename!
    parent = latest_dir.parent
    parent.mkdir(parents=True, exist_ok=True)
    ext_pointer_path = parent / "current_release.json"

    # Codex 6.3 R13 P0-1: Guard external pointer initialization against stale/mismatched latest/current.json!
    # Cross-check latest/current.json, latest/release.json, immutable release dir, AND SQLite active_releases BEFORE
    # creating any guard pointer, and restore original absent pointer state on rollback!
    created_guard_ptr = False
    guard_is_legacy_snapshot = False
    if latest_dir.exists() and not (latest_dir / ".uncommitted").exists() and not ext_pointer_path.exists():
        db_active_rid: int | None = None
        if db_path.exists():
            try:
                with db.get_conn(db_path) as conn:
                    row_act = conn.execute(
                        "SELECT run_id FROM active_releases ORDER BY as_of_date DESC, run_id DESC LIMIT 1"
                    ).fetchone()
                    if row_act and row_act[0] is not None:
                        db_active_rid = int(row_act[0])
            except Exception:
                db_active_rid = None

        lat_cur_path = latest_dir / "current.json"
        lat_rel_path = latest_dir / "release.json"
        has_any_lat_meta = lat_cur_path.exists() or lat_rel_path.exists()
        prev_rel_name = None

        if has_any_lat_meta:
            try:
                cur_prev = json.loads(lat_cur_path.read_text(encoding="utf-8")) if lat_cur_path.exists() else None
            except Exception:
                cur_prev = None
            try:
                rel_prev = json.loads(lat_rel_path.read_text(encoding="utf-8")) if lat_rel_path.exists() else None
            except Exception:
                rel_prev = None
            if isinstance(cur_prev, dict) and isinstance(rel_prev, dict):
                c_rid = cur_prev.get("run_id")
                r_rid = rel_prev.get("run_id")
                c_dir = str(cur_prev.get("release_dir") or "").strip()
                r_dir = str(rel_prev.get("release_dir") or "").strip()
                meta_aligned = (
                    type(c_rid) is int
                    and type(r_rid) is int
                    and c_rid == r_rid
                    and bool(c_dir)
                    and c_dir == r_dir
                    and (db_active_rid is None or c_rid == db_active_rid)
                )
                if meta_aligned:
                    cand_dir = (parent / "releases" / c_dir).resolve()
                    if (
                        cand_dir.parent == (parent / "releases").resolve()
                        and (cand_dir / "snapshot.json").exists()
                        and (cand_dir / "release.json").exists()
                    ):
                        try:
                            cand_rel = json.loads((cand_dir / "release.json").read_text(encoding="utf-8"))
                            exp_sha = str(((cand_rel or {}).get("checksums") or {}).get("snapshot.json") or "").strip().lower()
                            if (
                                isinstance(cand_rel, dict)
                                and cand_rel.get("run_id") == c_rid
                                and exp_sha
                                and _sha256_file(cand_dir / "snapshot.json") == exp_sha
                            ):
                                prev_rel_name = c_dir
                        except Exception:
                            prev_rel_name = None
        elif (latest_dir / "snapshot.json").exists() and db_active_rid is None:
            # Legacy pre-pointer directory (no current.json / release.json / active_releases)
            guard_name = f"prev_guard_{run_id}"
            guard_dir = parent / "releases" / guard_name
            if guard_dir.exists():
                shutil.rmtree(guard_dir, ignore_errors=True)
            guard_dir.parent.mkdir(parents=True, exist_ok=True)
            shutil.copytree(latest_dir, guard_dir)
            prev_rel_name = guard_name
            guard_is_legacy_snapshot = True

        if prev_rel_name:
            guard_meta = {"release_dir": prev_rel_name}
            guard_rel_json = parent / "releases" / prev_rel_name / "release.json"
            if guard_rel_json.exists():
                try:
                    gr = json.loads(guard_rel_json.read_text(encoding="utf-8"))
                    if isinstance(gr, dict):
                        for k in ("run_id", "as_of_date", "promoted_at", "analyzed_count"):
                            if gr.get(k) is not None:
                                guard_meta[k] = gr[k]
                except Exception:
                    pass
            tmp_guard_ptr = parent / f".current_release_init_{run_id}.tmp"
            tmp_guard_ptr.write_text(
                json.dumps(guard_meta, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
            tmp_guard_ptr.replace(ext_pointer_path)
            created_guard_ptr = True

    # Build a complete mirror directory next to latest_dir, then atomically swap with rollback guard
    mirror_dir = parent / f".{latest_dir.name}_staging_{run_id}"
    backup_dir = parent / f".{latest_dir.name}_backup_{run_id}"
    if mirror_dir.exists():
        shutil.rmtree(mirror_dir)
    if backup_dir.exists():
        shutil.rmtree(backup_dir)

    pointer = {
        "run_id": run_id,
        "release_dir": stage_dir.name,
        "as_of_date": as_of_date,
        "promoted_at": manifest["promoted_at"],
        "analyzed_count": analyzed_cnt,
    }

    def _quarantine_failed_stage() -> None:
        """Codex 6.3 R15 P0-1: Strip release.json/current.json and move rolled-back stage_dir out of releases/."""
        for mfn in ("release.json", "current.json"):
            mp = stage_dir / mfn
            if mp.exists():
                try:
                    mp.unlink()
                except OSError:
                    pass
        try:
            releases_root = (parent / "releases").resolve()
            if stage_dir.exists() and stage_dir.resolve().parent == releases_root:
                failed_root = parent / ".failed_releases"
                failed_root.mkdir(parents=True, exist_ok=True)
                q_dst = failed_root / f"{stage_dir.name}_{int(time.time() * 1000)}"
                if q_dst.exists():
                    shutil.rmtree(q_dst, ignore_errors=True)
                _rename_retry(stage_dir, q_dst)
        except Exception:
            pass

    # Phase 1..3 + Unified Pre-Commit Rollback/Cleanup (Codex 6.3 R15/R16 P0-1, P0-2, P2-1):
    # - Mirror keeps .uncommitted (and NO current.json) until AFTER Phase 2 pointer commit!
    # - ANY pre-commit exception (DB staging, copytree, marker write, 1st/2nd rename, pointer replace,
    #   even if rollback itself encounters a Windows lock!) ALWAYS deletes staged DB rows AND quarantines stage_dir!
    # - promote_marker is NEVER removed on failed rollback (rollback_ok == False)!
    # - Post-commit DB commit runs first; any marker/metadata unlink PermissionError raises explicitly (never silently ignored).
    has_tabs = bool(isinstance(snap_tabs, dict) and ("top30" in snap_tabs or "top100" in snap_tabs))
    tabs_bundle = (
        {
            "top30": list(snap_tabs.get("top30", [])),
            "top100": list(snap_tabs.get("top100", [])),
        }
        if has_tabs
        else {}
    )

    tmp_ptr = parent / f".current_release_{run_id}.tmp"
    rollback_tmp = parent / f".{latest_dir.name}_rollback_{run_id}"
    promote_marker = parent / ".release_promoting"
    pointer_flipped = False
    rollback_ok = False
    post_commit_finalized = False
    post_commit_errs: list[str] = []
    had_prev = latest_dir.exists()

    def _rollback_latest_dir() -> bool:
        if had_prev:
            if backup_dir.exists():
                if latest_dir.exists():
                    if rollback_tmp.exists():
                        shutil.rmtree(rollback_tmp, ignore_errors=True)
                    _rename_retry(latest_dir, rollback_tmp)
                _rename_retry(backup_dir, latest_dir)
                if rollback_tmp.exists():
                    shutil.rmtree(rollback_tmp, ignore_errors=True)
                return latest_dir.exists() and not backup_dir.exists() and not (latest_dir / ".uncommitted").exists()
            return latest_dir.exists() and not (latest_dir / ".uncommitted").exists()
        if not latest_dir.exists():
            return True
        # had_prev is False and mirror was already moved into latest_dir: prefer atomic rename-out first!
        try:
            if rollback_tmp.exists():
                shutil.rmtree(rollback_tmp, ignore_errors=True)
            _rename_retry(latest_dir, rollback_tmp)
            shutil.rmtree(rollback_tmp, ignore_errors=True)
        except Exception:
            shutil.rmtree(latest_dir, ignore_errors=True)
        if latest_dir.exists():
            # Locked on Windows: strip release.json & current.json while keeping .uncommitted so readers NEVER trust it!
            for mfn in ("release.json", "current.json"):
                mp = latest_dir / mfn
                if mp.exists():
                    try:
                        _unlink_retry(mp)
                    except OSError:
                        pass
            return False
        return True

    try:
        # Phase 1 (DB Staging — ZERO live mutation): ALWAYS read verified snap_tabs from staged snapshot.json
        # Codex 6.3 R21 P1-01: Verify staged ranking rows match snapshot.json BEFORE flipping external pointer!
        if has_tabs:
            db.stage_release_rankings(run_id, as_of_date, tabs_bundle, db_path=db_path)
            with db.get_conn(db_path) as _conn_pre:
                if not db._verify_staged_rankings_match_snapshot(_conn_pre, run_id, as_of_date, tabs_bundle):
                    raise RuntimeError(f"릴리스 검증 실패: 스테이징 랭킹↔스냅샷 130행 사전 대조 불일치 (run_id={run_id})")

        # Build mirror WITH .uncommitted intact and WITHOUT current.json so uncommitted mirror can NEVER verify before Phase 2!
        shutil.copytree(stage_dir, mirror_dir)

        # Codex 6.3 R14/R15/R16 P0-1: Mark swap window BEFORE 1st rename so BOTH latest-absent AND
        # post-2nd-rename-pre-pointer states block uncommitted reads/freezes!
        promote_marker.write_text(
            json.dumps({"run_id": run_id, "as_of_date": as_of_date, "release_dir": stage_dir.name}, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )

        if had_prev:
            _rename_retry(latest_dir, backup_dir)
        _rename_retry(mirror_dir, latest_dir)

        # Phase 2 (SINGLE ATOMIC COMMIT POINT): flip external active pointer!
        tmp_ptr.write_text(json.dumps(pointer, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        tmp_ptr.replace(ext_pointer_path)
        pointer_flipped = True
    except Exception:
        if not pointer_flipped:
            try:
                rollback_ok = _rollback_latest_dir()
            except Exception:
                rollback_ok = False
            if created_guard_ptr and not guard_is_legacy_snapshot and rollback_ok and ext_pointer_path.exists():
                try:
                    ext_pointer_path.unlink()
                except OSError:
                    pass
            if has_tabs:
                db.delete_staged_release_rankings(run_id, db_path=db_path)
            _quarantine_failed_stage()
        raise
    else:
        # Phase 3 (Materialize committed run_id rankings into daily_rankings & active_releases in ONE transaction).
        # Codex 6.3 R21 P1-01: Pass expected_tabs=tabs_bundle so commit re-verifies all 130 rows inside the same transaction!
        if has_tabs:
            db.commit_release_rankings(
                run_id,
                as_of_date,
                release_dir=stage_dir.name,
                promoted_at=manifest["promoted_at"],
                db_path=db_path,
                expected_tabs=tabs_bundle,
                data_dir=latest_dir.parent,
            )

        # Committed! Now atomically finalize stage_dir & latest_dir metadata (write current.json & remove .uncommitted).
        # Never swallow OSError silently: record into post_commit_errs so caller knows reconcile_runtime_state() is needed.
        ptr_json = json.dumps(pointer, ensure_ascii=False, indent=2) + "\n"
        for target_label, target_dir in (("stage", stage_dir), ("latest", latest_dir)):
            tmp_cur = target_dir / f".current_{run_id}.tmp"
            try:
                tmp_cur.write_text(ptr_json, encoding="utf-8")
                tmp_cur.replace(target_dir / "current.json")
            except OSError as exc:
                if tmp_cur.exists():
                    try:
                        tmp_cur.unlink()
                    except OSError:
                        pass
                post_commit_errs.append(f"{target_label}/current.json: {exc}")
            unc_p = target_dir / ".uncommitted"
            if unc_p.exists():
                try:
                    _unlink_retry(unc_p)
                except OSError as exc:
                    post_commit_errs.append(f"{target_label}/.uncommitted: {exc}")
        post_commit_finalized = len(post_commit_errs) == 0
    finally:
        if tmp_ptr.exists():
            try:
                tmp_ptr.unlink()
            except OSError:
                pass
        if mirror_dir.exists():
            shutil.rmtree(mirror_dir, ignore_errors=True)
        if rollback_tmp.exists():
            shutil.rmtree(rollback_tmp, ignore_errors=True)
        if pointer_flipped and post_commit_finalized and backup_dir.exists() and latest_dir.exists():
            shutil.rmtree(backup_dir, ignore_errors=True)
        # Clear promote_marker ONLY when pointer is committed & metadata finalized OR pre-commit rollback explicitly succeeded!
        if promote_marker.exists() and ((pointer_flipped and post_commit_finalized) or (not pointer_flipped and rollback_ok)):
            try:
                _unlink_retry(promote_marker)
            except OSError as exc:
                if pointer_flipped:
                    post_commit_errs.append(f".release_promoting: {exc}")

    if post_commit_errs:
        raise RuntimeError(
            "포인터 커밋 후 릴리스 메타/마커 정리 미완료 (reconcile_runtime_state 재실행 필요): "
            + "; ".join(post_commit_errs)
        )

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
    run_id: int | None = None
    try:
        # Codex 6.3 R17 P1-4: Protect reconcile, run_log start, and stage mkdir INSIDE try/finally so batch lock NEVER leaks!
        db.reconcile_runtime_state(db_path=db_path, data_dir=DATA_DIR, latest_dir=LATEST_DIR, hold_lock=False)

        run_id = db.log_run_start(db_path)
        stage_dir = DATA_DIR / "releases" / f"run_{run_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        stage_dir.mkdir(parents=True, exist_ok=True)
        # 1. Universe (KOSPI + KOSDAQ + KONEX + ETF = ~4,400+ symbols)
        if not fast:
            logger.info("[1/5] KRX 전종목 유니버스(KOSPI·KOSDAQ·KONEX·ETF) 수집 중...")
            universe = collector.fetch_universe()
            db.upsert_symbols(universe, db_path)
            kind_prof_cnt = collector.collect_kind_profiles(db_path=db_path)
            logger.info("  KRX KIND 기업 기본 프로필 %d개 저장", kind_prof_cnt)
            codes = [u["code"] for u in universe]
            corp_codes_by_mcap = [
                u["code"]
                for u in sorted(
                    [
                        u for u in universe
                        if not u.get("is_etf") and u.get("market") != "ETN" and "ETN" not in str(u.get("name") or "").upper()
                    ],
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
            catchup_stats = collector.catchup_lagging_closing_ohlcv(db_path=db_path)
            if catchup_stats.get("checked", 0) > 0:
                logger.info("  애프터마켓 지연 일봉 보완 통계: %s", catchup_stats)

            # 3. Smart Financials + Company Profiles — P0-3: pre_snap runs PURELY IN MEMORY (write_outputs=False)
            logger.info("[3/5] 주요 기업 재무제표(연간/분기)·기업개요 캐시 기반 수집 중...")
            pre_snap = analyzer.run_full_analysis(macro_data=None, db_path=db_path, write_outputs=False)
            priority_codes: list[str] = []
            seen: set[str] = set()
            for tab_key in ("top30", "weekly_surge", "top100", "watch_candidates"):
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
                priority_codes, max_age_days=14, workers=fin_workers, db_path=db_path, require_statement=True
            )
            logger.info("  재무 수집 통계: %s", fin_stats)
            prof_stats = collector.collect_company_profiles_smart(
                priority_codes[:450], max_age_days=30, workers=fin_workers, db_path=db_path
            )
            logger.info("  기업개요 수집 통계: %s", prof_stats)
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
            run_id=run_id,
        )

        # 5. Morning News + YouTube Hot Briefing (preserve audited briefing ONLY if ALL hot topics are audited)
        logger.info("[5/5] 오늘 핫뉴스 · 경제 유튜브 수집 및 브리핑 정합성 검증 중...")
        active_rel = db.resolve_active_release_dir(DATA_DIR, LATEST_DIR)
        as_of_date = snapshot.get("meta", {}).get("as_of_date", "")
        today_kst = datetime.now().strftime("%Y-%m-%d")

        # Check active release, latest mirror, AND today's comics archive so audited AI cards
        # written to data/latest/briefing.json or data/comics/YYYY-MM-DD/briefing_YYYY-MM-DD.json
        # are ALWAYS promoted cleanly into the new immutable release!
        prev_briefing = None
        prev_audited = False
        for cand_bp in (
            active_rel / "briefing.json",
            LATEST_DIR / "briefing.json",
            COMICS_DIR / today_kst / f"briefing_{today_kst}.json",
        ):
            if not cand_bp.exists():
                continue
            try:
                cand_obj = json.loads(cand_bp.read_text(encoding="utf-8-sig"))
            except Exception:
                continue
            cand_topics = (cand_obj or {}).get("hot_topics") or []
            if (
                isinstance(cand_obj, dict)
                and cand_obj.get("date") == today_kst
                and len(cand_topics) > 0
                and all(bool(t.get("credibility")) for t in cand_topics)
            ):
                prev_briefing = cand_obj
                prev_audited = True
                break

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
            newline="\n",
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

        # Prune old release staging dirs (keep latest 5, NEVER delete active release_dir!)
        rel_root = DATA_DIR / "releases"
        active_rel_name = db.resolve_active_release_dir(DATA_DIR, LATEST_DIR).name
        if rel_root.is_dir():
            old_dirs = sorted([p for p in rel_root.iterdir() if p.is_dir()], key=lambda p: p.stat().st_mtime, reverse=True)
            for old in old_dirs[5:]:
                if old.name == active_rel_name or old.name == stage_dir.name:
                    continue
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
        if run_id is not None:
            try:
                db.log_run_finish(run_id, status="error", message=str(exc), db_path=db_path)
            except Exception:
                pass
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
