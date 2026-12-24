#!/usr/bin/env python3
"""scores.py run <xtb> [모음…]   xyz 의 구조마다 단일점 여섯을 셈해 energies.csv 에 덧붙인다 (있는 것은 건너뛴다 · DFT 값은 dft_*.csv 에서 옮긴다)
   scores.py table               모음마다 차례를 세우는 법 아홉을 DFT 와 견준 표 (energies.csv 만 읽는다)
xtb = g-xTB 가 든 xTB 6.7.1 (26dd68d). 기본 xTB 6.7.1 과 GFN2 값이 같다 (README)."""
import csv
import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

HERE, EV = os.path.dirname(os.path.abspath(__file__)), 27.211386
CHARGE = {"zn3_first": 1, "zn3_new": 1, "zn1": 1, "acid": 0}      # shapes_<모음>.xyz
SET = {"alpb": ["--gfn", "2", "--alpb", "water"], "gas": ["--gfn", "2"], "cosmo": ["--gfn", "2", "--cosmo", "water"], "cpcmx": ["--gfn", "2", "--cpcmx", "water"],
       "g": ["--gxtb"], "g_cosmo": ["--gxtb", "--cosmo", "water"]}
WAYS = {"GFN2 · ALPB": lambda r: r["alpb"], "GFN2 · 기체": lambda r: r["gas"], "GFN2 · COSMO": lambda r: r["cosmo"], "GFN2 · CPCM-X": lambda r: r["cpcmx"], "g-xTB · 기체": lambda r: r["g"],
        "g-xTB · COSMO": lambda r: r["g_cosmo"], "g-xTB + 물 (ALPB)": lambda r: r["g"] + r["alpb"] - r["gas"], "g-xTB + 물 (COSMO)": lambda r: r["g"] + r["cosmo"] - r["gas"],
        "g-xTB + 물 (CPCM-X) ★": lambda r: r["g"] + r["cpcmx"] - r["gas"]}


def frames(f):
    L, i = open(f, encoding="ascii").read().splitlines(), 0
    while i < len(L) and L[i].strip():
        n = int(L[i])
        yield L[i + 1].split()[0], "\n".join(L[i:i + 2 + n]) + "\n"
        i += 2 + n


def one(job):
    xtb, txt, q, args = job
    with tempfile.TemporaryDirectory() as d:
        open(d + "/s.xyz", "w").write(txt)
        p = subprocess.run([xtb, "s.xyz", "--chrg", str(q), "--sp", "--norestart"] + args, cwd=d, capture_output=True, text=True, errors="replace",
                           env=dict(os.environ, OMP_NUM_THREADS="1", OMP_STACKSIZE="1G"))
    e = re.findall(r"TOTAL ENERGY\s+(-?\d+\.\d+)", p.stdout)
    return float(e[-1]) if e and not p.returncode else None


def run(xtb, sets):
    out, cols = os.path.join(HERE, "energies.csv"), ["set", "tag", "dft"] + list(SET)
    have = {(r["set"], r["tag"]) for r in csv.DictReader(open(out))} if os.path.exists(out) else set()
    with open(out, "a", newline="") as g, ThreadPoolExecutor(3) as ex:
        w = csv.writer(g)
        if not have:
            w.writerow(cols)
        for s in sets:
            dft = {r["tag"]: r["dft_Eh"] for r in csv.DictReader(open(os.path.join(HERE, f"dft_{s}.csv")))}
            todo = [(t, x) for t, x in frames(os.path.join(HERE, f"shapes_{s}.xyz")) if (s, t) not in have and t in dft]
            es = list(ex.map(one, [(xtb, x, CHARGE[s], a) for _, x in todo for a in SET.values()]))
            for i, (t, _) in enumerate(todo):
                w.writerow([s, t, dft[t]] + [f"{e:.8f}" if e is not None else "" for e in es[i * len(SET):(i + 1) * len(SET)]])
            g.flush()
            print(s, len(todo), flush=True)


def compare(rows, way):
    """→ (차의 표준편차, 가장 큰 차, 순위 상관, DFT 의 최저가 몇째, 점수로 낮은 넷 가운데 가장 낮은 것이 DFT 의 최저보다 얼마나 위) — eV"""
    d, x = [r["dft"] * EV for r in rows], [way(r) * EV for r in rows]
    n, d0 = len(d), min(d)
    e = [a - b for a, b in zip(d, x)]
    m = sum(e) / n
    e = [v - m for v in e]
    rank = lambda v: [sorted(v).index(a) for a in v]
    rd, rx, mid = rank(d), rank(x), (n - 1) / 2
    rho = sum((a - mid) * (b - mid) for a, b in zip(rd, rx)) / sum((a - mid) ** 2 for a in range(n))
    order = sorted(range(n), key=x.__getitem__)
    return (sum(v * v for v in e) / (n - 1)) ** 0.5, max(map(abs, e)), rho, order.index(d.index(d0)) + 1, min(d[i] for i in order[:4]) - d0


def table():
    rows = [{k: (v if k in ("set", "tag") else float(v)) for k, v in r.items()} for r in csv.DictReader(open(os.path.join(HERE, "energies.csv")))]
    groups = {"[Zn(H2O)5 · PAA 3]+ 처음 14": ["zn3_first"], "[Zn(H2O)5 · PAA 3]+ 새 21 (눈가림)": ["zn3_new"], "[Zn(H2O)5 · PAA 3]+ 35 모두": ["zn3_first", "zn3_new"], "[Zn(H2O)5 · PAA 1]+ 21": ["zn1"]}
    for g, sets in groups.items():
        r = [x for x in rows if x["set"] in sets]
        if len(r) < 3:
            continue
        print(f"\n{g}\n  {'점수':<24s} 표준편차  가장 큰 차  순위 상관  DFT 최저가 몇째  낮은 넷이 놓친 폭 (eV)")
        for name, way in WAYS.items():
            sd, big, rho, k, miss = compare(r, way)
            print(f"  {name:<24s} {sd:.3f}     {big:.3f}       {rho:+.2f}      {k:2d} / {len(r)}          {miss:.3f}")
    a = {r["tag"]: r for r in rows if r["set"] == "acid"}
    if a:
        print("\n-COOH 의 H 가 바깥쪽을 볼 때 − 안쪽을 볼 때 (eV)")
        for m in sorted({t.rsplit("_", 1)[0] for t in a}):
            hi, lo = a[m + "_anti"], a[m + "_syn"]
            print(f"  {m}: DFT {(hi['dft'] - lo['dft']) * EV:.3f} · " + " · ".join(f"{n} {(w(hi) - w(lo)) * EV:.3f}" for n, w in WAYS.items()))


if __name__ == "__main__":
    if sys.argv[1:2] == ["run"]:
        run(os.path.abspath(sys.argv[2]), sys.argv[3:] or list(CHARGE))
    else:
        table()
