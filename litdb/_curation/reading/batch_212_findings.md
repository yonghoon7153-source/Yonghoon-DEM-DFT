# batch 212 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-18 · 후보 표 N-173)

대상: `guan2026_lips_ternary_dpgen_calypso_csp_superionic` · N-173 (후보 표 밖 · 1저자 12-18 직접 업로드 · 요청 *"dft, dem 잘 분류해서"* · *"sup 누락이면 알려줘"*) · 본문 12 쪽 (Fig. 1–5 · Table 1 · 식 1) + SI 12 쪽 (Fig. S1–S7 · 'Figure S4' 둘 · Table S1–S4 · 식 1)
서지: Chaohong Guan, Yucheng Fu, Zhan Yu, Renyu Cai, Hong Zhu, Xiaoqin Zeng, *Unlocking a ternary sulfide superionic conductor with liquid-like dynamics via machine learning interatomic potential enabled structure search and phase diagram construction*, Chem. Sci. (Edge Article, 2026-12-10) · DOI 10.1039/d6sc07094a

분류 한 줄: DFT + MLIP-CSP + AIMD (SE · DFT 축) · 실험 · DEM · MPM · FEM 없음 · 압력 · 기공 · 입자 0 건 · 기계 쪽은 단결정 0 K 탄성 (E · B/G) 과 *"소성이 좋다"* 는 해석 문장뿐 ⇒ DEM 질문 a–l 은 c · l 에 한 줄씩 말고는 비거나 '말 없음'.

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음

## b — 탈압 때 되돌아오는 양과 측정법

이 배치에 없음

## c — 항복·경도·크리프와 환산

- [c] `guan2026_lips_ternary_dpgen_calypso_csp_superionic` | 항복 · 경도 · 크리프 값 0 건. 있는 것은 가상 상의 단결정 탄성뿐 — E Li7P1S6 84.4 · Li16P2S5 65.4 · Li5P1S4 42.4 GPa · B/G 0.79–2.61 · 기준 Li7P3S11 21.9 · Li3PS4 29.5 GPa (ref 30 Deng 2016) | 카드 §3-5 · 원문 p.7–8 · Table 1 | 원문 값 · G · B · ν 는 [카드 산술] | 탄성 계산법 미기재 · 일축 항복과 견줄 환산 없음 · Pugh 비 (탄성 비) 를 소성 지표로 썼다 (카드 §10-6)

## d — 단단한 입자와 무른 입자의 하중 분담·재밍

이 배치에 없음

## e — 큰 변형에서 점접촉 법칙이 깨지는 범위와 대안

이 배치에 없음

## f — MPM 접촉·강체 결합·해상도

이 배치에 없음

## g — 2D→3D 전이

이 배치에 없음

## h — DEM에서 FE·MPM으로 넘긴 선례

이 배치에 없음

## i — 복합 양극의 압력별 기공

이 배치에 없음

## j — 가압·탈압 계산과 닿는 저자 명시 한계

이 배치에 없음 — 압력 · 변형 조건이 원문 전수에 없다 (AIMD 는 NVT). 저자가 적은 한계 문장도 없다.

## k — DEM의 한계를 직접 말했는가

말 없음 — Guan et al., *Chem. Sci.* (2026) DOI 10.1039/d6sc07094a · DEM 을 쓰지도 언급하지도 않는다.

## l — 입자 소성·큰 변형을 계산하기 어려운 이유와 우회

- [l] `guan2026_lips_ternary_dpgen_calypso_csp_superionic` | 소성을 계산하지 않고 Pugh 비 B/G > 1.75 를 *"excellent plastic deformability"* 로 읽었다 (우회가 아니라 대리 지표 · 맞춘 값 0 · 검증 0). 'majority exceed 1.75' 라 했지만 B/G 있는 10 상 중 5 상만 넘는다 | 카드 §10-6 · 원문 p.8 (`txt_p8_pugh_plastic_claim.png`) | 원문 문장 · 셈은 [카드 산술] | 단결정 탄성 비 · 입자 · 접촉 · 항복 없음 · 문턱 출처 ref 32 는 BiFeO3 탄성 논문

## m — 받아들일 통찰

- [m] `guan2026_lips_ternary_dpgen_calypso_csp_superionic` | **결과 전 대조 항목 (문헌 탄성값):** 문헌의 E · B/G 를 우리 DEM · MPM 입력 옆에 놓기 전에 계산법 (변형 크기 · 이온 이완 · 함수) 이 적혀 있는지 본다. 이 논문의 새 상 E 는 같은 계열 기준값의 2–4 배인데 방법이 없다 | 카드 §3-5 · §11 | 방법 쪽 경고 | 값은 옮기지 않는다
- [m] `guan2026_lips_ternary_dpgen_calypso_csp_superionic` | **흐름 밖: CSP 결과는 원자가 셈으로 먼저 거른다:** 원자가 균형 제약 없이 훑은 결과라 최종 12 상에 P3+ · P4+ · P6+ · Li3P+Li2S 혼합 (Li16P2S5 → 전위창 0–0.94 V 가 당연) 이 섞였다 | 카드 §3-1 · §8 ① | [카드 산술] | 우리 cascade · 도핑 카드의 '새 상' 서술 앞 한 줄
- [m] `guan2026_lips_ternary_dpgen_calypso_csp_superionic` | **흐름 밖: 선별 MD 관측창:** 900 K · 40 ps '동역학 안정' 판정은 기대 사건 1 ≈ 0.47 eV · 95 % 검출 ≈ 0.38 eV (n = 1 가정) · Ea 0.44 eV 상은 그 창에서 Li 하나당 ≈1.4 번 뛴다 | 카드 §3-1 · §3-2 | [카드 산술 · ν0 10¹³ s⁻¹ 가정] | 우리 홉 수 검산 · 관측창 규율의 문헌 대조 사례
- [m] `guan2026_lips_ternary_dpgen_calypso_csp_superionic` | **흐름 밖: 외삽 σRT 의 폭:** Ea ±27 meV 를 ≈770 K 에서 300 K 로 외삽하면 σRT ≈×1.9 흔들린다 — 표의 σRT 셋째 자리 (31.8 · 26.0) 는 의미가 없다 | 카드 §3-1 | [카드 산술] | 우리 결정계 멀티시드 규율과 같은 방향

