---
title: 이중층 용량은 실제 접촉 면적을 따라가는가 — 요구 R5 의 문헌 판정
description: "Does the double-layer capacitance track the real contact area at the active-material | solid-electrolyte interface (requirement R5)? Literature check of 2026-12-27, last 24 months first: no paper found that confirms it with an independently measured area; one stored paper meets the criteria and does not follow; other interfaces mostly agree but one of them breaks after cycling. R5 stays an assumption"
created: 2026-12-27
updated: 2026-12-27
type: concept
tags: [assb, battery, research]
sources: [raw/papers/miyahara2026_hard-carbon-particle-size-interfacial-capacitance-assb.md, raw/papers/burton2026_contact-area-from-cpe-capacitance-ctta-argyrodite.md, raw/papers/oswald2020_ncm-capacitance-vs-bet-area-cracking.md, raw/papers/krauskopf2019_li-mg-llzo-interface-capacitance-contact-loss.md, raw/papers/doppler2016_ni-ysz-pattern-electrode-capacitance-area.md, raw/papers/fukunishi2023_ncm523-three-electrode-impedance-degradation.md, raw/papers/sakka2022_pressure-3d-structure-composite-cathode-xct.md, raw/papers/shi2020_mechanical-degradation-assb-cathode.md, raw/papers/ramanayagam2026_stack-pressure-three-electrode-assb-impedance.md, raw/papers/zhou2025_tailored-cathode-microstructure-low-pressure-assb.md, raw/papers/zhang2017_carbon-additives-lgps-ssb-decomposition.md, raw/papers/yoshida2024_four-electrode-assb-cell-li-transport.md]
confidence: low
explored: false
verificationStatus: unverified
claimType: mixed
evidenceScope: multi-source-mixed
---

# 이중층 용량은 실제 접촉 면적을 따라가는가

> **짧은 답 (2026-12-27).** 양극 활물질과 고체 전해질이 닿는 면에서, 접촉 면적을 **다른 방법으로 따로 재어**
> '용량이 그 면적에 비례한다' 를 보인 논문은 **찾지 못했다**. "없다" 는 뜻이 아니다 — 본문을 못 연 후보가 하나 있다.
> 미리 정한 기준을 글자대로 채우는 것은 이미 위키에 있던 18호 하나인데, 거기서는 용량이 면적을 **따라가지 않았다**
> (맞춤이 약해서 반증은 아니다). 다른 계면에서는 맞은 예가 여럿이지만, 그중 하나 (액체 전해액) 는 같은 논문의 사이클 뒤 자료에서 2.5 배 어긋났다.
> ⇒ **요구 R5 는 가정으로 남는다.** 수치는 각 요약본의 사본이며 인용 근거가 아니다.

## 정의

- **이중층 용량** (`C_dl`): 두 재료가 맞닿은 면에 전하가 모이는 능력. 임피던스의 반원이나 펄스의 빠른 구간에서 읽는다.
- **실제 접촉 면적**: 겉보기 넓이가 아니라 정말로 닿아 있는 넓이. 단면 현미경 · 단층 촬영 · 기체 흡착처럼 전기화학이 아닌 방법으로 재야 '따로 쟀다' 고 할 수 있다.
- **R5**: 합성 truth 요구 목록의 다섯째 줄 — `C_dl` 이 실제 접촉 면적에 비례한다 ([[assb-synthetic-truth-contact-loss-requirements]]).

표기: `[재현]` = 인쇄된 수로 우리가 다시 계산한 값 · `[발췌]` = 초록이나 검색 결과에 보인 문장만 봄 · 등급은 전부 이 위키의 해석이다.

## 왜 중요한가

펄스나 임피던스를 맞추면 실제로 얻는 것은 **저항의 배율과 용량의 배율** 둘이다. 이것을 '접촉 면적이 줄었다' 와 '반응이 느려졌다' 로 바꿔 부르는 다리가 R5 다.
C2a 계산에서 보았듯이, 용량이 면적의 0.5 제곱만 따라간다면 **순수한 면적 손실이 반반 손실과 똑같은 신호**를 낸다 — 아무리 촘촘히 재도 못 가른다 (`followups/assb-contact-truth/c2a_20261227/README.md`).

