#!/usr/bin/env python3
"""fig_b2o3_bo_placement_dos.py — B₂O₃ 의 O 자리 세 가족에서 하나씩 고른 대표 구조의 띠틈과 DOS/PDOS (카드 개정 7 · 12 단계). 그림 한 장 + 그린 그대로의 Origin CSV.

  python3 tools/electronic/standard_dos/b2o3/fig_b2o3_bo_placement_dos.py [--out <…png>] [--csv <…csv>]
  python3 tools/electronic/standard_dos/b2o3/fig_b2o3_bo_placement_dos.py --selftest

읽는 것: db/raw/b2o3_bo_es_read_2026_12_28 (es_gap.json · es_dos_pdos_origin.csv — 원소별 PDOS · −8..0 eV) · db/raw/b2o3_bo_relax2_es_2026_12_27/s12_es/es/<잡>/<잡>.pdos_tot (전체 DOS · 띠틈 위까지)
왼쪽 = 전체 DOS (회색) 와 S · Cl · Li · P, 오른쪽 = O 와 B 만 (눈금이 일곱 배쯤 작다). 노란 띠 = fixed-occupation nscf 고유값의 띠틈 — 곡선에서 읽지 않는다.
⛔ 못 하는 것: 구조끼리 VBM 을 맞추지 않는다 (칸마다 자기 VBM = 0 이라 가로 자리는 서로 견주지 못한다) · 띠틈 위의 원소별 PDOS 는 그리지 않는다 (저장소에 없다) ·
가족 전체를 말하지 않는다 (가족마다 구조 하나) · 전체 DOS 는 VBM 위 6.4 eV 까지만 다 들어 있다 (nbnd 388).
"""
import csv
import json
import sys
import tempfile
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[4]
READ, RAW = REPO / "db/raw/b2o3_bo_es_read_2026_12_28", REPO / "db/raw/b2o3_bo_relax2_es_2026_12_27/s12_es/es"
OUT, CSV = REPO / "docs/figures/standard_dos/b2o3_bo_placement_dos_pdos.png", REPO / "db/properties/b2o3_bo_placement_dos_pdos_2026_12_28.csv"
FAM = [("F_B", "O on B"), ("F_P", "O on P"), ("F_free", "O on free S sites (no B or P neighbor)")]
EL, TOP = ("Li", "P", "S", "Cl", "B", "O"), 6.0


def load(read=READ, raw=RAW):
    """(에너지 격자, {가족: {"gap": …, "total": …, 원소: … (0 eV 위는 nan)}}) — 두 원자료가 서로 맞지 않으면 멈춘다."""
    G = {r["family"]: r for r in json.loads((read / "es_gap.json").read_text(encoding="utf-8"))["rows"]}
    with open(read / "es_dos_pdos_origin.csv", encoding="utf-8") as f:
        T = list(csv.DictReader(x for x in f if not x.startswith("#")))
    e = np.array([float(r["E_minus_VBM_eV"]) for r in T]); g = np.round(np.arange(-8, TOP + 0.005, 0.01), 2); D = {}
    if not (len(e) == 801 and e[0] == -8 and e[-1] == 0):
        raise SystemExit("⛔ PDOS 표의 격자가 −8..0 eV · 0.01 eV 가 아니다")
    for k, _ in FAM:
        r = G[k]; t = np.loadtxt(raw / r["job"] / f"{r['job']}.pdos_tot", comments="#"); tot = np.interp(g, t[:, 0] - r["VBM_eV"], t[:, 1])
        col = lambda x: np.array([float(q[f"{k}_{x}_states_per_eV"]) for q in T])
        if np.abs(tot[:801] - col("total_DOS")).max() > 0.02 or abs(r["CBM_eV"] - r["VBM_eV"] - r["gap_eV"]) > 1e-6:
            raise SystemExit(f"⛔ {k}: 판독 표와 원자료 (pdos_tot) 가 다르다")
        D[k] = {"gap": r["gap_eV"], "total": tot, **{x: np.concatenate([col(x + "_PDOS"), np.full(len(g) - 801, np.nan)]) for x in EL}}
    return g, D


