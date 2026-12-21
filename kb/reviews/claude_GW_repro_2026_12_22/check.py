"""우리 check 가 무엇을 못 잡나 — 카드 · 목록 사본을 우리가 직접 깨서 본다 + 경쟁상 고르기 · 산물 읽기 · 수렴 표시."""
import json, subprocess, sys, tempfile
from pathlib import Path
R = Path(__file__).resolve().parents[3]; T = R/'tools/space/htcs_designs.py'; sys.path.insert(0, str(R/'tools/space')); import htcs_designs as h
C, D = json.loads((R/h.CARD).read_text()), json.loads((R/h.OUT).read_text())
def run(name, f):
    c, d = json.loads(json.dumps(C)), json.loads(json.dumps(D)); f(c, d, c[h.MACHINE])
    with tempfile.TemporaryDirectory() as t:
        a, b = Path(t)/'c.json', Path(t)/'d.json'; a.write_text(json.dumps(c, ensure_ascii=False)); b.write_text(json.dumps(d, ensure_ascii=False))
        x = subprocess.run([sys.executable, str(T), 'check', '--card', str(a), '--designs', str(b)], capture_output=True, text=True)
    print('기준    ' if name.startswith('그대로') else '⛔ 못 잡음' if x.returncode == 0 else '잡음    ', name, '·', (x.stdout + x.stderr).strip().splitlines()[-1][:90])
run('그대로 (기준)', lambda c, d, m: None)
run('확률을 1/2 로', lambda c, d, m: m['G4'].update(p_joint=[1, 2]))
run('Ag 셀의 Li 수 999', lambda c, d, m: next(x for x in d['designs'] if x['id'] == 'Ag1')['cells'][0]['counts'].update(Li=999))
run('Ag 자격 뒤집기', lambda c, d, m: next(x for x in d['designs'] if x['id'] == 'Ag1').update(shortlist_ok=False))
run('Ag 에 Zn 의 논문 · 인용문', lambda c, d, m: next(x for x in m['controls'] if x['id'] == 'Ag1').update({k: next(x for x in m['controls'] if x['id'] == 'Zn2')[k] for k in ('digest', 'quote')}))
run('섞임 온도 1 K', lambda c, d, m: m['thresholds'].update(T_mix_K=1))
run('문턱 · 상한 칸 삭제', lambda c, d, m: (m.pop('thresholds'), m.pop('caps_gpu_h')))
run('기하 · 엔트로피 칸 삭제', lambda c, d, m: (m.pop('geometry'), m.pop('TS_eV_per_M')))
print('machine 칸 이름:', list(C[h.MACHINE]))
sys.path.insert(0, str(R/'tools/cascade')); sys.path.insert(0, str(R/'tools/oxidation')); sys.path.insert(0, str(R/'tools/doping'))
import dissolution_energy as de, sei_product_gaps as sp
docs = [dict(material_id='in', formula_pretty='AB', energy_above_hull=.02, theoretical=True, nsites=2), dict(material_id='out', formula_pretty='AB', energy_above_hull=.15, theoretical=False, nsites=2), dict(material_id='none', formula_pretty='A2B', energy_above_hull=None, theoretical=False, nsites=3)]
print('\n창 0.10 인데 뽑힌 것:', [(d['material_id'], d['energy_above_hull'], d['reason']) for d in de.select_shell(docs, .10)])
print('금속 0.5 % 와 2 % 의 산물 목록:', sp.products_of('M2SO -> 0.01 M + 0.01 S + 0.99 MS + MO'), sp.products_of('M2SO -> 0.04 M + 0.04 S + 0.96 MS + MO'))
