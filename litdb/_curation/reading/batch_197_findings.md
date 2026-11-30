# batch 197 — 정독 질문 a–n 의 근거 (한 편 · 2026-11-30 · 후보 표 N-158)

대상: `khakhar1997_radial_segregation_granular_mixtures_rotating_cylinders` · N-158은 후보 표 밖 queue 항목, `p3_wishlist #8`.  
서지: D. V. Khakhar, J. J. McCarthy, J. M. Ottino, “Radial segregation of granular mixtures in rotating cylinders,” *Physics of Fluids* **9** (12), 3600–3614 (1997), DOI `10.1063/1.869498` [인쇄 PDF p.1–2, 16]. 아래 p.는 PDF 쪽.

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음.

## b — 탈압 때 되돌아오는 양과 측정법

이 배치에 없음. 식 (7)은 개별 접촉 제하 법칙이지 성형체의 복원량 측정이 아니다.

## c — 항복·경도·크리프와 환산

이 배치에 없음.

## d — 경질·연질 혼합 압축의 하중 분담·재밍

이 배치에 없음.

## e — 큰 변형에서 점접촉이 깨지는 범위와 대안

이 배치에 없음.

## f — MPM 다물체 접촉·해상도·수치 오차

이 배치에 없음.

## g — 2D 결과의 3D 전이

- [g] khakhar1997_radial_segregation_granular_mixtures_rotating_cylinders | 단면 수송 계산은 축 방향을 버렸고, 실험도 축 분리를 막으려고 일부러 짧은 원통(내반지름 7.5 cm, 길이 1.9 cm)을 썼다. “A relatively short cylinder is used to facilitate the determination of the radial concentration profile as well as to prevent the occurrence of axial segregation.” | 카드 §4-1·4-2 / p.6–8, Fig. 2 | [인쇄] | 짧은 실물 드럼과 단면 계산의 대조이지 긴 3D 드럼·3D 압밀로의 환산 근거가 아니다.

## h — DEM에서 FE·MPM으로 넘긴 선례

이 배치에 없음. 경사층 PD로 분리 플럭스를 검토해 드럼 연속체 계산에 썼지만, 입자 배치를 압밀 FE·MPM으로 넘기지 않았다.

## i — 복합 양극의 압력별 기공

이 배치에 없음.

## j — 가압·탈압 계산과 닿는 저자 명시 한계

이 배치에 없음. 저자가 다룬 한계는 층 내 요동에너지 변화, 입도 산포, 드럼 전체 입자 동역학의 당시 계산 비용이다.

## k — DEM의 한계에 대한 직접 근거

- [k] khakhar1997_radial_segregation_granular_mixtures_rotating_cylinders · D. V. Khakhar, J. J. McCarthy, J. M. Ottino (1997), *Phys. Fluids* 9, 3600–3614 | **점접촉·대변형 유효범위는 말 없음.** “The overlap between particles \(\alpha=(2R-D_{ij})\), where \(D_{ij}\) is the distance between centers of particles \(i\) and \(j\), is taken as a measure of the deformation”; 실제 PD 편차에 대해서는 “polydispersity induces some degree of size segregation”이라고 썼다. | 카드 §3-3·4-2 / p.5 식 (6)–(9), p.14–15 §VI | [인쇄] | 겹침을 쓰는 법의 설명을 허용 겹침 상한이나 접촉 독립성의 파탄 근거로 인용할 수 없다.

## l — 입자 소성변형의 어려움·우회·비용

- [l] khakhar1997_radial_segregation_granular_mixtures_rotating_cylinders · D. V. Khakhar, J. J. McCarthy, J. M. Ottino (1997), *Phys. Fluids* 9, 3600–3614 | “The normal force is chosen to mimic an elastic–plastic solid”: 법선 가압 \(k_1\alpha\), 제하 \(k_2(\alpha-\alpha_0)\), \(e=\sqrt{k_1/k_2}\). 실제 입자 형상·부피보존 소성을 풀기 어려운 이유는 설명하지 않는다. 당시 비교는 hybrid 약 18,000개·두 회전 약 일주일 대 단면 Lagrangian 수송 두 회전 약 10 min. | 카드 §4-1·4-2 / p.5 식 (6)–(9), p.15 §VI | [인쇄] | 시간 비교는 **분리 수송**의 계산 부담에 관한 것. \(\beta=2\)는 강구–유리구 분포에 맞춘 계수이지 소성 물성 보정이 아니다.

## m — 받아들일 통찰

