#!/usr/bin/env python3
"""The paste-in block of stage 3b of the Suyoung 3D engine (the bed of pure SE once more, with the grain sizes of a real powder), and the plan it runs.
DEVELOPMENT_DATA_ONLY, physics_result false.  Never submits anything.

    python3 scripts/make_suyoung_3d_stage3b_block.py                       write block3b.txt, and its fingerprint into run.md
    python3 scripts/make_suyoung_3d_stage3b_block.py --check               exit 1 when the block is stale or breaks a rule
    python3 scripts/make_suyoung_3d_stage3b_block.py --commit C            the commit from which the cluster takes the code, into fill.json (its files must be those of this tree)
    python3 scripts/make_suyoung_3d_stage3b_block.py --make-code-tgz P     the code as one tar file (for a machine that cannot read the repository)
    python3 scripts/make_suyoung_3d_stage3b_block.py --tiny FOLDER         the same block with tiny beds on the processor (trial without a cluster)

The numbers of docs/reviews/suyoung_3d_stage3b_realsize_20261230/registration_draft.md stand here once.  Everything that is not the size of the grains is that of stage 3 as it was sealed on
2026-12-24 (its second variant): engine, lid program, stop rule, servo, time step.  The two yield values are those stage 3 found, out of the file that stage 4 runs on.
The block writes four short files into its run folder; the code comes from the public repository at the commit of fill.json, or from the tar file; both ways every file must have its fingerprint.
paste(), fill() and tar_of() know nothing of this stage: the next one can use them.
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

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import make_suyoung_3d_engine_gpu2_blocks as two  # noqa: E402  (rules of a block)
import make_suyoung_3d_stage3_block as three  # noqa: E402  (engine, lid program, stop rule)

ROOT = HERE.parent
FOLDER = ROOT / "docs/reviews/suyoung_3d_stage3b_realsize_20261230"
STAGE_4 = ROOT / "docs/reviews/suyoung_3d_stage4_grid_20261224/fill.json"       # the two yield values, as the judge of stage 3 wrote them
LABEL = "DEVELOPMENT_DATA_ONLY / SUYOUNG3D_STAGE3B_REAL_SIZES"
BANG = chr(33)
TITLE, STAGE, JOBNAME, RUN_FOLDER = "단계 ③ 덧붙임 · 실제 입도의 전해질", "3b", "se3b", "suyoung3d_stage3b_sizes_20261231"
BLOCK, TOOL, JOB, CODE_TGZ, RETURN = "block3b.txt", "s3b_tool.sh", "s3b_job.sh", "stage3b_code.tgz", "stage3b_return"
RUNNER, RUNNER_3 = "scripts/suyoung_3d_stage3b_run.py", "scripts/suyoung_3d_stage3_run.py"
HOURS, DISK_GB, MEM_GB = 24, 20, 32                 # time limit of a job; free disk; memory of the machine
LINKS = {1: 2, 2: 1, 3: 1}                          # jobs of 24 hours that follow each other in one line, by the number of lines: two runs of about five hours

SIZES = [0.71, 0.80, 0.90, 1.15, 1.46]              # um; 10, 50 and 90 % of the volume of a fine LPSCl powder as measured, and between them the middle in log
PACK = dict(n=1690.901058, grains=2399, aim_um3=885.0, sizes_um=SIZES, side_um=10.0, seed=200003,
            sha256="c1a2b8cedde69cd71816ea64e8a61a97bc7d6b2c80dc12db60e48cf1113c78ef")     # n: so many grains of 1 um have the same volume (for the clock on the screen alone)
# the bed of one size asked for 16 or 17 colours in its runs, where a count in the flattened bed says 9; the same count says 10 for five sizes.  What lacks all the same is given on the way
ROOM = dict(colours=20, list_fraction=0.7)
MEASURED = dict(steps_hold=24000, ms=118.0)         # of the runs of stage 3 in the same box (4.5 to 5.6 hours each): for the time on the screen alone
BAND = {"100": [0.834, 0.911], "200": [0.928, 0.974]}                            # density at 100 and 200 MPa / density at 300: six powders measured under load (loading_shape.md 4)


def fill_in():
    return json.loads((FOLDER / "fill.json").read_text(encoding="utf-8"))


def code_files():
    """{path: sha256} of everything the cluster runs: the engine of block 2c by its registered fingerprints, the two runners as they stand in this tree."""
    return dict(three.CODE, **{q: hashlib.sha256((ROOT / q).read_bytes()).hexdigest() for q in (RUNNER_3, RUNNER)})


def the_runs(yields):
    return [dict(run=f"five_{mu}", pack="five", cells=12, mu=friction, sy=yields[mu], lid="main") for mu, friction in (("mu05", 0.5), ("mu00", 0.0))]


def plan(tiny=False):
    """That of the sealed stage 3 (second variant) with another bed and another walk."""
    q = json.loads(STAGE_4.read_text(encoding="utf-8"))
    yields = dict(mu05=q["mu05"], mu00=q["mu00"])
    p = three.plan(firm=True)
    p.update(label=LABEL, stage=STAGE, disk_gb=8, code=dict(commit=fill_in()["commit"], files=code_files()), lid_of=f"봉인한 단계 ③ · {p.pop('variant')}", yield_gpa=yields, yield_from=q["from"], lids=dict(main=p["lids"]["main"]),
             packs=dict(five=dict(PACK)), beds={"five@12": dict(three.bed_numbers("p1", 12, three.PACKS["p1"], three.FIRM["hold_steps"]), **ROOM, **MEASURED)}, walk=dict(tries=1, goal_pct=11.5, band=BAND, runs=the_runs(yields)))
    return make_tiny(p) if tiny else p


def make_tiny(p):
    """The same plan with a tiny bed on one processor thread, for a trial without a cluster.  Its numbers mean nothing."""
    import suyoung_3d_stage3b_run as rn
    k = dict(n=8.0, aim_um3=4.2, sizes_um=[0.8, 1.0, 1.2], side_um=2.0, seed=3)
    c, r, _ = rn.grains(k, p["start_solid"])
    p.update(label=p["label"] + " / TINY_TRIAL", arch="cpu", threads=1, memory_mib=0, disk_gb=0, state_every_steps=400, hold_most=6000, cut_um=0.3, still=dict(steps=200, pressure_mpa=[270, 330], apart_mpa=30, porosity_pct=1.5),
             pace=dict(beat_s=0.5, poll_s=1.0, lost_s=20.0), packs=dict(five=dict(k, grains=len(r), sha256=rn.pack_sha256(c, r))),
             beds={"five@4": dict(colours=2, list_fraction=0.5, pool_gb=1, points_m=0.002, steps_load=4000, steps_half_more=1500, steps_hold=600, ms=5.0, porosity_at_slow_pct=50.0)})        # too little room on purpose
    p["lids"]["main"]["mach"] = 0.018
    for q in p["walk"]["runs"]:
        q["cells"] = 4
    return p


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------
# Of any stage: a block that writes some files, looks at their fingerprints, and only checks
# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------

def launcher(module, title):
    return f'''"""Hands over to {title} (code/scripts/{module}.py).  The lanes are those of stage 3; they start their children by the name of this file."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "code/scripts"))
