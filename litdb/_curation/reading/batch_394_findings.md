# 배치 394 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-27 · 듀엣2 · N-310)

카드 = `lin2025_phase_field_li_deposition_se_cracking_mechanical_constraint_llzo` (원문 = 본문 14 쪽 + SI 27 쪽 · 크롭 55 = 그림 16 + 표 1 + 식 20 + 근거 문단 18).
서지 (k · l 인용용) = Lin C., Ruan H., Wang M.-S., *Comprehensive Study of Li Deposition and Solid Electrolyte Cracking by Integrating Simulation and Experimental Data*, Adv. Sci. 2025, 12, 2501434, DOI 10.1002/advs.202501434.
재료 = Li 금속 | LLZO 단결정 입자 · 상장 계산 (그림은 2D) · 새 실험 없음 (Gao 2022 의 자료와 견줌).

---

## a — 순수 SE 압력별 기공
이 배치에 없음 (SE 는 빈틈 없는 연속체).

## b — 탈압 되돌아옴
이 배치에 없음.

## c — 항복 · 경도 · 크리프
- [c] lin2025_phase_field_li_deposition_se_cracking_mechanical_constraint_llzo | Li 항복 14 MPa (입력) ↔ 전환 때의 적층 응력 50 MPa (본문은 이것이 Li 항복과 같고 문헌 범위 안이라고 적음) · Fig. S2c 의 Mises 는 약 13.5 MPa 에서 멈춤 | Table S1 · p.8 · SI Fig. S2c (카드 §11-5) | [본문 · 판독 ±1] | 탐침으로 누른 Li 수염의 값 · LPSCl 의 값이 아님
- [c] 같은 카드 | Li 점소성 지수 6.6 · A^(−1/n) 은 "3×10⁻⁵ Pa s⁻¹" 로 인쇄 (단위와 지수가 의심됨) | Table S1 (카드 §4-3) | [본문 · 카드 산술] | 원전 LePage 2019 의 카드 없음
- [c] 같은 카드 | SE 의 항복 · 경도: 없음 (탄성 + 균열) | — | — | —

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
이 배치에 없음.

## e — 점접촉 법칙의 큰 변형 한계와 대안
이 배치에 없음.

## f — MPM 접촉 · 해상도
- [f] lin2025_phase_field_li_deposition_se_cracking_mechanical_constraint_llzo | MPM 은 아니다.  연속체 한 장에서 미끄럼을 흉내 내려고 Li 표면의 접선 방향 강성을 아주 작게 둔다고 적었다 (법선 = ∇p₂).  인쇄된 식 2–4 는 작은 항을 더하는 꼴이라 그대로는 줄지 않는다 [카드 해석 · 계산에 넣은 꼴은 미확인] · 격자 최소 0.4 nm · 수렴 시험 없음 | p.4 식 4 · SI 식 S8–S10 · Fig. S3 (카드 §11-7-1) | [본문] | η 값은 안 적힘 · 저자도 수치 근사라고 밝힘 · 분리 규칙 없음

## g — 2D → 3D
- [g] lin2025_phase_field_li_deposition_se_cracking_mechanical_constraint_llzo | 그림은 2D 인데 평면 변형인지, µm³ · nA 로 바꾼 두께가 얼마인지 적지 않았다.  Fig. 6 의 부피가 균열 안 Li 뿐이라면 입자 크기 (2 µm) 의 수십 배가 넘는 두께가 든다 | 카드 §11-9 | [판독 + 카드 산술 · Li 폭이 결함 폭 20 nm 보다 좁다고 봄] | 두께 없이 부피를 실으면 확인할 수 없다는 보기

## h — DEM 에서 FE · MPM 으로 넘긴 선례
이 배치에 없음.

## i — 복합 양극 압력별 기공
이 배치에 없음.

## j — 카드가 스스로 적은 한계 중 가압 · 탈압과 닿는 것
이 배치에 없음 (제조압과 탈압을 다루지 않는다.  "구속" 은 입자 옆면의 변위 고정이다 · 카드 §7-1).

## k — DEM 의 한계 (서지: Lin et al., Adv. Sci. 2025, 12, 2501434)
- [k] lin2025_phase_field_li_deposition_se_cracking_mechanical_constraint_llzo | **말 없음** | — | — | —

