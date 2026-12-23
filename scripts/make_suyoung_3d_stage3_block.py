#!/usr/bin/env python3
"""The paste-in block of stage 3 of the Suyoung 3D engine (the yield value of SE from pressed pure-SE beds), and the plan it runs.  DEVELOPMENT_DATA_ONLY, physics_result false.
Never submits anything.

    python3 scripts/make_suyoung_3d_stage3_block.py                    write block3.txt, and its fingerprint into run.md
    python3 scripts/make_suyoung_3d_stage3_block.py --firm             the same for the second variant, block3_firm.txt: the servo of the hold twice as firm (FIRM below)
    python3 scripts/make_suyoung_3d_stage3_block.py --check            exit 1 when one of the two blocks is stale or breaks a rule
    python3 scripts/make_suyoung_3d_stage3_block.py --make-code-tgz P  the engine as one tar file (for a machine that cannot read the repository)
    python3 scripts/make_suyoung_3d_stage3_block.py --tiny KIND FOLDER the same block with tiny beds on the processor (trial without a cluster; KIND: value, leaves)

The registered numbers (docs/reviews/suyoung_3d_stage3_pure_se_20261223/registration_draft.md) stand here once: the runner reads them from plan.json, the judge compares what comes back
with them.  The block is made like block 2c of GPU stage 2 (scripts/make_suyoung_3d_engine_gpu2_blocks.py): it writes four files into its run folder, looks at their fingerprints and
only checks; the engine comes from the public repository at the commit named here, or from the tar file; both ways every file must have its fingerprint.  Its rules are those of that block.
The engine is that of block 2c, file for file: the one that met the lines of the known problems on the card on 2026-12-23.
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
HOURS, DISK_GB, MEMORY_MIB = 24, 40, 18000          # time limit of a job; free disk; free memory of the card before the start (the largest pool asked for: 16 GB, fields 12.2 GB)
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
ROOM = {8: dict(colours=23, list_fraction=0.8), 12: dict(colours=15, list_fraction=0.6), 16: dict(colours=12, list_fraction=0.45)}
POOL_GB = dict(p1=12, p2=12, p3=12, small=8, wide=16, tall=12)
SERVO_MEAN_FRAMES = 10                              # the servo of the hold looks at the mean over about so many frames of 20 steps; 1 = the last frame alone, as the engine does (it can clatter: trial.md 4)
LOST_SHARE = 0.03                                   # so many of its surface points a run may lose before it stops (the engine: 0.001); so many taken away on purpose did not change a pilot bed (trial.md 4-6)
POROSITY_AT_30_MPA, HOLD_STEPS_10_UM_12_CELLS = 42.0, 95_000                                                 # for the time table alone [estimates]
# The second variant, prepared for the first author to choose from before any result (registration_draft.md 13): twice as firm, and the mean over twice as many frames, without which a
# servo so firm is not safe from clattering (hold_model.py).  One runner, one folder, other numbers in the plan.  hold_steps: for the time table alone [estimate].
FIRM = dict(block="block3_firm.txt", times=2.0, mean_frames=20, hold_steps=62_000, words="둘째 안 · 유지의 되먹임 두 배 (1 % 모자라면 Mach 2 × 10⁻⁴ · 스무 프레임쯤의 평균)")


def memory_gb(p, pack, cells):
    """GB of the fields of a bed, counted from the shapes (memory_estimate of the engine, with the fields of the fixed transfer: 56 bytes per node and colour)."""
    k, q, cells = p["packs"][pack], p["beds"][f"{pack}@{cells}"], int(cells)
    height = math.ceil(k["n"] * math.pi / 6 / (p["start_solid"] * k["side_um"] ** 2)) + 1
    pts, marks = k["n"] * (0.5 * cells) ** 3 * 4.0 / 3.0 * math.pi * 8.0, k["n"] * (0.5 * cells) ** 2 * 4.0 * math.pi / 0.49
    layer = (k["side_um"] * cells) ** 2
    return (pts * 112.0 + marks * 28.0 + layer * (height * cells + 12) * (56.0 * q["colours"] + 4.0) + q["list_fraction"] * layer * (height * cells + 0.5 * cells + 3) * (32.0 + 2.5 * 72.0 + 2 * 76.0)) / 1e9


def bed_numbers(pack, cells, k, hold=HOLD_STEPS_10_UM_12_CELLS):
    """Room and rough time of one bed: steps from the way of the lid, time per step from block 1 (2.0 + 3.65 ms per million points) x what the fixed engine costs more."""
    solid = k["n"] * math.pi / 6 / k["side_um"] ** 2
    start, slow, end = solid / 0.30, solid / (1 - POROSITY_AT_30_MPA / 100), solid / (1 - 0.115)
    fast = 0.2 / cells * 0.01                                                                                  # um per step at Mach 0.01
    million = k["n"] * math.pi / 6 * 8 * cells ** 3 / 1e6
    round_ = lambda q: int(round(q, -3))
    return dict(ROOM[cells], pool_gb=POOL_GB[pack], points_m=round(million, 2), steps_load=round_((start - slow) / fast + (slow - end) / (0.5 * fast)), steps_half_more=round_((slow - end) / (0.5 * fast)),
                steps_hold=round_(hold * end / 10.0 * cells / 12), ms=round(SLOWER * (2.0 + 3.65 * million), 1), porosity_at_slow_pct=POROSITY_AT_30_MPA)


def plan(tiny=None, firm=False):
    """tiny: None, or the kind of a trial on this machine (see make_tiny).  firm: the second variant (see FIRM)."""
    lids = dict(main=dict(mach=0.01, slow_at=0.10, slow_factor=0.5, servo_kp=2.0),                             # Mach 0.01 up to 30 MPa, then 0.005; in the hold 1 % short -> Mach 1e-4
                half=dict(mach=0.01, slow_at=0.10, slow_factor=0.25, servo_kp=4.0))                            # after 30 MPa Mach 0.0025; the way there and the hold as they are
    beds = {f"{q}@{c}": bed_numbers(q, c, PACKS[q], *([FIRM["hold_steps"]] if firm else [])) for q, c in (("p1", 12), ("p2", 12), ("p3", 12), ("small", 12), ("small", 16), ("p1", 8), ("wide", 8), ("tall", 8))}
    out = dict(label=LABEL, physics_result=False, stage=STAGE, arch="cuda", threads=None, versions=VERSIONS, memory_mib=MEMORY_MIB, disk_gb=10, code=dict(commit=COMMIT, files=dict(CODE)), env=dict(TI_FAST_MATH="0"),
               engine=dict(contact_rule="simultaneous", touch_rule="local_gap", wall_touch_rule="local_gap", transfer="double"), pace=dict(beat_s=60, poll_s=60, lost_s=900), state_every_steps=10000,
               start_solid=0.30, target_gpa=0.30, damp_hold=0.05, hold_most=200000, servo_mean_frames=SERVO_MEAN_FRAMES, lost_share=LOST_SHARE, still=dict(steps=10000, pressure_mpa=[297, 303], apart_mpa=3, porosity_pct=0.1), cut_um=2.0, lids=lids, packs={k: dict(v) for k, v in PACKS.items()},
               beds=beds, walk=dict(grid=list(GRID), goal_pct=11.5, mu=0.5, cells=12, first="p1", tries=2, fall_pct=0.5, mean_pct=[10.5, 12.5], each_pct=[9, 14],
                                    arms=dict(mu05=dict(mu=0.5, start=0.33, packs=["p1", "p2", "p3"], most=len(GRID)), mu00=dict(mu=0.0, start=0.40, packs=["p1"], most=3)),
                                    check_runs=[dict(q) for q in CHECK_RUNS], checks={k: dict(v) for k, v in CHECKS.items()}, guess=dict(yield_gpa=dict(mu05=0.36, mu00=0.43), pct_per_step=8.0)))
    if firm:
        out.update(variant=FIRM["words"], servo_mean_frames=FIRM["mean_frames"])
        for q in lids.values():
            q["servo_kp"] *= FIRM["times"]
    return out if tiny is None else make_tiny(out, tiny)


TINY_PACKS = dict(                                  # beds of 8 to 18 grains, four cells across a grain: they take half a minute on one processor thread
    p1=dict(n=8, side_um=2.0, seed=1), p2=dict(n=8, side_um=2.0, seed=2), p3=dict(n=8, side_um=2.0, seed=3), small=dict(n=8, side_um=2.0, seed=4), wide=dict(n=18, side_um=3.0, seed=2), tall=dict(n=16, side_um=2.0, seed=1))


def make_tiny(p, kind):
    """The same plan with tiny beds on one processor thread, for a trial without a cluster.  Its numbers mean nothing: the beds are one or two grains high, the lid is as fast as the
    engine's clock lets it, it stands still after 200 steps, windows and lines are wide.  kind: 'value': the walk ends with one; 'leaves': the goal lies beyond the grid."""
    import suyoung_3d_stage3_run as rn
    cells = {8: 4, 12: 4, 16: 5}
    p.update(label=p["label"] + f" / TINY_TRIAL {kind}", arch="cpu", threads=1, memory_mib=0, disk_gb=0, state_every_steps=400, hold_most=6000, cut_um=0.3, still=dict(steps=200, pressure_mpa=[270, 330], apart_mpa=30, porosity_pct=1.5),
             pace=dict(beat_s=0.5, poll_s=1.0, lost_s=20.0), packs={k: dict(q, sha256=rn.pack_sha256(rn.grains(q["n"], q["side_um"], q["seed"], p["start_solid"])[0])) for k, q in TINY_PACKS.items()})
    for q in p["lids"].values():
        q["mach"] = 0.018
    w = p["walk"]
    w.update(goal_pct=10.0, cells=cells[12], check_runs=[dict(q, cells=cells[q["cells"]]) for q in w["check_runs"]], mean_pct=[5, 18], each_pct=[1, 25], fall_pct=3.0)
    for q in w["checks"].values():
        q["line_pct"] = 15.0
    if kind == "leaves":
        w.update(grid=w["grid"][:4], goal_pct=30.0)
        w["arms"]["mu05"]["most"] = 4
    p["beds"] = {f"{q}@{c}": dict(colours=TINY_PACKS[q]["n"], list_fraction=0.5 if q == "p2" else 2.0, pool_gb=1, points_m=0.002, steps_load=4000, steps_half_more=1500, steps_hold=600, ms=5.0, porosity_at_slow_pct=50.0)
                 for q in TINY_PACKS for c in sorted(set(cells.values()))}                                      # too little room for the lists of p2 on purpose: the runner has to give more
    return p


