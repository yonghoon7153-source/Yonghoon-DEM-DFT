<!-- digest (paper-level STANDALONE) · 2026-11-29 litdb-curator · 대피 세션 (claude/evac-2026-11-25) 에서 작성 — 공유 표 (INDEX · comparison · _curation) 는 메인 세션이 합친다.
     자료 형식: 발표 슬라이드 22 장 (캡션 없음) → 추출기 --slides 로 슬라이드 1 장 = 그림 1 장 렌더 (fig_N = 슬라이드 N = PDF 쪽 N).
     그림: 22 장 중 17 장 실독 (Fig. 2–13 · 17 · 18 · 20–22). 안 본 5 장 = Fig. 1 (표지) · 14 · 15 · 16 (글머리표만) · 19 (간지 'Backup') — PDF 텍스트로 읽음.
     화소 판독: Fig. 12 (격자선 보정 · 상자 모서리) · Fig. 13 (전압 · 전류 · 온도 격자선 보정) · Fig. 7 (삽입 그래프 둘 확대) · Fig. 9 (셀 사진 라벨 확대).
     작업 중 사용 한도로 한 번 멈췄다가 같은 그림 폴더로 이어서 썼다 (재추출 없음 · figures.json 에 viewed / viewed_how 만 더함).
     우주배터리 트랙 절차 3c — 아래 '우주 임무 관점' 절에서 V03 을 원문과 직접 대조. -->

# International Space Station Lithium-Ion Battery Safety Considerations — Penni J. Dalton (IEEE Huntsville Power and Energy Society 발표 · NASA GRC · 2021-02)

> slug `dalton2021_iss_liion` · DOI 없음 (발표 자료) · NTRS `20210010183` (**기획 bib 값 — 이 PDF 안에는 없다 · 우리 미확인**) · type `talk-slides (space-heritage · 설계 요구 · 안전 기능 · 남용 · MMOD · 열폭주 전파 시험 · 궤도 텔레메트리 — 소재 · DFT 0)` · PDF `litdb/inbox/space_archive/dalton_2021_ieee_iss_liion.pdf` (22 슬라이드 = 본편 18 + 간지 'Backup' 1 + Backup 3) · digested `2026-11-29` · status ✅ · 태그 **[외부] · [우주]**
<!-- space: scenario=B · hyp=H6 · claim=V03 -->

> elements: Li, Co, O, C
> methods: — (목록 기법 0 · 실제 내용 = 설계 요구 · 셀 남용 시험 · MMOD 초고속 충돌 시험 · 열폭주 전파 시험 · LEO 사이클 수명 시험 · 궤도 텔레메트리 — 본문 4 장)

> **발표자**: **Penni J. Dalton** — NASA Glenn Research Center · ISS Battery Subsystem Manager (p.1 · 단독)
>
> **자리 · 날짜**: "for IEEE Huntsville Power and Energy Society, February 2021" (p.1) · PDF 메타데이터 작성일 2021-02-25 (UTC−5) · 메타데이터의 제목 · 저자 칸은 비어 있다.
>
> **판 (version)**: 발표 덱이다 — 심사 · DOI · 서지 쪽 번호가 없다 (각 장 아래 'Page No. N' 만). **덱 안의 '지금' 은 장마다 기준일이 다르다**: `Fig. 13` 의 궤도 사이클 수는 "as of Oct. 9, 2019" · `Fig. 18` 의 "to date" 는 날짜가 없다 · `Fig. 17` 은 Ni-H₂ 48 개 교체가 끝났다고 적는다. 2019 년 자료를 2021-02 발표에 다시 쓴 것으로 보인다 (우리 추론 · 원문은 말하지 않는다).
>
> **그림 번호 규칙**: 캡션이 없는 덱이라 추출기 (`--slides`) 가 **슬라이드 1 장 = 그림 1 장**으로 렌더했다 — `Fig. N` = 슬라이드 N = PDF 쪽 N (= 'Page No. N'). 이 digest 에서 `p.13` 과 `Fig. 13` 은 같은 장이다.
>
> **이웃 문헌**: 같은 V03 의 둘째 출처 'ISS Li-ion 시동 · 사이클' (`iss_liion_startup_cycling.pdf` · 기획 표기 Bowens 2017) 은 다른 에이전트가 따로 digest 한다 — 이 digest 는 그 자료의 수치를 옮기지 않고, 겹치는 수치는 이 덱의 쪽에서 확인되는 것만 판정한다. JAXA 황화물 전고체 ISS 실증 (기획 V02 · 읽기 목록 `miyazawa2025_iss_assb_demo`) 과는 '같은 ISS' 라는 것 말고 공유하는 자료가 없다.
>
> talk 역링크 해당 없음 (`litdb/talks/` 인입 대기열에 이 자료 없음) · Jeff Sakamoto 공저 아님.

---

## 0. 이 digest 를 읽는 법 — 우주배터리 트랙의 읽기축

이 자료는 **논문이 아니라 NASA 사업 담당자의 22 장 발표 덱**이다. ISS 의 옛 Ni-H₂ 배터리 ORU 48 개를 Li-ion ORU 24 개로 바꾼 사업 (2009 타당성 → 2017-01 첫 시동) 을 **안전 설계** 쪽에서 요약한다 — 셀 선정 · 남용 시험 · MMOD 차폐 · 2-고장 허용 제어 · 셀 격리 문턱 · 열폭주 전파 시험 · 궤도 텔레메트리. 우리 트랙에서 이 덱을 읽는 이유는 둘이다: **시나리오 B (주기 일식 LEO) 의 실제 비행 실적 — 사람이 타는 LEO 정거장의 사이클 배터리가 어떤 화학 · 온도 · 전압 · 수명 목표로 도는가**, 그리고 기획 주장 **V03** 이 원문과 맞나.

> 🔑 **결론부터**: 셀 · 팩 설계 (134 Ah LCO/흑연 셀 30 개 직렬 · 약 15 kWh · ORU **최대** ~430 lb) 와 비작동 온도 (발사 → 활성화 −40 ~ +60 °C) 는 원문 그대로다. **궤도 셀 온도는 셀 히터 + IEA 암모니아 루프로 좁게 묶여 있고** (`Fig. 13` 대표 그림 figure-read ≈ 17.1–22.5 °C), **저온 쪽은 45 °F (우리 환산 7.2 °C) 에서 끈다** (`Fig. 22`). 60,000 사이클은 **10 년 목표**이고 실적은 궤도 ≈16,000 (2019-10-09) · 지상 45,900 (다른 셀 51 Ah 모듈) / 46,200 (비행 로트 셀) 이다. 2-고장 허용은 과충전 · 과방전 · 과열 제어이고, **셀 내부 단락은 "2-fault tolerance cannot be achieved, therefore DFMR utilized"** 라고 원문이 직접 적는다 (`Fig. 15`).
> **V03 판정은 부분 지지** — 핵심 설계값은 지지 · '~77 Wh/kg' 은 원문에 없는 계산 (최대 질량 기준이라 **하한**) · '2-고장 허용 열폭주 격리' 는 내부 단락 단서가 붙고 · +17 ~ +22 °C 는 그림에서만 · 60,000 은 목표로만 지지된다. 기획 등록부가 '두 PDF 텍스트에서 미검출' 이라 적은 60,000 은 **이 덱 p.5 텍스트에 있다** (아래 '우주 임무 관점' (c)).

> **본 digest 에서 실제로 본 그림 (2026-11-29)**: `Fig. 2`–`Fig. 13` · `Fig. 17` · `Fig. 18` · `Fig. 20`–`Fig. 22` — **22 장 중 17 장**.
> 안 본 것: `Fig. 1` (표지) · `Fig. 14` · `Fig. 15` · `Fig. 16` (글머리표만 · 로고 말고 그림 없음) · `Fig. 19` (간지 'Backup') — 다섯 장은 PDF 텍스트로 읽었다 (PyMuPDF · pdftotext 두 갈래가 같은 글을 준다).
> 그림에서만 읽은 값은 **`figure-read ≈`** 로 표시했다. `Fig. 12` · `Fig. 13` 의 그래프는 래스터 이미지라 **격자선 화소 위치로 보정한 선 중심**으로 읽었다 — `Fig. 12` 빨간 상자가 2.00 / 4.50 V · 189.9 °F 로 나와 본문 문턱 (2.00 V · 4.5 V · 190 °F) 과 맞는 것으로 보정을 검산했다. `Fig. 7` 삽입 그래프 둘 · `Fig. 9` 셀 사진 라벨은 확대해서 읽었다.
> **본문에 없고 그림에만 있는 정보 3 건** (§10): ① 두 셀 공급사 이름 (GS Yuasa · Quallion) 은 글에 없고 `Fig. 7` 그래프 제목에만 있다 · ② 셀 정격 3.7 V 는 `Fig. 9` 사진 라벨에만 있다 · ③ `Fig. 13` 온도 그림은 x 축이 없어 날짜 · 기간 · 어느 배터리인지 알 수 없다 (위 전압 그림은 2019 년 219 일 = 2019-08-07 GMT). **본문 주장을 그림이 부정하는 경우는 없었다** — 대신 작은 흠 둘 (`Fig. 6` 흐름도의 날짜 순서 · `Fig. 17` 사진이 2011 년 HTV2) 이 있다 (§10).

---

## 1. 한 줄 요약

ISS 의 노후 Ni-H₂ 배터리 ORU 48 개를 **GS Yuasa 134 Ah LCO/흑연 셀 30 개 직렬 (약 15 kWh) Li-ion ORU 24 개 + 어댑터 판 24 개**로 바꾼 사업의 안전 설계 요약이다. 접근은 세 갈래 — ① 셀 생산 · 선별 관리로 고장 확률을 낮추고, ② ORU 내부 제어로 2-고장 허용 (안 되면 DFMR), ③ 외부 시스템 제어로 2-고장 허용 (p.2). 셀마다 전압 2 · 온도 2 센서를 달고 4.5 V · 2.00 V · 190 °F 에서 셀을 영구 격리하며 (p.12 · p.14), 셀 쌍 사이 복사열 차단판 12 장 (p.11) · MMOD 차폐 (p.8) · 압력 방출 + 화염 트랩 (p.10) 을 겹쳤다. 살아 있는 셀 6 + 모의 셀 24 의 비행형 배터리에서 열폭주가 번지지 않았고 불꽃이 함 밖으로 나오지 않았다 (p.18). 궤도에서는 BOL EOCV 3.95 V 로 낮춰 돌리며 매 궤도 셀 균형을 맞추고 (p.13 · p.21), 셀 온도는 히터 + 암모니아 루프로 좁게 묶인다 — 대표 그림 figure-read ≈ 17.1–22.5 °C (p.13). 목표는 10 년 / 60,000 사이클 (수명 말 최소 48 Ah, p.5) 이고, 실적은 2019-10-09 기준 첫 배터리들 (1A/3A) 에서 궤도 ≈16,000 사이클 (p.13).

⚠ **일식 (eclipse) · 방사선 · 진공이라는 말은 덱 전체에 0 회** — 'LEO cycles' 와 'on-orbit' 만 있다. 궤도당 DoD · 방전량 · 식 길이도 없다.

---

## 2. 메타 / 동기 / 질문

| 항목 | 내용 |
|---|---|
| 무엇 | ISS Li-ion 배터리 교체 사업의 **안전 고려** 요약 — NASA GRC ISS 배터리 하위시스템 책임자의 IEEE 지부 발표 |
| 대상 | ISS 전력계 배터리 — 4 IEA × 2 전력 채널 × Ni-H₂ ORU 6 = **48** → Li-ion 1 + 어댑터 판 1 이 Ni-H₂ 2 를 대체 → Li-ion **24** (p.3 · 우리 산수 3 개/채널) |
| 출발 주장 | "ISS battery is the largest Li-Ion battery to be flown on a manned mission" (p.2) · "Safety was a prime concern for the Program and was designed in from the very beginning of the project" (p.2) |
| 결론 주장 | "No failures, minimal capacity loss" (지상 수명 시험) · "Enclosure design robust for thermal runaway" (전파 시험) (p.18) |
| 증거 종류 | 설계 요구 (p.5) · 기능 목록 (p.10 · p.14–16) · 시험 사진 · 곡선 2 개 (p.7 · p.8) · 문턱 사다리 그림 (p.12 · p.21 · p.22) · 궤도 텔레메트리 한 장면 (p.13) · 시험 현황 글머리표 (p.17 · p.18) |
| 없는 것 | 시험 방법서 · 표본 수 · 통계 · 용량 감소 수치 · 궤도당 DoD · 시험 온도 · 실측 ORU 질량 · 열관리 전력 · 질량 |
| 판 | 발표 덱 (심사 없음) · 2019 년 자료가 섞여 있다 · NASA 사업 담당자의 자기 사업 발표 |

---

## 3. 핵심 수치 총정리 ★

> 모든 행에 쪽을 단다. `figure-read ≈` = 그림에서 읽은 값 (글에 없음). **우리 산수 / 우리 환산** = 원문 값만으로 우리가 다시 계산한 것 (°F → °C · lb → kg 포함). 문헌 수치는 소환값이다 — 우리 db 값과 섞지 않는다.

