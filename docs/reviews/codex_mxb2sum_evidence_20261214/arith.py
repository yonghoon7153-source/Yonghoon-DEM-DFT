"""MXB2-SUM-1214. From repo root, stdlib only. No particle or dump readout."""
from pathlib import Path
from fractions import Fraction
from statistics import mean, stdev
from math import sqrt, isclose
import hashlib
import json
import sys

if not __debug__:
    raise RuntimeError("Assertions required")
D = Path("docs/data")
V = Path("docs/reviews")
B = V / "mixer_b2_multiseed_20261202"
R = D / "mixer_b2_readout_400600_20261209"
M = D / "mixer_b2_mixing_402170_20261209"
S = B / "result_summary_20261214.md"
src = S.read_text(encoding="utf8").splitlines()
label = "DEVELOPMENT_DATA_ONLY"


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def manifest(base, expected):
    paths = set()
    for row in (base / "out/SHA256SUMS").read_text().splitlines():
        h, rel = row.split()
        assert rel not in paths and sha(base / "out" / rel) == h
        paths.add(rel)
    assert len(paths) == expected
    assert paths == {p.relative_to(base / "out").as_posix()
                     for p in (base / "out").rglob("*.json")}
    return len(paths)


def same(x, y):
    # Arithmetic reproduction tolerance only. No tolerance on a decision.
    assert isclose(x, y, rel_tol=0, abs_tol=1e-12), (x, y)


def row(i, *tokens):
    line = src[i-1].replace("−", "-")
    for token in tokens:
        assert token in line, (i, token)
        line = line.split(token, 1)[1]


def ci(values, t):
    a, sd = mean(values), stdev(values)
    h = t * sd / sqrt(len(values))
    return a, sd, h, [a-h, a+h]


def extent(values, digits):
    return f"{min(values):.{digits}f}–{max(values):.{digits}f}"


r = read(R / "out/readout.json")
m = read(M / "out/mixing.json")
rr, mr = (read(base / "out/receipt.json") for base in (R, M))
e = read(M / "out/e0.json")
ref = read(D / "mixer_e0_pilot_20261116_return/receipt.json")
dev = read(V / "mixer_b2_pair_return_20261124/b2_u_c_contacts.json")
assert str(rr["slurm_job_id"]) == "400600" and str(mr["slurm_job_id"]) == "402170"
assert dev["generator_seed"] == 32452843
assert r["pairs_valid"] == m["pairs_valid"] == 3 and m["decided_match"] is True
assert rr["observer_sha256"] == mr["observer_sha256"] == ref["observer_modules_sha256"]
assert rr["tool_sha256"] == mr["readout_tool_sha256"] == sha(B / "readout_block/mixer_b2_readout.py")
assert mr["tool_sha256"] == sha(B / "mixing_block/mixer_b2_mixing.py")
assert all(x["label"] == label for x in (r, m, rr, mr))
assert r["rules"] == rr["rules"] == dict(count_rule="observer", resumed_log="rlc1", b2s3c="na")
assert m["rules"] == mr["rules"] == dict(r["rules"], e0_seed="exempt", seed_summary="paired")
q1 = (M / "README.md").read_text(encoding="utf8").splitlines()[4].split('*"')[1].split('"*')[0]
assert q1 in src[79]
archive = sha(R / "out.tgz")
out = dict(label=label, source_sha256=sha(S), readout_checksums=manifest(R, 8),
           mixing_checksums=manifest(M, 9), readout_archive=archive,
           primary_rules=r["rules"], pairs={}, primary={}, auxiliary_n4={}, Q1=q1, auxiliary_M={})
keys = ["se_frac_in_clusters", "se_attached_any_frac"]
grids = ["16x16x4", "12x12x3", "8x8x2"]
assert e["sr"] == {"x".join(map(str, i["grid"])): i["raw_variance"]
                   for i in ref["observation"]["mixing_grids"]} and set(e["sr"]) == set(grids)
