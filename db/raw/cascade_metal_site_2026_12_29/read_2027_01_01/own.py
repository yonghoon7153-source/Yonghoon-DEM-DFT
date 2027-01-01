"""Zn · Ge 의 값을 판독기 없이 원출력과 진동수에서 다시 센다 (tools/doping/metal_site.py 를 부르지 않는다).
  python3 own.py <올라온 폴더>      예: db/raw/cascade_metal_site_2026_12_29/gabia_0101_132448
못 하는 것: 배치의 몫 (arr) · h · Kam 2023 의 값은 등록한 수를 옮겨 적은 것이라 다시 세지 않는다. 판정은 하지 않는다."""
import gzip,re,glob,json,os,sys,numpy as np
D=sys.argv[1].rstrip("/")+"/"; RY=13.605693122994; BOHR=0.529177210903; KB=8.617333262e-5; H=4.135667696e-3
def out(job):
    fs=sorted(glob.glob(D+f"dft/{job}/*.out.gz"),key=lambda p:int(re.findall(r"(\d+)",os.path.basename(p))[0]) if re.findall(r"\d",os.path.basename(p)) else 0); t=gzip.open(fs[-1],"rt",errors="replace").read()
    e=[float(x) for x in re.findall(r"^!\s+total energy\s+=\s+(-?[\d.]+) Ry",t,re.M)]; fe=re.findall(r"Final (?:energy|enthalpy)\s+=\s+(-?[\d.]+)",t); p=[float(x) for x in re.findall(r"P=\s*(-?[\d.]+)",t)]; v=float(re.search(r"unit-cell volume\s+=\s+([\d.]+)",t)[1])*BOHR**3
    return e[-1]*RY,p[-1]/10,v,len(fs)
def pick(c):
    a={j:out(f"{c}__{j}") for j in ("x0","x1")}; j=min(a,key=lambda k:a[k][0]); return j,a[j]
def corr(E,P,V): return E-np.mean([P*P*V/(2*b)/160.21766 for b in (21.7,32.5)])
U={r["task"]:r for r in map(json.loads,gzip.open(D+"uma.jsonl.gz","rt",encoding="utf-8"))}
def F(task,T,lo=0.5):
    q=[np.maximum(np.array(x),lo)*H for x in U[task]["freq_THz"]]; f=(lambda e:e/2) if T==0 else (lambda e:e/2+KB*T*np.log(1-np.exp(-e/(KB*T)))); s=[f(x) for x in q]
    return (sum(x.sum() for x in s)+np.mean([x[:3].sum() for x in s[1:]]))/len(s)
li2s=out("Li2S__p0"); eL=corr(*li2s[:3]) if abs(li2s[1])>0.05 else li2s[0]; print("Li2S P",li2s[1])
b=pick("beta"); eB=corr(*b[1][:3])/4; ref=eB-4*eL
# 눈금: Li7PS6 은 두 부피의 상태방정식 (B' = 4)
from scipy.optimize import brentq
j7,a7=pick("Li7"); w7=out("Li7__w0"); g=lambda v0,v:(v0/v)**(7/3)-(v0/v)**(5/3); f=lambda v0:a7[1]*g(v0,w7[2])-w7[1]*g(v0,a7[2]); v0=brentq(f,min(a7[2],w7[2])*.93,min(a7[2],w7[2])*1.02); B=w7[1]/1.5/g(v0,w7[2]) if abs(w7[1])>abs(a7[1]) else a7[1]/1.5/g(v0,a7[2]); e7=(a7[0]-9*v0*B/160.21766/8*((v0/a7[2])**(2/3)-1)**2)/4
eS=(eB-ref)/4; XE=e7-eB-2*eS
fz=lambda c,T,n:F(f"{c}/z0",T)/n
Xv={T:fz("Li7",T,4)-fz("beta",T,4)-2*fz("Li2S",T,4) for T in (0,723,823)}; KX={723:.1465,823:.1370}; sh={T:2*(KX[T]-(XE+Xv[T])) for T in KX}; print(f"X_energy {XE:.4f} · X_vib {Xv[823]:.4f} · shift {sh[723]:.4f} {sh[823]:.4f}")
h={723:-.0659,823:-.0954}; arr={"Zn":{723:(-.21,.46),823:(-.33,.43)},"Ge":{723:(.02,.47),823:(-.01,.50)}}
for m in ("Zn","Ge"):
    P,L=pick(m+"_P"),pick(m+"_Li"); D0=corr(*P[1][:3])-corr(*L[1][:3])+ref
    zP=next(t for t in U if t.startswith(m+"_P/z")); zL=next(t for t in U if t.startswith(m+"_Li/z"))
    for T in (0,723,823):
        v=F(zP,T)+fz("beta",T,4)-F(zL,T)-4*fz("Li2S",T,4); s=f"{m} T {T}: D0 {D0:+.4f} 진동 {v:+.4f}"
        if T: s+=" D* "+" … ".join(f"{D0+v+a+h[T]+sh[T]:+.4f}" for a in arr[m][T])
        print(s, "·",P[0],L[0],zP,zL)
# 무늬 (S 와 Cl 을 두 쌍 맞바꾼 셀) 마다 찾은 것 가운데 가장 낮은 UMA 에너지
low={}
for r in U.values():
    c,j=r["task"].split("/"); k={"r":0,"h":0,"x":1,"y":1,"X":2,"Y":2}.get(j[0])
    if k is None or r["state"]!="ok": continue
    low[(c,k)]=min([low.get((c,k),1e9),r["E"]]+[q["E"] for q in r.get("q",[])])
for m in ("Zn","Ge"):
    d=[low[(m+"_P",k)]-low[(m+"_Li",k)] for k in (0,1,2)]; print(m,"무늬를 바꿀 때 D 가 바뀌는 양 (UMA)",[round(x-d[0],3) for x in d],"· P 자리 셀",[round(low[(m+"_P",k)]-low[(m+"_P",0)],3) for k in (0,1,2)],"· Li 자리 셀",[round(low[(m+"_Li",k)]-low[(m+"_Li",0)],3) for k in (0,1,2)])
