# SEI 성분 · 용해 · NMR · XPS

SIB · 소듐 이온전지 · 장 `sib-sei` · 논문 14편 · 읽기 카드 14편

> SEI를 이루는 성분과 그 NMR · XPS 배정, NaF · 탄산염 · 유기 성분이 전해질에 녹는 정도와 이온 이동, 첨가제와 형성 조건을 바꾼 하드카본 셀.

## 장 서문 — 소듐 SEI 무기염은 리튬보다 잘 녹지만 용량 손실을 다 설명하지 못한다

*읽기 카드 14편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-31*

음극에서 전해질이 환원돼 쌓이는 막인 고체 전해질 계면층(SEI)은 소듐 전지에서 리튬 전지보다 잘 녹는다고 흔히 말하지만, 무엇이 얼마나 녹는지 직접 잰 자료는 적다. [근거: Mogensen et al. 2016 (`mogensen2016_sei_solubility_na_vs_li_self_discharge`); Ma et al. 2021 (`ma2021_sei_dissolution_mitigation_naf_na2co3_solubility`)]

무기염인 NaF와 Na₂CO₃는 전해질염이 없는 용매에서 리튬 염보다 훨씬 많이 녹았으나, 검토 측은 두 염이 녹는 것만으로는 소듐 셀이 쉬는 동안 잃는 용량이 설명되지 않는다고 본다. [근거: Ma et al. 2021 (`ma2021_sei_dissolution_mitigation_naf_na2co3_solubility`)]

소듐 SEI의 유기물은 핵자기공명(NMR)으로 이름만 일부 확인되었고, 쉬는 동안의 손실은 무기물이 많은 막을 만든 두 시험에서 줄었으나 첨가제 플루오로에틸렌 카보네이트(FEC)를 넣은 시험에서는 엇갈린다. [근거: Hu et al. 2024 (`hu2024_na_k_alkyl_carbonate_sei_nmr_assignment`); Fei et al. 2024 (`fei2024_insoluble_inorganic_sei_preformation_dissolution_na_ion`); Chen et al. 2026 (`chen2026_suppressing_sei_dissolution_stable_sodium_ion`); Mogensen et al. 2016 (`mogensen2016_sei_solubility_na_vs_li_self_discharge`); Schuster et al. 2026 (`schuster2026_vc_fec_sei_stability_dissolution_sib`)]

### SEI는 얼마나 녹나

소듐 SEI가 녹는다는 근거는 대부분 쉬는 동안의 용량 손실이고, 이 장의 카드 가운데 녹은 농도를 잰 것은 두 편뿐이다. Mogensen et al. 2016이 탄소 전극에 이온을 다 넣고 전류를 끊은 채 쉬게 했을 때, 충전 용량의 손실은 소듐 셀이 75 %, 리튬 셀이 20 %였다. 원문은 SEI가 녹는 것을 주된 까닭으로 제안했지만, 잰 것은 빠져나간 전하이지 용해도가 아니고 막이 얇아졌다는 분광 자료도 소듐 전극에만 있다. Ma et al. 2021은 SEI 성분인 염의 용해도를 직접 쟀고, 전해질염이 없는 프로필렌 카보네이트(PC)에서 NaF는 8.617 mg/L, LiF는 0.157 mg/L 녹았다. Fei et al. 2024가 잰 것은 소듐 SEI를 순수한 용매에 담가 둔 뒤의 Na 농도이며, 포화를 확인한 말이 없어 검토 측은 이를 평형 용해도로 읽지 않는다. [근거: Mogensen et al. 2016 (`mogensen2016_sei_solubility_na_vs_li_self_discharge`); Ma et al. 2021 (`ma2021_sei_dissolution_mitigation_naf_na2co3_solubility`); Fei et al. 2024 (`fei2024_insoluble_inorganic_sei_preformation_dissolution_na_ion`); Chen et al. 2026 (`chen2026_suppressing_sei_dissolution_stable_sodium_ion`); Schuster et al. 2026 (`schuster2026_vc_fec_sei_stability_dissolution_sib`)]

