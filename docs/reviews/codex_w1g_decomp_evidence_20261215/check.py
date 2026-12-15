"""W1G-DECOMP-1215. Read only. No state import, solver, job or remote I/O."""
from datetime import datetime, timedelta, timezone
from decimal import Decimal as Dec, localcontext
from fractions import Fraction
from hashlib import sha256
from itertools import product
from pathlib import Path
from struct import pack
import importlib.util
import json
import math
import os
import re
import subprocess
import sys

import numpy as np

PIN = "9547499124b9784ea83e40b064bccf3712f37700"
X = Path("docs/data/suyoung_3d_wave1g_decomp_isect_20261214")
A, B = X/"post_stage1_decomp", X/"post_stage1_decomp_isect"
S = Path("docs/data/suyoung_3d_wave1g_stage1_20261214")
P = S/"return_406783"/"post_stage1"
F = Path("docs/data/suyoung_3d_wave1f_20261211")
TOOL = Path("scripts/suyoung_3d_wave1g.py")
PROD = Path("scripts/suyoung_3d_am_benchmark.py")
REG = Path("docs/reviews/suyoung_3d_wave1g_10c12c_conv_20261211/preregistration_draft.md")
POINTS = ("T_10_10", "T_12_10", "T_12_12", "T_10_12")
DELTA = ("delta_total_12_12_minus_10_10", "delta_pts_given_vox10",
         "delta_vox_given_pts12", "delta_vox_given_pts10",
         "delta_pts_given_vox12", "interaction_pts_x_vox")
SEEDS = ("s101", "s202")
assert __debug__
os.environ["GIT_NO_LAZY_FETCH"] = "1"
os.environ["GIT_OPTIONAL_LOCKS"] = "0"


def git(*args):
    return subprocess.check_output(
        ["git", "-c", "safe.directory=" + Path.cwd().as_posix(), *args]
    )


def data(path):
    raw = path.read_bytes()
    assert git("show", PIN + ":" + path.as_posix()) == raw, path.name
    return raw


def unique(pairs):
    obj = dict(pairs)
    assert len(obj) == len(pairs)
    return obj


def bad_float(s):
    raise ValueError(s)


def read(path, number=float):
    return json.loads(data(path), object_pairs_hook=unique, parse_float=number,
                      parse_constant=bad_float)


def same(x, y):
    return pack(">d", x) == pack(">d", y)


def six(a, b, c, d):
    return c-a, b-a, c-b, d-a, c-d, (c-d)-(b-a)


def token(v):
    return json.dumps(v) if isinstance(v, bool) else str(v)


md = data(X/"README.md").decode()
rows = [[c.strip().strip(chr(96)) for c in l.strip("|").split("|")]
        for l in md.splitlines() if l.startswith("|")]
w1f = read(F/"tau2_geom16_all8.json")
e = read(P/"eval_stage1.json")
assert e["mechanical_verdict"] == e["transport_verdict"] == "SCIENTIFIC_HOLD"
assert e["stage2_eligible"] is False
assert all(e[k] is False and k + ": false" in md for k in
           ("physics_result", "stage3_go", "three_dimensional_go"))
assert e["label"] in md and all(v in md for v in e["mech_reasons"] + e["transport_reasons"])
assert sha256(data(PROD)).hexdigest() == w1f["producer_sha256"][PROD.name]
tool_sha = sha256(data(TOOL)).hexdigest()
assert tool_sha in md and tool_sha == "2ed364ecbaee3732373e64ae283130e6281e882570ca55ecbe4faeeacee8ba4a"
spec = importlib.util.spec_from_file_location("frozen", TOOL)
w = importlib.util.module_from_spec(spec)
spec.loader.exec_module(w)

result = {"pin": PIN, "tool_sha256": tool_sha, "scope": "recorded outputs only",
          "stage1_unchanged": {k: e[k] for k in ("mechanical_verdict", "transport_verdict",
                                                "stage2_eligible", "mech_reasons", "transport_reasons")}}
files = sorted(p for p in X.rglob("*") if p.is_file() and p != X/"README.md")
table = [r[:3] for r in rows if len(r) == 4 and re.fullmatch("[0-9a-f]{64}", r[2])]
actual = []
more = re.compile(r"(?:\b(?:\d{1,3}\.){3}\d{1,3}\b|\S+@\S+\.\w+|[A-Za-z]:[\\/]|"
                  r"\b(?:ssh|https?|ftp)://|\x7e/|/(?:Users|root|mnt|usr/local)/)", re.I)
for p in files:
    b = data(p)
    name = p.relative_to(X).as_posix()
    assert b"\r" not in b and not b.startswith(b"\xef\xbb\xbf") and b.endswith(b"\n")
    for s in (name, b.decode("utf-8")):
        assert not w._FORBIDDEN_HYGIENE_RE.search(s) and not more.search(s)
    actual.append([name, str(len(b)), sha256(b).hexdigest()])
