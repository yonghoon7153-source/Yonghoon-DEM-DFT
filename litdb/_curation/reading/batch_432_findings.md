# 배치 432 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-29 · 듀엣2 · N-348)

카드 = `yang2026_diffpy_morph_model_independent_1d_comparison_pdf_diffraction` (원문 = 본문 17 쪽 + SI 11 쪽 · 크롭 64 = 그림 19 + 표 1 + 식 24 + 근거 문단 20).
서지 (k · l 인용용) = A. Yang, …, S. J. L. Billinge, *diffpy.morph: Python tools for model-independent comparisons between sets of one-dimensional functions*, Phys. Rev. Mater. 10, 113801 (2026), DOI 10.1103/t39r-v3lx.
성격 = 도구 논문 (X선 · 중성자 PDF 와 회절). 입자 · 압력 · 기계 물성 · Li 계 없음. 쪽 = PDF 쪽 (인쇄 쪽 113801-N 과 같음).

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

## j — 카드가 스스로 적은 한계 중 가압 · 탈압과 닿는 것
이 배치에 없음.

## k — DEM 의 한계 (서지: Yang et al., Phys. Rev. Mater. 10, 113801, 2026)
- [k] yang2026_diffpy_morph_model_independent_1d_comparison_pdf_diffraction | **말 없음** | — | — | —

## l — 소성변형이 왜 어려운가
- [l] yang2026_diffpy_morph_model_independent_1d_comparison_pdf_diffraction | **말 없음** | — | — | —

## m — 받아들일 통찰
- [m] yang2026_diffpy_morph_model_independent_1d_comparison_pdf_diffraction | **잔차의 크기로 "다르다" 를 말하기 전에 열팽창과 열 번짐을 빼고, 뺀 값도 함께 싣는다**: 10 ↔ 300 K PDF 의 Rw 는 전이가 있는 IrTe₂ 가 변형 전에 가장 작고 (0.476 ↔ 0.566 · 0.646) 변형 뒤에 가장 크다 (0.404 ↔ 0.148 · 0.143) | Fig. 1 · p.2–3 (카드 §0 · §4-3) | [본문] | 흐름 밖: MLIP-MD ↔ 실험 PDF 비교 · 답을 아는 세 시료 · 문턱값 없음
- [m] 같은 카드 | **비교하는 r 의 두 끝을 적고, 첫 봉우리를 넣고 뺀 값을 함께 싣는다**: 같은 자료를 0–10 Å 로 자르면 0.174 ↔ 0.139 · 0.146 (1.2–1.3 배) 이지만, 첫 봉우리를 뺀 3.2–10 Å 에서는 0.195 ↔ 0.072 · 0.080 (2.5–2.7 배) 이다. 0–10 Å 에서 차가 준 까닭은 둘이다. IrTe₂ 에 남는 잔차 자체가 10 Å 안에서는 작고 (3.2 Å 부터 맞춰도 35 Å 까지 0.432 → 10 Å 까지 0.195), 전이가 없는 시료에서는 첫 봉우리 잔차 (저자의 설명은 상관 운동 · 본문 p.4) 가 Rw 를 키운다 | 카드 §4-4 (나) | [원자료 · 카드가 짠 셈] | 흐름 밖: 상자가 작은 MD 의 g(r) · 이 한 물질의 결과
- [m] 같은 카드 | **대조군에도 같은 처리를 한다**: 이 논문의 Fig. 4 는 번짐을 켜고 r 0–35 Å, SI Fig. S2 · S3 은 번짐 없이 r 0–100 Å 로 셈한 값이라 (적혀 있지 않음) 끝값이 0.33 · 0.36 ↔ 같은 처리면 0.148 · 0.143 으로 두 배 넘게 다르다 | 카드 §4-4 (다) · §10-2 | [판독 ↔ 원자료] | 저자의 결론은 같은 처리로 놓을 때 더 또렷함
- [m] 같은 카드 | **차분을 간격으로 나눴는지 평균 기울기로 검산한다**: Fig. 6 의 점은 온도로 나누지 않은 걸음당 값이라 축대로 읽으면 약 5 배 크다 (온도로 나눈 값은 IrTe₂ 의 경우 본문의 7.90 ± 0.08 ×10⁻⁶ K⁻¹ · 107–263 K). 디바이 온도는 배수가 앞자리 계수에 흡수되어 그대로다 (233 ± 29 → 232 ± 23 K) | Fig. 4b · Fig. 6 (카드 §10-1) | [판독 + 카드 산술] | 흐름 밖: 우리 후처리의 미분값 점검

## n — 논문 에이전트 후보
- [n] T. Fuchs, S. P. Culver, P. Till, and W. G. Zeier, Defect-mediated conductivity enhancements in Na3−xPn1−xWxS4 (Pn = P, Sb) using aliovalent substitutions, ACS Energy Lett. 5, 146 (2020). | 흐름 밖 — W 치환 Na 티오안티몬산염의 합성 · 전도도 · 카드 §14 | papers/ 파일 없음
- [n] I.-K. Jeong, R. H. Heffner, M. J. Graf, and S. J. L. Billinge, Lattice dynamics and correlated atomic motion from the atomic pair distribution function, Phys. Rev. B 67, 104301 (2003). | 흐름 밖 — MD 의 G(r) 를 실험과 견줄 때 첫 봉우리의 상관 운동 · 카드 §14 | papers/ 파일 없음
- [n] P. Juhás, T. Davis, C. L. Farrow, and S. J. L. Billinge, PDFgetX3: A rapid and highly automatable program for processing powder diffraction data into total scattering pair distribution functions, J. Appl. Crystallogr. 46, 560 (2013). | 흐름 밖 — rpoly · Qmax 의 영향 · 카드 §14 | papers/ 파일 없음
- [n] C. L. Farrow and S. J. L. Billinge, Relationship between the atomic pair distribution function and small-angle scattering: Implications for modeling of nanoparticles, Acta Crystallogr. A 65, 232 (2009). | 흐름 밖 — G(r) 의 기준선 정의 · 카드 §14 | papers/ 파일 없음

## 카드 문제
- 이 카드 안에서 찾은 문제 없음. 이웃 카드에서 틀린 줄은 찾지 못했다.
- 원문의 어긋남 (카드 §10): Fig. 6 의 세로 단위 · Fig. S2 · S3 (번짐 없이 0–100 Å) 와 Fig. 4 (번짐 · 0–35 Å) 의 처리가 다름 · Fig. 6b 에 축 밖의 네 점이 그려지지 않음 (안 적힘 · 저자도 이 맞춤은 믿지 말라고 적음) · SI p.5 의 "within 1.14%" ↔ Fig. S5 의 1.0153 · SI p.5 의 끝 온도가 Rh 와 Pt 에서 뒤바뀜 · Fig. S4 의 지수 부호. 결론을 뒤집는 것은 없다.
