<!-- digest 표준 양식 (리뷰 카드 · standard depth).  형식 이웃 = li2026_electrochemomechanical_coupling_asslmb_review.md (같은 해 · 같은 주제의 다른 리뷰).
     쪽 표기 = PDF 쪽 (1–42 · 본문 1–36 · 참고문헌 37–42).  SI 없음 · SI 언급도 없음 (본문 · 캡션 · 끝 문단 전부 확인).
     값 표지: [인쇄] = 리뷰 본문 · 식 · 캡션에 적힌 것 (⚠ 리뷰가 옮긴 것 — 원 논문 미대조) · [판독] = 그림에서 읽은 값 ·
     [우리 대조] = 리뷰의 참고문헌 목록 · 정본 litdb 카드와 맞춰 본 결과 · [카드 산술] · [추정] · [미확인].
     정독: pdftotext 로 본문 36 쪽 전부 + 참고문헌 176 개 · 크롭 40 장 (그림 11 · 표 1 · 식 20 · 문장 8) 을 모음 그림으로 열람.
     눈으로 직접 본 그림 = Fig. 6 · Fig. 10 · Table 1 (손 크롭) · 식 20 장 · 문장 8 장.  Fig. 1–5 · 7–9 · 11 은 모음 그림 축소판 + 캡션으로만 봤다.
     DFT / DEM 나눠 쓰기 (1저자 12-18 요청): 주 갈래 = DEM 쪽 (접촉 · 적층압 · 복합양극 = 입자 접촉망) · DFT 쪽은 계면 안정성 2 차 인용만 → §7-2 에 따로. -->
# 고체전지의 **화학-기계 결합** 리뷰 — 응력의 출처 (삽입 변형 · 상변태 · 석출/박리 · 적층압) → 기계 지표 (식 20 개) → 다중 규모 파괴 전파 (접촉 손실 · 수축 저항 · 덴드라이트 · 벌크 파괴) → 평가 지표 → 완화 (복합양극 = 입자 접촉망 · 압력 = 시공간 경계조건) · 자체 계산 0 · 새 데이터 0

> slug `li2026_chemomech_challenges_ssb_atomistic_to_macroscopic_review` · DOI `10.1039/d6qm00813e` · type `review (화학-기계 결합 · contact 손실 · constriction 저항 · 적층압 = 시공간 경계조건 · 복합양극 = granular contact network · percolation · tortuosity · porosity 변화 · cohesive / adhesive 파괴 · morphology — 자체 계산 · 모델 0 · 계면 반응 쪽은 2 차 인용만)` · PDF `5. Chemo-mechanical challenges in solid-state batteries.pdf` (inbox · 본문만) · digested 2026-12-18 · status ✅
> elements: Li, S, P, Cl, O, Si, Ni, Mn, Co (리뷰 전반 · 특정 조성 계산 없음)
> methods: — (리뷰 · 자체 계산 · 측정 없음)
>
> **저자**: Huamei Li (a,b) · Shenhao Wang (c) · Yuyao Tang (a) · Shou-Hang Bo (a,d) · **Yifan Wu\*** (a · Future Battery Research Center, Shanghai Jiao Tong Univ.) · *Mater. Chem. Front.* 2026 · Review · 접수 2026-08-31 · 채택 2026-11-16 · 온라인 2026-12-08 (advance article — 권 · 쪽 [미확인]).
> **정본 litdb 이웃 (이 리뷰가 인용하고 카드가 이미 있는 것 — 링크만)**: [`shi2020_assb_cathode_contact_loss_fib_sem_tomography`](shi2020_assb_cathode_contact_loss_fib_sem_tomography.md) (= ref 132) · [`minnmann2021_jes_charge_transport_bottlenecks`](minnmann2021_jes_charge_transport_bottlenecks.md) (= 158) · [`strauss2018_cam_particle_size_inactive_ncm622_electronic_percolation`](strauss2018_cam_particle_size_inactive_ncm622_electronic_percolation.md) (= 175) · [`koerver2018_chemomechanical_expansion_partial_molar_volume_operando_stress_ssb`](koerver2018_chemomechanical_expansion_partial_molar_volume_operando_stress_ssb.md) (= 36) · [`kasemchainan2019_critical_stripping_current_dendrite_on_plating`](kasemchainan2019_critical_stripping_current_dendrite_on_plating.md) (= 64) · [`porz2017_li_metal_penetration_inorganic_se`](porz2017_li_metal_penetration_inorganic_se.md) (= 94) · [`doux2020_stack_pressure_assb`](doux2020_stack_pressure_assb.md) (= 85) · [`kalnaus2023_ssb_critical_role_of_mechanics_stress_relief_review`](kalnaus2023_ssb_critical_role_of_mechanics_stress_relief_review.md) (= 2) · [`banerjee2020_interfaces_interphases_assb_review`](banerjee2020_interfaces_interphases_assb_review.md) (= 59) · DFT 쪽: [`richards2016_interface_stability_pseudobinary`](richards2016_interface_stability_pseudobinary.md) (= 60) · [`zhu2015_esw_grand_potential_origin`](zhu2015_esw_grand_potential_origin.md) (= 107) · [`xiao2020_interface_stability_ssb_review`](xiao2020_interface_stability_ssb_review.md) (= 108) · [`xiao2019_cathode_coating_screening`](xiao2019_cathode_coating_screening.md) (= 111).

