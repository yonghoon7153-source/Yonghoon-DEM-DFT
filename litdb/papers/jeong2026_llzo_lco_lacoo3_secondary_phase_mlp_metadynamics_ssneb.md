<!-- digest 2026-12-18 · 듀엣 세션 (litdb-curator 절차 · 대피 가지 claude/evac-2026-12-16) · status N-174 · 정독 213
     업로드 파일 = '20. SE cathode secondary phase MLIP.pdf' (본문 11 쪽) · '20. Sup SE cathode secondary phase MLIP.pdf' (SI 7 쪽 · Fig. S1–S7 · 참고문헌 S1–S2). 서지는 PDF 첫 쪽에서 직접 확인했다.
     ⚠ 이 논문은 **산화물 고체전해질 LLZO (가넷) / LiCoO₂ (LCO) 계면** 에서 생기는 이차상 LaCoO₃ 의 형성 경로를 AIMD → 기계학습 퍼텐셜 (Behler–Parrinello NNP) 메타다이나믹스 → DFT+U SS-NEB 로 훑은 **계산 전용** 논문이다.
       황화물 · argyrodite 가 아니다 — 우리 물성 4축 (A–D) 에 행을 만들지 않는다. 쓰는 곳은 **DFT 쪽 방법 · 보고 규약** (MLP 로 후보를 훑고 DFT+U 로 장벽을 다시 재는 흐름 · 기술자 상관 · 원자 에너지 분해 · AIMD 로 만든 축소 모델).
       **DEM · MPM 내용은 0** — 'GPa 압력' 은 원자 모델에 건 정수압 NPT 이고, 원문 스스로 "소결 조건을 재현하려는 것이 아니다" 라고 적었다 (본문 p.6 · `txt_p6_gpa_not_sintering.png`).
     크롭 26 장 = 도구 그림 13 (본문 Fig. 1–6 · SI Fig. S1–S7) + 근거 문단 13 (손 · 300 dpi · 본문 PDF).
     원해상도로 본 것: 26 장 전부 (한 장씩). 그림 눈금에서 읽은 값은 전부 **[판독]** (figure-read ≈) 이다.
     표지: [인쇄] = 원문에 적힌 값 · [판독] = 그림 눈금에서 읽은 값 · [카드 산술] = 식을 밝힌 환산 · [추정] = 원문이 말하지 않은 해석 · [미확인] = 원문 전수에 없음 또는 원문 밖 지식.
     원문 저작권: CC-BY 4.0 (ACS AuthorChoice) — 그래도 카드는 우리 말로 쓰고 원문 인용은 짧게만 했다.
     우리 W · ΔW · σ̄ 수치 (DEM 03) 와 Li₂S 도핑 장벽 · 에너지 값은 싣지 않는다 (위치만). 우리 DFT 쪽도 값 없이 위치만 댄다. -->

# Exploring Secondary Phase Formation at the Solid-Electrolyte/Cathode Interface from Machine-Learning-Accelerated Atomistic Simulations — W. Jeong, L. F. Wan (*ACS Nano* **2026**, ASAP)

> slug `jeong2026_llzo_lco_lacoo3_secondary_phase_mlp_metadynamics_ssneb` · DOI `10.1021/acsnano.6c20227` · type `comp — AIMD (VASP PBE · 2000 K · LLZO[100]/LCO[100]·[110]·[104]) + PBE+U 단일점 (Co 산화 상태 · 배위수) + MLP (Behler–Parrinello NNP · SIMPLE-NN · La–Co–O) + 무작위 전구체 2217 개 + PLUMED 환경 유사도 메타다이나믹스 + 5 영상 SS-NEB (DFT+U) + 2560 원자 축소 모델 0–4 GPa 메타다이나믹스` · PDF `litdb/inbox/20. SE cathode secondary phase MLIP.pdf` (+ `20. Sup …`) · digested 2026-12-18 · status ✅ · 태그 **[외부]**

> elements: La, Co, O (AIMD 는 Li, Zr 포함)
> methods: AIMD, DFT+U, MLIP, metadynamics, SSNEB, Voronoi

> **저자**: **Wonseok Jeong\*** (LLNL · 현 NIST [인쇄 · p.1 각주]) · **Liwen F. Wan\*** (LLNL) — 두 사람뿐 · 접수 2026-10-20 · 수정 2026-11-23 · 수락 2026-11-25 [인쇄 · p.1] · 권 · 쪽은 ASAP 이라 'XXXX, XXX, XXX−XXX' 로 찍혀 있다 [인쇄] · Data/Code Availability 문단 **없음** (본문 · SI 전수 검색).
> **이웃 카드 (링크만)**: [`yuan2026_llzo_phase_instability_fracture_mlff`](yuan2026_llzo_phase_instability_fracture_mlff.md) (같은 그룹 L. F. Wan · LLZO MLFF) · [`miara2015_llzo_cation_dopants_cathode_interphases`](miara2015_llzo_cation_dopants_cathode_interphases.md) (본문 ref 6 · LLZO/양극 열역학 반응 산물) · [`zhu2016_first_principles_interface_stability_assb`](zhu2016_first_principles_interface_stability_assb.md) (본문 ref 5) · [`clausnitzer2024_degradation_mechanisms_cathode_llzo`](clausnitzer2024_degradation_mechanisms_cathode_llzo.md) (LLZO/양극 열화 · comparison 의 [Claus24Gar]) · [`haruyama2017_cation_mixing_co_diffusion_lco_lps`](haruyama2017_cation_mixing_co_diffusion_lco_lps.md) · [`ncube2026_ionic_interdiffusion_lco_lgps_multiscale`](ncube2026_ionic_interdiffusion_lco_lgps_multiscale.md) (LCO/황화물 계면 Co 섞임 — 황화물 쪽 대응) · [`ahmed2026_co_substituted_llzto_sintering_atmosphere`](ahmed2026_co_substituted_llzto_sintering_atmosphere.md) · [`barai2021_delamination_cathode_llzo_multiscale`](barai2021_delamination_cathode_llzo_multiscale.md) · [`burov2026_li_llzo_charge_transfer_mlmd`](burov2026_li_llzo_charge_transfer_mlmd.md) · [`guo2025_kinetic_cathode_se_interface`](guo2025_kinetic_cathode_se_interface.md) · [`wang2026_garnet_ssb_failure_characterization_review`](wang2026_garnet_ssb_failure_characterization_review.md)
> **이 카드에서 실제로 본 그림**: 위 머리 주석 그대로 (26 장 전부 원해상도).

