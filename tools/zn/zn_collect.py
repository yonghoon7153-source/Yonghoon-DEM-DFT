#!/usr/bin/env python3
"""zn_collect.py — 원격 기계 (hit2 · gabia · kgy · ibb) 에서 끝난 Zn ORCA 계산을 골라 · 가려서 · 저장소 가지에 커밋 하나로 올린다. 표준 라이브러리만 쓴다 (GPU · ORCA 를 안 부른다).

  python3 zn_collect.py --work ~/work/runs/zn_binder_cluster_2026_12_23 --repo ~/work/zn_day1_repo [--no_push] [--any]
      2 단계: … --dest db/raw/zn_step2a_2026_12_24 --label gabia --pack      (--pack = 출력 .out 을 .out.xz 로 눌러 올린다 · 실측 1/14)
  python3 zn_collect.py --unpack db/raw/<폴더>/<런> --to <새 폴더>          눌러 올린 것을 다시 푼다 (지문 확인) → zn_funnel.py read --work <새 폴더>
  python3 zn_collect.py --selftest
  붙이는 한 줄 = kb/projects/zn_step0_hit2_block_2026_12_23.md 의 '끝난 뒤' (지문을 확인하고 부른다).

순서: ① 러너가 끝났나 → ② 고르고 가리기 → ③ 누출 검사 (따로 짠 검사 · 하나라도 있으면 멈춘다) → ④ 가지 끝 판 위에 커밋 하나를 만든다 → ⑤ push (여기서만 GitHub 아이디 · 토큰을 묻는다 · 뒤에 붙는 명령이 없다).
고르는 것: 잡 폴더마다 .inp · .out · 시작 / 마지막 / 궤적 xyz · receipt.json · 옆으로 옮긴 폴더 (failed · interrupted) 도 · 맨 위의 판정 · 끝 표시 · 러너 기록. 파동함수 (.gbw) · 헤시안 등 큰 이진 파일은 기계에 두고 개수만 적는다.
가리는 것: 홈 폴더 → ~ · 계정 이름 → <user> · 컴퓨터 이름 → <host> · IPv4 → <ip>. 원본의 sha256 은 RAW_SHA256SUMS 에, 올린 글의 sha256 은 SHA256SUMS 에 적는다. --pack 이면 SHA256SUMS 는 올린 파일 (.out.xz) 의 것이고, 누르기 전 글의 것은 TEXT_SHA256SUMS 에 따로 적는다.
저장소 폴더 (얕은 사본이든 온전한 사본이든 · 온전하면 얕게 만들지 않는다) 의 작업 파일 · 색인 · HEAD 는 안 건드린다 — 폴더 (tree) 만 새로 엮어 커밋을 만든다. 같은 내용이 이미 올라가 있으면 아무것도 안 한다.
zn_orca.py 에 넣지 않은 까닭: 그 파일은 도는 러너와 시작 줄이 지문으로 붙들고 있다 (바꾸면 '다시 붙이기' 가 막힌다).

⛔ 못 하는 것: 값이 맞는지 보지 않는다 (판독 · 판정은 zn_orca.py) · 가린 .out 이 있으면 영수증의 지문과 달라진다 (몇 개인지 화면에 적는다) · 토큰을 저장하지 않는다 · 남의 프로세스를 끄지 않는다.
종료 코드: 0 올렸다 (또는 이미 있다) · 2 아직 도는 중 / 끝 표시가 없다 · 3 누출 · 크기 · 4 저장소 (받기 · 커밋 · push).
"""
import argparse
import datetime
import getpass
import hashlib
import json
import lzma
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile

BR = "claude/friendly-meitner-lldvar"
DEST = "db/raw/zn_binder_cluster_2026_12_23"
TOP = re.compile(r"RUNNER\.json|END\.txt|STOPPED\.txt|VERDICT_\w+\.txt|runner\.log")
MAX_FILE, MAX_ALL = 40e6, 150e6
SELF_NAMES = ("RAW_SHA256SUMS", "SHA256SUMS", "COLLECT.json")
XZ = ".xz"


class Stop(Exception):
    def __init__(self, rc, msg):
        super().__init__(msg)
        self.rc = rc


def sha(b):
    return hashlib.sha256(b).hexdigest()


def proc_start(pid):
    try:
        f = open(f"/proc/{int(pid)}/stat").read().rsplit(")", 1)[1].split()
    except (OSError, ValueError, TypeError, IndexError):
        return None
    return None if f[0] == "Z" else int(f[19])


def runner_state(work):
    """→ ('run' | 'end' | 'stop' | 'lost' | 'none', 글)"""
    try:
        b = json.load(open(os.path.join(work, "RUNNER.json"), encoding="utf-8"))
    except (OSError, ValueError):
        return "none", "러너 기록이 없다"
    if b.get("start") is not None and proc_start(b.get("pid")) == b["start"]:
        return "run", f"러너가 돌고 있다 (pid {b['pid']})"
    for n, k in (("END.txt", "end"), ("STOPPED.txt", "stop")):
        p = os.path.join(work, n)
        if os.path.exists(p):
            return k, open(p, encoding="utf-8", errors="replace").read().strip()
    return "lost", "끝 표시 없이 꺼졌다"


