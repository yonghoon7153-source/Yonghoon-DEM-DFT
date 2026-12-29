"""찾기의 규칙이 가장 낮은 배치를 찾나 — 답을 아는 격자 모형에서 (개정 1 ㄹ). python3 repro_search.py   (numpy · numba · 4 코어로 3 – 4 분)

모형과 사다리는 repro_ladder.py 의 것이다. 규칙은 개정 1 의 ㄹ 그대로다: 묶음 둘의 가장 낮은 에너지가 도핑 셀은 0.10, Li7PS6 과 호스트는 셀마다 0.20 eV 안에서 맞으면 멈추고, 아니면 한 묶음씩 넷까지.
도핑 셀은 두 자리에 늘 같은 수의 묶음을 쓴다. 답 = 천천히 식힌 사슬 넷이 찾은 가장 낮은 에너지 (사다리의 묶음 어느 것도 그보다 낮은 것을 찾지 못했다 — 마지막 줄에서 확인한다).
[2] 는 진짜 셀이다: 공개 퍼텐셜 (CHGNet 0.4.2 · UMA 가 아니다) 로 이완한 배치에 모형을 맞추고, 모형이 가장 낮다고 하는 열여섯을 이완해 다시 맞추기를 다섯 번 되풀이한 기록 (repro_search_chgnet.json) 을 읽어
     그전의 사슬과 사다리가 찾은 가장 낮은 값과 견준다. 금속을 넣은 셀로는 하지 않았다.
못 하는 것: 모형의 세기가 진짜와 얼마나 같은지는 모른다. 823 K 의 평균 에너지로 견주면 0.15 배 안팎이다 (공개 퍼텐셜의 짧은 사슬이 Li7PS6 에서 0.12 – 0.33, 호스트에서 0.16 – 0.28 eV/셀 · 모형은 0.15 배에서 0.30 · 0.44)."""
import sys, os, json, multiprocessing as mp
import numpy as np
import repro_ladder as R
N, SC = 40, (0.15, 0.3, 0.6, 1.0)
CELLS = ['Li7', 'host'] + [k + str(q) for q in (2, 3, 4) for k in ('P', 'Li')]


def work(job):
    c, s = job
    M = R.model(c, s)
    a = R.answer(M)
    return job, np.array([R.block(M, 8, 2, np.random.default_rng([21, i]))[1] - a[2] for i in range(4 * N)]).reshape(N, 4), a


def stop(rows, tol):
    """묶음의 가장 낮은 값들 (셀마다 네 개씩) → (쓴 묶음의 수, 맞았나)"""
    for m in (2, 3, 4):
        s = [np.sort(x[:m]) for x in rows]
        if all(x[1] - x[0] <= tol for x in s):
            return m, True
    return 4, False


if __name__ == '__main__':
    with mp.get_context('spawn').Pool(int(sys.argv[1]) if len(sys.argv) > 1 else 4) as p:
        D = {j: (z, a) for j, z, a in p.imap_unordered(work, [(c, s) for s in SC for c in CELLS])}
    print(f'[1] 격자 모형 · 규칙대로 {N} 번씩 (eV/셀)')
    for s in SC:
        print(f'배율 {s}')
        for c in ('Li7', 'host'):
            z = D[c, s][0]
            u = [stop([x], 0.20) for x in z]
            e = np.array([x[:m].min() for x, (m, _) in zip(z, u)])
            print(f"   {c:4s} 맞은 비율 {np.mean([o for _, o in u]):4.0%} · 묶음 {np.mean([m for m, _ in u]):.1f} · 찾은 최저 − 답: 가운데 {np.median(e):.2f} · 열에 아홉은 {np.quantile(e, .9):.2f} 안 · 823 K 의 평균 − 최저 {D[c, s][1][3]:.2f}")
        for q in (2, 3, 4):
            P, L = D[f'P{q}', s][0], D[f'Li{q}', s][0]
            u = [stop([x, y], 0.10) for x, y in zip(P, L)]
            e = np.array([x[:m].min() - y[:m].min() for x, y, (m, _) in zip(P, L, u)])
            ok = np.array([o for _, o in u])
            rms = lambda v: np.sqrt((v ** 2).mean()) if len(v) else float('nan')
            print(f'   {q}+   맞은 비율 {ok.mean():4.0%} · 묶음 {np.mean([m for m, _ in u]):.1f} · 두 자리의 차가 어긋난 양: 제곱평균 {rms(e):.2f} · 맞은 것만 {rms(e[ok]):.2f} (평균 {e.mean():+.2f})')
    print(f'사다리의 묶음이 찾은 것과 답의 가장 작은 차 {min(v[0].min() for v in D.values()):.4f} (0 보다 작으면 답이 틀린 것)')
    J = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'repro_search_chgnet.json'), encoding='utf-8'))
    print('[2] 진짜 셀 · 공개 퍼텐셜 (이완의 힘 한계 0.05 eV/Å)')
    for c, x in J['cells'].items():
        r = x['rounds']
        print(f"   {c:4s} 그전에 찾은 최저 {x['before_eV']:.4f} · 모형이 고른 것 {sum(map(len, r))} 개를 이완: 되풀이마다의 최저 − 그전 최저 {[round(min(v) - x['before_eV'], 3) for v in r]}")
