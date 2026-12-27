# 배치 383 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-27 · 듀엣2 · N-299)

카드 = `perrenot2023_nmc622_li3ps4_composite_electrode_pressing_time_fibsem_coverage` (원문 = 출판본 PDF 9 쪽 + SI 24 쪽 · Fig. 1–5 · S1–S16 · Table 1 · S1 · 식 1 · 크롭 44 = 그림 21 + 표 2 + 식 1 + 근거 문단 20 · 판독 원자료 596 행).
서지 = P. Perrenot, P. Bayle-Guillemaud, C. Villevieille, *Composite Electrode (LiNi0.6Mn0.2Co0.2O2) Engineering for Thiophosphate Solid-State Batteries: Morphological Evolution and Electrochemical Properties*, ACS Energy Lett. 8 (2023) 4957–4965, DOI 10.1021/acsenergylett.3c01975.
⚠ 재료 = 다결정 NMC622 + 비정질 75Li₂S·25P₂S₅ (LPSCl 아님) · 계산 없음 · 영상은 모두 압력을 뺀 뒤. 쪽 = PDF 쪽 (p.1 = 인쇄 4957). 같은 제1저자의 LPS 펠릿 논문 (`perrenot2024_…`) 과 다른 글이다.

---

## a — 순수 SE 압력별 기공
이 배치에 없음 (LPS 만의 펠릿은 `perrenot2024_…`).

## b — 탈압 되돌아옴
이 배치에 없음 (되돌아옴 · 두께 회복의 말이 본문과 SI 에 없다).

## c — 항복 · 경도 · 크리프
이 배치에 잰 값 없음. 영률 LPS ≈20 GPa · NMC111 ≈199 GPa 는 인용값이다 (p.2 · 참고 29 · 36).

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
- [d] perrenot2023_nmc622_li3ps4_composite_electrode_pressing_time_fibsem_coverage | 하중 몫 · 입자 응력 값 없음 · 정성 문장 *"LPS acts as a buffer between the secondary NMC particle by avoiding direct contact points, and part of the pressure is redistributed to sinter the SE"* | p.7 (카드 §2 묶음 3) | [본문] | 응력 측정 0
- [d] perrenot2023_nmc622_li3ps4_composite_electrode_pressing_time_fibsem_coverage | 무른 상의 국소 기공 = 기공 ÷ (LPS + 기공) 37.5 (10 분) · 30.2 % (15 시간) ↔ 같은 연구실의 LPS 펠릿 10.5 · 10.0 % (영상) · 15.2 · 11.6 % (무게 · 분모 1.88) | Table 1 (카드 §3-3) | [카드 산술] · [이웃 카드] | 뺀 뒤 · NMC 조각 사이의 기공까지 넣은 위 끝 · `nakamura2020_…` (같은 유리 · 360 MPa · 50 회 뒤) 36–37 % 로 비슷 · SE 를 곱게 간 `minnmann2024_…` ≈23 → 12 % · `shi2020_…` ≈5 % 는 더 낮음 · 하중으로 옮기지 않음

## e — 점접촉 법칙의 큰 변형 한계와 대안
이 배치에 없음.

## f — MPM 접촉 · 해상도
이 배치에 없음.

## g — 2D → 3D
- [g] perrenot2023_nmc622_li3ps4_composite_electrode_pressing_time_fibsem_coverage | 2D 단면의 S_v (전체 부피 기준으로 읽음 · 화소 28 nm) 1.83 과 3D 단층의 겉넓이 (전체 부피 기준 · 복셀 50 nm · NMC 44–46 %) 0.79 · 0.80 µm⁻¹ 를 그대로 견줌 · NMC 부피 기준으로 맞추면 2.6–3.8 ↔ 1.72 · 1.80 이라 1.4–2.2 배 · 같은 압력 사진의 몫 (0.48) 이면 2.1–2.2 배로 원문의 2.3 배와 거의 같음 → 저자의 결론은 서고 배수만 분모에 민감 | p.7 (카드 §3-5) | [본문] · [카드 산술] | NMC 만의 넓이 몫은 삽입 사진 한 장씩 (0.48–0.71) · 1.83 이 NMC 부피 기준이라면 차가 사라짐

