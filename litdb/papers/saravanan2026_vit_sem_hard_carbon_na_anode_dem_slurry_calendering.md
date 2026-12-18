<!-- digest 표준 양식 (DEM 계산 + ML + 실험 카드 · standard depth).  형식 이웃 = li2026_chemomech_challenges_ssb_atomistic_to_macroscopic_review.md (같은 날 듀엣 카드) · xu2023_realistic_am_shape_cgmd_calendering.md (같은 그룹 · 실제 형상 DEM).
     쪽 표기 = PDF 쪽 (1–43 · 1–2 = ChemRxiv 표지 · 인쇄 쪽 1 = PDF 3 · 본문 PDF 3–36 · 참고문헌 PDF 37–43).  크롭 파일 이름의 p 번호도 PDF 쪽이다.
     SI: 본문이 Table S1–S4 · Fig. S1–S14 · Video S1–S3 을 가리키지만 원문 'Supplementary Materials' 칸은 "doi:XYZ" 자리표시 (PDF p38) — 프리프린트에 SI 가 붙어 있지 않다.  1저자 12-18: SI 없음 · 본문만 카드.
     값 표지: [인쇄] = 본문 · 표 · 캡션에 적힌 것 · [판독] = 그림에서 읽은 값 (≈ · 축 눈금 기준) · [카드 산술] · [추정] · [미확인].
     2 차 검수 2026-12-18: 내부 검수 지적 (FIB-SEM 658 · Fig. 5 설명 · 판독 표지 · 점도 범위 · 판독 누락 · 깊이) 반영 — 아래 '원문 대조 기록' 참고.
     정독: pdftotext 로 본문 34 쪽 전부 + 참고문헌 70 개 · 크롭 38 장 (그림 11 · 표 3 · 식 13 · 문장 11) 을 모두 직접 열어 봄 (그림 11 장 · 표 3 장은 한 장씩 · 식 · 문장은 모음 그림).
     DFT / DEM 나눠 쓰기 (1저자 12-18 요청): **DFT 내용 0** (제일원리 · 원자 단위 계산 · 인용 모두 없음) → DEM 축만.  ML (ViT) 은 DEM 입력 생성 단계로 DEM 쪽에 붙여 쓴다. -->
# 2D SEM 한 장 → **ViT 로 3D 입자 형상 분포** → 대표 입자 고르기 → **LAMMPS 강체 다구 (multisphere) DEM 으로 슬러리 (유체역학 RPY · 윤활) → 건조 → 압연** — 하드카본 Na 이온 음극 · 점도 · 기공으로 보정 · 프리프린트 — Saravanan / Franco (ChemRxiv 2026)

> slug `saravanan2026_vit_sem_hard_carbon_na_anode_dem_slurry_calendering` · DOI `10.26434/chemrxiv.15013702/v1` (ChemRxiv · ⚠ arXiv 아님 · **동료 심사 전** · CC BY 4.0 · 게시 2026-12-10) · type `mixed (ML: Swin-T · DINOv2 ViT 가 SEM 높이맵에서 입자 형상 분포 예측 · DEM: LAMMPS 강체 다구 + 사용자 fix RPY 6×6 저항 · 쌍 윤활 · JKR + Mindlin · Lees–Edwards 전단 → 건조 (힘 축척 k 94.75 · 압력 서보) → 압연 250 MPa · 탈압 / 실험: PAC-2F HC 94 : C45 3 : CMC 2 : SBR 1 · 고형분 35 · 40 wt% · 롤투롤 코팅 · 캘린더 30 % · 점도 · 기공 · FIB-SEM)` · PDF `12. From 2D SEM to Electrode Manufacturing ViT hard carbon Na anodes.pdf` (inbox · 본문만) · digested 2026-12-18 · status ✅
> elements: C, Na (전극 · Na 이온 음극) · Al (집전체) — 원자 단위 계산 0
> methods: ViT (Swin-T · DINOv2) · Depth Anything V2 · Cox–Boolean 입자 생성 · 탐욕 선택 (Jensen–Shannon) · LAMMPS DEM (강체 다구 · RPY · 윤활 · JKR · Mindlin · Lees–Edwards) · Optuna TPE 보정 · FIB-SEM · 유변 측정
>
> **저자**: Saravanakumar Saravanan · Pemba Tamang Bhutia · Iván Sierra Cardenas · Maxime Moreaud · **Alejandro A. Franco\*** (LRCS UMR CNRS 7314 UPJV Amiens · RS2E · IFP Energies Nouvelles · Michelin · ALISTORE-ERI · IUF) [인쇄 PDF p3].  ChemRxiv 2026-12-10 게시 · 저널 판 [미확인].
> **정본 litdb 이웃 (이 논문이 인용하고 카드가 이미 있는 것 — 링크만)**: [`ngandjong2021_dem_calendering_digital_twin`](ngandjong2021_dem_calendering_digital_twin.md) (= ref 13) · [`xu2023_dem_bonded_particle_fracture_calendering`](xu2023_dem_bonded_particle_fracture_calendering.md) (= 16) · [`xu2023_realistic_am_shape_cgmd_calendering`](xu2023_realistic_am_shape_cgmd_calendering.md) (= 17) · [`wet_processing_resolved_am_ssb_cathode_manufacturing`](wet_processing_resolved_am_ssb_cathode_manufacturing.md) (= 18 Weitze 2024) · [`alabdali2023_cgmd_wet_manufacturing_ssb_cathode`](alabdali2023_cgmd_wet_manufacturing_ssb_cathode.md) (= 19).

---

## 0. 결론 먼저 — 우리에게 쓸모 (정직하게: DEM 쪽 중간 · DFT 쪽 없음)
- **DFT 0** — 제일원리 · 원자 단위 계산도, 그런 값의 인용도 없다.  이 카드는 DEM 축만 쓴다 (§7-2 에 '없음' 을 적어 둔다).
- **DEM 쪽에 닿는 것 셋**:
  1. **실제 형상 ↔ 부피 등가 구 · 마찰 µ 의 압연 기공 지도** [판독 Fig. 11(b)]: 실제 형상 µ 0 ≈ 0.44 → µ 1 ≈ 0.545 · 구 µ 0 ≈ 0.32 → µ 1 ≈ 0.46 — 형상 차이가 같은 µ 에서 기공 ≈ 8.5 (µ 1) – 12 %p (µ 0) [판독 · 카드 산술: µ 0 ≈11.8 · 0.05 ≈11.3 · 0.25 ≈11.1 · 1 ≈8.5 %p].  µ 0.2–0.25 위로는 거의 선형으로 완만하다 [인쇄 PDF p32].  우리 '형상 · 마찰이 압밀 하한을 정한다' 는 서술의 외부 사례 (HC · Na 이온 · 강체 — 값은 옮기지 않는다).
  2. **보정 비용 함수에 '압축 한계' 를 박았다** — 150 → 250 MPa 사이 기공이 1 % 줄 때마다 10 % 벌점 [인쇄 PDF p20 · 크롭 `txt_p20_…`].  강체 HC 라서 250 MPa 를 '이미 포화' 로 만든 설계다 → **압력축 정보가 아니라 압력축을 지운 보정**이다 (§3-B).  실험 캘린더는 **두께 30 % 감소 (변위 제어)** 인데 시뮬레이션은 **250 MPa 압력 서보** — 둘을 잇는 대응식 · 측정 하중은 본문에 없다 [미확인].
  3. **탈압 절차가 적혀 있다** — 250 MPa → 힘 0 까지 내린 뒤 수렴 · 롤을 전극 위 1 µm 로 [인쇄 PDF p20].  *"spring back effect during calendering"* 은 영상 (Video S3 · 없음) 으로만 말하고 **되돌아옴 양은 숫자로 없다** [인쇄 PDF p32].  Fig. 11(e)(f) 의 'Loaded → Released' 배향 변화 (µ 0 에서 장축 질서 S 가 ≈0.065 → ≈0.045) 가 유일한 탈압 쪽 수치다 [판독].
- **ML 쪽 (입력 생성)**: 2D 분말 SEM → 단안 깊이 추정 (Depth Anything V2) 으로 만든 높이맵 → Swin-T 가 6 개 형상 지표의 분위수 20 개를 낸다 · 합성 시험 R² 0.86–0.99 [인쇄 Table 1] · FIB-SEM 입자와의 중앙값 차이는 **신장도 0.589 ↔ 0.717 (−18 %) · 최대 지름 1.54 ↔ 1.25 µm (+23 %)** [인쇄 Table 2 · 카드 산술].  '2D 로 3D 를 대신한다' 의 정밀도는 이 정도다.
- **값 전이 0**: 하드카본 (Na 이온 · 액체 전해질 · 수계 슬러리) 의 점도 · 기공 · 로딩은 LPSCl 복합 양극 냉간 압밀과 재료 · 공정이 다르다.  옮기는 것은 절차 · 함정 · 보고 형식뿐.

## 0-1. ★ 고른 의도 대조
- **후보 표 (S8_candidates.md) 에 이 논문 행이 없다** (검색: 제목 · DOI · 'Saravanan' · 'hard carbon' — 0 건).  1저자가 12-18 에 직접 올린 논문 12 (N-171) 다.
- 대조할 '왜' 칸은 1저자 요청 문장 하나다: *"dft, dem 잘 분류해서 써줭"*.

