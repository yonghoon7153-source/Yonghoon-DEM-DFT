"""S1-A registration crosscheck. Stdlib arithmetic and synthetic examples only."""
import csv, math, sys
from pathlib import Path
output = Path(sys.argv[1]); output.mkdir(parents=True, exist_ok=True)
rows=[]
def put(key, stated, value, unit, decimals=None, note=''):
    tolerance = None if decimals is None else .5*10**(-decimals)
    if unit == 'count' and decimals == 0:
        tolerance = 0
    gap = None if stated is None else value-stated
    status = 'derived' if gap is None else ('within' if abs(gap)<=tolerance+1e-12*max(1e-15,abs(value)) else 'outside')
    rows.append((key,stated,value,gap,tolerance,unit,status,note))

pi=math.pi
R,inner,off,L=12.5,5.,5.25,2.025
area=pi*(R*R-inner*inner); vfree=area*L; vtot=pi*R*R*L
for item in [('gap',2.25,R-inner-off,'mm',2),('gap/d',2.7778,(R-inner-off)/.81,'1',4),
 ('Lz/d',2.50,L/.81,'1',2),('area',412.3340,area,'mm2',4),('Vfree',834.9764,vfree,'mm3',4),
 ('Vtotal',994.0196,vtot,'mm3',4),('scraper envelope',1.6200,.4*2*L,'mm3',4),
 ('scraper/free',.194,100*.4*2*L/vfree,'%',3),('periodic margin',.315,L-2*(.81+.045),'mm',3)]: put(*item)
angle=math.radians(-150); u=(math.cos(math.radians(75)),math.sin(math.radians(75)))
start=(R*math.cos(angle),R*math.sin(angle)); end=tuple(start[i]+2*u[i] for i in range(2))
corners=[(x-s*u[1],y+s*u[0]) for x,y in (start,end) for s in (-.2,.2)]
for k,st,val in [('midline penetration',1.3244,R-math.hypot(*end)),('midline clearance',5.3497,math.hypot(end[0],end[1]+off)-inner),('corner clearance',5.1527,min(math.hypot(x,y+off)-inner for x,y in corners)),('outer protrusion',.1422,max(math.hypot(x,y) for x,y in corners)-R)]: put(k,st,val,'mm',4)
for i,(val,st) in enumerate(zip([.9/4850,.1/1640],[75.2677,24.7323])): put('solid composition '+str(i),st,val/(.9/4850+.1/1640)*100,'%',4)
D={'A':.810e-3,'S':.09e-3}; E={'A':1.037e9,'S':200e6,'W':1.48e9}; nu={'A':.25,'S':.3,'W':.3}; dens={'A':4850,'S':1640}
mass={t:pi*d**3*dens[t]/6 for t,d in D.items()}
steps=3540000; dt=.0000001411
for phase,d,n,targets in [('A',.81,226,[54328,239.4,362.8,66.0,60.,10.0048,8.4041,9.9942,.3389,7.65,8.43,11.44,38.3,42.1,57.2]),('B',.36,2573,[56675,21.03,90.69,23.2,21.2,10.0011,8.4009,9.9987,.3387,7.98,8.79,11.93,39.9,44.,59.7])]:
    ns=54102; N=n+ns; a=pi*d**3*n/6; b=pi*.09**3*ns/6
    frac=(1-math.sqrt(1-(.09/(d+.09))**2))/2
    cap=2*pi/math.sqrt(3)*(1+d/.09)**2
    hours=[N*steps/r/3600 for r in (6.984e6,6.338e6,4.671e6)]
    vals=[N,ns/n,cap,100*ns/n/cap,100*frac*ns/n,100*(a+b)/vfree,100*(a+b)/vtot,100*b*1640/(a*4850+b*1640),(a*4850+b*1640)*1e-6,*hours,*[5*x for x in hours]]
    for key,t,v,dec,unit in zip(['N','SE/AM','hex capacity','hex ratio','cap sum','free fill','total fill','SE wt','mass','B2-U/arm','B2-C/arm','WS/arm','5 B2-U','5 B2-C','5 WS'],targets,vals,[0,1 if phase=='A' else 2,1 if phase=='A' else 2,1,1,4,4,4,4,2,2,2,1,1,1],['count','1','planar estimate','%','%','%','%','wt%','g','h','h','h','h','h','h']):put(phase+' '+key,t,v,unit,dec)
    put(phase+' single cap',.002506 if phase=='A' else None,frac,'sphere fraction',6)
    for typ,qty,dia,rho,weight in [('host',n,d,4850,.9),('SE',ns,.09,1640,.1)]:
        target= .1*vfree*(weight/rho)/(.9/4850+.1/1640)/(pi*dia**3/6)
        put(phase+' independently rounded '+typ,qty,round(target),'count',0)
    put(phase+' two simultaneous ideal (5 arms)',None,3*hours[-1],'h',None,'identical cost, no queue')
G=E['S']/(2*(1+nu['S'])); ray=.2*pi*D['S']/2*math.sqrt(dens['S']/G)/(.1631*nu['S']+.8766)
put('0.2 Rayleigh',1.410573e-7,ray,'s',13);put('dt literal increase',.0303,100*(dt/ray-1),'%',4)
put('elapsed',.499494,dt*steps,'s',6)
for rpm in (1000,2000):
    om=rpm*2*pi/60; fr=om**2*R/1000/9.81
    put(f'{rpm} rotations',8.325 if rpm==1000 else 16.650,dt*steps*rpm/60,'rev',3)
    put(f'{rpm} Fr',13.975 if rpm==1000 else 55.902,fr,'1',3)
    for label,scale,st in zip(('SS','U AS','C AS'),(1.,1.8*math.sqrt(.1),1.8),((1.52,.87,2.74) if rpm==1000 else (.38,.22,.68))):
        put(f'{rpm} Bo_c {label}',st,21.244*scale/fr,'SE mass denominator',2)
