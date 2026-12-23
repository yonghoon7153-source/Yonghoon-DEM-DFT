#!/usr/bin/env python3
"""zn_starts.py — Zn 바인더 덩어리 계산 (채정 · Zn–I₂) 의 **시작 구조**를 만든다 (ORCA 에 넣기 전 · 결과 아님).

  python3 tools/zn/zn_starts.py --xtb /path/to/xtb --out db/inputs/zn_binder_cluster_2026_12_23/starts
  python3 tools/zn/zn_starts.py --selftest            # rdkit · xtb 없이 도는 기하 검사 (음성 포함)

만드는 법은 셋뿐이고 파일마다 PROVENANCE.json 에 적는다.
  · built   — 식으로 놓은 기하 (물 · I₂ · I₃⁻ · [Zn(H₂O)₆]²⁺ 팔면체 · [Zn(H₂O)₅]²⁺ 삼각쌍뿔) + 작은 흔들기 (대칭 안장점에 갇히지 않게)
  · multi   — 난수 시작 K 개를 GFN2-xTB 로 이완해 그 가운데 고른다 (Zn–카복실레이트 · 둘째 껍질 물)
  · rdkit   — RDKit ETKDGv3 배좌 K 개를 GFN2-xTB 로 이완해 가장 낮은 것 (고분자 토막 · 작은 음이온)

⛔ 이 도구가 못 하는 것
  · 최저 구조를 찾아 주지 않는다 — '검색한 시작 구조 가운데 낮은 것' 이다. 토막 (n = 2, 3) 의 본 검색은 카드 §2 의 규칙으로 따로 한다.
  · GFN2-xTB 의 에너지를 보고하지 않는다. 고르는 데만 쓰고 PROVENANCE 에는 순위만 남긴다 (Zn–O 가 1.99 Å 로 짧아 값은 못 쓴다).
  · 용매 속 구조가 맞는지 판정하지 않는다 — 그건 ORCA 이완 뒤 tools/zn/zn_orca.py read 가 배위수 · 거리로 본다.
"""
import argparse
import hashlib
import json
import math
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile

R_OH, A_HOH = 0.965, 106.0          # 배위한 물의 시작 기하 (Å · 도)
CUT_FIRST = 2.60                    # 첫 껍질로 세는 Zn–O 거리 (Å) — 카드 §4 와 같은 값
MASS_BOND = {("H", "O"): 1.25, ("C", "H"): 1.30, ("C", "O"): 1.70, ("C", "C"): 1.75, ("C", "F"): 1.60}


# ── 작은 벡터 도구 (numpy 없이) ───────────────────────────────────────────────
def add(a, b): return [a[i] + b[i] for i in range(3)]
def sub(a, b): return [a[i] - b[i] for i in range(3)]
def mul(a, s): return [x * s for x in a]
def dot(a, b): return sum(a[i] * b[i] for i in range(3))
def norm(a): return math.sqrt(dot(a, a))
def unit(a):
    n = norm(a)
    return [x / n for x in a]
def cross(a, b): return [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]
def dist(a, b): return norm(sub(a, b))


def rot(axis, ang, v):
    """v 를 axis 둘레로 ang (라디안) 돌린다."""
    k = unit(axis)
    c, s = math.cos(ang), math.sin(ang)
    return add(add(mul(v, c), mul(cross(k, v), s)), mul(k, dot(k, v) * (1 - c)))


def rand_unit(rng):
    while True:
        v = [rng.uniform(-1, 1) for _ in range(3)]
        n = norm(v)
        if 0.1 < n < 1:
            return mul(v, 1 / n)


# ── 기하 만들기 ──────────────────────────────────────────────────────────────
def water_at(o, u, v):
    """산소 o · 바깥쪽 방향 u (단위) · 평면 방향 v (u 에 수직) → [(O, …), (H, …), (H, …)]"""
    h = math.radians(A_HOH / 2)
    a = add(mul(u, R_OH * math.cos(h)), mul(v, R_OH * math.sin(h)))
    b = add(mul(u, R_OH * math.cos(h)), mul(v, -R_OH * math.sin(h)))
    return [("O", o), ("H", add(o, a)), ("H", add(o, b))]


