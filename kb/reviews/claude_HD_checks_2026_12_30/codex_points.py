"""Codex (HD) 가 새로 짚은 자리를 우리 도구로 다시 본다 — 리뷰어의 코드는 안 쓴다. 값은 모두 만든 것이고, 진짜인 것은 세트의 봉인 · 종 이름과 시작 구조 하나뿐이다.
돌리기: python3 -B codex_points.py <저장소> [판독에 쓰는 도구의 폴더]      (둘째가 없으면 저장소의 tools/zn)"""
import contextlib, copy, importlib.util, io, json, math, os, re, sys, tempfile

R = os.path.abspath(sys.argv[1]); TOOLS = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.join(R, 'tools/zn'); os.chdir(R); sys.dont_write_bytecode = True
sys.path[:0] = [TOOLS]
with contextlib.redirect_stdout(io.StringIO()):
    import zn_chain as C, zn_rank as Q, zn_bind as B
out = []


def say(k, what, got, bad):
    out.append((k, bool(bad))); print(f"{k:4s} {'맞다  ' if bad else '아니다'} {what}\n        → {got}")


def tried(f):
    try:
        return f()
    except Exception as e:                                 # noqa: BLE001
        return f'{type(e).__name__}: {str(e)[:120]}'


# ── 사슬 길이: 진짜 세트 넷의 봉인과 종 이름 + 만든 값 ────────────────────
A = C.sets(); SET = {v[0][8]: (k, list(v[1])) for k, v in A.items() if re.fullmatch(r'zn_step2[adef]_\d{4}_\d\d_\d\d', v[0])}
W = {'h2o': (-76.0, -76.0), 'w6': (-2236.0, -2235.0), 'w5w1': (-2235.99, -2234.99)}
CALM = {(1, 'h'): .10, (2, 'h'): .06, (3, 'h'): .05, (1, 'm'): -.50, (2, 'm'): -.44, (3, 'm'): -.43}


def pick(w, g):
    return {k: {'훑기_폭_eV': w, '묶음의_최저_G': {'A': g, 'B': None if w is None else g + w / C.EV}} for k in ('줄임', '카드')}


def rec(n, e, g, w=0.01):
    return {'종': n, '고른_것': {} if n == 'i3' else pick(w, g), '버린_것': {}, '답': {'이름표': 'A1', '잡': 'fq', 'E': e, 'G': g}, '남은_잡': []}


BASE = {'i3': rec('i3', -893.0, None)}
for (n, s), x in CALM.items():
    c, e = f'{C.CHAIN[n]}_{s}', -300.0 * n - (0.5 if s == 'h' else 0.0); g = e + 0.1 * n
    BASE.update({c: rec(c, e, g), 'zn_' + c: rec('zn_' + c, e + W['w6'][0] - W['h2o'][0] + (x - 0.2) / C.EV, g + W['w6'][1] - W['h2o'][1] + (x - C.W_STD) / C.EV), 'i3_' + c: rec('i3_' + c, e - 893.0 - 0.10 / C.EV, e - 893.0)})
docs = lambda which: [{'schema': 'zn_funnel_read/v1', 'seal_sha256': SET[k][0], 'species': [copy.deepcopy(BASE[n]) for n in SET[k][1]]} for k in which]
read = lambda d, w=None: tried(lambda: C.read(d, A, w or W))
word = lambda r: r if isinstance(r, str) else r['말'][:60] + (' · 값의 표가 있다' if '표_eV' in r else ' · 값 없음')
fixed3 = lambda r: not isinstance(r, str) and r['말'].startswith('사슬 3')
full = read(docs('adef')); print('견줄 것: 네 세트가 다 있으면 →', word(full))
r = read(docs('ade')); say('ㄱ1', '다시 훑은 I₃⁻ 네 종 (2f) 이 없는데 사슬 3 으로 굳힌다', word(r), fixed3(r))
d = docs('adef'); d[-1]['species'].pop(); r = read(d); say('ㄱ2', '2f 의 한 종만 빠져도 굳힌다', word(r), fixed3(r))
d = docs('adf')
for y in d:
    for s in y['species']:
        if s['종'] == 'zn_paa3rr_m':
            s['고른_것'] = pick(0.07, s['답']['G'])
