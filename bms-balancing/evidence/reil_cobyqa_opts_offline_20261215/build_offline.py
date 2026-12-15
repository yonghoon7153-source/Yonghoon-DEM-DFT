"""REIL-COBYQA-OPTS-v1 오프라인 검토 자료 — 대상 커밋의 파일 바이트 + git 원 객체 (커밋 · 경로의 트리) + MANIFEST.
모든 객체를 sha1("<type> <len>\\0" + bytes) 로 다시 셈해 단정 · 실자료 · util · reviews/ 제외 · ZIP 은 결정적 (고정 시각 · 정렬).
usage: python3 -I build_offline.py OUT.zip"""
import hashlib
import json
import subprocess
import sys
import zipfile
from pathlib import Path

REPO = Path("/home/user/Yonghoon-DEM-DFT")
TARGET = "cebca656cdbd1d32a9fef6ae3638f6211028de4c"
BASE_SHORT = "e17047d"
FILES = [
    "bms-balancing/docs/REIL_COBYQA_OPTIONS_AMENDMENT_REQUEST_v1_20261215.md",
    "bms-balancing/docs/REIL_PREREQUISITES_STATUS_20261004.md",
    "bms-balancing/docs/REIL_EXTERNAL_VALIDATION_PROTOCOL_v2_ANNEX_A.md",
    "bms-balancing/docs/REIL_COBYQA_START_SEND_20261208.md",
    "bms-balancing/evidence/reil_c4a_20261208/run/STORE_A.json",
    "bms-balancing/evidence/reil_c4a_20261208/run/END_RECORD.json",
    "bms-balancing/evidence/reil_c5_pilot_20261006/ROWS.json",
    "bms-balancing/evidence/reil_p0_20261006/P0_RESULT.json",
    "bms-balancing/reil_c4_arrays_0b1_20261013/INDEX.json",
    "bms-balancing/reil_c6_rebuild_20261124/COBYQA_OPTIONS.json",
    "bms-balancing/reil_c6_rebuild_20261124/MANIFEST.json",
    "bms-balancing/scripts/reil_c6_profile.py",
    "bms-balancing/scripts/reil_c5_pilot.py",
    "bms-balancing/scripts/reil_c4_h.py",
    "bms-balancing/scripts/reil_c4_hb.py",
    "bms-balancing/scripts/reil_c4a_run.py",
    "bms-balancing/scripts/reil_c4a_env_gate.py",
    "bms-balancing/scripts/reil_p0.py",
    "bms-balancing/scripts/reil_c4_e3a.py",
    "bms-balancing/scripts/reil_c4e_run.py",
]
DIRS = ["bms-balancing/evidence/reil_c4b_runn1_20261208"]
BANNED = ("util_lfp", "lfp_data", "/reviews/")
ZT = (2026, 12, 15, 0, 0, 0)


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
        mode, name = raw[i:sp].decode(), raw[sp + 1:nul].decode("utf-8")
        out[name] = (mode, raw[nul + 1:nul + 21].hex())
        i = nul + 21
    return out


def root_tree(commit_raw: bytes) -> str:
    first = commit_raw.split(b"\n", 1)[0].decode()
    assert first.startswith("tree ")
    return first[5:]


def main():
    out_zip = Path(sys.argv[1])
    base = git("rev-parse", BASE_SHORT).decode().strip()
    commits = {TARGET: obj(TARGET, "commit"), base: obj(base, "commit")}
    trees: dict = {}

    def tree(sha):
        if sha not in trees:
            trees[sha] = obj(sha, "tree")
        return trees[sha]

    paths = list(FILES)
    for d in DIRS:
        paths += git("ls-tree", "-r", "--name-only", TARGET, d).decode().split("\n")
    paths = sorted({p for p in paths if p})
    assert not [p for p in paths if any(b in ("/" + p.lower()) for b in BANNED)], "제외 대상이 섞였다"
    root = root_tree(commits[TARGET])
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
    unchanged = {}
    for c in (base, TARGET):
        bt = tree_entries(tree(root_tree(commits[c])))["bms-balancing"][1]
        e = tree_entries(tree(bt))
        unchanged[c] = {"root_tree": root_tree(commits[c]), "bms-balancing": bt, "scripts": e["scripts"][1], "tests": e["tests"][1]}
    same = {k: unchanged[base][k] == unchanged[TARGET][k] for k in ("scripts", "tests")}
    assert all(same.values()), same
    manifest = {
        "kind": "REIL-COBYQA-OPTS-v1 오프라인 검토 자료 (git 객체 해시 사슬)",
        "target_commit": TARGET, "target_root_tree": root,
        "base_commit": base,
        "unchanged_since_base": {"note": "두 커밋의 bms-balancing 트리에서 scripts · tests 항목의 트리 해시가 같다 = 그 아래 바이트 변경 0",
                                 "base": unchanged[base], "target": unchanged[TARGET], "equal": same},
        "files": [{k: v for k, v in f.items() if k != "_blob"} for f in files],
        "objects": {"commits": sorted(commits), "trees": sorted(trees)},
        "excluded": ["LFP_Data.xlsx (실자료)", "util_LFP.py 와 모든 사본 (저장소의 사본은 모두 reviews/ 아래)",
                     "bms-balancing/reviews/ 전부 (앞 회차 회신 포함 — 앞 회차 지적은 원장 §176 대조표로 인용)", "그 밖의 저장소 파일 · 이력"],
        "hash_rule": "git 객체 해시 = sha1(b'<type> <len>\\0' + bytes) · type ∈ blob · tree · commit",
    }
    lines = []
    for sha in sorted(trees):
        lines.append(f"## tree {sha}")
        for name, (mode, h) in sorted(tree_entries(trees[sha]).items()):
            lines.append(f"{mode} {h} {name}")
        lines.append("")
    readme = README.format(target=TARGET, base=base, root=root, n_files=len(files), n_trees=len(trees),
                           scripts=unchanged[TARGET]["scripts"], tests=unchanged[TARGET]["tests"])
    entries = [("README_OFFLINE.md", readme.encode("utf-8")),
               ("MANIFEST.json", (json.dumps(manifest, ensure_ascii=False, indent=1, sort_keys=True) + "\n").encode("utf-8")),
               ("TREES.txt", "\n".join(lines).encode("utf-8"))]
    entries += [(f"objects/{sha}.commit", commits[sha]) for sha in sorted(commits)]
    entries += [(f"objects/{sha}.tree", trees[sha]) for sha in sorted(trees)]
    entries += [(f"files/{f['path']}", f["_blob"]) for f in files]
    with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name, data in entries:
            zi = zipfile.ZipInfo(name, date_time=ZT)
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o100644 << 16
            z.writestr(zi, data)
    zb = out_zip.read_bytes()
    print("zip", len(zb), hashlib.sha256(zb).hexdigest(), "· files", len(files), "· trees", len(trees), "· commits", len(commits),
          "· unchanged", same, "· raw bytes", sum(f["bytes"] for f in files))


