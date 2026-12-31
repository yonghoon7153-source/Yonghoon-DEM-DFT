#!/usr/bin/env python3
"""zn_rules.py — Zn 배터리의 낸 값을 읽는 규칙 (개정 10 · 사용자 승인 12-31 16:47 KST). 2 · 3 · 5 · 6 단계의 판독 도구가 함께 쓴다. 표준 라이브러리만 쓴다.

  python3 tools/zn/zn_rules.py check        원장의 개정 10 이 비준돼 있고, 그 수 (machine) 가 여기의 수와 같은가
  python3 tools/zn/zn_rules.py newest <이름의 앞머리>      db/properties 에서 지금 받을 수 있는 가장 새 확정 기록의 자리 (예: zn_step2_chain_reading_ · 못 쓰게 된 것은 건너뛰고 까닭을 적는다)
  python3 tools/zn/zn_rules.py --selftest

규칙의 전문 = 원장 D-2026-12-31-zn-binder-cluster-amend10 의 rules (같은 글: kb/reviews/claude_HD_reconcile_zn_binder_cluster_rules_2026_12_31.md 4 절). 여기 있는 것과 규칙의 번호:
  close · accept · void   확정 기록 (1 · 2) — 읽은 세트의 봉인 · 받은 판독의 지문 · 규칙의 판을 적고, 그것이 다 맞을 때만 다음 단계가 받는다. 덜 끝난 자료로 다시 읽으면 앞의 확정 기록을 못 쓰게 바꾼다 (내용은 그대로 남긴다)
  real · width            수가 아닌 값과 음수인 폭은 거부한다 (3)
  spread · joint          한 종의 훑기 폭 (6) · 두 값의 차에 거는 폭 (7)
  lowest · ways           G 가 똑같은 구조가 여럿일 때 (8) · 고른 구조를 다른 묶음 · 다른 고르기의 최저로 바꿔 보기 (10)
  fates · census · fell   이완한 구조마다의 끝 · '떨어졌다' 에 함께 적는 수 · '떨어졌다' 고 해도 되나 (5)
  lower                   '더 낮은 꼴이 남아 있을 수 있다' 를 붙일 줄인가 — 적힌 표시가 아니라 수로 본다 (22)

01-01 (반박 HH): 확정 기록을 받을 때 그 기록이 받은 앞 단계의 기록이 지금도 그대로인지까지 본다 · 세트의 봉인을 여기에 박아 둔다 · 사슬 4 의 세트는 이름 · 종 · 시작 수까지 맞아야 한다 · 폭과 묶음의 최저는 구조마다의 값에서 다시 내서 견준다 · 값도 까닭도 없는 구조가 있으면 보류다.

⛔ 못 하는 것: 규칙이 옳은지는 모른다 · 폭은 찾기의 흩어짐이지 방법의 오차가 아니다 · 지문은 뒤에 손댄 것을 잡을 뿐이고 처음부터 잘못 셈한 값은 못 잡는다.
"""
import hashlib
import json
import math
import os
import re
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
# 세트의 봉인 (SHA256SUMS 의 지문) — 낸 세트는 더 안 바뀐다. 저장소의 세트가 이것과 다르면 읽지 않는다
SEALS = {"zn_step2a_2026_12_24": "098bd61065b53654195ebf55ff45da29d1459690b80ad1337ce9e88ac96de553", "zn_step2d_2026_12_28": "61b69b2ceead467c523b2657bc4501c88e8e29aa97bd1965813221e5fe1443e8",
         "zn_step2e_2026_12_28": "8a3d764343e02f889145280283115c0046a9743f6db5c89a2ddd82e0118935f4", "zn_step2f_2026_12_29": "eaefcb26b6283a6fbe456bbe3cd87b108b842f189bc99f32bb505a45c7302f89",
         "zn_step2g_2026_12_31": "21e6833479da4749f9ce399baafb253c27e04284d3378d18b4366443e3c9b839", "zn_step3a_2026_12_28": "c95f38253d808df46837b4ca4003e024983df3bfe56ccb01236e3fb686b1113a",
         "zn_step3b_2026_12_30": "238b4e9310e58fe1afb48f2524135a6a011133a62dc1a6062b04c6012daf2de9"}
