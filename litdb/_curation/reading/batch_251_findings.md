# batch 251 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-21 · 후보 표 N-196)

대상: `lee2027_low_temperature_assb_review_se_cathode_anode_strategies` · N-196 (1저자 12-18 업로드 G5 · 두 파일 md5 같음 · DFT / DEM 나눠 쓰기 · 리뷰 → hong2026 깊이)
서지: Hyojoo Lee, Joo Hyeong Suh, Jaeik Kim, Wei Kong Pang, Konstantin Konstantinov, Junyoung Mun\*, Taeseup Song\*, Jung Ho Kim\*, *Low-Temperature All-Solid-State Batteries*, *Nano-Micro Lett.* 19, 3 (2027) · DOI 10.1007/s40820-026-02270-0

저온 ASSB 리뷰다 — 자체 계산 · 실험 0 · DEM · MPM · FEM 0 · 기공 · 밀도 · 기계 물성 0. 압력은 표 1–3 의 운전 셀 압력 칸 (2–100 MPa · 28 행 중 8 행) 뿐. 쪽 = PDF 쪽 = 인쇄 쪽.

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음

## b — 탈압 때 되돌아오는 양과 측정법

이 배치에 없음

## c — 항복·경도·크리프와 환산

이 배치에 없음 (기계 물성 값 0 · "황화물 · 결함 공학 SE 는 기계 강도가 낮아 계면 변형 · 덴드라이트 관통이 쉽다" 는 정성 문장만 · p.18 · 카드 §4.9)

## d — 단단한 입자와 무른 입자의 하중 분담·재밍

이 배치에 없음

## e — 큰 변형에서 점접촉 법칙이 깨지는 범위와 대안

이 배치에 없음

## f — MPM 접촉·강체 결합·해상도

이 배치에 없음

## g — 2D → 3D 전이

이 배치에 없음

## h — DEM → FE · MPM 으로 넘긴 선례

이 배치에 없음

## i — 복합 양극 (AM + SE) 의 압력별 기공

이 배치에 없음 (Peng 2023 [133] SE 입도 S/L 배치의 공극은 SEM 정성 서술 · 기공률 값 0 · p.22–24 · Fig. 9k · 카드 §4.12)

## j — 스스로 적은 한계 가운데 가압 · 탈압과 닿는 것

- [j] lee2027 (Lee · 2027 · Nano-Micro Lett.) | "영하에서 열 수축 · 기계 불일치가 접촉 손실을 키워 Li 이온 플럭스가 불균일해진다" — 정량 0 | p.28 §5 (카드 §4.18) · p.5 §3 요인 (iii) (`txt_p5_three_degradation_factors.png`) | [인쇄] 정성 | 리뷰 문장 · 원 근거 [104] 원문 미확인 · 압력 · 온도 · 재료 조건 없음
- [j] lee2027 | 표 1–3 의 셀 압력 칸이 28 행 중 8 행만 (2 · 20 · 25 · 50 · 80 · 100 MPa) · 'Stack pressure' (표 1) ↔ 'Cell press.' (표 2 · 3) 정의 없음 | p.8–10 (카드 §3d · §10-⑯) | [인쇄] · [카드 셈] | 운전 압력 · 성형압과 다른 양 · 우리 ≈300 MPa 성형과 같은 축 아님

## k — DEM 의 한계

말 없음 (DEM · 입자 모델 · 접촉 법칙 언급 0 · 전망 p.29 에 "first-principles calculations, 3D modeling, and AI-assisted optimization" 한 줄뿐)

## l — 소성변형이 왜 어려운가

말 없음 (입자 소성 · 큰 변형 언급 0)

## m — 받아들일 통찰