import {module}

sys.exit({module}.main(HERE))
'''


def plan_text(p):
    """JSON with one line per entry, so that a plan can be read."""
    line = lambda q: json.dumps(q, ensure_ascii=False)

    def many(k, v):
        if k == "walk":
            return "{\n" + "".join(f"  {line(i)}: {line(q)},\n" for i, q in v.items() if not i == "runs") + '  "runs": [\n' + ",\n".join(f"   {line(q)}" for q in v["runs"]) + "\n  ]\n }"
        return "{\n" + ",\n".join(f"  {line(i)}: {line(q)}" for i, q in v.items()) + "\n }" if k in ("packs", "beds", "lids") else line(v)
    return "{\n" + ",\n".join(f" {line(k)}: {many(k, v)}" for k, v in p.items()) + "\n}\n"


def fill(text, marks):
    """The marks @@NAME@@ of a template."""
    out = re.sub(r"@@([A-Z0-9_]+)@@", lambda m: str(marks[m.group(1)]), text)
    if "@@" in out:
        raise ValueError("a mark is left")
    return out


def tar_of(names):
    """Files of this tree in one tar file: the same bytes every time (stored, not compressed, so that no version of zlib plays a part)."""
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w", format=tarfile.USTAR_FORMAT) as tf:
        for name in names:
            data, ti = (ROOT / name).read_bytes(), tarfile.TarInfo(name)
            ti.size, ti.mtime, ti.mode = len(data), two.TAR_MTIME, 0o644
            tf.addfile(ti, io.BytesIO(data))
    data, out = buf.getvalue(), bytearray(b"\x1f\x8b\x08\x00\x00\x00\x00\x00\x00\xff")
    for at in range(0, len(data), 65535):
        part = data[at:at + 65535]
        out += bytes([at + 65535 >= len(data)]) + struct.pack("<HH", len(part), len(part) ^ 0xFFFF) + part
    return bytes(out + struct.pack("<II", zlib.crc32(data) & 0xFFFFFFFF, len(data) & 0xFFFFFFFF))


def paste(mark, title, folder, texts, code_tgz, tool):
    """The text to paste.  mark: short name of the stage for the variables of the shell; texts: {name: text} of the files it writes."""
    lines = ["set +H",
             f"{mark}_REPO='<계정>/<저장소>'",
             f"# 수영 3D 엔진 {title} — 파일 {len(texts)} 개를 쓰고 지문이 맞을 때만 점검한다 (내지 않는다 · 내는 줄은 따로) · 개발 자료",
             f"# 윗줄 = 공개 저장소 이름 (코드를 정해 둔 커밋에서 받는다).  채우지 않으면 홈에 올린 {code_tgz} 를 쓴다",
             f'{mark}_DIR="$HOME/{folder}"',
             f'mkdir -p "${mark}_DIR/logs"']
    gate = []
    for name, text in texts.items():
        end, body = f"{mark}_" + re.sub(r"\W", "_", name).upper() + "_END", text
        if re.search(rf"^{end}$", text, re.M):
            raise ValueError(f"{name}: its end mark inside")
        if text.startswith("#" + BANG):
            first, body = text.split("\n", 1)
            lines += [f"printf '#\\041{first[2:]}\\n' > \"${mark}_DIR/{name}\"", f"cat >> \"${mark}_DIR/{name}\" <<'{end}'"]
        else:
            lines += [f"cat > \"${mark}_DIR/{name}\" <<'{end}'"]
        lines += [body + end]
        gate.append(f"{hashlib.md5(text.encode()).hexdigest()}  {name}")
    lines += [f"{mark}_SUMS='" + "\n".join(gate) + "'",
              f'if (cd "${mark}_DIR" && printf \'%s\\n\' "${mark}_SUMS" | md5sum -c --quiet -) > /dev/null 2>&1; then printf \'%s\\n\' "${mark}_REPO" > "${mark}_DIR/code_source.txt"; bash "${mark}_DIR/{tool}" check; '
              'else echo "⛔ 붙여넣기가 깨짐 (지문 다름) — 아무것도 하지 않음.  블록을 처음부터 다시 붙이기"; fi']
    return "\n".join(lines) + "\n"


def lint(text, texts, job, others=()):
    """What is wrong with a block and the files in it, by the rules of block 2c (which knows its own job file by name)."""
    bad = [q.replace("gpu2_job.sh", name) for name, t in texts.items() for q in two.lint("gpu2_job.sh" if name == job else name, t)]
    bad += [f"block: {q}" for q in two.private(text)] + [f"{f}: {q}" for f in others for q in two.private((ROOT / f).read_text(encoding="utf-8"))]
    if not text.startswith("set +H\n") or BANG in text or "\t" in text or "\r" in text:
        bad.append("block: first line, exclamation mark, tab or carriage return")
    if shutil.which("bash") and subprocess.run(["bash", "-n"], input=text, capture_output=True, text=True).returncode:
        bad.append("block: bash -n")
    return bad


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------
# This block
# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------

SAID = "순수 전해질 침대를 실제 가루의 입도 (0.71 · 0.80 · 0.90 · 1.15 · 1.46 µm · 부피를 똑같이) 로 300 MPa 까지 누른다.  마찰 0.5 와 0 의 두 런 · 나머지는 모두 단계 ③ 그대로 → 100 · 200 MPa 에서 성긴 까닭이 한 크기 알갱이인지 마찰인지"


def files(tiny=False):
    """Everything the block writes: {name: text}."""
    p, v = plan(tiny), three.VERSIONS
    marks = dict(TITLE=TITLE, TOOL=TOOL, JOB=JOB, RETURN=RETURN, JOBNAME=JOBNAME, DIR=RUN_FOLDER, TIME=f"{HOURS:02d}:00:00", TIME_S=HOURS * 3600, DISK_GB=1 if tiny else DISK_GB, MEM_GB=MEM_GB, COMMIT=p["code"]["commit"], CODE_TGZ=CODE_TGZ,
                 CODE_TGZ_SHA256=hashlib.sha256(tar_of(code_files())).hexdigest(), PINS="\n".join(f"{v}  {k}" for k, v in p["code"]["files"].items()), PYTHON=v[0], NUMPY=v[1], TAICHI=v[2], SAID=SAID, **{f"LINKS{k}": n for k, n in LINKS.items()})
    read = lambda name: fill((FOLDER / name).read_text(encoding="utf-8"), marks)
    return {TOOL: read("tool.sh"), JOB: read("job.sh"), "s3_run.py": launcher("suyoung_3d_stage3b_run", "stage 3b"), "plan.json": plan_text(p)}


def block(tiny=False):
    return paste("S3B", TITLE, RUN_FOLDER, files(tiny), CODE_TGZ, TOOL)


def check_code(commit=None):
    """The engine = that of block 2c; the runner of stage 3 = as it was sealed; and, where git can tell, all files of the block = those of the commit it reads."""
    commit, sha = commit or fill_in()["commit"], lambda name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
    seal = dict(reversed(q.split("  ")) for q in (three.FOLDER / "SEAL.sha256").read_text(encoding="utf-8").splitlines())
    bad = [f"{name}: not the engine of block 2c" for name, want in three.CODE.items() if not sha(name) == want]
    bad += [f"{name}: not the file of the sealed stage 3" for name, want in seal.items() if name.startswith("scripts/") and not sha(name) == want]
    if shutil.which("git") and subprocess.run(["git", "-C", str(ROOT), "cat-file", "-e", f"{commit}^{{commit}}"], capture_output=True).returncode == 0:
        bad += [f"{name}: commit {commit[:9]} has another file: commit it, then --commit" for name, want in code_files().items() if not hashlib.sha256(two.of_commit(commit, name) or b"").hexdigest() == want]
    return bad


def with_fingerprint(guide):
    """run.md names the block it is for and the commit it reads."""
    for name, kind, text in ((f"`{BLOCK}` md5", "md5", block()), ("`plan.json` sha256", "sha256", files()["plan.json"])):
        guide = re.sub(rf"({re.escape(name)} `)[0-9a-f]+(`)", rf"\g<1>{hashlib.new(kind, text.encode()).hexdigest()}\g<2>", guide)
    return re.sub(r"(커밋 `)[0-9a-f]{40}(`)", rf"\g<1>{fill_in()['commit']}\g<2>", guide)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="compare with the files instead of writing them")
    ap.add_argument("--commit", default=None, metavar="C", help="write the commit the cluster takes the code from into fill.json")
    ap.add_argument("--make-code-tgz", type=Path, default=None, metavar="P", help="write the code as one tar file")
    ap.add_argument("--tiny", type=Path, default=None, metavar="FOLDER", help="write the block of a trial on this machine")
    a = ap.parse_args(argv)
    if a.commit is not None:
        r = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--verify", f"{a.commit}^{{commit}}"], capture_output=True, text=True)
        if r.returncode:
            raise SystemExit(f"no such commit: {a.commit}")
        (FOLDER / "fill.json").write_text(json.dumps(dict(commit=r.stdout.strip()), indent=1) + "\n", encoding="utf-8")
    bad, guide = check_code() if a.tiny is None else [], FOLDER / "run.md"
    if a.make_code_tgz is not None and not bad:
        a.make_code_tgz.write_bytes(tar_of(code_files()))
        print(f"wrote {a.make_code_tgz} · {len(code_files())} files · sha256 {hashlib.sha256(tar_of(code_files())).hexdigest()}")
        return 0
    if not bad:
        tiny = a.tiny is not None
        text, f = block(tiny), (a.tiny if tiny else FOLDER) / BLOCK
        bad += lint(text, files(tiny), JOB, (RUNNER,))
        said = guide.read_text(encoding="utf-8")
        if not tiny and not with_fingerprint(said) == said:
            if a.check:
                bad.append("run.md names another block: python3 scripts/make_suyoung_3d_stage3b_block.py")
            else:
                guide.write_text(with_fingerprint(said), encoding="utf-8")
        if a.check:
            bad += [] if f.is_file() and f.read_text(encoding="utf-8") == text else [f"{BLOCK} is stale: python3 scripts/make_suyoung_3d_stage3b_block.py"]
        elif not bad:
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(text, encoding="utf-8")
        print(f"{'read' if a.check else 'wrote'}: {f.name} · {text.count(chr(10))} lines · {len(text.encode())} bytes · md5 {hashlib.md5(text.encode()).hexdigest()}")
    for q in bad:
        print("NOT RIGHT:", q)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
