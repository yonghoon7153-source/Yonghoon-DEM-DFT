import json, hashlib, re, sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

ROOT = Path('/tmp/gw_review_cd0a03148')
OUT_DIR = Path('/tmp/gw_probe_3')
OUT_DIR.mkdir(parents=True, exist_ok=True)

s6 = json.loads((ROOT / 'db/properties/dopant_pool_audit.json').read_text(encoding='utf-8'))
oxi = json.loads((ROOT / 'db/external/pymatgen_oxidation_states/common_2026_12_15.json').read_text(encoding='utf-8'))
des = json.loads((ROOT / 'db/properties/space_htcs_designs.json').read_text(encoding='utf-8'))
card = json.loads((ROOT / 'db/properties/space_htcs_estimand_2026_12_22.json').read_text(encoding='utf-8'))

# Verify input SHA256s in space_htcs_designs.json
sha_checks = {}
for rel, recorded in des['inputs'].items():
    actual = hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
    sha_checks[rel] = {'recorded': recorded, 'actual': actual, 'match': recorded == actual}

# Verify raw S6 structure
pl = s6['primary_lists']['compound']
auto_list = list(pl['overlap']) + list(pl['auto_only'])
roster_list = list(pl['overlap']) + [r['key'] for r in pl['roster_only']]

ANIONS = {'O': -2, 'S': -2, 'N': -3, 'F': -1, 'Cl': -1, 'Br': -1, 'I': -1}
HOST = {'Li': 24, 'P': 4, 'S': 20, 'Cl': 4}
NOBLE = {'Ru', 'Rh', 'Pd', 'Os', 'Ir', 'Pt', 'Au'}
F4_ALL = {'Ce', 'Pr', 'Nd', 'Sm', 'Eu', 'Gd', 'Tb', 'Dy', 'Ho', 'Er', 'Tm', 'Yb', 'Lu'}
# Electron configuration for 4f: Z(La)=57 (4f0), Ce=58..Lu=71.
# For q=+3: La3+ 4f0, Ce3+ 4f1, Pr3+ 4f2, Nd3+ 4f3, Pm3+ 4f4, Sm3+ 4f5, Eu3+ 4f6, Gd3+ 4f7,
#           Tb3+ 4f8, Dy3+ 4f9, Ho3+ 4f10, Er3+ 4f11, Tm3+ 4f12, Yb3+ 4f13, Lu3+ 4f14
# For q=+4: Ce4+ 4f0
# For q=+2: Eu2+ 4f7
Z_LANTH = {'La':57,'Ce':58,'Pr':59,'Nd':60,'Pm':61,'Sm':62,'Eu':63,'Gd':64,'Tb':65,'Dy':66,'Ho':67,'Er':68,'Tm':69,'Yb':70,'Lu':71}
def f_electrons(m, q):
    if m not in Z_LANTH:
        return None
    # Neutral lanthanide valence electrons above Xe (Z=54) is Z - 54.
    # For Ln^{q+}, remaining electrons above Xe are (Z - 54) - q, which occupy 4f (for q>=2).
    n = (Z_LANTH[m] - 54) - q
    return n

D_GROUP = {
    'Sc': 3, 'Ti': 4, 'V': 5, 'Cr': 6, 'Mn': 7, 'Fe': 8, 'Co': 9, 'Ni': 10, 'Cu': 11, 'Zn': 12,
    'Y': 3, 'Zr': 4, 'Nb': 5, 'Mo': 6, 'Tc': 7, 'Ru': 8, 'Rh': 9, 'Pd': 10, 'Ag': 11, 'Cd': 12,
    'Hf': 4, 'Ta': 5, 'W': 6, 'Re': 7, 'Os': 8, 'Ir': 9, 'Pt': 10, 'Au': 11, 'Hg': 12
}
PLUS_U = {'Co', 'Cr', 'Fe', 'Mn', 'Mo', 'Ni', 'V', 'W'}

def parse_f(f):
    c = Counter()
    for e, n in re.findall(r'([A-Z][a-z]?)(\d*)', f):
        c[e] += int(n) if n else 1
    assert ''.join(f'{e}{n}' for e, n in re.findall(r'([A-Z][a-z]?)(\d*)', f)) == f, f"Parse mismatch: {f}"
    return dict(c)

def split_bin(f):
    c = parse_f(f)
    els = list(c.keys())
    assert len(els) == 2, f"Not binary: {f}"
    xs = [e for e in els if e in ANIONS]
    ms = [e for e in els if e not in ANIONS]
    assert len(xs) == 1 and len(ms) == 1, f"Bad binary split: {f}"
    m, x = ms[0], xs[0]
    q = Fraction(-ANIONS[x] * c[x], c[m])
    return m, x, q

# Independently trace pipeline 731 -> 397 -> 76 -> 122 -> 48
status_counts = Counter()
kept = defaultdict(list)
dropped_by_status = defaultdict(list)
dropped_mq = defaultdict(lambda: defaultdict(list))

