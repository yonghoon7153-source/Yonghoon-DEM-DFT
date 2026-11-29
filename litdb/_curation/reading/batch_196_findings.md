# batch 196 — 정독 질문 a–n 의 근거 (한 편 · 2026-11-30 · 후보 표 N-149 · 기존 카드 보강 · 본문 9 쪽)

대상: `boger2023_thermal_conductivity_argyrodite_lgps` · 3 순위 보강 · **본문 9 쪽 새로 + 보충 자료 24 쪽 (옛 카드가 읽은 것과 같은 문서 · 두 파일로 나뉘어 다시 옴)**.  
서지: Thorben Böger, Tim Bernges, Yuheng Li, Pieremanuele Canepa, and Wolfgang G. Zeier, “Thermal Conductivities of Lithium-Ion-Conducting Solid Electrolytes”, *ACS Appl. Energy Mater.* **2023**, *6*, 10704−10712 · DOI `10.1021/acsaem.3c01977` (본문 p.1 인쇄 · 받음 2023-08-08 · 수락 09-27 · 게재 10-10 · 식 2 정정판 10-11).  
표기: [본문 인쇄] = 본문 글 · [본문 그림 안] = 본문 그림 안 주석 · [판독] = 본문 그림에서 읽음 (방법 = 카드 §15-10) · [카드 산술] · SI-stated · SI-in-figure · [추정] · [미확인].  
재료 = 순수 고체전해질 펠릿 다섯 (Li₆PS₅Cl · Li₅.₅PS₄.₅Cl₁.₅ · Li₆PS₅Br · Li₆PS₅I · Li₁₀GeP₂S₁₂) · 3D 거시 시료 (LFA 원판) · 복합 전극 없음 · 입자 계산 없음.

## a — 순수 SE 압력별 기공·진밀도·측정 상태

- [a] boger2023_thermal_conductivity_argyrodite_lgps (Böger 2023, *ACS Appl. Energy Mater.* 6, 10704) | 순수 Li₆PS₅Cl 펠릿의 상대밀도 6 개 **75.4 · 77.8 · 81.5 · 81.5 · 88.3 · 90.9 %** (LGPS 66.3–82.2 %) 는 있지만 **성형 압력과 짝이 없다** — 성형은 바이스 프레스 · 등방 100 · 600 MPa (40 min) 뒤 각 합성온도에서 15 min 소결 (SI p.S4) 이고 펠릿 ↔ 방법 대응이 없다 · 본문에는 성형 압력이 아예 없다 · 진밀도 (치밀 밀도) 값 없음 · 상대밀도 = 기하 밀도 기준 (*"Due to the negligible density of the argon-filled pores, the volume fraction of solid electrolytes … can be approximated by its relative density"*) · 압력을 뺀 (소결 뒤) 상태 | 카드 §3.1 · §3.3 · §15-3 · 본문 p.3 · `Fig. 2a` 범례 · SI p.S4 | [본문 그림 안] · SI-stated · 진밀도 [미확인] | 압력별 곡선이 아니다 (소결 펠릿) → 압밀 곡선 · 단계 4 기준으로 못 쓴다

## b — 탈압 때 되돌아오는 양과 측정법

이 배치에 없음 (본문 · SI 에 탈압 측정 없음).

## c — 항복·경도·크리프와 환산

- [c] boger2023_thermal_conductivity_argyrodite_lgps (Böger 2023) | 항복 · 경도 · 크리프 값은 없다 · **체적탄성률 (인용 · 펠릿값) 만**: 본문 p.4 *"between 0.9 and 5.4 GPa"* (ref 33 = Kraft 2017 · ref 37 = Weber 2016) ↔ SI p.S8 '1.5 GPa (Kraft) · < 6 GPa (Weber)' — **같은 원전에 다른 숫자** · 쓰임은 c_p ≈ c_V 근사 (팽창항 < 0.2 %) 뿐 | 카드 §3.5 · §11-B · 2 · 본문 p.4 (렌더 — 글 층은 '0.933') | [본문 인쇄] · 2차 인용 | 일축 항복과 견줄 환산 없음 · 우리 DFT B₀ 26.23 GPa · MPM K 25.5 GPa 와 같은 양이 아니다 (펠릿 유효값)

## d — 단단한 입자의 하중 몫·재밍

이 배치에 없음 (순수 SE 펠릿 · 복합체 없음).

## e — 점접촉 법칙의 유효 범위·대안

이 배치에 없음

## f — MPM 접촉·해상도·수치 오차

이 배치에 없음

## g — 2D 결과를 3D로 옮기는 근거

이 배치에 없음

## h — DEM에서 FE·MPM으로 넘긴 선례

이 배치에 없음

## i — 복합 양극의 압력별 기공

이 배치에 없음 (복합 전극 없음 · 그 짝 = 정본 `ketter2025_resistor_network_models_predict_transport_properties`).

