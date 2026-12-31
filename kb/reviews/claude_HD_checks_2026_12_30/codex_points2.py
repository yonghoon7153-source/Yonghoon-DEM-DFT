"""Codex (HD) 가 짚은 자리의 나머지 — 두 바인더의 순서 · 요오드의 말 · 겉면 퍼텐셜. 리뷰어의 코드는 안 쓰고, 값은 모두 만든 것이다.
돌리기: python3 -B codex_points2.py <저장소> [판독에 쓰는 도구의 폴더]"""
import contextlib, copy, inspect, io, os, sys
R = os.path.abspath(sys.argv[1]); TOOLS = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.join(R, 'tools/zn'); os.chdir(R); sys.dont_write_bytecode = True; sys.path[:0] = [TOOLS]
with contextlib.redirect_stdout(io.StringIO()):
    import zn_rank as Q, zn_iodine as I, zn_esp as X
out = []


def say(k, what, got, bad):
    out.append((k, bool(bad))); print(f"{k:4s} {'맞다  ' if bad else '아니다'} {what}\n        → {got}")


def tried(f):
    try:
        return f()
    except Exception as e:                                 # noqa: BLE001
        return f'{type(e).__name__}: {str(e)[:110]}'


# ── 두 바인더의 순서 ──────────────────────────────────────
def side(g, name, q, w=0.02, rz=0.0, five=None, w5=0.02, **k):
    """바인더 하나의 교환 [eV]: 자유 에너지 g · Zn 반지름을 바꾸면 rz 만큼 옮는다."""
    return {'E': g, 'G': g, '반지름E': g + rz, '혼성E': g, '폭': w, '토막': name, '전하': q, '다섯_더하기_하나': g if five is None else five, '다섯_폭': w5, '다섯_떨어짐': False, '배열_차': None, '떨어진_배열': [], **k}


NONE = [] if 'more' in inspect.signature(Q.order).parameters else 0.0              # 황산 이온에서 잰 치우침이 없을 때 — 판마다 적는 꼴이 다르다
word = lambda a, b: tried(lambda: Q.order(a, b, NONE))
said = lambda r: r if isinstance(r, str) else r['말']
wins = lambda r: not isinstance(r, str) and r['말'].startswith(('앞이 낫다', '뒤가 낫다'))
base = word(side(-0.60, 'paa3rr_m', -1), side(0.30, 'pvdf', 0)); print('견줄 것: –COO⁻ 가 0.90 eV 유리하면 →', said(base))
r = word(side(0.25, 'paa3rr_m', -1), side(0.0, 'pvdf', 0)); say('ㅅ1', '–COO⁻ 가 0.25 eV 불리할 때 "PVDF 가 낫다" 고 한다 (보정 0.38 을 반대로 걸면 뒤집힌다)', said(r), wins(r))
r = word(side(-0.62, 'paa3rr_m', -1, rz=0.30), side(0.0, 'pvdf', 0)); say('ㅅ2', '반지름만 옮기면 −0.32 · –COO⁻ 만 옮기면 −0.24 라 통과하는데 둘을 함께 걸면 +0.06 이 된다', said(r), wins(r))
r = word(side(-0.60, 'paa3rr_m', -1, five=-0.03, w5=0.40), side(0.30, 'pvdf', 0, five=0.0, w5=0.02)); say('ㅅ3', '다섯 + 하나의 차 0.03 이 제 폭 0.40 보다 작아도 통과한다', said(r), wins(r))
r = word(side(-0.60, 'paa3rr_m', -1, w5=None), side(0.30, 'pvdf', 0)); say('ㅅ4', '다섯 + 하나의 폭을 못 쟀는데도 통과한다', said(r), wins(r))
f = getattr(Q, 'lost', None) or (lambda x: '떨어짐')      # 원본에는 까닭을 가르는 함수가 없다 — 답이 없으면 다 떨어진 것으로 적는다
r = [tried(lambda: f({'버린_것': x})) for x in ({'fq A1': '허수 모드 -120 cm⁻¹'}, {'opt A1': '이완이 수렴하지 않았다'}, {'opt A1': '꼴이 바뀜 (w4o1_-)', 'fq A2': '허수 모드 -80 cm⁻¹'})]
say('ㅅ5', "답이 없는 까닭이 허수 모드나 실패인데 '떨어짐' 으로 적는다", ' / '.join(str(x)[:46] for x in r), any(str(x) == '떨어짐' for x in r))

# ── 요오드의 말 ───────────────────────────────────────────
def rec(n, E, G, w=0.01, w2=None, s8=0.0, lose=None, **k):
    s = {k_: {'훑기_폭_eV': x, '묶음의_최저_G': {'A': G, 'B': None if x is None else G + x / I.EV}} for k_, x in (('줄임', w if w2 is None else w2), ('카드', w))}
    return {'종': n, '남은_잡': [], '고른_것': s, '버린_것': lose or {}, '답': {'이름표': 'A1', '잡': 'fq', 'E': E, 'G': G, '요오드': 3.4},
            '덧잡': {'hy': {'됨': True, 'E': E, '까닭': ''}, 'rz': {'됨': True, 'E': E, '까닭': ''}, 's8': {'됨': s8 is not None, 'E': None if s8 is None else E + s8, '까닭': '' if s8 is not None else 'SCF 가 수렴하지 않았다'}, **k}}


