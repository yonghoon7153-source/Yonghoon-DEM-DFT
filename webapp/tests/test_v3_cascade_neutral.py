#!/usr/bin/env python3
"""test_v3_cascade_neutral.py — `/cascade` 재계산 패널 (산소의 몫과 금속의 몫 · 2026-12-28).

결속: 숫자와 문장은 `data.cascade_neutral()` 하나에서만 온다 — 결정 active · 원자료 판독의 지문 = 결과 기록 ·
기록의 다섯 판정 = 판독. 하나라도 어긋나면 사유만 (표 · 그림 · 숫자 0 개).

⛔ 이 시험이 **못 하는 것**
  · 판정이 옳은지 보지 않는다 (판독기와 결과 기록의 selftest 몫) — 화면이 기록과 같은가만 본다.
  · 브라우저를 안 띄운다 — 그림의 모양은 2026-12-28 에 세 화면 (데스크톱 · 폰 · 어두운 테마) 으로 봤다.

    pytest webapp/tests/test_v3_cascade_neutral.py -q
"""
import csv
import html as H
import json
import re
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "webapp"))

import app as A       # noqa: E402
import data as D      # noqa: E402

REC = json.loads(D.CASCADE_NEUTRAL_RESULT.read_text(encoding="utf-8"))
READ = json.loads((ROOT / REC["원자료"]["폴더"] / "reading.json").read_text(encoding="utf-8"))
SUB = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")


def _section(page: str) -> str:
    i, j = page.find('id="neutral"'), page.find('id="bundle2"')
    assert 0 <= i < j, "재계산 패널이 묶음 2 앞에 없다"
    return page[i:j]


def _flat(s: str) -> str:
    return re.sub(r"\s+", " ", H.unescape(re.sub(r"<[^>]+>", " ", s)))


@pytest.fixture(scope="module")
def client():
    A.app.config["TESTING"] = True
    return A.app.test_client()


@pytest.fixture(scope="module")
def sec(client):
    return _section(client.get("/cascade").get_data(as_text=True))


def _fake(tmp_path, monkeypatch, rec=None, reading=None):
    """결과 기록과 원자료를 딴 폴더에 두고 거기서 읽게 한다 (진짜 기록은 건드리지 않는다)."""
    raw = tmp_path / REC["원자료"]["폴더"]
    raw.mkdir(parents=True)
    (raw / "reading.json").write_bytes(reading if reading is not None else (ROOT / REC["원자료"]["폴더"] / "reading.json").read_bytes())
    p = tmp_path / "result.json"
    p.write_text(json.dumps(rec if rec is not None else REC, ensure_ascii=False), encoding="utf-8")
    monkeypatch.setattr(D, "ROOT", tmp_path)
    monkeypatch.setattr(D, "CASCADE_NEUTRAL_RESULT", p)


def _no_numbers(client, word):
    n = D.cascade_neutral()
    assert n["ok"] is False and word in n["why"] and set(n) == {"ok", "why"}, n
    s = _section(client.get("/cascade").get_data(as_text=True))
    assert 'id="nq-gate"' in s and word in _flat(s) and "<svg" not in s and "29/29" not in s and 'id="nq-table"' not in s


def test_answers_are_the_record_word_for_word(sec):
    """양성: 다섯 문장과 센 수가 결과 기록 · 원자료 판독과 같다."""
    text = _flat(sec)
    for (k, v), q in zip(REC["1_판정"].items(), ("V1_oxygen", "V2_site", "V3_voltage", "V4_functional", "V5_additive")):
        assert v["문장"] == READ[q]["verdict"] and v["문장"] in text and f">{READ[q]['count']}<" in sec, k
    assert "자리는 조성으로 센 것이라 금속이 실제로 어디에 들어가는지는 모른다" in text
    assert "센 수는 서로 독립된 확인이 아니다" in text and "도핑된 결정을 만들어 본 DFT 가 아니다" in text