## j — 가압·탈압 계산과 닿는 원문 한계

- [j] boger2023_thermal_conductivity_argyrodite_lgps (Böger 2023) | 저자 스스로 맞춤의 **경험적 성격**을 말한다 — Bruggeman 지수는 *"commonly treated as fitting parameters"* · *"Despite the empirical nature of our result"* · 기공은 통제하지 않았다 (*"neither the shape nor the size of the crystallites are controlled, and with that, the pores are unlikely to be perfectly spherical"*) → 눌린 구조의 κ 공극 지수를 계산해 견줄 값 (α 2.9 ± 0.4) 은 **미세구조를 통제하지 않은 소결 펠릿의 맞춤값** · 원문 빈칸 = 펠릿 두께 · 지름 · 성형 압력 ↔ 밀도 짝 · LFA 노 분위기 | 카드 §15-4 · §18 · 본문 p.5 | [본문 인쇄] · 빈칸 [미확인] | 냉간 일축 압밀 전극 (목 · 접촉 상태) 과 다르다
- [j] boger2023_thermal_conductivity_argyrodite_lgps (Böger 2023) | κ(T) 해석의 한계: *"it is not possible to corroborate this hypothesis quantitatively, since measurements of the thermal conductivity to even lower temperatures (<10 K) are necessary that are challenging, given the moisture sensitivity of the investigated electrolytes"* | 카드 §15-5 · 본문 p.6 | [본문 인쇄] | 가압 · 탈압과 직접 닿지 않음 (열 채널 κ(T) 의 근거 수준만)

## k — DEM의 한계에 대한 직접 근거

말 없음 (실험 + 포논 계산 + 해석식 · DEM 을 쓰지 않음).

## l — 소성변형이 어려운 이유·우회·계산 비용

말 없음 (실험 + 포논 계산 · 입자 계산 없음).

## m — 바로 가져다 쓸 통찰

- [m] boger2023_thermal_conductivity_argyrodite_lgps | **'치밀 LPSCl κ = 0.66' 의 정체와 재현법** — 본문 `Fig. 4` 그림 안 *"κ_SE = 0.66±0.06 · α = 2.9±0.4"* (실온 · Li₆PS₅Cl · 식 3 κ_eff = κ_SE φ_SE^α 를 펠릿 6 개에 맞춰 φ = 1 로 외삽) 는 같은 6 점에 **ln κ = ln κ_SE + α ln φ 를 무가중 최소제곱**으로 맞춘 값 (0.6612 ± 0.0566 · 2.875 ± 0.419) 과 같다 · κ 공간 비선형은 0.642 ± 0.043 · 2.71 ± 0.36 → α · κ_SE 를 재적합 · 비교할 때 로그-선형을 쓰고 방법을 함께 적는다 | 자리: 흐름 밖: 열 채널 입력 κ_SE 라벨; 결과 전 대조 항목 | 근거: 카드 §15-4 [카드 산술] · 본문 p.4 `Fig. 4`
- [m] boger2023_thermal_conductivity_argyrodite_lgps | **우리 열 채널 입력 0.7 W m⁻¹ K⁻¹ 의 출처 라벨 교체** — 값은 그대로 (본문 0.66 ± 0.06 대비 +6.1 % · 0.67 σ) · 라벨 = Ketter 2025 → Böger 2023 본문 `Fig. 4` (173 · 523 K = SI `Figs. S10–S11`) · 한정어 *"room temperature · intrinsic (Bruggeman-extrapolated, pore-free) · ± 0.06"* 필수 (펠릿 실측값 · 단결정 값으로 쓰지 않는다) | 자리: 흐름 밖: 열 채널 입력 (`K_SE_THERMAL` · 접촉망 · STEP3 공통) | 근거: 카드 §8-① · §9 · §0 판정 1
- [m] boger2023_thermal_conductivity_argyrodite_lgps | **κ 공극 지수 = 결과 전 대조 값** — 실온 Li₆PS₅Cl α **2.9 ± 0.4** · 다섯 평균 *"~2.7 ± 0.2"* · 온도 무관 (SI `Fig. S9`) · 열확산 지수 = α − 1 (SI 식 11) → 순수 SE 침대의 κ_eff/κ_SE vs φ 를 계산한 뒤 견준다 (맞추지 않음) · STEP3 (접촉 저항 0) 는 더 작은 α 가 예상 — 그 차가 열 채널 협착 결손 크기 (미실행 · 예상) | 자리: 결과 전 대조 항목; 단계 7 | 근거: 카드 §7 공극 지수 행 · §15-4 · 본문 p.4–5
- [m] boger2023_thermal_conductivity_argyrodite_lgps | **함정: 실온 점 둘 · 검출기 교체** — LFA 는 실온 부근에서 검출기가 바뀌어 (SI p.S5 MCT ↔ InSb) `Fig. 3a` 의 실온 자리에 펠릿마다 점이 둘이고 `Fig. 4` 는 위쪽 점과 같다 (아래 점이면 κ_eff −1–4 %) [판독 · 추정] · 운전 창 κ_SE(T) 의 298 → 323 K ≈ −4.5 % 계단도 그 자리와 겹친다 (오차막대 안 · 저자는 pyroceram 으로 기기 탓이 아니라고 적음) → 그림에서 실온 κ 를 읽을 때 어느 점인지 · 운전 창 κ(T) 를 말할 때 오차와 함께 적는다 | 자리: 흐름 밖: 실험 대조 · κ(T) 해석 | 근거: 카드 §15-3 · §15-5 · §7 온도 행 · 본문 p.3 `Fig. 3a` · p.5 `Fig. 5`

