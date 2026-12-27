---
title: "Oswald, Pritzl, Wetjen, Gasteiger 2020 — Novel Method for Monitoring the Electrochemical Capacitance by In Situ Impedance Spectroscopy as Indicator for Particle Cracking of Nickel-Rich NCMs: Part I (J. Electrochem. Soc. 167, 100511)"
source_url: https://iopscience.iop.org/article/10.1149/1945-7111/ab9187/pdf
source_url_note: "출판사 공개 PDF 의 글자를 읽기 도구로 봤다 (표지 포함 1-4 · 6-15쪽). 5쪽 · 16쪽 뒤 · 보충 자료 · 그림은 못 봤다. PDF 파일은 보관하지 않는다. 이중층 용량과 접촉 면적의 관계를 찾다가 읽음 (2026-12-27)."
source_doi: 10.1149/1945-7111/ab9187
source_license: "CC BY-NC-ND 4.0"
ingested: 2026-12-27
sha256: f69f36ff0972efcfc6b8c099358d039cf51e1ede2cad2b1849f71293993314ed
---

# 수집 목적

**이중층 용량이 실제 접촉 면적을 따라가는가 (합성 truth 요구 R5)** 를 면적을 따로 재어 확인한 논문을 찾다가 읽었다 — 액체 전해액 쪽의 기준 논문이고, 107호 (Ruess 2020) 가 자기 근거로 인용한 [71] 이다.

- 서지: Stefan Oswald, Daniel Pritzl, Morten Wetjen, Hubert A. Gasteiger — "Novel Method for Monitoring the Electrochemical Capacitance by In Situ Impedance Spectroscopy as Indicator for Particle Cracking of Nickel-Rich NCMs: Part I. Theory and Validation", *J. Electrochem. Soc.* **2020**, 167, 100511.
- 읽은 범위: 출판사 공개 PDF 의 1–4 · 6–15쪽 글자 (1쪽은 표지). **못 본 것**: 5쪽 (실험 절차 일부 · 그림 2) · 16쪽 뒤 (맺음말 · 참고문헌) · 보충 자료 · **그림 전부** (캡션만 읽었다).
- 쪽 번호는 표지를 1쪽으로 센 PDF 쪽이다.

> 표기: `[인쇄]` 지면의 글자 그대로 · `[재현]` 지면의 수로 다시 계산한 값 · `[해석]` 이 위키의 해석. 표시 없는 문장은 원문이 말한 것이다.
> 여기서 **용량**은 정전 용량 (capacitance) 이다. 전지의 용량 (capacity) 은 '충방전 용량' 이라 적는다.

# 한 줄

`[인쇄]` 전극을 눌러 입자를 깨뜨린 계열에서는 용량의 늘어남 (+15 · +39 · +67 %) 이 기체 흡착으로 잰 표면적의 늘어남 (+16 · +38 · +65 %) 과 "within the error bars in perfect agreement" 다 (8쪽). **그러나 같은 논문의 둘째 자료 — 4.5 V 로 303 사이클 돌린 전극 — 에서는 활물질 몫의 용량이 약 3.8 배, 표면적이 약 9.4 배로 어긋난다** (13쪽).

# 원문에 없어서 확인이 필요한 것

| # | 없는 것 | 왜 걸리나 |
|---|---|---|
| G1 | 고체 전해질 자료. 액체 전해액만 다룬다 (전고체는 14쪽의 몇 문장뿐) | 젖는 계면이라 '닿지 않은 표면' 이 거의 없다 — 접촉 손실의 시험이 아니다 |
| G2 | 단위 면적 용량을 한 줄로 적은 값 | 아래 `[재현]` 은 우리가 나눈 값이다 |
| G3 | 303 사이클 전극의 어긋남을 가른 실험 (구멍 크기 분포 · 세척만 한 대조 전극) | 저자도 "most likely explanation" 으로만 적는다 |
| G4 | 반복 수가 조건마다 둘 (임피던스는 셀 쌍 둘 · 흡착은 전극 둘) · 오차 막대는 최소–최대 | 표준편차가 아니다 |

# 방법