def wanted(work):
    """→ ([(상대 경로)], {두고 가는 확장자: 개수})"""
    keep, left = [], {}
    for n in sorted(os.listdir(work)):
        p = os.path.join(work, n)
        if os.path.islink(p):
            continue
        if os.path.isfile(p):
            if TOP.fullmatch(n):
                keep.append(n)
            continue
        if n.startswith(".") or not os.path.exists(os.path.join(p, "receipt.json")):
            continue
        job = re.sub(r"\.(failed|interrupted)_\d+$", "", n)
        ok = {"receipt.json", *(job + s for s in (".inp", ".out", ".xyz", "_start.xyz", "_final.xyz", "_trj.xyz"))}
        for f in sorted(os.listdir(p)):
            q = os.path.join(p, f)
            if f in ok and os.path.isfile(q) and not os.path.islink(q):
                keep.append(f"{n}/{f}")
            else:
                e = f[len(job):] if f.startswith(job) else f
                left[e] = left.get(e, 0) + 1
    return keep, left


IPV4 = re.compile(r"(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}(?![\d.])")


def masks(home, user, host):
    """가리는 규칙 — 긴 것부터. 이름이 두 글자 이하면 다른 말을 다치므로 통째로 된 낱말일 때만도 안 쓴다 (누출 검사가 잡는다)."""
    m = [(re.compile(re.escape(h.rstrip("/")) + r"(?![\w.-])"), "~") for h in sorted({home, os.path.realpath(home)}, key=len, reverse=True) if h and h != "/"]
    for name, to in ((host, "<host>"), (host.split(".")[0], "<host>"), (user, "<user>")):
        if len(name) >= 3 and name not in ("root", "localhost"):
            m.append((re.compile(r"(?<![A-Za-z0-9_])" + re.escape(name) + r"(?![A-Za-z0-9_])", re.I if to == "<host>" else 0), to))
    return m + [(IPV4, "<ip>")]


def redact(text, rules):
    n = 0
    for r, to in rules:
        text, k = r.subn(to, text)
        n += k
    return text, n


def leaks(name, text, home, user, host):
    """따로 짠 검사 — 가리는 규칙을 다시 쓰지 않고 글자 그대로 찾는다."""
    low, bad = text.lower(), []
    for w, why in ((home, "홈 폴더"), ("/home/", "홈 폴더"), ("/root/", "홈 폴더"), ("/mnt/c/users/", "윈도우 폴더"), ("ghp_", "토큰"), ("github_pat_", "토큰")):
        if w and w != "/" and w.lower() in low:
            bad.append(f"{name}: {why}")
    for w, why in ((user, "계정 이름"), (host, "컴퓨터 이름"), (host.split(".")[0], "컴퓨터 이름")):
        if len(w) >= 3 and w not in ("root", "localhost") and re.search(r"(^|[^a-z0-9_])" + re.escape(w.lower()) + r"($|[^a-z0-9_])", low, re.M):
            bad.append(f"{name}: {why}")
            break
    if any(all(int(x) < 256 for x in t.split(".")) for t in re.findall(r"\d+\.\d+\.\d+\.\d+", text)):
        bad.append(f"{name}: IP")
    return bad


def bundle(work, home, user, host, pack=False):
    """→ ({이름: bytes}, 요약). pack 이면 출력 (.out) 은 눌러 담고, 크기 한도는 누른 뒤의 것으로 본다."""
    keep, left = wanted(work)
    if not any(k.endswith(".out") for k in keep):
        raise Stop(2, "올릴 출력이 하나도 없다")
    rules, out, raw, text, n_red, red_out, bad, tot, whole = masks(home, user, host), {}, [], {}, 0, [], [], 0, 0
    for k in keep:
        b = open(os.path.join(work, k), "rb").read()
        whole += len(b)
        raw.append(f"{sha(b)}  {k}\n")
        try:
            t = b.decode("utf-8")
        except UnicodeDecodeError:
            t = b.decode("utf-8", "replace")
            n_red += 1
        t2, n = redact(t, rules)
        n_red += n
        b2 = t2.encode("utf-8")
        if k.endswith(".out") and b2 != b:
            red_out.append(k)
        bad += leaks(k, t2, home, user, host)
        text[k] = sha(b2)
        if pack and k.endswith(".out"):
            k, b2 = k + XZ, lzma.compress(b2, preset=6)
        out[k] = b2; tot += len(b2)
        if len(b2) > MAX_FILE or tot > MAX_ALL:
            raise Stop(3, f"너무 크다 — {k} 까지 {tot / 1e6:.0f} MB (한도 파일 {MAX_FILE / 1e6:.0f} · 합 {MAX_ALL / 1e6:.0f} MB)")
    bad += [f"파일 이름 {k}" for k in keep if leaks("", k, home, user, host)]
    if bad:
        raise Stop(3, "누출 검사에 걸렸다 — " + " · ".join(bad[:6]) + (f" 외 {len(bad) - 6}" if len(bad) > 6 else ""))
    out["RAW_SHA256SUMS"] = "".join(raw).encode()
    if pack:
        out["TEXT_SHA256SUMS"] = "".join(f"{h}  {k}\n" for k, h in sorted(text.items())).encode()
    out["SHA256SUMS"] = "".join(f"{sha(out[k])}  {k}\n" for k in sorted(out)).encode()
    return out, {"files": len(keep), "mb": whole / 1e6, "mb_up": tot / 1e6, "redactions": n_red, "redacted_out": red_out, "left": dict(sorted(left.items())),
                 "jobs": sum(k.endswith("/receipt.json") for k in keep)}