### 3a. 셀 · 배터리 (ORU) 설계

| 항목 | 값 | 출처 | 비고 |
|---|---|---|---|
| 셀 | **GS Yuasa (일본) 134 A-hr** · "Li Cobalt Oxide / Carbon Graphite" · 감긴 타원형 각형 전극 · 내부 퓨즈 링크 · Al 케이스 **50 × 130 × 263 mm** · 규격 질량 **3530 g (~7.8 lb)** | p.9 · `Fig. 9` | 사진 라벨 figure-read 'GS YUASA **LSE134** 3.7V-134Ah' (확대) — **정격 3.7 V 는 라벨에만** 있다 |
| 셀 배열 | "30 134 Ah Li-Ion cells in series" · "Li-Ion (30 cells in series)" · ORU 안에 셀 '10-Pack' 3 개 | p.2 · p.20 · p.11 | '30S1P' 표기는 원문에 없다 — 셀 하나가 134 Ah 라 1P 와 같은 뜻 |
| 에너지 | "Approximately 15 KWh" | p.2 | 우리 산수: 30 × 134 Ah × 3.7 V (라벨) = 14.9 kWh |
| 옛 배터리 | "existing, aging 8 KWh Ni-H₂ batteries (two ORUs)" · Ni-H₂ 76 셀 직렬 (Battery A + B) | p.2 · p.20 | 8 kWh 가 ORU 둘의 합인지 하나의 값인지 문장이 모호하다 |
| ORU 질량 | "**Maximum** battery ORU weight ~430 lbs" (우리 환산 195.0 kg) | p.5 · `Fig. 5` | **최대 허용치 (설계 동인)** — 실측 질량은 원문에 없다 · 타당성 단계에 'ORU Max Weight Assessment' (p.6) |
| 대체 방식 | Li-ion ORU 1 + Adapter Plate ORU 1 + 데이터 링크 케이블 = Ni-H₂ ORU 2 자리 | p.3 · p.5 · p.20 | 기존 IEA 장착 · 전기 · 데이터 커넥터 · BCDU · 열제어 그대로 (p.5) |
| 수량 | 비행 24 + 예비 3 = **27 제작 · 납품** · 어댑터 판 25 (2011-12 ATP) | p.4 · p.17 | 우리 산수: 24 × ~15 kWh ≈ 360 kWh (명판 합) |
| ORU 내부 간격 | 셀 사이 ~1" · ~2" (셀 쌍 사이로 읽힌다) · 10-Pack 사이 ~3.5" | p.11 · `Fig. 11` | 우리 환산 25 · 51 · 89 mm |
| 복사열 차단판 | **12 장/ORU** · 셀 쌍마다 하나 · "Reflects 787 reach-back safety additions (lessons learned)" | p.11 | 우리 산수: 3 Pack × (5 쌍 − 1) = 12 ✓ · '787' 풀이 원문에 없음 |
| 감시 | 셀마다 **전압 2 · 온도 2** 센서 · 30 셀 전부 이중 감시 | p.14 · p.10 | — |
| 압력 방출 | ORU 압력 방출 / 화염 트랩 **2 개** (과압은 막고 불꽃은 가둔다) | p.10 · p.16 | White Sands Test Facility 시험 (p.16) |
| 분리막 · 케이스 | 전극 감김 사이 shutdown 분리막 · 셀은 case neutral · ORU 구조와 전기 절연 | p.16 | 분리막 소재 · 전해질 원문에 없음 |

### 3b. 설계 요구 · 궤도 운용

| 항목 | 값 | 출처 | 비고 |
|---|---|---|---|
| 수명 목표 | "**Ten year/60,000 cycle life target** (minimum 48 A-hr capacity at end of life)" | p.5 · `Fig. 5` | **목표**다 · 우리 산수: 48/134 = **0.36** · 60,000/10 년 = 16.4 사이클/일 |
| 보관 수명 | "Six year battery storage life requirement" | p.5 | — |
| 비작동 온도 | "Non-operating temperature range (**Launch to Activation**): **-40 to +60 °C**" | p.5 · `Fig. 5` | 범위 = 발사 → 활성화 · 노출 시간 · 시험 증거 원문에 없음 |
| 발사 | 일본 HTV · Exposed Pallet · 첫 6 개 2016-12 | p.4 · p.5 · p.17 | — |
| EOCV | **BOL 3.95 V** · 지상 명령으로 3.2–4.2 V | p.21 · p.13 | 라벨 3.7 V 와 최대 명령 4.2 V 사이 — 상한을 낮춰 쓴다는 뜻으로 읽힌다 (SOC 값 원문에 없음) |
| 셀 균형 | 매 궤도 EOCV 에서 bypass · 셀 전압 **EOCV ± 25 mVdc** · 셀이 EOCV 에 닿으면 배터리가 **최대 4 A** 흡수 | p.13 · p.21 | — |
| 충전 전류 | 가장 높은 셀 단자 전압 기준 **16 단계 표** — Point 1 EOCV + 19 mV → 55 … Point 15 EOCV + 6 mV → 4 · Point 16 'not applicable' → 1 (단위 미표기, A 로 읽힌다) | p.13 표 | 전류가 클수록 문턱이 높다 — IR 강하를 보정한 계단식 감류로 읽힌다 (우리 해석 · 원문 설명 없음) · Point 1 · 2 가 같은 +19 mV |
| 정상 운용 상자 | figure-read ≈ **3.00–4.21 V · 59–77 °F (≈ 15–25 °C)** | `Fig. 12` | 격자선 보정 화소 · 'Normal Ops' 파란 상자 |
| 궤도 셀 온도 | figure-read ≈ **17.1–22.5 °C** (곡선 전체 범위) · 같은 시각 셀 사이 차 ≈ 4–5 °C · 셀마다 주기 진동 ≈ 0.8–2 °C | `Fig. 13` 아래 | 'Typical Data for Battery Channel Operation' · **x 축 없음** (날짜 · 기간 · 배터리 미상) |
| 궤도 전압 · 전류 | figure-read: 셀 전압 정체 ≈ 3.95 V · 방전 바닥 ≈ 3.87–3.88 V · 충전 끝 넘침 ≈ 3.975 V · ORU 전류 방전 ≈ +14 → +17 A · 충전 ≈ −49 → −40 A · EOCV 유지 중 ≈ 0 A (≈ −1 A) | `Fig. 13` 위 | 2019 년 219 일 (= 2019-08-07 GMT) · 4 주기 · 부호는 우리 판독 (전압이 내려가는 구간이 +) |
| 열관리 | "Active thermal management to tight control band (cell heaters and IEA ammonia loop)" · 셀 고정 지지대가 열을 바닥판으로 보내고 부풂을 막는다 | p.14 | 원문 "sync heat" — 'sink' 의 오기로 읽힌다 · 히터 전력 · 루프 몫 원문에 없음 |

### 3c. 안전 문턱 — 전압 사다리 (p.12 · p.21) · 온도 사다리 (p.12 · p.22)

**전압** (`Fig. 21` · `Fig. 12`):

| 층 | 고전압 쪽 | 저전압 쪽 |
|---|---|---|
| 금지선 | "No Cell voltage should ever be more than 4.5 V_DC" | "No Cell voltage should ever be less than 2.0 V_DC" |
| 배터리 ORU (하드웨어 · 셀마다) | **4.45 V** → 격리 준비 (arm) 상태 → PVCA 가 CW · **4.5 V** → 셀 **영구 격리** → PVCA 가 CW | **2.1 V** → arm → CW · **2.0 V** (본문 2.00 V) → 셀 영구 격리 → CW |
| BCDU (하드웨어 · 배터리 전체) | **130 V** 차단 (원문 '4.33 cell v') | LVC **약 76 V** (우리 산수 셀 평균 2.53 V) |
| PVCA 소프트웨어 | EOCV + Level 1 → FDIR → **1 A** · EOCV + Level 2 → FDIR → off · 셀 **4.3 V** → FDIR → off · 버스 **126 V** → FDIR → off (우리 산수 셀 평균 4.20 V) · 충전 전류 ≤ 4 A | 셀 **3.0 V** → FDIR (뒤 동작 미기재) |
| 정상 | 충전 전류 프로파일 + EOCV ± 25 mV bypass · BOL EOCV 3.95 V | — |

Level 1 · Level 2 의 값은 원문에 없다. 사다리 그림은 **눈금이 없는 개념도**다 (`Fig. 21`).

**온도** (`Fig. 22` · `Fig. 12` · °C 는 우리 환산):

| 층 | 고온 쪽 | 저온 쪽 |
|---|---|---|
| 배터리 ORU | **180 °F (82.2 °C)** → arm → CW · **190 °F (87.8 °C)** → 셀 **영구 격리** → CW · 보조 제어 히터 off **86 °F (30.0 °C)** | 보조 제어 히터 on **50 °F (10.0 °C)** · **저온 격리 문턱은 없다** (`Fig. 12` 빨간 상자 바닥 = 0 °F 축) |
| PVCA 소프트웨어 | 셀 **120 °F (48.9 °C)** → FDIR · 셀 **140 °F (60.0 °C)** → FDIR → off · BIU **140 °F** → FDIR → off | 셀 **55 °F (12.8 °C)** → FDIR · 셀 **45 °F (7.2 °C)** → FDIR → off · 그 아래 'Unusable Region' |
| 정상 | "PVCA controls heaters and FCV via thermal setpoints" (설정점 값 원문에 없음) | 〃 |
| 참고 | "Notes: JSC characterization testing indicates thermal runaway @ ~ 290 - 300 F" (**143–149 °C**) — 시험 방법 · 셀 상태 원문에 없음 | — |

우리 산수: 셀 격리 190 °F 와 열폭주 290–300 °F 사이 여유 ≈ **55–61 °C** · 'Normal Ops' 상자 (≈ 15–25 °C) 는 궤도 대표 그림 (≈ 17.1–22.5 °C) 을 감싼다.

### 3d. 궤도 실적 · 지상 시험

| 항목 | 값 | 출처 | 비고 |
|---|---|---|---|
| 첫 발사 · 시동 | 2016-12 HTV 로 6 개 · **2017-01** 설치 · 시동 | p.4 · p.17 | — |
| 교체 | Ni-H₂ 48 → Li-ion 24 | p.17 | 끝난 날짜 원문에 없음 |
| 고장 | **1 건** — 2019-03 설치 중 주 퓨즈 작동 · 원인 = BCDU 고장 · 배터리와 BCDU 교체 후 정상 | p.17 | 원문은 원인을 BCDU 고장으로 적는다 (셀 결함 서술 없음) |
| 궤도 사이클 | "**Approx. 16,000 cycles on 1A/3A batteries as of Oct. 9, 2019**" | p.13 · `Fig. 13` | 우리 산수: 2017-01 → 2019-10-09 ≈ 2.7 년 → **≈ 16 사이클/일** (시동일 미상 · 2017-01 안 어느 날이든 15.8–16.3) |
| 지상 모듈 | "1- **10s 51 Ah module** on cycle life test, completed **45,900 LEO cycles (~8 years)** prior to termination" | p.18 | ⚠ 51 Ah = **비행 셀 (134 Ah) 과 다른 셀** · 종료 이유 원문에 없음 · 우리 산수 15.7 사이클/일 |
| 지상 셀 | "2 cells from each flight lot on cycle life test, **46,200 LEO cycles to date**" | p.18 | 진행 중 · 'to date' 날짜 없음 · 로트 수 원문에 없음 |
| QM 배터리 | 장기 충전 유지 **44 주** → 정상 **537** + 비정상 **1,530** LEO 사이클 (**4.5 개월**) | p.18 | 우리 산수 2,067 사이클 / ≈137 일 = 15.1 사이클/일 |
| 결과 서술 | "**No failures, minimal capacity loss**" | p.18 | 용량 감소 수치 · 시험 온도 · DoD 원문에 없음 |
| 전파 시험 | 비행형 배터리 (**살아 있는 셀 6 + 질량 · 열 모의 셀 24**) · "**No propagation, no flames escaped from battery enclosure**" | p.18 | 촉발 방법 · 위치 · 횟수 · 온도 기록 원문에 없음 |
| 남용 시험 | 두 공급사 셀 · 외부 단락 · 가열 벤트 · 과충전 · 과방전 · 벤트 압력 · 파열 압력 — **pass/fail 없이 파국까지** | p.7 · `Fig. 7` | 곡선 둘 figure-read (§5.4) |
| MMOD | **10 mm 2017-T4 Al 구 @ 6.86 km/s** 과관통 시험 · 탄도 한계 시험 · 과충전 봉쇄 시험 · "Existing Ni-H₂ does not have MMOD … protection" | p.8 · `Fig. 8` | 탄도 한계값 원문에 없음 |

### 3e. 원문에 **수치가 없는** 것 — 우리 트랙에서 제일 중요한 칸