NaF와 Na₂CO₃가 녹는 것만으로는 소듐 셀의 손실이 채워지지 않는다. 검토 측이 Ma 2021의 값으로 계산하면 전해질을 두 염으로 포화시키는 전하는 첫 50 h 손실의 2–7 %에 그치고, 원문도 녹는 종이 이 두 염보다 훨씬 많다고 적었다. 두 염의 용해도와 셀의 손실은 모두 에틸렌 카보네이트(EC)와 다이에틸 카보네이트(DEC)를 섞은 용매보다 PC에서 컸지만, 폴리머 분리막으로 바꾼 셀에서는 손실의 차례가 거꾸로였다. Schuster et al. 2026의 원문도 이 용해도를 옮겨 와 무기물의 몫이 작다고 보았고, 용매를 닮은 유기 분해물이 잘 녹는 것을 까닭의 하나로 들었다. Tasaki · Harris 2010은 고전 분자동역학(MD)으로 리튬염이 녹을 때 드나드는 열만 계산해 유기염이 대체로 무기염보다 덜 흡열로 녹는다는 결과를 얻었고, 이 장의 카드 가운데 소듐 유기 성분의 용해도를 재거나 계산한 것은 없다. [근거: Ma et al. 2021 (`ma2021_sei_dissolution_mitigation_naf_na2co3_solubility`); Schuster et al. 2026 (`schuster2026_vc_fec_sei_stability_dissolution_sib`); Tasaki · Harris 2010 (`tasaki2010_li_sei_salts_solubility_dmc_ec_dissolution_heat`)]

### 봉우리에 붙인 이름

이 장의 카드 가운데 소듐 전지의 SEI를 NMR로 잰 것은 Hu et al. 2024뿐이고, 원문은 그 전의 유기물 이름이 리튬과 닮았다는 데서 미룬 말이었다고 짚었다. 소프트 카본 전극의 SEI를 중수소화 다이메틸 설폭사이드(DMSO-d₆)로 뽑아 잰 ¹H 신호는 표준 물질인 에틸 탄산 소듐, 그리고 양 끝이 에틸 카보네이트인 폴리에틸렌 옥사이드(PEO) 올리고머의 신호와 맞았다. 원문은 리튬 SEI에는 이 올리고머가 없다고 적었으나, DEC 대신 다이메틸 카보네이트(DMC)를 쓴 Michan et al. 2016의 리튬 실리콘 셀에서는 EC에서 온 산물 가운데 PEO 형으로 읽은 조각이 가장 많았다. 리튬 에틸렌 다이탄산염(LEDC)의 배정도 흔들려, Michan 2016이 고체에서 잰 ¹³C 161 ppm은 원문도 잠정이라고 적었고 Jin et al. 2017이 DMSO-d₆ 용액에서 잰 ¹H 4.30 ppm은 앞선 실측값과 어긋난다. 소듐 SEI에 그 소듐 짝이 없다는 Hu 2024의 결론도, 검토 측은 표준 물질을 재지 않아 내릴 수 없다고 본다. [근거: Hu et al. 2024 (`hu2024_na_k_alkyl_carbonate_sei_nmr_assignment`); Michan et al. 2016 (`michan2016_voltage_dependent_sei_silicon_nmr`); Jin et al. 2017 (`jin2017_fec_sei_silicon_nmr_dnp_assignment`)]

