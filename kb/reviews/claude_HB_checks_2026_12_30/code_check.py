"""agy (HB) 가 자리 도구 (`tools/doping/metal_site.py`) 에서 찾았다는 허점을 우리 손으로 다시 본다 — 리뷰어의 코드는 안 쓴다. 만든 기록만 넣는다 (DFT · UMA 0 건).
돌리기: python3 -B code_check.py [저장소]"""
import copy, inspect, os, sys
R = sys.argv[1] if len(sys.argv) > 1 else '.'; sys.path.insert(0, os.path.join(R, 'tools/doping')); sys.dont_write_bytecode = True
import metal_site as M                                     # noqa: E402
RAW, nan = os.path.join(R, 'db/raw/cascade_metal_site_2026_12_29/gabia_1230_085901'), float('nan')
said = []


def say(k, what, got, bad):
    said.append(bool(bad)); print(f"{k:5s} {'맞다 ' if bad else '아니다'} {what}\n        → {got}")


def run_of():
    """올라온 눈금 단계의 기록을 도구가 읽는 꼴로 — 임시 폴더의 사본에서만 (저장소에는 아무것도 안 쓴다)."""
    import shutil, tempfile
    d = tempfile.mkdtemp(dir=os.environ.get('TMPDIR')); inp, out = os.path.join(d, 'inp'), os.path.join(d, 'run')
    shutil.copytree(os.path.join(R, 'db/inputs/cascade_metal_site_2026_12_29'), inp); os.makedirs(out)
    M.unpack(RAW, inp, out)
    return M.load_run(out)[0]


def fresh(r):
    """기록의 사본 — 앞에서 담아 둔 진동 값은 비운다 (안 비우면 바꾼 기록이 안 읽힌다)."""
    r = copy.deepcopy(r); r._F = {}; r._pool, r._chk, r._search = {}, {}, {}
    return r


run = run_of(); g0 = M.gauge(run)
print(f"바탕: dvib {g0['dvib']:+.4f} · add_W {g0['add_W']:.4f} · 멈출 까닭 {len(g0['stop'])}")
r = fresh(run); r.uma['Li7/v0']['freq_THz'][1][5] = nan; g = M.gauge(r)
say('P1-1', 'Li₇PS₆ 의 진동수 하나가 NaN 이면 멈추지 않고 여유의 몫도 0 이 된다', f"멈출 까닭 {g['stop']} · add_W {g['add_W']}", not g['stop'] and g['add_W'] == 0)
r = fresh(run); r.cost.update({'A': nan}); r.cost['G'] = 999.0; k = M.next_step(r)
say('P1-1b', '쓴 시간의 기록에 NaN 이 하나 있으면 999 시간을 썼어도 상한에 안 걸린다', (k[0], [x[0] for x in k[1]] if isinstance(k[1], list) else k[1]), not (k[0] == 'STOP' and any(x[0] in ('cap_A', 'cap_all') for x in k[1])))
a, b = inspect.getsource(M.controls) + inspect.getsource(M.next_step) + inspect.getsource(M.judge_metal), inspect.getsource(M.read_out) if hasattr(M, 'read_out') else ''
say('P1-2', "자리를 떠난 금속을 '떠났다' 고 읽는 함수를 대조 · 다음 걸음 · 판정이 부르지 않는다 (판독에서만 부른다)", f"controls · next_step · judge_metal 안의 left_site {a.count('left_site')} 번 · read_out 안 {b.count('left_site')} 번", a.count('left_site') == 0)
v = inspect.getsource(M.vib_task)
say('P1-3', '세 번 밀어도 남은 허수 모드를 기록에 상태로 적지 않는다', "vib_task 의 상태는 '힘이 다 풀렸나' 하나로 정한다: " + v[v.index('state='):v.index('state=') + 60], 'imag' not in v[v.index('return dict('):])
r = fresh(run); r.uma['Li7/v0']['freq_THz'][0][0] = -4.5; g = M.gauge(r)
say('P1-3b', '−4.5 THz 의 허수 모드가 남은 기록도 눈금을 지난다', f"멈출 까닭 {g['stop']}", not g['stop'])
s = M.soft(run.uma['host/v0']); low = min(min(x) for x in run.uma['host/v0']['freq_THz'])
say('P1-3c', "'가장 낮은 진동수' 로 Γ 의 것만 보여 준다", f"적힌 {s['lowest_THz']} · 모든 파수에서 {low} THz", abs(s['lowest_THz'] - low) > 1e-6)


def fake(name, D, line):
    return {'metal': name, 'hold': '', 'line': line, 'at': {T: {'D_star': (D, D), 'arr': (0.0, 0.0)} for T in (723, 823)}}


c = M.controls(fake('Zn', 1.25, 3), fake('Ge', 0.35, 3))
say('P1-4', "두 대조가 다 Li 자리 쪽 (D* +1.25 · +0.35) 이어도 대조를 지난다", c or '걸린 것 없음', not c)
r = fresh(run); r.uma['host/v0']['freq_THz'] = [[x * 1.1 for x in q] for q in r.uma['host/v0']['freq_THz']]; g = M.gauge(r); W = M.W_REST + g['add_W']
say('P2-1', '눈금만으로 여유 W 가 멈추는 선을 넘어도 눈금 단계의 까닭에 안 적힌다 (눈금 단계는 늘 멈추므로 사람이 본다)', f"W {W:.2f} 대 선 {M.W_MAX} · 멈출 까닭 {g['stop']}", W > M.W_MAX and not g['stop'])
print('\n맞다', sum(said), '/', len(said))