---

## 0. 결론 먼저 — 우리에게 쓸모 (정직하게: DEM 쪽 중간 · DFT 쪽 낮음)
- **새 자료 · 새 계산 없음** — 저자 명시 *"No primary research results, software or code have been included and no new data were generated or analysed as part of this review."* [인쇄 p.37].  수치는 사실상 하나 (Si 부피 팽창 ~300 % [인쇄 p.6]) 와 그림 속 남의 값뿐이다.
- **DEM · FEM · MPM 계산은 한 번도 나오지 않는다.**  모델 이야기는 Fig. 9(f) 캡션의 *"Phase-field or finite-element simulation"* 과 Fig. 11 · §5 의 *"multiscale modeling"* · *"3D contact mapping"* 필요성 한 줄 정도다.
- 그런데도 **DEM 쪽 문장 셋은 우리 주장에 직접 닿는다** (§9 인용 문장):
  1. 복합양극 = **입자 접촉망** — *"Composite cathodes are granular assemblies of active particles, solid electrolyte particles, conductive additives, binders, and residual pores."* · 외부 압력은 **이산 입자 접촉**으로 전달되고, 같은 공칭 압력에서도 패킹 · 거칠기 · 기공 · 공정 이력 · 지그 컴플라이언스에 따라 접촉 상태가 다르다 [인쇄 p.34 · 크롭 `txt_p34_…`].
  2. **압력 = 시공간 경계조건** — *"pressure should be understood as a spatiotemporal boundary condition … not as a fixed scalar input"* · 냉간 가압 · 캘린더링 · 적층 · 열간 가압이 서로 다른 접촉망과 잔류응력을 남긴다 [인쇄 p.34].
  3. 복합전극은 *"dynamic granular networks rather than static porous structures"* (operando 광학 흐름 근거 · 인용 번호는 어긋남 — §10) [인쇄 p.28 · 크롭 `txt_p28_…`].
- **Table 1 (임피던스 출처 8 줄)** 이 접촉 저항 (contact) 과 수축 저항 (constriction — 실접촉 면적 감소) 을 **다른 줄로 나눈다** [인쇄 p.24].  DEM 의 접촉 면적 · 접촉 수 출력을 어느 저항에 대응시키는지 적을 때 쓸 수 있는 어휘다.
- **DFT 쪽**: §3.1.1 계면 열역학 (식 17 ΔG_rxn < 0) 은 Richards 2016 · Zhu 2015 · Xiao 2019/2020 · Wang 2018 · He 2019 를 **요약만** 한다 — 우리 ESW · 계면 분해 계산에 새로 주는 값 · 방법은 없다 (§7-2).
- ⚠ **식 인용이 세 군데 어긋난다** (식 9 → Griffith 1921 · 식 11 · 식 13 → Monroe 2005) · **Fig. 10 캡션과 그림 패널이 (e) 부터 어긋나고 인용 번호가 (g) 부터 하나씩 밀렸다** (§10).  이 리뷰를 출처로 식 · 그림을 옮길 때 원 논문으로 간다.