계산은 봉우리의 이름을 확정하지 못하고 간격이나 경향을 견주는 데까지만 쓸 수 있으며, 이 장의 카드 가운데 소듐 산물을 계산해 배정을 받친 것은 없다. 검토 측이 셈하면 Michan 2016이 계산한 리튬 알킬 탄산염의 C=O 이동은 용액에서 잰 값보다 7.7–14.9 ppm 높다. 유기 분자를 시험한 Atwi et al. 2022의 ¹³C 평균 절대 오차는 4.92 ppm이어서, 검토 측은 이 오차로 카보네이트 C=O의 2 ppm 차를 가른다고 말할 수 없다고 본다. X선 광전자 분광(XPS)에서는 Ebadi et al. 2019가 리튬 금속 위에서 계산한 탄산염 탄소와 에틸렌 탄소의 간격 5 eV가 실험과 맞았지만, 봉우리의 자리는 실험에 맞춰 통째로 옮긴 것이다. 소듐 하드카본에서는 Dahbi et al. 2016이 NaF와 인 화합물을, Lahtinen et al. 2026이 옥살산 소듐과 탄산 소듐을 XPS로 배정했으나, 검토 측은 결합 에너지를 같은 시료 안의 차로만 써야 한다고 본다. [근거: Michan et al. 2016 (`michan2016_voltage_dependent_sei_silicon_nmr`); Atwi et al. 2022 (`atwi2022_high_throughput_nmr_shift_prediction_liquid_solution`); Ebadi et al. 2019 (`ebadi2019_li_metal_carbonate_interface_xps_core_level_dft`); Dahbi et al. 2016 (`dahbi2016_hard_carbon_pf6_fec_surface_layer_xps`); Lahtinen et al. 2026 (`lahtinen2026_nabob_tep_additives_formation_protocol_sib`); Hu et al. 2024 (`hu2024_na_k_alkyl_carbonate_sei_nmr_assignment`)]

### 무기물 많은 막이 나은가

염의 음이온에서 온 무기물이 많다고 원문이 꼽은 막은 두 소듐 시험에서 모두 Na나 용량을 덜 잃었다. Fei 2024가 비스(플루오로설포닐)이미드 소듐(NaFSI)을 다이메톡시에테인(DME)에 묽게 또는 진하게 녹여 구리 위에 만든 막을 순수한 DME에 50 h 담그자, 묽은 쪽이 내놓은 Na 농도는 무기물이 많은 진한 쪽의 3.26 배였다. Chen et al. 2026이 카보네이트 전해질에 다이플루오로(옥살레이토)붕산의 소듐염(NaDFOB)을 조금 넣자, 같은 시간 쉰 뒤의 평균 용량 손실은 2.83에서 2.08 µAh로 줄었다. 검토 측은 두 결과 모두 용해도의 비로 옮길 수 없다고 본다. Chen 2026의 차이는 셀 사이의 흩어짐 안에 있어 덜 잃는다는 방향까지만 말할 수 있고, 막과 전해질이 함께 바뀌어 막의 성질로만 돌릴 수도 없다는 것이다. [근거: Fei et al. 2024 (`fei2024_insoluble_inorganic_sei_preformation_dissolution_na_ion`); Chen et al. 2026 (`chen2026_suppressing_sei_dissolution_stable_sodium_ion`)]

무기물 가운데 NaF는 LiF보다 잘 녹고, 계산으로는 이온이 지나기도 더 어렵다. Yildirim et al. 2015가 밀도범함수 이론(DFT)으로 계산한 결정에서, 양이온 빈자리가 옮겨 갈 때 넘는 장벽은 LiF가 0.75 eV, NaF가 1.08 eV다. 다만 낟알 경계와 계면을 뺀 결정 안쪽의 값이고, NaF에는 견줄 실험이 없으며 다른 논문의 계산은 0.74 eV다. NaF가 염에서만 오는 것도 아니어서, Dahbi 2016의 하드카본 표면에서는 불소가 결착제 PVdF에만 있는 NaClO₄ 셀에서도 NaF가 나왔다. Ma 2021이 EC와 DEC를 섞은 전해질을 NaF로 미리 포화시키자, 원문이 막을 만드는 전하로 본 첫 환원 용량은 줄었지만 그 뒤의 손실 빠르기는 줄지 않았다. [근거: Ma et al. 2021 (`ma2021_sei_dissolution_mitigation_naf_na2co3_solubility`); Yildirim et al. 2015 (`yildirim2015_lif_naf_defect_thermodynamics_ion_migration_sei`); Dahbi et al. 2016 (`dahbi2016_hard_carbon_pf6_fec_surface_layer_xps`)]

