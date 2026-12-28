"""C3 실행 스크립트의 시험 — 답을 아는 가짜 결과를 넣어 표 · 중단 규칙 · 판정이 맞게 나오는가 (모형을 풀지 않는다). 진단 전용."""
import csv
import json
import shutil
import sys
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import c3_ledger as L  # noqa: E402
import c3_protocol as R  # noqa: E402
import c3b_run as BR  # noqa: E402
import c3c_judge_run as CJ  # noqa: E402
import c3c_run as CR  # noqa: E402
import c3d_run as DR  # noqa: E402

FAKE = {}                                                         # 가짜 해법이 일부러 어기는 것 (fork 로 넘어간다)


def read(p):
    return list(csv.DictReader(open(p, encoding="utf-8")))


def go(mod, monkeypatch, *args):
    monkeypatch.setattr(sys, "argv", ["x", *map(str, args)])
    return mod.main()


# ------------------------------------------------------------------------------------------------ C3b
def m_of(kind, v, k):
    """느린 무리가 제 몫의 얼마를 잃는가 (가짜) — 사이클마다 조금씩 늘어난다"""
    return (v / (v + 3) if kind == "rw" else 0.0 if v == 1 else 1 / (1 + 800 * v)) * (0.8 + 0.1 * (k - 1)) if not (kind == "fw" and v == 0) else 1.0


def fake_b(run):
    if run["id"] in FAKE.get("fail", ()):
        return dict(run, error="Failed: 가짜")
    cyc = []
    for k in (1, 2, 3):
        full = 0.98 - 0.01 * k
        q = full if run["kind"] == "none" else full * (1 - run["w"] * m_of(run["kind"], run["value"], k))
        cyc.append(dict(Qc=q * 1.001 + (FAKE.get("dQ", 0.0) if run["kind"] == "none" and run["scale"] == 1 else 0.0), Qd=q, CE=1 / 1.001, cv_share=0.05, end_cur=-0.1, end_cur_chg=0.01, x_slow=0.5, x_body=0.99))
    t = np.arange(0, 60000.0, 600.0)
    v = np.linspace(3.6, 3.4, len(t)) + (FAKE.get("dV", 0.0) if run["kind"] == "none" and run["scale"] > 1 else 0.0)
    low = np.where(v < 3.5, 1.0, 0.0) * (0.1 if run["kind"] == "none" else 0.0)                    # 3.5 V 아래는 달라도 된다
    return dict(run, error=None, cycles=cyc, trace=[(t, v + low)] * 3, li=FAKE.get("li", 1e-10))


@pytest.fixture(autouse=True)
def clean():
    FAKE.clear()
    yield
    FAKE.clear()


def test_map_of_slow_particles_is_tabulated_against_the_same_operation(monkeypatch, tmp_path):
    monkeypatch.setattr(R, "b_solve", fake_b)
    assert go(BR, monkeypatch, tmp_path / "big", tmp_path) == 0
    c, m, x, s = read(tmp_path / "c3b_cycles.csv"), read(tmp_path / "c3b_map.csv"), read(tmp_path / "c3b_crossings.csv"), json.loads((tmp_path / "c3b_summary.json").read_text())
    assert len(c) == 186 * 3 and len(m) == 12 * 12 and len(x) == 12 * 2 * 3 * 3 and s["runs"] == 186 and s["stops"] == [] and s["failed"] == []
    for r in m:
        for k in (1, 2, 3):
            assert abs(float(r[f"M_over_w_{k}"]) - m_of(r["kind"], float(r["value"]), k)) < 1e-12
        assert abs(float(r["diff"]) - (m_of(r["kind"], float(r["value"]), 3) - float(r["predicted"]))) < 1e-12
    w2 = [r for r in m if r["M_over_w_3_w02"]]
    assert {(r["op"], r["kind"], float(r["value"])) for r in w2} == {(o, k, v) for o in ("O2", "O8", "O12") for k, v in (("fw", 1e-2), ("fw", 1e-4), ("rw", 3.0), ("rw", 30.0))}
    assert all(abs(float(r["M_over_w_3_w02"]) - m_of(r["kind"], float(r["value"]), 3)) < 1e-12 for r in w2)
    q = {(r["op"], r["kind"], r["cycle"], r["level"]): (r["less_slow"], r["slower"]) for r in x}
    assert q["O5", "rw", "3", "0.05"] == ("", "0.3") and q["O5", "rw", "3", "0.5"] == ("3.0", "10.0") and q["O5", "rw", "3", "0.95"] == ("30.0", "100.0") and q["O5", "rw", "1", "0.95"] == ("100.0", "")
    assert q["O5", "fw", "3", "0.5"] == ("0.01", "0.001") and q["O5", "fw", "3", "0.95"] == ("0.0001", "1e-05") and q["O5", "fw", "3", "0.05"] == ("0.1", "0.01")
    assert [round(float(r["predicted"]) * 100) for r in m if r["op"] == "O12"] == [0, 0, 0, 30, 69, 91, 0, 4, 17, 29, 41, 60]
    assert len((tmp_path / "big" / "c3b_runs.jsonl").read_text().splitlines()) == 186


