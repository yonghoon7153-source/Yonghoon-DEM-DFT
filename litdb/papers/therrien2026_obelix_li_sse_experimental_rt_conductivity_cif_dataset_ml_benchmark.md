<!-- digest 초판 2026-12-21 · 듀엣 세션 (litdb-curator 절차 · 대피 가지 claude/evac-2026-12-16) · status N-191 · 정독 250
     ① 업로드 파일 = 정식본 본문 PDF 9 쪽 `litdb/inbox/therrien2026_D1_main.pdf` (sha256 447256026ed88c2d…) · SI PDF 6 쪽 `therrien2026_D1_SI.pdf` (sha256 dcbdbaa63aef1b74…)
        + 대조용 arXiv:2502.14234v2 프리프린트 17 쪽 `therrien2026_D1_preprint.pdf` (sha256 be61d06b7398b088… · git 무시 자리 · 차이는 §2-3)
        + 확인용 자료 둘 (1저자 업로드 · 저장소에 싣지 않음 · 아무것도 실행하지 않음): 전체 표 csv (599 행 · 28 열 · sha256 54f6265ef84d16a9…) · CIF zip (321 개 · `all_randomized_cifs/` · sha256 90f54f781fe6c4ba…). 둘 다 표준 라이브러리 스크립트로 셈만 했다 (§3-6 · §10).
        서지는 정식본 PDF 첫 쪽에서 직접 확인했다. 1저자 업로드 메시지에 붙은 '자료 공개' 문단은 정식본 p.918 문단과 같다.
     ② 쪽 번호: **카드의 'p.910–918' = 인쇄 쪽 = PDF 쪽 + 909** (PDF p.1 = p.910 · … · PDF p.9 = p.918). 크롭 파일 이름 · figures.json 의 page 는 **PDF 쪽** (예: `txt_p5_…` = PDF p.5 = 인쇄 p.914). **SI 는 PDF 쪽 = SI 쪽 (SI p.1–6)**.
     ③ 크롭 30 장 = 도구 10 (Fig. 1–4 · Fig. S1 · Table 1 · S1–S4) 가운데 4 장 다시 자름 (tab_1 = 도구가 쪽 전체 · tab_S2 = 아래에 표 S3 이 섞임 · tab_S3 = 표 S2 전체 + S3 · tab_S1 = 쪽 번호 섞임) + 근거 문단 20 (손 크롭 · 처음 판 셋은 단 경계에서 잘려 전부 다시 잘랐다). 이 논문에는 번호 붙은 식이 없다 (식 크롭 0).
        원해상도로 본 것: 30 장 전부 + 본문 Fig. 4 는 PDF 를 200 dpi 로 다시 렌더하고 크롭 PNG (300 dpi) 의 격자선 · 표지 색 픽셀을 자동 검출해 [판독] 값을 두 번 읽었다 (§5b). SI Fig. S1 은 패널 13 개를 눈으로 봤다.
     ④ 표지: [인쇄] = 원문에 적힌 값 (그림 안에 인쇄된 숫자 포함) · [판독] = 그림 눈금에서 읽은 값 · [카드 산술] = 식을 밝힌 재계산 · [자료 셈] = 1저자가 준 csv · CIF 를 이 카드가 직접 센 값 (원문 값 아님) · [추정] = 원문이 말하지 않은 해석 · [미확인] = 원문 · 자료 전수에 없음.
     ⑤ 우리 W · ΔW · σ̄ 수치 (DEM 03) 와 Li₂S 도핑 장벽 · 에너지 값은 싣지 않는다 (위치만). 우리 MD σ 는 `canonical_registry.json` 이 absolute_sigma 를 금지하므로 위치만 댄다. -->

# OBELiX: a curated dataset of crystal structures and experimentally measured ionic conductivities for lithium solid-state electrolytes — Félix Therrien, Jamal Abou Haibeh, … , Hongyu Guo, Alex Hernández-García, Homin Shin (*Digital Discovery* 5, 910–918, 2026)

> slug `therrien2026_obelix_li_sse_experimental_rt_conductivity_cif_dataset_ml_benchmark` · DOI `10.1039/d5dd00441a` · type `data — 실험 실온 Li 이온전도도 (σ_RT) 599 개 + 조성 · 공간군 · 격자상수 (전부) + CIF 321 개 큐레이션 데이터셋 · 누출 막은 학습/시험 분할 · ML 기준 7 종 (RF · MLP · PaiNN · SchNet · M3GNet · SO3Net · CGCNN) 벤치마크` · PDF `litdb/inbox/therrien2026_D1_main.pdf` + `therrien2026_D1_SI.pdf` (git 무시 자리) · digested `2026-12-21`
> elements: Li, O, P, La, S, Ti, Al, Ge, Zr, Ta, Si, Br, Cl, I, Sn, Se, Ag
> methods: dataset, curation, ICSD, Materials Project, CIF, partial occupancy, random forest, MLP, GNN, PaiNN, SchNet, M3GNet, SO3Net, CGCNN, cross-validation, pretraining, fine-tuning
> 작성: 듀엣 litdb-curator 세션 · 2026-12-21 (KST) · 1저자 12-18 업로드 D1 (N-191)
> **저자**: **Félix Therrien**†\* (Mila) · **Jamal Abou Haibeh**† (Mila · McGill) · Divya Sharma (Mila · U. Montréal) · Rhiannon Hendley (U. Ottawa · NRC) · Leah Wairimu Mungai (Mila · Technical Univ. of Kenya) · Sun Sun · Alain Tchagang · Jiang Su (NRC) · Samuel Huberman (McGill) · **Yoshua Bengio** (Mila · U. Montréal) · **Hongyu Guo**\* (NRC) · **Alex Hernández-García**\* (Mila · U. Montréal) · **Homin Shin**\* (NRC) [인쇄 · p.910]. † 공동 1저자 · \* 교신.
> **출판**: 접수 2025-10-01 · 수락 2025-12-23 · 온라인 2026-01-16 · CC BY 4.0 [인쇄 · p.910]. 학술지 *Digital Discovery* (RSC).
> **자료 공개**: GitHub `NRC-Mila/OBELiX` (csv 또는 xlsx 한 파일 + CIF 321 개 · 그중 '291 개' 에 잡음) · Kaggle 사본 · 실험 전부 OBELiX v1.0.0 (Kaggle DOI 10.34740/kaggle/dsv/11789455) · 벤치마크 코드 · 설정 · 분할 알고리즘 공개 · 기여 양식 [인쇄 · p.918 · `txt_p9_data_availability_321_cif_291_noise.png`]. 이 세션은 그 링크들을 열지 않았다 (읽은 글 속 링크). 1저자가 준 csv · CIF zip 만 셌다.
> **litdb 2 차 인용**: [`jain2026_ml_pipelines_solid_state_electrolyte_design`](jain2026_ml_pipelines_solid_state_electrolyte_design.md) L72 · L201 (ref 88 = 이 논문 arXiv 판) · [`phuthi2026_mlip_ssb_perspective`](phuthi2026_mlip_ssb_perspective.md) L60 — §0-2 에서 대조.
> **이 카드에서 실제로 본 그림**: 위 머리 주석 ③ 그대로 (30 장 전부 원해상도).

---

## 0. 결론 먼저 — 이 논문을 어디에 쓰나

### 0-1. 판정 여섯

1. **분류 = DFT 축 (ML · 데이터 도구) 의 🔧 자료 원전 · DFT 계산 0 · DEM 0**. 문헌에서 모은 **실험** 실온 σ 데이터셋 논문이다. DFT · MD 계산은 한 번도 하지 않았다 (서론에서 "AIMD 는 비싸다" 를 동기로만 씀 · p.910–911). 입자 · 압착 · 기공 계산 0 → `comparison_vs_ours_DEM.md` · `INDEX_DEM.md` 행 없음. 다만 '측정 σ 는 압착 · 소결 · 기공에 달렸다' 는 저자 한계 문장 (p.917) 은 DEM 트랙에 넘길 조건절이다 (§7-2).
2. **데이터 내용** = 599 개 (Laskowski 2023 · LiIon 2023 바탕 + 원문에서 손으로 보탬 + 다른 출처 15) · 전부 조성 · 공간군 · 격자상수 · Z · CIF 321 개 (ICSD 정확 일치 234 + 손 27 + 근접 일치 60) [인쇄 · p.912–913]. 1저자가 준 csv 로 다시 세면 행 599 · 공간군 55 · 원소 55 · 반복 측정 48 묶음 122 개 · 그 RMSD 0.630 · 중앙값 MAD 0.408 (log₁₀ σ) 이 **원문 값과 맞는다** [자료 셈 · §3-6].
3. **벤치마크 결론** = 시험 MAE (log₁₀ σ 단위) RF 1.59 · MLP 1.72 · 3D GNN 2.52–3.08 · 학습 중앙값 예측 2.16 (전체) · 2.81 (CIF 부분집합) [인쇄 · SI Table S1] → **구조를 받는 GNN 이 중앙값 예측보다 겨우 낫거나 못하다**. 저자 해석 = 작은 자료에서 과적합 + 부분 점유 반올림 (p.916). 사전학습 · 무질서 임베딩 (dis-) 도 시험에서는 뚜렷한 이득이 없다.
4. **그러나 이 MAE 들에는 '검열값' 이 섞여 있다** — csv 의 37 개는 숫자가 아니라 `<1E-10` (36) · `<1E-8` (1) 이고, 원문은 이것을 10⁻¹⁵ 에 놓고 그렸다 (p.914 · Fig. 2a). SI Fig. S1 패리티 그림에도 x = −15 열이 그대로 있어 **점수 계산에 −15 로 들어간 것으로 보인다** [판독 · 추정]. 37 개 가운데 36 개가 CIF 를 가진 항목이라 [자료 셈] CIF 부분집합 (321) 의 11 % 가 −15 다 → CIF 중앙값 예측 MAE 2.81 의 약 1.3 이 이 항목들에서 온다 [카드 산술 · §10-3]. 'GNN 이 중앙값 수준' 의 상당 부분이 '측정 한계 아래' 를 맞히지 못한 값일 수 있다 [추정 · 카드 판단 — 원문은 검열값의 점수 처리를 밝히지 않음].
5. **CIF 를 그대로 계산 입력으로 쓰면 안 되는 것이 있다** [자료 셈 · §3-6]: 321 개 중 **26 개는 CIF 조성이 csv 조성과 1 at% 넘게 다르고**, 그 가운데 우리 계에 가까운 것이 둘 — `9yt` Li₆PS₅Cl₀.₂₅Br₀.₇₅ (CIF Li 45.9 / 셀 · 기대 24 · Li 자리를 일반 위치로 잘못 넣어 1.9 배) · `b4c` Li₄SiS₄ (CIF 에 Li 가 하나도 없음). LLTO 넷은 Li 가 빠졌고 LLZO `etz` 는 Li 35.8 / 셀 (기대 56). 공개 CIF 291–292 개는 **분수좌표에 σ 0.01 잡음** 을 넣은 것이다 (p.913 · 격자 10 Å 면 좌표당 ≈ 0.1 Å [카드 산술]). DFT · MD 출발 구조로는 ICSD 원본을 다시 받아야 한다.
6. **우리에게 주는 것 = 세 가지 (값 아님)**: ① 같은 물질의 실험 σ_RT 가 반복 측정 사이에서 log₁₀ 로 RMSD 0.63 (MAD 0.41) 흔들린다는 **외부 산포 기준** — 우리 MD σ 를 실험과 견줄 때 '실험 쪽 오차 띠' 로 쓸 근거 (§7-1). LPSCl 은 OBELiX 안에 세 점 2.05 · 1.3 · 0.033 mS/cm (62 배) [자료 셈]. ② ML 벤치마크 설계 꼴 — 같은 논문 · 같은 조성은 한 쪽에만 두는 분할, 반복 측정 산포를 '실험 오차' 선으로 함께 그리기 (Fig. 4). ③ 데이터 위생 점검표 — 검열값 처리 · CIF 조성 맞대기 · σ 종류 (총/벌크) 표시 · 한 행에 DOI 여럿 섞임 (§9).

