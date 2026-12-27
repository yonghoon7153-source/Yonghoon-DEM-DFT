# 배치 361 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-27 · 듀엣2 · N-277)

카드 = `wang2023_phase_field_void_mediated_cracking_li_penetration` (원문 = 본문 12 쪽 + SI 12 쪽 · 크롭 54 = 그림 11 + 표 1 + 식 22 + 근거 문단 20).
서지 (k · l 인용용) = Wang W., Wang J., Lin C., Ruan H., *Modeling of Void-Mediated Cracking and Lithium Penetration in All-Solid-State Batteries*, Adv. Funct. Mater. 2023, 33, 2303484, DOI 10.1002/adfm.202303484.
재료 = Li 금속 | Li₆PS₅Cl · 2D 평면 변형 상장 모형 · 실험 없음.  쪽 = 인쇄 쪽 (SI 는 인쇄 쪽 = PDF 쪽 − 1).

---

## a — 순수 SE 압력별 기공
이 배치에 없음 (전해질은 빈틈 없는 연속체).

## b — 탈압 되돌아옴
이 배치에 없음.

## c — 항복 · 경도 · 크리프
- [c] wang2023_phase_field_void_mediated_cracking_li_penetration | Li 멱법칙 크리프 A_c 6.81×10⁻⁴ s⁻¹ · n 6.56 · 기준 응력 1 MPa · Li E 7.82 GPa · 전해질 E 22.1 GPa · ν 0.37.  전해질의 항복과 경도는 없다 | Table S1 (SI p.9–10) · 식 11 (p.10) · 카드 §4-3 | [본문] | 모두 문헌에서 가져온 입력값 · 전해질은 선형 탄성

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
이 배치에 없음.

## e — 점접촉 법칙의 큰 변형 한계와 대안
이 배치에 없음.

## f — MPM 접촉 · 해상도
이 배치에 없음 (상장 유한요소 · 계면 두께 4 µm · 격자 크기와 수렴 시험 없음).

## g — 2D → 3D
- [g] wang2023_phase_field_void_mediated_cracking_li_penetration | 2D 평면 변형을 *"This simplification can stand considering that the actual ASSLMB system is much larger than the numerical model"* 로 정당화한다.  3D 로 옮길 때의 경고는 없다 | p.2 (카드 §4-4) | [본문] | 보이드와 균열이 면 밖으로 끝없이 이어진 셈 `[카드 해석]`

## h — DEM 에서 FE · MPM 으로 넘긴 선례
이 배치에 없음.

## i — 복합 양극 압력별 기공
이 배치에 없음.

## j — 카드가 스스로 적은 한계 중 가압 · 탈압과 닿는 것
- [j] wang2023_phase_field_void_mediated_cracking_li_penetration | 적층 압력 5 · 10 MPa 가 균열을 앞당긴다는 결론은 보이드 반지름 (5 ↔ 기준 10 µm) 이 다르고 그 압력의 문턱 전류를 찾지 않아 받침이 약하다.  등가 값으로 돌리면 화학 응력만 줄고 바깥 압력은 그대로라 10 MPa 의 무게가 달라진다 (ξcr 의 0.04 % ↔ 75 %) | p.6–7 · Fig. 5 · SI p.6–7 (카드 §11-3) | [본문 · 카드 산술 · 카드 해석] | Fig. 5 를 어느 값으로 돌렸는지 [미확인]
- [j] 같은 카드 | 옆 압력이 듣는 까닭은 최대 주응력이 압축이면 손상을 0 으로 두는 조건의 몫이 커 보인다 (σ_I 그림 없음 · 보이드 아래 옅은 손상은 남는다).  LPSCl 의 항복은 넣지 않았다 (시연한 3 GPa 는 폰 미제스 2.6 GPa 라 흐르고, 안정 지도의 0.47 GPa 는 0.41 GPa 로 실측 경도의 H/3 0.31–0.54 GPa 사이라 경계다) | p.7–8 · Fig. 6–7 · SI p.4 (카드 §7-3 · §11-5) | [판독 · 카드 산술 · 카드 해석] | —

## k — DEM 의 한계 (서지: Wang et al., Adv. Funct. Mater. 2023, 33, 2303484)
- [k] wang2023_phase_field_void_mediated_cracking_li_penetration | **말 없음** (DEM 을 쓰지도 언급하지도 않는다) | — | — | —

