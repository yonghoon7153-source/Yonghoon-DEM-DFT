# 배치 437 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-30 · 듀엣3 · N-353)

카드 = `agrawal2026_uniaxial_vs_isostatic_pressing_nmc811_lpscl_bilayer_densification` (원문 = 출판사 PDF 16 쪽 + SI 13 쪽 · Fig. 1–3 · 번호 없는 식 · Fig. S1–S14 · Table S1–S4 · 크롭 48 = 그림과 표 21 + 패널 확대 4 + 식 3 + 근거 문단 20 · 판독 330 행 · 공개 원자료 없음).
서지 = Agrawal M., Serna Malmer M., Sadeqi-Moqadam M., Tran Q.-A., Zettl R., Hennige V., Rettenwander D., *Pressing Mode Determines Densification Uniformity and Dimensional Stability in Sulfide Solid-State Batteries*, Advanced Materials 2026, 0, e75998, DOI 10.1002/adma.75998.
⚠ 밀도는 모두 압력을 뺀 뒤의 기하 밀도 (g/cm³) 를 그림에서 읽은 것이다. 상대밀도와 진밀도는 원문에 없다. CUP · CIP = 냉간 일축 · 등방, WUP · WIP = 90 °C 일축 · 등방. 쪽 = 논문 쪽 (= PDF 쪽).

---

## a — 순수 SE 압력별 기공
- [a] agrawal2026_uniaxial_vs_isostatic_pressing_nmc811_lpscl_bilayer_densification | LPSCl + HNBR 2.5 wt% 분리막 한 층의 기하 밀도 0 · 100 · 200 · 300 · 600 MPa = 1.075 · 1.407 · 1.525 · 1.613 · 1.620 g/cm³ (뺀 뒤 · 3 min · 온간 일축으로 읽음) | Fig. 1l | [판독] ±0.01 | 기공률과 진밀도 없음. 이론 밀도를 1.611 (LPSCl 1.64) 로 두면 300 MPa 기공 ≈0 %, 1.827 (1.87) 로 두면 ≈12 % [카드 산술 · HNBR 0.96] — 랩 표준과 다른 문헌 값 (바인더 · 90 °C) · 판정하지 않는다
- [a] agrawal2026_uniaxial_vs_isostatic_pressing_nmc811_lpscl_bilayer_densification | 같은 분리막은 압력을 따라 옆으로 퍼진다: 반지름 5.00 → 5.22 mm (600 MPa · 넓이 +9 %). 저자는 일의 일부가 기공이 아니라 옆 흐름으로 간다고 푼다 (*"dissipated through lateral material flow"*) | p.5 · Fig. 1l | [판독] · [본문] | 오른쪽 축의 이름표가 5.15 를 건너뛰어 이름표대로 읽으면 5.27 이 된다 (두께로 되셈하면 고른 눈금 쪽이 맞음 [카드 산술])

## b — 탈압 되돌아옴
- [b] agrawal2026_uniaxial_vs_isostatic_pressing_nmc811_lpscl_bilayer_densification | 자기 측정 없음. 비슷한 압력으로 누른 HNBR 황화물 분리막의 *"about 7% to 10%"* 를 Heck 외 2026 에서 인용한다 | p.9 | [본문 · 인용] | 원 논문의 재료는 β-Li3PS4 + HNBR 이다 (`heck2026_densification_sulfide_se_binder_scalable` 6.7–10.4 %)
- [b] agrawal2026_uniaxial_vs_isostatic_pressing_nmc811_lpscl_bilayer_densification | 밀도와 단면은 뺀 뒤, 유한요소의 응력과 변형률은 누른 채다. 탈압은 풀지 않았다고 저자가 적는다 | p.13 | [본문] | 일축과 등방의 되돌아옴이 같은지 다루지 않는다 → 뺀 뒤 밀도 차에 섞였을 수 있다 [카드 해석]

## c — 항복 · 경도 · 크리프
이 배치에 없음 (측정 없음). 모델 입력으로 처음 항복 10 MPa · E 200 (양극) · 50 GPa (분리막) 가 있으나 다공층 연속체의 값이고, 양극의 200 GPa 는 NMC811 이차 입자의 문헌값이다 (Table S2 · p.12).

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
- [d] agrawal2026_uniaxial_vs_isostatic_pressing_nmc811_lpscl_bilayer_densification | 양극 한 층은 600 MPa 까지 반지름이 5.0 mm 그대로이고 밀도가 300 MPa 언저리에서 평평해진다. 저자는 *"the rigid NMC811 particles form a load-bearing framework"* 로 푼다 | p.4 · Fig. 1k | [본문] · [판독] | 하중 몫의 숫자 없음 · 반지름 축이 0–5.5 mm 라 0.02 mm 아래는 안 보인다

## e — 점접촉 법칙의 큰 변형 한계와 대안
이 배치에 없음.

