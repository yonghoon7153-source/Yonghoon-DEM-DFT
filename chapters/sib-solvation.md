# Na⁺ 용매화 · MLIP

SIB · 소듐 이온전지 · 장 `sib-solvation` · 논문 10편 · 읽기 카드 10편

> 카보네이트 · 에테르 용매가 Na⁺를 둘러싸는 구조와 세기, 전해질과 계면을 계산하는 MLIP · MD.

## 장 서문 — 농도가 오르면 Na⁺ 곁의 용매가 줄지만 그 수는 세는 법마다 다르다

*읽기 카드 10편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-31*

여기 모인 논문들은 소듐 전해질에서 Na⁺를 둘러싼 껍질에 용매와 음이온이 몇 개나 드는지, 계산이 그 껍질과 액체를 얼마나 맞히는지, 그 전해질이 전극에 닿으면 어떻게 되는지를 묻는다. [근거: Cresce et al. 2017 (`cresce2017_na_carbonate_electrolyte_solvation_nmr_raman`); Åvall · Johansson 2020 (`avall2020_ligand_exchange_rate_aimd_napf6_pc_solvation`); Monti et al. 2020 (`monti2020_napf6_natfsi_carbonate_solvation_ion_pairing_raman`); Zheng et al. 2022 (`zheng2022_fec_pc_na_solvation_raman_coordination`); Kumar et al. 2026 (`kumar2026_omol25_uma_na_electrolyte_solvation_structure_mlip`); Liu et al. 2026 (`liu2026_sodium_sei_formation_interface_reactor_sampling_mlip`)]

염이 짙어지면 용매가 나가고 음이온이 들어온다는 방향은 라만 분광과, 힘을 걸음마다 양자 계산으로 구하는 제일원리 분자 동역학(AIMD)에서 같지만, 몇 개인지는 분자를 세느냐 원자를 세느냐, 무엇으로 재느냐에 따라 갈린다. [근거: Åvall · Johansson 2020 (`avall2020_ligand_exchange_rate_aimd_napf6_pc_solvation`); Monti et al. 2020 (`monti2020_napf6_natfsi_carbonate_solvation_ion_pairing_raman`)]

양자 계산의 에너지와 힘을 배운 기계 학습 퍼텐셜(MLIP)로 돌린 소듐 전해질은 밀도가 실험보다 높게 나오고, 이 장의 카드 가운데 MLIP이 낸 Na⁺ 둘레의 거리를 실험값과 맞댄 것은 물 속의 계산뿐이다. [근거: Amin et al. 2026 (`amin2026_distilled_mlip_uma_na_electrolyte_ion_transport`); Fasching et al. 2026 (`fasching2026_pet_sol_universal_mlip_solvation_r2scan`); Kumar et al. 2026 (`kumar2026_omol25_uma_na_electrolyte_solvation_structure_mlip`)]

### 용매가 몇 개 붙나

무엇을 세느냐에 따라 Na⁺ 곁의 수는 크기도, 농도를 따라 움직이는 방향도 달라진다. 소듐염 NaPF₆를 녹인 프로필렌 카보네이트(PC)를 AIMD로 돌린 Åvall 2020에서는, 염이 짙어지면서 Na⁺ 곁의 PC 분자가 5.2개에서 3.4개로 줄었지만 산소와 F 원자로 센 배위수는 5.7개에서 7.0개로 늘었다. 합친 분자 수는 세 농도 모두 다섯쯤이어서, F를 둘쯤 대는 음이온 PF₆⁻가 PC의 빈자리를 채웠다고 검토 측은 읽는다. Monti 2020이 에틸렌 카보네이트(EC)와 다이메틸 카보네이트(DMC)를 섞은 용매를 라만으로 재자 붙은 용매는 셋 안팎이었고, 원문은 짙어지면 EC가 DMC보다 두 배쯤 빨리 줄어든다고 적었다. 실험 쪽 수에는 빈 곳이 있어, 이 라만 값에는 오차가, Cresce 2017이 DMC에서 산소와 F를 함께 세어 적은 배위수에는 농도와 셈한 법이 실려 있지 않다고 검토 측은 지적한다. [근거: Cresce et al. 2017 (`cresce2017_na_carbonate_electrolyte_solvation_nmr_raman`); Åvall · Johansson 2020 (`avall2020_ligand_exchange_rate_aimd_napf6_pc_solvation`); Monti et al. 2020 (`monti2020_napf6_natfsi_carbonate_solvation_ion_pairing_raman`)]

