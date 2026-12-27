# 배치 363 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-27 · 듀엣2 · N-279)

카드 = `koerber2024_free_standing_se_sheets_tensile_bending_compression_failure` (원문 = 본문 10 쪽 · 보충 자료 없음 · Fig. 1–5 · Table 1–6 · 참고문헌 56 · 크롭 29 = 그림 5 + 표 6 + 근거 문단 18 · 판독 원자료 485 행).
서지 (k · l 인용용) = Körber N., Lu Y., Friess B., Birke K. P., J. Energy Storage 83 (2024) 110643, *Meso-scale mechanical characterization of polymeric, oxidic and sulfidic solid-state electrolytes until failure*, DOI 10.1016/j.est.2024.110643.
⚠ 황화물 = Li₆PS₅Cl + 바인더 슬러리 시트 100 µm.  바인더 · 양 · 입경 · 밀도 · 누른 이력이 모두 적혀 있지 않다.  압축은 원판 더미 1.5 mm 이고 황화물과 LICGC 는 깨지지 않은 채 시험기 한계에서 멈췄다.

---

## a — 순수 SE 압력별 기공
이 배치에 없음 (밀도 · 기공 자료 없음 · 바인더 시트).

## b — 탈압 되돌아옴
이 배치에 없음 (세 시험 모두 하중을 올리기만 한다).

## c — 항복 · 경도 · 크리프
- [c] koerber2024_free_standing_se_sheets_tensile_bending_compression_failure | 경도 · 항복 · 크리프 측정 없음 (항복 강도는 식만 있고 값이 없다).  시트 인장 탄성률 u 257.8 (148.8–354.6) · v 216.6 (192.6–241.2) MPa · 1.4 × 10⁻² s⁻¹ | p.3 · p.8 · Table 5 (카드 §4-B) | [본문] · 속도 [카드 산술] | 바인더 시트 · 밀도 미기재 · 변형 ≈0.56 ↔ 1.11 % 두 점의 기울기로 되살아남 [판독 · 원문에 구간 없음] (앞쪽 휨이 섞임) · LPSCl 재료 값 아님
- [c] 같은 카드 | 더미 압축 계수 8.27 · 접선 계수 23.9 (19–33.1) MPa | p.8–9 · Table 6 (카드 §4-C) | [본문] | 변형 ≈2–8 % (하나로 정해지지 않음) · ≈15–20 % 의 두 점 기울기로 되살아남 [판독 · 원문에 구간 없음] · 끝에서는 50–77 MPa [판독] · 재료 계수 아님

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
이 배치에 없음.

## e — 점접촉 법칙의 큰 변형 한계와 대안
이 배치에 없음.

## f — MPM 접촉 · 해상도
이 배치에 없음.

## g — 2D → 3D
이 배치에 없음 (실험).

## h — DEM 에서 FE · MPM 으로 넘긴 선례
이 배치에 없음.

## i — 복합 양극 압력별 기공
이 배치에 없음.

## j — 카드가 스스로 적은 한계 중 가압 · 탈압과 닿는 것
- [j] koerber2024_free_standing_se_sheets_tensile_bending_compression_failure | 황화물의 압축 한계를 정하지 못했다: *"the sulfide could not be tested until failure since the integrity of the specimen exceeds the maximum applicable 3 kN force of the test setup"* · 3 kN 위는 앞으로 할 일 | p.9 (카드 §0-1 · §7) | [본문] | 16.4–16.5 MPa 는 (3000 − 100 N) ÷ 176.7 mm² 와 맞는 시험기 한계 [카드 산술]

## k — DEM 의 한계 (서지: Körber N., Lu Y., Friess B., Birke K. P., J. Energy Storage 83 (2024) 110643)
- [k] koerber2024_free_standing_se_sheets_tensile_bending_compression_failure | **말 없음** (계산이 없고 DEM 을 언급하지 않는다) | 카드 §11 | — | —

## l — 소성변형이 왜 어려운가 (서지: 같은 논문)
- [l] koerber2024_free_standing_se_sheets_tensile_bending_compression_failure | **말 없음** (압축에서 처음 선형 구간을 넘은 자리를 *"plastic compression range"* 라 부를 뿐) | p.8–9 (카드 §11) | [본문] | —

## m — 받아들일 통찰
- [m] koerber2024_free_standing_se_sheets_tensile_bending_compression_failure | **얇은 시료를 쌓아 눌러 얻은 계수는 재료의 탄성률이 아니다.**  같은 산화물에서 판 하나의 굽힘 탄성률이 더미 압축 계수의 10–20 배다 (LICGC 145.7 ↔ 11.97 · LAGP 131–133 ↔ 6.68 · LATP 85–104 ↔ 8.22 GPa).  우리 쪽 = 흐름 밖: 시트 · 전극 더미로 E 를 재는 시험의 점검 (아는 단단한 판을 같은 장수로 먼저 잰다) | Table 5 · 6 (카드 §4-D · §12-3) | [본문] · 비 [카드 산술] | 저자는 장치 보정을 했다고 적는다 (p.4) · 남은 눌림과 층 사이 틈을 가르는 자료는 없다 · 황화물은 다른 시험기로 쟀다
- [m] 같은 카드 | **문헌 역학 값을 받는 칸 다섯: 바인더 · 밀도와 분모 · 누른 이력 · 시료 꼴 (판 하나 / 더미) · 기울기를 뽑은 구간.**  우리 쪽 = 단계 0 | 카드 §12-2 | [카드 해석 · 제안] | —
- [m] 같은 카드 | **바인더 없는 압밀체의 강도를 '떨어지는 응력 ÷ 누른 응력' 으로 재면 계산 (단계 6) 과 같은 비로 만난다.**  우리 쪽 = 단계 6 결과 전 대조 항목 | 카드 §10-3 | [카드 해석 · 제안] | 이 논문에는 누른 응력이 없어 셈할 수 없다

## n — 논문 에이전트 후보
- [n] A. Kato, et al., Mechanical properties of sulfide glasses in all-solid-state batteries, J. Ceram. Soc. Japan 126 (719–727) (2018), https://doi.org/10.2109/jcersj2.18022 (ref 35) | c — 황화물 유리의 탄성 · 역학 자료 모음 (카드 §17) | papers/ 파일 없음 → 카드 없음
- [n] J. Cannarella, et al., Mechanical properties of a battery separator under compression and tension, J. Electrochem. Soc. 161 (2014) F3117–F3122, https://doi.org/10.1149/2.0191411jes (ref 46) | c · m — 얇은 막 더미 압축 시험의 본 (카드 §17) | papers/ 파일 없음 → 카드 없음
- [n] Kwon, T. Y. et al. Three-dimensional networking binders prepared in situ during wet-slurry process for all-solid-state batteries operating under low external pressure. Energy Storage Materials 49, 219–226 (2022) (ref 41) | b · c — 이 시트의 공정 근거 · 바인더 시트의 낮은 압력 운전 (카드 §17) | papers/ 파일 없음 → 카드 없음
- (이미 후보에 있음) ref 56 Riphaus 2018 → 다시 올리지 않는다.

## 카드 문제
- 새 카드의 원문 문제는 카드 §14 에 있다: 결론이 바뀜 3 (시료의 정체 없음 · 압축 "강도" = 시험기 한계 · 압축 계수 = 더미 값) · 값을 옮길 때 조심 11 · 오타 7.
- 다른 카드에서 본 틀린 곳: 없음.  받을 목록 (`to_get_2026_12_24.md` 18번) 의 "인장과 압축으로 깨질 때까지" 는 원문과 다르다 (황화물은 압축에서 깨지지 않았다).