def test_the_second_answer_says_it_is_the_composition(sec, client, tmp_path, monkeypatch):
    """둘째 답 (자리) 곁에 '금속이 아니라 P₂S₅ · Li₂S 의 양에서 온다' 는 덧 (2026-12-30) 이 붙는다 — 그 칸 안에 · 비는 셈을 다시 낸 출력과 같다. 덧이 없으면 그 줄만 빠진다."""
    add = next(v for k, v in REC.items() if k.startswith("⏩_덧_2026_12_30"))
    line, text = add["화면_한_줄"], _flat(sec)
    assert line in text and text.index("거의 모든 금속이 P 를 대신할 때가") < text.index(line) < text.index("작동 전압에서도 같은가")
    out = (ROOT / "kb/reviews/claude_HE_repro_2026_12_30/own.out").read_text(encoding="utf-8")
    ratio = [[float(x) for x in m] for m in re.findall(r"divided by the site share: ([\d.]+) / ([\d.]+) / ([\d.]+)", out)]
    kept = next(v for k, v in add.items() if k.startswith("금속_없이_맞바꾼_것"))
    assert ratio == [kept["양극 쪽"], kept["Li 금속 쪽"]] and all(f"{r[1]:.2f} 배" in line for r in ratio)
    _fake(tmp_path, monkeypatch, rec={k: v for k, v in REC.items() if not k.startswith("⏩_덧_2026_12_30")})
    s = _flat(_section(client.get("/cascade").get_data(as_text=True)))
    assert line not in s and "36/36" in s


def test_the_paper_wording_the_user_chose_is_on_the_page(sec, client, tmp_path, monkeypatch):
    """사용자가 정한 말의 범위 (2026-12-31): 제목은 자리를 결과로 말하지 않고, 둘째 답의 칸 안에 '결과로 쓰지 않는다' 가 붙고, 말하지 않는 것이 늘어난다. 값과 센 수는 그대로다. 그 기록이 없으면 옛 글이 나온다."""
    said, text = next(v for k, v in REC.items() if k.startswith("⏩_결정_2026_12_31")), _flat(sec)
    note, more = said["화면_둘째_답"], said["더_말하지_않는_것"]
    assert said["화면_제목"] in text and REC["제목"] not in text
    assert text.index("거의 모든 금속이 P 를 대신할 때가") < text.index(note) < text.index("작동 전압에서도 같은가") and text.count(note) == 1
    assert len(more) == 3 and all(x in text for x in more) and "36/36" in text and "29/29" in text
    _fake(tmp_path, monkeypatch, rec={k: v for k, v in REC.items() if not k.startswith("⏩_결정_2026_12_31")})
    s = _flat(_section(client.get("/cascade").get_data(as_text=True)))
    assert note not in s and REC["제목"] in s and not any(x in s for x in more) and "36/36" in s


def test_table_and_figure_carry_the_reading(sec):
    """표의 숫자와 그림의 점 자리가 원자료와 같다 (그림은 화면 폭에 맞춘 좌표를 되돌려 견준다)."""
    rows = {m[0]: re.findall(r"<td>(.*?)</td>", m[1]) for m in re.findall(r'<tr data-nq="([^"]+)">(.*?)</tr>', sec, re.S)}
    assert len(rows) == len(READ["pairs"]) == 36
    num = lambda s: float(s.replace("−", "-"))
    for r in READ["pairs"]:
        c = rows[r["species"].translate(SUB)]
        assert c[0].endswith("*") is bool(r["seen"]) and c[1] == r["site"]
        assert [num(x) for x in c[2:6]] == pytest.approx([r["half"]["oxygen"], r["half"]["metal"], r["li"]["oxygen"], r["li"]["metal"]], abs=0.051)
    svgs = re.findall(r"<svg.*?</svg>", sec, re.S)
    assert len(svgs) == 2
    for svg, key in zip(svgs, ("half", "li")):
        t = [(float(x), num(v)) for x, v in re.findall(r'<text class="t" x="([\d.]+)" y="[\d.]+" text-anchor="middle">([+−]?\d+)</text>', svg)]
        k = (t[-1][1] - t[0][1]) / (t[-1][0] - t[0][0])
        dots = dict(zip(re.findall(r"<title>(\S+): oxygen", svg), re.findall(r'<circle class="o" cx="([\d.]+)"', svg)))
        sq = dict(zip(re.findall(r"<title>(\S+): oxygen", svg), re.findall(r'<rect class="m" x="([\d.]+)"', svg)))
        assert len(dots) == len(sq) == 36
        for r in READ["pairs"]:
            n = r["species"].translate(SUB)
            assert t[0][1] + (float(dots[n]) - t[0][0]) * k == pytest.approx(r[key]["oxygen"], abs=0.5), (key, n)
            assert t[0][1] + (float(sq[n]) + 4 - t[0][0]) * k == pytest.approx(r[key]["metal"], abs=0.5), (key, n)


