# 배치 345 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-24 · 듀엣2 · N-261)

카드 = `jeon2026_xct_lbm_electrolyte_wetting_calendered_electrodes` (원문 = 온라인 선공개판 19 쪽 (인쇄 p.1–19 = PDF p.1–19 · 논문 번호 e71995) + SI 29 쪽 (Note S1–S5 · Table S1–S3 · Fig. S1–S27) + SI 동영상 7 편 (편마다 6 장씩 봄) · 그림 크롭 74 = 그림 34 + 표 4 (Table 1 · S1 · S2 다시 자름) + 식 12 + 근거 문단 20 + 동영상 정지 화면 4).
서지 (k · l 인용용) = Jeon D.H., Jang S., Seon W., Lee H., Jang Y.J., Lee H., Lee K.T., *In-Electrode Electrolyte Wetting Dynamics in Lithium-Ion Batteries: Insights from Real-World Electrode Architectures*, Advanced Energy Materials 2026, e71995, DOI 10.1002/aenm.71995.
⚠ 재료 = **NMC622 · 흑연 액체 전해질 LIB 전극** (탄소-바인더 있음 · CT 에서 뺌) · 이온 통로 = 기공 · 압력 축 없음 (밀도만) · LPSCl 없음 · 압밀 계산 없음.  쪽 = 인쇄 쪽.

---

## a — 순수 SE 압력별 기공
이 배치에 없음 (SE 없음 · 압력 축 없음).

## b — 탈압 되돌아옴
이 배치에 없음 (롤을 지난 뒤 구조만 찍음 · 되돌아옴 말 없음).

## c — 항복 · 경도 · 크리프
이 배치에 없음.  (흑연을 *"compliant nature of soft carbon materials"* p.8 · NMC 를 *"relatively rigid particles"* p.11 이라 부르는 정성 표현뿐.)

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
이 배치에 없음.

## e — 점접촉 법칙의 큰 변형 한계와 대안
이 배치에 없음 (접촉 법칙을 쓰지 않는다).

## f — MPM 접촉 · 해상도
- [f] jeon2026_xct_lbm_electrolyte_wetting_calendered_electrodes | MPM 아님.  격자 해상도 사례만: 평균 기공 목 1.59 µm (CH) 를 1 µm 격자 (= 1.6 칸) 로 풀고 수렴 시험이 없다 · 2 차 입자 3–6 µm = 3–6 칸 | p.5 · p.16–17 · Table S2 · Fig. S2 · S3 (카드 §4-3 · §11-4) | [본문 · 판독] | 유동 계산의 해상도라 MPM 지름당 셀 수와 바로 견주지 않는다

## g — 2D → 3D
- [g] jeon2026_xct_lbm_electrolyte_wetting_calendered_electrodes | 3D (234 × 192 × z µm) 만 · 2D 와의 비교 · 전이에 대한 말 없음 | p.16 (카드 §4-8) | [본문] | —

## h — DEM 에서 FE · MPM 으로 넘긴 선례
이 배치에 없음.  (CT 구조를 LBM 격자로 넘긴 사슬 = 카드 §4-3 — 압밀 계산에서 넘긴 것이 아니다.)

## i — 복합 양극 압력별 기공
이 배치에 없음 (액체 LIB 전극의 밀도별 기공률 — XCT 27.82 · 32.28 · 36.24 % @ 3.1 · 2.8 · 2.6 g cm⁻³ — 은 SE 없는 전극이고 압력이 없다 · Table 1 p.4).

## j — 카드가 스스로 적은 한계 중 가압 · 탈압과 닿는 것
- [j] jeon2026_xct_lbm_electrolyte_wetting_calendered_electrodes | 절대 젖음 시간 예측이 아니라 기구 이해가 목적 · 환산 물리값은 상대 비교로만 | p.3 · p.17 (카드 §12-A) | [본문] | 가압 · 탈압과는 닿지 않는다
- [j] 같은 카드 | 탄소-바인더는 해상도 아래라 뺐다 · 나노 CT 는 풀 수 있으나 시야가 좁아 대표성이 준다 | p.3 (카드 §4-2) | [본문] | 영상 기반 구조의 공통 맞교환

## k — DEM 의 한계 (서지: Jeon et al., Adv. Energy Mater. 2026, e71995)
- [k] jeon2026_xct_lbm_electrolyte_wetting_calendered_electrodes | **말 없음** (DEM 을 쓰지 않고, 참고 [52] Ngandjong 2021 을 바인더 이야기에서 한 번 인용).  구로 만든 구조의 한계만: *"stochastic models, while computationally efficient, systematically underestimate air entrapment and overpredict wetting uniformity"* | p.10 · p.12 (카드 §15) | [본문] | 비교한 인공 구조가 실제보다 목 2.9 배 · 기공 1.8 배 굵어 형상 효과와 크기 효과가 섞였다 — DEM 한계 문장으로 인용하지 않는다

## l — 소성변형이 왜 어려운가
- [l] jeon2026_xct_lbm_electrolyte_wetting_calendered_electrodes | **말 없음** | — | — | —

