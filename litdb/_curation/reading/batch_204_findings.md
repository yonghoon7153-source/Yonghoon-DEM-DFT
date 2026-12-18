# batch 204 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-18 · N-165)

대상: `gao2027_mechanical_strain_li_transport_lpscl_aimd_bif` · N-165 (후보 표 밖 · 1저자 12-18 업로드 · "dft, dem 잘 분류해서 써줘") · 본문 11 pp + SI 30 pp.
서지: Xiang Gao, Sizheng Chen, Lin Hong, Xi Zhang, *Mechanical strain-regulated lithium-ion transport in argyrodite Li6PS5Cl solid electrolyte: A first-principles study*, *J. Energy Storage* 187 (2027) 125563. DOI `10.1016/j.est.2026.125563`.
표지: printed = 원문 인쇄값 · [판독] = 그림 읽음 · [카드 산술] = 카드가 원문 값으로 계산 · [미확인].

## a — 순수 SE 의 압력별 기공 곡선

이 배치에 없음

(단결정 주기 셀 · 기공 0 · 압력 단계 0. 셀 부피는 있으나 인장 선응력 1.19 GPa 상태의 부피라 진밀도 판정에 쓰지 않는다 — 카드 §11-3.)

## b — 압력을 뺄 때 되돌아오는 양과 잰 방법

이 배치에 없음

## c — 항복 · 경도 · 크리프 값과 정의

- [c] `gao2027_mechanical_strain_li_transport_lpscl_aimd_bif` | 항복 세기 아님 — 구속 일축 **인장** Δσ 최대 U [100] 1.575 GPa @12 % → 1.051 @14 % · [110] ≈1.30 평탄 6–10 % · [111] 1.295 @10 % → 0.733 @12 % · 저자: *"Post-maximum stress loss denotes reduced load bearing under these constraints, without identifying a macroscopic crack"* | 카드 §3a · §11-2 / 본문 p2 · p5 · `Fig. 3a` · `Table S10`–`S16` | printed | 0 K 단결정 · 인장 · 기준 셀 인장 선응력 1.19 GPa 원점 · 일축 항복 세기와의 환산 없음 → MPM σ_y 0.30 GPa 와 견주지 않는다

## d — 단단한 입자와 무른 입자의 하중 몫 · 재밍

이 배치에 없음

## e — 점접촉 법칙이 큰 변형에서 깨지는 범위와 대안

이 배치에 없음

## f — MPM 접촉 · 다물체 · 강체 결합 · 해상도

이 배치에 없음

## g — 2D → 3D 전이

이 배치에 없음

## h — DEM 에서 FE · MPM 으로 넘긴 선례

이 배치에 없음

## i — 복합 양극의 압력별 기공

이 배치에 없음

## j — 가압 · 탈압 계산과 닿는 저자 명시 한계

- [j] `gao2027_mechanical_strain_li_transport_lpscl_aimd_bif` | 균일 구속 하중 응답은 셀 수준 적층압 조건과 다르다: *"These homogeneous constrained-loading responses are distinct from a cell-level stack-pressure condition."* | 카드 §0 · §11 / 본문 p5 (`txt_p5_stress_peak_K_interval.png`) | printed | 적층압 · 압밀 압력으로의 환산은 논문에 없음 (카드 §11-1 의 300 MPa ↔ ≈0.4–1.1 % 는 [카드 산술])
- [j] `gao2027_mechanical_strain_li_transport_lpscl_aimd_bif` | ±20 % 일축은 운전 탄성 변형률을 훨씬 넘고 역학적 불안정에 가까울 수 있어 '큰 변형 민감도 시험' 으로만 읽으라 | 카드 §5.4 / 본문 p8 (`txt_p8_large_strain_not_service.png`) | printed | ±10 % 이중축도 부피비 0.81 / 1.21 (`Table S3`)
- [j] `gao2027_mechanical_strain_li_transport_lpscl_aimd_bif` | 설계상 접촉 · 치밀화 효과를 배제하고 벌크 변형률만 분리 (*"designed to isolate bulk strain effects from extrinsic contact and densification effects"*) · 향후 입계 · 계면 화학역학과 잇겠다 | 카드 §2 · §11-3 / 본문 p2 · p10 (`txt_p2_isolate_bulk_strain.png` · `txt_p10_limitations.png`) | printed | 입자 · 접촉 · 기공 0

## k — DEM 의 한계

말 없음 — Gao, Chen, Hong & Zhang (2027), *J. Energy Storage* 187, 125563 은 DEM 을 쓰지 않았고 DEM 한계를 말하지 않았다. (적층압과 다르다는 p5 문장은 DEM 이 아니라 자기 계산의 적용 범위에 대한 말이다.)

## l — 소성변형이 왜 어려운가

말 없음 — Gao et al. (2027), *J. Energy Storage* 187, 125563 은 입자 소성 · 형상 변화 · 탈압을 다루지 않는다. 원자 수준에서 큰 인장 변형의 국소 비아핀 수용 (η Q95 [100] 24.30 → 27.91 % @12 → 14 % · `Table S12`) 과 접촉 재배열을 보고했지만 입자 계산의 소성 모델과는 잇지 않았다.

## m — 받아들일 통찰

