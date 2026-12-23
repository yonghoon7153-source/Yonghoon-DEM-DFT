"""Pin-specific independent arithmetic, raster check and toy counterexamples.
Run from the review root. Optional argument: rebuilt fig_request.png.
No simulation. No raw trajectory inputs. Synthetic cases are not observations.
"""
import csv
from fractions import Fraction as F
import hashlib
import json
from math import sqrt
from pathlib import Path
import platform
import statistics
import sys

import numpy as np
import PIL
from PIL import Image

print("Python",platform.python_version(),"NumPy",np.__version__,"Pillow",PIL.__version__)
fig = Path("docs/reviews/mixer_d3_experiment_request_20261223")
def read(name):
    return json.loads(Path(name).read_text(encoding="utf-8"))

x = read("docs/reviews/mixer_b1_pair_return_20261122/readback.json")
y = read("docs/reviews/mixer_b2_pair_return_20261124/b2_u_c_contacts.json")
z = read("docs/data/mixer_d3_r1b3_readout_436522_20261223/out/readout.json")
assert x["initial_seed"] == y["generator_seed"] == 32452843
assert y["nominal_SE_Bo"] == [21.244]*2 and y["gamma_AM_over_gamma_SE"] == [.10,1]
assert x["bin1"] == z["bin1"] == dict(first=4418784,last=7683408,spacing=32976,count=100)
assert len(range(4418784,7683408+1,32976)) == 100
assert y["bins"] == "index 134..233 inclusive (100 native frames)"
assert z["pair"] == "R1_B3"
for a,gamma in zip("UC", [.1,1]):
    c = z["arms"][a]["cell"]
    assert (c["bo_code"],c["rho_uncoated"],c["gamma_AM_over_SE"],c["gamma_wall_over_SE"],
            c["seed"],c["revolutions"]) == (212.44,.1,gamma,.00256,32452843,2)
    assert x["arms"][a]["technical"]["case"] == "PRECAL_R1_B1_"+a
    assert x["arms"][a]["phase_counts"]["3"] == 99158
    print(a,"B3 Bo, gamma, wall, revs",c["bo_code"],gamma,c["gamma_wall_over_SE"],c["revolutions"])
n0 = Path("docs/reviews/nonrint_go_returns_20261120/n0/observation_receipt.json")
assert hashlib.sha256(n0.read_bytes()).hexdigest() == z["n0"]["sha256"]
print("paired records: bin 1, 100 frames. N0 source hash OK")
B = ["0.21244","21.244","212.44"]
print("registered B, B/6.75",[(v,float(v)/6.75) for v in B])
keys = ("se_attached_any_frac","se_frac_in_clusters")
rows = []
effects = {}
def interval(record, middle="bin1_mean", lo="bin1_mean_lo", hi="bin1_mean_hi"):
    assert 0 <= record[lo] <= record[middle] <= record[hi] <= 1
    return [record[q]*100 for q in (middle,lo,hi)]

for key in keys:
    obs = z["indicators"]["main"][key]
    print(key,"U / C / N0 percent, difference and coordinate range (pp)")
    for j,b in enumerate(B):
        u,c = [[interval(x["arms"][a]["contact"][key]),
                interval(y["metrics"][key]["B2_"+a],"mean",
                         "coordinate_precision_lo_mean","coordinate_precision_hi_mean"),
                interval(obs[a])][j] for a in "UC"]
        vals = [u[0],c[0],100*obs["N0"]["bin1_mean"]]
        counts = [p*99158 for p in vals]  # percent of SE times 100 frames
        assert all(abs(round(n)-n)<1e-5 for n in counts)
        delta,lo,hi = c[0]-u[0],c[1]-u[2],c[2]-u[1]
        print(b,*(f"{v:.7f}" for v in vals+[delta,lo,hi]))
        if j == 0:
            assert lo < 0 < hi
        if j == 1:
            effects[key] = delta
        rows.append([key,b]+[f"{v:.4f}" for v in vals])
with (fig/"fig_request.csv").open(encoding="utf-8",newline="") as fd:
    header,*table = csv.reader(fd)
assert rows == table
print("CSV matched: 6 IDs, 6 registered levels, 18 values")
print("B3 labels",*[f"{float(v):.1f}" for t in (2,5) for v in rows[t][2:4]])
print("B3 overlap lower bound per arm (percent), from source means")
for a in "UC":
    joint = 100*(sum(z["indicators"]["main"][k][a]["bin1_mean"] for k in keys)-1)
    print(a,joint)
    assert joint > 0