def perp(u, hint):
    w = sub(hint, mul(u, dot(hint, u)))
    return unit(w)


def jitter(atoms, amp, rng):
    return [(e, [x + rng.uniform(-amp, amp) for x in p]) for e, p in atoms]


def zn_w6(d=2.10):
    """팔면체 · 물 평면을 짝마다 돌려 Th 꼴."""
    ax = [([1, 0, 0], [0, 1, 0]), ([0, 1, 0], [0, 0, 1]), ([0, 0, 1], [1, 0, 0])]
    out = [("Zn", [0.0, 0.0, 0.0])]
    for u, v in ax:
        for s in (1, -1):
            uu = mul(u, float(s))
            out += water_at(mul(uu, d), uu, [float(x) for x in v])
    return out


def zn_w5(d_eq=2.02, d_ax=2.10):
    """삼각쌍뿔 — riccardi2013 의 [Zn(H₂O)₅]²⁺ (2.02 · 2.02 · 2.03 · 2.10 · 2.10 Å) 를 본뜬 시작."""
    out = [("Zn", [0.0, 0.0, 0.0])]
    for k in range(3):
        t = 2 * math.pi * k / 3
        u = [math.cos(t), math.sin(t), 0.0]
        out += water_at(mul(u, d_eq), u, [0.0, 0.0, 1.0])
    for s in (1.0, -1.0):
        u = [0.0, 0.0, s]
        out += water_at(mul(u, d_ax), u, [1.0, 0.0, 0.0])
    return out


def h2o():
    return water_at([0.0, 0.0, 0.0], [0.0, 0.0, 1.0], [1.0, 0.0, 0.0])


def linear(els, ds):
    out, x = [], 0.0
    for i, e in enumerate(els):
        out.append((e, [x, 0.0, 0.0]))
        if i < len(ds):
            x += ds[i]
    return out


def carboxylate(tail):
    """–COO⁻ 의 C 를 원점에 · O 둘은 +x 쪽 · 꼬리 (tail = [(원소, 좌표)]) 는 −x 쪽."""
    r, a = 1.26, math.radians(126 / 2)
    return [("C", [0.0, 0.0, 0.0]),
            ("O", [r * math.cos(a), r * math.sin(a), 0.0]),
            ("O", [r * math.cos(a), -r * math.sin(a), 0.0])] + tail


def methyl(cpos, axis, start=0.0):
    """cpos 의 탄소에 H 셋 · axis = 붙어 있는 쪽에서 바깥으로 나가는 방향."""
    u = unit(axis)
    v = perp(u, [0.0, 0.0, 1.0] if abs(u[2]) < 0.9 else [0.0, 1.0, 0.0])
    out = [("C", cpos)]
    for k in range(3):
        w = rot(u, start + 2 * math.pi * k / 3, v)
        h = add(mul(u, 1.09 * math.cos(math.radians(70.5))), mul(w, 1.09 * math.sin(math.radians(70.5))))
        out.append(("H", add(cpos, h)))
    return out


def acetate():
    return carboxylate(methyl([-1.52, 0.0, 0.0], [-1.0, 0.0, 0.0], start=math.pi / 2))


def propionate():
    c2 = [-1.52, 0.0, 0.0]
    c3 = add(c2, mul([math.cos(math.radians(112)) , 0.0, -math.sin(math.radians(112))], -1.0))
    c3 = add(c2, mul(unit(sub(c2, c3)), 1.53))
    # CH2 의 H 둘: C1–C2–C3 평면에 수직인 쪽
    b = unit(sub([0.0, 0.0, 0.0], c2)); c = unit(sub(c3, c2))
    bis = unit(mul(add(b, c), -1.0)); n = unit(cross(b, c))
    hs = [("H", add(c2, add(mul(bis, 1.09 * math.cos(math.radians(53.5))), mul(n, s * 1.09 * math.sin(math.radians(53.5)))))) for s in (1, -1)]
    return carboxylate([("C", c2)] + hs + methyl(c3, sub(c3, c2)))


