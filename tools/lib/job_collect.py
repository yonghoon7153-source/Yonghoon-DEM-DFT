#!/usr/bin/env python3
"""job_collect.py — 원격 기계 (ibb 등) 에서 끝난 잡 폴더 하나 또는 여럿을 골라 · 가려서 · 저장소 가지에 커밋 하나로 올린다. 표준 라이브러리만 · Python 3.6 에서 돈다.

  python3 -I job_collect.py --src ~/work/ibb_jobs/gbxslab_*/ --dest db/raw/dem_req03_gb_xslab_2026_12_23 --seal <SHA256SUMS 의 sha256> --repo ~/work/Yonghoon-DEM-DFT [--no_push]
  python3 -I job_collect.py --proof --job '~/work/ibb_jobs/gbstr111_*' <봉인> --job '~/work/ibb_jobs/gbstr110_*' self --dest db/raw/… --repo …
  python3 job_collect.py --selftest

순서: ① 잡이 끝났나 (done.txt · 큐) · 입력 봉인 → ② 고르고 가리기 → ③ 누출 검사 (따로 짠 검사 · 하나라도 있으면 멈춘다) → ④ 가지 끝 판 위에 커밋 하나 → ⑤ push (여기서만 GitHub 아이디 · 토큰을 묻는다).
고르는 것: 폴더 맨 위의 NN_*.in · .out · .err · .receipt · .postcheck · .tainted · done.txt · STOPPED.txt · chain.log · resume_refused.log · gpumem.csv · node.txt · r0_gate.txt · r0_probe.txt · R0.txt ·
  manifest.json · SHA256SUMS (입력 봉인 그대로) · PSEUDO_SHA256. 임시 폴더 (tmp_*) 와 나머지는 기계에 두고 이름과 개수만 적는다.
가리는 것: 홈 폴더 → ~ · 계정 이름 → <user> · 컴퓨터 이름 → <host> · IPv4 → <ip>. 원본의 sha256 은 RAW_SHA256SUMS 에, 올린 글의 sha256 은 COLLECT.json 에 적는다.
--job (여러 번): 폴더 (또는 따옴표로 싼 무늬) 와 그 봉인. 잡이 하나라도 안 끝났으면 아무것도 안 올린다 · 이미 올라간 것은 건너뛴다.
  봉인 자리의 self = 기대값을 미리 모르는 입력 (잡이 스스로 만든 것) — 봉인 파일과 입력이 서로 맞는지만 본다. 어디서 나온 입력인지는 판독 도구가 본다.
  입력도 출력도 없이 멈춘 잡 (STOPPED.txt 만) 은 멈춘 기록과 Slurm 기록을 올린다.
--proof: 단계마다 영수증을 남기는 실행기 (tools/wad/run_gb_relax_ibb.sbatch) 의 폴더. 가리면 출력의 지문이 영수증과 달라지므로 '원본 지문 → 가린 글 지문' 을 redaction_proof.txt 에 적고,
  RAW_SHA256SUMS 는 판독 도구 (tools/wad/gb_relax_parent_proofs.py) 가 보는 꼴 — 올린 파일 전부의 지문 — 로 쓴다 (원본의 지문은 COLLECT.json 의 raw_sha256).
저장소 폴더의 작업 파일 · 색인 · HEAD 는 안 건드린다 — 폴더 (tree) 만 새로 엮어 커밋을 만든다 (파일 내용이 없는 사본에서도 아무것도 안 내려받는다).
같은 내용이 이미 올라가 있으면 아무것도 안 한다 · 같은 이름에 다른 내용이 있으면 멈춘다 (덮지 않는다).

⛔ 못 하는 것: 값이 맞는지 보지 않는다 (판독은 잡마다의 도구) · 영수증과 출력이 어긋나도 올린다 (화면과 COLLECT.json 에 적고 증명 줄은 안 쓴다 — 판독 도구가 거부한다) ·
  2 단계 이완 잡 (기준 · 이어받은 폴더가 있는 것) 은 여기로 올리지 않는다 (회수 블록 v2 가 가리기 전에 더 많은 것을 대조한다) · 토큰을 저장하지 않는다.
⚠ 가리기 · 누출 검사 · 나무 엮기는 tools/zn/zn_collect.py 와 같은 꼴이다 (그 파일은 hit2 에 넘긴 줄이 지문으로 붙들고 있어서 지금은 못 합친다 — Zn 첫 회수 뒤 이 파일을 부르게 바꾼다).
종료 코드: 0 올렸다 (또는 이미 있다) · 2 아직 도는 중 · 폴더 문제 · 3 봉인 · 누출 · 크기 · 4 저장소 (받기 · 커밋 · push).
"""
import argparse
import datetime
import getpass
import glob
import hashlib
import io
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile

BR = "claude/friendly-meitner-lldvar"
KEEP = re.compile(r"\d\d_[A-Za-z0-9_.-]+\.(in|out|err|receipt|postcheck|tainted)|pseudo_local\.tainted|done\.txt|STOPPED\.txt|chain\.log|resume_refused\.log|gpumem\.csv|node\.txt|"
                  r"r0_gate\.txt|r0_probe\.txt|R0\.txt|manifest\.json|SHA256SUMS|PSEUDO_SHA256")
MAX_FILE, MAX_ALL = 40e6, 150e6