## n — 참고문헌 중 원문 확인 후보

- [n] J. Ding, M. K. Gupta, C. Rosenbach, H.-M. Lin, N. C. Osti, D. L. Abernathy, W. G. Zeier, O. Delaire, Liquid-like dynamics in a solid-state lithium electrolyte, Nat. Phys. 21 (2025) 118–125 (서지 일부만 · DOI 카드에 없음) | m: 카드 §3-6 · §13. 이 논문의 '액체 같은 동역학 · 선형 VDOS' 해석의 근거 (본문 'Olivier's study') — 계와 측정이 무엇인지 원문으로 확인 | litdb: `ls papers | grep -i ding` 0 · "Liquid-like dynamics" 는 boger2023 · wang2025 카드 본문에만 언급 · 카드 없음
- [n] Ö. U. Kudu, T. Famprikis, S. Creţu, B. Porcheron, E. Salager, A. Demortière, M. Courty, V. Viallet, T. Le Mercier, B. Fleutot, M.-D. Braida, C. Masquelier, Overlooked structural details in ball-milled Li3PS4: variety in thiophosphate building blocks and correlation to ion transport, Energy Storage Mater. (2022) (서지 일부만) | m: 카드 §10-5. 기준 Li3PS4 Ea 0.38 eV 의 출처 (실험) | litdb: `ls papers | grep -i kudu` 0 · 카드 없음
- [n] A. Maevskiy, A. Carvalho, E. Sataev, V. Turchyna, K. Noori, A. Rodin, A. H. Castro Neto, A. Ustyuzhanin, Predicting ionic conductivity in solids from the machine-learned potential energy landscape, Phys. Rev. Res. 7 (2025) 023167 | m: 카드 §10-5. 기준 Li7P3S11 Ea 0.25 eV 의 출처 (ML 논문) | litdb: `ls papers | grep -i maev` 0 · 카드 없음
- [n] X. He, Y. Zhu, Y. Mo, Origin of fast ion diffusion in super-ionic conductors, Nat. Commun. 8 (2017) 15893 | m: 카드 §3-6 · §8 ③. 정적 서술자 · 협동 이동 해석의 기준 문헌 | litdb: `ls papers | grep -i "^he2017"` 0 · '15893' 은 li2026 리뷰 카드 본문에만 · 카드 없음

## 카드 문제

- 원문 문제 (카드 §10 에 10 건): '1 mS/cm 넘음' ↔ Table 1 넷 아래 · '128 개가 껍질 위' ↔ 81 준안정 · Table S3 131 줄 · 121–131 줄 σ900K 복사 · 최종 12 상 중 6 개 Table S3 에 없음 · Table S1/S2 셈 ↔ 본문 문장 · 기준 Ea 출처 혼합 · Pugh 'majority' 5/10 · Monroe–Newman 을 E 로 · 띠틈 두 벌 (Table S4 ↔ Table 1) · AIMD 길이 셋 · SI 그림 번호 넷 어긋남 · DP 모형 · 자료 미공개.
- SI 누락: 없음 — SI 12 쪽이 본문 Data availability 설명과 맞는다. 저자가 처음부터 안 낸 것 (DP 모형 · DFT 자료 · CIF · 탄성 · HSE 설정) 은 사용자가 구할 파일이 아니다.
- 크롭: 43 장 (도구 21 + 손 22 (문단 20 · 식 2) · 다시 자른 것 7: 표 다섯 tab_1 · tab_S1–S4 + 그림 둘 fig_S2 · fig_S6) — 도구가 표를 쪽 전체로 잡아 손으로 다시 잘랐다.
- 12-18 카드 고침: 손 크롭 22 장을 다시 열어 8 장을 다시 잘랐다 (txt_p5_lattice_ehull_check · txt_p6_128_aimd900_22 · eq_01 · txt_p6_esw · txt_p8_modulus · txt_p8_sigma · txt_p9_static · txt_p10_ai). SI Fig. S4 의 Ea ± · 온도 범위 · Fig. 4b 막대 라벨은 그림 래스터 → 카드에서 [판독] 으로 표시 · E_rea −350 은 본문 글이라 [인쇄] 로 고침 · Fig. 5c 의 빠진 점은 0.44 eV (Li₁₆P₂S₅) [판독].
- 커밋 꼬리: 시작 줄 커밋 (15d9038fc) 의 Co-Authored-By 에 모델 이름이 들어갔다 (프로토콜 §7 위반 · 이미 push 되어 고치지 않는다 · 이 편 다음 커밋부터 뺀다).
