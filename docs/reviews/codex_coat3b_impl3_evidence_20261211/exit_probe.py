"""C4. From the checked-out root: python -B <path>/exit_probe.py. Short CPU fixtures only."""
import sys, math, json, copy
from pathlib import Path
from unittest.mock import patch
import numpy as np
sys.path.insert(0, str(Path('scripts').resolve()))
import coating_mpm_stage3b as b
import coating_mpm_stage3a as a
import test_coating_mpm_stage3b as fixtures
eng=a.load_engine()
dt=a.dt_cfl(12)
geo=b.build_stage3b_cluster_geometry(seed=202,cells=12)
xc=geo["se_centers"][:,0]
left,right=map(int,(np.argmin(xc),np.argmax(xc)))
orig=b._check_stencil_bounds_per_disk
def trial(phases,velocity,*,cohesive=False,synth_exit=False):
    events=[]
    residuals=[]
    step_res=[]
    edge_length=[]
    nodes=[]
    project=b._project_am_node_jn_with_raw_min
    def instrument(*args,**kwargs):
        ret=project(*args,**kwargs)
        nodes.append(ret[2])
        return ret
    def inspect_exit(x,ids,active,g):
        observed=orig(x,ids,active,g)
        fr=sys._getframe(1)
        L=fr.f_locals
        assert L["e_scale"]==max(L["e0_init"],7*a.U_REF)
        lhs=(L["kp_cur"]+L["el_cur"]+L["e_coh_cur"]+L["cum_e_exit"])-L["e0_init"]
        rhs=L["cum_w_b"]-L["cum_d_xfer"]-L["cum_d_pl"]-L["cum_d_coh"]-L["cum_d_c"]+L["cum_r_t"]
        residuals.append(abs(lhs-rhs)/max(abs(L["cum_w_b"]),7*a.U_REF,L["e0_init"]))
        step_res.append(abs(L['lhs']-L['rhs'])/max(abs(L['w_b_step']),7*a.U_REF,L["e0_init"]))
        if L['pname']=='DWELL' and L['ph_step']==L['n_ph']:
            for d in range(7):
                m=(L['grid_disk_orig']==d)&(L['jn_tot_step']>0.)
                z=L['xy'][m]-L['am'].x
                phi=np.arctan2(z[:,0],z[:,1])
                j=L['jn_tot_step'][m]
                edge_length.append(float(a.R_AM*np.sqrt(12*np.average((phi-np.average(phi,weights=j))**2,weights=j))) if j.size else 0.)
        inject=synth_exit and L["pname"] in ("RELEASE","HOLD_FREE") and not events and L["e_coh_cur"]>0
        if inject:
            # Fault injection: exit detector only. Use real, nonzero cohesive state.
            observed=sorted(set(map(int,ids[L["act_coh_n"]])))
        if not observed or L["pname"] in ("PINCH","DWELL"): return observed
        rec={"phase":L["pname"],"step":L["steps_done"],"removed":observed,"detector_injected":inject}
        events.append(rec)
        keep=~np.isin(ids,observed)
        remain=[d for d in active if d not in observed]
        expect={k:L[k][keep].copy() for k in ('se_ids','x','vol','v','affine','elastic','coh_bmask','coh_ap','coh_contacted','coh_d_max','coh_dmg')}
        old_indices=np.flatnonzero(keep)
        boundary=L["boundary"]
        gr=boundary.groups
        kb=keep[boundary.owners]
        own=np.searchsorted(old_indices,boundary.owners[kb])
        pos=boundary.positions[kb].copy()
        grp=np.searchsorted(remain,ids[boundary.owners[kb]])
        pairs={d:tuple(np.searchsorted(old_indices,p) for p in L["active_pairs"][d]) for d in remain}
        before_energy=L["kp_cur"]+L["el_cur"]+L["e_coh_cur"]+L["cum_e_exit"]
        prev_bond=L["e_coh_cur"]
        expected_ke=float(np.sum(L["vol"][~keep]*(np.sum(L["v"][~keep]**2,axis=1)+np.sum(L["affine"][~keep]**2,axis=(1,2))/(4*g*g)))*.5)
        def profile(frame,event,arg):
            if frame.f_code.co_name!='_isolate_exited_disks' or event!='return':return
            sys.setprofile(None)
            N=frame.f_locals
            assert N["active_disk_ids"]==remain
            assert all(np.array_equal(N[k],expected) for k,expected in expect.items())
            assert set(N["active_pairs"])==set(remain)
            for d in remain:
                for q,r in zip(N["active_pairs"][d],pairs[d]):
                    assert np.array_equal(q,r) and (N["se_ids"][q]==d).all()
            nb=N["boundary"]
            if remain:
                assert np.array_equal(nb.owners,own) and np.array_equal(nb.positions,pos) and np.array_equal(nb.groups,grp)
                assert (np.asarray(remain)[nb.groups]==N["se_ids"][nb.owners]).all()
            else:assert nb is None
            energy=N["kp_cur"]+N["el_cur"]+N["e_coh_cur"]+N["cum_e_exit"]
            ex=[N['exited_disks'][str(i)] for i in observed]
            rec.update(survivors=remain,ke_abs_error=abs(expected_ke-sum(e['ke_apic_d'] for e in ex)),
                 energy_jump=abs(before_energy-energy),energy_coh_removed=sum(e['e_coh_d'] for e in ex),
                 energy_coh_abs_error=abs(prev_bond-N['e_coh_cur']-sum(e['e_coh_d'] for e in ex)),slicing_ok=True)
        sys.setprofile(profile)
        return observed
    w=.003 if cohesive else 0.
    spec=dict(arm_id="I3_12C",registration=b.STAGE3B1_REGISTRATION if cohesive else b.STAGE3B0_REGISTRATION,
              study_scope="I3_SYNTHETIC",cells=12,seed=202,mu=.5,w_star=w,w_ad=w*a.SIGMA_Y*a.D_SE,
              sigma_c=.5*a.SIGMA_Y,contact_mode="legacy_node",dt_nominal=dt,dt_eff=dt,n_sub=1,limit_s=120)
    with patch.object(b,'_check_stencil_bounds_per_disk',inspect_exit),patch.object(b,'_project_am_node_jn_with_raw_min',instrument):
        r=b.run_stage3b_cluster_arm(eng,spec,custom_phases=[(p,k,dt,0,v*a.V_B) for p,k,v in phases],init_disk_vel_override=velocity)
    ls=r["ledger_summary"]
    out={k:r[k] for k in ("steps_done","status","per_disk_categories","n_attached","n_separated","n_domain_exit","pinch_dwell_completed")}
    out.update(events=events,exit_sum_error=abs(sum(f["delta_e_exit_d"] for f in r['exited_disks'].values())-ls['cum_E_exit']),
               cum_E_exit=ls['cum_E_exit'],max_id_res=ls['max_identity_rel_residual'],total_rup=r['adhesion']['ruptured_particles_end'])
    assert len(nodes)==2*len(residuals)
    assert min(nodes)==r["min_am_jn_node"]==r["min_am_jn_node_raw"]
    out.update(n_unobserved=r["n_unobserved"],cleaned=r["min_am_jn_node_cleaned_diag"],step_max_reported=ls['max_registered_step_identity_rel_residual'],cum_max_reported=ls['max_registered_cum_identity_rel_residual'])
    assert max(step_res)==ls['max_registered_step_identity_rel_residual']
    assert r['min_am_jn_node_cleaned_diag']>=0.
    if r['status'] in ('DOMAIN_EXIT_PINCH','DOMAIN_EXIT_DWELL'):
        assert r["n_unobserved"]==7
        assert r["per_disk_categories"]==['UNOBSERVED']*7 and len(r["per_disk_separation"])==7
        for obs in r["per_disk_separation"]:
            assert obs["outcome_category"]=='UNOBSERVED'
            assert all(obs["separation_"+name] is None for name in ['step','time','com_v','phase','ke'])
    if edge_length:
        assert abs(sum(edge_length)-r["L_c_jn_total"])<1e-13
    out.update(per_disk_separation=r["per_disk_separation"],max_registered_res=ls['max_registered_identity_rel_residual'],
              registered_scale=ls['e_scale'],independent_pre_exit_max_cum_res=max(residuals),
              independent_step_res=max(step_res),project_calls=len(nodes),actual_steps=len(residuals),
              raw_node_min=r['min_am_jn_node'],end_length=sum(edge_length),reported_end_length=r["L_c_jn_total"],late_half_diag=r['L_c_jn_dwell_half_diag'])
    assert all(ev['slicing_ok'] for ev in events)
    assert r['n_attached']+r['n_separated']+r['n_domain_exit']+r['n_unobserved']==7
    return out
