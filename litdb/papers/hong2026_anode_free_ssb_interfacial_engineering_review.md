<!-- digest 표준 양식 (paper-level STANDALONE). ★ = 사용자가 특히 원한 항목. 깊이 기준 = papers/zuo2022_chlorination_cathode_interface.md · 형식 이웃 = papers/sandoval2025_electro_chemo_mechanics_anode_free_ssb.md (같은 절의 무음극 관점 리뷰)
     2026-12-08 신규 · 논문 에이전트 (병렬 — 이 파일과 litdb/figures/<slug>/ 만 썼다 · INDEX · comparison 은 메인 세션이 합친다).
     원문 = 본문 18 pp (Review · SI 없음) · 참고문헌 77 편. 쪽 표기 = PDF 쪽 = 인쇄 쪽 (p1 … p18).
     크롭 12 장 = 그림 10 + 표 2. 도구 11 장 + 손 크롭 1 (Fig. 6 — 그림 본체는 p8 한 쪽 전체 래스터 · 캡션은 p9 머리 · p8 오른쪽 아래 '(caption on next page)' ·
       도구가 캡션 쪽 p9 에서만 영역을 찾아 빈손 · 사유는 figures.json 의 f6.manual_crop).
     그림 10 장 전부 Read 로 실제로 봤다. Fig. 3 · 4 · 6 · 7 · 8 · 9 · 10 은 패널 확대 · 픽셀 판독을 더 했다.
       Table 2 는 칸 배치 대조용으로 이미지도 봤고 값은 PDF 글 층에서 옮겼다. Table 1 은 이미지로 안 봤다 (글 층만).
     값 표지 — [인쇄] = 본문 · 표 글자 / figure-read ≈ = 그림에서 읽은 값 (판독 방법 병기) / ✎ = 인쇄값으로 이 카드가 계산한 값 (§13 식) /
       [1차] = 이 리뷰가 요약한 원 논문의 주장 (원 논문 미확인 — 리뷰 문장만 옮김).
     우리 값은 db/properties/canonical_registry.json 에서만 (status 병기 · citation_hazards.json 확인 뒤). 장벽 · 짧은 MD '무반응' 인용 0 건 → 홉 수 · 관측창 줄 해당 없음. -->

# 무음극 전고체전지 (AFSSB) 의 계면 공학 — SE 부류 비교 (산화물 · 황화물 · 할라이드 · 고분자) → 탄소 층 · 합금/전환 씨앗 · SE 쪽 Ag 석출 → operando / ex situ 분석 → 전망 — Hong · Park (공동 1) · Lim · Lee · Jung (*Chem. Eng. J.* **545**, 179721 (2026) · Review)

> slug `hong2026_anode_free_ssb_interfacial_engineering_review` · DOI `10.1016/j.cej.2026.179721` · type `review (자체 계산 0 · 자체 실험 0 · SI 없음)` · PDF `litdb/inbox/621b6af2-2._Anode-free_solid-state_batteries_Interfacial_engineering_across_solid_electrolyte_classes_toward_practical_implementation.pdf` (18 pp · sha256 `b9731b98…ff21a5`) · digested `2026-12-08` · status ✅ (메인 세션 대조 전)
> elements: Li, C, Ag, Cu, Ni, Au, Zn, Mg, W, Sn, In, F, Te, N, P, S, Cl, Ge, La, Zr, O
> methods: —

> **저자 · 소속**: Seung-Bo Hong (공동 1) · Yerin Park (공동 1) · Jeewoo Lim\* · Jieun Lee\* · Hun-Gi Jung\*\* — KIST 에너지저장연구센터 · 경희대 화학과 (Park · Lim) · UST KIST School · 성균관대 에너지과학과 / KIST-SKKU 탄소중립연구센터 (Jung). 대표 교신 = Jung.
> **서지**: *Chem. Eng. J.* 545 (2026) 179721 · 접수 2026-05-15 · 수정 2026-07-01 · 수리 2026-07-19 · 온라인 2026-07-20 · OA CC BY 4.0 · 키워드 all-solid-state battery · sulfide solid electrolyte · anode-free · lithium deposition · interfacial engineering · 자금 NST (GTL24012-000) · NRF (RS-2025-23523434) · KIST (26E0322) · 데이터 '요청 시 제공'.
> **이 절에서의 자리**: INDEX 🌱 Li 금속 음극 · Ag/C 인터레이어 절의 둘째 field map — 첫째는 `sandoval2025_electro_chemo_mechanics_anode_free_ssb` (Perspective). 이 리뷰만의 것은 **SE 부류 표 (Table 1) + 레이더 (Fig. 4) · 셀 조건 16 행 표 (Table 2) · 분석법 절 (Fig. 8–10)** 이다. 자체 데이터는 0 이다.
> **본 그림 (2026-12-08)**: 크롭 12 장 중 그림 10 장 전부 + Table 2 이미지 (칸 대조) = 11 장 봄 · 안 본 것 = Table 1 이미지 (글 층으로 대신).

---

## 0. 이 digest 를 읽는 법

- **이 리뷰는 값 앵커가 아니다.** 숫자는 전부 1 차 논문에서 옮긴 것 ([1차]) 이거나 리뷰가 한 단순 산수 (Li 두께 환산 · (CE)^N) 다. 쓰임새는 넷 — ① 무음극 SSB 설계 전략의 **분류 지도** ② **Table 2 셀 조건 표** (어느 논문이 몇 MPa · 몇 °C · 몇 mAh cm⁻² 에서 돌렸나) ③ **분석법 지도** (무엇으로 묻힌 계면을 보나) ④ Fig. 3 의 Richards 2016 안정창 재수록.
- **읽기 축 셋** (트랙별 1저자 표기는 §15):
  ① **W_ad (DEM-DFT 점착)** — Ag–C 층 · Li–Ag 합금 · SEI 상 (Li₂S · Li₃P · LiCl) 이 Li 와 맞닿는 계면. 활성 카드 `D-2026-12-01-wad-agc-li-interfaces` 의 쌍 목록과 겹친다 (§7 · §15).
  ② **DEM** — 적층압 창 · 1 mAh cm⁻² ≈ 4.85 µm 의 부피 변화 · 박리 공극 · 압력 측정 (Fig. 10b).
  ③ **우리 DFT 기준선** — Table 1 의 황화물 '산화 안정 2.0–2.5 V' 가 어느 축인지 · 넓은 띠틈.
- ⚠ **Table 2 를 그대로 옮기지 않는다** — 별표 (*) 추정치가 섞였고 산술 점검에서 어긋나는 칸이 다섯 군데다 (§3e). SE 종류 · 양극 · 인터레이어 열도 없다.
- 우리 원고 `ahn2026_cej_agno3_pvp_li3n_anodefree` (AgNO₃–C–PVP 전환 → Ag–Li 합금 + Li₃N 계면상) 는 이 리뷰의 분류로 **§4.1 '탄소 + 이온 전도 상' × §4.2 '전환 반응'** 의 교차점에 선다 (§15 ④).

---

## 1. 한 줄 요약

**"무음극 SSB 는 Li 재고가 없어 CE · 접촉 · 박리 공극 · 적층압에 대한 여유가 거의 없다. 성패는 SE 부류의 성질 (환원 안정 · 연성 · 이온 전도) 과, Li 가 '어디에' 쌓이고 '어디서' 빠지는지를 정하는 음극 쪽 층 설계 (탄소 MIEC · 친Li 합금 씨앗 · 전환 반응 · 이중층 · SE 에서 Ag 석출) 에 달렸다."** 18 쪽 리뷰다. 고유한 것은 (a) Table 1 + Fig. 4 (SE 네 부류) (b) Table 2 (AFSSB 16 편의 셀 조건 · 성능) (c) operando / ex situ 분석법 정리 (Fig. 8–10) (d) (CE_avg)^N 벤치마크 — 80 % @ 1000 cycles → CE_avg > 99.98 % — 와 전망 (현실 적층압 창 · > 5–6 mAh cm⁻² · > 450–500 Wh kg⁻¹). 새 데이터 · 새 계산은 없다.

---

## 2. 메타 / 동기 / 질문

| 저자 | 저널 / 년 | DOI | 다룬 계 | 연구유형 |
|---|---|---|---|---|
| Hong · Park (공동 1) · Lim\* · Lee\* · Jung\*\* (KIST · 경희대 · UST · 성균관대) | *Chem. Eng. J.* 545, 179721 (2026) · OA | `10.1016/j.cej.2026.179721` | SE: LLZO · LATP · LISICON · LLTO · Li₃OCl (산화물) / LGPS · Li₆PS₅X (황화물) / Li₃MX₆ · Li₃YBr₅.₇F₀.₃ (할라이드) / PEO · PVDF · PMMA (고분자) · 음극 쪽: 탄소 · Ag–C · Sn–C · 탄소–Li₃N · Cu₂Te · AgF · Ag–ZnO · MgF₂ · Mg 입자 · Mg/W · W/Mg · In 도핑 Ag · Au–F · Ag 도핑 argyrodite | Review (Table 2 = 문헌 집계 · 별표 = 리뷰 추정) |

**동기 (p1–2 · §1)**: 흑연 LIB 는 한계에 다가섰고 Li 금속 (3860 mAh g⁻¹ · −3.04 V vs SHE) 은 덴드라이트 · 반응성 · 얇은 박 제조 문제가 있다. 무음극 ('reservoir-free' 라고도 부른다) 은 처음 셀에 Li 금속도 흑연 · Si 도 없고, Li 는 양극에서만 와서 집전체 위에 현장 석출된다 (Fig. 1). 에너지밀도와 제조 (Li 박 취급 · 적층 없음) 두 이득이 있다 (Fig. 2). 대가는 Li 재고가 없다는 것 — 작은 비효율도 수명을 크게 줄인다.

**액체 대 고체 (p2–3 · §2.2)**: 액체 무음극은 새 Li 가 계속 반응성 액체에 노출돼 SEI 성장 · dead Li 로 Li 재고가 줄어드는 게 지배적이다. 고체 무음극은 **묻힌 고체–고체 접촉**이 반응 경로를 정한다 → 접촉 손실 · 박리 공극 · 화학-역학 불안정이 지배한다. 그래서 **같은 집전체 · 씨앗이라도 액체용 전략을 고체로 그대로 못 옮긴다** (p2).

**질문**: SE 부류마다 Li 석출 거동이 어떻게 다르고, 어떤 음극 쪽 · SE 쪽 설계가 Li 석출 위치 · 형태를 다스리며, 묻힌 계면을 무엇으로 재는가.

---

## 3. 핵심 수치 ★ (이 리뷰에 인쇄된 것 + figure-read + ✎)

### 3a. 본문 인쇄 수치

| 수치 | 쪽 · 절 | 맥락 | 출처 |
|---|---|---|---|
| Li 3860 mAh g⁻¹ · −3.04 V vs SHE | p1 §1 | Li 금속 음극 | ref 3 |
| Li 부피 용량 ~2061 mAh cm⁻³ (3860 mAh g⁻¹ × 0.534 g cm⁻³) | p6 §3 | 두께 환산의 바탕 | 리뷰 산수 · ✎ 2061.2 재현 |
| **1 mAh cm⁻² ≈ 4.85 µm** (조밀 Li) | p6 §3 | 다공 · 불균일 석출이면 더 두껍다 (리뷰도 명시) | 리뷰 산수 · ✎ 4.851 µm |
| 3–5 mAh cm⁻² → 반주기당 ~15–25 µm · 고로딩 ~50 µm | p6 §3 | 두께 요동 | 리뷰 산수 · ✎ 14.6–24.3 µm · 50 µm ≈ 10.3 mAh cm⁻² |
| **(CE_avg)^N** · 80 % @ 1000 cycles → **CE_avg > 99.98 %** | p6 §3 · p16 §6 | 상용 수명 목표 | 리뷰 · ✎ 0.8^(1/1000) = 99.9777 % · 0.9998¹⁰⁰⁰ = 81.9 % |
| 적층압 2 → 10 MPa 에 최대 석출 용량 1.24 → 4.56 mAh cm⁻² | p6 §3 | Li 덮임 · 균일성 개선 동반 | ref 22 [1차] |
| 산화물 σ ≈ 10⁻⁴ S cm⁻¹ (RT) | p3 §2.3 | | ref 29 |
| 황화물 σ 최대 10⁻² S cm⁻¹ (RT) | p3 §2.3 | | ref 29 |
| 할라이드 σ ≈ 10⁻³ S cm⁻¹ (RT) · ~300 MPa 냉간 압착 → 상대밀도 94.2 % | p5 §2.3 | | ref 29 · 31 |
| PEO σ < 10⁻⁵ S cm⁻¹ (RT) | p6 §2.3 | 겔 (PVDF · PMMA) 은 가소제 · 용매 양에 따라 더 높다 | — |
| antiperovskite 녹는점 < 300 °C | p3 §2.3 | Li 금속과 밀착 계면에 유리 | ref 30 |
| cryo-FIB 단면: 1 mAh cm⁻² 석출 두께 **4.4 µm** (이론 4.9 µm) | p14 §5.2 | Li \| SE \| Mg/W–Cu | ref 61 [1차] |
| ToF-SIMS 스퍼터 시간: 맨 Ni PS₃⁻ 안정 ~40,000 s · Ag 코팅 Ni 의 Ag/계면상 경계 ~6000 s · PS₃⁻ 안정 ~26,000 s | p15 §5.2 | 계면상 두께의 대리 | ref 75 [1차] |
| Li–Ag 상 순서 (석출 중) β → γ3 → γ2 → Li₃Ag → γ1 · 준안정 γ2 → Li₃Ag + Li | p12 §5.1 | operando XRD · Ag \| LLZO \| Li | ref 70 [1차] · ⚠ LLZO 계 |
| 전망: 대부분 연구 < 3 mAh cm⁻² · 상용 > 5–6 mAh cm⁻² · 목표 > 450–500 Wh kg⁻¹ | p16 §6 | | 리뷰 주장 (인용 없음) |