| 요청의 뜻 | 판정 | 어디에 |
|---|---|---|
| DEM 쪽 내용을 DEM 비교 문서로 | **채움** | 형상 · 마찰 → 압연 기공 · 압축 한계 벌점 · 탈압 절차 · 슬러리 유체역학 → `comparison_vs_ours_DEM.md` §A 덧붙임 + 이 카드 §7-1 · §8 |
| DFT 쪽 내용을 DFT 비교 문서로 | **없음** | 논문에 DFT 0 — `comparison_vs_ours.md` · `INDEX.md` 에 행을 만들지 않는다 (§7-2) |
| 섞지 않기 | **채움** | 카드 갈래 = DEM (`type` 줄) · ML 은 DEM 입력 생성 단계로만 |

## 1. 한 줄 요약
흔한 2D 분말 SEM 에서 ViT 로 3D 형상 분포를 뽑아 대표 HC 입자 (강체 0.25 µm 구 다발) 를 고르고, 형상 의존 유체역학을 넣은 DEM 슬러리 → 건조 → 압연을 이틀 안에 돌려 점도 (35 % SC 보정 = 모의 8 점 ≈0.3–1000 s⁻¹ 전 구간 · 40 % SC 검증 = > 10 s⁻¹ 에서만 맞음 [인쇄 PDF p28 · 판독 Fig. 8]) 와 압연 기공 (35 % SC 보정 · 40 % SC 검증 1 점) 을 맞췄다 — 형상 · 마찰이 기공을 크게 바꾸지만 (구 + 낮은 마찰 ≈ 32 %) 입자는 끝까지 강체다.

## 2. 메타
| 저자 | 저널/년 | DOI | 소재 | 연구유형 |
|---|---|---|---|---|
| Saravanan · Bhutia · Sierra Cardenas · Moreaud · Franco | ChemRxiv 프리프린트 2026 (동료 심사 전) | 10.26434/chemrxiv.15013702/v1 | 상용 HC PAC-2F (Aekyung) + C45 + Na-CMC + SBR (94 : 3 : 2 : 1) · Al 20 µm | ML + DEM + 실험 |

## 3. 핵심 수치
### 3-A. ML (형상 추출) [인쇄]
| 지표 | Swin-T R² / W₁ (합성 시험) | DINOv2 R² / W₁ | FIB-SEM 중앙값 | Swin-T 중앙값 (평균 W₁) |
|---|---|---|---|---|
| 신장도 I/L | 0.86 / 0.036 | 0.69 / 0.050 | 0.717 | 0.589 (0.119) |
| 납작도 S/I | 0.89 / 0.031 | 0.86 / 0.034 | 0.683 | 0.643 (0.053) |
| 등축비 S/L | 0.89 / 0.035 | 0.93 / 0.031 | 0.477 | 0.461 (0.021) |
| 구형도 | 0.95 / 0.032 | 0.90 / 0.042 | 0.220 | 0.210 (0.026) |
| 볼록도 | 0.95 / 0.015 | 0.84 / 0.024 | 0.685 | 0.738 (0.061) |
| 최대 지름 | 0.99 / 2.6 (화소 · 로그) | 0.99 / 2.8 | 1.25 µm | 1.54 µm (0.35) |
- 출처: `Table 1` (PDF p24) · `Table 2` (PDF p26).  R² 는 '참 · 예측 분포 평균값' 사이 (분포마다 한 점) · W₁ = 1-Wasserstein.
- 학습: 분포 10,304 개 × 4 = 높이맵 41,216 장 (지표마다) · 검증/시험 1,036 분포 · 4,144 장 · 512×512 8 비트 → 224×224 · 50 epoch · H200 한 장 ≈20 분/모델 · 12 모델 [인쇄 PDF p10–p11].
- 입자 25,013 개 (Cox–Boolean 구 · 타원체 · 판 · 거리변환 + Laguerre–Voronoi) [인쇄 PDF p9].
- FIB-SEM 해상도 x·y ≈10 nm · 밀링 방향 ≈100 nm [인쇄 PDF p26 · 크롭 `txt_p26_…`] — FIB-SEM 입자 수는 본문 · 그림 어디에도 없다 [미확인] (분할은 같은 그룹 ref 12 의 일).
- `Fig. 5(g)` (그림 안 글자) 의 **입자 658 개 · 최대 지름 중앙값 21 voxel** 은 FIB-SEM 이 아니라 **합성 시험 높이맵 한 장** (test set 의 예시 입력) 의 값이다 [인쇄 그림 안 글자 · PDF p25].

### 3-B. DEM 보정 · 검증 [인쇄 `Table 3` PDF p32]
| 경우 | 기공 실측 | 로딩 실측 mg cm⁻² | 기공 모의 | 로딩 (모의 입력) |
|---|---|---|---|---|
| 35 % SC · 1000 s⁻¹ (보정) | 0.519 | 4.4 | 0.515 | 4.22 |
| 40 % SC · 1000 s⁻¹ (검증) | 0.511 | 4.9 | 0.522 | 4.97 |
- 차이: 35 % −0.4 %p · 40 % **+1.1 %p** [카드 산술] — 결론의 *"error values within 1% of porosity"* [인쇄 PDF p35] 는 보정 점만 맞는다 (검증 점은 1.1 %p).  로딩은 모의 **입력**이라 예측이 아니다.
- 보정 대상: 슬러리 = 표면 에너지 계수 · 마찰 (35 % SC 유동 곡선 8 전단률 · log 점도 RMSE · Optuna TPE 8 Sobol + 4 workers × 2 cycles) · 건조 · 압연 = 입자 간 점착 · 마찰 (35 % SC 기공 · 16 trial) [인쇄 PDF p17 · p20].  최종값은 Table S2–S4 → **[미확인]** (SI 없음).

