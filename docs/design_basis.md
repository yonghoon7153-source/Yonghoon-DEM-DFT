# 근거 지도 — 우리가 쓰는 값 · 방법 ↔ 우리 논문 서랍

> 1저자 2026-12-24 *"앞으로의 작업물들이 그런 논문들의 레퍼런스 등으로 진행될 수 있게 하자"*.  계산을 설계할 때 여기서 시작한다 (쓰는 법 = 스킬 `litdb-first`).
> 논문 가지 판 `fd7f11038` (2026-12-24 · 903 편).  숫자의 원문 줄 = `docs/design_basis_quotes.tsv` — 검사기 (규칙 P) 가 글자까지 견준다.  L = digest 줄 번호 (`python3 scripts/litdb_sync.py --line <이름> <줄>`).
> **읽는 법**: 판정은 다섯 — 맞음 · 범위 안 · 다름 · 문헌끼리 갈림 · 근거 없음.  '근거 없음' 은 틀렸다는 뜻이 아니라 말해 주는 논문이 없다는 뜻이다.  '읽는 중' 은 아직 논문을 다 보지 않은 줄이다.
> **표지**: [1.64] · [1.86] = 기공을 셀 때 쓴 전해질 밀도 (g/cm³).  누른 채 = 압력이 걸린 동안 · 뺀 뒤 = 압력을 놓은 뒤 다이 안 · 꺼낸 뒤 = 다이 밖.  [판독] = 그림에서 읽음 · [셈] = 우리 또는 카드가 셈함.

## 1. 순수 전해질만 누르기 (단계 ③ · 2026-12-24 부터 도는 중 · 봉인 = 바꾸지 않는다)

