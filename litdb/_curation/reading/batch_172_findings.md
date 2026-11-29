# batch 172 — 정독 질문 a–n 의 근거 (한 편 · 2026-11-29 · 후보 표 N-103)

대상: `gyulai2023_dry_electrode_calender_powder_premixing_homogeneity` — 흐름 밖: 건식 예비 혼합 → 캘린더 성형 품질 → 전극 성능.  
서지: Andreas Gyulai, Werner Bauer, Helmut Ehrenberg. *Dry Electrode Manufacturing in a Calender: The Role of Powder Premixing for Electrode Quality and Electrochemical Performance*. ACS Applied Energy Materials **6** (10), 5122–5134 (2023). DOI `10.1021/acsaem.2c03755`.

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음

## b — 탈압 되돌아옴과 측정법

이 배치에 없음

## c — 항복·경도·크리프와 환산

이 배치에 없음

## d — 단단한 입자의 하중 몫·재밍

이 배치에 없음

## e — 큰 변형의 점접촉 대안과 피팅 수

이 배치에 없음

## f — MPM 접촉·다물체·해상도

이 배치에 없음

## g — 2D에서 3D로 전이

이 배치에 없음

## h — DEM에서 FE·MPM으로 넘긴 선례

이 배치에 없음

## i — AM + SE 복합 양극의 압력별 기공

이 배치에 없음

## j — 가압·탈압 계산과 닿는 저자 명시 한계

- [j] gyulai2023_dry_electrode_calender_powder_premixing_homogeneity | 롤의 feed/nip 각과 마찰 조건은 수치 근사가 가능하지만 정량화하기 어려운 입력이 많아 정확도가 제한된다고 적는다. 간극은 고정 입력이 아니라 가동 롤과 재료압의 결과다. | 카드 §4-1·4-3 / p.2, Fig. 1 | [인쇄] | 입자 소성 계산의 오차 상한이나 DEM 한계 진술은 아니다.
- [j] gyulai2023_dry_electrode_calender_powder_premixing_homogeneity | “It has to be noted that the friction measurements were done at room temperature due to the limitations of the equipment.” 실온 계수를 180 °C 롤의 접촉 입력으로 쓰지 못한다. | 카드 §3-2·10 / p.5–6, Fig. 3 | [인쇄] | PVDF 융점 약 165 °C 이상에서의 윤활 증대는 저자 예상, 고온 계수는 미측정.
- [j] gyulai2023_dry_electrode_calender_powder_premixing_homogeneity | HIM 0.1 m/min에서 10% 시트가 약 225 µm, 20%는 약 116 µm. 저자는 반복 재현됐으나 설명을 찾지 못했다고 명시. | 카드 §3-4 / p.7, Fig. 6a–b | [판독] y 주눈금 60 µm, 표지 중심 ±3–6 µm; 재현성 서술 [인쇄] | 공급·전단·가압이 결합된 예외이지 탈압 실험이 아니다.

## k — DEM의 한계를 직접 뒷받침하는 문장

이 배치에 없음

## l — 입자 소성변형 계산의 어려움·우회·비용

이 배치에 없음

## m — 받아들일 통찰

- [m] gyulai2023_dry_electrode_calender_powder_premixing_homogeneity | **단계 5·7 / 흐름 밖: 혼합 종료 판정** — 덩어리 해체와 AM별 재분배를 다른 지표로 둔다. MIM은 LIM보다 분말 비저항이 낮지만(226 대 1793 Ω·cm) 균열이 남고 C/20 용량은 낮다(145 대 160 mAh/g). | 카드 §3-1·3-5·3-7 / p.4–5, 9–10, Fig. 2·10, SI Fig. S5 | [인쇄], 균열은 SI 쪽 영상 | 단절된 AM의 양, SE 피복률은 측정하지 않았다.
- [m] gyulai2023_dry_electrode_calender_powder_premixing_homogeneity | **단계 0·6 / 결과 전 대조 항목** — 가공 중 간극, 나온 시트 두께, 라미네이션 후 시험 전극 두께를 별도 열로 둔다. 최소 wedge 80 µm와 HIM 최종 72.1 ± 4.4 µm의 차이를 회복량으로 해석하지 않는다. | 카드 §3-4·3-5·4-1 / p.3, 6–7, 10, Fig. 5–6, Table 2 | [인쇄] | 같은 재료점의 제하 궤적이 없다.
- [m] gyulai2023_dry_electrode_calender_powder_premixing_homogeneity | **흐름 밖: 롤 성형 창** — 두께를 얻지 못한 조건도 성공/실패 지도에 남긴다. 5 m/min·30%는 세 배합 모두 실패하므로 혼합 강도뿐 아니라 공급 방식을 기록한다. | 카드 §3-3 / p.6, Fig. 4 | [인쇄]·[판독] 이산 기호 | 무가압 수동 공급의 결과이며, LIM의 별도 한 점은 본문과 충돌.
- [m] gyulai2023_dry_electrode_calender_powder_premixing_homogeneity | **단계 7 / 흐름 밖: 전극 수송 검증** — 절대 고율 용량과 저율 대비 유지율을 함께 제시. MIM 58/145 ≈ 40%, HIM 70/169 ≈ 41%여서 절대 3C 순위만큼 수송 능력이 다른 것은 아니다. | 카드 §3-7 / p.9–10, Fig. 10, Table 2 | [카드 산술] 본문 대표 `Q₃C/Q_C/20` | 두께·공극률·로딩이 다르며, 전자·이온 저항 분담을 역산할 수 없다.