### 3b. Table 1 전사 (p5 · 글 층) — 'Fig. 4 레이더의 바탕'

| 부류 | 이온 전도 (S cm⁻¹) | 산화 안정 (V vs Li/Li⁺) | 환원 안정 (V vs Li/Li⁺) | 기계 강도 | 수분 안정 |
|---|---|---|---|---|---|
| Oxide | 10⁻⁵–10⁻³ | Up to 4.5 V | Moderate (Unstable near 0 V) | High | Good |
| Sulfide | 10⁻⁴–10⁻² | 2.0–2.5 V | Moderate | Moderate | Limited |
| Halide | 10⁻⁴–10⁻³ | Up to 4.5 V | Poor (Unstable near 0 V) | Moderate | Moderate |
| Polymer | 10⁻⁸–10⁻⁴ | 3.6–4.0 V | Good (Compatible near 0 V) | Limited | Good |

- 표에 출처 번호가 없다. 머리글은 환원 안정 열에도 '(V vs. Li/Li⁺)' 를 달았지만 칸은 전부 말이다.
- 황화물 환원 칸에만 '(Unstable near 0 V)' 가 빠졌다 — 본문 (p3–5) 은 황화물이 Li₂S · Li₃P · LiX · Li–M 합금으로 **환원된다**고 적고, '열역학 예측보다 덜 심한 것은 전자 전도가 막힌 속도 장벽 · 부동태 덕' 이라고 설명한다. 즉 'Moderate' 는 **열역학 값이 아니라 속도 · 부동태 판단**이다.
- ⚠ **축이 섞였다** (§10 ②): 황화물 '2.0–2.5 V' 는 열역학 계산 창 (Richards 2016 본문의 '2–2.5 V 사이' · `richards2016_interface_stability_pseudobinary` §4) 과 맞는데, 산화물 · 할라이드 'Up to 4.5 V' 는 열역학 값이 아니다 — 같은 grand-potential 계산의 산화물 산화 한계는 2.9–4.3 V · LLZO 2.91 V 다 (`zhu2015_esw_grand_potential_origin` §3 · 소환값).

### 3c. Fig. 4 레이더 판독 (figure-read ≈ · 꼭짓점 반지름 / 바깥 고리 반지름 · 4 단계 = 0.125 · 0.375 · 0.625 · 0.875)

| 계 | 이온 전도 | 산화 안정 | 환원 안정 | 기계 강도 | 수분 안정 |
|---|---|---|---|---|---|
| (a) Oxide | 2 (0.38) | 4 (0.88) | 2 (0.38) | 4 (0.87) | 3 (0.62) |
| (b) Sulfide | 4 (0.88) | 2 (0.38) | 2 (0.38) | 2 (0.38) | 1 (0.13) |
| (c) Halide | 3 (0.63) | 4 (0.88) | 1 (0.13) | 3 (0.63) | 2 (0.38) |
| (d) Polymer | 1 (0.13) | 3 (0.63) | 4 (0.87) | 1 (0.13) | 3 (0.63) |

- 축은 눈금 없는 **4 단계 서열**이다 (값이 0.125 간격 위에 정확히 떨어진다 → 데이터가 아니라 등급).
- Table 1 의 말과 단계가 일대일이 아니다: 기계 'Moderate' = 황화물 2 · 할라이드 3 / 'Good' = 수분 3 · 고분자 환원 4. → 캡션은 'Table 1 에 바탕' 이라 했지만 **Table 1 만으로는 레이더가 재현되지 않는다** (저자 판단이 더해졌다).

### 3d. Table 2 전사 (p12 · 글 층 · 이미지로 칸 배치 확인) — "Comparison of reported cell-design parameters, cycling conditions, and electrochemical performance of representative AFSSBs" · \* = 리뷰가 원 논문 정보로 추정한 값

| Ref | 면적 용량 (mAh cm⁻²) | 양극 로딩 (mg cm⁻²) | 적층압 (MPa) | 전류밀도 (mA cm⁻²) | 전셀 수명 (잔존 %) | 전셀 CE (%) | 반쪽셀 초기 CE (%) | 반쪽셀 장기 CE (%) | T (°C) |
|---|---|---|---|---|---|---|---|---|---|
| 45 | 0.656–0.984 | 4–6\* | – | 0.066–0.098\* | 50 cycles (0.1C) | 99.83 @ 50 cycles | – | – | 55 |
| 46 | 0.15–2.0 | 3.5 | 5 | 0.2\* | (빈칸) | – | – | – | 60 |
| 17 | 6.8 | 32.38\* | 2–4 | 3.4\* | 1000 cycles (0.5C) | 99.8 @ 1000 cycles | – | – | 60 |
| 50 | 2 | – | 1 | – | 20 cycles (0.05C) | 97.1 @ 20 cycles | 65.6 (0.25 mA cm⁻²) | 97.1 @ 20 cycles (0.25 mA cm⁻²) | 80 |
| 52 | 4.26 | 1.24 | 2 | 1.41\* | 76.7 @ 400 cycles (0.33C) | 99.89 @ 400 cycles | – | – | 45 |
| 54 | 15 | – | – | 7.5 | 98 @ 6000 cycles (30C) | – | – | – | 55 |
| 55 | 1.65\* | 6–12 | 13 | 0.33\* | 80 @ 50 cycles (0.2C) | 99 @ 50 cycles | 96 (0.5 mA cm⁻²) | 99.7 @ 10 cycles (0.5 mA cm⁻²) | RT |
| 56 | 9.7 | 50 | 20 | 1 | 85.4 @ 50 cycles (0.1C) | 99.7 @ 3–50 cycles | – | 99.7 @ 250 cycles (1 mA cm⁻²) | RT |
| 57 | 3.8 | 25 | 20 | 1 | 80.8 @ 100 cycles (0.2C) | 99.5 @ 100 cycles | 92.24 (1 mA cm⁻²) | 99.27 @ 260 cycles (1 mA cm⁻²) | RT |
| 58 | 7 | 44\* | 4 | 0.7 | 81.4 @ 200 cycles (0.1C) | – | – | – | 30 |
| 59 | 2 | 17.3 | 30 | 0.5 | 80 @ 500 cycles (0.15C) | 99.9 @ 1000 cycles | – | 99.3 @ 580 cycles (0.5 mA cm⁻²) | 30 |
| 21 | 2 | 10 | 20 | 1 | 82.8 @ 150 cycles (0.5C) | – | – | 99 @ 100 cycles (1 mA cm⁻²) | RT |
| 61 | 1 | 5.2\* | 14 | 0.33\* | 76 @ 150 cycles (0.33C) | 99.96 @ 256 cycles | 72 (0.05 mA cm⁻²) | 98.83 @ 300 cycles (1 mA cm⁻²) | RT |
| 62 | 3.7 | 19.58\* | 2 | 1.11 | 71.9 @ 300 cycles (0.3C) | 99.7 @ 200 cycles | 93.7 (1 mA cm⁻²) | – | RT |
| 63 | 1.45 | 7.84\* | 30 | 1.45\* | 80.2 @ 250 cycles (1C) | 99.8 @ 250 cycles | – | – | 50 |
| 64 | 0.43–0.60\* | 2.5–3.5 | – | 0.08–0.12\* | 83.1 @ 250 cycles (0.2C) | 97.6 @ 250 cycles | – | 99.5 @ 500 cycles (0.1 mA cm⁻²) | RT |

행마다 무엇인가 (본문 · 캡션 · 참고문헌 목록으로 이 카드가 붙인 주석):

| Ref | 1 차 논문 | 설계 (리뷰 절 · 그림) |
|---|---|---|
| 45 | Chen 2020 *Nature* 578, 251 | MIEC 관 · Coble 크리프 (§4.1 · Fig. 6a) |
| 46 | Liao 2024 *J. Mater. Chem. A* 12, 5990 | 탄소 층 동역학 · 탄소 리튬화 → 핵생성 (§4.1 · Fig. 6b) |
| 17 | Lee 2020 *Nat. Energy* 5, 299 | Ag–C 복합 층 (§4.1 · Fig. 6c) |
| 50 | Park 2025 *Adv. Energy Mater.* 15, 2405129 | Ag–C 다공 층 · Ag 입경 (§4.1 · Fig. 6f) |
| 52 | Jun 2025 *Adv. Energy Mater.* 15, e02956 | 탄소/금속 이중층 ('solubility does not matter') (§4.1 · Fig. 6g · Fig. 8a) |
| 54 | Yang 2024 *ACS Nano* 18, 16842 | soft carbon–Li₃N 층 (§4.1 · Fig. 6i) |
| 55 | Wang 2023 *Adv. Mater.* 35, 2206762 | Cu 위 금속 젖음 조절 (Cu₂Te 활성화) (§4.2 · Fig. 7a) |
| 56 | Lee 2022 *Adv. Mater.* 34, 2203580 | AgF 전환 → Ag + LiF (§4.2 · Fig. 7b) |
| 57 | Sohn 2024 *Adv. Mater.* 36, 2407443 | Ag–ZnO 이중 씨앗 (§4.2 · Fig. 7c) |
| 58 | Jeon 2024 *Adv. Energy Mater.* | MgF₂ 나노점 탄소 (§4.2 · Fig. 7d · Fig. 10c,d) |
| 59 | Jun 2024 *Adv. Funct. Mater.* 34, 2310259 | Mg 입자 'breathing' 음극 (§4.2 · Fig. 7e) |
| 21 | Oh 2025 *Adv. Energy Mater.* 15, e02711 | 박막 씨앗 액체 대 고체 (§4.2 · Fig. 7f) |
| 61 | Wang 2025 *Adv. Mater.* 37, 2410948 | Mg/W 이중층 · argyrodite (§4.2 · Fig. 7g · Fig. 9b) |
| 62 | Oh 2024 *Energy Environ. Sci.* 17, 7932 | W–Mg 나노 이중층 · 저압 (§4.2 · Fig. 7h) |
| 63 | Lee 2024 *Energy Storage Mater.* 69 | In 도핑 Ag 스퍼터 층 (§4.2 · Fig. 7i) |
| 64 | Zhang 2025 *Adv. Energy Mater.* 15, e03394 | Au–F 계면 (§4.2 · Fig. 7j · 재수록 패널은 고분자 SE) |

### 3e. Table 2 산술 점검 ✎ (인쇄값만으로 — 원 논문 미확인)

비용량 = 면적 용량 ÷ 로딩 (mAh g⁻¹) · 전류 = C-rate × 면적 용량.

| Ref | 점검 | 판단 |
|---|---|---|
| 52 | 4.26 ÷ 1.24 = **3435 mAh g⁻¹** (양극으로 불가능) · 0.33C × 4.26 = 1.41 ✓ (전류 칸과 맞음) | **로딩 칸 오류 의심** — 1.24 는 본문에서 ref 22 의 2 MPa 석출 한계 (1.24 mAh cm⁻²) 로도 나오는 숫자다 |
| 54 | 15 mAh cm⁻² × 30C = 450 mA cm⁻² ≠ 7.5 · 7.5 mA cm⁻² 가 30C 면 0.25 mAh cm⁻² | **한 행에 다른 셀 조건이 섞인 것으로 보인다** (대칭 · 반쪽셀 석출량 + 전셀 율속) · 1 차 논문 제목도 'Dendrite-free all-solid-state lithium metal batteries' — 무음극 셀인지 원문 확인 필요 |
| 46 | 2.0 ÷ 3.5 = 571 mAh g⁻¹ · 전셀 성능 칸 비어 있음 | 0.15 · 0.30 · 2.0 은 Fig. 6b 의 석출 용량 표지와 같다 → **반쪽셀 석출량을 로딩과 한 줄에 둔 것** |
| 55 | 1.65\* ÷ 6 = 275 · ÷ 12 = 137 mAh g⁻¹ | 로딩 범위 아래 끝과는 안 맞는다 (추정치와 범위가 서로 안 맞음) |
| 57 · 59 | 0.2C × 3.8 = 0.76 (칸 1) · 0.15C × 2 = 0.3 (칸 0.5) | 전류 칸이 **반쪽셀 장기 CE 조건 (1 · 0.5 mA cm⁻²) 과 같다** → 전류 열에 반쪽셀 조건이 섞였다 |
| 나머지 | 17 = 210 · 45 = 164 · 56 = 194 · 58 = 159 · 21 = 200 · 61 = 192 · 62 = 189 · 63 = 185 · 64 = 172 mAh g⁻¹ · 59 = 116 · 57 = 152 | 양극 비용량 범위 안 (59 는 낮은 편) |

- **표에 SE 종류 · 양극 · 집전체 · 인터레이어 열이 없다** — SE 부류 비교를 내건 리뷰인데 Table 2 로는 부류를 가를 수 없다 (64 = 고분자 SE · 61 = argyrodite 등은 본문 · 그림으로만 안다).
- 면적 용량 ≥ 3 mAh cm⁻² 는 16 행 중 7 행 (17 · 52 · 54 · 56 · 57 · 58 · 62) · ≥ 5 는 4 행 (17 · 54 · 56 · 58) ✎ — '대부분 < 3' (p16) 과 맞다 (54 는 의심 행).
- 적층압 1–30 MPa · 온도 RT–80 °C. 탄소 계열 (45 · 46 · 17 · 50 · 52 · 54) 은 **45–80 °C**, 탄소 없는 반응형 · 이중층 (55–64 · 21) 은 **RT–50 °C** 에서 보고됐다 ✎ — §4.2 첫 문단 'reaction-driven approaches ... more robust room-temperature operation' 과 같은 방향이지만 같은 조건 대조는 아니다.

