#!/usr/bin/env python3
"""zn_search.py — Zn 바인더 덩어리 계산 2 단계부터의 **시작 구조 훑기** (카드 3 절 '고르는 규칙' 의 첫 단 · ORCA 에 넣기 전 · 결과 아님).

  python3 tools/zn/zn_search.py list [--n 1 2 3 4]                         # 종 이름표 (전하 · 원자 수)
  python3 tools/zn/zn_search.py run --xtb /절대/xtb --out D (--species 이름… | --n 1 2 3 [--tact first|all]) [--k 120] [--top 24] [--jobs 4] [--two_step]
  python3 tools/zn/zn_search.py --selftest                                  # rdkit · xtb 없이 도는 검사 (음성 포함)

종마다 하는 일: 난수 시작을 두 묶음 (A · B · 묶음마다 K 개 · 난수 씨앗이 따로) 으로 만들어 GFN2-xTB (물 = COSMO) 로 이완한다 →
  결합이 바뀐 것 (양성자 이동) 을 버린다 → 배위 꼴로 가른다 → 묶음 안에서 겹치는 것을 지운다 → 꼴마다 점수가 낮은 것부터 --top 개를 쓴다 (다음 = r2SCAN-3c 단일점).
  시작 하나 = RDKit ETKDGv3 배좌 하나 (입체 배열이 맞는 것만 · –COOH 의 H 는 셋에 하나꼴로 바깥쪽) + 거기에 난수로 놓은 [Zn(H₂O)₅] 또는 막 닿게 놓은 곧은 I₃⁻.
  점수 = g-xTB (기체) + [GFN2-xTB 의 CPCM-X 물 − GFN2-xTB 기체]. 이완에 쓴 에너지로 줄을 세우지 않는다.
  --two_step (Zn 착물만): 시작을 다 ALPB 물로 먼저 이완하고, 묶음마다 주 꼴에서 점수가 낮은 서로 다른 구조를 열에 하나 (480 개면 48) 만 골라 COSMO 물로 다시 이완한 뒤 같은 점수로 고른다.
    넘기는 구조는 늘 COSMO 물에서 이완한 것이다. 맨 토막과 I₃⁻ 종은 이 말이 있어도 한 걸음이다 (ALPB 물이 붙여 버린다 · 아래). 근거: db/raw/zn_start_water_model_2026_12_24.
  왜 이 물 모형 · 이 점수인가 (2026-12-24 시험 · db/raw/zn_start_search_trial_2026_12_24): GFN2-xTB 의 ALPB 물은 I₃⁻ 를 수소에 1.96 Å 까지 · –COO⁻ 를 옆 –COOH 의 탄소에 1.8–2.1 Å 까지 붙인다 (COSMO 는 안 그런다).
    그 에너지로 세운 줄은 바깥쪽을 보는 –COOH 를 하나에 0.16–0.20 eV 씩 불리하게 매긴다 (r2SCAN-3c/SMD 는 0.03–0.04).

종 이름: [zn_|i3_]paa<사슬 수><배열>_<h|m> — h = 카복실기가 모두 산 · m = 가운데 하나가 –COO⁻ (짝수 사슬은 앞쪽 가운데).
  예: paa3rr_m (전하 −1) · zn_paa3rr_m = [Zn(H₂O)₅(토막)]⁺ · i3_paa3rr_m = 토막 + I₃⁻ (전하 −2).

⛔ 이 도구가 못 하는 것
  · 전역 최저를 찾지 않는다 — '정한 규칙으로 찾은 것 가운데 낮은 것' 이다. 얼마나 못 믿는지는 A 와 B 의 최저 차 (훑기 폭) 로 본다 — 그 차는 r2SCAN-3c 로 이완한 뒤에 낸다.
  · xTB 의 에너지를 SEARCH.json 에 적지 않는다. 고르는 데만 쓰고 순위만 남는다 (이어 돌리려고 ROWS.jsonl 에 둔 것은 입력으로 옮기지 않는다).
  · PVDF · 셀룰로스 · 이웃한 –COO⁻ 둘 · I₂ · Zn 을 단 –COO⁻ + I₃⁻ 는 아직 못 만든다 (3 · 6 단계 앞에서 더한다).
  · ORCA 입력을 만들지도, 봉인하지도 않는다.
"""
import argparse
import hashlib
import json
import math
import multiprocessing
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from zn_starts import (acetate, add, bonded, carboxylate, dist, dyads, methyl, mul, oh_count, rand_unit, random_complex,  # noqa: E402
                       read_xyz, rot, shell, sub, unit, xyz_text)

TACT = {1: [""], 2: ["r", "m"], 3: ["rr", "mm"], 4: ["rrr", "mmm"]}      # 앞의 것이 'first'
MAIN = {"L": "free", "ZnL": "cn6_l1", "I3L": "i3"}                        # 주 숫자에 쓰는 꼴 (카드 2 절 ①: 여섯 ↔ 여섯 · 단자리)
SAME_E, SAME_D = 1.0e-4, 0.10                                            # 겹침: 에너지 차 (Eh) 와 무거운 원자 거리 목록의 최대 차 (Å) 가 둘 다 작다
I_I, I_I_MAX = 2.93, 3.40                                                # 놓을 때의 I–I · 이보다 길면 깨진 것
ANTI = 1 / 3                                                             # –COOH 마다 이 확률로 H 를 바깥쪽 (H–O–C=O 180°) 으로 돌린다 — RDKit 배좌는 다 안쪽 (0°) 이라 옆 –COO⁻ 에 수소 결합하는 꼴이 시작에서 통째로 빠진다
SQUEEZE = 2.20                                                           # 결합도 1–3 도 아닌 C · O 둘이 이보다 가까우면 버린다 (ALPB 물이면 –COO⁻ 가 옆 –COOH 의 탄소에 1.8–2.0 Å 까지 붙는다 — COSMO 에서는 안 나왔지만 그물은 둔다)
CONTACT = {"OH": 2.65, "H": 3.05, "C": 3.70, "O": 3.50}                  # I₃⁻ 를 놓는 거리 (Å): O–H 의 H · 다른 H · C · O (반데르발스 합 근처 · O–H···I 는 수소 결합)
RELAX = ["--gfn", "2", "--opt", "tight", "--cosmo", "water", "--cycles", "600"]      # 기본 상한 (3N 바퀴쯤 · 219) 으로는 Zn 착물의 시작 960 개 가운데 열여덟이 덜 끝난 채 버려졌다
RELAX1 = ["--gfn", "2", "--opt", "tight", "--alpb", "water", "--cycles", "600"]      # --two_step 의 첫 걸음 — COSMO 보다 아홉 배쯤 빠르다 (사슬 3 의 Zn 착물 하나에 7 초 대 66 초)
ONE_IN = 10                                                              # --two_step: 첫 걸음에서 이 가운데 하나만 COSMO 로 다시 이완한다
AGAIN = ("✗ 이완 실패", "✗ 점수를 못 냄")                                # 기계 탓일 수도 있는 까닭 — 이어 돌릴 때 한 번 더 해 본다
SCORE = [(1, ["--gxtb"]), (1, ["--gfn", "2", "--cpcmx", "water"]), (-1, ["--gfn", "2"])]      # 부호 · 단일점 — 더한 것이 점수


def parse_name(name):
    """'zn_paa3rr_m' → {'kind', 'n', 'tact', 'state', 'q'} — 모르는 이름은 거부한다."""
    kind, rest = ("ZnL", name[3:]) if name.startswith("zn_") else ("I3L", name[3:]) if name.startswith("i3_") else ("L", name)
    body, _, st = rest.partition("_")
    if not body.startswith("paa") or st not in ("h", "m") or len(body) < 4 or body[3] not in "1234":
        raise ValueError(f"모르는 종 이름 {name!r}")
    n, tact = int(body[3]), body[4:]
    if tact not in TACT[n]:
        raise ValueError(f"{name}: 배열 {tact!r} 은 사슬 {n} 에서 못 쓴다 (되는 것 {TACT[n]})")
    q = (0 if st == "h" else -1) + {"L": 0, "ZnL": 2, "I3L": -1}[kind]
    return {"name": name, "kind": kind, "n": n, "tact": tact, "state": st, "q": q}


