import json, os, re, shutil, sys, time
from pathlib import Path
R = Path("out/runs"); f = R / "q_hold2.json"; q = json.loads(f.read_text()); b = json.loads((R / (q["spec"]["of"] + ".json")).read_text())
print("까닭:", q.get("why", "")[-160:]); print("자리 - 앞 런:", b["room"], "/ 유지 두 배:", q["room"])
m = re.search(r"STATE_WITH_MORE_COLOURS: \[(\d+)\], now \[(\d+)\]", q.get("why", "")); n = int(m.group(1)) if m else 0
if n and q["room"].get("colours", 0) >= n:
    print("✅ 자리는 이미 고쳐져 있음"); sys.exit(0)
if not (q["status"] == "CRASHED" and q["failed"] == 0 and n > int(m.group(2) if m else 0) and b["room"].get("colours") == n):
    print("⛔ 짐작한 까닭이 아님 - 아무것도 바꾸지 않음.  이 화면을 세션에 붙여 주세요"); sys.exit(1)
keep = Path("out/by_hand"); keep.mkdir(exist_ok=True); shutil.copy2(f, keep / "q_hold2.before.json")
q["room"] = dict(q["room"], **b["room"]); t = Path(str(f) + ".tmp"); t.write_text(json.dumps(q, indent=1, ensure_ascii=False) + "\n"); os.replace(t, f)
(keep / "q_hold2.txt").write_text(time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()) + f" room of {q['spec']['of']} given to q_hold2: {b['room']} (state with {n} colours, the plan has {m.group(2)}); plan, code and spec untouched\n")
print("✅ 앞 런과 같은 자리를 적음:", q["room"])
