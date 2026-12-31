#!/usr/bin/env python3
"""Deep verification of every numeric/contextual claim in sib_reduction_order_estimand_2026_12_30.json against litdb/papers/*.md."""
import os as _os
_REPO_ROOT = _os.environ.get("REPO_ROOT", ".")
_BASE_DIR = _os.environ.get("BASE_DIR", _REPO_ROOT)
_OUT_DIR = _os.environ.get("OUT_DIR", ".")
_WORK_DIR = _os.environ.get("WORK_DIR", _OUT_DIR)
import json, re
from pathlib import Path

BASE = Path(_REPO_ROOT)
LIT = BASE / "litdb/papers"
est = json.loads((BASE / "db/properties/sib_reduction_order_estimand_2026_12_30.json").read_text(encoding="utf-8"))

def grep_file(slug, pats):
    p = LIT / f"{slug}.md"
    if not p.exists():
        print(f"  [MISSING] {slug}.md")
        return
    lines = p.read_text(encoding="utf-8").splitlines()
    print(f"\n=== {slug}.md ({len(lines)} lines) ===")
    for pat in pats:
        hits = [(i+1, ln) for i, ln in enumerate(lines) if re.search(pat, ln, re.I)]
        print(f"  Pattern {pat!r}: {len(hits)} hits")
        for n, ln in hits[:4]:
            print(f"    L{n}: {ln[:160]}")

# Check specific numbers claimed in estimand:
# 1. debnath2023: "Li+ 곁 EC 여섯 단계의 평균 절대 차 (CCSD(T) 기준) M06-2X-D3 1.48 · wB97X-V 1.88 kcal/mol. PBE 는 장벽을 10 낮게 본다."
#    Also: "분자끼리 뺀 뒤 0.03 - 0.05 V"
grep_file("debnath2023_ccsdt_li_ec_decomposition_reaction_energy_functional_benchmark", [
    r"1\.48", r"1\.88", r"PBE.*10|장벽.*10", r"0\.03|0\.05", r"4\.65", r"여섯|일곱|단계"
])

# 2. liu2020 & kumar2016: "기체 덩어리에서는 넷째 EC 가 붙는다 (-5.40) 는 논문과 안 붙는다 (+10.23 kcal/mol)"
grep_file("liu2020_na_solvation_carbonate_ether_solvents_dft", [r"5\.40|10\.23|넷째|배위수|3\.5|5\.3"])
grep_file("kumar2016_ec_vc_fec_reduction_na_ion_sei_dft", [r"5\.40|10\.23|52\.65|51\.61|55\.96|58\.47|0\.30|82\.24|여덟"])

# 3. zhang2022: "M06-2X 의 FEC -0.12 · MFDMC -0.23 · DFDMC +0.14 · TFDMC +0.36 V (Li/Li+ · 1.46 V · SMD 아세톤 · SI 표 S9)"
grep_file("zhang2022_redox20_li_battery_solvent_redox_potential_functional_benchmark", [
    r"−0\.12|-0\.12", r"−0\.23|-0\.23", r"0\.14", r"0\.36", r"1\.46", r"ωB97X-V|wB97X-V|ωB97X-D"
])

# 4. delp2016: "1.61", "1.7 V", "1.4", "0.7", "VC", "EC", "뒤집"
grep_file("delp2016_reduction_oxidation_stability_electrolytes_additives_cv_qc", [
    r"1\.61", r"2\.1|2\.2", r"1\.4", r"0\.23|0\.80", r"λ|2\.3|2\.7", r"PF₅|물"
])

# 5. wu2023: "PF6- -0.65", "LiPF6", "1.08", "1.83", "FEC", "1.34"
grep_file("wu2023_edl_multicomponent_electrolyte_reduction_sei_li", [
    r"0\.65", r"1\.08", r"1\.83", r"1\.34|1\.38|1\.49", r"결합.*끊"
])

# 6. okuno2016: "1.8", "7.7", "5.9", "1.74", "늘 먼저"
grep_file("okuno2016_fec_reductive_decomposition_lif_glue_dft", [
    r"1\.8", r"7\.7", r"5\.9", r"1\.74|1\.75", r"always|늘 먼저"
])

# 7. liu2017: "VC > PC > EC", "7.99", "9.71", "15.65", "스핀"
grep_file("liu2017_ec_pc_vc_es_ps_fec_reduction_na_dft", [
    r"VC > PC > EC|VC.*PC.*EC", r"7\.99|9\.71|15\.65", r"스핀|Na⁰|상태 A"
])

# 8. eilmes2022: "1.58", "1.60", "1.90", "0.02"
grep_file("eilmes2022_explicit_hybrid_solvent_ec_reduction_potential", [
    r"1\.58|1\.60", r"1\.90", r"Na⁺|Na\+", r"스핀|LUMO"
])

# 9. hankins2026: "5.26", "14.26", "15.1", "0.36", "0.46", "76%"
grep_file("hankins2026_edl_autocatalytic_naf_napf6_reduction_kmc", [
    r"5\.26", r"14\.26|15\.1", r"−0\.36|-0\.36|−0\.46|-0\.46", r"76%|NaF"
])

# 10. peljo2018: "2.64", "10.51", "7.87"
grep_file("peljo2018_homo_lumo_misconception_electrolyte_redox_window", [
    r"10\.51|7\.87|2\.64"
])
