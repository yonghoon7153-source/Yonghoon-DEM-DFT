# 배치 366 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-27 · 듀엣2 · N-282)

카드 = `cunez2026_secondary_nmc_fracture_strength_fabrication_pressure_cfd_dem` (원문 = 본문 12 쪽 + SI 14 쪽 + 저자 공개 자료 · Fig. 1–4 · SI 절 I–VII · 식 (1) · SI 식 (1) (2) · 참고문헌 46 · 크롭 41 = 그림 13 + 패널 4 + 식 5 + 근거 문단 19 · 판독 원자료 105 행).
서지 (k · l 인용용) = Cúñez F. D., Elawadly R., Hintsala E., Suk W., Li Y., Tu Q. H., EES Batteries 2026, 2, 1176–1187, *Intergranular degradation of secondary NMC particles in liquid and solid-state environments*, DOI 10.1039/d6eb00095a.
⚠ 부서지는 세기는 입자 하나 (평판 · 액체 전해액 이력) 의 값이고, 성형압에 따른 것은 셀 용량과 DEM 뿐이다.  공개 파일로 Fig. 4b 의 굴곡도는 되살아나고 (끝의 두 점은 상수 +0.05 포함) 상대밀도는 되살아나지 않는다.

---

## a — 순수 SE 압력별 기공
이 배치에 없음 (SE 만의 압밀 없음).

## b — 탈압 되돌아옴
이 배치에 없음 (탈압을 다루지 않고, 셀 조립에서 압력을 뺐는지도 적지 않음).

## c — 항복 · 경도 · 크리프
이 배치에 없음.  DEM 입력 E 는 NMC 1.775 × 10⁹ · SE 0.185 × 10⁹ (units micro 의 kPa → 1775 · 185 GPa) 로 실제의 10 배, 밀도 입력 4850 · 1870 은 1000 배다 (카드 §5-3) [공개 파일 · 카드 산술 (단위계의 차원 셈)].

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
- [d] cunez2026_secondary_nmc_fracture_strength_fabrication_pressure_cfd_dem | **활물질 하중 몫 · 입자 응력 · 접촉력 없음.**  계산 상자는 NMC 입자 하나 + SE 구 (NMC 6.7 vol% ↔ 실험 ≈28 vol%) 라 AM–AM 접촉망도 없다 | 본문 · SI · 공개 덤프 전체 (카드 §3-1 · §10-3) | [본문] · [공개 파일 · 카드 산술] | 이 논문을 고른 물음인데 비어 있다

## e — 점접촉 법칙의 큰 변형 한계와 대안
- [e] cunez2026_secondary_nmc_fracture_strength_fabrication_pressure_cfd_dem | Hertz 구의 겹침이 가장 높은 압력의 공개 덤프에서 지름의 평균 9 % · 최대 27 % (SE–SE) 다.  원문은 말하지 않는다 | 카드 §4-E | [공개 파일 · 카드 산술] | 이 덤프로 Fig. 4b 의 굴곡도는 되살아난다 (상대밀도는 아니다)

## f — MPM 접촉 · 해상도
이 배치에 없음.

## g — 2D → 3D
이 배치에 없음 (계산은 3D).

## h — DEM 에서 FE · MPM 으로 넘긴 선례
이 배치에 없음.

## i — 복합 양극 압력별 기공
- [i] cunez2026_secondary_nmc_fracture_strength_fabrication_pressure_cfd_dem | DEM 상대밀도 80.5 · 85.2 · 87.1 · 88.0 · 88.9 · 89.9 % (축 압력 1 · 50 · 150 · 320 · 550 · 950 MPa · 누른 채) | Fig. 4b (카드 §4-E · §14-8) | [판독 ±0.05] | ⛔ 정의 · 분모 없음 · 탄성 구 · NMC 6.7 vol% · 공개 덤프로는 0.55–0.82 → 견줄 값으로 쓰지 않는다.  실험 밀도 없음

