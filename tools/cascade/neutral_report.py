#!/usr/bin/env python3
"""neutral_report.py — 전하를 맞춘 재계산 (neutral_recalc.py · neutral_rerank.py) 의 결과를 표 둘과 그림 하나로 옮긴다. 셈은 onset 과 checks 둘뿐이다.

  write  --raw DIR --stem db/properties/<이름>   → <이름>_oxides.csv (산화물 36) · <이름>_designs.csv (설계 91) · <이름>_shares.png (산소의 몫과 금속의 몫)
  check  --raw DIR --stem …                      → 표가 원자료와 글자까지 같은가 (손으로 고쳤으면 걸린다)
  onset  --mp DIR --stem …                      → <이름>_onset.csv : 조성마다 산화가 시작되는 전압 (2026-12-29 · 결과를 본 뒤에 더한 셈이라 판정이 아니다) · 요약을 찍는다
         양극 없이 조성 하나만 두고 전압을 올릴 때 Li 가 처음 빠져나가는 전압이다. LiS4 를 뺀 자료의 값도 곁에 적는다 (근거 지도 value.ox_onset 의 규칙)
  checks --mp DIR --out FILE [--draws 1000 --jobs 3]
         → 조건을 바꿔도 같은가 (2027-01-01 · 결과를 본 뒤에 더한 확인이라 판정이 아니다): 산화물 36 × 자리 둘 × 전극 둘에서 산소의 몫과 '안 넣은 것과의 차이', 그 부호가 오차를 흔들어도 남는 몫 ·
         세는 법 넷 · 산화물의 양 넷 · 전압 여덟 · 다른 범함수 · 두 배의 오차 · 두 자리의 순위 상관 · 산소가 머무는 상과 산소 하나의 값 · 산소를 넣은 결정이 얼마나 더 높으면 부호가 뒤집히나
  --selftest
표는 Origin 에 그대로 넣는 CSV 다 (열 이름에 단위). 에너지는 모두 meV/atom 이고 양수 = 덜 반응한다. '자리' 는 호스트의 어느 원자를 줄이는지의 셈이다.

⛔ 못 하는 것: checks 도 평형 상만 본다 (금속이 어느 자리에 드는지 · 결정의 높이 · 속도는 모른다) · 오차 24 meV 는 산화물에서 잰 값이라 황화물에는 가정이다 · onset 은 평형 상만 본다 (분해가 느려서 더 높은 전압까지 버티는 것 · 전류로 잰 개시 전압은 모른다) · 판정 · 순위를 새로 내지 않는다 (reading.json · ranking.json 의 값만 옮긴다) · 반응 에너지의 절대값을 싣지 않는다 (호스트와의 차이만) · 오차 막대를 그리지 않는다 (오차 띠는 부호가 서는지로만 쓴다).
"""
import argparse
import csv
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SIDES = (("half", "cathode"), ("li", "li_metal"))


def load(raw):
    j = lambda n: json.load(open(os.path.join(raw, n), encoding="utf-8"))          # noqa: E731
    return j("reading.json"), j("ranking.json")


def oxides(R):
    """산화물 36 줄 — 판정에 쓴 양 그대로."""
    out = []
    for p in R["pairs"]:
        v = [x[0] for x in p["volt"].values() if x is not None]
        r = {"oxide": p["species"], "metal": p["metal"], "site_counted": p["site"], "n_oxygen": p["k"], "seen_before_the_card": int(p["seen"])}
        for l, n in SIDES:
            q = p[l]
            r.update({f"{n}_oxygen_share_meV_per_atom": q["oxygen"], f"{n}_metal_share_meV_per_atom": q["metal"], f"{n}_oxygen_alone_meV_per_atom": q["oxygen_alone"],
                      f"{n}_total_vs_host_meV_per_atom": q["design"], f"{n}_oxygen_share_r2SCAN_meV_per_atom": q["oxygen_r2scan"], f"{n}_oxygen_sign_holds": q["oxygen_hold"],
                      f"{n}_oxygen_sign_holds_2x_error": q["oxygen_hold_2x"], f"{n}_metal_on_P_vs_host_meV_per_atom": q["site_P"], f"{n}_metal_on_Li_vs_host_meV_per_atom": q["site_Li"]})
        r.update({"oxygen_share_min_2.50_4.25V_meV_per_atom": min(v) if v else None, "oxygen_share_max_2.50_4.25V_meV_per_atom": max(v) if v else None, "voltage_points_used": len(v)})
        for k in ("oxygen_in", "metal_in", "metal_in_no_oxygen"):
            r[k] = " + ".join(f"{f}:{w:g}" for f, w in p[k].items())
        out.append(r)
    return sorted(out, key=lambda r: (r["site_counted"], r["n_oxygen"], r["oxide"]))


def designs(R, K):
    """설계 91 줄 — 호스트와의 차이 (새 조성 · 옛 조성) 와 자리. 자리는 기록이지 추천이 아니다."""
    old = {s: m for s, m in K["moved"].items()}
    out = []
    for d in R["designs"]:
        k = K["rows"][d["species"]]; m = old.get(d["species"])
        out.append({"precursor": d["species"], "formula": d["formula"], "composition_changed": int(d["changed"]),
                    "cathode_vs_host_meV_per_atom": d["half"], "li_metal_vs_host_meV_per_atom": d["li"], "cathode_vs_host_old_formula": d.get("half_old"), "li_metal_vs_host_old_formula": d.get("li_old"),
                    "group": k["group"], "position": k["position"], "pareto_layer": k["pareto_layer"], "group_november": m[2] if m else k["group"], "position_november": m[0] if m else k["position"]})
    return sorted(out, key=lambda r: ({"A": 0, "?": 1, "B": 2}[r["group"]], r["position"] is None, r["position"] or 0, r["precursor"]))


