"""주 세션 확인 (읽기만 · 기록 밖) — 실행기 운영 계획의 고정값이 지금 저장소 · 컨테이너와 맞는지 눈으로 볼 수 있게 견준다.
precheck 가 아니다: 실행기의 checks() · main() 을 부르지 않고, 계획 (production_plan) 의 값만 읽어 따로 견준다. 쓰기 0 · 네트워크 0 · SP₀ 만들지 않음."""
import hashlib
import importlib.util
import os
import platform
import subprocess
import sys
import time
from pathlib import Path

REPO = Path("/home/user/Yonghoon-DEM-DFT")
RUN = REPO / "bms-balancing/scripts/reil_c4_env_rebuild_run.py"
spec = importlib.util.spec_from_file_location("runner_ro", RUN)
M = importlib.util.module_from_spec(spec)
spec.loader.exec_module(M)
plan = M.production_plan()


def git(*a):
    return subprocess.run(["git", "-C", str(REPO), "--no-optional-locks", *a], capture_output=True, text=True)


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


bad = []
print("plan.repo", plan["repo"], "| sp exists:", os.path.lexists(plan["sp"]), "| sp parent dir:", plan["sp"].parent.is_dir())
t = time.monotonic()
g = git("rev-parse", *M.TARGET_ARGS, "refs/heads/claude/14-gate-code-review-9qkx05", "HEAD", "--symbolic-full-name", "HEAD")
print("rev-parse rc", g.returncode, g.stdout.splitlines(), f"{time.monotonic() - t:.3f}s")
for p, w in plan["protected_trees"].items():
    got = git("rev-parse", f"HEAD:{p}").stdout.strip()
    if got != w:
        bad.append(("tree", p, w, got))
for p, w in plan["protected_files"].items():
    f = REPO / p
    got = sha(f) if f.is_file() else None
    if got != w:
        bad.append(("file", p, w, got))
print("trees", len(plan["protected_trees"]), "files", len(plan["protected_files"]), "bad so far", bad)
exp = plan["interpreter"]
now = {"path": exp["path"], "is_symlink": os.path.islink(exp["path"]), "size": os.path.getsize(exp["path"]), "sha256": sha(exp["path"]),
       "version": platform.python_version(), "build": list(platform.python_build()), "compiler": platform.python_compiler(),
       "implementation": platform.python_implementation(), "system": platform.system(), "machine": platform.machine(),
       "libc": " ".join(platform.libc_ver()).strip()}
bad += [("interp", k, w, now[k]) for k, w in exp.items() if now[k] != w]
for k, w in plan["deb"].items():
    q = subprocess.run(plan["dpkg_query"] + [k], capture_output=True, text=True)
    if q.returncode or q.stdout != w:
        bad.append(("deb", k, w, q.stdout))
dv = subprocess.run(plan["dpkg_v"] + [plan["dpkg_verify"]["package"]], capture_output=True, text=True)
print("dpkg -V rc", dv.returncode, repr(dv.stdout))
if dv.returncode or dv.stdout != plan["dpkg_verify"]["stdout"]:
    bad.append(("dpkg_verify", dv.returncode, dv.stdout))
bad += [("source", p, w) for p, w in plan["source_sha"].items() if sha(p) != w]
for name, w in {"pip-24.0-py3-none-any.whl": "9c51d6ade96c424e64356a9337fe15be2cce412b3ddb962f3efb61f63001d118",
                "setuptools-79.0.1-py3-none-any.whl": "e147c0549f27767ba362f9da434eab9c5dc0045d5304feb602a0af001089fc51"}.items():
    f = Path("/usr/lib/python3.11/ensurepip/_bundled") / name
    if not f.is_file() or sha(f) != w:
        bad.append(("bundled", name))
cert = os.environ.get("PIP_CERT")
print("PIP_CERT set:", bool(cert), "| is file:", bool(cert and os.path.isfile(cert)))
foreign = M.foreign_git_env(os.environ)                      # v5 — 허용 밖의 이름 (값은 찍지 않는다)
print("GIT_* names:", len([k for k in os.environ if k.startswith("GIT_")]), "| foreign:", foreign)
if foreign:
    bad.append(("git env", foreign))