class Stop(Exception):
    def __init__(self, rc, msg):
        super().__init__(msg)
        self.rc = rc


def sha(b):
    return hashlib.sha256(b).hexdigest()


def job_state(src, squeue="squeue"):
    """→ ('end' | 'lost', 글) · 아직 돌면 Stop"""
    d = os.path.join(src, "done.txt")
    m = re.search(r"_(\d+)$", os.path.basename(src))
    try:
        p = subprocess.run([squeue, "-h", "-j", m.group(1), "-o", "%T"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.DEVNULL) if m else None
        # 큐에서 빠진 지 오래된 번호는 'Invalid job id' 로 실패한다 — 도는 중이 아니라는 뜻이다
        q = p.stdout.decode("utf-8", "replace").strip() if p and p.returncode == 0 else ("" if p and b"nvalid job id" in p.stderr else None)
    except OSError:
        q = None
    if q and not all(x in ("COMPLETING", "COMPLETED") for x in q.split()):
        raise Stop(2, "잡이 아직 큐에 있다 (" + " ".join(q.split()) + ") — 끝난 뒤에 붙인다")
    if os.path.exists(d):
        return "end", io.open(d, encoding="utf-8", errors="replace").read().strip()
    if q is None:
        raise Stop(2, "끝 표시 (done.txt) 가 없고 큐도 못 본다 — 도는 중인지 모른다")
    return "lost", "끝 표시 (done.txt) 없이 큐에서 빠졌다"


def check_seal(src, want):
    """→ 화면에 적을 글 · want = 봉인 파일의 sha256 또는 'self' (기대값을 모르는 입력 — 봉인과 입력이 서로 맞는지만)"""
    p = os.path.join(src, "SHA256SUMS")
    b = open(p, "rb").read() if os.path.exists(p) else b""
    if not b and os.path.exists(os.path.join(src, "STOPPED.txt")) and not any(re.fullmatch(r"\d\d_.*\.(in|out)", n) for n in os.listdir(src)):
        return "입력 없이 멈췄다 (봉인 볼 것이 없다)"
    if not b or (want != "self" and sha(b) != want):
        raise Stop(3, "이 폴더의 입력 봉인 (SHA256SUMS) 이 기대한 것과 다르다")
    for ln in b.decode("utf-8").strip().split("\n"):
        h, f = ln.split(None, 1)
        q = os.path.join(src, f.strip())
        if not os.path.isfile(q) or sha(open(q, "rb").read()) != h:
            raise Stop(3, f"입력 {f.strip()} 이 봉인과 다르다")
    return "입력 봉인 맞음" if want != "self" else f"입력 봉인이 스스로 맞음 ({sha(b)[:16]} · 기대값은 없다)"


IPV4 = re.compile(r"(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}(?![\d.])")


def masks(home, user, host):
    """가리는 규칙 — 긴 것부터. 두 글자 이하 이름은 다른 말을 다쳐서 안 가린다 (누출 검사도 안 본다)."""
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


def proof(name, files, raw):
    """→ (redaction_proof.txt 의 글 또는 None, 출력과 어긋난 영수증 [이름]) · files = {이름: 가린 글} · raw = {이름: 원본 sha256}
    영수증 (NN_x.receipt · .postcheck) 의 OUT_SHA256 = 원본 출력의 지문일 때만, 가림이 바꾼 출력마다 한 줄."""
    rows, off = [], []
    for k in sorted(files):
        m = re.fullmatch(r"(.+)\.(receipt|postcheck)", k)
        if not m:
            continue
        o = m.group(1) + ".out"
        kv = dict(x.split("=", 1) for x in files[k].decode("utf-8").splitlines() if "=" in x)
        if o not in files or kv.get("OUT_SHA256") != raw[o]:
            off.append(k)
        elif sha(files[o]) != raw[o]:
            rows.append(f"BOUND {k} OUT_SHA256 {o} raw={raw[o]} red={sha(files[o])}")
    job, num = name.rsplit("_", 1)
    return ("\n".join(["SCHEMA=gb_relax redaction-proof v1", f"JOB={num} {job}"] + rows) + "\n").encode() if rows else None, off


def bundle(src, home, user, host, extra=None):
    """→ ({이름: 가린 글}, 요약) · extra = {올릴 이름: 경로} (맨 위 밖의 파일)"""
    names = sorted(os.listdir(src))
    keep = [n for n in names if KEEP.fullmatch(n) and os.path.isfile(os.path.join(src, n)) and not os.path.islink(os.path.join(src, n))]
    if not any(k.endswith(".out") for k in keep) and "STOPPED.txt" not in keep:
        raise Stop(2, "올릴 출력 (.out) 이 하나도 없다")
    rules, out, raw, n_red, bad, tot = masks(home, user, host), {}, {}, 0, [], 0
    for k, p in [(n, os.path.join(src, n)) for n in keep] + sorted((extra or {}).items()):
        b = open(p, "rb").read()
        tot += len(b)
        if len(b) > MAX_FILE or tot > MAX_ALL:
            raise Stop(3, f"너무 크다 — {k} 까지 {tot / 1e6:.0f} MB (한도 파일 {MAX_FILE / 1e6:.0f} · 합 {MAX_ALL / 1e6:.0f} MB)")
        raw[k] = sha(b)
        t, n = redact(b.decode("utf-8", "replace"), rules)
        n_red += n
        out[k] = t.encode("utf-8")
        bad += leaks(k, t, home, user, host)
    bad += ["파일 이름 " + k for k in out if leaks("", k, home, user, host)]
    if bad:
        raise Stop(3, "누출 검사에 걸렸다 — " + " · ".join(bad[:6]) + (f" 외 {len(bad) - 6}" if len(bad) > 6 else ""))
    return out, {"raw": raw, "mb": tot / 1e6, "redactions": n_red, "left": [n for n in names if n not in keep]}


class Git:
    def __init__(self, repo):
        self.repo = repo

    def __call__(self, *a, inp=None, tty=False, check=True):
        env = dict(os.environ, GIT_TERMINAL_PROMPT="1" if tty else "0", LC_ALL="C.UTF-8", GIT_AUTHOR_NAME="job-collect", GIT_AUTHOR_EMAIL="job-collect@localhost",
                   GIT_COMMITTER_NAME="job-collect", GIT_COMMITTER_EMAIL="job-collect@localhost")
        kw = {"input": inp} if inp is not None else {"stdin": None if tty else subprocess.DEVNULL}
        p = subprocess.run(["git", "-C", self.repo] + list(a), env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT if tty else subprocess.PIPE, **kw)
        if check and p.returncode:
            raise Stop(4, f"git {a[0]} 실패 — {(p.stderr or p.stdout or b'').decode('utf-8', 'replace').strip()[-300:]}")
        return p

    def out(self, *a, inp=None):
        return self(*a, inp=inp).stdout.decode().strip()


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


def collect(a, say=print, home=None, user=None, host=None, squeue="squeue"):
    home, user, host = home or os.path.expanduser("~"), user or getpass.getuser(), host or socket.gethostname()
    hide = lambda t: redact(t, masks(home, user, host))[0]   # noqa: E731
    if not re.fullmatch(r"db/raw/[A-Za-z0-9_./-]+", a.dest) or ".." in a.dest or a.dest.endswith("/"):
        raise Stop(2, "올릴 자리의 꼴이 이상하다")
    say("== ① 잡 · 입력 봉인")
    jobs = []
    for paths, seal, pat in ([(a.src, a.seal, "")] if a.src else []) + [(sorted(glob.glob(os.path.expanduser(p))), s, os.path.basename(p.rstrip("/"))) for p, s in a.job or []]:
        src = [os.path.abspath(p) for p in paths if os.path.isdir(p)]
        if len(src) != 1:
            raise Stop(2, "잡 폴더가 하나여야 한다" + (f" ({pat})" if pat else "") + " — 지금 " + (" · ".join(hide(p) for p in src) or "없음"))
        src = src[0]
        name = os.path.basename(src)
        if not re.fullmatch(r"[A-Za-z0-9_.-]+", name) or name in [j["name"] for j in jobs] or (a.proof and not re.fullmatch(r"[A-Za-z0-9_.-]+_\d+", name)):
            raise Stop(2, "폴더 이름의 꼴이 이상하거나 두 번 적었다 — " + hide(name))
        st, why = job_state(src, squeue)
        say(f"   {name} · {hide(why)} · {check_seal(src, seal)}")
        stopped = os.path.join(src, "STOPPED.txt")
        if os.path.exists(stopped):
            say("   ⚠ 멈춘 잡: " + hide(io.open(stopped, encoding="utf-8", errors="replace").read().strip())[:300])
        jobs.append({"src": src, "name": name, "seal": seal, "st": st, "ok": bool(st == "end" and re.match(r"RC=0(\s|$)", why) and not os.path.exists(stopped))})
    say("== ② 고르고 가리기 · ③ 누출 검사")
    for j in jobs:
        log = j["src"] + ".log"
        files, s = bundle(j["src"], home, user, host, {} if j["ok"] or not os.path.isfile(log) else {"slurm.log": log})   # 정상으로 끝나지 않았을 때만 Slurm 기록도
        off = []
        if a.proof:
            p, off = proof(j["name"], files, s["raw"])
            if p:
                files["redaction_proof.txt"] = p
        else:
            files["RAW_SHA256SUMS"] = "".join(f"{h}  {k}\n" for k, h in s["raw"].items()).encode()
        j.update(files=files, s=s, off=off)
        say((f"   {j['name']} · " if len(jobs) > 1 else "   ") + f"파일 {len(s['raw'])} · {s['mb']:.1f} MB · 가린 곳 {s['redactions']} · 누출 0 · 기계에 두고 가는 것: " + (hide(" ".join(s["left"]))[:200] or "없음"))
        if off:
            say("   ⚠ 영수증과 출력의 지문이 다르다 — 그대로 올린다 (판독이 거부한다): " + " · ".join(off))
    say("== ④ 커밋 만들기 (작업 폴더는 안 건드린다)")
    g = Git(a.repo)
    ref = f"refs/gbfetch/c{os.getpid()}"
    shallow = g.out("rev-parse", "--is-shallow-repository") == "true"
    g("fetch", "-q", *(["--depth", "1"] if shallow else []), "origin", f"+refs/heads/{BR}:{ref}")
    tip = g.out("rev-parse", ref)
    g("update-ref", "-d", ref)
    top, new, skip = tip, {}, ("/COLLECT.json", "/RAW_SHA256SUMS") if a.proof else ("/COLLECT.json",)      # 모은 때가 적힌 파일 (과 그 지문을 담은 파일) 은 견주지 않는다
    for j in jobs:
        rel, files, s = f"{a.dest}/{j['name']}", j["files"], j["s"]
        blobs = {k: g.out("hash-object", "-w", "--stdin", inp=b) for k, b in files.items()}
        have = dict(reversed(x.split("\t", 1)) for x in g.out("ls-tree", "-r", tip, rel + "/").split("\n") if x)
        if have:
            if {k: v.split()[2] for k, v in have.items() if not k.endswith(skip)} != {f"{rel}/{k}": v for k, v in blobs.items() if not ("/" + k).endswith(skip)}:
                raise Stop(4, f"{rel} 에 다른 내용이 이미 있다 — 덮지 않는다")
            say(f"   같은 내용이 이미 올라가 있다 — {rel}")
            continue
        rec = {"schema": "job_collect/v1", "job": j["name"], "state": j["st"], "ended_ok": j["ok"], "collected": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), "tip": tip,
               "input_seal": j["seal"], "tool_sha256": sha(open(os.path.abspath(__file__), "rb").read()), "redactions": s["redactions"], "left_on_machine": [hide(x) for x in s["left"]],
               "stored_sha256": {k: sha(b) for k, b in sorted(files.items())}}
        if a.proof:
            rec.update(raw_sha256=s["raw"], receipt_mismatch=j["off"])
        files["COLLECT.json"] = (json.dumps(rec, ensure_ascii=False, indent=1) + "\n").encode()
        if a.proof:
            files["RAW_SHA256SUMS"] = "".join(f"{sha(files[k])}  {k}\n" for k in sorted(files)).encode()
        blobs.update({k: g.out("hash-object", "-w", "--stdin", inp=files[k]) for k in ("COLLECT.json", "RAW_SHA256SUMS")})
        top = graft(g, top, rel.split("/"), g.out("mktree", inp="".join(f"100644 blob {b}\t{k}\n" for k, b in blobs.items()).encode()))
        new[rel] = (len(blobs), j)
    if not new:
        say("✅ 같은 내용이 이미 올라가 있다 — " + " · ".join(f"{a.dest}/{j['name']}" for j in jobs))
        return 0
    bad = [j["name"] for _, j in new.values() if not j["ok"]]
    msg = "raw: " + " · ".join(j["name"] for _, j in new.values()) + " 회수 — " + ("⚠ 정상으로 끝나지 않음" + (": " + " · ".join(bad) if len(new) > 1 else "") if bad else "정상 끝") + " (값 판독 전)\n"
    c = g.out("commit-tree", top, "-p", tip, "-F", "-", inp=msg.encode("utf-8"))      # 한글은 인자로 못 넘긴다 (Python 3.6 · 글자판 C)
    diff = [x for x in g.out("diff-tree", "-r", "--name-status", tip, c).split("\n") if x]
    if any(sum(x.startswith("A\t" + rel + "/") for x in diff) != n for rel, (n, _) in new.items()) or len(diff) != sum(n for n, _ in new.values()):
        raise Stop(4, "만든 커밋이 '새 폴더 더하기' 가 아니다 — 올리지 않는다")
    rel = " · ".join(new)
    say(f"   {rel} · 새 파일 {len(diff)} · 다른 파일 0 · 커밋 {c[:12]}")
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
        raise Stop(4, "push 가 안 됐다 — " + hide(t.strip()[-300:]))
    say(f"✅ 올렸다 — {c[:12]} · {rel}")
    return 0


