<!-- digest 2026-12-08 · litdb-curator (메인 세션 요청 · 1저자 12-08 "잘 크롭핑해서 litdb로") — 원문 PDF 54 쪽 전부를 글 층으로 읽고 그림 · 표 15 장을 직접 열어 봤다.
     쪽 표기: 이 digest 의 p.N 은 PDF 쪽이다. PDF p.1 = RSC 'Accepted Manuscript' 표지 (번호 없음 · 표지 그림 속 "H.-P. Loock et al. … Volume 19 Number 1 7 January 2017" 은 RSC 표본 표지 그림이라 이 논문과 무관) · PDF p.2–54 = 원고 "Page 1 of 53" – "Page 53 of 53" (원고 쪽 = PDF − 1).
     크롭 15 장 = 그림 8 + 표 7 = 논문의 그림 · 표 전부. 도구 (tools/litdb/extract_figures.py) 가 그림 6 · 표 5 를 잡았고, 그중 Fig. 1 · Fig. 2 (위에 본문 줄이 섞임) 를 다시 잘랐다.
       손 크롭 = Fig. 5 (p.23–24 두 쪽 이음 · 16 패널) · Fig. 7 (p.32) · Table 6 (p.30–31 이음) · Table 7 (p.36) · 쪽에 걸친 Table 2 (p.17–18) · Table 3 (p.20–21 · 가로 쪽) 는 이어 붙였다. 사유 = figures.json 의 manual_crop.
     DOI 확인: PDF p.1 Crossmark 링크 = 10.1039/D6CP01084A (date_stamp 2026-12-04) · Crossref 조회 (2026-12-08) = 같은 제목 · 저자 세 명 · PCCP · 2026 · 권 · 쪽 미배정 · 라이선스 = RSC 이용약관 (AM 판 · 공개 2027-12-04 부터).
     우리 쪽 수치는 메인 리포 CLAUDE.md (작업 가지 claude/stoic-knuth-NObVQ) 의 판정 · 원장 번호에서만 가져왔다 (`our_dem_baseline.md` 는 이 서랍에서 자리표시) · 숫자마다 출처를 적었다. -->

# Imaging and its application in analysis of electrochemical energy storage devices — Patra, Sethi, Ganguly (PCCP 2026 · Accepted Manuscript · 리뷰)

> slug `patra2026_imaging_segmentation_reconstruction_transport_review` · DOI `10.1039/D6CP01084A` · type `review (영상 획득 · 분할 · 2D→3D 재구성 · microstructure 기술자 porosity · tortuosity · LBM 수송 · ML) + 자체 SEM 임계값 비교 1 건` · PDF `1. Imaging and its application in analysis of electrochemical energy storage devices.pdf` · digested `2026-12-08` · status ✅

> **저자** (p.2): P. Ashis Patra · Smruti Ranjan Sethi · Somenath Ganguly\* — Department of Chemical Engineering, Indian Institute of Technology Kharagpur (Kharagpur-721302, India). \* = 교신 (연락처는 원문 p.2 참조 · 여기 옮기지 않는다).
> **판** (p.1): *"Accepted Manuscript · Published on 04 December 2026"* — 기술 편집 · 교정 전 판 (*"technical editing may introduce minor changes to the text and/or graphics"*). 권 · 쪽 번호는 아직 없다 (Crossref 2026-12-08).
> **자금** (p.44): *"One of the authors (P. Ashis Patra) received financial support from DST ICMap (Storage)"*.
> **자료 진술** (p.54): *"No primary research results, software or code have been included and no new data were generated as part of this review."* — ⚠ 그런데 Table 4 · Fig. 5 · Fig. 7 은 저자들의 **자체 SEM 영상**을 새로 분석한 결과다 (§11 ①).
> **참고문헌**: 157 편 (p.44–53). 자기 그룹 인용 = [65] Sethi & Ganguly 2023 (LBM 확산 경로) · [156] Sethi, Kumawat & Ganguly 2022 (CNN 유효 확산계수) · [147] [148] Sharma & Ganguly (LLZO · 이온전도체 선별 ML).
> 🎤 관련 발표: 확인 안 함 (talks/ 인입 대기열 미확인).

---

## 0. 이 digest 를 읽는 법 — 무엇을 가져오나

- 이 논문은 **리뷰**다. 자체 계산 · 실험은 **딱 하나** — 저자들의 NiO/탄소/니켈 폼 전극 SEM 영상 하나에 임계값 방법 16 개를 걸어 % 기공률을 비교한 것 (Table 4 · Fig. 5) 과, 같은 계열 영상에서 LBM 확산 전선으로 고립 기공을 가린 예시 (Fig. 7 · 원 논문 [65] 의 방법).
- 그래서 숫자는 세 종류로 나눠 표지한다.
  - **[자체]** = 이 논문이 직접 계산해 처음 보고한 값 (Table 4 뿐).
  - **[인용 → [n]]** = 리뷰가 남의 논문 결과를 옮긴 값 — 원 출처 번호를 붙인다. 원 논문은 우리가 열어 보지 않았다 ⇒ **값의 정확성은 이 리뷰 문장까지만 보증**.
  - **[판독]** = 그림에서 눈으로 읽은 대략값 (추세 전용) · **[카드 산술]** = 원문 숫자로 우리가 계산한 값 · **[추정]** / **[미확인]** = 원문에 근거 없음.
- 우리에게 쓸모 있는 것은 셋이다 (§12).
  ① **임계값 하나가 기공률을 결정한다** — Table 4 의 16 값은 우리 산술로 기공률 ≈ T/256 (R² 0.9999) 에 정확히 올라앉는다 = 이 영상에서는 '방법 선택' = '기공률 선택'. SEM 분할 기공률을 우리 DEM 의 실험 앵커로 쓸 때의 경고.
  ② 분할 영상 위 복셀 수송 (TauFactor · PuMA · LBM) 은 우리 STEP3 와 같은 **접촉 저항 없는 가지 (CONTACT_FREE)** 다 — 리뷰는 이 사실을 말하지 않는다.
  ③ 리뷰가 말로만 경고하는 '복셀 해상도 · 부분부피' 불확실성을 우리는 합성 구조에서 **수치로 재 두었다** (CL-25 · CL-24 · d_h/dx 규칙).

## 1. 한 줄 요약

전기화학 에너지 저장 전극의 **영상 획득 (광학 · SEM/FIB-SEM · XCT · MRI · 초음파 · STM · AFM) → 합성 영상 (기하 · 통계 · 물리 기반) → 분할 (임계값 16 종 · CNN/U-Net) → 2D→3D 재구성 · 후처리 → 기술자 (기공률 · 입경 분포 · tortuosity · 투과도 · 결함 · 덴드라이트) → 수송 모델 (Fick · Nernst–Planck · LBM · 망 모델)** 사슬을 한 바퀴 정리한 리뷰.  자체 SEM 하나로 *"분할 방법만 바꿔도 기공률이 크게 달라진다"* (Otsu 44.3 % · 4 방법 제외 시 40.8–57.13 %) 를 보이고, 결론에서 **분할 · 재구성 불확실성을 수송 계산으로 전파해 신뢰구간으로 보고하라**고 권한다.  방법론 지도로는 넓지만 **정량 종합이 거의 없고**, 인용 대응 오류 · 자체 표 내부 비일관 · tortuosity 정의 혼용이 있다 (§11).

## 2. 메타 / 동기 / 질문

| 항목 | 내용 |
|---|---|
| 저자 · 소속 | P. Ashis Patra · Smruti Ranjan Sethi · Somenath Ganguly\* (IIT Kharagpur, 화학공학과) |
| 저널 · 판 | *Phys. Chem. Chem. Phys.* · Accepted Manuscript · 2026-12-04 온라인 · 권 · 쪽 미배정 |
| DOI | 10.1039/D6CP01084A (Crossmark 링크 · Crossref 대조) |
| 유형 | 리뷰 (참고문헌 157) + 자체 SEM 임계값 비교 1 건 (Table 4 · Fig. 5) + 자체 LBM 고립 기공 예시 (Fig. 7) |
| 다루는 계 | LIB 양극 · 음극 (NMC · LCO · 흑연 · Si/C) · Li 금속 · Zn 전지 · 연료전지 (SOFC · PEMFC GDL) · 흐름전지 · 슈퍼커패시터 · 저자 자체 = NiO / 탄소 코팅 니켈 폼 층상 전극 |
| 키워드 (p.3) | Image segmentation, reconstruction, image synthesis, machine learning, dendritic structure, pore level transport |

**동기** (p.2–4): 전극 · 전해질의 기공망이 이온 수송을 정한다 → 수송 모델은 *"representative structures of the electrode and electrolyte"* 와 함께 풀어야 한다 (p.2 초록) → 영상 · 분할 · 재구성 · 기술자 추출 · 모델 투입 경로를 정리한다.  두 갈래를 대비한다 (p.31): *"One involves the direct use of 3D microstructure information in the transport or other models. The other possibility is to extract relevant parameters … and use them in a homogenized model for a less rigorous analysis."*

**리뷰 구조 지도** (PDF 쪽):