def text(rows):
    b = io.StringIO(); w = csv.DictWriter(b, fieldnames=list(rows[0]), lineterminator="\n"); w.writeheader(); w.writerows(rows)      # 없는 값은 빈칸이다 (0 이 아니다)
    return b.getvalue()


def sub(f):
    """Al2O3 → Al$_2$O$_3$"""
    return re.sub(r"(\d+)", r"$_{\1}$", f)


def figure(rows, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    sys.path.insert(0, os.path.join(ROOT, "tools", "figures"))
    from house_style import ELEM, INK, MUT
    metal = "#36508f"
    order = sorted(rows, key=lambda r: (r["site_counted"] == "P", r["n_oxygen"], r["cathode_oxygen_share_meV_per_atom"]))
    y, at, gap = {}, 0.0, None
    for r in order:
        if r["site_counted"] == "P" and gap is None:
            gap = at; at += 1.6
        y[r["oxide"]] = at; at += 1.0
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 8.6), sharey=True)
    for ax, (_, n), ttl in zip(axs, SIDES, ("Charged cathode, Li$_{0.5}$NiO$_2$", "Li metal")):
        both = [r[f"{n}_{k}_share_meV_per_atom"] for r in order for k in ("metal", "oxygen")]; near = 0.045 * (max(both) - min(both))
        for r in order:
            m, o, h = r[f"{n}_metal_share_meV_per_atom"], r[f"{n}_oxygen_share_meV_per_atom"], y[r["oxide"]]
            d = 0.2 if abs(m - o) < near else 0.0                         # 두 점이 겹치면 위아래로 조금 벌린다
            ax.plot([min(m, o, 0), max(m, o, 0)], [h, h], color="#e5e7eb", lw=1.2, zorder=1, solid_capstyle="round")
            ax.scatter(m, h + d, s=34, marker="s", color=metal, edgecolor="white", lw=0.8, zorder=3); ax.scatter(o, h - d, s=40, color=ELEM["O"], edgecolor="white", lw=0.8, zorder=4)
        ax.axvline(0, color=INK, lw=0.9, zorder=2); ax.set_title(ttl, fontsize=10.5, color=INK, loc="left")
        ax.spines[["top", "right", "left"]].set_visible(False); ax.spines["bottom"].set_color(MUT)
        ax.tick_params(axis="x", colors=MUT, labelsize=8.5); ax.tick_params(axis="y", length=0, labelsize=8.5, labelcolor=INK)
        ax.set_xlabel("Change in reaction energy (meV/atom)\n(more reaction)  $\\leftarrow$  0  $\\rightarrow$  (less reaction)", fontsize=8.5, color=INK)
        ax.grid(axis="x", color="#f3f4f6", lw=0.8); ax.set_axisbelow(True)
    axs[0].set_yticks([y[r["oxide"]] for r in order]); axs[0].set_yticklabels([sub(r["oxide"]) + ("*" if r["seen_before_the_card"] else "") for r in order]); axs[0].set_ylim(at - 0.3, -1.6)
    for h, t in ((-0.85, "metal counted on the Li site"), (gap + 0.75, "metal counted on the P site")):
        axs[0].text(axs[0].get_xlim()[0], h, t, fontsize=8.5, color=MUT, style="italic", va="center", zorder=5, bbox={"facecolor": "white", "edgecolor": "none", "pad": 1.5})
    hs = [plt.Line2D([], [], ls="", marker="o", ms=6.5, color=ELEM["O"], label="oxygen: oxide $-$ same metal without oxygen"), plt.Line2D([], [], ls="", marker="s", ms=6, color=metal, label="metal: metal without oxygen $-$ undoped")]
    fig.legend(handles=hs, loc="upper left", ncol=2, frameon=False, fontsize=8.5, bbox_to_anchor=(0.07, 0.995), handletextpad=0.2, columnspacing=1.6)
    fig.text(0.99, 0.004, "* already known before this calculation, not counted.  Equilibrium phases of Materials Project (2026-09-28).", ha="right", fontsize=7, color=MUT)
    fig.subplots_adjust(left=0.115, right=0.985, top=0.93, bottom=0.085, wspace=0.07)
    fig.savefig(path, dpi=300); plt.close(fig)


# ── 덧 (2026-12-29) — 산화가 시작되는 전압. 산소가 반응하는 양을 줄이는 것과 시작 전압을 옮기는 것은 다른 말이라 따로 센다 ──
KINDS = {"host": "undoped", "design": "designed", "metal_only": "metal_without_the_anion", "anion_only": "anion_without_the_metal", "site_swap": "metal_on_the_other_site"}
SAME = 0.002                                                              # V — 이보다 작은 차이는 '그대로' 로 센다


def start(h, c, lo=0.8, hi=4.5, tol=2e-5):
    """조성 c 만 있을 때 Li 가 처음 빠져나가는 전압 (V vs Li/Li+) · 바로 아래의 상 · 바로 위의 상."""
    import numpy as np
    idx, A, el, li = h._mat(set(c), 0.0)                                  # 행렬은 mu 값과 상관없다 (None 이 아니면 Li 를 빼고 센다)
    en, b = h._en()[idx], np.array([float(c[e]) for e in el])

    def at(v):
        x = h._lp(en - (h.li_metal() - v) * li, A, b)[1]
        return float(li @ x), " + ".join(sorted(h.p[i][2] for i, w in zip(idx, x) if w > 1e-6))
    out = lambda v: at(v)[0] < c["Li"] - 1e-5      # noqa: E731
    if out(lo) or not out(hi):
        raise ValueError(f"{lo}–{hi} V 안에서 산화가 시작되지 않는다")
    while hi - lo > tol:
        m = (lo + hi) / 2
        lo, hi = (lo, m) if out(m) else (m, hi)
    return hi, at(lo - 2e-4)[1], at(hi + 2e-4)[1]


