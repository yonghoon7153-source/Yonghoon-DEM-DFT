"""Independent miniature CPU projection controls. No simulation or GPU."""
from pathlib import Path
import sys, json, tempfile
import numpy as np
from unittest.mock import patch

root=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root/"scripts"))
import suyoung_3d_wave1g as m
import test_suyoung_3d_wave1g as fixtures
ram={"host_mem_avail_bytes":64*(1<<30)}
def points(path,nx,top):
    # Both input clouds and volumes are identical. Only the target resolution and optional lid change.
    sub=20
    xx,yy,zz=np.meshgrid((np.arange(sub)+.5)/sub,(np.arange(sub)+.5)/sub,
                         .05+(np.arange(10)+.5)/sub,indexing="ij")
    xyz=np.column_stack([xx.ravel(),yy.ravel(),zz.ravel()])
    np.savez(path, se_pts_load=xyz, se_gids=np.zeros(len(xyz),dtype=int),
        am_centers_load_box=np.empty((0,3)), am_radii_box=np.empty(0),
        am_pts_load=np.empty((0,3)), am_gids=np.empty(0,dtype=int),
        lx_um=[1.],ly_um=[1.],lz_um=[1.],z_floor_box=[.05],z_after_load=[top],
        dx=[1./nx],nx=[nx],ny=[nx],pvol_se_box=[(1./sub)**3],pvol_am_box=[(1./sub)**3])
bm=m._import_producer()
original=bm.compute_voxel_metrics_and_tau2
def decomp(a,b,mode="require_match"):
    seen=[]
    def spy(**kw):
        seen.append((kw["nx"],kw["z_floor_box"],kw["z_top_box"],kw["pvol_se_box"]))
        return original(**kw)
    with patch.object(bm,"compute_voxel_metrics_and_tau2",new=spy):
        r=m.run_cpu_decomposition_from_npzs(a,b,seed_label="fixture",ram_preflight_override=ram, common_window_mode=mode)
    return {"rc":r["rc"],"points":r.get("points"),"status":r.get("status"),"common":r.get("common_window_box"),
            "solver_calls":len(seen),"args_nxzminzmaxvol":sorted(set(seen))}
obs={}
with tempfile.TemporaryDirectory() as t:
    a,b=Path(t)/"coarse.npz",Path(t)/"fine.npz"
    points(a,10,.55); points(b,12,.55)
    obs["same"]=decomp(a,b)
    points(b,12,.85)
    obs["mismatch"]=decomp(a,b)
    obs["intersection"]=decomp(a,b,"intersect")
    points(a,10,.85)
    obs["nonperc"]=decomp(a,b)
    points(a,10,.55)
    points(b,12,.04)
    obs["empty_intersection"]=decomp(a,b,"intersect")
    for first in [True,False]:
        points(a,10,float("nan") if first else .55)
        points(b,12,.55 if first else float("nan"))
        obs["nan_lid_"+("10" if first else "12")]=decomp(a,b)
    import io,contextlib
    prior=Path(t)/"diagnostic.json"
    def invoke(top):
        points(b,12,top)
        old=prior.read_bytes() if prior.exists() else None
        with patch.object(m,"probe_live_ram_budget",return_value=ram), contextlib.redirect_stdout(io.StringIO()):
            try:
                rc=m.main(["RUN_CPU_DECOMP","--npz-10c",str(a),"--npz-12c",str(b),
                    "--seed-label","fixture","--out",str(prior)])
            except Exception as err:
                rc="uncaught_"+type(err).__name__
        return {"cli_return":rc,"previous_preserved":old is not None and prior.read_bytes()==old}
    obs["cli_good"]=invoke(.55)
    obs["cli_mismatch"]=invoke(.85)
    obs["cli_nan_lid_12"]=invoke(float("nan"))
for k in ["same","intersection"]:
    o=obs[k]
    assert o["rc"]==0 and o["solver_calls"]==64 and o["common"]==[.05,.55]
    assert all(t[1:3]==(.05,.55) for t in o["args_nxzminzmaxvol"])
    assert all(p["n_percolating"]==16 for p in o["points"].values())
for k in ["mismatch","empty_intersection"]:
    assert obs[k]["rc"]==2 and obs[k]["solver_calls"]==0
assert all(p["tau2_geom16"] is None for p in obs["nonperc"]["points"].values())
print(json.dumps(obs,indent=2,allow_nan=False))
