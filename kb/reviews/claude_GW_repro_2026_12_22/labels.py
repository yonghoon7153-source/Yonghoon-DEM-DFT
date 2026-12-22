"""라벨을 바꾸면 G4 가 어떻게 되나 — 개수 · 우연 확률 · q×Z 자의 뒤집힌 짝 (원자번호 · 산화수만 · 에너지 계산 0).
못 하는 것: 어느 라벨이 맞는지는 안 정한다 (그건 원 논문 PDF 로 한다)."""
import json, sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R/'tools/space')); import htcs_designs as h
mc = json.loads((R/h.CARD).read_text())[h.MACHINE]; ids = {d['id']: d for d in json.loads((R/h.OUT).read_text())['designs']}
cls = {c['id']: c['class'] for c in mc['controls']}; TS = mc['TS_eV_per_M']
M = {k: d['M'] for k, d in ids.items()}; Q = {k: d['q'] for k, d in ids.items()}
qz = lambda k: Q[k]*h.atomic_number(M[k])/20
def show(name, ch, u_max=3):
    c = {**cls, **ch}
    good = [k for k, v in c.items() if v == '녹음']; poor = [k for k, v in c.items() if v == '거의 안 녹음']
    same, heavy = h.must_pairs({k: v for k, v in c.items() if v != '기록만'}, M, Q)
    a = h.exact_p(len(good), len(poor), u_max); p = h.gate_chance(good, poor, same + heavy, u_max); r = []
    for lam in (0, 1):
        z = {k: min(qz(k) - lam*TS[x['site']+str(Q[k])] for x in ids[k]['cells']) for k in c if c[k] != '기록만'}
        r.append(f"{h.inverted_pairs([z[k] for k in good], [z[k] for k in poor]):g}/{len(good)*len(poor)} · 같은 산화수 {sum(z[x] < z[y] for x, y in same)}/{len(same)} · 번호 반대 {sum(z[x] < z[y] for x, y in heavy)}/{len(heavy)}")
    print(f'{name} (U ≤ {u_max})\n   녹음 {" ".join(good)} · 거의 안 녹음 {" ".join(poor)}\n   짝 {len(good)*len(poor)} · 같은 산화수 짝 {len(same)} · 번호 반대 짝 {len(heavy)} {["<".join(x) for x in heavy]}\n   (가) 우연 {a[0]/a[1]:.4f} · 셋 다 {p} = {float(p):.4f}\n   q×Z 자: ⑧₀ {r[0]} | ⑧₈₂₃ {r[1]}')
I, Z, A = {'In3': '기록만'}, {'Zn2': '녹음'}, {'Al3': '녹음'}
show('지금 카드', {}); show('In 미정', I); show('In 미정', I, 2); show('In 미정 + Zn 녹음', I | Z); show('In 미정 + Zn · Al 녹음', I | Z | A)
show('In 미정 + Zn · Al · Ge 녹음 (Ge 는 가정)', I | Z | A | {'Ge4': '녹음'}); show('In 미정 + Zn · Al · Sn 녹음 (Sn 은 가정)', I | Z | A | {'Sn4': '녹음'})
show('지금 근거로 쓸 수 있는 것만 — In · Zn 미정 · Al 녹음 (원문을 읽은 것)', I | {'Zn2': '기록만'} | A); show('〃 에서 약한 라벨 Nd · Sb 도 빼면', I | {'Zn2': '기록만', 'Nd3': '기록만', 'Sb5': '기록만'} | A, 2)
print('q×Z:', {k: Q[k]*h.atomic_number(M[k]) for k in ('Ag1','Mg2','Al3','Ca2','Si4','Zn2','Ga3','Y3','Ge4','In3','La3','Nd3','Sn4','Sb5','Ta5')})
