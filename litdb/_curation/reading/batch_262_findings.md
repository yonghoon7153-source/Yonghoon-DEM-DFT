# batch 262 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-21 · 후보 표 N-211)

대상: `kong2027_phase_field_multi_mechanism_chemomech_damage_nmc811_lpscl_cathode_viscoplastic_interface` · N-211 (후보 표 밖 · 1저자 12-21 업로드 K3 · DFT / DEM 나눠 쓰기 · SI 누락 보고 요청) · 본문 17 쪽 (부록 A · B · C 본문 안 · 보충 자료 없음)
서지: Detao Kong, Xiao Hu, Hongjiu Hu, *Phase-field analysis of multi-mechanism chemo-mechanical damage in dry-processed sulfide solid-state battery cathodes*, *J. Energy Storage* 188 (2027) 126287 · DOI 10.1016/j.est.2026.126287

2D 평면 변형 연속체 FEM (COMSOL · AT-2 phase-field + SE 점소성 + 이진 접촉 표시 BV) + 180° 박리 3 개 — DFT 0 · DEM 0 · MPM 0 · 검증 실험 0.

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음 (SE 막 = LPSCl : PTFE 97 : 3 열간 압연 · 두께 · 밀도 · 기공 측정 0).

## b — 탈압 때 되돌아오는 양과 측정법

이 배치에 없음 (적층압 10 MPa 일정 · 출발 무응력 · 탈압 계산 · 측정 0).

## c — 항복·경도·크리프와 환산

- [c] `kong2027_phase_field_multi_mechanism_chemomech_damage_nmc811_lpscl_cathode_viscoplastic_interface` | LPSCl 매트릭스 σ_y0 = σ_ref **670 MPa** · A_vp 6 × 10⁻⁴ s⁻¹ · n 20 (Chaboche 꼴 과응력 · 경화 없음) — Table 2 는 Vadhva 2023 [34] 값으로, 본문은 *"one-third of the measured hardness"* 로 적어 출처가 두 말 (경도 ≈2.0 GPa 누구 측정인지 없음) | p.2 Table 2 · p.4 · 카드 §3-2 · §10-⑤ | [인쇄] | 우리 MPM σ_y 0.30 GPa 대조 표에 넣지 않음 (Tabor ⅓ 근사 · 황화물 미검증)
- [c] 같은 카드 | 과응력 법칙으로 셈하면 10⁻⁵ · 10⁻⁶ s⁻¹ 에 σ_vm ≈1.22 · 1.16 GPa 가 필요 — AT-2 SE 인장 강도 ≈0.43 GPa 보다 먼저 깨지므로 점소성은 사실상 안 흐른다 · 원문은 소성 변형률 장을 보이지 않는다 | 식 (15) · Table 2 · 카드 §3-14 ③ | [카드 산술] | 점소성 도입 시 '어느 응력에서 몇 s⁻¹' 를 결과 전에

## d — 단단한 입자와 무른 입자의 하중 분담·재밍

이 배치에 없음 (NMC 원 26 개 고정 · 입자끼리 접점 · 재배열 없음 · 작은 변형).

## e — 큰 변형에서 점접촉 법칙이 깨지는 범위와 대안

이 배치에 없음 (점접촉 법칙 · 큰 변형 없음).  곁가지: 하이브리드 분리 (식 12 ↔ 13) 가 깨진 띠의 압축 강성까지 깎아 10 MPa 아래 겹침 가능 · 접촉 · 겹침 검사 언급 없음 [카드 해석 · §10-⑪].

## f — MPM 접촉·강체 결합·해상도

- [f] `kong2027_phase_field_multi_mechanism_chemomech_damage_nmc811_lpscl_cathode_viscoplastic_interface` | phase-field 해상도: 계면 최대 변 0.05 µm · 몸체 0.15 µm (h/l_c 1.5) · 303 432 → 401 024 삼각형에서 방전 균열 +11.63 µm · 전압 −14.93 mV · 용량 −1.34 %p — 격자는 대체로 수렴, l_c 0.10 → 0.15 µm 는 용량 +7.12 %p (비수렴) | p.6 · p.14 Table A1 · 카드 §3-3 · §3-11 | [인쇄] · [카드 산술] | MPM 계산 0 — 해상도 보고 꼴만 참고