## n — 추가 정독 후보

- [n] Meyer, C.; Weyhe, M.; Haselrieder, W.; Kwade, A. Heated Calendering of Cathodes for Lithium-Ion Batteries with Varied Carbon Black and Binder Contents. *Energy Technol.* 2020, 8, 1900175. | m: 열간 캘린더에서 첨가제 함량 효과와 예비 혼합에 의한 *분포* 효과를 구별할 대조. 카드 §4·12, 원문 p.2·12 ref 18 | 정본 카드 없음 (papers/ 목록 · 논문 번호 grep — 인용 카드만 있음) [메인 세션 대조 2026-11-30]
- [n] Lee, R. S.; Schwartz, E. G. An analysis of roll pressure distribution in powder rolling. *Int. J. Powder Metall.* 1967, 3, 83–91. | j·m: 간극·선하중과 국부압력 분포의 관계, Fig. 1 영역 해석의 적용 조건. 카드 §4·12, 원문 p.2·12 ref 19 | 정본 카드 없음 (papers/ 목록 · 제목 grep) [메인 세션 대조 2026-11-30]
- [n] Heubner, C.; Nickol, A.; Seeba, J.; Reuber, S.; Junker, N.; Wolter, M.; Schneider, M.; Michaelis, A. Understanding thickness and porosity effects on the electrochemical performance of LiNi₀.₆Co₀.₂Mn₀.₂O₂-based cathodes for high energy Li-ion batteries. *J. Power Sources* 2019, 419, 119–126. | m: 같은 계열 양극에서 두께·공극과 고율 응답의 관계를 분리해 볼 근거. 카드 §3-7·12, 원문 p.10·13 ref 42 | 정본 카드 없음 (papers/ 목록 · 제1 저자 grep) [메인 세션 대조 2026-11-30]

## 카드 문제

- **원문 내부 불일치 — 성형 지도:** LIM 5 m/min·10%가 Fig. 4a에서는 성공이고 p.7에서는 실패다. 그림 기준 8/12, 해당 점을 실패로 세면 `(8−1)/12=7/12`. Fig. 6a의 겹친 점으로 정오를 확정할 수 없다.
- **원문 내부 불일치 — 시험 전극:** p.10은 NMP 공극률이 HIM보다 높다고 하나 Table 2의 표시 평균 차는 `0.30−0.30=0.00`. p.4의 200 µL와 Ø12 mm 및 Table 2 AM 로딩을 쓰면 `200/[π·0.6²·(17.5–22.3)] = 약 7.93–10.11 µL/mg_AM`으로, 기재된 18–20 µL/mg와 맞지 않는다.
- **원문 내부 불일치 — 장수명:** p.11의 시작값과 손실을 빼면 말기 MIM `149−15≈134`, HIM `145−18≈127 mAh/g`. Fig. 11은 HIM 약 130, MIM 약 123으로 순서가 반대다. 집단명을 교정하지 않고 둘 다 보존했다.
- **원문 내부 불일치 — 캡션·축:** Fig. 7a는 캡션 green/실제 빨강. Fig. 10은 용량 축/캡션 ‘discharge currents’의 표준편차. Fig. S8 상단은 캡션 potential steps/실제 y축 current. Fig. S8 단일 응답의 비저항 판독값과 Fig. 2d 반복 평균도 구별해야 한다.
- **해석 범위:** 초록의 ‘불완전 균질화에서 낮은 과전압’을 LIM까지 일반화하면 Fig. 9·p.8과 맞지 않는다. 같은 저자·같은 해 중복 카드는 정본에 없다(파일 목록 · DOI · ‘Gyulai’ — 인용 카드만) [메인 세션 대조 2026-11-30]. 후속 두 카드(b17 L424 · b01 L274·L532)의 실제 문구는 대조하지 않았다.
- **n 후보 정리 [메인 세션 대조 2026-11-30]:** 세 후보(Meyer 2020 · Lee & Schwartz 1967 · Heubner 2019) 모두 정본 카드 없음 — n 그대로. 🔗 은 인용·관련 카드 4(tao2023 · horst2025 · diener2022 · asylbekov2023). queue 내부 표제 이외에 제공된 후보 서지의 저자·권·쪽·DOI 오류는 확인되지 않았다.