### 3-C. 결과 그림 판독 [판독 — 축 눈금 기준 · ±눈금 1/4]
| 그림 | 값 |
|---|---|
| Fig. 11(b) 압연 기공 vs 건조 HC–HC µ [판독] | 실제 형상 µ 0 ≈0.44 · 0.05 ≈0.47 · 0.25 ≈0.515 · 1 ≈0.545 / 구 µ 0 ≈0.32 · 0.05 ≈0.355 · 0.25 ≈0.405 · 1 ≈0.46 / 실측 35 % SC 선 ≈0.52 → 형상 차 µ 0 ≈11.8 · 0.05 ≈11.3 · 0.25 ≈11.1 · 1 ≈8.5 %p [카드 산술] · 구 µ 0 ≈0.32 = 결론의 *"around 32% porosity"* [인쇄 PDF p36] 와 맞음 |
| Fig. 11(a) 두께 방향 기공 [판독] | 실제 µ 0.249 ≈0.49–0.60 (집전체 쪽 0.60) · 구 µ 0.249 ≈0.35–0.51 · 실제 µ 0 ≈0.41–0.53 · 구 µ 0 ≈0.28–0.43 — 바닥 (z/H ≈0.05) 이 늘 가장 성기다 (벽 효과) |
| Fig. 11(c) CBD 배위수 Z 건조 / 압연 [판독 ±0.03] | 35 % SC (기준) ≈1.76 / 2.54 · 구 ≈2.28 / 3.29 · µ 0 ≈1.81 / 3.51 · µ 0.05 ≈1.77 / 3.03 · µ 1 ≈1.79 / 2.21 · 40 % SC ≈1.88 / 2.63 · 45 % SC ≈1.73 / 2.47 · **구 · 100 s⁻¹ 슬러리 (Sph. 100 s⁻¹)** ≈2.38 / 3.32 |
| Fig. 11(d) 거칠기 Sa (µm) 건조 / 압연 [판독 ±0.01] | 35 % SC 1.55 / 1.05 · 구 1.66 / 1.27 · µ 0 1.39 / 0.79 · µ 0.05 1.46 / 0.90 · µ 1 1.62 / 1.37 · 40 % SC 1.70 / 1.42 · 45 % SC 1.88 / 1.32 · **Sph. 100 s⁻¹** 1.66 / 1.09 |
| 전단률 효과 (구 · 1000 → 100 s⁻¹ 슬러리에서 시작한 전극) [판독 Fig. 11(c)(d) · 카드 산술] | 압연 Z ≈3.29 ↔ 3.32 (차이 없음 — 본문 *"No difference has been observed between the electrode obtained from the slurries sheared with the two shear rates"* [인쇄 PDF p33]) · 건조 Sa ≈1.66 ↔ 1.66 (같음) · **압연 Sa ≈1.27 → 1.09 µm (≈−14 %)** — 전단률 차이는 압연 뒤 표면 거칠기에만 남는다 (결론 *"higher shear leads to rougher electrodes after calendering"* [인쇄 PDF p36]).  건조 Z 는 ≈2.28 → 2.38 로 조금 높다 |
| Fig. 11(e) 장축 질서 S [판독] | 전단 전 ≈0.03 → 전단 중 ≈0.29 → 이완 ≈0.155 → 건조 ≈0.11 → 하중 ≈0.11 → 탈압 ≈0.10 (µ 0: 하중 ≈0.064 → 탈압 ≈0.043 · µ 1: 탈압 ≈0.09) |
| Fig. 11(f) 판 법선 ⟨n_t²⟩ [판독] | 전단 전 ≈0.33 (무작위) → 전단 중 ≈0.455 → 이완 ≈0.38 → 건조 · 탈압 ≈0.37–0.40 |
| Fig. 9(b)(c) 정상 점도 (Pa·s) [판독] | 100 s⁻¹: 실제 ≈1.7 · 구 ≈0.9 · µ 0 ≈1.6 · 0.1 ≈1.7 · 0.25 ≈1.75 · 0.5 ≈2.25 · 1 ≈2.8 · 40 % ≈3.05 · 45 % ≈7.8 / 1000 s⁻¹: 실제 ≈0.38 · 구 ≈0.23 · µ 0 ≈0.37 · 0.1 ≈0.43 · 0.25 ≈0.50 · 0.5 ≈0.48 · 1 ≈0.70 · 40 % ≈0.74 · 45 % ≈1.88 → 마찰이 점도를 올리기 시작하는 µ 가 1000 s⁻¹ 에서 ≈0.1 · 100 s⁻¹ 에서 ≈0.5 (본문 *"a higher shear rate getting impacted earlier"* [인쇄 PDF p29] 와 맞음) |
| Fig. 9(d) 슬러리 CBD 배위수 Z [판독 ±0.03] | 전단 전: 실제 ≈1.53 · 구 ≈1.84 · 40 % ≈1.57 · 45 % ≈1.59 / 100 s⁻¹: 실제 · µ 0–1 모두 ≈1.4 (µ 무관) · 구 ≈1.7 · 40 % ≈1.35 · 45 % ≈1.15 / 1000 s⁻¹: 실제 ≈1.21 · 구 ≈1.56 · µ 0 ≈1.23 → 0.25 ≈1.17 → 0.5 ≈1.11 → 1 ≈1.04 · 40 % ≈1.02 · 45 % ≈0.80 (< 1 — 본문 *"less than 1"* [인쇄 PDF p30] 와 맞음) |
| Fig. 9(a) 슬러리 단면 (전단 끝) | 정성: 구 슬러리에 HC 사이 CBD (빨강) 띠가 층을 이룸 (본문 *"visible CBD rich layers"* [인쇄 PDF p29]) · 45 % SC 는 CBD 가 더 흩어져 보인다 · 수치 없음 |
| Fig. 10 압연 전극 단면 높이 (그림 화소 · 네 단면 폭 같음 ≈342 px → 같은 축척 가정 [추정]) | 기준 (35 % SC 실제 형상) = 1 → µ 0 ≈0.87 · 구 ≈0.81 · 구 µ 0 ≈0.71 · [카드 산술] 고체 부피 보존이면 높이 ∝ 1/(1−기공) — Fig. 11(b) 기공 (기준 µ 0.249 ≈0.515) 으로 0.87 · 0.81 · 0.72 → 그림과 맞다 · 절대 두께 (µm) 는 그림에 축척 막대가 없어 [미확인] |
| Fig. 8 유동 곡선 [판독 ±0.05 decade] | **35 % SC (보정)**: 모의 8 점 ≈0.3 · 0.8 · 2.9 · 9.8 · 29 · 90 · 295 · 935 s⁻¹ 가 실측을 전 구간 따라감 (예: 2.9 s⁻¹ 실측 ≈11.5 ↔ 모의 ≈11.6 Pa·s · 935 s⁻¹ ≈0.39) / **40 % SC (검증)**: 모의 10 점 ≈0.03–920 s⁻¹ · 저전단에서 크게 낮다 (≈0.9 s⁻¹ 모의 ≈48 ↔ 실측 ≈0.7 s⁻¹ ≈190 Pa·s · ×≈4) · > 10 s⁻¹ 에서도 모의가 ≈15–35 % 낮다 (9 s⁻¹ ≈13 ↔ ≈21 · 290 s⁻¹ ≈1.7 ↔ ≈2.0) · 마지막 측정점 ≈630 s⁻¹ ≈1.4 · 실측 선 끝 1000 s⁻¹ ≈1.1 ↔ 모의 ≈920 s⁻¹ ≈0.73 / 45 % SC 는 모의만 (외삽) |
- 구 (부피 등가) 는 같은 공정에서 점도가 ≈절반 (100 s⁻¹ ≈0.53 배 · 1000 s⁻¹ ≈0.61 배 [카드 산술]) · 기공이 ≈8.5–12 %p 낮다 — 형상이 슬러리와 압연 둘 다를 바꾼다.
- 본문의 *"The electrode with the two highest surface roughness is given by the electrodes with higher solid content"* [인쇄 PDF p33] 는 **건조 Sa** 에서만 맞다 (45 % 1.88 · 40 % 1.70) — **압연 Sa** 는 40 % 1.42 다음이 µ 1 1.37 · 45 % 1.32 는 셋째 [판독].

### 3-D. ★ 절별 결과 — 원문 3 절 순서대로 (그림 · 표 하나씩)

#### 3.1 입자 지표 예측 (PDF p23–p28)
- **`Fig. 5` (PDF p25 · 합성 시험 한 예)**: 높이맵 한 장 (입자 658 개 · 최대 지름 중앙값 21 voxel — 그림 안 글자) 의 6 지표 누적 분포에서 참 · Swin-T 예측 · 탐욕 선택이 거의 겹친다 — *"Despite only having a 2.5-D information … both the models could recover the 3-D particle properties with good accuracy"* [인쇄 PDF p23].  ⚠ 그림의 패널 글자 (a–f = 분포 · g = 높이맵) 와 캡션 ((a) = 높이맵 · (b–g) = 분포) 이 한 칸씩 어긋난다 (§10).
- **`Table 1` (PDF p24 · 시험 집합 전체)**: Swin-T 가 신장도 · 납작도 · 구형도 · 볼록도에서 앞서고 (특히 신장도 R² 0.86 ↔ 0.69 · 볼록도 0.95 ↔ 0.84) DINOv2 는 등축비만 (0.93 ↔ 0.89) · 최대 지름은 같다 (0.99) → 공정 모델엔 Swin-T [인쇄 PDF p23–p24].  오차 꼴: 최대 지름 약간 과대 · 납작도는 낮은 값에서 과소 · 중간에서 과대 · 등축비 약간 과대 · 시험 W₁ ≈ 검증 W₁ [인쇄 PDF p23].  분포를 **치우쳐** 만든 학습 자료가 필요한 이유 = 무작위 선택이면 목표 분포가 전체 분포와 거의 같아 평균 범위가 좁아진다 (Fig. S6 — SI 없음 [미확인]) [인쇄 PDF p24].
- **`Table 2` · `Fig. 6` (PDF p26–p27 · 실제 SEM ↔ FIB-SEM)**: 중앙값 Swin-T / DINOv2 / FIB-SEM — 신장도 0.589 / 0.565 / 0.717 · 납작도 0.643 / 0.568 / 0.683 · 등축비 0.461 / 0.436 / 0.477 · 구형도 0.210 / 0.208 / 0.220 · 볼록도 0.738 / 0.745 / 0.685 · 최대 지름 1.54 / 1.41 / 1.25 µm [인쇄 Table 2].  구형도가 가장 가깝고 등축비가 다음 · 신장도 차가 가장 크다 · 볼록도는 과대 (단안 깊이가 오목부를 매끈하게 + FIB-SEM watershed 분할이 볼록도를 낮춤) · FIB-SEM 자체도 밀링 방향 해상도 ≈100 nm 로 한 축 오차 [인쇄 PDF p26].  납작도 ÷ 등축비 로 다시 낸 신장도 = 0.72 ≈ FIB-SEM 0.717 [인쇄 PDF p26 · 카드 산술 0.461/0.643 = 0.717] → 독립 모델 여섯이 지표 사이 관계를 지키지 않는다는 뜻 · 탐욕 선택이 실제 입자로 이를 다시 맞춘다 [인쇄 PDF p26–p27].  ⚠ `Fig. 6` 캡션은 띠 = 표준편차 1 · 그림 범례는 *"Range over images"* (§10).
- **`Fig. 7` (PDF p27–p28)**: 예측 지표에서 낸 등가 지름 d = 구형도^(1/3) × 최대 지름 · 선택 입자는 d = (6V/π)^(1/3) — 분급 (granulometry) 누적 분포와 가운데는 잘 맞고 **양 끝 (아주 작은 · 큰 입자)** 에서 어긋난다 (SEM 한 장에 그런 입자가 적다) [인쇄 PDF p27].