def test_numbers_beside_the_answers_come_from_the_reading(sec):
    """답 곁의 숫자를 원자료에서 다시 내어 견준다 (산소 하나당 · 전압 · 산소만 넣었을 때와의 비 · 산소가 남는 금속 · 자료 없는 산화물)."""
    text, judged = _flat(sec), [r for r in READ["pairs"] if not r["seen"]]
    rng = lambda v, nd: f"{min(v):.{nd}f}–{max(v):.{nd}f}"
    for key, name in (("half", "양극 쪽"), ("li", "Li 금속 쪽")):
        assert f"{name} {rng([r[key]['oxygen'] / r['k'] for r in judged], 1)}" in text, name
        assert f"{name} {rng([r[key]['oxygen'] / r[key]['oxygen_alone'] for r in judged], 2)}" in text, name
        assert f"{READ['V2_site']['explained'][key]['site'] * 100:.0f} % ({name})" in text, name
    assert f"황 하나를 바꿀 때마다 {rng([v[0] / r['k'] for r in judged for v in r['volt'].values() if v], 1)} meV 이고, 이 값만 Li 를 뺀 원자 하나마다로 센 것이다" in text      # 열린계의 분모 (HE 대조표 11 번)
    stay = [r["species"].translate(SUB) for r in READ["pairs"] if "Li3PO4" not in r["oxygen_in"]]
    assert f"36 가지 가운데 {36 - len(stay)} 가지가 Li₃PO₄ 로 가고, {' · '.join(sorted(stay))} 에서는" in text
    none = [r["species"].translate(SUB) for r in judged if r["half"]["oxygen_r2scan"] is None or r["li"]["oxygen_r2scan"] is None]
    assert none and f"{' · '.join(sorted(none))} 는 자료가 없어 못 봤다" in text


def test_no_absolute_reaction_energy_on_the_page(sec):
    """⛔ 반응 에너지의 절대값은 싣지 않는다 — 호스트의 값 (음수 · eV/atom) 이 글에 없다."""
    host = [v for k, v in _walk(READ) if k.endswith("host") and isinstance(v, (int, float))]
    text = _flat(sec)
    assert "eV/atom" not in text.replace("meV/atom", "")
    for v in host:
        assert f"{abs(v):.3f}" not in text and f"{abs(v) * 1000:.1f}" not in text, v


def _walk(o, k=""):
    if isinstance(o, dict):
        for a, b in o.items():
            yield from _walk(b, f"{k}/{a}")
    elif isinstance(o, list):
        for b in o:
            yield from _walk(b, k)
    else:
        yield k, o


def test_what_we_do_not_say_is_shown(sec):
    """말하지 않는 것 · 한계가 기록 그대로 실린다."""
    text = _flat(sec)
    for k in ("5_⛔_말하지_않는_것", "7_한계"):
        assert REC[k] and all(re.sub(r"\s+", " ", s) in text for s in REC[k]), k


ADD = next(v for k, v in REC.items() if k.startswith("⏩_덧_2026_12_29"))


