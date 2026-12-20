# batch 226 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-21 · N-187)

대상: `solovykh2026_mtp_pimd_ipi_active_learning_nqe_lih_si_thermal_expansion` · N-187 (1저자 12-18 업로드 A4 · 정식본으로 카드 · 프리프린트 차이 기록 · DFT / DEM 나눠 쓰기 · SI 누락 보고 요청) · 정식본 본문 8 쪽 · SI 없음
서지: A. A. Solovykh, N. E. Rybin, I. S. Novikov, A. V. Shapeev, *Path-integral molecular dynamics with actively-trained and universal machine learning force fields*, *Comput. Phys. Commun.* 319, 109902 (2026) · DOI 10.1016/j.cpc.2025.109902

MLIP × PIMD 방법 논문이다 — LiH · Si 열팽창 · RDF · 원자 규모 · DEM · MPM · FEM 역학 계산 0 · 압력은 0 GPa 등방 압력조절뿐 · 실험 0.  쪽 = 인쇄 쪽 (PDF 1:1).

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

## g — 2D → 3D 경고·증거

이 배치에 없음 (원자 규모 3D 주기 셀)

## h — DEM → FE · MPM 넘김 선례

이 배치에 없음

## i — 복합양극의 압력별 기공

이 배치에 없음

## j — 카드가 스스로 적은 한계 중 가압 · 탈압 계산과 닿는 것

이 배치에 없음 (논문 한계는 전부 MLIP · PIMD 규약 — 카드 §10)

## k — DEM 의 한계

- [k] solovykh2026 (Solovykh, Rybin, Novikov, Shapeev 2026 · Comput. Phys. Commun. 319, 109902) | 말 없음 — DEM 을 쓰지도 언급하지도 않음 | 카드 §11 | — | —

## l — 소성변형이 왜 어려운가

- [l] solovykh2026 | 말 없음 | 카드 §11 | — | —

## m — 받아들일 통찰

- [m] solovykh2026 | 고전 MLIP-MD (P = 1) 는 영점 팽창이 빠져 격자상수가 작게 나온다 — LiH 10 K −0.094 Å (−2.3 %) · 550 K 에서도 −0.023 Å (−0.55 %) · Si −0.009 (−0.2 %) | 카드 §3b · §3e · `Fig. 3` · p5–p6 | [판독] · [인쇄] | 흐름 밖: 우리 UMA NPT MD 격자상수 · 밀도를 실험과 견줄 때 '고전 MD · 영점 팽창 미포함' 조건절 (Li₆PS₅Cl 크기는 [미확인])
- [m] solovykh2026 | 비드 수 '충분' 의 정량: 식 (4) 의 P 로 NQE 이동의 85–93 % (P_T 대비 −5 mÅ) · 결론 문장 (P = ħω/k_BT) 과 그림 (×1.7) 이 다름 | 카드 §3b · §10 ③ · `Fig. 3` · p5 · p7 | [판독] · [카드 산술] | 흐름 밖: 수렴 보고는 '남은 차 (mÅ)' 로
- [m] solovykh2026 | MLIP 검증은 훈련 RMSE 만으로 부족 — 시험 집합 · 생산 궤적 γ 분포를 같이 (이 논문은 학습 집합 위뿐) | 카드 §10 ① · `Table 1` · p4 | [인쇄] | 흐름 밖: 자체 MLIP 학습 시 보고 꼴
- [m] solovykh2026 | 같은 고전 MD 에서 퍼텐셜만 바꿔도 Si α_L 이 ≈15 % 다름 (MTP 4.5–5.0 ↔ MatterSim 3.9–4.3 ×10⁻⁶ K⁻¹) | 카드 §3d · `Fig. 6` | [판독] | 흐름 밖: 범용 ↔ 학습 MLIP 교체 시 열물성 감도 점검

## n — 논문 에이전트 후보

- [n] E. V. Podryabinkin, A. V. Shapeev, "Active learning of linearly parametrized interatomic potentials", Comput. Mater. Sci. 140 (2017) 171–180 | γ (maxvol 외삽 등급) 정의와 문턱 원전 — 우리 litdb 의 MTP 능동 학습 카드 셋 (kim2024 · lai2025 · 이 카드) 이 문턱을 다르게 쓴다 (2.1 / 5 / 10) · 카드 §4c · §7b | litdb 확인: papers/ 파일 0 건 (kim2024 · wilson2022 등이 인용만)
- [n] H. Yang, C. Hu, Y. Zhou, … Z. Lu, "MatterSim: a deep learning atomistic model across elements, temperatures and pressures", arXiv:2405.04967 (2024) | 범용 MLIP — 우리 UMA 대조군 후보 · 카드 §7a | litdb 확인: papers/ 파일 0 건 (다른 카드가 이름만)
- [n] Y. Litman, V. Kapil, … M. Ceriotti, "i-PI 3.0: a flexible and efficient framework for advanced atomistic simulations", J. Chem. Phys. 161 (6) (2024) 062504 | PIMD · MLIP 연결 도구 원전 · 카드 §4d | litdb 확인: papers/ 파일 0 건

## 카드 문제

- 원문 문제 (카드 §10): ① 검증 학습 집합뿐 ② PIMD 능동 학습 100 K 하나 ③ P_T 정의 둘 (×1.7 유무) ④ 본문 '0 K' 3.990 · 4.084 ↔ 그림 최저 10 K 3.993 · 4.087 · 정식본 단위 (Å) 빠짐 ⑤ Si 0.009 근거 그림 없음 · "(Fig. 6)" 오인용 ⑥ ref [59] 가 PBE 원 논문 아님 · [46] = [64] 중복 ⑦ Si MTP-PIMD 저온 점 흔들림 · 오차 없음 ⑧ 'Okada [51]' 곡선이 그 논문 제목 범위 (300–1500 K) 밖 24 K 부터 ⑨ QHA 설정 0 ⑩ LiH Γ LO–TO 없음 ⑪ MatterSim 미니판 ⑫ 비용 추정 근거 없음.
- 판 사이 (카드 §19): Table 1 RMSE 셋 · Si `Fig. 6` MTP-PIMD 80–140 K 일곱 점이 설명 없이 바뀜.
- 다른 카드 문제: 없음.