### FEC와 VC는 이로운가

리튬 실리콘 셀에서 용량을 지켜 준 FEC가 소듐 셀에서도 이로운지는 논문마다 답이 다르다. Dahbi 2016의 소듐 하드카본 셀은 FEC를 넣자 90 사이클 뒤 용량 유지율이 55 %에서 82 %로 올랐다. Mogensen 2016의 소듐 셀도 FEC를 넣으면 쉬는 동안의 손실이 줄었으나, 원문은 분극이 커지는 대가가 따른다고 적었다. Chen 2026의 보충 자료에서도 FEC나 비닐렌 카보네이트(VC)를 넣은 소듐 셀이 50 h 쉰 뒤 용량을 덜 잃어, 검토 측은 NaDFOB가 이 둘보다 낫다고 말할 수 없다고 본다. 반대로 Schuster 2026의 소듐 모형 셀에서는 FEC나 VC를 넣은 쪽이 같은 시간 쉰 뒤 다시 드는 환원 전하가 더 많았고, 원문은 두 첨가제가 막을 더 안정하게 하지 못한다고 보았다. [근거: Jin et al. 2017 (`jin2017_fec_sei_silicon_nmr_dnp_assignment`); Dahbi et al. 2016 (`dahbi2016_hard_carbon_pf6_fec_surface_layer_xps`); Mogensen et al. 2016 (`mogensen2016_sei_solubility_na_vs_li_self_discharge`); Chen et al. 2026 (`chen2026_suppressing_sei_dissolution_stable_sodium_ion`); Schuster et al. 2026 (`schuster2026_vc_fec_sei_stability_dissolution_sib`)]

네 소듐 시험은 재는 것과 상대 전극, 넣은 FEC의 양이 다 같지는 않다. Dahbi 2016은 하드카본을 되풀이 충방전한 뒤의 용량을, Mogensen 2016은 카본 블랙이 쉬는 동안 잃은 용량을 보았고, Chen 2026은 구리에, Schuster 2026은 활물질 없는 탄소 입힌 알루미늄 박에 쉰 뒤 다시 든 환원 전하를 막이 없어진 표시로 읽었다. 이롭다는 세 시험은 모두 소듐 금속을 상대 전극으로 썼지만, Schuster 2026은 소듐 금속이 전해질과 저절로 반응한다고 보아 프러시안 화이트로 바꾸었다. 검토 측이 Schuster 2026의 공개 자료를 나누어 보면, 더 든 전하는 대부분 첨가제 자신이 환원되는 전위에 있었다. 검토 측은 이 자료로 첨가제 셀의 막이 더 잘 녹는다고 쓸 수 없고, Mogensen 2016의 자료로도 FEC가 녹음을 막는다고 쓸 수 없다고 본다. [근거: Dahbi et al. 2016 (`dahbi2016_hard_carbon_pf6_fec_surface_layer_xps`); Mogensen et al. 2016 (`mogensen2016_sei_solubility_na_vs_li_self_discharge`); Chen et al. 2026 (`chen2026_suppressing_sei_dissolution_stable_sodium_ion`); Schuster et al. 2026 (`schuster2026_vc_fec_sei_stability_dissolution_sib`)]

### 막을 만드는 조건

