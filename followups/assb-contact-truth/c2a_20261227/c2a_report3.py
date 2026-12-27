"""C2a 이어가기 기록의 표를 tables/ · run/ 에서 뽑아 마크다운 조각으로 만든다 (손으로 옮기지 않는다). 얼린 c2a_report.py 의 조각을 그대로 쓰고 이번 기록에만 있는 것을 더한다.
사용: python -B c2a_report3.py <조각 이름 …|all> 또는 --write README.md (<!-- 표:이름 --> … <!-- /표:이름 --> 사이를 바꿔 넣는다). 진단 전용 · 인용 금지."""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "c2a_20261224"
sys.path.insert(0, str(OLD))
import c2a_report as RP  # noqa: E402

RP.T, RP.R = HERE / "tables", HERE / "run"
rd, js, md, meta, dt_, sg_ = RP.rd, RP.js, RP.md, RP.meta, RP.dt_, RP.sg_
TS = ("s0", "s1", "s0.5", "s0.375")
PN = {"N0": "옴 저항을 앎 (N0)", "N1": "옴 저항 모름 (N1)", "N2": "전압 기준도 모름 (N2)"}
WA = (("Wa10", "반응 지배"), ("Wa0.1", "이온 전도 지배"))
f = float


def g3(x):
    """유효숫자 셋 — 읽기 쉬운 꼴 (아주 작은 값만 지수로)."""
    x = float(x)
    if x == 0 or not np.isfinite(x):
        return f"{x:g}"
    e = int(np.floor(np.log10(abs(x))))
    return f"{x:.1e}" if e < -4 else f"{round(x, 2 - e):,.{max(0, 2 - e)}f}"


def cells():
    return [r for t in TS for r in rd(f"cells_{t.replace('.', 'p')}.csv")]


def compact():
    """한눈 지도 — 48 칸 가운데 '분리' 칸 수. 앞 = 손실의 종류 (순수 `j₀` · 순수 면적 가운데 적은 쪽) · 뒤 = 반반 손실. 굵은 글씨 = 44 이상 (문장이 선 자리). 값이 같은 줄은 묶는다. 폰에서도 읽히게 네 열로 둔다."""
    M = {(r["truth"], f(r["dt"]), f(r["sigma"]), r["panel"]): int(r["분리"]) for r in rd("split_width_map.csv")}
    b, rows = (lambda n: f"**{n}**" if n >= 44 else str(n)), []
    v = lambda dt, sg: [f"{b(min(M[('s0', dt, sg, p)], M[('s1', dt, sg, p)]))} / {b(M[('s0.5', dt, sg, p)])}" for p in RP.PANELS]                          # noqa: E731
    for dt in RP.DTS:
        x = [([sg], v(dt, sg)) for sg in RP.SIGS]
        for sgs, c in [(list(RP.SIGS), x[0][1])] if x[0][1] == x[1][1] else x:
            sg = " · ".join(sg_(q) for q in sgs)
            if rows and rows[-1][1] == sg and rows[-1][2:] == c:
                rows[-1][0] += f" · {dt_(dt)}"
            else:
                rows.append([dt_(dt), sg, *c])
    return md(["읽는 간격 — 전압 잡음", *(PN[p] for p in RP.PANELS)], [[f"{r[0]} — {r[1]}", *r[2:]] for r in rows])


def where():
    """(Δt · σ_V · 판) 마다 '분리' 칸이 어디인가 — 작은 진폭 · 큰 진폭 (Wa 10) · 작은 · 큰 (Wa 0.1), 저마다 12 칸 가운데."""
    R, out = cells(), []
    for pn in RP.PANELS:
        rows = []
        for dt in RP.DTS:
            for sg in RP.SIGS:
                c = [dt_(dt), sg_(sg)]
                for t in ("s0", "s1", "s0.5"):
                    x = [r for r in R if r["truth"] == t and f(r["dt"]) == dt and f(r["sigma"]) == sg and r["panel"] == pn]
                    n = [[r["verdict"] == "분리" for r in x if f"|{w}|" in r["cell"] and f"|{a}" in r["cell"]] for w in ("Wa10", "Wa0.1") for a in ("lin", "taf")]
                    assert [len(q) for q in n] == [12] * 4
                    c.append(" · ".join(str(sum(q)) for q in n))
                if len(set(c[2:])) > 1 or c[2] not in ("12 · 12 · 12 · 12", "0 · 0 · 0 · 0"):               # 모두 갈렸거나 하나도 안 갈린 줄은 뺀다
                    rows.append([pn, *c])
        out += rows
    return md(["맞추는 것", "읽는 간격", "잡음", "순수 교환전류 손실", "순수 면적 손실", "반반 손실"], out)


