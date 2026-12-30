"""사슬 길이의 규칙을 잡음만으로 본다 — 지금 규칙 (다섯 변화가 다 0.05 eV 안) 과 agy 가 낸 규칙 (잰 폭보다 클 때만 넘은 것으로 친다). 에너지는 읽지 않는다 — 기록에 있는 훑기 폭의 크기만 쓴다.
모형: 묶음 둘의 어긋남은 저마다 지수 분포다 (평균 = 그 갈래 종의 폭의 평균). 우리가 쓰는 값의 어긋남 = 둘 가운데 작은 것, 잰 폭 = 둘의 차. 두 묶음이 같은 꼴을 함께 놓치는 어긋남은 이 셈에 없다 → 아래 수는 작은 쪽이다."""
import numpy as np
rng = np.random.default_rng(3); N = 200000; L = 0.05
W = {'bare2': 0.000, 'bare3': 0.0198, 'zn2': 0.0175, 'zn3': 0.0327, 'i32': 0.007, 'i33': 0.0285}      # 갈래마다의 평균 폭 (eV) — 요청서의 chain_noise.py 와 같은 기록


def draw(scale):
    e, w = {}, {}
    for s in 'mh':
        for k, m in W.items():
            a, b = (rng.exponential(m * scale, N) if m else np.zeros(N) for _ in range(2)); e[k, s], w[k, s] = np.minimum(a, b), np.abs(a - b)
    return e, w


for ko, scale in (('기록의 폭 그대로', 1.0), ('폭의 두 배', 2.0)):
    for true in (0.0, 0.03, 0.10):
        e, w = draw(scale); ex = {s: (e['zn3', s] - e['bare3', s]) - (e['zn2', s] - e['bare2', s]) for s in 'mh'}; ex['m'] = ex['m'] + true
        io = {s: (e['i33', s] - e['bare3', s]) - (e['i32', s] - e['bare2', s]) for s in 'mh'}
        now = {'–COO⁻ 교환': np.abs(ex['m']) > L, '–COOH 교환': np.abs(ex['h']) > L, '둘의 차': np.abs(ex['m'] - ex['h']) > L, 'I₃⁻ 둘': (np.abs(io['m']) > L) | (np.abs(io['h']) > L)}
        any5 = np.logical_or.reduce(list(now.values())); only = now['둘의 차'] & ~now['–COO⁻ 교환'] & ~now['–COOH 교환'] & ~now['I₃⁻ 둘']
        wide = {s: np.sqrt(sum(w[k, s] ** 2 for k in ('zn3', 'bare3', 'zn2', 'bare2'))) for s in 'mh'}      # 식에 드는 넷의 폭을 제곱해 더한 것
        new = {s: np.abs(ex[s]) > np.maximum(L, wide[s]) for s in 'mh'}
        print(f"{ko:10s} 진짜 변화 {true:.2f} eV | 지금 규칙이 '사슬 4 를 더한다' 고 할 몫 {100 * any5.mean():5.1f} % (그 가운데 '둘의 차' 하나 때문 {100 * only.mean():4.1f}) | 폭보다 클 때만 치면 –COO⁻ {100 * new['m'].mean():5.1f} % · –COOH {100 * new['h'].mean():4.1f} %")
