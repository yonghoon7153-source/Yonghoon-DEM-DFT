#!/usr/bin/env python3
"""agy (⚑보조) GY 회신 재현 — 저장소의 카드 · 도구 · 기록만 읽어 따로 셈한다. 리뷰어의 스크립트는 쓰지 않는다.

UMA · DFT 0 건. P0-1 의 금 판은 EMT 장난감으로 도구의 코드 길만 시험한 것이고 물질에 대한 값이 아니다.
P0-7 의 분산 항은 simple-dftd3 (dftd3 1.6.0) 가 있으면 셈하고, 없으면 '건너뜀' 으로 적는다.
쓰는 법: OPENBLAS_NUM_THREADS=1 python3 agy_repro.py <저장소 뿌리> [나갈 json]
못 하는 것: 맞닿은 모형의 실제 E_f · 장벽은 모른다. 원 논문 그림 판독은 README_agy.md 에 따로 적었다.
"""
import argparse, contextlib, copy, importlib.util, inspect, io, itertools, json, math, os, sys, tempfile
from pathlib import Path

import numpy as np

ROOT = Path(sys.argv[1]).resolve()
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).with_suffix(".json")
R = {}


def load(rel, name):
    sp = importlib.util.spec_from_file_location(name, ROOT / rel)
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


def item(key, ok, **kw):
    R[key] = {"리뷰어_말이_재현되나": ok, **kw}
    print("%-34s %s" % (key, ok))


