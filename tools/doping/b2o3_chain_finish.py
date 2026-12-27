#!/usr/bin/env python3
"""b2o3_chain_finish.py — gabia 의 B₂O₃ 사슬 (2 번 후보 이완 셋 · 전자구조 셋) 이 끝난 뒤 한 줄로: 판독 둘 → 고르기 · 가리기 → 누출 검사 → 커밋 하나 → push. 표준 라이브러리만.

  python3 -I b2o3_chain_finish.py [--no_push]        python3 b2o3_chain_finish.py --selftest
  python3 -I b2o3_chain_finish.py --es_only          (12-28) 원본은 이미 올라갔고 전자구조 판독만 멈췄을 때 — 고친 판독기를 저장소에서 꺼내 다시 읽고 결과 셋만 새 폴더 (ES_DEST) 에 올린다.
      원자마다의 PDOS (942 개) 가 기계에만 있어서 기계에서 읽는다 · 사슬 · 원본 · 작업 폴더의 도구는 안 건드린다 (임시 폴더에 꺼내 쓴다)
  붙이는 줄 = kb/projects/b2o3_gabia_chain_relax2_es_2026_12_01.md (g)

순서: ① 사슬이 끝났나 (DONE · tmux) · 판독 도구 여섯의 지문 → ② 판독 — 비준된 도구를 그대로 부른다 (검사용 CPU 파이썬 · QE 아님 · 값은 화면에 안 찍는다):
  b2o3_bo_dft_relax2.py check × 3 → read (relax2_verdict.json) · b2o3_bo_dft_es.py read --window -8 0 (es_gap.json · es_dos_pdos_origin.csv · es_verdict.json). 이미 읽었으면 건너뛴다 (덮지 않는다)
  → ③ 고르고 가리기 → ④ 누출 검사 (하나라도 있으면 멈춘다) → ⑤ 가지 끝 판 위에 새 폴더 하나짜리 커밋 → ⑥ push (여기서만 GitHub 아이디 · 토큰을 묻는다).
고르는 것: 계획 · 판정 · 이완 구조 · 입력 · 출력 (1 MiB 넘으면 .gz) · 총 DOS · 원소마다 첫 원자의 PDOS (꼴을 보려고) · 사슬의 기록 · 비용 원장.
  원자마다의 PDOS 는 기계에 두고 개수 · 크기 · 지문만 적는다 (원소별 합은 CSV 에 있다). 파동함수 · 밀도 (tmp) 도 둔다.
가리기 · 누출 검사 · 나무 엮기는 tools/lib/job_collect.py 의 것을 불러 쓴다 (받은 판에서 꺼내 지문을 보고 부른다). 원본의 sha256 은 RAW_SHA256SUMS (판정 파일이 적은 지문과 맞대는 자리), 올린 글의 것은 SHA256SUMS.

⛔ 못 하는 것: 값이 맞는지 · 카드의 어느 갈래인지 보지 않는다 (판정 파일을 읽는 것은 저장소에서) · 판독이 멈춰도 원본은 올린다 (까닭은 READ_ERRORS.txt 와 COLLECT.json 에) — 그때는 출력의 꼴을 저장소에서 보고 도구를 고친다 ·
  사슬 · 원본 · 저장소의 작업 폴더를 고치지 않는다 · 토큰을 저장하지 않는다.
종료 코드: 0 올렸다 (또는 이미 있다) · 2 아직이거나 폴더 문제 · 3 지문 · 누출 · 크기 · 4 저장소.
"""
import argparse
import datetime
import getpass
import gzip
import hashlib
import importlib.util
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile

BR, DEST = "claude/friendly-meitner-lldvar", "db/raw/b2o3_bo_relax2_es_2026_12_27"
LIB, LIB_SHA = "tools/lib/job_collect.py", "a6a532e1d8c7964fbbbd3c3c22fc588749e7e04ec4a0b911b633b6d29b1b2dd3"
PINS = {"tools/doping/b2o3_bo_dft_relax2.py": "697d1c01918cc5b1d00d7a4c02abfa8a14784104e3c9722648166ff06fe96657", "tools/doping/b2o3_bo_dft_es.py": "dfdb6e44708da203730629afae5521b4da1a7d87072744ce4d07b511669194f4",
        "tools/doping/b2o3_bo_dft.py": "0c3b7f51dbebff7ab9b818e165f0a4cf36a627a93efc878d2db04ff69b08cd0b", "tools/doping/b2o3_bo_readout.py": "872d91f7508ad21c3d67f373bee228bd894994b731a77f69525818db3a8967cf",
        "tools/sei/extract_gap.py": "30d0933be7b29c51cbf29d7baa9d2c61efd233466c6df23e0a72f48d2ef30431"}
RX, ES = {"q1_FP": "rx_FP_cfg0019", "q2_FB": "rx_FB_cfg0015", "q3_Ffree": "rx_Ffree_cfg0017"}, ["es_FB_cfg0040", "es_FP_cfg0015", "es_Ffree_cfg0039"]
ES_DEST, ES_OUT = "db/raw/b2o3_bo_es_read_2026_12_28", ["es_gap.json", "es_dos_pdos_origin.csv", "es_verdict.json"]
ES_PINS = {**{k: v for k, v in PINS.items() if not k.endswith("relax2.py")}, "tools/doping/b2o3_bo_dft_es.py": "9205e35c4af3515fef822c2c26a6d1d96a9869bf3235206b87e17fa58832fb80", "tools/sei/electronic_class.py": "fbf62b7ec9744fed9309d9684901e1ee2e4bb40904cb91c3ec4994fc3cf7a464",
           "db/structures/modelc_V0_k663.xyz": "dc0f8c0c12df6ef6a034e78a9b489b09fd8d472b01f1d9b02e8c860f6410a1e6"}      # --es_only 가 저장소에서 꺼내 쓰는 것
