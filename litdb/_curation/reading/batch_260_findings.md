# batch 260 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-21 · 후보 표 N-208)

대상: `bazzoun2026_resonant_acoustic_mixing_se_coating_ionic_percolation_high_loading_cathode` · N-208 (1저자 12-18 업로드 J1 · '일요일 후보' · DFT / DEM 나눠 쓰기 · SI 누락 보고 요청) · 본문 13 쪽 + SI 5 쪽
서지: Ali Mohammad Bazzoun, Steffen Hink, Kai Peter Birke, *Engineering ionic percolation in high-loading ASSB cathodes through solid electrolyte coating on CAM via resonant acoustic mixing*, Chem. Eng. J. 543 (2026) 178637 · DOI 10.1016/j.cej.2026.178637

실험만의 논문이다 — DFT · DEM · MPM · FEM 계산 0.  압력은 400 MPa 한 값.  쪽 = PDF 쪽 = 인쇄 쪽 · SI 쪽 = SI PDF 쪽.

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음 (순수 SE 펠릿은 400 MPa 한 번 · σ 만 · 밀도 · 두께 미기재)

## b — 탈압 때 되돌아오는 양과 측정법

이 배치에 없음 (누르기 전 → 뺀 뒤 두께 비만 · BM 0.849 · RAM 0.720 [카드 산술 · 표 S1] — 되돌아옴을 따로 뗄 수 없음)

## c — 항복·경도·크리프와 환산

이 배치에 없음 (영률 ∼22 / ∼161 GPa 은 인용값 · p.5)

## d — 단단한 입자와 무른 입자의 하중 분담·재밍

이 배치에 없음 (정성: BM 의 CAM–SE 덩어리 · PTFE 덩어리가 '누를 때 재배열을 막는다' 는 저자 해석 · p.7)

## e — 큰 변형에서 점접촉 법칙이 깨지는 범위와 대안

이 배치에 없음

## f — MPM 접촉·강체 결합·해상도

이 배치에 없음

## g — 2D → 3D 경고·증거

이 배치에 없음

## h — DEM → FE · MPM 넘김 선례

이 배치에 없음 (저자 앞선 DEM → FEM · RNM 연구 [33] 을 말로만 인용 · 정본 카드 `bazzoun2026_dem_fem_rnm_ionic`)

## i — 복합양극의 압력별 기공

- [i] bazzoun2026_resonant_acoustic_mixing_se_coating_ionic_percolation_high_loading_cathode (Bazzoun · Hink · Birke 2026 Chem. Eng. J.) | NMC811 : LPSCl : CNF : PTFE = 85 : 12.7 : 2 : 0.3 wt% · 누르기 전 ε BM 0.397 · RAM 0.41 → **400 MPa 2 min 뒤 BM 0.29 · RAM 0.18** (이론 밀도 ∼3.75 · ρ_SE 1.64) | 카드 §3-3 · p.7 · 그림 6 · 표 S1 | [인쇄] · 표 S1 평균 [카드 산술] · 그림 6 [판독] | 압력 한 점 · 뺀 뒤 (원판 밖으로 보임 [카드 해석]) · 건식 막 (CNF · PTFE) · 혼합만 바꿔 0.11 차 — 출발 배치를 숫자로 모름

## j — 카드가 스스로 적은 한계 (가압 · 탈압과 닿는 것)

- [j] 같은 카드 | 원문: 기공은 거시 공극만 · 질량 · 두께 손 측정이라 절대 기공에 작은 편차 가능 (p.4) · '실용 이온 퍼콜레이션 한계 가까이' 라 RAM 도 용량 감소 (p.11) | 카드 §3-3 · §3-6 | [인쇄] | 정량 정의 없음

## k — DEM 의 한계

말 없음 — Bazzoun · Hink · Birke (2026, Chem. Eng. J. 543, 178637) 는 DEM 을 쓰지 않았고 DEM 한계에 대해 말하지 않는다.  저자 앞선 DEM 연구의 결론만 옮긴다: *"effective ionic transport becomes increasingly sensitive to SE connectivity, porosity, and particle arrangement at high CAM loadings above 80 wt.% [33,35]"* (p.10).

## l — 소성 변형이 왜 어려운가

말 없음.

## m — 받아들일 통찰

