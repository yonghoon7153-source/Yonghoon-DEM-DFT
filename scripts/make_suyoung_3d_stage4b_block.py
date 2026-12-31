#!/usr/bin/env python3
"""The paste-in block of stage 4b of the Suyoung 3D engine (the yield value once more on 8 cells, and one bed with AM pressed with it), and the plan it runs.
DEVELOPMENT_DATA_ONLY, physics_result false.  Never submits anything.

    python3 scripts/make_suyoung_3d_stage4b_block.py                       write block4b.txt, and its fingerprint into run.md
    python3 scripts/make_suyoung_3d_stage4b_block.py --check               exit 1 when the block is stale or breaks a rule
    python3 scripts/make_suyoung_3d_stage4b_block.py --commit C            the commit from which the cluster takes the code, into fill.json (its files must be those of this tree)
    python3 scripts/make_suyoung_3d_stage4b_block.py --make-code-tgz P     the code as one tar file (for a machine that cannot read the repository)
    python3 scripts/make_suyoung_3d_stage4b_block.py --tiny FOLDER         the same block with tiny beds on the processor (trial without a cluster)

The numbers of docs/reviews/suyoung_3d_stage4b_yield8_20261231/registration.md stand here once; beds, lid program, stop rule and room are taken from the plans of the sealed stages 3 and 4.
Tool and job are the texts of stage 3b with other names in them; the way a block is made is that of stage 3b too.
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
import make_suyoung_3d_engine_gpu2_blocks as two  # noqa: E402  (rules of a block)
import make_suyoung_3d_stage3_block as three  # noqa: E402
import make_suyoung_3d_stage3b_block as b  # noqa: E402  (how a block is made)
import make_suyoung_3d_stage4_block as four  # noqa: E402

ROOT = HERE.parent
FOLDER, TEXTS = ROOT / "docs/reviews/suyoung_3d_stage4b_yield8_20261231", b.FOLDER
READ_3, READ_4 = (ROOT / f"docs/data/{q}/returned/out/readings" for q in ("suyoung_3d_stage3_20261229", "suyoung_3d_stage4_20261231"))
LABEL = "DEVELOPMENT_DATA_ONLY / SUYOUNG3D_STAGE4B_YIELD_ON_8_CELLS"
TITLE, STAGE, JOBNAME, RUN_FOLDER = "단계 ④ 덧붙임 · 8 칸의 항복", "4b", "am4b", "suyoung3d_stage4b_yield8_20261231"
BLOCK, TOOL, JOB, CODE_TGZ, RETURN = "block4b.txt", "s4b_tool.sh", "s4b_job.sh", "stage4b_code.tgz", "stage4b_return"
RUNNER, OTHERS = "scripts/suyoung_3d_stage4b_run.py", ("scripts/suyoung_3d_stage3_run.py", "scripts/suyoung_3d_stage4_run.py")
HOURS, DISK_GB, MEM_GB = 24, 20, 48                 # time limit of a job; free disk; memory of the machine (the bed with AM is made there)
LINKS = {1: 1, 2: 1, 3: 1}                          # one job is enough: 0.8 and 2.7 hours
FIRST_YIELD, GOAL_PCT, NEAR_PCT = 0.49, 11.5, 1.5   # registration.md 2 and 3
LINES = dict(share=0.05, solid=0.01)                # those of stage 4 for an arm with other friction


def fill_in():
    return json.loads((FOLDER / "fill.json").read_text(encoding="utf-8"))


def code_files():
    """{path: sha256} of everything the cluster runs: the engine of block 2c by its registered fingerprints, the three runners as they stand in this tree."""
    return dict(three.CODE, **{q: hashlib.sha256((ROOT / q).read_bytes()).hexdigest() for q in (*OTHERS, RUNNER)})


def known():
    """What has been read before: the bed of pure SE on 8 cells (stage 3), and the bed with AM on 8 and on 12 cells (stage 4)."""
    q = json.loads((READ_3 / "q_side10.json").read_text(encoding="utf-8"))
    beside = {}
    for run, words in (("s202_c8", "항복 0.426 · 8 칸 (단계 ④)"), ("s202_c12", "항복 0.426 · 12 칸 (단계 ④)")):
        w = json.loads((READ_4 / f"{run}.json").read_text(encoding="utf-8"))["window"]
        beside[run] = dict(words=words, **{k: w[k] for k in ("share", "solid", "porosity_pct")})
    return dict(run=q["run"], sy=q["spec"]["sy"], porosity_pct=q["inner_pct"]), beside


def plan(tiny=False):
    """What both runs need as stages 3 and 4 have it (the two agree in it), and under 'of' what only one of them knows."""
    p3, p4 = three.plan("value" if tiny else None, firm=True), four.plan("wide" if tiny else None)
    same = ("physics_result", "arch", "threads", "versions", "env", "engine", "pace", "state_every_steps", "target_gpa", "damp_hold", "lost_share", "servo_mean_frames", "lids")
    apart = [k for k in same if not p3[k] == p4[k]]
    if apart:
        raise ValueError(f"stages 3 and 4 do not agree in {apart}")
    a, beside = known()
    a = dict(a, porosity_pct=-20.0) if tiny else a                                                              # made up: a tiny bed may end with any porosity, and the line has to rise
    cells = 4 if tiny else 8                                                                                   # the tiny bed of pure SE has 4 cells; that with AM says 8 and has 3
    first = dict(run="p1_c8", kind="se", pack="p1", cells=cells, mu=0.5, sy=FIRST_YIELD, lid="main")
    second = dict(next(q for q in p4["walk"]["runs"] if q["run"] == "s202_c8"), kind="am")
    second["sy"] = None                                                                                        # out of the first run
    pick = lambda p, keys, pack: dict({k: p[k] for k in keys if k in p}, packs={pack: p["packs"][pack]})
    out = dict(label=LABEL + (" / TINY_TRIAL" if tiny else ""), stage=STAGE, **{k: p3[k] for k in same}, memory_mib=0 if tiny else max(p3["memory_mib"], p4["memory_mib"]), disk_gb=0 if tiny else 10,
               code=dict(commit=fill_in()["commit"], files=code_files()), lid_of=p4["lid_of"],
               walk=dict(tries=1, goal_pct=GOAL_PCT, near_pct=99.0 if tiny else NEAR_PCT, lines=dict(LINES), known=a, beside=beside, runs=[first, second]),
               of=dict(se=dict(pick(p3, ("start_solid", "hold_most", "still", "cut_um"), "p1"), beds={f"p1@{cells}": p3["beds"][f"p1@{cells}"]}),
                       am=dict(pick(p4, ("box", "hold_steps", "still", "read_if", "map_voxel_um", "pairs_within", "cells"), "s202"), beds={"s202@8": p4["beds"]["s202@8"]})))
    return out


SAID = "순수 전해질 침대 (단계 ③ 의 q_side10 그대로) 를 8 칸에서 항복 0.49 로 한 번 → 기공 11.5 % 가 되는 항복을 이어서 구함 → 복합 침대 s202 를 8 칸에서 그 값으로 한 번.  단계 ④ 의 규칙이 시킨 확인 · 카드 하나로 네 시간쯤"


def files(tiny=False):
    """Everything the block writes: {name: text}."""
    p, v = plan(tiny), three.VERSIONS
    marks = dict(TITLE=TITLE, TOOL=TOOL, JOB=JOB, RETURN=RETURN, JOBNAME=JOBNAME, DIR=RUN_FOLDER, TIME=f"{HOURS:02d}:00:00", TIME_S=HOURS * 3600, DISK_GB=1 if tiny else DISK_GB, MEM_GB=MEM_GB, COMMIT=p["code"]["commit"], CODE_TGZ=CODE_TGZ,
                 CODE_TGZ_SHA256=hashlib.sha256(b.tar_of(code_files())).hexdigest(), PINS="\n".join(f"{v}  {k}" for k, v in p["code"]["files"].items()), PYTHON=v[0], NUMPY=v[1], TAICHI=v[2], SAID=SAID, **{f"LINKS{k}": n for k, n in LINKS.items()})
    read = lambda name: b.fill((TEXTS / name).read_text(encoding="utf-8"), marks)
    return {TOOL: read("tool.sh"), JOB: read("job.sh"), "s3_run.py": b.launcher("suyoung_3d_stage4b_run", "stage 4b"), "plan.json": b.plan_text(p)}


def block(tiny=False):
    return b.paste("S4B", TITLE, RUN_FOLDER, files(tiny), CODE_TGZ, TOOL)


def check_code(commit=None):
    """The engine = that of block 2c; the runners of stages 3 and 4 = as they were sealed; and, where git can tell, all files of the block = those of the commit it reads."""
    commit, sha = commit or fill_in()["commit"], lambda name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
    seal = dict(reversed(q.split("  ")) for q in (three.FOLDER / "SEAL.sha256").read_text(encoding="utf-8").splitlines())
    seal[OTHERS[1]] = json.loads((READ_4.parents[1] / "plan.json").read_text(encoding="utf-8"))["code"]["files"][OTHERS[1]]        # as the fourteen runs had it
    bad = [f"{name}: not the engine of block 2c" for name, want in three.CODE.items() if not sha(name) == want]
    bad += [f"{name}: not the file of its sealed stage" for name, want in seal.items() if name.startswith("scripts/") and not sha(name) == want]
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
        a.make_code_tgz.write_bytes(b.tar_of(code_files()))
        print(f"wrote {a.make_code_tgz} · {len(code_files())} files · sha256 {hashlib.sha256(b.tar_of(code_files())).hexdigest()}")
        return 0
    if not bad:
        tiny = a.tiny is not None
        text, f = block(tiny), (a.tiny if tiny else FOLDER) / BLOCK
        bad += b.lint(text, files(tiny), JOB, (RUNNER,))
        said = guide.read_text(encoding="utf-8")
        if not tiny and not with_fingerprint(said) == said:
            if a.check:
                bad.append("run.md names another block: python3 scripts/make_suyoung_3d_stage4b_block.py")
            else:
                guide.write_text(with_fingerprint(said), encoding="utf-8")
        if a.check:
            bad += [] if f.is_file() and f.read_text(encoding="utf-8") == text else [f"{BLOCK} is stale: python3 scripts/make_suyoung_3d_stage4b_block.py"]
        elif not bad:
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(text, encoding="utf-8")
        print(f"{'read' if a.check else 'wrote'}: {f.name} · {text.count(chr(10))} lines · {len(text.encode())} bytes · md5 {hashlib.md5(text.encode()).hexdigest()}")
    for q in bad:
        print("NOT RIGHT:", q)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
