# 배치 407 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-28 · 듀엣2 · N-323)

카드 = `yang2005_dry_particle_coating_flowability_cornstarch_silica_guest_size` (원문 = 본문 13 쪽 (인쇄 p.21–33) · SI 없음 · 크롭 48 = 그림 16 + 표 3 + 식 10 + 근거 문단 19 · 판독 원자료 123 행).
서지 (k · l 인용용) = Yang J., Sliva A., Banerjee A., Dave R. N., Pfeffer R., *Dry particle coating for improving the flowability of cohesive powders*, Powder Technology 158 (2005) 21–33, DOI 10.1016/j.powtec.2005.04.032.
재료 = 옥수수 전분 (약 15 µm) + 실리카 (이름값 20 nm–2.25 µm).  전지 재료 · 압밀 · 입자 계산은 없다.

---

## a — 순수 SE 압력별 기공
이 배치에 없음.

## b — 탈압 되돌아옴
이 배치에 없음.

## c — 항복 · 경도 · 크리프
이 배치에 없음.

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
이 배치에 없음.

## e — 점접촉 법칙의 큰 변형 한계와 대안
이 배치에 없음.

## f — MPM 접촉 · 해상도
이 배치에 없음.

## g — 2D → 3D
이 배치에 없음.

## h — DEM 에서 FE · MPM 으로 넘긴 선례
이 배치에 없음.

## i — 복합 양극 압력별 기공
이 배치에 없음.

## j — 스스로 적은 한계 중 가압 · 탈압과 닿는 것
이 배치에 없음 (압밀 없는 가루의 흐름만 다룬다).

## k — DEM 의 한계
- [k] yang2005_dry_particle_coating_flowability_cornstarch_silica_guest_size | **말 없음** (입자 계산을 하지 않는다) | 카드 §10 | — | —

## l — 소성변형이 왜 어려운가
- [l] yang2005_dry_particle_coating_flowability_cornstarch_silica_guest_size | **말 없음**.  코팅 때의 변형은 말로만 나오고 (*"some minor deformation of the host or guest or both"* p.28) 식에는 넣지 않았다 | 카드 §10 | [본문] | —

## m — 받아들일 통찰
- [m] yang2005_dry_particle_coating_flowability_cornstarch_silica_guest_size | **손님 크기를 견줄 때는 wt% 가 아니라 피복률을 맞춘다**: 1.0 wt% 를 똑같이 넣으면 이론 피복이 20 nm 110 % → 500 nm 4 % 로 함께 바뀐다.  이 논문의 크기 결론은 0.1 wt% 의 20 nm (측정 피복 10.72 % · 30°) 와 20 wt% 의 500 nm (이론 약 100 % · MAIC 53°) 가 따로 받친다.  흐름 밖: SE 크기 · 건식 섞기 시험 설계 | p.23 · 25 · 28 · Fig. 10 (카드 §4-1) | [본문 + 카드 산술] | 40 · 100 · 500 nm 의 실제 피복은 이 논문에 없음 · 크기는 모두 이름값
- [m] 같은 카드 | **피복률을 가로축에 놓으면 크게 바뀌는 구간이 드러난다**: 측정 피복 1.72 % (손 · 0.1 wt%) 와 1.96 % (MAIC · 0.01 wt%) 가 48 · 47°, 6.74–13.27 % 가 30–34°.  크게 바뀌는 자리는 같은 장치 (MAIC) 로 2–11 % 사이이고, V 섞개의 점을 넣으면 2–7 % 로 좁혀진다.  흐름 밖: 믹서 관측량 | Table 2 · 3 · Fig. 5 (카드 §4-2) | [본문 값 + 카드 해석] | 원문은 두 표를 잇지 않음 · 조건마다 그림 하나로 읽힘 · 전분 + EH-5 만
- [m] 같은 카드 | **점착력 비 2d/D (d 손님 지름) 의 D 를 무엇으로 두는지 먼저 정한다**: 500 nm 면 D 가 주인 지름 15 µm 일 때 1/15 로 줄고, 돌기 (지름 0.2 µm 로 둠) 일 때는 줄지 않는다 (줄이기 전의 식 2d/(d + D) 로 약 1.4).  저자는 큰 주인이면 돌기라고 적으나 (p.33) 전분이 어느 쪽인지는 적지 않았고, 힘과 안식각을 잇는 식이 없어 안식각으로 둘을 가를 수 없다.  후보 D0 의 점착 해석 | p.29 식 7 (카드 §4-3) | [본문 + 카드 산술] | 돌기를 재지 않음 · 힘을 재지 않음
- [m] 같은 카드 | **안식각은 섞은 이력에 민감하다**: 같은 가루 · 같은 양 (EH-5 1.0 wt% · MAIC) 에서 5 → 40 분에 33.9 → 23.6° 다.  흐름 밖: 안식각으로 점착을 맞출 때 | p.32 · Fig. 15 (카드 §3-5) | [본문] | 흩어짐 · 습도 없음

## n — 논문 에이전트 후보
- [n] Renwei Mei, Hong Shang, J.F. Klausner, Elizabeth Kallman, A contact mode for the effect of particle coating on improving the flowability of cohesive powders, Kona 15 (1997) 132–141. (원문 참고 10 그대로) | 흐름 밖 — 덮은 입자의 점착력 비 2d/D 를 JKR 로 낸 원전 · 카드 §16 | papers/ 파일 없음 · wishlist 에 없음
- [n] O. Molerus, The role of science in particle technology, Powder Technology 122 (2–3) (2002) 156–167. (원문 참고 16 그대로) | 흐름 밖 — 접촉 크기를 돌기 0.2 µm 로 두라는 근거 · 카드 §16 | papers/ 파일 없음 (`molerus1975_…` 는 다른 논문) · wishlist 에 없음
- [n] L. Massimilla, G. Donsi, Cohesive forces in fluidization of fine particles, Int. Congr. Chem. Eng., Chem. Equip. Des. Autom., [Proc.], 5th (1975), S-D SD2.3, 7 pp. (원문 참고 17 그대로) | 흐름 밖 — 같은 0.2 µm 근거의 다른 하나 · 카드 §16 | papers/ 파일 없음 · wishlist 에 없음

## 카드 문제
- 새 카드라 카드 문제는 없다.  원문 문제는 카드 §12 에 무게별로 적었다 (결론을 읽을 때 조심 2 · 값을 옮길 때 조심 6 · 오타 수준 4).
- `alizadeh2018_dem_adhesion_calibration_segregation_heap` 269 줄 · `kawaguchi2018_dry_coating_model_se_particle_powtec` 379 줄의 "카드 없음" 은 이제 낡았다.
- `_curation/wishlist.md` 212 줄의 "서브 µm 게스트로 덮으면 응집성 분말의 유동이 바뀐다" 는 원문보다 넓다: 0.5 µm 는 *"no obvious effect"* (p.28) 이고, 바뀐 것은 약 20–100 nm 다 (2.25 µm 는 34° 로 줄었으나 저자는 잔알 탓으로 푼다).
