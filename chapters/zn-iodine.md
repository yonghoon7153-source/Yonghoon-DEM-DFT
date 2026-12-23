# 요오드종 결합 · 폴리요오드 셔틀

Zn 배터리 · 장 `zn-iodine` · 논문 15편 · 읽기 카드 15편

> I₂ · I₃⁻ · I₅⁻가 바인더 · 호스트 · 분리막에 붙는 세기와 셔틀을 막는 설계.

## 장 서문 — 폴리요오드 셔틀은 줄었지만 원인은 아직 가려지지 않았다

*읽기 카드 15편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-23*

수계 아연–요오드 전지에서 양극을 떠난 I₃⁻와 I₅⁻가 분리막을 건너 아연 음극에 닿으면 자가방전과 부식이 일어난다. 여기 모인 논문들은 이 길을 양극, 전해질, 분리막 가운데 어디서 끊을지를 다룬다. [근거: Li et al. 2024 (`li2024_shuttle_suppression_review_zn_i2`); Arif et al. 2026 (`arif2026_mof_zn_halogen_battery_review`)]

바인더, 호스트, 분리막 코팅을 바꾸자 I₃⁻ 투과가 줄고 휴지 뒤 효율과 수명이 늘었다는 관찰은 여러 논문에서 되풀이된다. [근거: Yang et al. 2020 (`yang2020_mof_ionic_sieve_membrane_zn_iodide`); Yang et al. 2024 (`yang2024_ionic_selective_separator_polyiodide_shuttle_zn_i2`); Di et al. 2025 (`di2025_fluorine_modified_zif_polyiodide_shuttle_zn_i2`); Kang et al. 2025 (`kang2025_dynamic_cathode_interlayer_self_discharge_zn_i2`); Kim et al. 2026 (`kim2026_mof808_coated_gf_separator_polyiodide_sieve_multielectron_zn_i2`); Wei et al. 2026 (`wei2026_htcc_cationic_chitosan_binder_polyiodide_confinement_zn_i2`)]

그러나 그 원인이 기공 크기인지, 정전기 반발이나 끌림인지, 바인더가 메운 조밀한 층인지는 대조군과 계산 조건이 모자라 아직 가려지지 않았다. [근거: Yang et al. 2020 (`yang2020_mof_ionic_sieve_membrane_zn_iodide`); Yang et al. 2024 (`yang2024_ionic_selective_separator_polyiodide_shuttle_zn_i2`); Di et al. 2025 (`di2025_fluorine_modified_zif_polyiodide_shuttle_zn_i2`); Zhu et al. 2025 (`zhu2025_polar_nonpolar_zno_coated_gf_separator_porous_carbon_iodine_host_zn_i2`); Arif et al. 2026 (`arif2026_mof_zn_halogen_battery_review`); Kim et al. 2026 (`kim2026_mof808_coated_gf_separator_polyiodide_sieve_multielectron_zn_i2`)]

### 양극에 붙잡아 두기

양극 쪽 연구들은 폴리요오드가 녹아 나오기 전에 고체나 바인더에 묶어 두는 길을 택했다. Zhang et al. 2022는 전분을 양극 주재료로 썼고, Kang et al. 2025는 TMAI를 0.1 M 넣어 충전 중 양극 표면에 TMAI₃ 겉막을 만들었다. Wei et al. 2026은 영구 양전하를 띤 HTCC 바인더를, Xu et al. 2026은 고리를 연 셀룰로스 바인더를, Zhang et al. 2026은 EDTA를 붙인 MOF-808 호스트를 썼다. Meng et al. 2026은 요오드를 ZnI₂ 전해질에 두고 PVP가 든 후막 양극으로 받았다. Wei et al. 2026에서 72 h 휴지 뒤 쿨롱 효율은 CMC 전지 71.86 %, HTCC 전지 96.24 %였다. [근거: Zhang et al. 2022 (`zhang2022_starch_polyiodide_confinement_zn_i2`); Kang et al. 2025 (`kang2025_dynamic_cathode_interlayer_self_discharge_zn_i2`); Wei et al. 2026 (`wei2026_htcc_cationic_chitosan_binder_polyiodide_confinement_zn_i2`); Xu et al. 2026 (`xu2026_hydroxyl_regulated_cellulose_binder_zn`); Zhang et al. 2026 (`zhang2026_edta_functionalized_mof_iodine_conversion_zn_i2`); Meng et al. 2026 (`meng2026_phase_inversion_binder_ultrathick_zn_iodine`)]

