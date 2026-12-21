"""tests/test_re_desk.py — 수도권(서울·경기) 부동산 데스크 종합 회귀·공간·금융·샤드·보안 테스트 (Round 3 전수 반영)."""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "webapp") not in sys.path:
    sys.path.insert(0, str(ROOT / "webapp"))

import app as web_app  # noqa: E402
import re_content as RC  # noqa: E402
from re_desk import (  # noqa: E402
    catalog as re_cat,
    collector as re_col,
    config as re_cfg,
    db as re_db,
    news_youtube as re_ny,
    run_daily as re_rd,
)


def _pip_ring(x: float, y: float, ring: list[list[float]]) -> bool:
    inside = False
    for i in range(len(ring) - 1):
        x1, y1 = ring[i]
        x2, y2 = ring[i + 1]
        if ((y1 > y) != (y2 > y)) and (x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-18) + x1):
            inside = not inside
    return inside


def _pip_polys(x: float, y: float, polys: list[list[list[float]]]) -> bool:
    return any(_pip_ring(x, y, r) for r in polys)


def _haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371000.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def _rehash_manifest(rel_dir: Path) -> None:
    man_p = rel_dir / "release.json"
    man = json.loads(man_p.read_text(encoding="utf-8"))
    for fname in list(man.get("checksums", {}).keys()):
        p = rel_dir / fname
        if p.is_file():
            man["checksums"][fname] = hashlib.sha256(p.read_bytes()).hexdigest()
    for bk in list(man.get("shard_checksums", {}).keys()):
        p = rel_dir / "details" / f"{bk}.json"
        if p.is_file():
            man["shard_checksums"][bk] = hashlib.sha256(p.read_bytes()).hexdigest()
    man_p.write_text(json.dumps(man, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def test_geo_assets_pip_gtx_coords_and_seoul_130_complex_parity():
    assert re_cfg.GEO_MAIN_PATH.is_file()
    assert re_cfg.GEO_SEOUL_DONGS_PATH.is_file()
    geo = json.loads(re_cfg.GEO_MAIN_PATH.read_text(encoding="utf-8"))
    dongs_geo = json.loads(re_cfg.GEO_SEOUL_DONGS_PATH.read_text(encoding="utf-8"))["by_gu"]
    assert geo["meta"]["seoul_count"] == 25
    assert geo["meta"]["gyeonggi_count"] == 42
    assert len(geo["regions"]) == 67

    # P1-01: 행정구역 접미사 제거 오류 재발 방지
    shorts = {r["name"]: r["short"] for r in geo["regions"]}
    assert shorts["구로구"] == "구로"
    assert shorts["시흥시"] == "시흥"
    assert shorts["군포시"] == "군포"
    assert shorts["중구"] == "중구"

    # R3-P1-02: GTX-A 주요 역 좌표 정확도 검증 (성남·운정중앙·킨텍스 모두 < 150m!)
    gtxa = next(l for l in geo["subway_lines"] if l["id"] == "GTXA")
    st_map = {s[0]: (s[1], s[2]) for s in gtxa["stations"]}
    assert _haversine_m(st_map["성남(판교)"][1], st_map["성남(판교)"][0], 37.39471, 127.11949) < 150
    assert _haversine_m(st_map["운정중앙"][1], st_map["운정중앙"][0], 37.71661, 126.72835) < 150
    assert _haversine_m(st_map["킨텍스"][1], st_map["킨텍스"][0], 37.66512, 126.74813) < 150

    # P1-02 + R2-P1-07: 전체 212개 단지·22개 랜드마크 PIP 및 서울 130/130 핀-행정동 일치 검증!
    reg_by_kb = {r["kb_code"]: r for r in geo["regions"]}
    seoul_total = 0
    seoul_mismatches = []
    for kb, cat in re_cat.REGION_CATALOG.items():
        gr = reg_by_kb[kb]
        for d in cat["dongs"]:
            for cx in d["complexes"]:
                assert _pip_polys(cx["lon"], cx["lat"], gr["polys"]), f"Out-of-bounds complex: {cat['name']} {cx['name']}"
        if cat["sido"] == "서울":
            adm_polys = dongs_geo.get(kb, [])
            amap = re_rd._build_admin_dong_map(kb, cat["dongs"], adm_polys)
            for d in cat["dongs"]:
                for cx in d["complexes"]:
                    seoul_total += 1
                    hit_adm = next((dp["name"] for dp in adm_polys if _pip_polys(cx["lon"], cx["lat"], dp["polys"])), None)
                    if (amap.get(hit_adm) if hit_adm else None) != d["name"]:
                        seoul_mismatches.append((cat["name"], d["name"], cx["name"], hit_adm, amap.get(hit_adm)))
    assert seoul_total == 130
    assert seoul_mismatches == [], f"Seoul complex pin-to-admin-dong mismatches: {seoul_mismatches}"

    for lm in geo["landmarks"]:
        gr = reg_by_kb[lm["kb"]]
        assert _pip_polys(lm["lon"], lm["lat"], gr["polys"]), f"Out-of-bounds landmark: {lm['name']}"


def test_regulation_status_and_policy_loans_official_2026_12():
    # P0-03: 서울 25구 + 경기 14개 시·구 전역 규제 + 화성시 일부 규제(동탄구)
    reg_counts = {"regulated": 0, "partial": 0, "non_regulated": 0}
    for kb, cat in re_cat.REGION_CATALOG.items():
        reg_counts[cat["reg_status"]] += 1
        if cat["sido"] == "서울":
            assert cat["reg_status"] == "regulated", f"{cat['name']} must be regulated"
    assert reg_counts == {"regulated": 39, "partial": 1, "non_regulated": 27}
    for gg_reg in ("4129000000", "4113500000", "4117300000", "4131000000", "4146300000", "4121000000"):
        assert re_cat.REGION_CATALOG[gg_reg]["reg_status"] == "regulated"
    assert re_cat.REGION_CATALOG["4159000000"]["reg_status"] == "partial"

    # R2-P0-02 + R3-P1-01: 정책대출 공식 금리·개인별/가구별 소득요건·심사요건 및 HUG 140%×90%=126% 검증
    snap = RC.load_snapshot()
    loans = {p["name"]: p for p in snap["rates"]["policy_loans"]}
    for nm in ("신생아 특례 디딤돌 (구입)", "신생아 특례 버팀목 (전세)"):
        assert "1.3억" in loans[nm]["income"] and "맞벌이" in loans[nm]["income"] and "각자 소득 1.3억" in loans[nm]["income"]
    assert "1.8%" in loans["신생아 특례 디딤돌 (구입)"]["rate"] and "4.5%" in loans["신생아 특례 디딤돌 (구입)"]["rate"]
    assert "1.3%" in loans["신생아 특례 버팀목 (전세)"]["rate"] and "4.3%" in loans["신생아 특례 버팀목 (전세)"]["rate"]
    assert "2.85%" in loans["내집마련 디딤돌대출"]["rate"] and "4.15%" in loans["내집마련 디딤돌대출"]["rate"]
    assert "2자녀 이상 7,000만" in loans["내집마련 디딤돌대출"]["income"]
    assert "5.00%" in loans["아낌e 보금자리론"]["rate"] and "5.30%" in loans["아낌e 보금자리론"]["rate"]
    assert "미성년 1자녀 9,000만" in loans["아낌e 보금자리론"]["income"] and "다자녀 1억" in loans["아낌e 보금자리론"]["income"]
    assert "LTV·DTI" in loans["아낌e 보금자리론"]["limit"] and "DSR" not in loans["아낌e 보금자리론"]["limit"]

    # HUG 공시가격×140% → 주택가격×90%(=공시가×126%) 검증 (126%×90% 이중 적용 금지!)
    hug_step = next(c for c in RC.RE_SAFETY_CHECKLIST if c["step"] == "03")
    assert "140%" in hug_step["detail"] and "126%" in hug_step["detail"] and "60%" in hug_step["detail"]
    assert "126% 이하" not in hug_step["detail"]


def test_re_release_logical_integrity_and_ready_hash():
    rel_dir = RC.active_release_dir()
    ok, rid, msg = RC.verify_release_manifest(rel_dir, check_hashes=True)
    assert ok, f"RE manifest invalid: {msg}"
    ok_log, log_msg = RC.verify_release_logical_integrity(rel_dir)
    assert ok_log, f"RE logical integrity failed: {log_msg}"

    payload = RC.load_regions_payload(rel_dir=rel_dir)
    assert len(payload["items"]) == 67
    labels = {e["label"] for e in payload.get("search_entries") or []}
    for must_find in ("강남구 대치동", "은마아파트", "헬리오시티", "파크리오", "래미안 대치팰리스"):
        assert must_find in labels, f"Missing from search_entries: {must_find}"

    # R2-P0-03 (R3): 실제 52주(364일) 달력 기준 y1_sale_pct 일치 검증 (용인시 수지구 등 휴주 포함!)
    suji = RC.load_region_detail("4146500000", rel_dir=rel_dir)
    assert suji is not None
    dates_52w = suji["dates_52w"]
    s_ser = suji["sale_series_52w"]
    if "2025-12-15" in dates_52w and dates_52w[-1] == "2026-12-14":
        i_y1 = dates_52w.index("2025-12-15")
        exp_y1 = round(((s_ser[-1] - s_ser[i_y1]) / s_ser[i_y1]) * 100.0, 2)
        assert abs(suji["y1_sale_pct"] - exp_y1) <= 0.05

    # R2-P1-03 + R2-P1-10: ready_for_codex.json 해시·run_id 일치 검증
    briefing = RC.load_briefing()
    day = briefing["as_of_date"]
    day_dir = re_cfg.COMICS_DIR / day
    ready_p = day_dir / "ready_for_codex.json"
    if ready_p.is_file():
        ready = json.loads(ready_p.read_text(encoding="utf-8"))
        b_latest = re_cfg.LATEST_DIR / "briefing.json"
        b_day = day_dir / f"briefing_{day}.json"
        assert hashlib.sha256(b_latest.read_bytes()).hexdigest() == ready["briefing_sha256"]
        assert hashlib.sha256(b_day.read_bytes()).hexdigest() == ready["briefing_sha256"]
        assert ready["run_id"] == rid
        comic_p = day_dir / ready["comic_file"]
        assert hashlib.sha256(comic_p.read_bytes()).hexdigest() == ready["comic_sha256"]
    panels_txt = " ".join(briefing.get("comic", {}).get("panels") or [])
    assert "노원·관악·광명·수지" not in panels_txt


@pytest.mark.parametrize(
    "corrupt_case,expected_token",
    [
        ("run_id_mismatch", "run_id_mismatch"),
        ("briefing_date", "briefing_date_mismatch"),
        ("complex_count", "dong_complex_count_mismatch"),
        ("index_count", "region_count_mismatch"),
        ("index_kb_date", "regions_index_kb_date_mismatch"),
        ("empty_search", "regions_search_entries_empty"),
        ("empty_dongs", "shard_empty_dongs"),
        ("null_sale_idx", "shard_invalid_kb_index"),
        ("bad_bucket", "shard_inner_bucket_mismatch"),
        # R3 추가 10종 동일 세대 손상 전수 차단 검증!
        ("index_reg_tamper", "index_vs_shard_mismatch"),
        ("index_cx_price_01", "index_vs_shard_complex_prices_mismatch"),
        ("index_cx_price_zero", "index_invalid_complex_prices"),
        ("dup_search_entries", "regions_search_entry_duplicate"),
        ("shard_sale_idx_999", "index_vs_shard_mismatch"),
        ("dup_series_dates", "shard_non_monotonic_series_dates"),
        ("series_last_zero", "shard_invalid_series_latest"),
        ("macro_kb_date", "macro_kb_week_date_mismatch"),
        ("comic_inner_date", "comic_date_mismatch"),
        ("neg_complex_price", "shard_invalid_complex_price"),
    ],
)
def test_re_release_logical_integrity_blocks_all_19_same_generation_corruptions(tmp_path, corrupt_case, expected_token):
    src = RC.active_release_dir()
    dst = tmp_path / f"run_bad_{corrupt_case}"
    shutil.copytree(src, dst)

    if corrupt_case == "run_id_mismatch":
        p = dst / "snapshot.json"
        d = json.loads(p.read_text(encoding="utf-8"))
        d["meta"]["run_id"] = 999999
        p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    elif corrupt_case == "briefing_date":
        p = dst / "briefing.json"
        d = json.loads(p.read_text(encoding="utf-8"))
        d["as_of_date"] = "2026-12-20"
        p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    elif corrupt_case == "comic_inner_date":
        p = dst / "briefing.json"
        d = json.loads(p.read_text(encoding="utf-8"))
        d.setdefault("comic", {})["date"] = "2026-12-20"
        p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    elif corrupt_case == "complex_count":
        p = dst / "snapshot.json"
        d = json.loads(p.read_text(encoding="utf-8"))
        d["meta"]["complex_count"] = 999
        p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    elif corrupt_case == "macro_kb_date":
        p = dst / "snapshot.json"
        d = json.loads(p.read_text(encoding="utf-8"))
        d["macro"]["kb_week_date"] = "2025-01-01"
        p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    elif corrupt_case in ("index_count", "index_kb_date", "empty_search", "index_reg_tamper", "index_cx_price_01", "index_cx_price_zero", "dup_search_entries"):
        p = dst / "regions_index.json"
        d = json.loads(p.read_text(encoding="utf-8"))
        if corrupt_case == "index_count":
            d["count"] = 66
        elif corrupt_case == "index_kb_date":
            d["kb_week_date"] = "2025-01-01"
        elif corrupt_case == "empty_search":
            d["search_entries"] = []
        elif corrupt_case == "index_reg_tamper":
            nowon = next(x for x in d["items"] if x["kb_code"] == "1135000000")
            nowon["reg_status"] = "non_regulated"
        elif corrupt_case == "index_cx_price_01":
            d["items"][0]["complex_prices_eok"] = [0.1] * len(d["items"][0]["complex_prices_eok"])
        elif corrupt_case == "index_cx_price_zero":
            d["items"][0]["complex_prices_eok"] = [0.0] * len(d["items"][0]["complex_prices_eok"])
        elif corrupt_case == "dup_search_entries":
            d["search_entries"] = [dict(d["search_entries"][0]) for _ in range(329)]
        p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    else:
        bkt = re_db.detail_bucket("4129000000")  # 과천시
        p = dst / "details" / f"{bkt}.json"
        sh = json.loads(p.read_text(encoding="utf-8"))
        entry = sh["4129000000"]
        if corrupt_case == "empty_dongs":
            entry["dongs"] = []
        elif corrupt_case == "null_sale_idx":
            entry["sale_idx"] = None
        elif corrupt_case == "bad_bucket":
            entry["detail_bucket"] = "99"
        elif corrupt_case == "shard_sale_idx_999":
            entry["sale_idx"] = 999.0
        elif corrupt_case == "dup_series_dates":
            entry["dates_52w"][-2] = entry["dates_52w"][-1]
        elif corrupt_case == "series_last_zero":
            entry["sale_series_52w"][-1] = 0.0
        elif corrupt_case == "neg_complex_price":
            entry["dongs"][0]["complexes"][0]["sale_eok"] = -3.0
        p.write_text(json.dumps(sh, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    _rehash_manifest(dst)
    ok_m, _, _ = RC.verify_release_manifest(dst, check_hashes=True)
    assert ok_m is True
    ok_l, reason = RC.verify_release_logical_integrity(dst, check_pointer=False)
    assert ok_l is False and expected_token in reason, f"Expected {expected_token}, got ({ok_l}, {reason})"


def test_db_promote_monotonic_recovery_default_validator_and_atomic_rollback(tmp_path, monkeypatch):
    # R2-P1-04 + R2-P0-04 (R3): 포인터 누락·손상 역행 차단, 빈 DB 자동 run_id=prev+1 할당, 기본 validator 강제, post_promote_sync 실패 시 일괄 롤백!
    data_dir = tmp_path / "re"
    rel_root = data_dir / "releases"
    latest_dir = data_dir / "latest"
    ptr = data_dir / "current_release.json"
    db_path = data_dir / "re_market.db"
    monkeypatch.setattr(re_db, "DATA_DIR", data_dir)
    monkeypatch.setattr(re_db, "RELEASES_DIR", rel_root)
    monkeypatch.setattr(re_db, "LATEST_DIR", latest_dir)
    monkeypatch.setattr(re_db, "DB_PATH", db_path)
    monkeypatch.setattr(
        re_db,
        "ensure_dirs",
        lambda: [p.mkdir(parents=True, exist_ok=True) for p in (data_dir, rel_root, latest_dir)],
    )

    def _promote(rid: int, *, validator=None, post_sync=None) -> None:
        re_db.promote_release(
            run_id=rid,
            as_of_date="2026-12-21",
            release_tag=f"re_run_{rid:04d}_20261221",
            snapshot={"meta": {"run_id": rid}},
            regions_payload={"run_id": rid, "items": [{"kb_code": "1168000000"}]},
            region_details={"1168000000": {"kb_code": "1168000000"}},
            briefing={"as_of_date": "2026-12-20"},  # intentional bad date!
            validator=validator,
            post_promote_sync=post_sync,
        )

    # 1) validator 생략 시 기본 논리검증기가 자동 강제되어 불량 브리핑 날짜 승격 차단!
    with pytest.raises(RuntimeError, match="논리 무결성 검증 실패"):
        _promote(4, validator=None)

    # 2) 명시적 stub validator로 4번 승격 후 포인터 삭제/손상 시 2번 역행 차단
    _promote(4, validator=lambda _d: (True, "ok"))
    ptr.unlink()
    with pytest.raises(RuntimeError, match="단조 증가 위반"):
        _promote(2, validator=lambda _d: (True, "ok"))
    ptr.write_text("{corrupt json", encoding="utf-8")
    with pytest.raises(RuntimeError, match="단조 증가 위반"):
        _promote(2, validator=lambda _d: (True, "ok"))

    # 3) 빈 DB 초기 복구 환경에서도 allocate_run_id가 latest(4) 기준 단번에 5 할당!
    conn = re_db.connect()
    try:
        next_rid = re_db.allocate_run_id(
            conn, as_of_date="2026-12-21", kb_week_date="2026-12-14", kb_month_date="2026-11",
            region_count=67, inbox_used=0, created_at="2026-12-21 17:00:00",
        )
        conn.commit()
    finally:
        conn.close()
    assert next_rid == 5

    # 4) post_promote_sync(날짜별 브리핑·ready) 쓰기 실패 시 latest + 포인터 모두 직전(4번)으로 일괄 원복 & .release_promoting 정리!
    _promote(5, validator=lambda _d: (True, "ok"))
    def _boom(_m):
        raise OSError("disk full on ready_for_codex.json")
    with pytest.raises(OSError, match="disk full"):
        _promote(6, validator=lambda _d: (True, "ok"), post_sync=_boom)
    assert json.loads(ptr.read_text(encoding="utf-8"))["run_id"] == 5
    assert json.loads((latest_dir / "release.json").read_text(encoding="utf-8"))["run_id"] == 5
    assert not (data_dir / ".release_promoting").exists()


def test_kb_weekly_monthly_parsers_fail_closed_and_200_bond_rounding_parity():
    # R2-P0-03 (R3): 모순 wow_api, 14일 간격 삭제, 일별 26건, 미래일, 음수 월평균, 202613 기준월, 364일 1년 변동률 전수 검증!
    # 1) 직전 주 결측 + 26주 미만 -> wow=None, dd_2y=None
    fake_missing = {
        "dataBody": {
            "data": {
                "업데이트일자": "20261214",
                "날짜리스트": ["20261109", "20261116", "20261123", "20261130", "20261207", "20261214"],
                "데이터리스트": [
                    {"지역코드": "1168000000", "지역명": "강남구", "dataList": [100, 110, 120, 130, None, 150]}
                ],
            }
        }
    }
    parsed = re_col.parse_kb_weekly_payload(fake_missing, max_date="2026-12-21")
    assert parsed.get("error") is None
    row = parsed["by_code"]["1168000000"]
    assert row["wow_pct"] is None
    assert abs(row["m1_pct"] - 36.36) < 0.02
    assert row["y1_pct"] is None and row["dd_2y_pct"] is None

    # 2) 모순된 공급 변동률 (100->101 = +1% 인데 api=-100%) -> 즉시 에러!
    fake_contra = {
        "dataBody": {
            "data": {
                "업데이트일자": "20261214",
                "날짜리스트": ["20261207", "20261214"],
                "데이터리스트": [{"지역코드": "1168000000", "지역명": "강남구", "dataList": [100.0, 101.0, -100.0]}],
            }
        }
    }
    assert "contradictory_wow_api" in (re_col.parse_kb_weekly_payload(fake_contra, max_date="2026-12-21").get("error") or "")

    # 3) 직전 주 날짜 행 삭제(14일 간격) -> wow_pct는 반드시 None!
    fake_14d = {
        "dataBody": {
            "data": {
                "업데이트일자": "20261214",
                "날짜리스트": ["20261130", "20261214"],
                "데이터리스트": [{"지역코드": "1168000000", "지역명": "강남구", "dataList": [100.0, 101.0]}],
            }
        }
    }
    assert re_col.parse_kb_weekly_payload(fake_14d, max_date="2026-12-21")["by_code"]["1168000000"]["wow_pct"] is None

    # 4) 일별 26개 관측치(25일 간격) -> dd_2y_pct는 반드시 None!
    d0 = date(2026, 11, 18)
    daily_dates = [(d0 + timedelta(days=i)).strftime("%Y%m%d") for i in range(26)]
    fake_daily = {
        "dataBody": {
            "data": {
                "업데이트일자": daily_dates[-1],
                "날짜리스트": daily_dates,
                "데이터리스트": [{"지역코드": "1168000000", "지역명": "강남구", "dataList": [100.0 + i * 0.1 for i in range(26)]}],
            }
        }
    }
    assert re_col.parse_kb_weekly_payload(fake_daily, max_date="2026-12-21")["by_code"]["1168000000"]["dd_2y_pct"] is None

    # 5) 미래 주간 기준일 2026-12-28 거부!
    fake_future = {
        "dataBody": {
            "data": {
                "업데이트일자": "20261228",
                "날짜리스트": ["20261221", "20261228"],
                "데이터리스트": [{"지역코드": "1168000000", "지역명": "강남구", "dataList": [100.0, 101.0]}],
            }
        }
    }
    assert "future_kb_date" in (re_col.parse_kb_weekly_payload(fake_future, max_date="2026-12-21").get("error") or "")

    # 6) 월간 평균가: 음수 가격(-16.42억), 불가능 월(202613), 미래 월(202701) 거부 & 1개 관측치 안전 처리!
    m_neg = {"dataBody": {"data": {"날짜리스트": ["202610", "202611"], "데이터리스트": [{"지역명": "서울", "dataList": [160000, -164200]}]}}}
    assert "non_positive_monthly_price" in (re_col.parse_kb_monthly_payload(m_neg, max_ym="2026-12").get("error") or "")
    m_bad_ym = {"dataBody": {"data": {"날짜리스트": ["202613"], "데이터리스트": [{"지역명": "서울", "dataList": [164200]}]}}}
    assert "invalid_monthly_date" in (re_col.parse_kb_monthly_payload(m_bad_ym, max_ym="2026-12").get("error") or "")
    m_fut = {"dataBody": {"data": {"날짜리스트": ["202701"], "데이터리스트": [{"지역명": "서울", "dataList": [164200]}]}}}
    assert "future_monthly_date" in (re_col.parse_kb_monthly_payload(m_fut, max_ym="2026-12").get("error") or "")
    m_one = {"dataBody": {"data": {"날짜리스트": ["202611"], "데이터리스트": [{"지역명": "서울", "dataList": [164200]}]}}}
    p_one = re_col.parse_kb_monthly_payload(m_one, max_ym="2026-12")
    assert p_one["error"] is None and p_one["by_name"]["서울"]["mom_pct"] is None

    # 7) R2-P1-11: 단일 Decimal ROUND_HALF_UP (3.6249->3.62, 4.395->4.40, -0.0145->-0.015)
    assert re_col._round_half_up(Decimal("3.6249"), 2) == 3.62
    assert re_col._round_half_up(Decimal("4.395"), 2) == 4.40
    assert re_col._round_half_up(Decimal("-0.0145"), 3) == -0.015


def test_re_routes_public_manifest_503_partial_snapshots_and_strict_archive(monkeypatch, tmp_path):
    client = web_app.app.test_client()
    for path in ("/re/", "/re/screener", "/re/comic", "/re/guide"):
        r = client.get(path)
        assert r.status_code == 200
        html = r.data.decode("utf-8")
        assert not re.search(r"<script(?![^>]*\bsrc=)[^>]*>", html, re.I)
        assert not re.search(r"\son[a-z]{2,20}\s*=", html, re.I)
        assert 'class="desk-switcher"' in html and 'href="/us' in html and 'href="/re' in html

    # R2-P1-05: Flask /api/re/release.json ↔ 실제 Flask 공개 응답 19/19 SHA-256 일치!
    rel = client.get("/api/re/release.json").get_json()
    assert len(rel["checksums"]) == 3 and len(rel["shard_checksums"]) == 16
    for fname, exp in rel["checksums"].items():
        rr = client.get(f"/api/re/{fname}")
        assert rr.status_code == 200
        assert hashlib.sha256(rr.data).hexdigest() == exp
    for bk, exp in rel["shard_checksums"].items():
        rr = client.get(f"/api/re/details/{bk}.json")
        assert rr.status_code == 200
        assert hashlib.sha256(rr.data).hexdigest() == exp

    # R2-P1-10 (R3): 과거 이미지 단독·날짜 불일치·손상 당일 JSON·큐레이션 전일 만화 모두 차단!
    fake_comics = tmp_path / "comics"
    img_only = fake_comics / "2026-12-19"
    img_only.mkdir(parents=True)
    (img_only / "2026-12-19_6cut_comic.jpg").write_bytes(b"\xff\xd8\xff\xd9")
    bad_json_day = fake_comics / "2026-12-18"
    bad_json_day.mkdir(parents=True)
    (bad_json_day / "briefing_2026-12-18.json").write_text(json.dumps({"as_of_date": "2026-12-21"}), encoding="utf-8")
    corrupt_today = fake_comics / "2026-12-21"
    corrupt_today.mkdir(parents=True)
    (corrupt_today / "briefing_2026-12-21.json").write_text("{corrupt", encoding="utf-8")
    monkeypatch.setattr(RC, "COMICS_DIR", fake_comics)
    assert RC.load_briefing("2026-12-19") is None
    assert RC.load_briefing("2026-12-18") is None
    assert RC.load_briefing("2026-12-21") is None  # 손상된 당일 JSON 시 최신 브리핑 대체 금지!

    # 큐레이션 내부 전일 comic.date 차단
    (corrupt_today / "briefing_2026-12-21.json").write_text(
        json.dumps({"as_of_date": "2026-12-21", "comic": {"date": "2026-12-20", "title": "어제"}}),
        encoding="utf-8",
    )
    monkeypatch.setattr(re_rd, "COMICS_DIR", fake_comics)
    assert re_rd._load_curated_briefing("2026-12-21") is None

    # R2-P1-06 (R3): 스냅샷 부재, 빈 객체 {}, 불완전 메타, 강북14구 누락 시 절대 HTTP 500 금지!
    empty_re = tmp_path / "empty_re"
    (empty_re / "latest").mkdir(parents=True)
    monkeypatch.setattr(RC, "DATA_DIR", empty_re)
    monkeypatch.setattr(RC, "RELEASES_DIR", empty_re / "releases")
    monkeypatch.setattr(RC, "LATEST_DIR", empty_re / "latest")
    assert client.get("/re/").status_code == 503
    (empty_re / "latest" / "snapshot.json").write_text("{}", encoding="utf-8")
    assert client.get("/re/").status_code == 503
    (empty_re / "latest" / "snapshot.json").write_text(json.dumps({"meta": {"run_id": 1}, "macro": {"gangnam_avg_sale_eok": 20.2}}), encoding="utf-8")
    assert client.get("/re/").status_code == 200  # 강북14구 누락해도 500 없이 정상 렌더!


def test_kei_drive_inbox_date_empty_and_pii_guards(tmp_path, monkeypatch):
    day = "2026-12-21"
    inbox_day = tmp_path / day
    inbox_day.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(re_ny, "DRIVE_INBOX_CANDIDATES", [tmp_path])
    monkeypatch.setattr(re_ny, "INBOX_DIR", tmp_path / "local_empty")

    for bad in (
        {"as_of_date": "2026-12-20", "highlights": [{"topic": "테스트", "summary": "어제"}]},
        {"highlights": [{"topic": "날짜없음", "summary": "누락"}]},
        {"as_of_date": "", "highlights": [{"topic": "빈날짜", "summary": "누락"}]},
        {"as_of_date": day, "highlights": [{}]},
    ):
        (inbox_day / f"kei_realestate_{day}.json").write_text(json.dumps(bad, ensure_ascii=False), encoding="utf-8")
        assert re_ny.load_kei_drive_inbox(day) is None

    raw_payload = {
        "as_of_date": day,
        "collected_at": "2026-12-21 10:02 KST",
        "market_mood": "[김철수] [오전 10:01] 분당 호가 강세 test@example.com 010-1234-5678",
        "highlights": [
            {"topic": "분당 <b>속보</b>", "summary": "[홍길동] [오전 09:58] 발표 010-9999-8888", "url": "javascript:alert(1)"},
            {"topic": "서울 전세", "summary": "전세 매물 감소", "url": "https://www.mk.co.kr/news/realestate/12345"},
        ],
        "reference_urls": [
            {"title": "악성", "url": "javascript:evil()", "source": "bad"},
            {"title": "매경", "url": "https://www.mk.co.kr/news/realestate/12345", "source": "매일경제"},
        ],
    }
    (inbox_day / f"kei_realestate_{day}.json").write_text(json.dumps(raw_payload, ensure_ascii=False), encoding="utf-8")
    cleaned = re_ny.load_kei_drive_inbox(day)
    assert cleaned is not None and re_ny.find_pii_leaks(cleaned) == []
    assert cleaned["highlights"][0]["url"] == "" and len(cleaned["reference_urls"]) == 1


def test_run_re_daily_ps1_actual_functions_preserve_exact_exit_codes(tmp_path):
    # R2-P1-02 (R3): 실제 scripts/run_re_daily.ps1의 Write-Log + Invoke-NativeLogged 본문을 그대로 실행해 0/2/7 정확 전파 검증!
    if os.name != "nt" or not shutil.which("powershell"):
        pytest.skip("Windows PowerShell required")
    script_text = (ROOT / "scripts" / "run_re_daily.ps1").read_text(encoding="utf-8")
    assert "Write-Host $line" in script_text and "Write-Output $line" not in script_text
    m_wl = re.search(r"function Write-Log[\s\S]*?\n\}", script_text)
    m_in = re.search(r"function Invoke-NativeLogged[\s\S]*?\n\}", script_text)
    assert m_wl and m_in
    log_file = tmp_path / "test_re_daily.log"
    for py_code, want_exit in (
        ("import logging; logging.basicConfig(level=logging.INFO); logging.info('normal info')", 0),
        ("import logging, sys; logging.basicConfig(level=logging.INFO); logging.warning('lock'); sys.exit(2)", 2),
        ("import logging, sys; logging.basicConfig(level=logging.INFO); logging.error('boom'); sys.exit(7)", 7),
    ):
        ps = (
            '$ErrorActionPreference = "Stop"\n'
            f'$LogFile = "{log_file}"\n'
            + m_wl.group(0) + "\n"
            + m_in.group(0) + "\n"
            f'$rc = Invoke-NativeLogged "{sys.executable}" @("-c", "{py_code}")\n'
            'if ($rc -isnot [int]) { exit 99 }\n'
            'exit $rc\n'
        )
        res = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True)
        assert res.returncode == want_exit, f"want={want_exit} got={res.returncode} stderr={res.stderr}"


def test_dist_public_re_manifest_matches_actual_bytes():
    dist_re = ROOT / "webapp" / "dist" / "api" / "re"
    assert (dist_re / "release.json").is_file(), "webapp/dist/api/re/release.json must exist"
    man = json.loads((dist_re / "release.json").read_text(encoding="utf-8"))
    assert len(man["checksums"]) == 3 and len(man["shard_checksums"]) == 16
    for fname, exp in man["checksums"].items():
        actual = hashlib.sha256((dist_re / fname).read_bytes()).hexdigest()
        assert actual == exp, f"dist/api/re/{fname} SHA-256 mismatch"
    for bk, exp in man["shard_checksums"].items():
        actual = hashlib.sha256((dist_re / "details" / f"{bk}.json").read_bytes()).hexdigest()
        assert actual == exp, f"dist/api/re/details/{bk}.json SHA-256 mismatch"
    for rel in ("static/js/re_desk.js", "static/js/re_map.js", "static/css/re.css"):
        assert (ROOT / "webapp" / rel).read_bytes() == (ROOT / "webapp" / "dist" / rel).read_bytes(), f"Working tree vs dist drift: {rel}"


def test_node_js_re_rules_per_region_ltv_and_200_rounding_parity():
    # R3-P1-03: stdin(input=js_script)으로 전달해 Windows 32,767자 명령줄 상한(WinError 206) 원천 해결!
    node = shutil.which("node")
    if not node:
        pytest.skip("node runtime not installed on PATH")
    codes = sorted(re_cat.REGION_CATALOG.keys())
    expected_buckets = {c: re_db.detail_bucket(c) for c in codes}
    regions_payload = RC.load_regions_payload()
    # 200개 반올림 경계값 (3.005..4.995 + 음수 경계 + 3.6249)
    round_cases = [f"{300 + i}.{5}" if False else f"{(3005 + i * 10) / 1000:.3f}" for i in range(200)]
    py_round_2 = [re_col._round_half_up(Decimal(s), 2) for s in round_cases]
    neg_cases = ["-0.0145", "-0.0155", "-0.0005", "3.6249", "4.395"]
    py_neg_3 = [re_col._round_half_up(Decimal(s), 3) for s in neg_cases]

    js_script = f"""
    const fs = require('fs');
    const vm = require('vm');
    let curTheme = 'light';
    const sandbox = {{
      window: {{ addEventListener() {{}}, dispatchEvent() {{}}, location: {{ search: '' }}, innerWidth: 1366 }},
      document: {{
        readyState: 'loading',
        addEventListener() {{}},
        documentElement: {{ getAttribute(k) {{ return k === 'data-theme' ? curTheme : null; }} }},
        body: {{ getAttribute() {{ return 're'; }}, children: [] }},
        getElementById() {{ return null; }},
        querySelectorAll() {{ return []; }},
      }},
      CustomEvent: function(n, o) {{ this.type = n; this.detail = o && o.detail; }},
      console, Math, Number, String, Array, Object, Set, Int32Array, Date, JSON, URLSearchParams, BigInt,
    }};
    sandbox.globalThis = sandbox;
    vm.createContext(sandbox);
    vm.runInContext(fs.readFileSync('webapp/static/js/re_map.js', 'utf8'), sandbox);
    vm.runInContext(fs.readFileSync('webapp/static/js/re_desk.js', 'utf8'), sandbox);

    // live-rates.js roundHalfUpDecimal 추출해 200개 경계 반올림 대조!
    const lrSrc = fs.readFileSync('functions/api/re/live-rates.js', 'utf8');
    const lrFn = new Function(
      lrSrc.match(/function cleanNumStr\\([\\s\\S]*?\\n\\}}/)[0] + '\\n' +
      lrSrc.match(/function roundHalfUpDecimal\\([\\s\\S]*?\\n\\}}/)[0] + '\\nreturn roundHalfUpDecimal;'
    )();
    const roundCases = {json.dumps(round_cases)};
    const jsRound2 = roundCases.map((s) => lrFn(s, 2));
    const negCases = {json.dumps(neg_cases)};
    const jsNeg3 = negCases.map((s) => lrFn(s, 3));

    const expected = {json.dumps(expected_buckets)};
    let mism = 0;
    for (const [k, exp] of Object.entries(expected)) {{
      if (sandbox.window.__RE_MD5_BUCKET16(k) !== exp) mism++;
    }}
    const defaultBudget = sandbox.window.__RE_STATE.budgetEok;
    const calc = sandbox.window.computeReMortgagePlan;
    const pZero = calc({{ cashEok: 0, incomeMan: 10000, baseRate: 4.4, years: 30, loanType: 'periodic', ltvMode: 'first', otherAnnualMan: 0, closingPct: 3 }});
    const pHigh = calc({{ cashEok: 10, incomeMan: 30000, baseRate: 4.4, years: 30, loanType: 'periodic', ltvMode: 'general', otherAnnualMan: 0, closingPct: 3 }});
    const pUltra = calc({{ cashEok: 30, incomeMan: 50000, baseRate: 4.4, years: 30, loanType: 'periodic', ltvMode: 'general', otherAnnualMan: 0, closingPct: 3 }});
    const pBase = calc({{ cashEok: 4, incomeMan: 10000, baseRate: 4.4, years: 30, loanType: 'periodic', ltvMode: 'first', otherAnnualMan: 0, closingPct: 3 }});
    const pDebt = calc({{ cashEok: 4, incomeMan: 10000, baseRate: 4.4, years: 30, loanType: 'periodic', ltvMode: 'first', otherAnnualMan: 4000, closingPct: 3 }});

    const bGen = sandbox.window.computeRegionBudgetBundle({{ cashEok: 4, incomeMan: 10000, baseRate: 4.4, years: 30, loanType: 'periodic', ltvMode: 'general', otherAnnualMan: 0, closingPct: 3 }});
    const items = {json.dumps(regions_payload["items"], ensure_ascii=False)};
    const regRecommended = items.filter((r) => r.reg_status === 'regulated' && (r.complex_prices_eok || []).some((p) => sandbox.window.evaluateReBudget(p, r.reg_status, bGen).fits));
    const hwaseongVerdict = sandbox.window.evaluateReBudget(8.5, 'partial', bGen);
    const bFirst = sandbox.window.computeRegionBudgetBundle({{ cashEok: 4, incomeMan: 10000, baseRate: 4.4, years: 30, loanType: 'periodic', ltvMode: 'first', otherAnnualMan: 0, closingPct: 3 }});
    const firstNowon = sandbox.window.evaluateReBudget(8.27, 'regulated', bFirst);
    const seqBefore = sandbox.window.__RE_STATE.drawerReqSeq;
    sandbox.window.closeReRegionDrawer();
    const seqAfter = sandbox.window.__RE_STATE.drawerReqSeq;

    console.log(JSON.stringify({{
      mism, defaultBudget, pZero, pHigh, pUltra, pBase, pDebt,
      bGenNonReg: bGen.nonRegPlan.maxBudgetEok,
      bGenReg: bGen.regPlan.maxBudgetEok,
      regRecommendedCount: regRecommended.length,
      hwaseongVerdict, firstNowon, seqDelta: seqAfter - seqBefore,
      jsRound2, jsNeg3,
    }}));
    """
    proc = subprocess.run([node, "-"], input=js_script, cwd=str(ROOT), capture_output=True, text=True, check=True)
    res = json.loads(proc.stdout)
    assert res["mism"] == 0
    assert res["defaultBudget"] is None
    assert res["jsRound2"] == py_round_2
    assert res["jsNeg3"] == py_neg_3
    assert res["pZero"]["valid"] and res["pZero"]["maxBudgetEok"] == 0
    assert abs(res["pHigh"]["maxBudgetEok"] - 15.0) < 0.01
    assert abs(res["pHigh"]["actualLoanEok"] - 5.45) < 0.01
    assert abs(res["pUltra"]["maxBudgetEok"] - (32.0 / 1.03)) < 0.01
    assert abs(res["pUltra"]["actualLoanEok"] - 2.0) < 0.01
    assert abs(res["pBase"]["stressRate"] - 5.60) < 1e-6
    assert abs(res["pBase"]["actualLoanEok"] - 5.8064) < 0.01
    assert res["pDebt"]["totalBurdenPct"] >= 39
    assert abs(res["bGenNonReg"] - 9.5208) < 0.01
    assert abs(res["bGenReg"] - 6.3492) < 0.01
    assert res["regRecommendedCount"] == 0
    assert res["hwaseongVerdict"]["tier"] == "verify" and res["hwaseongVerdict"]["fits"] is False
    assert res["firstNowon"]["fits"] is True
    assert res["seqDelta"] == 1
