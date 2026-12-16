"""Scoped pinned metadata + output comparisons. Run from the repository root."""
from pathlib import Path
from collections import Counter
import ast, hashlib, json, os, subprocess, sys

sys.stdout.reconfigure(encoding="utf-8",newline="\n")
os.environ.update(GIT_NO_LAZY_FETCH="1",GIT_ALLOW_PROTOCOL="file")
here=Path("docs/reviews/codex_w1h_v05_recheck_evidence_20261216")
raw=here/"posix"
old=Path("docs/reviews/codex_w1h_v04_recheck_evidence_20261216/posix")
reg=Path("docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215")
proof=reg/"v05_fix_evidence_20261216"
tool="scripts/suyoung_3d_wave1h.py"
test="scripts/test_suyoung_3d_wave1h.py"
pin="c969bc0b7a827cd9e7a1365291a8457fb2020ead"
prev="e61f54f08"
base="516f5b264"
red="504dbf178183d1aa0e3d62106455cd817dcf6f9b"
green="591295b48ed28c002dd1f1b6dededb933f25a119"
def git(*args):
    return subprocess.check_output(["git","-c","safe.directory="+Path.cwd().as_posix(),*args])
def sha(b):
    return hashlib.sha256(b).hexdigest()
paths=["scripts","docs/data"]
for pat in ("*rint*","*verdict_results.json","*w_ad*","*wad*","*carbon_peel*","*req03*","*stage2b*","*stage_2b*",
            "*wave1h*","*out_w1h*","*post/*","*.detail.json","*watch*","*eval_w1h*"):
    paths.append(":(exclude,icase,glob)**/"+pat)
    paths.append(":(exclude,icase,glob)**/"+pat+"/**")
# Only the approved Wave 1H scripts are added back, by explicit filename.
for a,b in [(prev,base),(base,pin)]:
    print("name-status only outside reviewed code",a,b)
    print(git("diff","--name-status","--no-renames",a,b,"--",*paths).decode(),end="")
    print(git("diff","--stat",a,b,"--",tool,test).decode(),end="")
for a,b in [(base,red),(red,green),(green,pin)]:
    print(a,b)
    print(git("diff","--numstat",a,b,"--",tool,test,reg/"preregistration_draft.md").decode(),end="")
print("registration",git("diff","--numstat",prev,pin,"--",reg/"preregistration_draft.md").decode().strip())
for ref in (base,red,green,pin):
    h=git("show",ref+":"+tool)
    t=git("show",ref+":"+test)
    print(ref,sha(h),sha(t))
    now={f.name:ast.dump(f) for f in ast.walk(ast.parse(t)) if isinstance(f,ast.FunctionDef) and f.name.startswith("test_")}
    if ref!=base:
        print("tests added",sorted(now.keys()-before.keys()),"changed",sorted(k for k in now.keys()&before.keys() if now[k]!=before[k]),"removed",sorted(before.keys()-now.keys()))
    before=now
for line in (raw/"pins.sha256").read_text().splitlines():
    digest,path=line.split()
    assert path in (tool,test,"scripts/suyoung_3d_am_benchmark.py","scripts/suyoung_3d_stage4_dev.py","scripts/additives.py","scripts/suyoung_3d_wave1g.py")
    assert digest==sha(git("show",pin+":"+path))==sha(Path(path).read_bytes())
    if path not in (tool,test):
        assert sha(git("show",prev+":"+path))==digest
    print("pinned",path,digest)
for ref,cur in ((proof/"count_boundaries_output.txt","count.stdout"),(proof/"trace_gate_reads_output.txt","trace.stdout"),(old/"legacy.stdout","legacy.stdout")):
    assert ref.read_bytes()==(raw/cur).read_bytes()
    print("identical",cur,sha(ref.read_bytes()))
def lines(f): return f.read_bytes().splitlines()
x,y=[lines(d/"boundary.stdout") for d in (old,raw)]
assert len(x)==len(y)
print("boundary",len(x),"differing lines",[i for i,(a,b) in enumerate(zip(x,y),1) if a!=b])
r=[json.loads(l) for l in lines(raw/"probe.stdout")]
print("probe",len(r),Counter(a["case"] for a in r))
m=[a for a in r if a["case"]=="mechanical"]
print("mechanical flip,rc",Counter((a["source_ok"]!=a["float_ok"],a["rc"]) for a in m))
print("source_row rc,scope,identity_calls,detail_rel_present",Counter((a["rc"],a["scope"],a["identity_calls"],a["detail_rel_present"]) for a in r if a["case"]=="source_row"))
for name in ("red","quick","heavy","frozen"):
    s=(raw/(name+".stderr")).read_text(encoding="utf-8")
    print(name,[l for l in s.splitlines() if l.startswith(("Ran ","OK","FAILED","FAIL: "))],"warnings",s.count("Warning:"))