### 3f. (CE)^N 벤치마크로 Table 2 를 다시 읽기 ✎

리뷰 식: Capacity Retention = (CE_avg)^N (p6). 'Full-cell CE' 칸을 CE_avg 로 넣으면:

| Ref | 전셀 CE · 잔존 N | (CE)^N 예측 | 보고 잔존 | 읽기 |
|---|---|---|---|---|
| 56 | 99.7 % · 50 | 86.1 % | 85.4 % | **유일하게 맞는다** |
| 52 | 99.89 % · 400 | 64.4 % | 76.7 % | 보고가 더 좋다 |
| 55 | 99 % · 50 | 60.5 % | 80 % | 〃 |
| 57 | 99.5 % · 100 | 60.6 % | 80.8 % | 〃 |
| 59 | 99.9 % · 500 | 60.6 % | 80 % | 〃 |
| 62 | 99.7 % · 300 | 40.6 % | 71.9 % | 〃 |
| 63 | 99.8 % · 250 | 60.6 % | 80.2 % | 〃 |
| 64 | 97.6 % · 250 | 0.2 % | 83.1 % | 〃 (극단) |
| 61 | 99.96 % · 150 | 94.2 % | 76 % | **보고가 더 나쁘다** → Li 재고 아닌 열화 (양극 · 저항) |
| 17 | 99.8 % · 1000 | 13.5 % | (잔존 % 없음) | — |

- 대부분 **보고 잔존 > (CE)^N** 이다 → 칸의 CE 를 Li 재고 손실률로 읽으면 안 된다. 이유 후보 셋 (✎ 해석 · 원 논문 미확인):
  ① **숨은 Li 재고** — 양극 첫 사이클 비가역 용량만큼 첫 방전 뒤 음극 쪽에 Li 가 남아 (리튬화된 층 · 합금 포함) 손실을 한동안 메운다.
  ② **전셀 CE 의 손실이 Li 재고 손실만이 아니다** — 양극 쪽 SE 산화 · CEI 형성 전하는 충전 용량을 늘려 CE 를 깎지만 음극 Li 재고는 쓰지 않는다. 우리 grand-potential 로는 우리 셀 창 (2.5–4.25 V) 전체가 황화물의 열역학적 산화 구간이다 (CLAUDE.md 양극 쪽 규율 · 값은 `db/properties/oxidation_stability.json` 위치만) — 이 전하가 무음극 전셀 CE 에 섞인다.
  ③ 칸 값이 평균이 아니라 특정 사이클 · 구간 값 ('@ N cycles').
  리뷰는 ① · ② 를 말하지 않는다 (§10 ⑥).
- 99.98 % 를 넘는 행은 없다 (최고 99.96 % · ref 61).
- 같은 절의 이웃 리뷰 `sandoval2025_electro_chemo_mechanics_anode_free_ssb` 는 'CE > 99.95 % for 1,000 cycles' 를 쓴다 — 0.9995¹⁰⁰⁰ = 60.6 % ✎ (그 digest §13-7 도 80 % 면 99.978 % 필요라고 적었다). **두 리뷰의 문턱 차이는 수명 끝 기준 차이다.**

### 3g. Fig. 2 에너지밀도 (Heubner 2021 [14] 재수록 · 그림에 인쇄된 숫자)

| 셀 | Wh kg⁻¹ | Wh L⁻¹ |
|---|---|---|
| LIB | 277 | 751 |
| SSB (흑연 등 음극 있는 고체) | 266 | 751 |
| LMB (Li 금속 · 액체) | 406 | 1197 |
| LMSSB (Li 금속 · 고체) | 393 | 1197 |
| AFLMB (무음극 · 액체 — 캡션은 'AFALMB' 로 오기) | 423 | 1514 |
| AFSSB (무음극 · 고체) | 408 | 1514 |

✎ AFSSB / LMSSB = **+3.8 % Wh kg⁻¹ · +26.5 % Wh L⁻¹** · AFSSB / SSB = +53 % · +102 % · AFSSB / AFLMB = 0.965 (무게) · 1.00 (부피). → Li 금속 고체 대비 무음극의 이득은 **주로 부피**다 (이웃 리뷰 sandoval2025 SI 도 +19 % Wh L⁻¹ · +3 % Wh kg⁻¹). 가정 셀 (2021) 의 산정이고 이 리뷰가 다시 계산한 것은 아니다.

### 3h. 그림 판독값 모음 (figure-read ≈ · 패널 확대 · 픽셀)

| 패널 | 판독 | 방법 |
|---|---|---|
| Fig. 3 안정창 (Richards 2016 재수록) | Li₆PS₅Cl 2.07–2.31 · Li₄SnS₄ 1.93–2.34 · LGPS 2.07–2.40 · Li₃PS₄ 2.07–2.56 · Li₂S 0–2.32 · Li₃N 0–0.56 · Li₂O 0–3.10 V | 축 0–7 V 프레임 · 209.4 px/V · 막대 끝 픽셀 · `richards2016_…` digest 의 원 그림 픽셀 정량과 ±0.02 V 안 |
| Fig. 3 σ (Bachman 2016 재수록) | argyrodite 맨 위 Li₆PS₅Br ~10⁻² · Li₆PS₅Cl ~10⁻³ · Li₆PO₅Cl ~10⁻¹⁰ · 옛 할라이드 (Li₂CdCl₄ 등) ~10⁻⁶–10⁻⁸ · 1 M LiPF₆ EC:DMC 기준선 ~10⁻² S cm⁻¹ | 로그 축 눈금 읽기 |
| Fig. 6b | 탄소 곡선 0.6 → 0 V 경사 · Q_Lith+SEI ≈ 0.15 mAh cm⁻² · 석출 표지 0.15 · 0.30 · 2.0 mAh cm⁻² · 탄소 없음 = 곧장 핵생성 | 확대 |
| Fig. 6f | Ag 50 nm 대 200 nm · σxx · σyy 색막대 +100 ~ −300 MPa | 확대 |
| Fig. 7a | Cu₂Te → Li₂Te + 2 Cu 활성화 평탄 ≈ 1.3–1.4 V · ≈ 0.05 mAh cm⁻² · 석출 ≈ 1.0 → 박리 ≈ 1.0 mAh cm⁻² | 확대 |
| Fig. 7i | In-rich 'Failure at 223th cycle' · Ag-rich 'Stable over 380 cycles' (1 mA cm⁻² · 2 mAh cm⁻²) · 막대 수명 In ≈ 60 · Ag ≈ 125 · In-rich ≈ 220 · Ag-rich ≈ 375 (하한) | 확대 · 막대 높이 |
| Fig. 8e | Cu 박리 쪽 둘째 반원 Z′ ≈ 30–52 Ω cm² · Ag ≈ 29.8–35 Ω cm² | Nyquist 축 읽기 |
| Fig. 9e | 계면상 두께 ∝ t^0.5 · 20 h^0.5 (400 h) 에서 Ni ≈ 520 · Ag ≈ 300 · Si ≈ 210 · Al ≈ 140 nm | 확대 · 직선 끝 |
| Fig. 10a | 기공률 Mg 28 % 대 MXene/Mg 6 % (패널 인쇄) | — |
| Fig. 10b | 1.0 mAh cm⁻² 에서 압력 변화 AgC010 ≈ 0.069 MPa (≈ 0.65 부터 평탄) · AgC030 봉우리 ≈ 0.035 → ≈ 0.026 · AgC150 봉우리 ≈ 0.023 (≈ 0.33 mAh cm⁻²) → ≈ 0.013 MPa | 2 배 확대 · 축 읽기 |

---

## 4. 절별 상세 — 원문 순서로 (그림 실독 포함) ★

### 4.1 §1 서론 (p1–2) · `Fig. 1`

- LIB 시장 확장 → 흑연 음극의 한계 → Li 금속 (이론 용량 · 최저 전위) → 덴드라이트 · 전해질 소모 · 급사 (refs 4 · 5) + Li 금속 취급 (산화 방지 · 연성이라 얇은 박이 어렵다 · ref 6) + 과잉 음극의 질량 · 부피 벌점.
- 무음극 (refs 7–12): 처음에 벌크 Li 0 · 흑연 · Si 0 · Li 는 양극에서만 → 집전체 위 현장 석출 (`Fig. 1`) · 에너지밀도와 제조 이득 (`Fig. 2` · ref 13). 문제는 덴드라이트 (refs 15 · 16) 와 Li 재고 없음 → CE 가 결정적. 고체로 바꾸면 용매 부반응은 없어지지만 계면 환원 · 결함 따라 자라는 Li · 접촉 손실이 남는다 (ref 20).
- **`Fig. 1` (본 그림)**: 네 장면 — 처음 (Cathode / Solid Electrolyte / Current Collector) → Plating (집전체 위 주황 'Li deposits' 층) → Stripping (남은 Li 알갱이 + SE 쪽으로 뻗은 주황 줄) → Cycling (SE 아래쪽 입자들이 벌어지고 그 사이 Li 조각). 숫자 없는 도식이다. 마지막 장면은 '사이클 뒤 SE 아래층의 파괴 · Li 침투' 를 그렸다.

### 4.2 §2.1–2.2 장점 · 액체 대 고체 (p2–3) · `Fig. 2` · `Fig. 3`

- §2.1: 음극이 '미리 만든 재료' 에서 '운전 중 생기고 바뀌는 반응 계면' 으로 바뀐다 (p2). 얇은 Li 박은 적층 때 달라붙고 주름진다.
- §2.2 액체 쪽 세 전략 (`Fig. 3` 위쪽 · 캡션 refs 23–25): ① 인공 계면층 — 예: **AgNO₃ 를 넣은 고분자 보호층** 이 Li–Ag 합금으로 고른 핵생성을, NO₃⁻ 유래 무기 SEI 로 가역성을 준다 (ref 23 · Ban 2025) ② 집전체 개질 (ref 24) ③ 전해액 설계 — 이온성 액체 첨가제가 LiF · Li₃N 풍부 계면상 (ref 25). 그래도 새 Li 가 계속 노출돼 SEI 성장 · dead Li → Li 재고 유지가 수명을 정한다.
- 고체 쪽 (`Fig. 3` 아래쪽 · refs 26 · 27): 이온 전도 · Li 에 대한 환원 안정 · 계면 정합 · 화학-역학 강건성이 석출 거동을 정한다 — 전도 부족 → 불균일 Li⁺ 흐름 · 국부 석출 / 환원 불안정 → 저항성 계면상 / 정합 · 강건성 부족 → 접촉 손실 · 공극 → 전류 불균일 증폭 (p2–3).
- **`Fig. 3` (본 그림 · 확대)**: 위는 액체 무음극의 세 전략 그림 (refs 23–25), 아래는 고체 쪽 두 그림 — Bachman 2016 σ 비교 (온도 대 log σ · 여러 SE 부류 · 액체 기준선) 와 Richards 2016 안정창 막대 (Li 이원 화합물 · 황화물 · 산화물 · 할라이드 계). 판독은 §3h. ⚠ σ 패널의 할라이드는 **옛 세대** (Li₂CdCl₄ 등 ~10⁻⁶–10⁻⁸ S cm⁻¹) 라 Table 1 의 할라이드 10⁻⁴–10⁻³ (Li₃MX₆) 와 다른 물질군이다.

### 4.3 §2.3 SE 부류 (p3–6) · `Table 1` · `Fig. 4`

- **산화물** (LLZO · LATP · LISICON · LLTO · Li₃OCl): 높은 산화 안정 · σ ≈ 10⁻⁴ · 높은 강성 · 전단 탄성률로 덴드라이트 억제에 도움. 그러나 단단하고 부서지기 쉬워 고온 소결이 필요하고 **Li 젖음이 나빠** 계면에 미세 공극 · 틈 → 국부 전류 집중 → 불균일 석출 · 단락. 일부는 환원 불안정 (LATP 의 Ti 가 Li 와 닿으면 계속 분해). antiperovskite 는 Li 와 안정 계면 · 녹는점 < 300 °C 로 밀착 유리 (ref 30). 무음극에서는 강성의 이득보다 계면 저항 · 젖음 · 정합 부족이 만든 '이산 접촉 영역' 의 전류 집중이 문제다.
- **황화물** (LGPS · Li₆PS₅X): σ 최대 10⁻² · 연성이라 가벼운 냉간 압착으로도 밀착. 단점은 좁은 전기화학 창 — 산화 (S · 폴리설파이드 · 인황화물) · 환원 (Li₂S · Li₃P · 할로겐화 Li · Li–M (M = Ge · Sn) 합금). 산물 대부분은 이온 전도가 낮아 저항을 키우고, **합금은 MIEC 라 단락을 부를 수 있다.** 그러나 전자 전도가 막히면 속도 장벽으로 준안정 · Li 계면상이 부동태로 작동해 오래 돈다 (p3–5). 수분에 민감 (H₂S). 무음극에는 높은 σ 와 연성이 유리하지만 분해 산물이 Li⁺ 길을 끊어 불균일 석출 · 전류 집중을 만든다 → 황화물 AFSSB 에 계면 공학 연구가 몰렸다.
- **할라이드** (Li₃MX₆ · M = Y · Er · In · Sc · Zr · X = F · Cl · Br · I): 황화물보다 높은 산화 안정 · 비슷한 연성 · σ ≈ 10⁻³ · ~300 MPa 냉간 압착 상대밀도 94.2 % (ref 31) · 수화상은 가벼운 열처리로 되돌릴 수 있다. 핵심 약점은 **Li 에 대한 환원** — MIEC 계면상이 사이클마다 두꺼워진다 → Li 와 사이에 안정 층을 끼우거나 부분 불소화 (Li₃YBr₅.₇F₀.₃ · ref 32). 결함을 따라 들어간 Li 가 할라이드와 닿으면 전자 전도 산물이 새 계면에서 자라는 **자기 증폭 열화**.
- **고분자 · 겔** (PEO · PVDF · PMMA): 유연 · 정합 계면. PEO σ < 10⁻⁵ (RT). Tg 낮추기 · MOF · 무기 충전재 · 활성 충전재 (refs 33–35). 낮은 σ → 불균일 Li⁺ · 전류 집중 · 낮은 강성 → 쌓인 Li 의 침투를 못 막는다.
- 결론 (p6): 환원 안정 · 산화 안정 · 정합 · 제조성을 한꺼번에 최대로 하는 부류는 없다 → SE 마다 맞는 계면 공학을 짝지어야 한다.
- **`Fig. 4` (본 그림 · 픽셀 측정)**: 레이더 넷 (a 산화물 · b 황화물 · c 할라이드 · d 고분자), 축 다섯 (Ionic conductivity · Oxidative stability · Reductive stability · Mechanical strength · Moisture stability). 판독 · 비일관성은 §3c.

