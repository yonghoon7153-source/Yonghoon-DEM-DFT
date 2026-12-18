# batch 208 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-18 · 후보 표 N-169)

대상: `li2026_chemomech_challenges_ssb_atomistic_to_macroscopic_review` · N-169 (후보 표 밖 · 1저자 12-18 직접 업로드 · 요청 *"dft, dem 잘 분류해서 써줭"*) · 본문 36 쪽 + 참고문헌 6 쪽 · SI 없음 (언급도 없음).
서지: Huamei Li, Shenhao Wang, Yuyao Tang, Shou-Hang Bo, Yifan Wu, *Chemo-mechanical challenges in solid-state batteries: from atomistic origins to macroscopic failure*, *Mater. Chem. Front.* (2026, advance article · 권 · 쪽 [미확인]). DOI `10.1039/d6qm00813e`.

리뷰다 — 자체 실험 · 계산 · 새 데이터 0 (p.37 *"no new data were generated or analysed"*).  아래 항목은 전부 리뷰의 정성 서술이다.

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음

## b — 탈압 때 되돌아오는 양과 측정법

- [b] `li2026_chemomech_challenges_ssb_atomistic_to_macroscopic_review` | 접촉 손실은 *"may be partially reversible under pressure"* — 압력 조절 임피던스 (operando 또는 간헐) 로 기계적 접촉 손실과 화학적 계면상 성장을 가르자고 제안 | p.31 (§3.4) | [인쇄] | 되돌아오는 양 · 기공 숫자 없음

## c — 항복·경도·크리프와 환산

- [c] `li2026_chemomech_challenges_ssb_atomistic_to_macroscopic_review` | 항복 판정 σ_eq ≥ σ_y (식 10 · 15) · 멱법칙 크리프 ε̇ = Aσⁿexp(−Q/RT) (식 16) · Maxwell 이완 · De = τ/t_cycle (식 13 · 14) — 정의만 · 경도는 '돌기 규모 손상' 지표로만 언급 | p.13–15 (§2.2) | [인쇄] | 환산식 · 값 없음 · 식 13 의 인용 (ref 93 Monroe 2005) 은 어긋남

## d — 단단한 입자와 무른 입자의 하중 분담·재밍

- [d] `li2026_chemomech_challenges_ssb_atomistic_to_macroscopic_review` | *"Local asperities bear disproportionately high load, while poorly contacted regions carry little mechanical or electrochemical current."* · 복합양극의 압력은 이산 입자 접촉으로 전달 | p.21 · p.34 | [인쇄] | 경 · 연 입자 구분 · 분담 비 없음

## e — 큰 변형에서 점접촉 법칙이 깨지는 범위와 대안

이 배치에 없음

## f — MPM 접촉·강체 결합·해상도

이 배치에 없음

## g — 2D→3D 전이

이 배치에 없음 (Fig. 11 · §5 에 *"3D contact mapping"* 필요성 한 줄 — 방법 없음)

## h — DEM에서 FE·MPM으로 넘긴 선례

이 배치에 없음 (Fig. 9(f) 캡션 *"Phase-field or finite-element simulation"* 은 Li 금속 쪽 남의 모사 그림)

## i — 복합 양극의 압력별 기공

- [i] `li2026_chemomech_challenges_ssb_atomistic_to_macroscopic_review` | 과도한 압력은 복합양극에서 *"particle rearrangement, local densification, active-material cracking, or collapse of transport pathways"* (refs 22 · 83) · 같은 공칭 압력에서도 패킹 · 거칠기 · 기공 · 공정 이력 · 지그 컴플라이언스에 따라 접촉 상태가 다르다 | p.10 (Fig. 5b = p.11) · p.34 (§4.3) | [인쇄] | 압력별 기공 값 없음

## j — 가압·탈압 계산과 닿는 저자 명시 한계

- [j] `li2026_chemomech_challenges_ssb_atomistic_to_macroscopic_review` | 보고된 압력 값은 지그 강성 · 압력 이완 · 접촉 면적 · 열팽창이 달라 바로 비교할 수 없다 · 초기 압력 · 사이클 중 변화 · 지그 종류 · 스프링 상수/컴플라이언스 · 정하중/정변위/준정압 구분을 보고하자 | p.31 (§3.4) | [인쇄] | 실험 보고 규약 — 계산 한계는 아님

## k — DEM의 한계를 직접 말했는가

이 배치에 없음 (DEM 언급 0)

## l — 입자 소성·큰 변형을 계산하기 어려운 이유와 우회

이 배치에 없음

## m — 받아들일 통찰

- [m] `li2026_chemomech_challenges_ssb_atomistic_to_macroscopic_review` | **단계 5 · 6:** 압력은 *"spatiotemporal boundary condition … not … a fixed scalar input"* · 냉간 가압 · 캘린더링 · 적층 · 열간 가압이 다른 접촉망과 잔류응력을 남긴다 — 공정 이력별 DEM 비교의 정성 근거 | p.34 | [인쇄] | 정량 없음
- [m] `li2026_chemomech_challenges_ssb_atomistic_to_macroscopic_review` | **단계 7:** Table 1 이 contact (박리 · 공극) 와 constriction (실접촉 면적 감소) 와 composite cathode disconnection (바인더 크리프 · 입자 재배열 · SE 파괴 → 활물질 고립) 을 다른 줄로 둔다 — DEM 접촉 수 · 접촉 면적 · 고립 입자 출력을 대응시킬 어휘 | p.24 | [인쇄] | 저항 값 없음
- [m] `li2026_chemomech_challenges_ssb_atomistic_to_macroscopic_review` | **단계 0:** 복합양극 손상 지표 (균열 분율 · 두께 변화 · 기공 변화 · 굴곡도 변화 · 퍼콜레이션 손실) 와 로딩 · SE 분율 · 기공 · 초기 밀도 동시 보고 | p.31 | [인쇄] | —