for f in auto_list:
    m, x, q = split_bin(f)
    if q.denominator != 1:
        st = '비정수'
        dropped_by_status[st].append(f)
        dropped_mq[st][(m, str(q))].append(f)
    else:
        qi = int(q)
        if qi in (oxi['common'][m] or []):
            st = '흔한'
            kept[(m, qi)].append(f)
        elif (m, qi) == ('Cu', 1):
            st = '예외'
            kept[(m, qi)].append(f)
        elif qi in (oxi['icsd'].get(m) or []):
            st = 'ICSD 만'
            dropped_by_status[st].append(f)
            dropped_mq[st][(m, qi)].append(f)
        else:
            st = '표 밖'
            dropped_by_status[st].append(f)
            dropped_mq[st][(m, qi)].append(f)
    status_counts[st] += 1

# Roster (91) mapping
roster_mq = defaultdict(list)
roster_skipped = []
for f in roster_list:
    c = parse_f(f)
    if len(c) != 2:
        roster_skipped.append((f, 'non-binary'))
        continue
    xs = [e for e in c if e in ANIONS]
    ms = [e for e in c if e not in ANIONS]
    if len(xs) != 1 or len(ms) != 1:
        roster_skipped.append((f, 'anion/metal split'))
        continue
    m, x = ms[0], xs[0]
    q = Fraction(-ANIONS[x] * c[x], c[m])
    if m in HOST:
        roster_skipped.append((f, f'host element {m}'))
    elif q.denominator != 1:
        roster_skipped.append((f, f'non-int q={q}'))
    else:
        roster_mq[(m, int(q))].append(f)

# Compare kept vs space_htcs_designs.json
des_by_id = {d['id']: d for d in des['designs']}
indep_ids = {f'{m}{q}' for (m, q) in kept}
assert indep_ids == set(des_by_id.keys()), f"ID mismatch: {indep_ids ^ set(des_by_id.keys())}"

# Check cell counts
total_cells = 0
for d in des['designs']:
    q = d['q']
    expected_sites = (['Li'] if q <= 4 else []) + (['P'] if q >= 3 else [])
    actual_sites = [c['site'] for c in d['cells']]
    assert actual_sites == expected_sites, f"Site mismatch for {d['id']}"
    total_cells += len(actual_sites)

# Breakdown by q
by_q = defaultdict(lambda: {'eligible': [], 'ineligible': []})
control_map = {c['id']: c['class'] for c in card['machine (도구가 읽는 칸)']['controls']}

for d in des['designs']:
    m, q = d['M'], d['q']
    fe = f_electrons(m, q)
    de = (D_GROUP[m] - q) if m in D_GROUP else None
    entry = {
        'id': d['id'], 'M': m, 'q': q,
        'in_91': bool(d['in_91']), 'in_91_list': d['in_91'],
        'compounds_n': len(d['compounds']), 'compounds': d['compounds'],
        'order_group': d['order_group'],
        'flags': d['flags'],
        'control_class': control_map.get(d['id']),
        'd_e': de, 'f_e': fe,
        'open_f': (fe is not None and 1 <= fe <= 13),
        'plus_u': m in PLUS_U,
        'n_cells': len(d['cells']),
    }
    if d['shortlist_ok']:
        by_q[q]['eligible'].append(entry)
    else:
        by_q[q]['ineligible'].append(entry)

# Check why order_group 1 has 34 vs 37 in_91
in_91_not_g1 = [(d['id'], d['order_group'], d['flags'], d['in_91']) for d in des['designs'] if d['in_91'] and d['order_group'] != 1]

# Check roster_only from S6
roster_only_details = pl['roster_only']

# Check what common oxidation states in icsd/out-of-table were dropped
icsd_dropped_summary = sorted([(f'{m}{q}', sorted(fs)) for (m, q), fs in dropped_mq['ICSD 만'].items()])
out_dropped_summary = sorted([(f'{m}{q}', sorted(fs)) for (m, q), fs in dropped_mq['표 밖'].items()])

# Check which elements of the 58 have multiple oxidation states in the 76
el_qs = defaultdict(list)
for d in des['designs']:
    el_qs[d['M']].append((d['q'], d['shortlist_ok'], d['flags']))
multi_q = {m: v for m, v in sorted(el_qs.items()) if len(v) > 1}

# Check S6 element list vs 58 elements in designs
s6_elements = set()
for f in auto_list:
    m, x, q = split_bin(f)
    s6_elements.add(m)
des_elements = {d['M'] for d in des['designs']}

# Check eligible elements with open 4f, metalloid/toxic/hazardous, +U, redox, etc.
elig_all = [d for d in des['designs'] if d['shortlist_ok']]
elig_open_f = [d['id'] for d in elig_all if (f_electrons(d['M'], d['q']) is not None and 1 <= f_electrons(d['M'], d['q']) <= 13)]
elig_closed_f_ln = [d['id'] for d in elig_all if (f_electrons(d['M'], d['q']) in (0, 14))]
elig_f4_valence = [d['id'] for d in elig_all if '4f 산화수 여럿' in d['flags']]
elig_plus_u = [d['id'] for d in elig_all if '+U 원소' in d['flags']]
elig_new = [d['id'] for d in elig_all if not d['in_91']]
elig_in91 = [d['id'] for d in elig_all if d['in_91']]

