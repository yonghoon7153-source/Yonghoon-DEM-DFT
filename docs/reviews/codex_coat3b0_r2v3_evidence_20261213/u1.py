"""U1. Replay the prior synthetic probes, then apply an independent v3.2 reference.
Run with the replayed tree as the first argument. No arm stepping or file mutation there.
"""
import contextlib, hashlib, io, itertools, json, math, numbers, runpy, subprocess, sys
from pathlib import Path
from unittest.mock import patch
import numpy as np
root=Path(sys.argv[1]).resolve()
rel="docs/reviews/coating_stage3b0_r2_prereg_draft_20261213.md"
ev=root/"docs/reviews/codex_coat3b0_r2v2_evidence_20261213"
sha=lambda data:hashlib.sha256(data).hexdigest()
s=(root/rel).read_text(encoding="utf8")
def require(body,*parts):
    for p in parts:assert p in body,p
assert "len(set(" not in s
require(s,"v3.2","n_pos=0, n_dir=0, L_c_jn_corrected=0.0","node[fm_d]","L1686","kp_cur","ke_apic_release_start_per_disk",
    "SHA-256 핀 일치를 검증","L_c_jn_per_disk_raw","n_pos_am_nodes_dwell_end_per_disk","n_distinct_am_dir_dwell_end_per_disk",
    "L_c_jn_corrected_total > 0.0","n_pinched_dwell_end >= 1","Lambda_theta_pinched_el","Lambda_jn_pinched_el")
a=s.split("### 2-3.")[1].split("## 3.")[0]
require(a,"isinstance(g, int) and not isinstance(g, bool) and g > 0 and g % 50 == 0","(g // 2, (11 * g) // 50)",
    "J_k >= 0.0","J_k > 0.0","0 <= i_k <= g","0 <= j_k <= g","|x_k * g − i_k| <= 1e-9","|y_k * g − j_k| <= 1e-9",
    "divmod(int(node_id), g + 1)","math.gcd(abs(u_k), abs(v_k))","d_k == 0","ValueError","TECH_HOLD","(u_k // d_k, v_k // d_k)",
    "J_group[key] = math.fsum","keys = sorted(J_group.keys())","n_dir_d = len(keys)","n_dir_d < 2","L_c_jn_corrected_per_disk[d] = 0.0",
    "n_dir_d ≥ 2","φ_m = math.atan2(p_m, q_m)","keys[0]","math.atan2(math.sin(φ_m − φ_0), math.cos(φ_m − φ_0))",
    "math.sqrt(max(0.0, 12.0 · var_s))","n_distinct_am_dir_dwell_end_per_disk[d] >= 2 and L_c_jn_corrected_per_disk[d] > 0.0")
require(s.split("## 4.")[1],"T_3B0R2_2","(187,103)","(250,138)","(224,208)","(151,66),(149,66)","u_el_pinched = 1e-6")
code=(root/"scripts/coating_mpm_stage3b.py").read_text(encoding="utf8").splitlines()
points={1213:"ke_release_start = kp_cur",1226:"for ph_step in range(1, n_ph + 1)",1331:"node = key % nn",
    1332:"np.divmod(node, g + 1)",1364:"pilot.project_top_blade_unilateral",1388:"v = np.einsum",1541:'pname == "DWELL"',
    1549:"if ph_step == n_ph",1552:"fm_d = grid_disk_orig == d_orig",1553:"jn_d = jn_tot_step[fm_d]",
    1554:"if np.any(jn_d > 0.0)",1555:"cm.compute_lc_jn(xy[fm_d], jn_d",1686:"cm.compute_lc_jn(nxy, njs"}
for n,token in points.items():assert token in code[n-1],(n,code[n-1])

# The old script tests its old draft too. Supply that single document from its pinned tree.
oldpin="f7576820aa7cd7500b19a2ac81584aaa5a46b53c"
prior=subprocess.check_output(["git","-c","safe.directory="+root.as_posix(),"-C",str(root),"show",oldpin+":"+rel]).decode()
orig_read=Path.read_text
def read_v31(p,*args,**kw):
    return prior if p==root/rel else orig_read(p,*args,**kw)