음이온에서 온 무기물이 많은 막을 만든 하드카본 셀은 더 오래갔지만, 검토 측은 그 이득을 막이 덜 녹은 덕으로만 돌리지 않는다. Fei 2024가 진한 NaFSI 전해질로 하드카본에 막을 미리 만든 소듐 온전지는 900회 뒤 용량의 80.0 %를 지켰고, 더 묽은 전해질에서 만든 바탕 셀은 46.8 %를 지켰다. 이 차이는 막이 전자를 막는 정도와 전극에 묻어 온 염의 몫을 가르지 않은 값이다. Chen 2026의 하드카본 셀도 NaDFOB를 넣자 60 °C에서 소듐을 채운 채 쉬는 동안의 자가 방전이 반으로 줄었으나, 검토 측은 이 손실이 하드카본에서 새어 나간 소듐의 몫이라 녹은 양으로 옮길 수 없다고 본다. [근거: Fei et al. 2024 (`fei2024_insoluble_inorganic_sei_preformation_dissolution_na_ion`); Chen et al. 2026 (`chen2026_suppressing_sei_dissolution_stable_sodium_ion`)]

Lahtinen 2026의 소듐 온전지에서는 첨가제보다 첫 충전의 방법, 곧 화성법이 첫 쿨롱 효율을 더 크게 바꾸었다. 불소 없는 염 소듐 비스(옥살레이토)보레이트(NaBOB)를 쓴 전해질에서 첫 충전의 앞 구간을 빠른 전류로 건너뛰자, 첨가제 없이도 효율이 68 %에서 약 78 %로 올랐다. 200회 뒤에 나은 첨가제는 화성법에 따라 달랐다. 카보네이트 전해질을 쓴 소듐 셀에는 같은 방법이 해로웠고, 원문은 전위를 건너뛰면 EC처럼 SEI를 만드는 성분이 제 몫을 하지 못한다고 설명했다. 막의 조성은 건너뛰기 화성을 한 번 한 전극에서만 쟀고, 보통 화성의 SEI 자료는 없다. [근거: Lahtinen et al. 2026 (`lahtinen2026_nabob_tep_additives_formation_protocol_sib`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| NaF의 용해도, 전해질염 없는 용매 | PC 8.6 · EC:DEC 3.1 mg/L | Ma et al. 2021 (`ma2021_sei_dissolution_mitigation_naf_na2co3_solubility`) |
| LiF와 Li₂CO₃의 용해도, 염 없는 용매 | 0.07–0.16 mg L⁻¹ | Ma et al. 2021 (`ma2021_sei_dissolution_mitigation_naf_na2co3_solubility`) |
| 손실 가운데 NaF·Na₂CO₃의 몫, 검토 측 셈 | 2–7 % | Ma et al. 2021 (`ma2021_sei_dissolution_mitigation_naf_na2co3_solubility`) |
| 100 h 쉰 소듐 셀의 손실, 리튬 셀은 20 % | 75 % | Mogensen et al. 2016 (`mogensen2016_sei_solubility_na_vs_li_self_discharge`) |
| 0.2 M 막÷4 M 막, 나온 Na 비(용해도 아님) | 3.26배 | Fei et al. 2024 (`fei2024_insoluble_inorganic_sei_preformation_dissolution_na_ion`) |
| 소듐 SEI 에틸 탄산염 OCH₂ ¹H, DMSO-d₆ | 3.70 ppm | Hu et al. 2024 (`hu2024_na_k_alkyl_carbonate_sei_nmr_assignment`) |
| NaF 빈자리 이동 장벽, 다른 계산은 0.74 eV | 1.08 eV | Yildirim et al. 2015 (`yildirim2015_lif_naf_defect_thermodynamics_ion_migration_sei`) |
| 소듐 셀 첫 환원, 무첨가·VC·FEC, 검토 측 셈 | 0.25 · 0.69 · 2.03 µAh/cm² | Schuster et al. 2026 (`schuster2026_vc_fec_sei_stability_dissolution_sib`) |

### 아직 열린 문제

- 소듐 셀이 쉬는 동안 잃은 전하 가운데 막이 녹은 몫이 얼마인지 모른다. 소듐 셀과 리튬 셀을 견준 Mogensen 2016에서는 상대 전극도 소듐 금속과 리튬 금속으로 함께 바뀌었다. 검토 측이 보기에 Ma 2021에는 돌린 뒤 전해질에서 녹은 종을 본 자료가 없고, Fei 2024의 Na 농도는 막의 양으로 나누지 않은 값이다. Schuster 2026에도 막이 녹은 것과 떨어진 것을 가르는 시험이 없다. [근거: Mogensen et al. 2016 (`mogensen2016_sei_solubility_na_vs_li_self_discharge`); Ma et al. 2021 (`ma2021_sei_dissolution_mitigation_naf_na2co3_solubility`); Fei et al. 2024 (`fei2024_insoluble_inorganic_sei_preformation_dissolution_na_ion`); Schuster et al. 2026 (`schuster2026_vc_fec_sei_stability_dissolution_sib`)]
- 유기물이 먼저 녹는다는 말은 소듐에서 아직 가설이다. Fei 2024에서 평균으로 가장 많이 잃은 것은 유기물이 가장 많은 막이 아니라 중간 조성의 막이었다. Tasaki · Harris 2010의 계산에서는 리튬 메틸 탄산염이 DMC에 열을 내며 녹지만, Michan 2016이 DMC로 1분 아래 헹군 전극에서는 이 염으로 배정한 신호가 그대로였다. 우리는 이런 유기 산물도 계산할 계획이며 아직 값은 없다. [근거: Mogensen et al. 2016 (`mogensen2016_sei_solubility_na_vs_li_self_discharge`); Fei et al. 2024 (`fei2024_insoluble_inorganic_sei_preformation_dissolution_na_ion`); Tasaki · Harris 2010 (`tasaki2010_li_sei_salts_solubility_dmc_ec_dissolution_heat`); Michan et al. 2016 (`michan2016_voltage_dependent_sei_silicon_nmr`); Yildirim et al. 2015 (`yildirim2015_lif_naf_defect_thermodynamics_ion_migration_sei`)]
- PEO 올리고머가 막에 남는지 전해질로 녹아 나가는지 모른다. Schuster 2026의 원문은 에톡사이드가 만드는 올리고머가 녹는다고 보았다. Hu 2024에서는 전극 없이 소듐이나 칼륨의 에톡사이드를 EC와 DEC에 두기만 해도 이 올리고머가 많이 생겼다. 사슬이 이 두 이온에서만 길어지는 까닭은 재거나 계산한 것이 아니어서, 검토 측은 에톡사이드가 녹은 정도의 차이일 수 있다고 본다. [근거: Hu et al. 2024 (`hu2024_na_k_alkyl_carbonate_sei_nmr_assignment`); Schuster et al. 2026 (`schuster2026_vc_fec_sei_stability_dissolution_sib`)]
- 소듐 셀에서 FEC가 무엇으로 분해되는지도 비어 있다. Jin 2017은 리튬 실리콘 셀에서 FEC의 탄소가 VC와 알데하이드, 아세탈로 남는 것을 보였다. 소듐을 다룬 Schuster 2026의 FEC 셀에는 분광과 용액 분석 자료가 없고, Dahbi 2016이 보인 것은 표면의 인 신호가 약해지고 불소 조각이 늘어난 데까지다. 이 장의 카드 가운데 SEI의 ¹³C와 ¹⁹F NMR은 모두 리튬 셀의 것이다. [근거: Jin et al. 2017 (`jin2017_fec_sei_silicon_nmr_dnp_assignment`); Schuster et al. 2026 (`schuster2026_vc_fec_sei_stability_dissolution_sib`); Dahbi et al. 2016 (`dahbi2016_hard_carbon_pf6_fec_surface_layer_xps`); Michan et al. 2016 (`michan2016_voltage_dependent_sei_silicon_nmr`); Hu et al. 2024 (`hu2024_na_k_alkyl_carbonate_sei_nmr_assignment`)]

### 먼저 읽을 논문

1. Mogensen et al. 2016 (`mogensen2016_sei_solubility_na_vs_li_self_discharge`) — 소듐 셀과 리튬 셀을 같은 시험으로 쉬게 해, SEI가 녹는다는 말이 어떤 자료에서 나왔는지 볼 수 있다.
2. Ma et al. 2021 (`ma2021_sei_dissolution_mitigation_naf_na2co3_solubility`) — 염이 녹은 농도와 쉬는 소듐 셀의 손실을 함께 재어, 둘이 어디까지 맞는지 따라갈 수 있다.
3. Fei et al. 2024 (`fei2024_insoluble_inorganic_sei_preformation_dissolution_na_ion`) — 막을 만든 전해질의 농도만 바꾸어 막의 성분에 따라 손실이 어떻게 달라지는지 보이며, 나온 Na의 비를 왜 용해도로 읽을 수 없는지도 알 수 있다.
4. Hu et al. 2024 (`hu2024_na_k_alkyl_carbonate_sei_nmr_assignment`) — 소듐 SEI의 유기물을 표준 물질과 맞대어 이름 붙인 과정을 따라가며, 표준이 없는 이름이 어디서 약해지는지 볼 수 있다.
5. Schuster et al. 2026 (`schuster2026_vc_fec_sei_stability_dissolution_sib`) — FEC와 VC가 이롭지 않다는 반대 결론이 어떤 소듐 셀에서 무엇을 재어 나왔는지 볼 수 있다.

## 이 장의 논문 (14편)

| digest | 저자 · 연도 | 제목 | 한 줄 결론 |
|---|---|---|---|
| `tasaki2010_li_sei_salts_solubility_dmc_ec_dissolution_heat` | Tasaki · Harris 2010 | Computational Study on the Solubility of Lithium Salts Formed on Lithium Ion Battery Negative Electrode in Organic Solvents | 고전 MD로 셈하면 리튬 SEI의 유기염은 발열이거나 약한 흡열로, 무기염은 대체로 흡열로 녹는다. |
| `yildirim2015_lif_naf_defect_thermodynamics_ion_migration_sei` | Yildirim et al. 2015 | First-Principles Analysis of Defect Thermodynamics and Ion Transport in Inorganic SEI Compounds: LiF and NaF | 양이온 빈자리의 이동 장벽은 LiF에서 0.75 eV, NaF에서 1.08 eV이고, 중성 F 빈자리만 빼면 같은 결함끼리 NaF가 더 높다. |
| `dahbi2016_hard_carbon_pf6_fec_surface_layer_xps` | Dahbi et al. 2016 | Effect of Hexafluorophosphate and Fluoroethylene Carbonate on Electrochemical Performance and the Surface Layer of Hard Carbon for Sodium‐Ion Batteries | NaPF₆/PC에 FEC를 넣은 소듐 하드카본 셀은 용량을 더 잘 지키고 표면의 인 신호가 약해지지만, 막의 두께는 재지 않았다. |
| `michan2016_voltage_dependent_sei_silicon_nmr` | Michan et al. 2016 | Voltage Dependent Solid Electrolyte Interphase Formation in Silicon Electrodes: Monitoring the Formation of Organic Decomposition Products | 리튬 셀 실리콘 전극의 SEI를 ¹³C 표지 고체 NMR로 보니, 용매 EC에서 온 산물 가운데 카보네이트에 붙지 않은 RCH₂O 조각이 가장 많았다. |
| `mogensen2016_sei_solubility_na_vs_li_self_discharge` | Mogensen et al. 2016 | Solubility of the Solid Electrolyte Interphase (SEI) in Sodium Ion Batteries | 소듐 셀은 100 h 쉬는 동안 충전 용량의 75 %를, 리튬 셀은 20 %를 잃었고 원문은 SEI가 녹는 것을 주된 까닭으로 제안했지만 용해도는 재지 않았다. |
| `jin2017_fec_sei_silicon_nmr_dnp_assignment` | Jin et al. 2017 | Identifying the Structural Basis for the Increased Stability of the Solid Electrolyte Interphase Formed on Silicon with the Additive Fluoroethylene Carbonate | 리튬 실리콘 셀에서 FEC의 탄소가 용액에는 VC와 알데하이드로, 전극에는 산소 둘이 붙은 아세탈 탄소로 남는 것을 NMR로 보였다. |
| `ebadi2019_li_metal_carbonate_interface_xps_core_level_dft` | Ebadi et al. 2019 | Insights into the Li-Metal/Organic Carbonate Interfacial Chemistry by Combined First-Principles Theory and X-ray Photoelectron Spectroscopy | 원문은 카보네이트의 에터 탄소와 에터 산소 사이가 끊긴 산물이 리튬 금속의 XPS와 더 잘 맞는다고 결론지었다. |
| `ma2021_sei_dissolution_mitigation_naf_na2co3_solubility` | Ma et al. 2021 | Strategies for Mitigating Dissolution of Solid Electrolyte Interphases in Sodium‐Ion Batteries | 전해질염이 없는 용매에서 NaF와 Na₂CO₃는 리튬 염보다 훨씬 잘 녹고, 그 용해도는 쉬는 소듐 셀의 용량 손실처럼 EC:DEC보다 PC에서 더 크다. |
| `atwi2022_high_throughput_nmr_shift_prediction_liquid_solution` | Atwi et al. 2022 | An automated framework for high-throughput predictions of NMR chemical shifts within liquid solutions | 가장 흔한 배치의 계산 이동은 ²⁵Mg와 ⁷Li 봉우리에 가까웠지만, 유기 분자 100개의 ¹³C 평균 오차는 4.92 ppm이었다. |
| `fei2024_insoluble_inorganic_sei_preformation_dissolution_na_ion` | Fei et al. 2024 | Preformation of Insoluble Solid‐Electrolyte Interphase for Highly Reversible Na‐Ion Batteries | 묽은 0.2 M NaFSI에서 만든 소듐 셀 SEI가 순수한 DME 용매에 50 h 동안 내놓은 Na 농도는 진한 4 M에서 만든 SEI의 3.26 배였다. |
| `hu2024_na_k_alkyl_carbonate_sei_nmr_assignment` | Hu et al. 2024 | Deciphering the Formation and Accumulation of Solid-Electrolyte Interphases in Na and K Carbonate-Based Batteries | 소듐과 칼륨 전지의 SEI(고체 전해질 계면막) 추출액에 에틸 탄산염과 PEO 올리고머가 있고, 올리고머는 전극 없이 에톡사이드와 카보네이트 용매만으로도 생긴다. |
| `chen2026_suppressing_sei_dissolution_stable_sodium_ion` | Chen et al. 2026 | Suppressing Dissolution of Solid Electrolyte Interphase Enables Highly Stable Sodium‐Ion Batteries | NaDFOB를 넣으면 50 h 쉰 Na ∥ Cu 셀의 용량 손실이 줄지만, 그 비 1.36은 흩어짐 안의 수이고 용해도의 비가 아니라고 검토 측은 본다. |
| `lahtinen2026_nabob_tep_additives_formation_protocol_sib` | Lahtinen et al. 2026 | Synergy or interference? The effect of electrolyte additives and formation protocols combined in sodium-ion batteries | NaBOB/TEP 소듐 온전지의 첫 효율은 첨가제보다 건너뛰기 화성이 더 올리고, 200회 뒤에 나은 첨가제는 화성법에 따라 갈린다. |
| `schuster2026_vc_fec_sei_stability_dissolution_sib` | Schuster et al. 2026 | Understanding the stability of the solid electrolyte interphase formed by vinylene carbonate and fluoroethylene carbonate in sodium-ion batteries | 탄소를 입힌 알루미늄 박을 쓴 소듐 모형 셀에서는 VC나 FEC를 2 wt% 넣으면 50 h 쉰 뒤 다시 드는 환원 전하가 오히려 더 많았다. |