def unpack(src, to):
    """눌러 올린 폴더 → 판독기가 읽는 꼴의 새 폴더. 올린 파일 · 푼 글의 지문을 둘 다 본다. 푼 폴더의 SHA256SUMS 는 푼 글의 것이다 (zn_funnel 의 '올린 사본' 규칙이 그것을 읽는다)."""
    rows = lambda n: {x[66:]: x[:64] for x in open(os.path.join(src, n), encoding="utf-8").read().splitlines()}  # noqa: E731
    if not all(os.path.isfile(os.path.join(src, n)) for n in ("SHA256SUMS", "TEXT_SHA256SUMS", "RAW_SHA256SUMS")):
        raise Stop(3, "눌러 올린 폴더가 아니다 (지문 목록 셋이 없다)")
    if os.path.exists(to):
        raise Stop(3, f"{to} 가 이미 있다 — 덮어쓰지 않는다")
    up, text = rows("SHA256SUMS"), rows("TEXT_SHA256SUMS")
    if any(k.startswith("/") or ".." in k.split("/") for k in (*up, *text)):
        raise Stop(3, "지문 목록에 폴더 밖을 가리키는 이름이 있다")
    for k, h in up.items():
        if not os.path.isfile(os.path.join(src, k)) or sha(open(os.path.join(src, k), "rb").read()) != h:
            raise Stop(3, f"올린 파일이 지문과 다르다 — {k}")
    for k, h in text.items():
        b = open(os.path.join(src, k), "rb").read() if k in up else lzma.decompress(open(os.path.join(src, k + XZ), "rb").read()) if k + XZ in up else None
        if b is None or sha(b) != h:
            raise Stop(3, f"푼 글이 지문과 다르다 — {k}")
        p = os.path.join(to, k); os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "wb") as f:
            f.write(b)
    shutil.copyfile(os.path.join(src, "RAW_SHA256SUMS"), os.path.join(to, "RAW_SHA256SUMS")); shutil.copyfile(os.path.join(src, "TEXT_SHA256SUMS"), os.path.join(to, "SHA256SUMS"))
    return len(text)


class Git:
    def __init__(self, repo):
        self.repo = repo

    def __call__(self, *a, inp=None, tty=False, check=True):
        env = {**os.environ, "GIT_TERMINAL_PROMPT": "1" if tty else "0", "LC_ALL": "C.UTF-8", "GIT_AUTHOR_NAME": "zn-collect", "GIT_AUTHOR_EMAIL": "zn-collect@localhost",
               "GIT_COMMITTER_NAME": "zn-collect", "GIT_COMMITTER_EMAIL": "zn-collect@localhost"}
        kw = {"input": inp} if inp is not None else {"stdin": None if tty else subprocess.DEVNULL}
        p = subprocess.run(["git", "-C", self.repo, *a], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT if tty else subprocess.PIPE, **kw)
        if check and p.returncode:
            raise Stop(4, f"git {a[0]} 실패 — {(p.stderr or p.stdout or b'').decode('utf-8', 'replace').strip()[-300:]}")
        return p

    def out(self, *a, inp=None):
        return self(*a, inp=inp).stdout.decode().strip()


def tree_of(g, files):
    """{상대 경로: blob} → tree (폴더는 재귀)"""
    here, sub = [], {}
    for k, b in files.items():
        d, _, rest = k.partition("/")
        if rest:
            sub.setdefault(d, {})[rest] = b
        else:
            here.append(f"100644 blob {b}\t{k}")
    here += [f"040000 tree {tree_of(g, v)}\t{d}" for d, v in sub.items()]
    return g.out("mktree", "--missing", inp=("\n".join(here) + "\n").encode())


def graft(g, base, parts, tree):
    """가지 끝 판의 나무에서 parts 자리에 tree 하나만 더한 새 나무. 다른 것은 이름 · 지문 그대로 옮긴다."""
    rows = [x for x in g.out("ls-tree", base).split("\n") if x] if base else []
    name, old = parts[0], None
    for x in rows:
        if x.split("\t", 1)[1] == name:
            old = x
    if len(parts) == 1:
        if old:
            raise Stop(4, f"{name} 이 이미 있다")
        new = tree
    else:
        if old and not old.startswith("040000 tree "):
            raise Stop(4, f"{name} 이 폴더가 아니다")
        new = graft(g, old.split()[2] if old else None, parts[1:], tree)
    rows = [x for x in rows if x is not old] + [f"040000 tree {new}\t{name}"]
    return g.out("mktree", "--missing", inp=("\n".join(rows) + "\n").encode())