def test_onset_sentences_are_counted_from_the_table(sec):
    """덧 (12-29): 산화가 시작되는 전압 — 센 수를 표에서 다시 내어 기록과 견주고, 화면의 문장에 그 수가 있다. 판정이 아니라고 적혀 있다."""
    sys.path.insert(0, str(ROOT / "tools" / "cascade"))
    import neutral_report as T
    rows = list(csv.DictReader((ROOT / ADD["표"]).open(encoding="utf-8")))
    a, b = T.onset_summary(rows), T.onset_summary(rows, "oxidation_onset_without_LiS4_V_vs_Li")
    assert a == ADD["센_것"]["LiS4_를_넣은_자료"] and b == ADD["센_것"]["LiS4_를_뺀_자료"]
    box, o, m = _flat(sec[sec.index('id="nq-onset"'):]), a["oxygen_share"], a["metal_share"]
    assert f"산화물 {o['n']} 가지에서" in box and f"{o['same']} 가지가 같다 (2 mV 안 · 무도핑 {a['host_V']:.3f} V)" in box
    for k, v in o["changed_V"].items():
        assert f"{k.translate(SUB)} {v:+.3f} V".replace("-", "−") in box, k
    assert f"{m['lower']} 가지가 낮아지고 {m['higher']} 가지가 높아지고 {m['same']} 가지가 그대로다" in box
    assert f"(무도핑 {b['host_V']:.3f} V)" in box and f"{b['oxygen_share']['same']} 가지가 같다" in box.split("LiS₄ 를 뺀 자료")[1]
    assert "결과를 본 뒤에 더한 셈이다. 판정이 아니고" in box
    assert len(ADD["문헌"]) == sec.count('<li><a href="/paper/') and all(x["무엇"] in box for x in ADD["문헌"]), "잰 논문이 빠졌다"
    assert any("어긋난다" in x["무엇"] for x in ADD["문헌"]) and "어긋난다" in box, "어긋나는 논문을 숨기지 않는다"
    out = next(v for k, v in ADD.items() if k.startswith("서랍에_없는"))
    assert out and all(f'<a href="https://doi.org/{x["DOI"]}">' in sec and x["논문"] in box for x in out) and f"우리 서랍에 없는 논문 {len(out)} 편은 초록에서 반대쪽으로 말한다" in box


def test_onset_box_goes_away_when_the_table_was_changed(client, tmp_path, monkeypatch):
    """음성: 표의 숫자 하나가 바뀌면 (지문이 다르면) 이 칸만 사라지고, 다섯 답은 그대로 있다. 표가 없어도 같다."""
    _fake(tmp_path, monkeypatch)
    t = tmp_path / ADD["표"]
    t.parent.mkdir(parents=True, exist_ok=True)
    raw = (ROOT / ADD["표"]).read_text(encoding="utf-8")
    for body, shown in ((raw, True), (raw.replace("2.1401", "2.1402", 1), False), (None, False)):
        t.unlink(missing_ok=True) if body is None else t.write_text(body, encoding="utf-8")
        s = _section(client.get("/cascade").get_data(as_text=True))
        assert ('id="nq-onset"' in s) is shown and 'id="nq-table"' in s and ">29/29<" in s, (shown, body is None)


CHK = next(v for k, v in REC.items() if k.startswith("⏩_덧_2027_01_01"))
CHF = json.loads((ROOT / CHK["파일"]).read_text(encoding="utf-8"))


def test_undoped_comparison_shows_both_sites_side_by_side(sec):
    """덧 (2027-01-01): 안 넣은 것과 견준 수 — 자리 둘이 늘 같은 줄에 나란히 있고 (결정 amend1), 수는 확인 파일과 같다. 첫 줄은 12-28 의 원자료에서도 다시 센다."""
    box = sec[sec.index('id="nq-checks"'):sec.index('<div class="nq-figs">')]
    rows = {_flat(m[0]).strip(): [_flat(c).strip() for c in re.findall(r'<td class="c">(.*?)</td>', m[1])] for m in re.findall(r'<tr><th scope="row">(.*?)</th>(.*?)</tr>', box, re.S)}
    head = [_flat(x) for x in re.findall(r"<th>(.*?)</th>", box)]
    assert head == ["조건", "양극 쪽 · Li 자리", "양극 쪽 · P 자리", "Li 금속 쪽 · Li 자리", "Li 금속 쪽 · P 자리"] and len(rows) == 8 and all(len(v) == 4 for v in rows.values())
    val = json.loads((ROOT / REC["원자료"]["폴더"] / "values.json").read_text(encoding="utf-8"))
    val = val.get("values", val)
    ros = json.loads((ROOT / "db/properties/cascade_neutral_roster_2026_12_28.json").read_text(encoding="utf-8"))["rows"]
    form = {r["name"]: r["formula"] for r in ros}
    host = next(r["formula"] for r in ros if r["kind"] == "host")
    ox = [(r["species"], r["site"]) for r in READ["pairs"]]
    count = lambda lane, s: sum(val[form[n if own == s else f"{n}/{s}-site/oxide"]][lane][0] > val[host][lane][0] for n, own in ox)
    assert rows["재계산 그대로 (섞인 원자마다)"] == [f"{count(lane, s)} / 36" for lane in ("half", "li") for s in ("Li", "P")] == ["30 / 36", "36 / 36", "5 / 36", "36 / 36"]
    S = CHF["요약"]
    for name, src in (("산화물을 10분의 1만 넣는다", S["smaller_amounts"]["0.1"]["less_than_undoped"]), ("전해질 화학식마다 (전극이 넉넉할 때)", S["less_than_undoped"]["electrolyte_formula_unit_electrode_in_excess"]),
                      ("전해질 원자마다 (같은 섞임 비율에서)", S["less_than_undoped"]["electrolyte_atom_at_the_same_ratio"])):
        assert rows[name] == [f"{src[k][s]} / 36" for k in ("cathode", "li_metal") for s in ("Li", "P")], name
    assert rows["다른 범함수 (r²SCAN · 자료가 다 있는 것만)"] == ["{} / {}".format(*S["less_than_undoped_r2scan"][k][s]) for k in ("cathode", "li_metal") for s in ("Li", "P")]
    text = _flat(box)
    assert all(o.translate(SUB) in text for o in S["sign_resolved_less_than_undoped"]["not_resolved"]["li_metal"]["Li"]) and "결과를 본 뒤에 더한 확인이다. 판정이 아니고" in text


