#!/usr/bin/env python3
"""zn_rules.py — Zn 배터리의 낸 값을 읽는 규칙 (개정 10 · 사용자 승인 12-31 16:47 KST). 2 · 3 · 5 · 6 단계의 판독 도구가 함께 쓴다. 표준 라이브러리만 쓴다.

  python3 tools/zn/zn_rules.py check        원장의 개정 10 이 비준돼 있고, 그 수 (machine) 가 여기의 수와 같은가
  python3 tools/zn/zn_rules.py --selftest

규칙의 전문 = 원장 D-2026-12-31-zn-binder-cluster-amend10 의 rules (같은 글: kb/reviews/claude_HD_reconcile_zn_binder_cluster_rules_2026_12_31.md 4 절). 여기 있는 것과 규칙의 번호:
  close · accept · void   확정 기록 (1 · 2) — 읽은 세트의 봉인 · 받은 판독의 지문 · 규칙의 판을 적고, 그것이 다 맞을 때만 다음 단계가 받는다. 덜 끝난 자료로 다시 읽으면 앞의 확정 기록을 못 쓰게 바꾼다 (내용은 그대로 남긴다)
  real · width            수가 아닌 값과 음수인 폭은 거부한다 (3)
  spread · joint          한 종의 훑기 폭 (6) · 두 값의 차에 거는 폭 (7)
  lowest · ways           G 가 똑같은 구조가 여럿일 때 (8) · 고른 구조를 다른 묶음 · 다른 고르기의 최저로 바꿔 보기 (10)
  census                  '떨어졌다' 에 함께 적는 수 (5)

⛔ 못 하는 것: 규칙이 옳은지는 모른다 · 폭은 찾기의 흩어짐이지 방법의 오차가 아니다 · 지문은 뒤에 손댄 것을 잡을 뿐이고 처음부터 잘못 셈한 값은 못 잡는다.
"""
import hashlib
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
EV = 27.211386245988
RULE = "D-2026-12-31-zn-binder-cluster-amend10"
LIMIT, CHARGED = 0.05, 0.10                                                # 순서를 말하는 문턱 (eV) · 전하가 다른 짝
SHIFT = {"2.10": 0.38, "1.39": 0.30}                                       # –COO⁻ 를 두 방향으로 옮겨 보는 크기 (eV) · Zn 반지름 (Å) 마다
HBOND = {"H_to_O_max_A": 2.5, "O_H_O_min_deg": 130, "also_report_deg": 150}      # '물을 사이에 둔 쌍' 의 수소 결합
SULFATE, IODINE, SHAPES = 0.10, 0.001, 2                                   # 황산 이온의 확인 (eV) · 홀로인 I₂ · I₃⁻ 의 어긋남 (eV) · 겉면의 자리를 본 구조의 수
CHAIN_SETS = {"zn_step2a_2026_12_24": "all", "zn_step2d_2026_12_28": "all", "zn_step2e_2026_12_28": ["zn_paa3rr_m"], "zn_step2f_2026_12_29": ["i3_paa2r_h", "i3_paa2r_m", "i3_paa3rr_h", "i3_paa3rr_m"]}
LOWER = "더 낮은 꼴이 남아 있을 수 있다"
SAME = 1e-6                                                                # G 가 '똑같다' 고 보는 차 (Eh)


class Refuse(Exception):
    """받지 않는다 (잘못 준 것 · 다른 규칙의 것)."""


class Hold(Refuse):
    """제대로 준 자료인데 덜 끝났거나 값이 이상해서 지금은 말하지 않는다 → '아직'."""


def ledger(repo=REPO):
    """원장의 개정 10 과 여기의 수를 맞대 본다. 비준되지 않았거나 하나라도 다르면 멈춘다."""
    D = json.load(open(os.path.join(repo, "db/governance/decisions.json"), encoding="utf-8"))["decisions"]; e = next((x for x in D if x["id"] == RULE), {}); m = e.get("machine") or {}
    if e.get("decision_state") != "active" or (e.get("ratification") or {}).get("state") != "ratified":
        raise Refuse(f"{RULE} 이 비준되지 않았다")
    mine = {"limit_eV": LIMIT, "limit_charged_eV": CHARGED, "carboxylate_shift_eV": SHIFT, "shared_water_hbond": HBOND, "sulfate_check_eV": SULFATE, "iodine_reference_eV": IODINE, "esp_min_shapes": SHAPES}
    bad = [k for k, x in mine.items() if m.get(k) != x] + ["chain.sets"] * ((m.get("chain") or {}).get("sets") != CHAIN_SETS)
    if bad:
        raise Refuse("원장의 수와 도구의 수가 다르다: " + " · ".join(bad))
    return e