rr = git("--no-replace-objects", "for-each-ref", "--format=%(refname)", "refs/replace/")
names = [ln.split(b"\n", 1)[0].decode("utf-8", "replace") for ln in subprocess.run(["git", "-C", str(REPO), "--no-optional-locks", "config", "--local", "--includes", "-z", "--list"], capture_output=True).stdout.split(b"\0") if ln]
runs = [n for n in names if M.RUNS_PROGRAM.fullmatch(n)]
grafts = os.path.lexists(REPO / ".git/info/grafts")
print("replace refs:", rr.returncode, len(rr.stdout.splitlines()), "| grafts:", grafts, "| filter/textconv config:", runs)
if rr.returncode or rr.stdout.strip() or runs or grafts:
    bad.append(("replace/filter/grafts", rr.returncode, runs, grafts))
ls = subprocess.run(["git", "-C", str(REPO), "--no-optional-locks", "ls-files", "-s", "-v", "-z"], capture_output=True)
ent = [e for e in ls.stdout.split(b"\0") if e]
hidden, subm = sum(1 for e in ent if e[:2] != b"H "), sum(1 for e in ent if e[2:9] == b"160000 ")
print("index entries:", len(ent), "| hidden flags:", hidden, "| submodules:", subm, "| commit-graph:", any(os.path.lexists(REPO / ".git/objects/info" / x) for x in ("commit-graph", "commit-graphs")))
if ls.returncode or not ent or hidden or subm:
    bad.append(("index flags / submodules", ls.returncode, hidden, subm))
ver = subprocess.run(["git", "--version"], capture_output=True, text=True).stdout.strip()
print("git:", ver)
if ver != "git version 2.43.0":
    bad.append(("git version", ver))
print("~/.netrc:", os.path.exists(os.path.expanduser("~/.netrc")), "| E2 exists:", os.path.lexists(plan["repo"] / plan["E_rel"]))
s = os.statvfs(str(REPO))
print("free bytes ok:", s.f_bavail * s.f_frsize >= plan["free_min"], s.f_bavail * s.f_frsize)
for label, args in (("log -S", ["log", "--format=%H", f"-S{M.APPROVAL_FENCE}", "--", plan["ledger_rel"]]),
                    ("status all", ["status", "--porcelain=v1", "--untracked-files=all"]),
                    ("config gpgsign", ["config", "--bool", "commit.gpgsign"]),
                    ("config hooksPath", ["config", "core.hooksPath"]), ("config worktree", ["config", "core.worktree"]),
                    ("config fsmonitor", ["config", "core.fsmonitor"])):
    t = time.monotonic()
    g = git(*args)
    print(f"{label}: rc {g.returncode} lines {len(g.stdout.splitlines())} {time.monotonic() - t:.2f}s", g.stdout.strip()[:80] if "config" in label else "")
# 넷째 고정 — 단계의 자식이 물려받는 것 · 컴파일 사본 (이름만)
py = sorted(k for k in os.environ if k.lstrip("_").startswith("PYTHON"))
ld = sorted(k for k in os.environ if k.startswith("LD_"))
caches = sorted(str(q.relative_to(REPO)) for d in ("degradation-degeneracy/tools", "bms-balancing/scripts") for q in (REPO / d).rglob("__pycache__"))
print("PYTHON*:", py, "| kept:", M.PY_KEEP, "| LD_*:", ld, "| __pycache__:", caches)
if set(py) - set(M.PY_KEEP) or ld or caches:
    bad.append(("python/ld names or __pycache__", py, ld, caches))
magic, lib = importlib.util.MAGIC_NUMBER, Path("/usr/lib/python3.11")      # S1–S6 의 파이썬은 -B 없이 돈다 — 시스템 모듈에 유효한 컴파일 사본이 없는 자리
no_pyc, n_py = {}, 0
for f in sorted(lib.rglob("*.py")):
    n_py += 1
    try:
        h, st = Path(importlib.util.cache_from_source(str(f), optimization="")).read_bytes()[:16], f.stat()
        ok = h[:4] == magic and (h[4] & 1 or (int.from_bytes(h[8:12], "little"), int.from_bytes(h[12:16], "little")) == (int(st.st_mtime) & 0xFFFFFFFF, st.st_size & 0xFFFFFFFF))
    except OSError:
        ok = False
    if not ok:
        k = f.relative_to(lib).parts[0]
        no_pyc[k] = no_pyc.get(k, 0) + 1
print("system modules:", n_py, "| without a valid .pyc:", no_pyc)
if set(no_pyc) - {"distutils", "lib2to3", "config-3.11-x86_64-linux-gnu"}:
    bad.append(("system modules without valid .pyc", no_pyc))
print("BAD", bad)
sys.exit(1 if bad else 0)