def why_not():
    """'분리' 가 아닌 칸을 둘로 — 배제는 18 / 20 을 넘었으나 '곱도 안 보임' 으로 빠진 것 · 배제 자체가 모자란 것. Δt 1 s 는 모두 (0 · 0 · 48) 이라 뺀다 (아래 assert)."""
    R, rows = cells(), []
    for pn in ("N1", "N2"):
        for dt in RP.DTS:
            for sg in RP.SIGS:
                c = []
                for t in ("s0", "s1", "s0.5"):
                    x = [r for r in R if r["truth"] == t and f(r["dt"]) == dt and f(r["sigma"]) == sg and r["panel"] == pn]
                    y, z = sum(r["verdict"] == "분리" for r in x), sum(r["verdict"] != "분리" and int(r["n_ok"]) >= 18 for r in x)
                    assert len(x) == 48 and all(r["label_P"] == "True" for r in x if r["verdict"] != "분리" and int(r["n_ok"]) >= 18)
                    c.append((y, z, 48 - y - z))
                assert dt < 1 or all(q == (0, 0, 48) for q in c)
                if any(q[0] < 48 for q in c) and dt < 1:
                    rows.append([pn, dt_(dt), sg_(sg), *(" · ".join(str(v) for v in q) for q in c)])
    return md(["맞추는 것", "읽는 간격", "잡음", "순수 교환전류 손실", "순수 면적 손실", "반반 손실"], rows)


def mis_visible():
    """M2 · N1 만 — 모형이 틀렸을 때 χ² 로 드러나는가 · 안 드러나면 판정 규칙의 '곱도 안 보임' 표지에 걸리는가 · 둘 다 아니면 무엇으로 읽히는가 (칸 48). M1 은 모든 줄이 '안 드러남' 이라 글로만 적는다."""
    if not (RP.T / "mis_visible.csv").exists():
        return "(하지 않음)"
    rows, KEY = [], (("둘 다 배제", "섞임"), ("순수 면적만 남음", "면적만"), ("순수 j0 만 남음", "교환전류"), ("둘 다 남음", "못 가름"))
    for r in rd("mis_visible.csv"):
        if (r["arm"], r["panel"]) != ("M2", "N1"):
            continue
        lab = {n: int(r["표지: " + k]) for k, n in KEY}
        q = {n: int(r["안 보이고 " + k]) - lab[n] for k, n in KEY}                                       # 표지도 없는 칸
        assert q["교환전류"] == q["못 가름"] == 0 and int(r["보임"]) + sum(lab.values()) + sum(q.values()) == 48
        inside = " · ".join(f"{n} {v}" for n, v in lab.items() if v)
        rows.append([f"{dt_(r['dt'])} — {sg_(r['sigma'])}", r["보임"], f"{sum(lab.values())} ({inside})" if inside else "0", q["섞임"], q["면적만"], f"{f(r['ŝ 중앙']):.2f} ({f(r['ŝ 최소']):.2f} – {f(r['ŝ 최대']):.2f})"])
    return md(["읽는 간격 — 잡음", "χ² 로 드러남", "표지에 걸림", "**조용히 섞임**", "면적만 남음", "ŝ (참값 1)"], rows)