@pytest.mark.parametrize("fake, stop", [({"dQ": 2e-6}, ["2a"]), ({"dQ": 5e-7}, []), ({"dV": 2e-6}, ["2b"]), ({"dV": 5e-7}, []), ({"li": 2e-6}, ["3"]),
                                        ({"fail": [f"O1|w0.1|rw{v:g}|x1" for v in R.RW] + [f"O3|w0.1|rw{v:g}|x1" for v in R.RW[:3]]}, []), ({"fail": [f"O1|w0.1|rw{v:g}|x1" for v in R.RW] + [f"O3|w0.1|rw{v:g}|x1" for v in R.RW[:4]]}, ["4"]),
                                        ({"fail": ["O8|w0|none|x1", "O8|w0.0|none|x1"]}, ["2"])])
def test_map_stop_rules(monkeypatch, tmp_path, fake, stop):
    monkeypatch.setattr(R, "b_solve", fake_b)
    FAKE.update(fake)
    assert go(BR, monkeypatch, tmp_path / "big", tmp_path) == (3 if stop else 0)
    s = json.loads((tmp_path / "c3b_summary.json").read_text())
    assert s["stops"] == stop
    if "fail" in fake:
        assert set(s["failed"]) == set(fake["fail"]) & {r["id"] for r in R.b_runs()} and s["failed"]


# ------------------------------------------------------------------------------------------------ C3c — 푸는 쪽
def result(t, Dx=None):
    xc = L.XC[t["soc"]] + 0.004
    ret = R.returned(t, xc)
    slow = t["slow"] is not None
    D = L.step_mV(t["qb"], xc, ret) if ret and not slow else Dx if Dx is not None else 0.0
    q = 0.89
    return dict(id=t["id"], error=None, xc=xc, xhold=L.XT + 0.1 if slow else None, D2=D, D10=D, Grem=L.g_rem(t["app"], ret), G=L.g_full(ret), Grem357=0.0, G357=0.0, Qb=q, Qa=q + L.g_full(ret), Qb357=0.7, Qa357=0.7, V1=3.8, V2=3.8, V10=3.8, g=0.4, g357=0.3, u357=0.3, li=FAKE.get("li", 1e-10),
                time_s=1.0, ret=ret, trace=(np.zeros(3), np.full(3, 3.8)))


def fake_family(family):
    out = {}
    for t in family:
        b = R.base_id(t)
        out.setdefault(b if b.endswith("안 누름") else b + "|안 누름", dict(id=b, error=None, xc=0.6, V1=3.8, V2=3.8, V10=3.8, g=0.4, g357=0.3, Qb=0.89, li=1e-10, trace=(np.zeros(3), np.full(3, 3.8))))
        r = result(t)
        if t["id"] in FAKE.get("fail", ()):
            r = {"id": t["id"], "error": "Failed: 가짜"}
        elif t["id"] == FAKE.get("who"):
            r = dict(r, **{k: r[k] + FAKE["off"] for k in FAKE["what"]}) if "what" in FAKE else dict(r, trace=(np.zeros(3), np.full(3, 3.8 + FAKE["off"])))
        out[t["id"]] = r
    return out