- **궤도당 DoD · 방전 Ah · 식 길이 · 궤도 주기** — 'eclipse' 0 회. `Fig. 13` 의 방전 전류 (≈ +14 → +17 A) 로 어림하려면 시간축이 있어야 하는데 x 축이 범주형 시각 라벨이라 읽지 않았다 (§5.7).
- **실측 ORU 질량 · ORU 비에너지** — '최대 ~430 lb' 만 있다.
- **용량 감소율 · 저항 증가 · 수명 예측** — 'minimal capacity loss' 한 줄.
- **시험 온도** (지상 사이클 · 남용 · 전파) — 0.
- **장기 궤도 셀 온도 범위** — 대표 그림 한 장뿐 (날짜 · 기간 · 배터리 미상).
- **PVCA 열 설정점 · Level 1 · 2 전압 값 · 히터 전력 · 암모니아 루프 몫**.
- **비작동 −40 ~ +60 °C 의 노출 시간 · 시험 증거 · 회복 성능**.
- 전해질 · 분리막 소재 · 셀 내부저항.
- 방사선 · 진공 · 외부 환경 온도 — 0 회.

### 3f. 우리 산수 — 원문 값만으로 · **원문에 없는 수치** (인용할 때 '우리 계산' 으로 밝힌다)

| 양 | 값 | 식 | 쓰는 법 |
|---|---|---|---|
| ORU 비에너지 **하한** | **76–77 Wh/kg** | 15 kWh (p.2 'Approximately') 또는 14.9 kWh (라벨 3.7 V) ÷ 195.0 kg (430 lb **최대**, p.5) | 최대 질량 기준이라 **하한** · BOL 명판 에너지 · 기획 V03 의 '~77 Wh/kg' 과 같은 산수 |
| 셀 비에너지 (명판) | ≈ 140 Wh/kg | 3.7 V × 134 Ah ÷ 3.530 kg | 라벨 전압 × 정격 용량 |
| 셀 부피 에너지 (명판) | ≈ 290 Wh/L | 496 Wh ÷ 1.71 L (50 × 130 × 263 mm 외형) | 외형 부피 |
| 셀 질량 몫 | **≥ 54 %** · 셀 밖 질량 ≤ 89 kg | 30 × 3.530 kg = 105.9 kg ÷ 195.0 kg | ORU 가 최대보다 가벼우면 몫이 더 크다 |
| 수명 말 바닥 | **0.36** | 48 Ah ÷ 134 Ah | '얼마나 떨어져도 되나' (요구 바닥) — 예상 열화가 아니다 (§8-④) |
| 사이클 속도 | 목표 16.4 · 궤도 실적 ≈ 16 · 지상 15.7 · 15.1 사이클/일 | 60,000/3,652 일 · 16,000/≈1,000 일 · 45,900/(8 × 365) · 2,067/137 일 | 'LEO cycle' = 궤도 1 회로 읽는 근거 (원문은 정의를 안 준다) |
| 열 여유 | ≈ 55–61 °C | 143–149 °C − 87.8 °C | 문턱 간격 · 열폭주 값의 시험 방법 미상 |
| 셀 평균 전압 환산 | 4.33 (원문) · 4.20 · 2.53 V | 130 · 126 · 76 V ÷ 30 | 셀 평균 — 개별 셀 문턱 (4.5 · 2.0 V) 과 다른 양 |

---

## 4. 계산 · 시험 방법 ★ (DFT 0 — 템플릿의 DFT 칸은 전부 n/a)

- code · functional · pseudo · k-points · ecut · supercell · DFT+U · AIMD · MLIP · 무질서 처리: **전부 n/a** (원자 단위 계산 0).

### 4a. 안전 설계 체계 (p.2 · p.10 · p.14–16)
- **세 갈래 (three-pronged)**: ① Cell Production Processes and Screening Controls (고장 발생 · 확률 감소) ② Internal Battery ORU Controls — 2-fault tolerance **또는** DFMR ③ External System Safety Controls — 2-fault tolerance (p.2).
- **2-고장 허용이 걸린 곳**: "Two independent controls vs. thermal runaway (two fault tolerant)" (p.10) · "Over Charge / Over Discharge and Temperature Controls — 2 fault tolerant safety controls (at battery and system level)" (p.14).
- **DFMR 로 간 곳**: "Cell Internal short circuits - 2-fault tolerance cannot be achieved, therefore DFMR utilized" (p.15) — DFMR 의 내용 = 생산 · 선별 관리 (p.15) + 셀 · ORU 물리 설계 (관통 방지 · 화염 봉쇄 · MMOD · 방향 벤트 · 압력 방출 · 셀 쌍 분리 · 셀 퓨즈 · shutdown 분리막 · 케이스 중성 · 절연) (p.16).

### 4b. 셀 남용 시험 (p.7)
- 두 공급사 셀 · 외부 단락 · 가열 벤트 · 과충전 · 과방전 · 벤트 압력 · 파열 압력 · **pass/fail 기준 없이 일부러 파국까지** · 결과는 ORU 설계와 운용 금지 · 보호 조건에 썼다.
- 원문에 없는 것: 셀 수 · SOC · 전류 · 측정 위치 · 판정.

### 4c. MMOD 차폐 시험 (p.8 · p.16)
- 시험 구성 · 탄도 한계 시험 · 과관통 (10 mm 2017-T4 Al 구 @ 6.86 km/s) · 과충전 봉쇄 시험 — 사진만. MMOD 차폐는 ORU 함에 들어가 셀 관통을 막고 화염 · 에너지 흡수도 겸한다 · White Sands Test Facility 시험 (p.16).

### 4d. 생산 · 선별 관리 (p.15)
- 공정 · 문서 형상관리 · NASA · Boeing · PWR 팀 검토 승인 · 원자재 **100 % 선별 · 화학 분석** (공급사 성적서와 독립) · 생산 준비 검토 · **일본 생산라인 연례 감사** (Safety Risk Mitigation Tasks Audits 를 본뜸).
- 셀 **100 % 인수 시험** + ISS 전용 선별: X-선 검사 · OCV 대 (stand) · soft short 회복 시험 · AC 임피던스 · **50 % SOC 에서 DC 저항** · 용량 · 정상 · 비정상 충방전 · 누설 검사 · ORU 단위 workmanship 진동 (SSP 41172).
- **로트마다 무작위 1 % (최소 1 셀)** — **100 % DOD 100 사이클** → 용량 시험 → DPA.
- 배터리 인수 시험 중 **14 일 충전 유지 시험** · 지상 보관 중 주기적 상태 점검 · 충전 유지.

### 4e. 수명 · 전파 시험 (p.18)
- LEO 사이클 수명: 10s 51 Ah 모듈 1 · 비행 로트 셀 2 개씩 · QM 배터리 1 (44 주 충전 유지 → 정상 537 + 비정상 1,530) — **사이클 정의 · DoD · 온도 원문에 없음**.
- 열폭주 전파: 비행형 배터리에 살아 있는 셀 6 + 모의 셀 24 — **촉발 방법 원문에 없음**.

### 4f. 궤도 운용 (p.13 · p.21 · p.22)
- 셀 전압 기반 충전 전류 프로파일 · 매 궤도 EOCV 균형 · EOCV 지상 명령 가능 · PVCA 소프트웨어 FDIR · BCDU 하드웨어 차단 · ORU 하드웨어 셀 격리 · 히터 + FCV 열 설정점 제어.

### 4g. Post-processing ★
- **무엇**: DFT 후처리 (NEB · Bader · COHP · DOS · ESW …) **0**. 원문의 수치화는 설계 요구 · 문턱 표 · 텔레메트리 그래프 · 시험 사진 · 곡선이다.
- **도구**: 원문에 없음. 텔레메트리 그래프는 시각 문자열을 범주축으로 쓴 스프레드시트형 꺾은선 차트로 보인다 (우리 추론).
- **우리 판독 방식**: `Fig. 12` · `Fig. 13` 은 격자선 행 · 열을 화소로 찾아 눈금을 보정하고 선 중심을 읽었다 (PyMuPDF 200–220 dpi 렌더 + PIL 화소 탐색 · 스크래치 스크립트 · 저장소에 남기지 않음). `Fig. 12` 빨간 상자 (2.00 · 4.50 V · 189.9 °F) 가 본문 문턱과 맞아 보정을 검산했다.

---

## 5. 결과 — 슬라이드별 상세 (그림 실독 포함)

### 5.1 동기 · 배치 — `Fig. 2` · `Fig. 3`
- `Fig. 2` (실독): 'ISS battery is the largest Li-Ion battery to be flown on a manned mission' · 30 × 134 Ah 직렬 · 약 15 kWh · 노후 8 kWh Ni-H₂ (ORU 둘) 직접 대체 · 세 갈래 안전 접근. 오른쪽 ISS 사진은 장식이다.
- `Fig. 3` (실독): 배터리는 IEA 4 개에 있고 IEA 마다 전력 채널 2 개 · 채널마다 Ni-H₂ ORU 6 개 = 48 · Li-ion 1 + 어댑터 판 1 이 Ni-H₂ 2 를 대체 → Li-ion 24. 사진 라벨: Solar Array Wings · Alpha Joint · Beta Joints · **S4 IEA · S6 IEA** · S6 IEA 의 'NiH₂ Battery ORUs' 6 칸.

### 5.2 개발 연표 · 셀 선정 — `Fig. 4` · `Fig. 6` · `Fig. 9`
- `Fig. 4` (실독): 2009–2010 예비 위험 · 타당성 연구 (셀 설계 · 공급사 6 종 시험 · 분석) → **2011-12 ATP** (Li-ion ORU 27 · 어댑터 판 ORU 25) → 2012-01~06 셀 안전 시험 · 셀 인증 → **2012-07 최종 셀 선정** → 2012-12 PDR → 2013-11 CDR → 2016-12 HTV Exposed Pallet 로 6 개 → **2017-01 설치 · 시동**. 사진은 캡션 없는 EVA 장면.
- `Fig. 6` (실독 · 흐름도): NASA Safety Risk Mitigation Activity (2009-01 ~ 2010-09) → **6 cell designs** → NASA Risk Mitigation Safety Report (2010-11) → **4 cell designs** → (합류) → Cell Selection NAR (2010-09) → **2 cell designs** → Battery ORU Specification and SOW Development (2010-09 시작). 합류에 들어가는 보고서: System Level Thermal · Battery Mounting/MOD Kit Feasibility (**ORU Max Weight Assessment 포함**) · MMOD Protection · Battery Cell & ORU Packaging · Electronics Package and Charge Control · NASA Production Line Audits · NASA Down Select to 4 cell candidates (2010-04) · Sparing Analysis. ⚠ 2010-11 보고서가 2010-09 NAR 로 들어가는 화살표 — 날짜 순서가 거꾸로다 (§10-⑩).
- `Fig. 9` (실독 + 라벨 확대): 두 설계를 인증까지 끌고 가서 EM 제작 전 (2012-07) 최종 선정 · 선정 입력 8 가지 (Cell Qualification · Cell Safety Testing · Final Cell Selection Criteria · MMOD Test Results · Life Test Data · Production Line Audit Results · Manufacturer Performance · Material Obsolescence & Availability Study) → **GS Yuasa 134 Ah** · LCO / 흑연 · 감긴 타원형 각형 · 내부 퓨즈 링크 · Al 케이스 50 × 130 × 263 mm · 3530 g. 셀 사진 라벨 figure-read 'GS YUASA LSE134 3.7V-134Ah'.

### 5.3 설계 동인 — `Fig. 5` ★ (V03 의 핵심 쪽)
- 실독 · 글 그대로: Li-ion ORU 1 이 Ni-H₂ ORU 2 를 대체 · 일본 HTV 발사 · **6 년 보관 수명 요구** · **10 년 / 60,000 사이클 수명 목표 (수명 말 최소 48 Ah)** · ORU 에 셀 균형 회로 · 조정 가능한 EOCV · **최대 ORU 무게 ~430 lbs** · **비작동 온도 (발사 → 활성화) −40 ~ +60 °C** · 기존 IEA 인터페이스 · 하드웨어 변경 없음 (장착 · 부착 · 전기 · 데이터 커넥터 · 충방전 장치 · 열제어 그대로).
- 그림: Li-ion Battery ORU (흰 함) · Adapter Plate ORU · Data Link Cable · Ni-H₂ Battery (Stowed & Inactive) 의 CAD 그림.
- 🔑 우리 읽기: '기존 인터페이스 변경 없음' 이 전압 창을 묶는다 — 30 직렬 × 3.0–4.2 V = 90–126 V (우리 산수) 가 BCDU 문턱 (LVC 약 76 V · 버스 126 V · 차단 130 V, p.21) 안에 든다. **30 직렬을 고른 이유는 원문에 없다** (우리 해석).

