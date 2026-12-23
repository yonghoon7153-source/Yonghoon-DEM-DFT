#!/usr/bin/env python3
"""zn_seed.py — 저장소에 올린 Zn ORCA 결과 (zn_collect.py 의 폴더) 로 계산 폴더를 다시 만든다. 다른 기계에서 이어 돌리거나 여기서 판정할 때 쓴다. 표준 라이브러리만.

  python3 zn_seed.py --src db/raw/zn_binder_cluster_2026_12_23/hit2_<날짜> --work <새 폴더> [--want <SHA256SUMS 의 sha256>]
  python3 zn_seed.py --selftest

왜: 올릴 때 컴퓨터 이름과 홈 폴더를 가려서 .out 의 지문이 영수증 (receipt.json 의 out_sha256) 과 달라진다. 러너와 판독기는 그런 폴더를 '출력이 바뀌었다' 로 보고 안 받는다.
하는 일: ① 올린 파일이 SHA256SUMS 와 맞는지 ② 원본 지문 (RAW_SHA256SUMS) 이 영수증의 지문과 같은지 — 둘 다 맞을 때만 영수증의 지문을 올린 파일의 것으로 바꾸고, 원본 지문과 까닭을 'seeded' 칸에 남긴다.
가져오는 것: 끝난 잡 (done) 과 기술적으로 멈춘 잡 (failed). 돌다가 꺼진 잡 (interrupted · running) 은 안 가져온다 — 러너가 처음부터 다시 돌린다.
⛔ 못 하는 것: 값이 맞는지 안 본다 (판독 · 판정은 zn_orca.py) · 파동함수 같은 큰 파일은 저장소에 없어서 못 살린다 · 이미 있는 폴더에는 안 쓴다 · 지어낸 결과를 막지 못한다 (RAW_SHA256SUMS 까지 같이 고치면 통과한다 — 그래서 --want 로 폴더 전체의 지문을 못 박는다).
종료 코드: 0 만들었다 · 2 거부.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile


class Refuse(Exception):
    pass


def sha(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def sums(p):
    d = {}
    for ln in open(p, encoding="utf-8"):
        m = re.fullmatch(r"([0-9a-f]{64})  (\S.*)\n?", ln)
        if not m or m.group(2) in d or m.group(2).startswith("/") or ".." in m.group(2).split("/"):
            raise Refuse(f"{os.path.basename(p)} 를 못 읽었다: {ln.strip()[:90]}")
        d[m.group(2)] = m.group(1)
    return d


def seed(src, work, want=None):
    """→ (가져온 잡, 안 가져온 잡). 하나라도 어긋나면 아무것도 안 남기고 Refuse."""
    src, work = os.path.abspath(src), os.path.abspath(work)
    if os.path.lexists(work):
        raise Refuse("계산 폴더가 이미 있다 — 섞지 않는다")
    listed, raw = os.path.join(src, "SHA256SUMS"), os.path.join(src, "RAW_SHA256SUMS")
    if not (os.path.isfile(listed) and os.path.isfile(raw)):
        raise Refuse("올린 폴더에 지문 목록 (SHA256SUMS · RAW_SHA256SUMS) 이 없다")
    if want and sha(listed) != want:
        raise Refuse(f"올린 폴더가 기대한 것과 다르다 ({sha(listed)[:16]} · 기대 {want[:16]})")
    S, R = sums(listed), sums(raw)
    if S.get("RAW_SHA256SUMS") != sha(raw):
        raise Refuse("원본 지문 목록이 SHA256SUMS 와 안 맞는다")
    bad = [k for k, h in S.items() if not os.path.isfile(os.path.join(src, k)) or sha(os.path.join(src, k)) != h]
    if bad:
        raise Refuse(f"올린 파일이 지문과 다르다: {' · '.join(bad[:4])}")
    took, left, tmp = [], [], work + ".seeding"
    if os.path.lexists(tmp):
        shutil.rmtree(tmp)
    os.makedirs(tmp)
    try:
        for n in sorted(os.listdir(src)):
            d, rp = os.path.join(src, n), os.path.join(src, n, "receipt.json")
            if not os.path.isfile(rp):
                continue
            rec = json.load(open(rp, encoding="utf-8"))
            if rec.get("job") != n or rec.get("state") not in ("done", "failed"):
                left.append((n, rec.get("state")))             # 돌다가 꺼진 것 · 옆으로 옮긴 폴더
                continue
            files = sorted(os.listdir(d))
            stray = [f for f in files if f"{n}/{f}" not in S or f"{n}/{f}" not in R]
            if stray:
                raise Refuse(f"{n}: 지문 목록에 없는 파일이 있다 ({stray[0]})")
            k = f"{n}/{n}.out"
            if k not in R or rec.get("out_sha256") != R[k]:
                raise Refuse(f"{n}: 원본 출력의 지문이 영수증과 다르다 — 가려서 달라진 것이 아니다")
            t = os.path.join(tmp, n); os.makedirs(t)
            for f in files:
                shutil.copyfile(os.path.join(d, f), os.path.join(t, f))
            if S[k] != R[k]:
                rec["out_sha256"] = S[k]
            rec["seeded"] = {"from": os.path.basename(src), "out_sha256_raw": R[k], "why": "올릴 때 컴퓨터 이름 · 홈 폴더를 가렸다. 원본 지문이 영수증과 같은 것을 확인하고 지문만 올린 파일의 것으로 바꿨다"}
            with open(os.path.join(t, "receipt.json"), "w", encoding="utf-8") as f:
                f.write(json.dumps(rec, ensure_ascii=False, indent=1) + "\n")
            took.append((n, rec["state"]))
        if not took:
            raise Refuse("가져올 끝난 잡이 하나도 없다")
        os.rename(tmp, work)
    except BaseException:
        shutil.rmtree(tmp, ignore_errors=True)
        raise
    return took, left


def selftest():
    ok = bad = 0
    T = tempfile.mkdtemp(prefix="zn_seed_")

    def chk(c, m):
        nonlocal ok, bad
        print(("  ⭕ " if c else "  ⛔ ") + m)
        ok, bad = (ok + 1, bad) if c else (ok, bad + 1)

    def make(name, edit=None, seal=True):
        """올린 폴더 흉내 — 원본 (이름이 든 출력) 의 지문을 적고 · 가린 출력을 놓는다."""
        s = os.path.join(T, name); os.makedirs(s); raw = {}
        for j, st in (("a", "done"), ("b", "failed"), ("c", "interrupted"), ("d", "done")):
            os.makedirs(os.path.join(s, j)); o = f"Host name: pc9\nE {j}\n" if j != "d" else "E d\n"
            h = hashlib.sha256(o.encode()).hexdigest(); raw[f"{j}/{j}.out"] = h
            open(os.path.join(s, j, j + ".out"), "w").write(o.replace("pc9", "<host>"))
            rec = json.dumps({"job": j, "state": st, "out_sha256": h if st != "interrupted" else None, "core_sha256": "x"}) + "\n"
            open(os.path.join(s, j, "receipt.json"), "w").write(rec); raw[f"{j}/receipt.json"] = hashlib.sha256(rec.encode()).hexdigest()
        open(os.path.join(s, "runner.log"), "w").write("log\n"); raw["runner.log"] = hashlib.sha256(b"log\n").hexdigest()
        if edit:
            edit(s, raw)
        open(os.path.join(s, "RAW_SHA256SUMS"), "w").write("".join(f"{h}  {k}\n" for k, h in raw.items()))
        fs = sorted(os.path.relpath(os.path.join(b, f), s) for b, _, x in os.walk(s) for f in x if f != "SHA256SUMS")
        if seal:
            open(os.path.join(s, "SHA256SUMS"), "w").write("".join(f"{sha(os.path.join(s, k))}  {k}\n" for k in fs))
        return s

    def no(name, key, src, want=None, work=None):
        w = work or os.path.join(T, "w_" + name)
        had = os.path.lexists(w)
        try:
            seed(src, w, want); chk(False, f"⛔음성: {name} — 거부했어야 한다")
        except Refuse as x:
            chk(key in str(x) and (had or not os.path.lexists(w)) and not os.path.lexists(w + ".seeding"), f"⛔음성: {name} — {str(x)[:70]}")
    try:
        s = make("ok"); w = os.path.join(T, "w"); took, left = seed(s, w, sha(os.path.join(s, "SHA256SUMS")))
        chk(took == [("a", "done"), ("b", "failed"), ("d", "done")] and left == [("c", "interrupted")] and sorted(os.listdir(w)) == ["a", "b", "d"], "끝난 잡 · 멈춘 잡만 가져오고 꺼진 잡은 두고 온다")
        r = json.load(open(os.path.join(w, "a", "receipt.json"))); r0 = json.load(open(os.path.join(s, "a", "receipt.json")))
        chk(r["out_sha256"] == sha(os.path.join(w, "a", "a.out")) != r0["out_sha256"] == r["seeded"]["out_sha256_raw"], "가린 출력: 지문을 올린 파일의 것으로 바꾸고 원본 지문을 남긴다")
        chk({k: v for k, v in r.items() if k not in ("out_sha256", "seeded")} == {k: v for k, v in r0.items() if k != "out_sha256"}, "영수증의 다른 칸은 그대로다")
        r = json.load(open(os.path.join(w, "d", "receipt.json"))); chk(r["out_sha256"] == r["seeded"]["out_sha256_raw"], "가릴 것이 없던 출력: 지문이 그대로다")
        no("이미 있는 폴더", "이미 있다", s, work=w)
        no("다른 폴더", "기대한 것과 다르다", s, want="0" * 64)

        def swap(p, a, b):
            t = open(p).read(); assert a in t; open(p, "w").write(t.replace(a, b))
        s = make("edited"); swap(os.path.join(s, "a", "a.out"), "E a", "E 9"); no("올린 뒤 고친 출력", "지문과 다르다", s)
        no("영수증과 다른 원본", "가려서 달라진 것이 아니다", make("raw", lambda s, raw: raw.update({"a/a.out": "1" * 64})))
        no("목록에 없는 파일", "목록에 없는 파일", make("stray", lambda s, raw: open(os.path.join(s, "d", "x.txt"), "w").write("?")))
        s = make("rawedit"); open(os.path.join(s, "RAW_SHA256SUMS"), "a").write("2" * 64 + "  z\n"); no("고친 원본 목록", "안 맞는다", s)
        no("목록 없음", "지문 목록", make("nolist", seal=False))

        def only_c(s, raw):
            for j in "abd":
                shutil.rmtree(os.path.join(s, j)); [raw.pop(k) for k in list(raw) if k.startswith(j + "/")]
        no("끝난 잡이 없음", "하나도 없다", make("none", only_c))
        no("폴더 밖을 가리키는 이름", "못 읽었다", make("dots", lambda s, raw: raw.update({"../x": "3" * 64})))

        def moved(s, raw):                                      # 옆으로 옮긴 폴더 — 영수증의 이름이 폴더와 다르다
            os.rename(os.path.join(s, "a"), os.path.join(s, "a.failed_1"))
            for f in ("a.out", "receipt.json"):
                raw["a.failed_1/" + f] = raw.pop("a/" + f)
        s = make("moved", moved); took, left = seed(s, os.path.join(T, "w_moved")); chk([n for n, _ in took] == ["b", "d"] and ("a.failed_1", "done") in left, "옆으로 옮긴 폴더는 안 가져온다")
    finally:
        shutil.rmtree(T, ignore_errors=True)
    print(f"selftest {ok}/{ok + bad}")
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--src"); ap.add_argument("--work"); ap.add_argument("--want"); ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if not a.src or not a.work:
        ap.error("--src 와 --work 가 있어야 한다")
    try:
        took, left = seed(a.src, a.work, a.want)
    except Refuse as x:
        print(f"⛔ {x}")
        return 2
    print(f"   가져온 잡 {len(took)} (끝 {sum(s == 'done' for _, s in took)} · 멈춤 {sum(s == 'failed' for _, s in took)}) · 처음부터 다시 돌 잡 {len(left)}" + (f" ({' · '.join(n for n, _ in left)})" if left else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
