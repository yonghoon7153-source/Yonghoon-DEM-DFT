#!/usr/bin/env python3
"""Independent Stage-1 recomputation and audit from kgy_END_0 raw records (Q1).

Reads ONLY kgy_END_0 raw archives, stage1_plan/meta/state, rank.json,
stage1_reading_2026_12_30.json, and checks.out — zero imports from repo tools.
"""
from __future__ import annotations

import collections
import gzip
import hashlib
import itertools
import json
import math
import os
from typing import Any

import numpy as np
from scipy.optimize import linprog

REPO = os.environ.get("HC_REPO_DIR", ".")
STAGE1_DIR = os.path.join(REPO, "db/raw/li2s_cathode_doping_stage1_2026_12_28")
KGY_DIR = os.path.join(STAGE1_DIR, "kgy_END_0")
RANK_PATH = os.path.join(STAGE1_DIR, "read/rank.json")
READING_PATH = os.path.join(REPO, "db/properties/li2s_cathode_doping_stage1_reading_2026_12_30.json")
CHECKS_OUT_PATH = os.path.join(REPO, "kb/reviews/claude_HC_repro_2026_12_30/checks.out")

GPA_A3_TO_EV = 6.241509e-3
KB_EV = 8.617333262e-5
G2_TREF = 773.0
G2_XREF = 0.02
G2_FORMULA = KB_EV * G2_TREF * math.log(1.0 / G2_XREF)
G2_LITERAL = 0.261
VOL_LO, VOL_HI = 1.0 / 1.5, 1.5
LI2S_ID = "mp-1153"


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def pressure_and_sdev(stress_gpa: list[list[float]]) -> tuple[float, float]:
    s = np.asarray(stress_gpa, dtype=float)
    p = float(-np.trace(s) / 3.0)
    dev = s + p * np.eye(3)
    sdev = float(np.sqrt(np.sum(dev * dev)))
    return p, sdev


def chemsys_of(comp: dict[str, int]) -> str:
    return "-".join(sorted(comp.keys()))


def parse_family_comp(key: str, site: str, kv: int, n: int = 3) -> dict[str, int]:
    el = key.split("_")[0]
    if el == "Cu+I":
        return {"Li": 2 * n**3 - kv - 1, "S": n**3 - 1, "Cu": 1, "I": 1}
    if site == "8c":
        return {"Li": 2 * n**3 - kv - 1, "S": n**3, el: 1}
    if site == "4b":
        return {"Li": 2 * n**3 - kv, "S": n**3, el: 1}
    if site == "4a":
        return {"Li": 2 * n**3 - kv, "S": n**3 - 1, el: 1}
    raise ValueError(f"Unknown site {site} for {key}")


def solve_hull_lp(target: dict[str, int], phases: list[dict[str, Any]]) -> tuple[float, list[dict[str, Any]]]:
    use = [p for p in phases if set(p["counts"]).issubset(target.keys())]
    els = sorted(target.keys())
    c = np.array([p["e_fu"] for p in use], dtype=float)
    a_eq = np.array([[p["counts"].get(e, 0) for p in use] for e in els], dtype=float)
    b_eq = np.array([target[e] for e in els], dtype=float)
    res = linprog(c, A_eq=a_eq, b_eq=b_eq, bounds=[(0.0, None)] * len(use), method="highs")
    if res.status != 0:
        raise RuntimeError(f"LP failed for {target}: {res.message}")
    win = []
    for p, alpha in zip(use, res.x):
        if alpha > 1e-9:
            win.append({"name": p["name"], "material_id": p["material_id"], "formula": p["formula"], "alpha": float(alpha)})
    win.sort(key=lambda d: d["name"])
    return float(res.fun), win


