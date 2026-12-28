"""사후 읽기 — 판정이 아니다. 판정이 끝난 뒤 (61_c3c_judge) 결과를 설명하려고 셈한 것만 모은다. 판정 규칙 · 표 · 문턱은 바꾸지 않는다. 진단 전용 · 인용 금지.
사용: posthoc_readings.py <큰 출력 폴더> <표 폴더> [ledger slow_map tolerance reattach composition stored 가운데 고른 것 — 없으면 전부]"""
import csv
import json
import math
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy.optimize import brentq
from scipy.stats import binom, norm

sys.path.insert(0, str(Path(__file__).resolve().parent))
import c3_judge as J  # noqa: E402
import c3_ledger as L  # noqa: E402
import c3_pop as P  # noqa: E402
import c3_protocol as Q  # noqa: E402
import c3b_run as B  # noqa: E402

OUT, TAB = Path(sys.argv[1]), Path(sys.argv[2])
table = lambda n: list(csv.DictReader(open(TAB / n, encoding="utf-8")))
rng = lambda v, f="{:.3f}": f"{f.format(min(v))} – {f.format(max(v))}"


def ledger():
    print("## 1 장부 — 가장 나쁜 비율은 뽑기의 우연인가")
    rows = list(csv.DictReader(open(OUT / "c3a_cases.csv", encoding="utf-8")))
    one = norm.sf(2)
    dead = lambda r: float(r["dl"]) * float(L.DEATH[r["death"]][-1])
    for h in ("H1", "H2", "H4", "H5"):
        q = [float(r["false_comfort"]) for r in rows if r["bundle"] == h and r["rule"] == "L4" and float(r["s_Q"]) + float(r["s_cell"]) > 0]
        n = sum(v > 0 for v in q)
        # 줄마다 확률이 한쪽 2σ (0.0228) 라면 n 줄의 가장 큰 값이 어디쯤인가 (가운데 90 %)
        lo, hi = (binom.ppf(p ** (1 / max(n, 1)), 1000, one) / 1000 for p in (0.05, 0.95))
        print(f"- {h} L4 거짓 안심: 가장 큰 값 {max(q):.3f} · 0 이 아닌 줄 {n} · 줄마다 {one:.4f} 를 {n} 번 뽑으면 가장 큰 값은 {lo:.3f} – {hi:.3f}")
    c = [r for r in rows if r["bundle"] in ("H1", "H2") and r["rule"] == "L4" and float(r["contradiction"]) > L.LIMIT]
    print(f"- H1 · H2 에서 모순 > {L.LIMIT}: {len(c)} 줄 · 묶음 {sorted({r['bundle'] for r in c})} · ρ {sorted({r['rho'] for r in c})} · ρ_a {sorted({r['rho_a'] for r in c})} · 마지막 셀에서 정말 죽은 몫이 0 인 줄 {sum(dead(r) == 0 for r in c)} · 0 보다 큰 줄 {sum(dead(r) > 0 for r in c)} · 셀 사이 흩어짐 {rng([float(r['s_cell']) for r in c])}")
    g = defaultdict(list)
    for r in c:
        g[(r["s_Q"], r["s_cell"])].append(float(r["contradiction"]))
    for k in sorted(g):
        print(f"    용량 오차 {k[0]} · 셀 흩어짐 {k[1]}: {len(g[k])} 줄 · 평균 {np.mean(g[k]):.3f} · 가장 큰 값 {max(g[k]):.3f}")
    d = [r for r in rows if r["bundle"] in ("H1", "H2") and r["rule"] == "L4" and max(float(r["false_death"]), float(r["false_comfort"])) > L.LIMIT]
    print(f"- H1 · H2 에서 거짓 죽음 또는 거짓 안심 > {L.LIMIT}: {len(d)} 줄")
    print("- 아래쪽 한계의 쓸모: 끊긴 몫과 죽은 몫이 둘 다 있는 사례에서 아래끝 > 0 인 뽑기의 비율 (묶음 평균 · 괄호는 사례 하나의 최대)")
    for h in ("H1", "H2"):
        for a in L.CONTACT:
            s = {}
            for r in rows:
                if r["bundle"] == h and r["rule"] == "L4" and r["contact"] == a and r["death"] != "없음" and float(r["dl"]) > 0 and float(r["du"]) > 0:
                    s.setdefault((float(r["s_cell"]), float(r["s_Q"])), []).append(float(r["lower_pos"]))
            print(f"    {h} · {a}: " + " · ".join(f"흩어짐 {100 * k[0]:g} %, 오차 {100 * k[1]:g} % → {100 * np.mean(v):.0f} (최대 {100 * max(v):.0f}) %" for k, v in sorted(s.items())))
    neg = defaultdict(int)
    for r in rows:
        if r["width"] not in ("", "None") and float(r["width"]) < -1e-6:
            neg[(r["bundle"], r["rule"])] += 1
    print(f"- 평균 폭이 0 보다 작은 (아래끝이 위끝보다 큰) 줄: {dict(neg)}")