| 절 | 내용 | 쪽 |
|---|---|---|
| 1 Introduction | 다공 매체 · 수은압입 · 기체흡착의 한계 → 영상 | p.3–5 |
| 2.1 Physical acquisition | 2.1.1 광학 · 2.1.2 전자 (SEM · FIB-SEM · TEM · STEM) · 2.1.3 X 선 (XCT) · 2.1.4 MRI · 2.1.5 초음파 · 2.1.6 STM · 2.1.7 AFM + Table 1 | p.5–11 |
| 2.2 Image synthesis | 2.2.1 기하 (Voronoi · 프랙털 · RSA · 레벨셋 · 퍼콜레이션 · LBM · Delaunay · QSGS) · 2.2.2 물리 기반 · 2.2.3 통계 기술자 + Table 2 | p.12–18 |
| 3 Image reconstruction | 3.1.1 임계값 분할 (Table 3 · Table 4 · Fig. 5) · 3.1.2 딥러닝 분할 (Fig. 6 · Table 5) · 3.2 렌더링 · 후처리 | p.18–29 |
| 4 Image processing software | Table 6 (12 종) | p.29–31 |
| 5 Characterization | Fig. 7 · 5.1 기공률 · 5.2 입경/기공 분포 · 5.3 tortuosity · 5.4 투과도 · 5.5 결함 (Table 7) · 5.6 전착 · 핵 성장 (덴드라이트) | p.31–38 |
| 6 Reconstructed image in electrochemical modeling | 척도별 모델 (Fig. 8) · Fick vs Nernst–Planck · 불확실성 전파 권고 | p.38–41 |
| 7 Summary and future direction | 다척도 융합 · 디지털 트윈 · operando · 생산 라인 SEM 모니터링 | p.41–43 |

## 3. 핵심 수치 총정리 ★ (원문에 나오는 정량값 전부)

### 3-1. 자체 계산 — Table 4 (p.23) [자체] ★

NiO / 탄소 / 니켈 폼 층상 전극 SEM 그레이스케일 영상 **한 장**에 MATLAB 내장 함수로 16 방법 (p.22).

| 방법 | 임계값 T | % 기공률 | 방법 | 임계값 T | % 기공률 |
|---|---|---|---|---|---|
| Huang | 136 | 53.1153 | Mean | 125 | 48.7937 |
| Intermodes | 143 | 55.8506 | Min Error | 146 | 57.1332 |
| IsoData | 106 | 40.8342 | Minimum | 147 | 57.4819 |
| RenyiEntropy | 50 | 19.4687 | Otsu | 113 | 44.2996 |
| Li | 105 | 41.0246 | Yen | 36 | 14.1857 |
| IJ_IsoData | 106 | 41.5323 | Moments | 123 | 48.1824 |
| MaxEntropy | 36 | 13.8703 | Triangle | 15 | 5.7936 |
| Shanbhag | 127 | 49.6940 | Percentile | 127 | 49.7527 |

- 원문 결론 (p.22): RenyiEntropy · MaxEntropy · Yen · Triangle 을 빼면 *"the % porosity varied from 40.8 to 57.13"* · Otsu 44.3 = *"best estimate of porosity"* (근거 = *"more universally accepted"* · *"use of more information by calculating the variance of the two phases"*).
- ⚠ 표에서 다시 세면 12 방법 범위는 **40.8342 (IsoData) – 57.4819 (Minimum)** — 원문 상한 57.13 은 Min Error 값이고 Minimum 57.48 을 빠뜨렸다 [카드 산술].
- 12 방법 평균 48.97 % · 표준편차 6.12 %p · 16 방법 전체 5.79–57.48 % [카드 산술].
- ★ **우리 재분석 — 기공률 ≈ T/256** [카드 산술 · 우리 해석]: 16 점을 직선 맞춤하면 **기공률 = −0.10 + 0.3916·T (R² 0.99989 · 잔차 표준편차 0.18 %p)** · 기울기 0.3916 ≈ 100/256 = 0.3906.  예: Huang T 136 → 136/256 = 53.125 % (표 53.1153) · Intermodes 143 → 55.859 (55.8506) · Triangle 15 → 5.859 (5.7936).
  - 뜻: 이 영상의 회색조 누적분포가 0–255 에서 거의 **직선** = 히스토그램이 거의 **평평** (두 봉우리 · 골짜기 없음).  그러면 기공률은 영상 내용이 아니라 **T 값 자체**로 정해지고, 16 방법의 차이는 '각 알고리즘이 평평한 히스토그램 어디에 T 를 놓나' 의 차이일 뿐이다.  임계값 1 단계 = **0.39 %p**.
  - 원인 (평활화 등 전처리 · SEM 자동 대비 · 영상 자체) 은 원문에 적혀 있지 않다 → **[미확인]**.  평평한 히스토그램에서 Otsu 는 보통 가운데 (≈127) 근처를 고르는데 원문 Otsu = 113 이라, 임계값 계산 영상과 이진화 영상의 대응도 [미확인].
- ⚠ 표 내부 비일관 [카드 산술]: IsoData 와 IJ_IsoData 는 **같은 T 106** 인데 기공률이 40.8342 ↔ 41.5323 (0.70 %p 차) — 평평한 히스토그램에서 한 계급 몫 (≈0.39 %p) 보다 크다 · Li (T 105) 41.0246 > IsoData (T 106) 40.8342 = T 가 커졌는데 기공률이 줄었다 (단조성 위반).  같은 T 의 다른 쌍 (MaxEntropy ↔ Yen 36: 0.32 %p · Shanbhag ↔ Percentile 127: 0.06 %p) 은 한 계급 안이라 '경계 화소를 어느 쪽에 넣나' 차로 설명된다.

### 3-2. 리뷰가 옮긴 남의 값 [인용]

| 값 | 무엇 | 원 출처 | 쪽 |
|---|---|---|---|
| 380–700 nm | 가시광 파장 (광학 영상 분해능 한계) | 일반 서술 | p.6 |
| 0.01–10 nm | X 선 파장 | 일반 서술 | p.7 |
| 마이크로미터 대 | 기존 micro-XCT 복셀 크기 | [19] Harry 2014 | p.7 |
| 16–21 % | ASSB 복합양극 SEM ML 의미 분할이 수동 분할보다 '이중상 경계 ↔ 방전 용량 직선 관계' 결정에서 더 정확 | [106] Hwang 2025 (*Small* 21, 2410016) | p.25–26 |
| FIB-SEM 700 장 · 750 × 600 px (30 µm × 25 µm) | LCO 양극 · Swin-Fuse (Swin Transformer 부호기 + UPerNet 복호기) 가 IoU 최고 (수치 없음) | [107] Sun 2024 (*APL* 125, 173902) | Table 5 p.27 |
| → 화소 ≈ 40 nm (30 µm / 750 = 40.0 · 25 µm / 600 = 41.7 nm) | | [카드 산술] | |
| XCT 182,697 장 · 128 × 128 px · 2.3 µm (저) / 0.74 µm (고) per pixel | NMC811 · 0.33 C · 100 사이클 뒤 · CNN 이 GAN 보다 MSE −90 % · MAE −40 % (초해상) | [108] Shojaei 2026 (*JMCA* 14, 1063) | Table 5 |
| 256 × 256 px (58 µm × 58 µm) · <5 % | NMC · FIB-SEM 단면 SEM · CNN 확률 재구성 + VGG19 전이학습 · 유효 확산계수 · 영률 예측 오차 <5 % (FEM 대비) | [109] Yang 2024 (*JPS* 603, 234410) | Table 5 |
| → 화소 ≈ 0.227 µm (58 / 256) | | [카드 산술] | |
| TXM 20 nm | NMC811 · 0.33 C 충방전 · U-Net 상 분할 (기공 · SSE · NMC · graphite 의 상별 IoU · mean-IoU) · GNN 으로 NMC 상태 예측 · 이원 ANOVA | [110] Li, Deng, Liu, Hu 2026 (*ACS Energy Lett.* 11, 4334) | Table 5 |
| 99.6 % | NMC 양극 SEM 의 조성 · 전기화학 상태 분류 정확도 (EfficientNet) · Grad-CAM 이 입자 계면 · 입자간 틈을 주 특징으로 | [113] Oh 2024 (*npj Comput. Mater.* 10, 88) | p.28 |
| mIoU 0.96 | cryo-TEM SEI 의 계층 트랜스포머 분할 (DFT 원자 모형으로 모의 HRTEM 학습 자료) | [114] Borshon 2025 (*Adv. Mater. Interfaces* 12) | p.28 |
| 1000 장 | ASSB 공극 3D 구성 FIB-SEM 단면 수 · Avizo Fire | [118] Yamamoto 2016 (*Microscopy* 65, 191) | p.29 |
| 40° | NMC622 전극 재현에서 무공극 바인더 상을 활물질에 붙이는 접촉각 · 바인더 기공 = 가우스 지름 분포 섬유 | [15] Beuse 2021 (*Batteries* 7, 70) | p.32–33 |
| 10 개 Feret 지름 평균 | 2D 기공 크기 · 3D 는 등가 구 지름 평균 | [129] Wen 2020 (투수 콘크리트) | p.33 |
| 100,000 장 (원문 표기 '1,00,000') | 무작위 퇴적 2D 이진 영상 · LBM 으로 기공률 · tortuosity · 투과도 사전 계산 → CNN (합성곱 블록 6 · 7) | [135] Graczyk & Matyka 2020 (*Sci. Rep.* 10, 21488) | p.35 |
| 4.8 µm/pixel · 256 장 | 사암 XCT 재표본 · Otsu → CNN (Huber 손실 · Adam · TensorFlow) 이 기공률 · 비표면적 · 평균 기공 크기 예측 | [136] Alqahtani 2020 (*JPSE* 184, 106514) | p.35 |
| 1200 장 | 곡면 Voronoi 사암형 이진 영상 · COMSOL Navier–Stokes 투과도 → Swin Transformer 전이학습 | [134] Geng 2024 (*Comput. Geotech.* 168) | p.34–35 |
| Avizo 7 | LCO–NMC 복합양극 XCT 잘라 분할 · 메시 · 곡률 | [111] Chen-Wiegart 2013 | p.28 |

