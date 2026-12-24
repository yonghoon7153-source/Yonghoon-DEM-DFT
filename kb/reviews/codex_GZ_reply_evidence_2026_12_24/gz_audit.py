"""GZ: independent geometry and dimensionless examples. No energy calculation."""
from pathlib import Path
from collections import Counter
import json, math
import numpy as np
root = Path(__file__).resolve().parent
obj = json.loads((root/'db/inputs/dem_req03_gb_sep_2026_12_07/source/010_0.25.json').read_text(encoding="utf-8"))["relaxed_structures"]
M = np.array(obj['lattice']['matrix'])
r = np.array([a['xyz'] for a in obj['sites']])
el = np.array([a['species'][0]['element'] for a in obj['sites']])
c = M[2,2]
a, b = M[:2,:2]
T = np.array([b,a+b])
Tinv = np.linalg.inv(T)
t,u = np.linalg.norm(T,axis=1)
A = abs(np.linalg.det(T))
N = len(el)
assert N==156 and np.allclose(M[2,:2],0) and np.allclose(M[:2,2],0)
assert math.isclose(A,abs(np.linalg.det(M[:2,:2])))
z=r[:,2]
top=z>c-8
bot=z<8
mask=top|bot
out={}
out['structure']={'atoms':N,'normal_A':c,'t1_A':t,'t2_A':u,'area_A2':float(A),
                  'angle_deg':math.degrees(math.acos(T[0]@T[1]/(t*u))),
                  'fixed_id_mask':dict(Counter(el[mask])),
                  'if_recomputed_from_top_and_bottom_raw_z_at_e':{str(e):int(((z>c+e-8)|bot).sum()) for e in [-.25,0,.25,1,10]}}
assert dict(Counter(el[mask]))==dict(Li=28,P=4,S=22,Cl=4)

# Original reference atom IDs, full Cartesian and three-dimensional periodic images.
links=[]
for p in np.flatnonzero(el=='P'):
    for s in np.flatnonzero(el=='S'):
        v=r[p]-r[s]
        w=v@np.linalg.inv(M)
        residual=w-np.rint(w)
        images=(np.array(h)-1 for h in np.ndindex(3,3,3))
        dist,shift=min((float(np.linalg.norm((residual-h)@M)),tuple(np.rint(w).astype(int)+h)) for h in images)
        if dist<2.4:
            links.append((int(p),int(s),round(dist,5),int(shift[2])))
assert len(links)==48 and set(Counter(x[0] for x in links).values())=={4}
out['PS_screen_2.4A_only']={'bonds':len(links),'cross_period_in_c':sum(zs!=0 for p,s,d,zs in links),
    'cut_by_mask_P_S_zero_based_dist_cshift':[x for x in links if mask[x[0]]!=mask[x[1]]]}
# Independent of the production script: enumerate possible close pairs by signed z gap
# from *all* cross-edge pairs. Fold in the reduced basis, search the 3x3 surrounding translations.
ii,jj=np.where(z[:,None]-z[None,:]>c-4.5)
dz=c+z[jj]-z[ii]
xy=(r[jj,:2]-r[ii,:2])@Tinv
an=np.isin(el[ii],['S','Cl']) & np.isin(el[jj],['S','Cl'])
def grid(n,m,ofs=(0,0)):
    return (np.indices((n,m)).reshape(2,-1).T+ofs)/np.array([n,m])
def planar(uv):
    d=uv[:,None,:]+xy[None,:,:]
    d-=np.rint(d)
    best=np.full(d.shape[:2],np.inf)
    for dx in (-1,0,1):
        for dy in (-1,0,1):
            tmp=(d+[dx,dy])@T
            np.minimum(best,(tmp**2).sum(axis=-1),out=best)
    return best
def gaps(rr):
    diff=3.4**2-rr[:,an]
    return np.maximum(-.5,np.where(diff>0,np.sqrt(np.maximum(0,diff))-dz[an],-np.inf).max(axis=1))
def near(rr,e):
    return np.sqrt((rr+(dz+e)**2).min(axis=1))
def proxy(g):
    return np.exp(-np.maximum(g,0))
for n,m in [(12,17),(6,9),(4,6),(48,68)]:
    uv=grid(n,m)
    rr=planar(uv)
    gap=gaps(rr)
    row={'raw_clearance_A_origin_p50_p90_max':[float(gap[0]),float(np.median(gap)),float(np.percentile(gap,90)),float(gap.max())],
         'proxy_mean_zero_origin':float(proxy(gap).mean()),
         'overlap_counts_at_e_A':{str(e):int((near(rr,e)<1.5).sum()) for e in [-.25,0,.25,.5,.75,1.]}}
    if n==12:
        assert row['overlap_counts_at_e_A']['0']==38 and row['overlap_counts_at_e_A']['1.0']==0
        assert round(float(np.percentile(gap,90)),2)==1.78
    if n==6:
        row['ij_1_3_contact_A']={str(e):float(near(rr,e)[m+3]) for e in [.5,.75,1.]}
        far=np.min([np.linalg.norm((uv-np.rint(uv)-[i,j])@T,axis=1) for i in [-1,0,1] for j in [-1,0,1]],axis=0)
        row['furthest_grid_torus_ij']=[list(map(int,divmod(int(k),m))) for k in np.flatnonzero(np.isclose(far,far.max()))]
    out[f"grid{n}x{m}"]=row
