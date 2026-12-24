# batch 342 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-24 · N-258)

대상: `lamb2026_strain_glass_bragg_xpcs_na3ps4_domain_walls` · N-258 (1저자 12-24 업로드) · 45 쪽 (본문 p.1–25 · 보충 자료 p.26–45 같은 파일 · 따로 온 SI 없음)
서지: Erik S. Lamb, Nicolò D'Anna, … Ying Shirley Meng, Oleg G. Shpyrko, *Strain-Glass Dynamics in the Superionic Conductor Na3PS4*, arXiv:2611.04547v3 [cond-mat.mtrl-sci] (2026-11-14) · 프리프린트 · 미심사

Na₃PS₄ 일차 입자 하나씩의 Bragg XPCS 실험 — 계산 0 · DEM 0 · MPM 0 · 압력 0. 쪽 = PDF 쪽 (보충 자료는 인쇄 쪽 + 25).

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음 (압축 · 기공 측정 0 · 시료는 에폭시 속 묽은 분말 · p.14)

## b — 탈압 때 되돌아오는 양과 측정법

이 배치에 없음

## c — 항복·경도·크리프와 환산

이 배치에 없음 (기계 물성 0. 국소 정방 편차 변형 상한 1.4 × 10⁻² 는 격자 상수에서 셈한 기하 값이지 항복 · 경도가 아님 · 식 (8) · 카드 §4-1)

## d — 단단한 입자와 무른 입자의 하중 분담·재밍

이 배치에 없음 (원문의 'jamming' 은 인용 [39] 제목 안에만)

## e — 큰 변형에서 점접촉 법칙이 깨지는 범위와 대안

이 배치에 없음

## f — MPM 접촉·강체 결합·해상도

이 배치에 없음

## g — 2D → 3D 경고·증거

이 배치에 없음 (측정은 3D 입자 · 계산 없음)

## h — DEM → FE · MPM 넘김 선례

이 배치에 없음

## i — 복합양극의 압력별 기공

이 배치에 없음

## j — 카드가 적은 '아직 못 함·한계' 중 가압·탈압과 닿는 것

- [j] `lamb2026_strain_glass_bragg_xpcs_na3ps4_domain_walls` | 저자가 '응력' 이라 부른 것은 잔류 밀링 응력의 추론뿐이고 응력 크기 · 하중 · 압력 변수가 없다. 에폭시 매립 · 405 K 가열이 주는 외부 응력과 543 K · 2 h 열처리 뒤 급랭 이력은 논의되지 않는다 | p.8 · p.14 · 카드 §10-11 · §10-18 · §13 | [본문] · [카드 해석] | 가압 · 탈압과 직접 닿는 자료 0

## k — DEM의 한계

- [k] 같은 카드 (Lamb et al., 2026, arXiv:2611.04547v3 · 프리프린트) | **말 없음** (DEM 을 쓰지도 인용하지도 않는다) | — | [본문] | —

## l — 소성변형이 왜 어려운가

- [l] 같은 카드 | **말 없음** (입자 계산 · 소성 모형 없음). 가까운 것은 '변이 재배향은 강체 회전이 아니라 음 · 양이온의 집단 재배열' (`Fig. 1a` 캡션) 이라는 격자 수준 설명뿐 | `Fig. 1` 캡션 | [본문] | 입자 규모 소성과 다른 이야기

## m — 받아들일 통찰