@pytest.mark.parametrize("fake, stop", [({}, []), ({"li": 2e-6}, ["3"]), ({"who": "N0|dis|0.2|t2", "off": 2e-9}, ["2c"]), ({"who": "N0|dis|0.2|t2", "off": 5e-10}, []), ({"who": "N1|dis|0.2|t2", "off": 2e-9}, []), ({"who": "N4|chg|0.5|t10|one|D0.1", "off": -2e-9}, ["2c"]),
                                        ({"who": "G1|chg|0.5|t10|r0.05|top|fr1.0", "what": ["G"], "off": 3e-3}, ["2d"]), ({"who": "G3|dis|0.2|t10|cancel", "what": ["Grem"], "off": -3e-3}, ["2d"]), ({"who": "G2|dis|0.2|t10|iso0.5", "what": ["G"], "off": 1e-3}, []),
                                        ({"who": "G1|chg|0.5|t10|r0.05|top|fr0.1", "what": ["G"], "off": 3e-3}, []), ({"who": "G5|chg|0.5|t10|R2.0|top", "what": ["G"], "off": -9e-3}, []),
                                        ({"fail": 22}, []), ({"fail": 23}, ["4"])])
def test_readout_rows_and_stop_rules(monkeypatch, tmp_path, fake, stop):
    monkeypatch.setattr(R, "solve_family", fake_family)
    FAKE.update(fake)
    if "fail" in fake:
        FAKE["fail"] = [t["id"] for t in R.truths() if t["group"] == "N2"][:fake["fail"]]
    assert go(CR, monkeypatch, tmp_path / "big", tmp_path) == (3 if stop else 0)
    s, rows, un = json.loads((tmp_path / "c3c_summary.json").read_text()), read(tmp_path / "c3c_truths.csv"), read(tmp_path / "c3c_unpressed.csv")
    assert s["stops"] == stop and s["truths"] == len(rows) == 444 and s["unpressed"] == len(un) - 18 == 126 and s["solved_twice"] == 18 and len(s["failed"]) == len(FAKE.get("fail", ())) and s["check_2c"]["rows"] == 18
    r = next(x for x in rows if x["id"] == "G1|dis|0.8|t10|r0.1|x0|fr1.0")
    assert abs(float(r["step_mV"]) - float(r["D10"])) < 1e-12 and float(r["G_formula"]) == 0.1 and abs(float(r["Grem_formula"])) < 1e-12          # 신품 그대로 돌아온 것은 방전에서 더 받을 자리가 없다
    r = next(x for x in rows if x["id"] == "G1|dis|0.8|t10|r0.1|top|fr1.0")
    assert abs(float(r["Grem_formula"]) - 0.1) < 1e-12
    assert len((tmp_path / "big" / "c3c_rows.jsonl").read_text().splitlines()) == 444 + 126 + 18


# ------------------------------------------------------------------------------------------------ C3c — 판정하는 쪽
N2D = {("chg", "0.8"): ((0, -1.69, -12.84, -11.87, 0.19), (-4.40, -11.39, -21.45, -34.94)), ("chg", "0.5"): ((-0.04, -2.19, -6.14, 0.86, 11.82), (-6.60, -15.84, -20.15, -11.51)), ("chg", "0.2"): ((-0.04, -0.97, -0.12, 8.83, 18.46), (-5.89, -7.08, -7.09, 0.23)),
       ("dis", "0.8"): ((0, 0.17, -2.14, -17.06, -35.71), (2.93, -0.40, -8.27, -27.56)), ("dis", "0.5"): ((0.01, 0.68, 3.06, -2.55, -12.69), (2.83, 7.25, 6.74, -6.11)), ("dis", "0.2"): ((0.07, 2.13, 7.77, 5.83, -1.33), (4.96, 10.08, 13.28, 4.87))}


@pytest.fixture(scope="module")
def judged(tmp_path_factory):
    """설계서 §4-8 의 예측을 그대로 넣은 가짜 줄 — 판정도 예측대로 나와야 한다"""
    d, lines = tmp_path_factory.mktemp("j"), []
    for t in R.truths():
        a = N2D[t["app"], t["soc"]]
        Dx = None if t["group"] != "N2" else a[0][(1.0, 3.0, 10.0, 30.0, 100.0).index(t["rw"])] if t["rw"] else a[1][(1e-2, 1e-3, 1e-4, 1e-6).index(t["fw"])]
        r = result(t, Dx=-5.0 * (1 if t["app"] == "chg" else -1) if t["group"] == "N3" else Dx)
        if t["slow"]:
            r["G"] = 0.05
        if t["fr"] == 0.1:
            r["D2"] = 0.3 * r["D10"]
        lines.append(json.dumps(dict({k: t[k] for k in CR.HEAD}, **{k: r.get(k) for k in CR.VAL}, ret=r["ret"])))
    lines.append(json.dumps({"id": "N0|chg|0.5|t10|안 누름", "group": "안 누름", "error": None}))
    (d / "rows.jsonl").write_text("\n".join(lines) + "\n")
    return d


