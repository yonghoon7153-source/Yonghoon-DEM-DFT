# 배치 380 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-27 · 듀엣2 · N-296)

카드 = `kodama2020_single_particle_sulfide_se_insitu_xct_contact_ratio_sphericity` (원문 = 출판본 PDF 5 쪽 · Fig. 1–4 · Table 1 · 식 1–3 · 보충 자료 부르지 않음 · 크롭 31 = 그림 4 + 패널 8 + 표 1 + 식 3 + 근거 문단 15 · 판독 원자료 149 행).
서지 = Kodama M., Ohashi A., Hirai S., *In situ X-ray computational tomography measurement of single particle behavior of sulfide solid electrolyte under high-pressure compression*, J. Power Sources Advances 4 (2020) 100019, DOI 10.1016/j.powera.2020.100019.
⚠ 가루층을 누르며 그 속의 요오드 입자 (Li₆PS₅Cl₀.₅I₀.₅) 를 따라 본 실험이다 (두 판 사이의 낱알 압축 아님) · 75–150 µm · 누른 채 · 최대 106 MPa.  같은 저자의 앞 논문 (J. Power Sources 462, 228160) 과 다른 글이다.

---

## a — 순수 SE 압력별 기공
- [a] kodama2020_single_particle_… | 기공 숫자 · 진밀도 · 처음 밀도 없음.  가루층 변형만: LPSCl 0.285 (15.3) · 0.429 (31.6) · 0.499 (70.9) · 0.515 (90.9 MPa) | 카드 §4-A · p.2 Fig. 2a | [판독] | 누른 채 · 75–150 µm · 처음 상대밀도 상한 0.485 는 [카드 산술]

## b — 탈압 되돌아옴
이 배치에 없음 (압력을 빼지 않는다).

## c — 항복 · 경도 · 크리프
이 배치에 없음.  요오드 치환이 역학을 바꾸지 않는다는 말은 가루층 응력–변형으로만 받친다 (p.2 · 카드 §4-A).

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
이 배치에 없음.

## e — 점접촉 법칙의 큰 변형 한계와 대안
이 배치에 없음 (접촉 넓이만 보고 힘이 없다).

## f — MPM 접촉 · 해상도
이 배치에 없음.

## g — 2D → 3D
말 없음 (겉넓이 · 접촉은 3D 영상에서 셈).

## h — DEM 에서 FE · MPM 으로 넘긴 선례
이 배치에 없음.

## i — 복합 양극 압력별 기공
이 배치에 없음 (활물질 없음).

## j — 카드가 스스로 적은 한계 중 가압 · 탈압과 닿는 것
- [j] kodama2020_single_particle_… | 낱알의 힘–변위가 없어 U1 의 정답이 아니다 · 300 MPa 와 1 µm 는 자료 밖 · 접촉 비의 절대값은 판정 거리와 화소에 기댄다 | 카드 §0-A · §4-E · §15 | [카드 해석] | —
- [j] kodama2020_single_particle_… | "변형이 보이지 않는다" 는 두 입자의 사진 이야기이고, 카드의 그림자 넓이 (−4.6 ~ +4.0 %) 는 보는 방향 하나 · 배율 가정 아래의 값이다 (원 단면은 한 입자에서 +16 % · 안 빈틈이 닫힌 다른 입자는 +21 ~ +43 %) · 10 MPa 단면에 조각난 LPSCl 입자가 보이나 본문은 파쇄를 말하지 않는다 | p.3 · Fig. 1a (카드 §4-D · §7-3) | [본문] · [판독] | 언제 깨졌는지 모름

## k — DEM 의 한계
- [k] kodama2020_single_particle_… (Kodama 2020, J. Power Sources Adv. 4, 100019) | *"For a more realistic numerical simulation with DEM, the solid electrolyte should not be treated as a sphere and experimental validation of single particle behavior under high-pressure compression is necessary."* · *"the effect of initial particle shape should be considered; particles should not simply be assumed to be perfect spheres."* | p.1 · p.4 (카드 §11) | [본문] | 모양에 대한 말이고, 접촉 법칙 · 겹침의 한계는 말하지 않는다

## l — 소성변형이 왜 어려운가
말 없음.  관측만: *"cracks and hollows were generated on the particle surface due to plastic deformation caused by contact with adjacent particles"* (p.4 · 한 입자) [본문].

## m — 받아들일 통찰
- [m] 접촉 비는 분자 (닿은 넓이) 와 분모 (전체 겉넓이) 를 따로 싣는다 · 단계 0 · 7 · 근거 = 안쪽 빈틈이 닫혀 겉넓이가 0.67 배가 되면 닿은 넓이가 그대로여도 접촉 비가 1.5 배가 된다 (카드 §4-E · [카드 산술 · 부피 일정 전제])
- [m] 처음 값과 그 뒤의 기울기를 견줄 때는 첫 점을 두 번 쓰지 않는다 (맞춤 직선의 가운데 값을 쓴다) · 단계 4 의 분석 규칙 · 근거 = 잡음만으로도 음의 상관이 생긴다 (카드 §4-F · [카드 산술 · 전제])
- [m] 같은 압력에서도 입자마다의 접촉 비가 0.8–72 % 로 퍼진다 → 평균 하나가 아니라 분포로 싣는다 · 단계 4 · 근거 = Fig. 3a (카드 §4-B · [판독])

## n — 논문 에이전트 후보
- 없음 (쓸 만한 [8] Kato 2018 은 받을 후보 목록에 이미 있음).

## 카드 문제
- `taghikhani2025_electrochemomechanical_phase_field_fracture_assb_composite_cathode` L183 · L492: 그 논문이 "5 % void" 의 근거로 든 것은 이 논문 (JPS Advances 4, 100019) 인데 카드는 앞 논문 카드 (JPS 462, 228160) 와 견주고 그 이름을 적었다.  판단 (뒷받침 안 됨) 은 이 논문에서도 그대로다: 빈틈 분율 숫자도 복합 전극도 없다.
- `lin2024_…` L331 과 `ohashi2021_…` L365 의 "카드 없음" 은 이제 이 카드로 이을 수 있다.