def transform(atoms, R, t):
    return [(e, add([dot(R[i], p) for i in range(3)], t)) for e, p in atoms]


def frame(x, y_hint):
    """열이 x · y · z 인 회전 → 행 목록으로 (transform 에 맞게)."""
    ex = unit(x); ey = perp(ex, y_hint); ez = cross(ex, ey)
    return [[ex[i], ey[i], ez[i]] for i in range(3)]


def random_complex(lig, n_first, n_second, mode, rng):
    """Zn + 카복실레이트 lig + 첫 껍질 물 n_first + 둘째 껍질 물 n_second.
    mode 'mono' = O 하나가 2.0 Å · 'chelate' = O 둘이 2.1 Å 근처. 자리는 난수 · 가까우면 다시."""
    o1 = lig[1][1]; o2 = lig[2][1]
    for _ in range(4000):
        atoms = [("Zn", [0.0, 0.0, 0.0])]
        if mode == "chelate":
            t = [-(o1[0] + 1.78), 0.0, 0.0]                 # Zn 이 두 O 의 가운데 앞 (−x 로 옮긴 뒤 뒤집는다)
            L = [(e, [-(p[0] + t[0]), p[1], p[2]]) for e, p in lig]
            L = [(e, [q[0], q[1], q[2]]) for e, q in L]
        else:
            # O1 을 +x 2.00 Å 에 · C–O–Zn 각 ≈ 125° · 비틀림은 난수
            v = sub(lig[0][1], o1)
            R0 = frame([math.cos(math.radians(55)), math.sin(math.radians(55)), 0.0], [0.0, 0.0, 1.0])
            ex = unit(v); hint = sub(o2, o1)
            ey = perp(ex, hint); ez = cross(ex, ey)
            Q = [ex, ey, ez]
            local = [(e, [dot(Q[i], sub(p, o1)) for i in range(3)]) for e, p in lig]
            tw = rng.uniform(0, 2 * math.pi)
            local = [(e, rot([1.0, 0.0, 0.0], tw, p)) for e, p in local]
            L = transform(local, R0, [2.00, 0.0, 0.0])
        atoms += L
        ok = True
        def clash(ps, dmin):
            return any(dist(p, q) < dmin for _, p in ps for e, q in atoms if e != "Zn")
        for shell, n, d in (("first", n_first, 2.08), ("second", n_second, 3.9)):
            for _w in range(n):
                for _try in range(400):
                    u = rand_unit(rng)
                    dd = d + rng.uniform(-0.03, 0.03) if shell == "first" else d + rng.uniform(-0.3, 0.3)
                    if shell == "first" and any(dot(u, unit(q)) > math.cos(math.radians(62)) for e, q in atoms
                                                if e == "O" and norm(q) < 2.7):
                        continue
                    w = water_at(mul(u, dd), u, perp(u, rand_unit(rng)))
                    if clash(w, 1.75 if shell == "first" else 1.65):
                        continue
                    atoms += w
                    break
                else:
                    ok = False
                    break
            if not ok:
                break
        if ok:
            return atoms
    raise RuntimeError("난수 시작을 못 만들었다 (자리가 좁다)")


# ── 읽기 · 세기 ──────────────────────────────────────────────────────────────
def read_xyz(path):
    L = open(path, encoding="utf-8", errors="replace").read().splitlines()
    n = int(L[0].split()[0])
    out = []
    for ln in L[2:2 + n]:
        f = ln.split()
        out.append((f[0], [float(f[1]), float(f[2]), float(f[3])]))
    if len(out) != n:
        raise ValueError(f"{path}: 원자 {n} 이라 했는데 {len(out)}")
    return out


def xyz_text(atoms, comment):
    if any(ord(c) > 126 for c in comment):
        raise ValueError("xyz 주석은 ASCII 만")
    return "\n".join([str(len(atoms)), comment] + [f"{e:<2s} {p[0]:14.8f} {p[1]:14.8f} {p[2]:14.8f}" for e, p in atoms]) + "\n"


