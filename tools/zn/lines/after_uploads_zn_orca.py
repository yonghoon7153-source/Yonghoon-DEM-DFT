"""zn_orca.py 고침: 직선 분자 (I₂ · I₃⁻) 는 ORCA 가 대칭수 표를 안 찍는다 → 대칭수 줄로 T·S(rot) 를 sn = 1 로 옮긴다.
쓰는 법: python3 i2fix.py <zn_orca.py 경로>  — hit2 결과가 저장소에 올라온 뒤에만 저장소 파일에 돌린다 (그 전에는 봉인 핀)."""
import sys
p=sys.argv[1]; s=open(p,encoding='utf-8').read()
subs=[
('''    r["srot1"] = float(x[-1]) if x else None
''','''    r["srot1"] = float(x[-1]) if x else None
    r["linear"] = "The molecule is recognized as being linear" in text
    x = re.findall(r"Symmetry Number:\\s*(\\d+)", text)
    r["sn"] = int(x[-1]) if x else None
    if r["srot1"] is None and r["linear"] and r["sn"] and r["srot"] is not None and r["T"]:
        r["srot1"] = r["srot"] + KB_EH * r["T"] * math.log(r["sn"])     # 직선 분자에는 대칭수 표가 없다 — T·S(rot) 의 차는 kT ln σ
'''),
('''NUM = r"(-?\\d+\\.\\d+)"
''','''NUM = r"(-?\\d+\\.\\d+)"
KB_EH = 3.166811563e-6      # 볼츠만 상수 (Eh/K · CODATA 2018)
'''),
('''        dG = rxn(rows, ["zn_w6_r2_smd"], ["zn_w5_r2_smd", "h2o_r2_smd"], "G")
''','''        lin = ("THERMOCHEMISTRY AT 298.15K\\n%sPoint Group:  D(inf)h, %s\\nRotational entropy                ...      0.00846649 Eh      5.31 kcal/mol\\n")
        yes, sym = "The molecule is recognized as being linear\\n", "Symmetry Number:   2"
        q = parse_out(lin % (yes, sym))
        chk(abs(q["srot1"] - q["srot"] - 0.00065446) < 1e-8, "양성: 직선 분자 (I₂) 는 대칭수 줄로 옮긴다 (물의 표가 준 차와 같은 kT ln 2)")
        chk(parse_out(lin % ("", sym))["srot1"] is None and parse_out(lin % (yes, ""))["srot1"] is None, "⛔음성: 직선 분자라는 줄이나 대칭수가 없으면 지어내지 않는다")
        dG = rxn(rows, ["zn_w6_r2_smd"], ["zn_w5_r2_smd", "h2o_r2_smd"], "G")
'''),
]
for a,b in subs:
    assert s.count(a)==1,(s.count(a),a[:60]); s=s.replace(a,b)
open(p,'w',encoding='utf-8').write(s); print('ok')
