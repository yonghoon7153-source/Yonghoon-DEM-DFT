"""git 사실 확인 (2026-12-22 · 원장 §198 · 요청서 v5 의 재료) — v5 의 실행기 git (Run.git 의 고정 인자 · env) 이 기대는 이 컨테이너 git 의 동작을 하나씩 본다.

  /usr/bin/python3.11 -I -B probe_git_facts.py            (임시 저장소만 · 진짜 저장소 · 네트워크 0)
  /usr/bin/python3.11 -I -B probe_git_facts.py --sign     (+ 이 컨테이너의 진짜 서명 도구를 임시 저장소에서 한 번 부른다 — v5 의 commit-tree 호출 꼴)

줄마다 '사실: 잰 값' 이고, 잰 값이 기대와 다르면 앞에 '다름' 이 붙고 rc 1. 사용자 설정의 값 · 이름은 적지 않는다.
"""
import hashlib
import os
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

BASE = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
CLOSED = {"GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null"}
FIXED = {"GIT_NO_LAZY_FETCH": "1", "GIT_ATTR_NOSYSTEM": "1", "GIT_TRACE2": "0", "GIT_TRACE2_PERF": "0", "GIT_TRACE2_EVENT": "0"}
FLAGS = ("--no-optional-locks", "--no-replace-objects", "-c", "core.hooksPath=/dev/null", "-c", "core.fsmonitor=false", "-c", "core.attributesFile=/dev/null",
         "-c", "core.excludesFile=/dev/null", "-c", "core.checkStat=minimal", "-c", "core.trustctime=false",
         "-c", "core.ignoreCase=false", "-c", "core.fileMode=true", "-c", "core.symlinks=true", "-c", "log.showSignature=false")
BAD = []


def g(repo, *a, env=None, flags=(), inp=None):
    return subprocess.run(["git", "-C", str(repo), *flags, *a], capture_output=True, text=True, env={**BASE, **CLOSED} if env is None else env, input=inp, timeout=60)


def fact(text: str, got, want) -> None:
    ok = got == want
    if not ok:
        BAD.append(text)
    print(f"{'' if ok else '다름 — '}{text}: {got!r}" + ("" if ok else f" (기대 {want!r})"), flush=True)


def new_repo(tmp: Path, name: str) -> Path:
    r = tmp / name
    r.mkdir()
    g(r, "init", "-q", "-b", "main")
    for k, v in (("user.name", "probe"), ("user.email", "probe@example.invalid"), ("commit.gpgsign", "false")):
        g(r, "config", k, v)
    (r / "a.txt").write_text("1\n", encoding="utf-8")
    g(r, "add", "-A")
    g(r, "commit", "-qm", "one")
    return r


def marker(tmp: Path, name: str, body: str = "cat") -> tuple:
    log, p = tmp / f"{name}.ran", tmp / f"{name}.sh"
    p.write_text(f"#!/bin/sh\necho x >> '{log}'\n{body}\n", encoding="utf-8")
    p.chmod(0o755)
    return log, p


def ran(log: Path) -> bool:
    was = log.exists()
    log.unlink(missing_ok=True)
    return was


