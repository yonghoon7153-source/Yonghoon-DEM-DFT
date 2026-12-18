<!-- digest 표준 양식 (DEM 계산 + ML + 실험 카드 · standard depth).  형식 이웃 = li2026_chemomech_challenges_ssb_atomistic_to_macroscopic_review.md (같은 날 듀엣 카드) · xu2023_realistic_am_shape_cgmd_calendering.md (같은 그룹 · 실제 형상 DEM).
     쪽 표기 = PDF 쪽 (1–43 · 1–2 = ChemRxiv 표지 · 인쇄 쪽 1 = PDF 3 · 본문 PDF 3–36 · 참고문헌 PDF 37–43).  크롭 파일 이름의 p 번호도 PDF 쪽이다.
     SI: 본문이 Table S1–S4 · Fig. S1–S14 · Video S1–S3 을 가리키지만 원문 'Supplementary Materials' 칸은 "doi:XYZ" 자리표시 (PDF p38) — 프리프린트에 SI 가 붙어 있지 않다.  1저자 12-18: SI 없음 · 본문만 카드.
     값 표지: [인쇄] = 본문 · 표 · 캡션에 적힌 것 · [판독] = 그림에서 읽은 값 (≈ · 축 눈금 기준) · [카드 산술] · [추정] · [미확인].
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
  1. **실제 형상 ↔ 부피 등가 구 · 마찰 µ 의 압연 기공 지도** [판독 Fig. 11(b)]: 실제 형상 µ 0 ≈ 0.44 → µ 1 ≈ 0.55 · 구 µ 0 ≈ 0.32 → µ 1 ≈ 0.46 — 형상 차이가 같은 µ 에서 기공 ≈ 9–12 %p.  µ 0.2–0.25 위로는 거의 선형으로 완만하다 [인쇄 PDF p32].  우리 '형상 · 마찰이 압밀 하한을 정한다' 는 서술의 외부 사례 (HC · Na 이온 · 강체 — 값은 옮기지 않는다).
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
흔한 2D 분말 SEM 에서 ViT 로 3D 형상 분포를 뽑아 대표 HC 입자 (강체 0.25 µm 구 다발) 를 고르고, 형상 의존 유체역학을 넣은 DEM 슬러리 → 건조 → 압연을 이틀 안에 돌려 점도 (10–1000 s⁻¹) 와 압연 기공 (35 % SC 보정 · 40 % SC 검증 1 점) 을 맞췄다 — 형상 · 마찰이 기공을 크게 바꾸지만 (구 + 낮은 마찰 ≈ 32 %) 입자는 끝까지 강체다.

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
- FIB-SEM 해상도 x·y ≈10 nm · 밀링 방향 100 nm · 입자 658 개 [인쇄 PDF p26 · 크롭 `txt_p26_…` · Fig. 5(g)].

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
| Fig. 11(b) 압연 기공 vs 건조 HC–HC µ | 실제 형상 µ 0 ≈0.44 · 0.05 ≈0.47 · 0.25 ≈0.515 · 1 ≈0.55 / 구 µ 0 ≈0.32 · 0.05 ≈0.355 · 0.25 ≈0.405 · 1 ≈0.46 / 실측 35 % SC 선 ≈0.52 |
| Fig. 11(a) 두께 방향 기공 | 실제 µ 0.249 ≈0.49–0.60 (집전체 쪽 0.60) · 구 µ 0.249 ≈0.35–0.51 · 실제 µ 0 ≈0.41–0.53 · 구 µ 0 ≈0.28–0.43 — 바닥 (z/H ≈0.05) 이 늘 가장 성기다 (벽 효과) |
| Fig. 11(c) CBD 배위수 Z | 건조 ≈1.75–2.4 → 압연 35 % SC ≈2.55 · 구 ≈3.3 · µ 0 ≈3.5 · µ 1 ≈2.2 · 40 % ≈2.65 · 45 % ≈2.48 |
| Fig. 11(d) 거칠기 Sa (µm) 건조 / 압연 | 35 % SC 1.55 / 1.05 · 구 1.66 / 1.27 · µ 0 1.39 / 0.79 · µ 1 1.62 / 1.37 · 45 % SC 1.88 / 1.32 |
| Fig. 11(e) 장축 질서 S | 전단 전 ≈0.03 → 전단 중 ≈0.29 → 이완 ≈0.155 → 건조 ≈0.11 → 탈압 ≈0.10 (µ 0 ≈0.045) |
| Fig. 11(f) 판 법선 ⟨n_t²⟩ | 전단 전 ≈0.33 (무작위) → 전단 중 ≈0.455 → 이완 ≈0.38 → 건조 · 탈압 ≈0.37–0.40 |
| Fig. 9(b)(c) 정상 점도 (Pa·s) | 100 s⁻¹: 실제 ≈1.7 · 구 ≈0.9 · µ 1 ≈2.8 · 40 % ≈3.1 · 45 % ≈7.8 / 1000 s⁻¹: 실제 ≈0.38 · 구 ≈0.23 · µ 1 ≈0.71 · 45 % ≈1.88 |
| Fig. 8 유동 곡선 | 40 % SC 1000 s⁻¹ 실측 ≈1.1 ↔ 모의 ≈0.72 Pa·s · 10 s⁻¹ 아래는 모의가 실측을 못 따라감 |
- 구 (부피 등가) 는 같은 공정에서 점도가 ≈절반 · 기공이 ≈9–12 %p 낮다 — 형상이 슬러리와 압연 둘 다를 바꾼다.

