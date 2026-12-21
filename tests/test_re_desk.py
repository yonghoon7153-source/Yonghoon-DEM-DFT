"""tests/test_re_desk.py — 수도권(서울·경기) 부동산 데스크 종합 회귀·공간·금융·샤드·보안 테스트."""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "webapp") not in sys.path:
    sys.path.insert(0, str(ROOT / "webapp"))

import app as web_app  # noqa: E402
import re_content as RC  # noqa: E402
from re_desk import catalog as re_cat, collector as re_col, config as re_cfg, db as re_db, news_youtube as re_ny  # noqa: E402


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


def test_geo_assets_and_pip_integrity():
    assert re_cfg.GEO_MAIN_PATH.is_file()
    assert re_cfg.GEO_SEOUL_DONGS_PATH.is_file()
    geo = json.loads(re_cfg.GEO_MAIN_PATH.read_text(encoding="utf-8"))
    assert geo["meta"]["seoul_count"] == 25
    assert geo["meta"]["gyeonggi_count"] == 42
    assert len(geo["regions"]) == 67

    # P1-01: 행정구역 접미사 제거 오류(구로→로, 시흥→흥, 군포→포) 재발 방지
    shorts = {r["name"]: r["short"] for r in geo["regions"]}
    assert shorts["구로구"] == "구로"
    assert shorts["시흥시"] == "시흥"
    assert shorts["군포시"] == "군포"
    assert shorts["중구"] == "중구"

    # P1-02: 전체 211개 아파트 단지 + 22개 랜드마크 100% 공간 경계 일치 검증
    reg_by_kb = {r["kb_code"]: r for r in geo["regions"]}
    for kb, cat in re_cat.REGION_CATALOG.items():
        gr = reg_by_kb[kb]
        for d in cat["dongs"]:
            for cx in d["complexes"]:
                assert _pip_polys(cx["lon"], cx["lat"], gr["polys"]), f"Out-of-bounds complex: {cat['name']} {cx['name']}"
    for lm in geo["landmarks"]:
        gr = reg_by_kb[lm["kb"]]
        assert _pip_polys(lm["lon"], lm["lat"], gr["polys"]), f"Out-of-bounds landmark: {lm['name']}"


def test_regulation_status_2026_12():
    # P0-03: 2026-12-18 기준 서울 25구 + 경기 14개 시·구 전역 규제 + 화성시 일부 규제(동탄구)
    reg_counts = {"regulated": 0, "partial": 0, "non_regulated": 0}
    for kb, cat in re_cat.REGION_CATALOG.items():
        reg_counts[cat["reg_status"]] += 1
        if cat["sido"] == "서울":
            assert cat["reg_status"] == "regulated", f"{cat['name']} must be regulated"
    assert reg_counts == {"regulated": 39, "partial": 1, "non_regulated": 27}
    for gg_reg in ("4129000000", "4113500000", "4117300000", "4131000000", "4146300000", "4121000000"):
        assert re_cat.REGION_CATALOG[gg_reg]["reg_status"] == "regulated"
    assert re_cat.REGION_CATALOG["4159000000"]["reg_status"] == "partial"


def test_re_release_logical_integrity_and_search_index():
    rel_dir = RC.active_release_dir()
    ok, rid, msg = RC.verify_release_manifest(rel_dir, check_hashes=True)
    assert ok, f"RE manifest invalid: {msg}"
    ok_log, log_msg = RC.verify_release_logical_integrity(rel_dir)
    assert ok_log, f"RE logical integrity failed: {log_msg}"

    payload = RC.load_regions_payload(rel_dir=rel_dir)
    assert len(payload["items"]) == 67
    # P1-05: 전체 동·단지 검색 가능 확인
    labels = {e["label"] for e in payload.get("search_entries") or []}
    for must_find in ("강남구 대치동", "은마아파트", "헬리오시티", "파크리오", "래미안 대치팰리스"):
        assert must_find in labels, f"Missing from search_entries: {must_find}"