### 0-2. ★ 고른 의도 대조 (1저자 말: "첫번째 논문이고 dft, dem 잘 분류해서 써줭" · "본문 읽고 sup 같은거 누락됐다 싶으면 얘기해줘" · 업로드 메시지: 정식본으로 카드 · arXiv 판과 차이 · csv · CIF 로 주장 확인)

| 의도의 문장 | 원문이 채우나 | 위치 · 값 · 조건 |
|---|---|---|
| DFT 쪽으로 쓸 것이 있나 | **일부 — 계산은 0 · 자료와 기준선만** | 실험 σ_RT 599 + CIF 321 (MD · DFT 검증 표적 후보 · 저자도 "MLFF · ab initio 를 OBELiX 부분집합으로 견주는 중" p.917) · 반복 측정 산포 0.63 / 0.41 (p.914) · DFT · MD 설정 0 |
| DEM 쪽으로 쓸 것이 있나 | **없음 (조건절 하나)** | 입자 · 접촉 · 압착 · 기공 계산 0. 한계 문단 "측정 조건 (주파수 · 압력 · 장치) · 미세구조 (입도 · 기공 · 상순도) · 공정 (소결 · 냉/열간 압착) 이 σ 에 영향 · 데이터에 없음" (p.917 · `txt_p8_limitations_measurement_microstructure.png`) 은 'σ_RT 를 재료 상수로 쓰지 말 것' 의 근거 문장으로만 |
| 둘을 섞지 않고 나눠 쓰기 | **채움** (카드 판정) | DFT 표 (`comparison_vs_ours.md` 머리 약칭 · §A 한 행 · §J-0 한 행 · **§J-127**) 에만 · DEM 표 · `INDEX_DEM.md` 행 없음 |
| 정식본으로 카드 · 프리프린트와 차이 | **채움** | 숫자 · 그림 · SI 표 같음 · 정식본에 McHaffie 2025 비교 (표 1 한 행 · 256/238 겹침) · 무질서 모델 문장 바로잡음 · 코드 · 분할 알고리즘 공개 문장 · 초록 한 구절 더함 (§2-3) |
| csv · CIF 로 주장 확인 | **채움 (대부분 맞음 · 어긋남 여섯)** | 맞음: 599 · 55 · 55 · 48/122 · 0.63/0.41 · CIF 321 · ICSD ID 292 · 벤 다이어그램 7 칸 전부 · 원소 비율. 어긋남: 정확 230 / 손 30 / 근접 61 (원문 234/27/60) · 부분 점유 249 (원문 245) · 잡음 CIF 291 ↔ 292 · `<` 검열값 37 · 10⁻¹⁵ 아래 실값 4 개 · CIF 조성 어긋남 26 (§3-6) |
| SI 누락 | **없음** | 본문이 부르는 SI 항목 = Table S1 (p.916) · Table S2 (p.915 두 번) · Fig. S1 (p.916) · '잡음 효과는 SI' (p.913) — SI §I–IV · Fig. S1 · Table S1–S4 에 다 있다. 도구가 띄운 'Fig. S2–S4 빠짐' 은 오탐 (S2–S4 는 표). **다만 학습/시험 분할 배정 (어느 항목이 시험인지) 은 업로드한 csv 에 열이 없다** — SI 가 아니라 저장소 자료라 누락으로 보지 않되, 1저자가 분할 파일을 주면 §10-3 의 검열값 영향을 정확히 셀 수 있다 |
| 2 차 인용 대조 | **맞음** | [Jain26] L201 "~600 합성 SE · 실험 실온 σ + 조성 + 공간군 + 격자 · 약 절반 CIF 완비 · ML 벤치마크 목적" ↔ 원문 599 · CIF 321 (54 %) [카드 산술] — 맞음 (그 카드는 arXiv 2025 판을 인용). [Phuthi26] L60 "OBELiX (실험 σ)" — 맞음 |

---

## 1. 한 줄 요약

LiIon (465 RT) · Laskowski (1346) 데이터셋에서 실온 σ · 공간군 · 격자상수를 모두 얻을 수 있는 Li 고체전해질을 골라 원문에서 빠진 값을 손으로 채우고 ICSD · MP 에서 CIF 를 붙인 599 개 (CIF 321) 데이터셋 OBELiX 를 만들고, 같은 논문 · 같은 조성을 한 쪽에 묶는 몬테카를로 분할 위에서 RF · MLP · GNN 5 종 (+ 사전학습 · 무질서 판) 을 견줘 "단순 RF 가 가장 낫고 GNN 은 중앙값 예측 수준" 이라 보고한 자료 논문 — 숫자는 csv 로 재현되나 검열값 (−15) 처리와 CIF 조성 어긋남이 결과 해석과 계산 입력 쓰임을 흔든다.

---

## 2. 메타

- **서지**: F. Therrien, J. Abou Haibeh, D. Sharma, R. Hendley, L. W. Mungai, S. Sun, A. Tchagang, J. Su, S. Huberman, Y. Bengio, H. Guo, A. Hernández-García, H. Shin, "OBELiX: a curated dataset of crystal structures and experimentally measured ionic conductivities for lithium solid-state electrolytes", *Digital Discovery* **5** (2026) 910–918 · DOI 10.1039/d5dd00441a [인쇄 · p.910]. 프리프린트 arXiv:2502.14234v2 [cond-mat.mtrl-sci] 2025-10-01 ('Preprint. Under review.' · 17 쪽 = 본문 12 + SI 5) [인쇄 · 프리프린트 p.1].
- **분량**: 본문 9 쪽 (Fig. 1–4 · Table 1 · 참고문헌 36 개 p.918) + SI 6 쪽 (§I 패리티 그림 · §II 기준 모델 7 종 설명 · §III 잡음 효과 · §IV 계산 자원 · Fig. S1 (패널 a–m 13 개) · Table S1–S4 · SI 참고문헌 5 개). 번호 붙은 식 없음.
- **SI 완전성**: 본문이 부르는 SI 항목 (Table S1 · S2 · Fig. S1 · 잡음 효과) 을 하나씩 찾아 모두 있음을 확인. **SI 누락 없음.**
- **자료 · 코드**: §2 머리 '자료 공개' 그대로. 1저자가 올린 csv 의 열 28 개: ID · Reduced Composition · Z · True Composition · Ionic conductivity (S cm-1) · IC (Total) · IC (Bulk) · Space group · Space group # · a · b · c · α · β · γ · Family · DOI · Checked · Ref · Cif ID · Cif ref_1 · Cif ref_2 · note · close match · close match DOI · ICSD ID · Laskowski ID · Liion ID [자료 셈]. **학습/시험 분할 열은 없다** (저자 저장소에 따로 있다고만 · p.914).
- **계산 자원**: RF · MLP = AMD EPYC 7502 1 코어 (튜닝 7 · 50 분 · 최종 학습 1 · 14 초) · GNN = NVIDIA A100 1 장 (튜닝 1 h 40 m – 3 h 35 m · 최종 1–2 분) [인쇄 · SI Table S4].
- **오타 · 표기** (값에 영향 없음): 서론 'garnet (e.g., Li₇**Li**₃Zr₂O₁₂)' (p.910 · La 여야 · p.912 본문 · Fig. 1 캡션은 바름) · 'pnm2₁ (no. 31)' · 'pnma (no. 62)' (p.913 · 표준 기호 Pmn2₁ · Pnma) · 'doted line' (p.916) · 'paraity plots' · 'ressource' (p.918) · 'partial occupency' (SI Fig. S1 캡션) · 'matching the lattice, parameters composition' (p.913 쉼표 자리) · Fig. 2b 범례 'Liion'.

### 2-3. 프리프린트 (arXiv:2502.14234v2 · 2025-10-01) 대비 — 정식본에서 바뀐 것 (문장 단위 diff · 숫자 집합 대조)

| 항목 | 프리프린트 (17 쪽 · SI 본문 끝에) | 정식본 (9 쪽 + SI 6 쪽) |
|---|---|---|
| 숫자 (본문 · 표 1 · SI 표 S1–S4) · 그림 1–4 · S1 | — | **같음** (숫자 집합 대조 · 그림 눈 대조 — Fig. 4 같은 판) · 단 McHaffie 관련 숫자 (571 · 256 · 238) 만 새로 |
| McHaffie 2025 (*Digital Discovery* 4, 1518) | **없음** | 관련 연구 문단 + 표 1 한 행 (571 · 구조 0 (571)) + §3.2 "OBELiX 가 McHaffie 와 256 개를 공유 · 그중 238 이 Laskowski" (p.911 · 913 · `txt_p2_mchaffie_571_overlap.png` · `txt_p4_599_entries_256_mchaffie.png`) |
| 초록 첫 문장 | "hindered by their lower effective ionic conductivity" | "hindered by **imperfect electrode–electrolyte interfaces** and a lower effective ionic conductivity" |
| §3.1 머리 | 결정 · 격자 · 공간군 기초 설명 한 문단 (230 공간군 · Fm-3m = 225 예) | **지움** |
| 부분 점유 처리 문장 (§4.1) | "**None of the model** can take into account partial occupancy … therefore occupations are rounded" — 같은 판 §4.3 의 dis-CGCNN · dis-SO3Net 과 **자기모순** | "since none of the models could … we **created disordered versions** of CGCNN and SO3Net … For all other experiments, occupations were rounded" (p.915 · `txt_p6_occupancy_rounding_dis_models.png`) — 모순 해소 |
| 모델 표현 문장 | 없음 | "we did not alter the models' representations beyond what could be modified with hyperparameters" (p.914–915) 새로 |
| 분할 알고리즘 · 코드 공개 | 없음 | "This algorithm is available on our public repository" (p.914) · 자료 공개 문단에 코드 · 설정 · 분석 스크립트 · 갱신 · 기여 양식 (p.918) |
| 저자 기여 · 이해 충돌 · 감사 | 없음 | 새로 (p.917–918) |
| 결론 · 한계 · 벤치마크 문장 | — | 같음 ('eV' 단위 오기 · '291' 도 두 판 같음) |