### 4.4 §3 실패 기전 (p6–7) · `Fig. 5`

- Li 금속 전지의 문제 (덴드라이트 · SE 열화 · 화학-역학 파괴) 를 공유하되 **Li 과잉이 없어 강화된다**: 비가역 손실이 곧 용량 손실.
- **CE 벤치마크**: (CE_avg)^N · 80 % @ 1000 → CE_avg > 99.98 %. CE 손실원 = SE 환원 · 불균일 석출/박리로 생긴 전기적으로 고립된 dead Li · 응력 누적으로 인한 Li \| SE 접촉 손실 (refs 36–38).
- **SE 안정성**: 낮은 전위에서 열역학적으로 불안정한 SE 가 많다 → 계면상. 일부는 전자 전도가 낮아 속도론적으로 부동태지만 부서지기 쉽고 저항성 → 임피던스 ↑ · Li⁺ 흐름 불균일. 환원 가능한 금속 · 준금속 원소를 품은 SE 는 MIEC 상을 만들어 분해가 계속된다 (ref 39).
- **덴드라이트**: 집전체의 나쁜 Li 젖음 · 높은 핵생성 장벽 → 공간적으로 불균일한 핵 → 전류 집중 · 과전압 ↑ → SE 침투 (ref 40). **SE 강성만으로는 부족** — 결함 · 계면 공극 · 응력 집중이 길이 된다.
- **깊은 박리**: 석출 Li 를 다 쓰면 맨 집전체가 다시 드러난다 → 다음 석출이 화학적 · 지형적으로 불균일한 새 표면에서 시작 → 재핵생성이 표면을 거칠게 하고 고립 Li · 불균일 계면상. 대책 = 집전체 표면 공학 · 친Li 씨앗층 · 3D 집전체 · **완전 박리를 막는 운전 창** (p6).
- **부피 변화**: 1 mAh cm⁻² ≈ 4.85 µm · 3–5 mAh cm⁻² → 15–25 µm / 반주기 · 고로딩 ~50 µm. 고전류 박리에서 Li 가 크리프 · 확산으로 채워지는 것보다 빨리 빠지면 계면 공극 · 박리 (`Fig. 5a` · ref 41). 공극이 쌓이면 남은 접촉점에 전류가 몰려 다음 석출에서 덴드라이트.
- **적층압**: 적정 범위에서 Li 크리프 · 균일 석출 · 접촉 면적 ↑ — 2 → 10 MPa 에 최대 석출 용량 1.24 → 4.56 mAh cm⁻² (ref 22). 부족 · 불균일 → 공극 · 전류 집중 · 과다 → SE 응력 · 균열 · Li 필라멘트 (이 영역에선 접촉 손실이 아니라 **압력 유발 기계 파괴**가 지배) (refs 42 · 43). 압력은 **공학 부담**이기도 하다 — 무거운 하드웨어가 에너지밀도 이득을 깎고, 대면적 셀의 압력 기울기가 응력 · 전류를 국부화한다 → 목표는 '현실 압력 창 + 공간적으로 고른 압력' 이지 '높은 압력으로 계면 불안정을 덮기' 가 아니다 (p7).
- **`Fig. 5` (본 그림)**: (a) 저전류 균일 박리 대 고전류 불균일 박리 — 공극이 Li⁺ 길을 막고 국부 전류를 키워 다음 석출의 덴드라이트로 · SE 균열 삽입도 (ref 41) (b) 저압 대 적정압 석출 — 크리프로 공극이 닫힌다 (ref 41) (c) 집전체 \| SE 계면의 사이클 진화 — 처음 → 석출 → 박리 공극 → 다음 석출 덴드라이트 (ref 44). 전부 도식 · 숫자 없음.

### 4.5 §4.1 탄소 층 (p7–9) · `Fig. 6` (손 크롭)

- 탄소는 전자 전도뿐 아니라 특정 조건에서 Li⁺ 를 통과시킨다 — 결정립계 · 계면 길을 따른 **Coble 크리프 유사** 확산 (`Fig. 6a` · ref 45).
- 전기화학 분석: Li 금속 핵생성 전에 **탄소가 먼저 리튬화**된다 (`Fig. 6b` · ref 46) → 맨 집전체 (곧장 핵생성) 와 반응 경로가 다르고 SE \| 전극 계면의 급격한 반응을 누그러뜨린다. 리튬화된 탄소는 MIEC 층 → Li 재분배 → 석출 자리가 **탄소 \| 집전체 계면 쪽으로** 옮겨갈 수 있다 (ref 47). 자리는 입경 · 기공 · 두께 · 적층압 · 접촉에 따라 다르다. **탄소만으로는 대개 부족** — 친Li 금속이 필요하다.
- **Ag–C** (`Fig. 6c` · ref 17): Ag 가 Li–Ag 합금으로 핵생성 장벽을 낮추고 석출을 집전체 쪽으로 이끈다 → 조밀 · 균일. Ag 는 사이클 중 **재분배** — 처음 Li–Ag 합금 → 집전체 쪽으로 이동 → Ag–C 층 \| 집전체 계면에서 계속 핵생성을 매개.
- 기전 (`Fig. 6d` · ref 48 · 제1원리 + 연속체 전기-화학-역학 모델): Ag 는 넓은 조성 범위에서 **양의 리튬화 전위** → Li 금속 핵생성 전에 합금으로 Li 를 받는다. 첫 석출에서 탄소가 리튬화돼 Li⁺ 수송이 열리고 → Li 가 Ag 입자로 가 합금 → 나중에 Li 가 **밀려나와** 균일 석출. Li–Ag 합금 = 에너지적으로 유리한 핵 자리 → 핵생성 과전압 ↓.
- 구조 변수: 작은 기공 → Coble 크리프 수송이 고르게 → 균일 분포 (`Fig. 6e` · ref 49). 작은 Ag 입자 → 핵 자리 밀도 ↑ → 균일 · 큰 입자 → 국부 성장 (`Fig. 6f` · ref 50). Ag 균일 분산이 실용 과제 → 탄소 표면에 Ag 를 직접 코팅 (ref 51).
- 다른 금속–탄소: **분리 층 배치** — 탄소 / 금속 이중층이면 Li 가 미리 정한 탄소–금속 계면에 쌓여 용해도가 낮은 금속도 쓸 수 있다 (`Fig. 6g` · ref 52 · '친Li 성질뿐 아니라 자라는 Li 와의 접촉 정도가 중요'). **Sn–C 이중층**은 Li 를 Sn 쪽으로 이끌고 탄소가 SE 쪽 덴드라이트를 막는 물리 장벽 → 핵생성 제어와 덴드라이트 억제를 분리 (`Fig. 6h` · ref 53). **복합**: soft carbon 에 Li₃N → 리튬화되면 리튬화 탄소 (전자) + Li₃N (이온) 의 혼합 전도망 → 석출이 SE 계면이 아니라 층 안에서 (`Fig. 6i` · ref 54).
- 종합 (p9): 탄소 층은 ① Li⁺ 흐름 균일화 ② 석출 · 고갈 영역을 SE 접촉면에서 떼어 놓기 (박리 공극이 SE \| 층 접촉에서 멀어진다) ③ 친Li 금속 · 이온 전도 상을 넣으면 핵 자리 유지 · 층 안 Li⁺ 수송 → 접촉 손실형 열화를 줄인다.
- **`Fig. 6` (본 그림 · 손 크롭 · b · e 확대)**: 세 색 상자 — 'Carbon-mediated Li Transport' (a · b) · 'Carbon–Ag Synergistic Li Deposition' (c–f) · 'Diverse Carbon–Metal Interlayers' (g–i).
  (a) MIEC 관 도식 — 관 벽이 전자 · Li 전도 · 친Li, 계면 확산 두께 δ_interface = 2 Å 표기, 'ELI' 결합 상 (리뷰 안에 정의 없음).
  (b) 석출 용량 대 전압 — 탄소 있음 (0.6 → 0 V 경사 · Q_Lith+SEI ≈ 0.15 mAh cm⁻² · figure-read) 대 탄소 없음 (곧장 핵생성) · 0.15 · 0.30 · 2.0 mAh cm⁻² 단면 도식 · 전류 분해 i_ion = i_SEI + i_Carbon lithiate + i_nucleation + i_Li growth.
  (c) Ag–C 층 무음극 파우치 — 0.6 Ah 시제품 (112 × 67 mm) · WIP 표기.
  (d) 탄소 리튬화 → Li–Ag 합금 → Li 석출의 단계 도식 (ref 48).
  (e) 큰 기공 = Li 가 탄소 \| SE 사이에 · 작은 기공 = Li 가 탄소 층 너머 (집전체 쪽) — '확산 Coble 크리프' 표기 (도식).
  (f) Ag 50 nm 대 200 nm 층의 응력 지도 — σxx · σyy 색막대 +100 ~ −300 MPa (figure-read · 원 논문 ref 50 의 모델 출력).
  (g) 탄소 / 금속 배치 여러 개 · (h) Sn–C 이중층 · (i) 탄소–Li₃N 층의 리튬화 뒤 혼합 전도망.

### 4.6 §4.2 합금 · 전환 화학 (p9–11) · `Fig. 7`

- 방향 전환: 탄소 없는 금속 · 화합물 설계 → **상온 운전에 더 강하다** 는 것이 장점으로 제시된다 (p9).
- 집전체 표면 개질 (`Fig. 7a` · ref 55): Cu 위 친Li 코팅이 첫 활성화에서 'stable Li–metal alloy compounds' 를 만들어 핵생성 · SE 접촉 개선 (operando · post-mortem 이 공극 억제를 시사). ⚠ 패널은 **Cu₂Te → Li₂Te + 2 Cu** (전환 · 텔루라이드) 다 — 합금이 아니다 (§10 ⑫).
- **전환형 나노입자**: AgF → Ag + LiF → Li–Ag 합금 (`Fig. 7b` · ref 56). 현장 생성 Ag = 분산 합금 자리 (핵생성 과전압 ↓) · LiF = 계면에 남아 SE 부반응 억제 · Ag 응집 억제. **Ag–ZnO 이중 씨앗** (`Fig. 7c` · ref 57): ZnO 가 높은 전위에서 전환 · 합금, Ag 는 낮은 전위에서 합금 → 넓은 전위 창에 걸친 다단 리튬화 → 층 안 Li 확산 ↑ · 탈리튬화 때 Ag 가 Zn 을 만나 연성 Ag–Zn 합금 → 공극 ↓.
- **Mg 계**: MgF₂ 장식 탄소 → 전환으로 Mg–Li 합금 + LiF · 나노 분산이 국부 반응 자리를 없앤다 (`Fig. 7d` · ref 58). Mg 대 Ag 직접 비교 — Ag–Li 상의 빠른 합금 · 수송은 SE 근처 균일 리튬화 · 석출, Mg–Li 의 느린 수송은 농도 기울기로 Li 를 입자 안쪽으로 → Mg 입자층의 가역 부피 팽창 · 수축 (`Fig. 7e` · ref 59). 2 차 금속 (Ag · Sn) 을 넣으면 Ag 는 Li–Mg 안 Li 재분배, Sn 은 움직이지 않는 금속간 화합물 = 내부 핵 앵커 (ref 60).
- **스퍼터 금속층**: 연속 · 미리 정한 핵생성 계면. 효과는 전해질 환경에 크게 의존 (`Fig. 7f` · ref 21) — 액체는 새 Li 의 반복 노출로 씨앗 이득이 줄고, 고체는 전해질 침투가 없어 씨앗 고유 성질 (친Li · 강성 · 화학 안정) 이 더 결정적.
- **이중층**: **Mg–W** — SE 옆 친Li Mg 가 균일 핵 · 정합 성장, 불활성 W 아래층이 Cu 집전체와 황화물 SE 의 반응을 막는다 (`Fig. 7g` · ref 61). **W–Mg (뒤집은 배치)** — SE 쪽 소Li W 가 SE 계면 석출을 막고 Li 는 아주 얇은 W 를 확산해 아래 Mg 와 합금 (`Fig. 7h` · ref 62). 반대 적층이지만 둘 다 '합금 계면 + 석출 차단층' 으로 자리를 지정한다.
- **조성 설계 스퍼터층**: In 도핑 Ag — Ag = 친Li 틀, 소량 In 이 조밀 Li–Ag–In 합금 → 단일 금속보다 긴 수명 (`Fig. 7i` · ref 63). **Au–F** — F 가 Au 표면 전자 구조를 바꿔 Li–Au 상호작용을 약하게 · Li 표면 확산 장벽을 낮춰 핵생성 뒤 옆으로 퍼짐 → 국부 응집 대신 균일 성장 (`Fig. 7j` · ref 64).
- 종합 (p11): 합금 · 전환이 친Li 금속 영역 · 합금상 · 무기 계면상을 만들어 국부 핵 장벽 ↓ · 분산 활성 자리 · 부반응 제한 · 이중층이 반응 영역 지정 · 가역 합금 · 연성 · 부피 완충 상이 박리 공극을 줄인다.
- **`Fig. 7` (본 그림 · a · i 확대)**: (a) Cu₂Te 활성화 → 석출 → 박리 전압 곡선 + 계면 진화 (판독 §3h) (b) AgF 전환 도식 (c) Ag–ZnO 이중 씨앗 단계 (d) MgF₂/탄소 (e) Mg 입자 안 농도 기울기 · 'breathing' (f) 액체 대 고체 박막 씨앗 — **고체 갈래 끝에 'Short-circuit' 표기가 있다** (본문은 이 결과를 말하지 않는다) (g) Mg–W (h) W–Mg (i) In · Ag · In-rich · Ag-rich 층 수명 막대 + 'Failure at 223th cycle' 대 'Stable over 380 cycles' (j) Au 위 Stranski–Krastanov 성장 대 F–Au 위 층상 성장 · 재수록 패널의 셀은 고분자 SE.