def bonded(e1, p1, e2, p2):
    c = MASS_BOND.get(tuple(sorted((e1, e2))))
    return c is not None and dist(p1, p2) < c


def shell(atoms, cut=CUT_FIRST):
    """→ {'cn': Zn–O < cut 의 수, 'd': 거리 목록, 'cooh_o': 그 가운데 카복실 O, 'oh_ok': 물마다 H 둘인가}"""
    zn = [p for e, p in atoms if e == "Zn"]
    if not zn:
        return {"cn": 0, "d": [], "carboxyl_o": 0}
    z = zn[0]
    Cs = [p for e, p in atoms if e == "C"]
    ds, nc = [], 0
    for e, p in atoms:
        if e == "O" and dist(p, z) < cut:
            ds.append(round(dist(p, z), 4))
            if any(bonded("O", p, "C", q) for q in Cs):
                nc += 1
    return {"cn": len(ds), "d": sorted(ds), "carboxyl_o": nc}


def oh_count(atoms):
    """O 마다 붙은 H 수의 목록 (정렬) — 양성자가 옮겨 갔는지 본다."""
    Hs = [p for e, p in atoms if e == "H"]
    return sorted(sum(1 for h in Hs if dist(h, p) < 1.25) for e, p in atoms if e == "O")


# ── xtb ─────────────────────────────────────────────────────────────────────
def xtb_opt(xtb, atoms, chrg, solv, threads=1, timeout=900):
    """GFN2-xTB 이완 → (구조, 에너지 Eh, 판). 실패면 None."""
    d = tempfile.mkdtemp(prefix="zn_xtb_")
    try:
        open(os.path.join(d, "s.xyz"), "w").write(xyz_text(atoms, "start"))
        env = dict(os.environ, OMP_NUM_THREADS=str(threads), MKL_NUM_THREADS=str(threads), OMP_STACKSIZE="1G",
                   XTBPATH=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(xtb))), "share", "xtb"))
        cmd = [xtb, "s.xyz", "--gfn", "2", "--chrg", str(chrg), "--opt", "tight", "--norestart"]
        if solv:
            cmd += ["--alpb", "water"]
        p = subprocess.run(cmd, cwd=d, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=timeout,
                           encoding="utf-8", errors="replace")
        f = os.path.join(d, "xtbopt.xyz")
        if p.returncode or not os.path.exists(f) or "GEOMETRY OPTIMIZATION CONVERGED" not in p.stdout:
            return None
        e = [ln for ln in p.stdout.splitlines() if "TOTAL ENERGY" in ln]
        v = re.search(r"xtb version (\S+ \([0-9a-f]+\))", p.stdout)      # 'compiled by …' (만든 기계 이름) 은 안 적는다
        return read_xyz(f), float(e[-1].split()[3]), (v.group(1) if v else "")
    except subprocess.TimeoutExpired:
        return None
    finally:
        shutil.rmtree(d, ignore_errors=True)


def multi(xtb, make, want, chrg, solv, K, seed, log):
    """난수 시작 K 개 → GFN2 이완 → want(구조) 를 만족하는 것 가운데 낮은 것부터."""
    rng = random.Random(seed)
    rows = []
    oh0 = None
    for k in range(K):
        a = make(rng)
        oh0 = oh0 or oh_count(a)
        r = xtb_opt(xtb, a, chrg, solv)
        if r is None:
            rows.append((None, k, None, "이완 실패")); continue
        s = shell(r[0])
        if oh_count(r[0]) != oh0:
            rows.append((r[1], k, r[0], "양성자 이동")); continue
        rows.append((r[1], k, r[0], "ok" if want(s, r[0]) else f"CN {s['cn']} · 카복실 O {s['carboxyl_o']}"))
        ver = r[2]
    good = sorted([r for r in rows if r[3] == "ok"], key=lambda t: t[0])
    log.append({"K": K, "seed": seed, "맞는_것": len(good), "버린_까닭": sorted({r[3] for r in rows if r[3] != "ok"})})
    return good, (ver if good else "")


