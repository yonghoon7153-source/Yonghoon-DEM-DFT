# 배치 402 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-28 · 듀엣2 · N-318)

카드 = `yan2022_creep_stress_void_formation_li_se_stripping_flux_competition` (원문 = 본문 11 쪽 + SI 26 쪽 · 크롭 44 = 그림 16 + 표 1 + 식 9 + 근거 문단 18).
서지 (k · l 인용용) = Yan H., Tantratian K., Ellwood K., Harrison E.T., Nichols M., Cui X., Chen L., *How Does the Creep Stress Regulate Void Formation at the Lithium-Solid Electrolyte Interface during Stripping?*, Adv. Energy Mater. 2022, 12, 2102283, DOI 10.1002/aenm.202102283.
재료 = Li 금속 | LLZO · 연속체 계산.  쪽 = PDF 쪽 (SI 에 인쇄된 쪽은 하나 작다).  "박리" = Li 를 전류로 벗겨 냄 (stripping).  j₀ · λ = 빈자리 흐름 식 j₀ exp(λVP/RT) 의 맞춘 상수.  θ = 두 흐름 (크리프 ÷ 전류) 적분비의 로그.

---

## a — 순수 SE 압력별 기공
이 배치에 없음.

## b — 탈압 되돌아옴
이 배치에 없음.

## c — 항복 · 경도 · 크리프
- [c] yan2022_creep_stress_void_formation_li_se_stripping_flux_competition | Li 크리프 입력: 지수 6.6 · 활성화 에너지 37 kJ/mol · A^(−1/m) 3.0 × 10⁵ (표의 단위 Pa/s) · LePage 2019 에서.  298 K 에 σ[MPa] = 2.88 ε̇^(1/6.6) | SI Table S1 · 식 S6 (카드 §4-1 · 4-3) | [본문] · 환산은 [카드 산술] | 이 논문이 잰 값이 아님 · 그림 안 글은 쓰는 범위를 1–2 MPa 로 적음 (Fig. S2) · LPSCl 의 값이 아니다
- [c] 같은 카드 | Li 항복은 14 MPa 를 썼다고 적지만 (Zhang X. 2020 의 16 ± 2 에서) 문턱 없는 점성 유동 식에는 자리가 없다.  크기별 문헌 값: 벌크 0.6–1.26 · 10–2.3 µm 에서 6.7–14 · 기둥 10–100 MPa | SI p.8 (카드 §4-1) | [본문] | 쓴 자리는 [미확인]

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
이 배치에 없음.

## e — 점접촉 법칙의 큰 변형 한계와 대안
이 배치에 없음.

## f — MPM 접촉 · 해상도
- [f] yan2022_creep_stress_void_formation_li_se_stripping_flux_competition | MPM 은 없다.  유한요소에서 공극 모서리의 응력 봉우리를 지수에 넣어 적분하는데, 15 MPa 에서 적분의 약 56–70 % 가 모서리 ±0.25 µm 에서 온다.  격자 크기와 수렴 시험은 적지 않았다 | Fig. 4a · SI p.17 (카드 §3-5) | [판독 + 카드 산술] · [본문] | 2D · 봉우리가 격자에 얼마나 매이는지는 자료가 없음 · 몫의 폭은 그림에서 봉우리를 잇는 법의 차이

## g — 2D → 3D
이 배치에 없음 (1D · 2D 계산이고 3D 로 옮길 때의 말은 없다).

## h — DEM 에서 FE · MPM 으로 넘긴 선례
이 배치에 없음.

## i — 복합 양극 압력별 기공
이 배치에 없음.

## j — 카드가 스스로 적은 한계 중 가압 · 탈압과 닿는 것
- [j] yan2022_creep_stress_void_formation_li_se_stripping_flux_competition | 저자의 권고 (2–3 mA/cm² 에 12 MPa 넘게) 는 0.4–7 MPa 의 네 점에 맞춘 지수식을 그 밖으로 늘린 값이다.  2 µm 공극의 그림에서는 2.5 · 3 mA/cm² 에 13.0 · 13.9 MPa 다 | p.7 · p.9 · Fig. 4g · SI p.12 (카드 §3-1 · 3-4) | [본문] · [판독] | 운전 적층압이지 성형압이 아님 · 네 점은 LLZO 둘 + Li₆PS₅Cl 둘 (이웃 카드)

## k — DEM 의 한계 (서지: Yan et al., Adv. Energy Mater. 2022, 12, 2102283)
- [k] yan2022_creep_stress_void_formation_li_se_stripping_flux_competition | **말 없음** | — | — | —

