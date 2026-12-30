#!/usr/bin/env python3
"""트랙 화면 (2026-12-28) — 지금 한 장 · 단계표 · 판정 파일을 읽는 길과 /zn · /li2s-cathode · /space-battery · /agc-li.

지키려는 것 둘: ① 화면이 손으로 적은 글이 아니라 **날마다 고치는 파일**에서 온다 ② 못 읽은 것을 '없음' 으로 그리지 않는다.
python3 -m pytest webapp/tests/test_tracks.py
"""
import datetime as dt
import html as _html
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "webapp"))
sys.path.insert(0, str(ROOT / "tools"))

import app as A                                                  # noqa: E402
import nav as N                                                  # noqa: E402
import tracks as T                                               # noqa: E402

PAGES = {"/zn": "zn", "/li2s-cathode": "li2s-cathode", "/space-battery": "space-battery", "/agc-li": "agc-li", "/sib": "sib"}


def _get(url):
    r = A.app.test_client().get(url)
    assert r.status_code == 200, (url, r.status_code)
    return r.get_data(as_text=True)


def _main(h):
    return h[h.index('<main'):h.index('</main>')]


def _text(h):
    return re.sub(r"\s+", " ", _html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<(script|style)\b.*?</\1>", " ", h, flags=re.S))))


def _plain(s):
    """강조 부호와 빈칸만 지운다 — 기록의 문장과 화면의 문장을 글자로 견주려고."""
    return re.sub(r"[*`\s]+", "", s)


def _mini(tmp_path, now=None, tracks=None, decisions=None):
    """작은 가짜 저장소 — 필요한 파일만."""
    (tmp_path / "kb").mkdir(exist_ok=True)
    (tmp_path / "db/pipelines").mkdir(parents=True, exist_ok=True)
    (tmp_path / "db/governance").mkdir(parents=True, exist_ok=True)
    if now is not None:
        (tmp_path / T.NOW_REL).write_text(now, encoding="utf-8")
    (tmp_path / T.LEDGER_REL).write_text(json.dumps({"tracks": tracks or []}, ensure_ascii=False), encoding="utf-8")
    (tmp_path / "db/governance/decisions.json").write_text(
        json.dumps({"decisions": decisions or []}, ensure_ascii=False), encoding="utf-8")
    return tmp_path


NOW = """# 지금 한 장

최종 갱신 2026-12-28 (새벽)

## 도는 계산

| 기계 | 지금 | 끝나면 |
|---|---|---|
| 가 | Zn 둘째 묶음 | 올리는 줄 `x.sh upload` |

## 사용자를 기다리는 것

1. 첫째
2. 둘째
   이어지는 줄

## 다음 차례

## 지금 건드리지 않는 것

- **파일**: 그대로
"""


def _track(**kw):
    t = {"slug": "a", "url": "/a", "name": "가", "first_author": "나", "question": "?", "state": "run", "state_text": "돈다",
         "updated": "2026-12-28", "hub": None, "card": None, "scopes": ["x."], "stages": []}
    t.update(kw)
    return t


# ── 지금 한 장 ───────────────────────────────────────────────────────────────
def test_now_page_reads_the_real_file():
    n = T.now_page()
    assert n["ok"] and not n["missing"], n["missing"]
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", n["updated"])
    assert n["running"] and all(r["machine"] and r["now"] for r in n["running"])
    assert n["waiting"] and n["next"] and n["hold"]


def test_now_page_tells_empty_from_unreadable(tmp_path):
    """⛔음성: 비어 있는 절 (할 일 없음) 은 못 읽음이 아니고, 제목이 사라진 절과 칸 수가 안 맞는 표 줄은 못 읽음이다."""
    n = T.now_page(_mini(tmp_path, NOW), today=dt.date(2026, 12, 29))
    assert n["running"] == [{"machine": "가", "now": "Zn 둘째 묶음", "after": "올리는 줄 `x.sh upload`"}]
    assert n["waiting"] == ["첫째", "둘째 이어지는 줄"] and n["next"] == [] and n["missing"] == [] and not n["stale"]
    n = T.now_page(_mini(tmp_path, NOW.replace("## 다음 차례", "## 다음")))
    assert n["missing"] == ["다음 차례"]
    n = T.now_page(_mini(tmp_path, NOW.replace("| 가 | Zn 둘째 묶음 |", "| 가 | Zn | 둘째 묶음 |")))
    assert n["missing"] == ["도는 계산"] and n["running"] == []
    n = T.now_page(_mini(tmp_path, NOW), today=dt.date(2026, 12, 31))
    assert n["stale"] and n["age"] == 3
    (tmp_path / T.NOW_REL).unlink()
    n = T.now_page(tmp_path)
    assert not n["ok"] and n["why"]


def test_now_days_is_the_same_number_as_the_kb_check():
    import kb_wiki
    assert T.NOW_DAYS == kb_wiki.NOW_DAYS and T.NOW_REL == kb_wiki.NOW_REL
    assert tuple(T._NOW_SECTIONS.values()) == kb_wiki.NOW_HEADS      # 제목이 갈라지면 올리기 전 검사가 헛것을 잰다


# ── 단계표 ───────────────────────────────────────────────────────────────────
def test_ledger_is_sound():
    err, _warn = T.check()
    assert err == []


def test_check_catches_broken_ledger(tmp_path):
    """⛔음성: 깨진 경로 · 모르는 상태 · 겹친 주소 · 죽은 마감 결정 · 빈 칸을 하나씩 넣으면 하나씩 잡힌다."""
    ok = {"id": "D-2026-12-01-x", "decision_state": "active", "status": "active", "scope": "x.y",
          "ratification": {"timestamp": "2026-12-01T00:00:00Z"}}
    assert T.check(_mini(tmp_path, tracks=[_track(closings=["D-2026-12-01-x"])], decisions=[ok])) == ([], [])
    for bad, word in ((_track(card="db/none.json"), "깨진 경로"), (_track(state="좋음"), "모르는 상태"),
                      (_track(stages=[{"n": "0", "title": "t", "state": "?"}]), "모르는 상태"),
                      (_track(stages=[{"n": "0", "title": "t", "state": "run", "record": "kb/none.md"}]), "깨진 경로"),
                      (_track(stages=[{"n": "0", "title": "t", "state": "run", "quote": [{"path": "db/pipelines/track_ladders.json", "at": ["없는 열쇠"]}]}]), "문장을 못 찾는다"),
                      (_track(figures=[{"png": "docs/none.png", "csv": "db/pipelines/track_ladders.json", "caption": "x"}]), "깨진 경로"),
                      (_track(closings=["D-2026-12-02-none"]), "살아 있지 않다"), (_track(first_author=""), "first_author"),
                      (_track(updated="어제"), "날짜가 아니다")):
        err, _ = T.check(_mini(tmp_path, tracks=[bad], decisions=[ok]))
        assert any(word in e for e in err), (word, err)
    err, _ = T.check(_mini(tmp_path, tracks=[_track(), _track()], decisions=[ok]))
    assert sum("겹친다" in e for e in err) == 2
    (tmp_path / T.LEDGER_REL).write_text("{", encoding="utf-8")
    assert T.check(tmp_path)[0] and T.tracks(tmp_path) == []


def test_behind_sees_a_newer_hub_and_a_newer_decision(tmp_path):
    """⛔음성: 허브나 결정이 단계표보다 새것이면 경고가 나고, 같은 날이면 안 난다. 비준 시각은 한국 날짜로 읽는다."""
    d = {"id": "D-2026-12-20-x", "decision_state": "active", "status": "active", "scope": "x.y",
         "ratification": {"timestamp": "2026-12-27T17:05:06Z"}}
    root = _mini(tmp_path, tracks=[_track(hub="kb/h.md")], decisions=[d])
    (root / "kb/h.md").write_text("---\ntitle: h\nupdated: 2026-12-28\n---\n", encoding="utf-8")
    assert T.ratified_on(d) == "2026-12-28"                       # UTC 로는 27 일이다
    assert T.track("a", root)["behind"] == []
    (root / "kb/h.md").write_text("---\ntitle: h\nupdated: 2026-12-30\n---\n", encoding="utf-8")
    assert len(T.track("a", root)["behind"]) == 1 and T.check(root)[1]
    d["ratification"]["timestamp"] = "2026-12-29T15:00:01Z"
    root = _mini(tmp_path, tracks=[_track(hub="kb/h.md")], decisions=[d])
    assert len(T.track("a", root)["behind"]) == 2


def test_short_title_only_cuts_the_repeated_name():
    assert T.short_title("Zn 배터리 (1저자 = 채정) — 카드 개정 4: 옮긴다", "Zn 배터리") == "카드 개정 4: 옮긴다"
    keep = "우주 HTCS 1호를 계산 없이 닫는다 — 찾은 실험 보고로는 …"
    assert T.short_title(keep, "우주배터리") == keep


# ── 기록의 문장 · 마감 ───────────────────────────────────────────────────────
def test_record_text_copies_or_says_nothing(tmp_path):
    """⛔음성: 열쇠가 둘 걸리거나 · 없거나 · 문장이 아니면 빈 글을 준다 (비슷한 것을 골라 주지 않는다)."""
    (tmp_path / "r.json").write_text(json.dumps({"2_허용 (이대로만)": [" 가 ", {"나": "다"}], "3_금지": "라", "3_금지_더": "마", "n": 1},
                                                ensure_ascii=False), encoding="utf-8")
    R = lambda *at: T.record_text("r.json", at, tmp_path)                                   # noqa: E731
    assert R("2_허용", 0) == "가" and R("2_허용", 1, "나") == "다"
    assert R("3_금지") == "라", "글자가 똑같은 열쇠가 있으면 그것이다"
    assert R("3_금") == "" and R("없음") == "" and R("2_허용") == "" and R("2_허용", 2) == "" and R("n") == ""
    assert T.record_text("none.json", ["n"], tmp_path) == ""


def test_closings_find_the_record_and_its_sentences(tmp_path):
    """마감 결정 → 기록 파일 → 허용 서술. 결정이 파일을 안 대면 기록의 `decision` 칸으로 찾는다. ⛔음성: 죽은 결정 · 옛 결정은 안 나온다."""
    def dec(i, day, state="active", **kw):
        return {"id": i, "kind": "closure", "title": f"{i} — 닫는다", "decision_state": state, "status": state, "scope": "x.y",
                "ratification": {"timestamp": f"{day}T00:00:00Z"}, **kw}
    root = _mini(tmp_path, tracks=[_track(axis="structure")], decisions=[
        dec("D-2026-12-01-a", "2026-12-01", record="db/properties/a_closed_x.json"), dec("D-2026-12-02-b", "2026-12-02"),
        dec("D-2026-12-03-c", "2026-12-03"), dec("D-2026-11-01-old", "2026-11-01"),
        dec("D-2026-12-04-dead", "2026-12-04", state="proposed")])
    (root / "db/properties").mkdir()
    (root / "db/properties/a_closed_x.json").write_text(json.dumps({"2_허용_서술_이대로만": ["하나", "둘", "⚠ 읽는 법"]}, ensure_ascii=False), encoding="utf-8")
    (root / "db/properties/b_closed_x.json").write_text(json.dumps({"decision": "D-2026-12-02-b", "허용_서술": {"①": "셋", "⚠_x": "넷"}}, ensure_ascii=False), encoding="utf-8")
    got = {r["id"]: r for r in T.closings("2026-12-01", root=root)}
    assert list(got) == ["D-2026-12-03-c", "D-2026-12-02-b", "D-2026-12-01-a"]
    assert got["D-2026-12-01-a"]["sentences"] == ["하나", "둘"] and got["D-2026-12-01-a"]["axis"] == "structure"
    assert got["D-2026-12-02-b"]["sentences"] == ["셋"] and got["D-2026-12-02-b"]["record"].endswith("b_closed_x.json")
    assert got["D-2026-12-03-c"]["record"] == "" and got["D-2026-12-03-c"]["sentences"] == []
    assert "D-2026-11-01-old" in {r["id"] for r in T.closings("2026-12-01", extra_ids=("D-2026-11-01-old",), root=root)}


def test_real_closings_all_have_a_record_or_say_so():
    """10-30 뒤의 마감은 기록 파일이 있다 — 기록 없이 닫은 것 하나 (B 자리 UMA 비교의 G4) 만 빼고."""
    rows = T.closings("2026-10-30")
    assert [r["id"] for r in rows if not r["record"]] == ["D-2026-11-09-b2o3-site-screen-g4-close"]
    assert all(r["sentences"] for r in rows if r["record"])


def test_track_axes_are_known_to_the_home_page():
    import data as D
    known = {k for k, *_ in D.HIGHLIGHT_AXES}
    assert {t["axis"] for t in T.ledger()["tracks"] if t.get("axis")} <= known


def test_closing_cards_follow_the_ledger(monkeypatch):
    """마감을 비준하면 홈 카드가 생긴다. ⛔음성: 화면 금지 단위가 든 문장은 옮기지 않는다 · 셋째 문장부터는 수만 적는다."""
    import data as D
    cards = {c["key"]: c for c in D._closing_cards()}
    assert len(cards) == len(T.closings("2026-10-30")) + 1                                  # +1 = 10-01 cascade v6
    b = cards["closed_b2o3_site_dft_closed"]
    assert b["d"] == "2026-12-28" and T.record_text("db/properties/b2o3_site_dft_closed_2026_12_24.json", ["2_허용_서술_이대로만", 0]) in b["n"]
    row = {"id": "D-2026-12-30-t", "title": "가 — 나", "date": "2026-12-30", "record": "db/x.json", "axis": "",
           "sentences": ["σ = 1.2 mS cm⁻¹ · 3 S/cm", "둘", "셋"]}
    monkeypatch.setattr(T, "closings", lambda *a, **k: [row])
    c = D._closing_cards()[0]
    assert "S/cm" not in c["n"] and "싣지 않는 단위" in c["n"] and "셋" not in c["n"] and "문장 1 개" in c["n"]
    assert c["axis"] == "closure" and c["t"] == "마감: 가" and c["v"] == "나"


# ── 판정 파일 · 그림 ─────────────────────────────────────────────────────────
def test_verdict_rows_copy_the_tool_text(tmp_path):
    for v in T.track("zn")["verdicts"]:
        r = T.verdict_rows(v["file"])
        raw = (ROOT / v["file"]).read_text(encoding="utf-8")
        assert r["ok"] and r["rows"] and all(x["name"] in raw and x["value"] in raw for x in r["rows"])
        assert len(r["rows"]) == len(re.findall(r"^\s*\[", raw, re.M)), "판정 줄을 빠뜨렸다"
    (tmp_path / "v.txt").write_text("── 판정\n  [통과] ① 가 — 1\n", encoding="utf-8")
    assert not T.verdict_rows("v.txt", tmp_path)["ok"]             # '판정:' 줄이 없다
    assert not T.verdict_rows("none.txt", tmp_path)["ok"]


def test_picture_refuses_active_content(tmp_path):
    assert "<svg" in T.picture("docs/collab/zn_day01_2026_12_23.html", "exchange")
    p = tmp_path / "p.html"
    for bad in ('<svg onload="x()"></svg>', "<script>1</script>", '<svg><image href="https://x.y/z.png"/></svg>'):
        p.write_text(f"<!-- zn_draw:a -->{bad}<!-- /zn_draw -->", encoding="utf-8")
        assert T.picture("p.html", "a", tmp_path) == "", bad
    assert T.picture("p.html", "b", tmp_path) == "" and T.picture("none.html", "a", tmp_path) == ""


# ── 화면 ─────────────────────────────────────────────────────────────────────
def test_track_pages_show_their_ledger_row():
    for url, slug in PAGES.items():
        h = _get(url)
        body, t = _text(_main(h)), T.track(slug)
        assert t["question"] in body and t["state_text"] in body, url
        for s in t["stages"]:
            assert s["title"] in body and s["word"] in body, (url, s["title"])
        assert "파일 없음" not in body, url
        assert re.search(rf'href="{url}" aria-current="page"', h), f"{url}: 사이드바에서 안 켜진다"


def test_track_page_links_are_alive():
    c = A.app.test_client()
    gov = c.get("/governance").get_data(as_text=True)
    for url in PAGES:
        for u in sorted(set(re.findall(r'href="(/[^"]*)"', _main(_get(url))))):
            u = _html.unescape(u)
            if u.startswith("/governance#"):
                assert f'id="{u.split("#", 1)[1]}"' in gov, (url, u)
            else:
                assert c.get(u.split("#")[0]).status_code == 200, (url, u)


def test_zn_page_shows_running_checks_reports_and_pictures():
    h = _main(_get("/zn"))
    body = _text(h)
    for r in T.now_rows(T.track("zn"), T.now_page()):
        assert r["machine"] in body
    for v in T.track("zn")["verdicts"]:
        r = T.verdict_rows(v["file"])
        assert r["verdict"] in body
        for x in r["rows"]:
            if not x["name"].startswith("·"):
                assert x["name"] in body and re.sub(r"\s+", " ", x["value"]) in body, x["name"]
    import data as D
    for r in D.COLLAB_REPORTS:
        if r["nav_parent"] == "/zn":
            assert f'href="/reports/{r["slug"]}"' in h, r["slug"]
    assert h.count("<figure") == 2 and h.count("<svg") >= 2
    assert T.topic_papers("Zn-battery") > 0 and f"논문 {T.topic_papers('Zn-battery')} 편" in body


def test_pages_keep_withheld_values_out():
    """⛔음성: Li₂S 양극의 에너지 · 장벽 · 띠틈과 보류한 열팽창 값은 화면에 없다 (위치만)."""
    body = _text(_main(_get("/li2s-cathode")))
    assert not re.search(r"\d\.\d+\s*(eV|meV)", body), re.findall(r".{30}\d\.\d+\s*m?eV", body)[:3]
    body = _text(_main(_get("/space-battery")))
    assert "K⁻¹" not in body and not re.search(r"10⁻⁶", body)


def test_composition_pages_open_with_the_ledger_panel():
    """B₂O₃ · Nd 화면의 맨 위 = 단계표. 확정 문장은 기록의 글자 그대로이고, scope 로만 걸리는 마감도 결정 표에 있다."""
    for url in ("/composition/b2o3", "/composition/modelc_nd_doped"):
        h = _main(_get(url))
        body, t = _text(h), T.track_at(url)
        assert t["state_text"] in body, url
        n = 0
        for s in t["stages"]:
            assert s["title"] in body, (url, s["title"])
            for q in s["quotes"]:
                assert _plain(q) in _plain(body), (url, q[:80])
                n += 1
        assert n, url
        for c in t["closings"]:
            assert f'href="/governance#{c["id"]}"' in h, (url, c["id"])
    h = _main(_get("/composition/b2o3"))
    assert 'href="/reports/b2o3-site"' in h and "b2o3_bo_placement_dos_pdos.png" in h
    dec = T.merged_decisions({"live": [], "folded": []}, T.track_at("/composition/b2o3"))["live"]
    assert dec[0]["kind"] == "closure" and len({d["id"] for d in dec}) == len(dec)
    assert "D-2026-12-24-b2o3-site-dft-closed" in {d["id"] for d in dec}


def test_every_track_page_opens_with_its_ledger_row():
    """단계표에 있는 트랙의 화면은 모두 그 줄로 시작한다 — 화면만 옛 상태로 남는 일을 막는다 (12-28 에 li2s · cascade · 점착이 그랬다)."""
    old = [t for t in T.tracks() if t["url"] not in PAGES and not t["url"].startswith("/composition/")]
    assert {t["url"] for t in old} == {"/li2s", "/cascade", "/adhesion", "/sdcp", "/interface-thermo"}
    for t in old:
        h = _main(_get(t["url"]))
        body, stages = _text(h), T.track_at(t["url"])["stages"]
        assert t["state_text"] in body and stages, t["url"]
        assert body.index(t["state_text"]) < 1500, (t["url"], "지금까지 칸이 아래로 내려갔다")
        for s in stages:
            assert s["title"] in body, (t["url"], s["title"])
            for q in s["quotes"]:
                assert q and _plain(q) in _plain(body), (t["url"], (q or "못 찾은 문장")[:80])


def test_a_page_without_its_row_says_so(monkeypatch):
    """⛔음성: 단계표에서 그 줄이 빠지면 빈 화면이 아니라 못 읽었다고 적는다."""
    monkeypatch.setattr(T, "track_at", lambda *a, **k: None)
    for url in ("/sdcp", "/li2s", "/cascade/rebuild"):
        body = _text(_main(_get(url)))
        assert "현황 줄을 못 읽었다" in body or "단계표를 못 읽었다" in body, url


def test_adhesion_page_reads_every_scope():
    """점착 결정은 scope 셋에 흩어져 있다 — 하나만 읽으면 11 월 뒤의 결정 (입계 · 리튬이 찬 탄소 층) 이 화면에 없다."""
    t, h = T.track_at("/adhesion"), _get("/adhesion")
    assert set(t["scopes"]) == {"adhesion.", "interface.adhesion.", "wad."}
    live = T.decisions_in(t["scopes"])["live"]
    raw = T.raw_decisions()
    for x in t["scopes"]:
        mine = [d["id"] for d in live if str(raw[d["id"]].get("scope") or "").startswith(x)]
        assert mine, x
        assert all(i in h for i in mine), x


def test_documents_point_to_what_came_later():
    """재건 일지는 10-04 에서 멈췄고 방법 문서는 '왜 그 값인가' 를 말하지 않는다 — 둘 다 맨 위에서 그 답이 있는 곳을 가리킨다."""
    h = _main(_get("/cascade/rebuild"))
    body, t = _text(h), T.track_at("/cascade")
    log = (ROOT / "kb/projects/cascade_rebuild_log_2026_09.md").read_text(encoding="utf-8")
    assert 'href="/cascade"' in h and f"일지는 {re.search(r'^updated: *([0-9-]+)', log, re.M).group(1)} 까지다" in body
    assert all(s["title"] in body for s in t["stages"])
    h = _main(_get("/methods"))
    items = json.loads((ROOT / "db/governance/method_basis.json").read_text(encoding="utf-8"))["items"]
    assert "method_literature_basis.md" in h and f"값 · 방법 {len(items)}개" in _text(h)
    for v in {i["verdict"] for i in items}:
        assert f"{v} {sum(i['verdict'] == v for i in items)}" in _text(h), v


def test_kb_lint_reads_the_ledger(monkeypatch, capsys):
    """단계표의 오류는 kb 검사에서 걸린다 (push 직전 훅이 그 검사를 부른다). 검사가 못 돌아도 오류다."""
    import kb_wiki as K
    monkeypatch.setattr(sys, "argv", ["kb_wiki.py", "lint"])
    monkeypatch.setattr(T, "check", lambda root=None: (["가짜 단계표 오류"], ["가짜 낡음"]))
    assert K.main() == 1
    out = capsys.readouterr().out
    assert "가짜 단계표 오류" in out and "가짜 낡음" in out

    def boom(root=None):
        raise ValueError("못 읽음")
    monkeypatch.setattr(T, "check", boom)
    assert K.main() == 1 and "트랙 단계표 검사 실패" in capsys.readouterr().out


def test_li2s3_sentences_stay_together():
    """li2s-3 마감 기록은 앞의 두 문장을 떼어 쓰지 말라고 적었다 — 단계표도 셋을 한 묶음으로 싣는다."""
    t = next(t for t in T.ledger()["tracks"] if t["slug"] == "li2s-glass")
    q = [q["at"][-1] for s in t["stages"] if s["n"] == "li2s-3" for q in s["quote"]]
    assert q[:2] == [0, 1]


# ── 홈 ───────────────────────────────────────────────────────────────────────
def test_home_opens_with_now_tracks_and_decisions():
    h = _main(_get("/"))
    body, n = _text(h), T.now_page()
    for r in n["running"]:
        assert r["machine"] in body
    for t in T.tracks():
        assert f'href="{t["url"]}"' in h and t["state_text"] in body, t["slug"]
    for d in T.recent_decisions(8):
        assert f'href="/governance#{d["id"]}"' in h, d["id"]
    assert h.index("지금 도는 계산") < h.index("이번 주 바뀐 것"), "지금 칸이 카드보다 아래로 내려갔다"


def test_home_says_when_it_could_not_read(monkeypatch):
    """⛔음성: 지금 한 장이 없거나 묵었거나 절이 사라지면 화면이 그렇게 적는다 — 빈칸이나 '없음' 으로 그리지 않는다."""
    real = T.now_page()
    monkeypatch.setattr(T, "now_page", lambda *a, **k: {**real, "ok": False, "why": "파일을 못 읽었다 (X)"})
    assert "지금 한 장을 못 읽었다" in _text(_main(_get("/")))
    monkeypatch.setattr(T, "now_page", lambda *a, **k: {**real, "stale": True, "age": 9, "running": [], "missing": ["도는 계산", "다음 차례"]})
    body = _text(_main(_get("/")))
    assert "9 일 묵었다" in body and "표를 못 읽었다" in body and "이 절을 못 읽었다" in body and "도는 계산이 없다" not in body
    monkeypatch.setattr(T, "now_page", lambda *a, **k: {**real, "running": [], "missing": []})
    assert "도는 계산이 없다" in _text(_main(_get("/")))


def test_doclite_links_only_what_exists():
    with A.app.app_context():
        out = str(A._doclite("보기 `kb/NOW.md` · `kb/none_x.md` · D-2026-12-23-zn-binder-cluster · D-2026-12-23-none"))
    assert '<a href="/kb?path=kb/NOW.md">' in out and "path=kb/none_x.md" not in out
    assert 'href="/governance#D-2026-12-23-zn-binder-cluster"' in out and "#D-2026-12-23-none" not in out


# ── 사이드바 ─────────────────────────────────────────────────────────────────
def test_sidebar_text_comes_from_the_ledger(tmp_path):
    """부제와 결정 수가 단계표 · 원장에서 온다. ⛔음성: 단계표를 못 읽으면 항목에 적힌 부제로 돌아가고 죽지 않는다."""
    side = {it["url"]: it for sec in N.sidebar() for it in sec["links"]}
    for t in T.tracks():
        if t["url"] in side and any(i.get("track") == t["slug"] for sec in N.SECTIONS for i in sec["items"]):
            assert side[t["url"]]["sub"] == t["state_text"], t["url"]
            n = T.count_live(t)
            assert side[t["url"]]["badge"] == (f"결정 {n}" if n else None), t["url"]
    (tmp_path / "db").mkdir()
    side = {it["url"]: it for sec in N.sidebar(root=tmp_path) for it in sec["links"]}
    assert side["/zn"]["sub"] and not side["/zn"].get("badge")


def test_zn_has_its_own_section_with_one_line():
    """사용자 2026-12-28 'zn도 새로 섹션 만들어서 넣고' — 캠페인 토글 밖에 늘 보인다. 날짜 페이지 줄은 늘리지 않는다 (11-24)."""
    sec = next(s for s in N.SECTIONS if s["id"] == "nav-zn")
    assert sec["label"] == "Zn 배터리" and [i["url"] for i in sec["items"]] == ["/zn"] and not sec.get("fold")
    h = _get("/zn")
    side = h[h.index("<nav"):h.index("</nav>")]
    a = side.index('id="nav-zn"')
    assert '<details' not in side[a:side.index('href="/zn"', a)], "Zn 줄이 접힘 토글 안에 있다"


if __name__ == "__main__":
    import pytest
    sys.exit(pytest.main([__file__, "-q"]))
