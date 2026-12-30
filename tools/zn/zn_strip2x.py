#!/usr/bin/env python3
"""zn_strip2x.py — Zn 배터리 4 단계의 한 종 (coo_w4_out1) 을 시작 수 두 배 (묶음마다 480 → 960) 로 다시 도는 얇은 껍데기. 셈 · 고르기 · 돌리기는 zn_strip.py 그대로다.

  python3 tools/zn/zn_strip2x.py search --xtb /절대/xtb --out D [--jobs 4]                    시작 구조 훑기 (클라우드에서)
  python3 tools/zn/zn_strip2x.py build | check | run | status <세트> …                       zn_strip.py 와 같은 옵션
  python3 tools/zn/zn_strip2x.py read <세트> --work W… --first <4 단계의 판독 JSON> --again <앞 세트의 푼 폴더> [--json F]    앞 결과와 합쳐 표를 다시 낸다
  python3 tools/zn/zn_strip2x.py --selftest

왜: 카드 3 절 — 따로 찾은 두 묶음의 최저가 0.05 eV 넘게 다르면 시작 수를 한 번 두 배로 늘린다. 카드의 고르기로 잰 폭이 0.054 eV 였다 (db/properties/zn_step4_reading_2026_12_30.json).
읽는 법 (2 단계의 zn_paa3rr_m 과 같다 · 계산 전에 정했다): 폭 = 이 세트 안의 두 묶음의 최저 G 차 · 값 = 앞 세트와 이 세트를 합쳐 가장 낮은 G 의 구조 (그 구조의 덧잡까지) · 폭이 그래도 0.05 eV 를 넘으면 더 늘리지 않고 값 옆에 적는다 ·
  앞 세트와 좌표가 같은 시작은 단일점이 0.001 eV 안에서 같아야 한다.
왜 따로인가: zn_strip.py 는 도는 줄들이 지문으로 붙들고 있고, 종 목록과 시작 수 480 이 박혀 있다.
⛔ 못 하는 것: 다른 종은 받지 않는다 · 첫 단계의 말 (가르지 못한다) 은 이 종과 상관없는 조건에서 갈렸으므로, 이 결과로 바꾸지 않는다.
"""
import copy
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import zn_strip as T  # noqa: E402
from zn_orca import EV, Refuse, load  # noqa: E402

F0, ONLY, FIRST_SET = T.F, "coo_w4_out1", "db/inputs/zn_step4_2026_12_28"


class Twice:
    """zn_funnel 의 규칙에서 Zn 종의 시작 수만 두 배로 보인다 — 비준 확인 (approved) 은 원래 규칙으로 한다."""
    RULE = copy.deepcopy(F0.RULE)
    RULE["starts"]["ZnL"] = 2 * F0.RULE["starts"]["ZnL"]

    def __getattr__(self, k):
        return getattr(F0, k)


def narrow():
    T.F, T.ORDER, T.SEARCHED, T.GIVEN = Twice(), [ONLY], [ONLY], {}
    T.TOOL, T.TITLE, T.LATER = "tools/zn/zn_strip2x.py", "4 단계의 한 종을 다시 (시작 수 두 배)", "앞 결과와 합쳐 표를 다시 낸다 (폭 · 값을 읽는 법은 계산 전에 정했다 = 카드 3 절)"


def same_starts(root, first):
    """앞 세트와 좌표가 같은 시작 [(이 세트의 이름표, 앞 세트의 이름표)] — 파일의 둘째 줄 (이름) 은 보지 않는다."""
    body = lambda p: "\n".join(open(p, encoding="ascii").read().split("\n")[2:])
    old = {body(os.path.join(first, "starts", f)): f[len(ONLY) + 2:-4] for f in os.listdir(os.path.join(first, "starts")) if f.startswith(ONLY + "__")}
    new = {f[len(ONLY) + 2:-4]: body(os.path.join(root, "starts", f)) for f in sorted(os.listdir(os.path.join(root, "starts")))}
    return [(t, old[b]) for t, b in new.items() if b in old]


