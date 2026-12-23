#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v8 도구를 일부러 한 곳씩 망가뜨려 시험이 알아채는지 본다 (사본에서만).    python3 mutants.py <새 폴더> [이름 …]"""
import shutil, subprocess, sys, time
from pathlib import Path
WT=Path(__file__).resolve().parents[4]; M=Path(sys.argv.pop(1))          # 사본을 만들 새 폴더 (있으면 지우고 다시 만든다)
shutil.rmtree(M,ignore_errors=True); M.mkdir(); shutil.copytree(WT/'scripts',M/'scripts',ignore=shutil.ignore_patterns('__pycache__')); (M/'docs').symlink_to(WT/'docs')
F,T,P,Q='req04_v8_faces.py','req04_v8_table.py','req04_v8_press.py','req04_v8_pull.py'
MUT=[(F,'found.append(((d2 + R * R - S * S) / (2.0 * d), d, j, v, S))','found.append((0.5 * d, d, j, v, S))','face in the middle instead of the radical plane'),
(F,'c = r[0] * r[0] + r[1] * r[1] + r[2] * r[2] - S * S + Ri * Ri','c = r[0] * r[0] + r[1] * r[1] + r[2] * r[2]','neighbours cut without their radii'),
(F,'first = ((-u[2], -v[2], z + base[2]), (u[2], v[2], H - z - base[2]))','first = ()','plates do not cut the faces'),
(F,'if math.sqrt(radius[i]) > (reach * reach','if False and math.sqrt(radius[i]) > (reach * reach','search distance never enlarged'),
(F,'volume[j] += A * (d - h) / 3.0','volume[j] += A * h / 3.0','volume of the other side'),
(F,'if h > 0.0 and h * h >= off + far:','if h > 0.0 and h * h >= off + 0.5 * far:','stops looking too early'),
(F,'total[j][k] -= A * n[k]','total[j][k] += A * n[k]','sign of the closing sum'),
(F,'return pie(ax, ay, p1[0], p1[1]) + 0.5 * (p1[0] * p2[1] - p1[1] * p2[0]) + pie(p2[0], p2[1], bx, by)','return pie(ax, ay, bx, by)','circle cut by one edge ignored'),
(T,'share = faces_mod.circle_inside(f.poly, a) / f.area','share = math.pi * a * a / f.area','raw circle over face'),
(T,'share = faces_mod.circle_inside(f.poly, a) / f.area','share = min(1.0, math.pi * a * a / f.area)','raw circle, capped at 1'),
(T,'"touch_without_force" if F <= 0.0','"touch_without_force" if F < 0.0','zero force counted as contact'),
(T,'any(cells.plate[f.i]) or any(cells.plate[f.j])','any(cells.plate[f.i])','plate cells recognised on one side only'),
(T,'ratio = a / min(spheres[f.i][3], spheres[f.j][3])','ratio = a / max(spheres[f.i][3], spheres[f.j][3])','larger instead of smaller sphere'),
(T,'disc_strength_MPa(row["a_um"], W) * row["share"]','disc_strength_MPa(row["a_um"], W)','strength without the share'),
(T,'math.fsum(r["area"] for r in shut) / A','len(shut) / len(use)','open area counted by number'),
(T,'s, s_aw = wb.count_quantiles(S), wb.area_quantiles(S, areas)','s, s_aw = wb.count_quantiles(S), wb.count_quantiles(S)','area weighting lost'),
(P,'SPEED[0] if p <= SLOW_UP_TO else SPEED[1]','SPEED[1]','one speed for all'),
(P,'at_hold_end(target, h)\n','at_hold_end(target, h) if target != stages[0][0] else None\n','first stop not written'),
(P,'any(b <= a for a, b in zip(stops, stops[1:]))','False','stops out of order accepted'),
(P,'if a.seed in sealed_seeds():','if False:','sealed seeds accepted'),
(P,"if set(stops) & set(STOPS) and a.n > 1000:",'if False:','registered size and pressure accepted'),
(Q,'"separated" if peak and abs(rest) < RESIDUAL else','"separated" if peak else','residual force ignored'),
(Q,'next((s for k, s, _ in reversed(curve) if k < step), None)','next((s for k, s, _ in reversed(curve) if k <= step + 100), None)','stress read after the event'),
(Q,'STRAIN * (H_um - GRIP_UM)','STRAIN * H_um','gauge length')]
MUT=[m for m in MUT if len(sys.argv)<2 or m[3] in sys.argv[1:]]; alive=[]
for f,a,b,name in MUT:
    p=M/'scripts'/f; s=(WT/'scripts'/f).read_text(encoding='utf-8'); assert s.count(a)==1,(s.count(a),f,a[:80]); p.write_text(s.replace(a,b),encoding='utf-8')
    t=time.time()
    try: rc=subprocess.run([sys.executable,'-B','scripts/test_req04_v8.py','-f'],cwd=M,capture_output=True,text=True,timeout=90).returncode
    except subprocess.TimeoutExpired: rc='hangs'
    p.write_text(s,encoding='utf-8')
    print('caught ' if rc else 'MISSED ',name,'(%s, %.0f s)'%(rc,time.time()-t),flush=True); alive+=[name]*(not rc)
r=subprocess.run([sys.executable,'-B','scripts/test_req04_v8.py'],cwd=M,capture_output=True,text=True); print('unchanged copy:', r.stderr.strip().splitlines()[-1]); print(len(MUT)-len(alive),'of',len(MUT),'caught; missed:',alive)
