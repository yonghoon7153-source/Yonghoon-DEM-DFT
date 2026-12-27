"""왜 갈리는가를 보는 손 어림 `[해석 · 사후 · 판정 아님]`: 단순 RC 하나로 두 순수 가설 사이의 잡음 없는 거리 z 를 어림해 C1a 가 기록한 z (ΔR0 없음 · 반응 저항 2 배) 와 견준다.
전제: 면적이 반이면 저항 두 배 · 용량 반이라 시정수 τ 가 그대로, 교환전류가 반이면 저항만 두 배라 τ 가 두 배. 이 전제는 전압이 전류에 비례하는 작은 진폭에서만 선다 — 그래서 C1 이 맞춘 τ 와 저항의 비를 같이 적는다.
큰 진폭 (Tafel) 에서는 전류를 조금 바꿀 때의 저항이 전류로만 정해져서 (면적 손실이면 τ 반 · 교환전류 손실이면 τ 그대로) 전제가 깨진다. 두 손실의 τ 가 두 배 다르다는 것만 같다.
차이 = I·R·(e^(−t/τ₁) − e^(−t/τ₂)) 를 펄스와 휴지에서 더한다 ('비' = 맞춘 τ 로 더한 것 ÷ 기록). 전제가 서고 Δt ≪ τ 이면 z ≈ (I·R / σ_V)·√(τ / 3Δt) (닫힌 꼴 · R = 두 배가 된 저항 · τ = 신품 시정수). 입력은 C1 6 차의 표뿐이다 (새 계산 0).
진단 전용 · 인용 금지. 사용: python -B rc_estimate.py --tables <표 폴더>"""
import argparse
import csv
import json
from pathlib import Path

import numpy as np

C1 = Path(__file__).resolve().parent.parent / "c1_20261124"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tables", required=True)
    a = ap.parse_args()
    rd = lambda n: list(csv.DictReader(open(C1 / "run6_tables" / n, encoding="utf-8")))          # noqa: E731
    S = {(r["cell"], r["f"]): r for r in rd("c1a_signature.csv")}
    I = json.loads((C1 / "spikes6" / "s6_registered.json").read_text(encoding="utf-8"))["pulse_I_A"]
    rows = []
    for r in rd("c1a_verdicts.csv"):
        if r["f"] != "0.5" or r["dR0"] != "none":
            continue
        h, new, amp = S[(r["cell"], "0.5")], S[(r["cell"], "1")], r["cell"].split("|")[-1]
        dt, sg = float(r["dt_s"]), float(r["sigma_V"])
        R, t1, t2, t0 = float(h["K_Rp"]), float(h["A_tau"]), float(h["K_tau"]), float(new["A_tau"])
        ok = R > 0 and float(h["A_Rp"]) > 0 and t2 < 1.0                                            # RC 꼴 맞춤이 된 칸만 (저항이 음수이거나 시정수가 1 s 를 넘으면 맞춤 실패)
        t = np.arange(1, int(round(10 / dt)) + 1) * dt
        z = abs(I[amp]) * R / sg * np.sqrt(2 * np.sum((np.exp(-t / t1) - np.exp(-t / t2)) ** 2)) if ok else float("nan")
        rows.append({"cell": r["cell"], "amp": amp[:3], "dt": dt, "sigma": sg, "z_C1a": float(r["z"]), "z_어림": float(z), "비": float(z) / float(r["z"]), "z_닫힌꼴": float(abs(I[amp]) * R / sg * np.sqrt(t0 / (3 * dt))) if ok else float("nan"),
                     "tau_신품_ms": 1e3 * t0, "tau_면적_ms": 1e3 * t1, "tau_j0_ms": 1e3 * t2, "R_ohm": R, "저항비_면적": float(h["A_Rp_ratio"]), "저항비_j0": R / float(new["K_Rp"]), "RC_맞춤": ok})
    T = Path(a.tables)
    with open(T / "rc_estimate.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, list(rows[0]))
        w.writeheader()
        w.writerows({k: f"{v:.6g}" if isinstance(v, float) else v for k, v in r.items()} for r in rows)
    out = []
    for amp in ("lin", "taf"):
        for dt in (1e-4, 1e-3, 1e-2, 0.1):
            x = [r for r in rows if r["amp"] == amp and r["dt"] == dt and r["sigma"] == 1e-3]
            q = np.array([r["비"] for r in x if r["RC_맞춤"]])
            c = np.array([r["z_닫힌꼴"] / r["z_C1a"] for r in x if r["RC_맞춤"]])
            out.append({"amp": amp, "dt": dt, "n": len(x), "n_맞춤": int(q.size), "비_min": q.min(), "비_median": float(np.median(q)), "비_max": q.max(), "닫힌꼴_min": c.min(), "닫힌꼴_median": float(np.median(c)), "닫힌꼴_max": c.max()})
            print(amp, f"Δt {dt:g} s", f"맞춘 칸 {q.size}/{len(x)}", "어림 ÷ 기록", np.round([q.min(), np.median(q), q.max()], 2), "닫힌 꼴 ÷ 기록", np.round([c.min(), np.median(c), c.max()], 2))
    g = [r for r in rows if r["dt"] == 1e-4 and r["sigma"] == 1e-3 and r["RC_맞춤"]]
    for amp in ("lin", "taf"):
        x = [r for r in g if r["amp"] == amp]
        v = [r["tau_신품_ms"] for r in x]
        q = {k: [min(z), max(z)] for k, z in (("면적 손실 ÷ 신품", [r["tau_면적_ms"] / r["tau_신품_ms"] for r in x]), ("j0 손실 ÷ 신품", [r["tau_j0_ms"] / r["tau_신품_ms"] for r in x]), ("j0 손실 ÷ 면적 손실", [r["tau_j0_ms"] / r["tau_면적_ms"] for r in x]))}
        print(amp, "시정수의 비", {k: [round(z, 2) for z in w] for k, w in q.items()})
        print(amp, "신품 시정수 [ms]", round(min(v), 1), "–", round(max(v), 1))
        rr = [min(min(r["저항비_면적"], r["저항비_j0"]) for r in x), max(max(r["저항비_면적"], r["저항비_j0"]) for r in x)]
        print(amp, "맞춘 저항 ÷ 신품 (두 손실)", np.round(rr, 2))
        out.append({"amp": amp, "tau_ms": [min(v), max(v)], "tau_비": q, "저항_비": rr})
    (T / "rc_estimate.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=float) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
