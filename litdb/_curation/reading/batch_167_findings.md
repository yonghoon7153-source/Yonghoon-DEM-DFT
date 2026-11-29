# batch 167 — 정독 질문 a–n 의 근거 (한 편 · 2026-11-29 · 후보 표 N-98)

대상: `hong2022_li_conducting_ionomer_binder_dry_composite_cathode` — 건식 이오노머 복합 양극 실험.  
서지: Seung-Bo Hong, Young-Jun Lee, Un-Hyuck Kim, Cheol Bak, Yong Min Lee, Woosuk Cho, Hoe Jin Hah, Yang-Kook Sun, Dong-Won Kim. All-Solid-State Lithium Batteries: Li⁺-Conducting Ionomer Binder for Dry-Processed Composite Cathodes. *ACS Energy Lett.* **2022**, *7*, 1092–1100. DOI `10.1021/acsenergylett.1c02756` [인쇄 본문 p.1].

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음. 순수 Li₆PS₅Cl의 310 MPa는 펠릿 제조 조건이고 4.1 mS cm⁻¹는 전도도다 [인쇄 SI S2, 본문 p.2]. 진밀도나 가압·제하 상태별 기공 측정은 없다.

## b — 압력을 뺄 때 되돌아오는 양과 방법

- [b] `hong2022_li_conducting_ionomer_binder_dry_composite_cathode` | **국소 압입** 최대 0.5 mN에서 하중 제거, 회복한 깊이/최대 압입 깊이 = PTFE 0.47, 이오노머 0.66 | 카드 §3-4·§4·§6; p.5, SI S4·S18, Fig. S12 | [인쇄] | 복합 양극의 압흔 회복이다. 순수 SE나 430 MPa 성형 전극 전체의 탈형 두께 회복은 측정하지 않았다.

## c — 항복·경도·크리프와 환산

이 배치에 없음. 나노압입 하중–깊이와 SAICAS 힘은 제시하지만 경도·항복·크리프 값이나 일축 항복으로의 환산은 보고하지 않는다.

## d — 단단한 입자의 하중 몫·재밍

이 배치에 없음.

## e — 큰 변형에서 점접촉 법칙의 한계와 대안

이 배치에 없음.

## f — MPM 접촉·강체·해상도·수치 오차

이 배치에 없음.

## g — 2D에서 3D로의 전이

이 배치에 없음. 단면 SEM·면내 화학 지도는 있으나 차원 전이를 시험하지 않았다.

## h — DEM에서 FE·MPM으로 넘긴 선례

이 배치에 없음.

## i — 복합 양극의 압력별 기공

이 배치에 없음. 430 MPa로 성형한 전극의 초기·순환 후 단면 비교는 있으나 가압 단계별 또는 탈압 후 기공률 곡선은 없다 [인쇄 SI S2, p.5, Fig. 3].

## j — 가압·탈압 계산과 닿는 한계

- [j] `hong2022_li_conducting_ionomer_binder_dry_composite_cathode` | 제조 직후에는 무바인더까지 밀착해 보이지만 순환 후에는 무바인더·PTFE의 입자 둘레에 큰 void가 보인다. 저자는 PTFE 지연 열화를 반복 부피변화 중 섬유상 접착력의 한계로 해석한다. | 카드 §3-5·§10–11; p.3·5, Fig. 1b·Fig. 3 | [인쇄·단면 관찰] | 초기 압밀 상태만으로 장기 접촉을 판정하기 어렵다는 **실험적 경계**다. 저자가 가압·탈압 모델의 한계를 분석한 것이 아니다.

## k — DEM의 한계를 직접 말한 근거

이 배치에 없음. Hong 등(2022, *ACS Energy Letters*)은 DEM을 사용하지 않았고, 단단한 구·독립 점접촉의 유효 범위에 관한 인용문도 없다.

## l — 입자 소성 계산이 어려운 이유·우회·비용

이 배치에 없음. Hong 등(2022, *ACS Energy Letters*)은 냉간 성형 시 밀착을 Li₆PS₅Cl의 연성으로 해석하지만 입자 소성 계산의 어려움이나 수치적 우회법을 다루지 않았다.

## m — 바로 받아들일 통찰