## 0-1. ★ 고른 의도 대조
- **후보 표 (S8_candidates.md) 에 이 논문 행이 없다** (검색: 제목 · DOI · 'chemo-mechanical challenges' — 0 건).  1저자가 12-18 에 직접 올린 다섯 편 가운데 다섯째 (N-169) 다.
- 그래서 대조할 '왜' 칸은 1저자 요청 문장 하나다: *"dft, dem 잘 분류해서 써줭"*.

| 요청의 뜻 | 판정 | 어디에 |
|---|---|---|
| DEM 쪽 내용을 DEM 비교 문서로 | **채움** | 접촉 · 적층압 · 입자 접촉망 · Table 1 · 평가 지표 → `comparison_vs_ours_DEM.md` 덧붙임 + 이 카드 §7-1 |
| DFT 쪽 내용을 DFT 비교 문서로 | **채움 (적다)** | §3.1.1 계면 열역학 2 차 인용 → `comparison_vs_ours.md` 덧붙임 한 줄 + 이 카드 §7-2 (값 없음) |
| 섞지 않기 | **채움** | 카드 갈래 = DEM (`type` 줄 · `chemomech` 무리) · DFT 쪽은 '2 차 인용' 표지로만 |

## 1. 한 줄 요약
고체전지에서 삽입 변형 · 상변태 · 계면 반응 · Li 석출/박리 · 적층압이 만든 응력이 계면 박리 · 실접촉 면적 손실 · 전류 재분배 · 셀 임피던스 증가로 이어지고 그 손상이 다시 반응 · 수송을 바꾸는 **되먹임 고리**를 원자 → 입자 → 전극 → 셀 규모로 정리하고, 단일 기계 지표로 안정성을 예측할 수 없는 까닭과 압력 · 전류를 '조건에 따른 설계 변수' 로 다루자는 제안을 하는 리뷰.

## 2. 메타
| 저자 | 저널/년 | DOI | 소재 (SE/CAM) | 연구유형 |
|---|---|---|---|---|
| H. Li, S. Wang, Y. Tang, S.-H. Bo, **Y. Wu\*** (SJTU) | Mater. Chem. Front. 2026 (advance · 권 · 쪽 [미확인]) | 10.1039/d6qm00813e | 황화물 · 산화물 SE 일반 + 층상 NMC · Si · Li 금속 | 리뷰 (42 쪽 · 참고문헌 176 · 그림 11 · 표 1 · 식 20) |

- 끝 문단: 그림 · 본문 틀 제안에 ChatGPT 를 썼고 그림은 손으로 그렸다고 적었다 [인쇄 p.37 · 크롭 `txt_p37_ai_use_acknowledgement`].

## 3. 핵심 수치 (리뷰에 적힌 것 — 원 논문 미대조)
- Si 부피 팽창 ~300 % [인쇄 p.6].
- Fig. 10 그림 속 Shi 2020 FIB-SEM 공극 2.87 → 3.23 → 9.50 vol % (미사이클 · 첫 충전 · 50 사이클) [판독 Fig. 10] — 정본 [`shi2020_…`](shi2020_assb_cathode_contact_loss_fib_sem_tomography.md) 카드 값과 같다 [우리 대조].  ⚠ 캡션은 이 패널을 Nie 2018 (ref 131) 로 인용한다 (§10).
- 그 밖의 적층압 · 임계전류 · 탄성률 숫자는 **없다** — 정성 서술만 (예: *"pressure must be optimized rather than maximized"* [인쇄 p.10]).

