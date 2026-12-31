# 🧂 LITDB — 소듐 이온전지 축 인덱스

> **이 파일은 `tools/litdb/build_index.py` 가 생성한다 — 손으로 고치지 말 것.**
> 소속 = `litdb/topics.json` 의 slug 항목에 주제 태그 `SIB` · digest 55편 · 생성 2026-12-31
> 트랙 허브 = `kb/projects/sib_dft_mlip_track_2026_12_30.md` (소듐 이온전지 음극의 SEI · DFT · MLIP)
> 비교 문서 = `comparison_vs_ours_SIB.md` ('우리 계획과 비교' — 우리 계산은 아직 없다) · 카드 더하는 법 = `litdb/README.md` § 소듐 이온전지 축

왜 따로 두나 — 액체 전해질의 환원 · 소듐 용매화 · SEI 문헌은 황화물 전해질 축에도 DEM 축에도 맞지 않는다.
문헌 수치는 소환값 — 우리 값과 섞지 않는다.

## 연속체 · COMSOL 모형 (반응식 · 매개변수) (10편)

| slug | 논문 | 유형 | digest | 그림 |
|---|---|---|---|---|
| `attia2019_carbon_black_sei_growth_model_experiment_part1` | 카본블랙 (Super P) / 리튬 셀의 2회에서 SEI 로 간 전하는 거의 리튬을 넣을 때 쌓이고, 그 평균 속도는 전류를 따라 는다 (기울기 0.11 ± 0.01). 다만 전류의 '늘 11 %' 는 아니고 C/100 에서 27 % · C/5 에서 12 % 이며 (그림 판독 · 카드 산술), 0.1 V 에 붙잡으면 빼는 | exp | 2026-12-31 | 🖼 28 |
| `chayambuka2022_sib_physics_based_model_part1_parameters` | 하드카본 ∥ NVPF 소듐 셀의 모형 (P2D) 에 넣을 값을 실험으로 뽑은 1부다 (1 M NaPF₆ · EC:PC 무게 1:1 · 첨가제 없음 · 25 °C) — 두께 · 반지름 · EMF · 최대 농도와, GITT 곡선에 모형을 맞춰 뽑은 확산 계수 · 속도 상수. SEI 의 반응 · 두께 · 저항 · 녹음은 값도  | exp | 2026-12-31 | 🖼 46 |
| `chayambuka2022_sib_physics_based_model_part2_validation` | 하드카본 ∥ NVPF 소듐 전지의 등온 P2D 모형 (1 M NaPF₆ EC:PC · 25 °C) — 방전 넷 (1–12 A/m²) 의 셀 전압을 평균 20–48 mV 로 그리지만, D 와 k 를 GITT 값의 2–6 배로 올리고 액체 확산 계수를 1 M 에서 1/4.5 로 내려 다시 맞춘 뒤의 일이고, SEI 의 반응  | continuum | 2026-12-31 | 🖼 64 |
| `das2019_carbon_black_sei_growth_model_kinetics_part2` | 카본 블랙 위 리튬 SEI 의 둘째 사이클 자람 — 전자 전도도를 (SEI 속 Li⁺ 농도)² 로 둔 연속체 모형이 매개변수 한 벌로 C/100–C/5 의 '넣을 때만 자라는' 비대칭을 그려 낸다 (R² 0.67–0.88). 다만 맞춘 실험과 견준 실험이 같고, 인쇄된 식만으로는 그림 6a 의 두 전류의 비와 부호가 되살 | continuum | 2026-12-31 | 🖼 45 |
| `ekstrom2015_sei_capacity_fade_growth_model_graphite_lfp` | 저장과 1C 순환의 용량 손실을 식 하나 (식 20) 로 낸 0차원 SEI 성장 모형 (리튬 · 상용 흑연/LiFePO₄ · 25 와 45 °C) — 온도마다 네 값 (α · J · f · H) 을 맞춰 선을 잘 그리지만, SEI 반응의 평형 전위를 임의로 0 V 에 두어 환원 전위와 반응 속도가 J 하나에, 용매 확산  | continuum | 2026-12-31 | 🖼 48 |
| `landesfeind2021_lipf6_napf6_transport_properties_electrolyte` | NaPF₆ 와 LiPF₆ 를 EC:DEC (부피 1:1 · 25 °C) 에 0.1–2 M 녹여 전도도 · 염의 확산 계수 · 양이온 운반율 · 열역학 인자 넷을 다 잰 논문 — 1 M NaPF₆ 는 8.85 mS/cm · (2.9 ± 0.25) × 10⁻⁶ cm²/s (FEC 5 wt% 든 셀) 이고 운반율은 그림에서 약 | exp+continuum | 2026-12-31 | 🖼 41 |
| `roeder2017_multiscale_sei_film_growth_kmc_continuum` | 흑연 입자 하나의 연속체 모형에 막이 자라는 격자 kMC 를 시간마다 이어 리튬 셀의 첫 충전을 푼 틀이다 — 카드 산술로는 평탄역의 자리를 빌려 온 DFT 장벽 하나 (42.68 kJ/mol) 와 출처 없는 앞 계수가 정하고, 0 V 의 막 두께 32 nm 는 '알맞은 두께가 나오게' 고른 전자 누설 값이 정하며, 그림 | continuum+kMC | 2026-12-31 | 🖼 43 |
| `vonkolzenberg2020_sei_growth_regimes_continuum_model` | 리튬 SEI 가 자라는 빠르기를 '중성 리튬이 전자를 나른다' 는 모형 하나로 풀어, 느린 단계가 반응 (∝ t) → 확산 (∝ √t) → 전기 이동 (충전 ∝ t · 방전 0) 으로 바뀐다고 본다. 충전의 전하는 카본 블랙 실험의 크기를 따라가지만 (C/20 +12 % · C/5 −42 % · 그림 판독) 방전은 0 이 | continuum | 2026-12-31 | 🖼 73 |
| `weng2023_formation_sei_growth_model_multi_reaction` | 포메이션 때 EC 와 VC 의 두 반응이 한 막 (SEI) 을 같이 키우는 0차원 모형 (리튬 · 흑연/NMC622 · 45 °C 셀 하나) — 반응식 두 줄과 매개변수 표를 주지만, 환원 전위 0.8 · 1.35 V 는 문헌에서 옮긴 입력이고 속도 상수와 확산도는 견준 것과 같은 셀 하나에 맞춘 값이라 물성으로 옮기지  | continuum | 2026-12-31 | 🖼 54 |
| `yao2023_sei_nucleation_growth_model_li_ion` | 정전위 전류 봉우리의 모양을 핵 생성 식 넷에 대어 리튬 셀의 SEI 가 어떻게 덮이는지 가른 실험이다 — LiFSI 에서 온 막은 과전위가 클수록 '핵이 한꺼번에 · 옆으로 자람 (2DI)' 에 다가가고 EC 에서 온 막은 2DI 에 가장 가깝다. 다만 눈으로 견준 것이라 몫 · 속도 · 계면 에너지 · 평형 전위의 숫 | mixed | 2026-12-31 | 🖼 42 |