### 5.4 셀 남용 시험 — `Fig. 7` ★
- 글: 두 공급사 셀 · 시험 6 종 · pass/fail 없이 파국까지 · 결과를 ORU 설계와 운용 보호에 반영.
- **삽입 그래프 1 — "GS Yuasa Qual Cell (072) High Rate Overcharge"** (확대 실독): y Temperature (F) 100–400 · x Time (hours) 0–12. 온도 figure-read ≈ 83 °F 에서 시작해 ≈ 8 h 까지 ≈ 105 °F 로 천천히 오르다가 **≈ 8.2 h 에 ≈ 370 °F (우리 환산 ≈ 188 °C) 로 치솟고** ≈ 11.8 h 까지 ≈ 90 °F 로 식는다.
- **삽입 그래프 2 — "Quallion Qual Cell (SN327) 4.5mOhm Short Circuit"** (확대 실독): y Temperature (F) 200–1000 · x Time (seconds) 0–12×10³. figure-read ≈ 80 °F 로 평평하다가 **≈ 2.0×10³ s 에 ≈ 1,000 °F (≈ 540 °C) 로 치솟고** ≈ 13×10³ s 까지 ≈ 90 °F 로 식는다. 단락 시작이 t = 0 인지 원문에 없다.
- 🔑 **공급사 이름은 글에 없고 그래프 제목에만 있다** (GS Yuasa · Quallion — 'Quallion' 은 텍스트 층 0 회). p.9 의 '인증까지 간 두 설계' 와 같은 두 곳으로 읽힌다 (우리 추론). 두 곡선은 **다른 시험** (과충전 대 외부 단락) 이라 공급사 비교로 읽지 않는다.

### 5.5 MMOD 차폐 시험 — `Fig. 8`
- 실독: MMOD 시험 구성 사진 · 탄도 한계 시험 사진 (자 눈금) · 과관통 시험 (10 mm 2017-T4 Al 구 @ 6.86 km/s — 섬광 사진 'T+0.093 ms' · 구멍 난 판 · 부서진 셀 사진) · 과충전 봉쇄 시험 사진 (사진 속 시각 표기 2012-11-06 · 타 버린 함 · 판) · MMOD Shield CAD (ORU 덮개판).
- "Note: Existing Ni-H₂ does not have MMOD (Micro-Meteoroid Orbital Debris) protection" — Li-ion ORU 에서 새로 넣은 기능.
- **수치 결과 (탄도 한계 · 관통 깊이 · 셀 상태) 는 원문에 없다** — 사진뿐이다.

### 5.6 전지 수준 안전 기능 — `Fig. 10` · `Fig. 11` · `Fig. 12` ★
- `Fig. 10` (실독 · 글): 열폭주에 대한 독립 제어 둘 (two fault tolerant) · 30 셀 전부 전압 · 온도 이중 감시 · 셀 단위 회로 보호 / 고장 격리 (고 · 저전압 · 고온) · 셀 쌍 · 10-Pack 물리 분리 (셀 쌍 사이 복사열 차단판) · 벤트 방향 제어 (냉각판 · 이웃 셀 · IEA 하드웨어 보호) · ORU 압력 방출 / 화염 트랩 2 개 · ORU 안 MMOD 차폐 · 지상 · EVA 취급 중 출력 커넥터 전원을 끊는 dead face 장치 · **ORU 밖으로 고장이 번지지 않음 — 해석과 시험**.
- `Fig. 11` (실독): ORU 사진 → 내부 CAD → 셀 · 차단판 분해도 · "ORU Layout – three Cell '10-Packs' and 12 Radiant Barriers" · 위에서 본 ORU 내부 사진에 차단판 둘을 빨간 상자로 표시 · 간격 ~1" (셀 사이) · ~2" · ~3.5" (10-Pack 사이) · 차단판 12 장/ORU · 셀 쌍마다 하나 · **'Reflects 787 reach-back safety additions (lessons learned)'** — CDR (2013-11) 이전 설계에 다른 사고의 교훈을 되먹였다는 뜻으로 읽힌다 ('787' 풀이 원문에 없음).
- `Fig. 12` (실독 + 화소 판독): 영구 셀 격리 문턱 셋 — 고전압 **4.5 V** · 저전압 **2.00 V** · 고온 **190 °F** (텍스트 층에서는 '1900 F' 로 나온다 — 위첨자 0 이 도 기호다). 그래프 (x 셀 전압 1.5–5 V · y 셀 온도 0–200 °F · 래스터): 빨간 'Isolation Fire' 상자 figure-read 2.00–4.50 V × 0–189.9 °F · 파란 **'Normal Ops' 상자 figure-read 3.00–4.21 V × 59–77 °F (≈ 15–25 °C)**. 빨간 상자의 바닥이 0 °F 축이다 — **저온 격리 문턱은 없다** (저온은 PVCA 가 45 °F 에서 끈다 · `Fig. 22`).

### 5.7 충전 제어 · 궤도 텔레메트리 — `Fig. 13` ★★ (V03 의 +17 ~ +22 °C 가 여기서 나온다)
- 글: 충전 전류 프로파일은 셀 전압 기반 · 매 궤도 EOCV 에서 셀 bypass / 균형 · EOCV 지상 명령 가능 · **"Approx. 16,000 cycles on 1A/3A batteries as of Oct. 9, 2019"** (노란 상자 · 위 그래프 위에 겹쳐 있다).
- **왼쪽 표 'Charge Current Profile'** (벡터 표 · 텍스트로 읽힘): Point 1 · 2 EOCV + 19 mV → 55 · 49 / Point 3 +18 → 44 / 4 +17 → 39 / 5 +16 → 36 / 6 +15 → 33 / 7 +14 → 30 / 8 +13 → 26 / 9 +12 → 22 / 10 +11 → 19 / 11 +10 → 16 / 12 +9 → 13 / 13 +8 → 10 / 14 +7 → 7 / 15 +6 → 4 / 16 not applicable → 1. 열 이름은 'Highest of the Cell Terminal Voltages' · 'Charge Current' (단위 미표기).
- **위 그래프 'Nominal On-orbit Current and Cell Voltages'** (래스터 · 220 dpi 확대 · 격자선 보정): 왼쪽 축 Voltage (Volts) 3.85–4.1 · 오른쪽 축 Current (Amperes) −200 ~ +50 · 셀별 전압 곡선 다발 (개수는 세지 않았다) · ORU 전류 1 개 · 4 주기. figure-read: 셀 전압 정체 **≈ 3.95 V** (= BOL EOCV 3.95 V, p.21) → 방전 중 선형에 가깝게 내려가 바닥 **≈ 3.87–3.88 V** (가장 낮은 셀) → 충전 시작에 급히 올라 **≈ 3.975 V** 넘침 → 3.95 V 로 복귀. ORU 전류: 정체 중 **≈ 0 A** (≈ −1 A) · 방전 **≈ +14 → +17 A** (방전 중 서서히 증가) · 충전 **≈ −49 A 로 시작해 ≈ −40 A**. 부호 설명은 원문에 없다 — 전압이 내려가는 구간이 + 라 이 그림에서는 **+ = 방전** (우리 판독).
  - x 축은 'Time (GMT)' · 시각 문자열 '2019_219:02:00:54.705' … '2019_219:02:49:24.705' (뒤 라벨은 노란 상자에 가려짐) — **2019 년 219 일 = 2019-08-07** (우리 환산). 라벨 간격 (≈ 7 분) 을 그대로 믿으면 방전 구간이 ≈ 53 분 · 한 주기가 ≈ 139 분이 되어 ISS 궤도 주기 (원문 밖 일반 지식 · ≈ 92 분) 와 안 맞는다 → **범주형 시각축으로 보고 시간을 읽지 않았다** (그래서 궤도당 방전 Ah · DoD 도 안 냈다).
- **아래 그래프 'Nominal On-orbit Cell Temperatures'** (래스터 · 확대 · 격자선 보정): y Temperature (Degrees Celsius) **17–22.5** (0.5 °C 격자) · 곡선 수십 개 (센서별로 보인다 · 개수는 세지 않았다) · 봉우리 ≈ 12–13 개 — 위 그래프 (4 주기) 와 **다른 시간창**으로 보인다 · **x 축 라벨이 아예 없다**. 곡선 전체 figure-read **≈ 17.1–22.5 °C** (가장 낮은 노란 곡선 ≈ 17.1–18.0 · 가장 높은 갈색 곡선 ≈ 20.5–22.5) · 같은 시각 셀 사이 차 ≈ 4–5 °C · 셀마다 한 주기 진동 ≈ 0.8–2 °C. 맨 위 봉우리가 22.5 눈금에 닿는다 — 잘렸는지는 판별 못 한다.
- 두 그래프 아래 띠: **"Typical Data for Battery Channel Operation"** — 어느 채널 · 배터리 · 날짜의 '대표' 인지 원문에 없다.
- 🔑 **기획 V03 의 '+17 ~ +22 °C 궤도 텔레메트리' 는 이 아래 그래프의 범위다** — 글로 쓴 문장은 없고 (축 눈금 숫자 17 · 18 · … 22 만 텍스트 층에 있다), 날짜 · 기간 · 배터리를 모르는 '대표 그림' 한 장이다. 그리고 이것은 **능동 열제어 아래의 셀 온도**다 (외부 환경 온도가 아니다 · 원칙 2).

### 5.8 세부 안전 기능 (고장 위험 완화) — `Fig. 14` · `Fig. 15` · `Fig. 16` (그림 안 봄 · PDF 텍스트)
- `Fig. 14` — **셀 단자 · 버스바**: 규정 토크 · 에폭시 고정 (풀림 방지) · 컨포멀 코팅 (접촉 부식 감소) · 유연 (편조선) 버스바 (기계 · 열 응력 감소). **셀 외부 단락 · 열관리**: 셀 내부 절연 (전극 조립체 폴리이미드 감싸기) · 외부 절연 이중 (폴리이미드 + "Chomeric Mil-I-49456A, Type III, Grade 3") · 셀 머리 컨포멀 코팅 2 회 · 셀 고정 지지대 (열을 바닥판으로 · 부풂 방지) · **좁은 제어 띠의 능동 열관리 (셀 히터 + IEA 암모니아 루프)** · 셀 간격으로 셀 쌍 사이 열 교류 감소 · 셀 충전 전압 기반 충전 전류 제어. **과충전 · 과방전 · 온도 제어**: 전지 · 시스템 수준 2-고장 허용 안전 제어 · 셀 손상 · 열폭주 문턱 전에 개별 셀 격리 · 셀마다 전압 2 · 온도 2 센서.
- `Fig. 15` — 🔴 **"Cell Internal short circuits - 2-fault tolerance cannot be achieved, therefore DFMR utilized"**. 그 아래 DFMR 의 생산 · 선별 쪽 (§4d 전부).
- `Fig. 16` — 셀 내부 단락 (계속) · **셀 · ORU 물리 설계**: 셀 관통 방지 · 벤트 화염 봉쇄 · ORU 함의 MMOD 차폐 (셀 파손 방지 · 화염 / 에너지 흡수 겸용 · White Sands 시험) · 파열 전 벤트 + 바닥판 · 이웃 셀 반대쪽 방향 벤트 · 로트마다 머리 / 벤트 시험 · ORU 압력 방출 / 화염 트랩 (White Sands 시험) · 셀 쌍 물리 분리 · 셀 개별 퓨즈 (내부 퓨즈 링크) · shutdown 분리막 · 케이스 중성 + ORU 구조와 절연.
- 🔑 **이 세 장이 V03 '2-고장 허용' 의 경계를 정한다**: 전기 · 열 남용 (과충전 · 과방전 · 과열) 은 2-고장 허용, **셀 내부 단락은 DFMR** (생산 관리 + 봉쇄 설계).

### 5.9 비행 배터리 현황 — `Fig. 17`
- 실독: 첫 6 개 2016-12 HTV 발사 · 2017-01 설치 · 시동 · Ni-H₂ 48 → Li-ion 24 교체 · 27 개 제작 · 납품 (예비 3) · **고장 1 건** (2019-03 설치 중 주 퓨즈 작동 · 원인 BCDU 고장 · 배터리 · BCDU 교체 후 정상).
- 사진 두 장: HTV 가 로봇팔에 잡히는 장면 · EVA 장면 — 캡션 **'HTV2 March 10, 2011'** · 텍스트 층에는 'Exposed Pallet Berthing' 이 있지만 렌더에서는 안 보인다. Li-ion 운송편 (2016-12) 이 아닌 **옛 사진**이다 (§10-⑪).

### 5.10 지상 시험 현황 — `Fig. 18` ★
- 실독 · 글 그대로: 10s 51 Ah 모듈 1 개 45,900 LEO 사이클 (~8 년) 후 종료 · 비행 로트마다 셀 2 개 46,200 LEO 사이클 (진행 중) · QM 배터리 44 주 충전 유지 → 정상 537 + 비정상 1,530 LEO 사이클 (4.5 개월) · 파란 상자 **"No failures, minimal capacity loss"** · 열폭주 전파 시험 (비행형 배터리 · 살아 있는 셀 6 + 질량 · 열 모의 셀 24) · 무전파 · 함 밖 불꽃 없음 · 파란 상자 **"Enclosure design robust for thermal runaway"**.
- ⚠ **45,900 사이클은 51 Ah 셀 모듈**이다 — 비행 셀 (134 Ah) 의 지상 사이클은 46,200 (로트당 셀 2 개 · 진행 중). 덱은 두 셀의 관계 (같은 설계 계열인지) 를 설명하지 않는다.

