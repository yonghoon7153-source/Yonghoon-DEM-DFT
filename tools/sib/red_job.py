#!/usr/bin/env python3
"""red_job.py — SIB 환원 차례 · 끝난 ORCA 잡 하나를 읽는다. 표준 라이브러리만 쓴다 (판독기 red_read.py 와 목록 러너 red_list.py 가 함께 쓴다).

  python3 tools/sib/red_job.py --selftest

차례가 규칙이다 (반박 HG): 증거 → 기술 → 물리. 앞에서 걸리면 뒤를 말하지 않는다 — 입력이 틀린 잡을 '전자가 옮겨 앉았다' 로 지우면, 더 낮을 수 있는 후보가 조용히 사라진다.
  증거   실행이 하나 · 실행한 입력 = 봉인한 입력 = 되울린 입력 · ORCA 판 · 영수증과 출력의 지문 · 용매와 유전율 · 좌표와 원소 · 온도 · 열화학의 전자 에너지 = 마지막 에너지 · 이어받은 궤도
  기술   SCF 가 안 풀림 · 이완이 안 끝남 · ORCA 가 꺼짐
  물리   상태 (받기 전 p · 닫힘 b · 끊김 o: · 고비 t: · 전자가 금속에 a) · 이온이 다 붙어 있나 · 표에 없는 결합이 바뀌었나 · 전자가 제자리에 있나
돌려주는 것: {"상태": 좋음 · 옮김 · 탈락 · 애매 · 기술 · 증거 · 없음, "왜": [까닭], "코드", "E", "dG", "G", "꼴", "a": 끝난 좌표, "곁": {…}}
  옮김 = 한 점에서 전자가 다른 자리로 갔다 · 탈락 = 그 분자나 그 상태가 아니다 · 애매 = 사람이 봐야 한다. 증거 · 기술 · 애매 · 없음 은 '모른다' 이지 '아니다' 가 아니다.

⛔ 못 하는 것: 전자 상태가 바닥인지는 모른다 (스핀의 자리와 <S²> 로 볼 뿐이다) · 못 찾은 구조가 있는지 모른다 · 계산 수준이 맞는지 보지 않는다.
"""
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import red_orca as R  # noqa: E402

Z = R.Z
GOOD, MOVED, OUT, HAZY, TECH, BROKEN, NONE = "좋음", "옮김", "탈락", "애매", "기술", "증거", "없음"
UNKNOWN = (HAZY, TECH, BROKEN, NONE)                          # 모르는 것 — 뺄 수도 쓸 수도 없다
END = "****ORCA TERMINATED NORMALLY****"
LIM = {"share": 0.2, "also": 0.5, "graph": 1.30, "new": 1.15, "long": 1.15, "s2": 0.10, "xyz": 2e-5, "seen": 2e-4, "E": 1e-5, "T": 298.15, "acetone": (20.4, 20.6), "basis": 1e-5, "T1": 0.04}
#   share 끊기는 결합이 떨림에서 차지하는 몫의 바닥 · also 함께 늘어난다고 적는 몫 (가장 큰 것의 절반) · graph 표에 없는 결합이 이만큼 늘면 다른 분자다 · new 이보다 가까우면 새 결합이다 · long 몫이 모자라도 이만큼 늘어난 결합이 있으면 사람이 본다
#   s2 <S²> 가 0.75 에서 벗어나도 되는 폭 · xyz 저장한 좌표와 출력 · seen 출력에 찍힌 좌표와 준 좌표 · acetone SMD 아세톤의 유전율 · basis 온전한 기저의 에너지가 더 높으면 다른 상태다 (Eh) · T1 열린 껍질의 CC 에서 이보다 크면 적어 둔다 (막지 않는다)
RAD = {"H": 0.31, "C": 0.76, "O": 0.66, "F": 0.57, "P": 1.07}
R.LEV.update({"m10": (R.MX, 10.0, []), "m65": (R.MX, 65.0, []), "mf": (R.MX, 30.0, []), "vr": (R.VX + ["MORead"], 30.0, []), "mr": (R.MX + ["MORead"], 30.0, []), "c3t": ([w.replace("(T)", "(T1)") for w in R.LEV["c3"][0]], None, []),
              "fp": (["wB97X-D4", "def2-SVPD", "TightSCF", "Opt"], 30.0, ["%geom MaxIter 200 end"]), "fm": (["wB97X-D4", "def2-SVPD", "TightSCF", "Opt"], 30.0, ["%geom MaxIter 200 end"])})