## l — 소성변형이 왜 어려운가
- [l] lin2025_phase_field_li_deposition_se_cracking_mechanical_constraint_llzo | SE 의 소성은 **말 없음**.  연속체에서 어렵다고 적은 것은 맞닿은 두 물질의 미끄럼이다: *"Without this approximation, the continuous-medium assumption would lead to an overestimation of interfacial shear stresses when modeling the mechanical behavior of discontinuous interfaces."* | p.4 (카드 §4-4) | [본문] | 저자의 우회 = 접선 강성을 아주 작게 둔다는 것 (인쇄된 식은 그렇지 않음 · 카드 §11-7-1) · 맞춘 값의 목록과 계산 비용은 안 적힘

## m — 받아들일 통찰
- [m] lin2025_phase_field_li_deposition_se_cracking_mechanical_constraint_llzo | **갈라짐 (θ) 과 채움 (p₂) 을 다른 변수로 두고 겹치게 한다**.  묶는 규칙은 셋: 갈라진 자리로만 채움 · 갈라지면 강성 저하 · 채운 것의 접촉 응력.  우리 쪽 = SE 파괴를 넣게 될 때의 틀 (지금 계획에는 없음) | p.3 · 식 3 · S51 (카드 §0 · §9-1) | [본문] | 값은 옮기지 않음
- [m] 같은 카드 | **시작과 퍼짐의 인성을 한 값에서 뽑는다**: 여기서는 K_IC 0.95 와 G_f 15–25 J/m² (E 120–140 GPa 에서 √(E G) 1.3–1.9 · E 60 · G_f 15 만 0.95 로 맞음) 가 따로 논다.  우리 쪽 = 흐름 밖: 파괴 입력 | 식 12 · 13 · Table S1 (카드 §3-6) | [카드 산술] | 평면 응력 꼴
- [m] 같은 카드 | **부피와 전류를 함께 낸 계산은 전하량부터 본다**: 실험은 1 % 안 (전류를 따로 쟀는지는 안 적힘), 계산은 균열 순간 (0.05 s) 에 약 5 배, 2.19 s 까지 묶어 약 1.8 배 어긋남.  우리 쪽 = 흐름 밖: Li 계면 모형을 읽거나 이을 때 | Fig. 6a · b (카드 §3-1) | [판독 + 카드 산술] | 까닭은 [미확인]
- [m] 같은 카드 | **"구속" 을 힘 (적층 압력) 과 변위 (옆면 고정) 로 갈라 적는다**.  우리 쪽 = 단계 6 의 운전압 서술 | p.2 ↔ SI p.21 (카드 §9-5) | [카드 해석] | —

## n — 논문 에이전트 후보
- [n] H. Gao, X. Ai, H. Wang, W. Li, P. Wei, Y. Cheng, S. Gui, H. Yang, Y. Yang, M. S. Wang, Nat. Commun. 2022, 13, 5050. (원문 참고 26 그대로) | c · 흐름 밖 — 이 모형이 견준 실험의 원전 · Li 항복 14 MPa 의 출처 · 카드 §13 | papers/ 파일 없음
- [n] S. Monismith, C. D. Fincher, Y. M. Chiang, J. Qu, R. Dingreville, Adv. Energy Mater. 2024, 14, 2303567. (원문 참고 25 그대로) | 흐름 밖 — 균열과 Li 을 나눠 푼 다른 상장 · 카드 §13 | papers/ 파일 없음
- [n] S. Hao, S. R. Daemi, T. M. M. Heenan, W. Du, C. Tan, M. Storm, C. Rau, D. J. L. Brett, P. R. Shearing, Nano Energy 2021, 82, 105744. (원문 참고 14 그대로) | 흐름 밖 — 균열이 Li 보다 빠르다는 CT 관찰 · 카드 §13 | papers/ 파일 없음
- (이미 받을 목록에 있음) Yuan 2021, Adv. Energy Mater. 11, 2101807 · LePage 2019, J. Electrochem. Soc. 166, A89.

## 카드 문제
- 이 카드 안에서 찾은 문제 없음.
- 이웃 카드: `kang2026_stress_regulated_li_plating_ag_c_cnf_hybrid_anode.md` 의 참고문헌 표 [47] 줄은 이 논문을 "카드 없음" 이라고 적는다.  이제 카드가 있다 (고치지 않았다).
