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


def where():
    """(Δt · σ_V · 판) 마다 '분리' 칸이 어디인가 — Wa (10 · 0.1) × 펄스 진폭 (작음 · 큼), 저마다 12 칸 가운데."""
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
                rows.append(c)
        out.append(f"판 {pn}\n\n" + md(["Δt", "σ_V", "순수 `j₀`", "순수 면적", "반반"], rows))
    return "\n\n".join(out)


def s11_obs():
    """S11 을 관측마다: 뒤집힌 줄 (자기 가설 · 판정이 쓰는 가설) · 치우침 · χ²_min 최대."""
    X, rows = rd("s11.csv"), []
    for dt in RP.DTS:
        for sg in RP.SIGS:
            c = []
            for v in ("a", "b"):
                x = [r for r in X if r["variant"] == v and f(r["dt"]) == dt and f(r["sigma"]) == sg]
                used = sum(r["flip_used"] == "True" for r in x)
                c += [f"{sum(r['flip'] == 'True' for r in x) - used} · {used}", g3(max(abs(f(r["bias"])) for r in x)), g3(max(f(r["chi2_min"]) for r in x))]
            rows.append([dt_(dt) + (" **(판정)**" if (dt, sg) == (1e-4, 1e-4) else ""), sg_(sg), *c])
    return md(["Δt", "σ_V", "(a) 뒤집힌 줄: 자기 가설 · 판정이 쓰는 가설 (108 가운데)", "(a) \\|ŝ − s\\| 최대", "(a) χ²_min 최대", "(b) 뒤집힌 줄: 자기 · 쓰는", "(b) \\|ŝ − s\\| 최대", "(b) χ²_min 최대"], rows)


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
    """규칙마다 한 줄."""
    q, a = js("s11.json"), js("rule2a.json")
    X = [r for r in rd("s11.csv") if r["variant"] == "a" and (f(r["dt"]), f(r["sigma"])) == (1e-4, 1e-4)]
    used = sum(r["flip_used"] == "True" for r in X)
    rows = [["S11 (a)′ 격자 정직성 — **고친 조건** (§12-8)", f"펄스 12 × 판 3 × truth 3 = {len(X)} (Δt 0.1 ms · σ_V 0.1 mV · 셀 하나)",
             f"\\|ŝ − s\\| 최대 {q['max_abs_bias']:.2g} (문턱 0.02) · 판정이 쓰는 배제가 뒤집힌 줄 {used} · 참인 가설 (자기 가설) 의 배제가 뒤집힌 줄 {sum(r['flip'] == 'True' for r in X) - used} (표지로 넘김)", "**통과** (새 증거 아님)" if q["pass"] else "**실패**"],
            ["②(a) 잡음 0 · 마디 위 truth", f"칸 48 × truth 3 × Δt 5 × 판 3 = {a['n']:,}", f"\\|ŝ − s\\| 최대 {a['max_abs_ds_finest']:.1e} (1e-3) · \\|ŵ + 1\\| 최대 {a['max_abs_dw_finest']:.1e} (1e-4) · χ²_min 최대 {a['max_chi2_min']:.1e} (1e-6) · 어긋난 줄 {a['n_fail']}",
             "**통과**" if a["pass"] else "**실패**"]]
    s = js("summary.json")
    r5, b2, d = s["rule5_n0"], s["rule2b"], s["diagnostics"]
    rows.append(["⑤ N0 이 w 마디 끝에 닿음", f"(Δt · σ_V) 마다 실현 {r5['of']:,}", f"가장 많은 조건에서 {r5['max_n']} (문턱 {int(0.05 * r5['of'])} = 5 %)", "**통과**" if r5["pass"] else "**실패 → 멈춤**"])
    m = rd("split_width_map.csv")
    lab = {pn: sum(int(r["곱도 안 보임"]) for r in m if r["panel"] == pn) for pn in ("N1", "N2")}
    rows.append(["⑤′ '곱도 안 보임' 표지 (N1 · N2)", "(truth · 칸 · Δt · σ_V) 1,920 씩", f"N1 {lab['N1']} · N2 {lab['N2']} — '분리' 로 세지 않음", "표지"])
    rows.append(["②(b)′ 순수 truth 의 상대 가설 배제", f"잡음 없는 거리 z ≥ 5 인 (칸 · Δt · σ_V · 판) {b2['n_applies']} (전체 {b2['n']})", f"배제한 실현의 최소 {b2['min_count']} / 20 (문턱 15) · 어긴 칸 {b2['n_fail']}", "**통과**" if b2["pass"] else "**실패 → 멈춤**"])
    rows.append(["⑥ 안쪽 최소화의 수렴", f"프로파일 {d['profiles']:,}", f"수렴 못 한 것 {d['n_bad_total']} · 비유한 값 {d['nonfinite']}", "진단"])
    cov = [f(r["coverage"]) for r in m if r["truth"] != "s0.375"]
    rows.append(["⑦ 구간의 덮음률 (95 % 기대)", "(truth 셋 · Δt · σ_V · 판) 90 조건", f"{min(cov):.3f} – {max(cov):.3f} · 0.90 미만 {sum(c < 0.9 for c in cov)}", "표지"])
    return md(["규칙 (설계서 §5 · §6 · §12-5 · §12-6 · §12-8)", "대상", "결과", "판정"], rows)