## l — 소성변형이 왜 어려운가
- [l] yan2022_creep_stress_void_formation_li_se_stripping_flux_competition | 입자 이야기는 없다.  Li 의 항복과 계면 응력이 연구마다 크게 달라 (*"differ significantly from one research work to another"*) 크기 효과를 뺐다고 적는다.  우회 = 탄성 변형을 무시한 비압축 점성 유체 | SI p.4 · p.8 (카드 §4-4) | [본문] | 맞춘 값 둘 (j₀ · λ) 을 문헌 임계 압력 네 점에 맞춤 · 남겨 둔 자료로 검증한 것은 없음 · 계산 비용은 적지 않음

## m — 받아들일 통찰
- [m] yan2022_creep_stress_void_formation_li_se_stripping_flux_competition | **맞춘 점을 검증 그림에 다시 쓰지 않는다**: 지도에 찍은 실험 점 둘은 맞춤에 쓴 네 점 가운데 곡선에 가까운 둘이고, 빠진 둘은 곡선이 2.6 · 2.4 배 크다 (0.4 MPa 점은 지도의 압력축 밖이고, 3 MPa · 0.2 mA/cm² 점은 찍어도 견딘 실험과 어긋나지 않는다).  찍은 둘은 독립 검증이 아니다.  저자는 맞췄다는 것을 여러 자리에 적지만 지도를 말하는 자리 (p.6) 에는 적지 않고 같은 문헌 번호만 단다.  우리 쪽 = 단계 4 · R5 | Fig. 2f · 4f · SI p.12 (카드 §3-1) | [본문] · [카드 산술] | 네 점의 뜻 (치솟은 압력 ↔ 견딘 전류) 도 다름 (이웃 카드)
- [m] 같은 카드 | **맞출 때 넣은 양과 계산에서 꺼낸 양의 정의를 맞춘다**: 상수는 적층압으로 맞추고 지도에는 국부 응력을 넣었다.  우리 쪽 = 단계 4 · 5 (판이 받는 평균 압력 ↔ 입자 안의 응력) | Fig. 2f · 4a (카드 §3-5) | [카드 해석] | 원문은 두 정의의 차이를 다루지 않음
- [m] 같은 카드 | **지표의 적분 구간을 결과 전에 하나로 정한다**: 같은 조건의 θ 가 −0.16 (Fig. 3i · 5e) · −0.06 (4f) · +0.04 (4e) 로 갈린다.  우리 쪽 = 단계 0 | (카드 §3-4) | [판독 ±0.02 · Fig. 4f 는 ±0.04] | ∫J_migration 에 쓴 구간은 [미확인]
- [m] 같은 카드 | **푼 유동이 채우는 부피를 먼저 센다**: 그림의 Li 속도 눈금은 3 µm/s, 결론에 쓴 흐름은 1 nm/s 안팎이다.  우리 쪽 = 단계 2 · 6 (판이 밀어낸 부피 ↔ 줄어든 기공) | Fig. 3a · 식 3 (카드 §3-5) | [판독 + 카드 산술] | 눈금은 속도의 크기이고 방향은 그림에 없음 · 압력에 따라 바뀌는지는 적히지 않음

## n — 논문 에이전트 후보
- [n] Y. Wang, T. Liu, J. Kumar, ACS Appl. Mater. Interfaces 2020, 12, 34771. | 흐름 밖 — 압력과 공극의 실험 · 카드 §13 | papers/ 파일 없음
- [n] K. Tantratian, H. Yan, K. Ellwood, E. T. Harrison, L. Chen, n.d., DOI 10.1002/aenm.202003417. | 흐름 밖 — 같은 저자의 앞선 모형 · 카드 §13 | papers/ 파일 없음
- [n] H. Schmalzried, J. Janek, Ber. Bunsengesellschaft/Phys. Chem. Chem. Phys. 1998, 102, 127. | 흐름 밖 — 빈자리 이완 식의 출처 · 카드 §13 | papers/ 파일 없음
- (이미 목록에 있음) Jolly 2020 · LePage 2019 · Fincher 2020 · X. Zhang 2020 · Tu 2020.

## 카드 문제
- 이 카드 안에서 찾은 문제 없음.
- 이웃 카드: `barai2024_phase_field_void_formation_li_se_surface_diffusion_creep` §13 의 "Yan 외 2022 … 없음" 은 이 카드가 생겨 낡았다 (고치지 않았다).
