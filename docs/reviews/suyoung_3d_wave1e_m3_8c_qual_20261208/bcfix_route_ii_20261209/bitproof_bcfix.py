#!/usr/bin/env python3
"""CPU single-thread bit proof for the route (ii) wall-BC fix (plan_after_hold_v2 §5-2 step 3).

DEVELOPMENT_DATA_ONLY · 개발 자료 · 판정 아님.  Short CPU runs of the real producer on a tiny bed
(lx = ly = 2.5 um, lz = 3 um, 4 AM of 1.2 um, seed 101, lab20261014 densities, mu_am_se 0.25, Mach 0.015,
600 load steps, short hold and unload, state saved).  Every run is its own process with TI_CPU_MAX_NUM_THREADS=1.

  old code = scripts/suyoung_3d_am_benchmark.py + scripts/suyoung_3d_stage4_dev.py at --old-commit (git show)
  new code = the same two files in this worktree

Cases (IDENTICAL = receipt bytes and state npz bytes the same after the volatile keys; see compare()):
  C0  8c  old vs old (determinism of the comparison)                       -> IDENTICAL
  P1  8c  sz 0 · new --floor-bc k_floor (lid legacy) vs old                -> IDENTICAL  (floor bug does not bite)
  P2  10c sz 0 · new --floor-bc k_floor (lid legacy) vs old                -> IDENTICAL  (floor bug does not bite)
  P3  8c  sz 0 · new, both new arguments off vs old                        -> IDENTICAL  (old behaviour when off)
  P4  6c  sz 0 · new, both new arguments off vs old                        -> IDENTICAL  (old behaviour when off, bug kept)
  N1  6c  sz 0 · new --floor-bc k_floor vs old                             -> DIFFERENT  (fix bites: 6c fixed plane 3, not 2)
  N2  8c  sz 0 · new --lid-bc linear vs old                                -> DIFFERENT  (lid fix changes the dynamics)
Volatile receipt keys (wall time, memory, path): run_s total_s steps_per_sec gpu_mem_after_alloc gpu_mem_end
save_state_path.  For a run with a fix on, the new receipt keys (bc_fix_generation floor_bc lid_bc floor_plane_k
floor_plane_box) and state_npz_sha256 are compared separately: the state is compared member by member (old members
byte-identical, new members listed).

    VENV_PY bitproof_bcfix.py --out FILE [--cases C0,P1,...] [--work DIR] [--old-commit SHA]
"""
from __future__ import annotations

import argparse
import hashlib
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
REPO = HERE.parents[3]
PRODUCER = "scripts/suyoung_3d_am_benchmark.py"
STAGE4 = "scripts/suyoung_3d_stage4_dev.py"
ADDITIVES = "scripts/additives.py"   # imported by the producer for --dens-gen (unchanged by the fix)
OLD_COMMIT_DEFAULT = "66c2349de"

BED = dict(
    am_model="full_mpm", lx_um=2.5, ly_um=2.5, lz_um=3.0, d_am_um=1.2, n_am_target=4, seed=101,
    dens_gen="lab20261014", mu_am_se=0.25, platen_mach=0.015, arch="cpu", target_gpa=0.30,
    max_load_steps=600, hold_steps=60, max_unload_steps=300, trace_every_frames=5,
    grid_origin_shift_dx=[0.0, 0.0, 0.0],
)
CASES = {   # side = (code, extra run arguments, repeat number) · one run per distinct side, shared across cases
    "C0": dict(cells=8, a=("old", {}, 1), b=("old", {}, 2), expect="IDENTICAL"),
    "P1": dict(cells=8, a=("old", {}, 1), b=("new", {"floor_bc": "k_floor"}, 1), expect="IDENTICAL"),
    "P2": dict(cells=10, a=("old", {}, 1), b=("new", {"floor_bc": "k_floor"}, 1), expect="IDENTICAL"),
    "P3": dict(cells=8, a=("old", {}, 1), b=("new", {}, 1), expect="IDENTICAL"),
    "P4": dict(cells=6, a=("old", {}, 1), b=("new", {}, 1), expect="IDENTICAL"),
    "N1": dict(cells=6, a=("old", {}, 1), b=("new", {"floor_bc": "k_floor"}, 1), expect="DIFFERENT"),
    "N2": dict(cells=8, a=("old", {}, 1), b=("new", {"lid_bc": "linear"}, 1), expect="DIFFERENT"),
}
VOLATILE = ("run_s", "total_s", "steps_per_sec", "gpu_mem_after_alloc", "gpu_mem_end", "save_state_path")
NEW_KEYS = ("bc_fix_generation", "floor_bc", "lid_bc", "floor_plane_k", "floor_plane_box")