# ── 자체 시험 ───────────────────────────────────────────────────────────────────────────────────────────────────────
def selftest():
    n = [0, 0]

    def chk(c, m):
        n[1] += 1
        n[0] += bool(c)
        if not c:
            print("  ⛔", m)
    T = tempfile.mkdtemp(prefix="jobcol_")
    keep = {k: os.environ.get(k) for k in ("GIT_CONFIG_GLOBAL", "GIT_CONFIG_NOSYSTEM", "GIT_CONFIG_COUNT", "SQ_OUT", "SQ_RC", "SQ_ERR")}
    os.environ.update(GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_COUNT="0", SQ_OUT="", SQ_RC="0", SQ_ERR="")
    H, U, N, DEST = os.path.join(T, "home", "zoe"), "zoe", "login-test9.lan", "db/raw/set1"
    J, R, O, SQ = os.path.join(H, "work", "jobs", "demo_4242"), os.path.join(H, "repo"), os.path.join(T, "origin.git"), os.path.join(T, "squeue")

    def put(rel, text, base=J):
        p = os.path.join(base, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "wb").write(text if isinstance(text, bytes) else text.encode())

    def git(*a, cwd=None):
        p = subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t"] + list(a), cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        assert p.returncode == 0, p.stdout.decode()
        return p.stdout.decode().strip()

    def git_raw(repo, what):
        return subprocess.run(["git", "-C", repo, "show", what], stdout=subprocess.PIPE).stdout

    def go(**k):
        lines, a = [], argparse.Namespace(src=[J], dest=DEST, seal=seal, repo=R, no_push=False, job=None, proof=False)
        a.__dict__.update(k)
        try:
            return collect(a, lines.append, H, U, N, SQ), "\n".join(lines)
        except Stop as e:
            return e.rc, "\n".join(lines) + f"\n⛔ {e}"
    try:
        put("sq", '#!/bin/sh\n[ -n "$SQ_ERR" ] && echo "$SQ_ERR" >&2\n[ -n "$SQ_OUT" ] && echo "$SQ_OUT"\nexit $SQ_RC\n', T); os.rename(os.path.join(T, "sq"), SQ); os.chmod(SQ, 0o755)
        S = os.path.join(T, "src"); os.makedirs(S)                      # 저장소: 이력은 다 있고 파일 내용이 없는 사본 (ibb 와 같은 꼴)
        git("init", "-q", S); git("checkout", "-q", "-b", BR, cwd=S)
        put("README.md", "one\n", S); put("db/raw/other/x.txt", "other\n", S); put("tools/run.sh", "#!/bin/sh\n", S); os.chmod(os.path.join(S, "tools/run.sh"), 0o755)
        git("add", "-A", cwd=S); git("commit", "-q", "-m", "one", cwd=S); put("README.md", "two\n", S); git("commit", "-q", "-am", "two", cwd=S); git("clone", "-q", "--bare", S, O)
        for k in ("uploadpack.allowFilter", "uploadpack.allowAnySHA1InWant"):
            git("config", k, "true", cwd=O)
        git("clone", "-q", "--filter=blob:none", "--no-checkout", "file://" + O, R)
        missing = lambda: git("rev-list", "--objects", "--missing=print", "origin/" + BR, cwd=R).count("\n?")   # noqa: E731
        m0, seal = missing(), "x"
        rc, o = go(src=[os.path.join(H, "nowhere")]); chk(rc == 2 and "지금 없음" in o, "음성: 잡 폴더가 없다")
        put("01_a.in", "&CONTROL\n"); put("manifest.json", "{}\n"); put("SHA256SUMS", f"{sha(b'&CONTROL' + bytes([10]))}  01_a.in\n{sha(b'{}' + bytes([10]))}  manifest.json\n")
        seal = sha(open(os.path.join(J, "SHA256SUMS"), "rb").read())
        rc, o = go(); chk(rc == 2 and "올릴 출력" in o and "끝 표시 (done.txt) 없이" in o, "음성: 출력이 하나도 없다")
        put("01_a.out", f"file {H}/work/pseudo/x.UPF\n!    total energy = -1.0 Ry\n{U}@{N} 10.0.0.12 v7.4.1\n"); put("01_a.err", ""); put("node.txt", "gpu03\n"); put("chain.log", "x\n"); put("gpumem.csv", "0, 1\n"); put("tmp_01_a/wfc", b"\x00"); put("odd.bin", b"\x01")
        put("demo_4242.log", f"slurm {H}\n", os.path.dirname(J)); os.symlink("/etc/passwd", os.path.join(J, "02_b.out"))
        os.environ["SQ_OUT"] = "RUNNING"; rc, o = go(); chk(rc == 2 and "아직 큐에 있다 (RUNNING)" in o, "음성: 도는 중")
        put("done.txt", "RC=0 WALL_S=10\n"); rc, o = go(); chk(rc == 2 and "아직 큐에 있다" in o, "음성: done.txt 가 있어도 큐에 남아 있으면 기다린다")
        os.environ["SQ_OUT"] = "COMPLETING"; rc, o = go(no_push=True); chk(rc == 0, "끝나는 중 (COMPLETING) 은 끝난 것으로")
        os.environ.update(SQ_OUT="", SQ_RC="1", SQ_ERR="slurm_load_jobs error: Invalid job id specified"); rc, o = go(no_push=True); chk(rc == 0 and "push 안 함" in o and H not in o and git("rev-parse", BR, cwd=O) == git("rev-parse", "HEAD", cwd=S), "큐에서 지워진 번호 · --no_push 는 커밋만")
        os.rename(os.path.join(J, "done.txt"), os.path.join(J, "d")); rc, o = go(no_push=True); chk(rc == 0 and "없이 큐에서 빠졌다" in o, "끝 표시 없이 사라진 잡도 올린다")
        os.environ["SQ_ERR"] = "slurm down"; rc, o = go(); chk(rc == 2 and "큐도 못 본다" in o, "음성: 끝 표시가 없고 큐도 모른다"); os.rename(os.path.join(J, "d"), os.path.join(J, "done.txt"))
        rc, o = go(seal="0" * 64); chk(rc == 3 and "기대한 것과 다르다" in o, "음성: 다른 입력의 폴더")
        put("01_a.in", "&CONTROL \n"); rc, o = go(); chk(rc == 3 and "01_a.in 이 봉인과 다르다" in o, "음성: 입력이 바뀌었다"); put("01_a.in", "&CONTROL\n")
        rc, o = go(src=[J, os.path.dirname(J)]); chk(rc == 2 and "하나여야" in o and H not in o, "음성: 폴더가 둘")
        for d in ("db/other", "db/raw/../x", "db/raw/a/"):
            rc, o = go(dest=d); chk(rc == 2 and "꼴이 이상하다" in o, "음성: 올릴 자리 " + d)
        rc, o = go(); chk(rc == 0 and "✅ 올렸다" in o and "정상" not in o.split("①")[0] and "RC=0" in o, "양성: 올렸다")
        chk(missing() == m0, "양성: 빠진 파일을 하나도 안 내려받았다")
        C = os.path.join(T, "chk"); git("clone", "-q", "file://" + O, C); D = os.path.join(C, DEST, "demo_4242"); names = sorted(os.listdir(D))
        chk(names == sorted(["01_a.in", "01_a.out", "01_a.err", "manifest.json", "SHA256SUMS", "node.txt", "chain.log", "gpumem.csv", "done.txt", "RAW_SHA256SUMS", "COLLECT.json"]), f"양성: 고른 파일만 (링크 · 임시 폴더 · 모르는 파일 · Slurm 기록 없음) {names}")
        txt = {k: io.open(os.path.join(D, k), encoding="utf-8").read() for k in names}
        chk(txt["01_a.out"] == "file ~/work/pseudo/x.UPF\n!    total energy = -1.0 Ry\n<user>@<host> <ip> v7.4.1\n" and txt["node.txt"] == "gpu03\n", "양성: 가린 글 — 홈 · 계정 · 컴퓨터 · IP")
        rec = json.loads(txt["COLLECT.json"]); raw = dict(reversed(x.split("  ", 1)) for x in txt["RAW_SHA256SUMS"].splitlines())
        chk(rec["ended_ok"] is True and rec["left_on_machine"] == ["02_b.out", "odd.bin", "tmp_01_a"] and rec["stored_sha256"]["01_a.out"] == sha(txt["01_a.out"].encode()) != raw["01_a.out"] == sha(open(os.path.join(J, "01_a.out"), "rb").read()) and sha(txt["SHA256SUMS"].encode()) == seal, "양성: 회수 기록 · 지문 둘 · 입력 봉인은 글자 그대로")
        chk(git("diff", "--name-only", "HEAD~1", "HEAD", cwd=C).count("\n") == 10 and git("ls-files", "-s", "tools/run.sh", cwd=C).startswith("100755") and git("log", "-1", "--format=%s", cwd=C).startswith("raw: demo_4242 회수 — 정상 끝"), "양성: 다른 파일 0 · 실행 비트 그대로 · 커밋 글")
        chk(git("for-each-ref", "refs/gbfetch", cwd=R) == "" and not os.path.exists(os.path.join(R, ".git", "index")), "양성: 임시 가지를 지웠고 색인을 안 만들었다")
        rc, o = go(); chk(rc == 0 and "이미 올라가 있다" in o and git("rev-list", "--count", BR, cwd=O) == "3", "다시 붙임: 같은 내용이면 안 올린다")
        put("done.txt", "RC=4 WALL_S=9\n"); rc, o = go(); chk(rc == 4 and "덮지 않는다" in o, "음성: 같은 이름에 다른 내용")
        put("STOPPED.txt", f"STOP 01_a {H}\n"); J2 = os.path.join(os.path.dirname(J), "demo_4243"); shutil.copytree(J, J2, symlinks=True); put("demo_4243.log", f"slurm {H}\n", os.path.dirname(J))
        put("kb/n.md", "n\n", S); git("pull", "-q", "--rebase", O, BR, cwd=S); git("add", "-A", cwd=S); git("commit", "-q", "-m", "three", cwd=S); git("push", "-q", O, "HEAD:" + BR, cwd=S)
        rc, o = go(src=[J2]); p2 = f"{BR}:{DEST}/demo_4243/"
        chk(rc == 0 and "⚠ 멈춘 잡: STOP 01_a ~" in o and git("show", p2 + "slurm.log", cwd=O) == "slurm ~" and json.loads(git("show", p2 + "COLLECT.json", cwd=O))["ended_ok"] is False and git("log", "-1", "--format=%P", BR, cwd=O) == git("rev-parse", "HEAD", cwd=S), "멈춘 잡: 까닭을 알리고 Slurm 기록도 · 앞으로 간 가지 위에")
        J3 = J2[:-1] + "4"; os.rename(J2, J3); hk = os.path.join(O, "hooks", "pre-receive"); os.makedirs(os.path.dirname(hk), exist_ok=True); open(hk, "w").write("#!/bin/sh\nexit 1\n"); os.chmod(hk, 0o755)
        rc, o = go(src=[J3]); chk(rc == 4 and "한 번 더 붙인다" in o and "✅" not in o, "음성: 원격이 거절하면 ✅ 가 없다"); os.remove(hk)
        os.rename(O, O + ".x"); rc, o = go(src=[J3]); chk(rc == 4 and "git fetch 실패" in o and "✅" not in o, "음성: 저장소를 못 받음"); os.rename(O + ".x", O)
        # 폴더 여럿 · 가림 증명 (영수증을 남기는 실행기의 폴더): 501 = 봉인을 아는 것 · 502 = 스스로 맞는지만 (self) · 503 = 입력도 없이 멈춘 것
        PJ, D2 = os.path.join(H, "work", "jobs"), "db/raw/set2"

        def relax(num, body):
            d = os.path.join(PJ, "pr_%s" % num)
            put("01_s.in", "in %s\n" % num, d); put("SHA256SUMS", sha(("in %s\n" % num).encode()) + "  01_s.in\n", d); put("01_s.out", body, d); put("R0.txt", "3 1.0\n", d); put("r0_gate.txt", "ok\n", d); put("done.txt", "RC=0 WALL_S=3\n", d)
            put("01_s.receipt", "STEP=01_s\nRC=0\nOUT_SHA256=%s\n" % sha(body.encode()), d); put("tmp_01_s/wfc", "x", d)
            return d
        d1, d2, d3 = relax(501, "read %s/work/pseudo/a.UPF\nE\n" % H), relax(502, "no path\n"), os.path.join(PJ, "pr_503")
        put("STOPPED.txt", "STOP 앞 잡이 안 끝났다\n", d3); put("done.txt", "RC=4 WALL_S=0\n", d3); put("pr_503.log", "slurm %s\n" % H, PJ)
        s1, W = sha(open(os.path.join(d1, "SHA256SUMS"), "rb").read()), lambda n: os.path.join(PJ, "pr_%s*" % n)   # noqa: E731
        three = dict(src=None, seal=None, dest=D2, proof=True, job=[[W(501), s1], [W(502), "self"], [W(503), "e" * 64]])
        show = lambda p: git("show", "%s:%s/%s" % (BR, D2, p), cwd=O)   # noqa: E731
        n0, os.environ["SQ_OUT"], os.environ["SQ_ERR"], os.environ["SQ_RC"] = git("rev-list", "--count", BR, cwd=O), "RUNNING", "", "0"
        rc, o = go(**three); chk(rc == 2 and "아직 큐에 있다" in o and git("rev-list", "--count", BR, cwd=O) == n0, "음성: 하나라도 돌면 아무것도 안 올린다"); os.environ["SQ_OUT"] = ""
        rc, o = go(**dict(three, job=[[W(50), "self"]])); chk(rc == 2 and "하나여야 한다 (pr_50*)" in o, "음성: 무늬에 폴더가 여럿")
        rc, o = go(**dict(three, job=[[d1, "self"], [W(501), s1]])); chk(rc == 2 and "두 번 적었다" in o, "음성: 같은 폴더를 두 번")
        rc, o = go(**dict(three, job=[[W(502), s1]])); chk(rc == 3 and "기대한 것과 다르다" in o, "음성: 아는 봉인이 다르다 (여럿)")
        put("01_s.in", "in 502 \n", d2); rc, o = go(**three); chk(rc == 3 and "01_s.in 이 봉인과 다르다" in o, "음성: self 라도 입력이 봉인과 다르면 멈춘다"); put("01_s.in", "in 502\n", d2)
        os.rename(os.path.join(d2, "SHA256SUMS"), os.path.join(d2, "x")); rc, o = go(**three); chk(rc == 3 and "봉인" in o, "음성: 돈 폴더에 봉인이 없다"); put("STOPPED.txt", "STOP\n", d2); rc, o = go(**three); chk(rc == 3 and "봉인" in o, "음성: 멈춘 잡이라도 입력이 있는데 봉인이 없다"); os.remove(os.path.join(d2, "STOPPED.txt")); os.rename(os.path.join(d2, "x"), os.path.join(d2, "SHA256SUMS"))
        rc, o = go(**dict(three, job=[[W(501), s1]])); chk(rc == 0 and "✅ 올렸다" in o and git("rev-list", "--count", BR, cwd=O) == str(int(n0) + 1), "여럿: 하나만 먼저")
        rc, o = go(**three); chk(rc == 0 and "같은 내용이 이미 올라가 있다 — db/raw/set2/pr_501" in o and "✅ 올렸다" in o and "⚠ 멈춘 잡: STOP 앞 잡이 안 끝났다" in o and "입력 없이 멈췄다" in o and "스스로 맞음" in o and git("rev-list", "--count", BR, cwd=O) == str(int(n0) + 2), "여럿: 남은 둘을 커밋 하나로")
        chk(git("log", "-1", "--format=%s", BR, cwd=O) == "raw: pr_502 · pr_503 회수 — ⚠ 정상으로 끝나지 않음: pr_503 (값 판독 전)" and sorted(git("ls-tree", "--name-only", BR, D2 + "/", cwd=O).split("\n")) == [D2 + "/pr_50%d" % i for i in (1, 2, 3)], "여럿: 커밋 글 · 폴더 셋")
        red = sha((show("pr_501/01_s.out") + "\n").encode()); raw1 = sha(open(os.path.join(d1, "01_s.out"), "rb").read()); rec = json.loads(show("pr_501/COLLECT.json"))
        chk(show("pr_501/redaction_proof.txt") == "SCHEMA=gb_relax redaction-proof v1\nJOB=501 pr\nBOUND 01_s.receipt OUT_SHA256 01_s.out raw=%s red=%s" % (raw1, red) and red != raw1 == rec["raw_sha256"]["01_s.out"] and rec["receipt_mismatch"] == [], "증명: 원본 지문 → 가린 글 지문")
        names = sorted(x.rsplit("/", 1)[1] for x in git("ls-tree", "--name-only", BR, D2 + "/pr_501/", cwd=O).split("\n"))
        chk(names == sorted(["01_s.in", "01_s.out", "01_s.receipt", "R0.txt", "r0_gate.txt", "done.txt", "SHA256SUMS", "COLLECT.json", "RAW_SHA256SUMS", "redaction_proof.txt"])
            and show("pr_501/RAW_SHA256SUMS").split("\n") == ["%s  %s" % (sha(git_raw(O, "%s:%s/pr_501/%s" % (BR, D2, n))), n) for n in names if n != "RAW_SHA256SUMS"], "증명: RAW_SHA256SUMS = 올린 파일 전부의 지문 (이름 순)")
        chk("redaction_proof.txt" not in git("ls-tree", "--name-only", BR, D2 + "/pr_502/", cwd=O) and show("pr_503/slurm.log") == "slurm ~", "증명: 가림이 안 바꾼 출력은 줄이 없다 · 멈춘 잡은 Slurm 기록도")
        rc, o = go(**three); chk(rc == 0 and "✅ 같은 내용이 이미 올라가 있다" in o and git("rev-list", "--count", BR, cwd=O) == str(int(n0) + 2), "여럿: 다시 붙이면 아무것도 안 한다")
        put("01_s.out", "changed\n", d2); rc, o = go(**three); chk(rc == 4 and "덮지 않는다" in o, "음성: 여럿 가운데 하나가 바뀌었다"); put("01_s.out", "no path\n", d2)
        d4 = relax(504, "a %s/b\n" % H); put("01_s.out", "b %s/b\n" % H, d4); rc, o = go(**dict(three, job=[[W(504), "self"]]))
        chk(rc == 0 and "영수증과 출력의 지문이 다르다" in o and json.loads(show("pr_504/COLLECT.json"))["receipt_mismatch"] == ["01_s.receipt"] and "redaction_proof.txt" not in git("ls-tree", "--name-only", BR, D2 + "/pr_504/", cwd=O), "어긋난 영수증: 알리고 증명 줄은 안 쓴다")
        for x, w in ((["--job", "a", "b"], "인자: 봉인 꼴"), (["--src", "a"], "인자: --src 에 --seal 이 없다"), ([], "인자: 폴더가 없다")):
            p = subprocess.run([sys.executable, "-I", os.path.abspath(__file__), "--dest", "db/raw/x", "--repo", "y"] + x, stdout=subprocess.PIPE, stderr=subprocess.STDOUT); chk(p.returncode == 2 and b"--job" in p.stdout, "음성: " + w)
        for t, w in (("x /home/kim/y\n", "홈 폴더"), ("x /mnt/c/Users/A/y\n", "윈도우 폴더"), ("ghp_abcdef\n", "토큰")):
            put("01_a.out", t, J3); rc, o = go(src=[J3]); chk(rc == 3 and "누출 검사" in o and w in o and "✅" not in o, "음성: 누출 — " + w)
        global MAX_FILE
        put("01_a.out", "x\n", J3); was, MAX_FILE = MAX_FILE, 10; rc, o = go(src=[J3]); MAX_FILE = was; chk(rc == 3 and "너무 크다" in o, "음성: 크기 한도")
        chk(leaks("a", "login-TEST9 x", H, U, N) and leaks("a", "10.1.2.3", H, U, N) and leaks("a", "a zoe b", H, U, N) and not leaks("a", "zoey 1.2.3.400 6.1.1 gpu03", H, U, N), "누출 검사: 이름 · IP 꼴의 경계")
        real, globals()["graft"] = globals()["graft"], lambda g, base, parts, tree: tree     # 나무를 잘못 엮으면 (다른 파일이 빠지면) 올리지 않는다
        rc, o = go(src=[J3]); globals()["graft"] = real; chk(rc == 4 and "새 폴더 더하기" in o and "✅" not in o, "음성: 다른 파일을 건드린 커밋")
        g = Git(R); tip = g.out("rev-parse", "origin/" + BR)
        for parts, w in ((["README.md", "x"], "폴더가 아니다"), (["db"], "이미 있다")):
            try:
                graft(g, tip, parts, g.out("mktree", inp=b"")); chk(False, "음성: " + w)
            except Stop as e:
                chk(w in str(e), "음성: " + w)
    finally:
        for k, v in keep.items():
            os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)
        shutil.rmtree(T, ignore_errors=True)
    print(f"job_collect selftest {n[0]}/{n[1]}")
    return 0 if n[0] == n[1] else 1


