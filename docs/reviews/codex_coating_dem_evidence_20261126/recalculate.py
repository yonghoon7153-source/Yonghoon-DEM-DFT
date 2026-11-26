"""Independent arithmetic. Run with Python 3.8+; writes tables beside this file."""
import csv
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
rows = []
def row(label, unit, printed, current, tolerance, basis, tag="직접 재현"):
    diff = current - printed
    ok = abs(diff) <= tolerance + 2e-14 * max(abs(printed), abs(current), 1e-300)
    rows.append((label, unit, printed, current, diff, tolerance, "범위 안" if ok else "범위 밖", tag, basis))

P = math.pi
area = P*(12.5**2 - 5**2)
density = (4850,4850,1640)
diam = (9,4,1)
E = (1.037e9,1.037e9,2e8)
nu = (.25,.25,.30)
def ray(d_um, rho, young, poisson):
    shear = young / (2*(1+poisson))
    return .2*P*d_um*1e-6/2*math.sqrt(rho/shear)/(.1631*poisson+.8766)
def nphase(c, z, fill, w):
    volumes = [wi/rho for wi,rho in zip(w,density)]
    return [area*z*fill*vi/sum(volumes)/(P/6*(di*ci*.001)**3) for vi,di,ci in zip(volumes,diam,c)]
def dt(c):
    return ray(c,1640,2e8,.3)
steps = sum((1,560606,560606,6595382))
elapsed = (25*3600+7*60+43,30*3600+41*60+30,33*3600+49*60+7)
rates = [steps/t for t in elapsed]
cal = ('B1-U','B2-U','B2-C')
def hours(n,time,step,rate):
    return n/100000*time/step/rate/3600
def pair(label, unit, m, x, tol, basis):
    for suffix,m0,x0 in zip(('하단','상단'),m,x):
        row(label+' '+suffix,unit,m0,x0,tol,basis)
row('L58–60 실행 step 합','step',7716595,steps,0,'고정 덱 run 네 줄')
row('L56 물리시간','s',1.831,steps*2.373e-7,.0005,'덱 인쇄 dt')
for name,r,t,ms,ma,mh in zip(cal,rates,elapsed,(85.30,69.84,63.38),(8.53e6,6.98e6,6.34e6),(25.13,30.69,33.82)):
    row(name+' 벽시계','h',mh,t/3600,.005,'반환 기록 시·분·초')
    row(name+' 처리율','step/s',ms,r,.005,'전체 run step / 반환 경과초')
    row(name+' 명목 입자 처리율','atom·step/s',ma,r*100000,5000,'최종 10만 × 전체 경과 처리율. 시변 N의 적분과 구별')
for i,m,t in zip(range(3),(1.596e-6,7.092e-7,2.373e-7),(.0005e-6,.0005e-7,.0005e-7)):
    row('L62 B2 '+('AM_P','AM_S','SE')[i]+' Rayleigh','s',m,ray(151.4*diam[i],density[i],E[i],nu[i]),t,'인쇄 반경·상별 E, ν, ρ')
row('L67 MF 자유단면','mm²',412.3,area,.05,'π(R외²−R내²)')
for rpm,mv,mfr in ((1000,1.31,14.0),(2000,2.62,55.9)):
    w=2*P*rpm/60
    row(f'{rpm} rpm 벽 선속도','m/s',mv,w*.0125,.005,'반경 0.0125 m')
    row(f'{rpm} rpm Fr','1',mfr,w*w*.0125/9.81,.05,'중력 9.81 m/s²')