#### 3.2 슬러리 (PDF p28–p30)
- **바인더 용액 맞춤 (`Fig. 8` 점선)**: TCS 매개변수 a −0.3850 · b 2.661 wt%⁻¹ · K 0.0762 (Pa·s)⁻ᵖ · p 1.112 · n 0.599 (모든 농도 공통) · 153 점을 0.009 decade (2 %) 안 · 한 농도 빼고 맞추면 그 농도를 0.019 decade (4.47 %) 안 [인쇄 PDF p28].
- **슬러리 유동 곡선 (`Fig. 8` 실선 · 파선)**: 35 % 보정은 모의가 실측을 정확히 따른다 · 40 % 검증은 > 10 s⁻¹ 에서만 (저전단 = Brownian · DLVO 망 형성 없음) · 모델은 코팅 (고전단) 용 · SC 증가에 따른 점도 상승은 재현 · 45 % 는 외삽 [인쇄 PDF p28].  판독 값은 §3-C.
- **`Fig. 9(b)(c)` 점도 (100 · 1000 s⁻¹)**: 부피 등가 구 → 두 전단률 모두 점도 낮음 · 마찰은 어느 값을 넘어서야 점도를 올리고 그 문턱이 높은 전단률에서 더 낮다 (판독: 1000 s⁻¹ ≈0.1 · 100 s⁻¹ ≈0.5) · 정상 점도의 표준편차가 마찰 · SC 와 함께 커지고 구는 시간 요동이 작다 (Fig. S10 · S11 — SI 없음) [인쇄 PDF p29].  저자: 큰 점도 요동 → 불균일 전극 → 고율에서 전하 집중 가능성 [인쇄 PDF p29] — 이 논문 안에서 전기화학으로 확인하지 않은 주장.
- **`Fig. 9(d)` CBD 배위수 · RDF**: CBD–CBD RDF 첫 봉우리 0.49–0.51 µm (Fig. S12) · 높은 전단률일수록 Z 가 낮다 (CBD 가 흐름 방향으로 퍼지며 덩이가 열림) · 구가 실제 형상보다 Z 가 높다 (HC 표면적이 작고 CBD 경로가 덜 구불) · 전단 뒤 SC 가 높을수록 Z 낮음 · 45 % · 1000 s⁻¹ 은 Z < 1 · 마찰은 1000 s⁻¹ 에서만 Z 를 낮추고 100 s⁻¹ 에서는 그대로 [인쇄 PDF p29–p30 · 판독 값 §3-C].  ⚠ 본문은 '전단 뒤 CBD 국소 밀도가 늘고 전단이 망을 만든다' 고 쓰지만 그림의 Z 는 모든 경우 전단 전 (≈1.53) 보다 전단 뒤 (≈1.4 · ≈1.2) 가 낮다 [판독 · §10].
- **`Fig. 9(a)`**: 구 슬러리의 HC 사이 CBD 층 (전단 유도 층화) — 결론에서도 *"shear-induced layering of CBD in-between HC particles, which was particularly visible for spherical particles"* [인쇄 PDF p36].

#### 3.3 건조 · 압연 (PDF p32–p35)
- **`Table 3` (PDF p32)**: 35 % SC 0.519 ↔ 0.515 (보정) · 40 % SC 0.511 ↔ 0.522 (검증) · 건조 입력은 모두 1000 s⁻¹ 전단 슬러리 · 형상 · 마찰 변형은 보정 슬러리 (35 % SC 실제 형상) 의 이완 구조에서 출발 [인쇄 PDF p32].  본문은 같은 자리에서 검증을 '45 % SC' 로 잘못 적는다 (§10).
- **`Fig. 10` (PDF p33)**: 압연 단면 네 개 — 실제 · µ 0 · 구 · 구 µ 0 순으로 얇아진다 (높이 ≈1 : 0.87 : 0.81 : 0.71 [판독] · Fig. 11(b) 기공과 고체 부피 보존 산술로 맞음 [카드 산술]) · 영상 (Video S2 · S3 — SI 없음) 이 건조 중 jamming 한계 · 압연 중 되튐 · 최종 두께를 보여 준다고 적음 [인쇄 PDF p32].
- **`Fig. 11(a)` 두께 방향 기공**: SC 를 바꿔도 압연 기공이 안 바뀐다 (Fig. S13) · 코팅 두께가 같아 SC 가 높으면 로딩만 커지므로 '로딩이 커도 기공은 같다' · 낮은 마찰 · 구 형상이 압밀을 돕는다 [인쇄 PDF p32].
- **`Fig. 11(b)` 기공 vs µ**: µ 0 → ≈0.2 에서 급히 오르고 그 뒤 선형 [인쇄 PDF p32] · 저자 가설: 높은 온도가 입자 결함을 줄여 (전구체 · 전처리 의존) 압밀을 돕는다 [8 · 64] — 이 논문 안에서 시험하지 않은 가설 [인쇄 PDF p32].
- **`Fig. 11(c)` 전극 CBD Z**: 압연으로 Z 증가 · 마찰이 줄수록 증가 · SC 는 같은 수준 · 구가 가장 높다고 적음 · 두 전단률 차이 없음 → *"the largest impact on CBD-CBD contact … is led by particle properties such as shape and surface morphology"* [인쇄 PDF p33].  ⚠ 판독상 가장 높은 압연 Z 는 구 (≈3.29) 가 아니라 실제 형상 µ 0 (≈3.51) 다 (§10).
- **`Fig. 11(d)` Sa**: 같은 전단률이면 구가 실제 형상보다 거칠고 · 낮은 전단률 구는 덜 거칠고 · 낮은 마찰이 가장 매끈 · Sa 는 SC 와 마찰에 가장 민감 [인쇄 PDF p33 · 판독 값 §3-C].
- **`Fig. 11(e)(f)` 배향**: 초기 등방 (S ≈0 · ⟨n_t²⟩ ≈0.33) → 전단 중 장축 강한 정렬 (S ≈0.29 [판독]) · 판 법선 부분 정렬 (≈0.455 [판독]) → 전단 끄면 접촉 탄성 응력이 풀리며 일부 잃음 → 압연 (힘 방향이 전단과 다름) 에서 마찰 큰 입자는 버티고 마찰 낮은 입자 (µ 0) 는 장축 질서를 크게 잃는다 (판독: 건조 ≈0.11 → 하중 ≈0.064 → 탈압 ≈0.043) · 45 % SC 는 건조 뒤 ≈0.13 (기준 ≈0.11 보다 높음) 에서 탈압 ≈0.09 로 [판독] · 저자: 판 면이 두께 방향으로 놓이면 굴곡도가 커질 수 있다 (계산 없음) [인쇄 PDF p33–p34].

## 4. 방법 ★ (실험 · ML · DEM — 사슬 순서대로)

### 4-1. 측정 사슬 (실험 · PDF p8–p9)
- **실험**: Dispermat 1200 rpm · PDL250 롤투롤 0.3 m min⁻¹ · 오븐 60/75 °C · 콤마 갭 50–225 µm (100 µm 선택) · BPN250 캘린더 롤 25 cm · 최대 선하중 5×10⁵ N m⁻¹ · **두께 30 %** · 60 °C · 0.5 m min⁻¹ · 기공 = 펀치 10 곳 질량 · 두께 (식 1) · Kinexus Lab+ 10 mm 평판 · 0.1–100 s⁻¹ · 25 °C [인쇄 PDF p8–p9].
- 조성 · 슬러리: HC (PAC-2F) : C45 : CMC : SBR = 94 : 3 : 2 : 1 · 고형분 35 · 40 wt% (물 양으로) · CMC 2 wt% 용액 따로 · SBR 은 마지막 10 분 · 25 °C 수조 [인쇄 PDF p8].  45 wt% 는 **바인더 용액만** 쟀다 (슬러리 45 % 는 실측 없음 · 모의는 외삽) [인쇄 PDF p9].
- ⚠ 유변 측정 범위는 본문에 *"0.1–100 s-1"* 인데 `Fig. 8` 의 실측 슬러리 점은 ≈0.02–630 s⁻¹ 에 걸쳐 있다 [판독 · §10].

### 4-2. ML 형상 추출 — 2D SEM → 3D 형상 분포 → 대표 입자 집합 (PDF p9–p12)
- **합성 입자 도서관**: plugim! 의 Cox–Boolean (구 · 타원체 · 판 1 차 알갱이) 다공 고체 → 반전 → 거리변환 + Laguerre–Voronoi 분할 → 경계 입자 제거 → **25,013 개** · 지표 6 개 (OBB 축 길이로 I/L · S/I · S/L · 구형도 · 볼록도 · 최대 지름) [인쇄 PDF p9].
- **높이맵 합성**: 목표 분포 (KDE 를 옮기거나 비틀기 · 정규 · 로그정규 · 감마 · 쌍봉 · 로그 쌍봉 · 개수 가중) 로 입자를 고르고 무작위 회전 → z 높이맵을 선형 기울기 바탕에 응집 모형으로 놓기 (오목부 · 무게중심 · 무작위 확률) · 같은 입자 집합으로 높이맵 4 장 · 512 × 512 8 비트 · train / val / test 입자 도서관 분리 [인쇄 PDF p10].
- **목표 · 손실**: 분포 = 분위수 20 개 (2.5–97.5 % · 5 % 간격) · 1D Wasserstein (W₁) 손실 · 최대 지름은 로그 [인쇄 PDF p10–p11].
- **ML**: Swin-T (ImageNet-1k) · ViT-S/14 + 4 registers (DINOv2) · 머리 Linear 256 → GELU → dropout 0.1 → Linear 20 · softplus 증분으로 분위수 단조 · W₁ 손실 · 최대 지름은 로그 · 처음 5 epoch 백본 고정 · 실제 SEM (FEI Quanta 200-FEG) 은 Depth Anything V2 (ViT-S) 깊이 → 모델 · 대표 입자 = Jensen–Shannon 합 탐욕 선택 [인쇄 PDF p10–p12].
- **학습 설정**: Adam · 배치 128 · 50 epoch · 처음 5 epoch 머리만 (lr 10⁻⁴) · 그 뒤 백본 lr 3×10⁻⁴ (Swin-T) · 10⁻⁵ (DINOv2) cosine · stochastic depth 0.1 · 뒤집기 · 90° 회전 · 검증 손실 최소 체크포인트 [인쇄 PDF p11].
- **실제 SEM 적용**: 정사각 자르기 → Depth Anything V2 (ViT-S) 깊이 → min–max 척도 → 면적 평균으로 224 px → 3 채널 복제 → 최대 지름은 SEM 화소 크기로 되돌림 [인쇄 PDF p11–p12].
- **대표 입자 고르기**: 도서관에서 탐욕 전진 선택 — 매 단계 6 지표 Jensen–Shannon 발산 합이 가장 작아지는 입자 하나를 더한다 [인쇄 PDF p12] · 지표 사이 관계 (예: I/L = (S/L)/(S/I)) 는 독립 모델이라 깨지지만 실제 입자를 고르므로 선택 집합에서 다시 맞춰진다 [인쇄 PDF p26–p27].

