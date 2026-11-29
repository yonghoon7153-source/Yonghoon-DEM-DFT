<!-- digest 표준 양식 (paper-level STANDALONE · 깊이 기준 = papers/zuo2022_chlorination_cathode_interface.md).
     2026-11-29 litdb-curator · 대피 세션 (claude/evac-2026-11-25) · 우주배터리 트랙. 공유 표 (INDEX · comparison · _curation) 는 메인 세션이 합친다.
     범위: 458 쪽 보고서 중 3장 Power 만 정독 (원본 PDF 쪽 43–75 = 인쇄 쪽 i–ii · 28–59 → 떼어 낸 PDF 33 쪽). 장 밖은 주장 등록부가 가리킨 쪽과 시험 규격 검색 결과 쪽 (인쇄 p.7 · 11 · 65 · 172 · 194) · 'batter' 검색에 걸린 문단 (p.212 히터 · p.408 요약 등) 만 텍스트로 봤다 — 그림 추출은 전력 장만.
     그림: 도구가 이 보고서의 장 번호 라벨 ('Figure 3.1' → 라벨 '3') 과 'Table 3-5' 꼴을 못 읽어 그림 1 장만 뽑고 6 장을 중복으로 버렸다 → 그림 7 · 표 8 종 (13 크롭) 을 PDF 좌표로 손으로 잘랐다 (figures.json manual_crop · recrop 사유).
     본 것: 그림 7 장 전부 (Figure 3.9 는 500 dpi 확대 두 장 더) · 표 3-4 · 3-5 · 3-6 · 3-7 은 이미지로 열 정렬을 대조 · 나머지 표 (3-1 · 3-2 · 3-3 · 3-8) 는 모음 그림으로 크롭 경계만 봤다 (값은 PDF 텍스트). 우리 계산값은 싣지 않는다 (위치만). -->

# State-of-the-Art Small Spacecraft Technology — 3장 Power (발전 · 에너지 저장 · 전력 관리 배분) — Yost · Kempa · Burkhard 외 (NASA/TP−20260003140, May 2026)

> slug `yost2026_nasa_smallsat_soa_power` · 보고서 번호 `NASA/TP−20260003140` (NASA Technical Publication · NASA Ames Research Center · May 2026) · DOI 없음 · type `기술 현황 조사 (survey) — 제조사 공개 자료 · 문헌 · 보도자료 집계 (계산 0 · 실험 0 · NASA 독자 검증 없음)` · PDF 원본 `litdb/inbox/space_archive/nasa_smallsat_soa_2026.pdf` (458 쪽 · 고치지 않음) → 전력 장 떼어 낸 PDF `litdb/inbox/space_archive/nasa_smallsat_soa_2026_power.pdf` (33 쪽 = **원본 PDF 쪽 43–75 = 인쇄 쪽 i–ii · 28–59** · PyMuPDF `insert_pdf(from_page=42, to_page=74)`) · digested `2026-11-29` · status ✅
> 태그 **[외부] [우주]** · 우주배터리 읽기 목록 key `nasa_smallsat_soa_2026` (space-heritage · 시나리오 B · 가설 없음 · 주장 V01, V18)
<!-- space: scenario=B · hyp= · claim=V01,V18 -->

> elements: Li, S, Si, Fe, P, Ga, As, In, Ge
> methods: (없음 — 목록의 계산 · 분석 항목 0 · 이 장은 제조사 자료 · 공개 문헌 · 보도자료를 표로 모은 조사다)

> **저자 (표지 · PDF p.1 · p.4)**: **Bruce D. Yost** · Brian C. Kempa · Craig D. Burkhard (NASA Ames Research Center, Moffett Field, CA) · Luis Santos Soto · David E. Steinfeld (NASA Goddard Space Flight Center) · Samuel M. Pedrotty (NASA Johnson Space Center) · Gabriel F. Benavides (NASA Glenn Research Center) · Sasha V. Weston (MEI, subsidiary of Astrion, Moffett Field).
> 기관 머리 (PDF p.9): NASA Ames Research Center, **Small Spacecraft Systems Virtual Institute** · Director **Bruce Yost** · Editor **Sasha Weston** · 기여 · 검토자 명단에 NASA Glenn (Gabriel Benavides · Jonathan Valenzuela Brok · Thomas Liu · Jeremiah McNatt · Brian Reed) 등.
> ⚠ **전력 장 저자 = 원문에 없음.** 장 머리 (인쇄 i · ii · 28) 에 이름이 없고, 기여자 명단도 장을 나눠 적지 않는다. 기획 bib 의 "NASA (2026)" 는 이 판을 가리킨다고 본다 (기획은 쪽 번호만 적었다 — `## 우주 임무 관점` (b)).
> 판 · 날짜: 표지 · 머리 **May 2026** · 변경 요약 (앞붙이 p.i · PDF p.11) 에서 Power 장은 "Entire chapter updated" · 참고문헌 접속일 대부분 2026-02-16. ⚠ **PDF 메타데이터 Title 은 "NASA Small Spacecraft Technology State of the Art 2025 report"** (CreationDate 2026-04-28 · ModDate 2026-08-03) — 표지가 정본이고 메타데이터는 옛 판 이름을 끌고 온 것으로 본다. 원본 sha256 `df7ecab62786f7d8e9dfa913505e1ff7c0dfa44549bc60c4192cb057be9bcbbd` (떼기 전 · 뒤 같음).
>
> **쪽 표기 규칙 (이 digest 전체)**: **"p.N" = 인쇄 쪽 (꼬리말 번호)** · 원본 뷰어 쪽은 "PDF p.N" 으로 따로 쓴다. 전력 장 안에서 PDF p.N = 인쇄 p.(N − 17) (PDF p.45 = 인쇄 28 · 단 **인쇄 p.45 는 없다** — 꼬리말이 PDF p.61 의 44 에서 PDF p.62 의 46 으로 건너뛴다 · PDF p.62 이후는 인쇄 = PDF − 16). ⚠ **기획 등록부의 'NASA SOA 2026 p.65' 는 원본 PDF 뷰어 쪽이다 (= 인쇄 p.49 · 전고체 절)** — 인쇄 p.65 는 추진 장 §4.5 다 (`## 우주 임무 관점` (c)).
>
> **계보 · 이웃**: 매년 고쳐 내는 판 (첫 판 2013 · 서문 = 앞붙이 p.ii · PDF p.12). litdb 안 이웃 — `turyshev2026b_orbital_ai_dc_eclipse_battery` 가 **옛 판 (SOA 2025 · NTRS 20250000142) 을 [8] 로 인용**한다 (그 digest §4). 그 자매 논문 [1] 의 e_b 150–265 Wh/kg 은 이 판 `Table 3-6` 의 Li-ion "150 – 265+" 와 같은 범위다 (2025 판은 안 봤다 — 같은 출처인지는 미확인).
> 🎤 talk 역링크: 해당 없음 (litdb/talks 인입 대기열에 없음) · Jeff Sakamoto 공저 아님.

---

## 0. 이 digest 를 읽는 법

**이 문서는 논문이 아니다.** NASA 가 해마다 내는 소형 우주선 (SmallSat · CubeSat) 부품 · 기술 현황 카탈로그의 전력 장이다. 수치는 거의 다 **제조사 웹사이트 · 데이터시트 · 보도자료**에서 왔고, 장 머리말이 스스로 *"the information has not been independently verified by NASA subject matter experts and is based on manufacturer-provided or publicly available data"* (p.28) 라고 적는다. 그래서 이 digest 의 수치는 전부 **문헌 소환값 중에서도 2 차 집계값**이다 — 측정 조건이 붙어 있지 않다.

우주배터리 트랙이 이 장을 보는 이유는 셋이다.
1. **소형 위성 배터리의 '현재' 를 한 표로 본다** → `## 3` 의 배터리 현황 종합표 (셀 화학 · 비에너지 · 작동 온도 · 사이클 · 우주 실적 · 황화물 / 전고체 언급) — 원문 표 넷 (`Table 3-3` · `Table 3-4` · `Table 3-5` · `Table 3-7`) 과 비교표 하나 (`Table 3-6`) 를 빠짐없이 옮겼다.
2. **NASA 가 전고체전지를 어떻게 적었나** → '지평선 너머 (On the Horizon)' 절에만 있다. 우주 실적은 JAXA ISS 434 일 한 줄 · 제품 표는 지상 EV 셀 (Solid Power · QuantumScape) · **황화물이라는 낱말은 장 전체에 0 회** (§5.8).
3. **기획 주장 V01 · V18 의 원문 대조** → `## 우주 임무 관점` (c). 답 — **둘 다 '원문에 없음'** (V18 은 GEVS 한 줄만 다른 장에서 부분 지지).

⚠ **읽기 함정 다섯**
1. **인쇄 쪽 ≠ PDF 쪽.** 위 쪽 표기 규칙. 기획이 적은 'p.65' 는 PDF 쪽이다.
2. **본문이 표 번호를 잘못 가리킨다.** p.42 *"Table 3-3 lists battery pack products, organized by specific energy"* — 실제 `Table 3-3` 은 제조사 이름표이고, 팩 표는 `Table 3-5` 이며 회사 이름 순이다 (비에너지 순 아님).
3. **슈퍼커패시터 절 (§3.5.2) 의 인용 번호가 참고문헌 목록과 안 맞는다** — (51) · (54) · (55) 는 목록에서 HESS · PMAD 문헌이고 (56) · (58) 은 목록에 없다 (목록은 (55) 에서 끝난다). `Table 3-6` 의 출처 (56) 도 목록에 없다 (§10-①).
4. **`Table 3-6` 의 온도 · 사이클은 '일반 Li-ion 대 슈퍼커패시터' 표다** — 우주 셀 · 전고체 셀 값이 아니다. 같은 쪽 (p.48) 바로 아래에서 전고체 절이 시작되므로, 표의 −40 °C (슈퍼커패시터 행) 를 전고체 값으로 옮기면 안 된다.
5. **'SOA' 표에 '예상치 (projected)' 가 섞였다** — `Table 3-7` 의 QuantumScape 두 행.

- 그림 · 표 번호는 원문 그대로 적는다 (`Figure 3.6` · `Table 3-5`). ⚠ 웹앱 그림 참조 정규식은 장 번호를 못 읽는다 ('Fig. 3.1' → 키 f3 · 'Table 3-5' → 키 t3) — 이 카드의 키는 `f3_1` … · `t3_5` … 라서 **본문 언급이 그림에 자동 연결되지 않는다** (같은 키가 없어 잘못 연결되지도 않는다 · pan2026 · morrissey2013 박사논문 카드와 같은 처지 · figures.json `key_note`).
- **실제로 본 그림**: `Figure 3.1` `Figure 3.2` `Figure 3.3` `Figure 3.4` `Figure 3.5` `Figure 3.6` `Figure 3.9` — **7 장 전부** (`Figure 3.9` 레이더 차트는 500 dpi 로 왼쪽 · 오른쪽 반을 다시 렌더해 봤다 · scratch · 저장 안 함). 표 이미지는 `Table 3-4` · `Table 3-5` · `Table 3-6` · `Table 3-7` 을 열 정렬 대조용으로 열었다 (텍스트 층의 열 섞임 확인 — 원문 그대로 맞았다).
- **안 본 것**: `Table 3-1` · `Table 3-2` (5 크롭) · `Table 3-3` · `Table 3-8` (3 크롭) 은 모음 그림으로 크롭 경계만 봤다 — 값은 PDF 텍스트에서 옮겼다. 전력 장 밖 그림은 하나도 안 봤다.
- **`Figure 3.7` · `Figure 3.8` 은 원문에 없다** — 본문이 3.6 (p.46) 에서 3.9 (p.47) 로 건너뛴다. 캡션도 본문 언급도 없다 (원문 번호 공백 · 놓친 크롭 아님).
- 표지 — 그림에서만 읽은 값 **`figure-read ≈`** · 원문 값으로 내가 계산한 값 **우리 산수** (식 같이) · 원문에 없는 것 **원문에 없음** · 기획 v3.1 의 숫자 **기획 수치**.

---

## 1. 한 줄 요약

NASA 소형 우주선 기술 현황 2026 판의 전력 장은 **"소형 위성 전력 = 30 % 급 III-V 다접합 태양전지 + COTS Li-ion (주로 18650) + 맞춤 PMAD"** 를 현재 기술로 정리하고 (상용 셀 150–270 Wh/kg · 팩 24 종 57.75–250 Wh/kg · 중앙값 152.5 Wh/kg — 우리 산수), 전고체 · Li–S · 슈퍼커패시터 · HESS · 나노소재는 '지평선 너머' 로 묶는다. **전고체의 우주 실적은 "JAXA 가 ISS 에서 434 일 특성화" 한 문장 (p.49) 뿐**이고, 표 (`Table 3-7`) 는 지상 EV 셀 5 종 (Solid Power 390–560 Wh/kg · QuantumScape 예상치 230–300 Wh/kg) 이며, 황화물 · 작동 온도 · 사이클 · 시험 규격은 한 줄도 없다.

⚠ 그래서 이 장은 **기획 V01 (JAXA 셀의 −40 / −50 °C) 과 V18 (NASA/ESA 배터리 시험 규격) 을 뒷받침하지 못한다** — 둘 다 '원문에 없음' (`## 우주 임무 관점`). 쓸모는 '소형 위성 배터리 시장의 배경 수치' 와 'NASA 가 꼽은 전고체 과제 둘 (낮은 열전도 → 국부 과열 · 열팽창 불일치 → 온도 변화 중 기계 응력)' 이다.

---

## 2. 메타 / 범위 / 장 구성

