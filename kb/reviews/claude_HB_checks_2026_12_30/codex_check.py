"""Codex (HB) 가 짚은 허점을 우리 손으로 다시 본다 — 지금 저장소의 도구와 미리 고친 도구 (next_tool.patch) 에. 리뷰어의 코드는 안 쓴다. 금속의 기록은 다 지어낸 것이다 (DFT · UMA 0 건).
돌리기: python3 -B codex_check.py <metal_site.py> <저장소>"""
import copy, gzip, importlib.util, json, os, re, shutil, sys, tempfile
sys.dont_write_bytecode = True; TOOL, R = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
sys.path.insert(0, os.path.dirname(TOOL)); s = importlib.util.spec_from_file_location("ms", TOOL); M = importlib.util.module_from_spec(s); sys.modules["ms"] = M; s.loader.exec_module(M)
RAW, INP = R + "/db/raw/cascade_metal_site_2026_12_29/gabia_1230_085901", R + "/db/inputs/cascade_metal_site_2026_12_29"; new = hasattr(M, "strayed")
print("도구:", "미리 고친 판" if new else "지금 저장소의 판")
h = M.Host(); inp = dict(starts={k: h.starts(k)[0] for k in M.KEYS}, cells=M.make_cells(h), rules=dict(gens=3, hop_moves=20, allow=["gauge"])); rules = inp["rules"]; base = M._BASE


def say(k, bad, what): print(f"{k:6s} {'⛔ 그렇다' if bad else '✅ 아니다'} — {what}")


def world(**k):
    ex = dict(base, **k.pop("ex", {})); return M._World(inp, ex, **k)


def upto(w, stage, r=rules):
    """그 단계의 끝까지 — 다음 단계의 첫 물음이 나오거나 멈추면 거기서."""
    run = M.Run({}, {}, r, {}, w.inp["cells"])
    while True:
        k, a, st = M.next_step(run)
        if k in ("STOP", "END") or "GABC".index(st) > "GABC".index(stage): return run, k, a, st
        if k == "UMA": run.uma.update({t: w.uma(run, t) for t in a})
        else: run.dft[a] = w.dft(run, a)


def out_of(run): return M.read_out(run, inp)


# 1. 금속이 제자리를 떠났는데 다음 금속으로 가나
w = world(); r0, *_ = upto(w, "A"); r = M._quick(r0); r.dft = copy.deepcopy(r.dft)
for j in list(r.dft):
    if j.startswith("Zn_P/x"): f = r.dft[j]; f["pos"][f["sym"].index("Zn")][0] += 1.25
k, a, st = M.next_step(r); o = out_of(r); z = o["metals"]["Zn"]
say("P0-1a", k != "STOP", f"Zn 이 P 자리를 1.25 Å 떠난 기록 → 다음 걸음 {k} {st} {len(a) if k == 'UMA' else [x[0] for x in a] if k == 'STOP' else a} · 판독의 줄 {z['line']} · 대조의 말 {o['controls']}")
# 2. 부피 확인이 어긋난 셀
r, k, a, st = upto(world(P={"Zn_P": 2.2}, res={"Zn_P": .05}, ex=dict(Zn_P=base.get("Zn_P", 0) + 1.6)), "A"); o = out_of(r); z = o.get("metals", {}).get("Zn")
say("P0-1b", bool(z and z["line"] is not None), f"부피를 옮긴 Zn 의 에너지가 0.05 eV 어긋난 기록 → 다음 걸음 {k} {[x[0] for x in a] if k == 'STOP' else a} · 판독의 줄 {z and z['line']} · 글 '{z and z['text'][:40]}…' · 확인의 까닭 {z and z['checks']['stop']}")
# 3. 대조 둘이 다 '가르지 못한다' 인데 지나가나
D = lambda r, m: {T: v["D_star"][0] - v["arr"][0] for T, v in M.metal(r, m)["at"].items()}
def aim(zn, ge): return M._quick(r0, Zn_P=zn - D(r0, "Zn")[823], Ge_P=ge - D(r0, "Ge")[823])
for zn, ge in ((.45, -.45), (.42, -.42)):
    r = aim(zn, ge); k, a, st = M.next_step(r); o = out_of(r); L = [o["metals"][m]["line"] for m in ("Zn", "Ge")]
    say("P1-1", k != "STOP" and L == [3, 3], f"Zn {zn:+.2f} · Ge {ge:+.2f} (823 K) → 줄 {L} · 다음 걸음 {k} {st} · 대조의 말 {o['controls']}")
