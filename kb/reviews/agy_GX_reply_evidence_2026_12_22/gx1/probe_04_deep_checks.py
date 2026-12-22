import json, sys, os
from pathlib import Path
import numpy as np
from scipy.optimize import linprog

ROOT = Path('/tmp/gx_review_3b889b39f')
sys.path.insert(0, str(ROOT / 'tools/space'))
import htcs_designs as hd

print('=== 1. CHECK LOCAL MP HULL DATA FOR Li6PS5Cl / Ag6PS5Cl / Cu6PS5Cl / Li7PS6 / LGPS ===')
for rel in [
    'db/properties/esw_lpscl_hull.json',
    'db/properties/cascade_dissolution_energy_demo_readout_2026_10_14.json',
]:
    p = ROOT / rel
    if p.exists():
        txt = p.read_text(encoding='utf-8')
        print(f'-- {rel} (len={len(txt)}) --')
        for kw in ('mp-985592', 'Li6PS5Cl', 'Ag6PS5Cl', 'Cu6PS5Cl', 'Li7PS6'):
            for li, ln in enumerate(txt.splitlines(), 1):
                if kw in ln:
                    print(f'  L{li}: {ln.strip()[:160]}')
                    break

# Check db/raw/cascade_dissolution_2026_10_14 and db/raw/li2s_cathode_doping_stage0_2026_12_15
for sub in ['db/raw/cascade_dissolution_2026_10_14', 'db/raw/li2s_cathode_doping_stage0_2026_12_15']:
    p = ROOT / sub
    if p.exists():
        files = sorted(str(f.relative_to(ROOT)) for f in p.rglob('*') if f.is_file())
        print(f'\nFiles under {sub} ({len(files)}): {files[:25]}')

# Check manifest_shell.json structure
ms_p = ROOT / 'db/raw/li2s_cathode_doping_stage0_2026_12_15/gabia/mp/manifest_shell.json'
if ms_p.exists():
    ms = json.loads(ms_p.read_text(encoding='utf-8'))
    print('\nmanifest_shell sample chemsys:', {k: ms['chemsys'][k] for k in list(ms['chemsys'])[:3]})
    # Check where actual structs are listed
    for p in sorted((ROOT / 'db/raw/li2s_cathode_doping_stage0_2026_12_15').rglob('*.json')):
        sz = p.stat().st_size
        if sz > 5000:
            print('  Large json:', p.relative_to(ROOT), sz)

# Search db/raw for mp-985592 or Li6PS5Cl energy_above_hull
print('\nSearching db/properties and db/raw for mp-985592 / Ag6PS5Cl / Cu6PS5Cl:')
for p in sorted((ROOT / 'db').rglob('*.json')):
    try:
        txt = p.read_text(encoding='utf-8')
    except Exception:
        continue
    for kw in ('mp-985592', 'Ag6PS5Cl', 'Cu6PS5Cl', 'Li10SiP2S12', 'Li10GeP2S12', 'Li10SnP2S12'):
        if kw in txt:
            for li, ln in enumerate(txt.splitlines(), 1):
                if kw in ln:
                    print(f'  {p.relative_to(ROOT)}:L{li} [{kw}]: {ln.strip()[:150]}')
                    break

print('\n=== 2. DILUTE-LIMIT LP (K=1000 vs K=10) WITH ACTIVE 4-Cl WALL (Li3YCl6 WINNING) ===')
# Make Li3YCl6 strongly stable so 52-atom cell hits 4-Cl starvation wall (alpha=4/6=0.6667)
els = ['Li', 'Y', 'P', 'S', 'Cl']
phases = [
    ('Li3PS4',  {'Li':3,'P':1,'S':4},       -32.1234567),
    ('Li2S',    {'Li':2,'S':1},             -11.2345678),
    ('LiCl',    {'Li':1,'Cl':1},            -8.3456789),
    ('Li3YCl6', {'Li':3,'Y':1,'Cl':6},      -65.4567891),
    ('Y2S3',    {'Y':2,'S':3},              -42.5678912),
    ('LiYS2',   {'Li':1,'Y':1,'S':2},       -27.6789123),
    ('S8',      {'S':1},                    -4.1111111),
    ('Li',      {'Li':1},                   -1.9123456),
]
A = np.array([[p[1].get(e, 0.0) for p in phases] for e in els])
c = np.array([p[2] for p in phases])
host = np.array([24.0, 0.0, 4.0, 20.0, 4.0])
doped = np.array([21.0, 1.0, 4.0, 20.0, 4.0])