def main() -> int:
    print(f"probe_git_facts.py sha256 {hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}")
    print(subprocess.run(["git", "--version"], capture_output=True, text=True, env=BASE).stdout.strip())
    with tempfile.TemporaryDirectory(prefix="probe_git_facts_") as tmp:
        tmp = Path(tmp)
        home = tmp / "home"
        (home / ".config/git").mkdir(parents=True)
        H = {**BASE, "HOME": str(home)}
        H.pop("XDG_CONFIG_HOME", None)
        r = new_repo(tmp, "r")
        # 1 추적 (trace2) — 사용자 설정으로 켜진 것은 env 셋을 0 으로 줘야 꺼진다 (하나를 빼면 그것만 켜짐)
        logs = {n: tmp / f"tr2_{n}.log" for n in ("normal", "perf", "event")}
        (home / ".gitconfig").write_text("[trace2]\n" + "".join(f"\t{n}Target = {p}\n" for n, p in logs.items()), encoding="utf-8")
        off = {k: v for k, v in FIXED.items() if k.startswith("GIT_TRACE2")}

        def wrote(env):
            g(r, "rev-parse", "HEAD", env=env)
            return [n for n, p in logs.items() if ran(p)]
        fact("1 사용자 설정의 trace2 세 파일 — 아무것도 안 끔", wrote(H), ["normal", "perf", "event"])
        fact("1 같은 설정 — env 셋을 0 으로", wrote({**H, **off}), [])
        for miss, n in (("GIT_TRACE2", "normal"), ("GIT_TRACE2_PERF", "perf"), ("GIT_TRACE2_EVENT", "event")):
            fact(f"1 같은 설정 — {miss} 만 빼면", wrote({**H, **{k: v for k, v in off.items() if k != miss}}), [n])
        g(r, "config", "trace2.normalTarget", str(logs["normal"]))
        fact("1 저장소 설정의 trace2 는 읽지 않음 (설정 닫음 · env 없음)", wrote(None), [])
        g(r, "config", "--unset", "trace2.normalTarget")
        # 2 설정을 닫아도 (GIT_CONFIG_GLOBAL=/dev/null) ~/.config/git/{ignore,attributes} 는 읽는다
        (home / ".gitconfig").write_text("", encoding="utf-8")
        (home / ".config/git/ignore").write_text("HIDE.txt\n", encoding="utf-8")
        (r / "HIDE.txt").write_text("h\n", encoding="utf-8")
        st = ("status", "--porcelain=v1", "--untracked-files=all")
        E = {**H, **CLOSED}
        fact("2 기본 무시 목록 (~/.config/git/ignore) — 설정을 닫음", g(r, *st, env=E).stdout, "")
        fact("2 같은 것 + core.excludesFile=/dev/null", g(r, *st, env=E, flags=("-c", "core.excludesFile=/dev/null")).stdout, "?? HIDE.txt\n")
        (home / ".config/git/ignore").unlink()
        log, prog = marker(tmp, "clean")
        g(r, "config", "filter.zz.clean", str(prog))
        (home / ".config/git/attributes").write_text("* filter=zz\n", encoding="utf-8")
        fact("2 기본 속성 파일 (~/.config/git/attributes) 이 저장소 필터를 돌림 — 설정을 닫음", (g(r, "add", "HIDE.txt", env=E).returncode, ran(log)), (0, True))
        g(r, "rm", "-q", "--cached", "HIDE.txt")
        fact("2 같은 것 + core.attributesFile=/dev/null", (g(r, "add", "HIDE.txt", env=E, flags=("-c", "core.attributesFile=/dev/null")).returncode, ran(log)), (0, False))
        # 3 저장소 자신의 속성 + 필터는 인자로 끌 수 없다 → 이름을 보고 거부 (checks)
        (home / ".config/git/attributes").unlink()
        (r / ".git/info").mkdir(exist_ok=True)
        (r / ".git/info/attributes").write_text("* filter=zz\n", encoding="utf-8")
        g(r, "rm", "-q", "--cached", "HIDE.txt")
        fact("3 저장소 자신의 속성 (.git/info/attributes) + 필터 — v5 의 고정 인자 · env 전부로도 돎", (g(r, "add", "HIDE.txt", env={**E, **FIXED}, flags=FLAGS).returncode, ran(log)), (0, True))
        g(r, "config", "--unset", "filter.zz.clean")
        (r / ".git/info/attributes").unlink()
        # 4 훅 — plumbing (update-ref) 도 reference-transaction 을, index 를 쓰는 명령은 post-index-change 를 돌린다
        hooks = {}
        for n in ("reference-transaction", "post-index-change"):
            hooks[n], p = marker(tmp, n)
            (r / ".git/hooks").mkdir(exist_ok=True)
            os.replace(p, r / ".git/hooks" / n)
        h = g(r, "rev-parse", "HEAD").stdout.strip()

        def hook_run(flags):
            g(r, "update-ref", "refs/heads/two", h, flags=flags)
            g(r, "reset", "-q", h, "--", "HIDE.txt", flags=flags)
            g(r, "add", "HIDE.txt", flags=flags)
            g(r, "update-ref", "-d", "refs/heads/two", flags=flags)
            return sorted(n for n, p in hooks.items() if ran(p))
        fact("4 update-ref · reset · add 가 돌린 훅", hook_run(()), ["post-index-change", "reference-transaction"])
        fact("4 같은 것 + core.hooksPath=/dev/null", hook_run(("-c", "core.hooksPath=/dev/null")), [])
        # 5 fsmonitor
        flog, fprog = marker(tmp, "fsmonitor", "printf '/\\0'")
        g(r, "config", "core.fsmonitor", str(fprog))
        fact("5 저장소 설정의 core.fsmonitor 프로그램 — status", (g(r, *st).returncode, ran(flog)), (0, True))
        fact("5 같은 것 + core.fsmonitor=false", (g(r, *st, flags=("-c", "core.fsmonitor=false")).returncode, ran(flog)), (0, False))
        g(r, "config", "--unset", "core.fsmonitor")
        # 5b status 가 남의 프로그램을 돌리거나 변경을 말하지 않는 저장소 상태 (서브모듈 · 숨김 표시) — 고정 인자 · env 전부를 줘도 그대로
        E5 = {**BASE, **CLOSED, **FIXED}
        r5, sub = new_repo(tmp, "r5"), tmp / "r5" / "sub"
        sub.mkdir()
        g(sub, "init", "-q", "-b", "main")
        for k, v in (("user.name", "probe"), ("user.email", "probe@example.invalid"), ("commit.gpgsign", "false")):
            g(sub, "config", k, v)
        for f in (sub / "f", r5 / "b.txt", r5 / "c.txt"):
            f.write_text("1\n", encoding="utf-8")
        g(sub, "add", "f")
        g(sub, "commit", "-qm", "s")
        g(r5, "add", "sub", "b.txt", "c.txt")
        g(r5, "commit", "-qm", "gitlink")
        ilog, iprog = marker(tmp, "inner_filter")
        g(sub, "config", "filter.zz.clean", str(iprog))
        (sub / ".git/info").mkdir(exist_ok=True)
        (sub / ".git/info/attributes").write_text("* filter=zz\n", encoding="utf-8")
        os.utime(sub / "f", (1, 1))
        fact("5b 서브모듈 (gitlink) 이 있는 저장소의 status — v5 의 고정 인자 · env 전부 (rc · 안쪽 저장소 설정의 필터가 돎)",
             (g(r5, *st, env=E5, flags=FLAGS).returncode, ran(ilog)), (0, True))
        g(r5, "update-index", "--assume-unchanged", "b.txt")
        g(r5, "update-index", "--skip-worktree", "c.txt")
        for n in ("a.txt", "b.txt", "c.txt"):
            (r5 / n).write_text("changed\n", encoding="utf-8")
        fact("5b 바뀐 세 파일 (보통 · assume-unchanged · skip-worktree) 의 status — v5 의 고정 인자 · env 전부",
             g(r5, *st, "--", "a.txt", "b.txt", "c.txt", env=E5, flags=FLAGS).stdout, " M a.txt\n")
        fact("5b 같은 저장소의 ls-files -s -v (표시 · 모드 · 경로)",
             [(x[0], x.split()[1], x.partition("\t")[2]) for x in g(r5, "ls-files", "-s", "-v", "-z", env=E5, flags=FLAGS).stdout.split("\0") if x],
             [("H", "100644", "a.txt"), ("h", "100644", "b.txt"), ("S", "100644", "c.txt"), ("H", "160000", "sub")])
        # 5c 저장소 자신의 설정이 status 의 비교를 느슨하게 함 — 고정 인자가 되살린다 (R5-X7) · 줄바꿈 변환 · 새 파일 캐시는 숨기지 못한다
        loose = (("core.ignoreCase", "true", lambda r: (r / "A.TXT").write_text("2\n", encoding="utf-8")), ("core.fileMode", "false", lambda r: os.chmod(r / "a.txt", 0o755)),
                 ("core.symlinks", "false", lambda r: (os.unlink(r / "lnk"), (r / "lnk").write_text("a.txt", encoding="utf-8"))))
        plain, fixed = [], []
        for i, (k, v, change) in enumerate(loose):
            rl = new_repo(tmp, f"r5c{i}")
            os.symlink("a.txt", rl / "lnk")
            g(rl, "add", "lnk")
            g(rl, "commit", "-qm", "lnk")
            g(rl, "config", k, v)
            change(rl)
            plain.append(g(rl, *st).stdout)
            fixed.append(g(rl, *st, env=E5, flags=FLAGS).stdout)
        fact("5c 저장소 설정 셋 (core.ignoreCase=true · fileMode=false · symlinks=false) 각각에서 바뀐 것 하나 — 보통 status", plain, ["", "", ""])
        fact("5c 같은 것 + v5 의 고정 인자", fixed, ["?? A.TXT\n", " M a.txt\n", " T lnk\n"])
        rn = new_repo(tmp, "r5n")
        g(rn, "config", "core.autocrlf", "true")
        (rn / ".git/info").mkdir(exist_ok=True)
        (rn / ".git/info/attributes").write_text("* text\n", encoding="utf-8")
        (rn / "a.txt").write_bytes((rn / "a.txt").read_bytes().replace(b"\n", b"\r\n"))
        fact("5c 줄바꿈만 바뀐 파일 (core.autocrlf=true + text 속성) 의 status — v5 의 고정 인자", g(rn, *st, env=E5, flags=FLAGS).stdout, " M a.txt\n")
        ru = new_repo(tmp, "r5u")
        g(ru, "config", "core.untrackedCache", "true")
        g(ru, "config", "status.showUntrackedFiles", "all")
        os.utime(ru, (time.time() - 100,) * 2)
        g(ru, "update-index", "--untracked-cache")
        for _ in range(2):
            g(ru, *st)
        t0 = os.stat(ru)
        (ru / "new.txt").write_text("n\n", encoding="utf-8")
        os.utime(ru, ns=(t0.st_atime_ns, t0.st_mtime_ns))
        fact("5c 새 파일 캐시가 든 index · 폴더 시각을 되돌린 새 파일 (캐시 있음 · status) — v5 의 고정 인자",
             (b"UNTR" in (ru / ".git/index").read_bytes(), g(ru, *st, env=E5, flags=FLAGS).stdout), (True, "?? new.txt\n"))
        # 6 대체 객체 · 접붙임
        r6 = new_repo(tmp, "r6")
        (r6 / "a.txt").write_text("2\n", encoding="utf-8")
        g(r6, "commit", "-qam", "two")
        h2, h1 = (g(r6, "rev-parse", x).stdout.strip() for x in ("HEAD", "HEAD~1"))
        alt = g(r6, "commit-tree", g(r6, "rev-parse", "HEAD~1^{tree}").stdout.strip(), "-p", h1, "-m", "alt").stdout.strip()
        g(r6, "replace", h2, alt)
        show = ("diff", "--name-only", h1, h2)
        fact("6 대체 ref 가 있을 때 두 커밋의 차이", g(r6, *show).stdout, "")
        fact("6 같은 것 + --no-replace-objects", g(r6, *show, flags=("--no-replace-objects",)).stdout, "a.txt\n")
        lst = ("for-each-ref", "--format=%(refname)", "refs/replace/")
        fact("6 대체 ref 목록은 --no-replace-objects 로도 보임", g(r6, *lst, flags=("--no-replace-objects",)).stdout, f"refs/replace/{h2}\n")
        g(r6, "pack-refs", "--all")
        fact("6 묶인 (packed-refs) 대체 ref 도 보임", (g(r6, *lst).stdout, (r6 / ".git/refs/replace" / h2).exists()), (f"refs/replace/{h2}\n", False))
        g(r6, "replace", "-d", h2)
        (r6 / ".git/info").mkdir(exist_ok=True)
        (r6 / ".git/info/grafts").write_text(h2 + "\n", encoding="utf-8")
        fact("6 접붙임 파일은 --no-replace-objects 로도 부모를 바꿔 읽게 함 (HEAD~1 을 찾는 rc)", g(r6, "rev-parse", "--verify", "-q", "HEAD~1", flags=("--no-replace-objects",)).returncode, 1)
        # 7 서명 확인 (log.showSignature)
        slog, sprog = marker(tmp, "gpg", "cat > /dev/null; exit 1")
        obj = g(r6, "cat-file", "-p", h1).stdout.replace("\n\n", "\ngpgsig -----BEGIN PGP SIGNATURE-----\n \n ZmFrZQ==\n -----END PGP SIGNATURE-----\n\n", 1)
        signed = g(r6, "hash-object", "-t", "commit", "-w", "--stdin", inp=obj).stdout.strip()
        for k, v in (("gpg.program", str(sprog)), ("log.showSignature", "true")):
            g(r6, "config", k, v)
        fact("7 저장소 설정의 log.showSignature — log 가 서명 도구를 부름", (g(r6, "log", "-1", "--format=%H", signed).returncode, ran(slog)), (0, True))
        fact("7 같은 것 + log.showSignature=false", (g(r6, "log", "-1", "--format=%H", signed, flags=("-c", "log.showSignature=false")).returncode, ran(slog)), (0, False))
        # 8 부분 복제 — 없는 객체의 자동 내려받기 (file:// · 네트워크 0)
        for k in ("uploadpack.allowFilter", "uploadpack.allowAnySHA1InWant"):
            g(r, "config", k, "true")
        for label, extra, want in (("그대로", {}, (0, True)), ("GIT_NO_LAZY_FETCH=1", {"GIT_NO_LAZY_FETCH": "1"}, (128, False))):
            d = tmp / f"partial_{len(extra)}"
            env = {**BASE, **CLOSED}
            subprocess.run(["git", "clone", "-q", "--no-local", "--filter=blob:none", "--no-checkout", f"file://{r}", str(d)], env=env, capture_output=True, timeout=60)
            n0 = sum(1 for _ in (d / ".git/objects").rglob("*"))
            x = g(d, "cat-file", "blob", "HEAD:a.txt", env={**env, **extra})
            fact(f"8 부분 복제에서 없는 객체를 읽음 — {label} (rc · 저장소에 객체가 늘었는가)", (x.returncode, sum(1 for _ in (d / ".git/objects").rglob("*")) > n0), want)
        if "--sign" in sys.argv[1:]:
            sign(tmp)
    print(f"다른 것 {len(BAD)}" + (f": {BAD}" if BAD else ""))
    return 1 if BAD else 0