### 4-3. ★ DEM 슬러리 — 입자 · 힘 · 점도 · 보정 (PDF p13–p17)
- **엔진**: LAMMPS + 사용자 fix (RPY 6×6 저항 · RigidMultiblobsWall 라이브러리 · 경계 없음) [인쇄 PDF p14].
- **입자**: 복셀 입자 → marching cubes 메시 → 0.5 µm 간격 격자 위 반지름 0.25 µm **겹치지 않는 구 다발 · 강체 (molecule file)** · HC 밀도 1.68 g cm⁻³ (골격 1.99 · 나노 기공 15.68 %) [인쇄 PDF p13 · 크롭 `txt_p13_multisphere_…`].  CBD = 반지름 0.25 µm 구 하나 · 질량 = 탄소 50 % (1.8) + 바인더/용매 50 % 평균 · 바인더 · 용매 = **암시적 배경** [인쇄 PDF p13 · 크롭 `txt_p13_cbd_…`].
- **넣기**: 최종 상자의 3 배 큰 공간에 무작위 위치 · 방향으로 넣고 (선택 분포 보존 = 집합 전체를 정수배 + 나머지 무작위) 0.2 m s⁻¹ 로 등방 압축 → 같은 step 수만큼 이완 · 넣는 동안 Hertz 로 겹침 막음 [인쇄 PDF p14].
- **슬러리 힘**: 한 몸 Stokes 끌림 (CBD) · RPY (HC) · 쌍 윤활 식 4–5 (squeeze · shear · pump · 바깥 절단 1.25 d · 안쪽 1.1 r) · JKR 법선 + Mindlin 접선 (점탄성 감쇠 · Coulomb 마찰) · 표면 에너지 식 6 (Hamaker A 1e-19 J · D₀ 0.3 nm → 14.7 mJ m⁻² × 보정 계수) · Lees–Edwards 전단 · CBD 열욕 298 K [인쇄 PDF p14–p15 · 크롭 `eq_04` · `eq_05` · `eq_06`].
- **배경 점도**: Cross 모형 식 2 (η∞ 8.9×10⁻⁴ Pa·s) + 시간–농도 중첩 식 3 (a −0.3850 · b 2.661 wt%⁻¹ · K 0.0762 · p 1.112 · n 0.599 · 153 점 0.009 decade · 한 농도 빼고 0.019 decade) [인쇄 PDF p13–p14 · p28].
- **점도 계산**: η_sim = η_vir (식 7) + η_hydro = 2.5 φ η_bg (Einstein · 식 8) + η_bg (식 9) · 변형 5 뒤 20,000 step 마다 정상 판정 (10 %) [인쇄 PDF p15–p16].
- **시간 축척**: 모의 전단률 0.5 µs⁻¹ 를 동적 유사 (Péclet · Mason · 중력 보존 · Re ≪ 1) 로 실제 전단률에 사상 (식 10–12 · η_bg@set 53.4 mPa·s) · 시간 간격 2.2×10⁻⁵ µs [인쇄 PDF p16–p17 · 크롭 `txt_p16_…`].
- **상자**: 보정 30 µm 입방 (35 % SC: HC 678 · CBD 5,806 · 구 57,697) · RVE 40/50/60 µm 확인 (Fig. S2 · 없음) · 생산 30 × 100 × 30 µm · 전단 100 · 1000 s⁻¹ [인쇄 PDF p14 · p17].
- **보정 · 검증 · 생산**: 35 % SC 유동 곡선 (8 전단률) 에 표면 에너지 · 마찰 (모든 접촉 쌍) 을 Optuna TPE 로 맞춤 (비용 = log 점도 RMSE · 정상 도달 조건) → RVE 40 · 50 · 60 µm 확인 → 40 % SC 로 검증 · 모델 한계 정의 → 생산 (SC · 형상 · AM–AM 표면 에너지 · 마찰 바꿈) · 정상 뒤 상자 기울기가 없어질 때까지 더 전단 → 전단 끄고 이완 → 건조 입력 [인쇄 PDF p17].
- **재현 잡음 (4 builds)**: 35 % SC 를 상자 두께 100 µm 로 시드 (입자 선택 · 초기 배치) 만 바꿔 3 번 더 → 같은 물성 4 벌 · `Fig. 9` 의 띠 (± SD) 가 이것 · 부피 등가 구 대조는 같은 입자 · 같은 순서 · 같은 질량 · 개수 [인쇄 PDF p21–p22].

### 4-4. ★ 건조 · 압연 · 탈압 (PDF p18–p21)
- **슬러리 → 막**: z 를 비주기로 바꿀 때 경계를 가로지른 입자를 질량중심 기준으로 다시 감싸고 (HC 구를 가장 적게 자르는 면 z_c 를 바닥으로) 상자를 위아래 0.5 µm 여유로 재설정 → 양쪽 벽으로 천천히 밀어 원래 두께로 [인쇄 PDF p18–p19].
- **건조**: z 비주기 · 바닥 = JKR 점착 벽 (집전체) · 위 = Hertz 벽 · 과감쇠 Stokes 끌림 · **힘 축척 k = 94.75** (E · 표면 에너지 · 압력 · 힘 ÷ k · 시간 × √k) · 압력 서보 식 13 (Δε = 0.5 (P_foil − P_stop)/M · M = −dP/d ln h · 5,000 step 마다) · P_stop 1 atm · 젖음 → 건조 매개변수 단계 바꿈 (표면 에너지 단계마다 ×2 미만 · 마찰 선형) · 공기 점도 0.018 mPa·s · 모세관 다리 대용 (KD-tree · 떨어진 CBD 덩어리에 1 m s⁻¹ 끌림 힘) [인쇄 PDF p19–p20 · 크롭 `txt_p19_…` · `eq_13`].
- **건조 단계 판정**: 20,000 step 마다 집전체 평균 압력 > P_stop/2 이면 '박-표면 망 형성' → P_stop 유지 · 종료 = 평균 압력이 목표 ±5 % 안에서 100,000 step 넘게 · 연속 두 갱신 사이 높이 변화 < 2×10⁻⁵ → 용매 끌림이 사라지고 입자 망만 압력을 받친다 [인쇄 PDF p19–p20].
- **압연 · 탈압**: P_stop 을 실제 250 MPa 까지 → 힘 0 까지 탈압 · 수렴 → 롤을 1 µm 위로 [인쇄 PDF p20].  보정은 150 · 250 MPa 두 점 (위 0 절 ②).
- **압연 보정**: 건조 끝에서 시작해 150 · 250 MPa 두 번 압연 · 비용 = 기공 제곱 오차 합 + 150 → 250 MPa 사이 기공 1 % 감소마다 10 % 벌점 · 16 trial (Sobol 8 + 4 workers × 2 cycles) · 40 % SC 로 검증 · 보정 대상 = 입자 간 점착 · 마찰 [인쇄 PDF p20 · 크롭 `txt_p20_…`].
- **비용**: 생산 한 벌 (구 ≈190,000) ≈35 h · 64 코어 (AMD EPYC 7513) · SEM 부터 끝까지 *"less than two days"* [인쇄 PDF p20 · p35].

