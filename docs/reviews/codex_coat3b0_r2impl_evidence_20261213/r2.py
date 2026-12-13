"""R2. Run in scratch with an isolated review tree as argv[1]."""
import hashlib
import itertools
import json
import math
import struct
import sys
import warnings
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.dont_write_bytecode = True
root = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(root / "scripts"))
import coating_mpm_stage3b_r2 as r
import numpy as np

b, cm = r.s3b, r.cm
assert r.REPO == root and r._verify_locked_upstream_hashes() == (True, [])
result = dict(scope="DEVELOPMENT_DATA_ONLY", physics_result=False, stage3_go=False,
              three_dimensional_go=False, posthoc_amendment=True, amendment_id="G3B0-R2-C1",
              numpy=np.__version__)
lat = r.compute_lc_jn_corrected_lattice
arc = "L_c_jn_corrected"

reviews = root / "docs" / "reviews"
prior = json.loads((reviews / "codex_coat3b0_r2v2_evidence_20261213/v1.json").read_bytes())
ref = json.loads((reviews / "codex_coat3b0_r2v3_evidence_20261213/u1.json").read_bytes())


def support(g, nodes, j):
    xy = np.array(nodes, dtype=float) / g
    ids = np.array([i * (g+1) + k for i, k in nodes])
    out = lat(xy, j, g, node_ids=ids)
    assert out == lat(xy, j, g)
    return out


def subset(z, y, wad=7.2e-6, u=1e-6):
    return r.compute_pinched_subset_and_lambdas(
        [z["n_dir"], y["n_dir"]] + [0]*5, [z[arc], y[arc]] + [0.]*5,
        [3e-6, u] + [0.]*5, [5e-6, 2e-6] + [0.]*5, prior["positive_control"]["draft_width"], wad)


two = support(300, [(151,119), (152,119)], [1e-8]*2)
opp = support(300, [(151,66), (149,66)], [1.,1.])
assert two["keys"] == [(1,53), (2,53)] and opp["keys"] == [(-1,0), (1,0)]
assert math.isclose(two[arc], math.sqrt(3)*.18*math.atan2(53, 53**2+2), rel_tol=1e-14)
assert math.isclose(opp[arc], math.sqrt(3)*.18*math.pi, rel_tol=1e-14)
zero = support(300, [(150,66)], [0.])
assert zero["n_pos"] == zero["n_dir"] == zero[arc] == 0
for key in ("Lambda_jn_pinched_el", "Lambda_theta_pinched_el"):
    assert subset(zero, two, wad=0.)[key] == 0.0 and subset(zero, two, u=0.)[key] is None
result.update(two=two, opposite=opp, zero=zero, singleton_axis_diagonal=[])
cases = prior["old_single"] + [prior["axial"]] + prior["diagonal"]
assert len(cases) == len(ref["cases"]) == 7
for case, exp in zip(cases, ref["cases"]):
    g, nodes, j = case["grid"], case["nodes"], case["J"]
    row = support(g, nodes, j)
    assert row["n_pos"] == len(j) and row["n_dir"] == 1 and row[arc] == 0.
    assert list(map(list, row["keys"])) == exp["v32"]["keys"]
    assert row == support(g, nodes[::-1], j[::-1])
    only = subset(row, zero)
    assert only["n_pinched_dwell_end"] == 0 and only["Lambda_jn_pinched_el"] is None
    assert only["Lambda_theta_pinched_el"] is None and only["ke_over_e_tot_pinched_release_start"] is None
    mix = subset(row, two)
    assert mix["pinched_disk_ids_dwell_end"] == [1] and mix["u_el_pinched_release_start"] == 1e-6
    assert mix["ke_pinched_release_start"] == 2e-6
    for t in ("jn", "theta"):
        assert math.isclose(mix[f"Lambda_{t}_pinched_el"], exp["mixed"][f"Lambda_{t}"], rel_tol=1e-14)
    assert mix["Lambda_theta_pinched_el"] == 4*prior["cases"]["diagonal_and_real"]["draft"]["Lambda_theta"]
    raw = cm.compute_lc_jn(np.array(nodes)/g, np.array(j), np.array([.5,.22]), .18)
    result["singleton_axis_diagonal"].append(dict(g=g, nodes=nodes, raw=raw, corrected=row))
result["mixed"] = mix
rows = [(187,103,1.), (188,104,2**-53), (189,105,2**-53), (149,66,2.), (151,66,3.), (149,65,0.)]
for count, seq in enumerate(itertools.permutations(rows), start=1):
    perm = support(300, [(i,k) for i,k,w in seq], [w for i,k,w in seq])
    if count == 1:
        fixed = perm
    assert perm == fixed
assert count == 720 and fixed["n_dir"] == 3 and fixed["n_pos"] == 5
result["permutations"] = count
bad = dict(center=(.5,.22,1.,300,None), offgrid=(.5,.4+2e-9/300,1.,300,None),
           outside=(-1/300,.4,1.,300,None), wrong_id=(.5,.4,1.,300,[150*301+119]),
           fractional_id=(.5,.4,1.,300,[150*301+120.5]), inf_x=(math.inf,.4,1.,300,None))