out["E0"] = dict(sr_exact_matches=3, counts=e["counts"]["observed"], job=e["job"], seed=e["seed"])
assert "reference_variances" not in ref
samples = {key: [] for key in keys + grids}
ratios, indices = ({g: [] for g in grids} for _ in range(2))
steps = [32976*i for i in range(134, 234)]
N = 99158
frame_sd, mix_sd = [], []
qc_count = 0
rc = (R / "recompute_check_output.txt").read_text(encoding="utf8")
mc = (M / "recompute_check_output.txt").read_text(encoding="utf8")
for j, seed in enumerate([15485863, 86028121, 104395301]):
    p = f"B2S{j+2}"
    arms, means, kinds = [], {}, []
    for side in "UC":
        name = p + side
        a, b = [read(root / "out/arms" / (name + ".json")) for root in (R, M)]
        assert a["status"] == b["status"] == "OK" and r["arms"][name]["eligible"] is True
        assert a["seed"] == b["seed"] == seed
        assert a["ratio"] == b["ratio"] == {"U": 0.1, "C": 1.0}[side]
        assert a["id_type_radius_sha256"] == b["id_type_radius_sha256"]
        assert a["counts"]["observed"] == b["counts"]["observed"] == dict(
            AM_P=[134,132,131][j], AM_S=[708,710,711][j], SE=N)
        assert a["counts"]["equal_registered"] is (j == 0)
        assert a["kind"] == b["kind"]
        kinds.append(a["kind"])
        assert a["completion_log"]["rule"] == {"fresh":"native","resumed":"RLC-1"}[a["kind"]]
        assert a["frame_counts"]["denominator_se"] == N
        rows = a["frame_counts"]["rows"]
        assert [x[0] for x in rows] == steps and a["totals"]["frames"] == 100
        assert [sum(x[i] for x in rows) for i in (1,2)] == [a["totals"][t] for t in ("cluster","contact")]
        arms.append(a)
        link = b["readout_1209"]
        assert link["out_tgz_sha256"] == archive
        assert a["frames"]["used_sha256"] == b["frames"]["used_sha256"]
        assert a["frames"]["manifest_sha256"] == b["frames"]["manifest_sha256"]
        assert [x[0] for x in a["frames"]["used_sha256"]] == [34*32976] + steps
        bd = b["e0_binding"]
        assert bd["e0_t0_sha256"] == e["t0_frame_sha256"] and bd["seed_equal"] is False
        assert bd["arm_seed"] == seed and bd["e0_seed"] == e["seed"] == 32452843
        assert bd["seed_rule"] == "exempt" and bd["qualify"] == "registered_with_seed_aligned"
        assert all(link[k] is True for k in ("manifest","used_frames","controls","counts",
                                              "id_type_radius","contact_means"))
        assert [g["grid"] for g in b["mixing"]["grids"]] == grids
        for g in b["mixing"]["grids"]:
            z, s0, sr = g["grid"], g["S0"], g["SR"]
            assert s0 > sr == e["sr"][z]
            same(s0 / sr, g["S0_over_SR"])
            ratios[z].append(s0 / sr)
            fs = g["frames"]
            assert [f["step"] for f in fs] == steps
            vals = [(s0-f["s2"])/(s0-sr) for f in fs]
            for f, v in zip(fs, vals):
                same(v, f["M"])
            indices[z].extend(vals)
            same(mean(vals), g["M_mean"])
            same(stdev(vals), g["M_sd"])
            means[side,z] = mean(vals)
            mix_sd.append(stdev(vals))
            qc = g["qc"]
            assert qc["pass"] is True and m["pairs"][p]["grids"][z][side+"_qc_pass"] is True
            for phase in ("am","se"):
                kept = mean(f[phase+"_vol_kept"] for f in fs)
                same(kept, qc[phase+"_mean"])
                assert kept >= 0.9
            for typ, v in qc["min_by_type"].items():
                same(min(f["vol_kept_by_type"][typ] for f in fs), v)
                assert v >= 0.8
            qc_count += 1
    assert arms[0]["id_type_radius_sha256"] == arms[1]["id_type_radius_sha256"]
    detail = dict(seed=seed, kinds=kinds, observed=arms[0]["counts"]["observed"])
    detail["id_type_radius_digest_equal"] = True
    detail["t0_file_hash_equal"] = arms[0]["frames"]["used_sha256"][0] == arms[1]["frames"]["used_sha256"][0]
    row(39+j, str(seed), " · ".join(kinds))
    left, right = [a["frame_counts"]["rows"] for a in arms]
    for i, key in enumerate(keys, 1):
        t = r["pairs"][p]["metrics"][key]
        uv, cv = [Fraction(sum(x[i] for x in series), N*100) for series in (left, right)]
        assert cv-uv == Fraction(t["exact_fraction_delta"])
        a, b, d = map(float, [100*uv,100*cv,100*(cv-uv)])
        sd = stdev([100*(y[i]-x[i])/N for x,y in zip(left,right)])
        same(sd, t["frame_sd_pp"])
        frame_sd.append(sd)
        for v, field in [(a,"U_percent"),(b,"C_percent"),(d,"C_minus_U_percentage_points")]:
            same(v, t[field])
        samples[key].append(d)
        row(39+j, f"{a:.3f} → {b:.3f}", f"{d:+.3f}")
        row(49, f"{abs(d):.6f}")
        assert str(cv-uv) in rc and f"{d:+.6f}" in rc
        detail[key] = dict(U_pct=a, C_pct=b, delta_pp=d, exact_fraction=str(cv-uv), frame_sd_pp=sd)
    out["pairs"][p] = detail
    for z in grids:
        d = means["C",z] - means["U",z]
        same(d, m["pairs"][p]["grids"][z]["C_minus_U"])
        samples[z].append(d)

