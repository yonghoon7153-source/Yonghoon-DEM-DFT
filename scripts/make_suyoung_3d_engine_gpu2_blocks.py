#!/usr/bin/env python3
"""The paste-in block 2c of GPU stage 2 of the Suyoung 3D engine v2, and what it and the two blocks before it run.  DEVELOPMENT_DATA_ONLY, physics_result false.  Never submits anything.

    python3 scripts/make_suyoung_3d_engine_gpu2_blocks.py                    write block2c.txt, and its fingerprint into run.md
    python3 scripts/make_suyoung_3d_engine_gpu2_blocks.py --check            exit 1 when the block is stale or breaks a rule
    python3 scripts/make_suyoung_3d_engine_gpu2_blocks.py --make-code-tgz P  the engine and the problem scripts as one tar file (for a machine that cannot read the repository)
    python3 scripts/make_suyoung_3d_engine_gpu2_blocks.py --tiny FOLDER      the same block with tiny problems on the processor (trial without a cluster)

Blocks 1 and 2 have run (2026-12-23).  Their texts stay in the folder as they were pasted and are not made any more; their plans and the fingerprints of the code they ran
stay here, because what they brought back is judged against them.
A block writes four files into its run folder (tool, job, runner, plan), looks at their fingerprints and then only checks.  The engine and the problem scripts come from the
public repository at the commit named here, or from the tar file; both ways every file must have its fingerprint.
The items and their settings stand here once: the runner reads them from plan.json, the judge (scripts/suyoung_3d_engine_gpu2_judge.py) compares what comes back with them.
Rules of a block: first line 'set +H', no exclamation mark, no tab, no carriage return, no names, addresses, ports or accounts, bash -n and compile() pass.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import tarfile
import zlib

ROOT = Path(__file__).resolve().parent.parent
ENGINE_DIR = "docs/reviews/suyoung_3d_engine_v2_20261222"
FOLDER = ROOT / ENGINE_DIR / "gpu_stage2_20261223"
RUNNER = ROOT / "scripts" / "suyoung_3d_engine_gpu2_run.py"
LABEL = "DEVELOPMENT_DATA_ONLY / SUYOUNG3D_ENGINE_V2 / GPU_STAGE2"
BANG = chr(33)

NOW = "2c"                                          # the block that is made; 1 and 2 have run
PASTED = {"block1.txt": "5dc45c2e6c159ed005610eed51051aaf", "block2.txt": "ad09b41dd721736792194644b732048b", "gpu2_chain.txt": "6cd1e9102052b11a07bd2c52868d6a8e"}        # md5 of the texts that stay as they are
COMMITS = {1: "e51fbfe62e7e262e6e5b45f707133614f8d79105", 2: "e51fbfe62e7e262e6e5b45f707133614f8d79105", "2c": "4fb36e8fbf0730da389ad1fb9161d0d2440c6a74"}
ENGINE = "scripts/suyoung_3d_engine_v2.py"
CODE = {                                            # of blocks 1 and 2
    "scripts/suyoung_3d_engine_v2.py": "39245fcc429d49211950a4f3fa26f7d5b10c79b1805a73975cb06708695bdf95",
    "scripts/suyoung_3d_am_benchmark.py": "76d0cf3a794732de3f2e462abf5de375d2b1dffe00398b3cb883fcb662c553de",
    "scripts/suyoung_3d_stage4_dev.py": "3556aa8f3ecc807a261fa2ca0f22aacd27c9a0998045e73ae8001a85bbe03f22",
    "scripts/additives.py": "e22782501ddb0d2bd5ac8cce381c48ff3b0c1bbb570489f4f6345612dc79d84a",
    "scripts/test_suyoung_3d_engine_v2.py": "a67c132c4114f468e12d61bcd69a379121b43a347084590aac69c99295305665",
    "scripts/suyoung_multicontact_dev.py": "acf5c061032672adb8301fc6b45750c188f8fdc2892350cb7956b64c433f2645",
    "scripts/dem_suyoung_sf2d_dev.py": "6e8073230f14142f3f802e1fed316bea22610502a98292e2ef794a123ea7e5f4",
    "docs/reviews/suyoung_u6c_friction_candidate_20261122/manufactured_sliding.py": "cc07f01fa821085a319624764bff1bbad819dd2ad8fcf350dd82a9d92d5993a5",
    f"{ENGINE_DIR}/known_solutions/common.py": "4d692070d3a1fdba20adbc10b01a9f8aae67e5742fba463c1318fca76fe65cfe",
    f"{ENGINE_DIR}/known_solutions/edge_model.py": "e5f98f8049ba633cbbef3d2a63a686e16c3568121e40883ab99fb8ce70c4503e",
    f"{ENGINE_DIR}/known_solutions/hertz_reference.json": "0875a74a0f90ef64c7f2082f5f219e478a1469550bf16dbfe288ece6912b2ea4",
    f"{ENGINE_DIR}/known_solutions/v0_flight.py": "773325ada128e8d31d89a19669666ab0ae002b08d2106aeaa75a8f1ff6bafc62",
    f"{ENGINE_DIR}/known_solutions/v2_block.py": "b7fd8de12060f2036d97c02ab3ed22a9c5ccfb3c9bca3d0dc0b1fc2211a06eb6",
    f"{ENGINE_DIR}/known_solutions/v3_spheres.py": "0763a50b907c0d50b58d95931ee01108cd5c2a8c3b458d8c47335f26c1023819",
    f"{ENGINE_DIR}/known_solutions/v7_numbering.py": "d131eb18d4c5083bdb0d52cd81004ffae249dcec2cbacc51897cab4fecec45d6",
}
CPU_SMALL_BED = f"{ENGINE_DIR}/known_solutions/out/v7_base_pair-local_gap_wall-local_gap.csv"          # what the processor gives for the small bed: block 2 compares with it on the spot
CODE_2 = {CPU_SMALL_BED: "52e9e7c4929cb7c0f0d00b8ec6d5d41e34a6e60c7da6e6819def6d7772315eb1"}                # block 2 brings this along as well
DIAGNOSIS = f"{ENGINE_DIR}/v0_drift_20261223/card_diagnosis.py"
CODE_NOW = {                                        # of block 2c: the engine with the choice of the transfer, the known problems as they were, and the diagnosis
    ENGINE: "4ba7bd102d4f0c7c94b6cf37213822f9fa0dfd1021606f8c2d394b83f629414d",
    "scripts/suyoung_3d_am_benchmark.py": "76d0cf3a794732de3f2e462abf5de375d2b1dffe00398b3cb883fcb662c553de",
    "scripts/suyoung_3d_stage4_dev.py": "3556aa8f3ecc807a261fa2ca0f22aacd27c9a0998045e73ae8001a85bbe03f22",
    "scripts/additives.py": "e22782501ddb0d2bd5ac8cce381c48ff3b0c1bbb570489f4f6345612dc79d84a",
    DIAGNOSIS: "814645f3451c0338bc8e734631d2a00517261bd336fdbf9f1df52a8d5bf5d4f8",
    f"{ENGINE_DIR}/known_solutions/common.py": "4d692070d3a1fdba20adbc10b01a9f8aae67e5742fba463c1318fca76fe65cfe",
    f"{ENGINE_DIR}/known_solutions/hertz_reference.json": "0875a74a0f90ef64c7f2082f5f219e478a1469550bf16dbfe288ece6912b2ea4",
    f"{ENGINE_DIR}/known_solutions/v0_flight.py": "773325ada128e8d31d89a19669666ab0ae002b08d2106aeaa75a8f1ff6bafc62",
    f"{ENGINE_DIR}/known_solutions/v2_block.py": "b7fd8de12060f2036d97c02ab3ed22a9c5ccfb3c9bca3d0dc0b1fc2211a06eb6",
    f"{ENGINE_DIR}/known_solutions/v3_spheres.py": "0763a50b907c0d50b58d95931ee01108cd5c2a8c3b458d8c47335f26c1023819",
    f"{ENGINE_DIR}/known_solutions/v7_numbering.py": "d131eb18d4c5083bdb0d52cd81004ffae249dcec2cbacc51897cab4fecec45d6",
    **CODE_2,
}
VERSIONS = ["3.10", "1.26.4", "1.7.3"]              # Python, NumPy, Taichi: those of the earlier runs there
HOURS, DISK_GB = 24, 45
MEMORY_MIB = {1: 10000, 2: 12000, "2c": 15000}      # free on the card before the start; the largest pool asked for: 9 GB (registered bed, fields 4.9 GB), in 2c 12 GB (fields 7.8 GB)
JOBNAME = "eng2c"
RUN_FOLDER = "suyoung3d_gpu2_b2c_20261223"
CODE_TGZ = "gpu2c_code.tgz"
MS_PER_STEP, STEPS_REGISTERED = 48.7, 200_000       # registered bed at 8 cells on that card with fast arithmetic (block 1, job 436469); rough number of steps to its target, for estimates only
TIMES = f"시간 [추정] — 팔 하나 약 {MS_PER_STEP * STEPS_REGISTERED / 3.6e6:.1f} 시간 (블록 1 에서 잰 걸음마다 {MS_PER_STEP} ms × {STEPS_REGISTERED // 10000} 만 걸음).  정밀한 셈이면 많아야 그 1.5 배로 친다 (GPU 에서 잰 적 없음)"       # of block 2
SAID_NOW = "블록 2 의 문 넷은 모두 날아가는 공의 운동량에서 멈췄다 (5.2–5.3e-05 > 선 1e-05).  이 블록은 첫 잡이 까닭을 몇 분 재고, 고친 엔진 (점과 격자 사이를 배정밀도로) 으로 같은 문을 같은 선으로 다시 묻는다.  넘은 잡만 등록 침대로 간다"
TIMES_NOW = f"시간 [추정] — 첫 잡: 까닭 재기 5 분쯤 · 문 5 분쯤.  팔 하나 = {MS_PER_STEP * STEPS_REGISTERED / 3.6e6:.1f} 시간 × 고친 엔진이 느려지는 만큼 (잰 적 없음 · 1.2–1.6 배로 침) = 3.2–4.3 시간.  잡이 둘씩 도니 모두 8–12 시간"
LOOK_NOW = "10 분쯤 뒤 status 에서 '까닭 재기' 와 '문' 을 먼저 본다.  ⛔ 가 있으면 다시 내지 말고 그 화면을 세션에 붙여 주기"
LINE_BYTES = 4000                                   # a terminal in line mode (while a command runs) cuts what is longer than 4095
TAR_MTIME = 1797984000                              # 2026-12-23T00:00:00Z, so that the tar file comes out the same every time

# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------
# What is run
# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------

NEW_RULE = ["--touch", "local_gap", "--wall-touch", "local_gap"]
OLD_RULE = ["--touch", "none", "--wall-touch", "none"]                  # with old_rule: the contact step of the old program, which has no touch rule
SMALL = ["--seed", "101", "--lx", "4", "--ly", "4", "--lz", "5.5", "--d-am", "2", "--n-am", "4"]        # the bed of V7: 4 AM of 2 um, 24 SE of 1 um
REGISTERED = ["--seed", "101", "--lx", "20", "--ly", "20", "--lz", "18", "--d-am", "6", "--n-am", "16"]
PRESS = ["--target-gpa", "0.30", "--hold-steps", "400", "--damp-hold", "0.05"]
PACK_SMALL = dict(kind="packing", n_am=4, n_se=24, seed=101, pack_sha256="4dcf8e79a18ab8f5a920dad78dd136f383caaa8ae59b48ac7a3d1af1e8648cf3")
PACK_REGISTERED = dict(kind="packing", n_am=16, n_se=2555, seed=101, pack_sha256="60db4631a7c5ad7dd25ceee275b4b3ae7f901d59349014d1583edbccf68bb23c")


def problem(script, *args, **more):
    return dict(kind="problem", script=script, args=list(args), **more)


def small_bed(cells, mach="0.0025", old=False):
    return dict(kind="bed", old_rule=old, args=["--cells", str(cells), *SMALL, *(OLD_RULE if old else NEW_RULE), "--mach", mach, *PRESS, "--stop-after", "hold", "--list-fraction", "2", "--gpu-mem-gb", "3"],
                bed=dict(PACK_SMALL, cells_per_d_se=cells))


def registered_bed(stop_after="hold", *more, **keys):
    return dict(kind="bed", args=["--cells", "8", *REGISTERED, *NEW_RULE, "--mach", "0.0025", *PRESS, "--stop-after", stop_after, "--gpu-mem-gb", "9", *more], **{"bed": dict(PACK_REGISTERED, cells_per_d_se=8), **keys})


def items_of_block_1():
    v3 = lambda what, cells, touch, mach, *more, **keys: problem("v3_spheres.py", "--problem", what, "--cells", str(cells), "--touch", touch, "--wall-touch", "local_gap", "--mach", mach, "--depth-cells", "4.2", *more, **keys)
    v7 = lambda run, **keys: problem("v7_numbering.py", "--run", run, *NEW_RULE, **keys)
    items = dict(
        tests=dict(kind="tests", args=[], must=True),
        v0=problem("v0_flight.py", must=True, cpu="v0_flight"),
        v2=problem("v2_block.py", "--wall-touch", "local_gap", must=True, cpu="v2_block_16c_wall-local_gap"),
        v3_two_24=v3("two", 24, "local_gap", "0.01", "--unload", must=True, cpu="v3_two_24c_pair-local_gap_wall-local_gap_unload"),
        v7_base=v7("base", must=True, cpu="v7_base_pair-local_gap_wall-local_gap"), v7_again=v7("base"),
        **{f"v7_{k}{i}": v7(f"{k}{i}") for k in ("renumber", "shake") for i in (1, 2, 3)},
        volume=dict(kind="volume", args=["4000", "22.06", "0.36", "0.30"]),
        probe=registered_bed("hold", "--max-frames", "10", keep_states=False),
        v3_two_84=v3("two", 84, "local_gap", "0.01", "--start-gap", "1", "--gpu-mem-gb", "4", coarser="v3_two_48c_pair-local_gap_wall-local_gap"),
        v3_one_84=v3("one", 84, "local_gap", "0.01", "--start-gap", "1", "--gpu-mem-gb", "4", coarser="v3_one_48c_pair-local_gap_wall-local_gap"),
        new06=small_bed(6), new08=small_bed(8), new12=small_bed(12), old06=small_bed(6, old=True), old08=small_bed(8, old=True), old12=small_bed(12, old=True),
        new08_slow=small_bed(8, mach="0.00125"), new16=small_bed(16),
        v3_two_84_old=v3("two", 84, "none", "0.02", "--gpu-mem-gb", "4"))              # Mach 0.02 and the wide start: as in the run at 24 cells (at 0.01 that rule lost its surface points)
    return dict(b1=list(items)), items


def code_of(stage):
    """{file of the repository: sha256} that a block needs."""
    return {1: dict(CODE), 2: {**CODE, **CODE_2}, "2c": dict(CODE_NOW)}[stage]


def items_of_block_2():
    """The same registered bed as planned before block 1 ran.  Since then every item computes precisely (TI_FAST_MATH=0), and before the bed every job asks known problems of
    block 1 again at a gate: V0 in each, in the first job also V2, V3 at 24 cells and the small bed.  Not met: nothing after it is started."""
    one = items_of_block_1()[1]
    gate = lambda name, **keys: dict({k: v for k, v in one[name].items() if k != "must"}, gate=True, **keys)
    open_with = lambda damping, **keys: registered_bed("unload", "--damp-unload", damping, after=["num_base"], **keys)
    items = dict(
        gate_v0_base=gate("v0"), gate_v2=gate("v2"), gate_v3=gate("v3_two_24"), gate_small=gate("v7_base", cpu_file=CPU_SMALL_BED), gate_v0_again=gate("v0"), gate_v0_renumber=gate("v0"), gate_v0_shake=gate("v0"),
        num_base=registered_bed(), num_base_open=open_with("0.05", name="num_base"), num_base_open0=open_with("0", opens="num_base"),
        springback=dict(kind="springback", after=["num_base_open", "num_base_open0"], held="num_base", opened=["num_base", "num_base_open0"], of=dict(cells_per_d_se=8, seed=101)),
        num_again=registered_bed(), num_renumber=registered_bed("hold", "--renumber", "1", bed=dict(PACK_REGISTERED, cells_per_d_se=8, renumbered=1)),
        num_shake=registered_bed("hold", "--shake", "1", bed=dict(PACK_REGISTERED, cells_per_d_se=8, shaken=1)))
    for name, q in items.items():
        q["env"] = dict(TI_FAST_MATH="0")
        if name in ("num_base", "num_again", "num_renumber", "num_shake"):
            q["about_steps"] = STEPS_REGISTERED
    return dict(base=["gate_v0_base", "gate_v2", "gate_v3", "gate_small", "num_base", "num_base_open", "num_base_open0", "springback"], again=["gate_v0_again", "num_again"],
                renumber=["gate_v0_renumber", "num_renumber"], shake=["gate_v0_shake", "num_shake"]), items


def items_of_block_2c():
    """Block 2 once more, item for item: the same gates with the same lines, the same beds; only that every engine has transfer='double' (and the card's pool is larger for it).
    New in the first job, before its gates: the diagnosis of the lost momentum, and the first 200 steps of the registered bed for time and memory.  Neither keeps anything back."""
    lanes, items = items_of_block_2()
    for q in items.values():
        if q["kind"] == "problem":
            q["transfer"] = "double"
        elif q["kind"] == "bed":
            q["args"] = with_double_transfer(q["args"])
    probe = registered_bed("hold", "--max-frames", "10", keep_states=False)
    new = dict(diagnosis=problem("../v0_drift_20261223/card_diagnosis.py", diagnosis=True, env=dict(TI_FAST_MATH="0")), probe=dict(probe, args=with_double_transfer(probe["args"]), env=dict(TI_FAST_MATH="0"), times_the_arms=STEPS_REGISTERED))
    return dict(lanes, base=[*new, *lanes["base"]]), dict(new, **items)


def with_double_transfer(args):
    out = list(args)
    out[out.index("--gpu-mem-gb") + 1] = "12"
    return out + ["--transfer", "double"]


def make_tiny(items):
    """The same items with tiny problems on one processor thread: for a trial without a cluster.  Their numbers mean nothing.
    The gates are smaller too, but met by the real lines: a coarse ball, V2 as it is, V3 at 12 cells pressed less deep, the first 30 frames of the small bed.
    (Lid Mach 0.02 and more is the same speed at 4 cells: the clock of the old program sets an upper limit there.  The real beds are far below it.)"""
    tiny_bed = {"cells": "4", "lx": "2.5", "ly": "2.5", "lz": "3", "d-am": "1.2", "n-am": "4", "target-gpa": "0.10", "hold-steps": "60"}
    small = dict(cells_per_d_se=3, seed=101, lx_um=2.5, ly_um=2.5, lz_um=3.0, d_am_um=1.2, n_am_target=4)
    sizes = {"new06": "3", "old06": "3", "new12": "5", "old12": "5", "new16": "6"}

    def put(args, **new):
        out = list(args)
        for k, v in new.items():
            out[out.index("--" + k) + 1] = v
        return out
    for name, q in items.items():
        if q.get("diagnosis"):
            q["set"] = dict(CELLS=8, SAMPLES=4, EVERY=5, STEPS=40, PARTS=2, LAST_X=12)
        elif q.get("gate"):
            if q["script"] == "v0_flight.py":
                q["set"] = dict(CELLS=8)
            elif q["script"] == "v3_spheres.py":
                q["args"] = put(q["args"], cells="12", **{"depth-cells": "2.5"}) + ["--start-gap", "1"]
            elif q["script"] == "v7_numbering.py":
                q["set"] = dict(FRAMES=30)
        elif q["kind"] == "tests":
            q["args"] = ["Guard", "Schedule"]
        elif q["kind"] == "volume":
            q.update(args=["50", "22.06", "0.36", "0.30"], env=dict(RATE="1e-4"))
        elif q["kind"] == "springback":
            q["of"] = dict(small, cells_per_d_se=4)
        elif q["kind"] == "bed":
            q["args"] = put(q["args"], **dict(tiny_bed, cells=sizes.get(name, "4")), mach="0.01" if name == "new08_slow" else "0.02") + ["--threads", "1", "--state-every-steps", "400"] + ([] if "--list-fraction" in q["args"] else ["--list-fraction", "0.3"])          # too little on purpose: the runner has to give more
            q["bed"] = dict(q["bed"], cells_per_d_se=int(sizes.get(name, "4")), n_am=4, n_se=5, pack_sha256=TINY_PACK)
        elif q["script"] == "v0_flight.py":
            q["set"] = dict(CELLS=6)
        elif q["script"] == "v2_block.py":
            q["args"] += ["--height-cells", "4", "--mach", "0.004"]
            q["cpu"] = "v2_block_4c_wall-local_gap"
        elif q["script"] == "v7_numbering.py":
            q["set"] = dict(BED=small, FRAMES=12, MACH=0.08)
        else:
            q["args"] = put(q["args"], cells="8" if name == "v3_two_24" else "12", mach="0.04", **{"depth-cells": "2.5"})
            q.update({k: v.replace("24c", "8c").replace("48c", "8c") for k, v in q.items() if k in ("cpu", "coarser")})
    return items


TINY_PACK = "679d057a3d2c226a3052c6c7735c6ce84875a6a51ac5f7fdf356d33647198de2"


def plan(stage, tiny=False):
    lanes, items = {1: items_of_block_1, 2: items_of_block_2, "2c": items_of_block_2c}[stage]()
    if tiny:
        items = make_tiny(items)
    return dict(label=LABEL + (" / TINY_TRIAL" if tiny else ""), physics_result=False, stage=stage, arch="cpu" if tiny else "cuda", versions=VERSIONS, memory_mib=MEMORY_MIB[stage],
                code=dict(commit=COMMITS[stage], files=code_of(stage)), **({} if stage == 1 else dict(times=TIMES if stage == 2 else TIMES_NOW)), lanes=lanes, items=items)


def plan_text(p):
    """JSON with one line per item, so that a plan can be read."""
    line = lambda q: json.dumps(q, ensure_ascii=False)
    return "{\n" + ",\n".join(f' {line(k)}: ' + ("{\n" + ",\n".join(f"  {line(i)}: {line(q)}" for i, q in v.items()) + "\n }" if k in ("items", "lanes") else line(v)) for k, v in p.items()) + "\n}\n"


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------
# The blocks
# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------

def fill(text, tiny=False):
    """The marks @@NAME@@ of tool and job."""
    marks = dict(STAGE=NOW, JOBNAME=JOBNAME, DIR=RUN_FOLDER, LANES=" ".join(plan(NOW)["lanes"]), TIME=f"{HOURS:02d}:00:00", TIME_S=HOURS * 3600, DISK_GB=1 if tiny else DISK_GB, COMMIT=COMMITS[NOW], CODE_TGZ=CODE_TGZ,
                 CODE_TGZ_SHA256=hashlib.sha256(code_tgz()).hexdigest(), PINS="\n".join(f"{v}  {k}" for k, v in code_of(NOW).items()), PYTHON=VERSIONS[0], NUMPY=VERSIONS[1], TAICHI=VERSIONS[2], SAID=SAID_NOW, TIMES=TIMES_NOW, LOOK=LOOK_NOW)
    out = re.sub(r"@@([A-Z0-9_]+)@@", lambda m: str(marks[m.group(1)]), text)
    if "@@" in out:
        raise ValueError("a mark is left")
    return out


def files(tiny=False):
    """Everything the block writes: {name: text}."""
    return {"gpu2_tool.sh": fill((FOLDER / "gpu2_tool.sh").read_text(encoding="utf-8"), tiny), "gpu2_job.sh": fill((FOLDER / "gpu2_job.sh").read_text(encoding="utf-8"), tiny),
            "gpu2_run.py": RUNNER.read_text(encoding="utf-8"), "plan.json": plan_text(plan(NOW, tiny))}


def lint(name, text):
    """What is wrong with one of the files."""
    bad, body, shebang = [], text, "#" + BANG + "/bin/bash\n"
    if name == "gpu2_job.sh":
        bad += [] if text.startswith(shebang) else ["first line is not the bash shebang"]
        body = text[len(shebang):]
    bad += [what for what, there in (("exclamation mark", BANG in body), ("tab", "\t" in text), ("carriage return", "\r" in text), ("no final newline", not text.endswith("\n")),
                                     (f"a line of more than {LINE_BYTES} bytes", max(len(q.encode()) for q in text.splitlines()) > LINE_BYTES),
                                     ("end mark of a file inside", re.search(r"^GPU2_\w+_END$", text, re.M))) if there]
    if name.endswith(".sh") and shutil.which("bash"):
        r = subprocess.run(["bash", "-n"], input=text, capture_output=True, text=True)
        bad += [f"bash -n: {r.stderr.strip()}"] if r.returncode else []
    if name.endswith(".py"):
        try:
            compile(text, name, "exec")
        except SyntaxError as exc:
            bad.append(f"compile: {exc}")
    return [f"{name}: {q}" for q in bad + private(text)]


def private(text):
    """Names, addresses and home folders that must not stand in a public file.  (The rule of the earlier waves; put together here so that this file does not contain them.)"""
    near = r"(?<![A-Za-z0-9])(?:{})(?![A-Za-z0-9])"
    rules = (r"C:\\" + "Users", "/" + "home/", "".join(("y", "ong", "hoon")), near.format("|".join("".join(q) for q in (("b", "ml"), ("i", "bb"), ("hi", "t2"), ("k", "gy"), ("ga", "bia")))),
             r"\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}", r"[A-Za-z0-9._-]+@[A-Za-z0-9-]+\.[A-Za-z]{2,}", near.format("|".join("".join(q) for q in (("cl", "aude"), ("cod", "ex"), ("gem", "ini"), ("g", "pt")))))
    return [f"private: {m.group(0)}" for q in rules for m in [re.search(q, text, re.I)] if m]


def block(tiny=False):
    """The text to paste."""
    parts, d = files(tiny), RUN_FOLDER
    lines = ["set +H",
             "GPU2_REPO='<계정>/<저장소>'",
             f"# 수영 3D 엔진 v2 · GPU 단계 ② 블록 {NOW} — 파일 넷을 쓰고 지문이 맞을 때만 점검한다 (내지 않는다 · 내는 줄은 따로) · 개발 자료",
             f"# 윗줄 = 공개 저장소 이름 (코드를 정해 둔 커밋에서 받는다).  채우지 않으면 홈에 올린 {CODE_TGZ} 를 쓴다",
             f"# {SAID_NOW}",
             f'GPU2_DIR="$HOME/{d}"',
             'mkdir -p "$GPU2_DIR/logs"']
    gate = []
    for name, text in parts.items():
        end, body = "GPU2_" + re.sub(r"\W", "_", name).upper() + "_END", text
        if text.startswith("#" + BANG):
            first, body = text.split("\n", 1)
            lines += [f"printf '#\\041{first[2:]}\\n' > \"$GPU2_DIR/{name}\"", f"cat >> \"$GPU2_DIR/{name}\" <<'{end}'"]
        else:
            lines += [f"cat > \"$GPU2_DIR/{name}\" <<'{end}'"]
        lines += [body + end]
        gate.append(f"{hashlib.md5(text.encode()).hexdigest()}  {name}")
    lines += ["GPU2_SUMS='" + "\n".join(gate) + "'",
              'if (cd "$GPU2_DIR" && printf \'%s\\n\' "$GPU2_SUMS" | md5sum -c --quiet -) > /dev/null 2>&1; then printf \'%s\\n\' "$GPU2_REPO" > "$GPU2_DIR/code_source.txt"; bash "$GPU2_DIR/gpu2_tool.sh" check; '
              'else echo "⛔ 붙여넣기가 깨짐 (지문 다름) — 아무것도 하지 않음.  블록을 처음부터 다시 붙이기"; fi']
    return "\n".join(lines) + "\n"


def lint_block(tiny=False):
    text = block(tiny)
    bad = [q for name, t in files(tiny).items() for q in lint(name, t)] + [f"block: {q}" for q in private(text)]
    if not text.startswith("set +H\n") or BANG in text or "\t" in text or "\r" in text:
        bad.append("block: first line, exclamation mark, tab or carriage return")
    if shutil.which("bash") and subprocess.run(["bash", "-n"], input=text, capture_output=True, text=True).returncode:
        bad.append("block: bash -n")
    return bad


def code_tgz():
    """The files of the block in one tar file: the same bytes every time (stored, not compressed, so that no version of zlib plays a part)."""
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w", format=tarfile.USTAR_FORMAT) as tf:
        for name in code_of(NOW):
            data, ti = (ROOT / name).read_bytes(), tarfile.TarInfo(name)
            ti.size, ti.mtime, ti.mode = len(data), TAR_MTIME, 0o644
            tf.addfile(ti, io.BytesIO(data))
    data, out = buf.getvalue(), bytearray(b"\x1f\x8b\x08\x00\x00\x00\x00\x00\x00\xff")
    for at in range(0, len(data), 65535):
        part = data[at:at + 65535]
        out += bytes([at + 65535 >= len(data)]) + struct.pack("<HH", len(part), len(part) ^ 0xFFFF) + part
    return bytes(out + struct.pack("<II", zlib.crc32(data) & 0xFFFFFFFF, len(data) & 0xFFFFFFFF))


def of_commit(commit, name):
    """A file as it stands in a commit; None where git cannot tell."""
    r = subprocess.run(["git", "-C", str(ROOT), "show", f"{commit}:{name}"], capture_output=True) if shutil.which("git") else None
    return r.stdout if r is not None and r.returncode == 0 else None


def check_code():
    """The code of the block = the files of this tree; and, where git can tell, of every block = that of the commit it reads."""
    bad = [f"{name}: not the fingerprint in CODE_NOW" for name, want in code_of(NOW).items() if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != want]
    for stage, commit in COMMITS.items():
        if shutil.which("git") and subprocess.run(["git", "-C", str(ROOT), "cat-file", "-e", commit], capture_output=True).returncode == 0:
            bad += [f"{name}: commit {commit[:9]} has another file than block {stage} wants" for name, want in code_of(stage).items() if hashlib.sha256(of_commit(commit, name) or b"").hexdigest() != want]
    return bad


def with_fingerprint(guide, md5):
    """run.md names the block it is for: 'block2c.txt md5 ..'."""
    return re.sub(rf"(`block{NOW}\.txt` md5 `)[0-9a-f]{{32}}(`)", rf"\g<1>{md5}\g<2>", guide)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="compare with the files instead of writing them")
    ap.add_argument("--make-code-tgz", type=Path, default=None, metavar="P", help="write the code as one tar file")
    ap.add_argument("--tiny", type=Path, default=None, metavar="FOLDER", help="write tiny blocks for a trial on this machine")
    a = ap.parse_args(argv)
    bad = check_code()
    if a.make_code_tgz is not None and not bad:
        a.make_code_tgz.write_bytes(code_tgz())
        print(f"wrote {a.make_code_tgz} · {len(code_of(NOW))} files · sha256 {hashlib.sha256(code_tgz()).hexdigest()}")
        return 0
    tiny, guide = a.tiny is not None, FOLDER / "run.md"
    bad += lint_block(tiny) + [f"{q}: not as it was pasted" for q, md5 in PASTED.items() if hashlib.md5((FOLDER / q).read_bytes()).hexdigest() != md5]
    if not bad:
        text, p = block(tiny), (a.tiny or FOLDER) / f"block{NOW}.txt"
        md5 = hashlib.md5(text.encode()).hexdigest()
        said = guide.read_text(encoding="utf-8")
        if not tiny and with_fingerprint(said, md5) != said:
            if a.check:
                bad.append(f"run.md names another {p.name}: python3 scripts/make_suyoung_3d_engine_gpu2_blocks.py")
            else:
                guide.write_text(with_fingerprint(said, md5), encoding="utf-8")
        if a.check:
            if not p.is_file() or p.read_text(encoding="utf-8") != text:
                bad.append(f"{p.name} is stale: python3 scripts/make_suyoung_3d_engine_gpu2_blocks.py")
        else:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding="utf-8")
        print(f"{'read' if a.check else 'wrote'}: {p.name} · {text.count(chr(10))} lines · {len(text.encode())} bytes · md5 {md5}")
    for q in bad:
        print("NOT RIGHT:", q)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
