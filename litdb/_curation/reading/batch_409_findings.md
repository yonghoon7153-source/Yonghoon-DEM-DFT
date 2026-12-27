# 배치 409 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-28 · 듀엣2 · N-325)

카드 = `castellanos2005_interparticle_forces_bulk_behaviour_dry_fine_powders_review` (원문 = 114 쪽 총설 · SI 없음 · 크롭 118 = 그림 71 + 표 4 + 식 23 + 근거 문단 20 · 판독 `digitized.csv` 878 행).
서지 (k · l 인용용) = Castellanos A., *The relationship between attractive interparticle forces and bulk behaviour in dry and uncharged fine powders*, Advances in Physics 54 (2005) 263–376.
재료 = 고분자 토너. 고체전해질 · 활물질 · 이산요소 계산은 없다.

---

## a — 순수 SE 압력별 기공
이 배치에 없음 (토너의 고체 분율 0.33–0.45 는 1 kPa 의 값 · Fig. 61).

## b — 탈압 되돌아옴
- [b] castellanos2005_interparticle_forces_bulk_behaviour_dry_fine_powders_review | 상용 토너 CLC700 을 피스톤으로 누르고 뺄 때 200 → 54 kPa 에서 변형 0.0406 → 0.0373 (쌓인 변형의 약 8 %), 132 → 57 kPa 에서 약 4 % | 카드 §2 · p.320 Fig. 27 | [판독 + 카드 산술] | 고분자 · 0 까지 내리지 않음 · 유지 시간과 변형의 정의가 적혀 있지 않음 · 저자는 재현성이 나쁜 예로 실음

## c — 항복 · 경도 · 크리프
- [c] castellanos2005_interparticle_forces_bulk_behaviour_dry_fine_powders_review | H ≃ 2.8Y (완전 소성), 소성이 시작하는 평균 압력 약 1.1Y; 토너 인장 항복 100 · 50 MPa → 경도 280 · 140 MPa (그림에는 300 · 150) | 카드 §2 · 3-2 · p.293–295 · 301–303 | [본문] | 재는 법 없음 · 저자는 경도가 재료 상수가 아니라고 적음 (p.294)
- [c] 같은 카드 | 누르고 있던 시간이 약 10 분 → 하루 안팎이면 인장 항복 응력이 1.35–1.86 배 | 카드 §2 · p.334 Fig. 39 | [판독 + 카드 산술] | 접촉의 점소성이라는 것은 저자의 풀이 (*"suggesting"*)

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
이 배치에 없음 (덩어리들이 닿아 굳는 고체 분율 0.21–0.34 는 토너 한 종의 값 · 표 4 · p.362).

## e — 점접촉 법칙의 큰 변형 한계와 대안
- [e] castellanos2005_interparticle_forces_bulk_behaviour_dry_fine_powders_review | 점착 탄소성 접촉의 떼는 힘: 식 85 (누른 힘의 제곱근) · 식 86 (자기 인력을 더함) · 저자의 수치 모형 (식 94–98). 맞춘 값은 없고 E · H · w · R 넷을 골랐다 | 카드 §3-3 · 3-4 · p.296–312 | [본문] | 떨어질 때의 접촉이 눌린 접촉보다 훨씬 작은 극한 · 식 86 은 누르는 동안의 인력을 뺌 · 큰 변형 구간에서는 접촉 역학의 어림이 서지 않는다고 적음 (p.294)

## f — MPM 접촉 · 해상도
이 배치에 없음.

## g — 2D → 3D
- [g] castellanos2005_interparticle_forces_bulk_behaviour_dry_fine_powders_review | 접촉 방향의 치우침이 2D 모의에서 힘을 약 10 % 줄이고, 3D 에서도 *"Hopefully this correction will not be much higher"* | 카드 §10 · p.361 | [본문] | 바람을 적은 문장이고 3D 자료는 없음

## h — DEM 에서 FE · MPM 으로 넘긴 선례
이 배치에 없음.

## i — 복합 양극 압력별 기공
이 배치에 없음.

## j — 스스로 적은 한계 중 가압 · 탈압과 닿는 것
- [j] castellanos2005_interparticle_forces_bulk_behaviour_dry_fine_powders_review | 응력 → 접촉 힘 (Rumpf 식) 에서 힘 사슬을 뺀 것이 *"a serious drawback"*, 견줌은 *"at most semiquantitative"* | 카드 §3-8 · p.361 · 365 | [본문] | 고체 분율 0.2–0.5 의 식

## k — DEM 의 한계
- [k] castellanos2005_interparticle_forces_bulk_behaviour_dry_fine_powders_review (Castellanos 2005 Adv. Phys. 54, 263) | **DEM 에 대한 말 없음** (이산요소 계산이 없는 총설). 가까운 문장: 낱입자 동역학에 바탕을 둔 모형은 점착 미분체의 소성 흐름에 *"not applicable"* | 카드 §10 · p.270 | [본문] | 덩어리로 움직인다는 흐름 이야기이고 큰 변형 압밀의 한계가 아님