bad.update({str(g):(.5,.4,1.,g,None) for g in (301,0,-50,300.,True)})
bad.update({f"J_{j}":(.5,.4,j,300,None) for j in (-1e-35, math.nan, math.inf, -math.inf)})
for name, (x,y,j,g,ids) in bad.items():
    try:
        lat([[x,y]], [j], g, node_ids=ids)
    except ValueError:
        continue
    raise AssertionError(name)
result["rejected"] = list(bad)
# Draft section 2-3 L92 requires native int, finite real xy and J.
extra = dict(numpy_int=(.5,[1.,1.],np.int64(300)), bool_J=(.5,[True,True],300),
             string_J=(.5,["1","1"],300), string_x=("0.5",[1.,1.],300),
             complex_nonfinite_J=(.5,np.array([complex(1,math.inf),1]),300))
result["off_contract_inputs"] = {}
for name, (x,j,g) in extra.items():
    with warnings.catch_warnings(record=True) as warn:
        warnings.simplefilter("always")
        try:
            out = lat([[x,.4],[151/300,.4]], j, g)
        except ValueError:
            out = None
    result["off_contract_inputs"][name] = dict(
        accepted=out is not None, support=out, warnings=[w.category.__name__ for w in warn])

# Short RELEASE to leave measurable positive HOLD_FREE reactions.
dt = cm.dt_cfl(12)
speed = 16.0 * cm.V_B
steps = math.ceil(r.U_PINCH_R2 / (speed * dt))
phases = [("PINCH", steps, r.U_PINCH_R2 / (steps * speed), 0., -speed),
          ("DWELL", 31, dt, 0., 0.), ("RELEASE", 2, dt, 0., cm.V_B),
          ("HOLD_FREE", 9, dt, 0., 0.)]
assert sum(p[1] for p in phases) < 700
spec = dict(cells=12, seed=202, arm_id="R2_TINY", mu=.5, w_ad=0., dt_nominal=dt,
            registration=r.STAGE3B0_R2_REGISTRATION, study_scope=r.STAGE3B0_R2_STUDY_SCOPE,
            sigma_c=cm.SIGMA_C_DEFAULT, limit_s=300.)
engine = cm.load_engine(root)
geom = b.build_stage3b_cluster_geometry(seed=202, cells=12)
geom_keys = "x vol se_ids se_centers am_center bmask ap per_disk_pairs".split()
ts = cm.compute_cohesive_timestep(12, w_ad=0., sigma_c=spec["sigma_c"], dt_base=dt)
orig = (cm.compute_lc_jn, b.pilot.project_top_blade_unilateral)
snap, traces, energy = {}, {ph[0]: [] for ph in phases}, []
proj = orig[1].__code__
rawfn = orig[0].__code__
core = b._run_multifield_7disk_core.__code__


def profile(frame, event, ret):
    if frame.f_code not in (proj, rawfn) or event not in ("call", "return"):
        return
    caller = frame.f_back
    if caller.f_code is not core:
        return
    line = caller.f_lineno
    loc = caller.f_locals
    if frame.f_code is rawfn and event == "call":
        assert line in (1555, 1686)
        assert ("dm" in loc) == (line == 1686)
        if line == 1555:
            assert loc["pname"] == "DWELL" and loc["ph_step"] == loc["n_ph"]
            ids = loc["node"][loc["fm_d"]]
        else:
            ids = loc["nids"]
        xy, j = (frame.f_locals[t] for t in ("node_xy", "node_j"))
        assert np.array_equal(xy, np.column_stack(np.divmod(ids, 201)) / 200)
        snap.setdefault(line, {})[int(loc["d_orig"])] = (ids.copy(), xy.copy(), j.copy())
    if frame.f_code is proj:
        assert line == 1364
        ph = loc["pname"]
        if event == "return":
            traces[ph].append(float(ret[0]))
        elif ph == "RELEASE" and loc["ph_step"] == 1:
            for d in range(7):
                values = []
                for k in np.flatnonzero(loc["se_ids"] == d):
                    vel2 = math.fsum(float(a)**2 for a in loc["v"][k])
                    aff2 = math.fsum(float(a)**2 for a in loc["affine"][k].flat)
                    values.append(float(loc["vol"][k]) * (vel2 + .25 * loc["h"]**2 * aff2))
                energy.append(.5 * math.fsum(values))
            assert math.isclose(math.fsum(energy), loc["kp_cur"], rel_tol=5e-15)


def clock():
    count = itertools.count()
    return SimpleNamespace(monotonic=lambda: next(count) / 1024, time_ns=b.time.time_ns)


def wrapped():
    return r.run_stage3b_r2_cluster_arm(engine, spec, custom_phases=phases,
                                      y_b_end_snap_override=.44)