## l — 소성변형이 왜 어려운가
- [l] wang2023_phase_field_void_mediated_cracking_li_penetration | 전해질의 소성은 **말 없음**.  큰 변형의 어려움은 한 문장 있다: *"a large Ω^SSE leads to convergence problems due to the large local strains that distorted meshes"*.  우회 = 화학 변형 계수와 문턱 에너지를 함께 줄인 등가 값 | SI p.6–7 (카드 §4-3 · §4-4) | [본문] | 맞춘 값 = 반응 계수의 전압 식 하나 (전류–전압 여섯 점) · 고른 값 = Ω · ξcr · Lcr · 반응 계수 비 · 검증은 균열 모양 비교

## m — 받아들일 통찰
- [m] wang2023_phase_field_void_mediated_cracking_li_penetration | **Li 금속 상장 모형은 전하량부터 셈한다**: j t V_m/F 와 그림에서 없어진 Li (보이드가 커진 넓이 + Li 윗면이 내려간 넓이) 를 견준다.  이 논문은 7 초에 약 290 배 어긋난다.  우리 쪽 = 흐름 밖: Li 계면 모형을 읽거나 이을 때의 첫 시험 | Fig. 2 · Table S1 · 식 S15 (카드 §3-2 · §9-2) | [판독 · 카드 산술] | 정전압 계산의 실제 전류는 실려 있지 않다
- [m] 같은 카드 | **등가 값으로 바꿀 때 바깥 하중도 같은 비로 바꾼다**: 고유 변형의 응력만 줄이면 외력의 무게가 커진다.  우리 쪽 = 연화 강성에서 외력과 활물질 부피 변화를 함께 쓸 때 | SI p.6–7 (카드 §11-3 · §9-4) | [카드 산술 · 카드 해석] | —
- [m] 같은 카드 | **부피당 문턱 에너지로 적은 인성은 길이와 짝으로 옮긴다** (여기서는 K²/(Eξcr) = 0.33–0.37 µm · E 22.1 GPa 로 봄).  우리 쪽 = 결합 법칙 · 파괴 입력 표의 칸 | Fig. S1 (카드 §3-6 · §9-3) | [판독 · 카드 산술] | 노치 폭 · 격자 [미확인]
- [m] 같은 카드 | **문턱은 안 깨진 값과 깨진 값 두 점으로 싣는다** (간격 1 A/m²).  우리 쪽 = 단계 0 의 판정 꼴 | p.9 · Fig. 8 | [본문] | —

## n — 논문 에이전트 후보
- [n] C. Yuan, X. Gao, Y. Jia, W. Zhang, Q. Wu, J. Xu, Nano Energy 2021, 86, 106057. (원문 참고 20 그대로) | j · 흐름 밖 — 적층 압력과 입계를 넣은 균열 상장 (이 논문에 없는 둘) · 카드 §13 | papers/ 파일 없음 · wishlist · 받을 목록에 없음
- [n] C. Yuan, W. Lu, J. Xu, Adv. Energy Mater. 2021, 11, 2101807. (원문 참고 18 그대로) | 흐름 밖 — Li 의 압력 (Faraday 응력) 으로 푼 반대쪽 모형 · 카드 §2 · §13 | papers/ 파일 없음 · wishlist · 받을 목록에 없음
- [n] T. H. Wan, F. Ciucci, Electrochim. Acta 2020, 331, 135355. (원문 참고 46 그대로) | 흐름 밖 — 고체전해질 화학 변형 가정의 선례 · 계수 Ω 의 근거를 찾을 자리 · 카드 §13 | papers/ 파일 없음 · wishlist · 받을 목록에 없음
- [n] Y. Qi, C. Ban, S. J. Harris, Joule 2020, 4, 2599. (원문 참고 34 그대로) | 흐름 밖 — 표면 잔류 압축으로 침투를 막자는 제안의 원전 · 카드 §13 | papers/ 파일 없음 · wishlist · 받을 목록에 없음
- (이미 받을 목록에 있음) Ning 2021, Nat. Mater. 20, 1121 (49번) · Zhao 2022, J. Mech. Phys. Solids 167, 104999 (48번).

## 카드 문제
- 이 카드 안에서 찾은 문제 없음.
- 이웃 카드: 없음 (고치지 않았다).
