"""Print only portable metadata from the local run logs. These logs stay outside the checkout."""
from pathlib import Path
import sys,json,re,hashlib
sys.stdout.reconfigure(newline="\n")
p=Path(sys.argv[1])
def text(name):return (p/name).read_text(encoding="utf8")
for name in ["check","check2"]:
    j=json.loads(text(name+".json"))
    print(name,*(j[k] for k in ["status","python_version","numpy_version","env_key_complete","locked_core_files"]),j["geometry_s404"])
for log in ["light","light2","heavy","r2","r2full"]:
    data=text(log+".log")
    print(log,re.findall(r"^Ran .*|^OK .*|^OK$|^FAILED .*",data,re.M),re.findall(r"^(?:FAIL|ERROR): (test_\d+)",data,re.M),"file_missing",data.count("FileNotFoundError:"),"warning",len(re.findall(r"Warning:",data)))
print("threadpoolctl 3.6.0 present in scratch", "threadpoolctl-3.6.0" in text("bootstrap.log"))
print("plan bytes SHA256",len((p/"plan.json").read_bytes()),hashlib.sha256((p/"plan.json").read_bytes()).hexdigest())
print(text("sync.log").strip())
def lines(name):return [json.loads(line) for line in text(name).splitlines() if line.startswith("{")]
official=lines("official.jsonl")
print(official[0],official[-1])
print("nonzero maker",[x["id"] for x in official if x.get("maker_rc")])
print("error seen in tail",[x["id"] for x in official if "ERROR:" in x.get("tail","")])
all_cases=[]
for name in ["mutants.out","extra_mutants.out"]:
    cases=lines(name)
    print(name,"cases",len(cases),"first pass survivors",[x["line"] for x in cases if x["rc"]==0],
          "errors",[x["line"] for x in cases if x["result"].startswith("ERROR:")])
    all_cases.extend(cases)
target=[x["line"] for x in all_cases if x["rc"]==0]
full=[lines("surv%d.out"%i)[0] for i in target]
print("full suite (first mutant per line)",len(full),"survived",sorted(x["line"] for x in full if x["rc"]==0))
print("total",len(all_cases),"still survived",sum(x["rc"]==0 for x in full))
