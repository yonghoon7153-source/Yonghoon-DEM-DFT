"""Rebuild B exclusively from the 14 raw summaries. No missing-data substitution."""
from pathlib import Path
import sys
import math
import numpy as np
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
import json
from scipy.stats import t
home=ROOT/"docs/data/suyoung_3d_stage4_20261231/areas"
raw=json.loads((home/"areas_read.json").read_text(encoding="utf8"))
assert len(raw)==14
cols="cov% AM_SE SE_SE AM_AM fz fx fy AM_z xyz_mean inside".split()
lines=(home/"README.md").read_text(encoding="utf8").splitlines()
table=[s.replace("*","").split("|")[2:-1] for s in lines if s.startswith("| s")]
v={}
print("per-arm, no boundary resistance; columns",*cols)
seen=0
bad=[]
for (k,row),cells in zip(raw.items(),table,strict=True):
    a=row["area_um2"]
    x=[100*row["coverage"],a["AM-SE"],a["SE-SE"],a["AM-AM"]]
    if row["flow"] is None:
        assert "읽지 못함" in cells[4]
        x.extend([np.nan]*6)
    else:
        ion,am=[next(a for a in row["flow"][phase] if not a["boundary_um"]) for phase in ("SE","AM")]
        x.extend([ion["f_z"],ion["f_x"],ion["f_y"],am["f_z"],(ion["f_z"]+ion["f_x"]+ion["f_y"])/3,ion["f_z_inside"]])
    v[k]=np.array(x)
    print(k,*(f"{a:.7f}" for a in x))
    printed=" · ".join(cells).split(" · ")
    for j,a in enumerate(x[:8]):
        if np.isfinite(a):
            seen+=1
            places=[1,0,0,1,4,4,4,3][j]
            if f"{a:.{places}f}"!=printed[j].strip():bad.append((k,cols[j],printed[j].strip(),f"{a:.{places}f}"))
print("shown finite fields, deviations",seen,bad)
print("missing flow:",[k for k,row in raw.items() if row["flow"] is None])
def show(label,x):
    print(label,*(f"{q:.5f}" for q in x))
def grid(seed,cells=8,off=""):
    return v[f"s{seed}_c{cells}"+off]
for seed in (101,202):
    a,b=grid(seed),grid(seed,12)
    show(str(seed)+" 8->12 %",100*(b/a-1))
    print("  AM-AM 8 excess over 12 %",100*(a[3]/b[3]-1),"14 vs 12 %",100*(grid(seed,14)[3]/b[3]-1))
    show(str(seed)+" 12->14 %",100*(grid(seed,14)/b-1))
    show(str(seed)+" 8->14 %",100*(grid(seed,14)/a-1))
for condition in ["_mu00","_am025","_slow"]:
    show("s202 "+condition+"/base ratio",grid(202,8,condition)/grid(202))
for cells,shifts in [(8,["","_x","_y","_xy"]),(12,["","_xy"])]:
    z=np.array([grid(202,cells,offset) for offset in shifts])
    show(f"{cells} mean",z.mean(0))
    for ddof in (0,1):show(f"  cv% ddof={ddof}",z.std(0,ddof=ddof)/z.mean(0)*100)
    show("  spread max/min %",100*(z.max(0)/z.min(0)-1))
    if cells==8:
        z8=z
        print("  coverage range pp",np.ptp(z[:,0]))
matched=z8[[0,3]]
show("all origins (12 two / 8 four) %",100*(z.mean(0)/z8.mean(0)-1))
show("matched (two/two) %",100*(z.mean(0)/matched.mean(0)-1))
show("matched xy %",100*(z[1]/matched[1]-1))
for shift in ["","_xy"]:
    print("  matched fz delta %",shift or "zero",100*(grid(202,12,shift)[4]/grid(202,8,shift)[4]-1))
print("matched fz 8to12 ratio over all possible 2-out-of-4 averages (unpaired descriptive sensitivity)")
import itertools
print([float(round(100*(z[:,4].mean()/np.mean(pair)-1),3)) for pair in itertools.combinations(z8[:,4],2)])
def n_for(cv):
    return next(n for n in range(2,400) if t.ppf(.975,n-1)*cv/math.sqrt(n)<=.10)
V=math.pi/6*(16*6**3+2555)
print("101 / 202 f_z; 202 / 101 SE-SE; SE volume ratio implicit in tortuosity; nominal porosity based on initial balls only")
for c,s in [(8,""),(8,"_xy"),(12,""),(14,"")]:
    a,b=grid(101,c,s),grid(202,c,s)
    phi=np.array([1-V/(raw[f"s{k}_c{c}"+s]["height_um"]*400) for k in (101,202)])
    print(c,s or "zero","fz",a[4]/b[4],"area",b[2]/a[2],"nominal void pp",*(phi*100),"delta",100*(phi[0]-phi[1]))
    if np.isfinite(a[4]):
        pair=np.array([a[4],b[4]])
        cv=pair.std(ddof=1)/pair.mean()
        print("    CV (two seeds) = %.7f N95 = %d N_rse = %d, width95 for N=8 %.7f" %
              (cv,n_for(cv),math.ceil((cv/.10)**2),t.ppf(.975,7)*cv/math.sqrt(8)))
        print("    inferred SE fractions",*[raw[f"s{k}_c{c}"+s]["flow"]["SE"][0]["tortuosity_z"]*g[4] for g,k in zip([a,b],[101,202])])
for cv in (.12,.15,.20,.25,.30):
    print("planning CV",cv,"N for t95 half-width 10%",n_for(cv))
# Compare paired shifts only, not two independent random beds.
print("paired contrasts, printed values before rounding")
print("matched 12-8 pp",z[:,0]-matched[:,0],"area rel %",100*(z[:,2]/matched[:,2]-1))

print("porosity (100 times 1 minus the implied solid fraction from the TWO phases); this is not interior porosity")
for cells,sh in [(8,"_xy"),(12,"")]:
    def porous(k):
        row=raw[f"s{k}_c{cells}"+sh]
        return 100*(1-sum(q[0]["f_z"]*q[0]["tortuosity_z"] for q in row["flow"].values()))
    print(cells,sh or "zero",porous(101),porous(202),"delta pp",porous(101)-porous(202))
print("s202 8 range % from mean, ddof1 stdev % and simple spread max/min")
for i in (0,2,4,8):
    q=z8[:,i]
    print(cols[i],100*(q.min()/q.mean()-1),100*(q.max()/q.mean()-1),100*q.std(ddof=1)/q.mean(),100*(q.max()/q.min()-1))
print("matching the displayed precision, not the source: ratios from 1dp,4dp")
print("cov101",100*(round(grid(101,12)[0],1)/round(grid(101)[0],1)-1),
      "fz202",100*(round(grid(202,12)[4],4)/round(grid(202)[4],4)-1))
print("s202 fz exact",*(grid(202,n)[4] for n in (8,12,14)))
print("SE area percent changes 8->12->14 relative to 8")
for seed in (101,202):
    print(seed,*[100*(grid(seed,n)[2]/grid(seed)[2]-1) for n in [12,14]])
print("s202 z alternatives controls versus grid shift")
for n in (8,12):
    print(n,"relative xy to base",100*(grid(202,n,"_xy")[4]/grid(202,n)[4]-1))