## n — 추가 원문 후보

- [n] Bernges, T.; Böger, T.; Maus, O.; Till, P. S.; Agne, M. T.; Zeier, W. G. Scaling Relations for Ionic and Thermal Transport in the Na+ Ionic Conductor Na3PS4. ACS Mater. Lett. 2022, 4, 2491−2498. (본문 ref 8) | j · m — 같은 그룹이 **이온 · 열 전도의 공극 척도를 한 계에서 함께** 잰 글 (제목) · 이 논문은 이온 α 를 내지 않아 '열 α 를 이온 α 로 옮길 수 있나' 가 열려 있다 (카드 §0 판정 3 · §18) · 우리 σ_ion 펠릿값 ↔ 치밀 규약 (CL-81) 판단 근거 후보 · Na₃PS₄ 라 LPSCl 이 아님 | litdb 확인: papers/ 에 `bernges*` 없음 · 'Scaling Relations for Ionic and Thermal' grep 0
- [n] Cheng, Z.; Zahiri, B.; Ji, X.; Chen, C.; Chalise, D.; Braun, P. V.; Cahill, D. G. Good Solid-State Electrolytes Have Low, Glass-Like Thermal Conductivity. Small 2021, 17 (28), No. 2101693. (본문 ref 7) | m — Böger 가 *"The thermal conductivity of Li6PS5Cl agrees well with values reported previously"* 라고만 하고 값을 적지 않은 그 원 논문 → **치밀 LPSCl κ 의 두 번째 독립 앵커** 후보 (값 · 측정법은 원문 확인 전 [미확인]) | litdb 확인: papers/ 에 `cheng*` 없음 · '2101693' · 'Glass-Like Thermal' · 'Cahill' grep 0
- [n] Vadakkepatt, A.; Trembacki, B.; Mathur, S. R.; Murthy, J. Y. Bruggeman's Exponents for Effective Thermal Conductivity of Lithium‐Ion Battery Electrodes. J. Electrochem. Soc. 2016, 163 (2), A119‐A130. DOI: 10.1149/2.0151602jes. (SI ref 27) | m · i — 제목상 **전극 미세구조의 열전도 Bruggeman 지수** → 우리 복합 전극 (AM + SE) 열 채널 κ_eff 의 지수를 계산한 뒤 견줄 값 후보 (단계 7 · 결과 전 대조 항목) · 액체 전지 전극이라 재료 다름 | litdb 확인: papers/ 에 `vadakkepatt*` 없음 · DOI `0151602jes` grep 0 (이름은 `tjaden2018_…` · `park2022_…` 카드의 인용에만)
- [n] Nan, C.-W.; Birringer, R.; Clarke, D. R.; Gleiter, H. Effective thermal conductivity of particulate composites with interfacial thermal resistance. J. Appl. Phys. 1997, 81 (10), 6692−6699. (본문 ref 49) | m — 계면 (Kapitza) 열저항을 넣은 유효 매질식 (제목) · Böger 는 언급만 하고 쓰지 않았다 → 우리 STEP3 · 접촉망 κ 의 *"Kapitza 무시 → 상한"* 라벨에서 빠진 항의 크기를 가늠할 식 후보 | litdb 확인: papers/ 에 `nan*` 없음 · 'Nan, C.-W.' grep 0 · 'interfacial thermal resistance' = `ketter2025_…` 카드 글 안에만 (카드 아님)
- [n] Agne, M. T.; Böger, T.; Bernges, T.; Zeier, W. G. Importance of Thermal Transport for the Design of Solid-State Battery Materials. PRX Energy 2022, 1 (3), No. 31002. (본문 ref 5) | m — 본문 p.2 서론 *"the temperature dependence of their thermal conductivities often deviates from the T-1 behavior"* (빠른 이온 전도체) 의 인용처 → 우리 κ_SE(T) 상수 가정의 근거 보강 후보 (내용 · 값은 원문 확인 전 [미확인]) | litdb 확인: papers/ 에 `agne*` 없음 · 'Importance of Thermal Transport' grep 0 ('PRX Energy' 는 다른 논문 인용에만)