def half(rid):
    run = next(r for r in Q.b_runs() if r["id"] == rid)
    g, (c, d) = Q.b_groups(run), Q.OPS[run["op"]]
    for _ in range(3):
        g, _rc = Q.play(g, c, dt_out=600.0)
        a = [P.mean(x.x) for x in g]
        g, rd = Q.play(g, d, dt_out=600.0)
        b = [P.mean(x.x) for x in g]
    return dict(Qd=Q.q_discharge(rd), body=(b[0] - a[0]) / L.W, slow=(b[-1] - a[-1]) / L.W, xc=a[-1], xd=b[-1], body_c=a[0], body_d=b[0])


def slow_map():
    print("\n## 2 느린 입자 지도 — 100 을 넘는 칸은 무엇인가 (셋째 사이클 방전 반 바퀴의 수지 · 같은 실행을 다시 풀어 충전 끝 조성까지 읽음)")
    ids = [f"{o}|w0.1|{k}|x1" for o in Q.OPS for k in ("fw1", "fw0", "rw3", "rw10", "rw30", "rw100", "fw1e-05", "fw1e-06")]
    with ProcessPoolExecutor(4) as ex:
        z = dict(zip(ids, ex.map(half, ids)))
    ref = {(r["op"], r["kind"], float(r["value"])): float(r["M_over_w"]) for r in table("c3b_cycles.csv") if r["cycle"] == "3" and r["w"] == "0.1"}
    worst = 0.0
    for i in ids:
        o, _, k, _ = i.split("|")
        if k == "fw1":
            continue
        q0, y = z[f"{o}|w0.1|fw1|x1"]["Qd"], z[i]
        m, got, short = (q0 - y["Qd"]) / (0.1 * q0), y["slow"] / q0, 0.9 * (q0 - y["body"]) / (0.1 * q0)
        worst = max(worst, abs(m - ref[(o, k[:2], float(k[2:]))]))
        print(f"- {o} {k}: 못 쓰는 비율 {100 * m:6.1f} = 100 − 느린 무리가 방전 동안 받은 몫 {100 * got:6.2f} + 본체가 덜 간 몫 {100 * short:6.2f} · 느린 무리의 조성 충전 끝 {y['xc']:.4f} → 방전 끝 {y['xd']:.4f}")
    print(f"- 표의 값과 다시 푼 값의 가장 큰 차 {worst:.1e}")
    print("- 정말 끊긴 입자 (f_w 0) 가 100 을 넘는 몫 = 본체의 방전이 일찍 끝나서 + 충전이 일찍 끝나서 (%p): " + " · ".join(
        f"{o} {round(90 * (a['body_d'] - y['body_d']) / L.W / (0.1 * a['Qd']), 2) + 0.0:.2f} + {round(90 * (y['body_c'] - a['body_c']) / L.W / (0.1 * a['Qd']), 2) + 0.0:.2f}" for o in Q.OPS for a, y in [(z[f"{o}|w0.1|fw1|x1"], z[f"{o}|w0.1|fw0|x1"])]))
    grid, moved, n = defaultdict(dict), [], 0
    for r in table("c3b_map.csv"):
        grid[r["op"], r["kind"]][float(r["value"])] = (float(r["M_over_w_3"]), float(r["predicted"]))
    for (o, k), g in grid.items():
        for lv in B.LEVELS:
            got, pre = (Q.crossing(B.SLOWER[k], [g[v][j] for v in B.SLOWER[k]], lv) for j in (0, 1))
            n += 1
            moved += [f"{o} {k} {100 * lv:g} %: 어림 {pre} → 결과 {got}"] if tuple(got) != tuple(pre) else []
    print(f"- 못 쓰는 비율이 5 · 50 · 95 % 가 되는 자리 {n} 가운데 설계서의 어림표로 찾은 자리와 다른 것 {len(moved)}: " + " / ".join(moved))
    cyc = [r for r in table("c3b_cycles.csv") if r["w"] == "0.1" and r["scale"] == "1.0" and r["kind"] in ("rw", "fw") and float(r["value"]) not in (0.0, 1.0)]
    ce = {(r["op"], r["kind"], float(r["value"])): float(r["CE"]) for r in cyc if r["cycle"] == "3"} | {(r["op"], "rw", 1.0): float(r["CE"]) for r in table("c3b_cycles.csv") if r["kind"] == "rw" and r["value"] == "1.0" and r["cycle"] == "3" and r["w"] == "0.1"}
    lo = min(ce, key=ce.get)
    print(f"- 셋째 사이클 쿨롱 효율의 가장 낮은 값 {ce[lo]:.4f} ({lo}) · r_w 30 과 100 (O8 · O10 · O12 밖) {rng([v for k, v in ce.items() if k[1] == 'rw' and k[2] >= 30 and k[0] not in ('O8', 'O10', 'O12')], '{:.4f}')} · O8 · O10 · O12 모두 {rng([v for k, v in ce.items() if k[0] in ('O8', 'O10', 'O12')], '{:.4f}')}")
    gone = [float(r["CE"]) for r in table("c3b_cycles.csv") if r["kind"] == "fw" and r["value"] == "0.0" and r["cycle"] == "3"]
    held = ("O8", "O10", "O12")
    print(f"- 정말 끊긴 입자가 든 셀의 셋째 사이클 쿨롱 효율 {rng(gone, '{:.6f}')} · 방전 끝을 24 h 붙들지 않는 아홉 절차의 느린 입자: " + " · ".join(f"{k} {v:g} {rng([c for q, c in ce.items() if q[1:] == (k, v) and q[0] not in held], '{:.4f}')}" for k, v in (("rw", 30.0), ("rw", 100.0), ("fw", 1e-5), ("fw", 1e-6))))
    m = {(r["op"], r["kind"], float(r["value"]), r["cycle"]): 100 * float(r["M_over_w"]) for r in cyc}
    dr = {k[:3]: m[k[:3] + ("3",)] - m[k[:3] + ("1",)] for k in m if k[3] == "1"}
    a, b = min(dr, key=dr.get), max(dr, key=dr.get)
    for k, vals in (("rw", (10.0, 30.0, 100.0)), ("fw", (1e-5, 1e-6))):
        for v in vals:
            print(f"- {k} {v:g}: 셋째 사이클의 못 쓰는 비율 (둘째에서 셋째로의 변화) % " + " · ".join(f"{o} {m[o, k, v, '3']:.1f} ({m[o, k, v, '3'] - m[o, k, v, '2']:+.1f})" for o in Q.OPS))
    print(f"- 첫 사이클에서 셋째 사이클까지 못 쓰는 비율의 변화: {dr[a]:+.1f} ({a}) – {dr[b]:+.1f} %p ({b})")


