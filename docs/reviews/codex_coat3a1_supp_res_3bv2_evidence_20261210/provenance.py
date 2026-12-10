"""Run at the root of the replay tree. Only reads the supplement and its cited code."""
from pathlib import Path
import hashlib, json, math, re, subprocess, sys

d=Path("docs/data/coating_stage3a1_supp_20261210")
def sha(b):
    return hashlib.sha256(b).hexdigest()
def git(*args):
    return subprocess.check_output(["git","-c","safe.directory="+Path.cwd().as_posix(),*args])
def read(p):
    return json.loads(p.read_bytes())
def verify_list(p, raw=False):
    seen=set()
    for row in p.read_text(encoding="utf8").splitlines():
        h,k=row.split(None,1)
        assert k not in seen and ".." not in k and not Path(k).is_absolute()
        seen.add(k)
        f=raw_sum if raw and k=="stage3a1_supp_summary.json" else d/k
        assert sha(f.read_bytes())==h
    return len(seen)
raw_sum=next(d.glob("stage3a1_supp_summary_*_raw.json"))
formal_sum=d/"stage3a1_supp_summary.json"
results={"sealed_checks":verify_list(d/"SHA256SUMS.txt"),"raw_checks":verify_list(next(d.glob("SHA256SUMS_*_raw.txt")),True)}
assert (results["sealed_checks"],results["raw_checks"])==(8,5)
runner="scripts/coating_stage3a1_supp_runner.py"
solver="scripts/coating_mpm_stage3a.py"
hist=git("log","--format=%H","--",runner).decode().split()
past={sha(git("show",h+":"+runner)) for h in hist}
results["solver"]=sha(Path(solver).read_bytes())
assert results["solver"]=="4a06dcd79bce0d3c9e1cf6478b5929fcf4e512a493df30660eb155001446e6e2"
for tag,fi in [("formal",formal_sum),("raw",raw_sum)]:
    j=read(fi)
    assert j["label"]=="DEVELOPMENT_DATA_ONLY" and all(j[k] is False for k in ("physics_result","stage3_go","three_dimensional_go"))
    p=j["provenance"]
    sources={**p["pinned_7_sources"],**p["code_hashes"]}
    assert len(sources)==17 and all(sha(Path(k).read_bytes())==v for k,v in sources.items())
    h=p["supp_runner_sha256"]
    assert h in past and (h==sha(Path(runner).read_bytes()))==(tag=="formal")
    results[tag]={"verdict":j["verdict"],"n_matching_sources":len(sources),"runner_sha256":h,
        "python":p["python_version"],"numpy":p["numpy_version"],"head":p["git_head_sha"],
        "thread_values_one":sum(str(v)=="1" for v in p["thread_env"].values())}
env=read(next(d.glob("env_*.json")))
results["recorded_environment"]={k:env[k] for k in ["python_version","numpy_version","nproc_count","os_cpu_count","workers"]}
files=[p for p in d.rglob("*") if p.is_file()]
bs=[p.read_bytes() for p in files]
pat=rb'(?i)(?:\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b|[a-z]:[\\/]|[\\/](?:home|users|root)[\\/]|[\w.+-]+@[\w.-]+\.\w+)'
results["input_hygiene"]={"files":len(files),"CR":sum(b.count(b"\r") for b in bs),
    "BOM":sum(b.startswith(b"\xef\xbb\xbf") for b in bs),
    "ip_path_email_files":sum(bool(re.search(pat,b)) for b in bs),
    "machine_alias_present_in_data":sum(env["machine"].encode() in b for b in bs),
    "machine_alias_in_filenames":sum(env["machine"] in p.name for p in files)}
results["normal_example_not_measurement"]={str(deg):{"passes_five_degree_rule":deg<=5,
    "tangential_fraction_of_unit_normal_impulse":math.sin(math.radians(deg))} for deg in [0,5,6]}
sys.stdout.buffer.write((json.dumps(results,indent=2,sort_keys=True,allow_nan=False)+"\n").encode())