---

## 0. 결론 먼저 — 이 논문을 어디에 쓰나

### 0-1. 판정 다섯

1. **분류 = DFT 쪽 EXTERNAL · 방법만 · DEM 0**. 산화물 LLZO/LCO 계면의 원자 수준 이차상 형성 경로 논문이다. argyrodite 물성 4축 · ESW · 우리 정본 값과 같은 줄에 놓을 숫자가 없다. 입자 · 압착 · 기공 · 탄성률 · 소결 압력 측정은 전혀 없고, 'GPa' 는 원자 모델의 정수압 NPT 다 (원문 스스로 실제 소결 조건이 아니라고 적음 · p.6) → `comparison_vs_ours_DEM.md` · `INDEX_DEM.md` 에 행을 만들지 않는다 (§7-2).
2. **핵심 주장** = 계면에서 La · Co 가 섞이면 (AIMD · [100] 계면이 가장 심함) 페로브스카이트 LaCoO₃ 가 생기는데, 그 무질서 → 결정 전이의 장벽은 **부피가 줄어드는 경로일수록 낮다** (ΔV 와 장벽의 상관 r = 0.44 [인쇄 · p.5]). 그러니 **압력은 LaCoO₃ 생성을 돕는다** — 2560 원자 축소 모델에서 3 · 4 GPa 는 20 ns 뒤 에너지가 ≈ 10 meV/atom 더 낮다 [인쇄 · p.6 · Fig. S7]. 결론의 처방도 '압력 · 부피 구동 LaCoO₃ 핵생성을 줄이는 공정' 이다 (p.7).
3. **방법이 가장 쓸모 있다** — MLP 로 2217 개 무작위 전구체를 메타다이나믹스로 밀어 248 개가 페로브스카이트에 닿았고, 100 개를 골라 DFT+U SS-NEB 로 다시 재서 76 개가 수렴했다 [인쇄 · p.4 · `txt_p4_workflow_counts.png`]. 그리고 **MLP 와 DFT+U 를 같은 이완 영상 위에서 비교한 수치** (상대 에너지 Pearson r = 0.90 · 장벽 순위 Spearman ρ = 0.84 · MLP 가 장벽을 높게 줌) 를 SI 에 낸다 [인쇄 · p.4 · Fig. S5]. '어디까지 MLP 를 믿었나' 를 적는 꼴로 가져올 만하다.
4. **수치를 그대로 인용하면 안 되는 이유 셋** — ① 메타다이나믹스는 LaCoO₃ 쪽으로 **치우친 CV** 를 쓴다 (원문 "not intended to provide an unbiased survey" [인쇄 · p.9]) → 경로 통계는 물리적 동역학이 아니다. ② 장벽 단위가 그림마다 **eV (Fig. 3b · S6) ↔ eV/atom (Fig. S5)** 로 다르게 찍혀 있다 → PΔV 와 장벽의 크기 비교가 단위에 따라 20 배 달라진다 (§3-3 · 카드 산술). ③ 장벽 정의가 '연속 영상 사이 최대 상승 · 영상 3 개 · climbing image 없음' 이라 참 안장점보다 낮게 나올 수 있다 [추정].
5. **우리 계획과 닿는 자리** = 우리 DFT 갈래의 '아직 못 하는 것' (comparison §H 의 운동학 공백 · 계면상 수송 공백 [Claus24Gar] · LCO/황화물 Co 섞임 [Haru17] · [Ncube26]) 에 방법 원전 하나를 더한다. DEM 계획 (단계 0–7 · 후보 · U · R) 에는 **말 없음**.

### 0-2. ★ 고른 의도 대조 (1저자 말: "첫번째 논문이고 dft, dem 잘 분류해서 써줭")

| 의도의 문장 | 원문이 채우나 | 위치 · 값 · 조건 |
|---|---|---|
| DFT 쪽으로 쓸 것이 있나 | **채움** (방법 · 보고 규약 · 값 대조는 없음) | AIMD 설정 (p.4 · p.8) · PBE+U 단일점 Co 산화 상태 (Fig. S4) · MLP 학습 · RMSE (p.8 · `txt_p8_nnp_rmse.png`) · SS-NEB (p.9) · MLP↔DFT+U 대조 (Fig. S5) |
| DEM 쪽으로 쓸 것이 있나 | **없음** | 'GPa' 는 원자 모델 정수압 · 원문 스스로 소결 조건 아님 (p.6) · 입자 · 기공 · 응력–변형 0 |
| 둘을 섞지 않고 나눠 쓰기 | **채움** (카드 판정) | DFT 표 (`comparison_vs_ours.md` §J) 에만 행 · DEM 표 · `INDEX_DEM.md` 행 없음 · 압력 결과를 우리 가압 계획과 잇지 않음 (§7-2) |
| 우리 물질 (황화물 argyrodite) 과 바로 비교 | **안 채움** | 산화물 LLZO/LCO · La–Co–O 만 · Li · Zr · S 없는 축소 모델 |

---

## 1. 한 줄 요약

LLZO/LCO 계면 AIMD (2000 K) 에서 La–Co 섞임을 보고, 그 국소 배위를 본뜬 La–Co–O 무질서 구조를 MLP 메타다이나믹스로 페로브스카이트 LaCoO₃ 로 밀어 경로를 모은 뒤 DFT+U SS-NEB 로 장벽을 다시 재서 '부피가 줄수록 장벽이 낮다 → 압력이 LaCoO₃ 생성을 돕는다' 를 얻고, 2560 원자 축소 모델 0–4 GPa 메타다이나믹스로 같은 경향을 확인한 계산 논문.

---

## 2. 메타