## 카드 문제

- **`ketter2025_resistor_network_models_predict_transport_properties` L17 · L26 · L34 (고치지 않음):** L17 'stated(입력) · **Böger 원문 미확인**' · L26 '그 0.66 이 Böger 원문에서 무엇인지 … → **n/a, Böger PDF 필요**' · L34 선택지 A '**Böger 원문 확인 전 `Assumed`**' — 본문으로 답이 생겼다: 0.66 = 본문 p.4 `Fig. 4` 그림 안 *"κ_SE = 0.66±0.06 · α = 2.9±0.4"* (실온 · Li₆PS₅Cl · 식 3 치밀 외삽 · 따로 만든 치밀 시료도 계산값도 아님) → 표지가 낡았다 · L34 의 'B 로 승격' 조건이 찼다 (승격 여부 = 그 카드 · 1저자 몫). 값은 다르지 않다 (L27 · L73 · L136 도 본문과 맞음 — 보강 카드 §12).
- **`kraft2017_lattice_polarizability_argyrodite_Li6PS5X` (고치지 않음):** 그 카드는 *"Kraft 는 B/G 를 따로 보고하지 않음"* 인데 이 논문은 Kraft 2017 을 SI 에서 체적탄성률 **1.5 GPa**, 본문에서 **0.9 GPa** 의 출처로 인용한다 — 긴장이 커졌다 (원전 대조 필요).
- **이 카드를 소개하는 낡은 줄 (고치지 않음 · 메인 세션 몫):** `comparison_vs_ours.md` L48 · L1429 · `INDEX.md` L66 · `comparison_vs_ours_DEM.md` L1344 — '⚠ SI 만 · 본문 미확인 · DOI [추정] · 0.66 문구 금지' 꼴 소개 → 본문 · DOI 확인 · 0.66 은 본문 `Fig. 4` 에 있다. `INDEX_DEM.md` 에는 이 카드 줄이 없다 (재생성 = 메인 세션).
- **`pdf_map.tsv` L148–L159 (고치지 않음):** 가드가 '본문 PDF 없음 — SI 만' 이고 `--clean` 이 지우는 목록이 SI 크롭뿐이다 → 이제 본문 PDF (`6161f142-149._…`) 가 있고 `--clean` 은 다시 자른 본문 그림 6 · TOC · 식 12 · 근거 글 18 도 지운다 (재생성은 `figures.json` 의 bbox 로).
- **보강 카드 안에서 고친 것 (정정 표지 27):** 옛 카드의 '0.66 은 본문 값으로 추정 · 정체 추론' → 확인 · 선택지 B '못 한다' → 할 수 있다 · E_a 자리 `Fig. 1a` → `Fig. 1b` 색 막대 (숫자 없음) · 운전 창 κ 변화 '1 % 미만 (두 점 보간)' → `Fig. 5` 판독 ≈ −4.5 % 계단 (오차 안) · 펠릿 φ '0.884' → 88.3 % · 서지 · DOI 확인.
- **원문 자체 문제 (판정 안 함 · 보강 카드 §11-B 12 개):** SI `Fig. S2` 캡션 'Figure 1a' (E_A 는 본문 `Fig. 1b`) · 체적탄성률 같은 원전 다른 숫자 · α_D 평균 '~1.6' (SI 주석 평균 1.68) · α_D 를 구형 1.5 와 견줌 (저자 식 11 로는 0.5) · 식 2 (대칭꼴) 에 κ_g = 0 을 넣으면 식 3 이 아님 · '400 K 위 0.50–0.65' ↔ Li₆PS₅I 0.66–0.71 [판독] · `Fig. 6` '6 orders' ↔ 본문 'more than five' ↔ 그림 ≈ 5.1 · 'phonons below 70 meV' ↔ DOS 끝 ≈ 74 meV · '2 % 이하' ↔ 2.2 % · κ_PGM '∝ T⁻¹' ↔ 그린 선 ≈ 89/T + 0.55 [판독] · 실온 점 둘 · LGPS 실온 `Fig. 5` ↔ `Fig. 4` −0.017 [판독].
- **도구 부작용:** `tools/litdb/extract_figures.py` (`--clean` 없이) 가 `figures.json` 을 본문 6 항목으로 덮어쓰고 `litdb/figures/_sources.json` 전체를 다시 썼다 → `figures.json` 은 옛 15 + 새 37 로 다시 병합 · `_sources.json` 은 HEAD 로 되돌린 뒤 이 카드 항목만 고쳤다. 자동 크롭 6 장은 쪽 · 단 너비라 6 장 모두 래스터 범위 + 3 pt 로 다시 잘랐다.