res_h = linprog(c, A_eq=A, b_eq=host, method='highs')
res_d = linprog(c, A_eq=A, b_eq=doped, method='highs')
print(f'52-atom doped: E_LP={res_d.fun:.8f}, E_LP-E_LP(h)={res_d.fun-res_h.fun:.8f}, Li3YCl6={res_d.x[3]:.6f}, LiYS2={res_d.x[5]:.6f}, LiCl={res_d.x[2]:.6f}')
# Compare against 104-atom G5 cell (host + doped = 8 Cl >= 6 Cl!)
doped_104 = host + doped
res_h104 = linprog(c, A_eq=A, b_eq=2*host, method='highs')
res_d104 = linprog(c, A_eq=A, b_eq=doped_104, method='highs')
print(f'104-atom G5:   E_LP-E_LP(2h)={res_d104.fun-res_h104.fun:.8f}, Li3YCl6={res_d104.x[3]:.6f}, LiYS2={res_d104.x[5]:.6f}, LiCl={res_d104.x[2]:.6f}')
print(f'Cl-wall bias (52-atom minus 104-atom / dilute): {(res_d.fun-res_h.fun) - (res_d104.fun-res_h104.fun):+.6f} eV/M (makes 52-atom look falsely MORE soluble by this amount!)')
for K in [2, 10, 100, 1000]:
    bK = (K - 1) * host + doped
    rK = linprog(c, A_eq=A, b_eq=bK, method='highs')
    diff_E = rK.fun - K * res_h.fun
    resid = np.abs(A @ rK.x - bK).max()
    print(f'  K={K:4d}: diff_E={diff_E:.10f}, err_vs_K2={abs(diff_E-(res_d104.fun-res_h104.fun)):.2e}, resid={resid:.2e}, Li3YCl6={rK.x[3]:.6f}')

print('\n=== 3. CHECK 2-TERM CONFOUNDER RANGE & 1D DESCRIPTORS ON REV 2 (5 GOOD vs 5 POOR) ===')
card = hd.read_json(hd.CARD)
mc = card[hd.MACHINE]
dz = hd.build(hd.read_json(hd.S6), hd.read_json(hd.OXI))['designs']
ids = {d['id']: d for d in dz}
cls = {c['id']: c['class'] for c in mc['controls'] if c['class'] in (hd.GOOD, hd.POOR)}
m_map = {k: ids[k]['M'] for k in cls}
q_map = {k: ids[k]['q'] for k in cls}

# Check B/A passing range for E0 = |q - q_site| + r * Z
# Must satisfy U <= 3, Al3 < Y3,La3,Nd3 (needs r > 0 since charge_gap equal for q=3 and Z(Al)=13 < 39,57,60)
# and Ag1 < Y3: 0 + r*47 < 2 + r*39 => 8r < 2 => r < 0.25!
passing_r = []
for r in np.linspace(0.0, 0.30, 3001):
    val = {k: hd.charge_gap(q_map[k]) + r * hd.atomic_number(m_map[k]) for k in cls}
    g = hd.gate4(val, cls, m_map, q_map)
    if g['통과']:
        passing_r.append((round(float(r), 4), g['뒤집힌_짝']))
