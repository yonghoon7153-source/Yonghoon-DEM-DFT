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


def _find_node_argv() -> list[str] | None:
    node = shutil.which("node")
    if node:
        return [node, "-"]
    if os.name == "nt" and shutil.which("wsl"):
        probe = subprocess.run(
            ["wsl", "-e", "bash", "-lc", "which node"],
            capture_output=True, text=True, encoding="utf-8", errors="replace", check=False,
        )
        lines = [ln.strip() for ln in (probe.stdout or "").splitlines() if ln.strip()]
        if probe.returncode == 0 and lines:
            return ["wsl", "-e", lines[-1], "-"]
    return None


def _run_node_stdin(js_src: str, *, path_env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    argv = _find_node_argv()
    if not argv:
        pytest.skip("node runtime unavailable")
    env = dict(os.environ)
    if path_env:
        env.update(path_env)
        if argv[0] == "wsl":
            existing = [p for p in env.get("WSLENV", "").split(":") if p]
            for k in path_env:
                token = f"{k}/p"
                if token not in existing:
                    existing.append(token)
            env["WSLENV"] = ":".join(existing)
    return subprocess.run(
        argv,
        input=js_src,
        cwd=str(ROOT),
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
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
        b_active = rel_dir / "briefing.json"
        b_day = day_dir / f"briefing_{day}.json"
        assert hashlib.sha256(b_active.read_bytes()).hexdigest() == ready["briefing_sha256"]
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
        ("index_reg_tamper", "index_reg_status_policy_mismatch"),
        ("index_cx_price_01", "index_vs_shard_complex_prices_mismatch"),
        ("index_cx_price_zero", "index_invalid_complex_prices"),
        ("dup_search_entries", "regions_search_entry_duplicate"),
        ("shard_sale_idx_999", "index_vs_shard_mismatch"),
        ("dup_series_dates", "shard_non_monotonic_series_dates"),
        ("series_last_zero", "shard_invalid_sale_series_value"),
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
    if not _find_node_argv():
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
    proc = _run_node_stdin(js_script)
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


def test_r4_kb_opposite_sign_wow_and_missing_rankings():
    """R2-P0-03 (R4): 반대 방향 wow_api 즉시 차단 + 전 지역 결측 시 가짜 경기 상승 상위권 미생성."""
    from re_desk.collector import parse_kb_weekly_payload
    from re_desk.news_youtube import build_default_stories

    payload = {
        "dataBody": {
            "data": {
                "업데이트일자": "20261214",
                "날짜리스트": ["20261207", "20261214"],
                "데이터리스트": [
                    {"지역코드": "1168000000", "지역명": "강남구", "dataList": [100.00, 100.07, -0.07]},
                ],
            }
        }
    }
    parsed = parse_kb_weekly_payload(payload, max_date="2026-12-21")
    assert parsed["error"] and "contradictory_wow_api" in parsed["error"]

    stories = build_default_stories(
        "2026-12-21",
        {"bok_base_rate": 3.25, "cofix_new": 3.74, "kr5y": 3.60},
        {"seoul_avg_sale_eok": 16.42, "gg_avg_sale_eok": 6.46},
        [],
        None,
        [],
    )
    st3 = next(s for s in stories if s["id"] == "story-gg-semicon-gtx")
    assert st3["watch_areas"] == []
    assert "과천" not in st3["headline"] and "분당" not in st3["headline"]
    assert "결측" in st3["story_arc"][0]["text"] or "미산출" in st3["story_arc"][0]["text"]


def test_r4_logical_integrity_independent_reg_snapshot_and_past_series(tmp_path):
    """R2-P0-04 (R4): 색인·상세 동시 규제 오분류, 색인 y1 손상, 스냅샷 가격 손상, 과거 시계열 음수 전건 차단."""
    import copy
    from re_desk.db import atomic_write_json, detail_bucket
    from webapp.re_content import active_release_dir, verify_release_logical_integrity

    src_dir = active_release_dir()

    def _clone_rel(name: str) -> Path:
        dst = tmp_path / name
        shutil.copytree(src_dir, dst)
        return dst

    # 1) 노원구 색인+상세 동시 non_regulated 변조 (플래그 유지 & 플래그 동시 변조 모두 차단!)
    for also_mutate_flags in (False, True):
        rel = _clone_rel(f"reg_{int(also_mutate_flags)}")
        reg_p = rel / "regions_index.json"
        reg_obj = json.loads(reg_p.read_text(encoding="utf-8"))
        for it in reg_obj["items"]:
            if it["kb_code"] == "1135000000":
                it["reg_status"] = "non_regulated"
                if also_mutate_flags:
                    it["speculative_zone"] = False
                    it["adjusted_zone"] = False
                    it["regulation"] = "비규제지역 (무주택 LTV 70%)"
        atomic_write_json(reg_p, reg_obj)
        bk = detail_bucket("1135000000")
        sh_p = rel / "details" / f"{bk}.json"
        sh_obj = json.loads(sh_p.read_text(encoding="utf-8"))
        sh_obj["1135000000"]["reg_status"] = "non_regulated"
        if also_mutate_flags:
            sh_obj["1135000000"]["speculative_zone"] = False
            sh_obj["1135000000"]["adjusted_zone"] = False
            sh_obj["1135000000"]["regulation"] = "비규제지역 (무주택 LTV 70%)"
        atomic_write_json(sh_p, sh_obj)
        ok, reason = verify_release_logical_integrity(rel, check_pointer=False)
        assert not ok and "reg_status_policy_mismatch" in reason

    # 2) 색인 y1_sale_pct 단독 변조 (99.0%)
    rel_y1 = _clone_rel("y1_bad")
    reg_p = rel_y1 / "regions_index.json"
    reg_obj = json.loads(reg_p.read_text(encoding="utf-8"))
    reg_obj["items"][0]["y1_sale_pct"] = 99.0
    atomic_write_json(reg_p, reg_obj)
    ok, reason = verify_release_logical_integrity(rel_y1, check_pointer=False)
    assert not ok and "y1_sale_pct" in reason

    # 3) snapshot top_gainers_seoul 가격 변조 (0.1억)
    rel_snap = _clone_rel("snap_bad")
    snap_p = rel_snap / "snapshot.json"
    snap_obj = json.loads(snap_p.read_text(encoding="utf-8"))
    snap_obj["top_gainers_seoul"][0] = copy.deepcopy(snap_obj["top_gainers_seoul"][0])
    snap_obj["top_gainers_seoul"][0]["sale_eok"] = 0.1
    atomic_write_json(snap_p, snap_obj)
    ok, reason = verify_release_logical_integrity(rel_snap, check_pointer=False)
    assert not ok and "snapshot_vs_index_mismatch" in reason

    # 4) 과거 시계열 원소 음수(-12.0)
    rel_ser = _clone_rel("ser_bad")
    bk = detail_bucket("1168000000")
    sh_p = rel_ser / "details" / f"{bk}.json"
    sh_obj = json.loads(sh_p.read_text(encoding="utf-8"))
    sh_obj["1168000000"]["sale_series_52w"][0] = -12.0
    atomic_write_json(sh_p, sh_obj)
    ok, reason = verify_release_logical_integrity(rel_ser, check_pointer=False)
    assert not ok and "shard_invalid_sale_series_value" in reason


def test_r4_comic_archive_array_null_and_string_comic_no_500(tmp_path, monkeypatch):
    """R2-P1-10 (R4/R5): 날짜별 브리핑 JSON이 []·null·문자열 comic·중첩 손상이어도 6개 경로 전체 HTTP 500 0건."""
    import webapp.app as app_mod

    rc = app_mod.RC
    comics_tmp = tmp_path / "comics"
    dt = "2026-12-20"
    day_dir = comics_tmp / dt
    day_dir.mkdir(parents=True)
    (day_dir / "sheet.jpg").write_bytes(b"\xff\xd8\xff\xd9")

    monkeypatch.setattr(rc, "COMICS_DIR", comics_tmp)
    client = app_mod.app.test_client()

    for raw_text in (
        "[]",
        "null",
        json.dumps({"as_of_date": dt, "comic": "bad"}),
        json.dumps({"as_of_date": dt, "stories": [{"story_arc": None}]}),
        json.dumps({"as_of_date": dt, "stories": [{"story_arc": 1}]}),
        json.dumps({"as_of_date": dt, "stories": [{"watch_areas": 1}]}),
    ):
        (day_dir / f"briefing_{dt}.json").write_text(raw_text, encoding="utf-8")
        assert client.get("/re/").status_code == 200
        assert client.get("/re/comic").status_code == 200
        assert client.get("/api/re/briefing.json").status_code == 200
        assert client.get("/api/re/release.json").status_code == 200
        assert client.get(f"/re/comic/{dt}/").status_code == 404
        assert client.get(f"/api/re/briefing/{dt}.json").status_code == 404


def test_r4_promote_release_mid_tx_isolation_and_early_cleanup(tmp_path, monkeypatch):
    """R2-P1-04 (R4/R5): 승격 중 스냅샷·날짜별 브리핑·만화 HTML 모두 직전 세대 유지 + 표식 보호 + running 자동 정리."""
    import re_desk.db as rdb
    import webapp.app as app_mod

    rc = app_mod.RC

    data_tmp = tmp_path / "re_data"
    rel_tmp = data_tmp / "releases"
    lat_tmp = data_tmp / "latest"
    com_tmp = data_tmp / "comics"
    dt = "2026-12-21"
    day_dir = com_tmp / dt
    rel_tmp.mkdir(parents=True)
    day_dir.mkdir(parents=True)
    (day_dir / "sheet.jpg").write_bytes(b"\xff\xd8\xff\xd9")

    monkeypatch.setattr(rdb, "DATA_DIR", data_tmp)
    monkeypatch.setattr(rdb, "RELEASES_DIR", rel_tmp)
    monkeypatch.setattr(rdb, "LATEST_DIR", lat_tmp)
    monkeypatch.setattr(rdb, "DB_PATH", data_tmp / "re.db")
    monkeypatch.setattr(rdb, "ensure_dirs", lambda: rel_tmp.mkdir(parents=True, exist_ok=True))
    monkeypatch.setattr(rc, "DATA_DIR", data_tmp)
    monkeypatch.setattr(rc, "RELEASES_DIR", rel_tmp)
    monkeypatch.setattr(rc, "LATEST_DIR", lat_tmp)
    monkeypatch.setattr(rc, "COMICS_DIR", com_tmp)

    def _mk_args(rid: int):
        tag = f"re_run_{rid:04d}_20261221"
        return {
            "run_id": rid,
            "as_of_date": dt,
            "release_tag": tag,
            "snapshot": {"meta": {"run_id": rid, "release_tag": tag, "as_of_date": dt}},
            "regions_payload": {"run_id": rid, "release_tag": tag, "items": []},
            "region_details": {},
            "briefing": {"as_of_date": dt, "headline": f"HEADLINE_RUN_{rid}", "stories": [], "comic": {"date": dt, "title": f"COMIC_RUN_{rid}"}},
            "validator": lambda _d: (True, "ok"),
        }

    # 1) 초기 run_1 정상 승격 + 날짜별 브리핑 기록
    rdb.promote_release(**_mk_args(1))
    (day_dir / f"briefing_{dt}.json").write_text(json.dumps(_mk_args(1)["briefing"]), encoding="utf-8")
    assert rc.load_snapshot()["meta"]["run_id"] == 1

    # 2) run_2의 post_promote_sync 실행 중 날짜별 파일이 run_2로 바뀌어도 Flask 날짜별 HTML·API·스냅샷은 모두 run_1 유지!
    client = app_mod.app.test_client()
    observed = []

    def _hook_inspect(_man):
        (day_dir / f"briefing_{dt}.json").write_text(json.dumps(_mk_args(2)["briefing"]), encoding="utf-8")
        snap_rid = rc.load_snapshot()["meta"]["run_id"]
        api_b = client.get(f"/api/re/briefing/{dt}.json").get_json()
        html_c = client.get(f"/re/comic/{dt}/").get_data(as_text=True)
        observed.append((snap_rid, api_b["headline"], "COMIC_RUN_1" in html_c, "COMIC_RUN_2" in html_c))
        return lambda: True

    rdb.promote_release(**_mk_args(2), post_promote_sync=_hook_inspect)
    assert observed == [(1, "HEADLINE_RUN_1", True, False)]
    assert rc.load_snapshot()["meta"]["run_id"] == 2
    assert client.get(f"/api/re/briefing/{dt}.json").get_json()["headline"] == "HEADLINE_RUN_2"
    assert not (data_tmp / ".release_promoting").exists()

    # 3) post_promote_sync 예외 + _rollback_failed=True → .release_promoting 보존 + 다음 승격 차단(표식 오삭제 금지)!
    def _hook_fail_rb(_man):
        e = RuntimeError("ready_fail_and_rb_fail")
        setattr(e, "_rollback_failed", True)
        raise e

    try:
        rdb.promote_release(**_mk_args(3), post_promote_sync=_hook_fail_rb)
        assert False, "should have raised"
    except RuntimeError:
        pass
    assert (data_tmp / ".release_promoting").exists()
    # 표식이 살아있는 상태에서 다음 승격은 표식을 지우지 않고 차단되어야 함!
    try:
        rdb.promote_release(**_mk_args(4))
        assert False, "should have blocked while .release_promoting exists"
    except RuntimeError as exc:
        assert ".release_promoting" in str(exc)
    assert (data_tmp / ".release_promoting").exists()
    (data_tmp / ".release_promoting").unlink()

    # 4) 초기 copytree 실패 시 .release_promoting 즉시 정리!
    orig_copytree = rdb.shutil.copytree
    monkeypatch.setattr(rdb.shutil, "copytree", lambda *a, **kw: (_ for _ in ()).throw(OSError("disk full")))
    try:
        rdb.promote_release(**_mk_args(4))
        assert False, "should have raised"
    except OSError:
        pass
    monkeypatch.setattr(rdb.shutil, "copytree", orig_copytree)
    assert not (data_tmp / ".release_promoting").exists()
    assert rc.load_snapshot()["meta"]["run_id"] == 2

    # 5) DB 잔존 running 이력은 다음 allocate_run_id에서 자동 failed 정리!
    conn = rdb.connect()
    try:
        r_a = rdb.allocate_run_id(conn, as_of_date=dt, kb_week_date="2026-12-14", kb_month_date="2026-11", region_count=67, inbox_used=0, created_at="2026-12-21 19:00:00")
        conn.commit()
        r_b = rdb.allocate_run_id(conn, as_of_date=dt, kb_week_date="2026-12-14", kb_month_date="2026-11", region_count=67, inbox_used=0, created_at="2026-12-21 19:05:00")
        conn.commit()
        st_a = conn.execute("SELECT status FROM re_runs WHERE run_id=?", (r_a,)).fetchone()[0]
        st_b = conn.execute("SELECT status FROM re_runs WHERE run_id=?", (r_b,)).fetchone()[0]
        assert st_a == "failed" and st_b == "running"
    finally:
        conn.close()


def test_r4_sync_drive_requires_active_release_files(tmp_path):
    """R2-P1-03 (R4/R5): sync_drive.py는 활성 파일 누락·null·date/tag/checksum 불일치·sheet 누락·동시 승격 경쟁 차단."""
    import hashlib
    import importlib.util
    import sys

    spec = importlib.util.spec_from_file_location("sync_drive_mod", ROOT / "scripts" / "sync_drive.py")
    sd = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(sd)

    fake_root = tmp_path / "repo"
    dt = "2026-12-21"
    day_dir = fake_root / "data" / "re" / "comics" / dt
    day_dir.mkdir(parents=True)
    b_bytes = json.dumps({"as_of_date": dt}, ensure_ascii=False).encode("utf-8")
    c_bytes = b"\xff\xd8\xff\xd9"
    b_sha = hashlib.sha256(b_bytes).hexdigest()
    c_sha = hashlib.sha256(c_bytes).hexdigest()
    (day_dir / f"briefing_{dt}.json").write_bytes(b_bytes)
    (day_dir / f"{dt}_6cut_comic.jpg").write_bytes(c_bytes)
    (day_dir / "sheet.jpg").write_bytes(c_bytes)
    (day_dir / "ready_for_codex.json").write_text(
        json.dumps({
            "date": dt,
            "run_id": 7,
            "release_tag": "re_run_0007_20261221",
            "briefing_sha256": b_sha,
            "comic_sha256": c_sha,
        }),
        encoding="utf-8",
    )

    fake_drive = tmp_path / "drive"
    fake_drive.mkdir()
    sd.ROOT = fake_root
    sd.RE_COMICS_DIR = fake_root / "data" / "re" / "comics"
    sd._find_local_drive_root = lambda: fake_drive
    orig_argv = sys.argv[:]
    try:
        sys.argv = ["sync_drive.py", "--market", "re", "--date", dt]
        # 1) latest/release.json 누락 → exit 1!
        assert sd.main() == 1
        # 2) latest/release.json이 null → exit 1!
        lat = fake_root / "data" / "re" / "latest"
        lat.mkdir(parents=True)
        (lat / "release.json").write_text("null", encoding="utf-8")
        (lat / "briefing.json").write_bytes(b_bytes)
        assert sd.main() == 1
        # 3) checksums[briefing.json] 불일치 → exit 1!
        (lat / "release.json").write_text(
            json.dumps({"run_id": 7, "as_of_date": dt, "release_tag": "re_run_0007_20261221", "checksums": {"briefing.json": "0" * 64}}),
            encoding="utf-8",
        )
        assert sd.main() == 1
        # 4) 정상 매니페스트 + 일치 해시 → exit 0!
        (lat / "release.json").write_text(
            json.dumps({
                "run_id": 7,
                "as_of_date": dt,
                "release_tag": "re_run_0007_20261221",
                "checksums": {"briefing.json": b_sha},
                "comic_checksums": {dt: {"file": "sheet.jpg", "sha256": c_sha}},
            }),
            encoding="utf-8",
        )
        assert sd.main() == 0
        # 4-b) 복사 후 동시 승격 감지 시 대상 파일 원복/정리!
        dst_day = fake_drive / "RE" / dt
        for f in list(dst_day.iterdir()):
            f.unlink()
        orig_loads = sd.json.loads
        loads_seen = {"n": 0}
        def _flip_post_lman(txt, *a, **kw):
            obj = orig_loads(txt, *a, **kw)
            if isinstance(obj, dict) and obj.get("run_id") == 7 and "checksums" in obj:
                loads_seen["n"] += 1
                if loads_seen["n"] >= 2:
                    obj["run_id"] = 8
            return obj
        sd.json.loads = _flip_post_lman
        try:
            assert sd.main() == 1
        finally:
            sd.json.loads = orig_loads
        assert list(dst_day.iterdir()) == [], "post-copy failure must clean up newly copied files"
        # 5) ready.date 타일 변조 → exit 1!
        bad_ready = json.loads((day_dir / "ready_for_codex.json").read_text(encoding="utf-8"))
        bad_ready["date"] = "2026-12-20"
        (day_dir / "ready_for_codex.json").write_text(json.dumps(bad_ready), encoding="utf-8")
        assert sd.main() == 1
    finally:
        sys.argv = orig_argv


def test_r4_drawer_outside_main_and_ssr_bond_lag_notice(monkeypatch):
    """R3-P2-02 (R4/R5) & R2-P1-11 (R4/R5): 드로어가 <main> 외부에 렌더 + 지연 관측일 SSR 무조건 검증."""
    import copy
    import webapp.app as app_mod

    rc = app_mod.RC

    client = app_mod.app.test_client()
    for url in ("/re/", "/re/screener", "/re/comic"):
        resp = client.get(url)
        assert resp.status_code == 200
        html = resp.get_data(as_text=True)
        main_end = html.index("</main>")
        drawer_pos = html.index('id="re-drawer"')
        veil_pos = html.index('id="re-drawer-veil"')
        assert drawer_pos > main_end and veil_pos > main_end, f"{url} drawer must be outside <main>"

    # 합성 지연 관측일(1년물 12-18 vs 3/5/10년물 12-21 15:49)을 주입해 SSR 안내 출력을 무조건 실행·검증!
    orig_load = rc.load_snapshot

    def _lagged_snap(rel_dir=None):
        s = copy.deepcopy(orig_load(rel_dir=rel_dir))
        bonds = s.setdefault("rates", {}).setdefault("bonds", {})
        bonds["kr1y"] = {"id": "KR1Y", "name": "국고채 1년", "value": 3.65, "change": 0.0, "observed_at": "2026-12-18 16:13", "source": "test"}
        bonds["kr3y"] = {"id": "KR3Y", "name": "국고채 3년", "value": 3.53, "change": 0.0, "observed_at": "2026-12-21 15:49", "source": "test"}
        bonds["kr5y"] = {"id": "KR5Y", "name": "국고채 5년", "value": 3.60, "change": -0.01, "observed_at": "2026-12-21 15:49", "source": "test"}
        bonds["kr10y"] = {"id": "KR10Y", "name": "국고채 10년", "value": 3.67, "change": 0.0, "observed_at": "2026-12-21 15:49", "source": "test"}
        return s

    monkeypatch.setattr(rc, "load_snapshot", _lagged_snap)
    home_html = client.get("/re/").get_data(as_text=True)
    assert "국고채 2026-12-21 15:49 기준" in home_html
    assert "1년 12-18 기준" in home_html


def test_r4_node_re_map_gen_guard_pins_130_and_partial_live_rates():
    """R2-P1-05/07/11 (R5): Node 실측 — 세대·[8]·타지역코드 거부, 서울 130/130 개별 행정동·연결선, 부분 금리 복원."""
    if not _find_node_argv():
        pytest.skip("node not installed")

    js_probe = r"""
    const fs = require("fs");
    const path = require("path");
    const ROOT = process.cwd();
    const mapSrc = fs.readFileSync(path.join(ROOT, "webapp/static/js/re_map.js"), "utf8");
    const deskSrc = fs.readFileSync(path.join(ROOT, "webapp/static/js/re_desk.js"), "utf8");

    // 1) re_map.js: parseStrictRunId([8] 거부), loadRegionsIndex(세대 누락 거부), loadRegionDetail(타 지역 kb_code 거부)
    const mParseRid = mapSrc.match(/function parseStrictRunId\([\s\S]*?\n  \}/)[0];
    const mLoadIdx = mapSrc.match(/async function loadRegionsIndex\([\s\S]*?\n  \}/)[0];
    const mLoadDet = mapSrc.match(/async function loadRegionDetail\([\s\S]*?\n  \}/)[0];
    const state = {
      releaseTag: "re_run_0008_20261221", runId: 8,
      shardCache: { "00": {} }, detailCache: {},
      regionsList: [{ kb_code: "1135000000", detail_bucket: "07" }],
      regionsByCode: { "1135000000": { kb_code: "1135000000", detail_bucket: "07" } },
      regionsReady: true, regionsError: false,
    };
    const fakeDocMap = { body: { getAttribute: () => "" } };
    const fakeWinMap = { dispatchEvent: () => {}, CustomEvent: function(){} };
    const fetchNoGen = async () => ({ ok: true, json: async () => ({ items: [{ kb_code: "1168000000" }] }) });
    const fetchWrongKb = async () => ({
      ok: true,
      json: async () => ({ kb_code: "4146100000", detail_bucket: "07", release_tag: "re_run_0008_20261221", run_id: 8, name: "용인시 처인구" }),
    });
    const tools = new Function(
      "state", "fetch", "document", "window", "md5Bucket16", "rebuildRegulationLayer", "repaintChoropleth",
      mParseRid + "\n" + mLoadIdx + "\n" + mLoadDet + "\nreturn { parseStrictRunId, loadRegionsIndex, loadRegionDetail };"
    );
    const tWrong = tools(state, fetchWrongKb, fakeDocMap, fakeWinMap, () => "07", () => {}, () => {});
    const tNoGen = tools(state, fetchNoGen, fakeDocMap, fakeWinMap, () => "07", () => {}, () => {});

    // 2) re_map.js: 실제 renderDongMinimap()으로 서울 130/130 개별 행정동 경계·최소거리·연결선 전수 검증!
    const geoMain = JSON.parse(fs.readFileSync(path.join(ROOT, "webapp/static/geo/capital_re.json"), "utf8"));
    const seoulDongsAll = JSON.parse(fs.readFileSync(path.join(ROOT, "webapp/static/geo/seoul_dongs.json"), "utf8")).by_gu;
    const activeDir = process.env.RE_ACTIVE_DIR;
    const details = {};
    for (let i = 0; i < 16; i++) {
      Object.assign(details, JSON.parse(fs.readFileSync(path.join(activeDir, `details/${String(i).padStart(2, "0")}.json`), "utf8")));
    }
    class FakeEl {
      constructor(tag) { this.tagName = tag; this.attrs = {}; this.children = []; this.textContent = ""; this.innerHTML = ""; }
      setAttribute(k, v) { this.attrs[k] = String(v); }
      getAttribute(k) { return this.attrs[k] ?? null; }
      appendChild(c) { this.children.push(c); return c; }
      addEventListener() {}
    }
    const mmDoc = { createElementNS: (ns, t) => new FakeEl(t), createElement: (t) => new FakeEl(t) };
    const mmState = { geo: geoMain, selectedComplexName: null };
    const svgEl = (t, a, txt) => { const e = new FakeEl(t); if (a) Object.entries(a).forEach(([k, v]) => { if (v != null) e.setAttribute(k, v); }); if (txt != null) e.textContent = String(txt); return e; };
    const polyToD = (ps, pr) => (ps || []).map((r) => r.map((pt, i) => (i ? "L" : "M") + pr(pt[0], pt[1]).map((v) => v.toFixed(1)).join(",")).join("") + "Z").join("");
    const lineToD = (cs, pr) => (cs || []).map((pt, i) => (i ? "L" : "M") + pr(pt[0], pt[1]).map((v) => v.toFixed(1)).join(",")).join("");
    const rectsOverlap = (a, b) => !(a.x + a.w <= b.x || b.x + b.w <= a.x || a.y + a.h <= b.y || b.y + b.h <= a.y);
    const COS_LAT = Math.cos((37.55 * Math.PI) / 180);
    const iS = mapSrc.indexOf("function renderDongMinimap(");
    const iE = mapSrc.indexOf("\n  function ", iS + 30);
    const renderDongMinimap = new Function(
      "document", "window", "state", "svgEl", "polyToD", "lineToD", "rectsOverlap", "COS_LAT", "selectDongInDrawer",
      mapSrc.slice(iS, iE) + "\nreturn renderDongMinimap;"
    )(mmDoc, { innerWidth: 1280 }, mmState, svgEl, polyToD, lineToD, rectsOverlap, COS_LAT, () => {});
    const parseRings = (d) => d.split("Z").map((s) => Array.from(s.matchAll(/[ML](-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?)/g)).map((m) => [parseFloat(m[1]), parseFloat(m[2])])).filter((r) => r.length >= 3);
    const pipRing = (x, y, r) => { let ins = false; for (let i = 0; i < r.length - 1; i++) { const [x1, y1] = r[i], [x2, y2] = r[i + 1]; if (((y1 > y) !== (y2 > y)) && (x < ((x2 - x1) * (y - y1)) / (y2 - y1 + 1e-18) + x1)) ins = !ins; } return ins; };
    const pipRings = (x, y, rs) => rs.some((r) => pipRing(x, y, r));
    let seoulTotal = 0, seoulExactOk = 0, minPairD = 999, closePairs = 0;
    for (const det of Object.values(details)) {
      if (det.sido !== "서울") continue;
      const dp = seoulDongsAll[det.kb_code] || [];
      const box = new FakeEl("div");
      renderDongMinimap(box, det, dp, null);
      const gInner = box.children[0].children[1];
      const dPaths = gInner.children.filter((c) => c.tagName === "path" && (c.attrs.class || "").includes("re-dong-poly")).map((p) => ({ title: p.children[0].textContent, rings: parseRings(p.attrs.d || "") }));
      const pins = gInner.children[gInner.children.length - 2].children.map((g) => {
        const m = g.attrs.transform.match(/translate\((-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?)\)/);
        return { x: parseFloat(m[1]), y: parseFloat(m[2]), label: g.attrs["aria-label"] || "" };
      });
      for (let i = 0; i < pins.length; i++) for (let j = i + 1; j < pins.length; j++) {
        const dist = Math.hypot(pins[i].x - pins[j].x, pins[i].y - pins[j].y);
        if (dist < minPairD) minPairD = dist;
        if (dist < 12) closePairs++;
      }
      det.dongs.forEach((d) => d.complexes.forEach((cx) => {
        seoulTotal++;
        const rawDp = dp.find((p) => pipRings(cx.lon, cx.lat, p.polys));
        const pin = pins.find((p) => p.label.startsWith(cx.name + " ("));
        const finDp = pin && dPaths.find((p) => pipRings(pin.x, pin.y, p.rings));
        if (rawDp && finDp && finDp.title.startsWith(rawDp.name)) seoulExactOk++;
      }));
    }

    // 3) re_desk.js: 부분 실시간 응답 시 미수신 만기(KR5Y) 스냅샷 수치 복원 확인
    const mRates = deskSrc.match(/async function refreshLiveRates\([\s\S]*?\n  \}/)[0];
    const mkNode = (initText) => ({
      textContent: initText,
      className: "tk-chg down",
      attrs: {},
      setAttribute(k, v) { this.attrs[k] = String(v); },
      getAttribute(k) { return this.attrs[k] ?? null; },
      hasAttribute(k) { return Object.prototype.hasOwnProperty.call(this.attrs, k); },
    });
    const el1y = mkNode("3.67%");
    const el5y = mkNode("3.60%");
    const tkVal = mkNode("3.60%");
    const tkChg = mkNode("-0.01%p");
    const tkPill = { querySelector: (s) => (s === "[data-tk-val]" ? tkVal : tkChg) };
    const statusEl = mkNode("국고채 2026-12-21 15:49 기준 · COFIX 2026-11");
    const fakeDoc = {
      body: { getAttribute: (k) => (k === "data-market" ? "re" : "") },
      getElementById: (id) => (id === "re-rates-status" ? statusEl : null),
      querySelectorAll: (sel) => {
        if (sel === "[data-live-bond]") return [el1y, el5y];
        if (sel === '[data-live-bond="KR1Y"]') return [el1y];
        if (sel === '[data-live-bond="KR5Y"]') return [el5y];
        if (sel === '[data-live-tk="KR5Y"]') return [tkPill];
        return [];
      },
    };
    let step = 0;
    const fakeFetchRates = async () => {
      step++;
      if (step === 1) {
        return { ok: true, json: async () => ({ ok: true, observed_at: "2026-12-21 16:00", bonds: { KR1Y: { value: 3.70, observed_at: "2026-12-21 16:00" }, KR5Y: { value: 3.98, change: 0.12, observed_at: "2026-12-21 16:00" } } }) };
      }
      return { ok: true, json: async () => ({ ok: true, observed_at: "2026-12-21 16:05", bonds: { KR1Y: { value: 3.71, observed_at: "2026-12-21 16:05" } } }) };
    };
    const runRates = new Function("document", "fetch", mRates + "\nreturn refreshLiveRates;")(fakeDoc, fakeFetchRates);

    (async () => {
      let wrongKbErr = "";
      try { await tWrong.loadRegionDetail("1135000000", null, false); } catch (e) { wrongKbErr = e.message; }
      const arrayRunIdParsed = tWrong.parseStrictRunId([8]);
      const idxOk = await tNoGen.loadRegionsIndex(false);
      // R18 (R17-P2-06): 이미 확인된 색인(regionsReady=true) 상태에서 pre-aborted 신호로 loadRegionsIndex 호출 시 무조건 false 반환 + 요청/세대 변동 0!
      let preAbFetchC = 0;
      const preAbState = { regionsReady: true, regionsReqGen: 1, releaseTag: "re_run_0017", runId: 17, maxConfirmedRunId: 17, regionsList: new Array(67), regionsByCode: {}, shardCache: {}, detailCache: {}, detailCacheMeta: {} };
      const tPreAb = tools(preAbState, async () => { preAbFetchC++; return { ok: true, json: async () => ({}) }; }, fakeDocMap, fakeWinMap, () => "07", () => {}, () => {});
      const preAbRet = await tPreAb.loadRegionsIndex(true, { aborted: true });
      const preAbOk = preAbRet === false && preAbFetchC === 0 && preAbState.regionsReqGen === 1 && preAbState.regionsReady === true;
      await runRates();
      const live5y = el5y.textContent;
      await runRates();
      const restored5y = el5y.textContent;
      const restoredTk5y = tkVal.textContent;
      console.log(JSON.stringify({
        wrongKbErr, arrayRunIdParsed,
        idxOk, preAbOk, regionsReady: state.regionsReady, releaseTag: state.releaseTag, runId: state.runId,
        seoulTotal, seoulExactOk, closePairs, minPairD: Number(minPairD.toFixed(3)),
        live5y, restored5y, restoredTk5y, status: statusEl.textContent,
      }));
    })();
    """
    proc = _run_node_stdin(js_probe, path_env={"RE_ACTIVE_DIR": str(RC.active_release_dir())})
    res = json.loads(proc.stdout)
    assert res["wrongKbErr"] == "REGION_CODE_MISMATCH"
    assert res["arrayRunIdParsed"] is None
    assert res["idxOk"] is False
    assert res["preAbOk"] is True
    assert res["regionsReady"] is False
    assert res["releaseTag"] == "" and res["runId"] is None
    assert res["seoulTotal"] == 130 and res["seoulExactOk"] == 130
    assert res["closePairs"] == 0 and res["minPairD"] >= 13.5
    assert res["live5y"] == "3.98%"
    assert res["restored5y"] == "3.60%"
    assert res["restoredTk5y"] == "3.60%"
    assert "5년 미수신" in res["status"]


def test_r5_decimal_wow_boundary_and_composite_integrity_blocks(tmp_path):
    """R2-P0-03 & R2-P0-04 (R5): 미세 반대 부호·정확한 0.05%p 대칭·복합 권역/순위/LTV문구/금리/직전주 변조 전건 차단."""
    from re_desk.collector import parse_kb_weekly_payload
    from re_desk.db import atomic_write_json, detail_bucket
    from webapp.re_content import active_release_dir, verify_release_logical_integrity

    def _mk_kb(prev_v, cur_v, api_w):
        return {
            "dataBody": {
                "data": {
                    "업데이트일자": "20261214",
                    "날짜리스트": ["20261207", "20261214"],
                    "데이터리스트": [{"지역코드": "1168000000", "지역명": "강남구", "dataList": [prev_v, cur_v, api_w]}],
                }
            }
        }

    # 미세 반대 부호 전건 차단 + 정확한 0.05%p 경계 대칭 수용!
    assert parse_kb_weekly_payload(_mk_kb(100.00, 100.01, -0.005), max_date="2026-12-21")["error"]
    assert parse_kb_weekly_payload(_mk_kb(100.00, 100.004, -0.04), max_date="2026-12-21")["error"]
    assert parse_kb_weekly_payload(_mk_kb(100.00, 100.07, 0.12), max_date="2026-12-21")["error"] is None
    assert parse_kb_weekly_payload(_mk_kb(100.00, 100.07, 0.02), max_date="2026-12-21")["error"] is None
    assert parse_kb_weekly_payload(_mk_kb(100.00, 100.07, 0.121), max_date="2026-12-21")["error"]

    src_dir = active_release_dir()

    def _clone(tag: str) -> Path:
        dst = tmp_path / tag
        shutil.copytree(src_dir, dst)
        return dst

    # 1) 타 권역(관악구)을 경기 남부 선도로 주입 → 차단!
    rel1 = _clone("cross_zone_leader")
    s1 = json.loads((rel1 / "snapshot.json").read_text(encoding="utf-8"))
    idx1 = json.loads((rel1 / "regions_index.json").read_text(encoding="utf-8"))
    gwanak = next(x for x in idx1["items"] if x["kb_code"] == "1162000000")
    gg_south = next(z for z in s1["zone_summary"] if z["zone"] == "경기 남부")
    gg_south["leader_kb_code"] = gwanak["kb_code"]
    gg_south["leader_name"] = gwanak["name"]
    gg_south["leader_wow_pct"] = gwanak["wow_sale_pct"]
    atomic_write_json(rel1 / "snapshot.json", s1)
    ok, reason = verify_release_logical_integrity(rel1, check_pointer=False)
    assert not ok and "snapshot_zone_leader_outside_zone" in reason

    # 2) 순위표 8회 복제 → 차단!
    rel2 = _clone("dup_top8")
    s2 = json.loads((rel2 / "snapshot.json").read_text(encoding="utf-8"))
    s2["top_gainers_seoul"] = [dict(s2["top_gainers_seoul"][0]) for _ in range(8)]
    atomic_write_json(rel2 / "snapshot.json", s2)
    ok, reason = verify_release_logical_integrity(rel2, check_pointer=False)
    assert not ok and "snapshot_list_duplicate_code" in reason

    # 3) 규제지역 LTV 문구 40% -> 70% 변조 → 차단!
    rel3 = _clone("ltv70_text")
    idx3 = json.loads((rel3 / "regions_index.json").read_text(encoding="utf-8"))
    nowon_i = next(x for x in idx3["items"] if x["kb_code"] == "1135000000")
    nowon_i["regulation"] = nowon_i["regulation"].replace("무주택 LTV 40%", "무주택 LTV 70%")
    atomic_write_json(rel3 / "regions_index.json", idx3)
    bk = detail_bucket("1135000000")
    sh3 = json.loads((rel3 / "details" / f"{bk}.json").read_text(encoding="utf-8"))
    sh3["1135000000"]["regulation"] = nowon_i["regulation"]
    atomic_write_json(rel3 / "details" / f"{bk}.json", sh3)
    ok, reason = verify_release_logical_integrity(rel3, check_pointer=False)
    assert not ok and "reg_ltv_text_mismatch" in reason

    # 4) gg_falling_count=99 변조 → 차단!
    rel4 = _clone("falling_99")
    s4 = json.loads((rel4 / "snapshot.json").read_text(encoding="utf-8"))
    s4["macro"]["gg_falling_count"] = 99
    atomic_write_json(rel4 / "snapshot.json", s4)
    ok, reason = verify_release_logical_integrity(rel4, check_pointer=False)
    assert not ok and "macro_falling_count_mismatch" in reason

    # 5) snapshot.rates.kr5y=99.0 변조 → 차단!
    rel5 = _clone("kr5y_99")
    s5 = json.loads((rel5 / "snapshot.json").read_text(encoding="utf-8"))
    s5["rates"]["kr5y"] = 99.0
    atomic_write_json(rel5 / "snapshot.json", s5)
    ok, reason = verify_release_logical_integrity(rel5, check_pointer=False)
    assert not ok and "rates_vs_bond_mismatch" in reason

    # 6) 직전 주 지수 1.5배 변조 → 차단!
    rel6 = _clone("prev1w_15x")
    bk6 = detail_bucket("1168000000")
    sh6 = json.loads((rel6 / "details" / f"{bk6}.json").read_text(encoding="utf-8"))
    sh6["1168000000"]["sale_series_52w"][-2] = round(sh6["1168000000"]["sale_series_52w"][-1] * 1.5, 2)
    atomic_write_json(rel6 / "details" / f"{bk6}.json", sh6)
    ok, reason = verify_release_logical_integrity(rel6, check_pointer=False)
    assert not ok and "shard_series_wow" in reason


def test_r6_p0_2_sido_swap_ranking_regulation_and_policy_rules(tmp_path):
    """R2-P0-04 (R6): 서울×경기 시도 상호 교환, 순위표 regulation 변조, rates.policy_rules 변조 전건 차단."""
    from re_desk.db import atomic_write_json, detail_bucket
    from webapp.re_content import active_release_dir, verify_release_logical_integrity

    src_dir = active_release_dir()

    def _clone(name: str) -> Path:
        dst = tmp_path / name
        shutil.copytree(src_dir, dst)
        return dst

    # 1) 도봉구(1132000000) <-> 광명시(4121000000) sido 동시 상호 교환 → 차단!
    rel1 = _clone("sido_swap")
    idx1 = json.loads((rel1 / "regions_index.json").read_text(encoding="utf-8"))
    for it in idx1["items"]:
        if it["kb_code"] == "1132000000":
            it["sido"] = "경기"
        elif it["kb_code"] == "4121000000":
            it["sido"] = "서울"
    atomic_write_json(rel1 / "regions_index.json", idx1)
    for kb, new_sido in (("1132000000", "경기"), ("4121000000", "서울")):
        bk = detail_bucket(kb)
        sh = json.loads((rel1 / "details" / f"{bk}.json").read_text(encoding="utf-8"))
        sh[kb]["sido"] = new_sido
        atomic_write_json(rel1 / "details" / f"{bk}.json", sh)
    ok, reason = verify_release_logical_integrity(rel1, check_pointer=False)
    assert not ok and "index_sido_zone_policy_mismatch" in reason

    # 2) 순위표(top_gainers_seoul) 내 복사된 regulation LTV 40% -> 70% 변조 → 차단!
    rel2 = _clone("rank_reg_ltv")
    s2 = json.loads((rel2 / "snapshot.json").read_text(encoding="utf-8"))
    s2["top_gainers_seoul"][0]["regulation"] = "투기과열·조정대상지역 (2026-12 유지 · 무주택 LTV 70%)"
    atomic_write_json(rel2 / "snapshot.json", s2)
    ok, reason = verify_release_logical_integrity(rel2, check_pointer=False)
    assert not ok and "snapshot_vs_index_mismatch" in reason and "regulation" in reason

    # 3) snapshot.rates.policy_rules.ltv_regulated 0.40 -> 0.70 변조 → 차단!
    rel3 = _clone("policy_rules_ltv")
    s3 = json.loads((rel3 / "snapshot.json").read_text(encoding="utf-8"))
    s3["rates"]["policy_rules"]["ltv_regulated"] = 0.70
    atomic_write_json(rel3 / "snapshot.json", s3)
    ok, reason = verify_release_logical_integrity(rel3, check_pointer=False)
    assert not ok and "rates_policy_rules_mismatch" in reason


def test_r6_p1_1_next_date_uncommitted_briefing_blocked(tmp_path, monkeypatch):
    """R2-P1-04 A (R6): 다음 날짜(2026-12-22) 승격 중 및 롤백 실패 후 신규 날짜 브리핑·만화·시트 노출 0건."""
    import re_desk.db as rdb
    import webapp.app as app_mod

    rc = app_mod.RC
    data_tmp = tmp_path / "re_data"
    rel_tmp = data_tmp / "releases"
    lat_tmp = data_tmp / "latest"
    com_tmp = data_tmp / "comics"
    rel_tmp.mkdir(parents=True)
    (com_tmp / "2026-12-21").mkdir(parents=True)
    (com_tmp / "2026-12-21" / "sheet.jpg").write_bytes(b"\xff\xd8\xff\xd9")

    monkeypatch.setattr(rdb, "DATA_DIR", data_tmp)
    monkeypatch.setattr(rdb, "RELEASES_DIR", rel_tmp)
    monkeypatch.setattr(rdb, "LATEST_DIR", lat_tmp)
    monkeypatch.setattr(rdb, "DB_PATH", data_tmp / "re.db")
    monkeypatch.setattr(rdb, "ensure_dirs", lambda: rel_tmp.mkdir(parents=True, exist_ok=True))
    monkeypatch.setattr(rc, "DATA_DIR", data_tmp)
    monkeypatch.setattr(rc, "RELEASES_DIR", rel_tmp)
    monkeypatch.setattr(rc, "LATEST_DIR", lat_tmp)
    monkeypatch.setattr(rc, "COMICS_DIR", com_tmp)
    monkeypatch.setattr(app_mod, "RE_COMICS_DIR", com_tmp)

    def _mk(rid: int, dt: str):
        tag = f"re_run_{rid:04d}_{dt.replace('-', '')}"
        return {
            "run_id": rid,
            "as_of_date": dt,
            "release_tag": tag,
            "snapshot": {"meta": {"run_id": rid, "release_tag": tag, "as_of_date": dt}},
            "regions_payload": {"run_id": rid, "release_tag": tag, "items": []},
            "region_details": {},
            "briefing": {"as_of_date": dt, "headline": f"HL_{dt}_{rid}", "stories": [], "comic": {"date": dt, "title": f"CT_{dt}_{rid}"}},
            "validator": lambda _d: (True, "ok"),
        }

    rdb.promote_release(**_mk(1, "2026-12-21"))
    (com_tmp / "2026-12-21" / "briefing_2026-12-21.json").write_text(json.dumps(_mk(1, "2026-12-21")["briefing"]), encoding="utf-8")

    client = app_mod.app.test_client()
    mid_statuses = []

    def _next_day_fail_hook(_man):
        d2 = com_tmp / "2026-12-22"
        d2.mkdir(parents=True, exist_ok=True)
        (d2 / "sheet.jpg").write_bytes(b"\xff\xd8\xff\xd9")
        (d2 / "briefing_2026-12-22.json").write_text(json.dumps(_mk(2, "2026-12-22")["briefing"]), encoding="utf-8")
        # 포인터 전환 전: 다음 날짜 JSON·HTML·시트 모두 404, archive에도 미포함!
        mid_statuses.append((
            client.get("/api/re/briefing/2026-12-22.json").status_code,
            client.get("/re/comic/2026-12-22/").status_code,
            client.get("/re/comics/2026-12-22/sheet.jpg").status_code,
            [a["date"] for a in rc.list_comic_archive()],
        ))
        err = RuntimeError("db_and_rb_fail")
        setattr(err, "_rollback_failed", True)
        raise err

    try:
        rdb.promote_release(**_mk(2, "2026-12-22"), post_promote_sync=_next_day_fail_hook)
        assert False
    except RuntimeError:
        pass

    assert mid_statuses == [(404, 404, 404, ["2026-12-21"])]
    # 롤백 실패 후 파일이 남아있어도 여전히 404!
    assert client.get("/api/re/briefing/2026-12-22.json").status_code == 404
    assert client.get("/re/comic/2026-12-22/").status_code == 404
    assert client.get("/re/comics/2026-12-22/sheet.jpg").status_code == 404


def test_r6_p1_2_uncommitted_unlink_permission_error_aborts(tmp_path, monkeypatch):
    """R2-P1-04 C/D/E (R6): .uncommitted 삭제 PermissionError 시 예외 무시 금지 — 즉시 승격 중단·이전 세대 보존."""
    import re_desk.db as rdb

    data_tmp = tmp_path / "re_data"
    rel_tmp = data_tmp / "releases"
    lat_tmp = data_tmp / "latest"
    rel_tmp.mkdir(parents=True)

    monkeypatch.setattr(rdb, "DATA_DIR", data_tmp)
    monkeypatch.setattr(rdb, "RELEASES_DIR", rel_tmp)
    monkeypatch.setattr(rdb, "LATEST_DIR", lat_tmp)
    monkeypatch.setattr(rdb, "DB_PATH", data_tmp / "re.db")
    monkeypatch.setattr(rdb, "ensure_dirs", lambda: rel_tmp.mkdir(parents=True, exist_ok=True))

    def _mk(rid: int):
        tag = f"re_run_{rid:04d}_20261221"
        return {
            "run_id": rid,
            "as_of_date": "2026-12-21",
            "release_tag": tag,
            "snapshot": {"meta": {"run_id": rid, "release_tag": tag, "as_of_date": "2026-12-21"}},
            "regions_payload": {"run_id": rid, "release_tag": tag, "items": []},
            "region_details": {},
            "briefing": {"as_of_date": "2026-12-21"},
            "validator": lambda _d: (True, "ok"),
        }

    rdb.promote_release(**_mk(1))
    orig_unlink = Path.unlink

    def _deny_uncommitted(self, *a, **kw):
        if self.name == ".uncommitted":
            raise PermissionError("locked .uncommitted")
        return orig_unlink(self, *a, **kw)

    monkeypatch.setattr(Path, "unlink", _deny_uncommitted)
    try:
        rdb.promote_release(**_mk(2))
        assert False, "PermissionError on .uncommitted must abort promotion"
    except PermissionError:
        pass
    monkeypatch.setattr(Path, "unlink", orig_unlink)

    assert not (data_tmp / ".release_promoting").exists()
    assert (rel_tmp / "run_0002" / ".uncommitted").exists()
    ptr = json.loads((data_tmp / "current_release.json").read_text(encoding="utf-8"))
    lat_man = json.loads((lat_tmp / "release.json").read_text(encoding="utf-8"))
    assert ptr["run_id"] == 1 and lat_man["run_id"] == 1


def test_r6_p1_3_freeze_guards_concurrent_sheet_and_promotion_source():
    """R2-P1-03 (R6): freeze.py가 선스냅샷 만화 복사 및 빌드 중 동시 승격·시트 교체 감지 시 즉시 중단하는지 검증."""
    freeze_src = (ROOT / "webapp" / "freeze.py").read_text(encoding="utf-8")
    assert "pre_comic_snap = _snapshot_re_comics(re_as_of_pre)" in freeze_src
    assert "post_comic_snap = _snapshot_re_comics(re_as_of_pre)" in freeze_src
    assert "빌드 도중 부동산 활성 포인터 세대 변경 감지" in freeze_src
    assert "빌드 도중 부동산 만화 시트 변경 감지" in freeze_src


def test_r6_p1_4_node_static_shard_cache_eviction_and_first_retry_recovery():
    """R2-P1-05 (R6): 정적 모드 상세 검증 실패 시 오염된 shardCache 즉시 폐기 → 원본 복구 후 첫 재시도로 복구."""
    if not _find_node_argv():
        pytest.skip("node not installed")

    js_probe = r"""
    const fs = require("fs");
    const path = require("path");
    const ROOT = process.cwd();
    const mapSrc = fs.readFileSync(path.join(ROOT, "webapp/static/js/re_map.js"), "utf8");
    const mParseRid = mapSrc.match(/function parseStrictRunId\([\s\S]*?\n  \}/)[0];
    const mLoadIdx = mapSrc.match(/async function loadRegionsIndex\([\s\S]*?\n  \}/)[0];
    const mLoadDet = mapSrc.match(/async function loadRegionDetail\([\s\S]*?\n  \}/)[0];
    const state = {
      releaseTag: "re_run_0009_20261221", runId: 9,
      shardCache: {}, detailCache: {},
      regionsList: [{ kb_code: "1135000000", detail_bucket: "01" }],
      regionsByCode: { "1135000000": { kb_code: "1135000000", detail_bucket: "01" } },
      regionsReady: true, regionsError: false,
    };
    // 정적 모드 강제!
    const fakeDoc = { body: { getAttribute: (k) => (k === "data-static-build" ? "1" : "") } };
    const fakeWin = { dispatchEvent: () => {}, CustomEvent: function(){} };
    let fetches = 0;
    const fakeFetch = async () => {
      fetches++;
      if (fetches === 1) {
        return { ok: true, json: async () => ({ "1135000000": { kb_code: "4146100000", detail_bucket: "01", release_tag: "re_run_0009_20261221", run_id: 9, name: "용인시 처인구" } }) };
      }
      return { ok: true, json: async () => ({ "1135000000": { kb_code: "1135000000", detail_bucket: "01", release_tag: "re_run_0009_20261221", run_id: 9, name: "노원구" } }) };
    };
    const { loadRegionDetail } = new Function(
      "state", "fetch", "document", "window", "md5Bucket16", "rebuildRegulationLayer", "repaintChoropleth",
      mParseRid + "\n" + mLoadIdx + "\n" + mLoadDet + "\nreturn { loadRegionDetail };"
    )(state, fakeFetch, fakeDoc, fakeWin, () => "01", () => {}, () => {});

    (async () => {
      let firstErr = "";
      try { await loadRegionDetail("1135000000", null, false); } catch (e) { firstErr = e.message; }
      const shardAfterFail = Object.prototype.hasOwnProperty.call(state.shardCache, "01");
      const detailAfterFail = Object.prototype.hasOwnProperty.call(state.detailCache, "1135000000");
      // 서버 정상화 후 첫 재시도로 즉시 복구!
      const recovered = await loadRegionDetail("1135000000", null, false);
      const shardAfterOk = Object.prototype.hasOwnProperty.call(state.shardCache, "01");
      console.log(JSON.stringify({
        firstErr, shardAfterFail, detailAfterFail, fetches,
        recoveredKb: recovered && recovered.kb_code,
        recoveredName: recovered && recovered.name,
        shardAfterOk,
      }));
    })();
    """
    proc = _run_node_stdin(js_probe)
    res = json.loads(proc.stdout)
    assert res["firstErr"] == "REGION_CODE_MISMATCH"
    assert res["shardAfterFail"] is False
    assert res["detailAfterFail"] is False
    assert res["fetches"] == 2
    assert res["recoveredKb"] == "1135000000" and res["recoveredName"] == "노원구"
    assert res["shardAfterOk"] is True


def test_r7_p0_name_swap_canonical_reg_and_runtime_tampered_snapshot_503(tmp_path, monkeypatch):
    """R2-P0-04 (R7): 동일 권역 내 지역명 교환·생애최초/화성시 LTV 문구 변조 차단 + 활성 스냅샷 변조 시 503 차단."""
    from re_desk.db import atomic_write_json, detail_bucket
    import webapp.app as app_mod

    rc = app_mod.RC
    src_dir = rc.active_release_dir()

    def _clone(name: str) -> Path:
        dst = tmp_path / name
        shutil.copytree(src_dir, dst)
        return dst

    # 1) 동일 권역(경기 남부) 내 규제(기흥구 4146300000) <-> 비규제(처인구 4146100000) 지역명 교환 → 차단!
    rel1 = _clone("name_swap")
    idx1 = json.loads((rel1 / "regions_index.json").read_text(encoding="utf-8"))
    for it in idx1["items"]:
        if it["kb_code"] == "4146100000":
            it["name"] = "용인시 기흥구"
        elif it["kb_code"] == "4146300000":
            it["name"] = "용인시 처인구"
    atomic_write_json(rel1 / "regions_index.json", idx1)
    for kb, nm in (("4146100000", "용인시 기흥구"), ("4146300000", "용인시 처인구")):
        bk = detail_bucket(kb)
        sh = json.loads((rel1 / "details" / f"{bk}.json").read_text(encoding="utf-8"))
        sh[kb]["name"] = nm
        atomic_write_json(rel1 / "details" / f"{bk}.json", sh)
    ok, reason = rc.verify_release_logical_integrity(rel1, check_pointer=False)
    assert not ok and "index_sido_zone_policy_mismatch" in reason

    # 2) 규제지역 생애최초 70% -> 40% 변조 → 차단!
    rel2 = _clone("first_ltv_40")
    idx2 = json.loads((rel2 / "regions_index.json").read_text(encoding="utf-8"))
    nw = next(x for x in idx2["items"] if x["kb_code"] == "1135000000")
    nw["regulation"] = nw["regulation"].replace("생애최초 70%", "생애최초 40%")
    atomic_write_json(rel2 / "regions_index.json", idx2)
    bk_nw = detail_bucket("1135000000")
    sh2 = json.loads((rel2 / "details" / f"{bk_nw}.json").read_text(encoding="utf-8"))
    sh2["1135000000"]["regulation"] = nw["regulation"]
    atomic_write_json(rel2 / "details" / f"{bk_nw}.json", sh2)
    ok, reason = rc.verify_release_logical_integrity(rel2, check_pointer=False)
    assert not ok and "reg_ltv_text_mismatch" in reason

    # 3) 화성시(partial) 동탄구 70% / 동탄 외 40% 역전 문구 → 차단!
    rel3 = _clone("hwaseong_flip")
    idx3 = json.loads((rel3 / "regions_index.json").read_text(encoding="utf-8"))
    hs = next(x for x in idx3["items"] if x["kb_code"] == "4159000000")
    hs["regulation"] = "일부 규제지역 — 화성시 동탄구 LTV 70%, 동탄 외 LTV 40%"
    atomic_write_json(rel3 / "regions_index.json", idx3)
    bk_hs = detail_bucket("4159000000")
    sh3 = json.loads((rel3 / "details" / f"{bk_hs}.json").read_text(encoding="utf-8"))
    sh3["4159000000"]["regulation"] = hs["regulation"]
    atomic_write_json(rel3 / "details" / f"{bk_hs}.json", sh3)
    ok, reason = rc.verify_release_logical_integrity(rel3, check_pointer=False)
    assert not ok and "reg_flag_label_mismatch" in reason

    # 4) 승격 후 활성 snapshot.json의 ltv_regulated=0.70 변조 시 런타임 /re/, /api/re/snapshot.json, /api/re/release.json 모두 503!
    rel4 = _clone("runtime_tamper")
    s4 = json.loads((rel4 / "snapshot.json").read_text(encoding="utf-8"))
    s4["rates"]["policy_rules"]["ltv_regulated"] = 0.70
    atomic_write_json(rel4 / "snapshot.json", s4)
    monkeypatch.setattr(rc, "active_release_dir", lambda: rel4)
    client = app_mod.app.test_client()
    assert client.get("/re/").status_code == 503
    assert client.get("/api/re/snapshot.json").status_code == 503
    assert client.get("/api/re/release.json").status_code == 503


def test_r7_p1_1_fail_closed_on_active_briefing_or_pointer_read_error(tmp_path, monkeypatch):
    """R2-P1-04 A (R7): 활성 briefing.json·current_release.json 읽기 PermissionError 시 미확정 날짜 전면 404/빈 목록(fail-closed)."""
    import re_desk.db as rdb
    import webapp.app as app_mod

    rc = app_mod.RC
    data_tmp = tmp_path / "re_data"
    rel_tmp = data_tmp / "releases"
    lat_tmp = data_tmp / "latest"
    com_tmp = data_tmp / "comics"
    rel_tmp.mkdir(parents=True)
    (com_tmp / "2026-12-21").mkdir(parents=True)
    (com_tmp / "2026-12-21" / "sheet.jpg").write_bytes(b"\xff\xd8\xff\xd9")

    monkeypatch.setattr(rdb, "DATA_DIR", data_tmp)
    monkeypatch.setattr(rdb, "RELEASES_DIR", rel_tmp)
    monkeypatch.setattr(rdb, "LATEST_DIR", lat_tmp)
    monkeypatch.setattr(rdb, "DB_PATH", data_tmp / "re.db")
    monkeypatch.setattr(rdb, "ensure_dirs", lambda: rel_tmp.mkdir(parents=True, exist_ok=True))
    monkeypatch.setattr(rc, "DATA_DIR", data_tmp)
    monkeypatch.setattr(rc, "RELEASES_DIR", rel_tmp)
    monkeypatch.setattr(rc, "LATEST_DIR", lat_tmp)
    monkeypatch.setattr(rc, "COMICS_DIR", com_tmp)
    monkeypatch.setattr(app_mod, "RE_COMICS_DIR", com_tmp)

    def _mk(rid: int, dt: str):
        tag = f"re_run_{rid:04d}_{dt.replace('-', '')}"
        return {
            "run_id": rid, "as_of_date": dt, "release_tag": tag,
            "snapshot": {"meta": {"run_id": rid, "release_tag": tag, "as_of_date": dt}},
            "regions_payload": {"run_id": rid, "release_tag": tag, "items": []},
            "region_details": {},
            "briefing": {"as_of_date": dt, "headline": f"HL_{dt}_{rid}", "stories": [], "comic": {"date": dt, "title": f"CT_{dt}_{rid}"}},
            "validator": lambda _d: (True, "ok"),
        }

    rdb.promote_release(**_mk(1, "2026-12-21"))
    # 미확정 다음 날짜 파일 미리 배치
    d2 = com_tmp / "2026-12-22"
    d2.mkdir(parents=True)
    (d2 / "sheet.jpg").write_bytes(b"\xff\xd8\xff\xd9")
    (d2 / "briefing_2026-12-22.json").write_text(json.dumps(_mk(2, "2026-12-22")["briefing"]), encoding="utf-8")

    client = app_mod.app.test_client()
    orig_read_text = Path.read_text

    # 1) 활성 briefing.json 읽기 PermissionError → fail-closed 404 + 빈 archive!
    def _deny_active_briefing(self, *a, **kw):
        if self.name == "briefing.json":
            raise PermissionError("locked briefing.json")
        return orig_read_text(self, *a, **kw)

    monkeypatch.setattr(Path, "read_text", _deny_active_briefing)
    assert client.get("/api/re/briefing/2026-12-22.json").status_code == 404
    assert client.get("/re/comic/2026-12-22/").status_code == 404
    assert client.get("/re/comics/2026-12-22/sheet.jpg").status_code == 404
    assert rc.list_comic_archive() == []

    # 2) current_release.json 읽기 PermissionError → LATEST_DIR 폴백 금지, fail-closed 404 + 빈 archive!
    def _deny_ptr(self, *a, **kw):
        if self.name == "current_release.json":
            raise PermissionError("locked current_release.json")
        return orig_read_text(self, *a, **kw)

    monkeypatch.setattr(Path, "read_text", _deny_ptr)
    assert client.get("/api/re/briefing/2026-12-22.json").status_code == 404
    assert client.get("/re/comic/2026-12-22/").status_code == 404
    assert client.get("/re/comics/2026-12-22/sheet.jpg").status_code == 404
    assert rc.list_comic_archive() == []


def test_r7_p1_3_freeze_real_pre_snap_sheet_tamper_aborts(tmp_path, monkeypatch):
    """R2-P1-03 (R7): 정적 빌드 최초 시트 스냅샷 직전 동일 mtime 시트 교체 시 확정 해시 대조로 실제 build_dist() SystemExit 차단."""
    import os
    import sys
    sys.path.insert(0, str(ROOT / "webapp"))
    import freeze as freeze_mod

    # 실제 RE_COMICS_DIR를 tmp로 복제한 뒤 sheet.jpg 바이트만 교체(mtime 동일 유지!)
    com_copy = tmp_path / "re_comics"
    shutil.copytree(freeze_mod.RE_COMICS_DIR, com_copy)
    man = json.loads((RC.active_release_dir() / "release.json").read_text(encoding="utf-8"))
    cc = man.get("comic_checksums") or {}
    dt = sorted(cc.keys())[-1] if cc else man["as_of_date"]
    sheet_fname = (cc.get(dt) or {}).get("file") or "sheet.jpg"
    sheet_p = com_copy / dt / sheet_fname
    orig_st = sheet_p.stat()
    sheet_p.write_bytes(b"\xff\xd8\xff\xd9TAMPERED_SHEET_BYTES")
    os.utime(sheet_p, (orig_st.st_atime, orig_st.st_mtime))

    dist_tmp = tmp_path / "dist_out"
    stage_tmp = tmp_path / "dist_stage"
    monkeypatch.setattr(freeze_mod, "RE_COMICS_DIR", com_copy)
    monkeypatch.setattr(freeze_mod, "DIST", dist_tmp)
    monkeypatch.setattr(freeze_mod, "STAGING", stage_tmp)
    monkeypatch.setattr(freeze_mod.RC, "COMICS_DIR", com_copy)
    monkeypatch.setattr(freeze_mod.A, "RE_COMICS_DIR", com_copy)

    try:
        freeze_mod.build_dist()
        assert False, "tampered sheet.jpg must abort build_dist with SystemExit"
    except SystemExit as exc:
        assert "해시" in str(exc)
    assert not dist_tmp.exists()
    assert not stage_tmp.exists()


def test_r7_p1_4_node_concurrent_same_bucket_delayed_response_and_cache_bust():
    """R2-P1-05 (R7): 동일 버킷 동시 요청(노원구·마포구) 지연 응답 재오염 차단 + 오류 후 HTTP cache:'no-store' 강제 복구."""
    if not _find_node_argv():
        pytest.skip("node not installed")

    js_probe = r"""
    const fs = require("fs");
    const path = require("path");
    const ROOT = process.cwd();
    const mapSrc = fs.readFileSync(path.join(ROOT, "webapp/static/js/re_map.js"), "utf8");
    const mParseRid = mapSrc.match(/function parseStrictRunId\([\s\S]*?\n  \}/)[0];
    const mLoadIdx = mapSrc.match(/async function loadRegionsIndex\([\s\S]*?\n  \}/)[0];
    const mLoadDet = mapSrc.match(/async function loadRegionDetail\([\s\S]*?\n  \}/)[0];
    const state = {
      releaseTag: "re_run_0010_20261221", runId: 10,
      shardCache: {}, detailCache: {},
      regionsList: [
        { kb_code: "1135000000", detail_bucket: "01" },
        { kb_code: "1144000000", detail_bucket: "01" },
      ],
      regionsByCode: {
        "1135000000": { kb_code: "1135000000", detail_bucket: "01" },
        "1144000000": { kb_code: "1144000000", detail_bucket: "01" },
      },
      regionsReady: true, regionsError: false,
    };
    const fakeDoc = { body: { getAttribute: (k) => (k === "data-static-build" ? "1" : "") } };
    const fakeWin = { dispatchEvent: () => {}, CustomEvent: function(){} };

    const poisonedShard = {
      "1135000000": { kb_code: "4146100000", detail_bucket: "01", release_tag: "re_run_0010_20261221", run_id: 10, name: "용인시 처인구" },
      "1144000000": { kb_code: "1144000000", detail_bucket: "01", release_tag: "re_run_0010_20261221", run_id: 10, name: "마포구" },
    };
    const cleanShard = {
      "1135000000": { kb_code: "1135000000", detail_bucket: "01", release_tag: "re_run_0010_20261221", run_id: 10, name: "노원구" },
      "1144000000": { kb_code: "1144000000", detail_bucket: "01", release_tag: "re_run_0010_20261221", run_id: 10, name: "마포구" },
    };

    let releaseMapo;
    const mapoGate = new Promise((r) => { releaseMapo = r; });
    const calls = [];
    let callIdx = 0;
    const fakeFetch = async (url, opts) => {
      callIdx++;
      calls.push({ url, cache: (opts && opts.cache) || "default" });
      if (callIdx === 1) {
        // 노원구 요청: 즉시 오염된 샤드 반환
        return { ok: true, json: async () => JSON.parse(JSON.stringify(poisonedShard)) };
      }
      if (callIdx === 2) {
        // 마포구 동시 요청: 노원구 실패 이후에 오염된 지연 샤드 반환!
        await mapoGate;
        return { ok: true, json: async () => JSON.parse(JSON.stringify(poisonedShard)) };
      }
      // 정상화 후 첫 재시도: 정상 샤드 반환
      return { ok: true, json: async () => JSON.parse(JSON.stringify(cleanShard)) };
    };

    const { loadRegionDetail } = new Function(
      "state", "fetch", "document", "window", "md5Bucket16", "rebuildRegulationLayer", "repaintChoropleth",
      mParseRid + "\n" + mLoadIdx + "\n" + mLoadDet + "\nreturn { loadRegionDetail };"
    )(state, fakeFetch, fakeDoc, fakeWin, () => "01", () => {}, () => {});

    (async () => {
      const pNowon = loadRegionDetail("1135000000", null, false);
      const pMapo = loadRegionDetail("1144000000", null, false);
      let err1 = "";
      try { await pNowon; } catch (e) { err1 = e.message; }
      // 서버 정상화 시점에 마포구 지연 응답 해제 → 오염 샤드의 지연 마포구도 반드시 거절(CORRUPT_SHARD_PAYLOAD)되어 detailCache 오염 0건!
      releaseMapo();
      let mapoErr = "";
      try { await pMapo; } catch (e) { mapoErr = e.message; }
      const shardCachedAfterDelayedMapo = Object.prototype.hasOwnProperty.call(state.shardCache, "01");
      const detailCachedAfterDelayedMapo = Object.prototype.hasOwnProperty.call(state.detailCache, "1144000000");
      // 노원구 첫 재시도: cache:'no-store' + _r= 로 즉시 복구!
      const nowonRec = await loadRegionDetail("1135000000", null, false);
      const mapoRec = await loadRegionDetail("1144000000", null, false);
      console.log(JSON.stringify({
        err1,
        mapoErr,
        shardCachedAfterDelayedMapo,
        detailCachedAfterDelayedMapo,
        nowonKb: nowonRec && nowonRec.kb_code,
        mapoKb: mapoRec && mapoRec.kb_code,
        retryUrl: calls[2] && calls[2].url,
        retryCache: calls[2] && calls[2].cache,
        totalCalls: calls.length,
      }));
    })();
    """
    proc = _run_node_stdin(js_probe)
    res = json.loads(proc.stdout)
    assert res["err1"] == "REGION_CODE_MISMATCH"
    assert res["mapoErr"] == "CORRUPT_SHARD_PAYLOAD"
    assert res["shardCachedAfterDelayedMapo"] is False
    assert res["detailCachedAfterDelayedMapo"] is False
    assert res["nowonKb"] == "1135000000"
    assert res["mapoKb"] == "1144000000"
    assert res["retryCache"] == "no-store" and "_r=" in res["retryUrl"]
    assert res["totalCalls"] == 3


def test_r7_p1_5_ranking_missing_required_fields_16_of_16_blocked(tmp_path):
    """R7-P1-01 (R7): 순위표 16개 행에서 필수 필드(sale_eok·name·reg_status·regulation) 누락 시 64/64 전건 차단."""
    import copy
    from re_desk.db import atomic_write_json
    from webapp.re_content import active_release_dir, verify_release_logical_integrity

    src_dir = active_release_dir()
    base_rel = tmp_path / "rank_req"
    shutil.copytree(src_dir, base_rel)
    orig_snap = json.loads((base_rel / "snapshot.json").read_text(encoding="utf-8"))

    blocked = 0
    total = 0
    for list_key in ("top_gainers_seoul", "top_gainers_gg"):
        for idx in range(len(orig_snap[list_key])):
            for req_field in ("sale_eok", "name", "reg_status", "regulation"):
                total += 1
                mut = copy.deepcopy(orig_snap)
                del mut[list_key][idx][req_field]
                atomic_write_json(base_rel / "snapshot.json", mut)
                ok, reason = verify_release_logical_integrity(base_rel, check_pointer=False)
                if not ok and req_field in reason:
                    blocked += 1
    assert total == 64 and blocked == 64


def test_r8_p0_1_active_region_apis_503_and_freeze_blocks_post_verify_tamper(tmp_path, monkeypatch):
    """R8-P0-01: 활성 색인·상세 변조 시 /api/re/regions·details·region 모두 503 차단 + freeze 검증 후 변조 배포/해시발급 차단."""
    from re_desk.db import atomic_write_json, detail_bucket
    import webapp.app as app_mod
    import freeze as freeze_mod

    rc = app_mod.RC
    src_dir = rc.active_release_dir()
    kb = "1135000000"  # 노원구 (규제지역)
    bk = detail_bucket(kb)
    client = app_mod.app.test_client()

    for rehash in (False, True):
        rel = tmp_path / f"tamper_reg_{int(rehash)}"
        shutil.copytree(src_dir, rel)
        idx_p = rel / "regions_index.json"
        idx_obj = json.loads(idx_p.read_text(encoding="utf-8"))
        for it in idx_obj["items"]:
            if it["kb_code"] == kb:
                it["reg_status"] = "non_regulated"
                it["speculative_zone"] = False
                it["adjusted_zone"] = False
                it["regulation"] = "비규제지역 (수도권 스트레스 DSR 3.0%p · 무주택 LTV 70%)"
        atomic_write_json(idx_p, idx_obj)
        sh_p = rel / "details" / f"{bk}.json"
        sh_obj = json.loads(sh_p.read_text(encoding="utf-8"))
        sh_obj[kb]["reg_status"] = "non_regulated"
        sh_obj[kb]["speculative_zone"] = False
        sh_obj[kb]["adjusted_zone"] = False
        sh_obj[kb]["regulation"] = "비규제지역 (수도권 스트레스 DSR 3.0%p · 무주택 LTV 70%)"
        atomic_write_json(sh_p, sh_obj)
        if rehash:
            _rehash_manifest(rel)

        monkeypatch.setattr(rc, "active_release_dir", lambda _r=rel: _r)
        assert client.get("/api/re/regions.json").status_code == 503
        assert client.get(f"/api/re/details/{bk}.json").status_code == 503
        assert client.get(f"/api/re/region/{kb}").status_code == 503
        assert client.get("/api/re/snapshot.json").status_code == 503
        assert client.get("/api/re/briefing.json").status_code == 503
        r_rel = client.get("/api/re/release.json")
        assert r_rel.status_code == 503 and r_rel.get_json() == {}
        assert client.get("/re/").status_code == 503
        assert client.get("/re/screener").status_code == 503

    # freeze.py: load_verified_release_bundle 통과 직후 디스크의 regions_index.json을 변조해도 SystemExit 차단!
    data_tmp = tmp_path / "freeze_tamper_data"
    rel_tmp = data_tmp / "releases" / "run_0011"
    lat_tmp = data_tmp / "latest"
    shutil.copytree(src_dir, rel_tmp)
    shutil.copytree(src_dir, lat_tmp)
    man_orig = json.loads((rel_tmp / "release.json").read_text(encoding="utf-8"))
    (data_tmp / "current_release.json").write_text(
        json.dumps({
            "run_id": man_orig["run_id"],
            "as_of_date": man_orig["as_of_date"],
            "release_tag": man_orig["release_tag"],
            "release_dir": "releases/run_0011",
        }),
        encoding="utf-8",
    )
    orig_loader = freeze_mod.RC.load_verified_release_bundle
    tampered = {"done": False}

    def _loader_then_tamper(rel_dir=None, **kw):
        bun, err = orig_loader(rel_dir=rel_dir, **kw)
        if bun is not None and not tampered["done"]:
            tampered["done"] = True
            p = rel_tmp / "regions_index.json"
            obj = json.loads(p.read_text(encoding="utf-8"))
            for it in obj["items"]:
                if it["kb_code"] == kb:
                    it["reg_status"] = "non_regulated"
            atomic_write_json(p, obj)
        return bun, err

    dist_tmp = tmp_path / "dist_t"
    stage_tmp = tmp_path / "stage_t"
    monkeypatch.setattr(freeze_mod.RC, "DATA_DIR", data_tmp)
    monkeypatch.setattr(freeze_mod.RC, "RELEASES_DIR", data_tmp / "releases")
    monkeypatch.setattr(freeze_mod.RC, "LATEST_DIR", lat_tmp)
    monkeypatch.setattr(freeze_mod.RC, "active_release_dir", lambda: rel_tmp)
    monkeypatch.setattr(freeze_mod.RC, "load_verified_release_bundle", _loader_then_tamper)
    monkeypatch.setattr(freeze_mod, "DIST", dist_tmp)
    monkeypatch.setattr(freeze_mod, "STAGING", stage_tmp)
    with pytest.raises(SystemExit, match="변조"):
        freeze_mod.build_dist()
    assert not dist_tmp.exists()


def test_r8_p1_1_toheoje_independent_48_cases_blocked(tmp_path):
    """R8-P1-01: 토허제 특례 문구 6개 지역 간 상호교환(15건) + 일반 규제지역 33곳 오적용(33건) = 48/48 전건 차단."""
    import copy
    from re_desk.db import atomic_write_json, detail_bucket

    src_dir = RC.active_release_dir()
    base = tmp_path / "toheo48"
    shutil.copytree(src_dir, base)
    orig_idx = json.loads((base / "regions_index.json").read_text(encoding="utf-8"))
    orig_shards = {
        f"{i:02d}": json.loads((base / "details" / f"{i:02d}.json").read_text(encoding="utf-8"))
        for i in range(16)
    }

    toheo_codes = sorted(re_cfg.OFFICIAL_TOHEOJE_2026_12_NOTES.keys())
    other_reg_codes = sorted(re_cfg.OFFICIAL_REGULATED_2026_12_CODES - set(toheo_codes))
    assert len(toheo_codes) == 6 and len(other_reg_codes) == 33

    blocked = 0
    total = 0

    def _apply_and_check(mutations: dict[str, str]) -> bool:
        idx_mut = copy.deepcopy(orig_idx)
        touched_bkts: set[str] = set()
        for it in idx_mut["items"]:
            kb = it["kb_code"]
            if kb in mutations:
                note = mutations[kb]
                it["toheoje_note"] = note
                it["regulation"] = f"투기과열·조정대상지역 ({note})"
                touched_bkts.add(detail_bucket(kb))
        atomic_write_json(base / "regions_index.json", idx_mut)
        for bk in touched_bkts:
            sh_mut = copy.deepcopy(orig_shards[bk])
            for kb, note in mutations.items():
                if detail_bucket(kb) == bk:
                    sh_mut[kb]["toheoje_note"] = note
                    sh_mut[kb]["regulation"] = f"투기과열·조정대상지역 ({note})"
            atomic_write_json(base / "details" / f"{bk}.json", sh_mut)
        ok, reason = RC.verify_release_logical_integrity(base, check_pointer=False)
        # 원복
        for bk in touched_bkts:
            atomic_write_json(base / "details" / f"{bk}.json", orig_shards[bk])
        return (not ok) and ("toheoje_policy_mismatch" in reason)

    # 1) 6개 토허제 지역 간 상호 교환 (6C2 = 15건)
    for i in range(len(toheo_codes)):
        for j in range(i + 1, len(toheo_codes)):
            a, b = toheo_codes[i], toheo_codes[j]
            total += 1
            if _apply_and_check({
                a: re_cfg.OFFICIAL_TOHEOJE_2026_12_NOTES[b],
                b: re_cfg.OFFICIAL_TOHEOJE_2026_12_NOTES[a],
            }):
                blocked += 1

    # 2) 일반 규제지역 33곳에 여의도동 특례 문구 오적용 (33건)
    yeouido_note = re_cfg.OFFICIAL_TOHEOJE_2026_12_NOTES["1156000000"]
    for kb in other_reg_codes:
        total += 1
        if _apply_and_check({kb: yeouido_note}):
            blocked += 1

    assert total == 48 and blocked == 48


def test_r8_p1_2_briefing_date_mismatch_and_pointer_stat_error_fail_closed(tmp_path, monkeypatch):
    """R8-P1-02: 활성 briefing.json as_of_date만 미래(22일) 변조 시 & 포인터 stat PermissionError 시 3경로 모두 404·빈 아카이브(500 0건)."""
    import re_desk.db as rdb
    import webapp.app as app_mod

    rc = app_mod.RC
    data_tmp = tmp_path / "re_r8_p1_2"
    rel_tmp = data_tmp / "releases"
    lat_tmp = data_tmp / "latest"
    com_tmp = data_tmp / "comics"
    rel_tmp.mkdir(parents=True)
    (com_tmp / "2026-12-21").mkdir(parents=True)
    (com_tmp / "2026-12-21" / "sheet.jpg").write_bytes(b"\xff\xd8\xff\xd9")

    monkeypatch.setattr(rdb, "DATA_DIR", data_tmp)
    monkeypatch.setattr(rdb, "RELEASES_DIR", rel_tmp)
    monkeypatch.setattr(rdb, "LATEST_DIR", lat_tmp)
    monkeypatch.setattr(rdb, "DB_PATH", data_tmp / "re.db")
    monkeypatch.setattr(rdb, "ensure_dirs", lambda: rel_tmp.mkdir(parents=True, exist_ok=True))
    monkeypatch.setattr(rc, "DATA_DIR", data_tmp)
    monkeypatch.setattr(rc, "RELEASES_DIR", rel_tmp)
    monkeypatch.setattr(rc, "LATEST_DIR", lat_tmp)
    monkeypatch.setattr(rc, "COMICS_DIR", com_tmp)
    monkeypatch.setattr(app_mod, "RE_COMICS_DIR", com_tmp)

    rdb.promote_release(
        run_id=1,
        as_of_date="2026-12-21",
        release_tag="re_run_0001_20261221",
        snapshot={"meta": {"run_id": 1, "release_tag": "re_run_0001_20261221", "as_of_date": "2026-12-21"}},
        regions_payload={"run_id": 1, "release_tag": "re_run_0001_20261221", "items": []},
        region_details={},
        briefing={"as_of_date": "2026-12-21", "headline": "DAY21", "stories": [], "comic": {"date": "2026-12-21"}},
        validator=lambda _d: (True, "ok"),
    )
    # 22일 파일 배치
    d22 = com_tmp / "2026-12-22"
    d22.mkdir(parents=True)
    (d22 / "sheet.jpg").write_bytes(b"\xff\xd8\xff\xd9DAY22")
    (d22 / "briefing_2026-12-22.json").write_text(
        json.dumps({"as_of_date": "2026-12-22", "headline": "DAY22_SENTINEL", "stories": [], "comic": {"date": "2026-12-22"}}),
        encoding="utf-8",
    )

    client = app_mod.app.test_client()
    # 1) 포인터·매니페스트는 21일 유지, 활성 briefing.json as_of_date만 22일로 변조 → 3경로 모두 404 + 빈 아카이브!
    act_b = rel_tmp / "run_0001" / "briefing.json"
    orig_b_bytes = act_b.read_bytes()
    act_b.write_text(json.dumps({"as_of_date": "2026-12-22", "headline": "TAMPERED", "stories": []}), encoding="utf-8")
    assert client.get("/api/re/briefing/2026-12-22.json").status_code == 404
    assert client.get("/re/comic/2026-12-22/").status_code == 404
    assert client.get("/re/comics/2026-12-22/sheet.jpg").status_code == 404
    assert rc.list_comic_archive() == []
    act_b.write_bytes(orig_b_bytes)

    # 2) current_release.json stat()에 PermissionError 주입 → 500이 아니라 3경로 모두 404 + 빈 아카이브!
    orig_stat = Path.stat

    def _deny_ptr_stat(self, *a, **kw):
        if self.name == "current_release.json":
            raise PermissionError("stat blocked")
        return orig_stat(self, *a, **kw)

    monkeypatch.setattr(Path, "stat", _deny_ptr_stat)
    assert client.get("/api/re/briefing/2026-12-22.json").status_code == 404
    assert client.get("/re/comic/2026-12-22/").status_code == 404
    assert client.get("/re/comics/2026-12-22/sheet.jpg").status_code == 404
    assert rc.list_comic_archive() == []


def test_r8_p1_3_shared_publish_lock_blocks_concurrent_promote_during_dist_swap(tmp_path, monkeypatch):
    """R8-P1-03: 기존 DIST 백업 직후·STAGING rename 직전 별도 스레드 promote_release() 경합 시 잠금 차단(데드락·세대 불일치 0건)."""
    import threading
    import re_desk.db as rdb
    import freeze as freeze_mod

    src_dir = RC.active_release_dir()
    data_tmp = tmp_path / "re_lock"
    rel_root = data_tmp / "releases"
    lat_dir = data_tmp / "latest"
    com_dir = data_tmp / "comics"
    man0 = json.loads((src_dir / "release.json").read_text(encoding="utf-8"))
    rid0 = man0["run_id"]
    shutil.copytree(src_dir, rel_root / f"run_{rid0:04d}")
    shutil.copytree(src_dir, lat_dir)
    shutil.copytree(freeze_mod.RE_COMICS_DIR, com_dir)
    (data_tmp / "current_release.json").write_text(
        json.dumps({
            "run_id": rid0,
            "as_of_date": man0["as_of_date"],
            "release_tag": man0["release_tag"],
            "release_dir": f"releases/run_{rid0:04d}",
        }),
        encoding="utf-8",
    )

    monkeypatch.setattr(rdb, "DATA_DIR", data_tmp)
    monkeypatch.setattr(rdb, "RELEASES_DIR", rel_root)
    monkeypatch.setattr(rdb, "LATEST_DIR", lat_dir)
    monkeypatch.setattr(rdb, "DB_PATH", data_tmp / "re.db")
    monkeypatch.setattr(rdb, "ensure_dirs", lambda: rel_root.mkdir(parents=True, exist_ok=True))
    monkeypatch.setattr(freeze_mod.RC, "DATA_DIR", data_tmp)
    monkeypatch.setattr(freeze_mod.RC, "RELEASES_DIR", rel_root)
    monkeypatch.setattr(freeze_mod.RC, "LATEST_DIR", lat_dir)
    monkeypatch.setattr(freeze_mod.RC, "COMICS_DIR", com_dir)
    monkeypatch.setattr(freeze_mod, "RE_COMICS_DIR", com_dir)
    monkeypatch.setattr(freeze_mod.A, "RE_COMICS_DIR", com_dir)

    dist_tmp = tmp_path / "dist_lock"
    dist_tmp.mkdir()
    (dist_tmp / "old.txt").write_text("old", encoding="utf-8")
    stage_tmp = tmp_path / "stage_lock"
    monkeypatch.setattr(freeze_mod, "DIST", dist_tmp)
    monkeypatch.setattr(freeze_mod, "STAGING", stage_tmp)

    thread_errors: list[str] = []
    orig_rename = Path.rename
    hooked = {"count": 0}

    def _try_concurrent_promote():
        try:
            rdb.promote_release(
                run_id=rid0 + 1,
                as_of_date=man0["as_of_date"],
                release_tag=f"re_run_{rid0 + 1:04d}_{man0['as_of_date'].replace('-', '')}",
                snapshot={"meta": {"run_id": rid0 + 1}},
                regions_payload={"run_id": rid0 + 1, "items": []},
                region_details={},
                briefing={"as_of_date": man0["as_of_date"]},
                validator=lambda _d: (True, "ok"),
            )
            thread_errors.append("UNEXPECTED_PROMOTE_SUCCESS")
        except BlockingIOError:
            thread_errors.append("BLOCKED_OK")
        except Exception as exc:
            thread_errors.append(f"OTHER:{type(exc).__name__}:{exc}")

    def _rename_with_race(self, target):
        res = orig_rename(self, target)
        # 기존 DIST 백업 직후 & STAGING→DIST 교체 직전 각각 별도 스레드 승격 시도!
        if self == dist_tmp or self == stage_tmp:
            hooked["count"] += 1
            t = threading.Thread(target=_try_concurrent_promote)
            t.start()
            t.join(timeout=5.0)
            assert not t.is_alive(), "Deadlock detected in concurrent promote!"
        return res

    monkeypatch.setattr(Path, "rename", _rename_with_race)
    freeze_mod.build_dist()
    assert hooked["count"] >= 2
    assert thread_errors == ["BLOCKED_OK"] * hooked["count"]
    # DIST·포인터·latest 모두 동일 세대(rid0) 유지!
    assert json.loads((dist_tmp / "api" / "re" / "release.json").read_text(encoding="utf-8"))["run_id"] == rid0
    assert json.loads((data_tmp / "current_release.json").read_text(encoding="utf-8"))["run_id"] == rid0
    assert json.loads((lat_dir / "release.json").read_text(encoding="utf-8"))["run_id"] == rid0


def test_r8_p1_4_git_manifest_comic_checksums_blocks_clean_ci_tamper_and_missing(tmp_path, monkeypatch):
    """R8-P1-04: ready_for_codex·동기화 파일이 없는 클린 CI에서도 Git 추적 release.json[comic_checksums]로 시트 변조·누락 차단."""
    import freeze as freeze_mod

    src_dir = RC.active_release_dir()
    man = json.loads((src_dir / "release.json").read_text(encoding="utf-8"))
    cc = man.get("comic_checksums")
    assert isinstance(cc, dict) and len(cc) >= 1
    dt = sorted(cc.keys())[-1]
    dt_file = (cc.get(dt) or {}).get("file") or "sheet.jpg"

    # 클린 CI 복제: ready_for_codex.json과 *_6cut_comic.jpg 전부 제거 (확정된 모든 날짜의 시트 파일만 복제)!
    def _mk_clean_comics(tag: str) -> Path:
        c = tmp_path / f"clean_ci_{tag}"
        for d_key in sorted(cc.keys()):
            fn = (cc.get(d_key) or {}).get("file") or "sheet.jpg"
            (c / d_key).mkdir(parents=True)
            shutil.copy2(freeze_mod.RE_COMICS_DIR / d_key / fn, c / d_key / fn)
        return c

    # 1) 동일 mtime·크기 1바이트 변조 (ready/동기화 만화 부재) → SystemExit 차단!
    c_tamper = _mk_clean_comics("tamper")
    sp = c_tamper / dt / dt_file
    raw = bytearray(sp.read_bytes())
    orig_st = sp.stat()
    raw[-1] ^= 0xFF
    sp.write_bytes(bytes(raw))
    os.utime(sp, (orig_st.st_atime, orig_st.st_mtime))
    monkeypatch.setattr(freeze_mod, "RE_COMICS_DIR", c_tamper)
    monkeypatch.setattr(freeze_mod.RC, "COMICS_DIR", c_tamper)
    monkeypatch.setattr(freeze_mod.A, "RE_COMICS_DIR", c_tamper)
    monkeypatch.setattr(freeze_mod, "DIST", tmp_path / "d1")
    monkeypatch.setattr(freeze_mod, "STAGING", tmp_path / "s1")
    with pytest.raises(SystemExit, match="해시"):
        freeze_mod.build_dist()

    # 2) 최초 스냅샷 직전 시트 누락 → SystemExit 차단!
    c_miss = _mk_clean_comics("missing")
    (c_miss / dt / dt_file).unlink()
    monkeypatch.setattr(freeze_mod, "RE_COMICS_DIR", c_miss)
    monkeypatch.setattr(freeze_mod.RC, "COMICS_DIR", c_miss)
    monkeypatch.setattr(freeze_mod.A, "RE_COMICS_DIR", c_miss)
    monkeypatch.setattr(freeze_mod, "DIST", tmp_path / "d2")
    monkeypatch.setattr(freeze_mod, "STAGING", tmp_path / "s2")
    with pytest.raises(SystemExit, match="누락"):
        freeze_mod.build_dist()


def test_r8_p1_5_node_detail_cache_epoch_and_http_json_error_first_retry():
    """R8-P1-05: 지연 마포구(18.6억) 복구 전·후 양쪽 도착순서에서 detailCache 오염 0건 + HTTP 404/503/JSON 구문오류 첫 재시도 즉시 복구."""
    if not _find_node_argv():
        pytest.skip("node not installed")

    js_probe = r"""
    const fs = require("fs");
    const path = require("path");
    const mapSrc = fs.readFileSync(path.join(process.cwd(), "webapp/static/js/re_map.js"), "utf8");
    const mParseRid = mapSrc.match(/function parseStrictRunId\([\s\S]*?\n  \}/)[0];
    const mLoadIdx = mapSrc.match(/async function loadRegionsIndex\([\s\S]*?\n  \}/)[0];
    const mLoadDet = mapSrc.match(/async function loadRegionDetail\([\s\S]*?\n  \}/)[0];

    const mkState = () => ({
      releaseTag: "re_run_0012_20261221", runId: 12,
      shardCache: {}, detailCache: {},
      regionsList: [
        { kb_code: "1135000000", detail_bucket: "01" },
        { kb_code: "1144000000", detail_bucket: "01" },
      ],
      regionsByCode: {
        "1135000000": { kb_code: "1135000000", detail_bucket: "01" },
        "1144000000": { kb_code: "1144000000", detail_bucket: "01" },
      },
      regionsReady: true, regionsError: false,
    });
    const fakeDoc = { body: { getAttribute: (k) => (k === "data-static-build" ? "1" : "") } };
    const fakeWin = { dispatchEvent: () => {}, CustomEvent: function(){} };
    const mkFn = (st, f) => new Function(
      "state", "fetch", "document", "window", "md5Bucket16", "rebuildRegulationLayer", "repaintChoropleth",
      mParseRid + "\n" + mLoadIdx + "\n" + mLoadDet + "\nreturn { loadRegionDetail };"
    )(st, f, fakeDoc, fakeWin, () => "01", () => {}, () => {});

    const poisoned186 = {
      "1135000000": { kb_code: "4146100000", detail_bucket: "01", release_tag: "re_run_0012_20261221", run_id: 12, name: "용인시 처인구" },
      "1144000000": { kb_code: "1144000000", detail_bucket: "01", release_tag: "re_run_0012_20261221", run_id: 12, name: "마포구", sale_eok: 18.6 },
    };
    const clean176 = {
      "1135000000": { kb_code: "1135000000", detail_bucket: "01", release_tag: "re_run_0012_20261221", run_id: 12, name: "노원구", sale_eok: 9.27 },
      "1144000000": { kb_code: "1144000000", detail_bucket: "01", release_tag: "re_run_0012_20261221", run_id: 12, name: "마포구", sale_eok: 17.6 },
    };

    (async () => {
      // Case 1: 지연 마포구(18.6억)가 정상 복구 '전'에 도착 → 오염 차단, 복구 후 17.6억!
      const st1 = mkState();
      let rel1, c1 = 0;
      const g1 = new Promise((r) => { rel1 = r; });
      const { loadRegionDetail: l1 } = mkFn(st1, async () => {
        c1++;
        if (c1 === 1) return { ok: true, json: async () => JSON.parse(JSON.stringify(poisoned186)) };
        if (c1 === 2) { await g1; return { ok: true, json: async () => JSON.parse(JSON.stringify(poisoned186)) }; }
        return { ok: true, json: async () => JSON.parse(JSON.stringify(clean176)) };
      });
      const pN1 = l1("1135000000", null, false);
      const pM1 = l1("1144000000", null, false);
      try { await pN1; } catch (_) {}
      rel1();
      try { await pM1; } catch (_) {}
      await l1("1135000000", null, false);
      const mapoBeforeRec = await l1("1144000000", null, false);

      // Case 2: 지연 마포구(18.6억)가 정상 복구 '후'에 도착 → detailCache 17.6억 보존!
      const st2 = mkState();
      let rel2, c2 = 0;
      const g2 = new Promise((r) => { rel2 = r; });
      const { loadRegionDetail: l2 } = mkFn(st2, async () => {
        c2++;
        if (c2 === 1) return { ok: true, json: async () => JSON.parse(JSON.stringify(poisoned186)) };
        if (c2 === 2) { await g2; return { ok: true, json: async () => JSON.parse(JSON.stringify(poisoned186)) }; }
        return { ok: true, json: async () => JSON.parse(JSON.stringify(clean176)) };
      });
      const pN2 = l2("1135000000", null, false);
      const pM2 = l2("1144000000", null, false);
      try { await pN2; } catch (_) {}
      await l2("1135000000", null, false); // 정상 복구 완료!
      rel2();
      let mapoDelayedAfter = null;
      try { mapoDelayedAfter = await pM2; } catch (_) {}
      const mapoAfterRec = await l2("1144000000", null, false);

      // Case 3: 캐시 가능한 HTTP 404, 503, JSON 구문 오류 → 첫 재시도에 cache:'no-store' + _r= 강제되어 즉시 복구!
      const errResults = {};
      for (const mode of ["http404", "http503", "badJson"]) {
        const stE = mkState();
        const httpCache = new Map();
        const log = [];
        let originFixed = false;
        const { loadRegionDetail: lE } = mkFn(stE, async (url, opts) => {
          const cacheMode = (opts && opts.cache) || "default";
          log.push({ url, cache: cacheMode });
          if (cacheMode !== "no-store" && httpCache.has(url)) return httpCache.get(url);
          let resp;
          if (!originFixed) {
            if (mode === "http404") resp = { ok: false, status: 404, json: async () => ({}) };
            else if (mode === "http503") resp = { ok: false, status: 503, json: async () => ({}) };
            else resp = { ok: true, status: 200, json: async () => { throw new SyntaxError("Unexpected end of JSON"); } };
            httpCache.set(url, resp);
          } else {
            resp = { ok: true, status: 200, json: async () => JSON.parse(JSON.stringify(clean176)) };
          }
          return resp;
        });
        let firstErr = "";
        try { await lE("1135000000", null, false); } catch (e) { firstErr = e.message; }
        originFixed = true;
        const rec = await lE("1135000000", null, false);
        errResults[mode] = {
          firstErr,
          recoveredPrice: rec && rec.sale_eok,
          retryCache: log[1] && log[1].cache,
          retryHasBust: Boolean(log[1] && log[1].url.includes("_r=")),
        };
      }

      console.log(JSON.stringify({
        case1Price: mapoBeforeRec && mapoBeforeRec.sale_eok,
        case1Cache: st1.detailCache["1144000000"] && st1.detailCache["1144000000"].sale_eok,
        case2DelayedPrice: mapoDelayedAfter && mapoDelayedAfter.sale_eok,
        case2Price: mapoAfterRec && mapoAfterRec.sale_eok,
        case2Cache: st2.detailCache["1144000000"] && st2.detailCache["1144000000"].sale_eok,
        errResults,
      }));
    })();
    """
    proc = _run_node_stdin(js_probe)
    res = json.loads(proc.stdout)
    assert res["case1Price"] == 17.6 and res["case1Cache"] == 17.6
    assert res["case2DelayedPrice"] == 17.6 and res["case2Price"] == 17.6 and res["case2Cache"] == 17.6
    for mode in ("http404", "http503", "badJson"):
        r = res["errResults"][mode]
        assert r["firstErr"] != ""
        assert r["recoveredPrice"] == 9.27
        assert r["retryCache"] == "no-store" and r["retryHasBust"] is True


def test_r8_p1_6_ranking_bool_vs_int_48_cases_blocked(tmp_path):
    """R8-P1-06: 순위표 speculative_zone(16)·adjusted_zone(16)·dd_2y_pct(16)의 bool↔int/float 혼동 48/48 전건 차단."""
    import copy
    from re_desk.db import atomic_write_json, detail_bucket

    src_dir = RC.active_release_dir()
    base = tmp_path / "rank_types48"
    shutil.copytree(src_dir, base)
    orig_snap = json.loads((base / "snapshot.json").read_text(encoding="utf-8"))
    orig_idx = json.loads((base / "regions_index.json").read_text(encoding="utf-8"))

    # dd_2y_pct=0.0 케이스를 Python False==0.0 함정이 실제로 발동하도록 16개 대상 지역에 0.0 설정(top_pullback 정렬 영향 없는 상태에서 테스트!)
    blocked = 0
    total = 0
    for list_key in ("top_gainers_seoul", "top_gainers_gg"):
        for idx in range(len(orig_snap[list_key])):
            # 1) speculative_zone: True -> 1
            total += 1
            mut = copy.deepcopy(orig_snap)
            mut[list_key][idx]["speculative_zone"] = int(mut[list_key][idx]["speculative_zone"])
            atomic_write_json(base / "snapshot.json", mut)
            ok, _ = RC.verify_release_logical_integrity(base, check_pointer=False)
            if not ok:
                blocked += 1

            # 2) adjusted_zone: True -> 1
            total += 1
            mut = copy.deepcopy(orig_snap)
            mut[list_key][idx]["adjusted_zone"] = int(mut[list_key][idx]["adjusted_zone"])
            atomic_write_json(base / "snapshot.json", mut)
            ok, _ = RC.verify_release_logical_integrity(base, check_pointer=False)
            if not ok:
                blocked += 1

            # 3) dd_2y_pct: 0.0 -> False (색인·샤드의 기준값이 0.0일 때에도 False는 반드시 차단!)
            total += 1
            kb = orig_snap[list_key][idx]["kb_code"]
            bk = detail_bucket(kb)
            idx_m = copy.deepcopy(orig_idx)
            for it in idx_m["items"]:
                if it["kb_code"] == kb:
                    it["dd_2y_pct"] = 0.0
            atomic_write_json(base / "regions_index.json", idx_m)
            sh_p = base / "details" / f"{bk}.json"
            sh_orig = json.loads(sh_p.read_text(encoding="utf-8"))
            sh_m = copy.deepcopy(sh_orig)
            sh_m[kb]["dd_2y_pct"] = 0.0
            atomic_write_json(sh_p, sh_m)
            mut = copy.deepcopy(orig_snap)
            mut[list_key][idx]["dd_2y_pct"] = False
            atomic_write_json(base / "snapshot.json", mut)
            ok, _ = RC.verify_release_logical_integrity(base, check_pointer=False)
            if not ok:
                blocked += 1
            # 원복
            atomic_write_json(base / "regions_index.json", orig_idx)
            atomic_write_json(sh_p, sh_orig)

    assert total == 48 and blocked == 48


def test_ui_r2_css_and_template_accessibility_contracts():
    """UI Round 2: P1-04·P1-09·P1-11·P1-12·P1-13·P1-14·P2-10·P2-12·P2-13·P2-15·P2-17 CSS·템플릿 정합성."""
    re_css = (ROOT / "webapp" / "static" / "css" / "re.css").read_text(encoding="utf-8")
    app_css = (ROOT / "webapp" / "static" / "css" / "app.css").read_text(encoding="utf-8")
    re_home = (ROOT / "webapp" / "templates" / "re_home.html").read_text(encoding="utf-8")
    re_scr = (ROOT / "webapp" / "templates" / "re_screener.html").read_text(encoding="utf-8")
    re_guide = (ROOT / "webapp" / "templates" / "re_guide.html").read_text(encoding="utf-8")
    base_html = (ROOT / "webapp" / "templates" / "base.html").read_text(encoding="utf-8")

    # P1-14: 명시적 다크와 시스템 자동 다크 변수 블록이 단일 1쌍으로 100% 동일해야 함
    m_exp = re.search(r':root\[data-theme="dark"\]\s*\{([^}]+)\}', re_css)
    m_auto = re.search(r'@media\s*\(prefers-color-scheme:\s*dark\)\s*\{\s*:root:not\(\[data-theme="light"\]\)\s*\{([^}]+)\}\s*\}', re_css)
    assert len(re.findall(r':root\[data-theme="dark"\]', re_css)) == 1
    assert m_exp and m_auto
    norm_block = lambda s: [ln.strip() for ln in s.splitlines() if ln.strip()]
    assert norm_block(m_exp.group(1)) == norm_block(m_auto.group(1))

    # P1-04: 대교 앵커·역 점 CSS 덮어쓰기 제거 확인
    m_bridge = re.search(r"\.re-bridge-tag\s*\{([^}]+)\}", re_css)
    m_dot = re.search(r"\.re-station-dot\s*\{([^}]+)\}", re_css)
    assert m_bridge and "text-anchor" not in m_bridge.group(1)
    assert m_dot and "stroke-width" not in m_dot.group(1) and "pointer-events: none" in m_dot.group(1)

    # P2-10: prefers-reduced-motion 이 @media (max-width: 640px) 뒤에 선언되어 모바일 reSheetIn도 비활성화
    assert re_css.rfind("@media (prefers-reduced-motion: reduce)") > re_css.rfind("@media (max-width: 640px)")

    # P2-12/P2-13: 모바일 colspan 전체 폭 + 실제 DOM 레이블 + 접근성 헤더 유지
    assert "td[colspan]" in re_css and "grid-column: 1 / -1" in re_css
    assert 'class="re-mob-lbl"' in re_guide

    # P1-09 & P2-17: 메인 SVG role="group" 및 주요 섹션 scroll-margin-top
    assert 'id="re-map-svg" class="re-map-svg" viewBox="0 0 1000 740" role="group"' in re_home
    assert 'id="re-sim-section"' in re_home and "re-anchor-sec" in re_home

    # P1-11 & P1-12: 6개 열 양방향 12개 정렬 옵션 + 명시적 강남역·주간흐름 필터
    for opt in ("wow_desc", "wow_asc", "y1_desc", "y1_asc", "price_asc", "price_desc", "jr_desc", "jr_asc", "gap_asc", "gap_desc", "gbd_asc", "gbd_desc"):
        assert f'value="{opt}"' in re_scr
    assert 'id="re-f-max-gbd"' in re_scr and 'id="re-f-trend"' in re_scr

    # P1-13 & P2-15: 공용 라이트박스 확대 토글·스크롤 스테이지·max-height 축소 제거
    assert 'id="lightbox-zoom"' in base_html and 'id="lightbox-stage"' in base_html and 'id="lightbox-close"' in base_html
    m_lb_img = re.search(r"\.lightbox img\s*\{([^}]+)\}", app_css)
    assert m_lb_img and "max-height" not in m_lb_img.group(1)


def test_ui_r2_node_map_lifecycle_search_and_minimap_invariants(tmp_path):
    """UI Round 2~10: 리스너·검색 579/579·역 183/183·단지 212/212·툴팁 반대방향/60초 통로·드로어 비동기 6종 포커스·실렌더 라이트박스·단독 mapCleanup Node 실측 회귀."""
    if not _find_node_argv():
        pytest.skip("node runtime unavailable")

    active_dir = RC.active_release_dir()
    assert active_dir is not None, "active RE release directory must exist"

    client = web_app.app.test_client()
    r_c21 = client.get("/re/comic/2026-12-21/")
    assert r_c21.status_code == 200
    c21_html = r_c21.get_data(as_text=True)
    c21_html_path = tmp_path / "re_comic_2026_12_21.html"
    c21_html_path.write_text(c21_html, encoding="utf-8")

    js_probe = r"""
    const fs = require("fs");
    const path = require("path");
    const vm = require("vm");
    const ROOT = process.cwd();
    const ACTIVE = process.env.RE_ACTIVE_DIR;
    const mapSrc = fs.readFileSync(path.join(ROOT, "webapp/static/js/re_map.js"), "utf8");
    const deskSrc = fs.readFileSync(path.join(ROOT, "webapp/static/js/re_desk.js"), "utf8");
    const appSrc = fs.readFileSync(path.join(ROOT, "webapp/static/js/app.js"), "utf8");
    const baseHtml = fs.readFileSync(path.join(ROOT, "webapp/templates/base.html"), "utf8");
    const geoMain = JSON.parse(fs.readFileSync(path.join(ROOT, "webapp/static/geo/capital_re.json"), "utf8"));
    const seoulDongs = JSON.parse(fs.readFileSync(path.join(ROOT, "webapp/static/geo/seoul_dongs.json"), "utf8"));
    const gyeonggiDongs = JSON.parse(fs.readFileSync(path.join(ROOT, "webapp/static/geo/gyeonggi_dongs.json"), "utf8"));
    const regionsIdx = JSON.parse(fs.readFileSync(path.join(ACTIVE, "regions_index.json"), "utf8"));
    const detailsByBkt = {};
    const allDetails = {};
    for (let i = 0; i < 16; i++) {
      const b = String(i).padStart(2, "0");
      const d = JSON.parse(fs.readFileSync(path.join(ACTIVE, `details/${b}.json`), "utf8"));
      detailsByBkt[b] = d;
      Object.assign(allDetails, d);
    }

    const realTextW = (str, fsPx) => {
      let w = 0;
      for (const ch of String(str || "")) {
        const c = ch.charCodeAt(0);
        w += c > 0x2e80 ? fsPx * 0.96 : ch === " " ? fsPx * 0.3 : fsPx * 0.60;
      }
      return w;
    };
    const rectsOverlap = (a, b) => !(a.x + a.w <= b.x || b.x + b.w <= a.x || a.y + a.h <= b.y || b.y + b.h <= a.y);
    const parseTS = (tr) => {
      if (!tr) return { tx: 0, ty: 0, sx: 1, sy: 1 };
      const mt = tr.match(/translate\(\s*([^,\s)]+)[,\s]+([^)]+)\)/);
      const ms = tr.match(/scale\(\s*([^,\s)]+)(?:[,\s]+([^)]+))?\)/);
      const sx = ms ? parseFloat(ms[1]) : 1;
      return { tx: mt ? parseFloat(mt[1]) : 0, ty: mt ? parseFloat(mt[2]) : 0, sx, sy: ms && ms[2] ? parseFloat(ms[2]) : sx };
    };
    const pipRing = (x, y, ring) => {
      let ins = false;
      for (let i = 0; i < ring.length - 1; i++) {
        const [x1, y1] = ring[i], [x2, y2] = ring[i + 1];
        if (((y1 > y) !== (y2 > y)) && (x < ((x2 - x1) * (y - y1)) / (y2 - y1 + 1e-18) + x1)) ins = !ins;
      }
      return ins;
    };
    const pipPolys = (x, y, polys) => polys.some((r) => pipRing(x, y, r));
    const clipEdge = (pts, isIn, xsect) => {
      const out = []; if (!pts.length) return out;
      let prev = pts[pts.length - 1], prevIn = isIn(prev);
      for (const cur of pts) {
        const curIn = isIn(cur);
        if (curIn) { if (!prevIn) out.push(xsect(prev, cur)); out.push(cur); }
        else if (prevIn) out.push(xsect(prev, cur));
        prev = cur; prevIn = curIn;
      }
      return out;
    };
    const polysHitR = (polys, r) => {
      let area = 0;
      for (const ring of polys) {
        let pts = ring.length > 1 && ring[0][0] === ring[ring.length - 1][0] && ring[0][1] === ring[ring.length - 1][1] ? ring.slice(0, -1) : ring;
        if (pts.length < 3) continue;
        pts = clipEdge(pts, p => p[0] >= r.minX, (a, b) => [r.minX, a[1] + ((r.minX - a[0]) / (b[0] - a[0] || 1e-18)) * (b[1] - a[1])]);
        pts = clipEdge(pts, p => p[0] <= r.maxX, (a, b) => [r.maxX, a[1] + ((r.maxX - a[0]) / (b[0] - a[0] || 1e-18)) * (b[1] - a[1])]);
        pts = clipEdge(pts, p => p[1] >= r.minY, (a, b) => [a[0] + ((r.minY - a[1]) / (b[1] - a[1] || 1e-18)) * (b[0] - a[0]), r.minY]);
        pts = clipEdge(pts, p => p[1] <= r.maxY, (a, b) => [a[0] + ((r.maxY - a[1]) / (b[1] - a[1] || 1e-18)) * (b[0] - a[0]), r.maxY]);
        if (pts.length < 3) continue;
        let a2 = 0;
        for (let i = 0; i < pts.length; i++) { const n = pts[(i + 1) % pts.length]; a2 += pts[i][0] * n[1] - n[0] * pts[i][1]; }
        area += Math.abs(a2) * 0.5;
        if (area > 1e-6) return true;
      }
      return false;
    };

    function runEnv(opts = {}) {
      const failGeoFirst = Boolean(opts.failGeoFirst);
      const viewW = opts.viewW || 1366;
      let stageW = viewW >= 1200 ? viewW - 246 : viewW - 26;
      let stageH = viewW <= 640 ? 430 : 620;
      const mmW = viewW >= 1200 ? 490 : Math.max(290, viewW - 58);
      const winL = new Map();
      const docL = new Map();
      let docRef = null;
      class N {
        constructor(t, id="") { this.tagName=t; this.id=id; this.attrs={}; if(id) this.attrs.id=id; this.children=[]; this.parentNode=null; this.textContent=""; this._ih=""; this.style={}; this.hidden=false; this.value=""; this.disabled=false; this.scrollTop=0; this.scrollLeft=0; this.scrollHeight=1600; this.listeners=new Map(); this._c=new Set(); this.classList={add:(...a)=>a.forEach(x=>this._c.add(x)),remove:(...a)=>a.forEach(x=>this._c.delete(x)),toggle:(x,f)=>{const o=f===undefined?!this._c.has(x):Boolean(f); o?this._c.add(x):this._c.delete(x); return o;},contains:x=>this._c.has(x)}; }
        get className(){ return Array.from(this._c).join(" "); }
        set className(v){ this.setAttribute("class", v); }
        get innerHTML(){ return this._ih; }
        set innerHTML(v){
          const prevKids = this.children;
          this._ih=String(v); this.children=[];
          for (const ch of prevKids) ch.parentNode = null;
          if (docRef && docRef.activeElement && docRef.activeElement !== docRef.body && !docRef.activeElement.isConnected) {
            docRef.activeElement = docRef.body;
          }
          // P2-C + P1-04 (Round 9): 실제 중첩 컨테이너(#re-drawer-dong-tabs·#re-drawer-complex-cards 등) 내부에 자식 버튼·링크를 정확히 배치!
          const parseBtnsAndLinks = (html, parent) => {
            for(const bm of html.matchAll(/<button([^>]*)>([\s\S]*?)<\/button>/g)){
              const b=new N("button");
              for(const am of bm[1].matchAll(/([a-zA-Z0-9_-]+)="([^"]*)"/g)) b.setAttribute(am[1],am[2]);
              b.textContent=bm[2].replace(/<[^>]+>/g,"").replace(/&amp;/g,"&");
              parent.appendChild(b);
            }
            for(const lm of html.matchAll(/<a([^>]*)>([\s\S]*?)<\/a>/g)){
              const a=new N("a");
              for(const am of lm[1].matchAll(/([a-zA-Z0-9_-]+)="([^"]*)"/g)) a.setAttribute(am[1],am[2]);
              a.textContent=lm[2].replace(/<[^>]+>/g,"").replace(/&amp;/g,"&");
              parent.appendChild(a);
            }
          };
          if (this.id === "re-drawer-complex-cards") {
            for (const cm of this._ih.matchAll(/<article([^>]*data-complex-name="[^"]*"[^>]*)>([\s\S]*?)<\/article>/g)) {
              const card = new N("article");
              for (const am of cm[1].matchAll(/([a-zA-Z0-9_-]+)="([^"]*)"/g)) card.setAttribute(am[1], am[2]);
              parseBtnsAndLinks(cm[2], card);
              this.appendChild(card);
            }
            return;
          }
          const tabsM = this._ih.match(/<div([^>]*id="re-drawer-dong-tabs"[^>]*)>([\s\S]*?)<\/div>/);
          if (tabsM) {
            const dTabs = new N("div", "re-drawer-dong-tabs");
            for(const am of tabsM[1].matchAll(/([a-zA-Z0-9_-]+)="([^"]*)"/g)) dTabs.setAttribute(am[1], am[2]);
            parseBtnsAndLinks(tabsM[2], dTabs);
            this.appendChild(dTabs);
          }
          const slotM = this._ih.match(/<div([^>]*id="re-dongs-fallback-slot"[^>]*)>([\s\S]*?)<\/div>\s*(?=<div[^>]*id="re-drawer-minimap")/);
          if (slotM) {
            const dSlot = new N("div", "re-dongs-fallback-slot");
            for(const am of slotM[1].matchAll(/([a-zA-Z0-9_-]+)="([^"]*)"/g)) dSlot.setAttribute(am[1], am[2]);
            parseBtnsAndLinks(slotM[2], dSlot);
            this.appendChild(dSlot);
          }
          for(const dm of this._ih.matchAll(/<div([^>]*id="(re-drawer-minimap|re-drawer-complex-cards)"[^>]*)>/g)){
            if(!this.querySelector("#"+dm[2])){ const d=new N("div",dm[2]); for(const am of dm[1].matchAll(/([a-zA-Z0-9_-]+)="([^"]*)"/g)) d.setAttribute(am[1],am[2]); this.appendChild(d); }
          }
          let stripped = tabsM ? this._ih.replace(tabsM[0], "") : this._ih;
          if (slotM) stripped = stripped.replace(slotM[0], "");
          parseBtnsAndLinks(stripped, this);
        }
        setAttribute(k,v){ this.attrs[k]=String(v); if(k==="id") this.id=String(v); if(k==="class") this._c=new Set(String(v).split(/\s+/).filter(Boolean)); }
        getAttribute(k){ return k in this.attrs ? this.attrs[k] : null; }
        hasAttribute(k){ return k in this.attrs; }
        removeAttribute(k){ delete this.attrs[k]; }
        appendChild(c){ c.parentNode=this; this.children.push(c); return c; }
        remove(){
          if(this.parentNode){
            this.parentNode.children=this.parentNode.children.filter(x=>x!==this);
            this.parentNode=null;
          }
          if (docRef && docRef.activeElement && docRef.activeElement !== docRef.body && !docRef.activeElement.isConnected) {
            docRef.activeElement = docRef.body;
          }
        }
        focus(){ if(docRef) docRef.activeElement = this; }
        scrollIntoView(){}
        scrollBy(dx,dy){ this.scrollLeft=Math.max(0,(this.scrollLeft||0)+dx); this.scrollTop=Math.max(0,(this.scrollTop||0)+dy); }
        contains(o){ let c=o; while(c){ if(c===this) return true; c=c.parentNode; } return false; }
        closest(s){ let c=this; while(c){ if(matches(c,s)) return c; c=c.parentNode; } return null; }
        addEventListener(t,f){ if(!this.listeners.has(t)) this.listeners.set(t,new Set()); this.listeners.get(t).add(f); if(opts.onNodeAddListenerPost) opts.onNodeAddListenerPost(this,t,f); }
        removeEventListener(t,f){ this.listeners.get(t)?.delete(f); }
        dispatch(t,ev={}){
          ev.target=ev.target||this; let stopped=false;
          ev.preventDefault=ev.preventDefault||(()=>{ev.defaultPrevented=true;});
          ev.stopPropagation=()=>{stopped=true;};
          ev.stopImmediatePropagation=()=>{stopped=true;};
          const noBubble = (t === "mouseenter" || t === "mouseleave" || t === "focus" || t === "blur");
          let cur=this; while(cur && !stopped){ for(const f of Array.from(cur.listeners.get(t)||[])) f(ev); cur=noBubble ? null : cur.parentNode; }
          if(!stopped && !noBubble && docRef){ for(const f of Array.from(docL.get(t)||[])) f(ev); }
        }
        querySelectorAll(s){ const o=[]; const w=n=>{ for(const c of n.children){ if(matches(c,s)) o.push(c); w(c); } }; w(this); return o; }
        querySelector(s){ return this.querySelectorAll(s)[0]||null; }
        getBoundingClientRect(){
          if(this.id==="re-map-svg"||this.id==="re-map-stage") return {left:0,top:0,width:stageW,height:stageH};
          if(this.id==="re-map-tooltip") return {left:0,top:0,width:this._tipW||224,height:this._tipH||112};
          if(this.classList.contains("re-dong-minimap-svg")) return {left:0,top:0,width:opts.mmWidth || mmW,height:opts.mmHeight || 256};
          return {left:0,top:0,width:stageW,height:stageH};
        }
        getScreenCTM(){
          const r=this.getBoundingClientRect();
          const vb=(this.getAttribute("viewBox")||"0 0 1000 740").split(/\s+/).map(Number);
          const s=Math.min(r.width/vb[2],r.height/vb[3]);
          return {a:s,d:s,e:r.left+(r.width-vb[2]*s)/2,f:r.top+(r.height-vb[3]*s)/2};
        }
        get isConnected(){ let c=this; while(c){ if(c===root) return true; c=c.parentNode; } return false; }
        get offsetWidth(){ return this.getBoundingClientRect().width; }
        get offsetHeight(){ return this.getBoundingClientRect().height; }
      }
      const m1=(el,s)=>{ s=s.trim(); if(!s) return false; if(s.startsWith("#")) return el.id===s.slice(1); let r=s; const tm=r.match(/^([a-zA-Z0-9_-]+)/); if(tm){ if(el.tagName.toLowerCase()!==tm[1].toLowerCase()) return false; r=r.slice(tm[1].length); } for(const m of r.matchAll(/\.([a-zA-Z0-9_-]+)/g)) if(!el.classList.contains(m[1])) return false; for(const m of r.matchAll(/\[([a-zA-Z0-9_-]+)(?:="([^"]*)")?\]/g)){ if(m[2]!==undefined){ if(el.getAttribute(m[1])!==m[2]) return false; } else if(!el.hasAttribute(m[1])) return false; } return true; };
      const splitDescSel = (part) => {
        const toks = []; let cur = "", inQ = false;
        for (let i = 0; i < part.length; i++) {
          const ch = part[i];
          if (ch === '"') { inQ = !inQ; cur += ch; }
          else if (!inQ && /\s/.test(ch)) { if (cur) { toks.push(cur); cur = ""; } }
          else cur += ch;
        }
        if (cur) toks.push(cur);
        return toks;
      };
      const matchesPart = (el, part) => {
        const toks = splitDescSel(part.trim());
        if (!toks.length) return false;
        if (!m1(el, toks[toks.length - 1])) return false;
        let cur = el.parentNode;
        for (let i = toks.length - 2; i >= 0; i--) {
          while (cur && !m1(cur, toks[i])) cur = cur.parentNode;
          if (!cur) return false;
          cur = cur.parentNode;
        }
        return true;
      };
      const matches=(el,s)=>s.split(",").some(p=>matchesPart(el,p));
      const root=new N("html"), body=new N("body"); body.setAttribute("data-static-build","1"); root.appendChild(body);
      const stage=new N("div","re-map-stage"), svg=new N("svg","re-map-svg"), tip=new N("div","re-map-tooltip");
      svg.setAttribute("viewBox","0 0 1000 740"); tip.hidden=true; stage.appendChild(svg); stage.appendChild(tip);
      const panBtns = ["re-pan-left","re-pan-up","re-pan-down","re-pan-right"].map(id => { const b=new N("button",id); body.appendChild(b); return b; });
      const scopeBtns = ["both","seoul","gg"].map(sc => { const b=new N("button"); b.setAttribute("data-re-scope", sc); body.appendChild(b); return b; });
      const zoomInBtn = new N("button", "re-zoom-in"); body.appendChild(zoomInBtn);
      const sw=new N("div"); sw.setAttribute("class","re-map-search-wrap");
      const si=new N("input","re-map-search"), sr=new N("div","re-map-search-results"), sc=new N("button","re-map-search-clear");
      sr.hidden=true; sc.hidden=true; sw.appendChild(si); sw.appendChild(sc); sw.appendChild(sr);
      const hwBar=new N("div","re-highway-bar"), subBar=new N("div","re-subway-bar");
      const drawer=new N("aside","re-drawer"), dh=new N("div","re-drawer-head"), db=new N("div","re-drawer-body"), veil=new N("div","re-drawer-veil");
      drawer.hidden=true; veil.hidden=true; drawer.appendChild(dh); drawer.appendChild(db);
      body.appendChild(sw); body.appendChild(hwBar); body.appendChild(subBar); if (!opts.noMapSvg) body.appendChild(stage); body.appendChild(drawer); body.appendChild(veil);
      const doc={
        readyState:"complete",documentElement:root,body,activeElement:body,
        getElementById:id=>root.querySelector("#"+id),
        querySelectorAll:s=>root.querySelectorAll(s),
        querySelector:s=>root.querySelector(s),
        createElement:t=>new N(t),createElementNS:(ns,t)=>new N(t),
        addEventListener:(t,f)=>{ if(!docL.has(t)) docL.set(t,new Set()); docL.get(t).add(f); },
        removeEventListener:(t,f)=>{ docL.get(t)?.delete(f); },
      };
      docRef = doc;
      const win={innerWidth:viewW,innerHeight:900,location:{search:opts.search||""},addEventListener:(t,f)=>{ if(opts.onWinAddListener) opts.onWinAddListener(t,f); if(!winL.has(t)) winL.set(t,new Set()); winL.get(t).add(f); if(opts.onWinAddListenerPost) opts.onWinAddListenerPost(t,f); },removeEventListener:(t,f)=>{ winL.get(t)?.delete(f); },dispatchEvent(ev){ if(ev&&ev.type) (winL.get(ev.type)||[]).forEach(f=>f(ev)); },matchMedia:()=>({matches:viewW<=640,addEventListener(){}})};
      let geoHits=0, dongsHits=0;
      const customFetch = opts.fetch || null;
      const fetch=async(u, init)=>{
        if(customFetch){ const r=await customFetch(u, init); if(r!==undefined) return r; }
        if(u.includes("capital_re.json")){ geoHits++; if(failGeoFirst && geoHits===1) return {ok:false,status:503}; return {ok:true,status:200,json:async()=>geoMain}; }
        if(u.includes("seoul_dongs.json")){ dongsHits++; return {ok:true,status:200,json:async()=>seoulDongs}; }
        if(u.includes("gyeonggi_dongs.json")){ dongsHits++; return {ok:true,status:200,json:async()=>gyeonggiDongs}; }
        if(u.includes("/api/re/regions.json")) return {ok:true,status:200,json:async()=>regionsIdx};
        const dm=u.match(/\/api\/re\/details\/(\d\d)\.json/);
        if(dm) return {ok:true,status:200,json:async()=>detailsByBkt[dm[1]]};
        return {ok:false,status:404};
      };
      const roCbs = [], moCbs = [];
      let activeRO = 0, activeMO = 0;
      vm.runInNewContext(opts.mapSrcOverride || mapSrc,{window:win,document:doc,fetch,console,CustomEvent:class{constructor(t,o){this.type=t;this.detail=o&&o.detail;}},AbortController,URLSearchParams,Map,Set,Number,Math,String,Array,Object,Boolean,Error,Int32Array,Float64Array,BigUint64Array,BigInt,MutationObserver:class{constructor(cb){this.cb=cb;this._on=false;}observe(){this._on=true;activeMO++;moCbs.push(this.cb);}disconnect(){if(this._on){this._on=false;activeMO--;}}},ResizeObserver:class{constructor(cb){this.cb=cb;this._on=false;}observe(t){this._on=true;activeRO++;roCbs.push(this.cb);if(opts.onRoObservePost) opts.onRoObservePost(t);}disconnect(){if(this._on){this._on=false;activeRO--;}}},setTimeout,clearTimeout});
      const resizeStage = (newViewW, newStageW, newStageH) => {
        win.innerWidth = newViewW; stageW = newStageW; stageH = newStageH;
        roCbs.forEach(cb => cb([]));
        (winL.get("resize") || []).forEach(f => f());
      };
      const toggleFontAttr = (val) => {
        if (val) root.setAttribute("data-font", val); else root.removeAttribute("data-font");
        moCbs.forEach(cb => cb([{ attributeName: "data-font" }]));
      };
      return {win,doc,svg,stage,tip,panBtns,scopeBtns,zoomInBtn,si,sr,winL,docL,resizeStage,toggleFontAttr,getDongsHits:()=>dongsHits,getRO:()=>activeRO,getMO:()=>activeMO};
    }

    (async()=>{
      // 1) P1-01: ALL 5 listeners (wheel, dblclick, pointermove, pointerup, pointercancel) === 1
      const listenerTuple = (e) => [
        e.svg.listeners.get("wheel")?.size||0,
        e.svg.listeners.get("dblclick")?.size||0,
        e.winL.get("pointermove")?.size||0,
        e.winL.get("pointerup")?.size||0,
        e.winL.get("pointercancel")?.size||0,
      ];
      const e1 = runEnv({ failGeoFirst: false, viewW: 1366 });
      await new Promise(r=>setTimeout(r,30));
      const initCounts = listenerTuple(e1);

      const cssSrc = fs.readFileSync(path.join(ROOT, "webapp/static/css/re.css"), "utf8");
      const e503 = runEnv({ failGeoFirst: true, viewW: 1366 });
      await new Promise(r=>setTimeout(r,30));
      // P1-04 (Round 7): 지도 재시도 버튼(#re-map-retry-btn) 포커스·클릭 + 동시 재시도 병합 + 성공 후 가시 요소 포커스 이전!
      const mapRetryBtn = e503.doc.getElementById("re-map-retry-btn");
      if (mapRetryBtn) { mapRetryBtn.focus(); mapRetryBtn.dispatch("click"); }
      await Promise.all([e503.win.retryLoadReRegions(), e503.win.retryLoadReRegions(), e503.win.retryLoadReRegions()]);
      await new Promise(r=>setTimeout(r,20));
      const aeMapRetry = e503.doc.activeElement;
      const p104MapRetryFocus = Boolean(
        mapRetryBtn && !e503.doc.getElementById("re-map-load-error") &&
        aeMapRetry && aeMapRetry !== mapRetryBtn && aeMapRetry.isConnected &&
        (aeMapRetry === e503.stage || aeMapRetry.getAttribute("tabindex") === "0")
      );
      const retryCounts = listenerTuple(e503);

      // P1-04 (Round 8 WCAG 3.2.2): 지도 재시도 대기 중 사용자가 다른 컨트롤(#re-map-search)로 이동하면 포커스 탈취 0건!
      let resolveDelayedGeo = null;
      let delayedGeoCalls = 0;
      const e503Hijack = runEnv({
        viewW: 1366,
        fetch: async (u) => {
          if (!u.includes("capital_re.json")) return undefined;
          delayedGeoCalls++;
          if (delayedGeoCalls === 1) return { ok: false, status: 503 };
          await new Promise(r => { resolveDelayedGeo = r; });
          return { ok: true, status: 200, json: async () => geoMain };
        },
      });
      await new Promise(r=>setTimeout(r,25));
      const hMapBtn = e503Hijack.doc.getElementById("re-map-retry-btn");
      if (hMapBtn) { hMapBtn.focus(); hMapBtn.dispatch("click"); }
      await new Promise(r=>setTimeout(r,10));
      e503Hijack.si.focus();
      if (resolveDelayedGeo) resolveDelayedGeo();
      await new Promise(r=>setTimeout(r,25));
      const p104MapNoHijack = Boolean(hMapBtn && !e503Hijack.doc.getElementById("re-map-load-error") && e503Hijack.doc.activeElement === e503Hijack.si);

      // P1-04 + P2-04 (Round 9): 지도 재시도 재실패 시 (a) 버튼 유지 시 버튼 재포커스, (b) 다른 입력란(#re-map-search) 이동 시 포커스 강제 탈취 0건!
      let resolveMapRefailStay = null, mapRefailStayCalls = 0;
      const e503RefailStay = runEnv({
        viewW: 1366,
        fetch: async (u) => {
          if (!u.includes("capital_re.json")) return undefined;
          mapRefailStayCalls++;
          if (mapRefailStayCalls === 1) return { ok: false, status: 503 };
          await new Promise(r => { resolveMapRefailStay = r; });
          return { ok: false, status: 503 };
        },
      });
      await new Promise(r=>setTimeout(r,25));
      const rfMapBtn1 = e503RefailStay.doc.getElementById("re-map-retry-btn");
      if (rfMapBtn1) { rfMapBtn1.focus(); rfMapBtn1.dispatch("click"); }
      await new Promise(r=>setTimeout(r,10));
      e503RefailStay.doc.activeElement = e503RefailStay.doc.body;
      if (resolveMapRefailStay) resolveMapRefailStay();
      await new Promise(r=>setTimeout(r,25));
      const p104MapRefailStay = Boolean(rfMapBtn1 && e503RefailStay.doc.activeElement === rfMapBtn1);

      let resolveMapRefailMove = null, mapRefailMoveCalls = 0;
      const e503RefailMove = runEnv({
        viewW: 1366,
        fetch: async (u) => {
          if (!u.includes("capital_re.json")) return undefined;
          mapRefailMoveCalls++;
          if (mapRefailMoveCalls === 1) return { ok: false, status: 503 };
          await new Promise(r => { resolveMapRefailMove = r; });
          return { ok: false, status: 503 };
        },
      });
      await new Promise(r=>setTimeout(r,25));
      const rfMapBtn2 = e503RefailMove.doc.getElementById("re-map-retry-btn");
      if (rfMapBtn2) { rfMapBtn2.focus(); rfMapBtn2.dispatch("click"); }
      await new Promise(r=>setTimeout(r,10));
      e503RefailMove.si.focus();
      if (resolveMapRefailMove) resolveMapRefailMove();
      await new Promise(r=>setTimeout(r,25));
      const p104MapRefailNoHijack = Boolean(rfMapBtn2 && e503RefailMove.doc.activeElement === e503RefailMove.si);

      // 2) P1-06: ALL 579/579 unique display names rank #1!
      const allNames = new Set();
      for (const r of regionsIdx.items) allNames.add(r.name);
      for (const e of regionsIdx.search_entries) if (e.label) allNames.add(e.label);
      const stationsAll = Array.from(new Set(
        (geoMain.subway_lines || []).flatMap(l => (l.stations || []).map(s => { const n = s[0]; return (n.endsWith("역") || n.includes("(")) ? n : n + "역"; }))
      ));
      stationsAll.forEach(n => allNames.add(n));
      let exact579Ok = 0;
      for (const q of allNames) {
        e1.si.value = q; e1.si.dispatch("input");
        const firstOpt = e1.sr.querySelector('[role="option"]');
        if (firstOpt && firstOpt.textContent.startsWith(q)) exact579Ok++;
      }

      // 3) P1-07 IME + P1-08 ARIA hygiene
      e1.si.value = "강"; e1.si.dispatch("input");
      e1.si.dispatch("keydown", { key: "ArrowUp" });
      e1.si.value = "zzzz"; e1.si.dispatch("input");
      const danglingAfterZzzz = e1.si.getAttribute("aria-activedescendant");
      e1.si.value = "강남구"; e1.si.dispatch("input");
      const imeEv = { key: "Enter", isComposing: true };
      e1.si.dispatch("keydown", imeEv);
      const imeBlocked = !imeEv.defaultPrevented && !e1.sr.hidden;

      // 3b) P1-D main pan buttons + 실시간 커서 추적 호버 툴팁(0ms 즉시 전환·is-following) + 키보드 포커스 고정·Escape 해제·유기적 포커스 링 검증
      const txBeforePan = e1.win.__RE_STATE.tx;
      e1.doc.getElementById("re-pan-right").dispatch("click");
      const mainPanBtnMoved = e1.win.__RE_STATE.tx < txBeforePan;
      const gangnamPath = e1.svg.querySelector('path[data-kb="1168000000"]');
      const seochoPath = e1.svg.querySelector('path[data-kb="1165000000"]');
      gangnamPath.dispatch("mouseenter", { clientX: 400, clientY: 300 });
      const tipShownHover = !e1.tip.hidden && e1.tip.classList.contains("is-following");
      const tipLeftInit = parseFloat(e1.tip.style.left || "0"), tipTopInit = parseFloat(e1.tip.style.top || "0");
      gangnamPath.dispatch("mousemove", { clientX: 460, clientY: 345 });
      const tipLeftMoved = parseFloat(e1.tip.style.left || "0"), tipTopMoved = parseFloat(e1.tip.style.top || "0");
      const tipFollowsCursor = (Math.abs(tipLeftMoved - (tipLeftInit + 60)) < 1.5 && Math.abs(tipTopMoved - (tipTopInit + 45)) < 1.5);
      // 인접 구 진입 시 0ms 즉시 전환 + 커서 위치 추적!
      seochoPath.dispatch("mouseenter", { clientX: 350, clientY: 320 });
      const tipInstantSwitch = !e1.tip.hidden && e1.tip.innerHTML.includes("서초구") && !e1.tip.innerHTML.includes("강남구") && e1.tip.classList.contains("is-following");
      e1.stage.dispatch("keydown", { key: "Escape" });
      const tipDismissedEsc = e1.tip.hidden && !e1.tip.classList.contains("is-following");
      // P2-06: 67/67 지역 버튼 aria-describedby + <desc> + role="tooltip" + 사각 outline 제거(유기적 폴리곤 포커스 링) 검증!
      const allRegionPaths = e1.svg.querySelectorAll("path.re-region-path");
      const all67Described = allRegionPaths.length === 67 && allRegionPaths.every(p => {
        const kb = p.getAttribute("data-kb");
        const did = p.getAttribute("aria-describedby");
        const desc = p.querySelector(`#re-reg-desc-${kb}`);
        return did === `re-reg-desc-${kb}` && desc && desc.textContent.includes("억") && desc.textContent.includes("전세");
      });
      const tipHasRole = e1.tip.getAttribute("role") === "tooltip";

      gangnamPath.dispatch("focus");
      const focusRingNode = e1.svg.querySelector(".re-region-ring-focus");
      const organicFocusRingOk = Boolean(focusRingNode && (focusRingNode.getAttribute("d") || "").length > 10 && focusRingNode.style.display !== "none");
      const tipShownFocus = !e1.tip.hidden && e1.tip.innerHTML.includes("강남구") && !e1.tip.classList.contains("is-following");
      const tipDescribedActive = gangnamPath.getAttribute("aria-describedby") === "re-map-tooltip";
      // 포커스 유지 중 타 지역 호버 후 떠나면 즉시 포커스된 강남구 고정 툴팁으로 복구!
      seochoPath.dispatch("mouseenter", { clientX: 90, clientY: 90 });
      seochoPath.dispatch("mouseleave", { clientX: 90, clientY: 90 });
      await new Promise(r => setTimeout(r, 80));
      const tipKeptWhileFocused = !e1.tip.hidden && e1.tip.innerHTML.includes("강남구") && !e1.tip.innerHTML.includes("서초구") && !e1.tip.classList.contains("is-following");
      // 1366→360px 리사이즈 및 큰글자(실측 258x172) 전환 시 활성 포커스 툴팁이 스테이지(334x430) 내부로 재클램핑!
      const tipLeftBeforeResize = parseFloat(e1.tip.style.left || "0");
      e1.resizeStage(360, 334, 430);
      const tlAfterR = parseFloat(e1.tip.style.left || "999"), ttAfterR = parseFloat(e1.tip.style.top || "999");
      const tipReclampedOnResize = (tipLeftBeforeResize > 334) && !e1.tip.hidden && e1.tip.innerHTML.includes("강남구") && tlAfterR >= 6 && (tlAfterR + 224) <= 334 - 5.5 && ttAfterR >= 6 && (ttAfterR + 112) <= 430 - 5.5;
      e1.tip._tipW = 258; e1.tip._tipH = 172;
      e1.toggleFontAttr("large");
      const tlAfterF = parseFloat(e1.tip.style.left || "999"), ttAfterF = parseFloat(e1.tip.style.top || "999");
      const tipReclampedOnFont = !e1.tip.hidden && tlAfterF >= 6 && (tlAfterF + 258) <= 334 - 5.5 && ttAfterF >= 6 && (ttAfterF + 172) <= 430 - 5.5;
      e1.tip._tipW = 224; e1.tip._tipH = 112;
      e1.toggleFontAttr(null);
      e1.resizeStage(1366, 1140, 620);
      e1.stage.dispatch("keydown", { key: "Escape" });
      const tipDescribedRestored = gangnamPath.getAttribute("aria-describedby") === "re-reg-desc-1168000000";
      // P1-06 + P2-B + P2-C: Escape로 툴팁 닫아도 포커스 링 유지 + 이후 mouseleave 시 툴팁 재출현 차단 + 전용 gFocusRings가 대교·랜드마크·라벨 포함 최상단(마지막 자식)!
      const p106EscKeepsFocusRing = Boolean(
        e1.tip.hidden &&
        focusRingNode &&
        focusRingNode.style.display !== "none" &&
        (focusRingNode.getAttribute("d") || "").length > 10
      );
      seochoPath.dispatch("mouseenter", { clientX: 90, clientY: 90 });
      seochoPath.dispatch("mouseleave", { clientX: 90, clientY: 90 });
      // P2-C 레이스 변이 검출: 35ms hide 타이머 대기 중 resize/pan 발생해도 Escape 해제된 키보드 툴팁 부활 금지!
      e1.resizeStage(1366, 1140, 620);
      e1.doc.getElementById("re-pan-right").dispatch("click");
      const stayedHiddenMidRace = e1.tip.hidden && gangnamPath.getAttribute("aria-describedby") === "re-reg-desc-1168000000";
      await new Promise(r => setTimeout(r, 60));
      const p2cEscTooltipStaysHidden = Boolean(
        stayedHiddenMidRace &&
        e1.tip.hidden &&
        gangnamPath.getAttribute("aria-describedby") === "re-reg-desc-1168000000" &&
        focusRingNode && focusRingNode.style.display !== "none"
      );
      const vpKids = (e1.svg.querySelector("#re-viewport")?.children || []).map(c => c.id);
      const idxRings = vpKids.indexOf("re-g-active-rings");
      const idxFocus = vpKids.indexOf("re-g-focus-rings");
      const focusRingInTopGroup = Boolean(focusRingNode && focusRingNode.parentNode && focusRingNode.parentNode.id === "re-g-focus-rings");
      const p106RingsAboveOverlays = Boolean(
        focusRingInTopGroup &&
        idxRings > vpKids.indexOf("re-g-rivers") &&
        idxRings > vpKids.indexOf("re-g-highways") &&
        idxRings > vpKids.indexOf("re-g-subway") &&
        idxFocus === vpKids.length - 1 &&
        idxFocus > vpKids.indexOf("re-g-bridges") &&
        idxFocus > vpKids.indexOf("re-g-landmarks") &&
        idxFocus > vpKids.indexOf("re-g-labels")
      );
      // P1-04 + P2-04 + P2-F 변이 검출: #re-g-rivers clip-path="url(#re-land-clip)" + #re-land-clip 87패스 + 전 8개 하천 실렌더 Q 중점(사전 반올림 금지) 및 마지막 L 꼬리 구간 문자단위 100% 일치!
      const riversGrp = e1.svg.querySelector("#re-g-rivers");
      const clipPathCnt = e1.svg.querySelector("#re-land-clip")?.children?.length || 0;
      const riverPaths = riversGrp?.querySelectorAll("path.re-river-core") || [];
      const [bMinLon, bMinLat, bMaxLon, bMaxLat] = geoMain.meta.bounds_all;
      const bCos = Math.cos((37.5 * Math.PI) / 180);
      const bDx = (bMaxLon - bMinLon) * bCos, bDy = bMaxLat - bMinLat;
      const bSc = Math.min((1000 - 56) / bDx, (740 - 56) / bDy);
      const bOx = (1000 - bDx * bSc) / 2, bOy = (740 - bDy * bSc) / 2;
      const expectedRiverDs = (geoMain.rivers || []).map(rv => {
        const pts = rv.coords.map(c => [bOx + (c[0] - bMinLon) * bCos * bSc, bOy + (bMaxLat - c[1]) * bSc]);
        let d = `M${pts[0][0].toFixed(2)},${pts[0][1].toFixed(2)}`;
        for (let i = 1; i < pts.length - 1; i++) {
          const mx = (pts[i][0] + pts[i + 1][0]) / 2;
          const my = (pts[i][1] + pts[i + 1][1]) / 2;
          d += ` Q${pts[i][0].toFixed(2)},${pts[i][1].toFixed(2)} ${mx.toFixed(2)},${my.toFixed(2)}`;
        }
        const lst = pts[pts.length - 1];
        d += ` L${lst[0].toFixed(2)},${lst[1].toFixed(2)}`;
        return d;
      });
      const actualRiverDs = riverPaths.map(rp => rp.getAttribute("d") || "");
      const exactRiversMatch = actualRiverDs.length === 8 && expectedRiverDs.every((ed, idx) => actualRiverDs.includes(ed));
      const p2fSeamAndPrecOk = Boolean(
        riversGrp && riversGrp.getAttribute("clip-path") === "url(#re-land-clip)" &&
        clipPathCnt === (67 + (geoMain.clip_seams || []).length) &&
        exactRiversMatch
      );
      gangnamPath.dispatch("blur");

      // P2-01: 강남구 선택 후 드로어 닫고 '경기만' 전환 시 숨겨진 서울 선택 링(ringSelected) 즉시 숨김!
      await e1.win.openReRegionDrawer("1168000000", null, null, null);
      e1.win.closeReRegionDrawer();
      const selRingNode = e1.svg.querySelector(".re-region-ring-selected");
      const selRingVisibleBoth = Boolean(selRingNode && selRingNode.style.display !== "none" && (selRingNode.getAttribute("d") || "").length > 10);
      e1.scopeBtns[2].dispatch("click"); // data-re-scope="gg"
      const selRingHiddenOnGg = Boolean(selRingNode && selRingNode.style.display === "none");
      e1.scopeBtns[0].dispatch("click"); // restore both
      const p201ScopeHidesSelectedRing = selRingVisibleBoth && selRingHiddenOnGg;

      // P2-02: 강남구 호버 유지 중 수원 장안구 키보드 포커스 후 blur 시 강남구 커서 추적 툴팁(원래 커서 좌표)·ARIA·호버 링(정확한 강남구 d) 즉시 복원!
      const janganPath = e1.svg.querySelector('path[data-kb="4111100000"]');
      gangnamPath.dispatch("mouseenter", { clientX: 410, clientY: 310 });
      const gnHoverL = parseFloat(e1.tip.style.left || "0"), gnHoverT = parseFloat(e1.tip.style.top || "0");
      janganPath.dispatch("focus");
      const mixedFocusedJangan = !e1.tip.hidden && e1.tip.innerHTML.includes("장안구") && janganPath.getAttribute("aria-describedby") === "re-map-tooltip";
      janganPath.dispatch("blur");
      const hoverRingNode = e1.svg.querySelector(".re-region-ring-hover");
      const p202BlurRestoresHover = Boolean(
        mixedFocusedJangan &&
        !e1.tip.hidden &&
        e1.tip.classList.contains("is-following") &&
        e1.tip.innerHTML.includes("강남구") &&
        !e1.tip.innerHTML.includes("장안구") &&
        Math.abs(parseFloat(e1.tip.style.left || "0") - gnHoverL) < 1.5 &&
        Math.abs(parseFloat(e1.tip.style.top || "0") - gnHoverT) < 1.5 &&
        gangnamPath.getAttribute("aria-describedby") === "re-map-tooltip" &&
        janganPath.getAttribute("aria-describedby") === "re-reg-desc-4111100000" &&
        hoverRingNode && hoverRingNode.style.display !== "none" &&
        hoverRingNode.getAttribute("d") === gangnamPath.getAttribute("d")
      );
      gangnamPath.dispatch("mouseleave");
      e1.stage.dispatch("keydown", { key: "Escape" });

      // P2-03 + P2-D: (1) 기본 1120x620 1단계 확대 파주시, (2) 경기만 + 8회 확대 + 좌9·상5 이동(8.628x) 극단 슬리버 파주시 모두 파주시 폴리곤 내부 엄격 정착!
      const ePaju = runEnv({ viewW: 1366 });
      await new Promise(r => setTimeout(r, 30));
      const clipHelper = new Function("geo", "st", "svg", `
        ${mapSrc.match(/function pipRing\([\s\S]*?function clippedPolysCentroid\([\s\S]*?\n  \}/)[0]}
        const r = svg.getBoundingClientRect();
        const sc = Math.min(r.width / 1000, r.height / 740);
        const vis = { minX: (1000 - r.width / sc) / 2, maxX: (1000 + r.width / sc) / 2, minY: (740 - r.height / sc) / 2, maxY: (740 + r.height / sc) / 2 };
        const wVis = { minX: (vis.minX - st.tx) / st.k, maxX: (vis.maxX - st.tx) / st.k, minY: (vis.minY - st.ty) / st.k, maxY: (vis.maxY - st.ty) / st.k };
        return clippedPolysCentroid(st.regionSvgGeom["4148000000"].polys, wVis);
      `);
      ePaju.zoomInBtn.dispatch("click");
      const pajuPath = ePaju.svg.querySelector('path[data-kb="4148000000"]');
      const pajuGeom = ePaju.win.__RE_STATE.regionSvgGeom["4148000000"];
      const ilsanGeom = ePaju.win.__RE_STATE.regionSvgGeom["4128500000"];
      const deogyangGeom = ePaju.win.__RE_STATE.regionSvgGeom["4128100000"];
      const clipCts1 = clipHelper(geoMain, ePaju.win.__RE_STATE, ePaju.svg);
      const pajuZoom1Ok = Boolean(pajuPath && clipCts1 && pipPolys(clipCts1[0], clipCts1[1], pajuGeom.polys) && !pipPolys(clipCts1[0], clipCts1[1], ilsanGeom.polys));
      // Exact Codex P2-D repro: 경기만 -> 8 zoom-ins -> 9 ArrowLeft -> 5 ArrowUp + 실제 focus 툴팁 좌표가 클리핑 내부 앵커 사용 검증!
      ePaju.scopeBtns[2].dispatch("click");
      for (let zi = 0; zi < 8; zi++) ePaju.zoomInBtn.dispatch("click");
      for (let li = 0; li < 9; li++) ePaju.stage.dispatch("keydown", { key: "ArrowLeft" });
      for (let ui = 0; ui < 5; ui++) ePaju.stage.dispatch("keydown", { key: "ArrowUp" });
      const clipCtsExtreme = clipHelper(geoMain, ePaju.win.__RE_STATE, ePaju.svg);
      const stPj = ePaju.win.__RE_STATE;
      pajuPath.dispatch("focus");
      const pjRect = ePaju.svg.getBoundingClientRect();
      const pjS = Math.min(pjRect.width / 1000, pjRect.height / 740);
      const pjOffX = (pjRect.width - 1000 * pjS) / 2, pjOffY = (pjRect.height - 740 * pjS) / 2;
      const expClipClientX = pjOffX + (clipCtsExtreme[0] * Number(stPj.k.toFixed(3)) + Number(stPj.tx.toFixed(2))) * pjS;
      const expClipClientY = pjOffY + (clipCtsExtreme[1] * Number(stPj.k.toFixed(3)) + Number(stPj.ty.toFixed(2))) * pjS;
      const rawUncClientX = pjOffX + (pajuGeom.anchor[0] * Number(stPj.k.toFixed(3)) + Number(stPj.tx.toFixed(2))) * pjS;
      const actTipL = parseFloat(ePaju.tip.style.left || "-999");
      const actTipT = parseFloat(ePaju.tip.style.top || "-999");
      const tipUsesClippedAnchor = !ePaju.tip.hidden && Math.abs(actTipL - Math.max(6, Math.min(pjRect.width - 230, expClipClientX + 10))) < 25 && Math.abs(actTipL - Math.max(6, rawUncClientX + 10)) > 20 && actTipT >= 6;
      const pajuExtremeOk = Boolean(clipCtsExtreme && pipPolys(clipCtsExtreme[0], clipCtsExtreme[1], pajuGeom.polys) && !pipPolys(clipCtsExtreme[0], clipCtsExtreme[1], deogyangGeom.polys) && tipUsesClippedAnchor);
      const p203PajuInsideOwnPoly = pajuZoom1Ok && pajuExtremeOk;

      // 4) P1-04 + P1-A: ALL 183/183 searched stations on 360px — 0 dot/label collisions, 0 off-screen focus + off-screen active focus migration!
      const e360 = runEnv({ viewW: 360 });
      await new Promise(r=>setTimeout(r,30));
      const st360 = e360.win.__RE_STATE;
      st360.layers.subway = true; st360.layers.bridges = true; st360.layers.landmarks = true;
      const svgR360 = e360.svg.getBoundingClientRect();
      const sc360 = Math.min(svgR360.width / 1000, svgR360.height / 740);
      const vis360 = { minX: (1000 - svgR360.width / sc360) / 2, maxX: (1000 + svgR360.width / sc360) / 2, minY: (740 - svgR360.height / sc360) / 2, maxY: (740 + svgR360.height / sc360) / 2 };
      let stShown = 0, stDotHits = 0, brDotHits = 0, offTab360 = 0, exclTab360 = 0, edgeClip360 = 0;
      for (const stName of stationsAll) {
        e360.si.value = stName; e360.si.dispatch("input");
        const opt = e360.sr.querySelector('[role="option"]');
        if (opt) opt.dispatch("click");
        const k = Number(st360.k.toFixed(3)), tx = Number(st360.tx.toFixed(2)), ty = Number(st360.ty.toFixed(2));
        const wVis = { minX: (vis360.minX - tx) / k, maxX: (vis360.maxX - tx) / k, minY: (vis360.minY - ty) / k, maxY: (vis360.maxY - ty) / k };
        // P2-02 (Round 6): 한강·랜드마크 라벨의 스테이지 가장자리 잘림 0건 검증!
        const hanN = e360.svg.querySelector(".re-river-name");
        if (hanN && hanN.style.display !== "none" && hanN.getAttribute("transform")) {
          const tr = parseTS(hanN.getAttribute("transform"));
          const rFs = 12 * tr.sx * k, rW = realTextW("한 강", rFs) * 1.16;
          const sx = tr.tx * k + tx, sy = tr.ty * k + ty + 3 * tr.sx * k;
          if (sx - rW / 2 < vis360.minX || sx + rW / 2 > vis360.maxX || sy - rFs * 0.9 < vis360.minY || sy + rFs * 0.25 > vis360.maxY) edgeClip360++;
        }
        for (const lg of e360.svg.querySelectorAll(".re-lm-group")) {
          if (lg.style.display === "none" || !lg.getAttribute("transform")) continue;
          const tr = parseTS(lg.getAttribute("transform"));
          const lbl = lg.querySelector(".re-lm-label");
          const fs = 12 * tr.sx * k, lw = realTextW(lbl ? lbl.textContent : "", fs);
          const sx = tr.tx * k + tx, sy = tr.ty * k + ty;
          const hw = Math.max(lw / 2, 7.2 * tr.sx * k);
          if (sx - hw < vis360.minX || sx + hw > vis360.maxX || sy - 13 * tr.sx * k - fs * 0.9 < vis360.minY || sy + 7.2 * tr.sx * k > vis360.maxY) edgeClip360++;
        }
        for (const p of e360.svg.querySelector("#re-g-regions").querySelectorAll("path.re-region-path")) {
          const g = st360.regionSvgGeom[p.getAttribute("data-kb")];
          const inV = g ? polysHitR(g.polys, wVis) : false;
          const tabOn = p.getAttribute("tabindex") === "0";
          if (tabOn && !inV) offTab360++;
          if (!tabOn && inV) exclTab360++;
        }
        const gSub = e360.svg.querySelector("#re-g-subway");
        const dots = gSub.querySelectorAll("circle.re-station-dot").filter(c => c.style.display !== "none").map(c => {
          const cx = Number(c.getAttribute("cx")) * k + tx, cy = Number(c.getAttribute("cy")) * k + ty;
          const r = Number(c.getAttribute("r")) * k + Number(c.getAttribute("stroke-width") || "1") * k * 0.5;
          return { x: cx - r, y: cy - r, w: r * 2, h: r * 2 };
        });
        const selL = gSub.querySelectorAll("text.re-station-label.is-selected").filter(t => t.style.display !== "none");
        if (selL.length === 1) {
          stShown++;
          const t = selL[0], tr = parseTS(t.getAttribute("transform"));
          const ox = Number(t.getAttribute("x") || 0), oy = Number(t.getAttribute("y") || 0);
          const anc = t.getAttribute("text-anchor") || "start";
          const fs = 12 * tr.sx * k, tw = realTextW(t.textContent, fs);
          const sx = (tr.tx + ox * tr.sx) * k + tx, sy = (tr.ty + oy * tr.sy) * k + ty;
          const bx = anc === "start" ? sx : anc === "end" ? sx - tw : sx - tw / 2;
          if (dots.some(d => rectsOverlap({ x: bx, y: sy - fs * 0.85, w: tw, h: fs }, d))) stDotHits++;
        }
        for (const b of e360.svg.querySelector("#re-g-bridges").querySelectorAll("[data-tier]")) {
          if (b.style.display === "none") continue;
          const t = b.querySelector("text"); if (!t) continue;
          const tr = parseTS(b.getAttribute("transform"));
          const ox = Number(t.getAttribute("x") || 0), oy = Number(t.getAttribute("y") || 0);
          const anc = t.getAttribute("text-anchor") || "middle";
          const fs = 12 * tr.sx * k, tw = realTextW(t.textContent, fs);
          const sx = (tr.tx + ox * tr.sx) * k + tx, sy = (tr.ty + oy * tr.sy) * k + ty;
          const bx = anc === "start" ? sx : anc === "end" ? sx - tw : sx - tw / 2;
          if (dots.some(d => rectsOverlap({ x: bx, y: sy - fs * 0.85, w: tw, h: fs }, d))) brDotHits++;
        }
      }
      // P1-A: 포커스된 강동구가 방향키 이동으로 화면 밖으로 나가면 즉시 포커스가 mapStage로 이전!
      const gdPath = e360.svg.querySelector('path[data-kb="1174000000"]');
      gdPath.focus();
      for (let i = 0; i < 35; i++) e360.stage.dispatch("keydown", { key: "ArrowRight", target: gdPath });
      const offscreenFocusMigrated = gdPath.getAttribute("tabindex") === "-1" && e360.doc.activeElement === e360.stage;

      // 5) P1-05 + P2-C + P2-D + P2-03(원위치 표시점 겹침 0건) + P1-D(미니맵 방향키·버튼): ALL 212/212 selected complexes
      let cxTotal = 0, cxSvgOk = 0, cxSelOk = 0, cxLblHits = 0, cxPinHits = 0, cxOrigDotHits = 0, dongOrigDotHits = 0;
      for (const det of Object.values(allDetails)) {
        for (const d of det.dongs || []) {
          for (const cx of d.complexes || []) {
            cxTotal++;
            await e360.win.openReRegionDrawer(det.kb_code, d.name, cx.name, null);
            const mmSvg = e360.doc.getElementById("re-drawer-minimap")?.querySelector("svg");
            if (!mmSvg) continue;
            cxSvgOk++;
            const gIn = mmSvg.children[1];
            const gAnchorsNode = gIn.children[gIn.children.length - 3];
            const gDongLblNode = gIn.children[gIn.children.length - 4];
            const origDots = (gAnchorsNode ? gAnchorsNode.children.filter(c => c.tagName === "circle") : []).map(c => {
              const cx0 = parseFloat(c.getAttribute("cx") || "0"), cy0 = parseFloat(c.getAttribute("cy") || "0"), r0 = parseFloat(c.getAttribute("r") || "1.8");
              return { x: cx0 - r0, y: cy0 - r0, w: r0 * 2, h: r0 * 2 };
            });
            const pins = gIn.children[gIn.children.length - 2].children.map(g => {
              const tr = parseTS(g.getAttribute("transform"));
              const r = parseFloat(g.children[0]?.getAttribute("r") || "5.8");
              return { x: tr.tx - r, y: tr.ty - r, w: r * 2, h: r * 2 };
            });
            const lblNodes = gIn.children[gIn.children.length - 1].children.filter(c => c.tagName === "text");
            if (lblNodes.some(t => t.classList.contains("is-selected"))) cxSelOk++;
            const boxes = lblNodes.map(t => {
              const tr = parseTS(t.getAttribute("transform"));
              const fs = 12 * tr.sx, tw = realTextW(t.textContent, fs);
              return { x: tr.tx - tw / 2, y: tr.ty - fs * 0.85, w: tw, h: fs };
            });
            for (let i = 0; i < boxes.length; i++) {
              for (let j = i + 1; j < boxes.length; j++) if (rectsOverlap(boxes[i], boxes[j])) cxLblHits++;
              for (const pb of pins) if (rectsOverlap(boxes[i], pb)) cxPinHits++;
              for (const od of origDots) if (rectsOverlap(boxes[i], od)) cxOrigDotHits++;
            }
            const dongLblNodes = gDongLblNode ? gDongLblNode.children.filter(c => c.tagName === "text") : [];
            for (const dt of dongLblNodes) {
              const tr = parseTS(dt.getAttribute("transform"));
              const fs = 12 * tr.sx, tw = realTextW(dt.textContent, fs);
              const db = { x: tr.tx - tw / 2, y: tr.ty - fs * 0.85, w: tw, h: fs };
              for (const od of origDots) if (rectsOverlap(db, od)) dongOrigDotHits++;
            }
          }
        }
      }
      // P2-03 + P2-04 (Round 7 변이 검출): 큰글자(data-font="large") + 확대(1~4회) + 상/좌 패닝 미니맵에서 원위치 표시점 글리프 겹침 0건!
      let largeZoomOrigDotHits = 0;
      e360.toggleFontAttr("large");
      for (const kb of ["1165000000", "1168000000", "1171000000", "1135000000", "1117000000", "1144000000"]) {
        await e360.win.openReRegionDrawer(kb, null, null, null);
        const mmB = e360.doc.getElementById("re-drawer-minimap");
        const zInB = mmB.querySelector('[aria-label="동 지도 확대"]');
        const panUB = mmB.querySelector('[aria-label="동 지도 위로 이동"]');
        const panLB = mmB.querySelector('[aria-label="동 지도 왼쪽으로 이동"]');
        for (let z = 0; z < 5; z++) {
          if (z > 0 && zInB) zInB.dispatch("click");
          for (const pstep of [0, 1, 2]) {
            if (pstep === 1 && panUB) panUB.dispatch("click");
            if (pstep === 2 && panLB) panLB.dispatch("click");
            const ms = mmB.querySelector("svg");
            if (!ms) continue;
            const gIn = ms.children[1];
            const trG = parseTS(gIn.getAttribute("transform"));
            const mmK = trG.sx, mmTx = trG.tx, mmTy = trG.ty;
            const gAnc = gIn.children[gIn.children.length - 3];
            const gDl = gIn.children[gIn.children.length - 4];
            const gCl = gIn.children[gIn.children.length - 1];
            const dots = (gAnc ? gAnc.children.filter(c => c.tagName === "circle") : []).map(c => {
              const x = parseFloat(c.getAttribute("cx")) * mmK + mmTx;
              const y = parseFloat(c.getAttribute("cy")) * mmK + mmTy;
              const r = parseFloat(c.getAttribute("r") || "1.8") * mmK + 0.5;
              return { x: x - r, y: y - r, w: r * 2, h: r * 2 };
            });
            for (const t of [...(gCl ? gCl.children : []), ...(gDl ? gDl.children : [])].filter(c => c.tagName === "text")) {
              const tr = parseTS(t.getAttribute("transform"));
              const fs = 12 * tr.sx * mmK;
              let tw = 0;
              for (const ch of String(t.textContent || "")) tw += ch.charCodeAt(0) > 0x2e80 ? fs * 1.04 : ch === " " ? fs * 0.34 : fs * 0.68;
              const sx = tr.tx * mmK + mmTx, sy = tr.ty * mmK + mmTy;
              const bx = { x: sx - tw / 2, y: sy - fs * 0.92, w: tw, h: fs * 1.15 };
              if (dots.some(d => rectsOverlap(bx, d))) largeZoomOrigDotHits++;
            }
          }
        }
      }
      e360.toggleFontAttr(null);

      // P2-D + P1-D minimap: 종로구 5배 확대 후 경희궁 자이 선택 → 5배 유지 + 핀 가시(tabindex="0") + 방향키/버튼 이동!
      await e1.win.openReRegionDrawer("1111000000", null, null, null);
      const mmBoxJ = e1.doc.getElementById("re-drawer-minimap");
      const mmZoomIn = mmBoxJ.querySelector('[aria-label="동 지도 확대"]');
      for (let i = 0; i < 6; i++) mmZoomIn.dispatch("click");
      const kBeforePick = e1.win.__RE_STATE.mmView.k;
      const txBeforeMmKey = e1.win.__RE_STATE.mmView.tx;
      mmBoxJ.dispatch("keydown", { key: "ArrowRight", target: mmBoxJ });
      const mmArrowMoved = e1.win.__RE_STATE.mmView.tx < txBeforeMmKey;
      const txBeforeMmBtn = e1.win.__RE_STATE.mmView.tx;
      mmBoxJ.querySelector('[aria-label="동 지도 왼쪽으로 이동"]').dispatch("click");
      const mmPanBtnMoved = e1.win.__RE_STATE.mmView.tx > txBeforeMmBtn;
      await e1.win.openReRegionDrawer("1111000000", null, null, null);
      const mmBoxJ2 = e1.doc.getElementById("re-drawer-minimap");
      for (let i = 0; i < 6; i++) mmBoxJ2.querySelector('[aria-label="동 지도 확대"]').dispatch("click");
      const jDet = allDetails["1111000000"];
      const khgDong = jDet.dongs.find(d => d.complexes.some(c => c.name.includes("경희궁")));
      const khgCx = khgDong.complexes.find(c => c.name.includes("경희궁"));
      const khgTab = e1.doc.getElementById("re-drawer-dong-tabs").querySelector(`.re-dong-tab[data-dong="${khgDong.name}"]`);
      khgTab.dispatch("click");
      const khgPin = e1.doc.getElementById("re-drawer-minimap").querySelector(`[data-pin-complex="${khgCx.name}"]`);
      const p2dOk = (kBeforePick >= 4.9 && e1.win.__RE_STATE.mmView.k >= 4.9 && khgPin && khgPin.getAttribute("tabindex") === "0");

      // P1-01 (Round 5+6 변이 내성): 360px 노원구 5배 확대 후 상계1동 Enter 시 분리(detached) 노드 잔류 불가 — DOM에 연결된 가시 대표 핀으로 실제 복귀!
      await e360.win.openReRegionDrawer("1135000000", null, null, null);
      const mmBoxN = e360.doc.getElementById("re-drawer-minimap");
      for (let i = 0; i < 6; i++) mmBoxN.querySelector('[aria-label="동 지도 확대"]').dispatch("click");
      for (let i = 0; i < 7; i++) mmBoxN.querySelector('[aria-label="동 지도 위로 이동"]').dispatch("click");
      for (let i = 0; i < 2; i++) mmBoxN.querySelector('[aria-label="동 지도 왼쪽으로 이동"]').dispatch("click");
      const sg1 = mmBoxN.querySelector('[data-admin-dong="상계1동"]');
      if (sg1) { sg1.focus(); sg1.dispatch("keydown", { key: "Enter" }); }
      const aeAfterSg1 = e360.doc.activeElement;
      const p101FocusVisible = Boolean(
        sg1 && aeAfterSg1 && aeAfterSg1 !== sg1 && aeAfterSg1.isConnected &&
        mmBoxN.contains(aeAfterSg1) &&
        aeAfterSg1.getAttribute("data-pin-complex") &&
        aeAfterSg1.getAttribute("tabindex") === "0" &&
        aeAfterSg1.getAttribute("aria-hidden") === null
      );

      // 실시간 커서 추적·즉시 전환·가장자리 반전·키보드 포커스 복원 + 단독 mapCleanup(타이머·리스너 0건)!
      let tipCursorFollowSuiteOk = false, mapCleanupClearedTip = false, mapCleanupAllListenersZero = false;
      {
        let nowMs = 1000, nextTid = 1;
        const tq = new Map();
        const fakeSetTimeout = (fn, ms) => { const id = nextTid++; tq.set(id, { fn, due: nowMs + (ms || 0) }); return id; };
        const fakeClearTimeout = (id) => { tq.delete(id); };
        const advanceMs = (delta) => {
          const target = nowMs + delta;
          while (true) {
            let bestId = null, bestDue = target + 1;
            for (const [id, item] of tq.entries()) {
              if (item.due <= target && item.due < bestDue) { bestDue = item.due; bestId = id; }
            }
            if (bestId === null) break;
            const item = tq.get(bestId);
            tq.delete(bestId);
            nowMs = Math.max(nowMs, item.due);
            item.fn();
          }
          nowMs = target;
        };
        const FakeDate = class extends Date { static now() { return nowMs; } };
        const cWinL = new Map(), cDocL = new Map();
        let cDocRef = null;
        const cStageW = 334, cStageH = 430;
        const cMk = (t, id="") => {
          const o = {
            tagName: t, id, attrs: id ? { id } : {}, children: [], parentNode: null, textContent: "", _ih: "", style: {}, hidden: false, listeners: new Map(), _c: new Set(),
            classList: { add(...a){a.forEach(x=>o._c.add(x));}, remove(...a){a.forEach(x=>o._c.delete(x));}, toggle(x,f){const on=f===undefined?!o._c.has(x):Boolean(f); on?o._c.add(x):o._c.delete(x); return on;}, contains:x=>o._c.has(x) },
            get innerHTML(){ return o._ih; }, set innerHTML(v){ o._ih = String(v); o.children = []; },
            setAttribute(k,v){ o.attrs[k]=String(v); if(k==="id") o.id=String(v); if(k==="class") o._c=new Set(String(v).split(/\s+/).filter(Boolean)); },
            getAttribute(k){ return k in o.attrs ? o.attrs[k] : null; }, hasAttribute(k){ return k in o.attrs; }, removeAttribute(k){ delete o.attrs[k]; },
            appendChild(c){ c.parentNode=o; o.children.push(c); return c; }, remove(){ if(o.parentNode) o.parentNode.children=o.parentNode.children.filter(x=>x!==o); },
            focus(){ if(cDocRef) cDocRef.activeElement=o; }, contains(x){ let c=x; while(c){ if(c===o) return true; c=c.parentNode; } return false; }, closest(){ return null; },
            addEventListener(ev,f){ if(!o.listeners.has(ev)) o.listeners.set(ev,new Set()); o.listeners.get(ev).add(f); }, removeEventListener(ev,f){ o.listeners.get(ev)?.delete(f); },
            dispatch(ev,e={}){ e.target=e.target||o; e.preventDefault=()=>{}; e.stopPropagation=()=>{}; const nb=(ev==="mouseenter"||ev==="mouseleave"||ev==="focus"||ev==="blur"); let cur=o; while(cur){ for(const f of Array.from(cur.listeners.get(ev)||[])) f(e); cur=nb?null:cur.parentNode; } },
            querySelectorAll(s){ const out=[]; const w=n=>{ for(const c of n.children){ if((s.startsWith("#")&&c.id===s.slice(1))||(s.includes('data-kb="')&&c.getAttribute("data-kb")===s.match(/data-kb="([^"]+)"/)[1])||(s==="path.re-region-path"&&c.tagName==="path"&&c._c.has("re-region-path"))||(s===".re-lm-group"&&c._c.has("re-lm-group"))) out.push(c); w(c); } }; w(o); return out; },
            querySelector(s){ return o.querySelectorAll(s)[0]||null; },
            getBoundingClientRect(){ return o.id==="re-map-tooltip" ? {left:0,top:0,width:235,height:118} : {left:0,top:0,width:cStageW,height:cStageH}; },
            get offsetWidth(){ return o.getBoundingClientRect().width; }, get offsetHeight(){ return o.getBoundingClientRect().height; },
          };
          return o;
        };
        const cRoot=cMk("html"), cBody=cMk("body"); cBody.setAttribute("data-static-build","1"); cRoot.appendChild(cBody);
        const cStage=cMk("div","re-map-stage"), cSvg=cMk("svg","re-map-svg"), cTip=cMk("div","re-map-tooltip"), cWh=cMk("div","re-map-wheel-hint");
        cSvg.setAttribute("viewBox","0 0 1000 740"); cTip.hidden=true; cWh.hidden=true; cStage.appendChild(cSvg); cStage.appendChild(cTip); cStage.appendChild(cWh); cBody.appendChild(cStage);
        const cDoc={ readyState:"complete", documentElement:cRoot, body:cBody, activeElement:cBody, getElementById:id=>cRoot.querySelector("#"+id), querySelectorAll:s=>cRoot.querySelectorAll(s), querySelector:s=>cRoot.querySelector(s), createElement:t=>cMk(t), createElementNS:(ns,t)=>cMk(t), addEventListener:(t,f)=>{if(!cDocL.has(t))cDocL.set(t,new Set());cDocL.get(t).add(f);}, removeEventListener:(t,f)=>{cDocL.get(t)?.delete(f);} };
        cDocRef = cDoc;
        let cRoDisconnected = false, cMoDisconnected = false;
        const cMqL = new Map();
        const cMqObj = {
          matches: true,
          addEventListener(t, f){ if (!cMqL.has(t)) cMqL.set(t, new Set()); cMqL.get(t).add(f); },
          removeEventListener(t, f){ cMqL.get(t)?.delete(f); },
        };
        const cWin={ innerWidth:360, innerHeight:800, location:{search:""}, addEventListener:(t,f)=>{if(!cWinL.has(t))cWinL.set(t,new Set());cWinL.get(t).add(f);}, removeEventListener:(t,f)=>{cWinL.get(t)?.delete(f);}, dispatchEvent(){}, matchMedia:()=>cMqObj };
        const cFetch=async(u)=>{ if(u.includes("capital_re.json")) return {ok:true,status:200,json:async()=>geoMain}; if(u.includes("/api/re/regions.json")) return {ok:true,status:200,json:async()=>regionsIdx}; return {ok:false,status:404}; };
        vm.runInNewContext(mapSrc, { window:cWin, document:cDoc, fetch:cFetch, console, CustomEvent:class{}, AbortController, URLSearchParams, Map, Set, Number, Math, String, Array, Object, Boolean, Error, Int32Array, Date:FakeDate, MutationObserver:class{observe(){}disconnect(){ cMoDisconnected = true; }}, ResizeObserver:class{observe(){}disconnect(){ cRoDisconnected = true; }}, setTimeout:fakeSetTimeout, clearTimeout:fakeClearTimeout });
        await new Promise(r=>setTimeout(r,20));
        const ysC = cSvg.querySelector('path[data-kb="1117000000"]');
        const djC = cSvg.querySelector('path[data-kb="1159000000"]');
        const ydC = cSvg.querySelector('path[data-kb="1156000000"]');
        const gpC = cSvg.querySelector('path[data-kb="4157000000"]');
        const gnC = cSvg.querySelector('path[data-kb="1168000000"]');
        const scC = cSvg.querySelector('path[data-kb="1165000000"]');

        // 1) 실시간 커서 추적: 마우스 이동 시 좌표 즉시 갱신 + 우하단 경계에서 자동 좌상단 반전 클램핑!
        ysC.dispatch("mouseenter", { clientX: 20, clientY: 80 });
        const x1 = parseFloat(cTip.style.left), y1 = parseFloat(cTip.style.top);
        ysC.dispatch("mousemove", { clientX: 45, clientY: 115 });
        const x2 = parseFloat(cTip.style.left), y2 = parseFloat(cTip.style.top);
        // 우하단 모서리 근접 시 좌상단 자동 반전으로 스테이지 내부 엄격 클램핑!
        ysC.dispatch("mousemove", { clientX: 320, clientY: 410 });
        const xEdge = parseFloat(cTip.style.left), yEdge = parseFloat(cTip.style.top);
        const followAndClampOk = !cTip.hidden && cTip.classList.contains("is-following") &&
          Math.abs(x2 - (x1 + 25)) < 1.5 && Math.abs(y2 - (y1 + 35)) < 1.5 &&
          xEdge >= 6 && xEdge + 235 <= cStageW - 5.5 && yEdge >= 6 && yEdge + 118 <= cStageH - 5.5;

        // 2) 인접 구 이동 시 0ms 즉시 전환(용산→동작→영등포) + 호버 링 동기화!
        djC.dispatch("mouseenter", { clientX: 120, clientY: 150 });
        const swDj = !cTip.hidden && cTip.innerHTML.includes("동작구") && !cTip.innerHTML.includes("용산구");
        ydC.dispatch("mouseenter", { clientX: 100, clientY: 140 });
        const swYd = !cTip.hidden && cTip.innerHTML.includes("영등포구") && !cTip.innerHTML.includes("동작구");
        const instantMultiSwitchOk = swDj && swYd;

        // 3) 공백 이탈·스테이지 이탈 시 35ms 후 깔끔 숨김 + 드래그 시작 시 즉시 숨김!
        ydC.dispatch("mouseleave");
        advanceMs(40);
        const leaveHidOk = cTip.hidden === true;
        gpC.dispatch("mouseenter", { clientX: 48, clientY: 169 });
        cStage.dispatch("mouseleave");
        advanceMs(40);
        const stageLeaveHidOk = cTip.hidden === true;

        // 4) 키보드 포커스 유지 중 타 지역(서초구) 호버 후 이탈 시 강남구 포커스 고정 툴팁·aria-describedby 복구!
        let focusRestoreOk = true;
        gnC.dispatch("focus");
        scC.dispatch("mouseenter", { clientX: 90, clientY: 90 });
        scC.dispatch("mouseleave", { clientX: 90, clientY: 90 });
        advanceMs(40);
        if (cTip.hidden || !cTip.innerHTML.includes("강남구") || cTip.innerHTML.includes("서초구") || cTip.classList.contains("is-following") || gnC.getAttribute("aria-describedby") !== "re-map-tooltip" || scC.getAttribute("aria-describedby") !== "re-reg-desc-1165000000") {
          focusRestoreOk = false;
        }
        gnC.dispatch("blur"); advanceMs(45);

        tipCursorFollowSuiteOk = followAndClampOk && instantMultiSwitchOk && leaveHidOk && stageLeaveHidOk && focusRestoreOk;

        // P2: 단독 mapCleanup() 시 활성 툴팁·휠 안내·활성 타이머(wheelHintTimer·dragResetTimer·tipHideTimer 모두 tq.size===0)·window 6종·matchMedia·MO·RO·stage/svg/doc/경로/랜드마크 전수 제거 검증!
        gpC.dispatch("mouseenter", { clientX: 48, clientY: 169 });
        gpC.dispatch("mouseleave");
        const hideTidBeforeEsc = tq.size;
        (cDocL.get("keydown") || []).forEach(f => f({ key: "Escape" }));
        const hideTidAfterEsc = tq.size;
        cSvg.dispatch("wheel", { ctrlKey: false, metaKey: false, deltaY: 100 });
        const whShownBefore = !cWh.hidden && cWh.classList.contains("is-show");
        cSvg.dispatch("pointerdown", { button: 0, pointerId: 7, clientX: 100, clientY: 100 });
        (cWinL.get("pointermove") || []).forEach(f => f({ pointerId: 7, clientX: 130, clientY: 120 }));
        (cWinL.get("pointerup") || []).forEach(f => f({ pointerId: 7, clientX: 130, clientY: 120 }));
        const txPreClean = cWin.__RE_STATE.tx;
        cStage.dispatch("keydown", { key: "ArrowRight" });
        const stageKeyWorkedBefore = cWin.__RE_STATE.tx < txPreClean;
        gpC.dispatch("mouseenter", { clientX: 48, clientY: 169 });
        const gpDescBefore = gpC.getAttribute("aria-describedby");
        gpC.dispatch("mouseleave");
        const timersBeforeClean = tq.size;
        const docKeyBefore = cDocL.get("keydown")?.size || 0;
        const mqBeforeClean = cMqL.get("change")?.size || 0;
        cWin.__RE_STATE.mapCleanup();
        const timersAfterClean = tq.size;
        const mqAfterClean = Array.from(cMqL.values()).reduce((a, s) => a + s.size, 0);
        mapCleanupClearedTip = hideTidBeforeEsc >= 1 && hideTidAfterEsc === 0 && cTip.hidden === true && gpDescBefore === "re-map-tooltip" && gpC.getAttribute("aria-describedby") === "re-reg-desc-4157000000" && whShownBefore && cWh.hidden === true && !cWh.classList.contains("is-show") && timersBeforeClean >= 3 && timersAfterClean === 0;
        const txAfterClean = cWin.__RE_STATE.tx, kAfterClean = cWin.__RE_STATE.k;
        cStage.dispatch("keydown", { key: "ArrowRight" });
        cStage.dispatch("keydown", { key: "+" });
        advanceMs(60000);
        const stageKeyDeadAfter = stageKeyWorkedBefore && cWin.__RE_STATE.tx === txAfterClean && cWin.__RE_STATE.k === kAfterClean && cWh.hidden === true && !cWh.classList.contains("is-show");
        const allPathsC = cSvg.querySelectorAll("path.re-region-path");
        const allLmsC = cSvg.querySelectorAll(".re-lm-group");
        const pathEvs = ["mouseenter", "mousemove", "mouseleave", "focus", "blur", "click", "keydown"];
        const remPathListeners = allPathsC.reduce((acc, p) => acc + pathEvs.reduce((a, ev) => a + (p.listeners.get(ev)?.size || 0), 0), 0);
        const remLmListeners = allLmsC.reduce((acc, lg) => acc + (lg.listeners.get("click")?.size || 0) + (lg.listeners.get("keydown")?.size || 0), 0);
        const docKeyAfter = cDocL.get("keydown")?.size || 0;
        const remWinAll = Array.from(cWinL.values()).reduce((a, s) => a + s.size, 0);
        const remStageSvgListeners = (cSvg.listeners.get("mousemove")?.size || 0) + (cSvg.listeners.get("pointerdown")?.size || 0) + (cSvg.listeners.get("dblclick")?.size || 0) + (cSvg.listeners.get("wheel")?.size || 0) + (cStage.listeners.get("mousemove")?.size || 0) + (cStage.listeners.get("mouseleave")?.size || 0) + (cStage.listeners.get("keydown")?.size || 0) + (cTip.listeners.get("mouseenter")?.size || 0) + (cTip.listeners.get("mouseleave")?.size || 0) + remWinAll;
        gpC.dispatch("mouseenter", { clientX: 48, clientY: 169 });
        gpC.dispatch("focus");
        mapCleanupAllListenersZero = allPathsC.length === 67 && remPathListeners === 0 && remLmListeners === 0 && remStageSvgListeners === 0 && docKeyAfter === docKeyBefore - 1 && cRoDisconnected && cMoDisconnected && mqBeforeClean === 1 && mqAfterClean === 0 && stageKeyDeadAfter && cTip.hidden === true;
      }

      // 경기 42시·구 행정동 분할(분당 22동·화성 29동) + 드로어 스크롤 잠금(re-drawer-locked) + 경기 동 재시도 검증!
      await e1.win.openReRegionDrawer("4113500000", null, null, null);
      const drawerLockedOpen = e1.doc.documentElement.classList.contains("re-drawer-locked") && e1.doc.body.classList.contains("re-drawer-locked");
      const bundangMm = e1.doc.getElementById("re-drawer-minimap");
      const bundangDongCnt = bundangMm ? bundangMm.querySelectorAll("path.re-dong-poly[data-admin-dong]").length : 0;
      const bundangHasRivers = Boolean(bundangMm && bundangMm.querySelector(".re-mm-rivers"));
      const bundangHasSubway = Boolean(bundangMm && bundangMm.querySelector(".re-mm-subway"));
      const bundangHasStatus = Boolean(bundangMm && bundangMm.querySelector(".re-mm-status"));
      await e1.win.openReRegionDrawer("4159000000", null, null, null);
      const hwaseongDongCnt = e1.doc.getElementById("re-drawer-minimap")?.querySelectorAll("path.re-dong-poly[data-admin-dong]").length || 0;
      e1.win.closeReRegionDrawer();
      const drawerUnlockedClose = !e1.doc.documentElement.classList.contains("re-drawer-locked") && !e1.doc.body.classList.contains("re-drawer-locked");
      const ggDongAndLockOk = drawerLockedOpen && drawerUnlockedClose && bundangDongCnt === 22 && bundangHasRivers && bundangHasSubway && bundangHasStatus && hwaseongDongCnt === 29;

      // P1-03: 행정 접미사(동·읍·면) 보존 — 평택 고덕면≠고덕동, 남양주 별내면≠별내동!
      await e1.win.openReRegionDrawer("4122000000", null, null, null);
      const godeokMyeon = e1.doc.getElementById("re-drawer-minimap")?.querySelector('path[data-admin-dong="고덕면"]');
      const godeokDong = e1.doc.getElementById("re-drawer-minimap")?.querySelector('path[data-admin-dong="고덕동"]');
      await e1.win.openReRegionDrawer("4136000000", null, null, null);
      const byeollaeMyeon = e1.doc.getElementById("re-drawer-minimap")?.querySelector('path[data-admin-dong="별내면"]');
      const byeollaeDong = e1.doc.getElementById("re-drawer-minimap")?.querySelector('path[data-admin-dong="별내동"]');
      const p103SuffixDistinctionOk = Boolean(
        godeokMyeon && !godeokMyeon.classList.contains("has-data") &&
        godeokDong && godeokDong.classList.contains("has-data") &&
        byeollaeMyeon && !byeollaeMyeon.classList.contains("has-data") &&
        byeollaeDong && byeollaeDong.classList.contains("has-data")
      );

      // P1-05 + P2-B + P2-E + R5 + R6: 전 212/212 선택 상태 × 253/253 역 마커 × 3개 폭(509/330/315px) 실렌더 CSS/SVG 반경·선폭(앵커점/원위치선/가격지시선 포함) 0겹침 + 경기 82/82 + 2호선 폐합·시청역 1개 + Enter/Space + 데스크탑/모바일 청담/광화문/일산/창신 가시성 + 경계보정!
      await e1.win.openReRegionDrawer("4111100000", null, null, null);
      const janganSubLines = e1.doc.getElementById("re-drawer-minimap")?.querySelectorAll("path.re-mm-sub-line") || [];
      const janganHasLine1 = janganSubLines.some(p => p.getAttribute("stroke") === "#0052A4" && /^M[\d.-]+,[\d.-]+L/.test(p.getAttribute("d") || ""));
      const stNormSwPx = parseFloat((cssSrc.match(/\.re-mm-station-dot\s*\{[^}]*stroke-width:\s*([\d.]+)px/) || [])[1] || "99");
      const stFocusSwPx = parseFloat((cssSrc.match(/\.re-mm-station-dot\.is-peek\s*\{[^}]*stroke-width:\s*([\d.]+)px/) || [])[1] || "99");
      const invPxDesk = 1 / Math.min(509 / 480, 256 / 256);
      const invPxDesk509 = 1 / Math.min(509 / 480, 256 / 256);
      const invPxMob330 = 1 / Math.min(330 / 480, 256 / 256);
      const invPxMob315 = 1 / Math.min(315 / 480, 256 / 256);
      const segPtDistMm = (ax, ay, bx, by, px_, py_) => {
        const vx = bx - ax, vy = by - ay, d2 = vx * vx + vy * vy;
        const t = d2 < 1e-12 ? 0 : Math.max(0, Math.min(1, ((px_ - ax) * vx + (py_ - ay) * vy) / d2));
        return Math.hypot(px_ - (ax + t * vx), py_ - (ay + t * vy));
      };
      let all253DotsCount = 0, all253DotsBlocked = 0, all253AnchorsBlocked = 0, all253CalloutsBlocked = 0, ggRenderedHomeOk = 0, ggRenderedTot = 0, jungguL2CityHall = 0, jungguL2Closed = false, all212SelTested = 0;
      let totalLeaders509 = 0, totalLeaders330 = 0, totalLeaders315 = 0;
      let selLabels509 = 0, selLabels330 = 0, selLabels315 = 0;
      const parseRenderedRings = (dStr) => {
        const rs = [];
        for (const seg of String(dStr || "").split("Z")) {
          const pts = [];
          for (const m of seg.matchAll(/[ML](-?[\d.]+),(-?[\d.]+)/g)) pts.push([parseFloat(m[1]), parseFloat(m[2])]);
          if (pts.length >= 3) { pts.push(pts[0]); rs.push(pts); }
        }
        return rs;
      };
      const e509 = runEnv({ viewW: 1366, mmWidth: 509, mmHeight: 256 });
      const eMobMm = runEnv({ viewW: 360, mmWidth: 330, mmHeight: 256 });
      const e315 = runEnv({ viewW: 360, mmWidth: 315, mmHeight: 256 });
      await new Promise(r => setTimeout(r, 25));
      const sweepWidthCheck = (mmBox, invPxW) => {
        const dotsW = mmBox?.querySelectorAll("circle.re-mm-station-dot") || [];
        const pinsW = mmBox?.querySelectorAll("[data-pin-complex]") || [];
        const svgW = mmBox?.querySelector("svg");
        const gInW = svgW ? svgW.children.find(c => c.tagName === "g") : null;
        const gAncW = gInW ? gInW.children[gInW.children.length - 3] : null;
        const gCalW = gInW ? gInW.children[gInW.children.length - 1] : null;
        const ancDotsW = gAncW ? gAncW.children.filter(c => c.tagName === "circle") : [];
        const ancLinesW = gAncW ? gAncW.children.filter(c => c.tagName === "line") : [];
        const calLinesW = gCalW ? gCalW.children.filter(c => c.tagName === "line") : [];
        const selLblsW = (mmBox?.querySelectorAll("text.re-mm-cx-lbl.is-selected") || []).length;
        const stHalf = (stFocusSwPx / 2) * invPxW;
        for (const d of dotsW) {
          const dcx = parseFloat(d.getAttribute("cx") || "NaN"), dcy = parseFloat(d.getAttribute("cy") || "NaN"), dr = parseFloat(d.getAttribute("r") || "0");
          if (!Number.isFinite(dcx) || !Number.isFinite(dcy) || dr <= 0) { all253DotsBlocked++; continue; }
          const stR = dr + stHalf;
          for (const p of pinsW) {
            const trP = parseTS(p.getAttribute("transform"));
            const pCirc = p.children[0];
            const pR = parseFloat(pCirc?.getAttribute("r") || "99") + parseFloat(pCirc?.getAttribute("stroke-width") || "99") / 2;
            if (Math.hypot(dcx - trP.tx, dcy - trP.ty) <= pR + stR) all253DotsBlocked++;
          }
          for (const ad of ancDotsW) {
            const ax = parseFloat(ad.getAttribute("cx") || "0"), ay = parseFloat(ad.getAttribute("cy") || "0"), ar = parseFloat(ad.getAttribute("r") || "0");
            if (Math.hypot(dcx - ax, dcy - ay) <= ar + stR) all253AnchorsBlocked++;
          }
          for (const al of ancLinesW) {
            const alHalf = parseFloat(al.getAttribute("stroke-width") || "99") / 2;
            const dL = segPtDistMm(parseFloat(al.getAttribute("x1") || "0"), parseFloat(al.getAttribute("y1") || "0"), parseFloat(al.getAttribute("x2") || "0"), parseFloat(al.getAttribute("y2") || "0"), dcx, dcy);
            if (dL <= alHalf + stR) all253AnchorsBlocked++;
          }
          for (const cl of calLinesW) {
            const clHalf = parseFloat(cl.getAttribute("stroke-width") || "99") / 2;
            const dC = segPtDistMm(parseFloat(cl.getAttribute("x1") || "0"), parseFloat(cl.getAttribute("y1") || "0"), parseFloat(cl.getAttribute("x2") || "0"), parseFloat(cl.getAttribute("y2") || "0"), dcx, dcy);
            if (dC <= clHalf + stR) all253CalloutsBlocked++;
          }
        }
        return { dotsW, pinsW, leaders: calLinesW.length, selLbls: selLblsW };
      };
      // R7-P2-F: 전 212개 단지 선택 상태를 509px · 330px · 315px 3개 폭 전수 검사(총 636개 상태 · 지시선 양수 개수 강제)!
      for (const detAll of Object.values(allDetails)) {
        const cxsAll = (detAll.dongs || []).flatMap(d => (d.complexes || []).map(c => ({ d: d.name, c })));
        for (let sti = 0; sti < cxsAll.length; sti++) {
          all212SelTested++;
          await e509.win.openReRegionDrawer(detAll.kb_code, cxsAll[sti].d, cxsAll[sti].c.name, null);
          const mm509 = e509.doc.getElementById("re-drawer-minimap");
          const s509 = sweepWidthCheck(mm509, invPxDesk509);
          totalLeaders509 += s509.leaders;
          selLabels509 += s509.selLbls;
          if (sti === 0) all253DotsCount += s509.dotsW.length;
          if (sti === 0 && detAll.kb_code === "1114000000") {
            jungguL2CityHall = s509.dotsW.filter(d => (d.getAttribute("aria-label") || "").includes("2호선 시청역")).length;
            const l2Path = (mm509?.querySelectorAll("path.re-mm-sub-line") || []).find(p => p.getAttribute("stroke") === "#00A84D");
            const l2Pts = l2Path ? Array.from((l2Path.getAttribute("d") || "").matchAll(/[ML](-?[\d.]+),(-?[\d.]+)/g)).map(m => [parseFloat(m[1]), parseFloat(m[2])]) : [];
            jungguL2Closed = l2Pts.length >= 20 && Math.abs(l2Pts[0][0] - l2Pts[l2Pts.length - 1][0]) < 0.02 && Math.abs(l2Pts[0][1] - l2Pts[l2Pts.length - 1][1]) < 0.02;
          }
          await eMobMm.win.openReRegionDrawer(detAll.kb_code, cxsAll[sti].d, cxsAll[sti].c.name, null);
          const s330 = sweepWidthCheck(eMobMm.doc.getElementById("re-drawer-minimap"), invPxMob330);
          totalLeaders330 += s330.leaders;
          selLabels330 += s330.selLbls;

          await e315.win.openReRegionDrawer(detAll.kb_code, cxsAll[sti].d, cxsAll[sti].c.name, null);
          const s315 = sweepWidthCheck(e315.doc.getElementById("re-drawer-minimap"), invPxMob315);
          totalLeaders315 += s315.leaders;
          selLabels315 += s315.selLbls;

          if (sti === 0 && detAll.kb_code.startsWith("41")) {
            const dPathsA = (mm509?.querySelectorAll("path.re-dong-poly[data-admin-dong]") || []).map(p => ({ nm: p.getAttribute("data-admin-dong"), rings: parseRenderedRings(p.getAttribute("d")) }));
            const ggRawList = gyeonggiDongs.by_gu[detAll.kb_code] || [];
            for (const dong of detAll.dongs || []) {
              for (const cx of dong.complexes || []) {
                ggRenderedTot++;
                const rawH = ggRawList.find(dp => pipPolys(cx.lon, cx.lat, dp.polys));
                const pinNode = s509.pinsW.find(p => p.getAttribute("data-pin-complex") === cx.name);
                const trP = pinNode ? parseTS(pinNode.getAttribute("transform")) : null;
                const renH = trP && dPathsA.find(dp => pipPolys(trP.tx, trP.ty, dp.rings));
                if (rawH && renH && renH.nm === rawH.name) ggRenderedHomeOk++;
              }
            }
          }
        }
      }
      // 경계 미세보정(initial boundary nudge) 변이 검출: 이천 롯데캐슬 좌표를 .toFixed(2) 반올림 시 창전동으로 넘어가는 경계점(127.448301, 37.277632)에 배치 → 보정 로직이 중리동 내부에 유지!
      const ichShard = Object.keys(allDetails).find(k => k === "4150000000");
      const ichClone = JSON.parse(JSON.stringify(allDetails[ichShard]));
      for (const dg of ichClone.dongs) {
        for (const cx of dg.complexes) {
          if (cx.name.includes("롯데캐슬")) { cx.lon = 127.448301; cx.lat = 37.277632; }
        }
      }
      const eNudge = runEnv({
        fetch: async (u) => {
          if (u.includes("/api/re/details/")) return { ok: true, status: 200, json: async () => ({ "4150000000": ichClone }) };
          return undefined;
        },
      });
      await new Promise(r => setTimeout(r, 25));
      await eNudge.win.openReRegionDrawer("4150000000", null, null, null);
      const mmNdg = eNudge.doc.getElementById("re-drawer-minimap");
      const ndgDongs = (mmNdg?.querySelectorAll("path.re-dong-poly[data-admin-dong]") || []).map(p => ({ nm: p.getAttribute("data-admin-dong"), rings: parseRenderedRings(p.getAttribute("d")) }));
      const ndgPin = (mmNdg?.querySelectorAll("[data-pin-complex]") || []).find(p => (p.getAttribute("data-pin-complex") || "").includes("롯데캐슬"));
      const ndgTr = ndgPin ? parseTS(ndgPin.getAttribute("transform")) : null;
      const ndgHome = ndgTr && ndgDongs.find(dp => pipPolys(ndgTr.tx, ndgTr.ty, dp.rings));
      const boundaryNudgeMutationOk = Boolean(ndgHome && ndgHome.nm === "중리동");

      let repairedStationsOk = true;
      let stationKeyboardOk = false;
      for (const [stKb, stLbl] of [["4113100000", "산성역"], ["4128100000", "화정역"], ["4148000000", "운정역"], ["4159000000", "병점역"]]) {
        await e1.win.openReRegionDrawer(stKb, null, null, null);
        const mmBoxSt = e1.doc.getElementById("re-drawer-minimap");
        const dots = mmBoxSt?.querySelectorAll("circle.re-mm-station-dot") || [];
        const hitDot = dots.find(d => (d.children[0]?.textContent || "").includes(stLbl));
        if (!hitDot) { repairedStationsOk = false; continue; }
        if (stLbl === "산성역") {
          const stTxt = mmBoxSt?.querySelector(".re-mm-status-text");
          const initStAttr = hitDot.getAttribute("tabindex") === "0" && hitDot.getAttribute("role") === "button";
          hitDot.focus();
          hitDot.dispatch("focus");
          const focusShown = (stTxt?.textContent || "").includes("산성역");
          hitDot.dispatch("keydown", { key: " " }); // Space activation on station dot!
          hitDot.dispatch("blur");
          const peekHeldSpace = hitDot.classList.contains("is-peek") && (stTxt?.textContent || "").includes("산성역");
          hitDot.dispatch("keydown", { key: "Escape" });
          const escClearedSpace = !hitDot.classList.contains("is-peek") && !e1.doc.getElementById("re-drawer").hidden;
          hitDot.focus();
          hitDot.dispatch("keydown", { key: "Enter" }); // Enter activation on station dot!
          const peekHeldEnter = hitDot.classList.contains("is-peek") && (stTxt?.textContent || "").includes("산성역");
          hitDot.dispatch("keydown", { key: "Enter" }); // Second Enter toggles off!
          const enterToggledOff = !hitDot.classList.contains("is-peek");
          stationKeyboardOk = initStAttr && focusShown && peekHeldSpace && escClearedSpace && peekHeldEnter && enterToggledOff;
        }
      }
      // 데스크탑(490x256) 강남구 청담역: 화면 밖 패닝(ArrowDown 2회) 시 즉시 tabindex="-1"·aria-hidden="true"·포커스 이전!
      await e1.win.openReRegionDrawer("1168000000", null, null, null);
      const mmGnSt = e1.doc.getElementById("re-drawer-minimap");
      const cheongdamDot = (mmGnSt?.querySelectorAll("circle.re-mm-station-dot") || []).find(d => d.getAttribute("data-mm-station") === "청담역");
      if (cheongdamDot) {
        cheongdamDot.focus();
        mmGnSt.dispatch("keydown", { key: "ArrowDown", target: cheongdamDot });
        mmGnSt.dispatch("keydown", { key: "ArrowDown", target: cheongdamDot });
      }
      const stationOffscreenDeskOk = Boolean(cheongdamDot && cheongdamDot.getAttribute("tabindex") === "-1" && cheongdamDot.getAttribute("aria-hidden") === "true" && e1.doc.activeElement === mmGnSt);
      // 모바일(330x256) 강남구 청담역: ArrowDown 1회 시 화면 내 가시(scrY=+37.27px) → tabindex="0" 유지, 확대 후 화면 밖 패닝 시 즉시 tabindex="-1"·포커스 이전!
      await eMobMm.win.openReRegionDrawer("1168000000", null, null, null);
      const mmMob = eMobMm.doc.getElementById("re-drawer-minimap");
      const cdMob = (mmMob?.querySelectorAll("circle.re-mm-station-dot") || []).find(d => d.getAttribute("data-mm-station") === "청담역");
      if (cdMob) { cdMob.focus(); mmMob.dispatch("keydown", { key: "ArrowDown", target: cdMob }); }
      const mobVisibleAfter1 = Boolean(cdMob && cdMob.getAttribute("tabindex") === "0" && cdMob.getAttribute("aria-hidden") === null && eMobMm.doc.activeElement === cdMob);
      const mobZoomIn = mmMob?.querySelector('[aria-label="동 지도 확대"]');
      if (mobZoomIn) { mobZoomIn.dispatch("click"); mobZoomIn.dispatch("click"); }
      if (cdMob) { cdMob.focus(); for (let k = 0; k < 5; k++) mmMob.dispatch("keydown", { key: "ArrowDown", target: cdMob }); }
      const mobHiddenAfterZoomPan = Boolean(cdMob && cdMob.getAttribute("tabindex") === "-1" && cdMob.getAttribute("aria-hidden") === "true" && eMobMm.doc.activeElement === mmMob);
      // R6+R7 P2-01/P2-02/P2-F:
      // 1) 일산역(330x256 반올림 경계 이탈)
      // 2) 서초구 2호선·신분당선 강남역(330x256) & 마포구 아현역(509x256) 자치구 land-clip 이탈 즉시 tabindex="-1"·포커스 이전
      // 3) 영등포구 7호선 보라매역(330x256 경계선): 포커스/피크 시 "0", Escape(피크해제) 및 plain blur 시 즉시 "-1" (두 변이 모두 검출!)
      // 4) 창신 쌍용2단지 + 성동구 성수동 트리마제(정확한 509x256): 선택 핀 반경 5.5 이탈(5.6 변이 즉시 검출!)
      await eMobMm.win.openReRegionDrawer("4128700000", null, null, null);
      const mmIlsan = eMobMm.doc.getElementById("re-drawer-minimap");
      const ilsanDot = (mmIlsan?.querySelectorAll("circle.re-mm-station-dot") || []).find(d => d.getAttribute("data-mm-station") === "일산역");
      if (ilsanDot) {
        ilsanDot.focus(); ilsanDot.dispatch("focus");
        mmIlsan.dispatch("keydown", { key: "ArrowRight", target: ilsanDot });
        mmIlsan.dispatch("keydown", { key: "+", target: ilsanDot });
        mmIlsan.dispatch("keydown", { key: "+", target: ilsanDot });
        mmIlsan.dispatch("keydown", { key: "ArrowLeft", target: ilsanDot });
      }
      const ilsanRoundedOffscreenOk = Boolean(ilsanDot && ilsanDot.getAttribute("tabindex") === "-1" && ilsanDot.getAttribute("aria-hidden") === "true" && eMobMm.doc.activeElement === mmIlsan);
      await eMobMm.win.openReRegionDrawer("1165000000", null, null, null);
      const mmScLand = eMobMm.doc.getElementById("re-drawer-minimap");
      const scGnDots = mmScLand?.querySelectorAll('circle.re-mm-station-dot[data-mm-station="강남역"]') || [];
      const scGn2 = scGnDots.find(d => (d.getAttribute("aria-label") || "").includes("2호선"));
      if (scGn2) {
        scGn2.focus(); scGn2.dispatch("focus");
        for (const k of ["ArrowRight", "+", "ArrowRight", "ArrowRight", "ArrowRight"]) mmScLand.dispatch("keydown", { key: k, target: scGn2 });
      }
      const seochoLandClipOk = Boolean(scGnDots.length >= 2 && scGnDots.every(d => d.getAttribute("tabindex") === "-1" && d.getAttribute("aria-hidden") === "true") && eMobMm.doc.activeElement === mmScLand);
      await e509.win.openReRegionDrawer("1144000000", null, null, null);
      const mmMpLand = e509.doc.getElementById("re-drawer-minimap");
      const mpAh = mmMpLand?.querySelector('circle.re-mm-station-dot[data-mm-station="아현역"]');
      if (mpAh) {
        mpAh.focus(); mpAh.dispatch("focus");
        for (const k of ["ArrowRight", "+", "ArrowUp", "ArrowUp"]) mmMpLand.dispatch("keydown", { key: k, target: mpAh });
      }
      const mapoAhyeonLandClipOk = Boolean(mpAh && mpAh.getAttribute("tabindex") === "-1" && mpAh.getAttribute("aria-hidden") === "true" && e509.doc.activeElement === mmMpLand);
      await eMobMm.win.openReRegionDrawer("1156000000", null, null, null);
      const mmBor = eMobMm.doc.getElementById("re-drawer-minimap");
      const borDot = mmBor?.querySelector('circle.re-mm-station-dot[data-mm-station="보라매역"]');
      let borPeekEscRecalcOk = false, borBlurRecalcOk = false;
      if (borDot) {
        borDot.focus(); borDot.dispatch("focus");
        for (const k of ["+", "+", "+", "ArrowUp"]) mmBor.dispatch("keydown", { key: k, target: borDot });
        const visOnFocus = borDot.getAttribute("tabindex") === "0";
        borDot.dispatch("keydown", { key: " " });
        eMobMm.doc.activeElement = eMobMm.doc.body; borDot.dispatch("blur");
        const visWhilePeek = borDot.getAttribute("tabindex") === "0";
        mmBor.dispatch("keydown", { key: "Escape", target: mmBor });
        const hidAfterEscPeek = borDot.getAttribute("tabindex") === "-1" && borDot.getAttribute("aria-hidden") === "true";
        borDot.focus(); borDot.dispatch("focus");
        const visOnRefocus = borDot.getAttribute("tabindex") === "0";
        eMobMm.doc.activeElement = eMobMm.doc.body; borDot.dispatch("blur");
        const hidAfterPlainBlur = borDot.getAttribute("tabindex") === "-1" && borDot.getAttribute("aria-hidden") === "true";
        borPeekEscRecalcOk = visOnFocus && visWhilePeek && hidAfterEscPeek;
        borBlurRecalcOk = visOnRefocus && hidAfterPlainBlur;
      }
      await e509.win.openReRegionDrawer("1111000000", "창신동·숭인동", "창신 쌍용2단지", null);
      const mmCs = e509.doc.getElementById("re-drawer-minimap");
      const csPin = (mmCs?.querySelectorAll("[data-pin-complex]") || []).find(p => p.getAttribute("data-pin-complex") === "창신 쌍용2단지");
      mmCs.dispatch("keydown", { key: "+", target: mmCs });
      mmCs.dispatch("keydown", { key: "+", target: mmCs });
      mmCs.dispatch("keydown", { key: "+", target: mmCs });
      const changsinPinOffscreenOk = Boolean(csPin && csPin.getAttribute("tabindex") === "-1" && csPin.getAttribute("aria-hidden") === "true");
      await e509.win.openReRegionDrawer("1120000000", "성수동", "트리마제", null);
      const mmTri = e509.doc.getElementById("re-drawer-minimap");
      const triPin = (mmTri?.querySelectorAll("[data-pin-complex]") || []).find(p => p.getAttribute("data-pin-complex") === "트리마제");
      for (const k of ["ArrowRight", "+", "+"]) mmTri.dispatch("keydown", { key: k, target: mmTri });
      const trimage55PinRadiusOk = Boolean(triPin && triPin.getAttribute("tabindex") === "-1" && triPin.getAttribute("aria-hidden") === "true");
      const stationOffscreenFocusOk = stationOffscreenDeskOk && mobVisibleAfter1 && mobHiddenAfterZoomPan && ilsanRoundedOffscreenOk && seochoLandClipOk && mapoAhyeonLandClipOk && borPeekEscRecalcOk && borBlurRecalcOk && changsinPinOffscreenOk && trimage55PinRadiusOk;
      const p105MinimapTransitOk = Boolean(
        janganHasLine1 && repairedStationsOk && stationKeyboardOk && stationOffscreenFocusOk &&
        stNormSwPx <= 1.2 && stFocusSwPx <= 2.0 &&
        all212SelTested === 212 && all253DotsCount === 253 && all253DotsBlocked === 0 && all253AnchorsBlocked === 0 && all253CalloutsBlocked === 0 &&
        totalLeaders509 >= 350 && totalLeaders330 >= 350 && totalLeaders315 >= 350 &&
        selLabels509 === 212 && selLabels330 === 212 && selLabels315 === 212 &&
        ggRenderedTot === 82 && ggRenderedHomeOk === 82 && boundaryNudgeMutationOk &&
        jungguL2CityHall === 1 && jungguL2Closed
      );

      // P1-07 + P1-C: 분당 운중동 Space/Enter 활성화 · 확대(⛶ 크게) 시 피크 유지 · 툴바 포커스 상태에서 첫 Escape는 피크만 해제(드로어 유지) · 두 번째 Escape로 드로어 닫힘!
      await e1.win.openReRegionDrawer("4113500000", null, null, null);
      const mmBd = e1.doc.getElementById("re-drawer-minimap");
      const unjung = mmBd?.querySelector('path[data-admin-dong="운중동"]');
      const mmStTxt = mmBd?.querySelector(".re-mm-status-text");
      const unjungInitOk = Boolean(unjung && !unjung.classList.contains("has-data") && unjung.getAttribute("tabindex") === "0" && unjung.getAttribute("role") === "button" && unjung.getAttribute("aria-pressed") === "false");
      if (unjung) { unjung.focus(); unjung.dispatch("keydown", { key: " " }); } // Space activation!
      const unjungPeeked = Boolean(unjung && unjung.classList.contains("is-peek") && unjung.getAttribute("aria-pressed") === "true" && (mmStTxt?.textContent || "").includes("운중동"));
      if (unjung) { unjung.dispatch("mouseleave"); unjung.dispatch("blur"); }
      const unjungKeptAfterLeave = Boolean(unjung && unjung.classList.contains("is-peek") && (mmStTxt?.textContent || "").includes("운중동"));
      // Expanding minimap MUST preserve persistent peek state!
      const expBtnBd = mmBd?.querySelector(".re-mm-expand-btn");
      if (expBtnBd) expBtnBd.dispatch("click");
      const unjungAfterExp = mmBd?.querySelector('path[data-admin-dong="운중동"]');
      const stTxtAfterExp = mmBd?.querySelector(".re-mm-status-text");
      const peekSurvivedExpand = Boolean(unjungAfterExp && unjungAfterExp.classList.contains("is-peek") && unjungAfterExp.getAttribute("aria-pressed") === "true" && (stTxtAfterExp?.textContent || "").includes("운중동"));
      // Moving focus to minimap toolbar zoom button before Escape MUST clear peek first and keep drawer OPEN!
      const zoomInBd = mmBd?.querySelector('[aria-label="동 지도 확대"]');
      if (zoomInBd) { zoomInBd.focus(); zoomInBd.dispatch("keydown", { key: "Escape" }); }
      const drawerStillOpenAfterToolbarEsc = !e1.doc.getElementById("re-drawer").hidden;
      const unjungClearedByToolbarEsc = Boolean(unjungAfterExp && !unjungAfterExp.classList.contains("is-peek") && unjungAfterExp.getAttribute("aria-pressed") === "false" && !(stTxtAfterExp?.textContent || "").includes("운중동") && drawerStillOpenAfterToolbarEsc);
      // Second Escape closes drawer cleanly!
      if (zoomInBd) zoomInBd.dispatch("keydown", { key: "Escape" });
      const drawerClosedOnSecondEsc = e1.doc.getElementById("re-drawer").hidden === true;
      const p107UnmatchedKeyboardOk = unjungInitOk && unjungPeeked && unjungKeptAfterLeave && peekSurvivedExpand && unjungClearedByToolbarEsc && drawerClosedOnSecondEsc;

      // P1-02 + P1-B + P1-01A/B + P2-04/05/06: 분당구(4113500000) 15종 손상·정점전치·구버전지오 마운트 지도 동기 갱신(k/tx/ty/고속도로/드로어반환포커스 보존) + 서울 강남구 구버전 매니페스트 복구·개포2동 정점전치 차단 + P1-01A 비정상교체 보존 + P1-01B 지연응답 역전차단!
      const p102GgCorruptOk = {};
      const realBd = gyeonggiDongs.by_gu["4113500000"];
      const openRingBd = JSON.parse(JSON.stringify(realBd)); openRingBd[0].polys[0].pop();
      const mutNameBd = JSON.parse(JSON.stringify(realBd)); mutNameBd[0].name = "가짜분당동";
      const mutCodeBd = JSON.parse(JSON.stringify(realBd)); mutCodeBd[0].code = "4113599999";
      const sameShapeBd = realBd.map(d => ({ ...d, polys: realBd[0].polys }));
      const swappedShapeBd = JSON.parse(JSON.stringify(realBd));
      const tmpSwp = swappedShapeBd[0].polys; swappedShapeBd[0].polys = swappedShapeBd[1].polys; swappedShapeBd[1].polys = tmpSwp;
      const outBboxBd = JSON.parse(JSON.stringify(realBd));
      outBboxBd[0].polys = outBboxBd[0].polys.map(r => r.map(pt => [pt[0] + 0.5, pt[1]]));
      const vtxSwapBd = JSON.parse(JSON.stringify(realBd));
      const bdRing0 = vtxSwapBd.find(x => x.name === "분당동").polys[0];
      const bdSwapI = Math.max(2, Math.floor(bdRing0.length / 3));
      const tmpVtx = bdRing0[bdSwapI]; bdRing0[bdSwapI] = bdRing0[bdSwapI + 1]; bdRing0[bdSwapI + 1] = tmpVtx;
      const staleGeoNoManifest = JSON.parse(JSON.stringify(geoMain));
      delete staleGeoNoManifest.meta.dong_manifest;
      delete staleGeoNoManifest.clip_seams;
      const staleGeoOldGeomHash = JSON.parse(JSON.stringify(geoMain));
      staleGeoOldGeomHash.meta.dong_manifest["4113500000"].geom_hash = "deadbeef";
      staleGeoOldGeomHash.meta.dong_manifest["1168000000"].geom_hash = "deadbeef";
      delete staleGeoOldGeomHash.clip_seams;
      for (const mode of ["503", "partial1", "partial21", "dup22", "wrongDistrict", "openRing", "mutatedName", "mutatedCode", "sameShape22", "swappedShapes", "outOfBbox", "vertexTranspose", "staleGeoNoManifest", "staleGeoOldGeomHash", "geo503FailClosed"]) {
        let gCalls = 0, gSawReload = false, capCalls = 0, capSawReload = false;
        const emG = runEnv({
          fetch: async (u, init) => {
            if (u.includes("capital_re.json") && (mode === "staleGeoNoManifest" || mode === "staleGeoOldGeomHash" || mode === "geo503FailClosed")) {
              capCalls++;
              if (init && init.cache === "reload") capSawReload = true;
              if (mode === "staleGeoNoManifest") {
                if (capCalls <= 2) return { ok: true, status: 200, json: async () => staleGeoNoManifest };
                return { ok: true, status: 200, json: async () => geoMain };
              }
              if (mode === "staleGeoOldGeomHash") {
                if (capCalls === 1) return { ok: true, status: 200, json: async () => staleGeoOldGeomHash };
                return { ok: true, status: 200, json: async () => geoMain };
              }
              if (mode === "geo503FailClosed") {
                if (capCalls <= 2) return { ok: false, status: 503 };
                return { ok: true, status: 200, json: async () => geoMain };
              }
            }
            if (!u.includes("gyeonggi_dongs.json")) return undefined;
            gCalls++;
            const isReloadReq = Boolean(init && init.cache === "reload");
            if (isReloadReq) gSawReload = true;
            if ((mode === "staleGeoNoManifest" || mode === "geo503FailClosed") && !isReloadReq) {
              return { ok: true, status: 200, json: async () => ({ by_gu: { "4113500000": realBd.slice(0, 1) } }) };
            }
            if (gCalls === 1 && mode !== "staleGeoNoManifest" && mode !== "staleGeoOldGeomHash" && mode !== "geo503FailClosed") {
              if (mode === "503") return { ok: false, status: 503 };
              if (mode === "partial1") return { ok: true, status: 200, json: async () => ({ by_gu: { "4113500000": realBd.slice(0, 1) } }) };
              if (mode === "partial21") return { ok: true, status: 200, json: async () => ({ by_gu: { "4113500000": realBd.slice(0, 21) } }) };
              if (mode === "dup22") return { ok: true, status: 200, json: async () => ({ by_gu: { "4113500000": Array.from({ length: 22 }, () => realBd[0]) } }) };
              if (mode === "wrongDistrict") return { ok: true, status: 200, json: async () => ({ by_gu: { "4113500000": gyeonggiDongs.by_gu["4159000000"] } }) };
              if (mode === "openRing") return { ok: true, status: 200, json: async () => ({ by_gu: { "4113500000": openRingBd } }) };
              if (mode === "mutatedName") return { ok: true, status: 200, json: async () => ({ by_gu: { "4113500000": mutNameBd } }) };
              if (mode === "mutatedCode") return { ok: true, status: 200, json: async () => ({ by_gu: { "4113500000": mutCodeBd } }) };
              if (mode === "sameShape22") return { ok: true, status: 200, json: async () => ({ by_gu: { "4113500000": sameShapeBd } }) };
              if (mode === "swappedShapes") return { ok: true, status: 200, json: async () => ({ by_gu: { "4113500000": swappedShapeBd } }) };
              if (mode === "outOfBbox") return { ok: true, status: 200, json: async () => ({ by_gu: { "4113500000": outBboxBd } }) };
              if (mode === "vertexTranspose") return { ok: true, status: 200, json: async () => ({ by_gu: { "4113500000": vtxSwapBd } }) };
            }
            return { ok: true, status: 200, json: async () => gyeonggiDongs };
          },
        });
        await new Promise(r => setTimeout(r, 25));
        const clipBeforeGeoRefresh = emG.svg.querySelector("#re-land-clip")?.children?.length || 0;
        let bdTrigPath = null;
        if (mode === "staleGeoNoManifest" || mode === "staleGeoOldGeomHash") {
          emG.zoomInBtn.dispatch("click");
          emG.doc.getElementById("re-pan-right").dispatch("click");
          emG.doc.getElementById("re-pan-down").dispatch("click");
          emG.win.__RE_STATE.activeHighways = new Set(); // 전체 끄기 상태!
          bdTrigPath = emG.svg.querySelector('path[data-kb="4113500000"]');
          if (bdTrigPath) bdTrigPath.focus();
        }
        const savedKBefore = emG.win.__RE_STATE.k, savedTxBefore = emG.win.__RE_STATE.tx, savedTyBefore = emG.win.__RE_STATE.ty;
        await emG.win.openReRegionDrawer("4113500000", null, null, bdTrigPath);
        const beforeG = emG.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
        const notCachedG = !(emG.win.__RE_STATE.gyeonggiDongs && emG.win.__RE_STATE.gyeonggiDongs["4113500000"]);
        const rbtnG = emG.doc.getElementById("re-dongs-retry-btn");
        if (rbtnG) { rbtnG.focus(); rbtnG.dispatch("click"); await new Promise(r => setTimeout(r, 35)); }
        const afterG = emG.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
        const clipAfterGeoRefresh = emG.svg.querySelector("#re-land-clip")?.children?.length || 0;
        if (mode === "staleGeoNoManifest" || mode === "staleGeoOldGeomHash") {
          // P1-01 + P2-04 + P2-05: 강제 재로딩 시 클립(67->87) 갱신 + (k, tx, ty) 완전 보존 + 고속도로 0개 유지 + 드로어 닫기 시 라이브 region 포커스 복원!
          const camPreserved = Math.abs(emG.win.__RE_STATE.k - savedKBefore) < 0.001 && Math.abs(emG.win.__RE_STATE.tx - savedTxBefore) < 0.01 && Math.abs(emG.win.__RE_STATE.ty - savedTyBefore) < 0.01;
          const hwPreserved = emG.win.__RE_STATE.activeHighways.size === 0;
          emG.win.closeReRegionDrawer();
          const retEl = emG.doc.activeElement;
          const retFocusLive = Boolean(retEl && retEl.isConnected && retEl.getAttribute("data-kb") === "4113500000");
          p102GgCorruptOk[mode] = (clipBeforeGeoRefresh === 67 && beforeG === 0 && notCachedG && Boolean(rbtnG) && capSawReload && afterG === 22 && clipAfterGeoRefresh === 67 + geoMain.clip_seams.length && camPreserved && hwPreserved && retFocusLive);
        } else if (mode === "geo503FailClosed") {
          p102GgCorruptOk[mode] = (beforeG === 0 && notCachedG && Boolean(rbtnG) && capSawReload && afterG === 22);
        } else {
          p102GgCorruptOk[mode] = (gCalls === 2 && gSawReload && beforeG === 0 && notCachedG && Boolean(rbtnG) && afterG === 22);
        }
      }

      // R5+R6 P1-01A(완전 지오 검증·부분 예외 롤백·리스너 누수 0건·초기 마운트 재시도 UI) + P1-01B(지연 구응답/지연 503 promise 보호) + 매칭 매니페스트 자체교차 거부 + 랜드마크 복귀/조기닫힘 포커스 보존 + 서울 구버전 복구!
      const expectedFullClips = 67 + (geoMain.clip_seams || []).length;
      const histBaseGeo = JSON.parse(JSON.stringify(geoMain));
      delete histBaseGeo.meta.dong_manifest;
      histBaseGeo.clip_seams = [];
      const badReplacements = [
        (() => { const g = JSON.parse(JSON.stringify(geoMain)); delete g.meta.bounds_all; return g; })(),
        (() => { const g = JSON.parse(JSON.stringify(geoMain)); g.meta.bounds_all.push(99); return g; })(),
        (() => { const g = JSON.parse(JSON.stringify(geoMain)); g.meta.bounds_all = [0, 0, 1, 1]; return g; })(),
        (() => { const g = JSON.parse(JSON.stringify(geoMain)); delete g.meta.bounds_seoul; return g; })(),
        (() => { const g = JSON.parse(JSON.stringify(geoMain)); g.meta.bounds_seoul = []; return g; })(),
        (() => { const g = JSON.parse(JSON.stringify(geoMain)); g.regions = g.regions.slice(0, 1); return g; })(),
        (() => { const g = JSON.parse(JSON.stringify(geoMain)); g.regions = g.regions.filter(r => r.kb_code !== "4113500000"); return g; })(),
        (() => { const g = JSON.parse(JSON.stringify(geoMain)); g.regions.find(r => r.kb_code === "4113500000").kb_code = "INVALID"; return g; })(),
        (() => { const g = JSON.parse(JSON.stringify(geoMain)); const r0 = g.regions[0]; g.regions.forEach(r => { r.polys = JSON.parse(JSON.stringify(r0.polys)); r.bbox = [...r0.bbox]; r.centroid = [...r0.centroid]; }); return g; })(),
        (() => { const g = JSON.parse(JSON.stringify(geoMain)); g.regions.forEach(r => r.polys = r.polys.map(rg => rg.map(() => rg[0]))); return g; })(),
        (() => { const g = JSON.parse(JSON.stringify(geoMain)); g.rivers[0].coords[1] = []; return g; })(),
        (() => { const g = JSON.parse(JSON.stringify(geoMain)); g.rivers = [null]; return g; })(),
        (() => { const g = JSON.parse(JSON.stringify(geoMain)); g.clip_seams[0].poly = g.clip_seams[0].poly.slice(0, 3); return g; })(),
        (() => { const g = JSON.parse(JSON.stringify(geoMain)); delete g.clip_seams[0].sidos; return g; })(),
        (() => { const g = JSON.parse(JSON.stringify(geoMain)); g.landmarks = [null]; return g; })(),
        (() => { const g = JSON.parse(JSON.stringify(geoMain)); delete g.landmarks[0].kb; return g; })(),
        (() => { const g = JSON.parse(JSON.stringify(geoMain)); g.landmarks[0].kb = "9999999999"; return g; })(),
        // R8-P1-01 + R8-P2-01: 순환 회전·역권선 복제, 전 67개 구 회전/역권선 복제, 개요 자체교차, bbox 밖 중심점, 중복 교통 ID 차단!
        (() => { const g = JSON.parse(JSON.stringify(geoMain)); const rot = (rg, k) => { const o = rg.slice(0, -1); const r = o.slice(k).concat(o.slice(0, k)); r.push([...r[0]]); return r; }; const r0 = g.regions[0]; g.regions[1].polys = r0.polys.map(rg => rot(rg, 1)); g.regions[1].bbox = [...r0.bbox]; g.regions[1].centroid = [...r0.centroid]; return g; })(),
        (() => { const g = JSON.parse(JSON.stringify(geoMain)); const rev = (rg) => { const o = rg.slice(0, -1).reverse(); o.push([...o[0]]); return o; }; const r0 = g.regions[0]; g.regions[1].polys = r0.polys.map(rg => rev(rg)); g.regions[1].bbox = [...r0.bbox]; g.regions[1].centroid = [...r0.centroid]; return g; })(),
        (() => { const g = JSON.parse(JSON.stringify(geoMain)); const rot = (rg, k) => { const o = rg.slice(0, -1); const r = o.slice(k).concat(o.slice(0, k)); r.push([...r[0]]); return r; }; const rev = (rg) => { const o = rg.slice(0, -1).reverse(); o.push([...o[0]]); return o; }; const sc = g.regions.find(r => r.kb_code === "1165000000"); g.regions.forEach((r, i) => { r.polys = sc.polys.map(rg => i % 2 === 0 ? rot(rg, i % (rg.length - 1)) : rev(rot(rg, i % (rg.length - 1)))); r.bbox = [...sc.bbox]; r.centroid = [...sc.centroid]; }); return g; })(),
        (() => { const g = JSON.parse(JSON.stringify(geoMain)); const r = g.regions.find(x => x.kb_code === "4113500000"); r.polys = [[[127.115,37.365],[127.135,37.382],[127.135,37.365],[127.120,37.374],[127.115,37.365]]]; r.bbox = [127.115,37.365,127.135,37.382]; r.centroid = [127.125,37.372]; return g; })(),
        (() => { const g = JSON.parse(JSON.stringify(geoMain)); g.regions[0].centroid = [g.regions[0].bbox[2] + 0.004, g.regions[0].centroid[1]]; return g; })(),
        (() => { const g = JSON.parse(JSON.stringify(geoMain)); g.highways[1].id = g.highways[0].id; return g; })(),
        (() => { const g = JSON.parse(JSON.stringify(geoMain)); g.subway_lines[1].id = g.subway_lines[0].id; return g; })(),
        // R9-P1-01 + R10-P1-01 + R11-P1-01/P1-02/P2-03: 중복 종점·불변 서초 원본·서초 28-29 중점·4127100000→분당(경기 격리) 동시제거 함정·전 67개 구 (i+1) 분할·5자리 다중분할·4.99e-6 vs 5.01e-6 반올림 경계 이동·삼중권선(구간/구내)·비단순 8자 접촉·180° 접힘·다중링 이분매칭 순서함정·단일 구 내부 중복링·고유 윤곽 0길이/5e-10 변(지역·seam) 모두 독립 차단!
        (() => { const g = JSON.parse(JSON.stringify(geoMain)); const sc = g.regions.find(r => r.kb_code === "1165000000"); const gn = g.regions.find(r => r.kb_code === "1168000000"); gn.bbox = [...sc.bbox]; gn.centroid = [...sc.centroid]; gn.polys = JSON.parse(JSON.stringify(sc.polys)); gn.polys[0].push([...gn.polys[0][0]]); return g; })(),
        (() => { const g = JSON.parse(JSON.stringify(geoMain)); const sc = g.regions.find(r => r.kb_code === "1165000000"); const gn = g.regions.find(r => r.kb_code === "1168000000"); gn.bbox = [...sc.bbox]; gn.centroid = [...sc.centroid]; gn.polys = JSON.parse(JSON.stringify(sc.polys)); const a = gn.polys[0][0], b = gn.polys[0][1]; gn.polys[0].splice(1, 0, [Number(((a[0] + b[0]) / 2).toFixed(5)), Number(((a[1] + b[1]) / 2).toFixed(5))]); return g; })(),
        (() => { const g = JSON.parse(JSON.stringify(geoMain)); const scSrc = JSON.parse(JSON.stringify(g.regions.find(r => r.kb_code === "1165000000"))); g.regions.forEach((r, i) => { r.bbox = [...scSrc.bbox]; r.centroid = [...scSrc.centroid]; r.polys = JSON.parse(JSON.stringify(scSrc.polys)); const a = r.polys[0][0], b = r.polys[0][1]; const t = (i + 1) / 68; r.polys[0].splice(1, 0, [Number((a[0] + (b[0] - a[0]) * t).toFixed(5)), Number((a[1] + (b[1] - a[1]) * t).toFixed(5))]); }); return g; })(),
        (() => { const g = JSON.parse(JSON.stringify(geoMain)); const sc = g.regions.find(r => r.kb_code === "1165000000"); const gn = g.regions.find(r => r.kb_code === "1168000000"); gn.bbox = [...sc.bbox]; gn.centroid = [...sc.centroid]; gn.polys = JSON.parse(JSON.stringify(sc.polys)); const rg = gn.polys[0]; rg.splice(29, 0, rg[28].map((v, j) => (v + rg[29][j]) / 2)); return g; })(),
        (() => { const g = JSON.parse(JSON.stringify(geoMain)); const src = JSON.parse(JSON.stringify(g.regions.find(r => r.kb_code === "4127100000"))); const dst = g.regions.find(r => r.kb_code === "4113500000"); dst.bbox = [...src.bbox]; dst.centroid = [...src.centroid]; dst.polys = JSON.parse(JSON.stringify(src.polys)); dst.polys[0].splice(17, 0, [126.81602, 37.29764]); return g; })(),
        (() => { const g = JSON.parse(JSON.stringify(geoMain)); const scSrc = JSON.parse(JSON.stringify(g.regions.find(r => r.kb_code === "1165000000"))); g.regions.forEach((r, i) => { const segs = i + 1; r.bbox = [...scSrc.bbox]; r.centroid = [...scSrc.centroid]; r.polys = scSrc.polys.map(rg => { const out = []; for (let e = 0; e < rg.length - 1; e++) { const a = rg[e], b = rg[e + 1]; out.push([...a]); for (let s = 1; s < segs; s++) { const t = s / segs; out.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]); } } out.push([...out[0]]); return out; }); }); return g; })(),
        (() => { const g = JSON.parse(JSON.stringify(geoMain)); const scSrc = JSON.parse(JSON.stringify(g.regions.find(r => r.kb_code === "1165000000"))); const gn = g.regions.find(r => r.kb_code === "1168000000"); gn.bbox = [...scSrc.bbox]; gn.centroid = [...scSrc.centroid]; gn.polys = scSrc.polys.map(rg => { const out = []; for (let e = 0; e < rg.length - 1; e++) { const a = rg[e], b = rg[e + 1]; out.push([...a]); for (let s = 1; s < 5; s++) { const t = s / 5; out.push([Number((a[0] + (b[0] - a[0]) * t).toFixed(5)), Number((a[1] + (b[1] - a[1]) * t).toFixed(5))]); } } out.push([...out[0]]); return out; }); return g; })(),
        (() => { const g = JSON.parse(JSON.stringify(geoMain)); const sc = g.regions.find(r => r.kb_code === "1165000000"); const gn = g.regions.find(r => r.kb_code === "1168000000"); const base = JSON.parse(JSON.stringify(sc.polys)); sc.polys = base.map(rg => rg.map(p => [p[0] + 4.99e-6, p[1] + 4.99e-6])); sc.bbox = [sc.bbox[0] + 4.99e-6, sc.bbox[1] + 4.99e-6, sc.bbox[2] + 4.99e-6, sc.bbox[3] + 4.99e-6]; sc.centroid = [sc.centroid[0] + 4.99e-6, sc.centroid[1] + 4.99e-6]; gn.polys = base.map(rg => { const o = rg.slice(0, -1).reverse().map(p => [p[0] + 5.01e-6, p[1] + 5.01e-6]); const rot = o.slice(7).concat(o.slice(0, 7)); rot.push([...rot[0]]); return rot; }); gn.bbox = [sc.bbox[0] + 2e-8, sc.bbox[1] + 2e-8, sc.bbox[2] + 2e-8, sc.bbox[3] + 2e-8]; gn.centroid = [sc.centroid[0] + 2e-8, sc.centroid[1] + 2e-8]; return g; })(),
        (() => { const g = JSON.parse(JSON.stringify(geoMain)); const sc = g.regions.find(r => r.kb_code === "1165000000"); sc.polys.push(JSON.parse(JSON.stringify(sc.polys[0]))); return g; })(),
        // R11-P1-01: 삼중 권선(교차 구 + 단일 구 내부) 및 고유 윤곽 비단순 링(꼭짓점 접촉 8자·인접 180° 접힘)!
        (() => { const g = JSON.parse(JSON.stringify(geoMain)); const sc = g.regions.find(r => r.kb_code === "1165000000"); const gn = g.regions.find(r => r.kb_code === "1168000000"); const r = sc.polys[0]; gn.bbox = [...sc.bbox]; gn.centroid = [...sc.centroid]; gn.polys = [r.concat(r.slice(1), r.slice(1))]; return g; })(),
        (() => { const g = JSON.parse(JSON.stringify(geoMain)); const sc = g.regions.find(r => r.kb_code === "1165000000"); const r = sc.polys[0]; sc.polys.push(r.concat(r.slice(1), r.slice(1))); return g; })(),
        (() => { const g = JSON.parse(JSON.stringify(geoMain)); const bd = g.regions.find(r => r.kb_code === "4113500000"); bd.polys = [[[127.10,37.35],[127.12,37.35],[127.12,37.37],[127.14,37.37],[127.14,37.39],[127.12,37.39],[127.12,37.37],[127.10,37.37],[127.10,37.35]]]; bd.bbox = [127.10,37.35,127.14,37.39]; bd.centroid = [127.12,37.37]; return g; })(),
        (() => { const g = JSON.parse(JSON.stringify(geoMain)); const bd = g.regions.find(r => r.kb_code === "4113500000"); bd.polys = [[[127.10,37.35],[127.14,37.35],[127.14,37.39],[127.12,37.39],[127.12,37.37],[127.12,37.39],[127.10,37.39],[127.10,37.35]]]; bd.bbox = [127.10,37.35,127.14,37.39]; bd.centroid = [127.12,37.37]; return g; })(),
        // R11-P1-02: 다중 링 순서 의존 탐욕 매칭 함정 (sc=[r, T(126.97000), T(126.97002)], gn=[r, T(126.97001), T(126.96999)])!
        (() => { const g = JSON.parse(JSON.stringify(geoMain)); const T = (x) => [[x,37.44],[x+0.000017,37.44],[x+0.000017,37.51],[x,37.51],[x,37.44]]; const bboxOf = (ps) => { let a=1e9,b=1e9,c=-1e9,d=-1e9; ps.forEach(rg=>rg.forEach(p=>{ if(p[0]<a)a=p[0]; if(p[1]<b)b=p[1]; if(p[0]>c)c=p[0]; if(p[1]>d)d=p[1]; })); return [a,b,c,d]; }; const sc = g.regions.find(r => r.kb_code === "1165000000"); const gn = g.regions.find(r => r.kb_code === "1168000000"); const r0 = JSON.parse(JSON.stringify(sc.polys[0])); sc.polys = [JSON.parse(JSON.stringify(r0)), T(126.97000), T(126.97002)]; sc.bbox = bboxOf(sc.polys); gn.polys = [JSON.parse(JSON.stringify(r0)), T(126.97001), T(126.96999)]; gn.bbox = bboxOf(gn.polys); gn.centroid = [...sc.centroid]; return g; })(),
        // R13-P1-01 + R14-P2-03: 준수직 벽 교차(6e-13/9e-13), 완전 수직 벽 5e-12 근접 접촉, 권선 독립 25변 임계 근접(9.9983e-12 정/역권선 모두) 차단!
        (() => { const g = JSON.parse(JSON.stringify(geoMain)); const bd = g.regions.find(r => r.kb_code === "4113500000"); const rg = Array.from({ length: 20 }, (_, i) => [127 + 0.1 * i / 19, 37.3]); rg.push([127.1, 37.37], [127 + 6e-13, 37.38], [127.1, 37.39], [127.1, 37.4], [127 + 9e-13, 37.4], rg[0]); bd.polys = [rg]; bd.bbox = [127, 37.3, 127.1, 37.4]; bd.centroid = [127.05, 37.35]; return g; })(),
        (() => { const g = JSON.parse(JSON.stringify(geoMain)); const bd = g.regions.find(r => r.kb_code === "4113500000"); const rg = Array.from({ length: 20 }, (_, i) => [127 + 0.1 * i / 19, 37.3]); rg.push([127.1, 37.37], [127 + 5e-12, 37.38], [127.1, 37.39], [127.1, 37.4], [127, 37.4], rg[0]); bd.polys = [rg]; bd.bbox = [127, 37.3, 127.1, 37.4]; bd.centroid = [127.05, 37.35]; return g; })(),
        (() => { const g = JSON.parse(JSON.stringify(geoMain)); const bd = g.regions.find(r => r.kb_code === "4113500000"); const rg = Array.from({ length: 20 }, (_, i) => [127 + 0.1 * i / 19, 37.3 + 0.1 * i / 19]); rg.push([127.03, 37.47], [126.97, 37.33000000001414], [127.02, 37.48], [127, 37.5], [126.94, 37.36], rg[0]); bd.polys = [rg]; bd.bbox = [126.94, 37.3, 127.1, 37.5]; bd.centroid = [127.02, 37.4]; return g; })(),
        (() => { const g = JSON.parse(JSON.stringify(geoMain)); const bd = g.regions.find(r => r.kb_code === "4113500000"); const rg = Array.from({ length: 20 }, (_, i) => [127 + 0.1 * i / 19, 37.3 + 0.1 * i / 19]); rg.push([127.03, 37.47], [126.97, 37.33000000001414], [127.02, 37.48], [127, 37.5], [126.94, 37.36], rg[0]); rg.reverse(); bd.polys = [rg]; bd.bbox = [126.94, 37.3, 127.1, 37.5]; bd.centroid = [127.02, 37.4]; return g; })(),
        // R15-P2-02: 정확 이진유리수 9.9999978567e-12 < 1e-11 5변 임계 접촉(정/역권선 모두 적응형 BigInt 제곱거리로 차단)!
        (() => { const g = JSON.parse(JSON.stringify(geoMain)); const bd = g.regions.find(r => r.kb_code === "4113500000"); const rg = [[127.1290660117753,37.524070648127235],[127,37.5],[127.16138679164379,37.372013333947976],[127,37.25],[127.18897756886645,37.242208932730456],[127.1290660117753,37.524070648127235]]; bd.polys = [rg]; bd.bbox = [127,37.242208932730456,127.18897756886645,37.524070648127235]; bd.centroid = [127.09448878443322,37.383139790428846]; return g; })(),
        (() => { const g = JSON.parse(JSON.stringify(geoMain)); const bd = g.regions.find(r => r.kb_code === "4113500000"); const rg = [[127.1290660117753,37.524070648127235],[127,37.5],[127.16138679164379,37.372013333947976],[127,37.25],[127.18897756886645,37.242208932730456],[127.1290660117753,37.524070648127235]].reverse(); bd.polys = [rg]; bd.bbox = [127,37.242208932730456,127.18897756886645,37.524070648127235]; bd.centroid = [127.09448878443322,37.383139790428846]; return g; })(),
        // R13-P2-04: 고유 윤곽(복제 없음) 0-길이 및 변 방향(교차 0건 격리!) 5e-10 변: 지역 링 가드와 clip_seams 가드를 각각 독립 살상 검증!
        (() => { const g = JSON.parse(JSON.stringify(geoMain)); const sc = g.regions.find(r => r.kb_code === "1165000000"); sc.polys[0].splice(1, 0, [...sc.polys[0][0]]); return g; })(),
        (() => { const g = JSON.parse(JSON.stringify(geoMain)); const sc = g.regions.find(r => r.kb_code === "1165000000"); const rg = sc.polys[0]; const a = rg[0], b = rg[1]; const dx = b[0] - a[0], dy = b[1] - a[1], ln = Math.hypot(dx, dy); rg.splice(1, 0, [a[0] + (dx / ln) * 5e-10, a[1] + (dy / ln) * 5e-10]); return g; })(),
        (() => { const g = JSON.parse(JSON.stringify(geoMain)); g.clip_seams[0].poly.splice(1, 0, [...g.clip_seams[0].poly[0]]); return g; })(),
        (() => { const g = JSON.parse(JSON.stringify(geoMain)); const rg = g.clip_seams[0].poly; const a = rg[0], b = rg[1]; const dx = b[0] - a[0], dy = b[1] - a[1], ln = Math.hypot(dx, dy); rg.splice(1, 0, [a[0] + (dx / ln) * 5e-10, a[1] + (dy / ln) * 5e-10]); return g; })(),
      ];
      let r5P101AMalformedSafe = true;
      for (const badGeo of badReplacements) {
        let p1aCalls = 0;
        const emP1A = runEnv({
          fetch: async (u) => {
            if (u.includes("capital_re.json")) { p1aCalls++; return { ok: true, status: 200, json: async () => (p1aCalls === 1 ? histBaseGeo : badGeo) }; }
            return undefined;
          },
        });
        await new Promise(r => setTimeout(r, 20));
        await emP1A.win.openReRegionDrawer("4113500000", null, null, null);
        const pCnt = emP1A.svg.querySelectorAll("path.re-region-path").length;
        const tabCnt = emP1A.svg.querySelectorAll('path.re-region-path[tabindex="0"]').length;
        const cCnt = emP1A.svg.querySelector("#re-land-clip").children.length;
        const wCnt = emP1A.svg.listeners.get("wheel")?.size || 0;
        const mlCnt = emP1A.stage.listeners.get("mouseleave")?.size || 0;
        const dCnt = emP1A.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
        if (pCnt !== 67 || tabCnt < 60 || cCnt !== 67 || wCnt !== 1 || mlCnt !== 1 || dCnt !== 0) r5P101AMalformedSafe = false;
      }
      // R11-P2-03 + R11-P2-02 양성 대조군: (a) 동일 bbox·면적허용 범위 비대칭 슬릿 사각형 양방향 순서 모두 정상 수용(쌍방향 Hausdorff 피복 삭제 변이 3종 모두 살상!), (b) 4,096점 교대 톱니바퀴 O(m) 선형 시간 정상 수용!
      const rectA = [[127.10, 37.35], [127.14, 37.35], [127.14, 37.39], [127.10, 37.39], [127.10, 37.35]];
      const slitB = [[127.10, 37.35], [127.14, 37.35], [127.14, 37.36999], [127.12, 37.36999], [127.12, 37.37001], [127.14, 37.37001], [127.14, 37.39], [127.10, 37.39], [127.10, 37.35]];
      for (const [p1, p2] of [[rectA, slitB], [slitB, rectA]]) {
        const gAsym = JSON.parse(JSON.stringify(geoMain));
        const rA = gAsym.regions.find(r => r.kb_code === "4113500000");
        const rB = gAsym.regions.find(r => r.kb_code === "4127100000");
        rA.polys = [p1]; rA.bbox = [127.10, 37.35, 127.14, 37.39]; rA.centroid = [127.12, 37.37];
        rB.polys = [p2]; rB.bbox = [127.10, 37.35, 127.14, 37.39]; rB.centroid = [127.12, 37.37];
        const emAsym = runEnv({ fetch: async (u) => u.includes("capital_re.json") ? { ok: true, status: 200, json: async () => gAsym } : undefined });
        await new Promise(r => setTimeout(r, 25));
        if (emAsym.svg.querySelectorAll("path.re-region-path").length !== 67) r5P101AMalformedSafe = false;
      }
      {
        const gSaw = JSON.parse(JSON.stringify(geoMain));
        const u = Math.pow(2, -47), h = Math.pow(2, -18), k = 542075855 * u, N = 4096;
        const saw = [];
        for (let i = 0; i < N; i++) saw.push([127 + i * h, 37.46 + i * k + (i % 2 ? -100 : 100) * u]);
        saw.push([127 + N * h, 37.46 + N * k], [127 + N * h, 37.44], [127, 37.44], [...saw[0]]);
        const rBd = gSaw.regions.find(r => r.kb_code === "4113500000");
        rBd.polys = [saw];
        rBd.bbox = [127, 37.44, 127 + N * h, 37.46 + N * k + 100 * u];
        rBd.centroid = [127 + (N * h) / 2, 37.45];
        const tSaw0 = Date.now();
        const emSaw = runEnv({ fetch: async (u2) => u2.includes("capital_re.json") ? { ok: true, status: 200, json: async () => gSaw } : undefined });
        await new Promise(r => setTimeout(r, 35));
        const sawElapsed = Date.now() - tSaw0;
        if (emSaw.svg.querySelectorAll("path.re-region-path").length !== 67 || sawElapsed > 1500) r5P101AMalformedSafe = false;
      }
      // R12-P2-01 + R13/R14: 대상 링 전용 격리 계측(배경 88개 링 합산 배제 → 수직 2차 폴백 변이 살상!) + 5종 복잡도 벤치 + dong_manifest 보존 인덱스 복구 + name/centroid/{toString:null} 인플레이스 롤백 차단!
      {
        let hRing = 0, hValid = 0, hSeg = 0, hCmp = 0;
        const instTpl = mapSrc
          .replace(/function\s+ringHasProperSelfCrossing\s*\(\s*ring\s*\)\s*\{/, (m0) => { hRing++; return m0 + " const __isT = Array.isArray(ring) && ring.length === __R14_TARGET_LEN__; if (__isT) window.__R14_TARGET_RUNS = (window.__R14_TARGET_RUNS || 0) + 1; window.__R14_IN_TARGET = __isT;"; })
          .replace(/function\s+isValidCapitalGeo\s*\(\s*d\s*,\s*expectPrevGeo\s*\)\s*\{/, (m0) => { hValid++; return m0 + " window.__R14_VALID_CALLS = (window.__R14_VALID_CALLS || 0) + 1;"; })
          .replace(/const\s+segsTouchOrCross\s*=\s*\(\s*s1\s*,\s*s2\s*\)\s*=>\s*\{/, (m0) => { hSeg++; return m0 + " if (window.__R14_IN_TARGET) window.__R14_SEG_CHECKS = (window.__R14_SEG_CHECKS || 0) + 1;"; })
          .replace(/const\s+cmpSeg\s*=\s*\(\s*a\s*,\s*b\s*\)\s*=>\s*\{/, (m0) => { hCmp++; return m0 + " if (window.__R14_IN_TARGET) window.__R14_CMP_CALLS = (window.__R14_CMP_CALLS || 0) + 1;"; });
        if (hRing !== 1 || hValid !== 1 || hSeg !== 1 || hCmp !== 1 || instTpl === mapSrc) r5P101AMalformedSafe = false;
        const bboxOfRing = (rg) => {
          let a = 1e9, b = 1e9, c = -1e9, d = -1e9;
          for (const p of rg) { if (p[0] < a) a = p[0]; if (p[1] < b) b = p[1]; if (p[0] > c) c = p[0]; if (p[1] > d) d = p[1]; }
          return [a, b, c, d];
        };
        const mkDiagRing = (N) => {
          const p = Array.from({ length: N + 1 }, (_, i) => [i * (8192 / N), i % 2 ? 3800 : 200]);
          p.push([8192, 0], [0, 0], p[0]);
          return p.map(([x, y]) => [(12707000 + x - y) / 1e5, (3734000 + x + y) / 1e5]);
        };
        const runRingBench = async (ring, expectAccept, maxSeg, maxCmp, waitMs = 45) => {
          const g = JSON.parse(JSON.stringify(geoMain));
          const r = g.regions.find(x => x.kb_code === "4113500000");
          r.polys = [ring];
          r.bbox = bboxOfRing(ring);
          r.centroid = [(r.bbox[0] + r.bbox[2]) / 2, (r.bbox[1] + r.bbox[3]) / 2];
          const instSrc = instTpl.replace("__R14_TARGET_LEN__", () => String(ring.length));
          const t0 = Date.now();
          const em = runEnv({
            mapSrcOverride: instSrc,
            fetch: async (u2) => u2.includes("capital_re.json") ? { ok: true, status: 200, json: async () => g } : undefined,
          });
          await new Promise(res => setTimeout(res, waitMs));
          const pollLimit = Math.max(waitMs, 350);
          while ((Date.now() - t0) < pollLimit) {
            const curP = em.svg.querySelectorAll("path.re-region-path").length;
            const settled = expectAccept ? (curP === 67) : Boolean(em.doc.getElementById("re-map-retry-btn"));
            if (em.win.__R14_VALID_CALLS >= 1 && settled) break;
            await new Promise(res => setTimeout(res, 10));
          }
          const elapsed = Date.now() - t0;
          const pCnt = em.svg.querySelectorAll("path.re-region-path").length;
          const vCalls = em.win.__R14_VALID_CALLS;
          const tRuns = em.win.__R14_TARGET_RUNS;
          const sChecks = em.win.__R14_SEG_CHECKS;
          const cCalls = em.win.__R14_CMP_CALLS;
          const finitePos = (x) => typeof x === "number" && Number.isFinite(x) && x > 0;
          const pathOk = expectAccept ? (pCnt === 67) : (pCnt === 0 && Boolean(em.doc.getElementById("re-map-retry-btn")));
          return Boolean(
            pathOk &&
            vCalls === 1 &&
            tRuns === 1 &&
            finitePos(sChecks) && sChecks <= maxSeg &&
            finitePos(cCalls) && cCalls <= maxCmp &&
            elapsed < 2000
          );
        };
        const diag8192 = mkDiagRing(8192);
        if (!(await runRingBench(diag8192, true, 90000, 220000, 50))) r5P101AMalformedSafe = false;

        // 22.5° 회전 4,096 톱니바퀴 (대상 링 전용 계측)
        const rad225 = 22.5 * Math.PI / 180, ca = Math.cos(rad225), sa = Math.sin(rad225);
        const p225 = Array.from({ length: 4097 }, (_, i) => [i * 2, i % 2 ? 3800 : 200]);
        p225.push([8192, 0], [0, 0], p225[0]);
        const r225Ring = p225.map(([x, y]) => [127.0 + (x * ca - y * sa) / 1e5, 37.3 + (x * sa + y * ca) / 1e5]);
        if (!(await runRingBench(r225Ring, true, 35000, 110000, 45))) r5P101AMalformedSafe = false;

        // R13-P2-01 + R14-P2-02: 수직 전이 클러스터 ladder(2048) (8,196 변) 대상 링 전용 계측 — 2차 우회 폴백 시 sChecks=0으로 즉시 살상!
        const mkLadder = (k) => {
          const row = (y, offset) => Array.from({ length: k }, (_, i) => {
            const x = 127 + (2 * i + offset) * 8e-12;
            const lo = y + (i % 2) * 1e-5, hi = lo + 0.01;
            return i % 2 ? [[x, hi], [x, lo]] : [[x, lo], [x, hi]];
          }).flat();
          const a = row(37.30, 0), b = row(37.33, 1).reverse();
          return [...a, [127.02, a[a.length - 1][1]], [127.02, b[0][1]], ...b, [126.98, b[b.length - 1][1]], [126.98, a[0][1]], a[0]];
        };
        if (!(await runRingBench(mkLadder(2048), true, 120000, 130000, 60))) r5P101AMalformedSafe = false;

        // R13-P2-02 + R14-P2-02: 우선순위 정렬 comb(4096) 대상 링 전용 계측!
        const mkComb = (k) => {
          let rng = 0x9e3779b9;
          const np = () => { rng = (rng ^ (rng << 13)) >>> 0; rng = (rng ^ (rng >>> 17)) >>> 0; rng = (rng ^ (rng << 5)) >>> 0; return rng; };
          const idx = Array.from({ length: k }, (_, i) => ({ i, r: Math.min(np(), np()) })).sort((a, b) => a.r - b.r);
          const pts = [];
          idx.forEach(({ i }, j) => { const y = 3730000 + 4 * j; pts.push([12720000, y], [12700000 + i, y + 1], [12720000, y + 2]); });
          pts.push([12725000, 3730000 + 4 * k - 2], [12725000, 3730000], pts[0]);
          return pts.map(([x, y]) => [x / 1e5, y / 1e5]);
        };
        if (!(await runRingBench(mkComb(4096), true, 180000, 260000, 60))) r5P101AMalformedSafe = false;

        // 대각선 톱니바퀴 자체교차(50번·52번 톱니 교환) 대상 링 전용 계측 즉시 거부 검증!
        const badDiag = diag8192.map(pt => [...pt]);
        const tmpD = badDiag[50]; badDiag[50] = badDiag[52]; badDiag[52] = tmpD;
        if (!(await runRingBench(badDiag, false, 500, 2000, 40))) r5P101AMalformedSafe = false;

        // R14-P1-02: 초기 regions.json 503 + 비표준 코드(4199999999, dong_manifest 보존 포함) 마운트 후 regions 재로드 + 재시도 중 일시 503 → 드로어 오픈 시 settled promise 재사용 없이 정품 4183000000 SVG 교체·4199999999 제거·22개 행정동 복구!
        for (const keepManifest of [false, true]) {
          const altKbGeo = JSON.parse(JSON.stringify(keepManifest ? geoMain : histBaseGeo));
          altKbGeo.regions.find(r => r.kb_code === "4183000000").kb_code = "4199999999";
          if (!keepManifest) delete altKbGeo.meta.dong_manifest;
          let recIdxCalls = 0, recGeoCalls = 0;
          const emIdxRec = runEnv({
            fetch: async (u) => {
              if (u.includes("/api/re/regions.json")) { recIdxCalls++; return recIdxCalls === 1 ? { ok: false, status: 503 } : { ok: true, status: 200, json: async () => regionsIdx }; }
              if (u.includes("capital_re.json")) {
                recGeoCalls++;
                if (recGeoCalls === 1) return { ok: true, status: 200, json: async () => altKbGeo };
                if (keepManifest && recGeoCalls === 2) return { ok: false, status: 503 };
                return { ok: true, status: 200, json: async () => JSON.parse(JSON.stringify(geoMain)) };
              }
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 30));
          await emIdxRec.win.retryLoadReRegions();
          await new Promise(r => setTimeout(r, 25));
          await emIdxRec.win.openReRegionDrawer("4113500000", null, null, null);
          const recDongs = emIdxRec.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
          const has4183Path = Boolean(emIdxRec.svg.querySelector('path[data-kb="4183000000"]'));
          const has4199Path = Boolean(emIdxRec.svg.querySelector('path[data-kb="4199999999"]'));
          if (recDongs !== 22 || !has4183Path || has4199Path || recGeoCalls < (keepManifest ? 3 : 2)) r5P101AMalformedSafe = false;
        }
        // R15-P1-01: retryLoadReRegions 없이 분당구/양평군 직접 클릭(즉시 + 지연 초기 지오 + 일시 503 해제·재복구) 시에도 구 4199999999 SVG 잔존 0건 및 정품 4183000000 교체 검증!
        for (const mode of ["immediate", "delayedGeo", "transient503"]) {
          const altAuto = JSON.parse(JSON.stringify(geoMain));
          altAuto.regions.find(r => r.kb_code === "4183000000").kb_code = "4199999999";
          let autoIdxC = 0, autoGeoC = 0;
          const emAutoRec = runEnv({
            fetch: async (u) => {
              if (u.includes("/api/re/regions.json")) { autoIdxC++; return autoIdxC === 1 ? { ok: false, status: 503 } : { ok: true, status: 200, json: async () => regionsIdx }; }
              if (u.includes("capital_re.json")) {
                autoGeoC++;
                if (autoGeoC === 1) {
                  if (mode === "delayedGeo") await new Promise(r => setTimeout(r, 40));
                  return { ok: true, status: 200, json: async () => altAuto };
                }
                if (mode === "transient503" && autoGeoC === 2) return { ok: false, status: 503 };
                return { ok: true, status: 200, json: async () => JSON.parse(JSON.stringify(geoMain)) };
              }
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, mode === "delayedGeo" ? 5 : 30));
          await emAutoRec.win.openReRegionDrawer(mode === "immediate" ? "4183000000" : "4113500000", null, null, null);
          if (mode === "delayedGeo") await new Promise(r => setTimeout(r, 55));
          if (mode === "transient503") {
            const staleLeft = emAutoRec.svg.querySelectorAll("path.re-region-path").length;
            const hasRetryUi = Boolean(emAutoRec.doc.getElementById("re-map-retry-btn"));
            if (staleLeft !== 0 || !hasRetryUi || emAutoRec.win.__RE_STATE.geo !== null) r5P101AMalformedSafe = false;
            await emAutoRec.win.openReRegionDrawer("4113500000", null, null, null);
          }
          const aDongs = emAutoRec.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
          const a4183 = Boolean(emAutoRec.svg.querySelector('path[data-kb="4183000000"]'));
          const a4199 = Boolean(emAutoRec.svg.querySelector('path[data-kb="4199999999"]'));
          const expectDongs = mode === "immediate" ? 12 : 22;
          if (autoIdxC !== 2 || autoGeoC < (mode === "transient503" ? 3 : 2) || aDongs !== expectDongs || !a4183 || a4199) r5P101AMalformedSafe = false;
        }

        // R16-P1-01: 초기 색인 503 + 비표준 양평군 경로(4199999999 '양평군 상세 보기') 실제 click/Enter/Space 활성화 시 즉시 색인·지오 교체, 12개 동 렌더링, 닫기 시 정품 4183000000 포커스 복구!
        for (const actKind of ["click", "Enter", " "]) {
          const altYp = JSON.parse(JSON.stringify(geoMain));
          altYp.regions.find(r => r.kb_code === "4183000000").kb_code = "4199999999";
          let ypIdxC = 0, ypGeoC = 0;
          const emYpAct = runEnv({
            fetch: async (u) => {
              if (u.includes("/api/re/regions.json")) { ypIdxC++; return ypIdxC === 1 ? { ok: false, status: 503 } : { ok: true, status: 200, json: async () => regionsIdx }; }
              if (u.includes("capital_re.json")) { ypGeoC++; return { ok: true, status: 200, json: async () => (ypGeoC === 1 ? altYp : JSON.parse(JSON.stringify(geoMain))) }; }
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 30));
          const staleYpPath = emYpAct.svg.querySelector('path[data-kb="4199999999"]');
          if (!staleYpPath) { r5P101AMalformedSafe = false; continue; }
          staleYpPath.focus();
          if (actKind === "click") staleYpPath.dispatch("click", { stopPropagation() {} });
          else staleYpPath.dispatch("keydown", { key: actKind, preventDefault() {} });
          await new Promise(r => setTimeout(r, 45));
          const ypDongs = emYpAct.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
          const yp4183 = emYpAct.svg.querySelector('path[data-kb="4183000000"]');
          const yp4199 = emYpAct.svg.querySelector('path[data-kb="4199999999"]');
          emYpAct.win.closeReRegionDrawer();
          const ypFocusOk = Boolean(yp4183 && emYpAct.doc.activeElement === yp4183);
          if (ypIdxC !== 2 || ypGeoC !== 2 || ypDongs !== 12 || !yp4183 || yp4199 || !ypFocusOk) r5P101AMalformedSafe = false;
        }

        // R16-P1-02 (a): 초기 지오 지연 실패(503·네트워크 예외·JSON 구문오류)가 자동 복구된 정상 67경로 지도를 비활성화하거나 오류 오버레이를 띄우지 않음!
        for (const failMode of ["http503", "netErr", "badJson"]) {
          let releaseInitGeo;
          const initGeoGate = new Promise(r => { releaseInitGeo = r; });
          let lfIdxC = 0, lfGeoC = 0;
          const emLateFail = runEnv({
            fetch: async (u) => {
              if (u.includes("/api/re/regions.json")) { lfIdxC++; return lfIdxC === 1 ? { ok: false, status: 503 } : { ok: true, status: 200, json: async () => regionsIdx }; }
              if (u.includes("capital_re.json")) {
                lfGeoC++;
                if (lfGeoC === 1) {
                  await initGeoGate;
                  if (failMode === "http503") return { ok: false, status: 503 };
                  if (failMode === "netErr") throw new Error("Simulated late network failure");
                  return { ok: true, status: 200, json: async () => { throw new SyntaxError("Bad JSON"); } };
                }
                return { ok: true, status: 200, json: async () => JSON.parse(JSON.stringify(geoMain)) };
              }
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 15));
          await emLateFail.win.openReRegionDrawer("4113500000", null, null, null);
          releaseInitGeo();
          await new Promise(r => setTimeout(r, 30));
          const lfHealthy = Boolean(
            emLateFail.svg.querySelectorAll("path.re-region-path").length === 67 &&
            !emLateFail.doc.getElementById("re-map-load-error") &&
            emLateFail.zoomInBtn.disabled === false
          );
          if (!lfHealthy) r5P101AMalformedSafe = false;
        }

        // R16-P1-02 (b): 중첩 강제 지오 교체(reqGen 2·3)가 두 실패 순서(2→3, 3→2) 모두 구 4199999999 SVG를 완전 해제(0경로·null geo·재시도 버튼)!
        for (const failFirst of ["older", "newer"]) {
          const altOv = JSON.parse(JSON.stringify(geoMain));
          altOv.regions.find(r => r.kb_code === "4183000000").kb_code = "4199999999";
          let rel2, rel3, ovIdxC = 0, ovGeoC = 0;
          const gate2 = new Promise(r => { rel2 = r; });
          const gate3 = new Promise(r => { rel3 = r; });
          const emOv = runEnv({
            fetch: async (u) => {
              if (u.includes("/api/re/regions.json")) { ovIdxC++; return ovIdxC === 1 ? { ok: false, status: 503 } : { ok: true, status: 200, json: async () => regionsIdx }; }
              if (u.includes("capital_re.json")) {
                ovGeoC++;
                if (ovGeoC === 1) return { ok: true, status: 200, json: async () => altOv };
                if (ovGeoC === 2) { await gate2; return { ok: false, status: 503 }; }
                if (ovGeoC === 3) { await gate3; return { ok: false, status: 503 }; }
                return { ok: true, status: 200, json: async () => JSON.parse(JSON.stringify(geoMain)) };
              }
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 25));
          const pManual = emOv.win.retryLoadReRegions();
          await new Promise(r => setTimeout(r, 10));
          // 중첩 2차 강제 지오 요청 유발(altOv에서 dong_manifest 제거하여 ensureDistrictDongs가 forceReload=true 호출)
          delete emOv.win.__RE_STATE.geo.meta.dong_manifest;
          const pDrawerOv = emOv.win.openReRegionDrawer("4113500000", null, null, null);
          await new Promise(r => setTimeout(r, 10));
          if (failFirst === "older") { rel2(); await new Promise(r => setTimeout(r, 10)); rel3(); }
          else { rel3(); await new Promise(r => setTimeout(r, 10)); rel2(); }
          await Promise.all([pManual, pDrawerOv]);
          await new Promise(r => setTimeout(r, 15));
          const ovSettledClean = Boolean(
            emOv.win.__RE_STATE.regionsReady === true &&
            emOv.win.__RE_STATE.geoPromise === null &&
            emOv.win.__RE_STATE.geo === null &&
            emOv.svg.querySelectorAll("path.re-region-path").length === 0 &&
            emOv.doc.getElementById("re-map-retry-btn")
          );
          if (!ovSettledClean || ovGeoC < 3) r5P101AMalformedSafe = false;
        }

        // R16-P1-03: 지연된 이전 색인 요청(분당구)이 닫힌 뒤 새 색인(강남구 run_id) 완료 후 도착(503 또는 구세대 run 16)해도 최신 세대·활성 지오를 덮어쓰지 않음!
        for (const lateIdxKind of ["http503", "staleRun16"]) {
          let relLateIdx, liCalls = 0;
          const lateIdxGate = new Promise(r => { relLateIdx = r; });
          const staleIdxPayload = JSON.parse(JSON.stringify(regionsIdx));
          staleIdxPayload.run_id = Math.max(1, Number(regionsIdx.run_id) - 1);
          staleIdxPayload.release_tag = "re_run_prev_stale";
          const emIdxOrder = runEnv({
            fetch: async (u) => {
              if (u.includes("/api/re/regions.json")) {
                liCalls++;
                if (liCalls === 1) return { ok: false, status: 503 };
                if (liCalls === 2) {
                  await lateIdxGate;
                  return lateIdxKind === "http503" ? { ok: false, status: 503 } : { ok: true, status: 200, json: async () => staleIdxPayload };
                }
                return { ok: true, status: 200, json: async () => regionsIdx };
              }
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 25));
          const pBdLate = emIdxOrder.win.openReRegionDrawer("4113500000", null, null, null);
          await new Promise(r => setTimeout(r, 10));
          emIdxOrder.win.closeReRegionDrawer();
          await emIdxOrder.win.openReRegionDrawer("1168000000", null, null, null);
          relLateIdx();
          await pBdLate;
          await new Promise(r => setTimeout(r, 15));
          const idxPreserved = Boolean(
            emIdxOrder.win.__RE_STATE.regionsReady === true &&
            emIdxOrder.win.__RE_STATE.runId === Number(regionsIdx.run_id) &&
            emIdxOrder.win.__RE_STATE.releaseTag === regionsIdx.release_tag &&
            emIdxOrder.win.__RE_STATE.regionsList.length === 67
          );
          if (!idxPreserved) r5P101AMalformedSafe = false;
        }

        // R16-P2-01: 규제 윤곽선 활성화 상태에서 구세대 샤드 불일치 → 자동 색인 재로드 503 실패 시 잔여 규제 윤곽선(40개) 즉시 0개로 소거!
        {
          let regIdxC = 0;
          const bdBkt = allDetails["4113500000"].detail_bucket;
          const staleBdShard = JSON.parse(JSON.stringify(detailsByBkt[bdBkt]));
          Object.values(staleBdShard).forEach((d) => { d.run_id = Math.max(1, Number(regionsIdx.run_id) - 1); d.release_tag = "re_run_prev_stale"; });
          const emRegClr = runEnv({
            fetch: async (u) => {
              if (u.includes("/api/re/regions.json")) { regIdxC++; return regIdxC === 1 ? { ok: true, status: 200, json: async () => regionsIdx } : { ok: false, status: 503 }; }
              if (u.includes(`/api/re/details/${bdBkt}.json`)) return { ok: true, status: 200, json: async () => staleBdShard };
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 25));
          const regBefore = emRegClr.svg.querySelectorAll(".re-reg-outline").length;
          await emRegClr.win.openReRegionDrawer("4113500000", null, null, null);
          const regAfter = emRegClr.svg.querySelectorAll(".re-reg-outline").length;
          if (regBefore <= 0 || regAfter !== 0 || emRegClr.win.__RE_STATE.regionsReady !== false) r5P101AMalformedSafe = false;
        }

        // R16-P2-02: 비지도 페이지(/re/screener/, #re-map-svg 없음)에서도 retryLoadReRegions() 호출 시 무효 대체 geo(4199999999)를 정품 geo(4183000000)로 즉시 교체!
        {
          const altScr = JSON.parse(JSON.stringify(geoMain));
          altScr.regions.find(r => r.kb_code === "4183000000").kb_code = "4199999999";
          let scIdxC = 0, scGeoC = 0;
          const scById = {
            "re-drawer": { hidden: true, classList: { add(){}, remove(){}, contains(){ return false; } }, offsetWidth: 0, querySelectorAll: () => [], addEventListener(){}, removeEventListener(){} },
            "re-drawer-veil": { hidden: true, addEventListener(){}, removeEventListener(){} },
            "re-drawer-head": { innerHTML: "" },
            "re-drawer-body": { innerHTML: "" },
          };
          const scDoc = {
            readyState: "complete",
            documentElement: { classList: { add(){}, remove(){} }, getAttribute: () => null },
            body: { getAttribute: (k) => (k === "data-static-build" ? "1" : ""), classList: { add(){}, remove(){} }, children: [] },
            activeElement: null,
            getElementById: (id) => scById[id] || null,
            querySelector: () => null,
            querySelectorAll: () => [],
            addEventListener() {},
            removeEventListener() {},
            createElement: () => ({ style: {}, classList: { add(){}, remove(){} }, setAttribute(){}, appendChild(){} }),
          };
          const scWin = { innerWidth: 1280, innerHeight: 800, location: { search: "?region=4113500000" }, addEventListener(){}, removeEventListener(){}, dispatchEvent(){} };
          const scFetch = async (u) => {
            if (u.includes("/api/re/regions.json")) { scIdxC++; return scIdxC <= 2 ? { ok: false, status: 503 } : { ok: true, status: 200, json: async () => regionsIdx }; }
            if (u.includes("capital_re.json")) { scGeoC++; return { ok: true, status: 200, json: async () => (scGeoC === 1 ? altScr : JSON.parse(JSON.stringify(geoMain))) }; }
            return { ok: false, status: 503 };
          };
          vm.runInNewContext(mapSrc, { window: scWin, document: scDoc, fetch: scFetch, console, CustomEvent: class{}, AbortController, URLSearchParams, Map, Set, Number, Math, String, Array, Object, Boolean, Error, Int32Array, Float64Array, BigUint64Array, BigInt, setTimeout, clearTimeout });
          await new Promise(r => setTimeout(r, 35));
          scWin.closeReRegionDrawer();
          const scHadAltBefore = Boolean(scWin.__RE_STATE.geo && scWin.__RE_STATE.geo.regions.some(r => r.kb_code === "4199999999"));
          await scWin.retryLoadReRegions();
          const scHas4183 = Boolean(scWin.__RE_STATE.geo && scWin.__RE_STATE.geo.regions.some(r => r.kb_code === "4183000000"));
          const scHas4199 = Boolean(scWin.__RE_STATE.geo && scWin.__RE_STATE.geo.regions.some(r => r.kb_code === "4199999999"));
          if (!scHadAltBefore || !scHas4183 || scHas4199 || !scWin.__RE_STATE.regionsReady) r5P101AMalformedSafe = false;
        }

        // R16-P2-03: 66개(양평 누락)·중복 67개(양평 대체) regions.json 차단 + 객체 .length(67·0) Proxy state.regionsList 강제변환 0회 거부!
        {
          for (const badIdxKind of ["missing66", "dup67"]) {
            const badIdx = JSON.parse(JSON.stringify(regionsIdx));
            if (badIdxKind === "missing66") {
              badIdx.items = badIdx.items.filter(x => x.kb_code !== "4183000000");
            } else {
              const ypI = badIdx.items.findIndex(x => x.kb_code === "4183000000");
              badIdx.items[ypI] = JSON.parse(JSON.stringify(badIdx.items.find(x => x.kb_code === "4113500000")));
            }
            const emBadIdx = runEnv({
              fetch: async (u) => u.includes("/api/re/regions.json") ? { ok: true, status: 200, json: async () => badIdx } : undefined,
            });
            await new Promise(r => setTimeout(r, 25));
            if (emBadIdx.win.__RE_STATE.regionsReady !== false || emBadIdx.win.__RE_STATE.regionsList.length !== 0) r5P101AMalformedSafe = false;
          }
          for (const fakeLen of [67, 0]) {
            let rlCoerce = 0;
            const emRlProxy = runEnv({});
            await new Promise(r => setTimeout(r, 25));
            const lenObj = { toString() { rlCoerce++; return String(fakeLen); }, valueOf() { rlCoerce++; return fakeLen; } };
            emRlProxy.win.__RE_STATE.regionsList = new Proxy(emRlProxy.win.__RE_STATE.regionsList, { get(tg, k) { return k === "length" ? lenObj : tg[k]; } });
            const altRlGeo = JSON.parse(JSON.stringify(geoMain));
            altRlGeo.regions.find(r => r.kb_code === "4183000000").kb_code = "4199999999";
            // 재검증 시 Proxy .length를 0회 강제변환으로 거부해야 함(기존 정상 geo도 무효 regionsList 앞에서는 통과 불가)!
            let rlThemeHits = 0;
            const emRlRb = runEnv({
              onWinAddListener: (t) => {
                if (t === "krx:themechange" && ++rlThemeHits === 2) {
                  emRlRb.win.__RE_STATE.regionsList = new Proxy(emRlRb.win.__RE_STATE.regionsList, { get(tg, k) { return k === "length" ? lenObj : tg[k]; } });
                  throw new Error("regionsList proxy fault");
                }
              },
              fetch: async (u) => {
                if (!u.includes("capital_re.json")) return undefined;
                return { ok: true, status: 200, json: async () => JSON.parse(JSON.stringify(rlThemeHits === 0 ? histBaseGeo : geoMain)) };
              },
            });
            await new Promise(r => setTimeout(r, 25));
            await emRlRb.win.openReRegionDrawer("4113500000", null, null, null);
            if (emRlRb.svg.querySelectorAll("path.re-region-path").length !== 0 || emRlRb.win.__RE_STATE.geo !== null || rlCoerce !== 0) r5P101AMalformedSafe = false;
          }
        }

        // R14-P1-01 + R14-P2-01 + R15-P2-01 + R16-P2-04: 정상 마운트 후 state.geo 인플레이스 변조 8종(고정 + 상태변이 1회차 정품→2회차 객체 length Proxy regions/ring 포함, 강제변환 0회!) + theme 예외 시 롤백 거부·0경로·컨트롤 비활성·재시도 UI 및 후속 복구!
        for (const mutKind of ["ring", "deleteName", "extraCentroid", "nullToString", "proxyLength", "proxyRingLength", "statefulProxyLength", "statefulProxyRingLength"]) {
          let mutRbHits = 0, mutRbGeoC = 0, mutPrevRef = null, mutCoerceCount = 0;
          const emMutRb = runEnv({
            onWinAddListener: (t) => {
              if (t === "krx:themechange" && ++mutRbHits === 2) {
                if (mutKind === "nullToString" && mutPrevRef) {
                  mutPrevRef.regions.find(r => r.kb_code === "4113500000").bbox[0] = { toString: null };
                } else if ((mutKind === "proxyLength" || mutKind === "statefulProxyLength") && mutPrevRef) {
                  let reads = 0;
                  const lenObj = { toString() { mutCoerceCount++; return "67"; }, valueOf() { mutCoerceCount++; return 67; } };
                  mutPrevRef.regions = new Proxy(mutPrevRef.regions, {
                    get(tg, k) {
                      if (k === "length") {
                        reads++;
                        if (mutKind === "statefulProxyLength" && reads === 1) return 67;
                        return lenObj;
                      }
                      return tg[k];
                    },
                  });
                } else if ((mutKind === "proxyRingLength" || mutKind === "statefulProxyRingLength") && mutPrevRef) {
                  const bdR = mutPrevRef.regions.find(r => r.kb_code === "4113500000");
                  const rLen = bdR.polys[0].length;
                  let reads = 0;
                  const lenObj = { toString() { mutCoerceCount++; return String(rLen); }, valueOf() { mutCoerceCount++; return rLen; } };
                  bdR.polys[0] = new Proxy(bdR.polys[0], {
                    get(tg, k) {
                      if (k === "length") {
                        reads++;
                        if (mutKind === "statefulProxyRingLength" && reads === 1) return rLen;
                        return lenObj;
                      }
                      return tg[k];
                    },
                  });
                }
                throw new Error("mutated rollback theme fault");
              }
            },
            fetch: async (u) => {
              if (!u.includes("capital_re.json")) return undefined;
              mutRbGeoC++;
              if (mutRbGeoC === 1) {
                mutPrevRef = JSON.parse(JSON.stringify(histBaseGeo));
                return { ok: true, status: 200, json: async () => mutPrevRef };
              }
              return { ok: true, status: 200, json: async () => JSON.parse(JSON.stringify(geoMain)) };
            },
          });
          await new Promise(r => setTimeout(r, 25));
          const bdMut = emMutRb.win.__RE_STATE.geo.regions.find(r => r.kb_code === "4113500000");
          if (mutKind === "ring") bdMut.polys[0][2] = [...bdMut.polys[0][0]];
          else if (mutKind === "deleteName") delete bdMut.name;
          else if (mutKind === "extraCentroid") bdMut.centroid.push(0);
          await emMutRb.win.openReRegionDrawer("4113500000", null, null, null);
          const midClean = Boolean(
            emMutRb.svg.querySelectorAll("path.re-region-path").length === 0 &&
            emMutRb.doc.getElementById("re-map-retry-btn") &&
            emMutRb.win.__RE_STATE.geo === null &&
            emMutRb.zoomInBtn.disabled === true
          );
          await emMutRb.win.openReRegionDrawer("4113500000", null, null, null);
          const recOk = emMutRb.svg.querySelectorAll("path.re-region-path").length === 67 && !emMutRb.doc.getElementById("re-map-retry-btn");
          if (!midClean || !recOk || mutCoerceCount !== 0) r5P101AMalformedSafe = false;
        }

        // R17 (R16 P1-01): 비지도 스크리너(?region=4113500000) 첫 복구(초기 색인만 503, 이후 모두 정상) 시 capital_re.json + 분당 22개 행정동 정상 로드!
        {
          let s1IdxC = 0, s1GeoC = 0;
          const emScrFirst = runEnv({
            noMapSvg: true,
            search: "?region=4113500000",
            fetch: async (u) => {
              if (u.includes("/api/re/regions.json")) { s1IdxC++; return s1IdxC === 1 ? { ok: false, status: 503 } : { ok: true, status: 200, json: async () => regionsIdx }; }
              if (u.includes("capital_re.json")) { s1GeoC++; return { ok: true, status: 200, json: async () => JSON.parse(JSON.stringify(geoMain)) }; }
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 55));
          const s1Mm = emScrFirst.doc.getElementById("re-drawer-minimap");
          const s1Dongs = s1Mm ? s1Mm.querySelectorAll("path.re-dong-poly[data-admin-dong]").length : 0;
          if (s1IdxC !== 2 || s1GeoC < 1 || s1Dongs !== 22 || emScrFirst.win.__RE_STATE.runId !== Number(regionsIdx.run_id)) r5P101AMalformedSafe = false;
        }

        // R17 (R16 P1-02): 취소된 분당구 샤드 지연 완료가 진행 중인 강남구 색인 세대(gen 2)를 무효화하지 않고 run 17·22동 정상 완료!
        {
          const bdBktC = allDetails["4113500000"].detail_bucket;
          const gnBktC = allDetails["1168000000"].detail_bucket;
          const prevIdx16 = JSON.parse(JSON.stringify(regionsIdx));
          prevIdx16.run_id = Math.max(1, Number(regionsIdx.run_id) - 1);
          prevIdx16.release_tag = "re_run_prev_16";
          let relBdShard, relGnIdx, cIdxC = 0, cBdShardC = 0;
          const bdShardGate = new Promise(r => { relBdShard = r; });
          const gnIdxGate = new Promise(r => { relGnIdx = r; });
          const emCanShard = runEnv({
            fetch: async (u) => {
              if (u.includes("/api/re/regions.json")) {
                cIdxC++;
                if (cIdxC === 1) return { ok: true, status: 200, json: async () => prevIdx16 };
                await gnIdxGate;
                return { ok: true, status: 200, json: async () => regionsIdx };
              }
              if (u.includes(`/api/re/details/${bdBktC}.json`)) {
                cBdShardC++;
                await bdShardGate;
                return { ok: true, status: 200, json: async () => detailsByBkt[bdBktC] };
              }
              if (u.includes(`/api/re/details/${gnBktC}.json`)) return { ok: true, status: 200, json: async () => detailsByBkt[gnBktC] };
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 25));
          const pBdCan = emCanShard.win.openReRegionDrawer("4113500000", null, null, null);
          await new Promise(r => setTimeout(r, 10));
          emCanShard.win.closeReRegionDrawer();
          const pGnRun = emCanShard.win.openReRegionDrawer("1168000000", null, null, null);
          await new Promise(r => setTimeout(r, 15));
          relBdShard();
          await pBdCan;
          await new Promise(r => setTimeout(r, 10));
          relGnIdx();
          await pGnRun;
          const cGnDongs = emCanShard.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
          if (emCanShard.win.__RE_STATE.runId !== Number(regionsIdx.run_id) || cGnDongs !== 22 || cIdxC !== 2) r5P101AMalformedSafe = false;
        }

        // R17 (R16 P1-03): 대체된 수동 재시도(geo req 2 보류 + req 3 실패) 후 #re-map-retry-btn 첫 클릭 즉시 새 재시도(req 4)로 67경로 복구 + 구 HTTP 200 {} 즉시 종료!
        {
          const altR16 = JSON.parse(JSON.stringify(geoMain));
          altR16.regions.find(r => r.kb_code === "4183000000").kb_code = "4199999999";
          const bdBktR16 = allDetails["4113500000"].detail_bucket;
          const staleBd16 = JSON.parse(JSON.stringify(detailsByBkt[bdBktR16]));
          Object.values(staleBd16).forEach((d) => { d.run_id = Math.max(1, Number(regionsIdx.run_id) - 1); d.release_tag = "re_run_prev_16"; });
          let relGeo2, r16IdxC = 0, r16GeoC = 0, bdDetC = 0;
          const geo2Gate = new Promise(r => { relGeo2 = r; });
          const emSupRetry = runEnv({
            fetch: async (u) => {
              if (u.includes("/api/re/regions.json")) { r16IdxC++; return r16IdxC === 1 ? { ok: false, status: 503 } : { ok: true, status: 200, json: async () => regionsIdx }; }
              if (u.includes("capital_re.json")) {
                r16GeoC++;
                if (r16GeoC === 1) return { ok: true, status: 200, json: async () => altR16 };
                if (r16GeoC === 2) { await geo2Gate; return { ok: true, status: 200, json: async () => ({}) }; }
                if (r16GeoC === 3) return { ok: false, status: 503 };
                return { ok: true, status: 200, json: async () => JSON.parse(JSON.stringify(geoMain)) };
              }
              if (u.includes(`/api/re/details/${bdBktR16}.json`)) {
                bdDetC++;
                return { ok: true, status: 200, json: async () => (bdDetC === 1 ? staleBd16 : detailsByBkt[bdBktR16]) };
              }
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 25));
          const pRetryOld = emSupRetry.win.retryLoadReRegions();
          await new Promise(r => setTimeout(r, 15));
          await emSupRetry.win.openReRegionDrawer("4113500000", null, null, null);
          emSupRetry.win.closeReRegionDrawer();
          await pRetryOld;
          const mapBtn1 = emSupRetry.doc.getElementById("re-map-retry-btn");
          if (mapBtn1) mapBtn1.dispatch("click");
          await new Promise(r => setTimeout(r, 35));
          relGeo2();
          await new Promise(r => setTimeout(r, 15));
          if (!mapBtn1 || r16GeoC < 4 || emSupRetry.svg.querySelectorAll("path.re-region-path").length !== 67) r5P101AMalformedSafe = false;
        }

        // R17 (R16 P1-04): run 17 확인 후 구세대 run 16 샤드·색인이 도착해도 클라이언트 high-water mark(17) 다운그레이드 차단 + 구 상세 캐싱 0건!
        {
          const sdBkt = allDetails["1120000000"].detail_bucket;
          const staleIdx16 = JSON.parse(JSON.stringify(regionsIdx));
          staleIdx16.run_id = Math.max(1, Number(regionsIdx.run_id) - 1);
          staleIdx16.release_tag = "re_run_prev_16";
          const staleSdShard = JSON.parse(JSON.stringify(detailsByBkt[sdBkt]));
          Object.values(staleSdShard).forEach((d) => { d.run_id = staleIdx16.run_id; d.release_tag = staleIdx16.release_tag; });
          let dgIdxC = 0, dgLoadedEvents = 0;
          const emNoDowngrade = runEnv({
            fetch: async (u) => {
              if (u.includes("/api/re/regions.json")) { dgIdxC++; return { ok: true, status: 200, json: async () => (dgIdxC === 1 ? regionsIdx : staleIdx16) }; }
              if (u.includes(`/api/re/details/${sdBkt}.json`)) return { ok: true, status: 200, json: async () => staleSdShard };
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 25));
          emNoDowngrade.win.addEventListener("re-regions-loaded", () => { dgLoadedEvents++; });
          await emNoDowngrade.win.openReRegionDrawer("1120000000", null, null, null);
          const dgOk = Boolean(
            emNoDowngrade.win.__RE_STATE.runId === Number(regionsIdx.run_id) &&
            emNoDowngrade.win.__RE_STATE.regionsReady === true &&
            !emNoDowngrade.win.__RE_STATE.detailCache["1120000000"] &&
            dgLoadedEvents === 0 &&
            emNoDowngrade.doc.getElementById("re-drawer-retry")
          );
          if (!dgOk) r5P101AMalformedSafe = false;
        }

        // R17 (R16 P2-01): ?region=4113500000 지연 초기 지오 중 사용자가 서초구(1165000000)를 열고 닫은 뒤 초기 지오가 완료되어도 분당구 드로어를 강제 재오픈하지 않음!
        {
          let relUrlGeo, uIdxC = 0, uGeoC = 0;
          const urlGeoGate = new Promise(r => { relUrlGeo = r; });
          const emUrlNoReopen = runEnv({
            search: "?region=4113500000",
            fetch: async (u) => {
              if (u.includes("/api/re/regions.json")) { uIdxC++; return uIdxC === 1 ? { ok: false, status: 503 } : { ok: true, status: 200, json: async () => regionsIdx }; }
              if (u.includes("capital_re.json")) {
                uGeoC++;
                if (uGeoC === 1) { await urlGeoGate; return { ok: true, status: 200, json: async () => JSON.parse(JSON.stringify(geoMain)) }; }
                return { ok: true, status: 200, json: async () => JSON.parse(JSON.stringify(geoMain)) };
              }
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 15));
          await emUrlNoReopen.win.openReRegionDrawer("1165000000", null, null, null);
          emUrlNoReopen.win.closeReRegionDrawer();
          relUrlGeo();
          await new Promise(r => setTimeout(r, 30));
          if (emUrlNoReopen.doc.getElementById("re-drawer").hidden !== true || emUrlNoReopen.win.__RE_STATE.selectedKb === "4113500000") r5P101AMalformedSafe = false;
        }

        // R17 (R16 P2-02): 비표준 양평(4199999999) 드로어를 색인 복구 직후·지오 교체 완료 전 닫아도 re-regions-loaded 발송·selectedKb=4183000000·지오 완료 후 4183000000 포커스 보존!
        {
          const altP202 = JSON.parse(JSON.stringify(geoMain));
          altP202.regions.find(r => r.kb_code === "4183000000").kb_code = "4199999999";
          let relP202Geo, p202IdxC = 0, p202GeoC = 0, p202LoadedOk = false;
          const p202GeoGate = new Promise(r => { relP202Geo = r; });
          const emP202 = runEnv({
            fetch: async (u) => {
              if (u.includes("/api/re/regions.json")) { p202IdxC++; return p202IdxC === 1 ? { ok: false, status: 503 } : { ok: true, status: 200, json: async () => regionsIdx }; }
              if (u.includes("capital_re.json")) {
                p202GeoC++;
                if (p202GeoC === 1) return { ok: true, status: 200, json: async () => altP202 };
                await p202GeoGate;
                return { ok: true, status: 200, json: async () => JSON.parse(JSON.stringify(geoMain)) };
              }
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 25));
          emP202.win.addEventListener("re-regions-loaded", (ev) => { if (ev && ev.detail && ev.detail.ok) p202LoadedOk = true; });
          const staleP202 = emP202.svg.querySelector('path[data-kb="4199999999"]');
          if (staleP202) { staleP202.focus(); staleP202.dispatch("click", { stopPropagation() {} }); }
          await new Promise(r => setTimeout(r, 15));
          emP202.win.closeReRegionDrawer();
          relP202Geo();
          await new Promise(r => setTimeout(r, 30));
          const freshP202 = emP202.svg.querySelector('path[data-kb="4183000000"]');
          if (!p202LoadedOk || emP202.win.__RE_STATE.selectedKb !== "4183000000" || !freshP202 || emP202.doc.activeElement !== freshP202) r5P101AMalformedSafe = false;
        }

        // R17 (R16 P2-03): 색인 재로드 실패 시 규제 윤곽선뿐 아니라 67개 <desc> 접근성 설명도 중립 요약으로 초기화되고 활성 툴팁 즉시 숨김!
        {
          let p203IdxC = 0;
          const emDescClr = runEnv({
            fetch: async (u) => {
              if (u.includes("/api/re/regions.json")) { p203IdxC++; return p203IdxC === 1 ? { ok: true, status: 200, json: async () => regionsIdx } : { ok: false, status: 503 }; }
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 25));
          const bdP203 = emDescClr.svg.querySelector('path[data-kb="4113500000"]');
          if (bdP203) bdP203.dispatch("focus");
          const descBefore = emDescClr.doc.getElementById("re-reg-desc-4113500000")?.textContent || "";
          await emDescClr.win.retryLoadReRegions();
          const descAfter = emDescClr.doc.getElementById("re-reg-desc-4113500000")?.textContent || "";
          const tipHiddenAfter = emDescClr.tip.hidden === true;
          if (!descBefore.includes("억") || descAfter.includes("억") || !descAfter.includes("요약") || !tipHiddenAfter) r5P101AMalformedSafe = false;
        }

        // R17 (R16 P2-04 + P2-05): (a) 4회차 이후 0-반환 상태변이 Proxy(polys·polys[0]) 롤백 거부·강제변환 0회 + (b) 수신 후보 지오 2회차 변이 Proxy 거부 시 이전 정상 histBaseGeo 보존!
        for (const lateTarget of ["polys", "ring"]) {
          let lHits = 0, lGeoC = 0, lPrevRef = null, lCoerce = 0;
          const emLateProxy = runEnv({
            onWinAddListener: (t) => {
              if (t === "krx:themechange" && ++lHits === 2 && lPrevRef) {
                const bdL = lPrevRef.regions.find(r => r.kb_code === "4113500000");
                let reads = 0;
                const zeroObj = { toString() { lCoerce++; return "0"; }, valueOf() { lCoerce++; return 0; } };
                if (lateTarget === "polys") {
                  const realL = bdL.polys.length;
                  bdL.polys = new Proxy(bdL.polys, { get(tg, k) { if (k === "length") { reads++; return reads <= 3 ? realL : zeroObj; } return tg[k]; } });
                } else {
                  const realL = bdL.polys[0].length;
                  bdL.polys[0] = new Proxy(bdL.polys[0], { get(tg, k) { if (k === "length") { reads++; return reads <= 3 ? realL : zeroObj; } return tg[k]; } });
                }
                throw new Error("late read-4 proxy fault");
              }
            },
            fetch: async (u) => {
              if (!u.includes("capital_re.json")) return undefined;
              lGeoC++;
              if (lGeoC === 1) { lPrevRef = JSON.parse(JSON.stringify(histBaseGeo)); return { ok: true, status: 200, json: async () => lPrevRef }; }
              return { ok: true, status: 200, json: async () => JSON.parse(JSON.stringify(geoMain)) };
            },
          });
          await new Promise(r => setTimeout(r, 25));
          await emLateProxy.win.openReRegionDrawer("4113500000", null, null, null);
          const lpRejected = Boolean(
            lCoerce === 0 &&
            emLateProxy.svg.querySelectorAll("path.re-region-path").length === 0 &&
            emLateProxy.win.__RE_STATE.geo === null &&
            emLateProxy.zoomInBtn.disabled === true &&
            emLateProxy.doc.getElementById("re-map-retry-btn")
          );
          if (!lpRejected) r5P101AMalformedSafe = false;
        }
        {
          let incGeoC = 0, incCoerce = 0, incHistRef = null;
          const emIncProxy = runEnv({
            fetch: async (u) => {
              if (!u.includes("capital_re.json")) return undefined;
              incGeoC++;
              if (incGeoC === 1) { incHistRef = JSON.parse(JSON.stringify(histBaseGeo)); return { ok: true, status: 200, json: async () => incHistRef }; }
              const cand = JSON.parse(JSON.stringify(geoMain));
              const bdC = cand.regions.find(r => r.kb_code === "4113500000");
              const realL = bdC.polys[0].length;
              let reads = 0;
              const objLen = { toString() { incCoerce++; return String(realL); }, valueOf() { incCoerce++; return realL; } };
              bdC.polys[0] = new Proxy(bdC.polys[0], { get(tg, k) { if (k === "length") { reads++; return reads === 1 ? realL : objLen; } return tg[k]; } });
              return { ok: true, status: 200, json: async () => cand };
            },
          });
          await new Promise(r => setTimeout(r, 25));
          await emIncProxy.win.openReRegionDrawer("4113500000", null, null, null);
          const incKeptPrev = Boolean(
            incCoerce === 0 &&
            emIncProxy.win.__RE_STATE.geo === incHistRef &&
            emIncProxy.svg.querySelectorAll("path.re-region-path").length === 67 &&
            !emIncProxy.doc.getElementById("re-map-retry-btn")
          );
          if (!incKeptPrev) r5P101AMalformedSafe = false;
        }

        // R18 (R17-P1-01): 성동구(1120000000) 드로어가 run 16 상세 수령 후 seoul_dongs 대기 도중 색인이 run 17로 승급하면 run 16 상세를 절대 발행하지 않고 run 17로 재동기화!
        {
          const sdBkt18 = allDetails["1120000000"].detail_bucket;
          const idx16R18 = JSON.parse(JSON.stringify(regionsIdx));
          idx16R18.run_id = Math.max(1, Number(regionsIdx.run_id) - 1);
          idx16R18.release_tag = "re_run_prev_16";
          const sdShard16 = JSON.parse(JSON.stringify(detailsByBkt[sdBkt18]));
          Object.values(sdShard16).forEach((d) => { d.run_id = idx16R18.run_id; d.release_tag = idx16R18.release_tag; });
          let relIdx17, relSdDongs, p101IdxC = 0, p101GeoC = 0;
          const idx17Gate = new Promise(r => { relIdx17 = r; });
          const sdDongsGate = new Promise(r => { relSdDongs = r; });
          const selEvents = [];
          const emStaleDet = runEnv({
            fetch: async (u) => {
              if (u.includes("/api/re/regions.json")) {
                p101IdxC++;
                if (p101IdxC === 1) return { ok: true, status: 200, json: async () => idx16R18 };
                await idx17Gate;
                return { ok: true, status: 200, json: async () => regionsIdx };
              }
              if (u.includes("capital_re.json")) {
                p101GeoC++;
                if (p101GeoC === 1) return { ok: false, status: 503 };
                return { ok: true, status: 200, json: async () => JSON.parse(JSON.stringify(geoMain)) };
              }
              if (u.includes(`/api/re/details/${sdBkt18}.json`)) {
                const isV17 = u.includes(encodeURIComponent(regionsIdx.release_tag));
                return { ok: true, status: 200, json: async () => (isV17 ? detailsByBkt[sdBkt18] : sdShard16) };
              }
              if (u.includes("seoul_dongs.json")) {
                await sdDongsGate;
                return { ok: true, status: 200, json: async () => seoulDongs };
              }
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 25));
          emStaleDet.win.addEventListener("re-region-selected", (ev) => { if (ev && ev.detail) selEvents.push(ev.detail); });
          const rb18 = emStaleDet.doc.getElementById("re-map-retry-btn");
          if (rb18) rb18.dispatch("click");
          await new Promise(r => setTimeout(r, 10));
          const pOpenSd = emStaleDet.win.openReRegionDrawer("1120000000", null, null, null);
          await new Promise(r => setTimeout(r, 20));
          relIdx17();
          await new Promise(r => setTimeout(r, 20));
          relSdDongs();
          await pOpenSd;
          const sdDongCnt = emStaleDet.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
          const p101Ok = Boolean(
            emStaleDet.win.__RE_STATE.runId === Number(regionsIdx.run_id) &&
            selEvents.length === 1 &&
            Number(selEvents[0].run_id) === Number(regionsIdx.run_id) &&
            selEvents[0].release_tag === regionsIdx.release_tag &&
            sdDongCnt === 17
          );
          if (!p101Ok) r5P101AMalformedSafe = false;
        }

        // R18 (R17-P1-02): 활성 성동구 드로어의 지오 요청(geo 2)이 색인 재시도(geo 3)로 대체되어도 최신 지오 3을 이어받아 17/17 행정동 폴리곤을 정상 렌더!
        {
          let relIdx2, relGeo2, relGeo3, sIdxC = 0, sGeoC = 0, sDongC = 0;
          const idx2G = new Promise(r => { relIdx2 = r; });
          const geo2G = new Promise(r => { relGeo2 = r; });
          const geo3G = new Promise(r => { relGeo3 = r; });
          const emSupLive = runEnv({
            fetch: async (u) => {
              if (u.includes("/api/re/regions.json")) {
                sIdxC++;
                if (sIdxC === 1) return { ok: true, status: 200, json: async () => regionsIdx };
                await idx2G;
                return { ok: true, status: 200, json: async () => regionsIdx };
              }
              if (u.includes("capital_re.json")) {
                sGeoC++;
                if (sGeoC === 1) return { ok: false, status: 503 };
                if (sGeoC === 2) { await geo2G; return { ok: true, status: 200, json: async () => JSON.parse(JSON.stringify(geoMain)) }; }
                await geo3G;
                return { ok: true, status: 200, json: async () => JSON.parse(JSON.stringify(geoMain)) };
              }
              if (u.includes("seoul_dongs.json")) {
                sDongC++;
                return { ok: true, status: 200, json: async () => seoulDongs };
              }
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 25));
          const mrb = emSupLive.doc.getElementById("re-map-retry-btn");
          if (mrb) mrb.dispatch("click");
          await new Promise(r => setTimeout(r, 10));
          const pOpenLive = emSupLive.win.openReRegionDrawer("1120000000", null, null, null);
          await new Promise(r => setTimeout(r, 20));
          relIdx2();
          await new Promise(r => setTimeout(r, 20));
          relGeo3();
          await pOpenLive;
          relGeo2();
          await new Promise(r => setTimeout(r, 20));
          const sdLiveDongs = emSupLive.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
          const p102Ok = Boolean(
            emSupLive.svg.querySelectorAll("path.re-region-path").length === 67 &&
            sDongC === 1 &&
            sdLiveDongs === 17 &&
            !emSupLive.doc.getElementById("re-dongs-retry-btn")
          );
          if (!p102Ok) r5P101AMalformedSafe = false;
        }

        // R18 (R17-P2-01): 취소된 분당구 동 재시도 응답이 뒤늦게 도착해도 캐시 병합·강제 지오 재조회(geo 3)를 일으켜 강남구 지오 갱신을 대체하지 않음!
        {
          const badHashGeo = JSON.parse(JSON.stringify(geoMain));
          badHashGeo.meta.dong_manifest["4113500000"].geom_hash = "deadbeef";
          badHashGeo.meta.dong_manifest["1168000000"].geom_hash = "cafebabe";
          let relBdRetryJson, relGnGeo2, drGeoC = 0, drGgC = 0;
          const bdRetryGate = new Promise(r => { relBdRetryJson = r; });
          const gnGeo2Gate = new Promise(r => { relGnGeo2 = r; });
          const emCanDong = runEnv({
            fetch: async (u) => {
              if (u.includes("capital_re.json")) {
                drGeoC++;
                if (drGeoC === 1) return { ok: true, status: 200, json: async () => badHashGeo };
                await gnGeo2Gate;
                return { ok: true, status: 200, json: async () => JSON.parse(JSON.stringify(geoMain)) };
              }
              if (u.includes("gyeonggi_dongs.json")) {
                drGgC++;
                if (drGgC === 1) return { ok: true, status: 200, json: async () => gyeonggiDongs };
                return { ok: true, status: 200, json: async () => { await bdRetryGate; return gyeonggiDongs; } };
              }
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 25));
          await emCanDong.win.openReRegionDrawer("4113500000", null, null, null);
          const bdRetryBtn = emCanDong.doc.getElementById("re-dongs-retry-btn");
          if (bdRetryBtn) bdRetryBtn.dispatch("click");
          await new Promise(r => setTimeout(r, 15));
          emCanDong.win.closeReRegionDrawer();
          await emCanDong.win.openReRegionDrawer("1168000000", null, null, null);
          const gnRetryBtn = emCanDong.doc.getElementById("re-dongs-retry-btn");
          if (gnRetryBtn) gnRetryBtn.dispatch("click");
          await new Promise(r => setTimeout(r, 15));
          relBdRetryJson();
          await new Promise(r => setTimeout(r, 15));
          relGnGeo2();
          await new Promise(r => setTimeout(r, 35));
          const gnPolyCnt = emCanDong.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
          if (drGeoC !== 2 || gnPolyCnt !== 22 || emCanDong.doc.getElementById("re-dongs-retry-btn")) r5P101AMalformedSafe = false;
        }

        // R18 (R17-P2-02): 분당구 불일치 샤드가 색인 3·지오 3을 시작한 직후 드로어를 닫아도 지오 3 완료 시 전역 re-regions-loaded(ok:true)가 정상 발행!
        {
          const altP202b = JSON.parse(JSON.stringify(geoMain));
          altP202b.regions.find(r => r.kb_code === "4183000000").kb_code = "4199999999";
          const bdBkt202 = allDetails["4113500000"].detail_bucket;
          const staleBd202 = JSON.parse(JSON.stringify(detailsByBkt[bdBkt202]));
          Object.values(staleBd202).forEach((d) => { d.run_id = Math.max(1, Number(regionsIdx.run_id) - 1); d.release_tag = "re_run_prev_16"; });
          let relG2, relG3, cIdx202 = 0, cGeo202 = 0, cBd202 = 0;
          const g2Gate = new Promise(r => { relG2 = r; });
          const g3Gate = new Promise(r => { relG3 = r; });
          const evLog202 = [];
          const emClosePub = runEnv({
            fetch: async (u) => {
              if (u.includes("/api/re/regions.json")) { cIdx202++; return cIdx202 === 1 ? { ok: false, status: 503 } : { ok: true, status: 200, json: async () => regionsIdx }; }
              if (u.includes("capital_re.json")) {
                cGeo202++;
                if (cGeo202 === 1) return { ok: true, status: 200, json: async () => altP202b };
                if (cGeo202 === 2) { await g2Gate; return { ok: true, status: 200, json: async () => JSON.parse(JSON.stringify(geoMain)) }; }
                await g3Gate;
                return { ok: true, status: 200, json: async () => JSON.parse(JSON.stringify(geoMain)) };
              }
              if (u.includes(`/api/re/details/${bdBkt202}.json`)) {
                cBd202++;
                return { ok: true, status: 200, json: async () => (cBd202 === 1 ? staleBd202 : detailsByBkt[bdBkt202]) };
              }
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 25));
          emClosePub.win.addEventListener("re-regions-loaded", (ev) => { evLog202.push(Boolean(ev && ev.detail && ev.detail.ok)); });
          emClosePub.win.retryLoadReRegions();
          await new Promise(r => setTimeout(r, 15));
          emClosePub.win.openReRegionDrawer("4113500000", null, null, null);
          await new Promise(r => setTimeout(r, 15));
          emClosePub.win.closeReRegionDrawer();
          relG3();
          await new Promise(r => setTimeout(r, 35));
          relG2();
          await new Promise(r => setTimeout(r, 15));
          if (emClosePub.svg.querySelectorAll("path.re-region-path").length !== 67 || !evLog202.includes(true)) r5P101AMalformedSafe = false;
        }

        // R18 (R17-P2-03): 지오 전용 대체(색인 세대 유지, geo 2 -> geo 3 보류) 중 대체 지도 위 조기 성공 이벤트·규제 윤곽선 0건 + geo 3 완료 후 정상 발행·윤곽선 복구!
        {
          const altNoDm = JSON.parse(JSON.stringify(histBaseGeo));
          altNoDm.regions.find(r => r.kb_code === "4183000000").kb_code = "4199999999";
          let relGeo2Only, relGeo3Only, goIdxC = 0, goGeoC = 0;
          const goG2 = new Promise(r => { relGeo2Only = r; });
          const goG3 = new Promise(r => { relGeo3Only = r; });
          let goOkEvents = 0;
          const emGeoOnlySup = runEnv({
            fetch: async (u) => {
              if (u.includes("/api/re/regions.json")) { goIdxC++; return goIdxC === 1 ? { ok: false, status: 503 } : { ok: true, status: 200, json: async () => regionsIdx }; }
              if (u.includes("capital_re.json")) {
                goGeoC++;
                if (goGeoC === 1) return { ok: true, status: 200, json: async () => altNoDm };
                if (goGeoC === 2) { await goG2; return { ok: true, status: 200, json: async () => JSON.parse(JSON.stringify(geoMain)) }; }
                await goG3;
                return { ok: true, status: 200, json: async () => JSON.parse(JSON.stringify(geoMain)) };
              }
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 25));
          emGeoOnlySup.win.__RE_STATE.layers.regulation = true;
          emGeoOnlySup.win.addEventListener("re-regions-loaded", (ev) => { if (ev && ev.detail && ev.detail.ok) goOkEvents++; });
          emGeoOnlySup.win.retryLoadReRegions();
          await new Promise(r => setTimeout(r, 15));
          const pOpenBdGeo3 = emGeoOnlySup.win.openReRegionDrawer("4113500000", null, null, null);
          await new Promise(r => setTimeout(r, 20));
          const outlinesWhileHeld = emGeoOnlySup.svg.querySelectorAll(".re-reg-outline").length;
          const okEventsWhileHeld = goOkEvents;
          relGeo3Only();
          await pOpenBdGeo3;
          relGeo2Only();
          await new Promise(r => setTimeout(r, 25));
          const outlinesAfter = emGeoOnlySup.svg.querySelectorAll(".re-reg-outline").length;
          if (outlinesWhileHeld !== 0 || okEventsWhileHeld !== 0 || outlinesAfter <= 0 || goOkEvents !== 1) r5P101AMalformedSafe = false;
        }

        // R18 (R17-P2-04): 실제 행정동 미니맵 폴리곤(gyeonggiDongs[4113500000][1].polys / polys[0]) 3회차 상태변이 Proxy -> 강제변환 0회 + 22/22 가시 렌더 후 3회차 실패 시 캐시 해제·재시도 버튼 노출 및 복구!
        for (const dongFaultTarget of ["polys", "ring"]) {
          const emDongProxy = runEnv({});
          await new Promise(r => setTimeout(r, 25));
          await emDongProxy.win.openReRegionDrawer("4113500000", null, null, null);
          let dCoerce = 0, dReads = 0;
          const zeroLenObj = { toString() { dCoerce++; return "0"; }, valueOf() { dCoerce++; return 0; } };
          const targetDong = emDongProxy.win.__RE_STATE.gyeonggiDongs["4113500000"][1];
          if (dongFaultTarget === "polys") {
            const rl = targetDong.polys.length;
            targetDong.polys = new Proxy(targetDong.polys, { get(tg, k) { if (k === "length") { dReads++; return dReads <= 2 ? rl : zeroLenObj; } return tg[k]; } });
          } else {
            const rl = targetDong.polys[0].length;
            targetDong.polys[0] = new Proxy(targetDong.polys[0], { get(tg, k) { if (k === "length") { dReads++; return dReads <= 2 ? rl : zeroLenObj; } return tg[k]; } });
          }
          const tabBtns = Array.from(emDongProxy.doc.querySelectorAll("#re-drawer-dong-tabs .re-dong-tab"));
          const tabJj = tabBtns.find(b => (b.getAttribute("data-dong") || "").includes("정자")) || tabBtns[1];
          const tabAll = tabBtns[0];
          tabJj.dispatch("click"); // read 1 -> 22/22 drawable, 0 coercions
          const p1Paths = emDongProxy.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]");
          const p1Drawable = Array.from(p1Paths).filter(p => /^M-?\d/.test(p.getAttribute("d") || "")).length;
          tabAll.dispatch("click"); // read 2 -> 22/22 drawable, 0 coercions
          tabJj.dispatch("click"); // read 3 -> zeroLenObj -> 0 coercions, 0 broken paths, #re-dongs-retry-btn shown!
          const p3Broken = emDongProxy.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
          const retryDongBtn = emDongProxy.doc.getElementById("re-dongs-retry-btn");
          if (retryDongBtn) retryDongBtn.dispatch("click");
          await new Promise(r => setTimeout(r, 30));
          const pRecDrawable = Array.from(emDongProxy.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]")).filter(p => /^M-?\d/.test(p.getAttribute("d") || "")).length;
          if (dCoerce !== 0 || p1Drawable !== 22 || p3Broken !== 0 || !retryDongBtn || pRecDrawable !== 22) r5P101AMalformedSafe = false;
        }

        // R18 (R17-P2-05): 원시 길이 변이(분당구 46정점 링이 강제갱신 5회차·롤백 3회차에만 primitive 4 반환 후 46 복귀) 시 손상 스냅샷(57자 경로) 절대 설치 금지!
        {
          let primGeoC = 0, primHistRef = null;
          const emPrimMut = runEnv({
            fetch: async (u) => {
              if (!u.includes("capital_re.json")) return undefined;
              primGeoC++;
              if (primGeoC === 1) { primHistRef = JSON.parse(JSON.stringify(histBaseGeo)); return { ok: true, status: 200, json: async () => primHistRef }; }
              const cand = JSON.parse(JSON.stringify(geoMain));
              const bdP = cand.regions.find(r => r.kb_code === "4113500000");
              const realL = bdP.polys[0].length;
              let reads = 0;
              bdP.polys[0] = new Proxy(bdP.polys[0], { get(tg, k) { if (k === "length") { reads++; return reads === 5 ? 4 : realL; } return tg[k]; } });
              return { ok: true, status: 200, json: async () => cand };
            },
          });
          await new Promise(r => setTimeout(r, 25));
          const origBdD = emPrimMut.svg.querySelector('path[data-kb="4113500000"]').getAttribute("d") || "";
          await emPrimMut.win.openReRegionDrawer("4113500000", null, null, null);
          const afterBdD = emPrimMut.svg.querySelector('path[data-kb="4113500000"]')?.getAttribute("d") || "";
          if (emPrimMut.win.__RE_STATE.geo !== primHistRef || afterBdD.length !== origBdD.length || origBdD.length < 200) r5P101AMalformedSafe = false;
        }
        {
          let rbHits = 0, rbGeoC = 0, rbPrevRef = null;
          const emPrimRb = runEnv({
            onWinAddListener: (t) => {
              if (t === "krx:themechange" && ++rbHits === 2 && rbPrevRef) {
                const bdP = rbPrevRef.regions.find(r => r.kb_code === "4113500000");
                const realL = bdP.polys[0].length;
                let reads = 0;
                bdP.polys[0] = new Proxy(bdP.polys[0], { get(tg, k) { if (k === "length") { reads++; return reads === 3 ? 4 : realL; } return tg[k]; } });
                throw new Error("prim-len-rollback-fault");
              }
            },
            fetch: async (u) => {
              if (!u.includes("capital_re.json")) return undefined;
              rbGeoC++;
              if (rbGeoC === 1) { rbPrevRef = JSON.parse(JSON.stringify(histBaseGeo)); return { ok: true, status: 200, json: async () => rbPrevRef }; }
              return { ok: true, status: 200, json: async () => JSON.parse(JSON.stringify(geoMain)) };
            },
          });
          await new Promise(r => setTimeout(r, 25));
          await emPrimRb.win.openReRegionDrawer("4113500000", null, null, null);
          if (emPrimRb.svg.querySelectorAll("path.re-region-path").length !== 0 || emPrimRb.win.__RE_STATE.geo !== null || !emPrimRb.doc.getElementById("re-map-retry-btn")) r5P101AMalformedSafe = false;
        }

        // R18 (R17-P2-07): 비표준 양평 드로어 닫힘 후 대체 지오 503 실패 시 (a) 지도 경로 포커스 중이면 #re-map-retry-btn으로 안전 이관, (b) 검색창 포커스 중이면 검색창 포커스 보존!
        for (const focusSearchBeforeFail of [false, true]) {
          const altF207 = JSON.parse(JSON.stringify(geoMain));
          altF207.regions.find(r => r.kb_code === "4183000000").kb_code = "4199999999";
          let relGeoFail, fIdxC = 0, fGeoC = 0;
          const fGeoGate = new Promise(r => { relGeoFail = r; });
          const emFailFocus = runEnv({
            fetch: async (u) => {
              if (u.includes("/api/re/regions.json")) { fIdxC++; return fIdxC === 1 ? { ok: false, status: 503 } : { ok: true, status: 200, json: async () => regionsIdx }; }
              if (u.includes("capital_re.json")) {
                fGeoC++;
                if (fGeoC === 1) return { ok: true, status: 200, json: async () => altF207 };
                await fGeoGate;
                return { ok: false, status: 503 };
              }
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 25));
          const staleP = emFailFocus.svg.querySelector('path[data-kb="4199999999"]');
          if (staleP) { staleP.focus(); staleP.dispatch("click", { stopPropagation() {} }); }
          await new Promise(r => setTimeout(r, 15));
          emFailFocus.win.closeReRegionDrawer();
          if (focusSearchBeforeFail) emFailFocus.si.focus();
          relGeoFail();
          await new Promise(r => setTimeout(r, 30));
          const expectedEl = focusSearchBeforeFail ? emFailFocus.si : emFailFocus.doc.getElementById("re-map-retry-btn");
          if (!expectedEl || emFailFocus.doc.activeElement !== expectedEl) r5P101AMalformedSafe = false;
        }

        // R19 (R18-P1-01): 구 지오·구 경기 행정동 캐시 후 신 지오 교체 시 불일치 분당구 경계가 탭 클릭으로 재출현하지 않음!
        {
          const histGgDongs = JSON.parse(JSON.stringify(gyeonggiDongs));
          // Slightly shift one vertex on Bundang dong[0] to create a distinct valid closed historical polygon & matching manifest hash!
          const bd0Ring = histGgDongs.by_gu["4113500000"][0].polys[0];
          bd0Ring[1] = [Number((bd0Ring[1][0] + 0.0002).toFixed(5)), bd0Ring[1][1]];
          const fnv1aJs = (s) => {
            let h = 0x811c9dc5;
            for (const b of Buffer.from(String(s), "utf8")) { h ^= b; h = Math.imul(h, 0x01000193) >>> 0; }
            return (h >>> 0).toString(16).padStart(8, "0");
          };
          const q1e5Js = (v) => Math.floor(v * 100000 + 0.5);
          const bdHistGeoms = histGgDongs.by_gu["4113500000"].map(dp => {
            const rsigs = dp.polys.map(r => `${r.length}:${fnv1aJs(r.map(p => `${q1e5Js(p[0])},${q1e5Js(p[1])}`).join(";"))}`);
            return `${String(dp.code || "").trim()}:${dp.name.trim()}:${dp.polys.length}:${rsigs.join(",")}`;
          }).sort();
          const histCapGeo = JSON.parse(JSON.stringify(geoMain));
          histCapGeo.meta.dong_manifest["4113500000"].geom_hash = fnv1aJs(bdHistGeoms.join("|"));
          histCapGeo.meta.dong_manifest["1144000000"].geom_hash = "deadbeef";
          let p101GeoC = 0;
          const emStaleTab = runEnv({
            fetch: async (u) => {
              if (u.includes("capital_re.json")) { p101GeoC++; return { ok: true, status: 200, json: async () => (p101GeoC === 1 ? histCapGeo : JSON.parse(JSON.stringify(geoMain))) }; }
              if (u.includes("gyeonggi_dongs.json")) return { ok: true, status: 200, json: async () => histGgDongs };
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 25));
          await emStaleTab.win.openReRegionDrawer("4113500000", null, null, null); // caches historical Bundang
          emStaleTab.win.closeReRegionDrawer();
          await emStaleTab.win.openReRegionDrawer("1144000000", null, null, null); // Mapo mismatch -> retry replaces capital_re with current
          const mapoRetry = emStaleTab.doc.getElementById("re-dongs-retry-btn");
          if (mapoRetry) mapoRetry.dispatch("click");
          await new Promise(r => setTimeout(r, 35));
          emStaleTab.win.closeReRegionDrawer();
          await emStaleTab.win.openReRegionDrawer("4113500000", null, null, null); // reopen Bundang with historical gg file -> 0 polys
          const cntBeforeTab = emStaleTab.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
          const tabJj19 = Array.from(emStaleTab.doc.querySelectorAll("#re-drawer-dong-tabs .re-dong-tab")).find(b => (b.getAttribute("data-dong") || "").includes("정자"));
          if (tabJj19) tabJj19.dispatch("click");
          const cntAfterTab = emStaleTab.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
          if (cntBeforeTab !== 0 || cntAfterTab !== 0 || !emStaleTab.doc.getElementById("re-dongs-retry-btn")) r5P101AMalformedSafe = false;
        }

        // R19 (R18-P1-02): run 16으로 열린 성동구 드로어에서 동 경계 재시도 대기 도중 run 17이 확정되면 구 상세로 렌더하지 않고 run 17 상세로 자동 재동기화!
        {
          const sdBkt19 = allDetails["1120000000"].detail_bucket;
          const idx16_19 = JSON.parse(JSON.stringify(regionsIdx));
          idx16_19.run_id = Math.max(1, Number(regionsIdx.run_id) - 1);
          idx16_19.release_tag = "re_run_prev_16";
          const sdShard16_19 = JSON.parse(JSON.stringify(detailsByBkt[sdBkt19]));
          Object.values(sdShard16_19).forEach((d) => { d.run_id = idx16_19.run_id; d.release_tag = idx16_19.release_tag; });
          let relIdx17_19, relDong3_19, iC19 = 0, gC19 = 0, dC19 = 0, detC19 = 0;
          const idx17G19 = new Promise(r => { relIdx17_19 = r; });
          const dong3G19 = new Promise(r => { relDong3_19 = r; });
          const selEv19 = [];
          const emOpenUp = runEnv({
            fetch: async (u) => {
              if (u.includes("/api/re/regions.json")) {
                iC19++;
                if (iC19 === 1) return { ok: true, status: 200, json: async () => idx16_19 };
                await idx17G19;
                return { ok: true, status: 200, json: async () => regionsIdx };
              }
              if (u.includes("capital_re.json")) {
                gC19++;
                if (gC19 === 1) return { ok: false, status: 503 };
                return { ok: true, status: 200, json: async () => JSON.parse(JSON.stringify(geoMain)) };
              }
              if (u.includes(`/api/re/details/${sdBkt19}.json`)) {
                detC19++;
                const is17 = u.includes(encodeURIComponent(regionsIdx.release_tag));
                return { ok: true, status: 200, json: async () => (is17 ? detailsByBkt[sdBkt19] : sdShard16_19) };
              }
              if (u.includes("seoul_dongs.json")) {
                dC19++;
                if (dC19 <= 2) return { ok: false, status: 503 };
                await dong3G19;
                return { ok: true, status: 200, json: async () => seoulDongs };
              }
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 25));
          emOpenUp.win.addEventListener("re-region-selected", (ev) => { if (ev && ev.detail) selEv19.push(ev.detail); });
          const rb19 = emOpenUp.doc.getElementById("re-map-retry-btn");
          if (rb19) rb19.dispatch("click");
          await new Promise(r => setTimeout(r, 10));
          await emOpenUp.win.openReRegionDrawer("1120000000", null, null, null);
          const dAfterInit19 = dC19;
          const drb1 = emOpenUp.doc.getElementById("re-dongs-retry-btn");
          const drb1WasEnabled = Boolean(drb1 && !drb1.disabled);
          if (drb1 && !drb1.disabled) drb1.dispatch("click");
          await new Promise(r => setTimeout(r, 25)); // 2nd request 503 finishes and re-enables button
          const dAfterClick1 = dC19;
          const drb2 = emOpenUp.doc.getElementById("re-dongs-retry-btn");
          const drb2ReEnabled = Boolean(drb2 && !drb2.disabled);
          if (drb2 && !drb2.disabled) drb2.dispatch("click"); // 3rd request held on dong3G19
          await new Promise(r => setTimeout(r, 15));
          const dAfterClick2 = dC19;
          const drb2DisabledHeld = Boolean(drb2 && drb2.disabled);
          relIdx17_19();
          await new Promise(r => setTimeout(r, 20));
          relDong3_19();
          await new Promise(r => setTimeout(r, 40));
          const sd19Dongs = emOpenUp.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
          const lastSel19 = selEv19[selEv19.length - 1];
          if (
            dAfterInit19 !== 1 || !drb1WasEnabled || dAfterClick1 !== 2 || !drb2ReEnabled || dAfterClick2 !== 3 || !drb2DisabledHeld ||
            dC19 !== 3 || detC19 < 2 || !lastSel19 || Number(lastSel19.run_id) !== Number(regionsIdx.run_id) || sd19Dongs !== 17 || emOpenUp.doc.getElementById("re-dongs-retry-btn")
          ) {
            r5P101AMalformedSafe = false;
          }
        }

        // R19 (R18-P1-03): geo 2가 먼저 실패하고 index 2가 geo 3을 시작한 상태에서 detail 05가 geo 3 완료 전에 끝나도 활성 드로어가 진행 중 geo 3에 합류해 17/17 동 렌더!
        {
          const sdBkt103 = allDetails["1120000000"].detail_bucket;
          let relIdx2_103, relDet_103, relGeo3_103, i103 = 0, g103 = 0, s103 = 0;
          const idx2G103 = new Promise(r => { relIdx2_103 = r; });
          const detG103 = new Promise(r => { relDet_103 = r; });
          const geo3G103 = new Promise(r => { relGeo3_103 = r; });
          const emPendGeo = runEnv({
            fetch: async (u) => {
              if (u.includes("/api/re/regions.json")) {
                i103++;
                if (i103 === 1) return { ok: true, status: 200, json: async () => regionsIdx };
                await idx2G103;
                return { ok: true, status: 200, json: async () => regionsIdx };
              }
              if (u.includes("capital_re.json")) {
                g103++;
                if (g103 <= 2) return { ok: false, status: 503 };
                await geo3G103;
                return { ok: true, status: 200, json: async () => JSON.parse(JSON.stringify(geoMain)) };
              }
              if (u.includes(`/api/re/details/${sdBkt103}.json`)) {
                await detG103;
                return { ok: true, status: 200, json: async () => detailsByBkt[sdBkt103] };
              }
              if (u.includes("seoul_dongs.json")) {
                s103++;
                return { ok: true, status: 200, json: async () => seoulDongs };
              }
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 25));
          const mrb103 = emPendGeo.doc.getElementById("re-map-retry-btn");
          if (mrb103) mrb103.dispatch("click");
          await new Promise(r => setTimeout(r, 10));
          const pOpen103 = emPendGeo.win.openReRegionDrawer("1120000000", null, null, null);
          await new Promise(r => setTimeout(r, 20)); // geo 2 fails while detail 05 & index 2 still held
          relIdx2_103();
          await new Promise(r => setTimeout(r, 15)); // index 2 starts geo 3 (pending)
          relDet_103();
          await new Promise(r => setTimeout(r, 15)); // detail 05 finishes while geo 3 still pending!
          relGeo3_103();
          await pOpen103;
          const d103Cnt = emPendGeo.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
          if (emPendGeo.svg.querySelectorAll("path.re-region-path").length !== 67 || s103 !== 1 || d103Cnt !== 17 || emPendGeo.doc.getElementById("re-dongs-retry-btn")) {
            r5P101AMalformedSafe = false;
          }
        }

        // R19 (R18-P2-01): 보류된 run 16 샤드가 run 17 확정 후 도착 시 (a) run 17 샤드면 즉시 수용, (b) run 16 샤드면 3번째 전역 색인 재조회(503 위험) 없이 확정 run 17로 샤드만 직접 재시도!
        for (const heldShardMode of ["returnsRun17", "returnsRun16"]) {
          const sdBkt201 = allDetails["1120000000"].detail_bucket;
          const idx16_201 = JSON.parse(JSON.stringify(regionsIdx));
          idx16_201.run_id = Math.max(1, Number(regionsIdx.run_id) - 1);
          idx16_201.release_tag = "re_run_prev_16";
          const sdShard16_201 = JSON.parse(JSON.stringify(detailsByBkt[sdBkt201]));
          Object.values(sdShard16_201).forEach((d) => { d.run_id = idx16_201.run_id; d.release_tag = idx16_201.release_tag; });
          let relSh201, i201 = 0, sh201 = 0;
          const shGate201 = new Promise(r => { relSh201 = r; });
          const emHeldSh = runEnv({
            fetch: async (u) => {
              if (u.includes("/api/re/regions.json")) {
                i201++;
                if (i201 === 1) return { ok: true, status: 200, json: async () => idx16_201 };
                if (i201 === 2) return { ok: true, status: 200, json: async () => regionsIdx };
                return { ok: false, status: 503 }; // 3rd global index request would wipe run 17 if mistakenly triggered!
              }
              if (u.includes(`/api/re/details/${sdBkt201}.json`)) {
                sh201++;
                if (sh201 === 1) {
                  await shGate201;
                  return { ok: true, status: 200, json: async () => (heldShardMode === "returnsRun17" ? detailsByBkt[sdBkt201] : sdShard16_201) };
                }
                return { ok: true, status: 200, json: async () => detailsByBkt[sdBkt201] };
              }
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 25));
          const pOpenSh = emHeldSh.win.openReRegionDrawer("1120000000", null, null, null);
          await new Promise(r => setTimeout(r, 15));
          await emHeldSh.win.retryLoadReRegions(); // commits run 17!
          relSh201();
          await pOpenSh;
          if (
            i201 !== 2 ||
            emHeldSh.win.__RE_STATE.regionsReady !== true ||
            emHeldSh.win.__RE_STATE.runId !== Number(regionsIdx.run_id) ||
            emHeldSh.doc.getElementById("re-drawer-retry")
          ) {
            r5P101AMalformedSafe = false;
          }
        }

        // R19 (R18-P2-02): (a) 경도 3회차 NaN getter, (b) 좌표 객체(0회 강제변환), (c) 행정동 배열 원시길이 22→21 변조 모두 NaN·21/22 부분 렌더 없이 fail-closed + 재시도 UI!
        {
          const emNanGet = runEnv({});
          await new Promise(r => setTimeout(r, 25));
          await emNanGet.win.openReRegionDrawer("4113500000", null, null, null);
          const ptRef = emNanGet.win.__RE_STATE.gyeonggiDongs["4113500000"][1].polys[0][1];
          const realLon = ptRef[0];
          let lonReads = 0;
          Object.defineProperty(ptRef, "0", { configurable: true, enumerable: true, get() { lonReads++; return lonReads === 3 ? NaN : realLon; } });
          const tbs = Array.from(emNanGet.doc.querySelectorAll("#re-drawer-dong-tabs .re-dong-tab"));
          const tbJj = tbs.find(b => (b.getAttribute("data-dong") || "").includes("정자")) || tbs[1];
          tbJj.dispatch("click"); // read 1 -> valid 22/22, zero NaN
          const ds1 = Array.from(emNanGet.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]")).map(p => p.getAttribute("d") || "");
          tbs[0].dispatch("click"); // read 2 -> valid 22/22
          tbJj.dispatch("click"); // read 3 -> NaN caught -> 0 broken paths + #re-dongs-retry-btn!
          const brokenOn3 = emNanGet.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
          if (ds1.length !== 22 || ds1.some(d => d.includes("NaN")) || brokenOn3 !== 0 || !emNanGet.doc.getElementById("re-dongs-retry-btn")) {
            r5P101AMalformedSafe = false;
          }
        }
        {
          const emCoordObj = runEnv({});
          await new Promise(r => setTimeout(r, 25));
          await emCoordObj.win.openReRegionDrawer("4113500000", null, null, null);
          let cObjCoerce = 0;
          emCoordObj.win.__RE_STATE.gyeonggiDongs["4113500000"][1].polys[0][1][0] = { valueOf() { cObjCoerce++; return 127.1; }, toString() { cObjCoerce++; return "127.1"; } };
          const tbJjC = Array.from(emCoordObj.doc.querySelectorAll("#re-drawer-dong-tabs .re-dong-tab"))[1];
          tbJjC.dispatch("click");
          const cObjPaths = emCoordObj.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
          if (cObjCoerce !== 0 || cObjPaths !== 0 || !emCoordObj.doc.getElementById("re-dongs-retry-btn")) r5P101AMalformedSafe = false;
        }
        {
          const emTrunc21 = runEnv({});
          await new Promise(r => setTimeout(r, 25));
          await emTrunc21.win.openReRegionDrawer("4113500000", null, null, null);
          emTrunc21.win.__RE_STATE.gyeonggiDongs["4113500000"].pop(); // 22 -> 21!
          const tbJjT = Array.from(emTrunc21.doc.querySelectorAll("#re-drawer-dong-tabs .re-dong-tab"))[1];
          tbJjT.dispatch("click");
          const t21Paths = emTrunc21.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
          if (t21Paths !== 0 || !emTrunc21.doc.getElementById("re-dongs-retry-btn")) r5P101AMalformedSafe = false;
        }

        // R19 (R18-P2-03): 강제 갱신 중 분당구 short getter가 2회차에만 '강남' 반환 시 지문 불일치로 후보 거부 + 기존 '분당' 라벨 보존!
        {
          let shGeoC = 0, shHistRef = null;
          const emShortMut = runEnv({
            fetch: async (u) => {
              if (!u.includes("capital_re.json")) return undefined;
              shGeoC++;
              if (shGeoC === 1) { shHistRef = JSON.parse(JSON.stringify(histBaseGeo)); return { ok: true, status: 200, json: async () => shHistRef }; }
              const cand = JSON.parse(JSON.stringify(geoMain));
              const bdS = cand.regions.find(r => r.kb_code === "4113500000");
              let sReads = 0;
              Object.defineProperty(bdS, "short", { configurable: true, enumerable: true, get() { sReads++; return sReads === 2 ? "강남" : "분당"; } });
              return { ok: true, status: 200, json: async () => cand };
            },
          });
          await new Promise(r => setTimeout(r, 25));
          await emShortMut.win.openReRegionDrawer("4113500000", null, null, null);
          const bdLbl = emShortMut.svg.querySelector('[data-kb="4113500000"] .re-label-region');
          if (emShortMut.win.__RE_STATE.geo !== shHistRef || !bdLbl || !bdLbl.textContent.includes("분당") || bdLbl.textContent.includes("강남")) r5P101AMalformedSafe = false;
        }

        // R19 (R18-P2-04): 지오 정상·초기 색인 503 상태에서 '성동구' 검색 후 지오 재마운트 없이 색인 단독 복구 시 추가 입력 없이 즉시 11건 제안 갱신!
        {
          let relIdx204, i204 = 0;
          const idx204G = new Promise(r => { relIdx204 = r; });
          const emSrIdxOnly = runEnv({
            fetch: async (u) => {
              if (u.includes("/api/re/regions.json")) {
                i204++;
                if (i204 === 1) return { ok: false, status: 503 };
                await idx204G;
                return { ok: true, status: 200, json: async () => regionsIdx };
              }
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 25));
          const pRec204 = emSrIdxOnly.win.retryLoadReRegions();
          emSrIdxOnly.si.value = "성동구";
          emSrIdxOnly.si.dispatch("input");
          const optsBefore = emSrIdxOnly.sr.querySelectorAll('[role="option"]').length;
          relIdx204();
          await pRec204;
          const optsAfter = emSrIdxOnly.sr.querySelectorAll('[role="option"]');
          const firstOptTxt = optsAfter[0] ? optsAfter[0].textContent : "";
          if (optsBefore !== 0 || optsAfter.length !== 11 || !firstOptTxt.includes("성동구")) r5P101AMalformedSafe = false;
        }

        // R19 (R18-P2-05): 대체 양평 지도에서 교통 칩(고속도로·지하철) 포커스 유지 중 (a) 정상 교체 시 동등 칩 포커스 복원, (b) krx:themechange 예외 시 #re-map-retry-btn 포커스 이관!
        for (const chipCase of ["hwSuccess", "subSuccess", "hwThemeFail"]) {
          const alt205 = JSON.parse(JSON.stringify(geoMain));
          alt205.regions.find(r => r.kb_code === "4183000000").kb_code = "4199999999";
          let relG205, i205 = 0, g205 = 0, th205 = 0;
          const g205Gate = new Promise(r => { relG205 = r; });
          const emChipFocus = runEnv({
            onWinAddListener: (t) => {
              if (chipCase === "hwThemeFail" && t === "krx:themechange" && ++th205 === 2) {
                throw new Error("chip-focus-theme-fail");
              }
            },
            fetch: async (u) => {
              if (u.includes("/api/re/regions.json")) { i205++; return i205 === 1 ? { ok: false, status: 503 } : { ok: true, status: 200, json: async () => regionsIdx }; }
              if (u.includes("capital_re.json")) {
                g205++;
                if (g205 === 1) return { ok: true, status: 200, json: async () => alt205 };
                await g205Gate;
                return { ok: true, status: 200, json: async () => JSON.parse(JSON.stringify(geoMain)) };
              }
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 25));
          const stP205 = emChipFocus.svg.querySelector('path[data-kb="4199999999"]');
          if (stP205) { stP205.focus(); stP205.dispatch("click", { stopPropagation() {} }); }
          await new Promise(r => setTimeout(r, 15));
          emChipFocus.win.closeReRegionDrawer();
          const chipSel = chipCase === "subSuccess" ? '[data-sub-line="L1"]' : '[data-hw-chip="gyeongbu"]';
          const chipBefore = emChipFocus.doc.querySelector(chipSel);
          if (chipBefore) chipBefore.focus();
          relG205();
          await new Promise(r => setTimeout(r, 35));
          if (chipCase === "hwThemeFail") {
            const rBtn = emChipFocus.doc.getElementById("re-map-retry-btn");
            if (!rBtn || emChipFocus.doc.activeElement !== rBtn) r5P101AMalformedSafe = false;
          } else {
            const chipAfter = emChipFocus.doc.querySelector(chipSel);
            if (!chipAfter || emChipFocus.doc.activeElement !== chipAfter) r5P101AMalformedSafe = false;
          }
        }

        // R20 (R19-P1-01): 마포구 지오 교체가 보류된 상태에서 분당구(구 경계 22개)를 다시 연 뒤 신 지오가 도착하면 열린 분당구 드로어의 구 경계 22개를 즉시 0으로 폐기하고 확대·탭 모두 재시도 UI 유지!
        {
          const histGg20 = JSON.parse(JSON.stringify(gyeonggiDongs));
          const b0r = histGg20.by_gu["4113500000"][0].polys[0];
          b0r[1] = [Number((b0r[1][0] + 0.0002).toFixed(5)), b0r[1][1]];
          const fnvJs20 = (s) => { let h = 0x811c9dc5; for (const b of Buffer.from(String(s), "utf8")) { h ^= b; h = Math.imul(h, 0x01000193) >>> 0; } return (h >>> 0).toString(16).padStart(8, "0"); };
          const q5Js20 = (v) => Math.floor(v * 100000 + 0.5);
          const bdGeoms20 = histGg20.by_gu["4113500000"].map(dp => `${String(dp.code || "").trim()}:${dp.name.trim()}:${dp.polys.length}:${dp.polys.map(r => `${r.length}:${fnvJs20(r.map(p => `${q5Js20(p[0])},${q5Js20(p[1])}`).join(";"))}`).join(",")}`).sort();
          const histCap20 = JSON.parse(JSON.stringify(geoMain));
          histCap20.meta.dong_manifest["4113500000"].geom_hash = fnvJs20(bdGeoms20.join("|"));
          histCap20.meta.dong_manifest["1144000000"].geom_hash = "deadbeef";
          let relLateCap20, g20C = 0;
          const lateCapGate20 = new Promise(r => { relLateCap20 = r; });
          const emLateInv = runEnv({
            fetch: async (u) => {
              if (u.includes("capital_re.json")) {
                g20C++;
                if (g20C === 1) return { ok: true, status: 200, json: async () => histCap20 };
                await lateCapGate20;
                return { ok: true, status: 200, json: async () => JSON.parse(JSON.stringify(geoMain)) };
              }
              if (u.includes("gyeonggi_dongs.json")) return { ok: true, status: 200, json: async () => histGg20 };
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 25));
          await emLateInv.win.openReRegionDrawer("4113500000", null, null, null);
          emLateInv.win.closeReRegionDrawer();
          await emLateInv.win.openReRegionDrawer("1144000000", null, null, null);
          const mRetry20 = emLateInv.doc.getElementById("re-dongs-retry-btn");
          if (mRetry20) mRetry20.dispatch("click");
          await new Promise(r => setTimeout(r, 15));
          emLateInv.win.closeReRegionDrawer();
          await emLateInv.win.openReRegionDrawer("4113500000", null, null, null); // open Bundang with historical 22 polys while replacement geo is held
          relLateCap20();
          await new Promise(r => setTimeout(r, 35));
          const cntAfterGeo = emLateInv.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
          const expBtn20 = emLateInv.doc.getElementById("re-drawer-minimap").querySelector(".re-mm-expand-btn");
          if (expBtn20) expBtn20.dispatch("click");
          const cntAfterExp = emLateInv.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
          const tabJj20 = Array.from(emLateInv.doc.querySelectorAll("#re-drawer-dong-tabs .re-dong-tab")).find(b => (b.getAttribute("data-dong") || "").includes("정자"));
          if (tabJj20) tabJj20.dispatch("click");
          const cntAfterTab20 = emLateInv.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
          if (cntAfterGeo !== 0 || cntAfterExp !== 0 || cntAfterTab20 !== 0 || !emLateInv.doc.getElementById("re-dongs-retry-btn")) {
            r5P101AMalformedSafe = false;
          }
        }

        // R20 (R19-P1-02): Detail → Index 2 → Geo 3 역전 순서(동일 세대)에서도 이미 열려 있던 미완성 성동구 드로어가 새 지오 설치 직후 17/17 행정동 자동 복구!
        {
          let relIdx2_R20, relGeo3_R20, iR20 = 0, gR20 = 0, sR20 = 0;
          const idx2GR20 = new Promise(r => { relIdx2_R20 = r; });
          const geo3GR20 = new Promise(r => { relGeo3_R20 = r; });
          const emRevOrd = runEnv({
            fetch: async (u) => {
              if (u.includes("/api/re/regions.json")) {
                iR20++;
                if (iR20 === 1) return { ok: true, status: 200, json: async () => regionsIdx };
                await idx2GR20;
                return { ok: true, status: 200, json: async () => regionsIdx };
              }
              if (u.includes("capital_re.json")) {
                gR20++;
                if (gR20 <= 2) return { ok: false, status: 503 };
                await geo3GR20;
                return { ok: true, status: 200, json: async () => JSON.parse(JSON.stringify(geoMain)) };
              }
              if (u.includes("seoul_dongs.json")) { sR20++; return { ok: true, status: 200, json: async () => seoulDongs }; }
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 25));
          const rbR20 = emRevOrd.doc.getElementById("re-map-retry-btn");
          if (rbR20) rbR20.dispatch("click");
          await new Promise(r => setTimeout(r, 10));
          await emRevOrd.win.openReRegionDrawer("1120000000", null, null, null); // detail finishes BEFORE index 2 & geo 3!
          relIdx2_R20();
          await new Promise(r => setTimeout(r, 15));
          relGeo3_R20();
          await new Promise(r => setTimeout(r, 40));
          const sdRevCnt = emRevOrd.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
          if (emRevOrd.svg.querySelectorAll("path.re-region-path").length !== 67 || sR20 !== 1 || sdRevCnt !== 17 || emRevOrd.doc.getElementById("re-dongs-retry-btn")) {
            r5P101AMalformedSafe = false;
          }
        }

        // R20 (R19-P2-01 + R19-P2-02): (a) 동적 API 세대 상승 수령 후 detailCacheMeta가 최신 객체에 기록되어 오프라인 재오픈 캐시 히트, (b) run 15→16→17 연속 2회 승급 시에도 샤드 교정 재시도 성공!
        {
          const sdBkt20 = allDetails["1120000000"].detail_bucket;
          const idx16_M = JSON.parse(JSON.stringify(regionsIdx));
          idx16_M.run_id = Math.max(1, Number(regionsIdx.run_id) - 1);
          idx16_M.release_tag = "re_run_prev_16";
          let relDyn20, iDyn20 = 0, offlineMode = false;
          const dynGate20 = new Promise(r => { relDyn20 = r; });
          const emDynMeta = runEnv({
            fetch: async (u) => {
              if (u.includes("/api/re/regions.json")) { iDyn20++; return { ok: true, status: 200, json: async () => (iDyn20 === 1 ? idx16_M : regionsIdx) }; }
              if (u.includes("/api/re/region/1120000000")) {
                if (offlineMode) return { ok: false, status: 503 };
                await dynGate20;
                return { ok: true, status: 200, json: async () => allDetails["1120000000"] };
              }
              if (offlineMode && u.includes(`/api/re/details/${sdBkt20}.json`)) return { ok: false, status: 503 };
              return undefined;
            },
          });
          emDynMeta.doc.body.setAttribute("data-static-build", "0");
          await new Promise(r => setTimeout(r, 25));
          const pDyn1 = emDynMeta.win.openReRegionDrawer("1120000000", null, null, null);
          await new Promise(r => setTimeout(r, 15));
          await emDynMeta.win.retryLoadReRegions(); // commits run 17 and replaces state.detailCacheMeta!
          relDyn20();
          await pDyn1;
          emDynMeta.win.closeReRegionDrawer();
          offlineMode = true;
          await emDynMeta.win.openReRegionDrawer("1120000000", null, null, null); // must hit cache cleanly with metadata intact!
          if (!emDynMeta.win.__RE_STATE.detailCacheMeta["1120000000"] || emDynMeta.doc.getElementById("re-drawer-retry")) {
            r5P101AMalformedSafe = false;
          }
        }
        {
          const sdBktH = allDetails["1120000000"].detail_bucket;
          const mkIdxR = (rid, tag) => { const o = JSON.parse(JSON.stringify(regionsIdx)); o.run_id = rid; o.release_tag = tag; return o; };
          const mkShR = (rid, tag) => { const o = JSON.parse(JSON.stringify(detailsByBkt[sdBktH])); Object.values(o).forEach(d => { d.run_id = rid; d.release_tag = tag; }); return o; };
          const r17N = Number(regionsIdx.run_id);
          let relSh15, relSh16, iH = 0, shH = 0;
          const g15 = new Promise(r => { relSh15 = r; });
          const g16 = new Promise(r => { relSh16 = r; });
          const emTwoHop = runEnv({
            fetch: async (u) => {
              if (u.includes("/api/re/regions.json")) {
                iH++;
                if (iH === 1) return { ok: true, status: 200, json: async () => mkIdxR(r17N - 2, "re_run_prev_15") };
                if (iH === 2) return { ok: true, status: 200, json: async () => mkIdxR(r17N - 1, "re_run_prev_16") };
                return { ok: true, status: 200, json: async () => regionsIdx };
              }
              if (u.includes(`/api/re/details/${sdBktH}.json`)) {
                shH++;
                if (shH === 1) { await g15; return { ok: true, status: 200, json: async () => mkShR(r17N - 2, "re_run_prev_15") }; }
                if (shH === 2) { await g16; return { ok: true, status: 200, json: async () => mkShR(r17N - 1, "re_run_prev_16") }; }
                return { ok: true, status: 200, json: async () => detailsByBkt[sdBktH] };
              }
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 25));
          const pTwoHop = emTwoHop.win.openReRegionDrawer("1120000000", null, null, null);
          await new Promise(r => setTimeout(r, 15));
          await emTwoHop.win.retryLoadReRegions(); // 15 -> 16
          relSh15();
          await new Promise(r => setTimeout(r, 15));
          await emTwoHop.win.retryLoadReRegions(); // 16 -> 17
          relSh16();
          await pTwoHop;
          if (emTwoHop.win.__RE_STATE.runId !== r17N || emTwoHop.doc.getElementById("re-drawer-retry")) r5P101AMalformedSafe = false;
        }

        // R20 (R19-P2-03): (a) 분당구 22개 동 배열 내용을 제자리에서 구 경계 22개로 교체 시 탭·확대 모두 매니페스트 해시 검증으로 즉시 차단+재시도 UI, (b) JSON 배열 코드(["41135520"]) 거부!
        {
          const emInPlace = runEnv({});
          await new Promise(r => setTimeout(r, 25));
          await emInPlace.win.openReRegionDrawer("4113500000", null, null, null);
          const mutDongs = JSON.parse(JSON.stringify(gyeonggiDongs.by_gu["4113500000"]));
          mutDongs[0].polys[0][1][0] = Number((mutDongs[0].polys[0][1][0] + 0.0002).toFixed(5));
          emInPlace.win.__RE_STATE.gyeonggiDongs["4113500000"].splice(0, 22, ...mutDongs);
          const tbInP = Array.from(emInPlace.doc.querySelectorAll("#re-drawer-dong-tabs .re-dong-tab"))[1];
          tbInP.dispatch("click");
          const inpCnt = emInPlace.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
          if (inpCnt !== 0 || !emInPlace.doc.getElementById("re-dongs-retry-btn")) r5P101AMalformedSafe = false;
        }
        {
          const arrCodeDongs = JSON.parse(JSON.stringify(gyeonggiDongs));
          arrCodeDongs.by_gu["4113500000"][0].code = [String(arrCodeDongs.by_gu["4113500000"][0].code)];
          const emArrCode = runEnv({
            fetch: async (u) => {
              if (u.includes("gyeonggi_dongs.json")) return { ok: true, status: 200, json: async () => arrCodeDongs };
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 25));
          await emArrCode.win.openReRegionDrawer("4113500000", null, null, null);
          const arrCnt = emArrCode.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
          if (arrCnt !== 0 || (emArrCode.win.__RE_STATE.gyeonggiDongs && emArrCode.win.__RE_STATE.gyeonggiDongs["4113500000"])) r5P101AMalformedSafe = false;
        }

        // R20 (R19-P2-04): 분당구 short getter가 1~2회차 '분당', 3~5회차 '강남', 6회차+ '분당' 반환 시 검증 완료 지문 불일치로 즉시 거부(구조 검증 폴스루 차단)!
        {
          let g204C = 0, hist204Ref = null;
          const emLateShort = runEnv({
            fetch: async (u) => {
              if (!u.includes("capital_re.json")) return undefined;
              g204C++;
              if (g204C === 1) { hist204Ref = JSON.parse(JSON.stringify(histBaseGeo)); return { ok: true, status: 200, json: async () => hist204Ref }; }
              const cand = JSON.parse(JSON.stringify(geoMain));
              const bd = cand.regions.find(r => r.kb_code === "4113500000");
              let rds = 0;
              Object.defineProperty(bd, "short", { configurable: true, enumerable: true, get() { rds++; return (rds >= 3 && rds <= 5) ? "강남" : "분당"; } });
              return { ok: true, status: 200, json: async () => cand };
            },
          });
          await new Promise(r => setTimeout(r, 25));
          await emLateShort.win.openReRegionDrawer("4113500000", null, null, null);
          const bdLbl204 = emLateShort.svg.querySelector('[data-kb="4113500000"] .re-label-region');
          if (emLateShort.win.__RE_STATE.geo !== hist204Ref || !bdLbl204 || !bdLbl204.textContent.includes("분당") || bdLbl204.textContent.includes("강남")) {
            r5P101AMalformedSafe = false;
          }
        }

        // R20 (R19-P2-05): search_entries에 null 항목이 섞인 색인이 도착해도 검색 갱신 예외 없이 전역 re-regions-loaded 정상 발행!
        {
          const nullSrIdx = JSON.parse(JSON.stringify(regionsIdx));
          nullSrIdx.search_entries = [null, ...(nullSrIdx.search_entries || [])];
          let relNullIdx, iNull = 0, pubNullOk = false;
          const nullIdxG = new Promise(r => { relNullIdx = r; });
          const emNullSr = runEnv({
            fetch: async (u) => {
              if (u.includes("/api/re/regions.json")) {
                iNull++;
                if (iNull === 1) return { ok: false, status: 503 };
                await nullIdxG;
                return { ok: true, status: 200, json: async () => nullSrIdx };
              }
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 25));
          emNullSr.win.addEventListener("re-regions-loaded", (ev) => { if (ev && ev.detail && ev.detail.ok) pubNullOk = true; });
          const pRecNull = emNullSr.win.retryLoadReRegions();
          emNullSr.si.value = "성동구";
          emNullSr.si.dispatch("input");
          relNullIdx();
          await pRecNull;
          if (!pubNullOk || emNullSr.sr.querySelectorAll('[role="option"]').length !== 11) r5P101AMalformedSafe = false;
        }

        // R20 (R19-P2-06): run 16 성동구 드로어 미니맵 확대 + 탭·핀·카드버튼·외부링크 포커스 유지 중 run 17 자동 승급 시 확대 상태와 해당 포커스 컨트롤 그대로 보존!
        for (const focusKind of ["tab", "pin", "cardBtn", "cardLink"]) {
          const sdBkt206 = allDetails["1120000000"].detail_bucket;
          const idx16_206 = JSON.parse(JSON.stringify(regionsIdx));
          idx16_206.run_id = Math.max(1, Number(regionsIdx.run_id) - 1);
          idx16_206.release_tag = "re_run_prev_16";
          const sh16_206 = JSON.parse(JSON.stringify(detailsByBkt[sdBkt206]));
          Object.values(sh16_206).forEach(d => { d.run_id = idx16_206.run_id; d.release_tag = idx16_206.release_tag; });
          let i206 = 0;
          const emKeepFocus = runEnv({
            fetch: async (u) => {
              if (u.includes("/api/re/regions.json")) { i206++; return { ok: true, status: 200, json: async () => (i206 === 1 ? idx16_206 : regionsIdx) }; }
              if (u.includes(`/api/re/details/${sdBkt206}.json`)) {
                const is17 = u.includes(encodeURIComponent(regionsIdx.release_tag));
                return { ok: true, status: 200, json: async () => (is17 ? detailsByBkt[sdBkt206] : sh16_206) };
              }
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 25));
          await emKeepFocus.win.openReRegionDrawer("1120000000", null, null, null);
          const expB206 = emKeepFocus.doc.getElementById("re-drawer-minimap").querySelector(".re-mm-expand-btn");
          if (expB206) expB206.dispatch("click");
          let focusTargetBefore = null;
          if (focusKind === "tab") focusTargetBefore = emKeepFocus.doc.querySelectorAll("#re-drawer-dong-tabs .re-dong-tab")[1];
          else if (focusKind === "pin") focusTargetBefore = emKeepFocus.doc.getElementById("re-drawer-minimap").querySelector("[data-pin-complex]");
          else if (focusKind === "cardBtn") focusTargetBefore = emKeepFocus.doc.getElementById("re-drawer-complex-cards").querySelector(".re-complex-pick-btn");
          else focusTargetBefore = emKeepFocus.doc.getElementById("re-drawer-complex-cards").querySelector("a[href]");
          if (focusTargetBefore) focusTargetBefore.focus();
          await emKeepFocus.win.retryLoadReRegions(); // commits run 17 -> triggers automatic refresh!
          await new Promise(r => setTimeout(r, 35));
          const ae206 = emKeepFocus.doc.activeElement;
          const stillExp = emKeepFocus.win.__RE_STATE.minimapExpanded === true;
          let focusPreserved = false;
          if (focusKind === "tab") focusPreserved = Boolean(ae206 && ae206.classList.contains("re-dong-tab") && ae206.getAttribute("data-dong") === focusTargetBefore.getAttribute("data-dong"));
          else if (focusKind === "pin") focusPreserved = Boolean(ae206 && ae206.getAttribute("data-pin-complex") === focusTargetBefore.getAttribute("data-pin-complex"));
          else if (focusKind === "cardBtn") focusPreserved = Boolean(ae206 && ae206.classList.contains("re-complex-pick-btn"));
          else focusPreserved = Boolean(ae206 && ae206.tagName === "a" && ae206.getAttribute("href") === focusTargetBefore.getAttribute("href"));
          if (!stillExp || !focusPreserved) r5P101AMalformedSafe = false;
        }

        // R20 (R19-P2-07): 대체 지도 교체 시 highways·subway_lines가 비어 있거나 생략되어 활성 칩이 0개여도 포커스가 BODY로 추락하지 않고 가시 지도 컨트롤로 안전 이관!
        for (const omitMode of ["hwEmpty", "hwOmit", "subEmpty", "subOmit"]) {
          const alt207 = JSON.parse(JSON.stringify(geoMain));
          alt207.regions.find(r => r.kb_code === "4183000000").kb_code = "4199999999";
          const repl207 = JSON.parse(JSON.stringify(geoMain));
          if (omitMode === "hwEmpty") repl207.highways = [];
          else if (omitMode === "hwOmit") delete repl207.highways;
          else if (omitMode === "subEmpty") repl207.subway_lines = [];
          else delete repl207.subway_lines;
          let relG207, i207 = 0, g207 = 0;
          const g207Gate = new Promise(r => { relG207 = r; });
          const emEmptyChip = runEnv({
            fetch: async (u) => {
              if (u.includes("/api/re/regions.json")) { i207++; return i207 === 1 ? { ok: false, status: 503 } : { ok: true, status: 200, json: async () => regionsIdx }; }
              if (u.includes("capital_re.json")) {
                g207++;
                if (g207 === 1) return { ok: true, status: 200, json: async () => alt207 };
                await g207Gate;
                return { ok: true, status: 200, json: async () => repl207 };
              }
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 25));
          const stP207 = emEmptyChip.svg.querySelector('path[data-kb="4199999999"]');
          if (stP207) { stP207.focus(); stP207.dispatch("click", { stopPropagation() {} }); }
          await new Promise(r => setTimeout(r, 15));
          emEmptyChip.win.closeReRegionDrawer();
          const cSel207 = omitMode.startsWith("hw") ? '[data-hw-chip="gyeongbu"]' : '[data-sub-line="L1"]';
          const cBef207 = emEmptyChip.doc.querySelector(cSel207);
          if (cBef207) cBef207.focus();
          relG207();
          await new Promise(r => setTimeout(r, 35));
          const ae207 = emEmptyChip.doc.activeElement;
          if (!ae207 || ae207 === emEmptyChip.doc.body || !ae207.isConnected || emEmptyChip.svg.querySelectorAll("path.re-region-path").length !== 67) {
            r5P101AMalformedSafe = false;
          }
        }

        // R21 (R20-P1-01): 보존 새로고침(run 16→17, 분당 상세 샤드 11 보류) 진행 중 신 지오 설치 시 즉시 구 22경계 제거+재시도 노출(확대·탭·신 동 보류 중에도 0 유지 후 신 동 도착 시 22 복구)!
        {
          const bdBkt21 = allDetails["4113500000"].detail_bucket;
          const idx16_21 = JSON.parse(JSON.stringify(regionsIdx));
          idx16_21.run_id = Math.max(1, Number(regionsIdx.run_id) - 1);
          idx16_21.release_tag = "re_run_prev_16";
          const bdSh16_21 = JSON.parse(JSON.stringify(detailsByBkt[bdBkt21]));
          Object.values(bdSh16_21).forEach(d => { d.run_id = idx16_21.run_id; d.release_tag = idx16_21.release_tag; });
          const histGg21 = JSON.parse(JSON.stringify(gyeonggiDongs));
          const b0r21 = histGg21.by_gu["4113500000"][0].polys[0];
          b0r21[1] = [Number((b0r21[1][0] + 0.0002).toFixed(5)), b0r21[1][1]];
          const fnvJs21 = (s) => { let h = 0x811c9dc5; for (const b of Buffer.from(String(s), "utf8")) { h ^= b; h = Math.imul(h, 0x01000193) >>> 0; } return (h >>> 0).toString(16).padStart(8, "0"); };
          const q5Js21 = (v) => Math.floor(v * 100000 + 0.5);
          const bdGeoms21 = histGg21.by_gu["4113500000"].map(dp => `${String(dp.code || "").trim()}:${dp.name.trim()}:${dp.polys.length}:${dp.polys.map(r => `${r.length}:${fnvJs21(r.map(p => `${q5Js21(p[0])},${q5Js21(p[1])}`).join(";"))}`).join(",")}`).sort();
          const histCap21 = JSON.parse(JSON.stringify(geoMain));
          histCap21.meta.dong_manifest["4113500000"].geom_hash = fnvJs21(bdGeoms21.join("|"));
          histCap21.meta.dong_manifest["1144000000"].geom_hash = "deadbeef";
          let relCap21, relDet17_21, relNewGg21, i21 = 0, g21 = 0, gg21 = 0;
          const capG21 = new Promise(r => { relCap21 = r; });
          const detG21 = new Promise(r => { relDet17_21 = r; });
          const newGgG21 = new Promise(r => { relNewGg21 = r; });
          const emR21P101 = runEnv({
            fetch: async (u) => {
              if (u.includes("/api/re/regions.json")) { i21++; return { ok: true, status: 200, json: async () => (i21 === 1 ? idx16_21 : regionsIdx) }; }
              if (u.includes("capital_re.json")) {
                g21++;
                if (g21 === 1) return { ok: true, status: 200, json: async () => histCap21 };
                await capG21;
                return { ok: true, status: 200, json: async () => JSON.parse(JSON.stringify(geoMain)) };
              }
              if (u.includes("/api/re/details/")) {
                const bktM = u.match(/details\/([0-9a-f]{2})\.json/);
                const bk = bktM ? bktM[1] : bdBkt21;
                if (u.includes(encodeURIComponent(regionsIdx.release_tag))) {
                  if (bk === bdBkt21) await detG21;
                  return { ok: true, status: 200, json: async () => detailsByBkt[bk] };
                }
                const sh16 = JSON.parse(JSON.stringify(detailsByBkt[bk]));
                Object.values(sh16).forEach(d => { d.run_id = idx16_21.run_id; d.release_tag = idx16_21.release_tag; });
                return { ok: true, status: 200, json: async () => sh16 };
              }
              if (u.includes("gyeonggi_dongs.json")) {
                gg21++;
                if (gg21 === 1) return { ok: true, status: 200, json: async () => histGg21 };
                await newGgG21;
                return { ok: true, status: 200, json: async () => gyeonggiDongs };
              }
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 25));
          await emR21P101.win.openReRegionDrawer("4113500000", null, null, null);
          emR21P101.win.closeReRegionDrawer();
          await emR21P101.win.openReRegionDrawer("1144000000", null, null, null);
          const mpR21 = emR21P101.doc.getElementById("re-dongs-retry-btn");
          if (mpR21) mpR21.dispatch("click");
          await new Promise(r => setTimeout(r, 15));
          emR21P101.win.closeReRegionDrawer();
          await emR21P101.win.openReRegionDrawer("4113500000", null, null, null);
          const pIdx17_21 = emR21P101.win.retryLoadReRegions(); // confirms run 17; triggers preserved refresh holding detail 11
          await new Promise(r => setTimeout(r, 20));
          const hookAlive21 = typeof emR21P101.win.__RE_STATE.onGeoInstalled === "function";
          relCap21(); // current geo ff7952a1 installs while detail 11 is held!
          await new Promise(r => setTimeout(r, 30));
          const pAfterGeo21 = emR21P101.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
          const hasRetryAfterGeo21 = Boolean(emR21P101.doc.getElementById("re-dongs-retry-btn"));
          const exp21 = emR21P101.doc.getElementById("re-drawer-minimap").querySelector(".re-mm-expand-btn");
          if (exp21) exp21.dispatch("click");
          const pAfterExp21 = emR21P101.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
          const tab21 = Array.from(emR21P101.doc.querySelectorAll("#re-drawer-dong-tabs .re-dong-tab")).find(b => (b.getAttribute("data-dong") || "").includes("정자"));
          if (tab21) tab21.dispatch("click");
          const pAfterTab21 = emR21P101.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
          relDet17_21(); // detail 11 completes while new gyeonggi_dongs is still held!
          await new Promise(r => setTimeout(r, 25));
          const pWhileNewGgHeld = emR21P101.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
          relNewGg21();
          await pIdx17_21;
          await new Promise(r => setTimeout(r, 35));
          const pFinal21 = emR21P101.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
          if (!hookAlive21 || pAfterGeo21 !== 0 || !hasRetryAfterGeo21 || pAfterExp21 !== 0 || pAfterTab21 !== 0 || pWhileNewGgHeld !== 0 || pFinal21 !== 22 || emR21P101.doc.getElementById("re-dongs-retry-btn")) {
            r5P101AMalformedSafe = false;
          }
        }

        // R21 (R20-P1-02): 보존 새로고침(run 15→16) 진행 중 구 드로어의 잔존 재시도 버튼을 클릭해도 activeDrawerDongRetrySeq가 오염되지 않아 후속 run 17 승급이 정상 반영!
        {
          const sdBktP102 = allDetails["1120000000"].detail_bucket;
          const r17N21 = Number(regionsIdx.run_id);
          const mkIdx21 = (rid, tag) => { const o = JSON.parse(JSON.stringify(regionsIdx)); o.run_id = rid; o.release_tag = tag; return o; };
          const mkSh21 = (rid, tag) => { const o = JSON.parse(JSON.stringify(detailsByBkt[sdBktP102])); Object.values(o).forEach(d => { d.run_id = rid; d.release_tag = tag; }); return o; };
          let relDet16_21, iP102 = 0, dP102 = 0, detP102 = 0;
          const det16G21 = new Promise(r => { relDet16_21 = r; });
          const selP102 = [];
          const emObsRetry = runEnv({
            fetch: async (u) => {
              if (u.includes("/api/re/regions.json")) {
                iP102++;
                if (iP102 === 1) return { ok: true, status: 200, json: async () => mkIdx21(Math.max(1, r17N21 - 2), "re_run_prev_15") };
                if (iP102 === 2) return { ok: true, status: 200, json: async () => mkIdx21(Math.max(2, r17N21 - 1), "re_run_prev_16") };
                return { ok: true, status: 200, json: async () => regionsIdx };
              }
              if (u.includes(`/api/re/details/${sdBktP102}.json`)) {
                detP102++;
                if (u.includes("re_run_prev_15")) return { ok: true, status: 200, json: async () => mkSh21(Math.max(1, r17N21 - 2), "re_run_prev_15") };
                if (u.includes("re_run_prev_16")) { await det16G21; return { ok: true, status: 200, json: async () => mkSh21(Math.max(2, r17N21 - 1), "re_run_prev_16") }; }
                return { ok: true, status: 200, json: async () => detailsByBkt[sdBktP102] };
              }
              if (u.includes("seoul_dongs.json")) {
                dP102++;
                if (dP102 === 1) return { ok: false, status: 503 };
                return { ok: true, status: 200, json: async () => seoulDongs };
              }
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 25));
          emObsRetry.win.addEventListener("re-region-selected", (ev) => { if (ev && ev.detail) selP102.push(ev.detail); });
          await emObsRetry.win.openReRegionDrawer("1120000000", null, null, null); // run 15 with 503 dongs -> retry btn visible
          const pUp16 = emObsRetry.win.retryLoadReRegions(); // confirms run 16; holds run-16 detail
          await new Promise(r => setTimeout(r, 20));
          const staleBtn21 = emObsRetry.doc.getElementById("re-dongs-retry-btn");
          if (staleBtn21) staleBtn21.dispatch("click"); // click obsolete run-15 retry button!
          await new Promise(r => setTimeout(r, 15));
          const stuckFlag21 = emObsRetry.win.__RE_STATE.activeDrawerDongRetrySeq !== null;
          relDet16_21();
          await pUp16;
          await new Promise(r => setTimeout(r, 25));
          await emObsRetry.win.retryLoadReRegions(); // confirms run 17 -> MUST advance drawer to run 17!
          await new Promise(r => setTimeout(r, 35));
          const lastP102 = selP102[selP102.length - 1];
          if (stuckFlag21 || emObsRetry.win.__RE_STATE.activeDrawerDongRetrySeq !== null || detP102 !== 3 || !lastP102 || Number(lastP102.run_id) !== r17N21) {
            r5P101AMalformedSafe = false;
          }
        }

        // R21 (R20-P1-03): 초기 index·geo 503 + 드로어 사전검사 geo 2 503 이후 상세 교정 재조회가 geo 3을 복구하면 최종 커밋 전 최신 지오를 재평가해 17/17 행정동 즉시 로드!
        {
          const sdBktP103 = allDetails["1120000000"].detail_bucket;
          const sh16_103 = JSON.parse(JSON.stringify(detailsByBkt[sdBktP103]));
          Object.values(sh16_103).forEach(d => { d.run_id = Math.max(1, Number(regionsIdx.run_id) - 1); d.release_tag = "re_run_prev_16"; });
          let i103_21 = 0, g103_21 = 0, det103_21 = 0, sd103_21 = 0;
          const emPreFailRec = runEnv({
            fetch: async (u) => {
              if (u.includes("/api/re/regions.json")) {
                i103_21++;
                if (i103_21 === 1) return { ok: false, status: 503 };
                return { ok: true, status: 200, json: async () => regionsIdx };
              }
              if (u.includes("capital_re.json")) {
                g103_21++;
                if (g103_21 <= 2) return { ok: false, status: 503 };
                return { ok: true, status: 200, json: async () => JSON.parse(JSON.stringify(geoMain)) };
              }
              if (u.includes(`/api/re/details/${sdBktP103}.json`)) {
                det103_21++;
                return { ok: true, status: 200, json: async () => (det103_21 === 1 ? sh16_103 : detailsByBkt[sdBktP103]) };
              }
              if (u.includes("seoul_dongs.json")) { sd103_21++; return { ok: true, status: 200, json: async () => seoulDongs }; }
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 25));
          await emPreFailRec.win.openReRegionDrawer("1120000000", null, null, null);
          await new Promise(r => setTimeout(r, 30));
          const p103Dongs = emPreFailRec.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
          if (emPreFailRec.svg.querySelectorAll("path.re-region-path").length !== 67 || sd103_21 !== 1 || p103Dongs !== 17 || emPreFailRec.doc.getElementById("re-dongs-retry-btn")) {
            r5P101AMalformedSafe = false;
          }
        }

        // R21 (R20-P2-01): search_entries에 {label:"성동구", sub:{toString:null}} 비정상 객체가 포함되어도 색인 발행·지도 마운트·시뮬레이터 복구 모두 무중단 통과!
        {
          const badSubIdx21 = JSON.parse(JSON.stringify(regionsIdx));
          badSubIdx21.search_entries = [{ label: "성동구", sub: { toString: null }, kind: { toString: null } }].concat(badSubIdx21.search_entries || []);
          let iP201 = 0, gP201 = 0, pubOk201 = false;
          const emBadSub = runEnv({
            fetch: async (u) => {
              if (u.includes("/api/re/regions.json")) { iP201++; return iP201 === 1 ? { ok: false, status: 503 } : { ok: true, status: 200, json: async () => badSubIdx21 }; }
              if (u.includes("capital_re.json")) { gP201++; return gP201 === 1 ? { ok: false, status: 503 } : { ok: true, status: 200, json: async () => JSON.parse(JSON.stringify(geoMain)) }; }
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 25));
          emBadSub.win.addEventListener("re-regions-loaded", (ev) => { if (ev && ev.detail && ev.detail.ok) pubOk201 = true; });
          emBadSub.si.value = "성동구";
          emBadSub.si.dispatch("input");
          await emBadSub.win.retryLoadReRegions();
          await new Promise(r => setTimeout(r, 30));
          const hitsBadSub = emBadSub.sr.querySelectorAll('[role="option"]').length;
          if (!pubOk201 || emBadSub.win.__RE_STATE.regionsCommittedGen !== emBadSub.win.__RE_STATE.lastPublishedCommittedGen || emBadSub.svg.querySelectorAll("path.re-region-path").length !== 67 || hitsBadSub !== 11) {
            r5P101AMalformedSafe = false;
          }
        }

        // R21 (R20-P2-02): 선택 단지(트리마제) 외의 확대·5회 좌팬된 가시 핀(e편한세상 옥수파크힐스)에 포커스 둔 채 run 16→17 승급 시 팬 위치·포커스 핀 모두 리센터링 없이 정확 유지!
        {
          const sdBktP202 = allDetails["1120000000"].detail_bucket;
          const idx16_202 = JSON.parse(JSON.stringify(regionsIdx));
          idx16_202.run_id = Math.max(1, Number(regionsIdx.run_id) - 1);
          idx16_202.release_tag = "re_run_prev_16";
          const sh16_202 = JSON.parse(JSON.stringify(detailsByBkt[sdBktP202]));
          Object.values(sh16_202).forEach(d => { d.run_id = idx16_202.run_id; d.release_tag = idx16_202.release_tag; });
          let iP202 = 0;
          const emDeepPan = runEnv({
            fetch: async (u) => {
              if (u.includes("/api/re/regions.json")) { iP202++; return { ok: true, status: 200, json: async () => (iP202 === 1 ? idx16_202 : regionsIdx) }; }
              if (u.includes(`/api/re/details/${sdBktP202}.json`)) {
                const is17 = u.includes(encodeURIComponent(regionsIdx.release_tag));
                return { ok: true, status: 200, json: async () => (is17 ? detailsByBkt[sdBktP202] : sh16_202) };
              }
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 25));
          await emDeepPan.win.openReRegionDrawer("1120000000", "성수동", "트리마제", null);
          const exp202 = emDeepPan.doc.getElementById("re-drawer-minimap").querySelector(".re-mm-expand-btn");
          if (exp202) exp202.dispatch("click");
          const zIn202 = emDeepPan.doc.getElementById("re-drawer-minimap").querySelector('[aria-label="동 지도 확대"]');
          const panL202 = emDeepPan.doc.getElementById("re-drawer-minimap").querySelector('[aria-label="동 지도 왼쪽으로 이동"]');
          for (let z = 0; z < 3; z++) if (zIn202) zIn202.dispatch("click");
          for (let p = 0; p < 5; p++) if (panL202) panL202.dispatch("click");
          const visPinBefore = Array.from(emDeepPan.doc.getElementById("re-drawer-minimap").querySelectorAll('[data-pin-complex][tabindex="0"]'))
            .find(el => el.getAttribute("data-pin-complex") !== "트리마제") ||
            emDeepPan.doc.getElementById("re-drawer-minimap").querySelector('[data-pin-complex][tabindex="0"]');
          const pinNm202 = visPinBefore ? visPinBefore.getAttribute("data-pin-complex") : "";
          if (visPinBefore) visPinBefore.focus();
          const txBefore202 = emDeepPan.win.__RE_STATE.mmView.tx;
          const tyBefore202 = emDeepPan.win.__RE_STATE.mmView.ty;
          await emDeepPan.win.retryLoadReRegions(); // confirms run 17 -> preserved refresh!
          await new Promise(r => setTimeout(r, 40));
          const txAfter202 = emDeepPan.win.__RE_STATE.mmView.tx;
          const tyAfter202 = emDeepPan.win.__RE_STATE.mmView.ty;
          const ae202 = emDeepPan.doc.activeElement;
          if (!pinNm202 || txAfter202 !== txBefore202 || tyAfter202 !== tyBefore202 || !ae202 || ae202.getAttribute("data-pin-complex") !== pinNm202) {
            r5P101AMalformedSafe = false;
          }
        }

        // R21 (R20-P2-03): geom_hash를 유지한 채 names_hash·codes_hash·count만 단독 변경한 신 지오 설치 시 3종 모두 즉시 22→0 무효화 및 재시도 버튼 노출!
        for (const mField of ["names_hash", "codes_hash", "count"]) {
          const initGeo203 = JSON.parse(JSON.stringify(geoMain));
          initGeo203.meta.dong_manifest["1144000000"].geom_hash = "deadbeef";
          const replGeo203 = JSON.parse(JSON.stringify(geoMain));
          if (mField === "count") replGeo203.meta.dong_manifest["4113500000"].count = 21;
          else replGeo203.meta.dong_manifest["4113500000"][mField] = "cafebabe";
          let relRep203, g203 = 0;
          const repG203 = new Promise(r => { relRep203 = r; });
          const emManFld = runEnv({
            fetch: async (u) => {
              if (u.includes("capital_re.json")) {
                g203++;
                if (g203 === 1) return { ok: true, status: 200, json: async () => initGeo203 };
                await repG203;
                return { ok: true, status: 200, json: async () => replGeo203 };
              }
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 25));
          await emManFld.win.openReRegionDrawer("4113500000", null, null, null);
          emManFld.win.closeReRegionDrawer();
          await emManFld.win.openReRegionDrawer("1144000000", null, null, null);
          const mR203 = emManFld.doc.getElementById("re-dongs-retry-btn");
          if (mR203) mR203.dispatch("click");
          await new Promise(r => setTimeout(r, 15));
          emManFld.win.closeReRegionDrawer();
          await emManFld.win.openReRegionDrawer("4113500000", null, null, null);
          relRep203();
          await new Promise(r => setTimeout(r, 35));
          const cnt203 = emManFld.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
          if (cnt203 !== 0 || !emManFld.doc.getElementById("re-dongs-retry-btn")) {
            r5P101AMalformedSafe = false;
          }
        }

        // R21 (R20-P2-04): 교체·롤백 이중 장애로 teardownMountedMap(true)가 state.geo를 비울 때 열린 드로어의 구 22경계·구 캐시 모두 즉시 무효화 + 재시도 버튼 노출!
        {
          const histGg204 = JSON.parse(JSON.stringify(gyeonggiDongs));
          const b0r204 = histGg204.by_gu["4113500000"][0].polys[0];
          b0r204[1] = [Number((b0r204[1][0] + 0.0002).toFixed(5)), b0r204[1][1]];
          const fnv204 = (s) => { let h = 0x811c9dc5; for (const b of Buffer.from(String(s), "utf8")) { h ^= b; h = Math.imul(h, 0x01000193) >>> 0; } return (h >>> 0).toString(16).padStart(8, "0"); };
          const q5204 = (v) => Math.floor(v * 100000 + 0.5);
          const bdG204 = histGg204.by_gu["4113500000"].map(dp => `${String(dp.code || "").trim()}:${dp.name.trim()}:${dp.polys.length}:${dp.polys.map(r => `${r.length}:${fnv204(r.map(p => `${q5204(p[0])},${q5204(p[1])}`).join(";"))}`).join(",")}`).sort();
          const histCap204 = JSON.parse(JSON.stringify(geoMain));
          histCap204.meta.dong_manifest["4113500000"].geom_hash = fnv204(bdG204.join("|"));
          histCap204.meta.dong_manifest["1144000000"].geom_hash = "deadbeef";
          let relCap204, g204 = 0, th204 = 0;
          const capG204 = new Promise(r => { relCap204 = r; });
          const emDfDrawer = runEnv({
            onWinAddListener: (t) => {
              if (t === "krx:themechange") {
                th204++;
                if (th204 === 2 || th204 === 3) throw new Error("Simulated double fault");
              }
            },
            fetch: async (u) => {
              if (u.includes("capital_re.json")) {
                g204++;
                if (g204 === 1) return { ok: true, status: 200, json: async () => histCap204 };
                await capG204;
                return { ok: true, status: 200, json: async () => JSON.parse(JSON.stringify(geoMain)) };
              }
              if (u.includes("gyeonggi_dongs.json")) return { ok: true, status: 200, json: async () => histGg204 };
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 25));
          await emDfDrawer.win.openReRegionDrawer("4113500000", null, null, null);
          emDfDrawer.win.closeReRegionDrawer();
          await emDfDrawer.win.openReRegionDrawer("1144000000", null, null, null);
          const mR204 = emDfDrawer.doc.getElementById("re-dongs-retry-btn");
          if (mR204) mR204.dispatch("click");
          await new Promise(r => setTimeout(r, 15));
          emDfDrawer.win.closeReRegionDrawer();
          await emDfDrawer.win.openReRegionDrawer("4113500000", null, null, null);
          relCap204();
          await new Promise(r => setTimeout(r, 35));
          const dfDrawerPolys = emDfDrawer.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
          const dfCacheGone = !(emDfDrawer.win.__RE_STATE.gyeonggiDongs && emDfDrawer.win.__RE_STATE.gyeonggiDongs["4113500000"]);
          if (emDfDrawer.win.__RE_STATE.geo !== null || emDfDrawer.svg.querySelectorAll("path.re-region-path").length !== 0 || dfDrawerPolys !== 0 || !dfCacheGone || !emDfDrawer.doc.getElementById("re-dongs-retry-btn")) {
            r5P101AMalformedSafe = false;
          }
        }

        // R22 (R21-P1-01): 무효화 직후 잔존 아파트 카드 클릭 시 (a) 이중 장애 후 geo=null·확대·503 재복구, (b) 신 지오 설치+경기동 보류, (c) 분당 매니페스트 누락 모두 구 22경계 복원 0건 + 6개 핀·확대 버튼 유지!
        for (const cardMode of ["doubleFault", "heldCurrentGg", "missingBdManifest"]) {
          const histGg22 = JSON.parse(JSON.stringify(gyeonggiDongs));
          const b0r22 = histGg22.by_gu["4113500000"][0].polys[0];
          b0r22[1] = [Number((b0r22[1][0] + 0.0002).toFixed(5)), b0r22[1][1]];
          const fnv22 = (s) => { let h = 0x811c9dc5; for (const b of Buffer.from(String(s), "utf8")) { h ^= b; h = Math.imul(h, 0x01000193) >>> 0; } return (h >>> 0).toString(16).padStart(8, "0"); };
          const q522 = (v) => Math.floor(v * 100000 + 0.5);
          const bdG22 = histGg22.by_gu["4113500000"].map(dp => `${String(dp.code || "").trim()}:${dp.name.trim()}:${dp.polys.length}:${dp.polys.map(r => `${r.length}:${fnv22(r.map(p => `${q522(p[0])},${q522(p[1])}`).join(";"))}`).join(",")}`).sort();
          const histCap22 = JSON.parse(JSON.stringify(geoMain));
          histCap22.meta.dong_manifest["4113500000"].geom_hash = fnv22(bdG22.join("|"));
          histCap22.meta.dong_manifest["1144000000"].geom_hash = "deadbeef";
          const replCap22 = JSON.parse(JSON.stringify(geoMain));
          if (cardMode === "missingBdManifest") delete replCap22.meta.dong_manifest["4113500000"];
          let relCap22, relGg22, g22 = 0, gg22 = 0, th22 = 0;
          const capG22 = new Promise(r => { relCap22 = r; });
          const ggHold22 = new Promise(r => { relGg22 = r; });
          const emCardInv = runEnv({
            onWinAddListener: (t) => {
              if (cardMode === "doubleFault" && t === "krx:themechange") {
                th22++;
                if (th22 === 2 || th22 === 3) throw new Error("Simulated double fault");
              }
            },
            fetch: async (u) => {
              if (u.includes("capital_re.json")) {
                g22++;
                if (g22 === 1) return { ok: true, status: 200, json: async () => histCap22 };
                if (g22 === 2) { await capG22; return { ok: true, status: 200, json: async () => replCap22 }; }
                return { ok: true, status: 200, json: async () => JSON.parse(JSON.stringify(geoMain)) };
              }
              if (u.includes("gyeonggi_dongs.json")) {
                gg22++;
                if (gg22 === 1) return { ok: true, status: 200, json: async () => histGg22 };
                if (cardMode === "heldCurrentGg") { await ggHold22; return { ok: true, status: 200, json: async () => gyeonggiDongs }; }
                return { ok: false, status: 503 };
              }
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 25));
          await emCardInv.win.openReRegionDrawer("4113500000", null, null, null);
          emCardInv.win.closeReRegionDrawer();
          await emCardInv.win.openReRegionDrawer("1144000000", null, null, null);
          const mR22 = emCardInv.doc.getElementById("re-dongs-retry-btn");
          if (mR22) mR22.dispatch("click");
          await new Promise(r => setTimeout(r, 15));
          emCardInv.win.closeReRegionDrawer();
          await emCardInv.win.openReRegionDrawer("4113500000", null, null, null);
          relCap22();
          await new Promise(r => setTimeout(r, 35));
          const cardEl22 = emCardInv.doc.querySelector('#re-drawer-complex-cards [data-complex-name="판교 푸르지오 그랑블"]');
          if (cardEl22) cardEl22.dispatch("click");
          await new Promise(r => setTimeout(r, 15));
          const mm22 = emCardInv.doc.getElementById("re-drawer-minimap");
          const polysAfterCard = mm22.querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
          const pinsAfterCard = mm22.querySelectorAll("[data-pin-complex]").length;
          const expBtnAfterCard = mm22.querySelector(".re-mm-expand-btn");
          if (expBtnAfterCard) expBtnAfterCard.dispatch("click");
          const polysAfterExp = mm22.querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
          if (cardMode === "doubleFault") {
            await emCardInv.win.retryLoadReRegions();
            await new Promise(r => setTimeout(r, 30));
          }
          const polysFinal22 = mm22.querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
          if (cardMode === "heldCurrentGg") relGg22();
          if (
            !cardEl22 || polysAfterCard !== 0 || pinsAfterCard !== 6 || !expBtnAfterCard ||
            polysAfterExp !== 0 || polysFinal22 !== 0 || !emCardInv.doc.getElementById("re-dongs-retry-btn")
          ) {
            r5P101AMalformedSafe = false;
          }
        }

        // R22 (R21-P2-01): 캐시된 분당 2번째 동 dp.polys 3회차 null/예외 게터가 evictInvalidDongCaches에서 onGeoInstalled를 중단시키지 않고 22→0 무효화+재시도 보장!
        for (const gMode of ["thirdNull", "thirdThrow"]) {
          const histGg211 = JSON.parse(JSON.stringify(gyeonggiDongs));
          const b0r211 = histGg211.by_gu["4113500000"][0].polys[0];
          b0r211[1] = [Number((b0r211[1][0] + 0.0002).toFixed(5)), b0r211[1][1]];
          const fnv211 = (s) => { let h = 0x811c9dc5; for (const b of Buffer.from(String(s), "utf8")) { h ^= b; h = Math.imul(h, 0x01000193) >>> 0; } return (h >>> 0).toString(16).padStart(8, "0"); };
          const q5211 = (v) => Math.floor(v * 100000 + 0.5);
          const bdG211 = histGg211.by_gu["4113500000"].map(dp => `${String(dp.code || "").trim()}:${dp.name.trim()}:${dp.polys.length}:${dp.polys.map(r => `${r.length}:${fnv211(r.map(p => `${q5211(p[0])},${q5211(p[1])}`).join(";"))}`).join(",")}`).sort();
          const histCap211 = JSON.parse(JSON.stringify(geoMain));
          histCap211.meta.dong_manifest["4113500000"].geom_hash = fnv211(bdG211.join("|"));
          histCap211.meta.dong_manifest["1144000000"].geom_hash = "deadbeef";
          let relCap211, g211 = 0;
          const capG211 = new Promise(r => { relCap211 = r; });
          const emEvictSafe = runEnv({
            fetch: async (u) => {
              if (u.includes("capital_re.json")) {
                g211++;
                if (g211 === 1) return { ok: true, status: 200, json: async () => histCap211 };
                await capG211;
                return { ok: true, status: 200, json: async () => JSON.parse(JSON.stringify(geoMain)) };
              }
              if (u.includes("gyeonggi_dongs.json")) return { ok: true, status: 200, json: async () => histGg211 };
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 25));
          await emEvictSafe.win.openReRegionDrawer("4113500000", null, null, null);
          emEvictSafe.win.closeReRegionDrawer();
          await emEvictSafe.win.openReRegionDrawer("1144000000", null, null, null);
          const mR211 = emEvictSafe.doc.getElementById("re-dongs-retry-btn");
          if (mR211) mR211.dispatch("click");
          await new Promise(r => setTimeout(r, 15));
          emEvictSafe.win.closeReRegionDrawer();
          await emEvictSafe.win.openReRegionDrawer("4113500000", null, null, null);
          const target211 = emEvictSafe.win.__RE_STATE.gyeonggiDongs["4113500000"][1];
          const origPolys211 = target211.polys;
          let pReads211 = 0;
          Object.defineProperty(target211, "polys", {
            configurable: true,
            enumerable: true,
            get() {
              pReads211++;
              if (pReads211 >= 3) {
                if (gMode === "thirdThrow") throw new Error("Simulated getter throw");
                return null;
              }
              return origPolys211;
            },
          });
          const tb211 = emEvictSafe.doc.querySelector("#re-drawer-dong-tabs .re-dong-tab");
          if (tb211) tb211.dispatch("click"); // read 1
          if (tb211) tb211.dispatch("click"); // read 2
          relCap211(); // evictInvalidDongCaches triggers read 3!
          await new Promise(r => setTimeout(r, 35));
          const pCnt211 = emEvictSafe.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
          const cacheGone211 = !(emEvictSafe.win.__RE_STATE.gyeonggiDongs && emEvictSafe.win.__RE_STATE.gyeonggiDongs["4113500000"]);
          if (pCnt211 !== 0 || !cacheGone211 || !emEvictSafe.doc.getElementById("re-dongs-retry-btn")) {
            r5P101AMalformedSafe = false;
          }
        }

        // R22 (R21-P2-02): names_hash·codes_hash 누락/null/빈문자열 불완전 매니페스트 4종 모두 구 캐시 재사용 금지(0경계+재시도 유지)!
        for (const incMode of ["delNames", "nullNames", "delCodes", "emptyCodes"]) {
          const initGeo212 = JSON.parse(JSON.stringify(geoMain));
          initGeo212.meta.dong_manifest["1144000000"].geom_hash = "deadbeef";
          const replGeo212 = JSON.parse(JSON.stringify(geoMain));
          if (incMode === "delNames") delete replGeo212.meta.dong_manifest["4113500000"].names_hash;
          else if (incMode === "nullNames") replGeo212.meta.dong_manifest["4113500000"].names_hash = null;
          else if (incMode === "delCodes") delete replGeo212.meta.dong_manifest["4113500000"].codes_hash;
          else replGeo212.meta.dong_manifest["4113500000"].codes_hash = "";
          let relRep212, g212 = 0;
          const repG212 = new Promise(r => { relRep212 = r; });
          const emIncMan = runEnv({
            fetch: async (u) => {
              if (u.includes("capital_re.json")) {
                g212++;
                if (g212 === 1) return { ok: true, status: 200, json: async () => initGeo212 };
                await repG212;
                return { ok: true, status: 200, json: async () => replGeo212 };
              }
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 25));
          await emIncMan.win.openReRegionDrawer("4113500000", null, null, null);
          emIncMan.win.closeReRegionDrawer();
          await emIncMan.win.openReRegionDrawer("1144000000", null, null, null);
          const mR212 = emIncMan.doc.getElementById("re-dongs-retry-btn");
          if (mR212) mR212.dispatch("click");
          await new Promise(r => setTimeout(r, 15));
          emIncMan.win.closeReRegionDrawer();
          await emIncMan.win.openReRegionDrawer("4113500000", null, null, null);
          relRep212();
          await new Promise(r => setTimeout(r, 35));
          const cnt212 = emIncMan.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
          if (cnt212 !== 0 || !emIncMan.doc.getElementById("re-dongs-retry-btn")) {
            r5P101AMalformedSafe = false;
          }
        }

        // R22 (R21-P2-03): 목적지(kb·좌표) 없는 비정상 검색 항목 {"label":"트리마제","sub":{"toString":null}}을 완전 제외해 기본 Enter 시 정품 아파트 드로어가 정상 오픈!
        {
          const badTrimIdx = JSON.parse(JSON.stringify(regionsIdx));
          badTrimIdx.search_entries = [{ label: "트리마제", sub: { toString: null } }].concat(badTrimIdx.search_entries || []);
          let trimDetC = 0;
          const emTrim = runEnv({
            fetch: async (u) => {
              if (u.includes("/api/re/regions.json")) return { ok: true, status: 200, json: async () => badTrimIdx };
              if (u.includes("/api/re/details/")) { trimDetC++; return undefined; }
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 25));
          emTrim.si.value = "트리마제";
          emTrim.si.dispatch("input");
          emTrim.si.dispatch("keydown", { key: "Enter" });
          await new Promise(r => setTimeout(r, 35));
          if (trimDetC < 1 || emTrim.doc.getElementById("re-drawer").hidden !== false || emTrim.win.__RE_STATE.selectedKb !== "1120000000") {
            r5P101AMalformedSafe = false;
          }
        }

        // R22 (R21-P2-04): run 16 보류 상세가 HTTP 503 또는 손상 JSON으로 실패해도 이미 확정된 run 17로 즉시 세대 승급 재시도해 정상 오픈!
        for (const fail16Mode of ["http503", "badJson"]) {
          const sdBkt214 = allDetails["1120000000"].detail_bucket;
          const r17N214 = Number(regionsIdx.run_id);
          const mkIdx214 = (rid, tag) => { const o = JSON.parse(JSON.stringify(regionsIdx)); o.run_id = rid; o.release_tag = tag; return o; };
          const mkSh214 = (rid, tag) => { const o = JSON.parse(JSON.stringify(detailsByBkt[sdBkt214])); Object.values(o).forEach(d => { d.run_id = rid; d.release_tag = tag; }); return o; };
          let relSh16_214, i214 = 0, det214 = 0;
          const sh16G214 = new Promise(r => { relSh16_214 = r; });
          const sel214 = [];
          const emSupFail = runEnv({
            fetch: async (u) => {
              if (u.includes("/api/re/regions.json")) {
                i214++;
                if (i214 === 1) return { ok: true, status: 200, json: async () => mkIdx214(Math.max(1, r17N214 - 2), "re_run_prev_15") };
                if (i214 === 2) return { ok: true, status: 200, json: async () => mkIdx214(Math.max(2, r17N214 - 1), "re_run_prev_16") };
                return { ok: true, status: 200, json: async () => regionsIdx };
              }
              if (u.includes(`/api/re/details/${sdBkt214}.json`)) {
                det214++;
                if (u.includes("re_run_prev_15")) return { ok: true, status: 200, json: async () => mkSh214(Math.max(1, r17N214 - 2), "re_run_prev_15") };
                if (u.includes("re_run_prev_16")) {
                  await sh16G214;
                  if (fail16Mode === "http503") return { ok: false, status: 503 };
                  return { ok: true, status: 200, json: async () => { throw new SyntaxError("Malformed JSON"); } };
                }
                return { ok: true, status: 200, json: async () => detailsByBkt[sdBkt214] };
              }
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 25));
          emSupFail.win.addEventListener("re-region-selected", (ev) => { if (ev && ev.detail) sel214.push(ev.detail); });
          await emSupFail.win.openReRegionDrawer("1120000000", null, null, null);
          const p16_214 = emSupFail.win.retryLoadReRegions(); // confirms run 16, holds shard 16
          await new Promise(r => setTimeout(r, 15));
          await p16_214;
          await emSupFail.win.retryLoadReRegions(); // confirms run 17 while shard 16 is still held!
          await new Promise(r => setTimeout(r, 10));
          relSh16_214(); // shard 16 fails with 503 / bad JSON -> MUST hop to run 17!
          await new Promise(r => setTimeout(r, 40));
          const last214 = sel214[sel214.length - 1];
          if (det214 !== 3 || !last214 || Number(last214.run_id) !== r17N214 || emSupFail.doc.getElementById("re-drawer-retry")) {
            r5P101AMalformedSafe = false;
          }
        }

        // R22 (R21-P2-05): ctrl.signal.aborted===false 인 라이브 요청에서 응답 스트림 AbortError 발생 시 (a) 상세 재시도 버튼 노출, (b) 동 재시도 버튼 즉시 재활성화!
        {
          const sdBkt215 = allDetails["1120000000"].detail_bucket;
          const idx15_215 = JSON.parse(JSON.stringify(regionsIdx));
          idx15_215.run_id = Math.max(1, Number(regionsIdx.run_id) - 2);
          idx15_215.release_tag = "re_run_prev_15";
          const sh15_215 = JSON.parse(JSON.stringify(detailsByBkt[sdBkt215]));
          Object.values(sh15_215).forEach(d => { d.run_id = idx15_215.run_id; d.release_tag = idx15_215.release_tag; });
          let i215 = 0;
          const emStreamAbDet = runEnv({
            fetch: async (u) => {
              if (u.includes("/api/re/regions.json")) { i215++; return { ok: true, status: 200, json: async () => (i215 === 1 ? idx15_215 : regionsIdx) }; }
              if (u.includes(`/api/re/details/${sdBkt215}.json`)) {
                if (u.includes("re_run_prev_15")) return { ok: true, status: 200, json: async () => sh15_215 };
                const ae = new Error("Stream interrupted"); ae.name = "AbortError";
                throw ae;
              }
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 25));
          await emStreamAbDet.win.openReRegionDrawer("1120000000", null, null, null);
          await emStreamAbDet.win.retryLoadReRegions(); // run 17 detail throws stream AbortError while drawer still live!
          await new Promise(r => setTimeout(r, 35));
          if (!emStreamAbDet.doc.getElementById("re-drawer-retry")) {
            r5P101AMalformedSafe = false;
          }

          let s215 = 0;
          const emStreamAbDong = runEnv({
            fetch: async (u) => {
              if (u.includes("seoul_dongs.json")) {
                s215++;
                if (s215 === 1) return { ok: false, status: 503 };
                const ae = new Error("Stream interrupted"); ae.name = "AbortError";
                throw ae;
              }
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 25));
          await emStreamAbDong.win.openReRegionDrawer("1120000000", null, null, null);
          const db215 = emStreamAbDong.doc.getElementById("re-dongs-retry-btn");
          if (db215) db215.dispatch("click");
          await new Promise(r => setTimeout(r, 30));
          if (!db215 || db215.disabled !== false || emStreamAbDong.win.__RE_STATE.activeDrawerDongRetrySeq !== null) {
            r5P101AMalformedSafe = false;
          }
        }

        // R23 (R22-P2-01): 동일 매니페스트 서명(수원 영통 4111700000)에서 배후 캐시 배열이 3회차 게터로 축출되면 드로어 소유 폴리곤도 즉시 무효화되어 잔존 카드 클릭 시 0경계·4핀·확대버튼 유지!
        {
          const initGeo221 = JSON.parse(JSON.stringify(geoMain));
          initGeo221.meta.dong_manifest["1144000000"].geom_hash = "deadbeef";
          let relCap221, relGg221, g221 = 0, gg221 = 0;
          const capG221 = new Promise(r => { relCap221 = r; });
          const ggHold221 = new Promise(r => { relGg221 = r; });
          const emSameSigEvict = runEnv({
            fetch: async (u) => {
              if (u.includes("capital_re.json")) {
                g221++;
                if (g221 === 1) return { ok: true, status: 200, json: async () => initGeo221 };
                await capG221;
                return { ok: true, status: 200, json: async () => JSON.parse(JSON.stringify(geoMain)) };
              }
              if (u.includes("gyeonggi_dongs.json")) {
                gg221++;
                if (gg221 === 1) return { ok: true, status: 200, json: async () => gyeonggiDongs };
                await ggHold221;
                return { ok: true, status: 200, json: async () => gyeonggiDongs };
              }
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 25));
          await emSameSigEvict.win.openReRegionDrawer("4111700000", null, null, null);
          emSameSigEvict.win.closeReRegionDrawer();
          await emSameSigEvict.win.openReRegionDrawer("1144000000", null, null, null);
          const mR221 = emSameSigEvict.doc.getElementById("re-dongs-retry-btn");
          if (mR221) mR221.dispatch("click");
          await new Promise(r => setTimeout(r, 15));
          emSameSigEvict.win.closeReRegionDrawer();
          await emSameSigEvict.win.openReRegionDrawer("4111700000", null, null, null);
          const ytTarget = emSameSigEvict.win.__RE_STATE.gyeonggiDongs["4111700000"][1];
          const ytOrigP = ytTarget.polys;
          let ytReads = 0;
          Object.defineProperty(ytTarget, "polys", {
            configurable: true,
            enumerable: true,
            get() { ytReads++; return ytReads >= 3 ? null : ytOrigP; },
          });
          const ytTab = emSameSigEvict.doc.querySelector("#re-drawer-dong-tabs .re-dong-tab");
          if (ytTab) ytTab.dispatch("click"); // read 1
          if (ytTab) ytTab.dispatch("click"); // read 2
          relCap221(); // evictInvalidDongCaches triggers read 3 -> evicts 4111700000 despite unchanged geom_hash!
          await new Promise(r => setTimeout(r, 35));
          const mm221 = emSameSigEvict.doc.getElementById("re-drawer-minimap");
          const pBeforeCard221 = mm221.querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
          const card221 = emSameSigEvict.doc.querySelector('#re-drawer-complex-cards [data-complex-name="광교 중흥S클래스"]') ||
            emSameSigEvict.doc.querySelector("#re-drawer-complex-cards [data-complex-name]");
          if (card221) card221.dispatch("click");
          await new Promise(r => setTimeout(r, 15));
          const pAfterCard221 = mm221.querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
          const pinsAfterCard221 = mm221.querySelectorAll("[data-pin-complex]").length;
          const expAfterCard221 = mm221.querySelector(".re-mm-expand-btn");
          relGg221();
          if (pBeforeCard221 !== 0 || pAfterCard221 !== 0 || pinsAfterCard221 < 4 || !expAfterCard221 || !emSameSigEvict.doc.getElementById("re-dongs-retry-btn")) {
            r5P101AMalformedSafe = false;
          }
        }

        // R23 (R22-P2-02): 앞뒤 공백 패딩된 매니페스트 해시(" ab762166 ") 3종(names_hash·codes_hash·geom_hash) 모두 검증·서명·렌더 일관되게 즉시 22→0 거부+재시도 노출!
        for (const padField of ["names_hash", "codes_hash", "geom_hash"]) {
          const initGeo222 = JSON.parse(JSON.stringify(geoMain));
          initGeo222.meta.dong_manifest["1144000000"].geom_hash = "deadbeef";
          const replGeo222 = JSON.parse(JSON.stringify(geoMain));
          replGeo222.meta.dong_manifest["4113500000"][padField] = ` ${replGeo222.meta.dong_manifest["4113500000"][padField]} `;
          let relCap222, g222 = 0;
          const capG222 = new Promise(r => { relCap222 = r; });
          const emPadHash = runEnv({
            fetch: async (u) => {
              if (u.includes("capital_re.json")) {
                g222++;
                if (g222 === 1) return { ok: true, status: 200, json: async () => initGeo222 };
                await capG222;
                return { ok: true, status: 200, json: async () => replGeo222 };
              }
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 25));
          await emPadHash.win.openReRegionDrawer("4113500000", null, null, null);
          emPadHash.win.closeReRegionDrawer();
          await emPadHash.win.openReRegionDrawer("1144000000", null, null, null);
          const mR222 = emPadHash.doc.getElementById("re-dongs-retry-btn");
          if (mR222) mR222.dispatch("click");
          await new Promise(r => setTimeout(r, 15));
          emPadHash.win.closeReRegionDrawer();
          await emPadHash.win.openReRegionDrawer("4113500000", null, null, null);
          relCap222();
          await new Promise(r => setTimeout(r, 35));
          const cnt222 = emPadHash.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
          if (cnt222 !== 0 || !emPadHash.doc.getElementById("re-dongs-retry-btn")) {
            r5P101AMalformedSafe = false;
          }
        }

        // R23 (R22-P2-03): {"label":"트리마제","kb":"toString"} 상속 프로토타입 속성 kb를 고유 속성 검사로 원천 제외해 정품 329건 유지·성동구 11건·Enter 시 1120000000 정상 오픈!
        {
          const protoIdx223 = JSON.parse(JSON.stringify(regionsIdx));
          protoIdx223.search_entries = [
            { label: "트리마제", kb: "toString" },
            { label: "성동구", kb: "constructor" },
          ].concat(protoIdx223.search_entries || []);
          const emProtoKb = runEnv({
            fetch: async (u) => {
              if (u.includes("/api/re/regions.json")) return { ok: true, status: 200, json: async () => protoIdx223 };
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 25));
          emProtoKb.si.value = "성동구";
          emProtoKb.si.dispatch("input");
          const sdHits223 = emProtoKb.sr.querySelectorAll('[role="option"]').length;
          emProtoKb.si.value = "트리마제";
          emProtoKb.si.dispatch("input");
          emProtoKb.si.dispatch("keydown", { key: "Enter" });
          await new Promise(r => setTimeout(r, 35));
          if (
            emProtoKb.win.__RE_STATE.searchEntriesFromApi.length !== (regionsIdx.search_entries || []).length ||
            sdHits223 !== 11 ||
            emProtoKb.win.__RE_STATE.selectedKb !== "1120000000" ||
            emProtoKb.doc.getElementById("re-drawer-retry")
          ) {
            r5P101AMalformedSafe = false;
          }
        }

        // R23 (R22-P2-04): run 15→16→17 승급 중 보류 run-16 실패 후 자동 승급된 run-17 샤드가 보류된 상태에서 잔존 카드·탭·확대 클릭 시 중복 요청 없이 [15,16,17] 3건으로 완료!
        {
          const sdBkt224 = allDetails["1120000000"].detail_bucket;
          const r17N224 = Number(regionsIdx.run_id);
          const mkIdx224 = (rid, tag) => { const o = JSON.parse(JSON.stringify(regionsIdx)); o.run_id = rid; o.release_tag = tag; return o; };
          const mkSh224 = (rid, tag) => { const o = JSON.parse(JSON.stringify(detailsByBkt[sdBkt224])); Object.values(o).forEach(d => { d.run_id = rid; d.release_tag = tag; }); return o; };
          let relSh16_224, relSh17_224, i224 = 0, det224 = 0;
          const sh16G224 = new Promise(r => { relSh16_224 = r; });
          const sh17G224 = new Promise(r => { relSh17_224 = r; });
          const emHopMarker = runEnv({
            fetch: async (u) => {
              if (u.includes("/api/re/regions.json")) {
                i224++;
                if (i224 === 1) return { ok: true, status: 200, json: async () => mkIdx224(Math.max(1, r17N224 - 2), "re_run_prev_15") };
                if (i224 === 2) return { ok: true, status: 200, json: async () => mkIdx224(Math.max(2, r17N224 - 1), "re_run_prev_16") };
                return { ok: true, status: 200, json: async () => regionsIdx };
              }
              if (u.includes(`/api/re/details/${sdBkt224}.json`)) {
                det224++;
                if (u.includes("re_run_prev_15")) return { ok: true, status: 200, json: async () => mkSh224(Math.max(1, r17N224 - 2), "re_run_prev_15") };
                if (u.includes("re_run_prev_16")) { await sh16G224; return { ok: false, status: 503 }; }
                if (det224 === 3) { await sh17G224; return { ok: true, status: 200, json: async () => detailsByBkt[sdBkt224] }; }
                return { ok: false, status: 503 }; // duplicate 4th request MUST NOT happen!
              }
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 25));
          await emHopMarker.win.openReRegionDrawer("1120000000", null, null, null);
          const p16_224 = emHopMarker.win.retryLoadReRegions();
          await new Promise(r => setTimeout(r, 15));
          await p16_224;
          await emHopMarker.win.retryLoadReRegions(); // confirms run 17
          relSh16_224(); // run 16 fails 503 -> hops to run 17 (det224=3, held on sh17G224!)
          await new Promise(r => setTimeout(r, 25));
          const pendRun224 = emHopMarker.win.__RE_STATE.activeDrawerPendingRefresh && emHopMarker.win.__RE_STATE.activeDrawerPendingRefresh.runId;
          const exp224 = emHopMarker.doc.getElementById("re-drawer-minimap").querySelector(".re-mm-expand-btn");
          if (exp224) exp224.dispatch("click");
          const tab224 = emHopMarker.doc.querySelector('#re-drawer-dong-tabs .re-dong-tab[data-dong="성수동"]') || emHopMarker.doc.querySelector("#re-drawer-dong-tabs .re-dong-tab");
          if (tab224) tab224.dispatch("click");
          const card224 = emHopMarker.doc.querySelector("#re-drawer-complex-cards [data-complex-name]");
          if (card224) card224.dispatch("click");
          await new Promise(r => setTimeout(r, 15));
          relSh17_224();
          await new Promise(r => setTimeout(r, 35));
          if (pendRun224 !== r17N224 || det224 !== 3 || emHopMarker.doc.getElementById("re-drawer-retry")) {
            r5P101AMalformedSafe = false;
          }
        }

        // R23 (R22-P2-05): 삭제 불가(non-configurable) 예외 게터 캐시 항목이 있어도 이중 장애 지오 해제 시 예외 없이 열린 드로어 22→0 무효화+재시도 노출!
        {
          const histGg225 = JSON.parse(JSON.stringify(gyeonggiDongs));
          const b0r225 = histGg225.by_gu["4113500000"][0].polys[0];
          b0r225[1] = [Number((b0r225[1][0] + 0.0002).toFixed(5)), b0r225[1][1]];
          const fnv225 = (s) => { let h = 0x811c9dc5; for (const b of Buffer.from(String(s), "utf8")) { h ^= b; h = Math.imul(h, 0x01000193) >>> 0; } return (h >>> 0).toString(16).padStart(8, "0"); };
          const q5225 = (v) => Math.floor(v * 100000 + 0.5);
          const bdG225 = histGg225.by_gu["4113500000"].map(dp => `${String(dp.code || "").trim()}:${dp.name.trim()}:${dp.polys.length}:${dp.polys.map(r => `${r.length}:${fnv225(r.map(p => `${q5225(p[0])},${q5225(p[1])}`).join(";"))}`).join(",")}`).sort();
          const histCap225 = JSON.parse(JSON.stringify(geoMain));
          histCap225.meta.dong_manifest["4113500000"].geom_hash = fnv225(bdG225.join("|"));
          histCap225.meta.dong_manifest["1144000000"].geom_hash = "deadbeef";
          let relCap225, g225 = 0, th225 = 0;
          const capG225 = new Promise(r => { relCap225 = r; });
          const emNonConf = runEnv({
            onWinAddListener: (t) => {
              if (t === "krx:themechange") {
                th225++;
                if (th225 === 2 || th225 === 3) throw new Error("Simulated double fault");
              }
            },
            fetch: async (u) => {
              if (u.includes("capital_re.json")) {
                g225++;
                if (g225 === 1) return { ok: true, status: 200, json: async () => histCap225 };
                await capG225;
                return { ok: true, status: 200, json: async () => JSON.parse(JSON.stringify(geoMain)) };
              }
              if (u.includes("gyeonggi_dongs.json")) return { ok: true, status: 200, json: async () => histGg225 };
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 25));
          await emNonConf.win.openReRegionDrawer("4113500000", null, null, null);
          Object.defineProperty(emNonConf.win.__RE_STATE.gyeonggiDongs, "4111700000", {
            configurable: false,
            enumerable: true,
            get() { throw new Error("Non-configurable throwing cache entry"); },
          });
          emNonConf.win.closeReRegionDrawer();
          await emNonConf.win.openReRegionDrawer("1144000000", null, null, null);
          const mR225 = emNonConf.doc.getElementById("re-dongs-retry-btn");
          if (mR225) mR225.dispatch("click");
          await new Promise(r => setTimeout(r, 15));
          emNonConf.win.closeReRegionDrawer();
          await emNonConf.win.openReRegionDrawer("4113500000", null, null, null);
          relCap225();
          await new Promise(r => setTimeout(r, 35));
          const pCnt225 = emNonConf.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
          if (emNonConf.win.__RE_STATE.geo !== null || pCnt225 !== 0 || !emNonConf.doc.getElementById("re-dongs-retry-btn")) {
            r5P101AMalformedSafe = false;
          }
        }

        // R24 (R23-P2-01): 보류된 보존 새로고침(영통 run 16→17) 도중 3회차 polys 예외로 캐시 축출 시 구 배열 재바인딩 차단(503이면 0+재시도 유지, 200이면 실제 재조회 후 신규 배열 바인딩)!
        for (const replGgMode of ["gg503", "gg200"]) {
          const ytBkt24 = allDetails["4111700000"].detail_bucket;
          const idx16_24 = JSON.parse(JSON.stringify(regionsIdx));
          idx16_24.run_id = Math.max(1, Number(regionsIdx.run_id) - 1);
          idx16_24.release_tag = "re_run_prev_16";
          const initGeo24 = JSON.parse(JSON.stringify(geoMain));
          initGeo24.meta.dong_manifest["1144000000"].geom_hash = "deadbeef";
          let relCap24, relDet17_24, i24 = 0, g24 = 0, gg24 = 0;
          const capG24 = new Promise(r => { relCap24 = r; });
          const detG24 = new Promise(r => { relDet17_24 = r; });
          const emEvRebind = runEnv({
            fetch: async (u) => {
              if (u.includes("/api/re/regions.json")) { i24++; return { ok: true, status: 200, json: async () => (i24 === 1 ? idx16_24 : regionsIdx) }; }
              if (u.includes("capital_re.json")) {
                g24++;
                if (g24 === 1) return { ok: true, status: 200, json: async () => initGeo24 };
                await capG24;
                return { ok: true, status: 200, json: async () => JSON.parse(JSON.stringify(geoMain)) };
              }
              if (u.includes("/api/re/details/")) {
                const bktM = u.match(/details\/([0-9a-f]{2})\.json/);
                const bk = bktM ? bktM[1] : ytBkt24;
                if (u.includes(encodeURIComponent(regionsIdx.release_tag))) {
                  if (bk === ytBkt24) await detG24;
                  return { ok: true, status: 200, json: async () => detailsByBkt[bk] };
                }
                const sh16 = JSON.parse(JSON.stringify(detailsByBkt[bk]));
                Object.values(sh16).forEach(d => { d.run_id = idx16_24.run_id; d.release_tag = idx16_24.release_tag; });
                return { ok: true, status: 200, json: async () => sh16 };
              }
              if (u.includes("gyeonggi_dongs.json")) {
                gg24++;
                if (gg24 === 1) return { ok: true, status: 200, json: async () => gyeonggiDongs };
                if (replGgMode === "gg503") return { ok: false, status: 503 };
                return { ok: true, status: 200, json: async () => gyeonggiDongs };
              }
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 25));
          await emEvRebind.win.openReRegionDrawer("4111700000", null, null, null);
          emEvRebind.win.closeReRegionDrawer();
          await emEvRebind.win.openReRegionDrawer("1144000000", null, null, null);
          const mR24 = emEvRebind.doc.getElementById("re-dongs-retry-btn");
          if (mR24) mR24.dispatch("click");
          await new Promise(r => setTimeout(r, 15));
          emEvRebind.win.closeReRegionDrawer();
          await emEvRebind.win.openReRegionDrawer("4111700000", null, null, null);
          const evictedArr24 = emEvRebind.win.__RE_STATE.gyeonggiDongs["4111700000"];
          const ytItem24 = evictedArr24[1];
          const ytOrig24 = ytItem24.polys;
          let ytR24 = 0;
          Object.defineProperty(ytItem24, "polys", {
            configurable: true,
            enumerable: true,
            get() { ytR24++; if (ytR24 === 3) throw new Error("Read 3 fault only"); return ytOrig24; },
          });
          const ytTb24 = emEvRebind.doc.querySelector("#re-drawer-dong-tabs .re-dong-tab");
          if (ytTb24) ytTb24.dispatch("click"); // read 1
          const pUp24 = emEvRebind.win.retryLoadReRegions(); // confirms run 17, holds detail (runInitialDongs read 2!)
          await new Promise(r => setTimeout(r, 20));
          relCap24(); // evictInvalidDongCaches read 3 throws -> evicts Yeongtong -> 12 -> 0!
          await new Promise(r => setTimeout(r, 25));
          const midCnt24 = emEvRebind.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
          relDet17_24();
          await pUp24;
          await new Promise(r => setTimeout(r, 35));
          const finCnt24 = emEvRebind.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
          const liveBound24 = emEvRebind.win.__RE_STATE.getActiveDrawerDongs && emEvRebind.win.__RE_STATE.getActiveDrawerDongs("4111700000");
          if (replGgMode === "gg503") {
            if (midCnt24 !== 0 || finCnt24 !== 0 || liveBound24 !== null || !emEvRebind.doc.getElementById("re-dongs-retry-btn")) {
              r5P101AMalformedSafe = false;
            }
          } else {
            if (midCnt24 !== 0 || gg24 < 2 || finCnt24 !== 12 || !liveBound24 || liveBound24 === evictedArr24 || emEvRebind.win.__RE_STATE.gyeonggiDongs["4111700000"] !== liveBound24) {
              r5P101AMalformedSafe = false;
            }
          }
        }

        // R24 (R23-P2-02): 이웃 키(4111700000)가 비설정 예외 게터이고 대상 키(4113500000)가 비설정 null이어도 드로어 오픈·재시도·병합 모두 정상 동작(6핀 보존 + 22/22 복구)!
        {
          let gg232 = 0;
          const emNbrThrow = runEnv({
            fetch: async (u) => {
              if (u.includes("gyeonggi_dongs.json")) {
                gg232++;
                if (gg232 === 1) return { ok: true, status: 200, json: async () => gyeonggiDongs };
                if (gg232 === 2) return { ok: false, status: 503 };
                return { ok: true, status: 200, json: async () => gyeonggiDongs };
              }
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 25));
          await emNbrThrow.win.openReRegionDrawer("4111700000", null, null, null);
          emNbrThrow.win.closeReRegionDrawer();
          Object.defineProperty(emNbrThrow.win.__RE_STATE.gyeonggiDongs, "4111700000", {
            configurable: false,
            enumerable: true,
            get() { throw new Error("Throwing non-configurable neighbor"); },
          });
          Object.defineProperty(emNbrThrow.win.__RE_STATE.gyeonggiDongs, "4113500000", {
            configurable: false,
            enumerable: true,
            writable: false,
            value: null,
          });
          await emNbrThrow.win.openReRegionDrawer("4113500000", null, null, null); // gg232=2 (503) -> 6 pins + retry!
          const pinsOn503 = emNbrThrow.doc.getElementById("re-drawer-minimap").querySelectorAll("[data-pin-complex]").length;
          const rBtn232 = emNbrThrow.doc.getElementById("re-dongs-retry-btn");
          if (rBtn232) rBtn232.dispatch("click"); // gg232=3 (200) -> 22/22!
          await new Promise(r => setTimeout(r, 35));
          const finPolys232 = emNbrThrow.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
          if (emNbrThrow.doc.getElementById("re-drawer-retry") || pinsOn503 !== 6 || !rBtn232 || gg232 < 3 || finPolys232 !== 22) {
            r5P101AMalformedSafe = false;
          }
        }

        // R24+R25 (R23-P2-03): 요청된 캐시 키 자체(경기 4113500000·서울 1120000000, configurable true/false)에 1~5회차 예외 게터를 설치하고 실제로 예외가 발생(threw233===true)한 뒤에도 미처리 거부·로딩 고착 0건 및 정상 복구!
        for (const [kb233, isGg233, expPolys233] of [["4113500000", true, 22], ["1120000000", false, 17]]) {
          for (const failOnRead of [1, 2, 3, 4, 5]) {
            for (const cfg233 of [true, false]) {
              const emKeyThrow = runEnv({});
              await new Promise(r => setTimeout(r, 25));
              await emKeyThrow.win.openReRegionDrawer(kb233, null, null, null);
              const mapObj233 = isGg233 ? emKeyThrow.win.__RE_STATE.gyeonggiDongs : emKeyThrow.win.__RE_STATE.seoulDongs;
              const origArr233 = mapObj233[kb233];
              emKeyThrow.win.closeReRegionDrawer();
              let kReads233 = 0;
              let threw233 = false;
              Object.defineProperty(mapObj233, kb233, {
                configurable: cfg233,
                enumerable: true,
                get() {
                  kReads233++;
                  if (kReads233 >= failOnRead) {
                    threw233 = true;
                    throw new Error(`Key getter throw at read ${kReads233}`);
                  }
                  return origArr233;
                },
              });
              let uncaught233 = false;
              try {
                for (let attempt = 0; attempt < 2 && !threw233; attempt++) {
                  if (attempt > 0) emKeyThrow.win.closeReRegionDrawer();
                  await emKeyThrow.win.openReRegionDrawer(kb233, null, null, null);
                }
              } catch (_) {
                uncaught233 = true;
              }
              const bodyTxt233 = (emKeyThrow.doc.getElementById("re-drawer-body").innerHTML || "");
              const stuckLoading = bodyTxt233.includes("불러오는 중");
              const rBtn233 = emKeyThrow.doc.getElementById("re-dongs-retry-btn");
              if (rBtn233) {
                rBtn233.dispatch("click");
                await new Promise(r => setTimeout(r, 35));
              }
              const polys233 = emKeyThrow.doc.getElementById("re-drawer-minimap")
                ? emKeyThrow.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length
                : 0;
              if (!threw233 || uncaught233 || stuckLoading || emKeyThrow.doc.getElementById("re-drawer-retry") || polys233 !== expPolys233) {
                r5P101AMalformedSafe = false;
              }
            }
          }
        }

        // R25 (R24-P2-01): 보류된 보존 새로고침 중 2회차 키 게터 예외로 축출·교체(503/200) 완료 직후 detail 대기 상태에서 탭·확대·단지카드 어느 조작도 축출된 구 배열을 재렌더하지 않음!
        for (const [kb251, isGg251, expPolys251] of [["4113500000", true, 22], ["4111700000", true, 12], ["1120000000", false, 17]]) {
          for (const replMode251 of ["r503", "r200"]) {
            const bkt251 = allDetails[kb251].detail_bucket;
            const idxPrev251 = JSON.parse(JSON.stringify(regionsIdx));
            idxPrev251.run_id = Math.max(1, Number(regionsIdx.run_id) - 1);
            idxPrev251.release_tag = "re_run_prev_251";
            let relDet251, idxCalls251 = 0, dongCalls251 = 0;
            const detGate251 = new Promise(r => { relDet251 = r; });
            const targetFile251 = isGg251 ? "gyeonggi_dongs.json" : "seoul_dongs.json";
            const targetData251 = isGg251 ? gyeonggiDongs : seoulDongs;
            const em251 = runEnv({
              fetch: async (u) => {
                if (u.includes("/api/re/regions.json")) { idxCalls251++; return { ok: true, status: 200, json: async () => (idxCalls251 === 1 ? idxPrev251 : regionsIdx) }; }
                if (u.includes("/api/re/details/")) {
                  const bm = u.match(/details\/([0-9a-f]{2})\.json/);
                  const bk = bm ? bm[1] : bkt251;
                  if (u.includes(encodeURIComponent(regionsIdx.release_tag))) {
                    if (bk === bkt251) await detGate251;
                    return { ok: true, status: 200, json: async () => detailsByBkt[bk] };
                  }
                  const shP = JSON.parse(JSON.stringify(detailsByBkt[bk]));
                  Object.values(shP).forEach(d => { d.run_id = idxPrev251.run_id; d.release_tag = idxPrev251.release_tag; });
                  return { ok: true, status: 200, json: async () => shP };
                }
                if (u.includes(targetFile251)) {
                  dongCalls251++;
                  if (dongCalls251 === 1) return { ok: true, status: 200, json: async () => targetData251 };
                  if (replMode251 === "r503") return { ok: false, status: 503 };
                  return { ok: true, status: 200, json: async () => targetData251 };
                }
                return undefined;
              },
            });
            await new Promise(r => setTimeout(r, 25));
            await em251.win.openReRegionDrawer(kb251, null, null, null);
            const map251 = isGg251 ? em251.win.__RE_STATE.gyeonggiDongs : em251.win.__RE_STATE.seoulDongs;
            const oldArr251 = map251[kb251];
            let reads251 = 0;
            Object.defineProperty(map251, kb251, {
              configurable: true,
              enumerable: true,
              get() {
                reads251++;
                if (reads251 >= 2) throw new Error("R24-P2-01 throw from read 2");
                return oldArr251;
              },
            });
            const pUp251 = em251.win.retryLoadReRegions();
            await new Promise(r => setTimeout(r, 35));
            const mmCntAfterEvict = em251.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
            const boundAfterEvict = em251.win.__RE_STATE.getActiveDrawerDongs(kb251);
            const retryAfterEvict = Boolean(em251.doc.getElementById("re-dongs-retry-btn"));
            // 1) Expand while detail pending
            const expBtn251 = em251.doc.querySelector("#re-drawer-minimap .re-mm-expand-btn");
            if (expBtn251) expBtn251.dispatch("click");
            const cntAfterExp = em251.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
            const boundAfterExp = em251.win.__RE_STATE.getActiveDrawerDongs(kb251);
            // 2) Complex card click while detail pending
            const card251 = em251.doc.querySelector("#re-drawer-complex-cards .re-complex-card");
            if (card251) card251.dispatch("click", { target: card251 });
            const cntAfterCard = em251.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
            const boundAfterCard = em251.win.__RE_STATE.getActiveDrawerDongs(kb251);
            // 3) Dong tab click while detail pending
            const tab251 = em251.doc.querySelector("#re-drawer-dong-tabs .re-dong-tab");
            if (tab251) tab251.dispatch("click");
            const cntAfterTab = em251.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
            const boundAfterTab = em251.win.__RE_STATE.getActiveDrawerDongs(kb251);
            const liveCacheMid251 = isGg251 ? em251.win.__RE_STATE.gyeonggiDongs : em251.win.__RE_STATE.seoulDongs;
            relDet251();
            await pUp251;
            await new Promise(r => setTimeout(r, 35));
            const finCnt251 = em251.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
            const finBound251 = em251.win.__RE_STATE.getActiveDrawerDongs(kb251);
            const liveCacheFin251 = isGg251 ? em251.win.__RE_STATE.gyeonggiDongs : em251.win.__RE_STATE.seoulDongs;
            if (dongCalls251 < 2 || mmCntAfterEvict !== 0 || boundAfterEvict !== null || !retryAfterEvict || cntAfterExp !== 0 || boundAfterExp !== null || cntAfterCard !== 0 || boundAfterCard !== null) {
              r5P101AMalformedSafe = false;
            }
            if (replMode251 === "r503") {
              if (cntAfterTab !== 0 || boundAfterTab !== null || finCnt251 !== 0 || finBound251 !== null || !em251.doc.getElementById("re-dongs-retry-btn")) {
                r5P101AMalformedSafe = false;
              }
            } else {
              if (boundAfterTab === oldArr251 || boundAfterTab !== liveCacheMid251[kb251] || cntAfterTab !== expPolys251 || finCnt251 !== expPolys251 || finBound251 === oldArr251 || finBound251 !== liveCacheFin251[kb251]) {
                r5P101AMalformedSafe = false;
              }
            }
          }
        }

        // R25 (R24-P2-02): 무효화 1회차에만 예외를 던지고 이후 원 배열을 반환하는 게터가 보존 새로고침 시 즉시 제거되어 탭 클릭·최종 커밋에서 구 배열 재사용 불가(반드시 재조회)!
        for (const [kb252, isGg252, expPolys252] of [["4113500000", true, 22], ["4111700000", true, 12], ["1120000000", false, 17]]) {
          for (const replMode252 of ["r503", "r200"]) {
            for (const cfg252 of [true, false]) {
              const bkt252 = allDetails[kb252].detail_bucket;
              const idxPrev252 = JSON.parse(JSON.stringify(regionsIdx));
              idxPrev252.run_id = Math.max(1, Number(regionsIdx.run_id) - 1);
              idxPrev252.release_tag = "re_run_prev_252";
              let relDet252, idxCalls252 = 0, dongCalls252 = 0;
              const detGate252 = new Promise(r => { relDet252 = r; });
              const targetFile252 = isGg252 ? "gyeonggi_dongs.json" : "seoul_dongs.json";
              const targetData252 = isGg252 ? gyeonggiDongs : seoulDongs;
              const em252 = runEnv({
                fetch: async (u) => {
                  if (u.includes("/api/re/regions.json")) { idxCalls252++; return { ok: true, status: 200, json: async () => (idxCalls252 === 1 ? idxPrev252 : regionsIdx) }; }
                  if (u.includes("/api/re/details/")) {
                    const bm = u.match(/details\/([0-9a-f]{2})\.json/);
                    const bk = bm ? bm[1] : bkt252;
                    if (u.includes(encodeURIComponent(regionsIdx.release_tag))) {
                      if (bk === bkt252) await detGate252;
                      return { ok: true, status: 200, json: async () => detailsByBkt[bk] };
                    }
                    const shP = JSON.parse(JSON.stringify(detailsByBkt[bk]));
                    Object.values(shP).forEach(d => { d.run_id = idxPrev252.run_id; d.release_tag = idxPrev252.release_tag; });
                    return { ok: true, status: 200, json: async () => shP };
                  }
                  if (u.includes(targetFile252)) {
                    dongCalls252++;
                    if (dongCalls252 === 1) return { ok: true, status: 200, json: async () => targetData252 };
                    if (replMode252 === "r503") return { ok: false, status: 503 };
                    return { ok: true, status: 200, json: async () => targetData252 };
                  }
                  return undefined;
                },
              });
              await new Promise(r => setTimeout(r, 25));
              await em252.win.openReRegionDrawer(kb252, null, null, null);
              const map252 = isGg252 ? em252.win.__RE_STATE.gyeonggiDongs : em252.win.__RE_STATE.seoulDongs;
              const origArr252 = map252[kb252];
              let r252 = 0;
              Object.defineProperty(map252, kb252, {
                configurable: cfg252,
                enumerable: true,
                get() {
                  if (++r252 === 1) throw new Error("One-time invalidation getter fault");
                  return origArr252;
                },
              });
              const pUp252 = em252.win.retryLoadReRegions();
              await new Promise(r => setTimeout(r, 35));
              const tab252 = em252.doc.querySelector("#re-drawer-dong-tabs .re-dong-tab");
              if (tab252) tab252.dispatch("click");
              const midCnt252 = em252.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
              const midBound252 = em252.win.__RE_STATE.getActiveDrawerDongs(kb252);
              relDet252();
              await pUp252;
              await new Promise(r => setTimeout(r, 35));
              const finCnt252 = em252.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
              const finBound252 = em252.win.__RE_STATE.getActiveDrawerDongs(kb252);
              const liveCacheFin252 = isGg252 ? em252.win.__RE_STATE.gyeonggiDongs : em252.win.__RE_STATE.seoulDongs;
              if (r252 < 1 || dongCalls252 < 2 || midBound252 === origArr252 || finBound252 === origArr252) {
                r5P101AMalformedSafe = false;
              }
              if (replMode252 === "r503") {
                if (midCnt252 !== 0 || midBound252 !== null || finCnt252 !== 0 || finBound252 !== null || !em252.doc.getElementById("re-dongs-retry-btn") || Object.prototype.hasOwnProperty.call(liveCacheFin252 || {}, kb252)) {
                  r5P101AMalformedSafe = false;
                }
              } else {
                if (finCnt252 !== expPolys252 || !finBound252 || finBound252 !== liveCacheFin252[kb252]) {
                  r5P101AMalformedSafe = false;
                }
              }
            }
          }
        }

        // R25 (R24-P2-03): 커밋 시점 게터 자체(직접 키 3회차 자기삭제 + 중첩 polys 3회차 자기삭제 + 1회차 자기삭제)가 캐시 소유권을 제거한 뒤 원 배열을 반환해도 미소유 배열 커밋 완전 차단!
        for (const [kb253, isGg253, expPolys253] of [["4113500000", true, 22], ["1120000000", false, 17]]) {
          for (const mode253 of ["directRead3", "nestedPolysRead3", "directRead1"]) {
            let dongCalls253 = 0;
            const targetFile253 = isGg253 ? "gyeonggi_dongs.json" : "seoul_dongs.json";
            const targetData253 = isGg253 ? gyeonggiDongs : seoulDongs;
            const em253 = runEnv({
              fetch: async (u) => {
                if (u.includes(targetFile253)) {
                  dongCalls253++;
                  return { ok: true, status: 200, json: async () => targetData253 };
                }
                return undefined;
              },
            });
            await new Promise(r => setTimeout(r, 25));
            await em253.win.openReRegionDrawer(kb253, null, null, null);
            const map253 = isGg253 ? em253.win.__RE_STATE.gyeonggiDongs : em253.win.__RE_STATE.seoulDongs;
            const saved253 = map253[kb253];
            em253.win.closeReRegionDrawer();
            let deleted253 = false;
            if (mode253 === "directRead3" || mode253 === "directRead1") {
              let r253 = 0;
              const delAt = mode253 === "directRead1" ? 1 : 3;
              Object.defineProperty(map253, kb253, {
                configurable: true,
                enumerable: true,
                get() {
                  if (++r253 === delAt) {
                    delete map253[kb253];
                    deleted253 = true;
                  }
                  return saved253;
                },
              });
            } else {
              const item253 = saved253[0];
              const origPolys253 = item253.polys;
              let pr253 = 0;
              Object.defineProperty(item253, "polys", {
                configurable: true,
                enumerable: true,
                get() {
                  if (++pr253 === 3) {
                    delete map253[kb253];
                    deleted253 = true;
                  }
                  return origPolys253;
                },
              });
            }
            await em253.win.openReRegionDrawer(kb253, null, null, null);
            const liveCache253 = isGg253 ? em253.win.__RE_STATE.gyeonggiDongs : em253.win.__RE_STATE.seoulDongs;
            const bound253 = em253.win.__RE_STATE.getActiveDrawerDongs(kb253);
            const cnt253 = em253.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
            if (mode253 === "directRead1") {
              if (!deleted253 || dongCalls253 < 2 || cnt253 !== expPolys253 || !bound253 || bound253 === saved253 || bound253 !== liveCache253[kb253]) {
                r5P101AMalformedSafe = false;
              }
            } else {
              const hasOwn253 = Object.prototype.hasOwnProperty.call(liveCache253 || {}, kb253);
              const retryBtn253 = em253.doc.getElementById("re-dongs-retry-btn");
              const tab253 = em253.doc.querySelector("#re-drawer-dong-tabs .re-dong-tab");
              if (tab253) tab253.dispatch("click");
              const cntAfterTab253 = em253.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
              const boundAfterTab253 = em253.win.__RE_STATE.getActiveDrawerDongs(kb253);
              if (!deleted253 || hasOwn253 || bound253 !== null || cnt253 !== 0 || !retryBtn253 || cntAfterTab253 !== 0 || boundAfterTab253 !== null) {
                r5P101AMalformedSafe = false;
              }
              if (retryBtn253) {
                retryBtn253.dispatch("click");
                await new Promise(r => setTimeout(r, 35));
              }
              const recCnt253 = em253.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
              const recBound253 = em253.win.__RE_STATE.getActiveDrawerDongs(kb253);
              const recCache253 = isGg253 ? em253.win.__RE_STATE.gyeonggiDongs : em253.win.__RE_STATE.seoulDongs;
              if (dongCalls253 < 2 || recCnt253 !== expPolys253 || !recBound253 || recBound253 === saved253 || recBound253 !== recCache253[kb253]) {
                r5P101AMalformedSafe = false;
              }
            }
          }
        }

        // R26 (R25-P2-01): renderDongMinimap 원시 지오메트리 캡처 도중(4회차 재오픈 + 열린 드로어 expand/card/tab 1회차) 게터가 캐시 키를 삭제해도 미소유 배열 커밋·렌더 완전 차단!
        for (const [kb261, isGg261, expPolys261] of [["4113500000", true, 22], ["4111700000", true, 12], ["1120000000", false, 17]]) {
          const targetFile261 = isGg261 ? "gyeonggi_dongs.json" : "seoul_dongs.json";
          const targetData261 = isGg261 ? gyeonggiDongs : seoulDongs;
          let dongCalls261 = 0;
          const em261 = runEnv({
            fetch: async (u) => {
              if (u.includes(targetFile261)) {
                dongCalls261++;
                return { ok: true, status: 200, json: async () => targetData261 };
              }
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 25));
          await em261.win.openReRegionDrawer(kb261, null, null, null);
          const map261 = isGg261 ? em261.win.__RE_STATE.gyeonggiDongs : em261.win.__RE_STATE.seoulDongs;
          const saved261 = map261[kb261];
          em261.win.closeReRegionDrawer();
          const origP261 = saved261[0].polys;
          let r261 = 0, deleted261 = false;
          Object.defineProperty(saved261[0], "polys", {
            configurable: true,
            enumerable: true,
            get() {
              if (++r261 === 4) {
                delete map261[kb261];
                deleted261 = true;
              }
              return origP261;
            },
          });
          await em261.win.openReRegionDrawer(kb261, null, null, null);
          const liveCache261 = isGg261 ? em261.win.__RE_STATE.gyeonggiDongs : em261.win.__RE_STATE.seoulDongs;
          const cnt261 = em261.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
          const bound261 = em261.win.__RE_STATE.getActiveDrawerDongs(kb261);
          const retryBtn261 = em261.doc.getElementById("re-dongs-retry-btn");
          if (!deleted261 || Object.prototype.hasOwnProperty.call(liveCache261 || {}, kb261) || cnt261 !== 0 || bound261 !== null || !retryBtn261) {
            r5P101AMalformedSafe = false;
          }
          if (retryBtn261) {
            retryBtn261.dispatch("click");
            await new Promise(r => setTimeout(r, 35));
          }
          const recCnt261 = em261.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
          const recBound261 = em261.win.__RE_STATE.getActiveDrawerDongs(kb261);
          const recCache261 = isGg261 ? em261.win.__RE_STATE.gyeonggiDongs : em261.win.__RE_STATE.seoulDongs;
          if (dongCalls261 < 2 || recCnt261 !== expPolys261 || !recBound261 || recBound261 === saved261 || recBound261 !== recCache261[kb261]) {
            r5P101AMalformedSafe = false;
          }
        }
        // R26 (R25-P2-01 interactive): 이미 열린 드로어의 expand/card/tab 조작 중 renderDongMinimap 첫 중첩 polys 읽기에서 키 삭제 시 즉시 0+retry!
        for (const act261 of ["expand", "card", "tab"]) {
          const em261i = runEnv({});
          await new Promise(r => setTimeout(r, 25));
          await em261i.win.openReRegionDrawer("4113500000", null, null, null);
          const map261i = em261i.win.__RE_STATE.gyeonggiDongs;
          const saved261i = map261i["4113500000"];
          const origP261i = saved261i[0].polys;
          let del261i = false;
          Object.defineProperty(saved261i[0], "polys", {
            configurable: true,
            enumerable: true,
            get() {
              if (!del261i) {
                delete map261i["4113500000"];
                del261i = true;
              }
              return origP261i;
            },
          });
          if (act261 === "expand") {
            const eb = em261i.doc.querySelector("#re-drawer-minimap .re-mm-expand-btn");
            if (eb) eb.dispatch("click");
          } else if (act261 === "card") {
            const cb = em261i.doc.querySelector("#re-drawer-complex-cards .re-complex-card");
            if (cb) cb.dispatch("click", { target: cb });
          } else {
            const tb = em261i.doc.querySelector("#re-drawer-dong-tabs .re-dong-tab");
            if (tb) tb.dispatch("click");
          }
          const cnt261i = em261i.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
          const bound261i = em261i.win.__RE_STATE.getActiveDrawerDongs("4113500000");
          if (!del261i || cnt261i !== 0 || bound261i !== null || !em261i.doc.getElementById("re-dongs-retry-btn")) {
            r5P101AMalformedSafe = false;
          }
        }

        // R26 (R25-P2-02): length 접근 시 예외를 던지는 Proxy를 1회차에 반환하는 키 게터도 무효화를 중단시키지 않고 결함 키 제거 + 재조회 강제!
        for (const [kb262, isGg262, expPolys262] of [["4113500000", true, 22], ["4111700000", true, 12], ["1120000000", false, 17]]) {
          for (const cfg262 of [true, false]) {
            const bkt262 = allDetails[kb262].detail_bucket;
            const idxPrev262 = JSON.parse(JSON.stringify(regionsIdx));
            idxPrev262.run_id = Math.max(1, Number(regionsIdx.run_id) - 1);
            idxPrev262.release_tag = "re_run_prev_262";
            let relDet262, idxCalls262 = 0, dongCalls262 = 0;
            const detGate262 = new Promise(r => { relDet262 = r; });
            const targetFile262 = isGg262 ? "gyeonggi_dongs.json" : "seoul_dongs.json";
            const targetData262 = isGg262 ? gyeonggiDongs : seoulDongs;
            const em262 = runEnv({
              fetch: async (u) => {
                if (u.includes("/api/re/regions.json")) { idxCalls262++; return { ok: true, status: 200, json: async () => (idxCalls262 === 1 ? idxPrev262 : regionsIdx) }; }
                if (u.includes("/api/re/details/")) {
                  const bm = u.match(/details\/([0-9a-f]{2})\.json/);
                  const bk = bm ? bm[1] : bkt262;
                  if (u.includes(encodeURIComponent(regionsIdx.release_tag))) {
                    if (bk === bkt262) await detGate262;
                    return { ok: true, status: 200, json: async () => detailsByBkt[bk] };
                  }
                  const shP = JSON.parse(JSON.stringify(detailsByBkt[bk]));
                  Object.values(shP).forEach(d => { d.run_id = idxPrev262.run_id; d.release_tag = idxPrev262.release_tag; });
                  return { ok: true, status: 200, json: async () => shP };
                }
                if (u.includes(targetFile262)) {
                  dongCalls262++;
                  if (dongCalls262 === 1) return { ok: true, status: 200, json: async () => targetData262 };
                  return { ok: false, status: 503 };
                }
                return undefined;
              },
            });
            await new Promise(r => setTimeout(r, 25));
            await em262.win.openReRegionDrawer(kb262, null, null, null);
            const map262 = isGg262 ? em262.win.__RE_STATE.gyeonggiDongs : em262.win.__RE_STATE.seoulDongs;
            const saved262 = map262[kb262];
            const brokenProxy262 = new Proxy([], {
              get(target, key, receiver) {
                if (key === "length") throw new Error("Proxy length fault");
                return Reflect.get(target, key, receiver);
              },
            });
            let r262 = 0;
            Object.defineProperty(map262, kb262, {
              configurable: cfg262,
              enumerable: true,
              get() { return ++r262 === 1 ? brokenProxy262 : saved262; },
            });
            const pUp262 = em262.win.retryLoadReRegions();
            await new Promise(r => setTimeout(r, 35));
            const midCnt262 = em262.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
            const midBound262 = em262.win.__RE_STATE.getActiveDrawerDongs(kb262);
            const tab262 = em262.doc.querySelector("#re-drawer-dong-tabs .re-dong-tab");
            if (tab262) tab262.dispatch("click");
            const tabCnt262 = em262.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
            relDet262();
            await pUp262;
            await new Promise(r => setTimeout(r, 35));
            const finCnt262 = em262.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
            const finBound262 = em262.win.__RE_STATE.getActiveDrawerDongs(kb262);
            const liveCache262 = isGg262 ? em262.win.__RE_STATE.gyeonggiDongs : em262.win.__RE_STATE.seoulDongs;
            if (dongCalls262 < 2 || midCnt262 !== 0 || midBound262 !== null || tabCnt262 !== 0 || finCnt262 !== 0 || finBound262 !== null || !em262.doc.getElementById("re-dongs-retry-btn") || Object.prototype.hasOwnProperty.call(liveCache262 || {}, kb262)) {
              r5P101AMalformedSafe = false;
            }
          }
        }

        // R26 (R25-P2-03): 바인딩 이후 임의의 대체 getter(null 반환 또는 별도 배열 반환)로 교체되면 expand/card/tab 모두 구 배열 재렌더 0건 + 구 배열 지오메트리 읽기 0건!
        for (const [kb263, isGg263, expPolys263] of [["4113500000", true, 22], ["4111700000", true, 12], ["1120000000", false, 17]]) {
          const bkt263 = allDetails[kb263].detail_bucket;
          const idxPrev263 = JSON.parse(JSON.stringify(regionsIdx));
          idxPrev263.run_id = Math.max(1, Number(regionsIdx.run_id) - 1);
          idxPrev263.release_tag = "re_run_prev_263";
          let relDet263, idxCalls263 = 0;
          const detGate263 = new Promise(r => { relDet263 = r; });
          const em263 = runEnv({
            fetch: async (u) => {
              if (u.includes("/api/re/regions.json")) { idxCalls263++; return { ok: true, status: 200, json: async () => (idxCalls263 === 1 ? idxPrev263 : regionsIdx) }; }
              if (u.includes("/api/re/details/")) {
                const bm = u.match(/details\/([0-9a-f]{2})\.json/);
                const bk = bm ? bm[1] : bkt263;
                if (u.includes(encodeURIComponent(regionsIdx.release_tag))) {
                  if (bk === bkt263) await detGate263;
                  return { ok: true, status: 200, json: async () => detailsByBkt[bk] };
                }
                const shP = JSON.parse(JSON.stringify(detailsByBkt[bk]));
                Object.values(shP).forEach(d => { d.run_id = idxPrev263.run_id; d.release_tag = idxPrev263.release_tag; });
                return { ok: true, status: 200, json: async () => shP };
              }
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 25));
          await em263.win.openReRegionDrawer(kb263, null, null, null);
          const pUp263 = em263.win.retryLoadReRegions();
          await new Promise(r => setTimeout(r, 30));
          const map263 = isGg263 ? em263.win.__RE_STATE.gyeonggiDongs : em263.win.__RE_STATE.seoulDongs;
          const oldArr263 = map263[kb263];
          const oldP263 = oldArr263[0].polys;
          let oldGeomReads263 = 0;
          Object.defineProperty(oldArr263[0], "polys", {
            configurable: true,
            enumerable: true,
            get() { oldGeomReads263++; return oldP263; },
          });
          let replGetterCalls263 = 0;
          Object.defineProperty(map263, kb263, {
            configurable: true,
            enumerable: true,
            get() { replGetterCalls263++; return null; },
          });
          const exp263 = em263.doc.querySelector("#re-drawer-minimap .re-mm-expand-btn");
          if (exp263) exp263.dispatch("click");
          const cExp263 = em263.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
          const callsAfterExp263 = replGetterCalls263;
          const card263 = em263.doc.querySelector("#re-drawer-complex-cards .re-complex-card");
          if (card263) card263.dispatch("click", { target: card263 });
          const cCard263 = em263.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
          const callsAfterCard263 = replGetterCalls263;
          const tab263 = em263.doc.querySelector("#re-drawer-dong-tabs .re-dong-tab");
          if (tab263) tab263.dispatch("click");
          const cTab263 = em263.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
          const bound263 = em263.win.__RE_STATE.getActiveDrawerDongs(kb263);
          relDet263();
          await pUp263;
          await new Promise(r => setTimeout(r, 35));
          if (cExp263 !== 0 || cCard263 !== 0 || cTab263 !== 0 || callsAfterExp263 !== 0 || callsAfterCard263 !== 0 || oldGeomReads263 !== 0 || bound263 !== null) {
            r5P101AMalformedSafe = false;
          }
        }

        // R26 (R25-P2-04): 캐시 재구축(safeCloneDongCacheWithout·evictInvalidDongCaches) 도중 후속 키 게터가 선행 복사 키를 삭제하거나 라이브 캐시 전체를 교체해도 삭제 항목 부활 0건!
        for (const [isGg264, victimKb, dropKb, laterKb, replWhole] of [
          [true, "4113500000", "4111700000", "4115000000", false],
          [false, "1120000000", "1144000000", "1121500000", false],
          [true, "4113500000", "4111700000", "4115000000", true],
        ]) {
          const targetFile264 = isGg264 ? "gyeonggi_dongs.json" : "seoul_dongs.json";
          const targetData264 = isGg264 ? gyeonggiDongs : seoulDongs;
          let dongCalls264 = 0;
          const em264 = runEnv({
            fetch: async (u) => {
              if (u.includes(targetFile264)) {
                dongCalls264++;
                if (dongCalls264 === 1) return { ok: true, status: 200, json: async () => targetData264 };
                return { ok: false, status: 503 };
              }
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 25));
          await em264.win.openReRegionDrawer(victimKb, null, null, null);
          em264.win.closeReRegionDrawer();
          const map264 = isGg264 ? em264.win.__RE_STATE.gyeonggiDongs : em264.win.__RE_STATE.seoulDongs;
          Object.defineProperty(map264, dropKb, {
            configurable: false,
            enumerable: true,
            writable: false,
            value: null,
          });
          const nbr264 = map264[laterKb];
          Object.defineProperty(map264, laterKb, {
            configurable: true,
            enumerable: true,
            get() {
              delete map264[victimKb];
              if (replWhole) {
                if (isGg264) em264.win.__RE_STATE.gyeonggiDongs = {};
                else em264.win.__RE_STATE.seoulDongs = {};
              }
              return nbr264;
            },
          });
          await em264.win.openReRegionDrawer(dropKb, null, null, null); // forces safeDropDongCacheKey reconstruction + 503
          em264.win.closeReRegionDrawer();
          await em264.win.openReRegionDrawer(victimKb, null, null, null); // victim must NOT be resurrected -> 0 polys + retry + fresh fetch attempt!
          const cnt264 = em264.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
          const bound264 = em264.win.__RE_STATE.getActiveDrawerDongs(victimKb);
          const liveCache264 = isGg264 ? em264.win.__RE_STATE.gyeonggiDongs : em264.win.__RE_STATE.seoulDongs;
          if (dongCalls264 < 3 || cnt264 !== 0 || bound264 !== null || !em264.doc.getElementById("re-dongs-retry-btn") || Object.prototype.hasOwnProperty.call(liveCache264 || {}, victimKb)) {
            r5P101AMalformedSafe = false;
          }
        }
        // R26 (R25-P2-04 rebuildValidCache): 지오 재설치 중 evictInvalidDongCaches에서 후속 키 게터가 선행 검증 키 삭제 시 부활 0건!
        {
          const initGeo264r = JSON.parse(JSON.stringify(geoMain));
          initGeo264r.meta.dong_manifest["1144000000"].geom_hash = "deadbeef";
          let gCalls264r = 0;
          const em264r = runEnv({
            fetch: async (u) => {
              if (u.includes("capital_re.json")) {
                gCalls264r++;
                return { ok: true, status: 200, json: async () => (gCalls264r === 1 ? initGeo264r : JSON.parse(JSON.stringify(geoMain))) };
              }
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 25));
          await em264r.win.openReRegionDrawer("4113500000", null, null, null);
          em264r.win.closeReRegionDrawer();
          const map264r = em264r.win.__RE_STATE.gyeonggiDongs;
          const nbr264r = map264r["4115000000"];
          Object.defineProperty(map264r, "4115000000", {
            configurable: true,
            enumerable: true,
            get() {
              delete map264r["4113500000"];
              return nbr264r;
            },
          });
          await em264r.win.openReRegionDrawer("1144000000", null, null, null);
          const mBtn264r = em264r.doc.getElementById("re-dongs-retry-btn");
          if (mBtn264r) mBtn264r.dispatch("click"); // reloads capital_re.json -> runs evictInvalidDongCaches!
          await new Promise(r => setTimeout(r, 45));
          if (Object.prototype.hasOwnProperty.call(em264r.win.__RE_STATE.gyeonggiDongs || {}, "4113500000")) {
            r5P101AMalformedSafe = false;
          }
        }
        // R26B (detail.* getter mid-commit mutation): 검증(resolveOwnedDongBinding) 직후~바인딩(setActiveDrawerDongs) 직전 detail 게터가 map[kb]를 null 게터로 교체하거나 삭제해도 0폴리곤+재시도 버튼 노출·복구 보장!
        for (const [kb265, isGg265, expPolys265] of [["4113500000", true, 22], ["4111700000", true, 12], ["1120000000", false, 17]]) {
          for (const detMode265 of ["replaceNullGetter", "deleteKey"]) {
            const targetFile265 = isGg265 ? "gyeonggi_dongs.json" : "seoul_dongs.json";
            const targetData265 = isGg265 ? gyeonggiDongs : seoulDongs;
            let dongCalls265 = 0;
            const em265 = runEnv({
              fetch: async (u) => {
                if (u.includes(targetFile265)) {
                  dongCalls265++;
                  return { ok: true, status: 200, json: async () => targetData265 };
                }
                return undefined;
              },
            });
            await new Promise(r => setTimeout(r, 25));
            await em265.win.openReRegionDrawer(kb265, null, null, null);
            const map265 = isGg265 ? em265.win.__RE_STATE.gyeonggiDongs : em265.win.__RE_STATE.seoulDongs;
            const saved265 = map265[kb265];
            const detObj265 = em265.win.__RE_STATE.detailCache[kb265];
            const origName265 = detObj265.name;
            em265.win.closeReRegionDrawer();
            let detMutFired = false, nullGetCalls265 = 0;
            Object.defineProperty(detObj265, "name", {
              configurable: true,
              enumerable: true,
              get() {
                if (!detMutFired) {
                  detMutFired = true;
                  if (detMode265 === "replaceNullGetter") {
                    Object.defineProperty(map265, kb265, {
                      configurable: true,
                      enumerable: true,
                      get() { nullGetCalls265++; return null; },
                    });
                  } else {
                    delete map265[kb265];
                  }
                }
                return origName265;
              },
            });
            await em265.win.openReRegionDrawer(kb265, null, null, null);
            const cnt265 = em265.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
            const bound265 = em265.win.__RE_STATE.getActiveDrawerDongs(kb265);
            const retry265 = em265.doc.getElementById("re-dongs-retry-btn");
            const exp265 = em265.doc.querySelector("#re-drawer-minimap .re-mm-expand-btn");
            if (exp265) exp265.dispatch("click");
            const cntAfterExp265 = em265.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
            if (!detMutFired || cnt265 !== 0 || bound265 !== null || !retry265 || cntAfterExp265 !== 0 || nullGetCalls265 !== 0) {
              r5P101AMalformedSafe = false;
            }
            if (retry265) {
              retry265.dispatch("click");
              await new Promise(r => setTimeout(r, 35));
            }
            const recCnt265 = em265.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
            const recBound265 = em265.win.__RE_STATE.getActiveDrawerDongs(kb265);
            const recCache265 = isGg265 ? em265.win.__RE_STATE.gyeonggiDongs : em265.win.__RE_STATE.seoulDongs;
            if (dongCalls265 < 2 || recCnt265 !== expPolys265 || !recBound265 || recBound265 === saved265 || recBound265 !== recCache265[kb265]) {
              r5P101AMalformedSafe = false;
            }
          }
        }
        // R26B (WeakSet non-Proxy cache map): 외부에서 state.gyeonggiDongs/seoulDongs를 getOwnPropertyDescriptor 트랩 Proxy로 감싸도 트랩 호출 0건 및 미소유 캐시 즉시 폐기!
        for (const [isGg266, victimKb266, badKb266] of [[true, "4113500000", "4111700000"], [false, "1120000000", "1144000000"]]) {
          const targetFile266 = isGg266 ? "gyeonggi_dongs.json" : "seoul_dongs.json";
          const targetData266 = isGg266 ? gyeonggiDongs : seoulDongs;
          let dongCalls266 = 0;
          const em266 = runEnv({
            fetch: async (u) => {
              if (u.includes(targetFile266)) {
                dongCalls266++;
                if (dongCalls266 === 1) return { ok: true, status: 200, json: async () => targetData266 };
                return { ok: false, status: 503 };
              }
              return undefined;
            },
          });
          await new Promise(r => setTimeout(r, 25));
          await em266.win.openReRegionDrawer(victimKb266, null, null, null);
          em266.win.closeReRegionDrawer();
          const rawMap266 = isGg266 ? em266.win.__RE_STATE.gyeonggiDongs : em266.win.__RE_STATE.seoulDongs;
          let trapHits266 = 0;
          const proxyMap266 = new Proxy(rawMap266, {
            getOwnPropertyDescriptor(t, k) {
              trapHits266++;
              return Reflect.getOwnPropertyDescriptor(t, k);
            },
          });
          if (isGg266) em266.win.__RE_STATE.gyeonggiDongs = proxyMap266;
          else em266.win.__RE_STATE.seoulDongs = proxyMap266;
          await em266.win.openReRegionDrawer(badKb266, null, null, null);
          em266.win.closeReRegionDrawer();
          await em266.win.openReRegionDrawer(victimKb266, null, null, null);
          const cnt266 = em266.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
          const bound266 = em266.win.__RE_STATE.getActiveDrawerDongs(victimKb266);
          if (trapHits266 !== 0 || dongCalls266 < 3 || cnt266 !== 0 || bound266 !== null || !em266.doc.getElementById("re-dongs-retry-btn")) {
            r5P101AMalformedSafe = false;
          }
        }

        // R28 (Layer-1 snapshotDetailForDrawer): 오픈 이후 외부 state.detailCache[kb] 또는 re-region-selected 이벤트 detail 객체를 변조·게터 주입해도 열린 드로어는 비노출 불변 스냅샷으로 완전 격리(게터 0회 호출·정상 유지)!
        for (const [kb281, isGg281, expPolys281] of [["4113500000", true, 22], ["4111700000", true, 12], ["1120000000", false, 17]]) {
          let evDetail281 = null;
          const em281 = runEnv({
            fetch: async (u) => {
              const dm = u.match(/\/api\/re\/details\/(\d\d)\.json/);
              if (dm) return { ok: true, status: 200, json: async () => JSON.parse(JSON.stringify(detailsByBkt[dm[1]])) };
              return undefined;
            },
          });
          em281.win.addEventListener("re-region-selected", (ev) => { if (ev && ev.detail) evDetail281 = ev.detail; });
          await new Promise(r => setTimeout(r, 25));
          await em281.win.openReRegionDrawer(kb281, null, null, null);
          const det281 = em281.win.__RE_STATE.detailCache[kb281];
          let postOpenHits = 0;
          for (const targetDet of [det281, evDetail281]) {
            if (!targetDet) continue;
            for (const p of ["kb_code", "run_id", "release_tag", "dongs"]) {
              const origV = targetDet[p];
              Object.defineProperty(targetDet, p, {
                configurable: true,
                enumerable: true,
                get() { postOpenHits++; return origV; },
              });
            }
            const cx0 = targetDet.dongs && targetDet.dongs[0] && targetDet.dongs[0].complexes && targetDet.dongs[0].complexes[0];
            if (cx0) {
              for (const cp of ["name", "station", "households"]) {
                const origCv = cx0[cp];
                Object.defineProperty(cx0, cp, {
                  configurable: true,
                  enumerable: true,
                  get() { postOpenHits++; return origCv; },
                });
              }
            }
          }
          // Reset counter after fixture getter installation, then verify Expand, card, tab, pin, dongPoly invoke ZERO post-open detailCache/event getters!
          postOpenHits = 0;
          const exp281 = em281.doc.querySelector("#re-drawer-minimap .re-mm-expand-btn");
          if (exp281) exp281.dispatch("click");
          const card281 = em281.doc.querySelector("#re-drawer-complex-cards .re-complex-card");
          if (card281) card281.dispatch("click", { target: card281 });
          const tabs281 = em281.doc.querySelectorAll("#re-drawer-dong-tabs .re-dong-tab");
          if (tabs281.length > 1) tabs281[1].dispatch("click");
          const pin281 = em281.doc.querySelector("#re-drawer-minimap [data-pin-complex]");
          if (pin281) pin281.dispatch("click");
          const poly281 = em281.doc.querySelector("#re-drawer-minimap path.re-dong-poly.has-data");
          if (poly281) poly281.dispatch("click");
          const mmEl281 = em281.doc.getElementById("re-drawer-minimap");
          if (
            postOpenHits !== 0 ||
            !evDetail281 ||
            evDetail281 === det281 ||
            mmEl281.querySelectorAll("svg").length !== 1 ||
            mmEl281.querySelectorAll(".re-mm-expand-btn").length !== 1 ||
            mmEl281.querySelectorAll("path.re-dong-poly[data-admin-dong]").length !== expPolys281
          ) {
            r5P101AMalformedSafe = false;
          }
        }

        // R28 (Pre-open snapshotDetailForDrawer): 오픈 전 detailCache[kb]에 예외/닫힘/매니페스트 공백패딩 게터를 주입해도 예외 격리·닫힘 준수·무효화 보장!
        for (const [kb282, isGg282, expPolys282] of [["4113500000", true, 22], ["1120000000", false, 17]]) {
          for (const preMode of ["throwInHouseholds", "closeDuringSnapshot", "padManifestInSnapshot"]) {
            const em282 = runEnv({
              fetch: async (u) => {
                if (u.includes("capital_re.json")) return { ok: true, status: 200, json: async () => JSON.parse(JSON.stringify(geoMain)) };
                const dm = u.match(/\/api\/re\/details\/(\d\d)\.json/);
                if (dm) return { ok: true, status: 200, json: async () => JSON.parse(JSON.stringify(detailsByBkt[dm[1]])) };
                return undefined;
              },
            });
            await new Promise(r => setTimeout(r, 25));
            await em282.win.openReRegionDrawer(kb282, null, null, null);
            const det282 = em282.win.__RE_STATE.detailCache[kb282];
            em282.win.closeReRegionDrawer();
            let fired282 = false, uncaught282 = false;
            if (preMode === "throwInHouseholds") {
              const cx0 = det282.dongs[0].complexes[0];
              Object.defineProperty(cx0, "households", {
                configurable: true,
                enumerable: true,
                get() { fired282 = true; throw new Error("pre-open households throw"); },
              });
            } else if (preMode === "closeDuringSnapshot") {
              const origNm = det282.name;
              Object.defineProperty(det282, "name", {
                configurable: true,
                enumerable: true,
                get() { fired282 = true; em282.win.closeReRegionDrawer(); return origNm; },
              });
            } else {
              const origNm = det282.name;
              Object.defineProperty(det282, "name", {
                configurable: true,
                enumerable: true,
                get() {
                  fired282 = true;
                  em282.win.__RE_STATE.geo.meta.dong_manifest[kb282].geom_hash = " " + em282.win.__RE_STATE.geo.meta.dong_manifest[kb282].geom_hash;
                  return origNm;
                },
              });
            }
            try {
              await em282.win.openReRegionDrawer(kb282, null, null, null);
            } catch (_) {
              uncaught282 = true;
            }
            if (!fired282 || uncaught282) r5P101AMalformedSafe = false;
            if (preMode === "throwInHouseholds") {
              if (!em282.doc.getElementById("re-drawer-retry") || Object.prototype.hasOwnProperty.call(em282.win.__RE_STATE.detailCache, kb282)) {
                r5P101AMalformedSafe = false;
              }
            } else if (preMode === "closeDuringSnapshot") {
              if (!em282.doc.getElementById("re-drawer").hidden || em282.win.__RE_STATE.mmCleanup !== null || em282.win.__RE_STATE.mmView !== null) {
                r5P101AMalformedSafe = false;
              }
            } else {
              const cnt282 = em282.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
              if (cnt282 !== 0 || em282.win.__RE_STATE.getActiveDrawerDongs(kb282) !== null || !em282.doc.getElementById("re-dongs-retry-btn")) {
                r5P101AMalformedSafe = false;
              }
            }
          }
        }

        // R27 (R26-P2-02): 보존 새로고침 중 기존 데이터 속성을 1회차 saved·2회차 fresh 반환 게터로 교체해도 즉시 구 배열 무효화(0폴리곤+재시도) 후 완료 시 fresh 바인딩 (6/6)!
        for (const [kb272, isGg272, expPolys272] of [["4113500000", true, 22], ["4111700000", true, 12], ["1120000000", false, 17]]) {
          for (const cfg272 of [true, false]) {
            const bkt272 = allDetails[kb272].detail_bucket;
            const idxPrev272 = JSON.parse(JSON.stringify(regionsIdx));
            idxPrev272.run_id = Math.max(1, Number(regionsIdx.run_id) - 1);
            idxPrev272.release_tag = "re_run_prev_272";
            let relDet272, idxCalls272 = 0;
            const detGate272 = new Promise(r => { relDet272 = r; });
            const em272 = runEnv({
              fetch: async (u) => {
                if (u.includes("/api/re/regions.json")) { idxCalls272++; return { ok: true, status: 200, json: async () => (idxCalls272 === 1 ? idxPrev272 : regionsIdx) }; }
                if (u.includes("/api/re/details/")) {
                  const bm = u.match(/details\/([0-9a-f]{2})\.json/);
                  const bk = bm ? bm[1] : bkt272;
                  if (u.includes(encodeURIComponent(regionsIdx.release_tag))) {
                    if (bk === bkt272) await detGate272;
                    return { ok: true, status: 200, json: async () => detailsByBkt[bk] };
                  }
                  const shP = JSON.parse(JSON.stringify(detailsByBkt[bk]));
                  Object.values(shP).forEach(d => { d.run_id = idxPrev272.run_id; d.release_tag = idxPrev272.release_tag; });
                  return { ok: true, status: 200, json: async () => shP };
                }
                return undefined;
              },
            });
            await new Promise(r => setTimeout(r, 25));
            await em272.win.openReRegionDrawer(kb272, null, null, null);
            const map272 = isGg272 ? em272.win.__RE_STATE.gyeonggiDongs : em272.win.__RE_STATE.seoulDongs;
            const saved272 = map272[kb272];
            const fresh272 = JSON.parse(JSON.stringify(saved272));
            let reads272 = 0;
            Object.defineProperty(map272, kb272, {
              configurable: cfg272,
              enumerable: true,
              get() { return ++reads272 === 1 ? saved272 : fresh272; },
            });
            const pUp272 = em272.win.retryLoadReRegions();
            await new Promise(r => setTimeout(r, 35));
            const midCnt272 = em272.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
            const midBound272 = em272.win.__RE_STATE.getActiveDrawerDongs(kb272);
            const midRetry272 = Boolean(em272.doc.getElementById("re-dongs-retry-btn"));
            relDet272();
            await pUp272;
            await new Promise(r => setTimeout(r, 35));
            const finCnt272 = em272.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
            const finBound272 = em272.win.__RE_STATE.getActiveDrawerDongs(kb272);
            if (midCnt272 !== 0 || midBound272 !== null || !midRetry272 || finCnt272 !== expPolys272 || finBound272 !== fresh272 || finBound272 === saved272) {
              r5P101AMalformedSafe = false;
            }
          }
        }

        // R28 (Layer-2 via live saved[0].polys & dong_manifest): R27-P2-01(지연선택 후 삭제)·P2-03(새 동 유지)·P2-04(확대 포커스 복구)·P2-08(렌더 중 닫힘 리스너 누수 0)·P2-09(매니페스트 공백패딩 즉시 차단)!
        const cloneDongsFetch283 = (cloneGeo) => async (u) => {
          if (cloneGeo && u.includes("capital_re.json")) return { ok: true, status: 200, json: async () => JSON.parse(JSON.stringify(geoMain)) };
          if (u.includes("gyeonggi_dongs.json")) return { ok: true, status: 200, json: async () => JSON.parse(JSON.stringify(gyeonggiDongs)) };
          if (u.includes("seoul_dongs.json")) return { ok: true, status: 200, json: async () => JSON.parse(JSON.stringify(seoulDongs)) };
          return undefined;
        };
        for (const [kb283, isGg283, expPolys283] of [["4113500000", true, 22], ["4111700000", true, 12], ["1120000000", false, 17]]) {
          // 1) R27-P2-01 + P2-03: saved[0].polys가 2번째 동 탭을 먼저 클릭한 뒤 map[kb]를 삭제해도 2번째 동 상태를 유지한 채 0폴리곤+재시도 정합화!
          {
            const em283a = runEnv({ fetch: cloneDongsFetch283(false) });
            await new Promise(r => setTimeout(r, 25));
            await em283a.win.openReRegionDrawer(kb283, null, null, null);
            const map283a = isGg283 ? em283a.win.__RE_STATE.gyeonggiDongs : em283a.win.__RE_STATE.seoulDongs;
            const saved283a = map283a[kb283];
            const origP283a = saved283a[0].polys;
            const tabs283a = em283a.doc.querySelectorAll("#re-drawer-dong-tabs .re-dong-tab");
            const secondDongNm = tabs283a.length > 2 ? tabs283a[2].getAttribute("data-dong") : (tabs283a[1] ? tabs283a[1].getAttribute("data-dong") : "");
            let fired283a = false;
            Object.defineProperty(saved283a[0], "polys", {
              configurable: true,
              enumerable: true,
              get() {
                if (!fired283a) {
                  fired283a = true;
                  const targetTab = tabs283a.length > 2 ? tabs283a[2] : tabs283a[1];
                  if (targetTab) targetTab.dispatch("click");
                  delete map283a[kb283];
                }
                return origP283a;
              },
            });
            const exp283a = em283a.doc.querySelector("#re-drawer-minimap .re-mm-expand-btn");
            if (exp283a) exp283a.dispatch("click");
            const mm283a = em283a.doc.getElementById("re-drawer-minimap");
            const stTxt283a = (mm283a.querySelector(".re-mm-status-text") && mm283a.querySelector(".re-mm-status-text").textContent) || "";
            if (
              !fired283a ||
              mm283a.querySelectorAll("svg").length !== 1 ||
              mm283a.querySelectorAll(".re-mm-expand-btn").length !== 1 ||
              mm283a.querySelectorAll("path.re-dong-poly[data-admin-dong]").length !== 0 ||
              em283a.win.__RE_STATE.getActiveDrawerDongs(kb283) !== null ||
              !em283a.doc.getElementById("re-dongs-retry-btn") ||
              (secondDongNm && !stTxt283a.includes(secondDongNm))
            ) {
              r5P101AMalformedSafe = false;
            }
          }
          // 2) R27-P2-04: Expand 포커스 후 saved[0].polys가 중첩 액션 없이 키 삭제 시 새 Expand 버튼으로 포커스 복원!
          {
            const em283b = runEnv({ fetch: cloneDongsFetch283(false) });
            await new Promise(r => setTimeout(r, 25));
            await em283b.win.openReRegionDrawer(kb283, null, null, null);
            const map283b = isGg283 ? em283b.win.__RE_STATE.gyeonggiDongs : em283b.win.__RE_STATE.seoulDongs;
            const saved283b = map283b[kb283];
            const origP283b = saved283b[0].polys;
            let fired283b = false;
            Object.defineProperty(saved283b[0], "polys", {
              configurable: true,
              enumerable: true,
              get() {
                if (!fired283b) {
                  fired283b = true;
                  delete map283b[kb283];
                }
                return origP283b;
              },
            });
            const exp283b = em283b.doc.querySelector("#re-drawer-minimap .re-mm-expand-btn");
            if (exp283b) { exp283b.focus(); exp283b.dispatch("click"); }
            const newExp283b = em283b.doc.querySelector("#re-drawer-minimap .re-mm-expand-btn");
            const cnt283b = em283b.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
            if (!fired283b || cnt283b !== 0 || !newExp283b || em283b.doc.activeElement !== newExp283b || !em283b.doc.getElementById("re-dongs-retry-btn")) {
              r5P101AMalformedSafe = false;
            }
          }
          // 3) R27-P2-08: Expand 중 saved[0].polys가 closeReRegionDrawer() 호출 시 리스너 누수 0건 + resize 후에도 mmView === null 유지!
          {
            const em283c = runEnv({ fetch: cloneDongsFetch283(false) });
            await new Promise(r => setTimeout(r, 25));
            await em283c.win.openReRegionDrawer(kb283, null, null, null);
            const map283c = isGg283 ? em283c.win.__RE_STATE.gyeonggiDongs : em283c.win.__RE_STATE.seoulDongs;
            const saved283c = map283c[kb283];
            const origP283c = saved283c[0].polys;
            let fired283c = false;
            Object.defineProperty(saved283c[0], "polys", {
              configurable: true,
              enumerable: true,
              get() {
                if (!fired283c) {
                  fired283c = true;
                  em283c.win.closeReRegionDrawer();
                }
                return origP283c;
              },
            });
            const exp283c = em283c.doc.querySelector("#re-drawer-minimap .re-mm-expand-btn");
            if (exp283c) exp283c.dispatch("click");
            em283c.resizeStage(1280, 760, 520);
            if (!fired283c || !em283c.doc.getElementById("re-drawer").hidden || em283c.win.__RE_STATE.mmCleanup !== null || em283c.win.__RE_STATE.mmView !== null) {
              r5P101AMalformedSafe = false;
            }
          }
          // 4) R27-P2-09: saved[0].polys가 state.geo.meta.dong_manifest[kb].geom_hash에 공백을 추가해도 즉시 0폴리곤+재시도 차단!
          {
            const em283d = runEnv({ fetch: cloneDongsFetch283(true) });
            await new Promise(r => setTimeout(r, 25));
            await em283d.win.openReRegionDrawer(kb283, null, null, null);
            const map283d = isGg283 ? em283d.win.__RE_STATE.gyeonggiDongs : em283d.win.__RE_STATE.seoulDongs;
            const saved283d = map283d[kb283];
            const origP283d = saved283d[0].polys;
            let fired283d = false;
            Object.defineProperty(saved283d[0], "polys", {
              configurable: true,
              enumerable: true,
              get() {
                if (!fired283d) {
                  fired283d = true;
                  em283d.win.__RE_STATE.geo.meta.dong_manifest[kb283].geom_hash = " " + em283d.win.__RE_STATE.geo.meta.dong_manifest[kb283].geom_hash;
                }
                return origP283d;
              },
            });
            const exp283d = em283d.doc.querySelector("#re-drawer-minimap .re-mm-expand-btn");
            if (exp283d) exp283d.dispatch("click");
            const cnt283d = em283d.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
            if (!fired283d || cnt283d !== 0 || em283d.win.__RE_STATE.getActiveDrawerDongs(kb283) !== null || !em283d.doc.getElementById("re-dongs-retry-btn")) {
              r5P101AMalformedSafe = false;
            }
          }
          // 5) R28-openOther: Expand 중 saved[0].polys가 다른 구 openReRegionDrawer() 호출 시 이전 렌더 즉시 중단·리스너 누수 0건·신규 구 정상 표시!
          {
            const otherKb283 = kb283 === "1168000000" ? "1165000000" : "1168000000";
            const em283e = runEnv({ fetch: cloneDongsFetch283(false) });
            await new Promise(r => setTimeout(r, 25));
            await em283e.win.openReRegionDrawer(kb283, null, null, null);
            const map283e = isGg283 ? em283e.win.__RE_STATE.gyeonggiDongs : em283e.win.__RE_STATE.seoulDongs;
            const saved283e = map283e[kb283];
            const origP283e = saved283e[0].polys;
            let fired283e = false, pOther283e = null;
            Object.defineProperty(saved283e[0], "polys", {
              configurable: true,
              enumerable: true,
              get() {
                if (!fired283e) {
                  fired283e = true;
                  pOther283e = em283e.win.openReRegionDrawer(otherKb283, null, null, null);
                }
                return origP283e;
              },
            });
            const exp283e = em283e.doc.querySelector("#re-drawer-minimap .re-mm-expand-btn");
            if (exp283e) exp283e.dispatch("click");
            if (pOther283e) await pOther283e;
            await new Promise(r => setTimeout(r, 20));
            const mm283e = em283e.doc.getElementById("re-drawer-minimap");
            const openResize283e = em283e.winL.get("resize")?.size || 0;
            const openSvgOk283e = (
              fired283e &&
              em283e.win.__RE_STATE.selectedKb === otherKb283 &&
              Boolean(em283e.win.__RE_STATE.activeDrawerRelease) &&
              em283e.win.__RE_STATE.activeDrawerRelease.kbCode === otherKb283 &&
              mm283e.querySelectorAll("svg").length === 1 &&
              openResize283e === 2
            );
            em283e.win.closeReRegionDrawer();
            em283e.resizeStage(1280, 760, 520);
            if (
              !openSvgOk283e ||
              (em283e.winL.get("resize")?.size || 0) !== 1 ||
              em283e.win.__RE_STATE.mmCleanup !== null ||
              em283e.win.__RE_STATE.mmView !== null
            ) {
              r5P101AMalformedSafe = false;
            }
          }
          // 6) R28b: 전역 activeDrawerRelease.detailSnapshot 비노출·샤드 캐시 재시도 무효화·kb_code 불일치 차단·geom_hash 재진입(닫힘/중첩탭/삭제/예외)·탭 재바인딩 재진입 차단!
          {
            let detFetch283f = 0;
            const em283f = runEnv({
              fetch: async (u) => {
                if (u.includes("capital_re.json")) return { ok: true, status: 200, json: async () => JSON.parse(JSON.stringify(geoMain)) };
                if (u.includes("gyeonggi_dongs.json")) return { ok: true, status: 200, json: async () => JSON.parse(JSON.stringify(gyeonggiDongs)) };
                if (u.includes("seoul_dongs.json")) return { ok: true, status: 200, json: async () => JSON.parse(JSON.stringify(seoulDongs)) };
                const dm = u.match(/\/api\/re\/details\/(\d\d)\.json/);
                if (dm) { detFetch283f++; return { ok: true, status: 200, json: async () => JSON.parse(JSON.stringify(detailsByBkt[dm[1]])) }; }
                return undefined;
              },
            });
            await new Promise(r => setTimeout(r, 25));
            await em283f.win.openReRegionDrawer(kb283, null, null, null);
            const rel283f = em283f.win.__RE_STATE.activeDrawerRelease;
            if (!rel283f || ("detailSnapshot" in rel283f)) r5P101AMalformedSafe = false;
            const fBefore = detFetch283f;
            const c283f = em283f.win.__RE_STATE.detailCache[kb283];
            em283f.win.closeReRegionDrawer();
            Object.defineProperty(c283f.dongs[0].complexes[0], "households", { configurable: true, enumerable: true, get() { throw new Error("r28b shard throw"); } });
            await em283f.win.openReRegionDrawer(kb283, null, null, null);
            const rb283f = em283f.doc.getElementById("re-drawer-retry");
            if (!rb283f) r5P101AMalformedSafe = false;
            else {
              rb283f.dispatch("click");
              await new Promise(r => setTimeout(r, 35));
              if (em283f.doc.getElementById("re-drawer-retry") || detFetch283f <= fBefore) r5P101AMalformedSafe = false;
            }
            // kb_code mismatch during snapshot fails closed
            const c283f2 = em283f.win.__RE_STATE.detailCache[kb283];
            em283f.win.closeReRegionDrawer();
            let kbRd283 = 0;
            Object.defineProperty(c283f2, "kb_code", { configurable: true, enumerable: true, get() { return ++kbRd283 === 3 ? "1168000000" : kb283; } });
            await em283f.win.openReRegionDrawer(kb283, null, null, null);
            if (!em283f.doc.getElementById("re-drawer-retry") || em283f.win.__RE_STATE.getActiveDrawerDongs !== null) r5P101AMalformedSafe = false;
            // Fresh open + throwing manifest count on Expand must be caught and render 0 polygons + retry
            const rb283f2 = em283f.doc.getElementById("re-drawer-retry");
            if (rb283f2) { rb283f2.dispatch("click"); await new Promise(r => setTimeout(r, 35)); }
            const m283f = em283f.win.__RE_STATE.geo.meta.dong_manifest[kb283];
            const origCnt283 = m283f.count;
            Object.defineProperty(m283f, "count", { configurable: true, enumerable: true, get() { throw new Error("r28b manifest throw"); } });
            let uncaughtExp283 = false;
            try {
              const eBtn283f = em283f.doc.querySelector("#re-drawer-minimap .re-mm-expand-btn");
              if (eBtn283f) eBtn283f.dispatch("click");
            } catch (_) {
              uncaughtExp283 = true;
            }
            Object.defineProperty(m283f, "count", { configurable: true, enumerable: true, writable: true, value: origCnt283 });
            const mm283f = em283f.doc.getElementById("re-drawer-minimap");
            if (uncaughtExp283 || mm283f.querySelectorAll("path.re-dong-poly[data-admin-dong]").length !== 0 || !em283f.doc.getElementById("re-dongs-retry-btn")) {
              r5P101AMalformedSafe = false;
            }
            // Tab rebinding close via saved[0].polys must stay closed with 0 leaked listeners
            const map283f = isGg283 ? em283f.win.__RE_STATE.gyeonggiDongs : em283f.win.__RE_STATE.seoulDongs;
            const saved283f = map283f[kb283];
            const origP283f = saved283f[0].polys;
            let tabClsFired = false;
            Object.defineProperty(saved283f[0], "polys", {
              configurable: true, enumerable: true,
              get() { if (!tabClsFired) { tabClsFired = true; em283f.win.closeReRegionDrawer(); } return origP283f; },
            });
            const t1_283f = em283f.doc.querySelectorAll("#re-drawer-dong-tabs .re-dong-tab")[1];
            if (t1_283f) t1_283f.dispatch("click");
            em283f.resizeStage(1280, 760, 520);
            if (!tabClsFired || !em283f.doc.getElementById("re-drawer").hidden || em283f.win.__RE_STATE.mmCleanup !== null || em283f.win.__RE_STATE.mmView !== null || (em283f.winL.get("resize")?.size || 0) !== 1) {
              r5P101AMalformedSafe = false;
            }
          }
        }
      }
      // One-shot exception during theme listener registration (pre AND post-registration fault) + double-fault rollback recovery -> retry UI & subsequent drawer fetch auto-restores map!
      let thCalls = 0, thThemeHits = 0;
      const emThRollback = runEnv({
        onWinAddListener: (t) => {
          if (t === "krx:themechange") {
            thThemeHits++;
            if (thThemeHits === 2) throw new Error("Simulated partial render failure");
          }
        },
        fetch: async (u) => {
          if (u.includes("capital_re.json")) { thCalls++; return { ok: true, status: 200, json: async () => (thCalls === 1 ? histBaseGeo : geoMain) }; }
          return undefined;
        },
      });
      await new Promise(r => setTimeout(r, 25));
      await emThRollback.win.openReRegionDrawer("4113500000", null, null, null);
      emThRollback.win.closeReRegionDrawer();
      const txBeforeTh = emThRollback.win.__RE_STATE.tx;
      emThRollback.stage.dispatch("keydown", { key: "ArrowRight", target: emThRollback.stage });
      let prCalls = 0, prThemeHits = 0;
      const emPostFault = runEnv({
        onWinAddListenerPost: (t) => {
          if (t === "krx:themechange" && ++prThemeHits === 2) throw new Error("Simulated post-registration fault");
        },
        fetch: async (u) => {
          if (u.includes("capital_re.json")) { prCalls++; return { ok: true, status: 200, json: async () => (prCalls === 1 ? histBaseGeo : geoMain) }; }
          return undefined;
        },
      });
      await new Promise(r => setTimeout(r, 25));
      await emPostFault.win.openReRegionDrawer("4113500000", null, null, null);
      emPostFault.win.closeReRegionDrawer();
      const txBeforePr = emPostFault.win.__RE_STATE.tx;
      emPostFault.stage.dispatch("keydown", { key: "ArrowRight", target: emPostFault.stage });
      let dfCalls = 0, dfThemeHits = 0;
      const emDoubleFault = runEnv({
        onWinAddListener: (t) => {
          if (t === "krx:themechange") {
            dfThemeHits++;
            if (dfThemeHits === 2 || dfThemeHits === 3) throw new Error("Simulated double fault");
          }
        },
        fetch: async (u) => {
          if (u.includes("capital_re.json")) { dfCalls++; return { ok: true, status: 200, json: async () => (dfCalls === 1 ? histBaseGeo : geoMain) }; }
          return undefined;
        },
      });
      await new Promise(r => setTimeout(r, 25));
      await emDoubleFault.win.openReRegionDrawer("4113500000", null, null, null);
      const dfShowedRetry = Boolean(
        emDoubleFault.svg.querySelectorAll("path.re-region-path").length === 0 &&
        emDoubleFault.doc.getElementById("re-map-retry-btn") &&
        emDoubleFault.win.__RE_STATE.geo === null &&
        (emDoubleFault.winL.get("krx:themechange")?.size || 0) === 0
      );
      await emDoubleFault.win.openReRegionDrawer("4113500000", null, null, null);
      emDoubleFault.win.closeReRegionDrawer();
      const txBeforeDf = emDoubleFault.win.__RE_STATE.tx;
      emDoubleFault.stage.dispatch("keydown", { key: "ArrowRight", target: emDoubleFault.stage });
      const dfAutoRecovered = Boolean(
        emDoubleFault.svg.querySelectorAll("path.re-region-path").length === 67 &&
        !emDoubleFault.doc.getElementById("re-map-load-error") &&
        (emDoubleFault.winL.get("krx:themechange")?.size || 0) === 1 &&
        Math.abs((emDoubleFault.win.__RE_STATE.tx - txBeforeDf) - (-42)) < 0.01
      );
      // R7-P2-02: 고속도로·지하철 배열이 빠진 초기 geo에서 전체 geo로 교체 시 칩 바 12/14개 즉시 재구축!
      const emptyTrGeo = JSON.parse(JSON.stringify(histBaseGeo));
      delete emptyTrGeo.highways;
      delete emptyTrGeo.subway_lines;
      let trRefreshCalls = 0;
      const emTrRefresh = runEnv({
        fetch: async (u) => {
          if (u.includes("capital_re.json")) { trRefreshCalls++; return { ok: true, status: 200, json: async () => (trRefreshCalls === 1 ? emptyTrGeo : geoMain) }; }
          return undefined;
        },
      });
      await new Promise(r => setTimeout(r, 25));
      const trBeforeEmpty = emTrRefresh.doc.getElementById("re-highway-bar").querySelectorAll("[data-hw-chip]").length === 0 && emTrRefresh.doc.getElementById("re-subway-bar").querySelectorAll("[data-sub-line]").length === 0 && emTrRefresh.win.__RE_STATE.activeHighways.size === 0;
      await emTrRefresh.win.openReRegionDrawer("4113500000", null, null, null);
      const trAfterFull = emTrRefresh.doc.getElementById("re-highway-bar").querySelectorAll("[data-hw-chip]").length === 12 && emTrRefresh.doc.getElementById("re-subway-bar").querySelectorAll("[data-sub-line]").length === 14 && emTrRefresh.win.__RE_STATE.activeHighways.size === 12;
      // R8-P1-02: 고속도로 칩 등록 이중 장애(교체+롤백) 시 완전 정리(0경로·0관찰자·0칩·컨트롤 비활성·검색 안전) + 후속 조회로 67경로·70클립·12/12칩 완전 복구 + 초기 마운트 장애 시 controlsWired=false 유지 후 재시도 복구!
      let hwDfHits = 0, hwDfCalls = 0, hwDfActive = true;
      const emHwDf = runEnv({
        onNodeAddListenerPost: (el, t) => {
          if (hwDfActive && t === "click" && el.getAttribute("data-hw-chip") && hwDfCalls >= 2) {
            if (++hwDfHits <= 2) throw new Error("Simulated hw-chip double fault");
          }
        },
        fetch: async (u) => {
          if (u.includes("capital_re.json")) { hwDfCalls++; return { ok: true, status: 200, json: async () => (hwDfCalls === 1 ? histBaseGeo : geoMain) }; }
          return undefined;
        },
      });
      await new Promise(r => setTimeout(r, 25));
      await emHwDf.win.openReRegionDrawer("4113500000", null, null, null);
      emHwDf.win.closeReRegionDrawer();
      const hwDfMidOk = Boolean(
        emHwDf.svg.querySelectorAll("path.re-region-path").length === 0 &&
        emHwDf.getRO() === 0 && emHwDf.getMO() === 0 &&
        emHwDf.doc.getElementById("re-map-retry-btn") &&
        emHwDf.doc.getElementById("re-highway-bar").querySelectorAll("[data-hw-chip]").length === 0 &&
        emHwDf.zoomInBtn.disabled === true
      );
      emHwDf.si.value = "강남구"; emHwDf.si.dispatch("input");
      const hwDfOpt = emHwDf.sr.querySelector('[role="option"]');
      hwDfActive = false;
      if (hwDfOpt) hwDfOpt.dispatch("click");
      await new Promise(r => setTimeout(r, 35));
      emHwDf.win.closeReRegionDrawer();
      const hwDfRecOk = Boolean(
        emHwDf.svg.querySelectorAll("path.re-region-path").length === 67 &&
        emHwDf.svg.querySelector("#re-land-clip").children.length === expectedFullClips &&
        !emHwDf.doc.getElementById("re-map-load-error") &&
        emHwDf.getRO() === 1 && emHwDf.getMO() === 1 &&
        emHwDf.doc.getElementById("re-highway-bar").querySelectorAll("[data-hw-chip]").length === 12 &&
        emHwDf.doc.getElementById("re-highway-bar").querySelectorAll("[data-hw-chip]").every(b => (b.listeners.get("click")?.size || 0) === 1) &&
        emHwDf.zoomInBtn.disabled === false
      );
      let initHwFault = true;
      const emInitHwFail = runEnv({
        onNodeAddListenerPost: (el, t) => {
          if (initHwFault && t === "click" && el.getAttribute("data-hw-chip")) {
            initHwFault = false;
            throw new Error("Initial transport wiring fault");
          }
        },
      });
      await new Promise(r => setTimeout(r, 25));
      const initHwMidOk = Boolean(
        emInitHwFail.svg.querySelectorAll("path.re-region-path").length === 0 &&
        emInitHwFail.win.__RE_STATE.controlsWired === false &&
        emInitHwFail.doc.getElementById("re-map-retry-btn")
      );
      await emInitHwFail.win.retryLoadReRegions();
      await new Promise(r => setTimeout(r, 25));
      const kBeforeInitRec = emInitHwFail.win.__RE_STATE.k;
      emInitHwFail.zoomInBtn.dispatch("click");
      const initHwRecOk = Boolean(
        emInitHwFail.svg.querySelectorAll("path.re-region-path").length === 67 &&
        emInitHwFail.win.__RE_STATE.controlsWired === true &&
        emInitHwFail.doc.getElementById("re-highway-bar").querySelectorAll("[data-hw-chip]").length === 12 &&
        emInitHwFail.win.__RE_STATE.k > kBeforeInitRec
      );
      // R8-P2-01 + R9-P2-04: 일시적 레이어 생략 시 전체 토글 버튼 비활성화·클릭 무효화(12/12·14/14 보존) + 지하철 노선 ID 변경 시 구ID 정리 및 '전체 켜기' 표시!
      const omitBothGeo = JSON.parse(JSON.stringify(histBaseGeo));
      delete omitBothGeo.highways;
      delete omitBothGeo.subway_lines;
      let omHwCalls = 0;
      const emOmHw = runEnv({
        fetch: async (u) => {
          if (!u.includes("capital_re.json")) return undefined;
          omHwCalls++;
          if (omHwCalls === 1) return { ok: true, status: 200, json: async () => histBaseGeo };
          if (omHwCalls === 2) return { ok: true, status: 200, json: async () => omitBothGeo };
          return { ok: true, status: 200, json: async () => geoMain };
        },
      });
      await new Promise(r => setTimeout(r, 25));
      emOmHw.doc.getElementById("re-subway-bar").querySelector("[data-sub-all]").dispatch("click");
      await emOmHw.win.openReRegionDrawer("4113500000", null, null, null);
      const omHwAllBtn = emOmHw.doc.getElementById("re-highway-bar").querySelector("[data-hw-all]");
      const omSubAllBtn = emOmHw.doc.getElementById("re-subway-bar").querySelector("[data-sub-all]");
      const emptyToggleDisabledOk = Boolean(
        omHwAllBtn?.disabled === true &&
        omHwAllBtn?.getAttribute("aria-disabled") === "true" &&
        omSubAllBtn?.disabled === true &&
        omSubAllBtn?.getAttribute("aria-disabled") === "true"
      );
      if (omHwAllBtn) omHwAllBtn.dispatch("click");
      if (omSubAllBtn) omSubAllBtn.dispatch("click");
      await emOmHw.win.openReRegionDrawer("4113500000", null, null, null);
      const omHwAllAfter = emOmHw.doc.getElementById("re-highway-bar").querySelector("[data-hw-all]");
      const omSubAllAfter = emOmHw.doc.getElementById("re-subway-bar").querySelector("[data-sub-all]");
      const tempOmitPreservedOk = Boolean(
        emptyToggleDisabledOk &&
        emOmHw.win.__RE_STATE.activeHighways.size === 12 &&
        emOmHw.win.__RE_STATE.activeLines.size === 14 &&
        omHwAllAfter?.textContent === "전체 끄기" &&
        omHwAllAfter?.disabled === false &&
        omHwAllAfter?.getAttribute("aria-disabled") === null &&
        omSubAllAfter?.disabled === false &&
        omSubAllAfter?.getAttribute("aria-disabled") === null
      );
      const renSubGeo = JSON.parse(JSON.stringify(geoMain));
      const l9Ren = renSubGeo.subway_lines.find(l => l.id === "L9");
      l9Ren.id = "L9X";
      l9Ren.name = "9호선(신규)";
      let renSubCalls = 0;
      const emRenSub = runEnv({
        fetch: async (u) => u.includes("capital_re.json") ? { ok: true, status: 200, json: async () => (++renSubCalls === 1 ? histBaseGeo : renSubGeo) } : undefined,
      });
      await new Promise(r => setTimeout(r, 25));
      emRenSub.doc.getElementById("re-subway-bar").querySelector("[data-sub-all]").dispatch("click");
      await emRenSub.win.openReRegionDrawer("4113500000", null, null, null);
      const renSubReconciledOk = emRenSub.win.__RE_STATE.activeLines.size === 13 && emRenSub.doc.getElementById("re-subway-bar").querySelector("[data-sub-all]")?.textContent === "전체 켜기";
      // R9-P2-01 + R9-P2-02 + R9-P2-03 + R9-P2-05: 초기 실패 시 검색창 독립 동작, 실패 마운트 임시 선택 롤백, 반복 마운트 실패 포커스 보존, 지연 갱신 후 역 검색 구ID 재유입 차단!
      let initSrFail = true;
      const emInitFailSearch = runEnv({
        onNodeAddListenerPost: (el, t) => { if (initSrFail && t === "click" && el.getAttribute("data-hw-chip")) { initSrFail = false; throw new Error("init hw fault"); } },
      });
      await new Promise(r => setTimeout(r, 25));
      emInitFailSearch.si.value = "강남구"; emInitFailSearch.si.dispatch("input");
      const initSrOptCnt = emInitFailSearch.sr.querySelectorAll('[role="option"]').length;
      emInitFailSearch.si.dispatch("keydown", { key: "Enter" });
      await new Promise(r => setTimeout(r, 35));
      const r9InitFailSearchOk = initSrOptCnt > 0 && !emInitFailSearch.doc.getElementById("re-drawer").hidden && emInitFailSearch.svg.querySelectorAll("path.re-region-path").length === 67;
      const oneTrGeo = JSON.parse(JSON.stringify(geoMain));
      oneTrGeo.highways = oneTrGeo.highways.slice(0, 1);
      oneTrGeo.subway_lines = oneTrGeo.subway_lines.slice(0, 1);
      let provCalls = 0, provThrown = false;
      const emProv = runEnv({
        onWinAddListenerPost: (t) => { if (t === "krx:themechange" && !provThrown) { provThrown = true; throw new Error("provisional theme fault"); } },
        fetch: async (u) => u.includes("capital_re.json") ? { ok: true, status: 200, json: async () => (++provCalls === 1 ? oneTrGeo : geoMain) } : undefined,
      });
      await new Promise(r => setTimeout(r, 25));
      await emProv.win.retryLoadReRegions();
      await new Promise(r => setTimeout(r, 25));
      const r9ProvisionalRollbackOk = emProv.win.__RE_STATE.activeHighways.size === 12 && emProv.win.__RE_STATE.activeLines.size === 11;
      let repFailCnt = 0;
      const emRepFail = runEnv({
        onWinAddListenerPost: (t) => { if (t === "krx:themechange" && ++repFailCnt <= 2) throw new Error("repeat theme fault"); },
      });
      await new Promise(r => setTimeout(r, 25));
      const repBtn1 = emRepFail.doc.getElementById("re-map-retry-btn");
      if (repBtn1) { repBtn1.focus(); repBtn1.dispatch("click"); }
      await new Promise(r => setTimeout(r, 35));
      const repBtn2 = emRepFail.doc.getElementById("re-map-retry-btn");
      const r9RepeatFailFocusOk = Boolean(repBtn1 && repBtn2 && repBtn2 !== repBtn1 && emRepFail.doc.activeElement === repBtn2);
      let resStaleSt = null, stStaleC = 0;
      const emStaleSt = runEnv({
        fetch: async (u) => {
          if (!u.includes("capital_re.json")) return undefined;
          stStaleC++;
          if (stStaleC === 1) return { ok: true, status: 200, json: async () => histBaseGeo };
          return await new Promise(r => { resStaleSt = () => r({ ok: true, status: 200, json: async () => renSubGeo }); });
        },
      });
      await new Promise(r => setTimeout(r, 25));
      const pStaleOp = emStaleSt.win.openReRegionDrawer("4113500000", null, null, null);
      await new Promise(r => setTimeout(r, 10));
      emStaleSt.win.closeReRegionDrawer();
      emStaleSt.si.value = "개화역"; emStaleSt.si.dispatch("input");
      const openSrBeforeRefresh = emStaleSt.sr.innerHTML;
      if (resStaleSt) resStaleSt();
      await pStaleOp;
      await new Promise(r => setTimeout(r, 15));
      const openSrAfterRefresh = emStaleSt.sr.innerHTML;
      const r10OpenSearchLiveRefreshOk = !openSrBeforeRefresh.includes("9호선(신규)") && openSrAfterRefresh.includes("9호선(신규)");
      emStaleSt.si.dispatch("keydown", { key: "Enter" });
      const r9StaleStationLiveLineOk = r10OpenSearchLiveRefreshOk && !emStaleSt.win.__RE_STATE.activeLines.has("L9") && emStaleSt.win.__RE_STATE.activeLines.has("L9X");
      // R10-P2-04(#4): 이미 생성된 구 DOM 옵션 버튼을 geo 노선 ID 변경(L9→L9X) 후 직접 클릭해도 selectHit 실시간 노선 해석으로 L9X만 활성화!
      const emStaleClick = runEnv({
        fetch: async (u) => u.includes("capital_re.json") ? { ok: true, status: 200, json: async () => JSON.parse(JSON.stringify(geoMain)) } : undefined,
      });
      await new Promise(r => setTimeout(r, 25));
      emStaleClick.si.value = "개화역"; emStaleClick.si.dispatch("input");
      const staleOptBtn = emStaleClick.sr.querySelector('[role="option"]');
      emStaleClick.win.__RE_STATE.activeLines.clear();
      emStaleClick.win.__RE_STATE.geo.subway_lines.find(l => l.id === "L9").id = "L9X";
      if (staleOptBtn) staleOptBtn.dispatch("click");
      const r10StaleBtnLiveResolveOk = Boolean(staleOptBtn && !emStaleClick.win.__RE_STATE.activeLines.has("L9") && emStaleClick.win.__RE_STATE.activeLines.has("L9X"));
      // R10-P2-01(a+b): 지연 갱신 AND 느린 초기 로드 중 열린 검색 드롭다운 키보드 선택(강남구) 정확 보존!
      let resKbRef = null, kbRefCalls = 0;
      const emKbRef = runEnv({
        fetch: async (u) => {
          if (!u.includes("capital_re.json")) return undefined;
          kbRefCalls++;
          if (kbRefCalls === 1) return { ok: true, status: 200, json: async () => histBaseGeo };
          return await new Promise(r => { resKbRef = () => r({ ok: true, status: 200, json: async () => geoMain }); });
        },
      });
      await new Promise(r => setTimeout(r, 25));
      const pKbRef = emKbRef.win.openReRegionDrawer("4113500000", null, null, null);
      await new Promise(r => setTimeout(r, 10));
      emKbRef.win.closeReRegionDrawer();
      emKbRef.si.value = "강남"; emKbRef.si.dispatch("input");
      emKbRef.si.dispatch("keydown", { key: "ArrowDown" });
      emKbRef.si.dispatch("keydown", { key: "ArrowDown" });
      const kbRefAdBefore = emKbRef.si.getAttribute("aria-activedescendant");
      if (resKbRef) resKbRef();
      await pKbRef;
      await new Promise(r => setTimeout(r, 15));
      const kbRefAdAfter = emKbRef.si.getAttribute("aria-activedescendant");
      const kbRefOptAfter = kbRefAdAfter ? emKbRef.sr.querySelector("#" + kbRefAdAfter) : null;
      const kbRefSyncOk = Boolean(
        kbRefOptAfter &&
        kbRefOptAfter.classList.contains("is-active") &&
        emKbRef.sr.querySelectorAll(".is-active").length === 1 &&
        kbRefOptAfter.getAttribute("aria-selected") === "true" &&
        emKbRef.sr.querySelectorAll('[aria-selected="true"]').length === 1
      );
      emKbRef.si.dispatch("keydown", { key: "Enter" });
      await new Promise(r => setTimeout(r, 25));
      const r10KbRefreshPreservedOk = Boolean(
        kbRefAdBefore === "re-sr-opt-1" &&
        kbRefAdAfter === "re-sr-opt-1" &&
        kbRefSyncOk &&
        !emKbRef.doc.getElementById("re-drawer").hidden &&
        emKbRef.doc.getElementById("re-drawer-complex-cards").querySelectorAll("article[data-complex-name]").length === 13
      );
      let resSlowInit = null;
      const emSlowInit = runEnv({
        fetch: async (u) => {
          if (!u.includes("capital_re.json")) return undefined;
          return await new Promise(r => { resSlowInit = () => r({ ok: true, status: 200, json: async () => geoMain }); });
        },
      });
      await new Promise(r => setTimeout(r, 25));
      emSlowInit.si.value = "강남"; emSlowInit.si.dispatch("input");
      const preLoadGnBtn = emSlowInit.sr.querySelector("#re-sr-opt-0");
      emSlowInit.si.dispatch("keydown", { key: "ArrowDown" });
      const slowInitAdBefore = emSlowInit.si.getAttribute("aria-activedescendant");
      if (resSlowInit) resSlowInit();
      await new Promise(r => setTimeout(r, 30));
      const slowInitAdAfter = emSlowInit.si.getAttribute("aria-activedescendant");
      const slowInitOptAfter = slowInitAdAfter ? emSlowInit.sr.querySelector("#" + slowInitAdAfter) : null;
      const slowInitSyncOk = Boolean(
        slowInitOptAfter &&
        slowInitOptAfter.classList.contains("is-active") &&
        emSlowInit.sr.querySelectorAll(".is-active").length === 1 &&
        slowInitOptAfter.getAttribute("aria-selected") === "true" &&
        emSlowInit.sr.querySelectorAll('[aria-selected="true"]').length === 1
      );
      // R11-P2-03: 느린 초기 로드 전 확보한 #re-sr-opt-0(강남구) DOM 버튼을 로드 완료(인덱스 0이 강남역으로 교체됨) 후 직접 클릭해도 강남구 13단지 드로어 오픈!
      if (preLoadGnBtn) preLoadGnBtn.dispatch("click");
      await new Promise(r => setTimeout(r, 25));
      const preLoadClickGnOk = Boolean(
        preLoadGnBtn &&
        !emSlowInit.doc.getElementById("re-drawer").hidden &&
        emSlowInit.doc.getElementById("re-drawer-complex-cards").querySelectorAll("article[data-complex-name]").length === 13
      );
      // R11-P2-01: 14건 컷오프 밖 밀림(강남 + ArrowUp → re-sr-opt-13 래미안 블레스티지 → 지오 로드 후 16위로 밀려도 표시·강조·ARIA·Enter 모두 보존!)
      let resCut14 = null;
      const emCut14 = runEnv({
        fetch: async (u) => {
          if (!u.includes("capital_re.json")) return undefined;
          return await new Promise(r => { resCut14 = () => r({ ok: true, status: 200, json: async () => geoMain }); });
        },
      });
      await new Promise(r => setTimeout(r, 25));
      emCut14.si.value = "강남"; emCut14.si.dispatch("input");
      emCut14.si.dispatch("keydown", { key: "ArrowUp" });
      const cut14BeforeId = emCut14.si.getAttribute("aria-activedescendant");
      const cut14BeforeTxt = cut14BeforeId ? (emCut14.sr.querySelector("#" + cut14BeforeId)?.textContent || "") : "";
      if (resCut14) resCut14();
      await new Promise(r => setTimeout(r, 30));
      const cut14AfterId = emCut14.si.getAttribute("aria-activedescendant");
      const cut14AfterOpt = cut14AfterId ? emCut14.sr.querySelector("#" + cut14AfterId) : null;
      const cut14PreservedUiOk = Boolean(
        cut14BeforeId === "re-sr-opt-13" &&
        cut14BeforeTxt.includes("래미안 블레스티지") &&
        cut14AfterId === "re-sr-opt-13" &&
        cut14AfterOpt &&
        (cut14AfterOpt.textContent || "").includes("래미안 블레스티지") &&
        cut14AfterOpt.classList.contains("is-active") &&
        emCut14.sr.querySelectorAll(".is-active").length === 1 &&
        cut14AfterOpt.getAttribute("aria-selected") === "true" &&
        emCut14.sr.querySelectorAll('[aria-selected="true"]').length === 1
      );
      emCut14.si.dispatch("keydown", { key: "Enter" });
      await new Promise(r => setTimeout(r, 25));
      const r11Cutoff14Ok = Boolean(
        cut14PreservedUiOk &&
        !emCut14.doc.getElementById("re-drawer").hidden &&
        emCut14.win.__RE_STATE.selectedComplexName === "래미안 블레스티지"
      );
      const r10SlowInitKbPreservedOk = Boolean(
        slowInitAdBefore === "re-sr-opt-0" &&
        slowInitAdAfter === "re-sr-opt-1" &&
        slowInitSyncOk &&
        preLoadClickGnOk &&
        r11Cutoff14Ok
      );
      // R8-P2-02 + R9-P2-06: 미니맵 툴바·window.resize·ResizeObserver 장애 시 리스너/관찰자 누수 0건, mmView=null, 드로어 비거부 및 강남구 13/13 단지 카드 정상 렌더링!
      let mmPanDone = false;
      const emMmPanFault = runEnv({
        onNodeAddListenerPost: (el, t) => { if (!mmPanDone && t === "click" && el.getAttribute("aria-label") === "동 지도 왼쪽으로 이동") { mmPanDone = true; throw new Error("mm pan btn fault"); } },
      });
      await new Promise(r => setTimeout(r, 25));
      await emMmPanFault.win.openReRegionDrawer("1168000000", null, null, null);
      const mmPanCards = emMmPanFault.doc.getElementById("re-drawer-complex-cards").querySelectorAll("article[data-complex-name]").length;
      const mmPanFaultCleanOk = emMmPanFault.win.__RE_STATE.mmView === null && mmPanCards === 13 && emMmPanFault.getRO() === 1;
      let mmResArmed = false, mmResDone = false;
      const emMmResFault = runEnv({
        onWinAddListenerPost: (t) => { if (mmResArmed && !mmResDone && t === "resize") { mmResDone = true; throw new Error("mm resize fault"); } },
      });
      await new Promise(r => setTimeout(r, 25));
      mmResArmed = true;
      await emMmResFault.win.openReRegionDrawer("1168000000", null, null, null);
      const mmResCards = emMmResFault.doc.getElementById("re-drawer-complex-cards").querySelectorAll("article[data-complex-name]").length;
      const mmResMidClean = emMmResFault.win.__RE_STATE.mmView === null && mmResCards === 13 && (emMmResFault.winL.get("resize")?.size || 0) === 1 && emMmResFault.getRO() === 1;
      emMmResFault.win.closeReRegionDrawer();
      const mmResFaultCleanOk = mmResMidClean && (emMmResFault.winL.get("resize")?.size || 0) === 1 && (emMmResFault.winL.get("pointermove")?.size || 0) === 1 && emMmResFault.getRO() === 1 && emMmResFault.win.__RE_STATE.mmView === null;
      let mmRoDone = false;
      const emMmRoFault = runEnv({
        onRoObservePost: (t) => { if (!mmRoDone && t && t.id === "re-drawer-minimap") { mmRoDone = true; throw new Error("mm ro fault"); } },
      });
      await new Promise(r => setTimeout(r, 25));
      await emMmRoFault.win.openReRegionDrawer("1168000000", null, null, null);
      const mmRoCards = emMmRoFault.doc.getElementById("re-drawer-complex-cards").querySelectorAll("article[data-complex-name]").length;
      emMmRoFault.win.closeReRegionDrawer();
      const mmRoFaultCleanOk = mmRoCards === 13 && emMmRoFault.getRO() === 1 && (emMmRoFault.winL.get("resize")?.size || 0) === 1;
      // R10-P2-02 + R10-P2-03 + R10-P2-04(#2): 360px 강남구 삼성역 peek + 5× 확대 상태에서 '크게 보기' 리사이즈 등록 장애 시
      // 무예외 폴백, peek/clearActivePeek 완전 해제, is-zoomed/is-expanded/tabindex/role/aria-label 제거, 드로어 컨트롤 포커스 복구, 1회 Escape 즉시 닫힘, 13/13 카드 보존!
      let mmExpArmed = false, mmExpDone = false;
      const emMmExpFail = runEnv({
        viewW: 360,
        onWinAddListenerPost: (t) => { if (mmExpArmed && !mmExpDone && t === "resize") { mmExpDone = true; throw new Error("mm expand resize fault"); } },
      });
      await new Promise(r => setTimeout(r, 25));
      await emMmExpFail.win.openReRegionDrawer("1168000000", null, null, null);
      const mmExpBox = emMmExpFail.doc.getElementById("re-drawer-minimap");
      const mmExpDrawer = emMmExpFail.doc.getElementById("re-drawer");
      const samsungDot = mmExpBox.querySelector('circle.re-mm-station-dot[data-mm-station="삼성역"]');
      if (samsungDot) samsungDot.dispatch("click");
      const peekSetBeforeExp = Boolean(samsungDot && emMmExpFail.win.__RE_STATE.peekDongName === "st:L2:삼성역" && typeof emMmExpFail.win.__RE_STATE.clearActivePeek === "function");
      const mmExpZIn = mmExpBox.querySelector('[aria-label="동 지도 확대"]');
      for (let zi = 0; zi < 6; zi++) if (mmExpZIn) mmExpZIn.dispatch("click");
      const zoomedBeforeExp = Boolean(mmExpBox.classList.contains("is-zoomed") && emMmExpFail.win.__RE_STATE.mmView && emMmExpFail.win.__RE_STATE.mmView.k >= 4.5);
      const mmExpBtn = mmExpBox.querySelector(".re-mm-expand-btn");
      if (mmExpBtn) mmExpBtn.focus();
      mmExpArmed = true;
      let mmExpNoThrow = true;
      try { if (mmExpBtn) mmExpBtn.dispatch("click"); } catch (_) { mmExpNoThrow = false; }
      const aeAfterExpFail = emMmExpFail.doc.activeElement;
      const mmExpCards = emMmExpFail.doc.getElementById("re-drawer-complex-cards").querySelectorAll("article[data-complex-name]").length;
      const mmExpMidClean = Boolean(
        peekSetBeforeExp &&
        zoomedBeforeExp &&
        mmExpBtn &&
        mmExpDone &&
        mmExpNoThrow &&
        mmExpBox.innerHTML.includes("초기화하지 못했습니다") &&
        emMmExpFail.win.__RE_STATE.mmView === null &&
        emMmExpFail.win.__RE_STATE.minimapExpanded === false &&
        emMmExpFail.win.__RE_STATE.peekDongKb === null &&
        emMmExpFail.win.__RE_STATE.peekDongName === null &&
        emMmExpFail.win.__RE_STATE.peekDongMsg === null &&
        emMmExpFail.win.__RE_STATE.clearActivePeek === null &&
        !mmExpBox.classList.contains("is-zoomed") &&
        !mmExpBox.classList.contains("is-expanded") &&
        mmExpBox.getAttribute("tabindex") === null &&
        mmExpBox.getAttribute("role") === null &&
        mmExpBox.getAttribute("aria-label") === null &&
        aeAfterExpFail && aeAfterExpFail !== emMmExpFail.doc.body && aeAfterExpFail.isConnected && mmExpDrawer.contains(aeAfterExpFail) &&
        mmExpCards === 13 &&
        (emMmExpFail.winL.get("resize")?.size || 0) === 1 &&
        emMmExpFail.getRO() === 1
      );
      (emMmExpFail.docL.get("keydown") || []).forEach(fn => fn({ key: "Escape", preventDefault(){}, stopPropagation(){} }));
      const mmExpFailCleanOk = mmExpMidClean && mmExpDrawer.hidden === true;
      const r7TransportBarsRefreshedOk = trBeforeEmpty && trAfterFull && hwDfMidOk && hwDfRecOk && initHwMidOk && initHwRecOk && tempOmitPreservedOk && renSubReconciledOk && r9InitFailSearchOk && r9ProvisionalRollbackOk && r9RepeatFailFocusOk && r9StaleStationLiveLineOk && r10StaleBtnLiveResolveOk && r10KbRefreshPreservedOk && r10SlowInitKbPreservedOk && mmPanFaultCleanOk && mmResFaultCleanOk && mmRoFaultCleanOk && mmExpFailCleanOk;
      const r6RollbackNoLeakOk = Boolean(
        emThRollback.svg.querySelectorAll("path.re-region-path").length === 67 &&
        (emThRollback.stage.listeners.get("keydown")?.size || 0) === 1 &&
        (emThRollback.stage.listeners.get("mouseleave")?.size || 0) === 1 &&
        (emThRollback.svg.listeners.get("wheel")?.size || 0) === 1 &&
        Math.abs((emThRollback.win.__RE_STATE.tx - txBeforeTh) - (-42)) < 0.01 &&
        emPostFault.svg.querySelectorAll("path.re-region-path").length === 67 &&
        (emPostFault.winL.get("krx:themechange")?.size || 0) === 1 &&
        Math.abs((emPostFault.win.__RE_STATE.tx - txBeforePr) - (-42)) < 0.01 &&
        dfShowedRetry && dfAutoRecovered && r7TransportBarsRefreshedOk
      );
      // Initial mount with null river OR missing/empty bounds_seoul MUST show #re-map-retry-btn!
      const emInitBad = runEnv({
        fetch: async (u) => u.includes("capital_re.json") ? { ok: true, status: 200, json: async () => badReplacements[11] } : undefined,
      });
      const emInitNoSeoulB = runEnv({
        fetch: async (u) => u.includes("capital_re.json") ? { ok: true, status: 200, json: async () => badReplacements[3] } : undefined,
      });
      await new Promise(r => setTimeout(r, 20));
      const r6InitialBadShowsRetry = Boolean(emInitBad.doc.getElementById("re-map-retry-btn") && emInitNoSeoulB.doc.getElementById("re-map-retry-btn"));

      // P1-01B: (a) 지연 성공 구응답 역전 차단 + (b) 지연 실패(503) 구응답이 진행 중 신응답 promise를 초기화하지 않음!
      let resSlowA = null, p1bCalls = 0;
      const emP1B = runEnv({
        fetch: async (u) => {
          if (u.includes("capital_re.json")) {
            p1bCalls++;
            if (p1bCalls === 1) return { ok: true, status: 200, json: async () => histBaseGeo };
            if (p1bCalls === 2) return await new Promise(r => { resSlowA = () => r({ ok: true, status: 200, json: async () => histBaseGeo }); });
            return { ok: true, status: 200, json: async () => geoMain };
          }
          return undefined;
        },
      });
      await new Promise(r => setTimeout(r, 25));
      const pOpenA = emP1B.win.openReRegionDrawer("4113500000", null, null, null);
      await new Promise(r => setTimeout(r, 10));
      emP1B.win.closeReRegionDrawer();
      await emP1B.win.openReRegionDrawer("4113500000", null, null, null);
      const clipsB = emP1B.svg.querySelector("#re-land-clip").children.length;
      if (resSlowA) resSlowA();
      await pOpenA;
      await new Promise(r => setTimeout(r, 15));
      const clipsAfterLateA = emP1B.svg.querySelector("#re-land-clip").children.length;
      // Stale HTTP 503 failure resolving while newer request B is still in flight MUST NOT clear state.geoPromise!
      let rejOld503 = null, resNewB = null, p1bErrCalls = 0;
      const emP1BErr = runEnv({
        fetch: async (u) => {
          if (u.includes("capital_re.json")) {
            p1bErrCalls++;
            if (p1bErrCalls === 1) return { ok: true, status: 200, json: async () => histBaseGeo };
            if (p1bErrCalls === 2) return await new Promise(r => { rejOld503 = () => r({ ok: false, status: 503 }); });
            return await new Promise(r => { resNewB = () => r({ ok: true, status: 200, json: async () => geoMain }); });
          }
          return undefined;
        },
      });
      await new Promise(r => setTimeout(r, 25));
      const pErrA = emP1BErr.win.openReRegionDrawer("4113500000", null, null, null);
      await new Promise(r => setTimeout(r, 10));
      const pErrB = emP1BErr.win.openReRegionDrawer("4113500000", null, null, null);
      await new Promise(r => setTimeout(r, 10));
      const promBRef = emP1BErr.win.__RE_STATE.geoPromise;
      if (rejOld503) rejOld503();
      await pErrA;
      await new Promise(r => setTimeout(r, 10));
      const promStillAlive = Boolean(promBRef && emP1BErr.win.__RE_STATE.geoPromise === promBRef);
      if (resNewB) resNewB();
      await pErrB;
      const r5P101BNoStaleRollback = clipsB === expectedFullClips && clipsAfterLateA === expectedFullClips && promStillAlive && emP1BErr.svg.querySelector("#re-land-clip").children.length === expectedFullClips;

      // 매칭 매니페스트 자체교차 거부 변이 검출 (R7-P2-F): UTF-8 바이트 FNV-1a 일치 + 양의 면적 비대칭 8자 링 → ringHasProperSelfCrossing 제거 시 22동 통과로 즉시 검출!
      const fnv1aJs = (s) => {
        const bytes = Buffer.from(String(s), "utf8");
        let h = 0x811c9dc5;
        for (let i = 0; i < bytes.length; i++) {
          h ^= bytes[i];
          h = Math.imul(h, 0x01000193) >>> 0;
        }
        return (h >>> 0).toString(16).padStart(8, "0");
      };
      const crossDongs = JSON.parse(JSON.stringify(gyeonggiDongs));
      const bdCross = crossDongs.by_gu["4113500000"].find(x => x.name === "분당동");
      bdCross.polys[0] = [[127.115, 37.365], [127.135, 37.382], [127.135, 37.365], [127.120, 37.374], [127.115, 37.365]];
      const q5 = (v) => Math.floor(v * 100000 + 0.5);
      const crossGeoms = crossDongs.by_gu["4113500000"].map(dp => {
        const rsigs = dp.polys.map(rg => `${rg.length}:${fnv1aJs(rg.map(p => `${q5(p[0])},${q5(p[1])}`).join(";"))}`);
        return `${dp.code}:${dp.name}:${dp.polys.length}:${rsigs.join(",")}`;
      }).sort();
      const crossMatchingGeo = JSON.parse(JSON.stringify(geoMain));
      crossMatchingGeo.meta.dong_manifest["4113500000"].geom_hash = fnv1aJs(crossGeoms.join("|"));
      const emSelfCross = runEnv({
        fetch: async (u) => {
          if (u.includes("capital_re.json")) return { ok: true, status: 200, json: async () => crossMatchingGeo };
          if (u.includes("gyeonggi_dongs.json")) return { ok: true, status: 200, json: async () => crossDongs };
          return undefined;
        },
      });
      await new Promise(r => setTimeout(r, 25));
      await emSelfCross.win.openReRegionDrawer("4113500000", null, null, null);
      const r6MatchingManifestSelfCrossRejected = emSelfCross.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length === 0;

      // 서울(강남구 1168000000) 구버전 매니페스트 복구 + 개포2동 인접 정점 전치 변조 차단!
      let sCapCalls = 0;
      const emSeoulStale = runEnv({
        fetch: async (u) => {
          if (u.includes("capital_re.json")) { sCapCalls++; return { ok: true, status: 200, json: async () => (sCapCalls === 1 ? staleGeoOldGeomHash : geoMain) }; }
          return undefined;
        },
      });
      await new Promise(r => setTimeout(r, 25));
      const gnTrig = emSeoulStale.svg.querySelector('path[data-kb="1168000000"]');
      if (gnTrig) gnTrig.focus();
      await emSeoulStale.win.openReRegionDrawer("1168000000", null, null, gnTrig);
      const sBefore = emSeoulStale.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
      const sRbtn = emSeoulStale.doc.getElementById("re-dongs-retry-btn");
      if (sRbtn) { sRbtn.focus(); sRbtn.dispatch("click"); await new Promise(r => setTimeout(r, 35)); }
      const sAfter = emSeoulStale.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
      emSeoulStale.win.closeReRegionDrawer();
      const sRetLive = Boolean(emSeoulStale.doc.activeElement && emSeoulStale.doc.activeElement.isConnected && emSeoulStale.doc.activeElement.getAttribute("data-kb") === "1168000000");

      const badSeoul = JSON.parse(JSON.stringify(seoulDongs));
      const gp2Ring = badSeoul.by_gu["1168000000"].find(x => x.name === "개포2동").polys[0];
      const gpI = Math.max(2, Math.floor(gp2Ring.length / 3));
      const tmpGp = gp2Ring[gpI]; gp2Ring[gpI] = gp2Ring[gpI + 1]; gp2Ring[gpI + 1] = tmpGp;
      const emSeoulSwap = runEnv({
        fetch: async (u) => u.includes("seoul_dongs.json") ? { ok: true, status: 200, json: async () => badSeoul } : undefined,
      });
      await new Promise(r => setTimeout(r, 25));
      await emSeoulSwap.win.openReRegionDrawer("1168000000", null, null, null);
      const sSwapDongs = emSeoulSwap.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
      const r5SeoulStaleAndSwapOk = sBefore === 0 && Boolean(sRbtn) && sAfter === 22 && sRetLive && sSwapDongs === 0;

      // 지도 region path 및 landmark(광화문·CBD) 일반 복귀 + 조기 닫힘 인플라이트 강제 지오 갱신 포커스 보존(savedFocusKb + savedTriggerLm + savedFocusLm)!
      let resInFlightGeo = null, ifCalls = 0;
      const emFocusKeep = runEnv({
        fetch: async (u) => {
          if (u.includes("capital_re.json")) {
            ifCalls++;
            if (ifCalls === 1) return { ok: true, status: 200, json: async () => histBaseGeo };
            return await new Promise(r => { resInFlightGeo = () => r({ ok: true, status: 200, json: async () => geoMain }); });
          }
          return undefined;
        },
      });
      await new Promise(r => setTimeout(r, 25));
      const fkTrig = emFocusKeep.svg.querySelector('path[data-kb="4113500000"]');
      if (fkTrig) fkTrig.focus();
      const pFkOpen = emFocusKeep.win.openReRegionDrawer("4113500000", null, null, fkTrig);
      await new Promise(r => setTimeout(r, 10));
      emFocusKeep.win.closeReRegionDrawer();
      const focusedBeforeGeoResolve = emFocusKeep.doc.activeElement === fkTrig;
      if (resInFlightGeo) resInFlightGeo();
      await pFkOpen;
      await new Promise(r => setTimeout(r, 15));
      const fkAfterEl = emFocusKeep.doc.activeElement;
      const r5DirectRefreshKeepsRegionFocus = Boolean(
        focusedBeforeGeoResolve &&
        emFocusKeep.svg.querySelector("#re-land-clip").children.length === expectedFullClips &&
        fkAfterEl && fkAfterEl !== fkTrig && fkAfterEl.isConnected && fkAfterEl.getAttribute("data-kb") === "4113500000"
      );

      // Landmark ordinary return focus after refresh + early-close landmark refresh focus!
      let lmOrdCalls = 0;
      const emLmOrd = runEnv({
        fetch: async (u) => {
          if (u.includes("capital_re.json")) { lmOrdCalls++; return { ok: true, status: 200, json: async () => (lmOrdCalls === 1 ? histBaseGeo : geoMain) }; }
          return undefined;
        },
      });
      await new Promise(r => setTimeout(r, 25));
      emLmOrd.win.__RE_STATE.layers.landmarks = true;
      const lmOrdEl = emLmOrd.svg.querySelectorAll(".re-lm-group").find(el => (el.getAttribute("aria-label") || "").includes("광화문"));
      if (lmOrdEl) lmOrdEl.focus();
      await emLmOrd.win.openReRegionDrawer("1111000000", null, null, lmOrdEl);
      emLmOrd.win.closeReRegionDrawer();
      const lmOrdAfter = emLmOrd.doc.activeElement;
      const r6LmOrdinaryReturnOk = Boolean(lmOrdEl && lmOrdAfter && lmOrdAfter !== lmOrdEl && lmOrdAfter.isConnected && (lmOrdAfter.getAttribute("aria-label") || "").includes("광화문"));

      let resLmEarly = null, lmEarlyCalls = 0;
      const emLmEarly = runEnv({
        fetch: async (u) => {
          if (u.includes("capital_re.json")) {
            lmEarlyCalls++;
            if (lmEarlyCalls === 1) return { ok: true, status: 200, json: async () => histBaseGeo };
            return await new Promise(r => { resLmEarly = () => r({ ok: true, status: 200, json: async () => geoMain }); });
          }
          return undefined;
        },
      });
      await new Promise(r => setTimeout(r, 25));
      emLmEarly.win.__RE_STATE.layers.landmarks = true;
      const lmEarlyEl = emLmEarly.svg.querySelectorAll(".re-lm-group").find(el => (el.getAttribute("aria-label") || "").includes("광화문"));
      if (lmEarlyEl) lmEarlyEl.focus();
      const pLmEarly = emLmEarly.win.openReRegionDrawer("1111000000", null, null, lmEarlyEl);
      await new Promise(r => setTimeout(r, 10));
      emLmEarly.win.closeReRegionDrawer();
      const lmEarlyBefore = emLmEarly.doc.activeElement === lmEarlyEl;
      if (resLmEarly) resLmEarly();
      await pLmEarly;
      await new Promise(r => setTimeout(r, 15));
      const lmEarlyAfter = emLmEarly.doc.activeElement;
      const r6LmEarlyCloseOk = Boolean(lmEarlyBefore && lmEarlyAfter && lmEarlyAfter !== lmEarlyEl && lmEarlyAfter.isConnected && (lmEarlyAfter.getAttribute("aria-label") || "").includes("광화문"));

      const r5RefreshHardeningOk = r5P101AMalformedSafe && r6RollbackNoLeakOk && r6InitialBadShowsRetry && r5P101BNoStaleRollback && r6MatchingManifestSelfCrossRejected && r5SeoulStaleAndSwapOk && r5DirectRefreshKeepsRegionFocus && r6LmOrdinaryReturnOk && r6LmEarlyCloseOk;

      let unhandledAbortCount = 0;
      const onUnhandled = () => { unhandledAbortCount++; };
      process.on("unhandledRejection", onUnhandled);
      let abortCalls = 0, abortTriggered = false;
      const emAbort = runEnv({
        fetch: async (u, init) => {
          if (!u.includes("gyeonggi_dongs.json")) return undefined;
          abortCalls++;
          if (abortCalls === 1) return { ok: false, status: 503 };
          return await new Promise((_, reject) => {
            if (init && init.signal) {
              init.signal.addEventListener("abort", () => {
                abortTriggered = true;
                const e = new Error("Aborted"); e.name = "AbortError";
                reject(e);
              });
            }
          });
        },
      });
      await new Promise(r => setTimeout(r, 25));
      await emAbort.win.openReRegionDrawer("4113500000", null, null, null);
      const abBtn = emAbort.doc.getElementById("re-dongs-retry-btn");
      if (abBtn) { abBtn.focus(); abBtn.dispatch("click"); }
      await new Promise(r => setTimeout(r, 10));
      emAbort.win.closeReRegionDrawer();
      await new Promise(r => setTimeout(r, 25));
      process.removeListener("unhandledRejection", onUnhandled);
      const p205AbortClean = Boolean(abBtn && abortTriggered && unhandledAbortCount === 0);

      // P1-02 + P2-05 (Round 5+6+7): 360px 광운대역→광주시(258x172) + 32px 기본글꼴+큰글자(443px 높이) maxHeight<=418px 클램핑!
      e360.si.value = "광운대역"; e360.si.dispatch("input");
      const kwOpt = e360.sr.querySelector('[role="option"]');
      if (kwOpt) kwOpt.dispatch("click");
      const gjPath = e360.svg.querySelector('path[data-kb="4161000000"]');
      e360.tip._tipW = 258; e360.tip._tipH = 172;
      if (gjPath) gjPath.dispatch("focus");
      const tipTop360 = parseFloat(e360.tip.style.top || "999");
      const tipLeft360 = parseFloat(e360.tip.style.left || "999");
      const tipClampedInStage360 = !e360.tip.hidden && e360.tip.innerHTML.includes("광주시") && tipTop360 >= 6 && (tipTop360 + 172) <= 430 - 5.5 && tipLeft360 >= 6 && (tipLeft360 + 258) <= 334 - 5.5;
      // P2-05 + P2-04 (Round 8): 단일 .re-map-tooltip { ... } 블록 내부에서만 max-height/overflow-y/box-sizing 엄격 검증(타 규칙 교차 탐색 차단)!
      const swPath = e360.svg.querySelector('path[data-kb="4111300000"]');
      e360.tip._tipW = 258; e360.tip._tipH = 443;
      if (swPath) swPath.dispatch("focus");
      const p205MaxH = parseFloat(e360.tip.style.maxHeight || "999");
      const p205Top = parseFloat(e360.tip.style.top || "999");
      const tipRuleMatch = cssSrc.match(/(?:^|\n)\.re-map-tooltip\s*\{([^}]*)\}/);
      const tipRuleBody = tipRuleMatch ? tipRuleMatch[1] : "";
      const p205CssScroll = /max-height\s*:\s*calc\(100%\s*-\s*12px\)/.test(tipRuleBody) && /overflow-y\s*:\s*auto/.test(tipRuleBody) && /box-sizing\s*:\s*border-box/.test(tipRuleBody);
      const p205OverflowGuarded = !e360.tip.hidden && p205MaxH <= 418 && p205Top >= 6 && (p205Top + p205MaxH) <= 430 - 5.5 && p205CssScroll;
      e360.tip._tipW = 224; e360.tip._tipH = 112;

      // 6) P2-09 + P2-B + P2-03 + P2-01 + P1-04(동 경계 재시도 포커스 복구): 모든 손상(면적 0·십진 1e-7/1e-6·원점이동 경계 퇴화 폴리곤 포함) 비캐시 + cache:"reload" 검증!
      const p209Ok = {};
      let p104DongRetryFocus = true;
      for (const mode of ["503", "emptyObj", "missingGu", "corruptObj", "corruptNull", "corruptCoordNull", "corruptCoordEmpty", "corruptCoordFalse", "corruptZeroArea", "corruptExact1e7", "corruptExact1e6", "corruptOriginShift"]) {
        let calls = 0, sawReload = false;
        const em = runEnv({
          fetch: async (u, init) => {
            if (!u.includes("seoul_dongs.json")) return undefined;
            calls++;
            if (calls === 2 && init && init.cache === "reload") sawReload = true;
            if (calls === 1) {
              if (mode === "503") return { ok: false, status: 503 };
              if (mode === "emptyObj") return { ok: true, status: 200, json: async () => ({ by_gu: {} }) };
              if (mode === "corruptObj") return { ok: true, status: 200, json: async () => ({ by_gu: { "1168000000": [{}] } }) };
              if (mode === "corruptNull") return { ok: true, status: 200, json: async () => ({ by_gu: { "1168000000": [null] } }) };
              if (mode === "corruptCoordNull") return { ok: true, status: 200, json: async () => ({ by_gu: { "1168000000": [{ name: "역삼1동", polys: [[[null, 37.5], [127.03, 37.5], [127.04, 37.51]]] }] } }) };
              if (mode === "corruptCoordEmpty") return { ok: true, status: 200, json: async () => ({ by_gu: { "1168000000": [{ name: "역삼1동", polys: [[["", 37.5], [127.03, 37.5], [127.04, 37.51]]] }] } }) };
              if (mode === "corruptCoordFalse") return { ok: true, status: 200, json: async () => ({ by_gu: { "1168000000": [{ name: "역삼1동", polys: [[[false, 37.5], [127.03, 37.5], [127.04, 37.51]]] }] } }) };
              if (mode === "corruptZeroArea") return { ok: true, status: 200, json: async () => ({ by_gu: { "1168000000": [{ name: "역삼1동", polys: [[[127.03, 37.5], [127.03, 37.5], [127.03, 37.5], [127.03, 37.5]]] }] } }) };
              if (mode === "corruptExact1e7") return { ok: true, status: 200, json: async () => ({ by_gu: { "1168000000": [{ name: "역삼1동", polys: [[[127, 37.5], [127.001, 37.5], [127.001, 37.5001], [127, 37.5001], [127, 37.5]]] }] } }) };
              if (mode === "corruptExact1e6") return { ok: true, status: 200, json: async () => ({ by_gu: { "1168000000": [{ name: "역삼1동", polys: [[[127, 37.5], [127.001, 37.5], [127.001, 37.501], [127, 37.501], [127, 37.5]]] }] } }) };
              if (mode === "corruptOriginShift") return { ok: true, status: 200, json: async () => ({ by_gu: { "1168000000": [{ name: "역삼1동", polys: [[[127.013, 37.517], [127.014, 37.517], [127.014, 37.5180000005], [127.013, 37.5180000005], [127.013, 37.517]]] }] } }) };
              return { ok: true, status: 200, json: async () => ({ by_gu: { "1111000000": [{ name: "사직동", polys: [] }] } }) };
            }
            return { ok: true, status: 200, json: async () => seoulDongs };
          },
        });
        await new Promise(r => setTimeout(r, 25));
        await em.win.openReRegionDrawer("1168000000", null, null, null);
        const before = em.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
        const rbtn = em.doc.getElementById("re-dongs-retry-btn");
        if (rbtn) { rbtn.focus(); rbtn.dispatch("click"); await new Promise(r => setTimeout(r, 25)); }
        const aeAfterDongsRetry = em.doc.activeElement;
        const mmNow = em.doc.getElementById("re-drawer-minimap");
        if (!(rbtn && aeAfterDongsRetry && aeAfterDongsRetry !== rbtn && aeAfterDongsRetry.isConnected && mmNow && mmNow.contains(aeAfterDongsRetry))) {
          p104DongRetryFocus = false;
        }
        const afterRetry = mmNow.querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
        const dTabs = em.doc.getElementById("re-drawer-dong-tabs").querySelectorAll(".re-dong-tab");
        const realDongTab = dTabs.find(b => (b.getAttribute("data-dong") || "").length > 0);
        const tabFound = Boolean(realDongTab);
        if (realDongTab) realDongTab.dispatch("click");
        const selectedChanged = em.win.__RE_STATE.selectedDongName === (realDongTab ? realDongTab.getAttribute("data-dong") : "__FAIL__");
        const afterTab = em.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
        p209Ok[mode] = (calls === 2 && sawReload && before === 0 && afterRetry === 22 && tabFound && selectedChanged && afterTab === 22);
      }

      // P2-01 (Round 6+7+8): 정상 구(강남구) + 미세 면적(9.9995e-10 deg², 부동소수점 오차 취약) 퇴화 폴리곤 구(서초구) 혼합 응답 차단 + 복구!
      let mixedCalls = 0, mixedReloadSeen = false;
      const emMix = runEnv({
        fetch: async (u, init) => {
          if (!u.includes("seoul_dongs.json")) return undefined;
          mixedCalls++;
          if (mixedCalls >= 2 && init && init.cache === "reload") mixedReloadSeen = true;
          if (mixedCalls <= 2) {
            return {
              ok: true, status: 200,
              json: async () => ({
                by_gu: {
                  "1168000000": seoulDongs.by_gu["1168000000"],
                  "1165000000": [{ name: "방배4동", polys: [[[126.99, 37.49], [126.99 + 5e-5, 37.49], [126.99 + 5e-5, 37.49 + 5e-5], [126.99, 37.49 + 5e-5], [126.99, 37.49]]] }],
                },
              }),
            };
          }
          return { ok: true, status: 200, json: async () => seoulDongs };
        },
      });
      await new Promise(r => setTimeout(r, 25));
      await emMix.win.openReRegionDrawer("1168000000", null, null, null);
      const mixGnOk = emMix.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length === 22;
      const mixScNotCached = !(emMix.win.__RE_STATE.seoulDongs && emMix.win.__RE_STATE.seoulDongs["1165000000"]);
      await emMix.win.openReRegionDrawer("1165000000", null, null, null);
      const mixScBefore = emMix.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
      const mixRetryBtn = emMix.doc.getElementById("re-dongs-retry-btn");
      if (mixRetryBtn) { mixRetryBtn.dispatch("click"); await new Promise(r => setTimeout(r, 25)); }
      const mixScAfter = emMix.doc.getElementById("re-drawer-minimap").querySelectorAll("path.re-dong-poly[data-admin-dong]").length;
      const p201MixedClean = Boolean(mixGnOk && mixScNotCached && mixScBefore === 0 && mixRetryBtn && mixedCalls === 3 && mixedReloadSeen && mixScAfter === 18);

      // P1-04 (Round 8): 동 경계 재시도 대기 중 다른 컨트롤(#re-drawer-close)로 포커스를 옮겼을 때 성공·재실패 모두 포커스 탈취 0건!
      let resolveDongDelay = null, dongDelayCalls = 0;
      const emDongH = runEnv({
        fetch: async (u) => {
          if (!u.includes("seoul_dongs.json")) return undefined;
          dongDelayCalls++;
          if (dongDelayCalls === 1) return { ok: false, status: 503 };
          await new Promise(r => { resolveDongDelay = r; });
          return { ok: true, status: 200, json: async () => seoulDongs };
        },
      });
      await new Promise(r => setTimeout(r, 25));
      await emDongH.win.openReRegionDrawer("1168000000", null, null, null);
      const dHBtn = emDongH.doc.getElementById("re-dongs-retry-btn");
      const dHClose = emDongH.doc.getElementById("re-drawer-close");
      if (dHBtn) { dHBtn.focus(); dHBtn.dispatch("click"); }
      await new Promise(r => setTimeout(r, 10));
      if (dHClose) dHClose.focus();
      if (resolveDongDelay) resolveDongDelay();
      await new Promise(r => setTimeout(r, 25));
      const p104DongNoHijack = Boolean(dHBtn && dHClose && emDongH.doc.activeElement === dHClose);

      // P1-04 + P2 (Round 9+10): 동 경계 재시도 대기 중 드로어 내부 교체 대상 6종(컨테이너·마지막핀·확대버튼·크게보기버튼·마지막단지버튼·마지막단지링크) 이동 후 성공 응답 시 정확 복구(첫 요소 오복귀 차단)!
      const p104DongSubTargets = {};
      for (const tgtKind of ["mmBox", "pin", "zoomBtn", "expandBtn", "cardBtn", "cardLink"]) {
        let resSub = null, subCalls = 0;
        const emSub = runEnv({
          fetch: async (u) => {
            if (!u.includes("seoul_dongs.json")) return undefined;
            subCalls++;
            if (subCalls === 1) return { ok: false, status: 503 };
            await new Promise(r => { resSub = r; });
            return { ok: true, status: 200, json: async () => seoulDongs };
          },
        });
        await new Promise(r => setTimeout(r, 25));
        await emSub.win.openReRegionDrawer("1168000000", null, null, null);
        const rSubBtn = emSub.doc.getElementById("re-dongs-retry-btn");
        if (rSubBtn) { rSubBtn.focus(); rSubBtn.dispatch("click"); }
        await new Promise(r => setTimeout(r, 10));
        const mmBefore = emSub.doc.getElementById("re-drawer-minimap");
        const cardsBefore = emSub.doc.getElementById("re-drawer-complex-cards");
        let movedEl = null, expectedVal = null;
        if (tgtKind === "mmBox") {
          movedEl = mmBefore;
          expectedVal = "re-drawer-minimap";
        } else if (tgtKind === "pin") {
          const allPins = mmBefore.querySelectorAll("[data-pin-complex]");
          movedEl = allPins.length >= 2 ? allPins[allPins.length - 1] : null;
          expectedVal = movedEl ? movedEl.getAttribute("data-pin-complex") : null;
        } else if (tgtKind === "zoomBtn") {
          movedEl = mmBefore.querySelector('[aria-label="동 지도 기본 크기"]');
          expectedVal = "동 지도 기본 크기";
        } else if (tgtKind === "expandBtn") {
          movedEl = mmBefore.querySelector(".re-mm-expand-btn");
          expectedVal = "re-mm-expand-btn";
        } else if (tgtKind === "cardBtn") {
          const allCardBtns = cardsBefore.querySelectorAll(".re-complex-pick-btn");
          movedEl = allCardBtns.length >= 2 ? allCardBtns[allCardBtns.length - 1] : null;
          expectedVal = movedEl && movedEl.closest("[data-complex-name]") ? movedEl.closest("[data-complex-name]").getAttribute("data-complex-name") : null;
        } else if (tgtKind === "cardLink") {
          const allCardLinks = cardsBefore.querySelectorAll("a[data-ext-link]");
          movedEl = allCardLinks.length >= 2 ? allCardLinks[allCardLinks.length - 1] : null;
          expectedVal = movedEl ? movedEl.getAttribute("href") : null;
        }
        if (movedEl) movedEl.focus();
        if (resSub) resSub();
        await new Promise(r => setTimeout(r, 25));
        const aeAfter = emSub.doc.activeElement;
        const mmAfter = emSub.doc.getElementById("re-drawer-minimap");
        const cardsAfter = emSub.doc.getElementById("re-drawer-complex-cards");
        const dongCountAfter = mmAfter ? mmAfter.querySelectorAll("path.re-dong-poly[data-admin-dong]").length : 0;
        let matched = false;
        if (movedEl && aeAfter && aeAfter !== emSub.doc.body && aeAfter.isConnected && dongCountAfter === 22) {
          if (tgtKind === "mmBox") matched = aeAfter === mmAfter;
          else if (tgtKind === "pin") matched = aeAfter !== movedEl && mmAfter.contains(aeAfter) && aeAfter.getAttribute("data-pin-complex") === expectedVal;
          else if (tgtKind === "zoomBtn") matched = aeAfter !== movedEl && mmAfter.contains(aeAfter) && aeAfter.getAttribute("aria-label") === expectedVal;
          else if (tgtKind === "expandBtn") matched = aeAfter !== movedEl && mmAfter.contains(aeAfter) && aeAfter.classList.contains(expectedVal);
          else if (tgtKind === "cardBtn") matched = aeAfter !== movedEl && cardsAfter.contains(aeAfter) && aeAfter.classList.contains("re-complex-pick-btn") && aeAfter.closest("[data-complex-name]")?.getAttribute("data-complex-name") === expectedVal;
          else if (tgtKind === "cardLink") matched = aeAfter !== movedEl && cardsAfter.contains(aeAfter) && aeAfter.getAttribute("href") === expectedVal;
        }
        p104DongSubTargets[tgtKind] = matched;
      }

      // P1-04 + P2-04 (Round 9): 동 경계 재시도 재실패 시 버튼 유지→재포커스, 타 컨트롤(#re-drawer-close) 이동→포커스 탈취 0건!
      let resDongRf1 = null, dRf1Calls = 0;
      const emDongRf1 = runEnv({
        fetch: async (u) => {
          if (!u.includes("seoul_dongs.json")) return undefined;
          dRf1Calls++;
          if (dRf1Calls === 1) return { ok: false, status: 503 };
          await new Promise(r => { resDongRf1 = r; });
          return { ok: false, status: 503 };
        },
      });
      await new Promise(r => setTimeout(r, 25));
      await emDongRf1.win.openReRegionDrawer("1168000000", null, null, null);
      const dRfBtn1 = emDongRf1.doc.getElementById("re-dongs-retry-btn");
      if (dRfBtn1) { dRfBtn1.focus(); dRfBtn1.dispatch("click"); }
      await new Promise(r => setTimeout(r, 10));
      emDongRf1.doc.activeElement = emDongRf1.doc.body;
      if (resDongRf1) resDongRf1();
      await new Promise(r => setTimeout(r, 25));
      const p104DongRefailStay = Boolean(dRfBtn1 && !dRfBtn1.disabled && emDongRf1.doc.activeElement === dRfBtn1);

      let resDongRf2 = null, dRf2Calls = 0;
      const emDongRf2 = runEnv({
        fetch: async (u) => {
          if (!u.includes("seoul_dongs.json")) return undefined;
          dRf2Calls++;
          if (dRf2Calls === 1) return { ok: false, status: 503 };
          await new Promise(r => { resDongRf2 = r; });
          return { ok: false, status: 503 };
        },
      });
      await new Promise(r => setTimeout(r, 25));
      await emDongRf2.win.openReRegionDrawer("1168000000", null, null, null);
      const dRfBtn2 = emDongRf2.doc.getElementById("re-dongs-retry-btn");
      const dRfClose2 = emDongRf2.doc.getElementById("re-drawer-close");
      if (dRfBtn2) { dRfBtn2.focus(); dRfBtn2.dispatch("click"); }
      await new Promise(r => setTimeout(r, 10));
      if (dRfClose2) dRfClose2.focus();
      if (resDongRf2) resDongRf2();
      await new Promise(r => setTimeout(r, 25));
      const p104DongRefailNoHijack = Boolean(dRfBtn2 && dRfClose2 && !dRfBtn2.disabled && emDongRf2.doc.activeElement === dRfClose2);

      // 7) P2-14: initial SSR click while regions.json is pending (both orders -> 1 idx, 1 det, 0 errors!)
      const p214Ok = {};
      for (const ord of ["indexFirst", "detailFirst"]) {
        let idxC = 0, detC = 0, resIdx, resDet;
        const pi = new Promise(r => { resIdx = r; }), pd = new Promise(r => { resDet = r; });
        const er = runEnv({
          fetch: async (u) => {
            if (u.includes("/api/re/regions.json")) { idxC++; await pi; return { ok: true, status: 200, json: async () => regionsIdx }; }
            const dm = u.match(/\/api\/re\/details\/(\d\d)\.json/);
            if (dm) { detC++; await pd; return { ok: true, status: 200, json: async () => detailsByBkt[dm[1]] }; }
            return undefined;
          },
        });
        const op = er.win.openReRegionDrawer("1168000000", null, null, null);
        await new Promise(r => setTimeout(r, 10));
        if (ord === "indexFirst") { resIdx(); await new Promise(r => setTimeout(r, 10)); resDet(); }
        else { resDet(); await new Promise(r => setTimeout(r, 10)); resIdx(); }
        await op;
        p214Ok[ord] = (idxC === 1 && detC === 1 && !er.doc.getElementById("re-drawer-retry"));
      }

      // 8) P2-C 실동작 검증: 실제 app.js 라이트박스 Tab 순환·스크롤·확대 + 실제 re_desk.js 스크리너 67/67 aria-label & 모바일 tabindex!
      let lbTabOk = false, lbScrollOk = false, lbZoomOk = false, lbEscOk = false;
      {
        const lbL = new Map();
        const mk = (t, id="") => {
          const o = {
            tagName: t, id, attrs: id ? { id } : {}, children: [], parentNode: null, hidden: false,
            style: {}, textContent: "", naturalWidth: 832, scrollTop: 0, scrollLeft: 0, scrollHeight: 1600,
            listeners: new Map(), _c: new Set(),
            classList: { toggle(k, f){ const on = f === undefined ? !o._c.has(k) : Boolean(f); on ? o._c.add(k) : o._c.delete(k); return on; }, contains: k => o._c.has(k) },
            setAttribute(k, v){ o.attrs[k] = String(v); }, getAttribute(k){ return k in o.attrs ? o.attrs[k] : null; },
            hasAttribute(k){ return k in o.attrs; }, removeAttribute(k){ delete o.attrs[k]; },
            appendChild(c){ c.parentNode = o; o.children.push(c); return c; },
            addEventListener(ev, fn){ if (!o.listeners.has(ev)) o.listeners.set(ev, new Set()); o.listeners.get(ev).add(fn); },
            dispatch(ev, e={}){ e.target=e.target||o; e.preventDefault=e.preventDefault||(()=>{}); e.stopPropagation=e.stopPropagation||(()=>{}); e.stopImmediatePropagation=e.stopImmediatePropagation||(()=>{}); for(const f of o.listeners.get(ev)||[]) f(e); },
            focus(){ lbDoc.activeElement = o; },
            scrollBy(dx, dy){ o.scrollLeft=Math.max(0,o.scrollLeft+dx); o.scrollTop=Math.max(0,o.scrollTop+dy); },
            querySelector(s){ return o.querySelectorAll(s)[0] || null; },
            querySelectorAll(s){
              const res = [];
              const walk = (n) => {
                for (const c of n.children) {
                  if (s === ".lb-zoom-lbl" && c._c.has("lb-zoom-lbl")) res.push(c);
                  else if (s.includes("button:not([disabled])") && (c.tagName === "button" || c.getAttribute("tabindex") === "0")) res.push(c);
                  walk(c);
                }
              };
              walk(o); return res;
            },
          };
          return o;
        };
        const lbRoot = mk("html"), lbBody = mk("body"); lbRoot.appendChild(lbBody);
        const lb = mk("div", "lightbox"); lb.hidden = true;
        const lbZoom = mk("button", "lightbox-zoom"); const lbZoomLbl = mk("span"); lbZoomLbl._c.add("lb-zoom-lbl"); lbZoomLbl.textContent = "확대 보기"; lbZoom.appendChild(lbZoomLbl);
        const lbClose = mk("button", "lightbox-close");
        const lbStage = mk("div", "lightbox-stage"); lbStage.setAttribute("tabindex", "0");
        const lbImg = mk("img", "lightbox-img"); lbStage.appendChild(lbImg);
        const lbDesc = mk("div", "lightbox-desc");
        lb.appendChild(lbZoom); lb.appendChild(lbClose); lb.appendChild(lbStage); lb.appendChild(lbDesc);
        // Round 10 (P2-04): 실제 렌더링된 /re/comic/2026-12-21/ HTML에서 <img>(data-lightbox·alt·aria-describedby)와 #re-comic-transcript를 그대로 파싱해 app.js 라이트박스 실결합 검증!
        const c21Raw = fs.readFileSync(process.env.RE_COMIC_21_HTML, "utf8");
        const unescHtml = (s) => String(s || "").replace(/&#39;/g, "'").replace(/&quot;/g, '"').replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&amp;/g, "&");
        const imgTagM = c21Raw.match(/<img\b[^>]*class="comic-sheet-img"[^>]*>/);
        const trTagM = c21Raw.match(/<details\b[^>]*id="re-comic-transcript"[^>]*>([\s\S]*?)<\/details>/);
        const comicDesc = mk("details", "re-comic-transcript");
        comicDesc.textContent = trTagM ? unescHtml(trTagM[1].replace(/<[^>]+>/g, " ").replace(/\s+/g, " ").trim()) : "";
        const comicImg = mk("img");
        if (imgTagM) {
          const tStr = imgTagM[0];
          const srcM = tStr.match(/\bsrc="([^"]*)"/);
          const altM = tStr.match(/\balt="([^"]*)"/);
          const clsM = tStr.match(/\bclass="([^"]*)"/);
          const descM = tStr.match(/\baria-describedby="([^"]*)"/);
          if (srcM) comicImg.src = unescHtml(srcM[1]);
          if (altM) comicImg.alt = unescHtml(altM[1]);
          if (clsM) clsM[1].split(/\s+/).filter(Boolean).forEach(c => comicImg._c.add(c));
          if (descM) comicImg.setAttribute("aria-describedby", unescHtml(descM[1]));
          if (/\bdata-lightbox\b/.test(tStr)) comicImg.setAttribute("data-lightbox", "");
        }
        lbBody.appendChild(comicImg); lbBody.appendChild(comicDesc); lbBody.appendChild(lb);
        const lbMatchImg = (sel) => sel.split(",").some((p) => {
          p = p.trim();
          if (p === ".zoomable-comic") return comicImg._c.has("zoomable-comic");
          if (p === "[data-lightbox]") return comicImg.hasAttribute("data-lightbox");
          return false;
        });
        const lbDoc = {
          readyState: "complete", documentElement: lbRoot, body: lbBody, activeElement: lbBody,
          getElementById: id => [lb, lbZoom, lbClose, lbStage, lbImg, lbDesc, comicDesc].find(x => x.id === id) || null,
          querySelectorAll: s => lbMatchImg(s) ? [comicImg] : [],
          querySelector: () => null,
          addEventListener: (t, f) => { if (!lbL.has(t)) lbL.set(t, new Set()); lbL.get(t).add(f); },
        };
        const lbWin = { innerWidth: 1366, location: { pathname: "/re/comic/2026-12-21/", search: "", hash: "" }, addEventListener(){}, matchMedia: () => ({ matches: false, addEventListener(){} }), requestAnimationFrame: fn => fn() };
        vm.runInNewContext(appSrc, { window: lbWin, document: lbDoc, console, localStorage: { getItem(){ return null; }, setItem(){} }, sessionStorage: { getItem(){ return null; }, setItem(){} }, navigator: { userAgent: "" }, fetch: async()=>({ok:false}), setTimeout, clearTimeout, URLSearchParams, CustomEvent: class {}, Array, Object, Number, String, Math, Boolean, Set, Map, Date });
        for (const f of lbL.get("DOMContentLoaded") || []) f();
        const comicKws = ["4억대", "강남 20.2억", "강북", "강북 낮음", "서울 중간", "강남 높음", "비교", "막대그래프", "16.42억", "COFIX 3.74%", "기준금리 3.25%", "현금 4억", "연봉 1억", "5.8억", "9.5억", "노원", "도봉", "김포", "파주", "지하철 20분"];
        const checkLbOpenState = () => !lb.hidden && lbImg.getAttribute("aria-describedby") === "lightbox-desc" && comicKws.every(k => String(lbImg.alt || "").includes(k) && String(lbDesc.textContent || "").includes(k));
        const fireDocKey = (key, extra={}) => { const ev = { key, preventDefault(){}, stopImmediatePropagation(){}, ...extra }; for (const f of lbL.get("keydown") || []) f(ev); };
        // Round 12 (P2-04): Enter·Space·click 각각 직전 lbImg.alt="" 초기화로 최초 열기 alt 할당 누락(coldSpaceAlt·coldClickAlt) 100% 차단!
        lbImg.alt = "";
        comicImg.dispatch("keydown", { key: "Enter" });
        const lbEnterOk = checkLbOpenState();
        fireDocKey("Escape");
        const lbEnterEscOk = lb.hidden && lbImg.getAttribute("aria-describedby") === null && lbDesc.textContent === "";
        lbImg.alt = "";
        comicImg.dispatch("keydown", { key: " " });
        const lbSpaceOk = checkLbOpenState();
        fireDocKey("Escape");
        const lbSpaceEscOk = lb.hidden && lbImg.getAttribute("aria-describedby") === null && lbDesc.textContent === "";
        lbImg.alt = "";
        comicImg.dispatch("click");
        const lbClickColdOk = checkLbOpenState();
        const visited = [lbDoc.activeElement.id];
        fireDocKey("Tab"); visited.push(lbDoc.activeElement.id);
        fireDocKey("Tab"); visited.push(lbDoc.activeElement.id);
        fireDocKey("Tab"); visited.push(lbDoc.activeElement.id);
        lbTabOk = lbEnterOk && lbEnterEscOk && lbSpaceOk && lbSpaceEscOk && lbClickColdOk && visited.includes("lightbox-stage") && visited.includes("lightbox-zoom") && visited.includes("lightbox-close");
        lbZoom.dispatch("click");
        const w832 = parseInt(lbImg.style.width, 10);
        const lblAfter = lbZoomLbl.textContent;
        lbImg.naturalWidth = 1728;
        lbZoom.dispatch("click"); lbZoom.dispatch("click");
        const w1728 = parseInt(lbImg.style.width, 10);
        lbZoomOk = (w832 > 1040 && w1728 >= 1728 && lblAfter === "화면 맞춤" && lbZoom.getAttribute("aria-label") === null);
        fireDocKey("ArrowDown"); fireDocKey("PageDown");
        lbScrollOk = lbStage.scrollTop >= 440 && checkLbOpenState();
        fireDocKey("Escape");
        lbEscOk = lb.hidden && lbDoc.activeElement === comicImg && lbImg.getAttribute("aria-describedby") === null && lbDesc.textContent === "";
      }

      // 실제 re_desk.js 스크리너 VM 실행: 67/67 aria-label + 모바일/데스크톱 리사이즈 6정렬 버튼 tabindex 실동작 검증!
      const scrRowsHtml = await (async () => {
        const sWinL = new Map();
        const mkEl = (tag, id = "") => {
          const e = {
            tagName: tag, id, attrs: id ? { id } : {}, children: [], parentNode: null, value: "", hidden: false,
            textContent: "", innerHTML: "", listeners: new Map(), _c: new Set(),
            classList: { toggle(k, f){ const on = f === undefined ? !e._c.has(k) : Boolean(f); on ? e._c.add(k) : e._c.delete(k); return on; }, contains: k => e._c.has(k) },
            contains(o){ let c = o; while (c) { if (c === e) return true; c = c.parentNode; } return false; },
            dispatch(t, ev={}){ ev.target=ev.target||e; for(const f of e.listeners.get(t)||[]) f(ev); },
            setAttribute(k, v){ e.attrs[k] = String(v); }, getAttribute(k){ return k in e.attrs ? e.attrs[k] : null; },
            removeAttribute(k){ delete e.attrs[k]; },
            appendChild(c){ c.parentNode = e; e.children.push(c); return c; },
            addEventListener(t, f){ if (!e.listeners.has(t)) e.listeners.set(t, new Set()); e.listeners.get(t).add(f); },
            querySelector(s){ return e.querySelectorAll(s)[0] || null; },
            querySelectorAll(s){
              const out = [];
              const w = (n) => {
                for (const c of n.children) {
                  if (s === "th" && c.tagName === "th") out.push(c);
                  else if ((s === "[data-sort-col]" || s === "thead [data-sort-col]") && "data-sort-col" in c.attrs) out.push(c);
                  else if (s === ".re-sort-ic" && c._c.has("re-sort-ic")) out.push(c);
                  w(c);
                }
              };
              w(e); return out;
            },
          };
          return e;
        };
        const tbody = mkEl("tbody", "re-screener-tbody");
        const countEl = mkEl("span", "re-screener-count");
        const tableEl = mkEl("table", "re-screener-table");
        const sortEl = mkEl("select", "re-f-sort"); sortEl.value = "wow_desc";
        const qEl = mkEl("input", "re-f-q");
        const resetBtn = mkEl("button", "re-scr-reset"); resetBtn.hidden = true;
        const moreBtn = mkEl("button", "re-scr-more-toggle");
        const advBox = mkEl("div", "re-scr-adv-filters");
        const advIds = ["re-f-sido", "re-f-zone", "re-f-reg", "re-f-max-price", "re-f-min-jr", "re-f-max-gbd", "re-f-trend"];
        const advEls = advIds.map(id => { const el = mkEl("select", id); advBox.appendChild(el); return el; });
        const thead = mkEl("thead");
        const sortBtns = ["signal", "price", "jr", "gap", "wow", "y1", "dd2y", "gbd"].map(col => {
          const th = mkEl("th"), b = mkEl("button");
          b.setAttribute("data-sort-col", col);
          th.appendChild(b); thead.appendChild(th); return b;
        });
        tableEl.appendChild(thead); tableEl.appendChild(tbody);
        const byId = {
          "re-screener-tbody": tbody, "re-screener-count": countEl, "re-screener-table": tableEl,
          "re-f-sort": sortEl, "re-f-q": qEl, "re-scr-reset": resetBtn,
          "re-scr-more-toggle": moreBtn, "re-scr-adv-filters": advBox,
        };
        advEls.forEach(el => { byId[el.id] = el; });
        const sDoc = {
          readyState: "complete", body: mkEl("body"), activeElement: null,
          getElementById: id => byId[id] || null,
          querySelector: s => (s === "#re-screener-tbody" ? tbody : null),
          querySelectorAll: () => [],
          addEventListener(){},
        };
        [...sortBtns, sortEl, qEl, resetBtn, moreBtn, ...advEls].forEach(el => { el.focus = () => { sDoc.activeElement = el; }; });
        sDoc.body.setAttribute("data-static-build", "1");
        tbody.closest = (s) => (s === "table" ? tableEl : null);
        const sWin = {
          innerWidth: 360,
          __RE_STATE: { regionsList: regionsIdx.items, regionsReady: true },
          addEventListener: (t, f) => { if (!sWinL.has(t)) sWinL.set(t, new Set()); sWinL.get(t).add(f); },
          matchMedia: () => ({ matches: sWin.innerWidth <= 640, addEventListener(){} }),
        };
        vm.runInNewContext(deskSrc, {
          window: sWin, document: sDoc, console, fetch: async () => ({ ok: true, status: 200, json: async () => regionsIdx }),
          localStorage: { getItem(){ return null; }, setItem(){} }, URLSearchParams, CustomEvent: class {},
          setTimeout, clearTimeout, Array, Object, Number, String, Math, Boolean, Set, Map, Date,
        });
        await new Promise(r => setTimeout(r, 30));
        const mob360 = sortBtns.every(b => b.getAttribute("tabindex") === "-1");
        sWin.innerWidth = 640; (sWinL.get("resize") || []).forEach(f => f());
        const mob640 = sortBtns.every(b => b.getAttribute("tabindex") === "-1");
        sWin.innerWidth = 641; (sWinL.get("resize") || []).forEach(f => f());
        const desk641 = sortBtns.every(b => b.getAttribute("tabindex") === null);
        // P1-03 (Round 5+6 전수): 6개 정렬 버튼 전부 + 7개 세부 필터 전부(641→640px) + 토글 버튼(640→641px) + 초기화 버튼 자기숨김(→#re-f-q) 포커스 이전 검증!
        let all6SortMigrated = true;
        for (const sb of sortBtns) {
          sWin.innerWidth = 641; (sWinL.get("resize") || []).forEach(f => f());
          sb.focus();
          sWin.innerWidth = 640; (sWinL.get("resize") || []).forEach(f => f());
          if (sDoc.activeElement !== sortEl || sb.getAttribute("tabindex") !== "-1") all6SortMigrated = false;
        }
        let all7AdvMigrated = true;
        for (const af of advEls) {
          sWin.innerWidth = 641; (sWinL.get("resize") || []).forEach(f => f());
          af.focus();
          sWin.innerWidth = 640; (sWinL.get("resize") || []).forEach(f => f());
          if (sDoc.activeElement !== moreBtn) all7AdvMigrated = false;
        }
        sWin.innerWidth = 640; (sWinL.get("resize") || []).forEach(f => f());
        moreBtn.focus();
        sWin.innerWidth = 641; (sWinL.get("resize") || []).forEach(f => f());
        const moreMigratedOnDesktop = sDoc.activeElement === advEls[0];
        advEls[0].value = "서울"; advEls[0].dispatch("change");
        const resetVisible = !resetBtn.hidden;
        resetBtn.focus(); resetBtn.dispatch("click");
        const resetMigratedToQ = resetVisible && resetBtn.hidden && sDoc.activeElement === qEl;
        sWin.innerWidth = 1366; (sWinL.get("resize") || []).forEach(f => f());
        const desk1366 = sortBtns.every(b => b.getAttribute("tabindex") === null);
        const ariaMatches = Array.from(tbody.innerHTML.matchAll(/class="re-scr-open-btn"[^>]*aria-label="([^"]+)"/g)).map(m => m[1]);
        const all67HaveReg = ariaMatches.length === 67 && ariaMatches.every(a => /(규제|부분규제|비규제)/.test(a));

        // P1-04 (Round 7): 스크리너 재시도(#re-scr-retry) 및 예산 시뮬레이터 재시도(#sim-match-retry) 성공 후 활성 포커스 안전 이전!
        const mkRetryDesk = () => {
          const rWinL = new Map();
          const rDoc = { readyState: "complete", body: mkEl("body"), activeElement: null, getElementById: id => rById[id] || null, querySelector: s => (s === "#re-screener-tbody" ? rTbody : null), querySelectorAll: () => [], addEventListener(){} };
          const mkR = (tag, id = "") => {
            const el = mkEl(tag, id);
            el.focus = () => { rDoc.activeElement = el; };
            Object.defineProperty(el, "innerHTML", {
              get(){ return el._ih || ""; },
              set(v){
                el._ih = String(v); el.children = [];
                for (const bm of el._ih.matchAll(/<button([^>]*)>([\s\S]*?)<\/button>/g)) {
                  const b = mkR("button");
                  for (const am of bm[1].matchAll(/([a-zA-Z0-9_-]+)="([^"]*)"/g)) {
                    b.setAttribute(am[1], am[2]);
                    if (am[1] === "id") { b.id = am[2]; rById[am[2]] = b; }
                    if (am[1] === "class") am[2].split(/\s+/).filter(Boolean).forEach(c => b._c.add(c));
                  }
                  el.appendChild(b);
                }
              },
            });
            el.querySelectorAll = (s) => {
              const out = [];
              const w = (n) => {
                for (const c of n.children) {
                  if ((s === ".re-scr-open-btn" && c._c.has("re-scr-open-btn")) || (s === "button[data-open-re-region]" && "data-open-re-region" in c.attrs)) out.push(c);
                  w(c);
                }
              };
              w(el); return out;
            };
            el.querySelector = (s) => el.querySelectorAll(s)[0] || null;
            return el;
          };
          const rTbody = mkR("tbody", "re-screener-tbody");
          const rCount = mkR("span", "re-screener-count");
          const rTable = mkR("table", "re-screener-table"); rTable.appendChild(rTbody);
          const rQ = mkR("input", "re-f-q");
          const rSort = mkR("select", "re-f-sort"); rSort.value = "wow_desc";
          const rCash = mkR("input", "sim-cash"); rCash.value = "4.0";
          const rInc = mkR("input", "sim-income"); rInc.value = "10000";
          const rRate = mkR("input", "sim-rate"); rRate.value = "4.4";
          const rTerm = mkR("select", "sim-term"); rTerm.value = "30";
          const rType = mkR("select", "sim-type"); rType.value = "periodic";
          const rLtv = mkR("select", "sim-ltv"); rLtv.value = "first";
          const rOther = mkR("input", "sim-other"); rOther.value = "0";
          const rClosing = mkR("input", "sim-closing"); rClosing.value = "3.0";
          const rMatch = mkR("div", "sim-match-list");
          const rApply = mkR("button", "sim-apply-map");
          const rById = {
            "re-screener-tbody": rTbody, "re-screener-count": rCount, "re-screener-table": rTable,
            "re-f-q": rQ, "re-f-sort": rSort, "sim-cash": rCash, "sim-income": rInc, "sim-rate": rRate,
            "sim-term": rTerm, "sim-type": rType, "sim-ltv": rLtv, "sim-other": rOther, "sim-closing": rClosing,
            "sim-match-list": rMatch, "sim-apply-map": rApply,
          };
          const rWin = {
            innerWidth: 1366,
            __RE_STATE: { regionsList: [], regionsReady: false, regionsError: true },
            addEventListener: (t, f) => { if (!rWinL.has(t)) rWinL.set(t, new Set()); rWinL.get(t).add(f); },
            matchMedia: () => ({ matches: false, addEventListener(){} }),
            retryLoadReRegions: () => {
              rWin.__RE_STATE.regionsError = false;
              rWin.__RE_STATE.regionsReady = true;
              rWin.__RE_STATE.regionsList = regionsIdx.items;
              (rWinL.get("re-regions-loaded") || []).forEach(f => f({ detail: { ok: true } }));
            },
          };
          vm.runInNewContext(deskSrc, {
            window: rWin, document: rDoc, console, fetch: async () => ({ ok: true, status: 200, json: async () => regionsIdx }),
            localStorage: { getItem(){ return null; }, setItem(){} }, URLSearchParams, CustomEvent: class {},
            setTimeout, clearTimeout, Array, Object, Number, String, Math, Boolean, Set, Map, Date,
          });
          return { rDoc, rById, rTbody, rMatch, rWin, fireLoaded: (ok) => (rWinL.get("re-regions-loaded") || []).forEach(f => f({ detail: { ok } })) };
        };
        const rd1 = mkRetryDesk();
        const scrRb = rd1.rById["re-scr-retry"];
        if (scrRb) { scrRb.focus(); scrRb.dispatch("click"); }
        const scrRetryFocusOk = Boolean(scrRb && rd1.rDoc.activeElement && rd1.rDoc.activeElement !== scrRb && rd1.rTbody.contains(rd1.rDoc.activeElement));
        const rd2 = mkRetryDesk();
        const simRb = rd2.rById["sim-match-retry"];
        if (simRb) { simRb.focus(); simRb.dispatch("click"); }
        const simRetryFocusOk = Boolean(simRb && rd2.rDoc.activeElement && rd2.rDoc.activeElement !== simRb && (rd2.rMatch.contains(rd2.rDoc.activeElement) || rd2.rDoc.activeElement === rd2.rById["sim-apply-map"]));
        // P1-04 (Round 8+9 WCAG 3.2.2): 비동기 응답 대기 중 다른 입력란(#re-f-q '서' 입력 / #sim-cash 입력) 이동 시 성공·재실패 모두 포커스 탈취 0건 + 버튼 유지 재실패 시 버튼 재포커스!
        const rdH1 = mkRetryDesk();
        rdH1.rWin.retryLoadReRegions = () => {};
        const sRbH = rdH1.rById["re-scr-retry"];
        if (sRbH) { sRbH.focus(); sRbH.dispatch("click"); }
        rdH1.rById["re-f-q"].focus();
        rdH1.rById["re-f-q"].value = "서";
        rdH1.rById["re-f-q"].dispatch("input");
        const scrNoHijackOnInput = rdH1.rDoc.activeElement === rdH1.rById["re-f-q"];
        rdH1.rWin.__RE_STATE.regionsError = false;
        rdH1.rWin.__RE_STATE.regionsReady = true;
        rdH1.rWin.__RE_STATE.regionsList = regionsIdx.items;
        rdH1.fireLoaded(true);
        const scrNoHijackAfterResolve = rdH1.rDoc.activeElement === rdH1.rById["re-f-q"];

        const rdH2 = mkRetryDesk();
        rdH2.rWin.retryLoadReRegions = () => {};
        const simRbH = rdH2.rById["sim-match-retry"];
        if (simRbH) { simRbH.focus(); simRbH.dispatch("click"); }
        rdH2.rById["sim-cash"].focus();
        rdH2.rById["sim-cash"].value = "5.0";
        rdH2.rById["sim-cash"].dispatch("input");
        const simNoHijackOnInput = rdH2.rDoc.activeElement === rdH2.rById["sim-cash"];
        rdH2.rWin.__RE_STATE.regionsError = false;
        rdH2.rWin.__RE_STATE.regionsReady = true;
        rdH2.rWin.__RE_STATE.regionsList = regionsIdx.items;
        rdH2.fireLoaded(true);
        const simNoHijackAfterResolve = rdH2.rDoc.activeElement === rdH2.rById["sim-cash"];

        // 재실패(regionsError: true) 테스트: (a) 버튼 유지 시 새 재시도 버튼 재포커스, (b) 다른 입력란 이동 시 탈취 0건!
        const rdRfScrStay = mkRetryDesk();
        rdRfScrStay.rWin.retryLoadReRegions = () => {};
        const sRf1 = rdRfScrStay.rById["re-scr-retry"];
        if (sRf1) { sRf1.focus(); sRf1.dispatch("click"); }
        rdRfScrStay.rDoc.activeElement = rdRfScrStay.rDoc.body;
        rdRfScrStay.fireLoaded(false);
        const scrRefailStayOk = Boolean(sRf1 && rdRfScrStay.rById["re-scr-retry"] && rdRfScrStay.rDoc.activeElement === rdRfScrStay.rById["re-scr-retry"]);

        const rdRfScrMove = mkRetryDesk();
        rdRfScrMove.rWin.retryLoadReRegions = () => {};
        const sRf2 = rdRfScrMove.rById["re-scr-retry"];
        if (sRf2) { sRf2.focus(); sRf2.dispatch("click"); }
        rdRfScrMove.rById["re-f-q"].focus();
        rdRfScrMove.fireLoaded(false);
        const scrRefailNoHijack = Boolean(sRf2 && rdRfScrMove.rDoc.activeElement === rdRfScrMove.rById["re-f-q"]);

        const rdRfSimStay = mkRetryDesk();
        rdRfSimStay.rWin.retryLoadReRegions = () => {};
        const simRf1 = rdRfSimStay.rById["sim-match-retry"];
        if (simRf1) { simRf1.focus(); simRf1.dispatch("click"); }
        rdRfSimStay.rDoc.activeElement = rdRfSimStay.rDoc.body;
        rdRfSimStay.fireLoaded(false);
        const simRefailStayOk = Boolean(simRf1 && rdRfSimStay.rById["sim-match-retry"] && rdRfSimStay.rDoc.activeElement === rdRfSimStay.rById["sim-match-retry"]);

        const rdRfSimMove = mkRetryDesk();
        rdRfSimMove.rWin.retryLoadReRegions = () => {};
        const simRf2 = rdRfSimMove.rById["sim-match-retry"];
        if (simRf2) { simRf2.focus(); simRf2.dispatch("click"); }
        rdRfSimMove.rById["sim-cash"].focus();
        rdRfSimMove.fireLoaded(false);
        const simRefailNoHijack = Boolean(simRf2 && rdRfSimMove.rDoc.activeElement === rdRfSimMove.rById["sim-cash"]);

        return { n01Ok: mob360 && mob640 && desk641 && desk1366 && all6SortMigrated && all7AdvMigrated && moreMigratedOnDesktop && resetMigratedToQ, all67HaveReg, scrRetryFocusOk, simRetryFocusOk, p104DeskNoHijack: scrNoHijackOnInput && scrNoHijackAfterResolve && simNoHijackOnInput && simNoHijackAfterResolve, p104DeskRefailOk: scrRefailStayOk && scrRefailNoHijack && simRefailStayOk && simRefailNoHijack };
      })();

      console.log(JSON.stringify({
        initCounts, retryCounts, p104MapRetryFocus, p104MapNoHijack, p104MapRefailStay, p104MapRefailNoHijack, p104DongNoHijack, p104DongSubTargets, p104DongRefailStay, p104DongRefailNoHijack, mapCleanupClearedTip, mapCleanupAllListenersZero,
        totalUniqueNames: allNames.size, exact579Ok,
        danglingAfterZzzz, imeBlocked,
        mainPanBtnMoved, tipShownHover, tipFollowsCursor, tipInstantSwitch, tipDismissedEsc, organicFocusRingOk, tipShownFocus, tipKeptWhileFocused, tipReclampedOnResize, tipReclampedOnFont, tipCursorFollowSuiteOk, ggDongAndLockOk, p106EscKeepsFocusRing, p2cEscTooltipStaysHidden, p106RingsAboveOverlays, p2fSeamAndPrecOk, p201ScopeHidesSelectedRing, p202BlurRestoresHover, p203PajuInsideOwnPoly, p103SuffixDistinctionOk, p105MinimapTransitOk, p107UnmatchedKeyboardOk, p102GgCorruptOk, r5RefreshHardeningOk, p205AbortClean, tipClampedInStage360, p205OverflowGuarded, all67Described, tipHasRole, tipDescribedActive, tipDescribedRestored,
        stTotal: stationsAll.length, stShown, stDotHits, brDotHits, offTab360, exclTab360, edgeClip360, offscreenFocusMigrated,
        cxTotal, cxSvgOk, cxSelOk, cxLblHits, cxPinHits, cxOrigDotHits, dongOrigDotHits, largeZoomOrigDotHits,
        mmArrowMoved, mmPanBtnMoved, p2dOk, p101FocusVisible, p104DongRetryFocus,
        p209Ok, p201MixedClean, p214Ok,
        lbTabOk, lbScrollOk, lbZoomOk, lbEscOk,
        n01Ok: scrRowsHtml.n01Ok, n04All67Ok: scrRowsHtml.all67HaveReg, p104ScrRetryFocus: scrRowsHtml.scrRetryFocusOk, p104SimRetryFocus: scrRowsHtml.simRetryFocusOk, p104DeskNoHijack: scrRowsHtml.p104DeskNoHijack, p104DeskRefailOk: scrRowsHtml.p104DeskRefailOk,
      }));
    })();
    """
    proc = _run_node_stdin(js_probe, path_env={"RE_ACTIVE_DIR": str(active_dir), "RE_COMIC_21_HTML": str(c21_html_path)})
    res = json.loads(proc.stdout)
    assert res["initCounts"] == [1, 1, 1, 1, 1]
    assert res["retryCounts"] == [1, 1, 1, 1, 1]
    assert res["p104MapRetryFocus"] is True and res["p104DongRetryFocus"] is True
    assert res["p104ScrRetryFocus"] is True and res["p104SimRetryFocus"] is True
    assert res["p104MapNoHijack"] is True and res["p104DongNoHijack"] is True and res["p104DeskNoHijack"] is True
    assert res["p104MapRefailStay"] is True and res["p104MapRefailNoHijack"] is True
    assert res["p104DongRefailStay"] is True and res["p104DongRefailNoHijack"] is True
    assert res["p104DeskRefailOk"] is True
    assert res["p104DongSubTargets"] == {
        "mmBox": True,
        "pin": True,
        "zoomBtn": True,
        "expandBtn": True,
        "cardBtn": True,
        "cardLink": True,
    }
    assert res["mapCleanupClearedTip"] is True and res["mapCleanupAllListenersZero"] is True
    assert res["totalUniqueNames"] == 579 and res["exact579Ok"] == 579
    assert res["danglingAfterZzzz"] is None
    assert res["imeBlocked"] is True
    assert res["mainPanBtnMoved"] is True
    assert (
        res["tipShownHover"] is True
        and res["tipFollowsCursor"] is True
        and res["tipInstantSwitch"] is True
        and res["tipDismissedEsc"] is True
        and res["organicFocusRingOk"] is True
        and res["tipShownFocus"] is True
        and res["tipKeptWhileFocused"] is True
        and res["tipReclampedOnResize"] is True
        and res["tipReclampedOnFont"] is True
        and res["tipCursorFollowSuiteOk"] is True
        and res["ggDongAndLockOk"] is True
        and res["tipClampedInStage360"] is True
        and res["p205OverflowGuarded"] is True
        and res["all67Described"] is True
        and res["tipHasRole"] is True
        and res["tipDescribedActive"] is True
        and res["tipDescribedRestored"] is True
        and res["p106EscKeepsFocusRing"] is True
        and res["p2cEscTooltipStaysHidden"] is True
        and res["p106RingsAboveOverlays"] is True
        and res["p2fSeamAndPrecOk"] is True
        and res["p201ScopeHidesSelectedRing"] is True
        and res["p202BlurRestoresHover"] is True
        and res["p203PajuInsideOwnPoly"] is True
        and res["p103SuffixDistinctionOk"] is True
        and res["p105MinimapTransitOk"] is True
        and res["p107UnmatchedKeyboardOk"] is True
        and res["r5RefreshHardeningOk"] is True
        and res["p205AbortClean"] is True
    )
    assert res["p102GgCorruptOk"] == {
        "503": True,
        "partial1": True,
        "partial21": True,
        "dup22": True,
        "wrongDistrict": True,
        "openRing": True,
        "mutatedName": True,
        "mutatedCode": True,
        "sameShape22": True,
        "swappedShapes": True,
        "outOfBbox": True,
        "vertexTranspose": True,
        "staleGeoNoManifest": True,
        "staleGeoOldGeomHash": True,
        "geo503FailClosed": True,
    }
    assert res["stTotal"] == 183 and res["stShown"] == 183
    assert res["stDotHits"] == 0 and res["brDotHits"] == 0 and res["edgeClip360"] == 0
    assert res["offTab360"] == 0 and res["exclTab360"] == 0
    assert res["offscreenFocusMigrated"] is True
    assert res["cxTotal"] == 212 and res["cxSvgOk"] == 212 and res["cxSelOk"] == 212
    assert res["cxLblHits"] == 0 and res["cxPinHits"] == 0 and res["cxOrigDotHits"] == 0 and res["dongOrigDotHits"] == 0 and res["largeZoomOrigDotHits"] == 0
    assert res["mmArrowMoved"] is True and res["mmPanBtnMoved"] is True and res["p2dOk"] is True and res["p101FocusVisible"] is True
    assert res["p201MixedClean"] is True
    assert res["p209Ok"] == {
        "503": True,
        "emptyObj": True,
        "missingGu": True,
        "corruptObj": True,
        "corruptNull": True,
        "corruptCoordNull": True,
        "corruptCoordEmpty": True,
        "corruptCoordFalse": True,
        "corruptZeroArea": True,
        "corruptExact1e7": True,
        "corruptExact1e6": True,
        "corruptOriginShift": True,
    }
    assert res["p214Ok"] == {"indexFirst": True, "detailFirst": True}
    assert res["lbTabOk"] is True and res["lbScrollOk"] is True and res["lbZoomOk"] is True and res["lbEscOk"] is True
    assert res["n01Ok"] is True and res["n04All67Ok"] is True

    # Round 8+9+10 (WCAG 1.1.1 & 320px layout): /re/comic/2026-12-21/ 본문 <img data-lightbox alt="..."> 및 #re-comic-transcript 각각 독립 검증!
    import html as _html
    img_m = re.search(r'<img\b[^>]*class="comic-sheet-img"[^>]*>', c21_html)
    assert img_m is not None, "6컷 만화 <img> 태그 누락"
    img_tag = img_m.group(0)
    assert 'aria-describedby="re-comic-transcript"' in img_tag
    assert "data-lightbox" in img_tag
    alt_m = re.search(r'\balt="([^"]*)"', img_tag)
    assert alt_m is not None, "6컷 만화 <img> alt 속성 누락"
    img_alt = _html.unescape(alt_m.group(1))
    tr_m = re.search(r'<details\b[^>]*id="re-comic-transcript"[^>]*>([\s\S]*?)</details>', c21_html)
    assert tr_m is not None, "#re-comic-transcript 누락"
    transcript_txt = _html.unescape(tr_m.group(1))
    assert 'id="lightbox-desc"' in c21_html
    for kw in ("4억대", "강남 20.2억", "강북", "강북 낮음", "서울 중간", "강남 높음", "비교", "막대그래프", "16.42억", "COFIX 3.74%", "기준금리 3.25%", "현금 4억", "연봉 1억", "5.8억", "9.5억", "노원", "도봉", "김포", "파주", "지하철 20분"):
        assert kw in img_alt, f"6컷 만화 본문 img[alt]에 핵심 내용 누락: {kw}"
        assert kw in transcript_txt, f"6컷 만화 #re-comic-transcript에 핵심 내용 누락: {kw}"
    assert "minmax(320px" not in c21_html and "minmax(min(320px,100%),1fr)" in c21_html
    r_guide = client.get("/re/guide")
    assert r_guide.status_code == 200
    guide_html = r_guide.get_data(as_text=True)
    assert "minmax(290px" not in guide_html and "minmax(min(290px,100%),1fr)" in guide_html
    app_css = (ROOT / "webapp" / "static" / "css" / "app.css").read_text(encoding="utf-8")
    assert "minmax(300px" not in app_css and "minmax(min(300px, 100%), 1fr)" in app_css


def test_gyeonggi_dongs_rivers_and_focus_css_contracts():
    """경기 42시·구 행정동 토폴로지(0겹침·0자기교차·82/82단지·4역), 한강·7지천·26대교 실렌더 오차<1m·단일수계, geo_builder 정합성, 미니맵 대비 검증."""
    import math
    from collections import deque
    from PIL import Image, ImageDraw
    from re_desk import geo_builder as gb

    geo = json.loads((ROOT / "webapp" / "static" / "geo" / "capital_re.json").read_text(encoding="utf-8"))
    seoul_dongs = json.loads((ROOT / "webapp" / "static" / "geo" / "seoul_dongs.json").read_text(encoding="utf-8"))
    gg_dongs = json.loads((ROOT / "webapp" / "static" / "geo" / "gyeonggi_dongs.json").read_text(encoding="utf-8"))
    by_gu = gg_dongs.get("by_gu") or {}

    def _pip(x: float, y: float, ring: list[list[float]]) -> bool:
        ins = False
        for i in range(len(ring) - 1):
            x1, y1 = ring[i]
            x2, y2 = ring[i + 1]
            if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-18) + x1:
                ins = not ins
        return ins

    def _pip_polys(x: float, y: float, polys: list[list[list[float]]]) -> bool:
        return any(_pip(x, y, r) for r in polys)

    def _orient(a, b, c) -> float:
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    def _proper_seg_intersect(a, b, c, d) -> bool:
        if a == c or a == d or b == c or b == d:
            return False
        if max(a[0], b[0]) < min(c[0], d[0]) - 1e-12 or max(c[0], d[0]) < min(a[0], b[0]) - 1e-12:
            return False
        if max(a[1], b[1]) < min(c[1], d[1]) - 1e-12 or max(c[1], d[1]) < min(a[1], b[1]) - 1e-12:
            return False
        o1, o2 = _orient(a, b, c), _orient(a, b, d)
        o3, o4 = _orient(c, d, a), _orient(c, d, b)
        return (o1 * o2 < -1e-18) and (o3 * o4 < -1e-18)

    def _scanline_interior_pt(ring: list[list[float]]) -> tuple[float, float] | None:
        ys = sorted({p[1] for p in ring[:-1]})
        best_pt = None
        best_w = -1.0
        for i in range(len(ys) - 1):
            ym = 0.5 * (ys[i] + ys[i + 1])
            xs = []
            for k in range(len(ring) - 1):
                x1, y1 = ring[k]
                x2, y2 = ring[k + 1]
                if (y1 > ym) != (y2 > ym):
                    xs.append(x1 + (ym - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                w = xs[k + 1] - xs[k]
                if w > best_w:
                    best_w = w
                    best_pt = (0.5 * (xs[k] + xs[k + 1]), ym)
        return best_pt

    # 1) P1-01 + P1-A: 경기 42/42 시·구 전역 위상 검증(602동·602고유코드·폐합링·되돌림 엣지 0·자기교차 0·전역 시/구 경계 포함 동간겹침/완전포함 0·82/82단지·4역)
    gg_kbs = {r["kb_code"] for r in geo["regions"] if r["sido"] == "경기"}
    assert len(gg_kbs) == 42
    assert set(by_gu.keys()) == gg_kbs
    total_dongs = 0
    seen_codes: set[str] = set()
    self_intersections = 0
    retraced_edges = 0
    global_items = []
    for kb, dlist in by_gu.items():
        assert isinstance(dlist, list) and len(dlist) >= 1, f"{kb} empty dong list"
        total_dongs += len(dlist)
        seen_names: set[str] = set()
        for dp in dlist:
            nm = dp.get("name")
            cd = str(dp.get("code") or "").strip()
            assert isinstance(nm, str) and nm.strip() and nm not in seen_names, f"Duplicate/bad name in {kb}: {nm}"
            assert cd and cd not in seen_codes, f"Duplicate/missing code in {kb}: {cd}"
            seen_names.add(nm)
            seen_codes.add(cd)
            assert isinstance(dp.get("polys"), list) and len(dp["polys"]) >= 1
            segs = []
            xs, ys = [], []
            ipts = []
            for ring in dp["polys"]:
                assert len(ring) >= 4 and ring[0] == ring[-1], f"Unclosed ring in {kb}/{nm}"
                pts_r = [tuple(p) for p in ring[:-1]]
                m = len(pts_r)
                x0, y0 = pts_r[0]
                a2 = 0.0
                for i in range(m):
                    nxt = pts_r[(i + 1) % m]
                    a2 += (pts_r[i][0] - x0) * (nxt[1] - y0) - (nxt[0] - x0) * (pts_r[i][1] - y0)
                    segs.append((pts_r[i], nxt))
                    xs.append(pts_r[i][0])
                    ys.append(pts_r[i][1])
                    if pts_r[(i - 1) % m] == nxt:
                        retraced_edges += 1
                assert abs(a2) * 0.5 > 1e-6 * (1 + 1e-6), f"Degenerate ring in {kb}/{nm}"
                for i in range(m):
                    a, b_ = pts_r[i], pts_r[(i + 1) % m]
                    for j in range(i + 2, m):
                        if i == 0 and j == m - 1:
                            continue
                        if _proper_seg_intersect(a, b_, pts_r[j], pts_r[(j + 1) % m]):
                            self_intersections += 1
                ip = _scanline_interior_pt(ring)
                assert ip is not None and _pip(ip[0], ip[1], ring)
                ipts.append(ip)
            global_items.append((kb, nm, (min(xs), min(ys), max(xs), max(ys)), segs, dp["polys"], ipts))

    global_cross_overlaps = 0
    global_contain_overlaps = 0
    for i in range(len(global_items)):
        _, _, bb_i, segs_i, polys_i, ipts_i = global_items[i]
        for j in range(i + 1, len(global_items)):
            _, _, bb_j, segs_j, polys_j, ipts_j = global_items[j]
            if bb_i[2] <= bb_j[0] or bb_j[2] <= bb_i[0] or bb_i[3] <= bb_j[1] or bb_j[3] <= bb_i[1]:
                continue
            hit = False
            for a, b_ in segs_i:
                for c, d_ in segs_j:
                    if _proper_seg_intersect(a, b_, c, d_):
                        hit = True
                        break
                if hit:
                    break
            if hit:
                global_cross_overlaps += 1
            elif any(_pip_polys(x, y, polys_j) for x, y in ipts_i) or any(_pip_polys(x, y, polys_i) for x, y in ipts_j):
                global_contain_overlaps += 1
    assert total_dongs == 602 and len(seen_codes) == 602
    assert retraced_edges == 0, f"Gyeonggi retraced A->B->A edges found: {retraced_edges}"
    assert self_intersections == 0, f"Gyeonggi self-intersections found: {self_intersections}"
    assert global_cross_overlaps == 0, f"Global cross-dong overlaps found: {global_cross_overlaps}"
    assert global_contain_overlaps == 0, f"Global contained-dong overlaps found: {global_contain_overlaps}"
    assert len(by_gu["4113500000"]) == 22  # 성남시 분당구 22개 행정동
    assert len(by_gu["4159000000"]) == 29  # 화성시 29개 행정동
    # Codex R2 P1-A 경계점 [127.341903, 37.535181] + R3 P2 군포-안양 월경지 [126.9455, 37.3755] 유일 소속 검증!
    border_hits = [(kb, dp["name"]) for kb, dl in by_gu.items() for dp in dl if _pip_polys(127.341903, 37.535181, dp["polys"])]
    assert len(border_hits) == 1, f"Cross-district point overlap: {border_hits}"
    gunpo_exclave = [(kb, dp["name"]) for kb, dl in by_gu.items() for dp in dl if _pip_polys(126.9455, 37.3755, dp["polys"])]
    assert gunpo_exclave == [("4141000000", "금정동")], f"Gunpo exclave gap not covered: {gunpo_exclave}"

    # R5 P2-07: 서울 25개구 423개 행정동 전역 위상 검증(0교차·0포함겹침·0자체교차·0되돌림 + 성산2/망원2 경계점 유일 소속 + 130/130 단지 소속)!
    seoul_by_gu = seoul_dongs["by_gu"]
    assert len(seoul_by_gu) == 25
    s_global_items = []
    s_retraced = 0
    s_self_ix = 0
    for skb, sdl in seoul_by_gu.items():
        for dp in sdl:
            s_segs = []
            s_xs, s_ys, s_ipts = [], [], []
            for ring in dp["polys"]:
                pts = ring[:-1]
                rn = len(pts)
                for k_i in range(rn):
                    if pts[(k_i - 1) % rn] == pts[(k_i + 1) % rn]:
                        s_retraced += 1
                r_segs = [(ring[k_i], ring[k_i + 1]) for k_i in range(len(ring) - 1)]
                for a_i in range(len(r_segs)):
                    for b_i in range(a_i + 2, len(r_segs)):
                        if a_i == 0 and b_i == len(r_segs) - 1:
                            continue
                        if _proper_seg_intersect(r_segs[a_i][0], r_segs[a_i][1], r_segs[b_i][0], r_segs[b_i][1]):
                            s_self_ix += 1
                s_segs.extend(r_segs)
                s_xs.extend(p[0] for p in ring)
                s_ys.extend(p[1] for p in ring)
                # Scanline interior point for concave Seoul dongs
                ys_u = sorted(set(p[1] for p in ring))
                best_ip, best_ch = None, -1.0
                for yi in range(len(ys_u) - 1):
                    ym = 0.5 * (ys_u[yi] + ys_u[yi + 1])
                    ixs = []
                    for k_i in range(len(ring) - 1):
                        x1, y1 = ring[k_i]
                        x2, y2 = ring[k_i + 1]
                        if (y1 > ym) != (y2 > ym):
                            ixs.append(x1 + (ym - y1) * (x2 - x1) / (y2 - y1))
                    ixs.sort()
                    for k_i in range(0, len(ixs) - 1, 2):
                        if ixs[k_i + 1] - ixs[k_i] > best_ch:
                            best_ch = ixs[k_i + 1] - ixs[k_i]
                            best_ip = (0.5 * (ixs[k_i] + ixs[k_i + 1]), ym)
                if best_ip:
                    s_ipts.append(best_ip)
            s_global_items.append((skb, dp["name"], (min(s_xs), min(s_ys), max(s_xs), max(s_ys)), s_segs, dp["polys"], s_ipts))
    s_cross_ov = 0
    s_cont_ov = 0
    for i in range(len(s_global_items)):
        _, _, bb_i, segs_i, polys_i, ipts_i = s_global_items[i]
        for j in range(i + 1, len(s_global_items)):
            _, _, bb_j, segs_j, polys_j, ipts_j = s_global_items[j]
            if bb_i[2] <= bb_j[0] or bb_j[2] <= bb_i[0] or bb_i[3] <= bb_j[1] or bb_j[3] <= bb_i[1]:
                continue
            hit = False
            for a, b_ in segs_i:
                for c, d_ in segs_j:
                    if _proper_seg_intersect(a, b_, c, d_):
                        hit = True
                        break
                if hit:
                    break
            if hit:
                s_cross_ov += 1
            elif any(_pip_polys(x, y, polys_j) for x, y in ipts_i) or any(_pip_polys(x, y, polys_i) for x, y in ipts_j):
                s_cont_ov += 1
    assert len(s_global_items) == 427 and s_retraced == 0 and s_self_ix == 0 and s_cross_ov == 0 and s_cont_ov == 0
    mapo_pt_hits = [(kb, dp["name"]) for kb, dl in seoul_by_gu.items() for dp in dl if _pip_polys(126.9008683, 37.5586469, dp["polys"])]
    assert mapo_pt_hits == [("1144000000", "망원2동")], f"Seoul overlap at Mapo border: {mapo_pt_hits}"

    # R6 P2-04: 서울 427동 + 경기 602동 통합 시·도 경계 교차·겹침 0건 + 서초 내곡/성남 고등 경계점 유일 소속 + 메인 67구·시 개요 0교차·0겹침·0자체교차!
    prov_cross_ov = 0
    prov_cont_ov = 0
    for _, _, bb_s, segs_s, polys_s, ipts_s in s_global_items:
        for _, _, bb_g, segs_g, polys_g, ipts_g in global_items:
            if bb_s[2] <= bb_g[0] or bb_g[2] <= bb_s[0] or bb_s[3] <= bb_g[1] or bb_g[3] <= bb_s[1]:
                continue
            hit = False
            for a, b_ in segs_s:
                for c, d_ in segs_g:
                    if _proper_seg_intersect(a, b_, c, d_):
                        hit = True
                        break
                if hit:
                    break
            if hit:
                prov_cross_ov += 1
            elif any(_pip_polys(x, y, polys_g) for x, y in ipts_s) or any(_pip_polys(x, y, polys_s) for x, y in ipts_g):
                prov_cont_ov += 1
    assert prov_cross_ov == 0 and prov_cont_ov == 0, f"Cross-province overlaps: cross={prov_cross_ov} cont={prov_cont_ov}"
    naegok_hits = [
        (kb, dp["name"])
        for src_d in (seoul_by_gu, by_gu)
        for kb, dl in src_d.items()
        for dp in dl
        if _pip_polys(127.072055, 37.432231476, dp["polys"])
    ]
    assert naegok_hits == [("4113100000", "고등동")], f"Seoul-Gyeonggi boundary point overlap: {naegok_hits}"

    reg_items = []
    reg_self_ix = 0
    for r in geo["regions"]:
        r_segs = []
        r_xs, r_ys, r_ipts = [], [], []
        for ring in r["polys"]:
            rs = [(ring[k_i], ring[k_i + 1]) for k_i in range(len(ring) - 1)]
            for a_i in range(len(rs)):
                for b_i in range(a_i + 2, len(rs)):
                    if a_i == 0 and b_i == len(rs) - 1:
                        continue
                    if _proper_seg_intersect(rs[a_i][0], rs[a_i][1], rs[b_i][0], rs[b_i][1]):
                        reg_self_ix += 1
            r_segs.extend(rs)
            r_xs.extend(p[0] for p in ring)
            r_ys.extend(p[1] for p in ring)
            ys_u = sorted(set(p[1] for p in ring))
            best_ip, best_ch = None, -1.0
            for yi in range(len(ys_u) - 1):
                ym = 0.5 * (ys_u[yi] + ys_u[yi + 1])
                ixs = []
                for k_i in range(len(ring) - 1):
                    x1, y1 = ring[k_i]
                    x2, y2 = ring[k_i + 1]
                    if (y1 > ym) != (y2 > ym):
                        ixs.append(x1 + (ym - y1) * (x2 - x1) / (y2 - y1))
                ixs.sort()
                for k_i in range(0, len(ixs) - 1, 2):
                    if ixs[k_i + 1] - ixs[k_i] > best_ch:
                        best_ch = ixs[k_i + 1] - ixs[k_i]
                        best_ip = (0.5 * (ixs[k_i] + ixs[k_i + 1]), ym)
            if best_ip:
                r_ipts.append(best_ip)
        reg_items.append((r["kb_code"], (min(r_xs), min(r_ys), max(r_xs), max(r_ys)), r_segs, r["polys"], r_ipts))
    reg_cross_ov = 0
    reg_cont_ov = 0
    for i in range(len(reg_items)):
        _, bb_i, segs_i, polys_i, ipts_i = reg_items[i]
        for j in range(i + 1, len(reg_items)):
            _, bb_j, segs_j, polys_j, ipts_j = reg_items[j]
            if bb_i[2] <= bb_j[0] or bb_j[2] <= bb_i[0] or bb_i[3] <= bb_j[1] or bb_j[3] <= bb_i[1]:
                continue
            hit = False
            for a, b_ in segs_i:
                for c, d_ in segs_j:
                    if _proper_seg_intersect(a, b_, c, d_):
                        hit = True
                        break
                if hit:
                    break
            if hit:
                reg_cross_ov += 1
            elif any(_pip_polys(x, y, polys_j) for x, y in ipts_i) or any(_pip_polys(x, y, polys_i) for x, y in ipts_j):
                reg_cont_ov += 1
    assert len(reg_items) == 67 and reg_self_ix == 0 and reg_cross_ov == 0 and reg_cont_ov == 0, (
        f"Overview 67-region topology error: self={reg_self_ix} cross={reg_cross_ov} cont={reg_cont_ov}"
    )
    # R7-P2-F: _dissolve_dongs_to_regions에서 최대 링만 남기는 변이 즉시 검출(총 89개 외곽 링 유지)!
    assert sum(len(r["polys"]) for r in geo["regions"]) == 89, "Overview region multi-polygon exclave rings lost"

    # 82/82 경기 + 130/130 서울 대표 단지 유일 동 포함(한남 더힐·옥수파크힐스·평촌 더샵 아이파크 포함) + 67/67(서울25·경기42) 명시 admin_dong_map & 엄격 접미사 구분(고덕면≠고덕동, 별내면≠별내동) 검증!
    active_re = ROOT / "data" / "re" / "latest" / "details"
    gg_cx_total = 0
    gg_cx_unique = 0
    seoul_cx_total = 0
    seoul_cx_unique = 0
    gg_adm_map_districts = 0
    seoul_adm_map_districts = 0
    pyeongchon_ok = False
    hannam_ok = False
    oksu_ok = False
    for sf in sorted(active_re.glob("*.json")):
        shard = json.loads(sf.read_text(encoding="utf-8"))
        for kb, det in shard.items():
            adm_map = det.get("admin_dong_map") or {}
            if kb.startswith("41"):
                if len(adm_map) > 0:
                    gg_adm_map_districts += 1
                if kb == "4122000000":
                    assert "고덕면" not in adm_map and "고덕동" in adm_map
                if kb == "4136000000":
                    assert "별내면" not in adm_map and "별내동" in adm_map
                dlist = by_gu[kb]
                for dong in det.get("dongs") or []:
                    for cx in dong.get("complexes") or []:
                        gg_cx_total += 1
                        hits = [dp["name"] for dp in dlist if _pip_polys(cx["lon"], cx["lat"], dp["polys"])]
                        if len(hits) == 1:
                            gg_cx_unique += 1
                            assert adm_map.get(hits[0]) == dong["name"], f"Gyeonggi admin_dong_map mismatch for {cx['name']} in {hits[0]}"
                            if cx["name"] == "평촌 더샵 아이파크":
                                pyeongchon_ok = True
            else:
                if len(adm_map) > 0:
                    seoul_adm_map_districts += 1
                dlist = seoul_by_gu[kb]
                for dong in det.get("dongs") or []:
                    for cx in dong.get("complexes") or []:
                        seoul_cx_total += 1
                        hits = [dp["name"] for dp in dlist if _pip_polys(cx["lon"], cx["lat"], dp["polys"])]
                        if len(hits) == 1:
                            seoul_cx_unique += 1
                            if cx["name"] == "한남 더힐":
                                hannam_ok = (hits[0] == "한남동")
                            if cx["name"] == "e편한세상 옥수파크힐스":
                                oksu_ok = (hits[0] == "옥수동")
    assert gg_cx_total == 82 and gg_cx_unique == 82 and pyeongchon_ok
    assert seoul_cx_total == 130 and seoul_cx_unique == 130 and hannam_ok and oksu_ok
    assert gg_adm_map_districts == 42 and seoul_adm_map_districts == 25

    st_lookup = {st[0]: (st[1], st[2]) for ln in geo["subway_lines"] for st in ln["stations"]}
    for st_name, kb in (("산성", "4113100000"), ("화정", "4128100000"), ("운정", "4148000000"), ("병점", "4159000000")):
        slon, slat = st_lookup[st_name]
        hits = [dp["name"] for dp in by_gu[kb] if _pip_polys(slon, slat, dp["polys"])]
        assert len(hits) == 1, f"Station {st_name} in {kb} not uniquely contained: {hits}"

    # 2) P1-04 + P2-04 + P2-07: 정확한 8개 하천 ID · 26개 대교 ID · 실렌더(.toFixed(2)) 이차곡선 오차 < 1.0m · 왕숙천 클리핑 단일 수계 · geo_builder 100% 정합성!
    rivers = geo.get("rivers") or []
    expected_river_ids = [
        "han_river", "imjin_river", "anyangcheon", "jungnangcheon",
        "tancheon", "wangsukcheon", "gyeongancheon", "bukhan_river",
    ]
    assert [rv["id"] for rv in rivers] == expected_river_ids
    bridges = geo.get("bridges") or []
    assert len(bridges) == 26 and [br["id"] for br in bridges] == [br["id"] for br in gb.BRIDGES]

    # Exact byte-for-byte geo_builder.py asset parity (P2-07 + P2-F) + non-empty Gyeonggi builder smoke test!
    assert gb.build_rivers() == rivers
    assert gb.BRIDGES == bridges
    assert gb._build_clip_seams(geo["regions"], rivers) == geo.get("clip_seams")
    manifest = geo["meta"].get("dong_manifest") or {}
    assert len(manifest) == 67 and gb._build_dong_manifest(seoul_dongs["by_gu"], by_gu) == manifest
    assert all(
        v["count"] > 0 and len(v["names_hash"]) == 8 and len(v["codes_hash"]) == 8 and len(v["geom_hash"]) == 8
        for v in manifest.values()
    )
    rebuilt_cap_bytes = json.dumps(
        gb.assemble_capital_geo(geo["regions"], seoul_dongs["by_gu"], by_gu),
        ensure_ascii=False,
        separators=(",", ":"),
    ).encode("utf-8")
    assert rebuilt_cap_bytes == (ROOT / "webapp" / "static" / "geo" / "capital_re.json").read_bytes(), "capital_re.json byte parity mismatch"
    # Builder threshold & Seoul/Capital unified builder mutation killers:
    # Exclave ring area = 0.0015 * 0.0012 = 1.8e-6 deg² (strictly > 1.1e-6 and < 2.5e-6/2.84e-6) MUST survive!
    exclave_ring = [[126.9445, 37.3745], [126.9460, 37.3745], [126.9460, 37.3757], [126.9445, 37.3757], [126.9445, 37.3745]]
    sample_gg_feat = {
        "type": "FeatureCollection",
        "features": [{
            "type": "Feature",
            "properties": {"adm_cd2": "4141052000", "adm_nm": "경기도 군포시 금정동"},
            "geometry": {"type": "MultiPolygon", "coordinates": [[by_gu["4113500000"][0]["polys"][0]], [exclave_ring]]},
        }],
    }
    smoke_gg = gb.build_gyeonggi_dongs_from_geojson(sample_gg_feat)
    assert "4141000000" in smoke_gg and len(smoke_gg["4141000000"]) == 1 and len(smoke_gg["4141000000"][0]["polys"]) == 2
    sample_seoul_feat = {
        "type": "FeatureCollection",
        "features": [{
            "type": "Feature",
            "properties": {"adm_cd2": "1168065000", "adm_nm": "서울특별시 강남구 역삼1동"},
            "geometry": {"type": "Polygon", "coordinates": [seoul_by_gu["1168000000"][0]["polys"][0]]},
        }],
    }
    smoke_seoul = gb.build_seoul_dongs_from_geojson(sample_seoul_feat)
    assert "1168000000" in smoke_seoul and len(smoke_seoul["1168000000"]) == 1 and smoke_seoul["1168000000"][0]["name"] == "역삼1동"
    smoke_cap_s, smoke_cap_g, smoke_cap_r = gb.build_capital_topology_from_geojson({
        "type": "FeatureCollection",
        "features": sample_seoul_feat["features"] + sample_gg_feat["features"],
    })
    assert "1168000000" in smoke_cap_s and "4141000000" in smoke_cap_g and len(smoke_cap_g["4141000000"][0]["polys"]) == 2
    assert "1168000000" in smoke_cap_r and "4141000000" in smoke_cap_r and len(smoke_cap_r["4141000000"]) == 2
    # R8-P2-03: 공유 경계 굴곡 내부의 실 카탈로그 단지 좌표 보호 변이 검출(protect_points 비활성 시 보호A동 → 보호B동 오귀속 즉시 적발)!
    from re_desk.catalog import REGION_CATALOG
    prot_cx = REGION_CATALOG["1168000000"]["dongs"][0]["complexes"][0]
    p_lon, p_lat = float(prot_cx["lon"]), float(prot_cx["lat"])
    p_bx = round(p_lon - 0.00022, 5)
    p_bend = round(p_bx + 0.00045, 5)
    p_ring_a = [
        [round(p_bx - 0.01, 5), round(p_lat - 0.005, 5)],
        [p_bx, round(p_lat - 0.005, 5)],
        [p_bend, round(p_lat, 5)],
        [p_bx, round(p_lat + 0.005, 5)],
        [round(p_bx - 0.01, 5), round(p_lat + 0.005, 5)],
        [round(p_bx - 0.01, 5), round(p_lat - 0.005, 5)],
    ]
    p_ring_b = [
        [p_bx, round(p_lat - 0.005, 5)],
        [round(p_bx + 0.01, 5), round(p_lat - 0.005, 5)],
        [round(p_bx + 0.01, 5), round(p_lat + 0.005, 5)],
        [p_bx, round(p_lat + 0.005, 5)],
        [p_bend, round(p_lat, 5)],
        [p_bx, round(p_lat - 0.005, 5)],
    ]
    assert _pip(p_lon, p_lat, p_ring_a) and not _pip(p_lon, p_lat, p_ring_b)
    prot_fc = {
        "type": "FeatureCollection",
        "features": [
            {"type": "Feature", "properties": {"adm_cd2": "1168065000", "adm_nm": "서울특별시 강남구 보호A동"}, "geometry": {"type": "Polygon", "coordinates": [p_ring_a]}},
            {"type": "Feature", "properties": {"adm_cd2": "1168066000", "adm_nm": "서울특별시 강남구 보호B동"}, "geometry": {"type": "Polygon", "coordinates": [p_ring_b]}},
        ],
    }
    prot_s, _, _ = gb.build_capital_topology_from_geojson(prot_fc)
    prot_owners = [d["name"] for d in prot_s["1168000000"] if _pip_polys(p_lon, p_lat, d["polys"])]
    assert prot_owners == ["보호A동"], f"protect_points regression: expected ['보호A동'], got {prot_owners}"
    unprot_s = gb._simplify_dongs_topology(
        {"1168000000": [{"code": "1168065000", "name": "보호A동", "rings": [[tuple(p) for p in p_ring_a]]}, {"code": "1168066000", "name": "보호B동", "rings": [[tuple(p) for p in p_ring_b]]}]},
        default_eps=0.00055,
        min_ring_area=1e-6 * (1 + 1e-6),
        protect_points=None,
    )
    unprot_owners = [d["name"] for d in unprot_s["1168000000"] if _pip_polys(p_lon, p_lat, d["polys"])]
    assert unprot_owners == ["보호B동"], f"Shared-boundary fixture must exercise protect_points: got {unprot_owners}"

    # Rendered .toFixed(2) SVG quadratic Bezier distance check matching PRODUCTION smoothLineToD (raw float projection -> float midpoint -> .toFixed(2))!
    min_lon, min_lat, max_lon, max_lat = geo["meta"]["bounds_all"]
    W_SVG, H_SVG, PAD_SVG = 1000, 740, 28
    COS_LAT = math.cos(math.radians(37.5))
    dx_b = (max_lon - min_lon) * COS_LAT
    dy_b = max_lat - min_lat
    scale_b = min((W_SVG - PAD_SVG * 2) / dx_b, (H_SVG - PAD_SVG * 2) / dy_b)
    ox_b = (W_SVG - dx_b * scale_b) / 2
    oy_b = (H_SVG - dy_b * scale_b) / 2
    meters_per_svg_unit = (111320.0 / scale_b)

    def _proj_svg_raw(lon: float, lat: float) -> tuple[float, float]:
        return (
            ox_b + (lon - min_lon) * COS_LAT * scale_b,
            oy_b + (max_lat - lat) * scale_b,
        )

    def _proj_svg(lon: float, lat: float) -> tuple[float, float]:
        rx, ry = _proj_svg_raw(lon, lat)
        return (round(rx, 2), round(ry, 2))

    def _sample_q(raw_pts: list[tuple[float, float]], steps: int = 24) -> list[tuple[float, float]]:
        # Matches smoothLineToD in re_map.js: round M/Q control/midpoints/L endpoint to 2 decimals AFTER averaging raw floats!
        p_start = (round(raw_pts[0][0], 2), round(raw_pts[0][1], 2))
        out = [p_start]
        n = len(raw_pts)
        if n == 2:
            out.append((round(raw_pts[1][0], 2), round(raw_pts[1][1], 2)))
            return out
        cur = p_start
        for i in range(1, n - 1):
            cx_ = round(raw_pts[i][0], 2)
            cy_ = round(raw_pts[i][1], 2)
            p2 = (round((raw_pts[i][0] + raw_pts[i + 1][0]) / 2.0, 2), round((raw_pts[i][1] + raw_pts[i + 1][1]) / 2.0, 2))
            for s in range(1, steps + 1):
                t = s / steps
                mt = 1.0 - t
                out.append((mt * mt * cur[0] + 2.0 * mt * t * cx_ + t * t * p2[0], mt * mt * cur[1] + 2.0 * mt * t * cy_ + t * t * p2[1]))
            cur = p2
        out.append((round(raw_pts[-1][0], 2), round(raw_pts[-1][1], 2)))
        return out

    def _dist_pt_to_polyline_m(pt: tuple[float, float], curve: list[tuple[float, float]]) -> float:
        px_, py_ = pt
        best_u = 1e9
        for i in range(len(curve) - 1):
            ax, ay = curve[i]
            bx, by = curve[i + 1]
            vx, vy = bx - ax, by - ay
            denom = vx * vx + vy * vy
            t = 0.0 if denom < 1e-18 else max(0.0, min(1.0, ((px_ - ax) * vx + (py_ - ay) * vy) / denom))
            d_ = math.hypot(px_ - (ax + t * vx), py_ - (ay + t * vy))
            if d_ < best_u:
                best_u = d_
        return best_u * meters_per_svg_unit

    han_svg_raw = [_proj_svg_raw(p[0], p[1]) for p in rivers[0]["coords"]]
    han_curve = _sample_q(han_svg_raw, steps=24)
    for rv in rivers[1:]:
        p0_svg = _proj_svg(rv["coords"][0][0], rv["coords"][0][1])
        err_m = _dist_pt_to_polyline_m(p0_svg, han_curve)
        assert err_m < 1.0, f"{rv['id']} rendered confluence error {err_m:.2f}m >= 1.0m"
    for br in bridges:
        b_svg = _proj_svg(br["lon"], br["lat"])
        err_m = _dist_pt_to_polyline_m(b_svg, han_curve)
        assert err_m < 1.0, f"Bridge {br['name']} rendered curve error {err_m:.2f}m >= 1.0m"

    # Clipped water raster connectivity check (P1-04 + P2-A): 왕숙천(통합 2026 영토 내부 직접 포함) + 임진강 76x(비확대 스트로크 32px 정합!) 포함 전 수계(마지막 직선 꼬리 구간 포함) 5m 간격 내부 틈새 0건!
    wangsuk_j = (127.1755, 37.5792)
    imjin_j = (126.997562, 38.000228)

    def _inside_land(lon: float, lat: float) -> bool:
        for r in geo["regions"]:
            if _pip_polys(lon, lat, r["polys"]):
                return True
        for cs in geo.get("clip_seams") or []:
            if _pip(lon, lat, cs["poly"]):
                return True
        return False

    assert _inside_land(*wangsuk_j), "Wangsukcheon junction outside land/clip coverage"
    assert _inside_land(*imjin_j), "Imjin point [126.997562, 38.000228] outside land/clip coverage"

    def _dist_m_ll(a: tuple[float, float], b: tuple[float, float]) -> float:
        return math.hypot((b[0] - a[0]) * 111320.0 * COS_LAT, (b[1] - a[1]) * 111320.0)

    max_sample_step_m = 0.0
    for rv in rivers:
        pts_ll = [(c[0], c[1]) for c in rv["coords"]]
        dense_ll = [pts_ll[0]]
        for idx in range(1, len(pts_ll) - 1):
            p0 = dense_ll[-1] if idx == 1 else (0.5 * (pts_ll[idx - 1][0] + pts_ll[idx][0]), 0.5 * (pts_ll[idx - 1][1] + pts_ll[idx][1]))
            cx_, cy_ = pts_ll[idx]
            p2 = (0.5 * (pts_ll[idx][0] + pts_ll[idx + 1][0]), 0.5 * (pts_ll[idx][1] + pts_ll[idx + 1][1]))
            # Bound max Bezier derivative |B'(t)| <= 2 * max(|C-P0|, |P2-C|) so EVERY step is strictly <= 5.0m!
            max_speed_m = 2.0 * max(_dist_m_ll(p0, (cx_, cy_)), _dist_m_ll((cx_, cy_), p2))
            st_n = max(8, int(math.ceil(max_speed_m / 4.5)))
            for s in range(1, st_n + 1):
                t = s / st_n
                mt = 1.0 - t
                dense_ll.append((mt * mt * p0[0] + 2.0 * mt * t * cx_ + t * t * p2[0], mt * mt * p0[1] + 2.0 * mt * t * cy_ + t * t * p2[1]))
        # Include final straight tail segment (L to last vertex)!
        tail_m = _dist_m_ll(dense_ll[-1], pts_ll[-1])
        tail_n = max(4, int(math.ceil(tail_m / 4.5)))
        tx0, ty0 = dense_ll[-1]
        for s in range(1, tail_n + 1):
            t = s / tail_n
            dense_ll.append((tx0 + t * (pts_ll[-1][0] - tx0), ty0 + t * (pts_ll[-1][1] - ty0)))
        for si in range(len(dense_ll) - 1):
            dm = _dist_m_ll(dense_ll[si], dense_ll[si + 1])
            if dm > max_sample_step_m:
                max_sample_step_m = dm
        flags = [_inside_land(x, y) for x, y in dense_ll]
        fi = next((i for i, f in enumerate(flags) if f), len(dense_ll))
        li = len(dense_ll) - 1 - next((i for i, f in enumerate(reversed(flags)) if f), len(dense_ll))
        assert all(flags[fi : li + 1]), f"Uncovered interior clip gap on {rv['id']}"
    assert max_sample_step_m <= 5.0, f"Geographic river sampling exceeded 5.0m: {max_sample_step_m:.3f}m"

    def _water_components(zoom: float, center_ll: tuple[float, float], size: int, sidos: tuple[str, ...], river_ids: set[str] | None = None, fixed_w_px: int | None = None, main_w_px: int | None = None, trib_w_px: int | None = None) -> int:
        ccx, ccy = _proj_svg_raw(*center_ll)
        to_px = lambda pt: ((pt[0] - ccx) * zoom + size / 2, (pt[1] - ccy) * zoom + size / 2)
        mask = Image.new("L", (size, size), 0)
        md = ImageDraw.Draw(mask)
        for r in geo["regions"]:
            if r["sido"] in sidos:
                for poly in r["polys"]:
                    md.polygon([to_px(_proj_svg(p[0], p[1])) for p in poly], fill=255)
        for cs in geo.get("clip_seams") or []:
            if all(s in sidos for s in cs.get("sidos") or []):
                md.polygon([to_px(_proj_svg(p[0], p[1])) for p in cs["poly"]], fill=255)
        water = Image.new("L", (size, size), 0)
        wd = ImageDraw.Draw(water)
        for rv in rivers:
            if river_ids and rv["id"] not in river_ids:
                continue
            pts_s = [to_px(p) for p in _sample_q([_proj_svg_raw(c[0], c[1]) for c in rv["coords"]], steps=16)]
            if main_w_px is not None and trib_w_px is not None:
                w_px = main_w_px if rv["kind"] == "main" else trib_w_px
            elif fixed_w_px is not None:
                w_px = fixed_w_px
            else:
                w_px = max(3, int(round((5.5 if rv["kind"] == "main" else 3.2) * zoom * 0.55)))
            wd.line(pts_s, fill=255, width=w_px, joint="curve")
        clipped = Image.composite(water, Image.new("L", (size, size), 0), mask)
        px = clipped.load()
        vis = bytearray(size * size)
        comps = 0
        for y in range(size):
            row = y * size
            for x in range(size):
                if px[x, y] > 128 and not vis[row + x]:
                    comps += 1
                    q = deque([(x, y)])
                    vis[row + x] = 1
                    while q:
                        ux, uy = q.popleft()
                        for ddx, ddy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
                            nx, ny = ux + ddx, uy + ddy
                            if 0 <= nx < size and 0 <= ny < size and not vis[ny * size + nx] and px[nx, ny] > 128:
                                vis[ny * size + nx] = 1
                                q.append((nx, ny))
        return comps

    assert _water_components(1.5, (127.11, 37.58), 1600, ("서울", "경기")) == 1
    # R7-P2-05: 9.5x 데스크톱 실서비스 비확대 스트로크(한강 9.5px·지천 4.0px) × 8x 슈퍼샘플링(76px/32px)에서 통합·경기만 모두 왕숙천 합류점 단일 수계!
    assert _water_components(9.5 * 8.0, wangsuk_j, 640, ("서울", "경기"), {"han_river", "wangsukcheon"}, main_w_px=76, trib_w_px=32) == 1
    assert _water_components(9.5 * 8.0, wangsuk_j, 640, ("경기",), {"han_river", "wangsukcheon"}, main_w_px=76, trib_w_px=32) == 1
    # Production non-scaling stroke at 9.5x desktop * 8x supersampling = 32px width!
    assert _water_components(9.5 * 8.0, imjin_j, 640, ("서울", "경기"), {"imjin_river"}, fixed_w_px=32) == 1

    # 3) CSS 계약: 사각 outline 제거(outline: none), 유기적 포커스 링·서울 외곽 경계·이중 스크롤 잠금·커서 추적 툴팁·라이트/다크(알파합성) 미니맵 대비(P2-06+P2-F) 검증!
    re_css = (ROOT / "webapp" / "static" / "css" / "re.css").read_text(encoding="utf-8")
    m_reg_focus = re.search(r"\.re-region-path:focus,[\s\S]*?\{([^}]*)\}", re_css)
    assert m_reg_focus and "outline: none" in m_reg_focus.group(1)
    m_dong_focus = re.search(r"\.re-dong-poly:focus,[\s\S]*?\{([^}]*)\}", re_css)
    assert m_dong_focus and "outline: none" in m_dong_focus.group(1)
    assert ".re-region-ring-focus" in re_css and ".re-seoul-outer-casing" in re_css
    assert ".re-mm-station-dot:focus" in re_css
    assert ".re-map-tooltip.is-following" in re_css and "pointer-events: none" in re_css.split(".re-map-tooltip.is-following")[1].split("}")[0]
    assert "html.re-drawer-locked" in re_css and "overflow: hidden" in re_css.split("html.re-drawer-locked")[1].split("}")[0]

    def _parse_rgb_alpha(val: str) -> tuple[float, float, float, float]:
        val = val.strip()
        if val.startswith("#"):
            h = val.lstrip("#")
            return (int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0, 1.0)
        m = re.match(r"rgba?\(\s*([\d.]+)\s*,\s*([\d.]+)\s*,\s*([\d.]+)(?:\s*,\s*([\d.]+))?\s*\)", val)
        assert m, f"Unparseable color: {val}"
        return (float(m.group(1)) / 255.0, float(m.group(2)) / 255.0, float(m.group(3)) / 255.0, float(m.group(4)) if m.group(4) is not None else 1.0)

    def _rgb_lum(r: float, g: float, b: float) -> float:
        lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in (r, g, b)]
        return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]

    def _cr_over(fg: str, bg: str) -> float:
        fr, fg_, fb, fa = _parse_rgb_alpha(fg)
        br, bg_, bb, _ = _parse_rgb_alpha(bg)
        cr_r = fa * fr + (1.0 - fa) * br
        cr_g = fa * fg_ + (1.0 - fa) * bg_
        cr_b = fa * fb + (1.0 - fa) * bb
        l1, l2 = _rgb_lum(cr_r, cr_g, cr_b), _rgb_lum(br, bg_, bb)
        return (max(l1, l2) + 0.05) / (min(l1, l2) + 0.05)

    light_root = re.search(r":root\s*\{([^}]*)\}", re_css).group(1)
    l_fill = re.search(r"--re-dong-fill:\s*([^;]+);", light_root).group(1)
    l_data = re.search(r"--re-dong-data-fill:\s*([^;]+);", light_root).group(1)
    l_stroke = re.search(r"--re-dong-stroke:\s*([^;]+);", light_root).group(1)
    assert _cr_over(l_stroke, l_fill) >= 3.0, f"Light dong border contrast too low: {_cr_over(l_stroke, l_fill):.2f}"
    assert _cr_over(l_stroke, l_data) >= 3.0, f"Light representative dong border contrast too low: {_cr_over(l_stroke, l_data):.2f}"
    assert _cr_over(l_fill, l_data) >= 1.15, f"Light dong category separation too low: {_cr_over(l_fill, l_data):.2f}"

    dark_root = re.search(r':root\[data-theme="dark"\]\s*\{([^}]*)\}', re_css).group(1)
    d_fill = re.search(r"--re-dong-fill:\s*([^;]+);", dark_root).group(1)
    d_data = re.search(r"--re-dong-data-fill:\s*([^;]+);", dark_root).group(1)
    d_stroke = re.search(r"--re-dong-stroke:\s*([^;]+);", dark_root).group(1)
    d_act_fill = re.search(r"--re-dong-active-fill:\s*([^;]+);", dark_root).group(1)
    d_act_stroke = re.search(r"--re-dong-active-stroke:\s*([^;]+);", dark_root).group(1)
    assert _cr_over(d_stroke, d_fill) >= 3.0, f"Dark dong border contrast too low: {_cr_over(d_stroke, d_fill):.2f}"
    assert _cr_over(d_stroke, d_data) >= 3.0, f"Dark representative dong border contrast too low: {_cr_over(d_stroke, d_data):.2f}"
    assert _cr_over(d_act_stroke, d_act_fill) >= 3.0, f"Dark selected dong border contrast too low: {_cr_over(d_act_stroke, d_act_fill):.2f}"
    assert _cr_over(d_fill, d_data) >= 1.5, f"Dark dong category separation too low: {_cr_over(d_fill, d_data):.2f}"


def test_r29_modal_popup_minimap_landmarks_and_curved_bubble_fit():
    """대형 중앙 모달 팝업(nihonchizu 스타일) + 67개 구·시 동 확장 지도 랜드마크(서울숲·석촌호수·두물머리 등) + 곡선 말풍선 마스크 식자 회귀."""
    re_css = (ROOT / "webapp" / "static" / "css" / "re.css").read_text(encoding="utf-8")
    re_map_js = (ROOT / "webapp" / "static" / "js" / "re_map.js").read_text(encoding="utf-8")
    geo = json.loads((ROOT / "webapp" / "static" / "geo" / "capital_re.json").read_text(encoding="utf-8"))

    # 1) 대형 중앙 모달 및 2단 분할(.re-modal-split) + 크게 확장(.is-map-expanded) + 랜드마크·편의성 스타일
    m_drawer = re.search(r"\.re-drawer\s*\{([^}]+)\}", re_css)
    assert m_drawer and "inset: 0;" in m_drawer.group(1) and "margin: auto;" in m_drawer.group(1)
    assert ".re-modal-split" in re_css and ".re-modal-split.is-map-expanded" in re_css
    assert ".re-mm-lm-pin" in re_css and ".re-mm-lm-lbl" in re_css
    assert ".re-drawer-star-btn" in re_css and ".re-drawer-nav-btn" in re_css
    assert ".re-recent-bar" in re_css and ".re-complex-loan-est" in re_css and ".re-mm-pin-halo" in re_css
    assert "mmDongZoom" in re_map_js and "mmCxZoom" in re_map_js and "mmLmZoom" in re_map_js
    assert "estimateComplexLoanHtml" in re_map_js and "recordRecentRegion" in re_map_js and "toggleReWatchlist" in re_map_js

    # 2) 67/67 구·시 전체 동 확장 지도 랜드마크 커버리지 + 대표 명소(서울숲·석촌호수·올림픽공원·두물머리·세미원) 포함 및 좌표 범위 검증
    m_lm = re.search(r"const MINIMAP_LOCAL_LANDMARKS = Object\.freeze\((\{[\s\S]*?\})\);", re_map_js)
    assert m_lm, "MINIMAP_LOCAL_LANDMARKS missing in re_map.js"
    blocks = dict(re.findall(r'"(\d{10})":\s*\[([\s\S]*?)\]', m_lm.group(1)))
    assert len(blocks) == len(geo["regions"]) == 67
    assert "서울숲" in blocks["1120000000"]
    assert "석촌호수" in blocks["1171000000"] and "올림픽공원" in blocks["1171000000"]
    assert "두물머리·세미원" in blocks["4183000000"] and "용문산·용문사" in blocks["4183000000"]
    for reg in geo["regions"]:
        kb = reg["kb_code"]
        items = re.findall(r'lon:\s*([\d.]+),\s*lat:\s*([\d.]+)', blocks[kb])
        assert len(items) >= 2, f"{reg['name']}({kb}) has fewer than 2 minimap landmarks"
        pts = [pt for poly in reg["polys"] for pt in poly]
        min_lo, max_lo = min(p[0] for p in pts), max(p[0] for p in pts)
        min_la, max_la = min(p[1] for p in pts), max(p[1] for p in pts)
        pad_lo = max(0.024, max_lo - min_lo) * 0.12
        pad_la = max(0.017, max_la - min_la) * 0.14
        for lo_s, la_s in items:
            lo, la = float(lo_s), float(la_s)
            assert (min_lo - pad_lo) <= lo <= (max_lo + pad_lo) and (min_la - pad_la) <= la <= (max_la + pad_la)

    # 3) letter_comic.py 곡선 말풍선 침식 마스크 식자기가 침식 마진(7px) 0px 침범 + 불가 텍스트 명시 거부(ValueError)를 보장하는지 실측
    from PIL import Image, ImageChops, ImageDraw, ImageFilter
    import importlib.util
    spec_mod = importlib.util.spec_from_file_location("letter_comic_mod", ROOT / "scripts" / "letter_comic.py")
    assert spec_mod and spec_mod.loader
    lc = importlib.util.module_from_spec(spec_mod)
    spec_mod.loader.exec_module(lc)

    ov = Image.new("RGB", (260, 180), (40, 60, 80))
    od = ImageDraw.Draw(ov)
    od.ellipse([20, 20, 240, 150], fill=(255, 255, 255), outline=(20, 20, 20), width=4)
    mask_pts, body_box = lc._flood_bubble_interior(ov, (130, 85))
    fp = lc.resolve_font("comic")
    txt = "트럼프 AI칩 규제,\nS&P 신용등급\n강등까지…"
    bx0, by0, bx1, by1 = body_box
    f_obj, used_sz, (fcx, fcy), fit_ok = lc._fit_font_size_in_mask(
        txt, fp, mask_pts, ((bx0 + bx1) / 2.0, (by0 + by1) / 2.0),
        (bx1 - bx0) * 0.88, (by1 - by0) * 0.82, 26, min_size=10, spacing=4, margin_px=7,
    )
    assert fit_ok is True and 12 <= used_sz < 26, f"Expected shrunk curved-fit font size, got {used_sz}, fit_ok={fit_ok}"
    rendered = Image.new("RGBA", ov.size, (0, 0, 0, 0))
    lc.draw_rotated_multiline(rendered, txt, f_obj, (0, 0, 0, 255), (fcx, fcy), spacing=4)
    alpha = rendered.split()[3]
    raw_mask = Image.new("L", ov.size, 0)
    rmpx = raw_mask.load()
    for mx, my in mask_pts:
        rmpx[mx, my] = 255
    eroded_mask = raw_mask.filter(ImageFilter.MinFilter(size=7 * 2 + 1))
    eroded_outside = ImageChops.invert(eroded_mask)
    _, max_eroded_leak = ImageChops.multiply(alpha, eroded_outside).getextrema()
    assert max_eroded_leak <= 24, f"Text leaked outside 7px eroded curved oval mask (alpha={max_eroded_leak})"

    # P2-08: 회전(angle=12) 말풍선 침식 7px 무침범 + 불가능하게 긴 문구는 fits_ok=False 및 letter_comic ValueError 명시 거부!
    f_rot, sz_rot, (rcx, rcy), rot_ok = lc._fit_font_size_in_mask(
        txt, fp, mask_pts, ((bx0 + bx1) / 2.0, (by0 + by1) / 2.0),
        (bx1 - bx0) * 0.88, (by1 - by0) * 0.82, 26, min_size=10, spacing=4, angle_deg=12.0, margin_px=7,
    )
    assert rot_ok is True and sz_rot >= 10
    rot_rgba = Image.new("RGBA", ov.size, (0, 0, 0, 0))
    lc.draw_rotated_multiline(rot_rgba, txt, f_rot, (0, 0, 0, 255), (rcx, rcy), angle_deg=12.0, spacing=4)
    _, max_rot_leak = ImageChops.multiply(rot_rgba.split()[3], eroded_outside).getextrema()
    assert max_rot_leak <= 24, f"Rotated text leaked outside 7px eroded mask (alpha={max_rot_leak})"

    _, _, _, bad_fit_ok = lc._fit_font_size_in_mask(
        "초장문 테스트 텍스트가 매우 작은 말풍선 안에 절대로 들어가지 못해야 합니다",
        fp, mask_pts, ((bx0 + bx1) / 2.0, (by0 + by1) / 2.0),
        (bx1 - bx0) * 0.88, (by1 - by0) * 0.82, 26, min_size=22, spacing=4, margin_px=7,
    )
    assert bad_fit_ok is False
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        in_p = Path(td) / "raw.png"
        out_p = Path(td) / "out.png"
        ov.save(in_p)
        bad_spec = {"bubbles": [{"seed": [130, 85], "text": "초장문 테스트 텍스트가 매우 작은 말풍선 안에 절대로 들어가지 못해야 합니다", "font_size": 26, "min_size": 22, "margin_px": 7}]}
        with pytest.raises(ValueError, match="exceeds eroded bubble mask"):
            lc.letter_comic(in_p, bad_spec, out_p)
        ok_spec = {"bubbles": [{"seed": [130, 85], "text": "초장문 테스트 텍스트가 매우 작은 말풍선 안에 절대로 들어가지 못해야 합니다", "font_size": 26, "min_size": 22, "margin_px": 7, "allow_overflow": True}]}
        rep_ov = lc.letter_comic(in_p, ok_spec, out_p)
        assert rep_ov["bubbles"][0]["mask_fit_ok"] is False

    # R30-07: 실제 2026-12-17 버블 #6(기울기·정수 스냅 경계 케이스)에서도 프로브와 최종 draw_rotated_multiline 래스터가 100% 비트 일치(침식 외부 누출 <= 24)!
    dec17_spec_p = ROOT / "data" / "comics" / "2026-12-17" / "letter_spec.json"
    dec17_raw_p = ROOT / "data" / "comics" / "2026-12-17" / "raw_sheet.jpg"
    if dec17_spec_p.exists() and dec17_raw_p.exists():
        d17_spec = json.loads(dec17_spec_p.read_text(encoding="utf-8"))
        d17_img = Image.open(dec17_raw_p).convert("RGB")
        b6 = d17_spec["bubbles"][5]
        m6, bb6 = lc._flood_bubble_interior(d17_img, tuple(b6["seed"]))
        f6, sz6, (cx6, cy6), ok6 = lc._fit_font_size_in_mask(
            b6["text"], lc.resolve_font(b6.get("font", "comic")), m6,
            ((bb6[0] + bb6[2]) / 2.0, (bb6[1] + bb6[3]) / 2.0),
            (bb6[2] - bb6[0]) * float(b6.get("width_ratio", 0.88)),
            (bb6[3] - bb6[1]) * float(b6.get("height_ratio", 0.82)),
            int(b6.get("font_size", 21)), min_size=int(b6.get("min_size", 10)),
            spacing=int(b6.get("spacing", 5)), angle_deg=float(b6.get("angle", 0.0)),
            margin_px=int(b6.get("margin_px", 7)), dx=float(b6.get("dx", 0)), dy=float(b6.get("dy", 0)),
            lock_center=("center" in b6),
        )
        assert ok6 is True
        r6 = Image.new("RGBA", d17_img.size, (0, 0, 0, 0))
        lc.draw_rotated_multiline(r6, b6["text"], f6, (0, 0, 0, 255), (cx6, cy6), angle_deg=float(b6.get("angle", 0.0)), spacing=int(b6.get("spacing", 5)))
        rm6 = Image.new("L", d17_img.size, 0)
        rm6px = rm6.load()
        for mx, my in m6:
            rm6px[mx, my] = 255
        er6 = rm6.filter(ImageFilter.MinFilter(size=int(b6.get("margin_px", 7)) * 2 + 1))
        _, leak6 = ImageChops.multiply(r6.split()[3], ImageChops.invert(er6)).getextrema()
        assert leak6 <= 24, f"R30-07 regression: Dec 17 bubble #6 final render leaked alpha={leak6} outside eroded mask"

    # 4) P2-06 + P2-07: 스크리너 8개 열 × 2방향(16개 정렬 옵션, signal_asc·dd2y_desc 포함) + 카드 오류 재시도 + 모바일 관심 버튼
    re_scr_html = (ROOT / "webapp" / "templates" / "re_screener.html").read_text(encoding="utf-8")
    re_desk_js = (ROOT / "webapp" / "static" / "js" / "re_desk.js").read_text(encoding="utf-8")
    for opt in (
        "wow_desc", "wow_asc", "signal_desc", "signal_asc", "y1_desc", "y1_asc",
        "dd2y_asc", "dd2y_desc", "price_asc", "price_desc", "jr_desc", "jr_asc",
        "gap_asc", "gap_desc", "gbd_asc", "gbd_desc",
    ):
        assert f'value="{opt}"' in re_scr_html, f"Missing sort option {opt} in re_screener.html"
    assert "re-scr-retry-card" in re_desk_js and "reloadWatchlistFromStorage" in re_desk_js

    # 5) P1-01 + P2-01..P2-07 + P2-09: Node 행위 실측 (212단지 DSR·성남 중원구 랜드마크 비겹침·취소 요청 샤드 보존·동 더블클릭 줌·교차탭 관심 동기화·포커스 복원·16정렬·카드 재시도)!
    argv_node = _find_node_argv()
    if argv_node and argv_node[0] == "wsl":
        assert argv_node[2].startswith("/"), f"Expected resolved absolute WSL node path, got {argv_node}"
    if argv_node:
        active_dir = RC.active_release_dir()
        assert active_dir is not None
        js_r29 = r"""
        const fs = require("fs");
        const path = require("path");
        const vm = require("vm");
        const ROOT = process.cwd();
        const ACTIVE = process.env.RE_ACTIVE_DIR;
        const deskSrc = fs.readFileSync(path.join(ROOT, "webapp/static/js/re_desk.js"), "utf8");
        const mapSrc = fs.readFileSync(path.join(ROOT, "webapp/static/js/re_map.js"), "utf8");
        const geoMain = JSON.parse(fs.readFileSync(path.join(ROOT, "webapp/static/geo/capital_re.json"), "utf8"));
        const ggDongs = JSON.parse(fs.readFileSync(path.join(ROOT, "webapp/static/geo/gyeonggi_dongs.json"), "utf8")).by_gu;
        const regionsIdx = JSON.parse(fs.readFileSync(path.join(ACTIVE, "regions_index.json"), "utf8"));
        const detailsByBkt = {};
        const allDetails = {};
        for (let i = 0; i < 16; i++) {
          const bk = String(i).padStart(2, "0");
          const obj = JSON.parse(fs.readFileSync(path.join(ACTIVE, `details/${bk}.json`), "utf8"));
          detailsByBkt[bk] = obj;
          Object.assign(allDetails, obj);
        }

        // P1-01 + R30 exact annuity ceiling: 212/212 단지 DSR·LTV·시가별 상한·원 단위 일치 + 실제 렌더링 HTML 부족현금 검증!
        const ctx = { window: {}, document: { readyState: "loading", addEventListener() {}, querySelectorAll() { return []; }, getElementById() { return null; } }, localStorage: { getItem() { return null; }, setItem() {} }, console, Math, Number, String, Array, Object, JSON, Set, Map, Date, isFinite, isNaN, parseFloat, parseInt };
        ctx.window.addEventListener = () => {};
        ctx.window.dispatchEvent = () => {};
        vm.runInNewContext(deskSrc, ctx);
        const bundle = ctx.window.computeRegionBudgetBundle({ cashEok: 4.0, incomeMan: 10000, baseRate: 4.4, years: 30, loanType: "periodic", ltvMode: "first", otherAnnualMan: 0, closingPct: 3.0 });
        // Independent exact mathematical annuity ceiling (stressRate = 4.4 + 3.0*0.4 = 5.6%, DSR 40% of 10,000만 = 4,000만/년)
        const rStressM = (5.6 / 100) / 12, nM = 360;
        const exactAnnuityDsrWon = (40000000 / 12) * ((Math.pow(1 + rStressM, nM) - 1) / (rStressM * Math.pow(1 + rStressM, nM)));
        let totalCx = 0, dsrViolations = 0, falseCashOnly = 0;
        let namseoulEst = null, anseongEst = null;
        for (const det of Object.values(allDetails)) {
          for (const d of det.dongs || []) {
            for (const cx of d.complexes || []) {
              totalCx++;
              const est = ctx.window.estimateReComplexMortgage(cx.sale_eok, det.reg_status, bundle);
              if (est.estLoanWon > exactAnnuityDsrWon) dsrViolations++;
              if (est.cashOnly && est.loanNeededWon > 0) falseCashOnly++;
              if (cx.name.includes("남서울 힐스테이트")) namseoulEst = est;
              if (cx.name.includes("우방아이유쉘") && det.name.includes("안성")) anseongEst = est;
            }
          }
        }
        // Extract actual estimateComplexLoanHtml from re_map.js and verify rendered HTML disclosures
        const fShIdx = mapSrc.indexOf("function formatShortfallWon(");
        const fEstEnd = mapSrc.indexOf("\n  /* 동별 확장 지도 전용", fShIdx);
        const estimateComplexLoanHtml = new Function("window", mapSrc.slice(fShIdx, fEstEnd) + "\nreturn estimateComplexLoanHtml;")({
          __RE_BUDGET_BUNDLE: bundle,
          estimateReComplexMortgage: ctx.window.estimateReComplexMortgage,
          computeReMonthlyPayment: ctx.window.computeReMonthlyPayment,
        });
        const namseoulHtml = estimateComplexLoanHtml(9.64, "regulated");
        const anseongHtml = estimateComplexLoanHtml(3.90, "non_regulated");

        // P2-02 + P2-03: 성남시 중원구(4113300000) 은행식물원 비겹침 + 랜드마크 라벨 표시 + 매칭 동 더블클릭 줌(1.6x)!
        const detJw = allDetails["4113300000"];
        class FakeEl {
          constructor(tag) { this.tagName = tag; this.attrs = {}; this.children = []; this.textContent = ""; this.innerHTML = ""; this._ev = {}; this.classList = { _s: new Set(), add(...a){a.forEach(x=>this._s.add(x));}, remove(...a){a.forEach(x=>this._s.delete(x));}, toggle(x,f){const o=f===undefined?!this._s.has(x):Boolean(f); o?this._s.add(x):this._s.delete(x); return o;}, contains(x){return this._s.has(x);} }; }
          setAttribute(k, v) { this.attrs[k] = String(v); if (k === "class") { this.classList._s = new Set(String(v).split(/\s+/).filter(Boolean)); } }
          getAttribute(k) { return this.attrs[k] ?? null; }
          removeAttribute(k) { delete this.attrs[k]; }
          appendChild(c) { this.children.push(c); return c; }
          addEventListener(t, fn) { (this._ev[t] = this._ev[t] || []).push(fn); }
          dispatch(t, ev = {}) { (this._ev[t] || []).forEach(fn => fn({ type: t, stopPropagation(){}, preventDefault(){}, ...ev })); }
          getBoundingClientRect() { return this.tagName === "svg" ? { left: 0, top: 0, width: 640, height: 365 } : { left: 0, top: 0, width: 640, height: 420 }; }
        }
        const mmDoc = { createElementNS: (ns, t) => new FakeEl(t), createElement: (t) => new FakeEl(t), documentElement: { getAttribute: () => null } };
        const mmState = { geo: geoMain, selectedComplexName: null, mmView: null };
        const svgEl = (t, a, txt) => { const e = new FakeEl(t); if (a) Object.entries(a).forEach(([k, v]) => { if (v != null) e.setAttribute(k, v); }); if (txt != null) e.textContent = String(txt); return e; };
        const polyToD = (ps, pr) => (ps || []).map((r) => r.map((pt, i) => (i ? "L" : "M") + pr(pt[0], pt[1]).map((v) => v.toFixed(1)).join(",")).join("") + "Z").join("");
        const lineToD = (cs, pr) => (cs || []).map((pt, i) => (i ? "L" : "M") + pr(pt[0], pt[1]).map((v) => v.toFixed(1)).join(",")).join("");
        const rectsOverlap = (a, b) => !(a.x + a.w <= b.x || b.x + b.w <= a.x || a.y + a.h <= b.y || b.y + b.h <= a.y);
        const COS_LAT = Math.cos((37.5 * Math.PI) / 180);
        const mLms = mapSrc.match(/const MINIMAP_LOCAL_LANDMARKS = Object\.freeze\(\{[\s\S]*?\}\);/)[0];
        const iS = mapSrc.indexOf("function renderDongMinimap(");
        const iE = mapSrc.indexOf("\n  function ", iS + 30);
        let box = new FakeEl("div");
        const selectDongInDrawer = (det, polys, dName) => {
          box = new FakeEl("div");
          renderDongMinimap(box, det, polys, dName);
        };
        const renderDongMinimap = new Function(
          "document", "window", "state", "svgEl", "polyToD", "lineToD", "rectsOverlap", "COS_LAT", "selectDongInDrawer",
          mLms + "\n" + mapSrc.slice(iS, iE) + "\nreturn renderDongMinimap;"
        )(mmDoc, { innerWidth: 1366 }, mmState, svgEl, polyToD, lineToD, rectsOverlap, COS_LAT, selectDongInDrawer);
        renderDongMinimap(box, detJw, ggDongs["4113300000"], null);
        const gInner = box.children[0].children[1];
        const gLm = gInner.children.find(c => (c.attrs.class || "").includes("re-mm-landmarks"));
        const gCallouts = gInner.children[gInner.children.length - 1];
        const parseTS = (tr) => {
          const mt = (tr || "").match(/translate\(\s*([^,\s)]+)[,\s]+([^)]+)\)/);
          const ms = (tr || "").match(/scale\(\s*([^,\s)]+)/);
          return { tx: mt ? parseFloat(mt[1]) : 0, ty: mt ? parseFloat(mt[2]) : 0, sx: ms ? parseFloat(ms[1]) : 1 };
        };
        const mmTW = (s, fs) => { let w = 0; for (const ch of String(s || "")) w += ch.charCodeAt(0) > 0x2e80 ? fs * 1.06 : fs * 0.64; return w; };
        const lmBoxes = (gLm ? gLm.children[0].children : []).map(g => {
          const t = parseTS(g.attrs.transform);
          return { name: g.attrs["data-mm-landmark"], x: t.tx - 4.0, y: t.ty - 4.0, w: 8.0, h: 8.0 };
        });
        const jwLmLblCount = gLm ? gLm.children[1].children.length : 0;
        let jwLmHits = 0;
        for (const t of gCallouts.children.filter(c => c.tagName === "text")) {
          const tr = parseTS(t.attrs.transform);
          const fs = 12 * tr.sx;
          const tw = mmTW(t.textContent, fs);
          const bx = { x: tr.tx - tw / 2, y: tr.ty - fs * 0.96, w: tw, h: fs * 1.24 };
          for (const lb of lmBoxes) if (rectsOverlap(bx, lb)) jwLmHits++;
        }
        // P2-03 + R30-02: (a) 키보드 Enter 활성화는 더블클릭 타이머 미오염, (b) 1× 매칭 동 더블클릭 1.6× 확대, (c) 5× 고배율에서 자동 패닝으로 커서 아래 다른 동(매칭/미매칭)이 와도 동일 화면 좌표 2회차 클릭 시 1× 리셋!
        const findPolys = (root) => {
          const matched = [], unmatched = [];
          const walk = (n) => {
            if (!n) return;
            if (n.tagName === "path" && (n.attrs.class || "").includes("re-dong-poly")) {
              if ((n.attrs.class || "").includes("has-data")) matched.push(n);
              else unmatched.push(n);
            }
            (n.children || []).forEach(walk);
          };
          walk(root);
          return { matched, unmatched };
        };
        const p0s = findPolys(box);
        const kBeforeDbl = mmState.mmView ? mmState.mmView.k : 1;
        // Keydown Enter must NOT seed click timer -> subsequent single mouse click stays 1x!
        if (p0s.matched[0]) p0s.matched[0].dispatch("keydown", { key: "Enter" });
        const pAfterKb = findPolys(box);
        if (pAfterKb.matched[0]) pAfterKb.matched[0].dispatch("click", { clientX: 80, clientY: 90 });
        const kAfterKbThenClick = mmState.mmView ? mmState.mmView.k : 1;
        // Second click on same matched dong -> zooms to 1.6x!
        const p2s = findPolys(box);
        if (p2s.matched[0]) p2s.matched[0].dispatch("click", { clientX: 80, clientY: 90 });
        const kAfterDbl = mmState.mmView ? mmState.mmView.k : 1;
        // R30-02: At 5x zoom in 중원구, 1st click on matched dong at (40,110) then 2nd click at SAME (40,110) landing on a DIFFERENT dong resets to 1x!
        mmState.mmView = { kb: "4113300000", k: 5.0, tx: -1320, ty: -430, h: 365 };
        box = new FakeEl("div");
        renderDongMinimap(box, detJw, ggDongs["4113300000"], null);
        const p5xA = findPolys(box);
        if (p5xA.matched[0]) p5xA.matched[0].dispatch("click", { clientX: 40, clientY: 110 });
        const p5xB = findPolys(box);
        const diffTarget = p5xB.matched.find(el => el.attrs["data-admin-dong"] !== p5xA.matched[0].attrs["data-admin-dong"]) || p5xB.unmatched[0];
        if (diffTarget) diffTarget.dispatch("click", { clientX: 40, clientY: 110 });
        const kAfter5xShiftDbl = mmState.mmView ? mmState.mmView.k : 5.0;
        // R31-03: Unmatched dong keyboard Enter clears pending click timer -> subsequent single mouse click at 5x MUST NOT reset!
        mmState.mmView = { kb: "4113300000", k: 5.0, tx: -1320, ty: -430, h: 365 };
        box = new FakeEl("div");
        renderDongMinimap(box, detJw, ggDongs["4113300000"], null);
        const p5xKb1 = findPolys(box);
        if (p5xKb1.matched[0]) p5xKb1.matched[0].dispatch("click", { clientX: 40, clientY: 110 });
        const p5xKb2 = findPolys(box);
        if (p5xKb2.unmatched[0]) p5xKb2.unmatched[0].dispatch("keydown", { key: "Enter" });
        if (p5xKb2.matched[0]) p5xKb2.matched[0].dispatch("click", { clientX: 40, clientY: 110 });
        const kAfterUnmatchedKb = mmState.mmView ? mmState.mmView.k : 1.0;
        // R31-04: Adjacent dong clicks within 10px at 1x WITHOUT viewport shift MUST NOT become double-click!
        const seoulDongsAll = JSON.parse(fs.readFileSync(path.join(ROOT, "webapp/static/geo/seoul_dongs.json"), "utf8")).by_gu;
        const detSeocho = allDetails["1165000000"];
        mmState.mmView = null;
        mmState._lastDongPolyClick = null;
        box = new FakeEl("div");
        renderDongMinimap(box, detSeocho, seoulDongsAll["1165000000"], null);
        const scP1 = findPolys(box).matched.find(el => el.attrs["data-admin-dong"] === "반포본동");
        if (scP1) scP1.dispatch("click", { clientX: 108, clientY: 94 });
        const scP2 = findPolys(box).matched.find(el => el.attrs["data-admin-dong"] === "방배본동");
        if (scP2) scP2.dispatch("click", { clientX: 108, clientY: 103 });
        const kAfterAdj1xClicks = mmState.mmView ? mmState.mmView.k : 1;

        // R30-01 + R31-01 + R31-02: 모바일 330×256, 1× 전 67개 구·시 기본 가격 라벨 >= 116(일산서구·수지구·화성시 활성동 포함) + gCallouts·gAnchors 모두 랜드마크 비접촉(서초구 반포한강공원·수지구 수지생태공원 0건)!
        const mobMmDoc = {
          createElementNS: (ns, t) => {
            const el = new FakeEl(t);
            el.getBoundingClientRect = () => (t === "svg" ? { left: 0, top: 0, width: 330, height: 256 } : { left: 0, top: 0, width: 330, height: 300 });
            return el;
          },
          createElement: (t) => new FakeEl(t),
          documentElement: { getAttribute: () => null },
        };
        const sujiState = { geo: geoMain, selectedComplexName: null, mmView: null };
        const renderMobMm = new Function(
          "document", "window", "state", "svgEl", "polyToD", "lineToD", "rectsOverlap", "COS_LAT", "selectDongInDrawer",
          mLms + "\n" + mapSrc.slice(iS, iE) + "\nreturn renderDongMinimap;"
        )(mobMmDoc, { innerWidth: 375 }, sujiState, (t, a, txt) => {
          const e = mobMmDoc.createElementNS("", t);
          if (a) Object.entries(a).forEach(([k, v]) => { if (v != null) e.setAttribute(k, v); });
          if (txt != null) e.textContent = String(txt);
          return e;
        }, polyToD, lineToD, rectsOverlap, COS_LAT, () => {});
        const segDist = (ax, ay, bx, by, px, py) => {
          const dx = bx - ax, dy = by - ay, l2 = dx * dx + dy * dy;
          const t = l2 > 0 ? Math.max(0, Math.min(1, ((px - ax) * dx + (py - ay) * dy) / l2)) : 0;
          return Math.hypot(px - (ax + t * dx), py - (ay + t * dy));
        };
        let mob67TotalLabels = 0, mob67AllLeaderHits = 0, ilsanMobLabels = 0, sujiMobLabels = 0, hwaseongActLabels = 0;
        for (const [kb_, det_] of Object.entries(allDetails)) {
          sujiState.mmView = null;
          const b_ = new FakeEl("div");
          const ps_ = seoulDongsAll[kb_] || ggDongs[kb_] || null;
          renderMobMm(b_, det_, ps_, null);
          const gi_ = b_.children[0].children[1];
          const glm_ = gi_.children.find(c => (c.attrs.class || "").includes("re-mm-landmarks"));
          const ganc_ = gi_.children[gi_.children.length - 3];
          const gcal_ = gi_.children[gi_.children.length - 1];
          const lms_ = (glm_ ? glm_.children[0].children : []).map(g => { const t = parseTS(g.attrs.transform); return { x: t.tx, y: t.ty }; });
          const txts_ = gcal_.children.filter(c => c.tagName === "text");
          mob67TotalLabels += txts_.length;
          if (kb_ === "4128700000") ilsanMobLabels = txts_.length;
          if (kb_ === "4146500000") sujiMobLabels = txts_.length;
          for (const ln of [...gcal_.children, ...ganc_.children].filter(c => c.tagName === "line")) {
            const x1 = parseFloat(ln.attrs.x1), y1 = parseFloat(ln.attrs.y1), x2 = parseFloat(ln.attrs.x2), y2 = parseFloat(ln.attrs.y2);
            for (const lm of lms_) if (segDist(x1, y1, x2, y2, lm.x, lm.y) <= 4.5) mob67AllLeaderHits++;
          }
          if (kb_ === "4159000000") {
            sujiState.mmView = null;
            const bH = new FakeEl("div");
            const dH = (det_.dongs.find(d => d.name.includes("반송") || d.name.includes("병점")) || det_.dongs[0]).name;
            renderMobMm(bH, det_, ps_, dH);
            const giH = bH.children[0].children[1];
            hwaseongActLabels = giH.children[giH.children.length - 1].children.filter(c => c.tagName === "text").length;
          }
        }
        const sujiLeaderHits = mob67AllLeaderHits;

        // P2-04 + P2-06 + P2-07: Screener 16 sorts, card retry, mobile star in .re-scr-name, cross-tab watchlist read-modify-write!
        (async () => {
          const store = new Map([["re_watchlist_v1", JSON.stringify(["1168000000"])]]);
          const ls = {
            getItem: (k) => store.has(k) ? store.get(k) : null,
            setItem: (k, v) => store.set(k, String(v)),
            removeItem: (k) => store.delete(k),
          };
          const winL = new Map();
          const byId = {};
          const mkS = (tag, id = "") => {
            const e = {
              tagName: tag.toUpperCase(), id, attrs: {}, children: [], value: "", hidden: false, style: {}, _ev: {}, _c: new Set(), isConnected: true,
              classList: {
                add(...a){ a.forEach(x => e._c.add(x)); },
                remove(...a){ a.forEach(x => e._c.delete(x)); },
                toggle(x, f){ const on = f === undefined ? !e._c.has(x) : Boolean(f); on ? e._c.add(x) : e._c.delete(x); return on; },
                contains(x){ return e._c.has(x); },
              },
              setAttribute(k, v){ e.attrs[k] = String(v); if (k === "id") { e.id = String(v); byId[e.id] = e; } if (k === "class") { e._c = new Set(String(v).split(/\s+/).filter(Boolean)); } },
              getAttribute(k){ return e.attrs[k] ?? null; },
              removeAttribute(k){ delete e.attrs[k]; },
              appendChild(c){ e.children.push(c); return c; },
              addEventListener(t, fn){ (e._ev[t] = e._ev[t] || []).push(fn); },
              dispatch(t, ev = {}){ (e._ev[t] || []).forEach(fn => fn({ type: t, target: e, stopPropagation(){}, preventDefault(){}, ...ev })); },
              focus(){ sDoc.activeElement = e; },
              querySelectorAll(sel){
                const out = [];
                const walk = (n) => {
                  for (const c of n.children || []) {
                    const mAttr = sel.match(/^\[([^=\]]+)="([^"]+)"\]$/);
                    if (mAttr && c.attrs[mAttr[1]] === mAttr[2]) out.push(c);
                    else if (sel === "[data-re-star]" && c.attrs["data-re-star"]) out.push(c);
                    else if (sel === "[data-sort-col]" && c.attrs["data-sort-col"]) out.push(c);
                    else if (sel === "[data-re-view]" && c.attrs["data-re-view"]) out.push(c);
                    else if (sel === ".re-scr-open-btn" && c._c.has("re-scr-open-btn")) out.push(c);
                    walk(c);
                  }
                };
                walk(e); return out;
              },
              querySelector(sel){ return e.querySelectorAll(sel)[0] || null; },
              closest(){ return null; },
            };
            Object.defineProperty(e, "innerHTML", {
              configurable: true,
              get(){ return e._ih || ""; },
              set(v){
                e._ih = String(v); e.children = [];
                for (const bm of e._ih.matchAll(/<button([^>]*)>([\s\S]*?)<\/button>/g)) {
                  const b = mkS("button");
                  for (const am of bm[1].matchAll(/([a-zA-Z0-9_-]+)="([^"]*)"/g)) b.setAttribute(am[1], am[2]);
                  e.appendChild(b);
                }
              },
            });
            if (id) byId[id] = e;
            return e;
          };
          const tbody = mkS("tbody", "re-screener-tbody");
          const cards = mkS("div", "re-screener-cards");
          const tblWrap = mkS("div", "re-table-wrap");
          const tableEl = mkS("table", "re-screener-table");
          const viewSw = mkS("div", "re-scr-view-switch");
          const btnTbl = mkS("button"); btnTbl.setAttribute("data-re-view", "table"); viewSw.appendChild(btnTbl);
          const btnCard = mkS("button"); btnCard.setAttribute("data-re-view", "card"); viewSw.appendChild(btnCard);
          const countEl = mkS("span", "re-screener-count");
          const sortEl = mkS("select", "re-f-sort"); sortEl.value = "wow_desc";
          const qEl = mkS("input", "re-f-q");
          const thead = mkS("thead");
          const cols = ["signal", "price", "jr", "gap", "wow", "y1", "dd2y", "gbd"];
          const colBtns = {};
          cols.forEach(c => { const b = mkS("button"); b.setAttribute("data-sort-col", c); thead.appendChild(b); colBtns[c] = b; });
          tableEl.appendChild(thead); tableEl.appendChild(tbody);
          tbody.closest = (s) => (s === "table" ? tableEl : null);
          const sDoc = {
            readyState: "complete", body: mkS("body"), activeElement: null,
            getElementById: (id) => byId[id] || null,
            querySelector: (s) => (s === "#re-screener-tbody" ? tbody : null),
            querySelectorAll: () => [],
            addEventListener(){},
          };
          sDoc.body.setAttribute("data-static-build", "1");
          let failOnce = true;
          let customWatchEvents = 0;
          const sWin = {
            innerWidth: 1366,
            __RE_STATE: { regionsList: [], regionsReady: false, regionsError: true },
            retryLoadReRegions: async () => {
              failOnce = false;
              sWin.__RE_STATE = { regionsList: regionsIdx.items, regionsReady: true, regionsError: false };
              (winL.get("re-regions-loaded") || []).forEach(fn => fn({ detail: { ok: true, count: regionsIdx.items.length } }));
              return true;
            },
            addEventListener: (t, fn) => { if (!winL.has(t)) winL.set(t, []); winL.get(t).push(fn); },
            dispatchEvent: (ev) => { if (ev && ev.type === "re:watchlistchange") customWatchEvents++; (winL.get(ev.type) || []).forEach(fn => fn(ev)); },
            matchMedia: () => ({ matches: false, addEventListener(){} }),
          };
          class CE { constructor(type, init){ this.type = type; this.detail = init && init.detail; } }
          vm.runInNewContext(deskSrc, {
            window: sWin, document: sDoc, console, localStorage: ls, URLSearchParams, CustomEvent: CE,
            fetch: async () => (failOnce ? { ok: false, status: 503 } : { ok: true, status: 200, json: async () => regionsIdx }),
            setTimeout, clearTimeout, Array, Object, Number, String, Math, Boolean, Set, Map, Date,
          });
          await new Promise(r => setTimeout(r, 30));
          // P2-07: Switch to card view while loadError=true -> #re-scr-retry-card exists and retries cleanly!
          btnCard.dispatch("click");
          const retryCardBtn = byId["re-scr-retry-card"];
          const hasCardRetry = Boolean(retryCardBtn);
          if (retryCardBtn) { retryCardBtn.focus(); retryCardBtn.dispatch("click"); }
          await new Promise(r => setTimeout(r, 30));
          const cardRetryRestored = Boolean(sDoc.activeElement && sDoc.activeElement._c && sDoc.activeElement._c.has("re-scr-open-btn") && cards.children.includes(sDoc.activeElement));
          btnTbl.dispatch("click");
          // P2-07: Verify .star-btn is inside td.re-scr-name (not hidden td.re-scr-rank)
          const starInNameCell = /<td class="td-stock re-scr-name"(?:(?!<\/td>)[\s\S])*?<button type="button" class="star-btn/.test(tbody.innerHTML)
            && !/<td class="td-rank re-scr-rank"(?:(?!<\/td>)[\s\S])*?star-btn/.test(tbody.innerHTML);
          // P2-06: Click all 8 column sort buttons twice -> verify signal_asc and dd2y_desc work and sort reverses!
          const sortRes = {};
          for (const c of cols) {
            colBtns[c].dispatch("click");
            const firstSort = sortEl.value;
            const firstRow1 = (tbody.innerHTML.match(/data-open-re-region="(\d{10})"/) || [])[1];
            colBtns[c].dispatch("click");
            const secondSort = sortEl.value;
            const secondRow1 = (tbody.innerHTML.match(/data-open-re-region="(\d{10})"/) || [])[1];
            sortRes[c] = { firstSort, secondSort, changed: firstSort !== secondSort && firstRow1 !== secondRow1 };
          }
          // R30-03 + R30-06: (a) True concurrent multi-tab interleaving (Tab B writes item:1120000000="1" + stale legacy array) -> Tab A clicks 1111000000 -> ALL 3 preserved! (b) In-place star update keeps focused button connected without innerHTML rebuild!
          ls.setItem("re_watchlist_item_v1:1120000000", "1");
          ls.setItem("re_watchlist_v1", JSON.stringify(["1168000000", "1120000000"]));
          const starBtn1111 = tbody.children.find(c => c.attrs["data-re-star"] === "1111000000");
          if (starBtn1111) starBtn1111.focus();
          const ihBeforeStar = tbody._ih;
          tbody.dispatch("click", { target: { closest: (s) => (s === "[data-re-star]" ? starBtn1111 : null) } });
          const starInPlaceKeptFocus = Boolean(starBtn1111 && sDoc.activeElement === starBtn1111 && tbody._ih === ihBeforeStar && starBtn1111.getAttribute("aria-pressed") === "true");
          const savedAfterCrossTab = JSON.parse(ls.getItem("re_watchlist_v1") || "[]").sort();
          // R30-03 concurrent remove + add interleaving: Tab B removes 1168000000 ("0") while legacy array still lists it!
          ls.setItem("re_watchlist_item_v1:1168000000", "0");
          ls.setItem("re_watchlist_v1", JSON.stringify(["1168000000", "1120000000"]));
          const starBtn1150 = tbody.children.find(c => c.attrs["data-re-star"] === "1150000000");
          tbody.dispatch("click", { target: { closest: (s) => (s === "[data-re-star]" ? starBtn1150 : null) } });
          const savedAfterConcRmAdd = JSON.parse(ls.getItem("re_watchlist_v1") || "[]").sort();
          // R30-05: Blocked localStorage (setItem throws) preserves in-memory star toggle in screener!
          const origSetItem = ls.setItem;
          ls.setItem = () => { throw new Error("SecurityError: storage blocked"); };
          const starBtn1165 = tbody.children.find(c => c.attrs["data-re-star"] === "1165000000");
          tbody.dispatch("click", { target: { closest: (s) => (s === "[data-re-star]" ? starBtn1165 : null) } });
          const blockedStarKept = Boolean(starBtn1165 && starBtn1165.getAttribute("aria-pressed") === "true");
          ls.setItem = origSetItem;
          // P2-01 + P2-04(drawer) + P2-05(recent+screener focus restore): Minimal map/drawer VM test!
          const mStore = new Map([["re_watchlist_v1", JSON.stringify(["1168000000"])], ["re_recent_v1", JSON.stringify([{ kb: "1168000000", name: "강남구", sido: "서울" }])]]);
          const mLs = { getItem: (k) => mStore.has(k) ? mStore.get(k) : null, setItem: (k, v) => mStore.set(k, String(v)), removeItem: (k) => mStore.delete(k) };
          const mById = {};
          const mWinL = new Map();
          const mDocL = new Map();
          const mkM = (tag, id = "") => {
            const e = {
              tagName: tag.toUpperCase(), id, attrs: {}, children: [], style: {}, hidden: false, _ev: {}, _c: new Set(), isConnected: true, textContent: "",
              classList: {
                add(...a){ a.forEach(x => e._c.add(x)); },
                remove(...a){ a.forEach(x => e._c.delete(x)); },
                toggle(x, f){ const on = f === undefined ? !e._c.has(x) : Boolean(f); on ? e._c.add(x) : e._c.delete(x); return on; },
                contains(x){ return e._c.has(x); },
              },
              setAttribute(k, v){ e.attrs[k] = String(v); if (k === "id") { e.id = String(v); mById[e.id] = e; } if (k === "class") { e._c = new Set(String(v).split(/\s+/).filter(Boolean)); } },
              getAttribute(k){ return e.attrs[k] ?? null; },
              removeAttribute(k){ delete e.attrs[k]; },
              appendChild(c){ c.parentNode = e; e.children.push(c); return c; },
              addEventListener(t, fn){ (e._ev[t] = e._ev[t] || []).push(fn); },
              removeEventListener(){},
              focus(){ mDoc.activeElement = e; },
              scrollTo(){},
              querySelectorAll(sel){
                const out = [];
                const w = (n) => {
                  for (const c of n.children || []) {
                    const mAttr = sel.match(/^\[([^=\]]+)="([^"]+)"\]$/);
                    const mClsAttr = sel.match(/^\.([a-zA-Z0-9_-]+)\[([^=\]]+)="([^"]+)"\]$/);
                    if (mAttr && c.attrs[mAttr[1]] === mAttr[2]) out.push(c);
                    else if (mClsAttr && c._c.has(mClsAttr[1]) && c.attrs[mClsAttr[2]] === mClsAttr[3]) out.push(c);
                    else if (sel === "[data-re-recent-kb]" && c.attrs["data-re-recent-kb"]) out.push(c);
                    else if (sel === ".re-scr-open-btn" && c._c.has("re-scr-open-btn")) out.push(c);
                    w(c);
                  }
                };
                w(e); return out;
              },
              querySelector(sel){ return e.querySelectorAll(sel)[0] || null; },
              contains(node){
                let cur = node;
                while (cur) { if (cur === e) return true; cur = cur.parentNode || null; }
                return false;
              },
              closest(sel){
                let cur = e;
                while (cur) {
                  if (sel === "[hidden]" && cur.hidden) return cur;
                  if (sel === "[data-open-re-region]" && cur.attrs["data-open-re-region"]) return cur;
                  if (sel === "#re-screener-cards" && cur.id === "re-screener-cards") return cur;
                  cur = cur.parentNode || null;
                }
                return null;
              },
            };
            Object.defineProperty(e, "innerHTML", {
              configurable: true,
              get(){ return e._ih || ""; },
              set(v){
                e._ih = String(v);
                (e.children || []).forEach(c => { c.isConnected = false; });
                e.children = [];
                for (const bm of e._ih.matchAll(/<button([^>]*)>([\s\S]*?)<\/button>/g)) {
                  const b = mkM("button");
                  for (const am of bm[1].matchAll(/([a-zA-Z0-9_-]+)="([^"]*)"/g)) b.setAttribute(am[1], am[2]);
                  b.textContent = bm[2];
                  e.appendChild(b);
                }
              },
            });
            if (id) mById[id] = e;
            return e;
          };
          const drawer = mkM("aside", "re-drawer"); drawer.hidden = true;
          const veil = mkM("div", "re-drawer-veil"); veil.hidden = true;
          const dHead = mkM("div", "re-drawer-head");
          const dBody = mkM("div", "re-drawer-body");
          const recentBar = mkM("div", "re-recent-bar");
          const scrTbody = mkM("tbody", "re-screener-tbody");
          const scrQ = mkM("input", "re-f-q");
          const mDoc = {
            readyState: "complete", body: mkM("body"), documentElement: mkM("html"), activeElement: null,
            getElementById: (id) => mById[id] || null,
            createElement: (t) => mkM(t),
            createElementNS: (ns, t) => mkM(t),
            querySelectorAll: () => [],
            addEventListener: (t, fn) => { if (!mDocL.has(t)) mDocL.set(t, []); mDocL.get(t).push(fn); },
          };
          mDoc.body.setAttribute("data-static-build", "1");
          // Pick two regions sharing the exact same detail_bucket to verify P2-01 canceled request non-eviction!
          const bktGroups = {};
          for (const it of regionsIdx.items) (bktGroups[it.detail_bucket] = bktGroups[it.detail_bucket] || []).push(it.kb_code);
          const sharedBkt = Object.keys(bktGroups).find(k => bktGroups[k].length >= 2);
          const [kbA, kbB] = bktGroups[sharedBkt];
          let rejA, shardFetches = 0;
          const pA = new Promise((_, rej) => { rejA = rej; });
          const mWin = {
            innerWidth: 1366, location: { search: "" },
            addEventListener: (t, fn) => { if (!mWinL.has(t)) mWinL.set(t, []); mWinL.get(t).push(fn); },
            dispatchEvent: (ev) => { (mWinL.get(ev.type) || []).forEach(fn => fn(ev)); },
          };
          vm.runInNewContext(mapSrc, {
            window: mWin, document: mDoc, console, localStorage: mLs, URLSearchParams, CustomEvent: CE, AbortController,
            fetch: async (u) => {
              if (u.includes("/api/re/regions.json")) return { ok: true, status: 200, json: async () => regionsIdx };
              if (u.includes(`/api/re/details/${sharedBkt}.json`)) {
                shardFetches++;
                if (shardFetches === 1) return pA;
                return { ok: true, status: 200, json: async () => detailsByBkt[sharedBkt] };
              }
              return { ok: false, status: 404 };
            },
            setTimeout, clearTimeout, Array, Object, Number, String, Math, Boolean, Set, Map, Date,
          });
          await new Promise(r => setTimeout(r, 30));
          // P2-01: Open kbA (hangs), immediately open kbB (succeeds & caches sharedBkt), then reject kbA -> sharedBkt MUST remain cached!
          const reqA = mWin.openReRegionDrawer(kbA, null, null, null);
          await new Promise(r => setTimeout(r, 10));
          await mWin.openReRegionDrawer(kbB, null, null, null);
          const hadCacheBefore = Boolean(mWin.__RE_STATE.detailCache[kbB] && mWin.__RE_STATE.shardCache[sharedBkt]);
          const epochBefore = (mWin.__RE_STATE.shardEpoch && mWin.__RE_STATE.shardEpoch[sharedBkt]) || 0;
          rejA(new Error("late network failure after cancel"));
          await reqA;
          await new Promise(r => setTimeout(r, 15));
          const hadCacheAfter = Boolean(mWin.__RE_STATE.detailCache[kbB] && mWin.__RE_STATE.shardCache[sharedBkt] && ((mWin.__RE_STATE.shardEpoch && mWin.__RE_STATE.shardEpoch[sharedBkt]) || 0) === epochBefore);
          // P2-04: storage event from another tab updates open drawer star button!
          mLs.setItem("re_watchlist_v1", JSON.stringify([kbB]));
          (mWinL.get("storage") || []).forEach(fn => fn({ key: "re_watchlist_v1" }));
          const drawerStarSynced = Boolean(mById["re-drawer-star"] && mById["re-drawer-star"].getAttribute("aria-pressed") === "true");
          mWin.closeReRegionDrawer();
          // P2-05: Recent chip detached during openRegionDrawer -> close restores focus to new chip!
          const oldChip = recentBar.querySelector(`[data-re-recent-kb="${kbB}"]`) || recentBar.querySelector("[data-re-recent-kb]");
          const recentKb = oldChip ? oldChip.getAttribute("data-re-recent-kb") : kbB;
          await mWin.openReRegionDrawer(recentKb, null, null, oldChip);
          const oldChipDetached = Boolean(oldChip && oldChip.isConnected === false);
          mWin.closeReRegionDrawer();
          const recentFocusRestored = Boolean(mDoc.activeElement && mDoc.activeElement.isConnected && mDoc.activeElement.getAttribute("data-re-recent-kb") === recentKb);
          // P2-05: Screener row button detached during re-render -> close restores focus to replacement button (or #re-f-q fallback)!
          const oldScrBtn = mkM("button"); oldScrBtn.setAttribute("class", "re-scr-open-btn"); oldScrBtn.setAttribute("data-open-re-region", kbB);
          scrTbody.appendChild(oldScrBtn);
          await mWin.openReRegionDrawer(kbB, null, null, oldScrBtn);
          scrTbody.innerHTML = `<button type="button" class="re-scr-open-btn" data-open-re-region="${kbB}">repl</button>`;
          mWin.closeReRegionDrawer();
          const scrFocusRestored = Boolean(mDoc.activeElement && mDoc.activeElement.isConnected && mDoc.activeElement.getAttribute("data-open-re-region") === kbB);
          await mWin.openReRegionDrawer(kbB, null, null, oldScrBtn);
          scrTbody.innerHTML = "";
          mWin.closeReRegionDrawer();
          const scrFallbackToQ = mDoc.activeElement === scrQ;

          // R30-04 + R30-06: Home page with #re-map-svg where capital_re.json FAILS (503) STILL syncs #re-drawer-star on storage AND preserves focus inside #re-recent-bar on storage update!
          const mapSvgFail = mkM("svg", "re-map-svg");
          const mapStageFail = mkM("div", "re-map-stage");
          const mapSearchFail = mkM("input", "re-map-search");
          const fStore = new Map([["re_watchlist_v1", "[]"], ["re_recent_v1", JSON.stringify([{ kb: kbB, name: "테스트구", sido: "서울" }])]]);
          const fLs = {
            get length(){ return fStore.size; },
            key: (i) => Array.from(fStore.keys())[i] ?? null,
            getItem: (k) => fStore.has(k) ? fStore.get(k) : null,
            setItem: (k, v) => fStore.set(k, String(v)),
            removeItem: (k) => fStore.delete(k),
          };
          const fById = { "re-map-svg": mapSvgFail, "re-map-stage": mapStageFail, "re-map-search": mapSearchFail };
          const mkF = (tag, id = "") => { const el = mkM(tag); if (id) { el.id = id; fById[id] = el; } el.focus = () => { fDoc.activeElement = el; }; return el; };
          const fDrawer = mkF("aside", "re-drawer"); fDrawer.hidden = true;
          const fVeil = mkF("div", "re-drawer-veil"); fVeil.hidden = true;
          mkF("div", "re-drawer-head");
          mkF("div", "re-drawer-body");
          const fRecentBar = mkF("div", "re-recent-bar");
          const fWinL = new Map();
          const fDoc = {
            readyState: "complete", body: mkF("body"), documentElement: mkF("html"), activeElement: null,
            getElementById: (id) => fById[id] || null,
            createElement: (t) => mkF(t),
            createElementNS: (ns, t) => mkF(t),
            querySelectorAll: () => [],
            addEventListener(){},
          };
          fDoc.body.setAttribute("data-static-build", "1");
          // Override innerHTML button creation inside fById scope for fDrawer/fRecentBar
          [fById["re-drawer-head"], fRecentBar].forEach((host) => {
            Object.defineProperty(host, "innerHTML", {
              get(){ return host._ih || ""; },
              set(v){
                host._ih = String(v);
                (host.children || []).forEach(c => { c.isConnected = false; });
                host.children = [];
                for (const bm of host._ih.matchAll(/<button([^>]*)>([\s\S]*?)<\/button>/g)) {
                  const b = mkF("button");
                  for (const am of bm[1].matchAll(/([a-zA-Z0-9_-]+)="([^"]*)"/g)) {
                    b.setAttribute(am[1], am[2]);
                    if (am[1] === "id") { b.id = am[2]; fById[am[2]] = b; }
                  }
                  b.textContent = bm[2];
                  host.appendChild(b);
                }
              },
            });
          });
          const fWin = {
            innerWidth: 1366, location: { search: "" },
            addEventListener: (t, fn) => { if (!fWinL.has(t)) fWinL.set(t, []); fWinL.get(t).push(fn); },
            removeEventListener: (t, fn) => { if (fWinL.has(t)) fWinL.set(t, fWinL.get(t).filter(x => x !== fn)); },
            dispatchEvent: (ev) => { (fWinL.get(ev.type) || []).forEach(fn => fn(ev)); },
          };
          vm.runInNewContext(mapSrc, {
            window: fWin, document: fDoc, console, localStorage: fLs, URLSearchParams, CustomEvent: CE, AbortController,
            fetch: async (u) => {
              if (u.includes("/api/re/regions.json")) return { ok: true, status: 200, json: async () => regionsIdx };
              if (u.includes("capital_re.json")) return { ok: false, status: 503 };
              if (u.includes(`/api/re/details/${sharedBkt}.json`)) return { ok: true, status: 200, json: async () => detailsByBkt[sharedBkt] };
              return { ok: false, status: 404 };
            },
            setTimeout, clearTimeout, Array, Object, Number, String, Math, Boolean, Set, Map, Date,
          });
          await new Promise(r => setTimeout(r, 35));
          // R30-06: Focus chip in #re-recent-bar, fire external storage event updating recent bar -> focus stays on matching rebuilt chip!
          const chipBefore = fRecentBar.querySelector(`[data-re-recent-kb="${kbB}"]`);
          if (chipBefore) chipBefore.focus();
          fLs.setItem("re_recent_v1", JSON.stringify([{ kb: kbA, name: "다른구", sido: "서울" }, { kb: kbB, name: "테스트구", sido: "서울" }]));
          (fWinL.get("storage") || []).forEach(fn => fn({ key: "re_recent_v1" }));
          const recentStorageFocusKept = Boolean(fDoc.activeElement && fDoc.activeElement !== chipBefore && fDoc.activeElement.isConnected && fDoc.activeElement.getAttribute("data-re-recent-kb") === kbB);
          // R30-04: Geo failed on home page, open drawer, external tab adds kbB via per-region key -> #re-drawer-star updates live!
          await fWin.openReRegionDrawer(kbB, null, null, null);
          fLs.setItem(`re_watchlist_item_v1:${kbB}`, "1");
          (fWinL.get("storage") || []).forEach(fn => fn({ key: `re_watchlist_item_v1:${kbB}` }));
          const failedGeoDrawerStarSynced = Boolean(fById["re-drawer-star"] && fById["re-drawer-star"].getAttribute("aria-pressed") === "true");
          // R31-05: Throwing Proxy on state.regionsList + storage without .key() MUST NOT throw on star toggle!
          const origRegionsList = fWin.__RE_STATE.regionsList;
          const origFKey = fLs.key;
          delete fLs.key;
          fWin.__RE_STATE.regionsList = new Proxy([], {
            get(_, prop) { if (prop === "length") throw new Error("proxy length throw"); return undefined; },
            getOwnPropertyDescriptor() { throw new Error("proxy gopd throw"); },
          });
          let proxyStarNoThrow = true;
          try {
            const sbP = fById["re-drawer-star"];
            if (sbP && sbP._ev && sbP._ev.click) sbP._ev.click.forEach(fn => fn({ type: "click" }));
          } catch (_) { proxyStarNoThrow = false; }
          fWin.__RE_STATE.regionsList = origRegionsList;
          fLs.key = origFKey;
          // R31-06: Blocked storage -> save A -> recover storage -> save B -> other tab removes A ("0") -> original tab MUST NOT keep stale A!
          const origFSet = fLs.setItem;
          fLs.setItem = () => { throw new Error("blocked"); };
          await fWin.openReRegionDrawer(kbA, null, null, null);
          if (fById["re-drawer-star"] && fById["re-drawer-star"]._ev && fById["re-drawer-star"]._ev.click) {
            fById["re-drawer-star"]._ev.click.forEach(fn => fn({ type: "click" })); // saves kbA in memory
          }
          fLs.setItem = origFSet; // storage recovers!
          await fWin.openReRegionDrawer(kbB, null, null, null);
          if (fById["re-drawer-star"] && fById["re-drawer-star"]._ev && fById["re-drawer-star"]._ev.click) {
            fById["re-drawer-star"]._ev.click.forEach(fn => fn({ type: "click" })); // toggles kbB & flushes kbA
          }
          // Another tab removes kbA via tombstone + fires storage event
          await fWin.openReRegionDrawer(kbA, null, null, null);
          fLs.setItem(`re_watchlist_item_v1:${kbA}`, "0");
          (fWinL.get("storage") || []).forEach(fn => fn({ key: `re_watchlist_item_v1:${kbA}` }));
          const recoveredStorageReconciled = Boolean(fById["re-drawer-star"] && fById["re-drawer-star"].getAttribute("aria-pressed") === "false");

          console.log(JSON.stringify({
            totalCx, dsrViolations, falseCashOnly,
            namseoulGap: namseoulEst && namseoulEst.gapCashWon,
            namseoulHtml, anseongHtml,
            anseongCashOnly: anseongEst && anseongEst.cashOnly,
            anseongNeeded: anseongEst && anseongEst.loanNeededWon,
            jwLmCount: lmBoxes.length, jwLmLblCount, jwLmHits, sujiLeaderHits,
            mob67TotalLabels, ilsanMobLabels, sujiMobLabels, hwaseongActLabels,
            kBeforeDbl, kAfterKbThenClick, kAfterDbl, kAfter5xShiftDbl, kAfterUnmatchedKb, kAfterAdj1xClicks,
            hasCardRetry, cardRetryRestored, starInNameCell,
            sortRes, customWatchEvents, savedAfterCrossTab, savedAfterConcRmAdd,
            starInPlaceKeptFocus, blockedStarKept,
            hadCacheBefore, hadCacheAfter, drawerStarSynced,
            oldChipDetached, recentFocusRestored, scrFocusRestored, scrFallbackToQ,
            recentStorageFocusKept, failedGeoDrawerStarSynced, proxyStarNoThrow, recoveredStorageReconciled,
          }));
        })();
        """
        proc_r29 = _run_node_stdin(js_r29, path_env={"RE_ACTIVE_DIR": str(active_dir)})
        r29_res = json.loads(proc_r29.stdout)
        assert r29_res["totalCx"] == 212
        assert r29_res["dsrViolations"] == 0
        assert r29_res["falseCashOnly"] == 0
        assert r29_res["namseoulGap"] is not None and r29_res["namseoulGap"] > 10_000_000
        assert "DSR 반영" in r29_res["namseoulHtml"] and "추가 현금 약 1,228만 원 필요" in r29_res["namseoulHtml"]
        assert "170만 원" in r29_res["anseongHtml"] and "무대출 매수 가능" not in r29_res["anseongHtml"]
        assert r29_res["anseongCashOnly"] is False and r29_res["anseongNeeded"] > 1_000_000
        assert r29_res["jwLmCount"] >= 2 and r29_res["jwLmLblCount"] >= 2 and r29_res["jwLmHits"] == 0
        assert r29_res["sujiLeaderHits"] == 0
        assert r29_res["mob67TotalLabels"] >= 116 and r29_res["ilsanMobLabels"] >= 1 and r29_res["sujiMobLabels"] >= 2 and r29_res["hwaseongActLabels"] >= 1
        assert r29_res["kBeforeDbl"] <= 1.01 and r29_res["kAfterKbThenClick"] <= 1.01 and r29_res["kAfterDbl"] >= 1.59
        assert r29_res["kAfter5xShiftDbl"] <= 1.01
        assert r29_res["kAfterUnmatchedKb"] >= 4.5 and r29_res["kAfterAdj1xClicks"] <= 1.01
        assert r29_res["hasCardRetry"] is True and r29_res["cardRetryRestored"] is True and r29_res["starInNameCell"] is True
        assert r29_res["sortRes"]["signal"]["secondSort"] == "signal_asc" and r29_res["sortRes"]["signal"]["changed"] is True
        assert r29_res["sortRes"]["dd2y"]["secondSort"] == "dd2y_desc" and r29_res["sortRes"]["dd2y"]["changed"] is True
        assert all(v["changed"] for v in r29_res["sortRes"].values())
        assert r29_res["customWatchEvents"] >= 1 and r29_res["savedAfterCrossTab"] == ["1111000000", "1120000000", "1168000000"]
        assert r29_res["savedAfterConcRmAdd"] == ["1111000000", "1120000000", "1150000000"]
        assert r29_res["starInPlaceKeptFocus"] is True and r29_res["blockedStarKept"] is True
        assert r29_res["hadCacheBefore"] is True and r29_res["hadCacheAfter"] is True
        assert r29_res["drawerStarSynced"] is True
        assert r29_res["oldChipDetached"] is True and r29_res["recentFocusRestored"] is True
        assert r29_res["scrFocusRestored"] is True and r29_res["scrFallbackToQ"] is True
        assert r29_res["recentStorageFocusKept"] is True and r29_res["failedGeoDrawerStarSynced"] is True
        assert r29_res["proxyStarNoThrow"] is True and r29_res["recoveredStorageReconciled"] is True


def test_re_guide_term_dictionary():
    """부동산·대출 가이드 용어 설명집(매매·전세·LTV·DSR·등기부등본·취득세·재건축 등 36개) 데이터·SSR·실시간 검색/카테고리 필터 검증."""
    from webapp import app as webapp_app

    # 1) 데이터 무결성: 6개 카테고리, 36개 고유 용어, 공백/마크다운 백틱 없음
    cat_ids = {c["id"] for c in RC.RE_TERM_DICT_CATEGORIES}
    assert cat_ids == {"trade", "loan", "price", "contract", "tax", "supply"}
    assert len(RC.RE_TERM_DICTIONARY) >= 36
    seen_ids = set()
    for item in RC.RE_TERM_DICTIONARY:
        assert item["id"] not in seen_ids
        seen_ids.add(item["id"])
        assert item["cat"] in cat_ids
        for fld in ("term", "alias", "cat_label", "short", "desc", "tip", "keywords"):
            val = str(item.get(fld) or "").strip()
            assert val, f"Empty {fld} in {item['id']}"
            assert "`" not in val, f"Raw markdown backtick in {item['id']}.{fld}"

    # 2) SSR HTML 검증 (/re/guide)
    client = webapp_app.app.test_client()
    resp = client.get("/re/guide")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert 'id="guide-dictionary"' in html
    assert 'href="#guide-dictionary"' in html
    assert 'id="re-dict-search"' in html
    assert html.count("data-re-dict-card") == len(RC.RE_TERM_DICTIONARY)
    for must_have in ("매매", "전세", "월세 · 반전세", "LTV (주택담보인정비율)", "DSR (총부채원리금상환비율)", "등기부등본", "취득세", "재건축"):
        assert must_have in html

    # 3) Node VM 실시간 검색·카테고리 필터·자주 찾는 용어·빈 결과 초기화 행위 검증
    argv_node = _find_node_argv()
    if argv_node:
        js_dict = (
            "const terms = " + json.dumps(RC.RE_TERM_DICTIONARY, ensure_ascii=False) + ";\n"
            + r"""
        const fs = require("fs");
        const path = require("path");
        const vm = require("vm");
        const deskSrc = fs.readFileSync(path.join(process.cwd(), "webapp/static/js/re_desk.js"), "utf8");
        const byId = {};
        const mkEl = (tag, id = "") => {
          const e = {
            tagName: tag.toUpperCase(), id, attrs: {}, children: [], value: "", hidden: false, textContent: "", _ev: {}, _c: new Set(),
            classList: {
              add(...a){ a.forEach(x => e._c.add(x)); },
              remove(...a){ a.forEach(x => e._c.delete(x)); },
              toggle(x, f){ const on = f === undefined ? !e._c.has(x) : Boolean(f); on ? e._c.add(x) : e._c.delete(x); return on; },
              contains(x){ return e._c.has(x); },
            },
            setAttribute(k, v){ e.attrs[k] = String(v); },
            getAttribute(k){ return e.attrs[k] ?? null; },
            appendChild(c){ e.children.push(c); return c; },
            addEventListener(t, fn){ (e._ev[t] = e._ev[t] || []).push(fn); },
            dispatch(t, ev = {}){ (e._ev[t] || []).forEach(fn => fn({ type: t, preventDefault(){}, ...ev })); },
            focus(){ doc.activeElement = e; },
            querySelectorAll(sel){ return sel === "[data-re-dict-card]" ? e.children : []; },
          };
          if (id) byId[id] = e;
          return e;
        };
        const grid = mkEl("div", "re-dict-grid");
        const searchEl = mkEl("input", "re-dict-search");
        const clearEl = mkEl("button", "re-dict-clear");
        const countEl = mkEl("span", "re-dict-count");
        const emptyEl = mkEl("div", "re-dict-empty");
        const resetEl = mkEl("button", "re-dict-reset");
        const catBtns = ["all", "trade", "loan", "price", "contract", "tax", "supply"].map((c) => {
          const b = mkEl("button"); b.setAttribute("data-re-dict-cat", c); return b;
        });
        const kwBtn = mkEl("button"); kwBtn.setAttribute("data-re-dict-kw", "등기부등본");
        terms.forEach((t) => {
          const card = mkEl("article");
          card.setAttribute("data-re-dict-card", "");
          card.setAttribute("data-dict-cat", t.cat);
          card.setAttribute("data-dict-search", `${t.term} ${t.alias} ${t.cat_label} ${t.short} ${t.desc} ${t.tip} ${t.keywords}`.toLowerCase());
          card.id = `term-${t.id}`;
          grid.appendChild(card);
        });
        const doc = {
          readyState: "complete", body: mkEl("body"), activeElement: null,
          getElementById: (id) => byId[id] || null,
          querySelector: () => null,
          querySelectorAll: (sel) => sel === "[data-re-dict-cat]" ? catBtns : sel === "[data-re-dict-kw]" ? [kwBtn] : [],
          addEventListener(){},
        };
        vm.runInNewContext(deskSrc, {
          window: { addEventListener(){}, dispatchEvent(){} },
          document: doc, localStorage: { getItem(){ return null; }, setItem(){} },
          console, Array, Object, Number, String, Math, Boolean, Set, Map, Date,
        });
        const visIds = () => grid.children.filter(c => !c.hidden).map(c => c.id);
        const initCount = countEl.textContent;
        const initVis = visIds().length;
        // 1) Search "매매"
        searchEl.value = "매매"; searchEl.dispatch("input");
        const maemaeHas = visIds().includes("term-maemae");
        const maemaeClearShown = !clearEl.hidden;
        // 2) Space/case insensitive search "스트레스dsr"
        searchEl.value = "스트레스dsr"; searchEl.dispatch("input");
        const stressHas = visIds().includes("term-stress_dsr");
        // 3) Category filter "loan"
        searchEl.value = ""; searchEl.dispatch("input");
        catBtns.find(b => b.getAttribute("data-re-dict-cat") === "loan").dispatch("click");
        const loanVis = visIds().length;
        const loanPressed = catBtns.find(b => b.getAttribute("data-re-dict-cat") === "loan").getAttribute("aria-pressed");
        // 4) Quick keyword button resets category & finds term
        kwBtn.dispatch("click");
        const kwHasDeunggi = visIds().includes("term-deunggi");
        const kwAllPressed = catBtns.find(b => b.getAttribute("data-re-dict-cat") === "all").getAttribute("aria-pressed");
        // 5) No match -> empty state -> reset restores all
        searchEl.value = "존재하지않는부동산키워드xyz"; searchEl.dispatch("input");
        const emptyShown = !emptyEl.hidden && grid.hidden;
        resetEl.dispatch("click");
        const afterResetVis = visIds().length;
        const afterResetFocus = doc.activeElement === searchEl;
        console.log(JSON.stringify({ initCount, initVis, maemaeHas, maemaeClearShown, stressHas, loanVis, loanPressed, kwHasDeunggi, kwAllPressed, emptyShown, afterResetVis, afterResetFocus }));
        """
        )
        proc_d = _run_node_stdin(js_dict)
        d_res = json.loads(proc_d.stdout)
        assert d_res["initCount"] == f"전체 {len(RC.RE_TERM_DICTIONARY)}개"
        assert d_res["initVis"] == len(RC.RE_TERM_DICTIONARY)
        assert d_res["maemaeHas"] is True and d_res["maemaeClearShown"] is True
        assert d_res["stressHas"] is True
        assert d_res["loanVis"] == 7 and d_res["loanPressed"] == "true"
        assert d_res["kwHasDeunggi"] is True and d_res["kwAllPressed"] == "true"
        assert d_res["emptyShown"] is True
        assert d_res["afterResetVis"] == len(RC.RE_TERM_DICTIONARY) and d_res["afterResetFocus"] is True