- [m] 율속 이동의 두 방향 — Lu 2024 ESM [111]: SE 층을 LASI-80Si 로 바꾸면 영하 율속이 R_ohm (SE 입계 · 38.21 > 35.22 kJ mol⁻¹) 에서 R_cc (38.94 > 34.39) 로 · Lu 2024 ACS Nano [130] (원 카드): 계면을 LIC 로 고치면 율속이 SE 입계로 | 흐름 밖: 계면 저항 · 저온 계면 계산의 동기 (어느 쪽을 고치든 다른 쪽이 율속이 되는 정지 조건) | p.12–14 · `txt_p13_rate_limiting_shift.png` · 카드 §9-1
- [m] 저온에서 탄소 첨가제의 역할 역전 — 상온에선 CNT 가 LIC 분해를 부르지만 −10 · −30 °C 에선 부반응이 억제되어 전하이동 이득만 남는다 (Deng 2022 [124]) · 음극 쪽은 반대 (탄소가 LPSCl 환원 분해 · Tan 2021 [135]) | 흐름 밖: 믹싱 · 양극 조성 판단을 온도 · 전위별로 나누기 | p.19 · p.25 · `txt_p19_deng_cnt_ref124.png` · 카드 Q5
- [m] SE 입도 배치 S/L — 양극층엔 작은 SE (≈1 µm · 조밀 · 계면 좋음) · SE 층엔 큰 SE (≈60 µm · 입계 저항 작아 σ 7.0×10⁻³ vs 2.8×10⁻³ S cm⁻¹) | 흐름 밖: 입도 설계 (우리 📏 입도 묶음과 같은 질문 · 원 논문 Peng 2023 [133] 카드 없음) | p.22–24 · Fig. 9k,l · 카드 §4.12
- [m] 함정 — 리뷰 그림에 덧씌운 조건 라벨은 원 논문 조건이 아니다 (Fig. 4i '−10 °C 0.2C' ↔ 원 −30 °C 18 mA g⁻¹) · 리뷰 표의 참고문헌 칸이 한 칸씩 밀릴 수 있다 (표 1 8a-b · 8c-d) | 흐름 밖: 문헌 인용 규율 (리뷰 그림 · 표를 쓰면 원 논문으로 되짚기) | 카드 §10-② · ③

## n — 논문 에이전트 후보

- [n] P. Lu, Y. Wu, D. Wu, F. Song, T. Ma et al., Rate-limiting mechanism of all-solid-state battery unravelled by low-temperature test-analysis flow. *Energy Storage Mater.* 67, 103316 (2024). doi 10.1016/j.ensm.2024.103316 | m (저온 율속 분해 방법 · LPSCl vs LASI-80Si · R_ohm · R_cc Arrhenius) · 우주 V12 계열 · 카드 §3a · §14 | litdb 확인: `ls papers` · DOI · 제목 grep 0 건
- [n] P. Lu, Z. Zhou, Z. Xiao, J. Lu, J. Zhang et al., Materials and chemistry design for low-temperature all-solid-state batteries. *Joule* 8(3), 635–657 (2024). doi 10.1016/j.joule.2024.01.027 | 저온 ASSB 의 이른 field map · `hong2025` 카드도 '다른 논문' 으로 짚음 · 카드 §14 | litdb 확인: 0 건
- [n] P. Lu, Y. Xia, Y. Huang, Z. Li, Y. Wu et al., Wide-temperature, long-cycling, and high-loading pyrite all-solid-state batteries enabled by argyrodite thioarsenate superionic conductor. *Adv. Funct. Mater.* 33(8), 2211211 (2023). doi 10.1002/adfm.202211211 | 리뷰 안 최저 온도 (−60 °C) ASSB 셀 · 우주 극저온 근거 후보 · 카드 §3b | litdb 확인: 0 건
- [n] S. Deng, M. Jiang, N. Chen, W. Li, M. Zheng et al., Regulating electronic conductivity at cathode interface for low-temperature halide-based all-solid-state batteries. *Adv. Funct. Mater.* 32(45), 2205594 (2022). doi 10.1002/adfm.202205594 | m (저온 탄소 부반응 억제) · 카드 §4.10 | litdb 확인: 0 건
- [n] L. Peng, C. Yu, Z. Zhang, R. Xu, M. Sun et al., Tuning solid interfaces via varying electrolyte distributions enables high-performance solid-state batteries. *Energy Environ. Mater.* 6(2), e12308 (2023). doi 10.1002/eem2.12308 | i · m (SE 입도 배치 · 복합 양극 미세구조) · 카드 §4.12 | litdb 확인: 카드 없음 (`lei2026_se_particle_size_effects_review` 가 인용만)

## 카드 문제

- 원문 문제 22 건은 카드 §10 (표 1 참고문헌 8a-b [109] · 8c-d [124] 밀림 · Fig. 7j 캡션 [109] · Fig. 10 패널 본문 뒤바뀜 · Fig. 4i 덧씌운 라벨 · LTOC 72 ↔ 62 · Fig. 3 '장벽 증가' · Fig. 2 캡션 ↔ 그림 · Ni–Cd 50–75 ↔ 40–60 · LDE '무시할 용량' ↔ ≈130 · LCPE-60 160 ↔ 그림 105 · '세 차수' = 2.4 · BStSi 31 ↔ 32.9 % 등).
- 다른 카드 문제: 없음 (원 카드 4 편 숫자 다 맞음 · `lu2024` 원 카드의 '장벽 = 자리 에너지 차이' 판정을 리뷰가 따르지 않을 뿐 — 원 카드 문제 아님).