def write_csv(p, g, D):
    with open(p, "w", encoding="utf-8", newline="") as f:
        f.write("# B2O3-doped LPSCl1.6, one relaxed structure per O placement (stage 12, card amendment 7). PBE, QE 7.4.1, 52/520 Ry, Gaussian 0.05 eV; energies relative to each structure's own VBM. Element PDOS exist only at or below 0 eV.\n")
        f.write("# gaps = fixed-occupation nscf eigenvalues, not read off these curves: " + "; ".join(f"{k} {D[k]['gap']:.4f} eV" for k, _ in FAM) + "\n")
        w = csv.writer(f); w.writerow(["E_minus_VBM_eV", *(f"{k}_{x}_states_per_eV" for k, _ in FAM for x in ("total_DOS", *(y + "_PDOS" for y in EL)))])
        for i, x in enumerate(g):
            w.writerow([f"{x:.2f}", *("" if np.isnan(v) else f"{v:.4g}" for k, _ in FAM for v in (D[k][y][i] for y in ("total", *EL)))])


def draw(p, g, D):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    sys.path.insert(0, str(REPO / "tools/figures")); from house_style import ELEM, GAPBAND, GAPLINE, GAPTEXT, INK, MUT
    fig, A = plt.subplots(3, 2, figsize=(11.6, 8.6), sharex="col", gridspec_kw={"width_ratios": [1.75, 1], "hspace": 0.34, "wspace": 0.17}); fig.subplots_adjust(left=0.065, right=0.985, top=0.905, bottom=0.115)
    for (k, name), (a, b) in zip(FAM, A):
        d = D[k]; a.fill_between(g, d["total"], color="#e5e7eb", lw=0); a.plot(g, d["total"], color="#9ca3af", lw=0.8)
        for x in ("S", "Cl", "Li", "P"):
            a.plot(g, d[x], color=ELEM[x], lw=1.5)
        a.axvspan(0, d["gap"], color=GAPBAND, zorder=0); [a.axvline(x, color=GAPLINE, ls="--", lw=1.2) for x in (0, d["gap"])]
        dg = d["gap"] - D["F_B"]["gap"]; a.text(d["gap"] / 2, 118, f"{d['gap']:.4f} eV", ha="center", va="bottom", fontsize=11.5, color=GAPTEXT, fontweight="bold")
        a.text(d["gap"] / 2, 114, "gap" if k == "F_B" else f"{dg:+.3f} eV".replace("-", "−") + "\nvs O on B", ha="center", va="top", fontsize=9, color=GAPTEXT)
        a.set(xlim=(-8, TOP), ylim=(0, 160), yticks=[0, 50, 100, 150]); a.set_ylabel("DOS (states/eV)", fontsize=10.5, color=INK); a.set_title(name, loc="left", fontsize=12, color=INK, fontweight="bold")
        for x in ("O", "B"):
            b.fill_between(g[:801], d[x][:801], color=ELEM[x], alpha=0.12, lw=0); b.plot(g[:801], d[x][:801], color=ELEM[x], lw=2.0 if x == "O" else 1.6)
        b.axvline(0, color=GAPLINE, ls="--", lw=1.2); b.set(xlim=(-8, 0.35), ylim=(0, 20), yticks=[0, 5, 10, 15, 20])
        k == "F_B" and b.set_title("O and B only (smaller scale)", loc="left", fontsize=10.5, color=MUT)
        for x in (a, b):
            [x.spines[s].set_visible(False) for s in ("top", "right")]; x.tick_params(colors=MUT, labelsize=9.5, labelbottom=True)
    H = lambda q: [plt.Line2D([], [], color=c, lw=3, label=x) for x, c in q]
    A[0, 0].legend(handles=H([("total", "#c7ccd4"), *((x, ELEM[x]) for x in ("S", "Cl", "Li", "P"))]), loc="upper right", frameon=False, fontsize=9.5, labelcolor=INK)
    A[0, 1].legend(handles=H([(x, ELEM[x]) for x in ("O", "B")]), loc="upper left", frameon=False, fontsize=9.5, labelcolor=INK, ncol=2)
    [x.set_xlabel("E − E$_{VBM}$ (eV)", fontsize=11, color=INK) for x in A[2]]
    fig.suptitle("B$_2$O$_3$-doped LPSCl$_{1.6}$: band gap and DOS for three O placements", x=0.065, y=0.985, ha="left", fontsize=13.5, color=INK)
    fig.text(0.065, 0.018, "PBE. Gaps are fixed-occupation nscf eigenvalues, not read off the curves. One relaxed structure per placement; each panel has its own VBM at zero.\n"
             "Curves use a 0.05 eV Gaussian. Element-resolved curves stop at the VBM.", fontsize=8.8, color=MUT, va="bottom")
    p.parent.mkdir(parents=True, exist_ok=True); fig.savefig(p, dpi=300); plt.close(fig)


