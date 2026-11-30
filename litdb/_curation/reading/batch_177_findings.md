# batch 177 — 정독 질문 a–n 의 근거 (한 편 · 2026-11-29 · 후보 표 N-108)

대상: `rosner2026_sulfide_se_dry_film_electrochemical_stability` · 흐름 밖: 건식 SE 분리막의 PTFE 환원과 음극 계면 · 정본 확인 못 함 (API) → 메인 세션: 중복 카드 없음 · 🔗 8 [메인 세션 대조 2026-11-30].  
서지: Maria Rosner, Sahin Cangaz, Felix Hippauf, Susanne Dörfler, Burak Aktekin, Thomas Meyer, Anja Henss, Thomas Abendroth, Holger Althues, Jürgen Janek, Stefan Kaskel. *Analysis of the Electrochemical Stability of Sulfide Solid Electrolyte Dry Films for Improved Dry-Processed Solid-State Batteries*. *Advanced Functional Materials* **36** (2026) e18517. DOI `10.1002/adfm.202518517`. 온라인 2025-10-09.

## a — 순수 SE 압력별 기공 곡선

이 배치에 없음

## b — 탈압 되돌아옴과 측정법

이 배치에 없음

## c — 항복·경도·크리프

이 배치에 없음

## d — 단단한 입자 하중 몫·재밍

이 배치에 없음

## e — 점접촉의 범위와 대안

이 배치에 없음

## f — MPM 접촉·해상도

이 배치에 없음

## g — 2D 결과의 3D 전이

이 배치에 없음

## h — DEM에서 FE·MPM으로 넘긴 선례

이 배치에 없음

## i — 복합 양극의 압력별 기공

이 배치에 없음

## j — 가압·탈압 계산과 닿는 실험 한계

- [j] `rosner2026_sulfide_se_dry_film_electrochemical_stability` | “In cell setups with a uniaxial compression step during assembly, thick SE pellets are beneficial, as thin layers can be affected strongly by any pressure inhomogeneity.” 실험실 두꺼운 막/펠릿에서 열화·단락이 늦게 드러나는 점도 함께 지적한다. | 카드 §3-2·4-3·10·11 / 본문 p.4 | [인쇄] | 압력 불균일에 대한 정성 경고. 압력장·탈압률 측정이나 압밀 계산 검증은 아니다.

## k — DEM의 한계

이 배치에 없음

## l — 입자 소성변형 계산이 어려운 이유·우회

이 배치에 없음

## m — 받아들일 통찰

- [m] `rosner2026_sulfide_se_dry_film_electrochemical_stability` | **흐름 밖: 건식막 설계** — 함량 고정 s/f를 먼저 짝짓고 인장과 계면 열화를 함께 본다. 같은 0.5 wt.% PTFE에서 평균 인장강도 약 0.01/0.07 MPa, 기준 표면 F 약 5/15 at.%, 200 h 적정 전하 200/1044 µAh cm⁻²로 강도와 저전위 안정성의 순위가 반대다. | 카드 §3-1·3-3·9 / p.5–10, Fig. 4, 8F, S6; Table S1 | [인쇄] | 인장은 복합막, F는 분리막 표면 값. 단입자 항복이나 벌크 F 조성으로 쓰지 않는다.
- [m] `rosner2026_sulfide_se_dry_film_electrochemical_stability` | **단계 7·결과 전 대조 항목** — σᵢ와 σᵢ/L, σₑ를 따로 기록한다. 펠릿/s-DF에서 σᵢ 3.0/2.6 mS cm⁻¹와 면적당 60/220 mS cm⁻²는 순위가 반대다. f-DF의 별도 전자전도 시험에서는 0 V 주사 전후 1.9×10⁻⁶/1.3×10⁻⁴ S cm⁻¹다. | 카드 §3-2·3-3·6 / p.4, 7, Fig. S2; Table 1 | [인쇄] | 두께·전위 이력·전도종이 다르다. 접촉망을 이 값에 맞추지 않는다.
- [m] `rosner2026_sulfide_se_dry_film_electrochemical_stability` | **흐름 밖: 계면 열화 실험** — 무바인더 바탕을 포함해 Li 적정과 0.1 V SUS 정전위를 나누고, 해체 시 마주 보던 면을 함께 보존한다. 펠릿도 적정에서 42 µAh cm⁻²를 소모하며 f-DF는 막 쪽에도 Li₂S와 LiF가 남는다. | 카드 §3-3·3-4·6 / p.8–11, Fig. 6–9; Table S1 | [인쇄] | 총전하를 바인더 분해량으로 등치할 수 없고, SUS의 전위 모사로 실제 Si 변형을 재현하지 못한다.
- [m] `rosner2026_sulfide_se_dry_film_electrochemical_stability` | **흐름 밖: 수명 보고** — 운전율과 저율 점검을 별도 관측량으로 사전 지정한다. 30 °C·5 MPa의 1300회 뒤 C/50 점검은 82.1%, 같은 축의 1C 운전점은 약 23±2%p 높이다. | 카드 §3-5·9 / p.12–13, Fig. 10B, 20–40% 눈금 사이 보간 | [인쇄·판독] | 82.1%를 1C 유지율로, 60 °C의 ICE를 30 °C 장기 셀의 ICE로 쓰지 않는다.

