# 배치 396 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-27 · 듀엣2 · N-312)

카드 = `agier2022_void_growth_li_electrode_impurity_creep_flux_focussing` (원문 = 본문 16 쪽 + SI 2 쪽 + 영상 4 · 크롭 56 = 그림 15 + 표 1 + 식 19 + 근거 문단 17 + 영상 정지 화면 4).
서지 (k · l 인용용) = Agier J.A.B., Shishvan S.S., Fleck N.A., Deshpande V.S., *Void growth within Li electrodes in solid electrolyte cells*, Acta Mater. 2022, 240, 118303, DOI 10.1016/j.actamat.2022.118303.
재료 = Li 금속 | LLZO · 축대칭 유한요소 · 실험 없음.  쪽 = 인쇄 쪽 (= PDF 쪽).  "박리" = Li 를 벗겨 냄 (stripping).  a₀ = 불순물이나 처음 보이드의 반지름.

---

## a — 순수 SE 압력별 기공
이 배치에 없음 (전해질은 단단하고 빈틈 없는 연속체).

## b — 탈압 되돌아옴
이 배치에 없음.

## c — 항복 · 경도 · 크리프
- [c] agier2022_void_growth_li_electrode_impurity_creep_flux_focussing | Li 크리프: σ = σ₀(ε̇/ε̇₀)ⁿ · σ₀ 1 MPa · ε̇₀ 0.01 s⁻¹ · n 1/6.6 (ε̇ ∝ σ^6.6 과 같음).  ε̇ < 10⁻⁵ s⁻¹ 는 선형 (확산 크리프) | 식 14 (p.5) · Table 1 (p.7) · 카드 §0-2 | [본문] | LePage 2019 · Sargent · Ashby 1984 에서 가져온 값 · 바뀌는 응력 0.35 MPa 는 [카드 산술] · LPSCl 의 값이 아니다

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
이 배치에 없음 (불순물 알갱이는 보이드를 받치지만 하중은 싣지 않았다).

## e — 점접촉 법칙의 큰 변형 한계와 대안
이 배치에 없음.

## f — MPM 접촉 · 해상도
이 배치에 없음 (유한요소 · 움직이는 격자 · Li – 불순물 겹침은 벌칙으로 막음 p.7 · 격자 시험 없음).

## g — 2D → 3D
- [g] agier2022_void_growth_li_electrode_impurity_creep_flux_focussing | 축대칭이라 보이드 하나는 3D 모양이다.  보이드끼리 이어지는 것은 계산하지 않고 간격 식 (26 · 27) 으로만 셈한다.  2D → 3D 의 말은 없다 | p.2 · p.13 (카드 §4-4) | [본문] | —

## h — DEM 에서 FE · MPM 으로 넘긴 선례
이 배치에 없음.

## i — 복합 양극 압력별 기공
이 배치에 없음.

## j — 카드가 스스로 적은 한계 중 가압 · 탈압과 닿는 것
- [j] agier2022_void_growth_li_electrode_impurity_creep_flux_focussing | "무너짐" 은 Li 가 전해질에 처음 닿는 순간이고 계산이 거기서 멈춘다.  1 mA/cm² · 압력 없음의 마지막 장면에는 가장자리 (r 2–3.9 µm) 에 높이 약 0.05 µm 의 고리 틈이 남는다.  닿은 자리로 전류가 다시 흐르는지는 원문에 없다 | SI p.1 · Fig. 7 (840 s) · 영상 S2 (카드 §3-2) | [본문] · [판독] | —
- [j] 같은 카드 | 적층압이 σ₀ 와 같은 1 MPa 여도 틈은 없어지지 않고 a − a₀ 0.40 µm 로 남는다 (1 mA/cm² · a₀ 0.25 µm) | Fig. 11a (카드 §3-4) | [판독] | 벗겨지는 전류가 만드는 틈이라 성형 뒤의 빈틈과 다르다

