# batch 278 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-22 · N-214)

대상: `wei2026_litaocl4_competing_phase_compatibility_w_substitution_metastability` · N-214 (1저자 12-22 업로드 · 의도 메모 없음) · 본문 8 쪽 + SI 37 쪽 (그림 S1–S17 · 표 S1–S7)
서지: Yi-Wen Wei, Lin Chen, Wei-Zheng Zhu, Zhi-Pan Liu, Cheng Shang, *Competing-Phase Compatibility Governs Metastability and Ion Transport in LiTaOCl4-Type Solid Electrolytes*, *J. Phys. Chem. Lett.* (2026, ASAP · 권 · 쪽 미배정) · DOI 10.1021/acs.jpclett.6c03628

순수 원자 계산 논문 (전역 구조 탐색 + DFT hull + 신경망 퍼텐셜 MD) — 실험 0 · DEM 0 · MPM 0. 쪽 = PDF 쪽 (본문 인쇄 A–H · SI 인쇄 S(N−1)).

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음 (원자 계산 · 압력값 0).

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

이 배치에 없음 (TaOCl₃ 를 2D 층상 구조라 부르는 말은 있으나 입자 모형의 차원 이야기가 아니다 · p.3–4).

## h — DEM → FE · MPM 넘김 선례

이 배치에 없음

## i — 복합양극의 압력별 기공

이 배치에 없음

## j — 카드가 적은 '아직 못 함·한계' 중 가압·탈압과 닿는 것

이 배치에 없음 (가압 · 탈압과 닿는 한계 없음).

## k — DEM의 한계

- [k] `wei2026_litaocl4_competing_phase_compatibility_w_substitution_metastability` (Wei, Chen, Zhu, Liu, Shang, 2026, *J. Phys. Chem. Lett.*) | **말 없음** (DEM 을 쓰지도 인용하지도 않는다) | — | [인쇄] | —

## l — 소성변형이 왜 어려운가

- [l] `wei2026_litaocl4_competing_phase_compatibility_w_substitution_metastability` (Wei, Chen, Zhu, Liu, Shang, 2026, *J. Phys. Chem. Lett.*) | **말 없음** (입자 변형 계산 0) | — | [인쇄] | —

## m — 받아들일 통찰

- [m] `wei2026_litaocl4_competing_phase_compatibility_w_substitution_metastability` (Wei, Chen, Zhu, Liu, Shang, 2026, *J. Phys. Chem. Lett.*) | 원자당 E_hull 은 hull 위의 상 쪽으로 묽어지기만 해도 준다 — W 치환의 10.68 → 7.85 → 7.46 가운데 LiTaOCl₄ + WOCl₄ 혼합선보다 아래인 것은 25 % 의 0.79 meV/atom 뿐이고 50 % 는 1.02 위다 → 치환 · 도핑 표에 혼합선 열을 더한다 · 흐름 밖: DFT 치환 거르기 | Table S3-2 · 카드 §5-2 | [인쇄] · [카드 산술] | 0 K · PBE-D3 · 배열 하나 · 혼합 엔트로피를 넣으면 50 % 의 부호는 바뀔 수 있다
- [m] 같은 카드 | 같은 틀에서 Li 배열만 달라도 3.6–7.6 meV/atom 벌어지고, SSW 전역 탐색으로 찾은 구조는 앞선 LiVOF₄ 형 모형보다 8.6 낮다 (72 · 72 · 564 는 치환 거르기의 배열 수) → E_hull 에는 배열을 몇 개 봤는지를 같이 적는다 · 흐름 밖: 무질서 처리 | Fig. S2 · SI p.9–10 · p.35 · 카드 §3-1 · §4-5 | [인쇄] | Ta/W 자리 배열의 표본 수는 [미확인]
- [m] 같은 카드 | 검증 RMS 1.7 meV/atom 인 전용 MLIP 의 총에너지로 hull 을 다시 세면 DFT 로 0.39 차인 W 25 ↔ 50 % 순서가 뒤집힌다 → 수 meV/atom 판정은 DFT 로 한다 · 흐름 밖: MLIP 깔때기 | Table S4 · 카드 §5-1 | [인쇄] · [카드 산술] | 논문의 hull 자체는 DFT 다 · 이 계 하나의 실례
- [m] 같은 카드 | 저온 직접 MD 는 Li 수 · 시간 · MSD 끝값을 σ 옆에 같이 적는다 — 0.31 eV 고개는 300 K · 1.1 ns 에 Li 하나당 ≈ 0.07 번이라 W 75 % 의 0.66 mS/cm 는 크기를 못 믿는다 · 흐름 밖: MD 확산 판독 | p.4 · Fig. 4a · Fig. S4 · 카드 §5-4 · §5-5 | [인쇄] · [판독] · [카드 산술] | ν₀ 10¹³ s⁻¹ 가정 · W 계 300 K 궤적의 시간은 SI 다른 그림에서 미룬 것

## n — 논문 에이전트 후보

- [n] Jun, K.; Wei, G.; Yang, X.; Chen, Y.; Ceder, G. Matter 2025, 8 (4), 102001 | LiMXCl₄ 계 E_hull 19.4 meV/atom · 창 2.24–4.06 V 의 원전 · 후보 상 풀의 바탕 (m) | 참고 18 · 카드 §17 | 카드 없음
- [n] Tanaka, Y.; Ueno, K.; Mizuno, K.; Takeuchi, K.; Asano, T.; Sakai, A. Angew. Chem., Int. Ed. 2023, 62 (13), e202217581 | LiTaOCl₄ 실험 σ 7.8 → 12.4 mS/cm 의 원전 (m) | 참고 21 · 카드 §17 | 카드 없음
- [n] Zhao, F.; et al. Science 2025, 390 (6769), 199−204 | 결정 Li₃Ta₃O₄Cl₁₀ 13.7 mS/cm · AIMD 19.6 의 원전 (m) | 참고 33 · 카드 §17 | 카드 없음

## 카드 문제

- 원문 안의 어긋남 (카드 §11): MD 생산 100 ps (p.6) ↔ Fig. S3 · S4 · S13–S16 의 1.0–1.1 ns · Fig. 1 캡션 E_hull ↔ 색 막대 E_f · Fig. S5 라벨 TaO₃Cl ↔ 캡션 TaOCl₃ · 본문 방법 PBE ↔ SI 의 PBE-D3 · '7.5 meV/atom' 이 두 양 (W 25 % 의 고른 기준상 값 · W 50 % 의 E_hull) · 차례 그림이 실험 σ 12.4 와 계산 σ 15.5 를 나란히 놓음 · Table S7 의 LiWCl₅ · LiTa₄O₈ 이 후보 상 목록에 없음 · Table S4 TaCl₅ str1 · str2 원자 수 72 ↔ 총에너지는 48 원자 몫 [카드 산술].
- 다른 카드와 어긋난 곳: 없음 (대조한 것 = palmer2026_soft_oxyhalide_garnet · he2018 · kahle2020 의 해당 줄). palmer2026 의 볼밀 LiTaOCl₄ 7.8 mS/cm 는 이 논문이 옮긴 Tanaka 의 열처리 전 값과 같은 크기다.
