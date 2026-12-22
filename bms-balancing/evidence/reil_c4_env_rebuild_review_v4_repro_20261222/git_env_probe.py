"""주 세션 확인 (2026-12-22 · agy v4 회신 [A] 의 CG-N1 · Codex v4 회신 [C] 의 CG-B1 · CG-B2 의 고침 방향) — 임시 저장소에서만.
A 접붙임 · 대체 ref 가 조상 판정 · 파일 읽기를 바꾸는가 / B 고정한 git 환경이 A 와 추적 · 훅 · fsmonitor 를 모두 끄고 서명은 그대로 되는가 /
C .git/info/grafts / D git 이 아닌 같은 갈래: SSLKEYLOGFILE (실행기의 자식 env 거르기는 v4 바이트에서 함수만 부름 · pip 는 TLS 문맥 생성만 · 네트워크 0) /
E 서명 임시 파일의 자리.  usage: python3.11 -I -B git_env_probe.py REPO WORKDIR PIP_PYTHON"""
import importlib.util, os, subprocess, sys, tempfile
from pathlib import Path
from types import SimpleNamespace

REPO, WORK, PIP_PY = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), sys.argv[3]
BASE = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
SAFE = {"GIT_NO_REPLACE_OBJECTS": "1", "GIT_TRACE2": "0", "GIT_TRACE2_EVENT": "0", "GIT_TRACE2_PERF": "0"}
FLAGS = ["--no-optional-locks", "--no-replace-objects", "-c", "core.hooksPath=/dev/null", "-c", "core.fsmonitor=false"]


def g(repo, *a, env=None, flags=(), inp=None):
    return subprocess.run(["git", "-C", str(repo), *flags, *a], capture_output=True, text=True, env=env or BASE, input=inp)


def new_repo(p):
    subprocess.run(["git", "init", "-q", str(p)], check=True, env=BASE)
    return p


def commit(r, txt, *par):
    (r / "a").write_text(txt); g(r, "add", "a"); t = g(r, "write-tree").stdout.strip()
    return g(r, "commit-tree", t, *[x for p in par for x in ("-p", p)], "-m", txt.splitlines()[0]).stdout.strip(), t