| 번호 | 우리가 쓰는 것 | 문헌 (값 · 조건 · 논문) | 무시하면 | 판정 · 할 일 |
|---|---|---|---|---|
| P1 | 순수 전해질 기공 11.5 % (창 10–13) · 300 MPa 로 누른 채 · [1.64] | 누른 채: 12.9 · 16.0 · 22.5 · 26.3 % [1.86 으로 봄 · 판독] (알갱이 40 · 20 · 11 · 4 µm · `faka2026_particle_size_consolidation_strain_lpscl` L85), 7.6 % (`miss2026_insitu_conductivity_porosity_pressure_compaction` L129 · 조성 다름).  뺀 뒤 5.7–11.1 % [1.64 · 셈] (`cho2026_pore_network_homogeneity_powder_compacted_se_separator` L113).  꺼낸 뒤 2.4 % [1.64] (`larson2025_hot_pressing_argyrodite_low_stack_pressure_conductivity` L78).  1 µm 가루를 누른 채 잰 값은 없음 | "실험에 맞췄다" 가 가루 하나 · 밀도 하나에서만 맞는 말이 된다 | 문헌끼리 갈림 — 답마다 [1.64] 와 [1.86] 을 나란히 적고 '누른 채' 표지를 단다 |
| P2 | 전해질 탄성률 22.06 GPa · 푸아송 비 0.356–0.36 | 계산 22.1 / 0.37 (`deng2016_elastic_superionic_electrolytes_dft` L106) – 30.65 / 0.227 (`damore2022_lpscl_symmetry_breaking_surface_energy_wulff_pbe0` L35).  조밀한 시료를 눌러 잰 값 28.0 (`ning2023_dendrite_initiation_propagation_li_ssb` L75) · 37.8 (`perera2024_fracture_toughening_solid_electrolytes_thesis` L133).  찬 펠릿 24.0 (`var2026_sulfide_se_mechanical_properties_local_indentation_pellet` L119) | 되돌아옴이 탄성률에 반비례한다 → 놓는 단계에서 최대 1.7 배 크게 나온다 | 범위 안 |
| P3 | 전해질 항복 = P1 에 맞춰 찾음 (0.22–0.73 GPa · 시작 0.33) · 굳어짐 · 시간 의존 없음 | 경도의 1/3 로 보면 0.18–0.62 GPa: 경도 0.545–0.665 (`var2026_sulfide_se_mechanical_properties_local_indentation_pellet` L117, L119) · 0.921 (`ning2023_dendrite_initiation_propagation_li_ssb` L76) · 1.41 (`lee2025_heckel_argyrodite_powder_densification_nanoindentation` L111) · 1.87 [판독] (`papakyriakou2021_mechanical_behavior_inorganic_li_solid_electrolytes_nanoindentation` L139).  시간에 따라 흐르는 식 = 0.35 GPa · 지수 4 (`shi2026_argyrodite_stack_pressure_viscoplastic_deformation` L69).  압밀 식: 기공 10 · 13 % ↔ 181 · 220 MPa (`swinkels1983_hip_densification_plastic_yield_creep_mechanisms` L386) | 밀도를 [1.64] 로 세면 0.20, [1.86] 이면 0.44 GPa [셈 · 압밀 식] — 두 배 다른 값을 복합 전극에 넘긴다 | 다름 — 맞춘 값은 '몇 분 누른 펠릿의 유효값' 으로만 부르고, 두 밀도의 답을 함께 읽는다 |
| P4 | 전해질끼리 마찰 0.5 · 곁 팔 0 · 판은 미끄러움 | 황화물 알갱이의 마찰을 잰 논문이 우리 서랍에 없음 · 총설도 마찰과 점착을 '재기 어려워 가장 덜 알려진 변수' 로 꼽음 (`kalnaus2023_ssb_critical_role_of_mechanics_stress_relief_review` L188).  고른 값: 0.4, 0.2–0.6 훑음 (`bazzoun2025_dem_parameter_sensitivity_assb_cathode` L45) · 0.5 (`so2021_dem_mold_pressure_assb_coldpress` L43 · `yano2026_se_psd_width_ionic_tortuosity_dem` L189) · 1.0 (`schneider2023_particle_size_pressure_transport` L103).  변형하는 알갱이에서 마찰 0 → 0.8 은 채움을 0.985 → 0.973 만 낮춤 (`cantor2020_compaction_model_highly_deformable_particles` L43 · 2D) | 항복이 마찰의 몫까지 떠안는다 | 근거 없음 — 마찰 0 팔과의 차이를 항복의 오차로 적는다 |
| P5 | 전해질 진밀도 1.64 g/cm³ (랩 표준 · 1저자 10-14 "확정 안 함") | 결정 밀도 1.86 · 비중병 1.874 (`ohno2020_interlab_ionic_conductivity_argyrodite` L56, L61) · 1.87 (`schuster2026_cip_wip_lpscl_separator_pore_connectivity_dendrite` L101) · 1.860 (`doux2020_stack_pressure_assb` L205).  1.64 는 출처 없이 '이론 밀도' 로 적힘 (`wang2024_hot_pressed_lpscl_pressure_invariant_conductivity` L27) · 1.64 보다 무거운 펠릿 1.75 (`larson2025_hot_pressing_argyrodite_low_stack_pressure_conductivity` L75) | 모형에는 밀도가 하나라 11.5 % 가 '진짜 빈 곳' 이 된다 — [1.86] 이면 실물의 빈 곳은 22 % 라 침대가 실물보다 촘촘하고 접촉 · 전도도가 크게 나온다 | 다름 — 보고마다 두 밀도를 함께 적고, 복합 전극으로 넘기기 전에 1저자가 어느 쪽으로 갈지 정한다 |
| P6 | 1 µm 한 크기 1,690 알 · 10 × 10 µm · 세 벌 | 같은 규모의 앞선 계산 1,846 알 · 10 × 10 µm (`so2022_dem_contact_model_assb_compaction_sintering` L45, L47) · 더 큰 것 2–4.5 만 알 (`faka2026_particle_size_consolidation_strain_lpscl` L108 · `so2021_dem_mold_pressure_assb_coldpress` L45).  크기가 고르지 않으면 330 MPa 에서 4.94 ↔ 9.28 % (`cho2026_pore_network_homogeneity_powder_compacted_se_separator` L107) | 크기 분포의 몫 (4 %p) 이 표적 창 (3 %p) 보다 큰데 항복으로 들어간다 | 다름 — 같은 항복으로 크기 분포 침대를 하나 돌려 그 몫을 따로 적는다 (단계 ③ 뒤) |
| P7 | 판 20–40 m/s · 300 MPa 유지 0.1–0.2 µs | 실험 유지 2 분 (`cho2026_pore_network_homogeneity_powder_compacted_se_separator` L110) – 5 분 (`larson2025_hot_pressing_argyrodite_low_stack_pressure_conductivity` L58).  유지하는 동안 압입 깊이 350 → 500 nm (`var2026_sulfide_se_mechanical_properties_local_indentation_pellet` L140), 510 MPa 30 분 뒤에도 치밀해짐 (`korjus2025_lpscl_densification_multiscale_insitu_xct_eis_qens` L148).  300 MPa 에서 시간에 따라 기공이 몇 %p 주는지 잰 논문은 없음 | 흐름 (크리프) 이 항복 속에 숨는다 → 놓는 단계에서 응력이 안 풀리는 것을 물리로 잘못 읽는다 | 다름 — 실험보다 10⁸–10⁹ 배 짧은 유지임을 결과 옆에 적고, 속도 절반 · 유지 두 배를 넘긴 값만 쓴다 |
| P8 | 합격선: 격자 · 상자 · 높이 1 %p · 속도 · 유지 0.5 %p | 이런 선을 정한 논문 없음.  실험의 흩어짐: 같은 가루 다섯 개 ±0.17–1.21 %p (`cho2026_pore_network_homogeneity_powder_compacted_se_separator` L105) · 실험실끼리 ±5.3 %p (`ohno2020_interlab_ionic_conductivity_argyrodite` L170) | 합격을 '실험과 맞음' 으로 잘못 읽는다 | 근거 없음 — 그대로 두고, 우리 선이 실험의 흩어짐보다 좁다는 사실만 적는다 |

