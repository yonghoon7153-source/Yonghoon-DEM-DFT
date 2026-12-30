"""고친 확인 둘 (표 3 · 4) 이 견준 기록에서 실제로 쓰였는가 — '정상을 거부한 것 0' 이 무엇의 근거가 되는지 가리려고 센다.
쓰는 법: python3 -I -B touched_v6.py random <처음 번호> <끝 번호>  |  normals <몇째 조각> <조각의 수>   (한 프로세스)
  random 요청서 v6 의 무작위 실행 가운데 그 번호들 (정상 · 변조 · 섞은 것을 모두 판정하는 동안) · normals 등록한 정상 기록"""
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
WHAT, A, B = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
if WHAT == "random":
    import random_fixed_v6 as Z
    M = sys.modules["judge_model_v6"]
else:
    import fixes_v6 as X
    from harness_v6 import model_with
    M = model_with(*{e[0]: e for e in X.B1 + X.B2 + X.NAN + X.IF1 + X.ONE_PLACE + X.LOST_ROW + X.MADE}.values())

C, WHERE, now, seen_ok, asked = Counter(), Counter(), [None], M.returned_ok, M.asked
ROW3, OUT, ROW4 = "표 3 의 확인이 본 행", "간격을 어긴 채 돌려받은 행", "표 4 의 고침이 닿는 행 (뒤에 얻었을 수 있고, 아홉의 한 점과 두 좌표가 같고, 그 z 가 하나뿐)"
C.update({ROW3: 0, OUT: 0, ROW4: 0})


def returned_ok(r, box):
    C[ROW3] += 1
    return seen_ok(r, box)


def asked_too(which, r, nine, known=(), more=None):
    if more is None and r["region"] != "A2" and M.over_by(r) > 2 * M.KEPT:
        C[OUT] += 1
        if r["nfev"] > len(nine) and any(q[3] and q[0][2:] == r["x"][2:] for q in nine):
            C[ROW4] += 1
            WHERE[now[0]] += 1
    return asked(which, r, nine, known, more)


M.returned_ok, M.asked = returned_ok, asked_too
if WHAT == "random":
    for seed in range(A, B):
        now[0] = seed
        Z.R.one(seed)
else:
    for k in sorted(M.NORMAL)[A::B]:
        now[0] = k
        M.judge(M.NORMAL[k](), M.WHOLE[k])
print(" · ".join(f"{k} {v:,}" for k, v in C.items()) + (" · 어디 " + ", ".join(f"{k} {v}" for k, v in WHERE.items()) if WHERE else ""))
