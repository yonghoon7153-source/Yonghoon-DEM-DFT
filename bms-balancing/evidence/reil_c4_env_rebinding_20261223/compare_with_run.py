"""재결속 직전의 게이트 보고서 (01_gate.json) 를 재구축 실행 때의 게이트 보고서 (09d_env_gate.json) 와 칸마다 맞춰 본다. 읽기만.
usage: python3 -I compare_with_run.py <저장소 폴더>   — 대상별 결과가 하나라도 다르면 rc 1. 시각 · 부팅 · 커널 · 걸린 시간은 다른 값으로 적기만 한다."""
import json, sys
from pathlib import Path
E = Path(sys.argv[1]) / "bms-balancing/evidence"
now, run = (json.loads((E / p).read_text(encoding="utf-8")) for p in ("reil_c4_env_rebinding_20261223/01_gate.json", "reil_c4_env_rebuild_20261215/09d_env_gate.json"))
def flat(x, pre=""):
    if isinstance(x, dict) and x: return {k: v for a, b in x.items() for k, v in flat(b, f"{pre}.{a}" if pre else a).items()}
    return {pre: x}
a, b = flat(run), flat(now); diff = sorted(k for k in a.keys() | b.keys() if a.get(k, "(없음)") != b.get(k, "(없음)"))
print("칸", len(a), "/", len(b), "· 다른 칸", len(diff))
for k in diff: print("  ", k, "| 실행 때", a.get(k, "(없음)"), "| 지금", b.get(k, "(없음)"))
bad = [k for k in diff if k.startswith("checks.")]; oks = {k: (v["ok"], v["n_problems"]) for k, v in now["checks"].items()}
print("대상", oks); print("ok", now["ok"], "· 대상별 결과가 다른 칸", bad)
sys.exit(0 if now["ok"] is True and not bad and all(v == (True, 0) for v in oks.values()) and len(oks) == 8 else 1)
