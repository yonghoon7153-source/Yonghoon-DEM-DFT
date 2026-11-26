"""Independent geometric and budget arithmetic for the supplied registration; no DEM."""
from pathlib import Path
import csv
import math as m

here=Path(__file__).resolve().parent
rows=[]
def put(label, stated, x, tol, unit, note='직접 재현'):
    diff=x-stated if stated is not None else None
    within=None if diff is None else abs(diff)<=tol+1e-12*max(1e-10,abs(x))
    rows.append([label,stated,x,diff,tol,unit,'참고' if within is None else ('일치' if within else '차이'),note])
d=.4
R=12.5
r=5
ecc=5.9
L=1.6
A=m.pi*(R*R-r*r)
V=L*A
T=m.pi*R**2*L
vol=m.pi*d**3/6
disc=m.pi*d*d/4
for name,v,x,tol,u in [('원판',.125664,disc,.5e-6,'mm²'),('구',.033510,vol,.5e-6,'mm³'),('자유부피',659.73,V,.005,'mm³'),('전체부피',785.40,T,.005,'mm³'),('긁개 전체 상한',1.28,.4*2*1.6,.005,'mm³'),('긁개 몫 상한',.19,100*.4*2*1.6/V,.005,'%')]:
    put(name,v,x,tol,u)
for n,values in [(1500,[50.27,7.62,6.40,375,11.43]),(3000,[100.53,15.24,12.80,750,22.86]),(6000,[201.06,30.48,25.60,1500,45.71])]:
    allx=[n*vol,100*n*vol/V,100*n*vol/T,n*d/L,100*n*d/L*disc/A]
    for label,v,x,u in zip(['고체부피','자유분율','전체분율','슬랩수','슬랩면적분율'],values,allx,['mm³','%','%','개','%']):
        put(f'N{n} {label}',v,x,0 if u=='개' else .005,u)
for n,a,b in [(500,15.24,10.16),(800,24.38,16.25),(1500,45.71,30.48)]:
    f=100*n*disc/A
    put(f'Chen 환산 {n} 면적',a,f,.005,'%')
    put(f'Chen 환산 {n} 체적',b,f*2/3,.005,'%','직접 재현 · 1d 슬랩 가정')
for label,ag,x,tol in [('최소 틈',1.60,R-ecc-r,.005),('최대 틈',13.4,R+ecc-r,.05),('외벽 새지타',.0043,R*(1-m.cos(m.pi/120)),.00005),('내벽 새지타',.0017,r*(1-m.cos(m.pi/120)),.00005),('축 길이/d',4,L/d,0),('최소 틈/d',4,(R-ecc-r)/d,0)]:
    put(label,ag,x,tol,'1' if '/d' in label else 'mm')
theta=m.radians(-150)
px,py=R*m.cos(theta),R*m.sin(theta)
ux,uy=(m.cos(m.radians(75)),m.sin(m.radians(75)))
qx,qy=px+2*ux,py+2*uy
corners=[(x+s*(-uy),y+s*ux) for x,y in [(px,py),(qx,qy)] for s in [-.2,.2]]
for label,a,x in [('벽끝 x',-10.825,px),('벽끝 y',-6.250,py),('내측끝 x',-10.307,qx),('내측끝 y',-4.318,qy),('내측끝 중심선 r',11.175,m.hypot(qx,qy)),('중심선 침투',1.325,R-m.hypot(qx,qy)),('중심선 내원 여유',5.43,m.hypot(qx,qy+ecc)-r),('직사각형 최대 반경',None,max(m.hypot(x,y) for x,y in corners)),('박스 최소 여유',None,13.5-max(max(abs(x),abs(y)) for x,y in corners)),('모서리 내원 여유',None,min(m.hypot(x,y+ecc)-r for x,y in corners)),('모서리 최대 침투',None,R-min(m.hypot(x,y) for x,y in corners))]:
    put(label,a,x,.005 if label=='중심선 내원 여유' else .0005,'mm')
def inner_area(b):
    if b<=ecc-r: return 0
    if b>=ecc+r: return m.pi*r*r
    q=(ecc**2+b*b-r*r)/(2*ecc)
    h=m.sqrt(b*b-q*q)
    return b*b*m.acos(q/b)+r*r*m.acos((ecc-q)/r)-ecc*h
rings=[(4.725,11.81,29.4,49.50,79.20),(6.682,4.89,28.1,50.40,80.64),(8.183,3.75,23.3,53.81,86.10),(9.449,3.16,18.,57.48,91.97),(10.564,2.79,11.6,61.99,99.18),(11.573,2.52,1.6,69.03,110.45),(12.5,2.32,0.,70.12,112.19)]
last=0
free_sum=0
for k,st in enumerate(rings,1):
    b=R*m.sqrt(k/7)
    inner=inner_area(b)-inner_area(last)
    ring=m.pi*R*R/7
    a=ring-inner
    vals=[b,(b-last)/d,100*inner/ring,a,L*a]
    for key,v,x,tol,unit in zip(['r끝','폭/d','점유율','자유면적','자유부피'],st,vals,[.0005,.005,.05,.005,.005],['mm','1','%','mm²','mm³']):
        put(f'고리{k} {key}',v,x,tol,unit)
    free_sum+=a*L
    last=b
