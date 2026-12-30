"""zn_radius.py <4 단계의 판독 JSON> — 연속 용매의 Zn 반지름 둘 (2.10 · 1.39 Å) 가운데 실험의 물 수 (여섯) 와 맞는 쪽을 보고, 그 범위에서 '–COO⁻ 가 있을 때 − 없을 때' 의 첫 물 차이가 얼마인지 센다 (HD Q4 · Q7).
반지름의 몫은 ΔE 로만 잰 것이라 ΔG 에도 같은 만큼 더한다. 두 반지름 사이는 비례로 옮긴다 (어림). s = 0 이 2.10 Å, s = 1 이 1.39 Å."""
import json, math, sys
T = json.load(open(sys.argv[1], encoding="utf-8"))["표"]; kT = 0.0256926
row = lambda k, line, n: next(r for r in T[k] if r["줄"].startswith(line) and (r["물"][0] == n if k == "먼" else r["밖의_물"] == n))
move = lambda r: r["반지름E"] - r["물속E"]
W6, W5, C5 = row("먼", "바인더", 6), row("먼", "바인더", 5), row("먼", "–COO⁻", 5); w1, w2 = row("곁", "바인더", 1), row("곁", "바인더", 2)
print("물만 두른 Zn²⁺ 에서 물을 떼는 자유 에너지 (eV · 298 K)            2.10 Å   1.39 Å   실험이 바라는 것")
lim = kT * math.log(0.8 / 0.2)                                              # EXAFS 의 물 수 6 ± 0.2 → 다섯인 것이 많아야 다섯에 하나
for name, g, m in (("여섯 → 다섯 (뗀 물은 물속으로)", W6["물속G"], move(W6)), ("여섯 → 넷 (뗀 물은 물속으로)", W6["물속G"] + W5["물속G"], move(W6) + move(W5)), ("여섯 → 다섯 (뗀 물은 둘째 껍질에)", w1["물속G"], move(w1)), ("여섯 → 넷 (뗀 물은 둘째 껍질에)", w2["물속G"], move(w2))):
    print(f"  {name:<34s} {g:+.3f}   {g + m:+.3f}   + {lim:.2f} 보다 커야 물 여섯으로 남는다 → s ≤ {min(1.0, (g - lim) / -m):.2f}")
smax = min((g - lim) / -m for g, m in ((W6["물속G"], move(W6)), (W6["물속G"] + W5["물속G"], move(W6) + move(W5)), (w1["물속G"], move(w1)), (w2["물속G"], move(w2))))
d = {k: C5[k] - W6[k] for k in ("물속E", "물속G", "반지름E")}; dm = d["반지름E"] - d["물속E"]
print(f"\n실험이 허락하는 끝: s = {smax:.2f}\n첫 물의 차이 (–COO⁻ 있음 − 없음 · 음수면 있을 때 쉽다)")
for s in (0.0, smax, 1.0):
    print(f"  s = {s:.2f}: ΔE {d['물속E'] + dm * s:+.3f} · ΔG {d['물속G'] + dm * s:+.3f} eV")
