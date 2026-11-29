# batch 176 — 정독 질문 a–n 의 근거 (한 편 · 2026-11-29 · 후보 표 N-107)

대상: `chouchane2024_dry_thick_electrode_fem_ml_rate_capability` · 건식 후막 FEM + ML, 단계 7 및 흐름 밖 STEP4 율 특성 · 정본 확인 못 함 (API) → 메인 세션: 중복 카드 없음 · 🔗 7 [메인 세션 대조 2026-11-30].  
서지: Mehdi Chouchane, Weiliang Yao, Ashley Cronk, Minghao Zhang, Ying Shirley Meng. Improved Rate Capability for Dry Thick Electrodes through Finite Elements Method and Machine Learning Coupling. *ACS Energy Letters* **9**, 1480–1486 (2024). DOI `10.1021/acsenergylett.4c00203` [인쇄 본문 p.1].

## a — 순수 SE의 압력별 기공

이 배치에 없음

## b — 탈압 때 되돌아오는 양과 측정법

이 배치에 없음

## c — 항복·경도·크리프

이 배치에 없음

## d — 단단한 입자의 하중 몫·재밍

이 배치에 없음

## e — 점접촉의 파탄 범위와 대안

이 배치에 없음

## f — MPM 접촉·다물체·해상도

이 배치에 없음

## g — 2D → 3D 전이의 근거

이 배치에 없음

## h — DEM에서 FE·MPM으로 넘긴 선례

이 배치에 없음

## i — 복합 양극(AM + SE)의 압력별 기공

이 배치에 없음

## j — 가압·탈압 계산과 닿는 한계

- [j] `chouchane2024_dry_thick_electrode_fem_ml_rate_capability` | 셀 제조에서는 열 캘린더링하고 실형상 분말을 사용했지만, 계산에서는 분쇄 일차입자를 직접 해상하지 못해 축소 이차입자로 대체했다. “Due to the associated computational cost, it was impossible to use primary particles instead of secondary ones for the ball-milled particles to mimic the experiment (see Figure S2).” | 카드 §4-1–3·11 / 본문 p.4, SI p.1–2 Fig. S2 | [인쇄] | 계산비 한계는 **분쇄 형상의 수송 메시**에 관한 것. 압밀·균열·탈압을 계산한 근거가 아니며 압력·회복량은 [미확인].
- [j] `chouchane2024_dry_thick_electrode_fem_ml_rate_capability` | 분쇄 NMC가 많은 막에서 기계적 성질이 빨리 나빠져 혼합층의 분쇄분을 NMC 중 25 wt%로 제한했다. 분리막 인근 조각을 캘린더링 균열 가능성으로 논의했다. | 카드 §4-1·11 / 본문 p.4 Fig. 4A, SI Fig. S5 | [인쇄] | 저자 해석·제조 제약이지 AM 파괴율·강도·하중 분담 측정이 아니다.

## k — DEM의 한계를 직접 말한 근거

이 배치에 없음

## l — 입자 소성변형이 왜 어려운가

이 배치에 없음

## m — 받아들일 통찰

- [m] `chouchane2024_dry_thick_electrode_fem_ml_rate_capability` | **단계 7·흐름 밖: 구조→율 대리 모델.** 입자 ID와 전극 ID를 함께 남겨 FEM 한 회에서 여러 라벨을 얻되, 새 전극 성능 검증에서는 전극을 통째로 분리한다. 10전극, 경계 제외 2,076입자 × 네 DOD = 8,304 관측 구조가 이유다. | 카드 §3-1·9 / 본문 p.2 Fig. 1, SI p.2 | [인쇄] 표본 구조·10% 검증; 전극 그룹 분리는 카드 제안 | 7.3%는 FEM SOD 기준이며 저자들이 전극별 hold-out을 했는지는 [미확인].
- [m] `chouchane2024_dry_thick_electrode_fem_ml_rate_capability` | **단계 7.** 깊이 원점을 집전체로 고정하고 각 입자에 분리막부터의 경로 지표, 전해질 접촉면, 전자상 접촉면, 입자 크기를 붙인다. 전극 단일 평균이 가리는 저이용 집전체층을 찾을 수 있다. | 카드 §3-1·6 / 본문 p.2–3 Fig. 2 | [인쇄] | 액체 굴곡도 수치를 고체 경로에 옮기지 않는다. 고체전해질 연결·계면 저항 정의는 별도.
- [m] `chouchane2024_dry_thick_electrode_fem_ml_rate_capability` | **결과 전 대조 항목.** 같은 상층을 공유한 구조쌍에서 `단층 SOD − 이층 SOD`를 먼저 정의하고, 층 순서를 뒤집은 대조도 둔다. 1C FEM 용량 +11%의 이득이 주로 바꾼 층에 있고 역이층은 실험에서 불리하다. | 카드 §6·9 / 본문 p.4 Fig. 3, SI Fig. S3·S4 | [인쇄] | 구조→성능 대조법. 압밀 모델 간 맞춤이나 절대값 전이에는 쓰지 않는다.
- [m] `chouchane2024_dry_thick_electrode_fem_ml_rate_capability` | **흐름 밖: STEP4 율 특성 보고.** 충전율·방전율·실제 면적용량·전극 두께·셀 범위를 함께 표로 둔다. 이층은 C/2에서 \(168\times0.04003/0.015\approx448\) Ah/L, 1C에서 \(86\times0.04003/0.015\approx230\) Ah/L다. | 카드 §3-2·11 / 본문 p.5 Fig. 4–5, SI p.11 Table S3 | [인쇄] 비용량·로딩·두께; [카드 산술] 환산 | 약 450 Ah/L는 이층 C/2의 전극값. 셀/팩·1C 값으로 쓰지 않는다.

