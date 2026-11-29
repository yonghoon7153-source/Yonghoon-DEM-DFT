# batch 178 — 정독 질문 a–n 의 근거 (한 편 · 2026-11-29 · 후보 표 N-109)

대상: `strauss2020_conductive_additive_argyrodite_ssb_cycling` · 흐름 밖: 도전재·열화, §8-2 다음 독서 · 정본 확인 못 함 (API) → 메인 세션: 중복 카드 없음 · 🔗 6 [메인 세션 대조 2026-11-30].  
서지: Florian Strauss, Dominik Stepien, Julia Maibach, Lukas Pfaffmann, Sylvio Indris, Pascal Hartmann, Torsten Brezesinski, “Influence of electronically conductive additives on the cycling performance of argyrodite-based all-solid-state batteries,” *RSC Advances* **10** (2020) 1114–1119. DOI `10.1039/C9RA10253A`.

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음. 순수 Li₆PS₅Cl의 250 MPa, 실온, 1.8 mS cm⁻¹는 **전도도**이며 기공률이 아니다 [인쇄 p.2, Fig. S2; 카드 §3-4].

## b — 탈압·되돌아옴

이 배치에 없음. 측정 중 55 MPa 유지와 해체 후 단면은 있지만 탈압 전후 치수쌍은 없다 [인쇄 p.2–4; 카드 §4-3].

## c — 항복·경도·크리프

이 배치에 없음.

## d — 단단한 입자의 하중 몫·재밍

이 배치에 없음.

## e — 큰 변형에서 점접촉의 범위와 대안

이 배치에 없음.

## f — MPM 접촉·강체 결합·해상도

이 배치에 없음.

## g — 2D에서 3D로의 전이

이 배치에 없음. 실물 펠릿의 단면 SEM/EDS이지 2D 계산의 3D 검증이 아니다.

## h — DEM에서 FE·MPM으로 상태 넘김

이 배치에 없음.

## i — 복합 양극의 압력별 기공

이 배치에 없음. 양극 375 MPa 성형과 초기 두께 60–90 µm는 기공 곡선이 아니다 [인쇄 p.2–3; 카드 §4-1, §7].

## j — 저자가 밝힌 한계 중 가압·탈압 계산에 닿는 것

이 배치에 없음. 직접 밝힌 미해결점은 분해 경로와 개별 분해종이 임피던스에 주는 효과다(p.5). 균열·파괴가 용량 손실의 **주원인 같지 않다**는 저자의 사후 판단(p.4)을 탈압 모델의 한계나 검증으로 바꾸지 않는다.

## k — DEM 한계의 직접 인용

이 배치에 없음. DEM을 사용하지 않았고 점접촉·겹침·상대밀도의 허용 범위를 논하지 않았다.

## l — 입자 소성 계산의 난점·우회·비용

이 배치에 없음. 냉간 압축은 시편 제조법이다. 소성 계산·우회법·맞춘 기계 매개변수는 없다.

## m — 바로 받아들일 통찰

- [m] `strauss2020_conductive_additive_argyrodite_ssb_cycling` | **단계 0·결과 전 대조 항목**: 압력값에는 시편과 상태를 붙인다. 순수 SE 전도도 250 MPa, 분리층 선압축 125 MPa, 양극 성형 375 MPa, 셀 측정 중 55 MPa, SEM/XPS는 해체 후다. | 카드 §3-4·§4·§7 / p.2–4, Fig. S2 | [인쇄] | 이들을 한 시편의 압력별 기공점으로 묶을 수 없다.
- [m] `strauss2020_conductive_additive_argyrodite_ssb_cycling` | **흐름 밖: 도전재 검증** — 첫 방전과 함께 첫 CE·고율·저율 복귀·유지율을 기록한다. KB는 첫 방전 162–165 mAh g_NCM⁻¹군으로 무첨가와 비슷해도 첫 CE 78%, 50회 유지율 73%다. C65는 173 mAh g_NCM⁻¹, 약 86%, 약 85%. | 카드 §3-1·§3-2 / p.3, Fig. 3 | [인쇄] | 조건별 두 셀 평균. 용량 기준은 NCM 질량이고 첫 CE는 Fig. 3c 확대축 밖이다.
- [m] `strauss2020_conductive_additive_argyrodite_ssb_cycling` | **단계 7·후보 D0 해석** — 접촉망 계산과 별개로 사이클 후 R₃와 S/P 분해종을 보고한다. R₃는 C65·무첨가·TiC 약 100, CNF 120, KB 170 Ω이며, KB에 추가 thiophosphate·sulfate 배정이 있다. | 카드 §3-4·§3-5·§6 / p.4–5, Fig. 5, Fig. S6–S7 | [인쇄] | 방전 OCV에서 얻은 셀 회로 성분이다. 개별 SE/탄소 접점의 저항·분해종별 Ω은 없다.
- [m] `strauss2020_conductive_additive_argyrodite_ssb_cycling` | **흐름 밖: 탄소 선택** — C65–KB에 CNF를 남겨 BET 단일 변수 설명을 검사한다. BET는 CNF 약 24 < C65 약 65 ≪ KB 약 1400 m² g⁻¹이나 CNF의 50회 유지율 81%는 C65의 약 85%보다 낮다. | 카드 §0·§3-1·§9 / p.1, p.3, Fig. 3 | [인쇄; 카드 판정] | 같은 1 wt% 비교이지 형태·부피·실제 반응 접촉면적을 독립 통제한 시험은 아니다.