README = """# REIL-COBYQA-OPTS-v1 오프라인 검토 자료 — 대상 커밋 `{target}`

- **목적:** 검토 기기에 대상 커밋이 없을 때, 검토에 쓰는 파일이 대상 커밋 안의 바로 그 바이트임을 **네트워크 · 저장소 변경 없이** 확인한다. 검토 본문 (PROMPT) 은 그대로이고 이 자료는 접근 보충이다.
- **들어 있는 것:** `files/` (경로 = 저장소 경로 · 바이트 그대로 · {n_files} 파일) · `objects/` (git 원 객체 — 대상 커밋 · 기준 커밋 `{base}` · 경로의 트리 {n_trees}) ·
  `MANIFEST.json` (파일마다 크기 · sha256 · git blob sha1 · 루트에서 그 파일까지의 트리 사슬) · `TREES.txt` (트리 원본을 사람이 읽게 푼 목록 — 대조의 근거는 이진 원본).
- **뺀 것:** 실자료 (`LFP_Data.xlsx`) · `util_LFP.py` 와 모든 사본 · `bms-balancing/reviews/` 전부 (앞 회차 회신 포함 — 앞 회차 지적은 원장 §176 대조표로 인용) · 그 밖의 저장소 파일 · 이력.

## 확인 방법 (git 이 있으면 저장소 밖 아무 폴더에서 · `-w` 없이 · 쓰기 0)

1. 커밋: `git hash-object --literally -t commit --no-filters objects/{target}.commit` 의 출력 = `{target}` · 그 파일 첫 줄 `tree {root}`.
2. 트리: `objects/*.tree` 마다 `git hash-object --literally -t tree --no-filters objects/<T>.tree` 의 출력 = 파일 이름의 `<T>`.
   `--literally` 가 필요한 까닭: `.gitattributes` 항목이 든 트리 (루트 · `bms-balancing`) 는 `--literally` 없이 하면 git 의 객체 검사가 그 blob 을 읽으려다 멈춘다
   (`gitattributesMissing`) — 해시 값은 같고 검사만 건너뛴다 (git 2.43 에서 16 / 16 확인).
3. 파일: `files/<경로>` 마다 `git hash-object --no-filters files/<경로>` 의 출력 = `MANIFEST.json` 의 `git_blob_sha1` (Windows 의 줄끝 변환을 막으려고 `--no-filters` 필수).
4. 연결: `MANIFEST.json` 의 `chain` — 루트 트리 `{root}` 에서 시작해 각 트리 원본 안의 그 이름 항목이 다음 트리 · 마지막에 파일의 blob 해시를 가리킨다. 트리 원본은 이진
   (`<mode> <name>\\0<20 바이트 해시>` 의 반복) · `TREES.txt` 는 같은 내용을 풀어 쓴 것. git 으로 보려면 새로 만든 빈 임시 저장소 (`git init <임시 폴더>`) 에서만
   `git hash-object -w --literally -t tree --no-filters <트리 파일>` 로 넣고 `git ls-tree <T>` 로 항목을 본다 (기존 저장소에는 쓰지 않는다).
5. 코드 변경 0 (본문의 `git diff e17047d cebca65 -- bms-balancing/scripts bms-balancing/tests` 빈 출력): 기준 커밋 `{base}` 과 대상 커밋의 `bms-balancing` 트리에서
   `scripts` = `{scripts}` · `tests` = `{tests}` 로 같다 (`MANIFEST.json` 의 `unchanged_since_base` · 두 커밋의 루트 · `bms-balancing` 트리 원본이 `objects/` 에 있다).

git 이 없으면 같은 해시를 직접 셈한다: `sha1(b"<type> <len>\\0" + bytes)` (type = blob · tree · commit · len = 바이트 수의 10 진 문자열).

## 이 자료가 아닌 것

실행 지시가 아니다. `files/` 안의 스크립트 (`scripts/*.py` · `evidence/*/tools/*.py`) 를 실행 · import 하지 않는다 (본문의 금지 그대로). 시험 · 계산은 요청하지 않는다.
"""

if __name__ == "__main__":
    main()
