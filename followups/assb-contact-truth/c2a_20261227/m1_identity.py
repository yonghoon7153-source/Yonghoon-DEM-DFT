"""M1 (순수 면적 손실 · 용량은 면적의 0.5 제곱으로만) 이 반반 손실 (s 0.5) 과 같은 입력인지, 푼 해도 같은지 본다 (사후 · 판정 아님 · 새 해 0).

왜 보나: 이 모형에서 면적은 (교환전류 배율 · 용량 배율) 두 자리로만 들어간다 (c2_knobs.knobs_uw). 그래서 적합이 재는 것은 그 두 배율이고, 그것을 '면적' 과 'j₀' 로 옮기는 것은
용량이 면적에 비례한다는 가정 (R5) 이다. 가정이 절반만 맞으면 (M1) 순수 면적 손실의 입력이 반반 손실의 입력과 같아진다 — 같으면 어떤 관측으로도 못 가른다.
사용: python -B m1_identity.py [--out <묶음 폴더>] [--tables <폴더>]   (--out 을 빼면 입력만 견준다)"""
import argparse, json, os, sys
from pathlib import Path

import numpy as np

sys.path.insert(0, os.environ["C2A"])
import c2_knobs as K                                                                                  # noqa: E402
import c2a_nodes as N                                                                                 # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--out")
ap.add_argument("--tables")
A = ap.parse_args()
R, rows = N.cg.reg(N.SPK), []
for sh, wa in K.GROUPS:
    base = K.tr.base_inputs(shape=sh, Wa=wa, x_mid=R["x_mid"])
    a, b, area = K.mis_inputs("M1", base=base), K.knobs_uw(*K.truth_uw("s0.5"), base=base), K.knobs_uw(*K.truth_uw("s1"), base=base)
    r = {"cell": f"{sh}_Wa{wa:g}", "입력_다른_열쇠": sorted(k for k in a.keys() | b.keys() if a.get(k) != b.get(k)), "k0_배율": a["k0"] / base["k0"], "c_dl_배율": a["c_dl"] / base["c_dl"],
         "순수면적과_다른_열쇠": sorted(k for k in a.keys() | area.keys() if a.get(k) != area.get(k))}
    if A.out:
        v = [np.load(Path(A.out) / p)["V"] for p in (f"mis/M1_{sh}_Wa{wa:g}.npz", f"nodes/{sh}_Wa{wa:g}_u-0.5000_w-1.0000.npz", f"nodes/{sh}_Wa{wa:g}_u-1.0000_w-1.0000.npz")]
        r["M1_반반_전압차_최대_V"], r["M1_순수면적_전압차_최대_V"] = float(np.abs(v[0] - v[1]).max()), float(np.abs(v[0] - v[2]).max())
    rows.append(r)
if A.tables:
    (Path(A.tables) / "m1_identity.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
for r in rows:
    print(json.dumps(r, ensure_ascii=False))
same = all(not r["입력_다른_열쇠"] for r in rows)
print("M1 과 반반 손실: 입력 " + ("같음" if same else "다름") + (" · 푼 전압의 차 최대 " + f"{max(r['M1_반반_전압차_최대_V'] for r in rows):.3g} V" if A.out else ""))
sys.exit(0 if same else 1)
