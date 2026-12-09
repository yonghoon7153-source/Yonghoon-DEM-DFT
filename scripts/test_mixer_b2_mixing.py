#!/usr/bin/env python3
"""Tests for the mixer B2 mixing-index (M) report block (docs/reviews/mixer_b2_multiseed_20261202/mixing_block/).

    python3 scripts/test_mixer_b2_mixing.py                      # tool under this interpreter
    python3 scripts/test_mixer_b2_mixing.py --python <python3.8> # tool under another interpreter
    python3 scripts/test_mixer_b2_mixing.py --only G,R           # some groups only

Everything here is SYNTHETIC: a fake $HOME tree (directory names carry SYNTHETIC), 300-atom "blob" dumps (ten tight
groups of 30 atoms, each in its own cell of every registered grid, so the cell variances are known by construction),
a synthetic E0 reference (folder and/or e0_full_result.tar.gz) and fake sbatch / squeue / sacct in a temp PATH.  No real
dump, no server, no scheduler.  The six-arm B2 tree (release, return pointers, collection archives, resume records)
comes from the synthetic fixture of scripts/test_mixer_b2_readout.py (reused, frames replaced).  The tool runs the
registered observer modules (8 from scripts/ + make_mixer_resume.py at commit 974181de3) only on these frames.

Groups:
  B  block: first line set +H, no bang/tab/CR, md5 gate, installs tool + readout tool + 9 modules, paste damage refused,
     committed block.txt fresh
  G  good run (e0-seed exempt, seed-summary paired-t, b2s3c na, resumed-log rlc1, count-rule observer): E0 qualified,
     six arms OK, M on the three grids = an independent recount in this test, C-U, mean, sd, t interval, nothing numeric
     or value-named on any screen, no home path / user in outputs, out.tgz deterministic, 12-09 binding recorded
  R  rules: missing / unknown flag, e0-seed refuse (registered rule = six arms stop, no M), seed-summary values / paired,
     b2s3c ga, resumed-log none
  E  E0: missing (check + start stop), archive source, damaged archive, folder with a changed frame, SR receipt
     mismatch, folder preferred over archive
  F  binding to the 12-09 readout: manifest, contact means, used frames; stale archive hash
  U  an arm whose t0 is already uniform (S0 below SR) = UNDEFINED, its pair missing
  O  a changed observer module or readout tool: check and start stop
  Q  scheduler: same-name job, cpu-60 capacity, squeue failure, sbatch line, second start needs --again
  D  decided rules (first author 2026-12-09 "all as recommended" = exempt, paired, na, rlc1, observer): check names
     `start --decided`; no flag at all is still rules_missing (the decision is not a default); --decided next to a
     different explicit rule = rules_conflict; start --decided runs with exactly the decided five (paired = C-U per
     seed, mean, sd, no interval) and records its source; an explicit flag that says the same is accepted; explicit
     flags record decided_match; the tool's decided readout rules = the committed 12-09 receipt; a profile whose 12-09
     readout rules differ refuses --decided (rules_decided)
  X  real-mode selfcheck (no data): readout tool, observer, PRECAL_E0 recipe = committed E0 deck, seed rule,
     decided rules
  K  embedded constants = committed records (E0 inventory and receipt, 12-09 readout arm files, readout tool sha)
  H  hygiene helpers: user name and home path scrubbed from reasons; an output carrying the home path is refused
"""
import argparse
import gzip
import importlib.util
import io
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time

import numpy as np

REPO = Path(__file__).resolve().parents[1]
BLOCK_DIR = REPO / "docs/reviews/mixer_b2_multiseed_20261202/mixing_block"
TOOL_SRC = BLOCK_DIR / "mixer_b2_mixing.py"
MAKE_BLOCK = BLOCK_DIR / "make_block.py"
WRAP_SRC = BLOCK_DIR / "mb2mix.sh"
RB_SRC = REPO / "docs/reviews/mixer_b2_multiseed_20261202/readout_block/mixer_b2_readout.py"
RB_SHA = "d7f1b04d29b56b043fd985a069c3231f8f440bc51273b52d4d50ea288b12d4f6"
DEST = "mixer_b2_mixing_20261209"


