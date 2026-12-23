# 개발 중 확인에 쓴 그대로 (구 200 · 365 개 · 등록하지 않은 숫자) — 다시 돌리려면 리포 맨 위에서, "작업폴더" 를 자기 폴더로 바꾸고, 가압 끝을 결합하는 스위치가 필요한 것은 s1end_runner.patch 를 먼저 댄다
import sys, shutil, json, time, math
sys.path.insert(0,'scripts')
import req04_f0_runner as R
from pathlib import Path
LMP='작업폴더/bin/lmp_serial'; src=Path(sys.argv[1]); beds=sys.argv[2].split(','); Zs=[float(x) for x in sys.argv[3].split(',')]; states=sys.argv[4].split(',')
base=Path('작업폴더/exp/s4scan'); shutil.rmtree(base,ignore_errors=True)
for name in beds:
    P=int(name[1:].split('_')[0]); num=R.registered_numbers(); N=len((src/name/'bed/S1_end_atoms.tsv').read_text().splitlines())-1
    num.update(N=N,L_um=5.0,v_S1={P:2.0},phi_window={P:(0.0,1.0)},eta_factor=2.5e3,hold_S1_steps=8000)
    r=json.load(open(src/name/'bed/readings.json')) if (src/name/'bed/readings.json').exists() else {}
    rows=[l.split('\t') for l in (src/name/'bed/records.tsv').read_text().splitlines()[1:]]
    r['H_hold_um']=float([x for x in rows if x[1]=='hold'][-1][2]); r['H_S2_um']=float(rows[-1][2])
    for state in states:
        ch=R.check_choices(dict(R.load_choices(R.ROOT/R.CHOICES_FILE),zero_area_contact='leave_unbonded',bond_state=state))
        ctx=R.Context('f05','demo',R.check_numbers(num),ch,LMP,R.new_folder(base/f'{name}_{state}'),1.0,4.0)
        atoms,b=R.prepare(ctx,P,src/name/'bed',r,ctx.folder/'net'); dt=b['T_b_min_us']/200; H=r[R.STATE_HEIGHT[state]]
        a=[float(x['a_req_um']) for x in b['bonds']]; print('%s %s: bonds %d, left out for zero area %d (force share %.2e), smallest requested radius %.2e um, radius types %d'%(name,state,len(b['bonds']),b['n_force_without_area'],b['force_share_without_area'],min(a),len(b['types'])),flush=True)
        for f in Zs+['net']:
            sub=ctx.folder/f'z{f}'; sub.mkdir(); shutil.copy(ctx.folder/'net/bonded.data',sub/'bonded.data'); bed=R.BondedBed(ctx,sub,atoms,b,H,dt,True); n0=bed.s.read(['bonds'])[0]; left={}; ZZ=R.NetworkImpedance(H,N*R.derive(num,P)['m_pg']/25.0,num['v_S4'],R.derive(num,P)['Z_solid'])
            try:
                got=R.drive_s4(bed,num['P_op_MPa'],num['v_S4'],10000,0.01,100,20,(ZZ if f=='net' else f*R.derive(num,P)['Z_solid']),0.001,'from_start',2.0e6,lambda p:left.update({p:(bed.s.read(['bonds'])[0],bed.state)}))
                print('   Z %s x solid: '%('%.2f'%f if f!='net' else 'net %.2f'%(ZZ.z/R.derive(num,P)['Z_solid']))+' | '.join('%.1f MPa %s (to band %d, half drift P %.1e pv %.1e, std %.1e) broken %d, H -%.3f %%'%(h['P_op_MPa'],'settled' if not h['missed'] else 'N/A '+' '.join(h['missed']),h['steps_to_band'],h['window']['P_plate_half_drift_rel'],h['window']['p_vir_half_drift_rel'],h['window']['P_plate_std_MPa'],n0-left[h['P_op_MPa']][0],100*(1-left[h['P_op_MPa']][1].H_um/H)) for h in got['holds']),flush=True)
            except R.TechnicalStop as e: print('   Z %s stop: %s'%(f,e),flush=True)
            bed.s.close()