⇒ 정식본의 새 내용은 **McHaffie 비교 · 모순 문장 정리 · 공개 문장** 이고 결과는 그대로다. 프리프린트를 인용하던 2 차 문헌 ([Jain26]) 의 숫자는 정식본에서도 유효.

---

## 3. 핵심 수치 (★ 전부 쪽 · 표 · 그림 표지 병기)

### 3-1. 데이터셋 구성 (p.911–914)

| 양 | 값 | 위치 · 표지 | csv 재셈 [자료 셈] |
|---|---|---|---|
| 항목 수 | 599 (다른 출처 15 포함) | p.913 [인쇄] · 초록 '∼600' | 599 행 · ID 599 개 유일 ✅ · Laskowski · LiIon 둘 다 없는 행 15 ✅ |
| 출처 겹침 (Fig. 2b 벤) | LiIon 만 102 · Laskowski 만 174 · ICSD 만 13 · LiIon∩Lask 29 · ICSD∩LiIon 14 · ICSD∩Lask 246 · 셋 다 19 · 셋 다 아님 2 | Fig. 2b [인쇄 · 그림 안 숫자] · 캡션 '2 entries' | **일곱 칸 · 2 전부 같음** ✅ (ICSD = `ICSD ID` 칸이 찬 행 292) |
| McHaffie 겹침 | 256 · 그중 Laskowski 238 | p.913 [인쇄] | csv 에 McHaffie 열 없음 [미확인] |
| CIF | 321 = ICSD 정확 234 + 손 27 + 근접 60 (조성 ±0.05 · 격자 ±3 %) | p.913 [인쇄] | `Cif ID = done` 321 ✅ · 그러나 ICSD ID 있고 근접 아님 230 · ICSD ID 없고 근접 아님 30 · `close match = Yes` 61 (그중 ICSD 59 · MP 로 보이는 것 2) — **234/27/60 ↔ 230/30/61** |
| 비공개 CIF · 공개 잡음 CIF | 292 · 292 (p.913) / '321 CIF 그중 잡음 291' (p.918) | [인쇄] — **본문 안에서 292 ↔ 291** | `ICSD ID` 찬 행 292 · zip 321 개 (어느 것이 잡음인지 파일로 구분 안 됨) |
| 잡음 | 분수좌표에 ε ~ N(0, 0.01) · 대칭 유지 | p.913 [인쇄] | 격자 10 Å 기준 좌표당 표준편차 0.1 Å · 3 차원 변위 RMS ≈ 0.17 Å [카드 산술 = 0.01 × 10 Å × √3] |
| 공간군 · 원소 | 55 (4 개는 시험에만) · 55 · Ag 는 시험에만 | p.914 [인쇄] | 55 · 55 ✅ · Ag 3 행 · 분할 열이 없어 '시험에만' 은 [미확인] |
| 많은 원소 | Li 100 % · O 다수 · 다음 P · La · S · Ti | p.914 [인쇄] · Fig. 2c Li 100 · O 70.1 · P 47.6 · La 29.7 · S 23.9 · Ti 23.9 · Ge 13.9 % [인쇄 · 그림 안] | Li 599 · O 420 (70.1 %) · P 285 (47.6) · La 178 (29.7) · S 143 (23.9) · Ti 143 (23.9) · Ge 83 (13.9) ✅ |
| 부분 점유 CIF | 245/321 (≈75 %) · 시험 53/67 · 학습 192/254 | p.914 [인쇄] | 점유 < 0.999 인 자리가 하나라도 있는 CIF 249 [자료 셈 · 문턱 차이일 수 있음] |
| 분할 | 시험 20.2 % (전체) · 20.9 % (CIF) · 학습 478 / CIF 254 | p.914 · 916 [인쇄] | 599 × 0.798 = 478 · 321 × 0.791 = 254 ✅ [카드 산술] · 시험 121 · 67 |
| 공간군 167 묶음 | 106 개가 같은 논문 · 같은 조성이라 학습 쪽에 몰림 | p.914 [인쇄] | sg 167 전체 124 행 [자료 셈] |
| 반복 측정 | 48 묶음 (조성 + 공간군) · 122 개 · 묶음 안 격자 차 최대 1.2 % | p.914 [인쇄] | True Composition + 공간군 # 로 묶으면 48 · 122 ✅ · 격자 차는 `Li₃PO₄` Pnma 두 행의 a ↔ b 축 바뀜 (71 %) 을 빼면 최대 1.21 % ✅ |
| 실험 산포 | log₁₀ σ RMSD (묶음 평균) 0.63 · MAD (묶음 중앙값) 0.41 | p.914 [인쇄] | **0.630 · 0.408** ✅ (n = 122 · 검열값 없음) |

### 3-2. σ 분포 (Fig. 2a · csv)

- csv `Ionic conductivity (S cm-1)` 열: 숫자 562 · 문자열 `<1E-10` 36 · `<1E-8` 1 [자료 셈]. 원문은 `<10⁻¹⁰` 만 말하고 10⁻¹⁵ 에 그렸다 (p.914). `<1E-8` (`ia5` Li₂La₂Nb₄O₁₄) 은 원문에 언급 없음.
- 숫자 범위 4.2 × 10⁻¹⁸ – 2.5 × 10⁻² S/cm · log₁₀ 중앙값 −4.10 · 평균 −4.81 [자료 셈 · 검열값 뺌]. **10⁻¹⁵ 보다 작은 실값이 4 개** (Li₃PO₄ `w7d` 4.2e-18 · `7cr` 4.4e-18 · `5zv` 5.55e-18 · `kfp` 1.6e-17) — Fig. 2a 의 10⁻¹⁶ 아래 작은 막대 (학습 ≈ 2 [판독]) 가 이것으로 보인다. '10⁻¹⁵ 에 그린 것 = 검열값' 이라는 원문 문장은 이 넷과 겹쳐 그림에서 구분되지 않는다.
- ≥ 1 mS/cm 100 개 · ≥ 0.1 mS/cm 271 개 [자료 셈].
- Fig. 2a 학습 막대 최고 ≈ 105 개 (10⁻⁴ 근처) · 10⁻¹⁵ 막대 학습 ≈ 28 · 시험 ≈ 8 [판독 · 눈금 막대 높이] — 28 + 8 = 36 = csv `<1E-10` 수와 맞음 ✅.
- σ 종류: `IC (Total)` 29 행 · `IC (Bulk)` 28 행만 표시 · 둘 다 있는 27 행은 주 열 = 총 σ (27/27) [자료 셈]. **나머지 ≈ 570 행은 총인지 벌크인지 표시가 없다** — 원문도 "bulk, grain boundary, or total … often indistinguishably reported" (p.914).

### 3-3. 벤치마크 — SI Table S1 (SI p.3 · `tab_S1.png`) [인쇄 · MAE 단위 = log₁₀ (σ / S cm⁻¹) · SI Fig. S1 축 'log10 (actual value)' 로 확인]

| 모델 | 입력 · 학습 자료 | 교차검증 MAE (평균 ± SD · 5 겹) | 시험 MAE (전체) | 시험 MAE (CIF 부분) |
|---|---|---|---|---|
| Experiment (반복 측정 MAD) | — | — | 0.41 | — |
| Median pred. (학습 중앙값) | — | — | 2.16 | 2.81 |
| RF | 조성 벡터 + 공간군 + 격자 · 478 | 1.04 ± 0.06 | **1.59** | **1.85** |
| MLP | 같음 · 478 | 1.35 ± 0.27 | 1.72 | 2.10 |
| PaiNN | CIF (점유 반올림) · 254 | 1.65 ± 0.21 | — | 2.88 |
| SchNet | 같음 | 1.79 ± 0.23 | — | 2.89 |
| M3GNet | 같음 | 1.89 ± 0.31 | — | 2.74 |
| SO3Net | 같음 | 2.02 ± 0.25 | — | 2.76 |
| CGCNN | 같음 | 1.87 ± 0.35 | — | 2.84 |
| p-PaiNN (MP 띠틈 사전학습 · 표현 고정) | | 2.05 ± 0.25 | — | 2.69 |
| p-SchNet (같음) | | 2.18 ± 0.67 | — | 2.61 |
| p-M3GNet (MP 형성에너지 · 전체 미세조정) | | 1.85 ± 0.25 | — | 3.08 |
| p-CGCNN (MP 페르미 에너지 · 전체 미세조정) | | 1.84 ± 0.33 | — | **2.52** |
| dis-CGCNN (점유 가중 자리 임베딩) | | 1.52 ± 0.29 | — | 2.71 |
| dis-SO3Net | | 1.72 ± 0.07 | — | 2.86 |

- 본문 추가 실험 (p.916–917 · 표에 없음) [인쇄]: RF · MLP 를 **CIF 부분집합만으로** 다시 학습 → MLP 3.15 · RF 1.87 (시험 · 어느 시험 집합인지 문장에 없음 [미확인]) · 조성 반올림은 RF · MLP 에 '영향 적음' (숫자 없음) · PaiNN · SchNet 을 **전체 미세조정** → 검증 1.66 ± 0.21 · 1.81 ± 0.31 · 시험 2.60 · 2.81 (단위를 'eV' 로 적음 · §10-5).
- 한 줄 [카드 산술]: GNN 최선 (p-CGCNN 2.52) 도 CIF 중앙값 예측 (2.81) 보다 0.29 낮을 뿐 · RF (1.85) 와 0.67 차 · 실험 산포 (0.41) 의 6 배.

### 3-4. 잡음 CIF 로 학습 — SI Table S3 (SI p.4 · `tab_S3.png`) [인쇄 · 원본 CIF 로 시험]

| 모델 | 교차검증 MAE (잡음) | ↔ 원본 (Table S1) | 시험 MAE (잡음) | ↔ 원본 |
|---|---|---|---|---|
| PaiNN | 2.03 ± 0.27 | 1.65 ± 0.21 (**+0.38**) | 2.95 | 2.88 (+0.07) |
| SchNet | 1.99 ± 0.22 | 1.79 ± 0.23 (+0.20) | 2.78 | 2.89 (−0.11) |
| M3GNet | 1.83 ± 0.29 | 1.89 ± 0.31 (−0.06) | 2.91 | 2.74 (+0.17) |
| SO3Net | 1.98 ± 0.23 | 2.02 ± 0.25 (−0.04) | 2.79 | 2.76 (+0.03) |
| CGCNN | 1.94 ± 0.42 | 1.87 ± 0.35 (+0.07) | 2.95 | 2.84 (+0.11) |

