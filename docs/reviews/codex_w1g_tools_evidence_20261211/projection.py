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
def decomp(a,b):
    r=m.run_cpu_decomposition_from_npzs(a,b,seed_label="fixture",ram_preflight_override=ram)
    return {"rc":r["rc"],"points":r["points"],"conditional_type":r["decomposition_type"],
            "delta_total":r["delta_total_12_12_minus_10_10"],"interaction":r["interaction_pts_x_vox"]}
with tempfile.TemporaryDirectory() as t:
    a,b=Path(t)/"coarse.npz",Path(t)/"fine.npz"
    points(a,10,.55);points(b,12,.55)
    same=decomp(a,b)
    points(b,12,.85)
    diff=decomp(a,b)
assert same["rc"]==0 and all(p["n_percolating"]==16 for p in same["points"].values())
assert diff["rc"]==0 and diff["points"]["T_10_10"]["n_percolating"]==16 and diff["points"]["T_12_10"]["n_percolating"]==0
arm=fixtures._make_valid_arm_receipt("w1g_m3_mu25_v0025_12c_s101")
floor=arm["z_floor_box"];dx=1./240
floors={}
for label,z_se,z_am in [("equal",floor-.6*dx,floor-.6*dx),("SE_below",floor-.61*dx,floor),("AM_below",floor,floor-.61*dx)]:
    checks=m.validate_w1g_arm_receipt(arm,expected_arm_name=arm["name"],npz_z_after_load=arm["z_after_load_box"],npz_z_min_se_box=z_se,npz_z_min_am_box=z_am)
    floors[label]=[e.split(":")[0] for e in checks if "floor_penetration" in e]
assert floors=={"equal":[],"SE_below":["se_floor_penetration"],"AM_below":["am_floor_penetration"]}
print(json.dumps({"equal_height":same,"different_height":diff,"windows_box":[[.05,.55],[.05,.85]],
    "scope":m.compute_layer2_single_origin_scope_metadata(),"floor_controls":floors,
    "unload_unconverged":m.classify_unload_fv_status({"fv_converged":False,"se_percolating":True})},indent=2))