### 5.11 Backup — 구조 · 과충전 · 과열 사다리 — `Fig. 20` · `Fig. 21` · `Fig. 22` ★
- `Fig. 19` 은 간지 'Backup' (안 봄 · 글뿐).
- `Fig. 20` (실독 · 블록도): 왼쪽 **Ni-H₂ (76 셀 직렬)** — BCDU (기존) ↔ Battery A (BSCCM + Ni-H₂ 셀) 와 Battery B (BSCCM + Ni-H₂ 셀) 가 주 전력 경로에 **직렬** · 명령 · 자료선 각각. 오른쪽 **Li-ion (30 셀 직렬)** — BCDU (기존) ↔ 새 Battery (BIU + Li-ion 셀) · 주 전력 경로는 Li-ion 셀 → **어댑터 판을 지나** BCDU 로 · 명령 · 자료는 BIU 와 어댑터 판 + 데이터 케이블로. 약어: BCDU = Battery Charge / Discharge Unit · BIU = Battery Interface Unit · BSCCM = Battery Signal Conditioning and Control Module (원문 풀이).
- `Fig. 21` (실독 · 개념도): 세 주체 (Battery ORU · BCDU · PVCA Software) 의 **과충전 · 과방전 사다리** — §3c 전압 표 그대로. 작은 삽입 'GS YUASA Nominal Charge Profile' (x Charge Current 55 · 55 · 40 · 30 · 20 · 10 · 1 · y Cell Voltage 0–5) 은 눈금이 거칠어 값을 읽을 수 없다. 'PVCA controls charge current via profile'. 사다리는 **눈금 없는 그림**이다.
- `Fig. 22` (실독 · 개념도): **과열 · 저온 사다리** (°F) — §3c 온도 표 그대로 · 가운데 막대가 위 빨강 (Unusable · Over temperature · Heaters off) 에서 아래 분홍 (Heaters on · Under temperature · Unusable) 으로 · 'PVCA controls heaters and FCV via thermal setpoints' · 왼쪽 아래 "Notes: JSC characterization testing indicates thermal runaway @ ~ 290 - 300 F".
- 🔑 겹친 보호의 짜임 (우리 정리 · 원문은 '두 독립 제어' 가 어느 둘인지 짝지어 주지 않는다): **정상 제어** (충전 프로파일 · EOCV bypass · 히터 설정점) → **PVCA 소프트웨어 FDIR** (1 A · off) → **BCDU 하드웨어 차단** (130 V · LVC) → **ORU 하드웨어 셀 영구 격리** (4.5 V · 2.0 V · 190 °F) + 보조 히터 제어 (50 / 86 °F).

---

## 6. 논증 흐름 종합 — 어디가 두껍고 어디가 비었나

```
[두꺼움] 설계 요구 (p.5) · 안전 기능 목록 (p.10 · p.14–16) · 문턱 값 (p.12 · p.21 · p.22)
            → 'ISS Li-ion 이 무엇을 · 어디서 끊는가' 는 덱 하나로 다 나온다
[중간]   시험 — 종류는 많다 (남용 6 · MMOD 3 · 수명 3 · 전파 1)
            → 결과는 사진 · 곡선 2 개 · 한 줄 서술 ('No failures, minimal capacity loss' · 'No propagation')
[얇음]   궤도 실적 — 사이클 수 1 개 (2019-10-09) + 텔레메트리 한 장면 (온도 그림 x 축 없음)
[없음]   열화 수치 · DoD · 시험 온도 · 실측 질량 · 열관리 비용 · 통계 · 방사선 · 일식
```

- 안전 주장 'Non-propagation of failures beyond Battery ORU – analysis and test' (p.10) 의 **해석은 한 줄도 안 보여 준다** · 시험은 살아 있는 셀 6 개 한 건이다.
- 우리 트랙에 걸리는 셋 — **사이클 실적 (B) · 셀 온도 (원칙 2) · 열관리 비용 (H6)** — 중 앞 둘은 [얇음], 셋째는 [없음] 칸에 있다.

---

## 우주 임무 관점

> 정의는 기획 원문 `kb/projects/space_battery/v3_1_final/knowledge/` — 가설 `00_RESEARCH_CHARTER.md` §3 · 시나리오 `02_MISSION_SYSTEM_MODEL.md` §1 · 계산 게이트 `03_DOE_AND_COMPUTE_GATES.md` §3. 기획 원문은 고치지 않았다.
> 판정은 **이 PDF (발표 22 장) 를 직접 본 것만** 쓴다. 기획 주장의 상태 (PARTIALLY VERIFIED 등) 는 기획이 매긴 것이고 우리 판정이 아니다.
> 읽기 목록 주석 값: `scenario=B · hyp= · claim=V03` (목록 그대로 · hyp 비어 있음 · 이견은 (e)).

### (a) 어디에 걸리나 — 시나리오 · 가설 · 계산 게이트

| 축 | 기획 정의 (요약) | 원문으로 본 연결 | 우리 판단 |
|---|---|---|---|
| **시나리오 B** | 주기적 일식 LEO DC (30–36 분 식 · ~29k cyc/5yr) · 식 중 연산 유지 또는 스로틀링 · '30k 부분 DoD 수명' 을 채울 때만 순이득 | ISS = 사람이 타는 LEO 정거장의 실제 사이클 배터리 — **10 년 / 60,000 목표** (우리 산수 16.4 사이클/일 = 궤도마다 1 회) · 궤도 실적 ≈ 16,000 (2019-10) · 매 궤도 EOCV 균형 · 대표 그림의 주기 충방전 · 온도 진동 (p.5 · p.13 · p.18) | **heritage 근거로 걸린다** — 단 'eclipse' 는 덱에 0 회 · 식 길이 · 궤도당 DoD · 방전량 원문에 없음. 기획의 '~29k cyc/5yr' 는 **기획 수치**다 (이 덱의 목표 속도 6,000 사이클/년과 같은 규모라는 것만 우리 산수로 확인) |
| 시나리오 C (목록 밖) | 장기 정지 · safe mode · 열제어 상실 | 저온 쪽 PVCA FDIR 55 °F · off **45 °F** (우리 환산 12.8 · 7.2 °C) · 그 아래 'Unusable Region' (p.22) — **열제어를 잃고 식으면 LIB 를 끈다** | 이견 (e) — 대조군 근거로 걸 만하다 |
| H1 (목록 밖) | 무기 ASSB 는 저온 비작동 방치 후 회복할 수 있다 | **LCO/흑연 LIB 도 비작동 −40 °C 를 요구 범위로 갖는다** (발사 → 활성화, p.5) · 그 시험 증거 · 노출 시간 · 회복 성능은 원문에 없음 | 이견 (e) — H1 의 LIB 대조군 기준선 (요구 범위로만) |
| H6 (목록 밖) | 넓은 온도창 → 열관리 질량 · 에너지 순절감 | LIB 는 **셀 히터 + IEA 암모니아 루프로 '좁은 제어 띠'** (p.14) · 보조 히터 50 / 86 °F (p.22) · 정상 운용 상자 ≈ 15–25 °C (`Fig. 12`) — H6 가 줄이려는 항이 실제 비행 설계에 있다는 근거. **히터 전력 · 질량 · 루프 몫은 0** | 이견 (e) — **전제만 지지 · 수치 없음** |
| K0 (DFT 기준) | LPSCl 구조 · E_hull · NEB · C_ij · 계면 반응 · '0 K 반응에너지 ≠ ARC T_onset' | 소재 · 계면 정보 0 · LIB 열폭주 ~290–300 °F (JSC) 는 0 K 반응에너지와 다른 양 (기획 K0 주의와 같은 말) | 넣을 입력 없음 |
| K1–K2 (MLIP) | 온도 의존 α(T) · C_ij(T) · D_Li(T) · 저온 희소 호핑 | 운용 셀 온도 창 (보조 히터 10–30 °C · off 7.2 / 60 °C · 대표 그림 ≈ 17–22.5 °C) — **저온 외삽이 내려가야 할 자리**만 알려 준다 | 입력 아님 · 온도 창만 |
| K3 (DEM/FEM) | 비등온 접촉 손실 · 지그 P(T) | 셀 고정 지지대가 부풂을 막고 열을 바닥판으로 보낸다 (p.14) — 압력 · 하중 · 지그 강성 값 0 | 넣을 경계조건 없음 |
| K5 (PKA 방사선) | 장기 별도 | 방사선 0 회 · MMOD 는 방사선이 아니다 | 해당 없음 |

### (b) 기획 주장 등록부 V03 행 — 기획이 이 자료로 주장한 것 (`05_CLAIM_REGISTER.csv` 4 행, 원문 그대로)

| 칸 | 기획이 적은 것 |
|---|---|
| topic | NASA ISS LIB 설계·비작동 온도·안전 |
| existing_claim | "30S1P 134 Ah LCO/Gr, ~430 lb ORU (~77 Wh/kg), 비작동 -40~+60°C, 2-고장 허용 열폭주 격리" |
| actual_source | "P. J. Dalton, IEEE/NASA 2021 (pdfs/dalton_2021_ieee_iss_liion.pdf); iss_liion_startup_cycling.pdf" |
| doi_or_official_url | https://ntrs.nasa.gov/citations/20210010183 |
| page_fig_table_section | "dalton_2021 p.5; iss_liion_startup p.5" |
| actual_test_conditions | "30개 134 Ah 직렬, ORU 최대 ~430 lbs, 비작동 -40~+60°C, 기존 IEA/ETCS 활용" |
| what_source_supports | "30×134 Ah, 최대 ~430 lb, 발사~활성화 비작동 -40~+60°C 원문 직접 확인" |
| validity_of_prior_interpretation | "ORU 팩 비에너지 ~77 Wh/kg은 15 kWh/195 kg 산출값(계산 해석)" |
| contradictory_evidence | "+17~+22°C 궤도 텔레메트리 및 60,000 사이클은 동봉된 2개 PDF 텍스트 검색 미검출(그래프/별도 NTRS 출처)" |
| revision_recommendation | "설계·비작동 온도는 VERIFIED 유지; +17~+22°C 및 60k 사이클은 NTRS 20190025416/20200000004 원문 확인 전 PARTIALLY VERIFIED 표기" |
| verification_status | PARTIALLY VERIFIED (기획 판정) |

### (c) 원문 대조 판정 — V03

**요소별** (우리가 PDF 를 직접 본 것만 · 둘째 출처 `iss_liion_startup_cycling.pdf` 는 보지 않았다):