- **학술지**: *ACS Nano* ASAP (권 · 쪽 미정 · DOI 10.1021/acsnano.6c20227) [인쇄 · p.1].
- **분량**: 본문 11 쪽 (Fig. 1–6) · SI 7 쪽 (Fig. S1–S7 · 참고문헌 S1–S2). 본문이 부르는 SI 항목 (Fig. S1–S7 · MLP↔DFT+U 대조) 은 **전부 SI 에 있다** — SI 누락 없음. SI 는 그림 S1–S7 과 캡션 (+ 참고문헌) 뿐이고, AIMD · PBE+U 단일점 세부는 본문 (p.4 · Methods p.8) 에 있다.
- **흐름**: Step 1 AIMD → Step 2 MLP 메타다이나믹스 + SS-NEB → Step 3 축소 모델 압력 메타다이나믹스 (본문 Fig. 1 모식 · p.2).
- **계산 코드**: VASP (DFT · AIMD) · SIMPLE-NN (NNP) · LAMMPS + PLUMED (MD · 메타다이나믹스) · RandSpg (무작위 구조) · Packmol (축소 모델) · SPINNER (결정 후보) [인쇄 · p.8–9].
- **데이터 · 코드 공개**: 문단 없음 [미확인 · 본문 · SI 전수 검색].
- **본문 오타 하나**: 서론 이온 전도도 "(0.1−1) mS/cm−1" — 단위가 두 번 뒤집혔다 [인쇄 · p.1 · `txt_p1_conductivity_unit.png`]. 값에는 영향 없음.

---

## 3. 핵심 수치 (★ 전부 쪽 · 그림 표지 병기)

### 3-1. Step 1 — 계면 AIMD 와 Co 산화 상태

| 양 | 값 | 위치 |
|---|---|---|
| AIMD 조건 | 스핀 분극 PBE (U 없음) · 2000 K · NVT · 60 ps · 1 fs [인쇄] | 본문 p.4 · p.8 |
| 계면 | LLZO[100] / LCO[100] · [110] · [104] [인쇄] | 본문 p.2 · Fig. 2 · S1 · S2 |
| 셀 | LLZO 8 f.u. + LCO[110] 51 f.u. · LCO[104] 44 f.u. [인쇄] | SI p.2 |
| 원자 수 (PBE+U 단일점 셀) | 372–396 [인쇄] | 본문 p.8 (Methods) |
| 섞임 판정 | Co–O 거리 ≤ 2.64 Å 로 Co 배위수 [인쇄] | 본문 p.4 · p.8 · SI p.4 (Fig. S4 캡션) |
| 가장 많이 섞이는 계면 | [100] [인쇄] | 본문 p.4 · Fig. S3 |
| 섞임 분율 (60 ps 끝) | [100] ≈ 0.45 · 나머지 ≈ 0.25–0.35 [판독] | Fig. S3 |
| 평균 Co–O 배위수 | [100] 5.1 → ≈ 4.5 · [104] 5.6 → ≈ 4.3 · [110] 5.2 → ≈ 4.1 [판독] | Fig. S3 |
| CN6 Co 감소 시작 | ≈ 13–15 ps ([100] · [110]) · ≈ 20–40 ps ([104]) [판독] | Fig. 2b · S1b · S2b |
| PBE+U 단일점 | U_Co = 3.32 eV · 0 · 5 · 10 · 20 · 40 · 60 ps 의 18 스냅숏 · 15 개 1 × 10⁻⁵ eV 수렴 · 2 개 ≤ 8.5 × 10⁻⁵ eV 로 남김 · [100] 20 ps 뺌 → 17 개 [인쇄] | 본문 p.4 · p.8 (Methods) · SI p.4 (Fig. S4 캡션) |
| Co 자기 모멘트 | 2.2–2.6 μB [인쇄] | 본문 p.4 · Fig. S4 |
| Co 3d 전자수 | CN6 7.15–7.20 e → CN3 7.29–7.35 e (배위수 하나당 ≈ 0.05 e) [인쇄] | 본문 p.4 · SI p.4 (Fig. S4 캡션 · ≈ 0.05 e) |
| 원문의 단서 | 모멘트 · 전자수만으로 산화 · 환원을 확정하지 않는다 [인쇄] | 본문 p.4 · SI p.4 (Fig. S4 캡션) |

- **원자 수 산술** [카드 산술]: LLZO Li₇La₃Zr₂O₁₂ 1 f.u. = 24 원자 · LCO 1 f.u. = 4 원자 → [110] 셀 192 + 204 = **396** · [104] 셀 192 + 176 = **368**. 원문 범위 '372–396' 의 아래끝과 4 원자 어긋난다 ([100] 셀의 LCO f.u. 는 안 적혀 있다 [미확인]).

### 3-2. MLP (Behler–Parrinello NNP)

| 양 | 값 | 위치 |
|---|---|---|
| 학습 구조 | ≈ 80 원자 La₂Co₃O₆ · La₂Co₃O₇ · La₂CoO₄ · LaCoO₃ 를 녹이고 (4500 K · 4.5 ps · 3 fs) → 1800 K 8 ps (2 fs) → 200 K/ps 로 300 K 까지 식히고 → 500 K 4 ps 풀림 · 단계 사이 셀 이완 · **스핀 없는 DFT** [인쇄] | 본문 p.8 |
| 결정 후보 | SPINNER · 50 meV/atom 안 · Materials Project 항목 [인쇄] | 본문 p.8 |
| 대칭 함수 | 동경 24 + 각 108 · 컷오프 6 Å [인쇄] | 본문 p.8 |
| 망 | 2 × 70 tanh · PCA + whitening · L2 1 × 10⁻⁸ · 검증 1/5 [인쇄] | 본문 p.8 |
| RMSE | 5.1 meV/atom · 0.29 eV/Å · 8.8 kbar [인쇄] | 본문 p.8 · `txt_p8_nnp_rmse.png` |
| SS-NEB 극소 · 안장 위 parity (스핀 없는 DFT 대비) | ≈ 20 meV/atom 어긋남 · 원문 표현 "rigid shift" [인쇄] | 본문 p.9 · Fig. 6 · `txt_p9_rigid_shift.png` |
| 실제 어긋남 모양 | parity 근처 ≈ −7.55 eV/atom 에서는 거의 맞고, −7.0 근처에서는 ≈ 0.05 eV/atom 아래 [판독] → **강체 이동이 아니라 에너지에 따라 커지는 어긋남** | Fig. 6a |

### 3-3. Step 2 — 무작위 전구체 · 메타다이나믹스 · SS-NEB

