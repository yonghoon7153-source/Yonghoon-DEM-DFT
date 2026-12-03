#!/usr/bin/env python3
"""Suyoung 2D Step A-2B: 13-arm 3-seed closure (K10 g16 s202/s303 + K10 g12 s303 + K02 g12 s303).

Scope: DEVELOPMENT_DATA_ONLY (physics_result=False, slim_3b_n64=True, stage3_go=False, three_dimensional_go=False).
Uses unchanged byte-pinned 7 sources and suyoung_planA_step2_driver.py.
Supports per-arm checkpoint resume ([SKIP-CKPT]) and runs the mandatory 100-step cross-machine
parity gate (REF_S100) before launching the 13 parallel arms.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import csv
import datetime
import hashlib
import json
import os
import sys
import time
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import suyoung_planA_step2_driver as s2  # noqa: E402

LABEL = "DEVELOPMENT_DATA_ONLY"
REGISTRATION = "suyoung_planA_step2b_g16_multiseed_20261203"
LIMIT_S = 43200.0  # 12h generous cap for g16 arms (~7.5-8.5h typical)
DRIVER_PINS = {
    "docs/reviews/suyoung_next_registrations_20261125/driver/driver.py": "d45c53f5d8dd43e629fa97eb322cb97446ba894d96c900c4e8976514217d3179",
    "scripts/suyoung_planA_step2_driver.py": "c2c33832797305891499e252922c643c16e083717adeb5906d96860e456cb9f8",
}


def verify_pinned_drivers(root: Path = ROOT) -> dict[str, str]:
    """3B-S01: Verify byte-pinned SHA-256 of both registration driver.py and suyoung_planA_step2_driver.py before execution."""
    verified: dict[str, str] = {}
    for rel, expected in DRIVER_PINS.items():
        p = Path(root) / rel
        if not p.is_file():
            raise RuntimeError(f"Pinned driver missing: {rel}")
        actual = hashlib.sha256(p.read_bytes()).hexdigest()
        if actual != expected:
            raise RuntimeError(f"Pinned driver SHA-256 mismatch for {rel}: actual={actual} expected={expected}")
        verified[rel] = actual
    return verified

REF_S100 = {
    "step": 100,
    "phi_m": 0.7007856531531778,
    "phi_d": 0.7007842183101668,
    "p_bot_over_E": 0.0,
    "o10_nonaff_over_d0": 0.004496871854793672,
}

# Ordered longest-first (6 K10 g16 arms launch immediately at t=0)
ARMS = [
    # 6 x K10 g16 multiseed (s202, s303) -> full 3-seed with Step A-2 s101
    ("K10_F00_g16_s202", 1.00, "F", 0.0, 16, 202),
    ("K10_F05_g16_s202", 1.00, "F", 0.5, 16, 202),
    ("K10_S_g16_s202",   1.00, "S", 0.5, 16, 202),
    ("K10_F00_g16_s303", 1.00, "F", 0.0, 16, 303),
    ("K10_F05_g16_s303", 1.00, "F", 0.5, 16, 303),
    ("K10_S_g16_s303",   1.00, "S", 0.5, 16, 303),
    # 3 x K10 g12 s303 -> full 3-seed paired g12 -> g16 grid refinement
    ("K10_F00_g12_s303", 1.00, "F", 0.0, 12, 303),
    ("K10_F05_g12_s303", 1.00, "F", 0.5, 12, 303),
    ("K10_S_g12_s303",   1.00, "S", 0.5, 12, 303),
    # 4 x K02 g12 s303 -> full 3-seed closure for both mu=0.0 and mu=0.5
    ("K02_A00_g12_s303", 0.20, "A", 0.0, 12, 303),
    ("K02_F00_g12_s303", 0.20, "F", 0.0, 12, 303),
    ("K02_A05_g12_s303", 0.20, "A", 0.5, 12, 303),
    ("K02_F05_g12_s303", 0.20, "F", 0.5, 12, 303),
]


def run_one(args_tuple):
    spec, out_root_str = args_tuple
    name, kappa, contact, mu, cells, seed = spec
    out = Path(out_root_str) / name
    res_p = out / "result.json"
    rcpt_p = out / "receipt.json"
    if res_p.exists() and rcpt_p.exists():
        r = json.loads(res_p.read_text(encoding="utf-8"))
        if r.get("status") == "COMPLETE":
            print(f"[SKIP-CKPT] {name}: phi_m={r.get('phi_m_at_target')} phi_d={r.get('phi_d_at_target')}", flush=True)
            return name, r

    eng = s2.load_engine(ROOT)
    r = s2.run_3b_arm(
        eng,
        kappa_target=kappa,
        contact=contact,
        mu=mu,
        cells_min_d=cells,
        n_disks=64,
        seed=seed,
        out=out,
        do_unload=False,
        kind="RUN",
        limit_s=LIMIT_S,
    )
    print(
        f"[DONE] {name}: status={r['status']} steps={r['steps_done']} "
        f"phi_m={r['phi_m_at_target']} phi_d={r['phi_d_at_target']} "
        f"wall={r['elapsed_s']:.1f}s",
        flush=True,
    )
    return name, r


def run_crosscheck_100(eng, out_root: Path) -> dict:
    xc_dir = out_root / "_crosscheck_K02_F00_100"
    s2.run_3b_arm(
        eng,
        kappa_target=0.20,
        contact="F",
        mu=0.0,
        cells_min_d=12,
        n_disks=64,
        seed=101,
        out=xc_dir,
        do_unload=False,
        kind="CROSSCHECK_100",
        max_steps_override=100,
    )
    with (xc_dir / "trace.csv").open("r", encoding="ascii", newline="") as f:
        rows = list(csv.DictReader(f))
    last = rows[-1]
    assert int(last["step"]) == 100
    diffs = {
        "d_phi_m": abs(float(last["phi_m"]) - REF_S100["phi_m"]),
        "d_phi_d": abs(float(last["phi_d"]) - REF_S100["phi_d"]),
        "d_p_bot_over_E": abs(float(last["p_bot_over_E"]) - REF_S100["p_bot_over_E"]),
        "d_o10": abs(float(last["o10_nonaff_over_d0"]) - REF_S100["o10_nonaff_over_d0"]),
    }
    ok = max(diffs.values()) <= 1e-12
    print(f"[CROSSCHECK_100] ok={ok} diffs={diffs}", flush=True)
    if not ok:
        raise RuntimeError(f"Cross-machine 100-step parity failed: {diffs}")
    return {"crosscheck_ok": ok, "diffs": diffs}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Suyoung 2D Step A-2B: 13-arm 3-seed closure pack.")
    ap.add_argument("--check-only", action="store_true", help="Verify 7 pinned sources & 13-arm spec (0 MPM steps).")
    ap.add_argument("--out", type=Path, default=ROOT / "out_stepA2b")
    ap.add_argument("--workers", type=int, default=13)
    args = ap.parse_args(argv)

    eng = s2.load_engine(ROOT)
    eng.verify()
    pinned_drivers = verify_pinned_drivers(ROOT)
    if args.check_only:
        print(
            json.dumps(
                {
                    "label": LABEL,
                    "registration": REGISTRATION,
                    "pinned_sources_ok": True,
                    "n_pinned_sources": len(eng.source_record()),
                    "pinned_drivers_ok": True,
                    "pinned_drivers": pinned_drivers,
                    "n_arms": len(ARMS),
                    "limit_s": LIMIT_S,
                    "arms": [a[0] for a in ARMS],
                    "mpm_steps": 0,
                },
                indent=2,
            )
        )
        return 0

    t0 = time.monotonic()
    args.out.mkdir(parents=True, exist_ok=True)
    print(f"[VERIFY] 7 pinned sources OK | workers={args.workers} | n_arms={len(ARMS)}", flush=True)
    xc = run_crosscheck_100(eng, args.out)

    results = {}
    work_items = [(sp, str(args.out)) for sp in ARMS]
    with concurrent.futures.ProcessPoolExecutor(max_workers=int(args.workers)) as ex:
        for name, r in ex.map(run_one, work_items):
            results[name] = r

    summary = {
        "label": LABEL,
        "physics_result": False,
        "slim_3b_n64": True,
        "full_memo32_stage3_complete": False,
        "stage3_go": False,
        "three_dimensional_go": False,
        "registration": REGISTRATION,
        "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "wall_s": round(time.monotonic() - t0, 2),
        "n_arms": len(results),
        "n_complete": sum(1 for r in results.values() if r.get("status") == "COMPLETE"),
        **xc,
        "arms": results,
    }
    (args.out / "stepA2b_summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(
        f"[ALL STEP A-2B COMPLETE] {summary['n_complete']}/{summary['n_arms']} arms in {summary['wall_s']}s",
        flush=True,
    )
    return 0 if summary["n_complete"] == len(ARMS) else 1


if __name__ == "__main__":
    sys.exit(main())
