#!/usr/bin/env python3
"""Figure of the powder measurement request: the r = 0.10 row of the pre-calibration map (one seed, description only).

DEVELOPMENT_DATA_ONLY PRECAL_MAP NOT_A_VERDICT.  Numbers are read from the readout files, none is typed here."""
import csv, json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]
r = json.loads((ROOT / "docs/data/mixer_d3_r1b3_readout_436522_20261223/out/readout.json").read_text(encoding="utf-8"))
b1 = json.loads((ROOT / "docs/reviews/mixer_b1_pair_return_20261122/readback.json").read_text(encoding="utf-8"))
b2 = json.loads((ROOT / "docs/reviews/mixer_b2_pair_return_20261124/b2_u_c_contacts.json").read_text(encoding="utf-8"))
main = r["indicators"]["main"]
PAN = [("se_attached_any_frac", "NCM에 닿은 SE (%)", 25, 5), ("se_frac_in_clusters", "덩어리에 든 SE (%)", 100, 25)]
BO = ["0.2배", "21배", "212배"]
rows = []
for k, _, _, _ in PAN:
    u = [b1["arms"]["U"]["contact"][k]["bin1_mean"], b2["metrics"][k]["B2_U"]["mean"], main[k]["U"]["bin1_mean"]]
    c = [b1["arms"]["C"]["contact"][k]["bin1_mean"], b2["metrics"][k]["B2_C"]["mean"], main[k]["C"]["bin1_mean"]]
    rows.append((k, [100 * x for x in u], [100 * x for x in c], 100 * main[k]["N0"]["bin1_mean"]))
for f in Path("/usr/share/fonts/truetype/nanum").glob("Nanum*Gothic.ttf"): fm.fontManager.addfont(str(f))
have = {f.name for f in fm.fontManager.ttflist}
if not have & {"Malgun Gothic", "NanumBarunGothic", "NanumGothic"}: raise SystemExit("no Korean font: the figure would come out broken")
plt.rcParams["font.family"] = [f for f in ("Malgun Gothic", "NanumBarunGothic", "NanumGothic") if f in have] + ["DejaVu Sans"]
plt.rcParams.update({"axes.unicode_minus": False, "svg.fonttype": "none", "axes.linewidth": 1.6})
INK, SOFT, U, C = "#191919", "#666666", "#257de0", "#f47230"
fig, ax = plt.subplots(1, 2, figsize=(24 / 2.54, 10.6 / 2.54))
for a, (k, lab, top, step), (_, u, c, n0) in zip(ax, PAN, rows):
    w = 0.34
    for i in range(3):
        a.bar(i - w / 2 - 0.015, u[i], w, color=U, label="NCM 표면 에너지 = SE의 1/10 (비코팅을 가정)" if i == 0 else None)
        a.bar(i + w / 2 + 0.015, c[i], w, color=C, label="SE와 같음 (코팅을 가정)" if i == 0 else None)
    for i in (1, 2):
        for x, v in ((i - w / 2 - 0.015, u[i]), (i + w / 2 + 0.015, c[i])):
            a.text(x, v + top * 0.015, "%.1f" % v, ha="center", va="bottom", fontsize=12, color=INK)
    a.text(0, max(u[0], c[0]) + top * 0.02, "가르지 못함", ha="center", va="bottom", fontsize=13, color=SOFT)
    a.axhline(n0, color=SOFT, lw=1.4, ls=(0, (4, 3)), zorder=0, label="당기는 힘 없음" if a is ax[0] else None)
    a.set_xticks(range(3)); a.set_xticklabels(BO); a.set_ylim(0, top * 1.12); a.set_yticks([i * step for i in range(int(top / step) + 1)]); a.set_xlim(-0.55, 2.55)
    a.set_ylabel(lab, fontsize=16, color=INK); a.tick_params(labelsize=15, colors=INK, width=1.6, length=5); a.tick_params(axis="x", length=0)
    for s in ("top", "right"): a.spines[s].set_visible(False)
fig.supxlabel("계산에서 정한 SE–SE 힘 ÷ 모형 SE 입자 무게", fontsize=15, color=INK, y=0.02)
fig.text(0.5, 0.895, "보정 전 개발 계산 · 조건마다 한 번 · 두 번째 바퀴 평균", ha="center", va="top", fontsize=11.5, color=SOFT)
h, l = ax[0].get_legend_handles_labels()
fig.legend(h, l, loc="upper center", ncol=3, frameon=False, fontsize=12.5, bbox_to_anchor=(0.5, 1.0), columnspacing=1.4, handlelength=1.4)
fig.subplots_adjust(left=0.085, right=0.99, top=0.82, bottom=0.175, wspace=0.26)
fig.savefig(HERE / "fig_request.svg"); fig.savefig(HERE / "fig_request.png", dpi=220)
with open(HERE / "fig_request.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(["indicator", "se_se_force_over_weight", "weak_ncm_percent", "equal_ncm_percent", "no_attraction_percent"])
    for k, u, c, n0 in rows:
        for b, x, y in zip((0.21244, 21.244, 212.44), u, c): w.writerow([k, b, "%.4f" % x, "%.4f" % y, "%.4f" % n0])
print(plt.rcParams["font.family"][0])