buf=io.StringIO()
assert sha((ev/"v1.py").read_bytes())=="afe6c97d309db101f712809e6c88747eb3e67e69ca371858e0671a598720b55d"
with patch.object(Path,"read_text",read_v31),contextlib.redirect_stdout(buf):
    old=runpy.run_path(str(ev/"v1.py"),run_name="__main__")
raw=buf.getvalue().encode()
ref=json.loads(raw)
match=raw==(ev/"v1.json").read_bytes()
assert ref["wrapper_pairs_equal"] and ref["equal_pressure_C_only"]=={"draft":True,"integer":False}
b=old["b"]
R=b.cm.R_AM
assert R==.18
# Algebraic cross-check of the kinetic-energy split at the observer, no solver step.
vol=np.array([.25,.5,.25])
vel=np.array([[.5,.125],[-.125,.25],[.75,.125]])
aff=np.arange(12,dtype=float).reshape(3,2,2)/8
disks=np.array([0,1,0])
K=b.cm.apic_ke(vol,vel,aff,1/300)
parts=[b.cm.apic_ke(vol[disks==d],vel[disks==d],aff[disks==d],1/300) for d in range(7)]
assert math.isclose(K,math.fsum(parts),rel_tol=1e-15)
def need(v):
    if not v:raise ValueError("invalid sample")
def grid_node(g,x,y,node):
    i,j=round(x*g),round(y*g)
    need(0<=i<=g and 0<=j<=g and max(abs(x*g-i),abs(y*g-j))<=1e-9)
    if node is not None:
        need(isinstance(node,numbers.Integral) and not isinstance(node,bool) and divmod(int(node),g+1)==(i,j))
    u,v=i-g//2,j-11*g//50
    d=math.gcd(abs(u),abs(v))
    need(d!=0)
    return u//d,v//d
def support(g,samples):
    need(type(g) is int and g>0 and g%50==0)
    groups={}
    for x,y,w,node in samples:
        need(all(isinstance(t,numbers.Real) and not isinstance(t,bool) and math.isfinite(t) for t in (x,y,w)) and w>=0)
        if w>0:groups.setdefault(grid_node(g,x,y,node),[]).append(w)
    keys=sorted(groups)
    weights=[math.fsum(groups[k]) for k in keys]
    width=0.
    if len(keys)>=2:
        phi=[math.atan2(*k) for k in keys]
        arc=[R*math.atan2(math.sin(x-phi[0]),math.cos(x-phi[0])) for x in phi]
        total=math.fsum(weights)
        mean=math.fsum(w*y for w,y in zip(weights,arc))/total
        var=math.fsum(w*(y-mean)**2 for w,y in zip(weights,arc))/total
        width=math.sqrt(max(0.,12*var))
    return dict(n_pos=sum(map(len,groups.values())),keys=keys,weights=weights,n_dir=len(keys),width=width)
def samples(g,ij,j):
    return [(x/g,y/g,w,x*(g+1)+y) for (x,y),w in zip(ij,j)]
empty=support(300,[])
def arm(q,other=empty,U=(3e-6,1e-6),W=7.2e-6):
    rows=[q,other]+[empty]*5
    ids=[i for i,t in enumerate(rows) if t["n_dir"]>=2 and t["width"]>0]
    u=math.fsum(U[i] for i in ids)
    length=math.fsum(t["width"] for t in rows)
    # Keep the prior synthetic whole-cluster theta numerator fixed.
    theta=ref["positive_control"]["draft_width"]
    return dict(ids=ids,n_pinched=len(ids),corrected=length,u_el_pinched=u,
        Lambda_jn=W*length/u if u>0 else None,Lambda_theta=W*theta/u if u>0 else None)
def isolated_C(one):
    # All pressure windows are unity, with zero time-pair differences and finite impulse.
    return b.cm.evaluate_gc_ladder_posthoc(1.,1.,1.)["pass"] and all(
        a["corrected"]>0 and a["n_pinched"]>=1 for a in [one]+[arm(valid)]*6)
def replay(x):
    g=x["grid"]
    rows=samples(g,x["nodes"],x["J"])
    out=support(g,rows)
    assert out==support(g,rows[::-1]) and out["width"]==x["integer_width"]
    return out
