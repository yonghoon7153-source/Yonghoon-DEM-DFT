# NWChem 과 ORCA 의 총에너지를 항별로 가른다 — 같은 구조 · B3LYP/def2-TZVPP · SMD 물
import glob,json,os,re
T=os.path.dirname(os.path.abspath(__file__)); R=os.path.join(os.path.dirname(T),'zn_binder_cluster_2026_12_23/hit2_1223_190905'); H=27.211386245988
SP=('zn_w5_pr_mono','h2o','zn_w6','propionate'); C={'zn_w5_pr_mono':1,'h2o':1,'zn_w6':-1,'propionate':-1}
f=lambda r,t: [float(x) for x in re.findall(r,t)]
def nw(s):
    t=open(f'{T}/{s}.out',errors='replace').read()
    tot=f(r'Total DFT energy\s*=\s*(-?\d+\.\d+)',t); el=f(r'polarization energy contribution[^=]*=\s*(-?\d+\.\d+)',t); cds=f(r'G\(SMD-CDS\) energy contribution\s*=\s*(-?\d+\.\d+)',t); g=f(r'internal energy in gas[^=]*=\s*(-?\d+\.\d+)',t)
    assert len(tot)==1 and len(el)==1 and len(cds)==1 and 'Total times' in t; return {'total':tot[0],'el':el[0],'cds':cds[0],'gas':g[0]}
def orca(s):
    p=[x for x in glob.glob(f'{R}/**/{s}_b3g_smd*.out',recursive=True)]; assert len(p)==1,p; t=open(p[0],errors='replace').read()
    e=f(r'FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)',t)[-1]; el=f(r'CPCM Dielectric\s*:\s*(-?\d+\.\d+)',t)[-1]; cds=f(r'SMD CDS \(Gcds\)\s*:\s*(-?\d+\.\d+)',t)[-1]; return {'total':e,'el':el,'cds':cds}
A={s:nw(s) for s in SP}; B={s:orca(s) for s in SP}
row=lambda d: {'total':d['total'],'el':d['el'],'cds':d['cds'],'mol':d['total']-d['el']-d['cds']}
A={s:row(v) for s,v in A.items()}; B={s:row(v) for s,v in B.items()}
print('NWChem − ORCA (eV)      합계     용매 정전기   분자 안   비정전 (CDS)')
for s in SP: print(f"{s:16s} "+'  '.join(f"{(A[s][k]-B[s][k])*H:+9.3f}" for k in ('total','el','mol','cds')))
for nm,D in (('ORCA',B),('NWChem',A)): print(f"교환 ΔE {nm:7s}   "+'  '.join(f"{sum(C[s]*D[s][k] for s in SP)*H:+9.3f}" for k in ('total','el','mol','cds')))
json.dump({'NWChem_Eh':A,'ORCA_Eh':B,'dE_eV':{nm:{k:sum(C[s]*D[s][k] for s in SP)*H for k in ('total','el','mol','cds')} for nm,D in (('ORCA',B),('NWChem',A))}},open(f'{T}/split.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