| 항목 | 값 (`[인쇄]`) |
|---|---|
| 전극 | NCM622 (코팅 없음 · 0.3 m² g⁻¹) : VGCF (12.4 m² g⁻¹) : PVDF = 90 : 8 : 2 · 활물질 9.7 mg cm⁻² |
| 압축 계열 | 0 · 50 · 100 · 200 MPa 로 30 초 누름 (공극률 55 → 27 %) |
| 압축 계열의 셀 | 대칭 셀 · **리튬이 끼어들지 않는 전해액** (10 mM TBATFSI, EC:EMC 3:7) — 전하 이동이 없는 '막힌' 조건 |
| 사이클 계열의 셀 | LP57 전해액 · 미리 리튬을 채운 LTO 상대극 · 금선 기준극 · **2.55 V 에 1 시간 붙들어 완전히 리튬을 채운 뒤** 측정 (100 kHz–100 mHz · 15 mV) |
| 용량 읽기 | 180 mHz 허수 임피던스 한 점 (`Q ≈ 1/(ω·(−Im Z))`) — α > 0.85 이면 오차 ±1 % 안. 100 mHz–1 Hz 의 R–Q 맞춤과 비교 |
| 표면적 | 크립톤 흡착 (Kr-BET · 77 K · 13 점). 질소 흡착과 ±10 % 안 |

# 결과 1 — 누른 전극 (7–8쪽)

| 압력 | 전체 용량 | 전체 표면적 (Kr-BET) | 활물질 몫의 용량 (탄소를 뺀 뒤) | 활물질 몫의 표면적 `[재현]` |
|---|---:|---:|---:|---:|
| 0 | 0.053 F g⁻¹ | 1.08 m² g⁻¹ | — | 0.30 m² g⁻¹ |
| 50 MPa | +15 % | +16 % | +47 % | +58 % |
| 100 MPa | +39 % | +38 % | +138 % | +137 % |
| 200 MPa | +67 % | +65 % | +245 % | +234 % |

- `[인쇄]` "This increase in the total specific surface area is within the error bars in perfect agreement with the observed increase in the total capacitance obtained by the impedance measurements" (8쪽).
- CPE 지수 α 는 0.87 → 0.84 로 줄고, 탄소 섬유만의 전극은 0.97 이다 (6쪽).
- 탄소 · 결합재 몫은 탄소 섬유 전극 (0.394 F g⁻¹ · 7.8 m² g⁻¹) 의 1/10 로 뺀다. `[재현]` 이 몫이 **전체 용량의 74 % · 전체 표면적의 72 %** 다 — 빼지 않으면 활물질의 변화가 크게 묽어진다.
- `[재현]` 단위 면적 용량: 전체 4.9 · 활물질 몫 4.5 · 탄소 섬유 전극 5.1 µF cm⁻² (이 전해액에서).
- `[재현]` 180 mHz 허수 임피던스 (16.6 · 14.5 · 11.9 · 10.4 Ω g) 로 다시 계산하면 전체 +14 · +39 · +60 %, 활물질 몫 +55 · +150 · +226 % 다. 원문의 전체 +67 % 는 R–Q 맞춤 값이고, 활물질 몫 +47 · +138 · +245 % 가 어느 읽기의 값인지는 적혀 있지 않다 — 뺄셈 뒤 남는 양이 작아 읽는 법에 민감하다.

# 결과 2 — 303 사이클 돌린 전극 (12–13쪽)

| 양 | 처음 | 303 사이클 (4.5 V) | 배수 |
|---|---:|---:|---:|
| 전체 용량 | 0.12 F g⁻¹ | 0.34 F g⁻¹ | +182 % (R–Q 맞춤 +180 %) |
| 활물질 몫의 용량 | (0.043 F g⁻¹ 를 뺌) | | **약 3.8 배** |
| 전체 표면적 | 1.08 m² g⁻¹ | 3.6 m² g⁻¹ | |
| 활물질 몫의 표면적 | 0.30 m² g⁻¹ | 2.82 m² g⁻¹ | **약 9.4 배** |

