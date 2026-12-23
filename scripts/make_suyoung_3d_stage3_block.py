#!/usr/bin/env python3
"""The paste-in block of stage 3 of the Suyoung 3D engine (the yield value of SE from pressed pure-SE beds), and the plan it runs.  DEVELOPMENT_DATA_ONLY, physics_result false.
Never submits anything.

    python3 scripts/make_suyoung_3d_stage3_block.py                    write block3.txt, and its fingerprint into run.md
    python3 scripts/make_suyoung_3d_stage3_block.py --check            exit 1 when the block is stale or breaks a rule
    python3 scripts/make_suyoung_3d_stage3_block.py --make-code-tgz P  the engine as one tar file (for a machine that cannot read the repository)
    python3 scripts/make_suyoung_3d_stage3_block.py --tiny KIND FOLDER the same block with tiny beds on the processor (trial without a cluster; KIND: value, leaves, fails)

The registered numbers (docs/reviews/suyoung_3d_stage3_pure_se_20261223/registration_draft.md) stand here once: the runner reads them from plan.json, the judge compares what comes back
with them.  The block is made like block 2c of GPU stage 2 (scripts/make_suyoung_3d_engine_gpu2_blocks.py): it writes four files into its run folder, looks at their fingerprints and
only checks; the engine comes from the public repository at the commit named here, or from the tar file; both ways every file must have its fingerprint.  Its rules are those of that block.
The engine is that of block 2c, file for file: the one that met the lines of the known problems on the card on 2026-12-23.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import sys
from unittest import mock

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import make_suyoung_3d_engine_gpu2_blocks as two  # noqa: E402  (rules of a block, engine files and commit of block 2c)

ROOT = HERE.parent
FOLDER = ROOT / "docs/reviews/suyoung_3d_stage3_pure_se_20261223"
RUNNER = HERE / "suyoung_3d_stage3_run.py"
LABEL = "DEVELOPMENT_DATA_ONLY / SUYOUNG3D_STAGE3_PURE_SE"
BANG = chr(33)
STAGE, JOBNAME, RUN_FOLDER, BLOCK = "3", "se3", "suyoung3d_stage3_se_20261224", "block3.txt"
COMMIT, CODE_TGZ = two.COMMITS["2c"], "stage3_code.tgz"
ENGINE = two.ENGINE
CODE = {q: two.CODE_NOW[q] for q in (ENGINE, "scripts/suyoung_3d_am_benchmark.py", "scripts/suyoung_3d_stage4_dev.py", "scripts/additives.py")}
VERSIONS = two.VERSIONS                             # Python, NumPy, Taichi: those of the earlier runs there
HOURS, DISK_GB, MEMORY_MIB = 24, 40, 20000          # time limit of a job; free disk; free memory of the card before the start (the largest pool asked for: 18 GB)
LINKS = {1: 5, 2: 3, 3: 2}                          # jobs that follow each other in one line, by the number of lines: enough for the longest walk (about 120 hours of a card)
SLOWER = 1.39                                       # step of the fixed engine / of the old one, registered bed on the card (block 2c, 2026-12-23: 67.9 against 48.7 ms)

GRID = [0.22, 0.27, 0.33, 0.40, 0.49, 0.60, 0.73]
PACKS = dict(                                       # grains of 1 um placed one after the other at random (runner: grains()); sha256 of the places
    p1=dict(n=1690, side_um=10.0, seed=200003, sha256="f958da4a451f3f6f0b7c8b79b3a978164d5ddc7e4bf75a5ca47f50c57852e53f"),
    p2=dict(n=1690, side_um=10.0, seed=200009, sha256="0a1e9a640306f4979779674bd5e6f1af8187814fe4110eb226182808dcaf3781"),
    p3=dict(n=1690, side_um=10.0, seed=200017, sha256="c4f489630c37cc44e43dc15736304ea508e0067b46d8ee3a2f220b1d6aeb6789"),
    small=dict(n=211, side_um=5.0, seed=200003, sha256="88bdd07995e932b08681cdd9d4f1307b93e03e893ef5d0fb8de801fbd594b180"),
    wide=dict(n=6761, side_um=20.0, seed=200003, sha256="1f60842ec9fb8f01e3c2a5ea4a5c333b0e7d88770509ce60ad622c8964e3ccde"),
    tall=dict(n=3380, side_um=10.0, seed=200003, sha256="b530476b0de8ae44135ede858f238ff4f2fa05b6dd4a6ee778410d159728b228"))
CHECK_RUNS = [dict(run="q_slow", pack="p1", cells=12, lid="half"), dict(run="q_height20", pack="tall", cells=8, lid="main"), dict(run="q_side20", pack="wide", cells=8, lid="main"),
              dict(run="q_hold2", pack="p1", cells=12, lid="longer"), dict(run="q_side10", pack="p1", cells=8, lid="main"), dict(run="q_cells16", pack="small", cells=16, lid="main"),
              dict(run="q_cells12", pack="small", cells=12, lid="main")]                                    # the longest first: two cards then end at about the same time
CHECKS = dict(cells=dict(what="격자 (작은 상자 · 12 ↔ 16 칸)", runs=["q_cells12", "q_cells16"], line_pct=1.0), side=dict(what="옆 크기 (8 칸 · 10 ↔ 20 µm)", runs=["q_side10", "q_side20"], line_pct=1.0),
              height=dict(what="높이 (8 칸 · 10 ↔ 20 µm)", runs=["q_side10", "q_height20"], line_pct=1.0), speed=dict(what="판 속도 (30 MPa 뒤 절반)", runs=["near", "q_slow"], line_pct=0.5),
              hold=dict(what="유지 (두 배)", runs=["near", "q_hold2"], line_pct=0.5))
# room for the colours and the lists of the contact nodes: counted in pressed pilot beds (stage3 folder, trial.md); what lacks all the same is given on the way
ROOM = {8: dict(colours=24, list_fraction=0.8), 12: dict(colours=18, list_fraction=0.6), 16: dict(colours=14, list_fraction=0.45)}
POOL_GB = dict(p1=12, p2=12, p3=12, small=8, wide=18, tall=12)
POROSITY_AT_30_MPA, HOLD_STEPS_10_UM_12_CELLS = 42.0, 95_000                                                 # for the time table alone [estimates]


def memory_gb(p, pack, cells):
    """GB of the fields of a bed, counted from the shapes (memory_estimate of the engine, with the fields of the fixed transfer: 56 bytes per node and colour)."""
    k, q, cells = p["packs"][pack], p["beds"][f"{pack}@{cells}"], int(cells)
    height = math.ceil(k["n"] * math.pi / 6 / (p["start_solid"] * k["side_um"] ** 2)) + 1
    pts, marks = k["n"] * (0.5 * cells) ** 3 * 4.0 / 3.0 * math.pi * 8.0, k["n"] * (0.5 * cells) ** 2 * 4.0 * math.pi / 0.49
    layer = (k["side_um"] * cells) ** 2
    return (pts * 112.0 + marks * 28.0 + layer * (height * cells + 12) * (56.0 * q["colours"] + 4.0) + q["list_fraction"] * layer * (height * cells + 0.5 * cells + 3) * (32.0 + 2.5 * 72.0 + 2 * 76.0)) / 1e9


def bed_numbers(pack, cells, k, lid=None):
    """Room and rough time of one bed: steps from the way of the lid, time per step from block 1 (2.0 + 3.65 ms per million points) x what the fixed engine costs more."""
    solid = k["n"] * math.pi / 6 / k["side_um"] ** 2
    start, slow, end = solid / 0.30, solid / (1 - POROSITY_AT_30_MPA / 100), solid / (1 - 0.115)
    fast = 0.2 / cells * 0.01                                                                                  # um per step at Mach 0.01
    million = k["n"] * math.pi / 6 * 8 * cells ** 3 / 1e6
    round_ = lambda q: int(round(q, -3))
    return dict(ROOM[cells], pool_gb=POOL_GB[pack], points_m=round(million, 2), steps_load=round_((start - slow) / fast + (slow - end) / (0.5 * fast)), steps_half_more=round_((slow - end) / (0.5 * fast)),
                steps_hold=round_(HOLD_STEPS_10_UM_12_CELLS * end / 10.0 * cells / 12), ms=round(SLOWER * (2.0 + 3.65 * million), 1), porosity_at_slow_pct=POROSITY_AT_30_MPA)


def plan(tiny=None):
    """tiny: None, or the kind of a trial on this machine: value, leaves, fails (see make_tiny)."""
    lids = dict(main=dict(mach=0.01, slow_at=0.10, slow_factor=0.5, servo_kp=2.0),                             # Mach 0.01 up to 30 MPa, then 0.005; in the hold 1 % short -> Mach 1e-4
                half=dict(mach=0.01, slow_at=0.10, slow_factor=0.25, servo_kp=4.0))                            # after 30 MPa Mach 0.0025; the way there and the hold as they are
    beds = {f"{q}@{c}": bed_numbers(q, c, PACKS[q]) for q, c in (("p1", 12), ("p2", 12), ("p3", 12), ("small", 12), ("small", 16), ("p1", 8), ("wide", 8), ("tall", 8))}
    out = dict(label=LABEL, physics_result=False, stage=STAGE, arch="cuda", threads=None, versions=VERSIONS, memory_mib=MEMORY_MIB, code=dict(commit=COMMIT, files=dict(CODE)), env=dict(TI_FAST_MATH="0"),
               engine=dict(contact_rule="simultaneous", touch_rule="local_gap", wall_touch_rule="local_gap", transfer="double"), pace=dict(beat_s=20, poll_s=20, lost_s=900), state_every_steps=10000,
               start_solid=0.30, target_gpa=0.30, damp_hold=0.05, hold_most=200000, still=dict(steps=10000, pressure_mpa=[297, 303], apart_mpa=3, porosity_pct=0.1), cut_um=2.0, lids=lids, packs={k: dict(v) for k, v in PACKS.items()},
               beds=beds, walk=dict(grid=list(GRID), goal_pct=11.5, mu=0.5, cells=12, first="p1", tries=2, fall_pct=0.5, mean_pct=[10.5, 12.5], each_pct=[9, 14],
                                    arms=dict(mu05=dict(mu=0.5, start=0.33, packs=["p1", "p2", "p3"], most=len(GRID)), mu00=dict(mu=0.0, start=0.40, packs=["p1"], most=3)),
                                    check_runs=[dict(q) for q in CHECK_RUNS], checks={k: dict(v) for k, v in CHECKS.items()}, guess=dict(yield_gpa=dict(mu05=0.36, mu00=0.43), pct_per_step=8.0)))
    return out if tiny is None else make_tiny(out, tiny)


TINY_PACKS = {}


def make_tiny(p, kind):
    raise NotImplementedError


def plan_text(p):
    """JSON with one line per entry, so that a plan can be read."""
    line = lambda q: json.dumps(q, ensure_ascii=False)
    many = lambda k, v: "{\n" + ",\n".join(f"  {line(i)}: {line(q)}" for i, q in v.items()) + "\n }" if k in ("walk", "packs", "beds", "lids") else line(v)
    return "{\n" + ",\n".join(f" {line(k)}: {many(k, v)}" for k, v in p.items()) + "\n}\n"
