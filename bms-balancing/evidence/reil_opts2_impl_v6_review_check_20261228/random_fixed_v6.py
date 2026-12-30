"""고침을 모두 넣은 모형으로, 요청서 v6 의 무작위 실행 (`random_runs_v6.py`) 을 그대로 다시 돌린다 — 정상 실행을 잘못 거부하는 것이 생기는가 · 변조와 섞은 기록을 여전히 알아채는가.
쓰는 법: python3 -I -B random_fixed_v6.py [실행 수 — 없으면 600]   (작업자 넷 · 600 이면 몇 분)"""
import gc
import importlib.util
import sys
import types
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fixes_v6 as X                                       # noqa: E402
from harness_v6 import TOOLS, model_with                   # noqa: E402

EDITS = X.B1 + X.B2 + X.NAN + X.IF1 + X.ONE_PLACE + X.LOST_ROW + X.MADE
sys.modules["judge_model_v6"] = model_with(*{e[0]: e for e in EDITS}.values())      # 사실 표와 칸 표의 모듈도 이것을 쓴다
for name in ("field_table_v6", "facts_v6"):
    sys.modules.pop(name, None)


def load(name, *edits):
    text = (TOOLS / f"{name}.py").read_text(encoding="utf-8")
    for old, new in edits:
        assert text.count(old) == 1, (text.count(old), old)
        text = text.replace(old, new)
    m = sys.modules[name] = types.ModuleType(name)
    m.__file__ = str(TOOLS / f"{name}.py")
    exec(compile(text, name, "exec"), m.__dict__)
    return m


load("field_table_v6")
load("facts_v6")
R = load("random_runs_v6", ('J = load("judge_model_v6")\nF = load("facts_v6")\n', 'J, F = sys.modules["judge_model_v6"], sys.modules["facts_v6"]\n'))

if __name__ == "__main__":
    gc.disable()
    sys.argv = ["random_runs_v6.py", *(sys.argv[1:2] or ["600"])]
    R.main()
