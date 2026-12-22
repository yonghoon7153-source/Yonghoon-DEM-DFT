"""Attack 5: recompute the numbers of v7 from scratch (no import of the module or the mapping)."""
# Written for the module as it was at commit 83ff3aa95: V7_TREE = a checkout of that commit (the paths of the reviewer's machine are taken out).
import math
E,nu=22.06e9,0.356
Es=E/(2*(1-nu**2))
def T(a,W): return math.sqrt(2*(2*Es/(math.pi*a*1e-6))*W)/1e6     # MPa, a in um
def Frc(a,W): return T(a,W)*math.pi*a*a                            # uN  (MPa*um^2)
print('E* GPa',Es/1e9)
for W in (.11,.28,.56): print('T(0.25)',W,round(T(.25,W),3), 'Kn MPa/nm',2*Es/(math.pi*.25e-6)*1e-15, 'df nm', T(.25,W)*1e6/(2*Es/(math.pi*.25e-6))*1e9)
for a in (.05,.14,.30): print('T',a,[round(T(a,W),1) for W in (.11,.28,.56)])
print('short form rel diff',abs(T(.25,.11)-84.1)/T(.25,.11))
print('bounds phi',1.02**-2,1.02**2,' F',1.02**-1.5,1.02**1.5)
for a in (.05,.07,.30):
    print(a,'phi',(.25/a)**2,(.25/a/1.02)**2,(.25/a*1.02)**2,'sig',(.25/a)**1.5,(.25/a/1.02)**1.5,(.25/a*1.02)**1.5)
for lo,hi in ((.005,.35),(.01,.35),(.05,.25),(.0001,.35),(.02,.35),(.05,.35),(.001,.35),(.001,.499)):
    n=math.log(hi/lo)/(2*math.log(1.02)); N=math.ceil(n); u=lo*(hi/lo)**(1/(2*N)); 
    alo,ahi=max(1e-3,lo),min(.495,hi); st=(ahi+1e-9-alo)/80; c=alo+st/2
    print(lo,hi,'n',round(n,3),N,'u0',u,'phi x',(u/lo)**2,'F x',(u/lo)**1.5,'| lin80',(c/lo)**2,(c/lo)**1.5,'| lin bins for 2%',(hi-lo)/(2*.02*lo))
print('1% bins', math.log(.35/.005)/(2*math.log(1.01)))
A=.322
for W in (.11,.56):
    print('E4 W',W,[(b,round(3*A/Frc(h,W),4),round(3*A/Frc(l,W),4)) for b,l,h in ((10,.05,.07),(100,.14,.2),(400,.24,.3))])
    w=1.02
    print('   2% ',[(b,round(3*A/Frc(h*w,W),4),round(3*A/Frc(l/w,W),4)) for b,l,h in ((10,.05,.07),(100,.14,.2),(400,.24,.3))])
print('comp',3*A/Frc(.25,.11))
for w in (1,1.02):
  for b,l,h in ((10,.05,.07),(100,.14,.2),(400,.24,.3)):
    l2,h2=l/w,h*w
    print('E6',w,b,'phi',round(math.pi*l2*l2/A,4),round(math.pi*h2*h2/A,4),*['W%s sig %.2f-%.2f G %.5f-%.5f'%(W,Frc(l2,W)/A,Frc(h2,W)/A,W*math.pi*l2*l2/A,W*math.pi*h2*h2/A) for W in (.11,.56)])
a=math.sqrt((.1**2+.25**2)/2); print('a_eq',a,'phi',math.pi*(.1**2+.25**2)/A,'sig',(Frc(.1,.11)+Frc(.25,.11))/A,2*Frc(a,.11)/A)
for a1 in (.1,.12):
    F1,F2=Frc(a1,.11),Frc(.25,.11); pk=max(F1*(a1+.25)/a1,F2); print('par',a1,F1+F2,pk,(F1+F2)/pk-1)
for AG in (.1,.059): print('small face',AG,math.pi*.0625/AG,Frc(.25,.11)/AG)
print('sqrtW',math.sqrt(.28/.11),math.sqrt(.56/.11), 'T ratio .11/.28', math.sqrt(.11/.28))
print('1/0.134',1/.134, 1/.91)