## 등급 — 찾기 전에 고정했다

기준은 `followups/assb-contact-truth/DESIGN_C2_v1.md` §12-10 에 먼저 커밋했고 결과를 본 뒤 바꾸지 않았다.

| 등급 | 뜻 |
|---|---|
| **직접** | 같은 셀 (또는 같은 조건의 짝 시편) 에서 ① 면적을 전기화학이 아닌 길로 쟀고 ② 용량을 쟀고 ③ 면적이 두 수준 이상 |
| **간접** | 면적을 재지 않고 설계로 안다 (입자 크기 · 압력 · 지름) |
| **이론** | 모형 · 원자 단위 계산 |
| **가정으로만** | 용량을 면적의 자로 쓰면서 비례를 확인하지 않았다 |

R5 에 답하는 것은 '활물질|고체 전해질' 의 직접뿐이다. 다른 계면은 참고다. 연료전지 (YSZ) 는 분류표에 없던 계라 찾은 뒤에 이름표만 더했다.

## 활물질과 고체 전해질의 면 — 우리 물음의 자리

**최근 24 개월 (2024-12-27 이후)**

| 논문 | 바꾼 것 → 본 것 | 등급 | 읽은 만큼 |
|---|---|---|---|
| Ohashi · Kobayashi 2025 *Batteries & Supercaps* 8, e202500092 | NMC 박막의 비표면적 (원자힘 현미경, 6.5 · 7.2 m² g⁻¹) 과 용량이 직선이라고 적고, 그 직선을 자로 삼아 합제의 활성 면적을 읽는다 | **보류** — 직접일 수 있는 유일한 새 후보. 박막 표면적이 '닿은 면적' 인지 · 범위가 좁은지 본문을 봐야 안다 | `[발췌]` |
| Kawaguchi 등 2025 *J. Colloid Interface Sci.* 696, 137878 | 섞는 시간 · 압력 · 양을 늘리면 대칭 셀의 용량이 는다 | 간접 (확인 필요) | `[발췌]` |
| Kawaguchi 등 2026 *J. Mater. Chem. A* 14, 28548 | 용량을 활물질과 전해질 접촉의 '정량 지표' 로 쓴다 (압력) | 간접 (확인 필요) | `[발췌]` |
| Miyahara 등 2026 *Carbon Reports* 5, 191 | (음극 활물질) 하드 카본 15 µm → 330 nm (넓이 약 45 배) 에 용량은 약 10 배. 저자는 작은 입자의 접촉이 나쁘다고 읽는다 | 간접 — `[재현]` 지수 약 0.6 | 본문 |
| 16호 Ramanayagam 등 2026 | 압력 네 배에 CPE 계수 0.18 → 0.54 (지수가 0.81 · 0.89 로 달라 비율의 뜻이 흐리다), 교환전류 1.8 배 | 간접 | 요약본 |
| 25호 Zhou 등 2025 | 전해질 가루 넓이 1.53 배 → `[재현]` 용량 1.7–2.5 배 (같은 방향) | 간접 | 요약본 |
| Joo · Shin 2026 *Energies* 19, 2526 | 용량 대신 확산으로 넓이를 읽는다. 황화물 합제에 용량법을 바로 쓰는 것은 "not straightforward" — 전해질 · 탄소 · 입계의 용량이 섞인다 | 용량 안 씀 (반대 의견) | 일부 |
| Huang 등 2025 *ACS Energy Lett.* 10, 3459 | 방사광 단층 촬영으로 접촉 77.6 → 88.9 (압착 뒤) → 83.3 % (사이클 뒤) | 면적만 — 읽은 쪽에 용량 없음 | 일부 |

**그보다 앞선 것**

