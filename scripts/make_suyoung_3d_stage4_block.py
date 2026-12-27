#!/usr/bin/env python3
"""The paste-in block of stage 4 of the Suyoung 3D engine (how many cells across an SE grain are enough, judged by the load share of AM inside the bed), and the plan it runs.
DEVELOPMENT_DATA_ONLY, physics_result false.  Never submits anything.

    python3 scripts/make_suyoung_3d_stage4_block.py                        write block4.txt, and its fingerprint into run.md
    python3 scripts/make_suyoung_3d_stage4_block.py --check                exit 1 when the block is stale or breaks a rule
    python3 scripts/make_suyoung_3d_stage4_block.py --from-stage3 J        the two yield values from judge_stage3.json (scripts/suyoung_3d_stage3_judge.py --save), into fill.json
    python3 scripts/make_suyoung_3d_stage4_block.py --commit C             the commit from which the cluster takes the code, into fill.json (its files must be those of this tree)
    python3 scripts/make_suyoung_3d_stage4_block.py --make-code-tgz P      the code as one tar file (for a machine that cannot read the repository)
    python3 scripts/make_suyoung_3d_stage4_block.py --tiny KIND FOLDER     the same block with tiny beds on the processor (trial without a cluster; KIND: wide, tight, full)

The registered numbers (docs/reviews/suyoung_3d_stage4_grid_20261224/registration_draft.md) stand here once: the runner reads them from plan.json, the judge compares what comes back with
them.  Lid programs, stop rule, servo and the line for lost surface points are those of stage 3 as it was sealed on 2026-12-24 (its second variant, scripts/make_suyoung_3d_stage3_block.py),
so that the yield value found there keeps its meaning; the files of stage 3 used here must be those of its seal.
What stage 3 has to fill in, and the commit, stand in fill.json: as long as the yield is blank the block can be pasted and checks, but starts nothing.
The block writes four short files into its run folder; the code (the engine of block 2c, the runner of stage 3, the runner of stage 4) comes from the public repository at the commit of
fill.json, or from the tar file; both ways every file must have its fingerprint.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import math
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import tarfile
import zlib

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import make_suyoung_3d_engine_gpu2_blocks as two  # noqa: E402  (rules of a block)
import make_suyoung_3d_stage3_block as three  # noqa: E402  (engine, lid program, stop rule)
import suyoung_3d_stage3_run as s3  # noqa: E402
import suyoung_3d_stage4_run as rn  # noqa: E402

ROOT = HERE.parent
FOLDER = ROOT / "docs/reviews/suyoung_3d_stage4_grid_20261224"
LABEL = "DEVELOPMENT_DATA_ONLY / SUYOUNG3D_STAGE4_GRID"
BANG = chr(33)
STAGE, JOBNAME, RUN_FOLDER, BLOCK = "4", "am4", "suyoung3d_stage4_grid_20261224", "block4.txt"
CODE_TGZ = "stage4_code.tgz"
ENGINE, RUNNER, RUNNER_3 = three.ENGINE, "scripts/suyoung_3d_stage4_run.py", "scripts/suyoung_3d_stage3_run.py"
VERSIONS = three.VERSIONS
HOURS, DISK_GB, MEMORY_MIB = 24, 80, 23000          # time limit of a job; free disk (two cards at the worst moment: test_the_disk); free memory of the card before the start (an idle one had 24,135)
LINKS = {1: 6, 2: 4, 3: 3}                          # jobs of 24 hours that follow each other in one line, by the number of lines (one card is the usual case)
SEAL = three.FOLDER / "SEAL.sha256"                 # stage 3 as it was sealed

BOX = dict(lx_um=20.0, ly_um=20.0, lz_um=18.0, d_am_um=6.0, d_se_um=1.0, am_wt_frac=0.80, n_am_target=16, dens_gen="lab20261014")           # the registered bed of Wave 1F to 1H
PACKS = dict(                                       # sha256 of the grain places: the pins of Wave 1H
    s101=dict(seed=101, n_am=16, n_se=2555, sha256="60db4631a7c5ad7dd25ceee275b4b3ae7f901d59349014d1583edbccf68bb23c"),
    s202=dict(seed=202, n_am=16, n_se=2555, sha256="99f8d3601eb82bd3646490025cf2d06a758e9712cca34eb153d7509fb842ce68"))
SOLID_UM = 3147.352 / 400.0                         # height of the bed without pores
COUNTED = {8: dict(points=12802895, marks=1286457, grid=[160, 160, 158], lid_cells=149), 12: dict(points=43276147, marks=2892612, grid=[240, 240, 232], lid_cells=223),
           14: dict(points=69020179, marks=3935459, grid=[280, 280, 269], lid_cells=260)}               # the same numbers for both packings (counted, below)
# room of the first start.  8 cells: as in block 2c.  12 and 14: the poured beds need 2 + 6 and 2 + 5 colours and lists of 0.07 (trial.md).  lists_later: when the engine starts again on a lower
# grid, if the card has the room.  pool_gb: the fields may take 1 GB less than that, and where nothing is to spare all of it: a card of 24 GiB, less 2.5 GB for the largest array of 14 cells on
# its way to the disk, less what CUDA keeps, leaves 22
ROOM = {8: dict(colours=[8, 18], list_fraction=0.35, lists_later=0.35, pool_gb=12), 12: dict(colours=[6, 11], list_fraction=0.35, lists_later=0.35, pool_gb=22), 14: dict(colours=[3, 7], list_fraction=0.15, lists_later=0.22, pool_gb=22)}
# The lines of registration_draft.md 3 and 4, each once.  left_over, se_part, friction, speed: so much is still inside; scatter, old: smaller than that.  repeats_lost: so many repeats may be
# missing; few_grains: so many grains are few; mean: half width of the 95 % interval of the mean of the packings (5, 8 or a larger box where three do not do)
LINES = dict(left_over=0.05, scatter=0.016, repeats_lost=2, old=dict(share=0.05, solid=0.01), friction=dict(share=0.05, solid=0.01), speed=dict(share=0.025, solid=0.005), se_part=0.10, few_grains=5, mean=0.05)
GRIDS = [8, 12, 14]                                 # cells across an SE grain; the finest one only shows what is left over on the two others
MS_8, SLOWER_TO_THE_END = 98.8, 1.46                # ms per step at 8 cells, measured over whole runs (block 2c); how much slower that is than the formula from its first steps
# Before the plan begins the largest bed is tried on, for some five minutes: does it fit on the card?  run: whose bed; steps: so many of them (20 s for the bed, one to two minutes for the compiler,
# 141 s for these steps); again: how often it is done once more when it broke for another reason than the card; most_s: a trial that takes longer is stopped; slower: of its time per step to that of a whole run
FIT = dict(run="s202_c14", steps=400, again=2, most_s=1800, slower=SLOWER_TO_THE_END)
POROSITY_AT_30_MPA, POROSITY_AT_THE_END, HOLD_STEPS_12 = 43.0, 20.0, 58_000                                                    # for the time table alone [estimates from a pilot bed, trial.md 3]


def fill_in():
    return json.loads((FOLDER / "fill.json").read_text(encoding="utf-8"))


def step_ratio():
    """Steps of a bed with AM for one step of pure SE: the pressure wave of AM is faster and shortens the step."""
    wave = lambda e, nu, rho: math.sqrt(e * (1 - nu) / ((1 + nu) * (1 - 2 * nu)) / rho)
    return wave(140.0, 0.25, 4.85 / 1.64) / wave(22.06, 0.36, 1.0)


def same_time(steps, cells):
    """So many steps of the main bed of stage 3 (pure SE, 12 cells) in steps of a bed with AM on so many cells, in whole frames."""
    return 20 * round(steps * step_ratio() * cells / 12 / 20)


def bed_numbers(cells):
    """What one bed needs, and its rough time: steps from the way of the lid; time per step at 8 cells as measured, else from block 1 (2.0 + 3.65 ms per million points) x what the fixed engine
    costs more x how much slower a whole run is than its first steps.  steps_half_more: what the lid of half the speed needs on top."""
    q = COUNTED[cells]
    way = 0.2 / cells * 0.01 / step_ratio()                                                                    # um per step at Mach 0.01
    start, slow, end = 18.02, SOLID_UM / (1 - POROSITY_AT_30_MPA / 100), SOLID_UM / (1 - POROSITY_AT_THE_END / 100)
    thousands = lambda steps: int(round(steps, -3))
    ms = MS_8 if cells == 8 else SLOWER_TO_THE_END * three.SLOWER * (2.0 + 3.65 * q["points"] / 1e6)
    return dict(q, **ROOM[cells], bodies=2571, solid_um=round(SOLID_UM, 5), um_per_step=way, porosity_at_slow_pct=POROSITY_AT_30_MPA, porosity_end_pct=POROSITY_AT_THE_END,
                steps_load=thousands((start - slow) / way + (slow - end) / (0.5 * way)), steps_half_more=thousands((slow - end) / (0.5 * way)), steps_hold=thousands(HOLD_STEPS_12 * cells / 12), ms=round(ms, 1))


def the_runs(yields):
    """The fourteen runs of registration_draft.md 2 in the order in which the cards take them: after the first four the outline of the answer is there.  mu: friction between SE grains, mu_am: of
    the pairs with AM in them; sy: the yield that stage 3 found for that mu; shift: so many cells further in x and in y; lid: program of stage 3 (half: half as fast after 30 MPa)."""
    def spec(run, mu=0.5, mu_am=0.5, shift=(0.0, 0.0), lid="main"):
        pack, cells = run.split("_")[:2]
        return dict(run=run, pack=pack, cells=int(cells[1:]), mu=mu, mu_am=mu_am, sy=yields["mu05" if mu else "mu00"], shift=list(shift), lid=lid)
    out = [spec("s202_c8"), spec("s101_c8"), spec("s202_c12"), spec("s101_c12"),
           spec("s202_c8_x", shift=(0.5, 0.0)), spec("s202_c8_y", shift=(0.0, 0.5)), spec("s202_c8_xy", shift=(0.5, 0.5)), spec("s101_c8_xy", shift=(0.5, 0.5)),
           spec("s202_c8_mu00", mu=0.0), spec("s202_c8_am025", mu_am=0.25), spec("s202_c8_slow", lid="half"), spec("s202_c14"), spec("s202_c12_xy", shift=(0.5, 0.5)), spec("s101_c14")]
    return [q for q in out if q["mu"] or yields["mu00"] is not None or yields["mu05"] is None]                  # no value for friction 0 out of stage 3: no such run


def code_files():
    """{path: sha256} of everything the cluster runs: the engine of block 2c by its registered fingerprints, the two runners as they stand in this tree."""
    return dict(three.CODE, **{q: hashlib.sha256((ROOT / q).read_bytes()).hexdigest() for q in (RUNNER_3, RUNNER)})


def plan(tiny=None):
    """tiny: None, or the kind of a trial on this machine (make_tiny).  hold_steps: the longest hold, as long as that of stage 3, in steps of 6 cells per SE: so the engine counts them."""
    f = fill_in()
    of3, yields = three.plan(firm=True), dict(mu05=f["mu05"], mu00=f["mu00"])
    out = dict(label=LABEL, physics_result=False, stage=STAGE, arch="cuda", threads=None, versions=VERSIONS, memory_mib=MEMORY_MIB, disk_gb=30, code=dict(commit=f["commit"], files=code_files()), env=dict(TI_FAST_MATH="0"),
               engine=dict(of3["engine"]), pace=dict(of3["pace"]), state_every_steps=10000, target_gpa=of3["target_gpa"], damp_hold=of3["damp_hold"], lost_share=of3["lost_share"], servo_mean_frames=of3["servo_mean_frames"],
               lids={k: dict(of3["lids"][k]) for k in ("main", "half")}, lid_of=f"봉인한 단계 ③ · {of3['variant']}", hold_steps=of3["hold_most"] * 6 // 12,
               still={str(c): dict(of3["still"], steps=same_time(of3["still"]["steps"], c)) for c in GRIDS}, read_if=dict(recount=0.001, inside=0.01), map_voxel_um=0.125, pairs_within=1.2, yield_gpa=yields, yield_from=f["from"], fit=dict(FIT), box=dict(BOX),
               packs={k: dict(v) for k, v in PACKS.items()}, beds={f"{q}@{c}": bed_numbers(c) for q in PACKS for c in GRIDS}, walk=dict(tries=1, grids=list(GRIDS), runs=the_runs(yields), lines=json.loads(json.dumps(LINES))))
    return out if tiny is None else make_tiny(out, tiny)


def counted(box, seed, cells):
    """Points, surface points and grid of a bed, counted from the locked packing (NumPy; a registered bed takes 3 to 5 GB and half a minute): what COUNTED must say."""
    import suyoung_3d_am_benchmark as old
    q = old.prepare_shifted_3way_initial_state(am_model="full_mpm", seed=seed, cells_per_d_se=cells, **box)
    radii = [*q["am_r_box"], *(q["pack"]["se_radii_um"] / box["lx_um"])]
    marks = sum(max(12, int(math.ceil(4.0 * math.pi * r * r / (0.7 * q["dx"]) ** 2))) for r in radii)
    solid = (q["n_am"] * box["d_am_um"] ** 3 + q["n_se"] * box["d_se_um"] ** 3) * math.pi / 6 / (box["lx_um"] * box["ly_um"])
    return dict(points=len(q["pts_all"]), marks=marks, grid=[int(q["nx"]), int(q["ny"]), int(q["nz"])], lid_cells=int(math.ceil(q["z_lid_init"] * q["nx"])), bodies=int(q["n_am"] + q["n_se"]), solid_um=round(solid, 5))


TINY_BOX = dict(lx_um=2.5, ly_um=2.5, lz_um=3.0, d_am_um=1.2, d_se_um=1.0, am_wt_frac=0.80, n_am_target=4, dens_gen="lab20261014")


def make_tiny(p, kind):
    """The same plan with tiny beds on one processor thread, for a trial without a cluster: '8 cells' are 3, '12' are 4, '14' are 5.  Its numbers mean nothing: one or two grains across, a fast lid
    that stands still after 200 steps, wide windows.  kind 'wide': lines so wide that 8 cells will do; 'tight': lines that nothing meets; 'full': as wide, but the finest grid finds no room."""
    import suyoung_3d_am_benchmark as old
    packs, few = {}, {"8": 3, "12": 4, "14": 5}
    for k, seed in (("s101", 4), ("s202", 5)):                                                                   # (not every seed finds room for its grains)
        q = old.generate_composite_3d_packing(**{a: b for a, b in TINY_BOX.items()}, seed=seed)
        packs[k] = dict(seed=seed, n_am=int(q["n_am"]), n_se=int(q["n_se"]), sha256=q["pack_sha256"])
    p.update(label=p["label"] + f" / TINY_TRIAL {kind}", arch="cpu", threads=1, memory_mib=0, disk_gb=0, state_every_steps=400, hold_steps=1500, box=dict(TINY_BOX), packs=packs, yield_gpa=dict(mu05=0.6, mu00=0.7), yield_from="made up",
             pace=dict(beat_s=0.5, poll_s=1.0, lost_s=20.0), still={c: dict(steps=200, pressure_mpa=[250, 350], apart_mpa=60, porosity_pct=2.0) for c in few}, read_if=dict(recount=0.001, inside=0.2), map_voxel_um=0.25)
    for q in p["lids"].values():
        q["mach"] = 0.018
    p["cells"] = few                                                                                         # too little room for colours and lists on purpose: the runner has to give more
    p["beds"] = {f"{k}@{c}": dict(counted(TINY_BOX, packs[k]["seed"], n), colours=[1, 2], list_fraction=0.4, lists_later=0.4, pool_gb=22, um_per_step=0.018 * 0.2 / n / step_ratio(), porosity_at_slow_pct=60.0, porosity_end_pct=40.0, steps_load=3000,
                                  steps_half_more=1500, steps_hold=300, ms=12.0) for k in packs for c, n in few.items()}
    p["walk"]["runs"] = the_runs(p["yield_gpa"])
    p["fit"].update(steps=200, most_s=900)
    if kind == "full":
        for k in packs:
            p["beds"][f"{k}@14"]["pool_gb"] = 1e-4
    wide, pair = not kind == "tight", ("share", "solid")
    much = 9.0 if wide else 1e-6
    p["walk"]["lines"].update(left_over=much, scatter=much, se_part=99.0 if wide else 0.10, mean=much, **{k: {q: much for q in pair} for k in ("old", "friction", "speed")})
    return p


def plan_text(p):
    """JSON with one line per entry, so that a plan can be read."""
    line = lambda q: json.dumps(q, ensure_ascii=False)

    def many(k, v):
        if k == "walk":
            return "{\n" + "".join(f"  {line(i)}: {line(q)},\n" for i, q in v.items() if not i == "runs") + '  "runs": [\n' + ",\n".join(f"   {line(q)}" for q in v["runs"]) + "\n  ]\n }"
        return "{\n" + ",\n".join(f"  {line(i)}: {line(q)}" for i, q in v.items()) + "\n }" if k in ("packs", "beds", "still", "lids") else line(v)
    return "{\n" + ",\n".join(f" {line(k)}: {many(k, v)}" for k, v in p.items()) + "\n}\n"


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------
# The block
# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------

SAID = "충전 둘 (s101 · s202) 을 8 · 12 · 14 칸에서 300 MPa 로 눌러, 뚜껑이 멈춘 때 침대 안쪽에서 AM 이 지는 하중 몫을 읽는다 → 몇 칸이면 되나.  되풀이 다섯 = 격자에서 반 칸 옮긴 침대 · 한 런씩 더 = SE 끼리 마찰 0 · AM 이 낀 마찰 0.25 · 판 절반 속도 · 맨 먼저 5 분쯤 = 14 칸 침대가 카드에 들어가는지"
LAUNCHER = '''"""Hands over to stage 4 (code/scripts/suyoung_3d_stage4_run.py).  The lanes are those of stage 3; they start their children by the name of this file."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "code/scripts"))
import suyoung_3d_stage4_run