### 4-5. ★ 입자 처리 (우리 축 언어로)
- **HC**: 반지름 0.25 µm 구를 0.5 µm 격자에 채운 **강체 다구** (구끼리 힘 계산 제외 · 상대 운동 0) — 접촉 겹침만 있고 **입자 소성 · 파괴 · 형상 변화 0**.  치밀화 = 재배열 + 접촉 겹침 (JKR · Mindlin · 마찰 · 점착) [인쇄 PDF p13 · p15].
- **CBD**: 반지름 0.25 µm 구 하나 (탄소 덩이 + 바인더/용매 기공 50 % 의 유효 밀도) · 바인더 · 용매 = 암시적 배경 (점도 · 끌림만) [인쇄 PDF p13] — 건조에서 CBD 크기 · 밀도를 바꾸는 단계는 본문에 없다 (같은 그룹 CGMD 사슬의 CBSA → CBD 순간 변환과 다름 [카드 대조 · `benhadjali2026_wip_vs_cup_pressing_assb_cathode_dem` §3-8]) · 대신 젖음 → 건조 접촉 매개변수 바꿈 + 모세관 다리 대용 힘 [인쇄 PDF p20].
- **유체**: 슬러리 단계는 HC 형상을 RPY 6×6 저항으로 풀고 (한 몸) · 쌍 윤활은 **같은 크기 두 구 사이 식** (구가 모두 0.25 µm 라 쓸 수 있다고 적음) 을 HC 다구의 구에도 쓴다 [인쇄 PDF p13–p15] → 형상 의존 근거리 윤활은 근사다 [추정].
- **압력 규약**: 건조 · 압연은 힘 축척 k 94.75 로 E · 표면 에너지 · 압력 · 힘을 ÷ k → 모의 압력 P/k = 실제 P — 보고 압력은 **되돌린 실제 값** (250 MPa) [인쇄 PDF p19 · 크롭 `txt_p19_…`].
- **넘김 (후처리)**: 0.1 µm 복셀화 · 분자 ID 로 다구를 실제 입자 복셀로 바꿔 끼움 (Kabsch 방향) · 겹쳐 잃은 CBD 부피는 기공을 거리변환 순으로 채워 되찾음 [인쇄 PDF p22].
- **우리 대응**: 우리 DEM = 강체 구 + 연화 접촉 (E_eff 1.35 GPa) · MPM = SE J2 소성 — 이 논문 DEM 은 '우리 DEM 에 실제 형상 다구 + 슬러리 유체역학을 더하고 소성은 없는 것' 에 가깝다.  압연 압력 (250 MPa) 은 같은 크기대지만 하중 경로 (롤 · 수계 슬러리 건조 막) 가 다르다.

### 4-6. 기법 미니 용어집
- **ViT · Swin-T · DINOv2**: 이미지를 패치 토큰으로 다루는 트랜스포머 · Swin = 이동 창 계층형 (tiny) · DINOv2 = 자기지도 사전학습 ViT (여기서는 ViT-S/14 + register 4 개).
- **Depth Anything V2**: 사진 한 장에서 깊이를 추정하는 단안 깊이 모델 — 여기서 SEM 높이맵의 대용.
- **W₁ (1-Wasserstein)**: 두 1D 분포의 누적 분포 사이 면적 = 분위수 차의 평균.
- **Jensen–Shannon 발산**: 두 분포의 대칭 · 유계 차이 척도 — 탐욕 선택의 목적 함수.
- **Cox–Boolean 모형**: 무작위 점 과정 위에 알갱이 (구 · 타원체 · 판) 를 겹쳐 놓는 확률 기하 모형.
- **강체 다구 (multisphere · rigid aggregate)**: 겹치지 않는 구 여러 개를 한 강체로 묶어 형상을 표현.
- **RPY (Rotne–Prager–Yamakawa)**: 구 사이 원거리 유체 상호작용 이동도 텐서 — 다구 전체의 6×6 저항 행렬을 만든다 (RigidMultiblobsWall).
- **윤활 (lubrication)**: 가까운 두 구 사이 얇은 액막의 squeeze · shear · pump 저항 (식 4–5).
- **JKR · Mindlin**: 점착 있는 탄성 법선 접촉 · 접선 접촉 (점탄성 감쇠 + Coulomb 마찰).
- **Lees–Edwards 경계**: 주기 상자를 미끄러뜨려 단순 전단 (Couette) 을 거는 경계.
- **Cross 모형 · TCS (시간–농도 중첩)**: 전단 담화 점도 식 2 · 농도에 따라 η₀ · λ 를 한 꼴로 옮기는 식 3.
- **Optuna TPE · Sobol**: 베이즈 최적화 (나무 구조 Parzen 추정) · 준난수 초기 표본.
- **Saupe 질서 텐서 · 판 법선 ⟨n_t²⟩**: 장축 정렬도 (최대 고유값 · 0 = 무작위 · 1 = 완전 정렬) · 단축과 두께축 사이 cos² 평균 (0.33 = 무작위 · 1 = 판이 눕는다).
- **Sa**: 표면 높이맵의 산술 평균 높이 편차 (본문 정의는 *"absolute standard deviation of the height map values"* [인쇄 PDF p22–p23]) — 전극 불균일의 지표.

## 5. Figure set
| Fig | 내용 | 우리가 참고할 점 |
|---|---|---|
| `Fig. 1` | 전체 흐름 (SEM → ViT → 입자 선택 → DEM 슬러리 · 건조 · 압연) | 단계 경계의 넘김 양 (분포 → 입자 집합) |
| `Fig. 2` | 다공 고체 → 입자 생성 · 높이맵 합성 | 합성 학습 자료의 꼴 |
| `Fig. 3` | 보정 흐름 (Sobol → TPE · 비용 RMSE) | 결과 전 보정 대상 · 검증 분리 |
| `Fig. 4` | 생산 흐름 | — |
| `Fig. 5` | 합성 시험 높이맵 한 장 (입자 658 개 · 최대 지름 중앙값 21 voxel — 그림 안 글자) 의 6 지표 누적 분포: 참 · Swin-T 예측 · 탐욕 선택 (캡션 PDF p25 · FIB-SEM 없음) | 시험 한 예에서 예측 ↔ 참이 거의 겹친다 · 납작도 · 볼록도는 왼쪽 (작게) 으로 밀린다 [판독] |
| `Fig. 6` | FIB-SEM ↔ 예측 지표 분포 | 2D→3D 오차 크기 (§3-A) |
| `Fig. 7` | 부피 등가 지름 누적 분포 — 분급 실측 ↔ Swin-T | 끝단 (작은 · 큰 입자) 에서 어긋남 [인쇄 PDF p27] |
| `Fig. 8` | 바인더 · 슬러리 유동 곡선 실측 · 모의 | 35 % SC 보정은 ≈0.3–1000 s⁻¹ 전 구간 맞음 [판독] · 40 % SC 검증은 저전단 (< 10 s⁻¹) 실패 [인쇄 PDF p28] (§3-C) |
| `Fig. 9` | 슬러리 구조 · 100 / 1000 s⁻¹ 점도 · CBD Z | 형상 · 마찰 · SC 의 점도 효과 (§3-C) |
| `Fig. 10` | 압연 전극 단면 (실제 · µ 0 · 구 · 구 µ 0) | 구 + 낮은 마찰이 가장 얇다 — 높이 ≈1 : 0.87 : 0.81 : 0.71 [판독] |
| `Fig. 11` | 기공 단면 · 기공 vs µ · Z · Sa · 장축 질서 · 판 법선 | ★ §3-C 의 주 근거 |
| `Table 1` · `Table 2` · `Table 3` | ML 성능 · FIB-SEM 대조 · 기공 보정/검증 | §3 |

## 6. Post-processing
- CBD–CBD RDF (bin 0.02 µm) 를 0.525 µm 까지 적분 → 배위수 Z · Saupe 질서 텐서 Q (식 14 · 신장도 < 2/3 입자) · 판 법선 ⟨n_t²⟩ (납작도 < 2/3 · 1 = 평행 · 0.33 = 무작위) · 0.1 µm 복셀화 + Kabsch · 높이맵 Sa [인쇄 PDF p22 · 크롭 `eq_14`].
- 굴곡도 · 전도도 · 전기화학 계산은 **하지 않았다** — Z 를 전자 전도의 '지표', 배향을 굴곡도의 '지표' 로 둘 뿐 [인쇄 PDF p6].

## 7. 우리와 대비 — DFT / DEM 나눠서
### 7-1. DEM 쪽 (주 갈래)
- **관련도 중간**: 같은 '실제 형상 DEM 제조 사슬' 계보 (Ngandjong 2021 → Xu 2023 → Alabdali 2023 → Weitze 2024) 의 Na 이온 HC 판이고 **슬러리 유체역학이 새것**이다.  우리는 슬러리 단계가 없고 건조 분말 냉간 압밀이라 그 부분은 닿지 않는다.
- ① **형상 · 마찰 → 기공 하한** [판독 Fig. 11(b)] — 우리 D0 의 '구 근사가 압밀을 과대평가 (기공 과소)' 방향과 같다.  다만 이 논문 입자는 **강체 · 소성 0** 이라 '형상 때문에 못 들어가는 공극' 만 보이고, 우리 SE 처럼 입자가 눌려 채우는 길은 없다.
- ② **압축 한계 벌점** [인쇄 PDF p20] — 보정이 '150 → 250 MPa 에서 거의 안 줄어야 한다' 를 강제했다.  우리 Heckel 곡선 (압력에 따라 계속 치밀화) 과 정반대 설계 · **압력 축의 정보를 쓰지 않은 보정**이라 압밀 곡선 대조 표적으로 쓰지 않는다.
- ③ **실험 = 변위 제어 30 % · 모의 = 압력 250 MPa** — 둘을 잇는 근거 없음 [미확인].  우리 단계 0 (기공 연산자 · 결과 전 등록) 의 '조건' 칸에 하중 · 변위 둘 다 적자는 근거 사례.
- ④ **힘 축척 k = 94.75** 로 E · 표면 에너지 · 압력을 나눴다 [인쇄 PDF p19] — 우리 DEM 18 배 연화 (E_eff 1.35 GPa) 와 같은 부류의 '강성 낮추기 · 시간 늘리기'.  이 논문은 압력도 같이 ÷ k 해서 **실제 압력으로 되돌려 보고**한다 — 우리가 연화한 압력을 보고할 때 되돌림 규약을 같이 적어야 한다는 같은 문제.
- ⑤ **탈압 절차** — 힘 0 까지 · 수렴 · 롤 1 µm 위 [인쇄 PDF p20] — 우리 단계 6 의 절차 대조.  되돌아옴 양은 없다.
- ⑥ **바닥 (집전체 쪽) 기공이 가장 높다** [판독 Fig. 11(a)] — 벽 효과.  우리 펠릿 다이 벽 · 판 근처 기공 보고 때 같은 꼴을 따로 본다.