- [m] `gao2027_mechanical_strain_li_transport_lpscl_aimd_bif` | **흐름 밖: MLIP-MD 변형률 ↔ 수송 설계** — 같은 부피비 · 다른 방향 쌍 (ab +2 % 대 ac +2 % · 둘 다 1.0404) 으로 부피 효과와 방향 효과를 가른다. 이 논문은 U 에서 Dtr 비 1.364 [1.078, 1.662] 를 냈지만 B 에서 1.081 [0.881, 1.317] → 상태당 독립 궤적 · 배열 여럿이 필요 | 카드 §3c · §14 / SI p16 Note S5 · `Table S3` | printed | 1000 K · 궤적 하나 · 무질서 배열 하나
- [m] `gao2027_mechanical_strain_li_transport_lpscl_aimd_bif` | **흐름 밖: 기준 상태 함정** — 변형률 계산 전 기준 셀 응력이 0 인지 확인 · 이 논문은 V0 4344.859 Å³ 에서 평균 인장 1.19 GPa 를 원점으로 썼다 (*"sets the plotted origin without making the reference cell stress-free"*) | 카드 §7c · §10-3 / SI p3 `Table S4` (`txt_si_p3_tensile_only_reference_stress.png`) | printed | 우리 EOS · 탄성 원장과 섞을 때의 함정
- [m] `gao2027_mechanical_strain_li_transport_lpscl_aimd_bif` | **단계 7 · 결과 전 대조 항목** — 압밀 펠릿 벌크 σ 를 압력 무관 상수로 두는 가정: 이 논문의 1000 K 압축 −2 % 세 방향 효과 모두 미해상 (−17.62 · −8.68 · −12.16 % · 구간 0 포함) 과 모순 없음 → 펠릿 σ 변화는 접촉 · 기공 쪽에서 찾는다 | 카드 §11-4 / `Table S40` | printed | 미해상 ≠ 0 (저자 축자 *"unresolved rather than established as absent"*) · 1000 K
- [m] `gao2027_mechanical_strain_li_transport_lpscl_aimd_bif` | **흐름 밖: 사건 지표 보고 규약** — 교환 빈도와 순 확산을 따로 보고: +10 → +20 % 교환 ×2.29–2.45 인데 Dtr a 8.928 → 8.795 · b 7.665 → 6.011 | 카드 §3d / 본문 p8 · `Table S36`–`S37` | printed | 큰 변형률 · 부피 · step 길이 동시 변화 (저자 인정)

## n — 참고문헌 중 논문 에이전트 후보

- [n] P. Žguns, B. Yildiz, Strain sensitivity of Li-ion conductivity in β-Li3PS4 solid electrolyte, PRX Energy 1 (2) (2022) 023003. | m: 황화물 변형률 ↔ 전도도의 선행 (이 논문의 틀 · ref 33) — 같은 질문을 다른 황화물에서 어떻게 정량했나 · 카드 §2 | litdb 카드 없음 (`ls papers/` — zguns 없음)
- [n] Z. Jiang, et al., Bismuth and fluorine dual-doping of lithium argyrodite toward high-performance all-solid-state lithium metal batteries, ChemSusChem 18 (6) (2025) e202401664. | 도핑 축: 이 논문 Bi/F + 2Li 모델의 실험 원전 (ref 35) — 실측 σ · 조성과 계산 모델 (한 치환 배열) 의 거리 확인 · 카드 §3e | litdb 카드 없음
- [n] C. Yuan, et al., Electro-chemo-mechanics interplays caused by solid electrolyte-lithium anode interface roughness in all-solid-state batteries, J. Energy Chem. 108 (2025) 495–507. | j · m: 이 논문이 '국소 비정수압 응력장' 동기로 인용 (ref 23) — 접촉 · 거칠기 근처 국소 응력 크기를 주면 카드 §11-1 의 '접촉 목 국소 변형률' 가설을 잴 수 있다 | litdb 카드 없음 (서지 일부만 — 저자 첫 사람만)
- [n] Y. Wang, et al., Liquid-like solid-state diffusion of lithium ions in super-halide-rich argyrodite, Cell Rep. Phys. Sci. 5 (12) (2024) 102314. | 흐름 밖: argyrodite 확산 기전 (ref 15) · 카드 §2 | litdb 카드 없음 (서지 일부만)

## 카드 문제

- **원문 그림 ↔ 표 불일치 — `Fig. 5c`**: 인쇄 y 눈금 (−40 · −10 · 20 · 50 · 80) 에 대해 0 기준선이 ≈+4 % 자리 · 점이 `Table S40` 보다 3–7 %p 높게 읽힘 (U ab −2 % ≈−11.6 대 −17.62 · U ac +2 % ≈40.5 대 37.27) [판독 · 500 dpi] — 눈금 라벨 위치 오류로 보임 · 표가 정본 (카드 §5.2 · §10-8).
- **원문 서술 강조 ↔ 표**: 초록 · §3.1 은 응력 손실을 'Li–Cl 재배열' 과 묶지만, 끊기고 생기는 접촉 개수는 Li–S 가 훨씬 많다 (U [100] 23 % Li–S 63/44 대 Li–Cl 9/5 · `Table S11`) — 카드 §3b 에 적음 (원문 오류는 아님 · 강조 차이).
- **원문 재현 정보 빈칸**: B NPT 실행 파일 '식별 안 됨' (`Table S1` 축자) · 무질서 교환 분율 숫자 없음 · 데이터 '요청 시' [미확인].
- **추출기 산출 문제 (이 편에서 고침)**: 본문 표 5 장 bbox = 페이지 전체 · SI 표 크롭이 위아래 문단 · 이웃 표 조각을 삼킴 → 표 58 장 전부 재크롭 · 두 쪽 표 6 개 이어 붙임 · SI p20 표 S54–S56 누락 → 손 크롭 · `Fig. 1` 캡션 끝에 본문 붙음 · `Fig. 2` · `3` · `5` 캡션 잘림 · `Fig. 6` 캡션 끝 쪽 번호 → 교정 (figures.json `recrop` · `manual_crop` · `caption_fix`). 표 캡션 필드에는 표 본문 글자가 이어 붙어 있다 (도구 규칙 · 손대지 않음).
- 가리킨 카드 없음 (후보 표 밖) — 2 차 인용 대조 해당 없음.