| 항목 | 내용 |
|---|---|
| 보고서 성격 | NASA STI 'Technical Publication' (보고서 유형 설명 PDF p.3) · 서문 (앞붙이 p.ii · PDF p.12): 공개된 소형 우주선 시스템 정보를 해마다 갱신 · "should not be considered a comprehensive overview" · 업체 언급은 보증 아님 |
| 전력 장의 자리 | 전체 목차 (PDF p.10): 3. Power → 인쇄 p.28 (다음 장 4. In-Space Propulsion → 60) |
| 장 구성 (장 목차 = 장 p.i · PDF p.43) | 3.1 Introduction (28) · 3.2 SOA – Power Generation (29) · 3.2.1 Solar Cells (30) · 3.2.2 Solar Panels & Arrays (31) · 3.3 On the Horizon – Power Generation (38) · 3.3.1 Multi-junction (38) · 3.3.2 URFC (40) · **3.4 SOA – Energy Storage (41) · 3.4.1 Secondary Li-ion Batteries (41) · 3.5 On the Horizon – Energy Storage (46) · 3.5.1 Nanomaterials (46) · 3.5.2 Supercapacitors (47) · 3.5.3 Solid-State Batteries (48) · 3.5.4 Energy Storage Systems (49)** · 3.6 SOA – PMAD (50) · 3.6.1 PMAD Selection (50) · 3.7 On the Horizon – PMAD (55) · 3.8 Summary (55) · References (55–59) |
| 그림 · 표 | 그림 7 (`Figure 3.1`–`3.6` · `3.9`) · 표 8 (`Table 3-1`–`3-8`) · 참고문헌 55 |
| 용어집 (장 p.ii · PDF p.44) | 38 항목 — ⚠ 그중 12 개 — SABER (*"Solid-state Architecture Batteries for Enhanced Rechargeability and Safety"*) · PEASSS · OSCAR · TPV · TR (Thermoradiative) · RHUs · RPS · OPV · PET · KSC · GRC · AFRL — 는 **본문에 약어로 0 회** (옛 판의 남은 항목으로 본다 · §10-⑦) |
| 자료 출처 | 회사 웹사이트 · 데이터시트 (표 3-2 · 3-8 머리말) · 보도자료 · 블로그 · 리뷰 논문 · NASA 배터리 워크숍 발표 · 389 임무 데이터셋 (Peretz et al. 2024) |
| 성숙도 기준 | TRL — NPR 7123.1D Appendix E (1장 서론 인쇄 p.4 · PDF p.17) · 장 머리말: TRL 은 탑재체 · 임무 · 신뢰성 · 시연 환경에 따라 달라진다 (p.28–29) |
| 연구 유형 | 조사 · 집계. **계산 0 · 실험 0 · 독자 검증 0** |

---

## 3. 핵심 수치 총정리 ★

### 3a. 배터리 현황 종합표 — 전력 장에 나온 모든 저장 기술 (원문 칸이 없으면 '원문에 없음')

| 기술 · 셀 화학 | 비에너지 (원문) | 작동 온도 (원문) | 사이클 · 수명 (원문) | 우주 실적 (원문) | 황화물 · 전고체 언급 | 쪽 |
|---|---|---|---|---|---|---|
| 1차 Li — LiSO₂ · LiCFₓ · LiSOCl₂ | "high energy density" (수치 없음) | 원문에 없음 | "lifespan is low" → 단기 임무 · SOA 에서 제외 | 원문에 없음 | 아님 | p.41 |
| Ag–Zn | — ("legacy systems") | 원문에 없음 | 원문에 없음 | 원문에 없음 | 아님 | p.41 |
| NiCd · NiH₂ | — (Li-ion · LiPo 가 대체) | 원문에 없음 | 원문에 없음 | 원문에 없음 | 아님 | p.41 |
| Li-ion 상용 에너지 셀 (일반) | **150–270 Wh/kg · 평균 3.6 V** (p.42) · `Table 3-6`: 150–265+ Wh/kg · 220–450 Wh/L · 1,500 W/kg | `Table 3-6` (일반 Li-ion): **충전 0 to 45 °C · 방전 −20 to 60** (방전 행은 단위 표기 없음) | `Table 3-6`: **2,000–70,000 회 · 5–10 년** · 자가방전 2 %/월 · 효율 80–95 % | 이 행에는 없음 (아래 18650 행) | 아님 — *"flammable, liquid electrolytes"* | p.41–42 · 48 |
| Li-ion 실험실 · 고고도 | **450–500 Wh/kg** ("practical limits" · ref 22 = 블로그 글) | 원문에 없음 | 원문에 없음 | Amprius Si 음극 — **성층권 HAPS 67 일 · 450 Wh/kg** (우주 아님 · ref 23 = 회사 발표) | 아님 | p.42 |
| LiPo | **150–200 Wh/kg** | 원문에 없음 | *"lifetime is typically shorter"* | 원문에 없음 (요약: 소형 위성계가 'flat lithium-polymer cells' 를 일찍 채택 · p.55) | *"gel-like or solid electrolyte"* (원문 표현 · 전고체전지라는 뜻 아님) | p.42 · 55 |
| 우주급 Li-ion 셀 (`Table 3-3` 오른쪽 5 사) | *"sacrifice energy density for better lifecycle"* (수치 없음) | 원문에 없음 | **5–15 년+ 임무** · *"degradation trends are not always linear"* | 원문에 없음 (임무 이름 0) | 아님 | p.42 |
| COTS 18650 7 종 (`Table 3-4`) | **112–260 Wh/kg** | **원문에 없음** | **원문에 없음** | Ingenuity · PhoneSat · NoDES · Europa Clipper · MarCO · ADAPT · BioSentinel · Lunar Flashlight · NeaScout · EDSN · TechEdSat · PACE · UNION/Lian-Hé | 아님 | p.43 |
| 21700 | "some of the highest energy densities" (수치 없음) | 원문에 없음 | 원문에 없음 | "some implementation ... on SmallSats" (임무 이름 0) · 우주용 팩 확장 시험 중 (ref 26 = PPR 21700 팩 · NASA 배터리 워크숍 2023) | 아님 | p.43 |
| 팩 24 종 (`Table 3-5`) | **57.75–250 Wh/kg (중앙값 152.5 · 우리 산수)** · 50–380 Wh/L | **칸 없음** | **칸 없음** | **칸 없음** | 아님 (셀 칸: Li-ion · Li-Polymer · 21700 · LiFePO₄ · Li-Fe) | p.44 |
| Li–S | *"potential for even greater energy density"* · `Figure 3.6` 타원 `figure-read ≈` 10²–7×10² Wh/kg | 원문에 없음 | 계승 기술 일반: *"trade-offs in cycle life and stability"* (ref 28) | 원문에 없음 (*"under evaluation for future space missions"*) | 아님 | p.42–43 · 46 |
| **전고체 일반 (ASSLB)** | "high energy and power density" (정성) | "greater thermal stability" (정성) · **과제: 낮은 열전도 → 국부 과열** | "long-life cycle" (정성) | **JAXA · ISS 434 일 특성화** (ref 44 = Miyazawa 2025) | **전고체 O · 황화물 0 회** · 전해질 *"usually polymer-based, inorganic, and polymer-inorganic composites"* | p.48–49 |
| 고체 Li–S (SSLSB) | **이론 >500 Wh/kg** (ref 43) | 원문에 없음 | 원문에 없음 | 원문에 없음 | 전고체 O · 전해질 종류 없음 | p.49 |
| Li 금속 고체 | "higher energy density" · 덴드라이트 주의 (ref 45) | 원문에 없음 | 원문에 없음 | 원문에 없음 | 전고체 O | p.49 |
| Solid Power 3 종 (`Table 3-7`) | **390 · 440 · 560 Wh/kg** · 930 · 930 · 785 Wh/L | 원문에 없음 | 원문에 없음 | 없음 (EV 셀 · 'Silicon EV Cell') | 전고체 O · **전해질 원문에 없음 · 표 출처 인용 없음** | p.49 |
| QuantumScape 2 종 (`Table 3-7`) | **230 (LFP) · 300 (NMC) Wh/kg — 'projected'** · 600 · 1000 Wh/L | 원문에 없음 | 원문에 없음 | 없음 | 전고체 O · 예상치 | p.49 |
| 슈퍼커패시터 | 전통 **~7 Wh/kg → 나노 탄소 60 Wh/kg** · `Table 3-6`: 5–20 Wh/kg · 4–14 Wh/L · 출력 10–100 kW/kg (본문) · 3,000–40,000 W/kg (표) | *"broad operational temperature range"* · `Table 3-6`: **충전 −40 to 65 °C · 방전 −40 to 85** | **>1 million 회** (본문) · 500,000–20,000,000 회 · 10–15 년 · 자가방전 40–50 %/월 (표) | ESA: 2010 'High Power Battery Supercapacitor Study' · **2020 Nesscap 10F 부품 자격** · Swistor SA (2024) 연구 | 아님 | p.47–48 |
| Li-ion 커패시터 (LIC) | **~200 Wh/kg** · *"maximum specific power of <350 Wh/kg"* (단위 오기 — 출력이면 W/kg) · `Figure 3.6` 타원 `figure-read ≈` 20–300 Wh/kg | 원문에 없음 | HESS 문장: *"suffer from limited life-cycles"* | 원문에 없음 | 아님 | p.48 |
| HESS (배터리 + 슈퍼커패시터) | — | 원문에 없음 | 원문에 없음 | **CSUNSat-1 (2017) 수동 HESS — CSUN + JPL · *"the only HESS technology in space"*** (ref 47) | 아님 | p.49 |
| URFC (일체형 재생 연료전지) | 정성 ("lightweight, reliable") | 과제: 두 작동 온도 (전기분해 · 연료전지) 열관리 | 원문에 없음 | 원문에 없음 (1차 수소 연료전지는 소형 위성에 비현실적) | 아님 | p.40–41 |

**한 줄 판독** — 온도 · 사이클 칸이 차 있는 곳은 `Table 3-6` (일반 Li-ion 대 슈퍼커패시터 · 출처 번호가 목록에 없는 표) 뿐이다. 우주 실적 칸이 차 있는 것은 COTS 18650 셀 (`Table 3-4`) 과 HESS 한 건 · JAXA 전고체 한 건이다. **황화물은 어느 칸에도 없다.**

### 3b. `Table 3-3` — 상용 · 우주용 Li-ion 제조사 (p.42 · 전부)

| 상용 Li-ion 제조 | 본사 | 우주용 Li-ion 제조 | 본사 |
|---|---|---|---|
| Panasonic | Japan | EaglePicher Technologies | USA |
| LG Chem | South Korea | Enersys | USA |
| Samsung | South Korea | GS Yuasa | Japan |
| E-one Moli | Taiwan | Saft | France |
| Sony | Japan | Tesla | USA |

- 본문 (p.42): *"While China has some of the largest consumer electronics and EV battery manufacturers, their products are less established in the space industry and are not included here."* — **중국 제조사는 의도적으로 뺐다** (선택 편향 · §10-④).
- Tesla 가 '우주용' 칸에 있는 이유는 원문에 없음.

### 3c. `Table 3-4` — 18650 원통형 셀 (p.43 · 7 행 전부 · 표 이미지로 대조)

| 셀 | 비에너지 (Wh/kg) | 비행 실적 (원문 칸) | 화학 · 작동 온도 · 사이클 |
|---|---|---|---|
| Sony SE US18650 VTC4 | 250 | Ingenuity Mars Helicopter | 원문에 없음 |
| LG Chem ICR18650 B3 (2600 mAh) | 191–205 | NASA's PhoneSat, NoDES, Europa Clipper | 원문에 없음 |
| Panasonic NCR18650B (3350 mAh) | 243 | MarCO, ADAPT, BioSentinel, Lunar Flashlight, NeaScout | 원문에 없음 |
| Molicel ICR18650H (2200 mAh) | 182 | NASA's EDSN mission | 원문에 없음 |
| Canon BP-930s (3000 mAh) | 112 | NASA's TechEdSat missions | 원문에 없음 |
| LG Chem INR18650-MJ1 (3500 mAh) | 260 | NASA's PACE mission | 원문에 없음 |
| Samsung SDI INR18650-25R (2500 mAh) | 210 | UNION/Lian-Hé mission | 원문에 없음 |

- 본문 (p.43): 18650 (18 × 65 mm) 은 *"the industry standard for Li-ion"* · *"most of which have flown on multiple spacecraft"* · 21700 (21 × 70 mm) 은 자동차 쪽에서 더 널리 쓰이고 소형 위성에서도 일부 쓰인다.
- ⚠ Canon BP-930s 는 캠코더용 **팩** 이름이다 (우리 배경지식 · 112 Wh/kg 이 혼자 낮은 이유로 본다 · 원문은 셀 · 팩을 구분하지 않는다).
- 셀 이름의 ICR · INR · NCR 이 화학 (코발트 · 니켈계) 을 뜻한다는 설명은 원문에 없다.

### 3d. `Table 3-5` — 배터리 팩 24 종 (p.44 · 전부 · 표 이미지로 열 정렬 대조) + 우리 점검