## n — 후속 정독 후보

- [n] Chouchane, M.; Rucci, A.; Lombardo, T.; Ngandjong, A. C.; Franco, A. A. Lithium Ion Battery Electrodes Predicted from Manufacturing Simulations: Assessing the Impact of the Carbon-Binder Spatial Location on the Electrochemical Performance. Journal of Power Sources 2019, 444, 227285. https://doi.org/10.1016/j.jpowsour.2019.227285. | m: 제조 구조의 CBD 위치를 전기화학 성능으로 넘기는 방법 확인(카드 §4-2, SI ref. 5). DEM 인계 선례인지는 원문에서 판정 | 정본 카드 없음 (papers/ 목록 · DOI grep — 인용 카드만 있음) [메인 세션 대조 2026-11-30]

## 카드 문제

- **원문 내부 불일치 — 전류:** 1C = 8 mA/cm²(본문 p.2·4, SI p.2) ↔ Table S2의 \(J_{\rm CC}=0.2\) mA/cm². 비 \(8/0.2=40\) [카드 산술]. 운전·템플릿 값의 연결 [미확인].
- **원문 내부 불일치 — Table S3:** 이층 \(200\times0.04003=8.006\) ↔ 8.06 mAh/cm². 같은 두께·고상 진밀도를 가정하면 질량비 \(0.712/0.70=1.017\) ↔ 표 로딩 비 \(40.03/42.25=0.947\) [카드 산술]. 동일 시편·진밀도 가정이 맞는지 [미확인].
- **원문 내부 비교 기준 — 체적용량:** 초록 +40%와 본문 약 두 배는 분모가 명시된 같은 결과가 아니다. Table S3의 비슷한 로딩 C/2 행 기준 \(448/279=1.61\); 낮은 로딩의 Ni-rich C/2 행 기준 \(448/315=1.42\) [카드 산술]. Fig. 5의 일부 흰 기호도 표에서 두께·질량으로 체적값 계산이 가능하다(카드 §11).
- **원문 내부 표기·그림:** Table S1의 `Solid Electrolyte` 경계 이름 ↔ 실제 액체 전해액. Fig. 2B의 CBD를 언급한 캡션 ↔ CBD 굴곡도 계열 미표시. 정상 이층 1C 수염 끝은 Fig. 4B 약 56–111, Fig. S4 약 62–117 mAh/g [판독, 눈금 50, 약 ±3]; 폭은 비슷하나 같은 극값으로 합치지 않는다.
- **큐레이션·공개 자료:** queue PDF 제작 제목과 빈 저자 필드는 첫 쪽 서지로 보완했다. N-107에 제시된 2차 인용 서지에는 충돌 없음. 저장소 URL은 원문과 일치하나 커밋 파일 본문·안내 PDF는 API 대조 보류. 다른 카드·중복·동저자 동년 여부는 **정본 확인 못 함 (API)** → 메인 세션: 정본에 이 논문 중복 카드 없음(파일 목록 · DOI · 제목 · ‘Chouchane’ — 인용 카드만) [메인 세션 대조 2026-11-30].
- **n 후보 정리 [메인 세션 대조 2026-11-30]:** Zhang 2023 *Joule* 7, 201 (SI ref. 1 · `zhang2023_pfib_multiscale_imaging_4d_thick_cathode`) · Lu 2020 *Joule* 4, 2746 (SI ref. 6 · `lu2020_insitu_nanoct_calendering_microstructural_evolution`) · Cooper 2016 *SoftwareX* 5, 203–210 (본문 ref. 18 · `taufactor_tortuosity_factor_tomography_tool`) = 정본에 카드 있음 → 🔗 연결 · n 에서 뺌.
- **카드 서지 정정 [메인 세션 대조 2026-11-30]:** 카드 §12 본문 ref. 18 TauFactor 쪽 = **203–210** (본문 p.7 렌더). 카드 §12 SI ref. 6 Lu 2020 저자열 = SI p.12 인쇄 목록(…Hinds, G.; **Kendrick, E.; Brett, D. J. L.;** Shearing, P. R. · 11인)으로 고쳤다. 카드 머리 · 🔗 의 `comparison_vs_ours_DEM` 링크 = `../comparison_vs_ours_DEM.md`(파일은 litdb/ 바로 아래). 그 밖 대조 약 50 값(§0 · §3 · §4 · §6-2 판독 · §11 산술 · Table S2 · S3)은 원문 · 렌더와 같음.