## n — 직접 이어 읽을 참고문헌 후보

- [n] B. Aktekin, L. M. Riegger, S.-K. Otto, T. Fuchs, A. Henss, J. Janek, Nat. Commun. 2023, 14, 6946. | m: 작은 CTTA 펄스의 선정과 √시간 SEI 성장의 전제. 카드 §3-3·12, 본문 [46] p.7–8, 목록 p.17. | 정본 카드 없음 (papers/ 목록 · 제1 저자 grep) [메인 세션 대조 2026-11-30]
- [n] S. Cangaz, F. Hippauf, F. S. Reuter, S. Doerfler, T. Abendroth, H. Althues, S. Kaskel, Adv. Energy Mater. 2020, 10, 2001320. | m: col-Si/분말 SE의 율시험·3전극 전위 대조 원자료. 카드 §3-2·12, Fig. S3–S4, 본문 [4] 목록 p.16. | 정본 카드 없음 (papers/ 목록 · 제1 저자 grep) [메인 세션 대조 2026-11-30]
- [n] J. Li, Y. Li, S. Zhang, T. Liu, D. Li, L. Ci, ACS Appl. Mater. Interfaces 2022, 14, 55727. | m: Li 접촉 시 탈불소화가 전자 차단과 부동태화에 미치는 영향의 원근거. 카드 §3-3·3-4·12, 본문 [40] p.2, 7–8, 목록 p.16. | 정본 카드 없음 (papers/ 목록 · 제1 저자 grep) [메인 세션 대조 2026-11-30]

## 카드 문제

- **서지:** N-108·schmitt L413 유래 표기의 *36 (2025) e18517*에서 2025는 온라인 해(p.16)다. 첫 쪽 권 서지는 **2026, 36, e18517**. queue의 Subject·DOI는 일치한다. 제공되지 않은 이웃 카드의 수치 인용과 동저자·동년 카드는 독립 대조 불가: 정본 확인 못 함 (API).
- **원문 내부 불일치 — 배수·단위·전극:** p.7의 s-DF 초기 ‘20-fold’와 Table 1의 2.5×10⁻⁹/(5.0×10⁻¹⁰)=5.0배가 다르다. Fig. S1 캡션 0.5 V s⁻¹와 그림 안·p.4의 0.5 mV s⁻¹는 1000배 차이다. Fig. 5와 서술의 CA 금속은 SUS/steel, p.15 방법은 Ni. SUS의 WE/CE 명명도 일관되지 않는다.
- **원문 내부 불일치 — 적정 기준:** p.15의 부호 표기와 같은 쪽의 −0.52 V vs In/InLi = +0.10 V vs Li⁺/Li 환산이 어긋난다(후자로부터 기준 +0.62 V). 해당 환산의 재적정 문턱은 +0.06 V, Fig. S10 설명은 +0.05 V. SI의 이상화와 실제 In/InLi 스택을 구분한다.
- **원문 내부 불일치 — 기하·용량·파우치 조건:** 펠릿의 근사 두께/이온전도도로 계산하면 3.0/0.040=75 mS cm⁻², 보고값은 60. 파우치 Si의 재료 설명은 3.5, 조립·결과는 2.8 mAh cm⁻²(후자는 2.8/2.3≈1.22로 n/p와 일치). Fig. 10B의 5 MPa·1300회와 p.15 방법의 25 MPa·1000회를 합치지 않는다. Fig. S19에는 5 MPa·1000회와 1C=3 mA cm⁻²가 따로 적혀 있다.
- **원문 내부 표기·범위:** p.13–14 파우치 XPS 본문 참조는 Fig. 10A/B이지만 실제는 Fig. 11A/B. p.4·14의 NMC 화학식은 C 표기, 명칭은 cobalt. p.12의 무용매 주장은 p.14 용매 기반 LZO 전처리와 범위를 구별해야 한다. Fig. 6 한 곡선의 끝점과 Table S1의 200 h 평균은 서로 다른 통계량이다.
- **n 후보 정리 [메인 세션 대조 2026-11-30]:** Lee 2023 *Adv. Funct. Mater.* 33, 2301341 (ref. [27]) = 정본에 카드 있음 (`lee2023_dry_processed_sse_film_ptfe_fibrillation_bilayer`) → 🔗 연결 · n 에서 뺌.
- **메인 세션 대조 [2026-11-30]:** 약 55 값(Table 1 · Table S1 · p.4–15 조건 · 서지 · 날짜 · ref. [4] [27] [40] [46] 권 · 쪽 · 해)과 판독(Fig. 2 · 5 · 6 · 8F · 9 · 10 · S1 · S5 · S6 — 크롭 화소 대조)이 원문 · 렌더와 같다. 틀린 값 없음. 정본에 이 논문 중복 카드 없음(인용 카드 schmitt2026 L413 · heck2026 L306 — schmitt2026 L413 의 ‘카드 없음’ 은 이 카드가 들어가면 낡는다 · 남의 카드는 고치지 않음).