# ── RDKit 토막 ───────────────────────────────────────────────────────────────
SMILES = {
    # 끝은 다 CH3 · 등뼈 탄소 7 (끝 CH3 포함) 로 PAA 와 PVDF 를 맞춘다
    "paa3": "CC(C(=O)O)CC(C(=O)O)CC(C(=O)O)C",
    "pvdf3": "CC(F)(F)CC(F)(F)CC(F)(F)C",
    "cellobiose_me2": "C([C@@H]1[C@H]([C@@H]([C@H]([C@@H](O1)O[C@@H]2[C@H](O[C@H]([C@@H]([C@H]2O)O)OC)CO)O)O)OC)O",
}


def dyads(atoms, centers):
    """이웃한 두 중심이 같은 쪽 (m) 인지 반대쪽 (r) 인지 — 등뼈 앞뒤 · 곁가지의 삼중곱 부호로."""
    s = []
    for prev, c, nxt, subst in centers:
        a, b, d = (sub(atoms[i][1], atoms[c][1]) for i in (prev, nxt, subst))
        s.append(1 if dot(a, cross(b, d)) > 0 else -1)
    return "".join("m" if s[i] == s[i + 1] else "r" for i in range(len(s) - 1))


def fragment(xtb, smi, chrg, K, seed, log, tact=None, deprot=False):
    """SMILES → ETKDG 배좌 K 개 → GFN2(ALPB 물) → 가장 낮은 것. tact = 'mm' · 'rr' 이면 그 배열만."""
    from rdkit import Chem
    from rdkit.Chem import AllChem
    try:
        from rdkit.Chem.rdEnumerateStereoisomers import EnumerateStereoisomers
    except ImportError:
        from rdkit.Chem.EnumerateStereoisomers import EnumerateStereoisomers
    base = Chem.MolFromSmiles(smi)
    if deprot:
        patt = Chem.MolFromSmarts("[CX4;H1]([CH2])([CH2])C(=O)[OX2H]")     # 가운데 카복실기 하나만
        hit = base.GetSubstructMatches(patt)
        if len(hit) < 1:
            raise RuntimeError("가운데 –COOH 를 못 찾았다")
        base.GetAtomWithIdx(hit[0][5]).SetFormalCharge(-1)
        Chem.SanitizeMol(base)
    mols = [Chem.AddHs(m) for m in EnumerateStereoisomers(base)]
    cands = []
    for i, m in enumerate(mols):
        ps = AllChem.ETKDGv3(); ps.randomSeed = seed + i
        ids = AllChem.EmbedMultipleConfs(m, numConfs=K, params=ps)
        for c in ids:
            conf = m.GetConformer(c)
            at = [(a.GetSymbol(), list(conf.GetAtomPosition(a.GetIdx()))) for a in m.GetAtoms()]
            if tact:
                chain = [a.GetIdx() for a in m.GetAtoms() if a.GetSymbol() == "C"
                         and a.GetTotalNumHs(includeNeighbors=True) == 1 and a.GetDegree() == 4]
                cen = []
                for j in chain:
                    nb = [x.GetIdx() for x in m.GetAtomWithIdx(j).GetNeighbors() if x.GetSymbol() == "C"]
                    acid = [x for x in nb if any(b.GetBondType() == Chem.BondType.DOUBLE for b in m.GetAtomWithIdx(x).GetBonds())]
                    bb = [x for x in nb if x not in acid]
                    bb.sort()
                    cen.append((bb[0], j, bb[1], acid[0]))
                if dyads(at, cen) != tact:
                    break
            cands.append((i, c, at))
    rows = []
    for i, c, at in cands:
        r = xtb_opt(xtb, at, chrg, True)
        if r:
            rows.append((r[1], (i, c), r[0], r[2]))
    rows.sort(key=lambda t: t[0])
    log.append({"배좌": len(cands), "이완됨": len(rows), "seed": seed, "배열": tact or "중심 없음 · SMILES 그대로"})
    if not rows:
        raise RuntimeError("배좌를 하나도 못 이완했다")
    return rows[0][2], rows[0][3]


