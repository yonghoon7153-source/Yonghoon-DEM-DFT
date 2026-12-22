#!/usr/bin/env python3
"""GU 재현 — 두 문서의 bash 울타리와 그 안의 python 을 커밋된 판에서 그대로 꺼낸다 (고치지 않는다).

  python3 gu_extract.py <저장소> <나갈 폴더> [커밋 (기본 HEAD)]

나오는 것: s2_collect.sh · s2_push.sh · th_collect.sh · th_push.sh · th_judge.sh (울타리 글) · rd.py (2 단계 검사기) · rx.py (θ 가림 · 누출 · 서식 목록) · cr.py (θ 카드 등록 쌍)
울타리 글의 sha256 앞 16 자가 요청서 GU 가 적은 지문과 다르면 종료 1 (다른 판을 시험하지 않게).
못 하는 것: 블록을 돌리지 않는다 · 지문이 같다는 것은 '리뷰가 본 글과 같은 글' 이라는 뜻일 뿐 옳다는 뜻이 아니다.
"""
import hashlib
import os
import re
import subprocess
import sys

S2 = "kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md"
TH = "kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md"
PINS = {"s2_collect": "b940f561ac8b974b", "s2_push": "b0903319a929267e", "th_collect": "2f4e2bc8dea73e93",
        "th_push": "c0e6cc973a3afdec", "th_judge": "86ec08ab97ef187c"}


def show(repo, ref, path):
    return subprocess.check_output(["git", "-C", repo, "show", "%s:%s" % (ref, path)]).decode("utf-8")


def fences(text):
    return re.findall(r"^```bash\n(.*?)^```$", text, re.S | re.M)


def sha16(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()[:16]


def bash_unquote(block, name):
    """NAME='…' (작은따옴표 · 안에 작은따옴표 없음) 의 값."""
    m = re.search(r"^%s='([^']*)'" % name, block, re.M)
    if not m:
        raise SystemExit("⛔ %s 를 못 찾았다" % name)
    return m.group(1)


def main():
    repo, out = sys.argv[1], sys.argv[2]
    ref = sys.argv[3] if len(sys.argv) > 3 else "HEAD"
    os.makedirs(out, exist_ok=True)
    got, bad = {}, 0
    for path in (S2, TH):
        for f in fences(show(repo, ref, path)):
            for h in (sha16(f), sha16(f.rstrip("\n"))):
                for k, v in PINS.items():
                    if h == v:
                        got[k] = f
    for k, v in PINS.items():
        ok = k in got
        bad += not ok
        print("%-11s %s %s" % (k, v, "같음" if ok else "없음 (이 판에 이 지문의 울타리가 없다)"))
    if bad:
        return 1
    for k, f in got.items():
        open(os.path.join(out, k + ".sh"), "w", encoding="utf-8").write(f)
    rd = re.search(r"<<'PY' &&\n(.*?)^PY$", got["s2_collect"], re.S | re.M).group(1)
    open(os.path.join(out, "rd.py"), "w", encoding="utf-8").write(rd)
    open(os.path.join(out, "rx.py"), "w", encoding="utf-8").write(bash_unquote(got["th_collect"], "RX"))
    open(os.path.join(out, "cr.py"), "w", encoding="utf-8").write(bash_unquote(got["th_collect"], "CR"))
    open(os.path.join(out, "cr5.py"), "w", encoding="utf-8").write(bash_unquote(got["th_judge"], "CR"))
    print("rd.py %d 줄 · rx.py %d 줄 · cr.py 두 블록 글자 같음 %s" % (rd.count("\n"), open(os.path.join(out, "rx.py"), encoding="utf-8").read().count("\n") + 1,
          open(os.path.join(out, "cr.py"), encoding="utf-8").read() == open(os.path.join(out, "cr5.py"), encoding="utf-8").read()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
