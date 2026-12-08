"""C4-A 실행 요청서 초안의 결속 블록 값 계산 · 대조 (stdlib · 읽기만 · 대상 코드를 import · 실행하지 않는다).

usage:
  /usr/bin/python3.11 -I binding.py values <consts.json> <out_block.json>      — 결속 블록의 값을 만들고 근거를 출력
  /usr/bin/python3.11 -I binding.py check  <consts.json> <request.md>          — 요청서 안의 c4a-binding 블록을 두 프로그램의 소비값 재구성과 대조

두 프로그램의 소비값 (consumed) 재구성:
  launcher_a precheck 954–958 · measure_inputs 801–829 (이름 규칙) · build_argv 784–797 (run-a 에 주는 인자)
  run-a prepare_a 1714–1722 · _input_files 1585–1595 · _binding_table 567–586 · _bound_frame_path 1608–1618 · _sha_or_none 1621–1625
대조 규칙: 두 쪽의 `_canon` (= json.dumps(_plain(o), ensure_ascii=False, sort_keys=True) — launcher 556–558 · run-a 248–250) 이 같아야 한다 (형까지).
자료 두 파일 (`SP/c4e1/data`) 은 지금 없다 — 고정값 (launcher DATA_FILES 60–61 = run-a _expected_inputs 1601 = p0 상수) 을 쓴다.
"""
import hashlib
import json
import os
import stat
import sys
from pathlib import Path, PurePath

REPO = Path("/home/user/Yonghoon-DEM-DFT")
BMS = REPO / "bms-balancing"
SP = Path("/tmp/claude-0/-home-user-Yonghoon-DEM-DFT/b881d255-9513-5adc-9b14-3c0be18d7ad6/scratchpad")
EVIDENCE = BMS / "evidence" / "reil_c4a_20261208"           # 이 요청서가 고정하는 증거 폴더 (이름 규칙 ^reil_c4a_20[0-9]{6}$)
SOURCES_A = BMS / "evidence/reil_c4a_impl_20261208/d/sources/SOURCES_A.json"
FRAME = BMS / "evidence/reil_c4a_impl_20261208/d/sources/SOURCES_A_FRAME.json"
SOURCES_A_SHA = "a2f7169e5b3eb789d20b8b9878bd776826d87f83fa1b45c512f70ce3d3c5953e"
FRAME_SHA = "bf873b2d158de2fa224fe4b06bb9734ae54ea16c42db027e5e02999082404278"


def sha(b):
    return hashlib.sha256(b).hexdigest()


def key(k):
    if isinstance(k, str):
        return k
    if k is None or isinstance(k, (bool, int, float)):
        return json.dumps(k)
    return str(k)