- 차이 [카드 산술] 는 대부분 SD 안이나 PaiNN 교차검증 +0.38 은 SD (0.21–0.27) 의 1.4–1.8 배. 저자 결론 "no significant difference" (SI p.1) 는 **모델 자체가 중앙값 예측 수준이라 구조 정보를 거의 안 쓰는 상태에서** 잰 것이다 → '잡음이 구조 학습을 해치지 않는다' 의 근거로는 약하다 (§10-7).

### 3-5. 하이퍼파라미터 · 자원 — SI Table S2 · S4 (SI p.4–5 · `tab_S2.png` · `tab_S4.png`) [인쇄]

- RF: max_depth 36 · max_features sqrt · min_samples_leaf 1 · n_estimators 50. MLP: relu · batch 16 · 은닉 [64, 64, 64, 64] · adam · lr_init 0.01 adaptive · max_iter 1000 · 조기 종료 (n_iter_no_change 100).
- PaiNN: cutoff 5 · 상호작용 2 · atom basis 80 · batch 32 · 100 epoch · weight decay 1e-4. SchNet: cutoff 5 · 상호작용 3 · basis 80 · batch 32 · 100 epoch · wd 0.01. M3GNet: cutoff 5.0 · 3 체 5.0 · is_intensive · set2set · 블록 3 · 노드/에지 임베딩 128 · units 64 · batch 35 · 50 epoch · lr 1e-3 · wd 0.01. SO3Net: cutoff 5.0 · nmax 2 · lmax 1 · set2set · 블록 3 · 노드 64 · readout 3 층 · units 32 · batch 35 · 80 epoch · lr 1e-3 · wd 0. CGCNN: n_conv 3 · n_h 1 · atom/h fea 64 · batch 35 · 50 epoch · lr 1e-3 · wd 0.
- 탐색: 5 겹 교차검증 · 모델마다 '무작위로 뽑은 100 세트' (RF · MLP 는 공간 전부) · 최저 평균 검증 MAE 선택 → 학습 전체로 다시 학습 → 시험 (p.915).
- 사전학습 PaiNN · SchNet 은 출력 MLP + 풀링만 학습 (표현 고정) · M3GNet · CGCNN 은 공개 사전학습 모델 전체 미세조정 (p.915). 사전학습 모델의 하이퍼파라미터는 Table S2 에 따로 없다 [미확인].

### 3-6. ★ csv · CIF 직접 점검 [자료 셈 · 2026-12-21 · 표준 라이브러리 스크립트 · 아무것도 실행 · 설치 안 함]

| 점검 | 결과 | 뜻 |
|---|---|---|
| 반복 측정 48 묶음 재현 | True Composition + 공간군 # 묶음 48 · 122 행 · RMSD 0.6295 · MAD 0.4078 | 원문 0.63 · 0.41 그대로 ✅. (Reduced Composition 으로 묶으면 44 · 111 · 0.658 · 0.438 — 묶는 열에 따라 조금 바뀜) |
| 반복 묶음 최대 산포 | Li₃PO₄ Pnma 4.62 자릿수 (4.2e-18 ↔ 1.75e-13) · Li₄P₂S₆ 3.17 · Li₄SnSe₄ 2.65 · LLZO Ia-3d 2.46 (4 개) · LiTi₂(PO₄)₃ 2.27 · **Li₆PS₅I 2.24 (3 개)** · LATP 2.22 · **Li₆PS₅Br 1.94 (4 개)** | 같은 물질 σ 가 최대 4.6 자릿수 — 측정 · 시료 차이 |
| CIF 조성 ↔ csv 조성 (원자 비 차 > 1 at%) | **26 / 321** — 큰 것: `b4c` Li₄SiS₄ (CIF 'Si2 S8' · Li 0) · `9yt` Li₆PS₅Cl₀.₂₅Br₀.₇₅ (CIF Li 45.888 / P 4 · 기대 24 · F-43m 의 Li 를 (0, 0.0235, 0.3138) 일반 위치 96 배수 점유 0.456 으로 넣음) · `hx7` Li₂OHBr (H 없음) · `duf` LLZO-Sb (Li 70.5 대 52.8) · `etz` LLZO (Li 35.76 대 56) · LLTO 넷 `s3h` `hta` `u2y` `5tl` (Li 없음) · 피로클로어 `ckw` `yab` (O · F 배수 어긋남) | 계산 입력으로 그대로 쓰면 조성이 틀린 셀이 된다. 우리 계에 가까운 것 = `9yt` (아지로다이트) · `b4c` (티오-LISICON) |
| 공간군 어긋남 | 4 개 (`019` 167↔168 · `um1` 148↔167 · `xa0` 158↔167 (근접 일치) · `yqu` 167↔148) | csv 공간군 열과 CIF 가 다름 |
| 격자 a 어긋남 > 3 % | 10 개 — 대부분 축 순서 바뀜 (예 `w7d` · `uxo` Li₃PO₄ 6.11 ↔ 10.47) | 축 설정 차이 · 값 오류는 아님 [추정] |
| 같은 ICSD ID 두 항목 | 83501 · 118128 · 237201 (각 2 행) | 한 CIF 가 두 항목의 구조로 쓰임 |
| 큐레이터 메모가 남은 행 | `note` 136 행 · 그중 'duplicate with line …' · 'deleted' · 'should be deleted' · 'could be deleted' 11 행이 **표에 그대로 있음** (`gxz` `ui6` `2ro` `fkt` `ctg` `cjq` `4vd` `3rh` `0ew` `a6v` `tbj`) · 'composition should be corrected' 13 · 'lattice parameter should be checked / double check' 14 · `Checked = 0` 25 행 | 원문 "filtered for exact duplicates" (p.913) 와 달리 v1.0.0 표에 '중복' 메모 행이 남아 있다. `fkt` · `ctg` 는 조성이 다른데 같은 DOI · 같은 σ 0.000528 — 원문이 경고한 '같은 σ 두 항목' 꼴 |
| 한 행에 DOI 여럿 | 예 `mdp` Li₇P₃S₁₁ — DOI 칸에 세 편 (σ 와 구조 출처가 다름) | 원문의 '한 항목 = 같은 물질' 원칙과 긴장 · 표기는 정직 |
| 황화물 쪽 | 가족 argyrodites 52 (CIF 43) · LGPS 36 (12) · thio-LISICON 26 (9) · sulfides 11 (7) · thio-phosphate 4 (3) = 129 행 · S 원소 포함 143 행 | 아지로다이트 σ 1 × 10⁻⁹ – 5.5 × 10⁻³ · 중앙값 1.4 × 10⁻³ S/cm |
| **Li₆PS₅Cl** | `122` 2.05 × 10⁻³ (Kraft 2017 *JACS* · CIF ICSD 259200 · 4a/4c Cl 0.385/0.615 · Li 48h 0.5) · `tt3` 1.3 × 10⁻³ (*Solid State Ionics* 2012 · CIF 없음) · `97p` 3.3 × 10⁻⁵ (*pssa* 2011 · 근접 일치 CIF) S/cm — 격자 9.898 · 9.840 · 9.85 Å | 같은 조성 · 같은 공간군에서 62 배 [카드 산술] — 공정 · 측정 차이 (원문은 개별 원인을 말하지 않음) ⚠ **출처 귀속 의심 (2026-12-21 전수조사 · 판정 안 함)**: `kraft2017_lattice_polarizability_argyrodite_Li6PS5X` L71 · L150 은 Kraft 2017 Fig. 6c 에서 Li₆PS₅Cl ≈1.3 × 10⁻³ S/cm [판독] 이고 ≈2 × 10⁻³ 는 Cl₀.₅Br₀.₅ 조성 값이다 — OBELiX 행 `122` 의 2.05 가 Kraft 의 Li₆PS₅Cl 값인지 원문 대조 전 [미확인] · 인용 보류. |
| Li₁₀GeP₂S₁₂ | 4 행 1.43 × 10⁻³ – 2.46 × 10⁻² S/cm (17 배) | 같은 꼴 |

> 이 절의 값은 1저자가 준 csv (OBELiX 버전 표시 없음 · 원문 v1.0.0 과 같은 판인지 [미확인]) 에서 센 것이다. 원문 값이 아니므로 인용할 때는 '[자료 셈] OBELiX csv' 로 쓴다.

---

## 4. ★ 절별 결과 (원문 절 순서)

