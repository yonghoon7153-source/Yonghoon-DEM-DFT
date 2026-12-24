# 배치 351 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-24 · 듀엣2 · N-267)

카드 = `nairn2018_mpm_generalized_contact_adhesion_frictional_heating` (원문 = 출판본 PDF 12 쪽 · Fig. 1–9 · Table 1 · 식 1–54 (부록 식 46–54 는 본문 안) · 참고문헌 19 · 보충 자료를 부르지 않음 · 그림 크롭 84 = 그림 9 + 표 1 + 식 54 + 근거 문단 20 · 판독 원자료 586 행).
서지 (k · l 인용용) = Nairn J. A., Bardenhagen S. G., Smith G. D., *Generalized contact and improved frictional heating in the material point method*, Comput. Part. Mech. 5, 285–296 (2018), DOI 10.1007/s40571-017-0168-1.
⚠ 재료 = **가상 탄성 블록 (E 2500 MPa) 과 HMX + 바인더 (PBX)** · 돌린 계산은 2D · 가루 압밀과 탈압 없음.  쪽 = PDF 쪽 (학술지 쪽 = PDF 쪽 + 284).

---

## a — 순수 SE 압력별 기공
이 배치에 없음 (기공이 없는 블록과 복합체).

## b — 탈압 되돌아옴
이 배치에 없음 — 하중을 빼는 계산이 없다.  닿는 것은 떨어진 면을 붙드는 식 하나 (f 의 넷째 항목).

## c — 항복 · 경도 · 크리프
- [c] nairn2018_mpm_generalized_contact_adhesion_frictional_heating | 측정 없음.  PBX 계산의 입력값만: HMX 항복 260 MPa · 전단탄성계수 4.81 GPa · C₀ 3070 m/s · 밀도 1.891 g/cm³ / 바인더 전단탄성계수 1.0 GPa (항복 없음) · C₀ 1222 m/s · 0.935 g/cm³ | Table 1 · p.11 (카드 §4-E) | [본문] | LPSCl · NCM 아님 · 같은 이름의 HMX 를 `bardenhagen2000_…` 은 전단 7.5 GPa · 항복 0.3 GPa 로 넣었다

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
이 배치에 없음 (단단한 HMX + 무른 바인더 계산이지만 응력이나 하중 몫을 싣지 않았다).

## e — 점접촉 법칙의 큰 변형 한계와 대안
이 배치에 없음 (점접촉 힘 법칙을 쓰지 않는다 · 입자는 물질점 연속체).

