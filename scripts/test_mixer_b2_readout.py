#!/usr/bin/env python3
"""Tests for the mixer B2 n = 3 readout block (docs/reviews/mixer_b2_multiseed_20261202/readout_block/).

    python3 scripts/test_mixer_b2_readout.py                      # tool under this interpreter
    python3 scripts/test_mixer_b2_readout.py --python <python3.8> # tool under another interpreter

Everything here is SYNTHETIC: a fake $HOME tree (directory names carry SYNTHETIC), 12-atom dumps, fake
sbatch / squeue / sacct in a temp PATH.  No real dump, no server, no scheduler.  The tool reads the
registered observer modules (8 from scripts/ + make_mixer_resume.py at commit 974181de3, the approved
B set) — only on these synthetic frames.

Scenarios (each on its own fresh synthetic tree):
  B   block: first line set +H, no bang, md5 gate, paste damage refused, installs the 9 approved modules
  G   good run (b2s3c na, resumed-log rlc1, count-rule observer): six arms OK, three pairs, aggregate,
      arithmetic = an independent recount in this test, nothing numeric on any screen, no home path in outputs
  R   rules: missing rule flag refused; b2s3c ga = B2S3 pair missing; na + post_runtime_matches false;
      RECOVERY_ONLY on an arm that is not B2S3C; resumed-log none = resumed arms refused by the
      registered log contract; count-rule registered3 excludes an arm whose counts differ
  F   frames: 233 frames, 235 frames, a changed frame (bytes) without record update, a frame whose
      TIMESTEP header disagrees with its name (records updated)
  O   observer: one approved module changed -> check and start refuse
  M   missing arm; missing collection folder
  S   C/U swap: pointer + collection swapped between B2S2U and B2S2C; a U archive carrying the C deck
  L   RLC-1 unit negatives (resume step, missing Loop, two Loops in the original log, atom count)
  Q   scheduler: same-name job, cpu-60 capacity, sbatch arguments, a second start needs --again
  E   embedded constants = committed records (release, records, archive hashes, observer set, registered sha)
  X   real-mode selfcheck (no data): PRECAL_R1_B2_U/C reference binding, planned counts, t0 34, window 134-233
"""
import argparse
import base64
import copy
import gzip
import hashlib
import importlib.util
import io
import json
import math
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
import time
from fractions import Fraction

import numpy as np

REPO = Path(__file__).resolve().parents[1]
BLOCK_DIR = REPO / "docs/reviews/mixer_b2_multiseed_20261202/readout_block"
TOOL_SRC = BLOCK_DIR / "mixer_b2_readout.py"
MAKE_BLOCK = BLOCK_DIR / "make_block.py"
DEST = "mixer_b2_readout_20261208"

APPROVED = {
    "mixer_precal_observe": "bb2f322987fa6eb2e49159e6cc1447f5264036fc9cd84b3f4d59a60ffbc63710",
    "mixer_precal_prepare": "6e2eb695b702f71c4bfb1bc32c6bf8643e7f0b0a93df59ec6f4310aeca5514c6",
    "mixer_contact_reader": "6cba281e6c72ca8317117542a0e706d75ce8eea63ed9094e7e7292c2c1f6b6de",
    "measure_mixing_index": "4375ec56c39ac997b9eca4d0bf30feb8ded06456a722329550230c1e0867c31a",
    "measure_bed_aspect": "b3ab8d59561f0a28d920f0e81cb590ca98391a3b81410ca619bf97f0e63d7880",
    "make_mixer_deck": "dc253bc8319077bc1e41635ae30ec588eb4a14c899db075e064192c4ef9cf6f7",
    "mixer_deck_readback": "791f72e96bd72d1ad118d347e5dbfdc5fd67e8b30e2ee602c6fbf7109f37091a",
    "mixer_deck_diff": "3642fd8bec56c6d55fbb602950338be248792bb4ea5d25ab95b981bc2fe335b3",
    "make_mixer_resume": "b0930cd7704fa2298578c147ccdb5f4e38780c867193a221783affc2cd82279e",
}
MMR_COMMIT = "974181de3"
DE = 32976
NFR = 234
T0_ORD = 34
WIN = list(range(134, 234))
RUNS = [1, 560606, 560606, 6595382]
TOTAL = sum(RUNS)
ROT = sum(RUNS[:3])
ORDER = ("B2S2U", "B2S2C", "B2S3U", "B2S3C", "B2S4U", "B2S4C")
SEEDS = {"B2S2": 15485863, "B2S3": 86028121, "B2S4": 104395301}
WAVE = {"B2S2": 1, "B2S3": 2, "B2S4": 3}
ORIG_JOB = {"B2S2U": "381062", "B2S2C": "381063", "B2S3U": "384761", "B2S3C": "384762", "B2S4U": "393709",
            "B2S4C": "393710"}
RESUME = {"B2S3U": dict(job="400131", ckpt=7000000, file="restart/a.bin", smoke="400123"),
          "B2S4U": dict(job="400132", ckpt=7200000, file="restart/b.bin", smoke="400124"),
          "B2S4C": dict(job="400133", ckpt=6800000, file="restart/b.bin", smoke="400125")}
DIRS = {"B2S2U": "collection_SYNTHETIC2u", "B2S2C": "collection_SYNTHETIC2c", "B2S3C": "collection_SYNTHETIC3c",
        "B2S3U": "collection_resume_SYNTHETIC3u", "B2S4U": "collection_resume_SYNTHETIC4u",
        "B2S4C": "collection_resume_SYNTHETIC4c"}
SYN_PIN = "SYNTHETIC_RELEASE_PIN"
PHASE_R = {1: 0.001, 2: 0.0005, 3: 0.0002}
TYPES = [1, 2, 2] + [3] * 9
ACTUAL_HEADER = "    Step    Atoms         KinEng            rke         Volume "
FINISH = ", finish time Tue Oct  6 19:30:09 2026"
RECORD_KEYS = ("case", "role", "ratio", "fr", "seed", "release_pin", "job_id", "job_end_id", "label", "scheduler",
               "runner_rc", "frame_count", "exact_frame_names", "post_runtime_matches", "w9", "post_runtime_error",
               "post_start_unix", "post_finished_unix", "job_end_unix", "disposition", "return_ready")

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name + ("" if ok or not detail else "  -- " + str(detail)[:600]), flush=True)
    return bool(ok)


def sha_b(data):
    return hashlib.sha256(data).hexdigest()


def sha(path):
    return sha_b(Path(path).read_bytes())


def canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def jbytes(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def git_show(rev_path):
    return subprocess.run(["git", "-C", str(REPO), "show", rev_path], stdout=subprocess.PIPE, check=True).stdout


# ─────────────────────────── synthetic run data ───────────────────────────
def deck_text(arm):
    return ("# SYNTHETIC mixer readout test deck for %s - not a simulation input\n"
            "units si\n"
            "region box block -0.1 0.1 -0.1 0.1 -0.1 0.1 units box\n"
            "create_box 4 box\n"
            "timestep 2.373e-07\n"
            "fix mvD all move/mesh mesh Drum rotate origin 0 0 0 axis 1 0 0 period 0.782508\n"
            "thermo_style custom step atoms ke c_rke vol\n"
            "thermo 5000\n"
            "dump dmp all custom 32976 post/mix_*.liggghts id type x y z radius\n"
            "restart 200000 restart/a.bin restart/b.bin\n"
            "run 1\nrun 560606\nrun 560606\nrun 6595382\n" % arm)


def positions(arm, k, stream, n=12):
    """Synthetic coordinates — clustered C arms, spread U arms; different per frame and per stream."""
    h = int(sha_b(("SYNTHETIC|%s|%d|%s" % (arm, k, stream)).encode())[:12], 16)
    rng = np.random.default_rng(h)
    side = 0.0016 if arm.endswith("C") else 0.0026
    P = rng.uniform(-side, side, size=(n, 3))
    P[0] = (0.0, 0.0, 0.0)
    return P


def dump_bytes(step, P, types, ids=None, header_step=None):
    n = len(types)
    ids = list(range(1, n + 1)) if ids is None else ids
    lines = ["ITEM: TIMESTEP", str(step if header_step is None else header_step), "ITEM: NUMBER OF ATOMS", str(n),
             "ITEM: BOX BOUNDS pp pp pp", "-0.1 0.1", "-0.1 0.1", "-0.1 0.1", "ITEM: ATOMS id type x y z radius"]
    for i in range(n):
        x, y, z = (repr(float(v)) for v in P[i])
        lines.append("%d %d %s %s %s %s" % (ids[i], types[i], x, y, z, repr(PHASE_R[types[i]])))
    return ("\n".join(lines) + "\n").encode("ascii")


def row(step, atoms):
    return "%8d %8d %14.8g %14.8g %14.8g " % (step, atoms, 3.2685651e-12, 1.0960987e-10, 2.7589053e-05)


def fresh_log(deck, atoms, cut_at=None, partial=False, loops=4):
    out = ["LIGGGHTS (Version LIGGGHTS-PUBLIC 3.8.0, SYNTHETIC test log)"]
    out += [ln for ln in deck.split("\n") if ln.strip() and not ln.startswith("run ")]
    step = 0
    for k, r in enumerate(RUNS):
        out += ["run %d" % r, "Setting up run at Tue Oct  6 15:00:00 2026", "", "Memory usage per processor = 1.0 Mbytes",
                ACTUAL_HEADER]
        if cut_at is not None and k == 3:
            s = step
            while s <= cut_at:
                out.append(row(s, atoms))
                s += 500000 if s > step else 5000
            text = "\n".join(out) + "\n"
            if partial:
                text += "%8d %8d %14.8g" % (s, atoms, 3.2e-12)
            return text
        out += [row(step, atoms), row(step + r, atoms)]
        if k < loops:
            out.append("Loop time of 1.5 on 20 procs for %d steps with %d atoms%s" % (r, atoms, FINISH))
        step += r
    return "\n".join(out) + "\n"


def resume_log(in_resume, ckpt, atoms, ckfile, resume_value=None, loop=True, loop_atoms=None, row_atoms=None):
    out = ["LIGGGHTS (Version LIGGGHTS-PUBLIC 3.8.0, SYNTHETIC test log)"]
    for ln in in_resume.split("\n"):
        if not ln.strip():
            continue
        if ln.startswith("run "):
            continue
        out.append(ln)
        if ln.startswith("read_restart"):
            out += ["Reading restart file ...", "  restoring atom style sphere from restart"]
        if ln.startswith("print"):
            out.append("RESUME_STEP %d" % (ckpt if resume_value is None else resume_value))
    out += ["run %d upto" % TOTAL, "Setting up run at Tue Oct  6 15:00:00 2026", "",
            "Memory usage per processor = 1.0 Mbytes", ACTUAL_HEADER]
    ra = atoms if row_atoms is None else row_atoms
    out += [row(ckpt, ra), row(ckpt + 5000, ra), row(TOTAL, ra)]
    if loop:
        out.append("Loop time of 2.5 on 20 procs for %d steps with %d atoms%s" % (
            TOTAL - ckpt, ra if loop_atoms is None else loop_atoms, FINISH))
    out.append("Total wall time: 0:00:03")
    return "\n".join(out) + "\n"


def transform_resume(deck, ckfile, ckpt):
    spec = importlib.util.spec_from_file_location("syn_mmr", str(REPO / "scripts/make_mixer_resume.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.transform(deck, ckfile, ckpt)[0]


class Fixture:
    """A synthetic ibb-like $HOME with the six B2 arms, their return pointers and collection archives,
    plus the matching test profile (the stand-in for the committed records)."""

    def __init__(self, root, mutate=None):
        self.root = Path(root)
        self.home = self.root / "home"
        self.tool = self.home / DEST
        self.slurm = self.root / "slurm"
        self.bin = self.root / "bin"
        for d in (self.home, self.slurm, self.bin):
            d.mkdir(parents=True, exist_ok=True)
        self.mut = mutate or {}
        self.arm_files = {}
        self.records = {}
        self.frames = {}
        self.build()

    # -- data per arm --
    def arm_data(self, arm):
        fam, role = arm[:-1], arm[-1]
        seed = SEEDS[fam]
        case = "MIXER_B2_" + arm
        deck = deck_text(arm)
        meta = {"label": "SYNTHETIC", "arm": case, "seed": seed, "deck_sha256": sha_b(deck.encode()),
                "deck_bytes": len(deck.encode()), "steps": {"t0_planned": T0_ORD * DE, "dump_every": DE}}
        types = list(TYPES)
        ids = list(range(1, len(types) + 1))
        if self.mut.get("drop_atom") == arm:  # one SE never inserted: D13 allows it, registered3 does not
            types = types[:-1]
            ids = ids[:-1]
        files = {"in.mixer": deck.encode(), "deck_meta.json": jbytes(meta),
                 "Drum.stl": b"solid SYNTHETIC Drum\nendsolid\n", "Front.stl": b"solid SYNTHETIC Front\nendsolid\n",
                 "Back.stl": b"solid SYNTHETIC Back\nendsolid\n",
                 "n_expected": b"12\n", "submission.claim.json": b"{}\n"}
        if self.mut.get("deck_from") and self.mut["deck_from"][0] == arm:
            other = self.mut["deck_from"][1]
            files["in.mixer"] = deck_text(other).encode()
        frames = {}
        kind = "resumed" if arm in RESUME else "fresh"
        ck_ord = RESUME[arm]["ckpt"] // DE if kind == "resumed" else None
        for k in range(1, NFR + 1):
            stream = "orig" if (kind == "fresh" or k <= ck_ord) else "resume"
            P = positions(arm, k, stream, n=len(types))
            frames[k] = (P, types, ids)
            files["post/mix_%d.liggghts" % (k * DE)] = dump_bytes(k * DE, P, types, ids)
        if kind == "resumed":
            r = RESUME[arm]
            for k in range(ck_ord + 1, ck_ord + 3):
                P = positions(arm, k, "orig", n=len(types))
                files["post_pre_resume_%d/mix_%d.liggghts" % (r["ckpt"], k * DE)] = dump_bytes(k * DE, P, types, ids)
            files["log.liggghts"] = fresh_log(deck, len(types), cut_at=6830000,
                                              partial=self.mut.get("partial_tail", True)).encode()
            files["log.lmp"] = files["log.liggghts"]
            in_resume = transform_resume(deck, r["file"], r["ckpt"])
            files["in.resume"] = in_resume.encode()
            files["log.resume.liggghts"] = resume_log(in_resume, r["ckpt"], len(types), r["file"]).encode()
            files["resume_receipt.json"] = jbytes({"run_dir": "/SYNTHETIC/run", "checkpoint_step": r["ckpt"],
                                                   "checkpoint_file": r["file"], "run_total": TOTAL, "target": TOTAL,
                                                   "rotation_start": ROT})
            files["restart/a.bin"] = b"SYNTHETIC restart a"
            files["restart/b.bin"] = b"SYNTHETIC restart b"
            files["restart/resume_from_%d.bin" % r["ckpt"]] = b"SYNTHETIC restart copy"
            files["job_start.json"] = jbytes({"job_id": ORIG_JOB[arm], "case": case, "argv": ["SYNTHETIC"],
                                              "start_unix": 1796000000.0})
            files["job_start.resume.json"] = jbytes({"job_id": r["job"], "case": case, "kind": "resume",
                                                     "argv": ["SYNTHETIC"], "start_unix": 1796700000.0})
            files["job_end.resume.json"] = jbytes({"job_id": r["job"], "returncode": 0, "end_unix": 1796731974.0,
                                                   "state": "EXITED_REQUIRES_QUALIFICATION"})
        else:
            files["log.liggghts"] = fresh_log(deck, len(types)).encode()
            files["job_start.json"] = jbytes({"job_id": ORIG_JOB[arm], "case": case, "argv": ["SYNTHETIC"],
                                              "start_unix": 1796000000.0})
            files["job_end.json"] = jbytes({"job_id": ORIG_JOB[arm], "returncode": 0, "end_unix": 1796292035.5,
                                            "state": "EXITED_REQUIRES_QUALIFICATION"})
        if self.mut.get("orig_job_end") == arm:
            files["job_end.json"] = jbytes({"job_id": ORIG_JOB[arm], "returncode": 143, "end_unix": 1796500000.0,
                                            "state": "TECH_HOLD"})
        for hook in self.mut.get("files_hooks", []):
            hook(arm, files)
        self.frames[arm] = frames
        return files, meta

    def record(self, arm, fam):
        role = arm[-1]
        kind = "resumed" if arm in RESUME else "fresh"
        job = RESUME[arm]["job"] if kind == "resumed" else ORIG_JOB[arm]
        end = 1796731974.0 if kind == "resumed" else 1796292035.5
        rec = {"case": "MIXER_B2_" + arm, "role": arm, "ratio": 0.1 if role == "U" else 1.0, "fr": 0.0827,
               "seed": SEEDS[fam], "release_pin": SYN_PIN, "job_id": job, "job_end_id": job,
               "label": "DEVELOPMENT_DATA_ONLY",
               "scheduler": {"job_id": job, "state": "COMPLETED", "exit_code": "0:0",
                             "raw": [job, "COMPLETED", "0:0", "1-00:00:00", "2026-12-02T00:00:00", "2026-12-03T00:00:00"]},
               "runner_rc": 0, "frame_count": 234, "exact_frame_names": True, "post_runtime_matches": True,
               "w9": "LIVE_TERMINAL_MATCH", "post_runtime_error": None, "post_start_unix": end + 10.0,
               "post_finished_unix": end + 20.0, "job_end_unix": end, "disposition": "COMPLETE", "return_ready": True}
        if arm == "B2S3C":
            rec.update(w9="RECOVERY_ONLY", disposition="TECH_MISSING", return_ready=False,
                       post_start_unix=end + 129000.0, post_finished_unix=end + 129003.0)
        if kind == "resumed":
            r = RESUME[arm]
            rec["resume"] = {"label": "RESUMED_FROM_CHECKPOINT", "tool": "mixer_b2_resume/2 (SYNTHETIC)",
                             "tool_sha256": "0" * 64, "make_mixer_resume_sha256": "0" * 64,
                             "original_job_id": ORIG_JOB[arm],
                             "original_return": {"directory": "collection_SYNTHETICorig",
                                                 "archive_hashes": {"b2_report.tar.gz": "1" * 64,
                                                                    "b2_full_result.tar.gz": "2" * 64},
                                                 "disposition": "TECH_MISSING_TIMEOUT", "frame_count": 214},
                             "checkpoint_step": r["ckpt"], "checkpoint_file": r["file"], "checkpoint_choice": "newest",
                             "progress": {"step": r["ckpt"] + 50000, "source": "dump"},
                             "checkpoint_sha256": "3" * 64, "resume_receipt_sha256": None, "in_resume_sha256": None,
                             "frames_from_original": r["ckpt"] // DE, "frames_from_resume": NFR - r["ckpt"] // DE,
                             "smoke": {"attempt": 1, "job_id": r["smoke"], "result": "PASS"}, "walltime": "0-20:00:00",
                             "live_monitor": True, "overlap": {"frames": 2, "identical": 0, "differs": 2},
                             "note": "SYNTHETIC"}
        for hook in self.mut.get("record_hooks", []):
            hook(arm, rec)
        return rec

    def build(self):
        waves = {}
        for fam in ("B2S2", "B2S3", "B2S4"):
            w = WAVE[fam]
            wroot = self.home / "SYNTHETIC_tasks" / ("mixer-b2-ms-w%d" % w)
            arms = {fam + "U": 0.1, fam + "C": 1.0}
            files_dict = {"fr_pair.py": "4" * 64, "worker.sh": "5" * 64}
            datas = {}
            for arm in arms:
                files, meta = self.arm_data(arm)
                datas[arm] = files
                for n in ("in.mixer", "deck_meta.json", "Drum.stl", "Front.stl", "Back.stl"):
                    base = deck_text(arm).encode() if n == "in.mixer" else files[n]
                    files_dict["assets/%s/%s" % (arm, n)] = sha_b(base)
            release = {"pin": SYN_PIN, "arms": arms, "seed": SEEDS[fam], "wave": w, "fr": 0.0827, "NP": 20,
                       "dump_every": DE, "expected_frames": NFR, "eval_rev2_frames_1based": [134, 233],
                       "t0_ordinal": T0_ORD, "prereg": "docs/reviews/mixer_b2_multiseed_20261202/preregistration.md",
                       "files": files_dict, "hours": 48, "account_cap": 60, "max_pair_cpus": 40,
                       "rpm": 76.67653377936789, "B2_ref_source_sha256": "6" * 64}
            for hook in self.mut.get("release_hooks", []):
                hook(fam, release)
            wroot.mkdir(parents=True)
            (wroot / "release.json").write_bytes(jbytes(release))
            if w == 1:
                sbuf = io.BytesIO()
                with gzip.GzipFile(fileobj=sbuf, mode="wb", mtime=0) as gz:
                    with tarfile.open(fileobj=gz, mode="w") as t:
                        data = jbytes(release)
                        ti = tarfile.TarInfo("release.json")
                        ti.size = len(data)
                        t.addfile(ti, io.BytesIO(data))
                (wroot / "source.tar.gz").write_bytes(sbuf.getvalue())
            waves[str(w)] = release
            for arm in arms:
                ctx = wroot / "arms" / arm
                run = ctx / ("MIXER_B2_" + arm)
                (run / "post").mkdir(parents=True)
                (run / "in.mixer").write_bytes(datas[arm]["in.mixer"])
                (run / "post" / ("mix_%d.liggghts" % (T0_ORD * DE))).write_bytes(
                    datas[arm]["post/mix_%d.liggghts" % (T0_ORD * DE)])
                (ctx / "submission.json").write_bytes(jbytes({"case": "MIXER_B2_" + arm, "job_id": ORIG_JOB[arm]}))
                coll = ctx / DIRS[arm]
                coll.mkdir()
                full = io.BytesIO()
                with gzip.GzipFile(fileobj=full, mode="wb", mtime=0) as gz:
                    with tarfile.open(fileobj=gz, mode="w") as t:
                        for rel in sorted(datas[arm]):
                            data = datas[arm][rel]
                            ti = tarfile.TarInfo("MIXER_B2_%s/%s" % (arm, rel))
                            ti.size = len(data)
                            ti.mode = 0o600
                            t.addfile(ti, io.BytesIO(data))
                full_b = full.getvalue()
                for hook in self.mut.get("archive_hooks", []):
                    full_b = hook(arm, full_b)
                rep_b = ("SYNTHETIC report for %s\n" % arm).encode()
                (coll / "b2_full_result.tar.gz").write_bytes(full_b)
                (coll / "b2_report.tar.gz").write_bytes(rep_b)
                hashes = {"b2_report.tar.gz": sha_b(rep_b), "b2_full_result.tar.gz": sha_b(full_b)}
                if self.mut.get("stale_archive_hash") == arm:
                    hashes = dict(hashes, **{"b2_full_result.tar.gz": self.mut["stale_hash"][arm]})
                (coll / "SHA256SUMS").write_text("".join("%s  %s\n" % (h, n) for n, h in hashes.items()), encoding="ascii")
                rec = self.record(arm, fam)
                if arm in RESUME:
                    rec["resume"]["resume_receipt_sha256"] = sha_b(datas[arm]["resume_receipt.json"])
                    rec["resume"]["in_resume_sha256"] = sha_b(datas[arm]["in.resume"])
                self.records[arm] = rec
                pointer = dict(rec, directory=DIRS[arm], archive_hashes=hashes)
                if arm in RESUME:
                    (ctx / "resume_20261208").mkdir()
                    (ctx / "resume_20261208" / "return.json").write_bytes(jbytes(pointer))
                    (ctx / "return.json").write_bytes(jbytes({"case": "MIXER_B2_" + arm, "disposition": "TECH_MISSING_TIMEOUT",
                                                              "directory": "collection_SYNTHETICorig"}))
                else:
                    (ctx / "return.json").write_bytes(jbytes(pointer))
                self.arm_files[arm] = dict(datas[arm], _hashes=hashes)
        self.profile = self.make_profile(waves)
        for hook in self.mut.get("profile_hooks", []):
            hook(self.profile)
        self.profile_path = self.root / "SYNTHETIC_profile.json"
        self.profile_path.write_bytes(jbytes(self.profile))
        self.write_fakes()

    def make_profile(self, waves):
        arms = {}
        for arm in ORDER:
            fam, role = arm[:-1], arm[-1]
            kind = "resumed" if arm in RESUME else "fresh"
            e = {"wave": WAVE[fam], "role": role, "seed": SEEDS[fam], "ratio": 0.1 if role == "U" else 1.0,
                 "kind": kind, "original_job": ORIG_JOB[arm],
                 "job": RESUME[arm]["job"] if kind == "resumed" else ORIG_JOB[arm],
                 "pointer": "resume_20261208/return.json" if kind == "resumed" else "return.json",
                 "directory": DIRS[arm], "archives": self.arm_files[arm]["_hashes"],
                 "record": self.records[arm]}
            arms[arm] = e
        ph = {"AM_P": {"type": 1, "radius_m": PHASE_R[1]}, "AM_S": {"type": 2, "radius_m": PHASE_R[2]},
              "SE": {"type": 3, "radius_m": PHASE_R[3]}}

        def binding(role):
            pm = {"phases": copy.deepcopy(ph), "n_planned": 12, "revolutions": 2,
                  "meta_steps": {"t0_planned": T0_ORD * DE, "dump_every": DE}, "arm": "SYNTHETIC",
                  "seed": 32452843, "n_expected_file": None}
            return {"case_id": "PRECAL_SYNTHETIC_" + role, "role": role, "phases": copy.deepcopy(ph), "n_planned": 12,
                    "expected_counts": {"1": 1, "2": 2, "3": 9}, "revolutions": 2, "seed": 32452843,
                    "r_container": 0.5, "axis": "x", "np_proposed": 20, "frame_pm": pm,
                    "density_generation": "lab20261014",
                    "geometry": {"axis": "x", "r_container": 0.5, "length": 0.2, "cgf": 151.4},
                    "registered": None, "execution_authorized": False}
        return {"label": "SYNTHETIC test profile", "release_pin": SYN_PIN, "dump_every": DE, "n_frames": NFR,
                "t0_ordinal": T0_ORD, "window": [134, 233], "runs": RUNS,
                "registered_counts": {"SE": 9, "AM_P": 1, "AM_S": 2},
                "observer": dict(APPROVED), "registered_observer": "mixer_precal_observe",
                "reference": "synthetic", "reference_bindings": {"U": binding("U"), "C": binding("C")},
                "waves": waves, "arms": arms}

    def write_fakes(self):
        py = sys.executable
        progs = {"sbatch": FAKE_SBATCH, "squeue": FAKE_SQUEUE, "sacct": FAKE_SACCT}
        for name, text in progs.items():
            p = self.bin / name
            p.write_text(text.replace("@PY@", py), encoding="utf-8")
            p.chmod(0o755)

    def env(self, tool_py, **extra):
        e = dict(os.environ)
        for k in ("MB2READ_PROFILE", "MB2READ_PY", "MB2READ_ENV"):
            e.pop(k, None)
        e.update(HOME=str(self.home), USER="syntheticuser", PATH=str(self.bin) + os.pathsep + e.get("PATH", ""),
                 FAKE_SLURM_STATE=str(self.slurm), MB2READ_PROFILE=str(self.profile_path), MB2READ_PY=tool_py,
                 PYTHONDONTWRITEBYTECODE="1")
        e.update({k: str(v) for k, v in extra.items()})
        return e


FAKE_SBATCH = r'''#!@PY@
import json, os, subprocess, sys, time
from pathlib import Path
S = Path(os.environ["FAKE_SLURM_STATE"])
args = sys.argv[1:]
with open(S / "sbatch_calls.jsonl", "a") as f:
    f.write(json.dumps({"argv": args, "t": time.time()}) + "\n")
if os.environ.get("FAKE_SBATCH_FAIL") == "1":
    sys.stderr.write("sbatch: error: fake refusal\n"); sys.exit(1)
opts, flags, script = {}, set(), None
for x in args:
    if x.startswith("--"):
        k, eq, v = x[2:].partition("=")
        if eq: opts[k] = v
        else: flags.add(k)
    else:
        script = x
nid = S / "next_id"
jid = int(nid.read_text()) if nid.exists() else 700001
nid.write_text(str(jid + 1))
env = dict(os.environ)
env.update(SLURM_JOB_ID=str(jid), SLURM_CPUS_PER_TASK=opts.get("cpus-per-task", "1"), SLURM_NTASKS=opts.get("ntasks", "1"),
           SLURM_JOB_NAME=opts.get("job-name", ""))
with open(opts["output"], "w") as o, open(opts["error"], "w") as e:
    rc = subprocess.run(["bash", script], cwd=opts["chdir"], stdout=o, stderr=e, env=env).returncode
(S / "jobs").mkdir(exist_ok=True)
(S / "jobs" / ("%d.json" % jid)).write_text(json.dumps({"id": str(jid), "name": opts.get("job-name"),
    "state": "COMPLETED" if rc == 0 else "FAILED", "exit": "%d:0" % rc, "opts": opts}))
print(jid)
'''

FAKE_SQUEUE = r'''#!@PY@
import os, sys
if os.environ.get("FAKE_SQUEUE_FAIL") == "1":
    sys.stderr.write("slurm_load_jobs error: Socket timed out\n"); sys.exit(1)
a = sys.argv[1:]
rows = [r for r in (os.environ.get("FAKE_SQUEUE_ROWS") or "").split(";") if r.strip()]
if "-j" in a:
    jid = a[a.index("-j") + 1]
    hit = [r for r in rows if r.split("|")[0] == jid]
    if hit:
        print(hit[0].split("|")[2]); sys.exit(0)
    sys.stderr.write("slurm_load_jobs error: Invalid job id specified\n"); sys.exit(1)
for r in rows:
    print(r)
'''

FAKE_SACCT = r'''#!@PY@
import json, os, sys
from pathlib import Path
S = Path(os.environ["FAKE_SLURM_STATE"])
a = sys.argv[1:]
jid = a[a.index("-j") + 1]
p = S / "jobs" / (jid + ".json")
if not p.exists():
    sys.exit(0)
j = json.loads(p.read_text())
print("%s|%s|%s|00:00:05|2026-12-08T00:00:00|2026-12-08T00:00:05" % (jid, j["state"], j["exit"]))
'''


# ─────────────────────────── running the tool ───────────────────────────
class Runner:
    def __init__(self, tool_py):
        self.py = tool_py
        self.block_text = None

    def build_block(self, out):
        r = subprocess.run([sys.executable, str(MAKE_BLOCK), "--out", str(out)], stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE, universal_newlines=True)
        return r

    def install(self, fx, block_path):
        r = subprocess.run(["bash", str(block_path)], cwd=str(fx.home), env=fx.env(self.py), stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE, universal_newlines=True, timeout=600)
        return r

    def tool(self, fx, *args, timeout=1800, **extra):
        r = subprocess.run([self.py, "-I", "-B", str(fx.tool / "mixer_b2_readout.py")] + list(args), cwd=str(fx.home),
                           env=fx.env(self.py, **extra), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           universal_newlines=True, timeout=timeout)
        return r


GOOD_RULES = ["--b2s3c", "na", "--resumed-log", "rlc1", "--count-rule", "observer"]


def latest_run(fx):
    runs = sorted((fx.tool / "runs").glob("*")) if (fx.tool / "runs").is_dir() else []
    return runs[-1] if runs else None


def load_out(fx):
    run = latest_run(fx)
    if run is None or not (run / "out" / "readout.json").is_file():
        return None, None, run
    arms = {}
    for p in sorted((run / "out" / "arms").glob("*.json")):
        arms[p.stem] = json.loads(p.read_bytes())
    return json.loads((run / "out" / "readout.json").read_bytes()), arms, run


def numeric_leak(text):
    """Screens may show integers (job ids, frame counts, sizes) and sha256 hex — never a decimal number."""
    return [m.group(0) for m in re.finditer(r"(?<![0-9A-Za-z])[-+]?[0-9]+\.[0-9]+", text)]


# ─────────────────────────── independent recount ───────────────────────────
def recount(P, types):
    t = np.asarray(types)
    r = np.array([PHASE_R[x] for x in types])
    se = np.flatnonzero(t == 3)
    am = np.flatnonzero(t < 3)
    n = len(se)
    parent = list(range(n))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for a in range(n):
        for b in range(a + 1, n):
            u = P[se[b]] - P[se[a]]
            if float(np.dot(u, u)) < (r[se[a]] + r[se[b]]) ** 2:
                parent[find(a)] = find(b)
    roots = [find(i) for i in range(n)]
    sizes = {x: roots.count(x) for x in set(roots)}
    clustered = sum(1 for i in range(n) if sizes[roots[i]] >= 2)
    attached = 0
    for i in range(n):
        for j in am:
            u = P[se[i]] - P[j]
            if float(np.dot(u, u)) < (r[se[i]] + r[j]) ** 2:
                attached += 1
                break
    return n, clustered, attached


def expected_readout(fx):
    out = {}
    for fam in ("B2S2", "B2S3", "B2S4"):
        res = {}
        for role in "UC":
            arm = fam + role
            tot_c = tot_a = 0
            n_se = None
            for k in WIN:
                P, types, _ = fx.frames[arm][k]
                n, c, a = recount(P, types)
                n_se = n
                tot_c += c
                tot_a += a
            res[role] = (Fraction(tot_c, 100 * n_se), Fraction(tot_a, 100 * n_se))
        out[fam] = (res["C"][0] - res["U"][0], res["C"][1] - res["U"][1])
    return out


# ─────────────────────────── scenarios ───────────────────────────
def scenario(tmp, name, mutate=None):
    d = Path(tempfile.mkdtemp(prefix="SYNTHETIC_" + name + "_", dir=str(tmp)))
    return Fixture(d, mutate)


def run_good(R, tmp, block):
    fx = scenario(tmp, "good")
    ins = R.install(fx, block)
    check("B1 block installs and its check passes on the good tree", "CHECK_OK arms=6" in ins.stdout,
          ins.stdout[-1500:] + ins.stderr[-800:])
    check("B2 observer modules installed = approved set",
          all((fx.tool / "observer" / (n + ".py")).is_file() and sha(fx.tool / "observer" / (n + ".py")) == h
              for n, h in APPROVED.items()))
    r = R.tool(fx, "start", *GOOD_RULES)
    check("G1 start submits once and the job finishes", r.returncode == 0 and "START_OK job=" in r.stdout,
          r.stdout[-1500:] + r.stderr[-1500:])
    readout, arms, run = load_out(fx)
    check("G2 readout.json and six arm files written", readout is not None and sorted(arms or {}) == sorted(ORDER))
    if readout is None:
        return fx, None
    slurm_out = (run / "slurm.out").read_text(encoding="utf-8")
    check("G3 six arms OK and eligible", all(arms[a]["status"] == "OK" for a in ORDER)
          and all(readout["arms"][a]["eligible"] is True for a in ORDER), {a: (arms[a]["status"], arms[a].get("reasons"))
                                                                              for a in ORDER})
    check("G4 three valid pairs and the registered aggregate", readout["pairs_valid"] == 3
          and readout["aggregate"]["status"] == "THREE_SEED_PAIRS")
    exp = expected_readout(fx)
    ok = True
    for fam, (dcl, dat) in exp.items():
        p = readout["pairs"][fam]
        ok &= Fraction(p["metrics"]["se_frac_in_clusters"]["exact_fraction_delta"]) == dcl
        ok &= Fraction(p["metrics"]["se_attached_any_frac"]["exact_fraction_delta"]) == dat
    check("G5 per-seed C-U = independent recount in this test (exact fractions)", ok)
    agg = readout["aggregate"]
    ok = True
    for key, idx in (("se_frac_in_clusters", 0), ("se_attached_any_frac", 1)):
        v = [float(100 * exp[f][idx]) for f in ("B2S2", "B2S3", "B2S4")]
        mean = sum(v) / 3
        sd = math.sqrt(sum((x - mean) ** 2 for x in v) / 2)
        half = 4.30265 * sd / math.sqrt(3)
        m = agg["metrics"][key]
        ok &= math.isclose(m["seed_mean_pp"], mean, rel_tol=1e-12, abs_tol=1e-12)
        ok &= math.isclose(m["seed_sd_pp"], sd, rel_tol=1e-12, abs_tol=1e-12)
        ok &= math.isclose(m["ci95_pp"][0], mean - half, rel_tol=1e-12, abs_tol=1e-12)
        ok &= math.isclose(m["ci95_pp"][1], mean + half, rel_tol=1e-12, abs_tol=1e-12)
    clu, att = agg["metrics"]["se_frac_in_clusters"], agg["metrics"]["se_attached_any_frac"]
    ok &= agg["both_practical_directions"] == (clu["ci95_pp"][1] <= -2.0 and att["ci95_pp"][0] >= 2.0)
    check("G6 mean, sd (ddof 1), t 4.30265 interval and the two-direction rule = recomputed here", ok)
    screens = ins.stdout + r.stdout + slurm_out
    sh = R.tool(fx, "show")
    st = R.tool(fx, "status")
    screens += sh.stdout + st.stdout
    leaks = numeric_leak(screens)
    check("G7 no decimal number on any screen (block, start, job, show, status)", not leaks, leaks[:10])
    words = [w for w in ("%p", "ci95", "seed_mean", "both_practical", "exact_fraction") if w in screens]
    check("G8 no value field name on any screen", not words, words)
    blob = b""
    for p in sorted((run / "out").rglob("*")):
        if p.is_file():
            blob += p.read_bytes()
    blob += (run / "out.tgz").read_bytes() if (run / "out.tgz").is_file() else b""
    home_hits = [x for x in (str(fx.home).encode(), b"syntheticuser", b"/SYNTHETIC/run") if x in blob]
    check("G9 outputs carry no home path, user name or receipt run_dir", not home_hits, home_hits)
    sums = (run / "out" / "SHA256SUMS").read_text(encoding="ascii").splitlines()
    ok = bool(sums)
    for line in sums:
        h, n = line.split("  ", 1)
        ok &= sha(run / "out" / n) == h
    ok &= ("OUT_TGZ " + sha(run / "out.tgz")) in sh.stdout
    check("G10 SHA256SUMS of out/ and out.tgz hash printed by show", ok, sh.stdout[-800:])
    with tarfile.open(str(run / "out.tgz"), "r:gz") as t:
        names = t.getnames()
        mt = {m.mtime for m in t.getmembers()}
    check("G11 out.tgz = out/ files, deterministic member times", sorted(n for n in names if not n.endswith("/")) ==
          sorted("out/" + str(p.relative_to(run / "out")) for p in (run / "out").rglob("*") if p.is_file()) and mt == {0})
    a3 = arms["B2S3U"]
    check("G12 resumed arm: RLC-1 log record + resume binding recorded",
          a3["completion_log"]["rule"] == "RLC-1" and a3["resume"]["checkpoint_step"] == RESUME["B2S3U"]["ckpt"]
          and a3["frames"]["used"] == 101 and a3["frames"]["names"] == 234)
    check("G13 fresh arm: native registered log contract used", arms["B2S2U"]["completion_log"]["status"] == "MATCH"
          and arms["B2S2U"]["completion_log"].get("rule") == "native")
    rec = json.loads((run / "out" / "receipt.json").read_bytes())
    check("G14 receipt: observer digests, rules, interpreter versions, tool sha",
          rec["observer_sha256"] == APPROVED and rec["rules"] == {"b2s3c": "na", "resumed_log": "rlc1",
                                                                  "count_rule": "observer"}
          and rec["tool_sha256"] == sha(fx.tool / "mixer_b2_readout.py") and "numpy" in rec["runtime"])
    ob = {a: rec["arms"][a]["original_timeout_bundle"] for a in ORDER}
    check("G16 resumed arms: original TIMEOUT bundle folder reported (absent here), fresh arms none",
          all(ob[a] == {"present": False} for a in RESUME) and all(ob[a] is None for a in ORDER if a not in RESUME), ob)
    src = {a: rec["arms"][a]["wave_source_tar"] for a in ORDER}
    check("G15 source.tar.gz of each wave root reported (present + release member equal / absent)",
          src["B2S2U"]["present"] is True and src["B2S2U"]["release_member_equal"] is True
          and src["B2S4C"]["present"] is False and "CHECK_SOURCE wave=1 source_tar=present release_member_equal=yes"
          in ins.stdout, src)
    return fx, readout


def run_rules(R, tmp, block):
    fx = scenario(tmp, "rules")
    R.install(fx, block)
    r = R.tool(fx, "start", "--b2s3c", "na", "--resumed-log", "rlc1")
    check("R1 missing --count-rule is refused before any sbatch", r.returncode == 2 and "rules_missing" in r.stdout
          and not (fx.slurm / "sbatch_calls.jsonl").exists(), r.stdout[-600:] + r.stderr[-600:])
    r = R.tool(fx, "start", "--b2s3c", "maybe", "--resumed-log", "rlc1", "--count-rule", "observer")
    check("R2 unknown rule value refused", r.returncode == 2 and "STOP codes=rules_value" in r.stdout
          and not (fx.slurm / "sbatch_calls.jsonl").exists(), r.stdout[-400:])
    r = R.tool(fx, "start", "--b2s3c", "ga", "--resumed-log", "rlc1", "--count-rule", "observer")
    readout, arms, _ = load_out(fx)
    ok = readout is not None and readout["arms"]["B2S3C"]["eligible"] is False and readout["pairs_valid"] == 2 \
        and readout["aggregate"]["status"] == "NEED_THREE_VALID_SEEDS" and readout["pairs"]["B2S3"]["status"] == "MISSING"
    check("R3 b2s3c ga: B2S3C (RECOVERY_ONLY) missing, two pairs, no interval", ok,
          r.stdout[-800:] if readout is None else readout["arms"]["B2S3C"])

    def no_match(arm, rec):
        if arm == "B2S3C":
            rec["post_runtime_matches"] = False
    fx = scenario(tmp, "na_false", {"record_hooks": [no_match]})
    R.install(fx, block)
    R.tool(fx, "start", *GOOD_RULES)
    readout, _, _ = load_out(fx)
    check("R4 b2s3c na but post_runtime_matches false: still missing", readout is not None and
          readout["arms"]["B2S3C"]["eligible"] is False and readout["pairs_valid"] == 2)

    def rec_only(arm, rec):
        if arm == "B2S2U":
            rec.update(w9="RECOVERY_ONLY", disposition="TECH_MISSING", return_ready=False)
    fx = scenario(tmp, "other_recovery", {"record_hooks": [rec_only]})
    R.install(fx, block)
    R.tool(fx, "start", *GOOD_RULES)
    readout, _, _ = load_out(fx)
    check("R5 RECOVERY_ONLY on B2S2U stays missing under na (rule names B2S3C only)", readout is not None and
          readout["arms"]["B2S2U"]["eligible"] is False and readout["arms"]["B2S3C"]["eligible"] is True
          and readout["pairs_valid"] == 2)
    fx = scenario(tmp, "rlc_none")
    R.install(fx, block)
    R.tool(fx, "start", "--b2s3c", "na", "--resumed-log", "none", "--count-rule", "observer")
    readout, arms, _ = load_out(fx)
    ok = readout is not None and all(arms[a]["status"] == "TECH" and "log" in arms[a]["code"]
                                     for a in ("B2S3U", "B2S4U", "B2S4C")) and readout["pairs_valid"] == 1
    check("R6 resumed-log none: the registered fresh-log contract refuses the three resumed arms", ok,
          None if readout is None else {a: (arms[a]["status"], arms[a].get("reasons")) for a in ("B2S3U",)})
    fx = scenario(tmp, "count", {"drop_atom": "B2S4U"})
    R.install(fx, block)
    R.tool(fx, "start", *GOOD_RULES)
    readout, arms, _ = load_out(fx)
    check("R7 count-rule observer: D13 one missing atom accepted", readout is not None and
          arms["B2S4U"]["status"] == "OK" and readout["arms"]["B2S4U"]["eligible"] is True)
    shutil.rmtree(str(fx.tool / "runs"))
    R.tool(fx, "start", "--b2s3c", "na", "--resumed-log", "rlc1", "--count-rule", "registered3")
    readout, arms, _ = load_out(fx)
    check("R8 count-rule registered3: arm whose counts differ is excluded (pair missing)", readout is not None and
          readout["arms"]["B2S4U"]["eligible"] is False and readout["pairs"]["B2S4"]["status"] == "MISSING")


def run_frames(R, tmp, block):
    def drop_one(arm, files):
        if arm == "B2S2C":
            del files["post/mix_%d.liggghts" % (150 * DE)]
    fx = scenario(tmp, "f233", {"files_hooks": [drop_one]})
    R.install(fx, block)
    R.tool(fx, "start", *GOOD_RULES)
    readout, arms, _ = load_out(fx)
    check("F1 233 frames: arm refused (frame_set), pair missing", readout is not None and arms["B2S2C"]["status"] == "TECH"
          and arms["B2S2C"]["code"] == "frame_set" and readout["pairs"]["B2S2"]["status"] == "MISSING",
          None if readout is None else arms["B2S2C"])

    def add_one(arm, files):
        if arm == "B2S2U":
            files["post/mix_%d.liggghts" % (235 * DE)] = files["post/mix_%d.liggghts" % (234 * DE)]
    fx = scenario(tmp, "f235", {"files_hooks": [add_one]})
    R.install(fx, block)
    R.tool(fx, "start", *GOOD_RULES)
    readout, arms, _ = load_out(fx)
    check("F2 235 frames: arm refused (frame_set)", readout is not None and arms["B2S2U"]["code"] == "frame_set")

    def flip_byte(arm, blob):
        if not arm == "B2S4U":
            return blob
        raw = gzip.decompress(blob)
        i = raw.find(b"ITEM: ATOMS id type x y z radius\n1 1 ")
        raw = raw[:i + 40] + (b"7" if raw[i + 40:i + 41] == b"8" else b"8") + raw[i + 41:]
        return gzip.compress(raw, mtime=0)
    stale = {}
    fx0 = scenario(tmp, "fprobe")
    stale["B2S4U"] = fx0.arm_files["B2S4U"]["_hashes"]["b2_full_result.tar.gz"]
    fx = scenario(tmp, "fchanged", {"archive_hooks": [flip_byte], "stale_archive_hash": "B2S4U", "stale_hash": stale})

    def keep_profile(prof):
        prof["arms"]["B2S4U"]["archives"]["b2_full_result.tar.gz"] = stale["B2S4U"]
    keep_profile(fx.profile)
    fx.profile_path.write_bytes(jbytes(fx.profile))
    R.install(fx, block)
    R.tool(fx, "start", *GOOD_RULES)
    readout, arms, _ = load_out(fx)
    check("F3 one changed byte in a frame (records not updated): archive hash refused", readout is not None and
          arms["B2S4U"]["status"] == "TECH" and arms["B2S4U"]["code"] == "archive_hash", None if readout is None else
          arms["B2S4U"])

    def bad_header(arm, files):
        if arm == "B2S4C":
            k = 180
            P = positions(arm, k, "resume")
            files["post/mix_%d.liggghts" % (k * DE)] = dump_bytes(k * DE, P, TYPES, header_step=k * DE + 1)
    fx = scenario(tmp, "fheader", {"files_hooks": [bad_header]})
    R.install(fx, block)
    R.tool(fx, "start", *GOOD_RULES)
    readout, arms, _ = load_out(fx)
    check("F4 frame whose TIMESTEP disagrees with its name (records consistent): observer refuses",
          readout is not None and arms["B2S4C"]["status"] == "TECH" and arms["B2S4C"]["code"] == "observer",
          None if readout is None else arms["B2S4C"])


def run_frames2(R, tmp, block):
    def dup(arm, files):
        if arm == "B2S3C":
            files["post/mix_0%d.liggghts" % (40 * DE)] = files["post/mix_%d.liggghts" % (40 * DE)]
    fx = scenario(tmp, "fdup", {"files_hooks": [dup]})
    R.install(fx, block)
    R.tool(fx, "start", *GOOD_RULES)
    readout, arms, _ = load_out(fx)
    check("F5 a second spelling of one step (leading zero) under post/: refused (frame_set)", readout is not None and
          arms["B2S3C"]["status"] == "TECH" and arms["B2S3C"]["code"] == "frame_set", None if readout is None else
          arms["B2S3C"])
    def rename(arm, files):
        if arm == "B2S3C":
            files["post/mix_0%d.liggghts" % (40 * DE)] = files.pop("post/mix_%d.liggghts" % (40 * DE))
    fx = scenario(tmp, "fren", {"files_hooks": [rename]})
    R.install(fx, block)
    R.tool(fx, "start", *GOOD_RULES)
    readout, arms, _ = load_out(fx)
    check("F5b one frame renamed to a non-canonical spelling (no duplicate): refused (frame_set)", readout is not None
          and arms["B2S3C"]["status"] == "TECH" and arms["B2S3C"]["code"] == "frame_set", None if readout is None else
          arms["B2S3C"])
    fx = scenario(tmp, "origend", {"orig_job_end": "B2S4U"})
    R.install(fx, block)
    R.tool(fx, "start", *GOOD_RULES)
    readout, arms, _ = load_out(fx)
    check("F6 resumed arm whose original job left a job_end.json: read, and its presence recorded", readout is not None
          and arms["B2S4U"]["status"] == "OK" and arms["B2S4U"]["resume"]["original_job_end"]["present"] is True,
          None if readout is None else arms["B2S4U"])


def run_observer(R, tmp, block):
    fx = scenario(tmp, "obs")
    R.install(fx, block)
    p = fx.tool / "observer" / "mixer_contact_reader.py"
    p.write_bytes(p.read_bytes() + b"# changed\n")
    r = R.tool(fx, "check")
    check("O1 changed observer module: check stops (observer_sha)", r.returncode == 2 and "observer_sha" in r.stdout,
          r.stdout[-600:])
    r = R.tool(fx, "start", *GOOD_RULES)
    check("O2 changed observer module: start refuses, no sbatch", r.returncode == 2 and "observer_sha" in r.stdout
          and not (fx.slurm / "sbatch_calls.jsonl").exists())
    fx = scenario(tmp, "obs_reg")

    def other_registered(prof):
        prof["observer"]["mixer_precal_observe"] = "0" * 64
    other_registered(fx.profile)
    fx.profile_path.write_bytes(jbytes(fx.profile))
    R.install(fx, block)
    r = R.tool(fx, "check")
    check("O3 registered observer sha differs from the shipped file: check stops", r.returncode == 2
          and "observer_sha" in r.stdout)


def run_missing(R, tmp, block):
    fx = scenario(tmp, "miss")
    R.install(fx, block)
    shutil.rmtree(str(fx.home / "SYNTHETIC_tasks" / "mixer-b2-ms-w3" / "arms" / "B2S4C"))
    r = R.tool(fx, "check")
    check("M1 missing arm: check stops (missing)", r.returncode == 2 and "missing" in r.stdout, r.stdout[-600:])
    r = R.tool(fx, "start", *GOOD_RULES)
    check("M2 missing arm: start refuses", r.returncode == 2 and "missing" in r.stdout
          and not (fx.slurm / "sbatch_calls.jsonl").exists(), r.stdout[-400:])
    fx = scenario(tmp, "misscoll")
    R.install(fx, block)
    shutil.rmtree(str(fx.home / "SYNTHETIC_tasks" / "mixer-b2-ms-w1" / "arms" / "B2S2C" / DIRS["B2S2C"]))
    r = R.tool(fx, "check")
    check("M3 missing collection folder: check stops (collection)", r.returncode == 2 and "collection" in r.stdout,
          r.stdout[-600:])


def run_swap(R, tmp, block):
    fx = scenario(tmp, "swap")
    R.install(fx, block)
    w1 = fx.home / "SYNTHETIC_tasks" / "mixer-b2-ms-w1" / "arms"
    for name in ("return.json", None):
        if name:
            a, b = w1 / "B2S2U" / name, w1 / "B2S2C" / name
            ta, tb = a.read_bytes(), b.read_bytes()
            a.write_bytes(tb)
            b.write_bytes(ta)
    shutil.move(str(w1 / "B2S2U" / DIRS["B2S2U"]), str(w1 / "B2S2C" / DIRS["B2S2U"]))
    shutil.move(str(w1 / "B2S2C" / DIRS["B2S2C"]), str(w1 / "B2S2U" / DIRS["B2S2C"]))
    r = R.tool(fx, "check")
    check("S1 U/C pointer + collection swapped: check stops on the record (role, ratio, case)", r.returncode == 2
          and "record" in r.stdout, r.stdout[-800:])
    fx = scenario(tmp, "onefield")
    R.install(fx, block)
    ptr = fx.home / "SYNTHETIC_tasks" / "mixer-b2-ms-w1" / "arms" / "B2S2U" / "return.json"
    rec = json.loads(ptr.read_bytes())
    rec["ratio"] = 1.0
    ptr.write_bytes(jbytes(rec))
    r = R.tool(fx, "check")
    check("S4 pointer differing in one record field only (ratio; directory and hashes intact): check stops (record)",
          r.returncode == 2 and "record" in r.stdout and "ratio" in r.stdout, r.stdout[-600:])
    fx = scenario(tmp, "swapdeck", {"deck_from": ("B2S3C", "B2S3U")})
    R.install(fx, block)
    R.tool(fx, "start", *GOOD_RULES)
    readout, arms, _ = load_out(fx)
    check("S2 C archive carrying the U deck (archive hashes consistent): deck refused", readout is not None and
          arms["B2S3C"]["status"] == "TECH" and arms["B2S3C"]["code"] == "deck", None if readout is None else
          arms["B2S3C"])
    check("S3 pairing guard: pair B2S3 missing when its C arm is refused", readout is not None and
          readout["pairs"]["B2S3"]["status"] == "MISSING")


def observer_dir(tmp):
    """The nine approved modules in a fresh folder (scripts/ here + make_mixer_resume.py at commit 974181de3)."""
    d = Path(tempfile.mkdtemp(prefix="SYNTHETIC_observer_", dir=str(tmp)))
    for n in APPROVED:
        src = git_show(MMR_COMMIT + ":scripts/make_mixer_resume.py") if n == "make_mixer_resume" \
            else (REPO / "scripts" / (n + ".py")).read_bytes()
        (d / (n + ".py")).write_bytes(src)
    return d


def run_rlc(R, tmp, tool_mod_path):
    spec = importlib.util.spec_from_file_location("mb2read_tool", str(tool_mod_path))
    T = importlib.util.module_from_spec(spec)
    sys.modules["mb2read_tool"] = T
    spec.loader.exec_module(T)
    obs = T.load_observer(observer_dir(tmp), APPROVED)
    deck = deck_text("B2S3U")
    r = RESUME["B2S3U"]
    in_resume = transform_resume(deck, r["file"], r["ckpt"])
    orig = fresh_log(deck, 12, cut_at=6830000, partial=True).encode()
    good = resume_log(in_resume, r["ckpt"], 12, r["file"]).encode()
    rec = {"checkpoint_step": r["ckpt"], "checkpoint_file": r["file"]}
    facts = obs._deck_log_facts(deck.encode())

    def run(o, rl, ir=in_resume.encode(), ck=rec):
        try:
            return T.rlc1_contract(obs, o, RUNS, facts, rl, ir, ck), None
        except ValueError as exc:
            return None, str(exc)
    res, err = run(orig, good)
    check("L1 RLC-1 accepts the synthetic cut original log + resume log", res is not None and res["rule"] == "RLC-1", err)
    cases = [("L2 RESUME_STEP differs from the checkpoint", orig, resume_log(in_resume, r["ckpt"], 12, r["file"],
                                                                             resume_value=r["ckpt"] + 200000).encode()),
             ("L3 resume log without its Loop line", orig, resume_log(in_resume, r["ckpt"], 12, r["file"], loop=False).encode()),
             ("L4 original log with only two complete runs", fresh_log(deck, 12, loops=2).encode().replace(
                 b"Loop time of 1.5 on 20 procs for 6595382", b"Xoop"), good),
             ("L5 resume atoms differ from the original count", orig, resume_log(in_resume, r["ckpt"], 12, r["file"],
                                                                                 row_atoms=11, loop_atoms=11).encode()),
             ("L6 original log that completed all four runs (not a cut run)", fresh_log(deck, 12).encode(), good)]
    for name, o, rl in cases:
        res, err = run(o, rl)
        check(name + ": refused", res is None and bool(err), res)
    info = good.replace(b"Reading restart file ...\n", b"Reading restart file ...\n  read_restart CPU = 0 seconds\n")
    res, err = run(orig, info)
    check("L8 a 'read_restart CPU' info line next to the echo is not a second echo: accepted", res is not None, err)
    two = good.replace(b"Reading restart file ...\n", b"Reading restart file ...\nread_restart restart/b.bin\n")
    res, err = run(orig, two)
    check("L9 a second read_restart echo (another file): refused", res is None and bool(err))
    bad_ir = in_resume.replace("run %d upto" % TOTAL, "run %d upto" % (TOTAL - 1)).encode()
    res, err = run(orig, good, ir=bad_ir)
    check("L7 resume deck whose run target is not the original run total: refused", res is None)


def run_sched(R, tmp, block):
    fx = scenario(tmp, "sched")
    R.install(fx, block)
    r = R.tool(fx, "start", *GOOD_RULES, FAKE_SQUEUE_ROWS="9|mxb2read|RUNNING|6|cpu-60|cpu|1:00|1:00:00")
    check("Q1 same-name job in squeue: start refuses (same_name)", r.returncode == 2 and "same_name" in r.stdout
          and not (fx.slurm / "sbatch_calls.jsonl").exists(), r.stdout[-500:])
    r = R.tool(fx, "start", *GOOD_RULES, FAKE_SQUEUE_ROWS="8|other|RUNNING|58|cpu-60|cpu|1:00|1:00:00")
    check("Q2 cpu-60 would exceed 60 cores: start refuses (capacity)", r.returncode == 2 and "capacity" in r.stdout)
    r = R.tool(fx, "start", *GOOD_RULES, FAKE_SQUEUE_FAIL="1")
    check("Q3 squeue failure is not read as an empty queue", r.returncode == 2 and "squeue" in r.stdout)
    r = R.tool(fx, "start", *GOOD_RULES, FAKE_SQUEUE_ROWS="8|gpujob|RUNNING|58|rtx3090-5|rtx3090|1:00|1:00:00")
    calls = [json.loads(x) for x in (fx.slurm / "sbatch_calls.jsonl").read_text().splitlines()] \
        if (fx.slurm / "sbatch_calls.jsonl").exists() else []
    argv = calls[0]["argv"] if calls else []
    want = {"--parsable", "--no-requeue", "--partition=cpu", "--qos=cpu-60", "--nodes=1", "--ntasks=1",
            "--cpus-per-task=6", "--time=0-06:00:00", "--job-name=mxb2read"}
    check("Q4 one sbatch with the registered resource line (GPU qos jobs not counted)", r.returncode == 0
          and len(calls) == 1 and want <= set(argv), argv)
    r2 = R.tool(fx, "start", *GOOD_RULES)
    check("Q5 a second start without --again refuses (no automatic re-run)", r2.returncode == 2
          and "previous_run" in r2.stdout and len((fx.slurm / "sbatch_calls.jsonl").read_text().splitlines()) == 1)
    r3 = R.tool(fx, "start", *GOOD_RULES, "--again")
    runs = sorted((fx.tool / "runs").glob("*"))
    check("Q6 --again makes a second attempt folder that names the first", r3.returncode == 0 and len(runs) == 2
          and json.loads((runs[-1] / "start.json").read_bytes())["previous_attempts"], r3.stdout[-400:])


def run_block(R, tmp, block):
    text = Path(block).read_text(encoding="utf-8")
    check("B3 block first line is set +H", text.split("\n", 1)[0] == "set +H")
    check("B4 block holds no bang, tab or carriage return", not any(c in text for c in ("\x21", "\t", "\r")))
    check("B5 md5 gate before the tool runs", re.search(r"md5sum", text) is not None and text.rstrip().split("\n")[-1]
          .startswith("if ") and "check" in text.rstrip().split("\n")[-1])
    fx = scenario(tmp, "paste")
    lines = text.split("\n")
    i = next(k for k, ln in enumerate(lines) if ln.startswith("base64 -d")) + 3
    lines[i] = ("A" if not lines[i][:1] == "A" else "B") + lines[i][1:]
    bad = fx.root / "SYNTHETIC_block_damaged.txt"
    bad.write_text("\n".join(lines), encoding="utf-8")
    r = R.install(fx, bad)
    check("B6 paste damage: md5 gate refuses, check never runs", "CHECK_OK" not in r.stdout and "md5" in r.stdout,
          r.stdout[-400:])
    r = subprocess.run([sys.executable, str(MAKE_BLOCK), "--check"], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                       universal_newlines=True)
    check("B7 committed block.txt is fresh (make_block.py --check)", r.returncode == 0, r.stdout + r.stderr)


def run_embedded(tool_mod_path):
    spec = importlib.util.spec_from_file_location("mb2read_tool2", str(tool_mod_path))
    T = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(T)
    E = T.EMBEDDED
    supp = REPO / "docs/reviews/agy_supp_20261206/04_mixer_b2"
    ret = REPO / "docs/data/mixer_b2_resume_return_20261208"
    rel = {"1": json.loads((supp / "B2S2U_sanitized/release.json").read_bytes()),
           "2": json.loads((supp / "B2S3U_sanitized/release.json").read_bytes()),
           "3": json.loads((supp / "B2S4_bundle_release.json").read_bytes())}
    check("E1 embedded wave releases = committed release.json (three waves)", E["waves"] == rel)
    check("E2 release of B2S2C / B2S3C = the same wave file", json.loads((supp / "B2S2C_sanitized/release.json")
          .read_bytes()) == rel["1"] and json.loads((supp / "B2S3C_sanitized/release.json").read_bytes()) == rel["2"])
    ok = True
    for arm, fn in (("B2S2U", "B2S2U_sanitized/collection_zf1oqi6k.json"), ("B2S2C", "B2S2C_sanitized/collection_gnwjnrf1.json"),
                    ("B2S3C", "B2S3C_sanitized/collection_wyiax47k.json")):
        ok &= E["arms"][arm]["record"] == json.loads((supp / fn).read_bytes())
        ok &= E["arms"][arm]["directory"] == fn.split("/")[1][:-5]
    for arm in ("B2S3U", "B2S4U", "B2S4C"):
        r = json.loads((ret / arm / "return.json").read_bytes())
        ok &= E["arms"][arm]["record"] == {k: v for k, v in r.items() if k not in ("directory", "archive_hashes")}
        ok &= E["arms"][arm]["directory"] == r["directory"] and E["arms"][arm]["archives"] == r["archive_hashes"]
        sums = {n: h for h, n in (ln.split("  ") for ln in (ret / arm / "SHA256SUMS").read_text().splitlines())}
        ok &= sums == r["archive_hashes"]
    check("E3 embedded records = committed receipts (sanitized collection json, resume return.json, SHA256SUMS)", ok)
    table = (supp / "mixer_b2_status_and_evidence.md").read_text(encoding="utf-8")
    ok = True
    for arm in ("B2S2U", "B2S2C", "B2S3C"):
        line = next(ln for ln in table.splitlines() if ln.startswith("| `%s`" % arm))
        hs = re.findall(r"[0-9a-f]{64}", line)
        ok &= E["arms"][arm]["archives"] == {"b2_report.tar.gz": hs[0], "b2_full_result.tar.gz": hs[1]}
    check("E4 embedded archive hashes of the fresh arms = committed status table", ok)
    e0 = json.loads((REPO / "docs/data/mixer_e0_pilot_20261116_return/receipt.json").read_bytes())
    check("E5 embedded observer set = approved B set (E0 pilot receipt)", E["observer"] == e0["observer_modules_sha256"]
          == APPROVED)
    pre = (REPO / "docs/reviews/mixer_b2_multiseed_20261202/preregistration.md").read_bytes().decode("utf-8", "replace")
    m = re.search(r"scripts/mixer_precal_observe\.py` \(SHA-256 `([0-9a-f]{64})`\)", pre)
    check("E6 registered observer sha (preregistration line 7) = embedded observer", m is not None and
          m.group(1) == E["observer"][E["registered_observer"]] == sha(REPO / "scripts/mixer_precal_observe.py"))
    check("E7 registered counts (preregistration line 14) embedded as written", E["registered_counts"] ==
          {"SE": 99158, "AM_P": 134, "AM_S": 708} and "`SE = 99,158`, `AM_P = 134`, `AM_S = 708`" in pre)
    ok = True
    for arm in ("B2S3U", "B2S4U", "B2S4C"):
        r = json.loads((ret / arm / "return.json").read_bytes())
        ok &= E["arms"][arm]["job"] == r["job_id"] and E["arms"][arm]["original_job"] == r["resume"]["original_job_id"]
    check("E8 resumed arms: resume job and original job ids = receipts", ok)


def run_selfcheck(R, tmp, tool_mod_path):
    d = Path(tempfile.mkdtemp(prefix="SYNTHETIC_selfcheck_", dir=str(tmp)))
    home = d / "home"
    tdir = home / DEST
    tdir.mkdir(parents=True)
    shutil.copy2(str(tool_mod_path), str(tdir / "mixer_b2_readout.py"))
    shutil.copytree(str(observer_dir(tmp)), str(tdir / "observer"))
    env = dict(os.environ, HOME=str(home))
    env.pop("MB2READ_PROFILE", None)
    r = subprocess.run([R.py, "-I", "-B", str(tdir / "mixer_b2_readout.py"), "selfcheck"], env=env, cwd=str(home),
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True, timeout=600)
    print(r.stdout)
    check("X1 real-mode selfcheck (no data) passes", r.returncode == 0 and "SELFCHECK_OK" in r.stdout, r.stdout + r.stderr)
    check("X2 reference plan: t0 ordinal 34, window 134-233, 4 runs = registered", "t0_ordinal=34 window=134-233"
          in r.stdout and "runs=1,560606,560606,6595382" in r.stdout)
    check("X3 planned counts printed next to the registered counts (AM_P/AM_S differ: report)",
          "planned=AM_P:143,AM_S:699,SE:99158" in r.stdout and "registered=AM_P:134,AM_S:708,SE:99158" in r.stdout)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--python", default=sys.executable, help="interpreter for the tool under test")
    ap.add_argument("--only", default="", help="comma list of groups (B,G,R,F,O,M,S,L,Q,E,X)")
    a = ap.parse_args()
    only = set(x for x in a.only.split(",") if x)
    R = Runner(a.python)
    tmp = Path(tempfile.mkdtemp(prefix="SYNTHETIC_mb2read_test_"))
    t0 = time.time()
    try:
        check("T0 readout tool and block generator exist", TOOL_SRC.is_file() and MAKE_BLOCK.is_file(),
              "missing: " + ", ".join(str(p.relative_to(REPO)) for p in (TOOL_SRC, MAKE_BLOCK) if not p.is_file()))
        block = tmp / "SYNTHETIC_block.txt"
        if MAKE_BLOCK.is_file():
            b = R.build_block(block)
            check("T1 block generator writes a block", b.returncode == 0 and block.is_file(), b.stdout + b.stderr)
        groups = [("B", lambda: run_block(R, tmp, block)), ("G", lambda: run_good(R, tmp, block)),
                  ("R", lambda: run_rules(R, tmp, block)), ("F", lambda: run_frames(R, tmp, block)), ("F", lambda: run_frames2(R, tmp, block)),
                  ("O", lambda: run_observer(R, tmp, block)), ("M", lambda: run_missing(R, tmp, block)),
                  ("S", lambda: run_swap(R, tmp, block)), ("L", lambda: run_rlc(R, tmp, TOOL_SRC)),
                  ("Q", lambda: run_sched(R, tmp, block)), ("E", lambda: run_embedded(TOOL_SRC)),
                  ("X", lambda: run_selfcheck(R, tmp, TOOL_SRC))]
        for g, fn in groups:
            if only and g not in only:
                continue
            try:
                fn()
            except Exception as exc:  # a crash inside a group is a failure of that group, not a pass
                check("%s group crashed" % g, False, repr(exc))
    finally:
        if not os.environ.get("MB2READ_TEST_KEEP"):
            shutil.rmtree(str(tmp), ignore_errors=True)
    n_ok = sum(1 for _, ok in RESULTS if ok)
    print("\nRESULT %d/%d passed (%s · tool python %s · %.0f s)" % (n_ok, len(RESULTS), Path(__file__).name, a.python,
                                                                time.time() - t0))
    return 0 if RESULTS and n_ok == len(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