| 논문 | 바꾼 것 → 본 것 | 등급 | 읽은 만큼 |
|---|---|---|---|
| ★ **18호 Fukunishi 등 2023** | 단면 사진의 접촉 면적 비 **2.0** (입자 5.0 ↔ 11.2 µm) ↔ `[재현]` 용량 비 **2.26 · 0.68 · 1.10** (283 · 293 · 303 K). 저항 비는 1.9–2.1 로 면적을 따라간다 | **직접 — 따라가지 않음** | 요약본 |
| König 등 2024 *Batteries & Supercaps* 7, e202300578 | 압력 네 배에 용량 `[재현]` 7.8 배 · 교환전류 6.2 배. 저자는 계면 용량을 **LiNbO₃ 코팅의 용량**이 정한다고 본다 | 간접 | `[발췌]` |
| Stavola 등 2024 *J. Electrochem. Soc.* 171, 030501 | 저항과 용량 여덟 쌍 → `[재현]` 용량이 1/저항의 1.16 제곱 | 간접 | 일부 |
| Minnmann 등 2024 *J. Electrochem. Soc.* 171, 060514 | 이온빔 단면으로 덮임 약 20 → 50 % 를 쟀고 임피던스도 쟀다. 읽은 쪽 (1–3 · 6–8 · 13) 에는 **용량 값이 없다** (나머지 쪽 · 보충 자료 안 봄) | 면적만 | 일부 |
| Lee 등 2024 *Nat. Commun.* 15, 4763 | 단면 사진의 덮임 30.6 · 33.3 · 67.2 % · 임피던스 있음 · 용량 없음 | 면적만 | 본문 검색 |
| 39호 Sakka 등 2022 | 단층 촬영 접촉 74.9 → 82.7 % 에 저항은 14 배 줄어듦 · 회로에 용량이 둘인데 **값이 없다** | 면적만 | 요약본 |
| 4호 Shi 등 2020 (재가압 시험) | 단층 촬영으로 50 사이클 뒤 접촉 면적 10 % 넘게 줄어듦 · 임피던스 맞춤은 있으나 용량 값이 없다 | 면적만 | 요약본 |
| 64호 Zhang 등 2017 (탄소 / 황화물 전해질) | (활물질이 아니라 탄소 첨가제 — 참고) 탄소 넓이 260 배에 용량 1.6 배 · 순서도 뒤섞임 | 간접 | 요약본 |

**18호를 어떻게 볼 것인가.** 두 온도 (CPE 지수가 같은 293 · 303 K) 에서 용량 비가 면적 비와 어긋나고, 맞은 온도 (283 K) 는 지수가 달라 비율의 뜻이 흐리다.
그러나 사진 두 장의 배율이 다르고, 면적의 절대값 · 오차가 없고, 같은 계면의 용량이 20 K 사이에 네 배 움직인다. 저자는 용량과 면적을 견주지 않았다. ⇒ '지지되지 않음' 이지 '반증' 이 아니다.
같은 논문의 노화 전후에서는 덮인 층이 보인 쪽만 용량이 줄어 방향이 맞았다 (면적은 안 쟀다) — 자세한 계산은 [[assb-lampe-contact-product-degeneracy]] 18호 절.

## 다른 계면 — 참고로만