with tempfile.TemporaryDirectory(prefix="gp_", dir=WORK) as td:
    td = Path(td)
    print(subprocess.run(["git", "--version"], capture_output=True, text=True).stdout.strip())

    print("\n== A 접붙임 · 대체 ref (agy CG-N1)")
    r = new_repo(td / "a"); x, _ = commit(r, "x\n"); y, _ = commit(r, "y\n"); z, _ = commit(r, "z\n", y)
    anc = lambda o, **e: g(r, "merge-base", "--is-ancestor", o, z, env={**BASE, **e}).returncode
    gf = td / "graft"; gf.write_text(f"{z} {x}\n")
    print("  조상 아닌 x 의 판정 rc — 기준", anc(x), "· GIT_GRAFT_FILE 로 부모를 x 로 꾸밈", anc(x, GIT_GRAFT_FILE=str(gf)))
    b1 = g(r, "rev-parse", f"{z}:a").stdout.strip(); b2 = g(r, "hash-object", "-w", "--stdin", inp="two\n").stdout.strip()
    show = lambda **e: g(r, "show", f"{z}:a", env={**BASE, **e}).stdout.strip()
    g(r, "update-ref", f"refs/other/{b1}", b2)
    print("  z:a 읽기 — 기준", show(), "· refs/other/ + GIT_REPLACE_REF_BASE", show(GIT_REPLACE_REF_BASE="refs/other/"))
    g(r, "update-ref", f"refs/replace/{b1}", b2)
    print("  refs/replace/ (env 0)", show(), "· GIT_NO_REPLACE_OBJECTS=1", show(GIT_NO_REPLACE_OBJECTS="1"))

    print("\n== B 고정한 git 환경 (추적 env + trace2 설정 셋 + 훅 둘 + fsmonitor + 대체 커밋을 한 저장소에 모두 켬)")
    r = new_repo(td / "b"); c1, t1 = commit(r, "one\n"); br = g(r, "symbolic-ref", "HEAD").stdout.strip(); g(r, "update-ref", br, c1)
    log = td / "t.log"; home = td / "home"; home.mkdir()
    (home / ".gitconfig").write_text(f"[include]\n\tpath = {os.path.expanduser('~')}/.gitconfig\n[trace2]\n\tnormalTarget = {log}\n\teventTarget = {log}\n\tperfTarget = {log}\n")
    for hk in ("reference-transaction", "post-index-change"):
        h = r / ".git/hooks" / hk; h.parent.mkdir(exist_ok=True); h.write_text(f"#!/bin/sh\necho {hk} >> '{log}'\n"); h.chmod(0o755)
    fs = td / "fsm.sh"; fs.write_text(f"#!/bin/sh\necho fsm >> '{log}'\nexit 1\n"); fs.chmod(0o755); g(r, "config", "core.fsmonitor", str(fs))
    c1p, t1p = commit(r, "one\nextra\n"); g(r, "replace", c1, c1p)

    def session(env, flags):
        log.write_bytes(b""); iso = td / "iso"; iso.unlink(missing_ok=True); idx = {**env, "GIT_INDEX_FILE": str(iso)}
        g(r, "status", "--porcelain", env=env, flags=flags); g(r, "read-tree", c1, env=idx, flags=flags)
        nt = g(r, "write-tree", env=idx, flags=flags).stdout.strip()
        cc = g(r, "commit-tree", "-S", nt, "-p", c1, "-F", "-", env=env, flags=flags, inp="msg\n"); new = cc.stdout.strip()
        u = g(r, "update-ref", br, new, c1, env=env, flags=flags); n = log.stat().st_size
        raw = g(r, "--no-replace-objects", "cat-file", "commit", new).stdout if new else ""
        g(r, "update-ref", br, c1)
        return f"출력 파일 {n} B · 읽은 tree = 원래 H {nt == t1} · = 대체 H′ {nt == t1p} · 서명 {'gpgsig ' in raw} · commit-tree rc {cc.returncode} · update-ref rc {u.returncode}"
    bad = {**BASE, "HOME": str(home), "GIT_TRACE": str(log)}
    print("  v4 꼴 (재지정 7 만 뺌)      ", session(bad, ["--no-optional-locks"]))
    print("  고정 (GIT_* 0 + 끄는 값)    ", session({**{k: v for k, v in bad.items() if not k.startswith("GIT_")}, **SAFE}, FLAGS))

    print("\n== C .git/info/grafts")
    r = new_repo(td / "c"); x, _ = commit(r, "x\n"); y, _ = commit(r, "y\n"); z, _ = commit(r, "z\n", y)
    (r / ".git/info").mkdir(exist_ok=True); (r / ".git/info/grafts").write_text(f"{z} {x}\n")
    for tag, env in (("고정 환경 그대로", SAFE), ("+ GIT_GRAFT_FILE=/dev/null", {**SAFE, "GIT_GRAFT_FILE": "/dev/null"})):
        p, q = g(r, "merge-base", "--is-ancestor", x, z, env={**BASE, **env}, flags=FLAGS), g(r, "merge-base", "--is-ancestor", y, z, env={**BASE, **env}, flags=FLAGS)
        print(f"  {tag}: 꾸민 부모 x rc {p.returncode} · 진짜 부모 y rc {q.returncode} · stderr {len(p.stderr)} B")

    print("\n== D SSLKEYLOGFILE (git 아님 · 같은 갈래)")
    s = importlib.util.spec_from_file_location("run_v4", REPO / "bms-balancing/scripts/reil_c4_env_rebuild_run.py")
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    names = ["PATH", "SSLKEYLOGFILE", "GIT_TRACE", "PIP_LOG", "PIP_CERT", "PYTHONPATH", "SSL_CERT_FILE"]
    kept, _rec = m.Run.child_env(SimpleNamespace(environ={k: "x" for k in names}), {})
    print("  실행기 child_env 를 지나 자식에 남는 이름:", sorted(kept), "· 빠진 이름:", sorted(set(names) - set(kept)))
    f = td / "keys.log"
    code = "from pip._vendor.urllib3.util.ssl_ import create_urllib3_context as c; c(); import pip, sys; print('pip', pip.__version__, '· python', sys.version.split()[0])"
    p = subprocess.run([PIP_PY, "-I", "-B", "-c", code], capture_output=True, text=True, env={**BASE, "SSLKEYLOGFILE": str(f)})
    print("  TLS 문맥 생성만 (-I ·", p.stdout.strip() + ") rc", p.returncode, "· 그 파일", f"{f.stat().st_size} B" if f.exists() else "없음")

    print("\n== E 서명 임시 파일의 자리 (TMPDIR 을 없는 폴더로)")
    r = new_repo(td / "e"); c, t = commit(r, "one\n")
    for tag, tmp in (("있는 폴더", str(td)), ("없는 폴더", str(td / "nope"))):
        p = g(r, "commit-tree", "-S", t, "-m", "s", env={**BASE, "TMPDIR": tmp})
        print(f"  TMPDIR = {tag}: rc {p.returncode}")