# ── 전체 ─────────────────────────────────────────────────────────────────────
def build_all(xtb, out, only=None, quick=False):
    os.makedirs(out, exist_ok=True)
    pv_path = os.path.join(out, "PROVENANCE.json")
    prov = json.load(open(pv_path)) if os.path.exists(pv_path) else {"files": {}}
    K = 6 if quick else 24

    def save(name, atoms, chrg, how, comment, **extra):
        txt = xyz_text(atoms, comment)
        f = os.path.join(out, name + ".xyz")
        open(f, "w").write(txt)
        s = shell(atoms)
        prov["files"][name + ".xyz"] = {"전하": chrg, "스핀_다중도": 1, "원자수": len(atoms), "만든_법": how,
                                        "sha256": hashlib.sha256(txt.encode()).hexdigest(),
                                        **({"배위수_시작": s["cn"], "Zn–O_시작_Å": s["d"], "카복실_O": s["carboxyl_o"]} if s["cn"] else {}),
                                        **extra}
        print(f"  {name:28s} {len(atoms):3d} 원자  전하 {chrg:+d}  {how}" + (f"  CN {s['cn']}" if s["cn"] else ""), flush=True)

    want = lambda n: only is None or n in only
    if want("h2o"): save("h2o", h2o(), 0, "built", "H2O start, built geometry (r 0.965 A, 106 deg)")
    if want("i2"): save("i2", linear(["I", "I"], [2.68]), 0, "built", "I2 start, built 2.68 A")
    if want("i3m"): save("i3m", linear(["I", "I", "I"], [2.93, 2.93]), -1, "built", "I3- start, built linear 2.93 A")
    if want("zn_w6"):
        save("zn_w6", jitter(zn_w6(), 0.02, random.Random(11)), 2, "built", "[Zn(H2O)6]2+ start, Th-like octahedron 2.10 A, jitter 0.02 A seed 11", 흔들기="±0.02 Å · seed 11")
    if want("zn_w5"):
        save("zn_w5", jitter(zn_w5(), 0.02, random.Random(12)), 2, "built", "[Zn(H2O)5]2+ start, trigonal bipyramid 2.02/2.10 A, jitter 0.02 A seed 12", 흔들기="±0.02 Å · seed 12")
    if want("zn_w5_w1"):
        log = []
        def mk(rng):
            a = [("Zn", [0.0, 0.0, 0.0])]
            base = zn_w5()
            a = jitter(base, 0.05, rng)
            while True:
                u = rand_unit(rng); w = water_at(mul(u, rng.uniform(3.6, 4.0)), u, perp(u, rand_unit(rng)))
                if all(dist(p, q) > 1.7 for _, p in w for e, q in a if e != "Zn"):
                    return a + w
        good, ver = multi(xtb, mk, lambda s, a: s["cn"] == 5, 2, False, K, 21, log)
        if good:
            save("zn_w5_w1", good[0][2], 2, "multi", "[Zn(H2O)5(H2O)]2+ start (5 inner + 1 outer), GFN2-xTB gas, lowest of CN 5", 고르기=log[0], xtb=ver)
        else:
            print("  ⚠ zn_w5_w1: GFN2 에서 CN 5 로 남는 시작이 없다", log)
    for lig, nm in ((acetate(), "ac"), (propionate(), "pr")):
        full = {"ac": "acetate", "pr": "propionate"}[nm]
        if want(full):
            r = xtb_opt(xtb, lig, -1, True)
            save(full, r[0], -1, "built + GFN2-xTB(ALPB water)", f"{full} anion start, built then GFN2-xTB ALPB water", xtb=r[2])
        for cls, n1, n2, mode, cond, tag in (
                ("mono", 5, 0, "mono", lambda s, a: s["cn"] == 6 and s["carboxyl_o"] == 1, "one carboxylate O, 5 inner waters"),
                ("chel", 4, 1, "chelate", lambda s, a: s["cn"] == 6 and s["carboxyl_o"] == 2, "two carboxylate O, 4 inner + 1 outer water"),
                ("mono_out", 4, 1, "mono", lambda s, a: s["cn"] == 5 and s["carboxyl_o"] == 1, "one carboxylate O, 4 inner + 1 outer water")):
            name = f"zn_w5_{nm}_{cls}"
            if nm == "pr" and cls != "mono":
                continue
            if not want(name):
                continue
            log = []
            seed = {"mono": 31, "chel": 32, "mono_out": 33}[cls] + (10 if nm == "pr" else 0)
            good, ver = multi(xtb, lambda rng: random_complex(lig, n1, n2, mode, rng), cond, 1, True, K, seed, log)
            if not good:
                print(f"  ⚠ {name}: 그 꼴로 남는 시작이 없다 {log}"); continue
            save(name, good[0][2], 1, "multi", f"[Zn(H2O)5({full})]+ start: {tag}; GFN2-xTB ALPB water, lowest of that mode", 고르기=log[0], xtb=ver)
            if cls == "mono" and len(good) > 1:
                # 둘째 단자리 — 첫째와 다른 우물 (에너지 차 > 1 meV) 하나
                other = [g for g in good[1:] if abs(g[0] - good[0][0]) * 27.2114 > 0.001]
                if other:
                    save(name + "2", other[0][2], 1, "multi", f"[Zn(H2O)5({full})]+ start: {tag}; GFN2-xTB ALPB water, next distinct minimum", 고르기=log[0], xtb=ver)
    if any(want(n) for n in ("paa3_rr", "paa3_mm", "paa3_coo_rr", "pvdf3", "cellobiose_me2")):
        Kc = 3 if quick else 12
        for name, smi, q, tact, dep, com in (
                ("paa3_rr", SMILES["paa3"], 0, "rr", False, "PAA trimer (COOH x3, end CH3), syndiotactic rr"),
                ("paa3_mm", SMILES["paa3"], 0, "mm", False, "PAA trimer (COOH x3, end CH3), isotactic mm"),
                ("paa3_coo_rr", SMILES["paa3"], -1, "rr", True, "PAA trimer with the central COO-, end CH3, rr"),
                ("pvdf3", SMILES["pvdf3"], 0, None, False, "PVDF trimer CH3-CF2-CH2-CF2-CH2-CF2-CH3"),
                ("cellobiose_me2", SMILES["cellobiose_me2"], 0, None, False, "methyl 4-O-methyl-beta-cellobioside")):
            if not want(name):
                continue
            log = []
            a, ver = fragment(xtb, smi, q, Kc, 101, log, tact, dep)
            save(name, a, q, "rdkit + GFN2-xTB(ALPB water)", com + "; lowest of a short ETKDG set, not a full search", 고르기=log[0], xtb=ver, smiles=smi)
    prov["_설명"] = ("시작 구조의 출처 — 결과가 아니다. GFN2-xTB 는 고르는 데만 썼고 에너지는 적지 않는다. "
                    "'multi' 의 K 는 난수 시작 수 · '맞는_것' 은 이완 뒤에도 그 배위 꼴로 남은 수다.")
    prov["_도구"] = "tools/zn/zn_starts.py"
    open(pv_path, "w").write(json.dumps(prov, ensure_ascii=False, indent=1) + "\n")
    return prov