def plan_text(p):
    """JSON with one line per entry, so that a plan can be read."""
    line = lambda q: json.dumps(q, ensure_ascii=False)
    many = lambda k, v: "{\n" + ",\n".join(f"  {line(i)}: {line(q)}" for i, q in v.items()) + "\n }" if k in ("walk", "packs", "beds", "lids") else line(v)
    return "{\n" + ",\n".join(f" {line(k)}: {many(k, v)}" for k, v in p.items()) + "\n}\n"


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------
# The block
# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------

SAID = "순수 SE 침대를 300 MPa 로 눌러 뚜껑이 멈춘 때의 안쪽 기공이 11.5 % 가 되는 항복을 찾는다.  걷기 (격자 한 칸씩 · 충전 셋) → 곧게 이은 값 → 그 값으로 확인 → 자격 다섯.  무엇을 돌지는 잡이 읽은 값을 보고 스스로 정한다"


def fill(text, tiny=None, firm=False):
    """The marks @@NAME@@ of tool and job."""
    marks = dict(JOBNAME=JOBNAME, DIR=RUN_FOLDER, TIME=f"{HOURS:02d}:00:00", TIME_S=HOURS * 3600, DISK_GB=1 if tiny else DISK_GB, COMMIT=COMMIT, CODE_TGZ=CODE_TGZ, CODE_TGZ_SHA256=hashlib.sha256(code_tgz()).hexdigest(),
                 PINS="\n".join(f"{v}  {k}" for k, v in CODE.items()), PYTHON=VERSIONS[0], NUMPY=VERSIONS[1], TAICHI=VERSIONS[2], SAID=SAID + (f".  {FIRM['words']}" if firm else ""), **{f"LINKS{k}": v for k, v in LINKS.items()})
    out = re.sub(r"@@([A-Z0-9_]+)@@", lambda m: str(marks[m.group(1)]), text)
    if "@@" in out:
        raise ValueError("a mark is left")
    return out


