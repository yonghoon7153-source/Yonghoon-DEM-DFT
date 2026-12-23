# 개발 중 확인에 쓴 그대로 (구 200 · 365 개 · 등록하지 않은 숫자) — 다시 돌리려면 리포 맨 위에서, "작업폴더" 를 자기 폴더로 바꾸고, 가압 끝을 결합하는 스위치가 필요한 것은 s1end_runner.patch 를 먼저 댄다
import sys, shutil, math
sys.path.insert(0,'scripts')
import req04_f0_runner as R
from pathlib import Path
LMP='작업폴더/bin/lmp_serial'
bedsrc,P,N,H=Path(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4])
base=Path('작업폴더/exp/s4soft'); shutil.rmtree(base,ignore_errors=True)
for W in (0.11,0.28,0.56):
    num=R.registered_numbers(); num.update(N=N,L_um=5.0,v_S1={P:2.0},phi_window={P:(0.0,1.0)},eta_factor=2.5e3,W_F07=W)
    ctx=R.Context('f05','demo',R.check_numbers(num),R.check_choices(dict(R.load_choices(R.ROOT/R.CHOICES_FILE),s4_Z_over_solid='network')),LMP,R.new_folder(base/('W%g'%W)),0.5,4.0)
    atoms,b=R.prepare(ctx,P,bedsrc,{'H_hold_um':H,'H_S2_um':H},ctx.folder/'net'); dt=b['T_b_min_us']/200
    run=R.BondedBed(ctx,ctx.folder/'net',atoms,b,H,dt,True); n0=run.s.read(['bonds'])[0]; peak=[0,0,0]; last=[None]
    def look(st,row):
        if st.P_top_MPa>peak[0]: peak[:]=[st.P_top_MPa,st.step,1-st.H_um/H]
    try:
        got=R.drive_s4(run,(2.5,3.0),0.1,10000,0.01,100,20,R.s4_coefficient(num,ctx.choices,R.derive(num,P),run),0.001,'from_start',9.0e4,None,look)
        word=' | '.join('%.1f %s'%(h['P_op_MPa'],'settled' if not h['missed'] else 'N/A '+' '.join(h['missed'])) for h in got['holds'])
    except R.TechnicalStop as e: word='stop: '+str(e)
    n1=run.s.read(['bonds'])[0]
    print('P %d MPa, %d spheres, H %.2f um, W %.2f J/m2: %s; highest plate pressure %.3f MPa at squeeze %.3f %%; bonds %d -> %d'%(P,N,H,W,word,peak[0],100*peak[2],n0,n1),flush=True); run.s.close()