def main_collect(a, say=print, home=None, user=None, host=None):
    work, home, user, host = os.path.abspath(a.work), home or os.path.expanduser("~"), user or getpass.getuser(), host or socket.gethostname()
    say("== ① 러너")
    if not os.path.isdir(work):
        raise Stop(2, "계산 폴더가 없다")
    st, why = runner_state(work)
    say(f"   {redact(why, masks(home, user, host))[0]}")
    if st == "run":
        raise Stop(2, "아직 돌고 있다 — 끝난 뒤에 붙인다 (watch 의 러너 줄이 '끝' 이나 '멈춤')")
    if st in ("lost", "none") and not a.any:
        raise Stop(2, "끝 표시가 없다 — 시작 줄을 다시 붙이면 이어 돈다. 그래도 지금 올리려면 줄 맨 앞에 ANY=1 을 붙인다")
    say("== ② 고르고 가리기 · ③ 누출 검사")
    DEST, label, pack = a.dest.strip("/"), a.label, a.pack
    if not re.fullmatch(r"db/raw/[\w-]+", DEST) or not re.fullmatch(r"[a-z0-9]{2,12}", label):
        raise Stop(3, "올릴 자리 (db/raw/<이름>) 나 기계 이름이 이상하다")
    files, s = bundle(work, home, user, host, pack)
    say(f"   잡 폴더 {s['jobs']} · 파일 {s['files']} · {s['mb']:.1f} MB" + (f" → 눌러서 {s['mb_up']:.1f} MB" if pack else "") + f" · 가린 곳 {s['redactions']} · 누출 0"
        + (f" · ⚠ 가린 출력 {len(s['redacted_out'])} 개 (영수증 지문과 달라진다)" if s["redacted_out"] else ""))
    say(f"   기계에 두고 가는 것: " + (" · ".join(f"{k} {n}" for k, n in s["left"].items()) or "없음"))
    for n in sorted(files):
        if n.startswith("VERDICT_") and (not pack or len(files[n]) < 2000):
            say("   " + files[n].decode().strip().replace("\n", "\n   "))
    say("== ④ 커밋 만들기 (작업 폴더는 안 건드린다)")
    g = Git(a.repo)
    g("fetch", "-q", *(["--depth", "1"] if g.out("rev-parse", "--is-shallow-repository") == "true" else []), "origin", BR)      # 온전한 사본 (gabia · kgy) 을 얕게 만들지 않는다
    tip = g.out("rev-parse", "FETCH_HEAD")
    seal = sha(files["SHA256SUMS"])
    have = [x.split("\t", 1) for x in g.out("ls-tree", "-r", tip, DEST + "/").split("\n") if x]
    mine = g.out("hash-object", "--stdin", inp=files["SHA256SUMS"])
    for meta, path in have:
        if path.endswith("/SHA256SUMS") and meta.split()[2] == mine:
            say(f"✅ 같은 내용이 이미 올라가 있다 — {os.path.dirname(path)}")
            return 0
    run = label + "_" + datetime.datetime.now().strftime("%m%d_%H%M%S")
    while any(x[1].startswith(f"{DEST}/{run}/") for x in have):
        run += "b"
    files["COLLECT.json"] = (json.dumps({"schema": "zn_collect/v1", "run": run, "collected": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), "runner": st, "tip": tip,
                                         "sha256sums_sha256": seal, "tool_sha256": sha(open(os.path.abspath(__file__), "rb").read()), **{k: s[k] for k in ("jobs", "files", "redactions", "redacted_out", "left")}},
                                        ensure_ascii=False, indent=1) + "\n").encode()
    blobs = {k: g.out("hash-object", "-w", "--stdin", inp=b) for k, b in files.items()}
    root = graft(g, tip, DEST.split("/") + [run], tree_of(g, blobs))
    word = {"end": "끝", "stop": "멈춤"}.get(st, "끝 표시 없음")
    c = g.out("commit-tree", root, "-p", tip, "-m", f"raw: Zn ORCA {'2 단계' if pack else '첫 점검'} 회수 — {label} · 잡 폴더 {s['jobs']} · {word} (값 판독 전)")
    diff = [x for x in g.out("diff-tree", "-r", "--name-status", tip, c).split("\n") if x]
    if len(diff) != len(files) or not all(x.startswith("A\t" + f"{DEST}/{run}/") for x in diff):
        raise Stop(4, "만든 커밋이 '새 폴더 하나 더하기' 가 아니다 — 올리지 않는다")
    say(f"   {DEST}/{run} · 새 파일 {len(diff)} · 다른 파일 0 · 커밋 {c[:12]} · 내용 지문 {seal[:16]}")
    if a.no_push:
        say(f"✅ 커밋까지 (push 안 함) {c}")
        return 0
    say("== ⑤ push — GitHub 아이디와 토큰을 묻는다 (토큰은 화면에 안 보인다)")
    sys.stdout.flush()
    p = g("push", "origin", f"{c}:refs/heads/{BR}", tty=True, check=False)
    t = (p.stdout or b"").decode("utf-8", "replace")
    if p.returncode:
        if re.search(r"\[(remote )?rejected\]|fetch first|non-fast-forward", t):
            raise Stop(4, "그 사이 저장소가 앞으로 갔다 — 같은 줄을 한 번 더 붙인다")
        if re.search(r"Authentication failed|Invalid username|could not read (Username|Password)|terminal prompts disabled|403", t):
            raise Stop(4, "아이디나 토큰이 안 맞는다 — 같은 줄을 다시 붙인다 (계산 결과는 그대로 있다)")
        raise Stop(4, "push 가 안 됐다 — " + redact(t.strip()[-300:], masks(home, user, host))[0])
    say(f"✅ 올렸다 — {c[:12]} · {DEST}/{run}")
    return 0