- `[인쇄]` "Surprisingly, this estimated increase of the Kr-BET area of the NCM622 particles over the 303 cycles is ∼2.5-fold higher than the above deduced capacitance increase of the NCM622 particles which was only a factor of ∼3.8." (13쪽)
- 저자의 설명: 크립톤은 0.2 nm 보다 큰 구멍에 들어가지만 전해액은 1 nm 보다 큰 구멍에만 들어간다. 세척이 결과를 바꿨을 가능성은 배제하지 못한다 (누른 계열은 세척하지 않았다). `[재현]` 두 점의 지수 ln 3.86 / ln 9.4 = 0.60.
- `[인쇄]` "In our view, the simplified assumption that the areal capacitance remains constant during crack formation … seems to be a reasonable approximation." 바로 앞에서 표면 막 (CEI) 이 생기면 단위 면적 용량이 바뀔 수 있다고 적고, 뒤에서 "is required to be investigated" 라고 적는다 (13쪽).
- 203 사이클 뒤 활물질 몫의 용량: +149 % (3.9 V) · +195 % (4.2 V) · +261 % (4.5 V) (표 II). 저자는 큰 몫이 처음 몇 사이클에 생긴다고 적는다 (4.2 V 전극 전체: 3 사이클 뒤 +47 %, 203 사이클 뒤 +125 %).
- 부피가 거의 안 변하는 LTO 는 0 %, LFP 는 활물질 몫 +71 % (본문) · +68 % (표 II).

# 결과 3 — 단위 면적 용량은 상수가 아니다 (9 · 13쪽)

- 같은 NCM 전극이 LP57 에서 0.12 F g⁻¹ (2.55 V) · 0.11 F g⁻¹ (약 3.0 V), 끼어들지 않는 전해액에서는 그 절반쯤 (0.054 ± 0.01 F g⁻¹) 이다. 탄소 섬유 전극은 0.43 · 0.39 · 0.39 F g⁻¹ 로 거의 그대로다.
- `[인쇄]` "Due to these unpredictable but significant dependencies of the specific capacitances on potential and electrolyte type, it becomes clear that comparative measurements always must be done under identical conditions." (9쪽)
- 활물질과 탄소의 용량 몫은 끼어들지 않는 전해액에서 약 1 : 3 (표면적 비와 같음), LP57 에서 약 2 : 1 이다. 저자는 재료마다 전해액 조성에 다르게 반응하기 때문이라고 본다 (13쪽). `[재현]` 활물질 몫의 단위 면적 용량이 4.5 → 25.7 µF cm⁻² 로 약 6 배 달라진다 (탄소는 5.1 → 5.5).

# 막힌 조건이 필요한 까닭 (4 · 8쪽)

- 보통 충전 상태에서는 전하 이동 저항의 호와 기공 저항의 호가 같은 주파수 자리에 겹쳐 용량을 따로 꺼내기 어렵다. 그래서 ⑴ 완전히 리튬을 채우거나 ⑵ 완전히 빼거나 ⑶ 끼어들지 않는 이온을 쓴다. NCM 은 완전히 빼면 되돌아오지 않으므로 ⑵ 를 쓸 수 없다.
- 완전히 채운 상태는 부피가 가장 큰 상태라, 충전 때 열렸다가 방전 때 닫히는 틈은 이 방법에 안 잡힌다 (9쪽).

# 우리 물음과의 관계

- `[해석]` 등급: **직접 — 액체**. 면적 (기체 흡착) 과 용량 (임피던스) 을 같은 전극 계열에서 따로 쟀고 수준이 넷이다. 그러나 젖는 계면이다 — 고체 전해질의 '닿지 않은 표면' 을 시험한 것이 아니다.
- `[해석]` 비례가 맞은 것은 **같은 전위 · 같은 전해액 · 막힌 조건 · 탄소를 뺀 뒤 · 새 균열만 있는** 경우다. 사이클 뒤에는 '기체가 닿는 면적' 과 '전해질이 닿는 면적' 이 갈라졌다 — 어느 면적을 기준으로 삼느냐가 답을 바꾼다.
- `[해석]` 전고체로 옮길 때 먼저 볼 것: 탄소 몫 (여기서는 74 %) · 막힌 조건 (완전히 리튬을 채운 NCM) · 같은 전위. 1 cm² 당 10 µF 같은 고정값을 넣어 면적의 **절대값**을 읽는 것은 이 논문이 지지하지 않는다.
- 원문 14쪽의 전고체 언급은 하나다: 고체 전해질은 입자 균열 속으로 들어가지 못하므로 전고체에서는 균열이 **충방전 용량**을 떨어뜨릴 것이라고 적는다 (특히 빠른 충방전에서).