## f — MPM 접촉 · 해상도
- [f] nairn2018_mpm_generalized_contact_adhesion_frictional_heating | **접촉 한 걸음의 틀**: 물질마다 속도장 → 두 물질을 완전히 붙이는 운동량 Δp = (m_a p_b − m_b p_a)/(m_a + m_b) → 마찰 법칙이 허용하는 만큼 접선 성분을 자름 → 운동량과 노드 힘을 함께 고침.  강체 상대면 v^c = v_b · m_red = m_a | 식 12–19 · p.4 · p.7 (카드 §5-5 · §5-9 · §5-10) | [본문] | 힘 방식과 같다는 것은 저자의 주장 (ref 9 · 15 에 맞섬 · p.4)
- [f] 같은 카드 | **법선**: 영역 기울기 (3D 부피 · 2D 넓이) · 두 물질에 하나만 — MVG (기울기 큰 쪽) · AVG (가중 평균) · SN (지정 · 가장 정확).  *"In our experience, the most common reason MPM fails in problems involving contact is that the normal is inaccurate."* | 식 7 · p.2–3 (카드 §5-2) | [본문] | 블록 시험은 모두 법선을 지정했다 → 법선 계산의 정확도는 시험하지 않았다 (카드 §14-11)
- [f] 같은 카드 | **판정**: Δv·n̂ < 0 그리고 δ_n < 0.  δ_n = 평균 위치 차 − 0.8h⊥ (위치식) 또는 평균 변위 차 (변위식 · 처음부터 닿은 면 · 작은 변형).  속도만 보면 *"often leads to premature detection of contact"* | 식 8–10 · p.3 (카드 §5-3) | [본문] | 인쇄된 a, b 순서가 뒤바뀜 (카드 §14-4) · 0.8 은 uGIMP 방향당 2 에 맞는 수 (0.78) 에 가깝고 2차 B-spline 이면 0.88 — 넓이가 가장 큰 노드 기준이고 옆 노드까지 넓이로 가중하면 0.83 · 0.95 [카드 산술 · 카드 §4-F] · 위치식을 쓴 계산은 확인되지 않는다 (PBX 는 변위식 · 카드 §14-13)
- [f] 같은 카드 | **부착**: 전단 S = S_a + μN (식 24 · 닿은 노드) · 인장 N_a 는 떨어진 노드에서 (S_stick/S_a)² + (N/N_a)² > 1 이면 놓음 (식 25).  둘 다 응력 (Pa) 이고 노드 접촉 넓이가 있어야 힘이 된다.  **이력이 없어 다시 붙는다** | p.5 (카드 §5-6) | [본문] | S_a 는 평평한 블록 하나로 시험 · N_a 는 시험과 값이 없다 · 표면 에너지와의 연결 없음
- [f] 같은 카드 | **접촉 넓이** A_c = t√(2Ω_i·min(Ω_a, Ω_b))/h⊥ | 식 11 · p.4 (카드 §4-F · §5-4) | [본문] | 우리 이산화 (2차 B-spline · 방향당 2) 로 모으면 격자에 나란한 면에서 1.19 (1.12–1.35) 배 · 기운 면 1.26 배, uGIMP 무게면 1.00 · 1.07–1.09 배 [카드 산술]
- [f] 같은 카드 | **부착 블록의 정확도**: 속도 −8 (10 ms) → +3 % (끝) · 끝 마찰 일 −9 % · 되짚은 마찰력 0.50–0.53 → 0.43 F_n (넣은 값 0.50).  Coulomb 은 속도 0.1 % 안 | Fig. 3 · 5 (카드 §4-B) | [판독 · 벡터] · 마찰력은 [카드 산술] | 원문은 *"agree nearly exactly"* 라 적고 이 감소를 말하지 않는다 · 까닭 [미확인]
- [f] 같은 카드 | **셋 이상 만나는 노드**: 나머지를 한 덩이로 묶어 하나씩 고치는 어림 (*"inevitable in large, multimaterial simulations"*).  PBX 그림에서 여러 물질 노드의 24 % 가 이 경우 | p.7 (카드 §5-9) · Fig. 8 (카드 §4-E) | [본문] · 24 % 는 [판독 · 카드 산술] | 선형 무게의 받침으로 센 2D 값 · 어림의 오차를 잰 자료 없음
- [f] 같은 카드 | **해상도 · 시간 간격**: 셀 크기를 바꾼 자료 없음 (블록 8 × 3 셀 · PBX 알갱이 짧은 축 가운데 값 3.7 셀).  마찰 일은 진동 블록에서 2차 식 C ≤ 0.2 가 2 % 안, PBX 는 2차 식도 C 0.02 에 +7 %, 0.2 에 +123 % | Fig. 7 · 9 (카드 §4-D · E) | [판독] | 수렴 판정은 C → 0 의 자기 대조

## g — 2D → 3D
- [g] nairn2018_mpm_generalized_contact_adhesion_frictional_heating | 식은 3D (부피 기울기 · 두께 t 를 뺀 넓이) 와 축대칭 (라디안당) 꼴을 함께 주지만 돌린 계산은 2D 뿐이고, 2D 결과를 3D 로 옮기는 것에 대한 말은 없다 | 식 5 · 6 · 11 · p.2–4 (카드 §11) | [본문] | 네 색 칠하기 (PBX 의 회색 넷) 는 2D 에서, 그것도 이웃이 바뀌지 않는 동안만 보장된다 (`homel2017_…`)

