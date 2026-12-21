"""등록 초안 v2 분류 규칙의 합성 확인 — 같은 입력을 옛 규칙 (v1) 에도 넣어 달라진 것을 보인다.

쓰는 법:  python3 -B check_v2.py v1 > out_v1.txt ;  python3 -B check_v2.py v2 > out_v2.txt   (끝 값 0 = FAIL 없음)
[a] 두 판정문 · 사전 공격의 반례와 기대 부류    [b] 강체 기하가 같은 침대에서 상판 위상 훑기
[c] (i) 두 시각 차의 조합    [d] 동시 칼날 조합    [e] 결속 상태 조합    [f] 아무 입력 (따로 적은 단순 판정과 대조)
입력은 모두 합성이다 (런 값 0 · 회수 파일을 읽지 않는다).  길이 단위 = um."""
import random
import sys
from functools import lru_cache
from itertools import product
from math import ceil, pi

import numpy as np

import famdiag_rules_v1 as old
import famdiag_rules_v2 as new
from famdiag_rules_v2 import BOTH, INSEP, MET, NOT, UNK, F, TechError

V2 = sys.argv[1:] != ["v1"]
RHO = 4.85 / 1.64
tally = {"PASS": 0, "FAIL": 0, "기대와 다름": 0}
met_tags = []                              # 두 판정문의 (iii) 충족 반례에 붙은 표지


def report(name, want, got, note=""):
    ok = "PASS" if want == got else "FAIL"
    tally[ok] += 1
    print("  %s | %s | 기대 %s%s%s" % (ok, name, want, "" if ok == "PASS" else " | 얻음 %s" % (got,), note and " | " + note))


def num(x):
    return "%+.4f" % (round(float(x), 4) + 0.0)


# ==== 합성 침대 =====================================================================================
@lru_cache(None)
def top_layers(c, am, common=False):
    """생산자가 심는 한 구의 꼭대기 0.4 um: (꼭대기부터 깊이, 층 점 수, 점 질량, 구당 점 수).
    common = Codex 의 비교용 꼴 (두 상 모두 점 부피 s^3 · 경계 여유 없음)."""
    n = int(ceil((3.0 if am else 0.5) * 2 * c))
    if am:                                 # am_benchmark L3486-3493: (j + 0.5) dx/2 · 상자 단위 float64
        r, um = 3.0 / 20.0, 20.0
        z = (np.arange(-n, n + 1, dtype=np.float64) + 0.5) * ((1.0 / (20 * c)) / 2.0)
        q, edge = z, r * r
    else:                                  # stage4_dev L598-604: k dx/2 · um · float32 · 경계 여유 1e-12
        r, um = 0.5, 1.0
        z = np.arange(-n, n + 1, dtype=np.float32) * ((1.0 / c) / 2.0)
        q, edge = (np.arange(-n, n + 1), n * n) if common else (z, r * r + 1e-12)
    xy = (q[:, None] * q[:, None] + q[None, :] * q[None, :]).ravel()
    cnt = np.array([np.count_nonzero(xy + h * h <= edge) for h in q])
    depth = (r - z.astype(np.float64)) * um
    vol = (0.5 / c) ** 3 if common else 4.0 * pi / 3.0 * (r * um) ** 3 / cnt.sum()
    keep = (cnt > 0) & (depth < 0.4)
    return depth[keep], cnt[keep].astype(np.float64), vol * (RHO if am else 1.0), int(cnt.sum())


def spheres(c, ams, ses, common=False):
    """(알갱이 수, 강체 꼭대기 간격) 목록 → 구름 (깊이, 질량, AM 표시)."""
    g, m, a = [], [], []
    for group, am in ((ams, True), (ses, False)):
        for n, gap in group:
            d, k, mp, _ = top_layers(c, am, common)
            g.append(gap + d)
            m.append(n * k * mp)
            a.append(np.full(len(d), am))
    return np.concatenate(g), np.concatenate(m), np.concatenate(a)


def filled(c, n_am, fill):
    """상판에 닿은 AM n 개 + 나머지 면적을 fill 만큼 채운 SE 평면 층 (가장 실제 침대에 가까운 꼴)."""
    s = 0.5 / c
    d, k, mp, _ = top_layers(c, True)
    t = (np.arange(6) + 0.5) * s
    se = fill * s * (400.0 - n_am * pi * (6.0 * t - t * t))
    return (np.concatenate([d, t]), np.concatenate([n_am * k * mp, se]),
            np.concatenate([np.full(len(d), True), np.full(len(t), False)]))


def layers(*rows):
    """(위 끝, 아래 끝, 질량, AM?) 층들 — 층마다 점 200."""
    g = [a + (b - a) * (np.arange(200) + 0.5) / 200 for a, b, _, _ in rows]
    return (np.concatenate(g), np.concatenate([np.full(200, m / 200) for _, _, m, _ in rows]),
            np.concatenate([np.full(200, bool(am)) for _, _, _, am in rows]))


def grains(c, ams):
    """AM 16 개의 상판 간격 (맨 위 점) — 목록 밖 알갱이는 깊은 곳 1 um."""
    top = float(np.min(top_layers(c, True)[0]))
    out = [gap + top for n, gap in ams for _ in range(n)]
    return out + [1.0] * (16 - len(out))


DEEP = [1.0] * 16
MIX = layers((0.001, 0.25, 0.8, 1), (0.001, 0.25, 0.2, 0))      # 두 상이 같은 깊이 = 표현 몫 0
EVEN = {(v, p): 0.5 for v in (12, 14) for p in (12, 14)}        # 네 몫이 같은 대조


class Seed:
    """한 시드의 두 격자 입력 (합성).  cells 를 주면 네 몫을 그대로 쓴다."""

    def __init__(self, clouds=(MIX, MIX), lid=(15.0, 15.0), gaps=(DEEP, DEEP), mid=((5300,) * 3, (5300,) * 3),
                 ends=(5300, 5881), cells=None, steps=None):
        self.clouds, self.lid, self.gaps = dict(zip((12, 14), clouds)), dict(zip((12, 14), lid)), gaps
        self.rows = {c: [m[0]] + list(m) + [e] for c, m, e in zip((12, 14), mid, ends)}
        self.steps, self.given = steps or new.STEPS, cells

    def cells(self):
        return self.given or (new.cells_v2 if V2 else old.cells)(self.clouds, self.lid)