DRIVER = r"""
import json, sys
sys.path.insert(0, sys.argv[1])
import suyoung_3d_am_benchmark as bm
cfg = json.loads(sys.argv[2])
cfg["save_state_path"] = sys.argv[4]
res = bm.run_am_3way_benchmark(**cfg)
open(sys.argv[3], "w", encoding="utf-8").write(json.dumps(res, indent=2) + "\n")
"""


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha256_file(p):
    return sha256_bytes(Path(p).read_bytes())


def materialise_old(commit, dest):
    dest.mkdir(parents=True, exist_ok=True)
    for rel in (PRODUCER, STAGE4, ADDITIVES):
        blob = subprocess.run(["git", "-C", str(REPO), "show", f"{commit}:{rel}"], capture_output=True, check=True).stdout
        (dest / Path(rel).name).write_bytes(blob)
    return dest


def run_one(code_dir, cfg, out_json, out_npz):
    env = dict(os.environ, TI_CPU_MAX_NUM_THREADS="1")
    t0 = time.time()
    r = subprocess.run([sys.executable, "-c", DRIVER, str(code_dir), json.dumps(cfg), str(out_json), str(out_npz)],
                       capture_output=True, text=True, env=env)
    if r.returncode != 0 or not Path(out_json).is_file():
        raise RuntimeError(f"run failed rc={r.returncode}: {r.stderr[-2000:]}")
    return round(time.time() - t0, 1)


def npz_members(path):
    with np.load(path, allow_pickle=False) as d:
        return {k: (str(d[k].dtype), tuple(d[k].shape), sha256_bytes(np.ascontiguousarray(d[k]).tobytes())) for k in d.files}