def test_the_wider_checks_are_told_with_their_counts(sec):
    """반박 HJ 뒤에 넓힌 확인 — 두 배 오차 · 두 자리의 전압 여덟 · '조성이지 자리가 아니다' 가 화면에 있고, 수는 산화물마다의 값에서 다시 센 것과 같다. 앞판 파일도 기록에 남아 있다."""
    box, O = _flat(sec[sec.index('id="nq-checks"'):sec.index('<div class="nq-figs">')]), CHF["oxides"]
    two = [w["oxide"] for w in O if w["li_metal"]["Li"]["sign_kept_at_twice_the_error"]["less_than_undoped"] < 0.95]
    low = min(w[k][s]["sign_kept_at_twice_the_error"]["oxygen_share"] for w in O for k in ("cathode", "li_metal") for s in ("Li", "P"))
    assert f"오차를 두 배로 잡아 {CHF['draws_at_twice_the_error']:,} 번 흔들어도 산소의 몫은 네 칸 모두 부호가 한 번도 안 바뀐다" in box and low == 1 and f"가르지 못하는 것은 {len(two)} 가지가 된다" in box
    v = {s: [x for w in O for x in w["cathode"][s]["oxygen_share_at_potential_meV"].values()] for s in ("Li", "P")}
    assert "Li 자리 {} / {}, P 자리 {} / {} 칸이 양수다".format(*(n for s in ("Li", "P") for n in (sum(x > 0 for x in v[s]), len(v[s])))) in box and len(v["Li"]) == len(v["P"]) == 288
    assert "시료의 Li 와 P 의 양을 밝혀야 한다" in box and f"{CHF['draws']:,} 번 흔들면" in box and CHF["draws"] == 5000
    old = json.loads((ROOT / CHK["앞판"]["파일"]).read_text(encoding="utf-8"))["요약"]      # 흔든 것 말고는 앞판과 같다
    assert all(old[k] == CHF["요약"][k] for k in ("oxygen_share_positive", "less_than_undoped", "smaller_amounts", "less_than_undoped_r2scan"))


def test_checks_name_the_place_where_the_oxygen_sign_turns(sec):
    """⛔ 산소의 부호가 뒤집힌 곳을 숨기지 않는다 — 확인 파일에서 음수인 것을 모두 찾아 화면의 문장과 견준다."""
    odd = {(m, k, s, w["oxide"]) for w in CHF["oxides"] for k in ("cathode", "li_metal") for s in ("Li", "P") for m, v in w[k][s]["oxygen_share_meV"].items() if v <= 0}
    small = [1 for w in CHF["oxides"] for k in ("cathode", "li_metal") for s in ("Li", "P") for v in w[k][s]["smaller_amounts"].values() if v["oxygen_share_meV"] <= 0]
    assert {x[:3] for x in odd} == {("electrolyte_atom_at_the_same_ratio", "cathode", "P")} and not small
    text = _flat(sec[sec.index('id="nq-checks"'):])
    assert f"양극 쪽 P 자리에서 {' · '.join(o.translate(SUB) for *_, o in sorted(odd, key=lambda t: [w['oxide'] for w in CHF['oxides']].index(t[3])))} 의 산소의 몫이 음수가 된다" in text