### 4.7 §4.3 SE 쪽 공학 (p11) + `Table 2`

- SE 자체가 석출 제어 플랫폼: **Ag 도핑 argyrodite + 무도핑 argyrodite 이중층** (ref 65 · `choi2025_silver_exsolution_argyrodite_anode_free`). 충전 중 Ag⁺ 가 도핑 층에서 전기화학적으로 **빠져나와 (exsolution)** 전해질 안 결정립계 · 기공 표면에 나노 Ag → Li 와 합금 · 핵 자리 → **전해질 아래쪽에** 석출. 친Li 자리를 미리 넣는 게 아니라 운전 중 현장 생성. 박리 때 Ag 재분배가 접촉 유지를 돕는다. → 앞으로는 전극 · 전해질 공학을 함께.
- Table 2 를 이 자리에서 소개한다 (전사 · 점검 §3d–3f). 그림 없음.

### 4.8 §5 · §5.1 operando · in situ (p11–12) · `Fig. 8`

- 왜 operando 인가: 반응이 묻힌 고체–고체 계면에서 일어나고, Li · 황화물 · 일부 할라이드는 공기 · 수분에 민감 — 분해 · 이송 · 시편 준비 중 잠깐 노출도 표면을 바꾼다. 셀을 멈추고 압력을 풀고 자르면 응력이 재분배돼 **인공 공극 · 균열**이 생길 수 있다 → post-mortem 이 그 전기화학 상태를 대표하지 못할 수 있다.
- 용어: **in situ** = 통제 조건 (중단 가능) · **operando** = 운전 중 실시간 · 전압 · 전류 · 임피던스와 직접 대응. 광학 · 전자 영상 · 탐침 · 중성자/X선 산란 · 분광 · 자기 공명 · 진동 분광이 쓰였고, 압력 유지 · 기밀 · 탐침 기하와 맞는 특수 셀이 필요하다.
- operando 광학 (`Fig. 8a` · ref 52): 투명 유리창 가압 셀 — Ag · Zn 을 넣은 탄소가 탄소만보다 고르게 핵생성.
- operando SEM (`Fig. 8b` · ref 70 · LLZO 셀): Cu = 불균일 Li 기둥 + 계면 공극 · Au = 비가역 부풂 · Ag = 고른 Li–Ag 합금 덩어리 · Zn = 수직 수염 → 전기적 고립 dead Li.
- operando XRD (`Fig. 8c` · 같은 논문): Ag 리튬화 β → γ3 → γ2 → Li₃Ag → γ1 · 준안정 γ2 가 Li₃Ag + 금속 Li 로 갈라져 열역학적으로 더 안정한 두 상 상태로.
- operando XPS (`Fig. 8d` · ref 71): 전자총을 SE 표면에 쏘는 **가상 전극**으로 물리적 음극 없이 환원을 흉내 — LPSCl SEI = Li₂S + Li₃P + **LiCl (전자 절연 성분 · 분해 억제)** · LGPS = Li₂S + Li₃P + **전자 전도 Li–Ge** → 계속 분해.
- in situ EIS (`Fig. 8e` · ref 72): LPSCl AFSSB 박리 끝 접촉 손실 시작을 잡는다 — 맨 Cu 는 박리 중 반원 둘 (전극 \| LPSCl 접촉 손실이 만드는 **전류 수축 저항**) · Ag · Au 층이면 이 특징이 억제된다.
- **`Fig. 8` (본 그림 · d · e 확대)**: (a) 3000 · 6000 · 12000 s 석출 시간의 광학 영상 (탄소만 · Ag–C · Zn–C) (b) Cu · Au · Ag · Zn 층 \| LLZO \| Li 의 처음 · EoLP · EoLS SEM (c) operando XRD 등고 — **캡션이 말한 충방전 삽입 곡선이 재수록에 안 보인다** (d) LPSCl · LGPS 의 S 2p · P 2p · Cl 2p · Li 1s (LGPS 는 Ge) 시간별 맞춤 — **LPSCl 범례에 LiCl 성분이 따로 없다** (Cl 2p 는 LPSCl 하나로 맞추고 60 min 에 Cl 2p 가 거의 사라짐 · Li 1s 60 min 에 Li 금속 + 플라즈몬) · LGPS 쪽은 환원 Ge · Ge⁰ 성분 (e) Nyquist — **패널에는 Cu 와 Ag 만** 있다 (캡션은 'Ag or Au'). 판독 §3h.

### 4.9 §5.2 ex situ (p12–15) · `Fig. 9`

- ex situ 는 실시간 탐침보다 공간 분해능 · 화학 감도 · 3D 정보가 낫다. 계면 상태 보존을 위해 **cryo** 접근이 늘고 있다. 정보 종류로 나누면 단면 미세구조 · 국부 형태 / 나노 계면상 구조 · 결정학 / 3D 메소 공극 · 접촉 손실 / 계면상 산물 · 조성 기울기 화학 지도.
- cryo-TEM (`Fig. 9a` · ref 73): Cu = 불규칙 · 이끼 · 덴드라이트 Li · Ni = 비교적 고른 성긴 막 · Au = LiAu 합금층이 먼저 · 그 위 돔 모양 Li 의 두 층 구조.
- cryo-FIB SEM + EDXS (`Fig. 9b` · ref 61): Li \| SE \| Mg/W–Cu 셀 · 1 mAh cm⁻² 석출 두께 4.4 µm (이론 4.9 µm 와 'comparable').
- 방사광 μCT (`Fig. 9c` · ref 72): FIB 는 고분해 국부, μCT 는 큰 부피의 메소 형태를 비파괴로 — 맨 Cu = 매우 불균일 Li · 불완전 덮임 · **SE 균열 안으로 자라는 Li** · Ag 코팅 Cu = 고른 두께 · SE 침투 없음.
- EBSD (`Fig. 9d` · ref 74): 석출 Li 결정립 크기 · 방위 — Cu 위 = 뚜렷한 주상 · Ag · Au 층 위 = 대체로 더 작은 결정립 · 덜 주상 · 등축 쪽.
- ToF-SIMS 깊이 분석 (`Fig. 9e` · ref 75): LiS⁻ · LiP₂⁻ · LiCl⁻ = 계면상 조각 · PS₃⁻ = 벌크 SE. 맨 Ni — PS₃⁻ 가 ~40,000 s 에 안정 (두꺼운 계면상) · 그 안에서 LiS⁻ 는 줄고 LiP₂⁻ · LiCl⁻ 는 늘다 안정 → **Li₂S 풍부 영역 + Li₃P/LiCl 풍부 영역의 불균일 계면상**. Ag 코팅 Ni — Ag/계면상 경계 ~6000 s · PS₃⁻ ~26,000 s → 더 얇고 고른 계면상.
- **`Fig. 9` (본 그림 · d · e 확대)**: (a) Cu · Ni · Au cryo-TEM (b) 1 mAh cm⁻² 석출 · 0.2 V 까지 용해 뒤 단면 · EDXS (c) 맨 Cu 대 Ag 코팅 재구성 단면 · Li/LPSCl 계면 하위 부피 3D (d) Cu · Au · Ag 단면 IPF 지도 — **축척 막대가 다르다** (Cu 100 µm · Au/Ag 200 µm) · 큰 결정립 폭 Au ≈ 40–110 µm 대 Cu ≈ 35–45 µm (figure-read) — '더 작은 결정립' 은 패널로 확인이 안 된다 (Ag/Au 위 표면 쪽 미세 결정 껍질은 보인다) (e) 깊이 분석 + 3D 재구성 · **원 패널은 Ni · Ag · Si · Al 네 집전체의 √t 성장 그래프** (판독 §3h) · '100 nm alloy layer' · LiIn 상대극 · 'SSB stack after 400 h CTTA' 표기 — 본문은 Ni 대 Ag 만 말한다.

### 4.10 §5.3 실패 기전 판별 (p15–16) · `Fig. 10`

- 같은 용량 감소 · 임피던스 증가가 다른 계면 과정 (공극 · 필라멘트 · 계면 분해 · 압력 유발 기계 파괴) 에서 올 수 있다 → 지배 기전을 가려야 해석이 된다.
- 공극 · 접촉: operando X선 단층 · 중성자 영상 · cryo 현미경 — 3D XRM 으로 복합전극 안 공극 · 접촉 손실 (`Fig. 10a` · ref 76). 덴드라이트: 3D 영상으로 Li 가 음극 쪽 계면에 머무는지 SE 의 결함 · 균열 · 입계로 들어가는지.
- 응력 · 압력: **pressiometry** — 사이클 중 압력 변화를 석출 형태와 대응 · 국부 수직 성장 대 고른 옆 성장의 간접 단서 (`Fig. 10b` · ref 77 · 이 리뷰 저자의 자기 인용).
- 화학: operando XPS · post-mortem ToF-SIMS · TEM · 화학 지도 (`Fig. 10c,d` · ref 58) — 분해 산물 · 조성 기울기 · 전자 전도 / 저항성 계면상 성분.
- 결론: 과정이 동시에 진행되므로 구조 · 화학 · 전기화학 · 역학 탐침을 묶은 다중 모드가 필수.
- **`Fig. 10` (본 그림 · b 2 배 확대)**: (a) Mg 대 MXene/Mg 전극 XRM — 기공률 28 % 대 6 % (인쇄) (b) 압력 변화 대 석출 용량 — AgC010 · AgC030 · AgC150 세 곡선 (판독 §3h) · **'AgC010/030/150' 이름 뜻은 리뷰 안에 없다** (c) Mg 1s 에서 Mg²⁺ → Mg⁰ · F 1s 에서 MgF₂ → LiF (SOC 0 → 100) (d) 3D ToF-SIMS 분해 산물 지도 (도식 수준으로만 봤다 · 값 없음).

### 4.11 §6 결론 · 전망 (p16)

- 무음극은 Li 재고 · Li 금속 공정을 없애 에너지밀도를 올리지만 비가역 Li 손실 · 계면 열화에 여유가 없다 (80 % @ 1000 → CE_avg > 99.98 %). 수명을 막는 길: SE 분해 · 저항성 계면상 성장 · 불균일 핵생성 · 결함 통한 덴드라이트 · 기계적 접촉 손실 · 박리 공극.
- 가장 급한 과제 ① **실용 적층압에서의 안정 운전** — 압력이 높으면 공극은 줄지만 공학 제약 · 에너지밀도 손실 → 낮고 불균일한 압력에서도 안정한 계면 ② **계면상의 장기 안정** — 부분적으로만 안정해 임피던스 · Li 소모가 서서히 ③ **면적 용량** — 대부분 < 3 mAh cm⁻² · 단순 셀 → 상용 > 5–6 mAh cm⁻² 에서 접촉 유지 · Li 손실 · 공극 억제 (> 450–500 Wh kg⁻¹ 에 필요).
- 설계 정리: 탄소 층 = MIEC 로 수송 · 핵생성 매개 (친Li 금속과 짝) · 반응형 (전환 · 합금) = 분산 친Li 자리 · 계면 안정제 · 스퍼터 단층 · 이중층 = 핵생성 계면 + 석출 차단층 → 층 \| 집전체 사이로 석출을 옮김 · SE 공학 = 양이온 exsolution 으로 현장 핵 자리. 비용 · 확장성도 같이 따져야 한다.
- 앞으로: 단일 부품이 아니라 다영역 공동 최적화 — 현실 압력 범위에서 반복 부피 변화를 견디는 계면 · 높은 σ + 환원 안정 + **낮은 전자 전도**를 함께 갖춘 SE · cryo 포함 operando · in situ · ex situ 결합 → 전극 구조 · 계면 화학 · 전해질 선택 · 셀 역학 설계를 한 결합계로.

---

## 5. 방법 ★ — DFT / 계산 (리뷰 자체 0 건)

- **code · functional · pseudo · k · ecut · supercell · DFT+U · AIMD · MLIP · 무질서 처리** — 전부 n/a (자체 계산 없음).
- 리뷰가 소개한 계산 연구 (원 논문 미확인 · 리뷰 문장만):
  - ref 48 (`xie2024_agc_buffer_layer_lithiation_delithiation_mechanism`) — 제1원리 + 연속체 전기-화학-역학 · Ag 의 넓은 조성 범위 양의 리튬화 전위 (`Fig. 6d`). 우리 digest 는 VASP-PBE · PAW · 벌크 Ag–Li 만이라고 적었다.
  - ref 27 (`richards2016_interface_stability_pseudobinary`) — grand-potential 안정창 막대 (`Fig. 3`).
  - ref 64 (Zhang 2025 · Au–F) — 'thermodynamically-favorable' · F 가 Au 표면 전자 구조 · Li 표면 확산 장벽을 바꾼다 (계산 세부는 리뷰에 없음).
  - ref 50 (`park2025_li_kinetics_agc_porous_interlayer_reservoir_free`) — Ag 입경별 응력 지도 (`Fig. 6f` · 연속체 모델).
  - ref 55 (Wang 2023) — 저자 목록에 계산 그룹이 있다 (Cu 위 금속 젖음 · 계산 내용은 리뷰에 없음).