| 회사 (본사) | 제품 | Wh/L | Wh/kg | 용량 (Ah) | 최대 방전 (A) | 사용 셀 | 우리 점검 — 겉보기 밀도 kg/L = (Wh/L)/(Wh/kg) |
|---|---|---|---|---|---|---|---|
| AAC Clyde Space (Sweden) | Optimus | 169.5 | 119.4 | 4.84 | 2.6 | Clyde Space Li-Polymer | 1.42 |
| Aerospacelab (Belgium) | BM | 380 | - | 14 | 12 (in / out) | 4 independent battery packs of 8 lithium-ion cells each | — (Wh/kg 없음 · Wh/L 은 표 최고) |
| Astro Digital (USA) | Direct Energy Pack | 187 | 144 | 10 | 50 | 21700 Li-Ion | 1.30 |
| Argotech (Italy) | ELEKTRA | 243.5 | 152.5 | 3.4 | 4 | Li-Ion | 1.60 |
| Berlin Space Technologies (Germany) | BAT-110 Modular Battery (Nominal 3 strings) | 69.73 | 57.75 | 7.5 | 3 | Li-Fe | 1.21 |
| Dragonfly Aerospace (South Africa) | 28-300-Battery Module | 68.4 | 62 | 10 | 40 | LiFePO4 | 1.10 |
| EaglePicher Technologies (USA) | NPD-002271 | 271 | 153.5 | 14.5 | 15 | EaglePicher Li-ion | 1.77 |
| EnduroSat (Bulgaria) | EPS IV (BMS) | 222.9 | 178.1 | 33.5 | 100 | Li-Ion | 1.25 |
| GomSpace (Denmark) | Nanopower BPX 3000mA | 262.2 | 172 | 6.0 | 4 | GomSpace NanoPower Li-ion | 1.52 |
| GomSpace (Denmark) | Nanopower BP4 3000mAh | 239.8 | 168.8 | 6.0 | 4 | GomSpace NanoPower Li-ion | 1.42 |
| GomSpace (Denmark) | Nanopower BP8 (8S-1P) | 227.36 | 177.3 | 3.0 | 4 | GomSpace NanoPower Li-ion | 1.28 |
| GUMUSH AeroSpace (Istanbul) | n-ART BAT | 184.5 | 155.1 | 6.01 | 8 | Li-Ion | 1.19 |
| Ibeos (USA) | 28V Modular Battery | 151.1 | 109.8 | 8 – 30+ | 20 | * (문의) | 1.38 |
| ISISPACE (The Netherlands) | PBP-2S1P | 129.1 | 156.5 | 6.4 | 4 | Li-Ion | **0.82** ⚠ |
| ISISPACE (The Netherlands) | PBP-2S2P | 327.85 | 160 | 12.8 | 8 | Li-Ion | 2.05 |
| ISISPACE (The Netherlands) | PBP-4S1P | 327.85 | 160 | 12.8 | 4 | Li-Ion | 2.05 · ⚠ Ah (아래) |
| NPC SPACEMIND (Italy) | KANON | 167 | **250** | 13.6 | 6 | Li-Ion | **0.67** ⚠ |
| Saft (France) | VES16 4S1P | 109.2 | 91 | 4.5 | 4.5 – Cont. / 9 – Pulse | SAFT Li-ion | 1.20 |
| SatRev S.A. (Poland) | 1U battery pack | -- | 161 | **360 W** ⚠ | 15 | **30** ⚠ | — (열 어긋남 · 아래) |
| SkyLabs (Slovenia) | SKY-NANOeps-BMM | 103 | 89 | up to 18 | up to 54 | LiFePO4 | 1.16 |
| Space Dynamics Laboratory (USA) | SDL 12V Battery Pack | 144 | 75 | 12.0 | 96 | EaglePicher LP32975 | 1.92 |
| Space Inventor (Denmark) | Bat-28-P4 | 100 | 141.8 | 3.4 | 7.5A | Space Inventor Li-Ion | **0.71** ⚠ |
| Space Inventor (Denmark) | Bat-14-P4 | 50 | 123.5 | 3.4 | 7.5A | Space Inventor Li-Ion | **0.40** ⚠ |
| Vectronic Aerospace GmbH (Germany) | VLB-X | 101.96 | 74.6 | 12 | 10 – Cont. / 20 – Pulse | SAFT Li-Ion | 1.37 |

- 각주 (원문): "* Available with Inquiry to Manufacture". **작동 온도 · 사이클 수명 · 비행 실적 · 셀 화학 상세 칸은 없다.**
- **우리 산수 (Wh/kg 23 값)**: 최소 57.75 (Berlin BAT-110 · Li-Fe) · 최대 250 (NPC KANON) · **중앙값 152.5** · 평균 136.2 · KANON 을 빼면 중앙값 148.25 · 최대 178.1 (EnduroSat). Wh/L 23 값: 50–380 · 중앙값 169.5.
- **우리 점검 넷** (원문 확인 불가 · 제조사 자료 대조 전 인용 금지):
  ① 겉보기 밀도가 **1 kg/L 밑**인 4 행 (ISISPACE PBP-2S1P 0.82 · NPC KANON 0.67 · Space Inventor Bat-28-P4 0.71 · Bat-14-P4 0.40) — 나머지 18 행은 1.10–2.05. 셀 자체는 이보다 훨씬 무겁다 (일반 지식). 외곽 부피를 크게 잡은 PCB 형 팩일 수도 있고 **Wh/L · Wh/kg 두 칸이 바뀌었을** 수도 있다 (바꾸면 1.21 · 1.50 · 1.42 · 2.47 로 다른 행과 비슷해진다 · 우리 산수). 특히 **KANON 250 Wh/kg 은 팩으로서 표 최고**인데 이 점검에 걸린다.
  ② **SatRev 1U 팩 행은 열이 밀렸다** — 용량 [Ah] 칸에 '360 W', 셀 칸에 '30' (셀 종류가 아니라 숫자).
  ③ **ISISPACE PBP-4S1P 의 12.8 Ah** — 같은 셀이라면 2S1P = 6.4 Ah · 2S2P = 12.8 Ah 와 견줘 4S1P (직렬 4 · 병렬 1) 는 6.4 Ah 여야 맞다 (최대 방전 4 A 도 1P 꼴 · 우리 산수 · 오기 의심).
  ④ 우주급 셀 제조사 (Saft · EaglePicher LP32975) 셀을 쓴 팩은 74.6–91 Wh/kg (Saft VES16 · Vectronic VLB-X · SDL) 으로, 셀이 'Li-ion' 으로만 적힌 팩 (GomSpace 168.8–177.3 · EnduroSat 178.1) 의 절반 남짓 — 본문 *"space-grade cells ... sacrifice energy density for better lifecycle"* 과 같은 방향 (단 EaglePicher NPD-002271 은 153.5 · 셀 이름 미기재 · 팩 구조 차이도 섞인다). 표에 수명 칸이 없어 '맞바꾼 수명' 은 확인할 수 없다.

### 3e. `Table 3-6` — 배터리 대 슈퍼커패시터 (p.48 · 전부 · 표 이미지로 대조)

| 항목 | Li-Ion Battery | Supercapacitor |
|---|---|---|
| Gravimetric energy (Wh/kg) | 150 – 265+ | 5 – 20 |
| Volumetric energy (Wh L⁻¹) | 220 – 450 | 4 – 14 |
| Power density (W kg⁻¹) | 1,500 | 3,000 – 40,000 |
| Voltage of a cell (V) | 3.6 | 2.7 – 3 |
| ESR (mΩ) | 500 | 40 – 300 |
| Efficiency (%) | 80 – 95 | >98 |
| Cyclability (nb charges) | 2,000 – 70,000 | 500,000 – 20,000,000 |
| Life (years) | 5 – 10 | 10 – 15 |
| Self-discharge (% per month) | 2 | 40 – 50 (descending) |
| **Charge temperature (°C)** | **0 to 45** | **-40 to 65** |
| **Discharge temperature** (단위 없음) | **-20 to 60** | **-40 to 85** |
| Deep discharge pb | yes | no |
| Overload pb | yes | no |
| Risk of explosion | yes | no |
| Charging 1 cell | complex | easy |
| Charging cells in series | complex | complex |
| Voltage on discharge | stable | decreasing |
| cost ($) per kW h | 235 – 1,179 | 11,792 |

- 본문의 출처 표지는 "(56)" — **참고문헌 목록에 56 번이 없다** (목록은 55 에서 끝난다). 목록에서 내용이 맞아 보이는 것은 (39) SupercapTech "battery-vs-supercapacitor" (2016-05-21 웹페이지) 다 (우리 추정 · §10-①). 즉 **2016 년 웹 비교표**로 읽어야 한다 — 우주 셀 · 특정 셀의 시험값이 아니다.
- Li-ion 행의 0–45 °C 충전 · −20–60 방전은 **셀 온도 (작동 허용 범위)** 를 뜻하는 일반값이다 — 외부 환경 온도가 아니다 (기획 원칙 2 · `## 우주 임무 관점` (d)).

### 3f. `Table 3-7` — 전고체전지 (p.49 · 전부 · 표 이미지로 대조)

| 제조사 | 제품 | Wh/kg | Wh/L | 전해질 · 온도 · 사이클 · 우주 실적 |
|---|---|---|---|---|
| Solid Power | Silicon EV Cell | 390 | 930 | 원문에 없음 |
| Solid Power | Lithium Metal | 440 | 930 | 원문에 없음 |
| Solid Power | Conversion Reaction Cell | 560 | 785 | 원문에 없음 |
| QuantumScape | LFP (projected) | 230 | 600 | 원문에 없음 · 예상치 |
| QuantumScape | NMC (projected) | 300 | 1000 | 원문에 없음 · 예상치 |

- **출처 인용이 없다** (표 위 문장은 "See Table 3-7 for examples of solid-state batteries" 뿐). Solid Power 3 행이 측정값인지 목표값인지도 표기 없음.
- JAXA ISS 실증 셀 (본문 p.49) 은 **이 표에 없다** · 셀 공급사 (Hitachi Zosen · Maxell 등) 이름도 장 전체에 0 회.

### 3g. 발전 (태양전지 · 패널) — 주요 수치

- 단접합 Si ≈ 20 % (짧은 임무 · 비용 민감 임무용 · 이 장은 다루지 않음) · 다접합 30–34 % (refs 2 · 3) · 무한 접합 이론 한계 86.6 % (집광) · **현재 우주용 = 3–5 접합 III-V (GaAs · InGaP · Ge) 명목 30 % · 최고 34 %** · 4–5 접합에 InGaAs · AlGaAs · GaInNAs 추가 · III-V 위 페로브스카이트 탠덤 연구 (p.30).
- 한계: 심우주에서 효율 저하 · 일식 중 발전 0 · 수명 중 열화 (노화 · 방사선 · 오염) · 질량 · 면적 · 비용 · 전개형 패널의 위험 (p.31). *"Since solar arrays are life-limiting components, their EOL performance at operating temperature is a critical metric."*
- 'Peak BOL' 은 표준 시험 조건 *"(e.g., ~28°C)"* 기준 · 임무 무관 (p.32).
- 지평선 너머 (p.38–40): Fraunhofer 4 접합 **47.6 %** (집광) · Si 기반 다접합 36.1 % · NRL (옛 NREL) 4 · 6 접합 실험실 35–38 % · 6 접합 III-V 집광 47.1 % · D-HVPE GaAs 단접합 27 % (지상) · USTC 단접합 페로브스카이트 26.7 % · LONGi Si–페로브스카이트 탠덤 34.85 % · **Ricoh 페로브스카이트가 JAXA HTV-X1 (2025-10) 에 실려 2 개월 노출** · Georgia Tech 할라이드 페로브스카이트 MISSE-21 · KIER CIGS–페로브스카이트 23.64 % · 유기 태양전지 ≈ 20 % (실험실) · 미시간대 '트랩 효과' (양성자 → 곁사슬 절단 → 전자 트랩 · 열처리로 회복) · 유기 PV 표준 안정성 시험 없음.
- 3 접합 효율이 이론 한계 ≈ 40 % 까지 올라도 심우주 중앙 전력을 대려면 배열 질량이 수천 kg — **배열 질량을 줄여야 한다** (p.37–38).

`Table 3-1` (p.31 · 셀 18 종 · 전부):

| 제조사 | 셀 | BOL 효율 (%) | Voc (V) | Vmp (V) | Jsc (mA/cm²) | Jmp (mA/cm²) | Pmp (W/m²) |
|---|---|---|---|---|---|---|---|
| AZUR Space (Germany) | Silicon S 32 | 16.8 | 0.628 | 0.528 | 45.8 | 43.4 | 229.2 |
| AZUR Space | 3G30-Adv | 29.5 | 2.7 | 2.411 | 17.2 | 16.71 | 403 |
| AZUR Space | 4G32-Adv | 31.5 | 3.426 | 2.999 | 15.2 | 14.37 | 431 |
| AZUR Space | TJ 3G28C | 28 | 2.667 | 2.37 | 16.77 | 16.14 | **1367** ⚠ |
| Rocket Lab (USA) | ZTJ | 29.5 | 2.726 | 2.41 | 17.4 | 16.5 | 397.7 |
| Rocket Lab | ZTJ+ | 29.4 | 2.69 | 2.39 | 17.1 | 16.65 | 397.9 |
| Rocket Lab | ZTJ Omega | 30.2 | 2.73 | 2.43 | 17.4 | 16.8 | 408.2 |
| Rocket Lab | Z4J | 31.3 | 3.95 | 3.54 | 12 | 11.5 | 407.1 |
| Rocket Lab | IMMα | 32.0 | 4.78 | 4.28 | 10.7 | 10.12 | 433.1 |
| Rocket Lab | ZTJM | 29.5 | 2.72 | 2.38 | 17.1 | 16.5 | 392 |
| Boeing-SpectroLab (USA) | XTJ | 29.5 | 2.633 | 2.348 | 17.76 | 17.02 | 399.6 |
| Boeing-SpectroLab | XTJ-Prime | 30.7 | 2.715 | 2.39 | 18.1 | 17.4 | 415.9 |
| Boeing-SpectroLab | XTE-SF | 32.2 | 2.75 | 2.435 | 18.6 | 17.8 | 433.4 |
| Boeing-SpectroLab | XTE-HF | 32.1 | 2.782 | 2.49 | 18 | 17.4 | 427.9 |
| Boeing-SpectroLab | XTE-LILT | 31.6 | 2.755 | 2.459 | 18.1 | 17.4 | 427.9 |
| Boeing-SpectroLab | UTJ | 28.4 | 2.66 | 2.35 | 17.14 | 16.38 | 384.93 |
| Boeing-SpectroLab | TASC | 27 | 2.52 | 2.19 | **32** | **28** | **270** ⚠ |
| Boeing-SpectroLab | ITJ | 26.8 | 2.565 | 2.27 | 16.9 | 16 | **1353** ⚠ |