## 4. 방법 · 다룬 모델 계열 (리뷰가 쓴 식 — 크롭 `eq_01…eq_20`)
| 식 | 내용 | 절 · 쪽 | 비고 |
|---|---|---|---|
| 1–3 | ε_ch = βΔc · σ = C:(ε − ε_ch) · ∂c/∂t = ∇(D∇c) | 2.1.1 · p.3 · p.4 · p.5 | 식 3 은 발산 점 없이 인쇄 |
| 4–5 | Δε_misfit · U = ½ σ:ε_e | 2.1.1 · p.5 | 탄성 에너지 밀도 |
| 6 | σ ∼ C(ε − ε\*) (고유변형) | 2.1.2 · p.6 | 상변태 · 계면 반응 |
| 7 | j_local ≈ I / A_real | 2.1.3 · p.8 | 실접촉 면적 → 전류 집중 |
| 8 | σ ∼ C(ε − ε\*) (적층압 구속) | 2.1.4 · p.10 | refs 71 · 80 |
| 9 | σ ∼ E ε_chem / (1 − ν) | 2.2 · p.13 | ⚠ ref 92 (Griffith 1921) 인용 · Fig. 6 은 E/(1 − ν²) 로 그림 |
| 10 · 15 | σ_eq ≥ σ_y | 2.2 · p.13 / p.15 | 같은 식 두 번 |
| 11 | G ≥ G_c | 2.2 · p.14 | ⚠ ref 93 (Monroe 2005) 인용 |
| 12 | G = G_I + G_II + G_III | 2.2 · p.14 | 혼합 모드 · refs 98–101 |
| 13 | Maxwell 이완 | 2.2 · p.15 | ⚠ ref 93 인용 |
| 14 | De = τ / t_cycle | 2.2 · p.15 | 이완 시간 대 사이클 시간 |
| 16 | ε̇ = A σⁿ exp(−Q/RT) | 2.2 · p.15 | 멱법칙 크리프 |
| 17 | ΔG_rxn < 0 | 3.1.1 · p.18 | 계면 반응 열역학 (DFT 쪽 2 차 인용) |
| 18 | σ_local = K_t σ_avg | 3.1.2 · p.19 | 응력 집중 |
| 19–20 | K_I = Y σ √(πa) · K_I ≥ K_IC | 3.2 · p.21 | 선형 탄성 파괴 |

- **입자 처리 · 접촉 법칙 · 2D/3D · 하중 제거 (탈압)**: 리뷰 안에 **말 없음** (DEM · FEM 계산을 다루지 않는다).

## 5. Figure set
| Fig | 내용 | 우리 활용 |
|---|---|---|
| Fig. 1 (p.4) | 응력 출처 모식 (격자 변형 · 상변태 · 석출/박리 · 적층압) | 발표 도입 개념도 정도 |
| Fig. 2 (p.5) | 삽입 → 화학 변형 → 이웃 SE 구속 | 개념 |
| Fig. 3 (p.7) | 상경계 균열 · 계면 반응 고유변형 | 개념 |
| Fig. 4 (p.9) | 불균일 석출 · 박리 공극 · 필라멘트 | Li 금속 쪽 (우리 흐름 밖) |
| Fig. 5 (p.11) | (a) 적당한 적층압의 이득 · (b) 과도한 압력의 해 (입자 재배열 · 국부 치밀화 · 활물질 균열 · 수송 경로 붕괴) | ★ DEM 쪽 — '압력은 최대가 아니라 최적' 정성 근거 |
| Fig. 6 (p.12) | 기계 지표 (E · 경도 · 파괴인성 · 접착/응집 · 크리프) | 지표 목록 · 식 9 와 ν 항 불일치 (§10) |
| Fig. 7 (p.17) | 기계 진화 ↔ 전기화학 불균일 되먹임 고리 | 개념 |
| Fig. 8 (p.23) | 다중 규모 파괴 전파 (원자 → 셀) | 개념 |
| Table 1 (p.24) | 임피던스 출처 8 줄 (계면상 · 접촉 · **수축** · 수송 · 입계 · 전하전달 · **복합양극 단절** · Li/SE 공극) | ★ DEM 출력 ↔ 저항 어휘 대응 (§7-1) |
| Fig. 9 (p.27) | Li 금속 음극 다중 규모 파괴 (a–j) · (f) 위상장 / FE 모사 그림 | 흐름 밖 · (f) 는 남의 모사 |
| Fig. 10 (p.29) | 복합양극 다중 규모 열화 (NMC 결정 → 입자 균열 → 공극 → 광학 흐름 → 셀) | ★ 남의 영상 모음 · ⚠ 캡션 · 인용 어긋남 (§10) |
| Fig. 11 (p.36) | 실패 고리 → 조건 의존 조절 (3D 접촉 지도 · 다중 규모 모델 필요) | DEM 의 자리 정성 근거 |

## 6. Post-processing
- 리뷰라 자체 후처리 없음.  우리 쪽 작업: 식 20 개 · 표 1 · 문장 8 개를 크롭 (Table 1 은 도구 크롭이 쪽 전체여서 손으로 다시 잘랐다).

