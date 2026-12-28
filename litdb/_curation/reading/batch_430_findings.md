# 배치 430 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-28 · 듀엣2 · N-346)

카드 = `park2026_pressure_heterogeneity_thin_film_lco_cathode_utilization_eddt` (원문 = 출판사 PDF 9 쪽 + SI 19 쪽 · Fig. 1–6 · S1–S10 · Table 1 · 식 (1)–(9) · 크롭 54 = 그림 16 + 표 1 + 식 9 + 패널 8 + 근거 문단 20 · 판독 436 행).
서지 = Park S. H., Naik K. G., Li Z., Vishnugopi B. S., Xiao X., Drakopoulos M., Vo N. T., Zhong Z., Shyam B., Joshi P., Yang H., Mukherjee P. P., Zahiri B., Braun P. V., Hatzell K. B., *Pressure Heterogeneity and Material Utilization in Thin-Film Solid-State Cathodes*, ACS Energy Lett. 11 (2026) 5086–5094, DOI 10.1021/acsenergylett.6c01154.
⚠ 압력 ≈2.5 ↔ ≈0.5 MPa 는 380 MPa 로 만들고 빼낸 뒤 다시 누른 값이고, 필름이 다 물드는 값과 물들기 시작하는 값으로 어림한 두 무리다 (저자도 반정량이라고 적음). 지도는 셀 하나의 첫 회다. "되돌림" 은 격자 (충방전) 의 말이지 압력을 뺄 때의 되돌아옴이 아니다. 쪽 = PDF 쪽.

---

## a — 순수 SE 압력별 기공
이 배치에 없음 (기공 · 밀도 숫자 없음).

## b — 탈압 되돌아옴
이 배치에 없음 (380 MPa 를 빼는 단계는 있지만 그때의 변화를 재지 않음 · SI p.S2).

## c — 항복 · 경도 · 크리프
- [c] park2026_pressure_heterogeneity_thin_film_lco_cathode_utilization_eddt | 모형 입력 LCO E 191 GPa · ν 0.3 · G 80 GPa | SI p.S8 Table 1 (Cheng 외 2017 인용) | [본문] | 재지 않은 문헌값 · 항복 없음 · Li3InCl6 의 값은 표에 없음

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
- [d] park2026_pressure_heterogeneity_thin_film_lco_cathode_utilization_eddt | 하중 몫은 없음. 윗면 가운데 20 µm 에 2.5, 나머지에 0.5 MPa 를 준 2D 복합 양극 모의에서 LCO 한 알 안의 von Mises 가 2.5 에서 1.0 MPa 아래까지 갈린다 | p.2 · Fig. 1c | [본문] | 선형 탄성 · 붙은 경계 · LCO 분율 안 적힘 · 보이기 위한 계산이라고 저자가 적음

## e — 점접촉 법칙의 큰 변형 한계와 대안
이 배치에 없음.

## f — MPM 접촉 · 해상도
이 배치에 없음.

## g — 2D → 3D
말 없음 (세 계산 모두 2D).

## h — DEM 에서 FE · MPM 으로 넘긴 선례
이 배치에 없음.

## i — 복합 양극 압력별 기공
이 배치에 없음 (박막 양극).

## j — 카드가 스스로 적은 한계 중 가압 · 탈압과 닿는 것
- [j] park2026_pressure_heterogeneity_thin_film_lco_cathode_utilization_eddt | 낮은 압력 자리의 빈틈과 가로 균열이 380 MPa 를 뺄 때 생겼는지 충전 응력 때문인지 가르지 못한다. 돌리기 전 단면은 자리를 적지 않은 한 장뿐 | Fig. 1e · 4 · 카드 §7 | [카드 해석] | 저자는 충전 응력으로 풀이함 (p.6)
- [j] park2026_pressure_heterogeneity_thin_film_lco_cathode_utilization_eddt | 접촉률 100 → 80 → 60 % 에서 103 → ≈86 → 67 mAh/g 은 40 µm 경계의 양 끝을 떼어 낸 가정 계산. 실험과 견준 것은 100 % 뿐이고, 면 안 확산도가 두께 방향의 1/1500 이라 떨어진 띠가 거의 통째로 버려진다 | p.5 · SI p.S7–S8 · 카드 §4-E | [본문] · 86 은 [판독 ±1] · 까닭은 [카드 해석] | 접촉률의 실측 없음

## k — DEM 의 한계
- [k] park2026_pressure_heterogeneity_thin_film_lco_cathode_utilization_eddt (Park 외 2026, ACS Energy Lett. 11, 5086–5094) | 말 없음 (입자 계산 없음)