- **수치가 없는 항목**: Table 1 (분해능은 '나노미터 · 마이크로미터 · 밀리–센티미터' 말뿐) · Table 2 (계산 비용 '초–분 · 시간–일') · Table 3 · 6 · 7 (설명뿐) · §5.3 tortuosity (값 0) · §5.4 투과도 (값 0) · §6 (값 0).

### 3-3. 그림에서 읽은 값 [판독 · 자릿수만]

- **Fig. 1** (파장 vs 투과 깊이, 양 로그): 이온 ≈ 10⁻¹² m · 10⁻¹⁰ m / 전자 ≈ 10⁻¹²–10⁻¹⁰·⁵ m · 10⁻⁹·⁵–10⁻⁷ m / X 선 ≈ 10⁻¹²·⁵–10⁻⁹ m · 10⁻⁷–10⁻²·⁵ m / 중성자 ≈ 10⁻⁹·⁵–10⁻⁸·⁵ m · 10⁻³·⁵–10⁻² m / 초음파 ≈ 10⁻⁵·⁵–10⁻³ m · 10⁻³–10⁻¹·⁵ m / 가시광 띠 ≈ 10⁻⁸–10⁻²·⁵ m 에 그려져 있고 화살표 'Visible light' 는 ≈ 7 × 10⁻⁷ m · 깊이 ≈ 10⁻⁹·⁵ m.
- **Fig. 7d**: 농도 색 0–1 · 격자 축 0–≈128 (격자 단위) — 왼쪽 경계에서 확산.
- **Fig. 8**: 시간 축 10⁻¹⁷–≈10⁰ s · 길이 축 10⁻¹²–10⁻² m.

## 4. 재료 & 방법 — 리뷰가 다루는 방법 전부 ★

### 4-1. 영상 획득 (2.1 · Table 1 · Fig. 1–4)

- **원리** (p.5): 입사 전자기파가 투과 · 산란 · 흡수 → 신호 세기를 재구성 알고리즘으로 화소 · 복셀 밝기로 → 회색조 영상.  ★ *분해능* (파장 · 회절이 정하는 최소 식별 크기) 과 *화소 크기* (검출기 소자 크기 · 간격 · 배율 · 재구성 매개변수) 를 구분 [10]: *"Reducing the pixel size increases sampling density, but it does not improve resolution beyond the wavelength-imposed limit."* (p.5).
- 짧은 파장 (이온 · 전자 · X 선) = 높은 고유 분해능 · 얕은 투과 / 긴 파장 (중성자 · 초음파) = 깊은 투과 · 큰 척도 평균 [11] (p.5–6 · Fig. 1).
- 2.1.1 **광학** (p.6): 380–700 nm · 투과/반사 · 전기도금 · 용해 · 덴드라이트 in situ 관찰 · in situ 셀 설계 어려움 [12] [13].
- 2.1.2 **전자** (p.6–7): SEM · TEM · FIB-SEM 연속 절편 3D (Fig. 2) · FIB-SEM 으로 기공률 · tortuosity · 입자 연결성 [15] · STEM (HAADF Z-대비 · ABF 로 Li · H · EELS 산화수) [16]–[18].
- 2.1.3 **X 선** (p.7–8): 0.01–10 nm · micro-XCT 마이크로미터 복셀 [19] · 싱크로트론 나노 · XCT + ML [20] · in situ / operando [21]–[23] · 수송 모델 연계 [24] · Li 핏 · 이끼형 Li · 분리막 관통 3D [25] [26] (Fig. 3).
- 2.1.4 **MRI** (p.8): 수소핵 자기공명 · 낮은 분해능 · 긴 시간 · 시간 · 공간 · 화학 분해 정보 · 금속 표면이 방해 · operando MRI 로 농도 기울기 · 덴드라이트 [27]–[30].
- 2.1.5 **초음파** (p.8–9): 비파괴 밀도 · 탄성률 · 계면 · 결정립 · 과충전 이상 감시 [31] [32].
- 2.1.6 **STM** (p.9): 원자 분해 · 탄소 미세기공 · 표면 상태 · 전기촉매 [33] [34].
- 2.1.7 **AFM** (p.9 · Fig. 4): 힘–거리 → 강성 · 영률 · SEI 지도 [35] · in situ EC-AFM 로 Li 석출 · SEI 기계 건전성 [36] · ★ *전고체 계면에선 접촉 불량으로 제한 · 압력 셀 필요* [37] (Lou 2020).
- **Table 1** = 방법별 분해능 · 인공물 · 추출 기술자 · 수송 모델 결과 (§10).
- ⚠ **중성자**는 Fig. 1 과 p.6 문장에 나오는데 **절이 없다** (우리 서랍의 중성자 카드 = `ji2025_operando_neutron_imaging_gradient_catholyte_high_loading_cathode` · `adam2026_operando_neutron_radiography_thick_ssb_cathode_transport_model`).

### 4-2. 합성 영상 (2.2 · Table 2)

| 갈래 | 방법 (원문 순서) | 리뷰의 요지 · 인용 |
|---|---|---|
| 기하 (2.2.1) | i Voronoi 분할 | 씨앗점 = 입자 · 기공 · 결정립 · 가변 주기 Voronoi [47] · 다공 전극 재현 [48] · 입자 형상 · 위상이 유효 수송 · 기계 물성에 주는 영향 [49] [50] |
| | ii 프랙털 | 자기 유사 · 프랙털 미적분 [51] [52] · 프랙털 전극이 평판 · 입자 전극보다 충전 시간 · 표면적에 유리 (같은 가역 용량) [53] |
| | iii RSA | 겹치지 않는 입자를 무작위로 넣어 목표 충전 밀도 · 개수까지 · 가우스 무작위장 + 모의 담금질 + ML [54] · 구 무작위 비겹침 [8] · 3D 전지 전극 [55] (⚠ [55] 제목 불일치 §11) |
| | iv 레벨셋 | 계면 추적 · 위상 최적화 [56]–[58] (SOFC 계면 · 3D Nernst–Planck) |
| | v 퍼콜레이션 | 영상에서 tortuosity 추정 [59] · 2D 영상을 쌓아 3D [60] · 다점 퍼콜레이션 [61] · SOFC 복합 전극 일반화 퍼콜레이션 [62] |
| | vi LBM | 확률 분포 함수 · SOFC XCT 재구성 위 물질전달 [63] · 전해액 함침 · 기포 갇힘 [64] · ★ 2D 영상 위 확산으로 기공 연결성 [65] (저자 그룹) |
| | vii Delaunay 삼각분할 | Voronoi 와 짝 · 섬유 GDL 기공망 [67] [68] (⚠ 저자 귀속 §11) |
| | viii QSGS | 확률 씨앗 + 성장 · 전극 합성엔 '거의 미개척' [69]–[71] |
| 물리 기반 (2.2.2) | 침강 · 충전 · 재배열 (슬러리 · 건조 · 캘린더) | 입경 분포 · 형상 · 충전 동역학이 기공 구조를 정함 [72] |
| 통계 기술자 (2.2.3) | 목표 통계를 맞추는 무작위 재현 [73] · 무작위장 + 커널 합성곱 [74] · 무작위 분할 + 무작위 그래프 + 가우스 무작위장 (흑연 음극) [75] · 네 생성법 비교 [76] · 확률 분포에 임계값 [77] | |

- ★ **DEM 에 대한 문장** (p.17): 통계 재구성은 *"issues of boundary constraints arise when two neighboring solid objects are unable to occupy the same physical space. These overlaps of geometries or points cause artificial blocks or bottlenecks to the flow of ions in the 3D model. To fix this, physics-based models treat these virtual particles as solid with defined mechanical properties (such as elasticity and friction). Thereby, they calculate the explicit force balance based on the discrete element method to prevent overlaps."*  ⇒ 리뷰의 DEM 상 = **겹침을 막는 탄성 · 마찰 강체 구** (우리 DEM 과 다름 — §7).
- **Table 2** (p.17–18): 기하 = 초–분 (CPU) · 통계 = 빠름 (ML 은 오프라인 학습) · 물리 기반 (DEM · 조대화 MD) = **시간–일 (다중 코어 / GPU 클러스터)**.
- Vijayaraghavan [132] (p.34 · 리뷰의 서술): 가우스 반지름 구 · 직육면체 배치 · Monte Carlo 선택 · **ESyS-Particle 의 Hertz 상호작용으로 압축** · Li 농도차 고정 정상 질량유속으로 거시 tortuosity · batts3D (Python).

### 4-3. 분할 (3.1)