row('L32–33 드럼 Fr','1',.0827,(2*P*76.67653377936789/60)**2*.01258325/9.81,.00005,'B2 메타 rpm, 반환 해석의 반경')
row('L33 드럼 벽 선속도','m/s',.101,2*P*76.67653377936789/60*.01258325,.0005,'B2 rpm·반경')
realsteps = [ray(1,1640,e,.30) for e in (24e9,16.5e9)]
pair('A Δt','s',(1.43e-10,1.73e-10),realsteps,.005e-10,'SE 24, 16.5 GPa 순서')
pair('A 초당 step','step/s 물리',(5.8e9,7e9),(1/realsteps[1],1/realsteps[0]),.05e9,'SE 16.5, 24 GPa 순서')
row('A 10만·완화쪽 E·B2-U','h',23050,hours(100000,1,realsteps[1],rates[1]),5,'16.5 GPa, 고정 N=100000. 전체 A와 다른 조건')
for k,(c,z,f,mc,mtol) in {'A':(1,5.03,.18,3.47e11,.005e11),'B':(151.4,5.03,.18,100000,0),'C':(44.44,5.03,.18,3.95e6,.005e6)}.items():
    row(k+' 기준 N 축척','개',mc,100000*(151.4/c)**3,mtol,'현 B2 100000 × (151.4/CGF)³')
    row(k+' 동일 MF 채움에서 N','개',mc,sum(nphase([c]*3,z,f,[57.14,24.49,18.37])),mtol,'MF 순단면·인쇄 질량분율·정수 배분 전')
for k,c,z,f,m in [('D1',80,1.44,.10,(128,624,88506)),('D2',100,1.80,.15,(123,599,84965)),('D3',90,1.8,.15,(1401,0,116550))]:
    cs=[c]*3 if k!='D3' else [50,50,90]
    for variant,wt in [('메모 조성',[57.14,24.49,18.37]),('원 배합',[56,24,18])]:
        if k=='D3': wt=[wt[0]+wt[1],0,wt[2]]
        x=nphase(cs,z,f,wt)
        for phase,mi,xi in zip(('AM_P','AM_S','SE'),m,x):
            row(k+' '+variant+' '+phase,'개',mi,round(xi),0,'상별 최근접 정수. D3는 전 AM 질량을 대입')
        row(k+' '+variant+' 합','개',sum(m),sum(round(y) for y in x),0,'상별 반올림 후 합. 합을 반올림하면 ±1 차이 가능')
for k,c,g,md in [('A',1,1.6,178),('B',151.4,1.6,1.17),('C',44.44,1.6,4),('D0',44.44,1.6,4),('D1',80,2,2.78),('D2',100,2.5,2.78),('D3',50,1.8,4)]:
    row(k+' 틈/AM_P지름','1',md,g/(9*c*.001),.5 if k=='A' else .005,'입경은 지름, 단위 mm')
data = [
 ('B',100000,2.373e-7,2.373e-7,4.21e6,(13.7,16.8,18.5)),
 ('C',100000*(151.4/44.44)**3,dt(44.44),6.966e-8,1.44e7,(1848,2257,2487)),
 ('D0',1500,ray(400,4850,E[0],nu[0]),4.684e-7,2.13e6,None),
 ('D1',89258,dt(80),1.254e-7,7.98e6,(23.2,28.3,31.2)),
 ('D2',85687,dt(100),1.567e-7,6.38e6,(17.8,21.7,24.0)),
 ('D3',117951,dt(90),1.411e-7,7.09e6,(27.2,33.3,36.7))]
halves={'D1':(11.6,14.2,15.6),'D2':(8.9,10.9,12.0),'D3':(13.6,16.6,18.3)}
for k,n,t,mt,ms,mc in data:
    row(k+' 계산용 Δt','s',mt,t,.0005*10**math.floor(math.log10(mt)),'B는 실제 덱 timestep, D0는 명시 지름 0.400 mm, 나머지는 Rayleigh')
    row(k+' 초당 step','step/s 물리',ms,1/t,.005*10**math.floor(math.log10(ms)),'1/Δt, 이산 step 올림 최대 1')
    if mc:
        for i in range(3):
            row(k+' 1초 '+cal[i],'h',mc[i],hours(n,1,t,rates[i]),.5 if k=='C' else .05,'메모 N(또는 C의 B축척) 고정 · '+cal[i]+' 단가')
            if k in halves:
                row(k+' 0.5초 '+cal[i],'h',halves[k][i],hours(n,.5,t,rates[i]),.05,'메모 N 고정')
            if k=='C' and i:
                row('C 0.1초 '+cal[i],'h',(226,249)[i-1],hours(n,.1,t,rates[i]),.5,'B 기준 축척')
    else:
        for sec,m in [(1,(.13,.28)),(2,(.25,.56))]:
            pair('D0 '+str(sec)+'초','h',m,(hours(1500,sec,t,rates[1]),hours(3000,sec,t,rates[2])),.005,'저단 N1500/B2-U, 고단 N3000/B2-C')
