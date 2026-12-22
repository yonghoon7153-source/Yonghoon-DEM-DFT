import json, hashlib, re, math, itertools
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

ROOT = Path('/tmp/gw_review_cd0a03148')
OUT_DIR = Path('/tmp/gw_probe_3')

card_text = (ROOT / 'db/properties/space_htcs_estimand_2026_12_22.json').read_text(encoding='utf-8')
des_text = (ROOT / 'db/properties/space_htcs_designs.json').read_text(encoding='utf-8')

# 1. Duplicate JSON key check!
def check_dup_keys(text, name):
    dups = []
    def hook(pairs):
        seen = set()
        d = {}
        for k, v in pairs:
            if k in seen:
                dups.append(k)
            seen.add(k)
            d[k] = v
        return d
    obj = json.loads(text, object_pairs_hook=hook)
    return obj, dups

card, card_dups = check_dup_keys(card_text, 'card')
des, des_dups = check_dup_keys(des_text, 'designs')
print(f"Duplicate JSON keys: card={card_dups}, designs={des_dups}")

mc = card['machine (도구가 읽는 칸)']
ids = {d['id']: d for d in des['designs']}

# 2. Check card_sha256 in decisions.json!
decs = json.loads((ROOT / 'db/governance/decisions.json').read_text(encoding='utf-8'))
dec_list = decs if isinstance(decs, list) else decs.get('decisions', list(decs.values()))
gw_dec = [x for x in dec_list if isinstance(x, dict) and x.get('id') == card['decision']]
actual_card_sha = hashlib.sha256((ROOT / 'db/properties/space_htcs_estimand_2026_12_22.json').read_bytes()).hexdigest()
print(f"Decision found: {len(gw_dec)}")
if gw_dec:
    d0 = gw_dec[0]
    print(f"  decision card_sha256: {d0.get('card_sha256')}")
    print(f"  actual   card_sha256: {actual_card_sha}")
    print(f"  match: {d0.get('card_sha256') == actual_card_sha}")
    print(f"  decision_state: {d0.get('decision_state')}, status: {d0.get('status')}")

# 3. Check 1b_설계_선언 host sha256 prefix
actual_cif_sha = hashlib.sha256((ROOT / 'db/structures/comp1_V0_k444.cif').read_bytes()).hexdigest()
print(f"\nHost CIF sha256: {actual_cif_sha}")
print(f"  Card 1b host mentions '1ef12658d2c64346': {'1ef12658d2c64346' in card['1b_설계_선언']['host']} (match={actual_cif_sha.startswith('1ef12658d2c64346')})")

# 4. Compare prose 2-3 controls vs machine.controls!
prose_ctrls = card['2-3_대조_라벨 (실험 · 결과 전 봉인)']['라벨']
mach_ctrls = mc['controls']
print(f"\nControls count: prose={len(prose_ctrls)}, machine={len(mach_ctrls)}")
for pc, mcc in zip(prose_ctrls, mach_ctrls):
    p_dig = pc['digest'].replace('litdb/papers/', '')
    diffs = []
    if pc['id'] != mcc['id']: diffs.append(f"id: {pc['id']} vs {mcc['id']}")
    if pc['등급'] != mcc['class']: diffs.append(f"class: {pc['등급']} vs {mcc['class']}")
    if p_dig != mcc['digest']: diffs.append(f"digest: {p_dig} vs {mcc['digest']}")
    if diffs:
        print(f"  MISMATCH: {diffs}")
print("Prose vs machine controls id/class/digest checked.")

# 5. Inspect EVERY control quote in its actual digest file (context around quote)!
print("\n=== CONTROL DIGEST QUOTES & CONTEXT ===")
quote_audit = []
for mcc in mach_ctrls:
    p = ROOT / 'litdb/papers' / mcc['digest']
    txt = p.read_text(encoding='utf-8')
    q = mcc['quote']
    lines = txt.splitlines()
    hits = [(i+1, ln) for i, ln in enumerate(lines) if q in ln]
    quote_audit.append({'id': mcc['id'], 'class': mcc['class'], 'digest': mcc['digest'], 'quote': q, 'n_hits': len(hits), 'lines': hits[:2]})
    print(f"  {mcc['id']:4s} [{mcc['class']:7s}] hits={len(hits)} | quote=«{q}»")
    for lno, ln in hits[:1]:
        print(f"       L{lno}: {ln[:160]}")

