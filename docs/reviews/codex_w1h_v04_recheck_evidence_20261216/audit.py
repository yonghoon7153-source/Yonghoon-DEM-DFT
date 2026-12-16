"""Run from the checkout root. Verify the saved POSIX observations and pin the reviewed trees."""
import ast
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

P = Path(__file__).parent/"posix"
PIN = "e61f54f08163829ade7f54cc5fb549c69eee6746"
OLD = "5c14c273d606ed040047ab451c7d3336bd6ee376"
RED = "0013569cbb4a0c22caf7dd4465ec3470000301b6"
GREEN = "4511291f2a88b85fcb3723a827105260a241b941"
REG = "docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/preregistration_draft.md"
TEST = "scripts/test_suyoung_3d_wave1h.py"
TOOL = "scripts/suyoung_3d_wave1h.py"


def git(*args):
    return subprocess.check_output(["git", "-c", "safe.directory="+Path.cwd().as_posix(), *args])


def blob(ref,name):
    return git("show",ref+":"+name)


def stat(a,b,*paths):
    return git("diff","--numstat",a,b,"--",*paths).decode().splitlines()


def tests(raw):
    return {c.name+"."+f.name:ast.dump(f) for c in ast.parse(raw).body if isinstance(c,ast.ClassDef)
            for f in c.body if isinstance(f,ast.FunctionDef) and f.name.startswith("test_")}


def say(label, **x):
    print(json.dumps(dict(check=label,**x), sort_keys=True))


if __name__=="__main__":
    sys.stdout.reconfigure(newline="\n")
    for x,y in [(OLD,RED),(RED,GREEN),(GREEN,PIN)]:
        git("merge-base","--is-ancestor",x,y)
        say("diff", base=x, end=y, changes=stat(x,y,"scripts","docs/data",REG))
    assert blob(RED,TOOL)==blob(OLD,TOOL)
    assert all(blob(GREEN,f)==blob(PIN,f) for f in (TEST,TOOL))
    before,red,after=[tests(blob(r,TEST)) for r in (OLD,RED,PIN)]
    assert all(before[x]==red[x]==after[x] for x in before)
    assert set(red)==set(after) and len(red)==len(before)+5
    say("functions",original_preserved=len(before),new=len(red)-len(before),
        edited_after_red=sorted(k for k in red if red[k]!=after[k]))
    assert blob(PIN,REG).startswith(blob(OLD,REG)) and stat(OLD,PIN,REG)==["2\t0\t"+REG]
    assert not stat(OLD,PIN,"docs/data")
    assert set(git("diff","--name-only",OLD,PIN,"--","scripts").decode().splitlines())=={TEST,TOOL}
    earlier=git("diff","--name-status","ab735a239",PIN,"--","docs/data").decode().splitlines()
    assert len(earlier)==13 and all(s.startswith("A\tdocs/data/coating_stage3b0_c0_diag_20261215/") for s in earlier)
    for line in (P/"pins.sha256").read_text().splitlines():
        digest,name=line.split("  ")
        assert digest==sha256(blob(PIN,name)).hexdigest()
        if name not in (TEST,TOOL):
            assert blob(PIN,name)==blob(OLD,name)
        if name in (TEST,TOOL):
            assert digest.encode() in blob(PIN,REG).splitlines()[-1]
    say("pins",matched=6,reg_appended_lines=2,changed_sealed_files=0)
    prior=Path("docs/reviews/codex_w1h_fix2_recheck_evidence_20261216/posix")
    for name in ("legacy","before"):
        src=prior/(("legacy" if name=="legacy" else "boundary")+".stdout")
        assert src.read_bytes()==(P/(name+".stdout")).read_bytes()
    old,new=[(P/(s+".stdout")).read_bytes().splitlines() for s in ("before","boundary")]
    assert len(old)==len(new)==51
    say("delta",changed_lines=[n for n,(a,b) in enumerate(zip(old,new),1) if a!=b],legacy_equal=True)
    records=(P/"probe.stdout").read_bytes().splitlines(keepends=True)
    assert b"".join(records[:70])==(P/"prior_mech.stdout").read_bytes()
    probes=[json.loads(x) for x in records]
    m=[x for x in probes if x["case"]=="mechanical"]
    r=[x for x in probes if x["case"]=="source_row"]
    assert len(m)==70 and len(r)==30 and all(x["rc"]==2 for x in r)
    assert all(x["both_go"]==x["float_ok"] for x in m)
    say("mechanical",count=len(m),prior_identical=True,
        source_fail_to_go=sum(not x["source_ok"] and x["both_go"] for x in m),
        source_pass_to_hold=sum(x["source_ok"] and not x["both_go"] for x in m))
    say("rows",scopes=Counter(x["scope"] for x in r),
        all_full_are_recompute=all((x["scope"]=="FULL")==("recomputed" in x["role"]) for x in r),
        detail_rel_present=sum(x["detail_rel_present"] for x in r))
    say("files",tracebacks=sum(x.get("traceback",False) for x in probes),
        pipe_rc=[x["rc"] for x in probes if x["case"]=="pipe"])