def test_re_release_logical_integrity_blocks_mixed_generation(tmp_path):
    # P0-07: 체크섬이 맞아도 세대가 섞인 릴리스는 반드시 차단
    src = RC.active_release_dir()
    dst = tmp_path / "run_bad"
    shutil.copytree(src, dst)
    snap_p = dst / "snapshot.json"
    snap = json.loads(snap_p.read_text(encoding="utf-8"))
    snap["meta"]["run_id"] = 999999
    snap_p.write_text(json.dumps(snap, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    man_p = dst / "release.json"
    man = json.loads(man_p.read_text(encoding="utf-8"))
    man["checksums"]["snapshot.json"] = hashlib.sha256(snap_p.read_bytes()).hexdigest()
    man_p.write_text(json.dumps(man, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    ok_m, _, _ = RC.verify_release_manifest(dst, check_hashes=True)
    assert ok_m is True  # byte checksum matches
    ok_l, reason = RC.verify_release_logical_integrity(dst)
    assert ok_l is False and "run_id_mismatch" in reason


def test_node_js_bucket_hash_and_mortgage_rules():
    # P0-01 + P0-02 + P0-05: 실제 Node.js로 re_map.js 버킷 67/67 일치 & re_desk.js 2026-12 금융규정 검증!
    node = shutil.which("node")
    if not node:
        return
    codes = sorted(re_cat.REGION_CATALOG.keys())
    expected_buckets = {c: re_db.detail_bucket(c) for c in codes}
    js_script = f"""
    const fs = require('fs');
    const vm = require('vm');
    const sandbox = {{
      window: {{ addEventListener() {{}}, dispatchEvent() {{}}, location: {{ search: '' }} }},
      document: {{
        readyState: 'loading',
        addEventListener() {{}},
        documentElement: {{ getAttribute() {{ return 'light'; }} }},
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

    const expected = {json.dumps(expected_buckets)};
    let mism = 0;
    for (const [k, exp] of Object.entries(expected)) {{
      const got = sandbox.window.__RE_MD5_BUCKET16(k);
      if (got !== exp) mism++;
    }}
    const calc = sandbox.window.computeReMortgagePlan;
    // 1) 현금 0원 -> 0원 (9.5억 복구 금지!)
    const pZero = calc({{ cashEok: 0, incomeMan: 10000, baseRate: 4.4, years: 30, loanType: 'periodic', ltvMode: 'first', otherAnnualMan: 0, closingPct: 3 }});
    // 2) 현금 10억 · 연소득 3억 · 30년 주기형 · 비규제 -> 15~25억 구간 4억 한도 초과 불가 (기존 18.63억 오류 차단!)
    const pHigh = calc({{ cashEok: 10, incomeMan: 30000, baseRate: 4.4, years: 30, loanType: 'periodic', ltvMode: 'general', otherAnnualMan: 0, closingPct: 3 }});
    // 3) 현금 30억 · 연소득 5억 -> 25억 초과 구간 주담대 2억 상한!
    const pUltra = calc({{ cashEok: 30, incomeMan: 50000, baseRate: 4.4, years: 30, loanType: 'periodic', ltvMode: 'general', otherAnnualMan: 0, closingPct: 3 }});
    // 4) 기본값 (현금 4억, 연소득 1억, 4.4%, 30년 주기형, 생애최초 LTV 70%, 부대비 3%) -> 심사금리 5.60% (+1.20%p)
    const pBase = calc({{ cashEok: 4, incomeMan: 10000, baseRate: 4.4, years: 30, loanType: 'periodic', ltvMode: 'first', otherAnnualMan: 0, closingPct: 3 }});
    // 5) 규제지역 무주택 LTV 40%
    const pReg = calc({{ cashEok: 6, incomeMan: 15000, baseRate: 4.4, years: 30, loanType: 'periodic', ltvMode: 'regulated', otherAnnualMan: 0, closingPct: 3 }});
    // 6) 기존 부채 4천만/년일 때 총부담률 > 0
    const pDebt = calc({{ cashEok: 4, incomeMan: 10000, baseRate: 4.4, years: 30, loanType: 'periodic', ltvMode: 'first', otherAnnualMan: 4000, closingPct: 3 }});

    console.log(JSON.stringify({{ mism, pZero, pHigh, pUltra, pBase, pReg, pDebt }}));
    """
    out = subprocess.check_output([node, "-e", js_script], cwd=str(ROOT), text=True)
    res = json.loads(out)
    assert res["mism"] == 0, f"JS MD5 bucket mismatches: {res['mism']}"
    assert res["pZero"]["valid"] and res["pZero"]["maxBudgetEok"] == 0
    assert res["pHigh"]["actualLoanEok"] <= 6.0001
    assert res["pUltra"]["actualLoanEok"] <= 2.0001
    assert abs(res["pBase"]["stressRate"] - 5.60) < 1e-6
    assert abs(res["pBase"]["actualLoanEok"] - 5.81) < 0.05
    assert res["pReg"]["ltvPct"] == 40
    assert res["pDebt"]["totalBurdenPct"] >= 39


def test_kb_weekly_parser_preserves_missing_values():
    # P1-07: 결측값 제거로 잘못된 주간/4주/1년 변동률 산출 방지
    fake = {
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
    parsed = re_col.parse_kb_weekly_payload(fake)
    row = parsed["by_code"]["1168000000"]
    assert row["wow_pct"] is None  # 직전 주 결측 -> None!
    assert abs(row["m1_pct"] - 36.36) < 0.02  # 150 vs 110 (4주 전)
    assert row["y1_pct"] is None  # 52주 미만 -> None!


def test_re_routes_404_and_live_rates_outage(monkeypatch):
    client = web_app.app.test_client()
    for path in ("/re/", "/re/screener", "/re/comic", "/re/guide"):
        r = client.get(path)
        assert r.status_code == 200
        html = r.data.decode("utf-8")
        assert not re.search(r"<script(?![^>]*\bsrc=)[^>]*>", html, re.I)
        assert not re.search(r"\son[a-z]{2,20}\s*=", html, re.I)
        assert 'class="desk-switcher"' in html and 'href="/us' in html and 'href="/re' in html

    # P1-12: 미존재·유효하지 않은 날짜는 반드시 404!
    assert client.get("/re/comic/2026-12-20/").status_code == 404
    assert client.get("/re/comic/2026-12-32/").status_code == 404
    assert client.get("/api/re/briefing/2026-12-20.json").status_code == 404
    assert client.get("/api/re/region/bad_code").status_code == 400

    # P1-10: 채권 전체 수집 실패 시 Flask /api/re/live-rates 도 Edge와 동일하게 502 + ok=false!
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


def test_kei_drive_inbox_date_and_pii_guards(tmp_path, monkeypatch):
    day = "2026-12-21"
    inbox_day = tmp_path / day
    inbox_day.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(re_ny, "DRIVE_INBOX_CANDIDATES", [tmp_path])
    monkeypatch.setattr(re_ny, "INBOX_DIR", tmp_path / "local_empty")

    # 1) 날짜 불일치 파일 거부
    (inbox_day / f"kei_realestate_{day}.json").write_text(
        json.dumps({"as_of_date": "2026-12-20", "highlights": [{"topic": "테스트", "summary": "어제"}]}, ensure_ascii=False),
        encoding="utf-8",
    )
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


def test_dist_public_re_manifest_matches_actual_bytes():
    # P1-13: dist/api/re/release.json의 SHA-256이 실제 배포된 3핵심 + 16샤드와 100% 일치
    dist_re = ROOT / "webapp" / "dist" / "api" / "re"
    if not (dist_re / "release.json").is_file():
        return
    man = json.loads((dist_re / "release.json").read_text(encoding="utf-8"))
    for fname, exp in man["checksums"].items():
        actual = hashlib.sha256((dist_re / fname).read_bytes()).hexdigest()
        assert actual == exp, f"dist/api/re/{fname} SHA-256 mismatch"
    for bk, exp in man["shard_checksums"].items():
        actual = hashlib.sha256((dist_re / "details" / f"{bk}.json").read_bytes()).hexdigest()
        assert actual == exp, f"dist/api/re/details/{bk}.json SHA-256 mismatch"