| 절 | 무엇을 했나 | 결과 · 주장 (표지) | 카드 판정 |
|---|---|---|---|
| §1 서론 (p.910–911) | SSE 가 고에너지 · 안전 · 그러나 계면 · 유효 σ 가 걸림 · 이상적 SSE (> 1 mS/cm) 는 LISICON · NASICON · garnet · perovskite · argyrodite 소수 · AIMD 는 시간 · 물질마다 설정 · ML 은 자료 부족 | "To the best of our knowledge there does not exist another open access dataset of experimental room temperature ionic conductivities with corresponding full crystal descriptions" (p.911) | 공개 + 전체 구조 짝 기준으로는 맞는 주장 [추정] · McHaffie 는 구조가 비공개 ICSD 매칭 (표 1 '0 (571)') |
| §2 관련 연구 · 표 1 (p.911–912) | Sendek (317 · 계산) · Jalem (318 · Eb) · He SPSE (75 공개 / 12k) · LiIon (820 · RT 465) · Laskowski (1346 · ICSD 344) · McHaffie (571) · Shon–Min (4032 · 텍스트 마이닝 · 온도 미상) · DDSE (2448 · 요청 시) | 표 1 `tab_1.png` [인쇄] | 표 1 의 McHaffie '0 (571)' 은 571 전부 ICSD 구조가 있다는 뜻인데 본문은 근거를 말하지 않음 [미확인] |
| §3.1 배경 (p.912) | 조성 + 격자 + 공간군 ≠ 원자 위치 · Rietveld 있을 때만 CIF · 실험 조성은 분수 · 부분 점유가 경로를 만든다 (Fig. 1: LLZO 96h 35 % · 24d 94 % · Li₃InCl₆ In 2a 87.5 % · 4g 7 %) | 정방 LLZO (I4₁/acd) σ 가 입방 (Ia-3d) 보다 두 자릿수 작다 · Li₃InCl₆ 의 In³⁺ 치환이 빈자리 둘 (p.912) | Fig. 1 점유 [인쇄 · 그림 안] → LLZO Li/셀 = 96 × 0.35 + 24 × 0.94 = 56.2 ≈ 56 (Li₇ × 8) ✅ [카드 산술] |
| §3.2 수집 (p.912–913) | LiIon · Laskowski 에서 RT σ · 공간군 · 격자 셋 다 얻을 수 있는 것 · 빠진 값은 원문 표 · 그림에서 · 총 / 벌크 둘 다 기록 · Z 기록 · 같은 물질 확인 · 중복 거름 · ICSD 정확 234 · 손 27 · 근접 60 · 잡음 공개 | `txt_p4_*` 넷 | 수는 대체로 csv 와 맞으나 234/27/60 · 292/291 · 남은 '중복' 메모 행 (§3-6) |
| §3.3 분할 (p.914) | 같은 논문 · 같은 조성은 같은 쪽 · 몬테카를로로 log σ 분포 차 + CIF 부분 분포 차를 줄임 · 시험 20–30 % 제약 · 결과 20.2 / 20.9 % | sg 167 106 개가 학습 쪽 · 시험에만 있는 공간군 4 · 원소 Ag | ✅ 설계 꼴 이식 후보 (§9) · 분할 배정 파일 미확보 [미확인] |
| §3.3 부분 점유 (p.914) | 245/321 부분 점유 · 시험 53/67 · 학습 192/254 | — | csv 재셈 249 (문턱 차이 가능) |
| §4 실험 산포 (p.914) | 반복 측정 48 묶음 122 개 (Fig. 3) · 격자 차 ≤ 1.2 % 로 같은 물질 확인 · RMSD 0.63 · MAD 0.41 | "The latter … represents its lower bound. Therefore, any model … lower MAE than that value would most likely be over-trained" (p.914) | 재현 ✅. 다만 '하한' 논리는 '측정 1 회의 잡음' 과 '모델 오차' 를 섞는다 (§10-4) |
| §4.1 기준 모델 (p.914–915) | GNN 5 (CIF 부분) + RF · MLP (전체 · 조성 + 공간군 + 격자) · 부분 점유는 반올림 (dis- 둘 예외) | — | 반올림이 조성을 크게 바꿀 수 있다고 저자도 인정 (p.916) |
| §4.2 설정 (p.915) | 5 겹 CV · 100 세트 무작위 탐색 ('grid search' 라 부름) · 사전학습 (띠틈 · 형성에너지 · 페르미 에너지) | Table S2 | 탐색 이름 혼동 (§10-9) |
| §4.3 논의 (p.915–917) | RF · MLP > GNN (CV · 시험 모두) · 원인 둘 (자료 크기 · 점유) 시험 · dis- 는 CV 조금 좋아지나 시험 이득 없음 · GNN 은 중앙값 예측 수준 → 과적합 · 검증–시험 차 = 누출 없는 시험의 중요성 · 사전학습 이득 미미 | `txt_p7_*` 둘 · Fig. 4 · Table S1 | 검열값 −15 가 시험 MAE 에 들어갔을 가능성 · Fig. 4 오차 막대 ≠ 표 SD (§10-3 · §10-6) |
| §5 한계 (p.917) | 원자 위치 불일치 가능 · 측정 조건 · 미세구조 · 공정 정보 없음 · 작은 자료 · MLFF / ab initio 검증용으로 쓰는 후속 작업 중 · LiFlow 등 | `txt_p8_limitations_measurement_microstructure.png` | ✅ 인용할 만한 정직한 한계 문장 |
| §6 결론 (p.917) | 599 · CIF 321 · RF 최선 · GNN 과적합 · 작은 자료용 ML 필요 | — | — |
| SI §I–IV (SI p.1–5) | 패리티 13 패널 · 모델 설명 7 · 잡음 학습 · 자원 | Fig. S1 · Table S1–S4 | 패리티 x = −15 열 (검열값) 이 시험점으로 그려짐 [판독] |

---

## 5. 방법 ★ (본문 p.912–915 · SI p.1–5)

### 5-1. 적힌 것

- **수집 규칙**: 출발 = LiIon (Hargreaves 2023 · AC 임피던스 · 5–873 °C 820 개 중 RT 465) + Laskowski 2023 (1346 · 공간군 · σ_RT · PDF 로만 공개). 실온 σ · 공간군 · 격자 셋 다 얻을 수 있는 것만 · 빠진 것은 원 논문 표 · 그림에서 손으로 (p.912–913). '실온' 의 온도 범위는 적혀 있지 않다 [미확인].
- **σ 종류**: 분말 펠릿의 '총' σ 가 보통 · '벌크' 가 있으면 둘 다 기록 (p.913) → csv `IC (Total)` · `IC (Bulk)` (§3-2).
- **구조**: 조성은 Z 를 포함한 '참 조성' (단위포 조성) · CIF = ICSD (조성 · 격자 · 출판 일치) 234 · 손 27 · ICSD/MP 근접 (공간군 같고 조성 ±0.05 · 격자 ±3 %) 60 (p.913).
- **잡음 공개**: ICSD 비공개 → ICSD 동의 아래 분수좌표 N(0, 0.01) · 대칭 유지 (p.913). 대칭 유지 방법 (일반 위치만 흔들었는지 · 특수 위치는 그대로인지) 은 적혀 있지 않다 [미확인]. CIF 머리 '# generated using pymatgen' [자료 셈].
- **분할**: 몬테카를로 · 묶음 단위 이동 · 목적 = log σ 분포 차 + CIF 부분 분포 차 최소 · 시험 20–30 % (p.914). 분포 차의 척도 (KS · KL 등) [미확인].
- **모델**: RF · MLP 입력 = 원소별 개수 (실수) 벡터 + 공간군 + 격자 6 개 (p.914) · 공간군을 숫자 하나로 넣었는지 원-핫인지 [미확인]. GNN = CIF (점유 반올림) · dis- = 원소 임베딩을 점유로 가중 평균한 자리 임베딩 (p.916).
- **평가**: MAE (log₁₀ σ) · 5 겹 CV 평균 검증 MAE 로 하이퍼파라미터 선택 · 전체 학습 재학습 → 시험 1 회 (p.915). 시험 MAE 에 SD 없음 (씨앗 1 개로 보임 [추정]).

### 5-2. 안 적힌 것 (본문 · SI 전수 · [미확인])

- 검열값 (`<1E-10` · `<1E-8`) 을 학습 · 점수에서 어떻게 다뤘는지 — 그림에 −15 로 그렸다는 말뿐 (p.914). 패리티 그림 (SI Fig. S1) 의 x = −15 점이 시험점으로 표시되어 있어 점수에 −15 로 들어간 것으로 보인다 [판독 · 추정].
- '실온' 정의 (20 °C · 25 °C · 30 °C?) · 측정 방법 · 전극 · 압력 기록 여부 (저자 스스로 없음이라 함 · p.917).
- 학습/시험 배정 목록 (저장소에만).
- 근접 일치 60 개의 출처 구분 (ICSD 대 MP).
- Fig. 4 오차 막대의 뜻 (§10-6).
- 사전학습 모델의 하이퍼파라미터 · 학습률.

---

## 5a. Figure set ★ (크롭 30 장 = `litdb/figures/therrien2026_obelix_li_sse_experimental_rt_conductivity_cif_dataset_ml_benchmark/`)

| 파일 | 내용 | 우리 활용 |
|---|---|---|
| `fig_1.png` (p.912) | Fig. 1 부분 점유 예 — (a) 입방 LLZO (Ia-3d) Li 96h 35 % · 24d 94 % (b) Li₃InCl₆ (C2/m) In 2a 87.5 % · 4g 7 % | 부분 점유가 경로를 만든다는 설명 그림 · 숫자는 원 구조 논문 값 [인쇄] |
| `fig_2.png` (p.913) | Fig. 2 (a) 학습 · 시험 σ 막대 (CIF 없음 · 근접 · 있음 색) + 결정계 · 공간군 고리 (b) 출처 벤 (c) 원소 주기율표 비율 | 분할 균형 · 출처 겹침 · 원소 비율 — csv 로 재현 (§3-1) |
| `fig_3.png` (p.915) | Fig. 3 반복 측정 48 묶음 σ (x = 항목 ID · 색 = 묶음 안 격자 최대 차 %) + 삽입 바이올린 (묶음 평균과의 log 차) | 실험 산포 기준 0.63 / 0.41 의 그림 · 왼쪽 끝 Li₃PO₄ 쌍 ≈ 2 × 10⁻¹³ · 4 × 10⁻¹⁸ [판독] · 삽입 범위 ≈ ±2.8 [판독] · '×' 표지 뜻은 캡션에 없음 [미확인] |
| `fig_4.png` (p.916) | Fig. 4 모델별 MAE — 검증 (보라 전체 · 하늘 CIF) · 시험 (주황 전체 · 빨강 CIF) · 기본 ● · 사전학습 ■ · 무질서 ◆ · 중앙값 점선 둘 · 실험 오차 파선 | 표 S1 의 그림판 · 오차 막대 뜻 불명 (§5b · §10-6) |
| `fig_S1.png` (SI p.2) | Fig. S1 패리티 13 패널 (a RF … m dis-SO3Net) · 축 log10 · 검증 겹 회색 · 시험 자홍 (a · b 는 CIF 있음 / 없음 색 구분) | x = −15 열 (검열값) 이 시험점으로 있음 [판독] — §10-3 근거 |
| `tab_1.png` (p.912) | Table 1 데이터셋 비교 (σ_RT · σ · 조성 · 공간군 · 격자 · CIF) | 다른 σ 데이터셋 지도 (§14) |
| `tab_S1.png` (SI p.3) | Table S1 벤치마크 MAE | §3-3 |
| `tab_S2.png` (SI p.4) | Table S2 하이퍼파라미터 | §3-5 |
| `tab_S3.png` (SI p.4) | Table S3 잡음 CIF 학습 MAE | §3-4 |
| `tab_S4.png` (SI p.5) | Table S4 자원 | §2 |
| `txt_p1_abstract_600_entries_320_cif.png` (p.910) | 초록 ∼600 · ∼320 | 머리 수치 |
| `txt_p2_mchaffie_571_overlap.png` (p.911) | McHaffie 571 · 겹침 예고 (정식본 새 문단) | §2-3 |
| `txt_p4_599_entries_256_mchaffie.png` (p.913) | 599 · 15 · 256 · 238 | §3-1 |
| `txt_p4_total_vs_bulk_conductivity.png` (p.913) | 총 / 벌크 σ 정의와 기록 방침 | §3-2 · §7-2 |
| `txt_p4_cif_234_27_60_321.png` (p.913) | CIF 출처 셋 | §3-1 |
| `txt_p4_292_cif_noise_0p01.png` (p.913) | 비공개 292 · 잡음 N(0, 0.01) | §3-1 · §10-2 |
| `txt_p5_monte_carlo_split_20pct.png` (p.914) | 분할 알고리즘 · 20.2 / 20.9 % | §5-1 · §9 |
| `txt_p5_lt1e-10_plotted_1e-15_sg167.png` (p.914) | '<10⁻¹⁰' → 10⁻¹⁵ · sg 167 106 개 | §10-3 |
| `txt_p5_55_sg_55_elements_ag_test_only.png` (p.914) | 55 · 55 · Ag | §3-1 |
| `txt_p5_partial_occupancy_245_321.png` (p.914) | 245/321 · 53/67 · 192/254 | §3-1 |
| `txt_p5_48_sets_122_rmsd_0p63_mad_0p41.png` (p.914) | 반복 측정 · 0.63 · 0.41 · '하한' 주장 | §0-1 ⑥ · §10-4 |
| `txt_p6_occupancy_rounding_dis_models.png` (p.915) | 점유 반올림 · dis- 모델 (정식본에서 고친 문장) | §2-3 |
| `txt_p6_hyperparameter_search_100_sets.png` (p.915) | 5 겹 CV · '100 무작위 세트를 grid search' | §10-9 |
| `txt_p6_pretraining_bandgap_formation_fermi.png` (p.915) | 사전학습 표적 셋 | §3-3 |
| `txt_p7_478_vs_254_rf_mlp_cif_retrain.png` (p.916) | 478 / 254 · MLP 3.15 · RF 1.87 | §3-3 |
| `txt_p7_gnn_near_median_overfit.png` (p.916) | GNN ≈ 중앙값 · 누출 없는 시험 | §0-1 ③ |
| `txt_p8_finetune_mae_ev_units.png` (p.917) | 전체 미세조정 1.66 · 1.81 · 2.60 · 2.81 'eV' | §10-5 |
| `txt_p8_limitations_measurement_microstructure.png` (p.917) | 측정 조건 · 미세구조 · 공정 없음 | §7-2 · §12 |
| `txt_p9_data_availability_321_cif_291_noise.png` (p.918) | 자료 공개 · 291 | §10-2 |
| `txt_si_p1_noise_no_significant_difference.png` (SI p.1) | 잡음 '유의한 차이 없음' | §10-7 |