- **임계값** (3.1.1 · Table 3 · p.19–21): 16 방법 정의 — Huang (퍼지 · 엔트로피) · Intermodes (두 봉우리 평균) · IsoData (위 · 아래 평균의 평균 반복) · RenyiEntropy · Li (교차 엔트로피 최소) · IJ_IsoData (반복 중앙평균 · 변화 없으면 정지) · MaxEntropy (Kapur) · Shanbhag · Mean · Minimum Error (Kittler–Illingworth 가우스) · Minimum (봉우리 둘 남을 때까지 평활 → 골짜기) · Otsu (클래스 내 분산 최소) · Yen · Moments · Triangle · Percentile.  기타: Kapur 엔트로피 [91] · Tsai 다단계 봉우리 · 골짜기 [96] · 경계장 맞춤 [99] · 볼록 껍질 [100] · 위상 안정 상태 [101].
- 자체 예 (p.22–23): NiO 층 SEM → MATLAB → Table 4 · Fig. 5.  원 논문 계열 [65] 은 SEM 을 작은 하위 영상으로 잘라 그대로 또는 Otsu 이진화 → LBM (p.40).
- 인용 예: Rezaei [102] 실측 기공률 ↔ micro-XCT 분할 기공률 (전역 vs 국소 적응 임계값) · Kim [103] FIB-SEM 에 푸리에 필터 + 전역 임계값 → Si/C–흑연 음극 3D · **Joos [78]**: FIB-SEM 에서 Otsu 임계값이 표면적 · 부피분율 · tortuosity 에 주는 영향 + *"shine-through artefacts such as ion-beam curtaining and shadowing, which shift the local intensity histogram across slices"* (p.23).
- **딥러닝** (3.1.2 · Fig. 6 · Table 5 · p.24–27): 합성곱 → 최대 풀링 → 평탄화 → 완전연결 → 화소 이진 판정.  Lee [104] (Ni 계 양극 SEM CNN) · 합성 + 실영상 혼합 학습 (흑연–Si 음극 탄소 바인더) · StarDist (U-Net) 로 LIB 양극 단층 분할 + 확률 재구성 [8] · Nitturi [105] · Hwang [106] (ASSB).
- ★ **ML 한계 문단** (p.26): 정답 (ground truth) 이 수동 · 기존 분할이면 *"models trained against such references may reproduce existing segmentation biases rather than capture underlying physical microstructures"* · 다른 조성 · 구조 · 분해능 · 촬영 조건에 일반화 안 됨 · 획득 · 분할 · 3D 재구성 불확실성이 기공률 · tortuosity · 연결성 · 유효 수송계수로 전파 → 실험 검증된 학습 자료 · 독립 시험 · 물리 모형 결합 필요.

### 4-4. 렌더링 · 후처리 (3.2) · 소프트웨어 (4 · Table 6)

- 3D 원자료 → 시각화 · 잡음 제거 · 분할 · 강조 · 정량 [111] [112] · 분류 CNN [113] · SEI 분할 [114] · SEM 다배율 특징 융합 SOH [115] · 생성 모형 리뷰 (VAE · GAN · 확산 · 자기회귀) [116].
- **Table 6**: Avizo · Dragonfly · VGStudioMax · Pore3D · 3DMA-Rock · Morpho+ · Fiji ImageJ · Simpleware · scikit-image · **PuMA** (NASA · 기공률 · 비표면적 · 유효 열전도 · tortuosity factor · TauFactor · GeoDict 와 대조 검증 [121]) · **TauFactor** [127] · GeoDict.

### 4-5. 기술자 추출 (5) — 방법의 실제 연산

- **기공률** (5.1 · p.32): 분할 영상에서 *기공 화소/복셀 수 ÷ 전체 수* · 상 부피분율도 같은 방식 · Beuse [15] (FIB-SEM + 3D 모형 · 잡음 제거 → 정렬 → 활물질 · 기공 · 탄소 바인더 분할 → 바인더 재배치 40°) · Almar [128] (자체 MATLAB · 연속 SEM 밝기 기울기를 줄인 뒤 전역 임계값이 낫다).
- **입경 · 기공 분포** (5.2 · p.33): 2D = Feret 지름 10 개 평균 · 3D = 등가 구 · **유클리드 거리 변환** [130] — 거리 지도의 국소 극대 = 내접 최대 구 반지름 → *"the predicted diameters are only accurate for spherical, uniformly dense particles. If the analyzed particles have pores or cracks, the algorithm calculates multiple small particles within the main particle, underestimating the “true” particle size."*
- **tortuosity** (5.3 · p.34): 정의 = *"the ratio of the favored length of fluid paths to the straight-line distance"* (기하 정의) · 실험 · 수치 · 해석 접근 [131] · Vijayaraghavan [132] (위 4-2).
- **투과도** (5.4 · p.34–35): 기공 크기 · 연결성 · 젖음성 · TauFactor · OpenPNM · FEA · batts3D · C++ 자체 코드로 tortuosity factor · 부피분율 · 표면적 · 삼중상 경계 밀도 [133] · Geng [134] · Graczyk [135] · Alqahtani [136].
- **결함** (5.5 · Table 7 · p.35–36): 경계 검출 · 회색 임계값 · 분할 → 학습 기반 (지도 DL [137] · 퓨샷 [139] · 삼중 샴 [140] · 적응 임계값 [141] · VGG [138]).
- **전착 · 덴드라이트** (5.6 · p.36–38): 전기–화학–기계 퍼텐셜 국소 과잉이 핵 생성 [142] · Zn 덴드라이트 operando 싱크로트론 XCT (큰 덴드라이트가 작은 쪽 전류를 빼앗음 · 가지 접촉 · 수소 기포 · 용해로 붕괴) [143] · DenMap 핵 검출 [144] · Li–Li 대칭셀 operando 동영상 + PNP (SEI 위 우선 석출 · 핏 · 극성 반전 뒤 핏 안 핵 생성) [13] · 펄스 충전 [145] · 분리막 압축 변형률 ↔ 기공률 회귀 · 이진화 + 적정 GC [146].  *"The characterization of dendrites in the above-mentioned articles was mostly performed qualitatively, or by counting the number of solid pixels in case of a cross-sectional view."* (p.37).

### 4-6. 수송 모델 (6 · Fig. 8 · p.38–41)

- 척도: 원자 (DFT · MD — 결정 정보 필요) · 메조 (LBM · 확률 모형) · 매크로 (FE · FV · 기공망 · 위상장) (Fig. 8).
- 메조 예: 전착 · 소성 NiO 막의 유효 확산계수 [65] · 투과도 [130] [143] · PNP + 열역학 일관 전기화학 [149]–[151] · 재구성 3D 기공 확산 [152] · 위상장 비등방 확산 [153] · 망 모델 [154] (Henrique, Żuk, Gupta PNAS 2024).
- Fick (농도 기울기만) vs Nernst–Planck (+ 전위 기울기 이동) · 전하 균형 = 전기중성 또는 Poisson (p.38–39).
- Maier [155] 점근 균질화로 2D 영상에서 Knudsen · 이원 확산계수 (Dusty gas) · **Sethi & Ganguly [65]**: SEM 하위 영상 (회색조 또는 Otsu 이진) → **확률적 bounce-back 또는 전 bounce-back LBM** → 농도 전개에서 유효 확산계수 · [156]: LBM 으로 만든 자료로 CNN 이 SEM 에서 직접 유효 확산계수 · 기공률 · 연결성 클래스로 나눠 *다른 클래스로 외삽* 시험 · Neumann [157] τ-factor · 레벨셋.
- ★ **불확실성 문단** (p.40–41): 잡음 제거 · 대비 · 분할 · 형태 보정 · 3D 재구성이 기공–고체 계면을 바꾼다 · *"variations in image segmentation threshold values may produce only marginal changes in the overall porosity but substantially alter the identification of narrow pore throats, interconnections, and isolated voids"* · 복셀 해상도 · 부분부피 · 대표 부피 → *"the predicted properties are to be reported with confidence intervals, instead of single deterministic values"* + 분할 · 재구성 전략 민감도 + 독립 실측 검증.

## 5. 결과 — 절별 상세 (그림 실독 포함)

### 5-1. 영상 획득의 trade-off (Fig. 1 · Table 1)

- Fig. 1 은 파장–투과 깊이 공간에 여섯 탐침을 타원으로 놓는다: 이온 · 전자 (짧은 파장 · nm 이하 깊이) → X 선 (넓은 띠 · µm–mm 깊이) → 중성자 · 초음파 (mm–cm 깊이).  ⇒ **해상도 ↔ 시야 (통계 대표성)** 의 맞바꿈이 리뷰 전체의 축이다 (p.10: FIB-SEM 은 나노 특징에 탁월하지만 시야가 좁아 대표 부피 고려 필요 [15] · XCT 는 마이크로 분해능으로 벌크 분석에 충분하나 고급 분할 필요 [24]).
- Table 1 의 '수송 모델 결과' 열: 광학 = 기공 척도 수송 못 풂 · SEM/FIB-SEM = 작은 부피는 벌크 대표성 부족 · XCT = 통계 대표 수송 모의 가능 (이온 유속에 영향 주는 벌크 불균질) · MRI/초음파 = 열화 ↔ 셀 성능 · 전해질 염 농도 · STM/AFM = 힘–거리 → 강성 · 영률.

### 5-2. 합성 구조 (2.2)

- 기하 모형은 입자 분포 · 기공 연결 · 충전 밀도를 규칙으로 직접 제어 (p.14–15) · RSA 는 *"particularly useful for studying the relationship between particle arrangement and tortuosity in cathode structures"* · 퍼콜레이션 모형은 *"low-volume-fraction or degraded electrodes where continuous pathways become tenuous"* 에 유용 (p.15–16).
- 물리 기반은 제조 공정 (슬러리 · 건조 · 캘린더) 을 흉내 낸다 (p.16) · 통계 재구성의 겹침 문제를 DEM 힘 균형이 해결 (p.17 · 위 인용).