| 요소 | 원문 | 쪽 · 그림 | 판정 |
|---|---|---|---|
| **30S1P · 134 Ah** | "30 134 Ah Li-Ion cells in series" · "Li-Ion (30 cells in series)" · 'three Cell "10-Packs"' · "GS Yuasa, Japan 134 A-hr cells" | p.2 · p.9 · p.11 · p.20 · `Fig. 2` · `Fig. 9` · `Fig. 11` · `Fig. 20` | **지지** — '30S1P' 표기 자체는 없다 (셀 하나 = 134 Ah 라 같은 뜻). 등록부 쪽 표기 'p.5' 에는 이 값이 없다 (p.2) |
| **LCO/Gr** | "Li Cobalt Oxide / Carbon Graphite" | p.9 · `Fig. 9` | **지지** |
| **~430 lb ORU** | "Maximum battery ORU weight ~430 lbs" (+ 타당성 단계 'ORU Max Weight Assessment') | p.5 · `Fig. 5` · p.6 · `Fig. 6` | **지지 — '최대 허용치' 로**. existing_claim 의 '~430 lb ORU' 에는 '최대' 가 빠졌다 (actual_test_conditions 칸은 '최대' 를 적었다) · 실측 질량은 원문에 없다 |
| **~77 Wh/kg** | 없음 — 우리 산수: 15 kWh (p.2 "Approximately") ÷ 195.0 kg (430 lb 최대) = **76.9** · 라벨 3.7 V 로 14.9 kWh ÷ 195.0 = 76.3 | p.2 · p.5 · `Fig. 9` | **원문에 없음** (등록부도 '계산 해석' 이라 적었다) — 산수는 재현되지만 **최대 질량 기준의 하한** · BOL 명판 에너지다. 'ORU 팩 비에너지 ~77' 로 단정하지 않는다 |
| **비작동 −40 ~ +60 °C** | "Non-operating temperature range (Launch to Activation): -40 to +60 °C" | p.5 · `Fig. 5` | **지지** — 범위는 **발사 → 활성화**다 (궤도 운용 · 활성화 뒤 보관이 아니다) · 노출 시간 · 시험 증거 · 회복 성능은 원문에 없다 |
| **2-고장 허용 열폭주 격리** | "Two independent controls vs. thermal runaway (two fault tolerant)" (p.10) · "Internal Battery ORU Controls to achieve 2-fault tolerance or design for minimum risk (DFMR)" · "External System Safety Controls to achieve 2-fault tolerance" (p.2) · "2 fault tolerant safety controls (at battery and system level)" — 과충전 · 과방전 · 온도 제어 아래 (p.14) · 🔴 **"Cell Internal short circuits - 2-fault tolerance cannot be achieved, therefore DFMR utilized"** (p.15) · 셀 영구 격리 4.5 V · 2.00 V · 190 °F (p.12) · "Non-propagation of failures beyond Battery ORU – analysis and test" (p.10) · 전파 시험 살아 있는 셀 6 + 모의 24 무전파 (p.18) | p.2 · p.10 · p.12 · p.14 · p.15 · p.18 · `Fig. 10` · `Fig. 12` · `Fig. 15` · `Fig. 18` · `Fig. 21` · `Fig. 22` | **부분 지지** — 2-고장 허용은 **과충전 · 과방전 · 과열에 대한 제어**다. **셀 내부 단락은 원문이 직접 '2-고장 허용 불가 → DFMR'** 이라 적는다. '격리' 는 원문에서 두 뜻 — 셀 전기적 영구 격리 (문턱 셋) 와 ORU 밖으로의 무전파 (물리 설계 = DFMR 몫) — 이고, 무전파 증거는 살아 있는 셀 6 개 시험 1 건 + 보여 주지 않은 해석이다. 'V03 = 2-고장 허용 열폭주 격리' 한 줄로 묶으면 내부 단락 몫이 과대 표기된다 |
| **+17 ~ +22 °C 궤도 텔레메트리** | 그래프 'Nominal On-orbit Cell Temperatures' · 'Typical Data for Battery Channel Operation' — y 축 17–22.5 °C · 곡선 **figure-read ≈ 17.1–22.5 °C** (격자선 보정). 문장 서술 없음 (축 눈금 숫자만 텍스트 층에 있다) | p.13 · `Fig. 13` 아래 | **부분 지지 (그림에서만)** — '대표 자료' 한 장면 · 날짜 · 기간 · 어느 배터리 / 채널인지 원문에 없다 (x 축 없음) · 장기 범위가 아니다 · **능동 열제어 아래 셀 온도**다. 등록부의 '두 PDF 에서 미검출 (그래프/별도 출처)' 은 반만 맞다 — 글에는 없고 **이 덱의 그래프에 있다** |
| **60,000 사이클** | "**Ten year/60,000 cycle life target** (minimum 48 A-hr capacity at end of life)" — **텍스트로 있다** (PyMuPDF · pdftotext 둘 다 검출) | p.5 · `Fig. 5` | **부분 지지 — '목표' 로만 지지 · '실적' 으로 쓰면 반박**: 실적은 궤도 ≈ 16,000 (1A/3A · 2019-10-09, p.13) · 지상 10s **51 Ah** 모듈 45,900 (~8 년 · 종료) · 비행 로트 셀 46,200 (진행 중) (p.18). 등록부의 '텍스트 검색 미검출' 은 **이 덱에서는 틀렸다** |

**종합 판정: 부분 지지** — 셀 · 팩 설계값 (30 × 134 Ah 직렬 · LCO/Gr · 최대 ~430 lb) 과 비작동 −40 ~ +60 °C 는 지지. '~77 Wh/kg' 은 원문에 없는 계산 (하한) · '2-고장 허용 열폭주 격리' 는 내부 단락 = DFMR 단서 · +17 ~ +22 °C 는 대표 그림 판독 · 60,000 은 목표.

**등록부 다른 칸에 붙는 단서 다섯** (메인 세션이 `our_check` 에 옮길 때 같이):
1. **page_fig_table_section 'dalton_2021 p.5' 는 일부다** — 30 × 134 Ah 는 p.2 · LCO/Gr 은 p.9 · 2-고장 허용은 p.2 · p.10 · p.14 · DFMR 은 p.15 · 셀 격리 문턱 p.12 · 텔레메트리 p.13 · 지상 시험 p.18.
2. **actual_test_conditions 의 'ETCS' 는 원문에 없다** (텍스트 층 0 회) — 원문은 "Use existing Charge/Discharge Units and Thermal control systems" (p.5) · "IEA ammonia loop" (p.14). 또 그 칸의 내용은 **시험 조건이 아니라 설계 요구**다.
3. **contradictory_evidence 의 두 '미검출' 은 이 덱에서 둘 다 찾았다** — 60,000 은 p.5 텍스트 (목표) · +17 ~ +22 °C 는 p.13 그래프 (figure-read). 'NTRS 대조 전 PARTIALLY' 의 이유 중 '출처 위치' 는 이 덱으로 풀린다. 남는 것은 **성격**이다 — 60,000 은 목표 · 온도는 대표 그림 한 장 (장기 범위 · 이후 사이클 실적은 이 덱 밖).
4. **doi_or_official_url 의 NTRS 20210010183 은 PDF 안에 없다** (텍스트 층 'NTRS' 0 회 · 메타데이터 비어 있음) — 우리 미확인 (온라인 대조 안 함).
5. **revision_recommendation 이 거론한 NTRS 20190025416 · 20200000004 는 이 덱에 없다** — 우리 미확인.

### 셀 · 온도 · 수명 · 안전 · 궤도 — 원문이 말하는 것 / 말하지 않는 것

| 주제 | 원문이 말하는 것 (쪽) | 원문에 없음 |
|---|---|---|
| **셀 · 팩** | GS Yuasa 134 Ah LCO/흑연 · 각형 · 50 × 130 × 263 mm · 3530 g (p.9) · 30 직렬 · ~15 kWh (p.2) · ORU 최대 ~430 lb (p.5) · 10-Pack 3 · 차단판 12 (p.11) · 라벨 3.7 V (`Fig. 9` 사진) | 전해질 · 분리막 소재 · 내부저항 · 실측 ORU 질량 · 비에너지 |
| **온도** | 비작동 −40 ~ +60 °C (발사 → 활성화, p.5) · 정상 운용 상자 ≈ 15–25 °C (`Fig. 12` figure-read) · 궤도 셀 온도 대표 그림 ≈ 17.1–22.5 °C (`Fig. 13` figure-read) · 셀 히터 + IEA 암모니아 루프 (p.14) · 보조 히터 on 50 / off 86 °F · PVCA FDIR 55 / 120 °F · off 45 / 140 °F · 격리 arm 180 · 격리 190 °F (p.22) · 열폭주 ~290–300 °F (JSC, p.22) | **외부 환경 온도** · 장기 궤도 온도 범위 · 히터 전력 · 설정점 값 · 비작동 노출 시간 · 저온 회복 |
| **사이클 · 수명** | 10 년 / 60,000 목표 · 수명 말 ≥ 48 Ah · 6 년 보관 (p.5) · 궤도 ≈ 16,000 (2019-10-09, p.13) · 지상 45,900 (51 Ah 모듈) · 46,200 (비행 로트 셀) · QM 44 주 + 2,067 (p.18) · 'minimal capacity loss' (p.18) · 로트 1 % 100 % DOD 100 사이클 선별 (p.15) | **궤도 DoD** · 용량 감소 % · 시험 온도 · 'LEO cycle' 정의 · 수명 예측 |
| **안전** | 세 갈래 접근 (p.2) · 2-고장 허용 (p.2 · p.10 · p.14) · 내부 단락 DFMR (p.15–16) · 문턱 사다리 (p.12 · p.21 · p.22) · 남용 시험 6 종 (p.7) · MMOD (p.8) · 전파 시험 1 건 (p.18) · 궤도 고장 1 건 = BCDU (p.17) | 표본 수 · 판정 · 실패 모드 통계 · 전파 해석 내용 · 시험 온도 |
| **궤도 · 일식** | 'LEO cycles' (p.18) · 'every orbit' (p.13) · 'on-orbit' | 'eclipse' 0 회 · 식 길이 · 궤도 주기 · 일조율 · 궤도당 방전 Ah |
| **우주 환경** | MMOD (p.8 · p.16) | 방사선 0 · 진공 0 · 열진공 시험 0 |

### (d) 셀 온도 대 외부 환경 온도 (기획 원칙 2) · 우리 계산으로 이을 것
- **덱의 온도는 전부 셀 (또는 BIU) 온도다** — 셀마다 온도 센서 2 개 (p.14) · 외부 환경 온도는 한 번도 나오지 않는다. 비작동 −40 ~ +60 °C 는 **배터리의 비작동 온도 범위 (발사 → 활성화)** 이지 우주 환경 온도가 아니다. 궤도 ≈ 17.1–22.5 °C (figure-read) 는 **셀 히터 + 암모니아 루프 능동 제어 아래 셀 온도**다. ⇒ "ISS 배터리는 우주에서 +17 ~ +22 °C" 로 쓰면 원칙 2 를 어긴다 — 바르게는 "능동 열제어 아래 셀 온도의 대표 그림 (≈ 17–22.5 °C)".
- **K1–K2**: 우리 MLIP-MD 규약은 600/800/1000 K 아레니우스다 — ISS 형 운용 셀 온도 (10–30 °C ≈ 283–303 K) 에서의 수송을 말하려면 외삽이고, 계 간 상대차로만 쓴다. 이 온도의 직접 MD 는 관측창 밖이다 (`comparison_vs_ours.md` 의 [Hong25Cold] 저온 행과 같은 결론 · 여기서 새 수치를 만들지 않는다).
- **K0**: 넣을 입력 없음 — LIB 열폭주 ~290–300 °F 를 우리 0 K 값과 잇지 않는다.
- **K3**: '셀 고정 지지대가 부풂을 막는다' (p.14) 는 황화물 ASSB 의 적층압 지그와 같은 자리지만 압력 · 하중 값이 없다 — 경계조건으로 못 쓴다.

### (e) 이견 · 메인 세션에 넘길 것
- 주석은 목록 값 그대로 뒀다 (`scenario=B · hyp= · claim=V03`). **이견 셋**:
  ① **hyp 에 H6 (와 H1) 검토 권고** — LIB 의 '좁은 제어 띠' 능동 열관리 (셀 히터 + 암모니아 루프 · 보조 히터 50 / 86 °F) 는 H6 의 비용 항 기준선이고, LCO/흑연 LIB 도 비작동 −40 °C 를 요구로 갖는다는 것은 H1 의 LIB 대조군 기준선이다 (둘 다 수치 근거는 아님).
  ② **시나리오 C 도 대조군으로 걸 만하다** — PVCA 가 셀 45 °F (7.2 °C) 에서 끈다 (p.22).
  ③ 바꿀지는 사용자 · 목록만 고치면 된다 (그러면 이 주석도 같이 바꾼다).
- **`our_check` 제안 문장**: "2026-11-29 digest 원문 대조 (발표 22 장): V03 **부분 지지** — 30 × 134 Ah LCO/Gr 직렬 (p.2 · p.9) · ORU 최대 ~430 lb (p.5 · 최대 허용치) · 비작동 −40 ~ +60 °C (p.5 · 발사 → 활성화) 지지 · ~77 Wh/kg 원문에 없음 (15 kWh ÷ 430 lb 최대 = 76.9 · 최대 질량 기준 하한) · 2-고장 허용은 과충전 · 과방전 · 과열 제어 (p.2 · 10 · 14) — 셀 내부 단락은 '2-FT 불가 → DFMR' (p.15) · 무전파 증거는 살아 있는 셀 6 + 모의 24 시험 1 건 (p.18) · +17 ~ +22 °C 는 p.13 대표 그림 figure-read ≈ 17.1–22.5 °C (날짜 · 기간 · 배터리 미상 · 능동 열제어 아래 셀 온도) · 60,000 은 p.5 텍스트의 10 년 목표 (실적: 궤도 ≈ 16,000 · 2019-10-09 / 지상 45,900 (51 Ah 모듈) · 46,200 (비행 로트 셀)) — 등록부의 '텍스트 미검출' 은 이 덱에서 틀림."
- **caveat 제안**: "existing_claim '~430 lb ORU' 에 '최대' 가 빠짐 · ETCS 원문에 없음 · 쪽 표기 p.5 는 일부 (p.2 · 9 · 10 · 12–15 · 18) · NTRS 번호 PDF 에 없음 · 기획 '~29k cyc/5yr' 는 기획 수치 · 둘째 출처 (Bowens 2017) 는 이 digest 에서 안 봄."
- ⚠ 목록 항목의 `slug` 가 아직 `null` 이라 이 digest 의 space 주석은 시험 (`test_digest_space_marks_agree_with_list`) 에서 '목록 밖' 으로 걸린다 — 메인 세션이 `slug: "dalton2021_iss_liion"` · `title` ("International Space Station Lithium-Ion Battery Safety Considerations") · `title_known: true` 를 채우면 풀린다.

---

## 7. 우리 DFT 대비 (comp1 / modelc) — 비교할 값 없음