## 7. 우리와 대비 — DFT / DEM 나눠서
### 7-1. DEM 쪽 (주 갈래)
- **관련도 중간**: 값은 없고 **어휘 · 틀 · 보고 항목**을 준다.
- ① **공칭 압력 ≠ 국부 접촉 상태** [인쇄 p.34] — 우리 DEM 이 공칭 압력과 접촉망 (접촉 수 · 접촉 면적 분포) 을 같이 내는 까닭을 남의 문장으로 말할 수 있다.
- ② **압력 이력** (냉간 가압 · 캘린더링 · 열간 가압 → 다른 접촉망 · 잔류응력) [인쇄 p.34] — 우리 탈압 (단계 6) · 공정 이력 비교의 정성 근거.  정량 없음.
- ③ **Table 1 의 contact 와 constriction 구분** [인쇄 p.24] — DEM 의 '접촉이 끊겼는가 (contact)' 와 '남은 접촉의 실면적이 줄었는가 (constriction)' 를 따로 보고하는 틀.  ★ composite cathode disconnection 줄 (바인더 크리프 · 입자 재배열 · SE 파괴 → 활물질 고립) 은 우리 퍼콜레이션 · 고립 입자 지표와 같은 말이다.
- ④ **복합양극 손상 지표 목록** [인쇄 p.31]: 입자 균열 분율 · 전극 두께 변화 · 기공 변화 · 굴곡도 변화 · 이온/전자 퍼콜레이션 손실 — 우리가 내는 기공 · 굴곡도 · 퍼콜레이션 출력이 이 목록의 절반을 덮는다 (균열 분율 · 두께 변화는 우리 DEM 밖).
- ⑤ **보고 항목** [인쇄 p.31]: 초기 압력 · 사이클 중 압력 변화 · 지그 종류 · 스프링 상수/컴플라이언스 · 전극 면적 · 정하중/정변위 구분 · 면적 용량 · 로딩 · SE 분율 · 기공 · 초기 밀도.
- DEM 한계 문장 · 소성 · 큰 변형 · 2D/3D · 하중 제거: **말 없음**.

### 7-2. DFT 쪽 (보조 — 2 차 인용만)
- §3.1.1 (p.18): 계면 반응 열역학 ΔG_rxn < 0 (식 17) · 황화물의 좁은 안정창과 산화물 양극 · Li 금속과의 반응을 Richards 2016 (60) · Zhu 2015 (107) · Xiao 2020 (108) · Wang 2018 JACS (109) · He 2019 AEM (110) · Xiao 2019 코팅 선별 (111) 로 요약 [인쇄].  *"first-principles"* 를 말하지만 **값 · 방법 세부 없음** [크롭 `txt_p18_interphase_first_principles`].
- §2.1.2 (p.7): LGPS + Li 분해의 부피 변화 (ref 61) 를 고유변형 출처로 언급 — 숫자 없음.
- 우리 ESW · 계면 분해 카드에 **새로 더할 값 · 방법 없음** — 원 논문 카드 (위 DFT 이웃 넷) 로 간다.

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나
(우리 값 = CLAUDE.md · 정독 지시서: DEM 18 배 연화 · E_eff 1.35 GPa · 순수 SE Heckel P_y 138 MPa / MPM E 1.53 GPa · σ_y 0.30 GPa · ν 0.49 / 랩 기준 순수 SE 기공 10–13 % · 진밀도 1.64 g/cm³ — 고정 · 판정 대상 아님)