## j — 카드가 스스로 적은 한계 중 가압 · 탈압과 닿는 것
- [j] cunez2026_secondary_nmc_fracture_strength_fabrication_pressure_cfd_dem | 성형한 양극에서 NMC 가 깨진 것을 본 자료가 없다.  "300 MPa 위에서 깨짐" 은 굴곡도 (가장 높은 두 점은 상수 0.05 를 더한 값) 와 용량에서 미룬 말이다 | p.1183 · 1185 (카드 §14-1) | [본문] · [카드 해석] | 깨지지 않았다는 뜻은 아니다 (doerrer2021 은 250 MPa 에서 직접 봄)
- [j] 같은 카드 | 세 셀은 분리막과 Li 까지 같은 압력을 겪었다 → 용량 차를 양극만의 몫으로 돌릴 수 없다 | p.1178–1179 (카드 §5-2) | [본문] · [카드 해석] | 셀 수 없음

## k — DEM 의 한계 (서지: 위 k · l 인용용 서지)
- [k] cunez2026_secondary_nmc_fracture_strength_fabrication_pressure_cfd_dem | 단단한 구 · 점접촉의 한계는 **말 없음**.  회차의 뜻만 유보한다: *"DEM “cycles” represent repeated loading events rather than a one-to-one mapping to electrochemical cycles"* | p.1184 (카드 §11) | [본문] | 반대로 *"unprecedented level of detail"* (p.1182) 라고 적는다

## l — 소성변형이 왜 어려운가 (서지: 같은 논문)
- [l] cunez2026_secondary_nmc_fracture_strength_fabrication_pressure_cfd_dem | **말 없음.**  SE (Li6PS5Cl) 를 탄성 구로 두면서 까닭도 한정어도 없다 | p.1179 (카드 §11) | [본문] | "소성을 넣기 어렵다" 의 인용처로 쓰지 않는다

## m — 받아들일 통찰
- [m] cunez2026_secondary_nmc_fracture_strength_fabrication_pressure_cfd_dem | **평판으로 누른 처음 NMC 2차 입자의 F/D² 가 세 연구에서 207–251 MPa 로 모인다** (이 논문 242 · 251 · n 4 / dang2019 211 · n 33 / wheatcroft2023 207).  우리 쪽 = 조건 R7 판정 띠 | Fig. 2f (카드 §4-B) | [판독 · 카드 산술] | 고립 입자 · 두 점 하중 · 규약 계수를 맞춘 뒤의 값
- [m] 같은 카드 | **세기는 하중과 지름으로 견주고 계수를 같이 적는다.**  같은 논문 안에서 실험 κ 0.7 ↔ 계산 κ 0.5 로 1.4 배가 갈렸다.  우리 쪽 = 단계 0 · R7 | 카드 §4-C · §14-4 | [공개 파일 · 카드 산술] | —
- [m] 같은 카드 | **강성 눈금을 바꾼 계산은 압력 · 세기 · 응집을 같은 배수로 되돌린다.**  압력만 나누고 세기를 그대로 두면 압력 ÷ 세기가 실물의 5–10 배가 된다 (축 320 MPa).  우리 쪽 = D0 (18 배 연화) 의 보고 칸 | 카드 §14-6 | [공개 파일 · 카드 산술] | 원문은 환산을 말하지 않는다
- [m] 같은 카드 | **부서짐 하중을 고르는 규칙 (첫 봉우리인가 최대인가 · 몇 % 떨어지면 부서짐인가) 을 결과 전에 적는다.**  1000 회 점 하나가 규칙에 따라 127 ↔ 156 MPa 다.  우리 쪽 = U1 | 카드 §4-D | [공개 파일 · 카드 산술] | —

## n — 논문 에이전트 후보
- [n] L. Wheatcroft, A. Bird, N. Gollapally, S. G. Booth, S. A. Cussen and B. J. Inkson, Batteries Supercaps, 2024, 7, e202400077. (ref 12) | R7 — 입계 균열의 앞선 연구로 인용됨 (카드 §17) | papers/ 파일 없음 → 카드 없음
- [n] F. D. Cúñez, R. Elawadly, J. Vazquez and Q. H. Tu, J. Energy Storage, 2025, 136, 118412. (ref 31) | d · i — 같은 그룹의 앞 논문 (카드 §17) | papers/ 파일 없음 → 카드 없음
- [n] J. Min, W. Suk, S. C. Y. Wong and Y. Li, Adv. Funct. Mater., 2024, 34, 2410241. (ref 17) | 흐름 밖: 단일 입자 전기화학의 원전 (카드 §17) | papers/ 파일 없음 → 카드 없음

## 카드 문제
없음 (이웃 카드의 값은 그 카드의 줄을 열어 옮겼다).