# 4. 3가 금속의 차례 — 온도에서 뒤집히는 것 · 자리를 떠난 것
w = world(freq={"Al_P": 6.5}); r1, k, a, st = upto(w, "B", dict(rules, allow=["gauge", "10", "same_line"])); tri = lambda o: {T: dict(o["trivalent_order"][T]) for T in (723, 823)}; o = out_of(r1); t = tri(o); mid = sum(t[T]["Al"] - t[T]["La"] for T in t) / 2
r = M._quick(r1, Al_P=-mid); o = out_of(r); t = tri(o); d = {T: round(t[T]["Al"] - t[T]["La"], 3) for T in t}
say("P1-5a", d[723] * d[823] < 0 and not any({"Al", "La"} <= set(x) for x in o["trivalent_ties"]), f"Al − La 가 723 K {d[723]:+.3f} · 823 K {d[823]:+.3f} eV → 가르지 못한 짝으로 적힌 것 {o['trivalent_ties']}")
r = M._quick(r1); r.dft = copy.deepcopy(r.dft)
for j in list(r.dft):
    if j.startswith("Al_P/x"): f = r.dft[j]; f["pos"][f["sym"].index("Al")][0] += 1.25
o = out_of(r); say("P1-5b", o["metals"]["Al"]["line"] is None and "Al" in dict(o["trivalent_order"][823]), f"자리를 떠난 Al 의 줄 {o['metals']['Al']['line']} · 차례에 든 금속 {[m for m, _ in o['trivalent_order'][823]]}")
# 5. 문턱의 끝자리
f = lambda n, D: dict(metal=n, hold="", line=3, at={T: dict(D_star=(D + M.COUNT[M.Q[n]][T][0],) * 2, arr=M.COUNT[M.Q[n]][T]) for T in (723, 823)})
g = {(a, b): bool(M.controls(f("Zn", a), f("Ge", b))) for a, b in ((.44, -.44), (.33, -.55), (.55, -.33), (.41, -.47), (.28, -.60), (.5, -.38))}
say("P2-1", len(set(g.values())) > 1, f"차가 똑같이 0.88 인 여섯 쌍 가운데 막히는 것 {[k for k, v in g.items() if v]}")
# 6. 빠진 진동 기록 — 올라온 진짜 묶음의 사본에서 (지문을 다시 만든 것)
def broken(fn):
    d = tempfile.mkdtemp(dir=os.environ.get("TMPDIR")); p = d + "/raw"; shutil.copytree(RAW, p); q = p + "/uma.jsonl.gz"; L = [json.loads(x) for x in gzip.open(q, "rt", encoding="utf-8")]; fn({x["task"]: x for x in L})
    open(q, "wb").write(gzip.compress("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in L).encode(), mtime=0)); M.write_sums(p)
    try: o = M.read_raw(INP, p); return "받았다", o["state"]["what"][0][0] if o["state"]["kind"] == "STOP" else o["state"]["kind"]
    except M.Stop as e: return "거부", str(e)[:70]
    finally: shutil.rmtree(d)
if not new:                                                    # 미리 고친 판은 이 묶음에서 진동을 새로 달라고 하므로 판독까지 안 간다 — 같은 확인은 고칠 때 시험에 넣는다
    for lab, fn in (("모드 하나가 빠진 것", lambda t: t["host/v0"]["freq_THz"][1].pop(0)), ("파수 점 하나가 빠진 것", lambda t: t["host/v0"]["freq_THz"].pop()), ("늘린 배수가 1 로 적힌 것", lambda t: t["host/v0"].update(reps=[1, 1, 1])), ("옮긴 횟수가 1 로 적힌 것", lambda t: t["host/h000"].update(moves=1))):
        a, b = broken(fn); say("P1-2", a == "받았다", f"{lab}: {a} ({b})")