붙잡힌 요오드를 다시 쓰는지와 덜 새는 이유가 무엇인지는 따로 따져야 한다. Kang et al. 2025에서 따로 만든 침전을 탄소와 섞은 양극은 1000회 충방전 뒤에도 처음보다 낮지 않은 용량을 냈다. Xu et al. 2026에서 방전 끝 288 nm 흡광도는 PVDF 전극 0.450, CNF 전극 0.029, ONF 전극 0.030이었다. 검토 측은 이 차이가 고리 열림이 아니라 셀룰로스와 불소계 바인더의 차이이고, 제법과 집전체와 로딩도 함께 달랐다고 본다. Meng et al. 2026의 PVP 효과도 검토 측은 PES와 PES–PVP 대조가 화학과 미세구조를 함께 바꿔 수송 효과와 더 잘 맞는다고 본다. [근거: Kang et al. 2025 (`kang2025_dynamic_cathode_interlayer_self_discharge_zn_i2`); Xu et al. 2026 (`xu2026_hydroxyl_regulated_cellulose_binder_zn`); Meng et al. 2026 (`meng2026_phase_inversion_binder_ultrathick_zn_iodine`)]

### 분리막은 무엇으로 거르나

분리막 연구들은 투과 억제라는 같은 관찰에 서로 다른 기구를 붙였다. Yang et al. 2020과 Kim et al. 2026은 골격체 기공이 크기로 폴리요오드를 거른다고 설명했고, Yang et al. 2024는 카복실기의 정전기 반발을 제안했다. 반대로 Di et al. 2025는 –CF₃가 I₃⁻를 정전기적으로 끌어당긴다고, Zhu et al. 2025는 ZnO가 I₃⁻를 흡착한다고 해석했다. Arif et al. 2026의 리뷰도 밀어내는 설계와 끌어당기는 설계를 모두 셔틀 억제책으로 나란히 소개한다. [근거: Yang et al. 2020 (`yang2020_mof_ionic_sieve_membrane_zn_iodide`); Kim et al. 2026 (`kim2026_mof808_coated_gf_separator_polyiodide_sieve_multielectron_zn_i2`); Yang et al. 2024 (`yang2024_ionic_selective_separator_polyiodide_shuttle_zn_i2`); Di et al. 2025 (`di2025_fluorine_modified_zif_polyiodide_shuttle_zn_i2`); Zhu et al. 2025 (`zhu2025_polar_nonpolar_zno_coated_gf_separator_porous_carbon_iodine_host_zn_i2`); Arif et al. 2026 (`arif2026_mof_zn_halogen_battery_review`)]

검토 측은 이 기구들이 막 전체에서 본 관찰보다 한 걸음 더 나간 해석이라고 본다. Yang et al. 2020은 기공 입구 크기를 보고하지 않았고, Kim et al. 2026이 든 0.77 nm는 질소 흡착으로 얻은 평균 기공 지름이다. 이 다섯 논문 어디에도 바인더만 입힌 막을 투과 시험과 전지 시험 양쪽에서 견준 결과가 없어, 조밀한 코팅층의 효과와 골격체나 입자의 효과를 가를 수 없다. Kim et al. 2026에서는 차단의 대가도 드러나, 기본 코팅만으로 이온전도도가 10.7 mS cm⁻¹에서 3.1 mS cm⁻¹로 낮아졌다. Yang et al. 2020은 이온전도도와 수송수를 보고하지 않아 검토 측은 코팅이 이온 수송에 미친 영향을 판단하기 어렵다고 본다. [근거: Yang et al. 2020 (`yang2020_mof_ionic_sieve_membrane_zn_iodide`); Kim et al. 2026 (`kim2026_mof808_coated_gf_separator_polyiodide_sieve_multielectron_zn_i2`); Yang et al. 2024 (`yang2024_ionic_selective_separator_polyiodide_shuttle_zn_i2`); Di et al. 2025 (`di2025_fluorine_modified_zif_polyiodide_shuttle_zn_i2`); Zhu et al. 2025 (`zhu2025_polar_nonpolar_zno_coated_gf_separator_porous_carbon_iodine_host_zn_i2`)]

### 많이 붙잡으면 좋은가