def _load_readout_test():
    spec = importlib.util.spec_from_file_location("test_mixer_b2_readout_base", str(REPO / "scripts/test_mixer_b2_readout.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


RT = _load_readout_test()
APPROVED = RT.APPROVED
ORDER = RT.ORDER
FAMILIES = ("B2S2", "B2S3", "B2S4")
DE = RT.DE
WIN = RT.WIN
T0_ORD = RT.T0_ORD
N_AT = 300
NB = 10
BLOB = 30
MTYPES = [1] * 30 + [2] * 60 + [3] * 210
MR = {1: 3.0e-4, 2: 1.5e-4, 3: 7.5e-5}
R_SYN = 0.02
#  (y, z) index on the 48-grid of [-R, R] and the x fraction of each blob.  All ten blobs are separate cells on
#  16x16x4; blobs 8 + 9 share one cell on 12x12x3 and 8x8x2; blobs 6 + 7 share one cell on 8x8x2 only — so the three
#  grids give three different variances (a grid mix-up cannot pass).  Neighbouring blobs never touch.
BLOB_J = [(3, 3), (45, 45), (3, 27), (21, 39), (27, 9), (33, 21), (13, 33), (17, 33), (8, 15), (9, 15)]
BLOB_XF = [0.0, 1.0, 3 / 24, 5 / 24, 9 / 24, 11 / 24, 13 / 24, 13 / 24, 15 / 24, 15 / 24]
X0, X_SPAN = -0.002, 0.004
SEG = [30, 30, 30, 0, 0, 0, 0, 0, 0, 0]
UNI = [9] * 10
E0_A = [9, 9, 9, 9, 9, 9, 9, 9, 12, 6]
GRIDS = ((16, 4), (12, 3), (8, 2))
GRID_KEYS = ("16x16x4", "12x12x3", "8x8x2")
E0_RUNS = [1, 560606, 560606, 0]
E0_DE = 1000
E0_T0 = 1121000
E0_SEED = 32452843
CONTROL = ("in.mixer", "deck_meta.json", "log.liggghts", "n_expected", "job_start.json", "job_end.json", "Drum.stl",
           "Front.stl", "Back.stl")
RESUME_CONTROL = ("in.resume", "resume_receipt.json", "log.resume.liggghts", "job_start.resume.json",
                  "job_end.resume.json")
GOOD = ["--e0-seed", "exempt", "--seed-summary", "paired-t", "--b2s3c", "na", "--resumed-log", "rlc1",
        "--count-rule", "observer"]
T_REG = 4.30265
#  the first author's 2026-12-09 decision (mixing_block README section 2) — `start --decided` must mean exactly this
DECIDED = ["--e0-seed", "exempt", "--seed-summary", "paired", "--b2s3c", "na", "--resumed-log", "rlc1",
           "--count-rule", "observer"]
DECIDED_RULES = dict(e0_seed="exempt", seed_summary="paired", b2s3c="na", resumed_log="rlc1", count_rule="observer")
DECIDED_SOURCE = "decided-2026-12-09"

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name + ("" if ok or not detail else "  -- " + str(detail)[:700]), flush=True)
    return bool(ok)


sha_b = RT.sha_b
sha = RT.sha
canon = RT.canon
jbytes = RT.jbytes


def rules(**kw):
    out = list(GOOD)
    for k, v in kw.items():
        flag = "--" + k.replace("_", "-")
        i = out.index(flag)
        out[i + 1] = v
    return out


# ─────────────────────────── synthetic blob frames ───────────────────────────
def am_counts(lam):
    """AM atoms per blob (multiples of 3, sum 90, 0..30): segregated at lam 0, uniform at lam 1."""
    raw = [(1 - lam) * s + lam * u for s, u in zip(SEG, UNI)]
    a = [3 * int(round(x / 3)) for x in raw]
    diff = 90 - sum(a)
    order = sorted(range(NB), key=lambda i: raw[i] - a[i], reverse=diff > 0)
    i = 0
    while diff:
        j = order[i % NB]
        step = 3 if diff > 0 else -3
        if 0 <= a[j] + step <= 30:
            a[j] += step
            diff -= step
        i += 1
    return a


def blob_positions(tag, k, counts):
    rng = np.random.default_rng(int(sha_b(("SYNTHETIC-M|%s|%d" % (tag, k)).encode())[:12], 16))
    am_p = list(range(1, 31))
    am_s = list(range(31, 91))
    se = list(range(91, 301))
    rng.shuffle(am_p)
    rng.shuffle(am_s)
    rng.shuffle(se)
    P = np.zeros((N_AT, 3))
    ip = js = ie = 0
    for b in range(NB):
        n_am = counts[b]
        n_p = n_am // 3
        n_s = n_am - n_p
        members = am_p[ip:ip + n_p] + am_s[js:js + n_s] + se[ie:ie + BLOB - n_am]
        ip, js, ie = ip + n_p, js + n_s, ie + BLOB - n_am
        cy = -R_SYN + 2 * R_SYN * (BLOB_J[b][0] + 0.5) / 48
        cz = -R_SYN + 2 * R_SYN * (BLOB_J[b][1] + 0.5) / 48
        cx = X0 + X_SPAN * BLOB_XF[b]
        off = rng.uniform(-1e-5, 1e-5, size=(len(members), 3))
        for m, o in zip(members, off):
            P[m - 1] = (cx + o[0], cy + o[1], cz + o[2])
    return P


def dump_m(step, P):
    lines = ["ITEM: TIMESTEP", str(step), "ITEM: NUMBER OF ATOMS", str(N_AT), "ITEM: BOX BOUNDS ff ff ff",
             "-0.01 0.01", "-0.021 0.021", "-0.021 0.021", "ITEM: ATOMS id type x y z radius"]
    for i in range(N_AT):
        x, y, z = (repr(float(v)) for v in P[i])
        lines.append("%d %d %s %s %s %s" % (i + 1, MTYPES[i], x, y, z, repr(MR[MTYPES[i]])))
    return ("\n".join(lines) + "\n").encode("ascii")


def indep_cell_var(P, cells, xc, n_min=20):
    """Independent recount of the registered cell variance: AM volume fraction per (y, z) x (x) cell with >= n_min atoms."""
    xs = [float(v) for v in P[:, 0]]
    lo, hi = min(xs), max(xs)
    span = max(hi - lo, 1e-12)
    acc = {}
    for i in range(N_AT):
        x, y, z = float(P[i, 0]), float(P[i, 1]), float(P[i, 2])
        a = min(max(int(math.floor((y + R_SYN) / (2 * R_SYN) * cells)), 0), cells - 1)
        b = min(max(int(math.floor((z + R_SYN) / (2 * R_SYN) * cells)), 0), cells - 1)
        c = min(max(int(math.floor((x - lo) / span * xc)), 0), xc - 1)
        v = 4.0 / 3.0 * math.pi * MR[MTYPES[i]] ** 3
        cnt, vam, vtot = acc.get((a, b, c), (0, 0.0, 0.0))
        acc[(a, b, c)] = (cnt + 1, vam + (v if MTYPES[i] < 3 else 0.0), vtot + v)
    ps = [vam / vtot for cnt, vam, vtot in acc.values() if cnt >= n_min]
    mean = math.fsum(ps) / len(ps)
    return math.fsum((p - mean) ** 2 for p in ps) / len(ps)


def contact_counts(counts):
    """Blobs are tight and far apart: every SE of a blob overlaps every atom of that blob and nothing else."""
    cluster = sum(BLOB - a for a in counts if BLOB - a >= 2)
    contact = sum(BLOB - a for a in counts if a >= 1)
    return cluster, contact


def e0_deck_text():
    return ("# SYNTHETIC mixer M test E0 deck - not a simulation input\n"
            "units si\n"
            "region box block -0.1 0.1 -0.1 0.1 -0.1 0.1 units box\n"
            "create_box 4 box\n"
            "timestep 2.373e-07\n"
            "fix mvD all move/mesh mesh Drum rotate origin 0 0 0 axis 1 0 0 period 0.782508\n"
            "thermo_style custom step atoms ke c_rke vol\n"
            "thermo 5000\n"
            "dump dmp all custom 1000 post/mix_*.liggghts id type x y z radius\n"
            "restart 200000 restart/a.bin restart/b.bin\n"
            "run 1\nrun 560606\nrun 560606\nrun 0\n")


def e0_log(deck, atoms):
    out = ["LIGGGHTS (Version LIGGGHTS-PUBLIC 3.8.0, SYNTHETIC test log)"]
    out += [ln for ln in deck.split("\n") if ln.strip() and not ln.startswith("run ")]
    step = 0
    for r in E0_RUNS:
        out += ["run %d" % r, "Setting up run at Tue Oct  6 15:00:00 2026", "", "Memory usage per processor = 1.0 Mbytes",
                RT.ACTUAL_HEADER, RT.row(step, atoms), RT.row(step + r, atoms),
                "Loop time of 1.5 on 20 procs for %d steps with %d atoms%s" % (r, atoms, RT.FINISH)]
        step += r
    return "\n".join(out) + "\n"


def phases():
    return {"AM_P": {"type": 1, "radius_m": MR[1]}, "AM_S": {"type": 2, "radius_m": MR[2]},
            "SE": {"type": 3, "radius_m": MR[3]}}


def e0_binding():
    pm = {"phases": phases(), "n_planned": N_AT, "revolutions": 0,
          "meta_steps": {"t0_planned": E0_T0, "dump_every": E0_DE}, "arm": "E0", "seed": E0_SEED,
          "n_expected_file": None}
    return {"case_id": "PRECAL_E0", "role": "E0", "phases": phases(), "n_planned": N_AT,
            "expected_counts": {"1": 30, "2": 60, "3": 210}, "revolutions": 0, "seed": E0_SEED, "r_container": R_SYN,
            "axis": "x", "np_proposed": 20, "frame_pm": pm, "density_generation": "lab20261014",
            "geometry": {"axis": "x", "r_container": R_SYN, "length": 0.2, "cgf": 151.4}, "registered": None,
            "execution_authorized": False}


def tgz_bytes(members):
    buf = io.BytesIO()
    with gzip.GzipFile(fileobj=buf, mode="wb", mtime=0) as gz:
        with tarfile.open(fileobj=gz, mode="w") as t:
            for name, data in members:
                ti = tarfile.TarInfo(name)
                ti.size = len(data)
                ti.mode = 0o600
                t.addfile(ti, io.BytesIO(data))
    return buf.getvalue()


class MFixture(RT.Fixture):
    """The readout test's synthetic six-arm tree with 300-atom blob frames, plus the synthetic E0 reference and the
    M profile (E0 identity, 12-09 readout binding)."""

    def __init__(self, root, mutate=None):
        self.mcounts = {}
        RT.Fixture.__init__(self, root, mutate)
        self.mtool = self.home / DEST

    def lam(self, arm, k):
        if k == T0_ORD:
            return 1.0 if self.mut.get("t0_uniform") == arm else 0.0
        if k not in WIN:
            return 0.5
        fam = arm[:-1]
        base = (0.45 if arm.endswith("U") else 0.6) + 0.03 * FAMILIES.index(fam)
        ph = int(sha_b(arm.encode())[:6], 16) % 100 / 15.0
        return min(0.95, max(0.05, base + 0.2 * math.sin(0.37 * k + ph)))

    def arm_data(self, arm):
        fam = arm[:-1]
        seed = RT.SEEDS[fam]
        case = "MIXER_B2_" + arm
        deck = RT.deck_text(arm)
        meta = {"label": "SYNTHETIC", "arm": case, "seed": seed, "deck_sha256": sha_b(deck.encode()),
                "deck_bytes": len(deck.encode()), "steps": {"t0_planned": T0_ORD * DE, "dump_every": DE}}
        types = list(MTYPES)
        ids = list(range(1, N_AT + 1))
        files = {"in.mixer": deck.encode(), "deck_meta.json": jbytes(meta),
                 "Drum.stl": b"solid SYNTHETIC Drum\nendsolid\n", "Front.stl": b"solid SYNTHETIC Front\nendsolid\n",
                 "Back.stl": b"solid SYNTHETIC Back\nendsolid\n", "n_expected": b"300\n", "submission.claim.json": b"{}\n"}
        frames, counts_of = {}, {}
        kind = "resumed" if arm in RT.RESUME else "fresh"
        ck_ord = RT.RESUME[arm]["ckpt"] // DE if kind == "resumed" else None
        for k in range(1, RT.NFR + 1):
            stream = "orig" if (kind == "fresh" or k <= ck_ord) else "resume"
            counts = am_counts(self.lam(arm, k))
            P = blob_positions("%s|%s" % (arm, stream), k, counts)
            frames[k] = (P, types, ids)
            counts_of[k] = counts
            files["post/mix_%d.liggghts" % (k * DE)] = dump_m(k * DE, P)
        if kind == "resumed":
            r = RT.RESUME[arm]
            for k in range(ck_ord + 1, ck_ord + 3):
                P = blob_positions("%s|orig" % arm, k, am_counts(0.5))
                files["post_pre_resume_%d/mix_%d.liggghts" % (r["ckpt"], k * DE)] = dump_m(k * DE, P)
            files["log.liggghts"] = RT.fresh_log(deck, N_AT, cut_at=6830000, partial=True).encode()
            files["log.lmp"] = files["log.liggghts"]
            in_resume = RT.transform_resume(deck, r["file"], r["ckpt"])
            files["in.resume"] = in_resume.encode()
            files["log.resume.liggghts"] = RT.resume_log(in_resume, r["ckpt"], N_AT, r["file"]).encode()
            files["resume_receipt.json"] = jbytes({"run_dir": "/SYNTHETIC/run", "checkpoint_step": r["ckpt"],
                                                   "checkpoint_file": r["file"], "run_total": RT.TOTAL, "target": RT.TOTAL,
                                                   "rotation_start": RT.ROT})
            files["restart/a.bin"] = b"SYNTHETIC restart a"
            files["restart/b.bin"] = b"SYNTHETIC restart b"
            files["restart/resume_from_%d.bin" % r["ckpt"]] = b"SYNTHETIC restart copy"
            files["job_start.json"] = jbytes({"job_id": RT.ORIG_JOB[arm], "case": case, "argv": ["SYNTHETIC"],
                                              "start_unix": 1796000000.0})
            files["job_start.resume.json"] = jbytes({"job_id": r["job"], "case": case, "kind": "resume",
                                                     "argv": ["SYNTHETIC"], "start_unix": 1796700000.0})
            files["job_end.resume.json"] = jbytes({"job_id": r["job"], "returncode": 0, "end_unix": 1796731974.0,
                                                   "state": "EXITED_REQUIRES_QUALIFICATION"})
        else:
            files["log.liggghts"] = RT.fresh_log(deck, N_AT).encode()
            files["job_start.json"] = jbytes({"job_id": RT.ORIG_JOB[arm], "case": case, "argv": ["SYNTHETIC"],
                                              "start_unix": 1796000000.0})
            files["job_end.json"] = jbytes({"job_id": RT.ORIG_JOB[arm], "returncode": 0, "end_unix": 1796292035.5,
                                            "state": "EXITED_REQUIRES_QUALIFICATION"})
        for hook in self.mut.get("files_hooks", []):
            hook(arm, files)
        self.frames[arm] = frames
        self.mcounts[arm] = counts_of
        return files, meta

    def make_profile(self, waves):
        prof = RT.Fixture.make_profile(self, waves)
        prof["label"] = "SYNTHETIC M test profile"
        prof["registered_counts"] = {"SE": 210, "AM_P": 30, "AM_S": 60}
        for role in ("U", "C"):
            b = prof["reference_bindings"][role]
            b["phases"] = phases()
            b["n_planned"] = N_AT
            b["expected_counts"] = {"1": 30, "2": 60, "3": 210}
            b["r_container"] = R_SYN
            b["geometry"]["r_container"] = R_SYN
            b["frame_pm"]["phases"] = phases()
            b["frame_pm"]["n_planned"] = N_AT
        return prof

    def build(self):
        RT.Fixture.build(self)
        self.build_e0()
        self.profile["e0"] = self.e0_profile
        self.profile["readout_1209"] = {a: self.binding_1209(a) for a in ORDER}
        self.profile["readout_receipt"] = {"out_tgz_sha256": "0" * 64, "slurm_job_id": "SYNTHETIC", "tool_sha256": RB_SHA,
                                           "rules": {"b2s3c": "na", "count_rule": "observer", "resumed_log": "rlc1"},
                                           "record": "SYNTHETIC"}
        for hook in self.mut.get("mprofile_hooks", []):
            hook(self.profile)
        self.profile_path.write_bytes(jbytes(self.profile))

    def build_e0(self):
        deck = e0_deck_text()
        meta = {"label": "SYNTHETIC", "arm": "E0", "seed": E0_SEED, "deck_sha256": sha_b(deck.encode()),
                "deck_bytes": len(deck.encode()), "steps": {"t0_planned": E0_T0, "dump_every": E0_DE}}
        self.e0_P = blob_positions("E0", 0, list(self.mut.get("e0_counts", E0_A)))
        t0rel = "post/mix_%d.liggghts" % E0_T0
        files = {"in.mixer": deck.encode(), "deck_meta.json": jbytes(meta), "log.liggghts": e0_log(deck, N_AT).encode(),
                 t0rel: dump_m(E0_T0, self.e0_P)}
        extra = {"post/mix_1000.liggghts": dump_m(1000, blob_positions("E0", 1, list(E0_A))),
                 "restart/a.bin": b"SYNTHETIC restart", "job_start.json": b"{}\n"}
        root = self.home / "SYNTHETIC_e0root"
        if self.mut.get("e0_folder", True):
            case = root / "B" / "cases" / "PRECAL_E0"
            for rel, data in list(files.items()) + list(extra.items()):
                if rel == t0rel and self.mut.get("e0_folder_bad_frame"):
                    data = data + b"\n"
                (case / rel).parent.mkdir(parents=True, exist_ok=True)
                (case / rel).write_bytes(data)
        arc_sha, arc_bytes = "f" * 64, 1
        if self.mut.get("e0_archive"):
            members = [("run/" + rel, data) for rel, data in sorted(list(files.items()) + list(extra.items()))]
            members += [("source/SYNTHETIC.txt", b"SYNTHETIC source\n"), ("evidence/SYNTHETIC.json", b"{}\n")]
            arc = tgz_bytes(members)
            arc_sha, arc_bytes = sha_b(arc), len(arc)
            if self.mut.get("e0_archive_bad"):
                b = bytearray(arc)
                b[len(b) // 2] ^= 0xFF
                arc = bytes(b)
            (root / "returns").mkdir(parents=True, exist_ok=True)
            (root / "returns" / "e0_full_result.tar.gz").write_bytes(arc)
        self.e0_sr = {key: indep_cell_var(self.e0_P, c, a) for (c, a), key in zip(GRIDS, GRID_KEYS)}
        self.e0_profile = dict(case="PRECAL_E0", job="SYNTHETIC366423", seed=E0_SEED, t0_step=E0_T0, dump_every=E0_DE,
                               files={rel: sha_b(d) for rel, d in files.items()},
                               sizes={rel: len(d) for rel, d in files.items()}, archive_name="e0_full_result.tar.gz",
                               archive_prefix="run/", archive_sha256=arc_sha, archive_bytes=arc_bytes,
                               sr_receipt=dict(self.e0_sr), observed_counts={"AM_P": 30, "AM_S": 60, "SE": 210},
                               receipt="SYNTHETIC", binding=e0_binding())

    def binding_1209(self, arm):
        files = self.arm_files[arm]
        manifest = sha_b(canon(sorted([k * DE, sha_b(files["post/mix_%d.liggghts" % (k * DE)])]
                                      for k in range(1, RT.NFR + 1))).encode())
        used = [[k * DE, sha_b(files["post/mix_%d.liggghts" % (k * DE)])] for k in [T0_ORD] + WIN]
        ids = np.arange(1, N_AT + 1, dtype=np.int64)
        t = np.asarray(MTYPES, dtype=np.int64)
        r = np.asarray([MR[x] for x in MTYPES], dtype=float)
        itr = sha_b(ids.astype("<i8").tobytes() + t.astype("<i8").tobytes() + r.astype("<f8").tobytes())
        want = set(CONTROL) | (set(RESUME_CONTROL) if arm in RT.RESUME else set())
        controls = {n: sha_b(files[n]) for n in sorted(want) if n in files}
        cl = ct = 0
        for k in WIN:
            c1, c2 = contact_counts(self.mcounts[arm][k])
            cl += c1
            ct += c2
        return dict(manifest_sha256=manifest, used_sha256_digest=sha_b(canon(used).encode()), id_type_radius_sha256=itr,
                    controls=controls, observed={"AM_P": 30, "AM_S": 60, "SE": 210},
                    totals=dict(cluster=cl, contact=ct, frames=len(WIN), denominator_se=210))

    def expected_m(self, arm):
        """Independent recount: per grid S0, SR, frame M and the 100-frame mean."""
        out = {}
        for (c, a), key in zip(GRIDS, GRID_KEYS):
            s0 = indep_cell_var(self.frames[arm][T0_ORD][0], c, a)
            sr = self.e0_sr[key]
            ms = [(s0 - indep_cell_var(self.frames[arm][k][0], c, a)) / (s0 - sr) for k in WIN]
            out[key] = dict(S0=s0, SR=sr, M=ms, M_mean=math.fsum(ms) / len(ms))
        return out

    def menv(self, tool_py, **extra):
        e = dict(os.environ)
        for k in ("MB2READ_PROFILE", "MB2READ_PY", "MB2READ_ENV", "MB2MIX_PROFILE", "MB2MIX_PY", "MB2MIX_ENV"):
            e.pop(k, None)
        e.update(HOME=str(self.home), USER="syntheticuser", PATH=str(self.bin) + os.pathsep + e.get("PATH", ""),
                 FAKE_SLURM_STATE=str(self.slurm), MB2MIX_PROFILE=str(self.profile_path), MB2MIX_PY=tool_py,
                 PYTHONDONTWRITEBYTECODE="1")
        e.update({k: str(v) for k, v in extra.items()})
        return e


class Runner:
    def __init__(self, tool_py):
        self.py = tool_py

    def build_block(self, out):
        return subprocess.run([sys.executable, str(MAKE_BLOCK), "--out", str(out)], stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, universal_newlines=True)

    def install(self, fx, block_path):
        return subprocess.run(["bash", str(block_path)], cwd=str(fx.home), env=fx.menv(self.py), stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, universal_newlines=True, timeout=900)

    def tool(self, fx, *args, timeout=2400, **extra):
        return subprocess.run([self.py, "-I", "-B", str(fx.mtool / "mixer_b2_mixing.py")] + list(args), cwd=str(fx.home),
                              env=fx.menv(self.py, **extra), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              universal_newlines=True, timeout=timeout)


def scenario(tmp, name, mutate=None):
    d = Path(tempfile.mkdtemp(prefix="SYNTHETIC_m_" + name + "_", dir=str(tmp)))
    return MFixture(d, mutate)


def latest_run(fx):
    runs = sorted(d for d in (fx.mtool / "runs").glob("*") if (d / "start.json").is_file()) \
        if (fx.mtool / "runs").is_dir() else []
    return runs[-1] if runs else None


def load_out(fx):
    run = latest_run(fx)
    if run is None or not (run / "out" / "mixing.json").is_file():
        return None, None, None, run
    arms = {p.stem: json.loads(p.read_bytes()) for p in sorted((run / "out" / "arms").glob("*.json"))}
    return (json.loads((run / "out" / "mixing.json").read_bytes()), arms,
            json.loads((run / "out" / "e0.json").read_bytes()), run)


def sbatch_calls(fx):
    p = fx.slurm / "sbatch_calls.jsonl"
    return [json.loads(x) for x in p.read_text().splitlines()] if p.exists() else []


numeric_leak = RT.numeric_leak
VALUE_WORDS = ("M_mean", "M_sd", "S0_over_SR", "ci95", "C_minus_U", "seed_mean", "seed_sd", "frame_diff_sd", "sr_receipt",
               "%p")


def close(a, b, rel=1e-9, abs_=1e-12):
    return a is not None and b is not None and math.isclose(a, b, rel_tol=rel, abs_tol=abs_)


def m_matches(fx, arm, aj):
    exp = fx.expected_m(arm)
    if not aj or not aj.get("status") == "OK":
        return False
    grids = {g["grid"]: g for g in aj["mixing"]["grids"]}
    ok = [g["grid"] for g in aj["mixing"]["grids"]] == list(GRID_KEYS)
    for key in GRID_KEYS:
        g, e = grids[key], exp[key]
        ok &= close(g["S0"], e["S0"]) and close(g["SR"], e["SR"], 1e-9, 1e-15) and close(g["M_mean"], e["M_mean"])
        ok &= [f["step"] for f in g["frames"]] == [k * DE for k in WIN]
        ok &= all(close(f["M"], m) for f, m in zip(g["frames"], e["M"]))
        ok &= all("p" not in f for f in g["frames"]) and "p" not in g["t0_stats"]
    return ok


# ─────────────────────────── groups ───────────────────────────
def run_block(R, tmp, block):
    text = Path(block).read_text(encoding="utf-8")
    check("B1 block first line is set +H; no bang, tab or carriage return",
          text.split("\n", 1)[0] == "set +H" and not any(c in text for c in ("\x21", "\t", "\r")))
    last = text.rstrip().split("\n")[-1]
    check("B2 md5 gate (four files, unpack, nine modules) before check; check is the only command run",
          last.startswith("if ") and last.count("md5sum") == 13 and "mb2mix.sh check; else" in last
          and "start" not in last, last[-300:])
    fx = scenario(tmp, "block")
    r = R.install(fx, block)
    check("B3 block installs and its check passes on the good tree", "CHECK_OK arms=6 e0=folder" in r.stdout,
          r.stdout[-1500:] + r.stderr[-800:])
    ok = all(sha(fx.mtool / "observer" / (n + ".py")) == h for n, h in APPROVED.items())
    ok &= sha(fx.mtool / "mixer_b2_readout.py") == RB_SHA == sha(RB_SRC)
    ok &= sha(fx.mtool / "mixer_b2_mixing.py") == sha(TOOL_SRC) and sha(fx.mtool / "mb2mix.sh") == sha(WRAP_SRC)
    check("B4 installed = this tool, the committed readout tool, the wrapper and the nine approved modules", ok)
    check("B5 check submitted nothing", not sbatch_calls(fx))
    lines = text.split("\n")
    i = next(k for k, ln in enumerate(lines) if ln.startswith("cat > ") and "mixer_b2_mixing.py" in ln) + 5
    lines[i] = lines[i] + " "
    bad = fx.root / "SYNTHETIC_block_damaged.txt"
    bad.write_text("\n".join(lines), encoding="utf-8")
    fx2 = scenario(tmp, "paste")
    r = R.install(fx2, bad)
    check("B6 paste damage: md5 gate refuses, check never runs", "CHECK_OK" not in r.stdout and "md5" in r.stdout,
          r.stdout[-400:])
    r = subprocess.run([sys.executable, str(MAKE_BLOCK), "--check"], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                       universal_newlines=True)
    check("B7 committed block.txt is fresh (make_block.py --check)", r.returncode == 0, r.stdout + r.stderr)


def run_good(R, tmp, block):
    fx = scenario(tmp, "good")
    ins = R.install(fx, block)
    r = R.tool(fx, "start", *GOOD)
    check("G1 start submits once and the job finishes", r.returncode == 0 and "START_OK job=" in r.stdout
          and len(sbatch_calls(fx)) == 1, r.stdout[-1500:] + r.stderr[-1500:])
    mix, arms, e0j, run = load_out(fx)
    check("G2 e0.json, six arm files, mixing.json, receipt.json written", mix is not None and sorted(arms) ==
          sorted(ORDER) and (run / "out" / "receipt.json").is_file())
    if mix is None:
        return
    slurm_out = (run / "slurm.out").read_text(encoding="utf-8")
    check("G3 E0 qualified from the folder; its variances reproduce the receipt (here: the independent recount)",
          e0j["status"] == "OK" and e0j["source"] == "folder" and e0j["sr_receipt_match"] is True
          and all(close(e0j["sr"][k], fx.e0_sr[k], 1e-12, 1e-15) for k in GRID_KEYS)
          and e0j["counts"]["observed"] == {"AM_P": 30, "AM_S": 60, "SE": 210}, e0j)
    check("G4 six arms OK and eligible", all(arms[a]["status"] == "OK" for a in ORDER)
          and all(mix["arms"][a]["eligible"] is True for a in ORDER),
          {a: (arms[a]["status"], arms[a].get("code"), arms[a].get("reasons")) for a in ORDER})
    check("G5 M on 16x16x4, 12x12x3, 8x8x2 = independent recount (S0 own t0, SR E0, frames 134-233, mean)",
          all(m_matches(fx, a, arms[a]) for a in ORDER))
    e = fx.expected_m("B2S2U")
    check("G5b test design: the three grids give three different S0, SR and M means (a grid mix-up cannot pass)",
          all(len({e[k][f] for k in GRID_KEYS}) == 3 for f in ("S0", "SR", "M_mean")), e)
    ok = mix["pairs_valid"] == 3 and mix["seed_summary"]["status"] == "THREE_SEED_PAIRS"
    exp = {a: fx.expected_m(a) for a in ORDER}
    for key in GRID_KEYS:
        vals = [exp[f + "C"][key]["M_mean"] - exp[f + "U"][key]["M_mean"] for f in FAMILIES]
        mean = math.fsum(vals) / 3
        sd = math.sqrt(math.fsum((v - mean) ** 2 for v in vals) / 2)
        half = T_REG * sd / math.sqrt(3)
        m = mix["seed_summary"]["metrics"][key]
        ok &= all(close(mix["pairs"][f]["grids"][key]["C_minus_U"], v) for f, v in zip(FAMILIES, vals))
        ok &= close(m["seed_mean"], mean) and close(m["seed_sd"], sd) and m["t_registered"] == T_REG
        ok &= close(m["ci95"][0], mean - half) and close(m["ci95"][1], mean + half)
        ok &= "category" not in m
    check("G6 per-seed C-U, mean, sd (ddof 1) and t 4.30265 interval = recomputed here; no category", ok,
          mix["seed_summary"])
    sh = R.tool(fx, "show")
    st = R.tool(fx, "status")
    screens = ins.stdout + r.stdout + slurm_out + sh.stdout + st.stdout
    leaks = numeric_leak(screens)
    check("G7 no decimal number on any screen (block, start, job, show, status)", not leaks, leaks[:10])
    words = [w for w in VALUE_WORDS if w in screens]
    check("G8 no value field name on any screen", not words, words)
    blob = b"".join(p.read_bytes() for p in sorted((run / "out").rglob("*")) if p.is_file())
    blob += (run / "out.tgz").read_bytes() if (run / "out.tgz").is_file() else b""
    hits = [x for x in (str(fx.home).encode(), b"syntheticuser", b"/SYNTHETIC/run", b"SYNTHETIC_e0root") if x in blob]
    check("G9 outputs carry no home path, user name, receipt run_dir or E0 folder", not hits, hits)
    sums = (run / "out" / "SHA256SUMS").read_text(encoding="ascii").splitlines()
    ok = bool(sums) and all(sha(run / "out" / ln.split("  ", 1)[1]) == ln.split("  ", 1)[0] for ln in sums)
    ok &= ("OUT_TGZ " + sha(run / "out.tgz")) in sh.stdout and "MIX_PAIRS valid=3 of=3 summary=paired-t" in sh.stdout
    check("G10 SHA256SUMS of out/ and the out.tgz hash printed by show", ok, sh.stdout[-800:])
    with tarfile.open(str(run / "out.tgz"), "r:gz") as t:
        names = sorted(n for n in t.getnames() if not n.endswith("/"))
        mt = {m.mtime for m in t.getmembers()}
    check("G11 out.tgz = out/ files, deterministic member times", names == sorted(
        "out/" + str(p.relative_to(run / "out")) for p in (run / "out").rglob("*") if p.is_file()) and mt == {0})
    ok = all(arms[a]["readout_1209"] == dict(manifest=True, used_frames=True, controls=True, counts=True,
                                             id_type_radius=True, contact_means=True, out_tgz_sha256="0" * 64)
             for a in ORDER)
    ok &= all(arms[a]["e0_binding"]["seed_rule"] == "exempt" and arms[a]["e0_binding"]["seed_equal"] is False
              and arms[a]["e0_binding"]["e0_seed"] == E0_SEED for a in ORDER)
    check("G12 every arm bound to the 12-09 readout; E0 seed exempt recorded (E0 seed 32452843, not the arm seed)", ok,
          {a: (arms[a].get("readout_1209"), arms[a].get("e0_binding")) for a in ORDER})
    a3 = arms["B2S3U"]
    check("G13 resumed arm: RLC-1 log record, resume binding, 101 frames of 234",
          a3["completion_log"]["rule"] == "RLC-1" and a3["resume"]["checkpoint_step"] == RT.RESUME["B2S3U"]["ckpt"]
          and a3["frames"]["used"] == 101 and a3["frames"]["names"] == 234)
    rec = json.loads((run / "out" / "receipt.json").read_bytes())
    check("G14 receipt: rules, tool + readout tool sha, observer digests, E0 source and files, runtime",
          rec["rules"] == dict(e0_seed="exempt", seed_summary="paired-t", b2s3c="na", resumed_log="rlc1",
                               count_rule="observer")
          and rec["tool_sha256"] == sha(TOOL_SRC) and rec["readout_tool_sha256"] == RB_SHA
          and rec["observer_sha256"] == APPROVED and rec["e0"]["source"] == "folder"
          and rec["e0"]["files"] == fx.e0_profile["files"] and "numpy" in rec["runtime"], rec.get("e0"))
    check("G15 limitations name the E0 seed rule and the auxiliary status; nothing about a verdict",
          any("seed" in x and "E0" in x for x in mix["limitations"]) and any("auxiliary" in x for x in mix["limitations"])
          and "verdict" not in json.dumps(mix["seed_summary"]))
    check("G16 stage folder removed after the job", not (run / "stage").exists())


def run_rules(R, tmp, block):
    fx = scenario(tmp, "rules")
    R.install(fx, block)
    r = R.tool(fx, "start", "--e0-seed", "exempt", "--b2s3c", "na", "--resumed-log", "rlc1", "--count-rule", "observer")
    check("R1 missing --seed-summary is refused before any sbatch", r.returncode == 2 and "rules_missing" in r.stdout
          and not sbatch_calls(fx), r.stdout[-600:])
    r = R.tool(fx, "start", *rules(e0_seed="maybe"))
    check("R2 unknown rule value refused", r.returncode == 2 and "STOP codes=rules_value" in r.stdout
          and not sbatch_calls(fx), r.stdout[-400:])
    R.tool(fx, "start", *rules(e0_seed="refuse"))
    mix, arms, e0j, _ = load_out(fx)
    ok = mix is not None and e0j["status"] == "OK" and all(arms[a]["status"] == "TECH" and arms[a]["code"] == "e0_seed"
                                                         for a in ORDER)
    ok = ok and mix["seed_summary"]["status"] == "NEED_THREE_VALID_SEEDS" and all(
        mix["arms"][a]["grids"] is None for a in ORDER) and not any("mixing" in arms[a] for a in ORDER)
    check("R3 e0-seed refuse = the registered rule: six arms stop (e0_seed), no M anywhere", ok,
          None if mix is None else {a: (arms[a]["status"], arms[a]["code"]) for a in ORDER})
    R.tool(fx, "start", "--again", *rules(seed_summary="values"))
    mix, arms, _, _ = load_out(fx)
    check("R4 seed-summary values: values only, no C-U and no across-seed summary", mix is not None
          and mix["seed_summary"]["status"] == "VALUES_ONLY" and mix["pairs"] is None and mix["pairs_valid"] is None
          and all(set(mix["arms"][a]["grids"]) == set(GRID_KEYS) for a in ORDER) and m_matches(fx, "B2S2U", arms["B2S2U"]),
          None if mix is None else mix["seed_summary"])
    R.tool(fx, "start", "--again", *rules(seed_summary="paired"))
    mix, _, _, _ = load_out(fx)
    ok = mix is not None and mix["seed_summary"]["status"] == "THREE_SEED_PAIRS" and all(
        "seed_mean" in m and "seed_sd" in m and "ci95" not in m for m in mix["seed_summary"]["metrics"].values())
    check("R5 seed-summary paired: C-U per seed, mean and sd, no interval", ok,
          None if mix is None else mix["seed_summary"])
    R.tool(fx, "start", "--again", *rules(b2s3c="ga"))
    mix, arms, _, _ = load_out(fx)
    check("R6 b2s3c ga: B2S3C read but not eligible, B2S3 pair missing, no across-seed summary", mix is not None
          and arms["B2S3C"]["status"] == "OK" and mix["arms"]["B2S3C"]["eligible"] is False
          and mix["arms"]["B2S3C"]["eligibility_code"] == "w9_recovery_only_rule_ga"
          and mix["pairs"]["B2S3"]["status"] == "MISSING" and mix["seed_summary"]["status"] == "NEED_THREE_VALID_SEEDS")
    R.tool(fx, "start", "--again", *rules(resumed_log="none"))
    mix, arms, _, _ = load_out(fx)
    check("R7 resumed-log none: the three resumed arms refused by the registered log contract", mix is not None and all(
        arms[a]["status"] == "TECH" and arms[a]["code"] == "log_contract" for a in ("B2S3U", "B2S4U", "B2S4C"))
        and arms["B2S2U"]["status"] == "OK", None if mix is None else {a: arms[a]["code"] for a in ORDER})


def newest_plan(fx):
    """plan.json of the newest attempt folder (also an attempt whose sbatch was refused: it has no start.json)."""
    runs = sorted(d for d in (fx.mtool / "runs").glob("*") if (d / "plan.json").is_file()) \
        if (fx.mtool / "runs").is_dir() else []
    return json.loads((runs[-1] / "plan.json").read_bytes()) if runs else {}


def run_decided(R, tmp, block):
    fx = scenario(tmp, "decided")
    ins = R.install(fx, block)
    check("D1 the check screen names the decided start line (start --decided = exempt, paired, na, rlc1, observer)",
          "CHECK_OK arms=6 e0=folder" in ins.stdout and "mb2mix.sh start --decided" in ins.stdout
          and " ".join(DECIDED) in ins.stdout, ins.stdout[-900:])
    r = R.tool(fx, "start")
    check("D2 no rule flag and no --decided: still refused (rules_missing) - the decision is not a default",
          r.returncode == 2 and "STOP codes=rules_missing" in r.stdout and not sbatch_calls(fx), r.stdout[-400:])
    r = R.tool(fx, "start", "--decided", "--seed-summary", "paired-t", "--count-rule", "registered3")
    check("D3 --decided next to a different explicit rule: refused (rules_conflict) naming both flags; no sbatch, no "
          "attempt folder", r.returncode == 2 and "STOP codes=rules_conflict" in r.stdout and "--seed-summary" in r.stdout
          and "--count-rule" in r.stdout and not sbatch_calls(fx) and not (fx.mtool / "runs").exists(),
          r.stdout[-500:] + r.stderr[-300:])
    r = R.tool(fx, "start", "--decided")
    run0 = latest_run(fx)
    st = json.loads((run0 / "start.json").read_bytes()) if run0 is not None else {}
    check("D4 start --decided submits once; start.json = the decided five, source decided-2026-12-09, decided_match",
          r.returncode == 0 and "START_OK job=" in r.stdout and ("source=" + DECIDED_SOURCE) in r.stdout
          and len(sbatch_calls(fx)) == 1 and st.get("rules") == DECIDED_RULES
          and st.get("rules_source") == DECIDED_SOURCE and st.get("decided_match") is True,
          r.stdout[-800:] + r.stderr[-800:])
    mix, arms, e0j, run = load_out(fx)
    ok = mix is not None and mix["rules"] == DECIDED_RULES and mix.get("rules_source") == DECIDED_SOURCE \
        and mix.get("decided_match") is True and mix["seed_summary"]["status"] == "THREE_SEED_PAIRS" \
        and e0j["status"] == "OK" and all(arms[a]["status"] == "OK" for a in ORDER)
    if ok:
        exp = {a: fx.expected_m(a) for a in ORDER}
        for key in GRID_KEYS:
            vals = [exp[f + "C"][key]["M_mean"] - exp[f + "U"][key]["M_mean"] for f in FAMILIES]
            mean = math.fsum(vals) / 3
            sd = math.sqrt(math.fsum((v - mean) ** 2 for v in vals) / 2)
            m = mix["seed_summary"]["metrics"][key]
            ok &= all(close(mix["pairs"][f]["grids"][key]["C_minus_U"], v) for f, v in zip(FAMILIES, vals))
            ok &= close(m["seed_mean"], mean) and close(m["seed_sd"], sd)
            ok &= not any(k in m for k in ("ci95", "ci95_exact_t", "t_registered", "df", "category"))
        ok &= all(m_matches(fx, a, arms[a]) for a in ORDER)
        ok &= all(arms[a]["e0_binding"]["seed_rule"] == "exempt" and arms[a]["e0_binding"]["seed_equal"] is False
                  for a in ORDER)
    check("D5 decided run: per-seed C-U, mean and sd (ddof 1) = recomputed here; no interval, no t, no category; "
          "E0 seed exempt on every arm", ok, None if mix is None else mix["seed_summary"])
    rec = json.loads((run / "out" / "receipt.json").read_bytes()) if run is not None and (
        run / "out" / "receipt.json").is_file() else {}
    lim = " ".join(mix["limitations"]) if mix is not None else ""
    check("D6 receipt carries the decided rules and their source; the limitations carry the seed-exemption basis "
          "(not a same-seed E0; the registration names the existing E0)", rec.get("rules") == DECIDED_RULES
          and rec.get("rules_source") == DECIDED_SOURCE and rec.get("decided_match") is True
          and "not a same-seed E0" in lim and "names the existing E0" in lim, (rec.get("rules"), lim[-600:]))
    sh = R.tool(fx, "show")
    stt = R.tool(fx, "status")
    slurm_out = (run / "slurm.out").read_text(encoding="utf-8") if run is not None and (run / "slurm.out").is_file() \
        else ""
    screens = ins.stdout + r.stdout + slurm_out + sh.stdout + stt.stdout
    leaks = numeric_leak(screens)
    words = [w for w in VALUE_WORDS if w in screens]
    check("D7 decided run: no decimal number and no value field name on any screen; show names summary=paired",
          bool(slurm_out) and not leaks and not words
          and "MIX_PAIRS valid=3 of=3 summary=paired aggregate=THREE_SEED_PAIRS" in sh.stdout,
          (leaks[:5], words, sh.stdout[-400:]))
    n0 = len(sbatch_calls(fx))
    r = R.tool(fx, "start", "--again", "--decided", "--e0-seed", "exempt", FAKE_SBATCH_FAIL="1")
    pl = newest_plan(fx)
    check("D8 --decided next to an explicit flag that says the same is accepted (reaches sbatch; plan = the decided "
          "five, source decided)", "rules_conflict" not in r.stdout and len(sbatch_calls(fx)) == n0 + 1
          and pl.get("rules") == DECIDED_RULES and pl.get("rules_source") == DECIDED_SOURCE, r.stdout[-500:])
    R.tool(fx, "start", "--again", *DECIDED, FAKE_SBATCH_FAIL="1")
    pl = newest_plan(fx)
    R.tool(fx, "start", "--again", *GOOD, FAKE_SBATCH_FAIL="1")
    pl2 = newest_plan(fx)
    check("D9 explicit flags: source command_line; decided_match true for the decided five, false for paired-t",
          pl.get("rules") == DECIDED_RULES and pl.get("rules_source") == "command_line" and pl.get("decided_match") is True
          and pl2.get("rules", {}).get("seed_summary") == "paired-t" and pl2.get("rules_source") == "command_line"
          and pl2.get("decided_match") is False, (pl.get("rules_source"), pl.get("decided_match"),
                                                  pl2.get("rules_source"), pl2.get("decided_match")))
    spec = importlib.util.spec_from_file_location("mb2mix_tool_d", str(TOOL_SRC))
    T = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(T)
    dec = dict(getattr(T, "DECIDED", ()))
    allowed = dict(T.RULES)
    rr = json.loads((REPO / "docs/data/mixer_b2_readout_400600_20261209/out/receipt.json").read_bytes())
    check("D10 the tool's decided rules = exempt, paired, na, rlc1, observer (each an allowed value); its three readout "
          "rules = the embedded 12-09 readout receipt = the committed receipt of job 400600",
          dec == DECIDED_RULES and all(v in allowed[k] for k, v in dec.items())
          and {k: dec[k] for k in T.READOUT_RULES} == T.M_EMBEDDED["readout_receipt"]["rules"] == rr["rules"]
          and getattr(T, "DECIDED_SOURCE", None) == DECIDED_SOURCE, dec)

    def other_readout_rules(prof):
        prof["readout_receipt"]["rules"] = dict(prof["readout_receipt"]["rules"], count_rule="registered3")
    fx = scenario(tmp, "decided_rr", {"mprofile_hooks": [other_readout_rules]})
    R.install(fx, block)
    r = R.tool(fx, "start", "--decided")
    check("D11 a profile whose 12-09 readout rules differ from the decided ones: start --decided refuses "
          "(rules_decided), no sbatch", r.returncode == 2 and "STOP codes=rules_decided" in r.stdout
          and not sbatch_calls(fx), r.stdout[-400:] + r.stderr[-300:])


def run_e0(R, tmp, block):
    fx = scenario(tmp, "e0none", {"e0_folder": False})
    R.install(fx, block)
    r = R.tool(fx, "check")
    check("E1 no E0 reference: check stops (e0_missing)", r.returncode == 2 and "e0_missing" in r.stdout, r.stdout[-600:])
    r = R.tool(fx, "start", *GOOD)
    check("E2 no E0 reference: start refuses, no sbatch", r.returncode == 2 and "e0_missing" in r.stdout
          and not sbatch_calls(fx))
    fx = scenario(tmp, "e0arc", {"e0_folder": False, "e0_archive": True})
    r = R.install(fx, block)
    check("E3 archive only: check passes with e0=archive", "CHECK_OK arms=6 e0=archive" in r.stdout, r.stdout[-800:])
    R.tool(fx, "start", *GOOD)
    mix, arms, e0j, _ = load_out(fx)
    check("E4 archive source: E0 staged from the archive (hash = receipt), six arms OK, M = recount", mix is not None
          and e0j["status"] == "OK" and e0j["source"] == "archive" and e0j["archive_sha256"] ==
          fx.e0_profile["archive_sha256"] and all(m_matches(fx, a, arms[a]) for a in ORDER),
          None if mix is None else (e0j, {a: arms[a].get("code") for a in ORDER}))
    fx = scenario(tmp, "e0bad", {"e0_folder": False, "e0_archive": True, "e0_archive_bad": True})
    R.install(fx, block)
    R.tool(fx, "start", *GOOD)
    mix, arms, e0j, _ = load_out(fx)
    check("E5 damaged E0 archive (same size): E0 refused (e0_archive), arms not read, no M", mix is not None
          and e0j["status"] == "TECH" and e0j["code"] == "e0_archive" and all(
              arms[a]["code"] == "e0_unavailable" for a in ORDER) and all(mix["arms"][a]["grids"] is None for a in ORDER),
          None if mix is None else e0j)
    def other_archive_sha(prof):
        prof["e0"]["archive_sha256"] = "0" * 64
    fx = scenario(tmp, "e0sha", {"e0_folder": False, "e0_archive": True, "mprofile_hooks": [other_archive_sha]})
    R.install(fx, block)
    R.tool(fx, "start", *GOOD)
    mix, arms, e0j, _ = load_out(fx)
    check("E5b intact E0 archive whose sha256 is not the receipt's (members right): E0 refused (e0_archive)",
          mix is not None and e0j["status"] == "TECH" and e0j["code"] == "e0_archive"
          and all(arms[a]["code"] == "e0_unavailable" for a in ORDER), None if mix is None else e0j)
    fx = scenario(tmp, "e0frame", {"e0_folder_bad_frame": True})
    R.install(fx, block)
    r = R.tool(fx, "check")
    check("E6 E0 folder with a changed t0 frame (and no archive): not accepted, check stops (e0_missing)",
          r.returncode == 2 and "e0_missing" in r.stdout, r.stdout[-500:])

    def shift_sr(prof):
        prof["e0"]["sr_receipt"] = {k: v * (1 + 1e-6) for k, v in prof["e0"]["sr_receipt"].items()}
    fx = scenario(tmp, "e0sr", {"mprofile_hooks": [shift_sr]})
    R.install(fx, block)
    R.tool(fx, "start", *GOOD)
    mix, arms, e0j, _ = load_out(fx)
    check("E7 E0 variances differ from the receipt: E0 refused (e0_sr), no M", mix is not None and e0j["status"] == "TECH"
          and e0j["code"] == "e0_sr" and all(arms[a]["code"] == "e0_unavailable" for a in ORDER),
          None if mix is None else e0j)
    fx = scenario(tmp, "e0both", {"e0_archive": True})
    r = R.install(fx, block)
    check("E8 folder and archive both present: the folder is used", "CHECK_OK arms=6 e0=folder" in r.stdout
          and "CHECK_E0 source=folder folders=1 archives=1" in r.stdout, r.stdout[-600:])


def run_binding(R, tmp, block):
    def alter(prof):
        prof["readout_1209"]["B2S2C"]["manifest_sha256"] = "0" * 64
        prof["readout_1209"]["B2S4U"]["totals"]["cluster"] += 1
        d = prof["readout_1209"]["B2S3C"]["used_sha256_digest"]
        prof["readout_1209"]["B2S3C"]["used_sha256_digest"] = ("0" if not d[0] == "0" else "1") + d[1:]
    fx = scenario(tmp, "bind", {"mprofile_hooks": [alter]})
    R.install(fx, block)
    R.tool(fx, "start", *GOOD)
    mix, arms, _, _ = load_out(fx)
    ok = mix is not None and all(arms[a]["status"] == "TECH" and arms[a]["code"] == "readout_binding"
                                 for a in ("B2S2C", "B2S4U", "B2S3C"))
    ok = ok and all(arms[a]["status"] == "OK" for a in ("B2S2U", "B2S3U", "B2S4C"))
    check("F1 12-09 binding: other manifest, other contact means, other used frames -> those arms refused "
          "(readout_binding); the others read", ok, None if mix is None else {a: arms[a]["code"] for a in ORDER})
    check("F2 a refused arm leaves its pair missing; no across-seed summary", mix is not None and all(
        mix["pairs"][f]["status"] == "MISSING" for f in FAMILIES) and mix["seed_summary"]["status"] ==
        "NEED_THREE_VALID_SEEDS")
    fx = scenario(tmp, "stale", {"stale_archive_hash": "B2S2U", "stale_hash": {"B2S2U": "e" * 64}})
    R.install(fx, block)
    R.tool(fx, "start", *GOOD)
    mix, arms, _, _ = load_out(fx)
    check("F3 archive bytes differ from the recorded hash: arm refused (archive_hash) by the reused readout staging",
          mix is not None and arms["B2S2U"]["status"] == "TECH" and arms["B2S2U"]["code"] == "archive_hash",
          None if mix is None else arms["B2S2U"])


def run_undefined(R, tmp, block):
    fx = scenario(tmp, "undef", {"t0_uniform": "B2S3U"})
    R.install(fx, block)
    R.tool(fx, "start", *GOOD)
    mix, arms, _, _ = load_out(fx)
    check("U1 t0 already uniform (S0 below SR): arm UNDEFINED by the registered mixing_summary", mix is not None
          and arms["B2S3U"]["status"] == "UNDEFINED" and arms["B2S3U"]["code"] == "undefined",
          None if mix is None else arms["B2S3U"])
    check("U2 its pair is missing; the other two pairs stand", mix is not None and mix["pairs"]["B2S3"]["status"] ==
          "MISSING" and mix["pairs_valid"] == 2 and mix["seed_summary"]["status"] == "NEED_THREE_VALID_SEEDS")


def run_observer(R, tmp, block):
    fx = scenario(tmp, "obs")
    R.install(fx, block)
    p = fx.mtool / "observer" / "measure_mixing_index.py"
    p.write_bytes(p.read_bytes() + b"# changed\n")
    r = R.tool(fx, "check")
    check("O1 changed M module (measure_mixing_index.py): check stops (observer_sha)", r.returncode == 2
          and "observer_sha" in r.stdout, r.stdout[-600:])
    r = R.tool(fx, "start", *GOOD)
    check("O2 changed M module: start refuses, no sbatch", r.returncode == 2 and "observer_sha" in r.stdout
          and not sbatch_calls(fx))
    fx = scenario(tmp, "obs_rb")
    R.install(fx, block)
    p = fx.mtool / "mixer_b2_readout.py"
    p.write_bytes(p.read_bytes() + b"# changed\n")
    r = R.tool(fx, "check")
    check("O3 changed readout tool: every command stops (readout_tool)", r.returncode == 2 and "readout_tool" in r.stdout,
          r.stdout[-400:])


def run_sched(R, tmp, block):
    fx = scenario(tmp, "sched")
    R.install(fx, block)
    r = R.tool(fx, "start", *GOOD, FAKE_SQUEUE_ROWS="9|mxb2mix|RUNNING|6|cpu-60|cpu|1:00|1:00:00")
    check("Q1 same-name job in squeue: start refuses (same_name)", r.returncode == 2 and "same_name" in r.stdout
          and not sbatch_calls(fx), r.stdout[-500:])
    r = R.tool(fx, "check", FAKE_SQUEUE_ROWS="9|mxb2mix|PENDING|6|cpu-60|cpu|1:00|1:00:00")
    check("Q2 same-name job in squeue: check stops", r.returncode == 2 and "same_name" in r.stdout)
    r = R.tool(fx, "start", *GOOD, FAKE_SQUEUE_ROWS="8|other|RUNNING|58|cpu-60|cpu|1:00|1:00:00")
    check("Q3 cpu-60 would exceed 60 cores: start refuses (capacity)", r.returncode == 2 and "capacity" in r.stdout)
    r = R.tool(fx, "start", *GOOD, FAKE_SQUEUE_FAIL="1")
    check("Q4 squeue failure is not read as an empty queue", r.returncode == 2 and "squeue" in r.stdout)
    r = R.tool(fx, "start", *GOOD, FAKE_SQUEUE_ROWS="8|gpujob|RUNNING|58|rtx3090-5|rtx3090|1:00|1:00:00;"
                                                     "7|mxb2read|RUNNING|6|cpu-60|cpu|1:00|1:00:00")
    calls = sbatch_calls(fx)
    argv = calls[0]["argv"] if calls else []
    want = ["--parsable", "--no-requeue", "--partition=cpu", "--qos=cpu-60", "--nodes=1", "--ntasks=1",
            "--cpus-per-task=6", "--time=0-03:00:00", "--job-name=mxb2mix"]
    check("Q5 one sbatch with the resource line (GPU qos not counted; the readout job name is another name)",
          r.returncode == 0 and len(calls) == 1 and argv[:len(want)] == want, argv)
    r2 = R.tool(fx, "start", *GOOD)
    check("Q6 a second start without --again refuses (no automatic re-run)", r2.returncode == 2
          and "previous_run" in r2.stdout and len(sbatch_calls(fx)) == 1)
    r3 = R.tool(fx, "start", *GOOD, "--again")
    runs = sorted(d for d in (fx.mtool / "runs").glob("*") if (d / "start.json").is_file())
    check("Q7 --again makes a second attempt folder that names the first", r3.returncode == 0 and len(runs) == 2
          and json.loads((runs[-1] / "start.json").read_bytes())["previous_attempts"], r3.stdout[-400:])


def run_selfcheck(R, tmp):
    d = Path(tempfile.mkdtemp(prefix="SYNTHETIC_m_selfcheck_", dir=str(tmp)))
    home = d / "home"
    tdir = home / DEST
    (tdir / "observer").mkdir(parents=True)
    shutil.copy2(str(TOOL_SRC), str(tdir / "mixer_b2_mixing.py"))
    shutil.copy2(str(RB_SRC), str(tdir / "mixer_b2_readout.py"))
    for n in APPROVED:
        src = RT.git_show(RT.MMR_COMMIT + ":scripts/make_mixer_resume.py") if n == "make_mixer_resume" \
            else (REPO / "scripts" / (n + ".py")).read_bytes()
        (tdir / "observer" / (n + ".py")).write_bytes(src)
    env = dict(os.environ, HOME=str(home))
    for k in ("MB2MIX_PROFILE", "MB2READ_PROFILE"):
        env.pop(k, None)
    r = subprocess.run([R.py, "-I", "-B", str(tdir / "mixer_b2_mixing.py"), "selfcheck"], env=env, cwd=str(home),
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True, timeout=900)
    print(r.stdout)
    check("X1 real-mode selfcheck (no data) passes", r.returncode == 0 and "SELFCHECK_OK" in r.stdout, r.stdout + r.stderr)
    check("X2 PRECAL_E0 recipe = the committed E0 deck; t0 step 1121000, dump every 1000, seed 32452843",
          "SELFCHECK_E0 case=PRECAL_E0 job=366423 seed=32452843 t0_step=1121000 dump_every=1000 deck=committed" in r.stdout)
    check("X3 the registered rule refuses the E0 for all six arm-seed bindings; exempt passes all six",
          "registered=refuses 6/6" in r.stdout and "exempt=passes 6/6" in r.stdout)
    check("X4 grids = the observer grids (16x16x4, 12x12x3, 8x8x2 · n_min 20 · axis x)",
          "SELFCHECK_GRIDS grids=16x16x4,12x12x3,8x8x2 n_min=20 axis=x observer=same" in r.stdout)
    check("X5 selfcheck names the decided rules (source decided-2026-12-09) and finds their three readout rules equal "
          "to the embedded 12-09 readout receipt", "SELFCHECK_DECIDED source=decided-2026-12-09 rules=e0_seed:exempt,"
          "seed_summary:paired,b2s3c:na,resumed_log:rlc1,count_rule:observer readout_rules_1209=same" in r.stdout)


def run_embedded():
    spec = importlib.util.spec_from_file_location("mb2mix_tool_k", str(TOOL_SRC))
    T = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(T)
    E = T.M_EMBEDDED
    inv = json.loads((REPO / "docs/data/mixer_e0_pilot_20261116_return/case_inventory.json").read_bytes())
    by = {f["path"]: f for f in inv["files"]}
    e0 = E["e0"]
    check("K1 E0 files and sizes = the committed E0 case inventory", all(
        by[rel]["sha256"] == h and by[rel]["bytes"] == e0["sizes"][rel] for rel, h in e0["files"].items())
        and sorted(e0["files"]) == sorted(["in.mixer", "deck_meta.json", "log.liggghts", "post/mix_1121000.liggghts"]))
    rc = json.loads((REPO / "docs/data/mixer_e0_pilot_20261116_return/receipt.json").read_bytes())
    sr = {"%dx%dx%d" % tuple(g["grid"]): g["raw_variance"] for g in rc["observation"]["mixing_grids"]}
    check("K2 E0 archive sha256 and size, t0 step, seed and reference variances = the committed E0 receipt",
          e0["archive_sha256"] == rc["archive"]["full_sha256"] and e0["archive_bytes"] == rc["archive"][
              "full_compressed_bytes"] and e0["t0_step"] == rc["execution"]["t0_step"] and e0["sr_receipt"] == sr
          and e0["job"] == str(rc["job_id"]) and e0["seed"] == 32452843)
    base = REPO / "docs/data/mixer_b2_readout_400600_20261209/out/arms"
    ok = True
    for arm in ORDER:
        a = json.loads((base / (arm + ".json")).read_bytes())
        b = E["readout_1209"][arm]
        ok &= b["manifest_sha256"] == a["frames"]["manifest_sha256"] and b["id_type_radius_sha256"] == a[
            "id_type_radius_sha256"] and b["controls"] == a["controls"] and b["observed"] == a["counts"]["observed"]
        ok &= b["used_sha256_digest"] == sha_b(canon(a["frames"]["used_sha256"]).encode())
        ok &= b["totals"] == dict(cluster=a["totals"]["cluster"], contact=a["totals"]["contact"],
                                  frames=a["totals"]["frames"], denominator_se=a["frame_counts"]["denominator_se"])
    check("K3 12-09 binding = the committed 12-09 readout arm files (manifest, used frames, controls, counts, totals)", ok)
    rr = json.loads((REPO / "docs/data/mixer_b2_readout_400600_20261209/out/receipt.json").read_bytes())
    check("K4 readout tool sha = the committed readout tool = the tool of job 400600; out.tgz sha = the committed one",
          T.RB_SHA256 == RB_SHA == sha(RB_SRC) == rr["tool_sha256"] and E["readout_receipt"]["out_tgz_sha256"] == sha(
              REPO / "docs/data/mixer_b2_readout_400600_20261209/out.tgz") and E["readout_receipt"]["rules"] == rr["rules"])
    obs_src = (REPO / "scripts/mixer_precal_observe.py").read_text(encoding="utf-8")
    check("K5 grids and n_min = the registered observer (GRIDS, n_min=20, axis x)", T.GRIDS == ((16, 4), (12, 3), (8, 2))
          and "GRIDS = ((16, 4), (12, 3), (8, 2))" in obs_src and "n_min=20, axis='x'" in obs_src
          and T.GRID_KEYS == GRID_KEYS)
    ladder = (REPO / "docs/reviews/mixer_b2_prereg_20261124/ladder.md").read_text(encoding="utf-8")
    check("K6 the registered M row names the existing E0 and the same three grids (ladder.md section 2)",
          "혼합지수 M · 보조량" in ladder and "기존 E0 기준과 16×16×4, 12×12×3, 8×8×2의 값을 모두 병기한다" in ladder)


def run_hygiene(tmp):
    spec = importlib.util.spec_from_file_location("mb2mix_tool_h", str(TOOL_SRC))
    T = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(T)
    saved = {k: os.environ.get(k) for k in ("USER", "MB2READ_PROFILE")}
    os.environ.pop("MB2READ_PROFILE", None)
    try:
        spec2 = importlib.util.spec_from_file_location("mb2read_tool_h", str(RB_SRC))
        R = importlib.util.module_from_spec(spec2)
        spec2.loader.exec_module(R)
        os.environ["USER"] = "syntheticuser"
        s = T.scrub(R, "cannot open /scratch/syntheticuser/run/x; denied for syntheticuser", [])
        check("H1 reasons: every occurrence of the user name is replaced", "syntheticuser" not in s
              and s.count("<user>") == 2, s)
        os.environ["USER"] = "ab"
        s = T.scrub(R, "cannot open /scratch/ab/run/x; table ab: tab", [])
        check("H1b reasons: a two-letter user name is replaced only as a path part", "/<user>/run" in s
              and "table ab: tab" in s, s)
        os.environ["USER"] = "syntheticuser"
        home = R.HOMES[0] if R.HOMES else ""
        s2 = T.scrub(R, "no file " + home + "/mixer_b2_mixing_20261209/runs/a", [])
        check("H2 reasons: the home path becomes ~", bool(home) and home not in s2 and "~/mixer_b2_mixing_20261209" in s2, s2)
        p = Path(tempfile.mkdtemp(prefix="SYNTHETIC_m_hyg_", dir=str(tmp))) / "x.json"
        try:
            T.put_m(R, p, {"reason": home + "/secret"})
            refused = False
        except T.MixStop as exc:
            refused = exc.code == "hygiene"
        check("H3 an output that would carry the home path is refused (hygiene) and not written", refused
              and not p.exists())
        os.environ["USER"] = "data"
        T.put_m(R, p, {"registration": "docs/data/mixer_b2_readout_400600_20261209/README.md"})
        check("H4 fixed text whose path words equal the user name is still written (no false refusal of the outputs)",
              p.is_file())
    finally:
        for k, v in saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--python", default=sys.executable, help="interpreter for the tool under test")
    ap.add_argument("--only", default="", help="comma list of groups (B,G,R,D,E,F,U,O,Q,X,K,H)")
    a = ap.parse_args()
    only = set(x for x in a.only.split(",") if x)
    R = Runner(a.python)
    tmp = Path(tempfile.mkdtemp(prefix="SYNTHETIC_mb2mix_test_"))
    t0 = time.time()
    try:
        check("T0 M tool, wrapper and block generator exist", TOOL_SRC.is_file() and WRAP_SRC.is_file()
              and MAKE_BLOCK.is_file(), "missing: " + ", ".join(str(p.relative_to(REPO)) for p in (TOOL_SRC, WRAP_SRC,
                                                                                                    MAKE_BLOCK)
                                                               if not p.is_file()))
        block = tmp / "SYNTHETIC_block.txt"
        if MAKE_BLOCK.is_file():
            b = R.build_block(block)
            check("T1 block generator writes a block", b.returncode == 0 and block.is_file(), b.stdout + b.stderr)
        groups = [("B", lambda: run_block(R, tmp, block)), ("G", lambda: run_good(R, tmp, block)),
                  ("R", lambda: run_rules(R, tmp, block)), ("D", lambda: run_decided(R, tmp, block)),
                  ("E", lambda: run_e0(R, tmp, block)),
                  ("F", lambda: run_binding(R, tmp, block)), ("U", lambda: run_undefined(R, tmp, block)),
                  ("O", lambda: run_observer(R, tmp, block)), ("Q", lambda: run_sched(R, tmp, block)),
                  ("X", lambda: run_selfcheck(R, tmp)), ("K", run_embedded), ("H", lambda: run_hygiene(tmp))]
        for g, fn in groups:
            if only and g not in only:
                continue
            try:
                fn()
            except Exception as exc:  # a crash inside a group is a failure of that group, not a pass
                check("%s group crashed" % g, False, repr(exc))
    finally:
        if not os.environ.get("MB2MIX_TEST_KEEP"):
            shutil.rmtree(str(tmp), ignore_errors=True)
    n_ok = sum(1 for _, ok in RESULTS if ok)
    print("\nRESULT %d/%d passed (%s · tool python %s · %.0f s)" % (n_ok, len(RESULTS), Path(__file__).name, a.python,
                                                                time.time() - t0))
    return 0 if RESULTS and n_ok == len(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