def control(**kw):
    return Seed(mid=((8098,) * 3, (8078,) * 3), ends=(8098, 8078), **kw)


def read_v1(x, u):
    """v1: 주어진 걸음표를 그대로 믿고 읽은 14c − 12c."""
    out = []
    for c in (12, 14):
        s, t, r = x.steps[c], u * new.HOLD[c], x.rows[c]
        i = next(j for j in range(4) if s[j] <= t <= s[j + 1])
        w = (t - s[i]) / F(s[i + 1] - s[i])
        out.append(((1 - w) * r[i] + w * r[i + 1]) / 10000)
    return out[1] - out[0]


def judge(s, k):
    """한 입력 → {(i), (ii), (iii), (iv)} · 표지 · 재료 숫자."""
    for x in (s, k):
        for c in (12, 14):
            if V2:
                new.trace_gate(c, new.HOLD[c], x.steps[c])
            else:
                old.trace_gate(x.steps[c])
    cs, ck = s.cells(), k.cells()
    if V2:
        d = new.diffs(s.rows[12], s.rows[14])
        i, tags = new.class_i(d, new.diffs(k.rows[12], k.rows[14]), new.diffs(s.rows[12], s.rows[14], new.BREAKS))
        f, h = new.signal(*s.gaps), new.signal(*k.gaps)
        ii, iii = new.one(new.class_ii(f, h)), new.one(new.class_iii(cs, ck, f, h))
        tags = tags + new.tags_ii(f, h) + new.tags_iii(cs, ck, h, None if s.given else new.same_phase(s.clouds, s.lid))
    else:
        d = [read_v1(s, u) for u in new.U]
        i, tags = old.class_i(d, [read_v1(k, u) for u in new.U])
        a, b = (x.gaps + ((0.0, 1.0) if x.given else old.share_change(x.clouds)) for x in (s, k))
        ii = old.class_ii(a, b)
        iii = old.class_iii(cs, ck, ii)
    tags = tags + new.tags_both(i, iii)    # (i) 과 (iii) 이 함께 충족 — v1 L267 에도 있던 표지
    p = new.parts(cs)
    info = {"(i)": "두 시각 차 %+.5f · %+.5f" % tuple(round(float(x), 5) + 0.0 for x in d),
            "(iii)": "rep %s · %s · 구름 몫 %s · %s · 총차 %s" % tuple(num(p[q]) for q in ("rep12", "rep14", "geo12", "geo14", "total"))}
    return {"(i)": i, "(ii)": ii, "(iii)": iii, "(iv)": new.class_iv(i, ii, iii)}, tags, info


def case(name, s, want, k=None, tags=()):
    """want = '(ii) 미충족 · (iii) 분리 불가' 꼴 또는 고정 코드 · tags = 붙어야 하는 표지."""
    want, note = want + "".join(" + " + t for t in tags), ""
    try:
        r, have, info = judge(s, k or control())
        ask = [q for q in r if q in want] or ["(i)"]
        got = " · ".join("%s %s" % (q, r[q]) for q in ask) + "".join(" + " + t for t in have if t in tags)
        note = " · ".join(info[q] for q in ask if q in info)
        if name[:3] == "WFD" and "(iii)" in ask and r["(iii)"] == MET:
            met_tags.append(have)
    except TechError as err:
        got = str(err)
    report(name, want, got, note)


