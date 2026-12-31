#!/usr/bin/env python3
"""shortlist_check.py — DFT 로 넘긴 시작 모양의 수 (묶음마다 24) 가 충분했나. 새 계산 없이 이미 낸 단일점만으로 어림한다.

  python3 tools/zn/lines/shortlist_check.py <세트 폴더>=<푼 폴더[,푼 폴더…]> … [--json F]
  python3 tools/zn/lines/shortlist_check.py --selftest

무엇을 재나: 종마다, 값싼 점수로 앞선 절반 (12 등까지) 만 DFT 로 봤다면 놓쳤을 양 = (12 등까지의 최저) − (24 개의 최저) [eV · 단일점]. 묶음 A · B 와 둘을 합친 것을 다 낸다.
어떻게 읽나: 절반으로 줄였을 때 놓치는 양이 작으면, 두 배로 늘려도 크게 낮아지지 않는다고 본다. 합친 것이 0.05 eV 를 넘는 종에는 '더 낮은 꼴이 남아 있을 수 있다' 를 붙인다 (판정의 말은 바꾸지 않는다).
⛔ 못 하는 것: 25 등 뒤를 본 것이 아니다 — 점수가 통째로 놓친 꼴 (시작에 없는 꼴) 은 모른다 · 이완하고 진동까지 낸 자유 에너지가 아니라 시작 모양의 단일점이다 · 종 안의 상대값만 쓴다 (바인더끼리의 값은 셈하지 않는다).
"""
import argparse
import json
import os
import sys

HALF, LIMIT, EV = 12, 0.05, 27.211386245988


def species(root):
    """세트의 종 → {이름: [(이름표, 묶음, 등수, 단일점을 낸 이름표)]}"""
    doc = json.load(open(os.path.join(root, "FUNNEL.json"), encoding="utf-8"))
    return {s["name"]: [(t["tag"], t["tag"][0], t["rank"], t["same_as"] or t["tag"]) for t in s["tags"] if t["tag"][0] in "AB"] for s in doc["species"] if s.get("tags")}


def energies(name, tags, works):
    """→ {이름표: 단일점 에너지 (eV)} — 푼 폴더들에서 찾은 것만."""
    out = {}
    for tag, _, _, own in tags:
        for w in works:
            f = os.path.join(w, f"{name}__{own}_sp", "receipt.json")
            if os.path.exists(f):
                e = (json.load(open(f, encoding="utf-8")).get("summary") or {}).get("E")
                if isinstance(e, float) and e == e:
                    out[tag] = e * EV
                break
    return out


def missed(rows):
    """[(등수, 에너지)] → 앞선 절반만 봤으면 놓쳤을 양 (eV). 앞선 절반에 값이 없으면 None."""
    a = [e for k, e in rows if k <= HALF]
    return min(a) - min(e for _, e in rows) if a else None


def check(root, works):
    """세트 하나 → [{종, A, B, 합쳐서, 낸_수, 표시}] — 단일점이 다 모인 종만 (안 모인 것은 '아직')."""
    out = []
    for n, tags in species(root).items():
        E = energies(n, tags, works); r = {"종": n, "낸_수": len(E), "있어야_할_수": len(tags)}
        if len({t[1] for t in tags}) < 2:
            continue                                                       # 받은 종 (시작이 하나) 은 볼 것이 없다. 넘긴 것이 묶음마다 열둘 이하인 종은 다 본 것이라 0 으로 적힌다
        if len(E) < 0.9 * len(tags):                                        # 단일점 몇 개는 실패할 수 있다 — 그보다 많이 비면 아직이다
            out.append({**r, "A": None, "B": None, "합쳐서": None, "표시": "아직"}); continue
        rows = {b: [(k, E[t]) for t, g, k, _ in tags if g == b and t in E] for b in "AB"}; m = {**{b: missed(v) for b, v in rows.items()}, "합쳐서": missed(rows["A"] + rows["B"])}
        out.append({**r, **m, "표시": "더 낮은 꼴이 남아 있을 수 있다" if m["합쳐서"] is None or m["합쳐서"] > LIMIT else ""})
    return out


def show(got):
    f = lambda x: "    —" if x is None else f"{x:5.3f}"
    L = [f"앞선 절반 ({HALF} 등까지) 만 봤으면 놓쳤을 양 (eV · 단일점)      A      B    합쳐서"]
    for s, rs in got.items():
        L += [f"── {s}"] + [f"  {r['종']:<24s} {r['낸_수']:>3d}/{r['있어야_할_수']:<3d}                 {f(r['A'])}  {f(r['B'])}  {f(r['합쳐서'])}  {r['표시']}" for r in rs]
    return "\n".join(L)