def with_share(t, w):
    """느린 무리의 몫만 w 로 바꿔 다시 푼다 (이어진 몫의 합은 그대로) → (결과, 누르기 직전 느린 무리의 조성)"""
    seen, front, press = {}, Q.front, Q.press
    kind, v = t["slow"]
    Q.front = lambda t: [P.Group(t["qb"] - w, L.X0, D=t["D"]), P.Group(w, L.XT if t["app"] == "chg" else L.X0, D=t["D"], **({"r": v} if kind == "rw" else {"f": v}))]
    Q.press = lambda t, g, xc: (seen.update(x=P.mean(g[-1].x)), press(t, g, xc))[1]
    try:
        return Q.solve_family([t])[t["id"]], seen["x"]
    finally:
        Q.front, Q.press = front, press


def share_job(job):
    c, i, w0 = job
    t, nz, s = next(t for t in Q.truths() if t["id"] == i), c["noise"], J.SIGN[c["app"]]
    prob = lambda w: (lambda o: J.p_claim(c["app"], o["D10"], o["G"], o["xc"], t["qb"], nz, 10, s))(with_share(t, w)[0])
    w = float(brentq(lambda w: prob(w) - J.ALPHA, 0.05, 2 * w0, xtol=1e-5))
    return w, with_share(t, 0.05), with_share(t, w)


