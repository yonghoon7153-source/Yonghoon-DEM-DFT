# batch 203 — 정독 질문 a–n 의 근거 (한 편 · 2026-11-30 · 후보 표 N-164)

대상: `capece2014_porosity_prediction_particle_interactions_dry_coating_cohesive_powders` · N-164(후보 표 밖, p3_wishlist #73) · 본문 11쪽, SI 없음.  
서지: M. Capece, Z. Huang, D. To, Marie Aloia, Charles Muchira, R.N. Davé, A.B. Yu, *Prediction of porosity from particle scale interactions: Surface modification of fine cohesive powders*, *Powder Technology* 254 (2014) 103–113. DOI `10.1016/j.powtec.2014.01.006`.

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음

## b — 탈압 때 되돌아오는 양과 측정법

이 배치에 없음

## c — 항복·경도·크리프와 환산

이 배치에 없음

## d — 단단한 입자와 무른 입자의 하중 분담·재밍

이 배치에 없음

## e — 큰 변형에서 점접촉 법칙이 깨지는 범위와 대안

이 배치에 없음

## f — MPM 접촉·강체 결합·해상도

이 배치에 없음

## g — 2D→3D 전이

이 배치에 없음

## h — DEM에서 FE·MPM으로 넘긴 선례

이 배치에 없음

## i — 복합 양극의 압력별 기공

이 배치에 없음

## j — 가압·탈압 계산과 닿는 저자 명시 한계

- [j] `capece2014_porosity_prediction_particle_interactions_dry_coating_cohesive_powders` | 출발층 기공을 잘 설명해도 미코팅 입자의 거칠기를 정확하게 정할 수 없다: “even accurate prediction in the porosity may not allow precise determination of the surface roughness.” | 카드 §3-9·§10 / p.10 §4.4, Fig. 10 | [인쇄] | 압밀 **이전** 표면 입력의 불확실성이다. 가압·탈압 모델 자체의 오차를 측정한 논문은 아니다.

## k — DEM의 한계를 직접 말했는가

이 배치에 없음

Capece et al. (2014), *Powder Technology*는 DEM을 실행하지 않았다. p.7의 “Rumpf's model only considers a single asperity and is likely to under-predict the cohesive force.”는 한 쌍의 **단일 표면 돌기 인력식**에 대한 말이다. 조밀층 DEM의 허용 겹침이나 접촉 독립 가정의 한계로 인용하지 않는다(카드 §4-3).

## l — 입자 소성·큰 변형을 계산하기 어려운 이유와 우회

이 배치에 없음

Capece et al. (2014), *Powder Technology*, p.2는 “Later developments of the multi-asperity model also incorporated the effect of particle deformation as well as the spatial and size distributions of asperities on the inter-particle force [16].”라고 **선행연구**를 지목한다. 이 논문 안에 소성 모델·검증·비용은 없다(카드 §4-3·§12).

## m — 받아들일 통찰

- [m] `capece2014_porosity_prediction_particle_interactions_dry_coating_cohesive_powders` | **단계 0·단계 4의 출발층:** 기공률 숫자와 함께 준비법·부피·진밀도 기준을 사전 기록한다. 여기서는 FT4 날 컨디셔닝 뒤 25 ml 분할 질량, \(\varepsilon=1-\rho_b/\rho_p\), 호스트 진밀도, 3회 반복이다. | 카드 §3-2·§4-1·§6 / p.4 식 (7) | [인쇄] | 자유 투하층·가압층·탈압층과 동일 상태가 아니다.
- [m] `capece2014_porosity_prediction_particle_interactions_dry_coating_cohesive_powders` | **후보 D0·결과 전 대조 항목:** \(Bo_g\)만 남기지 말고 표면 조합, \(F_{\rm vdW}\), 어느 입자의 무게인지 따로 남긴다. 이 논문은 대표 호스트 무게 기준으로 \(Bo_g\)가 증가할수록 기공이 커지는 측정 경향을 정리했다. | 카드 §3-1·§3-7 / p.2–3 식 (1)·(5a,b), p.7 식 (10)·Fig. 5 | [인쇄] | \(\varepsilon_0=0.44\) 고정 및 \(m=3.09,\ n=0.224\) 적합은 이 무압밀층의 값이지 우리 모델의 보정 목표가 아니다.
- [m] `capece2014_porosity_prediction_particle_interactions_dry_coating_cohesive_powders` | **흐름 밖: 믹서 코팅 입력:** 식 (6)의 목표 SAC와 실제 표면 덮임을 구분한다. Fig. 8의 전환은 호스트 10·25·50 µm에서 각각 약 0.12·0.05·0.025%로 읽히지만 **모델 계산**이다. | 카드 §3-1·§3-8 / p.4 식 (6), p.8–9 §4.3·Fig. 8 | [인쇄 조건·판독: 로그 SAC 주눈금 1 decade, ±0.05–0.1 decade] | 저 SAC 계열 실험이 없고 믹서 운전 중의 혼합 지표도 없다.
- [m] `capece2014_porosity_prediction_particle_interactions_dry_coating_cohesive_powders` | **단계 4·후보 D0의 입력 점검:** 미코팅 거칠기는 기공률 하나로 정하지 않는다. 평활 가정은 대체로 과대, 200 nm 고정 가정은 대체로 과소 예측했다. \(\varepsilon\)를 ±0.02 바꾸는 돌기 폭을 보고 다른 표면 측정이 필요한 입도 구간을 고를 수 있다. | 카드 §3-9·§9 / p.9–10 Fig. 9·10 | [인쇄·판독] | ±0.02는 측정 오차나 보편 허용 기준이 아니다.

## n — 참고문헌 중 원문 확인 후보

- [n] Y. Chen, J. Yang, R. Dave, R. Pfeffer, Fluidization of coated group C powders, AIChE J. 54 (2008) 104–121. | m: 카드 §3-1·§3-8. 세 돌기 모델과 SAC가 유동화에서 어떻게 사용됐는지 식 (1)의 원출처 확인. | 정본 확인 못 함 (API)
- [n] Y. Chen, L. Jallo, A. Quintanilla, R. Dave, Characterization of particle and bulk level cohesion reduction of surface modified fine aluminum powders, Colloids Surf., A 361 (2010) 66–80. | l·m: 카드 §4-3(ii). 돌기 분포와 입자 변형을 힘 계산에 얼마나 포함했는지 원문 확인. | 정본 확인 못 함 (API)
- [n] Y. Chen, M. Quintanilla, J. Yang, J. Valverde, R. Dave, Pull-off force of coated fine powders under small consolidation, Phys. Rev. E. 79 (2009) 041305. | j·m: 카드 §4-3·§12. 작은 압밀 뒤 쌍 인발력과 무압밀 인력 추정을 구분할 측정 근거. | 정본 확인 못 함 (API)
- [n] A. Yu, C. Feng, R. Zou, R. Yang, On the relationship between porosity and interparticle forces, Powder Technol. 130 (2003) 70–76. | m: 카드 §3-2·§4-2. 식 (10)의 원래 재료·경계조건 및 거칠기 계수의 정의 확인. | 정본 확인 못 함 (API)
- [n] E. Beach, G. Tormoen, J. Drelich, R. Han, Pull-off force measurements between rough surfaces by atomic force microscopy, J. Colloid Interface Sci. 247 (2002) 559–566. | m: 카드 §3-9·§11. 미코팅 표면 거칠기·인발력의 독립 측정과 인용 범위 확인. | 정본 확인 못 함 (API)

## 카드 문제

- **원문 내부 불일치 — 방향·재료명:** p.2의 “low porosity”는 초록·Fig. 2·식 (10)의 점착 증가 방향과 어긋난다. p.3은 R972, Table 2·Fig. 2·3은 R972P다.
- **원문 내부 불일치 — 그림 축·캡션:** Fig. 1 세로축의 \(10^0,10^1\) 순서가 뒤집혀 있다. Fig. 8 캡션 끝의 “SAC = 100%”는 SAC를 변화시킨 가로축·본문과 다르다. 식 (2)의 \(l_0=z_0\)로 계산한 전환은 약 0.123·0.049·0.025% [카드 산술, §3-8].
- **원문 내부 불일치 — 작은 게스트의 인력 항:** p.8의 guest–host 설명과 p.6의 host–host 설명이 다르다. \(l_0\simeq d_g\ll d_p\)에서 식 (1)의 첫 항은 \(d_g^{-2}\), 둘째 항은 \(d_g\)에 비례하므로, 아주 작은 돌기에서 다시 커지는 쪽은 첫 항이다 [카드 산술, §11].
- **원문 내부 불일치 — 자연 돌기 법칙:** Fig. 9 하단 제목에서 \(\beta\) 지수가 빠져 보인다. 식 (11)의 차원은 \([\alpha]={\rm m}^{1-\beta}\)라서 \(\beta=0.6\)일 때 본문의 \({\rm m}^{0.4}\)와 합치하고 Notation의 \({\rm m}^{\beta}\)와는 다르다. 10 µm에서 인쇄 계수의 결과는 400 nm로, p.10이 비교한 60–380 nm 상단에 가깝지만 범위 밖이다 [카드 산술, §11].
- **서지·이웃 카드:** queue의 M. Aloia·C. Muchira는 첫 쪽의 Marie Aloia·Charles Muchira로 풀어 적었다. `capece2015`의 2차 인용 원문이 제공되지 않아 그 카드의 오류는 확인되지 않았다.
