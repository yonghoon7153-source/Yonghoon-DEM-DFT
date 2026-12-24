#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v8 의 판정기 · 시작 프로그램 · 표를 사본에서 한 곳씩 망가뜨려 시험이 알아채는지 본다.    python3 mutants_run.py <새 폴더> [이름 …]   (약 14 분)"""
import shutil, subprocess, sys, time
from pathlib import Path
WT=Path(__file__).resolve().parents[4]; M=Path(sys.argv.pop(1))          # 사본을 만들 새 폴더 (있으면 지우고 다시 만든다)
J,T,V,P='req04_v8_judge.py','req04_v8_table.py','req04_v8_run.py','req04_v8_press.py'
A,B,C='JudgeSet RequesterTable'.split(),'Pool'.split(),'Plan Text'.split()
MUT=[(J,'if rec.get("seed") != seed:','if False:','seed in the receipt not checked',A),
(J,'if (folder / "S0/start.data").read_text(encoding="utf-8") != ','if "x" == ','start positions not checked against the seed',A),
(J,'if lammps.get("version") != R.PIN_VERSION or','if','LAMMPS version not checked',A),
(J,'if rec.get("tools") != tools:','if False:','tools not checked',A),
(J,'if rec.get("numbers") != num:','if False:','numbers not checked',A),
(J,'if rec.get("case") != case.name:','if False:','practice bed accepted as registered',A),
(P,'target * (1.0 - num["band"]), target * (1.0 + num["band"])','target * (1.0 - 5 * num["band"]), target * (1.0 + 5 * num["band"])','hold band five times wider',A),
(P,'whole = len(records) == want and all(b[0] - a[0] == every for a, b in zip(records, records[1:]))','whole = bool(records)','missing hold records accepted',A),
(P,'quiet = KE_last <= num["ke_ratio"] * work','quiet = True','motion at the end of the hold ignored',A),
(J,'for P in case.stops if holds[P]]','for P in case.all_stops() if holds[P]]','extra stops made into a rule',A),
(J,'for P in case.stops if holds[P]]','for P in () if holds[P]]','unsettled holds accepted',A),
(J,'if got["check"]["failed"]:','if False:','open geometry accepted',A),
(J,'if len(atoms) != case.N or st["P_MPa"]','if st["P_MPa"]','number of spheres not checked',A),
(J,'if len(binaries - {None}) > 1:','if False:','two LAMMPS files in one set accepted',A),
(J,'"incomplete" if missing else "complete"','"complete"','missing beds called complete',A),
(J,'''return ["파일이 끝날 때 남긴 지문과 다르다"], [], {}''','''pass''','changed files accepted',A),
(J,'if v["ending"] == "complete":','if True:','table written for an incomplete set',B),
(J,'> table_mod.A95 * min(Ri, Rj)','> table_mod.A95 * max(Ri, Rj)','wide pairs counted against the larger sphere',A),
(T,'n_a95 > REFERENCE_ONLY * n_pairs','n_a95 > 0','one pair makes a row reference only',A),
(T,'n_a95 > REFERENCE_ONLY * n_pairs','False','wide rows never marked',A),
(T,'(x[0], x[(len(x) - 1) // 2], x[-1])','(x[0], x[0], x[-1])','middle value is the smallest',A),
(V,'left = [b for b, _ in case.beds if states[b] in ("waiting", "cut")]','left = [b for b, _ in case.beds]','finished beds pressed again',B),
(V,'left = [b for b, _ in case.beds if states[b] in ("waiting", "cut")]','left = [b for b, _ in case.beds if states[b] != "finished"]','a technical stop repeated by itself',B),
(V,'left = [b for b, _ in case.beds if states[b] in ("waiting", "cut")]','left = [b for b, _ in case.beds if states[b] == "waiting"]','a cut bed never resumed',B),
(V,'''        raise R.Refuse("이미 도는 중이다 — status 로 보세요")''','''        pass''','second start accepted',B),
(V,'        need_seal(a.seal)\n','','registered start without a seal',B),
(V,'        R.read_go(a.go)\n        need','        need','registered start without a GO',B),
(V,'if off:\n        raise R.Refuse(f"봉인과','if False:\n        raise R.Refuse(f"봉인과','seal list not compared',B),
(V,'stderr=subprocess.STDOUT, pass_fds=(lock.fd,))','stderr=subprocess.STDOUT)','lock not handed to the beds',B),
(V,'if not f["is_pin_version"] or','if','other LAMMPS accepted by the launcher',B),
(V,'return min(MOST, max(1, cores - SPARE))','return max(1, cores - SPARE)','more than nine side by side',C),
(V,'if f > 0.03 else','if f > 3 else','time left not taken from this machine',C),
(P,'"eta_pg_per_us": (2050.0','"eta_pg_per_us": (820.0','damping number differs from the text',C),
(P,'STOPS, EXTRA = (10, 100, 400), (30, 200, 300)','STOPS, EXTRA = (10, 100, 400), (30, 200, 250)','stop differs from the text',C)]
MUT+=[(V,'min(0.97, inside','min(9.7, inside','a slow stage looks like the end',C),
(V,'int(last["step"]) - (before[-1] if before else 0)','int(last["step"])','steps of earlier stages counted into this one',C),
(V,'        if _ours(pid, out):\n','        if True:\n','stop signals a foreign process',B),
(V,'orphans = run and not _ours(now["pid"], out)','orphans = False','dead launcher not reported',B),
(V,'text[:text.rfind("\\n") + 1]','text','half-written record read',C)]
F='req04_v8_faces.py'; D=['8']                                                          # 8 = scripts/test_req04_v8.py
MUT+=[(F,'or len(poly) < 3 or _beside(poly, r):','or len(poly) < 3:','rounding residue counted as bonded',D),
(F,'< r * r:\n            return False\n        turn','< 0.81 * r * r:\n            return False\n        turn','real overlaps near the rim cut to zero',D),
(F,'return len(sides) == 2','return True','a circle deep inside its face called beside it',D),
(F,'t = min(1.0, max(0.0, -(ax * dx + ay * dy) / q))','t = -(ax * dx + ay * dy) / q','distance to the line instead of the edge',D),
(P,'x if isinstance(x, str) else repr(x)','x if isinstance(x, str) else "%.15g" % x if isinstance(x, float) else repr(x)','records rounded to 15 digits',D),
(P,'if not lo <= p <= hi)','if not lo < p < hi)','ends of the band left out',D),
(P,'h.update(judge_hold(held, out["rows"][-1]["KE_fJ"], W, float(target), num))','h.update(judge_hold(held, out["rows"][-1]["KE_fJ"], out["W_comp_fJ"] * 1.5, float(target), num))','other work in the ratio of the press',D),
(T,'if kind == "contact" and share == 0.0:','if False:','contact beside its face not named',D),
(T,'for r in shut if r["gap_um"] > 0.0) / A','for r in shut) / A','touching pairs counted as apart',A),
(T,'r["share"] == 0.0 and r["gap_um"] > 0.0 and','r["share"] == 0.0 and','gap taken over touching pairs too',A),
(T,'(("energy", share), ("energy_aw", share_aw))','(("energy", share_aw), ("energy_aw", share_aw))','energy by count taken from the area quantiles',A),
(T,'sum(bool(st.get("use_reason")) for st, _ in got)','sum(st["use"] == "reference_only" for st, _ in got)','reasons at extra pressures not counted',A),
(V,'    shutil.rmtree(home, ignore_errors=True)\n    print(','    print(','left-over folder of a cut collection not removed',['Collect']),
(V,'out.parent / ".req04_v8_collecting", out.parent / ".req04_v8_collecting.tar.gz"','out.parent / ".req04_v8_collecting", out.parent / "req04_v8_result_99.tar.gz"','half-made file already has the name to send',['Collect']),
(V,'n = 1 + max([0] + [int(m.group(1)) for m in made if m])','n = 1','an earlier result overwritten',['Collect']),
(V,'made = [re.fullmatch(','made = [re.match(','a copied file counted as a result',['Collect']),
(V,'''        raise R.Refuse("이미 모으는 중이다")''','''        pass''','two collections at once',['Collect'])]
names=sys.argv[1:]; MUT=[m for m in MUT if not names or m[3] in names]
for m in MUT: assert (WT/'scripts'/m[0]).read_text(encoding='utf-8').count(m[1])==1,m[3]
shutil.rmtree(M,ignore_errors=True); M.mkdir(); shutil.copytree(WT/'scripts',M/'scripts',ignore=shutil.ignore_patterns('__pycache__')); (M/'docs').symlink_to(WT/'docs')
alive=[]; t0=time.time()
for f,a,b,name,tests in MUT:
    p=M/'scripts'/f; s=(WT/'scripts'/f).read_text(encoding='utf-8'); assert s.count(a)==1,(s.count(a),f,a[:90]); p.write_text(s.replace(a,b),encoding='utf-8'); t=time.time()
    try: r=subprocess.run([sys.executable,'-B','scripts/test_req04_v8.py' if tests==['8'] else 'scripts/test_req04_v8_run.py','-f']+([] if tests==['8'] else tests),cwd=M,capture_output=True,text=True,timeout=240); rc=r.returncode
    except subprocess.TimeoutExpired: rc='hangs'
    p.write_text(s,encoding='utf-8'); print('caught ' if rc else 'MISSED ',name,'(%s, %.0f s)'%(rc,time.time()-t),flush=True); alive+=[name]*(not rc)
print(len(MUT)-len(alive),'of',len(MUT),'caught; missed:',alive,'(%.0f s)'%(time.time()-t0))