def slow_job(c):
    """몫 5 % 에서 접촉 저항을 키워 가며 — 거짓 주장 확률이 0.05 에 닿는 저항 (r_P 와 1,000 Ω m² 사이 · 없으면 None)"""
    t = next(t for t in Q.truths() if t["id"] == f"N2|{c['app']}|{c['soc']}|t10|rw30")
    s, seen = J.SIGN[c["app"]], {}
    def prob(r):
        o = Q.solve_family([dict(t, slow=("rw", r))])[t["id"]]
        seen[r] = o["D10"]
        return J.p_claim(c["app"], o["D10"], o["G"], o["xc"], t["qb"], c["noise"], 10, s)
    lo = float(c["r_P"])
    grid = [lo * (1000 / lo) ** (k / 12) for k in range(13)]
    for x, y in zip(grid, grid[1:]):
        if prob(y) > J.ALPHA:
            return float(brentq(lambda r: prob(r) - J.ALPHA, x, y, xtol=1e-3)), seen
    return None, seen


def tolerance():
    print("\n## 3 다시 붙이기 — 느린 입자가 얼마나 많아지면 거짓 주장이 0.05 를 넘나 (주 판독 · 칸마다 통과한 느린 입자 가운데 가장 위험한 것)")
    print("w_F = 설계서가 적으라고 한 셈 (유지가 끝난 순간의 조성을 계단 식에 넣음 · c3c_slow.csv) · 비례 = 푼 D 가 몫에 비례한다고 놓음")
    cells = [x for x in table("c3c_cells.csv") if (x["t1"], x["t2"]) == ("10", "10")]
    d10 = {x["id"]: float(x["D10"]) for x in table("c3c_truths.csv") if x["group"] == "N2"}
    flip = {(x["id"], x["noise"]): x["w_flip"] for x in table("c3c_slow.csv") if (x["t1"], x["t2"]) == ("10", "10")}
    todo = []
    for c in cells:
        need, best = J.d_crit(c["noise"], 10) - J.NOISE[c["noise"]]["delta"] - norm.ppf(0.95) * J.sigma(c["noise"], 10), []
        for i, d in d10.items():
            _, a, s, t, k = i.split("|")
            v = float(k[2:])
            if (a, s, t) == (c["app"], c["soc"], "t10") and (v <= float(c["r_P"]) if k[:2] == "rw" else v >= float(c["f_P"])) and J.SIGN[a] * d > 0.02:
                best.append((0.05 * need / (J.SIGN[a] * d), i, d))
        name = f"- {c['app']} {c['soc']} {c['noise']}{' (읽힘)' if c['readable'] == 'True' else ''}: "
        if best:
            w, i, d = min(best)
            print(name + f"{i.split('|')[-1]} (D {d:+.2f} mV · 0.05 에 닿는 D {need:.2f} mV) — 비례 {100 * w:.1f} % · w_F {100 * float(flip[i, c['noise']]):.1f} %")
            if c["readable"] == "True":
                todo.append((c, i, w))
        else:
            print(name + "통과한 느린 입자 가운데 주장 쪽 신호를 내는 것이 없음")
    print("읽히는 칸은 몫을 바꿔 다시 풀었다 (거짓 주장 확률의 닫힌 식이 0.05 가 되는 몫):")
    with ProcessPoolExecutor(3) as ex:
        for (c, i, _), (w, (a, xa), (b, xb)) in zip(todo, ex.map(share_job, todo)):
            step = 1e3 * float(L.U(((0.9 - 0.05) * a["xc"] + 0.05 * a["xhold"]) / 0.9) - L.U(a["xc"]))
            print(f"- {c['app']} {c['soc']} {c['noise']} {i.split('|')[-1]}: {100 * w:.2f} % 에서 닿음 (D {b['D10']:+.3f} mV) · 몫 5 % 에서 유지 끝 조성을 넣은 계단 {step:+.2f} mV ↔ 푼 값 {a['D10']:+.2f} mV · 느린 입자의 조성은 유지 끝 {a['xhold']:.4f} → 누르기 직전 {xa:.4f} (본체 {a['xc']:.4f})")

    print("읽히는 칸에서 몫 5 % 는 그대로 두고 접촉 저항을 키우면 (r_P 와 1,000 Ω m² 사이를 열둘로 나눠 처음 넘는 곳):")
    read = [c for c in cells if c["readable"] == "True"]
    with ProcessPoolExecutor(3) as ex:
        for c, (r, seen) in zip(read, ex.map(slow_job, read)):
            print(f"- {c['app']} {c['soc']} {c['noise']}: r_P {float(c['r_P']):g} · " + (f"{r:.1f} Ω m² 에서 닿음" if r else f"1,000 까지 닿지 않음 (D {min(seen.values()):+.2f} – {max(seen.values()):+.2f} mV)"))