def main():
    for s in ("stdout", "stderr"):      # 글자판이 C 인 셸 (Python 3.6 은 ASCII 로 찍다 죽는다) 에서도 한글을 찍는다
        f = getattr(sys, s)
        if (getattr(f, "encoding", "") or "").lower().replace("-", "") != "utf8" and hasattr(f, "buffer"):
            setattr(sys, s, io.TextIOWrapper(f.buffer, encoding="utf-8", errors="replace", line_buffering=True))
    ap = argparse.ArgumentParser(description="job folder -> one commit on the branch")
    ap.add_argument("--src", nargs="+"); ap.add_argument("--dest"); ap.add_argument("--seal"); ap.add_argument("--repo"); ap.add_argument("--no_push", action="store_true"); ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--job", nargs=2, action="append", metavar=("FOLDER", "SEAL")); ap.add_argument("--proof", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if not (a.dest and a.repo and (a.src or a.job) and bool(a.src) == bool(a.seal)) or not all(re.fullmatch(r"[0-9a-f]{64}|self", s) for _, s in a.job or []):
        ap.error("--dest --repo · --src 와 --seal 또는 --job <폴더> <64 자 봉인 | self>")
    try:
        return collect(a)
    except Stop as e:
        print(f"⛔ {e}")
        return e.rc


if __name__ == "__main__":
    sys.exit(main())