put('고리 전체 자유부피',659.73,free_sum,.005,'mm³')
assert abs(free_sum-V)<1e-10
rho=4850
rp=.0002
mass=4*m.pi*rp**3*rho/3
young=1.037e9
poisson=.25
G=young/(2*(1+poisson))
tray=m.pi*rp*m.sqrt(rho/G)/(.1631*poisson+.8766)
dt=4.684e-7
stop=4270000
for label,ag,x,tol,unit in [('AM 질량',1.6253e-7,mass,.00005e-7,'kg'),('전단탄성률',4.148e8,G,.0005e8,'Pa'),('Rayleigh',2.341986e-6,tray,.0000005e-6,'s'),('0.2 Rayleigh',4.683974e-7,.2*tray,.0000005e-7,'s'),('dt 반올림',.0006,(dt/(.2*tray)-1)*100,.00005,'%'),('2초 최근접 리터럴',4269855,round(2/dt),0,'step'),('2초 최근접 원값',4269879,round(2/(.2*tray)),0,'step'),('고정 정수 종료',2.000068,stop*dt,.5e-6,'s'),('건식',.47,1000*dt*1e3,.005,'ms'),('버스트 5-step',2.342,5*dt*1e6,.0005,'µs'),('한 창 길이',.0060002,12810*dt,.5e-7,'s'),('다섯 창',.030001,5*12810*dt,.5e-6,'s'),('스냅샷 간격',.0050002,10675*dt,.5e-7,'s'),('양끝 포함 스냅샷',200,(stop-2135000)//10675+1,0,'장'),('한 창 양끝 포함',None,12810//5+1,0,'장')]:
    put(label,ag,x,tol,unit)
for rpm,v,fr,rev in [(1000,1.309,14.,33.33),(2000,2.618,55.9,66.67),(3000,3.927,125.8,100.)]:
    omega=2*m.pi*rpm/60
    put(f'{rpm} 벽속도',v,omega*R/1000,.0005,'m/s')
    put(f'{rpm} 참고 Fr0',fr,omega**2*R/1000/9.81,.05,'1')
    put(f'{rpm} 회전수',rev,stop*dt*rpm/60,.005,'회전')
# Energy integral, symmetric frictionless normal collision with COR=1.
beta=.8*m.gamma(.4)*m.gamma(.5)/m.gamma(.9)
for pair in ['pp','pw']:
    effective_mass=mass/(2 if pair=='pp' else 1)
    effective_radius=rp/(2 if pair=='pp' else 1)
    compliance=(1-poisson**2)/young + ((1-poisson**2)/young if pair=='pp' else (1-.3**2)/1.48e9)
    for v,ts,nstep,percent in [(.285,10.81,23.1,.26),(1.31,None,None,.89),(2.62,6.94,14.8,1.65),(3.93,6.40,13.7,None)]:
        delta=((15/16)*effective_mass*v*v*compliance/m.sqrt(effective_radius))**.4
        tc=beta*delta/v
        put(f'{pair}@{v} 접촉시간',ts,tc*1e6,.005,'µs')
        put(f'{pair}@{v} 접촉step',nstep,tc/dt,.05,'step')
        put(f'{pair}@{v} 지름겹침',percent,100*delta/(2*rp),.005,'%')
        put(f'{pair}@{v} 반경겹침',None,100*delta/rp,.005,'%')
        assert abs(.5*effective_mass*v*v-(8/15)/compliance*m.sqrt(effective_radius)*delta**2.5)<1e-17
elapsed=[25*3600+7*60+43,30*3600+41*60+30,33*3600+49*60+7]
rates=[7716595/t for t in elapsed]
for label,t,rate,mt,mr in zip(['B1-U','B2-U','B2-C'],elapsed,rates,[25.13,30.69,33.82],[85.30,69.84,63.38]):
    put(label+' 경과',mt,t/3600,.005,'h','원자료 대조·직접 재현')
    put(label+' 처리율',mr,rate,.005,'step/s')
table=[[.21,.25,.28,.83,1.02,1.12,1.04,1.27,1.40],[.42,.51,.56,1.67,2.04,2.25,2.09,2.55,2.81],[.83,1.02,1.12,3.34,4.08,4.49,4.17,5.09,5.61]]
for n,st in zip([1500,3000,6000],table):
    for i,arms in enumerate([1,4,5]):
        for j,rate in enumerate(rates):
            put(f'N{n} {arms}팔 '+['B1-U','B2-U','B2-C'][j],st[3*i+j],n/1e5*stop/rate/3600*arms,.005,'job·h','직접 재현 · 시간 외삽')
fn='s0_numbers.tsv'
with (here/fn).open('w',encoding='utf-8',newline='') as f:
    writer=csv.writer(f,delimiter='\t',lineterminator='\n')
    writer.writerow(['칸','agy 값','Codex 독립 값','차이(독립−agy)','허용폭 ±','단위','판정','근거'])
    for row in rows:
        writer.writerow(['—' if x is None else (format(x,'.12g') if isinstance(x,(float,int)) else x) for x in row])
print('rows',len(rows),'max ring-sum residual mm3',format(abs(free_sum-V),'.3g'))
print('burst first steps',[(s,s*dt) for s in (2348500,2775500,3202500,3629500,4056500)])
print('rectangle corners mm',corners)
print('Hertz time coefficient',beta)