for i, key in enumerate(keys):
    xs = samples[key]
    t = r["aggregate"]["metrics"][key]
    avg, sd, half, ends = ci(xs,4.30265)
    assert t["t_registered"] == 4.30265 and t["boundary_within_1e9"] is False
    for a, b in zip(xs+[avg,sd]+ends,t["seed_values_pp"]+[t["seed_mean_pp"],t["seed_sd_pp"]]+t["ci95_pp"]):
        same(a,b)
    ok = ends[1] <= -2 if i == 0 else ends[0] >= 2
    assert (ends[1] < 0 if i == 0 else ends[0] > 0)
    assert t["category"] == ("practical" if ok else "direction_only")
    row(42, f"{avg:+.3f} ({sd:.3f})")
    for ln in (22,43):
        row(ln, f"[{ends[0]:+.3f}, {ends[1]:+.3f}]")
    row(45,t["category"])
    row(44, "≤ -2.0" if i==0 else "≥ +2.0")
    for v in [avg,sd,half]+ends:
        row(49, f"{abs(v):.6f}")
    for v in [avg,sd]+ends:
        assert f"{v:.6f}" in rc
    out["primary"][key] = dict(mean_pp=avg, sd_pp=sd, half_pp=half, ci95_pp=ends,
                                criterion=ok, category=t["category"])
    x4 = [float(100*Fraction(dev["metrics"][key]["exact_fraction_delta"]))]+xs
    a4, sd4, _, ends4 = ci(x4,3.18245)
    row(55+i, *[f"{v:+.3f}" for v in x4+[a4]+ends4])
    for v in x4+[a4,sd4]+ends4:
        assert f"{v:.4f}" in rc
    out["auxiliary_n4"][key] = dict(seeds_pp=x4, mean_pp=a4, sd_pp=sd4, ci95_pp=ends4)
flags = [out["primary"][key]["criterion"] for key in keys]
assert flags == [False, True] == [r["aggregate"]["cluster_upper_le_minus2"],r["aggregate"]["contact_lower_ge_plus2"]]
assert all(flags) is r["aggregate"]["both_practical_directions"] is False
out["both_practical_directions"] = all(flags)
row(48, f"{out['primary'][keys[0]]['ci95_pp'][0]+2:.3f}")
out["paired_frame_sd_range_pp"] = extent(frame_sd,2)
row(73,extent(frame_sd,2))
for i,z in enumerate(grids):
    vs = samples[z]
    t = m["seed_summary"]["metrics"][z]
    values = vs + [mean(vs),stdev(vs)]
    for a,b in zip(values,t["seed_values"]+[t["seed_mean"],t["seed_sd"]]):
        same(a,b)
        assert f"{a:.6f}" in mc
    row(64+i, z.replace("x","×"), *[f"{x:.6f}" for x in values])
    for v in values[:-1]:
        row(69, f"{abs(v):.6f}")
    row(80,extent(ratios[z],2))
    assert max(vs)<0 and len(indices[z]) == 600
    out["auxiliary_M"][z] = dict(seed_differences=vs, mean=mean(vs), sd=stdev(vs),
                                   S0_over_SR=extent(ratios[z],2), above_one=sum(v>1 for v in indices[z]))
assert qc_count == 18
out["qc_pass"] = qc_count
out["frame_grid_values"] = sum(map(len,indices.values()))
out["above_one"] = sum(o["above_one"] for o in out["auxiliary_M"].values())
out["max_M_print"] = f"{max(map(max,indices.values())):.4f}"
assert [out["auxiliary_M"][z]["above_one"] for z in grids] == [8,78,1]
row(81, f'{out["frame_grid_values"]:,}', str(out["above_one"]), out["max_M_print"])
out["M_frame_sd_range"] = extent(mix_sd,3)
row(80,extent(mix_sd,3))
ledger = {}
for t in read(V / "findings.json")["findings"]:
    ident = t["id"]
    if ident.startswith(("MXB2P-", "MXB2R-", "MB2RS-", "MB2MX-", "MGN-")):
        ledger[ident] = [t["severity"],t["status"],(t.get("claimed_fixed_sha") or "")[:9]]
assert len(ledger) == 22
assert {k for k,v in ledger.items() if v[1]=="claimed_fixed" and v[2]=="67878c1fe"} == {
    "MB2RS-P"+i for i in ("201","202","301","302")}
assert sum(v[1]=="open" for v in ledger.values()) == 18
out["ledger_at_pin"] = ledger
out["checks"] = "PASS"
sys.stdout.buffer.write((json.dumps(out, ensure_ascii=False, indent=2, allow_nan=False)+"\n").encode("utf8"))