**미리 본 답 (단계 ③ 의 결과가 하나도 없을 때 적음 · 2026-12-24 17 시)** — 기공 11.5 % [1.64] 가 되는 항복: 압밀 식 (`arzt1982_particle_coordination_densification_spheres` L49–L54 · 등방 · 한 크기 · 마찰 없음) **0.20 GPa**, 오늘 끝난 펠릿 DEM 으로 어림하면 **0.27 GPa**.  첫 침대 (항복 0.33 · 마찰 0.5) 의 안쪽 기공은 압밀 식 **18.6 %**, 펠릿 DEM **15 % 앞뒤**.  0.22 에서도 13 % 가 나오면 답은 찾는 격자 밖이다 (봉인한 등록 §8 '창에 못 닿음').  [1.86] 으로 셀 때의 표적 22 % 는 0.44 GPa.

## 2. 복합 전극 누르기 (단계 ④ 격자 · 단계 ⑤ 누르고 놓기)

| 번호 | 우리가 쓰는 것 | 문헌 (값 · 조건 · 논문) | 무시하면 | 판정 · 할 일 |
|---|---|---|---|---|
| C1 | 80 : 20 wt% · 활물질 6 µm 16 알 · 전해질 1 µm 2,555 알 · 20 × 20 × 10 µm · 두 벌 | | | 읽는 중 |
| C2 | 활물질 탄성률 140 GPa · 항복 10 GPa (사실상 안 눌림) · 안 깨짐 | | | 읽는 중 |
| C3 | 활물질–전해질 마찰 0.25 · 활물질끼리 0.25 | | | 읽는 중 |
| C4 | 주 읽기 = 가운데 높이에서 활물질이 지는 세로 하중의 몫 · 격자에 달리지 않는 선 0.05 | | | 읽는 중 |
| C5 | 격자 12 · 14 칸 (전해질 지름당) · 알갱이 색마다 속도장 · 한 격자점에서 모든 알갱이를 한꺼번에 품 · 점착 없음 | | | 읽는 중 |
| C6 | 놓는 단계: 점착이 없어 접촉이 저절로 떨어짐 · 감쇠는 유지에서만 | | | 읽는 중 |

## 3. 지금까지의 전극 DEM (LIGGGHTS · 공)

| 번호 | 우리가 쓰는 것 | 문헌 (값 · 조건 · 논문) | 무시하면 | 판정 · 할 일 |
|---|---|---|---|---|
| D1 | 전해질 강성을 1.35 GPa 로 18 배 낮춰 300 MPa 기공을 맞춤 | 낮추지 않고 맞춘 예: 24 GPa + 접촉 압력 상한 1.9 GPa (`so2021_dem_mold_pressure_assb_coldpress` L38, L41 · 상대 밀도가 실험과 맞음 L27) · 10.58 GPa + 여러 접촉이 서로 미는 항, 두께 1 % 안 (`varkey2026_multicontact_elastoplastic_dem` L24, L19) · 21 GPa (`yano2026_se_psd_width_ionic_tortuosity_dem` L189) · 20.5 GPa (`bazzoun2025_dem_parameter_sensitivity_assb_cathode` L42) | "강성을 낮추는 것은 피할 수 없다" 는 우리 말은 위 두 논문이 반증한다 · 기공이 맞아도 접촉 면적 · 되돌아옴은 따로 틀릴 수 있다 | 다름 — 실제 강성에 항복 상한이 있는 접촉 법칙 (펠릿 계산에서 쓴 것) 으로 같은 침대를 한 번 눌러 견준다 |
| D2 | 마찰 0.5 (모든 쌍) · 반발 0.3 · 구름 마찰 0.1–0.2 | | | 읽는 중 |
| D3 | 기공 = 1 − (처음 공 부피의 합) ÷ 상자 · 누른 채 · 놓는 단계 없음 | 실험은 대부분 뺀 뒤 (`cho2026_pore_network_homogeneity_powder_compacted_se_separator` L110) 이거나 꺼낸 뒤 (`larson2025_hot_pressing_argyrodite_low_stack_pressure_conductivity` L62).  같은 시료의 누른 채 ↔ 뺀 뒤: 300 MPa 에서 7.6 ↔ 8.6 %, 400 MPa 에서 4.3 ↔ 6.3 % (`miss2026_insitu_conductivity_porosity_pressure_compaction` L129, L131) | 되돌아옴 1–2 %p 를 모형의 오차로 잘못 읽는다 | 다름 — 뺀 뒤 실험과 견줄 때 300 MPa 는 1 %p, 400 MPa 는 2 %p 의 상태 차이를 따로 적는다 |
| D4 | 수송용 접촉 면적 = Hertz 또는 부피를 지키는 소성 면적 (Tabor) | | | 읽는 중 |