def hertz(young,rho,poisson,wall,diameter):
    r=1e-4
    m=4*P*r**3*rho/3
    reff=r if wall else r/2
    meff=m if wall else m/2
    ee=1/((1-poisson**2)/young+((1-.3**2)/1.48e9 if wall else (1-poisson**2)/young))
    delta=.01*(2*r if diameter else r)
    return math.sqrt((16/15)*ee*math.sqrt(reff)*delta**2.5/meff)
for name,young,rho,nui,wall,mm in [('SE–SE',2e8,1640,.3,False,(1.17,.49)),('SE–벽',2e8,1640,.3,True,(1.30,.55)),('AM_P–벽',1.037e9,4850,.25,True,(1.40,.59))]:
    for ix,d in enumerate((True,False)):
        norm=('지름','반지름')[ix]
        vlim=hertz(young,rho,nui,wall,d)
        row(name+' 1% '+norm,'m/s',mm[ix],vlim,.005,'평면벽 기하·벽 무한질량·유한 E벽, 탄성 충돌')
        if name=='SE–SE':
            for v,pp in [(.101,(.14,.28)),(.285,(.32,.65)),(.424,(.44,.89)),(1.31,(1.10,2.19)),(2.62,(1.91,3.82))]:
                row(f'{norm} 겹침 @ {v}','%',pp[ix],(v/vlim)**.8,.005,'SE–SE, 주어진 속도 전부를 법선 속도로 가정')
            for v,fac in [(1.31,(1.3,7.1)),(2.62,(5.,28.5))]:
                row(f'{norm} E 배수 @ {v}','배',fac[ix],(v/vlim)**2,.05,'동일 SE 두 입자의 E를 함께 배율 조정')
            if d:
                for v,over,fac in [(2.5,1.8,4.6),(12.74,6.8,119)]:
                    row(f'Hybridizer 겹침 @ {v}','%',over,(v/vlim)**.8,.05,'SE–SE 지름')
                    row(f'Hybridizer E 배수 @ {v}','배',fac,(v/vlim)**2,.05 if v==2.5 else .5,'SE–SE 지름')
            row(norm+' Δt 배수 @ 2.62','배',(.45,.19)[ix],vlim/2.62,.005,'강성 제곱근 역비, 동일 SE가 제한상')
s1dt=dt(80)
fast,slow=[hours(89258,.5,s1dt,rates[i]) for i in (1,2)]
pair('S1-A 반경규약 2.62, E 상향','h',(75,83),(fast*2.62/hertz(2e8,1640,.3,False,False),slow*2.62/hertz(2e8,1640,.3,False,False)),.5,'SE–SE 가정·비용 외삽')
row('S1-A 핵심 팔 수','팔',4,2*2,0,'속도 둘 × 점착비 둘')
row('S1-A 보조 포함','팔',5,2*2+1,0,'보조 1팔')
row('S0 팔 수','팔',4,2+1+1,0,'2000 rpm 두 팔 및 1000/3000 rpm 각 한 팔')
for rpm,sec,m in [(2000,.5,16.7),(2000,1,33.3)]:
    row(f'{sec}초 회전수','회전',m,rpm/60*sec,.05,'rpm×초/60')
for tag,m,x in [('AM_P',143,134),('AM_S',699,708),('SE',99158,99158)]:
    row('B1-U 반환 실개수 '+tag,'개',m,x,0,'readback.json job 368139, phase_counts','원자료 대조')
for flag,rate in zip(cal,rates):
    ix=cal.index(flag)
    step=dt(400/9)
    row('C 정확한 틈 규약 '+flag,'h',(1848,2257,2487)[ix],hours(100000*(151.4/(400/9))**3,1,step,rate),.5,'h/d=4를 정확히 적용, B2 입자 예산 유지')
row('C 정확한 틈 규약 Δt','s',6.966e-8,dt(400/9),.0005e-8,'CGF=400/9')
for tag,v,m in [('B1-U 총 입자',100000,100000),('S0 축길이',1.6,4*.4),('S1-A 축길이',1.44,2*.72)]:
    row(tag,'개' if '입자' in tag else 'mm',v,m,0,'총수 또는 명시한 지름의 정수배')
