"""오프라인 검토 자료 (일반판) — 대상 커밋의 파일 바이트 + git 원 객체 (커밋 · 경로의 트리) + MANIFEST · README.
모든 객체를 sha1("<type> <len>\\0" + bytes) 로 다시 셈해 단정 · 실자료 · util · reviews/ 제외 · ZIP 은 결정적.
usage: python3 -I build_offline_generic.py CONFIG.json OUT.zip
CONFIG = {"request_id", "target", "files": [...], "dirs": [...], "date_time": [Y,M,D,h,m,s]}"""
import hashlib
import json
import subprocess
import sys
import zipfile
from pathlib import Path

REPO = Path("/home/user/Yonghoon-DEM-DFT")
BANNED = ("util_lfp", "lfp_data", "/reviews/")


def git(*a) -> bytes:
    return subprocess.run(["git", "-C", str(REPO), *a], capture_output=True, check=True).stdout


def obj(sha: str, typ: str) -> bytes:
    b = git("cat-file", typ, sha)
    assert hashlib.sha1(f"{typ} {len(b)}\0".encode() + b).hexdigest() == sha, (typ, sha)
    return b


def tree_entries(raw: bytes) -> dict:
    out, i = {}, 0
    while i < len(raw):
        sp = raw.index(b" ", i)
        nul = raw.index(b"\0", sp)
        out[raw[sp + 1:nul].decode("utf-8")] = (raw[i:sp].decode(), raw[nul + 1:nul + 21].hex())
        i = nul + 21
    return out


def main():
    cfg = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    out_zip = Path(sys.argv[2])
    target = cfg["target"]
    commit = obj(target, "commit")
    first = commit.split(b"\n", 1)[0].decode()
    assert first.startswith("tree ")
    root = first[5:]
    trees: dict = {}

    def tree(sha):
        if sha not in trees:
            trees[sha] = obj(sha, "tree")
        return trees[sha]

    paths = list(cfg["files"])
    for d in cfg["dirs"]:
        paths += git("ls-tree", "-r", "--name-only", target, d).decode().split("\n")
    paths = sorted({p for p in paths if p})
    assert not [p for p in paths if any(b in ("/" + p.lower()) for b in BANNED)], "제외 대상이 섞였다"
    files = []
    for p in paths:
        cur, chain = root, [{"tree_path": "", "tree": root}]
        parts = p.split("/")
        for k, name in enumerate(parts):
            ent = tree_entries(tree(cur))[name]
            if k < len(parts) - 1:
                assert ent[0] == "40000", (p, name, ent)
                cur = ent[1]
                chain.append({"tree_path": "/".join(parts[:k + 1]), "tree": cur})
            else:
                assert ent[0] in ("100644", "100755"), (p, ent)
                blob = obj(ent[1], "blob")
                files.append({"path": p, "bytes": len(blob), "sha256": hashlib.sha256(blob).hexdigest(), "git_blob_sha1": ent[1],
                              "mode": ent[0], "chain": chain, "_blob": blob})
    manifest = {"kind": f"{cfg['request_id']} 오프라인 검토 자료 (git 객체 해시 사슬)", "target_commit": target, "target_root_tree": root,
                "files": [{k: v for k, v in f.items() if k != "_blob"} for f in files],
                "objects": {"commits": [target], "trees": sorted(trees)},
                "excluded": ["LFP_Data.xlsx (실자료)", "util_LFP.py 와 모든 사본 (저장소의 사본은 모두 reviews/ 아래)",
                             "bms-balancing/reviews/ 전부 (앞 회차 회신 포함)", "그 밖의 저장소 파일 · 이력"],
                "hash_rule": "git 객체 해시 = sha1(b'<type> <len>\\0' + bytes) · type ∈ blob · tree · commit"}
    lines = []
    for sha in sorted(trees):
        lines.append(f"## tree {sha}")
        for name, (mode, h) in sorted(tree_entries(trees[sha]).items()):
            lines.append(f"{mode} {h} {name}")
        lines.append("")
    readme = README.format(rid=cfg["request_id"], target=target, root=root, n_files=len(files), n_trees=len(trees))
    entries = [("README_OFFLINE.md", readme.encode("utf-8")),
               ("MANIFEST.json", (json.dumps(manifest, ensure_ascii=False, indent=1, sort_keys=True) + "\n").encode("utf-8")),
               ("TREES.txt", "\n".join(lines).encode("utf-8")), (f"objects/{target}.commit", commit)]
    entries += [(f"objects/{sha}.tree", trees[sha]) for sha in sorted(trees)]
    entries += [(f"files/{f['path']}", f["_blob"]) for f in files]
    zt = tuple(cfg["date_time"])
    with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name, data in entries:
            zi = zipfile.ZipInfo(name, date_time=zt)
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o100644 << 16
            z.writestr(zi, data)
    zb = out_zip.read_bytes()
    print("zip", len(zb), hashlib.sha256(zb).hexdigest(), "· files", len(files), "· trees", len(trees), "· raw bytes", sum(f["bytes"] for f in files))


