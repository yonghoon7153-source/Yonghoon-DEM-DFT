"""agy (HD) 가 판독 도구에서 찾았다는 허점을 우리 시험 자료로 다시 본다 — 리뷰어의 코드는 안 쓴다. 수는 모두 만든 것이다 (4 단계의 판독만 진짜 · 이미 읽은 값).
돌리기: python3 -B tools_check.py [저장소]"""
import copy, inspect, json, math, os, sys
R = sys.argv[1] if len(sys.argv) > 1 else '.'; sys.path[:0] = [os.path.join(R, 'tools/zn')]; sys.dont_write_bytecode = True
import zn_chain as C                                       # noqa: E402
import zn_strip as P                                       # noqa: E402
import zn_bind as B                                        # noqa: E402
import zn_rank as Q                                        # noqa: E402
import zn_esp as X                                         # noqa: E402
nan = float('nan'); out = []


def say(k, what, got, bad):
    """bad = 참 (지적이 맞다) · 거짓 (아니다) · None (견주려고 적어 두는 줄)"""
    if bad is not None:
        out.append((k, bool(bad)))
    print(f"{k:5s} {'참고  ' if bad is None else '맞다  ' if bad else '아니다'} {what}\n        → {got}")


def tried(f):
    try:
        return f()
    except Exception as e:                                 # noqa: BLE001
        return f'{type(e).__name__}: {e}'


# ── 사슬 길이 ─────────────────────────────────────────────
def chain(w=None, change=None, raw=None):
    """여덟 종의 만든 판독 → verdict 의 말. 모든 교환과 결합이 두 사슬에서 같다."""
    v = {n: {'E': 0.0, 'G': 0.0, '폭': 0.01, 'K': 120, '세트': 's', '떨어짐': False} for n in C.NEED}
    for n, d in (change or {}).items():
        v[n].update(d)
    W = {'h2o': (0.0, 0.0), 'w6': (0.0, 0.0), 'w5w1': (0.0, 0.0)}; W.update(w or {})
    t = C.table(v, W); wide = [n for n, x in v.items() if x['폭'] is not None and x['폭'] > C.LIMIT and not x.get('두배')]
    return C.verdict(t, wide, C.unmeasured(v))[0]


zn3 = next(n for n in C.NEED if n.startswith('zn_') and '3' in n)
say('C3', '물 기준의 값이 NaN 인데 사슬 3 으로 굳힌다', tried(lambda: chain(w={'h2o': (0.0, nan)})), str(tried(lambda: chain(w={'h2o': (0.0, nan)}))).startswith('사슬 3'))
s = tried(lambda: chain(change={zn3: {'폭': 0.40, '두배': True}})); say('C4', '두 배로 늘려도 폭이 0.40 eV 인 종이 있는데 그대로 굳힌다', s, s.startswith('사슬 3'))
src = open(os.path.join(R, 'tools/zn/zn_chain.py'), encoding='utf-8').read()
say('C5', "'줄임' 의 폭은 읽지 않는다 ('카드' 의 폭만)", '훑기_폭_eV 를 읽는 곳: ' + '; '.join(ln.strip()[:110] for ln in src.split('\n') if '훑기_폭_eV' in ln and 'get(' in ln)[:220], '줄임' not in inspect.getsource(C.merge))
i3 = [n for n in C.NEED if n.startswith('i3_') and '3' in n[4:]][0]
s = tried(lambda: chain(change={i3: {'G': 0.20 / C.EV}})); say('C8', 'I₃⁻ 결합의 ΔG 가 사슬 2 → 3 에서 0.20 eV 바뀌어도 (ΔE 는 그대로) 굳힌다', s, s.startswith('사슬 3'))

# ── 4 단계 ────────────────────────────────────────────────
J = json.load(open(os.path.join(R, 'db/properties/zn_step4_reading_2026_12_30.json'), encoding='utf-8'))


def find(o, key):
    if isinstance(o, dict):
        for k, x in o.items():
            if k == key:
                return x
            r = find(x, key)
            if r is not None:
                return r
    if isinstance(o, list):
        for x in o:
            r = find(x, key)
            if r is not None:
                return r


diff = find(J, '첫_단계의_차 (–COO⁻ 있음 − 없음)'); wide = find(J, '첫_단계_종의_가장_넓은_훑기_폭')
real = P.verdict(copy.deepcopy(diff), wide); d2 = copy.deepcopy(diff); d2['먼']['반지름E'] = nan; s = P.verdict(d2, wide)
say('S1', '읽은 4 단계에서 반지름 칸 하나만 NaN 이면 말이 뒤집힌다', f'{real[:40]} → {s[:44]}', real != s)
recs = J.get('종') or find(J, '종'); v = P.values(recs); four = {n: v[n]['폭'] for n in ('w6', 'w5', 'w5_out1', 'coo_w5', 'coo_w4', 'coo_w4_out1')}
say('S3', "적힌 '첫 단계의 가장 넓은 폭' 에 둘째 껍질에 물을 둔 종이 빠진다", f"적힌 {wide:.4f} · 종마다 " + ' '.join(f'{k} {x:.4f}' for k, x in four.items()), max(four.values()) > wide + 1e-9)
one = [(r['종'], {k: x['훑기_폭_eV'] for k, x in (r.get('고른_것') or {}).items()}) for r in recs]
say('S2a', '4 단계의 진짜 판독에서 한쪽 폭만 못 잰 종이 있나', [x for x in one if None in x[1].values() and any(y is not None for y in x[1].values())] or '없다', None)
r = copy.deepcopy(next(x for x in recs if x['종'] == 'w5')); ks = list(r['고른_것']); r['고른_것'][ks[0]]['훑기_폭_eV'] = None; r['고른_것'][ks[1]]['훑기_폭_eV'] = 0.01
say('S2', '한 고르는 법의 폭을 못 쟀는데 다른 쪽의 폭으로 넘어간다', P.values([r])['w5']['폭'], P.values([r])['w5']['폭'] is not None)
d3 = copy.deepcopy(diff); d3['먼'].update(물속E=-0.25, 물속G=-0.15, 반지름E=-0.12, 혼성E=-0.2); d3['곁'].update(물속E=-0.2, 물속G=-0.2)
s = P.verdict(d3, 0.02); say('S4', '반지름을 바꾸면 ΔG 는 −0.02 가 되는데 (−0.15 + 0.13) ΔE 만 보고 넘긴다', s, s.startswith('–COO⁻'))