def files(tiny=None, firm=False):
    """Everything the block writes: {name: text}."""
    return {"s3_tool.sh": fill((FOLDER / "s3_tool.sh").read_text(encoding="utf-8"), tiny, firm), "s3_job.sh": fill((FOLDER / "s3_job.sh").read_text(encoding="utf-8"), tiny, firm), "s3_run.py": RUNNER.read_text(encoding="utf-8"),
            "plan.json": plan_text(plan(tiny, firm))}


def lint(name, text):
    """What is wrong with one of the files, by the rules of block 2c (which knows its own job file by name)."""
    bad = [q.replace("gpu2_job.sh", name) for q in two.lint("gpu2_job.sh" if name == "s3_job.sh" else name, text)]
    return bad + ([f"{name}: end mark of a file inside"] if re.search(r"^S3_\w+_END$", text, re.M) else [])


def block(tiny=None, firm=False):
    """The text to paste."""
    d = RUN_FOLDER
    lines = ["set +H",
             "S3_REPO='<계정>/<저장소>'",
             f"# 수영 3D 엔진 단계 ③ · 순수 SE 의 항복{' · 둘째 안 (되먹임 두 배)' if firm else ''} — 파일 넷을 쓰고 지문이 맞을 때만 점검한다 (내지 않는다 · 내는 줄은 따로) · 개발 자료",
             f"# 윗줄 = 공개 저장소 이름 (코드를 정해 둔 커밋에서 받는다).  채우지 않으면 홈에 올린 {CODE_TGZ} 를 쓴다",
             f'S3_DIR="$HOME/{d}"',
             'mkdir -p "$S3_DIR/logs"']
    gate = []
    for name, text in files(tiny, firm).items():
        end, body = "S3_" + re.sub(r"\W", "_", name).upper() + "_END", text
        if text.startswith("#" + BANG):
            first, body = text.split("\n", 1)
            lines += [f"printf '#\\041{first[2:]}\\n' > \"$S3_DIR/{name}\"", f"cat >> \"$S3_DIR/{name}\" <<'{end}'"]
        else:
            lines += [f"cat > \"$S3_DIR/{name}\" <<'{end}'"]
        lines += [body + end]
        gate.append(f"{hashlib.md5(text.encode()).hexdigest()}  {name}")
    lines += ["S3_SUMS='" + "\n".join(gate) + "'",
              'if (cd "$S3_DIR" && printf \'%s\\n\' "$S3_SUMS" | md5sum -c --quiet -) > /dev/null 2>&1; then printf \'%s\\n\' "$S3_REPO" > "$S3_DIR/code_source.txt"; bash "$S3_DIR/s3_tool.sh" check; '
              'else echo "⛔ 붙여넣기가 깨짐 (지문 다름) — 아무것도 하지 않음.  블록을 처음부터 다시 붙이기"; fi']
    return "\n".join(lines) + "\n"