---

## 5b. 그림 판독 표 (마무리 전 그림에서 다시 읽음)

**방법 — Fig. 4**: 크롭 `fig_4.png` (300 dpi · 2041 × 991) 에서 회색 격자선 행을 자동 검출 (y = 88.5 → 3.0 · 240.5 → 2.5 · 393.5 → 2.0 · 545.5 → 1.5 · 698 → 1.0 · 849.5 → 0.5 · 0.5 당 152.2 px) 하고, 하늘색 (R < 60 · G > 150 · B > 200) · 보라 (R 100–170 · G < 60 · B > 200) 픽셀 열 덩어리마다 가장 넓은 행 = 표지 중심 · 맨 위 / 아래 = 막대 끝으로 잡아 값 = 3.0 − (y − 88.5)/304.4 로 바꿨다. 같은 그림을 PDF 200 dpi 렌더 (`f4-7.png`) 에서 눈금 183 → 3.0 · 690 → 0.5 로 다시 읽어 ±0.02 안에서 맞았다 (두 번 판독).

| 계열 | 표지 [판독] | 막대 위–아래 [판독] → 반폭 | 표 S1 [인쇄] 평균 ± SD | 반폭 / SD |
|---|---|---|---|---|
| RF 검증 (보라) | 0.985 | 1.244 – 0.751 → 0.25 | 1.04 ± 0.06 | **≈ 4** |
| MLP 검증 | 1.385 | 1.566 – 1.080 → 0.24 | 1.35 ± 0.27 | ≈ 0.9 |
| PaiNN | 1.655 | 1.999 – ≈1.37 → 0.31 | 1.65 ± 0.21 | ≈ 1.5 |
| p-PaiNN | 2.075 | 2.312 – 1.681 → 0.32 | 2.05 ± 0.25 | ≈ 1.3 |
| SchNet | 1.796 | 2.128 – 1.455 → 0.34 | 1.79 ± 0.23 | ≈ 1.5 |
| p-SchNet | 2.203 | 3.087 – 1.339 → 0.87 | 2.18 ± 0.67 | ≈ 1.3 |
| M3GNet | 1.894 | 2.295 – 1.434 → 0.43 | 1.89 ± 0.31 | ≈ 1.4 |
| p-M3GNet | 1.875 | 2.305 – 1.596 → 0.35 | 1.85 ± 0.25 | ≈ 1.4 |
| SO3Net | 2.026 | 2.453 – 1.717 → 0.37 | 2.02 ± 0.25 | ≈ 1.5 |
| dis-SO3Net | 1.72 | 1.835 – 1.602 → 0.12 | 1.72 ± 0.07 | ≈ 1.7 |
| CGCNN | 1.875 | 2.236 – 1.274 → 0.48 | 1.87 ± 0.35 | ≈ 1.4 |
| p-CGCNN | 1.865 | 2.364 – 1.310 → 0.53 | 1.84 ± 0.33 | ≈ 1.6 |
| dis-CGCNN | 1.52 | 1.973 – 1.175 → 0.40 | 1.52 ± 0.29 | ≈ 1.4 |
| 시험 점 (빨강 · 주황) · 중앙값 점선 · 실험 오차 파선 | 표 S1 과 ±0.03 안 (예 RF 주황 1.59 · 빨강 1.85 · p-M3GNet 3.08 · 중앙값 2.16 · 2.81 · 실험 0.41) | — | — | — |

⇒ 표지 중심은 표 S1 과 맞으나 (RF 검증만 0.985 대 1.04 · −0.055) **오차 막대는 표의 SD 가 아니다** — GNN 은 SD 의 1.3–1.7 배, MLP 0.9 배, RF 4 배. 겹별 최소–최대일 가능성이 있으나 캡션 · 본문에 정의가 없다 [미확인 · §10-6].

**다른 그림**: Fig. 2a 막대 (학습 10⁻¹⁵ ≈ 28 · 시험 ≈ 8 · 학습 최고 ≈ 105 · 10⁻¹⁶ 아래 학습 ≈ 2) 는 눈금 간격으로 눈 판독 · Fig. 3 왼쪽 쌍 (≈ 2 × 10⁻¹³ · ≈ 4 × 10⁻¹⁸) 은 csv 1.75e-13 · 4.2e-18 로 확인 · Fig. 3 삽입 바이올린 끝 ≈ ±2.8 [판독 · csv 묶음 평균 차 최대 ±2.31 (Li₃PO₄ 쌍) [자료 셈] — 바이올린 꼬리는 KDE 확장으로 보임 [추정]].

---

## 6. Post-processing ★ — 관측과 해석의 경계

- **관측 (자료로 확인됨)**: 수 (599 · 321 · 55 · 55 · 48/122) · 반복 측정 산포 0.63/0.41 · 벤 7 칸 · 원소 비율.
- **관측 (원문 표)**: 시험 MAE 순위 RF < MLP < GNN ≈ 중앙값 · 사전학습 · dis- 의 시험 이득 미미.
- **해석 (저자)**: GNN 부진 = 과적합 + 자료 크기 (MLP CIF 재학습 3.15 로 일부 확인) · 부분 점유는 원인 아님 (조성 반올림 실험 · 숫자 없음) · 사전학습 표적이 σ 에 '가까울수록' 이득 (CGCNN 페르미 에너지 · 추측) · 검증–시험 차 = 누출 없는 시험의 가치.
- **해석이 못 미치는 곳 (카드)**: ① 검열값 −15 가 점수에 들어갔다면 GNN 시험 MAE 의 상당 부분이 '측정 한계 아래 값' 을 못 맞힌 몫이고, 그것은 과적합과 다른 원인이다 (§10-3) ② '실험 MAD 0.41 = 모델 MAE 하한' 은 측정 1 회 잡음과 모델 오차를 섞음 (§10-4) ③ 시험 MAE 가 씨앗 1 회 · SD 없음이라 사전학습 · dis- 의 0.1–0.3 차를 판정할 수 없다 (저자도 "much of the difference … within that variability" p.917).

---

## 7. 우리 대비

### 7-1. 우리 DFT · MLIP 대비 → `our_dft_baseline.md` (물성 4축 중 A (이온전도) 에 '외부 실험 산포' 한 행 · 표 = `comparison_vs_ours.md` 머리 약칭 [Ther26OBX] · §A 한 행 · §J-0 · **§J-127**)

- **겹치는 값**: Li₆PS₅Cl 실험 σ_RT 세 점 (2.05 · 1.3 · 0.033 mS/cm) [자료 셈 · 원 출처 Kraft 2017 *JACS* · *SSI* 2012 · *pssa* 2011]. 우리 MD σ 는 `canonical_registry.json` 이 absolute_sigma 를 금지 (`HZ-sigma-ratio-non-citable` · `HZ-singleseed-sigma-1p33x`) 하므로 **값을 나란히 두지 않는다 (위치만)**. 이 카드가 주는 것은 '실험 쪽 σ 하나는 log₁₀ 로 ±0.4–0.6 흔들린다' 는 띠뿐이다. ⚠ 2.05 의 Kraft 귀속은 의심 (2026-12-21 전수조사 · §3 Li₆PS₅Cl 행 표지).
- **방법 대조**: OBELiX 는 계산이 없다. 우리 쪽은 0 K DFT · MLIP-MD σ (고온 외삽). 같은 '실온 σ' 라도 OBELiX 는 펠릿 총 σ (입계 · 기공 포함 · 대부분 표시 없음) 이고 우리 MD 는 단결정 벌크 확산에서 Nernst–Einstein 로 낸 값이라 **정의가 다르다** — 견줄 때는 '벌크 σ 표시가 있는 행' (28 행 · 대부분 garnet [자료 셈]) 이 아니면 정의 차이를 조건절로 단다.
- **MLIP 검증 표적으로**: 저자도 "OBELiX 부분집합으로 MLFF 와 ab initio 의 σ 예측을 견주는 중" (p.917). 우리 UMA-MD 검증 묶음을 만들 때 OBELiX 의 아지로다이트 43 CIF (ICSD 원본으로 다시 받은 뒤) + 반복 측정 산포를 함께 쓰면 '맞음' 판정 기준을 미리 정할 수 있다 (§9) — 단 CIF 조성 점검 (§3-6) 을 먼저.

### 7-2. 우리 DEM · MPM 대비 → `our_dem_baseline.md` (분류 결과 = 해당 없음 · 조건절 하나)