| 계면 | 논문 | 결과 | 등급 |
|---|---|---|---|
| 액체 전해액 | Oswald 등 2020 | 눌러 깨뜨린 NCM622: 표면적 +16 · +38 · +65 % ↔ 용량 +15 · +39 · +67 % — **일치**. 303 사이클 뒤: 활물질 표면적 약 9.4 배 ↔ 용량 약 3.8 배 — **2.5 배 어긋남** | 직접 |
| Li · Li–Mg 합금 / LLZO | Krauskopf 등 2019 | 벗겨 낸 뒤 용량이 2 % · 40 % 로 남고 전자현미경과 "agrees well" (면적의 수는 없다). 합금을 쉬게 하면 저항은 내려가는데 용량은 그대로다 | 직접 |
| Ni / YSZ (연료전지 · 800 °C) | Doppler 등 2016 | 면적 0.09–0.5 mm² 에 곧은 비례 (3.01 ± 0.03 F m⁻²) — **그러나 이중층 기대값의 약 9 배**라 이중층이 아니라고 결론 | 직접 |
| (La,Ca)MnO₃ / YSZ · Pt–YSZ 합제 (연료전지) | Mizusaki 등 1991 · Hendriks 등 2001 | 용량이 단면 사진의 접촉 면적에 "largely proportional" · 용량으로 읽은 넓이가 사진 분석과 맞는다 | 직접 (`[발췌]` 초록만) |
| 금속 집전체 / Li₆PS₅Cl | Burton 등 2026 · Kotakadi 등 2025 (`[발췌]`) | 용량이 는 만큼 면적이 늘었다고 읽는다 (Burton: 300 배 넘게) — 그런데 리튬 전위에 이르는 시간은 10 배만 늘었다 | 가정으로만 |
| 전해질 / 전해질 | 19호 Yoshida 등 2024 | `[재현]` 용량이 기하 면적 이중층의 200–480 배 — 이중층일 수 없다 | (용량의 정체 반례) |
| 모형 | Eckhardt 등 2023 | 아래 '깨지는 자리' 6 | 이론 |

## 비례가 깨지는 자리

1. **그 용량이 이중층이 아닐 때** — 경계층의 조성 변화 (Doppler), 코팅의 유전 용량 (König), 느린 반응.
2. **전위가 다를 때** — 계산으로는 LCO 의 단위 면적 용량이 3.9 → 4.3 V 에서 약 3–4 배 바뀐다 (de Klerk · Wagemaker 2018, 이론). 액체 실측에서는 2.55 ↔ 3.0 V 에서 차이가 작았다 (Oswald).
3. **전해질이 다를 때** — 같은 NCM 전극이 전해액에 따라 약 두 배 (Oswald).
4. **'면적' 이 서로 다른 것일 때** — 기체가 닿는 넓이와 전해질이 닿는 넓이가 사이클 뒤에 갈라졌다 (Oswald). 다공성 탄소는 기체 흡착 넓이가 접촉과 거꾸로 간다 (Miyahara).
5. **탄소와 집전체가 섞일 때** — Oswald 의 신품 전극은 용량의 36–74 % 가 탄소 · 결합재 몫이다 (전해액에 따라).
6. **전류 수축과 반응이 겹칠 때** — 3D 회로 모형 (Eckhardt 등 2023) 에서 수축이 반응보다 빠르면 용량은 접촉 면적의 1.02–1.08 제곱이지만, 순서가 뒤집히면 거의 **반비례**하고, 겹치면 "no simple functional relationships are found".
7. **CPE 지수가 상태마다 다를 때** — 계수의 단위가 달라져 비율이 뜻을 잃는다 (16 · 18호).
8. **재는 빠르기가 다를 때** — 다공성 고체 전해질에 탄소를 채운 전극에서 주사 속도 50 배에 용량이 약 40 배 달라졌다 (Hu 등 2018).

## 이 위키에서의 적용

- **C2a 결과의 이름표**: '저항 배율' 과 '용량 배율' 까지가 결과이고, '접촉 면적' · '교환전류' 는 **"R5 를 가정하면"** 을 붙여 쓴다. 계산 결과 자체는 바뀌지 않는다.
- **실측 셀에 쓸 때의 최소 조건** (`[해석]` — 맞은 예들의 공통점): 같은 셀 · 같은 전위 (되도록 리튬을 완전히 채운 상태) · 탄소 몫을 따로 재서 빼기 · CPE 지수가 같은지 확인 · **비율만 쓰고 절대 면적은 쓰지 않기** · 면적을 아는 대조 시편 하나.
- **가장 가까운 빈자리**: 면적을 사진 · 단층 촬영으로 재고 임피던스도 잰 논문이 이미 적어도 넷이다 (Minnmann 2024 · Lee 2024 · 39호 Sakka 2022 · 4호 Shi 2020). 읽은 범위에서는 네 편 모두 **용량 값 한 열**이 빠져 있다 (Minnmann 2024 는 일부만 읽었고, 그 편과 Lee 2024 의 보충 자료는 안 봤다) — 새 실험보다 그 값을 얻는 것이 먼저다.
- 곱 축퇴 처방의 검사 A ([[assb-lampe-contact-product-degeneracy]]) 는 그대로다: 용량으로 면적을 읽기 전에 비례를 그 셀에서 먼저 확인한다.