## m — 받아들일 통찰
- [m] jeon2026_xct_lbm_electrolyte_wetting_calendered_electrodes | **EIS ↔ 영상 tortuosity 를 비율로 대조**: 같은 전해질 · 같은 셀이면 R_ion ∝ L·tau2/ε 의 비에서 전도도가 지워진다.  이 논문 자료로 하면 양극 셋은 1 : 1.07 : 0.97 로 맞고 음극은 1.2–2.8 배 어긋난다 (인쇄값을 tau2 로 읽을 때 · 원인이 CT 쪽인지 EIS 쪽인지는 정해지지 않음).  전고체에서는 같은 압력의 SE 단독 펠릿 전도도로 먼저 나눈 뒤 비율을 본다.  우리 쪽 = 단계 7 (접촉망 · 복셀 수송 ↔ 대칭셀 EIS) | Table 1 · Fig. 6c · 6e (카드 §3-G) | [카드 산술 · 판독] | EIS 셀 수 미기재 · 저항 단위 표기 없음 (Fig. 6b 로 풀면 Ω · 셀 전체 값 · 카드 §3-F)
- [m] 같은 카드 | **'평균 목 ÷ 격자' 를 결과 표에 적는다**: 평균 목을 1.6–2.8 칸으로 푼 계산이 그 사실을 적지 않아 공기 갇힘이 물리인지 격자 효과인지 갈라지지 않는다.  우리 쪽 = 단계 7 (복셀 유한체적) | Table S2 · Fig. S2 · p.16–17 (카드 §9-② · §11-4) | [본문 · 판독] | —
- [m] 같은 카드 | **정규화 분모를 바꿔 순서를 다시 본다**: 포화도로는 촘촘한 양극 (CH) 이 초기에 가장 빠르지만 면적당 받은 액체량으로는 가장 적다 (1 × 10⁶ lu 에서 6.0 ↔ 9.2 µm · 부피당으로는 CH ≈ CM < CL).  우리 쪽 = 단계 0 · 7 (피복률 · 활용률 · 치밀도) | Fig. 2a · Table 1 (카드 §3-C) | [카드 산술] | 전극 두께는 z − 15 lu 로 계산
- [m] 같은 카드 | **문헌의 압연 계열은 고체 질량 보존과 밀도 기공률로 먼저 검사**: 이 논문은 ρ·h 가 5–6 % · XCT 기공률이 조성 밀도로 셈한 값보다 2.5–10.8 %p 낮다 → 압밀 곡선에는 밀도 기공률을 쓰고 어긋난 만큼을 불확실성으로 붙인다.  우리 쪽 = 단계 0 (외부 압밀 자료를 받을 때) | Table 1 (카드 §3-A · §9-⑤) | [카드 산술 · 진밀도 가정] | 반올림 · 코팅 편차로도 생기는 크기
- [m] 같은 카드 | **경계 조건이 만든 무늬**: 옆면 (x) 유입 때문에 생긴 "면내 흐름 지배" 를 음극 미세구조의 변형으로 해석했다.  우리 쪽 = 단계 5–7 (두께 방향 분포를 재료 해석에 쓰기 전에 유입 · 누르는 면을 바꾼 대조 하나) | p.8 · Fig. S26 · 동영상 (카드 §4-4 · §11-2) | [판독 · 카드 해석] | —

## n — 논문 에이전트 후보
- [n] M. P. Lautenschlaeger, B. Prifling, B. Kellers, et al., "Understanding Electrolyte Filling of Lithium-Ion Battery Electrodes on the Pore Scale Using the Lattice Boltzmann Method," Batteries & Supercaps 5 (2022): 202200090, https://doi.org/10.1002/batt.202200090 (원문 참고 [32] 그대로) | 흐름 밖 (침투 계산) · m — 다른 그룹의 3D 기공 규모 전해액 채움 LBM: 이 논문에 없는 접촉각 · 압력 조건을 견줄 상대 (내용은 받아 보고 확인) · 카드 §2 계보 | papers/ 파일 없음 · DOI grep 0
- [n] A. Shodiev, E. Primo, O. Arcelus, et al., "Insight on Electrolyte Infiltration of Lithium Ion Battery Electrodes by Means of a New Three-dimensional-resolved Lattice Boltzmann Model," Energy Storage Materials 38 (2021): 80–92, https://doi.org/10.1016/j.ensm.2021.02.029 (원문 참고 [29] 그대로) | 흐름 밖 · m — CT 양극 구조로 푼 앞선 3D 침투 계산 (p.2) · 카드 §2 계보 | papers/ 파일 없음 · DOI grep 0
- (이미 후보에 있음) Usseglio-Viretta 2018, J. Electrochem. Soc. 165, A3403 — 이 논문 참고 [56] · 제목이 §3-G 의 EIS ↔ 영상 불일치와 닿는다 → `wishlist.md` 에 이미 있어 다시 올리지 않는다.

## 카드 문제
- 카드 문제 없음 (새 카드).  원문 문제는 카드 §11 에 12 항목 (Fig. 5a · 5d 범례 · 유입 방향 그림 ↔ 캡션 · 접촉각 90° ↔ 모세관 힘 · 격자 해상도 · '음극 기공률이 더 높다' · AH 저속 설명 ↔ Table 1 · 양극 ↔ 음극 속도 문장 · 공급 제한 · Fig. 7b · 구형 결론 · 실험 ↔ 계산 정합 · MIP 문장 · 전극 두께 15 µm · 작은 것들).
- 다른 카드에서 고칠 곳: 없음.
