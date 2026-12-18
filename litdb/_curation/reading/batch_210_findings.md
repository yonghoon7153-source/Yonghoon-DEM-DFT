# batch 210 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-18 · 후보 표 N-171)

대상: `saravanan2026_vit_sem_hard_carbon_na_anode_dem_slurry_calendering` · N-171 (후보 표 밖 · 1저자 12-18 직접 업로드 '논문 12' · 요청 *"dft, dem 잘 분류해서 써줭"*) · PDF 43 쪽 (표지 2 · 본문 PDF p3–p36 · 참고문헌 70 개 PDF p37–p43) · SI 없음 (본문이 Table S1–S4 · Fig. S1–S14 · Video S1–S3 을 가리키지만 PDF p38 *"Supplementary material … doi:XYZ"* 자리표시 · 1저자 12-18 *"12번은 arxiv여서 그런지 없다. 스킵해용"*).
서지: Saravanakumar Saravanan, Pemba Tamang Bhutia, Iván Sierra Cardenas, Maxime Moreaud, Alejandro A. Franco, *From 2D SEM to Electrode Manufacturing: Vision Transformer-Guided Mesoscale Modeling of Hard Carbon Sodium-Ion Anodes*, ChemRxiv (2026-12-10 게시 · **arXiv 아님** · 동료 심사 전 · CC BY 4.0). DOI `10.26434/chemrxiv.15013702/v1`.

쪽 = PDF 쪽 (인쇄 쪽 = PDF − 2).  **DFT 0** — 아래는 전부 DEM · ML · 실험 쪽이다.

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음 (하드카본 복합 전극 · 압연 한 압력)

## b — 탈압 때 되돌아오는 양과 측정법

- [b] `saravanan2026_vit_sem_hard_carbon_na_anode_dem_slurry_calendering` | 압연 뒤 250 MPa → 힘 0 까지 내리고 수렴 · 롤을 전극 위 1 µm 로 올림 · *"spring back effect during calendering"* 은 Video S3 (SI 없음) 로만 | p20 · p32 | [인쇄] | 되돌아오는 두께 · 기공 숫자 없음 · 탈압 뒤 배향 변화만 Fig. 11(e)(f) [판독]

## c — 항복·경도·크리프와 환산

이 배치에 없음 (입자 강체 · 소성 0 · 건조 단계의 E · 표면 에너지 · 압력 ÷ k 94.75 축척만 p19)

## d — 단단한 입자와 무른 입자의 하중 분담·재밍

이 배치에 없음 (CBD 를 구 다발로 · 하중 분담 출력 없음)

## e — 큰 변형에서 점접촉 법칙이 깨지는 범위와 대안

이 배치에 없음 (JKR + Mindlin 그대로 · 대안 논의 없음)

## f — MPM 접촉·강체 결합·해상도

- [f] `saravanan2026_vit_sem_hard_carbon_na_anode_dem_slurry_calendering` | 강체 형상 = 0.25 µm 구를 격자로 채운 다발 (구 반지름 = 예측 SEM 해상도) · 생산 상자 30×100×30 µm · 구 ≈190,000 · 64 코어 ≈35 h | p13 · p17 · p20 | [인쇄] | MPM 아님 — 강체 다구 해상도 선택의 예로만

## g — 2D→3D 전이

- [g] `saravanan2026_vit_sem_hard_carbon_na_anode_dem_slurry_calendering` | 2D 분말 SEM → Depth Anything V2 단안 깊이 높이맵 → Swin-T 가 형상 지표 6 개의 분위수 20 개를 예측 (합성 시험 R² 0.86–0.99) · FIB-SEM 입자와 중앙값 비교 (FIB-SEM 입자 수는 원문에 없음 · 658 은 Fig. 5(g) 합성 시험 높이맵의 입자 수 — 12-18 2 차 검수) — 신장도 0.589 ↔ 0.717 · 최대 지름 1.54 ↔ 1.25 µm | p10–p12 · Table 1 p24 · Table 2 p26 | [인쇄 · 카드 산술] | 합성 높이맵으로 학습 · 실측 3D 는 한 종 · 저자도 깊이 추정은 대용이라 함 (p36)

## h — DEM에서 FE·MPM으로 넘긴 선례

이 배치에 없음 (Fig. 1 의 'Voxelization' 단계는 그림뿐 · 수송 계산 0)

## i — 복합 양극의 압력별 기공

- [i] `saravanan2026_vit_sem_hard_carbon_na_anode_dem_slurry_calendering` | 압연 기공 실측 ↔ 모의: 35 % SC 0.519 ↔ 0.515 (보정) · 40 % SC 0.511 ↔ 0.522 (검증) · 건조 µ 에 따른 압연 기공 실제 형상 ≈0.44–0.55 · 구 ≈0.32–0.46 (Fig. 11(b)) | Table 3 p32 · p34 | [인쇄 · 판독] | 압력 한 점 (250 MPa) · HC 음극 (양극 아님) · 값 전이 0

## j — 가압·탈압 계산과 닿는 저자 명시 한계

- [j] `saravanan2026_vit_sem_hard_carbon_na_anode_dem_slurry_calendering` | 보정 비용에 압축 한계 벌점 (150 → 250 MPa 사이 기공 1 % 감소마다 10 %) · 실험 압연 = 두께 30 % 감소 · 모의 = 250 MPa 압력 서보 | p8 · p20 | [인쇄] | 둘을 잇는 근거 없음 [미확인] · 벌점은 압력축 정보를 지우는 설계 (카드 §7-1 ②)