r = read(d); say('ㄱ3', '두 배 세트 (2e) 가 없어 보류하면서 값의 표를 만든다', word(r), not isinstance(r, str) and '표_eV' in r)
with tempfile.TemporaryDirectory() as t:
    water, C.water = C.water, lambda raw=None: W; f = os.path.join(t, 'F.json')

    def cli(ds):
        ps = []
        for i, y in enumerate(ds):
            ps.append(os.path.join(t, f'{i}.json')); json.dump(y, open(ps[-1], 'w'))
        old, sys.argv = sys.argv, ['x', 'read', *ps, '--json', f]; b = io.StringIO()
        with contextlib.redirect_stdout(b):
            rc = tried(C.main)
        sys.argv = old; return rc
    a = cli(docs('adef')); was = open(f).read() if os.path.exists(f) else ''; d = docs('adef'); d[-1]['species'][0]['남은_잡'] = ['A2 진동']; b = cli(d); same = os.path.exists(f) and open(f).read() == was
    ok = tried(lambda: Q.fixed(f)) is None; say('ㄴ1', '덜 끝난 자료로 다시 읽으면 앞의 확정 파일이 그대로 남고, 다음 단계가 그것을 받는다', f'되돌림 값 {a} → {b} · 파일 그대로 {same} · 다음 단계가 받음 {ok}', same and ok)
    json.dump({'말': C_FIXED + ' — 지난번', '안_끝난_종': ['x']} if (C_FIXED := Q.FIXED) else {}, open(f, 'w')); ok = tried(lambda: Q.fixed(f)); say('ㄴ2', "'안 끝난 종' 이 적힌 기록도 말만 맞으면 받는다", '받는다' if ok is None else ok, ok is None)
    C.water = water
r = read(docs('adef'), {**W, 'w6': (W['w6'][0], float('nan'))}); say('ㄷ1', '물 기준이 NaN 이어도 굳힌다', word(r), fixed3(r))
d = docs('adef'); [s for y in d for s in y['species'] if s['종'] == 'zn_paa2r_m'][0]['고른_것'] = {k: {**x, '훑기_폭_eV': -0.01, '묶음의_최저_G': {'A': 0.0, 'B': 0.0}} for k, x in pick(0.01, 0.0).items()}
d2 = docs('adef'); y = [s for z in d2 for s in z['species'] if s['종'] == 'i3']; y[0]['답']['폭'] = -0.5; r2 = read(d2); say('ㄷ2', '폭이 음수인 답을 받는다', word(r2), fixed3(r2))
d = docs('adef'); [s for s in d[-1]['species'] if s['종'] == 'i3_paa3rr_h'][0]['답']['E'] += .2 / C.EV
w1, w2 = word(read(d)), word(read(d[::-1])); say('ㄹ1', 'G 가 똑같은 두 구조가 있으면 파일을 주는 차례에 따라 말이 바뀐다', f'{w1} / {w2}', w1 != w2)
d = docs('adef'); s = [s for z in d for s in z['species'] if s['종'] == 'zn_paa2r_m'][0]; s['고른_것']['줄임'] = pick(0.20, s['답']['G'])['줄임']; s['고른_것']['카드'] = pick(0.0, s['답']['G'] + .3 / C.EV)['카드']; r = read(d); say('ㄹ2', "'줄임' 의 폭이 0.20 eV 여도 '카드' 의 폭만 보고 굳힌다", word(r), fixed3(r))
d = docs('adef'); d[-1]['점수의_확인'] = {'i3_paa3rr_h': '더 낮은 꼴이 남아 있을 수 있다'}; r = read(d); say('ㄹ3', "'더 낮은 꼴이 남아 있을 수 있다' 는 경고가 사슬의 표에서 사라진다", '표에 있음' if '남아 있을 수 있다' in json.dumps(r, ensure_ascii=False) else '표에 없음', '남아 있을 수 있다' not in json.dumps(r, ensure_ascii=False))

