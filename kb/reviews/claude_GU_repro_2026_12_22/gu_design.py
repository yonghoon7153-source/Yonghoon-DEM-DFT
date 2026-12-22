#!/usr/bin/env python3
"""GU 재현 — 설계 질문의 재료: (1) 실물에서 '서식을 벗겨야만 보이는 주소' 가 정말 있나 · (2) 좁힌 계약 (글자 그대로 검사 + 허용 글자 + CR = 줄바꿈) 을 실물에 대면 무엇이 멈추나 · (3) 사람이 자유 형식 로그를 다 보면 몇 줄인가 · (4) 그 계약이 놓치는 우리 반례.

  python3 gu_design.py <저장소> <꺼낸 폴더 (rd.py)> <gu_text.py>

좁힌 계약은 여기서 재 보기만 하는 시제품이다 — 회수 블록을 고치지 않는다. 숫자 · 이름만 찍고 내용은 안 찍는다.
못 하는 것: 아직 안 가져온 네 잡의 파일은 못 본다 · 계정 · 호스트 이름은 저장소에 없어 (이미 가려짐) 주소 꼴만 센다.
"""
import ast
import collections
import concurrent.futures as cf
import os
import re
import subprocess
import sys

repo, x, tx = sys.argv[1:4]
src = open(os.path.join(x, "rd.py"), encoding="utf-8").read()
ns = {}
exec(compile(src[:src.index("md, a = sys.argv[1], sys.argv[2:]")], "rd_head", "exec"), ns)
PUNCT = "§±²³·Å×°̄ΔΣΓΩδθσμνλ–—…₂₃₄→↔←∈−∥≈≠≡≤≥⏩①②③④⑤⑥⑦⑧⑨⑩⑪⑫ⓐ─⚠⛔✅✓✗⟂⟨⟩‘’“”"   # 우리 실행기 · 드라이버 글에 나오는 것 + 회수본에서 본 것
OKC = re.compile("[^\\t\\n\\x20-\\x7e가-힣ㄱ-ㅣ%s]" % re.escape(PUNCT))
IP4 = re.compile(rb"(?<![0-9.])(?:[0-9]{1,3}\.){3}[0-9]{1,3}(?![0-9.])")
RISK = re.compile("\\]\\(|\\]\\[|\\]:|<[A-Za-z/!?]|&[A-Za-z#][A-Za-z0-9]*;|`|\x1b|[\u00ad\u200b-\u200f\u2028-\u202e\u2060-\u2064\ufeff\uff00-\uffef]")


def one(p):
    b = open(os.path.join(repo, p), "rb").read()
    raw = len(ns["ip_hits"](b, []))
    only = 0
    try:
        vs, bad = ns["forms"](b)
        for v in vs:
            h = [m for m in ns["ip_hits"](v, [])]
            if len(h) > raw:
                only = max(only, len(h) - raw)
    except Exception as e:
        return p, raw, -1, repr(e)[:80]
    return p, raw, only, ""


ls = subprocess.check_output(["git", "-C", repo, "ls-files", "-z", "db/raw"]).decode().split("\0")
TEXT = re.compile(r"\.(out|in|log|txt|err|json|receipt|postcheck|tainted)$|/(SHA256SUMS|PSEUDO_SHA256)$")
sel = [p for p in ls if p and TEXT.search(p) and os.path.isfile(os.path.join(repo, p)) and 0 < os.path.getsize(os.path.join(repo, p)) <= (3_000_000 if "/dem_req03" in p else 250_000)]
dem = [p for p in sel if "/dem_req03" in p]
# 넓은 쪽은 크기가 작은 것부터 고르게 700 개 (같은 꼴이 많아 다 보면 오래 걸린다)
oth = sorted(p for p in sel if "/dem_req03" not in p and RISK.search(open(os.path.join(repo, p), "rb").read().decode("utf-8", "surrogateescape")))
print("## (1) 서식을 벗겨야만 보이는 주소 꼴 — 지금 2 단계 검사기의 검사본 (forms · views) 로")
for nm, b in (("자 확인 (넣어 본 것) 192.0.<b>2.8</b>", b"peer 192.0.<b>2.8</b>\n"), ("자 확인 (넣어 본 것) ANSI 색이 낀 192.0.2.8", b"peer 192.0.\x1b[1m2.8\x1b[0m\n"), ("자 확인 (서식 없는 주소)", b"peer 192.0.2.8\n")):
    raw, vs = len(ns["ip_hits"](b, [])), ns["forms"](b)[0]
    print("- %s → 글자 그대로 %d · 벗기면 최대 %d" % (nm, raw, max([len(ns["ip_hits"](v, [])) for v in vs] + [0])))