# ==== [a] 반례 ======================================================================================
def part_a():
    print("[a] 두 판정문 · 사전 공격의 반례 (기대 = 12-22 비준 규칙 + 초안 v2)")
    pair = lambda f, *x: [f(c, *x) for c in (12, 14)]                      # noqa: E731  12c · 14c 두 벌
    d12, d14 = 1 / 12, 1 / 14
    print(" (ii) 접촉 신호 — WFD1C-P101 · WFD1A-P201 · PAFD-01 · 02")
    for common, lab in ((False, "생산자 점 부피"), (True, "공통 점 부피")):
        one = control(clouds=pair(spheres, [(1, 0.0)], [(1, 0.0)], common), gaps=tuple(pair(grains, [(1, 0.0)])))
        ams = [(1, 0.017), (4, 0.090)]
        case("WFD1C-P101 강체 기하가 같은 AM 5 + SE 45 (%s) — ΔS 로는 신호" % lab,
             Seed(pair(spheres, ams, [(45, 0.037)], common), gaps=tuple(pair(grains, ams))), "(ii) 미충족 · (iii) 분리 불가", one)
    one = control(clouds=pair(spheres, [(1, 0.0)], [(1, 0.0)]), gaps=tuple(pair(grains, [(1, 0.0)])))
    case("WFD1C-P101 띠 안에서만 움직인 알갱이 (강체 간격 0 → 0.08) = 버리는 경우",
         Seed([spheres(12, [(1, 0.0)], [(40, 0.0)]), spheres(14, [(1, 0.08)], [(40, 0.0)])],
              gaps=(grains(12, [(1, 0.0)]), grains(14, [(1, 0.08)]))), "(ii) 미충족 · (iii) 분리 불가", one)
    fake = [judge(Seed(pair(filled, n, x), gaps=tuple(pair(grains, [(n, 0.0)]))), control())[0]["(ii)"] for n, x in product((4, 8, 12), (0.9, 0.6, 0.3, 0.15))]
    report("PAFD-02 cx01 꼴 12 벌 (닿은 AM 4 · 8 · 12 × SE 채움 0.90 – 0.15 · 강체 기하 같음) 에서 난 (ii) 신호", 0, sum(x != NOT for x in fake))
    for a, b in ((4, 16), (8, 9)):
        case("WFD1A-P201 닿은 AM %d → %d (%d 개가 두 띠를 넘음)" % (a, b, b - a),
             Seed([filled(12, a, 0.6), filled(14, b, 0.6)], gaps=(grains(12, [(a, 0.0)]), grains(14, [(b, 0.0)]))), "(ii) 충족 · (iii) 분리 불가")
    thin = layers((0.105, 0.110, 1.0, 1), (0.105, 0.110, 1.0, 0))
    case("WFD1A-P201 띠 아래 끝이 빈 구름 (곁 보고 0/0)", Seed((thin, thin)), "(ii) 미충족 · (iii) 미충족")
    far = ([0.02] + DEEP[1:], [0.40] + DEEP[1:])
    case("WFD1A-P102 (3) 14c 에서 떨어지기만 한 알갱이", Seed(gaps=far), "(ii) 충족 · (iii) 분리 불가", tags=("14c 에서 떨어짐만",))
    case("WFD1A-P202 접촉 신호가 대조 s101 에만", Seed(), "(ii) 미충족", control(gaps=far), ("대조에만 신호",))
    plain, above = layers((0, 0.1, 2.0, 1), (0, 0.5, 120.0, 0)), layers((0, 0.1, 2.0, 1), (0, 0.5, 120.0, 0), (-0.02, 0, 1.2, 1))
    for p, q in ((0.25, 0.75), (0.5, 0.5), (0, 0)):
        z = ((180 + p) * d12, (210 + q) * d14)
        case("PAFD-01 cx02 상판 위 AM 이 14c 에만 · 위상 %.2f/%.2f" % (p, q), Seed((plain, above), z), "(ii) 미충족 · (iii) 분리 불가",
             control(clouds=(plain, plain), lid=z))

    print(" (i) 두 시각 — WFD1C-P102 · P201 · WFD1A-P102 · P204 · PAFD-05 · 06 · 07")
    flat = (5300,) * 3
    case("WFD1C-P102 차 −0.077 · +0.077 (평균 0)", Seed(mid=(flat, (4190, 5390, 6590))), "(i) 판단 불가", tags=("부호 반전",))
    case("WFD1A-P102 2a 차 −0.0600 · −0.0600 (끝 +0.0581)", Seed(mid=((5600,) * 3, (5000,) * 3)), "(i) 판단 불가", tags=("부호 반전",))
    case("같은 부호로 두 시각 모두 +0.0600", Seed(mid=(flat, (5900,) * 3)), "(i) 미충족")
    for change, slope, want in ((200, -700, "충족"), (300, 700, "판단 불가"), (450, -700, "판단 불가"), (250, -700, "충족"), (500, -700, "판단 불가")):
        y = [[round(5300 + off + F(slope * t, h)) for t in (300, 600, 900)] for h, off in ((990, 0), (1155, change))]
        case("WFD1C-P201 cx04c 저장 앞 이상 차 %.3f · 기울기 %+.2f" % (change / 1e4, slope / 1e4), Seed(mid=y), "(i) " + want)
    seen = {}
    for j in range(400):
        s = Seed(mid=((5300, 5312, 5291), (5550 + j, 5562 - j, 5541)))
        seen.setdefault(judge(s, control())[0]["(i)"], []).append(j)
    print("  참고 | PAFD-05 cx04b 400 쌍 (행 평균 차 = 정확히 1/40): %s — 유리수라 계산 순서에 갈리지 않는다"
          % " · ".join("%s %d (j = %d–%d)" % (q, len(v), v[0], v[-1]) for q, v in sorted(seen.items())))
    case("PAFD-07 cx04d 대조 s101 의 중간 차 +0.028", Seed(), "(i) 판단 불가",
         Seed(mid=((7888, 7908, 7898), (8168, 8188, 8178)), ends=(8098, 8078)), ("대조 기준 아님",))
    case("새 반례 (v2 조수): 두 시각 차 0 · 사이 행만 +0.100", Seed(mid=(flat, (4905, 6300, 4535))), "(i) 충족", tags=("사이 시각 벌어짐",))
    for lab, bad in (("WFD1A-P204 걸음표 20 · 150 · 300 · 400 · 1155", (20, 150, 300, 400, 1155)),
                     ("WFD1C-P203 걸음표 20 · 300 · 750 · 900 · 1155", (20, 300, 750, 900, 1155))):
        case(lab, Seed(steps={12: new.STEPS[12], 14: bad}), "TRACE_STEPS_MISMATCH")

    print("  참고 | WFD1C-P201 F4: 두 걸음의 (AM, 전체) 압력 (1, 1) · (0, 3) → 평균의 비 %.2f (생산자 식) · 비의 평균 %.2f" % ((1 + 0) / (1 + 3), (1 / 1 + 0 / 3) / 2))

    print(" (iii) 교차 분해 — WFD1A-P101 · P102 · P202 · WFD1C-P202 · PAFD-03")
    report("무게 함수 대조 (agy 증거 [2]): 위상 0 · 0.5 에서 깊이 0.5 dx · 1.0 dx 의 무게", "0.2500 0.0625 · 0.1250 0.0000",
           " · ".join("%.4f %.4f" % tuple(new.lid_weight([0.5 * d12, d12], d12, 100 + ph)) for ph in (0.0, 0.5)))
    am_top = layers((0.005, 0.055, 1.0, 1), (0.065, 0.180, 3.0, 0))
    for lab, z in (("같은 높이", (120 * d12, 120 * d12)), ("실제 위상 0 / 0", (123 * d12, 144 * d14)),
                   ("상판 차 +0.0417", (120 * d12, 120.5 * d12)), ("상판 차 +0.1250", (120 * d12, 121.5 * d12))):
        case("WFD1A-P101 1a 깊이 분포가 같은 두 구름 · %s" % lab, Seed((am_top, am_top), z), "(iii) 충족", control(lid=z), ("모순 · 판단 불가",) * (lab == "같은 높이"))
    z = (120.5 * d12, 120.5 * d12 + 0.0625)
    case("WFD1A-P101 1a 강체 기하가 같은 구 (AM 8 + SE 200) · 상판 차 +0.0625 (남은 구름 몫 = 점 격자)",
         Seed(pair(spheres, [(8, 0.0)], [(200, 0.03)]), z), "(iii) 분리 불가", control(lid=z))
    am, low = (0.005, 0.055, 2.0, 1), (0.100, 0.180, 6.0, 0)
    deep, up = layers(am, (0.065, 0.100, 4.0, 0), low), layers(am, (0.005, 0.035, 0.4, 0), (0.065, 0.100, 3.6, 0), low)
    for lab, cl, z in (("deep→up", (deep, up), (10.075, 10.040)), ("up→deep", (up, deep), (10.120, 10.360))):
        case("WFD1A-P101 1b 숨은 실제 기하 차 (%s)" % lab, Seed(cl, z), "(ii) 미충족 · (iii) 분리 불가", control(lid=z))
    z, se_top = (10.145, 10.305), layers((0.032, 0.052, 2.0, 1), (0.0, 0.020, 1.0, 0))
    case("WFD1A-P101 1c 실제 총차 +0.0049", Seed((se_top, se_top), z), "(iii) 미충족", control(lid=z))
    z, inv = (10.0, 10.0), layers((0.065, 0.180, 3.0, 1), (0.005, 0.055, 1.0, 0))
    case("WFD1A-P102 2b 두 rep −0.0758 (끝 +0.0581)", Seed((inv, inv), z), "(iii) 미충족", control(lid=z), ("rep 반대 부호",))
    case("WFD1A-P102 2c 대조 s101 의 rep 이 반대 부호로 큼", Seed((am_top, am_top), z), "(iii) " + BOTH, control(clouds=(inv, inv), lid=z), ("대조 rep 부호 반대",))
    case("WFD1A-P202 대조 s101 의 구름이 바뀜", Seed((am_top, am_top), z), "(iii) 판단 불가", control(clouds=(MIX, am_top), lid=z), ("대조 기준 아님",))

    def two(z, r=1.0):                     # Codex 두 층 구름: 깊이 0.01 (AM) · 0.05 (SE) 를 상자 float32 로 저장
        pos = np.float32((z - np.array([0.01, 0.05])) / 20)
        return z - 20 * pos.astype(np.float64), np.array([r, 1.0]), np.array([True, False])
    for z, want, tag in (((15.0, 15.0), "충족", ()), ((15.07, 15.07), "미충족", ()), ((15.292, 15.292), "미충족", ("rep 반대 부호",)), ((15.0, 15.07), "충족", ())):
        case("WFD1C-P202 두 층 구름 · 상판 %.3f / %.3f" % z, Seed([two(x) for x in z], z), "(iii) " + want, control(lid=z), tag)
    if V2:
        report("두 판정문의 (iii) 충족 반례 %d 개 가운데 '위상 몫' 표지가 붙은 것 (Q14 의 두 읽기가 같은 답)" % len(met_tags), 0, sum("위상 몫" in t for t in met_tags))
    base = layers((0, 0.1, 2.0, 1), (0, 0.1, 24.0, 0), (0.1, 0.5, 96.0, 0))
    moved = layers((0, 0.1, 2.0, 1), (0, 0.05, 20.0, 0), (0.05, 0.1, 4.0, 0), (0.1, 0.5, 96.0, 0))
    for p, q, want in ((0.25, 0.75, INSEP), (0.5, 0.5, INSEP), (0, 0, NOT), (0.75, 0.25, NOT)):
        z = ((180 + p) * d12, (210 + q) * d14)
        case("PAFD-03 cx03 SE 만 상판 쪽 · 위상 %.2f/%.2f" % (p, q), Seed((base, moved), z), "(ii) 미충족 · (iii) " + want, control(clouds=(base, base), lid=z))
    cancel = {(12, 12): 0.10, (14, 12): 0.13, (12, 14): 0.08, (14, 14): 0.11}
    case("새 반례 (v2 조수): 두 rep +0.03 · 두 구름 몫 −0.02 → 실제 총차 +0.01", Seed(cells=cancel), "(iii) 판단 불가", control(cells=EVEN), ("총차 작음",))

    print(" 동시 칼날 — WFD1C-P103 · WFD1A-P203")
    def tops(*dist):                       # 맨 위 점이 함께 문턱에 걸린 AM 둘 · 깊은 AM 14 · SE 점 400 (간격 0.02)
        cl = []
        for c, d in zip((12, 14), dist):
            m = [top_layers(c, True)[2]] * 16 + [top_layers(c, False)[2]] * 400
            cl.append((np.array([d] * 2 + [1.0] * 14 + [0.02] * 400), np.array(m), np.arange(416) < 16))
        return Seed(cl, gaps=tuple([d] * 2 + [1.0] * 14 for d in dist))
    case("WFD1C-P103 1 알갱이 둘이 함께 칼날 (12c 0.0999999996 · 14c 0.30)", tops(0.0999999996, 0.30), "(ii) 판단 불가 · (iii) 판단 불가")
    case("WFD1C-P103 2 두 geo 가 함께 칼날 (0.0250000005)", Seed([two(15.0, r) for r in (0.39358177272426176, 0.4351071789856938)]),
         "(ii) 미충족 · (iii) 판단 불가", control(cells=EVEN))
    edge = ([0.1000000004] + DEEP[1:], [0.40] + DEEP[1:])
    case("WFD1A-P203 3a s202 신호 확실 · s101 만 칼날 → (iii) 은 어느 쪽이든 분리 불가",
         Seed(cells=EVEN, gaps=([0.02] + DEEP[1:], [0.40] + DEEP[1:])), "(ii) 판단 불가 · (iii) 분리 불가", control(cells=EVEN, gaps=edge))
    case("WFD1A-P203 3b s202 칼날 · 구름 몫 0.10 → (iii) 은 어느 쪽이든 분리 불가",
         Seed(cells={(12, 12): 0.1, (14, 12): 0.1, (12, 14): 0.2, (14, 14): 0.2}, gaps=edge), "(ii) 판단 불가 · (iii) 분리 불가", control(cells=EVEN))
    zp = float(np.float32(0.550000011920929))
    lid = zp + 0.10 / 20.0
    print("  참고 | WFD1A-P203 간격 계산 순서: float (상판 − 점)·20 ≤ 0.10 = %s · 상판·20 − 점·20 ≤ 0.10 = %s · 정확한 차는 문턱에서 %.0e um 이내 → 칼날 목록에 든다"
          % ((lid - zp) * 20.0 <= 0.10, lid * 20.0 - zp * 20.0 <= 0.10, 1e-9 if abs(new.gap_pt(lid, zp) - new.NEAR) <= new.KNIFE else 1))

    print(" 결속 · 근거 숫자 — WFD1C-P203 · WFD1A-P301")
    canon, stray = "aa", "bb"              # 정본 목록의 줄 · 다른 판 영수증 (자기 사본 목록과는 맞는다)
    for lab, sha, rows, want in (("정본과 같은 영수증", canon, [canon], "PASS"), ("다른 판 영수증 + 그 판의 목록 사본", stray, [canon], "RECEIPT_SHA_MISMATCH"),
                                 ("정본에 줄이 둘", canon, [canon, canon], "BIND_ROW_NOT_UNIQUE")):
        report("WFD1C-P203 %s" % lab, want, new.bind(sha, rows) if V2 else old.bind(sha, [sha] * len(rows)))
    if V2:
        ses = [top_layers(c, False) for c in (10, 12, 14)]
        report("WFD1A-P301 생산자 그대로 심은 SE: 맨 위 점 간격 · 구당 점 수 (10 · 12 · 14c)", "[0.0, 0.0, 0.0] · [4169, 7145, 11465]",
               "%s · %s" % ([float(x[0].min()) for x in ses], [x[3] for x in ses]))
        cap = pi * 0.1 ** 2 * (1.5 - 0.1) / 3
        report("WFD1A-P301 SE 한 알갱이의 0.10 um 띠 부피 / 연속 값 (12 · 14c)", "0.9662 · 1.0071", " · ".join(
            "%.4f" % (float(np.sum(k * np.clip((0.1 - d + 0.25 / c) / (0.5 / c), 0, 1))) * m / cap) for c, (d, k, m, _) in zip((12, 14), ses[1:])))
        got = [[new.band_side(spheres(c, [(8, 0.0)], [(n, 0.0)]), c) for c in (12, 14)] for n in (100, 200, 400)]
        report("WFD1A-P301 AM 8 + SE 100 · 200 · 400 의 ΔS_0.10 (곁 보고)", "-0.0163 · -0.0169 · -0.0139", " · ".join("%.4f" % (b[0] - a[0]) for a, b in got))
        side = [new.band_side(thin, c) for c in (12, 14)]
        report("WFD1A-P201 빈 띠 끝의 곁 보고: S_0.10 · ν (값 없음 = None · TECH_ERROR 아님)", "0.5000 None · 0.5000 None", " · ".join("%.4f %s" % x for x in side))
        report("WFD1A-P201 받침: 12c 에서 g = 0.11 인 점의 φ_0.10", "0.26", "%.2f" % float(np.clip((0.10 - 0.11 + 0.25 / 12) / (0.5 / 12), 0, 1)))


