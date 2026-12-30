# 배치 495 정독 근거 (한 편 · 2026-12-31 · 소듐 이온전지 축 SIB-46)

대상: `chayambuka2022_sib_physics_based_model_part2_validation` · SIB-46 (하드카본 ∥ NVPF 소듐 셀의 등온 P2D 모형 · 2부)
서지: Chayambuka, Mulder, Danilov, Notten, *Physics-based modeling of sodium-ion batteries part II. Model and validation*, *Electrochim. Acta* 404 (2022) 139764 · DOI 10.1016/j.electacta.2021.139764

소듐 온 셀의 방전을 푼 연속체 모형이다. SEI 의 반응 · 저항 · 녹는 항은 없다 — DEM 0 · MPM 0 · 가압 0. 질문 a–l 은 이 배치에 없다 (소듐 축).

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음 (소듐 축).

## b — 탈압 때 되돌아오는 양과 측정법

이 배치에 없음 (소듐 축).

## c — 항복·경도·크리프와 환산

이 배치에 없음 (소듐 축).

## d — 단단한 입자와 무른 입자의 하중 분담·재밍

이 배치에 없음 (소듐 축).

## e — 큰 변형에서 점접촉 법칙이 깨지는 범위와 대안

이 배치에 없음 (소듐 축).

## f — MPM 접촉·강체 결합·해상도

이 배치에 없음 (소듐 축).

## g — 2D → 3D 전이

이 배치에 없음 (소듐 축).

## h — DEM 에서 FE · MPM 으로 넘긴 선례

이 배치에 없음 (소듐 축).

## i — 복합 양극 (AM + SE) 의 압력별 기공

이 배치에 없음 (소듐 축).

## j — 카드가 스스로 적은 한계 가운데 가압 · 탈압과 닿는 것

이 배치에 없음 (소듐 축).

## k — DEM 의 한계

이 배치에 없음 (소듐 축).

## l — 소성변형이 왜 어려운가

이 배치에 없음 (소듐 축).

## m — 받아들일 통찰

