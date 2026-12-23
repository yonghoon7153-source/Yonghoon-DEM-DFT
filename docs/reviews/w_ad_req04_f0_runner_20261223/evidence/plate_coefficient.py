# 개발 중 확인에 쓴 그대로 (구 200 · 365 개 · 등록하지 않은 숫자) — 다시 돌리려면 리포 맨 위에서, "작업폴더" 를 자기 폴더로 바꾸고, 가압 끝을 결합하는 스위치가 필요한 것은 s1end_runner.patch 를 먼저 댄다
# plate rule on dense beds: resume the saved end of the hold, run 6000 steps with different coefficient / interval / speed clamp, look at every control step
import sys, shutil, json, time
sys.path.insert(0,'scripts')
import req04_f0_runner as R
from pathlib import Path
LMP='작업폴더/bin/lmp_serial'; src=Path('작업폴더/s1end_a')
base=Path('작업폴더/exp/ctl'); shutil.rmtree(base,ignore_errors=True)
for P in (450,250):
    num=R.registered_numbers(); num.update(N=200,L_um=5.0,v_S1={P:2.0},phi_window={P:(0.0,1.0)},eta_factor=2.5e3,hold_S1_steps=8000)
    r=json.load(open(src/f'P{P}_s12345/bed/readings.json')) if (src/f'P{P}_s12345/bed/readings.json').exists() else None
    H=float((src/f'P{P}_s12345/bed/records.tsv').read_text().split('\n')[[i for i,l in enumerate((src/f'P{P}_s12345/bed/records.tsv').read_text().split('\n')) if '\thold\t' in l][-1]].split('\t')[2])
    for f,ctl,vm in ((1.0,20,2.0),(1.0,20,0.5),(1.0,10,0.5),(1.0,5,0.5),(1.5,20,0.5),(2.0,20,0.5),(3.0,20,0.5)):
        ctx=R.Context('f03','demo',R.check_numbers(num),R.demo_choices(),LMP,R.new_folder(base/f'{P}_{f}_{ctl}_{vm}'),1.0,4.0); d=R.derive(num,P)
        bed=R.resume_bed(ctx,ctx.folder/'b',d,src/f'P{P}_s12345/bed/S1_S2/hold_end',H); Z=f*d['Z_solid']; ps=[]; vs=[]
        # a push first, so that a stable rule has something to damp
        st=bed.advance(-vm,ctl)
        for k in range(6000//ctl):
            v=R.plate_speed(st.P_top_MPa,float(P),st.H_um,Z,vm,bed.dt,ctl,0.001); st=bed.advance(v,ctl); ps.append(st.P_top_MPa/P); vs.append(v)
        n=len(ps); a,b=ps[:n//6],ps[-n//6:]
        print('%d MPa Z %.1f x solid, every %2d steps, speed limit %.1f: first 1000 steps %.4f-%.4f | last 1000 steps %.4f-%.4f | last speeds %.3f..%.3f | KE %.2g'%(P,f,ctl,vm,min(a),max(a),min(b),max(b),min(vs[-n//6:]),max(vs[-n//6:]),st.KE_fJ),flush=True); bed.close()