# ==== [b] 상판 위상 훑기 ============================================================================
def part_b(n=40):
    print("[b] 강체 기하가 같은 두 구름 · 상판 위상 훑기 — 12c %d × 14c %d 위상 (상판 높이 15 + i/(12·%d) · 15 + j/(14·%d) um) · 대조 = 네 몫이 같은 구름" % (n, n, n, n))
    same = lambda *r: (layers(*r),) * 2                                    # noqa: E731
    beds = [("층 | AM 0.005–0.055 · SE 0.065–0.180", same((0.005, 0.055, 1.0, 1), (0.065, 0.180, 3.0, 0)), [(1, 0.005)]),
            ("층 | SE 0–0.020 · AM 0.032–0.052", same((0.032, 0.052, 2.0, 1), (0.0, 0.020, 1.0, 0)), [(1, 0.032)]),
            ("층 | 두 상이 같은 깊이 (0.001–0.250)", (MIX, MIX), [(1, 0.001)])]
    for a, b, lab in (([(1, 0.0)], [(1, 0.0)], "AM 1 · SE 1 (간격 0)"), ([(8, 0.0)], [(200, 0.0)], "AM 8 · SE 200 (간격 0)"),
                      ([(8, 0.03)], [(200, 0.03)], "AM 8 · SE 200 (간격 0.03)"), ([(1, 0.017), (4, 0.09)], [(45, 0.037)], "AM 5 · SE 45 (WFD1C-P101)")):
        beds.append(("구 | " + lab, [spheres(c, a, b) for c in (12, 14)], a))
    for n_am, fill in product((4, 8, 12), (0.9, 0.6, 0.3, 0.15)):
        beds.append(("채움 | AM %d · SE %.2f" % (n_am, fill), [filled(c, n_am, fill) for c in (12, 14)], [(n_am, 0.0)]))
    height = {c: [15.0 + i / (c * float(n)) for i in range(n)] for c in (12, 14)}
    still, total, contact, sway, most, space = new.signal(DEEP, DEEP), {}, 0, 0, 0.0, -1.0
    print("  침대 | (iii): 충족 · 미충족 (그 가운데 rep 반대 부호) · 판단 불가 · 분리 불가 | 최대 |구름 몫| | 격자는 그대로 · 위상만 바꾼 몫 차의 최대 · 0.025 이상인 비율 | 위상은 그대로 · 격자 간격만 바꾼 몫의 범위 | 충족 가운데 '위상 몫' 표지")
    for lab, cl, ams in beds:
        clouds = dict(zip((12, 14), cl))
        own = {(v, p, w): [new.share(clouds[p], 1.0 / v, z * v) for z in height[w]] for v in (12, 14) for p in (12, 14) for w in (12, 14)}
        thick = {(p, w): [new.share(clouds[p], 1.0 / 14, z * w) - new.share(clouds[p], 1.0 / 12, z * w) for z in height[w]] for p in (12, 14) for w in (12, 14)}
        tops = {c: [[new.gap_pt(z / 20, np.float32((z - g) / 20)) for g in (grains(c, ams) if lab[0] != "층" else [ams[0][1]] + DEEP[1:])] for z in height[c]] for c in (12, 14)}
        change = old.share_change(clouds) if not V2 else (0.0, 1.0)
        r, geo = dict.fromkeys((MET, NOT, "반대", UNK, INSEP, "표지"), 0), 0.0
        for i, j in product(range(n), repeat=2):
            f = new.signal(tops[12][i], tops[14][j])
            contact += f.n_in + f.n_out > 0 or f.hi > 0 or abs(change[0]) >= change[1]
            at = {12: i, 14: j}            # v2 = 무게를 대는 격자 v 의 상판 · v1 = 구름 p 의 상판
            cells = {(v, p): own[v, p, v if V2 else p][at[v if V2 else p]] for v in (12, 14) for p in (12, 14)}
            q = new.parts(cells)
            geo = max(geo, abs(q["geo12"]), abs(q["geo14"]))
            if V2:
                res = new.one(new.class_iii(cells, EVEN, still, still))
                tags = new.tags_iii(cells, EVEN, still, [thick[p, w][at[w]] for p in (12, 14) for w in (12, 14)])
                r["반대"] += "rep 반대 부호" in tags
                r["표지"] += res == MET and "위상 몫" in tags
            else:
                res = old.class_iii(cells, EVEN, NOT)
            r[res] += 1
        phase = [abs(a - b) for v in (12, 14) for p in (12, 14) for a, b in product(own[v, p, v], repeat=2)]
        sway += max(phase) >= 0.025
        th = [x for w in thick.values() for x in w]
        print("  %s | %d · %d (%d) · %d · %d | %.4f | %.4f · %.1f %% | %+.4f – %+.4f | %d" % (
            lab, r[MET], r[NOT], r["반대"], r[UNK], r[INSEP], geo, max(phase), 100.0 * sum(x >= 0.025 for x in phase) / len(phase),
            round(min(th), 4) + 0.0, round(max(th), 4) + 0.0, r["표지"]))
        for key, x in r.items():
            total[lab[0], key] = total.get((lab[0], key), 0) + x
        if lab[0] == "채":
            most, space = max(most, 100.0 * r[MET] / n ** 2), max(space, max(th))
    kinds = (("층", "깊이 분포가 같은 층 3 벌"), ("구", "성긴 구 4 벌"), ("채", "SE 로 채운 침대 12 벌"))
    for k, lab in kinds:
        print("  합계 | %s: 충족 %d · 미충족 %d · 판단 불가 %d · 분리 불가 %d / %d" % ((lab,) + tuple(total[k, x] for x in (MET, NOT, UNK, INSEP)) + (sum(total[k, x] for x in (MET, NOT, UNK, INSEP)),)))
    every = len(beds) * n * n
    report("(ii) 접촉 신호가 난 위상 짝 / %d" % every, 0, contact)
    report("깊이 분포가 같은데 (iii) 이 '분리 불가' 인 위상 짝 / %d" % (3 * n * n), 0, total["층", INSEP])
    if V2:
        met, tagged = (sum(total[k, x] for k, _ in kinds) for x in (MET, "표지"))
        tally["기대와 다름"] += 1
        print("  기대와 다름 | 상판 위상만으로 나는 표현 신호: 기대 0 벌 · 얻음 %d / %d 벌 (격자 간격을 그대로 두고 위상만 바꿔도 AM 몫이 0.025 이상 움직인다)" % (sway, len(beds)))
        print("              | (iii) '충족' %d / %d (%.1f %%) · 그 가운데 위상을 고정하면 신호가 남지 않는 것 ('위상 몫' 표지) %d" % (met, every, 100.0 * met / every, tagged))
        print("              | SE 로 채운 침대 12 벌: '충족' %d / 19200 (%.1f %% · 한 벌에서 많아야 %.1f %%) 가운데 위상 몫 %d — 위상을 고정한 격자 간격만의 몫은 가장 커도 %+.4f" % (
            total["채", MET], 100.0 * total["채", MET] / 19200, most, total["채", "표지"], space))


