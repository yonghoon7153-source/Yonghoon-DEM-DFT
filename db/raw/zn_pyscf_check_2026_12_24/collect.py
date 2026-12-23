#!/usr/bin/env python3
"""collect.py — 이 폴더의 PySCF 출력 줄 (PySCF − ORCA · mEh) 과 저장소의 ORCA 출력으로 반응 에너지를 다시 셈해 summary.json 을 쓴다.
  python3 collect.py          # summary.json 과 표를 쓴다"""
import json, os, re
H = os.path.dirname(os.path.abspath(__file__)); RAW = os.path.join(H, "..", "zn_binder_cluster_2026_12_23", "hit2_1223_190905"); EV = 27.211386245988


def orca(job):
    t = open(os.path.join(RAW, job, job + ".out"), encoding="utf-8", errors="replace").read()
    assert "****ORCA TERMINATED NORMALLY****" in t, job
    return float(re.findall(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", t)[-1])


def rows(name):
    """→ {종: PySCF − ORCA (Eh)} · 수렴 안 한 줄이 있으면 멈춘다."""
    out = {}
    for l in open(os.path.join(H, name), encoding="utf-8"):
        m = re.match(r"(\S+)\s.*conv (\w+).*PySCF-ORCA ([+-]\d+\.\d+) mEh", l)
        if m:
            assert m[2] == "True", l
            out[m[1], (re.search(r"rZn (\d\.\d+)", l) or [None, None])[1]] = float(m[3]) / 1000
    return out


def reaction(plus, minus, diff):
    """diff(종) = 그 종의 PySCF − ORCA (Eh) → (ORCA, PySCF) 의 ΔE (eV)"""
    o = EV * (sum(map(orca, plus)) - sum(map(orca, minus)))
    return {"ORCA": round(o, 4), "PySCF": round(o + EV * (sum(map(diff, plus)) - sum(map(diff, minus))), 4)}


a, b, c = rows("r2scan3c_gas_and_smd_zn139.txt"), rows("r2scan3c_smd_zn210.txt"), rows("r2scan3c_smd_zn139.txt")
assert abs(a["zn_w5_r2_smd", None] - c["zn_w5_r2_smd", "1.39"]) < 1e-6          # 반지름을 안 정한 줄 = PySCF 기본값 1.39 Å
w = lambda env: ([f"zn_w5_r2_{env}", f"h2o_r2_{env}"], [f"zn_w6_r2_{env}"])
S = {"첫_물_떼기_eV (r2SCAN-3c · ORCA 의 끝 구조)": {
        "gas": reaction(*w("gas"), lambda j: a[j, None]),
        "smd_rZn_2.10": reaction(*w("smd"), lambda j: b.get((j, "2.10"), a.get((j, None)))),
        "smd_rZn_1.39": reaction(*w("smd"), lambda j: c.get((j, "1.39"), a.get((j, None))))}}
f = os.path.join(H, "b3lyp_exchange.txt")
if os.path.isfile(f):
    d = rows("b3lyp_exchange.txt")
    x = (["zn_w5_pr_mono_b3g_smd", "h2o_b3g_smd"], ["zn_w6_b3g_smd", "propionate_b3g_smd"])
    S["프로판산_교환_eV (B3LYP/def2-TZVPP · ORCA 의 끝 구조)"] = {f"smd_rZn_{r}": reaction(*x, lambda j: d.get((j, r), d.get((j, "2.10")))) for r in ("2.10", "1.39")}
t = open(os.path.join(H, "i3_contact.txt"), encoding="utf-8").read()
S["I3_접촉_eV (r2SCAN-3c · SMD · 프로판산 이온 옆 I3- · xTB 자리 기준)"] = {m[1]: float(m[2]) for m in re.finditer(r"H\.\.\.I (\d\.\d+) A .*E\(xTB pose\) ([+-]\d+\.\d+) eV", t)}
for v in S.values():
    if "smd_rZn_1.39" in v:
        v["smd_rZn_1.39"].pop("ORCA")                                        # ORCA 는 2.10 Å 로만 셈했다
json.dump(S, open(os.path.join(H, "summary.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(S, ensure_ascii=False, indent=1))
