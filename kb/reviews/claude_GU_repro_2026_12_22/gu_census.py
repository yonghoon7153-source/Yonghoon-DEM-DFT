#!/usr/bin/env python3
"""GU 재현 — 실물 재기: 저장소에 이미 회수해 둔 우리 원시 파일에 리뷰 반례의 재료가 얼마나 있나 (개수만 · 내용은 안 찍는다).

  python3 gu_census.py <저장소> <꺼낸 폴더 (rd.py)>

보는 것: 두 회수 블록이 가져올 꼴과 같은 실행기 · 프로그램이 쓴 파일 (DEM 03 분리일 · R0 · 2 단계 QE 출력 · UMA θ 로그 · 실행기 기록 · sacct · SHA256SUMS …) 과, 넓게 본 다른 QE · UMA 로그.
못 하는 것: 아직 안 가져온 111 · V1 · 010r1 · 110 의 파일은 못 본다 (같은 실행기가 쓴 꼴로 미루어 볼 뿐) · 봉인된 V1 값은 저장소에 없고 찾지도 않는다.
"""
import ast
import collections
import os
import re
import subprocess
import sys

repo, x = sys.argv[1], sys.argv[2]
src = open(os.path.join(x, "rd.py"), encoding="utf-8").read()
ns = {}
exec(compile(src[:src.index("md, a = sys.argv[1], sys.argv[2:]")], "rd_head", "exec"), ns)   # 도우미 정의만 (모드 실행 줄 앞까지)
flines, FXD = ns["flines"], ns["FXD"]
ls = subprocess.check_output(["git", "-C", repo, "ls-files", "-z", "db/raw"]).decode().split("\0")
SETS = [("같은 실행기 (dem_req03_*)", lambda p: p.startswith("db/raw/dem_req03_")),
        ("그 밖 QE · UMA 원시 (db/raw 나머지 글 파일 ≤ 5 MB)", lambda p: not p.startswith("db/raw/dem_req03_"))]
TEXT = re.compile(r"\.(out|in|log|txt|err|csv|json|receipt|postcheck|tainted|sha256)$|/(SHA256SUMS|RAW_SHA256SUMS|PSEUDO_SHA256)$")
KEYS = [("](", rb"\]\("), ("][", rb"\]\["), ("참조 정의 꼴", None), ("이메일 자동 링크 <x@y>", rb"<[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9]"), ("'<' + 영문자·/·!·?", rb"<[A-Za-z/!?]"), ("백틱", rb"`"), ("줄 가운데 CR", rb"\r(?!\n|\Z)"),
        ("줄 끝 CRLF", rb"\r\n"), ("ESC", rb"\x1b"), ("NUL", rb"\0"), ("&…; 문자 참조", rb"&[A-Za-z#][A-Za-z0-9]*;")]