# 사슬 4 를 읽을 때 더 들어오는 세트 → {종: 묶음마다의 시작 수}. I₃⁻ 둘은 씨앗 시작까지 240 이라야 한다 (개정 7 ④). 폭이 넓어 두 배로 늘린 세트를 내면 여기에 적은 뒤에만 읽는다
FOUR_SETS = {r"zn_step2g_2026_12_31": {"paa4rrr_m": 120, "paa4rrr_h": 120, "zn_paa4rrr_m": 480, "zn_paa4rrr_h": 480}, r"zn_step2h_\d{4}_\d\d_\d\d": {"i3_paa4rrr_m": 240, "i3_paa4rrr_h": 240}}
LOWER = "더 낮은 꼴이 남아 있을 수 있다"
HALF = 12                                                                  # '앞선 절반' = 값싼 점수로 12 등까지 (22)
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


def four(name, K):
    """사슬 4 의 세트인가 — 이름 · 종 · 묶음마다의 시작 수가 적어 둔 것과 다 같아야 한다. → 이름의 틀."""
    for pat, want in FOUR_SETS.items():
        if re.fullmatch(pat, name):
            if K != want:
                raise Refuse(f"{name}: 종이나 묶음마다의 시작 수가 적어 둔 것과 다르다 ({' · '.join(f'{n} {k}' for n, k in sorted(K.items()))})")
            return pat
    raise Refuse(f"{name}: 이 판정의 세트가 아니다 (두 배로 늘린 세트라면 zn_rules.py 의 FOUR_SETS 에 먼저 적는다)")


