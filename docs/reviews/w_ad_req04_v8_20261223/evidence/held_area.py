# 놓은 뒤 접촉이 붙들고 있는 넓이 (점착 반지름) 를 눌린 순간과 견준다 — 곁 확인.  다시 돌리려면 리포 맨 위에서:
#   python3 held_area.py <점착의 한 줄을 고친 LAMMPS 사본> <새 폴더> 10:777 10:4242 20:777 20:4242 250:777 250:4242        (압력:등록하지 않은 시드 · 구 200 개)
# 점착 반지름은 LAMMPS 가 화면에 내지 않는 접촉 이력이라 재시작 파일에서 읽는다 (이력의 순서 = 핀 판 fix_granular_mdr.h 의 HistoryIndex).
# reads the contact history out of a LAMMPS restart file (serial run): {(i,j): 27+ history values}
import struct, sys
def records(path):
    b=open(path,'rb').read(); end=len(b)-16                                       # last 16 bytes = magic string
    assert b[:7]==b[end:end+7]==b'LammpS ',(b[:16],b[end:])
    for n in range(8,(end-8)//8):                                                  # [flag int][n int][n doubles][magic]
        at=end-8*n-4
        if at<0: break
        if struct.unpack_from('<i',b,at)[0]==n: 
            d=struct.unpack_from('<%dd'%n,b,at+4); raw=b[at+4:end]
            out=[]; k=0; ok=True
            while k<n:
                m=int(d[k]) if d[k]==d[k] and abs(d[k])<1e7 else 0
                if m<8 or k+m>n: ok=False; break
                out.append((d[k:k+m],raw[8*k:8*(k+m)])); k+=m
            if ok and out: return out
    raise SystemExit('no per-atom section found')
def history(path,natoms):
    rec=records(path); assert len(rec)==natoms,(len(rec),natoms)
    out={}; width=set()
    for d,raw in rec:
        tag=struct.unpack_from('<q',raw,8*4)[0]; m=len(d); found=None
        for s in range(8,m-1):                                                     # the segment whose length and partner count fit each other and that reaches the end or another segment
            L=d[s]; c=d[s+1]
            if L!=int(L) if L==L and abs(L)<1e7 else True: continue
            if not (c==c and abs(c)<200 and c==int(c)): continue
            L,c=int(L),int(c)
            if c>0 and L==2+c*31 and s+L<=m: found=(s,c,31)
            if c>0 and L==2+c*30 and s+L<=m: found=(s,c,30)
            if c>0 and L==2+c*32 and s+L<=m: found=(s,c,32)
            if found: break
        if not found: continue
        s,c,w=found; width.add(w-1)
        for k in range(c):
            p=struct.unpack_from('<q',raw,8*(s+2+k*w))[0]; out[tag,p]=d[s+3+k*w:s+2+(k+1)*w]
    return out,width
# corrected LAMMPS copy, cohesion 8.9 J/m2 between grains: press as v8 would, hold, release; then compare the ADHESIVE radius kept in the contact history (not the radius from the overlap) with the one at the end of the hold.
import sys, shutil, math, time
sys.path.insert(0,'scripts')
import req04_f0_runner as R, req04_v8_press as V
from pathlib import Path
LMP=sys.argv[1]; base=Path(sys.argv[2]); base.mkdir(parents=True,exist_ok=True); G=8.9
def model(num,d,mu):
    return (f"mdr {R.g17(num['E_GPa']*R.GPA)} {R.g17(num['nu'])} {R.g17(num['Y_GPa']*R.GPA)} {R.g17(G*1e3 if mu>0 else 0.0)} {R.g17(num['psi_b'])} {R.g17(d['eta'])} damping mdr 2 tangential linear_history {R.g17(d['k_t'])} {R.g17(num['x_gt'])} {R.g17(mu)}")
R.mdr_model=model
def q(x,p): return x[min(len(x)-1,int(p*len(x)))]
for arg in sys.argv[3:]:
    P,seed=(int(x) for x in arg.split(':')); t=time.time(); num=V.small_numbers(200,5.0); out=base/f'P{P}_s{seed}'; shutil.rmtree(out,ignore_errors=True)
    ctx=R.Context('f03','demo',num,R.demo_choices(),LMP,R.new_folder(out),1.0,4.0); d=R.derive(num,400); start,_=R.s0_pack(ctx,out/'S0',d,seed); bed=V.PressedBed(ctx,out/'b',d,start)
    try:
        h=V.press_through(bed,V.plan((P,)) if P<=10 else V.plan((10,P))[1:],num,V.Z_PLATE,d['cap_S1'],lambda *a:None); H=bed.H; one={(i,j):(F,A) for i,j,_,F,A in bed.still_contacts() if F>0 and A>0}; bed.save('hold')
        u=R.drive_unload(bed,num['v_S2'],num['sig_S2_MPa'],num['ke_ratio'],h['W_comp_fJ'],num['settle_S2_steps'],100,max_records=12000); bed.save('free'); end={(i,j):(F,A) for i,j,_,F,A in bed.freeze()}
    except R.TechnicalStop as e: print(arg,'stop:',e,flush=True); bed.close(); continue
    bed.close(); (h0,_),(h1,_)=history(out/'b'/'hold.restart',200),history(out/'b'/'free.restart',200)
    held_area=lambda h:h[16]**2+h[17]**2
    r=sorted((held_area(h1[k])/held_area(h0[k]) if k in h1 else 0.0) for k in one if held_area(h0[k])>0); w0=sum(held_area(h0[k]) for k in one); w1=sum(held_area(h1[k]) for k in one if k in h1)
    over=sorted((end[k][1] if k in end else 0.0)/one[k][1] for k in one); peak=sorted(math.pi*held_area(h0[k])/2/one[k][1] for k in one)
    gone=[k for k in one if k not in h1 or held_area(h1[k])==0]; lost=sum(held_area(h0[k]) for k in gone)/w0
    print('%3d MPa seed %d: rebound %.2f %% | %d pairs pushed at the end of the hold | ADHESIVE area kept: %.1f %% of the pairs keep all of it (>0.999), %.1f %% lost it completely; median %.3f, p5 %.3f, p25 %.3f; summed over all pairs %.3f | the lost pairs carried %.2f %% of the bonded area | for comparison the area computed from the overlap: median %.3f, summed %.3f | adhesive area at the peak / contact area p13 at the peak: median %.3f | %d s'%(
        P,seed,100*(bed.H/H-1),len(one),100*sum(x>0.999 for x in r)/len(r),100*sum(x==0 for x in r)/len(r),q(r,.5),q(r,.05),q(r,.25),w1/w0,100*lost,q(over,.5),sum((end[k][1] if k in end else 0) for k in one)/sum(v[1] for v in one.values()),q(peak,.5),time.time()-t),flush=True)