for name, sel in SETS:
    ps = [p for p in ls if p and sel(p) and TEXT.search(p)]
    cnt, files, bad8, over, nonascii, n, ext = collections.Counter(), collections.defaultdict(list), [], [], collections.Counter(), 0, collections.Counter()
    fl_tot, cr_kind = 0, collections.Counter()
    for p in ps:
        f = os.path.join(repo, p)
        if not os.path.isfile(f) or os.path.getsize(f) > 5_000_000:
            continue
        b = open(f, "rb").read()
        n += 1
        ext[(re.search(r"\.([A-Za-z0-9]+)$", p) or re.search(r"/([^/]+)$", p)).group(1)] += 1
        t = b.decode("utf-8", "surrogateescape")
        for k, r in KEYS:
            c = sum(1 for q in t.split("\n") if FXD.search(q)) if r is None else len(re.findall(r, b))
            if c:
                cnt[k] += c
                files[k].append((c, p))
        if re.search(rb"\r(?!\n|\Z)", b):   # 줄 가운데 CR 은 어떤 파일이 내나 (2 단계 = QE 실행기 · θ = UMA 실행기)
            cr_kind["%s · %s" % (p.rsplit(".", 1)[-1], "QE 출력" if b"Program PWSCF" in b[:4000] else "진행 막대가 든 로그" if re.search(rb"it/s|\d+%\|", b) else "그 밖")] += 1
        if re.search("[\udc80-\udcff]", t):
            bad8.append(p)
        for ch in set(t):
            if ord(ch) > 126:
                nonascii["한글 음절" if "가" <= ch <= "힣" else "못 푼 바이트" if "\udc80" <= ch <= "\udcff" else ch] += 1
        if len(b) < 1_500_000:
            k = len(flines(t))
            fl_tot += k
            if k > 200:
                over.append((k, p))
    print("## %s — 파일 %d" % (name, n))
    print("확장자: " + " · ".join("%s %d" % kv for kv in ext.most_common(14)))
    for k, _ in KEYS:
        ff = sorted(files[k], reverse=True)[:3]
        print("- %s: %d 곳 · 파일 %d%s" % (k, cnt[k], len(files[k]), (" — " + " · ".join("%s (%d)" % (os.path.basename(p), c) for c, p in ff)) if ff else ""))
    if cr_kind:
        print("  줄 가운데 CR 이 든 파일의 꼴: " + " · ".join("%s %d" % kv for kv in cr_kind.most_common()))
    print("- UTF-8 아닌 바이트가 든 파일: %d%s" % (len(bad8), (" — " + " · ".join(os.path.basename(p) for p in bad8[:4])) if bad8 else ""))
    print("- 서식 목록 규칙에 걸리는 줄: 합 %d · 200 줄 넘는 파일 %d%s" % (fl_tot, len(over), (" — " + " · ".join("%s (%d)" % (os.path.basename(p), k) for k, p in sorted(over, reverse=True)[:5])) if over else ""))
    print("- ASCII 밖 글자 (파일 수): " + (" ".join("%s %d" % kv for kv in sorted(nonascii.items(), key=lambda kv: (-kv[1], kv[0]))[:24]) or "없음"))
    print()

# ── 잡 폴더마다: 두 블록이 가져오는 꼴 (맨 위 파일 · *.EXIT 빼고) 로 셌을 때 서식 목록이 몇 줄이나 되나 (200 상한과 견줌)
print("## 이미 회수한 잡 폴더마다 서식 목록 줄 합 (200 상한과 견줌)")
rows = []
for d in sorted({os.path.dirname(p) for p in ls if p}):
    names = {os.path.basename(p) for p in ls if os.path.dirname(p) == d}
    if not ({"done.txt", "node.txt"} & names and {"chain.log", "run.log"} & names):
        continue
    tot, by, asc = 0, {}, 0
    for nm in sorted(names):
        f = os.path.join(repo, d, nm)
        if nm.endswith(".EXIT") or not os.path.isfile(f) or os.path.getsize(f) > 5_000_000:
            continue
        t = open(f, "rb").read().decode("utf-8", "surrogateescape")
        fl = flines(t)
        k = len(fl)
        q = t.split("\n")
        asc += sum(1 for i in fl if 0 < i <= len(q) and not re.search("[^\\x20-\\x7e\\t가-힣ㄱ-ㅎ·…—–→≤≥×Å²³°±−]", q[i - 1]))
        tot += k
        if k:
            by[nm] = k
    rows.append((tot, asc, d, by, len(names)))
for tot, asc, d, by, n in sorted(rows, reverse=True):
    print("- %s: %d 줄 (그 가운데 한글 · 우리 문장부호만 있는 줄 %d) · 파일 %d — %s" % (d.replace("db/raw/", ""), tot, asc, n, " · ".join("%s %d" % kv for kv in sorted(by.items(), key=lambda kv: -kv[1])[:5]) or "0"))
print("잡 폴더 %d 개 · 최대 %d 줄 · 200 줄 넘는 폴더 %d" % (len(rows), max((r[0] for r in rows), default=0), sum(r[0] > 200 for r in rows)))