| 항목 | 이 자료 | 우리 | 차이 / 이유 |
|---|---|---|---|
| 이온전도 (축 A) | n/a | — | 소재 · 전해질 수치 0 |
| 산화 안정 (축 B) | n/a — 전압은 **LCO/흑연 완전셀 전압** (EOCV 3.95 V · 3.0–4.2 V) | 우리 산화 · CEI 판단 창 2.5–4.25 V 는 **양극 전위 (vs Li/Li⁺)** | 같은 축이 아니다 — 완전셀 전압 ≠ 반쪽 전위 · 나란히 놓지 않는다 |
| 기계 물성 (축 C) | n/a | — | 셀 고정 지지대 · 부풂 방지 (정성) 뿐 |
| 전자구조 (축 D) | n/a | — | 같음 |
| (참고) 열 | 열폭주 ~290–300 °F (JSC · 방법 미상) · 남용 곡선 피크 ≈ 370 °F (과충전) · ≈ 1,000 °F (외부 단락) figure-read | 우리 열폭주 계산 없음 | 0 K 계산과 다른 양 — 잇지 않는다 |

→ `comparison_vs_ours.md` 물성 4축 표에 넣을 것 **없음** (Reference key 한 줄만). 이 덱의 숫자 (Ah · lb · °F · 사이클) 는 우리 db 어느 값과도 같은 양이 아니다.

---

## 8. 적용 인사이트 (우주배터리 트랙)

- ① **시나리오 B 의 비행 실적이 한 덱에 모인다** (출처 쪽 그대로): LCO/흑연 134 Ah 각형 · 궤도마다 1 사이클 (우리 산수 ≈ 16/일) · 10 년 / 60,000 목표 · 수명 말 바닥 48 Ah (0.36) · BOL EOCV 3.95 V 로 낮춰 운용 · 매 궤도 셀 균형 · 셀 온도는 능동 제어로 ≈ 17–22.5 °C (대표 그림) · 궤도 ≈ 16,000 사이클 (2019-10) · 지상 46,200 (비행 로트 셀). 기획 B 의 '30k 부분 DoD 수명' 을 따질 때 **ISS 는 DoD 를 안 밝혔다**는 것을 같이 적어야 한다 — 같은 V03 의 둘째 출처 (Bowens 2017) digest 에서 DoD · 장기 온도가 나오는지 본다.
- ② **ISS 의 기준선은 'LIB + 좁은 능동 열제어' 다** — 셀 히터 + 암모니아 루프 (p.14) · 보조 히터 50 / 86 °F · FDIR 55 / 120 °F · off 45 / 140 °F (p.22). H6 가 '넓은 온도창으로 줄이겠다' 는 항이 실제 비행 설계에 있다는 근거는 되지만, **그 항의 크기 (히터 W · 루프 질량) 는 0** 이라 H6 를 이 덱으로 셈할 수는 없다.
- ③ **LIB 도 비작동 −40 °C 를 요구로 갖는다** (발사 → 활성화) — 'ASSB 가 LIB 보다 저온 보관에 강하다' 를 H1 로 세우려면 이 기준선 (요구 범위 · 다만 시험 증거는 덱에 없음) 을 넘는 증거가 필요하다. 반대로 **운용은 7.2 °C 아래에서 끈다** — '저온 운용' 을 비교할 LIB 기준선은 이쪽이다.
- ④ **f_EOL 을 기획 식에 넣을 때 조심** — ISS 의 '수명 말 최소 48 Ah' (0.36) 는 **'얼마나 떨어져도 되나' 의 요구 바닥**이고, 기획 02 §2.1 질량식의 f_EOL (Turyshev 0.80) 은 **'얼마나 떨어질 것이라 가정하나'** 다. 둘을 같은 칸에 넣지 않는다 (기획 수치와 섞지 않으려고 여기서 곱하지 않는다).
- ⑤ **팩 질량 몫**: 최대 질량 기준 셀 질량 몫 ≥ 54 % (우리 산수) — 사람이 타는 정거장의 MMOD 차폐 · 차단판 · 화염 트랩 · 전자부를 포함한 ORU 값이라, 기획의 무인 LEO DC 팩 질량 가정에 그대로 옮기지 않는다 (요구 · 안전 등급이 다르다).
- ⑥ **안전 짜임은 ASSB 우주 팩에도 그대로 물려받을 틀이다** (우리 해석): 전기 · 열 남용은 2-고장 허용 · **셀 내부 단락은 DFMR** — 황화물 ASSB 라면 내부 단락의 짝은 SE 를 뚫는 Li 석출이고, 벤트 · 봉쇄는 불꽃보다 **H₂S · SO₂ 같은 기체**가 문제일 수 있다 ([Wu26TR] 의 SO₂ 발생 · 이 덱에는 없음). 화염 트랩 설계를 그대로 옮기면 안 되는 이유다.
- ⑦ **열폭주 숫자를 나란히 쓰지 않는다** — ISS LCO/흑연 ~290–300 °F (≈ 143–149 °C · JSC 특성 시험 · 방법 미상 · 134 Ah) 와 [Wu26TR] 황화물 ASSB ARC T_onset 163.0 ± 8.5 °C (4.5 V 만충 · ≈ 23 mAh 급) 는 화학 · 크기 · 방법이 다 다르다. 'ASSB 가 LIB 보다 열적으로 안전하다' 의 근거로 두 수를 한 줄에 놓지 않는다.
- ⑧ **다음에 읽을 것**: 같은 V03 의 `iss_liion_startup_cycling.pdf` (Bowens 2017 · 다른 에이전트) · 같은 inbox 의 `starlink_batteries_abw_2025.pdf` (상용 LEO 기준) · `nasa_smallsat_soa_2026.pdf` · `nasa_jpl_d101146_energy_storage.pdf`.

---

## 9. Figure set ★

| Fig | 내용 (무엇을 보여주나 · 실독 여부) | 우리 활용 |
|---|---|---|
| 1 | 표지 — 제목 · 'for IEEE Huntsville Power and Energy Society, February 2021' · Penni J. Dalton · NASA GRC · ISS Battery Subsystem Manager (안 봄 · 텍스트) | 서지 근거 (NTRS 번호는 없다) |
| 2 | 안전 고려 개요 — 유인 임무 최대 Li-ion · 30 × 134 Ah 직렬 · ~15 kWh · 8 kWh Ni-H₂ (ORU 둘) 대체 · 세 갈래 접근 (실독 · ISS 사진은 장식) | V03 '30 × 134 Ah' 의 실제 쪽 (p.2) · 2-고장 허용 / DFMR 첫 언급 |
| 3 | ISS 배치 — IEA 4 · 채널 2/IEA · Ni-H₂ 6/채널 = 48 → Li-ion 24 · S4 · S6 IEA 사진 라벨 (실독) | 수량 근거 (우리 산수 3 개/채널) |
| 4 | 개발 연표 2009 → 2017-01 (실독 · EVA 사진 캡션 없음) | 사업 기간 · ATP 27 + 25 |
| 5 | **설계 동인** — 60,000 목표 · 48 Ah · 6 년 보관 · 최대 ~430 lb · 비작동 −40 ~ +60 °C · 인터페이스 불변 · ORU / 어댑터 판 / Ni-H₂ CAD (실독) | ★ **V03 의 핵심 쪽** — 60,000 은 여기 텍스트에 '목표' 로 있다 · 430 lb 는 '최대' |
| 6 | 기술 정의 연구 흐름도 — 6 → 4 → 2 셀 설계 · 보고서 9 개 · ORU Max Weight Assessment (실독) | 430 lb 가 상한 요구라는 정황 · 날짜 순서 흠 (§10-⑩) |
| 7 | 셀 남용 시험 목록 + 삽입 곡선 2 — GS Yuasa 과충전 피크 figure-read ≈ 370 °F @ ≈ 8.2 h · Quallion 4.5 mΩ 단락 피크 ≈ 1,000 °F @ ≈ 2.0×10³ s (실독 + 확대) | 공급사 이름이 그래프 제목에만 · 서로 다른 시험이라 공급사 비교 금지 |
| 8 | MMOD 차폐 시험 사진 — 10 mm Al 구 @ 6.86 km/s 과관통 · 탄도 한계 · 과충전 봉쇄 (사진 시각 2012-11-06) · Ni-H₂ 에는 MMOD 보호 없었음 (실독) | 우주 고유 위험 (MMOD) 을 셀 관통 위험으로 다룬 사례 · 수치 0 |
| 9 | 최종 셀 선정 — 입력 8 가지 → GS Yuasa 134 Ah LCO/흑연 · 50 × 130 × 263 mm · 3530 g · 라벨 'LSE134 3.7V-134Ah' (실독 + 라벨 확대) | V03 'LCO/Gr' 의 실제 쪽 · 셀 명판 (우리 산수 ≈ 140 Wh/kg) |
| 10 | 전지 수준 안전 기능 목록 — 두 독립 제어 · 이중 감시 · 셀 격리 · 분리 · 벤트 방향 · 화염 트랩 · MMOD · dead face · 무전파 '해석과 시험' (실독) | '2-고장 허용' 문장의 출처 (p.10) |
| 11 | 복사열 차단판 — 10-Pack 3 · 차단판 12 · 간격 ~1" / ~2" / ~3.5" · '787 reach-back' (실독) | 전파 억제 배치의 실물 치수 |
| 12 | 셀 영구 격리 문턱 4.5 V · 2.00 V · 190 °F + 전압–온도 상자 그림 — 격리 상자 2.00–4.50 V × 0–190 °F · 'Normal Ops' figure-read 3.00–4.21 V × 59–77 °F (실독 · 격자선 보정) | 정상 운용 창 ≈ 15–25 °C · 저온 격리 문턱 없음 |
| 13 | **충전 제어 · 궤도 텔레메트리** — 16 단계 충전 전류 표 · 전압 / 전류 (2019-08-07 · 4 주기 · 정체 ≈ 3.95 · 바닥 ≈ 3.87–3.88 V · 방전 ≈ +14 → +17 A · 충전 ≈ −49 → −40 A) · **셀 온도 figure-read ≈ 17.1–22.5 °C (x 축 없음)** · '≈ 16,000 cycles … Oct. 9, 2019' (실독 · 격자선 보정) | ★★ V03 '+17 ~ +22 °C' 의 유일한 출처 — 대표 그림 · 능동 제어 아래 셀 온도 · 장기 범위 아님 |
| 14, 15, 16 | 세부 안전 기능 (고장 위험 완화) — 단자 · 버스바 · 절연 · 열관리 · 2-고장 허용 제어 (p.14) · **내부 단락 '2-FT 불가 → DFMR'** + 생산 · 선별 관리 (p.15) · 물리 봉쇄 설계 (p.16) (안 봄 · 글머리표만 · 텍스트) | ★ V03 '2-고장 허용' 의 경계 — 내부 단락은 DFMR |
| 17 | 비행 배터리 현황 — 2016-12 발사 · 2017-01 시동 · 48 → 24 · 27 제작 (예비 3) · 고장 1 건 (2019-03 · BCDU 원인) (실독 · 사진은 HTV2 2011) | 궤도 고장 이력 |
| 18 | 지상 시험 현황 — 51 Ah 모듈 45,900 (종료) · 비행 로트 셀 46,200 · QM 44 주 + 537 + 1,530 · 전파 시험 (살아 있는 셀 6 + 모의 24) 무전파 (실독) | 60,000 '목표' 대 실적 · 45,900 은 다른 셀 |
| 19 | 간지 'Backup' (안 봄 · 텍스트) | — |
| 20 | Ni-H₂ (76 직렬 · A + B 직렬) 대 Li-ion (30 직렬 + 어댑터 판 + 데이터 케이블) 블록도 · BCDU · BIU · BSCCM 풀이 (실독) | 대체 구조 · 약어 원문 풀이 |
| 21 | 과충전 · 과방전 사다리 — ORU 4.45 / 4.5 V · 2.1 / 2.0 V · BCDU 130 V · LVC 76 V · PVCA EOCV + L1 → 1 A · + L2 → off · 4.3 V · 126 V → off · 3.0 V → FDIR · BOL EOCV 3.95 V (3.2–4.2 V) (실독 · 개념도) | 겹친 전압 보호의 짜임 · L1 · L2 값 없음 |
| 22 | 과열 · 저온 사다리 (°F) — ORU 180 / 190 · 히터 50 / 86 · PVCA 120 / 140 · 55 / 45 · BIU 140 · JSC 열폭주 ~290–300 °F (실독 · 개념도) | 운용 셀 온도 창 · LIB 저온 차단 7.2 °C · 열 여유 ≈ 55–61 °C (우리 산수) |

---

## 10. 비판 — 이 발표의 약한 곳 ★

