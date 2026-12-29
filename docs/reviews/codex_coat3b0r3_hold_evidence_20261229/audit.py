"""Receipt arithmetic only. Run at repository root with python -I -B. No solver imports."""
from pathlib import Path
from hashlib import sha256
import json
import math
import sys

if not __debug__:
    raise SystemExit("Use ordinary Python without -O")
base = Path("docs/data/coating_stage3b0_r3_20261229")
raw = base / "return_436862"
bar, dw = "P_bar_W", "P_dwell"
tags = ["R" + str(k) for k in range(1, 10)]
short = ["18_MU50_DT36_S404", "24_MU50_DT24H_S404", "36_MU50_DT36H_S404",
         "18_MU50_DT36H_S404", "24_MU50_DT24Q_S404", "36_MU50_DT36Q_S404",
         "36_MU50_DT36H_S202", "36_MU50_DT36H_S101", "48_MU50_DT48H_S404"]
steps = (52660, 70213, 105319, 105319, 140425, 210635, 105319, 105319, 140425)
source = ["scripts/coating_mpm_stage3b0_r3.py", "scripts/coating_mpm_impact_pilot.py",
          "docs/reviews/suyoung_u6a_gates_20261123/gap_kernel.py"]
sha = lambda p: sha256(p.read_bytes()).hexdigest()
read = lambda p: json.loads(p.read_bytes())
near = lambda a, b: math.isclose(a, b, rel_tol=1e-12, abs_tol=0.0)
core, meta, energy, lvals, neg, receipt_sha, pos, obs_ke = {}, {}, {}, {}, {}, {}, {}, {}