def reattach():
    print("\n## 4 다시 붙이기 — 그 밖의 읽기")
    t = [x for x in table("c3c_truths.csv") if not x["error"]]
    f = lambda x, k: float(x[k])
    main = [x for x in t if x["t1"] == "10"]
    n2 = [x for x in main if x["group"] == "N2"]
    print("- 이어져 있던 느린 무리 (5 %) 가 빨라져서 늘어난 용량 G (%): " + " · ".join(f"{k} {rng([100 * f(x, 'G') for x in n2 if x['id'].endswith('|' + k)], '{:.2f}')}" for k in ("rw1", "rw3", "rw10", "rw30", "rw100", "fw0.01", "fw0.001", "fw0.0001", "fw1e-06")))
    for g in ("N1", "N4"):
        for x in [x for x in main if x["group"] == g]:
            print(f"- {x['id']}: D {f(x, 'D10'):+.3f} mV · 용량 {100 * f(x, 'G'):+.2f} % · 3.57 V 에서 자른 용량 {100 * f(x, 'G357'):+.2f} % (모두 활물질 전체 = 100 %)")
    for x in [x for x in main if x["group"] == "G3"]:
        print(f"- {x['id']}: 돌아온 (몫, 조성) {[(round(a, 4), round(b, 3)) for a, b in json.loads(x['ret'])]} · D(2 h) {f(x, 'D2'):+.3f} · D(10 h) {f(x, 'D10'):+.3f} mV · 남은 용량의 증가 {100 * f(x, 'Grem'):+.2f} % · 용량 {100 * f(x, 'G'):+.2f} %")
    lag = [x for x in t if x["group"] == "G1" and float(x["fr"]) != 1.0]
    for h in ("D2", "D10"):
        for a in ("chg", "dis"):
            for s in ("0.8", "0.5", "0.2"):
                r = [f(x, h) / f(x, "step_mV") for x in lag if (x["t1"], x["app"], x["soc"]) == ("10", a, s)]
                q = [f(x, h) / f(x, "step_mV") for x in lag if (x["t1"], x["app"], x["soc"]) == ("10", a, s) and "|r0.05|" in x["id"]]
                print(f"- 돌아온 입자의 접촉이 본체의 0.1 배일 때 {a} {s} · {h[1:]} h 의 도달 (계단 식에 대한 비): {rng(r, '{:.2f}')} ({len(r)} 개) · 돌아온 몫 5 % 만 {rng(q, '{:.2f}')} ({len(q)} 개)")
    off = table("c3c_offset.csv")
    for nz in ("낙관", "보통", "비관"):
        for mv in ("5.0", "10.0"):
            print(f"- 전압 어긋남이 {mv} mV 일 때 거짓 주장 ({nz}): " + " · ".join(f"{x['app']} {x['soc']} {float(x['p_drawn']):.3f}" for x in off if x["noise"] == nz and x["offset_mV"] == mv))
    for a in ("2", "10"):
        for b in ("2", "10"):
            c = [x for x in table("c3c_cells.csv") if (x["t1"], x["t2"]) == (a, b)]
            print(f"- 누르기 전 {a} h · 뒤 {b} h 쉼: 읽히는 칸 {sum(x['readable'] == 'True' for x in c)} — " + " · ".join(f"{x['app']} {x['soc']} {x['noise']}" for x in c if x["readable"] == "True"))


