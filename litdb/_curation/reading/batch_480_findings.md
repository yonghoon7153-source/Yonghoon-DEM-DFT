# 배치 480 정독 근거 (한 편 · 2026-12-30 · 소듐 이온전지 축 SIB-31)

대상: `yildirim2015_lif_naf_defect_thermodynamics_ion_migration_sei` · SIB-31 (주기 DFT · LiF · NaF 결정의 결함과 이온 이동 장벽 · 용매 없음)
서지: Handan Yildirim, Alper Kinaci, Maria K. Y. Chan, Jeffrey P. Greeley, *First-Principles Analysis of Defect Thermodynamics and Ion Transport in Inorganic SEI Compounds: LiF and NaF*, *ACS Appl. Mater. Interfaces* 7 (2015) 18985–18996 · DOI 10.1021/acsami.5b02904

계산만 — 자기 실험 0 · DEM 0 · MPM 0 · 가압 0.

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음.

## b — 탈압 때 되돌아오는 양과 측정법

이 배치에 없음.

## c — 항복·경도·크리프와 환산

이 배치에 없음.

## d — 단단한 입자와 무른 입자의 하중 분담·재밍

이 배치에 없음.

## e — 큰 변형에서 점접촉 법칙이 깨지는 범위와 대안

이 배치에 없음.

## f — MPM 접촉·강체 결합·해상도

이 배치에 없음.

## g — 2D → 3D 전이

이 배치에 없음.

## h — DEM 에서 FE · MPM 으로 넘긴 선례

이 배치에 없음.

## i — 복합 양극 (AM + SE) 의 압력별 기공

이 배치에 없음.

## j — 카드가 스스로 적은 한계 가운데 가압 · 탈압과 닿는 것

이 배치에 없음.

## k — DEM 의 한계

이 배치에 없음.

## l — 소성변형이 왜 어려운가

이 배치에 없음.

## m — 받아들일 통찰

- [m] `yildirim2015_lif_naf_defect_thermodynamics_ion_migration_sei` (Yildirim 외 2015 ACS Appl. Mater. Interfaces) | 전도도를 셈할 때 농도의 단위와 상수를 짝지어 되셈한다. 개수 농도 (cm⁻³) 면 σ = D c e²/k_BT, 몰 농도 (mol/cm³) 면 σ = D c F²/RT 다. 이 논문은 뒤의 식에 개수를 넣어 표 3 · 표 S1 의 0 이 아닌 64 칸이 모두 아보가드로 수만큼 크다 | 흐름 밖: 접촉망 · 결함 수송 계산 전반 | p.7 표 3 · p.8 식 6 · SI p.3 표 S1 · 카드 §4-3 | [카드 산술] | LiF ↔ NaF 의 비와 장벽은 그대로 선다
- [m] 같은 카드 | 전하 중성으로 페르미 준위를 풀었으면 짝으로 생기는 두 빈자리의 농도는 저마다의 형성 에너지로 이미 같다. 합을 다시 넣으면 두 번 줄인다. 표 3 의 빈자리 농도가 그림 3 과 13 (LiF) · 17 (NaF) 자리 다르고, 그림 쪽이면 주된 운반자가 두 결정 모두 음전하 양이온 빈자리로 바뀐다 | 흐름 밖: 결함 화학 계산 | p.3 식 2 · 3 · p.7 각주 · p.9 · 그림 3 · 카드 §4-4 | [카드 산술 · 카드 해석] | 저자는 표의 규칙을 각주와 p.9 에 밝혔고, LiF 의 주된 운반자를 p.7–8 은 빈자리, p.9 는 정전 유전율 판에서 끼인 Li⁺ 라고 적는다 (전자 몫 판에서는 끼인 Li⁺ 가 중요하지 않다고 함)
- [m] 같은 카드 | 전하를 띤 상자의 보정은 어떤 유전율을 넣느냐로 형성 에너지가 0.64 (LiF) · 0.49 (NaF) eV 움직인다. 하나를 고르지 말고 상자 크기를 셋 이상 바꿔 정한다 | 흐름 밖: SIB 트랙 물음 4 의 고체 쪽 · 결함 계산 전반 | p.3 · 4 · 6 · 그림 3 · S1 · 카드 §4-2 · §8 | [본문] · 차는 [카드 산술] | 저자의 크기 시험은 LiF 의 F 빈자리 하나 (216 ↔ 512 원자)
- [m] 같은 카드 | 'NaF 의 이동 장벽' 은 결함 · 전하 · 길을 함께 적어야 값이 하나가 된다: 양이온 빈자리 (−1) 1.08 · 끼인 Na⁺ 밀어내기 0.56 eV. 다른 계산 (`liu2026_sodium_sei_formation_interface_reactor_sampling_mlip` · 빈자리 전하 미기재) 은 0.74 eV 다 | 흐름 밖: SEI 속 이온 이동 | p.7 표 3 · 카드 §4-1 · §7-1 | [본문] | NaF 는 이 논문에 견준 실험이 없다 · 덩어리 결정만

## n — 논문 후보

- [n] Bauer, C. F.; Whitmore, D. H. Ionic Conductivity of Sodium fluoride. Phys. Status Solidi B 1970, 37 (2), 585−598. | NaF 의 전도도를 잰 실험 (원문 ref 61 · p.6) — NaF 이동 장벽의 실험값이 있는지 볼 자리 (카드 §12) | 카드 없음 확인 · 받을 목록에도 없음
- [n] Pan, J.; Cheng, Y.-T.; Qi, Y. General Method to Predict Voltage-Dependent Ionic Conduction in a Solid Electrolyte Coating on Electrodes. Phys. Rev. B 2015, 91 (13), 134116. | 같은 LiF 의 결함과 전도도 (원문 ref 57 · p.6) — 농도의 규칙과 단위를 견줄 자리 (카드 §12) | 카드 없음 확인 · 받을 목록에도 없음

## 카드 문제

없음. 원문 안의 어긋남은 카드 §9 의 일곱 줄에 적었다.
