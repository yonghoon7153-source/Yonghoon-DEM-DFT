#!/usr/bin/env python3
"""Lid (a′) comparison on the small CPU bed (README §11) — development data, not a verdict.

DEVELOPMENT_DATA_ONLY · 개발 자료 · 판정 아님 · physics_result / stage3_go / three_dimensional_go = false.
First author 12-09 "다 권고대로": compare a wider / smoother lid ramp (a′) with the (a) lid on the same small CPU
bed before (b).  Every arm = the s8_0 run of scripts/test_suyoung_3d_bc_fix.py (8c · sz 0 · target 0.30 GPa ·
Mach 0.015 · trace every frame) with floor_bc='k_floor' and one lid setting.  Each run is its own process with
TI_CPU_MAX_NUM_THREADS=1 and OMP_NUM_THREADS=1; outputs are cached under --work, keyed by the producer / stage-4 /
additives sha256 and the run config.

Stage 1 arms (registered in README §11 before any (a′) result):
  L0   lid legacy                      (= recorded legacy s8_0 · gate G1)
  A1   lid linear  (a)                 (= recorded (a) s8_0 · gate G2)
  R1L  ramp W 1   linear               (must equal A1 except the ramp keys · gate G3)
  R15L ramp W 1.5 linear
  R2L  ramp W 2   linear
  R1S  ramp W 1   smoothstep
  R2S  ramp W 2   smoothstep
Stage 2 (only if the stage-1 rule names a candidate X):  --stage2 X  ->  A1_M0025 and X_M0025 (Mach 0.0025).

    python3 lidramp_compare.py --selftest                         # metric functions on synthetic traces (no taichi)
    VENV_PY lidramp_compare.py --dry-run                         # arms, configs, cost guess (no runs)
    VENV_PY lidramp_compare.py --work DIR --out FILE --jobs 2    # stage 1
    VENV_PY lidramp_compare.py --work DIR --out FILE --jobs 2 --stage2 R2S
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import subprocess
import sys
import time

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
SCRIPTS = REPO / "scripts"
sys.path.insert(0, str(SCRIPTS))
import test_suyoung_3d_bc_fix as T  # noqa: E402  (s8_0 config · binom_tail · lid_spike_lock cross-check)

THRESHOLDS_GPA = (0.004, 0.008, 0.012, 0.020)
LOCK_ALPHA = 0.01
LOCK_MIN = 4
N_PERM = 10000
PERM_SEED = 20261209
RAMP_KEYS = ("lid_ramp_cells", "lid_ramp_shape")
VOLATILE = ("run_s", "total_s", "steps_per_sec", "gpu_mem_after_alloc", "gpu_mem_end", "save_state_path")

BASE = dict(T.RUNS["s8_0"], floor_bc="k_floor")   # same run name / bed / config as the recorded s8_0 runs
LIN = dict(lid_bc="linear")
STAGE1 = {
    "L0": dict(lid_bc="legacy"),
    "A1": dict(LIN),
    "R1L": dict(LIN, lid_ramp_cells=1.0, lid_ramp_shape="linear"),
    "R15L": dict(LIN, lid_ramp_cells=1.5, lid_ramp_shape="linear"),
    "R2L": dict(LIN, lid_ramp_cells=2.0, lid_ramp_shape="linear"),
    "R1S": dict(LIN, lid_ramp_cells=1.0, lid_ramp_shape="smoothstep"),
    "R2S": dict(LIN, lid_ramp_cells=2.0, lid_ramp_shape="smoothstep"),
}
A_PRIME = ("R15L", "R2L", "R1S", "R2S")
STAGE2_MACH = 0.0025
STAGE2_MAX_LOAD = 120000
# Recorded values of the 12-09 layer-B runs (before_tests / after_tests / README §5) — gates G1 · G2
RECORDED = {
    "L0": dict(steps_load=3140, phi_at_target=0.47734, max_rise_mpa=82.62, q12=[17, 0, 0, 0]),
    "A1": dict(steps_load=4400, phi_at_target=0.58396, max_rise_mpa=14.18, q12=[0, 0, 4, 0]),
}
# Prediction written before any (a′) result (README §11-5 · onset hypothesis [추정]): dominant quarter of rises >= 4 MPa
PREDICT_ONSET = {"R15L": 2, "R2L": 1, "R1S": 3, "R2S": 1}

DRIVER = r"""
import json, sys
sys.path.insert(0, sys.argv[1])
import suyoung_3d_am_benchmark as bm
cfg = json.loads(sys.argv[2])
cfg["save_state_path"] = sys.argv[4]
res = bm.run_am_3way_benchmark(**cfg)
open(sys.argv[3], "w", encoding="utf-8").write(json.dumps(res, indent=2) + "\n")
"""


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


# ------------------------------------------------------------------------------------------------ metrics (pure)
def load_rows(rec):
    """Load-trace rows -> (lid height in cells above z = 0 of the grid, p_top in GPa)."""
    nx = int(rec["grid"][0])
    lx = float(rec["box_um"][0])
    rows = [r for r in rec["trace"] if r["phase"] == "load"]
    z = np.array([(float(rec["z_floor_box"]) + float(r["z_lid_um"]) / lx) * nx for r in rows], dtype=np.float64)
    pt = np.array([float(r["p_top_gpa"]) for r in rows], dtype=np.float64)
    return z, pt


def rises(rec):
    """Row-to-row p_top rise (GPa) and the lid phase of the later row: d = ceil(z) - z in [0, 1) (0 = just crossed)."""
    z, pt = load_rows(rec)
    return np.diff(pt), np.ceil(z[1:]) - z[1:]


def quarter_index(d):
    return np.minimum((np.asarray(d, dtype=np.float64) * 4.0).astype(int), 3)


def threshold_stats(dp, d, thr):
    sel = dp >= thr
    q = np.bincount(quarter_index(d[sel]), minlength=4).tolist() if sel.any() else [0, 0, 0, 0]
    n = int(sel.sum())
    first_tail = T.binom_tail(q[0], n) if n else 1.0
    qi = int(max(range(4), key=lambda i: q[i]))
    any_tail = min(1.0, 4.0 * T.binom_tail(q[qi], n)) if n else 1.0
    return dict(thr_mpa=round(thr * 1000.0, 3), n=n, quarters=q, first_quarter_tail=first_tail,
                b3_locked=bool(n >= LOCK_MIN and first_tail < LOCK_ALPHA), top_quarter=qi + 1,
                any_quarter_tail_x4=any_tail, any_quarter_locked=bool(n >= LOCK_MIN and any_tail < LOCK_ALPHA))


def quarter_means(dp, d):
    qa = quarter_index(d)
    out = []
    for i in range(4):
        s = dp[qa == i]
        out.append(dict(q=i + 1, n=int(s.size), mean_mpa=(round(1000.0 * float(s.mean()), 2) if s.size else None),
                        max_mpa=(round(1000.0 * float(s.max()), 2) if s.size else None)))
    return out


def phase_lock(dp, d, n_perm=N_PERM, seed=PERM_SEED):
    """Weighted vector strength of the positive rises over the lid phase and its permutation p (phases shuffled)."""
    w = np.maximum(dp, 0.0)
    if w.sum() <= 0.0:
        return dict(r=0.0, mean_phase=None, perm_p=1.0, n_pos=0)
    ang = 2.0 * np.pi * d

    def strength(a):
        return float(abs(np.sum(w * np.exp(1j * a))) / np.sum(w))
    r = strength(ang)
    rng = np.random.default_rng(seed)
    hits = sum(1 for _ in range(n_perm) if strength(rng.permutation(ang)) >= r)
    mean_phase = (math.atan2(float(np.sum(w * np.sin(ang))), float(np.sum(w * np.cos(ang)))) / (2.0 * np.pi)) % 1.0
    return dict(r=round(r, 6), mean_phase=round(mean_phase, 4), perm_p=(1 + hits) / (1 + n_perm), n_pos=int((w > 0).sum()))


def target_phase(rec):
    nx = int(rec["grid"][0])
    lx = float(rec["box_um"][0])
    for r in rec["trace"]:
        if r["phase"] == "load_target":
            z = (float(rec["z_floor_box"]) + float(r["z_lid_um"]) / lx) * nx
            d = math.ceil(z) - z
            return dict(d_after=round(d, 4), quarter=int(min(int(d * 4.0), 3)) + 1)
    return None


def arm_metrics(rec):
    dp, d = rises(rec)
    by_thr = [threshold_stats(dp, d, t) for t in THRESHOLDS_GPA]
    pl = phase_lock(dp, d)
    any_lock = any(s["any_quarter_locked"] for s in by_thr if s["thr_mpa"] in (4.0, 8.0))
    return dict(
        reached_target=bool(rec["reached_target"]), steps=[rec["steps_load"], rec["steps_hold"], rec["steps_unload"]],
        phi_at_target=rec.get("phi_at_target"), p_top_at_target_gpa=rec.get("p_top_at_target_gpa"),
        p_bot_at_target_gpa=rec.get("p_bot_at_target_gpa"),
        n_load_rows=int(dp.size + 1), max_rise_mpa=round(1000.0 * float(dp.max()), 2), by_threshold=by_thr,
        quarter_means=quarter_means(dp, d), phase_lock=pl, target_phase=target_phase(rec),
        lock_any=bool(any_lock or pl["perm_p"] < LOCK_ALPHA),
        dominant_quarter_ge4=by_thr[0]["top_quarter"] if by_thr[0]["n"] else None,
    )


# ------------------------------------------------------------------------------------------------ gates · rule
def gate_recorded(name, m):
    want = RECORDED[name]
    got = dict(steps_load=m["steps"][0], phi_at_target=m["phi_at_target"], max_rise_mpa=m["max_rise_mpa"],
               q12=next(s["quarters"] for s in m["by_threshold"] if s["thr_mpa"] == 12.0))
    return dict(ok=(got == want), want=want, got=got)


def gate_r1l(ja, na, jb, nb):
    """R1L (ramp W 1 linear) vs A1 (linear): same receipt after volatile / ramp keys and every common npz member."""
    a, b = json.loads(Path(ja).read_text()), json.loads(Path(jb).read_text())
    for k in VOLATILE + RAMP_KEYS + ("state_npz_sha256",):
        a.pop(k, None)
        b.pop(k, None)
    diff = sorted(k for k in set(a) | set(b) if json.dumps(a.get(k), sort_keys=True) != json.dumps(b.get(k), sort_keys=True))
    with np.load(na, allow_pickle=False) as x, np.load(nb, allow_pickle=False) as y:
        common = sorted(set(x.files) & set(y.files))
        dm = [k for k in common if not (x[k].dtype == y[k].dtype and x[k].shape == y[k].shape
                                        and np.ascontiguousarray(x[k]).tobytes() == np.ascontiguousarray(y[k]).tobytes())]
        only_b = sorted(set(y.files) - set(x.files))
    return dict(ok=(not diff and not dm and only_b == sorted(RAMP_KEYS)), receipt_diff_keys=diff[:40],
                npz_diff_members=dm, npz_only_in_r1l=only_b)


def decide(metrics, gates):
    """Development rule registered in README §11-5 (not a verdict): which (a′) arm removes the lid phase lock."""
    if not all(g["ok"] for g in gates.values()):
        return dict(status="TECH_HOLD", reasons=[k for k, g in gates.items() if not g["ok"]], candidates=[])
    a1 = metrics["A1"]["max_rise_mpa"]
    rows, cands = {}, []
    for x in A_PRIME:
        if x not in metrics:
            continue
        m = metrics[x]
        removed = not m["lock_any"]
        rows[x] = dict(removed=removed, smaller_than_a1=bool(m["max_rise_mpa"] < a1), max_rise_mpa=m["max_rise_mpa"],
                       dominant_quarter_ge4=m["dominant_quarter_ge4"], perm_p=m["phase_lock"]["perm_p"],
                       onset_prediction_quarter=PREDICT_ONSET[x],
                       onset_prediction_held=(m["dominant_quarter_ge4"] == PREDICT_ONSET[x] and m["lock_any"]))
        if removed and m["reached_target"]:
            cands.append(x)
    cands.sort(key=lambda x: (metrics[x]["max_rise_mpa"], x))
    return dict(status=("A_PRIME_CANDIDATE" if cands else "A_PRIME_NO_REMOVAL"), candidates=cands, arms=rows,
                next=("stage 2 (Mach 0.0025) for the first candidate and A1, then the first author" if cands
                      else "report to the first author: (a′) moves or shrinks the lock but does not remove it -> (b)"))


# ------------------------------------------------------------------------------------------------ runs
def code_shas():
    return {n: _sha(SCRIPTS / n) for n in ("suyoung_3d_am_benchmark.py", "suyoung_3d_stage4_dev.py", "additives.py")}


def arm_cfg(name, stage2=None):
    if name in STAGE1:
        return dict(BASE, **STAGE1[name])
    if stage2 and name in ("A1_M0025", f"{stage2}_M0025"):
        src = "A1" if name.startswith("A1_") else stage2
        return dict(BASE, **STAGE1[src], platen_mach=STAGE2_MACH, max_load_steps=STAGE2_MAX_LOAD)
    raise SystemExit(f"unknown arm {name!r}")


def ensure_run(work, name, cfg, shas):
    key = dict(arm=name, cfg=cfg, code_sha256=shas)
    tag = hashlib.sha256(json.dumps(key, sort_keys=True).encode()).hexdigest()[:16]
    base = Path(work) / f"{name}_{tag}"
    rj, rn, rk = base.with_suffix(".json"), base.with_suffix(".npz"), base.with_suffix(".key.json")
    if rj.is_file() and rn.is_file() and rk.is_file() and json.loads(rk.read_text()) == key:
        return rj, rn, None
    for p in (rj, rn, rk):
        if p.exists():
            p.unlink()
    env = dict(os.environ, TI_CPU_MAX_NUM_THREADS="1", OMP_NUM_THREADS="1")
    t0 = time.time()
    r = subprocess.run([sys.executable, "-c", DRIVER, str(SCRIPTS), json.dumps(cfg), str(rj), str(rn)],
                       capture_output=True, text=True, env=env)
    if r.returncode != 0 or not rj.is_file():
        raise RuntimeError(f"arm {name} failed rc={r.returncode}: {r.stderr[-1500:]}")
    rk.write_text(json.dumps(key, sort_keys=True, indent=1) + "\n")
    return rj, rn, round(time.time() - t0, 1)


def selftest():
    """Synthetic traces: locked rises are found, spread rises are not; 12 MPa stats = the registered b3 helper."""
    def fake(phases_of_jumps, jump_gpa, n_cells=12, rows_per_cell=20, seed=7):
        rng = np.random.default_rng(seed)
        nx, lx, zf = 20, 2.5, 0.2
        zs = np.linspace(30.0, 30.0 - n_cells, n_cells * rows_per_cell + 1)
        pt = np.cumsum(rng.normal(0.0003, 0.0005, zs.size))
        for i in range(1, zs.size):
            d = math.ceil(zs[i]) - zs[i]
            if any(abs(d - ph) < 0.5 / rows_per_cell for ph in phases_of_jumps):
                pt[i:] += jump_gpa
        trace = [dict(phase="load", z_lid_um=round((z / nx - zf) * lx, 4), p_top_gpa=round(float(p), 5))
                 for z, p in zip(zs, pt)]
        trace.append(dict(phase="load_target", z_lid_um=trace[-1]["z_lid_um"], p_top_gpa=trace[-1]["p_top_gpa"]))
        return dict(grid=[nx, nx, 24], box_um=[lx, lx, 3.0], z_floor_box=zf, trace=trace, reached_target=True,
                    steps_load=1, steps_hold=1, steps_unload=1, phi_at_target=0.5)
    bad = []
    locked = arm_metrics(fake([0.10], 0.030))
    if not (locked["lock_any"] and locked["phase_lock"]["perm_p"] < 0.01 and locked["by_threshold"][2]["quarters"][0] >= 4):
        bad.append(f"locked trace not found: {locked['phase_lock']} {locked['by_threshold'][2]}")
    if locked["dominant_quarter_ge4"] != 1:
        bad.append(f"locked trace dominant quarter {locked['dominant_quarter_ge4']} != 1")
    spread = arm_metrics(fake([0.10, 0.35, 0.60, 0.85], 0.030))
    if spread["lock_any"]:
        bad.append(f"evenly spread jumps called locked: {spread['phase_lock']} {spread['by_threshold'][:2]}")
    q3 = arm_metrics(fake([0.60], 0.015))
    if not (q3["lock_any"] and q3["dominant_quarter_ge4"] == 3):
        bad.append(f"third-quarter lock not found: {q3['dominant_quarter_ge4']} {q3['phase_lock']}")
    T.JUMP_GPA = 0.012
    for rec in (fake([0.10], 0.030), fake([0.10, 0.35, 0.60, 0.85], 0.030), fake([0.60], 0.015)):
        ref = T.lid_spike_lock(rec)
        dp, d = rises(rec)
        mine = threshold_stats(dp, d, 0.012)
        if (mine["n"], mine["quarters"], mine["b3_locked"]) != (ref["n_jumps"], ref["quarters"], ref["locked"]) \
                or abs(mine["first_quarter_tail"] - ref["tail"]) > 1e-15:
            bad.append(f"12 MPa stats differ from the registered b3 helper: {mine} vs {ref}")
    m = {k: dict(max_rise_mpa=10.0, lock_any=True, reached_target=True, dominant_quarter_ge4=PREDICT_ONSET.get(k, 3),
                 phase_lock=dict(perm_p=0.001)) for k in ("A1",) + A_PRIME}
    m["A1"]["max_rise_mpa"] = 14.18
    g_ok = {"G1": dict(ok=True), "G2": dict(ok=True), "G3": dict(ok=True)}
    if decide(m, g_ok)["status"] != "A_PRIME_NO_REMOVAL":
        bad.append("rule: all locked should give A_PRIME_NO_REMOVAL")
    m["R2S"].update(lock_any=False, max_rise_mpa=6.0)
    dd = decide(m, g_ok)
    if (dd["status"], dd["candidates"]) != ("A_PRIME_CANDIDATE", ["R2S"]):
        bad.append(f"rule: one unlocked arm should be the candidate, got {dd['status']} {dd['candidates']}")
    if decide(m, dict(g_ok, G3=dict(ok=False)))["status"] != "TECH_HOLD":
        bad.append("rule: a failed gate must give TECH_HOLD")
    for b in bad:
        print("SELFTEST FAIL", b)
    print(f"LIDRAMP_COMPARE selftest {'OK' if not bad else 'FAILED'} ({len(bad)} problems)")
    return 0 if not bad else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description="Lid (a') comparison on the small CPU bed (development data, not a verdict)")
    ap.add_argument("--work", default=None)
    ap.add_argument("--out", default=None)
    ap.add_argument("--jobs", type=int, default=2)
    ap.add_argument("--arms", default=",".join(STAGE1))
    ap.add_argument("--stage2", default=None, choices=A_PRIME)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args(argv)
    if args.selftest:
        return selftest()
    names = [a for a in args.arms.split(",") if a] if not args.stage2 else ["A1_M0025", f"{args.stage2}_M0025"]
    cfgs = {n: arm_cfg(n, args.stage2) for n in names}
    if args.dry_run:
        for n, c in cfgs.items():
            print(f"ARM {n}: " + json.dumps({k: c[k] for k in sorted(c) if k not in T.TINY or c[k] != T.TINY[k]}))
        per = "about 25-40 min" if args.stage2 else "about 4-7 min"
        print(f"{len(cfgs)} runs · 1 thread each · {per} per run on this container class [추정] · jobs {args.jobs}")
        return 0
    if not (args.work and args.out):
        raise SystemExit("--work and --out are required for a run")
    Path(args.work).mkdir(parents=True, exist_ok=True)
    shas = code_shas()
    paths, walls = {}, {}

    def _do(n):
        rj, rn, wall = ensure_run(args.work, n, cfgs[n], shas)
        paths[n], walls[n] = (rj, rn), wall
        print(f"LIDRAMP_COMPARE run {n} {'cached' if wall is None else f'done {wall} s'}", flush=True)

    with ThreadPoolExecutor(max_workers=max(1, int(args.jobs))) as ex:
        list(ex.map(_do, names))
    metrics = {n: arm_metrics(json.loads(paths[n][0].read_text())) for n in names}
    gates, decision = {}, None
    if not args.stage2:
        if "L0" in metrics:
            gates["G1"] = gate_recorded("L0", metrics["L0"])
        if "A1" in metrics:
            gates["G2"] = gate_recorded("A1", metrics["A1"])
        if "A1" in paths and "R1L" in paths:
            gates["G3"] = gate_r1l(paths["A1"][0], paths["A1"][1], paths["R1L"][0], paths["R1L"][1])
        if {"A1", "L0", "R1L"} <= set(metrics):
            decision = decide(metrics, gates)
    else:
        x = f"{args.stage2}_M0025"
        decision = dict(status="STAGE2_REPORT", next="the first author (report only: is the stage-1 candidate still "
                        "unlocked at Mach 0.0025)", a1_lock_any=metrics["A1_M0025"]["lock_any"],
                        candidate=args.stage2, candidate_lock_any=metrics[x]["lock_any"],
                        candidates=([args.stage2] if not metrics[x]["lock_any"] else []))
    try:
        import taichi
        ti_ver = ".".join(str(x) for x in taichi.__version__)
    except Exception as exc:  # noqa: BLE001
        ti_ver = f"unavailable:{type(exc).__name__}"
    out = dict(label="DEVELOPMENT_DATA_ONLY / WAVE1F_LID_A_PRIME_COMPARE", number_tag="개발 자료 · CPU 1 스레드 · 판정 아님",
               physics_result=False, stage3_go=False, three_dimensional_go=False, code_sha256=shas,
               env=dict(python=platform.python_version(), numpy=np.__version__, taichi=ti_ver, cpu_threads=1, arch="cpu"),
               base_config=BASE, arms={n: dict(extra=({k: v for k, v in cfgs[n].items() if BASE.get(k) != v} or {}),
                                               wall_s=walls[n], receipt_sha256=_sha(paths[n][0]),
                                               state_npz_sha256=_sha(paths[n][1]), metrics=metrics[n]) for n in names},
               gates=gates, decision=decision, stage2=args.stage2)
    Path(args.out).write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    for n in names:
        m = metrics[n]
        t4, t8, t12 = m["by_threshold"][0], m["by_threshold"][1], m["by_threshold"][2]
        print(f"ARM {n:9s} steps {m['steps']} phi {m['phi_at_target']} max_rise {m['max_rise_mpa']} MPa · "
              f">=4 {t4['n']} {t4['quarters']} · >=8 {t8['n']} {t8['quarters']} · >=12 {t12['n']} {t12['quarters']} · "
              f"R {m['phase_lock']['r']} phase {m['phase_lock']['mean_phase']} p {m['phase_lock']['perm_p']:.4g} · "
              f"lock_any {m['lock_any']} · target {m['target_phase']}")
    for k, g in gates.items():
        print(f"GATE {k} {'OK' if g['ok'] else 'FAIL'} {json.dumps({x: g[x] for x in g if x != 'ok'})}")
    if decision:
        print(f"DECISION (development, not a verdict) {decision['status']} candidates={decision['candidates']} -> {decision['next']}")
    print(f"LIDRAMP_COMPARE end out={Path(args.out).name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