assert sorted(table) == actual and len(actual) == 15
assert sum(int(a[1]) for a in actual) == 12676 and "12,676 B" in md
assert len([p for p in X.rglob("*") if p.is_dir()]) == 4
h = w.scan_archive_and_tree_hygiene(X)
assert h["ok"] and not h["violations"]
omitted = [p.name for p in files if p.suffix not in w._TEXT_EXTS]
assert len(omitted) == 4 and all(n.endswith(".out") for n in omitted)
result["D7"] = {"size_sha_match": actual, "tree_scan": h,
                "content_supplemented": omitted, "all_15_full_text_hits": 0}
sb = [data(d/"decomp.sbatch").splitlines(keepends=True) for d in (A, B)]
assert len(sb[0]) == len(sb[1]) == 19
diff = [i+1 for i, (a, b) in enumerate(zip(*sb)) if a != b]
assert diff == [13, 14]
assert [l.replace(b" --common-window-mode intersect", b"") for l in sb[1]] == sb[0]
assert b"--common-window-mode" not in b"".join(sb[0])
assert b"$G0N" in git("show", PIN + ":" + (P/"post1.sbatch").as_posix())
for term in (b"--cpus-per-task=4", b"--mem=64G", b"--time=1-12:00:00", b"--partition=cpu",
             b"OMP_NUM_THREADS=4", b"OPENBLAS_NUM_THREADS=4", b"MKL_NUM_THREADS=4"):
    assert term in b"".join(sb[0])
for line in sb[0][12:14]:
    assert line.decode().split('"$T" ')[1].split(" --out")[0] in md
assert all(data(d/f"decomp_{k}.json") == data(d/f"logs/stdout_{k}.json")
           for d in (A, B) for k in SEEDS)
result["D7"]["byte_identical_stdout_pairs"] = 4

# Data arithmetic independent of the frozen reducer.
def reference(k, n, win):
    if k == "s101" and n == 10:
        arm = "w1f_m3_mu25_v0025_10c_s101"
        r, = [o["tau2_geom16"] for o in w1f["results"] if o["arm"] == arm]
        receipt = read(F/"return_402802"/"out"/(arm+".json"))
        assert "window_box" not in r
    else:
        arm = f"w1g_m3_mu25_v0025_{n}c_{k}"
        r = read(P/f"t16_{arm}.json")
        receipt = read(S/"return_406783"/"out_wave1g"/(arm+".json"))
        assert r["window_box"] == win and r["arm"] == arm and r["rc"] == 0
        assert r["vox_nx"] == r["vox_ny"] == 20*n
    assert receipt["name"] == arm and receipt["seed"] == int(k[1:])
    assert receipt["box_um"][:2] == [20, 20] and receipt["cells_per_d_se"] == n
    assert receipt["z_floor_box"] == win[0] and receipt["z_after_load_box"] == round(win[1], 6)
    assert r["state"] == "load" and r["r_gb"] == 0 and r["status"] == "OK"
    v = r["offsets"]
    assert [(o["ox_dx"], o["oy_dx"]) for o in v] == list(product((0, .25, .5, .75), repeat=2))
    assert all(o["se_percolating"] is o["fv_converged"] is True for o in v)
    with localcontext() as ctx:
        ctx.prec = 90
        gm = float(math.prod(Dec(str(o["tau2_bulk_fv"])) for o in v) ** (Dec(1)/16))
    assert same(gm, r["tau2_geom16"])
    sig = float(np.mean([o["sigma_se_rel_fv"] for o in v]))
    return gm, sig, receipt["voxel_load"]["vox_grid"]


def grid(win, nx):
    dx = 1.0 / nx
    nz = max(4, round((win[1]-win[0])/dx))
    return dict(nx=nx, nz=nz, outer_top_box=win[0]+nz*dx,
                first_to_last_box=str(Fraction(nz-1, nx)))


