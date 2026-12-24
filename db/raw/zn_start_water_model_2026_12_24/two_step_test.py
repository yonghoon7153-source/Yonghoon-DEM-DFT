"""twostep.py run|read — 규칙 = rule_two_steps.txt · 돌린 그대로에서 두 경로만 환경 변수 (ZN_TOOLS = tools/zn · XTB = g-xTB 가 든 xtb 6.7.1) 로 바꿨다 · 그때의 tools/zn/zn_search.py 로 돌렸다"""
import json, multiprocessing, os, random, sys, time
sys.path.insert(0, os.environ['ZN_TOOLS']); sys.dont_write_bytecode = True
import zn_search as Z
HERE = os.path.dirname(os.path.abspath(__file__)); X = os.environ['XTB']
F = os.path.join(HERE, 'twostep.jsonl'); SP = Z.parse_name('zn_paa3rr_m'); EV = 27.211386
FAST = ['--gfn', '2', '--opt', 'tight', '--alpb', 'water', '--cycles', '600']
def job(a):
    path, b, k, atoms = a; t = time.time(); seed = Z.seed_of(SP['name'], b, k)
    try:
        if atoms is None: atoms = Z.put_zn(Z.rd_ligand(SP, seed), random.Random(seed + 1))
        kept = Z.RELAX
        if path == 'T1': Z.RELAX = FAST
        try: r = Z.relax(X, atoms, SP['q'])
        finally: Z.RELAX = kept
        st = Z.state_of(SP['kind'], atoms, r[0] if r else None)
        s = None if st.startswith('✗') else Z.score(X, r[0], SP['q'])
        return dict(path=path, batch=b, k=k, state=st, e=r[1] if r else None, s=s, atoms=r[0] if r else None, sec=round(time.time() - t, 1))
    except RuntimeError as e:
        return dict(path=path, batch=b, k=k, state='✗ ' + str(e), e=None, s=None, atoms=None, sec=0)
def have():
    return [json.loads(l) for l in open(F, encoding='utf-8')] if os.path.exists(F) else []
def lowest(rows, n):
    out = []
    for r in sorted((r for r in rows if r['s'] is not None and r['state'] == Z.MAIN['ZnL']), key=lambda r: r['s']):
        at = [(e, tuple(p)) for e, p in r['atoms']]
        if not any(Z.same((r['e'], at), g) for g in [x[1] for x in out]): out.append((r, (r['e'], at)))
        if len(out) == n: break
    return [r for r, _ in out]
def run():
    with multiprocessing.get_context('fork').Pool(4) as pool:
        for path in ('T1', 'T2', 'S'):
            done = {(r['path'], r['batch'], r['k']) for r in have()}
            todo = [(path, b, k, None) for k in range(1000, 1048) for b in 'AB'] if path != 'T2' else \
                   [('T2', r['batch'], r['k'], [(e, tuple(p)) for e, p in r['atoms']]) for r in lowest([r for r in have() if r['path'] == 'T1'], 10)]
            with open(F, 'a', encoding='utf-8') as g:
                for r in pool.imap_unordered(job, [t for t in todo if t[:3] not in done], chunksize=1):
                    g.write(json.dumps(r, ensure_ascii=False) + '\n'); g.flush()
            print(path, 'done', time.strftime('%H:%M:%S'), flush=True)
def read():
    R = have(); base = min(r['s'] for r in R if r['s'] is not None); out = {}
    for p in ('T1', 'T2', 'S'):
        q = [r for r in R if r['path'] == p]; ok = [r for r in q if r['state'] == Z.MAIN['ZnL'] and r['s'] is not None]; st = {}
        for r in q: st[r['state']] = st.get(r['state'], 0) + 1
        low = [(r['s'] - base) * EV for r in lowest(q, 10)]; out[p] = low
        print(f"{p}: {len(q)} runs · {st} · seconds per run {sum(r['sec'] for r in q) / max(len(q), 1):.0f} · lowest {' '.join('%.3f' % x for x in low)}")
    if len(out['T2']) >= 5 and len(out['S']) >= 5 and sum(r['path'] == 'S' for r in R) == 96:
        m = sum(out['T2'][:5]) / 5 - sum(out['S'][:5]) / 5; l = out['T2'][0] - out['S'][0]
        print(f"(1) mean of five lowest T - S {m:+.3f} eV (<= 0.03) · (2) lowest T - S {l:+.3f} eV (<= 0.05) → {'T' if m <= .03 and l <= .05 else 'S'}")
{'run': run, 'read': read}[sys.argv[1]]()