- 입자 · 접촉 · 압착 계산 0. 다만 저자 한계 문장 "measurement conditions (frequency, **pressure**, measuring device, metalization, etc.) and the microstructure (grain size, **porosity**, phase purity, etc.) that depend on the fabrication process (sintering, **cold/hot press**, …) may have important effects on the measured ionic conductivity" (p.917) 는 우리 DEM 압밀 → 유효 σ 계산 (단계 7) 에서 '입력 σ 를 문헌 σ_RT 하나로 두지 말라' 는 근거 문장이다. 숫자 전이 0 → `comparison_vs_ours_DEM.md` 행 만들지 않음.
- 같은 Li₆PS₅Cl 이 2.05 ↔ 0.033 mS/cm 로 갈리는 것 (§3-6) 은 공정 · 밀도 차이일 수 있으나 OBELiX 에는 펠릿 밀도 · 압력 열이 없어 원인을 가를 수 없다.

---

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나

| 계획 이름 | 주는 것 | 못 주는 것 |
|---|---|---|
| 단계 0 (관측량 · 판정 기준 미리 적기) | '실험 쪽 산포 0.63 (RMSD) / 0.41 (MAD) log₁₀' 을 결과 전 대조의 허용 띠로 미리 적을 근거 | 압력 · 기공별 산포 (자료 없음) |
| 단계 7 (눌린 구조의 수송) | 측정 σ 가 공정 · 미세구조 의존이라는 저자 한계 문장 (p.917) | 기공률 · 압력과 σ 의 짝 0 |
| 결과 전 대조 항목 | Li₆PS₅Cl σ_RT 세 점의 산포 (62 배) 를 '단일 문헌값과 맞추지 말 것' 의 사례로 | 우리 랩 기준 (기공률 10–13 % · 진밀도 1.64 g/cm³) 과 같은 조건의 값 없음 — 랩 표준과 다른 문헌 값 |
| 후보 D0 · A · A′ · B · C · C′ · M0 · U0–U6 · R1–R7 | 없음 | 계산 0 |
| 흐름 밖: MLIP · MD σ 검증 | 검증 표적 후보 (아지로다이트 52 행 · CIF 43) · 분할 원칙 · 검열값 처리 꼴 | ICSD 원본 CIF 는 따로 받아야 · 잡음 CIF 는 출발 구조로 부적합 |
| 흐름 밖: ML 대리 모형 (σ 예측) | 기준선 (RF 1.59 · 중앙값 2.16) · '구조 GNN 이 작은 자료에서 진다' 실례 · 누출 막는 분할 | 검열값 처리 미기재라 기준선 숫자 자체에 단서 |

---

## 9. 적용 인사이트 (행동)

1. **σ 비교의 허용 띠** — 우리 MD σ 를 실험과 견줄 때 실험 쪽에 '같은 물질 반복 측정 산포 log₁₀ RMSD 0.63 (OBELiX 48 묶음 · p.914)' 을 붙인다. 단 우리 σ 숫자 자체는 레지스트리 규율대로 위치만.
2. **데이터 위생 점검표 (우리 σ · 구조 자료 묶음에도)**: ① 검열값은 숫자 칸과 따로 (하한/상한 표지) · 점수에서 빼거나 검열 손실로 ② CIF 조성 ↔ 표 조성을 기계로 맞대기 (Li 자리 일반 위치 오입력 · H · Li 빠짐 잡기) ③ σ 종류 (총 · 벌크 · 입계) 와 측정 온도를 열로 ④ 한 행에 DOI 둘 이상이면 무엇이 어디서 왔는지 ⑤ 큐레이터 메모 ('duplicate' · 'delete') 가 남은 행은 공개 전에 처리.
3. **ML 벤치마크 꼴** — 같은 논문 · 같은 조성 묶음은 한 쪽에만 (누출 막는 분할) · 반복 측정 산포를 '실험 오차' 선으로 함께 그리기 · 학습 중앙값 예측을 기준선으로 같이 보고 (Fig. 4).
4. **CIF 를 계산에 쓸 때** — 공개 CIF 는 잡음판이니 ICSD ID 로 원본을 받는다. `9yt` (Li₆PS₅Cl₀.₂₅Br₀.₇₅) · `b4c` (Li₄SiS₄) 는 그대로 쓰면 안 된다 (§3-6).

---

## 10. 주의 / 한계 · 원문 비판 (over-claim 방지 · 원문 문제 12 건)

1. **CIF 출처 수 234/27/60 ↔ csv 230/30/61** — 합 321 은 같으나 셋의 나눔이 다르다 [자료 셈]. csv 판이 v1.0.0 인지 [미확인] 이라 '원문 오류' 라기보다 '공개 자료와 본문이 어긋남' 으로 적는다.
2. **잡음 CIF 292 ↔ 291** — 같은 논문 p.913 '292 개 공개' · p.918 '321 개 그중 291 개 잡음' [인쇄 · 두 판 같음]. ICSD ID 행은 292 [자료 셈].
3. **검열값 (`<1E-10` 36 · `<1E-8` 1) 의 점수 처리** — 원문은 10⁻¹⁵ 에 그렸다고만 함 (p.914). SI Fig. S1 모든 패널에 x = −15 열 시험점이 있다 [판독]. 37 개 중 36 개가 CIF 항목 → CIF 부분 (321) 의 11.2 % [자료 셈]. 시험 CIF 67 개 중 검열값이 Fig. 2a 시험 막대 ≈ 8 개라면 [판독], 학습 중앙값 ≈ −4.1 [자료 셈 · 검열값 뺀 전체 중앙값] 예측이 그 8 개에서만 8 × 10.9 / 67 ≈ **1.3** 을 MAE 에 보탠다 [카드 산술] — CIF 중앙값 예측 2.81 의 절반 가까이. 'CIF 부분의 분산이 더 크다' (p.915) 의 원인도 이것으로 보인다 [추정]. 검열 손실 (예측 ≤ −10 이면 오차 0) 로 다시 재면 모든 시험 MAE 가 내려가고 순위가 바뀔 수 있다 [추정 · 분할 파일 있으면 셀 수 있음].
4. **'실험 MAD 0.41 = 모델 MAE 하한 · 그보다 낮으면 과학습'** (p.914) — MAD 는 '한 측정값과 같은 물질 다른 측정값들 중앙값의 차' 라 측정 1 회 잡음이다. 모델이 여러 측정의 평균을 맞힌다면 측정 1 회와의 MAE 는 0.41 근처에 머물 수 있으나, 시험 집합에 반복 측정이 없는 항목이 대부분이라 '하한' 은 엄밀하지 않다. 또 0.41 은 122 개 (반복 측정이 있는, 즉 많이 연구된 물질) 에서 잰 값이라 전체를 대표하는지 [미확인].
5. **MAE 단위 'eV'** — 전체 미세조정 PaiNN · SchNet "validations MAEs of 1.66 ± 0.21 eV … test MAEs were of 2.60 eV and 2.81 eV" (p.917 · `txt_p8_finetune_mae_ev_units.png`) — 이 논문의 MAE 는 log₁₀ σ 단위 (SI Fig. S1 축) 라 'eV' 는 오기다 (사전학습 표적 띠틈 단위가 새어 들어간 것으로 보임 [추정]). 두 판 같음.
6. **Fig. 4 오차 막대 ≠ Table S1 SD** — RF 반폭 ≈ 0.25 대 SD 0.06 (4 배) · GNN 1.3–1.7 배 · MLP 0.9 배 [판독 §5b]. 캡션은 "The same data is tabulated in Table S1" — 막대 뜻이 적혀 있지 않다. RF 검증 표지 0.985 대 표 1.04 [판독].
7. **잡음 효과 '유의한 차이 없음'** (SI p.1 · p.913) — 잡음 없는 원본으로도 GNN 이 중앙값 수준 (§3-3) 이라 구조 정보 손상을 감지할 힘이 없는 시험이다. PaiNN 교차검증은 +0.38 (SD 0.21–0.27) 로 나빠졌다 [카드 산술]. 잡음판 CIF 를 DFT · MD 에 쓰는 것에 대한 근거로는 쓸 수 없다.
8. **'exact duplicates 를 걸렀다'** (p.913) ↔ csv 에 'duplicate with line …' · 'deleted' · 'should be deleted' 메모가 달린 11 행이 그대로 있음 · `fkt` · `ctg` 는 조성이 다른데 같은 DOI · 같은 σ 0.000528 [자료 셈]. 반복 측정 48 묶음 · 분할 · MAE 에 이 행들이 들어갔는지 [미확인].
9. **'grid search … across … 100 randomly sampled hyperparameter sets'** (p.915) — 무작위 탐색을 격자 탐색이라 부름. 결과에 영향은 없으나 재현 기술로는 혼동.
10. **CIF 조성 어긋남 26 개** (§3-6) — '같은 물질' 원칙 (p.913) 과 달리 아지로다이트 `9yt` Li 1.9 배 · `b4c` Li 0 · LLTO Li 0 · LLZO `etz` Li 0.64 배. GNN 이 이 CIF 를 받았다면 (점유 반올림 뒤 Li 가 더 바뀜) 입력 오류가 성능 저하에 섞인다 [추정].
11. **σ 종류 표시가 30 행뿐** — 나머지 570 행은 총 / 벌크 미표시 (§3-2). 저자도 인정 (p.914) 하나, 모델이 배우는 표적이 섞여 있다는 뜻이다.
12. **Fig. 3 의 '×' 표지 · Fig. 2a 의 10⁻¹⁶ 아래 막대** — 캡션에 설명 없음. 10⁻¹⁵ 아래 실값 4 개 (Li₃PO₄ 4.2e-18 등) 가 '10⁻¹⁵ = 검열값' 문장과 그림에서 섞인다.

(표기 오류 · 오타는 §2 끝.)

---

## 11. 🗨️ Q&A 로그 (1저자가 물을 법한 것)

