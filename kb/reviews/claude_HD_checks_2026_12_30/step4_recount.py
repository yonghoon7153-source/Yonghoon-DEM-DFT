"""agy (HD) 의 4 단계 지적 셋을 우리 코드로 다시 센다 — python3 -B step4_recount.py [저장소]
① 토막이 산소 하나로 붙은 꼴끼리만 견준 첫 물 떼기  ② 우승 구조의 등수를 붙은 꼴 안에서 다시 셈  ③ 연속 용매에 드러난 Zn 의 겉넓이 (SMD 반지름 O 1.52 · H 1.20 · C 1.85 Å · Zn 1.39 와 2.10 Å)"""
import json, math, os, re, sys
R = sys.argv[1] if len(sys.argv) > 1 else '.'; EV = 27.211386245988
d = json.load(open(os.path.join(R, 'db/properties/zn_step4_reading_2026_12_30.json'), encoding='utf-8')); r = {x['종']: x for x in d['종']}
b = r['coo_w4']['붙은_꼴마다']; dE, dG = ((b['1'][k] - b['2'][k]) * EV for k in ('E', 'G'))
f = d['표']['첫_단계의_차 (–COO⁻ 있음 − 없음)']['먼']
print(f"① [Zn(H2O)4(–COO⁻)]⁺: 산소 하나로 붙은 것이 둘로 붙은 것보다 ΔE {dE:+.3f} · ΔG {dG:+.3f} eV")
print(f"   첫 물 떼기의 차 (–COO⁻ 있음 − 없음): 읽은 값 ΔE {f['물속E']:+.3f} · ΔG {f['물속G']:+.3f} → 산소 하나로 붙은 꼴끼리 ΔE {f['물속E'] + dE:+.3f} · ΔG {f['물속G'] + dG:+.3f} eV (문턱 0.10)")
print('② 우승 구조의 xTB 등수 (24 까지 넘긴다 · 토막이 있는 종은 산소 하나 · 둘로 붙은 꼴을 번갈아 넣으므로 짝수 등수 2n = 둘로 붙은 꼴 가운데 n 등)')
for n in ('coo_w5', 'coo_w4', 'coo_w4_out1', 'coo_w3', 'coo_w3_out2', 'coo_w2', 'coo_w1'):
    x = r[n].get('단일점_최저의_xTB_순위') or {}; g = r[n]['답'].get('토막_산소')
    print(f"   {n:<12s} 답의 붙은 산소 {g} · 등수 {x} → 꼴 안에서 " + ' · '.join(f'{k} {(v + 1) // 2}/12' for k, v in x.items() if isinstance(v, int)))
RAD = {'O': 1.52, 'H': 1.20, 'C': 1.85}; N = 20000
P = [(math.sqrt(1 - z * z) * math.cos(a), math.sqrt(1 - z * z) * math.sin(a), z) for i in range(N) for z, a in [(1 - 2 * (i + .5) / N, math.pi * (1 + 5 ** .5) * i)]]


def bare(at, rz):
    z = next(p for e, p in at if e == 'Zn'); near = [(p, RAD[e]) for e, p in at if e != 'Zn' and math.dist(p, z) < rz + RAD[e]]
    n = sum(all((z[0] + rz * u[0] - p[0]) ** 2 + (z[1] + rz * u[1] - p[1]) ** 2 + (z[2] + rz * u[2] - p[2]) ** 2 >= q * q for p, q in near) for u in P)
    return 4 * math.pi * rz * rz * n / N


def frames(path):
    L = open(path, encoding='utf-8').read().split('\n'); i = 0
    while i < len(L) and L[i].strip():
        n = int(L[i]); yield L[i + 1], [(w[0], tuple(map(float, w[1:4]))) for w in (x.split() for x in L[i + 2:i + 2 + n])]; i += n + 2


print('③ 연속 용매에 드러난 Zn 의 겉넓이 (Å²)   Zn 1.39 Å · 2.10 Å')
for n in ('w6', 'w5', 'w5_out1', 'coo_w5', 'coo_w4', 'coo_w4_out1', 'coo_w3', 'w4'):
    q = os.path.join(R, 'db/structures/zn_step4_relaxed_2026_12_30', n + '.xyz')
    if os.path.exists(q):
        at = next(frames(q))[1]; print(f'   4 단계 {n:<12s} {bare(at, 1.39):5.2f} · {bare(at, 2.10):5.2f}')
got = {}
for name, at in frames(os.path.join(R, 'kb/reviews/claude_HD_repro_2026_12_30/shell2_structures.xyz')):
    s = re.match(r'(\S+) start', name)[1]; m = re.search(r'(\d+) water O, (\d+) carboxylate O', name); own = at[:len(at) - 36]            # 뒤의 서른여섯 원자 = 더한 물 열둘
    got.setdefault((s, m[1], m[2]), []).append((bare(at, 1.39), bare(at, 2.10), bare(own, 1.39), bare(own, 2.10)))
for (s, a, c), v in got.items():
    print(f"   물 열둘 더한 {s:<12s} 첫 껍질 ({a},{c}) · {len(v)} 개: " + ' · '.join(f'{sum(x[i] for x in v) / len(v):5.2f}' for i in (0, 1)) + '   그 구조에서 더한 물만 지우면 ' + ' · '.join(f'{sum(x[i] for x in v) / len(v):5.2f}' for i in (2, 3)))
