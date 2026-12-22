import json
from pathlib import Path
from collections import Counter

ms = json.loads(Path('/tmp/gx_review_3b889b39f/db/raw/li2s_cathode_doping_stage0_2026_12_15/gabia/mp/manifest_shell.json').read_text(encoding='utf-8'))
uniq = {}
for cs, info in ms['chemsys'].items():
    for d in info.get('docs', []) + info.get('picked', []):
        if isinstance(d, dict) and 'material_id' in d:
            uniq[d['material_id']] = d
w10 = [d for d in uniq.values() if not d.get('deprecated') and d.get('energy_above_hull') is not None and d['energy_above_hull'] <= 0.10]
fc = Counter(d.get('formula_pretty') for d in w10)
big = sorted([(d.get('nsites') or 0, d.get('formula_pretty'), d.get('material_id'), round(d.get('energy_above_hull'), 4)) for d in w10 if (d.get('nsites') or 0) >= 100], reverse=True)
print(f'3-el 27-M li2s_stage0 unique: total={len(uniq)}, E_hull<=0.10={len(w10)}, nsites>=100={len(big)}')
print('top formulas E_hull<=0.10:', fc.most_common(10))
print('largest nsites E_hull<=0.10:', big[:10])