g = tried(lambda: I.one(rec('paa3rr_h', -1.0, -0.9, s8=None))); say('ㅇ1', '토막의 SMD18 단일점이 실패했는데 SMD 값을 그대로 쓴다', g if isinstance(g, str) else {k: g[k] for k in g if k in ('없음', '말', 'E')}, isinstance(g, dict) and '없음' not in g)
r = rec('i3_paa3rr_h', -1.0, -0.9); ev = I.EV; r['고른_것'] = {'줄임': {'훑기_폭_eV': 0.30, '묶음의_최저_G': {'A': -0.9, 'B': -0.9 + 0.30 / ev}}, '카드': {'훑기_폭_eV': 0.01, '묶음의_최저_G': {'A': -0.9 + 0.25 / ev, 'B': -0.9 + 0.26 / ev}}}; g = tried(lambda: I.one(r)); say('ㅇ2', "두 고르기를 합치면 묶음의 차가 0.26 eV 인데 '카드' 의 폭 0.01 만 쓴다", g if isinstance(g, str) else f"폭 {g.get('폭'):.2f}", isinstance(g, dict) and g.get('폭') is not None and g['폭'] < 0.02)
r = rec('i3_paa3rr_h', -1.0, -0.9); r['고른_것']['줄임']['훑기_폭_eV'] = None; r['고른_것']['줄임']['묶음의_최저_G']['B'] = None; g = tried(lambda: I.one(r)); say('ㅇ3', '한 고르기의 폭을 못 쟀는데 알리지 않는다', g if isinstance(g, str) else {'폭': g.get('폭'), '말': g.get('점수')}, isinstance(g, dict) and '없음' not in g)
g = tried(lambda: I.one(rec('i3_paa3rr_h', -1.0, -0.9, lose={'opt A2': '✗ 요오드가 갈라짐', 'opt B3': '✗ 요오드가 갈라짐'}))); say('ㅇ4', '진 후보에서 요오드가 갈라졌는데 말에 남지 않는다', g if isinstance(g, str) else sorted(g), isinstance(g, dict) and '갈라' not in str(g))
r = rec('i3_paa3rr_h', -1.0, -0.9); r['답'].pop('요오드'); g = tried(lambda: I.one(r)); say('ㅇ5', '요오드가 닿았는지의 기록이 없는데 값을 쓴다', g if isinstance(g, str) else {'요오드': g.get('요오드')}, isinstance(g, dict) and '없음' not in g)
src = inspect.getsource(I.judge) + inspect.getsource(I.main); say('ㅇ6', '홀로인 I₂ · I₃⁻ 가 앞 단계와 0.001 eV 넘게 달라도 말을 그대로 낸다 (경고만)', '판정이나 실행에서 앞_단계와의_차 를 보고 멈추는 줄: ' + ('있다' if 'Refuse' in src and '앞_단계' in src else '없다'), not ('Refuse' in src and '앞_단계' in src))

# ── 겉면 퍼텐셜 ───────────────────────────────────────────
one, two = X.ASK


def tables(a=(-35, -38, -33), f=(-21, -28, -17), iso=(-38, -24), hy=(-36, -23), n=(2, 2)):
    row = lambda sp, si, v, lo, hi, m: {sp: {'전하': 0, 'V_s,min': {'값': v, '배좌_사이': [lo, hi]}, 'V_s,max': {'값': 30.0, '배좌_사이': [29.0, 31.0]}, '배좌': 2, '자리': {si: {'낮은': {'값': v, '배좌_사이': [lo, hi], '배좌': m, '보인_배좌': m}, '높은': {'값': 0.0, '배좌_사이': [0.0, 0.0]}}}}}
    T = lambda x, y: {**row(one[0], one[1], *x, n[0]), **row(two[0], two[1], *y, n[1])}
    return {'main': T(a, f), 'iso': T((iso[0],) * 3, (iso[1],) * 3), 'hybrid': T((hy[0],) * 3, (hy[1],) * 3)}


o = lambda t: tried(lambda: X.order(t, one, two)[0]); print('견줄 것: 겉면의 보통 때 →', o(tables()))
r = [tried(lambda: X.order(tables(iso=(-30.0, -30.0)), *p)[0]) for p in ((one, two), (two, one))]; say('ㅈ1', '확인 표에서 두 값이 똑같으면 이름을 주는 차례에 따라 말이 바뀐다', ' / '.join(map(str, r)), len({str(x).split(' ')[0] if '더 음' in str(x) else x for x in r}) > 1 or any('더 음' in str(x) for x in r))
r = o(tables(iso=(float('nan'), -24))); say('ㅈ2', '확인 표에 수가 아닌 값이 있어도 순서를 말한다', r, '더 음' in str(r))
t = tables(); t['main'][one[0]]['배좌'] = 2; t['main'][one[0]]['자리'][one[1]]['낮은'].update(배좌=1, 보인_배좌=1); r = o(t); say('ㅈ3', '배좌 둘 가운데 하나에서만 보인 자리로도 순서를 말한다', r, '더 음' in str(r))
w = tried(lambda: X.wide({one[0]: {'전하': 0, 'V_s,min': {'값': -35.0, '배좌_사이': [-40.04, -20.0]}, 'V_s,max': {'값': 3.0, '배좌_사이': [3.0, 3.0]}, '자리': {}}})); say('ㅈ4', '벌어진 폭 20.04 를 20.0 으로 줄여 선 (20) 에 안 걸린다', w, not (isinstance(w, tuple) and w[0]))
print('맞은 것', sum(b for _, b in out), '/', len(out))
