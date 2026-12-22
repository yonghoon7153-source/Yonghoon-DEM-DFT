"""agy P1-2 · P2 재현 — 봉인된 축 ① · ③ 원자료에서 M 이 금속으로 가는 설계 · 호스트의 Ni 금속 · 조성 꼴 몫 (자유도 보정)."""
import json, sys, re
from collections import defaultdict
from pathlib import Path
R = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R/'tools/space'))
import htcs_designs as h
B = R/'db/raw/cascade_axis_ncm_v2_2026_11_04'; AN = set('O S N P F Cl Br I'.split())
ds = {d['id']: d for d in json.loads((R/h.OUT).read_text())['designs']}; elig = {d['M'] for d in ds.values() if d['shortlist_ok']}
def frac(f):
    out = defaultdict(float)
    for e, n in re.findall(r'([A-Z][a-z]?)([\d.]*)', f): out[e] += float(n) if n else 1.
    return out
def products(rx): return [(float(m.group(1) or 1), m.group(2)) for m in (re.match(r'\s*([\d.eE-]+)?\s*([A-Z][A-Za-z0-9().]*)', t) for t in rx.split('->')[1].split(' + ')) if m]
def metal_share(rx, M):
    tot = met = 0.
    for n, f in products(rx):
        c = frac(f); k = n*c.get(M, 0); tot += k
        if k and not set(c) & AN: met += k
    return met/tot if tot else None
LI = R/'db/raw/cascade_axis_li_2026_11_04'
rows = lambda f: [json.loads(l) for l in open((LI if 'li.jsonl' in f else B)/f) if l.strip()]
H = [r for r in rows('host.jsonl') if r['cathode'] == 'LNO_half'][0]; print('도핑 안 한 호스트 | Li0.5NiO2: Ni 가 금속으로', f"{metal_share(H['reaction'], 'Ni'):.3f}")
for f, nm in (('designs_lno.jsonl', 'Li0.5NiO2'), ('designs_li.jsonl', 'Li 금속')):
    rs = [r for r in rows(f) if 'half' in r.get('cathode', 'half') or f == 'designs_li.jsonl']; seen = {}
    for r in rs:
        M = [e for e in frac(r['species']) if e not in AN and e != 'Li']
        if not M: continue
        s = metal_share(r['reaction'], M[0])
        if s is not None: seen.setdefault(M[0], []).append(s)
    ni = sum((metal_share(r['reaction'], 'Ni') or 0) > 0 for r in rs) if 'lno' in f else None
    bad = {m: round(max(v), 2) for m, v in seen.items() if max(v) >= .01}
    print(f'{nm}: 행 {len(rs)} · 원소 {len(seen)} · M 이 1 % 넘게 금속 · 합금으로 가는 원소 {len(bad)} {bad}' + (f' · Ni 금속이 나오는 설계 {ni}/{len(rs)}' if ni is not None else ''), '· 그 가운데 후보 자격', sorted(set(bad) & elig))
had = {e for r in rows('designs_lno.jsonl') for e in frac(r['species']) if e not in AN and e != 'Li'}
print(f'후보 자격 원소 {len(elig)} 가운데 이 자료에 없는 것 {len(elig - had)} (금속으로 가는지 모른다): {sorted(elig - had)}')
for ax in ('①', '③'):
    r = h.shape(R)[ax]; n, k = r['n'], r['꼴_수']; e = r['꼴_사이_몫_pct']/100
    print(f"{ax} 꼴이 정하는 몫 {100*e:.1f} % · 꼴이 {k} 개나 되는 것을 빼고 보정하면 {100*(1-(1-e)*(n-1)/(n-k)):.1f} %")
# 10-14 데모에서 UMA 가 MP 와 다른 구조를 고른 상
c = json.loads((R/'db/raw/cascade_dissolution_2026_10_14/result/combine_report.json').read_text())['phases']
g = sorted((v.get('uma_gain_vs_mp_ground_eV_per_fu') or 0, m) for m, v in c.items() if v.get('flag') == 'uma_prefers_other')
print(f"UMA 가 MP 바닥상태와 다른 구조를 고른 상 {len(g)}/{len(c)} · 차이 중앙값 {g[len(g)//2][0]:.3f} · 0.05 eV 넘는 것 {[(m, round(x, 2)) for x, m in g if x > .05]} (eV/화학식)")
# 0.10 eV/atom 안 황화물 · 염화물이 둘 이하인 원소
low = {}
for an in ('S', 'Cl'):
    d = json.loads((R/f'db/raw/dopant_pool_audit_2026_12_16/gabia/mp_binaries_{an}.json').read_text()); rows_ = d if isinstance(d, list) else next(v for v in d.values() if isinstance(v, list) and v and isinstance(v[0], dict))
    cnt = defaultdict(int)
    for r in rows_:
        els = r.get('elements') or list(frac(r['formula_pretty'])); o = [e for e in els if e != an]
        if len(o) == 1 and (r.get('is_stable') or (r.get('energy_above_hull') is not None and r['energy_above_hull'] <= .10)): cnt[o[0]] += 1
    low[an] = cnt
E58 = sorted({d['M'] for d in ds.values()}); thin = [e for e in E58 if low['S'][e] <= 2 or low['Cl'][e] <= 2]
print(f"MP 에 0.10 eV/atom 안 황화물이나 염화물이 둘 이하인 원소 {len(thin)}/{len(E58)} · 황화물이 하나도 없는 원소 {[e for e in E58 if not low['S'][e]]}")
# 'UMA 와 DFT 자리 에너지의 차 0.171 eV/Nd' 의 출처 (회신은 출처를 안 적었다) — 같은 Rietveld 셀의 두 값
u = re.search(r'"ΔG_site_UMA_eV_per_Nd": ([\d.]+)', (R/'db/properties/ndo_site_uma_rietveld_readout_2026_10_15.json').read_text()).group(1)
q = re.search(r'\+(0\.490) eV/Nd', (R/'db/properties/ndo_site_dft_runlog_2026_10_15.json').read_text()).group(1)
print(f'Nd 자리 에너지: DFT {q} (V₀ · 이온 이완) · UMA {u} → 차 {float(q) - float(u):.3f} eV/Nd')
