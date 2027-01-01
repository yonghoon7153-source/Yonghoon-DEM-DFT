"""S 와 Cl 을 바꾼 셀에서 무엇이 달라지나 — 찾은 것 가운데 가장 낮은 구조에서 금속의 이웃을 센다.
  python3 neighbours.py <저장소의 자리>      (읽기만 한다)
S(free) = P 에 안 붙은 S. Ge 나 Zn 이 P 자리에 있으면 그 금속에 붙은 S 넷도 P 에는 안 붙어 있어서 S(free) 로 찍힌다."""
import sys,os,shutil,tempfile,json,numpy as np
sys.dont_write_bytecode=True; B=os.path.join(os.path.abspath(sys.argv[1]),""); sys.path.insert(0,B+"tools/doping"); sys.path.insert(0,B+"tools/lib")
import metal_site as M
T=tempfile.mkdtemp(); R=os.path.join(T,"run"); M.unpack(B+"db/raw/cascade_metal_site_2026_12_29/gabia_0101_132448",B+"db/inputs/cascade_metal_site_2026_12_29",R); run,inp=M.load_run(R); shutil.rmtree(T)
cell=np.asarray(inp["cells"]["cell"],float); L=cell[0,0]
def near(s,m,cut=3.3):
    sym,x=s["sym"],np.asarray(s["pos"],float); i=sym.index(m); d=x-x[i]; d-=np.round(d/L)*L; r=np.linalg.norm(d,axis=1)
    # 자유 S 와 PS4 의 S 를 가른다 — P 에서 2.4 Å 안이면 PS4
    P=[k for k,e in enumerate(sym) if e=="P"]; out=[]
    for k in np.argsort(r)[1:14]:
        if r[k]>cut or sym[k] in ("Li",): continue
        e=sym[k]
        if e=="S":
            q=x[P]-x[k]; q-=np.round(q/L)*L; e="S(PS4)" if np.linalg.norm(q,axis=1).min()<2.45 else "S(free)"
        out.append(f"{e} {r[k]:.2f}")
    return out
for m in ("Zn","Ge"):
    n=run.search(M.pair(m))[1]; print("==",m,"swap dD",[round(x,3) for x in M.swap_dD(run,m)])
    base={}
    for c in M.pair(m):
        for lab,k in (("처음 무늬","rh"),("무늬 2","xy"),("무늬 3","XY")):
            p=run.pool(c,n,k); e,_,name=p[0]; s=run.struct(name); base.setdefault(c,e)
            print(f"  {c:<6} {lab:<6} {name:<9} E−E(처음) {e-base[c]:+.3f} · 둘째와의 차 {p[1][0]-e:.3f} · 이웃 {near(s,m)}")
for c in ("Zn_P","Zn_Li","Ge_P","Ge_Li"):
    f=run.final(c); print("DFT",c,"src",f["src"],near(f if "sym" in f else dict(sym=run.uma[f"{c}/v{f['src']}"]["sym"],pos=f["pos"]),c.split("_")[0]))
    print("   DFT 이완 둘:",[(j,round(run.dft[j]["E"]-f["E"],4)) for j in run.dft if j.startswith(c+"/x")])
