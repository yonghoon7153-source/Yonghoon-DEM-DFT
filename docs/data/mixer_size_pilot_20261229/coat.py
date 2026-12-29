"""코팅에 쓴 SE 를 자유 SE 에서 뺀 조건 (전체 SE 양은 같음).  작은 모델 M83_C 의 덱에서 활물질 반지름 · 밀도 · 붙는 힘 표 · SE 개수만 바꾼다.
껍질 두께는 두 활물질에서 같다고 둔다.
    python3 docs/data/mixer_size_pilot_20261229/coat.py <덱 폴더>"""
import sys,os,re,shutil
W=sys.argv[1]; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import gen      # W = 덱이 있는 폴더 (M83_C 가 먼저 있어야 한다)
m=gen.load('.'); CG=151.4                                                                    # 리포 맨 위에서 부른다
RP,RS,rA,rS=4.5,2.0,4.85,1.64; wP,wS,wE=80*.7/98*100,80*.3/98*100,18/98*100; VP,VS,VE=wP/rA,wS/rA,wE/rS
def shell(x):
    lo,hi=0.,2.
    for _ in range(80):
        d=(lo+hi)/2; v=((1+d/RP)**3-1)*VP+((1+d/RS)**3-1)*VS
        lo,hi=(d,hi) if v<x*VE else (lo,d)
    return d
def block(t,a,b): i=t.index(a); return t[i:t.index(b,i)]
t0=open(W+'/M83_C/in.mixer',encoding='utf-8').read()
nA=int(re.search(r'particles_in_region (\d+) ntry_mc 20000   # AM',t0).group(1)); nE=int(re.search(r'particles_in_region (\d+) ntry_mc 20000   # 층 B',t0).group(1))
p0,_,_=gen.make(m,2.0,'C',bo1=21.244*4,fr=0.0827); n1,n2=p0['n']['AM_P'],p0['n']['AM_S']; print('AM',nA,n1,n2,'SE',nE)
for x in (0.25,0.50):
    d=shell(x); fP,fS=(1+d/RP)**3,(1+d/RS)**3; dP,dS=(rA+(fP-1)*rS)/fP,(rA+(fS-1)*rS)/fS
    base=dict(m.D_REAL_UM); m.D_REAL_UM.update(AM_P=2*(RP+d),AM_S=2*(RS+d))
    try: _,_,t1=gen.make(m,2.0,'C',bo1=21.244*4,fr=0.0827)
    finally: m.D_REAL_UM.update(base)
    t=t0.replace(block(t0,'fix mC all','fix m9 all'),block(t1,'fix mC all','fix m9 all'))
    rP,rSm=(RP+d)*CG*1e-6,(RS+d)*CG*1e-6
    t,k=re.subn(r'(fix pt1 .*density constant )\d+( radius constant )\S+',rf'\g<1>{dP*1000:.1f}\g<2>{rP:.7f}',t); assert k==1
    t,k=re.subn(r'(fix pt2 .*density constant )\d+( radius constant )\S+',rf'\g<1>{dS*1000:.1f}\g<2>{rSm:.7f}',t); assert k==1
    mP,mS=n1*dP*fP*RP**3,n2*dS*fS*RS**3; w1=mP/(mP+mS)
    t,k=re.subn(r'pt1 0\.700000 pt2 0\.300000',f'pt1 {w1:.6f} pt2 {1-w1:.6f}',t); assert k==1
    ne=round(nE*(1-x)); t=t.replace(f'particles_in_region {nE} ntry_mc 20000   # 층 B','particles_in_region ${ntg} ntry_mc 20000   # 층 B')
    # 활물질이 커져 침대가 높아지면 몇 알이 붓는 자리에 든다 → 이미 든 개수를 세어 더한다 (particles_in_region = 영역 안의 총 개수)
    a='fix insB all insert/pack'; assert t.count(a)==1; t=t.replace(a,f'variable nin equal count(all,ins_hi)\nvariable ntg equal ${{nin}}+{ne}\nprint "IN_REGION ${{nin}} TARGET ${{ntg}}"\n'+a)
    D=f'{W}/X{int(100*x)}_C'; os.makedirs(D,exist_ok=True); open(D+'/in.mixer','w',encoding='utf-8').write(t)
    for f in ('Drum.stl','Front.stl','Back.stl'): shutil.copy(f'{W}/M83_C/{f}',D)
    print(f'x={x} 껍질 {d:.4f} µm · 밀도 {dP:.3f} {dS:.3f} · 무게몫 {w1:.4f} · SE {ne}'); print(block(t,'fix mC all','fix m9 all'))
print('원래 표'); print(block(t0,'fix mC all','fix m9 all'))
