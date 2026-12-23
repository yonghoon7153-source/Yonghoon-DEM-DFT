"""verify_history.py 가 틀린 자료를 거절하는지 — 발송 ZIP 의 사본을 한 곳씩 바꿔 돌린다 (쓰기 = 새 빈 폴더만 · 끝에 사본을 지움).
usage: python3 -I verify_history_negative.py PACKAGE.zip verify_history.py WORKDIR(없어야 함) LEDGER_PATH"""
import subprocess
import sys
import zipfile
from pathlib import Path

src, tool, work, led = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]), sys.argv[4]
work.mkdir()
with zipfile.ZipFile(src) as z:
    items = [(i.filename, z.read(i)) for i in z.infolist()]
rd = "history/README_HISTORY.md"
rows = [ln.split("`")[1] for ln in dict(items)[rd].decode("utf-8").split("\n") if ln.startswith("| `")]     # 새것 → 옛것
size = [ln.rsplit("| ", 1)[1].split(" ")[0] for ln in dict(items)[rd].decode("utf-8").split("\n") if ln.startswith("| `")]
RES, APP = rows[2], rows[3]                                                                                # 결과 커밋 · 그 부모 (승인 커밋)
tree = next(n for n, _ in items if n.startswith("history/") and n.endswith(".tree"))


def run(name, f) -> int:
    p = work / "x.zip"
    with zipfile.ZipFile(p, "w", zipfile.ZIP_STORED) as z:
        changed = 0
        for n, b in items:
            c = f(n, b)
            changed += c != b
            z.writestr(n, c)
    r = subprocess.run([sys.executable, "-I", tool, str(p), led], capture_output=True, text=True)
    p.unlink()
    assert changed == (0 if name == "그대로" else 1), (name, changed)
    print(f"{name}: rc {r.returncode} · {'통과' if r.returncode == 0 else '거절'}")
    return r.returncode


def swap(b, x, y):
    a, c = f"| `{x}` |".encode(), f"| `{y}` |".encode()
    return b.replace(a, b"| `@` |").replace(c, a).replace(b"| `@` |", c)


ok = run("그대로", lambda n, b: b) == 0
bad = [run("결과 커밋의 부모를 바꿈", lambda n, b: b.replace(b"parent " + APP.encode(), b"parent " + rows[4].encode()) if n == f"history/{RES}.commit" else b),
       run("트리 한 바이트", lambda n, b: b[:-1] + bytes([b[-1] ^ 1]) if n == tree else b),
       run("원장 앞부분 한 바이트", lambda n, b: b[:1000] + bytes([b[1000] ^ 1]) + b[1001:] if n == "files/" + led else b),
       run("표의 원장 크기", lambda n, b: b.replace(f"| {size[4]} ".encode(), f"| {int(size[4]) - 1} ".encode()) if n == rd else b),
       run("표의 커밋 순서", lambda n, b: swap(b, RES, APP) if n == rd else b)]
work.rmdir()
print("거절", sum(r != 0 for r in bad), "/", len(bad))
sys.exit(0 if ok and all(bad) else 1)