### 5-3. 임계값 비교 — 자체 결과 (Table 4 · Fig. 5) ★

- **무엇을 했나**: 탄소와 NiO 를 차례로 니켈 폼에 올린 층상 전극의 SEM 그레이스케일 영상 하나 → 16 방법 (MATLAB 함수) → 임계값 · % 기공률 (Table 4) · 이진 영상 (Fig. 5).
- **원문 해석** (p.22): 기공률이 방법에 강하게 의존 · 네 방법 제외 시 40.8–57.13 % · Otsu 44.3 = 최선 추정 · *"there are serious implications for the results from transport models based on these estimates"* · 이진 영상들은 비슷하지만 **기공 연결성이 달라** 수송 계산에 영향.
- **Fig. 5 실독**: 검정 = 기공 (Triangle 5.79 % 영상이 거의 흰색이므로) · Huang–Intermodes–Mean–Min Error–Minimum–Otsu–Moments–Percentile 은 같은 큰 기공 그물이 굵기만 바뀐다 · RenyiEntropy · MaxEntropy · Yen 은 고립된 큰 기공 몇 개만 남고 Triangle 은 거의 다 사라진다.  같은 T 쌍 (IsoData · IJ_IsoData · Shanbhag · Percentile) 의 영상은 눈으로 구분이 안 된다.
- **우리 재분석** (§3-1): 기공률 = T/256 (R² 0.9999) ⇒ 이 영상은 히스토그램에 골짜기가 없어 '어느 방법이 맞나' 를 영상 자체가 정해 주지 못한다.  '두 상 분산을 쓰므로 Otsu' 라는 근거는 **관습**이지 물리 앵커가 아니다 — 독립 실측 기공률 (질량 · 두께 · 수은압입 · BET 등) 대조가 없다 (Rezaei [102] 가 그 대조를 한 예라고 스스로 인용하면서도).
- ⚠ 영상 종류 (윗면 vs 단면) · 배율 · 화소 크기 · 영상 크기 · 전처리가 **없다** — 윗면 SEM 이면 어두운 화소 면적분율은 부피 기공률이 아니다 (면적분율 = 부피분율 은 무작위 단면에서만 성립 · Delesse 원리 [일반 원리 · 이 논문 밖]).  Fig. 7d 축이 0–≈128 이라 분석 하위 영상은 ≈128 × 128 화소로 보인다 [판독 · 추정].

### 5-4. 딥러닝 분할 (Fig. 6 · Table 5)

- Fig. 6 은 교과서형 CNN (합성곱 2 · 풀링 2 · 평탄화 · 완전연결) 이 회색 SEM 조각을 이진 영상으로 바꾸는 도식이다 — 실제로 화소 분할에 쓰는 U-Net (인코더–디코더) 과 다르다 (화소별 완전연결 판정 꼴) [우리 관찰].
- Table 5 네 행 = 양극 (LCO · NMC811 · NMC) 만 · 분할 지표 (IoU) · 초해상 오차 · 유효 물성 예측 오차 <5 % · 그래프 구성 (GNN).  ASSB 관련 = [110] (SSE 상 포함 · 그래프) · [106] (본문 p.25).

### 5-5. 기술자 · 결함 · 덴드라이트 (Fig. 7 · Table 7)

- **Fig. 7** (자체 · 원 방법 [65]): (a) 회색조 하위 영상 → (b) Otsu 이진 → (c) **초록 = 고립 기공** (LBM 확산 전선이 시간이 지나도 농도가 오르지 않는 기공) → (d) 시간별 분석물 농도 (왼쪽 경계 공급 · 색 0–1).  ⇒ '연결 기공 vs 고립 기공' 을 확산 모의로 가린다.  같은 일은 연결 성분 표지 (connected-component labeling) 로도 된다 — 리뷰는 두 방법을 견주지 않는다 [우리 관찰].
- 5.2 거리 변환의 한계 (균열 · 내부 기공이 있는 입자 = 작은 입자 여럿으로 쪼개져 크기 과소) 는 우리 NMC 이차입자 (균열 · Auerbach 파괴) 영상 분석에 그대로 걸린다.

### 5-6. 수송 모델과 불확실성 (Fig. 8 · §6)

- Fig. 8: 원자 (DFT · MD · 'mp-19017' 구조 그림) → 메조 (LBM · 확률 모형 · 'Gel electrolyte' 상자 위 'Effective diffusivity (D_effective)') → 매크로 (FE · FV · 기공망 · 위상장 · 니켈 폼 SEM) · 화살표 'Towards application' · 'Towards molecular level'.
- 결론 (p.41–43): 다척도 융합 (FIB-SEM 고분해 + XCT 저분해) · *"how much resolution and sample volume are needed"* 는 전극 구조와 수송 과정에 따라 다르다 · ★ *"reconstructed structures should be inferred not only by how closely they resemble experimental images but also by whether they reproduce independently measured structural and transport properties"* (p.43) · ML 디지털 트윈 · operando 영상 · 다배율 통합 · 생산 라인 SEM 실시간 감시.

## 6. 시뮬레이션 방법 · 입자 처리 ★ (리뷰가 다루는 모형의 성격)

- **DEM** (리뷰 안): Table 2 의 '물리 기반' 한 행 · p.17 의 겹침 방지 문장 · Vijayaraghavan [132] (ESyS-Particle · Hertz) 뿐.  코드 · 접촉 법칙 매개변수 · E · ν · μ · COR · 서보 · RVE · 시드 = **언급 없음 (n/a)**.
- **MPM / 연속체 소성**: 없음 (n/a) · 레벨셋 · 위상장 은 형상 최적화 · 덴드라이트 문맥.
- **수송**: 영상 복셀 위 Fick 확산 · Nernst–Planck · LBM (bounce-back) · 기공망 · FE/FV · tortuosity factor (TauFactor · PuMA) — **접촉 저항 (Holm) · 입자 간 계면 저항 항은 리뷰 어디에도 없다**.
- **입자 처리 ★**: RSA = 겹치지 않는 구 · DEM = 탄성 · 마찰 강체 구 (겹침 방지 · 리뷰의 묘사) · Vijayaraghavan = 가우스 반지름 구 + Hertz 압축 · 통계 재구성 = 형상 없는 확률장.  **입자 형상 소성 (shape plasticity) 은 어느 모형에도 없다** · 실제 영상이 형상을 그대로 가져올 뿐이다.  ⇒ frame [5] 로 보면 이 리뷰는 DEM (수송) 도 MPM (역학) 도 아닌 **그 둘 앞단의 '실측 기하' 반쪽**이고, 우리 두 모형이 모두 갖지 못한 것이 바로 이 실측 기하다.

## 7. 우리 DEM+MPM 대비 ★★ (`../our_dem_baseline.md` = 이 서랍에선 자리표시 · 우리 값 출처 = 메인 리포 CLAUDE.md 판정 · 원장 번호)