## h — DEM 에서 FE · MPM 으로 넘긴 선례
이 배치에 없음 (DEM 언급 0 회 · PBX 구조는 그림의 화소를 물질점으로 바꿔 만들었다 · p.11).

## i — 복합 양극 압력별 기공
이 배치에 없음.

## j — 카드가 스스로 적은 한계 중 가압 · 탈압과 닿는 것
- [j] nairn2018_mpm_generalized_contact_adhesion_frictional_heating | 저자: 부착은 이력을 못 담는다 — *"cannot model history-dependent adhesion"* · *"If the surfaces overcome adhesion they will slide, but if the contact forces drop, they will re-adhere."*  결합이 깨지는 계면에는 맞지 않을 수 있다 | p.5 (카드 §5-6 · §15) | [본문] | 단계 6 (탈압) 에서 깨진 SE–SE 가 다시 붙는 문제로 이어진다
- [j] 같은 카드 | 저자: 물질이 셋 이상인 노드는 어림이고, 자기 접촉은 붙음뿐이며, 고르지 않은 격자는 더 고쳐야 한다 | p.2 · p.3 · p.7 (카드 §15) | [본문] | —
- [j] 같은 카드 | 카드: 떼는 힘이 판 속도 · 셀 크기 · 시간 간격에 매일 수 있다 — 우리 판 Mach (V/c_P) 0.01 로 갑자기 떼면 262 MPa 의 응력파가 생겨 MPa 급 N_a 를 덮고, 부착이 미치는 거리는 노드를 나누는 거리 (1.5–2.5 셀) 다 | 카드 §10-2 | [카드 산술 · 해석] | 시험으로 확인할 일 (카드 §10-3 의 시험 4)

## k — DEM 의 한계 (서지: Nairn, Bardenhagen & Smith, Comput. Part. Mech. 5, 285–296 (2018))
- [k] nairn2018_mpm_generalized_contact_adhesion_frictional_heating | **말 없음** ('discrete element' · 'DEM' 0 회).  대신 한 속도장 MPM 의 한계: *"But this “contact-for-free” feature can only model contact by stick conditions meaning surfaces move in the same velocity field when in contact but move independently when apart."* | p.1 (카드 §6-1 · §11) | [본문] | 우리 MPM 의 "닿으면 붙음" 을 말하는 제3자 문장

## l — 소성변형이 왜 어려운가 (서지: 같은 논문)
- [l] nairn2018_mpm_generalized_contact_adhesion_frictional_heating | **말 없음.**  HMX 에 항복 260 MPa 를 넣어 20 % 까지 눌렀을 뿐이고, 소성이 접촉에 주는 영향이나 비용을 논하지 않는다 | p.10 · Table 1 (카드 §11) | [본문] | 압력 · 응력 · 계산 시간 미기재