## n — 참고문헌 중 원문 확인 후보

- [n] Q. Li, et al., The critical importance of stack pressure in batteries, *Nat. Energy*, 2025, 10, 1064–1073 (ref 9) — 적층압 창.
- [n] Z. Wu, et al., Fabrication pressures and stack pressures in solid-state battery, *eScience*, 2024, 4, 100247 (ref 22) — 제조압 ↔ 적층압.
- [n] K. Taghikhani, et al., Electro-chemo-mechanical finite-element model of single-crystal and polycrystalline NMC cathode particles embedded in an argyrodite solid electrolyte, *Electrochim. Acta*, 2023, 460, 142585 (ref 28) — argyrodite 속 NMC FEM.
- [n] D. Bistri, et al., Modeling the chemo-mechanical behavior of all-solid-state batteries: a review, *Meccanica*, 2021, 56, 1523–1554 (ref 39).
- [n] T. Sun, et al., Electrode strain dynamics in layered intercalation battery cathodes, *Science*, 2025, 390, 1272–1277 (ref 133) — 'dynamic granular networks' 문장의 실제 출처로 보임 [추정].

## 카드 문제

- 식 9 → ref 92 (Griffith 1921) · 식 11 · 13 → ref 93 (Monroe 2005) — 그 식들의 출처가 아니다 [우리 대조].
- 식 9 본문 (1 − ν) ↔ Fig. 6 E/(1 − ν²) [판독].
- Fig. 10 캡션 ↔ 그림 패널이 (e) 부터 어긋나고, 인용 번호가 (g) 부터 하나씩 밀렸다 ((g) 131 Nie 2018 → 실제 그림 Shi 2020 = 132 · 공극 값으로 확인) · 본문 p.28 광학 흐름 인용 132 도 같은 밀림 [판독 · 우리 대조].
- 권 · 쪽 [미확인] (advance article).

## 보강 (2026-12-18 · 내부 검수 뒤) — 더한 근거

- [i] `li2026_chemomech_challenges_ssb_atomistic_to_macroscopic_review` | *"High electrode density improves initial contact and energy density, but excessive densification may remove deformation-accommodation space … excessive porosity may reduce stress but interrupt ionic and electronic percolation."* — 치밀화 대 기공 맞바꿈 | p.32 (§4.1) · 크롭 `txt_p32_densification_vs_porosity_tradeoff` | [인쇄] | 기공 값 없음
- [i] `li2026_chemomech_challenges_ssb_atomistic_to_macroscopic_review` | *"optimizing pressure distribution is as important as optimizing its magnitude"* | p.28 · 크롭 `txt_p28_pressure_distribution_vs_magnitude` | [인쇄] | —
- [b] `li2026_chemomech_challenges_ssb_atomistic_to_macroscopic_review` | 적층압 = *"time-dependent boundary condition"* · 정변위에서 점탄 · 소성 변형이 압력 감쇠를 낸다 | p.15 · 크롭 `txt_p15_stack_pressure_time_dependent_bc` | [인쇄] | 감쇠 양 없음
- [c] `li2026_chemomech_challenges_ssb_atomistic_to_macroscopic_review` | *"hardness should not be treated as a proxy for fracture resistance"* | p.13 · 크롭 `txt_p13_hardness_not_fracture_proxy` | [인쇄] | 환산 없음
- [m] `li2026_chemomech_challenges_ssb_atomistic_to_macroscopic_review` | **단계 1–3:** *"Multiscale models can help connect observations, but their assumptions, parameter uncertainty, and validation range should be stated explicitly."* — 방법 절 서술 기준 | p.37 · 크롭 `txt_p37_multiscale_models_state_assumptions` | [인쇄] | —
- [m] `li2026_chemomech_challenges_ssb_atomistic_to_macroscopic_review` | Fig. 9(g) 압력별 Li 접촉 면적 44 / 71 / 97 / 98 % (2 / 5 / 10 / 20 MPa) — 접촉 면적 포화 모양의 정성 예 | p.27 · 그림 확대 | [판독 · ~6 px 글자] | Li/집전체 계면 · 원 논문 (ref 124 Park 2025) 미대조 · 우리 압밀과 숫자로 견주지 않음

카드 문제 (보강에서 더 찾은 것):
- 첫 카드가 Fig. 10 Shi 공극 패널 이름표를 '미사이클 · 첫 충전 · 50 사이클' 로 적었다 — 그림 글자는 사이클 전 · 10 사이클 뒤 · 50 사이클 뒤 ('첫 충전' 은 옆 SEM 패널).  카드에서 고침.
- Fig. 10 캡션 (h)–(k) 인용이 133 · 134 · 135 · 136 으로 하나씩 밀린 것으로 보임 [추정] · 캡션 (k) 파우치 연표는 그림 패널 없음 · 그림 (g) SEM 은 캡션 설명 없음 · 저작권 줄도 인용 논문과 안 맞음.
- 식 6 = 식 8 · 식 10 = 식 15 (글자까지 같음) · Fig. 6 패널 제목 중복 · Fig. 9(f) 저작권 줄 'Elsevier' (Wiley 저널).
- Fig. 8 · 9(i)(j) · 10(j)(k) 는 고체전지가 아닌 셀 그림.
- ref 169 (Na 산염화물) 가 β-Li₃N 에도 인용 · ref 173 (LFP 열 조절) 이 Raman 응력 지도 · TXM-XANES 에 인용.