# ── selftest ────────────────────────────────────────────────────────────────
def selftest():
    ok = bad = 0
    def chk(c, m):
        nonlocal ok, bad
        print(("  ⭕ " if c else "  ⛔ ") + m)
        ok, bad = ok + bool(c), bad + (not c)
    a = zn_w6()
    s = shell(a)
    chk(len(a) == 19 and s["cn"] == 6 and all(abs(d - 2.10) < 1e-6 for d in s["d"]), "[Zn(H₂O)₆]²⁺ 시작: 19 원자 · CN 6 · 2.10 Å")
    chk(oh_count(a) == [2] * 6, "물 여섯이 다 H 둘")
    hh = min(dist(p, q) for i, (e, p) in enumerate(a) for f, q in a[:i] if e == f == "H")
    chk(hh > 1.5, f"가장 가까운 H–H {hh:.2f} Å > 1.5 (겹침 없음)")
    b = zn_w5(); s = shell(b)
    chk(len(b) == 16 and s["cn"] == 5, "[Zn(H₂O)₅]²⁺ 시작: 16 원자 · CN 5")
    # 음성: 물 하나를 3.9 Å 로 밀면 CN 이 5 로 줄어야 한다
    far = [(e, add(p, [1.8, 0, 0]) if 1 <= i <= 3 else p) for i, (e, p) in enumerate(a)]
    chk(shell(far)["cn"] == 5, "⛔음성: 물 하나를 1.8 Å 밀면 CN 6 → 5")
    # 음성: 양성자를 옮기면 O–H 수가 달라진다
    mv = [(e, list(p)) for e, p in a]
    mv[2] = ("H", add(mv[4][1], [0.0, 0.0, 0.95]))
    chk(oh_count(mv) != [2] * 6, "⛔음성: H 하나를 이웃 물로 옮기면 O–H 수가 달라진다")
    for mk, n, nm in ((acetate, 7, "아세트산 이온"), (propionate, 10, "프로판산 이온")):
        L = mk()
        chk(len(L) == n, f"{nm}: 원자 {n}")
        dmin = min(dist(p, q) for i, (e, p) in enumerate(L) for f, q in L[:i])
        nb = {i: sum(1 for j, (f, q) in enumerate(L) if j != i and bonded(e, p, f, q)) for i, (e, p) in enumerate(L)}
        val = all(nb[i] == {"H": 1, "O": 1}.get(e, 3 if i == 0 else 4) for i, (e, p) in enumerate(L))
        chk(dmin > 0.95 and val, f"{nm}: 결합 수가 맞다 (C 넷 · 카복실 C 셋 · O 하나 · H 하나) · 최소 거리 {dmin:.2f} Å")
    rng = random.Random(3)
    for mode, co in (("mono", 1), ("chelate", 2)):
        c = random_complex(acetate(), 5 if co == 1 else 4, 0 if co == 1 else 1, mode, rng)
        s = shell(c)
        chk(len(c) == 23 and s["carboxyl_o"] == co and s["cn"] == 6, f"난수 시작 {mode}: 23 원자 · 카복실 O {co} · CN 6")
    # 입체 배열 판정 — 평면 지그재그에서 같은 쪽이면 m
    zz = []
    for i in range(7):
        zz.append(("C", [1.27 * i, 0.0, 0.44 if i % 2 else -0.44]))
    def sidech(i, y): return ("C", [1.27 * i, y, (0.9 if i % 2 else -0.9)])
    for ys, want in (((1, 1, 1), "mm"), ((1, -1, 1), "rr"), ((1, 1, -1), "mr")):
        at = zz + [sidech(i, 1.2 * y) for i, y in zip((1, 3, 5), ys)]
        cen = [(i - 1, i, i + 1, 7 + k) for k, i in enumerate((1, 3, 5))]
        chk(dyads(at, cen) == want, f"배열 판정 {want}")
    try:
        xyz_text(a, "한글 주석"); chk(False, "⛔음성: 한글 주석을 거부한다")
    except ValueError:
        chk(True, "⛔음성: 한글 주석을 거부한다")
    with tempfile.TemporaryDirectory() as t:
        f = os.path.join(t, "x.xyz"); open(f, "w").write("3\nc\nO 0 0 0\nH 0 0 1\n")
        try:
            read_xyz(f); chk(False, "⛔음성: 원자 수가 안 맞는 xyz 를 거부한다")
        except ValueError:
            chk(True, "⛔음성: 원자 수가 안 맞는 xyz 를 거부한다")
    print(f"  selftest: ⭕ {ok} · ⛔ {bad}")
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--xtb"); ap.add_argument("--out"); ap.add_argument("--only", nargs="*")
    ap.add_argument("--quick", action="store_true"); ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if not (a.xtb and a.out):
        ap.error("--xtb 와 --out 이 필요하다")
    build_all(os.path.abspath(a.xtb), a.out, set(a.only) if a.only else None, a.quick)
    return 0


if __name__ == "__main__":
    sys.exit(main())