## k — DEM 의 한계 (서지: Agier et al., Acta Mater. 2022, 240, 118303)
- [k] agier2022_void_growth_li_electrode_impurity_creep_flux_focussing | **말 없음** | — | — | —

## l — 소성변형이 왜 어려운가
- [l] agier2022_void_growth_li_electrode_impurity_creep_flux_focussing | 전해질의 소성은 **말 없음** (단단한 면).  Li 의 큰 변형은 비압축 크리프 흐름으로 두고 움직이는 격자로 푼다: *"capable of coping with the large distortion of the Li"* | p.7 (카드 §4-4) | [본문] | 틈이 닫히는 순간 계산이 끝난다 · 비용은 적지 않음

## m — 받아들일 통찰
- [m] agier2022_void_growth_li_electrode_impurity_creep_flux_focussing | **압력을 내려 가며 하는 시험은 "산 압력 → 죽은 압력" 의 구간으로 견준다**: 같은 곡선이 전하로는 실측에 견줘 −47 ~ +46 %, 단을 내린 시험 (Wang 2019) 은 압력으로 한 단 (0.4 MPa) 안팎에서 맞는다 (Krauskopf 2019 의 점은 0.34 MPa 차이 · 압력을 내린 시험인지 확인 못 함).  우리 쪽 = 결과 전 대조 항목 · 흐름 밖: 운전압 – 접촉 손실 | Fig. 14b + wang2019 카드 (카드 §3-5) | [판독 · 카드 산술] | 입력 둘을 바꾼 뒤의 곡선이고, 계산의 압력은 일정하다
- [m] 같은 카드 | **처음 닿은 때와 다 닫힌 때를 갈라 적고, 빈틈은 계면 폭과 높이로 따로 싣는다**.  우리 쪽 = 단계 0 · 7 | Fig. 7 · 영상 S2 (카드 §3-2) | [판독 · 카드 해석] | —
- [m] 같은 카드 | **빈 보이드가 통째로 옮겨 가 닫히는 전하 = 높이 ÷ 4.89 µm per mAh/cm²** (전류 집중이 작을 때).  우리 쪽 = 흐름 밖: Li 음극 | Fig. 6 (카드 §3-7) | [카드 산술 · 영상 S1 과 0.01 µm 안] | a₀ ≪ κZ₀ 에서만
- [m] 같은 카드 | **"멈췄다" 는 판정은 반지름이 아니라 부피의 시간 변화로 한다**: 0.4 mA/cm² 의 보이드 부피는 약 0.5 → 0.1 이하 → 0.2 µm³ 로 출렁인다.  우리 쪽 = 단계 6 의 끝남 판정 | 영상 S3 (카드 §3-2) | [판독 ±0.04 µm³] | —

## n — 논문 에이전트 후보
- [n] X. Zhang, Q.J. Wang, K.L. Harrison, S.A. Roberts, S.J. Harris, Pressure-driven interface evolution in solid-state lithium metal batteries, Cell Rep. Phys. Sci. 1 (2020) 100012. (원문 목록 그대로) | j — 압력으로 Li/전해질 계면이 바뀌는 연속체 모형 (p.2 가 앞선 모형으로 부름) | 카드 없음 확인 (2026-12-27 · `papers/`)
- Shishvan 2021 · Roy 2021 · Krauskopf 2019 (ACS AMI) · LePage 2019 · Sargent · Ashby 1984 는 받을 목록에 이미 있어 적지 않았다.

## 카드 문제
- `litdb/papers/chatterjee2025_diffuse_interface_metal_anode_void_model.md` 545 · 632 행: t_f 를 "공극 하나만 남는 (첫) 시각 · Agier 2022 정의" 로 적는다.  Agier 의 t_f 는 불순물 간격 L_p 가 2a_max 와 같아지는 때 (계산) 또는 전압이 치솟는 때 (실측) 다.  C_crit = j·t_f 의 꼴만 같다.  449 행은 꼴만 빌렸다고 읽히게 적혀 있어 맞다.
