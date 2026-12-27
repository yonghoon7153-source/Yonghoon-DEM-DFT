# 배치 414 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-28 · 듀엣2 · N-330)

카드 = `zhang2017_lco_lgps_composite_cathode_mass_ratio_rate_interfacial_impedance` (원문 = 본문 11 쪽 (인쇄 p.17835–17845) + SI 14 쪽 · 크롭 47 = 그림 24 + 표 2 + 식 2 + 근거 문단 19 · 판독 원자료 224 행).
서지 (k · l 인용용) = Zhang W., Weber D. A., Weigand H., Arlt T., Manke I., Schröder D., Koerver R., Leichtweiss T., Hartmann P., Zeier W. G., Janek J., *Interfacial Processes and Influence of Composite Cathode Microstructure Controlling the Performance of All-Solid-State Lithium Batteries*, ACS Appl. Mater. Interfaces 9 (2017) 17835–17845, DOI 10.1021/acsami.7b01137.
재료 = LiCoO₂ + Li₁₀GeP₂S₁₂ (LGPS) · 탄소 없음 · In 음극.  계산은 없다.  조성은 질량비 LiCoO₂ : LGPS.

---

## a — 순수 SE 압력별 기공
이 배치에 없음 (LGPS 층 80 mg 이 CT 로 약 600 µm → 빈틈 약 17 % [카드 산술 · 진밀도 2.06 으로 둠] 는 조건 하나의 어림이다).

## b — 탈압 되돌아옴
이 배치에 없음.

## c — 항복 · 경도 · 크리프
이 배치에 없음 (LGPS 영률 약 10.5 GPa 는 Weber 외 2016 의 인용값 p.17837).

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
이 배치에 없음.  양극 두께 약 90 µm (뜯은 셀의 사진 한 장 · 저자는 운전 중에는 더 얇다고 적음 p.17837) 는 넣은 무게로 셈한 빈틈 없는 두께 약 36 µm [카드 산술] 와 멀어 기공을 만들지 않는다.

## j — 스스로 적은 한계 중 가압 · 탈압과 닿는 것
이 배치에 없음 (저자의 유보는 입자 크기 · 기계 물성 · 첨가제가 결과에 든다는 것 p.17842).

## k — DEM 의 한계
- [k] zhang2017_lco_lgps_composite_cathode_mass_ratio_rate_interfacial_impedance | **말 없음** (계산이 없다) | 카드 §9 | — | —

## l — 소성변형이 왜 어려운가
- [l] zhang2017_lco_lgps_composite_cathode_mass_ratio_rate_interfacial_impedance | **말 없음**.  상온 다져짐을 낮은 영률로 푼다 (*"the good densification behavior can be attributed to the low Young's Modulus"* p.17837) | 카드 §9 | [본문] | 항복 · 경도 자료 없음

## m — 받아들일 통찰
- [m] zhang2017_lco_lgps_composite_cathode_mass_ratio_rate_interfacial_impedance | **같은 C 율은 같은 전류 밀도가 아니다**: 복합체 10 mg 을 고정하고 조성만 바꾸면 LiCoO₂ 담지량이 6.4 → 10.2 mg/cm² 로 달라 5 C 의 면 전류가 4.4 ↔ 7.0 mA/cm² 다.  같은 mA/cm² 로 다시 읽으면 (8.7 까지 · 점 사이 직선) 50:50 이 앞서는 자리가 보이지 않는다.  흐름 밖: 율속 자료를 견줄 때 | 카드 §4-2 | [판독 + 카드 산술] | 셀 하나씩 · 점이 드물어 어림
- [m] 같은 카드 | **탄소 없는 양극의 전자 쪽 문턱**: 고체 가운데 LiCoO₂ 29 vol% 는 0.1 C 에서 93 mAh/g, 21 vol% 는 방전 21 (첫 충전 약 25) mAh/g.  단계 7 의 결과 전 대조 (방향만) | p.17841 · Fig. 8a · S9 (카드 §7) | [판독 + 본문] | LiCoO₂ 는 Li 를 빼면 금속성이 된다고 저자가 적음 → NCM 으로 값을 옮기지 않음 · 전자 전도도는 재지 않음
- [m] 같은 카드 | **셈한 길이는 단위를 되짚는다**: 식 Q = Q₁c − (1/3)(d²/D)j 의 기울기는 mAh/g ÷ mA/g = 시간이다.  Fig. 8b 의 53–101 nm 는 시간을 초로 바꾸지 않은 셈과 네 값이 모두 맞고, 바꾸면 3–6 µm 다.  네 셀의 차례는 남는다.  흐름 밖: 율속에서 확산 길이를 뽑을 때 | 카드 §4-1 | [카드 산술] | 원문에 환산이 적혀 있지 않음 · 저자는 겉보기 (*apparent*) 길이의 어림이라고 적음 (p.17842)
- [m] 같은 카드 | **두께와 넣은 무게로 먼저 검산한다**: 단면 사진의 두께가 빈틈 없는 두께의 2.5 배면 기공이나 유효 전도도를 만들지 않는다.  단계 0 | 카드 §4-5 | [카드 산술] | 사진 한 장 · 저자의 유보 있음