## h — DEM 에서 FE · MPM 으로 넘긴 선례
이 배치에 없음.

## i — 복합 양극 압력별 기공
- [i] perrenot2023_nmc622_li3ps4_composite_electrode_pressing_time_fibsem_coverage | 255 MPa: 20.2 (10 분) · 16.7 % (15 시간) · 15 시간과 첫 충전 뒤 18.1 % · 복셀 분율 (분모의 진밀도 없음) | p.4 Table 1 (카드 §3-1) | [본문] | 뺀 뒤 · 상자 하나씩 · 섞은 비는 70 : 30 wt 한 가지인데 상자의 조성이 다름 (NMC : LPS 58 : 42 · 53 : 47 · 64 : 36) · 오래 누른 쪽이 낫다는 방향은 그럴듯하고 (분극 · 충방전 셀도 같은 쪽) 기공 차의 크기는 정해지지 않음 (카드 §0) · FIB-SEM 으로 잰 이웃 다섯 (231–380 MPa) 은 3–17 % 로 퍼짐 · 10 분과 15 시간 상자의 조성 차만으로 1–4 %p 가 날 수 있음 [카드 산술 · `koenig2023_…` 의 70 → 80 wt% 기울기를 빌림 · 다른 재료]
- [i] perrenot2023_nmc622_li3ps4_composite_electrode_pressing_time_fibsem_coverage | 127 MPa · 10 분 ≈16.1 ± 0.3 % — 압력이 반인데 255 MPa · 10 분보다 4 %p 작음 (상자의 조성은 57 : 43 으로 거의 같음) | SI p.8 Fig. S8a (카드 §3-2) | [판독] | 본문이 말하지 않는 시료 · 상자 하나 · 이름이 맞고 압력을 올려 기공이 늘 까닭이 없다고 보면 상자끼리 4 %p 급으로 흔들린다는 뜻 [카드 해석 · 이름이 틀렸거나, 세게 누른 쪽이 뺄 때 더 벌어졌거나, 분할 기준이 달랐을 수도 있음]

## j — 카드가 스스로 적은 한계 중 가압 · 탈압과 닿는 것
- [j] perrenot2023_nmc622_li3ps4_composite_electrode_pressing_time_fibsem_coverage | 누른 채 값 없음 · 유지 방식과 누르는 속도 없음 · 펠릿 수 없음 · 압력 사다리가 복합 양극에는 없음 | 카드 §15 · §17 | [미확인] | 기공 · 피복의 절대값을 표적으로 쓸 수 없음
- [j] perrenot2023_nmc622_li3ps4_composite_electrode_pressing_time_fibsem_coverage | 표 S1 의 이온 전도도 15 배 (0.003 → 0.046 mS/cm) 를 되짚을 수 없음: 층 두께와 뺀 저항이 안 적혀 있고, 원자료 (Fig. S12) 의 기울기 비가 15 시간 셀의 계단을 셋 쓰면 1.7, 넷 쓰면 ≈1.0 으로 갈림 · 같은 전압의 전류는 15 시간 쪽이 1.6–2.1 배 커서 방향은 저자와 같음 | SI p.11 Fig. S12 · Table S1 (카드 §3-6) | [본문] · [판독] · [카드 산술] | 전도도와 굴곡 인자를 옮기지 않음

## k — DEM 의 한계
말 없음 (계산 없는 실험 논문).

## l — 소성변형이 왜 어려운가
말 없음. 실험 쪽 관찰만: 충전으로 줄어드는 NMC 를 LPS 가 따라가지 못해 자국과 틈이 남는다 (*"despite a favorable Young modulus from LPS"* p.7 · 카드 §9). 인용 서지: Perrenot 2023, ACS Energy Lett. 8, 4957–4965.