def sign(tmp: Path) -> None:
    """v5 의 S10 꼴 (물려받은 GIT_* 0 · 고정 인자 · env · 사용자 설정은 읽음 · TMPDIR = 정한 폴더) 로 진짜 서명 도구가 서명하는가 · 임시 파일은 어디에."""
    r, own = tmp / "sign", tmp / "own_tmp"
    own.mkdir()
    subprocess.run(["git", "init", "-q", "-b", "main", str(r)], env={**BASE, **CLOSED}, timeout=60)
    (r / "a").write_text("1\n", encoding="utf-8")
    U = {**BASE, **FIXED, "TMPDIR": str(own)}
    C = {**BASE, **FIXED, **CLOSED}
    g(r, "add", "a", env=C, flags=FLAGS)
    tree = g(r, "write-tree", env=C, flags=FLAGS).stdout.strip()
    before, seen, stop = set(os.listdir("/tmp")), {"own": set(), "other": set()}, []

    def watch():
        while not stop:
            seen["own"] |= set(os.listdir(own))
            seen["other"] |= {n for n in set(os.listdir("/tmp")) - before if n.startswith(".git_")}
            time.sleep(0.0005)
    w = threading.Thread(target=watch)
    w.start()
    c = g(r, "commit-tree", tree, "-S", "-F", "-", env=U, flags=FLAGS, inp="probe\n")
    stop.append(1)
    w.join()
    sha = c.stdout.strip()
    fact("9 진짜 서명 도구 — commit-tree -S 의 rc · 커밋에 서명이 들어감", (c.returncode, "gpgsig " in g(r, "cat-file", "commit", sha, env=C).stdout), (0, True))
    fact("9 서명 중 본 git 임시 파일 — 정한 폴더에서 봄 · /tmp 에서 봄 · 끝난 뒤 남은 것", (any(n.startswith(".git_") for n in seen["own"]), sorted(seen["other"]), os.listdir(own)), (True, [], []))
    fact("9 사용자 설정을 닫으면 commit.gpgsign 을 못 읽음 (rc)", g(r, "config", "--bool", "commit.gpgsign", env=C, flags=FLAGS).returncode, 1)


if __name__ == "__main__":
    sys.exit(main())
