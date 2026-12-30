"""Manufactured current configurations. No compaction, no registration bed.
DEVELOPMENT_DATA_ONLY / physics_result=false. Heights below in cells.
"""
import sys
import math
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path.cwd() / "scripts"))
import suyoung_3d_shear_dev as S
E = S.E
AM, SE = E.material_am(), E.material_se(sigma_y_gpa=.426)
P = .3
def stretch(m):
    # Laterally confined, F = diag(1,1,J). For every material use the same Cauchy pressure.
    M = m.e_gpa*(1.-m.nu)/((1.+m.nu)*(1.-2*m.nu))
    a,b=.95,1.
    for _ in range(60):
        q=(a+b)/2
        if -M*math.log(q)>P*q: a=q
        else: b=q
    assert abs(-M*math.log(q)/q-P)<1e-12
    assert -m.e_gpa/(1+m.nu)*math.log(q)<m.sigma_y_gpa
    return q

def measured(h, lower=0., plate=3, pair=False):
    E.start("cpu",threads=1)
    # Each body is generated in its reference geometry and then mapped linearly to the desired interval.
    w,b= (2.5,1.5) if pair else (.5,.5)
    materials=(AM,SE) if pair or lower else (SE,)
    j=[stretch(m) for m in materials]
    ja=stretch(AM)
    thick=plate/8
    ht=h/8
    ctrl=0.
    if pair:
        # Two disjoint small inclusions, entirely within the middle half, known volumes.
        radius=.375
        geom=[E.Sphere((x,.75,.5*ht), radius,i) for i,x in enumerate((.625,1.875))]
        ctrl=4*math.pi*radius**3/3
        solid=ctrl*sum(j)/(w*b*ht)
        pore=1-2*ctrl/(w*b*ht)
        share=j[0]/sum(j)
        pressure=P*solid*2
        xref=[ht/2,ht/2]
        xcur=[ht/2,ht/2]
        orig=ht
    else:
        th=[lower/8,ht-lower/8] if lower else [ht]
        old=[a/c for a,c in zip(th,j)]
        xref=np.cumsum([0.]+old[:-1]).tolist()
        xcur=np.cumsum([0.]+th[:-1]).tolist()
        geom=[E.Box((0,0,z),(w,b,z+v),i) for i,(z,v) in enumerate(zip(xref,old))]
        orig=sum(old)
        solid,pore,pressure=1., 1-orig/ht, P
        share=0. if not lower else max(0.,min(.75*h,lower)-.25*h)/(.5*h)
    bed=E.bed_from_bodies(geom,materials=materials,friction=np.full((len(j),len(j)),.5),box_um=(w,b,orig+.6),cells_per_um=8,lid_um=orig)
    add=S.with_plates(bed,plate)
    sim=S.ShearEngine(add,mu_floor=1.,mu_lid=1.,touch_rule="local_gap",wall_touch_rule="local_gap",transfer="double")
    st=sim.state()
    # z coordinates about the reference bottom of each layer, or the two sphere centres.
    z0=np.array([t+thick for t in xref]+[0.,thick+orig])
    z1=np.array([t+thick*ja for t in xcur]+[0.,thick*ja+ht])
    jj=np.array(j+[ja,ja])
    for key,idx in (("x",add.body),("mx",add.mbody)):
        z=(st[key][:,2]-bed.z_floor)*w
        st[key][:,2]=bed.z_floor+((z-z0[idx])*jj[idx]+z1[idx])/w
    st["F"][:,2,2]=jj[add.body]-1
    st["host"][0]=bed.z_floor+(ht+2*thick*ja)/w
    sim.set_state(st)
    low,high=sim.span()
    fr=sim.frame()
    rec=sim.readings()
    n=len(geom)
    ref_sched=E.LidSchedule(target_gpa=P,v_wall=.01,dt=sim.dt,z_lid0=add.z_lid0,z_floor=bed.z_floor+2*thick/w,
                            dx=add.dx,solid_volume=bed.solid_volume(),box_area=bed.area,hold_steps=40,
                            max_unload_steps=500,detach_confirm_steps=20,detach_rest_steps=20)
    phi=ref_sched.porosity(sim.z_lid)
    # Recompute the *discrete* centre-sampled readout independently, then compare with the exact continuum integral.
    keep=add.body<n
    z=st["x"][keep,2]
    use=(abs(z-(high+low)/2)<=(high-low)/4)
    vol=add.body_pvol[add.body[keep]]*jj[add.body[keep]]
    sample=P*sum(vol[use])/(.5*(high-low)*bed.area)
    am=(add.body[keep]==0) if len(materials)==2 else np.zeros(len(z),bool)
    sample_share=sum(vol[am & use])/sum(vol[use])
    q=rec["p_inside_gpa"]
    qa=rec['share_inside'][0] if len(materials)==2 else 0.
    print("shape", "balls" if pair else "layers" if lower else "block","plate",plate,"h",h,"lower",lower,
          "centres",len(np.unique(z[use])), "of",len(np.unique(z)))
    print("  exact -> read: H_um %.8f %.8f pore %.9f %.9f solid %.9f %.9f" %
          (ht, fr['lid_height_um'],pore,phi,solid,rec['solid_fraction']))
    print("  exact -> discrete -> read: p_MPa %.7f %.7f %.7f error_pct %+.6f; AM_share %.8f %.8f %.8f" %
          (pressure*1e3,sample*1e3,q*1e3,(q/pressure-1)*100,share,sample_share,qa))
    # Same two frames of a known linear rate; huge, opposite plate velocities must not enter the fit.
    st=sim.state()
    st['v'][keep,0]=.03+.7*(z-z.mean())
    st['v'][~keep,0]=np.where(add.body[~keep]==n,40.,-33.)
    sim.set_state(st)
    sim.frame()  # sample zero at t=0, interval length zero
    sim.frame_steps=10  # prescribed identical second sample. No solver steps.
    gamma=sim.frame()['bed_shear'][0]
    print("  prescribed affine rate 0.7 recovered %.10f" % (gamma/(10*sim.dt)))
    assert abs(gamma/(10*sim.dt)-.7)<1e-6
    assert abs(q/sample-1.)<1e-4 and abs(qa-sample_share)<1e-4
    assert abs(rec['solid_fraction']/solid-ht/((high-low)*w))<1e-6
    assert abs(1-phi-(1-pore)*ht/((high-low)*w))<1e-9
    assert abs(fr['lid_height_um']-(ht-2*thick*(1-ja)))<1e-10
    if plate: assert rec['share_inside'][-1]==0.

if __name__=="__main__":
    print("J_AM %.12f J_SE %.12f" % (stretch(AM),stretch(SE)))
    for height in (8.,7.55,8.49,8.51,9.,16.5):
        measured(height)
    measured(8.5,lower=3.)
    measured(8.,lower=4.)
    measured(20.,pair=True)
    for height in (7.55,8.49):
        measured(height,plate=0)