- **Q. 이 데이터셋에 우리 LPSCl 이 들어 있나?** — 있다. Li₆PS₅Cl 세 행: Kraft 2017 *JACS* 2.05 mS/cm (ICSD 259200 CIF · Cl 4a/4c 0.385/0.615 · Li 48h 0.5) · *Solid State Ionics* 2012 1.3 mS/cm (CIF 없음) · *pssa* 2011 0.033 mS/cm (근접 일치 CIF). 같은 조성에서 62 배 차이라 '문헌 LPSCl σ 하나' 로 무엇을 맞추면 안 된다는 사례로 쓸 수 있다. 우리 modelc (Li₅.₄PS₄.₄Cl₁.₆) 조성 행은 없다 (Cl-과잉 아지로다이트 Li₆₋ₓPS₅₋ₓCl₁₊ₓ 행 자체가 0) [자료 셈]. ⚠ 2.05 의 Kraft 귀속은 의심 (2026-12-21 전수조사 · kraft2017 카드는 Li₆PS₅Cl ≈1.3 mS/cm).
- **Q. 공개 CIF 를 DFT 출발 구조로 써도 되나?** — 권하지 않는다. 291–292 개는 분수좌표에 σ 0.01 잡음 (10 Å 셀이면 좌표당 0.1 Å) 이 들어갔고, 26 개는 조성이 표와 다르다 (아지로다이트 하나는 Li 가 1.9 배). ICSD ID 로 원본을 받아 쓴다.
- **Q. 'GNN 이 RF 보다 못하다' 를 보고서에 써도 되나?** — "OBELiX v1.0.0 분할에서" 와 "시험 1 회 · 검열값 처리 미기재" 단서를 붙이면 된다. 검열값 37 개가 −15 로 점수에 들어갔다면 GNN 시험 MAE 의 상당 부분이 그 몫일 수 있다 (§10-3).
- **Q. 실험 σ 산포 0.63 을 우리 MD 오차 막대로 쓸 수 있나?** — 실험 쪽 띠로는 쓸 수 있다 ('같은 물질 반복 측정 log₁₀ RMSD 0.63 · 48 묶음 122 개 [Therrien 2026]'). 우리 MD 쪽 오차와 합치거나 우리 σ 값을 그 옆에 쓰는 것은 레지스트리 규율 (absolute_sigma 금지) 에 걸린다.
- **Q. csv 와 원문이 다른 곳은 어디인가?** — CIF 출처 나눔 (230/30/61 대 234/27/60) · 부분 점유 249 대 245 · 잡음 CIF 수 (본문 안에서도 292 ↔ 291) · '중복 걸렀다' 대 '중복' 메모 행 11 · 검열값 37 개 (원문은 `<10⁻¹⁰` 만 말함). 반복 측정 산포 · 벤 · 원소 비율은 정확히 맞는다.
- **Q. 프리프린트와 정식본 중 무엇을 인용하나?** — 정식본 (*Digital Discovery* 5, 910–918). 숫자는 같고 정식본에 McHaffie 비교 · 고친 문장이 더 있다.
- **Q. DEM 에 쓸 것이 있나?** — 값은 없다. '측정 σ 는 압력 · 기공 · 공정에 달렸고 데이터에 그 정보가 없다' 는 저자 한계 문장 하나만 (§7-2).

---

## 12. 인용 가능 문장 (deck/paper 용 — 표지 그대로)

- ✅ "Experimental room-temperature ionic conductivities of the same Li solid electrolyte (same composition and space group) measured in different studies scatter by an RMS deviation of 0.63 in log₁₀ σ (mean absolute deviation from the median 0.41; 48 materials, 122 entries) [Therrien et al., Digital Discovery 2026, 5, 910, Section 4]."
- ✅ "OBELiX lists three room-temperature conductivities for Li₆PS₅Cl spanning 0.033–2.05 mS cm⁻¹ (a 62-fold range) [OBELiX v1.0.0 table; original sources Kraft 2017, 2012 SSI, 2011 pssa]." — '[자료 셈]' 단서와 함께. ⛔ **보류 (2026-12-21 전수조사)**: 2.05 를 Kraft 2017 에 귀속하는 부분이 kraft2017 카드 (Li₆PS₅Cl ≈1.3 · ≈2 = Cl₀.₅Br₀.₅) 와 어긋난다 — 원문 대조 전에는 출처 괄호 없이 범위만 쓰거나 쓰지 않는다.
- ✅ "The authors note that measurement conditions (frequency, pressure), microstructure (grain size, porosity) and processing (sintering, cold/hot pressing) affect measured conductivity but are absent from the dataset [Therrien 2026, Section 5]."
- ✅ "On a leakage-controlled split, a random forest on composition, space group and lattice parameters (test MAE 1.59 log₁₀ units) outperformed 3D graph networks (2.52–3.08 on the CIF subset), which were close to a median predictor (2.81) [Therrien 2026, Table S1]." — 검열값 처리 미기재 단서.
- ⛔ "OBELiX CIFs can be used directly as DFT/MD starting structures" — 잡음판 · 조성 어긋남 26.
- ⛔ "A model MAE below 0.41 means overfitting" (일반 명제로) — §10-4.
- ⛔ "Structural noise of 0.01 does not affect structure-based learning" — §10-7.
- ⛔ OBELiX σ 를 우리 MD σ 와 같은 표에 (정의 · 규율).

---

## 13. [미확인] 목록 (본문 9 쪽 + SI 6 쪽 · csv · CIF 전수에 없음 · 또는 원문 밖)

- 학습/시험 배정 (어느 항목이 시험인지) — 업로드 csv 에 없음 · 저자 저장소에만 (링크는 열지 않음). **1저자가 분할 파일을 주면 §10-3 검열값 영향을 정확히 셀 수 있다.**
- 검열값의 학습 · 점수 처리 · '실온' 의 온도 범위 · σ 측정 방법.
- 업로드 csv 가 v1.0.0 인지 (버전 표시 없음).
- McHaffie 2025 겹침 256 의 행 단위 목록.
- Fig. 4 오차 막대의 뜻 · Fig. 3 '×' 표지의 뜻.
- 잡음 넣을 때 특수 위치 처리 · 어느 CIF 가 잡음판인지 (zip 파일 이름으로 구분 안 됨).
- 사전학습 모델의 하이퍼파라미터.
- 반복 측정 묶음이 '중복' 메모 행을 포함하는지.

### 본문이 가리키나 SI 에 없는 것

- **없음.** Table S1–S4 · Fig. S1 · SI §I–IV 가 본문 인용과 모두 맞는다.

---

## 14. 참고문헌 — 우리가 더 볼 것 (litdb 에 없음 · `ls` · grep 확인 2026-12-21)

| 참고문헌 (원문 목록 그대로) | 왜 |
|---|---|
| [8] C. J. Hargreaves, M. W. Gaultois, L. M. Daniels, E. J. Watts, V. A. Kurlin, M. Moran, Y. Dang, R. Morris, A. Morscher, K. Thompson, et al., *npj Comput. Mater.*, 2023, 9, 9 | LiIon 데이터셋 (820 · 온도별 σ) — OBELiX 의 두 출발점 중 하나 · 온도 의존 자료 |
| [9] F. A. Laskowski, D. B. McHaffie and K. A. See, *Energy Environ. Sci.*, 2023, 16, 1264–1276 | 1346 개 σ_RT + ICSD 344 — OBELiX 출발점 |
| [10] D. B. McHaffie, Z. W. Iton, J. M. Bienz, F. A. Laskowski and K. A. See, *Digital Discovery*, 2025, 4, 1518–1533 | 같은 시기 경쟁 데이터셋 571 · 256 겹침 |
| [12] F. Yang, E. C. dos Santos, X. Jia, R. Sato, K. Kisu, Y. Hashimoto, S.-i. Orimo and H. Li, *Nano Mater. Sci.*, 2024, 6, 256–262 | DDSE 2448 · 온도 132–1262 K 범위 σ |
| [14] J. Qi, S. Banerjee, Y. Zuo, C. Chen, Z. Zhu, M. H. Chandrappa, X. Li and S. P. Ong, *Mater. Today Phys.*, 2021, 21, 100463 | 계산 σ ↔ 실험 σ 차이를 메우는 연구 — 우리 MD σ 대조 규약 |

---

## 15. 용어집 (이 카드를 자립시키기 위해 · 뜻은 원문 쓰임 그대로)

| 용어 | 뜻 |
|---|---|
| σ_RT | 실온 이온전도도 (S/cm) — 이 데이터셋의 표적 |
| 총 (total) / 벌크 (bulk) σ | 분말 펠릿 전체 (입계 · 결함 포함) / 결정 알갱이 안쪽만의 σ |
| CIF | 결정 정보 파일 — 격자 + 원자 위치 + 점유 |
| 부분 점유 | 한 자리에 원자가 확률로만 있음 (예 Li 0.5) — 무질서 · 빈자리 |
| 근접 일치 (close match) | 같은 공간군 · 조성 ±0.05 · 격자 ±3 % 인 다른 출처 구조를 대신 붙인 것 |
| 검열값 | `<1E-10` 처럼 측정 한계 아래라 숫자가 없는 값 |
| 데이터 누출 (leakage) | 같은 논문 · 같은 조성이 학습과 시험에 나뉘어 들어가 시험 성능이 부풀려지는 것 |
| 중앙값 예측 | 학습 집합 σ 중앙값 하나를 모든 항목에 내는 기준선 |
| MAE (이 논문) | log₁₀ σ 의 평균 절대 오차 — 1.0 = 한 자릿수 |
| RMSD / MAD (§4) | 반복 측정 묶음 평균과의 제곱평균제곱근 차 / 묶음 중앙값과의 평균 절대 차 |
| dis-CGCNN · dis-SO3Net | 원소 임베딩을 점유로 가중 평균한 '자리 임베딩' 으로 바꾼 판 |
| p- (사전학습) | Materials Project 띠틈 · 형성에너지 · 페르미 에너지로 미리 학습한 모델 |
| 5 겹 교차검증 | 학습 집합을 다섯으로 나눠 넷으로 학습 · 하나로 검증을 돌아가며 |

---

## 🔗 관련 카드

- [`jain2026_ml_pipelines_solid_state_electrolyte_design`](jain2026_ml_pipelines_solid_state_electrolyte_design.md) — SSE ML 파이프라인 리뷰 · OBELiX (arXiv 판) 를 데이터셋 표에 넣음 (L201) · 보고량 표준이 σ_RT 라는 지적 (L72).
- [`phuthi2026_mlip_ssb_perspective`](phuthi2026_mlip_ssb_perspective.md) — MLIP 관점 리뷰 · OBELiX 를 실험 σ 데이터셋으로 언급 (L60).
- [`kim2026_reewc_forgetting_aware_finetuning_sevennet_umlip_lpscl`](kim2026_reewc_forgetting_aware_finetuning_sevennet_umlip_lpscl.md) · [`deng2025_mlip_finetune_disordered_multicomponent_sse_liybc_halide`](deng2025_mlip_finetune_disordered_multicomponent_sse_liybc_halide.md) — MLIP-MD σ 를 실험과 견준 카드들 (실험 쪽 산포 띠를 붙일 자리).

## 원문 대조 기록 (이 카드 작성 중 직접 확인한 것 · 2026-12-21)

- 본문 · SI · 프리프린트 텍스트를 PyMuPDF 로 뽑아 문장 단위 diff (참고문헌 번호 지움 · 유사도 0.85 미만만 검토) 와 숫자 집합 대조 — 숫자는 McHaffie 셋 (571 · 256 · 238) 말고 같음.
- 표 1 · S1–S4 숫자를 PDF 텍스트에서 옮기고 크롭 그림과 눈으로 대조.
- csv 599 행 · CIF 321 개를 스크립트로 셈 (§3-6) — 반복 측정 0.63/0.41 · 벤 일곱 칸 · 원소 비율 재현.
- Fig. 4 값은 §5b 방법으로 두 번 판독.