| 양 | 값 | 위치 |
|---|---|---|
| 무작위 구조 | RandSpg · 4 f.u. (20 원자) · 부피 ±30 % · NPT 100 → 1000 → 100 K (10 + 10 ps) + 0 K 이완 [인쇄] | 본문 p.9 |
| 거르기 | > 300 meV/atom · 부피 · 이미 LaCoO₃ 인 것 빼고 → **2217** 개 [인쇄] | 본문 p.4 · p.9 |
| 메타다이나믹스 | 500 K NPT (100 → 500 K 10 ps + 1 ps 평형) · PLUMED Piaggi–Parrinello 환경 유사도 CV (La–O · Co–O · Co–Co · La–La · 커널 0.3 Å) · 10 스텝마다 바이어스 · 2 ns [인쇄] | 본문 p.9 · `txt_p9_metadynamics_settings.png` |
| 원문 단서 | CV 가 LaCoO₃ 꼴 국소 질서 쪽으로 치우침 · "not intended to provide an unbiased survey" [인쇄] | 본문 p.9 |
| 페로브스카이트 도달 | **248** / 2217 → 100 개 골라 SS-NEB [인쇄] | 본문 p.4 · `txt_p4_workflow_counts.png` |
| SS-NEB | 5 영상 · 스핀 분극 DFT+U (U 3.32) · k 간격 0.3 Å⁻¹ · 스프링 5 eV/Å² · 위치 + 셀 최적화 · **climbing image 없음** · 장벽 = 연속 영상 사이 가장 큰 앞 방향 상승 [인쇄] | 본문 p.9 · `txt_p9_ssneb_settings_a.png` · `_b.png` |
| 수렴 · 0 아닌 장벽 | **76** / 100 [인쇄] | 본문 p.4 |
| MLP ↔ DFT+U (같은 이완 영상) | 상대 에너지 Pearson r = **0.90** · 장벽 Spearman ρ = **0.84** · MLP 가 장벽을 높게 [인쇄] | 본문 p.4 · Fig. S5 · `txt_p4_mlp_vs_dftu.png` |
| 장벽 범위 | DFT+U 0–0.25 · MLP 0.03–0.40 (축 표지 eV/atom) [판독] | Fig. S5a 오른쪽 |
| 구조 대조 | Co–O 봉우리 ≈ 1.85–1.95 Å · O–Co–O 각 ≈ 90° 봉우리 + 175° 꼬리 (MLP 쪽이 165–180° 가 더 많음) [판독] | Fig. S5b |
| 가장 높은 안쪽 영상 Co–O | 1.90 → 1.94 Å [인쇄] | 본문 p.5 |
| Co 모멘트 | 극소 2.9–3.0 μB → 페로브스카이트 끝 중앙값 2.1 μB [인쇄] | 본문 p.5 |
| 부피 (Å³/atom) | 극소 14.1 (표준편차 1.1) · 안장 15.2 · 페로브스카이트 11.7 [인쇄] | 본문 p.5 |
| 기술자 상관 | ΔV ↔ 장벽 r = 0.44 ('가장 강함' · p.5) · Co Voronoi ΔV r = 0.52 (Fig. S6) [인쇄] | 본문 p.5 · `txt_p5_strongest_dV.png` · Fig. S6 |
| 압력 항 | G = E + PV · E_b → E_b + PΔV [인쇄] | 본문 p.5 · `txt_p5_pressure_PdV.png` |
| Fig. 3b 구간 평균 (ΔV Å³/atom → 장벽) | −2.6 → ≈ 0.024 · −1.1 → 0.063 · 0.4 → 0.086 · 1.9 → 0.117 · 3.4 → 0.127 · 4.8 → 0.122 · 6.3 → 0.177 [판독] | Fig. 3b |
| Fig. S6 구간 평균 (Co Voronoi ΔV → 장벽) | −1.0 → ≈ 0.044 · 0.0 → 0.070 · 1.1 → 0.087 · 2.2 → 0.120 · 3.3 → 0.142 · 4.4 → 0.128 · 5.5 → 0.177 · 날 값 최대 ≈ 0.25 [판독] | Fig. S6 |

**PΔV 크기 견주기** [카드 산술 · 1 GPa · Å³ = 6.2415 meV]:
- **읽기 A — 장벽이 셀 (20 원자) 당 eV 일 때** (Fig. 3b · S6 축 표지 'eV'): 구간 1 칸 ΔV ≈ 1.1 Å³/atom [판독 · Fig. S6 구간 간격] → 22 Å³/셀 → PΔV ≈ **137 meV / GPa** (4 GPa 에서 ≈ 0.55 eV). 장벽이 ≤ 0.25 eV [판독] 이니 **1–2 GPa 만으로 장벽 차이를 다 지운다**.
- **읽기 B — 장벽이 eV/atom 일 때** (Fig. S5 축 표지 'eV/atom'): PΔV ≈ **6.9 meV/atom / GPa** (4 GPa 에서 ≈ 27 meV/atom) vs 장벽 ≈ 0.1 eV/atom [판독] → 장벽의 몇 십 % 를 바꾸는 정도.
- Fig. S5 왼쪽 축 E − E₀₀ 가 −0.2 … 0.25 **eV/atom** [판독] 로 찍혀 있어 B 쪽이 그럴듯하지만, 같은 값을 Fig. 3b 는 'eV' 로 적었다 → **정규화 [미확인]**. 장벽 수치를 다른 계와 견줄 때 이 단위를 먼저 확인해야 한다.
- 열 에너지 비교: kT(500 K) = 43 meV · kT(1000 K) = 86 meV [카드 산술].

### 3-4. Step 3 — 2560 원자 축소 모델과 압력

