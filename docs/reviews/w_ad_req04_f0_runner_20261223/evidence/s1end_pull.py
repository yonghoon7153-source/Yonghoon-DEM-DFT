# 개발 중 확인에 쓴 그대로 (구 200 · 365 개 · 등록하지 않은 숫자) — 다시 돌리려면 리포 맨 위에서, "작업폴더" 를 자기 폴더로 바꾸고, 가압 끝을 결합하는 스위치가 필요한 것은 s1end_runner.patch 를 먼저 댄다
# tension check from the bonded state (yes/no only): grips 1.0 um, side stress held at 0, 10 % in 75,000 steps (the earlier runner's recipe)
import sys, shutil, math
sys.path.insert(0,'scripts')
import req04_f0_runner as R
from pathlib import Path
LMP='작업폴더/bin/lmp_serial'; base=Path('작업폴더/exp/pull'); shutil.rmtree(base,ignore_errors=True)
def spans(alive,bot,top):
    nb={}
    for i,j in alive: nb.setdefault(i,[]).append(j); nb.setdefault(j,[]).append(i)
    seen=set(bot); todo=list(bot)
    while todo:
        for k in nb.get(todo.pop(),()):
            if k not in seen: seen.add(k); todo.append(k)
    return bool(seen&set(top))
for arg in sys.argv[1:]:
    where,P=arg.split(':'); P=int(P); f=Path(where); N=len((f/'S1_end_atoms.tsv').read_text().splitlines())-1
    num=R.registered_numbers(); num.update(N=N,L_um=5.0,v_S1={P:2.0},phi_window={P:(0.0,1.0)},eta_factor=2.5e3)
    ctx=R.Context('f05','demo',R.check_numbers(num),R.load_choices(R.ROOT/R.CHOICES_FILE),LMP,R.new_folder(base/f.parts[-2]),0.5,4.0)
    H=float([l.split('\t') for l in (f/'records.tsv').read_text().splitlines() if '\thold\t' in l][-1][2]) if (f/'records.tsv').exists() else None
    atoms,b=R.prepare(ctx,P,f,{'H_hold_um':H,'H_S2_um':H},ctx.folder/'net'); dt=b['T_b_min_us']/200
    bot=[i for i,a in atoms.items() if a[2]<=1.0]; top=[i for i,a in atoms.items() if a[2]>=H-1.0]; n=75000; v=0.10*(H-1.0)/(n*dt); g=R.g17
    s=R.Session(ctx.cmd,ctx.folder/'net',ctx.deadline,4.0)
    s.do(R.bonded_head(num,atoms,b)+f"group top id {' '.join(map(str,sorted(top)))}\ngroup bot id {' '.join(map(str,sorted(bot)))}\nfix in all nve/bpm/sphere\ntimestep {g(dt)}\nvariable vz atom {g(v)}*(z-1.0)/{g(H-2.0)}\nvelocity all set 0.0 0.0 v_vz\nvelocity bot set NULL NULL 0.0\nvelocity top set NULL NULL {g(v)}\nfix ft top setforce NULL NULL 0.0\nfix fb bot setforce NULL NULL 0.0\nthermo_modify norm no lost error\nthermo 0\nrun 0 post no\n"
         f"compute pv all pressure NULL virial\nthermo_style custom step f_ft[3] f_fb[3] c_pv[1] c_pv[2] vol lx ly bonds\nrun 0 post no\n"
         +"".join(f"variable s{x} equal 1.0-0.55*c_pv[{k}]*vol/(lx*ly*({g(H)}+{g(v)}*step*dt))/1.2e7\nvariable k{x} equal (v_s{x}<0.999)*0.999+(v_s{x}>1.001)*1.001+(v_s{x}>=0.999)*(v_s{x}<=1.001)*v_s{x}\n" for k,x in ((1,'x'),(2,'y'))))
    n0=int(s.read(['bonds'])[0]); T=[]; word='ran to the end'
    try:
        for k in range(n//100):
            s.do('run 100 post no every 20 "change_box all x scale ${kx} y scale ${ky} remap"')
            st,ft,fb,sx,sy,vol,lx,ly,nb=s.read(['step','f_ft[3]','f_fb[3]','c_pv[1]','c_pv[2]','vol','lx','ly','bonds']); A=lx*ly
            T.append((st,-ft/A/1e3,fb/A/1e3,sx*vol/(A*(H+v*st*dt))/1e3,sy*vol/(A*(H+v*st*dt))/1e3,nb))
        s.do('write_dump all local left.dump c_bp[1] c_bp[2] modify format float %.17g'); fr,=R.read_dump(ctx.folder/'net'/'left.dump'); alive=[(int(r[0]),int(r[1])) for r in fr.rows]
    except R.TechnicalStop as e: word='stopped: '+str(e); alive=None
    s.close(); S=[0.5*(t[1]+t[2]) for t in T]; pk=max(range(len(S)),key=lambda q:S[q]); first=next((t[0] for t in T if t[5]<n0),None)
    print('%s (%d MPa, %d spheres, %d bonds): %s | grips %d top %d bottom | peak: %s, at strain %.2f %% | stress at the end / peak %.3f | separated at the end: %s | first bond lost at strain %.3f %%, bonds lost before the peak %d, in all %d | side stress / peak, worst before the peak %.3f | top and bottom grip differ before the peak by at most %.2f of the peak'%(
        f.parts[-2],P,N,n0,word,len(top),len(bot),'yes' if 0<pk<len(S)-5 and S[-1]<0.5*S[pk] else 'no',100*0.10*T[pk][0]/n,S[-1]/S[pk],None if alive is None else not spans(alive,bot,top),100*0.10*(first or 0)/n,n0-T[pk][5],n0-T[-1][5],max(max(abs(t[3]),abs(t[4])) for t in T[:pk+1])/S[pk],max(abs(t[1]-t[2]) for t in T[5:pk+1])/S[pk] if pk>5 else -1),flush=True)