Na⁺ 하나에 용매 몇 분자만 붙인 덩어리 계산의 답은 바깥 용매와 음이온이 빠져 있어 액체의 배위수가 아니고, 계산끼리도 갈린다. Liu 2020은 밀도범함수이론(DFT)으로 셈한 단계 ΔG(분자를 하나 더 붙일 때의 자유 에너지 변화)가 음수면 붙는다고 보았고, 카보네이트 다섯 가지는 넷째까지, 에터 세 가지는 셋째나 넷째까지 음수였다. 다섯째를 막는 것은 엔트로피라고 검토 측은 본다. Monti 2020은 결합 에너지로 견주어 다섯이나 여섯이 낫다고 적었지만, 검토 측은 이 에너지에 온도도, 용매를 비틀고 모으는 값도 들어 있지 않아 근거가 약하다고 본다. 넷이라는 답도 굳지 않아, EC의 넷째가 Liu 2020에서는 −5.40 kcal/mol인데 같은 반응을 범함수 B3PW91로 푼 Kumar 2016(이 장에는 없는 논문)에서는 +10.23 kcal/mol이다. [근거: Liu et al. 2020 (`liu2020_na_solvation_carbonate_ether_solvents_dft`); Monti et al. 2020 (`monti2020_napf6_natfsi_carbonate_solvation_ion_pairing_raman`)]

### 음이온은 언제 닿나

염이 짙을수록 음이온이 Na⁺에 더 많이 닿는다는 방향은 계산과 실험이 같다. Åvall 2020의 AIMD에서 Na⁺ 하나에 붙은 PF₆⁻는 가장 묽은 PC 용액의 0.0개에서 가장 짙은 용액의 1.6개로 늘었다. Monti 2020이 잰 EC와 DMC의 혼합 용매에서도, 소듐염 NaTFSI의 음이온 TFSI⁻가 Na⁺에 닿은 수는 농도가 오르며 0.11에서 0.21로 늘었다. 어느 음이온이 더 잘 닿는지는 엇갈린다. Kumar 2026의 MLIP 계산은 에터인 다이메톡시에테인(DME)에서 PF₆⁻가 TFSI⁻보다 많이 닿는다고 예측했지만, Monti 2020은 앞의 혼합 용매에서 이온이 풀린 정도를 왈덴 그림으로 견주어 NaPF₆가 NaTFSI보다 더 풀린다고 적었다. [근거: Åvall · Johansson 2020 (`avall2020_ligand_exchange_rate_aimd_napf6_pc_solvation`); Monti et al. 2020 (`monti2020_napf6_natfsi_carbonate_solvation_ion_pairing_raman`); Kumar et al. 2026 (`kumar2026_omol25_uma_na_electrolyte_solvation_structure_mlip`)]

PC에서 PF₆⁻와 닿은 Na⁺는 일부라는 답과 거의 전부라는 답으로 갈린다. Cresce 2017은 NaPF₆가 PC에서 리튬염 LiPF₆와 비슷하게 풀린다고 보았고, 맞닿은 이온쌍과 떨어진 이온쌍의 자유 에너지 차도 DFT로 0.1 kcal/mol뿐이었다. Åvall 2020의 AIMD는 1.1 M에서 Na⁺ 하나에 PF₆⁻가 0.5 ± 0.2개 붙는다고 냈고, Kumar 2026이 MLIP으로 돌린 분자 동역학(MD)은 거의 모든 Na⁺가 PF₆⁻와 닿는다고 예측했다. 검토 측은 앞의 수가 약 8–9 ps의 짧은 궤적에서 처음 배치를 물려받은 값일 수 있고, 뒤의 예측은 어느 실험으로도 점검되지 않았다고 본다. DMC에서는 Cresce 2017과 Kumar 2026이 모두 거의 모든 Na⁺가 PF₆⁻와 닿는다고 했지만, Cresce 2017이 근거로 든 PF₆⁻의 적외선 띠를 Monti 2020은 EC와 섞은 DMC에서 이온쌍의 것으로 또렷이 가르지 못했다. [근거: Cresce et al. 2017 (`cresce2017_na_carbonate_electrolyte_solvation_nmr_raman`); Åvall · Johansson 2020 (`avall2020_ligand_exchange_rate_aimd_napf6_pc_solvation`); Monti et al. 2020 (`monti2020_napf6_natfsi_carbonate_solvation_ion_pairing_raman`); Kumar et al. 2026 (`kumar2026_omol25_uma_na_electrolyte_solvation_structure_mlip`)]

