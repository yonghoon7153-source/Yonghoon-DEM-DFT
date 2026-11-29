"""우주배터리 읽기 목록 (2026-11-29) — /literature 🚀 묶음 · space-* 주제.

무엇을 지키는 시험인가
  ① 읽기 목록 (litdb/_curation/space_reading_list.json) 의 꼴 — 키 중복 · 주제 · 시나리오 A–E · 가설 H1–H6 ·
     주장 번호가 기획 등록부에 실제로 있는가 (등록부에 없는 V 번호를 적으면 빨간불)
  ② slug 를 적은 항목은 digest 가 실제로 있다 (없으면 화면이 '⚠ digest 없음' 으로 그리는지까지)
  ③ space-* 소속은 한 곳 (읽기 목록) — topics.json 의 논문 항목에 space-* 를 적으면 빨간불
  ④ digest 머리 표지 (<!-- space: … -->) 가 목록과 어긋나거나, 목록 밖 digest 에 표지가 있으면 빨간불
  ⑤ /literature 가 패널 · 칩 · 행을 계산값 그대로 그린다
  ⑥ 음성 경로: 없는 파일 · 깨진 JSON · 없는 digest · 어긋난 표지 · 틀린 V 번호를 실제로 잡는다

⛔ 이 시험이 못 하는 것
  · 논문 내용의 참 · 거짓, 시나리오 · 가설 배정의 옳고 그름은 보지 않는다 (Claude 1차 배정 · 사용자가 바꾼다).
  · 기획 주장 상태 (VERIFIED 등) 가 맞는지 보지 않는다 — 그건 기획의 판정이고 우리 확인은 our_check 에만 있다.
  · 브라우저를 띄우지 않는다 — 🚀 칩의 JS 거르기 실동작은 렌더 캡처로 따로 본다.
"""
import csv
import json
import os
import re
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import app as A          # noqa: E402
import data as D         # noqa: E402

REPO = D.ROOT
SOURCES = {"user_feed", "in_litdb", "archive", "doc_url"}
KINDS = {"paper", "doc"}
SCEN = {"A", "B", "C", "D", "E"}
HYP = {"H1", "H2", "H3", "H4", "H5", "H6"}
DOI_RE = re.compile(r"^10\.\d{4,9}/\S+$")


def register_ids() -> set:
    doc = json.loads(D.SPACE_LIST.read_text(encoding="utf-8"))
    f = REPO / doc["claim_register"]
    with f.open(encoding="utf-8") as fh:
        return {r["claim_id"] for r in csv.DictReader(fh)}


def problems(items, reg) -> list:
    """읽기 목록 항목의 꼴 검사 → 문제 문장 목록 (빈 목록 = 통과)."""
    out, seen = [], set()
    for it in items:
        k = it.get("key")
        if not k or k in seen:
            out.append(f"키 없음 또는 중복: {k!r}")
        seen.add(k)
        for fld in ("kind", "source", "title", "venue", "topic", "scenario", "hyp", "claim", "why", "our_check"):
            if fld not in it:
                out.append(f"{k}: {fld} 없음")
        if it.get("source") not in SOURCES:
            out.append(f"{k}: source {it.get('source')!r}")
        if it.get("kind") not in KINDS:
            out.append(f"{k}: kind {it.get('kind')!r}")
        if it.get("topic") not in D.SPACE_TOPICS:
            out.append(f"{k}: topic {it.get('topic')!r}")
        if not set(it.get("scenario") or []) <= SCEN:
            out.append(f"{k}: scenario {it.get('scenario')}")
        if not set(it.get("hyp") or []) <= HYP:
            out.append(f"{k}: hyp {it.get('hyp')}")
        bad = set(it.get("claim") or []) - reg
        if bad:
            out.append(f"{k}: 등록부에 없는 주장 번호 {sorted(bad)}")
        if it.get("doi") and not DOI_RE.match(it["doi"]):
            out.append(f"{k}: doi 꼴 {it['doi']!r}")
        if it.get("url") and not it["url"].startswith("https://"):
            out.append(f"{k}: url 꼴 {it['url']!r}")
        if it.get("source") == "archive" and not it.get("files"):
            out.append(f"{k}: 기획 ZIP 항목인데 files 없음")
        if it.get("source") == "in_litdb" and not it.get("slug"):
            out.append(f"{k}: in_litdb 인데 slug 없음")
        if not isinstance(it.get("our_check"), dict):
            out.append(f"{k}: our_check 는 사전이어야 한다")
    return out