## n — 원문 추가 독서 후보

- [n] W. Zhang, T. Leichtweiß, S. P. Culver, R. Koerver, D. Das, D. A. Weber, W. G. Zeier and J. Janek, ACS Appl. Mater. Interfaces, 2017, 9, 35888–35896. (서지 일부만) | m: 도전재와 thiophosphate 분해·SOₓ 형성의 대조 조건. 카드 §3-5·§12, 본문 p.4–5 ref. 25. | 정본 카드 없음 (papers/ 목록 · 제1 저자 grep — 인용 카드만 있음) [메인 세션 대조 2026-11-30]
- [n] F. Walther, R. Koerver, T. Fuchs, S. Ohno, J. Sann, M. Rohnke, W. G. Zeier and J. Janek, Chem. Mater., 2019, 31, 3745–3755. (서지 일부만) | m: 무코팅 산화물 CAM에서의 POₓ 관찰과 코팅 해석의 비교 근거. 카드 §3-5·§12, 본문 p.5 ref. 26. | 정본 카드 없음 (papers/ 목록 · 제1 저자 grep — 인용 카드만 있음) [메인 세션 대조 2026-11-30]
- [n] J. Auvergniot, A. Cassel, J.-B. Ledeuil, V. Viallet, V. Seznec and R. Dedryvère, Chem. Mater., 2017, 29, 3883–3890. (서지 일부만) | m: P₂Sₓ·SOₓ·P–S–P에 대한 XPS 배정의 원 근거. 카드 §3-5·§12, 본문 p.4–5 ref. 27. | 정본 카드 없음 (papers/ 목록 · 제1 저자 grep — 인용 카드만 있음) [메인 세션 대조 2026-11-30]

## 카드 문제

- **원문 내부 불일치 — TiC 첫 용량 문구**: p.3의 “charge and discharge capacities (159 …)”를 양쪽 모두 159로 옮기면 CE = 159/159 = 100%로 인쇄된 85%와 충돌한다. 159는 방전값으로 기록하고, 충전은 Fig. 3a [판독] 약 187 ± 3 mAh g_NCM⁻¹로 구분했다. [카드 산술] 159/0.85 ≈ 187.
- **원문 내부 기술 범위 차이 — C-rate**: p.2 방법은 C/10만 명시하나 Fig. 3b와 p.3은 C/5·1C 및 C/10 복귀를 포함한다. 50회 전부를 고정 C/10으로 인용하지 않는다.
- [F]가 전한 Schmitt L417의 서지는 원문과 일치하며 대조할 2차 수치 오류는 제시되지 않았다. 기존 카드 유무·동년 카드·L417 전후 전문은 **정본 확인 못 함 (API)**. → 메인 세션: 정본에 이 논문 중복 카드 없음(파일 목록 · DOI · 쪽 1114 — 인용 카드 schmitt2026 L417 · walther2020 (15) 만) [메인 세션 대조 2026-11-30].
- **n 후보 정리 [메인 세션 대조 2026-11-30]:** Strauss 2018 *ACS Energy Lett.* 3, 992 (ref. 10) = 정본에 카드 있음 (`strauss2018_cam_particle_size_inactive_ncm622_electronic_percolation`) → 🔗 연결 · n 에서 뺌.
- **카드 판독 정정 [메인 세션 대조 2026-11-30]:** 카드 §3-4 Fig. S2 — 우상향 가지의 두 실험점 ≈(68, 57)·(74, 77) Ω (크롭 실험점 화소 중심 · 축 20 Ω 눈금 선형 환산). 카드 본문 같은 줄을 고쳤다. 같은 대조에서 Fig. 1 · 3a–c · S6a · S8 판독과 본문 · 방법 수치 약 45 값 · ref. [10] [21] [25]–[27] 서지는 원문 · 렌더와 같음.