많이 흡착하는 재료가 요오드를 더 오래 붙들지는 않았다. Zhang et al. 2022에서 I₃⁻ 흡착량은 전분 0.82 g/g, 케첸블랙 2.35 g/g였다. 그러나 흡착을 마친 시료를 전해질에 일주일 담가 두자 I₃⁻ 흡수 띠가 나타난 쪽은 케첸블랙뿐이었다. 우리 분리막의 흡착량을 잰 뒤 새 전해질에 일주일 담가 I₃⁻가 다시 나오는지 확인하면 흡착량과 보유력을 구분할 수 있다. 우리 분리막에 붙잡힌 요오드는 양극 도전재와 떨어져 있으므로 양극에서처럼 강한 흡착이 곧 이득이라고 볼 수 없다. [근거: Zhang et al. 2022 (`zhang2022_starch_polyiodide_confinement_zn_i2`)]

분리막과 호스트에서도 많이 담는 것과 잘 쓰는 것은 다른 문제였다. Yang et al. 2024에서 카복실기 없는 U/GF는 I₃⁻ 투과를 줄였지만 휴지 뒤 쿨롱 효율은 60.1 %로 맨 유리섬유의 70.6 %보다 낮았다. 원문은 방전 뒤 노랗게 물든 U/GF 막을 근거로 이 막이 양극에서 다시 쓸 활물질을 붙잡아 둔다고 설명했다. Chen et al. 2025의 JOU-20(FeCo₂)는 요오드 증기를 3.08 g/g 담았지만, 검토 측이 단결정 모형에서 위치를 정한 요오드만 환산한 값은 0.50 g/g다. 검토 측은 원문이 [I₁₃]⁻로 해석한 부분 점유 배열만으로 포화 용량을 설명할 수 없다고 본다. [근거: Yang et al. 2024 (`yang2024_ionic_selective_separator_polyiodide_shuttle_zn_i2`); Chen et al. 2025 (`chen2025_pore_partitioned_mof_i13_polyiodide_capture`)]

### 흡착 에너지의 한계

논문마다 계산한 I₃⁻ 흡착 에너지는 크기와 부호가 크게 달라 재료의 순위로 쓸 수 없다. Wei et al. 2026에서 I₃⁻의 값은 HTCC −3.24 eV, CMC +0.94 eV였다. Zhu et al. 2025에서도 ZnO에서는 음수, 탄소에서는 양수로 부호가 갈렸다. Wei et al. 2026 자체에서도 CTS의 I₅⁻ 흡착 에너지는 −0.42 eV로 유리했지만 침전물에서 I₅⁻는 확인되지 않았다. 검토 측은 이런 차이가 주로 조각의 전하가 만든 정전기 인력과 반발을 반영하며, 전하·용매·기준 상태가 적혀 있지 않아 물속 결합 세기로 옮길 수 없다고 본다. [근거: Wei et al. 2026 (`wei2026_htcc_cationic_chitosan_binder_polyiodide_confinement_zn_i2`); Zhu et al. 2025 (`zhu2025_polar_nonpolar_zno_coated_gf_separator_porous_carbon_iodine_host_zn_i2`); Di et al. 2025 (`di2025_fluorine_modified_zif_polyiodide_shuttle_zn_i2`); Zhang et al. 2026 (`zhang2026_edta_functionalized_mof_iodine_conversion_zn_i2`); Arif et al. 2026 (`arif2026_mof_zn_halogen_battery_review`)]

상태 사이의 에너지 차이를 활성화 장벽으로 부르는 문제도 여러 논문에 걸쳐 있다. 검토 측은 Li et al. 2024, Li et al. 2025, Zhang et al. 2026이 장벽이라고 부른 값이 전이 상태가 아니라 상태 사이의 에너지 차이라고 지적한다. Zhang et al. 2026에서 I₅⁻에서 [IBr₂]⁻로 가는 단계는 MOF-808 마디에서 +1.10 eV, EDTA를 붙인 마디에서 +0.89 eV인 오르막이다. Meng et al. 2026이 PVP가 I₃⁻ 생성 ΔG를 −0.13 eV에서 −0.09 eV로 바꾼다고 한 값도 검토 측은 단일 사슬 모형에서 사라지는 모형 의존 효과로 본다. 우리 계산에서는 PAA의 COOH와 COO⁻를 구분하고 전하·용매·기준 상태를 명시해 요오드종의 흡착과 전하 반발을 따로 검토한다. [근거: Li et al. 2024 (`li2024_shuttle_suppression_review_zn_i2`); Li et al. 2025 (`li2025_tandem_structured_separator_zn_i2`); Zhang et al. 2026 (`zhang2026_edta_functionalized_mof_iodine_conversion_zn_i2`); Meng et al. 2026 (`meng2026_phase_inversion_binder_ultrathick_zn_iodine`); Arif et al. 2026 (`arif2026_mof_zn_halogen_battery_review`)]

