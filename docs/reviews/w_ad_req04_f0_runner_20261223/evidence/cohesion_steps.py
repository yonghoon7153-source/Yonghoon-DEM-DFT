# 개발 중 확인에 쓴 그대로 (구 200 · 365 개 · 등록하지 않은 숫자) — 다시 돌리려면 리포 맨 위에서, "작업폴더" 를 자기 폴더로 바꾸고, 가압 끝을 결합하는 스위치가 필요한 것은 s1end_runner.patch 를 먼저 댄다
# one contact: same path, different number of time steps (= different unloading speed). gamma fixed. elastic and plastic peak.
# "source rule" = the update rule read in the source, replayed step by step in python;  "held" = adhesive radius kept at 0.99 of the largest (what the paper describes)
import sys, math, shutil, time
sys.path.insert(0,'scripts')
import req04_f0_runner as R
from pathlib import Path
LMP='작업폴더/bin/lmp_serial'
base=Path('작업폴더/exp/coh2'); shutil.rmtree(base,ignore_errors=True); base.mkdir()
num=R.demo_numbers(); d=R.derive(num,60); R0,E,nu,Y=num['R0_um'],num['E_GPa'],num['nu'],num['Y_GPa']; Es=E*1e6/(1-nu*nu); G=E*1e6/(2*(1+nu))
dy=R.yield_side_um(R0,E,nu,Y,4.4); g=4500.0
def Fna(x,A,B): u=x/A; return 0.25*Es*A*B*(math.acos(1-2*u)-(2-4*u)*math.sqrt(max(0.0,u-u*u))) if x>0 else 0.0
def replay(smax,n,hold):
    """unload in n equal steps from smax to 0 with the source's rule; hold=True keeps the adhesive radius at 0.99 of the largest"""
    if smax<=dy: A,B,amax,x=4*R0,2*R0,math.sqrt(smax*R0),(lambda s:s)
    else:
        pY=Y*1e6*(1.75*math.exp(-4.4*smax/R0)+1); cA=math.pi*(dy*dy-dy*R0); amax=math.sqrt(2*smax*R0-smax*smax+cA/math.pi); A=4*pY/Es*amax; B=2*amax; em=A/2
        Fm=Es*A*B*0.25*math.acos(1-2*em/A)-(2-4*em/A)*math.sqrt(em/A-(em/A)**2); zR=R0-(smax-em); q=math.sqrt(amax**2+zR**2)
        dR=(2*amax**2*(nu-1)-(2*nu-1)*zR*(q-zR))*Fm/(2*math.pi*amax**2*G*q); x=lambda s:(s-smax+em+dR)/(1+dR/em)
    a=lambda e:B*math.sqrt(max(0.0,(A-e)*e))/A if e>0 else 0.0
    gg=lambda a_:A/2-A/B*math.sqrt(B*B/4-a_*a_); l=lambda a_:math.sqrt(2*math.pi*a_*g/Es)
    ad=0.99*a(x(smax)); top=ad; low=0.0; ad_at=ad
    for k in range(1,n):
        e=x(smax*(1-k/n)); na=a(e); ad=min(ad,0.99*amax)
        if na>=ad and not (hold and ad>=0.99*na and na<top/0.99*0.9999999 and False):
            F=Fna(e,A,B) if e>0 else 0.0
            if not hold: ad=0.99*na
        elif ad<=0: F=0.0
        elif e+l(ad)-gg(ad)>=0: F=Fna(gg(ad),A,B)+2*Es*(e-gg(ad))*ad
        else:
            lo,hi=1e-6,ad
            fn=lambda q:gg(q)-l(q)-e
            # largest root below ad
            m=[lo+(hi-lo)*i/4000 for i in range(4001)]; r=None
            for i in range(4000,0,-1):
                if fn(m[i])>=0>fn(m[i-1]): r=(m[i-1],m[i]); break
            if r is None: ad=0.0; F=0.0
            else:
                for _ in range(60):
                    c=sum(r)/2; r=(c,r[1]) if fn(c)<0 else (r[0],c)
                ad=r[0]; F=Fna(gg(ad),A,B)-2*Es*l(ad)*ad
        if F<low: low,ad_at=F,ad
    return -low,ad_at/top
for tag,smax in (('elastic peak 0.8 dY',0.8*dy),('plastic peak 0.05 um',0.05)):
    print(tag,'  held radius would give %.5g nN'%replay(smax,20000,True)[0])
    for n in (250,1000,4000,16000,64000):
        v=2*smax/(n*d['dt_us']); m=2000; vp=2*smax/(m*d['dt_us'])
        line=R.mdr_pair_line(num,dict(d,eta=0.0)).replace(' 0.0 '+R.g17(num['psi_b']),' '+R.g17(g)+' '+R.g17(num['psi_b']))
        deck=(R.HEAD_MDR.format(b='f f f',cut='1.6')+f"region box block -2 2 -2 2 -2 3\ncreate_box 1 box\ncreate_atoms 1 single 0 0 0\ncreate_atoms 1 single 0 0 {2*R0}\nset group all diameter {2*R0} density {num['rho']}\n"+line+
          f"\nneighbor 0.2 bin\ntimestep {R.g17(d['dt_us'])}\ngroup a id 1\ngroup b id 2\nvelocity b set 0 0 {R.g17(-vp)}\nfix ma a move linear 0 0 0\nfix mb b move linear 0 0 {R.g17(-vp)}\nrun 0 post no\n"
          f"compute pl all pair/local force p13 cutoff radius\ncompute F all reduce sum c_pl[1] inputs local\nthermo 0\nrun {m} post no\nunfix mb\nvelocity b set 0 0 {R.g17(v)}\nfix mb b move linear 0 0 {R.g17(v)}\n"
          f"fix o all print 1 \"$(c_F:%.17g)\" file unload.txt screen no\nrun {n} post no\n")
        R.run_deck([LMP],base/f'{smax:.4f}_{n}','in.x',deck,time.time()+120)
        F=[float(x) for x in (base/f'{smax:.4f}_{n}'/'unload.txt').read_text().splitlines()[1:]]
        p,q=replay(smax,n,False); print('  unload in %6d steps (%.3g m/s): largest pull LAMMPS %.5g nN | source rule replayed %.5g nN (adhesive radius %.3f of the largest)'%(n,v,-min(F),p,q))