def stamp(doc):
    """확정 기록의 지문 — 지문 자리만 뺀 내용 전체."""
    d = json.loads(json.dumps(doc, ensure_ascii=False)); d["확정"].pop("지문", None)
    return hashlib.sha256(json.dumps(d, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def closed(path):
    """이 파일이 확정 기록인가 (받을 수 있는지는 accept 가 본다)."""
    try:
        d = json.load(open(path, encoding="utf-8"))
    except (OSError, ValueError):
        return False
    return isinstance(d, dict) and isinstance(d.get("확정"), dict)


def close(doc, kind, seals, files=()):
    """→ 확정 기록. kind = 무엇의 판독인가 · seals = {세트: 봉인} · files = 받은 판독 파일들 (그 가운데 확정 기록이던 것은 '앞_기록' 에도 적는다 — 받을 때 지금도 있는지 본다)."""
    if not seals:
        raise Refuse("읽은 세트가 없는데 확정하려 한다")
    if len({os.path.basename(f) for f in files}) != len(list(files)):
        raise Refuse("받은 판독 파일의 이름이 겹친다")
    d = {**doc, "확정": {"규칙": RULE, "무엇": kind, "세트": dict(sorted(seals.items())), "받은_판독": {os.path.basename(f): sha(f) for f in files}, "앞_기록": sorted(os.path.basename(f) for f in files if closed(f))}}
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
    if not c.get("세트"):
        raise Refuse(f"{w}: 읽은 세트가 하나도 안 적힌 기록이다")
    for n, h in c["세트"].items():
        if not os.path.exists(os.path.join(repo, "db/inputs", n, "SHA256SUMS")) or seal_of(n, repo) != h or SEALS.get(n, h) != h:
            raise Refuse(f"{w}: 읽은 세트 {n} 의 봉인이 저장소의 것과 다르다")
    for n, h in (c.get("받은_판독") or {}).items():                     # 앞 단계의 기록을 받아 지은 것이면, 그 기록이 지금도 그대로이고 받을 수 있어야 한다 (못 쓰게 바뀌면 지문이 바뀐다)
        at = [q for q in (os.path.join(x, n) for x in dict.fromkeys((os.path.dirname(os.path.abspath(path)) if path else "", os.path.join(repo, "db/properties"))) if x) if os.path.exists(q)]
        if not at:
            if n in (c.get("앞_기록") or []):
                raise Refuse(f"{w}: 받은 앞 단계의 기록 {n} 이 없다")
            continue
        if sha(at[0]) != h:
            raise Refuse(f"{w}: 받은 기록 {n} 이 그 뒤에 바뀌었다 (못 쓰게 되었거나 다시 읽었다) — 이 기록도 다시 읽는다")
        q = json.load(open(at[0], encoding="utf-8"))
        if isinstance(q, dict) and isinstance(q.get("확정"), dict):
            accept(at[0], q["확정"].get("무엇"), repo)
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


def newest(start, repo=REPO):
    """→ (지금 받을 수 있는 가장 새 확정 기록의 자리 | None, 건너뛴 것의 까닭들). 이름에 날짜가 있어 이름의 차례가 곧 때의 차례다."""
    d, skip = os.path.join(repo, "db/properties"), []
    for f in sorted((f for f in os.listdir(d) if f.startswith(start) and f.endswith(".json")), reverse=True):
        try:
            q = json.load(open(os.path.join(d, f), encoding="utf-8")); accept(os.path.join(d, f), (q.get("확정") or {}).get("무엇"), repo); return os.path.join("db/properties", f), skip
        except (Refuse, ValueError) as x:
            skip.append(str(x) if isinstance(x, Refuse) else f"{f}: JSON 이 아니다")
    return None, skip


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
    if isinstance(rec.get("값"), dict):                                    # 적힌 최저를 믿지 않고 구조마다의 값에서 다시 낸다 (값 하나가 사라지고 요약만 남으면 여기서 걸린다)
        for d in w:
            for b in "AB":
                q = [rec["값"][x]["G"] for x in d["진동"].get(b, []) if x in rec["값"]]; low, said = min(q, default=None), d["묶음의_최저_G"].get(b)
                if (low is None) != (said is None) or low is not None and (not real(low) or abs(low - said) > SAME):
                    raise Hold(f"{rec.get('종', '')}: 적힌 묶음 {b} 의 최저가 구조마다의 값과 안 맞는다 — 손으로 본다")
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


def rivals(rows):
    """rows = [(G, E, 이름, …)] → 가장 낮은 G 와 똑같은데 E 가 고른 것과 다른 구조들. 확인 단일점은 고른 구조에만 있으므로, 하나라도 있으면 그 종이 든 '… 쪽이 유리하다' 는 '어느 것을 골라도 같은 말' 인지 볼 수 없다 → 말하지 않는다 (8). E 까지 같으면 같은 구조를 두 번 찾은 것이라 세지 않는다."""
    if not rows:
        return []
    a, same = lowest(rows); return [x for x in same if abs(x[1] - a[1]) > SAME]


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
OTHER = ("꼴이 바뀜", "✗", "양성자가 옮겨", "원소 수가 다르다")               # 정상으로 끝났는데 다른 것이 된 까닭 (✗ 이완 실패 는 뺀다)


def fates(rec):
    """이완한 구조마다의 끝 → {이름표: 까닭 | None}. None = 붙은 채 남았다 (진동까지 냈거나, 낼 차례가 아니었다). 같은 구조로 모인 것은 대표의 끝을 따른다. 끝을 모르는 구조가 하나라도 있으면 보류다."""
    n, W = rec.get("종", ""), list((rec.get("고른_것") or {}).values()); drop, val, kept = rec.get("버린_것") or {}, rec.get("값") or {}, rec.get("남은_구조")
    if W and kept is None:
        raise Refuse(f"{n}: 이완한 구조마다의 끝이 안 적힌 판독이다 — 지금 판의 zn_funnel.py 로 다시 읽는다")
    todo, out, blind = {x for d in W for b in "AB" for x in d["진동"].get(b, [])}, {}, lambda x: Hold(f"{n}: 구조 {x} 에 값도 버린 까닭도 없거나 둘이 어긋난다 — 손으로 본다")
    for x in dict.fromkeys(x for d in W for b in "AB" for x in d["이완"].get(b, [])):
        why = drop.get(f"opt {x}")
        if (why is None) != (x in kept):                                   # 이완에서 버렸거나 남았거나 둘 중 하나다
            raise blind(x)
        if why is None and (r := kept[x]) not in val:
            why = next((drop[f"{k} {r}"] for k in ("po", "fq", "pf") if f"{k} {r}" in drop), None)
            if why is None and r in todo:                                  # 진동을 내기로 한 구조는 값이나 까닭이 있어야 한다
                raise blind(r)
        out[x] = why
    if W and (odd := sorted(set(val) - todo)):
        raise blind(odd[0])
    return out


def census(rec, gone):
    """DFT 로 이완한 구조를 셋다 → {'본_것', '남은_것', '떨어진_것', '다른_꼴', '실패'}. gone(까닭) = 그 글이 '토막이 떠났다' 인가. 이완 실패 · 허수 모드 · 읽지 못한 출력은 실패다."""
    f = fates(rec); n = {"본_것": len(f), "남은_것": 0, "떨어진_것": 0, "다른_꼴": 0, "실패": 0}
    for t in f.values():
        n["남은_것" if t is None else "떨어진_것" if gone(t) else "다른_꼴" if t.startswith(OTHER) and not t.startswith("✗ 이완 실패") else "실패"] += 1
    return n


def fell(rec, gone):
    """'떨어졌다' 고 해도 되나 — 본 것이 있고, 이완한 것이 하나도 빠짐없이 떨어졌고, 버린 것 가운데 다른 까닭이 하나도 없을 때만 (단일점 · 이완 · 진동의 실패를 다 본다)."""
    n, d = census(rec, gone), rec.get("버린_것") or {}
    return not rec.get("답") and not rec.get("값") and n["본_것"] > 0 and n["떨어진_것"] == n["본_것"] and all(gone(x) for x in d.values())


def told(n):
    """센 수를 한 줄로."""
    return f"이완한 구조 {n['본_것']} 개: 남은 것 {n['남은_것']} · 떨어진 것 {n['떨어진_것']} · 다른 꼴 {n['다른_꼴']} · 실패 {n['실패']}"


def lower(r, who=""):
    """shortlist_check.py 의 한 줄 → '더 낮은 꼴이 남아 있을 수 있다' 를 붙이나 (22). 적힌 표시가 아니라 수로 정하고, 둘이 다르면 거부한다."""
    if r.get("표시") == "아직":
        raise Hold(f"{who}: 단일점이 덜 모였다")
    x = r.get("합쳐서")
    if x is not None and (not real(x) or x < 0):
        raise Hold(f"{who}: 놓쳤을 양이 수가 아니거나 음수다 — 손으로 본다")
    yes = x is None or x > LIMIT
    if yes != bool(r.get("표시")):
        raise Hold(f"{who}: 놓쳤을 양과 적힌 표시가 안 맞는다 — shortlist_check.py 를 다시 돌린다")
    return yes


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
        none = close({"말": "x"}, "사슬", S); none["확정"]["세트"] = {}; none["확정"]["지문"] = stamp(none); dump(f, none); chk(no(lambda: accept(f, "사슬", T), "하나도 안 적힌") and no(lambda: close({}, "사슬", {}), "읽은 세트가 없는데") and no(lambda: close({}, "사슬", S, ["a/x.json", "b/x.json"]), "이름이 겹친다"), "⛔음성: 읽은 세트가 안 적힌 기록은 안 받고 만들지도 않는다 · 받은 파일의 이름이 겹치면 안 만든다"); dump(f, d)
        for what, g, w in (("내용이 바뀌었으면", lambda x: x.update(말="딴말"), "지문이 다르다"), ("값의 끝자리가 바뀌었으면", lambda x: x.update(값=[0.1, -0.31]), "지문이 다르다"), ("규칙의 판이 다르면", lambda x: x["확정"].update(규칙="D-1"), "다른 규칙"), ("확정이 없으면", lambda x: x.pop("확정"), "확정 기록이 아니다")):
            x = json.loads(json.dumps(d)); g(x); dump(f, x); chk(no(lambda: accept(f, "사슬", T), w), f"⛔음성: {what} 안 받는다")
        dump(f, d); chk(no(lambda: accept(f, "순서", T), "다른 판독"), "⛔음성: 다른 판독의 기록이면 안 받는다"); open(os.path.join(T, "db/inputs/sB/SHA256SUMS"), "a").write("+"); r1 = no(lambda: accept(f, "사슬", T), "봉인이"); os.remove(os.path.join(T, "db/inputs/sB/SHA256SUMS")); r2 = no(lambda: accept(f, "사슬", T), "봉인이"); chk(r1 and r2, "⛔음성: 세트의 봉인이 저장소의 것과 다르거나 세트가 없으면 안 받는다")
        open(os.path.join(T, "db/inputs/sB/SHA256SUMS"), "w").write("sB"); others = {"chain_2099_01_02.json": close({"말": "b"}, "사슬", {"sB": S["sB"]}), "chain_x.json": close({"말": "c"}, "순서", S), "order_1.json": close({"말": "d"}, "사슬", S), "chain_old.json": {"말": "옛 기록"}, "chain_z.json": close({"말": "e"}, "사슬", {"sZ": "0"})}
        [dump(os.path.join(P, k), x) for k, x in others.items()]; got = void(P, "chain_", "사슬", ["sA"], "덜 끝났다"); chk(got == ["chain_2099_01_01.json"] and no(lambda: accept(f, "사슬", T), "못 쓰게 된") and json.load(open(f, encoding="utf-8"))["값"] == [0.1, -0.3], "덜 끝난 자료로 다시 읽으면 그 세트를 쓴 앞의 확정 기록을 못 쓰게 바꾼다 (값은 남는다)")
        # 앞 단계의 기록을 받아 지은 기록 — 앞의 것이 바뀌거나 못 쓰게 되면 따라서 못 받는다
        DB = os.path.join(T, "db/properties"); os.makedirs(DB); g0, g1, g2 = (os.path.join(DB, x + ".json") for x in ("one", "two", "three")); k0 = close({"말": "1"}, "가", S); dump(g0, k0); k1 = close({"말": "2"}, "나", S, [g0, src]); dump(g1, k1); k2 = close({"말": "3"}, "다", S, [g1]); dump(g2, k2)
        chk(accept(g2, "다", T) == k2 and k1["확정"]["앞_기록"] == ["one.json"] and k2["확정"]["앞_기록"] == ["two.json"] and closed(g0) and not closed(src) and not closed(os.path.join(DB, "zero.json")), "확정 기록: 받은 것 가운데 확정 기록이던 것을 따로 적고, 앞의 것이 그대로면 받는다")
        dump(g0, close({"말": "1-1"}, "가", S)); r1 = no(lambda: accept(g1, "나", T), "그 뒤에 바뀌었다") and no(lambda: accept(g2, "다", T), "one.json"); dump(g0, k0); void(DB, "one", "가", ["sA"], "덜 끝났다"); r2 = no(lambda: accept(g2, "다", T), "one.json"); dump(g0, k0); os.remove(g1); r3 = no(lambda: accept(g2, "다", T), "two.json 이 없다"); dump(g1, k1)
        gone_ = json.loads(json.dumps(k0)); gone_["확정"]["세트"]["sA"] = "0" * 64; gone_["확정"]["지문"] = stamp(gone_); dump(g0, gone_); k3 = close({"말": "4"}, "라", S, [g0]); r4 = no(lambda: accept("", "라", T, doc=k3), "sA 의 봉인이"); dump(g0, k0); chk(r1 and r2 and r3 and r4 and accept(g2, "다", T) == k2, "⛔음성: 앞 단계의 기록이 바뀌었거나 · 못 쓰게 되었거나 · 없어졌거나 · 그 자신이 못 받을 것이면, 그것을 받아 지은 기록도 (한 다리 건너서도) 안 받는다")
        dump(os.path.join(DB, "one_2.json"), {"무효": {"까닭": "x"}, "말": "2"}); open(os.path.join(DB, "one_3.json"), "w").write("{"); q_ = newest("one", T); chk(q_[0] == "db/properties/one.json" and len(q_[1]) == 2 and "못 쓰게 된" in q_[1][1] and newest("two", T)[0].endswith("two.json") and newest("zz", T) == (None, []), "가장 새 기록: 못 쓰게 된 것과 깨진 것은 건너뛰고 까닭을 적는다"); [os.remove(os.path.join(DB, x)) for x in ("one_2.json", "one_3.json")]
        SEALS["sA"] = "0" * 64; r5 = no(lambda: accept(g0, "가", T), "sA 의 봉인이"); del SEALS["sA"]; chk(r5 and accept(g0, "가", T) == k0, "⛔음성: 저장소의 세트가 기록과 같이 바뀌었어도 박아 둔 봉인과 다르면 안 받는다")
        chk(void(P, "chain_", "사슬", ["sA", "sB"], "x") == ["chain_2099_01_02.json"] and all(json.load(open(os.path.join(P, k), encoding="utf-8")) == others[k] for k in ("chain_x.json", "order_1.json", "chain_old.json", "chain_z.json")), "⛔음성: 다른 판독 · 다른 이름 · 옛 기록 · 세트가 안 겹치는 기록은 건드리지 않는다")
    finally:
        shutil.rmtree(T)
    # 수와 폭
    chk([real(x) for x in (0, -1.5, 3, True, None, nan, float("inf"), "1")] == [True, True, True, False, False, False, False, False], "수: 참/거짓 · 빈칸 · NaN · 무한대 · 글자는 수가 아니다")
    chk(width(None) is None and width(0.0) == 0.0 and all(no(lambda x=x: width(x), "음수다") for x in (-0.01, nan, "0", True)), "⛔음성: 음수나 수가 아닌 폭은 거부한다")
    two = lambda x, y=None: {"고른_것": {k: {"묶음의_최저_G": dict(zip("AB", (None if q is None else q / EV for q in ab)))} for k, ab in zip(("줄임", "카드"), (x, y or x))}}
    chk(near(spread(two((0.0, 0.12), (0.0, 0.05))), 0.05) and near(spread(two((0.10, 0.0), (0.0, 0.10))), 0.0) and near(spread(two((0.0, None), (0.02, 0.05))), 0.05) and near(spread(two((0.07, 0.0))), 0.07), "폭: 두 고르기를 모은 묶음 A 의 최저와 묶음 B 의 최저의 차 (어느 고르기에서 나왔든)")
    chk(spread(two((0.0, None))) is spread(two((None, None), (0.0, None))) is None and spread({"고른_것": {}, "답": {"폭": 0.03}}) == 0.03 and no(lambda: spread(two((0.0, nan))), "수가 아니다") and no(lambda: spread({"종": "x", "답": {"폭": -0.1}}), "음수"), "폭: 한 묶음이 두 고르기에서 다 비었을 때만 '못 쟀다' · ⛔음성: 수가 아니면 거부")
    v2 = lambda a, b, val, fa=("A1",), fb=("B1",): {"종": "x", "값": {k: {"G": g / EV, "E": 0.0} for k, g in val.items()}, "고른_것": {"줄임": {"진동": {"A": list(fa), "B": list(fb)}, "묶음의_최저_G": {"A": None if a is None else a / EV, "B": None if b is None else b / EV}}}}
    chk(near(spread(v2(0.06, 0.04, {"A1": 0.06, "B1": 0.04})), 0.02) and spread(v2(0.06, None, {"A1": 0.06})) is None and all(no(lambda x=x: spread(x), "구조마다의 값과 안 맞는다") for x in (v2(0.06, 0.04, {"A1": 0.06}), v2(0.06, None, {"A1": 0.06, "B1": 0.04}), v2(0.06, 0.04, {"A1": 0.06, "B1": 0.05}), v2(0.06, 0.04, {"A1": 0.06, "A2": 0.01, "B1": 0.04}, fa=("A1", "A2")))), "⛔음성: 묶음의 최저를 구조마다의 값에서 다시 내서 견준다 — 값이 사라지고 요약만 남았거나 · 요약이 빠졌거나 · 다르면 보류")
    wr = lambda x, said: {"고른_것": {"카드": {"묶음의_최저_G": {"A": 0.0, "B": None if x is None else x / EV}, "훑기_폭_eV": said}}}
    chk(near(spread(wr(0.05, 0.05)), 0.05) and spread(wr(None, None)) is None and no(lambda: spread(wr(0.05, -0.05)), "음수") and all(no(lambda a=a, b=b: spread(wr(a, b)), "안 맞는다") for a, b in ((0.05, 0.04), (0.05, None), (None, 0.05))) and issubclass(Hold, Refuse), "⛔음성: 판독에 적힌 폭이 음수거나 묶음의 최저와 안 맞으면 거부한다")
    chk(near(joint([0.03], [0.04]), 0.05) and near(joint([0.03, 0.04], []), 0.07) and near(joint([0.01], [0.03, 0.04]), 0.07) and near(joint([0.05], [0.05]), 0.05 * 2 ** 0.5) and joint([], []) == 0.0 and joint([0.1, None], [0.0]) is None and no(lambda: joint([-0.1], []), "음수"), "차의 폭: 제곱합의 제곱근과 한쪽 합 가운데 큰 것 · 하나라도 못 쟀으면 없다")
    # 같은 값 · 다른 고르기
    chk(lowest([(-1.0, -2.0, "B1"), (-1.1, -1.9, "A2")]) == ((-1.1, -1.9, "A2"), [(-1.1, -1.9, "A2")]) and lowest([(-1.0, -2.0, "b"), (-1.0, -2.1, "z"), (-1.0, -2.1, "a")])[0] == (-1.0, -2.1, "a") and len(lowest([(-1.0, -2.0, "b"), (-1.0 + 5e-7, -2.1, "z"), (-0.9, -9.0, "a")])[1]) == 2 and lowest([(-1.0, -2.0, "b"), (-1.0 + 5e-7, -2.1, "z")])[0][2] == "b", "같은 값: G · E · 이름의 차례로 하나를 고르고, G 가 똑같은 것을 다 돌려준다 (주는 차례와 상관없다)")
    chk(rivals([]) == [] and rivals([(-1.0, -2.0, "a"), (-1.0, -2.0 + 5e-7, "b"), (-0.9, -9.0, "c")]) == [] and rivals([(-1.0, -2.0, "a"), (-1.0 + 5e-7, -1.99, "b"), (-0.9, -9.0, "c")]) == [(-1.0 + 5e-7, -1.99, "b")], "G 가 똑같은 다른 구조: E 까지 같은 것 (같은 구조를 두 번 찾은 것) 과 G 가 다른 것은 세지 않는다")
    rec = {"값": {"A1": {"G": -1.0, "E": -2.0}, "A2": {"G": -0.9, "E": -2.1}, "B1": {"G": -0.95, "E": -1.8}, "B3": {"G": -0.8, "E": -1.7}}, "고른_것": {"줄임": {"진동": {"A": ["A2", "A1"], "B": ["B3"]}}, "카드": {"진동": {"A": ["A2"], "B": ["B1", "B3"]}}}}
    chk(sorted(x[2] for x in ways(rec)) == ["A1", "A2", "B1", "B3"] and sorted(x[2] for x in ways({**rec, "고른_것": {"줄임": rec["고른_것"]["줄임"], "카드": {"진동": {"A": ["A1", "A2", "A9"], "B": []}}}})) == ["A1", "B3"], "다른 고르기: 고르기와 묶음마다의 최저 (겹치면 한 번 · 값이 없는 것과 빈 묶음은 뺀다)")
    r5 = {"종": "x", "값": {"A2": {"G": -1.0, "E": -1.0}}, "답": {"이름표": "A2"}, "남은_구조": {"A2": "A2", "B1": "B1", "B5": "A2", "B6": "B6", "B7": "B1"}, "고른_것": {"줄임": {"이완": {"A": ["A1", "A2"], "B": ["B1"]}, "진동": {"A": ["A2"], "B": ["B1"]}}, "카드": {"이완": {"A": ["A2", "A3", "A4"], "B": ["B1", "B2", "B4", "B5", "B6", "B7"]}, "진동": {"A": ["A2"], "B": ["B1", "A2"]}}},
          "버린_것": {"opt A1": "꼴이 바뀜 (i3_away)", "opt A3": "✗ 결합이 바뀜", "opt A4": "✗ 이완 실패", "fq B1": "허수 모드", "opt B2": "꼴이 바뀜 (w4o1_-)", "opt B4": "이완이 덜 끝남", "sp B9": "단일점 실패"}}
    aw = lambda t: "away" in t; c5 = census(r5, aw); cut = lambda **k: json.loads(json.dumps({**r5, **k})); d5 = r5["버린_것"]
    chk(c5 == {"본_것": 10, "남은_것": 3, "떨어진_것": 1, "다른_꼴": 2, "실패": 4} and told(c5) == "이완한 구조 10 개: 남은 것 3 · 떨어진 것 1 · 다른 꼴 2 · 실패 4" and census({}, lambda t: True)["본_것"] == 0 and fates(r5)["B7"] == "허수 모드" and fates(r5)["B5"] is None and fates(r5)["B6"] is None, "세기: 같은 구조로 모인 것은 대표의 끝을 따른다 · 이완 실패는 실패다 · 진동을 낼 차례가 아니던 것은 남은 것이다")
    chk(all(no(lambda x=x: census(x, aw), w) for x, w in ((cut(버린_것={k: v for k, v in d5.items() if k != "opt A1"}), "구조 A1"), (cut(버린_것={k: v for k, v in d5.items() if k != "fq B1"}), "구조 B1"), (cut(값={}), "구조 A2"), (cut(남은_구조={**r5["남은_구조"], "A1": "A1"}), "구조 A1"), (cut(값={**r5["값"], "B6": {"G": -1.0, "E": -1.0}}), "구조 B6"), ({k: v for k, v in r5.items() if k != "남은_구조"}, "끝이 안 적힌"))), "⛔음성: 이완한 구조에 값도 까닭도 없거나 · 둘이 어긋나거나 · 진동을 안 내기로 한 구조에 값이 있으면 세지 않고 보류한다")
    off = {"종": "y", "값": {}, "답": None, "남은_구조": {}, "고른_것": {"줄임": {"이완": {"A": ["A1"], "B": ["B1"]}, "진동": {"A": [], "B": []}}}, "버린_것": {"opt A1": "꼴이 바뀜 (away)", "opt B1": "꼴이 바뀜 (away)"}}; q5 = lambda **k: {**off, **k}
    chk(fell(off, aw) and not any(fell(x, aw) for x in (q5(버린_것={**off["버린_것"], "sp A3": "SCF 미수렴"}), q5(버린_것={"opt A1": "꼴이 바뀜 (away)", "opt B1": "이완 미수렴"}), q5(버린_것={"opt A1": "꼴이 바뀜 (away)", "opt B1": "꼴이 바뀜 (w4o1_-)"}), q5(고른_것={}, 버린_것={"sp A1": "꼴이 바뀜 (away)"}), q5(남은_구조={"B1": "B1"}, 버린_것={"opt A1": "꼴이 바뀜 (away)"}), q5(답={"이름표": "A1"}), r5)) and no(lambda: fell(q5(버린_것={"opt A1": "꼴이 바뀜 (away)"}), aw), "구조 B1"), "떨어졌다: 본 것이 있고 하나도 빠짐없이 떨어졌을 때만 · ⛔음성: 실패 (단일점이라도) · 다른 꼴 · 남은 것이 섞였거나 이완한 것이 없으면 아니다 · 끝을 모르는 구조가 있으면 보류")
    s_ = lambda x, say="": {"합쳐서": x, "표시": say}
    chk(not lower(s_(0.05)) and lower(s_(0.0501, LOWER)) and lower(s_(None, LOWER)) and no(lambda: lower(s_(0.09)), "안 맞는다") and no(lambda: lower(s_(0.01, LOWER)), "안 맞는다") and no(lambda: lower(s_(None)), "안 맞는다") and no(lambda: lower(s_(None, "아직")), "덜 모였다") and all(no(lambda x=x: lower(s_(x)), "음수") for x in (-0.01, nan, float("inf"), True)), "표지: 놓쳤을 양의 수로 정한다 · ⛔음성: 적힌 표시와 다르거나 수가 아니면 보류")
    G4 = {"paa4rrr_m": 120, "paa4rrr_h": 120, "zn_paa4rrr_m": 480, "zn_paa4rrr_h": 480}; H4 = {"i3_paa4rrr_m": 240, "i3_paa4rrr_h": 240}
    chk(four("zn_step2g_2026_12_31", G4) != four("zn_step2h_2027_01_03", H4) and all(no(lambda n=n, K=K: four(n, K), w) for n, K, w in (("zn_step2h_2027_01_03", {**H4, "i3_paa4rrr_m": 120}, "시작 수가"), ("zn_step2h_2027_01_03", {"i3_paa4rrr_m": 240}, "종이나"), ("zn_step2g_2026_12_31", {**G4, "pvdf": 120}, "종이나"), ("zn_step2g_2026_12_30", G4, "이 판정의 세트가 아니다"), ("zn_step2h_2027_01_03_old", H4, "이 판정의 세트가 아니다"), ("zn_step2c_2026_12_25", H4, "이 판정의 세트가 아니다"))), "사슬 4 의 세트: 이름 · 종 · 묶음마다의 시작 수가 다 맞아야 한다 · ⛔음성: I₃⁻ 의 시작이 120 이거나 · 종이 다르거나 · 이름이 다르면 거부")
    chk(all(seal_of(n) == h for n, h in SEALS.items()) and set(CHAIN_SETS) < set(SEALS), "박아 둔 봉인 일곱이 저장소의 세트와 같다")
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
    if len(sys.argv) == 3 and sys.argv[1] == "newest":
        p, skip = newest(sys.argv[2])
        for x in skip:
            print(f"  ⚠ 건너뜀 — {x}", file=sys.stderr)
        if p:
            print(p); return 0
        print(f"⛔ 지금 받을 수 있는 {sys.argv[2]}… 이 없다", file=sys.stderr); return 1
    print(__doc__); return 2


if __name__ == "__main__":
    sys.exit(main())