### 미검출과 자가방전 지표

투과 시험에서 I₃⁻가 검출되지 않았다는 결과는 투과량이 영이라는 뜻이 아니다. 검토 측에 따르면 Yang et al. 2024의 보정선에서 흡광도 0은 희석 전 농도 ≈7.0 mM에 해당한다. Di et al. 2025의 최저 보정 표준은 0.01 mM이고, Kim et al. 2026의 코팅막 값 ≈0.02 mM는 최저 보정 농도보다 낮다. Zhang et al. 2022가 전분 전지에 보고한 ≈0.07 mM도 보정 범위 아래여서 검토 측은 두 전지의 흡광도 차이로만 판단한다. Kim et al. 2026은 막 면적과 바깥 물의 부피를 보고하지 않아 농도를 투과량으로 환산할 수 없다. [근거: Yang et al. 2024 (`yang2024_ionic_selective_separator_polyiodide_shuttle_zn_i2`); Di et al. 2025 (`di2025_fluorine_modified_zif_polyiodide_shuttle_zn_i2`); Kim et al. 2026 (`kim2026_mof808_coated_gf_separator_polyiodide_sieve_multielectron_zn_i2`); Zhang et al. 2022 (`zhang2022_starch_polyiodide_confinement_zn_i2`)]

자가방전 지표도 휴지 시간과 분모가 논문마다 달라 한 줄로 세울 수 없다. 휴지 시간은 몇 시간에서 7일까지 흩어져 있고, Kim et al. 2026은 휴지 뒤 값을 쿨롱 효율이 아닌 용량 유지율로 보고했다. Kang et al. 2025의 2.9 %는 충전 용량 가운데 방전으로 돌려받지 못한 몫이어서 검토 측은 다른 전지의 휴지 전후 손실률과 직접 비교하지 않는다. 우리 전지의 자가방전을 문헌과 견줄 때는 휴지 시간뿐 아니라 손실률의 분모가 충전 용량인지 휴지 전 방전 용량인지도 맞춰야 한다. [근거: Yang et al. 2020 (`yang2020_mof_ionic_sieve_membrane_zn_iodide`); Meng et al. 2026 (`meng2026_phase_inversion_binder_ultrathick_zn_iodine`); Wei et al. 2026 (`wei2026_htcc_cationic_chitosan_binder_polyiodide_confinement_zn_i2`); Zhang et al. 2026 (`zhang2026_edta_functionalized_mof_iodine_conversion_zn_i2`); Kang et al. 2025 (`kang2025_dynamic_cathode_interlayer_self_discharge_zn_i2`); Kim et al. 2026 (`kim2026_mof808_coated_gf_separator_polyiodide_sieve_multielectron_zn_i2`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| 전분의 I₃⁻ 흡착량 | 0.82 g/g | Zhang et al. 2022 (`zhang2022_starch_polyiodide_confinement_zn_i2`) |
| 케첸블랙의 I₃⁻ 흡착량 | 2.35 g/g | Zhang et al. 2022 (`zhang2022_starch_polyiodide_confinement_zn_i2`) |
| U/GF 막, 48 h 휴지 뒤 쿨롱 효율 | 60.1 % | Yang et al. 2024 (`yang2024_ionic_selective_separator_polyiodide_shuttle_zn_i2`) |
| HTCC 조각의 I₃⁻ 흡착 에너지(기체상) | −3.24 eV | Wei et al. 2026 (`wei2026_htcc_cationic_chitosan_binder_polyiodide_confinement_zn_i2`) |
| 탄소 모형 위 I₃⁻ 흡착 에너지 | +2.50 eV | Zhu et al. 2025 (`zhu2025_polar_nonpolar_zno_coated_gf_separator_porous_carbon_iodine_host_zn_i2`) |
| MOF-808/PVDF 코팅막 이온전도도 | 3.1 mS cm⁻¹ | Kim et al. 2026 (`kim2026_mof808_coated_gf_separator_polyiodide_sieve_multielectron_zn_i2`) |
| JOU-20(FeCo₂) 요오드 증기 흡착량 | 3.08 g/g | Chen et al. 2025 (`chen2025_pore_partitioned_mof_i13_polyiodide_capture`) |
| TMAI 전지 7일 휴지 뒤 자가방전율 | 2.9 % | Kang et al. 2025 (`kang2025_dynamic_cathode_interlayer_self_discharge_zn_i2`) |

### 아직 열린 문제

- 골격체 창이 I₃⁻를 크기로 거르는지는 아직 확인되지 않았다. 검토 측은 막대 모양 I₃⁻의 길이와 굵기를 창 지름에 따로 견준 사례도, 창을 지나는 에너지 장벽을 계산한 사례도 없다고 본다. 우리 투과 장벽 계산에는 보고된 평균 기공 지름 대신 MOF-808 결정 구조에서 직접 잰 기공 입구 크기를 쓰는 것이 맞다. [근거: Yang et al. 2020 (`yang2020_mof_ionic_sieve_membrane_zn_iodide`); Arif et al. 2026 (`arif2026_mof_zn_halogen_battery_review`); Kim et al. 2026 (`kim2026_mof808_coated_gf_separator_polyiodide_sieve_multielectron_zn_i2`)]
- 카복실기가 I₃⁻를 밀어내는지 붙잡는지는 아직 정해지지 않았다. Yang et al. 2024는 카복실기의 정전기 반발을 제안했고 Wei et al. 2026의 계산에서도 음전하 CMC 조각은 I₃⁻ 흡착에 불리했지만, 검토 측은 카복실기의 이온화 정도와 ZnSO₄ 속 반발 세기가 확인되지 않았다고 본다. Li et al. 2024가 든 알긴산 겔은 우리 PAA 바인더 가설의 선례일 뿐 분리막의 직접 증거가 아니다. 우리 PAA 모형에서는 2 M ZnSO₄의 측정 pH 4.3을 기준으로 COOH와 COO⁻ 상태를 모두 고려할 수 있다. [근거: Yang et al. 2024 (`yang2024_ionic_selective_separator_polyiodide_shuttle_zn_i2`); Wei et al. 2026 (`wei2026_htcc_cationic_chitosan_binder_polyiodide_confinement_zn_i2`); Arif et al. 2026 (`arif2026_mof_zn_halogen_battery_review`); Li et al. 2024 (`li2024_shuttle_suppression_review_zn_i2`); Kim et al. 2026 (`kim2026_mof808_coated_gf_separator_polyiodide_sieve_multielectron_zn_i2`)]
- I₅⁻와 더 긴 폴리요오드의 라만 배정은 논문마다 어긋난다. Kang et al. 2025가 156 cm⁻¹로 적은 띠를 검토 측은 ≈ 149 cm⁻¹로 읽었고, Li et al. 2025가 150 cm⁻¹로 적은 I₅⁻ 띠는 ≈ 156–160 cm⁻¹로 읽었다. 검토 측은 Chen et al. 2025의 166 cm⁻¹ 띠로 I₅⁻와 [I₁₃]⁻를, Zhang et al. 2026의 띠로 I₅⁻와 [IBr₂]⁻를 구별할 수 없다고 본다. 우리 라만 실험에서는 I₅⁻의 ≈ 155–170 cm⁻¹를 고정된 한 값이 아니라 전압별 스펙트럼을 비교할 범위로 쓸 수 있다. [근거: Kang et al. 2025 (`kang2025_dynamic_cathode_interlayer_self_discharge_zn_i2`); Li et al. 2025 (`li2025_tandem_structured_separator_zn_i2`); Chen et al. 2025 (`chen2025_pore_partitioned_mof_i13_polyiodide_capture`); Zhang et al. 2026 (`zhang2026_edta_functionalized_mof_iodine_conversion_zn_i2`); Li et al. 2024 (`li2024_shuttle_suppression_review_zn_i2`)]
- 긴 수명과 높은 용량이 어떤 조건에서 나온 값인지 아직 맞춰지지 않았다. 검토 측이 추산한 음극 대 양극 용량비는 Yang et al. 2024에서 ≈185, Di et al. 2025에서 ≈ 14, Kim et al. 2026에서 ≈27.7이다. Yang et al. 2020의 비용량은 I₃⁻/I⁻ 반응식에서 환산한 141 mAh g⁻¹을 넘고, Wei et al. 2026의 216.4 mAh/g는 이론 용량인 211 mAh/g보다 크다. [근거: Yang et al. 2024 (`yang2024_ionic_selective_separator_polyiodide_shuttle_zn_i2`); Di et al. 2025 (`di2025_fluorine_modified_zif_polyiodide_shuttle_zn_i2`); Kim et al. 2026 (`kim2026_mof808_coated_gf_separator_polyiodide_sieve_multielectron_zn_i2`); Yang et al. 2020 (`yang2020_mof_ionic_sieve_membrane_zn_iodide`); Wei et al. 2026 (`wei2026_htcc_cationic_chitosan_binder_polyiodide_confinement_zn_i2`)]

### 먼저 읽을 논문

1. Li et al. 2024 (`li2024_shuttle_suppression_review_zn_i2`) — 셔틀이 생기는 경로와 끊는 자리별로 원 논문을 찾게 해 주지만, 검토 측이 지적한 수치 오류를 함께 확인하며 읽어야 한다.
2. Zhang et al. 2022 (`zhang2022_starch_polyiodide_confinement_zn_i2`) — 흡착량과 보유력이 다르다는 점을 전분과 케첸블랙의 비교로 가장 분명하게 보여 준다.
3. Yang et al. 2024 (`yang2024_ionic_selective_separator_polyiodide_shuttle_zn_i2`) — H 셀 투과량과 휴지 뒤 쿨롱 효율을 함께 보아야 막이 활물질을 빼앗는 경우를 가릴 수 있음을 보여 준다.
4. Kim et al. 2026 (`kim2026_mof808_coated_gf_separator_polyiodide_sieve_multielectron_zn_i2`) — MOF-808 코팅 분리막의 차단과 이온전도도 사이의 절충, 그리고 바인더 대조군이 왜 필요한지를 보여 준다.
5. Wei et al. 2026 (`wei2026_htcc_cationic_chitosan_binder_polyiodide_confinement_zn_i2`) — 전하가 다른 바인더를 같은 틀에서 비교하고 기체상 계산과 분광 결과가 어긋나는 사례를 담고 있다.

## 이 장의 논문 (15편)

| digest | 저자 · 연도 | 제목 | 한 줄 결론 |
|---|---|---|---|
| `yang2020_mof_ionic_sieve_membrane_zn_iodide` | Yang et al. 2020 | A Metal–Organic Framework as a Multifunctional Ionic Sieve Membrane for Long‐Life Aqueous Zinc–Iodide Batteries | Zn-BTC 복합막을 쓴 아연–요오드 전지는 1920 mA g⁻¹에서 6000회 충방전한 뒤 용량의 84.6 %를 유지했다. |
| `zhang2022_starch_polyiodide_confinement_zn_i2` | Zhang et al. 2022 | Polyiodide Confinement by Starch Enables Shuttle‐Free Zn–Iodine Batteries | 전분은 다공성 탄소보다 I₃⁻를 적게 흡착하고도 더 잘 붙들었고, 전분 전지는 낮은 전류에서 쿨롱 효율이 더 높았다. |
| `li2024_shuttle_suppression_review_zn_i2` | Li et al. 2024 | Suppressing the Shuttle Effect of Aqueous Zinc–Iodine Batteries: Progress and Prospects | 양극은 요오드종을 붙잡아 전환하고, 전해질은 폴리요오드의 생성이나 이동을 줄이며, 분리막과 음극 보호층은 Zn에 이르는 길을 막는다. |
| `yang2024_ionic_selective_separator_polyiodide_shuttle_zn_i2` | Yang et al. 2024 | Ionic Selective Separator Design Enables Long‐Life Zinc–Iodine Batteries via Synergistic Anode Stabilization and Polyiodide Shuttle Suppression | 두 코팅막 모두 맨 유리섬유보다 I₃⁻ 투과가 적었지만, 자가방전까지 줄어든 것은 카복실기를 단 막뿐이었다. |
| `chen2025_pore_partitioned_mof_i13_polyiodide_capture` | Chen et al. 2025 | Formation of the Most Iodine‐Rich Polyiodide [I₁₃]− in Pore‐Partitioned Metal‐Organic Frameworks for Efficient Iodine Capture | 원문은 JOU-20(FeCo₂)의 방 중심과 창에 걸친 부분 점유 배열을 I⁻ 주위에 I₂ 여섯이 놓인 [I₁₃]⁻로 해석했다. |
| `di2025_fluorine_modified_zif_polyiodide_shuttle_zn_i2` | Di et al. 2025 | Fluorine Modified Zeolitic Imidazolate Framework Enables Long‐Life Zn–I₂ Batteries by Suppression of Polyiodide Shuttle | 불소 개질막을 쓴 투과 시험에서는 20 h까지 반대편 용액에서 삼요오드화 이온(I₃⁻)이 검출되지 않았고, 전지에서는 용량이 더 오래 유지됐다. |
| `kang2025_dynamic_cathode_interlayer_self_discharge_zn_i2` | Kang et al. 2025 | A dynamic cathode interlayer for ultralow self-discharge and high iodide utilization in zinc–iodine batteries | 테트라메틸암모늄 아이오다이드(TMAI)를 넣으면 충전 때 폴리요오드가 양극 표면에 침전하고 방전 때 다시 반응한다. |
| `li2025_tandem_structured_separator_zn_i2` | Li et al. 2025 | An Integrated Tandem‐Structured Separator Enables Dual‐Enhanced Stable Interfaces for Long‐Cycle‐Life and High‐Areal‐Capacity Aqueous Zinc–Iodine Batteries | 아연에는 산화물 섬유층을, 요오드 양극에는 코발트 탄소섬유층을 맞댄 전지가 10 C에서 충방전을 20 000회 반복했다. |
| `zhu2025_polar_nonpolar_zno_coated_gf_separator_porous_carbon_iodine_host_zn_i2` | Zhu et al. 2025 | Polar‐Nonpolar Synergy Toward High‐Performance Aqueous Zinc–Iodine Batteries | 같은 다공 탄소·요오드 양극을 써도 유리섬유 분리막에 산화아연 코팅을 더한 전지가 높은 전류에서 더 큰 용량을 냈다. |
| `arif2026_mof_zn_halogen_battery_review` | Arif et al. 2026 | Metal–Organic Frameworks: Multifunctional Materials for High-Performance Zn-Halogen Batteries | 금속-유기 골격체(MOF) 계열 소재는 양극과 분리막에서 할로겐종이 음극으로 넘어가는 것을 줄이고, 음극에서는 아연의 고른 전착을 돕는다. |
| `kim2026_mof808_coated_gf_separator_polyiodide_sieve_multielectron_zn_i2` | Kim et al. 2026 | Multi-electron zinc–iodine batteries stabilized by acid-durable selective framework membranes | 유리섬유에 지르코늄 금속유기골격체인 MOF-808과 바인더를 입히면 폴리요오드 투과가 줄어드는 대신 이온전도도가 낮아진다. |
| `meng2026_phase_inversion_binder_ultrathick_zn_iodine` | Meng et al. 2026 | Phase Inversion‐Engineered Ultrathick Electrodes With Intrinsic Hydrogel Interphase for High Areal Capacity Aqueous Zinc–Iodine Batteries at Room/Subzero Temperatures | 요오드를 ZnI₂ 전해질에 두고 상전환 1.5 mm 활성탄 후막으로 받으면 고면적용량 Zn–I₂ 전지가 상온과 −20 °C에서 오래 돈다. |
| `wei2026_htcc_cationic_chitosan_binder_polyiodide_confinement_zn_i2` | Wei et al. 2026 | Electrostatic Confinement of Polyiodides by Cationic Biomass‐Binder Toward High‐Performance and Sustainable Aqueous Zinc–Iodine Batteries | 수계 아연–요오드 전지에서 4차 암모늄 키토산은 일반 키토산과 달리 I₅⁻까지 붙잡아 자가방전을 줄였다. |
| `xu2026_hydroxyl_regulated_cellulose_binder_zn` | Xu et al. 2026 | Hydroxyl chemistry regulation of cellulose biopolymers for aqueous zinc battery binders | 셀룰로스 고리를 열자 양극 수명은 늘었지만 방전 끝 전해질의 삼요오드화 이온 흡광도는 거의 달라지지 않았다. |
| `zhang2026_edta_functionalized_mof_iodine_conversion_zn_i2` | Zhang et al. 2026 | EDTA‐Functionalized Metal‐Organic Framework With Synergistic Adsorption and Facilitated Iodine Conversion for High‐Performance Zinc‐Iodine Batteries | 금속 유기 골격체 MOF-808의 마디에 EDTA를 붙이자 요오드 로딩량이 늘고 두 전자 전지의 자가방전이 줄었다. |