def lint_block(tiny=None, firm=False):
    text = block(tiny, firm)
    bad = [q for name, t in files(tiny, firm).items() for q in lint(name, t)] + [f"block: {q}" for q in two.private(text)]
    if not text.startswith("set +H\n") or BANG in text or "\t" in text or "\r" in text:
        bad.append("block: first line, exclamation mark, tab or carriage return")
    if shutil.which("bash") and subprocess.run(["bash", "-n"], input=text, capture_output=True, text=True).returncode:
        bad.append("block: bash -n")
    return bad


def code_tgz():
    """The engine files in one tar file: the same bytes every time (stored, not compressed, so that no version of zlib plays a part)."""
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w", format=tarfile.USTAR_FORMAT) as tf:
        for name in CODE:
            data, ti = (ROOT / name).read_bytes(), tarfile.TarInfo(name)
            ti.size, ti.mtime, ti.mode = len(data), two.TAR_MTIME, 0o644
            tf.addfile(ti, io.BytesIO(data))
    data, out = buf.getvalue(), bytearray(b"\x1f\x8b\x08\x00\x00\x00\x00\x00\x00\xff")
    for at in range(0, len(data), 65535):
        part = data[at:at + 65535]
        out += bytes([at + 65535 >= len(data)]) + struct.pack("<HH", len(part), len(part) ^ 0xFFFF) + part
    return bytes(out + struct.pack("<II", zlib.crc32(data) & 0xFFFFFFFF, len(data) & 0xFFFFFFFF))