- **장벽 · MD 인용**: 이 리뷰는 확산 장벽 (eV) · 짧은 MD '무반응' 주장을 싣지 않는다 → 홉 수 검산 · 관측창 줄 해당 없음.

---

## 6. Figure set ★

| Fig | 내용 (무엇을 보여주나 · 본 그림) | 우리 활용 |
|---|---|---|
| 1 | 무음극 셀 네 장면 — 처음 (양극 / SE / 집전체) → 석출 (집전체 위 Li 층) → 박리 (남은 Li · SE 쪽 줄) → 사이클 (SE 아래층 파괴 · Li 조각) · 숫자 없음 | 발표 도입 도식의 참고 (재사용은 CC BY 출처 표기) · 'SE 아래층 손상' 은 DEM 접촉 손실 시나리오의 그림 언어 |
| 2 | LIB · SSB · LMB · LMSSB · AFLMB · AFSSB 셀 구성 + Wh kg⁻¹ · Wh L⁻¹ (Heubner 2021) — AFSSB 408 · 1514 | ✎ Li 금속 고체 대비 무음극 이득은 부피 +26.5 % · 무게 +3.8 % — '무음극 = 에너지밀도' 를 말할 때 축을 밝힌다 (§3g) |
| 3 | 액체 무음극 전략 셋 (보호층 · 집전체 · 첨가제) + 고체 쪽 σ 비교 (Bachman 2016) · 안정창 막대 (Richards 2016) | 안정창 막대 판독이 richards2016 digest 와 ±0.02 V 일치 — 재수록이 원 그림을 바꾸지 않았다 · ⚠ σ 패널 할라이드는 옛 세대 |
| 4 | SE 네 부류 레이더 (축 다섯 · 4 단계 서열) | 정성 지도만 · ⚠ Table 1 말과 단계가 일대일 아님 (§3c) — 정량 · 순위 인용 금지 |
| 5a–c | 박리 공극 (저전류 균일 대 고전류 불균일) · 적층압 (크리프로 공극 닫힘) · 집전체 \| SE 계면 사이클 진화 (refs 41 · 44) | DEM 접촉 손실 · 압력 창 시나리오의 개념 근거 (값 없음) |
| 6a,b | MIEC 관 (Coble 크리프 · δ 2 Å) · 탄소 리튬화 → 핵생성 순서 (Q_Lith+SEI ≈ 0.15 mAh cm⁻² figure-read) | W_ad 카드의 '찬 (Li-filled) 탄소' 상태 근거 · ⚠ 탄소 곡선이 경사형이라 흑연 계단 (LiC₆) 꼴이 아니다 — 카드의 흑연 이상화와 같은 탄소인지 ref 46 확인 |
| 6c–f | Ag–C 파우치 · Li–Ag 합금 매개 단계 · 기공 크기 · Ag 입경 (응력 지도 +100 ~ −300 MPa) | Ag(111) \| Li · Li₃Ag \| Li 쌍의 문헌 맥락 · 응력 지도는 원 논문 모델 출력이라 입력 금지 (DEM I-36 규율과 같음) |
| 6g–i | 탄소/금속 이중층 · Sn–C 이중층 · 탄소–Li₃N 혼합 전도 | ahn2026 원고의 가장 가까운 선행 (6i · ref 54) — §15 ④ |
| 7a,b | Cu₂Te 활성화 (전환 · ≈ 1.3–1.4 V 평탄) · AgF → Ag + LiF | 전환형 씨앗의 대표 — ahn2026 (AgNO₃ 전환) 과 같은 범주 · ⚠ 7a 본문 '합금' 은 오기 |
| 7c–e | Ag–ZnO 이중 씨앗 · MgF₂/탄소 · Mg 입자 농도 기울기 ('breathing') | 합금 전위 순서 · 부피 완충 — DEM 층 부피 변화 시나리오 후보 |
| 7f–h | 박막 씨앗 액체 대 고체 (고체 갈래 'Short-circuit' 표기) · Mg–W · W–Mg 이중층 | 자리 지정 (석출 차단층) 개념 · W–Mg 은 저압 (2 MPa · Table 2) |
| 7i,j | In 도핑 Ag (223 · 380 cycle 표기) · Au–F (층상 대 SK 성장 · 고분자 SE) | 조성 · 표면 화학으로 핵생성 모드를 바꾸는 예 · 7j 는 고분자 SE 라 황화물로 옮기지 않는다 |
| 8a–c | operando 광학 (Ag · Zn–C) · operando SEM (Cu · Au · Ag · Zn \| LLZO) · operando XRD (Li–Ag 상 순서) | Li₃Ag 상의 실재 근거 (W_ad B8a Li₃Ag) · ⚠ 8b,c 는 LLZO 계 |
| 8d,e | 가상 전극 XPS (LPSCl 대 LGPS SEI) · in situ EIS (박리 끝 둘째 반원) | 반응 뒤 쌍 (Li₂S · Li₃P · LiCl \| Li) 의 문헌 맥락 · ⚠ 8d 패널에 LiCl 성분 없음 · 8e 패널은 Cu · Ag 만 |
| 9a–c | cryo-TEM (Cu · Ni · Au) · cryo-FIB (Mg/W · 4.4 대 4.9 µm) · μCT (맨 Cu 대 Ag) | 1 mAh cm⁻² ≈ 4.85 µm 환산의 실측 대조 · μCT 의 'SE 균열 안 Li' = DEM 균열–Li 결합 시나리오 |
| 9d,e | EBSD 결정립 (축척 다름) · ToF-SIMS 깊이 (Ni 대 Ag · 원 패널은 Ni · Ag · Si · Al √t) | 불균일 SEI (Li₂S 영역 · Li₃P/LiCl 영역) → 반응 뒤 쌍을 상별로 따로 선언한 W_ad 카드 설계의 근거 |
| 10a–d | XRM 기공률 (28 % 대 6 %) · pressiometry (AgC 세 곡선 ≈ 0.01–0.07 MPa) · operando XPS (MgF₂ → LiF) · 3D ToF-SIMS | DEM 압력 측정의 문헌 예 · ⚠ 장치마다 크기가 자릿수로 달라 논문 간 절대 비교 금지 |
| Table 1 | SE 네 부류 × 다섯 성질 (말 · 범위) | 정성만 · ⚠ 산화 안정 열에 열역학 창 (황화물) 과 실용 상한 (산화물 · 할라이드) 이 섞였다 |
| Table 2 | AFSSB 16 편의 용량 · 로딩 · 압력 · 전류 · 수명 · CE · 온도 | 조건 지도 (압력 1–30 MPa · RT–80 °C) · ⚠ 칸 오류 의심 다섯 · SE 종류 열 없음 (§3e) |

---

## 6b. Post-processing ★

- **무엇**: 리뷰 자체의 후처리는 두 가지뿐 — ① Table 1 의 범위 · 말 → Fig. 4 레이더 (4 단계 서열 · 저자 판단 포함) ② Table 2 집계 (원 논문 값 + 별표 추정치 — 추정 방법은 '원 논문 정보로' 라고만).
- **도구**: n/a (언급 없음).
- **수치화 · 기록**: 리뷰 산수 두 개 (Li 두께 환산 · (CE)^N). 그림은 전부 재수록 (CC BY · 허락) — 새로 그린 정량 그림 없음.
- **이 카드가 한 것**: 레이더 꼭짓점 반지름 픽셀 측정 (§3c) · Fig. 3 안정창 막대 끝 픽셀 (§3h) · Table 2 비용량 · 전류 · (CE)^N 산술 (§3e · 3f · §13).

---

## 7. 우리 대비 ★ — 수치 비교는 거의 없고 축 · 쌍 선택 · 조건 지도를 준다

⛔ 아래 표의 문헌 수치 (Fig. 3 판독) 와 우리 값은 방법이 다르다 — 행마다 방법을 적었고 같은 줄에서 빼거나 나누지 않는다. 우리 값은 `db/properties/canonical_registry.json` 에서만 가져왔다.

| 항목 | 이 논문 | 우리 | 차이 / 이유 |
|---|---|---|---|
| 황화물 환원 안정 | Table 1 'Moderate' · Fig. 3 (Richards 2016 hull 재수록) LPSCl 막대 아래 끝 figure-read ≈ 2.07 V · 본문 '속도 장벽 · 부동태' | 우리 grand-potential 환원 가장자리는 **레지스트리 밖** — 위치 `db/properties/esw_lis4excluded.json` · `db/properties/oxidation_stability_cascade_v3_pinned.json` (`ocv_self_decomposition_V`) · 위험 `HZ-esw-reduction-limit-label` · `HZ-esw-reduction-limit-facet-convention` (둘 다 CONDITIONAL) → 이 카드에 숫자를 옮기지 않는다 · 0 V 산물 목록은 Li₂S + Li₃P + LiCl (`zhu2015_…` digest 와 같은 셋) | 방향 같다 (열역학적으로 Li 에서 불안정) · 전압은 hull 세대 · entry 의존 (Richards 대 Zhu 양끝 ≈ 0.3 V — `richards2016_…` §18g) → 'Moderate' 는 속도 · 부동태 판단이지 열역학 값이 아니다 |
| 황화물 산화 안정 | Table 1 '2.0–2.5 V' (= Richards 본문 '2–2.5 V 사이' 의 열역학 창) | 우리 산화 개시는 **레지스트리 밖** — 위치 `db/properties/oxidation_stability.json` (축 ① 열역학 · S 산화 제한 · Li₂S 산화 전위 — E2b) · 위험 `cei.esw.not_cv` (CONDITIONAL — 실험 CV · LSV onset 과 같은 축에 놓지 않는다) | 축 ① 끼리는 같은 종류 · ⚠ 같은 Table 1 의 산화물 · 할라이드 'Up to 4.5 V' 는 열역학 값이 아니다 → 이 표로 '황화물만 산화에 약하다' 를 축 이름 없이 말하지 않는다 |
| 기계 (연성) | Table 1 황화물 'Moderate' · 본문 'highly deformable' · 냉간 압착 밀착 | comp1 E_VRH **22.06 GPa** (canonical · `elastic-dft-relaxedion-comp1comp2-v1` · QE DFT 0 K relaxed-ion 전 Cij) · comp1 B₀ **26.233 GPa** · modelc B₀ **21.71 GPa** (canonical · `b0-dft-bm3-v1` · BM3 EOS) · modelc E_VRH 27.66 GPa (canonical · 단독 그룹 — `HZ-elastic-cross-composition` CONDITIONAL: comp1 과 계간 비교 안 함) | 리뷰에 수치가 없어 비교 불가 · 0 K 단결정 탄성 ≠ 냉간 압착 성형성 |
| 전자 전도 | §6 'SE 는 낮은 전자 전도가 필요' · 분해 산물 MIEC (Li–Ge · Li–M · 할라이드) 경고 | comp1 띠틈 **2.066 eV** · modelc **2.099 eV** (canonical · `gap-fixedocc-eigenvalue-v1` · QE PBE fixed-occ nscf · PBE 과소 → 'wide-gap' 으로만) | 방향 일치 · 단 무음극 실패의 전자 길은 SE 벌크가 아니라 **분해 산물** — 우리 띠틈은 그 질문에 답하지 않는다 |
| 이온 전도 | Table 1 황화물 10⁻⁴–10⁻² S cm⁻¹ | 우리 MLIP-MD σ — 절대값 인용 금지 (레지스트리 prohibitions · 1저자 정책) | 비교하지 않는다 |
| Li₃N (탄소–Li₃N 층 · Fig. 6i) | 정성 ('빠른 이온 전도 경로') | Li₃N 은 레지스트리 0 건 · 위치 `db/properties/diffusion.json` (full-DFT NEB) · `HZ-uma-li3n-banned` BLOCKED (UMA × Li₃N 값 전부) | 장벽 값을 이 카드에 싣지 않는다 → 홉 수 줄 해당 없음 |
| Li 두께 환산 | 1 mAh cm⁻² ≈ 4.85 µm (조밀 Li · 리뷰 산수) | 우리 값 아님 · ✎ 4.851 µm 재현 | DEM 부피 변화 입력에 그대로 쓸 수 있는 유일한 수 · 다공 석출이면 더 두껍다 |
| W_ad Ag–C 카드의 계 | Fig. 6d · 8c (Li–Ag 상 · Li₃Ag) · 8d · 9e (LPSCl SEI = Li₂S · Li₃P · LiCl · 상별 영역) | `D-2026-12-01-wad-agc-li-interfaces` (active · results_seen false · W 값 0 건 · 카드 `db/properties/wad_agc_li_interfaces_estimand_2026_12_01.json`) | 값 비교 없음 — **쌍 선택의 문헌 근거**만 (§15 ①) |

---

## 8. 적용 인사이트 (우리 연구에 어떻게)

① **CE 는 정의를 같이 적는다** — Table 2 의 'full-cell CE' 는 (CE)^N 으로 잔존을 거의 설명하지 못한다 (CE 와 잔존 % 가 다 있는 9 행 중 1 행만 맞음 · §3f). 우리 쪽에서 CE 로 수명을 말할 때 (DEM-MPM 수명 시나리오 · ahn2026 원고 CE 서술) **평균 구간 · 사이클 번호 · Li 재고 (양극 첫 사이클 비가역 · 리튬화된 층) 유무 · 양극 쪽 산화 전하가 섞였는지**를 같이 쓴다. 숨은 재고와 양극 쪽 산화 전하는 둘 다 (CE)^N 을 비관적으로 만든다 — 후자는 우리 산화 축 (B · 셀 창 2.5–4.25 V) 과 무음극 수명이 만나는 자리다.

