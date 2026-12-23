"""주 세션 — check_review_points.py 가 틀린 글을 실제로 잡는지 본다. 정정 기록의 사본에 틀린 글을 하나씩 넣고 그 사본을 보게 해 모두 rc 1 인지 확인한다.
usage: python3 -I check_negative.py <저장소 폴더> <빈 임시 폴더 (저장소 밖)>   — 저장소에는 쓰지 않는다."""
import subprocess, sys
from pathlib import Path
ROOT, TMP = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(); assert ROOT not in TMP.parents and TMP != ROOT and not list(TMP.iterdir())
src = Path(__file__).with_name("check_review_points.py").read_text(encoding="utf-8"); cor = (ROOT / "bms-balancing/docs/REIL_C4_ENV_REBUILD_RESULT_CORRECTION_20261223.md").read_text(encoding="utf-8")
LINE = 'COR = B / "docs/REIL_C4_ENV_REBUILD_RESULT_CORRECTION_20261223.md"'; assert src.count(LINE) == 1
WRONG = {"해시 한 자리": ("ca969be9adfbddc0", "ca969be9adfbddc1"), "인용한 글자": ('7,657 모두 같음"', '7,656 모두 같음"'), "줄 번호": (':107 "', ':108 "'), "무효의 범위": ("**함께 무효**", "무효"),
         "게이트 명령": ("-I -B bms-balancing/scripts/reil_c4a_env_gate.py", "-I bms-balancing/scripts/reil_c4a_env_gate.py"), "조회 건수": ("GET 32 건", "GET 23 건"), "고유 경로 수": ("고유 경로는 7,656 개", "고유 경로는 7,657 개")}
miss = []
for i, (k, (a, b)) in enumerate(WRONG.items()):
    assert a in cor, k
    p, q = TMP / f"cor{i}.md", TMP / f"check{i}.py"; p.write_text(cor.replace(a, b, 1), encoding="utf-8"); q.write_text(src.replace(LINE, f"COR = Path({str(p)!r})"), encoding="utf-8")
    r = subprocess.run([sys.executable, "-I", str(q), str(ROOT)], capture_output=True, text=True); ok = r.returncode == 1; miss += [] if ok else [k]
    print("잡힘" if ok else "놓침", "·", k, "· rc", r.returncode, "·", r.stdout.strip().split("\n")[-1])
print("놓친 것", miss); sys.exit(bool(miss))
