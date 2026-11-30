# batch 198 — 정독 질문 a–n 의 근거 (한 편 · 2026-11-30 · 후보 표 N-159)

대상: `jallo2011_interparticle_adhesion_force_surface_energy_roughness_afm` · queue N-159(후보 표 밖, p3_wishlist #84) · 3 순위 DEM 관련 실험·접촉 이론 카드.  
서지: Laila J. Jallo, Yuhua Chen, James Bowen, Frank Etzler and Rajesh Dave, “Prediction of Inter-particle Adhesion Force from Surface Energy and Surface Roughness,” *Journal of Adhesion Science and Technology* **25** (4–5), 367–384 (2011). DOI `10.1163/016942410X525623`. p.는 표지 포함 PDF 쪽.

## a — 순수 SE의 압력별 기공·진밀도·측정 상태

이 배치에 없음.

## b — 탈압 후 되돌아옴과 측정법

이 배치에 없음. AFM 후퇴 시의 pull-off는 성형체 탈압 복원량이 아니다.

## c — 항복·경도·크리프와 환산

이 배치에 없음.

## d — 단단한 입자의 하중 몫·재밍

이 배치에 없음.

## e — 큰 변형에서 점접촉이 깨지는 범위와 대안

이 배치에 없음. p.5의 DMT–JKR 구분은 표면력에 의한 탄성 변형의 영역 구분이지 큰 소성 변형이나 다접촉 보정의 기준이 아니다.

## f — MPM 접촉·다물체·해상도·수치 오차

이 배치에 없음.

## g — 2D에서 3D로의 전이

이 배치에 없음.

## h — DEM에서 FE·MPM으로 넘긴 선례

이 배치에 없음.

## i — 복합 양극 압력별 기공

이 배치에 없음.

## j — 저자가 밝힌 한계 중 가압·탈압 검증과 닿는 것

- [j] `jallo2011_interparticle_adhesion_force_surface_energy_roughness_afm` | 입자 분리력 검증은 소수 입자 선택과 탐침·기판 정렬에 의존한다. “there are difficulties involved with mounting a particle on a cantilever and substrate and making sure the particles are properly aligned during the AFM measurements.” | 카드 §3-3·§4·§10 / p.15–16 §3.3 | [인쇄] | U3·R2의 **국소 법선 분리 실험**에 관한 간접 한계만 해당. 가압 시 하중 분담이나 탈압 후 복원은 다루지 않음.

## k — DEM의 한계를 직접 말한 근거

이 배치에 없음. Jallo et al. (2011), *Journal of Adhesion Science and Technology*는 DEM을 쓰지 않았다. p.4의 “real contact occurs only at the tips of the surface asperities”는 거친 분말의 점착 기하 설명이지 DEM의 조밀 영역 신뢰 상한이 아니다.

## l — 소성변형을 넣기 어려운 이유·우회·비용

이 배치에 없음. Jallo et al. (2011), *Journal of Adhesion Science and Technology*는 탄성 점착 접촉의 DMT 극한을 사용했다(p.5 §1.1). 소성의 계산 난점·연화 우회·보정값·비용은 보고하지 않았다.

## m — 바로 받아들일 통찰

- [m] `jallo2011_interparticle_adhesion_force_surface_energy_roughness_afm` | **흐름 밖: SE 탐침 AFM.** 같은 SE 탐침으로 AM–SE와 SE–SE의 분리력을 짝지어 재고 탐침 입경·독립 입자·접점 반복을 구분한다. A1에서 입경 10·6 µm의 힘이 47.3 ± 1.8·9.0 ± 0.3 nN으로 다르다. | 카드 §3-3·§9 / p.7 §2.4, p.12 Table 2, p.15–16 | [인쇄] + [카드 제안] | 논문은 동종 Al을 RH 50–60%에서 측정했다. 이종 SE 실험·환경은 별도 설계.
- [m] `jallo2011_interparticle_adhesion_force_surface_energy_roughness_afm` | **후보 D0·결과 전 대조 항목.** \(\gamma^d\)와 돌기 기하로 예측한 힘을 독립 AFM에 견주되, RMS 높이에서 정한 \(R^*\)의 규칙을 먼저 명시한다. A1은 \(R^*=16.7/2\) nm에서 12.9 nN이 재현되고 A7은 같은 산술에서 2.87 nN으로 인쇄값 3.2 nN과 다르다. | 카드 §3-1–3-3·§6 / p.5–6, 12 Tables 1–2 | [인쇄] + [카드 산술] | 동종 분산력의 검산이다. 이종 \(\gamma_{12}\)·결합 규칙·판가름 수 0.31은 검증하지 않음.
- [m] `jallo2011_interparticle_adhesion_force_surface_energy_roughness_afm` | **단계 0의 결과 전 정의 원칙·분말 유동.** 힘(nN)과 \(Bo_g\)를 함께 내고, 어느 입자의 어떤 평균경으로 무게를 정했는지 적는다. 같은 A1이 수평균경에서 ≈21,000, 체적평균경에서 ≈1,300이다. | 카드 §3-6·§9 / p.13–17 Figs. 6–7 | [판독, 로그축 ±0.04 decade] + [카드 제안] | 기공 연산자는 아니다. 미압밀 안식각의 처리군 순위에 대한 근거.
- [m] `jallo2011_interparticle_adhesion_force_surface_energy_roughness_afm` | **흐름 밖: 계면 화학.** IGC의 분산 성분은 힘 예측에, 극성 탐침의 \(\Delta G_{\rm sp}\)·\(K_d/K_a\)는 표면 화학 차이를 찾는 데 따로 쓴다. 후자를 이종 표면 에너지 비로 대체하지 않는다. | 카드 §3-4·§3-7 / p.7–9 식 (3), (9), p.16–17 Table 3, Fig. 8 | [인쇄] + [카드 판정] | 산염기성이 AOR을 독립적으로 결정한다는 인과 실험은 없음.

## n — 추가 정독 후보

- [n] K. L. Johnson, K. Kendall and A. D. Roberts, Proc. Roy. Soc. London Series A 324, 301–313 (1971). | m: 탄성 접촉의 JKR 분리력과 DMT 대비 원 가정 확인. 카드 §3-2·§12, p.5, ref. [13]. | 정본 확인 못 함 (API)
- [n] B. V. Derjaguin, V. M. Muller and Y. P. Toporov, J. Colloid Interface Sci. 53, 314–325 (1975). | m: DMT의 접착일·유효 반지름 정의를 RMS 대입과 분리해 확인. 카드 §3-2·§12, p.5, ref. [14]. | 정본 확인 못 함 (API)
- [n] Y. I. Rabinovich, J. J. Adler, A. Ata, R. K. Singh and B. M. Moudgil, J. Colloid Interface Sci. 232, 17–24 (2000). | m: 거친 표면에서 실측 분리력이 매끈한 표면 예측보다 작아지는 근거. 카드 §4·§12, p.4, ref. [20]. | 정본 확인 못 함 (API)
- [n] V. M. Muller, V. M. Yushenko and B. V. Deryaguin, J. Colloid Interface Sci. 77, 91 (1980). | m: Tabor 수에 따른 DMT·JKR 적용 범위의 원 근거. 카드 §3-2·§12, p.5, ref. [31]. | 정본 확인 못 함 (API)
- [n] M. Weth, M. Hofmann, J. Kuhn and J. Fricke, J. Non-Crystalline Solids 285, 236–243 (2001). | j·m: 접근–후퇴 입자 AFM의 실험 절차. 카드 §4·§12, p.7 §2.4, ref. [33]. | 정본 확인 못 함 (API)

## 카드 문제

- **원문 내부 불일치 — DMT 수치 재현.** Tables 1–2에서 \(R^*=R_{\rm rms}/2\)로 A1–A6는 재현되나 A7은 \(\pi(17.1)(53.4)/1000=2.87\) nN, 보고값은 3.2 nN이다. Fig. 5의 A5·A6 막대는 약 1.6·1.75 nN으로 Table 2의 1.7·1.6 nN과 순서가 다르다.
- **원문 내부 불일치 — Fig. 7.** 캡션 문장 6·9 µm 대 범례·본문·Table 2의 6·10 µm. A1 AFM 막대의 큰/작은 입자 \(Bo_g\) 비는 약 0.49이나 인쇄 힘과 명목 구 무게로는 \((47.3/9.0)(6/10)^3=1.14\)다. 개별 질량을 확인할 수 없어 사유는 보류.
- **원문 내부 불일치 — Fig. 8 및 결론의 범위.** Fig. 8 표지상 A4는 약 28°, A5는 약 32.5°이나 Fig. 4에서는 각각 약 32.5°, 29.3°다. 초록의 Bond 수 2–3배 감소는 모든 처리에 맞지 않는다(Fig. 6(b) A1/A2 ≈28배). “one-to-one”은 시료별 엄밀한 순서가 아닌 군별 경향으로 한정한다.
- **큐레이션 상태.** N-159는 후보 표 행이 아닌 queue 식별자다. [F]가 지목한 `capece2015`의 2차 인용 문구는 미제공이므로 그 카드의 오류라고 판정한 사항은 없다. queue 서지와 원문의 실질 차이 없음.
