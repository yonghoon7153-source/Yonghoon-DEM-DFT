"""M1 의 고정 — 시험 16 파일과 표 넷의 sha256 을 M1.json 에 적는다 (요청서 v6 §7-1 의 M1). 이 뒤로는 단계 실행기가 실행마다 이 바이트인지 본다.
usage (저장소 뿌리에서): python3 -I -B bms-balancing/evidence/reil_opts2_impl_20261223/m1/freeze.py
쓰기 앞에 make_m1.py · make_red.py 의 산출이 지금 시험 파일에서 만든 것과 같은지, 새 시험에 글자로 적은 근거 파일의 sha256 이 그 폴더의 파일과 같은지 본다 (구현 전에는 그 줄까지 돌지 않아 RED 로는
드러나지 않는다). M1.json 이 이미 있으면 쓰지 않는다."""
import ast
import hashlib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BMS = HERE.parents[2]
EV = "evidence/reil_opts2_impl_20261223"
NAMES = ("c4a_callcount", "reil_c4_0a", "reil_c4_0a_fix", "reil_c4_0b1", "reil_c4_0b1_fix", "reil_c4_0b1_fix2", "reil_c4_0b2", "reil_c4_0b2_fix", "reil_c4e", "reil_c4e1_launch", "reil_c4e1_runner",
         "reil_c4e_fix", "reil_c4a", "reil_c4a_opts2", "reil_c5_pilot", "reil_c6_profile")
FILES = [f"tests/test_{n}.py" for n in NAMES] + [f"{EV}/m1/{n}" for n in ("ALLOW_COLLECT.json", "ALLOW_TABLE.json", "EXPECTED_NODEIDS.txt", "RED_EXPECT.json")]


def evidence_problems():
    """새 시험의 `EVIDENCE` · `PINNED` (글자) ↔ 그 폴더의 파일."""
    tree = ast.parse((BMS / "tests/test_reil_c4a_opts2.py").read_text(encoding="utf-8"))
    named = {n.targets[0].id: n.value for n in tree.body if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name)}
    folder = BMS / "evidence" / named["EVIDENCE"].right.value
    pinned = ast.literal_eval(named["PINNED"])
    bad = [n for n, want in pinned.items() if hashlib.sha256((folder / n).read_bytes()).hexdigest() != want]
    print("근거 파일", len(pinned), folder.name, "· 다른 것", bad)
    return bad


def main():
    assert not evidence_problems()
    for tool in ("make_m1.py", "make_red.py"):
        subprocess.run([sys.executable, "-I", "-B", str(HERE / tool), "--check"], check=True)
    ids = (HERE / "EXPECTED_NODEIDS.txt").read_text(encoding="utf-8").splitlines()
    red = json.loads((HERE / "RED_EXPECT.json").read_text(encoding="utf-8"))
    assert (len(ids), len(set(ids)), len(red)) == (642, 642, 466)
    data = {"kind": "OPTS2_M1_FROZEN", "basis": "요청서 v6 §7-1 M1 · 정정 기록 둘 · 원장 §239 · §241", "names": 642, "red_names": 466, "k1_new_tests": 371,
            "files": {rel: hashlib.sha256((BMS / rel).read_bytes()).hexdigest() for rel in FILES}}
    with open(HERE / "M1.json", "x", encoding="utf-8") as f:
        f.write(json.dumps(data, ensure_ascii=False, sort_keys=True, indent=1) + "\n")
    print("고정", len(FILES), hashlib.sha256((HERE / "M1.json").read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