- **우리 점검 (Pmp ≈ Vmp × Jmp)**: 15 행은 1 % 안에서 맞는다 (예 ZTJ 2.41 V × 16.5 mA/cm² = 397.6 W/m²). **세 행이 안 맞는다** — TJ 3G28C (계산 382.5 · 표 1367) · ITJ (계산 363.2 · 표 1353) · TASC (계산 613.2 · 표 270 · 효율 27 % 면 0.27 × 1361 ≈ 367). 1367 · 1353 은 AM0 태양 세기 (≈1361 W/m² · 일반 지식) 수준이라 Pmp 칸에 입사 세기가 들어간 것으로 보인다. 전력 장 표에 옮겨 적기 오류가 있다는 신호 — 배터리 표도 같은 조심으로 읽는다 (§10-③).

`Table 3-2` (p.32–36 · 태양 배열 · 패널 제품 · 21 사 · 5 쪽) — 전 행 대신 범위만 옮긴다 (크롭 5 장에 원문 전체가 있다):
- 비출력 (패널 · W/kg): **최저 18 (Airbus Sparkwing 600×570 mm 36 V) · 최고 140 (ExoTerra FOSA · 전개형 유연)** · Redwire ROSA 100 W/kg (유연 PV 블랭킷 · 1000 W) · MMA Hawk 121 · Next-Gen HaWK 100 (45–310 W) · SDL 84.5 · Aladdin 80 · CubeSat 몸체 부착 · 전개 패널은 대부분 30–76 (GomSpace P110 은 36.9–92).
- Peak BOL 배열 출력: 1.2 W (GomSpace) – **2500 W (Sierra Space Surface Mount Technology 패널)** · DHV DSA-1268W 1268 W · Lockheed Martin SmallSat Solar Array (적층 제조 기판) 170 W/패널 *"BOL at 28C"*.
- 표 머리말: *"Most of these metrics are not listed on manufacturer datasheets"* · 보고된 'power' 가 탑재체 가용 전력 · 배열+배터리 피크 · 궤도 평균 중 무엇인지 회사마다 다르다 (p.32).

### 3h. PMAD — 주요 수치 (p.50–55) · `Table 3-8` 요약

- 전통 소형 위성 EPS: **주 배터리 버스 8.2 V** → 5.0 V · 3.3 V 조정 출력 (p.50). 고출력 탑재체 (위성 간 레이저 · 다분광 · SAR · IoT) 가 PMAD 전력을 두 배 넘게 키웠다 (ref 53 = 시장조사 웹페이지). **GaN 변환기 → 12 · 28 · 50 V** (ref 54).
- NASA Glenn 주도 **AMPS (Advanced Modular Power Systems · Mars Campaign Office)** — 전자 모듈 수준 표준 전력 구조 · 정비 · 예비 부품 · 정전 복구 시간 축소 (ref 55).
- GaN PMAD 장단점 (p.51): 높은 스위칭 · 낮은 손실 → 인덕터 · 커패시터 축소 · 게이트 산화막 없음 → 효율 ↑ / *"not to be considered as drop-in replacements"* · 제어 회로 복잡 · **비행 실적 부족**.
- `Table 3-8` (p.52–54 · **23 사 49 제품** · 우리 셈): 질량 **0.086 kg (AAC Clyde Starbuck Nano) – 10 kg (Dragonfly EPS-LP-1k5 + HPIU-48V)** · 피크 출력 **20 W (Spacemanic Amun 1U) – 7200 W (EnduroSat EPS IV · Dragonfly + HPIU-48V)** · 최대 효율 **75 % (Argotec PCDU VOLTA) – 99 % (Pumpkin EPSM 1 · AMPS · SkyLabs · Space Inventor PDU-VBAT)**.
  - 배터리 쪽으로 읽을 줄: DHV MicroEPS · NanoEPS · PicoEPS 는 출력을 **일식 / 일조로 나눠 적는다** (592 / 693 · 59 / 124 · 29 / 74 W — 일식 출력 = 배터리 몫으로 읽힌다 · 우리 해석) · DHV 'Battery Module' ≈3.1 kg · ≈2200 cm³ · ≈930 W · 입력 24 V · 출력 33.6 V · Dragonfly 배터리 버스 29.7 V (22–36) · 49.5 V (42–60) · SatRev 3S 무조정 9.6–12.6 V.
- 지평선 너머 (p.55): 군집 · 편대가 늘면서 신뢰성 단위가 **위성 단위 중복 → 군집 단위 중복**으로 옮겨 간다 · 무선 전력 전송 · 원격 측정 (먼지 환경 · 배터리 교체) 은 비효율이지만 신뢰성 잠재력.

### 3i. 그림에서 읽은 값 (전부 실제로 봤다)

| 그림 | 읽은 것 | 표지 |
|---|---|---|
| `Figure 3.1` | 389 임무 (1989–2021 · 소형 위성만 아님) 의 분포 셋 — 위: 출력 0–5000 W (5 kW 에서 자름) · 거리 0–5.2 AU / 가운데: 배열 면적 0–100 m² · 질량 0–500 kg (500 kg 에서 자름) / 아래: 경험 효율 0–≈28 % · 비출력 0–≈125 W/kg. **그림 속 상자: Average Power 998.48 W · Median Distance 1.0 AU · Average Solar Array Area 12.79 m² · Average Solar Array Mass 74.58 kg · Average Efficiency 8.15 · Average Specific Power 27.44 W/kg** · 점선 1000 W / 1 AU · 20 m² / 100 kg · 5 % / 20 W/kg | 상자 숫자는 그림 안 글자 (판독 아님) · 축 범위 `figure-read ≈` |
| `Figure 3.3` | 389 임무: x = 배열 질량 (10⁻¹·² – 10⁴ kg) · y = 지구 기준 출력 (W) · 색 = 거리 (AU) · 점선 **1 W/kg · 30.2 W/kg (빨강 · 군집 선) · 200 W/kg** · 큰 빨강 원 (≈5 AU 임무) 은 ≈10² kg · ≈10⁴ W | 선 이름은 그림 안 글자 · 가장 큰 원 중심 `figure-read ≈` 225 W/kg (200 선 위 · 판독 오차 안) |
| `Figure 3.4` | 가상 배열 10 · 100 · 1600 W/kg 이 1/r² 로 줄어 1 W/kg 에 닿는 거리 `figure-read ≈` **3.2 · 10 · 40 AU** (= √10 · √100 · √1600 · 우리 산수와 일치) · 100 m² 안에서 가능한 영역 경계 `figure-read ≈` **1000 W → 6.3 AU · 300 W → 11.5 AU · 100 W → 20 AU** · 아래에 지구 · 목성 · 토성 · 천왕성 · 해왕성 · 명왕성 그림 | `figure-read ≈` |
| `Figure 3.6` | Ragone (log–log) · x = 출력 밀도 10⁰–10⁶ W/kg · y = 에너지 밀도 10⁻²–10⁴ Wh/kg · 시간 대각선 100 h · 1 h · 36 s · 0.36 s · 3.6 ms · 타원 범위 (아래 표) | `figure-read ≈` (도식 · 데이터 아님) |
| `Figure 3.9` | 레이더 14 축 (0–4) · 계열 넷 (Supercapacitor · NiMH · Li-ion · Li-ion Capacitor) · **Temperature range: 슈퍼커패시터 ≈ 4 · Li-ion · NiMH · LIC ≈ 3** · Energy density: Li-ion ≈ 4 · 슈퍼커패시터 ≈ 1 · Cyclability: 슈퍼커패시터 ≈ 4 · LIC ≈ 3 · Li-ion ≈ 1.5 | `figure-read ≈` (상대 점수 · 단위 없음) |

`Figure 3.6` 타원 범위 (`figure-read ≈` · 축 눈금으로 환산 · 타원 끝점이라 ±0.1 decade):

| 장치 | 출력 밀도 (W/kg) | 에너지 밀도 (Wh/kg) |
|---|---|---|
| Fuel Cells | ≈ 1.6 – 30 | ≈ 270 – 4,000 |
| Li-air | ≈ 12 – 100 | ≈ 550 – 2,600 |
| Li-sulfur | ≈ 25 – 500 | ≈ 110 – 700 |
| **Li-ion batteries** | ≈ 20 – 370 | **≈ 20 – 210** |
| Ni-Cd / Ni-MH | ≈ 3 – 30 | ≈ 30 – 100 |
| Pb-acid | ≈ 5 – 200 | ≈ 10 – 50 |
| Li-ion capacitors | ≈ 500 – 34,000 | ≈ 20 – 300 |
| Supercapacitors | ≈ 80 – 54,000 | ≈ 0.2 – 12 |
| Capacitors | ≈ 2,600 – 8×10⁵ | ≈ 0.015 – 0.3 |

- ⚠ 이 그림의 Li-ion 타원 (`figure-read ≈` 20–210 Wh/kg) 은 본문의 상용 셀 150–270 Wh/kg (p.42) 보다 낮다 — 그림은 남의 리뷰 (Mateen et al. *Chem. Rec.* 2024 · 캡션은 "(2023)") 의 일반 도식이고 셀 · 팩 구분이 없다. 수치 근거로 쓰지 않는다.

---

## 4. 방법 — 이 장이 수치를 어떻게 모았나 (템플릿의 DFT 칸은 전부 n/a)

- **code · functional · pseudo · k-points · ecut · supercell · DFT+U · AIMD · MLIP · 무질서 처리** — 전부 n/a (계산 0).
- **자료 수집**: 회사 웹사이트 · 데이터시트 (`Table 3-2` · `Table 3-8` 머리 문장) · 보도자료 (Amprius · Ricoh · Fraunhofer · NREL/NRL) · 블로그 (ref 22) · 시장조사 페이지 (ref 53) · 리뷰 논문 · NASA 배터리 워크숍 발표 (refs 26 · 49) · TechPort (ref 55).
- **검증**: 없음 — *"has not been independently verified by NASA subject matter experts"* (p.28). 독자에게 회사에 직접 문의하라고 권한다 (p.29).
- **임무 통계 (`Figure 3.1` · `3.3` · `3.4`)**: Peretz et al. (2024) "The Importance of Solar Power Technology Adaptations to Space Exploration" (ref 1) 의 389 임무 (1989–2021) — 데이터셋 정의 · 선정 기준은 이 장에 없다.
- **표 정렬**: `Table 3-5` · `Table 3-8` 은 회사 이름 순 (본문이 말한 '비에너지 순' 이 아님 · §0 함정 2).
- **성숙도**: TRL 표기는 탑재체 · 임무 · 신뢰성 · 시연 환경에 따라 달라진다는 단서 (p.28–29) · 이 장의 표에는 TRL 칸이 없다.

---

## 5. 결과 — 절별 정독

### 5.1 3.1 Introduction (p.28–29)
- EPS = 발전 · 저장 · 배분 · *"typically accounts for a significant portion of spacecraft volume and mass"*. 저장은 1차 · 2차 전지. PMAD 는 임무마다 맞춤이 흔하다. EPS 설계는 **비출력 (Wh kg⁻¹ 로 적었다 — 출력이면 W kg⁻¹ · 원문 단위 혼동)** 을 높이려 하고, 나노위성은 **부피**가 주 제약이다.
- LEO 마이크로위성 (<200 kg) 은 열 · 방사선이 비교적 온화해 심우주급 자격이 필요 없다. **MIL/QML 부품은 −55 ~ +125 °C 인증 · COTS 부품은 −40 ~ +85 °C** (부품 정격 온도 — 배터리 셀이 아니다). CubeSat 은 LEO · 짧은 임무라 COTS 가 흔하다. 10 kg CubeSat (몸체 부착 셀 · 작은 배터리 · 저전압 단일 버스) 과 ~150 kg 마이크로위성 (전개 패널 · 큰 배터리 + 중복 · 다중 조정 버스) 을 대비.
- 업체 목록은 보증이 아니고 수치는 제조사 자료라는 단서 (§0).

### 5.2 3.2 SOA – Power Generation (p.29–38)
- 태양전지 + 패널 + 배열이 표준. 군집 대량 생산 수요로 표준화 · 자동화 (OneWeb · Starlink) 가 늘지만 우주 태양전지는 *"always been a 'boutique' business"* (p.30).
- EPS 는 열 환경 · **LEO 일식 시간** · 태양각 때문에 흔히 과설계된다 (p.30). `Figure 3.1` 이 389 임무의 실제 성능 분포를 보인다 — 경험 효율 평균 **8.15** 가 III-V 셀 BOL 효율 (`Table 3-1` 26.8–32.2 %) 의 ≈ ¼ 이다 (그림 상자값 · 비율은 우리 산수). 본문은 이 차이를 *"discrepancies between theoretical and empirical data"* 로 부르고, **배열 비출력 (SP) 이 임무 가능성을 정한다**고 주장한다 (p.36).
- `Figure 3.3`: 질량과 무관하게 **~30 W/kg 에 몰리고 (빨간 점선 · 그림 글자 30.2 W/kg) · 1–200 W/kg 안에 갇힌다** · 고출력 · 저질량 영역이 비어 있다 = *"technologically inaccessible"* (p.36–37).
- `Figure 3.4`: 평균 임무 소비 1000 W · 중앙값 600 W (본문 'medium value') 를 놓고 가상 배열 10 · 100 · 1600 W/kg 의 최대 도달 거리 · 100 m² 이하 배열이 가능한 영역 (100 · 300 · 1000 W) 을 그린다 (p.37). → 결론: 효율을 올리는 지난 40 년 방식으로는 심우주가 안 되고 **배열 질량 (전개 기구 · 셀 두께 · 접이식)** 을 줄여야 한다 (p.37–38).

