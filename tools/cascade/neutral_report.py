#!/usr/bin/env python3
"""neutral_report.py — 전하를 맞춘 재계산 (neutral_recalc.py · neutral_rerank.py) 의 결과를 표 둘과 그림 하나로 옮긴다. 셈은 하지 않는다.

  write  --raw DIR --stem db/properties/<이름>   → <이름>_oxides.csv (산화물 36) · <이름>_designs.csv (설계 91) · <이름>_shares.png (산소의 몫과 금속의 몫)
  check  --raw DIR --stem …                      → 표가 원자료와 글자까지 같은가 (손으로 고쳤으면 걸린다)
  --selftest
표는 Origin 에 그대로 넣는 CSV 다 (열 이름에 단위). 에너지는 모두 meV/atom 이고 양수 = 덜 반응한다. '자리' 는 호스트의 어느 원자를 줄이는지의 셈이다.

⛔ 못 하는 것: 판정 · 순위를 새로 내지 않는다 (reading.json · ranking.json 의 값만 옮긴다) · 반응 에너지의 절대값을 싣지 않는다 (호스트와의 차이만) · 오차 막대를 그리지 않는다 (오차 띠는 부호가 서는지로만 쓴다).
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
    print("⛔ 원자료와 다르다: " + " · ".join(bad) if bad else "✅ 표 둘이 원자료와 같다")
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
        a = argparse.Namespace(raw=t, stem=os.path.join(t, "x"))
        ck(check(a) == 1, "표가 없으면 걸린다"); ck(write(a) == 0 and check(a) == 0 and os.path.getsize(a.stem + "_shares.png") > 20000, "쓰고 나면 같다 · 그림이 나온다")
        s = open(a.stem + "_oxides.csv").read(); open(a.stem + "_oxides.csv", "w").write(s.replace("12.0", "12.1", 1)); ck(check(a) == 1, "표의 숫자 하나를 손으로 고치면 걸린다")
    ck(sub("Al2O3") == "Al$_{2}$O$_{3}$", "아래첨자")
    print(f"neutral_report 셀프테스트: {'✅ PASS' if not bad else '⛔ ' + str(len(bad)) + ' 건 실패'}")
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0]); ap.add_argument("--selftest", action="store_true"); s = ap.add_subparsers(dest="cmd")
    for n in ("write", "check"):
        p = s.add_parser(n); p.add_argument("--raw", required=True); p.add_argument("--stem", required=True)
    a = ap.parse_args()
    return selftest() if a.selftest else write(a) if a.cmd == "write" else check(a) if a.cmd == "check" else ap.print_help() or 2


if __name__ == "__main__":
    sys.exit(main())
