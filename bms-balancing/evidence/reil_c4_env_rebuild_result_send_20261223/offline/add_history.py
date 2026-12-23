"""오프라인 검토 자료에 history/ 를 덧붙인다 — 이어진 커밋들의 원 객체 (커밋 · 정한 경로의 트리) 로 '부모' 와 '바뀐 것' 을 네트워크 없이 대조하게 한다.
usage: python3 -I add_history.py BASE.zip CONFIG.json OUT.zip   (BASE = build_offline_generic.py 의 출력 · 그 항목은 순서 · 바이트 그대로 두고 뒤에 더한다 · 결정적)
CONFIG["history"] = {"commits": [새것 … 옛것], "paths": [트리 경로 …], "ledger": 원장 경로, "names": {커밋: 한 줄 설명}}"""
import hashlib
import json
import subprocess
import sys
import zipfile
from pathlib import Path

REPO = Path("/home/user/Yonghoon-DEM-DFT")


def git(*a) -> bytes:
    return subprocess.run(["git", "--no-replace-objects", "-C", str(REPO), *a], capture_output=True, check=True).stdout


def obj(sha: str, typ: str) -> bytes:
    b = git("cat-file", typ, sha)
    assert hashlib.sha1(f"{typ} {len(b)}\0".encode() + b).hexdigest() == sha, (typ, sha)
    return b


def main():
    base, cfg, out = Path(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text(encoding="utf-8")), Path(sys.argv[3])
    h = cfg["history"]
    commits, trees, rows = {}, {}, []
    for k, c in enumerate(h["commits"]):
        raw = commits[c] = obj(c, "commit")
        head = raw.split(b"\n\n", 1)[0].decode("utf-8", "replace").split("\n")
        root, parents = head[0].split()[1], [x.split()[1] for x in head if x.startswith("parent ")]
        assert len(parents) == 1 and (k + 1 == len(h["commits"]) or parents[0] == h["commits"][k + 1]), (c, parents)
        for p in h["paths"]:
            ls = git("ls-tree", "-d", "--object-only", c, p).decode().split() if p else [root]
            assert len(ls) <= 1, (c, p)
            for t in ls:                    # 그 커밋에 아직 없는 폴더는 건너뛴다
                trees[t] = obj(t, "tree")
        size = int(git("cat-file", "-s", f"{c}:{h['ledger']}").decode())
        blob = git("rev-parse", f"{c}:{h['ledger']}").decode().strip()
        rows.append((c, parents[0], root, size, blob))
    lines = ["# history/ — 이어진 커밋의 원 객체 (부모 · 바뀐 것을 네트워크 없이 대조)", "",
             f"- `<sha>.commit` {len(commits)} 개 · `<sha>.tree` {len(trees)} 개 (각 커밋의 루트 · " + " · ".join(f"`{p}`" for p in h["paths"] if p) + " — 그 커밋에 있는 것만). 파일 바이트는 없다. 커밋 메시지 · 서명은 객체에 든 그대로다.", "",
             "| 커밋 (새것 → 옛것) | 무엇 | 부모 | 루트 트리 | 그 커밋의 원장 (크기 B · blob sha1) |", "|---|---|---|---|---|"]
    for c, par, root, size, blob in rows:
        lines.append(f"| `{c}` | {h['names'][c]} | `{par[:12]}…` | `{root[:12]}…` | {size} · `{blob}` |")
    lines += ["", "## 확인 방법", "",
              "1. `history/*.commit` · `history/*.tree` 마다 `git hash-object --literally -t commit|tree --no-filters <파일>` 의 출력 = 파일 이름 (또는 `sha1(b\"<type> <len>\\0\" + bytes)`).",
              "2. 커밋 원문의 `parent` 줄이 표의 다음 커밋을 가리킨다 · `tree` 줄이 표의 루트 트리다. 맨 위 커밋은 `objects/` 의 대상 커밋과 같은 것이다.",
              "3. 이웃한 두 커밋의 루트 트리를 항목마다 견준다. 다른 항목이 폴더이면 그 안의 트리 (`history/` 또는 `objects/`) 로 내려가 다시 견준다 — 남는 것이 그 커밋이 바꾼 전부다.",
              "4. 원장은 덧붙이기만 한다: 대상 커밋의 원장 파일 (`files/` 안) 의 앞 N 바이트 (N = 표의 크기) 로 셈한 `sha1(b\"blob <N>\\0\" + 앞 N 바이트)` 가 표의 blob sha1 과 같으면, 그 커밋의 원장은 지금 원장의 앞부분 그대로다.", ""]
    entries = [("history/README_HISTORY.md", "\n".join(lines).encode("utf-8"))]
    entries += [(f"history/{c}.commit", commits[c]) for c in h["commits"]] + [(f"history/{t}.tree", trees[t]) for t in sorted(trees)]
    zt = tuple(cfg["date_time"])
    with zipfile.ZipFile(base) as b, zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        have = [(i.filename, b.read(i)) for i in b.infolist()]
        assert not [n for n, _ in have if n.startswith("history/")]
        for name, data in have + entries:
            zi = zipfile.ZipInfo(name, date_time=zt)
            zi.compress_type, zi.external_attr = zipfile.ZIP_DEFLATED, 0o100644 << 16
            z.writestr(zi, data)
    zb = out.read_bytes()
    print("zip", len(zb), hashlib.sha256(zb).hexdigest(), "· 바탕 항목", len(have), "· history 커밋", len(commits), "· 트리", len(trees))


if __name__ == "__main__":
    main()
