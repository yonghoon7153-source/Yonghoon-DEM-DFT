import json, re
from pathlib import Path

ROOT = Path('/tmp/gw_review_cd0a03148')
card = json.loads((ROOT / 'db/properties/space_htcs_estimand_2026_12_22.json').read_text())
ctrls = card['machine (도구가 읽는 칸)']['controls']

def extract_block(fn, checks):
    lines = (ROOT / 'litdb/papers' / fn).read_text(encoding='utf-8').splitlines()
    out = []
    for label, pat in checks:
        rx = re.compile(pat, re.I)
        hits = [(i+1, l.strip()) for i, l in enumerate(lines) if rx.search(l)]
        out.append((label, hits[:6]))
    return out

specs = [
    ("Ag1", "choi2025_silver_exsolution_argyrodite_anode_free.md", [
        ("synthesis", r"합성|볼밀|550|석영관|전구체"),
        ("xrd_purity", r"불순물 없는|Rietveld|9\.845|Ag₂S|점유율"),
        ("critique", r"⚠|🔴|못 가른다|Ag 자리는")
    ]),
    ("Mg2", "muy2025_li7ps6_dopant_engineering_conductivity.md", [
        ("synthesis", r"합성|볼밀|°C|550|500|450|열처리|소성|quench|어닐|실제로 합성|MgCl|MgS"),
        ("xrd_purity", r"phase-pure|MgS|0\.125|0\.25|XRD|단상"),
        ("dft_compare", r"Mg_Li|Zn_Li|Ca_Li|Ge_P|Al³⁺|결함 농도")
    ]),
    ("Si4", "jung2026_sio2_cosubstitution_mechanical_argyrodite.md", [
        ("synthesis", r"합성|볼밀|°C|550|500|450|열처리|소성|SiO₂|전구체"),
        ("xrd_purity", r"상순수|Li₃PO₄|0\.2|0\.3|고용한계"),
        ("critique", r"⚠|🔴|Rietveld|격자")
    ]),
    ("Zn2", "jang2023_zno_cosubstitution_argyrodite.md", [
        ("synthesis", r"합성|볼밀|°C|550|500|450|열처리|소성|ZnO|전구체"),
        ("xrd_purity", r"0\.075|불순물|LiCl|XRD|단상|2차상|ZnS"),
        ("critique", r"⚠|🔴|추론이지|격자상수")
    ]),
    ("Y3", "wang2025_electronic_localization_yo_argyrodite.md", [
        ("synthesis", r"합성|볼밀|°C|550|500|Y₂O₃"),
        ("xrd_purity", r"0\.08|LiYS₂|고용한계|단상"),
        ("critique", r"격자 \"팽창\"|0\.0006|근거가 없다|점유")
    ]),
    ("La3", "yang2025_lao_dualdoping_argyrodite_lacl3.md", [
        ("synthesis", r"합성|볼밀|°C|550|500|La₂O₃|전구체|열처리"),
        ("xrd_purity", r"불순물 피크|0\.05|0\.04|0\.10|단상|고용"),
        ("critique", r"⚠|🔴|Cl-rich|Li₅\.₅")
    ]),
    ("Nd3", "xu2026_ndo_codoping_argyrodite.md", [
        ("synthesis", r"합성|볼밀|°C|550|500|Nd₂O₃|전구체|열처리"),
        ("xrd_purity", r"0\.05부터|0\.025|LiCl|불순물|단상|고용|XRD"),
        ("critique", r"⚠|🔴|점유율|Li₅\.₃")
    ]),
    ("In3", "li2024_inf3_argyrodite_ultrathin_film.md", [
        ("synthesis", r"합성|볼밀|°C|480|500|InF₃"),
        ("xrd_purity", r"2차상|LiInS₂|0\.08|0\.06|고용"),
        ("critique", r"⚠|🔴|In-only|Li₅\.₇")
    ]),
    ("Ga3", "liyaru_gaf3_codoping_argyrodite.md", [
        ("synthesis", r"합성|볼밀|°C|550|500|480|450|GaF₃|소성|열처리"),
        ("xrd_purity", r"고용한계 = 6 %|Li₂S|LiCl|6 %|284 cm"),
        ("critique", r"⚠|🔴|Li₅\.₅|Ga-only|pristine")
    ]),
    ("Sb5", "ma2024_sb_doping_lpsc_conductivity.md", [
        ("synthesis", r"합성|볼밀|°C|550|500|450|열처리|소성|LSSSI|전구체"),
        ("xrd_purity", r"Sb₂S₃|SbSI|0\.07|0\.05|단상|phase-pure"),
        ("critique", r"⚠|🔴|Sn|실제|0\.03")
    ]),
    ("Ta5", "wu2026_ta_argyrodite_selfpassivating.md", [
        ("synthesis", r"합성|볼밀|°C|550|500|450|열처리|소성|Ta|전구체"),
        ("xrd_purity", r"0\.06 단상|0\.08|LiCl|미지|2차상|EXAFS"),
        ("critique", r"⚠|🔴|Br|Li₅\.₅")
    ]),
    ("Al3", "he2023_halogen_chemistry_solid_electrolytes.md", [
        ("quote", r"Li₅\.₄Al₀\.₂|Zhang Z|Al³⁺"),
        ("critique", r"2차 인용|원전 두 편|어느 쪽도")
    ]),
    ("Cu1", "taklu2021_cucl_dualdoping_air_stability_argyrodite.md", [
        ("synthesis", r"합성|볼밀|°C|550|500|450|열처리|소성|CuCl"),
        ("xrd_purity", r"2차상|0\.1|고용|단상|P 자리|4b|Li"),
        ("critique", r"⚠|🔴|자리|Cu")
    ]),
    ("Ca2_Ge4", "muy2025_li7ps6_dopant_engineering_conductivity.md", [
        ("ca", r"Ca²⁺|Li₅\.₃₅Ca|Adeli 2021|Ca_Li"),
        ("ge", r"Ge|Li₇₊ₓP₁₋ₓGe|−13\.9|35\.0 decade"),
        ("al", r"Al³⁺|Li₆\.₁₅Al|준안정")
    ]),
    ("W6", "lee2024_multicomponent_argyrodite_mixed_oxidation_mtp.md", [
        ("synthesis", r"합성|볼밀|°C|550|500|450|열처리|소성|실험"),
        ("w6", r"Li₅\.₇₅|W|I|단상|2차상|XRD|DFT|MTP")
    ]),
    ("bai2020_Si", "bai2020_argyrodite_review_progress.md", [
        ("si", r"Li₆\.₃|Si.*0\.3|0\.3.*Si|Si⁴⁺|Br.*Si|Si.*Br|Ge.*Br|Sn"),
        ("al_mg_ca", r"Al³⁺|Mg²⁺|Ca²⁺|Zn²⁺|Ag⁺|Sb⁵⁺")
    ]),
]

out_lines = []
for cid, fn, checks in specs:
    out_lines.append(f"\n================ {cid} ({fn}) ================")
    for lbl, hits in extract_block(fn, checks):
        out_lines.append(f"  [{lbl}]")
        for ln, txt in hits:
            out_lines.append(f"    L{ln:03d}: {txt[:220]}")

Path('/tmp/gw_probe_2/q2_litdb_matrix.txt').write_text("\n".join(out_lines), encoding='utf-8')
print(f"Saved {len(out_lines)} lines")
