#!/usr/bin/env python3
"""Xie 2024 공개 저장소의 화학량론 셋 (010_0.25 · 111_0.45 · 110_0.47) 에서 '떼어 낸 판 (slab)' 과 '입계 속 알갱이' 의 원자 자리를 견준다.

왜: 카드 개정 3 의 설정 점검 |W^relax − Xie W_ad| ≤ 0.10 J/m² 이 111 에서 걸렸다 → 카드대로 '설정을 본다' (판정 아님).
    저자 정의 W_ad = 2γ − σ 는 판과 입계를 **따로** 이완한 값이라, 둘의 안쪽 Li 배열이 다르면 그 에너지 차가 W_ad 에 섞인다.
    우리 W^relax 는 같은 알갱이를 열기 전 · 뒤로 재서 안쪽이 지워진다.

사용: python3 -I xie_slab_vs_grain.py <…/JSON_metadata/Li6PS5Cl> [<우리 gbrlx111 폴더>]
     저장소 = github.com/caneparesearch/project_grainboundary @ 1497dd208fdd (MIT) · 파일 여섯의 sha256 을 찍는다.

이 스크립트가 못 하는 것: 에너지를 가르지 못한다 (배열이 다르다는 것까지 · 그 차이가 몇 J/m² 인지는 같은 설정의 DFT 한 점이 있어야 안다) ·
 '1 Å 넘게 다른 Li' 는 가까운 짝부터 잇는 탐욕 짝짓기라 최적 짝짓기보다 조금 많게 셀 수 있다 · 우리 W 값은 읽지도 찍지도 않는다.
"""
import hashlib, json, math, os, sys
J = 16.02176634
OPS = {'그대로': (1, 1, 1), 'C2z': (-1, -1, 1), '거울 z': (1, 1, -1), '반전': (-1, -1, -1), 'C2x': (1, -1, -1), 'C2y': (-1, 1, -1), '거울 x': (-1, 1, 1), '거울 y': (1, -1, 1)}


def load(p):
    d = json.load(open(p, encoding='utf-8')); s = d['relaxed_structures']; s = json.loads(s) if isinstance(s, str) else s; s = s[-1] if isinstance(s, list) else s
    return d, s['lattice']['matrix'], [(x['species'][0]['element'], list(x['xyz'])) for x in s['sites']]


class Plane:
    """면내 주기 경계 (a · b) · z 는 주기가 아니다"""
    def __init__(s, a, b): s.a, s.b = a[:2], b[:2]; s.det = a[0]*b[1] - a[1]*b[0]
    def d(s, p, q):
        dx, dy = p[0]-q[0], p[1]-q[1]; u = (dx*s.b[1]-dy*s.b[0])/s.det; v = (s.a[0]*dy-s.a[1]*dx)/s.det; u -= round(u); v -= round(v); best = None
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                w = ((u+i)*s.a[0]+(v+j)*s.b[0], (u+i)*s.a[1]+(v+j)*s.b[1], p[2]-q[2]); n = math.sqrt(w[0]**2+w[1]**2+w[2]**2)
                if best is None or n < best[0]: best = (n, w)
        return best


