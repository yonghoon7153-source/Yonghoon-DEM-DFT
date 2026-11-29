# batch 171 — 정독 질문 a–n 의 근거 (한 편 · 2026-11-29 · 후보 표 N-102)

대상: `behjani2017_dem_seeded_granulation_continuous_drum_cohesion_number` · 정본 확인 못 함 (API) → 메인 세션: 중복 카드 없음 · 🔗 5 [메인 세션 대조 2026-11-30]  
서지: Mohammadreza Alizadeh Behjani, Nejat Rahmanian, Nur Fardina bt Abdul Ghani, Ali Hassanpour. An investigation on process of seeded granulation in a continuous drum granulator using DEM. *Advanced Powder Technology* 28 (2017) 2456–2464. DOI `10.1016/j.apt.2017.02.011`.

## a — 순수 SE 압력별 기공 곡선

이 배치에 없음

## b — 탈압 때의 되돌아옴과 측정법

이 배치에 없음

## c — 항복·경도·크리프 및 일축 환산

이 배치에 없음

## d — 단단한 입자의 하중 몫·재밍

이 배치에 없음

## e — 큰 변형에서의 점접촉 붕괴 범위와 대안

이 배치에 없음

## f — MPM 접촉·강체 결합·해상도

이 배치에 없음

## g — 2D → 3D 전이

이 배치에 없음

## h — DEM에서 FE·MPM으로 넘긴 선례와 시점

이 배치에 없음

## i — 복합 양극의 압력별 기공

이 배치에 없음

## j — 가압·탈압 계산과 닿는 저자의 한계 진술

이 배치에 없음

## k — DEM의 한계를 직접 말한 근거

- [k] `behjani2017_dem_seeded_granulation_continuous_drum_cohesion_number` · Behjani et al., 2017, *Advanced Powder Technology* 28, 2456–2464 | 강구 독립 접촉이 깨지는 상대밀도·변형률·겹침률 상한은 **말 없음**. 직접 말한 범위는 “In JKR model, the attractive forces between particles are limited just to the contact zone and are basically assumed to be short range.” | 카드 §3-1·§4(i); p.2 §2.2–2.2.1, p.3 Fig. 3 | [인쇄] | JKR 인력의 범위 및 젖은 바인더 가정이지 고밀도 압밀 DEM의 실패 경계가 아니다.

## l — 소성변형이 어려운 이유와 실제 우회

- [l] `behjani2017_dem_seeded_granulation_continuous_drum_cohesion_number` · Behjani et al., 2017, *Advanced Powder Technology* 28, 2456–2464 | 입자 형상 소성의 난점 자체는 **말 없음**. “To do so, the particles size and shear modulus are selected with the aim of having less computation and avoiding large overlaps during the contacts and then the value of the surface energy is determined on this basis.” 실제 우회는 비용을 줄이려는 조대화·연화 후 \(Coh\)에 맞춰 \(\Gamma\) 하나를 역산하는 것. 표의 입자 \(E=0.24\) GPa, \(\Gamma_{\rm equiv}=2.1\ \mathrm{J/m^2}\), 시드 40개, 8:1 미분 32,000개, 물리시간 20 s | 카드 §3-1·3-2·§4(ii); p.3–4 식 (5)–(8)·Table 1·§3, p.6 §3.2, p.8 §3.4 | [인쇄] | 항복 맞춤이 아니며 드럼의 형상·접촉 대조까지다. 실행시간·실험 피복 오차 [미확인].

## m — 받아들일 통찰

- [m] `behjani2017_dem_seeded_granulation_continuous_drum_cohesion_number` | 후보 D0 · 흐름 밖: 점착 믹싱 — 조대화 조건에 \(R^*,E^*,\rho,\Gamma\)와 기준 쌍을 함께 적는다. 8 mm 시드에서 미분만 2→1 mm로 바꾸면 같은 입력의 시드–미분 \(Coh\)가 \((0.8/0.444\ldots)^{8/3}\simeq4.8\)배가 될 수 있다. | 카드 §3-1·§9; p.3 식 (2)·(4)·(8), p.4 Table 1, p.8 §3.4 | [인쇄]·[카드 산술] | 같은 미분 부피와 같은 접착 상사는 다르다. 건식 재료로 절대값 전이 금지.
- [m] `behjani2017_dem_seeded_granulation_continuous_drum_cohesion_number` | 단계 0·7 · 흐름 밖: 피복 판정 — 시드별 직접 접촉 분포와 독립/다중 시드 집합 영상을 함께 등록한다. 스쿱 50 rpm의 3·5 J/m²는 접촉 수가 비슷하나 전자는 개별 피복, 후자는 덩어리화다. | 카드 §3-6·§6·§9; p.7–8 Fig. 14·15 | [인쇄]·[판독] | 기공·접촉면적·전도도 판정은 아니다.
- [m] `behjani2017_dem_seeded_granulation_continuous_drum_cohesion_number` | 흐름 밖: 시간 비교 — 공급 종료 시점을 표시하고 이후의 접촉·운동을 따로 비교한다. 단순 10 rpm의 높은 접촉은 입구 적체이며, 8:1은 공급 종료 8 s 후에도 contact ratio가 증가한다. | 카드 §3-4·3-7·§6; p.4–6 Fig. 7–9, p.8–9 Fig. 16 | [인쇄]·[판독] | 정상 연속 공정의 배출수율이 아니다.
- [m] `behjani2017_dem_seeded_granulation_continuous_drum_cohesion_number` | 단계 7 · 흐름 밖: 입도별 피복 후처리 — 한 시드를 미분 속에서 굴려 실용 포화 기준과 기하 최대를 따로 구한다. 4:1의 실용값 65 대 기하 추산 \(88\pm2\); 총접촉 정규화와 개별 피복에 어느 값을 썼는지 각각 기록한다. | 카드 §3-5·3-7·§6; p.6–8 Fig. 11·16·17 | [인쇄] | 한 시드 시험의 순간 최대와 실용 기준은 다르며 8:1 실용값은 [미확인].

