---
title: "Miyahara, Chikano, Ishizawa, Ding, Miyazaki, Nishimura, Kuzuhara, Abe 2026 — The effects of carbonization temperature and particle size on the structure of hard carbon anodes for sulfide-based all-solid-state lithium-ion batteries (Carbon Reports 5, 191-202)"
source_url: https://www.jstage.jst.go.jp/article/carbon/5/3/5_050306/_pdf
source_url_note: "학회 공개 PDF 의 글자를 읽기 도구로 봤다 (191-200 · 202쪽). 201쪽 (참고문헌) · 보충 자료 · 그림은 못 봤다. PDF 파일은 보관하지 않는다. 이중층 용량과 접촉 면적의 관계를 찾다가 읽음 (2026-12-27)."
source_doi: 10.7209/carbon.050306
source_license: "지면에서 확인하지 못함 (공개 열람)"
ingested: 2026-12-27
sha256: d3b93590def3211658ed29e0fccb0c6be87c10b4bdc7964318125958e218c508
---

# 수집 목적

**이중층 용량이 실제 접촉 면적을 따라가는가 (합성 truth 요구 R5)** 를 최근 두 해 논문부터 찾다가 읽었다 — 활물질 입자 크기를 약 45 배 바꾸고 전고체 대칭 셀의 용량을 견준 논문이다. 용량으로 접촉을 읽는 방법은 Kawaguchi 등 2025 (*J. Colloid Interface Sci.* 696, 137878) 를 인용한다.

- 서지: Yuto Miyahara, Yoshito Chikano, Kiyomi Ishizawa, Jielin Ding, Kohei Miyazaki, Shuushi Nishimura, Minoru Kuzuhara, Takeshi Abe — "The effects of carbonization temperature and particle size on the structure of hard carbon anodes for sulfide-based all-solid-state lithium-ion batteries", *Carbon Reports* **2026**, 5 (3), 191–202, 10.7209/carbon.050306.
- 읽은 범위: 학회 공개 PDF 의 191–200 · 202쪽 글자. **못 본 것**: 201쪽 (참고문헌 가운데) · 보충 자료 · **그림 전부** (캡션만 읽었다 — 용량 값은 그림 10b 에만 있고 본문에 숫자가 없다).

> 표기: `[인쇄]` 지면의 글자 그대로 · `[재현]` 지면의 수로 다시 계산한 값 · `[해석]` 이 위키의 해석. 표시 없는 문장은 원문이 말한 것이다.
> 여기서 **용량**은 정전 용량 (capacitance) 이다. 전지의 용량 (capacity) 은 '충방전 용량' 이라 적는다.

# 한 줄

하드 카본 입자를 15 µm 에서 330 nm 로 줄이면 접촉 면적이 크게 늘어야 하는데 용량은 **약 10 배만** 는다. `[인쇄]` "This increase is considerably smaller than that expected from the difference in particle sizes" (198쪽). 저자는 비례가 깨진 것이 아니라 **작은 입자 쪽의 접촉이 나쁜 것**으로 읽는다 — 어느 쪽인지 가를 독립 면적은 없다.

# 원문에 없어서 확인이 필요한 것

| # | 없는 것 | 왜 걸리나 |
|---|---|---|
| G1 | **접촉 면적의 독립 측정** — 단면 사진 (보충 그림 S3) 은 분포를 보는 데만 썼다 | '용량이 덜 는 것' 이 접촉 부족인지 비례의 깨짐인지 못 가른다 |
| G2 | 용량의 숫자 (본문에는 `[인쇄]` "approximately one order of magnitude") | 지수가 대략값이다 |
| G3 | 입도 분포 | 현미경의 평균 지름 하나씩만 있다 |
| G4 | 용량 측정의 반복 수 | 충방전 용량 표에는 ± 가 있으나 이쪽에는 없다 |

# 방법

| 항목 | 값 (`[인쇄]`) |
|---|---|
| 활물질 | 하드 카본 두 크기 · 같은 온도 (900 °C) 로 탄화. 평균 지름 약 15 µm (HC(L)) · 약 330 nm (HC(S)) |
| 기체 흡착 표면적 (질소 · 900 °C) | 650 (L) · 445 (S) m² g⁻¹ — 전해질이 못 들어가는 미세 구멍이 대부분이라 **접촉 면적의 자가 되지 못한다** (큰 입자가 오히려 크다) |
| 합제 | 하드 카본 : 아지로다이트 전해질 = 27 : 23 (무게) · 하드 카본 6.0 mg cm⁻² · 600 MPa 로 누르고 200 MPa 로 고정 |
| 셀 | 합제 / 전해질 / 합제 **대칭 셀** · 충방전하지 않은 상태 |
| 임피던스 | 7 MHz–10 mHz · 10 mV · 25 °C |

# 결과

- `[인쇄]` "the resulting capacitance (reflecting the interfacial area) of HC(S)-900 was only approximately one order of magnitude larger than that of HC(L)-900." (198쪽)
- `[재현]` 지름 비 15 000 / 330 = 45.5. 같은 무게의 공이면 겉넓이도 45.5 배다 → 용량이 10 배면 지수 약 0.60.
- 저자의 해석: 같은 전해질을 썼으므로 작은 입자 합제에서 전해질이 덜 눌려 붙었다. `[인쇄]` "the effective interfacial area was substantially lower than the theoretical value" (199쪽). 이온 전도도는 작은 입자 쪽이 약 두 배다.
- 1400 °C 시료의 계면 저항 (표 6 · 충방전 셀 · 율속 시험 전): R_low 6.0 (L) → 1.4 (S) Ω cm² · R_high 1.8 → 1.2 Ω cm². 저자는 접촉 면적이 넓어진 탓으로 본다. R_low 에는 In–Li 상대극이 섞여 있어 하드 카본 몫을 따로 정할 수 없다고 적는다. `[재현]` 저항 비 4.3.

# 우리 물음과의 관계

- `[해석]` 등급: **간접 — 활물질 (탄소)|고체 전해질**. 면적을 잰 것이 아니라 입자 크기로 안다 (설계값).
- `[해석]` 결과는 '비례가 맞다' 도 '틀리다' 도 아니다. 용량이 면적의 자라고 **먼저 믿고** 접촉이 나쁘다고 읽었다 — 우리가 피하려는 순환이 그대로 있다.
- `[해석]` 같은 방향의 자료 셋 (이 논문 약 0.6 · 64호 Zhang 2017 의 탄소 다섯 가지 · 18호 Fukunishi 2023 의 두 입도) 이 모두 **용량이 면적보다 덜 는다**. 셋 다 잘게 나눈 쪽의 접촉이 실제로 나빴을 수 있어, 단면이나 단층 촬영으로 면적을 함께 재지 않으면 답이 나오지 않는다.
- `[해석]` 기체 흡착 면적은 다공성 탄소에서 접촉 면적의 대용이 될 수 없다 — 액체 쪽 (Oswald 등 2020) 에서 통한 방법을 그대로 옮기면 안 되는 예다.