FULL, PUSH, REF = {"vf": None, "mf": None, "vr": "v", "mr": "m"}, ("fp", "fm"), ("vg", "mg", "x3", "x4", "c3", "c3t")      # 온전한 기저의 한 점 (vr · mr = 속껍질 기저의 궤도를 이어받아 다시 낸 것 · 값 = 그 궤도를 내는 수준) · 고비를 양쪽으로 민 것 · 기준 계산 (기체)
R.KO.update({"m10": "M06-2X ε 10", "m65": "M06-2X ε 65", "mf": "M06-2X 온전한 기저", "vr": "온전한 기저 (궤도 이어받음)", "mr": "M06-2X 온전한 기저 (궤도 이어받음)", "c3t": "CCSD(T1)", "fp": "고비에서 앞으로", "fm": "고비에서 뒤로"})
NUMF = set(R.NUM.values())


# ── 글에서 ──────────────────────────────────────────────────────────────────
def one_run(t):
    """(끝 표시까지의 글, 까닭들) — 실행이 하나이고, 끝 표시 뒤에 셈이 이어지지 않나."""
    why, k = [], t.find(END)
    if len(re.findall(r"^\s*INPUT FILE\s*$", t, re.M)) != 1 or len(re.findall(r"Program Version", t)) != 1 or t.count(END) > 1:
        why.append("출력에 실행이 둘 섞여 있다")
    elif k >= 0 and re.search(r"FINAL SINGLE POINT ENERGY|THERMOCHEMISTRY|Total Energy\s+:|CARTESIAN COORDINATES|SPIN POPULATIONS|VIBRATIONAL FREQUENCIES", t[k:]):
        why.append("끝 표시 뒤에 셈이 이어진다")
    return t if k < 0 else t[:k + len(END)], why


def last_energy(t, p, lev):
    """(쓸 에너지, 꼬리표) — 이완이면 정류점 줄 바로 뒤의 것 (수치 진동은 그 뒤에 옮긴 구조의 에너지가 이어진다), 한 점이면 마지막 것."""
    if lev in R.OPTS or lev in PUSH:
        return p["E"], p["E_note"]
    L = re.findall(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)([^\n]*)", t); return (float(L[-1][0]), L[-1][1].strip()) if L else (None, "")


def spins(t, lev):
    """[(원소, 스핀)] — 뢰브딘. 원자 번호가 0 부터 차례대로가 아니면 None."""
    w = "LOEWDIN ATOMIC CHARGES AND SPIN POPULATIONS"; still = lev in NUMF; m = t.rfind("FINAL ENERGY EVALUATION AT THE STATIONARY POINT") if still else -1; k = t.find(w, m) if m >= 0 else -1 if still else t.rfind(w)
    if k < 0:
        return None
    out = []
    for ln in t[k:].split("\n")[2:]:
        m = re.match(r"^\s*(\d+)\s+([A-Z][a-z]?)\s*:?\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)\s*$", ln)
        if not m:
            if out:
                break
            continue
        if int(m[1]) != len(out):
            return None
        out.append((m[2], float(m[4])))
    return out or None


def s2(t, lev):
    """<S²> — 없으면 None. 수치 진동이면 정류점 바로 뒤의 것."""
    k = t.rfind("FINAL ENERGY EVALUATION AT THE STATIONARY POINT") if lev in NUMF else -1; L = re.findall(r"Expectation value of <S\*\*2>\s*:\s*(-?\d+\.\d+)", t[k:] if k >= 0 else t); return None if not L else float(L[0] if k >= 0 else L[-1])


# ── 꼴 ──────────────────────────────────────────────────────────────────────
def graph(at, P):
    """거리로 이은 결합 표 {(i, j): 길이} — 금속은 안 잇는다."""
    n = range(len(at)); return {(i, j): math.dist(P[i], P[j]) for i in n for j in n if i < j and at[i] in RAD and at[j] in RAD and math.dist(P[i], P[j]) < 1.25 * (RAD[at[i]] + RAD[at[j]])}