## m — 받아들일 통찰
- [m] 영상 기공 표적에는 상자 수와 조성을 함께 적고, 상자 하나뿐인 값은 폭 (여기서는 한 쌍이 4 %p) 으로 쓴다 · 단계 0 · 근거 = 127 MPa · 10 분 (이름은 설명문에만 있음 · 다른 읽기 카드 §3-2) ≈16.1 % ↔ 255 MPa · 10 분 20.2 % ([판독 · 본문])
- [m] 피복 차를 믿기 전에 틈의 평균 두께 = 기공 차 ÷ (AM 이 기공에 닿은 넓이의 차) 를 셈해 복셀 · 격자 칸과 견준다 · 단계 0 · 7 · 근거 = 25 ↔ 76 % 를 가르는 겉넓이 0.40 µm⁻¹ 에 복셀 한 겹 (50 nm) 이면 기공 2.0 %p 뿐임 · 기공 차 3.5 %p 가 모두 NMC 겉의 틈이라고 놓으면 ≈90 nm (복셀 1.7 개) (카드 §3-4 · [카드 산술])
- [m] 피복을 SE ÷ (SE + 기공) 과 견주어 기공이 AM 겉에 몰렸는지 본다 · 단계 7 · 근거 = 25 ↔ 62.5 % (10 분) · 76 ↔ 69.8 % (15 시간) (카드 §3-4 · [카드 산술])
- [m] AM 이 깨지는 모델을 넣는다면 NMC 만 누른 겉넓이–압력 네 점을 같은 방법 (단면의 가로지름 · 28 nm · 전체 부피 기준) 으로 견준다 · 조건 R7 · 근거 = 0.66 · ≈1.00 · 1.83 · ≈2.14 µm⁻¹ (카드 §3-5 · [본문 · 판독])

## n — 논문 에이전트 후보
- [n] Wu, X.; et al. Operando Visualization of Morphological Dynamics in All-Solid-State Batteries. Adv. Energy Mater. 2019, 9, 1901547. | b · i · 충방전 중 부피 변화를 분리막이 탄성으로 받는다는 풀이 (p.6) 의 출처 (Sn 음극 + LPS) | 카드 없음 · wishlist 에 없음
- [n] Min, K., Cho, E. Mechanistic understanding of intergranular cracking in NCM cathode material: mesoscale simulation with three-dimensional microstructure. Physical Chemistry Chemical Physics 20, 27115-27124 (2018). | R7 · 입계가 갈라지는 3D 계산 (SI Fig. S3 의 입자 그림 출처) | 카드 없음 · wishlist 에 없음
- [n] Cadiou, F.; et al. Morphological Evolution of NMC Secondary Particles Through in situ electrochemical FIB/SEM experiment. ArXiv, DOI: 10.48550/arXiv.2208.00878 (2022). | R7 · 충방전 중 NMC 2차 입자의 금을 같은 자리에서 본 자료 (p.1 · 6) | 카드 없음 · wishlist 에 없음
- [n] Liu, Y.; Hamam, I.; Dahn, J. R. … Polycrystalline Li[Ni0.6Mn0.2Co0.2]O2 in Positive/Positive Symmetric Cells. J. Electrochem. Soc. 2020, 167, 110527. | NMC622 부피 변화 (≈4 %) 의 출처 (p.1 · 5) | 카드 없음 · wishlist 에 없음

## 카드 문제
- `puls2024_interlab_benchmark_assb_cell_reproducibility_21_groups` L391: 이 논문을 "NMC 2차 입자가 고압 · 긴 압축에서 깨진다" 의 인용처로 적었다. Puls 의 문장은 맞게 옮겼다. 원문이 자료로 보인 것은 압력 쪽뿐이다 (LPS 없이 NMC 만 누른 0–383 MPa). 유지 시간에 따른 깨짐 자료는 없고, 복합 양극의 NMC 부피당 겉넓이는 10 분 → 15 시간에 1.72 → 1.80 µm⁻¹ 로 거의 같다. "카드 없음" 은 이 카드가 생기면 옛말이 된다.
- `jeong2024_operando_densification_chemomechanics_se_size_composite_cathode` L349: 이 논문의 쪽을 8, 4531 로 적었다 (원문 4957–4965). 저자 · 학술지 · 권 · 해와 인용 자리 (사이클 중 기공 증가) 가 맞아 같은 논문으로 읽힌다 [카드 해석]. `puls2024_…` L391 · L406 의 "다른 논문인지 [미확인]" 도 여기서 풀린다.