ref=out['grid48x68']['proxy_mean_zero_origin']
for n,m in [(6,9),(4,6),(12,17)]:
    row=out[f'grid{n}x{m}']
    row['zero_origin_proxy_minus_48x68']=row['proxy_mean_zero_origin']-ref
    row['half_step_in_both_proxy_minus_48x68']=float(proxy(gaps(planar(grid(n,m,(.5,.5))))).mean()-ref)
# Exact disk image for a pure rigid twist. No elastic model.
# For a reduced, acute basis, Voronoi cells tile by circumcenters
# of the triangles [0,b,a+b]. For radii below the circumradius,
# six caps have disjoint interiors. The area ratio of the disk *before*
# removing overlaps already upper-bounds coverage.
assert 0<T[0]@T[1]<(t*t)/2 and t<u
R=2500.
cover=t*u*np.linalg.norm(a)/(2*A)
def radius(angle):
    return 2*R*math.sin(math.radians(angle)/2)
def cap(rad,h):
    return 0. if rad<=h else rad*rad*math.acos(h/rad)-h*math.sqrt(rad*rad-h*h)
def support(rad):
    if rad>=cover: return 1.
    return (math.pi*rad**2 - 2*sum(cap(rad,x/2) for x in (t,u,np.linalg.norm(a))))/A
out['disk_geometry']={'cover_radius_A':cover,'first_full_support_deg':math.degrees(2*math.asin(cover/(2*R))),
                      'one_diameter_period_deg':[math.degrees(2*math.asin(x/(4*R))) for x in (t,u)]}
for angle in (.08,.1,.116,.12,.14,.15,.20):
    d=radius(angle)
    out['disk_geometry'][str(angle)]=dict(radius_A=d,area_ratio_no_overlap_correction=math.pi*d**2/A,fraction_of_torus_covered=support(d))
assert support(radius(.1))<.84 and support(radius(.12))<1 and support(radius(.15))==1.
# A single harmonic along the second fractional coordinate. F(q)=2J1(q)/q
# from both a direct integration of disk slices and a converged power series.
def form(q):
    theta=(np.arange(4096)+.5)*math.pi/4096
    direct=float(2*np.mean(np.sin(theta)**2*np.cos(q*np.cos(theta))))
    analytic=sum((-q*q/4)**m/(math.factorial(m)*math.factorial(m+1)) for m in range(24))
    assert abs(direct-analytic)<1e-12
    return direct
q=2*math.pi*radius(.1)*np.linalg.norm(Tinv[:,1])
F=form(q)
toy=.6+.4*np.cos(2*math.pi*grid(6,9)[:,1])
assert abs(toy.mean()-.6)<1e-12 and .6-.4*F<.5<.6+.4*F
out['synthetic_phase_01deg']={'q':q,'F':F,'uniform':.6,'grid':toy.mean(),'at_centers_v0_and_vhalf':[.6+.4*F,.6-.4*F]}
# Normalized algebra only. Neither recorded nor inferred energies.
# Each locally can choose the preferred normal separation, or a common spacing is imposed.
g=np.array([[.8,.1],[.1,.8]])
out["synthetic_gap"]={"independent_spacing":g.max(axis=1).mean(),"one_common_spacing":g.mean(axis=0).max()}
# One opening shared between parallel brittle area elements of equal stiffness.
levels=np.array([.25,1])
peaks=np.sqrt(levels)
peak=max(x*np.mean(peaks>=x) for x in peaks)
assert peak<math.sqrt(.5)<math.sqrt(levels.mean())
out['synthetic_brittle']={"mean":levels.mean(),"peak_normalized":peak,"equivalent":math.sqrt(levels.mean()),"sensitivity":math.sqrt(.5)}
# Rank check is deliberately favourable: even both central ranks are tested instead of one.
pred=np.r_[np.linspace(.42,.62,53),1.]
dref=pred.copy()
measured=np.array([5,26,27,53])
dref-=.06
dref[measured]=pred[measured]
assert dref.mean()<.5<pred.mean()
out['synthetic_rank_blindness']={'normalized_predicted_mean':pred.mean(),'normalized_reference_mean':dref.mean(),
        'known_one_based_ranks':(measured+1).tolist(),'max_measured_disagreement':float(np.max(abs(pred[measured]-dref[measured])))}
# Three missing observations. Known sum includes the reference ratio 1.
known_sum=23.7
rule=(known_sum+3)/54
counter=(known_sum+3*1.2)/54
assert rule<.5<counter
out['synthetic_missing']={'known_sum_of_51':known_sum,'with_1':rule,'with_1.2':counter,'three_percent':300/54}
# Reference transfer and dense-vs-coarse alias, g(0)=1.
out['synthetic_reference']={'same_sweep':.60,'same_sweep_to_DEM_reference':.8,'relative_to_DEM':.60*.8}
def alias(uv):
    return np.mean(.12+.88*((1+np.cos(2*np.pi*6*uv[:,0]))/2)**2)
out['synthetic_alias']={'6x9':alias(grid(6,9)),'48x68':alias(grid(48,68)),'exact_mean':.12+.88*3/8}
assert math.isclose(out['synthetic_alias']['48x68'],.45)
# No high-level model. Everything in this script is geometry or a dimensionless toy case.
print(json.dumps(out,ensure_ascii=False,indent=2,allow_nan=False))