def share(a, vec, i, j):
    """떨림에서 결합 i–j 가 늘어나는 몫 (0 – 1 · 1 이면 두 원자만 서로 멀어진다)."""
    u = [a[i][1][q] - a[j][1][q] for q in range(3)]; n = math.hypot(*u); N = math.sqrt(sum(c * c for v in vec for c in v))
    return abs(sum((vec[i][q] - vec[j][q]) * u[q] / n for q in range(3))) / (math.sqrt(2) * N)


def seat(k, s, sp):
    """전자가 그 상태의 자리에 있나 → 까닭 또는 None. 금속은 부호가 반대인 것끼리 지워지지 않게 절댓값으로 더한다."""
    M, L = sum(abs(sp[i][1]) for i in s.get("metal") or []), sum(sp[i][1] for i in s["mol"])
    if k == "a":
        return None if sum(sp[i][1] for i in s.get("metal") or []) >= R.RULE["spin_a"] else f"전자가 금속에 있지 않다 (금속 {M:.2f} · 분자 {L:.2f})"
    return None if M < R.RULE["spin_a"] and L >= R.RULE["spin_b"] else f"전자가 분자에 있지 않다 (금속 {M:.2f} · 분자 {L:.2f})"


def body(s, a, ref, broken=False):
    """(안 되는 까닭들, 곁에 적을 것) — 이온이 다 붙어 있나 · 표에 없는 결합이 그대로인가. broken = 끊긴 꼴이면 다른 결합의 변화는 적기만 한다."""
    P, at, bad, note, mine = [p for _, p in a], [e for e, _ in a], [], {}, {tuple(sorted(v[:2])) for v in s["bonds"].values()}
    for m in s.get("metal") or []:
        d = min(math.dist(P[m], P[i]) for i in range(len(at)) if at[i] in ("O", "F"))
        if d > R.RULE["touch"][at[m]]:
            bad.append(f"금속 이온 {at[m]}{m} 이 산소나 F 에서 떨어져 있다 ({d:.2f} Å)")
    far = [f"{at[i]}{i}–{at[j]}{j}" for (i, j), r in ref.items() if (i, j) not in mine and math.dist(P[i], P[j]) > LIM["graph"] * r]
    near = [f"{at[i]}{i}–{at[j]}{j}" for i in range(len(at)) for j in range(i + 1, len(at)) if (i, j) not in ref and at[i] in RAD and at[j] in RAD and math.dist(P[i], P[j]) < LIM["new"] * (RAD[at[i]] + RAD[at[j]])]
    if far or near:
        (note.update({"다른_결합": far + near}) if broken else bad.append("표에 없는 결합이 바뀌었다 (" + " · ".join((far + near)[:3]) + ")"))
    return bad, note


def saddle(s, a, vec):
    """고비의 떨림 → (상태, 까닭들, 곁, 애매한가). 가장 많이 늘어나는 결합이 상태의 이름이 된다."""
    P, B = [p for _, p in a], s["bonds"]; W = {q: share(a, vec, i, j) for q, (i, j, _) in B.items()}; top = max(sorted(W), key=W.get); L = {q: math.dist(P[i], P[j]) / r0 for q, (i, j, r0) in B.items()}; note = {"몫": {q: round(w, 3) for q, w in W.items()}}
    also = sorted(q for q in B if q != top and W[q] >= LIM["also"] * W[top])
    if also:
        note["함께"] = also
    if W[top] < LIM["share"]:
        w = max(L, key=L.get); far = L[w] > LIM["long"]; return "t:" + top, [f"떨림이 결합을 늘리지 않는다 (가장 큰 몫 {W[top]:.2f} · {top})" + (f" — 그런데 {w} 가 {L[w]:.2f} 배 늘어나 있다" if far else "")], note, far
    past = sorted(q for q in B if q != top and q not in also and L[q] > R.RULE["broken"])
    return "t:" + top, [f"이미 다른 결합 ({' · '.join(past)}) 이 끊긴 둘째 단계의 고비다"] if past else [], note, False


def push_xyz(a, vec, sign, step):
    """고비를 허수 떨림을 따라 민 좌표 — 가장 많이 움직이는 원자가 step (Å) 움직인다."""
    k = step / max(math.hypot(*u) for u in vec) * sign; return [(e, [p[q] + k * u[q] for q in range(3)]) for (e, p), u in zip(a, vec)]


