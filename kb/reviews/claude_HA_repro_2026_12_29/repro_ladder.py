"""배치의 몫을 온도 사다리로 재면 맞나 — 답을 아는 격자 모형에서 (개정 1 ㄷ 의 앞 판을 거둔 까닭). python3 repro_ladder.py [일꾼 수]   (numpy · numba · 4 코어로 3 분쯤)

모형 = 우리 고정 셀의 사면체 빈자리 116 곳에 Li 을 놓는 격자 기체. 자리 · 짝 에너지는 공개 퍼텐셜 (CHGNet 0.4.2 · UMA 가 아니다) 로 이완한 Li7PS6 배치 388 개와 호스트 배치 243 개의 에너지에 맞췄다 (ladder_model.npz).
     금속은 전하 q 인 점으로 넣었다 (P 자리 = P 를 q 로 바꾼 것 · Li 자리 = 빈자리 하나에 q). 금속마다의 결합은 없다 — 방법의 시험이지 금속의 값이 아니다.
배율 = 모형의 에너지에 곱하는 수. 1.0 은 맞춘 그대로고, 0.15 면 823 K 의 평균 에너지가 공개 퍼텐셜로 한 Li7PS6 의 사다리 연습 (셀마다 0.30 eV) 과 같다.
답   = 가짓수를 아는 온도 무한대에서 823 K 까지의 적분. 이 적분은 다 셀 수 있는 작은 경우에서 확인한다 ([0]).
재는 법 = 앞 판의 ㄷ 그대로: 사슬 여섯 · 온도 여섯 · 서른 걸음마다 이웃끼리 바꾸기 · 여덟 바퀴 (앞의 둘은 버린다) · 여섯 온도를 묶어 (MBAR) 가장 낮은 배치에 머문 비율을 낸다.
못 하는 것: 진동 · 비조화 · 금속의 결합. 진짜 셀에서 얼마나 치우치는지는 모른다. 여기서 보는 것은 '두 묶음이 맞는다' 가 '값이 맞는다' 를 뜻하지 않는다는 것과, 센 값의 양 끝이 모형의 답을 담는가이다."""
import sys, os, math, itertools, multiprocessing as mp
import numpy as np, numba as nb
KB, T0 = 8.617333e-5, 823.0
TS = np.array([823, 624, 473, 358, 271, 205.]); BK = 1 / KB / TS
Z = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ladder_model.npz'))


def model(name, scale):
    """→ (자리 에너지, 짝 에너지, Li 수, 대칭). 2.3 Å 안의 두 자리는 함께 못 쓴다."""
    base = 'Li7' if name == 'Li7' else 'host'
    iu = np.triu_indices(116, 1)
    near, p = np.zeros((116, 116), bool), np.zeros((116, 116))
    near[iu], p[iu] = np.unpackbits(Z['near'])[:len(iu[0])].astype(bool), Z[base + '_pair']
    near, p = near | near.T, p + p.T
    p, s = np.where(near, 6.0, p * scale), Z[name + '_site'].astype(float) * scale
    n = {'Li7': 28, 'host': 24}.get(name) or (29 - int(name[1:]) if name[0] == 'P' else 24 - int(name[2:]))
    if name[:2] == 'Li' and name != 'Li7':
        u = Z['Li_keep'].astype(int)
        return s[u], p[np.ix_(u, u)], n, np.arange(len(u))[None]
    return s, p, n, Z[name + '_perm'].astype(int)


@nb.njit
def chain(site, pair, L, N, beta, moves, seed, E):
    np.random.seed(seed)
    n = len(site)
    h, out, lo, best = site.copy(), np.zeros(moves), E, L[:N].copy()
    for i in range(N):
        h += pair[L[i]]
    for s in range(moves):
        i, j = np.random.randint(N), N + np.random.randint(n - N)
        a, c = L[i], L[j]
        d = h[c] - pair[a, c] - h[a]
        if d <= 0 or np.random.random() < math.exp(-beta * d):
            E += d
            h += pair[c] - pair[a]
            L[i], L[j] = c, a
        out[s] = E
        if E < lo - 1e-9:
            lo, best = E, L[:N].copy()
    return out, E, lo, best


def energy(s, p, o):
    return s[o].sum() + p[np.ix_(o, o)].sum() / 2