### 5.3 3.3 On the Horizon – Power Generation (p.38–41)
- §3g 의 수치들 · 수소 연료전지 · 원자력 · 원자 전지는 범위 밖이라 명시 (p.38).
- URFC (p.40–41): 한 장치로 전기분해 (충전) · 연료전지 (방전) 를 오간다 · 고분자 전해질막이 우주에 맞을 수 있다 (ref 20) · 과제 = 고전압에서의 촉매 · 두 작동 온도의 열관리 · 물 관리.

### 5.4 3.4 SOA – Energy Storage (p.41) ★
- 저장이 필요한 이유: 궤도 역학 · 임무 시간 · 태양 거리 · 피크 부하.
- 1차 Li (LiSO₂ · LiCFₓ · LiSOCl₂) 는 에너지 밀도로 선호되지만 수명이 짧아 **SOA 에서 뺀다** · Ag–Zn 은 레거시. → 이 절은 2차 전지만.
- **Li-ion · LiPo 가 표준**이 되어 NiCd · NiH₂ 를 대체. 태양 배열과 짝지어 쓰고, 짧고 강한 펄스에도 2차 전지가 시스템 질량을 줄인다.
- **안전이 고출력 셀의 1 차 한계**: 가연성 액체 전해질 → 열폭주 (손상 · 과열 · 과충전 · 물 노출 · 제조 결함). *"In space, the onboard energy storage must endure extreme temperature fluctuations and high charge voltages, which accelerates degradation."* 노화 변수 = **온도 · 충방전 속도 · 방전 심도 · 보관 조건** → *"life testing under mission-specific conditions essential before launch"*.

### 5.5 3.4.1 Secondary Li-ion Batteries (p.41–44) ★
- 고중량 에너지 밀도 → 발사비 절감. 단 안전 · 사이클 수명 · 출력 · 환경 내성도 *"equally vital"*. 최근 진보 = 음극의 Si · 고전압 양극 · 전해질 첨가제 · 셀 설계.
- 제조사가 소수에 몰려 있다 (`Table 3-3`) · 중국 제조사 제외 (§3b).
- **상용 셀 150–270 Wh/kg · 3.6 V · 실험실 · 고고도 450–500 Wh/kg** (ref 22) · Amprius Si 음극 HAPS 67 일 450 Wh/kg (ref 23) · **LiPo 150–200 Wh/kg** (젤 · 고체 전해질 · 형상 자유 · 수명 짧음).
- 고출력 셀 (저저항 · 넓은 코팅 면 · 다중 집전 접점) 대 고에너지 셀 (중량 에너지 최대) · 하이브리드 설계 (전기 항공 · 드론).
- **COTS 와 우주급 둘 다 널리 쓴다** · 우주급 셀은 에너지 밀도를 내주고 수명을 산다 → 5–15 년+ 임무 · *"degradation trends are not always linear, and early test results may not predict long-term performance accurately"* (p.42).
- Li–S 는 미래 우주 임무용으로 평가 중 · 환경 요인 = 주위 압력 · 유체 노출 · 조명 · 에너지원 거리 · 상대 위치 · 궤도 중력 (refs 24 · 25 · p.43).
- 18650 · 21700 (`Table 3-4` · ref 26) · 팩 24 종 (`Table 3-5`).

### 5.6 3.5 On the Horizon – Energy Storage · 3.5.1 Nanomaterials (p.46–47)
- Ragone (`Figure 3.6`) — *"the overall hierarchy is fundamentally the same since the last decade in terms of tradeoffs"* · Li-ion 의 후계 = Li 금속 · Li–S · Si 다량 음극 · 고전압 양극 · **고체 구성** · 배터리–커패시터 혼성 — 대개 사이클 수명 · 안정성과 맞바꾼다 (ref 28) · 시스템 에너지 밀도는 BMS · 열제어 부품이 깎는다.
- 나노소재: CNT 를 넣은 Li-ion (ref 30 · NASA 2018) · 꼰 SWCNT 로프의 넓은 온도 범위 안정성 (ref 31) · 그래핀 (가스 · 액체 불투과 · 열 수송) · 전도성 고분자 (부피 변화 수용) · **탄소섬유 '구조 전지'** (하중 + 저장 · ref 34) · 과제 = 제조 균일도 · 규모 확대 · **장기 우주 비행의 방사선 열화를 아직 못 견딘다** (ref 36).

### 5.7 3.5.2 Supercapacitors (p.47–48)
- 전통 ~7 Wh/kg → 나노 구조 탄소 60 Wh/kg · 출력 10–100 kW/kg → 자세 제어 · 추진 · 레이더 같은 급격한 과도 부하 · >1 million 사이클 · 넓은 작동 온도.
- ESA: 2010 'High Power Battery Supercapacitor Study' · **2020 Nesscap 10F 부품 자격** · Swistor SA (2024) 차세대.
- 배터리를 완전히 대체하지는 않지만 배터리 크기를 줄일 수 있다 · `Figure 3.9` (Airbus · ESA 2016 비교) · `Table 3-6` · HESS 는 10 년 넘은 틈새 연구 · LIC 는 ~200 Wh/kg 까지.
- ⚠ 이 절의 인용 번호 (51) · (54) · (55) · (56) · (58) 은 참고문헌과 맞지 않는다 (§10-①).

### 5.8 3.5.3 Solid-State Batteries (p.48–49) ★★ — 원문 전체를 문장 단위로
1. 액체 전해질 Li-ion 은 손상 · 과충전 열폭주 때 연소 위험 → 우주선은 열관리 · 보호 외함으로 **기생 질량**을 진다.
2. 전고체는 *"non-flammable solid electrolytes that maintain high ionic conductivity"* (ref 42 = ACS 심포지엄 책 2022) · 전해질은 *"usually polymer-based, inorganic, and polymer-inorganic composites"* · 이점 = 안전 · 높은 에너지 · 출력 밀도 · 열 안정성 · 기계적 유연성 · 긴 수명 (모두 정성).
3. *"For deep-space applications, solid-state batteries are being engineered for radiation tolerance, vacuum compatibility, and mechanical robustness, often requiring trade-offs in electrolyte composition or packaging design (42)."*
4. 구성: ASSLB (전해질 + 분리막을 고체로) · SSLSB (Li 금속 음극 + S 양극 + 고체 전해질 → **이론 >500 Wh/kg** · ref 43 = Lin et al. *Small* 2025) · Li 금속 고체전지 (덴드라이트 주의 · ref 45 = Liu et al. *Nat. Mater.* 2025).
5. **우주 실적 한 문장**: *"Researchers at JAXA successfully characterized ASSLB on the ISS for 434 days that confirms their potential application to space exploration (44)."* (ref 44 = Miyazawa, Shimada, Fuse, Shimada, Nishiura, Okamoto, Okawa, Hoshino, Kawasaki, Naito, "Space Demonstration of All-Solid-State Lithium-Ion Batteries Aboard the International Space Station", *Aerospace* 12(6):514 (2025) · p.58). → **셀 화학 · 온도 · 충방전 조건 · 용량 유지율 · 셀 공급사 = 원문에 없음.**
6. **과제 둘** (ref 46 = Sima et al. 2024): ① *"Solid electrolytes typically have lower thermal conductivity, making it difficult to dissipate heat effectively. This can lead to localized hotspots, which degrade battery materials over time."* ② *"the mismatch in thermal expansion coefficients of the various materials in a solid-state-battery introduces mechanical stress during temperature fluctuations potentially compromising structural integrity and performance."*
7. 예시 표 = `Table 3-7` (§3f).

**이 절에 없는 것** (전 장 텍스트 검색으로 확인): sulfide · argyrodite · Li₆PS₅Cl · LPSCl · 적층압 (stack pressure) · 작동 온도 수치 · 사이클 수치 · 시험 규격 · 셀 공급사 (Hitachi Zosen · Maxell) · NASA 자체 전고체 과제 (용어집의 SABER 는 본문 0 회).

### 5.9 3.5.4 Energy Storage Systems (p.49)
- HESS = 배터리 (주 저장) + 슈퍼커패시터 (피크 출력) → 배터리 부담 · 열화 ↓. **CSUN + JPL 의 수동 HESS 가 CSUNSat-1 (2017) 에서 동작 — *"the only HESS technology in space"*** (ref 47 = Chin et al. *IEEE AESM* 2021). 진보는 주로 지상 재생에너지 쪽.
- 과제: 에너지 밀도 · 효율 · 한 유닛 안의 전력계 호환 · 개발비 (ref 48) · **전압 호환과 충방전 속도의 정밀 제어** (ref 49 = NASA 배터리 워크숍 2019 고출력 Li-ion).

### 5.10 3.6 · 3.7 PMAD (p.50–55)
- PMAD (PCDU) = 변환기 · 전력 전달 회로 · 고장 관리 — 고장 감지 · 격리 · 전압 조정 · 부하 스위칭 · 온도 · 전류 감시. 임무마다 맞춤이 흔하다.
- §3h 의 수치들 · COTS PMAD 선택 시 고려 (통합 · 시험 부담 ↓ · 불필요 기능이 SWaP ↑ · MPPT · dead-bus 보호 · 중복이 제품마다 다름) · 방사선 내성 (LEO 너머) · 실시간 상태 감시 · 고밀도 CubeSat 의 열 성능.
- *"there is no single COTS PMAD solution that can fit all needs"* (p.51).

### 5.11 3.8 Summary (p.55)
- 무게 · 크기 제약 → **>34 % 태양전지 + Li-ion** · 높은 위험 감수가 평판 LiPo · 우주용 아닌 COTS 의 조기 채택을 허용 → 비용 ↓ · 설계 유연성 ↑.
- 시장이 작아 소형 원자력원 같은 복잡한 기술은 못 쓴다 · 표준 PMAD 가 더 필요 · 지상 기술 (LiPo) 은 곧장 쓰고 우주 전통 기술 (연료전지) 의 소형화는 기다린다.
- *"most small nanosatellites in the foreseeable future will still likely carry batteries to support transient loads."* — **요약에 전고체 언급 0.**

### 5.12 장 밖 — 전문에서 'batter' 를 검색해 걸린 문단 중 둘 (그 문단만 읽었다 · 정독 아님)
- **7장 열제어 §7.3.1 Heaters (인쇄 p.212 · PDF p.241)**: *"Heaters are usually controlled by a thermostat or temperature sensor and used in cold environments to maintain battery temperatures, typically for components with the narrowest temperature limits. The low mass of SmallSats requires little additional heater power to maintain temperature limits ..."* · 전기 히터 TRL 7–9 (LEO). → 소형 위성에서 **배터리가 온도 허용폭이 가장 좁은 부품이라 히터로 셀 온도를 지킨다**는 서술 — 기획 원칙 2 (셀 온도 ≠ 외부 온도) · H6 의 전제와 같은 이야기 (수치 0).
- **14장 보고서 전체 요약 (인쇄 p.408 · PDF p.450)**: *"One of the most critical enabling areas is energy storage and power management. Ongoing research into solid electrolyte materials is driving the next generation of batteries, offering improved safety, energy density, and thermal stability compared to traditional lithium-ion designs."* → 보고서 전체 요약은 전고체를 '가장 중요한 동력 분야' 의 차세대로 꼽는다 (전력 장 요약 §3.8 에는 전고체가 0 회인 것과 대조).
- 나머지 장 밖 'batter' 문단 (2장 p.13 · 9장 p.270 · 10장 p.285 · 11장 p.329 · 12장 p.378 · 380 · 381) 은 플랫폼 선택 · 통신 탑재체의 전력 제약 · 발사 직전 충전 · IoT 기기 · 추적 장치 내장 전지 이야기로 우리 축과 무관해 한 줄씩만 봤다.

---

## 6. 논증 흐름 종합 — 어디가 두껍고 어디가 비었나

| 고리 | 근거의 두께 | 비고 |
|---|---|---|
| 소형 위성 표준 = III-V 태양전지 + Li-ion | 두껍다 — 셀 18 · 패널 ≈150 행 · 18650 실적 7 행 · 팩 24 · PMAD 49 | 단 전부 제조사 자료 · 표 오류 있음 (§3d · §3g) |
| 배열 질량이 심우주 한계 (SP ≈30 W/kg 군집) | 중간 — 389 임무 데이터셋 그림 셋 | 데이터셋 정의는 남의 논문 (ref 1) · `Figure 3.4` 경계는 효율 ≈29 % 를 깐다 (§8-③) |
| 우주급 셀 = 에너지 ↔ 수명 맞바꿈 | 얇다 — 정성 문장 + 팩 표의 간접 정황 | 수명 · 사이클 데이터 0 |
| Li-ion 온도 · 사이클 범위 | 얇다 — `Table 3-6` 하나 (출처 번호 깨짐 · 2016 웹 표로 추정) | 우주 조건 (DoD · 온도) 미지정 |
| 전고체 = 안전하고 우주에 유망 | **가장 얇다** — 정성 문장 + JAXA 한 줄 + 지상 EV 셀 표 | 황화물 · 온도 · 압력 · 시험 0 · 표 출처 없음 |
| 전고체 과제 (열전도 · CTE) | 얇다 — 리뷰 한 편 (ref 46) 의 정성 | 수치 0 — **우리 계산이 채울 수 있는 자리** (`## 우주 임무 관점` (d)) |
| HESS · 슈퍼커패시터 | 중간 — 비행 실적 1 건 (CSUNSat-1) + ESA 자격 1 건 | 인용 번호 깨짐 (§10-①) |