| 항목 | 이 논문 (리뷰) | 우리 | 같음 / 다름 · 이유 |
|---|---|---|---|
| 미세구조 출처 | 실영상 (XCT · FIB-SEM · SEM) 분할 또는 합성 (기하 · 통계 · 물리 기반) | 합성만 — LIGGGHTS DEM 압밀 침대 (입자 좌표) · 그 골격 위 3D MPM 상 격자 | **다름**: 우리는 Table 2 의 '물리 기반' 행에 해당 · 실영상 분할 단계가 통째로 없다 (§12 ③) |
| DEM 의 겹침 | *"force balance … to prevent overlaps"* (p.17) | hooke/hysteresis + **E_eff 1.35 GPa (18 배 연화)** — 겹침은 소성 유동의 대리 (frame [2]) · 겹침이 있어야 실험 기공률에 닿는다 | **다름 (정면)**: 우리 DEM 은 겹침을 일부러 허용한다 → 리뷰의 DEM 묘사를 우리 DEM 설명에 인용하지 않는다 |
| 기공률 정의 | 기공 화소 / 전체 화소 (2D 면적분율 또는 3D 복셀) | ε_sphere (구 부피 합 · 재료 보존 · 기본) · ε_union (교차 확인) · MPM 은 union 부기 — real_14 에서 MPM 관례 16.877 vs ε_sphere 15.626 = **1.251 %p** 관례 오프셋 (SE–SE 0.402 + AM–SE 0.848 · CLAUDE.md 2026-08-12 정정) | **같은 이름 · 다른 연산자**: 리뷰의 복셀 기공률 = 우리 union 쪽 · 비교 전 관례를 맞춘다 |
| 기공률 불확실성 크기 | 같은 영상 · 임계값 방법만 바꿔 12 방법 40.8–57.5 % (16.6 %p · 표준편차 6.1 %p) [자체 → 카드 산술] | 우리 모형 간 차이 ≈ 1 %p 규모 (관례 오프셋 1.251 %p · DEM↔실험 real_14 15.6 % 앵커) | **자릿수 차**: 통제 없는 SEM 분할 기공률로는 우리 모형 차이를 가를 수 없다 (§12 ①) |
| 영상 위 수송 | 분할 복셀 위 Fick · LBM · FV · TauFactor · PuMA — 접촉 · 계면 저항 항 없음 | STEP3 복셀 FV (∇·(σ∇φ)=0 · 면 조화평균 · **계면 저항 항 = 0 = CONTACT_FREE 가지**, CL-81) + DEM 접촉망 (Kirchhoff · Holm 1/(2σa)) | **STEP3 와 같은 가지 · 접촉망은 우리만**: ps45 Hertz 망에서 수송 tortuosity 의 73–75 % 가 SE–SE 접촉 협착 (CLAUDE.md 10-13) ⇒ ASSB 에서 영상 복셀 τ 는 접촉 몫을 빠뜨린다 |
| 해상도 · 부분부피 | 말로 경고 (p.40 · p.42) · 수치 없음 | 실측: SDCP 표현부피/참부피 **4.311 (vox 0.4) → 0.238 (vox 0.15)** (CL-25) · σ_e 비 격자 미수렴 (CL-24 · CL-41 · 값은 원장) · MPM `d_h/dx ≳ 3.5` 규칙 (잔여 의존 ≈4 %) | **우리가 앞섬 (합성 기하에서)**: 리뷰가 말한 부분부피 효과를 우리는 상별 부피 원장으로 쟀다 |
| tortuosity 이름 | 기하 정의 (경로 길이 비 · p.34) 와 'tortuosity factor' (PuMA · TauFactor · [8] · [133]) 를 구분 없이 | 'tortuosity factor' = **tau2** (φσ₀/σ_eff · 수송 tortuosity) · τ_geo (최단경로/두께) 는 수송 τ 아님 · COMSOL 칸 = tau2 (CLAUDE.md τ 명명 규약 2026-10-03) | **다름 (정의 혼용)**: 리뷰가 인용한 τ 를 가져올 때 원 논문의 식부터 본다 (TauFactor = tau2 · `taufactor_tortuosity_factor_tomography_tool`) |
| 불확실성 보고 | 분할 · 재구성 전략별 신뢰구간 · 민감도 · 독립 실측 검증 권고 (p.40–41) | 원점 이동 8 팔 factorial · 시드 반복 · exact replay · ε_sphere/union 병기 · 사전등록 판정선 | **방향 같음**: 우리는 '분할 전략' 대신 '복셀 원점 · 해상도 · 스탬프 규약' 으로 같은 일을 한다 |
| ML | 영상 분할 (U-Net · Swin) · 영상→물성 CNN · 초해상 · GNN 그래프 | 설계→구조 ML (중첩 CV · 자유노브 곱항 · leverage 게이트) · 영상 입력 ML 없음 | **다른 축**: 영상 ML 은 우리에게 없다 |
| 결함 · 덴드라이트 | 영상 검출 · operando | DEM Auerbach 파괴 · MPM crack-void 스캐폴드 · 덴드라이트 모형 없음 | 대상 다름 |
| 실험 검증 | *"reproduce independently measured structural and transport properties"* (p.43) | frame [4]: DEM · MPM 각각 실험에 따로 보정 · 서로 맞추지 않음 | **같은 원칙** |

**판정 (frame [4] · [5])**: 이 리뷰는 우리와 **경쟁하는 모형이 아니라 우리 두 모형이 공통으로 빠뜨린 상류 (실측 기하 · 분할)** 를 다룬다.  교차검증할 수 있는 정량값은 없다 (자체 값 = NiO 니켈 폼 SEM 한 장 · LPSCl/NMC811 아님 · 2D · 영상 메타 없음).  가져올 것은 값이 아니라 **분할 규약의 불확실성 크기와 보고 형식**이다.

## 8. Post-processing ★ — 논문이 쓴 분석 · 우리가 한 판독

- **논문**: MATLAB 임계값 16 종 (Table 4) · Otsu 이진 + LBM 확산 전선으로 고립 기공 (Fig. 7) · 인용 논문들의 EDT 입경 · Feret · 복셀 계수 기공률 · TauFactor/PuMA tortuosity factor · IoU · MSE · MAE.
- **우리 판독** (이 카드): Table 4 직선 맞춤 (기공률 = −0.10 + 0.3916 T · R² 0.99989 · n 16) · 12 방법 평균 · 표준편차 · 화소 크기 산술 ([107] 40 nm · [109] 0.227 µm) · 표 내부 비일관 점검.  그림 판독은 Fig. 1 (자릿수) · Fig. 7d · Fig. 8 축 범위뿐.
- **수치화 · 기록 방식**: 원문은 기공률을 소수 넷째 자리까지 적지만 (예 44.2996) 영상 한 장 · 반복 없음 · 불확실성 표기 없음 → 자릿수는 화소 계수의 정밀도이지 측정 정확도가 아니다.

## 9. 논지 흐름 종합 — 측정한 것 · 인용한 것 · 주장한 것

| 층 | 내용 |
|---|---|
| 측정 (자체) | NiO 층상 전극 SEM 한 장 → 임계값 16 개 → 기공률 5.79–57.48 % (Table 4) · 이진 영상 16 (Fig. 5) · LBM 고립 기공 예 (Fig. 7) |
| 인용 (남의 결과) | Table 5 네 행 · Hwang 16–21 % · Oh 99.6 % · Borshon 0.96 · Graczyk 100,000 장 · Joos 커튼 인공물 · Yufit Zn 덴드라이트 · Wood Li 핏 등 |
| 주장 (리뷰의 판단) | 영상 → 분할 → 재구성 → 기술자 → 수송 사슬이 '정확한 내부 구조 표현' 의 대체 불가 수단 (p.4) · 분할 불확실성이 수송으로 비선형 전파 (p.18) · Otsu 가 최선 (p.22) · ML 은 편향 재생산 위험 (p.26) · 신뢰구간 보고 (p.41) · 다척도 융합 · 디지털 트윈 (p.42–43) |
| 비약 | 'Otsu 최선' 은 실측 대조 없는 관습 · '분할 임계값은 전체 기공률을 조금만 바꾼다' (p.40) 는 자기 Table 4 와 충돌 · tortuosity 정의 혼용 |

## 10. Figure set ★

| Fig | 내용 | 우리 활용 |
|---|---|---|
| Fig. 1 | 파장 (10⁻¹³–10⁻² m) vs 투과 깊이 (10⁻¹¹–10⁻¹ m) 양 로그 위에 이온 · 전자 · X 선 · 중성자 · 초음파 · 가시광 타원 (p.5 · 출처 표기 없음). 가시광 띠가 ≈10⁻⁸–10⁻²·⁵ m 로 넓게 그려져 본문 380–700 nm 와 다르다 [판독] | 실험 쪽과 '어느 영상으로 무엇을 재나' 를 고를 때 해상도 ↔ 시야 지도. 우리 침대 (입자 1–10 µm · 두께 30–120 µm) 는 micro/nano-XCT · FIB-SEM 창 |
| Fig. 2 | (a) SEM 구성 (전자원 · 양극 · 집속 렌즈 · 대물 · 주사 코일 · 후방산란 · 2 차 전자 · X 선 검출기 · 시료 · 전동 스테이지) (b) FIB-SEM 연속 절편 (블록 면 · 집속 이온빔 · SEM 칼럼) | 개념도 · 값 없음. FIB 절편 3D = 우리 3D MPM 상 격자와 같은 '복셀 기하' 의 실측판 |
| Fig. 3 | XCT: 회전 시료 → X 선 → 섬광체 → 가시광 → 투영 영상 묶음 | 개념도 |
| Fig. 4 | AFM: 레이저 · 외팔보 탐침 · 4 분할 광다이오드 · 시료 | 개념도. 리뷰 본문 p.9: 전고체 계면 AFM 은 압력 셀 필요 [37] |
| Fig. 5 | 16 임계값 방법의 이진 영상 (4 × 4 · 검정 = 기공) — 원문 p.23–24 두 쪽에 걸침 (손 크롭 이음) | ★ 분할 규약이 기공 연결성까지 바꾸는 시각 증거. SEM 단면 binary-map 정량화를 할 때 '방법 · T · 경계 화소 규약' 을 함께 적는 근거 |
| Fig. 6 | 딥러닝 분할 도식 (합성곱 1 → 풀링 1 → 합성곱 2 → 풀링 2 → 평탄화 → 완전연결 → 이진 영상) | 도식. 실제 분할은 U-Net 꼴 — 도입 시 이 그림을 설계로 쓰지 않는다 |
| Fig. 7 | (a) 층상 전극 회색조 (b) 이진 (c) 고립 기공 (초록) (d) 분석물 농도 전개 (색 0–1 · 격자 0–≈128) | 고립 기공 = 우리 퍼콜레이션 '비관통 · top_reachable' 과 같은 질문. 확산 모의 대신 연결 성분 표지로 같은 답 (우리 망 계산의 방식) |
| Fig. 8 | 척도 지도: 원자 (DFT · MD) · 메조 (LBM · 확률) · 매크로 (FE · FV · 기공망 · 위상장) · 시간 10⁻¹⁷–≈10⁰ s · 길이 10⁻¹²–10⁻² m | 우리 DFT (원자) · DEM/MPM (메조) · STEP3/STEP4 (매크로 쪽) 배치 설명용 도식 참고 — 값 없음 |
| Table 1 | 영상 방법별 분해능 · 인공물 · 추출 기술자 · 수송 모델 결과 · 참고문헌 | 실험 협업 계획 시 체크리스트 (XCT 의 위상 대비 한계 · 빔 경화 · FIB 의 시료 파괴 · 대전) |
| Table 2 | 합성 모형 셋 (기하 · 통계 · 물리 기반) 의 입력 · 비용 · 수송 적용 — 원문 p.17–18 두 쪽 (이음) | 우리 = 물리 기반 행 (DEM · 시간–일). 인용 시 '겹침 방지' 서술은 우리 DEM 에 해당 안 됨 |
| Table 3 | 임계값 방법 16 정의 · 참고문헌 (p.20–21 가로 쪽 두 쪽 · 이음) | 방법 사전. 'Haung' = Huang 오기 |
| Table 4 | ★ 자체: 16 방법의 임계값 · % 기공률 (§3-1 전부 옮김) | 기공률 = T/256 재분석의 원자료. 분할 기공률 불확실성 크기의 근거 (40.8–57.5 % · 12 방법) |
| Table 5 | ML 4 행 (LCO · NMC811 · NMC · NMC811 · FIB-SEM/XCT/TXM · Swin-Fuse · CNN vs GAN · VGG19 · U-Net + GNN) | 후속 읽을거리 — 특히 [110] (ASSB 양극 그래프 = 우리 접촉망과 같은 구조 표현) |
| Table 6 | 영상 처리 소프트웨어 12 종 (p.30–31 · 이음) | 도구 목록. TauFactor · PuMA = tau2 계산기 (우리 STEP3 와 같은 복셀 확산 가지) |
| Table 7 | 결함 검출 학습 모형 5 종 | 생산 라인 영상 검사 — 우리 축 밖 |