### 무엇을 얼마나 붙드나

덩어리 계산과 기체 이온이 낸 용매의 차례는 섞은 액체에서 아직 확인되지 않았다. Liu 2020의 덩어리 계산은 고리형 카보네이트, 사슬형 카보네이트, 에터의 차례로 세게 붙는다고 했지만, Monti 2020이 라만으로 낸 고리형 EC와 사슬형 DMC의 비는 띠를 나눈 방식에 걸려 있다고 검토 측은 지적한다. Cresce 2017은 용액을 기체 이온으로 날려 재는 전기분무 질량 분석(ESI-MS)에서 PC가 EC를 앞선다고 읽었지만, 액체를 잰 ¹⁷O 핵자기 공명(NMR)의 카보닐 신호에는 그 차가 보이지 않았다. Zheng 2022는 플루오로에틸렌 카보네이트(FEC)와 PC를 섞은 액체의 라만에서 FEC의 용매화 힘이 PC보다 약하다고 적었다. 그러나 검토 측이 껍질의 FEC/PC 비를 액체의 비로 나눈 값은 띠를 가르는 방식에 따라 부피비 1:1에서 0.6–1.3, 1:4에서 0.9–2.6으로 퍼져, 조성 그대로 붙었다는 뜻의 1을 둘 다 걸친다. [근거: Cresce et al. 2017 (`cresce2017_na_carbonate_electrolyte_solvation_nmr_raman`); Liu et al. 2020 (`liu2020_na_solvation_carbonate_ether_solvents_dft`); Monti et al. 2020 (`monti2020_napf6_natfsi_carbonate_solvation_ion_pairing_raman`); Zheng et al. 2022 (`zheng2022_fec_pc_na_solvation_raman_coordination`)]

Na⁺는 Li⁺보다 용매를 멀리 두지만, 더 많이 붙이고 더 빨리 바꾸는지는 방법과 용매에 따라 갈린다. Cresce 2017의 DFT에서 이온과 카보네이트 산소의 거리는 Na⁺가 2.4–2.5 Å으로 Li⁺의 1.9 Å보다 길다. 배위수는 Åvall 2020의 PC에서 Na⁺가 Li⁺보다 컸지만, Cresce 2017은 라만으로 센 사슬 카보네이트의 수가 두 이온에서 비슷하다고 읽었다. 용매가 머무는 시간은 Fasching 2026이 계산한 물과 Åvall 2020의 아세토나이트릴(ACN)에서 Na⁺ 쪽이 짧았고, PC에서는 방법마다 방향이 달랐다. 같은 1.1 M NaPF₆/PC에서도 PC가 머무는 시간은 정의에 따라 3.5 ps에서 16.5 ps까지 갈리고, 긴 쪽은 궤적 밖으로 이은 어림이라고 검토 측은 본다. [근거: Cresce et al. 2017 (`cresce2017_na_carbonate_electrolyte_solvation_nmr_raman`); Åvall · Johansson 2020 (`avall2020_ligand_exchange_rate_aimd_napf6_pc_solvation`); Fasching et al. 2026 (`fasching2026_pet_sol_universal_mlip_solvation_r2scan`)]

### MLIP은 어디까지 맞나