def repeats(root, first, work, old_work):
    """좌표가 같은 시작의 단일점이 앞 세트와 같은가 → (견준 수, 가장 큰 차 eV). 0.001 eV 를 넘으면 값을 내지 않는다 (까닭부터 찾는다)."""
    e = lambda w, tag: ((load(os.path.join(w, f"{ONLY}__{tag}_sp", "receipt.json")) or {}).get("summary") or {}).get("E")
    d = [abs(x - y) * EV for x, y in ((e(work, a), e(old_work, b)) for a, b in same_starts(root, first)) if x is not None and y is not None]
    if not d or max(d) > 0.001:
        raise Refuse(f"앞 세트와 같은 시작 {len(d)} 개의 단일점이 " + (f"{max(d):.4f} eV 까지 다르다" if d else "하나도 안 견줘진다") + " — 값을 내기 전에 까닭을 찾는다")
    return len(d), max(d)


def merge(rec, first_doc, gas):
    """→ (쓸 기록의 이름, 표, 말). rec = 이 세트의 기록 · first_doc = 앞 판독 JSON."""
    old = next(r for r in first_doc["종"] if r["종"] == ONLY)
    if rec["남은_잡"]:
        raise Refuse(f"아직 안 끝났다 — 다음 {rec['남은_잡'][0]}")
    a, b = old["답"]["G"], rec["답"]["G"]; use = "이 세트" if b < a else "앞 세트"
    recs = [(rec if use == "이 세트" else r) if r["종"] == ONLY else r for r in first_doc["종"]]
    t = T.steps(T.values(recs), gas)
    wide = max(d["훑기_폭_eV"] for d in rec["고른_것"].values() if d["훑기_폭_eV"] is not None)
    say = [f"── {ONLY} 를 시작 수 두 배로: 이 세트의 최저 − 앞 세트의 최저 {(b - a) * EV:+.3f} eV → {use}의 구조를 쓴다",
           f"  이 세트의 훑기 폭 {wide:.3f} eV" + (" ⚠ 그래도 0.05 를 넘는다 — 더 늘리지 않고 값 옆에 적는다" if wide > 0.05 else " (0.05 안이다)")]
    return use, t, say, wide