def test_the_published_oxygen_only_value_is_beside_ours(sec):
    """산소만 넣은 다른 연구 (Yang 2026) 의 값을 읽은 표의 넷에서 다시 셈해 화면의 줄과 견준다. 맞는 것만 싣지 않는다 — 어긋나는 것 (속도) 도 같은 줄에 있다."""
    x = next(v for k, v in REC.items() if k.startswith("⏩_문헌_2027_01_01"))
    a, b = (list(x["읽은_값 (eV · 섞인 원자마다)"][k].values()) for k in ("Li6PS5Cl", "Li6PS4ClO"))
    per = lambda v: v[1] * 21 - v[0] * 13      # noqa: E731
    theirs, ours, text = per(b) - per(a), CHF["요약"]["oxygen_from_P_to_Li_eV_per_O"], _flat(sec[sec.index('id="nq-checks"'):sec.index('<div class="nq-figs">')])
    assert f"{theirs:.2f} eV 가 든다. 우리 값은 {ours:.2f} eV 다" in text and "빠르기가 뚜렷이 바뀌지 않았다" in text and x["화면_한_줄"] in text
    assert list(x["견줌"]["산소_하나를_인에서_Li_로_옮기는_값_eV"].values()) == [round(theirs, 2), round(ours, 2)] and round((per(b) - per(a)) / 21 * 1000) == x["견줌"]["산소의_몫_meV (섞인 원자마다)"]["그_논문 · 평형 상끼리"]


def test_each_row_reads_its_own_place(client, tmp_path, monkeypatch):
    """줄마다 제 자리를 읽는다 — 지금은 넣는 양 셋의 수도, 두 자리의 전압 수도 우연히 같아서, 서로 다른 수를 넣은 가짜 파일 (지문도 맞춰) 로 본다."""
    import hashlib
    fake = json.loads(json.dumps(CHF, ensure_ascii=False))
    for i, k in enumerate(("0.5", "0.25", "0.1")):
        fake["요약"]["smaller_amounts"][k]["less_than_undoped"] = {"cathode": {"Li": 10 + i, "P": 13 + i}, "li_metal": {"Li": 16 + i, "P": 19 + i}}
    fake["요약"]["oxygen_share_positive_at_potential"] = {"Li": [201, 287], "P": [202, 286]}
    fake["요약"]["not_resolved_at_twice_the_error"] = {"cathode": {"Li": ["a"], "P": ["a"] * 2}, "li_metal": {"Li": ["a"] * 3, "P": ["a"] * 4}}
    fake["요약"]["smallest_share_at_twice_the_error_that_keeps_the_oxygen_sign"] = 0.973
    body = json.dumps(fake, ensure_ascii=False)
    rec = json.loads(json.dumps(REC, ensure_ascii=False))
    next(v for k, v in rec.items() if k.startswith("⏩_덧_2027_01_01"))["파일_sha256"] = hashlib.sha256(body.encode("utf-8")).hexdigest()
    _fake(tmp_path, monkeypatch, rec=rec)
    (tmp_path / CHK["파일"]).parent.mkdir(parents=True, exist_ok=True)
    (tmp_path / CHK["파일"]).write_text(body, encoding="utf-8")
    s = _section(client.get("/cascade").get_data(as_text=True))
    for i, w in enumerate(("절반", "4분의 1", "10분의 1")):
        row = re.search(rf'<th scope="row">산화물을 {w}만 넣는다</th>(.*?)</tr>', s, re.S)[1]
        assert [_flat(c).strip() for c in re.findall(r"<td[^>]*>(.*?)</td>", row)] == [f"{n + i} / 36" for n in (10, 13, 16, 19)], w
    text = _flat(s)
    assert "Li 자리 201 / 287, P 자리 202 / 286 칸이 양수다" in text and "97.3 % 넘게 부호가 남는다. Li 금속 쪽 Li 자리에서 가르지 못하는 것은 3 가지가 된다" in text