크롭: `litdb/figures/patra2026_imaging_segmentation_reconstruction_transport_review/` — 15 장 (그림 8 · 표 7) 전부 직접 열어 확인 (`figures.json` `viewed`).

## 11. 비판 — 이 논문의 약한 곳 ★

① **자료 진술 모순**: p.54 *"no new data were generated"* ↔ Table 4 · Fig. 5 · Fig. 7 은 저자 자체 SEM 영상의 새 분석이다 (p.4 *"applied different thresholding algorithms on in-house developed scanning electron microscope images"*).

② **자체 비교의 설계 결함** (Table 4):
 - 영상 메타 (배율 · 화소 크기 · 영상 크기 · 윗면/단면 · 전처리 · 촬영 조건) 가 없다.
 - 독립 기공률 측정이 없어 'Otsu 최선' 을 판정할 기준이 없다.
 - 네 방법 제외 기준이 적혀 있지 않다.
 - 본문 범위 상한 57.13 ↔ 표 최대 57.48 (Minimum).
 - 같은 T 106 에서 0.70 %p 차 · T 105 > T 106 역전 — 표 내부 비일관 [카드 산술].
 - 기공률 = T/256 (R² 0.9999) [카드 산술] ⇒ 이 영상에서 방법 간 차이는 영상 정보가 아니라 T 위치 차이 — 비교가 *'방법이 얼마나 다른가'* 가 아니라 *'이 영상 히스토그램이 얼마나 평평한가'* 를 보여 준다.

③ **자기 모순**: p.40 *"variations in image segmentation threshold values may produce only marginal changes in the overall porosity"* ↔ 자기 Table 4 (5.79–57.48 %).

④ **참고문헌 대응 오류** [참고문헌 제목 기준 판단 · 원 논문 미확인]:
 - [55] = *"Adaptive multi-domain capacity estimation for battery energy storage system based on multi-scale random sequence feature fusion"* (Energy 2025) 인데 RSA 로 3D 전극 기하를 만든 근거로 인용 (p.13).
 - *"Gostick constructed a pore network model … [67]"* (p.15) — [67] 은 Zhang & Tao *"Learning Meshing from Delaunay Triangulation for 3D Shape Representation"* (IJCV 2025) · Gostick 은 [68].
 - *"Ion transport by diffusion through reconstructed 3D porous media was simulated by L. Chen et al. [152]"* (p.39) — [152] 은 셰일 나노 기공의 LBM 투과도 · 확산 (Sci. Rep. 2015) = 이온 수송 아님.
 - *"A similar exercise was reported for the determination of permeability [130], [143]"* (p.39) — [130] = 음극 X 선 나노 단층 미세구조 · [143] = Zn 덴드라이트 operando = 제목상 투과도 연구 아님.
 - [96] (Tsai 1995 다봉/단봉 히스토그램 임계값) 이 Table 3 'Moments' (모멘트 보존) 와 본문 '봉우리 · 골짜기 다단계' (p.22) 두 방법에 함께 쓰인다.
 - [105] 제목 = 역생성 ML 로 전극 미세구조 *합성* 인데 본문은 U-Net/CNN *분할* 모형으로 묘사 (p.25).
 - [147] [148] (LLZO 도펀트 ML · Li 음극 계면 형성 기준 이온전도체 선별) 을 *"dynamics at the SEI in the case of solid-state batteries"* 근거로 (p.38) — 자기 인용 · 주제 약결합.
 - 이름 오기: 'Xioa' (= Xiao [54]) · 'Le et al.' (= N. Li [146]) · 'Haung' (Table 3) · 'Rosenfield' (= Rosenfeld [100]).
 - ✅ 확인한 것 하나: [61] 의 DOI 문자열 (`10.1016/j.profnurs…`) 은 낯설지만 Crossref 에서 원 논문 (J. Pet. Sci. Eng. 2004) 으로 풀린다 — 오류 아님.

⑤ **tortuosity 정의 혼용**: 5.3 은 기하 정의 (경로 길이 비) 를 주고 같은 절에서 유속 기반 '거시 tortuosity' (Vijayaraghavan) · 다른 절에서 'tortuosity factor' (PuMA · TauFactor · [8] · [133]) 를 같은 말처럼 쓴다 · τ 와 τ² 구분 없음 · 5.4 '투과도' 절이 tortuosity 소프트웨어를 나열한다.

⑥ **ASSB · 접촉 저항 공백**: 수송 모델 절 어디에도 입자 간 접촉 · 계면 저항이 없다 — 전고체 복합양극에선 영상 복셀 확산이 SE–SE 접촉 협착을 못 담는다 (우리 STEP3 와 같은 CONTACT_FREE 가지 · §7).  ASSB 는 AFM 한계 (p.9) · Hwang [106] · Yamamoto [118] · [110] 에 흩어져 있을 뿐이다.

⑦ **DEM 묘사가 좁다**: 겹침 방지 강체 구만 그린다 — 연화 탄성 · 겹침을 소성 대리로 쓰는 DEM (우리) · 접촉 소성 법칙 (Thornton–Ning · 다접촉) · DEM→FEM/MPM 결합은 없다.

⑧ **그림 · 표 세부**: Fig. 1 출처 표기 없음 · 가시광 띠 범위 · X 선 파장 (본문 0.01–10 nm ↔ 그림 ≈10⁻¹²·⁵–10⁻⁹ m [판독]) 이 본문과 어긋남 · Table 1 의 XCT '서브마이크론–나노미터' ↔ 본문 p.10 *"in the order of micrometers"* · Fig. 8 의 SEM · 겔 영상 · 'mp-19017' 출처 표기 없음 · 기공망 · 위상장을 '매크로' 로 분류.

⑨ **정량 종합 부재**: 157 편을 다루지만 기공률 · tortuosity · 유효 확산계수 값을 모은 표가 하나도 없다 — 방법 목록형 리뷰.

## 12. 적용 인사이트 ★

① **SEM 분할 기공률을 우리 DEM 앵커로 쓸 때의 규칙** (가장 날카로운 점): 같은 영상에서 '그럴듯한' 12 방법이 40.8–57.5 % (16.6 %p) 를 냈고, 그 영상에선 기공률 ≈ T/256 이라 **임계값이 곧 기공률**이었다.  우리 모형 간 · 모형↔실험 차이는 ≈1 %p 규모 (관례 오프셋 1.251 %p · real_14 15.6 %) ⇒ 통제 없는 SEM 분할 기공률로는 우리 모형을 검증할 수 없다.
 - 앵커 1 순위 = 같은 시료의 **질량 · 두께 · 면적 기반 기공률** (진밀도 표기 포함 · 1저자 11-04 Q3 '같은 시료 원측정' 과 같은 방향).
 - SEM 분할은 2 순위 · 쓸 때는 '영상 종류 (단면) · 화소 크기 · 전처리 · 방법 · T · 경계 화소 규약 · 히스토그램' 을 같이 기록하고 히스토그램이 쌍봉인지 먼저 본다 (평평하면 분할 기공률을 앵커로 쓰지 않는다).
 - 11-13 세미나 피드백 (*"단면 치면 그냥 동그라미가 남아 있잖아요"*) 의 단면 대조도 같은 규약을 따른다 — DEM/MPM 단면과 SEM 단면을 같은 분할 규칙으로 이진화해 견준다.

② **영상 복셀 수송 = CONTACT_FREE 가지**: TauFactor · PuMA · LBM 등 리뷰의 '더 엄밀한 길 (3D 직접 사용)' 은 분할된 상을 이어 붙이는 순간 입자 간 접촉 · 계면 저항이 0 이 된다 — 우리 STEP3 와 같다 (CL-81).  ASSB 에서 문헌의 영상 기반 tortuosity factor 는 우리 tau2 의 **하한 (σ 의 상한) 쪽**으로 읽는다.  우리 DEM 접촉망 (Holm) 이 영상 경로가 줄 수 없는 몫이고, 두 경로의 결합 (실측 기하 + 접촉 법칙) 이 문헌 공백이다.

③ **우리가 수치로 가진 것을 협업 규약으로**: 리뷰가 말로 경고하는 해상도 · 부분부피 오차를 우리는 합성 기하에서 쟀다 (SDCP 표현부피 4.311 → 0.238 · CL-25 · MPM d_h/dx ≳ 3.5 · 원점 이동 앙상블).  실영상 분할 협업이 생기면 '특징 크기/복셀 ≥ 2–3.5 · 상별 표현부피/참부피 · 원점 앙상블' 을 같이 보고하자고 제안할 수 있다.