| 양 | 값 | 위치 |
|---|---|---|
| 모델 | Packmol · 2560 원자 · AIMD 마지막 10 ps 의 Co–O · La–O · Co–Co · La–La 배위 통계로 구성 [인쇄] | 본문 p.6 · `txt_p6_step3_reduced_model.png` |
| 빠진 것 | Li · Zr · 에피택시 변형 · LLZO/LCO 경계 [인쇄] | 본문 p.6 |
| 퍼텐셜 | 스핀 없는 MLP (U 없음) [인쇄] | 본문 p.6 |
| 메타다이나믹스 | 1000 K NPT · 0 · 2 · 3 · 4 GPa · 유사도 > 0.7 원자 강조 [인쇄] | 본문 p.6 · Fig. 4 |
| 원문 단서 | "GPa-scale pressures are not intended to reproduce practical sintering conditions directly" [인쇄] | 본문 p.6 · `txt_p6_gpa_not_sintering.png` |
| 20 ns 뒤 | 3 · 4 GPa 가 ≈ 10 meV/atom 더 낮음 [인쇄] | 본문 p.6 · Fig. S7 (Savitzky–Golay 평활) |
| Fig. S7 판독 | 0 GPa ≈ −7.343 (초반) → ≈ −7.352 (24 ns) · 3 / 4 GPa 후반 ≈ −7.360 ~ −7.362 · 2 GPa 는 20.5 ns 근처 ≈ −7.338 로 튐 eV/atom [판독] | Fig. S7 |
| 4 GPa 부피 · 에너지 | 부피 ≈ −4 % · 총 에너지는 거의 평평 [인쇄] | 본문 p.6–7 · Fig. 5 |
| Fig. 5 판독 | 총 부피 ≈ 12.9 → 12.3 Å³/atom · 총 에너지 ≈ −7.35 평평 · La 원자 에너지 ≈ −12.36 → −12.43 · Co ≈ −8.18 → −8.13 · O ≈ −5.40 → −5.42 eV · O 부피 ≈ 13.5 → 12.9 Å³ [판독] | Fig. 5 |
| Voronoi 면 수 | O 16.4 → 16.0 · Co ≈ 11.8 · La 14.7 → 15.6 [인쇄] | 본문 p.7 |
| 원문 읽기 | 압력에서 La 가 안정해지고 Co 는 조금 불안정 · O 는 조금 안정 [인쇄] | 본문 p.7 |
| 평균 CV (25 ns) | ≈ 0.2–0.25 [판독] — 결정화가 끝난 상태가 아님 | Fig. 4b |

---

## 4. DFT / 계산 방법 ★ (본문 p.4 · p.8–9 Methods · SI Fig. S1–S5 캡션 p.2–5)

### 4-1. 적힌 것

- **DFT 공통**: VASP · PBE · 300 eV · k 간격 0.3 Å⁻¹ · 수렴 판정 20 meV/atom · 10 kbar · 0.3 eV/Å [인쇄 · p.8].
- **AIMD**: 스핀 분극 PBE · **U 없음** · 2000 K · NVT 60 ps · 1 fs [인쇄 · p.4 · p.8]. 고온은 섞임을 계산 시간 안에 보려는 가속 — 실제 소결 온도 · 시간과의 대응은 원문이 대지 않았다 [미확인].
- **PBE+U 단일점**: U_Co = 3.32 eV · 스냅숏 17 개 · Co 모멘트 · 3d 전자수 (Fig. S4) [인쇄 · p.4 · p.8 · SI p.4].
- **MLP 학습 데이터**: **스핀 없는 DFT** (U 없음) [인쇄 · p.8].
- **SS-NEB**: **스핀 분극 DFT+U** · 셀 포함 최적화 · 영상 5 · CI 없음 [인쇄 · p.9].
- **축소 모델**: 스핀 없는 MLP [인쇄 · p.6].

### 4-2. 수준이 섞이는 자리 (카드 판정)

| 단계 | 에너지 수준 | 문제 |
|---|---|---|
| MLP 학습 · Fig. 6 parity | 스핀 없음 · U 없음 | — |
| 장벽 (SS-NEB) | 스핀 분극 · U 3.32 | MLP 와 다른 해밀토니안 → Fig. S5 가 이 둘을 잇는 유일한 다리 (r 0.90 · ρ 0.84) |
| Step 3 압력 결과 | 스핀 없는 MLP | Co 자성 (극소 2.9–3.0 μB → 페로브스카이트 2.1 μB · p.5) 변화가 에너지에 안 들어간다 [추정] |

- 원문은 MLP 를 '경로 생성기' 로 쓰고 장벽은 DFT+U 로 다시 쟀다고 밝힌다 — 이 구분은 옳다. 다만 **Step 3 의 압력 결론 (10 meV/atom) 은 DFT+U 로 다시 재지 않은 MLP 값** 이다.

### 4-3. 안 적힌 것

- SS-NEB 셀 크기 (20 원자 그대로인지) · k 점 수 [미확인].
- 장벽이 셀당인지 원자당인지 (§3-3) [미확인].
- 메타다이나믹스 가우스 높이 · 폭 · bias factor [미확인 · '10 스텝마다' 만 적힘].
- 축소 모델 메타다이나믹스의 반복 수 (압력마다 궤적 하나로 보임) [미확인].
- AIMD 의 LLZO 조성 (Al · Ga · Ta 도핑 여부) · 정방 / 입방 상 [미확인].

---

## 5. Figure set ★ (크롭 26 장 = `litdb/figures/jeong2026_llzo_lco_lacoo3_secondary_phase_mlp_metadynamics_ssneb/`)

| 무엇 | 파일 | 본 방법 |
|---|---|---|
| 본문 Fig. 1 (세 단계 흐름 모식) | `fig_1.png` | 원해상도 · 캡션은 'phase transformation.' 에서 끊음 (도구가 본문까지 붙였음 · `caption_fix`) |
| 본문 Fig. 2 (LLZO[100]/LCO[100] AIMD 스냅숏 · Co 배위수 시간 변화) | `fig_2.png` | 원해상도 |
| 본문 Fig. 3 (메타다이나믹스 경로 · ΔV ↔ 장벽) ★ | `fig_3.png` | 원해상도 |
| 본문 Fig. 4 (축소 모델 0–4 GPa 스냅숏 · CV 시간 변화) | `fig_4.png` | 원해상도 |
| 본문 Fig. 5 (압력에 따른 부피 · 원자 에너지 분해) | `fig_5.png` | 원해상도 |
| 본문 Fig. 6 (MLP parity · 스핀 없는 DFT 대비) | `fig_6.png` | 원해상도 |
| SI Fig. S1 · S2 (S1 = LLZO[100]/LCO[110] · S2 = LLZO[100]/LCO[104] 계면 AIMD) | `fig_S1.png` · `fig_S2.png` | 원해상도 |
| SI Fig. S3 (섞임 분율 · 평균 배위수) | `fig_S3.png` | 원해상도 |
| SI Fig. S4 (PBE+U 모멘트 · 3d 전자수) | `fig_S4.png` | 원해상도 |
| SI Fig. S5 (MLP ↔ DFT+U · 구조 분포) ★ | `fig_S5.png` | 원해상도 |
| SI Fig. S6 (Co Voronoi ΔV ↔ 장벽) | `fig_S6.png` | 원해상도 |
| SI Fig. S7 (압력별 에너지 시간 변화) | `fig_S7.png` | 원해상도 |
| 근거 문단 13 | `txt_p1_conductivity_unit` · `txt_p4_workflow_counts` · `txt_p4_mlp_vs_dftu` · `txt_p5_strongest_dV` · `txt_p5_pressure_PdV` · `txt_p5_fig3_caption_10000` · `txt_p6_step3_reduced_model` · `txt_p6_gpa_not_sintering` · `txt_p8_nnp_rmse` · `txt_p9_rigid_shift` · `txt_p9_metadynamics_settings` · `txt_p9_ssneb_settings_a` · `txt_p9_ssneb_settings_b` (.png) | 원해상도 (300 dpi) |