# ── 증거 ────────────────────────────────────────────────────────────────────
class Seals:
    """결과 폴더의 지문 목록 — 올린 사본은 이름을 가려 출력의 지문이 영수증과 달라진다. 원본의 목록이 영수증과 같고 사본의 목록이 지금 파일과 같을 때만 같은 출력으로 본다."""
    def __init__(self, work):
        self.work = work; self.L = []
        for k in ("RAW_SHA256SUMS", "SHA256SUMS"):
            p = os.path.join(work, k); self.L.append({ln[66:]: ln[:64] for ln in open(p, encoding="utf-8").read().splitlines()} if os.path.exists(p) else {})

    def same(self, n, rec):
        f = f"{n}/{n}.out"; h = R.sha(os.path.join(self.work, f)); return bool(rec.get("out_sha256")) and (h == rec["out_sha256"] or (self.L[0].get(f) == rec["out_sha256"] and self.L[1].get(f) == h))


def evidence(t, p, exe, want, lev, s, x, geom=None):
    """잡 하나의 증거 → 깨진 까닭들. t = 끝 표시까지의 글 · exe = 실행한 입력 · want = 봉인한 (또는 규칙이 다시 지은) 입력 · geom = 한 점에 준 좌표."""
    why, eps, E = [], R.LEV["v" if lev == "lam" else lev][1], [float(v) for v in re.findall(r"Epsilon\s+\.\.\.\s+([\d.]+)", t)]
    if Z.strip_added(exe) != want:
        why.append("실행한 입력이 봉인한 것과 다르다")
    if p["version"] != Z.VERSION:
        why.append(f"ORCA 판이 {p['version']} (봉인 {Z.VERSION})")
    if p["echo"] is None or [ln.strip() for ln in p["echo"]] != [ln.strip() for ln in exe.rstrip("\n").split("\n")]:
        why.append("출력이 되울린 입력이 실행한 입력과 다르다")
    if not p["normal"]:                                        # 끝까지 못 간 출력에는 아래의 줄들이 없을 수 있다 — 기술의 까닭으로 읽는다
        return why
    if x["kind"] == "z":
        w = re.search(r"^\s*Solvent:\s+\.\.\.\s+(\S+)", t, re.M)
        if not p["smd"] or not w or w[1].upper() != "ACETONE" or not E or any(not LIM["acetone"][0] <= v <= LIM["acetone"][1] for v in E):
            why.append("용매가 SMD 의 아세톤이라는 증거가 없다")
    elif eps:
        if not p["solv"]:
            why.append("용매 절이 안 보인다")
        if not E:
            why.append("유전율이 출력에 안 보인다")
        elif any(abs(v - eps) > 0.05 for v in E):
            why.append(f"유전율이 {sorted(set(E))} 로 들어갔다 (적은 값 {eps})")
    elif p["solv"] or E:
        why.append("기체로 내야 할 잡에 용매가 들어갔다")
    a = p["geom"] or p["geom_last"]
    if not a or [e for e, _ in a] != s["atoms"]:
        why.append("좌표나 원소가 그 종의 것이 아니다")
    elif geom is not None and max(math.dist(u[1], v[1]) for u, v in zip(a, geom)) > LIM["seen"]:
        why.append("출력에 찍힌 좌표가 준 좌표와 다르다")
    if (lev in R.OPTS or lev in PUSH) and p["converged"] and p["E"] is None:
        why.append("정류점의 에너지 줄이 없다")
    if lev in R.OPTS and p["converged"]:
        if p["T"] is None or abs(p["T"] - LIM["T"]) > 0.01 or str(p["quasi"]).lower() != "true":
            why.append(f"온도나 낮은 진동의 셈이 다르다 ({p['T']} K · {p['quasi']})")
        if p["E"] is not None and (p["E_th"] is None or abs(p["E_th"] - p["E"]) > LIM["E"]):
            why.append("열화학의 전자 에너지가 정류점의 에너지와 다르다")
    return why