## l — 소성변형이 왜 어려운가
- [l] castellanos2005_interparticle_forces_bulk_behaviour_dry_fine_powders_review (Castellanos 2005 Adv. Phys. 54, 263) | 점착 탄소성 구간에서는 *"Neither the stress tensor, nor the load-area curve, are known"*; 풀 때는 부분 소성 흐름 · 탄성 응력의 풀림 · 줄어드는 인력을 함께 풀어야 해 완전한 해가 없다. 우회 = 비점착 탄소성 압력 분포 + JKR 의 당기는 압력, 풀 때는 탄성으로 가정 (돌기 하나) | 카드 §10 · p.285 · 308–310 | [본문] | 맞춘 값 없음 · 고른 입력 넷 · 검증은 토너 셋의 AFM (흩어짐 큼) · 계산 비용은 적혀 있지 않음

## m — 받아들일 통찰
- [m] castellanos2005_interparticle_forces_bulk_behaviour_dry_fine_powders_review | **본드 수에는 힘의 종류 · 앞 계수와 z₀ · 반지름 · 분모를 함께 적는다**: 이 총설의 입력으로 셈해도 같은 토너 (TA005) 가 식에 따라 270–1900 으로 갈리고, 그림의 15,000 은 덩어리 기억을 넣은 유효값이다. 흐름 밖: 믹서 DEM 의 본드 수 표 | 카드 §4-1 | [판독 + 카드 산술] | 토너 하나의 말
- [m] 같은 카드 | **눌린 접촉의 점착 검산식**: 작은 하중에서 떼는 힘 ∝ √(누른 힘)·H^−1.5. 후보 C · C′ · U3 | 식 85 · 카드 §3-3 · 13 | [본문] | 이 식을 넣으면 연화한 E 만큼 떼는 힘이 작아짐 (지금 덱의 점착식은 응집 에너지 밀도를 그대로 두면 거꾸로 커짐 · 카드 §7-2)
- [m] 같은 카드 | **AFM 은 누른 힘을 단계로 바꾸고 가운데값과 평균을 함께 적는다**: 이 자료에서 두 값이 1.0–2.0 배 다르다. 흐름 밖: SE 탐침 AFM | Fig. 14 · 64 · 카드 §4-4 | [판독] | 토너 하나의 말
- [m] 같은 카드 | **앞서 눌린 이력이 덩어리로 남는다**: 30 kPa 로 눌렀던 상용 토너는 거품으로 띄워도 덩어리가 입자 약 320 개 (보통 96). 단계 4 의 출발 상태 · 믹서 DEM 의 넣는 상태 | p.358 | [본문] | 토너

## n — 논문 에이전트 후보
- [n] D. Maugis and H.M. Pollock, Acta Metall. 32 1323 (1984). (원문 참고 8 그대로) | e · l — 소성으로 눌린 점착 접촉의 원전 · 식 86 의 앞 꼴 | litdb 확인: `papers/` 파일 목록 · grep 'Maugis' · 'Pollock' → 카드 없음
- [n] M.A.S. Quintanilla, A. Castellanos and J.M. Valverde, Phys. Rev. E 64 031301 (2001). (원문 참고 116 그대로) | c · e — 가루 시험에서 접촉 힘과 그 시간 의존을 낸 앞 논문 | litdb 확인: grep 'Quintanilla' → 카드 없음 (같은 저자의 2006 AIChE 논문이 `deng2021_…` 의 인용 목록에만 있음)
- [n] A. Castellanos, J.M. Valverde and M.A.S. Quintanilla, Phys. Rev. Lett. 94 075501 (2005). (원문 참고 155 그대로) | a (방향) — 점착 가루의 압축 지수 ↔ 본드 수의 원 논문 | litdb 확인: grep '075501' → 카드 없음
- [n] L. Massimilla and G. Donsi, Powder Tech. 15 253 (1976). (원문 참고 2 그대로) | 흐름 밖 — 갈아 만든 입자의 돌기 크기 0.2 µm 의 출처 (본드 수의 반지름) | litdb 확인: grep 'Massimilla' → 카드 없음

## 카드 문제
- 새 카드라 카드 문제는 없다. 원문 문제는 카드 §12 에 무게별로 적었다 (결론이나 쓰임이 바뀜 1 · 값을 옮길 때 조심 10 · 오타 수준 6).
- `tripathi2027_…` 233 · 390 줄과 `capece2015_…` 364 줄의 "카드 없음" 은 이 카드로 낡았다. 세 카드 (`deng2021_…` 321 줄 포함) 가 이 논문을 부른 말 (본드 수의 정의 · 리뷰) 은 원문과 맞다.
