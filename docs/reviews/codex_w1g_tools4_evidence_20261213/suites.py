"""Extract exact test and runner files by commit, then run only unit suites in POSIX."""
from pathlib import Path
import hashlib,sys,json,subprocess,os,re
from collections import Counter
root=Path(sys.argv[1]).resolve()
red="175b2bc7bf7bf9cc10987ef41a4d91d88ce3a3d4"
green="2decf8d30b7f43c13897c038d497004468c7535f"
common=['scripts/'+name+'.py' for name in [
    "test_suyoung_3d_wave1g","test_suyoung_3d_wave1g_block","suyoung_3d_am_benchmark",
    "suyoung_3d_stage4_dev","additives","suyoung_3d_wave1f","suyoung_3d_wave1g",
    "make_suyoung_3d_wave1g_block"]]
common += ['docs/reviews/suyoung_3d_wave1g_10c12c_conv_20261211/'+name
           for name in ['preregistration_draft.md','w1g_run.sh','w1g_block.txt']]
common += ['docs/data/suyoung_3d_wave1f_20261211/'+name for name in
           ['tau2_geom16_all8.json','return_402802/out/w1f_m3_mu25_v0025_10c_s101.json']]
def git(*args):
    return subprocess.check_output(["git","-c","safe.directory="+root.as_posix(),"-C",str(root),*args])
if sys.argv[2]=="export":
    assert not git("diff","--name-only",green,"348b0d23feec01fbeffbf39d8c9b48c34e91a92b","--","scripts/suyoung_3d_wave1f.py")
    for path in common:
        dst=Path("red")/path
        dst.parent.mkdir(exist_ok=True,parents=True)
        dst.write_bytes(git("show",red+":"+path))
        assert (root/path).read_bytes()==git("show",green+":"+path)
    assert not git("diff","--name-only",green,"8e38db5df672a18cb8294091046c5008cb89f790","--","scripts","docs/data/suyoung_3d_wave1f_20261211","docs/reviews/suyoung_3d_wave1g_10c12c_conv_20261211")
    print("source projection verified",len(common))
    sys.exit(0)
before=sys.argv[2]=="red"
mods=["scripts.test_suyoung_3d_wave1g","scripts.test_suyoung_3d_wave1g_block"]
if before:
    mods=mods[1:]
else:
    mods.append("scripts.test_suyoung_3d_wave1f")
env={**os.environ,"PYTHONDONTWRITEBYTECODE":"1","PYTHONUTF8":"1","OPENBLAS_NUM_THREADS":"1","OMP_NUM_THREADS":"1"}
proc=subprocess.run([sys.executable,"-B","-W","default","-m","unittest","-v",*mods],
                    cwd=Path("red") if before else root, env=env,capture_output=True,text=True)
log=proc.stdout+"\n"+proc.stderr
cases=[]
for match in re.finditer(r"^(test_\w+) \(scripts\.test_suyoung_3d_(wave1[fg](?:_block)?)\.[^\n]+?\)(.*?)(?=^test_\w+ \(|^={10,}|^-{10,}|\Z)",log,re.M|re.S):
    status=re.search(r"\.\.\. (ok|FAIL|ERROR|skipped)\b",match[3])
    cases.append((match[1] if match[2]!="wave1f" else match[1][:7],match[2],status[1] if status else "unknown"))
ran=int(re.search(r"Ran (\d+) tests",log)[1])
assert len(cases)==ran==(5 if before else 38), (len(cases),ran,log[:650])
fails=re.findall(r"^(?:FAIL|ERROR): (test_\w+)",log,re.M)
warnings=re.findall(r"^.*?:\d+: (\w*Warning): ",log,re.M)
summary=next((ln for ln in reversed(log.splitlines()) if ln.startswith(("OK","FAILED ("))),"")
report={"commit":red if before else green,"version":sys.version.split()[0],"rc":proc.returncode,"ran":ran,
        "summary":summary,"counts":dict(Counter(t[1] for t in cases)),
        "assertion_diagnostics":[ln.split(' tgz=')[0][:190] for ln in log.splitlines() if ln.startswith("AssertionError:")],"warnings":warnings,"failed":fails,"per_test":cases}
Path(sys.argv[3]).write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
print(summary,len(cases),report["counts"],warnings,fails)
if (before and summary!="FAILED (failures=1)") or (not before and summary!="OK"):
    print(log[-2700:])
    raise SystemExit(1)
