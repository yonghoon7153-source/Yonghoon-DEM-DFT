# 배치 377 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-27 · 듀엣2 · N-293)

카드 = `athanasiou2022_sulfide_glass_rate_dependent_viscoplastic_indentation` (원문 = 본문 17 쪽 · Fig. 1–7 · Table 1 · 식 (1)–(3) · 참고문헌 49 · 보충 2 쪽 Fig. S1 · S2 · 크롭 33 = 그림 9 + 표 1 + 식 3 + 근거 문단 20 · 판독 원자료 504 행).
서지 (k · l 인용용) = Athanasiou C. E., Liu X., Jin M. Y., Nimon E., Visco S., Lee C., Park M., Yun J., Padture N. P., Gao H., Sheldon B. W., Cell Rep. Phys. Sci. 3, 100845 (2022), *Rate-dependent deformation of amorphous sulfide glass electrolytes for solid-state batteries*, DOI 10.1016/j.xcrp.2022.100845.
⚠ 재료 = 70Li₂S–30(망 형성체) **비정질 유리 덩어리**.  Li₆PS₅Cl 도 가루 펠릿도 아니다.

---

## a — 순수 SE 압력별 기공
- 이 배치에 없음 (*"no detectable porosity"* p.12 · 본 방법과 밀도 없음).

## b — 탈압 되돌아옴
- [b] athanasiou2022_sulfide_glass_rate_dependent_viscoplastic_indentation | 압입 하중 22 → 0.4 mN 에 깊이 0.24 µm (18 %) 되돌아오고, 그 하중에서 ≈30 초 더 두면 0.056 (20 초 유지 뒤) · 0.076 µm (65 초 유지 뒤) 더 되돌아옴 | Fig. 3B (카드 §4-B) | [판독] | 입자 규모의 압입 · 펠릿 아님 · 열 흐름 보정 말 없음

## c — 항복 · 경도 · 크리프
- [c] athanasiou2022_sulfide_glass_rate_dependent_viscoplastic_indentation | 과응력 법칙 σ/Y = (1 + ε̇/D)^(1/n) · Y 0.20 GPa · D 0.0008 (단위 없음) · n 4 · E 10 GPa | p.4 식 (1) · p.6 Table 1 (카드 §4-A) | [본문] | 20 초 유지 곡선 하나에 유한요소로 맞춘 값 · 유일성 말 없음 · 시료 이름 없음
- [c] 같은 카드 | 22 mN 유지 20 초에 1.222 → 1.318 µm (+7.9 %) · 65 초에 1.262 → 1.406 µm (+11.4 %) | Fig. 3B (카드 §4-B) | [판독 ±0.01] | 되돌아오는 몫 (0.3–0.6 배) 이 섞임 · 주로 점소성이라는 저자의 결론은 남음 (p.4 · p.11) · 열 흐름 말 없음
- [c] 같은 카드 | 부하 0.7 → 2.0 mN/s 에 같은 깊이의 힘 +7.0 % | Fig. 3A (카드 §4-A) | [판독] | 되풀이 산포 없음 · 같은 1.0 mN/s 로 적힌 곡선끼리 7–10 % 다름 → 식 (1) 을 지지도 부정도 못 함 · 저자는 1.0 과 2.0 의 겹침을 부하 단계의 점성 효과가 없는 것으로 읽음 (p.3)
- [c] 같은 카드 | 제하 기울기를 반무한체로 푼 E ≈16–21 GPa (구간에 따라 · 솟음 보정 없음 · 저자의 E 10 은 유한 바탕 모델 안에서 곡선을 되살림) · H 유지 전 ≈0.7 · 유지 뒤 0.5–0.6 GPa | Fig. 3B (카드 §4-D) | [카드 산술] | 이상 Berkovich 넓이 · ν 0.3 · 원문은 H 를 적지 않음
- [c] 같은 카드 | 일축 항복으로 바꾸는 식은 없음 (유한요소 역해석) | p.5 | [본문] | —

## d — 단단한 입자의 하중 몫
- 이 배치에 없음.

## e — 점접촉 법칙의 한계와 대안
- 이 배치에 없음.

## f — MPM 접촉 · 해상도
- 이 배치에 없음 (유한요소 · 격자 수렴 말 없음).

## g — 2D → 3D
- 이 배치에 없음 (Li 접촉 · 균열은 2D 평면변형이지만 옮길 때의 경고는 없음).