def comp_cell(c):
    """칸 하나 — 가장 낮은 담는 비율을 10 만 번 뽑아 두 쪽으로 다시 재고, 가장 나쁜 truth 에서 전압 · 용량을 하나씩 참값으로 바꿔 본다"""
    a, nz = c["app"], c["noise"]
    rows = [r for r in map(json.loads, (OUT / "c3c_rows.jsonl").read_text(encoding="utf-8").splitlines()) if r["group"] in ("G1", "G2", "G3") and not r["error"] and (r["t1"], r["app"], r["soc"]) == (10, a, c["soc"])]
    rows, out, sound = [r for r in rows if J.claim_is_true(r) and L.g_full(r["ret"]) >= 0.05 - 1e-12], {}, []
    for side in ("반대쪽", "주장 쪽"):
        v = {r["id"]: q["cover"] for r in rows for q in [J.cover_one_side(r, nz, 10, 100000, side)] if q}
        out[side] = (min(v.values()), min(v, key=v.get))
        sound += [v[r["id"]] for r in rows if r["fr"] == 1.0 and r["id"] in v]
    low, worst = min(out.values())
    r = next(r for r in rows if r["id"] == worst)
    many = J.cover_one_side(r, nz, 10, 3000000, "반대쪽" if out["반대쪽"][0] == low else "주장 쪽")["cover"] if abs(low - J.COVER) < 0.015 else None
    step, share = L.step_mV(r["qb"], r["xc"], r["ret"]), L.g_full(r["ret"])
    swap = [J.coverage(dict(r, **k), nz, 10, 20000)["cover"] for k in (dict(D10=step), dict(G=share), dict(D10=step, G=share))]
    return dict(out, low=low, many=many, sound=min(sound), worst=worst, reach=r["D10"] / step, gain=r["G"] / share, fr=r["fr"], swap=swap)