- [m] `hong2022_li_conducting_ionomer_binder_dry_composite_cathode` | **흐름 밖: 건식 바인더 비교.** PTFE↔이오노머의 70:25:3:2 동일 질량비 대조와, SE로 보충한 무바인더 70:27:3 대조를 다른 행에 둔다. | 카드 §0·§3-1·§9; p.2, SI S2 | [인쇄] | 무바인더 비교까지 ‘바인더만 달라짐’으로 처리하면 SE 분율 변화가 가려진다.
- [m] `hong2022_li_conducting_ionomer_binder_dry_composite_cathode` | **단계 0·7, 결과 전 대조 항목.** NCM 내부 공극과 NCM 둘레 틈을 구별하고 초기/순환 후의 시점을 적는다. 접촉 유지(Fig. 3·4)와 Li⁺ 전도 참여(Fig. S1–S3)를 별도 관측량으로 둔다. | 카드 §3-4·§3-5·§8–9; p.2·5–6, SI S6–S8 | [인쇄·영상 관찰] | 단면의 인접만으로 3D 전도 연결을 판정하지 않는다.
- [m] `hong2022_li_conducting_ionomer_binder_dry_composite_cathode` | **단계 6·U3·R4, 보고 방법.** 하중–깊이와 최대·잔류·회복 깊이를 함께 기록한다. Fig. S12의 두 전극은 회복 거리가 약 10 µm로 비슷하지만 최대 깊이가 달라 회복률이 0.47/0.66이다. | 카드 §3-4·§6·§9; p.5, SI S18, Fig. S12 | 회복 거리 [판독, 5 µm 눈금, 끝점 ±0.3–0.5 µm], 비율 [인쇄] | 국소 압입의 **정의만** 가져온다. 전극층 탈압률로 쓰지 않는다.
- [m] `hong2022_li_conducting_ionomer_binder_dry_composite_cathode` | **흐름 밖: 전지 성능표.** 질량 로딩으로 같은 율속의 면적용량을 검산한다. `0.0169×180.7≈3.05`는 0.1 C, `0.0169×159.0≈2.69 mAh cm⁻²`는 0.5 C 초기다. | 카드 §3-2·§9·§11; p.3, SI S2·S16, Table S1 | 3.05 및 입력값 [인쇄], 0.5 C 면적용량 [카드 산술] | 같은 문헌 표 행의 두 열도 동일 율속이라고 가정할 수 없다.

## n — 참고문헌 중 추가 정독 후보

- [n] Zhang, W.; Weber, D. A.; Weigand, H.; Arlt, T.; Manke, I.; Schröder, D.; Koerver, R.; Leichtweiss, T.; Hartmann, P.; Zeier, W. G.; et al. Interfacial Processes and Influence of Composite Cathode Microstructure Controlling the Performance of All-Solid State Lithium Batteries. ACS Appl. Mater. Interfaces 2017, 9, 17835–17845. | m: 복합 양극 미세구조와 셀 임피던스의 계면 배정 근거. 카드 §6·§12, 본문 [36], p.9. | 정본 카드 없음 (papers/ 목록 · 제목 grep — 인용 카드만 있음) [메인 세션 대조 2026-11-30]
- [n] Byun, S.; Yu, J.-H.; Choi, J.; Yun, S.; Roh, Y.; Dzakpasu, C. B.; Park, S. H.; Oh, J.-G.; Hong, B. K.; Lee, Y. M. Unraveling the Cohesive and Interfacial Adhesive Strengths of Electrodes for Automotive Fuel Cells. J. Power Sources. 2020, 455, 227928. | m: 절삭·박리에서 층 내부 응집과 계면 접착을 어떻게 분리하는지 확인. 카드 §4·§12, 본문 [46], p.9. 다른 전극 재료임. | 정본 카드 없음 (papers/ 목록 · 제목 grep) [메인 세션 대조 2026-11-30]

## 카드 문제

- **원문 내부 불일치:** 본문 p.5에는 `430 Ma`, SI S2의 방법에는 `430 MPa`. 공정 조건은 SI에 따랐다. p.5의 `NMC`도 소재가 바뀌었다는 뜻으로 쓰지 않았다.
- **원문 내부 표 범위·비교 조건:** Table S1은 ‘sulfide-based’ 표이지만 Li₃YCl₆ 행을 포함한다. ‘This work’의 3.05 mAh cm⁻²와 159.0 mAh g⁻¹는 같은 율속의 환산쌍이 아니다(`159.0 × 0.0169 = 2.687`); 90%/300회 역시 서로 다른 회차·온도·율속의 모든 문헌보다 유지율 숫자가 높다는 뜻은 아니다.
- **서지·2차 인용:** 후보 행의 서지는 인쇄 첫 쪽과 일치한다. queue의 `manuscript 1..9`는 문서정보일 뿐이다. b18 L468·b27 L431의 표 행은 제공되지 않아 2차 수치 오류를 확인하지 못했다. `Table S3 · Table S1 #7`을 Hong 자체의 표 위치로 기록하지 않는다. 정본 중복·동년 카드 여부: **정본 확인 못 함 (API)**.
- **n 후보 정리 [메인 세션 대조 2026-11-30]:** 정본에 카드 있음 → 🔗 연결 · n 에서 뺌 — Hippauf 2019 *Energy Storage Mater.* 21, 390 (본문 [25] · `hippauf2019_dry_film_ptfe_sulfide_cathode_sheet`) · Koerver 2018 *Energy Environ. Sci.* 11, 2142 (본문 [35] · `koerver2018_chemomechanical_expansion_partial_molar_volume_operando_stress_ssb`) · Doux 2020 *J. Mater. Chem. A* 8, 5049 (SI [S12] · `doux2020_pressure_effects_sulfide_se_jmca` — 같은 해 `doux2020_stack_pressure_assb` 는 AEM 편으로 다른 논문).