- ① **발표 덱이라 증거가 '목록 + 사진 + 한 줄 결과' 다** — 시험 방법 · 표본 수 · 판정 기준 · 실패 통계가 없다. 'No failures, minimal capacity loss' · 'Enclosure design robust for thermal runaway' 는 결론 문장이지 자료가 아니다.
- ② **'지금' 의 기준일이 섞였다** — 궤도 사이클은 2019-10-09 · 지상 'to date' 는 날짜 없음 · 교체 완료는 날짜 없음 · 발표는 2021-02. 2019 년 자료를 고치지 않고 다시 쓴 것으로 보인다 (우리 추론).
- ③ **궤도 실적이 텔레메트리 한 장면뿐이다** — 온도 그림은 **x 축이 아예 없고** 전압 그림은 범주형 시각축이다 → 장기 온도 범위 · 궤도당 DoD 를 읽을 수 없다. 'Typical' 이 무엇의 대표인지 (채널 · 배터리 · 계절 · 베타각) 도 없다.
- ④ **'최대 ~430 lb' 는 요구 상한이다** — 실측 질량이 없어 비에너지는 하한으로만 셈할 수 있다. 기획의 '~77 Wh/kg' 은 이 하한이다.
- ⑤ **2-고장 허용의 범위가 장마다 다르게 읽힌다** — p.10 "Two independent controls vs. thermal runaway (two fault tolerant)" 는 무조건처럼 읽히지만 p.15 가 "Cell Internal short circuits - 2-fault tolerance cannot be achieved" 라고 한다. 두 문장을 같이 읽어야 하고, 한쪽만 옮기면 과대 표기가 된다 (기획 V03 이 그 예).
- ⑥ **전파 시험은 한 건이고 살아 있는 셀은 6 개뿐이다** — 촉발 방법 · 촉발 셀 위치 · 횟수 · 온도 기록이 없다. 30 셀 전부 살아 있는 조건보다 열 질량 · 연쇄 에너지가 다르다 (우리 해석). '해석과 시험' 의 해석은 보여 주지 않았다.
- ⑦ **지상 45,900 사이클은 10s 51 Ah 모듈**이다 — 비행 셀 (134 Ah) 과 다른 셀이고 덱은 둘의 관계를 설명하지 않는다. 비행 셀은 46,200 (로트당 2 개 · 진행 중) 이다. 둘을 묶어 'ISS 셀이 45,900 사이클을 견뎠다' 로 쓰면 틀린다.
- ⑧ **'minimal capacity loss' 에 숫자가 없다** — 수명 말 바닥이 48 Ah (0.36) 라는 요구와 대조할 수 없다.
- ⑨ **남용 곡선**: 공급사 이름이 글에 없고 그래프 제목에만 있다 (GS Yuasa · Quallion) · 두 곡선은 다른 시험 (과충전 대 외부 단락) 이라 공급사 비교가 안 된다 · 측정 위치 · 전류 · SOC 가 없다 · Quallion 곡선은 단락 시작 시점이 표시되지 않았다.
- ⑩ **`Fig. 6` 흐름도의 날짜 순서** — 'NASA Risk Mitigation Safety Report (Nov 2010)' 의 '4 cell designs' 화살표가 'Cell Selection NAR (Sept 2010)' 로 들어간다. 오기이거나 보고서 발간이 뒤였을 수 있다 (원문 설명 없음).
- ⑪ **`Fig. 17` 사진 캡션 'HTV2 March 10, 2011'** — Li-ion 운송편 (2016-12) 이 아닌 옛 사진이다 (장식). 텍스트 층의 'Exposed Pallet Berthing' 은 렌더에서 안 보인다.
- ⑫ **약어 풀이가 없다** — PVCA · FDIR · CW · FCV · LVC · NAR · SOW · DPA · QM · JSC · 1A/3A · PWR · '787'. BCDU · BIU · BSCCM · ORU · IEA · MMOD · DFMR · EOCV · EM 만 풀었다.
- ⑬ **비작동 −40 ~ +60 °C 는 요구 범위다** — 그 온도에서의 시험 · 노출 시간 · 회복 자료가 없다.
- ⑭ **우주 환경 (방사선 · 진공) 0 회** — 안전 · 수명 덱이라 빠졌겠지만, 우주 heritage 근거로 쓸 때는 빈칸이다.
- ⑮ **이해관계 (사실 서술)**: NASA 사업 담당자가 자기 사업을 발표한 것이다 — 중립 평가가 아니다.

---

## 11. 인용 가능 문장 (영문 초안 · 출처 표기는 발표 자료로: *IEEE Huntsville Power and Energy Society* presentation, NASA Glenn Research Center (2021) — NTRS 번호는 확인 뒤에만 붙인다)

- "The ISS lithium-ion battery orbital replacement unit (ORU) consists of 30 series-connected 134 Ah LiCoO₂/graphite cells (approximately 15 kWh), with a maximum ORU weight of ~430 lb and a non-operating (launch-to-activation) temperature range of −40 to +60 °C."
- "The program set a 10-year/60,000-cycle life target with a minimum end-of-life capacity of 48 Ah; approximately 16,000 on-orbit cycles had been accumulated on the 1A/3A batteries as of October 9, 2019."
- "Two-fault-tolerant controls were implemented against overcharge, overdischarge, and overtemperature, whereas cell internal short circuits—for which two-fault tolerance cannot be achieved—were addressed by design for minimum risk."
- "Cells are permanently isolated at 4.5 V, 2.00 V, or 190 °F, and cell temperatures are actively held in a tight control band by cell heaters and the IEA ammonia loop."
- "In a thermal-runaway propagation test of a flight-like battery containing 6 live and 24 mass/thermal model cells, no propagation occurred and no flames escaped the enclosure."
- ⛔ **쓰지 말 문장**: "The ISS battery pack has a specific energy of 77 Wh/kg." (원문에 없음 · 최대 질량 기준 하한) · "ISS Li-ion batteries have completed 60,000 cycles." (목표) · "ISS batteries operate between +17 and +22 °C in space." (대표 그림 한 장 · 능동 제어 아래 셀 온도 · 외부 환경 아님) · "The ISS battery is two-fault tolerant against thermal runaway from any cause." (내부 단락 = DFMR) · "ISS Li-ion cells survived 45,900 cycles." (51 Ah 모듈) · "LCO/graphite cells survive −40 °C storage without degradation." (요구 범위뿐 · 시험 자료 없음)

---

## 12. 주의 / 한계 (인용 규율)

- 문헌 수치는 소환값이다 — 우리 db 절대값과 섞지 않는다 (애초에 같은 양이 없다).
- **발표 덱 (심사 없음)** — NASA 사업 담당자의 발표값이다. 인용할 때 'presentation' 으로 밝힌다.
- `figure-read ≈` 값은 그림 판독이다 (격자선 보정 화소라도) — 본문 명시값처럼 인용하지 않는다. 특히 +17 ~ +22 °C (≈ 17.1–22.5 °C) 는 그림에서만 나온다.
- °C · kg · mm 환산과 §3f 의 비에너지 · 질량 몫 · 사이클 속도는 **우리 산수**다.
- **기획 수치** (시나리오 B 의 '~29k cyc/5yr' · 02 §2.1 질량식의 f_EOL 0.80 등) 는 기획의 1차 모델 값이다 — 이 덱 값과 곱하지 않았다 (사이클 속도는 이 덱 값으로만 냈다).
- 셀 온도 대 외부 환경 온도: 덱의 온도는 전부 셀 (또는 BIU) 온도다 — 외부 환경 온도로 읽지 않는다.
- NTRS 번호 (20210010183 · 20190025416 · 20200000004) 는 PDF 안에 없다 — 온라인 대조를 하지 않았다 (우리 미확인).
- 같은 V03 의 둘째 출처 (`iss_liion_startup_cycling.pdf` · Bowens 2017) 는 이 digest 에서 보지 않았다 — 겹치는 수치는 이 덱의 쪽에서 확인되는 것만 판정했다.
- 안 본 그림 5 장 (`Fig. 1` · `Fig. 14` · `Fig. 15` · `Fig. 16` · `Fig. 19`) 은 글머리표 · 표지 · 간지라 텍스트로 읽었다 — 그 장들에 그림 정보는 로고뿐이다 (PDF 이미지 목록으로 확인).

---

## 13. 기법 · 약어 미니사전

| 용어 | 뜻 (이 덱에서) |
|---|---|
| **ORU** (원문 풀이) | Orbital Replacement Unit — 궤도에서 통째로 갈아 끼우는 단위 (여기선 배터리 함 하나) |
| **IEA** (원문 풀이) | Integrated Equipment Assembly — 트러스의 배터리 · 전력 장비 묶음 (S4 · S6 등 4 개) |
| **BCDU** (원문 풀이) | Battery Charge / Discharge Unit — 배터리 충방전 장치 (기존 장비 재사용) |
| **BIU** (원문 풀이) | Battery Interface Unit — Li-ion 배터리 안의 감시 · 제어 · 통신 장치 |
| **BSCCM** (원문 풀이) | Battery Signal Conditioning and Control Module — 옛 Ni-H₂ 배터리의 감시 · 제어 모듈 |
| **Adapter Plate** | Ni-H₂ 한 자리를 채우며 주 전력 경로 · 데이터를 Li-ion 으로 잇는 판 (Li-ion 1 + 판 1 = Ni-H₂ 2) |
| **EOCV** (원문 풀이) | End of Charge Voltage — 충전 끝 전압 (BOL 3.95 V · 3.2–4.2 V 명령 가능) |
| **bypass / balancing** | EOCV 에 닿은 셀의 전류를 우회시켜 셀 전압을 EOCV ± 25 mV 로 맞추는 것 (매 궤도) |
| **2-fault tolerance** | 고장 둘이 겹쳐도 위험 사건이 안 일어나게 독립 제어를 셋 이상 두는 설계 요건 (일반 정의 · 원문은 '두 독립 제어' 로 적는다) |
| **DFMR** (원문 풀이) | design for minimum risk — 고장 허용을 못 채우는 위험을 설계 · 공정 · 봉쇄로 최소화하는 대안 (여기선 셀 내부 단락) |
| **MMOD** (원문 풀이) | Micro-Meteoroid Orbital Debris — 미소 운석 · 궤도 잔해 충돌 |
| **ballistic limit** | 차폐가 관통되지 않는 충돌체 크기 · 속도 한계 (일반 용어 · 값은 원문에 없음) |
| **over match penetration** | 차폐 한계를 넘는 충돌체로 일부러 관통시켜 그 뒤 셀 · 함이 어떻게 되는지 보는 시험 |
| **thermal runaway propagation** | 한 셀의 열폭주가 이웃 셀로 번지는 것 — 차단판 · 간격 · 벤트 방향으로 막는다 |
| **radiant heat barrier** | 셀 쌍 사이 복사열 차단판 (12 장/ORU) |
| **dead face device** | 지상 · EVA 취급 중 출력 커넥터에 전원이 안 나오게 하는 장치 |
| **shutdown separator** | 온도가 오르면 기공이 닫혀 전류를 끊는 분리막 (일반 정의) |
| **case neutral** | 셀 케이스가 어느 극에도 연결되지 않은 상태 (일반 정의) |
| **fusible link** | 셀 내부 퓨즈 연결 — 과전류에서 끊긴다 |
| **PVCA** (원문 풀이 없음) | 전력계 제어 소프트웨어 — 충전 전류 · 히터 · FDIR 를 맡는다 (덱의 역할 서술로 읽음) |
| **FDIR** (원문 풀이 없음) | Fault Detection, Isolation and Recovery — 고장 탐지 · 격리 · 복구 (일반 우주 용어) |
| **CW** (원문 풀이 없음) | Caution & Warning — 승무원 · 지상 경보로 읽힌다 |
| **FCV** (원문 풀이 없음) | 문맥상 냉각 루프 유량 제어 밸브로 읽힌다 (우리 해석) |
| **LVC** (원문 풀이 없음) | low voltage cutoff — 저전압 차단 (BCDU 약 76 V) |
| **1A/3A** (원문 풀이 없음) | 문맥상 ISS 전력 채널 이름 · 첫 6 개 배터리가 1A/3A 라는 것은 우리 추론 (6 = 3 개/채널 × 2 · 사이클 속도가 맞다) |
| **LEO cycle** | 원문 정의 없음 — 사이클 속도 (≈ 15–16/일) 로 보아 궤도 1 회 = 충방전 1 회로 읽힌다 (우리 산수) |
| **QM · EM** | Qualification Model (인증 시험용 · 원문 풀이 없음) · Engineering Model (원문 풀이) |
| **ATP · PDR · CDR** | Authority To Proceed (원문 풀이) · Preliminary / Critical Design Review (원문 풀이) |
| **NAR · SOW · DPA** (원문 풀이 없음) | 선정 검토 회의 · 작업 명세서 · 파괴 물리 분석 (일반 용어로 읽음) |
| **SSP 41172** | ISS 환경 시험 요구 문서 번호 — ORU 단위 workmanship 진동의 근거 (원문은 번호만) |
| **HTV · Exposed Pallet** | 일본 화물선 (H-II Transfer Vehicle) · 그 외부 화물대 (원문은 'Japanese HTV' 까지만) |
| **JSC · White Sands** | NASA 존슨 우주센터 (풀이 없음) · White Sands Test Facility (MMOD · 화염 트랩 시험 장소) |
| **'787 reach-back'** | 원문 풀이 없음 — 다른 기종의 배터리 사고 교훈을 설계에 되먹인 추가 안전 조치로 읽힌다 (우리 해석) |
| **°F → °C** | (°F − 32) × 5/9 — 이 digest 의 °C 는 전부 우리 환산 |