def check_code():
    """The engine of the block = the files of this tree, and, where git can tell, those of the commit it reads."""
    bad = [f"{name}: not the fingerprint in CODE" for name, want in CODE.items() if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != want]
    if shutil.which("git") and subprocess.run(["git", "-C", str(ROOT), "cat-file", "-e", COMMIT], capture_output=True).returncode == 0:
        bad += [f"{name}: commit {COMMIT[:9]} has another file" for name, want in CODE.items() if hashlib.sha256(two.of_commit(COMMIT, name) or b"").hexdigest() != want]
    return bad


def with_fingerprint(guide):
    """run.md names the blocks it is for, their plans and the runner in both: `block3.txt` md5 `..` and so on."""
    parts, others = files(), files(firm=True)
    for name, kind, text in ((f"`{BLOCK}` md5", "md5", block()), ("`plan.json` sha256", "sha256", parts["plan.json"]), ("`s3_run.py` sha256", "sha256", parts["s3_run.py"]),
                             (f"`{FIRM['block']}` md5", "md5", block(firm=True)), ("`plan.json` 둘째 안 sha256", "sha256", others["plan.json"])):
        guide = re.sub(rf"({re.escape(name)} `)[0-9a-f]+(`)", rf"\g<1>{hashlib.new(kind, text.encode()).hexdigest()}\g<2>", guide)
    return guide


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="compare with the files instead of writing them (both variants)")
    ap.add_argument("--firm", action="store_true", help="the second variant: the servo of the hold twice as firm")
    ap.add_argument("--make-code-tgz", type=Path, default=None, metavar="P", help="write the engine as one tar file")
    ap.add_argument("--tiny", nargs=2, default=None, metavar=("KIND", "FOLDER"), help="write the block of a trial on this machine")
    a = ap.parse_args(argv)
    bad = check_code()
    if a.make_code_tgz is not None and not bad:
        a.make_code_tgz.write_bytes(code_tgz())
        print(f"wrote {a.make_code_tgz} · {len(CODE)} files · sha256 {hashlib.sha256(code_tgz()).hexdigest()}")
        return 0
    kind, guide = a.tiny[0] if a.tiny else None, FOLDER / "run.md"
    for firm in (False, True) if a.check and not a.tiny else (a.firm,):
        bad += one_block(a, kind, guide, firm) if not bad else []
    for q in bad:
        print("NOT RIGHT:", q)
    return 1 if bad else 0


def one_block(a, kind, guide, firm):
    """Writes one of the blocks (or compares it with its file).  Returns what is not right."""
    bad = lint_block(kind, firm)
    if not bad:
        name = FIRM["block"] if firm else BLOCK
        text, f = block(kind, firm), (Path(a.tiny[1]) if a.tiny else FOLDER) / name
        md5 = hashlib.md5(text.encode()).hexdigest()
        said = guide.read_text(encoding="utf-8") if guide.is_file() else ""
        if kind is None and with_fingerprint(said) != said:
            if a.check:
                bad.append("run.md names other blocks: python3 scripts/make_suyoung_3d_stage3_block.py")
            else:
                guide.write_text(with_fingerprint(said), encoding="utf-8")
        if a.check:
            if not f.is_file() or f.read_text(encoding="utf-8") != text:
                bad.append(f"{name} is stale: python3 scripts/make_suyoung_3d_stage3_block.py" + (" --firm" if firm else ""))
        else:
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(text, encoding="utf-8")
        print(f"{'read' if a.check else 'wrote'}: {f.name} · {text.count(chr(10))} lines · {len(text.encode())} bytes · md5 {md5}")
    return bad


if __name__ == "__main__":
    sys.exit(main())
