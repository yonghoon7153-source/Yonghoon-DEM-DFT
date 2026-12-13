"""Check requested pins and change scope from Git objects. No result data are displayed."""
import hashlib, json, re, subprocess, sys
from pathlib import Path
repo=Path(sys.argv[1]).resolve()
def git(*args):
    return subprocess.check_output(["git","-c","safe.directory="+repo.as_posix(),"-C",str(repo),*args])
def paths(a,b):
    return [s.split("\t") for s in git("diff","--name-status",a,b).decode().splitlines()]
approved="14a68fc14f7f76a14b920a4e1b4eda5a638cf6bf"
red="8a6ffdef25be02d0454fa31149177a06238a9e13"
green="f38854ce0bfd73100fe313be8015d28b15072ed2"
tip="3f1d95020b4ab7711f522cfb6760303137c1a0a6"
assert all(git("rev-parse",c+"^").decode().strip()==p for c,p in [(red,approved),(green,red),(tip,green)])
prefix="docs/reviews/suyoung_3d_wave1g_10c12c_conv_20261211/"
tests=["scripts/test_suyoung_3d_wave1g.py","scripts/test_suyoung_3d_wave1g_block.py"]
impl=["scripts/suyoung_3d_wave1g.py","scripts/make_suyoung_3d_wave1g_block.py",prefix+"w1g_run.sh",prefix+"w1g_block.txt"]
req=(repo/"docs/reviews/codex_w1g_tools5_closure_request_20261213.md").read_text(encoding="utf8")
pins=re.findall(r"^\| \x60([^\x60]+)\x60 \| ([0-9,]+) \| ([0-9a-f]{64}) \|",req,re.M)
expected={p:h for p,n,h in pins}
assert len(expected)==6
for p,n,h in pins: assert (repo/p).stat().st_size==int(n.replace(",",""))
assert sorted(paths(red,green))==sorted([["M",x] for x in impl[2:]])
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sorted(paths(approved,red))==sorted([["M",x] for x in tests[1:]])
delta=paths(approved,tip)
assert all(p in tests+impl or p.startswith(("docs/collab/agy_to_claude/","docs/reviews/codex_w1g_tools5_closure_request")) for _,p in delta)
assert all(sha(git("show",tip+":"+p))==sha((repo/p).read_bytes())==v for p,v in expected.items())
lockfiles = dict(zip(["scripts/suyoung_3d_am_benchmark.py","scripts/suyoung_3d_stage4_dev.py","scripts/additives.py","scripts/suyoung_3d_wave1f.py",prefix+"preregistration_draft.md"],["76d0cf3a794732de3f2e462abf5de375d2b1dffe00398b3cb883fcb662c553de","3556aa8f3ecc807a261fa2ca0f22aacd27c9a0998045e73ae8001a85bbe03f22","e22782501ddb0d2bd5ac8cce381c48ff3b0c1bbb570489f4f6345612dc79d84a","5f69e3a26345e9e5565ef5256740de697a06e5ea7ce3c59a4754aba1105b3a82","4f62b190790cf6860419603eb46bf500c25c431ab8545cb4549682157d9a531b"]))
for p,v in lockfiles.items(): assert sha((repo/p).read_bytes())==v
shared=["CLAUDE.md","docs/reviews/findings.json","docs/session_20260923_progress.md","docs/data/suyoung_3d_wave1f_20261211"]
for p in list(lockfiles)+shared: assert git("rev-parse",approved+":"+p)==git("rev-parse",tip+":"+p)
sys.path.insert(0,str(repo/"scripts"))
import suyoung_3d_wave1g as w
checks={}
for p in impl[-2:]:
    b=(repo/p).read_bytes()
    body=b.split(b"\n",1)[1] if p.endswith(".sh") else b
    e=dict(extra_bang=body.count(b"!"),tab=b.count(b"\t"),cr=b.count(b"\r"),
           bom=int(b.startswith(bytes([239,187,191]))),hygiene=len(w._FORBIDDEN_HYGIENE_RE.findall(b.decode())))
    assert not any(e.values())
    checks[p]=e
check=subprocess.run([sys.executable,"-B",str(repo/impl[1]),"--check"],capture_output=True)
assert check.returncode==0 and b"SYNC_OK" in check.stdout,check
assert len(delta)==5
before="8e38db5df672a18cb8294091046c5008cb89f790"
for p in list(lockfiles)+shared:
    assert git("rev-parse",before+":"+p)==git("rev-parse",tip+":"+p)
assert not git("diff","--name-only",before,approved,"--","scripts")
before_coat=[p for p in git("ls-tree","-r","--name-only",before,"docs/data").decode().splitlines() if "coating_stage3" in p.lower()]
stable=[impl[0],impl[1],tests[0]]
t3='348b0d23feec01fbeffbf39d8c9b48c34e91a92b'
for p in stable:assert git('show',t3+':'+p)==git("show",before+":"+p)==git("show",tip+":"+p)==(repo/p).read_bytes()
assert not git("diff","--name-only",before,tip,"--","docs/data")
changed=set(p for flag,p in paths(before,tip))
assert not (set(before_coat)&changed)
assert not [p for p in changed if p.startswith("scripts/") and p not in impl+tests]

print(json.dumps(dict(unchanged_evaluator_files=stable,coating_prior_data_paths=len(before_coat),prior_136_locks_unchanged=True,evaluator_132_136_140_identical=True,block_check='SYNC_OK',hygiene=checks,approved=approved,red=red,green=green,changes_from_approved=delta,changed_asset_digests=expected,locked=lockfiles,shared_and_seal_unchanged=shared),indent=2))
