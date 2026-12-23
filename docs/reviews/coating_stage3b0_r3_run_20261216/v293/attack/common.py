"""Shared by the attack scripts on tool v2.9.3 (DEVELOPMENT_DATA_ONLY).  Every arm function is a stand-in; no MPM step is run,
s404 is integrated by nothing, no server is asked, nothing is submitted.

tree(rev)  the files the tool, its runner and its tests need, taken from one commit into a folder of their own (git archive)
load(rev)  that commit's test module (its stand-ins: _v27_arm, _V28Slurm, _v28_folder, _rsh ...) and the tool, imported from there

Every script here runs from a clean state: python3 <script> --tree new | old (Python 3.10 or newer, NumPy; root for the PID and mount
namespaces of the b.. scripts and g1).  COAT_ATK_WORK = a folder to keep the two trees in between scripts; without it a temporary one.
"""
from __future__ import annotations

import atexit
import importlib
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
NEW, OLD = "ce714a3a5", "50480b9a3"
KIT = "docs/reviews/coating_stage3b0_r3_run_20261216"
PATHS = """scripts/coating_mpm_stage3b0_r3.py scripts/coating_mpm_stage3a.py scripts/coating_mpm_stage3b.py scripts/coating_mpm_stage3b_r2.py
scripts/coating_mpm_impact_pilot.py scripts/coating_mpm_cluster_pilot.py scripts/coating_mpm_cluster_stage2b.py scripts/coating_mpm_cluster_stage2c.py
scripts/suyoung_u6_first_dev.py scripts/dem_suyoung_sf2d_dev.py scripts/suyoung_multicontact_dev.py scripts/suyoung_u6b_dev.py
scripts/coating_mpm_stage3b0_c0_diag.py scripts/make_coating_stage3b0_r3_block.py scripts/test_coating_mpm_stage3b0_r3.py
scripts/make_coating_stage3b0_c0_diag_block.py scripts/test_coating_mpm_stage3b0_c0_diag.py
docs/reviews/suyoung_next_registrations_20261125/driver/driver.py docs/reviews/suyoung_floor_contact_20261123/material_floor.py
docs/reviews/suyoung_u6a_gates_20261123/gap_kernel.py docs/reviews/suyoung_u6b_setting2_20261123/setting2_u6b.py
docs/reviews/coating_stage3b0_c0_diag_20261215 docs/data/coating_stage3b0_r2_20261214 docs/data/coating_stage3b0_c0_diag_20261215
docs/data/coating_stage3b0_20261213 docs/reviews/coating_stage3b0_r2_run_20261213/s3b0_r2_run.sh
docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md""".split() + [f"{KIT}/{f}" for f in ("r3_run.sh", "r3_block.txt", "README.md")]


if not os.environ.get("COAT_ATK_WORK"):
    os.environ["COAT_ATK_WORK"] = tempfile.mkdtemp(prefix="coat_atk_")
    atexit.register(shutil.rmtree, os.environ["COAT_ATK_WORK"], ignore_errors=True)


def rev_of(name: str) -> str:
    return {"new": NEW, "old": OLD}.get(name, name)


def tree(name: str, where: str | None = None) -> Path:
    """The files of one commit in <where>/<name> (kept and used again when it is there)."""
    base = Path(where or os.environ["COAT_ATK_WORK"])
    d = base / name
    if not (d / PATHS[0]).is_file():
        d.mkdir(parents=True, exist_ok=True)
        raw = subprocess.run(["git", "-C", str(ROOT), "archive", rev_of(name), "--", *PATHS], check=True, capture_output=True).stdout
        with tempfile.TemporaryFile() as fh:
            fh.write(raw)
            fh.seek(0)
            with tarfile.open(fileobj=fh) as tf:
                tf.extractall(d, filter="data") if sys.version_info >= (3, 12) else tf.extractall(d)
    return d


def load(name: str, where: str | None = None):
    """(test module, tool) of one commit.  One commit per process."""
    d = tree(name, where)
    sys.path.insert(0, str(d / "scripts"))
    t = importlib.import_module("test_coating_mpm_stage3b0_r3")
    t.setUpModule()          # its guard: the gate seed on the real core fails at once
    drv = t._drv()
    assert Path(drv.__file__).resolve().parent == (d / "scripts").resolve(), drv.__file__
    return t, drv