- [m] 같은 카드 | **압밀 결과에 출발 배치 꼬리표** — 같은 조성 · 같은 400 MPa 에서 혼합만 바꿔 뺀 뒤 기공 0.29 ↔ 0.18 · σ_ion ×1.8 → 85 wt% 근처 압밀 DEM 을 이 논문과 견줄 때 두 값을 띠로 · 출발 배치 (무작위 · 부착 · 덩어리) 를 밝힌다 | 자리: 단계 5 · 후보 D0 | 근거 p.7 · 표 S1 · S2
- [m] 같은 카드 | **실험 앵커는 SI 원자료 평균으로** — 본문 RAM σ_ion 0.086 · BM σ_elec 2.69 가 SI 표 평균 (0.084 · 2.99) 과 다르다 · 보고 꼴: 원판 · 셀별 원자료 표 + 셈식 (표 S1–S3 · 식 1–4) 이 있어야 다시 셀 수 있다 | 자리: 단계 0 · 단계 7 | 근거 카드 §10-1 · 2
- [m] 같은 카드 | **같은 조성에서 σ_ion ↑ · σ_elec ↓** (조밀화 · SE 가 틈을 채움 → CNF 다리 끊김이라는 저자 해석) — 우리 수송 계산에서 두 채널을 같이 보고해야 한다는 실측 한 쌍 | 자리: 흐름 밖: 접촉망 수송 (σ_e · σ_ion 삼중항) | 근거 p.7–8 · 그림 7

## n — 논문 에이전트 후보

- [n] Y.-J. Kim, R. Rajagopal, S. Kang, K.-S. Ryu, Novel dry deposition of LiNbO3 or Li2ZrO3 on LiNi0.6Co0.2Mn0.2O2 for high performance all-solid-state lithium batteries, Chem. Eng. J. 386 (2020) 123975 | 배터리 쪽 유일한 RAM 코팅 선례 (혼합 축 · 이 논문 p.2 의 기둥) — 가속 · 시간 · 섬 꼴 코팅 조건 | papers/ 에 kim2020 · 'Novel dry deposition' · '123975' 없음 (2026-12-21)
- [n] E. Hayakawa, H. Nakamura, S. Ohsaki, S. Watano, Characterization of solid-electrolyte/active-material composite particles with different surface morphologies for all-solid-state batteries, Adv. Powder Technol. 33 (3) (2022) 103470 | '연속 코팅은 전자 퍼콜레이션을 막는다' 의 원전 (그림 1e · §3.5) — 피복 형태 ↔ σ_e · σ_ion | papers/ 에 그 제목 카드 없음 (같은 저자 103705 · 232379 는 있음)
- [n] M.J. Kim, J.S. Park, J.W. Lee, J. Kim, J. Kim, S.E. Wang, S. Lee, Y.C. Kang, U. Paik, D.S. Jung, T. Song, Half-covered "glitter-cake" am@se composite: A novel electrode design for high energy density all-solid-state batteries, Nano-Micro Lett. 17 (2025) 119 | '반만 덮은' 코팅의 피복 분율 숫자 후보 (이 논문의 '띄엄띄엄' 은 정성뿐) | papers/ 에 'glitter' 제목 카드 없음 (lee2026_lpscl_coating_thickness_ncm811 이 언급만)
- [n] S.C. Han, M. Ali, Y.J. Kim, J.-H. Park, Y.-J. Lee, J.-W. Park, H. Park, G. Park, E. Lee, B.G. Kim, Y.-C. Ha, Unraveling electrochemo-mechanical aspects of core–shell composite cathode for sulfide based all-solid-state batteries, J. Mater. Chem. A 12 (37) (2024) 24896–24905 | 코어–셸 복합 양극의 역학 (R7 · 단계 5) | papers/ 에 '24896' · 그 제목 카드 없음
- [n] M. Yamamoto, M. Takahashi, Y. Terauchi, Y. Kobayashi, S. Ikeda, A. Sakuda, Fabrication of composite positive electrode sheet with high active material content and effect of fabrication pressure for all-solid-state battery, J. Ceram. Soc. Jpn. 125 (5) (2017) 391–395 | 고 AM 시트의 성형압 계열 (단계 5 · i) | papers/ 에 yamamoto2017 카드 없음 (다른 카드가 언급만)

## 카드 문제

- 원문 문제 (카드 §10): RAM σ_ion,eff 본문 0.086 · ±0.009 ↔ 표 S2 평균 0.0838 (SD 0.019) → +83 % 가 SI 로는 +77 % · BM σ_elec,eff 본문 2.69 ↔ 표 S3 평균 2.99 · 그림 S2b 전류로는 표 S3 의 BM R (특히 5.09 Ω) 이 안 나옴 · 순수 SE σ 0.96 의 셈 재현 안 됨 (그림 2c R ≈143 Ω [판독] 이면 200 mg 펠릿 밀도 2.36 > ρ_SE 1.64) · RAM 누르기 전 밀도 본문 2.21 ↔ 그림 6 ≈2.24 · 피복 · 퍼콜레이션 수치 0 · 단면 '손상 없음' ↔ 그림 5 의 금 · p.7 DEM 문장 인용 번호 없음 · 형태 조절 근거 ref [46] = 합금 논문 · 통계 n = 3 (Welch p ≈0.06 [카드 산술]) · RAM 전극 ≈17 % 얇음
- 다른 카드와의 어긋남: 없음 (`bazzoun2026_dem_fem_rnm_ionic` 의 재료 · 진밀도 · 영률 · SE 입경 · 측정법이 이 논문과 맞는다 · σ_SE 1.02 ↔ 0.96 은 다른 측정)
