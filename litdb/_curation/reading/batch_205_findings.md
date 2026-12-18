# batch 205 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-18 · 후보 표 N-166)

대상: `ko2025_lgps_isovalent_cation_substitution_paddlewheel_mlmd` · N-166 (후보 표 밖 · 1저자 12-18 직접 업로드 · 요청 *"dft, dem 잘 분류해서"*) · 본문 저자 원고 표지 + 42 쪽 (그림 1–7) + SI 23 쪽 (그림 S1–S12 · 표 S1–S2 · 식 (1)–(12)).
서지: Hyeok Jin Ko, Min Ha Cho (공동 1저자), Hong-Kyu Kim, David O. Scanlon, Hee Jung Park, Yong-Seok Choi, *Li-ion transport kinetics of Li10GeP2S12 solid electrolyte and its response to isovalent cation substitutions: density functional theory and machine-learning-assisted molecular dynamics study*, *J. Alloys Compd.* 1027 (2025) 180614. DOI `10.1016/j.jallcom.2025.180614`.

분류 한 줄: DFT + MLIP-MD (SE · DFT 축) · 실험 · DEM · MPM · FEM 없음 · 압력 · 기공 · 입자 · 기계 물성 0 건 ⇒ DEM 질문 a–l 은 비거나 '말 없음'.

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음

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

## g — 2D→3D 전이

이 배치에 없음

## h — DEM에서 FE·MPM으로 넘긴 선례

이 배치에 없음

## i — 복합 양극의 압력별 기공

이 배치에 없음

## j — 가압·탈압 계산과 닿는 저자 명시 한계

이 배치에 없음 — 압력 · 변형 조건이 원문 전수에 없다 (MD 는 NVT · 격자는 300 K 평형에서 고정).

## k — DEM의 한계를 직접 말했는가

말 없음 — Ko et al., *J. Alloys Compd.* 1027 (2025) 180614 (DOI 10.1016/j.jallcom.2025.180614) · 이 논문은 DEM 을 쓰지도 언급하지도 않는다.

## l — 입자 소성·큰 변형을 계산하기 어려운 이유와 우회

말 없음 — Ko et al., *J. Alloys Compd.* 1027 (2025) 180614 · 입자 · 소성 · 큰 변형을 다루지 않는다.

## m — 받아들일 통찰

- [m] `ko2025_lgps_isovalent_cation_substitution_paddlewheel_mlmd` | **결과 전 대조 항목 (보편 MLIP 수송값):** 생산 런 Ea 를 쓰기 전에 같은 모델의 검증 Ea 와 같은 계 · 같은 온도 구간에서 맞는지 본다. 이 논문은 단위 셀 고온 검증 0.235 eV (DFT-MD 0.21) 인데 생산 런은 0.085–0.098 eV 이고 NE 로 바꾼 σ₃₀₀ 는 실험의 ≈ 130 배다 [카드 산술]. 왜: 우리 UMA 수송 서술에서 같은 함정 (검증 구간 밖 외삽) 을 미리 막는다. | 카드 §10-2 / SI Fig. S3 · Table S1 · PDF p.14 | [인쇄 · 카드 산술] | 원인 (연화 · 크기 · 열욕) [미확인] · 우리 값은 싣지 않음 (위치만)
- [m] `ko2025_lgps_isovalent_cation_substitution_paddlewheel_mlmd` | **흐름 밖: 헤드라인 퍼센트는 SI 표에서 다시 낸다:** 초록의 'Pb +43.5 %' 는 SI 표로는 C 의 400 K 값이고 Pb 는 최대 +27 % · 300 K +15 % 다 [카드 산술]. 왜: 덱 · 원고에 문헌 개선 폭을 옮길 때 온도 · 도펀트가 바뀐 숫자를 싣지 않는다. | 카드 §10-1 / PDF p.2 · p.14 · SI Table S1 | [카드 산술] | 표 ln D 다섯째 자리 반올림 안
- [m] `ko2025_lgps_isovalent_cation_substitution_paddlewheel_mlmd` | **흐름 밖: MD 후처리 꼴:** 협동 hop 세기 (1.0 ps 간격 · 2.5 Å · 4 Å 동시) · 사면체 각변위 θ · van Hove 그림은 우리 MD 분석에 붙일 수 있는 양식이다 (값이 아니라 꼴). 왜: 우리 수송 해석에 '왜 빠른가' 를 보일 도구가 MSD 하나뿐이다. | 카드 §6 · §8 ② / PDF p.33–34 · Fig. 4–5 | [인쇄] | 식 (1) 의 i≠j 오기 (§10-10)

## n — 참고문헌 중 원문 확인 후보