# 6. Check EVERY prose number vs machine / designs!
print("\n=== PROSE vs MACHINE CROSS-CHECKS ===")
# 6a. Cell counts
gate_ctrls = [c for c in mach_ctrls if c['class'] != '기록만']
rec_ctrls = [c for c in mach_ctrls if c['class'] == '기록만']
gate_cells = sum(len(ids[c['id']]['cells']) for c in gate_ctrls)
rec_cells = sum(len(ids[c['id']]['cells']) for c in rec_ctrls)
rest_cells = des['counts']['셀'] - gate_cells - rec_cells
print(f"Control cells: gate={gate_cells} (machine={mc['cells']['대조_판정']}), rec={rec_cells} (machine={mc['cells']['대조_기록']}), rest={rest_cells} (machine={mc['cells']['지도_나머지']})")
print("  gate_ctrls breakdown:", [(c['id'], c['class'], len(ids[c['id']]['cells']), [x['site'] for x in ids[c['id']]['cells']]) for c in gate_ctrls])
print("  rec_ctrls  breakdown:", [(c['id'], c['class'], len(ids[c['id']]['cells']), [x['site'] for x in ids[c['id']]['cells']]) for c in rec_ctrls])

# 6b. Check "배치를 뽑아서 쓰는 대조 13 셀" in §2-4 and G1
geo_conf = mc['geometry']['서로_다른_배치']
sampled_gate_cells = []
exact_gate_cells = []
for c in gate_ctrls:
    d = ids[c['id']]
    for cell in d['cells']:
        key = f"{cell['site']}{d['q']}"
        nc = geo_conf[key]
        if nc > 40:
            sampled_gate_cells.append((c['id'], key, nc))
        else:
            exact_gate_cells.append((c['id'], key, nc))
print(f"\nSampled gate control cells (>40 base confs): {len(sampled_gate_cells)} -> {sampled_gate_cells}")
print(f"Exact-base gate control cells (<=40 base confs): {len(exact_gate_cells)} -> {exact_gate_cells}")
# Note: in 2-2, <=40 base confs STILL fill remaining slots up to 40 with random single-Li moves!

# 6c. Check G5 size-check cell count: Ag, Si, Y
g5_els = ['Ag1', 'Si4', 'Y3']
g5_cells = [(e, len(ids[e]['cells']), [x['site'] for x in ids[e]['cells']]) for e in g5_els]
print(f"\nG5 elements (Ag1, Si4, Y3) 52-atom cell count: sum={sum(x[1] for x in g5_cells)} -> {g5_cells}")
print("  Card §2-1 Stage 2 says: '크기 확인 3 (104 원자 · Ag · Si · Y)'")
print("  Card §8 셈 says: '판정에 쓰는 것 45 묶음 (대조 38 + 호스트 1 + 크기 확인 3 셀 × 2 배)' (38+1+6=45)")
print("  Card §2-1 Stage 4 says: '대조 3 (Ag · Si · Y)'")

# 6d. Check Stage 1 anion path stoichiometry!
# Card §2-1: "O 길 = S 를 O 로 q/2 개 · N 길 = S 를 N 으로 q/3 개 + Li q/3 개"
print("\n=== STAGE 1 ANION PATH STOICHIOMETRY CHECK ===")
for q in range(1, 8):
    o_rep = Fraction(q, 2)
    n_rep = Fraction(q, 3)
    # Wait: S has charge -2, O has charge -2 -> replacing S with O is charge neutral (0 change)!
    # S has charge -2, N has charge -3 -> replacing S with N changes charge by -1 per N -> requires +1 Li per N!
    # So replacing q/3 S with q/3 N and adding q/3 Li is charge neutral!
    # BUT IS q/2 or q/3 AN INTEGER?! For odd q (1,3,5,7), q/2 is FRACTIONAL (0.5, 1.5, 2.5, 3.5)!
    # For q not divisible by 3 (1,2,4,5,7), q/3 is FRACTIONAL (1/3, 2/3, 4/3, 5/3, 7/3)!
    # (MP closed-system reaction uses fractional composition, so it works mathematically in pymatgen Composition,
    #  WAIT: check Li + q/3 vs cell stoichiometry AND check whether S=20 - q/2 >= 0, Li >= 0!)
    print(f"  q={q}: O-path replaces {o_rep} S->O (int? {o_rep.denominator==1}) | N-path replaces {n_rep} S->N & +{n_rep} Li (int? {n_rep.denominator==1})")