@pytest.fixture(scope="module")
def reading():
    return json.loads(D.SPACE_LIST.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def client():
    return A.app.test_client()


# ── ① 꼴 ──────────────────────────────────────────────────────────────────
def test_reading_list_shape(reading):
    reg = register_ids()
    assert len(reg) == 30, "기획 주장 등록부가 30 건이 아니다 — 원문이 바뀌었으면 PROVENANCE 부터 본다"
    assert reading["topics"] == list(D.SPACE_TOPICS)
    assert problems(reading["items"], reg) == []


def test_shape_check_catches_bad_items(reading):
    """음성: 틀린 V 번호 · 없는 주제 · 중복 키 · 시나리오 F · 기획 ZIP 에 files 없음 을 실제로 잡는다."""
    reg = register_ids()
    base = dict(reading["items"][0])
    bads = [dict(base, claim=["V31"]), dict(base, topic="space-other"), dict(base, scenario=["F"]),
            dict(base, key=reading["items"][1]["key"]), dict(base, source="archive", files=[]),
            dict(base, doi="doi:10.1/x"), dict(base, our_check=[])]
    for b in bads:
        assert problems([reading["items"][1], b], reg), f"이 항목을 못 잡았다: {b.get('key')} {b.get('claim')} {b.get('topic')}"


# ── ② slug ↔ digest ───────────────────────────────────────────────────────
def test_slugs_resolve_to_digests(reading):
    pdir = D.LITDB / "papers"
    missing = [it["slug"] for it in reading["items"] if it.get("slug") and not (pdir / f"{it['slug']}.md").exists()]
    assert missing == [], f"slug 가 가리키는 digest 가 없다: {missing}"
    c = D.space_collection()
    assert c["error"] is None and c["counts"]["missing"] == 0
    assert c["counts"]["in"] == sum(1 for it in reading["items"] if it.get("slug"))
    assert sum(c["counts"][k] for k in ("in", "missing", "feed", "archive", "doc")) == len(reading["items"])


def test_missing_digest_is_flagged(tmp_path, reading):
    """음성: slug 를 적었는데 digest 가 없으면 status 'missing' · counts.missing 1."""
    lst = tmp_path / "list.json"
    it = dict(reading["items"][0], slug="no_such_digest_2026", source="user_feed")
    lst.write_text(json.dumps({"items": [it]}, ensure_ascii=False), encoding="utf-8")
    c = D.space_collection(papers_dir=tmp_path, path=lst)
    assert c["counts"]["missing"] == 1 and c["rows"][0]["status"] == "missing"


def test_missing_and_broken_list_are_not_silent(tmp_path):
    """음성: 파일이 없으면 '없음', JSON 이 깨지면 '못 읽음 — …' (둘 다 빈 목록으로 조용히 넘어가지 않는다)."""
    c = D.space_collection(path=tmp_path / "nope.json")
    assert c["error"] == "없음" and c["rows"] == []
    bad = tmp_path / "bad.json"
    bad.write_text("{not json", encoding="utf-8")
    c = D.space_collection(path=bad)
    assert c["error"].startswith("못 읽음") and c["rows"] == []


# ── ③ 한 곳 ───────────────────────────────────────────────────────────────
def test_space_membership_lives_only_in_reading_list():
    t = D.litdb_topics()
    for k in D.SPACE_TOPICS:
        assert k in t.get("_topics", {}), f"topics.json _topics 에 {k} 가 없다"
    dup = [pid for pid, e in t.items() if not pid.startswith("_") and isinstance(e, dict)
           and any(x.startswith("space-") for x in e.get("topics", []))]
    assert dup == [], f"topics.json 논문 항목에 space-* 가 적혀 있다 (소속은 읽기 목록 한 곳): {dup}"


def test_paper_topics_merge_without_cache_mutation(reading, monkeypatch):
    """음성 겸: topics.json 항목도 있는 논문에 space 주제를 덧붙여도 캐시 (topics.json 내용) 가 안 바뀐다."""
    it = next(i for i in reading["items"] if i.get("slug"))
    D.litdb_topics()
    monkeypatch.setitem(D._TOPICS_CACHE, it["slug"], {"topics": ["DFT-screening"], "gloss": None})
    before = json.dumps(D.litdb_topics(), sort_keys=True, ensure_ascii=False)
    a = D.paper_topics(it["slug"])["topics"]
    b = D.paper_topics(it["slug"])["topics"]
    assert it["topic"] in a and a == b, "두 번 부르면 같은 주제가 두 번 붙는다 — 캐시를 바꾸고 있다"
    assert json.dumps(D.litdb_topics(), sort_keys=True, ensure_ascii=False) == before
    card = next(p for p in D.list_papers() if p["id"] == it["slug"])
    assert it["topic"] in card["topics"]


# ── ④ digest 표지 ↔ 목록 ──────────────────────────────────────────────────
def test_digest_space_marks_agree_with_list(reading):
    by = {it["slug"]: it for it in reading["items"] if it.get("slug")}
    orphans, bad = [], []
    for f in sorted((D.LITDB / "papers").glob("*.md")):
        mk = D.space_digest_mark(f.stem)
        if not mk or not mk["comment"]:
            continue
        if f.stem not in by:
            orphans.append(f.stem)
        elif D.space_mark_state(by[f.stem], mk) != "일치":
            bad.append(f.stem)
    assert orphans == [], f"우주 표지가 있는데 읽기 목록에 없다: {orphans}"
    assert bad == [], f"digest 표지와 읽기 목록이 어긋난다: {bad}"


def test_mismatched_mark_is_caught(tmp_path, reading):
    """음성: digest 주석의 claim 이 목록과 다르면 '어긋남' · counts.mark_bad 1 · 표지 없으면 '표지 대기'."""
    it = dict(reading["items"][0], slug="toy_space_digest", scenario=["B"], hyp=["H1"], claim=["V02"])
    (tmp_path / "toy_space_digest.md").write_text(
        "# toy [우주]\n<!-- space: scenario=B · hyp=H1 · claim=V03 -->\n", encoding="utf-8")
    lst = tmp_path / "list.json"
    lst.write_text(json.dumps({"items": [it]}, ensure_ascii=False), encoding="utf-8")
    c = D.space_collection(papers_dir=tmp_path, path=lst)
    assert c["rows"][0]["mark_state"] == "어긋남" and c["counts"]["mark_bad"] == 1
    (tmp_path / "toy_space_digest.md").write_text(
        "# toy [우주]\n<!-- space: scenario=B · hyp=H1 · claim=V02 -->\n", encoding="utf-8")
    c = D.space_collection(papers_dir=tmp_path, path=lst)
    assert c["rows"][0]["mark_state"] == "일치" and c["counts"]["mark_bad"] == 0
    (tmp_path / "toy_space_digest.md").write_text("# toy\n", encoding="utf-8")
    c = D.space_collection(papers_dir=tmp_path, path=lst)
    assert c["rows"][0]["mark_state"] == "표지 대기"


# ── ⑤ 화면 ────────────────────────────────────────────────────────────────
def test_literature_renders_space_panel(client, reading):
    html = client.get("/literature").data.decode()
    c = D.space_collection()
    assert 'id="spacefold"' in html and 'data-tp="__space"' in html
    for k in ("in", "feed", "archive", "doc"):
        assert f'data-space-count="{k}">{c["counts"][k]}<' in html, k
    for it in reading["items"]:
        assert f'data-space-key="{it["key"]}"' in html, it["key"]
    assert "curTP==='__space'" in html, "🚀 칩의 거르기 분기가 없다"


def test_literature_shows_missing_digest(client, tmp_path, monkeypatch, reading):
    """음성: 목록이 없는 digest 를 가리키면 화면이 '⚠ digest 없음' 을 그린다 (조용히 '먹일 것' 으로 바꾸지 않는다)."""
    lst = tmp_path / "list.json"
    it = dict(reading["items"][0], slug="no_such_digest_2026")
    lst.write_text(json.dumps({"items": [it]}, ensure_ascii=False), encoding="utf-8")
    monkeypatch.setattr(D, "SPACE_LIST", lst)
    html = client.get("/literature").data.decode()
    assert 'data-space-count="missing">1<' in html and "⚠ digest 없음" in html


# ── ⑦ 시나리오 자세히 보기 · A 대 B · 볼거리 (2026-11-29) ────────────────────
#  내용 한 곳 = space/content/*.json · 검사는 tools/space/build_atlas.py 의 explainers() · watchlist() (우주 사이트와 같은 판정)
def test_literature_renders_space_extras(client):
    x = D.space_extras()
    assert x["error"] is None, x["error"]
    html = client.get("/literature").data.decode()
    assert 'id="spacex"' in html and "data-space-compare" in html and "data-space-watch" in html
    for sid in "ABCDE":
        assert f'data-space-scen="{sid}"' in html, sid
    for it in x["watch"]["items"]:
        assert f'data-watch-id="{it["id"]}"' in html, it["id"]
    # 칸마다 근거 표지가 하나씩 — 설명 칸 + 비교 칸 (A · B) 수와 같아야 한다
    n_cells = sum(len(s["facts"]) for s in x["explain"]["scenarios"].values()) + 2 * len(x["explain"]["compare_ab"]["rows"])
    assert html.count('data-basis="') == n_cells


def test_space_extras_error_is_visible(client, tmp_path, monkeypatch):
    """음성: 근거 표지가 어휘 밖이면 내용을 비우고 화면에 ⚠ 를 그린다 (옛 내용을 조용히 보이지 않는다)."""
    import shutil
    shutil.copy(D.SPACE_CONTENT / "watchlist.json", tmp_path / "watchlist.json")
    ex = json.loads((D.SPACE_CONTENT / "scenario_explainers.json").read_text(encoding="utf-8"))
    ex["scenarios"]["A"]["facts"][0]["basis"] = "추정"
    (tmp_path / "scenario_explainers.json").write_text(json.dumps(ex, ensure_ascii=False), encoding="utf-8")
    monkeypatch.setattr(D, "SPACE_CONTENT", tmp_path)
    html = client.get("/literature").data.decode()
    assert "data-space-x-error" in html and "근거 표지가 어휘 밖" in html
    assert 'data-space-scen="A"' not in html


def test_space_watch_links_are_https_only(tmp_path):
    """음성: 볼거리에 javascript: · http: 주소가 들어오면 검사가 막는다 (화면이 링크로 그리기 전에)."""
    wl = json.loads((D.SPACE_CONTENT / "watchlist.json").read_text(encoding="utf-8"))
    (tmp_path / "scenario_explainers.json").write_text((D.SPACE_CONTENT / "scenario_explainers.json").read_text(encoding="utf-8"), encoding="utf-8")
    for bad in ("javascript:alert(1)", "http://example.com/x"):
        wl["items"][0]["url"] = bad
        (tmp_path / "watchlist.json").write_text(json.dumps(wl, ensure_ascii=False), encoding="utf-8")
        x = D.space_extras(content_dir=tmp_path)
        assert x["watch"] is None and "https 주소가 아니다" in (x["error"] or ""), bad