# Check card §2-0 claim: "자격 48 (아는 것 29 · 새것 19 · 새것 중 희토류 12)"
# Note: Rare earths = Sc, Y, La..Lu
RE_ALL = {'Sc', 'Y', 'La', 'Ce', 'Pr', 'Nd', 'Pm', 'Sm', 'Eu', 'Gd', 'Tb', 'Dy', 'Ho', 'Er', 'Tm', 'Yb', 'Lu'}
elig_new_re = [d['id'] for d in elig_all if (not d['in_91']) and d['M'] in RE_ALL]
elig_new_non_re = [d['id'] for d in elig_all if (not d['in_91']) and d['M'] not in RE_ALL]

# Check what is in S6 raw metadata
s6_meta = {k: v for k, v in s6.items() if k not in ('primary_lists', 'sensitivity', 'records')}

report = {
    'sha_checks': sha_checks,
    'pipeline_counts': {
        'auto_compounds': len(auto_list),
        'status_counts': dict(status_counts),
        'passed_compounds': status_counts['흔한'] + status_counts['예외'],
        'unique_mq': len(kept),
        'unique_elements_in_designs': len(des_elements),
        'unique_elements_in_s6_auto': len(s6_elements),
        'elements_lost_from_s6': sorted(s6_elements - des_elements),
        'total_cells': total_cells,
        'eligible': len(elig_all),
        'ineligible': len(des['designs']) - len(elig_all),
        'elig_in91': len(elig_in91),
        'elig_new': len(elig_new),
        'elig_new_re': elig_new_re,
        'elig_new_non_re': elig_new_non_re,
    },
    'in_91_not_order_group_1': in_91_not_g1,
    'roster_skipped': roster_skipped,
    'roster_only_from_s6': roster_only_details,
    'elig_hazards_summary': {
        'open_4f_in_eligible': elig_open_f,
        'closed_4f_ln_in_eligible': elig_closed_f_ln,
        'f4_multi_valence_in_eligible': elig_f4_valence,
        'plus_u_in_eligible': elig_plus_u,
    },
    'by_q': {str(q): by_q[q] for q in sorted(by_q)},
    'multi_q_elements': multi_q,
    'icsd_dropped_mq': icsd_dropped_summary,
    'out_of_table_dropped_mq': out_dropped_summary,
    's6_meta_keys': list(s6.keys()),
}

(OUT_DIR / 'audit_1_pipeline_eligibility.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')

print("=== PIPELINE COUNTS ===")
print(json.dumps(report['pipeline_counts'], ensure_ascii=False, indent=2))
print("\n=== SHA CHECKS ===")
print(json.dumps(sha_checks, ensure_ascii=False, indent=2))
print("\n=== IN_91 NOT IN ORDER_GROUP 1 ===")
print(in_91_not_g1)
print("\n=== BY OXIDATION STATE q = 1..7 ===")
for q in sorted(by_q):
    el = by_q[q]['eligible']
    inel = by_q[q]['ineligible']
    print(f"\n--- q = {q}: total={len(el)+len(inel)} | eligible={len(el)} | ineligible={len(inel)} ---")
    print("  ELIGIBLE:")
    for e in el:
        tags = []
        if e['control_class']: tags.append(f"CTRL:{e['control_class']}")
        if e['in_91']: tags.append("in91")
        else: tags.append("NEW")
        if e['open_f']: tags.append(f"4f^{e['f_e']}(OPEN-f)")
        elif e['f_e'] is not None: tags.append(f"4f^{e['f_e']}")
        if e['d_e'] is not None: tags.append(f"d^{e['d_e']}")
        if e['plus_u']: tags.append("+U")
        if e['flags']: tags.append(f"flags={e['flags']}")
        print(f"    {e['id']:5s} (g{e['order_group']}, {e['n_cells']}c, {e['compounds_n']}cmpds): {' | '.join(tags)}")
    print("  INELIGIBLE:")
    for e in inel:
        tags = [f"flags={e['flags']}"]
        if e['control_class']: tags.append(f"CTRL:{e['control_class']}")
        if e['in_91']: tags.append("in91")
        else: tags.append("NEW")
        if e['d_e'] is not None: tags.append(f"d^{e['d_e']}")
        if e['f_e'] is not None: tags.append(f"4f^{e['f_e']}")
        print(f"    {e['id']:5s} (g{e['order_group']}, {e['n_cells']}c): {' | '.join(tags)}")

print("\n=== ICSD-ONLY DROPPED (M, q) ===")
for mq, fs in icsd_dropped_summary:
    print(f"  {mq:5s}: {fs}")
print("\n=== OUT-OF-TABLE DROPPED (M, q) ===")
for mq, fs in out_dropped_summary:
    print(f"  {mq:5s}: {fs}")
print("\n=== ROSTER ONLY (in 91, not in S6 auto) ===")
print(json.dumps(roster_only_details, ensure_ascii=False, indent=2))