- 도구 캡션 가운데 fig_2 · 4 · 5 · 6 · S4 · S5 는 도구 상한 900 자에서 잘려 있다 (내용은 원문 그대로).
- 모음 그림 (검토용): `jeong2026_llzo_lco_lacoo3_secondary_phase_mlp_metadynamics_ssneb_sheet.png` (26 장 · 저장소 밖 · `/mnt/project-files/litdb_sheets/`).

---

## 6. Post-processing ★

- **섞임 판정**: Co–O 2.64 Å 컷오프 배위수 · CN6 Co 비율 시간 변화 (Fig. 2b · S1b · S2b · S3).
- **산화 상태**: Bader 아닌 **자기 모멘트 · 3d 전자 점유** 로 봄 (Fig. S4). 원문 스스로 이것만으로 산화 · 환원을 확정하지 않는다고 적었다.
- **결정화 판정**: Piaggi–Parrinello 환경 유사도 (LaCoO₃ 기준) · 원자별 > 0.7 이면 '결정 꼴' (Fig. 4).
- **기술자 상관**: ΔV · Co Voronoi ΔV · 배위수 변화 등과 장벽의 Pearson r (Fig. 3b · S6). 구간 평균 + 날 점 산포.
- **원자 에너지 분해**: NNP 의 원자별 에너지 (Behler–Parrinello 는 총 에너지를 원자 합으로 낸다) 로 La · Co · O 기여를 압력별로 가름 (Fig. 5). DFT 로는 정의가 없는 양이라 **MLP 모델 의존** 이다 [추정].
- **Voronoi**: 원자별 부피 · 면 수 (Fig. 5 · S6 · p.7).
- **평활**: Fig. S7 은 Savitzky–Golay 평활 곡선 (창 크기 미기재 [미확인]).

---

## 7. 우리 대비

### 7-1. 우리 DFT 대비 → `our_dft_baseline.md` (방법 대조만 · 물성 4축 행 없음 · 표 = `comparison_vs_ours.md` §J-114)

| 항목 | 이 논문 | 우리 (위치만) | 차이 / 이유 |
|---|---|---|---|
| 계 | 산화물 LLZO/LCO 계면 · La–Co–O 축소 모델 | 황화물 argyrodite (comp1 · modelc) 벌크 · 계면 | 물질 · 질문이 다르다 — 값 대조 없음 |
| 계면 섞임 | AIMD 2000 K 60 ps 에서 Co 배위수 감소 · La–Co 섞임 | comparison §H '계면상 수송 공백' ([Claus24Gar]) · LCO/황화물 Co 섞임 ([Haru17] · [Ncube26]) | 우리는 계면 섞임을 아직 계산하지 않았다 — 이 논문은 산화물 쪽 방법 원전 하나 |
| MD 퍼텐셜 | 자체 NNP (La–Co–O 한정) · RMSE 5.1 meV/atom | 우리 Ea · D 는 범용 MLIP (UMA) MD — AIMD 아님 (`our_dft_baseline.md`) | 둘 다 MLIP 결과를 DFT 수준으로 다시 확인하는 다리가 필요하다 → 이 논문 Fig. S5 꼴 (같은 영상 위 r · ρ) 이 그 다리의 보고 꼴 |
| 장벽 | 5 영상 SS-NEB · CI 없음 · 셀 포함 최적화 | 장벽 인용 시 홉 수 검산 한 줄 (결정 `D-2026-09-27-barrier-hop-count`) | 아래 검산 · 우리 Li₂S 도핑 장벽 값은 싣지 않음 (위치: Li₂S 양극 도핑 카드 · SEI NEB 원장) |
| 운동학 | 치우친 메타다이나믹스 — 경로 모음일 뿐 속도 아님 | comparison §H '운동학 공백' | 이 논문도 운동학 공백을 메우지 않는다 — 원문이 스스로 밝힘 (p.9) |
| 셀 이완 | SS-NEB 가 셀까지 이완 (상전이라 당연) | argyrodite 는 고정셀 + EOS 가 기본 (vc-relax 금지 · 예외는 사용자 허락) | 비-argyrodite 상전이 경로라 우리 규율과 충돌하지 않는다 |
| 상태 선언 | AIMD 스핀 분극 · U 없음 / MLP 스핀 없음 / NEB 스핀 + U — 단계마다 다름 | 보고량 카드: 자성 · 열린 껍질은 상태를 선언해야 스칼라가 정의된다 | 이 논문은 단계별로 선언은 했다 — 다만 수준이 섞인다 (§4-2) |

**홉 수 검산** (장벽을 인용할 때 같이 싣는 줄 · ν₀ = 10¹³ s⁻¹ **가정**) [카드 산술]: 장벽이 '셀당 eV' 라면 0.1 eV (Fig. 3b 구간 평균 대표값 [판독]) 는 1000 K 에서 Γ ≈ 3 × 10¹² s⁻¹ (사실상 장벽 없음) · 500 K 에서 ≈ 1 × 10¹² s⁻¹. 장벽이 'eV/atom' 이라면 20 원자 셀 전체로는 ≈ 2 eV → 1000 K 에서 Γ ≈ 8 × 10² s⁻¹ · 500 K 에서 ≈ 7 × 10⁻⁸ s⁻¹ (대기 수 개월). **단위 하나로 결론이 '즉시' 와 '수 개월' 로 갈린다** — §3-3 의 [미확인] 이 실제로 중요하다.

**비교하면 안 되는 것**: 이 논문의 장벽 · 10 meV/atom · GPa 결과를 우리 SE 계면 · 우리 가압 압력 (MPa) 과 같은 표에 · '압력이 이차상을 돕는다' 를 황화물 argyrodite 냉간 압착의 근거로 (온도 · 압력 · 물질 · 시간척도 전부 다름).