def signal_time():
    """두 순수 가설을 가르는 신호가 전류를 바꾼 뒤 언제 나오나 (info_time.csv · 그 읽는 간격의 표본 그대로) — 칸 24 개의 중앙 (최소 – 최대)."""
    X, rows = rd("info_time.csv"), []
    for pn in ("N0", "N1"):
        for wa, wn in WA:
            for dt in (1e-3, 1e-2, 0.1):
                x = [r for r in X if r["panel"] == pn and f(r["dt"]) == dt and f"|{wa}|" in r["cell"]]
                assert len(x) == 24

                def q(k, m):
                    v = [m * f(r[k]) for r in x]
                    return f"{g3(np.median(v))} ({g3(min(v))} – {g3(max(v))})"
                rows.append([PN[pn], wn, dt_(dt), q("t50_s", 1e3), q("t90_s", 1e3), q("0.1s_뒤_몫", 100)])
    return md(["맞추는 것", "셀", "읽는 간격", "신호의 절반이 나온 시각 [ms]", "90 % 가 나온 시각 [ms]", "0.1 s 뒤에 나오는 몫 [%]"], rows)


def threshold_scan():
    """문턱을 하나씩 옮겼을 때 일반 문장이 서는 자리의 수 (사후 · 판정 아님)."""
    return md(["바꾼 문턱 (하나씩)", "손실의 종류를 가르는 문장", "반반 손실을 가르는 문장"], [[r["바꾼 것"].replace("배제 실현", "배제한 자료"), r["순수"], r["반반"]] for r in js("threshold_scan.json")])


def sentences_full():
    """선 문장 — summary.json 의 글 그대로."""
    return "\n".join(f"{i + 1}. {s['text']} — '분리' 칸 {' · '.join(str(x) for x in s['n'])} / 48" for i, s in enumerate(js("summary.json")["sentences"])) or "(선 문장 없음)"


def where_sentences():
    """문장이 선 자리 (Δt · σ_V × 판) 와 '분리' 칸 수 — 칸 수까지 같은 줄은 묶는다."""
    S, rows = js("summary.json")["sentences"], []
    for dt in RP.DTS:
        for sg in RP.SIGS:
            c = []
            for pn in RP.PANELS:
                x = {s["kind"]: " · ".join(str(q) for q in s["n"]) for s in S if (s["dt"], s["sigma"], s["panel"]) == (dt, sg, pn)}
                c.append(" / ".join(f"{n} ({x[k]})" for k, n in (("pure", "종류"), ("mixed", "반반")) if k in x) or "—")
            if any(q != "—" for q in c):
                if rows and rows[-1][1:] == c:
                    rows[-1][0] += f"<br>{dt_(dt)} · {sg_(sg)}"
                else:
                    rows.append([f"{dt_(dt)} · {sg_(sg)}", *c])
    return md(["읽는 간격 · 잡음", *PN.values()], rows) if rows else "(선 문장 없음)"


def conditions():
    """문장에 더 붙은 조건을 판마다 묶는다. 펄스 이름은 말로 바꾼다 — 한 진폭의 여섯 (SOC 셋 × 방향 둘) 이 다 있을 때만 '여섯 모두' 라고 쓴다."""
    rows, S = [], js("summary.json")["sentences"]
    six = {a: {f"SOC{z}|{a}{d}" for z in ("0.8", "0.5", "0.2") for d in "+-"} for a in ("lin", "taf")}

    def word(c):
        head, body_ = c.split(" (", 1)
        got = {q.strip() for q in body_.rstrip(")").split(",")}
        out = [f"{w} 펄스 여섯 모두" for a, w in (("taf", "큰 진폭"), ("lin", "작은 진폭")) if six[a] <= got]
        rest = sorted(got - set().union(*(six[a] for a in six if six[a] <= got)))
        return f"**{head}** — " + " · ".join(out + [q.replace("|", " ") for q in rest])
    for pn in RP.PANELS:
        x = [s for s in S if s["panel"] == pn]
        if not x:
            continue
        common = [c for c in x[0]["conditions"] if all(c in s["conditions"] for s in x)]
        rows.append([PN[pn], f"모든 문장 ({len(x)})", "<br>".join(word(c) for c in common) or "—"])
        for s in x:
            more = [c for c in s["conditions"] if c not in common]
            if more:
                rows.append([PN[pn], f"{dt_(s['dt'])} · {sg_(s['sigma'])} · {'종류' if s['kind'] == 'pure' else '반반'}", "<br>".join(word(c) for c in more)])
    return md(["맞추는 것", "어느 문장", "더 붙는 조건"], rows) if rows else "(선 문장 없음)"