## MLIP · MD (전해질 · 계면) (6편)

| slug | 논문 | 유형 | digest | 그림 |
|---|---|---|---|---|
| `amin2026_distilled_mlip_uma_na_electrolyte_ion_transport` | 큰 분자용 퍼텐셜 (UMA-OMol) 을 염–용매 짝마다의 작은 퍼텐셜 (PaiNN) 로 증류해, 소듐 전해질의 확산 · 전도도 · 점도를 20 ns 씩 돌려 실험과 견준 논문 — 새 DFT 라벨 없이 41 배 빨라지지만 선생의 치우침을 물려받는다. 밀도가 실험보다 6–15 % 높고 점도는 기하 평균 2.1 배이며, 저자 | MLIP | 2026-12-31 | 🖼 62 |
| `avall2020_ligand_exchange_rate_aimd_napf6_pc_solvation` | NaPF₆/PC 의 제일원리 분자동역학 (PBE · 300 K · Na⁺ 4–12 개 · 약 8–9 ps) — Na⁺ 둘레는 분자로 세면 세 농도 모두 다섯이고 (PC 5.2 → 3.4 · PF₆⁻ 0 → 1.6), 용매가 머무는 시간은 정의에 따라 3.3–3.6 · 6–10 · 16–94 ps 로 갈린다. 긴 값은 궤적 | MD | 2026-12-31 | 🖼 53 |
| `batatia2026_mace_polar_1_electrostatic_foundation_mlip` | 떨어진 전하 사이의 끌림과 전체 전하 · 스핀을 식으로 넣은 분자용 공개 퍼텐셜 (MACE-POLAR-1) — 큰 판 (L) 은 고리형 카보네이트 (EC · PC · FEC · VC) 의 밀도를 실험의 −1.1 ~ +3.0 % 로 내지만 사슬형 (DMC · EMC · DEC) 은 +9.4 ~ +10.9 % 높고 [카드 산 | MLIP | 2026-12-31 | 🖼 63 |
| `fasching2026_pet_sol_universal_mlip_solvation_r2scan` | 범용 MLIP 에 용액 자료를 더 학습시킨 PET-SOL — 물 속 Na⁺ 의 첫 껍질 거리 (330 K) 는 상온의 새 X선 값과 0.03 Å 안에서 맞고 (옛 회절보다는 0.05–0.15 Å 짧음), 남은 어긋남 (유기 액체의 밀도 · 점도 · 물의 pKw) 을 저자는 기준 범함수 r²SCAN 쪽으로 돌린다. 카보네이 | MLIP | 2026-12-30 | 🖼 58 |
| `kumar2026_omol25_uma_na_electrolyte_solvation_structure_mlip` | OMol25 로 학습한 MLIP (UMA) 로 돌린 소듐 전해질 MD — 밀도는 실험보다 5–12 % 높지만 줄이 잘 서고, X선 S(Q) 는 글라임 여섯에서만 견줬다. Na⁺ 배위수와 이온쌍 비율은 실험과 숫자로 견준 적이 없는 계산값이다 — Kumar, N. et al. (J. Phys. Chem. Lett. 2026 | MLIP | 2026-12-30 | 🖼 53 |
| `liu2026_sodium_sei_formation_interface_reactor_sampling_mlip` | 소듐 금속 위에서 EC 와 DME 전해질이 깨지는 모습을 100 ns 까지 돌린 반응 퍼텐셜 (qNEP) — EC 는 탄산염과 에틸렌으로 빠르게, DME 는 느리게 깨진다. 다만 전극 전위가 없고 전하는 DFT 와 맞춰 보지 않은 숨은 값이며 스핀을 껐다. DME 쪽의 NaF 는 SI 의 큰 상자에서 처음 약 6 ns 만 | MLIP | 2026-12-30 | 🖼 67 |

## Na⁺ 용매화 (4편)

| slug | 논문 | 유형 | digest | 그림 |
|---|---|---|---|---|
| `cresce2017_na_carbonate_electrolyte_solvation_nmr_raman` | 소듐 카보네이트 전해질의 Na⁺ 용매화를 라만 · 적외선 · 질량 분석 · NMR 과 덩어리 셈으로 본 논문 — DMC 속 Na⁺ 는 '카보닐 산소 약 3.1 + PF₆⁻ 의 F 약 2.5', PC 속은 '5–6' 이라고 적는다. 다만 두 수를 낸 셈은 글에 없고 (붙은 용매 분자를 센 라만은 낮은 쪽 어림이다) 5–6  | exp+DFT | 2026-12-30 | 🖼 40 |
| `liu2020_na_solvation_carbonate_ether_solvents_dft` | Na⁺ 하나에 용매를 하나씩 붙이면 단계 ΔG 는 EC · PC · DEC · DMC · EMC · THF 에서 넷째까지, DOL · DME 에서 셋째까지 음수다 — 다만 바깥 용매도 음이온도 없는 덩어리의 값이라 액체의 배위수가 아니고, 넷째의 부호 (DEC −0.24 · DOL +1.84 · DME +2.72 kcal | DFT | 2026-12-30 | 🖼 46 |
| `monti2020_napf6_natfsi_carbonate_solvation_ion_pairing_raman` | 소듐 전해질 EC:DMC (무게 1:1) 의 Na⁺ 둘레를 라만으로 세면 용매가 0.3 → 1.0 M 에서 3.3–3.5 → 2.8–2.9 개로 줄고, 저자의 띠 나누기와 라만 활성도를 쓰면 EC 와 DMC 가 거의 반반이다. 다만 인쇄된 식만으로는 이 수가 나오지 않고 (용매/염의 비를 곱해야 하는 것으로 읽힌다), 같 | exp+DFT | 2026-12-31 | 🖼 45 |
| `zheng2022_fec_pc_na_solvation_raman_coordination` | FEC 와 PC 를 섞은 1 M NaPF₆ 에서 라만으로 센 Na⁺ 용매화 — FEC 의 배위수는 3.66 (FEC 만) · 1.94 (부피 1:1) · 1.21 (1:4) · 0.66 (1:9) 이고 고전 MD 도 비슷한 수를 낸다. 껍질의 FEC/PC 비를 벌크의 몰 비로 나누면 인쇄된 수로는 0.76 (1:1) ·  | exp+MD | 2026-12-31 | 🖼 48 |

## SEI 의 녹음 · 이온 이동 (7편)

| slug | 논문 | 유형 | digest | 그림 |
|---|---|---|---|---|
| `chen2026_suppressing_sei_dissolution_stable_sodium_ion` | DFOB⁻ 를 0.01 M 넣은 카보네이트 전해질의 셀은 쉰 뒤 용량을 덜 잃는다 — 그러나 '1.36 배' 는 50 h 쉰 뒤 평균 용량 손실의 비 (2.83 ÷ 2.08 µAh · 셀 셋 · 온도 미기재) 이지 용해도의 비가 아니다. 그림의 점으로는 1.28 배이고 두 오차 막대가 겹치며, 막도 재는 전해질도 서로 다 | exp | 2026-12-31 | 🖼 58 |
| `fei2024_insoluble_inorganic_sei_preformation_dissolution_na_ion` | '유기물이 많은 SEI 가 3.26 배 잘 녹는다' 의 3.26 은 막을 만든 구리 전극을 순수한 DME 에 50 h 담근 뒤 나온 Na 농도의 비 (0.2 M-SEI ÷ 4 M-SEI · 시료 셋 · 온도 미기재) 이고, 평형 용해도의 비라는 근거는 원문에 없다 — 1 M NaFSI/DME 셀의 용량 손실로 재면 같은  | exp | 2026-12-31 | 🖼 35 |
| `ma2021_sei_dissolution_mitigation_naf_na2co3_solubility` | NaF 는 PC 에 8.6 · EC:DEC 에 3.1 mg/L, Na₂CO₃ 는 6.6 · 3.6 mg/L 녹는다 (염 없는 용매 · 온도와 오차 미기재 · ICP-OES) — 카드 산술로는 몰로 리튬 염의 19–34 배 (염의 무게로 읽음 · 금속 무게면 8–17) 이고, 두 염이 포화까지 녹아도 같은 논문이 잰 첫 5 | exp | 2026-12-30 | 🖼 42 |
| `mogensen2016_sei_solubility_na_vs_li_self_discharge` | 100 h 쉬는 동안 소듐 셀은 충전 용량의 75 % 를, 리튬 셀은 20 % 를 잃는다 (첫 쉼 · Super P 탄소) — 용해도를 잰 논문이 아니다. 'SEI 가 녹았다' 를 따로 가리키는 자료는 72 h 와 168 h 쉰 소듐 전극의 C 1s HAXPES 하나이고, 녹은 물질의 이름도 농도도 없다 — Mogense | exp | 2026-12-30 | 🖼 28 |
| `schuster2026_vc_fec_sei_stability_dissolution_sib` | VC 나 FEC 를 2 wt% 넣으면 환원 전하가 더 들고 50 h 쉰 뒤에도 더 많이 다시 든다 (탄소 입힌 Al · 0.3 V 까지) — 그러나 용해도를 잰 논문이 아니다. 실린 NaF 3.057 · Na₂CO₃ 3.648 mg/L 는 같은 무리의 2021년 값을 옮긴 것이고, 'SEI 가 더 잘 녹아서' 라는 까닭은 | exp | 2026-12-31 | 🖼 32 |
| `tasaki2010_li_sei_salts_solubility_dmc_ec_dissolution_heat` | 리튬 SEI 염 아홉이 DMC · EC 에 녹는 열 (엔탈피) 을 고전 MD 로 셈했다 — DMC 에서 LiF +16.58 · Li₂CO₃ +31.61 은 흡열, 메틸 탄산 리튬 −3.95 · LiEDC −21.65 kcal/mol 은 발열이다. 잰 용해도의 차례는 실험 오차 안에서 맞지만 차이의 크기는 로그로 10–25 | MD | 2026-12-30 | 🖼 32 |
| `yildirim2015_lif_naf_defect_thermodynamics_ion_migration_sei` | NaF 와 LiF 결정 속에서 이온이 뛰는 장벽 (PBE · NEB) — 양이온 빈자리 V_Na′ 1.08 ↔ V_Li′ 0.75 eV, 끼인 이온의 밀어내기 0.56 ↔ 0.27 eV 로, 중성 F 빈자리만 빼면 같은 결함끼리 NaF 가 0.21–0.33 eV 높다. 다만 표에 인쇄된 전도도 (S/cm) 는 되셈하면 단 | DFT | 2026-12-30 | 🖼 38 |

## 기체 · NMR · XPS · 비교할 실험 (10편)

| slug | 논문 | 유형 | digest | 그림 |
|---|---|---|---|---|
| `atwi2022_high_throughput_nmr_shift_prediction_liquid_solution` | NMR 이동 셈의 절차와 오차 — 고전 MD 로 이온 껍질을 뽑아 DFT 로 차폐를 구한다. 유기 분자 100개 (TMS 기준) 에서 ¹³C 평균 오차가 4.92 ppm 이고 카보닐 (중성 · 열두 탄소) 은 figure-read ≈ 2.0–9.5 ppm 높게 나와 [판독], 절대 이동으로는 카보네이트 C=O 의 2 pp | DFT+MD | 2026-12-31 | 🖼 63 |
| `dahbi2016_hard_carbon_pf6_fec_surface_layer_xps` | 하드카본의 첫 사이클 뒤 표면을 HAXPES 로 보면 NaPF₆/PC 에 FEC 를 넣은 쪽의 인 신호가 준다. 저자는 '더 얇은 막' 으로 읽는다 — 그러나 두께 값이 없어 얇아진 것과 인만 준 것이 안 갈리고, 배정표의 P 1s · O 1s 는 두 줄씩 본문 · 그림과 거꾸로다 — Dahbi 외 (ChemElectro | exp | 2026-12-31 | 🖼 40 |
| `ebadi2019_li_metal_carbonate_interface_xps_core_level_dft` | 리튬 금속 (100) 판 위 카보네이트 넷과 그 분해물의 C 1s · O 1s 를 PBE-D3 로 셈해 XPS 와 견줬다 — 탄산염이 가장 낮은 탄소보다 약 5 eV 높다는 간격은 실험과 맞지만 C–O 탄소는 약 1–2.4 eV 높게 나오고 (판독), 봉우리는 용매마다 다른 탄소를 284.8 eV 에 맞춰 통째로 옮긴 것 | DFT | 2026-12-31 | 🖼 43 |
| `hu2024_na_k_alkyl_carbonate_sei_nmr_assignment` | Na · K 전지 (탄소 음극 · EC/DEC) 의 SEI 를 DMSO-d₆ 로 뽑아 만들거나 산 물질과 ¹H NMR 로 맞댄 논문 — 에틸 탄산 소듐 (3.70 · 1.05 ppm) 과 에틸 카보네이트로 끝나는 PEO 올리고머는 맞았고, 긴 사슬 염 (3.80 ppm) 은 표적을 못 만들어 대용물 (3.74 · 3.76 | exp | 2026-12-31 | 🖼 35 |
| `jin2017_fec_sei_silicon_nmr_dnp_assignment` | FEC 를 넣은 리튬 · 실리콘 나노선 셀의 분해물을 NMR 로 배정한 논문 — 용액에서 VC (¹H 7.77 · ¹³C 132.9 ppm) 와 HC(=O)CH₂OR, 전극에서 산소 둘이 붙은 탄소 (¹³C 103 ppm) 를 잡았다. VC 는 표준 시료와 J 로 묶여 단단하지만, LEDC (¹H 4.30) · 34 pp | exp | 2026-12-30 | 🖼 52 |
| `lahtinen2026_nabob_tep_additives_formation_protocol_sib` | 카보네이트가 아닌 0.35 M NaBOB (소듐 비스(옥살레이토)보레이트) / TEP (트라이에틸 포스페이트) 전해질에 첨가제 다섯을 2 wt% 넣은 소듐 온전지 — 하드카본의 첫 훑기에서 염보다 먼저 환원이 시작하는 것은 DTD (1,3,2-다이옥사싸이올레인 2,2-다이옥사이드 · 글 ≈ 1.5 V ↔ 염의 시작 fig | exp | 2026-12-30 | 🖼 47 |
| `michan2016_voltage_dependent_sei_silicon_nmr` | 리튬 셀의 실리콘/탄소 전극에서 SEI 유기물을 ¹³C 표지와 고체 NMR 로 가른 논문 — 카보네이트의 C=O 가 161 · 160 · 159 ppm 셋으로 갈리고, 161 을 LEDC 로 본 것은 잠정이다. 전압을 바꿔 본 것은 ¹H 뿐이고, 기체로 셈한 리튬 알킬 탄산염의 C=O 는 용액의 잰 값보다 8–15 ppm | exp | 2026-12-30 | 🖼 44 |
| `rapp2026_hard_carbon_gassing_lithiation_sodiation_oems` | 하드카본에서 나오는 기체는 소듐이든 리튬이든 C₂H₄ · H₂ · CO 로 같고, C₂H₄ 와 CO 는 소듐 셀에서 약 0.3 V 낮은 셀 전압에서 나오기 시작한다 — 저자는 이것이 두 금속의 표준 전위 차와 같다는 데서 느린 단계가 양이온에 기대지 않음을 시사한다고 본다. 그림을 같은 잣대 (끝 값의 2–70 %) 로  | exp | 2026-12-30 | 🖼 27 |
| `sharma2026_realtime_gas_evolution_sei_chip_ec_ms_sib` | 하드카본에 소듐을 처음 넣을 때 EC:DMC 전해질은 C₂H₄ 를 가장 많이 내고 diglyme 은 그 1/3 쯤을 낸다 (칩 위 질량 분석) — 저자는 이 기체에서 막의 산물 (SEDC · Na₂CO₃) 과 두께까지 짐작하지만 막을 잰 자료는 없고, C₂H₄ 가 설명하는 전하는 첫 사이클 비가역 전하의 2 % 가 안 된 | exp | 2026-12-31 | 🖼 35 |
| `stottmeister2024_propylene_oxide_formation_alkali_metal_gas` | 소듐 금속을 NaClO₄/PC 에 1 주 담가 두면 프로필렌 옥사이드 (PO) 가 아주 작은 GC–MS 봉우리로 잡히고, 저자는 소금 (NaCl) 층 위에서 PC 조각의 고리가 닫혀 생긴다고 본다 — 다만 그 기전의 핵심 값 −2.56 eV (NaCl(100) · 진공 · 0 K · 전하 중성 판) 는 같은 논문의 표 1 | mixed | 2026-12-30 | 🖼 52 |

## 환원 전위 · 분해 경로 (DFT) (18편)

| slug | 논문 | 유형 | digest | 그림 |
|---|---|---|---|---|
| `alam2025_redox_potential_configuration_ensemble_qmmm_electrolyte` | MD 배치 200 개의 QM/MM 평균 — 수직 값으로는 용매가 PF₆⁻ · BF₄⁻ 보다 전자를 쉽게 받지만 (2–4 eV), 배치 퍼짐이 1.9–2.8 eV 라 EC ↔ PC ↔ TFSI⁻ 의 앞뒤와 종마다의 첨가제 이동 (0.1–0.4 eV) 은 못 가른다 · 전위 (V) 가 아니라 HOMO · LUMO · IP · | DFT+MD | 2026-12-30 | 🖼 46 |
| `bouibes2018_fec_concentration_sei_film_red_moon_na` | FEC 를 1 vol % 넣은 상자에서 유기 이합체가 가장 많고 유기물의 원자당 퍼텐셜 에너지가 가장 낮다 (3 % 와는 구간이 겹침) — 다만 반응 다섯 개를 미리 정해 넣은 모의 (Red Moon) 라 무엇이 먼저 환원되는지는 답하지 않고, 반응 에너지 · 장벽 · 받아들일 확률 · 온도 · 전위가 이 논문에 없다 — | MD | 2026-12-30 | 🖼 38 |
| `debnath2023_ccsdt_li_ec_decomposition_reaction_energy_functional_benchmark` | Li⁺ 곁 EC 의 고리 열림 장벽은 평면 꼴에서 CCSD(T) 로 12.84 kcal/mol 인데 범함수 열일곱은 3.01–17.15 로 흩어진다 — CCSD(T) 기준 EC 여섯 단계의 평균 절대 차로는 M06-2X-D3 1.48 · B2GP-PLYP 1.49 · CAM-B3LYP-D3 1.65 가 앞서지만, 앞자리는 | DFT | 2026-12-30 | 🖼 45 |
| `delp2016_reduction_oxidation_stability_electrolytes_additives_cv_qc` | 리튬 전해질 성분의 계산한 환원 전위 열여덟 줄 ↔ 유리질 탄소 위에서 잰 전위 — LiF 가 떨어지는 (LiPF₆)₂ 1.61 ↔ 1.7 V 와 LiDFOB 1.57 ↔ 1.8 V 는 0.3 V 안이고, FEC 는 0.9 (LiF 없이) 와 2.25 (LiF 가 생김) 사이에 잰 1.4 V 가 놓이며, LiTDI 는 0 | mixed | 2026-12-30 | 🖼 52 |
| `eilmes2022_explicit_hybrid_solvent_ec_reduction_potential` | EC 덩어리를 연속 용매로 감싸면 −EA 와 LUMO 가 무한 크기 외삽에서 −1.90 · −1.94 eV 로 모인다 (저자의 환산 0.5 V vs Li⁺/Li) — 다만 수직 · 고리 닫힘 · 전자 에너지이고, 실제로 셈한 EC 25 개까지는 두 값이 0.17 eV 벌어진 채 계속 내려가며, 'Li⁺ 는 올리고 TFSI | DFT+MD | 2026-12-30 | 🖼 32 |
| `hankins2024_kmc_sei_growth_na_reaction_network` | DFT 로 셈한 값과 빌리거나 가정한 장벽으로 반응 25 단계를 채운 kMC 에서 소듐 SEI 는 거의 Na₂CO₃ (기준 계 끝에서 97%) 로 자라고 NaF 는 한 번도 안 생긴다 — 다만 NaF 0 은 입력한 첫 환원 −1.649 V 가 정한 것이라 같은 저자들이 2026년에 뒤집었고, 두께는 바꿔 본 값 가운데 전 | DFT+kMC | 2026-12-30 | 🖼 53 |
| `hankins2026_edl_autocatalytic_naf_napf6_reduction_kmc` | NaPF₆ 가 Na⁺ 곁에서 전자를 둘 받아 PF₃ + 3 NaF 로 가는 길을 계산해 SEI 의 kMC 에 넣었더니 안쪽 Na₂CO₃ · 바깥 NaF 의 층이 나왔다 — 다만 첫 P–F 가 끊기는 장벽 5.26 kcal/mol 의 전이 상태에는 본문이 까닭으로 든 셋째 Na⁺ 가 없고, 층의 조성은 크기를 조절한 앞 계 | DFT+kMC | 2026-12-30 | 🖼 55 |
| `kim2026_pc_reduction_defective_hard_carbon_na_dft` | 표 2 의 0 을 그래핀 조각 (C₄₈H₁₈) 에 붙은 Na–PC 착물로 읽으면 PC 가 NaCO₃ + C₃H₆ 로 깨지는 1전자 반응은 +4.05 ~ +23.90, Na₂CO₃ + C₃H₆ 로 깨지는 2전자 반응은 −0.36 ~ −44.29 kcal/mol 이다 (B3LYP/6-31G · SMD · ΔG 298.15 K | DFT | 2026-12-30 | 🖼 38 |
| `kumar2016_ec_vc_fec_reduction_na_ion_sei_dft` | EC–Na⁺ 에 전자 하나를 넣는 자유 에너지는 연속 용매 속 −52.65 kcal/mol, C_E–O_C 고리 열림 장벽은 4.50 kcal/mol 이다 — 다만 가장 낮은 상태는 전자가 EC 가 아니라 소듐에 앉은 꼴이고, 첨가제 이합체와 용매화 값은 기체 상태다 — Kumar et al. (Chem. Mater. 2 | DFT | 2026-12-30 | 🖼 34 |
| `li2025_additive_effectiveness_electrostatic_potential_vc_reduction_sib` | 첨가제가 소듐 전지에서도 듣는지를 '전자 하나를 받은 분자의 정전기 퍼텐셜이 Li⁺ 곁과 비슷한가' 로 가르자는 제안 — 네 분자의 판정이 셀 결과와 다 맞지만, 계산을 먼저 하고 셀로 시험했다고 적은 것은 Chl (염소가 든 VC 유도체) 하나뿐이고 VC · DFEC · FEC 는 이미 알려진 결과를 뒤에 설명한 것이다 | mixed | 2026-12-30 | 🖼 57 |
| `liu2017_ec_pc_vc_es_ps_fec_reduction_na_dft` | DFT Research into the Reduction Mechanism for the Solvent/Additive in a Sodium-Ion Battery — Liu et al. (ChemSusChem 2017 · 10 · 786–796) — 여섯 분자의 분해 경로는 자세하지만 전위는 없고, 카보네이트끼리의 1전자 | DFT | 2026-12-30 | 🖼 40 |
| `moshkovich2001_li_na_k_salt_pc_reduction_window_gold_eqcm_ftir` | 같은 PC 에 LiClO₄ · NaClO₄ · KClO₄ 를 녹여 금 전극을 훑으면 PC 환원은 세 염을 묶어 '−1.5 V 아래' (Ag 줄 · Li/Li⁺ 로 약 1.5 V) 로만 적힌다 — 이온마다의 PC 환원 개시를 가른 값은 없다. 갈리는 것은 물로 배정된 봉우리 (Li −1.5 ↔ Na 약 −2 V · K 는  | exp | 2026-12-30 | 🖼 38 |
| `okuno2016_fec_reductive_decomposition_lif_glue_dft` | 리튬 전해질 (EC 31 + FEC 하나) 의 제일원리 분자동역학에서 전자 하나를 받은 FEC 는 카보닐 쪽 C–O 와 C–F 가 함께 끊겨 F⁻ 를 내놓는다 — Li⁺ 가 고리 산소 O_F 곁이면 장벽 1.8 kcal/mol 이고 카보닐 산소 끝이면 2.3 Å 에서 7.7 까지 오르기만 한다 (PBE · 353 K ·  | DFT+MD | 2026-12-30 | 🖼 48 |
| `peljo2018_homo_lumo_misconception_electrolyte_redox_window` | HOMO · LUMO 는 전해질의 산화 · 환원 전위가 아니다 — 옮겨 온 계산값으로 EC 의 HOMO −10.51 eV 는 홀로 산화되는 전위 7.87 V (절대 눈금) 와 2.64 eV, 산화가 실제로 일어난다는 곳과 약 4 eV 어긋난다 · 다만 카보네이트의 숫자는 산화 쪽뿐이고 LUMO ↔ 환원 전위의 카보네이트  | review | 2026-12-30 | 🖼 25 |
| `purushotham2016_fec_dfec_pc_reduction_na_smd_dft` | Na⁺ 곁의 PC · FEC · DFEC 가 전자를 하나 받은 뒤 첫 고리 열림 장벽은 FEC 7.05 (카보닐 쪽 C–O) < PC 11.70 < DFEC 15.13 kcal/mol (둘 다 알킬 쪽 C–O · DFEC 는 출발 상태의 꼴도 다름 · B3LYP · 기체 ΔE) — 첨가제 둘이 PC 보다 먼저 환원된다는  | DFT | 2026-12-30 | 🖼 39 |
| `tasaki2005_carbonate_reduction_li_edc_pdc_dft_md` | Solvent Decompositions and Physical Properties of Decomposition Compounds in Li-Ion Battery Electrolytes Studied by DFT Calculations and Molecular Dynamics Simulations — Tasaki (J. | DFT+MD | 2026-12-30 | 🖼 59 |
| `wu2023_edl_multicomponent_electrolyte_reduction_sei_li` | 카보네이트 리튬 전해질에서는 그래핀에 음전하를 많이 줄수록 그 앞 10 Å 안에 Li⁺ 가 붙은 덩어리가 늘어 평균 환원 전위가 0.79 → 1.02 V (FEC 를 넣으면 0.81 → 1.09 V vs Li⁺/Li · 그림에서 읽은 값) 로 오른다 — 다만 종마다의 전위는 전기장 없이 셈한 값 하나를 다섯 전하에 같이  | DFT+MD | 2026-12-30 | 🖼 45 |
| `zhang2022_redox20_li_battery_solvent_redox_potential_functional_benchmark` | 맨 용매 분자의 한 전자 환원 전위를 CCSD(T) 급 합성 방법 (WMS) 에 맞대면 M08-HX 가 산화 · 환원 평균에서 가장 가깝다 (AMUE 0.20 V · 환원 열 분자만은 N12 0.14 · M08-HX 0.25 V · 35 범함수) — 다만 환원 오차의 대부분은 음이온의 구조가 중성과 거의 같은 다섯 분자에 | DFT | 2026-12-30 | 🖼 34 |
