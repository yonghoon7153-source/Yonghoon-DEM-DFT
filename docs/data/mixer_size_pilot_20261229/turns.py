"""오래 섞은 것을 한 바퀴 (100 장) 씩 끊어 읽는다 — 정의는 met.py · uni.py · shellshare.py 와 같다 (README §2-9).
쓰는 법: PILOT=<런 폴더들이 든 곳> python3 turns.py M83_U M83L_U   (앞 = 두 바퀴 돌린 것 · 뒤 = 거기서 네 바퀴 더 이어 돌린 것)"""
import glob, os, sys, numpy as np
from scipy.spatial import cKDTree
import met, uni
S = os.environ.get('PILOT', 'pilot')


def per_am(f, shell):
    """활물질 (9 µm) 하나가 지닌 SE 의 변동계수 · 가장 적게 지닌 10 % ÷ 평균 (껍질 + 닿은 SE)"""
    z = np.load(f); t = z['type']; P = z['pos']; r = z['radius']; se = np.flatnonzero(t == 3); rs = r[se][0]; am = np.flatnonzero(t == 1); R = r[am][0]
    n = np.array([len(l) for l in cKDTree(P[se]).query_ball_point(P[am], (R + rs) * (1 - 1e-12))], float)
    v = n * rs ** 3 + ((R ** 3 - uni.CORE[1] ** 3) if shell else 0.0)
    return v.std() / v.mean(), np.percentile(v / v.mean(), 10)


def turn(fs, shell):
    o = []
    for f in fs:
        m = met.frame(f); z = np.load(f); t = z['type']; R2 = float((z['radius'][t < 3] ** 2).sum()); rs = float(z['radius'][t == 3][0])
        o.append((100 * m['cl'], 100 * m['on'] * m['n_se'] * rs ** 2 / (4 * R2), 100 * m['bare_P']))
    p = np.array([per_am(f, shell) for f in fs[::4]]).mean(0); u = [uni.frame(f, shell, wins=(20,))[20] for f in fs[::4]]
    return (*np.array(o).mean(0), *p, np.mean([x['cv'] for x in u]), np.mean([x['rnd'] for x in u]))


if __name__ == '__main__':
    a, b = (sorted(glob.glob(f'{S}/{r}/npz/*.npz')) for r in sys.argv[1:3]); last = int(np.load(a[-1])['step']); shell = sys.argv[1].startswith('X')
    fs = a[-200:] + [f for f in b if int(np.load(f)['step']) > last]                  # 마지막 체크포인트가 끝보다 앞이면 뒤 런의 첫 장들이 겹친다 (SE4 · SE3)
    assert len({int(np.load(q)['step']) - int(np.load(p)['step']) for p, q in zip(fs, fs[1:])}) == 1, '장 사이의 걸음이 고르지 않다'
    print('바퀴 | 뭉침 접촉 SE없는9um | 9um 변동계수 하위10% | 20um 구역 (무작위)')
    for k in range(len(fs) // 100):
        print(k + 1, '| %.1f %.1f %.1f | %.2f %.2f | %.3f (%.3f)' % turn(fs[100 * k:100 * (k + 1)], shell), flush=True)