- [m] khakhar1997_radial_segregation_granular_mixtures_rotating_cylinders | **단계 0 / 흐름 밖: 믹서 측정 마스크.** 층 제외 \(f_b\)와 층 포함 \(f_{\rm all}\)을 가르고 실험과 계산에는 같은 정의를 쓴다. 거의 반 충전, \(f_T=0.5\) 실험의 \(f_{\rm all}\)은 \(x/L\simeq0.20\)에서 약 0.79, 0.95에서 약 0.02다. | 카드 §3-5·6 / p.11–13, Fig. 11, 14 | 정의 [인쇄], 값 [판독: 양 축 눈금 0.2, 분율 ±0.025] | 드럼의 조성 양성 대조이지 믹서 합격선이 아니다.
- [m] khakhar1997_radial_segregation_granular_mixtures_rotating_cylinders | **흐름 밖: 무분리 판정 시간.** 분리 시작 시험에서 국소 \(I_s\)의 최저와 후기값을 모두 기록하고 분리항을 끈 짝을 둔다. 빠른 혼합 실험은 약 1.5회전에서 약 0.28까지 낮아진 뒤 약 0.30–0.31로 되오른다. | 카드 §3-6·9 / p.13 식 (37), p.14 Fig. 15–16 | 식·조건 [인쇄], 값 [판독: 1회전/0.1 눈금, ±0.05회전/±0.01] | 창 크기 미보고, 실험 이진화에 반사광 편향. 최적 회전 수 자체는 전이하지 않는다.
- [m] khakhar1997_radial_segregation_granular_mixtures_rotating_cylinders | **후보 D0 / 흐름 밖: 밀도 분리 검증.** 경사층의 \(\ln[f/(1-f)]\) 기울기와 속도 요동을 따로 기록한다. MC의 \(\bar E=0.5\)에서 \(M=1.86(1-\bar\rho)\); PD는 같은 직선 경향에서 벗어나는 산포도 보인다. | 카드 §3-1·3-3 / p.5 식 (14), p.8–10 Fig. 4–9 | [인쇄] | 같은 크기·밀도차 모형의 검증이다. 크기 percolation·점착에 같은 식을 가정하지 않는다.
- [m] khakhar1997_radial_segregation_granular_mixtures_rotating_cylinders | **결과 전 대조 항목 / 흐름 밖: 공간 프로파일 보존 검사.** 시간 간격·격자를 바꿔 결과 의존성을 보고, 구역별 전체 number density와 국소분율에서 복원한 \(f_T\)가 초기값을 보존하는지 확인한다. | 카드 §4-1·6 / p.10 §V B | [인쇄] | 입자수를 보존하는 혼합 계산의 검사이며 압밀 기공률 수렴 시험을 대신하지 않는다.

## n — 원문 확인 후보

- [n] S. B. Savage and C. K. K. Lun, “Particle size segregation in inclined chute flow of dry cohesionless granular materials,” *J. Fluid Mech.* **189**, 311 (1988). | m — 경사층 크기 분리를 밀도 분리 구성식과 구별하는 원전; 카드 §3-1·12, 원문 [1] | 정본 확인 못 함 (API)
- [n] G. H. Ristow, “Particle mass segregation in a two-dimensional rotating drum,” *Europhys. Lett.* **28**, 97 (1994). | g·m — 2D 드럼에서 질량 분리 시간척도가 어떻게 나오나; 카드 §3-4·12, 원문 [3] | 정본 확인 못 함 (API)
- [n] D. V. Khakhar, J. J. McCarthy, T. Shinbrot, and J. M. Ottino, “Transverse flow and mixing of granular materials in a rotating cylinder,” *Phys. Fluids* **9**, 31 (1997). | m — 비분리 드럼의 흐름장·충전별 혼합률 대조; 카드 §3-2·12, 원문 [12]. 같은 해 다른 논문 | 정본 확인 못 함 (API)
- [n] V. N. Dolgunin and A. A. Ukolov, “Segregation modeling of particle rapid gravity flow,” *Powder Technol.* **83**, 95 (1995). | m — 크기차 플럭스의 \(f\) 의존성을 직접 확인; 카드 §3-1·12, 원문 [21] | 정본 확인 못 함 (API)
- [n] O. R. Walton, “Numerical simulation of inclined chute flows of monodisperse, inelastic, frictional spheres,” *Mech. Mater.* **16**, 239 (1993). | k·m — 경사층 PD의 접촉 법칙과 단분산 검증 범위; 카드 §4-1·12, 원문 [31] | 정본 확인 못 함 (API)

## 카드 문제

- **서지:** 원제는 “granular **mixtures**”이다. queue bib와 일치, 제공 메모의 잘못된 목록 제목 “granular materials”와 구별한다. 이웃 카드의 2차 인용 문장은 제공되지 않아 오류 여부 보류. 같은 해 다른 논문 [12]의 기존 카드·상호 링크도 정본 확인 못 함 (API).
- **원문 내부 불일치 — 측정 조건:** p.12 서술의 강구 분율에 따른 층 두께·각도 증가와 Table II 첫 세 행의 실제 변화 \(0.19-0.22=-0.03,\ 57^\circ-61^\circ=-4^\circ\)가 반대다. p.13 빠른 혼합 설명의 \(\bar H=0.3\)과 Fig. 15–16의 \(0.45\)도 다르다. 그림별 비교는 해당 표·범례를 따른다.
- **원문 내부 불일치 — 식:** Fig. 2의 바깥쪽 법선과 식 (24)–(25)의 분리항 부호를 함께 쓰면 무플럭스에서 고밀도분율이 표면 쪽으로 증가한다. 식 (27b)는 식 (26)의 \(\gamma_s\)에 밀도차를 한 번 더 곱한다(\(68\times0.7=47.6\)). 물리적 이동 방향·보존형·실제 코드가 대조되기 전에는 인쇄식을 그대로 구현하지 않는다. Table II 반올림값의 \(\gamma_s=66.7\) 대 사용값 68은 반올림 가능성을 남긴다.
- **원문 내부 불일치 — 판독·교차참조:** Fig. 16의 초기 실험점 약 0.455와 이론 기준 0.5를 구별한다. 식 (37)의 유한 \(N\) 완전분리값은 반반 창에서 \(0.5\sqrt{N/(N-1)}\)다. p.10 요동에너지 평균의 식 참조 (5)/(3), p.13 Savage 인용 번호 [32]/참고목록 [33]도 구별한다. 실험 대조부의 흐르는 층 5–6입경과 결론의 최대 약 10입자는 용례가 다르므로 행별 측정값을 우선한다.