- [m] 같은 카드 | 볼밀 황화물 SE 의 국소 변이 무늬는 정적이지 않고 298 K 에서 τr ≈ 43 s 로 움직이며, 열처리 (405 K) 뒤 냉각하면 ~10⁴ s 로 사실상 멈춘다 → MLIP-MD (ps–ns) 로 낸 확산 · σ 는 그 무늬를 고정한 값이라는 한계 문장 · 흐름 밖: 수송 계산 해석 | `Table S3` · p.9–10 · `txt_p9_cool` · `txt_p10_cool` | [본문] | Na₃PS₄ · 입자 하나 · 이온전도 미측정
- [m] 같은 카드 | 잡음 바닥을 '요동의 아래 절반 표준편차' 로 잡고 3σ 로 사건을 세면 잡음만으로도 사건이 나온다 — 식 (5) 의 '이웃 줄 빼기' 를 흉내 낸 정규 잡음이면 870 점에 평균 ≈20 개 (15–26) · 1320 점에 ≈31 개 — 우리 MD · DEM 시계열의 사건 셈에도 정적 대조 계산을 먼저 돌려 바탕 개수를 뺀다 · 흐름 밖: 시계열 분석 | p.17 · `Fig. 5b` · `Fig. S10` · 카드 §10-4 | [카드 산술] | 가정: 정규 잡음 · A 는 이웃한 두 줄의 차
- [m] 같은 카드 | 늘인 · 압축 지수 맞춤의 τr 이 맞춤 범위의 5–26 배면 '하한' 으로만 쓴다 (t-NPS 2190 s ↔ τmax 384 s · 350 K 10190 ↔ 384 s) — 우리 MSD · 자기상관 맞춤 보고 규칙 · 흐름 밖: 맞춤 보고 | `Table S3` · `Table S4` · 카드 §10-1 · §10-2 | [본문] · [카드 산술] | —

## n — 논문 에이전트 후보

- [n] Krauskopf, T., Culver, S. P. & Zeier, W. G. Local Tetragonal Structure of the Cubic Superionic Conductor Na3PS4. Inorganic Chemistry 57, 4739–4744 (2018) | c-NPS 국소 정방 · 벌크 Na 이동도가 두 다형에서 같다는 근거 (m · 이 카드 §2 · §3) | 원문 [9] | 카드 없음
- [n] Famprikis, T. et al. Under Pressure: Mechanochemical Effects on Structure and Ion Conduction in the Sodium-Ion Solid Electrolyte Na3PS4. Journal of the American Chemical Society 142, 18422–18436 (2020) | 기계화학 · 압력과 구조 · 이온전도 — 이 편에 없는 압력 변수 (j · m) | 원문 [13] | 카드 없음
- [n] Sanborn, C., Ludwig, K. F., Rogers, M. C. & Sutton, M. Direct Measurement of Microstructural Avalanches during the Martensitic Transition of Cobalt Using Coherent X-Ray Scattering. Physical Review Letters 107, 015702 (2011) | 사태 검출법의 원전 — 식 (5) 의 원래 부호 · 정적 기준 시료의 잡음 바닥 확인 (m · 카드 §10-4 · §10-20) | 원문 [40] | 카드 없음

## 카드 문제

- 원문 안의 어긋남 (카드 §10): t-NPS τr 창 밖 외삽 · 자유 기저선 c 오차가 값의 7 배 · `Fig. S8` g₂ 가 1 아래 · '대략 두 자릿수 느림' 의 바탕값은 창 밖 외삽 (비 54–70 배는 원문 표현과 맞음) · 사태 거듭제곱 범위 0.52 자릿수 · 정적이라는 350 K 에서도 사태 ≈36 개 · 사태 개수 `Fig. 5b` ↔ `Fig. S10` 이 온도마다 최대 5 개 다름 (§10-4) · Δℓpx 오차 ± 0.67 ↔ `Table S2` ± 0.26 (49 칸 재셈 0.258) · `Fig. S6` 가운데 분할 ↔ `Table S3` · 365 K 무게중심 이동이 298 K 보다 큼 · `Fig. 4` 캡션 d · ξ 범위 · 350 K 프레임 간격 본문 3 s ↔ 자료 2 s (§10-17) · ξ '굵어짐' p.8 ↔ SM p.5 유보 (§10-19) · 식 (5) A₋ 부호와 최소 간격 '15 s' ↔ 그림 15 프레임 (§10-20)
- 기존 카드 문제: 없음 (관련 카드 넷과 숫자를 주고받지 않음)
