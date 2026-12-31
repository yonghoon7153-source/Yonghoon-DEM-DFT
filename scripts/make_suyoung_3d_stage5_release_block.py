#!/usr/bin/env python3
"""The paste-in block of stage 5 of the Suyoung 3D engine, the release (beds that stages 3 and 4 have pressed are opened), and the plan it runs.
DEVELOPMENT_DATA_ONLY, physics_result false.  Never submits anything.

    python3 scripts/make_suyoung_3d_stage5_release_block.py                write block5r.txt, and its fingerprint into run.md
    python3 scripts/make_suyoung_3d_stage5_release_block.py --check        exit 1 when the block is stale or breaks a rule
    python3 scripts/make_suyoung_3d_stage5_release_block.py --commit C     the commit from which the cluster takes the code, into fill.json (its files must be those of this tree)

The numbers of docs/reviews/suyoung_3d_stage5_release_20261228/registration_draft.md stand here once.  Shell tool, job file and the way to paste are those of stage 3b
(scripts/make_suyoung_3d_stage3b_block.py); the tool looks in addition whether every state is there that a run begins with, and whether SciPy is.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import make_suyoung_3d_stage3_block as three  # noqa: E402
import make_suyoung_3d_stage3b_block as b3  # noqa: E402  (tool, job, paste, fill, tar_of, lint)
import make_suyoung_3d_stage4_block as four  # noqa: E402

ROOT = HERE.parent
FOLDER = ROOT / "docs/reviews/suyoung_3d_stage5_release_20261228"
LABEL = "DEVELOPMENT_DATA_ONLY / SUYOUNG3D_STAGE5_RELEASE"
TITLE, STAGE, JOBNAME, RUN_FOLDER = "단계 ⑤ · 놓기", "5r", "se5r", "suyoung3d_stage5_release_20261231"
BLOCK, TOOL, JOB, CODE_TGZ, RETURN = "block5r.txt", "s5r_tool.sh", "s5r_job.sh", "stage5r_code.tgz", "stage5r_return"
RUNNER = "scripts/suyoung_3d_stage5_release_run.py"
CARD_TESTS = dict(script="docs/data/suyoung_3d_release_dev_20261231/on_card.py", where="cuda", tests=12, names=[])      # what the first job runs before it opens a bed
OTHERS = ("scripts/suyoung_3d_stage3_run.py", "scripts/suyoung_3d_stage4_run.py", "scripts/suyoung_3d_shear_dev.py", "scripts/suyoung_3d_release_dev.py", "scripts/suyoung_3d_contact_area.py",
          "scripts/suyoung_3d_transport.py", RUNNER,
          "scripts/test_suyoung_3d_release_dev.py", CARD_TESTS["script"])
HOURS, DISK_GB, MEM_GB = 24, 60, 40                 # time limit of a job; free disk (seven states of 1.4 GB on the way, times two or three cards); memory of the machine (four flows of 4 GB beside the bed)
LINKS = {1: 3, 2: 2, 3: 1}

YIELD, YIELD_MU0 = 0.426, 0.556                       # stage 3: friction 0.5 and friction 0 between SE grains
ARMS = dict(none=None, energy=dict(energy_j_m2=0.28), se=dict(strength_gpa=1000.0, kinds=["SE-SE"]), never=dict(strength_gpa=1000.0))
RELEASE = dict(stops_gpa=[0.1, 0.05, 0.03, 0.01, 0.003], fold_steps=6000, rest_steps=4000, free_mach=0.0005)      # the small bed: twice as slow changes less than 2 % (README of the tool)
FLOW = dict(voxel_um=dict(SE=0.0625, AM=0.125), at_once=4)             # SE as suyoung_3d_stage4_areas.py reads the pressed beds, AM (6 um) on wider ones; processes at a time
QUIET = dict(load=0.03, load_mpa=0.3, drift=0.0005)
MAY_CHANGE = ["bonds", "mu_floor", "mu_lid", "release", "release_code_sha256", "shear_code_sha256", "side"]     # settings that the state of a pressed bed does not know


def fill_in():
    return json.loads((FOLDER / "fill.json").read_text(encoding="utf-8"))


def code_files():
    return dict(three.CODE, **{q: hashlib.sha256((ROOT / q).read_bytes()).hexdigest() for q in OTHERS})


def the_runs():
    """The twenty-one runs of the draft in the order in which the cards take them: after the first four the outline of the answer is there."""
    def se(pack, arm):
        return dict(run=f"se_{pack}_{arm}", **{"from": [3, f"confirm_{pack}"]}, expect=dict(pack=pack, cells=12, mu=0.5, sy=YIELD), arm=arm, slower=1, damp=0.05)

    def am(pack, cells, arm, more="", slower=1, damp=0.05, of="", **other):
        return dict(run=f"am_{pack}_c{cells}{of}_{arm}{more}", **{"from": [4, f"{pack}_c{cells}{of}"]}, expect=dict(dict(pack=pack, cells=cells, mu=0.5, mu_am=0.5, sy=YIELD, shift=[0.0, 0.0], lid="main"), **other), arm=arm,
                    slower=slower, damp=damp)

    def rub(arm):                                                                   # stage 4: with these frictions the solid part went beyond its line, so both values are run here
        return [am("s202", 8, arm, of="_mu00", mu=0.0, sy=YIELD_MU0), am("s202", 8, arm, of="_am025", mu_am=0.25)]
    return [se("p1", "none"), se("p1", "never"), am("s101", 8, "none"), am("s101", 8, "se"), am("s101", 8, "never"), am("s202", 8, "none"), am("s202", 8, "se"), am("s202", 8, "never"),
            *rub("se"), *rub("none"), se("p2", "none"), se("p2", "never"), se("p3", "none"), se("p3", "never"), se("p1", "energy"), am("s101", 8, "none", "_slow", slower=2), am("s101", 8, "none", "_undamped", damp=0.0),
            am("s101", 12, "none"), am("s101", 12, "se")]


def plan():
    p = three.plan(firm=True)
    keep = ("arch", "threads", "versions", "memory_mib", "env", "engine", "pace", "lost_share", "cut_um")
    return dict(label=LABEL, physics_result=False, stage=STAGE, **{k: p[k] for k in keep}, disk_gb=20, code=dict(commit=fill_in()["commit"], files=code_files()), pool_gb=21, state_every_steps=10000, list_fraction=0.7, rise=0.12,
                max_free_steps=60000, card_tests=CARD_TESTS, may_change=list(MAY_CHANGE), old={"3": f"../{three.RUN_FOLDER}", "4": f"../{four.RUN_FOLDER}"}, arms=ARMS, release=RELEASE, quiet=QUIET, flow=FLOW,
                walk=dict(tries=1, measured_pct=[1.6, 2.2], runs=the_runs()))


SAID = "단계 ③ · ④ 에서 300 MPa 로 누른 침대에서 압력을 뺀다 (100 · 50 · 30 · 10 · 3 MPa 에서 쉬고 → 뚜껑이 떨어질 때까지).  새로 누르지 않는다 · 옛 폴더는 읽기만 한다 · 런 스물하나"
SOURCES = '''chk_sources(){  # 시작할 상태가 옛 폴더에 다 있나 · 접촉을 읽는 데 SciPy 가 있나
  local W
  if "$PY" -c 'import scipy.spatial, scipy.sparse.linalg' 2> /dev/null; then ok "scipy 있음"; else bad "gpu-venv 에 scipy 가 없음 — 접촉과 이온의 길을 읽지 못한다"; fi
  if [ "$BAD" = 0 ]; then :; else return; fi
  W=$("$PY" -B "$RUN/s3_run.py" sources 2>&1)
  if [ "$?" = 0 ]; then ok "단계 ③ · ④ 의 상태 파일 $W"; else bad "시작할 상태가 빠짐: $W"; fi
}

'''


def files():
    """Everything the block writes: {name: text}."""
    p, v = plan(), three.VERSIONS
    marks = dict(TITLE=TITLE, TOOL=TOOL, JOB=JOB, RETURN=RETURN, JOBNAME=JOBNAME, DIR=RUN_FOLDER, TIME=f"{HOURS:02d}:00:00", TIME_S=HOURS * 3600, DISK_GB=DISK_GB, MEM_GB=MEM_GB, COMMIT=p["code"]["commit"], CODE_TGZ=CODE_TGZ,
                 CODE_TGZ_SHA256=hashlib.sha256(b3.tar_of(code_files())).hexdigest(), PINS="\n".join(f"{q}  {k}" for k, q in p["code"]["files"].items()), PYTHON=v[0], NUMPY=v[1], TAICHI=v[2], SAID=SAID, **{f"LINKS{k}": n for k, n in LINKS.items()})
    tool, job = (b3.fill((b3.FOLDER / name).read_text(encoding="utf-8"), marks) for name in ("tool.sh", "job.sh"))
    for a, b in (("tell_date(){", SOURCES + "tell_date(){"), ("  chk_disk\n  read_queue || return\n", "  chk_disk\n  chk_sources\n  read_queue || return\n")):
        if not tool.count(a) == 1:
            raise ValueError(f"the tool of stage 3b has changed: {a!r}")
        tool = tool.replace(a, b)
    return {TOOL: tool, JOB: job, "s3_run.py": b3.launcher("suyoung_3d_stage5_release_run", "stage 5, the release"), "plan.json": b3.plan_text(p)}


def block():
    return b3.paste("S5R", TITLE, RUN_FOLDER, files(), CODE_TGZ, TOOL)


def check_code():
    """The runners of stages 3 and 4 as they were sealed or sent; and, where git can tell, all files of the block = those of the commit it reads."""
    commit = fill_in()["commit"]
    bad = b3.check_code()[:0] + [f"{name}: not the engine of block 2c" for name, want in three.CODE.items() if not hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == want]
    if shutil.which("git") and subprocess.run(["git", "-C", str(ROOT), "cat-file", "-e", f"{commit}^{{commit}}"], capture_output=True).returncode == 0:
        bad += [f"{name}: commit {commit[:9]} has another file: commit it, then --commit" for name, want in code_files().items() if not hashlib.sha256(b3.two.of_commit(commit, name) or b"").hexdigest() == want]
    return bad


def with_fingerprint(guide):
    for name, kind, text in ((f"`{BLOCK}` md5", "md5", block()), ("`plan.json` sha256", "sha256", files()["plan.json"])):
        guide = re.sub(rf"({re.escape(name)} `)[0-9a-f]+(`)", rf"\g<1>{hashlib.new(kind, text.encode()).hexdigest()}\g<2>", guide)
    return re.sub(r"(커밋 `)[0-9a-f]{40}(`)", rf"\g<1>{fill_in()['commit']}\g<2>", guide)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="compare with the files instead of writing them")
    ap.add_argument("--commit", default=None, metavar="C", help="write the commit the cluster takes the code from into fill.json")
    a = ap.parse_args(argv)
    if a.commit is not None:
        r = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--verify", f"{a.commit}^{{commit}}"], capture_output=True, text=True)
        if r.returncode:
            raise SystemExit(f"no such commit: {a.commit}")
        (FOLDER / "fill.json").write_text(json.dumps(dict(commit=r.stdout.strip()), indent=1) + "\n", encoding="utf-8")
    bad, guide, f = check_code(), FOLDER / "run.md", FOLDER / BLOCK
    if not bad:
        text, said = block(), guide.read_text(encoding="utf-8")
        bad += b3.lint(text, files(), JOB, (RUNNER,))
        if not with_fingerprint(said) == said:
            if a.check:
                bad.append("run.md names another block: python3 scripts/make_suyoung_3d_stage5_release_block.py")
            else:
                guide.write_text(with_fingerprint(said), encoding="utf-8")
        if a.check:
            bad += [] if f.is_file() and f.read_text(encoding="utf-8") == text else [f"{BLOCK} is stale: python3 scripts/make_suyoung_3d_stage5_release_block.py"]
        elif not bad:
            f.write_text(text, encoding="utf-8")
        print(f"{'read' if a.check else 'wrote'}: {f.name} · {text.count(chr(10))} lines · {len(text.encode())} bytes · md5 {hashlib.md5(text.encode()).hexdigest()}")
    for q in bad:
        print("NOT RIGHT:", q)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