def selftest():
    import shutil
    bad = []; ok = lambda c, m: (print(("  ⭕ " if c else "  ⛔ ") + m), c or bad.append(m)); g, D = load()
    ok([round(D[k]["gap"], 4) for k, _ in FAM] == [1.9936, 2.2715, 1.9635], "띠틈 셋 = 판독 (nscf 고유값)")
    ok(all(D[k]["total"][(g > 0.35) & (g < D[k]["gap"] - 0.35)].max() < 0.05 for k, _ in FAM), "띠틈 안은 비어 있다 (퍼짐 0.05 eV 의 꼬리 밖)")
    ok(all(np.isnan(D[k][x][801:]).all() and not np.isnan(D[k][x][:801]).any() for k, _ in FAM for x in EL), "원소별 PDOS 는 0 eV 까지만 있다 (없는 값을 0 으로 채우지 않는다)")
    with tempfile.TemporaryDirectory() as T:
        T = Path(T); shutil.copytree(READ, T / "r"); p = T / "r/es_gap.json"; t = p.read_text(encoding="utf-8")

        def stops(label):
            try:
                load(T / "r"); ok(False, "⛔음성: " + label)
            except SystemExit:
                ok(True, "⛔음성: " + label)
        p.write_text(t.replace('"VBM_eV": 2.386', '"VBM_eV": 2.486'), encoding="utf-8"); stops("VBM 이 다른 판독이면 멈춘다"); p.write_text(t, encoding="utf-8")
        q = T / "r/es_dos_pdos_origin.csv"; s = q.read_text(encoding="utf-8").split("\n"); q.write_text("\n".join(s[:-3]) + "\n", encoding="utf-8"); stops("표가 잘려 있으면 멈춘다")
        c = T / "o.csv"; write_csv(c, g, D); r = [x.split(",") for x in c.read_text(encoding="utf-8").split("\n") if x and x[0] != "#"]
        ok(len(r) == len(g) + 1 and len(r[0]) == 22 and r[-1][2] == "" and r[-1][1] != "" and all(r[1 + i][0] == f"{g[i]:.2f}" for i in (0, 800, 1400)), "CSV: 열 22 · 0 eV 위의 원소별 칸은 비어 있다")
    print("selftest", "⭕" if not bad else f"⛔ {len(bad)}"); return bool(bad)


if __name__ == "__main__":
    A_ = sys.argv[1:]
    if "--selftest" in A_:
        sys.exit(selftest())
    opt = lambda k, d: Path(A_[A_.index(k) + 1]) if k in A_ else d
    g_, D_ = load(); write_csv(opt("--csv", CSV), g_, D_); draw(opt("--out", OUT), g_, D_); print("→", opt("--out", OUT).name, "·", opt("--csv", CSV).name)
