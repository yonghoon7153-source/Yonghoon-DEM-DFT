"""Check requested pins and change scope from Git objects. No result data are displayed."""
import hashlib, json, re, subprocess, sys
from pathlib import Path
repo=Path(sys.argv[1]).resolve()
def git(*args):
    return subprocess.check_output(["git","-c","safe.directory="+repo.as_posix(),"-C",str(repo),*args])
def paths(a,b):
    return [s.split("\t") for s in git("diff","--name-status",a,b).decode().splitlines()]
approved="487340c55dfa6e3dac06032b0753424a2f0f23f5"
red="845610bedabdd9801fc9440b1746250d7c818fc7"
green="e5b31841c3d278560f20ba6d631d9a3936b8a933"
tip="59958c01a62829fe37f07778297d7c17a5e19ff6"
assert all(git("rev-parse",c+"^").decode().strip()==p for c,p in [(red,approved),(green,red),(tip,green)])
prefix="docs/reviews/suyoung_3d_wave1g_10c12c_conv_20261211/"
tests=["scripts/test_suyoung_3d_wave1g.py","scripts/test_suyoung_3d_wave1g_block.py"]
impl=["scripts/suyoung_3d_wave1g.py","scripts/make_suyoung_3d_wave1g_block.py",prefix+"w1g_run.sh",prefix+"w1g_block.txt"]
expected=dict(zip([impl[0],impl[1],tests[0],tests[1],impl[2],impl[3]],["d2423b5dc81f13fdf84c215266e41ca2ab21c2ca1b5ba8b5971999cf977b3707","76485cbf2f5800d89fcb749f0008e00686730d2c050ea741c32d84a3435de37c","f0be5d606ff9c2e6ab7064cb91d995713af54f9278fc32afa80c65a7be828151","ecde350d652765643738e6aa83bdc4cbadef451cdb24ba723f5adbcf10a55870","11e8ad071febd4e33d12e965385b96e3840d526f802eaf16924784f9d9f1a291","80e430c6a345e1ee900960991f9bed2b651d602e5d32101eb28b7f1d1891f63f"]))
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sorted(paths(approved,red))==sorted([["A",x] for x in tests])
delta=paths(approved,tip)
assert all(p in tests+impl or p.startswith(("docs/collab/agy_to_claude/","docs/reviews/codex_w1g_tools_request")) for _,p in delta)
assert all(sha(git("show",tip+":"+p))==sha((repo/p).read_bytes())==v for p,v in expected.items())
lockfiles = dict(zip(["scripts/suyoung_3d_am_benchmark.py","scripts/suyoung_3d_stage4_dev.py","scripts/additives.py","scripts/suyoung_3d_wave1f.py",prefix+"preregistration_draft.md"],["76d0cf3a794732de3f2e462abf5de375d2b1dffe00398b3cb883fcb662c553de","3556aa8f3ecc807a261fa2ca0f22aacd27c9a0998045e73ae8001a85bbe03f22","e22782501ddb0d2bd5ac8cce381c48ff3b0c1bbb570489f4f6345612dc79d84a","5f69e3a26345e9e5565ef5256740de697a06e5ea7ce3c59a4754aba1105b3a82","4f62b190790cf6860419603eb46bf500c25c431ab8545cb4549682157d9a531b"]))
for p,v in lockfiles.items(): assert sha((repo/p).read_bytes())==v
shared=["CLAUDE.md","docs/reviews/findings.json","docs/session_20260923_progress.md","docs/data/suyoung_3d_wave1f_20261211"]
for p in list(lockfiles)+shared: assert git("rev-parse",approved+":"+p)==git("rev-parse",tip+":"+p)
print(json.dumps(dict(approved=approved,red=red,green=green,changes_from_approved=delta,changed_asset_digests=expected,locked=lockfiles,shared_and_seal_unchanged=shared),indent=2))