def test_checks_box_goes_away_when_the_file_was_changed(client, tmp_path, monkeypatch):
    """음성: 확인 파일의 숫자 하나가 바뀌거나 파일이 없으면 이 칸만 사라지고, 다섯 답은 그대로 있다."""
    _fake(tmp_path, monkeypatch)
    t = tmp_path / CHK["파일"]
    t.parent.mkdir(parents=True, exist_ok=True)
    raw = (ROOT / CHK["파일"]).read_text(encoding="utf-8")
    for body, shown in ((raw, True), (raw.replace('"Li": 5', '"Li": 6', 1), False), (None, False)):
        assert body is None or shown or body != raw
        t.unlink(missing_ok=True) if body is None else t.write_text(body, encoding="utf-8")
        s = _section(client.get("/cascade").get_data(as_text=True))
        assert ('id="nq-checks"' in s) is shown and 'id="nq-table"' in s and ">29/29<" in s, (shown, body is None)


def test_ranking_note_says_why_it_moved(sec):
    """순위가 바뀐 까닭 둘 (빠진 축 · 고친 조성) 을 나눠 적는다."""
    text = _flat(sec)
    assert "SiO₂ 가 나가고 MgO 가 들어온다" in text and "추천이 아니다" in text and "축 다섯을 그대로 두고 조성만 고치면" in text


def test_changed_raw_gives_no_numbers(client, tmp_path, monkeypatch):
    """⛔음성: 원자료 판독이 한 글자라도 다르면 숫자 0 개."""
    raw = (ROOT / REC["원자료"]["폴더"] / "reading.json").read_bytes()
    _fake(tmp_path, monkeypatch, reading=raw + b"\n")
    _no_numbers(client, "지문이 결과 기록과 다르다")


def test_changed_verdict_gives_no_numbers(client, tmp_path, monkeypatch):
    """⛔음성: 기록의 문장이나 센 수가 판독과 다르면 숫자 0 개."""
    for field, bad in (("수", "30/29"), ("문장", "산소는 언제나 좋다")):
        rec = json.loads(json.dumps(REC, ensure_ascii=False))
        rec["1_판정"]["V1_산소"][field] = bad
        d = tmp_path / field
        _fake(d, monkeypatch, rec=rec)
        _no_numbers(client, "판정이 원자료 판독과 다르다")


def test_unapproved_card_gives_no_numbers(client, monkeypatch):
    """⛔음성: 카드의 결정이 active 가 아니면 숫자 0 개."""
    import canonical as C
    d = {**C.decisions()}
    d[D.CASCADE_NEUTRAL_DECISION] = {**d[D.CASCADE_NEUTRAL_DECISION], "status": "proposed", "decision_state": "proposed"}
    monkeypatch.setattr(C, "decisions", lambda *a, **k: d)
    _no_numbers(client, "active 가 아니다")


def test_missing_record_or_raw_gives_no_numbers(client, tmp_path, monkeypatch):
    """⛔음성: 결과 기록이나 원자료가 없으면 숫자 0 개."""
    _fake(tmp_path / "a", monkeypatch)
    shutil.rmtree(tmp_path / "a" / REC["원자료"]["폴더"])
    _no_numbers(client, "못 읽었다")
    monkeypatch.setattr(D, "CASCADE_NEUTRAL_RESULT", tmp_path / "none.json")
    _no_numbers(client, "못 읽었다")


def test_bundle2_note_points_here(client, monkeypatch):
    """묶음 2 의 전하 안내가 재계산으로 잇는다. 재계산을 못 싣는 때에는 있다고 하지 않는다."""
    p = client.get("/cascade").get_data(as_text=True)
    assert 'href="#neutral"' in p[p.find('id="b2-charge"'):][:4000]
    monkeypatch.setattr(D, "cascade_neutral", lambda: {"ok": False, "why": "시험"})
    p = client.get("/cascade").get_data(as_text=True)
    assert 'href="#neutral"' not in p