## k — DEM의 한계를 직접 말했는가

- [k] `saravanan2026_vit_sem_hard_carbon_na_anode_dem_slurry_calendering` | *"… at lower shear rates, the contribution of network formation due to Brownian and DLVO forces impact the slurry rheology. Such forces are not captured in this model."* · 초기 배치 무작위라 균일 분산만 · 향후 DLVO | p28 · p36 | [인쇄] | 저전단 (< 10 s⁻¹) 점도 실패

## l — 입자 소성·큰 변형을 계산하기 어려운 이유와 우회

이 배치에 없음 (강체 다구 · 소성 · 파괴 0 · 치밀화 한계는 마찰 · 점착 보정과 벌점으로 강제 — 우회 논의 없음)

## m — 받아들일 통찰

- [m] `saravanan2026_vit_sem_hard_carbon_na_anode_dem_slurry_calendering` | **단계 5:** 같은 공정 · 같은 µ 에서 실제 형상 ↔ 부피 등가 구 압연 기공 ≈8.5–12 %p (12-18 2 차 검수: µ 1 ≈8.5) · µ 0.2–0.25 위로 완만 — 형상 표현이 압밀 하한을 정한다는 외부 정성 근거 | Fig. 11(b) · p32 | [판독 · 인쇄] | HC 강체 · 숫자 이식 없음
- [m] `saravanan2026_vit_sem_hard_carbon_na_anode_dem_slurry_calendering` | **단계 0:** 보정 (35 % SC) 과 검증 (40 % SC) 분리 · 기공 = 펀치 10 곳 질량 · 두께 (식 1) — 그러나 검증 1 점이고 하중 조건 (변위 ↔ 압력) 이 어긋남 → 우리 등록 카드의 '조건' 칸 점검 사례 | p8 · p20 · Table 3 p32 | [인쇄] | —
- [m] `saravanan2026_vit_sem_hard_carbon_na_anode_dem_slurry_calendering` | **단계 6:** 탈압 절차 (힘 0 · 수렴 · 롤 1 µm 위) 를 적고 되돌아옴 숫자는 안 냄 — 우리 탈압 출력 항목 (두께 · 기공 회복) 을 따로 낼 이유 | p20 · p32 | [인쇄] | —

## n — 참고문헌 중 원문 확인 후보

- [n] H. Raj, S. Saravanan, M.H. Alba, F. Rabuel, D. Huo, A.A. Franco, Exploring processability limitations of commercial hard carbon for negative electrodes of Na-ion batteries, *J. Power Sources* 661 (2026) 238588 (ref 9) — 이 논문의 실험 짝 (같은 HC · 압연).
- [n] S. Saravanan, I. Cardenas-Sierra, … , Assessing Mesoscale Heterogeneities in Hard Carbon Electrodes Through Deep Learning-Assisted FIB-SEM Characterization, Manufacturing and Electrochemical Modeling, *Adv. Energy Mater.* (2026) e06765 (ref 12) — FIB-SEM 분할 · 전기화학.
- [n] M. Nikpour, … , D.R. Wheeler, A Model for Investigating Sources of Li-Ion Battery Electrode Heterogeneity: Part I / Part II, *J. Electrochem. Soc.* 168 (2021) 060547 · 120518 (refs 10 · 20) — 건조 · 압연 DEM.
- [n] T. Lombardo, A.C. Ngandjong, A. Belhcen, A.A. Franco, Carbon-Binder Migration: A Three-Dimensional Drying Model for Lithium-ion Battery Electrodes, *Energy Storage Mater.* 43 (2021) 337–347 (ref 15) — 건조 DEM.
- [n] I. Srivastava, D.S. Bolintineanu, J.B. Lechman, S.A. Roberts, Controlling Binder Adhesion to Impact Electrode Mesostructures and Transport, *ACS Appl. Mater. Interfaces* 12 (2020) 34919–34930 (ref 21) — 점착 ↔ 미세구조 · 수송.
- [n] M. Duquesnoy, I. Boyano, L. Ganborena, P. Cereijo, E. Ayerbe, A.A. Franco, Machine learning-based assessment of the impact of the manufacturing process on battery electrode heterogeneity, *Energy and AI* (2021) (ref 63 · 권 · 쪽은 원문 목록에서 다시) — 카드 `duquesnoy2020_…` 과 다른 논문.

## 카드 문제

- PDF p32 *"Error! Reference source not found."* (깨진 상호 참조) · 같은 자리에서 압연 검증을 45 % SC 라 하지만 Table 3 · 방법 절 (p20) 은 40 % SC [인쇄 · 우리 대조].
- 결론 *"within 1% of porosity"* (p35) ↔ 40 % SC 검증 +1.1 %p [카드 산술].
- Fig. 9 캡션 (b) · (c) 둘 다 100 s⁻¹ · 본문 p28 의 *"Figure 9(b)"* 는 Fig. 8 로 보임 [판독 · 추정].
- 구형도 정의 *"particle volume … circumscribing circle"* (p9) 차원 불일치 · 초록의 '수송 물성 예측' 은 계산 0 · SI *"doi:XYZ"* [인쇄].
- ChemRxiv 프리프린트 (1저자 업로드 메시지의 'arxiv' 는 ChemRxiv) · 저널 판 [미확인].