def bits(x):
    if isinstance(x, float):
        return ["f64", struct.pack(">d", x).hex()]
    if isinstance(x, list):
        return list(map(bits, x))
    if isinstance(x, dict):
        return {k: bits(v) for k, v in x.items()}
    return [type(x).__name__, x]


def digest(x):
    return hashlib.sha256(json.dumps(bits(x), sort_keys=True).encode()).hexdigest()


previous = sys.getprofile()
with patch.object(b, "time", clock()):
    sys.setprofile(profile)
    try:
        bare = b._run_multifield_7disk_core(
            engine, **spec, **{k: geom[k] for k in geom_keys}, phases=phases,
            y_blade0=.585, y_b_end_snap=.44, ts_coh=ts)
    finally:
        sys.setprofile(previous)
with patch.object(b, "time", clock()):
    obs = wrapped()
assert orig == (cm.compute_lc_jn, b.pilot.project_top_blade_unilateral)
assert bare["status"] == "COMPLETE" and bare["steps_done"] == sum(p[1] for p in phases)
assert digest(bare) == digest({k: obs[k] for k in bare})
for key in ("L_c_jn_per_disk", "L_c_jn_total"):
    assert bits(bare[key]) == bits(obs[key + "_raw"])
assert obs["ke_release_start_sum_consistent"] is True and len(energy) == 7
assert all(math.isclose(x, y, rel_tol=5e-15)
           for x, y in zip(energy, obs["ke_apic_release_start_per_disk"]))
assert math.isclose(math.fsum(energy), bare["ke_release_start_cluster"], rel_tol=5e-15)
diag = {ph: dict(steps=len(v), n_jbn_positive=sum(j > 0 for j in v), max_jbn=max(v))
        for ph, v in traces.items()}
diag.update(n_hold_free_jbn_pos=diag["HOLD_FREE"]["n_jbn_positive"],
            max_hold_free_jbn=diag["HOLD_FREE"]["max_jbn"])
assert diag == obs["blade_projection_diag"]
assert diag["n_hold_free_jbn_pos"] > 0 and diag["max_hold_free_jbn"] > 0
assert 0 < len(snap[1555]) < 7 and snap[1686]
assert bare["L_c_jn_dwell_half_diag"] != bare["L_c_jn_total"]
observations = {}
for line, rows in snap.items():
    data = []
    for d in range(7):
        if d in rows:
            ids, xy, j = rows[d]
            data.append(lat(xy, j, 200, node_ids=ids))
        else:
            data.append(dict(n_dir=0, n_pos=0, L_c_jn_corrected=0.))
    observations[line] = {k: [v[k] for v in data] for k in ("n_pos", "n_dir", arc)}
assert observations[1555] != observations[1686]
for key, name in [("n_pos", "n_pos_am_nodes_dwell_end_per_disk"),
                  ("n_dir", "n_distinct_am_dir_dwell_end_per_disk"),
                  (arc, "L_c_jn_corrected_per_disk")]:
    assert bits(obs[name]) == bits(observations[1555][key])
assert obs["n_pinched_dwell_end"] > 0 and obs["L_c_jn_corrected_total"] > 0
assert obs["ledger_summary"]["max_registered_identity_rel_residual"] <= 1e-12
result["diagnostic"] = dict(
    cells=12, seed=202, w_ad=0., phases=phases, steps=bare["steps_done"],
    raw_fields=len(bare), exact_f64_and_type_match=True, monotonic="one tick per call at 1024 Hz",
    bare_sha256=digest(bare), observed_raw_sha256=digest({k: obs[k] for k in bare}),
    raw_final=bare["L_c_jn_total"], raw_half=bare["L_c_jn_dwell_half_diag"],
    calls={n: sorted(v) for n, v in snap.items()}, support=observations, matches_line=1555,
    blade_diag=diag, ke_by_scalar_sum=energy, ke_observed=obs["ke_apic_release_start_per_disk"],
    ke_cluster=bare["ke_release_start_cluster"], restored=True)


class Fault(Exception):
    pass


def fail(*a, **kw):
    assert cm.compute_lc_jn is not fail and b.pilot.project_top_blade_unilateral is not fail
    assert cm.compute_lc_jn is not orig[0] and b.pilot.project_top_blade_unilateral is not orig[1]
    raise Fault()


result["exception_restoration"] = {}
for mod, name in [(b, "_run_multifield_7disk_core"), (cm, "compute_lc_jn"),
                  (b.pilot, "project_top_blade_unilateral")]:
    with patch.object(mod, name, fail):
        before = cm.compute_lc_jn, b.pilot.project_top_blade_unilateral
        try:
            wrapped()
        except Fault:
            assert before == (cm.compute_lc_jn, b.pilot.project_top_blade_unilateral)
            result["exception_restoration"][name] = True
        else:
            raise AssertionError(name)
    assert orig == (cm.compute_lc_jn, b.pilot.project_top_blade_unilateral)

Path("r2.json").write_bytes((json.dumps(result, indent=2, allow_nan=False) + "\n").encode())
print("R2 checked", result["diagnostic"]["steps"])