def s11_obs():
    """S11 을 관측마다: 배제가 뒤집힌 줄 (맞는 가설 · 판정에 쓰는 가설) · 치우침 · χ²_min 최대."""
    X, rows = rd("s11.csv"), []
    for dt in RP.DTS:
        for sg in RP.SIGS:
            c = []
            for v in ("a", "b"):
                x = [r for r in X if r["variant"] == v and f(r["dt"]) == dt and f(r["sigma"]) == sg]
                used = sum(r["flip_used"] == "True" for r in x)
                c += [f"{sum(r['flip'] == 'True' for r in x) - used} · {used}", g3(max(abs(f(r["bias"])) for r in x)), g3(max(f(r["chi2_min"]) for r in x))]
            rows.append([dt_(dt) + (" **(판정)**" if (dt, sg) == (1e-4, 1e-4) else ""), sg_(sg), *c])
    return md(["Δt", "σ_V", "(a) 배제가 뒤집힌 줄: 맞는 가설 · 판정에 쓰는 가설 (108 가운데)", "(a) \\|ŝ − s\\| 최대", "(a) χ²_min 최대", "(b) 뒤집힌 줄: 맞는 · 쓰는", "(b) \\|ŝ − s\\| 최대", "(b) χ²_min 최대"], rows)


def s11_reading():
    """정밀 격자 자료 (= 조금 다른 모형에서 온 자료) 를 맞췄을 때 순수 truth 가 어떻게 읽히나 — 셀 하나 · 잡음 0 · 펄스 12 × 판 3 × 순수 truth 2 = 72."""
    X, rows = rd("s11.csv"), []
    for dt in RP.DTS:
        for sg in RP.SIGS:
            c = []
            for v in ("a", "b"):
                x = [r for r in X if r["variant"] == v and f(r["dt"]) == dt and f(r["sigma"]) == sg and r["truth"] in ("s0", "s1")]
                own = [f(r["lam_K"] if r["truth"] == "s0" else r["lam_A"]) > 3.84 for r in x]
                opp = [f(r["lam_A"] if r["truth"] == "s0" else r["lam_K"]) > 3.84 for r in x]
                assert len(x) == 72
                c += [sum(b and not a for a, b in zip(own, opp)), sum(a and b for a, b in zip(own, opp)), sum(not b for b in opp)]
            rows.append([dt_(dt), sg_(sg), *c])
    return md(["Δt", "σ_V", "(a) 바르게 읽힘 (틀린 가설만 배제)", "(a) **둘 다 배제** (섞인 손실처럼 보임)", "(a) 못 가름 (틀린 가설이 남음)", "(b) 바르게", "(b) 둘 다 배제", "(b) 못 가름"], rows)