def names(ns, tact="all"):
    out = []
    for n in ns:
        for t in TACT[n] if tact == "all" else TACT[n][:1]:
            for st in ("h", "m"):
                out += [f"{p}paa{n}{t}_{st}" for p in ("", "zn_", "i3_")]
    return out


def n_atoms(sp):
    lig = (3 * sp["n"] + 1) + 2 * sp["n"] + (4 * sp["n"] + 4) - (sp["state"] == "m")
    return lig + {"L": 0, "ZnL": 16, "I3L": 3}[sp["kind"]]


def seed_of(name, batch, k):
    """시작마다 다른 씨앗 — 이름 · 묶음 · 번호에서 정해진다 (다시 돌려도 같다)."""
    return int(hashlib.sha256(f"{name}|{batch}|{k}".encode()).hexdigest()[:7], 16)


# ── 토막 배좌 (RDKit) ────────────────────────────────────────────────────────
def rd_ligand(sp, seed):
    """배좌 하나 → 원자 목록. 맨 앞 셋이 가운데 단위의 카복실 C · 붙을 O (C=O 또는 –O⁻) · 다른 O 다. –COOH 의 H 는 ANTI 의 확률로 바깥쪽이다."""
    from rdkit import Chem
    from rdkit.Chem import AllChem, rdMolTransforms
    n = sp["n"]
    base = Chem.MolFromSmiles("CC(C(=O)O)" * n + "C")
    units = sorted(base.GetSubstructMatches(Chem.MolFromSmarts("[CX4;H1]C(=O)[OX2H]")))
    if len(units) != n:
        raise RuntimeError(f"카복실기 {n} 이어야 하는데 {len(units)}")
    ch, c, o_dbl, o_h = units[(n - 1) // 2]
    if sp["state"] == "m":
        base.GetAtomWithIdx(o_h).SetFormalCharge(-1)
        Chem.SanitizeMol(base)
    m = Chem.AddHs(base)                                  # 입체 배열은 안 적는다 → 배좌마다 난수 · 맞는 것만 받는다 (사슬 4 에서 여덟에 하나)
    rng = random.Random(seed)
    for _try in range(400):
        ps = AllChem.ETKDGv3(); ps.randomSeed = rng.randrange(1, 2 ** 30)
        if AllChem.EmbedMolecule(m, ps) != 0:
            continue
        conf = m.GetConformer()
        turned = []
        for _, x_c, x_d, x_o in units:
            h = [b.GetIdx() for b in m.GetAtomWithIdx(x_o).GetNeighbors() if b.GetSymbol() == "H"]
            if h and rng.random() < ANTI:
                rdMolTransforms.SetDihedralDeg(conf, x_d, x_c, x_o, h[0], 180.0)
                turned.append((h[0], x_c, x_o))
        at = [(a.GetSymbol(), list(conf.GetAtomPosition(a.GetIdx()))) for a in m.GetAtoms()]
        if any(dist(at[h][1], q) < 1.5 for h, x_c, x_o in turned for i, (_, q) in enumerate(at) if i not in (h, x_c, x_o)):
            continue                                      # 돌린 H 가 다른 원자와 겹치면 배좌부터 다시
        if n > 1:
            cen = []
            for x_ch, x_c, _, _ in units:
                bb = sorted(b.GetIdx() for b in m.GetAtomWithIdx(x_ch).GetNeighbors() if b.GetSymbol() == "C" and b.GetIdx() != x_c)
                cen.append((bb[0], x_ch, bb[1], x_c))
            if dyads(at, cen) != sp["tact"]:
                continue
        # 음이온이면 두 O 가 같다 — 반은 다른 쪽을 붙는 O 로 (배좌의 앞뒤가 고루 나오게)
        first, other = (o_h, o_dbl) if sp["state"] == "m" and rng.random() < 0.5 else (o_dbl, o_h)
        front = [c, first, other]
        return [at[i] for i in front] + [at[i] for i in range(len(at)) if i not in front]
    raise RuntimeError(f"{sp['name']}: 배열 {sp['tact']} 인 배좌를 못 만들었다")


# ── 이온 놓기 ────────────────────────────────────────────────────────────────
def put_zn(lig, rng):
    """[Zn(H₂O)₅] 를 붙을 O 에 단자리로 — Zn 이나 물이 토막의 다른 원자와 겹치면 다시."""
    for _ in range(300):
        a = random_complex(lig, 5, 0, "mono", rng)
        z = a[0][1]
        body = a[1:1 + len(lig)]
        if all(dist(z, p) > (2.3 if e == "H" else 2.65) for i, (e, p) in enumerate(body) if i != 1) and not squeezed(a):
            return a
    raise RuntimeError("Zn 을 놓을 자리가 없다")


def contact_gap(ion, lig):
    """가장 빡빡한 짝의 (거리 − 닿는 거리) — 0 이면 막 닿았고 음수면 겹쳤다."""
    kind = ["OH" if e == "H" and any(f == "O" and bonded("H", p, "O", q) for f, q in lig) else e for e, p in lig]
    return min(dist(p, q) - CONTACT[k] for _, p in ion for (_, q), k in zip(lig, kind))


def put_i3(lig, rng):
    """곧은 I₃⁻ 를 난수 방향에서 밀어 넣어 토막에 막 닿는 자리에 놓는다 (밖에서 안으로 → 몸통을 지나가지 않는다)."""
    c, way, u = lig[rng.randrange(len(lig))][1], rand_unit(rng), rand_unit(rng)
    ion = lambda t: [("I", add(add(c, mul(way, t)), mul(u, s * I_I))) for s in (-1.0, 0.0, 1.0)]
    t = 25.0
    while contact_gap(ion(t), lig) > 0:                    # 길이 토막의 원자 c 를 지나므로 t = 0 전에 꼭 닿는다
        t -= 0.02
    return lig + ion(t + 0.02)


# ── 읽기 ────────────────────────────────────────────────────────────────────
def bonds(atoms):
    """공유 결합 목록 (금속 · 요오드는 뺀다) — 이완 앞뒤가 같아야 한다."""
    return {(i, j) for j, (f, q) in enumerate(atoms) for i, (e, p) in enumerate(atoms[:j]) if bonded(e, p, f, q)}


def squeezed(atoms):
    """결합 (1–2) 도 한 원자를 사이에 둔 짝 (1–3) 도 아닌데 SQUEEZE 보다 가까운 C · O 짝이 있나 — 반쯤 생긴 결합."""
    h = [i for i, (e, _) in enumerate(atoms) if e in ("C", "O")]
    nb = {i: {j for j in h if j != i and bonded(*atoms[i], *atoms[j])} for i in h}
    return any(dist(atoms[i][1], atoms[j][1]) < SQUEEZE and j not in nb[i] and not nb[i] & nb[j] for i in h for j in h if j < i)


def pattern(kind, atoms):
    """이완된 구조의 꼴 — 이름이 아니라 구조에서 센다."""
    if kind == "ZnL":
        s = shell(atoms)
        return f"cn{s['cn']}_l{s['carboxyl_o']}"
    if kind == "I3L":
        I = [p for e, p in atoms if e == "I"]
        d = sorted(dist(p, q) for i, p in enumerate(I) for q in I[:i])
        if len(I) != 3 or d[1] > I_I_MAX:
            return "i3_broken"
        near = min(dist(p, q) for p in I for e, q in atoms if e != "I")
        return "i3" if near <= 5.0 else "i3_away"
    return "free"


def state_of(kind, before, after):
    """→ 꼴 이름 · 또는 버리는 까닭 ('✗ …')."""
    if after is None:
        return "✗ 이완 실패"
    if [e for e, _ in before] != [e for e, _ in after]:
        return "✗ 원자가 바뀜"
    if oh_count(before) != oh_count(after):
        return "✗ 양성자 이동"
    if bonds(before) != bonds(after):
        return "✗ 결합이 바뀜"
    if squeezed(after):
        return "✗ 반쯤 붙음 (C···O)"
    p = pattern(kind, after)
    return "✗ I₃⁻ 깨짐" if p == "i3_broken" else p


def print_of(atoms):
    """겹침 비교용 — 수소를 뺀 원자 사이 거리의 정렬 목록 (거울상은 같다)."""
    h = [(e, p) for e, p in atoms if e != "H"]
    return sorted(dist(p, q) for i, (_, p) in enumerate(h) for _, q in h[:i])


def same(a, b):
    """a · b = (에너지, 구조). 에너지와 거리 목록이 둘 다 같아야 겹친 것이다."""
    if abs(a[0] - b[0]) > SAME_E:
        return False
    x, y = print_of(a[1]), print_of(b[1])
    return len(x) == len(y) and max((abs(p - q) for p, q in zip(x, y)), default=0.0) <= SAME_D


def choose(rows, top):
    """rows = [{'batch', 'k', 'state', 'e' (이완 에너지 — 겹침 비교용), 's' (점수 — 차례), 'atoms'}] → 고른 줄 (묶음 · 꼴 안에서 겹침을 지우고 점수가 낮은 것부터 top 개).
    B 의 구조가 A 에서 이미 고른 것과 같으면 'same_as' 만 적는다 (DFT 를 한 번만 하려고)."""
    out = []
    for b in sorted({r["batch"] for r in rows}):
        for st in sorted({r["state"] for r in rows if r["batch"] == b and not r["state"].startswith("✗")}):
            kept = []
            for r in sorted((r for r in rows if r["batch"] == b and r["state"] == st), key=lambda r: (r["s"], r["k"])):
                if any(same((r["e"], r["atoms"]), (g["e"], g["atoms"])) for g in kept):
                    r["겹침"] = True
                    continue
                kept.append(r)
            for i, r in enumerate(kept[:top], 1):
                tag = f"{b}{i}"
                twin = next((o for o in out if o["state"] == st and o["batch"] != b and not o.get("same_as")
                             and same((r["e"], r["atoms"]), (o["e"], o["atoms"]))), None)
                out.append(dict(r, tag=tag, rank=i, same_as=twin["tag"] if twin else None))
    return out


# ── 돌리기 ──────────────────────────────────────────────────────────────────
def call(xtb, atoms, chrg, args, timeout=7200):
    """빈 임시 폴더에서 xtb 를 한 번 부른다 → (에너지 Eh, 출력, 이완한 구조 | None). 오류 · 시간 초과 · 에너지 줄 없음이면 None."""
    d = tempfile.mkdtemp(prefix="zn_xtb_")
    try:
        open(os.path.join(d, "s.xyz"), "w").write(xyz_text(atoms, "start"))
        env = dict(os.environ, OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", OMP_STACKSIZE="1G")
        p = subprocess.run([xtb, "s.xyz", "--chrg", str(chrg), "--norestart"] + args, cwd=d, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                           timeout=timeout, encoding="utf-8", errors="replace")
        e, f = re.findall(r"TOTAL ENERGY\s+(-?\d+\.\d+)", p.stdout), os.path.join(d, "xtbopt.xyz")
        return None if p.returncode or not e else (float(e[-1]), p.stdout, read_xyz(f) if os.path.exists(f) else None)
    except subprocess.TimeoutExpired:
        return None
    finally:
        shutil.rmtree(d, ignore_errors=True)


def relax(xtb, atoms, chrg, how=None):
    """GFN2-xTB 이완 (how 가 없으면 RELAX) → (구조, 에너지, 판). 끝까지 안 갔으면 None."""
    r = call(xtb, atoms, chrg, how or RELAX)
    if not r or r[2] is None or "GEOMETRY OPTIMIZATION CONVERGED" not in r[1]:
        return None
    v = re.search(r"xtb version (\S+ \([0-9a-f]+\))", r[1])      # 'compiled by …' (만든 기계 이름) 은 안 적는다
    return r[2], r[0], v.group(1) if v else ""


def score(xtb, atoms, chrg):
    """차례를 세우는 점수 (Eh) — 단일점 셋의 합. 하나라도 안 나오면 None."""
    r = [call(xtb, atoms, chrg, a) for _, a in SCORE]
    return None if None in r else sum(g * x[0] for (g, _), x in zip(SCORE, r))


def _one(job):
    """시작 하나를 만들어 (a 가 있으면 그 구조에서 — 둘째 걸음) 이완하고 점수를 낸다."""
    xtb, sp, how, (batch, k, a) = job
    seed = seed_of(sp["name"], batch, k)
    out = {"batch": batch, "k": k, "e": None, "s": None, "atoms": None, "ver": ""}
    try:
        if a is None:
            a, rng = rd_ligand(sp, seed), random.Random(seed + 1)
            a = put_zn(a, rng) if sp["kind"] == "ZnL" else put_i3(a, rng) if sp["kind"] == "I3L" else a
        r = relax(xtb, a, sp["q"], how)
        st = state_of(sp["kind"], a, r[0] if r else None)
        if r:
            out.update(e=r[1], atoms=r[0], ver=r[2])
        if not st.startswith("✗"):
            out["s"] = score(xtb, r[0], sp["q"])
            st = "✗ 점수를 못 냄" if out["s"] is None else st
    except RuntimeError as e:
        st = f"✗ 시작 못 만듦 ({e})"
    return dict(out, state=st)


def relaxed(xtb, f, sp, todo, pool, how=RELAX):
    """todo = [(묶음, 번호, 앞 걸음의 구조 | None)] 의 줄. 끝난 시작은 기록 f 에 쌓아 두고, 끊겼다 다시 부르면 (또는 todo 가 늘면) 남은 것과 AGAIN 만 한다 — 설정이 다르면 거부한다."""
    L, have, cfg = [], {}, {"종": sp["name"], "이완": how, "점수": SCORE, "xtb": hashlib.sha256(open(xtb, "rb").read()).hexdigest()}
    cfg = json.loads(json.dumps(cfg))
    if os.path.exists(f):
        L = open(f, encoding="utf-8").read().split("\n")[:-1]      # 끊긴 마지막 줄 (줄바꿈이 없다) 은 버린다
        if not L or json.loads(L[0]) != cfg:
            raise ValueError(f"{f}: 다른 설정으로 만든 기록이다 — 새 폴더에서 한다")
        have = {(r["batch"], r["k"]): dict(r, atoms=[(e, p) for e, p in r["atoms"]] if r["atoms"] else None) for r in map(json.loads, L[1:])
                if r["state"] not in AGAIN}
    with open(f, "r+" if L else "w", encoding="utf-8") as g:
        if L:                                          # 온전한 줄까지만 두고 잇는다
            g.truncate(len(("\n".join(L) + "\n").encode()))
            g.seek(0, 2)
        else:
            g.write(json.dumps(cfg, ensure_ascii=False) + "\n")
        for r in pool.imap_unordered(_one, [(xtb, sp, how, t) for t in todo if t[:2] not in have], chunksize=1):
            g.write(json.dumps(r, ensure_ascii=False) + "\n")
            g.flush()
            have[r["batch"], r["k"]] = r
    return [have[t[:2]] for t in todo]


def search(xtb, d, sp, k, pool, two):
    """묶음마다 k 개를 이완한 줄 → (모든 시작의 줄, 고를 줄). 두 걸음이면 고를 줄은 COSMO 로 다시 이완한 것뿐이다."""
    todo = [(b, i, None) for b in "AB" for i in range(k)]
    if not two:
        rows = relaxed(xtb, os.path.join(d, "ROWS.jsonl"), sp, todo, pool)
        return rows, rows
    rows = relaxed(xtb, os.path.join(d, "ROWS_1.jsonl"), sp, todo, pool, RELAX1)
    low = [(p["batch"], p["k"], p["atoms"]) for p in choose(rows, max(1, k // ONE_IN)) if p["state"] == MAIN[sp["kind"]]]
    return rows, relaxed(xtb, os.path.join(d, "ROWS_2.jsonl"), sp, low, pool)


def write(out, sp, rows, picks, k, top, extra, again=None):
    d = os.path.join(out, sp["name"]); os.makedirs(d, exist_ok=True)
    files = {}
    for p in picks:
        if p["same_as"]:
            continue
        fn = f"{sp['name']}_{p['state']}_{p['tag']}.xyz"
        txt = xyz_text(p["atoms"], f"{sp['name']} start, {p['state']}, batch {p['batch']} rank {p['rank']}, relaxed with GFN2-xTB COSMO water, ranked by g-xTB + CPCM-X (rank only)")
        open(os.path.join(d, fn), "w", encoding="ascii").write(txt)
        files[p["tag"] + "|" + p["state"]] = {"file": fn, "sha256": hashlib.sha256(txt.encode()).hexdigest()}
    two = {(r["batch"], r["k"]): r for r in again or ()}
    doc = {"종": sp["name"], "전하": sp["q"], "스핀_다중도": 1, "원자수": n_atoms(sp), "K_묶음마다": k, "묶음마다_쓴_수": top, "주_꼴": MAIN[sp["kind"]],
           "순위의_뜻": "xTB 순위 — g-xTB 기체 + GFN2-xTB 의 CPCM-X 물 (GFN2-xTB · COSMO 물로 이완한 구조에서)",
           "시작": [{"묶음": r["batch"], "번호": r["k"], "씨앗": seed_of(sp["name"], r["batch"], r["k"]), "이완_뒤": r["state"],
                    **({"겹침": True} if r.get("겹침") else {}),
                    **({"COSMO_뒤": two[r["batch"], r["k"]]["state"], **({"COSMO_겹침": True} if two[r["batch"], r["k"]].get("겹침") else {})} if (r["batch"], r["k"]) in two else {})}
                   for r in sorted(rows, key=lambda r: (r["batch"], r["k"]))],
           "고른_것": [{"이름표": p["tag"], "꼴": p["state"], "묶음_순위": p["rank"], "번호": p["k"], "같은_구조": p["same_as"], **files.get(p["tag"] + "|" + p["state"], {})} for p in picks],
           "_설명": "시작 구조의 출처 — 결과가 아니다. xTB 는 이완 · 순위에만 썼고 에너지는 적지 않는다. '같은_구조' 는 A 에서 이미 쓴 구조라 DFT 를 다시 안 한다.",
           **({"두_걸음": f"시작을 다 ALPB 물로 이완 → 묶음마다 주 꼴에서 점수가 낮은 서로 다른 구조를 많아야 {max(1, k // ONE_IN)} 개 골라 COSMO 물로 다시 이완 ('COSMO_뒤' 가 있는 시작) → 그 가운데서 고른다"} if again is not None else {}),
           "_도구": "tools/zn/zn_search.py", **extra}
    open(os.path.join(d, "SEARCH.json"), "w", encoding="utf-8").write(json.dumps(doc, ensure_ascii=False, indent=1) + "\n")
    return doc


def run(xtb, out, todo, k, top, jobs, extra=None, two_step=False):
    bad = []
    ctx = multiprocessing.get_context("spawn" if sys.platform == "win32" else "fork")
    with ctx.Pool(jobs) as pool:
        for name in todo:
            sp = parse_name(name); two = two_step and sp["kind"] == "ZnL"
            os.makedirs(os.path.join(out, name), exist_ok=True)
            rows, last = search(xtb, os.path.join(out, name), sp, k, pool, two)
            picks = choose(last, top)
            ver = next((r["ver"] for r in rows if r["ver"]), "")
            write(out, sp, rows, picks, k, top, dict(extra or {}, xtb=ver), last if two else None)
            cnt = {}
            for c in [r["state"] for r in rows] + ["COSMO 로 다시 " + r["state"] for r in (last if two else [])]:
                cnt[c] = cnt.get(c, 0) + 1
            main_b = {b: sum(1 for p in picks if p["batch"] == b and p["state"] == MAIN[sp["kind"]]) for b in "AB"}
            print(f"  {name:16s} {n_atoms(sp):3d} 원자 전하 {sp['q']:+d} · 주 꼴 고른 것 A {main_b['A']} · B {main_b['B']} · "
                  + " · ".join(f"{a} {c}" for a, c in sorted(cnt.items())), flush=True)
            if not main_b["A"] or not main_b["B"]:
                bad.append(name)
    if bad:
        print("⛔ 주 꼴이 한 묶음에서 하나도 안 나온 종: " + " ".join(bad) + " — K 를 늘리거나 시작을 다시 본다 (조용히 넘어가지 않는다)")
    return 1 if bad else 0


# ── selftest ────────────────────────────────────────────────────────────────
FAKE_XTB = r'''#!{py}
import re, sys, os
a = sys.argv[1:]; L = open(a[0]).read().splitlines(); n = int(L[0]); mode = os.environ.get("FAKE_XTB", "")
open(os.path.abspath(__file__) + ".log", "a").write(" ".join([str(n)] + a[1:]) + "\n")
rows = [l.split() for l in L[2:2 + n]]
if mode == "fail": print("nothing converged"); sys.exit(0)
x = sum(abs(float(r[1])) for r in rows) * 1e-3
e = -10.0 - x if "--opt" in a else -20.0 + 3 * x if "--gxtb" in a else -11.0 - 0.5 * x if "--cpcmx" in a else -10.5 + 0.5 * x
print("   * xtb version 6.7.1 (edcfbbe) compiled by 'x@y'"); print("| TOTAL ENERGY  %.10f Eh |" % (e + 1.0)); print("| TOTAL ENERGY  %.10f Eh |" % e)
if mode == "noscore" and "--gxtb" in a: sys.exit(1)
if "--opt" in a:
    for r in rows: r[1] = "%.6f" % (float(r[1]) + 0.5)
    if mode == "proton":
        h = next(i for i, r in enumerate(rows) if r[0] == "H"); rows[h][1] = str(float(rows[h][1]) + 9.0)
    open("xtbopt.xyz", "w").write("\n".join([str(n), "x"] + [" ".join(r) for r in rows]) + "\n")
    print("GEOMETRY OPTIMIZATION CONVERGED" if mode != "short" else "FAILED TO CONVERGE GEOMETRY OPTIMIZATION")
'''


def fake_ligand(sp, seed):
    """rdkit 없이 — 카복실 토막 (n = 1 아이소부티르산 이온 꼴) 을 난수로 조금 비튼 것."""
    rng = random.Random(seed)
    a = methyl([-2.03, 1.44, 0.0], [-0.33, 0.94, 0.0], start=rng.uniform(0, 2 * math.pi))
    b = methyl([-2.03, -0.72, 1.25], [-0.33, -0.47, 0.82], start=rng.uniform(0, 2 * math.pi))
    lig = carboxylate([("C", [-1.52, 0.0, 0.0]), ("H", [-1.88, -0.51, -0.89])] + a + b)
    t = rng.uniform(0, 2 * math.pi)
    return lig[:1] + [(e, rot([1.0, 0.0, 0.0], t, p)) for e, p in lig[1:3]] + lig[3:]


def selftest():
    ok = bad = 0
    def chk(c, m):
        nonlocal ok, bad
        print(("  ⭕ " if c else "  ⛔ ") + m)
        ok, bad = ok + bool(c), bad + (not c)
    def refuses(f, exc=ValueError):
        try:
            f()
        except exc:
            return True
        return False
    # ① 이름 · 전하 · 원자 수
    p = parse_name("zn_paa3rr_m"); q = parse_name("i3_paa3mm_m"); r = parse_name("paa1_h")
    chk((p["kind"], p["n"], p["tact"], p["state"], p["q"]) == ("ZnL", 3, "rr", "m", 1) and q["q"] == -2 and r["q"] == 0,
        "이름 읽기: Zn 착물 +1 · I₃⁻ 짝 −2 · 중성 토막 0")
    chk(n_atoms(parse_name("paa3rr_h")) == 32 and n_atoms(p) == 47 and n_atoms(parse_name("i3_paa1_h")) == 17, "원자 수: C₁₀H₁₆O₆ 32 · [Zn(H₂O)₅(–COO⁻)]⁺ 47 · 아이소부티르산 + I₃⁻ 17")
    chk(all(refuses(lambda x=x: parse_name(x)) for x in ("paa3_m", "paa5rrrr_h", "pvdf3_h", "zn_paa3rr_x", "paa2rr_m", "paa_h", "")), "⛔음성: 모르는 이름 · 안 맞는 배열 · 다섯 단위 · PVDF 를 거부")
    chk(len(names((1, 2, 3, 4))) == 42 and len(names((1, 2, 3), "first")) == 18 and all(parse_name(x) for x in names((1, 2, 3, 4))), "종 목록: 전부 42 · 짧은 판 18 · 이름이 다 읽힌다")
    # ② 씨앗
    s = [seed_of("paa3rr_h", b, k) for b in "AB" for k in range(12)]
    chk(len(set(s)) == 24 and seed_of("paa3rr_h", "A", 0) == s[0] and seed_of("paa3rr_m", "A", 0) != s[0], "씨앗: 묶음 · 번호마다 다르고 다시 불러도 같다")
    # ③ 놓기
    rng = random.Random(5)
    lig = fake_ligand(None, 3)
    z = put_zn(lig, rng); sh = shell(z)
    chk(len(z) == len(lig) + 16 and sh["cn"] == 6 and sh["carboxyl_o"] == 1 and pattern("ZnL", z) == "cn6_l1", "Zn 놓기: 첫 껍질 여섯 · 토막 산소 하나")
    chk(all(dist(z[0][1], p_) > 2.65 for i, (e, p_) in enumerate(z[1:1 + len(lig)]) if i != 1 and e != "H"), "Zn 이 토막의 다른 무거운 원자와 2.65 Å 넘게 떨어져 있다")
    # C–O 축 위에 탄소 하나 — 비틀어도 Zn 에서 늘 1.7 Å 라 놓을 자리가 없다
    axis = unit(sub(lig[1][1], lig[0][1]))
    blocked = lig + [("C", add(lig[1][1], mul(axis, 1.6)))]
    chk(refuses(lambda: put_zn(blocked, random.Random(1)), RuntimeError), "⛔음성: Zn 자리를 토막의 다른 원자가 막으면 멈춘다")
    acid = [("C", [0.0, 0.0, 0.0]), ("O", [1.21, 0.0, 0.0]), ("O", [-0.68, 1.17, 0.0]), ("H", [-1.65, 1.17, 0.0]), ("H", [-0.55, -0.95, 0.0])]      # 폼산
    trial = [put_i3(acid, random.Random(i)) for i in range(40)]
    def tight(at):                                   # 도구의 셈과 따로 — 짝마다 손으로 정한 닿는 거리
        need = [3.70, 3.50, 3.50, 2.65, 3.05]
        return min(dist(p_, at[i][1]) - need[i] for e, p_ in at if e == "I" for i in range(5))
    chk(all(0.0 <= tight(q_) < 0.05 for q_ in trial) and all(pattern("I3L", q_) == "i3" for q_ in trial), "I₃⁻ 놓기: 마흔 번 다 막 닿는다 (겹치지도 떨어지지도 않는다 · O–H 는 따로)")
    chk(len({tuple(round(x_, 1) for x_ in q_[-2][1]) for q_ in trial}) > 35 and all(abs(dist(q_[-1][1], q_[-2][1]) - 2.93) < 1e-9 and abs(dist(q_[-1][1], q_[-3][1]) - 5.86) < 1e-9 for q_ in trial), "I₃⁻ 는 곧고 (2.93 Å 둘) 자리가 난수마다 다르다")
    i3 = put_i3(lig, rng)
    # ④ 꼴 · 버리는 까닭
    chk(state_of("ZnL", z, z) == "cn6_l1" and state_of("ZnL", z, None) == "✗ 이완 실패", "꼴은 이완된 구조에서 · ⛔음성: 이완 실패")
    w_out = [(e, add(p_, mul(z[1 + len(lig)][1], 0.9)) if 1 + len(lig) <= i < 4 + len(lig) else p_) for i, (e, p_) in enumerate(z)]
    chk(state_of("ZnL", z, w_out) == "cn5_l1", "⛔음성: 물 하나가 둘째 껍질로 나가면 다른 꼴 (cn5) 로 갈린다")
    hs = [i for i, (e, _) in enumerate(z) if e == "H"]
    moved = [(e, add(p_, [9.0, 0.0, 0.0]) if i == hs[-1] else p_) for i, (e, p_) in enumerate(z)]
    chk(state_of("ZnL", z, moved) == "✗ 양성자 이동", "⛔음성: 물의 양성자가 떨어지면 버린다")
    ch3 = next(i for i in range(3, len(lig)) if lig[i][0] == "C")
    broke = [(e, add(p_, [0.0, 0.0, -6.0]) if i == ch3 else p_) for i, (e, p_) in enumerate(lig)]
    chk(state_of("L", lig, broke) == "✗ 결합이 바뀜", "⛔음성: 등뼈 결합이 끊기면 버린다")
    at_c = lambda r_: acid + [("O", [0.0, 0.0, r_])]           # 카복실 탄소 위에서 다가오는 산소
    chk(state_of("L", at_c(3.0), at_c(1.9)) == "✗ 반쯤 붙음 (C···O)" and state_of("L", at_c(3.0), at_c(2.6)) == "free" and not squeezed(acid) and not squeezed(z)
        and not squeezed([("C", [0.0, 0.0, 0.0]), ("O", [1.26, 0.0, 0.0]), ("O", [1.26 * math.cos(2.06), 1.26 * math.sin(2.06), 0.0])]), "⛔음성: 산소가 카복실 탄소에 1.9 Å 로 붙으면 버린다 (2.6 Å · –COO⁻ 안의 두 산소 2.16 Å · Zn 껍질의 물은 괜찮다)")
    pulled = i3[:-1] + [("I", add(i3[-1][1], mul(unit(sub(i3[-1][1], i3[-2][1])), 0.8)))]      # 끝 요오드를 축을 따라 0.8 Å 더 (2.93 → 3.73)
    chk(state_of("I3L", i3, pulled) == "✗ I₃⁻ 깨짐", "⛔음성: I₃⁻ 가 끊기면 버린다")
    far = [(e, add(p_, [30.0, 0.0, 0.0]) if e == "I" else p_) for e, p_ in i3]
    chk(state_of("I3L", i3, far) == "i3_away", "I₃⁻ 가 떨어져 나가면 따로 센다 (버리지 않는다 — 결과일 수 있다)")
    chk(state_of("L", lig, lig[:-1]) == "✗ 원자가 바뀜", "⛔음성: 원자가 하나 없으면 버린다")
    # ⑤ 겹침 · 고르기
    a1, a2 = fake_ligand(None, 1), acetate()
    rot1 = [(e, rot([0.3, 1.0, 0.2], 1.1, p_)) for e, p_ in a1]
    chk(same((-1.0, a1), (-1.00005, rot1)) and not same((-1.0, a1), (-1.01, rot1)) and not same((-1.0, a1), (-1.0, a2)), "겹침: 돌린 같은 구조 = 겹침 · 에너지가 다르거나 원자가 다르면 아니다")
    b1 = [(e, add(p_, [0.0, 0.0, 0.5]) if i == ch3 else p_) for i, (e, p_) in enumerate(a1)]
    chk(not same((-1.0, a1), (-1.0, b1)), "⛔음성: 에너지가 같아도 원자 하나가 0.5 Å 다르면 겹침이 아니다")
    rows = [dict(batch="A", k=0, state="free", e=-1.0, s=-7.0, atoms=a1), dict(batch="A", k=1, state="free", e=-1.00002, s=-7.00001, atoms=rot1),
            dict(batch="A", k=2, state="free", e=-0.9, s=-7.2, atoms=b1), dict(batch="A", k=3, state="✗ 양성자 이동", e=-5.0, s=None, atoms=a1),
            dict(batch="B", k=0, state="free", e=-1.00001, s=-7.0, atoms=a1), dict(batch="B", k=1, state="free", e=-1.8, s=-6.0, atoms=a2)]
    pk = choose(rows, 4)
    chk([(x["tag"], x["k"], x["same_as"]) for x in pk] == [("A1", 2, None), ("A2", 1, None), ("B1", 0, "A2"), ("B2", 1, None)],
        "고르기: 묶음마다 겹침을 지우고 **점수** 가 낮은 것부터 (이완 에너지 차례가 아니다) · 버린 것은 안 고른다 · B 의 같은 구조는 A2 를 가리킨다")
    chk([x["tag"] for x in choose(rows, 1)] == ["A1", "B1"], "고르기: top 1 이면 묶음마다 하나")
    with tempfile.TemporaryDirectory() as t:
        d = write(t, parse_name("paa1_m"), rows, pk, 4, 4, {})
        got = {g["이름표"]: (g["같은_구조"], g.get("file")) for g in d["고른_것"]}
        chk(sorted(os.listdir(os.path.join(t, "paa1_m"))) == ["SEARCH.json", "paa1_m_free_A1.xyz", "paa1_m_free_A2.xyz", "paa1_m_free_B2.xyz"] and got["B1"] == ("A2", None)
            and [g["번호"] for g in d["시작"] if g.get("겹침")] == [0], "쓰기: A 와 같은 B 의 구조는 파일을 또 쓰지 않고 A2 를 가리킨다 · 겹친 시작을 기록한다")
    mix = [dict(batch="A", k=0, state="cn5_l1", e=-9.0, s=-9.0, atoms=w_out), dict(batch="A", k=1, state="cn6_l1", e=-1.0, s=-1.0, atoms=z)]
    chk([(x["state"], x["rank"]) for x in choose(mix, 4)] == [("cn5_l1", 1), ("cn6_l1", 1)], "배위 꼴이 다르면 따로 순위를 매긴다 (낮은 cn5 가 cn6 을 밀어내지 않는다)")
    # ⑥ 두 걸음 — 지어낸 줄로 무엇을 다시 이완하는지 본다
    seen = []
    class Made:                                         # _one 대신 정한 줄을 내는 가짜 일꾼
        def imap_unordered(self, f, jobs, chunksize):
            for _, sp_, how, (b_, k_, a_) in jobs:
                seen.append((how, b_, k_, a_))
                first = {0: ("cn6_l1", -5.0, z), 3: ("cn5_l1", -9.0, w_out), 5: ("cn6_l1", -8.0, z), 6: ("cn6_l1", -7.9, z), 9: ("cn6_l1", -7.0, z)}.get(k_, ("cn6_l1", -1.0 - 0.01 * k_, z))
                st_, s_, at_ = first if a_ is None else ("✗ 양성자 이동", None, a_) if (b_, k_) == ("A", 5) else ("cn6_l1", {0: -5.0, 5: -6.0, 9: -6.5}.get(k_, -1.0), a_)
                yield {"batch": b_, "k": k_, "state": st_, "e": -100.0 - (5 if k_ == 6 else k_), "s": s_, "atoms": at_, "ver": "v"}
    with tempfile.TemporaryDirectory() as t:
        x = os.path.join(t, "xtb"); open(x, "w").write("x")
        r1, r2 = search(x, t, parse_name("zn_paa1_m"), 30, Made(), True)
        one, two_ = seen[:60], seen[60:]
        chk(len(r1) == 60 and all(h == RELAX1 and a_ is None for h, _, _, a_ in one) and [(b_, k_) for _, b_, k_, _ in two_] == [(b_, k_) for b_ in "AB" for k_ in (5, 9, 0)] and all(h == RELAX and a_ is not None for h, _, _, a_ in two_),
            "두 걸음: 서른 개를 다 ALPB 로 · 묶음마다 점수가 낮은 서로 다른 셋만 (겹친 6 은 건너뛴다) 그 구조에서 COSMO 로 다시 · ⛔음성: 점수가 제일 낮아도 다섯 배위면 안 고른다")
        pk = choose(r2, 24); d = write(t, parse_name("zn_paa1_m"), r1, pk, 30, 24, {}, r2)
        chk([(x_["tag"], x_["k"]) for x_ in pk] == [("A1", 9), ("A2", 0), ("B1", 9), ("B2", 5), ("B3", 0)] and "많아야 3 개" in d["두_걸음"]
            and {(g["묶음"], g["번호"]): g["COSMO_뒤"] for g in d["시작"] if "COSMO_뒤" in g} == {(b_, k_): "✗ 양성자 이동" if (b_, k_) == ("A", 5) else "cn6_l1" for b_ in "AB" for k_ in (0, 5, 9)},
            "두 걸음: 고르는 것은 COSMO 로 다시 이완한 것 가운데서만 · 두 걸음의 꼴을 다 적는다 · ⛔음성: 다시 이완하다 양성자가 옮겨 가면 안 고른다")
        n0 = len(seen); search(x, t, parse_name("zn_paa1_m"), 30, Made(), True); n1 = len(seen)
        os.truncate(os.path.join(t, "ROWS_2.jsonl"), os.path.getsize(os.path.join(t, "ROWS_2.jsonl")) - 5); search(x, t, parse_name("zn_paa1_m"), 30, Made(), True)
        chk(n1 == n0 and [(b_, k_) for _, b_, k_, _ in seen[n1:]] == [("B", 0)], "두 걸음 이어 돌리기: 끝난 것은 다시 안 한다 · 둘째 걸음에서 끊긴 하나만 다시 한다")
        n1 = len(seen); search(x, t, parse_name("zn_paa1_m"), 60, Made(), True)
        chk(len(seen) - n1 == 60 + 6 and all(a_ is None for *_, a_ in seen[n1:n1 + 60]) and len(search(x, t, parse_name("zn_paa1_m"), 60, Made(), True)[1]) == 12, "두 걸음에서 시작 수를 두 배로: 늘어난 것만 새로 이완하고 여섯씩 다시 이완한다")
    # ⑦ 가짜 xtb 로 끝까지
    global rd_ligand
    keep = rd_ligand
    try:
        rd_ligand = fake_ligand
        with tempfile.TemporaryDirectory() as t:
            x = os.path.join(t, "xtb"); open(x, "w").write(FAKE_XTB.replace("{py}", sys.executable)); os.chmod(x, 0o755)
            o = os.path.join(t, "out")
            os.environ.pop("FAKE_XTB", None)
            rc = run(x, o, ["paa1_m", "zn_paa1_m", "i3_paa1_m"], 3, 2, 2)
            d = json.load(open(os.path.join(o, "zn_paa1_m", "SEARCH.json"), encoding="utf-8"))
            files = [g for g in os.listdir(os.path.join(o, "zn_paa1_m")) if g.endswith(".xyz")]
            chk(rc == 0 and d["전하"] == 1 and len(d["시작"]) == 6 and len(d["고른_것"]) == 4 and len(files) == 4 and d["xtb"].startswith("6.7.1"),
                "끝까지: 종 셋 · 묶음마다 셋 · 고른 것 넷 · 기록에 xtb 판")
            txt = json.dumps(d, ensure_ascii=False)
            chk("Eh" not in txt and "에너지는 적지 않는다" in txt and not any(isinstance(v, float) for g in d["시작"] + d["고른_것"] for v in g.values()), "기록에 xTB 에너지가 없다 (순위만)")
            calls = open(x + ".log").read().splitlines()
            want = {13: "--chrg -1 ", 29: "--chrg 1 ", 16: "--chrg -2 "}      # 원자 수 → 전하 (토막 · Zn 착물 · 토막 + I₃⁻)
            tail = [c.split("--norestart ", 1)[1] for c in calls]
            chk(len(calls) == 72 and all(want.get(int(c.split()[0]), "?") in c for c in calls) and tail.count("--gfn 2 --opt tight --cosmo water --cycles 600") == 18
                and all(tail.count(f_) == 18 for f_ in ("--gxtb", "--gfn 2 --cpcmx water", "--gfn 2")) and not any("--alpb" in c for c in calls), "xtb 에 종마다 맞는 전하 · 시작마다 COSMO 물 이완 하나와 점수의 단일점 셋")
            wide = lambda n_, tag: sum(abs(p_[0]) for _, p_ in read_xyz(os.path.join(o, n_, next(g["file"] for g in json.load(open(os.path.join(o, n_, "SEARCH.json"), encoding="utf-8"))["고른_것"] if g["이름표"] == tag))))
            chk(all(wide(n_, b_ + "1") < wide(n_, b_ + "2") for n_ in ("zn_paa1_m", "i3_paa1_m") for b_ in "AB"), "순위는 점수로 (가짜 xtb 의 점수는 이완 에너지와 거꾸로 커진다)")
            sums = [(r_["s"], sum(abs(p_[0]) for _, p_ in r_["atoms"]) * 1e-3) for r_ in map(json.loads, open(os.path.join(o, "zn_paa1_m", "ROWS.jsonl"), encoding="utf-8").read().splitlines()[1:])]
            chk(len(sums) == 6 and all(abs(s_ - ((-20.0 + 3 * x_) + (-11.0 - 0.5 * x_) - (-10.5 + 0.5 * x_))) < 1e-7 for s_, x_ in sums), "점수 = g-xTB 기체 + (GFN2 의 CPCM-X 물 − GFN2 기체) · 이완한 구조에서 · 출력의 마지막 에너지")
            d3 = json.load(open(os.path.join(o, "i3_paa1_m", "SEARCH.json"), encoding="utf-8"))
            f3 = [read_xyz(os.path.join(o, "i3_paa1_m", g["file"])) for g in d3["고른_것"]]
            chk(len(f3) == 4 and all(pattern("I3L", q_) == "i3" and contact_gap([x_ for x_ in q_ if x_[0] == "I"], [x_ for x_ in q_ if x_[0] != "I"]) >= -1e-6 for q_ in f3) and d3["전하"] == -2
                and "CPCM-X" in d3["순위의_뜻"] and len({str(q_[-1]) for q_ in f3}) == 4 and {g["이완_뒤"] for g in d3["시작"]} == {"i3"}, "I₃⁻ 종: 시작마다 I₃⁻ 를 닿게 놓고 통째로 이완해 같은 점수로 줄을 세운다")
            f0 = os.path.join(o, "zn_paa1_m", d["고른_것"][0]["file"])
            chk(hashlib.sha256(open(f0, "rb").read()).hexdigest() == d["고른_것"][0]["sha256"] and shell(read_xyz(f0))["cn"] == 6, "쓴 파일 = 기록한 해시 · 첫 껍질 여섯")
            # 이어 돌리기 — 마지막 줄이 쓰다 끊긴 기록에서 남은 것만
            rf, before = os.path.join(o, "zn_paa1_m", "ROWS.jsonl"), open(os.path.join(o, "zn_paa1_m", "SEARCH.json"), "rb").read()
            whole = open(rf, encoding="utf-8").read()
            open(rf, "w", encoding="utf-8").write(whole[:-40])
            open(x + ".log", "w").close()
            rc = run(x, o, ["zn_paa1_m"], 3, 2, 2)
            n1 = len(open(x + ".log").read().splitlines())
            chk(rc == 0 and n1 == 4 and open(os.path.join(o, "zn_paa1_m", "SEARCH.json"), "rb").read() == before and sorted(open(rf, encoding="utf-8").read().splitlines()) == sorted(whole.splitlines()),
                "이어 돌리기: 쓰다 끊긴 시작 하나만 다시 하고 답은 글자 그대로 같다")
            open(x + ".log", "w").close()
            rc = run(x, o, ["zn_paa1_m"], 4, 2, 2)
            chk(rc == 0 and len(open(x + ".log").read().splitlines()) == 8 and json.load(open(os.path.join(o, "zn_paa1_m", "SEARCH.json"), encoding="utf-8"))["K_묶음마다"] == 4, "시작 수를 늘리면 늘어난 둘만 새로 한다")
            y = x + "b"; open(y, "w").write(open(x).read() + "# 다른 판\n"); os.chmod(y, 0o755)
            chk(refuses(lambda: run(y, o, ["zn_paa1_m"], 4, 2, 1)), "⛔음성: 다른 xtb 로 만든 기록은 잇지 않는다")
            open(x + ".log", "w").close()
            rc = run(x, o + "2", ["zn_paa1_m", "paa1_m", "i3_paa1_m"], 10, 2, 2, two_step=True)
            tail = [(int(c.split()[0]), c.split("--norestart ", 1)[1]) for c in open(x + ".log").read().splitlines()]
            how = lambda n_, w_: sum(a_ == n_ and w_ in c for a_, c in tail)
            d = json.load(open(os.path.join(o + "2", "zn_paa1_m", "SEARCH.json"), encoding="utf-8")); g0 = d["고른_것"][0]
            r1, r2 = ({(r_["batch"], r_["k"]): r_ for r_ in map(json.loads, open(os.path.join(o + "2", "zn_paa1_m", f_), encoding="utf-8").read().splitlines()[1:])} for f_ in ("ROWS_1.jsonl", "ROWS_2.jsonl"))
            moved_ = [round(q_[1][0] - p_[1][0], 6) for r_ in r2.values() for p_, q_ in zip(r1[r_["batch"], r_["k"]]["atoms"], r_["atoms"])]
            chk(rc == 0 and [how(29, w_) for w_ in ("--alpb", "--cosmo", "--gxtb")] == [20, 2, 22] and [how(n_, "--alpb") for n_ in (13, 16)] == [0, 0] and [how(n_, "--cosmo") for n_ in (13, 16)] == [20, 20]
                and set(moved_) == {0.5} and [g["묶음_순위"] for g in d["고른_것"]] == [1, 1] and dist(read_xyz(os.path.join(o + "2", "zn_paa1_m", g0["file"]))[0][1], r2["A", g0["번호"]]["atoms"][0][1]) < 1e-5
                and "두_걸음" in d and "두_걸음" not in json.load(open(os.path.join(o + "2", "paa1_m", "SEARCH.json"), encoding="utf-8")),
                "두 걸음 끝까지: Zn 착물 스물은 ALPB · 둘만 COSMO 로 다시 (앞 걸음의 구조에서) · 맨 토막과 I₃⁻ 종은 그대로 COSMO 한 걸음")
            for mode, why in (("fail", "✗ 이완 실패"), ("short", "✗ 이완 실패"), ("noscore", "✗ 점수를 못 냄")):
                os.environ["FAKE_XTB"] = mode
                rc = run(x, o + mode, ["paa1_m"], 2, 2, 1)
                got = {g["이완_뒤"] for g in json.load(open(os.path.join(o + mode, "paa1_m", "SEARCH.json"), encoding="utf-8"))["시작"]}
                os.environ.pop("FAKE_XTB")
                rc2 = run(x, o + mode, ["paa1_m"], 2, 2, 1)
                chk(rc == 1 and got == {why} and rc2 == 0, f"⛔음성: {why[2:]} ({mode}) 이면 고르지 않고 실패로 끝난다 · 다시 부르면 그 시작을 한 번 더 한다")
            os.environ["FAKE_XTB"] = "proton"
            rc = run(x, o + "3", ["zn_paa1_m"], 2, 2, 1)
            d = json.load(open(os.path.join(o + "3", "zn_paa1_m", "SEARCH.json"), encoding="utf-8"))
            chk(rc == 1 and not d["고른_것"] and all(g["이완_뒤"].startswith("✗") for g in d["시작"]), "⛔음성: 결합이 깨진 것만 나오면 고르지 않고 실패로 끝난다")
    finally:
        rd_ligand = keep
        os.environ.pop("FAKE_XTB", None)
    # ⑧ 명령줄 → run
    real, argv, rdk, got = globals()["run"], sys.argv, sys.modules.get("rdkit"), []
    try:
        globals()["run"] = lambda *a_: got.append(a_) or 0
        sys.modules["rdkit"] = type(sys)("rdkit"); sys.modules["rdkit"].__version__ = "0"
        for more in ([], ["--two_step"]):
            sys.argv = ["zn_search.py", "run", "--xtb", "x", "--out", "o", "--species", "zn_paa1_m", "--k", "480"] + more
            main()
    finally:
        globals()["run"] = real; sys.argv = argv
        sys.modules.pop("rdkit") if rdk is None else sys.modules.update(rdkit=rdk)
    chk([a_[-1] for a_ in got] == [False, True] and all(a_[2:6] == (["zn_paa1_m"], 480, 24, 2) for a_ in got), "명령줄: --two_step 을 준 때만 두 걸음 · 종 · 시작 수 · 넘길 수가 그대로 간다")
    # ⑨ RDKit 이 있으면 — 배열을 다른 길 (CIP R/S) 로 확인 · 가운데 단위 · 원자 차례
    try:
        from rdkit import Chem
        from rdkit.Geometry import Point3D
    except ImportError:
        print("  — RDKit 이 없어 배좌 시험 넷은 건너뛴다 (기하 시험은 위에서 다 했다)")
    else:
        got = {}
        for t in ("m", "r"):
            for k in range(6):
                at = rd_ligand(parse_name(f"paa2{t}_h"), k)
                rw = Chem.RWMol(); cf = Chem.Conformer(len(at))
                for i, (e, p_) in enumerate(at):
                    rw.AddAtom(Chem.Atom(e)); cf.SetAtomPosition(i, Point3D(*p_))
                for i, j in bonds(at):
                    rw.AddBond(i, j, Chem.BondType.SINGLE)
                for a_ in rw.GetAtoms():                  # 카복실 C 의 이중 결합: 수소 없는 O 쪽
                    if a_.GetSymbol() == "O" and a_.GetDegree() == 1:
                        rw.GetBondBetweenAtoms(a_.GetIdx(), a_.GetNeighbors()[0].GetIdx()).SetBondType(Chem.BondType.DOUBLE)
                mol = rw.GetMol(); mol.AddConformer(cf); Chem.SanitizeMol(mol); Chem.AssignStereochemistryFrom3D(mol)
                got.setdefault(t, set()).add("".join(sorted(x for _, x in Chem.FindMolChiralCenters(mol, useLegacyImplementation=False))))
        chk(got["m"] == {"RS"} and got["r"] and got["r"] <= {"RR", "SS"}, f"사슬 2: m 은 (R,S) · r 은 (R,R)/(S,S) — {got}")
        okc = True
        for x in ("paa1_m", "paa2r_m", "paa3mm_m", "paa4rrr_m", "paa4mmm_h"):
            sp = parse_name(x); at = rd_ligand(sp, 7)
            okc &= len(at) == n_atoms(sp) and [e for e, _ in at[:3]] == ["C", "O", "O"] and bonded("C", at[0][1], "O", at[1][1]) and bonded("C", at[0][1], "O", at[2][1])
            C = [i for i, (e, _) in enumerate(at) if e == "C"]
            ch = next(i for i in C if i and bonded("C", at[0][1], "C", at[i][1]))
            ends = [i for i in C if i and i != ch and bonded("C", at[ch][1], "C", at[i][1]) and sum(1 for e, p_ in at if e == "H" and bonded("C", at[i][1], "H", p_)) == 3]
            okc &= len(ends) == {1: 2, 2: 1, 3: 0, 4: 0}[sp["n"]]                  # 가운데 단위면 옆에 끝 CH₃ 가 없다 (사슬 3 · 4)
            nh = [sum(1 for e, p_ in at if e == "H" and dist(p_, at[i][1]) < 1.2) for i in (1, 2)]
            okc &= nh == ([0, 0] if sp["state"] == "m" else [0, 1])
        chk(okc, "맨 앞 셋이 가운데 카복실의 C · 붙을 O (수소 없음) · 다른 O — 음이온이면 둘 다 수소 없음 · 원자 수가 맞다")
        out_ = []                                          # –COOH 마다 H–O–C=O 가 안쪽 (0°) 인가 바깥쪽 (180°) 인가 — 도구의 셈과 따로: H 와 C=O 의 O 사이 거리로
        for x, ks in (("paa3rr_h", [276, 614, *range(100, 122)]), ("paa3rr_m", [768, 1030, *range(100, 122)])):      # 앞의 둘씩 = 돌린 H 가 겹쳐서 다시 만든 씨앗 (2026.09 판)
            for k in ks:
                at = rd_ligand(parse_name(x), k)
                for i, (e, p_) in enumerate(at):
                    o_ = [q_ for f, q_ in at if f == "O" and dist(p_, q_) < 1.2] if e == "H" else []
                    if o_:
                        c_ = next(q_ for f, q_ in at if f == "C" and bonded("C", q_, "O", o_[0]))
                        d_ = next(q_ for f, q_ in at if f == "O" and q_ != o_[0] and bonded("C", c_, "O", q_))
                        out_.append((dist(p_, d_), dist(p_, o_[0]), dist(p_, c_), min(dist(p_, q_) for _, q_ in at if q_ not in (p_, o_[0], c_))))
        far = sum(d_ > 3.1 for d_, _, _, _ in out_)              # 안쪽이면 2.4–2.6 Å · 바깥쪽이면 3.2 Å
        chk(len(out_) == 24 * 5 and all(d_ > 3.1 or d_ < 2.7 for d_, _, _, _ in out_) and 25 <= far <= 55 and all(0.9 < o_ < 1.1 and 1.9 < c_ < 2.2 and n_ >= 1.5 for _, o_, c_, n_ in out_),
            f"–COOH 백스물 가운데 {far} 개는 H 가 바깥쪽 (셋에 하나쯤) · 돌려도 O–H 길이와 각은 그대로 · 다른 원자와 안 겹친다")
        chk(rd_ligand(parse_name("paa3rr_h"), 11) == rd_ligand(parse_name("paa3rr_h"), 11) != rd_ligand(parse_name("paa3rr_h"), 12), "같은 씨앗이면 같은 배좌 · 다르면 다른 배좌")
    print(f"  selftest: ⭕ {ok} · ⛔ {bad}")
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", nargs="?", choices=["list", "run"]); ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--xtb"); ap.add_argument("--out"); ap.add_argument("--species", nargs="*")
    ap.add_argument("--n", nargs="*", type=int, choices=[1, 2, 3, 4]); ap.add_argument("--tact", choices=["first", "all"], default="all")
    ap.add_argument("--k", type=int, default=120); ap.add_argument("--top", type=int, default=24, help="묶음마다 쓸 수 (꼴마다)"); ap.add_argument("--jobs", type=int, default=2)
    ap.add_argument("--two_step", action="store_true", help="Zn 착물만: ALPB 물로 다 이완하고 낮은 것 열에 하나만 COSMO 물로 다시")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if a.species and a.n:
        ap.error("--species 와 --n 은 하나만")
    todo = a.species or names(a.n or (1, 2, 3, 4), a.tact)
    if a.cmd == "list":
        for x in todo:
            s = parse_name(x); print(f"  {x:16s} 전하 {s['q']:+d} · 원자 {n_atoms(s)}")
        return 0
    if a.cmd != "run" or not (a.xtb and a.out) or not (a.species or a.n):
        ap.error("run --xtb 절대경로 --out 폴더 (--species … | --n …)")
    if a.k < 2 or a.top < 1:
        ap.error("--k 는 2 이상 · --top 은 1 이상")
    for x in todo:
        parse_name(x)
    from rdkit import __version__ as rdv
    return run(os.path.abspath(a.xtb), os.path.abspath(a.out), todo, a.k, a.top, a.jobs, {"rdkit": rdv}, a.two_step)


if __name__ == "__main__":
    sys.exit(main())