with cf.ProcessPoolExecutor(max_workers=max(2, (os.cpu_count() or 4) - 1)) as ex:
    for name, ps in (("같은 실행기 (dem_req03_*) 다", dem), ("그 밖 가운데 서식 꼴 글자가 든 파일 다", oth)):
        r = list(ex.map(one, ps, chunksize=4))
        print("- %s: 파일 %d · 글자 그대로 주소 꼴이 든 파일 %d · **벗겨야만 더 나오는 파일 %d** · 검사 오류 %d" % (name, len(r), sum(1 for q in r if q[1]), sum(1 for q in r if q[2] > 0), sum(1 for q in r if q[2] < 0)))
        for q in [q for q in r if q[2] != 0][:12]:
            print("    %s: 글자 그대로 %d · 벗기면 +%d %s" % (q[0].replace("db/raw/", ""), q[1], q[2], q[3]))

print("\n## (2)(3) 잡 폴더마다 — 좁힌 계약에 걸리는 줄 · 자유 형식 로그 줄 수")
FREE = re.compile(r"\.(log|txt|err|tainted)$")
for d in sorted({os.path.dirname(p) for p in ls if p}):
    names = sorted(os.path.basename(p) for p in ls if os.path.dirname(p) == d)
    if not ({"done.txt", "node.txt"} & set(names) and {"chain.log", "run.log"} & set(names)):
        continue
    bad, cr, free, ferr, chars, ext = 0, 0, 0, 0, collections.Counter(), set()
    for nm in names:
        f = os.path.join(repo, d, nm)
        b = open(f, "rb").read()
        t = b.decode("utf-8", "surrogateescape")
        cr += len(re.findall("\r(?!\n)", t))
        q = t.replace("\r\n", "\n").replace("\r", "\n").split("\n")
        for y in q:
            z = OKC.findall(y)
            bad += bool(z)
            chars.update(z)
        if FREE.search(nm):
            free += sum(1 for y in q if y.strip())
            ferr += nm.endswith(".err")
        ext.add(os.path.splitext(nm)[1] or nm)
    print("- %s: 허용 밖 글자 줄 %d %s · 줄 가운데 CR %d · 자유 형식 로그 (.log · .txt · .err) 빈 줄 뺀 %d 줄 · 확장자 %s" % (
        d.replace("db/raw/", ""), bad, " ".join("U+%04X×%d" % (ord(c), n) for c, n in chars.most_common(6)), cr, free, " ".join(sorted(ext))))

print("\n## (4) 우리 반례 (gu_text.py) 를 좁힌 계약에 대면")
s = open(tx, encoding="utf-8").read()
ctx = {}
exec(compile(ast.Module([n for n in ast.parse(s).body if isinstance(n, ast.Assign) and any(getattr(t, "id", "") in ("A", "CASES") or isinstance(t, ast.Tuple) for t in n.targets)], []), "cases", "exec"), ctx)
W = [re.compile(r"(?<![A-Za-z0-9])%s(?![A-Za-z0-9])" % w) for w in ("alice", "node01")]
for c in ctx["CASES"]:
    t = c[3]
    z = [y for y in t.replace("\r\n", "\n").replace("\r", "\n").split("\n")]
    hit = any(IP4.search(y.encode()) or any(w.search(y) for w in W) for y in z)
    out = "글자 그대로 막음" if hit else ("허용 밖 글자로 멈춤" if any(OKC.search(y) for y in z) else "통과 (놓침)" if c[4] else "통과 (맞음)")
    print("- %s → %s" % (c[0], out))
