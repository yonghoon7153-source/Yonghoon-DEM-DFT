---
title: "Burton, Xia, Pasta 2026 — Methodological Optimisation and Interpretation of Coulometric Titration Time Analysis (Faraday Discuss. 269, 183-190)"
source_url: https://ora.ox.ac.uk/objects/uuid:85b0b5a7-7254-40f4-b515-87da7b579348/files/r6682x6762
source_url_note: "대학 저장소의 게재 확정 원고 8쪽의 글자를 읽기 도구로 모두 봤다. 그림은 못 봤다. 공개 자료 (Zenodo) 는 열지 않았다. PDF 파일은 보관하지 않는다. 이중층 용량과 접촉 면적의 관계를 찾다가 읽음 (2026-12-27)."
source_doi: 10.1039/D6FD00041J
source_license: "CC BY 3.0"
ingested: 2026-12-27
sha256: 66488460a0c87978cf5ccc54106245d737283d19479456d0f3402a6ba681e519
---

# 수집 목적

**이중층 용량이 실제 접촉 면적을 따라가는가 (합성 truth 요구 R5)** 를 최근 두 해 논문부터 찾다가 읽었다 — 황화물 전해질에서 **용량을 접촉 면적의 자로 쓰는** 최신 사례이고, 그 자로 읽은 면적이 다른 관측과 비례하지 않는다고 저자가 적는다.

- 서지: Matthew Richard Burton, Yu Xia, Mauro Pasta — "Methodological Optimisation and Interpretation of Coulometric Titration Time Analysis", *Faraday Discuss.* **2026**, 269, 183–190, 10.1039/D6FD00041J (CC BY 3.0).
- 읽은 범위: 대학 저장소의 게재 확정 원고 8쪽 글자 전부. **그림은 못 봤다** (캡션과 축 글자만). 자료는 공개 (Zenodo 10.5281/zenodo.18862487) 지만 열지 않았다.

> 표기: `[인쇄]` 지면의 글자 그대로 · `[재현]` 지면의 수로 다시 계산한 값 · `[해석]` 이 위키의 해석. 표시 없는 문장은 원문이 말한 것이다.
> 여기서 **용량**은 정전 용량 (capacitance) 이다. 전지의 용량 (capacity) 은 '충방전 용량' 이라 적는다.

# 한 줄

금속 집전체 | Li₆PS₅Cl 에서 임피던스의 CPE 용량이 는 만큼 접촉 면적이 늘었다고 읽는다 (3 → 13 MPa 에서 2.6 배 · 니켈을 직접 입히면 300 배 넘게). **면적을 따로 재지는 않았다.** 그리고 리튬 전위에 이르는 시간은 300 배가 아니라 10 배만 늘었다.

# 원문에 없어서 확인이 필요한 것

| # | 없는 것 | 왜 걸리나 |
|---|---|---|
| G1 | **접촉 면적의 독립 측정** — 현미경 · 단층 촬영 · 압력 필름 어느 것도 없다 | 용량이 곧 면적의 정의가 된다. 비례의 근거로 쓸 수 없다 |
| G2 | 용량의 절대값 · CPE 지수 · 맞춤 오차 (본문에 비율만) | 이중층 자릿수인지 확인할 수 없다 (공개 자료를 열면 가능) |
| G3 | CPE 를 용량으로 바꾼 식 | 지수가 압력에 따라 바뀌면 비율이 달라진다 |
| G4 | 반복 셀 수 | 비율의 불확실성이 없다 |

# 방법

| 항목 | 값 (`[인쇄]`) |
|---|---|
| 전해질 | Li₆PS₅Cl (중간 지름 5 µm) · 지름 10 mm 펠릿 · 400 MPa 300 초 |
| 집전체 | 스테인리스강 · 니켈 박 · 펠릿에 직접 입힌 니켈 500 nm |
| 압력 · 온도 | 3 · 13 MPa (용수철) · 30 °C |
| 임피던스 | 100 Hz–50 mHz · 10 mV · 회로 `R_SE – CPE` (맞춤에 전하 이동 항이 없다) |
| 적정 시험 | 15.6 µA cm⁻² 를 600 초씩 흘리고 쉬는 것을 되풀이 (리튬이 전해질 분해에 먹히는 양을 본다) |

# 결과

- `[인쇄]` "PEIS measurements reveal that increasing pressure from 3 MPa to 13 MPa increases contact area by a factor of 2.6 (Figure 2). The contact area increase is deduced from the increase in the capacitance from the CPE element" (원고 2쪽).
- `[인쇄]` "PEIS indicates an increase exceeding 300× relative to planar contact (Figure 2), as deduced from the increase in capacitance. Despite this, the time to reach lithium potential increased by only 10×" (원고 3쪽 · 비교 기준은 3 MPa 의 니켈 박).
- 압력을 3 → 13 MPa 로 올리면 리튬 전위에 이르는 시간은 약 10 배, 400 시간 동안 소모된 전체 전하는 1.2 배만 는다.
- `[인쇄]` "These results demonstrate that the CTTA response is highly sensitive to electrochemically active surface area and does not scale linearly with it." (원고 5쪽) — 저자의 설명: 분해층이 이어져 한 겹이 되면 처음 접촉 넓이의 이점이 사라진다.
- 같은 연구실의 앞 논문 (Kotakadi 등 2025, *Joule* 9, 102175) 을 들어, 중간층을 집전체가 아니라 전해질 쪽에 입히면 전기화학 활성 면적이 30 배가 된다고 적는다 (원고 1쪽). 그 30 배도 용량으로 읽은 값이다 (앞 논문의 발췌만 봄).
- `[인쇄]` 이 시험은 "when the contact area is carefully controlled and independently quantified" 일 때 쓸모가 있다고 맺는다 (원고 5쪽).
- `[재현]` 압력 비 4.33 에 용량 비 2.6 → 두 점의 지수 0.65. `[해석]` 거친 면의 접촉 이론은 보통 '면적은 압력에 비례' 를 예상한다. 0.65 는 그보다 작지만 두 점뿐이라 판정이 아니다.

# 우리 물음과의 관계

- `[해석]` 등급: **가정으로만 — 집전체|고체 전해질**. 용량을 면적으로 부르지만 비례를 확인하지 않았고, 저자도 면적을 "independently quantified" 할 필요를 적는다.
- `[해석]` 우리에게 주는 것은 값이 아니라 **불일치의 모습**이다: 용량으로 읽은 면적 300 배와 전기화학 반응이 느낀 10 배가 한 셀에서 갈라진다. 둘째 양 (시간) 도 면적의 순수한 자가 아니므로 어느 쪽이 틀렸는지는 이 논문이 가르지 않는다.
- `[해석]` 양극 활물질이 아니다 — 금속은 리튬을 받아들이지 않아 '막힌' 조건이 저절로 선다. 활물질에서는 완전히 리튬을 채운 상태에서만 비슷한 조건이 된다.