분자 계산 자료를 배운 MLIP은 소듐 전해질의 밀도를 실험보다 높은 쪽으로 고르게 치우쳐 낸다. Kumar 2026에서 무기 결정을 배운 두 모델은 여러 계에서 계산 상자가 깨졌고, 분자 자료를 배운 UMA는 밀도를 약 8.5 % 높게 내면서도 실험값과 한 직선 위에 모았다. Amin 2026이 UMA를 선생으로 삼아 가르친 작은 모델은 41배 빨랐지만 그 치우침도 물려받았다. 까닭을 두고 Kumar 2026은 지나친 분산력 항과 빠진 장거리 상호작용을, 이온 없는 유기 액체에서 같은 치우침을 본 Fasching 2026은 학습의 기준인 밀도 범함수 r²SCAN을 들었다. 장거리 정전기를 식으로 넣은 Batatia 2026의 모델은 이온 없는 액체의 밀도를 대조 모델보다 잘 맞혔지만, 사슬형 카보네이트 셋은 검토 측의 셈으로 여전히 +9.4 ~ +10.9 % 무겁게 냈다. [근거: Amin et al. 2026 (`amin2026_distilled_mlip_uma_na_electrolyte_ion_transport`); Batatia et al. 2026 (`batatia2026_mace_polar_1_electrostatic_foundation_mlip`); Fasching et al. 2026 (`fasching2026_pet_sol_universal_mlip_solvation_r2scan`); Kumar et al. 2026 (`kumar2026_omol25_uma_na_electrolyte_solvation_structure_mlip`)]

이 장의 카드 가운데 MLIP이 낸 Na⁺ 둘레의 거리를 실험값과 맞댄 것은 Fasching 2026의 물 속 계산뿐이고, 새 X선 값과 0.03 Å 안에서 맞았다. Kumar 2026의 UMA는 사슬 에터 네 계에서 X선 산란으로 얻는 구조 인자 S(Q)를 세 모델 가운데 실험에 가장 가깝게 냈지만, 검토 측은 이것이 배위수까지 맞는다는 말은 아니라고 본다. 점도는 더 크게 어긋나, Amin 2026의 작은 모델이 낸 값은 소듐 열다섯 계와 리튬 한 계의 기하 평균으로 실험의 2.1 배였고 원문은 높은 밀도 탓일 것 같다면서도 증명은 아니라고 적었다. 이 계산에서 카보네이트는 PC 하나뿐이며, 검토 측은 PC를 결과가 가장 나쁜 용매로 꼽는다. 전도도는 진한 아홉 계 가운데 일곱이 실험의 두 배 안에 들었는데, 검토 측은 느린 이온과 약하게 나온 이온끼리의 묶임이 서로 지운 몫이 있다고 본다. [근거: Amin et al. 2026 (`amin2026_distilled_mlip_uma_na_electrolyte_ion_transport`); Fasching et al. 2026 (`fasching2026_pet_sol_universal_mlip_solvation_r2scan`); Kumar et al. 2026 (`kumar2026_omol25_uma_na_electrolyte_solvation_structure_mlip`)]

### 전극에 닿으면

껍질의 용매가 전극의 성적을 가르는지는 두 연구의 말이 다르다. Zheng 2022에서는 FEC를 늘리자 라만으로 센 FEC 배위수가 0.66에서 3.66으로, 소듐을 입혔다 벗기는 Na/Cu 셀의 평균 효율이 77.34 %에서 95.12 %로 함께 올랐다. 원문은 부피비가 아니라 FEC 배위수를 잣대로 보고 효율이 좋아지는 문턱을 어림했지만, 검토 측은 효율이 뚜렷이 낮은 점이 하나뿐이라 근거가 얇다고 본다. Cresce 2017은 용매 선호와 하드카본‖Na 셀의 성능이 잘 맞지 않는다며, 전해질이 깨지며 생기는 고체 전해질 계면막(SEI)에서 Na⁺ 용매화의 몫이 리튬보다 작을 수 있다고 맺었다. 검토 측은 이 말도 SEI를 분석하지 않아 가능성으로만 읽으며, 앞의 결과는 소듐 금속의 것이라 하드카본으로 바로 옮기지 말라고 적었다. [근거: Cresce et al. 2017 (`cresce2017_na_carbonate_electrolyte_solvation_nmr_raman`); Zheng et al. 2022 (`zheng2022_fec_pc_na_solvation_raman_coordination`)]