def composition():
    print("\n## 5 4 단 (조성) — 판정이 뽑기의 우연에 얼마나 달려 있나 · 못 서는 까닭 (주 판독 · 칸마다 가장 낮은 담는 비율 · 문턱 0.90)")
    print("표 = 판정에 쓴 1,000 번 뽑기 (어긋남을 넣는 두 쪽 가운데 낮은 쪽) · 옆은 10 만 번 뽑기. 0.90 에서 0.015 안이면 가장 낮은 truth 를 300 만 번 뽑아 본다.")
    cells = [x for x in table("c3c_cells.csv") if (x["t1"], x["t2"]) == ("10", "10")]
    with ProcessPoolExecutor(4) as ex:
        got = list(ex.map(comp_cell, cells))
    short = lambda i: i.split("|t10|")[1]
    for c, o in zip(cells, got):
        stands = c["rung4"] == "True"
        assert stands == (float(c["min_cover"]) >= J.COVER)
        print(f"- {c['app']} {c['soc']} {c['noise']}{' (읽힘)' if c['readable'] == 'True' else ''}: 표 {float(c['min_cover']):.3f} {'선다' if stands else '안 선다'} · 10 만 번 반대쪽 {o['반대쪽'][0]:.4f} ({short(o['반대쪽'][1])}) · 주장 쪽 {o['주장 쪽'][0]:.4f} ({short(o['주장 쪽'][1])})"
              + (f" · 300 만 번 {o['many']:.4f}" if o["many"] else "") + ("" if stands == ((o["many"] or o["low"]) >= J.COVER) else " → 표와 다름"))
    print(f"접촉이 온전히 돌아온 입자 (f_r 1) 만 센 값 (읽기 §12-2 의 22 가 보조로 적기로 한 것 · 10 만 번 · 두 쪽 가운데 낮은 쪽): {rng([o['sound'] for o in got], '{:.4f}')} — 문턱을 넘는 칸 {sum(o['sound'] >= J.COVER for o in got)} / {len(got)}")
    print("    " + " · ".join(f"{c['app']} {c['soc']} {c['noise']} {o['sound']:.3f}" for c, o in zip(cells, got)))
    print("못 서는 칸의 가장 나쁜 truth 에서 — 전압만 다 간 값으로 · 용량만 돌아온 몫으로 · 둘 다 바꾸면 담는 비율이 어떻게 되나")
    for c, o in zip(cells, got):
        if c["rung4"] != "True":
            print(f"- {c['app']} {c['soc']} {c['noise']}: {short(o['worst'])} (f_r {o['fr']:g}) — 전압은 다 간 값의 {o['reach']:.3f} · 용량은 돌아온 몫의 {o['gain']:.3f} · 담는 비율 {o['low']:.3f} → {o['swap'][0]:.3f} · {o['swap'][1]:.3f} · {o['swap'][2]:.3f}")


def stored():
    print("\n## 6 저장된 C1 표 — 손실이 0.293 (설계서가 옮겨 읽은 값) 보다 크면 '가른다' 칸이 몇인가 (48 가운데 · 옴 저항을 안다 / 같이 맞춤)")
    v = list(csv.DictReader(open(Path(__file__).resolve().parent.parent / "c1_20261124" / "run6_tables" / "c1a_verdicts.csv", encoding="utf-8")))
    told = lambda k, dt, s, d: sum(r["verdict"] == "가른다" for r in v if (r["k"], r["dt_s"], r["sigma_V"], r["dR0"]) == (k, dt, s, d))
    for dt in ("0.0001", "0.001", "0.01"):
        for s in ("0.0001", "0.001"):
            print(f"- {1e3 * float(dt):g} ms · 잡음 {1e3 * float(s):g} mV: " + " · ".join(f"손실 {1 - 2 ** (-int(k) / 4):.3f} → {told(k, dt, s, 'none')} / {told(k, dt, s, 'free')}" for k in ("2", "4", "8")))


if __name__ == "__main__":
    for name in sys.argv[3:] or ("ledger", "slow_map", "tolerance", "reattach", "composition", "stored"):
        globals()[name]()