# 6e. Check G4 exact probabilities and baselines independently (brute force / DP)!
g4 = mc['G4']
good_ids = [c['id'] for c in mach_ctrls if c['class'] == '녹음']
poor_ids = [c['id'] for c in mach_ctrls if c['class'] == '거의 안 녹음']
pair_only_ids = [c['id'] for c in mach_ctrls if c['class'] == '짝 시험만']
all_g4_ids = sorted(good_ids + poor_ids + pair_only_ids)
print(f"\nG4 IDs ({len(all_g4_ids)}): good={good_ids}, poor={poor_ids}, pair_only={pair_only_ids}")

# Independently compute p_exact for n1=3, n2=8, u<=3
n1, n2 = len(good_ids), len(poor_ids)
u_counts = Counter()
for comb_idx in itertools.combinations(range(n1+n2), n1):
    # number of pairs (g, p) with p < g
    g_set = set(comb_idx)
    p_list = [i for i in range(n1+n2) if i not in g_set]
    u = sum(1 for g in comb_idx for p in p_list if p < g)
    u_counts[u] += 1
p_ex_num = sum(v for u, v in u_counts.items() if u <= g4['u_max'])
p_ex_den = math.comb(n1+n2, n1)
print(f"Indep p_exact: {p_ex_num}/{p_ex_den} = {p_ex_num/p_ex_den:.6f} (card={g4['p_exact']})")

# Independently verify p_joint (a)+(b) and (a)+(b)+(c) via exact DP over subsets (and compare with Monte Carlo!)
def indep_prob(good, poor, pair_list, u_max):
    elems = sorted(set(good) | set(poor) | {x for p in pair_list for x in p})
    idx = {e: i for i, e in enumerate(elems)}
    prereq = [0] * len(elems)
    for a, b in pair_list:
        prereq[idx[b]] |= (1 << idx[a])
    g_mask = sum(1 << idx[e] for e in good)
    p_set = {idx[e] for e in poor}
    dp = {(0, 0): 1}
    for step in range(len(elems)):
        ndp = defaultdict(int)
        for (mask, u), ways in dp.items():
            for i in range(len(elems)):
                if (mask >> i) & 1: continue
                if (prereq[i] & mask) != prereq[i]: continue
                # placing i at current rank (larger than all already placed in mask)
                # if i is in poor, wait: i is larger than placed goods -> NOT inverted!
                # i is SMALLER than unplaced goods -> each unplaced good contributes +1 inversion!
                add_u = bin(g_mask & ~mask).count('1') if i in p_set else 0
                if u + add_u <= u_max:
                    ndp[(mask | (1 << i), u + add_u)] += ways
        dp = ndp
    total_ways = sum(dp.values())
    return Fraction(total_ways, math.factorial(len(elems)))

p_ab = indep_prob(good_ids, poor_ids, g4['same_q_pairs'], g4['u_max'])
p_abc = indep_prob(good_ids, poor_ids, g4['same_q_pairs'] + g4['heavy_pairs'], g4['u_max'])
print(f"Indep p_(a)+(b): {p_ab} = {float(p_ab):.6f} (card prose: 331/30240 = {331/30240:.6f})")
print(f"Indep p_(a)+(b)+(c): {p_abc} = {float(p_abc):.6f} (card machine: {g4['p_joint']})")

# 7. Check ALL silent holes in htcs_designs.py check()!
# Check which top-level keys of machine block are checked vs unchecked by htcs_designs.py check()
htcs_src = (ROOT / 'tools/space/htcs_designs.py').read_text(encoding='utf-8')
mc_keys = list(mc.keys())
print("\n=== MACHINE KEYS vs htcs_designs.py check() ===")
for k in mc_keys:
    in_check = f"'{k}'" in htcs_src.split('def check(')[1].split('def selftest(')[0]
    print(f"  machine['{k}']: referenced in check()? {in_check}")