def plain(o):
    if isinstance(o, dict):
        return {key(k): plain(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [plain(v) for v in o]
    if o is None or isinstance(o, (str, bool, int, float)):
        return o
    if isinstance(o, PurePath):
        return str(o)
    return repr(o)


def canon(o):
    return json.dumps(plain(o), ensure_ascii=False, sort_keys=True)


def read_regular(p: Path):
    """launcher `_read_regular` 와 같은 규칙 (절대 · lstat 일반 파일 · resolve 가 자기 자신)."""
    if not p.is_absolute():
        return None, "절대 경로가 아니다"
    try:
        st = os.lstat(p)
    except OSError as e:
        return None, f"없음 ({e.__class__.__name__})"
    if not stat.S_ISREG(st.st_mode):
        return None, "일반 파일이 아니다"
    if p.resolve() != p:
        return None, f"resolve 가 다르다 {p.resolve()}"
    return p.read_bytes(), None


def load_consts(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def build(C):
    run, la = C["run"]["values"], C["launch"]["values"]
    data_dir = Path(la["SP"]) / "c4e1" / "data"
    work = Path(la["SP"]) / "c4a"
    notes = []
    # 입력 (launcher measure_inputs 의 이름 규칙 = run-a _input_files)
    inputs = {}
    pinned = la["DATA_FILES"]
    for n in ("LFP_Data.xlsx", "util_LFP.py"):
        p = data_dir / n
        b, why = read_regular(p)
        if b is None:
            inputs[n] = {"sha256": pinned[n]["sha256"], "bytes": pinned[n]["bytes"]}
            notes.append(f"{n}: {p} {why} → 고정값 (launcher DATA_FILES L{C['launch']['lines']['DATA_FILES']}) 을 쓴다")
        else:
            inputs[n] = {"sha256": sha(b), "bytes": len(b)}
            notes.append(f"{n}: 있음 — 잰 값 (고정값과 같은가: {inputs[n] == {'sha256': pinned[n]['sha256'], 'bytes': pinned[n]['bytes']}})")
    fixed = {"P0_RESULT.json": BMS / "evidence/reil_p0_20261006/P0_RESULT.json",
             "C6_MANIFEST.json": BMS / "reil_c6_rebuild_20261124/MANIFEST.json",
             "ARRAYS_MANIFEST.json": BMS / "reil_c4_arrays_20261013/MANIFEST.json"}
    for n, p in fixed.items():
        b, why = read_regular(p)
        if b is None:
            raise SystemExit(f"{n}: {p} {why}")
        inputs[n] = {"sha256": sha(b), "bytes": len(b)}
        notes.append(f"{n}: sha256sum · os.stat 의 값 — {p}")
    e3a = BMS / "evidence/reil_c4e1_20261106/run"
    names = sorted(x.name for x in e3a.iterdir())
    for n in names:
        b, why = read_regular(e3a / n)
        if b is None:
            raise SystemExit(f"E3A_{n}: {why}")
        inputs["E3A_" + n] = {"sha256": sha(b), "bytes": len(b)}
    notes.append(f"E3A_*: {e3a} 의 iterdir (정렬) {len(names)} 항목 — 모두 일반 파일")
    # 상수 대조 (run-a 의 신뢰 기대값과 같은가)
    exp = {"P0_RESULT.json": run["P0_RESULT_SHA256"], "C6_MANIFEST.json": run["SEAL_MANIFEST_SHA256"],
           "ARRAYS_MANIFEST.json": run["ARRAYS_MANIFEST_SHA256"]}
    exp.update({"E3A_" + n: s for n, s in run["E3A_RUN_FILES"].items()})
    bad = [n for n, s in exp.items() if inputs.get(n, {}).get("sha256") != s]
    extra = sorted(set(inputs) - set(exp) - {"LFP_Data.xlsx", "util_LFP.py"})
    if bad or extra:
        raise SystemExit(f"run-a 기대값과 다르다 {bad} · 기대값 없는 입력 {extra}")
    p0 = C["p0"]["values"]
    if (pinned["LFP_Data.xlsx"] != {"bytes": p0["SIZE_XLSX"], "sha256": p0["SHA_XLSX"]}
            or pinned["util_LFP.py"] != {"bytes": run["UTIL_BYTES"], "sha256": p0["SHA_UTIL"]}
            or sorted(C["outer"]["values"]["DATA_SHA256"]) != sorted([p0["SHA_XLSX"], p0["SHA_UTIL"]])
            or C["judge"]["values"]["DATA_FILES"] != pinned
            or C["e_run"]["values"]["UTIL_BYTES"] != run["UTIL_BYTES"]):
        raise SystemExit("자료 고정값이 파일들 사이에서 다르다")
    notes.append("자료 고정값: launcher DATA_FILES = judge DATA_FILES = run-a (p0.SHA_XLSX · p0.SIZE_XLSX · p0.SHA_UTIL · UTIL_BYTES) = outer DATA_SHA256 = E reil_c4e_run UTIL_BYTES")
    # 목록 둘 — 잰 sha = 봉인 sha
    for p, s in ((SOURCES_A, SOURCES_A_SHA), (FRAME, FRAME_SHA)):
        b, why = read_regular(p)
        if b is None or sha(b) != s:
            raise SystemExit(f"{p}: {why or sha(b)} ≠ {s}")
    if run["LIMITS_A"] != la["LIMITS_A"] or run["TIMES_S"] != dict(la["TIMES_S"], child_wait=la["CHILD_WAIT_S"]):
        raise SystemExit("LIMITS_A · TIMES_S 가 run-a ↔ launcher 에서 다르다")
    for k in ("N_WORKERS", "TICK_S", "DISK_EVERY_S", "APPROVAL_SCOPE", "BINDING_KEYS"):
        if run[k] != la[k] or C["run"]["types"][k] != C["launch"]["types"][k]:
            raise SystemExit(f"{k} 가 run-a ↔ launcher 에서 다르다")
    binding = {"approval_scope": run["APPROVAL_SCOPE"],
               "sources_a": {"path": str(SOURCES_A), "sha256": SOURCES_A_SHA},
               "sources_a_frame": {"path": str(FRAME), "sha256": FRAME_SHA},
               "inputs": dict(sorted(inputs.items())),
               "limits_a": run["LIMITS_A"],
               "times_s": run["TIMES_S"],
               "n_workers": run["N_WORKERS"], "tick_s": run["TICK_S"], "disk_every_s": run["DISK_EVERY_S"],
               "paths": {"work": str(work), "data": str(data_dir), "evidence": str(EVIDENCE)}}
    if list(binding) != list(run["BINDING_KEYS"]):
        raise SystemExit("키 순서 · 집합이 BINDING_KEYS 와 다르다")
    return binding, notes


def consumed_launcher(C, binding):
    la = C["launch"]["values"]
    inputs = dict(binding["inputs"])     # measure_inputs — 시작 때 잰 값 (지금: 저장소 파일은 잰 값 · 자료 둘은 고정값 = 복원 뒤 기대값)
    return {"sources_a": {"path": str(Path(binding["sources_a"]["path"])), "sha256": SOURCES_A_SHA},
            "sources_a_frame": {"path": str(Path(binding["sources_a_frame"]["path"])), "sha256": FRAME_SHA},
            "inputs": inputs, "limits_a": dict(la["LIMITS_A"]), "times_s": dict(la["TIMES_S"], child_wait=la["CHILD_WAIT_S"]),
            "n_workers": la["N_WORKERS"], "tick_s": la["TICK_S"], "disk_every_s": la["DISK_EVERY_S"],
            "paths": {"work": str(Path(la["SP"]) / "c4a"), "data": str(Path(la["SP"]) / "c4e1" / "data"), "evidence": str(EVIDENCE)}}


def consumed_run(C, binding, frame_path_from_block):
    run, la = C["run"]["values"], C["launch"]["values"]
    work = Path(la["SP"]) / "c4a"                                            # build_argv 의 --work str(WORK)
    xlsx = Path(la["SP"]) / "c4e1" / "data" / "LFP_Data.xlsx"                # build_argv 의 --xlsx str(Path(data) / "LFP_Data.xlsx")
    fb = Path(frame_path_from_block).read_bytes() if frame_path_from_block else None
    return {"approval_scope": run["APPROVAL_SCOPE"],
            "sources_a": {"path": str(Path(str(SOURCES_A))), "sha256": sha(SOURCES_A.read_bytes())},
            "sources_a_frame": {"path": frame_path_from_block, "sha256": sha(fb) if fb is not None else None},
            "inputs": dict(binding["inputs"]), "limits_a": dict(run["LIMITS_A"]), "times_s": dict(run["TIMES_S"]),
            "n_workers": run["N_WORKERS"], "tick_s": run["TICK_S"], "disk_every_s": run["DISK_EVERY_S"],
            "paths": {"work": str(work), "data": str(xlsx.parent), "evidence": str(Path(str(EVIDENCE)))}}


def fenced(text, tag):
    lines = text.split("\n")
    opens = sum(1 for ln in lines if ln.strip().startswith("```" + tag))
    out, i = [], 0
    while i < len(lines):
        if lines[i].strip() == "```" + tag:
            j = i + 1
            while j < len(lines) and lines[j].strip() != "```":
                j += 1
            out.append("\n".join(lines[i + 1:j]) if j < len(lines) else None)
            i = j + 1
        else:
            i += 1
    return out, opens


def unique_pairs(pairs):
    d = {}
    for k, v in pairs:
        if k in d:
            raise ValueError(f"중복 키 {k!r}")
        d[k] = v
    return d


def block_text(binding):
    """요청서에 넣을 블록 본문 — 위 키 순서 · 들여쓰기 1 · ensure_ascii False (형은 json.dumps 그대로 — 20.0 · 4294967296)."""
    return json.dumps(binding, ensure_ascii=False, indent=1)


def main():
    mode, cpath = sys.argv[1], sys.argv[2]
    C = load_consts(cpath)
    binding, notes = build(C)
    if mode == "values":
        Path(sys.argv[3]).write_text(block_text(binding) + "\n", encoding="utf-8")
        for n in notes:
            print("근거:", n)
        for n, v in binding["inputs"].items():
            print(f"input {n:28s} {v['sha256']} {v['bytes']:>10,}")
        print("canon sha256 (블록 값 전체):", sha(canon(binding).encode()))
        return 0
    req = Path(sys.argv[3]).read_bytes()
    text = req.decode("utf-8")
    blocks, opens = fenced(text, "c4a-binding")
    print(f"c4a-binding 블록 {len(blocks)} · 여는 줄 {opens}")
    if len(blocks) != 1 or opens != 1 or blocks[0] is None:
        print("FAIL 블록이 정확히 하나가 아니다")
        return 1
    doc = json.loads(blocks[0], object_pairs_hook=unique_pairs)
    probs = []
    if set(doc) != set(C["run"]["values"]["BINDING_KEYS"]):
        probs.append(f"키 집합 {sorted(doc)}")
    if doc.get("approval_scope") != C["run"]["values"]["APPROVAL_SCOPE"]:
        probs.append("approval_scope")
    fp = doc.get("sources_a_frame", {}).get("path") if isinstance(doc.get("sources_a_frame"), dict) else None
    cl, cr = consumed_launcher(C, binding), consumed_run(C, binding, fp)
    for k in C["run"]["values"]["BINDING_KEYS"]:
        if k == "approval_scope":
            continue
        a, l, r = canon(doc.get(k)), canon(cl[k]), canon(cr[k])
        print(f"{k:16s} launcher {'=' if a == l else '≠'} · run-a {'=' if a == r else '≠'}")
        if a != l or a != r:
            probs.append(k)
    if canon(doc) != canon(binding):
        probs.append("블록 ≠ values 의 계산값")
    other = {t: fenced(text, t)[1] for t in ("c4a-approval",)}
    print("요청서 안의 다른 블록 여는 줄:", other)
    print("요청서 sha256:", sha(req), "· bytes:", len(req))
    print("결과:", "OK" if not probs else f"FAIL {probs}")
    return 0 if not probs else 1


if __name__ == "__main__":
    sys.exit(main())