def onsets(h, rows, N):
    """조성표의 줄마다 한 줄 (옛 조성은 뺀다). LiS4 를 뺀 자료로 한 번 더 낸다."""
    bare = N.Hull([p for p in h.p if p[2] != "LiS4"], h.cells); out = []
    for r in rows:
        if r["kind"] == "old":
            continue
        c = N.parse(r["formula"]); v, a, b = start(h, c)
        out.append({"composition": r["name"], "kind": KINDS[r["kind"]], "formula": r["formula"], "anion_added": r.get("anion"), "site_counted": r.get("site"), "oxidation_onset_V_vs_Li": f"{v:.4f}",
                    "oxidation_onset_without_LiS4_V_vs_Li": f"{start(bare, c)[0]:.4f}", "phases_just_below": a, "phases_just_above": b})
    return out


def onset_summary(rows, col="oxidation_onset_V_vs_Li"):
    """onset 표에서 센 것. 산소의 몫 = 산화물 − 같은 금속을 산소 없이 · 금속의 몫 = 산소 없이 넣은 금속 − 호스트."""
    v = {r["composition"]: float(r[col]) for r in rows}; host = v["HOST"]

    def tally(d):
        d = {k: round(x, 3) for k, x in d.items()}; far = {k: x for k, x in d.items() if abs(x) > SAME}
        return {"n": len(d), "same": len(d) - len(far), "lower": sum(x < 0 for x in far.values()), "higher": sum(x > 0 for x in far.values()), "changed_V": dict(sorted(far.items(), key=lambda t: t[1]))}
    des = [r for r in rows if r["kind"] == "designed"]; ox = [r["composition"] for r in des if r["anion_added"] == "O" and r["composition"] + "/metal" in v]      # Li2O 는 금속이 없어 짝이 없다
    two = [k[:-6] for k in v if k.endswith("-site/oxide")]
    return {"host_V": round(host, 3), "designs_vs_host": tally({r["composition"]: v[r["composition"]] - host for r in des}), "oxygen_share": tally({k: v[k] - v[k + "/metal"] for k in ox}),
            "metal_share": tally({k: v[k + "/metal"] - host for k in ox}), "oxygen_share_on_the_other_site": tally({k: v[k + "/oxide"] - v[k + "/metal"] for k in two}),
            "oxygen_only": tally({r["composition"]: v[r["composition"]] - host for r in rows if r["kind"] == "anion_without_the_metal" and r["anion_added"] == "O"})}


def onset(a):
    sys.path.insert(0, os.path.join(ROOT, "tools", "cascade"))
    import neutral_recalc as N
    rows = onsets(N.snapshot(a.mp, "GGA_GGA+U"), json.load(open(os.path.join(ROOT, N.ROSTER), encoding="utf-8"))["rows"], N)
    p = f"{a.stem}_onset.csv"
    if a.cmd == "onset":
        open(p, "w", encoding="utf-8").write(text(rows)); print(f"  {p} · {len(rows)} 줄")
        print(json.dumps({"with_LiS4": onset_summary(rows), "without_LiS4": onset_summary(rows, "oxidation_onset_without_LiS4_V_vs_Li")}, ensure_ascii=False, indent=1))
        return 0
    return [] if os.path.exists(p) and open(p, encoding="utf-8").read() == text(rows) else [p]


# ── 덧 (2027-01-01) — 조건을 바꿔도 같은가. 부호를 뒤집는 조건이 있으면 그 이름을 적는다 ──
WAYS = ("mixture_atom", "electrolyte_formula_unit_electrode_in_excess", "electrolyte_atom_electrode_in_excess", "electrolyte_atom_at_the_same_ratio")      # 첫째가 재계산의 정의다
PARTS = (1.0, 0.5, 0.25, 0.1)                                             # 설계의 산화물 양에 곱하는 수 (0.1 = 화학식 40 에 하나)


def react_up(h, c1, c2, up=0.0):
    """조성 1 의 결정이 갈라진 상보다 up (eV/원자) 높을 때의 닫힌계 반응 에너지 (혼합물의 원자당) · 조성 1 의 원자 몫. up = 0 이면 Hull.react 와 같다."""
    import numpy as np
    idx, A, el, _ = h._mat(set(c1) | set(c2) | {"Li"}, None); en = h._en()[idx]; e = [h.energy(c1)[0] + up, h.energy(c2)[0]]
    v = [np.array([c.get(k, 0) / sum(c.values()) for k in el]) for c in (c1, c2)]
    f, x = h._lp(np.append(en, e[1] - e[0]), np.column_stack([A, v[1] - v[0]]), v[1], [(0, None)] * len(idx) + [(0, 1)])
    return f - e[1], float(x[-1])


def react_all(h, c1, c2):
    """전극이 얼마든지 있을 때 조성 1 이 내놓는 에너지 (조성 1 의 원자당) · 조성 1 의 원자 하나가 쓰는 전극 원자 수."""
    import numpy as np
    idx, A, el, _ = h._mat(set(c1) | set(c2) | {"Li"}, None); en = h._en()[idx]
    v = [np.array([c.get(k, 0) / sum(c.values()) for k in el]) for c in (c1, c2)]
    f, x = h._lp(np.append(en, -h.energy(c2)[0]), np.column_stack([A, -v[1]]), v[0])
    return f - h.energy(c1)[0], float(x[-1])


def mixed(host, c, part):
    """호스트에 설계를 part 만큼만 섞은 조성 (전하는 저절로 맞는다)."""
    return {e: v for e in sorted(set(host) | set(c)) if abs(v := (1 - part) * host.get(e, 0) + part * c.get(e, 0)) > 1e-12}


def forces(h, c, b):
    """세는 법 넷의 반응의 크기 (eV · 양수가 클수록 더 반응한다)."""
    e, x, _ = h.react(c, b); g, _ = react_all(h, c, b); n = sum(c.values()) / c["Cl"]      # 화학식 하나 = Cl 하나 (Li6PS5Cl)
    return dict(zip(WAYS, (-e, -g * n, -g, -e / x)))