---

## 7. 우리 DFT 대비 — 비교할 값 없음 (`../our_dft_baseline.md`)

> **물성 4축 (A 이온전도 · B 산화 · C 기계 · D 전자구조) 에 수치로 넣을 것이 없다.** 이 장에는 재료 하나의 측정값 · 계산값이 없다. 우리 값은 옮기지 않는다 — 위치만 적는다.

| 항목 | 이 장 (소환값 · 정성) | 우리 (위치만) | 같은가 · 다른가 · 왜 |
|---|---|---|---|
| 계 | 전해질 종류 = "polymer-based, inorganic, and polymer-inorganic composites" · **황화물 0 회** | comp1 (Li₆PS₅Cl) · modelc (LPSCl1.6) — `our_dft_baseline.md` | 대조할 계가 없다 |
| A. 이온전도 | *"maintain high ionic conductivity"* (수치 0) | MLIP-MD Ea · D — `our_dft_baseline.md` · `db/properties/canonical_registry.json` | 비교 불가 (값 없음) |
| B. 산화 | 'high-voltage cathodes' 를 Li-ion 후계로만 · *"high charge voltages ... accelerates degradation"* (정성) | grand-potential ESW — `our_dft_baseline.md` 산화 onset 행 · 셀 작동창 2.5–4.25 V (CLAUDE.md) | 방향만 같은 이야기 (고전압 = 열화) · 수치 비교 없음 |
| C. 기계 | **CTE 불일치 → 온도 변화 중 기계 응력** (정성 · ref 46) | C_ij · B₀ · E_VRH — `our_dft_baseline.md` (CTE 자체는 우리 값 없음 · 기획 V14 의 D'Amore 값은 문헌) | 이 장이 말한 과제의 **입력 물성 일부를 우리가 갖고 있다** (탄성) · CTE 는 공백 |
| 열 | **고체전해질의 낮은 열전도 → 국부 과열** (정성) | 우리 열전도 계산 없음 | 공백 — `## 우주 임무 관점` (d) 의 제안 |
| D. 전자구조 | 없음 | fixed-occ nscf 띠틈 | — |

→ `comparison_vs_ours.md` 물성 4축 행 **없음** (Reference key 행만 · 보고 4).

---

## 8. 검산 (우리 산수) — 후처리 대신 ★

① **`Table 3-5` 겉보기 밀도** (kg/L = Wh/L ÷ Wh/kg) — §3d 표 마지막 칸. 18 행 1.10–2.05 · 4 행 0.40–0.82 (칸 바뀜 의심).
② **`Table 3-5` 통계** — Wh/kg 23 값 중앙값 152.5 · 평균 136.2 · 최소 57.75 · 최대 250 (KANON 빼면 최대 178.1 · 중앙값 148.25).
③ **`Figure 3.4` 영역 경계의 숨은 가정** — 100 m² 배열이 거리 r 에서 내는 출력 P = 100 m² × 1361 W/m² × η / r² (AM0 1361 W/m² 는 우리가 넣은 일반값). η = 0.29 면 P = 1000 · 300 · 100 W 에서 r = **6.28 · 11.47 · 19.87 AU** — 그림 경계 (`figure-read ≈` 6.3 · 11.5 · 20) 와 맞는다. 즉 경계는 **BOL 셀급 효율 ≈29 % 를 모든 거리에서** 깐다 (저온 · 저조도 손실 · 열화 없음). `Figure 3.1` 의 경험 효율 평균 8.15 % 를 넣으면 **3.33 · 6.08 · 10.53 AU** 로 절반 남짓 줄어든다.
④ **`Table 3-1` Pmp = Vmp × Jmp** — 15/18 행 일치 · 3 행 불일치 (§3g).
⑤ **LEO 사이클 수 (시나리오 B 대조용)** — 90 분 궤도 16 회/일 × 365.25 × 5 년 = **29,220** · 95 분이면 27,682. 기획 수치 '~29k cyc/5yr' (02 §1 시나리오 B) 은 90 분 궤도 셈과 맞는다. 이 장의 Li-ion 2,000–70,000 회 (`Table 3-6`) 는 범위가 너무 넓고 DoD · 온도가 없어 **그 29k 를 견디는지 판정할 수 없다.**
⑥ **`Figure 3.4` 의 1 W/kg 도달 거리** — √(SP₁AU / 1 W/kg): √10 = 3.16 · √100 = 10 · √1600 = 40 AU — 그림과 일치 (곡선이 1/r² 임을 확인).

---

## 9. Figure set ★

| Fig | 내용 (무엇을 보여주나) | 우리 활용 |
|---|---|---|
| 3.1 | 389 임무 (1989–2021) 의 출력 · 거리 / 배열 면적 · 질량 / 경험 효율 · 비출력 분포 · 그림 상자 평균값 (998.48 W · 12.79 m² · 74.58 kg · 8.15 · 27.44 W/kg) | 우주 트랙 배경 슬라이드 ('경험 효율 ≈8 % 대 셀 30 %') · 배터리와 무관 |
| 3.2 | 6U 위성 사진 둘 (Exobotics XO-BUS · XCUBE-1 / NASA JSC R5-S10) — 몸체 부착 태양 패널 | 없음 (사진) |
| 3.3 | 배열 질량 대 지구 기준 출력 · 1 · 30.2 · 200 W/kg 선 · 거리 색 | 비출력 군집 (~30 W/kg) 인용 시 원 그림 |
| 3.4 | 가상 배열 SP (10 · 100 · 1600 W/kg) 의 거리 한계 · 100 m² 영역 (100 · 300 · 1000 W) | 경계가 η≈29 % 를 깐다는 우리 점검 (§8-③) · 시나리오 E 배경 |
| 3.5 | IMM 다접합 태양전지 단면 (GaInP 1.9 eV · GaAs 1.4 eV · GaInAs 0.9 eV · 흡수 스펙트럼) | 없음 (태양전지) |
| 3.6 | Ragone 도식 (연료전지 · Li-air · Li–S · Li-ion · Ni-Cd/Ni-MH · Pb-acid · LIC · 슈퍼커패시터 · 커패시터) | 전지 계층 개념도로만 · Li-ion 타원 (≈20–210 Wh/kg) 은 수치로 쓰지 않는다 |
| 3.9 | 레이더 14 축 · 슈퍼커패시터 · NiMH · Li-ion · LIC (Airbus · ESA 2016) · 온도 범위는 슈퍼커패시터 ≈4 · Li-ion ≈3 | 시나리오 A 피크 부하 (HESS) 논의 배경 · 정성 |
| Table 3-1 | 우주 태양전지 18 종 (효율 · Voc · Vmp · Jsc · Jmp · Pmp) | 3 행 Pmp 불일치 (§3g) — 표 오류의 예 |
| Table 3-2 | 태양 배열 · 패널 제품 (21 사 · 5 쪽 · 크롭 5 장) | 비출력 범위 18–140 W/kg |
| Table 3-3 | 상용 5 사 · 우주용 5 사 Li-ion 제조사 | 중국 제외 · Tesla 가 우주용 칸 |
| Table 3-4 | 18650 셀 7 종 · 비에너지 · 비행 실적 | **우주 실적 인용의 원 표** (COTS 18650 의 심우주 · 화성 실적) |
| Table 3-5 | 팩 24 종 · Wh/L · Wh/kg · Ah · 최대 방전 · 셀 | 팩 비에너지 중앙값 152.5 Wh/kg (우리 산수) · 온도 · 수명 칸 없음 · 의심 행 4+2 |
| Table 3-6 | Li-ion 대 슈퍼커패시터 18 항목 (온도 · 사이클 포함) | 일반값 · 출처 번호 깨짐 — 우주 셀 값으로 쓰지 않는다 |
| Table 3-7 | 전고체 5 종 (Solid Power 3 · QuantumScape 예상 2) · Wh/kg · Wh/L | NASA 가 꼽은 '전고체 현황' = 지상 EV 셀 · 황화물 · 우주 실적 없음 |
| Table 3-8 | PMAD 49 제품 · 질량 · 부피 · 피크 출력 · 입출력 전압 · 효율 (크롭 3 장) | 일식 / 일조 출력 구분 (DHV) · 배터리 버스 전압 예 |

---

## 10. 비판 — 이 장의 약한 곳 ★

① 🔴 **인용 번호가 깨졌다 (§3.5.2 슈퍼커패시터 · `Table 3-6`).** 본문 (51) "60 Wh/kg" · (54) "ESA 2010 study" · (55) "comparison chart" · (56) "`Table 3-6`" · (58) "LIC" 가 가리키는 목록 항목은 각각 HESS 나노위성 논문 · CubeSat EPS 논문 · AMPS TechPort 이고 **(56) · (58) 은 목록에 없다.** 내용이 맞아 보이는 (37)–(41) (고에너지 슈퍼커패시터 2025 · COTS 슈퍼커패시터 우주 자격 2016 · SupercapTech 2016 · POWERBOX 2019 · LIC 리뷰 2021) 은 본문에서 한 번도 안 불린다 (우리 대조 · 추정). 같은 일이 6장 GEVS 문장에도 있다 (`## 우주 임무 관점` (c)). → **이 장의 수치를 인용할 때는 원 출처를 따로 찾는다.**
② 🔴 **단위 오기** — LIC *"maximum specific power of <350 Wh/kg"* (출력이면 W/kg) · 서론 *"specific power or power-to-mass ratio (Wh kg−1)"* (출력이면 W kg⁻¹) · `Table 3-6` 방전 온도 행 단위 없음.
③ 🔴 **표 옮겨 적기 오류** — `Table 3-1` Pmp 3 행 (1367 · 1353 · 270) · `Table 3-5` SatRev 열 밀림 · ISISPACE 4S1P Ah · 밀도 <1 kg/L 4 행 (§3d · §3g). 장 머리말이 스스로 '제조사 자료 · 미검증' 이라 했지만 **옮겨 적기는 NASA 쪽 일**이다.
④ 🟠 **선택 편향** — 중국 제조사를 의도적으로 뺐다 (p.42). 소형 위성 배터리의 실제 시장 분포를 대표하지 않을 수 있다.
⑤ 🟠 **'SOA' 와 '예상치' 가 섞였다** — `Table 3-7` 의 QuantumScape 'projected' · Solid Power 행은 측정 · 목표 구분 없음 · 출처 없음. 전고체 표에 **우주 실적 · 황화물 · 작동 온도 · 압력이 한 칸도 없다** — '전고체 현황' 이라기보다 EV 업계 목표치 목록이다.
⑥ 🟠 **JAXA 한 문장의 정보량** — '434 일 특성화' 외에 셀 화학 · 온도 · 결과 (용량 유지) 가 없다. 이 문장만으로는 "우주에서 검증됐다" 의 범위를 말할 수 없다 (434 일 수치도 Miyazawa 원문 대조 전 · inbox 에 없음).
⑦ 🟡 **용어집 잔재** — 용어집 38 항목 중 SABER · PEASSS · OSCAR · TPV · TR · RHUs · RPS · OPV · PET · KSC · GRC · AFRL 12 개가 본문에 약어로 0 회 (옛 판 내용을 지우고 용어집은 남긴 것으로 본다). 특히 SABER (용어집 풀이 *"Solid-state Architecture Batteries for Enhanced Rechargeability and Safety"*) 가 용어집에만 있다 — 고체전지 과제 서술이 이 판 본문에서 빠졌다는 정황 (기획 V05 'NASA SABERS' 를 이 판 본문으로 뒷받침할 수 없다 · 용어집 한 줄뿐).
⑧ 🟡 **본문 ↔ 표 번호 어긋남** — "`Table 3-3` lists battery pack products, organized by specific energy" (실제는 `Table 3-5` · 이름 순) · 그림 번호 3.7 · 3.8 공백 · 인쇄 p.45 공백 · PDF 메타데이터 제목 '2025 report'.
⑨ 🟡 **약한 출처** — 450–500 Wh/kg '실용 한계' 는 블로그 (ref 22) · PMAD 전력 두 배는 시장조사 페이지 (ref 53) · Amprius 는 회사 발표 (ref 23).
⑩ 🟡 **`Figure 3.4` 의 '한계' 는 효율 ≈29 % 를 깐다** (§8-③) — 같은 장 `Figure 3.1` 의 경험 효율 8 % 와 어긋나는 가정이라 도달 거리가 약 2 배 낙관적이다 (우리 산수).
⑪ 🟡 **`Figure 3.6` 의 Li-ion 범위 (≈20–210 Wh/kg)** 가 본문 150–270 Wh/kg 과 안 맞는다 — 남의 리뷰의 일반 도식이라 생긴 일 · 캡션 "(2023)" 대 목록 *Chem. Rec.* 2024.

---

## 우주 임무 관점

> 기획 원문: `kb/projects/space_battery/v3_1_final/knowledge/` (00 §3 · 02 §1 · 03 §3 · 05 V01 · V18) — **고치지 않는다.** 아래 판정은 원문 (이 PDF — 전력 장 정독 + 458 쪽 전문 텍스트 검색) 을 직접 본 것만이고, 기획 수치는 '기획 수치' 로 표시한다. 등록부의 상태 (`CONTRADICTED` · `PARTIALLY VERIFIED`) 는 기획이 매긴 것이지 우리 판정이 아니다.
> 머리 주석 값은 읽기 목록 그대로: 시나리오 B · 가설 없음 · 주장 V01, V18 (이견은 (c) 끝).

### (a) 어디에 걸리나

| 축 | 걸리는 곳 | 근거 |
|---|---|---|
| 시나리오 **B** (주기 일식 LEO DC · 30–36 분 식 · ~29k cyc/5yr — 02 §1 · 기획 수치) | LEO 일식이 EPS 과설계의 이유 · 배터리 + 태양 배열 짝 · 노화 변수 (온도 · 속도 · DoD · 보관) · 임무 조건 수명 시험 필수 · Li-ion 2,000–70,000 회 (일반 표) · 우주급 셀 5–15 년 · PMAD 의 일식 / 일조 출력 구분 | p.30 · 41–42 · 48 · 52 |
| 시나리오 A (지속 일조 · 피크 셰이빙) — 목록 밖 | **HESS · 슈퍼커패시터 = 피크 부하 담당** · 유일한 우주 HESS = CSUNSat-1 (2017) — 기획 02 §1 A 칸의 "LIC/기존 LIB 가 유리할 수 있음" 과 닿는다 | p.47–49 |
| 시나리오 C (장기 정지 · safe mode) | 직접 근거 없음 (배터리 보관 · 저온 방치 수치 0) | — |
| 시나리오 D · E (달 · 심우주) | COTS 18650 의 심우주 · 화성 실적 (Ingenuity · Lunar Flashlight · BioSentinel · MarCO · NeaScout · Europa Clipper) · 전고체를 심우주용으로 방사선 · 진공 · 기계 강건성 맞춤 개발 중 (정성) · 배열 질량 한계 (`Figure 3.3`–`3.4`) — 셀 온도 관리 방식은 원문에 없음 | p.43 · 48 · 36–38 |
| 가설 H1–H6 (00 §3) | 목록 값 = 없음. 닿는 정성 문장: **CTE 불일치 → 온도 변화 중 기계 응력** (= H2 · H4 의 전제) · **낮은 열전도 → 국부 과열** (H3 · H6 쪽) · 온도 요동 · 고전압이 열화를 키운다 (H2 · H3) — 전부 수치 0 · 리뷰 한 편 (ref 46) · 장 밖 7장: 배터리 = 온도 허용폭이 가장 좁은 부품 → 히터로 유지 (H6 의 전제 · 수치 0) | p.41 · 49 · 7장 p.212 |
| 계산 게이트 K0–K5 (03 §3) | K0 (DFT): 탄성 (C_ij) 은 우리에게 있다 · K1–K2 (MLIP): α(T) · 열전도 κ(T) 가 이 장이 꼽은 두 과제의 입력 · K3 (DEM/FEM): CTE 불일치 응력 · 접촉 손실 · K5 (방사선): '방사선 내성 맞춤 개발' 한 줄 (수치 0) | p.48–49 |

### (b) 기획 주장 등록부 (`05_CLAIM_REGISTER.csv`) — 기획이 이 보고서로 주장한 것

**V01** (topic: JAXA Miyazawa 2025 (-50°C vs -40°C) · 기획 상태 `CONTRADICTED`)

| 칸 | 기획이 적은 것 |
|---|---|
| existing_claim | v3.0 docs/03 및 T3-01: -50°C 저온 방전 주장 |
| actual_source | Miyazawa et al., Aerospace 12(6), 514 (2025) MDPI HTML; **NASA SmallSat SOA 2026** |
| page_fig_table_section | Introduction vs Table 1; **NASA SOA 2026 p.65** |
| actual_test_conditions | 실증 셀(Li6PS5X/NCM/Gr) 권장 충전 +20~120°C, 권장 방전 -40~120°C; 서론에서 이전 유사 설계 연구의 -50°C 언급 |
| what_source_supports | 이번 실증 셀의 직접 권장 방전 하한은 -40°C이며, -50°C는 서론의 이전 유사 설계 연구와 구분되어야 함 |
| validity · contradictory | 단순 'Maxell 혼동' 단정을 수정하고 '서론의 이전 연구(-50°C)와 본 논문 실증 셀(-40~120°C)의 혼용'으로 정정 · 본 논문 Table 1의 직접 실증 권장 범위는 충전 +20~120°C / 방전 -40~120°C |
| revision | 서론의 이전 연구 결과(-50°C)와 본 실증 셀 Table 1(-40~120°C)을 명확히 분리 표기 |

**V18** (topic: NASA/ESA 우주 배터리 시험 규격 · 기획 상태 `PARTIALLY VERIFIED`)

| 칸 | 기획이 적은 것 |
|---|---|
| existing_claim | NASA JSC-20793 Rev D, EP-WI-035/036, GEVS(14.1 Grms/TVAC), ASTM E595, ESA ECSS-E-ST-20C / HB-20-02A |
| actual_source · url | NASA Standards Portal; ESA ECSS Portal; Track C 공식 문서 링크 · https://standards.nasa.gov/standard/JSC/JSC-20793_D |
| page_fig_table_section | 공식 규격 목록 및 **NASA SOA 2026** |
| actual_test_conditions | 유인(>80 Wh PPR), 발사 환경, 진공 아웃가스(TML≤1%, CVCM≤0.1%), ESA 배터리 시험 핸드북 |
| what_source_supports | 규격 코드 실존 및 ECSS-E-ST-20-08C(태양전지) vs 20C/HB-20-02A(배터리) 구분 확인 |
| validity · contradictory | 개별 임무(유인 vs 무인 상용 LEO)마다 tailoring이 달라 14.1 Grms·JSC-20793이 모든 ODC에 일률 강제되지 않음 · SpaceX Starlink 등 상용 무인 LEO는 자체 HASS/qual 기준 적용 |
| revision | 규격 실존은 PARTIALLY VERIFIED; '임무별 tailoring 참고 기준'으로 격하 |

### (c) 원문 대조 판정

**쪽 확인 먼저** — 등록부의 'NASA SOA 2026 p.65' = **원본 PDF 뷰어 p.65 = 인쇄 p.49** (§3.5.3 끝 · JAXA 문장 · `Table 3-7` · §3.5.4 시작). 인쇄 p.65 (원본 PDF p.85) 는 4장 추진 §4.5 'Overview of In-Space Propulsion Technology Types' 이고 배터리 · 온도 언급이 없다 (텍스트로 확인).

**V01**

| 하위 주장 | 판정 | 근거 (쪽 · 그림 · 표) |
|---|---|---|
| JAXA 실증 셀의 권장 방전 하한 −40 °C (Miyazawa Table 1) | **원문에 없음** | p.49 의 JAXA 문장 전체가 *"Researchers at JAXA successfully characterized ASSLB on the ISS for 434 days that confirms their potential application to space exploration (44)."* — 온도 0 |
| 서론의 −50 °C (이전 유사 설계 연구) | **원문에 없음** | 같은 문장 · 전력 장에 −50 °C 표기 0 회 (문자열 '-50' 은 '450-500 Wh/kg' 의 일부뿐) |
| 권장 충전 +20 ~ 120 °C | **원문에 없음** | 같은 |
| 셀 구성 Li₆PS₅X / NCM / 흑연 | **원문에 없음** | 전력 장에서 sulfide · argyrodite · Li6PS5 · NCM · graphite 0 회 (NMC 는 `Table 3-7` QuantumScape 예상치 행 이름 한 번 · sulfide · argyrodite · Li6PS5 · NCM 은 458 쪽 전문에도 0 회) |
| 'Maxell 혼동' (validity 칸) | **원문에 없음** | Maxell · Hitachi 0 회 (458 쪽 전문) |
| 'NASA SOA 2026 p.65' 쪽 표기 | **지지 (쪽만 · PDF 뷰어 쪽)** | PDF p.65 = 인쇄 p.49 에 JAXA 문장이 있다 · 인쇄 p.65 는 무관 |
| JAXA ISS 전고체 실증의 존재 · 출처 Miyazawa 2025 | **지지** | p.49 + ref (44) = Miyazawa et al. *Aerospace* 12(6):514 (2025) · DOI 10.3390/aerospace12060514 (p.58) · '434 일' 은 이 보고서의 숫자 (Miyazawa 원문 대조 전) |

**V01 종합 판정: 원문에 없음** — 이 보고서는 JAXA 셀의 온도 범위를 한 글자도 적지 않아 **−40 / −50 °C 를 판정할 근거가 못 된다.** 판정은 Miyazawa 원문 몫이다 (읽기 목록 key `miyazawa2025_iss_assb_demo` · inbox 에 PDF 없음 · 기획은 MDPI HTML 로 봤다고 적었다).
⚠ **혼동 주의**: 같은 쪽 앞 (p.48) `Table 3-6` 의 −40 °C 는 **슈퍼커패시터** 충전 · 방전 하한이다 (Li-ion 은 충전 0 °C · 방전 −20). 바로 아래에서 전고체 절이 시작되므로 이 −40 을 전고체 · JAXA 값으로 옮기면 안 된다.

**V18**

| 하위 주장 | 판정 | 근거 |
|---|---|---|
| NASA JSC-20793 Rev D | **원문에 없음** | '20793' · 'JSC-' 0 회 (458 쪽 전문 PyMuPDF 검색) |
| EP-WI-035 / 036 | **원문에 없음** | 'EP-WI' 0 회 |
| GEVS | **부분 지지 — 다른 장 · 배터리 규격 아님** | 6장 구조 · 기구 · 재료 §6.2.3 (인쇄 p.172 · PDF p.198): *"The NASA CubeSat Launch Initiative (CSLI) requires CubeSat or SmallSat systems to withstand the General Environmental Verification Standard (GEVS) vibration environment of approximately 10 Grms over a 2-minute period (6)."* · 6장 참고문헌 (4) = *"GSFC General Environmental Verification Standard (GEVS) for GSFC Flight Programs and Projects," GSFC-STD-7000B, 28 April 2021* (인쇄 p.194) · ⚠ 본문 인용 (6) 은 목록에서 'Deployable Composite Booms (DCB)' 웹페이지다 (번호 어긋남) |
| 14.1 Grms | **원문에 없음** | 원문 값은 'approximately 10 Grms over a 2-minute period' (CSLI 발사 진동) · 문자열 '14.1' 5 개는 모두 통신 · 지상 데이터 시스템 장 (인쇄 p.265–267 · 313) 의 치수 (19.9×14.1×12.1) · 데이터율 (14.1 Mbps) · '114.15' 의 일부 |
| TVAC (열진공) | **원문에 없음 (배터리 · 전력 장)** | 'TVAC' 1 회 = 추진기 코일 3000 사이클 시험 (4장) · 'thermal vacuum' = 2장 일반 문장 (p.7 · 11) · 4장 추진기 · 13장 붐 시험 · 수치 · 등급 0 |
| ASTM E595 (TML ≤ 1 % · CVCM ≤ 0.1 %) | **원문에 없음** | 'E595' · 'TML' · 'CVCM' 0 회 · ASTM 은 6장 3D 프린팅 필라멘트 물성 (D648 · D256 · D638 · D790) 만 |
| ESA ECSS-E-ST-20C / HB-20-02A | **원문에 없음** | 'ECSS' 0 회 · ESA 는 전력 장에서 슈퍼커패시터 연구 · Nesscap 10F 자격 · 그림 출처로만 |
| 유인 > 80 Wh PPR | **원문에 없음** | 'PPR' 은 참고문헌 (26) 제목 *"Scale-Up of PPR Battery Design for 21700 Format Cells"* (NASA Aerospace Battery Workshop 2023) 뿐 · 정의 · 80 Wh 문턱 · 유인 조건 없음 |
| 진공 아웃가스 | **원문에 없음 (수치)** | 'outgas' 는 추진 · 구조 장의 일반 문장 · 전고체는 '진공 적합성' 을 개발 목표로만 (p.48) |
| 'tailoring' — 임무마다 다르다 (validity · revision) | **지지 (방향)** | *"These factors make life testing under mission-specific conditions essential before launch"* (p.41) · *"Providers typically define environmental qualification expectations (random vibration, shock, thermal vacuum, electromagnetic compatibility/interference)"* (2장 · 인쇄 p.7) · *"Environmental qualification—random vibration, shock, thermal vacuum, and electromagnetic compatibility—should match the launch and orbit"* (2장 · 인쇄 p.11) · COTS (−40 ~ +85 °C) 대 MIL/QML (−55 ~ +125 °C) 부품 선택 (p.28) — 단 **유인 대 무인 · JSC-20793 의 적용 범위는 원문에 없음** |
| Starlink 등 상용 무인 LEO 의 자체 HASS / qual (contradictory) | **원문에 없음** | 'HASS' 0 회 · Starlink 는 전력 장에서 태양 배열 표준화 문장 (p.30) 에만 · 다른 장은 추진제 (크립톤 · 아르곤 홀 추진기) · 발사 통계 · 궤도 교통 관리 문장 — 배터리 · 시험 기준 0 |

**V18 종합 판정: 원문에 없음** — 기획이 든 배터리 시험 규격 다섯 묶음 중 넷 (JSC-20793 · EP-WI-035/036 · ASTM E595 · ECSS) 은 458 쪽 어디에도 없고, GEVS 만 **다른 장 (구조)** 에서 CubeSat 발사 진동 요구로 한 번 나온다 (≈10 Grms · 2 분 · 14.1 Grms 아님 · 배터리 전용 아님). 이 보고서는 '시험 규격 목록' 의 출처가 될 수 없다. 기획의 '임무별 tailoring 참고 기준' 이라는 격하 방향은 이 보고서의 일반 문장과 맞는다.
(우리 배경지식 · **원문 미대조**: GEVS 의 일반 부품 랜덤 진동 표에서 14.1 Grms 는 자격 (qualification) 등급 · 10.0 Grms 는 인수 (acceptance) 등급으로 알려져 있다 — 그렇다면 기획의 14.1 과 이 보고서의 ≈10 은 모순이 아니라 등급 차이일 수 있다. GSFC-STD-7000B 원문으로 확인해야 한다 · 읽기 목록에는 GEVS 항목이 없다.)

읽기 목록 `our_check` 에 옮길 두 줄 (메인 세션 몫):
> **V01**: "원문 대조 2026-11-29 (digest yost2026_nasa_smallsat_soa_power): **원문에 없음** — 등록부의 'p.65' 는 PDF 뷰어 쪽 (= 인쇄 p.49). 그 쪽의 JAXA 문장은 'characterized ASSLB on the ISS for 434 days' + ref (44) Miyazawa 2025 뿐 · −40 / −50 °C · +20~120 °C · Li₆PS₅X/NCM/Gr · Maxell 모두 0 회 → V01 판정은 Miyazawa 원문 몫 (inbox 에 없음). 같은 쪽 앞 (p.48) Table 3-6 의 −40 °C 는 슈퍼커패시터 값."
> **V18**: "원문 대조 2026-11-29: **원문에 없음** — JSC-20793 · EP-WI-035/036 · ASTM E595 (TML/CVCM) · ECSS · 14.1 Grms · TVAC 수치 · >80 Wh PPR 모두 458 쪽 0 회 · GEVS 만 6장 (인쇄 p.172) CSLI 발사 진동 'approximately 10 Grms over a 2-minute period' (참고문헌 GSFC-STD-7000B 2021) — 배터리 규격 아님 · 'tailoring' 방향은 지지 (p.7 · 11 · 28 · 41)."

⚑ **이견 · 참고** (주석은 목록 값 그대로 둔다):
- **가설 칸에 H2 · H4 를 걸 만하다** — 이 장이 꼽은 전고체 과제 ② (CTE 불일치 → 온도 변화 중 기계 응력 · p.49) 가 H2 (반복 열사이클의 비가역 접촉 손실) · H4 (적층압 경계 · CTE 불일치) 의 전제와 같은 말이다 (정성 · 리뷰 한 편). 근거가 얇아 '지지' 가 아니라 '배경' 이다.
- **시나리오 A 도 걸 만하다** — HESS · 슈퍼커패시터 (피크 부하) 서술 (p.47–49).
- 목록 밖 V 참고 판정 (판정은 메인 세션 몫): **V02** (JAXA 지상 보관 · 사이클 · 감마선 · ISS 온도) — 이 보고서엔 '434 일' 뿐 · 나머지 원문에 없음 · **V05** (NASA SABERS · S–Se/holey graphene >500 Wh/kg) — 본문은 SSLSB '이론 >500 Wh/kg' (ref 43) 일반 문장뿐 · SABER 는 용어집에만 (본문 0 회) · S–Se · holey graphene · 바이폴라 0 회 → 원문에 없음 (수치는 '이론값' 으로만 겹친다) · **V09** (Starlink 230 Wh/kg 팩) — 원문에 없음 · **V26** (Si-Graphite LEO 25k–40k 사이클) — Si 음극 언급 (p.42 · Amprius · Solid Power Silicon EV Cell) 은 있으나 LEO 사이클 0 → 원문에 없음 · **V28** (RFC 교차점) — URFC 정성뿐 → 원문에 없음.

### (d) 온도 구분 · 우리 계산으로 이을 수 있는 것

- **온도 셋을 섞지 않는다** (기획 원칙 2). 이 장의 온도는 ① **부품 정격** (COTS −40 ~ +85 °C · MIL/QML −55 ~ +125 °C · p.28 — 전자 부품) ② **태양 패널 표준 시험 조건** (~28 °C · p.32 · `Table 3-2` Lockheed "BOL at 28C") ③ **셀 작동 허용 범위의 일반값** (`Table 3-6` Li-ion 충전 0–45 °C · 방전 −20–60 / 슈퍼커패시터 −40–65 · −40–85) 셋이다. **궤도 외부 환경 온도와 위성 안 배터리 셀의 실제 온도는 한 줄도 없다** — JAXA ISS 실증의 셀 온도도 없다 (기획 V02 의 'ISS 19~23 °C' 는 이 보고서로 확인 불가). 장 밖 7장 (p.212) 은 셀 온도를 히터로 지킨다는 정성 한 줄만 준다 — 외부가 추워도 셀은 허용 범위에 두는 것이 소형 위성의 기본 설계라는 뜻이고, 이것이 바로 기획 원칙 2 가 셀 온도와 외부 온도를 가르라는 이유다.
- **우리 계산으로 이을 수 있는 것** — 이 장이 정성으로만 꼽은 전고체 과제 둘을 수치로 바꾸는 일:
  ① **CTE 불일치 응력** (K1–K2 → K3): MLIP 준조화 · NPT 로 LPSCl 의 α(T) 를 내고 (기획 V14 의 D'Amore 값과 대조) · 우리 탄성 (C_ij · B₀ · E_VRH — `our_dft_baseline.md` 위치) 과 묶어 양극 · 음극 · 집전체와의 열팽창 불일치 응력을 K3 (DEM/FEM) 로 — H2 · H4 의 계산 쪽 근거.
  ② **고체전해질 열전도 κ(T)** (K1–K2): 이 장의 '낮은 열전도 → 국부 과열' 을 LPSCl 값으로 — 우리 규약 밖의 새 보고량이라 **보고량 카드부터** (CLAUDE.md 계산 규율). 우주 열 설계 (H6) 의 셀 내부 열 저항 입력이 된다.
  K0 (DFT) 만으로 이 장의 수치 (비에너지 · 사이클) 를 정할 수는 없다.

---

## 11. 적용 인사이트 ★

① **'NASA 가 본 전고체 현황' 은 비어 있다 — 그게 우리 자리다.** 2026 판 NASA SOA 는 전고체를 '지평선 너머' 에 두고, 우주 실적은 JAXA 한 줄, 제품은 지상 EV 셀, 황화물은 0 회다. 그리고 과제로 **열전도 · 열팽창 불일치** 를 꼽는다. 우주배터리 트랙의 서론 한 문장 근거로 쓸 수 있다 — *"NASA 의 소형 우주선 기술 현황 보고서는 전고체전지를 아직 미래 기술로 분류하고 열 · 기계 과제를 지목한다"* (출처 = 이 장 p.48–49 · 수치 없이).
② **V18 은 규격 원문으로 직접 확인해야 한다** — 이 보고서는 규격 출처가 못 된다. 읽기 목록의 `nasa_jsc20793_revD` · `esa_ecss_battery_standard` 항목이 그 일을 한다. GEVS (GSFC-STD-7000B) 는 목록에 항목이 없다 — 14.1 대 10 Grms (자격 대 인수 등급 추정) 를 가르려면 GEVS 항목을 더하는 것이 좋다 (메인 세션 제안).
③ **시나리오 B 의 '29k 사이클' 은 이 장으로 지지되지 않는다** — Li-ion 2,000–70,000 회는 DoD · 온도 없는 2016 웹 표다 (§8-⑤). B 의 수명 근거는 NASA 배터리 워크숍 · ISS · Starlink 쪽 자료 (V03 · V09 원문) 에서 찾는다.
④ **팩 비에너지 기준선** — 소형 위성 상용 팩 중앙값 ≈150 Wh/kg (제조사 자료 · 우리 산수 · 의심 행 포함) · 우주급 셀 팩 75–91 Wh/kg. 기획의 팩 질량 · 손익분기 (02 §2.3) 에 '현재 소형 위성 팩' 비교점으로 쓸 수 있으나 **측정 조건 없는 제조사 숫자**라는 단서를 같이 단다.
⑤ **COTS 18650 의 심우주 실적이 이미 넓다** (Ingenuity · Lunar Flashlight · BioSentinel · Europa Clipper 등) — '극한 환경 = 새 화학이 필요' 라는 서술을 쓸 때 반론이 된다. 실제 차이는 셀 화학보다 **열 제어 (히터 · 단열)** 에서 날 가능성이 크고, 이 장은 그 부분을 다루지 않는다 (기획 H6 의 질문과 같다).
⑥ **Turyshev 질량 모델의 150–265 Wh/kg 과 같은 범위** (`Table 3-6`) — 기획 V08 계열 숫자의 뿌리가 이 보고서 (옛 판) 일 수 있다. 그렇다면 그 범위도 '일반 웹 비교표' 수준이라는 단서가 따라간다 (2025 판 미확인).

---

## 12. 인용 가능 문장 (영문 초안 · 출처 표기 NASA/TP−20260003140 (2026))

- "NASA's 2026 small-spacecraft state-of-the-art survey still lists solid-state batteries under 'on the horizon' technologies, citing a single flight characterization (JAXA, 434 days aboard the ISS) and identifying low electrolyte thermal conductivity and thermal-expansion mismatch as key challenges (NASA/TP−20260003140 (2026), pp. 48–49)."
- "Commercial Li-ion cells typically provide 150–270 Wh/kg, whereas space-grade cells trade energy density for longevity to support 5–15-year missions (NASA/TP−20260003140 (2026), p. 42)."
- "COTS 18650 cells have flown on deep-space and planetary missions such as Ingenuity, Lunar Flashlight, and BioSentinel (NASA/TP−20260003140 (2026), p. 43)."
- ⛔ 쓰지 말 것: `Table 3-5` · `Table 3-7` 의 단일 제품 값을 측정값처럼 · `Table 3-6` 온도를 우주 셀 · 전고체 값처럼 · '이 보고서가 시험 규격을 정리했다'.

---

## 13. 주의 / 한계 (인용 규율)

- **2 차 집계값이다** — 제조사 자료 · NASA 미검증 (p.28). 단일 제품 수치는 제조사 원 자료로 다시 확인한 뒤에만 인용한다. 의심 행 (§3d ①–③ · §3g) 은 인용하지 않는다.
- **황화물 · argyrodite · LPSCl 근거로 쓰지 않는다** — 0 회다. '전고체 일반' 문장을 황화물 전고체 근거로 옮기지 않는다.
- **온도 · 사이클은 `Table 3-6` (일반 · 출처 깨짐) 뿐** — 우주 셀 · 전고체 셀 값으로 쓰지 않는다. 셀 온도 · 외부 환경 온도 · 부품 정격을 섞지 않는다.
- **쪽 번호는 인쇄 쪽으로 인용한다** — 기획 · 등록부의 PDF 쪽 표기 (p.65) 와 섞이면 엉뚱한 장으로 간다.
- **판 구분** — 2026 판 (May 2026 · NASA/TP−20260003140). PDF 메타데이터의 '2025 report' 나 Turyshev 가 인용한 2025 판 (NTRS 20250000142) 과 섞지 않는다.
- 문헌 수치는 소환값 — 우리 db 절대값과 같은 표에 두지 않는다. 기획 수치 (29k cyc/5yr · 팩 질량 등) 와도 섞지 않는다.
- 전력 장 밖은 등록부가 가리킨 쪽 · 시험 규격 검색 결과 (2장 p.7 · 11 · 4장 p.65 · 6장 p.172 · 194) 와 'batter' 검색에 걸린 문단 (§5.12 · 7장 p.212 히터 · 14장 p.408 요약 등) 만 봤다 — 다른 장은 정독하지 않았다.

---

## 14. 용어 미니사전

- **EPS (Electrical Power System)** — 발전 · 저장 · 배분을 묶은 전력 부분계.
- **PMAD / PCDU** — 전력 관리 · 배분 (변환기 · 스위칭 · 고장 격리 · 전압 조정). 원문은 'PDCU' 로도 적는다.
- **BOL / EOL** — 수명 초기 / 말기 성능. 태양 배열 · 배터리는 EOL 기준으로 설계한다.
- **COTS · MIL/QML** — 상용 기성품 · 군용 / 인증 제조사 목록 부품. 온도 정격 · 선별 강도가 다르다.
- **TRL** — 기술 성숙도 1–9 (NPR 7123.1D Appendix E).
- **비에너지 (specific energy · Wh/kg) · 비출력 (specific power · W/kg)** — 질량당 에너지 · 출력. 원문은 두 단위를 몇 곳에서 섞어 썼다 (§10-②).
- **Ragone 도표** — 에너지 밀도 대 출력 밀도 log–log 도표. 대각선 = 방전 시간.
- **HESS** — 배터리 (에너지) + 슈퍼커패시터 (출력) 혼성 저장. 수동형은 둘을 직접 병렬로 묶는다.
- **LIC (Li-ion capacitor)** — 한쪽은 배터리형 · 한쪽은 커패시터형 전극인 혼성 소자.
- **URFC** — 한 장치로 전기분해 · 연료전지를 오가는 재생 연료전지.
- **IMM (inverted metamorphic multijunction)** — 기판 위에 거꾸로 길러 기판을 떼어 내는 다접합 태양전지.
- **AM0 · STC** — 대기권 밖 태양 스펙트럼 (≈1361 W/m² · 일반값) · 표준 시험 조건.
- **ASSLB · SSLSB** — 전고체 Li-ion 전지 · 고체 Li–S 전지 (원문 약어).
- **GEVS (GSFC-STD-7000)** — NASA Goddard 일반 환경 검증 표준 (진동 · 열진공 등). **CSLI** = NASA CubeSat 발사 기회 사업.
- **Grms** — 랜덤 진동의 실효 가속도 (g 단위).
- **PPR** — NASA 배터리 쪽에서 쓰는 열폭주 전파 저항 설계 (passive propagation resistant) 의 약어 — 이 보고서는 정의하지 않는다 (참고문헌 제목에만 · 풀이는 우리 배경지식).
- **xSyP** — 직렬 x · 병렬 y 셀 배열 (예 4S1P).
- **MPPT** — 태양 배열 최대 전력점 추종.
- **GaN** — 질화갈륨 전력 반도체 (고속 스위칭 · 저손실 · 비행 실적 부족).
- **SWaP** — 크기 · 무게 · 전력.