def widths():
    """분할의 폭 (대리 = 자료의 격자) — 칸 48 의 실현 중앙값의 (가장 좁음 · 가운데 · 가장 넓음)."""
    R, rows = cells(), []
    for dt in RP.DTS:
        for sg in RP.SIGS:
            c = [dt_(dt), sg_(sg)]
            for pn in RP.PANELS:
                w = sorted(f(r["med_W"]) for r in R if r["truth"] in ("s0", "s1", "s0.5") and f(r["dt"]) == dt and f(r["sigma"]) == sg and r["panel"] == pn)
                c.append(f"{g3(w[0])} · {g3(np.median(w))} · {g3(w[-1])}")
            rows.append(c)
    return md(["Δt", "σ_V", *(f"{p} — 폭 W_s (최소 · 중앙 · 최대)" for p in RP.PANELS)], rows)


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
        rows.append([dt_(dt), len(x), sum(r["ok"] == "True" for r in x), sum(b < 0.9 * a for a, b in bad), sum(b > a + 1e-3 for a, b in bad), sum(bool(r["error"]) for r in x)] if x else [dt_(dt), 0, "—", "—", "—", "—"])
    return md(["Δt", "본 것", "프로파일 폭과 맞음", "두 갈래가 더 좁음 (10 % 넘게)", "두 갈래가 더 넓음", "오류"], rows)


def recount():
    rows = []
    T = RP.T
    if (T / "recount_count.json").exists():
        q = js("recount_count.json")
        rows.append(["판정 · 지도 · 문장 · 조건을 배열에서 따로 셈", f"판정 {q['verdicts']:,} · 지도 {q['map_rows']} 줄 · 문장 {q['sentences_mine']}",
                     f"어긋남 — 지도 {q['map_mismatch']} · 칸 표 {q['cell_mismatch']} · 문장 {'같음' if q['sentences_equal'] else '다름'} · 문장의 조건 {q['sentence_condition_mismatch']} · ②(b)′ {q['rule2b_count_mismatch']}"])
    r = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(T.glob("recount_refit_*.json"))]
    if r:
        rows.append(["무작위 단위를 처음부터 따로 적합", f"{sum(x['n'] for x in r)} (시드 {len(r)} 개)",
                     f"배제 판정이 다른 것 {sum(x['verdict_bits_differ'] for x in r)} · χ²_min 차 최대 {max(x['max_abs_d_chi2_min'] for x in r):.1e} · Λ 의 상대 차 최대 {max(x['max_rel_d_lam'] for x in r):.1e} · 구간 끝에서 3.84 와의 차 최대 {max(x['max_d_ends'] for x in r):.1e}"])
    if (T / "recount_z.json").exists():
        q = js("recount_z.json")
        rows.append(["순수 두 가설 사이의 잡음 없는 거리 z", q["n"], f"따로 낸 값 ÷ 표의 값 {q['z_mine_over_table_min']:.6f} – {q['z_mine_over_table_max']:.6f}"])
    return md(["검산", "대상", "결과"], rows)


RP.FRAG.update({"where": where, "s11_obs": s11_obs, "s11_reading": s11_reading, "rules": rules, "widths": widths, "crb": crb, "two_way": two_way, "recount": recount})

if __name__ == "__main__":
    if sys.argv[1] == "--write":
        print(RP.write(Path(sys.argv[2])))
    else:
        for k in (RP.FRAG if sys.argv[1] == "all" else sys.argv[1:]):
            print(f"## {k}\n{RP.FRAG[k]()}\n")