STEP = ["01_NONE.json", "02_scf.in", "02_scf.out", "03_nscf_gap.in", "03_nscf_gap.out", "04_NONE.json", "05_dos.in", "05_dos.out", "06_projwfc.in", "06_projwfc.out", "gap.json"]
MAX_FILE, MAX_ALL, GZ = 60e6, 120e6, 1 << 20      # 올리는 크기 (눌러 놓은 뒤) 의 한도 · 이보다 크면 누른다


class Stop(Exception):
    def __init__(self, rc, msg):
        super().__init__(msg)
        self.rc = rc


def sha(b):
    return hashlib.sha256(b).hexdigest()


def read_file(p):
    with open(p, "rb") as f:
        return f.read()


def lib(repo, ref):
    """받은 판의 job_collect.py 를 꺼내 지문을 보고 불러온다."""
    b = subprocess.run(["git", "-C", repo, "show", f"{ref}:{LIB}"], stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout
    if sha(b) != LIB_SHA:
        raise Stop(3, f"{LIB} 의 지문이 다르다 — 저장소가 이 줄과 달라졌다")
    d = tempfile.mkdtemp(prefix="b2o3lib_"); p = os.path.join(d, "job_collect.py")
    try:
        with open(p, "wb") as f:
            f.write(b)
        sp = importlib.util.spec_from_file_location("job_collect", p); m = importlib.util.module_from_spec(sp); sys.dont_write_bytecode = True; sp.loader.exec_module(m)
    finally:
        shutil.rmtree(d, ignore_errors=True)
    return m


def call(py, wt, *a):
    p = subprocess.run([py, os.path.join(wt, "tools/doping", a[0])] + list(a[1:]), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, cwd=wt)
    return p.returncode, p.stdout.decode("utf-8", "replace")


def reading(a, say):
    """판독 둘 → {이름: {"rc", "text", "had"}} · 이미 판정 파일이 있으면 부르지 않는다."""
    X, E, out = os.path.join(a.run, "s9_relax2"), os.path.join(a.run, "s12_es"), {}
    if os.path.exists(os.path.join(X, "relax2_verdict.json")):
        out["relax2"] = {"rc": 0, "text": "", "had": True}
    else:
        rc, t = 0, ""
        for j in RX.values():
            r, s = call(a.py, a.wt, "b2o3_bo_dft_relax2.py", "check", "--plan", os.path.join(X, "relax2_plan.json"), "--job", j)
            rc, t = rc or r, t + s
        if rc == 0:
            rc, s = call(a.py, a.wt, "b2o3_bo_dft_relax2.py", "read", "--plan", os.path.join(X, "relax2_plan.json")); t += s
        out["relax2"] = {"rc": rc, "text": t, "had": False}
    if os.path.exists(os.path.join(E, "es_verdict.json")):
        out["es"] = {"rc": 0, "text": "", "had": True}
    else:
        rc, t = call(a.py, a.wt, "b2o3_bo_dft_es.py", "read", "--plan", os.path.join(E, "es_plan.json"), "--window", "-8", "0"); out["es"] = {"rc": rc, "text": t, "had": False}
    for k, what in (("relax2", "2 번 후보 이완 셋"), ("es", "전자구조 셋")):
        r = out[k]; tail = " / ".join(x.strip() for x in r["text"].strip().split("\n")[-3:])
        say(f"   {what}: " + ("이미 읽어 뒀다" if r["had"] else "읽었다" if r["rc"] == 0 else "⚠ 판독이 멈췄다 — 원본은 그대로 올린다 · " + re.sub(r"\d", "#", tail)[:260]))
    return out


def pick(run):
    """→ ({올릴 이름: 경로}, 두고 가는 것의 기록)"""
    out, left = {}, {}
    X, E, C = (os.path.join(run, d) for d in ("s9_relax2", "s12_es", "chain_b2o3"))
    need = [os.path.join(X, "relax2_plan.json"), os.path.join(E, "es_plan.json")] + [os.path.join(X, s, "relax", j, f) for s, j in RX.items() for f in ("scf.in", "scf.out")] + [os.path.join(E, "es", j, f) for j in ES for f in ("02_scf.out", "03_nscf_gap.out", "06_projwfc.out")]
    miss = [os.path.relpath(p, run) for p in need if not os.path.isfile(p)]
    if miss:
        raise Stop(2, "있어야 할 파일이 없다 — " + " · ".join(miss[:4]))
    for d, names in ((X, ("relax2_plan.json", "relax2_verdict.json", "relax_runner.log")), (E, ("es_plan.json", "es_gap.json", "es_dos_pdos_origin.csv", "es_verdict.json", "es_runner.log")), (C, ("DONE", "chain.log", "gpu_ledger.tsv", "state.txt", "tools.log"))):
        for n in names:
            if os.path.isfile(os.path.join(d, n)):
                out[f"{os.path.basename(d)}/{n}"] = os.path.join(d, n)
    for s, j in RX.items():
        for f in ("scf.in", "scf.out"):
            out[f"s9_relax2/{s}/relax/{j}/{f}"] = os.path.join(X, s, "relax", j, f)
        if os.path.isfile(os.path.join(X, "relaxed", j + ".xyz")):
            out[f"s9_relax2/relaxed/{j}.xyz"] = os.path.join(X, "relaxed", j + ".xyz")
    for j in ES:
        d = os.path.join(E, "es", j); names = sorted(os.listdir(d)); atm, seen = [n for n in names if n.startswith(j + ".pdos_atm#")], {}
        for n in [n for n in names if n in STEP or n in (j + ".pdos_tot", j + ".dos")]:
            out[f"s12_es/es/{j}/{n}"] = os.path.join(d, n)
        for n in sorted(atm, key=lambda n: (int(re.search(r"#(\d+)", n).group(1)), n)):
            i, el = re.search(r"#(\d+)\((\w+)\)", n).groups()
            if seen.setdefault(el, i) == i:
                out[f"s12_es/es/{j}/{n}"] = os.path.join(d, n)
        rows = "".join(f"{sha(read_file(os.path.join(d, n)))}  {n}\n" for n in atm)
        left[f"s12_es/es/{j}"] = {"pdos_atm_files": len(atm), "pdos_atm_bytes": sum(os.path.getsize(os.path.join(d, n)) for n in atm), "pdos_atm_list_sha256": sha(rows.encode()), "tmp": os.path.isdir(os.path.join(d, "tmp"))}
    return out, left


def pack(J, files, home, user, host):
    """→ ({이름: 바이트}, 원본 지문, 가린 곳, 크기)"""
    rules, out, raw, n_red, bad = J.masks(home, user, host), {}, {}, 0, []
    for k, p in sorted(files.items()):
        b = p if isinstance(p, bytes) else read_file(p); raw[k] = sha(b); t = b.decode("utf-8", "surrogateescape"); t, n = J.redact(t, rules); n_red += n
        bad += J.leaks(k, t, home, user, host) + (["파일 이름 " + k] if J.leaks("", k, home, user, host) else [])
        c = t.encode("utf-8", "surrogateescape"); big = len(c) > GZ; out[k + ".gz" if big else k] = gzip.compress(c, 9, mtime=0) if big else c
    if bad:
        raise Stop(3, "누출 검사에 걸렸다 — " + " · ".join(bad[:6]) + (f" 외 {len(bad) - 6}" if len(bad) > 6 else ""))
    size = sum(map(len, out.values()))
    if size > MAX_ALL or max(map(len, out.values())) > MAX_FILE:
        raise Stop(3, f"너무 크다 — 합 {size / 1e6:.0f} MB · 가장 큰 파일 {max(map(len, out.values())) / 1e6:.0f} MB")
    return out, raw, n_red, size


def tree(g, files):
    """이름에 폴더가 든 {이름: 바이트} → git 나무 (임시 색인만 쓴다 · 저장소의 색인은 안 건드린다)"""
    d = tempfile.mkdtemp(prefix="b2o3idx_"); os.environ["GIT_INDEX_FILE"] = os.path.join(d, "index")
    try:
        g("read-tree", "--empty"); blobs = {k: g.out("hash-object", "-w", "--stdin", inp=b) for k, b in files.items()}
        g("update-index", "--add", "--index-info", inp="".join(f"100644 {h}\t{k}\n" for k, h in sorted(blobs.items())).encode("utf-8")); return g.out("write-tree", "--missing-ok"), blobs
    finally:
        os.environ.pop("GIT_INDEX_FILE", None); shutil.rmtree(d, ignore_errors=True)


def main_run(a, say=print, home=None, user=None, host=None):
    home, user, host = home or os.path.expanduser("~"), user or getpass.getuser(), host or socket.gethostname()
    say("== ① 사슬이 끝났나 · 판독 도구의 지문 (GPU 를 안 쓴다)")
    if subprocess.run(["tmux", "has-session", "-t", "=b2o3_chain"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0:
        raise Stop(2, "tmux b2o3_chain 이 아직 있다 — 끝난 뒤에 붙인다")
    if not os.path.exists(os.path.join(a.run, "chain_b2o3", "DONE")) or os.path.exists(os.path.join(a.run, "chain_b2o3", "STOP")):
        raise Stop(2, "사슬의 끝 표시 (DONE) 가 없거나 멈춘 표시 (STOP) 가 있다")
    off = [k for k, h in PINS.items() if not os.path.isfile(os.path.join(a.wt, k)) or sha(read_file(os.path.join(a.wt, k))) != h]
    if off:
        raise Stop(3, "판독 도구의 지문이 다르다 — " + " · ".join(off))
    J = lib(a.repo, a.ref); say(f"   끝남 · 판독 도구 {len(PINS)} 개 지문 맞음")
    say("== ② 판독 (검사용 CPU 파이썬 · QE 아님 · 값은 화면에 안 찍는다)"); R = reading(a, say)
    say("== ③ 고르고 가리기 · ④ 누출 검사"); files, left = pick(a.run); err = "".join(f"== {k} (rc {r['rc']})\n{r['text']}\n" for k, r in R.items() if r["rc"])
    if err:
        files["READ_ERRORS.txt"] = err.encode("utf-8")
    out, raw, n_red, size = pack(J, files, home, user, host); say(f"   파일 {len(out)} · {size / 1e6:.1f} MB · 가린 곳 {n_red} · 누출 0 · 기계에 두는 것: 원자마다의 PDOS {sum(v['pdos_atm_files'] for v in left.values())} 개 · tmp")
    out["RAW_SHA256SUMS"] = "".join(f"{h}  {k}\n" for k, h in sorted(raw.items())).encode("utf-8")
    return publish(a, J, out, DEST, "b2o3_chain_finish/v1", {"redactions": n_red, "reading": {k: {"rc": r["rc"], "had_verdict_before": r["had"]} for k, r in R.items()}, "left_on_machine": left},
                   "raw: B2O3 gabia 사슬 회수 — 2 번 후보 이완 셋 · 전자구조 셋 (" + ("⚠ 판독이 멈춘 것: " + " · ".join(k for k, r in R.items() if r["rc"]) if err else "판독까지") + " · 값은 저장소에서 읽는다)\n", say, home, user, host)


def publish(a, J, out, dest, schema, rec, msg, say, home, user, host):
    """⑤ 새 폴더 하나짜리 커밋 → ⑥ push. 이미 같은 내용이면 0 · 다른 내용이면 덮지 않는다."""
    say("== ⑤ 커밋 만들기 (작업 폴더는 안 건드린다)"); g = J.Git(a.repo); ref = f"refs/gbfetch/b{os.getpid()}"; g("fetch", "-q", "origin", f"+refs/heads/{BR}:{ref}"); tip = g.out("rev-parse", ref); g("update-ref", "-d", ref)
    have = dict(reversed(x.split("\t", 1)) for x in g.out("ls-tree", "-r", tip, dest + "/").split("\n") if x)
    if have:
        same = {k: v.split()[2] for k, v in have.items() if not k.endswith(("/COLLECT.json", "/SHA256SUMS"))} == {f"{dest}/{k}": g.out("hash-object", "--stdin", inp=b) for k, b in out.items()}
        if not same:
            raise Stop(4, f"{dest} 에 다른 내용이 이미 있다 — 덮지 않는다")
        say(f"✅ 같은 내용이 이미 올라가 있다 — {dest}"); return 0
    out["COLLECT.json"] = (json.dumps({"schema": schema, "collected": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), "tip": tip, "tool_sha256": sha(read_file(os.path.abspath(__file__))), **rec}, ensure_ascii=False, indent=1) + "\n").encode("utf-8")
    out["SHA256SUMS"] = "".join(f"{sha(b)}  {k}\n" for k, b in sorted(out.items())).encode("utf-8"); t, blobs = tree(g, out); top = J.graft(g, tip, dest.split("/"), t)
    c = g.out("commit-tree", top, "-p", tip, "-F", "-", inp=msg.encode("utf-8")); d = [x for x in g.out("diff-tree", "-r", "--name-status", tip, c).split("\n") if x]
    if len(d) != len(out) or any(not x.startswith("A\t") for x in d):
        raise Stop(4, "만든 커밋이 '새 폴더 더하기' 가 아니다 — 올리지 않는다")
    say(f"   {dest} · 새 파일 {len(d)} · 다른 파일 0 · 커밋 {c[:12]}")
    if a.no_push:
        say(f"✅ 커밋까지 (push 안 함) {c}"); return 0
    say("== ⑥ push — GitHub 아이디와 토큰을 묻는다 (토큰은 화면에 안 보인다)"); sys.stdout.flush(); p = g("push", "origin", f"{c}:refs/heads/{BR}", tty=True, check=False); t = (p.stdout or b"").decode("utf-8", "replace")
    if p.returncode:
        if re.search(r"\[(remote )?rejected\]|fetch first|non-fast-forward", t):
            raise Stop(4, "그 사이 저장소가 앞으로 갔다 — 같은 줄을 한 번 더 붙인다")
        if re.search(r"Authentication failed|Invalid username|could not read (Username|Password)|terminal prompts disabled|403", t):
            raise Stop(4, "아이디나 토큰이 안 맞는다 — 같은 줄을 다시 붙인다 (계산 결과는 그대로 있다)")
        raise Stop(4, "push 가 안 됐다 — " + J.redact(t.strip()[-300:], J.masks(home, user, host))[0])
    say(f"✅ 올렸다 — {c[:12]} · {dest}"); return 0


def es_only(a, say=print, home=None, user=None, host=None):
    """고친 전자구조 판독기 (저장소의 판) 로 다시 읽고 결과 셋만 올린다. 이미 읽었으면 읽지 않고 올리기만 한다."""
    home, user, host = home or os.path.expanduser("~"), user or getpass.getuser(), host or socket.gethostname()
    say("== ① 고친 판독기를 저장소에서 꺼낸다 (GPU 를 안 쓴다)"); J = lib(a.repo, a.ref); E = os.path.join(a.run, "s12_es"); T = tempfile.mkdtemp(prefix="b2o3es_")
    try:
        for k, h in ES_PINS.items():
            b = subprocess.run(["git", "-C", a.repo, "show", f"{a.ref}:{k}"], stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout
            if sha(b) != h:
                raise Stop(3, f"{k} 의 지문이 다르다 — 저장소가 이 줄과 달라졌다")
            os.makedirs(os.path.dirname(os.path.join(T, k)), exist_ok=True)
            with open(os.path.join(T, k), "wb") as f:
                f.write(b)
        have = [n for n in ES_OUT if os.path.isfile(os.path.join(E, n))]
        if have and len(have) != len(ES_OUT):
            raise Stop(2, "판정 파일이 일부만 있다 — " + " · ".join(have))
        say(f"   {len(ES_PINS)} 개 지문 맞음"); say("== ② 판독 (검사용 CPU 파이썬 · QE 아님 · 값은 화면에 안 찍는다)")
        if not have:
            rc, s = call(a.py, T, "b2o3_bo_dft_es.py", "read", "--plan", os.path.join(E, "es_plan.json"), "--window", "-8", "0")
            if rc or not all(os.path.isfile(os.path.join(E, n)) for n in ES_OUT):
                raise Stop(2, "판독이 또 멈췄다 (올린 것 없음 · 계산 결과는 그대로) · " + re.sub(r"\d", "#", " / ".join(x.strip() for x in s.strip().split("\n")[-4:]))[:400])
        say("   전자구조 셋: " + ("이미 읽어 뒀다" if have else "읽었다")); say("== ③ 가리기 · ④ 누출 검사")
        out, raw, n_red, size = pack(J, {n: os.path.join(E, n) for n in ES_OUT}, home, user, host); say(f"   파일 {len(out)} · {size / 1e6:.1f} MB · 가린 곳 {n_red} · 누출 0")
        out["RAW_SHA256SUMS"] = "".join(f"{h}  {k}\n" for k, h in sorted(raw.items())).encode("utf-8")
        return publish(a, J, out, ES_DEST, "b2o3_chain_finish/es_only/v1", {"redactions": n_red, "reader_sha256": ES_PINS["tools/doping/b2o3_bo_dft_es.py"], "had_verdict_before": bool(have), "raw_of": DEST},
                       "raw: B2O3 전자구조 셋 판독 — 고친 판독기로 (띠틈 기록 · 원소별 DOS 표 · 판정 파일 · 값은 저장소에서 읽는다)\n", say, home, user, host)
    finally:
        shutil.rmtree(T, ignore_errors=True)


# ── 자체 시험 ─────────────────────────────────────────────────────────────────────────────────────────────────────
STUB = r'''import json, os, sys
a = sys.argv[1:]; plan = a[a.index("--plan") + 1]; d = os.path.dirname(plan); me = os.path.basename(__file__); mode = open(os.path.join(d, "MODE")).read().strip() if os.path.exists(os.path.join(d, "MODE")) else "ok"
open(os.path.join(d, "CALLS"), "a").write(" ".join([me] + [x for x in a if "/" not in x and x != "--plan"]) + "\n")
if a[0] == "check": sys.exit(4 if mode == "badcheck" else 0)
if mode == "fail": print("⛔ 03: 띠 블록 30 개가 아니다 (-7.25 eV)"); sys.exit(1)
if me.endswith("relax2.py"):
    os.makedirs(os.path.join(d, "relaxed"), exist_ok=True)
    for j in ("rx_FP_cfg0019", "rx_FB_cfg0015", "rx_Ffree_cfg0017"): open(os.path.join(d, "relaxed", j + ".xyz"), "w").write("xyz\n")
    json.dump({"case": "a"}, open(os.path.join(d, "relax2_verdict.json"), "w"))
else:
    for n in ("es_gap.json", "es_dos_pdos_origin.csv", "es_verdict.json"): open(os.path.join(d, n), "w").write("{}\n")
print("  판정 파일을 썼다")
'''


def selftest():
    n = [0, 0]; G = globals(); keep = {k: G[k] for k in ("PINS", "ES_PINS", "LIB_SHA", "MAX_ALL")}; env = dict(os.environ); me = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); T = tempfile.mkdtemp(prefix="b2o3fin_")

    def chk(c, m):
        n[1] += 1; n[0] += bool(c)
        if not c:
            print("  ⛔", m)
    git = lambda *a, c=None: subprocess.run(["git"] + (["-C", c] if c else []) + list(a), stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True).stdout.decode().strip()   # noqa: E731
    w = lambda p, t: (os.makedirs(os.path.dirname(p), exist_ok=True), open(p, "w", encoding="utf-8").write(t))   # noqa: E731
    try:
        os.environ.update(GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_COUNT="0", GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t", PATH=os.path.join(T, "bin") + os.pathsep + env["PATH"])
        O, S, W, home, host = os.path.join(T, "o.git"), os.path.join(T, "repo"), os.path.join(T, "wt"), "/root", "srv-test77.example"; w(os.path.join(T, "bin", "tmux"), "#!/bin/sh\n[ -e " + os.path.join(T, "TMUX") + " ]\n"); os.chmod(os.path.join(T, "bin", "tmux"), 0o755)
        git("init", "-q", "--bare", O); git("init", "-q", S); git("checkout", "-q", "-b", BR, c=S); w(os.path.join(S, LIB), open(os.path.join(me, LIB), encoding="utf-8").read()); w(os.path.join(S, "db/raw/other/a.txt"), "a\n"); w(os.path.join(S, "README"), "r\n")
        for k in ES_PINS:
            w(os.path.join(S, k), STUB if k.endswith("_es.py") else "# " + k + "\n")
        G["ES_PINS"] = {k: sha(read_file(os.path.join(S, k))) for k in ES_PINS}
        git("add", "-A", c=S); git("commit", "-q", "-m", "base", c=S); git("remote", "add", "origin", O, c=S); git("push", "-q", "origin", BR, c=S); git("fetch", "-q", "origin", BR, c=S)
        for k in PINS:
            w(os.path.join(W, k), STUB if k.endswith(("relax2.py", "_es.py")) else "# " + k + "\n")
        G["PINS"] = {k: sha(read_file(os.path.join(W, k))) for k in PINS}; chk(sha(read_file(os.path.join(me, LIB))) == LIB_SHA, "진짜 job_collect.py 의 지문이 박은 것과 같다")

        def mk(name):
            R = os.path.join(T, name); w(os.path.join(R, "chain_b2o3/DONE"), "끝\n"); w(os.path.join(R, "chain_b2o3/chain.log"), "log\n"); w(os.path.join(R, "chain_b2o3/gpu_ledger.tsv"), "t\n"); w(os.path.join(R, "s9_relax2/relax2_plan.json"), "{}"); w(os.path.join(R, "s12_es/es_plan.json"), "{}")
            for s, j in RX.items():
                w(os.path.join(R, "s9_relax2", s, "relax", j, "scf.in"), "in\n"); w(os.path.join(R, "s9_relax2", s, "relax", j, "scf.out"), "JOB DONE\n" + f"[{host.split('.')[0]}] btl_tcp 10.1.2.3 failed · /root/x\n" + "x" * (GZ + 5 if s == "q1_FP" else 5) + "\n")
            for j in ES:
                d = os.path.join(R, "s12_es/es", j)
                for f in STEP:
                    w(os.path.join(d, f), f + "\n")
                for i, el in ((1, "Li"), (2, "Li"), (3, "S"), (10, "B")):
                    for q in ("1(s)", "2(p)"):
                        w(os.path.join(d, f"{j}.pdos_atm#{i}({el})_wfc#{q}"), f"{i}{q}\n")
                w(os.path.join(d, j + ".pdos_tot"), "tot\n"); w(os.path.join(d, "tmp/a.save/x.dat"), "big\n")
            return R

        def go(R, **k):
            L = []; a = argparse.Namespace(run=R, wt=W, py=sys.executable, repo=S, ref="FETCH_HEAD", no_push=k.pop("no_push", False))
            try:
                rc = (es_only if k.get("es") else main_run)(a, L.append, home=home, user="root", host=host)
            except Stop as e:
                rc = e.rc; L.append("⛔ " + str(e))
            return rc, "\n".join(L)
        tipf = lambda: git("rev-parse", BR, c=O)   # noqa: E731
        ls = lambda: [x for x in git("ls-tree", "-r", "--name-only", BR, c=O).split("\n")]   # noqa: E731
        R = mk("r1"); t0 = tipf(); idx = read_file(os.path.join(S, ".git/index")); rc, o = go(R, no_push=True); chk(rc == 0 and "push 안 함" in o and tipf() == t0, "--no_push: 커밋만 만든다")
        rc, o = go(R); L = ls(); mine = [x[len(DEST) + 1:] for x in L if x.startswith(DEST + "/")]; chk(rc == 0 and "✅ 올렸다" in o and "이미 읽어 뒀다" in o, "처음부터 끝까지 (두 번째 부름이라 판독은 건너뛴다)")
        chk(open(os.path.join(R, "s9_relax2/CALLS")).read().strip().split("\n") == [f"b2o3_bo_dft_relax2.py check --job {j}" for j in RX.values()] + ["b2o3_bo_dft_relax2.py read"] and open(os.path.join(R, "s12_es/CALLS")).read() == "b2o3_bo_dft_es.py read --window -8 0\n", "판독은 카드의 차례대로 한 번만 부른다")
        chk("s9_relax2/q1_FP/relax/rx_FP_cfg0019/scf.out.gz" in mine and "s9_relax2/q2_FB/relax/rx_FB_cfg0015/scf.out" in mine and sum("pdos_atm" in x for x in mine) == 3 * 6 and not any("tmp/" in x for x in mine) and {"s12_es/es_gap.json", "s12_es/es_dos_pdos_origin.csv", "s9_relax2/relax2_verdict.json", "s9_relax2/relaxed/rx_FB_cfg0015.xyz", "chain_b2o3/gpu_ledger.tsv", "COLLECT.json", "RAW_SHA256SUMS", "SHA256SUMS"} <= set(mine), "고른 것: 큰 출력은 누르고 · 원소마다 첫 원자의 PDOS 만 · tmp 는 두고 간다")
        chk("db/raw/other/a.txt" in L and "README" in L and read_file(os.path.join(S, ".git/index")) == idx and not git("status", "--porcelain", c=S), "저장소의 다른 파일 · 색인 · 작업 폴더는 그대로다")
        C = os.path.join(T, "clone"); git("clone", "-q", "-b", BR, O, C); D = os.path.join(C, DEST); txt = read_file(os.path.join(D, "s9_relax2/q2_FB/relax/rx_FB_cfg0015/scf.out")).decode(); z = gzip.decompress(read_file(os.path.join(D, "s9_relax2/q1_FP/relax/rx_FP_cfg0019/scf.out.gz"))).decode()
        chk(all(x not in txt + z for x in ("srv-test77", "10.1.2.3", "/root")) and "<host>" in txt and "<ip>" in z and subprocess.run(["sha256sum", "-c", "--quiet", "SHA256SUMS"], cwd=D).returncode == 0, "기계 이름 · 주소 · 홈 폴더를 가렸고 SHA256SUMS 가 맞다")
        raw = dict(reversed(x.split("  ", 1)) for x in open(os.path.join(D, "RAW_SHA256SUMS"), encoding="utf-8").read().strip().split("\n")); chk(raw["s9_relax2/q1_FP/relax/rx_FP_cfg0019/scf.out"] == sha(read_file(os.path.join(R, "s9_relax2/q1_FP/relax/rx_FP_cfg0019/scf.out"))) and json.loads(read_file(os.path.join(D, "COLLECT.json")).decode())["left_on_machine"]["s12_es/es/es_FB_cfg0040"]["pdos_atm_files"] == 8, "원본의 지문과 두고 간 것의 수를 적는다")
        t1 = tipf(); rc, o = go(R); chk(rc == 0 and "이미 올라가 있다" in o and tipf() == t1, "다시 붙이면 새로 올리지 않는다"); w(os.path.join(R, "chain_b2o3/chain.log"), "changed\n"); rc, o = go(R); chk(rc == 4 and "덮지 않는다" in o and tipf() == t1, "⛔음성: 다른 내용이 이미 있으면 덮지 않는다")
        git("push", "-q", "-f", "origin", f"{t0}:refs/heads/{BR}", c=S)
        R = mk("r2"); w(os.path.join(R, "s12_es/MODE"), "fail"); rc, o = go(R); mine = [x for x in ls() if x.startswith(DEST + "/")]; chk(rc == 0 and "⚠ 판독이 멈췄다" in o and "-#.##" in o and "7.25" not in o and DEST + "/READ_ERRORS.txt" in mine and DEST + "/s12_es/es_gap.json" not in mine, "전자구조 판독이 멈춰도 원본은 올리고 까닭을 적는다 (화면의 숫자는 가린다)")
        git("push", "-q", "-f", "origin", f"{t0}:refs/heads/{BR}", c=S); R = mk("r3"); w(os.path.join(R, "s9_relax2/MODE"), "badcheck"); rc, o = go(R); chk(rc == 0 and "2 번 후보 이완 셋: ⚠" in o and not os.path.exists(os.path.join(R, "s9_relax2/relax2_verdict.json")), "⛔음성: 이완 출력의 검사가 안 맞으면 읽지 않는다"); git("push", "-q", "-f", "origin", f"{t0}:refs/heads/{BR}", c=S)
        R = mk("r4"); os.remove(os.path.join(R, "chain_b2o3/DONE")); rc, o = go(R); chk(rc == 2 and "DONE" in o, "⛔음성: 사슬이 안 끝났으면 멈춘다"); w(os.path.join(R, "chain_b2o3/DONE"), "x"); w(os.path.join(R, "chain_b2o3/STOP"), "x"); chk(go(R)[0] == 2, "⛔음성: 멈춘 표시가 있으면 멈춘다"); os.remove(os.path.join(R, "chain_b2o3/STOP"))
        w(os.path.join(T, "TMUX"), ""); rc, o = go(R); chk(rc == 2 and "tmux" in o, "⛔음성: 사슬의 tmux 가 있으면 멈춘다"); os.remove(os.path.join(T, "TMUX")); os.remove(os.path.join(R, "s12_es/es/es_FP_cfg0015/06_projwfc.out")); rc, o = go(R); chk(rc == 2 and "06_projwfc.out" in o and tipf() == t0, "⛔음성: 출력이 하나 없으면 올리지 않는다")
        # 전자구조만 다시 (--es_only)
        R = mk("e1"); had = set(os.listdir(tempfile.gettempdir())); rc, o = go(R, es=True, no_push=True); chk(rc == 0 and "push 안 함" in o and tipf() == t0 and open(os.path.join(R, "s12_es/CALLS")).read() == "b2o3_bo_dft_es.py read --window -8 0\n", "es_only: 저장소에서 꺼낸 판독기를 카드의 창으로 한 번 부른다")
        w(os.path.join(R, "s12_es/es_gap.json"), json.dumps({"path": "/root/runs", "gap": 1}) + "\n"); rc, o = go(R, es=True); mine = sorted(x[len(ES_DEST) + 1:] for x in ls() if x.startswith(ES_DEST + "/"))
        chk(rc == 0 and "✅ 올렸다" in o and "이미 읽어 뒀다" in o and mine == sorted(ES_OUT + ["COLLECT.json", "RAW_SHA256SUMS", "SHA256SUMS"]) and not any(x.startswith(DEST + "/") for x in ls()) and "/root" not in git("show", f"{BR}:{ES_DEST}/es_gap.json", c=O) and "1 개" not in o.split("== ②")[0], "es_only: 결과 셋만 새 폴더에 올린다 (홈 폴더는 가린다 · 이미 읽었으면 다시 안 읽는다)")
        chk(json.loads(git("show", f"{BR}:{ES_DEST}/COLLECT.json", c=O))["reader_sha256"] == G["ES_PINS"]["tools/doping/b2o3_bo_dft_es.py"] and not [x for x in set(os.listdir(tempfile.gettempdir())) - had if x.startswith("b2o3es_")], "es_only: 어느 판독기로 읽었는지 적고 · 임시 폴더를 치운다")
        t2 = tipf(); rc, o = go(R, es=True); chk(rc == 0 and "이미 올라가 있다" in o and tipf() == t2, "es_only: 다시 붙이면 새로 올리지 않는다"); w(os.path.join(R, "s12_es/es_verdict.json"), "{\"x\": 1}\n"); rc, o = go(R, es=True); chk(rc == 4 and "덮지 않는다" in o and tipf() == t2, "⛔음성: es_only — 다른 내용이 이미 있으면 덮지 않는다"); git("push", "-q", "-f", "origin", f"{t0}:refs/heads/{BR}", c=S)
        R = mk("e2"); w(os.path.join(R, "s12_es/MODE"), "fail"); rc, o = go(R, es=True); chk(rc == 2 and "판독이 또 멈췄다" in o and "7.25" not in o and tipf() == t0, "⛔음성: es_only — 판독이 멈추면 아무것도 안 올린다 (화면의 숫자는 가린다)")
        os.remove(os.path.join(R, "s12_es/MODE")); w(os.path.join(R, "s12_es/es_gap.json"), "{}\n"); rc, o = go(R, es=True); chk(rc == 2 and "일부만" in o and tipf() == t0, "⛔음성: es_only — 판정 파일이 일부만 있으면 멈춘다")
        R = mk("e3"); good = G["ES_PINS"]; G["ES_PINS"] = {**good, "tools/sei/electronic_class.py": "0" * 64}; rc, o = go(R, es=True); chk(rc == 3 and "electronic_class.py" in o and not os.path.exists(os.path.join(R, "s12_es/CALLS")) and tipf() == t0, "⛔음성: es_only — 꺼낸 도구 하나라도 지문이 다르면 읽지도 올리지도 않는다"); G["ES_PINS"] = good
        chk(all(sha(read_file(os.path.join(me, k))) == h for k, h in keep["ES_PINS"].items()), "es_only 가 꺼내 쓰는 진짜 파일 여섯의 지문이 박은 것과 같다")
        R = mk("r5"); p = os.path.join(W, "tools/sei/extract_gap.py"); t = open(p).read(); w(p, t + "#\n"); rc, o = go(R); chk(rc == 3 and "extract_gap.py" in o and not os.path.exists(os.path.join(R, "s12_es/CALLS")), "⛔음성: 판독 도구가 바뀌어 있으면 읽지도 올리지도 않는다"); w(p, t)
        G["LIB_SHA"] = "0" * 64; chk(go(R)[0] == 3, "⛔음성: 회수 도구의 지문이 다르면 멈춘다"); G["LIB_SHA"] = keep["LIB_SHA"]; w(os.path.join(R, "chain_b2o3/chain.log"), "ghp_abcdef\n"); rc, o = go(R); chk(rc == 3 and "토큰" in o and tipf() == t0, "⛔음성: 토큰 꼴이 있으면 올리지 않는다")
        w(os.path.join(R, "chain_b2o3/chain.log"), "ok\n"); G["MAX_ALL"] = 10; chk(go(R)[0] == 3 and tipf() == t0, "⛔음성: 너무 크면 올리지 않는다"); G["MAX_ALL"] = keep["MAX_ALL"]
        w(os.path.join(O, "hooks/pre-receive"), "#!/bin/sh\necho 'Authentication failed' >&2; exit 1\n"); os.chmod(os.path.join(O, "hooks/pre-receive"), 0o755); rc, o = go(R); chk(rc == 4 and "✅" not in o and tipf() == t0, "⛔음성: push 가 거절되면 ✅ 를 안 찍는다")
    finally:
        G.update(keep); os.environ.clear(); os.environ.update(env); shutil.rmtree(T, ignore_errors=True)
    print(f"b2o3_chain_finish selftest: {n[0]}/{n[1]} {'PASS' if n[0] == n[1] else 'FAIL'}"); return 0 if n[0] == n[1] else 1


def main():
    ap = argparse.ArgumentParser(description="gabia 의 B₂O₃ 사슬 판독 · 회수"); ap.add_argument("--selftest", action="store_true"); ap.add_argument("--no_push", action="store_true"); ap.add_argument("--es_only", action="store_true")
    ap.add_argument("--run", default="/data/work/runs/b2o3_bo_2026_11_09"); ap.add_argument("--wt", default="/data/work/wt_b2o3_chain"); ap.add_argument("--py", default="/data/apps/miniforge3/envs/uma/bin/python")
    ap.add_argument("--repo", default="/data/work/repo"); ap.add_argument("--ref", default="FETCH_HEAD"); a = ap.parse_args()
    if a.selftest:
        return selftest()
    try:
        return es_only(a) if a.es_only else main_run(a)
    except Stop as e:
        print("⛔ " + str(e)); return e.rc


if __name__ == "__main__":
    sys.exit(main())