print(f'Confounder |q - q_site| + r*Z passes G4 for r in [{passing_r[0][0]}, {passing_r[-1][0]}] ({len(passing_r)}/3001 grid pts), min U = {min(x[1] for x in passing_r)}')
# Check what r=0.05/1.5 = 0.03333 gives on Rev 2:
r_card = 0.05 / 1.5
val_card = {k: 1.5 * hd.charge_gap(q_map[k]) + 0.05 * hd.atomic_number(m_map[k]) for k in cls}
print('Card ruler (1.5*|q-q_site| + 0.05*Z):', {k: round(v, 3) for k, v in sorted(val_card.items(), key=lambda x: x[1])})
print('  G4 result:', hd.gate4(val_card, cls, m_map, q_map))
# Check q*Z ruler:
val_qz = {k: q_map[k] * hd.atomic_number(m_map[k]) for k in cls}
print('Card ruler (q * Z):', sorted(val_qz.items(), key=lambda x: x[1]))
print('  G4 result:', hd.gate4(val_qz, cls, m_map, q_map))

# Check pymatgen Element descriptors on Rev 2!
try:
    from pymatgen.core import Element
    props = ['Z', 'atomic_mass', 'atomic_radius', 'atomic_radius_calculated', 'van_der_waals_radius',
             'mendeleev_no', 'X', 'row', 'group', 'thermal_conductivity', 'boiling_point', 'melting_point',
             'molar_volume', 'ionization_energy', 'electron_affinity', 'average_ionic_radius']
    hits_1d = []
    for prop in props:
        vals = {}
        ok = True
        for k in cls:
            el = Element(m_map[k])
            v = getattr(el, prop, None)
            if v is None:
                ok = False; break
            vals[k] = float(v)
        if not ok:
            continue
        for sign, tag in [(1, '+'), (-1, '-')]:
            sv = {k: sign * v for k, v in vals.items()}
            g = hd.gate4(sv, cls, m_map, q_map)
            if g['통과']:
                hits_1d.append((f'{tag}{prop}', g['뒤집힌_짝']))
    print('1D pymatgen descriptors passing Rev 2 G4:', hits_1d)
except Exception as e:
    print('pymatgen 1D scan error:', e)

print('\n=== 4. SYMMETRIC CUTS() COMPARISON ===')
# Show what symmetric cuts (good[-2], poor[1]) does on Probe 2A/2B vs current (max(good), poor[1])
ctl_ca_outlier = {
    'Ag1': 0.00, 'Mg2': 0.05, 'Si4': 0.10, 'Al3': 0.15, 'Ca2': 1.25,
    'Ta5': 0.80, 'Y3': 0.90, 'La3': 1.00, 'Nd3': 1.50, 'Sb5': 1.60,
}
good_s = sorted(ctl_ca_outlier[k] for k in cls if cls[k] == hd.GOOD)
poor_s = sorted(ctl_ca_outlier[k] for k in cls if cls[k] == hd.POOR)
w = 0.10
cut_cur = (good_s[-1], poor_s[1])
cut_sym = (good_s[-2], poor_s[1])
print('Current cuts (max(good), poor[1]):', cut_cur, '-> sol <=', min(cut_cur[0], cut_cur[1]-w), ', insol >=', max(cut_cur[1], cut_cur[0]+w))
print('  wrong controls (current):', [k for k in cls if hd.grade(ctl_ca_outlier[k], True, cut_cur, w) == {hd.GOOD:'안 녹는 쪽', hd.POOR:'녹는 쪽'}[cls[k]]])
print('Symmetric cuts (good[-2], poor[1]):', cut_sym, '-> sol <=', min(cut_sym[0], cut_sym[1]-w), ', insol >=', max(cut_sym[1], cut_sym[0]+w))
print('  wrong controls (symmetric):', [k for k in cls if hd.grade(ctl_ca_outlier[k], True, cut_sym, w) == {hd.GOOD:'안 녹는 쪽', hd.POOR:'녹는 쪽'}[cls[k]]])