# ==== [c] (i) 의 모든 조합 ===========================================================================
def part_c():
    print("[c] (i) 두 시각 차 (s202) × 두 시각 차 (s101) — 문턱 ±0.025 · ±0.05 와 그 ±1/600000 (보간 눈금) · ±0.0001 옆 · 0 · ±0.01 · ±0.2")
    step = (0, F(1, 600000), -F(1, 600000), F(1, 10000), -F(1, 10000))
    vals = sorted({s * t + e for s in (1, -1) for t in (F(1, 40), F(1, 20)) for e in step} | {F(k, 100) for k in (0, 1, -1, 20, -20)})
    ctrl = [F(0), F(249, 10000), F(1, 40), -F(249, 10000), -F(1, 40)]
    small, holes, table, wrong, other, total, seen = (lambda x: -F(1, 40) < x < F(1, 40)), 0, 0, 0, 0, 0, set()
    for a, b in product(vals, repeat=2):
        line = {"충족": small(a) and small(b), "지속 이동": a >= F(1, 20) and b >= F(1, 20), "부호 반전": a <= -F(1, 40) or b <= -F(1, 40),
                "그 밖": min(a, b) > -F(1, 40) and max(a, b) >= F(1, 40) and min(a, b) < F(1, 20)}
        holes += sum(line.values()) != 1
        want = MET if line["충족"] else NOT if line["지속 이동"] else UNK
        cell = (new.level(a), new.level(b))
        table += {("작음", "작음"): MET, ("큼", "큼"): NOT}.get(cell, UNK) != want     # 초안 §4-2 의 25 칸 표
        for x, y in product(ctrl, repeat=2):
            base = small(x) and small(y)
            tags = ["부호 반전"] * line["부호 반전"] + ["대조 기준 아님"] * (not base)
            total += 1
            got = (new if V2 else old).class_i((a, b), (x, y))
            wrong += got != (want if base else UNK, tags)
            other += got[0] != (want if base else UNK)
        seen.add(cell)
    report("네 줄 (충족 · 지속 이동 · 부호 반전 · 그 밖) 가운데 정확히 하나에 들지 않는 (차, 차) 쌍 / %d" % len(vals) ** 2, 0, holes)
    report("5 × 5 표: 나온 칸 수 · 네 줄과 다른 칸", "25 · 0", "%d · %d" % (len(seen), table))
    report("규칙의 부류가 표와 다른 조합 / %d" % total, 0, other)
    report("규칙의 부류 또는 표지가 표와 다른 조합 / %d" % total, 0, wrong)