② **W_ad '반응 뒤' 쌍을 상별로 따로 둔 카드 설계가 문헌과 맞다** — LPSCl SEI 는 Li₂S + Li₃P + LiCl (가상 전극 XPS · ref 71) 이고, ToF-SIMS (ref 75) 는 이것이 **Li₂S 풍부 영역과 Li₃P/LiCl 풍부 영역으로 갈린 불균일 계면상**임을 보였다 → 'SEI \| Li' 평균 하나가 아니라 Li₂S \| Li · Li₃P \| Li · LiCl \| Li 를 따로 재는 것이 맞다. ⚠ 다만 `Fig. 8d` 재수록 패널에는 LiCl 성분이 따로 없다 (Cl 2p = LPSCl 하나) · `aktekin2024_operando_xps_lpscl_decomposition` digest 도 Cl 2p 에서 LiCl 과 LPSCl 이 겹친다고 적었다 → LiCl \| Li 쌍의 '계면에 실재' 근거로는 ref 75 의 LiCl⁻ 조각이 더 직접적이다.

③ **Li₃Ag 는 실재 상이다 (단 LLZO 계 근거)** — operando XRD (ref 70) β → γ3 → γ2 → Li₃Ag → γ1 · γ2 → Li₃Ag + Li. 카드 B8a (Li₃Ag 면) 선택의 실험 맥락. 황화물 계의 같은 증거는 이 리뷰 안에 없다.

④ **DEM — 압력은 '창' 이다** — 리뷰 결론: 높은 압력으로 버티는 설계는 실용 아님 · 공간적으로 고른 현실 압력 창. Table 2 적층압 1–30 MPa · ref 22 의 2 → 10 MPa 석출 한계 1.24 → 4.56 mAh cm⁻² 는 DEM 압력–접촉 모델의 검증 표적 후보다 (값으로 쓰려면 ref 22 를 먼저 digest). 1 mAh cm⁻² ≈ 4.85 µm 는 그대로 쓴다.

⑤ **ahn2026 원고의 자리** — 리뷰 분류로 'AgNO₃ 전환 → Ag + Li₃N 계면상' 은 §4.2 전환형 (AgF → Ag + LiF · ref 56 · MgF₂ → Mg–Li + LiF · ref 58) 의 질산염 판이면서 §4.1 '탄소 + 이온 전도 상' (soft carbon–Li₃N · ref 54) 과 겹친다. 액체 쪽 짝은 AgNO₃ 고분자 보호층 (ref 23). 이 넷은 원고 토의의 직접 비교 상대 후보다 (원고 참고문헌에 이미 있는지는 이 카드가 확인 안 함 — ahn2026 digest 에는 언급 없음).

---

## 9. 인용 가능 문장 (deck / paper 용 · 영어 · 랩 출처 표기)

- "Anode-free solid-state cells have no Li reservoir, so retaining 80% of the initial capacity after 1000 cycles requires an average Coulombic efficiency above about 99.98% under the (CE_avg)^N approximation (*Chem. Eng. J.*, 545, 179721 (2026))."
- "Plating 1 mAh cm⁻² corresponds to about 4.85 µm of dense Li, so areal capacities of 3–5 mAh cm⁻² imply 15–25 µm of thickness change per half-cycle (*Chem. Eng. J.*, 545, 179721 (2026))."
- "Interlayer strategies for anode-free solid-state batteries fall into three groups: carbon-based mixed conductors, reaction-driven alloying or conversion seeds, and electrolyte-side exsolution of Ag (*Chem. Eng. J.*, 545, 179721 (2026))."
- ⚠ 마지막 문장은 덱에서는 콜론을 빼고 'three groups, namely …' 꼴이나 목록으로 바꾼다 (랩 덱 규칙).
- ⛔ 이 리뷰를 1 차 수치 (적층압 2 → 10 MPa · 4.4 µm · ToF-SIMS 시간 · Table 2 칸) 의 출처로 달지 않는다 — 1 차 논문을 단다.

---

## 10. 주의 / 한계 — 비판

① **자체 데이터 0** — 값은 전부 1 차 논문 것이다. 재인용하지 말고 1 차를 먼저 본다.
② **Table 1 은 축이 섞였다** — 황화물 산화 '2.0–2.5 V' 는 열역학 계산 창 (Richards 2016 · 축 ①), 산화물 · 할라이드 'Up to 4.5 V' 는 실용 상한이다 (같은 계산의 산화물 산화 한계 2.9–4.3 V · LLZO 2.91 V — `zhu2015_…` 소환값). 출처 번호가 없고, 환원 열 머리글은 'V' 인데 칸은 말이다. 황화물 환원 칸에만 'Unstable near 0 V' 가 빠졌다.
③ **Fig. 4 레이더는 4 단계 서열이고 Table 1 과 일대일이 아니다** (§3c) — 정량 비교 · 순위 인용 금지.
④ **Fig. 3 σ 패널 (Bachman 2016) 의 할라이드는 옛 세대** (~10⁻⁶–10⁻⁸) — Table 1 의 할라이드 (Li₃MX₆ · 10⁻⁴–10⁻³) 논의를 받쳐 주지 못한다. Fig. 3 안정창도 2016 hull 세대 값이다 (Zhu 2015 와 양끝 ≈ 0.3 V 차).
⑤ **Table 2 는 칸 오류 의심 다섯** (52 로딩 → 3435 mAh g⁻¹ · 54 용량 × 율속 불일치 · 46 반쪽셀 석출량 · 55 추정치와 범위 · 57/59 전류 칸 = 반쪽셀 조건) · 별표 추정 방법 미기재 · **SE 종류 · 양극 · 집전체 · 인터레이어 열 없음** (고분자 SE 셀 64 와 argyrodite 셀이 한 표에 · 표만으로는 구분 불가).
⑥ **(CE)^N 벤치마크와 Table 2 가 서로 안 맞는다** (§3f) — 'full-cell CE' 칸은 Li 재고 손실률이 아니다 · 양극 첫 사이클 비가역 · 리튬화된 층이 만드는 숨은 Li 재고와, 양극 쪽 SE 산화 전하 (Li 재고를 안 쓰고 CE 만 깎음) 를 리뷰가 말하지 않는다 → (CE_avg)^N 은 무음극 전셀에서 Li 재고 손실만 있을 때의 근사다.
⑦ **'반응형은 상온에 더 강하다' (§4.2)** — Table 2 경향 (탄소 계열 45–80 °C · 반응형 RT–50 °C) 과 방향은 같지만 압력 · 로딩 · 셀이 다 달라 같은 조건 대조가 아니다.
⑧ **LLZO 결과가 표시 없이 섞였다** — `Fig. 8b,c` (ref 70) · `Fig. 9d` (ref 74) 는 LLZO 계 (SEI 거의 없음). 키워드가 'sulfide' 인 리뷰에서 이 결과를 황화물로 옮기지 않는다. `haslam2025_…` · `ko2025_…` digest 가 같은 경고를 단다.
⑨ **`Fig. 8d` 의 'LiCl = 전자 절연 성분'** — 재수록 패널 범례에 LiCl 성분이 따로 없고 Cl 2p 가 60 min 에 거의 사라진다 (figure-read) · Cl 2p 에서 LiCl 과 LPSCl 은 겹친다 (`aktekin2024_…`). 이 패널로는 확인되지 않는다 (ref 71 원문 확인 전).
⑩ **캡션과 패널 불일치** — `Fig. 8e` 캡션 'Ag or Au' 대 패널 Cu · Ag 만 · `Fig. 8c` 캡션의 충방전 삽입 곡선이 안 보인다 · `Fig. 2` 캡션 'AFALMB' 대 그림 'AFLMB'.
⑪ **`Fig. 9d` '더 작은 결정립'** — 패널 축척 막대가 다르고 (Cu 100 µm · Au/Ag 200 µm) 큰 결정립 폭은 Au 쪽이 오히려 넓다 (figure-read) · `haslam2025_…` digest 도 평균 차가 표준편차 안이라 '작아졌다' 는 약하다고 적었다.
⑫ **`Fig. 7a` 본문 'stable Li–metal alloy compounds'** — 패널은 Cu₂Te → Li₂Te + 2 Cu 전환 (텔루라이드) 이다. 합금이 아니다.
⑬ **`Fig. 7f` 고체 갈래의 'Short-circuit'** — 본문은 고체에서 씨앗이 '더 결정적' 이라고만 쓰고 이 결과를 말하지 않는다.
⑭ **`Fig. 9e` 원 패널은 네 집전체 (Ni · Ag · Si · Al) 의 √t 성장** — 본문은 Ni 대 Ag 만. 400 h 두께 순서 (figure-read Ni > Ag > Si > Al) 는 리뷰 서술보다 정보가 많다.
⑮ **cryo-FIB 4.4 대 4.9 µm 를 'comparable' 로** — 조밀 Li 보다 얇다 (✎ 90.7 %) · 일부 Li 가 Mg 합금 · 계면상으로 갔거나 단면 국부 편차일 수 있다 (✎ 해석). 이론값이 §3 은 4.85 · §5.2 는 4.9 로 다르다 (반올림).
⑯ **자기 인용 · 정의 누락** — `Fig. 10b` (ref 77 = 이 리뷰 1 저자 · 교신 저자의 논문 · 리뷰에는 Early View 로 표기) 의 'AgC010/030/150' 이름 뜻이 리뷰 안에 없다.
⑰ **전망 수치 (> 5–6 mAh cm⁻² · > 450–500 Wh kg⁻¹ · 대부분 < 3) 에 출처가 없다** — Table 2 로 보면 '대부분 < 3' 은 맞다 (9/16 ✎).
⑱ **에너지밀도 Fig. 2 는 2021 가정 셀** — 이 리뷰가 다시 계산하지 않았다 · 무음극 이득은 Li 금속 고체 대비 주로 부피다 (✎ §3g).

---

## 11. 기전 종합 — 논지 한 장

```
Li 재고 0 ──► 비가역 손실 = 용량 손실 ──► CE_avg 문턱 (80 % @ 1000 → > 99.98 %)
   손실원: SE 환원 (계면상 · MIEC 산물) · dead Li (불균일 석출/박리) · 접촉 손실 (응력)

석출 쪽: 집전체 Li 젖음 나쁨 · 핵 장벽 높음 → 국부 핵 → 전류 집중 → SE 결함 · 균열 따라 침투
박리 쪽: 깊은 박리 → 맨 집전체 재노출 → 재핵생성 거칠어짐 · 고립 Li
부피   : 1 mAh cm⁻² ≈ 4.85 µm → 크리프 · 확산이 못 따라가면 공극 → 다음 석출 전류 집중
압력   : 너무 낮음 = 공극 · 접촉 손실  |  적정 = 크리프로 접촉  |  너무 높음 = SE 균열 · 필라멘트 (+ 하드웨어 질량)

설계 응답 ─ (i)  탄소 MIEC 층: 흐름 균일화 + 반응 자리를 집전체 쪽으로 (Ag · Zn · Sn · Li₃N 과 짝)
           (ii) 합금 · 전환 씨앗: 핵 장벽 ↓ · 분산 자리 · LiF 등 무기 계면상 · 연성 합금으로 공극 ↓
           (iii) 이중층 (Mg–W · W–Mg · Sn–C): 핵생성 계면 + 석출 차단층으로 자리 지정
           (iv) SE 쪽 Ag exsolution: 운전 중 현장 핵 자리
측정 ─ operando (접촉 · 상 · SEI 화학 · 저항) + ex situ (cryo · 3D · 결정립 · 깊이 화학) + 실패 판별 (XRM · 압력 · XPS · ToF-SIMS)
```

---

## 12. 분석법 · 용어 미니 사전

| 용어 | 뜻 (이 리뷰 맥락) |
|---|---|
| anode-free / reservoir-free | 처음 셀에 벌크 Li · 음극 활물질이 없고 Li 는 양극에서만 오는 구성 |
| MIEC | 혼합 이온-전자 전도체 — 리튬화된 탄소 · Li–Ag 합금 · SE 분해 합금 산물 (후자는 분해를 계속시키는 나쁜 MIEC) |
| Coble 크리프 | 결정립계 · 계면을 따른 확산으로 일어나는 크리프 — 탄소 층 안 Li 수송을 이것에 빗댄다 (ref 45) |
| CE_avg · (CE_avg)^N | 사이클 평균 쿨롱 효율 · Li 손실만 있다고 볼 때의 잔존 용량 근사 |
| EoLP / EoLS | end of Li plating / end of Li stripping (operando SEM 시점) |
| 가상 전극 XPS | 전자총으로 SE 표면에 전자를 쏘아 물리적 음극 없이 환원을 흉내 내는 operando XPS (ref 71) |
| 전류 수축 저항 | 접촉 면적이 줄어 전류가 좁은 접점으로 몰릴 때 생기는 저항 — EIS 의 둘째 반원 (ref 72) |
| cryo-TEM · cryo-FIB | 시편을 저온으로 유지해 Li · 계면상의 빔 손상 · 대기 변화를 줄인 TEM · 집속이온빔 단면 |
| 방사광 μCT · XRM | 큰 부피를 비파괴로 보는 X선 3D 영상 — 공극 · 두께 불균일 · 접촉 손실 |
| EBSD / IPF | 전자 후방산란 회절 · 역극점도 색 지도 — 석출 Li 결정립 크기 · 방위 |
| ToF-SIMS 깊이 분석 | 이온빔으로 파 내려가며 조각 이온을 세는 분석 — 스퍼터 시간이 깊이의 대리 (LiS⁻ · LiP₂⁻ · LiCl⁻ = 계면상 · PS₃⁻ = 벌크 SE) |
| pressiometry | 사이클 중 셀 압력 변화를 재서 석출 형태 (수직 대 옆 성장) 를 간접 추정 |
| Stranski–Krastanov · 층상 성장 | 몇 층 막 위 섬 성장 · 한 층씩 덮는 성장 (`Fig. 7j`) |
| exsolution | 도핑된 SE 에서 Ag⁺ 가 전기화학적으로 빠져나와 금속 Ag 로 석출 (ref 65) |

