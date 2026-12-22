import json, subprocess
from pathlib import Path
from collections import Counter

ROOT = Path('/tmp/gx_review_3b889b39f')
ms = json.loads((ROOT / 'db/raw/li2s_cathode_doping_stage0_2026_12_15/gabia/mp/manifest_shell.json').read_text(encoding='utf-8'))
uniq = {}
for cs, info in ms['chemsys'].items():
    for d in info.get('docs', []):
        uniq[d['material_id']] = d
within = [d for d in uniq.values() if d.get('reason') == 'within_window']
obs_only = [d for d in uniq.values() if d.get('reason') == 'lowest_observed']
print(f'3-element 27-M li2s_stage0 unique phases: total={len(uniq)}, within_window={len(within)}, lowest_observed_out={len(obs_only)}')
fc = Counter(d.get('formula_pretty') for d in within)
print('top formulas within_window:', fc.most_common(10))
big = sorted([(d.get('nsites') or 0, d.get('formula_pretty'), d.get('material_id'), round(d.get('energy_above_hull') or 0, 4)) for d in within if (d.get('nsites') or 0) >= 100], reverse=True)
print(f'within_window nsites >= 100 ({len(big)}): {big[:10]}')

st = subprocess.check_output(['git', '-C', str(ROOT), 'status', '--porcelain']).decode()
print('git status --porcelain:', repr(st))
