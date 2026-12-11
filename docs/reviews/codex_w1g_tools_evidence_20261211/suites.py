"""Replay the test-first and completed tests using an isolated local checkout and POSIX Python with NumPy."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

root = Path(sys.argv[1]).resolve()
out = Path(sys.argv[2]).resolve()
red = "845610bedabdd9801fc9440b1746250d7c818fc7"
green = "e5b31841c3d278560f20ba6d631d9a3936b8a933"
test_g = ["scripts.test_suyoung_3d_wave1g", "scripts.test_suyoung_3d_wave1g_block"]
test_f = ["scripts.test_suyoung_3d_wave1f"]
def git(*args):
    return subprocess.check_output(["git","-c","safe.directory="+root.as_posix(),"-C",str(root),*args])
def run(cwd,mods):
    env={**os.environ, "PYTHONDONTWRITEBYTECODE":"1","PYTHONUTF8":"1","OPENBLAS_NUM_THREADS":"1","OMP_NUM_THREADS":"1"}
    cmd=[sys.executable, "-B","-W","default","-m","unittest","-v",*mods]
    r=subprocess.run(cmd,cwd=cwd,env=env,capture_output=True,text=True)
    log=r.stderr+"\n"+r.stdout
    labels = re.findall(r"^test_(\d+)[^\n]*?\(scripts\.test_suyoung_3d_(wave1[fg](?:_block)?)\.",log,re.M)
    cases=[{"suite":suite,"case":idx} for idx,suite in labels]
    warning_rows=[]
    for line in log.splitlines():
        found=re.search(r"([^\\/ :]+\.py):(\d+): (\w*Warning): (.+)$",line)
        if found:
            name,lineno,kind,message=found.groups()
            warning_rows.append({"file":name,"line":lineno,"category":kind,"message":message})
    count=re.search(r"Ran (\d+) tests?",log)
    if r.returncode:
        print(log[-5500:],file=sys.stderr)
    summary={"rc":r.returncode,"ran":int(count[1]) if count else None,"cases":cases,
      "warnings":len(warning_rows), "warning_rows":warning_rows, "python":sys.version.split()[0],
      "summary":next((line for line in reversed(log.splitlines()) if line.startswith(("OK","FAILED ("))),""),
      "missing_wave1g_module":("No module named 'suyoung_3d_wave1g'" in log),
      "missing_generator":("make_suyoung_3d_wave1g_block.py missing" in log)}
    return summary
with tempfile.TemporaryDirectory(prefix="w1g_red_") as td:
    rd=Path(td)
    for n in ["test_suyoung_3d_wave1g","test_suyoung_3d_wave1g_block","suyoung_3d_am_benchmark","suyoung_3d_stage4_dev","additives","suyoung_3d_wave1f"]:
        p="scripts/"+n+".py"
        (rd/p).parent.mkdir(parents=True,exist_ok=True)
        (rd/p).write_bytes(git("show",red+":"+p))
    before=run(rd,test_g)
assert not git("diff","--name-only",green,"59958c01a62829fe37f07778297d7c17a5e19ff6","--","scripts","docs/data/suyoung_3d_wave1f_20261211","docs/reviews/suyoung_3d_wave1g_10c12c_conv_20261211")
after=run(root,test_g+test_f)
out.write_text(json.dumps(dict(before=before,after=after),indent=2)+"\n",encoding="utf8")
print(before["summary"],after["summary"],after["ran"],after["warnings"])