### 7-2. 우리 DEM · MPM 대비 → `our_dem_baseline.md` (분류 결과 = 해당 없음)

| 이 논문 | 우리 DEM / MPM 의 자리 | 판정 |
|---|---|---|
| 0 · 2 · 3 · 4 GPa (원자 모델 정수압 NPT · 1000 K) | 우리 가압 · 압착 (MPa 대 · 입자 규모) | 압력 규모 · 물리 다름 · 원문 스스로 소결 조건 아님 (p.6) → **넣을 것 없음** |
| 부피 −4 % (4 GPa · 원자 부피) | 기공률 · 밀도 곡선 | 결정 내부 부피 변화 · 입자 충전 기공과 다른 양 |
| 실제 소결 압력 · 온도 | — | 원문에 없음 [미확인] |

`comparison_vs_ours_DEM.md` · `INDEX_DEM.md` 에는 행을 만들지 않았다.

---

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나

| 이름 | 이 논문이 주는 것 | 못 주는 것 |
|---|---|---|
| 단계 0 (기공률 연산자 · 판정 기준) | — | 기공률 없음 |
| 단계 1–3 (MPM 메모리 · 2D 코드 · 접촉 표현 시험) | — | 입자 계산 없음 |
| 단계 4 (순수 SE 를 눌러 항복 세기 맞춤) | — | 압착 · 응력–변형 없음 |
| 단계 5–6 (복합 가압 · 탈압) | — | 탈압 (unloading) 없음 · 복합 전극 없음 |
| 단계 7 (눌린 구조의 수송) | — | 수송 계산 없음 (Li 를 뺀 축소 모델) |
| 후보 D0 (지금의 DEM) | 말 없음 | DEM 안 씀 |
| 후보 A′-0 · A · A′ · B · C · C′ · M0 | 말 없음 | — |
| U0–U6 | — | — |
| R1–R7 | — | 계면 점착 · 미끄럼 · 분리 값 없음 |
| DEM 한계 (k) · 소성이 어려운 이유 (l) | **말 없음** | 2D/3D · 소성 · 탈압 항목 해당 없음 |
| 우리 DFT 갈래 (흐름 밖) | ① MLP 로 많은 후보 경로를 만들고 일부를 DFT+U 로 다시 재는 2 단 흐름 + **같은 영상 위 MLP↔DFT 순위 상관 (ρ)** 을 보고하는 꼴 ② 기술자 (ΔV) ↔ 장벽 상관을 구간 평균 + 날 점으로 보이는 꼴 ③ AIMD 배위 통계로 큰 축소 모델을 짓는 꼴 ④ 단위 (eV vs eV/atom) 와 PΔV 를 같이 적어야 압력 해석이 산다는 반면교사 | 황화물 값 · 우리 계 장벽 |
| Li₂S 양극 도핑 트랙 (흐름 밖) | 말 없음 | — |

랩 기준 숫자 (순수 SE 기공률 10–13 % · 진밀도 1.64 g cm⁻³) 와 견줄 문헌 값은 이 논문에 **없다**.

---

## 9. 적용 인사이트 (행동)

1. 우리가 MLIP (UMA) 로 장벽 · 확산을 낼 때, **일부 영상을 DFT 로 다시 재서 순위 상관 (Spearman ρ) 과 절대 어긋남을 함께 적는다** — 이 논문 Fig. S5 꼴.
2. 장벽과 압력 항 (PΔV) 을 견줄 때 **정규화 (셀당 / 원자당) 를 표 머리에 적는다** — 이 논문은 그 한 줄이 없어서 결론의 크기가 20 배 흔들린다 (§3-3).
3. 치우친 CV 로 만든 경로 통계는 '경로가 있다' 의 증거일 뿐 '이 경로가 우세하다' 의 증거가 아니라고 보고한다 (원문 p.9 의 단서를 따라).
4. 고온 AIMD (2000 K) 섞임 결과를 공정 온도로 옮기지 않는다 — 우리 계면 AIMD 를 하게 되면 온도 가속을 따로 적는다.

---

## 10. 주의 / 한계 · 원문 비판 (over-claim 방지)

1. **장벽 단위 불일치** — Fig. 3b · S6 'eV' ↔ Fig. S5 'eV/atom' (같은 값 범위 0–0.25 [판독]). PΔV 결론의 크기가 이 단위에 달렸다 (§3-3 · §7-1 홉 수 검산).
2. **Fig. 3 캡션 'Over 10,000'** ↔ 본문 2217 · 'Over 2000' [인쇄 · `txt_p5_fig3_caption_10000.png` · `txt_p4_workflow_counts.png`]. 거르기 전 수일 수 있으나 캡션이 밝히지 않는다 [추정].
3. **'strongest correlation'** — 본문은 ΔV (r 0.44) 를 가장 강하다고 했는데 SI Fig. S6 의 Co Voronoi ΔV 는 r 0.52 다 [인쇄 · `txt_p5_strongest_dV.png` · Fig. S6]. 본문 표에 넣은 기술자 중에서 가장 강하다는 뜻으로 읽어야 맞다 [추정]. r 0.44 자체도 설명 분산 ≈ 19 % [카드 산술].
4. **'rigid shift'** — Fig. 6a 의 어긋남은 에너지에 따라 커진다 (−7.55 근처 ≈ 0 · −7.0 근처 ≈ 0.05 eV/atom 아래 [판독]). 강체 이동이 아니다.
5. **장벽 정의** — 영상 3 개 (안쪽) · CI 없음 · '연속 영상 사이 가장 큰 상승' → 참 안장점보다 낮게 나올 수 있다 [추정].
6. **20 원자 주기 셀** — 페로브스카이트 '핵' 이 아니라 셀 전체의 집단 변환이다 [추정]. 핵생성 장벽 (계면 에너지 · 임계 크기) 과 다른 양.
7. **치우친 메타다이나믹스** — 원문이 스스로 밝힌 단서 (p.9). 248 / 2217 은 도달률이지 확률이 아니다.
8. **수준 섞임** — 장벽은 스핀 + U · 압력 결과는 스핀 없는 MLP (§4-2). Step 3 결론은 DFT+U 로 확인되지 않았다.
9. **Step 3 통계** — 압력마다 궤적 하나 · 0 과 2 GPa 의 순서가 안 선다 (2 GPa 가 20 ns 근처에서 튐 [판독 · Fig. S7]) · 25 ns 평균 CV ≈ 0.2–0.25 [판독] 로 결정화가 끝나지 않았다. 10 meV/atom 차이는 kT(1000 K) = 86 meV 의 약 1/9 [카드 산술].
10. **Fig. 4 시간축** — Fig. 4b 는 25 ns 까지 그렸는데 Fig. 4a 스냅숏은 27.4 ns [판독] · 어느 압력의 스냅숏인지도 안 적혀 있다 [미확인].
11. **원자 수 어긋남** — [104] 셀 368 원자 [카드 산술] vs 원문 범위 372–396 (§3-1).
12. **축소 모델이 뺀 것** — Li · Zr · 변형 · 실제 계면 경계. LaCoO₃ 이외 경쟁 상 (Li₂CoO₂ · La₂Zr₂O₇ 등 문헌의 계면 산물 · ref 6 [Miara]) 과의 경쟁은 다루지 않는다 [추정 · 원문은 LaCoO₃ 만 목표 상으로 둠].
13. **데이터 · 코드 공개 문단 없음** — NNP · 구조 파일 재사용 불가 [미확인].