def technical(t, p, rec, lev):
    """계산이 안 된 까닭 → (코드, 말) 또는 None."""
    if not p["normal"] or rec.get("rc", 0) != 0:
        c, ko = Z.why_failed(t, p, rec.get("rc")); m = R.ABORT.search(t)
        if m and c in ("unknown", "hessian"):
            c, ko = ("cpscf", "진동을 구하는 식 (CP-SCF) 이 안 풀려 꺼졌다 — 수치 진동으로 다시 낸다") if R.CPSCF in t and lev in R.NUM else ("abort", f"ORCA 가 계산하다 스스로 꺼졌다 ({m[1].strip()[:40]})")
        return c, ko
    E, note = last_energy(t, p, lev)
    if (lev in R.OPTS or lev in PUSH) and not p["converged"]:
        return "noopt", "이완이 안 끝났다"
    if E is None or not math.isfinite(E):
        return "scf", "에너지 줄이 없다"
    return ("scf", f"SCF 가 덜 풀린 에너지다 ({note[:40]})") if note else None


def read(n, lev, folder, s, x, want, seals, geom=None, state=None, ref=None):
    """잡 하나 → 사전. geom = 한 점에 준 좌표 · state = 그 구조의 상태 (한 점에서 전자의 자리를 본다) · ref = 받기 전 꼴의 결합 표 (구조를 푼 잡과 밀기)."""
    d = os.path.join(folder, n); f = os.path.join(d, n + ".out"); r = {"잡": n, "상태": NONE, "왜": [], "코드": None, "E": None, "꼴": None, "곁": {}}; rec = R.load(os.path.join(d, "receipt.json"))
    if not rec or rec.get("state") not in ("done", "failed"):
        return r
    try:
        raw, exe = open(f, encoding="utf-8", errors="replace").read(), open(os.path.join(d, n + ".inp"), encoding="ascii").read()
    except OSError:
        r.update(상태=BROKEN, 왜=["출력이나 입력 파일이 없다"], 코드="evidence"); return r
    t, why = one_run(raw); p = Z.parse_out(t); r["영수증"] = {k: rec.get(k) for k in ("gbw_sha256", "앞_gbw_sha256")}
    if not seals.same(n, rec):
        why.append("출력이 영수증을 쓴 뒤 바뀌었거나 영수증에 지문이 없다")
    why += evidence(t, p, exe, want, lev, s, x, geom)
    if p["normal"] and rec.get("state") == "failed" and rec.get("rc", 0) == 0 and rec.get("code") in ("tampered", "version", "solvent"):
        why.append(f"러너가 이미 못 쓴다고 적었다 ({rec.get('code')})")
    if FULL.get(lev) and p["normal"] and "INITIAL GUESS: MOREAD" not in t:
        why.append("궤도를 이어받은 자취가 출력에 없다")
    if why:
        r.update(상태=BROKEN, 왜=why, 코드="evidence"); return r
    w = technical(t, p, rec, lev)
    if w:
        r.update(상태=TECH, 왜=[w[1]], 코드=w[0]); return r
    r["E"] = last_energy(t, p, lev)[0]; a = r["a"] = p["geom"] or p["geom_last"]; sp = None
    if lev[0] in "cx":                                         # 하트리–폭 몫과 상관 몫을 가른다 (상관만 넓힌다)
        h = re.findall(r"^Total Energy\s+:\s+(-?\d+\.\d+)\s+Eh", t, re.M); r["E_hf"] = float(h[-1]) if h else None; q = re.findall(r"^\s*T1 diagnostic\s+\.\.\.\s+(\d+\.\d+)", t, re.M); r["곁"].update({"T1": float(q[-1])} if q else {})
        if r["E_hf"] is None:
            r.update(상태=BROKEN, 왜=["하트리–폭 에너지 줄이 없다"], 코드="evidence"); return r
    if x["mult"] > 1 and lev != "lam":
        sp = spins(t, lev); q = r["곁"]["S2"] = s2(t, lev)
        if not sp or [e for e, _ in sp] != s["atoms"]:
            r.update(상태=BROKEN, 왜=["스핀 절을 못 읽었거나 원소의 차례가 다르다"], 코드="spin"); return r
        if q is not None and abs(q - 0.75) > LIM["s2"]:
            r.update(상태=HAZY, 왜=[f"스핀이 섞였다 (<S²> {q:.2f} · 이상값 0.75)"], 코드="s2"); return r
    if lev in PUSH:
        return pushed(r, s, x, a, sp, ref)
    if lev not in R.OPTS:
        k = seat(state, s, sp) if sp and s.get("metal") and state and state != "p" else None
        r.update(상태=MOVED, 왜=[k], 코드="state") if k else r.update(상태=GOOD); return r
    return shaped(r, s, x, lev, t, p, a, sp, ref, d)