with (HERE/'numbers.tsv').open('w',encoding='utf-8',newline='') as f:
    wr=csv.writer(f,delimiter='\t',lineterminator='\n')
    wr.writerow(('칸','단위','메모 값','독립값','차이(독립−메모)','허용폭(±)','표시 판정','근거 표지','기준'))
    for label,unit,m,x,diff,tol,status,tag,basis in rows:
        wr.writerow((label,unit,format(m,'.12g'),format(x,'.12g'),format(diff,'.12g'),format(tol,'.12g'),status,tag,basis))
print(f'{len(rows)} cells; signed differences in numbers.tsv')
with (HERE/'assumptions.tsv').open('w',encoding='utf-8',newline='') as f:
    out=csv.writer(f,delimiter='\t',lineterminator='\n')
    out.writerow(('추가 확인','값','단위','근거 표지','전제'))
    def extra(label,value,unit,why):
        out.writerow((label,format(value,'.12g'),unit,'직접 재현',why))
    for code,c in [('A',1),('B',151.4),('C',44.44)]:
        n=sum(nphase([c]*3,5.03,.18,[57.14,24.49,18.37]))
        ref=100000*(151.4/c)**3
        extra(code+' 기준N 유지 때 순공간 채움',18*ref/n,'vol%','메모 인쇄 조성, 안쪽 원통 제외, 긁개 부피 생략')
        for i,rate in enumerate(rates):
            if code=='A':
                for j,t in enumerate(realsteps):
                    extra('A 10만·'+('24','16.5')[j]+'GPa '+cal[i],hours(1e5,1,t,rate),'h','전체가 아닌 10만 입자')
            else:
                step=2.373e-7 if code=='B' else dt(c)
                extra(code+' 순공간 18% '+cal[i],hours(n,1,step,rate),'h/물리 1s','새 장치의 속도는 외삽')
    for i,rate in enumerate(rates):
        c=400/9
        extra('C 틈 정확히 4 '+cal[i],hours(1e5*(151.4/c)**3,1,dt(c),rate),'h','CGF=400/9, B의 N 축척')
    extra('C 틈 정확히 4 dt',dt(400/9),'s','CGF=400/9')
    for n in (1500,3000):
        extra('S0 N '+str(n)+' 채움',100*n*(P/6)*.4**3/(area*1.6),'vol%','순공간, 스크레이퍼 제외')
    for tag,rate in zip(cal,rates):
        t=hours(89258,.5,dt(80),rate)
        for arms in (4,5):
            extra('S1-A '+str(arms)+'팔 누적 '+tag,arms*t,'job·h','물리 0.5초, 메모 N')
            extra('S1-A '+str(arms)+'팔 3슬롯 '+tag,math.ceil(arms/3)*t/24,'일','슬롯 모두 즉시 사용 가능, 동일 단가')
        for s in (.5,1):
            for fac in (1.3,2):
                extra(f'S1-A {s}초 비용 {fac}배 '+tag,2*s*t*fac,'h','미측정 비용 계수')
    for d in (True,False):
        v=hertz(2e8,1640,.3,True,d)
        norm='지름' if d else '반지름'
        extra('SE–벽 '+norm+' 2.62 겹침',(2.62/v)**.8,'%','2.62 m/s 전부가 법선 속도인 가정')
        maxspeed=v*math.sqrt(1+1.48e9/2e8)
        extra('SE–벽 '+norm+' E_SE 무한대 속도한계',maxspeed,'m/s','벽 E 고정, 양쪽 ν=0.30')
    for p in (.14,.122):
        loss=100*(1-(.84*p/(1-p))/.16)
        extra(f'Hayakawa 순 SE {p*100:.1f} wt%의 투입 SE 손실',loss,'%','AM 질량 보존을 전제한 카드 산술')
    extra('B1 명목 조성 P 관측 차이',134-143,'개','반환 readback의 phase_counts')
    extra('B1 명목 조성 S 관측 차이',708-699,'개','반환 readback의 phase_counts')