## f — MPM 접촉 · 해상도
이 배치에 없음.

## g — 2D → 3D
- [g] agrawal2026_uniaxial_vs_isostatic_pressing_nmc811_lpscl_bilayer_densification | 단면 기공은 2D 넓이 % (ImageJ 문턱) 이고 3D 로 옮기는 말은 없다. 한 층 양극 (온간 일축 600 MPa) 의 기하 기공 18–23 % [카드 산술 · 문헌 진밀도] 에 견줘 두 층 양극의 사진 기공은 가운데 5.1 % 다 | p.11 · Fig. S4 | [본문] · [판독] | 시료가 다르고 문턱이 큰 기공만 세는 것으로 보인다 [카드 해석]

## h — DEM 에서 FE · MPM 으로 넘긴 선례
이 배치에 없음 (입자 계산 없이 실험 압축 곡선을 연속체 구성식에 바로 넣는다 · p.12).

## i — 복합 양극 압력별 기공
- [i] agrawal2026_uniaxial_vs_isostatic_pressing_nmc811_lpscl_bilayer_densification | 두 층 (양극 + 분리막) 기하 밀도, 상온 100 · 200 · 350 MPa: CUP 1.438 · 1.484 · 1.534, 옆 막은 CUP 1.522 · 1.582 · 1.634, CIP 1.592 · 1.642 · 1.691 g/cm³ | Fig. 1m | [판독] ±0.004 · 뺀 뒤 | 상대밀도로 못 바꾼다 (진밀도 · 층 두께비 · Al 박 포함 여부 없음) · 반복 수 없음
- [i] agrawal2026_uniaxial_vs_isostatic_pressing_nmc811_lpscl_bilayer_densification | 90 °C 100 · 300 · 600 MPa: WUP 1.683 · 1.771 · 1.787, WIP 1.705 · 1.853 · 1.912 g/cm³. 옆을 막은 WUP 는 WUP 와 거의 같다 (600 MPa 1.789) | Fig. 1n | [판독] ±0.004 · 뺀 뒤 | 50–150 MPa 의 차 1–3 % 는 게이지 분해능 (1 µm) 의 몇 배뿐
- [i] agrawal2026_uniaxial_vs_isostatic_pressing_nmc811_lpscl_bilayer_densification | 양극 한 층 (70 : 26 : 3 : 1 wt) 0 · 100 · 300 · 600 MPa = 1.396 · 2.083 · 2.437 · 2.490 g/cm³ → 상대밀도 46 / 43 · 69 / 65 · 81 / 76 · 82 / 77 % (LPSCl 1.64 / 1.87) | Fig. 1k | [판독] · [카드 산술 · NMC 4.8 · C65 1.9 · HNBR 0.96 — 이 논문 밖의 값] | 온간 일축으로 읽음 · 뺀 뒤
- [i] agrawal2026_uniaxial_vs_isostatic_pressing_nmc811_lpscl_bilayer_densification | 단면 기공 가장자리 / 가운데 (넓이 %): 양극 WUP 8.3 / 5.1 · 옆 막은 WUP 5.3 / 4.0 · WIP 3.0 / 2.9, 분리막 9.3 / 1.2 · 5.7 / 1.0 · 0.5 / 0.5 | Fig. S4g,h | [판독] ±0.1 | 막대마다 보이는 사진 한 장 · 평균에 쓴 장수 안 적힘 · 오차 막대 없음 · 압력 안 적힘

## j — 카드가 스스로 적은 한계 중 가압 · 탈압과 닿는 것
- [j] agrawal2026_uniaxial_vs_isostatic_pressing_nmc811_lpscl_bilayer_densification | 옆을 막은 일축의 다이는 12 mm, 전극은 10 mm 로 적혀 있어 옆이 어디까지 막혔는지 모른다. 저자도 분리막 가장자리의 남은 기공을 *"incomplete lateral confinement"* 로 돌린다 | p.11 · Fig. 1 캡션 · SI 주 3 | [본문] | 12 mm 로 떴는지, 압력을 어느 넓이로 나눴는지 적혀 있지 않다. 펀치 (12 mm) 넓이 기준이면 10 mm 시료에는 1.44 배가 걸려 상온 등방 ÷ 옆 막은 일축은 1.035–1.046 이 아니라 ≈1.05–1.06 이다 (명목 100–250 MPa) [카드 산술]
- [j] agrawal2026_uniaxial_vs_isostatic_pressing_nmc811_lpscl_bilayer_densification | 유한요소의 등방은 윗면 X · 옆면 3X 의 변위 (반지름 300 · 두께 100 µm) 라 세 방향 변형률이 같다. 실물은 옆 치수를 지킨다 | Table S3 · p.3 · p.13 | [본문] · [카드 산술] | 저자는 이 차를 말하지 않는다
- [j] agrawal2026_uniaxial_vs_isostatic_pressing_nmc811_lpscl_bilayer_densification | 등방 시료는 한쪽이 금속판에 붙은 채 눌렸고, 예압을 했는지는 말이 없다 | p.11 · Fig. S9 | [본문] | 판 쪽과 고무 쪽의 차를 본 자료 없음