④ **tortuosity 가져오기**: 리뷰가 인용한 τ (TauFactor [127] · PuMA [121] · Vijayaraghavan [132] · Neumann [157]) 는 각 원 논문의 식에서 tau2 / τ_geo 를 가린 뒤 J 절 (comparison_vs_ours_DEM.md) 표에 넣는다.  리뷰 자체의 정의 (경로 길이 비) 를 그 값들에 붙이지 않는다.

⑤ **후속 읽을거리 (카드 없음)**: [110] Li, Deng, Liu, Hu 2026 (*ACS Energy Lett.* 11, 4334 — ASSB 양극 U-Net + GNN 그래프 · TXM 20 nm · 접촉 면적 · 이온 경로 = 우리 접촉망과 같은 그래프 표현) · [106] Hwang 2025 (*Small* 21, 2410016 — ASSB 복합양극 ML 분할 · gandla2026 카드도 '카드 없음' 으로 표시) · [132] Vijayaraghavan 2012 (*JES* 159, A548 — DEM 압축 구조의 tortuosity · 여러 카드에서 인용만) · [8] Nagda 2023 (영상 기반 3D 특성화 · 재구성) · [154] Henrique 2024 (*PNAS* — 기공 이온 수송 망 모델). (2026-12-21: [110] 은 카드 있음 — `li2026_ml_graph_microstructure_tpb_concurrent_channels_ssb_cathode_txm`)

## 13. 인용 가능 문장 (원문 그대로 · 쪽)

- p.5: *"Reducing the pixel size increases sampling density, but it does not improve resolution beyond the wavelength-imposed limit."*
- p.17: *"These overlaps of geometries or points cause artificial blocks or bottlenecks to the flow of ions in the 3D model."*
- p.18: *"A slight deviation in threshold or uncertainty with phase-contrast propagates nonlinearly into computed transport properties. Artificial misclassification can sever or bridge narrow pore throats, thereby distorting effective diffusivity and hydrodynamic permeability by incorrectly estimating electrode microstructure parameters such as porosity and tortuosity factors [8]."*
- p.22: *"The porosity depends strongly on the threshold intensity derived by the particular segmentation method."*
- p.26: *"models trained against such references may reproduce existing segmentation biases rather than capture underlying physical microstructures."*
- p.41: *"the predicted properties are to be reported with confidence intervals, instead of single deterministic values."*
- p.43: *"reconstructed structures should be inferred not only by how closely they resemble experimental images but also by whether they reproduce independently measured structural and transport properties."*
- 우리 문장 (deck/paper 용): *"Image-based porosity is only as reliable as its segmentation convention: in a recent review's own SEM example, twelve standard thresholding methods returned 40.8–57.5 % porosity for the same image (Patra et al., PCCP 2026), a spread an order of magnitude larger than the convention offsets between our DEM and MPM porosity readouts."*

## 14. 주의 / 한계 (인용 규율)

- **리뷰**다 — Table 5 · 본문의 수치는 원 논문 값을 옮긴 것이고 우리는 원 논문을 열지 않았다 → 인용할 땐 원 논문 번호를 같이 적고 '리뷰 경유' 로 표지.
- 자체 값 (Table 4) 은 **NiO / 탄소 / 니켈 폼 · SEM 한 장 · 2D · 영상 메타 없음** — LPSCl / NMC811 · 압분 전극과 무관.  기공률 절대값을 우리 계에 옮기지 않는다 · 옮길 것은 '분할 규약이 만드는 퍼짐의 크기' 뿐.
- 'T/256 직선' 은 **우리 산술**이고 원인은 [미확인] — 원문 주장으로 쓰지 않는다.
- Accepted Manuscript — 출판판에서 표 · 그림 · 문장이 바뀔 수 있다 (p.1).  인용 전 최종판 대조.
- 라이선스 = RSC 이용약관 (Crossref · AM 공개 2027-12-04) — 크롭 그림은 내부 연구용 · 발표 · 원고에 그림을 쓰려면 허가 경로 확인.
- 참고문헌 대응 오류가 여러 건 (§11 ④) — 리뷰의 '누가 무엇을 했다' 문장을 그대로 옮기지 말고 원 논문 제목부터 대조.

## 15. 기법 용어 미니사전

| 용어 | 뜻 (한 줄) |
|---|---|
| 분할 (segmentation) | 영상 화소를 상 (기공 · 고체 · 바인더 …) 으로 나누는 일 |
| 임계값 분할 | 회색조 T 를 정해 T 이하/초과로 두 상 — 기공률이 T 에 직접 달림 |
| Otsu | 두 클래스의 클래스 내 분산 합 (가중) 을 최소로 하는 T |
| IsoData / IJ_IsoData | 위 · 아래 평균의 평균으로 T 를 반복 갱신 (ImageJ 기본형이 IJ_IsoData) |
| Triangle | 히스토그램 주 봉우리 꼭짓점과 끝을 잇는 직선에서 가장 먼 점 — 한쪽 치우친 히스토그램용 |
| Kapur (MaxEntropy) · Renyi · Yen · Shanbhag · Huang | 엔트로피 · 퍼지 척도로 T 선택 |
| Minimum Error (Kittler–Illingworth) | 두 상을 가우스로 보고 오분류 최소 |
| 부분부피 효과 (partial volume) | 한 복셀에 두 상이 섞여 중간 밝기 → 얇은 목 · 작은 입자 오분류 (우리 SDCP 점 스탬프 표현부피 문제와 같은 뿌리) |
| 빔 경화 (beam hardening) | 다색 X 선의 저에너지 성분이 먼저 흡수돼 두꺼운 곳 가운데가 어둡게 나오는 인공물 |
| 커튼 · 그림자 (FIB curtaining · shadowing) | FIB 절삭 면의 줄무늬 · 깊은 기공 속 신호 차폐 → 절편마다 히스토그램 이동 (Joos [78]) |
| Feret 지름 | 한 방향 평행 두 접선 사이 거리 — 여러 방향 평균으로 2D 크기 |
| 유클리드 거리 변환 (EDT) | 각 상 화소에서 경계까지 거리 지도 · 국소 극대 = 내접구 반지름 → 입경 분포 (균열 입자 과분할) |
| U-Net | 인코더–디코더 + 건너뛰기 연결의 화소 분할 CNN |
| IoU · mIoU | 예측 ∩ 정답 / 예측 ∪ 정답 · 클래스 평균 |
| Swin Transformer | 이동 창 자기주의 비전 트랜스포머 |
| GAN | 생성기 · 판별기 경쟁 학습 — 초해상 · 미세구조 생성 |
| RSA | 겹치지 않게 입자를 무작위로 하나씩 넣는 충전 |
| QSGS | 격자 셀에 확률 씨앗 → 성장으로 다공 구조 생성 |
| LBM (bounce-back) | 격자 볼츠만 · 고체 면에서 분포함수를 되튕겨 무미끄럼 / 무유속 경계 |
| tortuosity factor | (우리 규약) tau2 = φσ₀/σ_eff · 리뷰는 기하 τ 와 섞어 씀 |
| Delesse 원리 | 무작위 단면의 면적분율 = 부피분율 (등방 · 무작위일 때) |

## 16. litdb 연결 · 메인 세션에 넘길 것

- 관련 카드: `dahari2026_calendering_microstructure_rate_data_fused_imaging` (PFIB-SEM + XCT 융합 · TauFactor 2 = 이 리뷰 §7 의 '다척도 융합' 을 실제로 한 예) · `zhang2023_pfib_multiscale_imaging_4d_thick_cathode` (PFIB-SEM 4 상 분할 → 4D 모델) · `ji2025_operando_neutron_imaging_gradient_catholyte_high_loading_cathode` (리뷰에 절이 없는 중성자) · `adam2026_operando_neutron_radiography_thick_ssb_cathode_transport_model` · `taufactor_tortuosity_factor_tomography_tool` ([127]) · `tjaden2018_tortuosity_review_calculation_approaches` (τ 정의 · Vijayaraghavan) · `landesfeind2018_tortuosity_impedance_vs_tomography` (영상 τ ↔ EIS τ) · `nguyen2020_electrode_tortuosity_factor` · `ender2011_3d_reconstruction_composite_cathode` · `ebner2013_srxtm_nmc_cathode_microstructure_open_dataset_segmentation` · `choi2018_fibsem_3d_composite_cathode_microstructure_tpb_pore_decomposition` (ASSB FIB-SEM) · `sakka2022_operando_xct_pressure_porosity_tortuosity_anisotropy_ncm111_lgps` (ASSB operando XCT) · `vajja2027_image_based_tortuosity_bayesian_regression` (영상 ML τ) · `chouchane2019_innov_voxelization_multiphase_meshing` · `cho2026_pore_network_homogeneity_powder_compacted_se_separator` · `gandla2026_layered_cathode_degradation_diagnostics_review` (Hwang [106] 언급).
- comparison_vs_ours_DEM.md 반영: A (분할 기공률 퍼짐) · B (영상 복셀 수송 = CONTACT_FREE) · E (해상도 · 부분부피 정량) · F (실영상 분할 없음) · J (tortuosity 혼용) — 이 카드와 같은 커밋.

## 🗨️ Q&A 로그
<!-- "Q&A 작성해줘" 트리거 시 직전 질문/답 누적 -->