def test_judging_script_gives_the_predicted_cells(monkeypatch, judged, tmp_path):
    assert go(CJ, monkeypatch, judged / "rows.jsonl", tmp_path) == 0
    c = [r for r in read(tmp_path / "c3c_cells.csv") if (r["t1"], r["t2"]) == ("10", "10")]
    p, s = read(tmp_path / "c3c_against_prediction.csv"), json.loads((tmp_path / "c3c_judge_summary.json").read_text())
    assert len(c) == 18 and len(p) == 18 and all(float(r["r_P"]) == float(r["r_P_pred"]) and float(r["f_P"]) == float(r["f_P_pred"]) and r["readable"] == r["readable_pred"] for r in p)
    assert len(s["main"]["readable"]) == 6 and s["main"]["status"] == {"판정": 18} and s["worst_drawn_minus_closed"] < 0.06
    full = read(tmp_path / "c3c_cells.csv")
    assert len(full) == 72 and [(r["t1"], r["t2"]) for r in full[:4]] == [("10", "10"), ("10", "2"), ("2", "10"), ("2", "2")]
    rate = read(tmp_path / "c3c_rates.csv")
    assert len(rate) == 3 * 2 * 444 and len(read(tmp_path / "c3c_offset.csv")) == 36
    o = {(r["app"], r["soc"], r["noise"], float(r["offset_mV"])): float(r["p_closed"]) for r in read(tmp_path / "c3c_offset.csv")}
    assert abs(o["chg", "0.2", "보통", 10.0] - 0.40) < 0.06 and o["dis", "0.8", "보통", 10.0] > 0.98 and o["chg", "0.8", "보통", 10.0] < 0.07 and abs(o["dis", "0.2", "보통", 5.0] - 0.08) < 0.04 and o["chg", "0.5", "보통", 5.0] > 0.85
    assert all(abs(float(r["p_drawn"]) - float(r["p_closed"])) < 0.055 for r in read(tmp_path / "c3c_offset.csv"))
    d = {(r["kind"], r["app"], r["soc"], r["noise"], r["t1"], r["t2"]): r for r in read(tmp_path / "c3c_detect.csv")}
    a, b = d["G1 f_r 0.1", "chg", "0.5", "보통", "10", "2"], d["G1 f_r 0.1", "chg", "0.5", "보통", "10", "10"]
    assert abs(float(a["reach_at_0_05"]) - 0.3) < 1e-9 and abs(float(b["reach_at_0_05"]) - 1) < 1e-9 and a["r_star_grid"] == "0.05" and b["r_star_grid"] == "0.01"
    for q, part, sg in ((a, 0.3, (0.3 ** 2 + 0.04 ** 2) ** 0.5), (b, 1.0, (0.3 ** 2 + 0.2 ** 2) ** 0.5)):                 # 문턱 (5σ + δ) + 어긋남 δ + 1.2816σ 에 닿는 몫
        assert abs(part * L.step_mV(0.9, L.XC["0.5"] + 0.004, [(float(q["r_star_solved"]), L.XT)]) - (6.2815515655 * sg + 1.0)) < 1e-6
    assert {k[0] for k in d} == {"G1 f_r 1", "G1 f_r 0.1", "G5 R0.5 top", "G5 R2.0 top", "G5 R0.5 x0", "G5 R2.0 x0", "G6 top", "G6 x0"}
    assert float(d["G6 top", "chg", "0.5", "보통", "10", "10"]["r_star_solved"]) == pytest.approx(float(d["G1 f_r 1", "chg", "0.5", "보통", "10", "10"]["r_star_solved"]), rel=1e-6)
    w = [r for r in read(tmp_path / "c3c_slow.csv") if r["id"] == "N2|chg|0.5|t10|rw30" and r["noise"] == "보통" and r["t2"] == "10"]
    assert len(w) == 1 and float(w[0]["D"]) == 0.86 and w[0]["toward_claim"] == "True" and w[0]["lagged"] == "True" and 0 < float(w[0]["w_flip"]) < 0.05
    v = [r for r in read(tmp_path / "c3c_cover.csv") if r["n"]]                                                          # 4 단의 표 — 칸마다의 가장 낮은 값과 '선다' 가 여기서 나온다
    assert v and {r["side"] for r in v} == {"반대쪽", "주장 쪽"}
    for r in c:
        low = min(float(q["cover"]) for q in v if (q["app"], q["soc"], q["noise"]) == (r["app"], r["soc"], r["noise"]))
        assert float(r["min_cover"]) == low and r["rung4"] == str(r["rung3"] == "True" and low >= 0.90)