## k — DEM 의 한계
- [k] agrawal2026_uniaxial_vs_isostatic_pressing_nmc811_lpscl_bilayer_densification (Agrawal 외 2026, Adv. Mater. e75998) | 말 없음 (DEM 을 다루지 않는다)

## l — 소성변형이 왜 어려운가
- [l] agrawal2026_uniaxial_vs_isostatic_pressing_nmc811_lpscl_bilayer_densification (Agrawal 외 2026, Adv. Mater. e75998) | 등방을 변위로 건 까닭: *"Displacement-controlled loading was adopted to improve numerical stability during nonlinear plastic deformation"*. 얇은 층은 *"numerical conditioning difficulties"* 를 부른다 | p.12–13 | [본문] | 연속체 유한요소의 말이고 입자 계산의 말이 아니다

## m — 받아들일 통찰
- [m] 등방 팔을 넣을 때 옆 경계를 둘 (세 축 압력 제어 · 옆 치수를 지킴) 로 나눠 돌린다 · 단계 5 · 근거 = 얇은 시트의 실물은 옆 치수를 지키고 (p.3 [본문] · 사진), 세 방향으로 고르게 줄면 지름이 0.875 배가 된다 (밀도 1.28 → 1.91 · [카드 산술])
- [m] 가압 방식의 결과는 절대 밀도가 아니라 같은 압력의 비로 견준다: 상온 100–350 MPa 등방 ÷ 옆 막은 일축 1.04–1.06 (인쇄된 압력 그대로면 1.035–1.046 · 압력이 12 mm 펀치 넓이 기준이면 명목 100–250 MPa 에서 ≈1.05–1.06) · 단계 0 · 단계 5 · 근거 = Fig. 1m [판독] · 뺀 뒤 · 옆 막힌 정도와 압력의 기준 넓이 미확인
- [m] 가로 주기 침대의 결과에는 "가운데 값" 이라는 표지를 단다. 자유 가장자리의 띠는 두 층 두께의 2–3 배다 · 단계 5 · 근거 = p.6 [본문] 150–200 µm · Fig. S5 두께 72–77 µm [판독]. 다만 넓이의 6–8 % 뿐이라 평균 밀도의 차는 안쪽에도 있어야 한다 [카드 산술]
- [m] 누르고 나서 바깥 0.2–0.3 mm 를 잘라 낸 일축 셀을 견주면 "가장자리가 단락을 부른다" 를 바로 가른다 · 흐름 밖: 실험 · 근거 = 저자의 제안 (p.10 [본문]) 이고 시험은 없다

## n — 논문 에이전트 후보
- [n] R. D. Carneim and G. L. Messing, "Response of Granular Powders to Uniaxial Loading and Unloading," Powder Technology 115, no. 2 (2001): 131–138 (원문 ref 32) | b · c — 바인더 과립의 하중과 제하 | 카드 없음 확인
- [n] M. Reiterer, T. Kraft, U. Janosovits, and H. Riedel, "Finite Element Simulation of Cold Isostatic Pressing and Sintering of SiC Components," Ceramics International 30, no. 2 (2004): 177–183 (원문 ref 10) | M0 — 등방 가압 유한요소의 경계조건 선례 | 카드 없음 확인
- [n] S. J. Glass and K. G. Ewsuk, "Ceramic Powder Compaction," MRS Bulletin 22, no. 12 (1997): 24–28 (원문 ref 7) | a · i — 세 단계 치밀화와 다이 벽 마찰의 바탕 | 카드 없음 확인

## 카드 문제
- 새 카드의 원문 문제는 카드 §14 에 있다: 결론 (의 세기) 이 바뀜 4 (가장자리 → 단락을 가르는 자료 없음 · 밀도 차가 사진 기공으로 설명되지 않음 · 구속 시험의 막힌 정도와 압력의 기준 넓이 미확인 · 전이 압력의 잣대) · 값을 옮길 때 조심 11 (반지름 축 이름표 · 막대그림의 압력 · Table S4 의 힘 열 · 전단이 빠진 소성 변형률 식 · 모델 입력의 출처 따위) · 오타 수준 한 묶음.
- 다른 카드에서 본 것: `schuster2026_cip_wip_lpscl_separator_pore_connectivity_dendrite` 의 참고 (18) 줄이 이 논문을 "litdb 카드 없음" 으로 적고 있다 (이제 있음). 그 카드가 (18) 인용으로 옮긴 "HNBR 시트는 취화 없음" 은 이 출판본과 SI 에서 해당 낱말을 찾지 못했다.