# ── 바인더의 순서 ─────────────────────────────────────────
t = Q.toy(); say('R0', '만든 자료의 바탕 (판정이 나오는 상태)', [f"{p['앞']} – {p['뒤']}: {p['말']}" for p in t['순서'][:3]], None)
src = open(os.path.join(R, 'tools/zn/zn_rank.py'), encoding='utf-8').read()
say('R1', "답이 없는 종을 까닭을 안 보고 '첫 껍질에서 떨어진다' 로 적는다", "values() 와 table() 안에서 '버린_것' 을 읽는 곳: " + str(src[src.index('def values('):src.index('def lean(')].count('버린_것')), src[src.index('def values('):src.index('def lean(')].count('버린_것') == 0)
base = {**{k: 0.0 for k in Q.K}, '폭': 0.02, '토막': 'x', '전하': 0, '배열_차': None, '떨어진_배열': [], '다섯_더하기_하나': -1.0, '다섯_떨어짐': False}
a = dict(base, G=-0.55, E=-0.55, 반지름E=-0.30, 혼성E=-0.55, 전하=-1, 다섯_더하기_하나=-0.5); b = dict(base, 다섯_더하기_하나=0.0)
s = Q.order(a, b, 0.0); joint = -0.55 + 0.25 + 0.30
say('R5', f'반지름의 몫 (+0.25) 과 음이온 보정 (+0.38 · 1.39 Å 에서는 +0.30) 을 따로만 본다 — 함께 걸면 {joint:+.2f}', s['말'], s['말'] == '앞이 낫다')
v4 = {n: {**dict.fromkeys(Q.K, 0.0), '폭': 0.049} for n in ('a_w5', 'w6', 'a', 'h2o')}
say('R4', '넷의 폭이 다 0.049 여도 식의 폭은 가장 큰 하나다', Q.react(v4, ['a_w5'], ['w6', 'a'], 1)['폭'], Q.react(v4, ['a_w5'], ['w6', 'a'], 1)['폭'] == 0.049)

# ── 황산 이온의 눈금 ──────────────────────────────────────
s = tried(lambda: B.verdict([{'G': nan, '폭': 0.01}])); say('R7', 'zn_bind 의 말이 NaN 을 받는다', s, isinstance(s, str) and 'nan' in s)

# ── ESP ───────────────────────────────────────────────────
def esp(a, b, iso, hy, ra=None, rb=None):
    cell = lambda x, r: {'전하': 0, '자리': {'s': {'낮은': {'값': x, '배좌_사이': r or [x - 1, x + 1]}}}}
    T = {'main': {'A': cell(a, ra), 'B': cell(b, rb)}, 'iso': {'A': cell(iso[0], None), 'B': cell(iso[1], None)}, 'hybrid': {'A': cell(hy[0], None), 'B': cell(hy[1], None)}}
    return X.order(T, ('A', 's'), ('B', 's'))[0]


say('E1', '확인 표의 값이 NaN 인데 순서를 말한다 (뒤가 더 음일 때)', esp(-20, -35, (nan, nan), (nan, nan)), 'B' in esp(-20, -35, (nan, nan), (nan, nan)))
say('E2', '확인 표가 똑같은 값일 때 앞이 이기면 막고 뒤가 이기면 넘긴다', (esp(-35, -20, (-25, -25), (-25, -25)), esp(-20, -35, (-25, -25), (-25, -25))), esp(-35, -20, (-25, -25), (-25, -25)) != esp(-20, -35, (-25, -25), (-25, -25)).replace('B', 'A'))
say('E3', '배좌의 범위가 거꾸로 적혀 있으면 겹침을 못 본다 (table 은 늘 [작은 값, 큰 값] 으로 적는다 → 지금 길에서는 안 생긴다)', esp(-40, -20, (-40, -20), (-40, -20), ra=[-10, -40], rb=[-20, -30]), False)
w = X.wide({'A': {'전하': 0, '자리': {}, 'V_s,min': {'값': -20, '배좌_사이': [-20.04, 0.0]}, 'V_s,max': {'값': 1, '배좌_사이': [1, 1]}}})
say('E4', '20.04 를 20.0 으로 반올림해서 멈추는 선 (20 넘게) 을 지나친다', w, not w[0])
print('\n맞다', sum(b for _, b in out), '/', len(out))