put('AM-SE to SE-SE R* ratio',1.8,2*D['A']/(D['A']+D['S']),'1',4)
put('gamma ratio crossover',.3086,(1/1.8)**2,'1',4)
put('U force ratio',.5692,1.8*math.sqrt(.1),'1',4)
def props(i,j):
    Rstar=1/sum(2/D[t] for t in (i,j) if t!='W')
    Estar=1/sum((1-nu[t]**2)/E[t] for t in (i,j))
    mstar=1/sum(1/mass[t] for t in (i,j) if t!='W')
    return Rstar,Estar,mstar
pairs=['AA','AS','AW','SS','SW']
for arm,ga,ref in [('U',.1,[184467.6,221774.9,89277.68,281484.9,120542.5]),('C',1,[397423.5,325521.1,131041.7,281484.9,120542.5]),('N0',0,[0]*5)]:
    gam={'S':1.,'A':ga,'W':.00256}; ov=[]
    for (i,j),s in zip(pairs,ref):
        rs,es,_=props(i,j); f0=21.244*mass['S']*9.81*math.sqrt(gam[i]*gam[j])*rs/(D['S']/4)
        ced=(f0*es**2/(4.5*pi**3*rs**2))**(1/3) if arm!='N0' else 0.
        overlap=(1.5*pi*ced*math.sqrt(rs)/es)**2/min(D[t]/2 for t in (i,j) if t!='W')*100;ov.append(overlap)
        put(f'{arm} CED {i}{j}',s,ced,'J/m3',2 if s==89277.68 else (0 if arm=='N0' else 1))
        if i!=j: put(f'{arm} CED {j}{i}',s,ced,'J/m3',2 if s==89277.68 else (0 if arm=='N0' else 1))
        st={'AS':.00292 if arm=='U' else .00630,'SS':.00729,'SW':.00086}.get(i+j)
        put(f'{arm} overlap {i}{j}',0 if arm=='N0' else st,overlap,'% min radius',5)
    put(arm+' CED WW',0,0,'J/m3',0);put(arm+' max overlap',0 if arm=='N0' else .00729,max(ov),'%',5)
beta=.8*math.gamma(.4)*math.gamma(.5)/math.gamma(.9)
href={'SS':(1.168,.491,24.2,15.7),'AS':(1.236,.520,23.2,15.0),'SW':(1.304,.548,22.2,14.4),'AA':(1.524,.641,176.3,114.3),'AW':(1.398,.588,188.9,122.4)}
for (i,j),(vd,vr,ta,tb) in href.items():
    rs,es,ms=props(i,j)
    for den,ref in [(1.,vd),(2.,vr)]:
        delta=min(D[t] for t in (i,j) if t!='W')*.01/den
        put(f'Hertz {i}{j} 1% '+('d' if den==1 else 'r'),ref,math.sqrt(16/15*es*math.sqrt(rs)*delta**2.5/ms),'m/s',3)
    for v,st in [(.15,ta),(1.31,tb)]:
        delta=(15/16*ms*v*v/(es*math.sqrt(rs)))**.4
        put(f'Hertz {i}{j} tc {v}',st,beta*delta/v/dt,'step',1)
put('dry 36 h throughput',None,steps/(36*3600),'step/s')
put('maximum 48 h throughput',None,steps/(48*3600),'step/s')
put('dispersed initial interface lower bound',.45,.405+.045-(.81+.09)/2,'mm',2)
# Conservative rectangular subregions, two separated SE blocks, no deck or particle state is generated.
# Host x=-8.2+.82*i (i=0..20), y=1.23+.82*j (j=0..7); z=.50,1.52.
# Guest |x|=5.5+.10*i (i=0..29), y=-7+.10*j (j=0..49); z=.05+.10*k (k=0..19).
for key,count,val in [('A seats',226,21*8*2),('S seats',54102,2*30*50*20)]:
    assert val>=count
    put(key,None,val,'grid sites')
assert math.hypot(8.2,6.97)+.81<R*math.cos(pi/120) and 1.23+off-inner>.81
assert math.hypot(8.4,7)+.09<R*math.cos(pi/120) and 5.5-inner>.09 and min(abs(x) for x,y in corners)-8.4>.09
assert min(.82,1.02,L-1.02)>.81 and min(.1,L-1.9)>.09 and (1.23-(-2.1))-.45>.45
for small in (2,4,7):
    put(f'm{small} span',None,(small-1)*35400*dt*1000,'ms')
    put(f'm{small} phase2 eligible',None,51-small,'endpoints')
    put(f'm{small} half reset eligible',None,26-small,'endpoints per half')
atoms=54328; bframes=201*5
for key,val in [('burst atom rows',atoms*bframes),('evolution atom rows',atoms*101),('macro rows',steps//100),('8.3GB per burst frame',8.3e9/bframes),('0.52GB implied bytes/atom',.52e9/(101*atoms)),('8.3GB budget bytes per atom incl contacts',8.3e9/(atoms*bframes)),('5 burst observed time (ms)',5*1000*dt*1000),('evaluation subset of full run (%)',5*1000/steps*100)]:
    put(key,None,val,'see label')
with (output/'s1_numbers.tsv').open('w',encoding='utf-8',newline='') as f:
    writer=csv.writer(f,delimiter='\t',lineterminator='\n')
    writer.writerow(['item','document','independent','delta','rounding_halfwidth','unit','status','note'])
    for row in rows: writer.writerow([format(x,'.13g') if isinstance(x,float) else x for x in row])
print('S1 numerical rows',len(rows))
