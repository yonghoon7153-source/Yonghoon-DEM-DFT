"""주 세션 — 변이 증명 세 조각 (mutation_proof_r3_{1,2,3}_summary.json) 을 합쳐 README §6-2 · 요청서 §C · 원장 §190 의 수를 낸다 (읽기만).

  /usr/bin/python3.11 -I aggregate_mutation_r3.py <시험 폴더>
"""
import hashlib
import json
import sys
from pathlib import Path

D = Path(sys.argv[1])
print(f"aggregate_mutation_r3.py sha256 {hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}")
rows, tot = [], {"mut": 0, "caught": 0, "exp": 0, "fail": 0, "unr": 0, "other": 0, "extra_mut": 0, "extra_cases": 0,
                  "extra_nonfail": 0, "ctrl_ok": 0, "markers": 0, "stderr": 0, "errors": 0}
names = []
for n in (1, 2, 3):
    p = D / f"mutation_proof_r3_{n}_summary.json"
    if not p.is_file():
        print(f"조각 {n}: 요약 없음")
        continue
    raw = p.read_bytes()
    print(f"입력 {p.name}: {len(raw)} B · sha256 {hashlib.sha256(raw).hexdigest()}")
    d = json.loads(raw.decode("utf-8"))
    res = d["results"]
    ctrl = [x for x in res if x.get("control")]
    muts = [x for x in res if not x.get("control")]
    c = {"mut": len(muts), "caught": sum(1 for x in muts if x.get("ok")), "exp": 0, "fail": 0, "unr": 0, "other": 0,
         "extra_mut": 0, "extra_cases": 0, "extra_nonfail": 0}
    for x in muts:
        names.append(x["name"].split()[0])
        c["exp"] += len(x.get("expected", {}))
        c["fail"] += len(x.get("expected_fail_executed", []))
        c["unr"] += len(x.get("expected_unreached", []))
        c["other"] += len(x.get("expected_still_pass", [])) + len(x.get("expected_missing", []))
        ex = x.get("extra", [])
        if ex:
            c["extra_mut"] += 1
            c["extra_cases"] += len(ex)
        tot["markers"] += len(x.get("markers_before", [])) + len(x.get("markers_after", []))
        tot["stderr"] += x.get("stderr_bytes", 0)
        tot["errors"] += len(x.get("errors", []))
        unr_all = x.get("counts", {}).get("UNREACHED", 0)          # 덤까지 포함한 UNREACHED — 기대 몫을 빼면 덤의 UNREACHED
        c["extra_nonfail"] += unr_all - len(x.get("expected_unreached", []))
    ok_ctrl = len(ctrl) == 1 and ctrl[0]["ok"] and ctrl[0]["counts"] == {"PASS": 150, "FAIL": 0, "UNREACHED": 0}
    for x in ctrl:
        tot["markers"] += len(x.get("markers_before", [])) + len(x.get("markers_after", []))
        tot["stderr"] += x.get("stderr_bytes", 0)
        tot["errors"] += len(x.get("errors", []))
    rows.append((n, c, ctrl[0]["last"] if ctrl else None, ctrl[0]["elapsed_s"] if ctrl else None, ok_ctrl, d.get("quick")))
    for k in c:
        tot[k] += c[k]
    tot["ctrl_ok"] += int(ok_ctrl)
for n, c, last, el, ok, quick in rows:
    print(f"조각 {n}: 변이 {c['mut']} · 잡힘 {c['caught']} · 기대 {c['exp']} = 실행된 FAIL {c['fail']} + UNREACHED {c['unr']} (+ 그 밖 {c['other']}) · "
          f"덤 변이 {c['extra_mut']} (사례 {c['extra_cases']} · 그중 UNREACHED {c['extra_nonfail']}) · 대조군 ok={ok} ({last} · {el} s) · quick={quick}")
print(f"합: 변이 {tot['mut']} · 잡힘 {tot['caught']} · 기대 {tot['exp']} = 실행된 FAIL {tot['fail']} + UNREACHED {tot['unr']} (+ 그 밖 {tot['other']}) · "
      f"덤 변이 {tot['extra_mut']} (사례 {tot['extra_cases']} · 그중 UNREACHED {tot['extra_nonfail']}) · 대조군 {tot['ctrl_ok']} / {len(rows)} · 표지 {tot['markers']} · stderr {tot['stderr']} B · 예외 {tot['errors']}")
print(f"변이 이름 {len(names)} · 겹침 {len(names) - len(set(names))}")