tr = [r for r in rows if r[0] in POINTS]
dr = [r for r in rows if r[0] in DELTA]
assert len(tr) == 8 and [r[0] for r in dr] == list(DELTA)
records = {}
for i, k in enumerate(SEEDS):
    fail = read(A/f"decomp_{k}.json")
    file = B/f"decomp_{k}.json"
    z, raw = read(file), read(file, str)
    assert fail["seed"] == z["seed"] == k and fail["rc"] == 2 and z["rc"] == 0
    assert fail["status"] == "REFUSED_WINDOW_MISMATCH" and "points" not in fail
    assert z["role"] == "diagnostic_only" and z["decomposition_type"] == "path_specific_conditional"
    assert z["common_window_mode"] == "intersect" and fail["common_window_box"] is None
    assert "role" not in fail
    assert not set(z).intersection({"label", "physics_result", "stage3_go", "three_dimensional_go"})
    lo, hi = z["windows_box"]
    assert fail["windows_box"] == [lo, hi]
    assert fail["reason"] == f"vertical_window_mismatch:{lo}!={hi} (tol=0.0001)"
    assert chr(96)+fail["reason"]+chr(96) in md
    win = [max(lo[0], hi[0]), min(lo[1], hi[1])]
    assert win == z["common_window_box"] == hi and str(win) in md
    assert lo[0] == hi[0] == .025 and lo[1]-hi[1] > 1e-4
    for j, name in enumerate(POINTS):
        p = raw["points"][name]
        assert tr[i*4+j] == [name] + [token(p[f]) for f in ("tau2_geom16", "sigma_se_rel_fv",
                             "se_percolating", "n_percolating", "fv_converged")]
        assert p["se_percolating"] is p["fv_converged"] is True and p["n_percolating"] == 16
    tau = [z["points"][n]["tau2_geom16"] for n in POINTS]
    values = six(*tau)
    exact = six(*map(Fraction.from_float, tau))
    decimal = six(*(Dec(raw["points"][n]["tau2_geom16"]) for n in POINTS))
    by_name = {}
    for j, key in enumerate(DELTA):
        assert raw[key] == dr[j][2+i]
        assert same(values[j], z[key]) and exact[j] == Fraction(z[key])
        by_name[key] = dict(value=values[j], binary64=values[j].hex(),
                            decimal_minus_printed=str(decimal[j]-Dec(raw[key])))
    total, p10, v12, v10, p12, mix = values
    assert same(mix, v12-v10)
    assert same(total, p10+v12) and same(total, v10+p12)
    assert p10 < 0 < v12 and p12 < 0 < v10 and mix < 0
    assert abs(total) < min(abs(p10), abs(v12))
    # Small negative control: exchange the two cross-terms, leaving both endpoints fixed.
    swapped = six(tau[0], tau[3], tau[2], tau[1])
    assert swapped[0] == total and swapped[-1] == mix
    assert [j for j in range(6) if not same(swapped[j], values[j])] == [1, 2, 3, 4]

    t10, _, mesh10 = reference(k, 10, lo)
    t12, sigma, mesh12 = reference(k, 12, hi)
    assert same(t12, tau[2]) and same(sigma, z["points"]["T_12_12"]["sigma_se_rel_fv"])
    assert not same(t10, tau[0])
    d10, dtop = tau[0]-t10, lo[1]-hi[1]
    assert same(total-(t12-t10), -d10)
    tokens = [str(t10), str(d10), f"{100*d10/t10:.3f} %", str(t12-t10), str(dtop),
              f"{dtop/1.e-4:.1f} 배", f"{20*dtop:.4f} µm", f"{100*dtop/(lo[1]-lo[0]):.2f} %"]
    assert all(t in md for t in tokens), tokens
    for native, n, mesh in [(lo, 200, mesh10), (hi, 240, mesh12)]:
        assert mesh == [n, n, grid(native, n)["nz"]]
    records[k] = dict(deltas=by_name, path_sums_equal=True, other_interaction_equal=True,
                      word_match_points=4, word_match_deltas=6, swapped_cross_terms_detected=4,
                      common_window_box=win, reference_tau=[t10, t12], reference_sig12=sigma,
                      d10=d10, relative_pct=100*d10/t10, native_difference=t12-t10,
                      top_difference=dtop, tolerance_units=dtop/1e-4, cut_um=dtop*20,
                      height_pct=dtop/(lo[1]-lo[0])*100, native_grid=[mesh10, mesh12],
                      common_grid_inference=[grid(win, mesh10[0]), grid(win, mesh12[0])])
assert max(abs(Dec(d["decimal_minus_printed"])) for z in records.values()
           for d in z["deltas"].values()) == Dec("6e-16")
result["D1_D2_D4"] = records

# Clock evidence. No assumed time zone for ordering the four logs relative to each other.
accounting = {}
for l in data(X/"sacct_w1g_decomp.txt").decode().splitlines()[2:]:
    job, name, status, code, elapsed = l.split()
    assert job not in accounting
    accounting[job] = name, status, code, elapsed