def main():
    if "--selftest" in sys.argv:
        return selftest()
    got = {}
    for k in ("--first", "--again"):
        if k in sys.argv:
            i = sys.argv.index(k); got[k] = os.path.abspath(sys.argv[i + 1]); del sys.argv[i:i + 2]
    narrow()
    if len(sys.argv) < 2 or sys.argv[1] != "read":
        return T.main()
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument("cmd"); ap.add_argument("set"); ap.add_argument("--work", nargs="+", required=True); ap.add_argument("--json"); a = ap.parse_args()
    root, works = os.path.abspath(a.set), [os.path.abspath(w) for w in a.work]
    try:
        recs, h = F0.read(root, works)
        print("\n".join(x for r in recs for x in (T.lines(r) if not r["남은_잡"] else [f"── {r['종']} · 아직 (다음 {r['남은_잡'][0]})"])))
        out = {"세트": os.path.basename(root), "봉인": h, "종": recs, "표": None}
        if got:
            if len(got) != 2:
                raise Refuse("앞 판독 (--first) 과 앞 세트의 푼 폴더 (--again) 는 함께 준다")
            n, far = repeats(root, os.path.join(T.REPO, FIRST_SET), works[0], got["--again"]); print(f"── 앞 세트와 같은 시작 {n} 개: 단일점의 차가 가장 커도 {far:.5f} eV")
            doc = load(got["--first"]); gas = load(os.path.join(T.REPO, T.RAW0, "h2o_r2_gas", "receipt.json"))["summary"]["E"]
            use, t, say, wide = merge(recs[0], doc, gas); print("\n".join(say + T.show(t))); out.update(표=t, 쓴_것=use, 훑기_폭_eV=wide, 앞_판독=os.path.basename(got["--first"]), 같은_시작={"견준_수": n, "가장_큰_차_eV": far})
        if a.json:
            open(a.json, "w", encoding="utf-8").write(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
        return 0
    except Refuse as x:
        print(f"⛔ {x}"); return 2


# ── 시험 ─────────────────────────────────────────────────────────────────────
def selftest():
    import subprocess
    import tempfile
    n = [0, 0]

    def chk(ok, what):
        n[0 if ok else 1] += 1; print(("✅ " if ok else "❌ ") + what)
    me, py = os.path.abspath(__file__), [sys.executable, "-B"]
    run = lambda *x: subprocess.run([*py, *x], capture_output=True, text=True, env=dict(os.environ, PYTHONUTF8="1"))
    first = os.path.join(T.REPO, FIRST_SET)
    with tempfile.TemporaryDirectory(prefix="zn_strip2x_") as d:
        # 훑기 결과의 꼴 — 앞 세트의 시작 구조를 그대로 쓰고 몇 개만 옮긴다
        doc0 = next(s for s in load(os.path.join(first, "FUNNEL.json"))["species"] if s["name"] == ONLY)

        def search(K, move=True, name=ONLY):
            s = os.path.join(d, f"s{K}{move}{name}", name); os.makedirs(os.path.join(s, "picks")); picks = []
            for t in doc0["tags"]:
                fn = None
                if not t["same_as"]:
                    at = T.read_xyz(os.path.join(first, "starts", f"{ONLY}__{t['tag']}.xyz"))
                    if move and t["rank"] % 2:
                        at = [(e, [p[0], p[1], p[2] + (0.01 if e == "H" else 0.0)]) for e, p in at]
                    txt = T.xyz_text(at, f"{t['tag']} pick"); fn = f"picks/{t['tag']}.xyz"; open(os.path.join(s, fn), "w", encoding="ascii", newline="\n").write(txt)
                import hashlib
                picks.append({"이름표": t["tag"], "묶음_순위": t["rank"], "같은_구조": t["same_as"], "꼴": doc0["main"], "file": fn, "sha256": None if t["same_as"] else hashlib.sha256(txt.encode()).hexdigest()})
            json.dump({"K_묶음마다": K, "묶음마다_쓴_수": 24, "고른_것": picks}, open(os.path.join(s, "SEARCH.json"), "w", encoding="utf-8"), ensure_ascii=False)
            return os.path.dirname(s)
        S1 = os.path.join(d, "set"); r = run(me, "build", S1, "--search", search(960)); chk(r.returncode == 0 and "종 1 · " in r.stdout, "세트를 짓는다 (종 하나 · 묶음마다 960)")
        r = run(me, "check", S1); chk(r.returncode == 0 and "종 1" in r.stdout, "세트 대조가 통과한다")
        r = run(me, "check", S1, "--approved"); chk(r.returncode == 0 and "amend1" in r.stdout, "비준은 원래 규칙으로 본다 (카드 + 개정 1)")
        r = run(os.path.join(HERE, "zn_strip.py"), "check", S1); chk(r.returncode == 2 and "⛔" in r.stdout, "⛔음성: 원래 도구는 이 세트를 안 받는다")
        r = run(me, "check", first); chk(r.returncode == 2 and "⛔" in r.stdout, "⛔음성: 앞 세트 (열여덟 종 · 480) 는 이 도구가 안 받는다")
        r = run(me, "build", os.path.join(d, "set480"), "--search", search(480)); chk(r.returncode == 2 and "묶음마다 시작 480" in r.stdout, "⛔음성: 두 배가 아닌 훑기는 거부한다")
        r = run(me, "build", os.path.join(d, "setx"), "--search", search(960, name="coo_w4")); chk(r.returncode == 2 and "훑기 결과가 0 개다" in r.stdout, "⛔음성: 다른 종의 훑기는 거부한다")
        p = os.path.join(S1, "starts", sorted(os.listdir(os.path.join(S1, "starts")))[0]); keep = open(p, encoding="ascii").read(); open(p, "w", encoding="ascii").write(keep.replace("H ", "H  ", 1)); r = run(me, "check", S1)
        chk(r.returncode == 2 and "봉인된 파일이 바뀌었다" in r.stdout, "⛔음성: 시작 구조를 고치면 거부한다"); open(p, "w", encoding="ascii").write(keep)
        q = same_starts(S1, first); own = [t for t in doc0["tags"] if not t["same_as"]]
        chk({a for a, _ in q} == {t["tag"] for t in own if not t["rank"] % 2} and all(a == b for a, b in q), "앞 세트와 좌표가 같은 시작을 찾는다 (옮긴 것은 빼고)")
        W1, W2 = os.path.join(d, "w1"), os.path.join(d, "w2")
        for w in (W1, W2):
            for t in own:
                os.makedirs(os.path.join(w, f"{ONLY}__{t['tag']}_sp")); json.dump({"summary": {"E": -2380.0 - 0.001 * t["rank"]}}, open(os.path.join(w, f"{ONLY}__{t['tag']}_sp", "receipt.json"), "w"))
        chk(repeats(S1, first, W1, W2) == (len(q), 0.0), "같은 시작의 단일점을 앞 세트와 견준다")
        p = os.path.join(W1, f"{ONLY}__{q[0][0]}_sp", "receipt.json"); json.dump({"summary": {"E": load(p)["summary"]["E"] + 0.002 / EV}}, open(p, "w")); os.makedirs(os.path.join(d, "none")); bad = []
        for w in (W1, os.path.join(d, "none")):
            try:
                repeats(S1, first, w, W2)
            except Refuse as x:
                bad.append(str(x))
        chk(len(bad) == 2 and "0.0020 eV 까지 다르다" in bad[0] and "하나도 안 견줘진다" in bad[1], "⛔음성: 같은 시작의 단일점이 0.002 eV 다르거나 견줄 것이 없으면 값을 안 낸다")
        # 합치기 — 앞 판독의 기록을 옮겨 값만 바꾼다
        J = load(os.path.join(T.REPO, "db/properties/zn_step4_reading_2026_12_30.json")); gas = load(os.path.join(T.REPO, T.RAW0, "h2o_r2_gas", "receipt.json"))["summary"]["E"]
        old = next(x for x in J["종"] if x["종"] == ONLY); near = lambda a, b: abs(a - b) < 1e-9

        def shifted(dE):
            x = copy.deepcopy(old); x["답"]["G"] += dE / EV; x["답"]["E"] += dE / EV; return x
        u1, t1, s1, _ = merge(shifted(-0.03), J, gas); u2, t2, s2, _ = merge(shifted(+0.03), J, gas); t0 = J["표"]; row = lambda t: next(r for r in t["곁"] if r["줄"].startswith("–COO") and r["밖의_물"] == 1)
        chk(u1 == "이 세트" and near(row(t1)["물속E"], row(t0)["물속E"] - 0.03) and near(row(t1)["물속G"], row(t0)["물속G"] - 0.03) and "-0.030" in s1[0], "더 낮은 구조가 나오면 그 종의 값이 그만큼 바뀐다")
        chk(u2 == "앞 세트" and near(row(t2)["물속E"], row(t0)["물속E"]) and "앞 세트의 구조" in s2[0], "더 낮은 것이 없으면 앞 값을 그대로 쓴다")
        chk(t1["먼"] == t0["먼"] and t1["첫_단계의_말"] == t0["첫_단계의_말"] == "Zn 반지름에 따라 바뀐다 — 가르지 못한다", "멀리 떼는 표와 첫 단계의 말은 이 종으로 안 바뀐다")
        w = copy.deepcopy(old); [v.update({"훑기_폭_eV": 0.07}) for v in w["고른_것"].values()]; chk("그래도 0.05 를 넘는다" in merge(w, J, gas)[2][1] and "0.05 안이다" in merge(dict(w, 고른_것={"카드": {"훑기_폭_eV": 0.01}}), J, gas)[2][1], "폭이 넓으면 그렇다고 적는다")
        try:
            merge(dict(old, 남은_잡=["A1 진동"]), J, gas); chk(False, "⛔음성: 안 끝난 것")
        except Refuse:
            chk(True, "⛔음성: 안 끝난 기록은 합치지 않는다")
    print(f"통과 {n[0]} · 실패 {n[1]}"); return 1 if n[1] else 0


if __name__ == "__main__":
    sys.exit(main())
