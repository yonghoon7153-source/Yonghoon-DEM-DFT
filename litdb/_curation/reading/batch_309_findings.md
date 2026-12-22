# batch 309 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-22 · N-244)

대상: `hartel2024_transition_metal_substitution_argyrodite_structure_transport` · N-244 (사용자 12-22 업로드 · argyrodite 묶음 6 번) · 본문 15 쪽 + SI 16 쪽 (그림 S1–S19 · 표 S1–S10) + CIF 8 + 원자료 축소본
서지: Johannes Hartel 외 (교신 Wolfgang G. Zeier), *Investigating the Influence of Transition Metal Substitution in Lithium Argyrodites on Structure, Transport, and Solid-State Battery Performance*, *Chem. Mater.* 2024, 36, 10731–10745 · DOI 10.1021/acs.chemmater.4c02281

실험 논문 (치환 고체전해질 · 양극 계면) — DFT 0 · DEM 0 · MPM 0. 입자 압밀은 시료 준비로만 나온다.

## a — 순수 SE의 압력별 기공 곡선

- [a] hartel2024_transition_metal_substitution_argyrodite_structure_transport | 곡선 아님 · 한 점: 등방 413 MPa 30 분 펠릿의 상대밀도 87–89 % (여덟 조성 모두) → 기공 11–13 % [카드 산술] | 카드 §3c · §12 · 논문 p.10734 | [본문] | Li5.5PS4.5Cl1.5 · Li6PS5Br 와 Zn 치환체 (LPSCl 아님) · 진밀도 기준 · 누른 채인지 뺀 뒤인지 원문에 없음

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

## g — 2D → 3D 경고·증거

이 배치에 없음

## h — DEM → FE · MPM 넘김 선례

이 배치에 없음

## i — 복합양극의 압력별 기공

- [i] hartel2024_transition_metal_substitution_argyrodite_structure_transport | 곡선 아님 · 한 점: NCM83 : 양극액 70 : 30 wt 복합체 기공률 ≈18.9 ± 1.7 % (x 0) · ≈17.0 ± 1.7 % (Zn 0.1) · 등방 400 kN 50 분 | 카드 §12 · `Fig. S12b` · 논문 p.10734 | [판독] (축 픽셀 비례) | 면적이 없어 MPa 로 못 바꾼다 · 셀의 실제 성형 (한 축 3 t 3 분) 과 다른 방법 · 양극액 d50 12.70 / 10.69 μm (섞기 전) · NCM 입도 없음

## j — 카드가 적은 '아직 못 함·한계' 중 가압·탈압과 닿는 것

- [j] hartel2024_transition_metal_substitution_argyrodite_structure_transport | σ 를 잴 때의 압력 · 펠릿 두께 · 반복 수가 없고 탈압 거동을 다루지 않는다 | 카드 [미확인] 1–3 · §18 | [원문에 없음] | —

## k — DEM의 한계

- [k] `hartel2024_transition_metal_substitution_argyrodite_structure_transport` (Hartel, Banik, Ali, Helm, Strotmann, Faka, Maus, Li, Wiggers, Zeier, 2024, *Chem. Mater.*) | **말 없음** (DEM 을 쓰지도 인용하지도 않는다) | — | [본문] | —

## l — 소성변형이 왜 어려운가

- [l] `hartel2024_transition_metal_substitution_argyrodite_structure_transport` (Hartel, Banik, Ali, Helm, Strotmann, Faka, Maus, Li, Wiggers, Zeier, 2024, *Chem. Mater.*) | **말 없음** (입자 변형 계산 0) | — | [본문] | —

## m — 받아들일 통찰

- [m] `hartel2024_transition_metal_substitution_argyrodite_structure_transport` (Hartel, Banik, Ali, Helm, Strotmann, Faka, Maus, Li, Wiggers, Zeier, 2024, *Chem. Mater.*) | 도펀트 점유를 명목에 묶지 않고 정련해 명목값이 나오는지 본다 (Zn 0.058 · 0.122 · 0.144 / 0.041 · 0.113 · 0.164 · Cl 계 x 0.10 만 명목보다 2.6 σ 큼 [카드 산술]) — 다른 자리 (P) 도 같은 틀에서 시험한다 · 흐름 밖: DFT 도펀트 지도의 자리 라벨 등급 | 카드 §5.1 · `Table S1` · `Fig. 2b` · p.10734 | [본문] · [원자료] | 다른 자리 모형의 R 값은 싣지 않음
- [m] 같은 카드 | 호스트에 처음부터 LiCl 1.2 · LiBr 0.7 wt% 가 있어 'LiX 가 보이면 둘째 상' 규칙은 호스트를 탈락시킨다 → 도펀트가 든 상 (ZnS) 을 따로 센다 · 흐름 밖: 녹는 한계 라벨 규칙 | 카드 §6 · §11-2 · `Table S3` · `Table S7` | [본문] | 상 분율 오차 없음
- [m] 같은 카드 | 24 시간 전위 유지 + 30 분마다 임피던스 → R₂+R₃ 를 √t 에 맞춘 기울기로 CEI 저항 속도를 잰다. 3.8 V vs In/InLi 부터는 t 에 비례해 √t 틀이 깨진다 · 흐름 밖: 계면 저항 · 열화 모형 | 카드 §3e · §4c · §5.4 · 식 (1) · `Fig. 5` · `Fig. S14` | [본문] | 저항 속도이지 두께 속도가 아님 · 표준편차가 조성 차이만큼 큼
- [m] 같은 카드 | 치환체의 Ea 는 맞춘 온도 구간에 따라 40 meV 넘게 달라진다 (253–298 K 438 · 451 ↔ 173–223 K 394 · 406 meV, x 0.15) → Ea 를 옮길 때 구간을 같이 적는다 · 흐름 밖: 이온전도 대조 | 카드 §3c · §5.2 · `Fig. S8` | [원자료 · 카드 산술] | 까닭은 [미확인]