| 이름 | 이 리뷰가 주는 것 | 못 주는 것 · 한정어 |
|---|---|---|
| **단계 0** (기공 연산자 · 판정 기준 결과 전 등록) | 보고 항목 목록 (§7-1 ⑤) — 등록 문서의 '조건' 줄 점검표로 | 숫자 없음 |
| **단계 1–3** (3D 메모리 · 2D MPM · 접촉 표현 시험) | Fig. 11 의 *"3D contact mapping"* 필요성 한 줄 | 방법 · 해상도 없음 |
| **단계 4** (3D 순수 SE · σ_y 맞춤) | 황화물은 *"mechanically compliant yet brittle"* — 가압 치밀화와 균열 감수성이 공존 [인쇄 p.15] | 맞춤 표적 없음 |
| **단계 5** (3D 복합 압밀) | ★ 복합양극 = 입자 접촉망 · 공칭 ≠ 국부 압력 [p.34] · 과도한 압력의 해 (재배열 · 국부 치밀화 · 균열 · 수송 붕괴 — p.10 · Fig. 5b · refs 22 · 83) | 곡선 · 값 없음 |
| **단계 6** (탈압 · 되돌아옴) | 압력 이력이 잔류응력 · 접촉망을 바꾼다 [p.34] · 접촉 손실이 압력 아래 일부 되돌아갈 수 있다 [p.31] | 되돌아옴 양 없음 |
| **단계 7** (형상 · 피복 · 수송) | Table 1 의 수송 · 수축 · 단절 줄 · 굴곡도 · 퍼콜레이션 손실 지표 [p.24 · p.31] | 수송 값 없음 |
| **후보 D0** (지금 DEM) | 정성 근거 (접촉망 · 공칭/국부 구분) | 접촉 법칙 · 값 없음 |
| **후보 A′-0 · A · A′ · B · C · C′** | 없음 | — |
| **후보 M0** (균질화 압밀) | 없음 | — |
| **U0–U6** | 없음 | — |
| **R1–R7** | **R5 · R7** 쪽 정성 (접촉 손실 → 전류 집중 · 식 7 j_local ≈ I/A_real) | 영상 · 값은 남의 것 (Fig. 10) |
| **결과 전 대조 항목** | 없음 (리뷰 · 값 없음) | — |

- **재료 · 차원 · 조건 차이**: 리뷰는 Li 금속 음극 · Si 를 절반 가까이 다룬다 · 우리는 황화물 SE + 양극 복합 압밀 · 3D DEM.

## 9. 인용 가능 문장 (표지 그대로)
- "Composite cathodes are granular assemblies of active particles, solid electrolyte particles, conductive additives, binders, and residual pores." [인쇄 p.34 · 원문 인용 158 · 175]
- "… pressure should be understood as a spatiotemporal boundary condition … not as a fixed scalar input." [인쇄 p.34]
- "… composite electrodes are dynamic granular networks rather than static porous structures." [인쇄 p.28 · ⚠ 원문 인용 132 는 어긋난 번호로 보인다 — §10]
- "Local asperities bear disproportionately high load, while poorly contacted regions carry little mechanical or electrochemical current." [인쇄 p.21]
- "Sulfide electrolytes can be mechanically compliant yet brittle, meaning that pressure-assisted densification may coexist with crack susceptibility." [인쇄 p.15]
- "… solid-state batteries are mechanically connected granular solids …" [인쇄 p.32]