def rules():
    """규칙마다 한 줄 — 무엇을 보는 규칙인지부터."""
    q, a = js("s11.json"), js("rule2a.json")
    X = [r for r in rd("s11.csv") if r["variant"] == "a" and (f(r["dt"]), f(r["sigma"])) == (1e-4, 1e-4)]
    used = sum(r["flip_used"] == "True" for r in X)
    rows = [["S11 (a)′ — **조건을 고친 것** (§12-8)", "자료만 더 고운 격자로 풀어도 판정에 쓰는 배제가 그대로인가 (순수 손실이면 틀린 가설 하나 · 섞인 손실이면 순수 가설 둘)", f"펄스 12 × 판 3 × 손실 3 = {len(X)} (0.1 ms · 0.1 mV · 셀 하나)",
             f"\\|ŝ − s\\| 최대 {q['max_abs_bias']:.2g} (문턱 0.02) · 판정에 쓰는 배제가 뒤집힌 줄 {used} · 맞는 가설의 배제가 뒤집힌 줄 {sum(r['flip'] == 'True' for r in X) - used} (표지로 넘김)", "**통과** (새 증거 아님)" if q["pass"] else "**실패**"],
            ["②(a)", "잡음이 없으면 참값으로 돌아오는가", f"칸 48 × 손실 3 × Δt 5 × 판 3 = {a['n']:,}", f"\\|ŝ − s\\| 최대 {a['max_abs_ds_finest']:.1e} (문턱 1e-3) · \\|ŵ + 1\\| 최대 {a['max_abs_dw_finest']:.1e} (1e-4) · χ²_min 최대 {a['max_chi2_min']:.1e} (1e-6) · 어긋난 줄 {a['n_fail']}",
             "**통과**" if a["pass"] else "**실패**"]]
    s = js("summary.json")
    r5, b2, d = s["rule5_n0"], s["rule2b"], s["diagnostics"]
    rows.append(["⑤", "두 손실만 맞출 때 (N0) 저항 배율의 구간이 푼 범위의 끝에 닿지 않는가", f"(Δt · σ_V) 마다 반복 자료 {r5['of']:,}", f"가장 많은 조건에서 {r5['max_n']} (문턱 {int(0.05 * r5['of'])} = 5 %)", "**통과**" if r5["pass"] else "**실패 → 멈춤**"])
    m = rd("split_width_map.csv")
    lab = {pn: sum(int(r["곱도 안 보임"]) for r in m if r["panel"] == pn) for pn in ("N1", "N2")}
    rows.append(["⑤′", "옴 저항도 맞출 때 저항 배율이 안 정해지는 칸을 골라내는가", "(손실 · 칸 · Δt · σ_V) 1,920 씩", f"'곱도 안 보임' N1 {lab['N1']} · N2 {lab['N2']} — '분리' 로 세지 않음", "표지"])
    rows.append(["②(b)′", "두 순수 가설이 충분히 먼 칸에서 틀린 가설이 정말 배제되는가", f"잡음 없는 거리 z ≥ 5 인 (칸 · Δt · σ_V · 판) {b2['n_applies']} (전체 {b2['n']})", f"배제한 반복 자료의 최소 {b2['min_count']} / 20 (문턱 15) · 어긴 칸 {b2['n_fail']}", "**통과**" if b2["pass"] else "**실패 → 멈춤**"])
    rows.append(["수렴", "수치 최소화가 끝까지 갔는가", f"프로파일 {d['profiles']:,}", f"끝나지 못한 격자점 {d['n_bad_total']} · 비유한 값 {d['nonfinite']}", "진단"])
    cov = [f(r["coverage"]) for r in m if r["truth"] != "s0.375"]
    rows.append(["⑦", "95 % 구간이 참값을 95 % 쯤 품는가 (덮음률)", "(손실 셋 · Δt · σ_V · 판) 90 조건", f"{min(cov):.3f} – {max(cov):.3f} · 0.90 미만 {sum(c < 0.9 for c in cov)}", "표지"])
    return md(["규칙", "무엇을 보나", "대상", "결과", "판정"], rows)


def crb():
    R, rows = cells(), []
    for v in ("분리", "경계", "비분리"):
        for pn in RP.PANELS:
            x = np.array([f(r["crb_ratio"]) for r in R if r["verdict"] == v and r["panel"] == pn])
            x = x[np.isfinite(x)]
            if x.size:
                q = np.percentile(x, [0, 25, 50, 75, 100])
                rows.append([v, pn, x.size, *(g3(z) for z in q)])
    return md(["C2a 판정", "판", "조건 수", "최소", "25 %", "중앙", "75 %", "최대"], rows)


def two_way():
    X, rows = rd("two_way.csv"), []
    for dt in RP.DTS:
        x = [r for r in X if f(r["dt"]) == dt]
        w = [(f(r["profile_hi"]) - f(r["profile_lo"]), f(r["two_way_hi"]) - f(r["two_way_lo"])) for r in x]
        bad = [q for q, r in zip(w, x) if r["ok"] != "True"]
        if x:                                                                                         # 두 갈래는 Δt 셋 (0.1 ms · 1 ms · 0.1 s) 에서만 했다
            rows.append([dt_(dt), len(x), sum(r["ok"] == "True" for r in x), sum(b < 0.9 * a for a, b in bad), sum(b > a + 1e-3 for a, b in bad), sum(bool(r["error"]) for r in x)])
    return md(["읽는 간격", "본 것", "프로파일 폭과 맞음", "두 갈래가 더 좁음 (10 % 넘게)", "두 갈래가 더 넓음", "오류"], rows)