README = """# {rid} 오프라인 검토 자료 — 대상 커밋 `{target}`

- **목적:** 검토 기기에 대상 커밋이 없을 때, 검토에 쓰는 파일이 대상 커밋 안의 바로 그 바이트임을 **네트워크 · 저장소 변경 없이** 확인한다. 검토 본문 (PROMPT) 은 그대로이고 이 자료는 접근 보충이다.
- **들어 있는 것:** `files/` (경로 = 저장소 경로 · 바이트 그대로 · {n_files} 파일) · `objects/` (git 원 객체 — 대상 커밋 · 경로의 트리 {n_trees}) · `MANIFEST.json` (파일마다 크기 · sha256 ·
  git blob sha1 · 루트에서 그 파일까지의 트리 사슬) · `TREES.txt` (트리 원본을 사람이 읽게 푼 목록 — 대조의 근거는 이진 원본).
- **뺀 것:** 실자료 (`LFP_Data.xlsx`) · `util_LFP.py` 와 모든 사본 · `bms-balancing/reviews/` 전부 · 그 밖의 저장소 파일 · 이력.

## 확인 방법 (git 이 있으면 저장소 밖 아무 폴더에서 · `-w` 없이 · 쓰기 0)

1. 커밋: `git hash-object --literally -t commit --no-filters objects/{target}.commit` 의 출력 = `{target}` · 그 파일 첫 줄 `tree {root}`.
2. 트리: `objects/*.tree` 마다 `git hash-object --literally -t tree --no-filters objects/<T>.tree` 의 출력 = 파일 이름의 `<T>` (`--literally` — `.gitattributes` 를 품은 트리에서 git 의 객체
   검사가 그 blob 을 읽으려다 멈추는 것만 건너뜀 · 해시는 같다).
3. 파일: `files/<경로>` 마다 `git hash-object --no-filters files/<경로>` 의 출력 = `MANIFEST.json` 의 `git_blob_sha1` (Windows 의 줄끝 변환을 막으려고 `--no-filters` 필수).
4. 연결: `MANIFEST.json` 의 `chain` — 루트 트리 `{root}` 에서 시작해 각 트리 원본 안의 그 이름 항목이 다음 트리 · 마지막에 파일의 blob 해시를 가리킨다 (트리 원본은 이진
   `<mode> <name>\\0<20 바이트 해시>` 의 반복 · `TREES.txt` 는 풀어 쓴 것). git 으로 보려면 새로 만든 빈 임시 저장소에서만 `git hash-object -w --literally -t tree --no-filters` 로 넣고
   `git ls-tree <T>` 로 본다 (기존 저장소에는 쓰지 않는다).

git 이 없으면 같은 해시를 직접 셈한다: `sha1(b"<type> <len>\\0" + bytes)` (type = blob · tree · commit).

## 이 자료가 아닌 것

실행 지시가 아니다. `files/` 안의 스크립트 · 시험 파일을 실행 · import 하지 않는다 (본문의 금지 그대로).
"""

if __name__ == "__main__":
    main()