# Check if any 20-property script exists anywhere in the repo!
print("\n=== SEARCH FOR 20-PROPERTY ELEMENT TABLE TEST IN REPO ===")
hits_20 = []
for p in (ROOT / 'tools').rglob('*.py'):
    t = p.read_text(encoding='utf-8', errors='ignore')
    if 'thermal_conductivity' in t or 'pymatgen' in t and 'atomic_mass' in t:
        hits_20.append(str(p.relative_to(ROOT)))
print("Files matching thermal_conductivity / pymatgen element-table test:", hits_20)

# 8. Independently run the 20 element-table properties test if pymatgen is installed!
print("\n=== INDEPENDENT 20 ELEMENT-TABLE PROPERTIES TEST ===")
try:
    from pymatgen.core import Element
    import pymatgen.core as pmc
    print("pymatgen-core version:", getattr(pmc, '__version__', 'unknown'))
    test_props = [
        'Z', 'atomic_mass', 'atomic_radius', 'atomic_radius_calculated', 'van_der_waals_radius',
        'X', 'electron_affinity', 'ionization_energy', 'row', 'group', 'mendeleev_no',
        'melting_point', 'boiling_point', 'density_of_solid', 'molar_volume',
        'thermal_conductivity', 'electrical_resistivity', 'youngs_modulus', 'bulk_modulus',
        'average_ionic_radius', 'average_cationic_radius'
    ]
    def eval_prop(fn, sign=1):
        vals = {}
        for eid in all_g4_ids:
            v = fn(ids[eid]['M'], ids[eid]['q'])
            if v is None or (isinstance(v, float) and math.isnan(v)):
                return None
            vals[eid] = sign * float(v)
        # U
        u = sum(1.0 if vals[b] < vals[g] else 0.5 if vals[b] == vals[g] else 0.0 for g in good_ids for b in poor_ids)
        ok_a = u <= 3.0
        ok_b = all(vals[g] < vals[b] for g, b in g4['same_q_pairs'])
        ok_c = all(vals[g] < vals[b] for g, b in g4['heavy_pairs'])
        return {'u': u, 'a': ok_a, 'b': ok_b, 'c': ok_c, 'vals': vals}

    prop_results = []
    for pname in test_props:
        for sign, sname in ((1, '+'), (-1, '-')):
            def getter(m, q, pn=pname):
                el = Element(m)
                v = getattr(el, pn, None)
                if v is None: return None
                return float(v)
            res = eval_prop(getter, sign)
            if res is None:
                continue
            if res['a'] and res['b']:
                prop_results.append((f"{sname}{pname}", res['u'], res['a'], res['b'], res['c']))
                print(f"  PASSES (a)&(b): {sname}{pname:28s} | U={res['u']:.1f} | (a)={res['a']} (b)={res['b']} (c)={res['c']}")
    # Also check ionic radius for exact oxidation state!
    for sign, sname in ((1, '+'), (-1, '-')):
        def get_ir(m, q):
            el = Element(m)
            r = el.ionic_radii.get(q)
            return float(r) if r is not None else None
        res = eval_prop(get_ir, sign)
        if res:
            print(f"  ionic_radius(q) {sname}: U={res['u']:.1f} | (a)={res['a']} (b)={res['b']} (c)={res['c']}")
except Exception as ex:
    print("pymatgen test error:", ex)

# Save summary
summary = {
    'duplicate_keys': {'card': card_dups, 'designs': des_dups},
    'card_sha256': actual_card_sha,
    'cif_sha256': actual_cif_sha,
    'quote_audit': quote_audit,
    'sampled_gate_cells': sampled_gate_cells,
    'exact_gate_cells': exact_gate_cells,
    'g5_cells': g5_cells,
    'p_exact': [p_ex_num, p_ex_den],
    'p_ab': [p_ab.numerator, p_ab.denominator],
    'p_abc': [p_abc.numerator, p_abc.denominator],
    'machine_keys_in_check': {k: (f"'{k}'" in htcs_src.split('def check(')[1].split('def selftest(')[0]) for k in mc_keys},
}
(OUT_DIR / 'audit_3_code_card_consistency.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding='utf-8')