def test_judging_script_marks_missing_truths_and_leaves_out_named_ones(monkeypatch, judged, tmp_path):
    monkeypatch.setattr(CJ, "COMBOS", ((10, 10),)), monkeypatch.setattr(R, "APPS", ("chg",)), monkeypatch.setattr(R, "SOCS", ("0.5",))         # 한 칸만 (빠르게)
    lines = [json.loads(x) for x in (judged / "rows.jsonl").read_text().splitlines()]
    for r in lines:
        if r["id"] == "N2|chg|0.5|t10|rw30":
            r["error"] = "Failed: 가짜"
    (tmp_path / "r.jsonl").write_text("\n".join(map(json.dumps, lines)) + "\n")
    assert go(CJ, monkeypatch, tmp_path / "r.jsonl", tmp_path) == 0
    c = [r for r in read(tmp_path / "c3c_cells.csv") if (r["app"], r["soc"]) == ("chg", "0.5") and (r["t1"], r["t2"]) == ("10", "10")]
    assert [r["status"] for r in c] == ["미판정"] * 3 and all(r["missing"] == "N2|chg|0.5|t10|rw30" and r["readable"] == "False" for r in c)
    (tmp_path / "ex.txt").write_text("N2|chg|0.5|t10|rw30\n")
    assert go(CJ, monkeypatch, tmp_path / "r.jsonl", tmp_path, tmp_path / "ex.txt") == 0
    c = [r for r in read(tmp_path / "c3c_cells.csv") if (r["app"], r["soc"], r["noise"]) == ("chg", "0.5", "보통") and (r["t1"], r["t2"]) == ("10", "10")]
    assert c[0]["status"] == "판정" and float(c[0]["r_P"]) == 10.0 and c[0]["readable"] == "False"


# ------------------------------------------------------------------------------------------------ C3d
def test_stored_table_matches_the_design_and_a_changed_one_does_not(monkeypatch, tmp_path):
    src = HERE.parent / "c1_20261124" / "run6_tables"
    assert go(DR, monkeypatch, src, tmp_path) == 0
    r = read(tmp_path / "c3d_stored.csv")
    assert len(r) == 6 and all(x["same_as_design"] == "True" and x["cells_none"] == x["cells_free"] == x["verdict_cells_none"] == "48" for x in r) and abs(float(r[2]["loss_at_z5_none"]) - 0.0256) < 5e-4
    assert [(int(x["n_told_none"]), int(x["n_told_free"])) for x in r] == [(48, 48), (48, 48), (48, 48), (37, 30), (6, 6), (4, 2)] and [(int(x["n_z5_none"]), int(x["n_z5_free"])) for x in r] == [(48, 48), (48, 34), (48, 48), (40, 28), (48, 36), (28, 16)]
    d = tmp_path / "x"
    d.mkdir()
    for f in ("c1a_zmap.csv", "c1a_verdicts.csv"):
        shutil.copy(src / f, d)
    t = (d / "c1a_verdicts.csv").read_text().splitlines()
    i = next(i for i, x in enumerate(t) if ",0.01,0.001,free," in x and ",2,0.707107," in x and "가른다" in x and "못 가른다" not in x)
    t[i] = t[i].replace("가른다", "경계")
    (d / "c1a_verdicts.csv").write_text("\n".join(t) + "\n")
    assert go(DR, monkeypatch, d, tmp_path) == 3