def compare(ja, na, jb, nb):
    a = json.loads(Path(ja).read_text())
    b = json.loads(Path(jb).read_text())
    new_b = {k: b.pop(k) for k in NEW_KEYS if k in b}
    new_a = {k: a.pop(k) for k in NEW_KEYS if k in a}
    for k in VOLATILE:
        a.pop(k, None)
        b.pop(k, None)
    fix_on = bool(new_a or new_b)
    sha_a, sha_b = a.pop("state_npz_sha256", None), b.pop("state_npz_sha256", None)
    diff_keys = sorted(k for k in set(a) | set(b) if json.dumps(a.get(k), sort_keys=True) != json.dumps(b.get(k), sort_keys=True))
    receipt_same = json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)
    ma, mb = npz_members(na), npz_members(nb)
    common = sorted(set(ma) & set(mb))
    diff_members = [k for k in common if ma[k] != mb[k]]
    file_same = sha256_file(na) == sha256_file(nb)
    out = dict(
        receipt_same_except_volatile=receipt_same,
        receipt_diff_keys=diff_keys[:40],
        n_receipt_diff_keys=len(diff_keys),
        state_npz_sha256_same=(sha_a == sha_b),
        npz_file_bytes_same=file_same,
        npz_common_members_same=(not diff_members),
        npz_diff_members=diff_members,
        npz_members_only_in_a=sorted(set(ma) - set(mb)),
        npz_members_only_in_b=sorted(set(mb) - set(ma)),
        new_keys_a=new_a,
        new_keys_b=new_b,
    )
    if fix_on:
        identical = receipt_same and not diff_members
    else:
        identical = receipt_same and (sha_a == sha_b) and file_same
    out["verdict"] = "IDENTICAL" if identical else "DIFFERENT"
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--cases", default=",".join(CASES))
    ap.add_argument("--work", default=None)
    ap.add_argument("--old-commit", default=OLD_COMMIT_DEFAULT)
    args = ap.parse_args(argv)
    work = Path(args.work) if args.work else Path(tempfile.mkdtemp(prefix="bitproof_bcfix_"))
    work.mkdir(parents=True, exist_ok=True)
    old_dir = materialise_old(args.old_commit, work / "old_code")
    new_dir = REPO / "scripts"
    try:
        import taichi  # noqa: F401
        ti_ver = ".".join(str(x) for x in taichi.__version__)
    except Exception as exc:  # noqa: BLE001
        ti_ver = f"unavailable:{type(exc).__name__}"
    summary = dict(
        label="DEVELOPMENT_DATA_ONLY / WAVE1F_BCFIX_BITPROOF",
        number_tag="개발 자료 · CPU 1 스레드 · 판정 아님",
        physics_result=False, stage3_go=False, three_dimensional_go=False,
        old_commit=args.old_commit,
        code_sha256=dict(
            old_producer=sha256_file(old_dir / "suyoung_3d_am_benchmark.py"),
            old_stage4=sha256_file(old_dir / "suyoung_3d_stage4_dev.py"),
            old_additives=sha256_file(old_dir / "additives.py"),
            new_producer=sha256_file(new_dir / "suyoung_3d_am_benchmark.py"),
            new_stage4=sha256_file(new_dir / "suyoung_3d_stage4_dev.py"),
            new_additives=sha256_file(new_dir / "additives.py"),
        ),
        env=dict(python=platform.python_version(), numpy=np.__version__, taichi=ti_ver, cpu_threads=1,
                 arch="cpu"),
        bed=BED,
        cases={},
    )
    done = {}
    for cid in [c for c in args.cases.split(",") if c]:
        c = CASES[cid]
        res = dict(cells=c["cells"], expect=c["expect"], runs={})
        paths = {}
        for side in ("a", "b"):
            which, extra, rep = c[side]
            cfg = dict(BED, name="bitproof", cells_per_d_se=c["cells"], **extra)
            tag = f"{c['cells']}c_{which}_" + ("_".join(f"{k}-{v}" for k, v in sorted(extra.items())) or "off") + f"_r{rep}"
            d = work / "runs" / tag
            if tag not in done:
                d.mkdir(parents=True, exist_ok=True)
                code = old_dir if which == "old" else new_dir
                done[tag] = run_one(code, cfg, d / "receipt.json", d / "state.npz")
            paths[side] = (d / "receipt.json", d / "state.npz")
            rec = json.loads((d / "receipt.json").read_text())
            res["runs"][side] = dict(run=tag, code=which, extra_args=extra, wall_s=done[tag],
                                     receipt_sha256=sha256_file(d / "receipt.json"),
                                     state_npz_sha256=sha256_file(d / "state.npz"),
                                     steps=[rec["steps_load"], rec["steps_hold"], rec["steps_unload"]])
        res["compare"] = compare(paths["a"][0], paths["a"][1], paths["b"][0], paths["b"][1])
        res["pass"] = res["compare"]["verdict"] == c["expect"]
        summary["cases"][cid] = res
        print(f"BITPROOF {cid} {c['cells']}c expect {c['expect']} got {res['compare']['verdict']} "
              f"{'PASS' if res['pass'] else 'FAIL'}", flush=True)
    summary["all_pass"] = all(v["pass"] for v in summary["cases"].values())
    Path(args.out).write_text(json.dumps(summary, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"BITPROOF end all_pass={summary['all_pass']} out={Path(args.out).name}")
    return 0 if summary["all_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