# No evaluated output is used to form any load, arm assignment or decision.
manifest = (raw / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines()
entries = {s[66:]: s[:64] for s in manifest}
paths = {p.relative_to(raw).as_posix() for p in raw.rglob("*") if p.is_file()}
assert set(entries) == paths - {"SHA256SUMS.txt"} and len(entries) == len(manifest) == 31
assert all(sha(raw/name) == digest for name, digest in entries.items())
assert (raw / "job_accounting.txt").read_text().strip().split() == ["436862", "COMPLETED"]
hashes = {k: sha(Path(k)) for k in source}
flags = dict(label="DEVELOPMENT_DATA_ONLY", physics_result=False, stage3_go=False,
             three_dimensional_go=False, posthoc_amendment=True, amendment_id="G3B0-R3-LA-C2")
for tag, name, count in zip(tags, short, steps):
    arm = "S3B0R3_C" + name
    d = raw/arm
    folder = d/"attempt_1"
    record = read(d/"attempt_1.record_hashes.json")
    latest = {r["file"]: r["sha256"] for r in record["writes"]}
    assert record["closed"] and set(latest) == {"arm_receipt.json", "run_record.json"}
    assert all(sha(folder/k) == h for k, h in latest.items())
    receipt_sha[arm] = latest["arm_receipt.json"]
    run, x = read(folder/"run_record.json"), read(folder/"arm_receipt.json")
    t, c, o = x["arm"], x["core_result_raw"], x["observer"]
    core[tag] = c
    assert run["arm_id"] == x["arm_id"] == c["arm_id"] == t["arm_id"] == arm and t["tag"] == tag
    assert all(x[k] == v for k, v in flags.items()) and x["smoke_test"] is False
    assert x["code_sha256"]["frozen_pins_ok"] and all(x["code_sha256"]["files"][p] == h for p,h in hashes.items())
    assert run["cause"] == "NORMAL" and x["attempt"] == run["attempt"] == 1
    assert x["input_pin"] == run["input_pin"] and not x["exception"] and not run["exception"]
    assert not x["nonfinite_records"] and x["nonfinite_dropped"] == 0
    assert x["status"] == c["status"] == "COMPLETE" and x["pinch_dwell_completed"] and c["pinch_dwell_completed"]
    assert t["seed"] == c["seed"] == int(name[-3:]) and t["cells"] == c["cells"] == int(name[:2])
    assert t["nu_exact"] == ("1/4" if tag in ("R4","R5","R6") else "1/2")
    assert t["mu"] == c["mu"] == 0.5 and t["w_ad"] == c["w_ad"] == 0
    assert c["contact_mode"] == "legacy_node" and c["se_se_normal_mode"] == "com_centerline"
    assert c["n_domain_exit"] == 0 and c["exited_disks"] == {}
    assert x["steps_done"] == t["planned_steps"] == c["steps_done"] == count
    assert abs(x["sim_time"] - t["T_tot"]) <= 1e-9
    phases = {p[0]: p[1:] for p in t["phases"]}
    assert sum(p[0] for p in phases.values()) == count
    assert o["calls_by_phase"] == {k:v[0] for k,v in phases.items()}
    assert o["real_projection_calls"] == count and o["dt_matches_phase"] and o["blade_velocity_matches_phase"]
    assert not any(o[k] for k in ("unmapped_calls","memory_errors","internal_errors","positive_rows_dropped"))
    assert all(c[k] == o["loads_observed"][k] for k in (bar,dw,bar+"_half",bar+"_double","I_pinch"))
    for suffix, w in [("", "W"), ("_half", "W_half"), ("_double", "W_double")]:
        assert o["pinch_window"][w]["full_coverage"] and o["pinch_window"][w]["max_mean"] == c[bar+suffix]
    contact = c["L_c_jn_corrected_per_disk"]
    ids = [i for i,x_i in enumerate(contact) if x_i > 0]
    assert ids == c["pinched_disk_ids_dwell_end"] and len(ids) == c["n_pinched_dwell_end"]
    assert near(math.fsum(contact), c["L_c_jn_corrected_total"])
    assert all((n>=2) == (i in ids) for i,n in enumerate(c["n_distinct_am_dir_dwell_end_per_disk"]))
    pos[tag] = (all(math.isfinite(c[k]) and c[k] > 0 for k in
                    (bar, bar+"_half", bar+"_double", dw, "L_c_jn_corrected_total"))
                and len(ids)>=1 and 0<=c["I_pinch"]<math.inf)
    # Ledger checks on stored scalars and all positive blade projection rows.
    a = c["ledger_summary"]
    lim = 1e-12 * max(a["max_w_b"], 3.166725394818511e-05)
    parts = [a["sum_pos_"+k] for k in ("se_se","st1","blade","st2")]
    total = ((parts[0]+parts[1])+parts[2])+parts[3]
    assert min(parts)>=0 and total == a["sum_pos_subproj"]
    assert parts[2] == o["sum_pos_blade_observed"]
    assert min(c[k] for k in ("min_am_jn_node","min_j_bn","min_am_jn_node_raw")) >= 0
    assert near(c["min_am_jn_node"],c["min_am_jn_node_raw"])
    assert all(a[k] for k in ("d_xfer_sign_ok","d_pl_sign_ok","d_coh_sign_ok"))
    assert min(a["cum_D_pl"],a["cum_D_xfer"]) >= -100*lim and a["cum_D_coh"] >= -lim
    assert abs(a["cum_D_coh"]) <= 1e-15 and a["cum_E_exit"] >= 0
    assert a["max_w_b"] > 0 and a["max_Pi"] <= .01*a["max_w_b"]
    for prefix in ("max_", "max_registered_"):
        vals = [a[prefix+s+"identity_rel_residual"] for s in ("step_","cum_")]
        assert 0 <= min(vals) and max(vals)<=1e-12 and near(max(vals),a[prefix+"identity_rel_residual"])
    rows = o["positive_rows"]
    seq = [row["step"] for row in rows]
    assert seq == sorted(set(seq))
    offset, positive, violations = 0, 0., 0
    for phase,(n,dt,vx,vy) in phases.items():
        group = [r for r in rows if r["phase"] == phase]
        diag = o["per_phase"][phase]
        assert diag["calls"] == n == c["blade_projection_diag"][phase]["steps"]
        assert len(group) == diag["n_w_blade_positive"]
        subtotal = 0.
        for r in group:
            assert 1<=r["phase_step"]<=n and r["step"] == offset+r["phase_step"]
            work = r["j_bt"]*vx-r["j_bn"]*vy
            w = (r["k_after"]-r["k_before"])-work
            assert work == r["w_b"] and w == r["w_blade"] > 0
            positive += w
            subtotal += w
            violations += w > 1e-12*max(abs(work),a["e_scale"])
        assert subtotal == diag["sum_w_blade_positive"]
        offset += n
    assert positive == parts[2] and violations == o["n_viol_b"]
    lvals[tag] = dict(sum_positive=total, limit=lim, blade_violations=violations,
                      passed=(total<=lim and violations==0))
    if tag in ("R7", "R8"):
        neg[tag] = (c["n_attached"]==0 and c["n_separated"]+c["n_domain_exit"]==7
                    and c["bar_theta_react_total_deg"]["eps"]==0
                    and c["per_disk_tail_am_jn_max"]==[0.]*7
                    and c["per_disk_categories"]==["SEPARATED"]*7)
    # DWELL final step start is distinct from the subsequent RELEASE start.
    assert o["ke_status"] == "OK"
    obs_ke[tag] = 100*o["ke_over_e_tot_dwell_last_step_start"]
    ke,el = c["ke_apic_release_start_per_disk"],c["u_el_release_start_per_disk"]
    kp,up = [math.fsum(v[i] for i in ids) for v in (ke,el)]
    kc,uc = math.fsum(ke),math.fsum(el)
    assert near(kp,c["ke_pinched_release_start"]) and near(kc,c["ke_release_start_cluster"])
    assert near(up,c["u_el_pinched_release_start"]) and near(uc,c["u_el_total_release_start_cluster"])
    assert near(kp/(kp+up),c["ke_over_e_tot_pinched_release_start"])
    assert near(kc/(kc+uc),c["ke_over_e_tot_release_start"])
    bins = o["dwell_series"]
    assert len(bins["mean"]) == bins["n_bins"] == 200 and sum(bins["n"]) == phases["DWELL"][0]
    tail = bins["mean"][-20:]
    energy[tag] = dict(pinched=ids, dwell_last_start_pct=obs_ke[tag],
                       release_cluster_pct=100*kc/(kc+uc), release_pinched_pct=100*kp/(kp+up),
                       release_pinched_fraction_of_cluster_KE_pct=100*kp/kc,
                       last20_dwell_bin_means_minmax=[min(tail),max(tail)],
                       pinch_W_end=o["pinch_window"]["W"]["end_time"])
    meta[tag] = dict(cells=c["cells"], nu=t["nu_exact"], seed=c["seed"], steps=count,
                     **{k:c[k] for k in (bar, dw, bar+"_half",bar+"_double","I_pinch")})

def pair(field, lower, higher):
    a,b = (core[k][field] for k in (lower,higher))
    assert a > 0 and b > 0
    frac = abs(b-a)/abs(b)
    return {"base":a, "fine":b, "rel_diff":frac, "pass":frac<=.05+1e-12}


def ladder(field, keys, floor, high=math.inf, ga_limit=.05):
    x = [core[k][field] for k in keys]
    # These positive, well scaled data have no small-denominator special cases.
    assert all(.1 < t < 1.2 for t in x)
    first, last = x[1]-x[0], x[2]-x[1]
    assert abs(last) > 1.e-10
    d1,d2 = abs(first)/abs(x[2]), abs(last)/abs(x[2])
    ratio = abs(first)/abs(last)
    ga = abs(last)<=ga_limit*abs(x[2])
    sat = max(abs(first),abs(last))<=.02*abs(x[2])
    order = first*last>0 and ratio>=.843 and d1<=.15
    decision = ga and (sat or (order and floor<=ratio<=high))
    return {"x":x,"d1_signed":first,"d2_signed":last,"d1_rel":d1,"d2_rel":d2,
            "R":ratio,"r_min":floor,"ga_ok":ga,"sat_ok":sat,"ord_ok":order,"pass":decision}


A = ("R1","R2","R3")
B = ("R2","R3","R9")
F = ("R4","R5","R6")
time = {f"{q}:{i}->{k}":pair(q,i,k) for q in (bar,dw) for i,k in zip(A,F) if i!="R1" or q==dw}
grid = {bar:ladder(bar,B,1.677),dw:ladder(dw,A,.843)}
L = all(v["passed"] for v in lvals.values())
N = all(neg.values())
nonzero = all(pos.values())
both = all(row["pass"] for row in grid.values())
five = all(row["pass"] for row in time.values())
gates = {"G3B0-R3-L":L,"G3B0-R3-NEG":N,"G3B0-R3-C":nonzero and both and five}
assert L and N and nonzero and five and not any(r["pass"] for r in grid.values())
result = lambda ok: "3B0_R3_PASS" if ok else "3B0_R3_HOLD"
verdict = result(all(gates.values()))
reasons = ["GATE_FAIL_"+k.split("-")[-1] for k,v in gates.items() if not v]
fine_grid = {q:ladder(q,F,.843) for q in (bar,dw)}
other = {bar:ladder(bar,A,.843), dw:ladder(dw,B,1.677)}
windows = {q:dict(ladder=ladder(q,B,1.677),pair_24=pair(q,"R2","R5"),pair_36=pair(q,"R3","R6"))
           for q in (bar+"_half",bar+"_double")}
seeds = {q:{key:abs(core[key][q]-core["R3"][q])/core["R3"][q] for key in ("R7","R8")}
         for q in (bar,dw)}
p18 = pair(bar,"R1","R4")
s6 = ladder(bar,B,1.677,4.108)["pass"] and ladder(dw,A,.843,1.947)["pass"]
s10 = ladder(bar,B,1.677,ga_limit=.05/1.5)["pass"]
l2 = all(v["pass"] for k,v in time.items() if k != bar+":R2->R5")
l3 = all(v["pass"] for k,v in time.items() if k.endswith("->R6"))
local = dict(S1=p18["pass"], S2=other[dw]["pass"],
             S3=all(v["pass"] for v in windows[bar+"_double"].values()),
             S4=all(v["pass"] for v in windows[bar+"_half"].values()),
             S5=all(v["pass"] for v in fine_grid.values()), S6=s6,
             S7=all(v["sum_positive"]==0 for v in lvals.values()), S8=other[bar]["pass"],
             S9=all(v<=.05 for cmp in seeds.values() for v in cmp.values()), S10=s10,
             L1=ladder(bar,B,.843)["pass"], L2=l2, L3=l3)
# S alternatives add restrictions, L alternatives replace one part only.
full = {k:result(all(gates.values()) and v) for k,v in local.items() if k.startswith("S")}
full["L1"] = result(L and N and nonzero and five and local["L1"] and grid[dw]["pass"])
for k in ("L2","L3"):
    full[k] = result(L and N and nonzero and both and local[k])
u,v,w = fine_grid[bar]["x"]
controls = dict(quarter_bar_18_to_24_pct_by_denominator={k:100*abs(v-u)/den
                 for k,den in zip(("18c","24c","36c"),(u,v,w))},
                max_registered_increment_pct=100*max(row[k] for row in grid.values() for k in ("d1_rel","d2_rel")),
                dwell_last_start_range_pct=[min(obs_ke.values()),max(obs_ke.values())],
                nearest_whole_pct=[round(min(obs_ke.values())),round(max(obs_ke.values()))],
                seed_pct_vs_404={q:{k:100*t for k,t in z.items()} for q,z in seeds.items()},
                last_pair_pct_by_window={q:100*g["d2_rel"] for q,g in
                    [(bar,grid[bar])]+[(k,z["ladder"]) for k,z in windows.items()]},
                time_step_effect_24_36_bar={k:core[k][bar]-core[i][bar] for i,k in zip(A[1:],F[1:])})
# Counterexample to inferring Euclidean distance from one projected gap.
# Two identical tilted parallelograms with centre-line n=(1,0):
# |x-y|<=.9, |y|<=.15, and their translate by (2,0).
# Every pair of points is separated along (1,-1) by >=.2/sqrt(2).
controls["projection_example"] = dict(x_gap_clamped=max(0.,2-2*(.9+.15)),
                                        distance_lower_bound=(2-2*.9)/math.sqrt(2))

# Replay checks. Read only the two fixed historical references specified in the receipts.
def flat(obj, path=()):
    if isinstance(obj, dict):
        for k,v in obj.items():
            yield from flat(v,path+(k,))
    elif isinstance(obj,list):
        for k,v in enumerate(obj):
            yield from flat(v,path+(k,))
    else:
        yield path,(type(obj).__name__,obj.hex() if isinstance(obj,float) else obj)


refs = {"R7":Path("docs/data/coating_stage3b0_r2_20261214/return_406840/S3B0R2_C36_MU50_DT36H_S202/arm_receipt.json"),
        "R8":Path("docs/data/coating_stage3b0_c0_diag_20261215/return_412184/C0D_D7_C36_DT36H_S101/diag_receipt.json")}
def projection(tag, c):
    if tag=="R7":
        return {k:v for k,v in c.items() if k not in ("elapsed_s","ms_per_step","arm_id","registration","study_scope")}
    fields = [bar,bar+"_half",bar+"_double",dw,"I_pinch","pinched_disk_ids_dwell_end",
              "n_pinched_dwell_end","L_c_jn_corrected_total","theta_react_dwell_end_deg","dwell_second_half_diag"]
    return {**{k:c[k] for k in fields}, **{k:c["blade_projection_diag"][k] for k in ("PINCH","DWELL")}}


replay = {}
for tag,p in refs.items():
    left,right = [dict(flat(projection(tag,c))) for c in (core[tag],read(p))]
    assert left == right
    replay[tag] = dict(n_compared=len(left), n_mismatches=0, reference_sha256=sha(p))

# Only now read the published summaries for comparison.
s=read(raw/"r3_summary.json")
r=read(base/"recheck_20261229.json")
for k,mm in s["arms"].items():
    assert mm["class"]=="OK" and mm["attempts"]==1 and mm["receipt_sha256"]==receipt_sha[k]
assert len(s["arms"])==9
assert all(s["code_sha256"]["files"][k] == v for k,v in hashes.items())
assert r["tool_sha256"].rstrip("\u2026") == hashes[source[0]][:16]
assert s["details"]["NEG"]==neg and all(s["details"]["L"][k]["gate_L"]==L for k in tags)
for tag,vv in replay.items():
    assert all(s["replay"][tag][k]==v for k,v in vv.items())
    assert s["replay"][tag]["mode"]=="RECORD_ONLY"
    assert all(r["replay"][tag][k]==vv[k] for k in ("n_compared","n_mismatches"))
for k in tags:
    assert r["per_arm"][k]["pinched_disk_ids_dwell_end"]==energy[k]["pinched"]
    assert 100*r["per_arm"][k]["ke_over_e_tot_dwell_last_step_start"]==obs_ke[k]
for answer,C in ((s,s["details"]["C"]),(r,r["C"])):
    assert answer["gates"]==gates and answer["reasons"]==reasons and answer["verdict"]==verdict
    assert C["nonzero_ok"]==nonzero
    for aa,bb in ((time,C["time_pairs"]),(grid,C["ladders"])):
        assert set(aa)==set(bb)
        for k,row in aa.items():
            for f,y in row.items():
                got = bb[k]["frozen"][f[:2]] if f.endswith("_signed") else bb[k][f]
                assert got==y,(k,f,got,y)
    assert len(answer["hypothetical_table"])==13
    assert {a["id"]:a["local"] for a in answer["hypothetical_table"]}==local
    assert {a["id"]:a["full"] for a in answer["hypothetical_table"]}==full
    for q in (bar,dw):
        z=answer["report_only"]["nu_quarter_ladders"][q]
        assert all(z[k]==fine_grid[q][k] for k in ("x","pass","R","d1_rel","d2_rel"))
out = dict(labels=flags,verified_files=len(entries),latest_record_hashes=2*len(tags),
           source_digests=hashes,replay=replay,arms=meta,L=lvals,NEG=neg,nonzero=pos,
           time_pairs=time,ladders=grid,gates=gates,verdict=verdict,reasons=reasons,
           alternatives_local=local,alternatives_full=full,diagnostic_18c_time=p18,
           other_ladders=other,quarter_ladders=fine_grid,window_checks=windows,energy=energy,
           controls=controls,comparisons_to_summary_and_recheck="matched")
# Match the printed values at the precision used in the gate table.
lines=(base/"README.md").read_text(encoding="utf-8").splitlines()
printed = {}
def check_printed(number, phrases):
    assert all(x in lines[number-1] for x in phrases),number
    printed[str(number)]=phrases


for line,metric in ((23,bar),(24,dw)):
    rows = [x for k,x in time.items() if k.startswith(metric+":")]
    check_printed(line,[" \u00b7 ".join(f"{x['base']:.3f} \u2192 {x['fine']:.3f}" for x in rows),
                        " \u00b7 ".join(f"{100*x['rel_diff']:.2f}" for x in rows)])
for line,metric in ((25,bar),(26,dw)):
    y = grid[metric]
    check_printed(line,[" \u2192 ".join(f"{x:.4f}" for x in y["x"]),
                        f"{100*y['d1_rel']:.2f} \u2192 **{100*y['d2_rel']:.2f} %",
                        f"R {y['R']:.2f} < {y['r_min']:.3f}"])
check_printed(28, [" \u00b7 ".join(k for k,v in local.items() if v)])
check_printed(29,[f"{100*other[dw]['d1_rel']:.2f} \u2192 {100*other[dw]['d2_rel']:.2f} %"]
              + [" \u00b7 ".join(f"{core[k][q]:.3f}" for k in ("R3","R7","R8")) for q in (bar,dw)]
              + [f"{100*max(seeds[q].values()):.0f} %" for q in (bar,dw)])
assert "40\u201359 %" in lines[32] and "5 % \uc548" in lines[38]
out["README_gate_table_tokens"]=printed
sys.stdout.buffer.write((json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+"\n").encode("ascii"))