def shaped(r, s, x, lev, t, p, a, sp, ref, d):
    """구조를 푼 잡 — 진동 · 열화학 · 저장한 좌표를 보고 상태를 가른다."""
    n = r["잡"]; bad = lambda w, c="evidence": r.update(상태=BROKEN, 왜=[w], 코드=c) or r
    if not p["freq"] or len(p["freq"]) != 3 * len(a) or p["G"] is None or p["srot"] is None or p["srot1"] is None:
        return bad("진동 · 열화학 절을 못 읽었다", "hessian")
    f = os.path.join(d, n + "_final.xyz"); b = None             # 러너는 자격이 있는 구조만 좌표 파일로 남긴다 — 없는 것은 상태를 본 뒤에 따진다
    if os.path.exists(f):
        try:
            b = R.read_xyz(f)
        except (R.Refuse, ValueError, IndexError):
            return bad("끝난 좌표 파일이 깨졌다")
        if [e for e, _ in b] != [e for e, _ in a] or max(math.dist(u[1], v[1]) for u, v in zip(a, b)) > LIM["xyz"]:
            return bad("저장된 좌표가 출력의 마지막 구조와 다르다")
    r["G"] = p["G"] + p["srot"] - p["srot1"]; r["dG"] = r["G"] - r["E"]; r["vmin"] = min(p["freq"]); r["a"] = b or a
    if not math.isfinite(r["G"]):
        return bad("열화학의 수가 수가 아니다")
    out = lambda w, k=None: r.update(상태=OUT, 왜=w, 코드="state", 꼴=k) or r; neg = [v for v in p["freq"] if v < 0]; plain = [v for _, v in sp] if sp else None
    if x["kind"] == "t":
        if not neg or min(neg) > R.RULE["imag_ts"] or sum(v < R.RULE["imag_min"] for v in neg) != 1:
            return out([f"허수 진동이 하나가 아니다 ({[round(v) for v in neg][:3]})"])
        k, w, note, hazy = saddle(s, a, R.mode_vector(t, len(a))); r["곁"].update(note); r["꼴"] = k
        if hazy:
            r.update(상태=HAZY, 왜=w, 코드="share"); return r
        w += [q for q in [seat(k, s, sp)] if q and s.get("metal")]
    else:
        k, z = R.state_of(s, x, R.shape(s, a, plain), p["freq"], None, a); w = [z] if k == "x" else []; r["꼴"] = None if k == "x" else k
        if k[:2] == "o:" and s.get("metal"):
            w += [q for q in [seat(k, s, sp)] if q]
        if k == "b" and s.get("metal"):
            w += [q for q in [seat(k, s, sp)] if q]
    b_, note = body(s, a, ref, k[:2] in ("o:", "zo")) if ref is not None else ([], {}); r["곁"].update(note); w += b_
    if w:
        return out(w, r["꼴"])
    if b is None:
        return bad("끝난 좌표 파일이 없다")
    r["상태"] = GOOD; return r


def pushed(r, s, x, a, sp, ref):
    """민 구조의 끝 — 닫힌 꼴인가, 어느 결합이 끊긴 꼴인가. 표에 없는 결합이 바뀌었거나 이온 · 전자가 제자리에 없으면 '애매' 다 (잇지 않는다는 증거가 아니다)."""
    sh = R.shape(s, a, [v for _, v in sp]); k = "o:" + "+".join(sh["끊김"]) if sh["끊김"] else "닫힘"; w, note = body(s, a, ref); r["곁"].update(note)
    if s.get("carbonyl"):                                       # 염 (PF₆⁻) 에는 전자를 붙잡은 닫힌 꼴이 없다 — 결합이 다 붙은 것까지만 본다
        q = seat(k, s, sp); w += [q] if q else []
        if k == "닫힘" and not sh["각"] < R.RULE["flat_deg"]:
            w.append(f"닫힌 쪽의 카보닐이 꺾여 있지 않다 (각의 합 {sh['각']:.0f}°)")
    r.update(꼴=k, 상태=HAZY if w else GOOD, 왜=w, 코드="end" if w else None); return r