assert len(accounting) == 8
timing = {}
for d, prefix, rc in [(A, "w1g_decomp_", 2), (B, "w1g_dcx_", 0)]:
    for k in SEEDS:
        op, = (d/"logs").glob(f"{prefix}{k}_*.out")
        job = op.stem.split("_")[-1]
        name, state, code, elapsed = accounting[job]
        assert name == prefix+k and code == str(rc)+":0"
        assert accounting[job+".batch"] == ("batch", state, code, elapsed)
        assert state == ("FAILED" if rc else "COMPLETED")
        stdout = data(op).decode().rstrip("\n")
        end = datetime.strptime(stdout, f"TASK={k} RC={rc} END=%Y-%m-%d %H:%M:%S")
        hh, mm, ss = map(int, elapsed.split(":"))
        start = end - timedelta(hours=hh, minutes=mm, seconds=ss)
        assert [job, name] in [row[:2] for row in rows if
                row[3:5] == [" · ".join([state, code, elapsed]), stdout]]
        assert start.strftime("%H:%M:%S") in md
        assert job not in timing
        check = read(d/f"decomp_{k}.json")["ram_preflight"]
        assert check["ok"] and check["required_gib"] == 32
        assert check["workload"] == "12c_compacted" and check["limiting_term"] == "slurm_remaining_bytes"
        assert check["eff_avail_bytes"] == min(check["terms"].values())
        assert round(check["eff_avail_bytes"]/2**30, 2) == 63.96
        timing[job] = dict(start_estimate=str(start), end=str(end), rc=rc,
                           elapsed=elapsed, preflight_gib=check["eff_avail_gib"])
assert timing["408038"]["end"] == timing["408039"]["end"] < timing["408040"]["start_estimate"]
assert timing["408040"]["start_estimate"] == timing["408041"]["start_estimate"]
assert timing["408041"]["end"] < timing["408040"]["end"]
commits = {}
for c, path in [("92fd1c6d8", "docs/handoff_return_to_stoic_knuth_20261214.md"),
                ("94898c0de", (S/"README.md").as_posix())]:
    git("merge-base", "--is-ancestor", c, PIN)
    stamp = git("show", "-s", "--format=%cI", c).decode().strip()
    as_kst = datetime.fromisoformat(stamp).astimezone(timezone(timedelta(hours=9)))
    clock = as_kst.strftime("%Y-%m-%d %H:%M:%S")
    assert timing["408040"]["start_estimate"] < clock < timing["408041"]["end"]
    assert clock[-8:] in md
    diff_text = git("diff", "--no-ext-diff", "--no-textconv", "-U0", c+"^", c, "--", path).decode()
    terms = ("408038", "408039", "408040", "408041", "REFUSED_WINDOW_MISMATCH",
             "--common-window-mode intersect", "결과 보기 전에", "이탈")
    assert any(l.startswith("+") and all(t in l for t in terms) for l in diff_text.splitlines())
    commits[c] = dict(commit_time=stamp, kst=clock, both_submissions_and_deviation=True)
unchanged = [str(p.as_posix()) for p in (F, S, REG, TOOL, PROD)]
unchanged += ["scripts/suyoung_3d_wave1f.py", "scripts/suyoung_3d_stage4_dev.py", "scripts/additives.py"]
assert not git("diff", "--name-only", "94898c0de", PIN, "--", *unchanged)
added = git("diff", "--name-status", "befe8e714^", "befe8e714", "--", X.as_posix()).splitlines()
assert len(added) == 16 and all(l.startswith(b"A\t") for l in added)
result["D3"] = dict(only_lines_changed=diff, log_local_clock=timing,
                    compare_assuming_KST=commits, first_point_timestamp=None,
                    independent_clock_authentication=False, locked_diff_count=0)

# Non-productive controls: only the in-memory arithmetic of already reported points.
controls = {}
for k in SEEDS:
    z = read(B/f"decomp_{k}.json")
    pts = [z["points"][key] for key in POINTS]
    for missing in (None, 0, 1, 2, 3):
        copy = [p.copy() for p in pts]
        if missing is not None:
            copy[missing].update(tau2_geom16=None, se_percolating=False, n_percolating=15)
        out = w.evaluate_w1g_cpu_decomposition(*copy[:3], t10_12=copy[3])
        if missing is None:
            assert all(z[key] == v for key, v in out.items())
        dependencies = [(0, 2), (0, 1), (1, 2), (0, 3), (2, 3), (0, 1, 2, 3)]
        for key, indexes in zip(DELTA, dependencies):
            if missing in indexes:
                assert out[key] is None
            else:
                assert same(out[key], z[key])
        controls[k+"_"+("observed" if missing is None else POINTS[missing])] = [
            key for key in DELTA if out[key] is None]
assert "동일 물리 창" in data(REG).decode()
result["D5_D6"] = {"null_fields_by_missing_point": controls, "npz_verification": "unavailable",
                   "points_recomputed_from_states": False, "producer_repo_sha256": sha256(data(PROD)).hexdigest()}
sys.stdout.buffer.write((json.dumps(result, sort_keys=True, indent=2, allow_nan=False)+"\n").encode())