def answer(M):
    """→ (배치의 몫 (가장 낮은 배치에서 잰 자유에너지 · eV/셀), 두 번의 차, 가장 낮은 에너지, 평균 에너지)"""
    s, p, N, _ = M
    n = len(s)
    g = np.linspace(0, 1, 61) ** 3 / KB / T0
    z0 = math.lgamma(n + 1) - math.lgamma(N + 1) - math.lgamma(n - N + 1)
    F, U = [], []
    for seed in (1, 2):
        L = np.random.default_rng(seed).permutation(n)
        e, m = energy(s, p, L[:N]), []
        for k, b in enumerate(g):
            _, e, _, _ = chain(s, p, L, N, b, 800 * n, 1000 * seed + k, e)
            o, e, _, _ = chain(s, p, L, N, b, 3200 * n, 5000 * seed + k, e)
            m.append(o.mean())
        F.append(-(z0 - np.trapezoid(m, g)) * KB * T0)
        U.append(m[-1])
    lo, r = 1e9, np.random.default_rng(7)
    for x in range(4):
        L = r.permutation(n)
        e = energy(s, p, L[:N])
        for i, T in enumerate(np.geomspace(3000, 40, 250)):
            _, e, l, _ = chain(s, p, L, N, 1 / KB / T, 4000, 1000 * x + i, e)
            lo = min(lo, l)
    return np.mean(F) - lo, abs(F[0] - F[1]), lo, np.mean(U) - lo


def mbar(tr, e0, tol):
    """→ 823 K 에서 가장 낮은 배치 (e0 에서 tol 안) 에 머문 비율"""
    x, n, g = np.concatenate(tr) - e0, np.log([len(t) for t in tr]), np.zeros(6)
    for _ in range(4000):
        d = np.logaddexp.reduce(n - g - np.outer(x, BK), axis=1)
        new = np.logaddexp.reduce(-np.outer(x, BK) - d[:, None], axis=0)
        new -= new[0]
        done, g = np.abs(new - g).max() < 1e-9, new
        if done:
            break
    w = -x * BK[0] - np.logaddexp.reduce(n - g - np.outer(x, BK), axis=1)
    return float(np.exp(np.logaddexp.reduce(w[x < tol]) - np.logaddexp.reduce(w)))


def block(M, rounds, burn, r, m=5, k=30):
    """묶음 하나 → (자유에너지, 가장 낮은 에너지). 한 걸음 = 격자의 걸음 m 번 (진짜 셀의 받아들임 비율에 맞춘 것)."""
    s, p, N, pm = M
    X = []
    for _ in range(6):                                            # 식혀 둔 시작 여섯 — 낮은 것이 찬 단으로
        L = r.permutation(len(s))
        e = energy(s, p, L[:N])
        for T in (3000, 1500, 823, 473):
            _, e, _, _ = chain(s, p, L, N, 1 / KB / T, 60 * m, int(r.integers(2 ** 31)), e)
        X.append((L, e))
    X.sort(key=lambda x: -x[1])
    L, E, tr, lo, best = [x[0] for x in X], [x[1] for x in X], [[] for _ in TS], 1e9, None
    for g in range(rounds):
        for i in range(6):
            e, E[i], l, b = chain(s, p, L[i], N, BK[i], k * m, int(r.integers(2 ** 31)), E[i])
            if g >= burn:
                z = e[m - 1::m]
                tr[i].append(z)
                if z.min() < lo - 1e-7:
                    lo, best = z.min(), None
                if best is None and abs(l - lo) < 1e-6:
                    best = b
        for i in range(g % 2, 5, 2):
            if np.log(r.random()) < (BK[i] - BK[i + 1]) * (E[i] - E[i + 1]):
                L[i], L[i + 1], E[i], E[i + 1] = L[i + 1], L[i], E[i + 1], E[i]
    tr = [np.concatenate(t) for t in tr]
    g0 = len({tuple(sorted(q[best])) for q in pm}) if best is not None else len(pm)
    return [lo - KB * T0 * math.log(g0 / mbar(tr, lo, tol)) for tol in (1e-5, 0.02)], lo


def one(job):
    """→ 사다리 묶음들 (rounds = 0 이면 답만)"""
    name, scale, rounds, burn, n = job
    M = model(name, scale)
    a = answer(M)
    z = [block(M, rounds, burn, np.random.default_rng([11, i])) for i in range(2 * n if rounds else 0)]
    return job, a, np.array([x[0] for x in z]) - a[2], np.array([x[1] for x in z]) - a[2]