## m — 받아들일 통찰
- [m] nairn2018_mpm_generalized_contact_adhesion_frictional_heating | **한 속도장과 입자별 속도장을 한 식의 양 끝으로 놓는다.**  S_a = N_a = ∞ 면 *"as if they were one material"* (한 속도장), 0 이면 마찰만 있는 알갱이다 → 단계 3 에서 그 사이를 훑으면 누르는 힘이 붙음의 세기에 얼마나 매이는지 보이고, ∞ 끝은 U0 (접촉을 끈 것과 같은지) 의 정답이 된다.  우리 쪽 = 단계 3 · U0 | 식 12 · p.4 (카드 §10-2) | [카드 해석] | 압밀에서의 크기는 이 논문에 없다
- [m] 같은 카드 | **부착은 판과 벽부터 넣는다.**  상대가 강체 평면이면 v^c = 벽 속도 · m_red = m_a 이고 넓이도 격자 줄마다 dx² 라 속도장과 넓이 식이 필요 없다.  우리 쪽 = 후보 A′-0 | p.7 (카드 §10-2 · §12) | [본문] + [카드 해석] | 벽 부착의 시험은 없다
- [m] 같은 카드 | **응력을 넣은 접촉 법칙은 힘으로 되짚어 검산한다.**  이 논문의 부착 블록은 속도 그림에서는 거의 겹치지만 마찰력으로 보면 끝 무렵 넣은 값의 86 % 다.  우리 쪽 = U2 · U4 의 보고 칸 (마찰력 ÷ 넣은 값 · ΣA_c ÷ 참 넓이) | Fig. 3 · 5 (카드 §4-B · §9) | [판독 · 카드 산술] | —
- [m] 같은 카드 | **마찰 일을 보고하려면 시간 간격 사다리를 같이 낸다.**  역학이 되는 간격 (C ≤ 1) 이라도 마찰 일은 두 배 넘게 틀릴 수 있다 (PBX · C 0.2).  흐름 밖: 믹서 · 압연의 마찰 발열을 MPM 으로 볼 때 | Fig. 9 · p.10–11 (카드 §4-E) | [판독] | 저자의 처방 (2차 식) 만으로는 모자란다

## n — 논문 에이전트 후보
- [n] 19. Williams JG, Patel Y, Blackman BRK (2010) A fracture mechanics analysis of cutting and machining. Eng Fract Mech 77(2):293–308 (원문 참고 19 그대로) | f · 흐름 밖 (계면 저항 · 부착 측정) — S = S_a + μN 의 S_a 를 이 논문이 가져온 곳 (p.5 · 카드 §17) | papers/ · wishlist · 받을 목록에 'Blackman' 0 건 (이 카드뿐) → 카드 없음
- [n] 12. Nairn JA (2007) Numerical implementation of imperfect interfaces. Comput Mater Sci 40:525–536 (원문 참고 12 그대로) | f — 균열면에 접촉 · 불완전 계면을 넣은 앞선 논문 (p.7 · 카드 §17) | papers/ · wishlist · 받을 목록에 없음 → 카드 없음
- [n] 15. Pan XF, Xu AG, Zhang GC, Zhang P, Zhu JS, Ma S, Zhang X (2008) Three-dimensional multi-mesh material point method for solving collision problems. Commun Theor Phys 49:1129–1138 (원문 참고 15 그대로) | f · 단계 1 — 물체마다 격자를 두는 3D 판 (힘 방식이 낫다고 한 논문 · p.4 · 카드 §17) | papers/ · wishlist · 받을 목록에 없음 → 카드 없음
- (이미 목록에 있음) ref 13 Nairn 2013 = 받을 목록 47번 · ref 10 Lemiale 2010 = 46번 · ref 9 Huang 2011 = 받을 목록 (new132) 104번 · ref 11 Nairn 2003 = `wishlist.md` → 다시 올리지 않는다.

## 카드 문제
- 카드 문제 없음 (새 카드).  원문 문제는 카드 §14 에 13 항목: 결론이 바뀜 3 ("모두 아주 잘 맞았다" ↔ 정지 마찰 실패 · 부착 힘의 감소 / v½ 0.05 의 일치가 넣은 법칙의 해가 아님 / PBX 에서 2차 식의 이득은 약 2 배) · 값을 옮길 때 조심 10 (식 8 · 10 의 순서 · 식 23 · 28 · 54 · PBX 벽 속도 1 % ↔ 0.1 % 와 변형률 속도 · 뒤바뀐 마찰계수 · 안 적힌 블록 힘 · "C < 0.5" 의 뜻 · 진동 블록의 작은 미끄럼 · 기운 면 시험의 근거 · PBX 의 두께와 압력 · 위치식을 쓴 계산이 확인되지 않음) · 오타 묶음.
- 다른 카드에서 고칠 곳: 없음.
