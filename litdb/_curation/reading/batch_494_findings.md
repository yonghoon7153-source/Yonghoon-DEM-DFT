# 배치 494 정독 근거 (한 편 · 2026-12-31 · 소듐 이온전지 축 SIB-45)

대상: `chayambuka2022_sib_physics_based_model_part1_parameters` · SIB-45 (하드카본 ∥ NVPF 소듐 셀 모형의 입력값을 실험으로 뽑은 1부)
서지: Chayambuka, Jiang, Mulder, Danilov, Notten, *Physics-based modeling of sodium-ion batteries part I: Experimental parameter determination*, *Electrochimica Acta* 404 (2022) 139726 · DOI 10.1016/j.electacta.2021.139726

**소듐** 셀의 전기화학 실험과 모형 맞춤이다 — DEM 0 · MPM 0 · 가압 0. 질문 a–l 은 이 배치에 없다 (소듐 축).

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

- [m] `chayambuka2022_sib_physics_based_model_part1_parameters` (Chayambuka et al. 2022 Electrochim. Acta) | 모형 입력값은 줄마다 출처를 단다. 이 논문에서 잰 값은 두께 · 반지름 · 전위 곡선 · 첫 전압 떨어짐이고, 밀도는 문헌, 기공은 제조사, 분리막은 데이터시트, 고체 확산 계수와 속도 상수는 GITT 에 반쪽 셀 P2D 모형을 맞춘 값이다. SEI 의 반응 · 두께 · 저항 · 녹는 항과 전해질의 이동 물성은 없다 | 흐름 밖: SIB 표 ⑤ | 표 1 · 2 · p.3 · p.8 · p.10 · 카드 §3-3
- [m] 같은 카드 | 모형의 고체 확산 계수를 계산한 뛰는 장벽과 견주기 전에 셋을 맞춘다: 화학 확산 ↔ 자기 확산 (하드카본의 EMF 로 셈한 열역학 인자 2–18), 반지름의 정의 (부피로 무게를 주면 하드카본 1.9 배 · NVPF 2.8 배), 온도 (열 배 = 0.059 eV · 25 °C). 모두 카드 산술이고 그림 3 · 10a 의 판독이 들었다 | 흐름 밖: DFT · MLIP 값을 연속체 모형에 넣을 때 | 그림 3 · 10 · 카드 §3-4
- [m] 같은 카드 | 확산이 어디서 막히는지는 D 가 아니라 D/R² 로 본다. 저자의 1 h ↔ 2 h (하드카본 ↔ NVPF) 는 저자가 밝힌 대로 방전 뒤쪽의 값이고, 같은 구간의 점을 평균해도 1.0 ↔ 2.2 h 로 저자가 맞다. 방전 앞쪽 절반에서는 2.3 ↔ 0.42 h 로 하드카본이 더 느리다 (figure-read ≈ · 카드 산술). 구간이 다른 인쇄된 평균끼리 견주지 않는다 | 흐름 밖: SIB 표 ⑤ | p.10–11 · 카드 §4-2 · §9 ①
- [m] 같은 카드 | 하드카본의 율 한계를 반쪽 셀로 말하지 않는다. 자름 전압이 셀 전압이면 Na 금속과 전해질의 몫이 든다 (저자가 p.4 에 적음). 같은 0.2 mA 에서 반쪽 셀 125 ↔ 온 셀 177 mAh/g, EMF 와의 차 160 ↔ 16 mV 다 (같은 구간 6–79 mAh/g 의 평균 · figure-read ≈ · 판독 · 카드 산술). 율에 따라 용량이 23 % 줄어드는 것은 본문 반쪽 셀의 자료이고, SI 그림 S3 의 곡선은 C/17 에서도 줄지 않는다 | 흐름 밖: 소듐 반쪽 셀 자료를 읽을 때 | p.7 · p.11 · 그림 6 · 11 · 카드 §4-3
- [m] 같은 카드 | 세 극 온 셀의 화성 곡선을 회끼리 빼면 첫 회에만 드는 전하를 하드카본의 전위마다 얻는다. 그림 S4c 로는 1.2 V 언저리에서 쌓이기 시작해 1.1 V 까지 5, 1.0 V 까지 11, 0.2 V 까지 27 mAh/g 이다 (vs Na 기준 전극 · figure-read ≈ · 판독 · 카드 산술). 저자는 말하지 않은 자료이고, 갇힌 Na 와 불순물의 환원이 섞였을 수 있어 SEI 의 양으로 읽지 않는다 | 흐름 밖: SIB 물음 1 의 대조 자료 | SI 그림 S4c · 카드 §4-4

## n — 논문 에이전트 후보 (원문 참고문헌 목록 그대로 · litdb 카드 없음 — papers/ 목록 · wishlist · 받을 목록 47 편 12-31 확인)

- [n] [33] K. Chayambuka , G. Mulder , D.L. Danilov , P.H.L. Notten , Determination of state-of-charge dependent diffusion coefficients and kinetic rate constants of phase changing electrode materials using physics-based models, J. Power Source. Adv. 9 (2021) 100056. | m (D 와 k 를 뽑은 절차 · 속도 식)
- [n] [40] R. Dugas , B. Zhang , P. Rozier , J.M. Tarascon , Optimization of Na-Ion battery systems based on polyanionic or layered positive electrodes and carbon anodes, J. Electrochem. Soc. 163 (2016) A867–A874. | m (하드카본의 SEI 봉우리 0.9 V · 첫 비가역 62 mAh/g 의 출처)
- [n] [56] E. Irisarri , A. Ponrouch , M.R. Palacin , Review—hard carbon negative electrode materials for sodium-ion batteries, J. Electrochem. Soc. 162 (2015) A2476–A2482. | m (비가역 용량을 갇힌 Na 로 돌린 근거)
- [n] [37] J. Conder , C. Villevieille , How reliable is the Na metal as a counter electrode in Na-ion half cells? Chem. Commun. 55 (2019) 1275–1278. | m (반쪽 셀 자료를 읽을 때 Na 금속의 몫)

## 카드 문제

새 카드다. 원문 문제 열세 묶음은 카드 §9 (결론을 좁혀 읽을 것 ①–③ · 값을 옮길 때 조심 ④–⑫ · 오타 수준 ⑬). 2부 (46번) 와 값이 다른 줄은 카드 §7-1. 다른 카드의 틀린 곳은 없다.
