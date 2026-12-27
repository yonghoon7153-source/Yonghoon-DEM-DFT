# 배치 404 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-28 · 듀엣2 · N-320)

카드 = `dawson2019_grain_boundaries_na3ps4_na3po4_polycrystal_md` (원문 = 본문 9 쪽 + SI 9 쪽 · 크롭 44 = 그림 16 + 표 7 + 식 2 + 근거 문단 19).
서지 (k · l 인용용) = Dawson J. A., Canepa P., Clarke M. J., Famprikis T., Ghosh D., Islam M. S., *Toward Understanding the Different Influences of Grain Boundaries on Ion Transport in Sulfide and Oxide Solid Electrolytes*, Chem. Mater. 2019, 31, 5296–5304, DOI 10.1021/acs.chemmater.9b01794.
재료 = Na₃PS₄ · Na₃PO₄ (nm 다결정 · 고전 힘장 MD).  쪽 = PDF 쪽 (p.1 = 인쇄 5296).

---

## a — 순수 SE 압력별 기공
이 배치에 없음.

## b — 탈압 되돌아옴
이 배치에 없음.

## c — 항복 · 경도 · 크리프
이 배치에 없음 (황화물이 무르다는 말만 있고 값은 없다).

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
이 배치에 없음.

## e — 점접촉 법칙의 큰 변형 한계와 대안
이 배치에 없음.

## f — MPM 접촉 · 해상도
이 배치에 없음.

## g — 2D → 3D
이 배치에 없음 (3D 주기 상자).

## h — DEM 에서 FE · MPM 으로 넘긴 선례
이 배치에 없음.

## i — 복합 양극 압력별 기공
이 배치에 없음.

## j — 카드가 스스로 적은 한계 중 가압 · 탈압과 닿는 것
이 배치에 없음 (압력 · 기공 · 입자 접촉이 없다는 것 자체가 한계).

## k — DEM 의 한계 (서지: Dawson et al., Chem. Mater. 2019, 31, 5296–5304)
- [k] dawson2019_grain_boundaries_na3ps4_na3po4_polycrystal_md | **말 없음** | — | — | —

## l — 소성변형이 왜 어려운가
- [l] dawson2019_grain_boundaries_na3ps4_na3po4_polycrystal_md | **말 없음** | — | — | —

## m — 받아들일 통찰
- [m] dawson2019_grain_boundaries_na3ps4_na3po4_polycrystal_md | **견주는 두 상자의 결함 농도를 맞추거나, 기준을 바꾼 계산을 함께 싣는다**: 벌크는 Na 빈자리 10 %, 다결정에는 심지 않아 입계의 몫이 수로 안 갈라진다.  3 % 벌크를 기준으로 하면 산화물 108 nm³ 의 비가 400 K 에서 0.59 → 0.92 로 바뀐다 (800 K 에서는 0.60 → 0.63 으로 거의 그대로다).  우리 쪽 = 단계 0 (기준을 결과 전에 적기) · 흐름 밖: MLIP-MD 의 벌크 기준 | p.6 · Fig. S6 (카드 §3-3) | [본문] · [판독 + 카드 산술] | 3 % 벌크도 다결정과 같은 결함은 아니다
- [m] 같은 카드 | **확산 계수는 MSD 곡선의 끝값과 함께 싣는다**: 산화물 2.16 nm³ 의 400 K 는 인쇄값과 SI 의 보기 곡선이 맞지 않는데, 어느 구간을 맞췄는지 적혀 있지 않아 가릴 수 없다.  600–800 K 의 감소는 그 곡선에서도 보인다.  우리 쪽 = 흐름 밖: MLIP-MD 표 | Fig. S2 (카드 §3-6) | [판독 + 카드 산술] | 보기 곡선 하나뿐이고, 10 ns 가 지나도 MSD 가 이웃 거리의 제곱에 못 미쳐 곡선 쪽 값도 그대로 확산으로 볼 수 없다
- [m] 같은 카드 | **"황화물은 입계 저항이 작다" 를 쓸 때 재료와 층위를 함께 적는다**: 이 논문은 Na 계의 nm 결정립이고, LPSCl 펠릿 실측은 입계 쪽 저항이 벌크의 2.7–3.4 배다 (`korjus2025_…`).  우리 쪽 = 단계 7 | 카드 §5-1 | [카드 해석] | 실측의 입계에는 입자 접촉이 들어 있을 수 있다

## n — 논문 에이전트 후보
- [n] Bruce, P. G.; West, A. R. The A-C Conductivity of Polycrystalline LISICON, Li2+2xZn1−xGeO4, and a Model for Intergranular Constriction Resistances. J. Electrochem. Soc. 1983, 130, 662−669. | 흐름 밖 — 제목이 말하는 입계 협착 저항의 모형 · 카드 §13 | papers/ 파일 없음
- [n] Yu, C.; Ganapathy, S.; van Eck, E. R. H.; van Eijck, L.; Basak, S.; Liu, Y.; Zhang, L.; Zandbergen, H. W.; Wagemaker, M. Revealing the Relation between the Structure, Li-Ion Conductivity and Solid-State Battery Performance of the Argyrodite Li6PS5Br Solid Electrolyte. J. Mater. Chem. A 2017, 5, 21178−21188. | 흐름 밖 — argyrodite 의 입계 저항이 작다는 쪽 · 카드 §13 | papers/ 파일 없음
- [n] Yu, C.; Ganapathy, S.; de Klerk, N. J. J.; Roslon, I.; van Eck, E. R. H.; Kentgens, A. P. M.; Wagemaker, M. Unravelling Li-Ion Transport from Picoseconds to Seconds: Bulk versus Interfaces in an Argyrodite Li6PS5Cl−Li2S All-Solid-State Li-Ion Battery. J. Am. Chem. Soc. 2016, 138, 11192−11201. | 흐름 밖 — 제목이 말하는 벌크 ↔ 계면 Li 수송 · 카드 §13 | papers/ 파일 없음
- [n] Dawson, J. A.; Canepa, P.; Famprikis, T.; Masquelier, C.; Islam, M. S. Atomic-Scale Influence of Grain Boundaries on Li-Ion Conduction in Solid Electrolytes for All-Solid-State Batteries. J. Am. Chem. Soc. 2018, 140, 362−368. | 흐름 밖 — 산화물 입계 계산의 앞 편 · 카드 §13 | papers/ 파일 없음
- (이미 받을 목록에 있음) Krauskopf, Culver, Zeier 2018 *Inorg. Chem.* 57, 4739.

## 카드 문제
- 이 카드 안에서 찾은 문제 없음.
- 이웃 카드: `doux2020_pressure_effects_sulfide_se_jmca` 327 줄의 "카드 없음" 이 이 카드로 낡았다 (고치지 않았다).
