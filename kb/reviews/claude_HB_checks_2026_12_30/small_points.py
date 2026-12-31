"""HB 의 작은 지적 가운데 둘을 올라온 눈금 기록에서 센다 (계산은 새로 하지 않는다 · 값은 찍지 않는다).
① 옮겨 찾기가 남긴 구조에서 가장 가까운 두 원자  ② pw.x 의 이완 출력이 셀을 건너간 좌표를 접나 — 이어진 두 장면 사이의 가장 큰 옮김
쓰는 법 (저장소 맨 위에서): python3 -B kb/reviews/claude_HB_checks_2026_12_30/small_points.py"""
import glob, gzip, os, re, sys, tempfile

import numpy as np

sys.path.insert(0, 'tools/doping')
import metal_site as M  # noqa: E402

RAW, INP = 'db/raw/cascade_metal_site_2026_12_29/gabia_1230_085901', 'db/inputs/cascade_metal_site_2026_12_29'
with tempfile.TemporaryDirectory() as t:
    M.unpack(RAW, INP, os.path.join(t, 'run'))
    run, inp = M.load_run(os.path.join(t, 'run'))
    near = [(M.closest(M.atoms(r['sym'], q['pos'], M.uma_job(run, inp, k)['cell'])), k) for k, r in run.uma.items() for q in r.get('q', [])]
    print(f'① 옮겨 찾기가 남긴 구조 {len(near)} 개 · 가장 가까운 두 원자 {min(near)[0]:.3f} Å ({min(near)[1]}) · 버리는 선 {M.TOUCH} Å')
    print('② 이완 출력마다: 장면 수 · 셀 밖에 원자가 있는 장면 수 · 이어진 두 장면 사이의 가장 큰 옮김 (Å)')
    for f in sorted(glob.glob(RAW + '/dft/*/x.out.gz')):
        s = gzip.open(f, 'rt', errors='replace').read()
        x = [np.array([[float(v) for v in ln.split()[1:4]] for ln in b.strip().split('\n')]) for b in re.findall(r'ATOMIC_POSITIONS \(angstrom\)\n((?:\s*[A-Z][a-z]?\s+\S+\s+\S+\s+\S+.*\n)+)', s)]
        if len(x) > 1:
            inv = np.linalg.inv(np.array(inp['cells']['beta']['cell'] if 'beta' in f else inp['cells']['cell'], float))
            out = sum(bool(((g := y @ inv) < -1e-6).any() or (g > 1 + 1e-6).any()) for y in x)
            print(f"   {os.path.basename(os.path.dirname(f)):10s} {len(x):3d} {out:3d} {max(np.linalg.norm(b - a, axis=1).max() for a, b in zip(x, x[1:])):.3f}")