- [m] `chayambuka2022_sib_physics_based_model_part2_validation` (Chayambuka et al. 2022 Electrochim. Acta) | 식 1–32 와 표 A1 에 SEI 의 반응 · 저항 · 녹는 항이 하나도 없다. 부반응 전류가 더해질 자리는 식 13, 막 저항은 식 7, 녹은 종은 식 17 · 18 이다. 식 14 의 겉넓이는 매끈한 구라 하드카본 1 g 에 0.44 m² 뿐이다 (카드 산술) → 물음 1 · 4 의 값을 넘기려면 항과 겉넓이부터 새로 정한다 | 흐름 밖: SIB 표 ⑤ | 식 7 · 13 · 14 · 17 · 표 A1 · 카드 §3-2 · §3-4
- [m] 같은 카드 | 1부의 잰 값을 그대로 넣은 모형이 아니다. 하드카본 · NVPF 의 D 와 k 에 2.07 · 6.0 · 3.70 · 5.0 배를 곱했고 (figure-read ≈ · 판독), 표 A1 의 일곱 값과 전해질의 D₂ 도 맞췄다. 1부 [27] 이라 적힌 줄 가운데 다섯은 1부의 인쇄값과 다르거나 1부에 없다 (까닭 없음) → 매개변수 표를 옮길 때 '적힌 출처' 를 원전에서 다시 연다 | 흐름 밖: SIB 표 ⑤ | 표 A1 · 그림 A1–A3 · 1부 표 1 · 2 · 카드 §3-3
- [m] 같은 카드 | 전지에 맞춘 액체 확산 계수는 전해질의 물성이 아니다. 1 M 에서 AEM 값의 0.22 배이고 (figure-read ≈ · 판독), 원문이 쓴 묽은 용액 이론 안에서 그대로 둔 κ · t₊ 와 0.18–0.53 배로 어긋난다 (AEM 의 D₂ 는 6–18 % 로 맞음 · 카드 산술) → MD 는 κ · D₂ · t₊ 를 한 벌로 내고, 견줄 상대는 맞춘 선이 아니라 AEM 의 값으로 고른다 (D₂ 의 실험값은 이 글에 없음) | 흐름 밖: SIB 물음 2 의 확산 · 전도 | 그림 A3 · p.17 · 카드 §4-2 · §4-3
- [m] 같은 카드 | 전해질이 바닥난다는 결론은 맞춘 D₂ 에 걸려 있다. 되셈으로 12 A/m² 의 최저 농도는 D₂ 를 AEM 값으로 되돌리면 124 → 804 mol/m³ 인데 용량은 2.15 → 2.16 mAh 로 그대로다. 되셈의 용량은 하드카본의 D 에 크게 걸리고 (반으로 1.66 · 두 배로 2.37 mAh), D₂ 에는 맞춘 값의 0.7 배 아래에서 크게 걸린다 (0.6 배 1.77 · 반으로 1.37–1.57 mAh). 저자 쪽 근거로는, 다른 값을 그대로 두면 낮은 D₂ 라야 3 C 의 용량 손실이 나온다. 되셈은 원문의 3.7 mol/m³ 와 양극 전위의 계단을 못 되살린다 (모두 카드 산술) | 흐름 밖: SIB 표 ⑤ | p.9 · p.14 · 그림 5 · 카드 §4-4 · §4-5
- [m] 같은 카드 | 인쇄된 식을 그대로 코드에 옮기지 않는다. 식 6 의 F 는 빼고 (단위와 그림 S2c 가 함께 가리킴), 식 17 · 18 의 왼쪽에는 기공을 넣고 (그림 S2a 의 처음 5 분), 식 29 · 30 의 넓이는 뺀다. 교환 흐름이 평균 농도로 된 꼴이라 k 를 흔한 P2D 식으로 옮길 때 √c_ref 를 곱한다 (모두 카드 산술) | 흐름 밖: 연속체 논문의 값을 옮기기 전 점검 | 식 5–7 · 17 · 29 · 30 · 카드 §3-4 · §9 ⑩–⑭

## n — 논문 에이전트 후보 (원문 참고문헌 목록 그대로 · litdb 카드 없음 — papers/ 목록 · wishlist · 받을 목록 47 편 12-31 확인)

- [n] [39] K. Chayambuka, R. Cardinaels, K.L. Gering, L.H.J. Raijmakers, G. Mulder, D.L. Danilov, P.H.L. Notten, An experimental and modeling study of sodium-ion battery electrolytes, J. Power Sources 516 (2021), doi: 10.1016/j.jpowsour.2021.230658. | m (NaPF₆ EC:PC 의 κ · D₂ · t₊ 의 원전)
- [n] [40] D. Danilov, P.H.L. Notten, Mathematical modelling of ionic transport in the electrolyte of Li-ion batteries, Electrochim. Acta 53 (2008) 5569–5578, doi: 10.1016/j.electacta.2008.02.086. | m (식 15 와 D₂ 의 정의)
- [n] [34] K. Chayambuka, G. Mulder, D.L. Danilov, P.H.L. Notten, Determination of state-of-charge dependent diffusion coefficients and kinetic rate constants of phase changing electrode materials using physics-based models, J. Power Sources Adv. 9 (2021) 100056, doi: 10.1016/j.powera.2021.100056. | m (그림 A1 · A2 의 점을 낸 방법 · k 의 단위와 식의 꼴 · 1부 카드의 후보와 같음)

## 카드 문제

새 카드다. 원문 문제 스물넷은 카드 §9 (결론을 좁혀 읽을 것 ①–④ · 값을 옮길 때 조심 ⑤–⑮ · ㉔ · 오타 수준 ⑯–㉓). 1부 (45번) 와 값이 다른 줄은 카드 §3-3. 다른 카드의 틀린 곳은 없다.