## 4. 방법 ★ (DEM · ML · 실험)
- **엔진**: LAMMPS + 사용자 fix (RPY 6×6 저항 · RigidMultiblobsWall 라이브러리 · 경계 없음) [인쇄 PDF p14].
- **입자**: 복셀 입자 → marching cubes 메시 → 0.5 µm 간격 격자 위 반지름 0.25 µm **겹치지 않는 구 다발 · 강체 (molecule file)** · HC 밀도 1.68 g cm⁻³ (골격 1.99 · 나노 기공 15.68 %) [인쇄 PDF p13 · 크롭 `txt_p13_multisphere_…`].  CBD = 반지름 0.25 µm 구 하나 · 질량 = 탄소 50 % (1.8) + 바인더/용매 50 % 평균 · 바인더 · 용매 = **암시적 배경** [인쇄 PDF p13 · 크롭 `txt_p13_cbd_…`].
- **슬러리 힘**: 한 몸 Stokes 끌림 (CBD) · RPY (HC) · 쌍 윤활 식 4–5 (squeeze · shear · pump · 바깥 절단 1.25 d · 안쪽 1.1 r) · JKR 법선 + Mindlin 접선 (점탄성 감쇠 · Coulomb 마찰) · 표면 에너지 식 6 (Hamaker A 1e-19 J · D₀ 0.3 nm → 14.7 mJ m⁻² × 보정 계수) · Lees–Edwards 전단 · CBD 열욕 298 K [인쇄 PDF p14–p15 · 크롭 `eq_04` · `eq_05` · `eq_06`].
- **배경 점도**: Cross 모형 식 2 (η∞ 8.9×10⁻⁴ Pa·s) + 시간–농도 중첩 식 3 (a −0.3850 · b 2.661 wt%⁻¹ · K 0.0762 · p 1.112 · n 0.599 · 153 점 0.009 decade · 한 농도 빼고 0.019 decade) [인쇄 PDF p13–p14 · p28].
- **점도 계산**: η_sim = η_vir (식 7) + η_hydro = 2.5 φ η_bg (Einstein · 식 8) + η_bg (식 9) · 변형 5 뒤 20,000 step 마다 정상 판정 (10 %) [인쇄 PDF p15–p16].
- **시간 축척**: 모의 전단률 0.5 µs⁻¹ 를 동적 유사 (Péclet · Mason · 중력 보존 · Re ≪ 1) 로 실제 전단률에 사상 (식 10–12 · η_bg@set 53.4 mPa·s) · 시간 간격 2.2×10⁻⁵ µs [인쇄 PDF p16–p17 · 크롭 `txt_p16_…`].
- **상자**: 보정 30 µm 입방 (35 % SC: HC 678 · CBD 5,806 · 구 57,697) · RVE 40/50/60 µm 확인 (Fig. S2 · 없음) · 생산 30 × 100 × 30 µm · 전단 100 · 1000 s⁻¹ [인쇄 PDF p14 · p17].
- **건조**: z 비주기 · 바닥 = JKR 점착 벽 (집전체) · 위 = Hertz 벽 · 과감쇠 Stokes 끌림 · **힘 축척 k = 94.75** (E · 표면 에너지 · 압력 · 힘 ÷ k · 시간 × √k) · 압력 서보 식 13 (Δε = 0.5 (P_foil − P_stop)/M · M = −dP/d ln h · 5,000 step 마다) · P_stop 1 atm · 젖음 → 건조 매개변수 단계 바꿈 (표면 에너지 단계마다 ×2 미만 · 마찰 선형) · 공기 점도 0.018 mPa·s · 모세관 다리 대용 (KD-tree · 떨어진 CBD 덩어리에 1 m s⁻¹ 끌림 힘) [인쇄 PDF p19–p20 · 크롭 `txt_p19_…` · `eq_13`].
- **압연 · 탈압**: P_stop 을 실제 250 MPa 까지 → 힘 0 까지 탈압 · 수렴 → 롤을 1 µm 위로 [인쇄 PDF p20].  보정은 150 · 250 MPa 두 점 (위 0 절 ②).
- **비용**: 생산 한 벌 (구 ≈190,000) ≈35 h · 64 코어 (AMD EPYC 7513) · SEM 부터 끝까지 *"less than two days"* [인쇄 PDF p20 · p35].
- **실험**: Dispermat 1200 rpm · PDL250 롤투롤 0.3 m min⁻¹ · 오븐 60/75 °C · 콤마 갭 50–225 µm (100 µm 선택) · BPN250 캘린더 롤 25 cm · 최대 선하중 5×10⁵ N m⁻¹ · **두께 30 %** · 60 °C · 0.5 m min⁻¹ · 기공 = 펀치 10 곳 질량 · 두께 (식 1) · Kinexus Lab+ 10 mm 평판 · 0.1–100 s⁻¹ · 25 °C [인쇄 PDF p8–p9].
- **ML**: Swin-T (ImageNet-1k) · ViT-S/14 + 4 registers (DINOv2) · 머리 Linear 256 → GELU → dropout 0.1 → Linear 20 · softplus 증분으로 분위수 단조 · W₁ 손실 · 최대 지름은 로그 · 처음 5 epoch 백본 고정 · 실제 SEM (FEI Quanta 200-FEG) 은 Depth Anything V2 (ViT-S) 깊이 → 모델 · 대표 입자 = Jensen–Shannon 합 탐욕 선택 [인쇄 PDF p10–p12].