# ==== [d] 동시 칼날 ================================================================================
def plain(cells202, cells101, g202, g101):
    """칼날을 모르는 단순 판정 — 규칙 모듈을 쓰지 않고 따로 적었다 (옮긴 입력에 댄다)."""
    s, k, t = cells202, cells101, F(1, 40)
    a, b = (any((x <= F(1, 10) and y > F(1, 4)) or (y <= F(1, 10) and x > F(1, 4)) for x, y in zip(*g)) for g in (g202, g101))
    ii = NOT if not a else BOTH if b else MET
    if a or any(abs(s[v, 14] - s[v, 12]) >= t for v in (12, 14)):
        return ii, INSEP
    r, q = ([c[14, p] - c[12, p] for p in (12, 14)] for c in (s, k))
    if max(r) <= -t or (min(r) > -t and max(r) < t):
        return ii, NOT
    if min(r) < t or s[14, 14] - s[12, 12] < t or b or any(abs(k[v, 14] - k[v, 12]) >= t for v in (12, 14)):
        return ii, UNK
    return ii, MET if max(map(abs, q)) < t else BOTH if min(q) >= t or max(q) <= -t else UNK


def part_d():
    print("[d] 동시 칼날 — 규칙이 적은 '가능한 부류' 를, 원항 (알갱이 간격 · 네 몫) 을 실제로 조금 옮겨 단순 판정에 댄 것과 견준다")
    e, half = F(4, 10 ** 10), {q: F(v) for q, v in EVEN.items()}
    kinds = {"넘음": (F(1, 50), F(2, 5)), "넘음 · 칼날": (F(1, 10) - e, F(2, 5)), "안 넘음 · 칼날": (F(1, 10) + e, F(2, 5)), "깊음": (F(1), F(1))}
    combos = [("넘음",) * a + ("넘음 · 칼날",) * b + ("안 넘음 · 칼날",) * c for a in (0, 1) for b in (0, 1, 2) for c in (0, 1, 2)]

    def four(r12, g12, g14):
        o = F(1, 5)
        return {(12, 12): o, (14, 12): o + r12, (12, 14): o + g12, (14, 14): o + r12 + g14}
    owns = (four(F(0), F(1, 10), F(1, 10)), half, four(F(1, 25), F(0), F(0)))        # 구름 몫 큼 · 표현 없음 · 표현 신호
    bad = split = other = total = 0
    for a, b in product(combos, repeat=2):
        g2, g1 = ([[kinds[x][q] for x in s + ("깊음",)] for q in (0, 1)] for s in (a, b))
        near = [(s, i) for s, g in ((0, a), (1, b)) for i, x in enumerate(g) if "칼날" in x]
        moved = []
        for flip in product((0, 1), repeat=len(near)):
            m = [[list(x) for x in g] for g in (g2, g1)]
            for (s, i), yes in zip(near, flip):
                if yes:
                    m[s][0][i] = F(1, 5) - m[s][0][i]                             # 문턱 0.10 의 반대쪽 같은 거리로
            moved.append(m)
        for own in owns:
            seen = {plain(own, half, m2, m1) for m2, m1 in moved}
            want = tuple(new.one({x[q] for x in seen}) for q in (0, 1))
            if V2:
                f, h = new.signal(*g2), new.signal(*g1)
                got = new.one(new.class_ii(f, h)), new.one(new.class_iii(own, half, f, h))
                alt = new.one(new.class_iii(own, half, f, h, "나"))
                split += alt != got[1]
                other += alt != got[1] and {alt, got[1]} != {UNK, INSEP}
            else:
                ii = old.class_ii((g2[0], g2[1], 0.0, 1.0), (g1[0], g1[1], 0.0, 1.0))
                got = ii, old.class_iii(own, half, ii)
            total, bad = total + 1, bad + (got != want)
    report("(ii) · (iii): 알갱이 칼날 조합 %d 개에서 단순 판정과 다른 답" % total, 0, bad)
    if V2:
        print("  참고 | §4-4 읽기 [가] 와 [나] 가 갈리는 조합 %d / %d — 모두 '분리 불가' ↔ '판단 불가' (다른 갈림 %d) · 충족 목록과 (iv) 는 같다" % (split, total, other))
    t, x = F(1, 40), F(5, 10 ** 10)
    pts = [s * t + d for s in (1, -1) for d in (x, -x, 0)] + [F(0), F(1, 25), -F(1, 25)]
    controls = (half, four(F(3, 50), F(0), F(0)), four(t - x, F(0), F(0)), four(F(0), F(1, 10), F(1, 10)))   # 없음 · 신호 · 칼날 · 구름 바뀜
    rng, still, deep = random.Random(20261222), new.signal(DEEP, DEEP), [DEEP, DEEP]
    inputs = total = unmade = outside = loose = bad = 0
    far, hist = F(0), {}
    for r12, g12, g14 in product(pts, repeat=3):
        cells = four(r12, g12, g14)
        spots, knife = new.patterns(cells)
        if not knife:
            continue
        inputs += 1
        hist[len(knife)] = hist.get(len(knife), 0) + 1
        far = max([far] + [abs(c2[q] - cells[q]) for _, c2 in spots for q in cells])
        for ck in controls:
            made = {plain(c2, c1, deep, deep)[1] for _, c2 in spots for _, c1 in new.patterns(ck)[0]}
            total += 1
            if V2:
                rule = new.class_iii(cells, ck, still, still)
                unmade += made != rule
                loose += new.one(rule) != new.one(new.class_iii(cells, ck, still, still, consistent=False))
            else:
                bad += old.class_iii(cells, ck, NOT) != new.one(made)
        if V2:                             # 거꾸로: 네 셀을 ±2e-9 로 아무렇게나 흔들어 (칼날 아닌 비교는 그대로인 것만) 본다
            keep, first = [c for c in new.COMPARE if c not in knife], spots[0][0]
            rule = new.class_iii(cells, half, still, still)
            for _ in range(120):
                q = {c: v + F(rng.randrange(-2000, 2001), 10 ** 12) for c, v in cells.items()}
                p = new.parts(q)
                if all((p[m] >= t if s == "+" else p[m] <= -t) == first[m, s] for m, s in keep):
                    outside += plain(q, half, deep, deep)[1] not in rule
    print("  네 몫의 조합: 칼날이 걸린 입력 %d (함께 걸린 비교 %s) × 대조 4" % (inputs, " · ".join("%d 개 %d" % (k, hist[k]) for k in sorted(hist))))
    if V2:
        report("(iii): 규칙의 가능한 부류 ≠ 네 몫을 실제로 옮겨 얻은 부류 / %d" % total, 0, unmade)
        report("(iii): 네 몫을 아무렇게나 흔들어 나온 부류가 규칙의 집합 밖", 0, outside)
        print("  참고 | 묶음을 만드는 데 네 몫을 옮긴 최대 거리 %.1e · '네 몫에 모순되지 않는 묶음만' 조건을 빼면 최종 부류가 달라지는 조합 %d / %d" % (float(far), loose, total))
    else:
        report("(iii): 비교를 함께 뒤집어 본 답과 다른 답 / %d" % total, 0, bad)


