"""변이 감사 — 바뀐 비교 함수를 한 곳씩 틀리게 바꾸고 test_c2a3.py 가 실패하는지 본다 (원본은 고치지 않는다). 사용: mutate_c2a3.py <임시 폴더> <결과 json>"""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
M = [  # (이름, 원문, 바꾼 글)
    ("옛 규칙으로 되돌림 (두 배제 모두)", "used = any(r[k] for k in USED[s_true])", 'used = r["flip_K"] or r["flip_A"]'),
    ("순수 j0 truth 에서 자기 가설을 봄", '0.0: ("flip_A",)', '0.0: ("flip_K",)'),
    ("순수 면적 truth 에서 자기 가설을 봄", '1.0: ("flip_K",)', '1.0: ("flip_A",)'),
    ("섞인 truth 에서 Λ_A 를 빠뜨림", '0.5: ("flip_K", "flip_A")', '0.5: ("flip_K",)'),
    ("섞인 truth 에서 Λ_K 를 빠뜨림", '0.5: ("flip_K", "flip_A")', '0.5: ("flip_A",)'),
    ("섞인 truth 에서 둘 다 뒤집혀야 실패", "used = any(r[k] for k in USED[s_true])", "used = all(r[k] for k in USED[s_true])"),
    ("배제를 아예 보지 않음", " and not used}", "}"),
    ("치우침을 부호 있는 값으로", 'bool(abs(r["bias"]) <=', 'bool(r["bias"] <='),
    ("치우침을 보지 않음", 'bool(abs(r["bias"]) <= J.S11_BIAS * (1 + 1e-9)) and not used', "not used"),
    ("뒤집힘 표시를 쓰는 배제로만 줄임 (자기 가설의 '격자 몫' 이 사라짐)", '"flip_used": used,', '"flip_used": used, "flip": used,'),
    ("단계가 새 함수를 쓰지 않음", "    J.s11_compare = s11_compare ", "    J.s11_compare_new = s11_compare "),
    ("규칙이 없는 truth 를 조용히 받음", "USED[s_true])", "USED.get(s_true, ()))"),
]


def main() -> int:
    tmp, out = Path(sys.argv[1]), Path(sys.argv[2])
    src, res = (HERE / "c2a_judge3.py").read_text(encoding="utf-8"), []
    for i, (name, a, b) in enumerate(M):
        root = tmp / f"m{i:02d}"
        shutil.rmtree(root, ignore_errors=True)
        d = root / HERE.name
        d.mkdir(parents=True)
        for x in ("c1_20261124", "c2_20261224", "c2a_20261224"):
            os.symlink(HERE.parent / x, root / x)
        shutil.copy(HERE / "test_c2a3.py", d)
        if src.count(a) != 1:
            res.append({"i": i, "name": name, "status": f"원문이 {src.count(a)} 번 나온다 — 변이 안 됨", "tail": ""})
            continue
        (d / "c2a_judge3.py").write_text(src.replace(a, b), encoding="utf-8")
        r = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", str(d / "test_c2a3.py")], capture_output=True, text=True, cwd=d)
        tail = ([x for x in r.stdout.strip().splitlines() if x] or [""])[-1]
        ok = r.returncode == 1 and "failed" in tail and "error" not in tail
        res.append({"i": i, "name": name, "status": "잡힘" if ok else f"못 잡음 (rc {r.returncode})", "tail": tail})
        shutil.rmtree(root, ignore_errors=True)
    for r in res:
        print(r["i"], r["status"], r["name"], "|", r["tail"], flush=True)
    out.write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    n = sum(r["status"] == "잡힘" for r in res)
    print(f"변이 {len(res)} 개 가운데 {n} 개 잡힘")
    return 0 if n == len(res) else 1


if __name__ == "__main__":
    sys.exit(main())