---

## 11. 인용 가능 문장 (deck/paper 용 — 표지 그대로)

- *Jeong and Wan (ACS Nano, 2026) combined interface AIMD, a Behler–Parrinello potential for La–Co–O and DFT+U solid-state NEB to map disordered-to-perovskite LaCoO₃ transformations at the LLZO/LCO interface; barriers correlated with the volume change along the path (r = 0.44).* — [인쇄 · p.4–5 · 표현은 우리 것].
- *Barrier rankings from the potential and from DFT+U agreed with Spearman ρ = 0.84 on the same relaxed images, with the potential overestimating barriers.* — [인쇄 · p.4 · Fig. S5].
- ⛔ 쓰지 않을 문장: '압력이 LaCoO₃ 생성을 ≈ 0.5 eV 낮춘다' (단위 [미확인]) · '소결 압력이 계면 이차상을 늘린다' (원문이 소결 조건이 아니라고 밝힘) · '황화물 계면에서도 압력이 이차상을 돕는다' (물질 다름).

---

## 12. [미확인] 목록 (본문 11 쪽 + SI 7 쪽 전수에 없음 · 또는 원문 밖)

- 장벽 정규화 (셀당 eV · 원자당 eV).
- Fig. 3 캡션 '10,000' 의 정체.
- [100] 계면 셀의 LCO f.u. 수 · 372 원자 셀이 어느 것인지.
- LLZO 조성 · 상 (도핑 · 정방 / 입방).
- SS-NEB 셀 크기 · k 점 · 메타다이나믹스 가우스 설정.
- Fig. 4a 스냅숏의 압력 · 시각 (27.4 ns 가 25 ns 축 밖 [판독]).
- Savitzky–Golay 창 크기.
- 실제 소결 온도 · 압력과의 대응 (원문 밖).
- 데이터 · 코드 공개본.

---

## 13. 참고문헌 — 우리가 더 볼 것 (litdb 에 없음 · `ls` · grep 확인)

- Kim et al., *Energy Storage Mater.* **73**, 103842 (2024) — 본문 ref 11 (LLZO/양극 이차상 실험 쪽으로 인용) [서지는 원문 목록 그대로 · 내용 미확인].
- Scheld et al., *Adv. Funct. Mater.* **33**, 2302939 (2023) — 본문 ref 10.
- Feng et al., *Energy Storage Mater.* **73**, 103776 (2024) — 본문 ref 12.
- Vardar et al., *Chem. Mater.* **30**, 6259−6276 (2018) — 본문 ref 1 (LLZO/LCO 계면 반응 실험).
- Yao et al., *Energy Storage Mater.* **71**, 103662 (2024) — 본문 ref 16.
- Piaggi & Parrinello, *J. Chem. Phys.* **150**, 244119 (2019) — 환경 유사도 CV 원전 (방법).
- 이미 있는 카드: ref 5 → `zhu2016_first_principles_interface_stability_assb` · ref 6 → `miara2015_llzo_cation_dopants_cathode_interphases`.

---

## 원문 대조 기록 (이 카드 작성 중 직접 확인한 것 · 2026-12-18)

- 서지: 본문 PDF 첫 쪽 (제목 · 저자 · 소속 · 접수 · 수정 · 수락 날짜 · DOI · CC-BY).
- 중복: `litdb/papers/` 의 jeong* · *llzo* · *lacoo3* 파일 · DOI · 제목 · 'Liwen' grep — 이 논문 카드 없음.
- SI: 본문이 부르는 Fig. S1–S7 전부 SI 7 쪽에 있음 → SI 누락 없음. SI 에 따로 방법 문단은 없다 (S4 캡션이 "details are given in the Methods section" 으로 본문을 부름).
- 근거 문단 13 장 · 그림 13 장: 원해상도로 한 장씩 봄.
- §3-1 원자 수 · §3-3 PΔV · §7-1 홉 수 산술: Python 으로 다시 계산 (1 GPa · Å³ = 6.2415 meV · k_B = 8.617 × 10⁻⁵ eV K⁻¹).
- **2026-12-18 고침 (검수 뒤)**: ① 계면 표지 — 본문 Fig. 2 = LLZO[100]/LCO[100] · SI S1 = LCO[110] · S2 = LCO[104] (§5 표 두 줄 · 본문 p.3 캡션 · SI p.2 캡션 · figures.json 캡션 대조). ② 쪽 표지 — 372–396 원자는 본문 p.8 · 2.2–2.6 μB · 7.15–7.20 → 7.29–7.35 e 는 본문 p.4 · S4 캡션은 SI p.4 (SI p.2 는 S1 · S2 캡션뿐) · [100] 최대 섞임 · AIMD U 없음은 본문 p.4 · Co–O 1.90 → 1.94 Å · Co 모멘트 2.9–3.0 → 2.1 μB 는 본문 p.5. ③ 근거 문단 크롭 13 장 전부 온 줄 경계로 다시 자름 (figures.json `recrop`). ④ 그림에서 읽은 값 (구간 간격 · 장벽 범위 · 시간축) 에 [판독] 표지 보충.