- [n] Y. Mo, S.P. Ong, G. Ceder, First principles study of the Li10GeP2S12 lithium super ionic conductor material, Chem. Mater. 24 (2012) 15–17. DOI 10.1021/cm203303y | m: 카드 §10-2. 이 논문이 MLIP 검증 기준으로 쓴 DFT-MD (Ea 0.21 eV) 원전. | litdb 카드 없음 (DOI · 제목 grep 확인)
- [n] C. Chen, S.P. Ong, A universal graph deep learning interatomic potential for the periodic table, Nat. Comput. Sci. 2 (2022) 718–728. DOI 10.1038/s43588-022-00349-3 | m: 카드 §4. M3GNet 원전 — 여러 카드가 이름만 쓰고 원전 카드가 없다. | litdb 카드 없음
- [n] K. Miwa, R. Asahi, Molecular dynamics simulations of lithium superionic conductor Li10GeP2S12 using a machine learning potential, Solid State Ion. 361 (2021) 115567. DOI 10.1016/j.ssi.2021.115567 | m: 카드 §10-2. 같은 계 · 학습한 MLIP 로 낸 Ea 와 견줄 대조. | litdb 카드 없음
- [n] J.G. Smith, D.J. Siegel, Low-temperature paddlewheel effect in glassy solid electrolytes, Nat. Commun. 11 (2020) 1483. DOI 10.1038/s41467-020-15245-5 | m: 카드 §8 ①. paddle-wheel 주장의 근거 꼴 비교. | litdb 카드 없음
- [n] Y.-S. Choi, J. Jeong, Y. Lee, H. Ahn, D.O. Scanlon, K.Y. Chung, J.-C. Lee, Li-ion transport mechanisms in Ge/Cl dual-doped Li10GeP2S12 solid electrolytes: synergistic insights from experimental structural characterization and machine-learning-assisted atomistic modeling, Carbon Energy (2024) e594. DOI 10.1002/cey2.594 | m: 카드 §12. 같은 교신저자의 선행 LGPS MLIP 연구 (실험 구조 포함) — 방법 승계 확인. | litdb 카드 없음

## 카드 문제

- 원문 문제 (카드 §10 에 11 건): 초록 43.5 % ↔ SI 표 (C 400 K) · 생산 Ea ↔ 검증 Ea · 원자 수 900 / ~1000 / 1,800 · Fig. 3 본문 순서 ↔ SI 표 (Co · Pb) · Co/Ti Ea 와 Co 확산 공간 부피 표 오기 · 표 D 로 표 Ea 미재현 · ΔE_hull 'Mn < 0.1' 모순 · P 자리 결론 ↔ 표 · Fig. S4 '선형' 4 점 · 식 (1) i≠j · 참고문헌 중복 6 쌍.
- 판: 손에 있는 본문은 저자 원고 (Birmingham 저장소본) 다 — 출판본과의 차이는 [미확인].
- 크롭: 도구 크롭 22 + 손 크롭 13 = 35 · 다시 자른 것 4 (Fig. 1 표지 · Fig. 7 잡선 · Table S1 · S2 잘린 행). 도구가 SI 목차 쪽을 Table S1 · S2 로 잘못 잡아 지우고 진짜 표로 바꿨다. 시트 크기로만 본 그림 (S1 · S2 · S6 · S7 · S9 · S10 · S12) 에서는 값을 읽지 않았다.
- pdf_map: inbox 파일 이름 (`paper2_main.pdf` · `paper2_SI.pdf`) 이 slug 와 토큰이 안 겹쳐 한 줄 더했다 (도구 확인 뒤).

## 보강 (12-18 오후 · 같은 카드 · 같은 키 N-166)

- 내부 검수 판정 "얕음 · SI 그림 값 [판독] 표지 빠짐" 에 따라 카드를 193 → 394 줄로 다시 썼다 (§0 읽는 목적 · §4a 후처리 정의 · §5a 절별 결과 · §5b 판독 표 · §14 본문이 가리키나 SI 에 없는 것 · §15 Q&A). §1–§13 번호 · §10 항목 1–11 은 그대로라 위 참조 (§10-1 · §10-2 · §10-10 · §12 · §4 · §6 · §8 ①) 는 그대로 맞다.
- 그림 전부 (본문 Fig. 1–7 · SI Fig. S1–S12) 를 원 해상도로 다시 봤다. 위 "시트 크기로만 본 그림에서는 값을 읽지 않았다" 는 이제 해당 없음 — S1 · S2 · S6 · S7 · S9 · S10 · S12 값을 [판독] 표지로 카드 §3-3 · §5b 에 실었다.
- 글 크롭 15 장 전부 열어 봄: 문장 중간에서 끊긴 8 장 다시 자름 · 근거 문단 4 장 새로 자름 (p.8 · p.19 · p.24–25 · p.29). 크롭 35 → 39.
- 새로 찾은 원문 문제 9 건 (카드 §10-12 … 20): 순수 ⟨θ⟩ 그림 ≠ 표 · "Co 가장 덜 회전" ↔ Ti · Co/Mn Stdev 본문 ≠ Fig. 6 · 이온 반경 본문 (6 배위) ≠ SI Fig. S1 · Mo "3d" · Co/Cr/Mo 셀 PDOS 금속성 · Fig. 7c 화살표 ↔ Mn/Co/Bi · SI 식 (5) 원자 수 · Pb "고압" 주장이 SI 근거보다 셈.
- 고친 옛 판정: Fig. 2 축 (b · c 는 ln(D) 로 맞음) · "Fig. 3 그림은 표와 같다" (순수 ⟨θ⟩ 는 다름) · P 자리 결론 (350–500 K 에서는 맞음, 300 K 만 어긋남) · S6c Nb "오기" → [미확인] · 이온 반경 출처 (본문 값을 SI Fig. S1 로 적었던 것).
- 본문이 가리키나 SI 에 없는 것: van Hove 설명 ("Figure S5 and Additional Notes" — 두 곳 다 없음) · Pb 고압 분해 (부피 % 논증뿐). 받을 SI 파일이 따로 있는 것은 아니다.