## 4. 눌린 펠릿의 입계 (요청 4 · 상대편 연속체 모형의 입력)

| 번호 | 우리가 쓰는 것 | 문헌 (값 · 조건 · 논문) | 무시하면 | 판정 · 할 일 |
|---|---|---|---|---|
| W1 | 실제 강성 22.06 GPa · 항복 0.20 GPa · 마찰 0.3 · 점착 없음 · 10 · 100 · 400 MPa 누른 채 | | | 읽는 중 |
| W2 | 완전히 붙은 입계를 떼는 에너지 0.11 · 0.28 · 0.56 J/m² (DFT 세 입계) | | | 읽는 중 |
| W3 | 붙은 원판의 세기 = √(4E*W/πa) × 붙은 몫 | | | 읽는 중 |
| W4 | 목적 = 방전 중 보이드로 지지가 사라진 자리의 당김 · 어느 입계부터 상하나 | | | 읽는 중 |

## 5. 혼합 · 건식 코팅 (믹서 DEM)

| 번호 | 우리가 쓰는 것 | 문헌 (값 · 조건 · 논문) | 무시하면 | 판정 · 할 일 |
|---|---|---|---|---|
| M1 | 전해질끼리 점착력 ÷ 무게 = 0.21 · 21 · 212 · 다른 쌍은 기하평균 · 표면 에너지 비 (활물질 ÷ 전해질) 0.10 · 0.35 · 0.50 | | | 읽는 중 |
| M2 | 프루드 수 0.083 · 두 바퀴 · 한 벌 | | | 읽는 중 |
| M3 | 강성을 낮추고 점착은 다시 맞추지 않음 | | | 읽는 중 |
| M4 | 논지: 표면 에너지가 같으면 전해질 덩어리가 활물질보다 훨씬 깨기 어렵다 · 코팅은 붙는 힘의 비를 바꾼다 | | | 읽는 중 |
| M5 | 우리가 잰 유동성 · 점착 값이 없다 → 문헌 값이 유일한 닻 | | | 읽는 중 |

## 6. 수송

| 번호 | 우리가 쓰는 것 | 문헌 (값 · 조건 · 논문) | 무시하면 | 판정 · 할 일 |
|---|---|---|---|---|
| T1 | 전해질 전도도 3.0 mS/cm (풀이) · 1.5 (보고 기준) | | | 읽는 중 |
| T2 | 접촉망 = 접촉마다 좁아짐 저항 · 격자 풀이 = 접촉 저항 없음 (위쪽 한계) | | | 읽는 중 |
| T3 | 수송 굴곡도 = 전해질 몫 × 전도도 비 (제곱근 아님) | | | 읽는 중 |
| T4 | 활물질 전자 전도도 10 · 5 mS/cm · VGCF 100 S/cm (망의 유효값) · PTFE 절연 0.25 × 40 µm | | | 읽는 중 |
| T5 | 0.5 µm 아래에서 전도도를 깎는 식 | | | 읽는 중 |
| T6 | 25 °C · 누른 채의 침대에서 읽음 | | | 읽는 중 |

## 7. 고치는 법

값이나 방법을 바꿀 때 · 결과가 나와 판정이 바뀔 때 · 새 논문이 그 줄을 건드릴 때 고친다.  새 숫자는 원문 줄을 `docs/design_basis_quotes.tsv` 에 함께 적는다.  판을 새로 받으면 머리의 '논문 가지 판' 과 인용문 표의 첫 줄을 같이 바꾸고 검사기를 돌린다 (줄 번호가 밀리면 거기서 걸린다).
