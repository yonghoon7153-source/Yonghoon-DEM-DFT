# 배치 431 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-28 · 듀엣2 · N-347)

카드 = `poletayev2026_li6ps5cl_supercooled_fluid_correlated_hopping_mlip_md` (원문 = 한 PDF 22 쪽 · 본문 p.1–11 + SI p.12–22 · 크롭 46 = 그림 19 + 표 4 + 식 3 + 근거 문단 20).
서지 (k · l 인용용) = A. D. Poletayev, M. S. Islam, B. J. Morgan, *Superionic lithium-ion transport in the argyrodite Li₆PS₅Cl resembles a supercooled fluid*, arXiv:2612.04931v1, 2026-12-03 (**동료 심사 전 프리프린트**), DOI 10.48550/arXiv.2612.04931.
재료 = Li₆PS₅Cl 결정 벌크 (원자 모의 · 실험 없음).  쪽 = PDF 쪽.

## a — 순수 SE 압력별 기공
이 배치에 없음.

## b — 탈압 되돌아옴
이 배치에 없음.

## c — 항복 · 경도 · 크리프
이 배치에 없음.

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
이 배치에 없음.

## e — 점접촉 법칙의 큰 변형 한계와 대안
이 배치에 없음.

## f — MPM 접촉 · 해상도
이 배치에 없음.

## g — 2D → 3D
이 배치에 없음.

## h — DEM 에서 FE · MPM 으로 넘긴 선례
이 배치에 없음.

## i — 복합 양극 압력별 기공
이 배치에 없음.

## j — 카드가 스스로 적은 한계 중 가압 · 탈압과 닿는 것
이 배치에 없음. (생산 MD 가 바깥 압력 0 의 NPT 라는 것뿐 · p.12)

## k — DEM 의 한계 (서지: Poletayev et al., arXiv:2612.04931, 2026 · 프리프린트)
- [k] poletayev2026_li6ps5cl_supercooled_fluid_correlated_hopping_mlip_md | **말 없음** | — | — | —

## l — 소성변형이 왜 어려운가
- [l] poletayev2026_li6ps5cl_supercooled_fluid_correlated_hopping_mlip_md | **말 없음** | — | — | —

## m — 받아들일 통찰
- [m] poletayev2026_li6ps5cl_supercooled_fluid_correlated_hopping_mlip_md | **고온 MD 의 Ea 로 상온을 말하지 않는다**: 이 모의에서 D 의 Ea 는 353 K 위 0.26 · 아래 0.32 eV, 전도는 0.24 · 0.38 eV 다.  353 K 위의 D 직선을 293 K 까지 늘이면 맞춘 구간에 따라 모의 값의 1.5–2.05 배가 된다 (353–443 K 맞춤 – 443–600 K 맞춤 · 293 K 의 D 자체가 높게 잡힌 값) | Fig. 1b · c (카드 §3-4) | [본문] + [판독 + 카드 산술] | 프리프린트 · 배열 하나로 보임 · 600 K 위는 없음
- [m] 같은 카드 | **MSD 창 안의 시간 지수를 온도마다 함께 싣는다**: 200 ns 궤적으로도 293 K 의 기울기는 0.809 이고, 저자가 D · σ 를 높게 잡았다고 적는다.  이 논문의 곡선을 2–50 ps 창으로 읽으면 끝 기울기의 D 보다 600 K 1.12 · 500 K 1.26 · 293 K 4.2 배 높다 | Table III · Fig. S8 (카드 §3-5) | [본문] + [판독 + 카드 산술] | 이 퍼텐셜 · 이 셀의 배수라 우리 값의 보정으로 쓰지 않는다
- [m] 같은 카드 | **도약의 수로 빠르기를 말하지 않는다**: S 케이지 둘레는 도약이 많지만 되돌아옴과 고리가 많아 느린 경로를 채우고, Cl 둘레는 적어도 빠른 경로에 많다.  성공률은 313 K 에서 S 둘레 4–8 %, Cl 둘레 21–54 % [판독 · 케이지 사이 도약] | Fig. 3b · d · S11 (카드 §3-6) | [판독] | 조성 x = 1 하나 · Cl 을 늘린 이득은 실험으로 알려진 것이고 이 논문은 그 까닭을 경로 분석으로 풀이함
- [m] 같은 카드 | **D 의 활성화 에너지를 "도약 빈도" 와 "상관" 으로 나눌 때는 도약의 정의를 함께 적는다**: 되돌아오는 것까지 세면 빈도 0.07–0.085 eV, 되돌림을 다 지우면 353 K 위에서 0.26 eV (본문 · Fig. S9 안내선은 0.22–0.26) 로 D 에 맞는다고 저자가 적고, 되돌아오지 않는 도약의 활성화가 D 에 가까운 것을 Li 끼리의 상호작용이 활성화에 기여한다는 근거로 든다 (p.7).  353 K 아래에서 σ 가 D 보다 더 지는 활성화는 이렇게 세도 남는다.  곱은 정의에서 거의 같게 묶여 있다 | p.3 · p.16 · Fig. S9 (카드 §3-3) | [본문] + [카드 해석] | 2.8 Å 문턱을 바꾼 시험 안 적힘
- [m] 같은 카드 | **격자가 맞는다고 퍼텐셜이 맞는 것이 아니다**: PBEsol 은 313 K 격자 9.860 Å 로 SCAN+rVV10 (9.865) 과 비슷하지만 진동이 물러 버려졌다.  PBE 라벨은 전도도가 약 4 배, PBE0 은 약 3 배 높다고 적는다 | p.12 · Fig. S2 (카드 §3-8) | [본문] | 전도도 배수는 온도가 안 적힘 · 약 5,900 구조로 줄인 모형 · 검증 힘 오차가 2.0–2.4 배 [원자료]