def recount():
    rows, T = [], RP.T
    if (T / "recount_count.json").exists():
        q, b2 = js("recount_count.json"), js("summary.json")["rule2b"]
        t = q["표"].values()
        rows.append(["표를 배열에서 처음부터 다시 셈", f"표 {len(t)} 개 · {sum(x['줄'] for x in t):,} 줄 · {q['대조한 칸']:,} 칸 (판정 {q['verdicts']:,} · 지도 {q['map_rows']} 줄 · 다중 시작 {q['multistart_n']:,} 번 · 두 갈래 폭 · S11 · 예측 대조의 바탕 …)", f"어긋남 {sum(x['어긋남'] for x in t)}"])
        rows.append(["요약 · 문장 · 중단 규칙을 다시 만듦", f"`summary.json` · `s11.json` 의 값 하나하나 · 문장 {q['문장']} 개의 글과 조건",
                     f"어긋남 {len(q['summary.json']) + len(q['s11.json'])} · 중단 {' · '.join(q['중단']) or '없음'} (⑤ 끝에 닿은 반복 자료 최대 {q['rule5_max']}, 문턱 {q['rule5_limit']} · ②(b)′ 최소 {b2['min_count']} / 20)"])
        rows.append(["배열끼리 앞뒤가 맞는가", " · ".join(q["배열끼리의 앞뒤"]), f"어긋남 {sum(q['배열끼리의 앞뒤'].values())}"])
    r = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(T.glob("recount_refit_*.json"))]
    if r:
        rows.append(["무작위 단위를 처음부터 따로 적합", f"{sum(x['n'] for x in r)} (난수 씨앗 {len(r)} 개)",
                     f"배제 판정이 다른 것 {sum(x['verdict_bits_differ'] for x in r)} · 참값을 품는지가 다른 것 {sum(x['cover_differ'] for x in r)} · 끝에 닿았는지가 다른 것 {sum(x['touch_differ'] for x in r)} (닿은 것 {sum(x['n_touch'] for x in r)}) · χ²_min 차 최대 {max(x['max_abs_d_chi2_min'] for x in r):.1e} · Λ 의 상대 차 최대 {max(x['max_rel_d_lam'] for x in r):.1e} · 구간 끝에서 3.84 와의 차 최대 {max(x['max_d_ends'] for x in r):.1e}"])
    if (T / "recount_s11.json").exists():
        q = js("recount_s11.json")
        rows.append(["S11 의 판정 줄을 고운 격자의 해에서 따로 적합", q["n"], f"통과 {q['n_pass']} · 통과 여부가 다른 것 {q['pass_differ']} · 배제가 다른 것 {q['bits_differ']} · 치우침의 차 최대 {q['max_abs_d_bias']:.1e} · Λ 의 상대 차 최대 {q['max_rel_d_lam']:.1e}"])
    if (T / "recount_z.json").exists():
        q = js("recount_z.json")
        rows.append(["순수 두 가설 사이의 잡음 없는 거리 z", q["n"], f"표와 같은 정의 (다섯 마디를 이차식으로 이음) 로 따로 낸 값 ÷ 표의 값 {q['z_same_def_over_table_min']:.6f} – {q['z_same_def_over_table_max']:.6f} (표는 유효 숫자 여섯 자리) · 더 촘촘한 보간 (아홉 마디 스플라인) 이면 {q['z_spline_over_table_min']:.2f} – {q['z_spline_over_table_max']:.2f} 배 — 그것으로 바꿔도 ②(b)′ 는 대상 {q['rule2b_applies_spline']} · 최소 {q['rule2b_min_count_spline']} / 20 으로 같다"])
    return md(["검산", "대상", "결과"], rows)


def multistart():
    return RP.multistart().replace("실현 수", "반복 자료 수")


RP.FRAG.update({"multistart": multistart, "compact": compact, "where": where, "why_not": why_not, "mis_visible": mis_visible, "signal_time": signal_time, "threshold_scan": threshold_scan, "sentences_full": sentences_full, "where_sentences": where_sentences, "conditions": conditions, "s11_obs": s11_obs, "s11_reading": s11_reading, "rules": rules, "crb": crb, "two_way": two_way, "recount": recount})

if __name__ == "__main__":
    if sys.argv[1] == "--write":
        print(RP.write(Path(sys.argv[2])))
    else:
        for k in (RP.FRAG if sys.argv[1] == "all" else sys.argv[1:]):
            print(f"## {k}\n{RP.FRAG[k]()}\n")