## g — 2D → 3D 경고·증거

- [g] `kong2027_phase_field_multi_mechanism_chemomech_damage_nmc811_lpscl_cathode_viscoplastic_interface` | **말 없음** — 2D 평면 변형 · 면 밖 화학 변형 0 (*"The two-dimensional constitutive law prescribes equal in-plane chemical strains and zero out-of-plane chemical strain."* p.4) · 2D 이유 · 인공물 · 3D 전망 서술 0 | p.4 · p.6 · 카드 §4-4 (iii) | [인쇄] | 같은 계열 taghikhani2025 의 '2D 가 균열 효과를 부풀린다' 문장을 대신 쓴다

## h — DEM → FE · MPM 넘김 선례

이 배치에 없음 (단면 = 손으로 그린 이상 RVE · *"not a geometrically resolved reconstruction of the experimental electrode"* p.6).

## i — 복합양극의 압력별 기공

이 배치에 없음 (공극 9.73 % 면적 한 값 · 고정 구멍 · 압력 변수 0).

## j — 카드가 적은 '아직 못 함·한계' 중 가압·탈압과 닿는 것

- [j] `kong2027_phase_field_multi_mechanism_chemomech_damage_nmc811_lpscl_cathode_viscoplastic_interface` | *"Using an initially intact microstructure with no prescribed manufacturing residual stress … Residual stresses or flaws introduced by calendering and stacking could alter crack initiation and subsequent contact loss"* — 성형 잔류 응력 · 결함이 빈 입력 (taghikhani2025 에 이은 두 번째 사례) · 부록 C 초기 결함 4 µm 하나 = 1C 용량 −0.85 %p | p.6 · p.16 · 카드 §3-4 · §3-13 | [인쇄] | 단계 6 산출물 목록 (잔류 응력장 · 계면 상태 · 초기 결함)
- [j] 같은 카드 | 적층압 10 MPa 한 값 · 압력을 바꾼 계산 0 · 깨진 띠가 압축 강성을 잃고 재접촉 규칙이 없어 압력이 갈라진 계면을 다시 닫을 길이 없다 | p.6 · 식 (12) · 카드 §7-3 | [인쇄] · [카드 해석] | liu2023 '2 MPa 문턱' 과 같은 눈금 금지

## k — DEM의 한계

- [k] `kong2027_phase_field_multi_mechanism_chemomech_damage_nmc811_lpscl_cathode_viscoplastic_interface` (Kong, Hu, Hu, 2027, *J. Energy Storage*) | **말 없음** (DEM · discrete 0 회 · 선행 비판은 연속체 모델 범위 · Table 1) | — | [인쇄] | —

## l — 소성변형이 왜 어려운가

- [l] `kong2027_phase_field_multi_mechanism_chemomech_damage_nmc811_lpscl_cathode_viscoplastic_interface` (Kong, Hu, Hu, 2027, *J. Energy Storage*) | **이유 서술 없음** — 우회 = SE 작은 변형 점소성 (경화 없음 · 손상이 항복을 g(d) 로 깎음 · 이력에 소성 일 근사 식 30) · 맞춘 값 0 · 소성 크기 보고 0 | p.4 · p.5 · 카드 §4-4 (ii) | [인쇄] | —

## m — 받아들일 통찰