## n — 논문 에이전트 후보
- [n] J. Ding, M. K. Gupta, C. Rosenbach, H.-M. Lin, N. C. Osti, D. L. Abernathy, W. G. Zeier, and O. Delaire, Liquid-like dynamics in a solid-state lithium electrolyte, Nature Physics 21, 118 (2025). | 흐름 밖 — QENS 와 60 meV 봉우리의 다른 풀이 · 카드 §14 | papers/ 파일 없음
- [n] A. D. Poletayev, J. A. Dawson, M. S. Islam, and A. M. Lindenberg, Defect-driven anomalous transport in fast-ion conducting solid electrolytes, Nature Materials 21, 1066 (2022). | 흐름 밖 — σ(ν) 셈법과 확산 영역 판정 · 카드 §14 | papers/ 파일 없음
- [n] A. K. Lavrinenko, T. Famprikis, J. A. Quirk, et al., Optimizing ionic transport in argyrodites: a unified view on the role of sulfur/halide distribution and local environments, Journal of Materials Chemistry A 12, 26596 (2024). | 흐름 밖 — 음이온 배열과 조성을 바꾼 계산 · 카드 §14 | papers/ 파일 없음
- [n] J. Lee, S. Ju, S. Hwang, J. You, J. Jung, Y. Kang, and S. Han, Disorder-dependent li diffusion in Li6PS5Cl investigated by machine-learning potential, ACS Applied Materials & Interfaces 16, 46442 (2024). | 흐름 밖 — SCAN 라벨 · 무질서를 바꾼 MLIP-MD · 카드 §14 | papers/ 파일 없음
- [n] J. Kim, J. Kim, J. Kim, J. Lee, Y. Park, Y. Kang, and S. Han, Data-Efficient Multifidelity Training for High-Fidelity Machine Learning Interatomic Potentials, Journal of the American Chemical Society 147, 1042 (2025). | 흐름 밖 — 적은 고급 라벨로 범함수 올리기 · 카드 §14 | papers/ 파일 없음

## 카드 문제
- 이 카드 안에서 찾은 문제 없음.
- 이웃 카드에서 틀린 줄은 찾지 못했다.
- 원문의 어긋남 (카드 §11): f 의 아래쪽 활성화 이름표 0.21 ↔ 그은 선 0.23 · 되돌림을 다 지운 도약의 0.26 eV ↔ Fig. S9e · f 의 안내선 0.22 와 0.26 · "Cl 둘레의 되돌아오지 않는 도약은 어디서나 적다" ↔ 경로 하나당으로는 Cl-Cl-Cl 이 500 K 에서 둘째 · PBE 의 진동이 10 % 넘게 무르다는 말 ↔ Fig. S2a 의 S 봉우리 5.5–10 % · Fig. 3a · S11a · S13 설명문의 색과 모양이 그림과 반대.