sys.exit(suyoung_3d_stage4_run.main(HERE))
'''


def fill(text, tiny=None):
    """The marks @@NAME@@ of tool and job."""
    p = plan()
    marks = dict(JOBNAME=JOBNAME, DIR=RUN_FOLDER, TIME=f"{HOURS:02d}:00:00", TIME_S=HOURS * 3600, DISK_GB=1 if tiny else DISK_GB, COMMIT=p["code"]["commit"], CODE_TGZ=CODE_TGZ, CODE_TGZ_SHA256=hashlib.sha256(code_tgz()).hexdigest(),
                 PINS="\n".join(f"{v}  {k}" for k, v in p["code"]["files"].items()), PYTHON=VERSIONS[0], NUMPY=VERSIONS[1], TAICHI=VERSIONS[2], SAID=SAID, **{f"LINKS{k}": v for k, v in LINKS.items()})
    out = re.sub(r"@@([A-Z0-9_]+)@@", lambda m: str(marks[m.group(1)]), text)
    if "@@" in out:
        raise ValueError("a mark is left")
    return out


def files(tiny=None):
    """Everything the block writes: {name: text}."""
    return {"s4_tool.sh": fill((FOLDER / "s4_tool.sh").read_text(encoding="utf-8"), tiny), "s4_job.sh": fill((FOLDER / "s4_job.sh").read_text(encoding="utf-8"), tiny), "s3_run.py": LAUNCHER, "plan.json": plan_text(plan(tiny))}


def lint(name, text):
    """What is wrong with one of the files, by the rules of block 2c (which knows its own job file by name)."""
    bad = [q.replace("gpu2_job.sh", name) for q in two.lint("gpu2_job.sh" if name == "s4_job.sh" else name, text)]
    return bad + ([f"{name}: end mark of a file inside"] if re.search(r"^S4_\w+_END$", text, re.M) else [])


def block(tiny=None):
    """The text to paste."""
    lines = ["set +H",
             "S4_REPO='<계정>/<저장소>'",
             "# 수영 3D 엔진 단계 ④ · AM 하중 몫과 격자 — 파일 넷을 쓰고 지문이 맞을 때만 점검한다 (내지 않는다 · 내는 줄은 따로) · 개발 자료",
             f"# 윗줄 = 공개 저장소 이름 (코드를 정해 둔 커밋에서 받는다).  채우지 않으면 홈에 올린 {CODE_TGZ} 를 쓴다",
             f'S4_DIR="$HOME/{RUN_FOLDER}"',
             'mkdir -p "$S4_DIR/logs"']
    gate = []
    for name, text in files(tiny).items():
        end, body = "S4_" + re.sub(r"\W", "_", name).upper() + "_END", text
        if text.startswith("#" + BANG):
            first, body = text.split("\n", 1)
            lines += [f"printf '#\\041{first[2:]}\\n' > \"$S4_DIR/{name}\"", f"cat >> \"$S4_DIR/{name}\" <<'{end}'"]
        else:
            lines += [f"cat > \"$S4_DIR/{name}\" <<'{end}'"]
        lines += [body + end]
        gate.append(f"{hashlib.md5(text.encode()).hexdigest()}  {name}")
    lines += ["S4_SUMS='" + "\n".join(gate) + "'",
              'if (cd "$S4_DIR" && printf \'%s\\n\' "$S4_SUMS" | md5sum -c --quiet -) > /dev/null 2>&1; then printf \'%s\\n\' "$S4_REPO" > "$S4_DIR/code_source.txt"; bash "$S4_DIR/s4_tool.sh" check; '
              'else echo "⛔ 붙여넣기가 깨짐 (지문 다름) — 아무것도 하지 않음.  블록을 처음부터 다시 붙이기"; fi']
    return "\n".join(lines) + "\n"


def lint_block(tiny=None):
    text = block(tiny)
    bad = [q for name, t in files(tiny).items() for q in lint(name, t)] + [f"block: {q}" for q in two.private(text)] + [f"{RUNNER}: {q}" for q in two.private((ROOT / RUNNER).read_text(encoding="utf-8"))]
    if not text.startswith("set +H\n") or BANG in text or "\t" in text or "\r" in text:
        bad.append("block: first line, exclamation mark, tab or carriage return")
    if shutil.which("bash") and subprocess.run(["bash", "-n"], input=text, capture_output=True, text=True).returncode:
        bad.append("block: bash -n")
    return bad


def code_tgz():
    """The code in one tar file: the same bytes every time (stored, not compressed, so that no version of zlib plays a part)."""
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w", format=tarfile.USTAR_FORMAT) as tf:
        for name in code_files():
            data, ti = (ROOT / name).read_bytes(), tarfile.TarInfo(name)
            ti.size, ti.mtime, ti.mode = len(data), two.TAR_MTIME, 0o644
            tf.addfile(ti, io.BytesIO(data))
    data, out = buf.getvalue(), bytearray(b"\x1f\x8b\x08\x00\x00\x00\x00\x00\x00\xff")
    for at in range(0, len(data), 65535):
        part = data[at:at + 65535]
        out += bytes([at + 65535 >= len(data)]) + struct.pack("<HH", len(part), len(part) ^ 0xFFFF) + part
    return bytes(out + struct.pack("<II", zlib.crc32(data) & 0xFFFFFFFF, len(data) & 0xFFFFFFFF))


def sealed():
    """{file: sha256} of what is used here of stage 3 as it was sealed: its runner, its plan, its judge, and the engine."""
    seal = dict(reversed(q.split("  ")) for q in SEAL.read_text(encoding="utf-8").splitlines())
    return {q: v for q, v in seal.items() if q.startswith("scripts/")}


def check_code(commit=None):
    """The engine = that of block 2c; stage 3 = as it was sealed; and, where git can tell, all files of the block = those of the commit it reads."""
    commit = commit or fill_in()["commit"]
    bad = [f"{name}: not the engine of block 2c" for name, want in three.CODE.items() if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != want]
    bad += [f"{name}: not the file of the sealed stage 3" for name, want in sealed().items() if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != want]
    if shutil.which("git") and subprocess.run(["git", "-C", str(ROOT), "cat-file", "-e", f"{commit}^{{commit}}"], capture_output=True).returncode == 0:
        bad += [f"{name}: commit {commit[:9]} has another file: commit it, then --commit" for name, want in code_files().items() if hashlib.sha256(two.of_commit(commit, name) or b"").hexdigest() != want]
    return bad


def with_fingerprint(guide):
    """run.md names the block it is for and the commit it reads."""
    parts = files()
    for name, kind, text in ((f"`{BLOCK}` md5", "md5", block()), ("`plan.json` sha256", "sha256", parts["plan.json"])):
        guide = re.sub(rf"({re.escape(name)} `)[0-9a-f]+(`)", rf"\g<1>{hashlib.new(kind, text.encode()).hexdigest()}\g<2>", guide)
    return re.sub(r"(커밋 `)[0-9a-f]{40}(`)", rf"\g<1>{fill_in()['commit']}\g<2>", guide)


def yields_of_stage3(path):
    """(value for friction 0.5, value for friction 0 or None) out of judge_stage3.json.  Friction 0: the straight line between the two walked points around the goal, as the judge says it
    (one packing, not confirmed); None when its arm did not get there."""
    j, beside = json.loads(Path(path).read_text(encoding="utf-8")), Path(path).with_name("judge_stage3.md")
    if not (beside.is_file() and three.FIRM["words"] in beside.read_text(encoding="utf-8")):
        raise SystemExit(f"{beside.name} beside it does not name the sealed variant ({three.FIRM['words']}): the lid program of this stage is that one, and its yield belongs to it")
    if j["ending"] != "VALUE":
        raise SystemExit(f"stage 3 ended with {j['ending']}: there is no yield value to go on with")
    zero, w = j["arms"]["mu00"], three.plan()["walk"]
    if zero["state"] != "BETWEEN":
        return j["value_gpa"], None
    a, b = w["grid"][zero["pair"]], w["grid"][zero["pair"] + 1]
    return j["value_gpa"], s3.between(a, zero["mean"][f"{a:.2f}"], b, zero["mean"][f"{b:.2f}"], w["goal_pct"])


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="compare with the files instead of writing them")
    ap.add_argument("--from-stage3", type=Path, default=None, metavar="J", help="judge_stage3.json: write its yield values into fill.json")
    ap.add_argument("--commit", default=None, metavar="C", help="write the commit the cluster takes the code from into fill.json")
    ap.add_argument("--make-code-tgz", type=Path, default=None, metavar="P", help="write the code as one tar file")
    ap.add_argument("--tiny", nargs=2, default=None, metavar=("KIND", "FOLDER"), help="write the block of a trial on this machine")
    a = ap.parse_args(argv)
    if a.from_stage3 is not None or a.commit is not None:
        new = fill_in()
        if a.from_stage3 is not None:
            one, zero = yields_of_stage3(a.from_stage3)
            new.update(mu05=one, mu00=zero, **{"from": f"judge_stage3.json sha256 {hashlib.sha256(a.from_stage3.read_bytes()).hexdigest()}"})
        if a.commit is not None:
            r = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--verify", f"{a.commit}^{{commit}}"], capture_output=True, text=True)
            if r.returncode:
                raise SystemExit(f"no such commit: {a.commit}")
            new["commit"] = r.stdout.strip()
        (FOLDER / "fill.json").write_text(json.dumps(new, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print("fill.json: " + json.dumps(new, ensure_ascii=False))
    bad = check_code()
    if a.make_code_tgz is not None and not bad:
        a.make_code_tgz.write_bytes(code_tgz())
        print(f"wrote {a.make_code_tgz} · {len(code_files())} files · sha256 {hashlib.sha256(code_tgz()).hexdigest()}")
        return 0
    kind, guide = a.tiny[0] if a.tiny else None, FOLDER / "run.md"
    bad += lint_block(kind) if not bad else []
    if not bad:
        text, f = block(kind), (Path(a.tiny[1]) if a.tiny else FOLDER) / BLOCK
        said = guide.read_text(encoding="utf-8") if guide.is_file() else ""
        if kind is None and with_fingerprint(said) != said:
            if a.check:
                bad.append("run.md names another block: python3 scripts/make_suyoung_3d_stage4_block.py")
            else:
                guide.write_text(with_fingerprint(said), encoding="utf-8")
        if a.check:
            if not f.is_file() or f.read_text(encoding="utf-8") != text:
                bad.append(f"{BLOCK} is stale: python3 scripts/make_suyoung_3d_stage4_block.py")
        else:
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(text, encoding="utf-8")
        print(f"{'read' if a.check else 'wrote'}: {f.name} · {text.count(chr(10))} lines · {len(text.encode())} bytes · md5 {hashlib.md5(text.encode()).hexdigest()}")
    for q in bad:
        print("NOT RIGHT:", q)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