소듐 금속 위에서는 EC가 DME보다 훨씬 빨리 깨진다는 것이 Liu 2026의 계산이다. 깨지는 장면까지 배운 MLIP으로 1 M NaPF₆를 넣은 350 K 상자를 돌리자, EC는 수백 ps 안에 주로 탄산 이온과 에틸렌으로 깨졌다. DME는 거의 그대로 남았고 염의 PF₆⁻가 먼저 깨졌다. 실험에서도 EC 전해질에 소듐 조각을 넣었을 때 나온 탄화수소 기체의 58.6 %가 에틸렌이었다. 검토 측은 전극 전위가 들어 있지 않고 스핀을 끈 계산이라, 산물의 종류는 옮겨도 되지만 반응의 빠르기는 옮기면 안 된다고 본다. [근거: Liu et al. 2026 (`liu2026_sodium_sei_formation_interface_reactor_sampling_mlip`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| PC 속 Na⁺ 곁 PC 분자 (AIMD, 1.1 M) | 4.6 ± 0.4 | Åvall · Johansson 2020 (`avall2020_ligand_exchange_rate_aimd_napf6_pc_solvation`) |
| PC 속 Na⁺ 배위수 (O와 F 원자, 1.1 M) | 6.0 ± 0.6 | Åvall · Johansson 2020 (`avall2020_ligand_exchange_rate_aimd_napf6_pc_solvation`) |
| EC:DMC 용매화 수 (라만, 0.3–1.0 M) | 3.49 · 3.35 · 2.89 | Monti et al. 2020 (`monti2020_napf6_natfsi_carbonate_solvation_ion_pairing_raman`) |
| DMC 속 Na⁺ 배위수 (산소 + F) | 약 3.1 + 약 2.5 | Cresce et al. 2017 (`cresce2017_na_carbonate_electrolyte_solvation_nmr_raman`) |
| Na⁺의 FEC 배위수 (라만, FEC/PC 1:4) | 1.21 | Zheng et al. 2022 (`zheng2022_fec_pc_na_solvation_raman_coordination`) |
| 물 속 Na⁺와 산소의 거리 (330 K) | 2.35 ± 0.01 Å | Fasching et al. 2026 (`fasching2026_pet_sol_universal_mlip_solvation_r2scan`) |
| UMA 밀도가 실험보다 높은 폭 (평균) | 약 8.5 % | Kumar et al. 2026 (`kumar2026_omol25_uma_na_electrolyte_solvation_structure_mlip`) |
| UMA를 줄인 모델의 점도 (열여섯 계, 실험 대비) | 2.1배 | Amin et al. 2026 (`amin2026_distilled_mlip_uma_na_electrolyte_ion_transport`) |

### 아직 열린 문제

- EC가 든 카보네이트 액체에서 Na⁺ 곁에 용매가 몇 개 붙는지는 아직 모른다. EC와 DMC의 혼합 용매를 잰 라만의 수를 검토 측은 절대 배위수로 보지 않고, 이 장의 카드 가운데 EC가 든 액체의 배위수를 분자 동역학으로 낸 것은 없다. 우리 소듐 환원 계산은 아직 값이 없으며, 용매 수를 넷으로 못박지 않고 수마다 풀어 견준다. [근거: Liu et al. 2020 (`liu2020_na_solvation_carbonate_ether_solvents_dft`); Monti et al. 2020 (`monti2020_napf6_natfsi_carbonate_solvation_ion_pairing_raman`); Fasching et al. 2026 (`fasching2026_pet_sol_universal_mlip_solvation_r2scan`); Kumar et al. 2026 (`kumar2026_omol25_uma_na_electrolyte_solvation_structure_mlip`)]
- PC에서 PF₆⁻가 Na⁺에 얼마나 닿는지는 정해지지 않았다. 계산 상자의 Na⁺는 Åvall 2020이 4–12개, 검토 측이 되셈한 Kumar 2026의 1 M 상자가 17개뿐이고, Kumar 2026은 상자 크기를 바꿔 보지 않았다. 그래서 우리가 환원을 계산할 Na⁺ 덩어리는 PF₆⁻를 넣은 것과 뺀 것을 나란히 두고 용매마다 견주는 편이 안전하다. [근거: Cresce et al. 2017 (`cresce2017_na_carbonate_electrolyte_solvation_nmr_raman`); Åvall · Johansson 2020 (`avall2020_ligand_exchange_rate_aimd_napf6_pc_solvation`); Kumar et al. 2026 (`kumar2026_omol25_uma_na_electrolyte_solvation_structure_mlip`)]
- 섞은 액체에서 Na⁺가 PC, EC, FEC 가운데 무엇을 고르는지는 답이 없다. Cresce 2017은 NMR이 시간과 부피의 평균이라 선호의 자취가 지워졌을 수 있다고 유보했고, 이 장의 카드 가운데 EC와 PC를 섞은 액체를 돌린 계산도 없다. 우리 계산값도 아직 없지만, FEC/PC 1:1과 1:4를 돌리면 껍질의 비를 액체의 비로 나눈 값을 검토 측이 낸 범위와 견줄 수 있다. [근거: Cresce et al. 2017 (`cresce2017_na_carbonate_electrolyte_solvation_nmr_raman`); Zheng et al. 2022 (`zheng2022_fec_pc_na_solvation_raman_coordination`)]
- 장거리 정전기를 넣으면 소듐 전해질의 이온쌍과 전도도가 나아지는지는 모른다. 이온 한 쌍을 떼어 보면 6 Å에서 힘을 끊는 모델이 먼 끌림을 놓친다는 것은 Amin 2026과 Batatia 2026이 저마다 보였다. 그러나 Batatia 2026은 소듐 염 용액을 돌리지 않았고, Kumar 2026이 장거리 모델을 견준 것은 NaPF₆를 DME에 녹인 한 계의 S(Q)다. [근거: Amin et al. 2026 (`amin2026_distilled_mlip_uma_na_electrolyte_ion_transport`); Batatia et al. 2026 (`batatia2026_mace_polar_1_electrostatic_foundation_mlip`); Kumar et al. 2026 (`kumar2026_omol25_uma_na_electrolyte_solvation_structure_mlip`)]

### 먼저 읽을 논문

1. Cresce et al. 2017 (`cresce2017_na_carbonate_electrolyte_solvation_nmr_raman`) — Na⁺ 둘레를 여러 분광으로 직접 재면서, 배위수가 무엇을 센 값인지부터 따지게 한다.
2. Monti et al. 2020 (`monti2020_napf6_natfsi_carbonate_solvation_ion_pairing_raman`) — 농도를 바꿔 가며 라만과 점도, 전도도를 함께 재어, 껍질의 변화를 액체의 물성과 나란히 볼 수 있다.
3. Åvall · Johansson 2020 (`avall2020_ligand_exchange_rate_aimd_napf6_pc_solvation`) — 같은 계산 상자에서 이웃을 분자와 원자로 따로 세고 머무는 시간도 세 가지로 셈해, 정의가 답을 어떻게 바꾸는지 보여 준다.
4. Kumar et al. 2026 (`kumar2026_omol25_uma_na_electrolyte_solvation_structure_mlip`) — 소듐 전해질을 MLIP으로 돌리고 밀도와 S(Q)를 실험과 맞대어, 확인된 값과 예측을 가르는 보기를 준다.
5. Amin et al. 2026 (`amin2026_distilled_mlip_uma_na_electrolyte_ion_transport`) — 큰 MLIP을 작은 모델로 옮겨 점도와 전도도까지 실험과 견주고, 맞은 값에도 오차가 서로 지운 몫이 있는지 따지게 한다.

## 이 장의 논문 (10편)

| digest | 저자 · 연도 | 제목 | 한 줄 결론 |
|---|---|---|---|
| `cresce2017_na_carbonate_electrolyte_solvation_nmr_raman` | Cresce et al. 2017 | Solvation behavior of carbonate-based electrolytes in sodium ion batteries | 원문은 DMC 속 Na⁺가 카보닐 산소 약 3.1과 PF₆⁻의 F 약 2.5에 둘러싸이고, PC 속에서는 배위수가 5–6이라고 적었다. |
| `avall2020_ligand_exchange_rate_aimd_napf6_pc_solvation` | Åvall · Johansson 2020 | A novel approach to ligand-exchange rates applied to lithium-ion battery and sodium-ion battery electrolytes | NaPF₆/PC에서 Na⁺ 둘레의 분자는 세 농도 모두 다섯쯤이고, 10 : 1에서 PC가 머무는 시간은 정의에 따라 3.5, 8.5, 16.5 ps로 갈린다. |
| `liu2020_na_solvation_carbonate_ether_solvents_dft` | Liu et al. 2020 | A theoretical study on Na⁺ solvation in carbonate ester and ether solvents for sodium-ion batteries | 소듐 이온 하나에 용매를 하나씩 붙인 덩어리에서 자유 에너지는 카보네이트면 넷째까지, 에터면 셋째나 넷째까지 내려간다. |
| `monti2020_napf6_natfsi_carbonate_solvation_ion_pairing_raman` | Monti et al. 2020 | Towards standard electrolytes for sodium-ion batteries: physical properties, ion solvation and ion-pairing in alkyl carbonate solvents | EC:DMC 소듐 전해질을 라만으로 재면 농도가 오를수록 Na⁺에 붙은 용매가 줄고, EC가 DMC보다 두 배쯤 빨리 줄어든다. |
| `zheng2022_fec_pc_na_solvation_raman_coordination` | Zheng et al. 2022 | Deciphering the Role of Fluoroethylene Carbonate towards Highly Reversible Sodium Metal Anodes | 라만으로 센 Na⁺의 FEC 배위수는 FEC/PC 1:9의 0.66에서 FEC만 쓴 전해질의 3.66으로 늘고, 소듐 금속 셀의 효율도 함께 올랐다. |
| `amin2026_distilled_mlip_uma_na_electrolyte_ion_transport` | Amin et al. 2026 | Distilling Large-Scale Machine Learning Interatomic Potentials to Predict Long-Timescale Electrolyte Transport Properties | 큰 퍼텐셜 UMA-OMol을 작은 모델로 증류하면 소듐 전해질을 41배 빠르게 계산하지만, 높은 밀도를 물려받고 점도도 실험보다 높게 나온다. |
| `batatia2026_mace_polar_1_electrostatic_foundation_mlip` | Batatia et al. 2026 | MACE-POLAR-1: A Polarisable Electrostatic Foundation Model for Molecular Chemistry | 장거리 끌림을 식으로 넣자 멀리 뗀 NaCl이 DFT를 따라갔고 큰 판의 액체 밀도 오차도 네 모델 가운데 가장 작았지만, 소듐 용액은 시험하지 않았다. |
| `fasching2026_pet_sol_universal_mlip_solvation_r2scan` | Fasching et al. 2026 | Universal machine-learning potentials for solvation chemistry with r$^2$SCAN accuracy | 용액을 더 배운 PET-SOL-S는 물 속 Na⁺의 첫 껍질 거리를 새 X선 값과 0.03 Å 안에서 맞혔고, 원문은 남은 어긋남을 범함수 r²SCAN에 돌린다. |
| `kumar2026_omol25_uma_na_electrolyte_solvation_structure_mlip` | Kumar et al. 2026 | Prediction and Experimental Verification of Electrolyte Solvation Structure from an OMol25-Trained Interatomic Potential | 분자 자료로 학습한 UMA는 소듐 전해질의 밀도를 실험보다 5–12 % 높게, 그러나 고르게 냈고, Na⁺ 배위수는 실험과 숫자로 견주지 않은 계산값이다. |
| `liu2026_sodium_sei_formation_interface_reactor_sampling_mlip` | Liu et al. 2026 | Unveiling Mechanisms of SEI Formation and Sodium Loss in Sodium Batteries via Interface Reactor Sampling | 소듐 금속에 닿은 EC 전해질은 탄산염과 에틸렌으로 빠르게 깨지고, DME는 느리게 깨지며 처음에만 NaF가 앞선다. |