def build_lp_phase_sets(
    plan: dict[str, Any],
    phase_recs: dict[str, dict[str, Any]],
    host_e: float,
    apply_vol_guard: bool = True,
) -> dict[str, list[dict[str, Any]]]:
    ph_info = {}
    for pid, r in phase_recs.items():
        cnt = collections.Counter(r["symbols"])
        n_fu = int(r["n_fu"])
        red = {e: c // n_fu for e, c in cnt.items()}
        assert all(c * n_fu == cnt[e] for e, c in red.items()), f"Non-integer n_fu for {pid}"
        vr = float(r["volume_ratio"])
        vol_bad = not (VOL_LO <= vr <= VOL_HI)
        ph_info[pid] = {
            "material_id": pid,
            "formula": r["formula"],
            "name": f"{r['formula']}__{pid}",
            "counts": red,
            "n_fu": n_fu,
            "nat": len(r["symbols"]),
            "state": r["state"],
            "e_fu": float(r["energy"]["value"]) / n_fu if r["state"] == "ok" else None,
            "volume_ratio": vr,
            "vol_bad": vol_bad,
        }

    out = {}
    for cs, pids in plan["phases_of"].items():
        best_by_formula: dict[str, dict[str, Any]] = {}
        for pid in pids:
            info = ph_info[pid]
            if pid == LI2S_ID:
                cand = dict(info, name="Li2S__host_uma", e_fu=host_e)
            else:
                if apply_vol_guard and info["vol_bad"]:
                    continue
                if info["state"] != "ok":
                    continue
                cand = info
            prev = best_by_formula.get(cand["formula"])
            if prev is None or (cand["e_fu"], cand["name"]) < (prev["e_fu"], prev["name"]):
                best_by_formula[cand["formula"]] = cand
        out[cs] = sorted(best_by_formula.values(), key=lambda x: x["name"])
    return out


def tie_groups_leader(rows: list[dict[str, Any]], tol: float = 0.05) -> list[list[dict[str, Any]]]:
    s = sorted(rows, key=lambda r: (r["E_eff"], r["element"]))
    groups: list[list[dict[str, Any]]] = []
    for r in s:
        if groups and (r["E_eff"] - groups[-1][0]["E_eff"] < tol):
            groups[-1].append(r)
        else:
            groups.append([r])
    return groups


def tie_groups_chain(rows: list[dict[str, Any]], tol: float = 0.05) -> list[list[dict[str, Any]]]:
    s = sorted(rows, key=lambda r: (r["E_eff"], r["element"]))
    groups: list[list[dict[str, Any]]] = []
    for r in s:
        if groups and (r["E_eff"] - groups[-1][-1]["E_eff"] < tol):
            groups[-1].append(r)
        else:
            groups.append([r])
    return groups


def main() -> None:
    print("=" * 78)
    print("Q1 INDEPENDENT STAGE-1 RECOMPUTATION & AUDIT (from kgy_END_0 raw records)")
    print("=" * 78)

    # 1. SHA256SUMS
    print("\n[1] SHA256SUMS & ARTIFACT INTEGRITY VERIFICATION")
    reading = json.load(open(READING_PATH, encoding="utf-8"))
    rank_json = json.load(open(RANK_PATH, encoding="utf-8"))
    sums_path = os.path.join(KGY_DIR, "SHA256SUMS")
    sums_sha = sha256_file(sums_path)
    rank_sha = sha256_file(RANK_PATH)
    print(f"  kgy_END_0/SHA256SUMS sha256 = {sums_sha} | matches reading: {sums_sha == reading['원자료']['묶음_SHA256SUMS_sha256']}")
    print(f"  read/rank.json       sha256 = {rank_sha} | matches reading: {rank_sha == reading['원자료']['판독_sha256']}")
    n_ok_hash, n_tot_hash = 0, 0
    for ln in open(sums_path, encoding="utf-8"):
        want, fn = ln.rstrip("\n").split("  ", 1)
        got = sha256_file(os.path.join(KGY_DIR, fn))
        ok = got == want
        n_tot_hash += 1
        n_ok_hash += int(ok)
        print(f"  {'OK  ' if ok else 'FAIL'} {fn:20s} {got[:16]}...")
    print(f"  Total SHA256SUMS matched: {n_ok_hash}/{n_tot_hash}")

    # 2. Load raw files
    plan = json.load(open(os.path.join(KGY_DIR, "stage1_plan.json"), encoding="utf-8"))
    meta = json.load(open(os.path.join(KGY_DIR, "stage1_meta.json"), encoding="utf-8"))
    state = json.load(open(os.path.join(KGY_DIR, "state.json"), encoding="utf-8"))
    print(f"\n[2] RUN METADATA: stage={state['stage']} left={state['left']} n_records={state['n_records']} used_h={state['used_h']}")
    print(f"  manifest_sha256={meta['manifest_sha256']}")
    print(f"  plan_sha256    ={meta['plan_sha256']}")

    host_rec = None
    ctl_recs: dict[str, dict[str, Any]] = {}
    phase_recs: dict[str, dict[str, Any]] = {}
    with gzip.open(os.path.join(KGY_DIR, "phases.jsonl.gz"), "rt", encoding="utf-8") as fh:
        for ln in fh:
            r = json.loads(ln)
            if r["kind"] == "host":
                host_rec = r
            elif r["kind"] == "ctl":
                ctl_recs[r["task"]] = r
            elif r["kind"] == "phase":
                phase_recs[r["material_id"]] = r

    cfg_by_fam: dict[str, list[dict[str, Any]]] = collections.defaultdict(list)
    cfg_by_task: dict[str, dict[str, Any]] = {}
    n_cfg = 0
    with gzip.open(os.path.join(KGY_DIR, "configs.jsonl.gz"), "rt", encoding="utf-8") as fh:
        for ln in fh:
            r = json.loads(ln)
            n_cfg += 1
            fam = r["task"].split(":")[1]
            cfg_by_fam[fam].append(r)
            cfg_by_task[r["task"]] = r

    cs_recs: dict[str, dict[str, Any]] = {}
    rel_recs: dict[str, dict[str, Any]] = {}
    with gzip.open(os.path.join(KGY_DIR, "released.jsonl.gz"), "rt", encoding="utf-8") as fh:
        for ln in fh:
            r = json.loads(ln)
            if r["kind"] == "cs":
                cs_recs[r["task"]] = r
            elif r["kind"] == "rel":
                rel_recs[r["task"]] = r

    path_recs: dict[str, dict[str, Any]] = {}
    with gzip.open(os.path.join(KGY_DIR, "paths.jsonl.gz"), "rt", encoding="utf-8") as fh:
        for ln in fh:
            r = json.loads(ln)
            path_recs[r["task"]] = r

    total_loaded = 1 + len(ctl_recs) + len(phase_recs) + n_cfg + len(cs_recs) + len(rel_recs) + len(path_recs)
    print(
        f"  Loaded records: host=1, ctl={len(ctl_recs)}, phase={len(phase_recs)}, cfg={n_cfg}, "
        f"cs={len(cs_recs)}, rel={len(rel_recs)}, neb={len(path_recs)} => total={total_loaded} (state.json={state['n_records']})"
    )

    # Extract a_uma from ctl:undoped S-S min distance (independent of manifest.json)
    und_pos = np.asarray(ctl_recs["ctl:undoped"]["positions_A"], dtype=float)
    d_s = np.linalg.norm(und_pos[54:, None, :] - und_pos[None, 54:, :], axis=2)
    a_uma = float(np.sqrt(2.0) * d_s[d_s > 0.1].min())
    v_prim_uma = a_uma**3 / 4.0
    v0_333 = 27.0 * v_prim_uma
    v0_444 = 64.0 * v_prim_uma

    ratios_vb = []
    for bucket in ("ranked", "out_of_ranking", "isoelectronic", "references", "internal"):
        for row in rank_json["ranking"][bucket]:
            key = f"{row['element']}_{row['state']}"
            st = rank_json["states"][key]
            if st["E1_cell"] == 3 and abs(row["G3"]["P_GPa"]) > 0.1:
                corr = st["E1_raw"]["value"] - st["E1_corr_333"]["value"]
                ratios_vb.append(2.0 * corr / (row["G3"]["P_GPa"] ** 2 * GPA_A3_TO_EV))
    vb_mean = float(np.mean(ratios_vb))
    vb_spread = float(np.max(ratios_vb) - np.min(ratios_vb))
    b0_uma_inferred = v0_333 / vb_mean
    print(f"  a_uma (from ctl:undoped S-S) = {a_uma:.6f} A | V0_333 = {v0_333:.4f} A3 | V0_444 = {v0_444:.4f} A3")
    print(f"  V0_333/B0_uma consistency across {len(ratios_vb)} states: mean={vb_mean:.9f}, max-min={vb_spread:.3e} => B0_uma={b0_uma_inferred:.6f} GPa")

    # 3. Reference phases & volume rule
    print("\n[3] REFERENCE PHASES & VOLUME-RULE AUDIT (930 phases)")
    host_e = float(host_rec["energy"]["value"])
    und_e_fu = float(ctl_recs["ctl:undoped"]["energy"]["value"]) / 27.0
    mp1153_e_fu = float(phase_recs[LI2S_ID]["energy"]["value"]) / int(phase_recs[LI2S_ID]["n_fu"])
    print(f"  host:Li2S={host_e:.9f} eV/fu | ctl:undoped/27={und_e_fu:.9f} (diff={und_e_fu - host_e:.3e}) | mp-1153={mp1153_e_fu:.9f} (diff={mp1153_e_fu - host_e:.3e})")
    non_ok_phases = [pid for pid, r in phase_recs.items() if r["state"] != "ok"]
    vol_dropped = sorted(
        [(pid, r["formula"], r["volume_ratio"], r["energy"]["value"] / r["n_fu"], r["n_fu"], len(r["symbols"]))
         for pid, r in phase_recs.items() if not (VOL_LO <= r["volume_ratio"] <= VOL_HI)]
    )
    near_vol = sorted(
        [(pid, r["formula"], r["volume_ratio"])
         for pid, r in phase_recs.items()
         if (VOL_LO <= r["volume_ratio"] <= VOL_HI) and (r["volume_ratio"] < 0.75 or r["volume_ratio"] > 1.35)],
        key=lambda x: abs(x[2] - 1.0), reverse=True
    )
    print(f"  Non-ok phases: {len(non_ok_phases)} ({non_ok_phases})")
    print(f"  Volume-dropped phases ({len(vol_dropped)}):")
    for pid, form, vr, efu, nfu, nat in vol_dropped:
        print(f"    {pid:12s} formula={form:8s} vol_ratio={vr:.6f} e_fu={efu:.6f} eV/fu (n_fu={nfu}, nat={nat})")
    print("  Nearest KEPT phases to volume-guard bounds [0.667, 1.500] (top 8):")
    for pid, form, vr in near_vol[:8]:
        print(f"    {pid:12s} formula={form:8s} vol_ratio={vr:.6f}")

    lp_sets_guard = build_lp_phase_sets(plan, phase_recs, host_e, apply_vol_guard=True)
    lp_sets_noguard = build_lp_phase_sets(plan, phase_recs, host_e, apply_vol_guard=False)

    # 4. Recompute E1 for ALL 48 states (guard vs no-guard, 3x3x3 and 4x4x4)
    print("\n[4] INDEPENDENT E1 RECOMPUTATION (ALL 48 STATES, 3x3x3 + 4x4x4, GUARD vs NO-GUARD)")
    all_rows = []
    for f in plan["families"]:
        all_rows.append({"key": f["key"], "el": f["key"].split("_")[0], "group": f["group"], "site": f["site"], "kv": f["k_V"], "is_ref": False})
    for key, el, site, kv in [
        ("Se_4a", "Se", "4a", 0),
        ("Cu+I_8c+4a", "Cu+I", "8c+4a", 1),
        ("Zr_8c", "Zr", "8c", 3),
        ("Zr_4b", "Zr", "4b", 4),
    ]:
        all_rows.append({"key": key, "el": el, "group": "ref", "site": site, "kv": kv, "is_ref": True})

    state_recomp: dict[str, dict[str, Any]] = {}
    vol_guard_impacts = []
    max_e1raw_diff = 0.0
    max_e1corr3_diff = 0.0
    max_e1corr4_diff = 0.0

    for row in all_rows:
        key = row["key"]
        if row["is_ref"]:
            cstar = ctl_recs[f"ctl:{key}"]
            cstar_orbit = None
            n_ok = n_flagged = n_failed = None
        else:
            recs = cfg_by_fam[key]
            ok_recs = [r for r in recs if r["state"] == "ok"]
            ok_recs.sort(key=lambda r: (r["energy"]["value"], r["task"]))
            cstar = ok_recs[0]
            cstar_orbit = cstar["task"].split(":", 2)[2]
            n_ok = len(ok_recs)
            n_flagged = sum(1 for r in recs if r["state"] == "flagged")
            n_failed = sum(1 for r in recs if r["state"] == "failed")

        comp3 = parse_family_comp(key, row["site"], row["kv"], n=3)
        cs = chemsys_of(comp3)
        e_cell3 = float(cstar["energy"]["value"])
        p3, sd3 = pressure_and_sdev(cstar["stress_GPa"])
        g3_flag = (abs(p3) > 1.5) or (sd3 > 1.0)
        corr3 = p3 * p3 * vb_mean / 2.0 * GPA_A3_TO_EV

        emin_g, win_g = solve_hull_lp(comp3, lp_sets_guard[cs])
        e1_raw3_g = e_cell3 - emin_g
        e1_corr3_g = e1_raw3_g - corr3

        emin_ng, win_ng = solve_hull_lp(comp3, lp_sets_noguard[cs])
        e1_raw3_ng = e_cell3 - emin_ng
        e1_corr3_ng = e1_raw3_ng - corr3

        if abs(e1_raw3_g - e1_raw3_ng) > 1e-9 or [w["material_id"] for w in win_g] != [w["material_id"] for w in win_ng]:
            vol_guard_impacts.append((key, e1_corr3_g, e1_corr3_ng, e1_corr3_ng - e1_corr3_g,
                                      [(w["name"], round(w["alpha"], 4)) for w in win_g],
                                      [(w["name"], round(w["alpha"], 4)) for w in win_ng]))

        cs4_task = f"cs:{key}@4"
        e1_raw4_g = e1_corr4_g = p4 = sd4 = None
        if cs4_task in cs_recs and cs_recs[cs4_task]["state"] == "ok":
            r4 = cs_recs[cs4_task]
            comp4 = parse_family_comp(key, row["site"], row["kv"], n=4)
            p4, sd4 = pressure_and_sdev(r4["stress_GPa"])
            corr4 = p4 * p4 * (vb_mean * 64.0 / 27.0) / 2.0 * GPA_A3_TO_EV
            emin4_g, _ = solve_hull_lp(comp4, lp_sets_guard[cs])
            e1_raw4_g = float(r4["energy"]["value"]) - emin4_g
            e1_corr4_g = e1_raw4_g - corr4

        rj_st = rank_json["states"][key]
        use_cell = 4 if (g3_flag and e1_corr4_g is not None) else 3
        e1_raw_used = e1_raw4_g if use_cell == 4 else e1_raw3_g
        e1_corr_used = e1_corr4_g if use_cell == 4 else e1_corr3_g
        max_e1raw_diff = max(max_e1raw_diff, abs(e1_raw_used - rj_st["E1_raw"]["value"]))
        max_e1corr3_diff = max(max_e1corr3_diff, abs(e1_corr3_g - rj_st["E1_corr_333"]["value"]))
        if use_cell == 4:
            for bk in ("ranked", "out_of_ranking", "isoelectronic", "references", "internal"):
                for rr in rank_json["ranking"][bk]:
                    if rr["element"] == row["el"] and row["site"] in rr["states_E1_corr"]:
                        max_e1corr4_diff = max(max_e1corr4_diff, abs(e1_corr4_g - rr["states_E1_corr"][row["site"]]["value"]))

        state_recomp[key] = {
            **row,
            "cstar_orbit": cstar_orbit,
            "e_cell3": e_cell3,
            "P3": p3,
            "sd3": sd3,
            "g3_flag": g3_flag,
            "E1_raw_333": e1_raw3_g,
            "E1_corr_333": e1_corr3_g,
            "E1_raw_444": e1_raw4_g,
            "E1_corr_444": e1_corr4_g,
            "P4": p4,
            "sd4": sd4,
            "E1_used_cell": use_cell,
            "E1_corr_used": e1_corr_used,
            "E1_corr_333_noguard": e1_corr3_ng,
            "winner_333": win_g,
            "n_ok": n_ok,
            "n_flagged": n_flagged,
            "n_failed": n_failed,
        }

    print(f"  Parity vs rank.json across all 48 states: max |dE1_raw|={max_e1raw_diff:.3e} eV | max |dE1_corr_333|={max_e1corr3_diff:.3e} eV | max |dE1_corr_444|={max_e1corr4_diff:.3e} eV")

    print(f"\n  Impact of DROPPING vs KEEPING the 2 volume-rule phases (mp-639751 I, mp-998864 Br): {len(vol_guard_impacts)} states affected")
    for key, eg, eng, diff, wg, wng in vol_guard_impacts:
        t_g = 1 if eg <= G2_FORMULA else (2 if eg <= 1.0 else 3)
        t_ng = 1 if eng <= G2_FORMULA else (2 if eng <= 1.0 else 3)
        print(f"    {key:12s} E1_corr(guard)={eg:.4f} (L{t_g}) vs E1_corr(no-guard)={eng:.4f} (L{t_ng}) | delta={diff:+.4f} eV")
        print(f"      guard winner   : {wg}")
        print(f"      no-guard winner: {wng}")

    print("\n  4x4x4 vs 3x3x3 E1_corr for ALL 11 states with cs:*@4 records:")
    print(f"  {'State':10s} {'G3?':4s} {'E1_c(3x3x3)':>12s} {'E1_c(4x4x4)':>12s} {'Delta(4-3)':>11s} {'Tier3->Tier4':>13s} {'P3':>7s} {'P4':>7s}")
    for key, s in sorted(state_recomp.items()):
        if s["E1_corr_444"] is not None:
            t3 = 1 if s["E1_corr_333"] <= G2_FORMULA else (2 if s["E1_corr_333"] <= 1.0 else 3)
            t4 = 1 if s["E1_corr_444"] <= G2_FORMULA else (2 if s["E1_corr_444"] <= 1.0 else 3)
            print(
                f"  {key:10s} {str(s['g3_flag']):4s} {s['E1_corr_333']:12.6f} {s['E1_corr_444']:12.6f} "
                f"{s['E1_corr_444'] - s['E1_corr_333']:+11.6f} {'L'+str(t3)+' -> L'+str(t4):>13s} {s['P3']:7.3f} {s['P4']:7.3f}"
            )

    by_el: dict[str, dict[str, dict[str, Any]]] = collections.defaultdict(dict)
    for key, s in state_recomp.items():
        by_el[s["el"]][s["site"]] = s

    print("\n  ELEMENT-LEVEL E1_corr, 8c vs 4b WINNER, |dE|<0.10 FLAG, AND LAYER ASSIGNMENT (all 32 elements):")
    print(f"  {'El':5s} {'Grp':8s} {'Win':6s} {'kV':2s} {'E1_corr':>9s} {'AltSite':>9s} {'|dE_site|':>9s} {'Undet?':6s} {'L(f)':4s} {'L(lit)':6s} {'G3?':4s} {'DistTo1.0':>10s}")
    near_cutoff_excluded = []
    near_cutoff_included = []
    for el, stmap in sorted(by_el.items(), key=lambda kv: min(v["E1_corr_used"] for v in kv[1].values())):
        ks = sorted(stmap.keys(), key=lambda sk: (stmap[sk]["E1_corr_used"], sk))
        win_s = stmap[ks[0]]
        alt_val = stmap[ks[1]]["E1_corr_used"] if len(ks) > 1 else None
        de_site = (alt_val - win_s["E1_corr_used"]) if alt_val is not None else None
        undet = (de_site is not None) and (de_site < 0.10)
        e1v = win_s["E1_corr_used"]
        tf = 1 if e1v <= G2_FORMULA else (2 if e1v <= 1.0 else 3)
        tl = 1 if e1v <= G2_LITERAL else (2 if e1v <= 1.0 else 3)
        dist1 = e1v - 1.0
        alt_str = f"{alt_val:9.4f}" if alt_val is not None else "      ---"
        de_str = f"{de_site:9.4f}" if de_site is not None else "      ---"
        print(
            f"  {el:5s} {win_s['group']:8s} {ks[0]:6s} {win_s['kv']:2d} {e1v:9.4f} {alt_str} {de_str} "
            f"{str(undet):6s} L{tf:<3d} L{tl:<5d} {str(win_s['g3_flag']):4s} {dist1:+10.4f}"
        )
        if win_s["kv"] >= 1 and 1.0 < e1v <= 1.35:
            near_cutoff_excluded.append((el, win_s["group"], ks[0], win_s["kv"], e1v, dist1))
        if win_s["kv"] >= 1 and 0.70 <= e1v <= 1.0:
            near_cutoff_included.append((el, win_s["group"], ks[0], win_s["kv"], e1v, dist1))

    print("\n  BOUNDARY SENSITIVITY AROUND 1.0 eV CUTOFF (vs R3 |dE1| <= 0.15 eV):")
    print("  Included (Layer 2) within 0.30 eV BELOW 1.0 eV:")
    for item in near_cutoff_included:
        print(f"    {item[0]:5s} ({item[1]:8s}, {item[2]:5s}, kV={item[3]}): E1_corr={item[4]:.4f} eV (margin below 1.0 = {-item[5]:.4f} eV)")
    print("  Excluded (Layer 3) within 0.35 eV ABOVE 1.0 eV:")
    for item in near_cutoff_excluded:
        print(f"    {item[0]:5s} ({item[1]:8s}, {item[2]:5s}, kV={item[3]}): E1_corr={item[4]:.4f} eV (margin above 1.0 = {+item[5]:.4f} eV)")

    # 5. E2, E3, E_eff recomputation in 3x3x3 and 4x4x4
    print("\n[5] INDEPENDENT E2, E3_escape_min, E3_far_KRA, E_eff RECOMPUTATION (3x3x3 & 4x4x4)")

    def compute_e2_e3(key: str, n: int) -> dict[str, Any]:
        if n == 3:
            if state_recomp[key]["is_ref"]:
                e_base = float(ctl_recs[f"ctl:{key}"]["energy"]["value"])
            else:
                ok_recs = sorted([r for r in cfg_by_fam[key] if r["state"] == "ok"], key=lambda r: (r["energy"]["value"], r["task"]))
                e_base = float(ok_recs[0]["energy"]["value"])
        else:
            r4 = cs_recs.get(f"cs:{key}@4")
            if r4 is None or r4["state"] != "ok":
                return {}
            e_base = float(r4["energy"]["value"])

        rels = [r for t, r in rel_recs.items() if t.startswith(f"rel:{key}@{n}:")]
        ok_rels = [r for r in rels if r["state"] == "ok"]
        if not rels:
            return {"no_rel": True}
        e2 = None
        e2_flags = []
        rel_win = None
        if len(ok_rels) == len(rels):
            ok_rels.sort(key=lambda r: (r["energy"]["value"], r["w"]))
            rel_win = ok_rels[0]
            e2 = e_base - float(rel_win["energy"]["value"])
            if e2 > 0:
                e2_flags.append("E2>0_search_incomplete")
        else:
            e2_flags.append(f"non_ok_rel({len(rels)-len(ok_rels)}/{len(rels)})")

        esc_paths = [r for t, r in path_recs.items() if t.startswith(f"neb:{key}@{n}:escape:")]
        far_paths = [r for t, r in path_recs.items() if t.startswith(f"neb:{key}@{n}:far:")]
        fs_paths = [r for t, r in path_recs.items() if t.startswith(f"neb:{key}@{n}:first_shell:")]

        esc_min = None
        esc_flags = []
        if esc_paths:
            if all(r["state"] == "ok" for r in esc_paths):
                esc_min = min(float(r["profile"]["escape"]["value"]) for r in esc_paths)
            else:
                esc_flags = sorted({f for r in esc_paths for f in (r.get("flags") or [r["state"]]) if r["state"] != "ok"})
        far_kra = None
        far_asym = None
        far_flags = []
        if far_paths:
            fr = far_paths[0]
            if fr["state"] == "ok":
                far_kra = float(fr["profile"]["KRA"]["value"])
                far_asym = float(fr["profile"]["asym_eV"])
            else:
                far_flags = list(fr.get("flags") or [fr["state"]])

        e_eff = None
        trap = None
        if e2 is not None and far_kra is not None:
            trap = -e2 + far_kra
            if esc_paths:
                if esc_min is not None:
                    e_eff = max(esc_min, trap)
            else:
                e_eff = trap

        return {
            "e_base": e_base,
            "E2": e2,
            "e2_flags": e2_flags,
            "n_rel": len(rels),
            "rel_win_w": rel_win["w"] if rel_win else None,
            "rel_win_orbit": rel_win["orbit"] if rel_win else None,
            "n_esc": len(esc_paths),
            "E3_esc": esc_min,
            "esc_flags": esc_flags,
            "E3_far": far_kra,
            "far_asym": far_asym,
            "far_flags": far_flags,
            "trap_term": trap,
            "E_eff": e_eff,
            "n_fs": len(fs_paths),
        }

    TOP6 = ["Zn_8c", "Mg_8c", "Al_8c", "Ga_8c", "Br_4a", "Cl_4a"]
    print("  RANKED 6 + Zr_8c PROBE (3x3x3 vs 4x4x4):")
    print(f"  {'Key':7s} {'Cell':5s} {'E2':>9s} {'E3_esc':>9s} {'E3_far':>9s} {'farAsym':>8s} {'-E2+far':>9s} {'E_eff':>9s} {'gap(T-E)':>9s}")
    top_data: dict[int, dict[str, dict[str, Any]]] = {3: {}, 4: {}}
    for key in TOP6 + ["Zr_8c"]:
        for n in (3, 4):
            d = compute_e2_e3(key, n)
            if d and not d.get("no_rel"):
                top_data[n][key] = d
                esc_s = f"{d['E3_esc']:9.6f}" if d["E3_esc"] is not None else "   absent"
                gap_s = f"{d['trap_term'] - d['E3_esc']:+9.6f}" if (d["E3_esc"] is not None and d["trap_term"] is not None) else "      ---"
                print(
                    f"  {key:7s} {n}x{n}x{n} {d['E2']:9.6f} {esc_s} {d['E3_far']:9.6f} {d['far_asym']:8.5f} "
                    f"{d['trap_term']:9.6f} {d['E_eff']:9.6f} {gap_s}"
                )

    # Also print near-cutoff Layer-3 candidates' 3x3x3 E2/E3/E_eff (to see what would happen if they crossed into Layer 2!)
    print("\n  NEAR-CUTOFF EXCLUDED CANDIDATES (3x3x3 E2/E3/E_eff if DFT lowered E1_corr <= 1.0 eV):")
    for el, grp, site, kv, e1v, dist1 in near_cutoff_excluded:
        k = f"{el}_{site}"
        d = compute_e2_e3(k, 3)
        if d and not d.get("no_rel"):
            esc_s = f"{d['E3_esc']:.4f}" if d["E3_esc"] is not None else f"flag:{d['esc_flags']}"
            far_s = f"{d['E3_far']:.4f}" if d["E3_far"] is not None else f"flag:{d['far_flags']}"
            ee_s = f"{d['E_eff']:.4f}" if d["E_eff"] is not None else "N/A"
            e2_s = f"{d['E2']:.4f}" if d["E2"] is not None else f"flag:{d['e2_flags']}"
            print(f"    {k:10s} (E1={e1v:.4f}, +{dist1:.4f}): E2={e2_s}, E3_esc={esc_s}, E3_far={far_s}, E_eff_333={ee_s}")

    max_eeff_diff = 0.0
    for r in rank_json["ranking"]["ranked"]:
        key = f"{r['element']}_{r['state']}"
        diff = abs(top_data[4][key]["E_eff"] - r["E_eff"])
        max_eeff_diff = max(max_eeff_diff, diff)
    print(f"\n  Parity of 4x4x4 E_eff vs rank.json (ranked 6): max |dE_eff| = {max_eeff_diff:.3e} eV")

    zr4 = top_data[4]["Zr_8c"]
    print(f"  Zr_8c@4 (G4 probe): E2={zr4['E2']:.6f}, E3_esc={zr4['E3_esc']:.6f}, E3_far={zr4['E3_far']:.6f}, E_eff={zr4['E_eff']:.6f}")
    print(f"  rank.json g4 verdict: {rank_json['g4']}")

    # 6. Tie-graph & ranking algorithm audit
    print("\n[6] TIE-GRAPH & RANKING ALGORITHM AUDIT (|dE_eff| < 0.05 eV)")
    for n in (4, 3):
        rows_n = [
            {
                "element": k.split("_")[0],
                "key": k,
                "k_V": state_recomp[k]["kv"],
                "E1_corr": state_recomp[k]["E1_corr_used"],
                "E_eff": top_data[n][k]["E_eff"],
            }
            for k in TOP6
        ]
        raw_sorted = sorted(rows_n, key=lambda r: (r["E_eff"], r["element"]))
        print(f"\n  --- Cell {n}x{n}x{n} ---")
        print("  Raw E_eff order:", " < ".join(f"{r['element']}({r['E_eff']:.5f})" for r in raw_sorted))
        print("  Pairwise (col - row) dE_eff matrix (eV) [* = |d| < 0.05 tie]:")
        hdr = "         " + "".join(f"{r['element']:>10s}" for r in raw_sorted)
        print("  " + hdr)
        for r1 in raw_sorted:
            line = f"  {r1['element']:>7s}  "
            for r2 in raw_sorted:
                d = r2["E_eff"] - r1["E_eff"]
                mark = "*" if (r1["element"] != r2["element"] and abs(d) < 0.05) else " "
                line += f"{d:+9.5f}{mark}"
            print(line)

        g_lead = tie_groups_leader(rows_n, 0.05)
        g_chain = tie_groups_chain(rows_n, 0.05)
        ord_lead = [r["element"] for g in g_lead for r in sorted(g, key=lambda x: (-x["k_V"], x["E1_corr"], x["element"]))]
        ord_chain = [r["element"] for g in g_chain for r in sorted(g, key=lambda x: (-x["k_V"], x["E1_corr"], x["element"]))]
        print("  D14='leader' groups:", [[r["element"] for r in g] for g in g_lead], "-> ranked:", ord_lead)
        print("  D14='chain'  groups:", [[r["element"] for r in g] for g in g_chain], "-> ranked:", ord_chain)
        print("  Raw E_eff top-5   :", [r["element"] for r in raw_sorted[:5]], "| cutoff:", raw_sorted[5]["element"])

        if n == 4:
            br = top_data[4]["Br_4a"]["E_eff"]
            mg = top_data[4]["Mg_8c"]["E_eff"]
            al = top_data[4]["Al_8c"]["E_eff"]
            ga = top_data[4]["Ga_8c"]["E_eff"]
            cl = top_data[4]["Cl_4a"]["E_eff"]
            e1_cl = state_recomp["Cl_4a"]["E1_corr_used"]
            e1_br = state_recomp["Br_4a"]["E1_corr_used"]
            e1_cl4 = state_recomp["Cl_4a"]["E1_corr_444"]
            e1_br4 = state_recomp["Br_4a"]["E1_corr_444"]
            print("  [CRITICAL 4x4x4 BOUNDARY]:")
            print(f"    Br - Mg = {br - mg:.6f} eV (exceeds 0.05 eV leader threshold by ONLY {(br - mg - 0.05)*1000:.3f} meV!)")
            print(f"    Br - Al = {br - al:.6f} eV (< 0.05 tie!), Br - Ga = {br - ga:.6f} eV (< 0.05 tie!)")
            print(f"    Cl - Br = {cl - br:.6f} eV (< 0.05 tie!), Cl - Ga = {cl - ga:.6f} eV (> 0.05!), Cl - Al = {cl - al:.6f} eV (> 0.05!)")
            print(f"    Tie-break E1_corr_333(Br - Cl) = {e1_br - e1_cl:+.6f} eV ({(e1_br - e1_cl)*1000:.3f} meV)")
            print(f"    Tie-break E1_corr_444(Br - Cl) = {e1_br4 - e1_cl4:+.6f} eV ({(e1_br4 - e1_cl4)*1000:.3f} meV)")
            print(f"    Matches rank.json ranked order: {ord_lead == [r['element'] for r in rank_json['ranking']['ranked']]}")

    # 7. Complete anomaly census
    print("\n[7] COMPLETE ANOMALY CENSUS ACROSS kgy_END_0 (ALL 34,511 RECORDS)")
    n_cfg_ok = sum(1 for r in cfg_by_task.values() if r["state"] == "ok")
    n_cfg_flg = sum(1 for r in cfg_by_task.values() if r["state"] == "flagged")
    n_cfg_fail = sum(1 for r in cfg_by_task.values() if r["state"] == "failed")
    n_cfg_moved = sum(1 for r in cfg_by_task.values() if r.get("moved"))
    print(f"  configs (33,224): ok={n_cfg_ok}, flagged={n_cfg_flg}, failed={n_cfg_fail}, moved={n_cfg_moved}")

    e2_pos = []
    e2_all_333 = {}
    for row in all_rows:
        if row["kv"] >= 1 and not row["is_ref"]:
            d = compute_e2_e3(row["key"], 3)
            e2_all_333[row["key"]] = d
            if d.get("E2") is not None and d["E2"] > 0:
                e2_pos.append((row["key"], d["E2"]))
    print(f"  E2 > 0 ('search incomplete') among all {len(e2_all_333)} vacancy families (3x3x3): {len(e2_pos)} -> {e2_pos}")
    e2_pos_4 = [(k, d["E2"]) for k, d in top_data[4].items() if d["E2"] is not None and d["E2"] > 0]
    print(f"  E2 > 0 in 4x4x4: {len(e2_pos_4)} -> {e2_pos_4}")

    rel_non_ok = [(t, r["state"], r.get("moved"), r.get("why", [])[:1]) for t, r in sorted(rel_recs.items()) if r["state"] != "ok"]
    cs_non_ok = [(t, r["state"], r.get("moved")) for t, r in sorted(cs_recs.items()) if r["state"] != "ok"]
    print(f"  cs@4 (11): non-ok={len(cs_non_ok)}")
    print(f"  rel (120): non-ok={len(rel_non_ok)} (all flagged site_reconstructed on 4b/high-valence states)")
    by_rel_fam = collections.Counter(t.split(":")[1] for t, _, _, _ in rel_non_ok)
    print(f"    by family: {dict(sorted(by_rel_fam.items()))}")

    p_failed = [(t, r["why"]) for t, r in sorted(path_recs.items()) if r["state"] == "failed"]
    p_flagged = [(t, r.get("flags"), r.get("why")) for t, r in sorted(path_recs.items()) if r["state"] == "flagged"]
    p_far_asym = [
        (t, r["profile"]["asym_eV"], r["state"])
        for t, r in sorted(path_recs.items())
        if ":far:" in t and r["profile"].get("asym_eV") is not None and r["profile"]["asym_eV"] > 0.03
    ]
    print(f"  paths (220): ok={sum(1 for r in path_recs.values() if r['state']=='ok')}, flagged={len(p_flagged)}, failed={len(p_failed)}")
    print(f"    failed paths ({len(p_failed)}):")
    for t, why in p_failed:
        print(f"      {t} | {why}")
    flag_counts = collections.Counter(tuple(fl) for _, fl, _ in p_flagged)
    print(f"    flagged paths breakdown: {dict(flag_counts)}")
    print(f"    far paths with asym_eV > 0.03 ({len(p_far_asym)}):")
    for t, asym, st in p_far_asym:
        print(f"      {t} | asym={asym:.5f} eV | state={st}")

    print("  Ranked-6 anomaly check (3x3x3 + 4x4x4):")
    for k in TOP6:
        cf_f = state_recomp[k]["n_flagged"]
        rl_b = [t for t, r in rel_recs.items() if t.startswith(f"rel:{k}@") and r["state"] != "ok"]
        pt_b = [t for t, r in path_recs.items() if t.startswith(f"neb:{k}@") and r["state"] != "ok"]
        fa3 = top_data[3][k]["far_asym"]
        fa4 = top_data[4][k]["far_asym"]
        print(f"    {k:6s}: cfg_flagged={cf_f}, rel_non_ok={len(rl_b)}, path_non_ok={len(pt_b)}, far_asym_333={fa3:.5f}, far_asym_444={fa4:.5f}")

    # 8. Byte-for-byte reproduction of checks.out
    print("\n[8] INDEPENDENT REPRODUCTION OF kb/reviews/claude_HC_repro_2026_12_30/checks.out")
    TOP_ORD = ["Zn_8c", "Al_8c", "Ga_8c", "Mg_8c", "Cl_4a", "Br_4a"]
    nm = lambda k: k.split("_")[0]
    EDGE = (0.02, 0.05, 0.10, 0.20)

    def sz(x: float) -> str:
        x = abs(x)
        lo = 0.0
        for e in EDGE:
            if x < e:
                return f"{lo:.2f}-{e:.2f}" if lo else f"<{e:.2f}"
            lo = e
        return f">{lo:.2f}"

    sg = lambda x: ("+" if x > 0 else "-") + sz(x)
    lines = []
    lines.append("1 term that sets the key (4x4x4):")
    for k in TOP_ORD:
        d = top_data[4][k]
        esc, trap = d["E3_esc"], d["trap_term"]
        t_lbl = "binding + far hop" if (esc is None or trap > esc) else "escape"
        g_lbl = "| escape term absent" if esc is None else f"| gap between the two terms {sz(trap - esc)} eV"
        lines.append(f"   {nm(k)} {t_lbl} {g_lbl}")
    lines.append("2 change of the key, 3x3x3 -> 4x4x4 (eV):")
    for k in TOP_ORD:
        d3, d4 = top_data[3][k], top_data[4][k]
        lines.append(
            f"   {nm(k)} key {sg(d4['E_eff'] - d3['E_eff'])} | binding {sg((-d4['E2']) - (-d3['E2']))} | far hop {sg(d4['E3_far'] - d3['E3_far'])}"
        )
    for n in (3, 4):
        lines.append(f"  order by raw key, {n}x{n}x{n}: " + " < ".join(nm(k) for k in sorted(TOP_ORD, key=lambda x: top_data[n][x]["E_eff"])))
    pairs = list(itertools.combinations(TOP_ORD, 2))
    dk = lambda n, p: top_data[n][p[0]]["E_eff"] - top_data[n][p[1]]["E_eff"]
    revs = [f"{nm(x)}-{nm(y)}" for x, y in pairs if dk(3, (x, y)) * dk(4, (x, y)) < 0 and min(abs(dk(3, (x, y))), abs(dk(4, (x, y)))) > 0.05]
    lines.append(f"  pairs apart by more than 0.05 eV in both cells that reverse: {revs or 'none'}")
    lines.append("3 other arrangements close to the lowest (3x3x3):")
    for k in TOP_ORD:
        vs = sorted(r["energy"]["value"] for r in cfg_by_fam[k] if not r["moved"])
        cnts = " / ".join(str(sum(x - vs[0] < w for x in vs[1:])) for w in (0.05, 0.10, 0.15))
        lines.append(f"   {nm(k)} of {len(vs)} | within 0.05 / 0.10 / 0.15 eV: {cnts}")
    for n in (3, 4):
        ties = ", ".join(f"{nm(x)}-{nm(y)}" for x, y in pairs if abs(dk(n, (x, y))) < 0.05)
        lines.append(f"4 ties (< 0.05 eV), {n}x{n}x{n}: {ties}")
    c3 = {
        e: next(r for r in cfg_by_fam[f"{e}_8c"] if r["task"].endswith("|" + o))["energy"]["value"]
        for e, o in (("Mg", "V28"), ("Zn", "V27"))
    }
    c4 = {e: cs_recs[f"cs:{e}_8c@4"]["energy"]["value"] for e in ("Mg", "Zn")}
    r3 = {"Mg": rel_recs["rel:Mg_8c@3:28"]["energy"]["value"], "Zn": rel_recs["rel:Zn_8c@3:27"]["energy"]["value"]}
    r4 = {"Mg": rel_recs["rel:Mg_8c@4:65"]["energy"]["value"], "Zn": rel_recs["rel:Zn_8c@4:64"]["energy"]["value"]}
    dm = lambda x: x["Mg"] - x["Zn"]
    lines.append(f"5 (Mg - Zn) energy difference, change with the cell: lowest arrangement {sz(dm(c4) - dm(c3))} | released state {sz(dm(r4) - dm(r3))} eV")
    same_rel = (
        rel_recs["rel:Mg_8c@3:28"]["orbit"] == rel_recs["rel:Zn_8c@3:27"]["orbit"]
        and rel_recs["rel:Mg_8c@4:65"]["orbit"] == rel_recs["rel:Zn_8c@4:64"]["orbit"]
    )
    lines.append(f"  released vacancy site, same for both: {same_rel}")

    repro_txt = "\n".join(lines) + "\n"
    orig_txt = open(CHECKS_OUT_PATH, encoding="utf-8").read()
    exact_match = repro_txt == orig_txt
    print(f"  Independent recomputation reproduces checks.out byte-for-byte: {exact_match}")
    if not exact_match:
        for i, (a, b) in enumerate(itertools.zip_longest(orig_txt.splitlines(), repro_txt.splitlines()), 1):
            if a != b:
                print(f"    DIFF line {i}: orig={a!r} vs repro={b!r}")

    print("\n  Exact near-C* competing arrangements within 0.15 eV (3x3x3, for Change A audit):")
    for k in TOP_ORD:
        ok_rs = sorted([r for r in cfg_by_fam[k] if not r["moved"]], key=lambda r: r["energy"]["value"])
        e0 = ok_rs[0]["energy"]["value"]
        near = [(r["task"].split(":", 2)[2], r["energy"]["value"] - e0) for r in ok_rs[1:] if r["energy"]["value"] - e0 < 0.15]
        print(f"    {k:6s} (total ok={len(ok_rs):3d}, C*={ok_rs[0]['task'].split(':',2)[2]}): {[(o, round(de, 5)) for o, de in near]}")


if __name__ == "__main__":
    main()