# ── 자체 시험 ───────────────────────────────────────────────────────────────────────────────────────────────────────
def selftest():
    ok = bad = 0

    def chk(c, m):
        nonlocal ok, bad
        ok, bad = (ok + 1, bad) if c else (ok, bad + 1)
        if not c:
            print("  ⛔", m)
    T = tempfile.mkdtemp(prefix="zn_col_")
    keep = {k: os.environ.get(k) for k in ("GIT_CONFIG_GLOBAL", "GIT_CONFIG_SYSTEM", "GIT_CONFIG_COUNT")}
    os.environ.update(GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_SYSTEM="/dev/null", GIT_CONFIG_COUNT="0")
    H, U, N = os.path.join(T, "home", "zoe"), "zoe", "DESKTOP-TEST9"
    W, R, O = os.path.join(H, "runs"), os.path.join(H, "repo"), os.path.join(T, "origin.git")

    def put(rel, text, base=W):
        p = os.path.join(base, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "wb").write(text if isinstance(text, bytes) else text.encode())

    def git(*a, cwd=None):
        return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", *a], cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=True).stdout.decode().strip()

    def job(n, extra=""):
        put(f"{n}/{n}.out", f"* O   R   C   A *\nProgram Version 6.1.1\nE = -76.4\n{extra}")
        for s in (".inp", "_start.xyz", "_final.xyz", ".xyz", "_trj.xyz"):
            put(f"{n}/{n}{s}", f"{n}{s}\n")
        put(f"{n}/receipt.json", json.dumps({"job": n, "command": f"{H}/apps/orca-6.1.1/orca {n}.inp"}))
        put(f"{n}/{n}.gbw", b"\x00\x01"); put(f"{n}/{n}.hess", "h"); put(f"{n}/{n}.property.txt", H)

    def go(**k):
        lines, a = [], argparse.Namespace(work=W, repo=R, no_push=False, any=False, dest=DEST, label="hit2", pack=False)
        a.__dict__.update(k)
        try:
            return main_collect(a, lines.append, H, U, N), "\n".join(lines)
        except Stop as e:
            return e.rc, "\n".join(lines) + f"\n⛔ {e}"
    try:
        # 저장소: 얕고 파일 내용이 없는 사본 (진짜 hit2 와 같은 꼴)
        S = os.path.join(T, "src"); os.makedirs(S)
        git("init", "-q", S); git("symbolic-ref", "HEAD", "refs/heads/" + BR, cwd=S)
        put("README.md", "one\n", S); put("db/raw/other/x.txt", "x\n", S); put("db/z.json", "{}\n", S); put("tools/run.sh", "#!/bin/sh\n", S); os.chmod(os.path.join(S, "tools/run.sh"), 0o755); os.symlink("README.md", os.path.join(S, "link"))
        git("add", "-A", cwd=S); git("commit", "-q", "-m", "one", cwd=S); put("README.md", "two\n", S); git("commit", "-q", "-am", "two", cwd=S)
        git("clone", "-q", "--bare", S, O)
        for k in ("uploadpack.allowFilter", "uploadpack.allowAnySHA1InWant"):
            git("config", k, "true", cwd=O)
        git("clone", "-q", "--depth", "1", "--filter=blob:none", "--no-checkout", "--single-branch", "-b", BR, "file://" + O, R)
        st0 = (git("rev-parse", "HEAD", cwd=R), os.path.exists(os.path.join(R, ".git", "index")))
        # ── 러너 상태 ──
        rc, o = go(work=os.path.join(H, "nowhere")); chk(rc == 2 and "계산 폴더가 없다" in o, "음성: 계산 폴더 없음")
        os.makedirs(W)
        rc, o = go(); chk(rc == 2 and "끝 표시가 없다" in o, "음성: 러너 기록이 없다")
        me = {"pid": os.getpid(), "start": proc_start(os.getpid())}
        put("RUNNER.json", json.dumps({**me, "mpi": f"{H}/apps/openmpi", "note": "192.168.0.7"})); put("END.txt", "끝 표시\n")
        rc, o = go(); chk(rc == 2 and "아직 돌고 있다" in o, "음성: 러너가 살아 있으면 끝 표시가 있어도 안 한다")
        put("RUNNER.json", json.dumps({**me, "start": me["start"] - 1, "mpi": f"{H}/apps/openmpi", "note": "192.168.0.7"}))
        rc, o = go(); chk(rc == 2 and "올릴 출력이 하나도 없다" in o, "음성: 같은 번호의 다른 프로세스는 러너가 아니다 · 출력이 없으면 멈춘다")
        job("h2o"); job("i2"); job("zn_w6"); os.rename(os.path.join(W, "zn_w6"), os.path.join(W, "zn_w6.failed_1")); job("zn_w6")
        put("VERDICT_0.txt", "0 단계 판정: 통과\n"); put("runner.log", f"MPI self,vader · {H}/apps/openmpi/bin/mpirun\n{U}@{N}: x\nzoey 6.1.1\n"); put("junk/x.out", "no receipt"); put("notes.txt", "x"); put(".lock/pid", "1")
        os.symlink("/etc/passwd", os.path.join(W, "i2", "i2_x.out"))
        os.remove(os.path.join(W, "END.txt"))
        rc, o = go(); chk(rc == 2 and "끝 표시가 없다" in o, "음성: 끝 표시 없이 꺼졌으면 멈춘다")
        rc, o = go(any=True, no_push=True); chk(rc == 0 and "끝 표시 없이 꺼졌다" in o, "ANY=1 이면 끝 표시 없이도 만든다")
        put("END.txt", f"끝 — {H}/runs\n")
        # ── 양성 ──
        rc, o = go(no_push=True)
        chk(rc == 0 and "push 안 함" in o and H not in o and git("rev-parse", BR, cwd=O) == git("rev-parse", "HEAD", cwd=S), "--no_push: 커밋만 · 화면에 홈 폴더 없음 · 가지 그대로")
        rc, o = go()
        chk(rc == 0 and "✅ 올렸다" in o and "0 단계 판정: 통과" in o and "잡 폴더 4 " in o, "양성: 올렸다 · 판정 글이 화면에 · 옆으로 옮긴 폴더도 센다")
        C = os.path.join(T, "chk"); git("clone", "-q", "file://" + O, C)
        runs = os.listdir(os.path.join(C, DEST)); D = os.path.join(C, DEST, runs[0])
        names = sorted(os.path.relpath(os.path.join(b, f), D) for b, _, fs in os.walk(D) for f in fs)
        want = sorted([*SELF_NAMES, "RUNNER.json", "END.txt", "VERDICT_0.txt", "runner.log"] + [f"{d}/{f}" for d, n in (("h2o", "h2o"), ("i2", "i2"), ("zn_w6", "zn_w6"), ("zn_w6.failed_1", "zn_w6")) for f in
                       ("receipt.json", n + ".inp", n + ".out", n + ".xyz", n + "_start.xyz", n + "_final.xyz", n + "_trj.xyz")])
        chk(len(runs) == 1 and names == want, f"양성: 고른 파일만 있다 (링크 · 이진 · 영수증 없는 폴더 · 잠금 없음) {set(names) ^ set(want)}")
        txt = {n: open(os.path.join(D, n), encoding="utf-8").read() for n in names}
        chk(not any(H in t or N in t or "192.168" in t for t in txt.values()) and "~/apps/orca-6.1.1/orca" in txt["h2o/receipt.json"] and "<user>@<host>: x" in txt["runner.log"] and "<ip>" in txt["RUNNER.json"], "양성: 홈 · 계정 · 컴퓨터 · IP 가 가려졌다")
        chk(json.loads(txt["i2/receipt.json"])["job"] == "i2" and "zoey " in txt["runner.log"] and "6.1.1" in txt["runner.log"], "양성: 비슷한 낱말 · 판 번호는 그대로 · JSON 이 안 깨졌다")
        sums = lambda n: dict(reversed(x.split("  ", 1)) for x in txt[n].splitlines())   # noqa: E731
        chk(sums("SHA256SUMS") == {k: sha(t.encode()) for k, t in txt.items() if k not in ("SHA256SUMS", "COLLECT.json")} and sums("RAW_SHA256SUMS")["runner.log"] == sha(open(os.path.join(W, "runner.log"), "rb").read()) != sums("SHA256SUMS")["runner.log"]
            and sums("RAW_SHA256SUMS")["h2o/h2o.out"] == sums("SHA256SUMS")["h2o/h2o.out"], "양성: 지문표 둘 (올린 글 · 원본) 이 맞다 · 출력은 글자 그대로")
        cj = json.loads(txt["COLLECT.json"])
        chk(cj["jobs"] == 4 and cj["left"][".gbw"] == 4 and cj["left"]["_x.out"] == 1 and cj["redacted_out"] == [] and cj["runner"] == "end" and cj["sha256sums_sha256"] == sha(txt["SHA256SUMS"].encode()), "양성: 회수 기록")
        chk(git("diff", "--stat", "HEAD~1", "HEAD", "--", "README.md", "db/z.json", "db/raw/other", "tools", "link", cwd=C) == "" and git("ls-files", "-s", "tools/run.sh", "link", cwd=C).split()[0] in ("100755", "120000") and open(os.path.join(C, "README.md")).read() == "two\n"
            and sorted(os.listdir(C)) == [".git", "README.md", "db", "link", "tools"], "양성: 다른 파일 · 실행 비트 · 링크는 그대로")
        chk((git("rev-parse", "HEAD", cwd=R), os.path.exists(os.path.join(R, ".git", "index"))) == st0, "양성: 사본의 HEAD · 색인을 안 건드렸다")
        rc, o = go(); chk(rc == 0 and "이미 올라가 있다" in o and git("rev-list", "--count", BR, cwd=O) == "3", "다시 붙임: 같은 내용이면 안 올린다")
        # ── 그 사이 가지가 앞으로 감 · 내용이 늘어남 ──
        put("kb/n.md", "n\n", S); git("pull", "-q", "--rebase", O, BR, cwd=S); git("add", "-A", cwd=S); git("commit", "-q", "-m", "three", cwd=S); git("push", "-q", O, f"HEAD:{BR}", cwd=S)
        put("VERDICT_1.txt", "1 단계 판정: 멈춤\n"); rc, o = go(); runs2 = [x for x in git("ls-tree", "--name-only", f"{BR}:{DEST}", cwd=O).split("\n")]
        chk(rc == 0 and "1 단계 판정: 멈춤" in o and (len(runs2) == 2) and git("log", "-1", "--format=%P", BR, cwd=O) == git("rev-parse", "HEAD", cwd=S) and "kb" in git("ls-tree", "--name-only", BR, cwd=O).split("\n"), "가지가 앞으로 가 있어도 그 위에 · 앞 폴더는 그대로 두고 새 폴더")
        put("STOPPED.txt", "까닭\n"); os.remove(os.path.join(W, "END.txt")); rc, o = go(no_push=True); chk(rc == 0 and "까닭" in o, "멈춘 런도 올린다")
        # push 가 거절됨
        hk = os.path.join(O, "hooks", "pre-receive"); os.makedirs(os.path.dirname(hk), exist_ok=True); open(hk, "w").write("#!/bin/sh\necho no; exit 1\n"); os.chmod(hk, 0o755)
        t0 = git("rev-parse", BR, cwd=O); rc, o = go(); chk(rc == 4 and "한 번 더 붙인다" in o and "✅" not in o and git("rev-parse", BR, cwd=O) == t0, "음성: 원격이 거절하면 ✅ 가 없다"); os.remove(hk)
        os.rename(O, O + ".x"); rc, o = go(); chk(rc == 4 and "git fetch 실패" in o and "✅" not in o, "음성: 저장소를 못 받음"); os.rename(O + ".x", O)
        # ── 누출 · 크기 ──
        put("h2o/h2o.out", f"x\n{N.lower()} {H}/tmp 10.0.0.12\n"); rc, o = go(no_push=True); chk(rc == 0 and "가린 출력 1 개" in o, "출력에 이름이 있으면 가리고 알린다")
        put("h2o/h2o.out", "x /home/kim/y\n"); rc, o = go(); chk(rc == 3 and "누출 검사" in o and "h2o/h2o.out" in o and "✅" not in o, "음성: 남의 홈 폴더는 누출 검사가 잡는다")
        put("h2o/h2o.out", "x /mnt/c/Users/A/y\n"); rc, o = go(); chk(rc == 3 and "윈도우 폴더" in o, "음성: 윈도우 폴더")
        put("h2o/h2o.out", "ghp_abcdef\n"); rc, o = go(); chk(rc == 3 and "토큰" in o, "음성: 토큰 꼴")
        put("h2o/h2o.out", "x\n"); global MAX_FILE
        was, MAX_FILE = MAX_FILE, 10; rc, o = go(); MAX_FILE = was; chk(rc == 3 and "너무 크다" in o, "음성: 크기 한도")
        chk(leaks("a", f"x desktop-test9: y", H, U, N) and leaks("a", "DESKTOP-TEST9.lan", H, U, N + ".lan") and not leaks("a", "vmin vm2", H, U, "vm") and not leaks("a", "vm", H, U, "vm"), "누출 검사: 컴퓨터 이름은 통째로 된 낱말 · 두 글자 이름은 안 본다")
        chk(leaks("a", "v 1.2.3.400 6.1.1", H, U, N) == [] and leaks("a", "10.1.2.3", H, U, N) and leaks("a", "a zoe b", H, U, N) and not leaks("a", "zoey zoe_1", H, U, N), "누출 검사: IP 꼴 · 이름 꼴의 경계")
        chk(redact("/home/zo x", masks("/home/zo", "zo", "ab"))[0] == "~ x" and redact("/home/zo.bak/x", masks("/home/zo", "zo", "ab"))[0] == "/home/zo.bak/x", "가리기: 두 글자 이름은 낱말로 안 가린다 · 비슷한 폴더는 그대로 (누출 검사가 잡는다)")
        # ── 2 단계: 눌러 올리기 · 온전한 사본 · 다시 풀기 ──
        F, D2 = os.path.join(H, "full"), "db/raw/zn_step2a_test"; git("clone", "-q", "file://" + O, F); n0 = int(git("rev-list", "--count", "HEAD", cwd=F)); body = f"x {H}/tmp\n" + "E = -76.4\n" * 5000; put("h2o/h2o.out", body); put("VERDICT_paa1_m.txt", "── paa1_m\n")
        rc, o = go(repo=F, dest=D2, label="gabia", pack=True); r2 = git("ls-tree", "--name-only", f"{BR}:{D2}", cwd=O).split("\n"); names = git("ls-tree", "-r", "--name-only", f"{BR}:{D2}/{r2[0]}", cwd=O).split("\n")
        chk(rc == 0 and "눌러서" in o and "── paa1_m" in o and len(r2) == 1 and r2[0].startswith("gabia_") and "h2o/h2o.out.xz" in names and "TEXT_SHA256SUMS" in names and not any(x.endswith(".out") for x in names), "2 단계: 출력을 눌러 새 자리에 기계 이름으로 올린다")
        chk(git("rev-parse", "--is-shallow-repository", cwd=F) == "false" and int(git("rev-list", "--count", "HEAD", cwd=F)) == n0 and git("status", "--porcelain", cwd=F) == "" and "2 단계 회수 — gabia" in git("log", "-1", "--format=%s", BR, cwd=O), "2 단계: 온전한 사본을 얕게 만들지 않고 작업 파일도 안 건드린다")
        rc, o = go(repo=F, dest=D2, label="gabia", pack=True); chk(rc == 0 and "이미 올라가 있다" in o, "2 단계: 같은 내용이면 또 안 올린다 (누른 바이트가 늘 같다)")
        git("pull", "-q", cwd=F); up, to = os.path.join(F, D2, r2[0]), os.path.join(T, "un"); n = unpack(up, to); lst = lambda d, k: {x[66:]: x[:64] for x in open(os.path.join(d, k)).read().splitlines()}   # noqa: E731
        chk(open(os.path.join(to, "h2o/h2o.out")).read() == body.replace(H, "~") and n == len(lst(to, "SHA256SUMS")) and all(sha(open(os.path.join(to, k), "rb").read()) == h for k, h in lst(to, "SHA256SUMS").items()) and lst(to, "RAW_SHA256SUMS")["h2o/h2o.out"] == sha(body.encode()), "풀기: 글자 그대로 돌아오고 지문 목록 둘이 판독기가 읽는 꼴이다")

        def no(why, *k):
            try:
                unpack(*k)
            except Stop as e:
                return why in str(e)
            return False
        chk(no("이미 있다", up, to) and no("눌러 올린 폴더가 아니다", W, to + "2"), "음성: 있는 폴더에 안 푼다 · 눌러 올린 폴더가 아니면 멈춘다")
        x = os.path.join(up, "i2/i2.out.xz"); b0 = open(x, "rb").read(); open(x, "wb").write(b0 + b"x"); chk(no("올린 파일이 지문과 다르다", up, to + "3"), "음성: 올린 파일이 바뀌어 있으면 안 푼다"); open(x, "wb").write(b0)
        y = os.path.join(up, "SHA256SUMS"); s0 = open(y).read(); b1 = lzma.compress(b"other\n"); open(x, "wb").write(b1); open(y, "w").write(s0.replace(sha(b0) + "  i2/", sha(b1) + "  i2/")); chk(no("푼 글이 지문과 다르다", up, to + "4"), "음성: 누른 파일과 그 지문을 같이 바꿔도 푼 글의 지문이 잡는다"); open(x, "wb").write(b0); open(y, "w").write(s0 + "0" * 64 + "  ../z\n"); chk(no("폴더 밖", up, to + "5"), "음성: 폴더 밖을 가리키는 이름")
        rc, o = go(repo=F, dest="kb/x", pack=True); rc2, o2 = go(repo=F, dest=D2, label="A b", pack=True); chk(rc == rc2 == 3 and "이상하다" in o and "이상하다" in o2, "음성: 올릴 자리 · 기계 이름의 꼴"); put("h2o/h2o.out", "x\n")
        # 자리에 폴더가 아닌 것이 있음
        g = Git(R); tip = g.out("rev-parse", "FETCH_HEAD")
        try:
            graft(g, tip, ["README.md", "x"], g.out("mktree", inp=b"")); chk(False, "음성: 파일 자리에 폴더")
        except Stop as e:
            chk("폴더가 아니다" in str(e), "음성: 파일 자리에 폴더")
        try:
            graft(g, tip, ["db"], g.out("mktree", inp=b"")); chk(False, "음성: 이미 있는 이름")
        except Stop as e:
            chk("이미 있다" in str(e), "음성: 이미 있는 이름")
    finally:
        for k, v in keep.items():
            os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)
        shutil.rmtree(T, ignore_errors=True)
    print(f"  zn_collect selftest: ⭕ {ok} · ⛔ {bad}")
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--work"); ap.add_argument("--repo"); ap.add_argument("--no_push", action="store_true"); ap.add_argument("--any", action="store_true"); ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--dest", default=DEST); ap.add_argument("--label", default="hit2"); ap.add_argument("--pack", action="store_true"); ap.add_argument("--unpack"); ap.add_argument("--to")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if a.unpack:
        if not a.to:
            ap.error("--unpack 에는 --to 가 있어야 한다")
        try:
            print(f"푼 파일 {unpack(a.unpack, a.to)} · {a.to}")
            return 0
        except Stop as e:
            print(f"⛔ {e}")
            return e.rc
    if not a.work or not a.repo:
        ap.error("--work 와 --repo 가 있어야 한다")
    a.any = a.any or os.environ.get("ANY") == "1"
    try:
        return main_collect(a)
    except Stop as e:
        print(f"⛔ {e}")
        return e.rc


if __name__ == "__main__":
    sys.exit(main())
