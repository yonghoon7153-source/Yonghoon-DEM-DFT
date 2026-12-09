#!/usr/bin/env python3
"""Short CPU bit check for the lid (a′) ramp arguments (README §11-0) — default off and the (a) lid unchanged.

DEVELOPMENT_DATA_ONLY · 개발 자료 · 판정 아님.  Same tiny bed and short run as bitproof_bcfix.py (BED: lx = ly = 2.5 um,
lz = 3 um, 4 AM of 1.2 um, seed 101, lab20261014, mu_am_se 0.25, Mach 0.015, 600 load steps, short hold and unload,
state saved) · every run its own process · TI_CPU_MAX_NUM_THREADS=1 · OMP_NUM_THREADS=1.

  new code   = this worktree (producer with --lid-ramp-cells / --lid-ramp-shape)
  old@COMMIT = scripts/suyoung_3d_am_benchmark.py + suyoung_3d_stage4_dev.py + additives.py at COMMIT (git show)

Cases (8c · sz 0):
  D0  old@66c2349de both off      vs new both off                 -> IDENTICAL (Wave 1E kernel = default off)
  D1  old@662634c3d k_floor+linear vs new k_floor+linear          -> IDENTICAL (the (a) lid unchanged by (a′))
  D2  new k_floor+linear           vs new k_floor+linear+ramp W 1  -> IDENTICAL_EXCEPT_RAMP_KEYS (W 1 linear = (a))
  N3  new k_floor+linear           vs new k_floor+linear+ramp W 2  -> DIFFERENT (negative control · not in the default set)
IDENTICAL = receipt the same after the volatile keys (wall time, memory, path) + state npz file bytes the same.
IDENTICAL_EXCEPT_RAMP_KEYS = receipt the same after the volatile keys, lid_ramp_cells, lid_ramp_shape and
state_npz_sha256 + every common npz member byte-identical + the only extra members are lid_ramp_cells, lid_ramp_shape.

    VENV_PY lidramp_bitcheck.py --out FILE [--cases D0,D1,D2] [--work DIR] [--jobs 2]
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
import time

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bitproof_bcfix as BP  # noqa: E402  (BED · materialise_old · npz_members · sha256_file · DRIVER)

RAMP_KEYS = ("lid_ramp_cells", "lid_ramp_shape")
KF_LIN = {"floor_bc": "k_floor", "lid_bc": "linear"}
CASES = {   # side = (code, extra run arguments) · code = "new" or "old@<commit>"
    "D0": dict(a=("old@66c2349de", {}), b=("new", {}), expect="IDENTICAL"),
    "D1": dict(a=("old@662634c3d", dict(KF_LIN)), b=("new", dict(KF_LIN)), expect="IDENTICAL"),
    "D2": dict(a=("new", dict(KF_LIN)), b=("new", dict(KF_LIN, lid_ramp_cells=1.0, lid_ramp_shape="linear")),
               expect="IDENTICAL_EXCEPT_RAMP_KEYS"),
    "N3": dict(a=("new", dict(KF_LIN)), b=("new", dict(KF_LIN, lid_ramp_cells=2.0, lid_ramp_shape="linear")),
               expect="DIFFERENT"),
}
DEFAULT_CASES = "D0,D1,D2"


def run_one(code_dir, cfg, out_json, out_npz):
    env = dict(os.environ, TI_CPU_MAX_NUM_THREADS="1", OMP_NUM_THREADS="1")
    t0 = time.time()
    r = subprocess.run([sys.executable, "-c", BP.DRIVER, str(code_dir), json.dumps(cfg), str(out_json), str(out_npz)],
                       capture_output=True, text=True, env=env)
    if r.returncode != 0 or not Path(out_json).is_file():
        raise RuntimeError(f"run failed rc={r.returncode}: {r.stderr[-2000:]}")
    return round(time.time() - t0, 1)


def compare(ja, na, jb, nb):
    a = json.loads(Path(ja).read_text())
    b = json.loads(Path(jb).read_text())
    for k in BP.VOLATILE:
        a.pop(k, None)
        b.pop(k, None)
    ramp_a = {k: a.pop(k) for k in RAMP_KEYS if k in a}
    ramp_b = {k: b.pop(k) for k in RAMP_KEYS if k in b}
    sha_a, sha_b = a.pop("state_npz_sha256", None), b.pop("state_npz_sha256", None)
    diff_keys = sorted(k for k in set(a) | set(b) if json.dumps(a.get(k), sort_keys=True) != json.dumps(b.get(k), sort_keys=True))
    ma, mb = BP.npz_members(na), BP.npz_members(nb)
    common = sorted(set(ma) & set(mb))
    diff_members = [k for k in common if ma[k] != mb[k]]
    file_same = BP.sha256_file(na) == BP.sha256_file(nb)
    only_a, only_b = sorted(set(ma) - set(mb)), sorted(set(mb) - set(ma))
    if not diff_keys and sha_a == sha_b and file_same and not ramp_a and not ramp_b:
        verdict = "IDENTICAL"
    elif not diff_keys and not diff_members and not only_a and only_b == sorted(RAMP_KEYS) and not ramp_a and ramp_b:
        verdict = "IDENTICAL_EXCEPT_RAMP_KEYS"
    else:
        verdict = "DIFFERENT"
    return dict(verdict=verdict, n_receipt_diff_keys=len(diff_keys), receipt_diff_keys=diff_keys[:40],
                state_npz_sha256_same=(sha_a == sha_b), npz_file_bytes_same=file_same,
                npz_diff_members=diff_members, npz_members_only_in_a=only_a, npz_members_only_in_b=only_b,
                ramp_keys_a=ramp_a, ramp_keys_b=ramp_b)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--cases", default=DEFAULT_CASES)
    ap.add_argument("--work", default=None)
    ap.add_argument("--jobs", type=int, default=2)
    args = ap.parse_args(argv)
    work = Path(args.work) if args.work else Path(tempfile.mkdtemp(prefix="lidramp_bitcheck_"))
    work.mkdir(parents=True, exist_ok=True)
    cases = [c for c in args.cases.split(",") if c]
    code_dirs = {"new": BP.REPO / "scripts"}
    for cid in cases:
        for side in ("a", "b"):
            code = CASES[cid][side][0]
            if code.startswith("old@") and code not in code_dirs:
                code_dirs[code] = BP.materialise_old(code[4:], work / f"code_{code[4:]}")
    runs = {}   # tag -> (code, cfg)
    for cid in cases:
        for side in ("a", "b"):
            code, extra = CASES[cid][side]
            tag = code.replace("@", "_") + "_" + ("_".join(f"{k}-{v}" for k, v in sorted(extra.items())) or "off")
            runs[tag] = (code, dict(BP.BED, name="lidramp_bitcheck", cells_per_d_se=8, **extra))
    walls = {}

    def _do(tag):
        code, cfg = runs[tag]
        d = work / "runs" / tag
        d.mkdir(parents=True, exist_ok=True)
        walls[tag] = run_one(code_dirs[code], cfg, d / "receipt.json", d / "state.npz")
        print(f"LIDRAMP run {tag} done wall {walls[tag]} s", flush=True)

    with ThreadPoolExecutor(max_workers=max(1, int(args.jobs))) as ex:
        list(ex.map(_do, sorted(runs)))
    try:
        import taichi
        ti_ver = ".".join(str(x) for x in taichi.__version__)
    except Exception as exc:  # noqa: BLE001
        ti_ver = f"unavailable:{type(exc).__name__}"
    summary = dict(
        label="DEVELOPMENT_DATA_ONLY / WAVE1F_LIDRAMP_BITCHECK",
        number_tag="개발 자료 · CPU 1 스레드 · 판정 아님",
        physics_result=False, stage3_go=False, three_dimensional_go=False,
        code_sha256={code: dict(producer=BP.sha256_file(p / "suyoung_3d_am_benchmark.py"),
                                stage4=BP.sha256_file(p / "suyoung_3d_stage4_dev.py"),
                                additives=BP.sha256_file(p / "additives.py")) for code, p in code_dirs.items()},
        env=dict(python=platform.python_version(), numpy=np.__version__, taichi=ti_ver, cpu_threads=1, arch="cpu"),
        bed=dict(BP.BED, cells_per_d_se=8), cases={},
    )
    for cid in cases:
        c = CASES[cid]
        tags = {}
        for side in ("a", "b"):
            code, extra = c[side]
            tags[side] = code.replace("@", "_") + "_" + ("_".join(f"{k}-{v}" for k, v in sorted(extra.items())) or "off")
        pa, pb = work / "runs" / tags["a"], work / "runs" / tags["b"]
        cmp_ = compare(pa / "receipt.json", pa / "state.npz", pb / "receipt.json", pb / "state.npz")
        res = dict(expect=c["expect"], a=dict(run=tags["a"], code=c["a"][0], extra_args=c["a"][1], wall_s=walls[tags["a"]]),
                   b=dict(run=tags["b"], code=c["b"][0], extra_args=c["b"][1], wall_s=walls[tags["b"]]), compare=cmp_)
        for side, p in (("a", pa), ("b", pb)):
            rec = json.loads((p / "receipt.json").read_text())
            res[side]["steps"] = [rec["steps_load"], rec["steps_hold"], rec["steps_unload"]]
            res[side]["receipt_sha256"] = BP.sha256_file(p / "receipt.json")
            res[side]["state_npz_sha256"] = BP.sha256_file(p / "state.npz")
        res["pass"] = cmp_["verdict"] == c["expect"]
        summary["cases"][cid] = res
        print(f"LIDRAMP {cid} expect {c['expect']} got {cmp_['verdict']} {'PASS' if res['pass'] else 'FAIL'} "
              f"receipt_diff_keys={cmp_['n_receipt_diff_keys']} npz_diff_members={len(cmp_['npz_diff_members'])} "
              f"only_b={cmp_['npz_members_only_in_b']} steps {res['a']['steps']} / {res['b']['steps']}", flush=True)
    summary["all_pass"] = all(v["pass"] for v in summary["cases"].values())
    Path(args.out).write_text(json.dumps(summary, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"LIDRAMP end all_pass={summary['all_pass']} out={Path(args.out).name}")
    return 0 if summary["all_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