def bands(d):
    mu = statistics.mean(d)
    s = statistics.stdev(d)
    h = s*4.30265/sqrt(3)
    return float(mu),s,float(mu)-h,float(mu)+h

print("Separate B2 three paired seeds, README section 3 line 47, mean/sd/lo/hi (pp)")
triples = [[F(2333,57650),F(409637,9915800),F(83989,1983160)],
           [-F(88813,4957900),-F(33419,1983160),-F(44167,2478950)]]
record = Path("docs/data/mixer_b2_readout_400600_20261209/README.md").read_text(encoding="utf-8").splitlines()[46]
for t in triples:
    for v in t:
        assert str(v).replace("-","−") in record
out = []
for k,t in zip(keys,triples):
    a = bands([100*v for v in t])
    print(k,*[f"{v:.7f}" for v in a],"vs plot",effects[k])
    out.append(a)
assert [[f"{v:.3f}" for v in a] for a in out] == [
    ["4.138","0.094","3.903","4.372"],["-1.753","0.059","-1.899","-1.607"]]
print("registered gates for contact, cluster:",out[0][2]>=2,out[1][3]<=-2)

def groups(idx):
    return np.split(idx, np.flatnonzero(np.diff(idx)>1)+1)
def check_plot(source):
    rgb = np.array(Image.open(source).convert("RGB"))
    print("raster",rgb.shape)
    assert rgb.shape == (831,2078,3)
    for j,(axis_x,top,limit) in enumerate([(169,25,1005),(1218,100,2050)]):
        ticks = groups(np.flatnonzero((rgb[140:700,axis_x]==25).all(-1))+140)
        assert len(ticks) == (6,5)[j]
        t,base = ticks[0].mean(),ticks[-1].mean()
        col0 = axis_x+25
        crop = rgb[130:670,col0:limit]
        bars = []
        for col,color in enumerate(((37,125,224),(244,114,48))):
            m = (crop==color).all(-1)
            runs = groups(np.flatnonzero(m.sum(0)>30))
            assert len(runs)==3
            for i,g in enumerate(runs):
                ypix = int(np.flatnonzero(m[:,g].sum(1)>30)[0]+130)
                bars.append((int(g[0]+col0),ypix,float(rows[3*j+i][2+col])))
        bars.sort()
        assert [v for _,_,v in bars] == [float(v) for row in rows[3*j:3*j+3] for v in row[2:4]]
        gray = np.flatnonzero((crop==102).all(-1).sum(1)>100)+130
        observed = [y for _,y,_ in bars]+[float(gray.mean())]
        want = [v for _,_,v in bars]+[float(rows[3*j][4])]
        errs = [abs(y-(base-(base-t)*v/top)) for v,y in zip(want,observed)]
        print(keys[j],"axis",float(t),float(base),"bar tops + N0",observed,
              "max deviation in pixels",round(float(max(errs)),5))
        assert all(e<2 for e in errs)
print("original")
check_plot(fig/"fig_request.png")
if len(sys.argv)>1:
    print("re-render")
    check_plot(Path(sys.argv[1]))

print("Synthetic tests only, not experimental or simulation data")
print("mean-only strict rule vs registered interval rule")
for a in ([1,3,5],[-1,-3,-5],[2,2,2],[-2,-2,-2]):
    mu,sd,lo,hi = bands(a)
    print(a,"mean",mu,"CI",lo,hi,"strict",abs(mu)>2,
          "interval",lo>=2 if mu>0 else hi<=-2)
print("A: distinct parameters but identical observables")
def pair(b,m,w):
    return (1+b/10+m/5, b/5+m/5+2*w/5)
def toy(values):
    return pair(*(F(s,10) for s in values))
assert toy((2,5,3)) == toy((6,3,2))
print("H, tan(theta)",*[float(v) for v in toy((2,5,3))])
print("A: fixed nuisance, finite grid, measured 1.14 / 34, synthetic widths 0.01 / 1")
def feasible(b):
    return abs(110+2*b-114)<=1 and abs(30+2*b-34)<=1
print("b:1,3, omitted b:2",*[feasible(v) for v in (1,3,2)])
print("B: ideal JKR geometry. size, k, q at tie, gamma ratio at tie, raw U, raw C, raw at q=.60")
for size in (9,4):
    k = 2*size/(1+size)
    print(size,k,1/k,1/k**2,k*sqrt(.1),k,k*.6)
assert 1/1.8 < .56 < 1.8*sqrt(.1) < 1
print("B: roughness multiplier toy U,C",sqrt(.1)*1,1*.2)
print("B: same uncoated q, distinct increments",[(a,b,b-a) for a,b in ((.6,.6),(.6,1.))])