def small():
    """[0] 다 셀 수 있는 작은 경우 — 적분이 맞나"""
    print('[0] 적분의 확인 — 자리 몇 곳만 남겨 배치를 다 세어 본 값과 (eV)')
    for name, sc, n, N, seed in (('host', 0.15, 16, 5, 1), ('host', 1.0, 16, 5, 2), ('Li7', 0.3, 18, 6, 3)):
        s, p, _, _ = model(name, sc)
        u = np.sort(np.random.default_rng(seed).choice(len(s), n, replace=False))
        s, p = s[u], p[np.ix_(u, u)]
        E = np.array([energy(s, p, np.array(o)) for o in itertools.combinations(range(n), N)])
        F = -KB * T0 * math.log(np.exp(-(E - E.min()) / KB / T0).sum())
        print(f'  자리 {n} · Li {N} · 배치 {len(E)} 가지 · 배율 {sc}: 센 값 {F:+.4f} · 적분 {answer((s, p, N, None))[0]:+.4f}')


CARD = {2: (-0.33, 0.43), 3: (-0.16, 0.46), 4: (-0.01, 0.50)}     # 두 자리를 같은 잣대로 센 값의 양 끝 (823 K · repro_arr2.py)


def main():
    small()
    SC, Q = (0.15, 0.3, 0.6, 1.0), (2, 3, 4)
    J = [(c, s, 8, 2, 40) for s in (0.15, 0.3, 1.0) for c in ('Li7', 'host')] + [('Li7', 0.15, 100, 25, 12)]
    J += [(f'{k}{q}', s, 8, 2, 40) for q in Q for s in (0.15, 0.3, 1.0) for k in ('P', 'Li')]
    J += [(f'{k}{q}', 0.6, 0, 0, 0) for q in Q for k in ('P', 'Li')] + [(c, 0.6, 0, 0, 0) for c in ('Li7', 'host')]
    with mp.get_context('spawn').Pool(int(sys.argv[1]) if len(sys.argv) > 1 else 4) as pool:
        R = {j: (a, F, lo) for j, a, F, lo in pool.imap_unordered(one, J)}
    A = {j[:2]: R[j][0] for j in J}
    print('[1] 한 셀의 배치의 몫 (823 K · eV/셀 — 화학식 넷) — 답과 사다리')
    for j in J[:7]:
        a, F, _ = R[j]
        b, d = F[:, 1] - a[0], np.abs(F[::2, 1] - F[1::2, 1])
        print(f"  {'Li7PS6' if j[0] == 'Li7' else '호스트'} · 배율 {j[1]} · {j[2]} 바퀴: 답 {a[0]:+.2f} · 사다리 {F[:, 1].mean():+.2f} ± {F[:, 1].std():.2f} · 어긋남 {b.mean():+.2f} (화학식마다 {b.mean() / 4:+.2f}) · 두 묶음이 0.20 안에서 맞는 비율 {np.mean(d <= .2):.0%}")
    print('[2] 두 자리의 차 (P 자리 − Li 자리 · 금속 = 점전하 q · 823 K · eV) — 사다리 묶음 둘의 평균이 답에서 벗어난 양')
    for s in (0.15, 0.3, 1.0):
        for q in Q:
            (a, F, lo), (b, G, lg) = (R[(f'{k}{q}', s, 8, 2, 40)] for k in ('P', 'Li'))
            f = lambda F, lo: F[:, 1].reshape(-1, 2).mean(1) - lo.reshape(-1, 2).min(1)      # 저마다가 찾은 가장 낮은 배치에서 잰 몫
            e = f(F, lo) - f(G, lg) - (a[0] - b[0])
            print(f'  배율 {s} · q {q}: {e.mean():+.2f} ± {e.std():.2f} (제곱평균 {np.sqrt((e ** 2).mean()):.2f})')
    print('[3] 센 값의 양 끝이 모형의 답을 담나 (금속이 앉을 자리의 수 4 대 48 까지 넣은 차 · 823 K · eV)')
    for s in SC:
        d = {q: A[f'P{q}', s][0] - A[f'Li{q}', s][0] + KB * T0 * math.log(12) for q in Q}
        print(f'  배율 {s}: ' + ' · '.join(f"q {q} {d[q]:+.2f} ({'안' if CARD[q][0] <= d[q] <= CARD[q][1] else '밖'})" for q in Q) + f" · Li7PS6 {A['Li7', s][0] / 4:+.2f} · 호스트 {A['host', s][0] / 4:+.2f} eV/화학식 (비 {A['host', s][0] / A['Li7', s][0]:.2f}) · 평균 에너지 {A['Li7', s][3]:.2f} · {A['host', s][3]:.2f} eV/셀")


if __name__ == '__main__':
    main()
