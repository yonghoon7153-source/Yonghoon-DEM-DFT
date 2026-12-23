# 다시 돌리려면 리포 맨 위에서: python3 release_patched.py <고친 LAMMPS> <새 폴더> 압력:점착:놓는속도:시드 …
# what survives the release if cohesion works as the paper means it (adhesive radius kept while pressed): evidence with a patched LAMMPS copy. not a tool, not for the runner.
import sys, shutil, math, time
sys.path.insert(0,'scripts')
import req04_f0_runner as R, req04_v8_press as V
from pathlib import Path
LMP=sys.argv[1]; base=Path(sys.argv[2]); base.mkdir(parents=True,exist_ok=True)
def pairs(c): return {(i,j):math.sqrt(A/math.pi) for i,j,_,F,A in c if F>0.0 and A>0.0},{(i,j):math.sqrt(A/math.pi) for i,j,_,F,A in c if F!=0.0 and A>0.0}   # pushing | pushing or pulling
for arg in sys.argv[3:]:
    P,g,vu,seed=arg.split(':'); P=int(P); g=float(g); vu=float(vu); seed=int(seed); t=time.time()
    def model(num,d,mu,g=g):
        return (f"mdr {R.g17(num['E_GPa']*R.GPA)} {R.g17(num['nu'])} {R.g17(num['Y_GPa']*R.GPA)} {R.g17(g*1e3 if mu>0 else 0.0)} {R.g17(num['psi_b'])} {R.g17(d['eta'])} damping mdr 2 tangential linear_history {R.g17(d['k_t'])} {R.g17(num['x_gt'])} {R.g17(mu)}")
    R.mdr_model=model
    num=R.registered_numbers(); num.update(N=200,L_um=5.0,v_S1={P:2.0},phi_window={P:(0.0,1.0)},eta_factor=2.5e3,hold_S1_steps=8000)
    out=base/arg.replace(':','_'); shutil.rmtree(out,ignore_errors=True)
    ctx=R.Context('f03','demo',R.check_numbers(num),R.demo_choices(),LMP,R.new_folder(out),1.0,4.0); d=R.derive(num,P)
    start,_=R.s0_pack(ctx,out/'S0',d,seed); bed=V.PressedBed(ctx,out/'b',d,start)
    try:
        h=R.drive_press_hold(bed,float(P),2.0,8000,0.01,100,20,2.0*d['Z_solid'],0.001,'from_start',d['cap_S1']); H=bed.H; side=bed.state.p_vir_MPa[0]; one,_=pairs(bed.still_contacts())
        u=R.drive_unload(bed,vu,num['sig_S2_MPa'],num['ke_ratio'],h['W_comp_fJ'],num['settle_S2_steps'],100,max_records=12000); end=bed.freeze(); push,both=pairs(end); at=bed.atoms()
        kept=sorted(both[k]/one[k] for k in one if k in both); lo=min(a[2]-a[3] for a in at.values()); hi=max(a[2]+a[3] for a in at.values())
        print('%d MPa, cohesion %.2f J/m2, release %.3f m/s, seed %d: rebound %.2f %% | side pressure %.0f -> %.1f MPa | %d pairs carried force at the end of the hold; %.1f %% still carry force after the release (%.1f %% push), their radius x %.3f (p5 %.3f) | records %d | %d s'%(
            P,g,vu,seed,100*(bed.H/H-1),side,bed.state.p_vir_MPa[0],len(one),100*len(kept)/len(one),100*sum(k in push for k in one)/len(one),kept[len(kept)//2],kept[len(kept)//20],len(u['rows']) if isinstance(u,dict) and 'rows' in u else -1,time.time()-t),flush=True)
    except R.TechnicalStop as e: print(arg,'stop:',e,flush=True)
    bed.close()