def grains(pl, A, c):
    """입계 셀 → 알갱이 둘. PS4 의 S 는 제 P 를 따라가고 (셀 경계에 걸친 사면체) 나머지는 원소마다 z 차례로 반씩"""
    P = sorted((x for s, x in A if s == 'P'), key=lambda x: x[2]); h = len(P)//2; zP = (P[h-1][2]+P[h][2])/2; g = ([], []); free = []
    for s, x in A:
        if s == 'P': g[x[2] >= zP].append((s, x)); continue
        if s == 'S':
            r, k, pz = min((pl.d([x[0], x[1], x[2]+k*c], p)[0], k, p[2]) for p in P for k in (-1, 0, 1))
            if r < 2.4: g[pz >= zP].append((s, [x[0], x[1], x[2]+k*c])); continue
        free.append((s, x))
    for e in ('S', 'Cl', 'Li'):
        q = sorted((x for s, x in free if s == e), key=lambda x: x[2]); g[0].extend((e, x) for x in q[:len(q)//2]); g[1].extend((e, x) for x in q[len(q)//2:])
    return g


def fits(pl, G, T):
    """골격 (P · S · Cl) 으로 T 를 G 에 겹친다 — 대칭 조작 여덟 × P 자리 평행이동. 골격 RMS 가 가장 작은 것에서 0.15 Å 안의 겹침을 다 돌려준다"""
    p0 = [x for s, x in G if s == 'P'][0]; Gf = [(s, x) for s, x in G if s != 'Li']; out = []
    for nm, op in OPS.items():
        for q in [[op[k]*x[k] for k in range(3)] for s, x in T if s == 'P']:
            tr = [p0[k]-q[k] for k in range(3)]; good = True
            for _ in range(12):
                M = [(s, [op[k]*x[k]+tr[k] for k in range(3)]) for s, x in T]; ok = []
                for s, x in Gf:
                    d, j = min((pl.d(x, y)[0], j) for j, (t, y) in enumerate(M) if t == s)
                    if d < 1.5: ok.append((x, j))
                if len(ok) < 0.5*len(Gf): good = False; break
                sh = [sum(pl.d(x, M[j][1])[1][k] for x, j in ok)/len(ok) for k in range(3)]; tr = [tr[k]+sh[k] for k in range(3)]
                if max(map(abs, sh)) < 1e-4: break
            if not good: continue
            M = [(s, [op[k]*x[k]+tr[k] for k in range(3)]) for s, x in T]
            out.append((math.sqrt(sum(min(min(pl.d(x, y)[0] for t, y in M if t == s), 2)**2 for s, x in Gf)/len(Gf)), nm, M))
    out.sort(key=lambda x: x[0]); return [o for o in out if o[0] <= out[0][0]+0.15]


def pairs(pl, G, M):
    pr = sorted((pl.d(x, y)[0], i, j) for i, (s, x) in enumerate(G) for j, (t, y) in enumerate(M) if s == t); ui, uj, o = set(), set(), {}
    for d, i, j in pr:
        if i not in ui and j not in uj: ui.add(i); uj.add(j); o[i] = d
    return o


def compare(pl, G, T):
    """겹침 후보 가운데 '1 Å 넘게 다른 Li' 가 가장 적은 것 (대칭으로 같은 배열을 다르다고 세지 않으려고)"""
    zs = [x[2] for _, x in G]; mid = (min(zs)+max(zs))/2; h = (max(zs)-min(zs))/4; best = None
    for w, nm, M in fits(pl, G, T):
        d = pairs(pl, G, M); r = {'겹침': nm, '골격 RMS': round(w, 2)}
        for t, f in (('안쪽', lambda z: abs(z-mid) < h), ('바깥', lambda z: abs(z-mid) >= h)):
            li = [d[i] for i, (s, x) in enumerate(G) if s == 'Li' and f(x[2])]; r[t] = (sum(1 for x in li if x > 1), len(li))
        k = r['안쪽'][0]+r['바깥'][0]
        if best is None or k < best[0]: best = (k, r)
    return best[1]


def line(t, r): print(f"  {t}: 1 Å 넘게 다른 Li — 안쪽 절반 {r['안쪽'][0]}/{r['안쪽'][1]} · 바깥 절반 {r['바깥'][0]}/{r['바깥'][1]}  (골격 RMS {r['골격 RMS']} Å · 겹침 {r['겹침']})")


def qe_positions(path, last):
    t = open(path, encoding='utf-8', errors='replace').read().split('\n'); ix = [k for k, l in enumerate(t) if l.startswith('ATOMIC_POSITIONS')]; A = []
    for l in t[ix[-1 if last else 0]+1:]:
        q = l.split()
        if len(q) < 4 or not q[0].rstrip('0123456789') in ('Li', 'P', 'S', 'Cl'): break
        A.append((q[0].rstrip('0123456789'), [float(x) for x in q[1:4]]))
    return A


def main(argv):
    R = argv[1]; n_ok = 0
    for nm in ('010_0.25', '111_0.45', '110_0.47'):
        fs, fg = f'{R}/slab/{nm}.json', f'{R}/grainboundary/{nm}.json'
        ds, Ls, As = load(fs); dg, Lg, Ag = load(fg); S = abs(Lg[0][0]*Lg[1][1]-Lg[0][1]*Lg[1][0]); pl = Plane(Lg[0], Lg[1]); g1, g2 = grains(pl, Ag, Lg[2][2])
        comp = lambda A: {e: sum(1 for s, _ in A if s == e) for e in ('Li', 'P', 'S', 'Cl')}
        assert comp(g1) == comp(g2) == comp(As), (nm, comp(g1), comp(g2), comp(As))
        W = (2*ds['final_energy']-dg['final_energy'])/(2*S)*J; assert abs(W-(2*ds['gamma']-dg['sigma'])*J) < 2e-3
        print(f"{nm} · 판 {len(As)} · 입계 {len(Ag)} 원자 · 저자 총에너지로 다시 낸 W_ad = {W:.3f} J/m² (문헌값 · 2γ − σ 와 같다)")
        for f in (fs, fg): print(f"    {os.path.relpath(f, R)} sha256 {hashlib.sha256(open(f, 'rb').read()).hexdigest()}")
        line('판 ↔ 알갱이 1', compare(pl, g1, As)); line('판 ↔ 알갱이 2', compare(pl, g2, As)); line('알갱이 1 ↔ 알갱이 2', compare(pl, g2, g1))
        r = compare(pl, g1, g1); assert r['안쪽'][0] == r['바깥'][0] == 0 and r['골격 RMS'] == 0; n_ok += 1
        i = next(i for i, (s, _) in enumerate(g1) if s == 'Li'); bad = [(s, list(x)) for s, x in g1]; bad[i][1][2] += 3.0   # 음성: Li 하나를 3 Å 옮기면 잡혀야 한다
        r = compare(pl, g1, bad); assert r['안쪽'][0]+r['바깥'][0] >= 1; n_ok += 1
        if nm == '111_0.45' and len(argv) > 2:
            D = argv[2]; ini, fin = qe_positions(f'{D}/04_open_relax.in', False), qe_positions(f'{D}/04_open_relax.out', True); assert len(ini) == len(fin) == 156
            half = [0.5*Lg[0][0], 0.5*Lg[0][1]]; pp = Plane(half, [Lg[1][0]-Lg[0][0], Lg[1][1]-Lg[0][1]]); zP = sorted(x[2] for s, x in ini if s == 'P'); zc = (zP[5]+zP[6])/2
            def cut(A):   # 판 (156) → 우리 원시 셀 (a/2) 78 원자
                o = []
                for s, x in A:
                    if not any(s == t and pp.d(x, y)[0] < 0.3 for t, y in o): o.append((s, x))
                return o
            sl = cut(As); assert len(sl) == 78
            idx = grains(pp, [(s, x) for s, x in ini], 1e6); key = lambda g: [ini.index(a) for a in g]
            print('  우리 412183 (111) — 열린 상태 이완 뒤')
            for k, g in enumerate(idx, 1):
                ix = key(g); a0 = [ini[i] for i in ix]; a1 = [fin[i] for i in ix]
                line(f'이완 전 알갱이 {k} ↔ 이완 뒤 알갱이 {k}', compare(pp, a1, a0)); line(f'Xie 판 ↔ 이완 뒤 알갱이 {k}', compare(pp, a1, sl))
    print(f'점검 {n_ok}/6 통과 (자기 자신 = 0 · Li 하나를 옮기면 잡힘)')


if __name__ == '__main__':
    main(sys.argv)