valid=replay(ref["positive_control"])
assert valid["n_dir"]==2 and valid["width"]>0 and isolated_C(arm(valid))
assert math.isclose(valid["width"],math.sqrt(3)*R*math.atan2(53,53**2+2),rel_tol=1e-14)
opp=support(300,samples(300,[(151,66),(149,66)],[1.,1.]))
assert opp["keys"]==[(-1,0),(1,0)] and math.isclose(opp["width"],math.sqrt(3)*R*math.pi)
neg=[]
for kind,xs in [("singleton",ref["old_single"]),("axis",[ref["axial"]]),("diagonal",ref["diagonal"])]:
    for x in xs:
        q=replay(x)
        only,mixed=arm(q),arm(q,valid)
        assert q["n_dir"]==1 and q["width"]==0 and only["n_pinched"]==0 and not isolated_C(only)
        assert mixed["ids"]==[1] and mixed["u_el_pinched"]==1e-6 and isolated_C(mixed)
        assert mixed["Lambda_theta"]==4*ref["cases"]["diagonal_and_real"]["draft"]["Lambda_theta"]
        neg.append(dict(kind=kind,g=x["grid"],nodes=x["nodes"],raw=x["raw"],v31=x["draft_width"],v32=q,
                        n_pinched=only["n_pinched"],C=isolated_C(only),mixed=mixed))
assert [p["v32"]["keys"] for p in neg[-3:]]==[[(1,1)],[(1,1)],[(-1,1)]]
assert arm(valid,W=0)["Lambda_jn"]==0 and arm(valid,U=(0,0))["Lambda_jn"] is None
assert arm(empty)["Lambda_theta"] is None and support(300,[(.5,.22,0.,None)])==empty
rows=samples(300,[(187,103),(188,104),(189,105),(149,66),(151,66),(149,65)],[1.,2**-53,2**-53,2.,3.,0.])
refp=support(300,rows)
pcount=sum(1 for perm in itertools.permutations(rows) if support(300,perm)==refp)
assert pcount==720 and refp["weights"][refp["keys"].index((1,1))]==math.nextafter(1.,2.)
bad=dict(center=(300,[(.5,.22,1.,None)]),off_grid=(300,[(.5,.4+2e-9/300,1.,None)]),
         outside=(300,[(-1/300,.4,1.,None)]),node_mismatch=(300,[(.5,.4,1.,150*301+119)]),
         negative_J=(300,[(.5,.4,-1e-30,None)]),nan_J=(300,[(.5,.4,math.nan,None)]),
         inf_J=(300,[(.5,.4,math.inf,None)]),inf_x=(300,[(math.inf,.4,1.,None)]))
bad.update({str(g):(g,[]) for g in [0,-50,301,300.,True]})
for key,args in bad.items():
    try:support(*args)
    except ValueError:continue
    raise AssertionError(key)
# Check the exact projection encoding over all registered nodes. No time integration.
sweep={}
for cells,g in zip((12,18,24,36),(200,300,400,600)):
    actual=b.cm.grid_of(cells)
    assert type(actual) is int and g==actual
    center=g//2,11*g//50
    rays=set()
    for index in range((g+1)**2):
        i,j=divmod(index,g+1)
        if (i,j)==center:continue
        p,q=grid_node(g,i/g,j/g,index)
        u,v=i-center[0],j-center[1]
        assert math.gcd(p,q)==1 and u*q==v*p and u*p+v*q>0
        rays.add((p,q))
    assert len({math.atan2(*k) for k in rays})==len(rays)
    sweep[g]=dict(cells=cells,center=center,noncentral_nodes=(g+1)**2-1,unique_rays=len(rays))
record=dict(scope="v3.2 reference, no production run",prior_v1_bytes_equal=match,prior_v1_sha256=sha(raw),
    draft_sha256=sha(s.encode()),observer_lines=points,wrapper_pairs_identical=ref["wrapper_pairs_equal"],
    apic_synthetic=dict(K=K,per_disk=parts,sum=math.fsum(parts)),cases=neg,two=valid,opposite=opp,
    distinct_group_permutation_checks=pcount,rejections=list(bad),sweep=sweep)
Path("u1.json").write_bytes((json.dumps(record,indent=2,allow_nan=False)+"\n").encode())
print(match,[(row["g"],row["v31"],row["v32"]["keys"]) for row in neg],sweep)