## l — 소성변형이 왜 어려운가
- [l] park2026_pressure_heterogeneity_thin_film_lco_cathode_utilization_eddt (Park 외 2026, ACS Energy Lett. 11, 5086–5094) | 까닭은 말 없음. 우회 = 선형 탄성 + 완전히 붙은 경계 (*"Interfaces between domains were treated as perfectly bonded, and explicit interfacial contact mechanics were not included"* · Fig. 1c 계산) · 20 % 탈리 계산 (Fig. 6 · 수백 MPa) 도 선형 탄성 식이지만 경계 조건은 적혀 있지 않음 | SI p.S6 · 본문 p.6 | [본문] | 항복이 없는 것이 그 값에 주는 영향은 원문이 말하지 않음

## m — 받아들일 통찰
- [m] 접촉률을 용량과 이을 때 떨어진 자리의 폭과 활물질 안 확산 길이 √(Dt) 를 함께 적는다 · 단계 7 · 흐름 밖: 계면 저항 · 근거 = 떨어진 띠 4 · 8 µm 가 ≈1 µm 의 확산 길이보다 넓어 용량이 접촉률과 거의 나란히 준다 (카드 §4-E · [카드 산술] · 0.2C 로 놓음)
- [m] 셀 자료의 압력 칸에 한 전극 안의 자리 차이를 더한다 · 단계 0 · 흐름 밖: 실험과의 대조 · 근거 = 3 mm 셀 안에서 ≈0.5 ↔ ≈2.5 MPa 로 갈리고 Δc/c 가 0.67 ↔ 1.36 % (p.2–3)
- [m] 자리별 지도의 평균을 셀 전체 용량과 되맞춘다 · 단계 0 · 근거 = 지도 평균 되돌림 68.6 % ↔ 방전 ÷ 충전 용량 68.2 % (c 가 용량에 곧게 비례한다고 놓은 견줌 · 카드 §3-2 · [카드 산술])
- [m] 가장자리 칸을 따로 세어 압력 효과와 가른다 · 흐름 밖: 실험 지도 읽기 · 근거 = 가장자리 22 칸이 모두 낮은 무리다. 빼도 활용의 차는 남고, 되돌림의 차는 셈법 (평균 · 중앙값) 에 따라 갈린다 (카드 §4-B · 4-C)

## n — 논문 에이전트 후보
- [n] Park, S. H.; Juarez-Yescas, C.; Naik, K. G.; et al. Morphological Heterogeneity Impact of Film Solid-State Cathode on Utilization and Fracture Dynamics. ACS Nano 2025, 19, 21878–21890 (원문 ref 8) | j — 같은 박막 양극의 표면 꼴과 파괴 | 카드 없음 확인
- [n] Naik, K. G.; Juarez-Yescas, C.; Vishnugopi, B. S.; et al. Mechanistic trade-offs in dense cathode architectures for high-energy-density solid-state batteries. EES Batteries 2025, 1, 1184–1197 (원문 ref 11) | 흐름 밖: 치밀 양극의 수송 – 역학 모형 | 카드 없음 확인
- [n] Thorpe, M. A.; Zhang, M.; Liao, D. W.; et al. Controlling stack pressure inhomogeneity in anode-free solid-state batteries using elastomeric interlayers. Matter 2025, 8, No. 101955 (원문 ref 18) | 흐름 밖: 스택압 불균일을 재고 줄이는 법 | 카드 없음 확인
- [n] Li, S.; Sun, Y.; Gao, A.; Zhang, Q.; Lu, X.; Lu, X. Sustainable LiCoO2 by collective glide of CoO6 slabs upon charge/discharge. Proc. Natl. Acad. Sci. 2022, 119, No. e2120060119 (원문 ref 31) | 흐름 밖: LCO 의 c 팽창과 Li 함량의 관계 | 카드 없음 확인
- [n] Zahiri, B.; Patra, A.; Kiggins, C.; et al. Revealing the role of the cathode–electrolyte interface on solid-state batteries. Nat. Mater. 2021, 20, 1392–1400 (원문 ref 26) | 흐름 밖: 전착 LCO 모형 양극 | 카드 없음 확인

## 카드 문제
- 새 카드의 원문 문제는 카드 §14 에 있다: 결론이 바뀜 0 (세기를 낮출 곳 2: 되돌림 78 % 는 원문의 칸 숫자로 평균 72–73 · 중앙값 77 · 낮은 자리가 높은 자리의 활용까지 막는다는 말에는 균일 압력 셀의 같은 지도가 없음) · 값을 옮길 때 조심 7 · 오타 수준 3 줄.
- 다른 카드에서 본 곳: `kang2026_stress_regulated_li_plating_ag_c_cnf_hybrid_anode` 440 줄의 "불균일 경계 변위 FE 의 인용처" 와 달리 이 논문의 것은 고르지 않은 압력을 준 계산이고, "카드 없음" 도 낡았다.