# ── 시험 ────────────────────────────────────────────────────────────────────
def selftest():
    n = [0, 0]

    def ok(c, m):
        n[0 if c else 1] += 1; print(("  ⭕ " if c else "  ⛔ ") + m)
    HEAD = "        Program Version 6.1.1  -  RELEASE   -\n" + "=" * 40 + "\n                 INPUT FILE\n" + "=" * 40 + "\n"; T = HEAD + "FINAL SINGLE POINT ENERGY      -1.500000000000\n" + END + "\n"
    ok(one_run(T) == (T[:-1], []) and one_run(HEAD)[1] == [], "실행이 하나 · 끝까지 못 간 출력도 하나다"); ok("둘" in one_run(T + T)[1][0] and "둘" in one_run(HEAD + T)[1][0], "⛔음성: 실행이 둘 (앞의 것이 중간에 끊겼어도)")
    ok("이어진다" in one_run(T + "THERMOCHEMISTRY AT 298.15K\n")[1][0] and one_run(T + "TOTAL RUN TIME: 0 days\n<host>\n")[1] == [], "⛔음성: 끝 표시 뒤에 셈이 이어진다 · 걸린 시간이나 가린 이름은 괜찮다")
    p = {"E": -1.0, "E_note": "", "converged": True}; ok(last_energy(T, p, "v") == (-1.5, "") and last_energy(T, p, "g") == (-1.0, "") and last_energy(T, p, "fp")[0] == -1.0, "에너지: 한 점은 마지막 것 · 이완은 정류점 줄 뒤의 것")
    L = "LOEWDIN ATOMIC CHARGES AND SPIN POPULATIONS\n----\n   0 Na:    0.100000   -0.550000\n   1 C :    0.100000    1.550000\nSum of atomic charges : 0.0\n"
    ok(spins(L, "v") == [("Na", -0.55), ("C", 1.55)] and spins(L.replace("   1 C", "   2 C"), "v") is None and spins("x", "v") is None, "스핀: 원소와 함께 읽는다 · ⛔음성: 번호가 건너뛰면 안 읽는다")
    ok(s2("Expectation value of <S**2>     :     0.753210\nExpectation value of <S**2>     :     0.800000", "v") == 0.8 and s2("x", "v") is None, "<S²>: 마지막 것 · 없으면 모른다")
    s = {"atoms": ["Na", "C"], "metal": [0], "mol": [1]}; q = lambda a, b, k="b": seat(k, s, [("Na", a), ("C", b)])
    ok(q(0.1, 0.9) is None and q(0.4999, 0.8) is None and "0.50" in q(0.5, 0.8) and q(0.2, 0.7999) and q(-0.55, 1.55), "자리: 금속 0.5 미만 · 분자 0.8 이상 · ⛔음성: 부호가 반대라고 지워지지 않는다"); ok(q(0.6, 0.4, "a") is None and q(0.4, 0.6, "a") and q(0.1, 0.9, "t:c1") is None and q(0.49, 0.51, "t:c1") and q(0.9, 0.1, "o:c1"), "자리: 전자가 금속에 앉은 꼴은 거꾸로 본다 · 고비와 끊긴 꼴도 본다")
    m2 = {"metal": [0, 1], "mol": [2]}; ok(seat("b", m2, [("Na", 0.65), ("Na", -0.60), ("P", 0.95)]) and seat("b", m2, [("Na", 0.02), ("Na", 0.01), ("P", 0.97)]) is None, "⛔음성: 금속 둘의 스핀이 서로 지워지는 척해도 잡는다")
    # 꼴
    E = R.ECX["b"]; s = {"atoms": [e for e, _ in E], "metal": [0], "mol": list(range(1, 11)), "carbonyl": [1, 2, 3, 6], "bonds": {"c1": [2, 3, 1.33], "e1": [3, 4, 1.44], "c2": [2, 6, 1.33], "e2": [6, 5, 1.44]}}; a = [(e, list(v)) for e, v in E]; o, c = a[1][1], a[2][1]; d = math.dist(o, c); a[0] = ("Na", [o[i] + 2.2 * (o[i] - c[i]) / d for i in range(3)])
    ref = graph([e for e, _ in a], [v for _, v in a]); far = [(e, [v[0] + (0.9 if i == 7 else 0), v[1], v[2]]) for i, (e, v) in enumerate(a)]; off = [("Na", [30.0, 0.0, 0.0])] + a[1:]
    ok(body(s, a, ref) == ([], {}) and "떨어져" in body(s, off, ref)[0][0] and "표에 없는" in body(s, far, ref)[0][0] and body(s, far, ref, True) == ([], {"다른_결합": body(s, far, ref, True)[1]["다른_결합"]}), "몸: 이온이 붙어 있나 · 표에 없는 결합이 그대로인가 · 끊긴 꼴이면 적기만 한다")

    u = [a[5][1][q] - a[7][1][q] for q in range(3)]; d = math.hypot(*u); new = [(e, [v[q] + u[q] * (1 - 0.98 / d) for q in range(3)] if i == 7 else v) for i, (e, v) in enumerate(a)]; ok(a[5][0] in "OC" and a[7][0] == "H" and (5, 7) not in ref and any(f"{a[5][0]}5–H7" in w for w in body(s, new, ref)[0]), "⛔음성: 없던 결합이 생기면 (수소가 옮겨 붙음) 다른 분자다")

    def vec(*w):
        V = [[0.0] * 3 for _ in a]
        for (i, j), z in w:
            u = [a[i][1][k] - a[j][1][k] for k in range(3)]; r = math.hypot(*u); [(V[i].__setitem__(k, V[i][k] + z * u[k] / r), V[j].__setitem__(k, V[j][k] - z * u[k] / r)) for k in range(3)]
        return V
    k, w, note, hazy = saddle(s, a, vec(((2, 3), 1.0))); ok(k == "t:c1" and w == [] and note["몫"]["c1"] == 1.0 and not hazy, "고비: 두 원자만 멀어지는 떨림의 몫은 1 이다"); k, w, note, hazy = saddle(s, a, vec(((2, 3), 1.0), ((2, 6), 0.8))); ok(note.get("함께") == ["c2"] and w == [], "고비: 함께 늘어나는 결합을 적는다")
    V = vec(((2, 3), 0.1)); V[7] = [1.0, 0.0, 0.0]; k, w, note, hazy = saddle(s, a, V); ok(w and not hazy, "⛔음성: 몫이 모자라고 늘어난 결합도 없으면 (꼴만 바뀌는 고비) 고비가 아니다")
    far1 = [(e, [v[i] + (0.35 * (a[3][1][i] - a[2][1][i]) / math.dist(a[3][1], a[2][1]) if j in (3, 4, 5, 7, 8, 9, 10) else 0.0) for i in range(3)]) for j, (e, v) in enumerate(a)]; k, w, note, hazy = saddle(s, far1, V); ok(w and hazy and "늘어나 있다" in w[0], "⛔음성: 몫은 모자란데 결합이 이미 늘어나 있으면 빼지 않고 사람이 본다")
    s3 = dict(s, bonds={**s["bonds"], "c2": [2, 6, 0.9]}); k, w, note, hazy = saddle(s3, a, vec(((2, 3), 1.0))); ok("둘째 단계" in w[0], "⛔음성: 이미 다른 결합이 끊긴 꼴에서 시작하는 고비는 첫 결합의 고비가 아니다")
    b = push_xyz(a, vec(((2, 3), 0.5)), 1, 0.2); ok(abs(max(math.dist(u[1], v[1]) for u, v in zip(a, b)) - 0.2) < 1e-12 and math.dist(b[2][1], b[3][1]) > math.dist(a[2][1], a[3][1]), "밀기: 가장 많이 움직이는 원자가 0.20 Å · 앞은 결합이 늘어나는 쪽이다")
    t = "ORCA finished by error termination in SCF RESPONSE\n" + R.CPSCF; bad = {"normal": False, "converged": True, "freq": None}; ok(technical(t, bad, {"rc": 1}, "g")[0] == "cpscf" and technical(t, bad, {"rc": 1}, "gn")[0] == "abort" and technical("SCF NOT CONVERGED AFTER 300 CYCLES", bad, {"rc": 1}, "v")[0] == "scf", "기술: 진동의 식이 안 풀린 것 (수치 진동으로) · 스스로 꺼진 것 · SCF 가 안 풀린 것을 가른다")
    print(f"통과 {n[0]} · 실패 {n[1]}"); return 1 if n[1] else 0


if __name__ == "__main__":
    sys.exit(selftest() if "--selftest" in sys.argv else (print(__doc__), 0)[1])