## n — 논문 에이전트 후보

- [n] Chen, T.; Zhang, L.; Zhang, Z.; Li, P.; Wang, H.; Yu, C.; Yan, X.; Wang, L.; Xu, B., *Argyrodite Solid Electrolyte with a Stable Interface and Superior Dendrite Suppression Capability Realized by ZnO Co-Doping*, ACS Appl. Mater. Interfaces 2019, 11 (43), 40808–40816 (ref 42) | 같은 Br 호스트에 Zn + O — 이 논문의 Zn 만 넣은 결과와 짝 (m · 도펀트 라벨) | litdb 확인: papers/ 에 chen2019 · 40808 없음
- [n] Gautam, A.; Ghidiu, M.; Suard, E.; Kraft, M. A.; Zeier, W. G., *On the Lithium Distribution in Halide Superionic Argyrodites by Halide Incorporation in Li7−xPS6−xClx*, ACS Appl. Energy Mater. 2021, 4, 7309–7315 (ref 18) | 정련 출발 구조 · Li₅.₅PS₄.₅Cl₁.₅ 호스트의 Li 분포 (m) | litdb 확인: papers/ 에 gautam 없음
- [n] Gautam, A.; Sadowski, M.; Ghidiu, M.; Minafra, N.; Senyshyn, A.; Albe, K.; Zeier, W. G., *Engineering the Site-Disorder and Lithium Distribution in the Lithium Superionic Argyrodite Li6PS5Br*, Adv. Energy Mater. 2021, 11 (5), 2003369 (ref 27) | 급랭이 자리 무질서와 σ 를 바꾸는 근거 — 계열 B 의 합성 교락을 푸는 데 필요 (m) | litdb 확인: papers/ 에 gautam 없음
- [n] Zuo, T. T.; Rueß, R.; Pan, R.; Walther, F.; Rohnke, M.; Hori, S.; Kanno, R.; Schröder, D.; Janek, J., *A Mechanistic Investigation of the Li10GeP2S12|LiNi1-x-yCoxMnyO2 Interface Stability in All-Solid-State Lithium Batteries*, Nat. Commun. 2021, 12 (1), 6669 (ref 34) | √t 성장 해석의 원전 (m) | litdb 확인: papers/ 에 카드 없음 (zuo2022 는 다른 논문)

## 카드 문제

- 원문 쪽 (카드에 적음): 결론의 '용량이 더 빨리 준다' 가 계열 B 원자료와 반대 · `Fig. S8` 세로축 10 배 · `Table S8` Zn 점유 ↔ CIF · 보관 자료의 Li55PS45Cl15 중성자 .dat 가 x 0.05 시료와 같은 파일 · 무치환 3.8 V XPS 문장 · `Fig. S19` 의 x 0 0 회 판이 3.7 V 판의 사본 · `Fig. S9` 의 셀이 `Fig. 4` 평균 ± 표준편차 밖 · '3.7 V 가 용량이 가장 높다' 가 x 0 의 10–40 회에서는 안 맞음.
- 다른 카드: `banik2022_substitutions_oxidative_stability_argyrodite` 의 DOI 칸 'n/a' — 이 논문 ref 61 에 서지 (*ACS Appl. Energy Mater.* 2022, 5, 2045–2053) 가 있다. 고치지 않았다.
- 비교 단계 보강 (12-22 · banik2022 · wu2026 과 견줌): 카드에 Vegard → 고용체 읽기 (p.10736) · SOₓ 가 느는 까닭 (p.10742) · 기공률 오차의 뜻 (`Fig. S12` 캡션) 을 더했다. 틀린 값은 찾지 못했다.