- [m] `kong2027_phase_field_multi_mechanism_chemomech_damage_nmc811_lpscl_cathode_viscoplastic_interface` | **G_c 는 그것을 낸 E 와 짝으로 옮긴다** — SE G_c 6.15 J m⁻² (song2025 다공 펠릿 · E 4.7 GPa · K_Ic 0.17) 를 E 29 GPa 모델에 넣으면 K_Ic 0.42 (2.5 배) · 거꾸로 K 0.17 · E 29 면 G_c 1.0 | Table 2 · ref [35] · 카드 §3-14 ② · §9-2 | [카드 산술] · [다른 카드] | 접촉 원장 · 결합 법칙 입력 표에 'G_c 를 낸 E' 칸
- [m] 같은 카드 | 접촉 손실의 효과를 **on/off 쌍 계산** 으로 분리 (같은 역학 · 손상 · 반응 면적만 다름) → 2C 용량 −11.06 %p · 남은 면적 전류 밀도 × 1/(1 − f_L) · 활성화 몫은 분극 증가의 ≈30 % | p.13–14 · 그림 16 · 카드 §3-10 · §8 | [인쇄] · [판독] · [카드 산술] | 접촉 원장 결과에 '떨어진 접촉을 반응에서 뺀 판 / 안 뺀 판' 두 줄
- [m] 같은 카드 | 사이클 계면 균열의 57–67 % 가 CV 유지 중 — CC/CV 를 나눠 보고 · 속도 비교가 CC/CV 를 섞는 함정 (CV 진입 SOC 0.85 · 0.76 · 0.69) | p.11 · 그림 11 · 카드 §3-8 · §10-⑨ | [인쇄] · [판독] | 사이클 ΔV 입력은 CV 끝 상태를 따로
- [m] 같은 카드 | '건식' 은 공정 이름 — PTFE 섬유화 열간 압연 (이 논문) ↔ HEBM (nadernia2026) 을 같은 칸에 묶지 않는다 | p.15 · 카드 §7-3 · §9-4 | [인쇄] | —

## n — 논문 에이전트 후보

- [n] P. Vadhva, A.M. Boyce, A. Patel, P.R. Shearing, G. Offer, A.J.E. Rettie, "Silicon-based solid-state batteries: electrochemistry and mechanics to guide design and operation," ACS Appl. Mater. Interfaces 15 (2023) 42470–42480 | 이 논문 SE 점소성 · E 값 전부의 출처 (c · l) | 참고 34 · 카드 §13 | 카드 없음
- [n] J. Han, R. Ghosh, F. Lin, K. Zhao, "Microstructure informed mechanical properties and chemomechanical degradation of battery cathode particles," Exp. Mech. (2025) | NMC811 2 차 입자 G_c 0.50 원전 (c) | 참고 33 · 카드 §13 | 카드 없음
- [n] T. Zhang, J. Chen, X. Yao, "Resist interface delamination and electrolyte cracking in cathodes of solid-state batteries by compliant electrolytes," Eng. Fract. Mech. 315 (2025) 110821 | 단일 입자 phase-field 계면 박리 (e · j) | 참고 21 · 카드 §13 | 카드 없음
- [n] D. Bistri, C.V. Di Leo, "Modeling of chemo-mechanical multi-particle interactions in composite electrodes for liquid and solid-state Li-ion batteries," J. Electrochem. Soc. 168 (2021) 030515 | 다입자 결합 영역 박리 (d · e) | 참고 24 · 카드 §13 | 카드 없음

## 카드 문제

- 다른 카드와 어긋남: 없음 (taghikhani2025 · hu2027 · nadernia2026 · liu2023 · moradi2025 · song2025_porous · koerver2018 · lee2025_heckel 대조 · 남의 카드 안 고침 · Nadernia 와 '건식' 뜻이 다르다는 것만 적음).
- 원문 쪽 문제 19 건은 카드 §10 (그림 6(b) = 7(b) 중복 · 교신 전자우편 뒤바뀜 · σ_y0 출처 두 말 · D_p 인용 [31] LMFP 논문 · κ_SE 0.7 S/m ↔ Taghikhani 0.7 mS/cm · SE G_c–E 짝 · 점소성 효과 안 보임 · 하이브리드 꼴 압축 강성 손실 · l_c 비수렴 · 검증 실험 0 · 박리 = 층 박리로 보임 · 반올림 261 % · 43.0 % 등).
- SI 누락 없음 (원문이 보충 자료를 말하지 않음 · 부록 A–C 본문 안).  재현 입력 부재: i₀(c) · U(c) · 분리막 / 집전체 층 E · ν · 전위 경계 · 단일 입자 시험 압력 · 시간 간격 · 박리 산포 → 저자 문의 또는 ref [34] Vadhva 2023 · ref [38].