### 7-2. DFT 쪽
- **없음** — 제일원리 계산 · 원자 단위 값 · 그런 인용 0 (본문 · 참고문헌 70 개 확인).  `comparison_vs_ours.md` · `INDEX.md` 에 행을 만들지 않는다.

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나
(우리 값 = 정독 지시서: DEM 18 배 연화 · E_eff 1.35 GPa · 순수 SE Heckel P_y 138 MPa / MPM E 1.53 GPa · σ_y 0.30 GPa · ν 0.49 / 랩 기준 순수 SE 기공 10–13 % · 진밀도 1.64 g/cm³ — 고정 · 판정 대상 아님)

| 이름 | 이 논문이 주는 것 | 못 주는 것 · 한정어 |
|---|---|---|
| **단계 0** (기공 연산자 · 판정 기준 결과 전 등록) | 실험 기공 = 펀치 10 곳 질량 · 두께 (식 1) · 보정 · 검증 분리 (35 % 보정 · 40 % 검증) · 변위 ↔ 압력 불일치 사례 (§7-1 ③) | 검증 1 점 · SI 없음 |
| **단계 1–3** (3D 메모리 · 2D MPM · 접촉 표현) | 구 0.25 µm 격자 다발 = 강체 형상 표현의 해상도 선택 · 190,000 구 ≈35 h · 64 코어 [인쇄 PDF p20–p21] | MPM · 변형 입자 없음 |
| **단계 4** (3D 순수 SE · σ_y 맞춤) | 없음 (강체) | — |
| **단계 5** (3D 복합 압밀) | 형상 · 마찰 → 기공 지도 (§3-C) · 벽 쪽 기공 | 소성 0 · 압축 한계를 보정으로 강제 |
| **단계 6** (탈압 · 되돌아옴) | 탈압 절차 · 탈압 뒤 배향 변화 (µ 0 S ≈0.065 → ≈0.045 [판독 Fig. 11(e)]) | 되돌아옴 두께 · 기공 숫자 없음 (Video S3 만) |
| **단계 7** (형상 · 피복 · 수송) | 배향 · Z 를 수송 '지표' 로 둔 사례 | 굴곡도 · 전도도 계산 0 |
| **후보 D0** (지금 DEM) | 연화 · 압력 되돌림 규약 (k 94.75) 의 이웃 사례 · 형상 효과 방향 | 값 전이 0 |
| **후보 A′-0 · A · A′ · B · C · C′** | 없음 | — |
| **후보 M0** (균질화 압밀) | 없음 | — |
| **U0–U6** | 없음 | — |
| **R1–R7** | 없음 (전기화학 · 수송 계산 없음) | — |
| **결과 전 대조 항목** | 'µ 를 0 → 1 로 바꿀 때 기공이 단조 증가 · 0.2 위 완만' 은 강체 DEM 의 일반 꼴로 우리 강체 AM 쪽 대조에 쓸 만함 [추정] | 재료 · 압력 규약이 달라 숫자는 아님 |

- **재료 · 차원 · 조건 차이**: HC (판 · 각진 입자 · 수 µm) · 수계 슬러리 · 롤 압연 · Na 이온 ↔ 우리 LPSCl + NCM 건조 분말 · 다이 냉간 압축 · 3D DEM (양쪽 3D).

## 9. 인용 가능 문장 (표지 그대로)
- "Specifically, it showed that spherical particles coupled with low particle friction (which is linked to defects, and surface roughness) can allow electrodes to be compacted to around 32% porosity." [인쇄 PDF p36 · 크롭 `txt_p36_…`]
- "… at lower shear rates, the contribution of network formation due to Brownian and DLVO forces impact the slurry rheology. Such forces are not captured in this model." [인쇄 PDF p28 · 크롭 `txt_p28_…`]
- "However, both SD and LD are formulated analytically for spherical particles." [인쇄 PDF p5 · 크롭 `txt_p5_…`]
- "Post shear, all the alignments are partially lost since the elastic stress stored in the particle contacts during shear relaxes …" [인쇄 PDF p33]

## 10. 주의/한계 (over-claim 방지 · 원문 비판)
- **DEM 한계 (i) — 저자 말**: 저전단 (< 10 s⁻¹) 점도 실패 — **40 % SC 검증에서** (35 % SC 보정은 ≈0.3 s⁻¹ 까지 맞음 [판독 Fig. 8]) · Brownian · DLVO 없음 · 초기 배치 무작위라 균일 분산만 · 단안 깊이 추정은 높이맵의 대용일 뿐 [인쇄 PDF p28 · p36].
- **(ii) 소성 · 큰 변형**: 입자는 끝까지 **강체 다구** · 파괴 · 소성 0.  치밀화 한계는 마찰 · 점착 보정과 '압축 한계 벌점' 으로 맞춘다 — 우회가 아니라 **강제**다 (§7-1 ②).
- **(iii) 2D ↔ 3D**: 2D SEM → 3D 지표는 합성 높이맵으로 학습한 ViT 추정 · FIB-SEM 중앙값과 신장도 −18 % · 최대 지름 +23 % [카드 산술 Table 2].  DEM 자체는 3D.
- **(iv) 하중 제거**: 탈압 절차만 있고 되돌아옴 양 · 잔류응력 숫자 없음 (§0 ③).
- **원문 문제** [인쇄 · 우리 대조]:
  1. PDF p32: *"Error! Reference source not found."* (깨진 상호 참조) [크롭 `txt_p32_…`].
  2. 같은 자리에서 압연 검증을 **45 % SC** 라고 쓰지만 `Table 3` 과 방법 절 (PDF p20) 은 **40 % SC** — 45 % SC 는 외삽 경우다.
  3. `Fig. 9` 캡션 (b) · (c) 가 둘 다 *"viscosity at 100 s-1"* — 그림 (c) 는 1000 s⁻¹ [판독].
  4. 본문 PDF p28 *"calibration case is plotted in Figure 9(b)"* — 유동 곡선은 `Fig. 8` 이다 (9(b) 는 100 s⁻¹ 막대) [추정].
  5. 구형도 정의가 *"particle volume … circumscribing circle"* (부피 ÷ 원) [인쇄 PDF p9] — 차원이 맞지 않는 표기 · 실제 정의 [미확인].
  6. 결론 *"within 1% of porosity"* ↔ 40 % SC 검증 1.1 %p (§3-B).
  7. 초록 *"rapid prediction of electrode microstructure and transport properties"* — 수송 물성은 계산하지 않았다 (지표만 · §6).
  8. SI = *"doi:XYZ"* 자리표시 [크롭 `txt_p38_…`] · Table 3 머리 *"1000 s1"* (위첨자 빠짐) · *"Jenson-Shannon"* 철자 · *"also showed also showed"* 중복 (PDF p35).
  9. `Fig. 5` 패널 글자 ↔ 캡션 한 칸 어긋남: 그림은 (a)–(f) = 6 지표 누적 분포 · (g) = 높이맵인데 캡션은 (a) = 높이맵 · (b)–(g) = 분포 [인쇄 PDF p25 · 그림 대조].
  10. `Fig. 6` 캡션은 *"The shaded region represents one standard deviation"* · 그림 범례는 *"Range over images"* — 띠의 정의가 둘 [인쇄 PDF p27].
  11. 유변 측정 범위 본문 *"0.1–100 s-1"* [인쇄 PDF p9] ↔ `Fig. 8` 실측 슬러리 점 ≈0.02–630 s⁻¹ [판독].
  12. 본문 *"Comparing the RDF of slurry before and after shear, it can be seen that the local density of CBD increases"* · *"shear allows … creating subsequent particle networks"* [인쇄 PDF p29] ↔ `Fig. 9(d)` 의 Z 는 모든 경우 전단 전 (실제 ≈1.53) > 100 s⁻¹ (≈1.4) > 1000 s⁻¹ (≈1.2) [판독] — RDF 봉우리 높이 (Fig. S12 · 없음) 와 Z 가 다른 말을 할 수 있으나 본문만으로는 풀리지 않는다 [미확인].
  13. *"The electrodes obtained from spherical particles shows the highest CBD-CBD contact"* [인쇄 PDF p33] ↔ 판독상 최고 압연 Z 는 실제 형상 µ 0 ≈3.51 (구 ≈3.29 · 구 100 s⁻¹ ≈3.32) [판독 Fig. 11(c)].  *"two highest surface roughness … higher solid content"* 은 건조 Sa 에서만 맞음 (§3-C).
- 실험 · 모의 모두 같은 그룹 · 같은 PAC-2F 한 종 · 검증 1 점 · 동료 심사 전 — 숫자 인용은 원 그룹의 저널 판이 나오면 다시 본다.