## n — 원문을 더 볼 논문 후보

- [n] N. Rahmanian, M. Ghadiri, X. Jia, Seeded granulation, Powder Technol. 206 (2011) 53–62. | m — Fig. 2 배치 영역도와 \(Coh\) 환산에 사용한 실험 기준의 출처(카드 §3-1·3-3·§12, ref [12]). | 정본 카드 없음 (papers/ 목록 · 제1 저자 grep — 인용 카드만 있음) [메인 세션 대조 2026-11-30]
- [n] N. Rahmanian, M. Ghadiri, Strength and structure of granules produced in continuous granulators, Powder Technol. 233 (2013) 227–233. | m — 시뮬레이션의 접촉 수 대리량을 실제 연속 과립의 구조·강도와 어떻게 비교할지 확인(카드 §12, ref [13]). | 정본 카드 없음 (papers/ 목록 · 제1 저자 grep — 인용 카드만 있음) [메인 세션 대조 2026-11-30]
- [n] A. Hassanpour, M. Pasha, L. Susana, N. Rahmanian, A.C. Santomaso, M. Ghadiri, Analysis of seeded granulation in high shear granulators by discrete element method, Powder Technol. 238 (2013) 50–55. | k·m — 높은 전단의 선행 DEM과 반발계수로 점성 소산을 대신하는 절차의 근거(카드 §0-1·§4·§12, ref [14]). | 정본 카드 없음 (papers/ 목록 · 제1 저자 grep — 인용 카드만 있음) [메인 세션 대조 2026-11-30]
- [n] U.K. Deiters, ‘‘Coordination numbers for rigid spheres of different sizes—estimating the number of next-neighbour interactions in a mixture” by G.H. Eduljee, Fluid Phase Equilib. 12 (1983) 193–197. | m — 구 지름비별 기하 배위수 추산과 실용 피복 분모의 차이 확인(카드 §3-5·§12, ref [34]). | 정본 카드 없음 (papers/ 목록 · 저자 grep) [메인 세션 대조 2026-11-30]

## 카드 문제

- **서지**: 후보 N-102·b07 L231에서 유래한 세 저자 서지는 Nur Fardina bt Abdul Ghani를 누락했다. p.1 저자는 네 명, 머리글은 M.A. Behjani et al.이다. 권·연도·쪽·DOI는 일치하고 호 `(10)`은 받은 첫 쪽에서 미확인. 메인 세션 메모의 빈 PDF 문서정보 칸을 저자 없음으로 읽지 않는다.
- **2차 인용**: b02 L266의 응집수 원전은 맞다. b07 L231 꼬리의 “SJKR + 낮은 반발 (액체 다리)”는 일부만 맞는다. p.2 §2.2와 p.4 Table 2에서 확인되는 것은 **Hertz–Mindlin with JKR**, \(e=0.2\), 표면장력·점성 소산의 대리 표현이다. 명시적 액교 법칙은 없다.
- **원문 내부 불일치 — 속도·캡션**: p.4 §3의 10·50·100 rpm은 p.7 Fig. 12의 스쿱 30·50·100 rpm과 일치하지 않는다. p.6 Fig. 8 캡션 끝의 50 rpm은 세 속도 행 중 하나뿐이다. Fig. 12의 세로축은 과립 수가 아니라 접촉 수다.
- **원문 내부 불일치 — 피복 수치**: p.7 Fig. 13의 본문 56%와 막대 약 58%에 차이가 있다 [카드 산술: 40개 기준 \(0.56\times40=22.4,\ 23/40=57.5\%\)]. p.6의 65는 Fig. 11의 순간 최대(약 70 · 5.0–5.3 s)가 아닌 실용 기준이다 [메인 세션 대조 2026-11-30]. p.9의 10–50% 요약과 달리 Fig. 13·17에는 0–10%도 있다.
- **원문 내부 불일치 — 분모를 같게 읽을 때**: 8:1·20 s에서 Fig. 16의 \(8.5/40=21.25\%\)는 Fig. 17의 구간 하한 가중평균 약 23.25%보다 작다 [카드 산술, §11]. 이론 배위수로 나눈 전체 접촉과 실용 피복 분포를 같은 척도로 합치지 않는다. 8:1 실용 분모는 [미확인].
- **첨부·정본**: f1·f12 번호 공백 경고와 달리 Fig. 1·12 모두 첨부로 확인했다. 정본 중복·동년 별도 카드 없음(파일 목록 · DOI · ‘Behjani’) [메인 세션 대조 2026-11-30].
- **n 후보 정리 [메인 세션 대조 2026-11-30]:** Thornton & Ning 1998 *Powder Technol.* 99, 154 (ref. [26]) = 정본에 카드 있음 (`thorntonning1998_adhesive_elastoplastic_contact`) → 🔗 연결 · n 에서 뺌.
- **카드 판독 정정 [메인 세션 대조 2026-11-30]:** 카드 §3-5 Fig. 11 — 약 4.6 s 67, 약 5.0–5.3 s 70(관측 최대), §11 표 “순간 최대 약 70”으로 고침(그림 벡터 경로 추출). 그 밖에 대조한 약 50 값 · 서지는 고칠 것 없음.