# ── 확정 기록 (1 · 2) ────────────────────────────────────────────────────────
def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def seal_of(name, repo=REPO):
    """세트의 봉인 = 그 SHA256SUMS 의 지문."""
    return sha(os.path.join(repo, "db/inputs", name, "SHA256SUMS"))


def stamp(doc):
    """확정 기록의 지문 — 지문 자리만 뺀 내용 전체."""
    d = json.loads(json.dumps(doc, ensure_ascii=False)); d["확정"].pop("지문", None)
    return hashlib.sha256(json.dumps(d, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def close(doc, kind, seals, files=()):
    """→ 확정 기록. kind = 무엇의 판독인가 · seals = {세트: 봉인} · files = 받은 판독 파일들."""
    d = {**doc, "확정": {"규칙": RULE, "무엇": kind, "세트": dict(sorted(seals.items())), "받은_판독": {os.path.basename(f): sha(f) for f in files}}}
    d["확정"]["지문"] = stamp(d)
    return d


def accept(path, kind, repo=REPO, doc=None):
    """다음 단계가 받는 문 — 규칙의 판 · 무엇의 판독 · 지문 · 세트의 봉인이 다 맞는 확정 기록만."""
    d, w = json.load(open(path, encoding="utf-8")) if doc is None else doc, os.path.basename(path or "기록"); c = d.get("확정")
    if "무효" in d:
        raise Refuse(f"{w}: 못 쓰게 된 기록이다 ({d['무효'].get('까닭')})")
    if not isinstance(c, dict):
        raise Refuse(f"{w}: 확정 기록이 아니다 — 개정 10 의 도구로 다시 읽는다")
    if c.get("규칙") != RULE or c.get("무엇") != kind:
        raise Refuse(f"{w}: 다른 규칙이나 다른 판독의 기록이다 ({c.get('무엇')} · {c.get('규칙')})")
    if c.get("지문") != stamp(d):
        raise Refuse(f"{w}: 지문이 다르다 — 확정한 뒤에 내용이 바뀌었다")
    for n, h in c["세트"].items():
        if not os.path.exists(os.path.join(repo, "db/inputs", n, "SHA256SUMS")) or seal_of(n, repo) != h:
            raise Refuse(f"{w}: 읽은 세트 {n} 의 봉인이 저장소의 것과 다르다")
    return d


def void(folder, start, kind, names, why):
    """덜 끝난 자료로 다시 읽었을 때 — 같은 판독의 앞선 확정 기록 (folder 의 start*.json) 가운데 세트가 하나라도 겹치는 것을 못 쓰게 바꾼다. → 바꾼 파일 이름들. 내용은 남기고 '확정' 을 '무효' 아래로 옮긴다."""
    out = []
    for f in sorted(os.listdir(folder)):
        p = os.path.join(folder, f)
        if not (f.startswith(start) and f.endswith(".json")):
            continue
        d = json.load(open(p, encoding="utf-8")); c = d.get("확정")
        if not isinstance(c, dict) or c.get("무엇") != kind or not set(c.get("세트") or {}) & set(names):
            continue
        d.pop("확정"); dump(p, {"무효": {"까닭": why, "앞의_확정": c}, **d}); out.append(f)
    return out


def dump(path, doc):
    open(path + ".new", "w", encoding="utf-8").write(json.dumps(doc, ensure_ascii=False, indent=1) + "\n"); os.replace(path + ".new", path)


# ── 수와 폭 (3 · 6 · 7) ──────────────────────────────────────────────────────
def real(x):
    """유한한 수인가 (참/거짓은 수가 아니다)."""
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def width(x, who=""):
    """폭 하나를 받는다 — 못 잰 것 (None) 은 그대로, 수가 아니거나 음수면 거부."""
    if x is not None and (not real(x) or x < 0):
        raise Hold(f"{who}: 훑기 폭이 수가 아니거나 음수다 — 손으로 본다")
    return x


def spread(rec):
    """한 종의 훑기 폭 (eV · 규칙 6) = 두 고르기에서 이완한 구조를 다 모아, 묶음 A 의 가장 낮은 G 와 묶음 B 의 가장 낮은 G 의 차. 한 묶음에 남은 것이 없으면 None. 고른 것이 없는 종 (앞 단계에서 받은 것) 은 거기 적힌 폭."""
    w = list((rec.get("고른_것") or {}).values())
    if not w:
        return width((rec.get("답") or {}).get("폭"), rec.get("종", ""))
    g = {b: [d["묶음의_최저_G"].get(b) for d in w if d["묶음의_최저_G"].get(b) is not None] for b in "AB"}
    if any(not real(x) for v in g.values() for x in v):
        raise Hold(f"{rec.get('종', '')}: 묶음의 최저 G 가 수가 아니다 — 손으로 본다")
    for d in w:                                                            # 판독이 따로 적은 고르기마다의 폭이 제 최저 둘과 맞나 (손댔거나 다른 판이면 안 맞는다)
        a, b, said = d["묶음의_최저_G"].get("A"), d["묶음의_최저_G"].get("B"), width(d.get("훑기_폭_eV"), rec.get("종", ""))
        if "훑기_폭_eV" in d and ((said is None) != (None in (a, b)) or said is not None and abs(said - abs(a - b) * EV) > 1e-6):
            raise Hold(f"{rec.get('종', '')}: 적힌 훑기 폭이 묶음의 최저와 안 맞는다 — 손으로 본다")
    return abs(min(g["A"]) - min(g["B"])) * EV if g["A"] and g["B"] else None


def joint(plus, minus):
    """두 값의 차에 거는 폭 (eV · 규칙 7). plus · minus = 식에 더하는 종 · 빼는 종의 폭 (식에서 지워지는 종은 넣지 않는다).
    못 찾은 더 낮은 구조는 에너지를 낮추기만 하므로 더하는 종끼리 · 빼는 종끼리는 차를 같은 쪽으로 민다. 제곱합의 제곱근과 그 한쪽 합 가운데 큰 것을 쓴다. 하나라도 못 쟀으면 None."""
    p, m = ([width(x) for x in q] for q in (plus, minus))
    return None if None in p + m else max(math.sqrt(sum(x * x for x in p + m)), sum(p), sum(m))


# ── 같은 값 · 다른 고르기 (8 · 10) ──────────────────────────────────────────
def lowest(rows):
    """rows = [(G, E, 이름, …)] → (고른 것, G 가 똑같은 것 모두). 차례는 G · E · 이름 (규칙 8)."""
    r = sorted(rows, key=lambda x: (x[0], x[1], x[2]))
    return r[0], [x for x in r if x[0] - r[0][0] <= SAME]


def ways(rec):
    """고르기 (줄임 · 카드) × 묶음 (A · B) 마다의 최저 구조 → [(G, E, 이름표)] (규칙 10). '값' 은 진동까지 낸 구조마다의 E · G."""
    v, out = rec["값"], {}
    for d in (rec.get("고른_것") or {}).values():
        for b in "AB":
            q = [(v[x]["G"], v[x]["E"], x) for x in d["진동"].get(b, []) if x in v]
            if q:
                g, e, x = min(q); out[x] = (g, e, x)
    return list(out.values())


# ── 떨어진 것의 수 (5) ───────────────────────────────────────────────────────
def census(rec, gone):
    """DFT 로 이완한 구조를 셋다 → {'본_것', '남은_것', '떨어진_것', '다른_꼴', '실패'}. gone(까닭) = 그 글이 '토막이 떠났다' 인가. 허수 모드 · 이완 실패 · 읽지 못한 출력은 실패다."""
    seen = list(dict.fromkeys(x for d in (rec.get("고른_것") or {}).values() for b in "AB" for x in d["이완"].get(b, []))); why = {}
    for k, t in (rec.get("버린_것") or {}).items():
        why[k.split()[-1]] = t
    n = {"본_것": len(seen), "남은_것": 0, "떨어진_것": 0, "다른_꼴": 0, "실패": 0}
    for x in seen:
        t = why.get(x); n["남은_것" if t is None else "떨어진_것" if gone(t) else "다른_꼴" if t.startswith(("꼴이 바뀜", "✗")) else "실패"] += 1
    return n


def told(n):
    """센 수를 한 줄로."""
    return f"이완한 구조 {n['본_것']} 개: 남은 것 {n['남은_것']} · 떨어진 것 {n['떨어진_것']} · 다른 꼴 {n['다른_꼴']} · 실패 {n['실패']}"


def selftest():
    import shutil
    import tempfile
    ok = bad = 0

    def chk(c, m):
        nonlocal ok, bad
        print(("  ⭕ " if c else "  ⛔ ") + m); ok, bad = ok + bool(c), bad + (not c)

    def no(f, word):
        try:
            f()
        except Refuse as e:
            return word in str(e)
        return False
    near = lambda a, b: a is not None and abs(a - b) < 1e-9; nan = float("nan")
    e = ledger(); chk(len(e["rules"]) == 23 and e["machine"]["chain"]["sets"] == CHAIN_SETS, "원장의 개정 10 이 비준돼 있고, 그 수가 도구의 수와 같다")
    T = tempfile.mkdtemp(prefix="zn_rules_")
    try:
        J = lambda p, x: (os.makedirs(os.path.dirname(p), exist_ok=True), open(p, "w", encoding="utf-8").write(json.dumps(x, ensure_ascii=False))); L = os.path.join(T, "db/governance/decisions.json")
        for what, x in (("제안일 뿐이면", {**e, "decision_state": "proposed"}), ("비준 전이면", {**e, "ratification": {"state": "pending"}})):
            J(L, {"decisions": [x]}); chk(no(lambda: ledger(T), "비준되지"), f"⛔음성: 원장이 {what} 멈춘다")
        J(L, {"decisions": []}); chk(no(lambda: ledger(T), "비준되지"), "⛔음성: 원장에 없으면 멈춘다"); m = e["machine"]; hit = []
        for k, x in (("limit_eV", 0.06), ("limit_charged_eV", 0.2), ("carboxylate_shift_eV", {"2.10": 0.38, "1.39": 0.38}), ("shared_water_hbond", {**HBOND, "O_H_O_min_deg": 120}), ("sulfate_check_eV", 0.2), ("iodine_reference_eV", 0.01), ("esp_min_shapes", 1), ("chain", {**m["chain"], "sets": {}})):
            J(L, {"decisions": [{**e, "machine": {**m, k: x}}]}); hit.append(no(lambda: ledger(T), "수가 다르다"))
        chk(all(hit) and len(hit) == 8, "⛔음성: 원장의 수가 하나라도 다르면 멈춘다 (여덟 가지)")
        # 확정 기록
        for n in ("sA", "sB"):
            os.makedirs(os.path.join(T, "db/inputs", n)); open(os.path.join(T, "db/inputs", n, "SHA256SUMS"), "w").write(n)
        S = {n: seal_of(n, T) for n in ("sA", "sB")}; src = os.path.join(T, "read.json"); J(src, {"x": 1}); P = os.path.join(T, "rec"); os.makedirs(P); f = os.path.join(P, "chain_2099_01_01.json"); d = close({"말": "확정", "값": [0.1, -0.3], "글": "–COO⁻"}, "사슬", S, [src]); dump(f, d)
        chk(accept(f, "사슬", T) == d and d["확정"]["받은_판독"] == {"read.json": sha(src)} and d["확정"]["세트"] == S, "확정 기록: 적은 그대로 받는다 (봉인 · 받은 판독의 지문)")
        for what, g, w in (("내용이 바뀌었으면", lambda x: x.update(말="딴말"), "지문이 다르다"), ("값의 끝자리가 바뀌었으면", lambda x: x.update(값=[0.1, -0.31]), "지문이 다르다"), ("규칙의 판이 다르면", lambda x: x["확정"].update(규칙="D-1"), "다른 규칙"), ("확정이 없으면", lambda x: x.pop("확정"), "확정 기록이 아니다")):
            x = json.loads(json.dumps(d)); g(x); dump(f, x); chk(no(lambda: accept(f, "사슬", T), w), f"⛔음성: {what} 안 받는다")
        dump(f, d); chk(no(lambda: accept(f, "순서", T), "다른 판독"), "⛔음성: 다른 판독의 기록이면 안 받는다"); open(os.path.join(T, "db/inputs/sB/SHA256SUMS"), "a").write("+"); r1 = no(lambda: accept(f, "사슬", T), "봉인이"); os.remove(os.path.join(T, "db/inputs/sB/SHA256SUMS")); r2 = no(lambda: accept(f, "사슬", T), "봉인이"); chk(r1 and r2, "⛔음성: 세트의 봉인이 저장소의 것과 다르거나 세트가 없으면 안 받는다")
        open(os.path.join(T, "db/inputs/sB/SHA256SUMS"), "w").write("sB"); others = {"chain_2099_01_02.json": close({"말": "b"}, "사슬", {"sB": S["sB"]}), "chain_x.json": close({"말": "c"}, "순서", S), "order_1.json": close({"말": "d"}, "사슬", S), "chain_old.json": {"말": "옛 기록"}, "chain_z.json": close({"말": "e"}, "사슬", {"sZ": "0"})}
        [dump(os.path.join(P, k), x) for k, x in others.items()]; got = void(P, "chain_", "사슬", ["sA"], "덜 끝났다"); chk(got == ["chain_2099_01_01.json"] and no(lambda: accept(f, "사슬", T), "못 쓰게 된") and json.load(open(f, encoding="utf-8"))["값"] == [0.1, -0.3], "덜 끝난 자료로 다시 읽으면 그 세트를 쓴 앞의 확정 기록을 못 쓰게 바꾼다 (값은 남는다)")
        chk(void(P, "chain_", "사슬", ["sA", "sB"], "x") == ["chain_2099_01_02.json"] and all(json.load(open(os.path.join(P, k), encoding="utf-8")) == others[k] for k in ("chain_x.json", "order_1.json", "chain_old.json", "chain_z.json")), "⛔음성: 다른 판독 · 다른 이름 · 옛 기록 · 세트가 안 겹치는 기록은 건드리지 않는다")
    finally:
        shutil.rmtree(T)
    # 수와 폭
    chk([real(x) for x in (0, -1.5, 3, True, None, nan, float("inf"), "1")] == [True, True, True, False, False, False, False, False], "수: 참/거짓 · 빈칸 · NaN · 무한대 · 글자는 수가 아니다")
    chk(width(None) is None and width(0.0) == 0.0 and all(no(lambda x=x: width(x), "음수다") for x in (-0.01, nan, "0", True)), "⛔음성: 음수나 수가 아닌 폭은 거부한다")
    two = lambda x, y=None: {"고른_것": {k: {"묶음의_최저_G": dict(zip("AB", (None if q is None else q / EV for q in ab)))} for k, ab in zip(("줄임", "카드"), (x, y or x))}}
    chk(near(spread(two((0.0, 0.12), (0.0, 0.05))), 0.05) and near(spread(two((0.10, 0.0), (0.0, 0.10))), 0.0) and near(spread(two((0.0, None), (0.02, 0.05))), 0.05) and near(spread(two((0.07, 0.0))), 0.07), "폭: 두 고르기를 모은 묶음 A 의 최저와 묶음 B 의 최저의 차 (어느 고르기에서 나왔든)")
    chk(spread(two((0.0, None))) is spread(two((None, None), (0.0, None))) is None and spread({"고른_것": {}, "답": {"폭": 0.03}}) == 0.03 and no(lambda: spread(two((0.0, nan))), "수가 아니다") and no(lambda: spread({"종": "x", "답": {"폭": -0.1}}), "음수"), "폭: 한 묶음이 두 고르기에서 다 비었을 때만 '못 쟀다' · ⛔음성: 수가 아니면 거부")
    wr = lambda x, said: {"고른_것": {"카드": {"묶음의_최저_G": {"A": 0.0, "B": None if x is None else x / EV}, "훑기_폭_eV": said}}}
    chk(near(spread(wr(0.05, 0.05)), 0.05) and spread(wr(None, None)) is None and no(lambda: spread(wr(0.05, -0.05)), "음수") and all(no(lambda a=a, b=b: spread(wr(a, b)), "안 맞는다") for a, b in ((0.05, 0.04), (0.05, None), (None, 0.05))) and issubclass(Hold, Refuse), "⛔음성: 판독에 적힌 폭이 음수거나 묶음의 최저와 안 맞으면 거부한다")
    chk(near(joint([0.03], [0.04]), 0.05) and near(joint([0.03, 0.04], []), 0.07) and near(joint([0.01], [0.03, 0.04]), 0.07) and near(joint([0.05], [0.05]), 0.05 * 2 ** 0.5) and joint([], []) == 0.0 and joint([0.1, None], [0.0]) is None and no(lambda: joint([-0.1], []), "음수"), "차의 폭: 제곱합의 제곱근과 한쪽 합 가운데 큰 것 · 하나라도 못 쟀으면 없다")
    # 같은 값 · 다른 고르기
    chk(lowest([(-1.0, -2.0, "B1"), (-1.1, -1.9, "A2")]) == ((-1.1, -1.9, "A2"), [(-1.1, -1.9, "A2")]) and lowest([(-1.0, -2.0, "b"), (-1.0, -2.1, "z"), (-1.0, -2.1, "a")])[0] == (-1.0, -2.1, "a") and len(lowest([(-1.0, -2.0, "b"), (-1.0 + 5e-7, -2.1, "z"), (-0.9, -9.0, "a")])[1]) == 2 and lowest([(-1.0, -2.0, "b"), (-1.0 + 5e-7, -2.1, "z")])[0][2] == "b", "같은 값: G · E · 이름의 차례로 하나를 고르고, G 가 똑같은 것을 다 돌려준다 (주는 차례와 상관없다)")
    rec = {"값": {"A1": {"G": -1.0, "E": -2.0}, "A2": {"G": -0.9, "E": -2.1}, "B1": {"G": -0.95, "E": -1.8}, "B3": {"G": -0.8, "E": -1.7}}, "고른_것": {"줄임": {"진동": {"A": ["A2", "A1"], "B": ["B3"]}}, "카드": {"진동": {"A": ["A2"], "B": ["B1", "B3"]}}}}
    chk(sorted(x[2] for x in ways(rec)) == ["A1", "A2", "B1", "B3"] and sorted(x[2] for x in ways({**rec, "고른_것": {"줄임": rec["고른_것"]["줄임"], "카드": {"진동": {"A": ["A1", "A2", "A9"], "B": []}}}})) == ["A1", "B3"], "다른 고르기: 고르기와 묶음마다의 최저 (겹치면 한 번 · 값이 없는 것과 빈 묶음은 뺀다)")
    r5 = {"고른_것": {"줄임": {"이완": {"A": ["A1", "A2"], "B": ["B1"]}}, "카드": {"이완": {"A": ["A2", "A3"], "B": ["B1", "B2", "B4"]}}}, "버린_것": {"opt A1": "꼴이 바뀜 (i3_away)", "opt A3": "✗ 결합이 바뀜", "fq B1": "허수 모드", "opt B2": "꼴이 바뀜 (w4o1_-)", "opt B4": "이완이 덜 끝남", "sp B9": "단일점 실패"}}
    chk(census(r5, lambda t: "away" in t) == {"본_것": 6, "남은_것": 1, "떨어진_것": 1, "다른_꼴": 2, "실패": 2} and told(census(r5, lambda t: "away" in t)) == "이완한 구조 6 개: 남은 것 1 · 떨어진 것 1 · 다른 꼴 2 · 실패 2" and census({}, lambda t: True)["본_것"] == 0, "세기: 본 것 · 남은 것 · 떨어진 것 · 다른 꼴 · 실패 (이완하지 않은 것은 안 센다)")
    print(f"  zn_rules selftest: ⭕ {ok} · ⛔ {bad}")
    return 1 if bad else 0


def main():
    if "--selftest" in sys.argv:
        return selftest()
    if sys.argv[1:] == ["check"]:
        try:
            e = ledger(); print(f"✅ {RULE} — 비준돼 있고 도구의 수와 같다 (규칙 {len(e['rules'])} 개)"); return 0
        except Refuse as x:
            print(f"⛔ {x}"); return 2
    print(__doc__); return 2


if __name__ == "__main__":
    sys.exit(main())