def selftest():
    import tempfile
    ok = bad = 0

    def t(name, c):
        nonlocal ok, bad
        ok += bool(c); bad += not c; print(("  ⭕ " if c else "  ⛔ ") + name)
    with tempfile.TemporaryDirectory() as d:
        root, w1, w2 = os.path.join(d, "set"), os.path.join(d, "w1"), os.path.join(d, "w2"); os.makedirs(root)

        def make(low, skip=(), dup=None):
            """종 하나: 등수 k 의 에너지 = 0.01·k, 다만 low 의 이름표만 따로."""
            tags = [{"tag": f"{b}{k}", "rank": k, "same_as": dup if f"{b}{k}" == "B3" else None} for b in "AB" for k in range(1, 25)]
            json.dump({"species": [{"name": "x", "tags": tags}, {"name": "given", "tags": [{"tag": "A1", "rank": 1, "same_as": None}]}, {"name": "bare"}]}, open(os.path.join(root, "FUNNEL.json"), "w"))
            for w in (w1, w2):
                import shutil; shutil.rmtree(w, ignore_errors=True)
            for i, q in enumerate(tags):
                if q["tag"] in skip or q["same_as"]:
                    continue
                p = os.path.join(w1 if i % 2 else w2, f"x__{q['tag']}_sp"); os.makedirs(p); json.dump({"summary": {"E": (low.get(q["tag"], 0.01 * q["rank"]) - 9000.0) / EV}}, open(os.path.join(p, "receipt.json"), "w"))
            return check(root, [w1, w2])
        near = lambda a, b: a is not None and abs(a - b) < 1e-6
        r = make({}); t("앞선 것이 가장 낮으면 놓치는 양이 0 이다 · 받은 종은 안 본다", len(r) == 1 and near(r[0]["A"], 0) and near(r[0]["합쳐서"], 0) and r[0]["표시"] == "")
        r = make({"A20": -0.09}); t("20 등이 0.10 낮으면 A 와 합친 것에서 0.10 을 놓친다", near(r[0]["A"], 0.10) and near(r[0]["B"], 0) and near(r[0]["합쳐서"], 0.10) and r[0]["표시"].startswith("더 낮은"))
        r = make({"A20": -0.09, "B2": -0.08}); t("다른 묶음의 앞선 절반이 메우면 합친 것은 작다", near(r[0]["A"], 0.10) and near(r[0]["합쳐서"], 0.01) and r[0]["표시"] == "")
        r = make({"A12": -0.5}); t("12 등은 앞선 절반에 든다", near(r[0]["합쳐서"], 0))
        r = make({"A13": -0.5}); t("13 등은 앞선 절반에 안 든다", near(r[0]["합쳐서"], 0.51))
        def few(k, skip=0):
            """묶음마다 시작이 k 개뿐인 종 — 앞선 절반이 곧 전부다."""
            json.dump({"species": [{"name": "y", "tags": [{"tag": f"{b}{i}", "rank": i, "same_as": None} for b in "AB" for i in range(1, k + 1)]}]}, open(os.path.join(root, "FUNNEL.json"), "w"))
            for i in range(1 + skip, k + 1):
                for b in "AB":
                    p = os.path.join(w1, f"y__{b}{i}_sp"); os.makedirs(p, exist_ok=True); json.dump({"summary": {"E": (0.01 * i - 9000.0) / EV}}, open(os.path.join(p, "receipt.json"), "w"))
            got = check(root, [w1, w2]); [shutil.rmtree(os.path.join(w1, q)) for q in os.listdir(w1) if q.startswith("y__")]; return got
        import shutil
        r = few(8); r0 = few(8, 4); t("넘긴 것이 묶음마다 열둘 이하인 종은 다 본 것이다 (0 으로 적는다) · ⛔음성: 덜 모였으면 '아직'", len(r) == 1 and near(r[0]["합쳐서"], 0) and r[0]["표시"] == "" and r0[0]["표시"] == "아직")
        r = make({}, dup="A20"); t("같은 구조로 지운 이름표는 그 구조의 값을 쓴다", r[0]["낸_수"] == 48 and near(r[0]["B"], 0))
        r = make({}, skip=[f"A{k}" for k in range(1, 9)]); t("⛔음성: 단일점이 많이 비면 '아직' 이고 값이 없다", r[0]["표시"] == "아직" and r[0]["합쳐서"] is None)
        r = make({"A20": float("nan")}); t("⛔음성: 수가 아닌 값은 세지 않는다", r[0]["낸_수"] == 47 and near(r[0]["A"], 0))
        t("화면에 종과 표시가 있다", "x " in show({"set": make({"A20": -0.09})}) and "남아 있을 수 있다" in show({"set": make({"A20": -0.09})}))
    print(f"통과 {ok} · 실패 {bad}"); return 1 if bad else 0


def main():
    if "--selftest" in sys.argv:
        return selftest()
    ap = argparse.ArgumentParser(); ap.add_argument("sets", nargs="+"); ap.add_argument("--json"); a = ap.parse_args(); got = {}
    for x in a.sets:
        s, _, w = x.partition("="); works = [q for q in w.split(",") if q]
        if not works or not os.path.exists(os.path.join(s, "FUNNEL.json")) or not all(os.path.isdir(q) for q in works):
            print(f"⛔ 세트나 푼 폴더가 없다: {x}"); return 2
        got[os.path.basename(s.rstrip("/"))] = check(s, works)
    print(show(got))
    if a.json:
        open(a.json, "w", encoding="utf-8").write(json.dumps({"schema": "zn_shortlist/v1", "앞선_절반": HALF, "문턱_eV": LIMIT, "뜻": "앞선 절반만 DFT 로 봤으면 놓쳤을 양 (단일점 · 종 안의 상대값)", "세트": got}, ensure_ascii=False, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