def kept(hi, lo, d_hi, d_lo):
    """hi − lo 의 부호가 뽑기에서 남는 몫 · 0 이면 부호가 없다고 보고 0.0."""
    s = hi - lo
    return 0.0 if s == 0 else sum((a - b) * s > 0 for a, b in zip(d_hi, d_lo)) / len(d_hi)


def flip(h, ox, no, b):
    """산소를 넣은 결정이 갈라진 상보다 얼마나 (meV/원자) 높으면 산소 없는 짝과 똑같이 반응하나. 짝은 갈라진 상 위에 둔다. 0.5 eV 까지 안 뒤집히면 None."""
    base = react_up(h, no, b)[0]
    if react_up(h, ox, b)[0] <= base:
        return 0.0
    if react_up(h, ox, b, 0.5)[0] >= base:
        return None
    lo, hi = 0.0, 0.5
    for _ in range(24):
        m = (lo + hi) / 2; lo, hi = (m, hi) if react_up(h, ox, b, m)[0] >= base else (lo, m)
    return 1e3 * lo


def at_contact(h, ox, no, b, k):
    """짝이 전극과 가장 세게 반응할 때 산소 하나가 줄이는 에너지 (eV) · 섞인 것의 원자 수와 전극의 화학식 수 (셀 하나 · 산소 없이 → 산소를 넣고)."""
    R = [(h.react(c, b), sum(c.values())) for c in (no, ox)]; E, n = [-e * m / x for (e, x, _), m in R], [m / x for (_, x, _), m in R]
    return {"energy_per_O_eV": round((E[0] - E[1]) / k, 4), "atoms_in_the_mixture": [round(x, 3) for x in n], "electrode_formula_units": [round(m * (1 - x) / x / sum(b.values()), 3) for (_, x, _), m in R]}


def per_cell(h, c, b, parse):
    """셀 하나가 가장 세게 반응할 때의 전극과 산물의 화학식 수."""
    (_, x, p), n = h.react(c, b), sum(c.values())
    return {"electrode": round(n * (1 - x) / x / sum(b.values()), 3), **{f: round(v * n / x / sum(parse(f).values()), 3) for f, v in sorted(p)}}


def exchange(a, b, k):
    """상 목록 둘의 차이 (b − a · 원자 수) 를 바꾼 황 하나마다로."""
    d = {}
    for ph, s in ((b, 1), (a, -1)):
        for n, v in ph:
            d[n] = d.get(n, 0) + s * v / k
    return {n: round(v, 2) for n, v in sorted(d.items()) if abs(v) > 0.02}


