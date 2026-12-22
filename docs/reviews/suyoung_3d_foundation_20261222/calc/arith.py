import math
# --- grid ladder (README values)
L = {
 's101': {'cells':[6,8,10,12,14], 'phi':[0.71019,0.73271,0.74080,0.74861,0.75359], 'tau2':[8.4973,6.3294,5.5881,5.100015,4.945148], 'f':[0.6740,0.7633,0.7915,0.8098,0.8078]},
 's202': {'cells':[8,10,12,14], 'phi':[0.75593,0.76781,0.77861,0.78176], 'tau2':[4.7737,4.4517,3.902409,3.803968], 'f':[0.5101,0.5318,0.5300,0.5881]},
}
for s,d in L.items():
    c=d['cells']; print('==',s)
    for k in ('phi','tau2','f'):
        v=d[k]; print(k,'steps',[round(v[i+1]-v[i],5) for i in range(len(v)-1)])
        for p in (1,2):
            h2,h1=1/c[-1],1/c[-2]
            rem=(v[-1]-v[-2])*(h2**p)/(h1**p-h2**p)
            print('   order',p,'remaining beyond 14c =',round(rem,4),'-> limit',round(v[-1]+rem,4),'rel %',round(100*rem/v[-1],1))
    v=d['phi']; r=(v[-2]-v[-3])/(v[-1]-v[-2]); h=[1/x for x in c[-3:]]
    print('phi step ratio 10-12 / 12-14 =',round(r,3),' expected p=1:',round((h[0]-h[1])/(h[1]-h[2]),3),' p=2:',round((h[0]**2-h[1]**2)/(h[1]**2-h[2]**2),3))
    print('porosity at 14c %',round(100*(1-v[-1]),2),' at 8c %',round(100*(1-d['phi'][d['cells'].index(8)]),2))
# --- speed halving single origin vs geom16
a,b=6.3719,6.0314; print('QS single-origin rel to v/2 %',round(100*(a-b)/b,2),' rel to max %',round(100*(a-b)/a,2)); a,b=6.3294,6.0266; print('QS geom16 rel/max %',round(100*(a-b)/a,3),' rel to v/2 %',round(100*(a-b)/b,2))
print('springback v->v/2 ratio',14.706/10.943, ' damping 0.05->0.10 ratio',23.77/31.46)
# --- hold length
cp=6.08898; vw=0.015222440312762939; t_hold=0.10945819; H=10.7/20
print('one-way P transit',H/cp,' hold/transit',t_hold/(H/cp),' hold vs lag 0.133..0.199:',t_hold/0.133,t_hold/0.199)
dt12=1.105638e-4; print('load time 12c s101',245940*dt12,' hold/load %',100*t_hold/(245940*dt12))
unit_v=math.sqrt(1e9/1640.0); unit_t=20e-6/unit_v
print('unit velocity m/s',unit_v,' unit time ns',unit_t*1e9,' hold ns',t_hold*unit_t*1e9,' load us',245940*dt12*unit_t*1e6,' lid m/s',vw*unit_v)
# servo travel during hold (upper bound with the recorded ratio)
v_slow=0.25*vw; print('lid travel in hold (0.035*v_slow) um',0.034966*v_slow*t_hold*20,' in 8c cells',0.034966*v_slow*t_hold*20/0.125)
# --- AM-AM approach and Hertz sensitivity
Es=140/(2*(1-0.25**2)); Rs=1.5
for ov in (4.27,5.36):
    d=ov/100*3.0
    F=4/3*Es*math.sqrt(Rs)*d**1.5; a_c=math.sqrt(Rs*d); p0=3*F/(2*math.pi*a_c**2)
    print('ov%',ov,'delta um',round(d,4),'F mN',round(F,3),'a um',round(a_c,3),'p0 GPa',round(p0,2))
    for c in (8,12,14):
        dx=1/c; print('   cells',c,'delta/dx',round(d/dx,2),' force x with +0.5dx offset',round(((d+0.5*dx)/d)**1.5,3),' a/dx',round(a_c/dx,2))
# --- memory per field (28 B per node)
for c,N in ((8,160*160*158),(12,240*240*232),(14,280*280*269)):
    print('cells',c,'GB per extra field',round(28*N/1e9,3))
# --- volumes
V_am=16*4/3*math.pi*27; V_se=2555*4/3*math.pi*0.125; print('V_am',V_am,'V_se',V_se,'por0 %',100*(1-(V_am+V_se)/(20*20*18)))
# --- yield meaning
E,nu=22.06,0.36; mu=E/(2*(1+nu)); print('small-strain uniaxial yield old code 0.30 ->',0.30*math.sqrt(1.5),' new ->',0.30)
# --- 2D time step and sampling
print('2D dt half: ',100*(1.170890-1.200856)/1.200856,'%  denser points:',100*(1.115017-1.170890)/1.170890,'%  order reversal:',100*0.09084029/1.10965834,'%')
# --- cost estimates
for c,h in ((8,2.66),(10,6.59),(12,13.3),(14,25.0)):
    print('cells',c,'arm h',h,' four-fold area/height',round(4*h,1))