## n — 논문 에이전트 후보
- [n] Okubo, M.; Hosono, E.; Kudo, T.; Zhou, H. S.; Honma, I. Phonon Confinement Effect on Nanocrystalline LiCoO2 Studied with Raman Spectroscopy. J. Phys. Chem. Solids 2008, 69, 2911−2915. (원문 참고 50 그대로) | m · 식 1 의 근거로 든 논문 · 카드 §16 | papers/ 파일 없음 · wishlist 에 없음
- [n] Okubo, M.; Hosono, E.; Kim, J.; Enomoto, M.; Kojima, N.; Kudo, T.; Zhou, H.; Honma, I. Nanosize Effect on High-Rate Li-Ion Intercalation in LiCoO2 Electrode. J. Am. Chem. Soc. 2007, 129, 7444−7452. (원문 참고 30 그대로) | m · 율속 → 확산 길이 식의 원전일 수 있음 [미확인] · 카드 §16 | papers/ 파일 없음 · wishlist 에 없음
- [n] Otoyama, M.; Ito, Y.; Hayashi, A.; Tatsumisago, M. Raman Imaging for LiCoO2 Composite Positive Electrodes in All-Solid-State Lithium Batteries Using Li2S-P2S5 Solid Electrolytes. J. Power Sources 2016, 302, 419−425. (원문 참고 35 그대로) | m · 단계 7 — 활물질 80 wt% 에서 충전 상태가 고르지 않다는 직접 증거 · 카드 §16 | papers/ 파일 없음 · wishlist 에 없음

## 카드 문제
- 새 카드라 카드 문제는 없다.  70:30 은 두루 나은 절충이지 모든 잣대의 최적은 아니라고 적었다 (카드 §0).  원문 문제는 카드 §12 에 무게별로 적었다 (값을 옮길 때 조심 4 · 어긋남과 오타 6).
- `lee2024_shear_force_dry_process_cathode_coverage` 103 줄: 이 논문을 근거로 첫 반원 = 음극–SE, 둘째 = 양극–SE 라고 적었다.  이 논문은 첫 (중간 주파수 약 1 kHz) = 양극, 둘째 (약 1 Hz) = In | SE 다.  그 카드 104 줄의 주파수 구역 (SE–음극 10⁻¹–10¹ · SE–양극 10¹–10⁴ Hz) 은 이 논문과 같은 차례다.  103 줄이 원문 그대로인지 확인이 필요하다 (그 원문은 열지 않았다).
- 낡은 줄 (이제 카드가 있다): `strauss2018_cam_…` 323 · `zhang2021_dry_ptfe_…` 377 · `nam2018_dry_vs_slurry_…` 391 · `lee2024_shear_force_…` 394 · `choi2018_fibsem_3d_…` 343 · `banerjee2020_…` 352 · wishlist 492 · 502 · 571.