# ==== [e] 결속 상태 ================================================================================
def part_e():
    print("[e] 결속 상태 → 낼 수 있는 것 — WFD1C-P203 · P204 · WFD1A-P205")
    if not V2:
        print("  (v1 은 '공개 요약' 의 두 계약이 서로 어긋나고 팔 JSON 이 결속 전 회수 묶음에 들어 있다 — 함수로 옮길 한 규칙이 없다)")
        return
    st, bad, leak, n = ("PASS", "TECH_ERROR", "PENDING_BINDING"), 0, 0, {}
    for main in product(st, repeat=4):
        for sel in [None] + list(product(st, repeat=2)):
            got = new.overall(main, sel)
            want = "분류 없음" if "TECH_ERROR" in main else "분류 보류" if "PENDING_BINDING" in main else \
                "분류 (10c 표 포함)" if sel == ("PASS", "PASS") else "분류 (10c 미포함)"
            bad += got != want
            leak += main != ("PASS",) * 4 and new.RELEASE[got] != ("상태 요약",)
            n[got] = n.get(got, 0) + 1
    report("주 네 팔 × 10c 두 팔 상태 %d 조합: 우선순위와 다른 답" % sum(n.values()), 0, bad)
    report("주 네 팔이 모두 PASS 가 아닌데 진단 숫자가 든 출력이 나오는 조합", 0, leak)
    print("  참고 | " + " · ".join("%s %d" % (k, n[k]) for k in sorted(n)) + " — 10c 두 팔의 상태는 주 분류를 막지 않는다")