## 11. 참고문헌 — 우리가 더 볼 것 (원문 목록 서지 그대로)
1. [12] S. Saravanan, I. Cardenas-Sierra, … , Assessing Mesoscale Heterogeneities in Hard Carbon Electrodes Through Deep Learning-Assisted FIB-SEM Characterization, Manufacturing and Electrochemical Modeling, *Advanced Energy Materials* (2026) e06765. — 같은 HC 의 FIB-SEM 분할 · 전기화학 · 카드 없음.
2. [10] · [20] M. Nikpour, … , D.R. Wheeler, A Model for Investigating Sources of Li-Ion Battery Electrode Heterogeneity: Part I / Part II, *J. Electrochem. Soc.* 168 (2021) 060547 · 120518. — 건조 · 압연 DEM 과 형상 · 강성 · 카드 없음 (이름만 다른 카드에).
3. [15] T. Lombardo, A.C. Ngandjong, A. Belhcen, A.A. Franco, Carbon-Binder Migration: A Three-Dimensional Drying Model for Lithium-ion Battery Electrodes, *Energy Storage Materials* 43 (2021) 337–347. — 건조 DEM · 카드 없음.
4. [21] I. Srivastava, D.S. Bolintineanu, J.B. Lechman, S.A. Roberts, Controlling Binder Adhesion to Impact Electrode Mesostructures and Transport, *ACS Appl. Mater. Interfaces* 12 (2020) 34919–34930. — 점착 ↔ 미세구조 · 수송 · 카드 없음.
5. [9] H. Raj, S. Saravanan, … , A.A. Franco, Exploring processability limitations of commercial hard carbon for negative electrodes of Na-ion batteries, *Journal of Power Sources* 661 (2026) 238588. — 이 논문의 실험 쪽 짝 · 카드 없음.

## [미확인] 목록
- Table S1–S4 (보정된 표면 에너지 · 마찰 · 점착 · E · 감쇠) · Fig. S1–S14 · Video S1–S3 — SI 가 붙어 있지 않다.
- 실험 캘린더 (두께 30 %) 와 모의 250 MPa 의 대응 근거 · 실제 롤 하중.
- 저널 판 여부 · 권 · 쪽.
- 구형도의 실제 정의.

## 원문 대조 기록 (2026-12-18)
- PDF p1–p3 서지 · ChemRxiv 게시일 · DOI · 라이선스 · '동료 심사 전' 표지 직접 확인.  업로드 파일 이름이 '12번 arxiv' 로 불렸지만 **ChemRxiv** 다.
- 중복 확인: 제목 · DOI · 'Saravanan' · 'hard carbon' · 'Vision Transformer' grep — 기존 카드 없음.
- 참고문헌 70 개를 정본 카드와 대조 (위 이웃 다섯).  [18] Weitze 2024 = `wet_processing_resolved_am_ssb_cathode_manufacturing`.
- 그림 11 장 · 표 3 장 직접 열람.  Fig. 7 · Fig. 11 은 그림과 캡션이 다른 쪽이라 손으로 이어 붙였다 · 도구가 잡은 'Table S3' (본문 문단) 는 지웠다.
- **2 차 검수 (2026-12-18 · 내부 검수 지적 반영)**: ① '입자 658 개' 를 FIB-SEM 에서 `Fig. 5(g)` 합성 시험 높이맵으로 바로잡음 (본문 · 그림에 FIB-SEM 입자 수 없음) ② `Fig. 5` 설명에서 'FIB-SEM 분할' 삭제 (캡션 PDF p25 = 합성 시험 예측만) ③ µ 1 형상 차 9 → 8.5 %p (화소 판독: 실제 0.546 · 구 0.461) ④ 점도 범위를 35 % 보정 ≈0.3–1000 s⁻¹ · 40 % 검증 > 10 s⁻¹ 로 나눔 ⑤ `Fig. 11(c)(d)` 에 µ 0.05 · 40 % SC Sa · Sph. 100 s⁻¹ 추가 · `Fig. 9(a)(d)` · `Fig. 10` · `Fig. 8` 판독 추가 — 판독은 그림 PNG 에서 축 눈금 화소로 눈금을 맞춰 표식 중심을 잰 값 (±표기) ⑥ §3-D 절별 결과 · §4 하위 절 · 용어집 · Q&A 5 쌍 추가 ⑦ 원문 문제 9–13 추가.
- 크롭 재점검 (12-18): 식 13 장 · 문장 11 장 전부 다시 열어 봄 + PDF 글자층 줄 상자와 크롭 경계 대조 — 잘린 줄 · 이웃 줄 조각 없음 → 다시 자른 크롭 없음.

## 🔗 관련 카드
- 같은 그룹 제조 사슬: [`ngandjong2021_dem_calendering_digital_twin`](ngandjong2021_dem_calendering_digital_twin.md) · [`xu2023_realistic_am_shape_cgmd_calendering`](xu2023_realistic_am_shape_cgmd_calendering.md) · [`xu2023_dem_bonded_particle_fracture_calendering`](xu2023_dem_bonded_particle_fracture_calendering.md) · [`alabdali2023_cgmd_wet_manufacturing_ssb_cathode`](alabdali2023_cgmd_wet_manufacturing_ssb_cathode.md) · [`wet_processing_resolved_am_ssb_cathode_manufacturing`](wet_processing_resolved_am_ssb_cathode_manufacturing.md)
- ML + DEM 제조: [`galvezaranda2025_paml_vgg16_dem_slurry_drying`](galvezaranda2025_paml_vgg16_dem_slurry_drying.md) · [`duquesnoy2023_ml_multiobjective_manufacturing_optimization`](duquesnoy2023_ml_multiobjective_manufacturing_optimization.md)
- Na 이온 DEM 전극: [`wang2026_sodium_gradient_electrode_dem_biobjective_optimization`](wang2026_sodium_gradient_electrode_dem_biobjective_optimization.md)

## 🗨️ Q&A 로그
<!-- "Q&A 작성해줘" 트리거 시 직전 질문/답 누적 · 아래 5 쌍은 카드 2 차 검수 (12-18) 때 원문만으로 답한 씨앗 -->
- **Q1. 실제 형상 대신 부피 등가 구를 쓰면 압연 기공이 얼마나 틀리나?**
  A. 같은 공정 · 같은 건조 µ 에서 구가 ≈8.5 (µ 1) – 12 %p (µ 0) 낮다 [판독 Fig. 11(b) · 카드 산술].  구 + µ 0 은 ≈0.32 까지 내려간다 (결론 *"around 32% porosity"* [인쇄 PDF p36]).  강체 HC 라 '형상 때문에 못 들어가는 공극' 만의 효과이고, 입자가 눌려 채우는 길은 모델에 없다.
- **Q2. 압연 압력 250 MPa 를 우리 압밀 곡선 표적으로 쓸 수 있나?**
  A. 아니다.  압연 보정 비용이 150 → 250 MPa 사이 기공이 1 % 줄 때마다 10 % 벌점을 줘서 250 MPa 를 '이미 압축 한계' 로 만들었고 [인쇄 PDF p20], 실험 캘린더는 두께 30 % 감소 (변위) 인데 모의는 250 MPa 압력 서보라 둘을 잇는 근거가 없다 [미확인].  압력축 정보가 없는 한 점 보정이다.
- **Q3. 슬러리 점도 모델은 어느 전단률 범위에서 믿을 수 있나?**
  A. 보정 경우 (35 % SC) 는 모의 8 점 ≈0.3–1000 s⁻¹ 전부 실측을 따라간다 [판독 Fig. 8].  검증 경우 (40 % SC) 는 > 10 s⁻¹ 에서만 맞고 [인쇄 PDF p28] 그 위에서도 모의가 ≈15–35 % 낮다 [판독].  저전단 실패 원인은 Brownian · DLVO 망 형성이 모델에 없어서라고 저자가 적는다 [인쇄 PDF p28].
- **Q4. 탈압 (언로딩) 뒤 되돌아옴 양이 나오나?**
  A. 숫자로는 없다.  절차만 있다 — 250 MPa → 힘 0 까지 내린 뒤 수렴 · 롤을 전극 위 1 µm 로 [인쇄 PDF p20].  되튐은 Video S3 (SI 없음) 로만 말한다 [인쇄 PDF p32].  탈압 쪽 유일한 수치는 배향: µ 0 장축 질서 S 하중 ≈0.064 → 탈압 ≈0.043 [판독 Fig. 11(e)].
- **Q5. 코팅 전단률 (100 ↔ 1000 s⁻¹) 은 최종 전극에 무엇을 남기나?**
  A. 구 형상 전극에서 압연 CBD 배위수는 ≈3.29 ↔ 3.32 로 같고 [판독 Fig. 11(c) · 본문 *"No difference"* 인쇄 PDF p33], 압연 표면 거칠기 Sa 만 1000 s⁻¹ ≈1.27 → 100 s⁻¹ ≈1.09 µm 로 낮아진다 [판독 Fig. 11(d)].  슬러리 단계에서는 높은 전단률이 CBD Z 를 낮추지만 (≈1.4 → ≈1.2 · 실제 형상 [판독 Fig. 9(d)]) 압연 뒤엔 그 차이가 사라진다.