def gate_probes():
    out={}
    for flavor in ["3B0","3B1"]:
        for field in ["negative_E_exit","missing_E_exit","missing_exit_list","wrong_status","wrong_exit_energy"]:
            if flavor=='3B0':rr=fixtures._make_synthetic_3b0_results()
            else:rr,base=fixtures._make_synthetic_3b1_results()
            item=next(iter(rr.values()))
            if field=="negative_E_exit":item['ledger_summary']['cum_E_exit']=-123
            if field=="missing_E_exit":item['ledger_summary'].pop('cum_E_exit',None)
            if field=="missing_exit_list":item.pop('exited_disks',None)
            if field=="wrong_status":item["status"]="COMPLETE_ALL_EXITED"
            if field=="wrong_exit_energy":item["exited_disks"]={"0":{"delta_e_exit_d":123}}
            j=b.evaluate_stage3b0_suite(rr) if flavor=='3B0' else b.evaluate_stage3b1_suite(rr,base)
            out[flavor+'_'+field]=[item['n_domain_exit'],j['verdict']]
    return out
if __name__=="__main__":
    cases={}
    both={left:(-15.,0.),right:(15.,0.)}
    cases["release_both"]=trial([("RELEASE",40,1.),("HOLD_FREE",5,0.)],both)
    cases["hold_both"]=trial([("HOLD_FREE",40,0.)],both)
    cases["release_all"]=trial([("RELEASE",55,1.),("HOLD_FREE",5,0.)],{d:(15.,0.) for d in range(7)})
    for ph in ["PINCH","DWELL"]: cases[ph]=trial([(ph,50,0.)],both)
    cases["adhesive_exit_injected"]=trial([("PINCH",450,-6.),("DWELL",20,0.),("RELEASE",250,6.),("HOLD_FREE",180,0.)],{},cohesive=True,synth_exit=True)
    assert cases["adhesive_exit_injected"]["events"] and cases["adhesive_exit_injected"]["events"][0]["energy_coh_removed"]>0
    cases["active_control"]=trial([("PINCH",450,-6.),("DWELL",20,0.),("RELEASE",250,6.),("HOLD_FREE",180,0.)],{},cohesive=True)
    cases["gate_mutations"]=gate_probes()
    print(json.dumps(cases,allow_nan=False,sort_keys=True,indent=2))