# ==== [f] 아무 입력 ================================================================================
def part_f(n=20000):
    print("[f] 아무 입력 %d 개 (네 몫 = 0.005 눈금 · 문턱에 자주 걸림 · 간격 = 두 문턱 둘레) — 답이 하나이고, 따로 적은 단순 판정과 같은가" % n)
    rng, words = random.Random(1221), {MET, NOT, UNK, INSEP, BOTH}
    near = [F(k, 100) for k in (-2, 0, 5, 10, 11, 20, 25, 26, 40, 100)]
    odd = differ = knife = 0
    for _ in range(n):
        cells = []
        for _ in "21":
            o = F(rng.randrange(40, 160), 200)
            r, g, h = (F(rng.randrange(-8, 9), 200) for _ in "123")
            cells.append({(12, 12): o, (14, 12): o + r, (12, 14): o + g, (14, 14): o + r + h})
        gaps = [[[rng.choice(near) if k < 2 and rng.random() < 0.5 else F(1) for k in range(16)] for _ in "ab"] for _ in "21"]
        want = plain(cells[0], cells[1], gaps[0], gaps[1])
        if V2:
            f, h = new.signal(*gaps[0]), new.signal(*gaps[1])
            got = new.one(new.class_ii(f, h)), new.one(new.class_iii(cells[0], cells[1], f, h))
            edge = len(f.may) + len(h.may) > 2 or any(new.patterns(c)[1] for c in cells)
        else:
            ii = old.class_ii((gaps[0][0], gaps[0][1], 0.0, 1.0), (gaps[1][0], gaps[1][1], 0.0, 1.0))
            got = ii, old.class_iii(cells[0], cells[1], ii)
            edge = got[0] == UNK or any(new.patterns(c)[1] for c in cells)
        odd += not (set(got) <= words)
        knife += edge
        differ += not edge and got != want
    report("정해진 다섯 낱말 가운데 하나가 아닌 답", 0, odd)
    report("칼날이 안 걸린 입력 %d 개에서 단순 판정과 다른 답" % (n - knife), 0, differ)
    worst = 0.0
    for _ in range(300):                   # 생산자 꼴: 점 → 노드 질량 → 노드마다 상판 무게 (절대 높이) 와 견준다
        v, lid = rng.choice((10, 12, 14)), 15.0 + rng.random()
        z = np.array([lid - rng.uniform(-0.03, 0.30) for _ in range(150)])
        m, am = np.array([rng.uniform(0.1, 3.0) for _ in z]), np.array([rng.random() < 0.4 for _ in z])
        base = np.floor(z * v - 0.5).astype(int)
        fx = z * v - base
        node = np.zeros((2, int(lid * v) + 6))
        for k, w in enumerate((0.5 * (1.5 - fx) ** 2, 0.75 - (fx - 1.0) ** 2, 0.5 * (fx - 0.5) ** 2)):
            np.add.at(node[0], base + k, w * m)
            np.add.at(node[1], (base + k)[am], (w * m)[am])
        c = np.clip(np.arange(node.shape[1]) + 0.5 - lid * v, 0.0, 1.0)
        worst = max(worst, abs(float((c * node[1]).sum() / (c * node[0]).sum()) - new.share((lid - z, m, am), 1.0 / v, lid * v)))
    report("깊이로 센 몫 = 노드 질량으로 센 몫 (무작위 침대 300 벌 · 차 < 1e-12)", True, worst < 1e-12)
    codes = []
    for m in ([0.0, 0.0], [float("nan"), 1.0]):
        try:
            codes.append("%.4f" % new.share((np.array([0.01, 0.05]), np.array(m), np.array([True, False])), 1 / 12, 180.0))
        except TechError as err:
            codes.append(str(err))
    report("분모 0 · 비유한 몫", "ZERO_DENOMINATOR · NONFINITE_MEASURE", " · ".join(codes))


if __name__ == "__main__":
    print("규칙 = 등록 초안 %s · 입력 = 합성만" % ("v2" if V2 else "v1 (옛 규칙 · 견줌용)"))
    part_a()
    part_b()
    part_c()
    part_d()
    part_e()
    part_f()
    print("합계 | PASS %(PASS)d · FAIL %(FAIL)d · 기대와 다름 %(기대와 다름)d" % tally)
    sys.exit(1 if tally["FAIL"] else 0)