## h — DEM 에서 FE · MPM 으로
- 이 배치에 없음.

## i — 복합 양극 기공
- 이 배치에 없음.

## j — 스스로 적은 한계
- [j] athanasiou2022_sulfide_glass_rate_dependent_viscoplastic_indentation | 소성 기전은 *"still unclear and requires further investigation"* | p.5 | [본문] | 유리
- [j] 같은 카드 | K_IC ~0.25 는 *"not a general material property"* | p.11 | [본문] | 속도에 따라 달라짐

## k — DEM 의 한계
- [k] athanasiou2022_sulfide_glass_rate_dependent_viscoplastic_indentation (Athanasiou 외 2022, Cell Rep. Phys. Sci.) | 말 없음 (DEM 0 회) | — | — | —

## l — 소성변형이 왜 어려운가
- [l] athanasiou2022_sulfide_glass_rate_dependent_viscoplastic_indentation (Athanasiou 외 2022, Cell Rep. Phys. Sci.) | 압입 제하의 활 모양 때문에 곡선에서 H · E 를 바로 못 얻음 (*"cannot be used to calculate the hardness and Young's modulus"*) → 유한요소 역해석으로 우회 · 맞춘 값 넷 (E · Y · D · n) · 맞춘 곡선 하나 · 확인 곡선 하나 · 비용 없음 | p.2 · p.5 (카드 §4-C) | [본문] | n 4 · Y 0.20 과 n 6 · Y 0.17 이 같은 곡선을 냄 [카드 산술 · 자체 유한요소]

## m — 받아들일 통찰
- [m] 항복 값마다 "정적 항복" 인지 "그 속도의 유동 응력" 인지 적기 · 단계 0 · 단계 4 · 식 (1) 에서 둘이 10⁻² s⁻¹ 에 1.9 배 갈림 (카드 §4-A)
- [m] 점소성 상수를 압입 유지로 맞출 때 지수를 바꿔 다시 맞춰 보고 유일한지 확인하기 · 단계 4 · 흐름 밖: 구성식 맞춤 · 이 논문의 곡선으로는 하나로 안 정해짐 (카드 §4-C)
- [m] 압입 유한요소의 바탕은 접촉 반지름의 열 배 넘게 · U1 · U3 · 높이 10 µm (접촉 반지름 ≈3.4 µm) 바탕은 같은 상수에서 되돌아옴을 1/4 줄임 (카드 §4-D · 카드의 셈)
- [m] 응력 이완 · 크리프 · 회복을 낱말로 가르기 · 단계 6 · 이 논문을 "이완" 으로 옮긴 인용이 응력 이완으로 읽힐 수 있음 (카드 §16)

## n — 논문 에이전트 후보
- [n] Yang, S., Zhang, Y.-W., and Zeng, K. (2004). Analysis of nanoindentation creep for polymeric materials. J. Appl. Phys. 95, 3655–3666. | c · 유지와 회복으로 점소성 · 점탄성을 가르는 법의 원전 (카드 §17) | 카드 없음 (papers/ 확인)
- [n] McGrogan, F.P. (2018). Electrochemomechanical Fatigue and Fracture in Electrode and Electrolyte Materials for Li-Ion Batteries (MIT), PhD Thesis. | c · 같은 70:30 유리의 시간 의존 거동을 원문이 여기에 기대어 적음 (p.5) | 카드 없음 (papers/ 확인)
- [n] Klinsmann, M., Hildebrand, F.E., Ganser, M., and McMeeking, R.M. (2019). Dendritic cracking in solid electrolytes driven by lithium insertion. J. Power Sourc. 442, 227226. | 흐름 밖: SE 균열 · 탄성 기준의 구동력 | 카드 없음 (papers/ 확인)

## 카드 문제
- `kalnaus2023_ssb_critical_role_of_mechanics_stress_relief_review` 의 ref 70 줄은 "카드 없음" 으로 적혀 있다 (이제 있음 · 틀린 곳은 아니고 갱신할 자리).
- `song2025_porous_argyrodite_modulus_fracture_toughness` 의 문헌 표는 이 논문을 바로 윗줄의 "Li₂S–P₂S₅ 유리 70/30" 과 같은 재료로 적는다.  원문의 망 형성체는 "P₂S₅, B₂S₃, and SiS₂" 이고 비율이 없다 (p.12).
