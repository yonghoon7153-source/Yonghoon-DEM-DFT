"""물을 사이에 둔 쌍 (w6x) 의 시작 구조에서 첫 껍질 물의 H 와 음이온 O 사이 — 가장 가까운 것 셋의 거리와 각도 (에너지 없음)."""
import glob, math, os, sys
import sys
R=(sys.argv[1] if len(sys.argv)>1 else '.')+'/db/inputs/zn_step3a_2026_12_28/starts/'
def rd(f):
    L=open(f).read().split('\n'); n=int(L[0]); return [(l.split()[0], tuple(map(float,l.split()[1:4]))) for l in L[2:2+n]]
d=lambda a,b: math.dist(a,b)
def bonds(at):
    O=[i for i,(e,_) in enumerate(at) if e=='O']; H=[i for i,(e,_) in enumerate(at) if e=='H']; zn=next(i for i,(e,_) in enumerate(at) if e=='Zn')
    own={h:min(O,key=lambda o:d(at[h][1],at[o][1])) for h in H}
    water=[o for o in O if sum(own[h]==o and d(at[h][1],at[o][1])<1.25 for h in H)==2 and not any(e in 'CS' and d(p,at[o][1])<1.8 for e,p in at)]
    first=[o for o in water if d(at[o][1],at[zn][1])<2.6]
    an=[o for o in O if o not in water]
    out=[]
    for h in H:
        if own[h] in first:
            for a in an:
                r=d(at[h][1],at[a][1]); u=[at[own[h]][1][k]-at[h][1][k] for k in range(3)]; v=[at[a][1][k]-at[h][1][k] for k in range(3)]
                c=sum(x*y for x,y in zip(u,v))/(math.hypot(*u)*math.hypot(*v)); out.append((r,math.degrees(math.acos(max(-1,min(1,c))))))
    return sorted(out), len(first), len(water)
for sp in ('so4_w6x','coo_w6x','so4_w5_out1','coo_w5_out1'):
    fs=sorted(glob.glob(R+sp+'__*.xyz')); n=0; lo=[]; cnt={(r,a):0 for r in (2.0,2.2,2.5) for a in (120,130,140,150)}
    for f in fs:
        b,k,w=bonds(rd(f)); lo.append(b[0]); 
        for r,a in cnt: cnt[r,a]+=any(x<=r and y>=a for x,y in b)
    print(sp,len(fs),'가장 짧은 H···O',round(min(x[0] for x in lo),2),'–',round(max(x[0] for x in lo),2),'· 그 각도',round(min(x[1] for x in lo)),'–',round(max(x[1] for x in lo)),'· 문턱마다 지난 수',{f'{r}/{a}':v for (r,a),v in cnt.items()})