## 10. 주의/한계 (over-claim 방지 · 원문 비판)
- **식 인용 어긋남** [우리 대조]: 식 9 (σ ∼ Eε/(1 − ν)) → ref 92 = Griffith 1921 (파괴 · 흐름 논문 — 이 식의 출처가 아니다) · 식 11 (G ≥ G_c) 과 식 13 (Maxwell) → ref 93 = Monroe 2005 (Li/고분자 계면 석출 동역학 · 탄성 변형) — 두 식 다 그 논문의 식이 아니다.
- **식 9 와 Fig. 6 의 ν 항이 다르다**: 본문 (1 − ν) ↔ 그림 E/(1 − ν²) [판독 Fig. 6].  등이축 구속 응력은 (1 − ν) 꼴이 맞다 — 그림 쪽이 다른 식이다 [추정].
- **Fig. 10 캡션 ↔ 그림** [판독 · 우리 대조]: (e) 부터 패널 순서가 캡션과 다르다 (그림 (e) = 복합전극 원상태/충전 XCT ↔ 캡션 (f) · 그림 (f) = 입자 #1–8 ↔ 캡션 (e) · 그림 (g) SEM 은 캡션 설명 없음 · 캡션 (k) 파우치 연표는 그림 패널 없음).  인용 번호도 (g) 부터 하나씩 밀렸다: (g) 131 Nie 2018 (리뷰) 이지만 그림은 Shi 2020 (= 132 · 공극 값 대조로 확인) · (h) 광학 흐름 132 → 133 Sun 2025 Science 이 맞아 보인다 [추정 — 제목으로] · (i) 133 → 134 · (j) 134 → 135 · (k) 135 → 136.  본문 p.28 의 광학 흐름 인용 132 도 같은 밀림.
- Fig. 9(f) 의 출처 (ref 119 Lewis 2023 AEM) 표기 출판사가 Elsevier 로 적혀 있다 [판독] — 사소.
- 정량 근거가 거의 없는 서술 리뷰다 — '압력은 최적화해야 한다' 의 창 (MPa) 은 주지 않는다.  창이 필요하면 Doux 2020 (85) · Li 2025 Nat. Energy (9) · Wu 2024 eScience (22) 로 간다.
- 그림 · 본문 틀에 생성형 도구를 썼다고 밝혔다 (p.37) — 그림 속 남의 데이터 패널은 원 논문으로 확인한다.

## 11. 참고문헌 — 우리가 더 볼 것 (리뷰 목록 서지 그대로)
1. Q. Li, et al., The critical importance of stack pressure in batteries, *Nat. Energy*, 2025, 10, 1064–1073. — 적층압 창 · 카드 없음.
2. Z. Wu, et al., Fabrication pressures and stack pressures in solid-state battery, *eScience*, 2024, 4, 100247. — 제조압 ↔ 적층압 구분 · 카드 없음.
3. K. Taghikhani, et al., Electro-chemo-mechanical finite-element model of single-crystal and polycrystalline NMC cathode particles embedded in an argyrodite solid electrolyte, *Electrochim. Acta*, 2023, 460, 142585. — argyrodite 속 NMC FEM · 우리 MPM 비교 후보 (정본 taghikhani2025 와 다른 논문).
4. D. Bistri, et al., Modeling the chemo-mechanical behavior of all-solid-state batteries: a review, *Meccanica*, 2021, 56, 1523–1554. — 모델 리뷰 (정독 batch_148 에 이름만).
5. T. Sun, et al., Electrode strain dynamics in layered intercalation battery cathodes, *Science*, 2025, 390, 1272–1277. — '동적 입자망' 문장의 실제 출처로 보이는 논문 [추정].

## [미확인] 목록
- 권 · 쪽 (advance article).
- Fig. 10(h) 와 p.28 문장의 실제 출처 (133 Sun 2025 으로 [추정] — 원문 미확인).
- 식 9 · 11 · 13 의 리뷰가 뜻한 원 출처.

## 원문 대조 기록 (2026-12-18)
- 첫 쪽 서지 · 접수/채택/온라인 날짜 · 저자 소속 직접 확인.  SI 언급 0 (본문 · 캡션 · 끝 문단 grep 'Supplementary' · 'ESI' · 'SI').
- 참고문헌 176 개 목록을 정본 카드 slug 와 대조 (위 이웃 목록) · 중복 카드 없음 (Lewis 2019 Trends Chem 등 다른 논문).
- Fig. 10 그림 속 공극 값을 shi2020 카드와 대조 (같음).

## 🔗 관련 카드
- 같은 해 다른 화학-기계 리뷰: [`li2026_electrochemomechanical_coupling_asslmb_review`](li2026_electrochemomechanical_coupling_asslmb_review.md) · [`kang2026_intertwined_electrochemo_mechanical_sulfide_assb_review`](kang2026_intertwined_electrochemo_mechanical_sulfide_assb_review.md) · [`kalnaus2023_ssb_critical_role_of_mechanics_stress_relief_review`](kalnaus2023_ssb_critical_role_of_mechanics_stress_relief_review.md)
- 위상장 · FE 쪽: [`taghikhani2025_electrochemomechanical_phase_field_fracture_assb_composite_cathode`](taghikhani2025_electrochemomechanical_phase_field_fracture_assb_composite_cathode.md) · [`pei2026_crack_dendrite_coevolution_phase_field`](pei2026_crack_dendrite_coevolution_phase_field.md) · [`ning2023_dendrite_initiation_propagation_li_ssb`](ning2023_dendrite_initiation_propagation_li_ssb.md)
- 복합양극 기계 열화: [`koerver2017_capacity_fade_ssb_interphase_chemomechanics_ncm811_thiophosphate`](koerver2017_capacity_fade_ssb_interphase_chemomechanics_ncm811_thiophosphate.md)

## 🗨️ Q&A 로그
- (비어 있음)
