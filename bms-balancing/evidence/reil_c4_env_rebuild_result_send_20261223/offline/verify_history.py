"""오프라인 자료의 history/ 를 README_HISTORY 의 확인 1–4 대로 다시 본다 (ZIP 만 읽음 · 표준 라이브러리 · git 없음 · 쓰기 0).
usage: python3 -I verify_history.py PACKAGE.zip LEDGER_PATH"""
import hashlib
import re
import sys
import zipfile

z = zipfile.ZipFile(sys.argv[1])
led = sys.argv[2]
names = z.namelist()
rd = {n: z.read(n) for n in names if n.startswith(("history/", "objects/"))}


def sha1(typ, b):
    return hashlib.sha1(f"{typ} {len(b)}\0".encode() + b).hexdigest()


def entries(raw: bytes) -> dict:
    out, i = {}, 0
    while i < len(raw):
        sp = raw.index(b" ", i)
        nul = raw.index(b"\0", sp)
        out[raw[sp + 1:nul].decode("utf-8")] = (raw[i:sp].decode(), raw[nul + 1:nul + 21].hex())
        i = nul + 21
    return out


C = {n.split("/")[1][:-7]: rd[n] for n in rd if n.endswith(".commit")}
T = {n.split("/")[1][:-5]: rd[n] for n in rd if n.endswith(".tree")}
assert all(sha1("commit", b) == k for k, b in C.items()) and all(sha1("tree", b) == k for k, b in T.items())
print("1 해시 ok · 커밋", len(C), "· 트리", len(T))
tbl = re.findall(r"^\| `([0-9a-f]{40})` \| (.*?) \| `([0-9a-f]{12})…` \| `([0-9a-f]{12})…` \| (\d+) · `([0-9a-f]{40})` \|$", rd["history/README_HISTORY.md"].decode("utf-8"), re.M)
target = [n for n in names if n.startswith("objects/") and n.endswith(".commit")]
assert len(target) == 1 and target[0].split("/")[1][:-7] == tbl[0][0] and rd[f"history/{tbl[0][0]}.commit"] == rd[target[0]]
roots = []
for k, (c, _, par, root, size, blob) in enumerate(tbl):
    head = C[c].split(b"\n\n", 1)[0].decode("utf-8", "replace").split("\n")
    p = [x.split()[1] for x in head if x.startswith("parent ")]
    assert len(p) == 1 and p[0].startswith(par) and head[0].split()[1].startswith(root) and (k + 1 == len(tbl) or p[0] == tbl[k + 1][0])
    roots.append(head[0].split()[1])
print("2 부모 이음 ok ·", " → ".join(t[0][:8] for t in tbl))


def diff(a, b, pre=""):
    x, y, out = entries(T[a]), entries(T[b]), []
    for n in sorted(set(x) | set(y)):
        if x.get(n) == y.get(n):
            continue
        if n in x and n in y and x[n][0] == y[n][0] == "40000" and x[n][1] in T and y[n][1] in T:
            out += diff(x[n][1], y[n][1], pre + n + "/")
        else:
            out.append(("더함" if n not in x else "지움" if n not in y else "바뀜") + (" 폴더 " if (y.get(n) or x[n])[0] == "40000" else " ") + pre + n + " " + (y.get(n) or x[n])[1][:12])
    return out


for k in range(len(tbl) - 1):
    print(f"3 {tbl[k + 1][0][:8]} → {tbl[k][0][:8]} ({tbl[k][1]}): 바뀐 것 전부 =", " / ".join(diff(roots[k + 1], roots[k])))
cur = roots[0]
for nm in led.split("/"):
    _, cur = entries(T[cur])[nm]
now = z.read(f"files/{led}")
assert sha1("blob", now) == cur
for c, _, _, _, size, blob in tbl:
    n = int(size)
    assert sha1("blob", now[:n]) == blob, c
print("4 원장 앞부분 ok ·", " · ".join(f"{t[0][:8]} {t[4]} B" for t in tbl))