## 본문을 열지 못한 논문 — 무엇을 정해 주나

| 논문 (DOI) | 본문이 정해 줄 것 | 공개 |
|---|---|---|
| Ohashi · Kobayashi 2025 (10.1002/batt.202500092) | **R5 의 직접 여부** — 면적의 정의 · 범위 · 수준 수 · 용량 뽑은 법 | 유료 |
| Kawaguchi 등 2025 (10.1016/j.jcis.2025.137878) · 2026 (10.1039/d6ta02053d) | 접촉 면적을 따로 쟀는지 | 유료 |
| Kotakadi 등 2025 (*Joule* 9, 102175) | 약 35 배의 근거에 현미경이 있는지 | 확인 못 함 |
| König 등 2024 (10.1002/batt.202300578) | 용량을 코팅이 정한다는 근거 · 압력별 값 | 무료 |
| Teymoory 등 2026 (10.1039/d6ta05055g) · Suttor 등 2026 (10.1021/acs.jpcc.5c08415) | 집전체 쪽 — 면적을 계산으로만 다루는지 · 집전체 종류의 몫 | 무료 |
| Mizusaki 등 1991 (10.1149/1.2085891) · Hendriks 등 2001 (10.1063/1.1410883) · Kenjo 등 1993 (10.1149/1.2220788) | 비례의 범위와 흩어짐 (Kenjo 는 용량이 아니라 전하) | 확인 못 함 |

## 찾은 길과 한계

- 웹 · 논문 검색 도구 · Crossref 로 최근 24 개월을 먼저, 고전을 나중에 찾았다. 저장된 요약본 146편도 '면적' 과 '용량' 낱말로 두 번 걸러 같은 표로 다시 매겼다 — 세 조건을 다 채운 것은 18호뿐이다.
- 이 환경에서 Wiley · RSC · ACS · Cell Press · ChemRxiv 사이트는 열리지 않아, 공개 저장소에 사본이 있는 것만 본문을 읽었다. 새로 읽은 것은 글자만 봤고 그림은 못 봤다. 용량 값이 그림에만 있는 논문은 놓쳤을 수 있다.
- 관련은 있으나 위 표에 안 올린 것: Limon 등 2025 (arXiv 2501.00600 — 가려서 넓이를 100 → 6 % 로 줄이면 저항이 넓이에 반비례, 용량은 안 적음) · Gamo 등 2026 (*Adv. Sci.* 13, e76825 — 충전 초기에 일부 NCM 입자가 전기적으로 끊긴다. 용량 이야기가 아니라 **통째로 고립된 몫 θ** 의 자료 — 안 읽음, C3 때 볼 것).

## 이 페이지가 주장하지 않는 것

- R5 가 틀렸다고 하지 않는다. 그런 논문이 없다고도 하지 않는다 — 찾지 못했다.
- 18호 하나로 R5 를 버리지 않고, Ohashi · Kobayashi 가 확인되더라도 그 한 편으로 R5 를 '확인됨' 으로 올리지 않는다 (미리 정한 읽기).
- 액체 · 연료전지 · Li 금속의 비례를 양극으로 옮기지 않는다. 등급은 논문의 좋고 나쁨이 아니라 '이 물음에 답하는가' 다.
- `[재현]` 지수는 두세 점의 비에서 나온 값이라 법칙이 아니다.

## 관련

- [[assb-synthetic-truth-contact-loss-requirements]] — R5 가 있는 요구 목록 · [[assb-contact-loss-vs-lampe]] — 닻 카드
- [[assb-lampe-contact-product-degeneracy]] — 저항 × 용량 처방과 검사 A · B
- [[composite-cathode-percolation-utilization]] — 접촉 분율의 정의 · [[assb-pressure-reapplication-separation-test]] — 압력으로 접촉만 움직이는 시험