# ── 물을 사이에 둔 쌍: 황산 이온을 8 Å 떼어 놓는다 ────────────────────────
f = 'db/inputs/zn_step3a_2026_12_28/starts/so4_w6x__A1.xyz'; at = B.P.read_xyz(f); i = next(k for k, a in enumerate(at) if a[0] == 'S'); ion = [i] + sorted((k for k, a in enumerate(at) if a[0] == 'O'), key=lambda k: math.dist(at[k][1], at[i][1]))[:4]
z = next(a[1] for a in at if a[0] == 'Zn'); u = [at[i][1][k] - z[k] for k in range(3)]; L = math.hypot(*u); far = [(e, [p[k] + (8.0 * u[k] / L if j in ion else 0.0) for k in range(3)]) for j, (e, p) in enumerate(at)]
near = lambda a: min(math.dist(a[k][1], a[h][1]) for k in ion[1:] for h, x in enumerate(a) if x[0] == 'H'); kind = B.parse('so4_w6x')['kind']
s0, s1 = (tried(lambda: B.state_of(kind, at, a)) for a in (at, far)); say('ㅂ1', "황산 이온을 8 Å 떼어 놓아도 '물을 사이에 둔 쌍' 이라고 읽는다", f'가장 가까운 H···O {near(at):.2f} → {near(far):.2f} Å · {s0} → {s1}', s0 == s1)

# ── 구조 넘기기: 다른 세트의 같은 이름표 ─────────────────────────────────
import hashlib  # noqa: E402
with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as t:
    n = 'zn_paa3rr_m'; two = {k: A[SET[k][0]][0] for k in 'ae'}; d = docs('adef')
    for z in d:
        for s in z['species']:
            if s['종'] == n:
                s['고른_것'] = pick(0.02, s['답']['G'])
                if z['seal_sha256'] == SET['e'][0]:
                    s['답']['G'] -= .05 / C.EV; s['고른_것'] = pick(0.02, s['답']['G'])
    v = tried(lambda: C.merge(d, A)[0]); src = open(f"db/inputs/{two['a']}/starts/{n}__A1.xyz", encoding='utf-8').read(); idx = {}
    for m in Q.GIVEN:
        b = src if m == n else open(f"db/inputs/{A[next(h for h, (_, s) in A.items() if m in s and A[h][0][8] in 'ad')][0]}/starts/{m}__A1.xyz", encoding='utf-8').read()
        open(os.path.join(t, m + '.xyz'), 'w').write(b); idx[m] = {'파일': m + '.xyz', '세트': two['a'] if m == n else '?', '잡': f'{m}__A1_opt', '파일_sha256': hashlib.sha256(b.encode()).hexdigest()}
    json.dump({'종': idx}, open(os.path.join(t, 'INDEX.json'), 'w')); keep, C.water = C.water, lambda raw=None: W
    took = tried(lambda: Q.received(t, d)(n))
    with contextlib.redirect_stdout(io.StringIO()):
        import zn_iodine as I  # noqa: E402 — 이것을 부르면 앞 단계의 이름 읽기가 바뀐다
    tooki = tried(lambda: I.kept(t, d)(n)); C.water = keep
    say('ㅁ1', '판독은 2e 의 A1 을 골랐는데 2a 의 A1 구조를 받는다 (3 단계)', took if isinstance(took, str) else '받는다 · 적힌 값의 세트 ' + took[1]['값'], not isinstance(took, str))
    say('ㅁ2', '같은 일이 6 단계에서도 생긴다', tooki if isinstance(tooki, str) else '받는다', not isinstance(tooki, str))

print('맞은 것', sum(b for _, b in out), '/', len(out))