def jload(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


cc = load("db/inputs/agc_li_diffusion_2026_12_23/cells_check.py", "cc")
ad = load("tools/neb_diffusion/adatom_diffusion.py", "ad")
import design, match as mt  # noqa: E402  (cells_check 가 길을 넣어 둔다)

CARD_P = "db/properties/agc_li_diffusion_estimand_2026_12_23.json"
card, cells = jload(CARD_P), jload("db/inputs/agc_li_diffusion_2026_12_23/cells_check.json")
KT = cc.KB * cc.T0


# ── P0-1 도구 ─────────────────────────────────────────────────────────────
def p01():
    from ase import Atoms
    from ase.build import fcc100
    from ase.calculators.emt import EMT
    from ase.io import read, write
    from ase.mep import NEB
    from ase.optimize import BFGS
    ad.make_predictor, ad.calc_from = (lambda *a, **k: None), (lambda *a, **k: EMT())
    base = dict(model="emt", device="cpu", task="toy", freeze_frac=0.5, fmax=0.01, max_steps=300, rigid=False, mu_ref_ev=None,
                adatom="Au", height=2.0, cluster_tol=0.6, hop_cutoff=4.0, images=7, constrain_z=False, spring_k=0.1,
                optimizer="bfgs", steps1=200, steps2=200, valley_tol=0.02)
    out = {"장난감": "EMT 금(100) 2×2×4 + 금 하나 — 코드 길 시험"}
    with tempfile.TemporaryDirectory() as td, contextlib.redirect_stdout(io.StringIO()):
        def run(size, grid):
            d = Path(td) / ("%d%d" % size[:2])
            d.mkdir()
            write(d / "s.xyz", fcc100("Au", size, vacuum=8.0, periodic=True))
            a = argparse.Namespace(slab=str(d / "s.xyz"), out=str(d), grid=grid, **base)
            ad.stage_relax(a)
            ad.stage_sites(a)
            return d, a, json.loads((d / "sites.json").read_text())
        d, a, s = run((2, 2, 4), 2)
        def relax(n):
            x = read(d / ("site_%d.xyz" % n))
            x.calc = EMT()
            e = x.get_potential_energy()
            BFGS(x, logfile=None).run(fmax=0.01, steps=300)
            return e, x
        e_file, full0 = relax(0)
        hop = min((h for h in s["hop_pairs"] if 0 in (h["a"], h["b"])), key=lambda h: h["dist_A"])
        a.site_a, a.site_b = hop["a"], hop["b"]
        ad.stage_neb(a)
        got = json.loads((d / ("neb_result_%d_%d.json" % (a.site_a, a.site_b))).read_text())
        ends = [relax(a.site_a)[1], relax(a.site_b)[1]]
        im = [ends[0].copy() for _ in range(6)] + [ends[1].copy()]
        for x in im:
            x.calc = EMT()
        nb = NEB(im, k=0.1, method="improvedtangent")
        nb.interpolate(mic=True)
        BFGS(nb, logfile=None).run(fmax=0.02, steps=300)
        nb.climb = True
        BFGS(nb, logfile=None).run(fmax=0.02, steps=300)
        e = [x.get_potential_energy() for x in im]
        out["다시_지은_끝점이_이완된_값보다_높은_만큼_eV"] = round(e_file - s["sites"][0]["E_eV"], 3)
        out["도구가_준_장벽_eV"], out["끝점까지_이완한_장벽_eV"] = round(got["barrier_fwd_eV"], 3), round(max(e) - e[0], 3)
        out["도구의_골짜기_경고"] = got["valley_detected"]
        d1, a1, s1 = run((1, 1, 4), 2)
        out["자리_하나인_셀의_홉_수"] = [len(s1["sites"]), len(s1["hop_pairs"])]
    cell = np.diag([8.6, 8.6, 30.0])
    out["높이만_2.7_Å_다른_두_점의_묶기_거리_Å"] = round(float(ad.pbc_xy_dist([1, 1, 10.0], [1.05, 1.05, 12.7], cell)), 3)
    src = inspect.getsource(ad)
    out["수렴_여부를_읽는_곳"] = sum(1 for ln in src.splitlines() if "opt.run(" in ln and "=" in ln.split("opt.run(")[0])
    item("P0-1 도구", True, **out, 카드가_이미_늘리겠다고_적은_것=[k for k in ("D3", "빈자리", "이어지는 높이") if k in json.dumps(card, ensure_ascii=False)])


# ── P0-2 메모리 ───────────────────────────────────────────────────────────
def p02():
    for k, v in {"B": 3, "N": 5}.items():
        design.ZV[k] = v
        design.NH[k] = 8
        design.US.add(k)
    vol = math.sqrt(3) / 2 * (4 * 2.466) ** 2 * 28.0
    def g(c, wfc=52.0, rho=520.0):
        """design.mem_GB 와 같은 식 — 파동함수 · 밀도 컷오프만 따로 받는다."""
        ngm, npw = 1351.0 * vol * (rho / 520) ** 1.5, 42.7 * vol * (wfc / 52) ** 1.5
        nel = sum(design.ZV[e] * n for e, n in c.items())
        nb, nbeta = int(max(0.6 * nel, nel / 2 + 4)), sum(design.NH[e] * n for e, n in c.items())
        dense = max(design.NH[e] * (design.NH[e] + 1) // 2 + n for e, n in c.items() if e in design.US)
        return round(16.0 * (ngm * (dense + 137) + npw * (nbeta + nb)) / 1e9 * 1.15 * 1.15, 1), dense
    hbn = {"C": 64, "B": 32, "N": 32, "Li": 1}
    (card_ref, d1), (real52, d2), (real60, _) = g({"C": 128, "Li": 1}), g(hbn), g(hbn, 60.0, 480.0)
    assert card_ref == design.mem_GB({"C": 128, "Li": 1}, vol)["gpu_gabia_GB"] == cells["memory_reference"]["gpu_est_GB_at_52_520"]
    big = {c["cell"]: c["gpu_est_GB"] for c in cells["dft_cells"] if c["gpu_est_GB"] > real52}
    h0 = 7.4 + 2.5 + 11 * 0.95 + 15
    grow = lambda gap, dz, vac=15: round(max(cells["dft_cells"], key=lambda c: c["gpu_est_GB"])["gpu_est_GB"] * (7.4 + gap + 11 * dz + vac) / h0, 1)
    item("P0-2 메모리 기준", "숫자는 맞다", 카드_기준_GB=card_ref, 원소_하나로_뭉친_항=[d1, d2], 실제로_돈_셀_52_520_GB=real52, 실제로_돈_셀_60_480_GB=real60, 그_위에_있는_셀=big,
         틈과_층이_벌어지면_GB=[grow(3.5, 0.972), grow(4.0, 1.025)], 같은_경우_진공을_12_Å_로_줄이면_GB=[grow(3.5, 0.972, 12), grow(4.0, 1.025, 12)],
         카드에_프로브가_있나="메모리 프로브" in json.dumps(card, ensure_ascii=False))


# ── P0-3 면 수 ───────────────────────────────────────────────────────────
def p03():
    out = {}
    for ph, a, seq in (("Li3Ag", 3.202, ["Ag", "Li", "Li", "Li"]), ("LiAg", 3.17, ["Ag", "Li"])):
        n = max(5, int(round(9.0 / cc.plane(ph, a, "111")[2])) + 1)
        comp = lambda k: sorted({tuple(sum(seq[(s + i) % len(seq)] == e for i in range(k)) for e in ("Li", "Ag")) for s in range(len(seq))})
        ends = lambda k: sorted({(seq[s % len(seq)], seq[(s + k - 1) % len(seq)]) for s in range(len(seq))})
        out[ph] = {"UMA_면_수": n, "반복": len(seq), "UMA_Li_Ag_수": comp(n), "UMA_두_끝": ends(n), "DFT_12면_Li_Ag_수": comp(12), "DFT_두_끝": ends(12)}
    item("P0-3 면 수와 종단", "반만", **out, 면적_변화_pct=[round(100 * ((1 - x / 100) ** 2 - 1), 2) for x in (5.04, 4.08)])


# ── P0-4 셀 모양 ─────────────────────────────────────────────────────────
def true_aspect(v1, v2):
    v1, v2 = np.array(v1, float), np.array(v2, float)
    while True:
        if v1 @ v1 > v2 @ v2:
            v1, v2 = v2, v1
        w = v2 - round((v1 @ v2) / (v1 @ v1)) * v1
        if w @ w > v2 @ v2 - 1e-9:            # 더 짧아지지 않으면 끝 (육방 격자의 동률에서 맴돌지 않게)
            return float(np.linalg.norm(v2) / np.linalg.norm(v1))
        v2 = w


def p04():
    hexc, res, small = cc.hexl(cc.A_LIC6), {}, {}
    for nm, ph, a, f in (("LiC6|Li3Ag(110)", "Li3Ag", 3.202, "110"), ("LiC6|Li3Ag(111)", "Li3Ag", 3.202, "111"), ("LiC12|LiAg(110)", "LiAg", 3.17, "110"),
                         ("LiC12|LiAg(111)", "LiAg", 3.17, "111"), ("LiC6|Li(110)", "Li", 3.43, "110"), ("LiC6|Li(111)", "Li", 3.43, "111")):
        lat, per, dz = cc.plane(ph, a, f)
        npl = max(5, int(round(9.0 / dz)) + 1)
        rows = [dict(area=round(float(r["area_A2"]), 1), eps=round(float(r["max_eps_pct"]), 2), asp=round(true_aspect(*r["V_A"]), 2),
                     atoms=int(r["nP"] * 20 + r["nLi_per_layer"] * per * npl)) for r in cc.match(hexc, lat, NP=20, NL=60, max_eps=0.03, max_area=0.09, max_aspect=2.6) if r["area_A2"] <= 330]
        res[nm] = {"카드_셀": [{**c, "긴변_짧은변": min((q["asp"] for q in rows if q["area"] == c["area_A2"] and q["eps"] == c["strain_pct"]), default=None)} for c in cells["contact_cells_uma"][nm]],
                   "모양_2.6_을_지킨_변형_최소": min((q for q in rows if q["asp"] <= 2.6), key=lambda q: (q["eps"], q["atoms"]), default=None)}
        if f == "110":
            c2 = [dict(area=round(float(r["area_A2"]), 1), eps=round(float(r["max_eps_pct"]), 2), asp=round(true_aspect(*r["V_A"]), 2), nP=int(r["nP"]), nL=int(r["nLi_per_layer"]))
                  for r in cc.match(hexc, lat, NP=8, NL=40, max_eps=0.06, max_area=0.12, max_aspect=2.6)]
            c2 = [q for q in c2 if q["asp"] <= 2.6 and q["area"] <= 130]
            small[nm] = min(c2, key=lambda q: (q["area"], q["eps"]), default=None)
    q, w = small["LiC6|Li(110)"], small["LiC12|LiAg(110)"]
    m = design.mem_GB({"C": 18 * q["nP"], "Li": 2 * q["nP"] + 5 * q["nL"] + 1}, q["area"] * (7.4 + 2.5 + 4 * 3.43 / math.sqrt(2) + 15))
    m2 = design.mem_GB({"C": 18 * w["nP"], "Li": w["nP"] + 5 * w["nL"] + 1, "Ag": 5 * w["nL"]}, w["area"] * (7.06 + 2.5 + 4 * 3.17 / math.sqrt(2) + 15))
    keep, mt.hnf2 = mt.hnf2, cc.sublattices
    try:
        big = sum(true_aspect(V[:, 0], V[:, 1]) > 2.6 for _, _, V in mt.reduced_supercells(hexc, 60, 2.6))
    finally:
        mt.hnf2 = keep
    item("P0-4 셀 모양과 작은 (110) 셀", True, 셀=res, 변형_6퍼센트_안의_가장_작은_110_셀=small, 작은_110_셀의_메모리={"LiC6|Li(110)": [m["nat"], m["gpu_gabia_GB"]], "LiC12|LiAg(110)": [m2["nat"], m2["gpu_gabia_GB"]]}, 육방_지수_60_까지_검사를_빠져나가는_셀=big)


# ── P0-5 이어짐 ──────────────────────────────────────────────────────────
def perc(edges, n):
    """edges = (에너지, i, j, (wx, wy)) → 한 덩어리 안 닫힌 길의 병진이 독립 1 · 2 개가 되는 높이."""
    par, off, loops, hit = list(range(n)), [np.zeros(2, int) for _ in range(n)], {i: [] for i in range(n)}, {}
    def find(i):
        o = np.zeros(2, int)
        while par[i] != i:
            o, i = o + off[i], par[i]
        return i, o
    for e, i, j, w in sorted(edges, key=lambda x: x[0]):
        (a, oa), (b, ob) = find(i), find(j)
        if a == b:
            loops[a].append(ob + np.array(w) - oa)
        else:
            par[b], off[b] = a, oa + np.array(w) - ob
            loops[a] += loops.pop(b)
        k = int(np.linalg.matrix_rank(np.array(loops[a] or [[0, 0]])))
        for r in range(1, k + 1):
            hit.setdefault(r, e)
    return hit.get(1), hit.get(2)


def per_axis(edges, n):
    """축마다 그 방향으로 감기는 높이를 따로 내고 큰 쪽 (카드 116 줄을 글자대로 읽은 한 가지)."""
    best = []
    for ax in (0, 1):
        best.append(next((e for e, *_ in sorted(edges, key=lambda x: x[0]) if any(l[ax] for l in _loops(edges, n, e))), None))
    return None if None in best else max(best)


def _loops(edges, n, top):
    par, off, loops = list(range(n)), [np.zeros(2, int) for _ in range(n)], []
    def find(i):
        o = np.zeros(2, int)
        while par[i] != i:
            o, i = o + off[i], par[i]
        return i, o
    for e, i, j, w in sorted(edges, key=lambda x: x[0]):
        if e > top:
            break
        (a, oa), (b, ob) = find(i), find(j)
        if a == b:
            loops.append(ob + np.array(w) - oa)
        else:
            par[b], off[b] = a, oa + np.array(w) - ob
    return loops


def p05():
    A = [(0.12, 0, 0, (1, 0)), (0.35, 0, 0, (0, 1))]
    B = [(0.10, 0, 0, (1, 1)), (0.34, 0, 0, (1, 0))]
    shear = lambda E, M: [(e, i, j, tuple(int(x) for x in np.array(w) @ np.array(M))) for e, i, j, w in E]
    M = [[1, 1], [0, 1]]
    two = [(0.05, 0, 1, (0, 0)), (0.20, 1, 0, (1, 0)), (0.30, 0, 1, (0, 1))]
    item("P0-5 이어지는 높이", True, 한줄_통로={"첫 방향": perc(A, 1)[0], "둘째": perc(A, 1)[1], "298K_배": round(math.exp((0.35 - 0.12) / KT))},
         대각선_통로={"축마다_읽으면": per_axis(B, 1), "첫 방향": perc(B, 1)[0], "둘째": perc(B, 1)[1]},
         축을_다르게_잡으면={"축마다_읽기": [per_axis(A, 1), per_axis(shear(A, M), 1)], "독립_병진": [perc(A, 1), perc(shear(A, M), 1)]}, 자리_둘_점검=perc(two, 2))


# ── P0-6 중간 상태 ───────────────────────────────────────────────────────
def p06():
    lad = jload("db/properties/sdi_agc_ag2s_ladder_2026_11_16.json")
    prof = []
    def walk(o):
        if isinstance(o, dict):
            if o.get("neutral_rxn") == "Ag -> Ag" and "profile" in o:
                prof.append(o["profile"])
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(lad)
    p = prof[0]
    v = [-q["dmu_Li_eV"] for q in p]
    win = {q["reaction"].split("-> ")[1].split(" ")[-1]: [round(v[i], 4), round(v[i + 1], 4) if i + 1 < len(v) else None] for i, q in enumerate(p)}
    top = win["LiAg"][0]
    item("P0-6 중간 상태", "반만", 상의_전위_구간_V=win, LiAg_가_Li8Ag5_로_더_먹을_때_meV_per_Li={str(x): round(-1000 * (top - x), 1) for x in (0.072, 0.105, 0.1396)},
         카드가_이미_적은_말=[ln.strip()[:60] for ln in (ROOT / CARD_P).read_text(encoding="utf-8").splitlines() if "Li₈Ag₅ 가 더 안정" in ln],
         LiC12_평탄부_V=0.105, LiAg_안정_구간과_겹치나=bool(top <= 0.105))


# ── P0-7 네 줄 규칙과 분산 ───────────────────────────────────────────────
def p07():
    rule = lambda s: "순서" if len({x > 0 for x in s}) == 1 and all(abs(x) > 0 for x in s) else "구별되지 않는다"
    seen = {(rule(s), "합친 값과 반대" if rule(s) == "순서" and (s[0] > 0) != True else "") for s in itertools.product((1, -1), repeat=4) if s[0] > 0}
    out = {"합친_값이_양수일_때_나올_수_있는_판정": sorted(x[0] for x in seen), "분산_뺀_줄만_반대면": rule((1, 1, 1, -1))}
    try:
        from dftd3.interface import DispersionModel, RationalDampingParam
    except ImportError:
        item("P0-7 네 줄 규칙", "반만", **out, 분산_항="건너뜀 (dftd3 없음)")
        return
    B2A, H = 0.529177210903, 27.211386245988
    L = 8.60
    a1, a2 = np.array([L, 0, 0]), np.array([L / 2, L * math.sqrt(3) / 2, 0])
    def carbon():
        """LiC6 2×2 · 탄소 세 장 (AA) · 그 사이 두 층에 Li · 맨 위 장의 z = 0."""
        n, z = [], []
        d = L / (2 * math.sqrt(3))              # 그래핀 격자
        g1 = np.array([d * math.cos(-math.pi / 6), d * math.sin(-math.pi / 6), 0])
        g2 = np.array([d * math.cos(math.pi / 6), d * math.sin(math.pi / 6), 0])
        inv = np.linalg.inv(np.array([a1[:2], a2[:2]]).T)
        pts = set()
        for i in range(-12, 13):
            for j in range(-12, 13):
                for b in (g1 / 3 + g2 / 3, 2 * g1 / 3 + 2 * g2 / 3):
                    f = inv @ (i * g1 + j * g2 + b)[:2]
                    f = np.round((f + 1e-6) % 1.0 - 1e-6, 6)
                    pts.add((round(float(f[0]), 5), round(float(f[1]), 5)))
        xy = [f[0] * a1 + f[1] * a2 for f in pts]
        for k in range(3):
            for p in xy:
                n.append(6), z.append(p + np.array([0, 0, -3.70 * k]))
        for k in range(2):
            for i, j in itertools.product((0, 1), repeat=2):
                n.append(3), z.append((i * a1 + j * a2) / 2 + np.array([0, 0, -1.85 - 3.70 * k]))
        return n, z
    def metal(seq, dz, gap, top=0):
        n, z = [], []
        for k in range(12):
            s = (k % 3) / 3.0
            for i, j in itertools.product((0, 1), repeat=2):
                n.append(47 if seq[(k + top) % len(seq)] == "Ag" else 3)
                z.append(((i + s) * a1 + (j + s) * a2) / 2 + np.array([0, 0, gap + dz * k]))
        return n, z
    def e(n, z, atm=False):
        m = DispersionModel(np.array(n), np.array(z) / B2A, np.array([a1, a2, [0, 0, 60.0]]) / B2A, np.array([True, True, False]))
        return float(m.get_dispersion(RationalDampingParam(method="pbe", atm=atm), grad=False)["energy"]) * H
    cn, cz = carbon()
    assert cn.count(6) == 72
    d = L / (2 * math.sqrt(3))
    # 밑 층 Li 가 없는 육각 가운데 (그래핀 격자 한 칸 옆) · 탄소 면 위 1.75 Å
    li = np.array([d * math.cos(-math.pi / 6), d * math.sin(-math.pi / 6), 1.75])
    tab = {}
    g0 = lambda at: e(cn + [3], cz + [at], False) - e(cn, cz, False)
    side = li + np.array([0.0, d / math.sqrt(3) / 2, 0.0])           # 탄소-탄소 결합 위 (다리)
    for atm in (False, True):
        free = e(cn + [3], cz + [li], atm) - e(cn, cz, atm)
        for nm, seq, dz, top in (("Li3Ag · Li 면이 탄소 쪽", ["Ag", "Li", "Li", "Li"], 0.95, 1), ("Li3Ag · Ag 면이 탄소 쪽", ["Ag", "Li", "Li", "Li"], 0.95, 0),
                                 ("LiAg · Ag 면이 탄소 쪽", ["Ag", "Li"], 0.93, 0)):
            for gap in ((4.0,) if atm else (3.5, 4.0, 4.5)):
                mn, mz = metal(seq, dz, gap, top)
                v = e(cn + mn + [3], cz + mz + [li], atm) - e(cn + mn, cz + mz, atm)
                tab.setdefault(nm, {}).setdefault("세 몸" if atm else "두 몸", {})["틈 %.1f Å" % gap] = round(v - free, 3)
    out["틈에_넣은_Li_가_합금_벽에서_더_얻는_분산_eV"] = tab
    mn, mz = metal(["Ag", "Li", "Li", "Li"], 0.95, 4.0, 1)
    out["같은_틈_안_두_자리의_차이에_분산이_주는_몫_eV"] = {"틈 (Li3Ag · 4.0 Å)": round(e(cn + mn + [3], cz + mz + [side]) - e(cn + mn + [3], cz + mz + [li]), 3), "자유 면": round(g0(side) - g0(li), 3)}
    vals = [x for t in tab.values() for x in t["두 몸"].values()]
    item("P0-7 네 줄 규칙", "반만", **out, 두_몸_범위_eV=[min(vals), max(vals)], 리뷰어_범위_eV=[-0.32, -0.11])


# ── P0-8 0 단계 기준 ─────────────────────────────────────────────────────
def p08():
    import csv
    d, v = jload("db/properties/diffusion.json"), jload("db/properties/vgcf_hbn_neb.json")
    res = {r["id"]: r for r in d["results"]}
    s, f = res["lic6_0001_dft_scf"], res["lic6_0001_dft_full"]
    rows = list(csv.DictReader((ROOT / "db/properties/li3n_barrier_origin.csv").open(encoding="utf-8")))
    xi, y = [float(r["xi"]) for r in rows], [float(r["LiC6_DFT_eV"]) for r in rows]
    curve, thru = max(y), max(abs(np.interp(k / 6, xi, y) - q) for k, q in enumerate(s["rel_energies_eV"]))
    s0 = card_find("넘어야_할_것")
    gen = (ROOT / "tools/vgcf_hbn/make_qe_inputs.py").read_text(encoding="utf-8")
    item("P0-8 0 단계 기준", True, LiC6={"방법": d["method_notes"]["dft_scf_on_uma"][:150], "분산_항이_적혀_있나": "D3" in d["method_notes"]["dft_scf_on_uma"],
         "시작점_기준": s["endpoint_barrier_eV"], "길의_최저점_기준": s["effective_barrier_eV"], "일곱_점": s["rel_energies_eV"], "전체_DFT_길": f["status"],
         "0.290_은": "일곱 점을 이은 곡선의 꼭대기 %.4f (곡선이 일곱 점을 지나는 어긋남 %.4f eV)" % (curve, thru)},
         그래핀_hBN={"세_몸": "dftd3_threebody = .true." in gen, "스핀_2": "nspin           = 2" in gen, "기록": [x for x in json.dumps(v, ensure_ascii=False).split('"') if "h-BN" in x and "graphene" in x.lower()][:2]},
         금속_대조={"Li_in_Ag − Ag_in_Li": round(0.21 - 0.14, 2), "허용_차": 0.10}, 영단계에_반드시_넘어야_할_것=[x[:34] for x in s0], 그_가운데={k: any(k in x for x in s0) for k in ("E_f", "틈", "LiAg 속", "Li₃Ag 속")})


# ── P1 ───────────────────────────────────────────────────────────────────
def p1():
    f = cells["silver_share"]["1:3"]["end"]["alloy_volume_share"]
    hs = {str(q): [round(x, 2) for x in cc.hs_bounds(1.0, math.exp(q / KT), f)] for q in (0.10, 0.20, 0.40)}
    item("P1-1 HS 띠", True, 몫=f, 아래와_위=hs, 위쪽_기울기_2f_나누기_3빼기f=round(2 * f / (3 - f), 3), build_가_hs_bounds_를_부르나="hs_bounds" in inspect.getsource(cc.build))
    fresh = cc.build()
    def mutate(fn):
        c = copy.deepcopy(card)
        fn(c)
        return cc.card_lines(fresh, c)
    mc = lambda k, v: (lambda c: c["machine_checks"].__setitem__(k, v))
    holes = {"온도 600": mutate(mc("T_K", 600)), "순위 문턱 0.5": mutate(mc("order_min_eV", 0.5)),
             "합 상한 10": mutate(lambda c: c["machine_checks"]["cost_cap_gpu_h"].__setitem__("total", 10)),
             "본문 숫자": mutate(lambda c: c.__setitem__("x", "변형 −99.9 %"))}
    item("P1-2 검사의 구멍", True, 바꿔도_조용한_것=[k for k, b in holes.items() if not b], false_와_0=[cc.diff(0, False), cc.diff(False, 0)],
         겹친_열쇠=json.loads('{"a":1,"a":2}') == {"a": 2})
    cov = {"DFT 64.1 Å² Li3Ag(111)": {"면_하나의_원자": 4, "Li_셋의_몫_pct": 75.0}}         # 작은 셀 합금 48 원자 ÷ 12 면
    for nm in ("LiC6|Li3Ag(111)", "LiC6|Li3Ag(110)", "LiC12|LiAg(110)", "LiC12|LiAg(111)"):
        c = cells["contact_cells_uma"][nm][0]
        n = (c["atoms"] - 20 * round(c["area_A2"] / (math.sqrt(3) / 2 * cc.A_LIC6 ** 2))) / c["alloy_planes"]
        assert abs(n - round(n)) < 1e-9
        cov["UMA %.1f Å² %s" % (c["area_A2"], nm)] = {"면_하나의_원자": round(n), "Li_셋의_몫_pct": round(300 / n, 1)}
    item("P1-3 호스트의 Li 세 개", "반만", 면_하나에서_차지하는_몫=cov, 면적당_Li_비=round(208.2 / 64.1, 2))
    el = {c["cell"]: c["electrons"] for c in cells["dft_cells"]}
    dip = card_text(75)
    item("P1-4 쌍극자와 홀수 전자", "반만", 홀수_전자_셀="%d / %d" % (sum(x % 2 for x in el.values()), len(el)), 카드_75줄_쌍극자=[x.strip() for x in dip.split("·") if "쌍극자" in x or "스핀" in x])
    sad = (ROOT / "tools/sei/symmetric_saddle.py").read_text(encoding="utf-8")
    item("P1-5 안장과 400 K", "반만", 카드_280줄=card_text(280), 카드_282줄=card_text(282), 우리_도구의_경고="대칭이 아니면 쓰면 안 된다" in sad, 온도_비=round(400 / 453.65, 3))
    con = [cells["contact_cells_uma"][k][0]["atoms"] for k in ("LiC6|Li3Ag(110)", "LiC12|LiAg(110)", "LiC6|Li(110)")]
    md2 = sum(5e4 * cc.step_s(n) / 3600 for n in con) + 3 * 5e4 * cc.step_s(120) / 3600
    s1 = cells["stage1_gpu_h_estimate"]
    item("P1-6 예산", "반만", 둘째_운반자_MD_h=round(md2, 1), 더하면_1단계_h=round(s1["total"] + md2, 1), 상한_h=card["machine_checks"]["cost_cap_gpu_h"]["stage1"],
         카드가_이미_센_것={k: s1[k] for k in ("other_face_end_state", "registry_layer_strain_host")}, 둘째_단계={"합_h": 50 * 2.5 + 4 * 12, "상한_h": 180, "안장_이완_하나의_SCF_수": round(12 / 2.5, 1),
         "안장_넷이_15_25_SCF_면_h": [50 * 2.5 + 4 * 2.5 * n for n in (15, 25)]})
    item("P2-3 좁은 (110) 셀", True, 짧은_변_Å=round(2 * 3.202, 2))


def card_find(key, o=None):
    o = card if o is None else o
    for k, v in (o.items() if isinstance(o, dict) else enumerate(o) if isinstance(o, list) else ()):
        r = v if k == key else card_find(key, v) if isinstance(v, (dict, list)) else None
        if r is not None:
            return r
    return None


def card_text(n):
    return (ROOT / CARD_P).read_text(encoding="utf-8").splitlines()[n - 1].strip()


if __name__ == "__main__":
    import time
    t0 = time.time()
    for fn in (p01, p02, p03, p04, p05, p06, p07, p08, p1):
        t1 = time.time()
        fn()
        print("    %.1f 초" % (time.time() - t1))
    R["걸린_초"] = round(time.time() - t0, 1)
    OUT.write_text(json.dumps(R, ensure_ascii=False, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)) + "\n", encoding="utf-8")
    print("→", OUT.name, R["걸린_초"], "초")