def checks(h, r2, rows, N, draws=1000, jobs=1):
    from scipy.stats import spearmanr
    P, B, host = N.pairs(rows), {l: N.parse(N.CLOSED[l]) for l, _ in SIDES}, dict(N.HOST); hf = next(r["formula"] for r in rows if r["kind"] == "host")
    F = {p["species"]: {p["site"]: (p["oxide"], p["metal_only"]), ("Li" if p["site"] == "P" else "P"): (p["swap_oxide"], p["swap_metal"])} for p in P}
    need = {f: [l for l, _ in SIDES] for f in sorted({hf} | {f for d in F.values() for t in d.values() for f in t})}; D, D2 = N.bands(h, need, draws, jobs), N.bands(h, need, max(1, draws // 5), jobs, 2.0); names = {p[2] for p in r2.p}; out = []
    H = {l: forces(h, host, b) for l, b in B.items()}; one = {(k, l): forces(h, N.make(None, 0, 0, None, "O", k), b)["mixture_atom"] for k in {p["k"] for p in P} for l, b in B.items()}
    for p in P:
        w = {"oxide": p["species"], "metal": p["metal"], "site_counted": p["site"], "n_oxygen": p["k"], "seen_before_the_card": p["seen"]}
        for l, n in SIDES:
            w[n] = {}
            for s in ("Li", "P"):
                ox, no = (N.parse(f) for f in F[p["species"]][s]); G, q = {x: forces(h, c, B[l]) for x, c in (("ox", ox), ("no", no))}, {}
                q["oxygen_share_meV"] = {m: round(1e3 * (G["no"][m] - G["ox"][m]), 3) for m in WAYS}; q["less_than_undoped_meV"] = {m: round(1e3 * (H[l][m] - G["ox"][m]), 3) for m in WAYS}
                d = lambda f: [-x for x in D[f][l]]      # noqa: E731
                q["sign_kept_oxygen_share"] = kept(G["no"]["mixture_atom"], G["ox"]["mixture_atom"], d(F[p["species"]][s][1]), d(F[p["species"]][s][0])); q["sign_kept_less_than_undoped"] = kept(H[l]["mixture_atom"], G["ox"]["mixture_atom"], d(hf), d(F[p["species"]][s][0]))
                d2 = lambda f: [-x for x in D2[f][l]]      # noqa: E731
                q["sign_kept_at_twice_the_error"] = {"oxygen_share": kept(G["no"]["mixture_atom"], G["ox"]["mixture_atom"], d2(F[p["species"]][s][1]), d2(F[p["species"]][s][0])), "less_than_undoped": kept(H[l]["mixture_atom"], G["ox"]["mixture_atom"], d2(hf), d2(F[p["species"]][s][0]))}
                q["at_contact"] = at_contact(h, ox, no, B[l], p["k"])
                q["oxygen_share_over_oxygen_alone"] = round((G["no"]["mixture_atom"] - G["ox"]["mixture_atom"]) / (H[l]["mixture_atom"] - one[p["k"], l]), 4); q["smaller_amounts"] = {}
                for part in PARTS[1:]:
                    a, z = (-h.react(mixed(host, c, part), B[l])[0] for c in (ox, no)); q["smaller_amounts"][str(part)] = {"oxygen_share_meV": round(1e3 * (z - a), 3), "less_than_undoped_meV": round(1e3 * (H[l]["mixture_atom"] - a), 3)}
                use = {x for c in (ox, host) for x, _ in h.energy(c)[1] + h.react(c, B[l])[2]}; q["r2scan_missing"] = sorted(use - names)
                q["less_than_undoped_r2scan_meV"] = None if q["r2scan_missing"] else round(1e3 * (r2.react(ox, B[l])[0] - r2.react(host, B[l])[0]), 3)
                use = {x for c in (ox, no) for x, _ in h.energy(c)[1] + h.react(c, B[l])[2]}; q["r2scan_missing_pair"] = sorted(use - names)
                q["oxygen_share_r2scan_meV"] = None if q["r2scan_missing_pair"] else round(1e3 * (r2.react(ox, B[l])[0] - r2.react(no, B[l])[0]), 3)
                if l == "half":                                            # 전압은 LiNiO2 쪽 열린계 (Li 를 뺀 원자마다)
                    q["oxygen_share_at_potential_meV"] = {f"{v:.2f}": round(1e3 * (h.react(ox, N.parse(N.OPEN["ni"]), v)[0] - h.react(no, N.parse(N.OPEN["ni"]), v)[0]), 3) for v in N.VOLTS}
                w[n][s] = q
            ox, no = (N.parse(f) for f in F[p["species"]][p["site"]]); w[n]["crystal_height_that_flips_the_sign_meV_per_atom"] = None if (z := flip(h, ox, no, B[l])) is None else round(z, 2)
            w[n]["crystal_height_that_flips_the_sign_r2scan_meV_per_atom"] = None if w[n][p["site"]]["r2scan_missing_pair"] or (z := flip(r2, ox, no, B[l])) is None else round(z, 2)
        ox, no = (N.parse(f) for f in F[p["species"]][p["site"]]); per = lambda c: [(x, v * sum(c.values()) / r[1]) for r in [h.react(c, B["li"])] for x, v in r[2]]      # noqa: E731
        w["exchanged_before_contact"], w["exchanged_at_li_metal"] = exchange(h.energy(no)[1], h.energy(ox)[1], p["k"]), exchange(per(no), per(ox), p["k"]); out.append(w)
    g = lambda f: next(e * sum(N.parse(f).values()) for _, e, n, _ in h.p if n == f); cnt = lambda fn: {n: {s: sum(bool(fn(w[n][s])) for w in out) for s in ("Li", "P")} for _, n in SIDES}      # noqa: E731
    r2n = lambda n, s: [w[n][s]["less_than_undoped_r2scan_meV"] for w in out if w[n][s]["less_than_undoped_r2scan_meV"] is not None]      # noqa: E731
    S = {"oxygen_share_positive": {m: cnt(lambda q: q["oxygen_share_meV"][m] > 0) for m in WAYS}, "less_than_undoped": {m: cnt(lambda q: q["less_than_undoped_meV"][m] > 0) for m in WAYS},
         "smaller_amounts": {str(x): {"oxygen_share_positive": cnt(lambda q: q["smaller_amounts"][str(x)]["oxygen_share_meV"] > 0), "less_than_undoped": cnt(lambda q: q["smaller_amounts"][str(x)]["less_than_undoped_meV"] > 0)} for x in PARTS[1:]},
         "sign_resolved_less_than_undoped": {"decrease": cnt(lambda q: q["less_than_undoped_meV"]["mixture_atom"] > 0 and q["sign_kept_less_than_undoped"] >= N.HOLD), "increase": cnt(lambda q: q["less_than_undoped_meV"]["mixture_atom"] < 0 and q["sign_kept_less_than_undoped"] >= N.HOLD),
                                             "not_resolved": {n: {s: [w["oxide"] for w in out if w[n][s]["sign_kept_less_than_undoped"] < N.HOLD] for s in ("Li", "P")} for _, n in SIDES}},
         "not_resolved_at_twice_the_error": {n: {s: [w["oxide"] for w in out if w[n][s]["sign_kept_at_twice_the_error"]["less_than_undoped"] < N.HOLD] for s in ("Li", "P")} for _, n in SIDES},
         "smallest_share_at_twice_the_error_that_keeps_the_oxygen_sign": min(w[n][s]["sign_kept_at_twice_the_error"]["oxygen_share"] for w in out for _, n in SIDES for s in ("Li", "P")),
         "oxygen_share_positive_at_potential": {s: [sum(bool(v > 0) for w in out for v in w["cathode"][s]["oxygen_share_at_potential_meV"].values()), sum(len(w["cathode"][s]["oxygen_share_at_potential_meV"]) for w in out)] for s in ("Li", "P")},
         "oxygen_share_positive_r2scan": {n: {s: [sum(bool(x > 0) for x in z), len(z)] for s in ("Li", "P") for z in [[w[n][s]["oxygen_share_r2scan_meV"] for w in out if w[n][s]["oxygen_share_r2scan_meV"] is not None]]} for _, n in SIDES},
         "reaction_of_one_cell": {t: {n: {"undoped": u, "change_when_one_S_becomes_O": {f: round(z.get(f, 0) - u.get(f, 0), 3) for f in sorted(set(u) | set(z)) if abs(z.get(f, 0) - u.get(f, 0)) > 2e-3}} for l, n in SIDES for u, z in [(per_cell(q, host, B[l], N.parse), per_cell(q, N.make(None, 0, 0, None, "O", 1), B[l], N.parse))]} for t, q in (("GGA_GGA+U", h), ("r2SCAN", r2))},
         "smallest_share_of_draws_that_keep_the_oxygen_sign": min(w[n][s]["sign_kept_oxygen_share"] for w in out for _, n in SIDES for s in ("Li", "P")),
         "less_than_undoped_r2scan": {n: {s: [sum(x > 0 for x in r2n(n, s)), len(r2n(n, s))] for s in ("Li", "P")} for _, n in SIDES},
         "spearman_between_the_two_sites": {n: round(float(spearmanr(*[[w[n][s]["less_than_undoped_meV"]["mixture_atom"] for w in out] for s in ("Li", "P")])[0]), 4) for _, n in SIDES},
         "oxygen_from_P_to_Li_eV_per_O": round(g("Li3PS4") / 4 + g("Li2O") - g("Li3PO4") / 4 - g("Li2S"), 4), "only_Li2S_to_Li2O_at_li_metal": [w["oxide"] for w in out if set(w["exchanged_at_li_metal"]) == {"Li2S", "Li2O"}],
         "the_metal_keeps_the_oxygen_at_li_metal": [w["oxide"] for w in out if abs(w["exchanged_at_li_metal"].get("Li2O", 0) - 3) > 0.05]}
    return {"schema": "cascade_neutral_checks/v2", "지위": "결과를 본 뒤에 더한 확인이다. 판정이 아니고 카드의 다섯 답 · 문턱 · 센 수를 바꾸지 않는다", "단위": "meV · 양수 = 덜 반응한다. 세는 법의 첫째 (mixture_atom) 가 재계산의 정의다", "draws": draws, "draws_at_twice_the_error": max(1, draws // 5), "draws_in_the_card": N.DRAWS, "phases_in_the_error_model_within_eV_of_the_hull": N.NEAR, "seed": N.SEED, "sigma_eV": N.SIGMA, "요약": S, "oxides": out}


def cmd_checks(a):
    sys.path.insert(0, os.path.join(ROOT, "tools", "cascade"))
    import neutral_recalc as N
    R = checks(N.snapshot(a.mp, "GGA_GGA+U"), N.snapshot(a.mp, "r2SCAN"), json.load(open(os.path.join(ROOT, N.ROSTER), encoding="utf-8"))["rows"], N, a.draws, a.jobs)
    body = json.dumps(R, ensure_ascii=False, indent=1) + "\n"; open(a.out, "w", encoding="utf-8").write(body); print(json.dumps(R["요약"], ensure_ascii=False, indent=1)); return 0


def write(a):
    R, K = load(a.raw); o, d = oxides(R), designs(R, K)
    for n, rows in (("oxides", o), ("designs", d)):
        open(f"{a.stem}_{n}.csv", "w", encoding="utf-8").write(text(rows)); print(f"  {a.stem}_{n}.csv · {len(rows)} 줄")
    figure(o, a.stem + "_shares.png"); print(f"  {a.stem}_shares.png")
    return 0


def check(a):
    R, K = load(a.raw); bad = []
    for n, rows in (("oxides", oxides(R)), ("designs", designs(R, K))):
        p = f"{a.stem}_{n}.csv"
        if not os.path.exists(p) or open(p, encoding="utf-8").read() != text(rows):
            bad.append(p)
    if a.mp:
        bad += onset(a)
    print("⛔ 원자료와 다르다: " + " · ".join(bad) if bad else f"✅ 표 {'셋이' if a.mp else '둘이'} 원자료와 같다")
    return 1 if bad else 0


def selftest():
    import tempfile
    bad = []

    def ck(ok, why):
        print(("  ✅ " if ok else "  ⛔ ") + why); bad.extend([] if ok else [why])
    side = lambda m, o: {"oxygen": o, "oxygen_hold": 1.0, "oxygen_hold_2x": 0.97, "metal": m, "oxygen_alone": 10.0, "design": m + o, "oxygen_r2scan": None, "site_P": 5.0, "site_Li": -5.0}      # noqa: E731
    pr = lambda s, m, t, k, seen: {"species": s, "metal": m, "site": t, "k": k, "seen": seen, "half": side(-3.0, 12.0), "li": side(4.0, 20.0), "volt": {"2.50": [3.0, 1.0], "2.75": None, "3.00": [-1.0, 0.5]},      # noqa: E731
                                   "oxygen_in": {"Li3PO4": 0.75, m + "O": 0.25}, "metal_in": {m + "S": 1.0}, "metal_in_no_oxygen": {m + "S": 1.0}}
    R = {"pairs": [pr("SiO2", "Si", "P", 2, False), pr("MgO", "Mg", "Li", 1, False), pr("CaO", "Ca", "Li", 1, True)],
         "designs": [{"species": "SrCl2", "formula": "x", "changed": True, "half": 1.0, "li": 2.0, "half_old": 3.0, "li_old": 4.0}, {"species": "CaO", "formula": "y", "changed": False, "half": 1.0, "li": 2.0}, {"species": "Li3N", "formula": "z", "changed": False, "half": 1.0, "li": 2.0}]}
    g = lambda G, p: {"group": G, "position": p, "pareto_layer": 1 if p else None}      # noqa: E731
    K = {"rows": {"SrCl2": g("A", 6), "CaO": g("A", 1), "Li3N": g("?", None)}, "moved": {"SrCl2": [2, 6, "A", "A"], "Li3N": [48, None, "B", "?"]}}
    o, d = oxides(R), designs(R, K)
    ck([r["oxide"] for r in o] == ["CaO", "MgO", "SiO2"] and o[0]["seen_before_the_card"] == 1, "산화물은 자리 · 산소 수 · 이름 순이고 이미 본 것에 표가 있다")
    ck(o[1]["oxygen_share_min_2.50_4.25V_meV_per_atom"] == -1.0 and o[1]["voltage_points_used"] == 2, "양극이 안 들어간 전압은 빼고 센다 (0 으로 채우지 않는다)")
    ck(o[1]["oxygen_in"] == "Li3PO4:0.75 + MgO:0.25", "산소가 가는 상과 몫")
    ck((o[1]["cathode_oxygen_share_meV_per_atom"], o[1]["cathode_metal_share_meV_per_atom"], o[1]["li_metal_oxygen_share_meV_per_atom"], o[1]["li_metal_metal_share_meV_per_atom"]) == (12.0, -3.0, 20.0, 4.0)
       and [r["n_oxygen"] for r in o] == [1, 1, 2] and (o[1]["cathode_metal_on_P_vs_host_meV_per_atom"], o[1]["cathode_metal_on_Li_vs_host_meV_per_atom"]) == (5.0, -5.0), "산소의 몫 · 금속의 몫 · 두 자리 · 산소 수가 제 열에 있다")
    ck([r["precursor"] for r in d] == ["CaO", "SrCl2", "Li3N"] and d[1]["position_november"] == 2 and d[0]["position_november"] == 1 and d[2]["position"] is None and d[2]["group_november"] == "B", "안 움직인 설계의 11 월 자리는 지금 자리와 같고 · 움직인 것은 11 월 것")
    ck(d[0]["cathode_vs_host_old_formula"] is None and text(d).splitlines()[1].count(",,") == 1, "조성이 안 바뀐 설계의 옛 값은 빈칸 (0 이 아니다)")
    with tempfile.TemporaryDirectory() as t:
        json.dump(R, open(os.path.join(t, "reading.json"), "w")); json.dump(K, open(os.path.join(t, "ranking.json"), "w"))
        a = argparse.Namespace(raw=t, stem=os.path.join(t, "x"), mp=None, cmd="check")
        ck(check(a) == 1, "표가 없으면 걸린다"); ck(write(a) == 0 and check(a) == 0 and os.path.getsize(a.stem + "_shares.png") > 20000, "쓰고 나면 같다 · 그림이 나온다")
        s = open(a.stem + "_oxides.csv").read(); open(a.stem + "_oxides.csv", "w").write(s.replace("12.0", "12.1", 1)); ck(check(a) == 1, "표의 숫자 하나를 손으로 고치면 걸린다")
    ck(sub("Al2O3") == "Al$_{2}$O$_{3}$", "아래첨자")
    # onset — 손으로 답을 아는 가짜 자료: Li2S (화학식당 −4.5 eV) 는 S 로 바로 가면 4.5/2 = 2.25 V, LiS4 (−3.0 eV) 를 거치면 (18 − 3)/7 = 2.142857 V 에서 시작한다
    sys.path.insert(0, os.path.join(ROOT, "tools", "cascade"))
    import neutral_recalc as N
    mk = lambda f, e: (N.parse(f), e / sum(N.parse(f).values()), f, 0.0)      # noqa: E731
    base = [mk("Li", 0), mk("S", 0), mk("O", 0), mk("M", 0), mk("Li2S", -4.5), mk("LiS4", -3.0), mk("Li2O", -6.0), mk("MS", -2.0), mk("MS2", -2.5), mk("MO", -9.0)]
    h = N.Hull(base); v, lo, up = start(h, N.parse("Li2S")); w = start(N.Hull([p for p in base if p[2] != "LiS4"]), N.parse("Li2S"))[0]
    ck(abs(v - 15 / 7) < 5e-5 and abs(w - 2.25) < 5e-5 and (lo, up) == ("Li2S", "LiS4"), "시작 전압이 손으로 낸 값과 같다 (LiS4 가 있을 때 · 없을 때) · 바로 아래와 위의 상")
    try:
        start(h, N.parse("LiS4"), hi=2.2); ck(False, "구간 안에서 안 시작하면 멈춘다")
    except ValueError:
        ck(True, "구간 안에서 안 시작하면 멈춘다")
    q = lambda n, k, f, an=None: {"name": n, "kind": k, "formula": f, "anion": an, "site": "Li"}      # noqa: E731
    T = onsets(h, [q("HOST", "host", "Li8S4"), q("MO", "design", "Li6MS3O", "O"), q("MO/metal", "metal_only", "Li6MS4", "O"), q("MO/P-site/oxide", "site_swap", "Li8MS4O", "O"), q("MO/P-site/metal", "site_swap", "Li8MS5"),
                   q("O1", "anion_only", "Li8S3O", "O"), q("Li2O", "design", "Li8S3O", "O"), q("MO/old", "old", "Li6MS3O2")], N)
    Z = onset_summary(T); one = -4.5 * -1 - 0.5                               # MS + Li2S → MS2 + 2 Li : (4.5 + 2.0 − 2.5)/2 = 2.0 V
    ck([r["composition"] for r in T] == ["HOST", "MO", "MO/metal", "MO/P-site/oxide", "MO/P-site/metal", "O1", "Li2O"] and T[2]["oxidation_onset_V_vs_Li"] == f"{one / 2:.4f}" and T[1]["oxidation_onset_V_vs_Li"] == "2.1429",
       "금속의 황화물이 먼저 산화하면 낮아지고 · 산소가 금속을 붙잡으면 호스트로 돌아온다 · 옛 조성은 뺀다")
    ck(Z["oxygen_share"]["changed_V"] == {"MO": 0.143} and Z["metal_share"]["changed_V"] == {"MO": -0.143} and (Z["designs_vs_host"]["same"], Z["designs_vs_host"]["n"], Z["oxygen_share"]["n"]) == (2, 2, 1), "금속이 없는 Li2O 는 짝에서 빠진다 · 산소의 몫 = 산화물 − 산소 없이 · 금속의 몫 = 산소 없이 − 호스트 (부호)")
    ck((Z["oxygen_share"]["higher"], Z["oxygen_share"]["lower"], Z["metal_share"]["lower"], Z["metal_share"]["higher"]) == (1, 0, 1, 0) and Z["oxygen_share_on_the_other_site"]["changed_V"] == {"MO/P-site": 0.143}
       and Z["oxygen_only"]["n"] == Z["oxygen_only"]["same"] == 1 and Z["host_V"] == 2.143, "오른 것 · 내린 것 · 다른 자리의 짝 · 산소만")
    ck(onset_summary(T, "oxidation_onset_without_LiS4_V_vs_Li")["host_V"] == 2.25, "LiS4 를 뺀 열은 따로 센다")
    # checks — 손으로 답을 아는 셋: MS + 2 Li → Li2S + M 은 화학식당 −4.5 + 2.0 = −2.5 eV · MO 는 Li 와 반응하지 않는다 (−6 > −9)
    A, L = N.parse("MS"), N.parse("Li"); near = lambda x, y: abs(x - y) < 1e-6      # noqa: E731
    ck(near(react_up(h, A, L)[0], -2.5 / 4) and near(react_up(h, A, L)[1], .5) and near(react_up(h, A, L)[0], h.react(A, L)[0]) and near(react_up(h, A, L, .1)[0], -2.7 / 4), "결정을 원자마다 0.1 eV 높이면 화학식당 0.2 eV 더 내놓는다 · 안 높이면 재계산의 정의와 같다")
    ck(near(react_all(h, A, L)[0], -1.25) and near(react_all(h, A, L)[1], 1.0) and near(react_all(h, N.parse("MO"), L)[0], 0.0) and near(react_all(h, A, N.parse("Li2O"))[0], -2.75) and near(react_all(h, A, N.parse("Li2O"))[1], 1.5), "전극이 넉넉할 때의 값과 쓰는 양 · 반응하지 않으면 0 · 전극의 에너지도 뺀다 (MS + Li2O → MO + Li2S = −5.5 eV)")
    h2 = N.Hull([mk("MS", -4.1) if p[2] == "MS" else p for p in base]); O_ = N.parse("MO")      # MS 의 반응이 혼합물 원자당 0.1 eV 인 자료 · 높인 MO 는 스스로 갈라지며 높인 만큼 내놓는다
    ck(abs(flip(h2, O_, A, L) - 100.0) < 1e-3 and flip(h, O_, A, L) is None and flip(h, A, O_, L) == 0.0, "부호가 뒤집히는 높이가 손으로 낸 100 meV 와 같다 · 0.5 eV 까지 안 뒤집히면 없다고 적는다 · 이미 더 반응하면 0")
    c2 = mixed(N.HOST, N.make("Zn", 2, 1, "Li", "O", 1), .1); ck(abs(N.charge(c2, "Zn", 2)) < 1e-9 and near(c2["Zn"], .1) and near(c2["S"], 19.9) and near(c2["Li"], 23.8) and mixed(N.HOST, N.make("Zn", 2, 1, "Li", "O", 1), 1.0) == {k: float(v) for k, v in N.make("Zn", 2, 1, "Li", "O", 1).items()}, "10 분의 1 만 섞은 조성도 전하가 맞는다")
    ck(kept(2.0, 1.0, [2, 2, 1, 2], [1, 1, 2, 1]) == .75 and kept(1.0, 2.0, [1, 1, 3, 1], [2, 2, 2, 2]) == .75 and kept(2.0, 1.0, [1, 2], [1, 1]) == .5 and kept(1.0, 1.0, [1], [2]) == 0.0, "부호가 남는 몫 · 차이가 0 이면 남는 부호가 없다")
    z = at_contact(h, N.parse("M2SO"), N.parse("M2S2"), L, 1); ck(near(z["energy_per_O_eV"], 2.5) and z["atoms_in_the_mixture"] == [8.0, 6.0] and z["electrode_formula_units"] == [4.0, 2.0], "MS 둘 가운데 하나가 MO 가 되면 Li 둘을 덜 쓰고 2.5 eV 를 덜 내놓는다")
    ck(per_cell(h, N.parse("M2SO"), L, N.parse) == {"electrode": 2.0, "Li2S": 1.0, "M": 1.0, "MO": 1.0}, "셀 하나의 산물은 화학식 수로 센다")
    K2 = N.parse("Li2O"); z = at_contact(h, N.parse("M2SO"), N.parse("M2S2"), K2, 2); ck(near(z["energy_per_O_eV"], 2.75) and z["atoms_in_the_mixture"] == [10.0, 7.0] and z["electrode_formula_units"] == [2.0, 1.0] and per_cell(h, N.parse("M2SO"), K2, N.parse) == {"electrode": 1.0, "Li2S": 1.0, "MO": 2.0}, "전극이 여러 원자여도 화학식 수로 세고 · 바꾼 황의 수로 나눈다 (MS + Li2O → MO + Li2S = −5.5 eV)")
    ck(exchange([("A", 4.0), ("B", 1.0)], [("A", 2.0), ("B", 1.0), ("C", 2.0)], 2) == {"A": -1.0, "C": 1.0}, "바뀐 상만 · 바꾼 황 하나마다")
    print(f"neutral_report 셀프테스트: {'✅ PASS' if not bad else '⛔ ' + str(len(bad)) + ' 건 실패'}")
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0]); ap.add_argument("--selftest", action="store_true"); s = ap.add_subparsers(dest="cmd")
    for n in ("write", "check"):
        p = s.add_parser(n); p.add_argument("--raw", required=True); p.add_argument("--stem", required=True)
        if n == "check":
            p.add_argument("--mp", help="주면 onset 표도 다시 내서 견준다 (약 1 분)")
    p = s.add_parser("onset"); p.add_argument("--mp", required=True); p.add_argument("--stem", required=True)
    p = s.add_parser("checks"); p.add_argument("--mp", required=True); p.add_argument("--out", required=True); p.add_argument("--draws", type=int, default=1000); p.add_argument("--jobs", type=int, default=1)
    a = ap.parse_args()
    return selftest() if a.selftest else write(a) if a.cmd == "write" else check(a) if a.cmd == "check" else onset(a) if a.cmd == "onset" else cmd_checks(a) if a.cmd == "checks" else ap.print_help() or 2


if __name__ == "__main__":
    sys.exit(main())
