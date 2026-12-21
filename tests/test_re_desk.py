"""tests/test_re_desk.py — 수도권(서울·경기) 부동산 데스크 종합 회귀·공간·금융·샤드·보안 테스트 (Round 2 전수 반영)."""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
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


def test_geo_assets_pip_and_seoul_130_complex_parity():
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

    # R2-P0-02: 정책대출 공식 금리·소득·심사요건 및 HUG 140%×90%=126% 검증
    snap = RC.load_snapshot()
    loans = {p["name"]: p for p in snap["rates"]["policy_loans"]}
    assert "1.8%" in loans["신생아 특례 디딤돌 (구입)"]["rate"] and "4.5%" in loans["신생아 특례 디딤돌 (구입)"]["rate"]
    assert "1.3억" in loans["신생아 특례 디딤돌 (구입)"]["income"] and "맞벌이 2억" in loans["신생아 특례 디딤돌 (구입)"]["income"]
    assert "2.85%" in loans["내집마련 디딤돌대출"]["rate"] and "4.15%" in loans["내집마련 디딤돌대출"]["rate"]
    assert "5.00%" in loans["아낌e 보금자리론"]["rate"] and "5.30%" in loans["아낌e 보금자리론"]["rate"]
    assert "LTV·DTI" in loans["아낌e 보금자리론"]["limit"] and "DSR" not in loans["아낌e 보금자리론"]["limit"]
    assert "1.3%" in loans["신생아 특례 버팀목 (전세)"]["rate"] and "4.3%" in loans["신생아 특례 버팀목 (전세)"]["rate"]
    assert "1.3억" in loans["신생아 특례 버팀목 (전세)"]["income"] and "맞벌이 2억" in loans["신생아 특례 버팀목 (전세)"]["income"]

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

    # R2-P1-03 + R2-P1-10: ready_for_codex.json 해시와 최신·날짜별 브리핑 및 대본 일치 검증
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
        comic_p = day_dir / ready["comic_file"]
        assert hashlib.sha256(comic_p.read_bytes()).hexdigest() == ready["comic_sha256"]
    # 구버전 오기 대본 잔존 금지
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
    ],
)
def test_re_release_logical_integrity_blocks_same_generation_corruption(tmp_path, corrupt_case, expected_token):
    # R2-P0-04: 동일 실행번호 + 정상 SHA-256 재계산 상태에서도 내부 손상 전부 차단!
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
    elif corrupt_case == "complex_count":
        p = dst / "snapshot.json"
        d = json.loads(p.read_text(encoding="utf-8"))
        d["meta"]["complex_count"] = 999
        p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    elif corrupt_case == "index_count":
        p = dst / "regions_index.json"
        d = json.loads(p.read_text(encoding="utf-8"))
        d["count"] = 66
        p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    elif corrupt_case == "index_kb_date":
        p = dst / "regions_index.json"
        d = json.loads(p.read_text(encoding="utf-8"))
        d["kb_week_date"] = "2025-01-01"
        p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    elif corrupt_case == "empty_search":
        p = dst / "regions_index.json"
        d = json.loads(p.read_text(encoding="utf-8"))
        d["search_entries"] = []
        p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    elif corrupt_case in ("empty_dongs", "null_sale_idx", "bad_bucket"):
        bkt = re_db.detail_bucket("4129000000")  # 과천시
        p = dst / "details" / f"{bkt}.json"
        sh = json.loads(p.read_text(encoding="utf-8"))
        if corrupt_case == "empty_dongs":
            sh["4129000000"]["dongs"] = []
        elif corrupt_case == "null_sale_idx":
            sh["4129000000"]["sale_idx"] = None
        else:
            sh["4129000000"]["detail_bucket"] = "99"
        p.write_text(json.dumps(sh, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    _rehash_manifest(dst)
    ok_m, _, _ = RC.verify_release_manifest(dst, check_hashes=True)
    assert ok_m is True
    ok_l, reason = RC.verify_release_logical_integrity(dst, check_pointer=False)
    assert ok_l is False and expected_token in reason, f"Expected {expected_token}, got ({ok_l}, {reason})"


def test_db_promote_blocks_run_id_regression_even_when_pointer_corrupt(tmp_path, monkeypatch):
    # R2-P1-04: 포인터 누락·손상 상태에서도 latest/release.json·releases·DB를 참조해 역행 차단!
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

    def _promote(rid: int) -> None:
        re_db.promote_release(
            run_id=rid,
            as_of_date="2026-12-21",
            release_tag=f"re_run_{rid:04d}_20261221",
            snapshot={"meta": {"run_id": rid}},
            regions_payload={"run_id": rid, "items": [{"kb_code": "1168000000"}]},
            region_details={"1168000000": {"kb_code": "1168000000"}},
            briefing={"as_of_date": "2026-12-21"},
        )

    _promote(4)
    # 1) 포인터 삭제 후 역행 시도
    ptr.unlink()
    with pytest.raises(RuntimeError, match="단조 증가 위반"):
        _promote(2)
    # 2) 포인터 JSON 손상 후 역행 시도
    ptr.write_text("{corrupt json", encoding="utf-8")
    with pytest.raises(RuntimeError, match="단조 증가 위반"):
        _promote(2)


def test_kb_weekly_parser_fail_closed_and_bond_rounding():
    # R2-P0-03: 0 지수, 불가능 날짜, 관측 부족, 결측값 보존 검증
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
    parsed = re_col.parse_kb_weekly_payload(fake_missing)
    assert parsed.get("error") is None
    row = parsed["by_code"]["1168000000"]
    assert row["wow_pct"] is None
    assert abs(row["m1_pct"] - 36.36) < 0.02
    assert row["y1_pct"] is None
    assert row["dd_2y_pct"] is None  # 26주 미만 -> 계산 보류!

    # 0 이하 최신 지수는 유효하지 않은 값(None)으로 처리!
    fake_zero = {
        "dataBody": {
            "data": {
                "업데이트일자": "20261214",
                "날짜리스트": ["20261207", "20261214"],
                "데이터리스트": [{"지역코드": "1168000000", "지역명": "강남구", "dataList": [100.0, 0.0]}],
            }
        }
    }
    parsed_z = re_col.parse_kb_weekly_payload(fake_zero)
    assert parsed_z["by_code"]["1168000000"]["latest"] is None

    # 불가능 달력 날짜 20261232 거부!
    fake_bad_date = {
        "dataBody": {
            "data": {
                "업데이트일자": "20261232",
                "날짜리스트": ["20261207", "20261232"],
                "데이터리스트": [{"지역코드": "1168000000", "지역명": "강남구", "dataList": [100.0, 101.0]}],
            }
        }
    }
    parsed_bd = re_col.parse_kb_weekly_payload(fake_bad_date)
    assert parsed_bd.get("error") is not None

    # R2-P1-11: HALF_UP 반올림 일치 (3.625 -> 3.63)
    assert re_col._round_half_up(3.625, 2) == 3.63


def test_re_routes_public_manifest_503_and_strict_archive(monkeypatch, tmp_path):
    client = web_app.app.test_client()
    for path in ("/re/", "/re/screener", "/re/comic", "/re/guide"):
        r = client.get(path)
        assert r.status_code == 200
        html = r.data.decode("utf-8")
        assert not re.search(r"<script(?![^>]*\bsrc=)[^>]*>", html, re.I)
        assert not re.search(r"\son[a-z]{2,20}\s*=", html, re.I)
        assert 'class="desk-switcher"' in html and 'href="/us' in html and 'href="/re' in html

    # R2-P1-05: Flask /api/re/release.json 과 실제 Flask 공개 응답 19/19 SHA-256 일치!
    rel = client.get("/api/re/release.json").get_json()
    assert len(rel["checksums"]) == 3 and len(rel["shard_checksums"]) == 16
    for fname, exp in rel["checksums"].items():
        rr = client.get(f"/api/re/{fname}")
        assert rr.status_code == 200
        assert hashlib.sha256(rr.data).hexdigest() == exp, f"Flask /api/re/{fname} SHA-256 mismatch"
    for bk, exp in rel["shard_checksums"].items():
        rr = client.get(f"/api/re/details/{bk}.json")
        assert rr.status_code == 200
        assert hashlib.sha256(rr.data).hexdigest() == exp, f"Flask /api/re/details/{bk}.json SHA-256 mismatch"

    # P1-12: 미존재·유효하지 않은 날짜는 반드시 404!
    assert client.get("/re/comic/2026-12-20/").status_code == 404
    assert client.get("/re/comic/2026-12-32/").status_code == 404
    assert client.get("/api/re/briefing/2026-12-20.json").status_code == 404
    assert client.get("/api/re/region/bad_code").status_code == 400

    # R2-P1-10: 이미지만 존재하는 과거 날짜에 최신 브리핑 혼입 차단!
    fake_comics = tmp_path / "comics"
    img_only = fake_comics / "2026-12-19"
    img_only.mkdir(parents=True)
    (img_only / "2026-12-19_6cut_comic.jpg").write_bytes(b"\xff\xd8\xff\xd9")
    bad_json_day = fake_comics / "2026-12-18"
    bad_json_day.mkdir(parents=True)
    (bad_json_day / "briefing_2026-12-18.json").write_text(json.dumps({"as_of_date": "2026-12-21"}), encoding="utf-8")
    monkeypatch.setattr(RC, "COMICS_DIR", fake_comics)
    assert RC.load_briefing("2026-12-19") is None
    assert RC.load_briefing("2026-12-18") is None

    # P1-10 + R2-P1-11: 채권 전체 실패 시 502 + ok=false
    web_app._re_live_rates_cache["ts"] = 0.0
    web_app._re_live_rates_cache["data"] = None
    monkeypatch.setattr(
        re_col,
        "fetch_korean_rates",
        lambda: {"ok": False, "valid_count": 0, "is_fallback": True, "as_of": "2026-12-21 15:00", "bonds": {"kr5y": {"id": "KR5Y", "is_fallback": True}}},
    )
    r_fail = client.get("/api/re/live-rates")
    assert r_fail.status_code == 502
    assert r_fail.get_json()["ok"] is False

    # R2-P1-06: 정상 릴리스 부재 시 Flask /re/는 500이 아닌 503 응답!
    empty_re = tmp_path / "empty_re"
    empty_re.mkdir(parents=True)
    monkeypatch.setattr(RC, "DATA_DIR", empty_re)
    monkeypatch.setattr(RC, "RELEASES_DIR", empty_re / "releases")
    monkeypatch.setattr(RC, "LATEST_DIR", empty_re / "latest")
    r_503 = client.get("/re/")
    assert r_503.status_code == 503


def test_kei_drive_inbox_date_empty_and_pii_guards(tmp_path, monkeypatch):
    day = "2026-12-21"
    inbox_day = tmp_path / day
    inbox_day.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(re_ny, "DRIVE_INBOX_CANDIDATES", [tmp_path])
    monkeypatch.setattr(re_ny, "INBOX_DIR", tmp_path / "local_empty")

    # 1) 날짜 불일치·누락·빈 문자열·빈 객체 highlights 모두 거부! (R2-P1-12)
    for bad in (
        {"as_of_date": "2026-12-20", "highlights": [{"topic": "테스트", "summary": "어제"}]},
        {"highlights": [{"topic": "날짜없음", "summary": "누락"}]},
        {"as_of_date": "", "highlights": [{"topic": "빈날짜", "summary": "누락"}]},
        {"as_of_date": day, "highlights": [{}]},
    ):
        (inbox_day / f"kei_realestate_{day}.json").write_text(json.dumps(bad, ensure_ascii=False), encoding="utf-8")
        assert re_ny.load_kei_drive_inbox(day) is None

    # 2) 정상 당일 파일 PII 제거 + javascript URL 차단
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
    assert cleaned is not None
    assert re_ny.find_pii_leaks(cleaned) == []
    assert cleaned["highlights"][0]["url"] == ""
    assert len(cleaned["reference_urls"]) == 1


def test_run_re_daily_ps1_handles_python_info_stderr():
    # R2-P1-02: PowerShell 5.1 $ErrorActionPreference='Stop' 환경에서도 Python logging INFO stderr는 exit 0, 실제 실패는 exit != 0 전파!
    if os.name != "nt" or not shutil.which("powershell"):
        pytest.skip("Windows PowerShell required")
    script_text = (ROOT / "scripts" / "run_re_daily.ps1").read_text(encoding="utf-8")
    assert "Invoke-NativeLogged" in script_text
    assert 'ErrorActionPreference = "Continue"' in script_text
    # 실제 PowerShell에서 동일 패턴 동작 검증
    ps_ok = r"""
$ErrorActionPreference = "Stop"
function Invoke-NativeLogged([scriptblock]$Action) {
  $prev = $ErrorActionPreference
  $ErrorActionPreference = "Continue"
  try { & $Action 2>&1 | Out-Null; return $LASTEXITCODE } finally { $ErrorActionPreference = $prev }
}
$code = Invoke-NativeLogged { & '""" + sys.executable + r"""' -c "import logging; logging.basicConfig(level=logging.INFO); logging.info('normal info')" }
exit $code
"""
    r_ok = subprocess.run(["powershell", "-NoProfile", "-Command", ps_ok], capture_output=True, text=True)
    assert r_ok.returncode == 0, r_ok.stderr

    ps_err = ps_ok.replace("logging.info('normal info')", "import sys; logging.error('boom'); sys.exit(2)")
    r_err = subprocess.run(["powershell", "-NoProfile", "-Command", ps_err], capture_output=True, text=True)
    assert r_err.returncode == 2


def test_dist_public_re_manifest_matches_actual_bytes():
    # P1-13 + R2-P1-13 + R2-P2-08: dist 존재를 엄격 검증(조용한 return 금지) 및 19/19 SHA-256 일치 확인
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
    # R2-P1-13: 작업 트리 주요 RE 프론트 파일과 dist 바이트 일치 확인
    for rel in ("static/js/re_desk.js", "static/js/re_map.js", "static/css/re.css"):
        assert (ROOT / "webapp" / rel).read_bytes() == (ROOT / "webapp" / "dist" / rel).read_bytes(), f"Working tree vs dist drift: {rel}"


def test_node_js_re_rules_per_region_ltv_and_ui_invariants():
    # R2-P0-01 + R2-P1-01 + R2-P1-08 + R2-P2-02/05/08: Node.js 환경에서 실제 JS 전수 검증!
    node = shutil.which("node")
    if not node:
        pytest.skip("node runtime not installed on PATH")
    codes = sorted(re_cat.REGION_CATALOG.keys())
    expected_buckets = {c: re_db.detail_bucket(c) for c in codes}
    regions_payload = RC.load_regions_payload()
    js_script = f"""
    const fs = require('fs');
    const vm = require('vm');
    let curTheme = 'light';
    const sandbox = {{
      window: {{ addEventListener() {{}}, dispatchEvent() {{}}, location: {{ search: '' }} }},
      document: {{
        readyState: 'loading',
        addEventListener() {{}},
        documentElement: {{ getAttribute(k) {{ return k === 'data-theme' ? curTheme : null; }} }},
        body: {{ getAttribute() {{ return 're'; }} }},
        getElementById() {{ return null; }},
        querySelectorAll() {{ return []; }},
      }},
      CustomEvent: function(n, o) {{ this.type = n; this.detail = o && o.detail; }},
      console, Math, Number, String, Array, Object, Set, Int32Array, Date, JSON, URLSearchParams,
    }};
    sandbox.globalThis = sandbox;
    vm.createContext(sandbox);
    vm.runInContext(fs.readFileSync('webapp/static/js/re_map.js', 'utf8'), sandbox);
    vm.runInContext(fs.readFileSync('webapp/static/js/re_desk.js', 'utf8'), sandbox);

    // 1) 67/67 MD5 버킷 일치
    const expected = {json.dumps(expected_buckets)};
    let mism = 0;
    for (const [k, exp] of Object.entries(expected)) {{
      if (sandbox.window.__RE_MD5_BUCKET16(k) !== exp) mism++;
    }}
    // 2) 비시뮬레이터 화면 기본 예산은 반드시 null! (R2-P1-01)
    const defaultBudget = sandbox.window.__RE_STATE.budgetEok;

    // 3) 정밀 대출 계산 (R2-P2-08)
    const calc = sandbox.window.computeReMortgagePlan;
    const pZero = calc({{ cashEok: 0, incomeMan: 10000, baseRate: 4.4, years: 30, loanType: 'periodic', ltvMode: 'first', otherAnnualMan: 0, closingPct: 3 }});
    const pHigh = calc({{ cashEok: 10, incomeMan: 30000, baseRate: 4.4, years: 30, loanType: 'periodic', ltvMode: 'general', otherAnnualMan: 0, closingPct: 3 }});
    const pUltra = calc({{ cashEok: 30, incomeMan: 50000, baseRate: 4.4, years: 30, loanType: 'periodic', ltvMode: 'general', otherAnnualMan: 0, closingPct: 3 }});
    const pBase = calc({{ cashEok: 4, incomeMan: 10000, baseRate: 4.4, years: 30, loanType: 'periodic', ltvMode: 'first', otherAnnualMan: 0, closingPct: 3 }});
    const pDebt = calc({{ cashEok: 4, incomeMan: 10000, baseRate: 4.4, years: 30, loanType: 'periodic', ltvMode: 'first', otherAnnualMan: 4000, closingPct: 3 }});

    // 4) R2-P0-01: 일반 무주택(현금 4억·연 1억) 지역별 LTV 자동 분리 검증!
    const bGen = sandbox.window.computeRegionBudgetBundle({{ cashEok: 4, incomeMan: 10000, baseRate: 4.4, years: 30, loanType: 'periodic', ltvMode: 'general', otherAnnualMan: 0, closingPct: 3 }});
    const items = {json.dumps(regions_payload["items"], ensure_ascii=False)};
    const regRecommended = items.filter((r) => r.reg_status === 'regulated' && (r.complex_prices_eok || []).some((p) => sandbox.window.evaluateReBudget(p, r.reg_status, bGen).fits));
    const hwaseongVerdict = sandbox.window.evaluateReBudget(8.5, 'partial', bGen);
    // 생애최초는 규제지역 LTV 70% 유지
    const bFirst = sandbox.window.computeRegionBudgetBundle({{ cashEok: 4, incomeMan: 10000, baseRate: 4.4, years: 30, loanType: 'periodic', ltvMode: 'first', otherAnnualMan: 0, closingPct: 3 }});
    const firstNowon = sandbox.window.evaluateReBudget(8.27, 'regulated', bFirst);

    // 5) R2-P2-05: closeRegionDrawer 호출 시 drawerReqSeq 증가!
    const seqBefore = sandbox.window.__RE_STATE.drawerReqSeq;
    sandbox.window.closeReRegionDrawer();
    const seqAfter = sandbox.window.__RE_STATE.drawerReqSeq;

    console.log(JSON.stringify({{
      mism, defaultBudget, pZero, pHigh, pUltra, pBase, pDebt,
      bGenNonReg: bGen.nonRegPlan.maxBudgetEok,
      bGenReg: bGen.regPlan.maxBudgetEok,
      regRecommendedCount: regRecommended.length,
      hwaseongVerdict,
      firstNowon,
      seqDelta: seqAfter - seqBefore,
    }}));
    """
    out = subprocess.check_output([node, "-e", js_script], cwd=str(ROOT), text=True)
    res = json.loads(out)
    assert res["mism"] == 0
    assert res["defaultBudget"] is None
    assert res["pZero"]["valid"] and res["pZero"]["maxBudgetEok"] == 0
    # 현금 10억·연 3억·부대비 3%: 15억 이하 구간(한도 6억)에서 H = 15.00억, 대출 5.45억이 최적(15억 초과 구간 4억 한도 시 13.59억 < 15억)
    assert abs(res["pHigh"]["maxBudgetEok"] - 15.0) < 0.01
    assert abs(res["pHigh"]["actualLoanEok"] - 5.45) < 0.01
    # 현금 30억·연 5억·부대비 3%: 25억 초과 구간(한도 2억)에서 H = 32/1.03 = 31.0680억, 대출 2.00억
    assert abs(res["pUltra"]["maxBudgetEok"] - (32.0 / 1.03)) < 0.01
    assert abs(res["pUltra"]["actualLoanEok"] - 2.0) < 0.01
    assert abs(res["pBase"]["stressRate"] - 5.60) < 1e-6
    assert abs(res["pBase"]["actualLoanEok"] - 5.8064) < 0.01
    assert res["pDebt"]["totalBurdenPct"] >= 39
    # R2-P0-01 핵심 검증: 일반 무주택 조건에서 규제지역 오추천 0건!
    assert abs(res["bGenNonReg"] - 9.5208) < 0.01
    assert abs(res["bGenReg"] - 6.3492) < 0.01
    assert res["regRecommendedCount"] == 0
    assert res["hwaseongVerdict"]["tier"] == "verify" and res["hwaseongVerdict"]["fits"] is False
    assert res["firstNowon"]["fits"] is True
    assert res["seqDelta"] == 1