## 5. Figure set
| Fig | 내용 | 우리가 참고할 점 |
|---|---|---|
| `Fig. 1` | 전체 흐름 (SEM → ViT → 입자 선택 → DEM 슬러리 · 건조 · 압연) | 단계 경계의 넘김 양 (분포 → 입자 집합) |
| `Fig. 2` | 다공 고체 → 입자 생성 · 높이맵 합성 | 합성 학습 자료의 꼴 |
| `Fig. 3` | 보정 흐름 (Sobol → TPE · 비용 RMSE) | 결과 전 보정 대상 · 검증 분리 |
| `Fig. 4` | 생산 흐름 | — |
| `Fig. 5` | 합성 입력 예측 · FIB-SEM 분할 | — |
| `Fig. 6` | FIB-SEM ↔ 예측 지표 분포 | 2D→3D 오차 크기 (§3-A) |
| `Fig. 7` | 부피 등가 지름 누적 분포 — 분급 실측 ↔ Swin-T | 끝단 (작은 · 큰 입자) 에서 어긋남 [인쇄 PDF p27] |
| `Fig. 8` | 바인더 · 슬러리 유동 곡선 실측 · 모의 | 저전단 (< 10 s⁻¹) 실패 구간 |
| `Fig. 9` | 슬러리 구조 · 100 / 1000 s⁻¹ 점도 · CBD Z | 형상 · 마찰 · SC 의 점도 효과 (§3-C) |
| `Fig. 10` | 압연 전극 단면 (실제 · µ 0 · 구 · 구 µ 0) | 구 + 낮은 마찰이 가장 얇다 (눈으로) |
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
| **단계 1–3** (3D 메모리 · 2D MPM · 접촉 표현) | 구 0.25 µm 격자 다발 = 강체 형상 표현의 해상도 선택 · 190,000 구 ≈35 h · 64 코어 | MPM · 변형 입자 없음 |
| **단계 4** (3D 순수 SE · σ_y 맞춤) | 없음 (강체) | — |
| **단계 5** (3D 복합 압밀) | 형상 · 마찰 → 기공 지도 (§3-C) · 벽 쪽 기공 | 소성 0 · 압축 한계를 보정으로 강제 |
| **단계 6** (탈압 · 되돌아옴) | 탈압 절차 · 탈압 뒤 배향 변화 (µ 0 S ≈0.065 → ≈0.045) | 되돌아옴 두께 · 기공 숫자 없음 (Video S3 만) |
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
- **DEM 한계 (i) — 저자 말**: 저전단 (< 10 s⁻¹) 점도 실패 · Brownian · DLVO 없음 · 초기 배치 무작위라 균일 분산만 · 단안 깊이 추정은 높이맵의 대용일 뿐 [인쇄 PDF p28 · p36].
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

## 🔗 관련 카드
- 같은 그룹 제조 사슬: [`ngandjong2021_dem_calendering_digital_twin`](ngandjong2021_dem_calendering_digital_twin.md) · [`xu2023_realistic_am_shape_cgmd_calendering`](xu2023_realistic_am_shape_cgmd_calendering.md) · [`xu2023_dem_bonded_particle_fracture_calendering`](xu2023_dem_bonded_particle_fracture_calendering.md) · [`alabdali2023_cgmd_wet_manufacturing_ssb_cathode`](alabdali2023_cgmd_wet_manufacturing_ssb_cathode.md) · [`wet_processing_resolved_am_ssb_cathode_manufacturing`](wet_processing_resolved_am_ssb_cathode_manufacturing.md)
- ML + DEM 제조: [`galvezaranda2025_paml_vgg16_dem_slurry_drying`](galvezaranda2025_paml_vgg16_dem_slurry_drying.md) · [`duquesnoy2023_ml_multiobjective_manufacturing_optimization`](duquesnoy2023_ml_multiobjective_manufacturing_optimization.md)
- Na 이온 DEM 전극: [`wang2026_sodium_gradient_electrode_dem_biobjective_optimization`](wang2026_sodium_gradient_electrode_dem_biobjective_optimization.md)

## 🗨️ Q&A 로그
- (비어 있음)