---

## 13. 파생 계산 원장 (✎ — 전부 인쇄값에 산술만)

1. Li 부피 용량 = 3860 mAh g⁻¹ × 0.534 g cm⁻³ = 2061.2 mAh cm⁻³ → 1 mAh cm⁻² = 1 / 2061.2 cm = 4.851 µm · 3–5 mAh cm⁻² → 14.55–24.26 µm · 50 µm → 10.31 mAh cm⁻².
2. CE 문턱 = 0.8^(1/N): N = 1000 → 99.9777 % · 0.9998¹⁰⁰⁰ = 0.8187 · 0.9995¹⁰⁰⁰ = 0.606 (이웃 리뷰 문턱).
3. 비용량 = 면적 용량 / 로딩 × 1000 (mAh g⁻¹) — §3e 표.
4. 전류 = C-rate × 면적 용량 (mA cm⁻²) — 52 = 1.406 · 54 = 450 (칸 7.5) · 57 = 0.76 (칸 1) · 59 = 0.30 (칸 0.5) · 61 = 0.33 · 62 = 1.11 · 63 = 1.45 · 64 = 0.086 · 17 = 3.4 · 21 = 1.0 · 56 = 0.97 · 58 = 0.70 · 45 = 0.066.
5. (CE)^N — §3f 표 (N = 잔존을 보고한 사이클 수).
6. 에너지밀도 비 — 408 / 393 = 1.038 · 1514 / 1197 = 1.265 · 408 / 266 = 1.534 · 1514 / 751 = 2.016 · 408 / 423 = 0.965.
7. cryo-FIB 4.4 / 4.851 = 0.907.
8. 우주 절 — 0.8^(1/N): N = 25,000 → 99.99911 % · 29,000 → 99.99923 % · 40,000 → 99.99944 % (1 − CE = 8.9 · 7.7 · 5.6 ppm).

---

## 14. 참고문헌 지도 — litdb 에 있는 것 · 없는 것

**이미 digest 가 있는 인용 (10 편)**

| ref | digest | 이 리뷰에서의 역할 |
|---|---|---|
| 17 | `lee2020_silver_carbon_composite_anode_all_solid_state_li_metal` | Ag–C 원전 · `Fig. 6c` · Table 2 |
| 27 | `richards2016_interface_stability_pseudobinary` | 안정창 막대 · `Fig. 3` |
| 41 | `sandoval2025_electro_chemo_mechanics_anode_free_ssb` | 박리 공극 · 적층압 도식 `Fig. 5a,b` (Sakamoto 공저) |
| 42 | `doux2020_stack_pressure_assb` | 적층압 관리 (§3) |
| 48 | `xie2024_agc_buffer_layer_lithiation_delithiation_mechanism` | Ag–C 기전 계산 · `Fig. 6d` |
| 50 | `park2025_li_kinetics_agc_porous_interlayer_reservoir_free` | Ag 입경 · `Fig. 6f` · Table 2 |
| 65 | `choi2025_silver_exsolution_argyrodite_anode_free` | SE 쪽 Ag exsolution (§4.3) |
| 70 | `ko2025_metal_interlayer_anode_less_li_plating_stripping_mechanism` | operando SEM · XRD `Fig. 8b,c` (LLZO) |
| 72 | `sandoval2023_alloy_interlayers_structural_electrochemical_evolution_anode_free` | in situ EIS `Fig. 8e` · μCT `Fig. 9c` |
| 74 | `haslam2025_alloying_interlayers_li_morphology_microstructure_anode_free` | EBSD `Fig. 9d` (LLZO · Sakamoto 공저) |

**digest 없는 후보 (우리 축 기준 우선순위)**

| 순위 | ref | 논문 | 왜 |
|---|---|---|---|
| 1 | 54 | Yang 2024 *ACS Nano* 18, 16842 — soft carbon–Li₃N 층 | ahn2026 원고의 가장 가까운 선행 (Li₃N 혼합 전도망) |
| 2 | 71 | Davis 2021 *J. Electrochem. Soc.* 168, 070557 — 가상 전극 operando XPS (LPSCl 대 LGPS) | W_ad 반응 뒤 쌍 (LiCl 판정) · `Fig. 8d` 의문 해소 |
| 3 | 75 | Jeong 2026 *J. Am. Chem. Soc.* 148, 581 — 합금 음극 계면상 √t 성장 (Ni · Ag · Si · Al) | SEI 두께 · 상 분포 — W_ad 반응 뒤 상태 · `Fig. 9e` |
| 4 | 46 | Liao 2024 *J. Mater. Chem. A* 12, 5990 — 탄소 층 동역학 | W_ad '찬 탄소' 상태 · 탄소 종류 (흑연 대 무질서) 확인 |
| 5 | 22 | Park 2025 *ACS Energy Lett.* 10, 1174 — 적층압 2 → 10 MPa 석출 한계 | DEM 압력–접촉 검증 표적 |
| 6 | 56 | Lee 2022 *Adv. Mater.* 34, 2203580 — AgF 전환 | ahn2026 의 전환형 대조 (S8 후보 목록에 있음) |
| 7 | 23 | Ban 2025 (Wiley · AgNO₃ 고분자 보호층 · 액체) | ahn2026 의 액체 쪽 짝 |
| 8 | 61 | Wang 2025 *Adv. Mater.* 37, 2410948 — Mg/W 이중층 · argyrodite | 이미 extra_papers 11-24b #25 |
| 9 | 45 | Chen 2020 *Nature* 578, 251 — Coble 크리프 MIEC | 다른 digest 들이 인용만 함 |
| 10 | 62 | Oh 2024 *Energy Environ. Sci.* 17, 7932 — W–Mg 저압 | 이미 extra_papers 11-24b #3 |

그 밖: ref 77 Hong 2026 *ACS Energy Lett.* (pressiometry · extra_papers 11-25 #5) · ref 49 Park 2022 *J. Mater. Chem. A* 10, 21995 (기공 크기 · extra 11-24b #12) · ref 64 Zhang 2025 *Adv. Energy Mater.* 15, e03394 (Au–F · 고분자 SE) · ref 73 Wang 2025 *Small* 21, e06473 (cryo-TEM) · ref 58 Jeon 2024 *Adv. Energy Mater.* (MgF₂ · operando XPS) · ref 18 Wang · Zhu (황화물 무음극 리뷰).

---

## 15. 트랙별 연결

| 트랙 (1저자) | 이 리뷰가 주는 것 | 쓰지 말 것 |
|---|---|---|
| ① W_ad · DEM 협업 점착 (사용자) — 카드 `D-2026-12-01-wad-agc-li-interfaces` (active · results_seen false) | 쌍 선택의 문헌 근거: Li₂S · Li₃P · LiCl \| Li (`Fig. 8d` · `Fig. 9e` · 상별 불균일 SEI) · Ag(111) \| Li · Li₃Ag \| Li (`Fig. 6d` · `Fig. 8c`) · 리튬화 탄소 (`Fig. 6b`) | 리뷰 문장을 W 값 · 순서의 근거로 (점착 수치 0) · LLZO 결과를 LPSCl 쌍으로 |
| ② DEM | 1 mAh cm⁻² ≈ 4.85 µm · 압력 창 개념 · Table 2 압력 1–30 MPa · pressiometry 예 (`Fig. 10b`) · μCT 'SE 균열 안 Li' | Table 2 칸을 입력으로 (오류 의심) · pressiometry 크기를 논문 간 비교 |
| ③ 우리 DFT 기준선 (사용자) | Table 1 황화물 창이 축 ① 이라는 확인 · '낮은 전자 전도' 요구 = wide-gap 서술의 맥락 | Table 1 '2.0–2.5 V' 를 우리 산화 개시 옆에 축 이름 없이 · 레이더 등급을 물성 순위로 |
| ④ ahn2026 원고 (사용자 공저 · 1저자 외부) | 분류상 자리 (§4.1 × §4.2) · 비교 상대 refs 23 · 54 · 56 · 58 · pressiometry 는 장치 의존 (`Fig. 10b` figure-read ≈ 0.01–0.07 MPa · 원고 digest 의 operando ΔP 와 크기 자릿수가 다르다 — 값은 그 카드에서) | 원고 CE · 수명을 Table 2 행과 한 줄 순위로 (조건 · 정의가 다름) |
| ⑤ 우주배터리 (사용자) | 아래 절 | — |

---

## 우주 임무 관점

> **읽기 목록 밖이다** (`litdb/_curation/space_reading_list.json` — key · doi · 제목 0 건). 그래서 머리 표지와 주석을 달지 않았다 (목록 밖 digest 에 주석을 달면 웹앱 시험이 빨간불을 낸다). 메인 세션에 목록 항목 추가를 요청한다 — 제안 값 `scenario=B,C · hyp=H4,H5 · claim=V13` (항목이 생기면 그 값 그대로 머리에 표지와 주석을 단다).

**(a) 어디에 걸리나** — 정의는 `kb/projects/space_battery/v3_1_final/knowledge/` 의 `00_RESEARCH_CHARTER.md` §3 · `02_MISSION_SYSTEM_MODEL.md` §1 · `03_DOE_AND_COMPUTE_GATES.md` §3.
- **시나리오 B** (주기적 일식 LEO · 기획 수치 '~29k cyc/5yr'): 리뷰의 (CE_avg)^N 식을 그대로 쓰면 80 % 잔존에 CE_avg ≥ 99.9992 % (1 − CE ≤ 7.7 ppm · ✎ §13-8 · 전 DoD 등가 가정) — Table 2 최고 99.96 % 보다 1 − CE 로 약 50 배 (400 ppm 대 7.7 ppm ✎) 엄격하다. 부분 DoD 면 손실이 석출량에 비례한다는 가정 아래 등가 사이클 수가 N × DoD 로 준다 (기획에 DoD 값이 없어 숫자는 넣지 않는다). 또 리뷰의 '완전 박리를 막는 운전 창' (p6) 은 부분 DoD 운전과 같은 방향의 대책이다.
- **시나리오 C** (장기 정지 · 저온): V13 (Ag–C 무음극 저온) 의 맥락. 리뷰에는 상온 아래 데이터가 없다.
- **가설 H4** (적층압 경계 · 저압 ≤ 2 MPa 후보): 리뷰 결론의 '현실 압력 창 · 공간적으로 고른 압력' · Table 2 에서 ≤ 2 MPa 행은 50 (1 MPa · 80 °C) · 52 (2 MPa · 45 °C) · 62 (2 MPa · RT) · 17 (2–4 MPa · 60 °C). **H5** (계면 공학이 열화 완화): 리뷰 전체의 주제. (H6 질량 쪽에는 '가압 하드웨어가 에너지밀도 이득을 깎는다' (p7) 한 문장이 정성으로만 닿는다.)
- **계산 게이트**: K0 (계면 반응 · Li–Ag 합금 · W_ad) · K3 (DEM/FEM 압력–접촉). K1–K2 (MLIP) 에 닿는 내용은 없다.

**(b) 기획 주장 등록부 V13** (`05_CLAIM_REGISTER.csv`) — existing_claim: *"v3.0: Ag-C는 +5°C에서 실패하므로 우주 LEO에서 무음극 배제"* · what_source_supports: *"5°C 저온 포메이션 시 Li-Ag 합금화 억제로 실패하나, 45°C 초기 활성화 후 5°C에서 250사이클 87% 용량 유지"* · 원천은 Kim/Lim *Nat. Commun.* 2026 (`kim2026_agc_anodeless_lowtemp_pouch`) — **기획은 이 리뷰를 인용하지 않았다.** 등록부 상태 CONTRADICTED 는 기획이 매긴 것이지 우리 판정이 아니다.

**(c) 원문 대조 판정 — V13: 원문에 없음.** 이 리뷰에는 저온 (상온 아래) 운전 · 포메이션 데이터가 0 건이다. 맥락만 있다 — Table 2 (p12) 의 온도 열에서 탄소 계열 (45 · 46 · 17 · 50 · 52 · 54) 은 45–80 °C, 탄소 없는 반응형 · 이중층은 RT–50 °C 로 보고됐고, §4.2 첫 문단 (p9) 이 반응형의 장점을 *"more robust room-temperature operation"* 이라 적는다. 이것은 'Ag–C 계열은 따뜻한 조건에서 시험된 경우가 많다' 는 kim2026 의 45 °C 활성화 결과와 같은 방향이지만 증거는 아니다. 또 V13 의 옛 결론 '무음극 배제' 는 Ag–C 한 설계를 무음극 전체로 넓힌 것인데, 이 리뷰의 분류는 탄소 없는 설계가 따로 있음을 보여 준다 — 일반화에 대한 반례 후보이지 판정은 아니다.

**(d) 셀 온도 대 외부 환경 온도** — Table 2 의 'Temperature (°C)' 는 시험 셀 (챔버) 온도다. 우주 외부 환경 온도와 섞지 않는다 (기획 원칙 2). 우리 계산으로 이을 수 있는 것 — K0 DFT: W_ad Ag–C 카드의 Ag(111) \| Li · Li₃Ag \| Li · 반응 뒤 쌍 (결과는 카드 규율로만) · K3 DEM/FEM: 저압 (≤ 2 MPa) 창에서 1 mAh cm⁻² ≈ 4.85 µm 부피 변화를 견디는 접촉 조건.
