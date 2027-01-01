#!/usr/bin/env python3
"""The paste-in block of stage 5 of the Suyoung 3D engine, the shear (beds between thin plates, pressed to 100 and then to 300 MPa, with and without shear in the holds), and the plan it runs.
DEVELOPMENT_DATA_ONLY, physics_result false.  Never submits anything.

    python3 scripts/make_suyoung_3d_stage5_shear_block.py                  write block5s.txt, and its fingerprint into run.md
    python3 scripts/make_suyoung_3d_stage5_shear_block.py --check          exit 1 when the block is stale or breaks a rule, or when the commit it reads has other files
    python3 scripts/make_suyoung_3d_stage5_shear_block.py --commit C       the commit from which the cluster takes the code, into fill.json; then the block as above
    python3 scripts/make_suyoung_3d_stage5_shear_block.py --make-code-tgz P     the code as one tar file (for a machine that cannot read the repository)

The numbers of docs/reviews/suyoung_3d_stage5_shear_20261230/registration_draft.md stand here once; the settings of the lid are those of the line COMMON in
docs/data/suyoung_3d_shear_dev_20261230/README.md.  Shell tool, job file and the way to paste are those of stage 3b (scripts/make_suyoung_3d_stage3b_block.py); the tool looks in addition
whether SciPy is there.  A block whose commit does not have the files yet is written all the same, and says so: the cluster compares every file with its fingerprint and refuses.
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
FOLDER = ROOT / "docs/reviews/suyoung_3d_stage5_shear_20261230"
LABEL = "DEVELOPMENT_DATA_ONLY / SUYOUNG3D_STAGE5_SHEAR"
TITLE, STAGE, JOBNAME, RUN_FOLDER = "단계 ⑤ · 전단 가압", "5s", "am5s", "suyoung3d_stage5_shear_20270101"
BLOCK, TOOL, JOB, CODE_TGZ, RETURN = "block5s.txt", "s5s_tool.sh", "s5s_job.sh", "stage5s_code.tgz", "stage5_shear_return"
RUNNER = "scripts/suyoung_3d_stage5_shear_run.py"
CARD_TESTS = dict(script="docs/data/suyoung_3d_shear_dev_20261230/on_card.py", where="cuda", tests=21, names=[])      # what the first job runs before it presses a bed
OTHERS = ("scripts/suyoung_3d_stage3_run.py", "scripts/suyoung_3d_stage4_run.py", "scripts/suyoung_3d_stage5_release_run.py", "scripts/suyoung_3d_shear_dev.py", "scripts/suyoung_3d_shear_read.py",
          "scripts/suyoung_3d_contact_area.py", "scripts/suyoung_3d_transport.py", RUNNER, "scripts/test_suyoung_3d_shear_dev.py", "scripts/test_suyoung_3d_engine_v2.py", CARD_TESTS["script"])
HOURS, DISK_GB, MEM_GB = 24, 60, 40                 # time limit of a job; free disk (a state has 1.6 GB: sixteen stay for good, up to seven of every run on its way); memory (three flows beside the bed)
LINKS = {1: 6, 2: 3, 3: 2}                          # jobs of 24 hours that follow each other in one line, by the number of lines: enough for the 126 hours of the registration and some 5 of reading

YIELD, YIELD_MU0 = 0.482, 0.629                     # stage 4b: fitted again on 8 cells for friction 0.5 between SE grains; for friction 0 that of stage 3 (0.556 on 12 cells) in the same ratio
BOX = dict(four.BOX, d_am_um=4.0, n_am_target=54)   # the bed of stage 4 with other grains of AM: the same volume of them, 2.5 instead of 1.6 between the plates
PACKS = {f"s{seed}": dict(seed=seed, n_am=54, n_se=2555, sha256=sha) for seed, sha in ((101, "0d95d616e157ecc5e6c111003b3aa3ff4a954bf0dda726caa23212f59ae638dc"),
         (202, "d3835c2acc7429a27eb50881c436cc90ae88b13df94b40a7a042538ede3f5a04"), (303, "364322b442c2acf2fcfdb9ad6b0c3266835e6d110b68436d29b37898cfd80196"))}
LID = dict(target_gpa=0.3, platen_mach=0.01, slow_at=0.3, slow_factor=0.25, servo_kp=40.0, hold_steps=22000, damp_hold=0.02)                         # named as the tool names them
PATH = dict(a_gpa=0.1, a_steps=150000, speed=0.25, servo_mean_frames=160)
PLATES = dict(plate_cells=3, mu_floor=1.0, mu_lid=1.0)
FLOW = dict(voxel_um=dict(SE=0.0625, AM=0.125), at_once=4)                          # registration 3; processes at a time
TIME = dict(s_per_step=0.1, steps=[46800, 252000, 25200, 36000], reading_h=0.3)     # for the screen alone: registration 7 (1.3, 7.0, 0.7 and 1.0 hours), and a reading of some twenty minutes


def fill_in():
    return json.loads((FOLDER / "fill.json").read_text(encoding="utf-8"))


def code_files():
    """{path: sha256} of everything the cluster runs: the engine of block 2c by its registered fingerprints, the others as they stand in this tree."""
    return dict(three.CODE, **{q: hashlib.sha256((ROOT / q).read_bytes()).hexdigest() for q in OTHERS})


def the_runs():
    """The sixteen runs of the registration in the order in which the cards take them: after the first four the outline of the answer is there.  mu: friction between SE grains, mu_am: of every pair
    with a grain of AM in it, mu_plate: of the plates with every grain.  from: the run and the load at whose end a branch leaves it.  twin: the same bed, not sheared."""
    def four_arms(pack, more="", arms=("rough", "low", "high", "smooth"), mu=0.5, mu_am=0.5, sy=YIELD):
        rough, out = f"{pack}_rough{more}", []
        for arm in arms:
            out.append(dict(run=f"{pack}_{arm}{more}", pack=pack, cells=8, mu=mu, mu_am=mu_am, sy=sy, shift=[0.0, 0.0], arm=arm, mu_plate=0.0 if arm == "smooth" else 1.0,
                            a_shear=1.0 if arm == "low" else 0.0, b_shear=0.1 if arm == "high" else 0.0, **{"from": dict(low=[rough, "A"], high=[rough, "B"]).get(arm)},
                            twin=None if arm == "rough" else rough))
        return out
    pair = ("rough", "low")
    return [*four_arms("s101"), *four_arms("s202"), *four_arms("s303"), *four_arms("s202", "_mu00", pair, mu=0.0, sy=YIELD_MU0), *four_arms("s202", "_am025", pair, mu_am=0.25)]


def plan():
    p = three.plan(firm=True)
    keep = ("arch", "threads", "versions", "env", "engine", "pace", "lost_share")
    return dict(label=LABEL, physics_result=False, stage=STAGE, **{k: p[k] for k in keep}, memory_mib=four.MEMORY_MIB, disk_gb=25, code=dict(commit=fill_in()["commit"], files=code_files()),
                pool_gb=22, state_every_steps=10000, list_fraction=0.5, lid=dict(LID), path=dict(PATH), plates=dict(PLATES), on_the_way_gpa=0.2, still_steps=10000, bands_um=[0.05, 0.1], flow=FLOW,
                card_tests=CARD_TESTS, time=TIME, box=dict(BOX), packs={k: dict(v) for k, v in PACKS.items()}, walk=dict(tries=1, runs=the_runs()))


SAID = ("활물질 4 µm 54 알과 전해질 1 µm 2555 알의 침대를 얇은 판 사이에서 100 MPa 까지 누르고 머문 뒤 300 MPa 까지 눌러 머문다.  "
        "팔 넷 (③ 거친 판 · ② 100 MPa 에서 전단 1 · ④ 300 MPa 에서 전단 0.1 · ① 미끄러운 판) × 충전 셋 + 마찰을 바꾼 짝 둘 = 런 열여섯")
SCIPY = '''chk_scipy(){  # 접촉과 이온의 길을 읽는 데 쓴다
  if "$PY" -c 'import scipy.spatial, scipy.sparse.linalg' 2> /dev/null; then ok "scipy 있음"; else bad "gpu-venv 에 scipy 가 없음 — 접촉과 이온의 길을 읽지 못한다"; fi
}

'''


def files():
    """Everything the block writes: {name: text}."""
    p, v = plan(), three.VERSIONS
    marks = dict(TITLE=TITLE, TOOL=TOOL, JOB=JOB, RETURN=RETURN, JOBNAME=JOBNAME, DIR=RUN_FOLDER, TIME=f"{HOURS:02d}:00:00", TIME_S=HOURS * 3600, DISK_GB=DISK_GB, MEM_GB=MEM_GB,
                 COMMIT=p["code"]["commit"], CODE_TGZ=CODE_TGZ, CODE_TGZ_SHA256=hashlib.sha256(b3.tar_of(code_files())).hexdigest(),
                 PINS="\n".join(f"{q}  {k}" for k, q in p["code"]["files"].items()), PYTHON=v[0], NUMPY=v[1], TAICHI=v[2], SAID=SAID, **{f"LINKS{k}": n for k, n in LINKS.items()})
    tool, job = (b3.fill((b3.FOLDER / name).read_text(encoding="utf-8"), marks) for name in ("tool.sh", "job.sh"))
    for a, b in (("tell_date(){", SCIPY + "tell_date(){"), ("  chk_disk\n  read_queue || return\n", "  chk_scipy\n  chk_disk\n  read_queue || return\n")):
        if not tool.count(a) == 1:
            raise ValueError(f"the tool of stage 3b has changed: {a!r}")
        tool = tool.replace(a, b)
    return {TOOL: tool, JOB: job, "s3_run.py": b3.launcher("suyoung_3d_stage5_shear_run", "stage 5, the shear"), "plan.json": b3.plan_text(p)}


def block():
    return b3.paste("S5S", TITLE, RUN_FOLDER, files(), CODE_TGZ, TOOL)


def check_code():
    """The engine as it was registered, the runner of stage 3 as it was sealed."""
    sha = lambda name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
    seal = dict(reversed(q.split("  ")) for q in (three.FOLDER / "SEAL.sha256").read_text(encoding="utf-8").splitlines())
    bad = [f"{name}: not the engine of block 2c" for name, want in three.CODE.items() if not sha(name) == want]
    return bad + [f"{name}: not the file of the sealed stage 3" for name, want in seal.items() if name in OTHERS and not sha(name) == want]


def check_commit():
    """Where git can tell: the files of the block = those of the commit it reads."""
    commit = fill_in()["commit"]
    if not shutil.which("git") or subprocess.run(["git", "-C", str(ROOT), "cat-file", "-e", f"{commit}^{{commit}}"], capture_output=True).returncode:
        return []
    bad = []
    for name, want in code_files().items():
        there = b3.two.of_commit(commit, name)
        if there is None or not hashlib.sha256(there).hexdigest() == want:
            bad.append(f"{name}: commit {commit[:9]} {'does not have it yet' if there is None else 'has another file'}: commit it, then --commit")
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
    a = ap.parse_args(argv)
    if a.make_code_tgz is not None:
        raw = b3.tar_of(code_files())
        a.make_code_tgz.write_bytes(raw)
        print(f"wrote {a.make_code_tgz} · {len(code_files())} files · sha256 {hashlib.sha256(raw).hexdigest()}")
        return 0
    if a.commit is not None:
        r = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--verify", f"{a.commit}^{{commit}}"], capture_output=True, text=True)
        if r.returncode:
            raise SystemExit(f"no such commit: {a.commit}")
        (FOLDER / "fill.json").write_text(json.dumps(dict(commit=r.stdout.strip()), indent=1) + "\n", encoding="utf-8")
    bad, guide, f = check_code(), FOLDER / "run.md", FOLDER / BLOCK
    text, said = block(), guide.read_text(encoding="utf-8")
    bad += b3.lint(text, files(), JOB, (RUNNER,))
    if a.check:
        bad += [] if with_fingerprint(said) == said else ["run.md names another block: python3 scripts/make_suyoung_3d_stage5_shear_block.py"]
        bad += [] if f.is_file() and f.read_text(encoding="utf-8") == text else [f"{BLOCK} is stale: python3 scripts/make_suyoung_3d_stage5_shear_block.py"]
    elif not bad:
        guide.write_text(with_fingerprint(said), encoding="utf-8")
        f.write_text(text, encoding="utf-8")
    bad += check_commit()
    if not (a.check and bad):                                                                                  # with something wrong the check says that and nothing else
        there = f.is_file() and f.read_text(encoding="utf-8") == text
        print(f"{'read' if a.check else 'wrote' if there else 'not written'}: {f.name} · {text.count(chr(10))} lines · {len(text.encode())} bytes · md5 {hashlib.md5(text.encode()).hexdigest()}")
    for q in bad:
        print("NOT RIGHT:", q)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
