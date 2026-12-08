"""RUN-N1 — util 184/185 의 빈 조각 조건 (m·q_max − d ≤ ~0 ⇔ d/m ≥ q_max) 을 C4-A 기록으로 대조. 커밋된 STORE_A 만 읽음 · util · 자료 실행 0."""
import json, re
from collections import Counter
from pathlib import Path
B = Path("/home/user/Yonghoon-DEM-DFT/bms-balancing")
pa = json.loads((B / "evidence/reil_c4a_20261208/run/STORE_A.json").read_bytes())["phase_a"]
def line_of(r):
    tb = (r.get("error") or {}).get("traceback") or []
    m = [int(f.split(":")[1]) for f in tb if isinstance(f, str) and f.startswith("util_LFP.py:")]
    return m[-1] if m else None
ok_first, e1, en = [], {184: [], 185: []}, {184: [], 185: []}
lines = Counter()
for unit, rs in pa.items():
    for r in rs:
        if r.get("state") != "COMPLETED":
            continue
        x0 = [float(v) for v in r["x0"]]
        rP, rN = x0[2] / x0[0], x0[3] / x0[1]
        if r.get("termination") == "solver_error":
            ln = line_of(r)
            lines[ln] += 1
            x = r.get("x")
            xr = None
            if isinstance(x, list) and len(x) == 4:
                xf = [float(v) for v in x]
                xr = (xf[2] / xf[0], xf[3] / xf[1])
            if r.get("n_eval") == 1:
                e1[ln].append((rP, rN, unit))
            else:
                en[ln].append((rP, rN, xr, unit))
        else:
            ok_first.append((rP, rN, unit))
        if r.get("termination") == "solver_error" and r.get("n_eval", 0) > 1:
            ok_first.append((rP, rN, unit))   # x0 은 통과 (첫 평가 성공)
print("error lines:", dict(lines))
print("rows with first eval OK:", len(ok_first), "· n_eval=1 errors:", {k: len(v) for k, v in e1.items()}, "· later errors:", {k: len(v) for k, v in en.items()})
mxP = max(a[0] for a in ok_first); mxN = max(a[1] for a in ok_first)
print(f"first-eval OK  : max d_P/m_P = {mxP:.6f} · max d_N/m_N = {mxN:.6f}")
if e1[184]:
    print(f"n_eval=1 @184 : min d_P/m_P = {min(a[0] for a in e1[184]):.6f}")
if e1[185]:
    print(f"n_eval=1 @185 : min d_N/m_N = {min(a[1] for a in e1[185]):.6f} · max d_P/m_P = {max(a[0] for a in e1[185]):.6f}")
for ln in (184, 185):
    xs = [a[2] for a in en[ln] if a[2] is not None]
    if xs:
        k = 0 if ln == 184 else 1
        print(f"later errors @{ln}: recorded x present {len(xs)}/{len(en[ln])} · min ratio at recorded x = {min(v[k] for v in xs):.6f} · max = {max(v[k] for v in xs):.6f}")
reg = Counter(u.split('|')[0] + '|' + u.split('|')[1] for _, _, u in ok_first)
print("first-eval OK rows by objective|region:", dict(sorted(reg.items())))
