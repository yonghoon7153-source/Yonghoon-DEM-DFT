<!-- digest 2026-12-21 · 듀엣 세션 (litdb-curator 절차 · 대피 가지 claude/evac-2026-12-16) · status N-188 · 정독 227
     업로드 파일 = 정식본 본문 PDF (17 쪽 = IOP 표지 1 + 본문 16) · SI PDF (5 쪽) · arXiv:2512.05489v1 프리프린트 PDF (29 쪽 · 대조용) · 1저자 메모 'A5. 출처와 자료 상태.txt' (대조용 자료로만 읽음). 서지는 정식본 PDF 첫 쪽 (PDF p.2) 에서 직접 확인했다.
     1저자가 준 GitHub 주소 (John2021-hub/mace-ft-tutorial · Optimizers) 는 읽기만 했다 — 아무것도 받거나 돌리지 않았다 (§2 '코드 · 자료').
     ⚠ 이 논문은 **MACE 파운데이션 MLIP 를 미세조정할 때 옵티마이저 (1 차 7 종 + L-BFGS 다듬기) 를 견준 ML 방법 논문** 이다. DFT 계산은 MoS₂ 포논 기준 하나 (VASP PBE · DFPT) · 우리 argyrodite 물성 4축 (A–D) 행 없음 · **DEM · MPM 내용 0**. 분류 = DFT 축 (MLIP 학습 도구) 의 🔧 방법 원전.
     쪽 번호: **본문은 '인쇄 쪽 p.N' = PDF 쪽 N+1** (PDF p.1 = IOP 표지 · 인쇄 p.1 = PDF p.2 · … · 인쇄 p.16 = PDF p.17). 카드의 'p.N' = 인쇄 쪽. 크롭 파일 이름 · figures.json 의 page 는 **PDF 쪽** (예: txt_p13_md_setup = PDF p.13 = 인쇄 p.12). **SI 는 PDF 쪽 = 인쇄 쪽 (SI p.1–5)**.
     크롭 42 장 = 도구 9 (Fig. 1–6 · Table 1–3) 중 3 장 다시 자름 (tab_1 · tab_2 · tab_3 — 도구가 쪽 전체를 잡음) + 손 33 (SI 표 C1 · C2 · 그림 C1 · 알고리즘 1 · 식 9 장 · 근거 문단 20).
     원해상도로 본 것: 42 장 전부 + 본문 Fig. 2–6 · SI Fig. C1 은 PDF 를 220 dpi 로 다시 렌더해 [판독] 값을 두 번 읽었다 (§5b). Fig. 3(b) 레이더는 픽셀 좌표로 반지름을 재서 읽었다 (방법 §5b).
     표지: [인쇄] = 원문에 적힌 값 (그림 안에 인쇄된 숫자 포함) · [판독] = 그림 눈금에서 읽은 값 · [카드 산술] = 식을 밝힌 재계산 · [추정] = 원문이 말하지 않은 해석 · [미확인] = 원문 전수에 없음 또는 원문 밖.
     우리 W · ΔW · σ̄ 수치 (DEM 03) 와 Li₂S 도핑 장벽 · 에너지 값은 싣지 않는다 (위치만). 우리 MLIP (UMA) 값도 위치만 댄다. -->

# Beyond Adam: disentangling optimizer effects in the fine-tuning of atomistic foundation models — Xiaoqing Liu, Yangshuai Wang, Teng Zhao (*AI Sci.* 2, 015004, 2026)

> slug `liu2026_beyond_adam_optimizer_finetuning_mace_lbfgs_refinement` · DOI `10.1088/3050-287X/ae5078` · type `comp — ML 방법: MACE 파운데이션 MLIP 미세조정의 옵티마이저 벤치마크 (SGD · Adam · AdamW · RAdam · LAMB · Ranger · ScheduleFree) + L-BFGS 2 차 다듬기 · 전처리 (preconditioning) 해석` · PDF `litdb/inbox/liu2026_A5_main.pdf` + `liu2026_A5_SI.pdf` (git 무시 자리) · digested `2026-12-21`
> elements: Si, C, H, N, O, Mo, S, Li, Fe, P, Zn, Ga
> methods: MLIP, MACE, NequIP, fine-tuning, multi-head replay, optimizer, L-BFGS, DFT, DFPT, phonopy, LAMMPS, MD
> 작성: 듀엣 litdb-curator 세션 · 2026-12-21 (KST) · 1저자 12-18 업로드 A5 (N-188)
> **저자**: **Xiaoqing Liu** (NUS 기계공학) · **Yangshuai Wang\*** (NUS 수학) · **Teng Zhao\*** (SJTU 자연과학연구원 · SJTU–충칭 AI 연구원) [인쇄 · p.1]. 기여: Liu = 조사 · 분석 · 시각화 · 초고 / Wang · Zhao = 구상 · 지도 · 검토 (p.14).
> **출판**: 투고 2025-12-08 · 수정 2026-02-02 · 수락 2026-03-04 · 출판 2026-03-19 · OPEN ACCESS · CC BY 4.0 [인쇄 · p.1]. 학술지 *AI for Science* (IOP · Dongguan Institute of Materials Science and Technology, CAS).
> **코드 · 자료 공개**: 본문 '자료 공개' 문단 = GitHub `John2021-hub/mace-ft-tutorial/blob/main/Optimizers` (p.14) · §3 머리 = 같은 저장소 뿌리 (p.7 · `txt_p8_code_data_seeds.png`). 그 'Optimizers' 는 **폴더가 아니라 4 줄짜리 파일 하나** 이고 안에는 'Codes:' · 'Data:' 두 OneDrive 공유 링크만 있다 (2026-12-21 웹 열람 · 읽기만). OneDrive 링크는 열지 않았다 (1저자가 준 주소가 아니라 읽은 글 속 링크라서) → 학습 설정 · 데이터는 이 카드에서 [미확인] (§13).
> **같은 저자 · 같은 저장소 카드**: [`liu2026_finetuning_umlip_tutorial`](liu2026_finetuning_umlip_tutorial.md) (J. Appl. Phys. 2026 튜토리얼 · 이 논문 ref [37] · 저장소를 2026-09-09 에 clone 한 실측 기록이 그 카드 §3).
> **이 카드에서 실제로 본 그림**: 위 머리 주석 그대로 (42 장 전부 원해상도).

---

## 0. 결론 먼저 — 이 논문을 어디에 쓰나

### 0-1. 판정 다섯

1. **분류 = DFT 축 (MLIP 학습 도구) 의 🔧 방법 원전 · DEM 0**. 파운데이션 MLIP (MACE-OFF-23 · MACE-MPA-0 · MACE-MP-0 계열) 를 미세조정할 때 **옵티마이저만 바꾸면 무엇이 달라지는가** 를 본 논문이다. 우리 argyrodite 와 같은 줄에 놓을 물성 숫자가 없다 (LFP 힘 RMSE 하나가 배터리 재료이나 소환값 · §7-1). 입자 · 압착 · 기공 내용 0 → `comparison_vs_ours_DEM.md` · `INDEX_DEM.md` 행 없음.
2. **주된 주장** = "기본값 Adam 은 최선이 아니다 — AdamW · ScheduleFree 가 곡률 조건을 더 잘 맞춰 힘 정확도가 좋고, SGD 는 느리고 불안정하다. 짧은 L-BFGS 다듬기 (20–40 걸음) 는 비등방 계 (그래핀–물 계면) 에서 포논 · MD 안정성을 고친다" (초록 · §3 · §4). **3BPA (MACE-OFF-23) 표 1 은 이 주장을 뒷받침한다** — 300 K 힘 RMSE Adam 13.4 → AdamW 8.1 · ScheduleFree 8.5 meV/Å [인쇄 · `tab_1.png`] (그림 2: −39.6 · −36.6 % [인쇄]).
3. **그러나 주장의 일반화는 자기 표와 여러 곳에서 어긋난다** (§10 원문 문제 18 건). 가장 큰 셋: ① SI 표 C2 (NequIP) 에서 **ScheduleFree 힘 31.20 대 Adam 9.40 meV/Å (3.3 배 나쁨)** 인데 본문은 "순위가 identical" 이라 적었다 (p.8–9 · `txt_p9_p10_nequip_ranking_identical.png`) ② Si (표 2) 에서는 AdamW 의 이득이 표준편차 안 (SFs 30.1 ± 3.61 대 31.8 ± 2.27) 이고 ScheduleFree 는 SFs 힘이 Adam 보다 9 % 나쁘다 [카드 산술] ③ L-BFGS 이득을 "Mo · MoS₂ 불변" 이라 했으나 표 3 의 MoS₂ 는 −13 % (Adam) · −28 % (ScheduleFree) 이다 [카드 산술].
4. **'곡률 조건 (curvature conditioning)' 은 한 번도 재지 않았다** — 헤시안 고유값 · 조건수 κ · 유효 지수 α 를 측정한 그림 · 표가 없다. 부록 A 의 κ(PH) = κ(H)^(1−α) 는 이상화 정리 (P 가 H 와 교환 · 대각) 이고, 결과와의 연결은 서술뿐이다 (§6 · §10-1). 또 **학습 하이퍼파라미터 (기본 학습률 · 배치 · epoch · weight decay 값 · β · L-BFGS 기억 m · 조기 종료 인내) 가 본문 · SI 어디에도 없다** (§5-3).
5. **우리에게 주는 것 = 절차 셋 (값 아님)**: ① 옵티마이저 비교를 RMSE 로 끝내지 말고 **물성 (포논 Γ 음향 가지 · GSFE · MD 온도 안정 · RDF · MSD) 으로 다시 재라** — 그래핀–물 Adam+L-BFGS 는 힘 RMSE 10.2 meV/Å (ScheduleFree 기본 11.5 보다 낮음) 인데도 MD 에서 온도가 ≈1600 K 까지 튄다 [인쇄 표 3 · 판독 그림 5a] ② 씨앗 3 개 평균 ± 표준편차 보고 ③ L-BFGS 다듬기는 **고정 데이터에서만** (능동 학습 루프에는 쓰지 말 것 · p.6). 우리 계산기 UMA (fairchem · eSEN) 는 이 논문 범위 밖이고, 옵티마이저 순위가 아키텍처에 따라 바뀐다는 것을 이 논문 자기 SI 표 C2 가 보여 준다 (§7-1).

### 0-2. ★ 고른 의도 대조 (1저자 말: "첫번째 논문이고 dft, dem 잘 분류해서 써줭" · "본문 읽고 sup 같은거 누락됐다 싶으면 얘기해줘" · 업로드 메시지: 정식본으로 카드 · 프리프린트와 차이 · GitHub Optimizers 에 참고할 것)

| 의도의 문장 | 원문이 채우나 | 위치 · 값 · 조건 |
|---|---|---|
| DFT 쪽으로 쓸 것이 있나 | **채움 (MLIP 학습 절차) · 물성 값 대조는 없음** | 옵티마이저 7 종 + L-BFGS 비교 (§2.2 · §3) · 물성 재검증 목록 (탄성 · GSFE · 포논 · MD) · 씨앗 3 개 보고 · DFT 는 MoS₂ 포논 기준 (VASP PBE 500 eV · DFPT · 6×6×1 · p.10) 하나 |
| DEM 쪽으로 쓸 것이 있나 | **없음** | 입자 · 접촉 · 압착 · 기공 · 응력–변형 0. 'Mo 탄성 상수 · GSFE' 는 원자 결정 물성이고 DEM 입력이 아니다 |
| 둘을 섞지 않고 나눠 쓰기 | **채움** (카드 판정) | DFT 표 (`comparison_vs_ours.md` §J-0 약칭 한 행 · **§J-122** 블록) 에만 · DEM 표 · `INDEX_DEM.md` 행 없음 |
| 정식본으로 카드 · 프리프린트와 차이 | **채움** | 숫자 · 그림은 같음 (NequIP 표 C2 · MoS₂ 자료 적은 경우 그림 C1 만 새로 들어감) · 결론 문단이 바뀜 (프리프린트: L-BFGS "비용 때문에 목표 응용에 한정" → 정식본: "비용 무시할 만 · 필수") §2-3 |
| GitHub Optimizers 에서 참고할 것 | **일부 — 저장소에 코드 · 설정 실물이 없음** | 'Optimizers' = OneDrive 링크 두 개만 적힌 파일 (§2 '코드 · 자료') · 하이퍼파라미터는 여전히 [미확인] |
| SI 누락 | **없음** | 본문이 부르는 부록 A · B · C (식 A.1–A.3 · 알고리즘 1 · 표 C1 · C2 · 그림 C1) 가 SI 5 쪽에 다 있다. 1저자 메모 "별도 부속자료 확인되지 않음" 은 arXiv 판 기준 — 정식본에는 SI 가 있다 (1저자가 올린 그 파일) |

---

## 1. 한 줄 요약

MACE 파운데이션 MLIP (MACE-OFF-23 · MACE-MPA-0) 를 multi-head replay 로 미세조정할 때 1 차 옵티마이저 7 종을 3BPA · Si 에서 견주고 (씨앗 3 개), Adam · AdamW · ScheduleFree 끝점에 L-BFGS 를 20–40 걸음 더해 Mo · MoS₂ · LFP · ZnO/GaN · 그래핀–물에서 힘 RMSE · 탄성 · GSFE · 포논 · MD 를 다시 재서, "AdamW · ScheduleFree 가 낫고 L-BFGS 는 비등방 계에서 물성을 고친다" 고 전처리 (대각 P_t 가 헤시안 스펙트럼을 누른다) 로 해석한 벤치마크 — 3BPA 에서는 뚜렷하나 Si · NequIP · MoS₂ 표와 본문 문장이 어긋나는 곳이 많다.

---

## 2. 메타

- **서지**: X. Liu, Y. Wang, T. Zhao, "Beyond Adam: disentangling optimizer effects in the fine-tuning of atomistic foundation models", *AI Sci.* **2** (2026) 015004 (16pp) · DOI 10.1088/3050-287X/ae5078 [인쇄 · p.1]. 프리프린트 arXiv:2512.05489v1 [physics.comp-ph] 2025-12-05 [인쇄 · 프리프린트 p.1 띠].
- **분량**: 정식본 본문 16 쪽 (Fig. 1–6 · Table 1–3 · 식 1–14 · 참고문헌 86 개 p.14–16) + SI 5 쪽 (부록 A 정리 · 부록 B L-BFGS 절차 + 알고리즘 1 · 부록 C 학습률 ablation 표 C1 · MoS₂ 자료 적은 경우 그림 C1 · NequIP 표 C2 · SI 참고문헌 1 개).
- **SI 완전성**: 본문이 부르는 부록 A (p.4 · 6 · 7 · 8) · B (p.6) · C (p.8) 를 하나씩 찾아 SI p.1–5 에 모두 있음을 확인. **SI 누락 없음.** 다만 본문 p.8 'appendix C' 의 NequIP 결과는 3BPA **300 K 한 조건만** 있다 (600 K · 1200 K · dihedral 없음 · 표 C2).
- **코드 · 자료**: §3 머리 "All codes, datasets, and training configurations required to reproduce the results … are available at https://github.com/John2021-hub/mace-ft-tutorial" (p.7) · '자료 공개' 문단은 그 저장소의 `blob/main/Optimizers` (p.14). 2026-12-21 열람: `Optimizers` 는 4 줄짜리 파일 · 내용 'Codes:' OneDrive 링크 · 'Data:' OneDrive 링크 둘뿐. **저장소 안에 옵티마이저 비교 코드 · 설정 파일은 없다.** OneDrive 는 열지 않음 (§13).
- **계산 환경**: MD = LAMMPS · 단일 NVIDIA A800 GPU (p.12). 학습 GPU · 시간은 그림 6 의 'Time per Epoch' 축뿐 (§3-4).
- **사용 모델**: MACE-OFF-23 (3BPA · 분자) · MACE-MPA-0 (Si · 무기) [인쇄 · p.7]. §3.2 다섯 계 (Mo · MoS₂ · LFP · ZnO/GaN · 그래핀–물) 의 출발 체크포인트는 **적혀 있지 않다** (MACE-MP-0 계열이라는 p.3 서술뿐) [미확인]. 아키텍처 비교용 NequIP (SI 표 C2) 는 '사전학습 모델' 인지 처음부터 학습인지 적혀 있지 않다 [미확인].
- **씨앗**: §3.1 "All experiments are repeated with three random seeds" (p.7) — 표 1 · 2 · C2 에 괄호 표준편차. **표 3 · 그림 3–6 · 표 C1 에는 표준편차가 없다** (씨앗 하나인지 평균인지 [미확인]).
- **오타 · 표기** (값에 영향 없음): 'Author contributiors' (p.14) · 'LAMBs [60] extends' (p.5) · GSFE 단위 'J m²' (p.10 · 'J m⁻²' 이어야 함 · 프리프린트는 'J/m⁻²' 꼴) · SI p.4 "(approximately 20% of the original dataset" 닫는 괄호 없음 · 'efficientfine-tuning' (SI p.2) · 그림 6 왼쪽 범례 'Radam'.

### 2-3. 프리프린트 (arXiv:2512.05489v1) 대비 — 정식본에서 바뀐 것 (문장 단위 diff · 숫자 전수 대조)

| 항목 | 프리프린트 (29 쪽 · 부록 본문 끝에) | 정식본 (16 쪽 + SI 5 쪽) |
|---|---|---|
| 표 1–3 · C1 숫자 · 그림 2–6 | — | **같음** (숫자 전수 대조 · 그림 눈으로 대조 · D 라벨 3.5e-6 · 2.7e-6 · 1.4e-6 같음) |
| NequIP (SI 표 C2) | **없음** | 새로 · 3BPA 300 K 하나 · "순위 identical" 문장 (p.8–9) 과 함께 |
| MoS₂ 자료 적은 경우 (SI 그림 C1 · 200 구조 ≈ 20 %) | **없음** | 새로 |
| multi-head replay 설명 | 없음 | 새로 (p.4) — "Throughout all experiments, we adopt the multi-head replay fine-tuning framework [67]" |
| 미세조정 = 국소 다듬기 · 'basin of attraction' 문단 | 없음 | 새로 (p.4) |
| L-BFGS 는 고정 데이터에서만 (능동 학습 루프 제외) | 없음 | 새로 (p.6 · `txt_p7_lbfgs_fixed_dataset_caveat.png`) |
| 코드 · 자료 공개 문장 | 없음 | 새로 (p.7 · p.14) |
| "넓은 딥러닝 쪽은 AdamW 로 옮겨 갔다" | 없음 | 새로 (p.2) |
| 결론 (§4) — L-BFGS 비용 | "short second-order refinement stages using L-BFGS can further polish **energy** accuracy when required, although **their computational cost limits their use to targeted applications**" | "This step **incurs negligible computational cost** but effectively resolves residual force errors …" · 비등방 계에 "**indispensable**" (p.13–14) — **같은 숫자 위에서 판정이 뒤집힘** (그림 6 오른쪽에 L-BFGS 단계 시간이 따로 없다 · §10-14) |
| 결론 — 데이터가 주인 | 없음 | "We acknowledge that the quality of training data and the scale of pre-training are the dominant factors" (p.13) |
| 전망 | 저랭크 곡률 · 등변 블록 전처리 | Shampoo · Muon 을 이름으로 · 'physics-aware' 전처리 (p.14) |
| 초록 | 'RAdam · SGD · LAMB' 약어 | 'rectified Adam · stochastic gradient descent · layerwise adaptive moment' 로 풀어 씀 (내용 같음) |

⇒ **정식본의 새 근거 둘 (표 C2 · 그림 C1) 이 모두 본문 문장과 어긋난다** (§10-2 · §10-9). 심사 중 더해진 자료로 보이며 [추정], 문장은 그 자료를 반영하지 않았다.

---

## 3. 핵심 수치 (★ 전부 쪽 · 표 · 그림 표지 병기)

### 3-1. 3BPA (MACE-OFF-23 · 300 K 로 학습) — 표 1 (p.8 · `tab_1.png`) [인쇄 · 씨앗 3 개 평균 (표준편차)]

| 조건 | 양 | SGD | Adam | AdamW | RAdam | LAMB | Ranger | ScheduleFree |
|---|---|---|---|---|---|---|---|---|
| 300 K (분포 안) | E meV/atom | 0.7 | 0.4 (0.12) | **0.2** | 0.6 | **0.2** | 0.3 | **0.2** |
| | F meV/Å | 27.9 | 13.4 (1.70) | **8.1** (0.02) | 12.2 | 9.2 | 11.5 | **8.5** (0.02) |
| 600 K | E | 1.0 | 0.5 | **0.4** | **0.4** | 0.5 | **0.4** | **0.3** |
| | F | 34.5 | 21.6 | **15.5** | 21.5 | 16.8 | 19.2 | **15.8** |
| 1200 K | E | 1.4 | 0.9 | **0.7** | 0.9 | 0.8 | **0.7** | **0.6** |
| | F | 52.5 | 50.2 | **38.1** | 50.7 | 40.1 | 42.2 | **38.4** |
| dihedral | E | 1.1 | 0.6 | 0.4 | **0.3** | 0.4 | **0.3** | **0.2** |
| | F | 25.5 | 14.6 | **11.3** | 14.6 | 12.1 | 13.6 | **11.4** |

- 그림 2 (p.8 · `fig_2.png`) 는 이 표의 힘 열을 Adam 대비 % 로 다시 그린 것이고 막대 위 숫자가 인쇄돼 있다 [인쇄]: AdamW 39.6 / 28.2 / 24.1 / 22.6 % · ScheduleFree 36.6 / 26.9 / 23.5 / 21.9 % · LAMB 31.3 / 22.2 / 20.2 / 17.1 % · Ranger 14.2 / 11.1 / 15.9 / 6.9 % · RAdam 9.0 / 0.5 / −1.0 / 0.0 % · SGD −108.2 / −59.7 / −4.6 / −74.7 % (300 / 600 / 1200 K / dihedral). 표로 다시 셈: 전부 맞고 LAMB 1200 K 만 (50.2 − 40.1)/50.2 = 20.1 % ↔ 인쇄 20.2 (반올림 차) [카드 산술].
- ⚠ 본문 "typically reducing force RMSE by **5%–15%**" (p.7) 는 이 그림의 AdamW · ScheduleFree · LAMB (17–40 %) 와 맞지 않는다 (§10-3).
- Adam 300 K 힘의 표준편차 1.70 meV/Å 는 다른 칸 (0.02–0.2) 보다 10–80 배 크다 — Adam 이 씨앗에 민감하다는 신호이거나 씨앗 하나가 튄 것 [추정 · 원문 언급 없음].

### 3-2. Si (MACE-MPA-0) — 표 2 (p.8 · `tab_2.png`) [인쇄]

| 조건 | 양 | SGD | Adam | AdamW | RAdam | LAMB | Ranger | ScheduleFree |
|---|---|---|---|---|---|---|---|---|
| SFs (적층 결함) | E meV/atom | 5.1 | 2.1 (0.46) | 2.3 (0.17) | **1.9** (0.20) | **1.8** (0.21) | 2.3 | 2.1 |
| | F meV/Å | 31.7 (0.10) | 31.8 (2.27) | **30.1** (3.61) | 31.5 | **30.3** (1.42) | 39.0 | 34.7 (1.32) |
| a-Si (비정질) | E | 8.0 | 7.7 | **7.5** | 8.0 | 7.6 | 8.4 | **7.1** |
| | F | 80.7 | 66.1 (0.45) | 66.2 (0.90) | 66.3 | **64.3** (0.30) | 65.0 | **64.0** (0.50) |

- Adam 대비 힘 변화 [카드 산술 = (Adam − X)/Adam]: SFs AdamW +5.3 % · RAdam +0.9 · LAMB +4.7 · Ranger **−22.6** · ScheduleFree **−9.1** · **SGD +0.3 (Adam 보다 조금 나음)** / a-Si AdamW −0.2 · RAdam −0.3 · LAMB +2.7 · Ranger +1.7 · ScheduleFree +3.2 · SGD −22.1 %.
- ⇒ Si 에서 옵티마이저 차이는 **대부분 씨앗 표준편차 (Adam 2.27 · AdamW 3.61 meV/Å) 안** 이다. 본문 "AdamW, ScheduleFree, LAMB, and RAdam all outperform Adam, while SGD lags far behind" (p.8) 는 SFs 힘에서 ScheduleFree · SGD 두 칸이 반대다 (§10-4).
- 학습 · 시험 구성 (Si 학습 데이터가 무엇이고 SFs · a-Si 가 몇 구조인지) 은 적혀 있지 않다 — ref [73] (Bartók 2018 GAP-18) 인용뿐 [미확인].

### 3-3. L-BFGS 다듬기 — 표 3 (p.9 · `tab_3.png`) [인쇄 · 힘 RMSE meV/Å · 표준편차 없음]

| 계 | Adam 기본 | +L-BFGS | AdamW 기본 | +L-BFGS | ScheduleFree 기본 | +L-BFGS | 변화 [카드 산술] (Adam / AdamW / SF) |
|---|---|---|---|---|---|---|---|
| Mo (BCC) | 32.1 | 32.5 | 28.6 | 28.6 | 23.5 | 23.5 | **+1.2 %** (나빠짐) / 0 / 0 |
| MoS₂ (2D) | 3.1 | **2.7** | 2.2 | 2.2 | 3.9 | **2.8** | **−12.9 %** / 0 / **−28.2 %** |
| LFP (양극) | 66.8 | **66.5** | 65.4 | **65.3** | 66.2 | **66.1** | −0.4 / −0.2 / −0.2 % |
| ZnO/GaN | 9.2 | **9.1** | 7.5 | 7.5 | 9.4 | 9.4 | −1.1 / 0 / 0 % |
| 그래핀–물 | 12.2 | 10.2 | 10.4 | **10.1** | 11.5 | **10.7** | **−16.4** / −2.9 / −7.0 % |

- 굵은 글씨 = "L-BFGS 가 줄인 칸" (캡션). ⚠ **그래핀–물 Adam 12.2 → 10.2 (−16 %, 표에서 가장 큰 축에 드는 감소) 만 굵지 않다** (§10-6). LFP 의 0.1–0.3 meV/Å 감소는 굵다 (표준편차 없이 유의성 판단 불가).
- 다듬기 길이 "20–40 steps, adapted to the specific conditioning of each system" (p.9) — 계마다 몇 걸음인지는 없다 [미확인].
- LFP 힘 RMSE 65–67 meV/Å 는 다른 계보다 한 자리 크다 — 'phase coexistence and compositional disorder' 라 했으나 데이터 · 조성 (x) 은 적혀 있지 않다 [미확인].

### 3-4. 비용 — 그림 6 (p.13 · `fig_6.png`) [판독 · 로그 축]

- **왼쪽 (3BPA · 1 차 옵티마이저)**: x = 'Time per Epoch (s)' 10.39–10.97 s 사이에 7 종이 다 모인다 [판독] — epoch 당 시간 차이는 최대 ≈ 5 % [카드 산술]. 300 K 원 (y): AdamW ≈ 8 · ScheduleFree ≈ 8.5 · Ranger ≈ 11 · Adam ≈ 13 · RAdam ≈ 12 · LAMB ≈ 9 · SGD ≈ 28 meV/Å [판독 · 표 1 과 맞음]. ⚠ **같은 옵티마이저의 300 K 원과 1200 K 네모가 x 에서 0.04–0.24 s 어긋난다** (예: SGD 원 ≈ 10.39 · 네모 ≈ 10.63 · RAdam 원 ≈ 10.49 · 네모 ≈ 10.73 s) [판독] — 학습은 하나인데 시험 온도에 따라 학습 시간이 다를 수 없다 (§10-13).
- **오른쪽 (다섯 계 · L-BFGS 다듬은 모델만)**: x = 'Time per Epoch (min)' — MoS₂ ≈ 0.5 (AdamW) · 1.2 (Adam) · 1.4 (ScheduleFree) min · Mo · LFP · ZnO/GaN ≈ 6–8 min · 그래핀–물 ≈ 110–190 min [판독]. y 는 표 3 의 +L-BFGS 열과 맞는다 (MoS₂ Adam 만 ≈ 3.0 [판독] ↔ 표 2.7). ⚠ 캡션은 "base 와 refined 를 견준다" 고 하나 **범례 · 점에는 L-BFGS 다듬은 것 (Adam-LBFGS · AdamW-LBFGS · ScheduleFree-LBFGS) 만 있다** — 본문의 "refinement trajectory … is primarily horizontal" (p.13) 를 그림에서 확인할 수 없다 (§10-14).
- **L-BFGS 단계 자체의 시간 · 걸음당 비용은 숫자로 없다.** 정식본 결론의 "negligible computational cost" (p.14) 는 근거 숫자 없이 선언이다.

### 3-5. 물성 — Mo · MoS₂ · 그래핀–물 (그림 3–5)

| 관측량 | 값 | 위치 · 표지 |
|---|---|---|
| Mo GSFE ⟨121⟩ RMSE | Adam 0.17 → 0.17 · AdamW 0.16 → **0.12** · ScheduleFree 0.18 → 0.18 J/m² (기본 → +L-BFGS) | 그림 3(d) [인쇄] |
| Mo GSFE 최대값 (경로 중간 ≈ 0.46) | DFT ≈ 1.51 · MLIP (실선 셋) ≈ 1.77–1.80 · AdamW+L-BFGS (주황 점선) ≈ 1.67 J/m² | 그림 3(c) [판독] → MLIP 가 DFT 를 ≈ 17–19 % 과대 [카드 산술] |
| Mo 탄성 상대 오차 (레이더) | a ≈ 0 % (셋) · C₁₁ SF ≈ 0.5 · AdamW ≈ 2.6 · Adam ≈ 4.6 % · C₁₂ ≈ 5–7 % (셋) · C₄₄ SF · Adam ≈ 1 % · **AdamW ≈ 7.5 %** · B SF ≈ 3.2 · AdamW ≈ 4.6 · Adam ≈ 5.8 % · **ν SF ≈ 17 · AdamW ≈ 15 · Adam ≈ 14 %** | 그림 3(b) [판독 ± 2 %p · 방법 §5b · 색 = 그림 3(d) 범례로 짐작 (레이더에 범례 없음)] |
| MoS₂ 포논 점별 MAE (기본) | Γ 근처 ScheduleFree ≈ 0.12 · Adam ≈ 0.10 · AdamW ≈ 0.09 THz · 경로 중간 셋 ≈ 0.08–0.10 THz | 그림 4(c) 아래 [판독] |
| MoS₂ 포논 점별 MAE (+L-BFGS) | 셋 다 ≈ 0.08–0.095 THz · Γ 뾰족점 사라짐 | 그림 4(d) 아래 [판독] |
| MoS₂ Γ 광학 가지 | ScheduleFree 기본의 낮은 광학 가지 ≈ 10.5 THz ↔ DFT ≈ 11.2 THz (Γ) | 그림 4(c) 위 [판독] |
| 그래핀–물 MD 온도 | Adam-LBFGS 튐 최대 ≈ 1600 K · 나머지 셋 ≈ 300 K 띠 | 그림 5(a) [판독 · 20–100 ps 구간만 그려짐] |
| g_OO(r) 첫 봉우리 | 위치 ≈ 2.7 Å · 높이 SF-LBFGS · AdamW-LBFGS ≈ 5.0 · SF ≈ 3.0 · r = 10 Å 에서 ≈ 0.2 (1 로 안 감) | 그림 5(b) [판독] · 'Exp.' 는 2.75 Å 세로선 하나 (곡선 아님) |
| 산소 MSD 기울기 → D | AdamW-LBFGS **3.5e-6** · SF-LBFGS **2.7e-6** · SF **1.4e-6** (단위 없음) | 그림 5(c) [인쇄] · 100 ps 에서 MSD ≈ 16 · 7 · 4.5 Å² [판독] |
| H–O–H 결합각 분포 봉우리 | ≈ 102° (셋) · 'Exp.' 세로선 104.5° | 그림 5(d) [판독] |

- D 단위 [카드 산술]: AdamW-LBFGS 의 100 ps MSD ≈ 16 Å² [판독] 를 3 차원 MSD = 6Dt 로 넣으면 D ≈ 16/(6 × 100) = 0.027 Å²/ps = **2.7 × 10⁻⁶ cm²/s** (1 Å²/ps = 10⁻⁴ cm²/s) → 인쇄 3.5e-6 과 같은 자릿수라 **단위는 cm²/s 로 보인다** [추정]. 맞춤 창 · 차원 (그래핀 면 2D 인지 3D 인지) 은 적혀 있지 않다 [미확인].

---

## 4. ★ 절별 결과 (원문 절 순서)

| 절 | 무엇을 했나 | 결과 · 주장 (표지) | 카드 판정 |
|---|---|---|---|
| §1 서론 (p.2–3) | MLIP 학습 대다수가 관례로 vanilla Adam 을 쓴다 · 미세조정은 데이터 적고 비등방 · 예산 작아 옵티마이저가 중요하다 | "the overwhelming majority of MLIP training and fine-tuning studies continue to rely on vanilla Adam [46]" (p.2 · `txt_p3_vanilla_adam_default.png`) | 근거 ref [47 · 48] 두 편 (Anstine 2023 · Qi 2024) — 전수 조사 아님 [추정]. MACE 기본 옵티마이저가 정말 'vanilla' Adam 인지는 §10-15 |
| §2.1.1 파운데이션 (p.3–4) | MACE-MP-0 (+ 0b · 0b2 · 0b3 · MPA-0 · OMAT-0) · MACE-OFF-23 · multi-head replay (머리 둘: replay 머리 = 사전학습 일부 · 과제 머리 = 새 데이터) | "Throughout all experiments, we adopt the multi-head replay fine-tuning framework [67]" (p.4 · `txt_p5_multihead_replay.png`) | replay 비율 · 사전학습 부분집합 크기 · 머리 가중 [미확인]. MACE-OFF-24 는 안 시험 · "트렌드가 이어질 것" 은 기대 (p.4) |
| §2.1.2 학습 틀 (p.4) | 목적함수 식 (1) (에너지 제곱 + 힘 제곱 · w_E · w_F) · 전처리 갱신 식 (2) · '미세조정 = 국소 다듬기' 문단 | `eq_1.png` · `eq_2.png` · w_E · w_F 값 · 응력 항 사용 여부 [미확인] | "momentum and adaptive scaling … possess the necessary stochasticity to escape shallow local traps" (p.4) — 측정 없음 |
| §2.2 옵티마이저 (p.4–6) | SGD (P = I) · Adam (식 4–6) · AdamW (7) · RAdam (8) · LAMB (9) · Ranger (10) · ScheduleFree (11) · L-BFGS (12) | `eq_4_6_adam.png` … `eq_12_lbfgs.png` | ScheduleFree 설명 (식 11 · "global scale factor s_t inferred from gradient statistics") 은 원전 [62] 과 다르다 [추정 · §10-12] · 식 (9) LAMB 에 학습률 · weight decay 빠짐 |
| §2.2.3 L-BFGS (p.6) | 1 차 끝점에서 L-BFGS (부록 B · 알고리즘 1) · 고정 데이터 전용 | "L-BFGS is strictly recommended for refinement phases on fixed datasets" (p.6 · 정식본 새 문단) | ✅ 실무 경고로 쓸 만함 |
| §2.3 전처리 해석 (p.6–7) | 극소점 이차 전개 식 (13) · 오차 점화식 δ_{t+1} = (I − ηPH)δ_t 식 (14) · 유효 조건수 | `eq_13_14_local_spectral.png` · 부록 A | 측정 0 — 헤시안 · κ 를 하나도 계산하지 않음 (§10-1) |
| §3.1 1 차 비교 (p.7–9) | 3BPA (MACE-OFF-23) · Si (MACE-MPA-0) · 씨앗 3 · 학습률 ablation (SI 표 C1) · NequIP (SI 표 C2) · 그림 6 왼쪽 비용 | 3BPA 300 K 힘 AdamW 8.1 · SF 8.5 · Adam 13.4 · SGD 27.9 meV/Å [인쇄] | 3BPA ✅ · Si 차이 대부분 σ 안 · NequIP 은 정반대 (§10-2 · 4) |
| §3.2.1 다섯 계 L-BFGS (p.9) | Mo · MoS₂ · LFP · ZnO/GaN · 그래핀–물 · 표 3 | "Mo · MoS₂ … invariance of the error metrics" (p.9 · `txt_p10_mo_mos2_invariance.png`) | MoS₂ 는 불변 아님 (−13 · −28 %) (§10-5) |
| §3.2.2.1 Mo (p.9–10) | 격자 · C₁₁ · C₁₂ · C₄₄ · B · ν 상대 오차 레이더 · GSFE ⟨121⟩ | GSFE RMSE 0.12–0.18 J/m² [인쇄] · "refined models track … almost perfectly" | AdamW+L-BFGS 곡선은 최대값이 ≈ 0.1 J/m² 내려감 [판독] · 모든 MLIP 가 DFT 를 ≈ 18 % 과대 (§10-7) · ν 는 ScheduleFree 가 가장 나쁨 [판독] (§10-8) |
| §3.2.2.2 MoS₂ 포논 (p.10–11) | VASP PAW-PBE 500 eV · 14 Å 진공 · 힘 < 0.01 eV/Å 완화 · phonopy 6×6×1 · DFPT (10⁻⁸ eV) 대 MACE | "acoustic branches near the Γ-point exhibit spurious softening" · 오차 "on the order of 10⁻¹ THz" · L-BFGS 뒤 "well below 10⁻¹ THz" (p.11) | 그림의 L-BFGS 뒤 MAE ≈ 0.08–0.095 THz — 'well below' 는 과장 · Γ 의 눈에 띄는 차이는 광학 가지 쪽 (§10-10) |
| §3.2.2.3 그래핀–물 MD (p.11–12) | LAMMPS · 0.5 fs · 10 → 298 K 10 ps 가열 · NVT 298 K 90 ps · Nosé–Hoover · A800 (`txt_p13_md_setup.png`) | Adam-LBFGS 온도 폭주 → 구조 분석에서 뺌 · AdamW+L-BFGS 의 D 가 "physically realistic" | NVE 시험 없이 'conservative dynamics' · RDF 정규화 · D 단위 · 비교 기준값 없음 (§10-11) |
| §3.2.2.4 비용 (p.12–13) | 그림 6 Pareto | 균질 계 = "primarily horizontal" · 비등방 계 = L-BFGS 가 헤시안을 '정규화' | 오른쪽 그림에 기본 모델 점이 없음 · L-BFGS 시간 숫자 없음 (§10-14) |
| §4 결론 (p.13–14) | 실무 지침 셋: ① AdamW 기본 ② 튜닝 예산 적으면 ScheduleFree ③ 비등방 계에 L-BFGS 짧게 (`txt_p14_p15_guideline_lbfgs_negligible_cost.png`) | "Its decoupled weight decay mechanism prevents the erosion of soft modes" (p.13) | weight decay 와 연한 모드 보존을 잇는 측정 없음 [추정] · ③ 의 '비용 무시' 는 프리프린트와 반대 판정 |
| SI 부록 A (SI p.1–2) | 정리: c_min λ^−α ≤ p_i ≤ c_max λ^−α ⇒ (c_min/c_max) κ^(1−α) ≤ κ(PH) ≤ (c_max/c_min) κ^(1−α) (A.1–A.3) · Adam α ≈ 1 · RAdam 0 → 1 · LAMB · ScheduleFree α 그대로 · L-BFGS = Krylov 부분공간에서 α = 1 | `eq_A1_A3_si.png` | 가정 'P 가 대각이면서 H 와 교환' 은 H 가 매개변수 축에서 대각일 때만 · "v_t,i ≈ E[g²] ∝ λ_i²" 는 오차 δ 크기를 무시한 근사 (§10-1) |
| SI 부록 B (SI p.2–3) | L-BFGS: two-loop · 역추적 Armijo–Wolfe · Powell 감쇠 · 검증 힘 RMSE 조기 종료 · 최선 체크포인트 반환 (알고리즘 1) | `alg_1_si_lbfgs.png` | m · K · 인내 · 허용오차 값 없음. '최선 검증 체크포인트' 반환이면 검증 힘은 출발점보다 나빠질 수 없는데 표 3 Mo Adam 은 +1.2 % (시험 세트라 가능 · 검증 ≠ 시험인지 [미확인]) |
| SI 부록 C (SI p.2–5) | 학습률 5×10⁻³ · 10⁻³ · 5×10⁻⁴ (표 C1 · 3BPA 300 · 1200 K) · MoS₂ 200 구조 (그림 C1) · NequIP (표 C2) | AdamW 최선 또는 둘째 · "SGD degrades significantly when the learning rate increases" | SGD 는 학습률을 올릴수록 **좋아진다** (§10-9) · 그림 C1 은 RMSE · SGD 가 없는데 글은 둘 다 말함 · NequIP 반대 결과 |

---

## 5. 방법 ★ (본문 p.3–7 · p.10–12 · SI p.1–3)

### 5-1. 적힌 것

- **아키텍처**: MACE (ACE 체계적 몸 차수 + 등변 메시지 전달) [2] · 비교로 NequIP [3] (SI 표 C2).
- **파운데이션**: 3BPA → MACE-OFF-23 [66] · Si → MACE-MPA-0 [인쇄 · p.7]. 다섯 계 → MACE-MP-0 계열이라는 일반 서술뿐.
- **미세조정 틀**: multi-head replay [67] (Batatia 2025 arXiv:2510.25380) — 공유 MACE 몸통 + replay 머리 (사전학습 대표 부분집합) + 과제 머리 (p.4).
- **목적함수**: 식 (1) 에너지 · 힘 제곱 오차 (w_E · w_F) · 응력 항은 "conceptually identical" 이라고만 (p.4).
- **옵티마이저 7 종 + L-BFGS**: 갱신식은 식 (3)–(12) · 원전 [45 · 46 · 58 · 59 · 60 · 61 · 62 · 63].
- **3BPA 시험**: 300 K 로 학습 · 시험 = 300 K (분포 안) · 600 · 1200 K · dihedral 스캔 (분포 밖) [2].
- **Si 시험**: 적층 결함 (SFs) · 비정질 (a-Si) [73].
- **씨앗 3 개 평균 ± 표준편차** (§3.1 · 표 1 · 2 · C2).
- **L-BFGS 다듬기**: Adam · AdamW · ScheduleFree 끝점에서 20–40 걸음 · Armijo–Wolfe 역추적 · Powell 감쇠 · 검증 힘 RMSE 조기 종료 (SI 부록 B).
- **MoS₂ DFT**: VASP · PAW-PBE · 500 eV · 진공 14 Å · 힘 < 0.01 eV/Å · phonopy 6×6×1 · DFPT (에너지 수렴 10⁻⁸ eV) (p.10).
- **그래핀–물 MD**: LAMMPS · 0.5 fs · 구조 최적화 → 10 → 298 K 10 ps 가열 → NVT 298 K 90 ps (Nosé–Hoover) · A800 (p.12).
- **학습률 ablation**: 5×10⁻³ · 10⁻³ · 5×10⁻⁴ (SI 표 C1) — 표 C1 의 10⁻³ 행이 본문 표 1 과 거의 같다 → **본문 기본 학습률 = 10⁻³ 로 보인다** [추정 · 원문에 없음].

### 5-2. 표 C1 의 10⁻³ 행 ↔ 본문 표 1 (같은 설정이어야 할 두 표)

| 칸 | 표 1 (씨앗 3 평균) | 표 C1 (10⁻³) | 같음? |
|---|---|---|---|
| 300 K E · Adam | 0.4 (0.12) | 0.2 | ✗ |
| 300 K F · Adam | 13.4 (1.70) | 11.2 | ✗ (−2.2) |
| 1200 K E · LAMB | 0.8 (0.12) | 0.9 | ✗ |
| 1200 K F · Adam / AdamW / RAdam / LAMB / Ranger | 50.2 / 38.1 / 50.7 / 40.1 / 42.2 | 50.0 / 38.2 / 51.5 / 40.4 / 42.3 | 0.1–0.8 어긋남 |
| 나머지 (SGD · AdamW · RAdam · LAMB · Ranger · SF 300 K) | — | — | 같음 |

⇒ 표 C1 은 씨앗 하나 (표준편차 없음) 일 수 있다 [추정]. 그렇다면 Adam 300 K 의 큰 σ (1.70) 와 함께, **Adam 열은 씨앗에 따라 11.2–13.4 meV/Å 사이** 로 보는 것이 맞다.

### 5-3. 안 적힌 것 (본문 · SI 전수 · [미확인])

- 학습 데이터 크기 (3BPA · Si · Mo · MoS₂ (SI 에서 '200 = 약 20 %' → 전체 ≈ 1000 [카드 산술]) · LFP · ZnO/GaN · 그래핀–물) · 학습/검증/시험 나눔.
- epoch 수 · 배치 크기 · 학습률 스케줄 (ScheduleFree 를 뺀 여섯은 스케줄이 있었나?) · β₁ · β₂ · ε · weight decay λ_wd 값 · LAMB · Ranger 의 k · α · warmup.
- MACE 하이퍼파라미터 (r_max · 채널 · L_max) · EMA · SWA 사용 여부 · w_E / w_F.
- multi-head replay 의 사전학습 부분집합 크기와 비율 · replay 머리의 손실 가중.
- 다섯 계의 DFT 설정 (MoS₂ 빼고) · 출발 체크포인트.
- L-BFGS 기억 m · 최대 걸음 K · 인내 · 허용오차 · 계마다 실제 걸음 수.
- 그래핀–물 원자 수 · 물 분자 수 · 셀 · 그래핀 고정 여부 · MSD 맞춤 창.
- Mo 레이더의 DFT 기준값 · GSFE DFT 설정 (ref [74] 의 자료로 보이나 [미확인]).
- NequIP 이 사전학습 모델인지 처음부터인지 · 데이터 · 학습률.

---

## 5a. Figure set ★ (크롭 42 장 = `litdb/figures/liu2026_beyond_adam_optimizer_finetuning_mace_lbfgs_refinement/`)

| Fig | 내용 | 우리 활용 |
|---|---|---|
| Fig. 1 (`fig_1.png` · p.3) | 연구 흐름 그림 (모델 → 최적화 → 검증) · SGD 지그재그 · AdamW/ScheduleFree 매끈 · L-BFGS 확대. **개념도 — 데이터 아님** (검증 칸의 '탄성률 막대' 도 그림일 뿐) | 발표용 개념도로만 · 숫자 인용 금지 |
| Fig. 2 (`fig_2.png` · p.8) | 3BPA 힘 RMSE 의 Adam 대비 % (막대 위 숫자 인쇄) · 세로축 끊김 (0 아래 −50 · −100) | 표 1 을 % 로 다시 셈한 것 — 인용은 표 1 로 |
| Fig. 3 (`fig_3.png` · p.10) | Mo: (a) 결함 셀 (b) 탄성 상대 오차 레이더 (범례 없음 · 바깥 = 0 %) (c) GSFE ⟨121⟩ (d) GSFE RMSE (인쇄) | GSFE 과대 ≈ 18 % [판독] — 튜토리얼 카드의 '+12–14 % 과대' 와 같은 방향 (§7-1) |
| Fig. 4 (`fig_4.png` · p.11) | MoS₂ (a) 구조 (b) BZ Γ–M–K–Γ (c) 1 차 끝점 포논 + 점별 MAE (d) +L-BFGS | 포논 점별 MAE 를 경로 따라 그리는 보고 꼴 |
| Fig. 5 (`fig_5.png` · p.12) | 그래핀–물 NVT: (a) 온도 20–100 ps (b) g_OO (c) 산소 MSD + D 라벨 (d) H–O–H 각. **Adam 기본 · AdamW 기본 모델은 없음** (범례 넷: Adam-LBFGS · AdamW-LBFGS · ScheduleFree · ScheduleFree-LBFGS) | 'RMSE 낮아도 MD 터진다' 의 실례 |
| Fig. 6 (`fig_6.png` · p.13) | 비용: 왼쪽 3BPA epoch 당 시간 (s) 대 힘 RMSE · 오른쪽 다섯 계 epoch 당 시간 (min) — L-BFGS 다듬은 것만 | epoch 시간이 옵티마이저 따라 5 % 안 [판독] |
| Table 1–3 (`tab_1–3.png` · p.8–9) | §3-1 · 3-2 · 3-3 | 숫자는 PDF 텍스트로 옮김 |
| SI Table C1 (`tab_C1_si.png` · SI p.4) | 학습률 3 개 × 3BPA 300 · 1200 K | §5-2 · §10-9 |
| SI Figure C1 (`fig_C1_si.png` · SI p.5) | MoS₂ 200 구조: (a) 1 차 (범례 이름 빈칸 — 원문 그대로) (b) +L-BFGS (셋째 이름 빈칸) | 색은 그림 4 와 같다고 보면 빨강 Adam · 파랑 AdamW · 초록 ScheduleFree [추정] |
| SI Table C2 (`tab_C2_si.png` · SI p.5) | NequIP 3BPA 300 K (씨앗 3) | §10-2 |
| 식 (`eq_1` · `eq_2` · `eq_4_6_adam` · `eq_7_adamw` · `eq_8_9_radam_lamb` · `eq_10_11_ranger_schedulefree` · `eq_12_lbfgs` · `eq_13_14_local_spectral` · `eq_A1_A3_si`) | 목적함수 · 갱신 · 옵티마이저별 P_t · 국소 스펙트럼 · 부록 A 정리 | 보고서 방법 절 |
| 알고리즘 (`alg_1_si_lbfgs.png` · SI p.3) | L-BFGS 다듬기 의사코드 | 재현 시 뼈대 |
| 근거 문단 20 장 (`txt_*`) | 카드가 인용한 문장 (figures.json 에 한 줄 뜻) | — |

## 5b. 그림 판독 표 (마무리 전 그림에서 다시 읽음)

| 값 | 판독 | 방법 · 다시 읽은 결과 |
|---|---|---|
| GSFE 최대 (그림 3c) | DFT ≈ 1.51 · MLIP 실선 ≈ 1.77–1.80 · AdamW+L-BFGS ≈ 1.67 J/m² | 220 dpi 렌더 · 격자선 1.5 · 1.0 기준 비례 · 두 번 읽어 ± 0.02 안 |
| 레이더 (그림 3b) | §3-5 표 | 220 dpi 렌더에서 중심 (1058, 288 px) · 바깥 원 반지름 210 px · 고리 간격 52.5 px/5 % 로 꼭짓점 반지름을 재서 오차 % = (210 − r)/10.5 로 환산 · 고리 숫자 글자 위치가 고리 선과 조금 어긋나 ± 2 %p 로 표기 |
| 포논 MAE (그림 4c · d · C1) | §3-5 · §10-9 | 세로축 0.05–0.15 THz 선형 · 0.10 점선 기준 |
| Γ 광학 가지 (그림 4c) | SF ≈ 10.5 · DFT ≈ 11.2 THz | 주 눈금 2 THz 간격 · 두 번 읽음 |
| 온도 최대 (그림 5a) | ≈ 1600 K | 축 1600 눈금과 맞닿음 |
| g_OO 봉우리 (그림 5b) | 높이 ≈ 5.0 (SF-LBFGS · AdamW-LBFGS) · ≈ 3.0 (SF) · 10 Å 끝 ≈ 0.2 | 눈금 0 · 2 · 4 |
| MSD 100 ps (그림 5c) | ≈ 16 · 7 · 4.5 Å² | 눈금 0 · 10 |
| 결합각 봉우리 (그림 5d) | ≈ 102° | 눈금 80–140 (20° 간격) · 'Exp.' 선 104.5° 보다 왼쪽 |
| 그림 6 x 좌표 | §3-4 | 선형 (왼쪽) · 로그 (오른쪽) 눈금 비례 |
| 그림 C1 MAE | (a) Γ 빨강 · 초록 ≈ 0.14 · 파랑 ≈ 0.09 · 중간 초록 ≈ 0.07 · 빨강 ≈ 0.09 / (b) 빨강 ≈ 0.08–0.09 (가장 낮음) · 파랑 ≈ 0.085–0.095 · 초록 ≈ 0.09–0.10 THz | 200 dpi 렌더 · 두 번 읽음 |

---

## 6. Post-processing ★ — 관측과 해석의 경계

- **'곡률 조건 · 스펙트럼 필터' 는 해석이지 관측이 아니다**: 논문 어디에도 헤시안 고유값 · 조건수 · 유효 α 를 계산한 숫자가 없다. 관측은 RMSE 와 물성뿐이고, "AdamW and ScheduleFree achieve superior curvature conditioning" (초록) 은 RMSE 순위를 전처리 언어로 다시 말한 것이다.
- **포논 Γ '음향 합 규칙 위반' 해석**: 그림 4(c) 의 Γ 근처 MAE 뾰족점은 ScheduleFree ≈ 0.12 THz [판독] 이고, 위 그림에서 눈에 띄는 Γ 차이는 10–12 THz 광학 가지 (SF 낮은 광학 가지 ≈ 10.5 ↔ DFT ≈ 11.2 THz [판독]) 이다. 음향 가지가 0 아래로 내려간 것 (허수 진동수) 은 이 크기에서 눈으로 구분이 어렵다. 그래서 "음향 가지 연화 → 음향 합 규칙 위반" 은 원문 해석으로만 적는다.
- **MD 'conservative dynamics' (p.12)**: NVT (Nosé–Hoover) 만 돌렸고 NVE 에너지 표류는 재지 않았다. 온도 폭주는 '보존성 위반' 의 정황일 뿐 측정이 아니다.
- **D 와 '실험' 비교**: 'Exp.' 는 RDF 봉우리 위치 (2.75 Å [81]) 와 결합각 (104.5° [82]) 의 세로선 둘이고, D 에는 비교 기준 숫자가 없다 ("expected dynamics of the confined phase [83]" 라고만). [83] 은 산화 그래핀 사이에 갇힌 물이고 이 논문의 계 (그래핀 위 물) 와 같은지 [미확인].
- **g_OO 정규화**: r = 10 Å 에서 ≈ 0.2 로 내려가 1 로 가지 않는다 [판독] → 계면 계에서 전체 셀 부피로 나눈 정규화로 보인다 [추정]. 그렇다면 봉우리 높이 (≈ 5) 를 벌크 물 g(r) 과 견줄 수 없다.

---

## 7. 우리 대비

### 7-1. 우리 DFT · MLIP 대비 → `our_dft_baseline.md` (도구 계보만 · 물성 4축 행 없음 · 표 = `comparison_vs_ours.md` §J-0 약칭 [Liu26BA] · **§J-122**)

- **우리 계산기**: UMA-s-1p1 (omat · fairchem · 고정 체크포인트) — `our_dft_baseline.md` p.5 라벨 · `comparison_vs_ours.md` §J-0b. 이 논문은 **MACE · NequIP 만** 다룬다. UMA 미세조정은 이 논문으로 근거를 댈 수 없다 (같은 저자 튜토리얼 카드 [Liu26FT] 의 '아키텍처 하드락' 판정과 같음).
- **옵티마이저 순위가 아키텍처에 달렸다는 증거가 이 논문 안에 있다**: SI 표 C2 (NequIP) — Adam 9.40 · AdamW 9.23 · ScheduleFree 31.20 · RAdam 23.95 · LAMB 30.20 · Ranger 52.27 · SGD 236.39 meV/Å [인쇄]. MACE 3BPA (표 1) 에서 2 위였던 ScheduleFree 가 NequIP 에서는 Adam 의 3.3 배 [카드 산술]. ⇒ **우리가 UMA 를 미세조정한다면 옵티마이저 순위는 우리가 다시 재야 한다** — 이 논문의 'AdamW 기본' 을 UMA 에 옮겨 쓰지 않는다.
- **물성 재검증 목록 (옮길 수 있음)**: 탄성 상수 · GSFE · 포논 (Γ 근처 · 점별 MAE) · MD 온도 안정 · RDF · MSD — "RMSE 가 낮아도 MD 가 터진다" 의 실례 (그래핀–물 Adam+L-BFGS 힘 10.2 meV/Å · 온도 ≈ 1600 K 튐 [인쇄 · 판독]). 우리 argyrodite MLIP-MD 쪽 점검 목록 (§J-2 · §J-118 정밀도 예산) 에 'NVT 온도 띠 이탈' 한 줄을 더할 근거.
- **GSFE 과대 (튜토리얼 카드와 교차)**: 이 논문 그림 3(c) 의 MLIP GSFE 최대 ≈ 1.77–1.80 대 DFT ≈ 1.51 J/m² (≈ 18 % 과대 [판독 · 카드 산술]) 는 [Liu26FT] 카드가 그 논문 그림 7 에서 읽은 "FT 는 +12–14 % 과대" 와 같은 방향이다 (같은 저자 · 같은 Mo 체계로 보임 [추정]). ⇒ "미세조정이 연화를 되돌린다" 가 아니라 "지나쳐 되돌린다" 는 [Liu26FT] 의 판정이 이 논문에서도 이어진다.
- **LFP 힘 RMSE 65–67 meV/Å**: 배터리 양극이지만 우리 계 (argyrodite · NCM) 아님 · DFT 설정 [미확인] → 소환값 · 비교 금지.
- **우리 '힘 RMSE' 숫자와 견주지 않는다**: 계 · DFT · 시험 세트가 다 다르다 (§J-0b 의 우리 값은 위치만).

### 7-2. 우리 DEM · MPM 대비 → `our_dem_baseline.md` (분류 결과 = 해당 없음)

- 입자 · 접촉 · 압착 · 탈압 · 기공 · 응력–변형 내용 0. Mo 탄성 상수 · GSFE 는 원자 단위 결정 물성이고 DEM 영률 (우리 E_eff 1.35 GPa · 18 배 연화) · MPM (E 1.53 · σ_y 0.30 · ν 0.49) 과 같은 자리가 아니다. `comparison_vs_ours_DEM.md` · `INDEX_DEM.md` 행 없음.

---

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나

| 계획의 자리 | 이 논문이 주는 것 | 못 주는 것 |
|---|---|---|
| 단계 0–7 · 후보 D0 · A′-0 · A · A′ · B · C · C′ · M0 · U0–U6 · R1–R7 (DEM/MPM 가압 · 탈압 계획) | 없음 | 전부 — 입자 계산 내용 0 |
| 흐름 밖: MLIP 미세조정 계획 (argyrodite Cl 라벨 · 도핑 계열) | ① 옵티마이저는 '기본값' 이 아니라 설계 변수 — 같은 데이터에서 3BPA 힘 RMSE 가 8.1–27.9 meV/Å 로 갈린다 [인쇄] ② 씨앗 3 개 · 표준편차 보고 ③ 학습률 3 점 ablation (SI 표 C1) ④ 물성 재검증 (포논 · GSFE · MD) ⑤ L-BFGS 다듬기는 고정 데이터 끝단에서만 | UMA 에서의 순위 · 하이퍼파라미터 실물 (OneDrive · [미확인]) · 화학 OOD (새 원소) 일반화 — 이 논문의 OOD 는 같은 분자의 고온 · 같은 원소의 결함 구조뿐 |
| 흐름 밖: MLIP-MD 점검 규약 | NVT 온도 띠 이탈 = 모델 거칠기의 신호 (그림 5a) · 결합각 · RDF 봉우리 위치 점검 | NVE 표류 측정 · RDF 정규화 규약 · D 맞춤 창 (이 논문에 없음 → [Yoo26JET] §J-118 정밀도 예산 쪽이 더 엄밀) |

---

## 9. 적용 인사이트 (행동)

1. **우리 MLIP 미세조정 파일럿 설계에 '옵티마이저 축' 을 따로 둔다** — Adam · AdamW · (가능하면) ScheduleFree × 씨앗 3 × 학습률 3. 이 논문 SI 표 C2 가 보이듯 순위는 아키텍처마다 다르니, UMA 에서 직접 잰다. (fairchem 기본 옵티마이저가 무엇인지는 이 카드 밖 [미확인] — 파일럿 첫 확인 항목.)
2. **RMSE 다음에 MD 온도 띠를 본다** — NVT 300 K 에서 순간 온도가 띠를 벗어나 튀면 (그림 5a 의 ≈ 1600 K) 그 모델은 RMSE 와 무관하게 버린다. 이 논문이 그 근거 실례.
3. **L-BFGS 다듬기를 쓰려면 고정 데이터 · 검증 세트로 조기 종료** (SI 알고리즘 1) — 능동 학습 루프 중에는 쓰지 않는다 (p.6).
4. **이 논문의 'AdamW 가 기본' 을 보고서에 인용할 때는 '3BPA · MACE-OFF-23 에서' 를 붙인다** — Si 에서는 σ 안 · NequIP 에서는 Adam 과 같음 (9.23 ± 0.49 대 9.40 ± 0.31).
5. **GitHub 'Optimizers' 는 OneDrive 링크뿐** — 설정 실물이 필요하면 1저자가 OneDrive 를 직접 받아 주거나 저자에게 문의해야 한다 (§13).

---

## 10. 주의 / 한계 · 원문 비판 (over-claim 방지 · 원문 문제 18 건)

1. **'곡률 조건' 을 재지 않았다** — 초록 · §3 · §4 의 "superior curvature conditioning" · "spectral flattening quantified in appendix A" (p.8) 는 측정이 아니다. 부록 A 는 이상화 정리이고, 'P 가 대각이면서 H 와 교환 (P = Q diag(p) Qᵀ)' 은 Q 가 (부호 붙은) 치환일 때만 대각이다 — 일반 헤시안에서는 성립하지 않는 가정이다 [카드 판정]. 또 "v_t,i ≈ E[g_t,i²] ∝ λ_i²" 는 g ≈ Hδ 에서 δ 크기 (극소점에 가까울수록 0) 를 빼고 쓴 근사라 α ≈ 1 결론은 정성적이다.
2. **NequIP 결과가 본문과 반대** — 본문: "the relative ranking of optimizers remains identical, confirming that the observed benefits of AdamW and ScheduleFree are robust across different pre-trained models" (p.8–9). SI 표 C2: ScheduleFree 31.20 (1.55) 대 Adam 9.40 (0.31) meV/Å (3.3 배 나쁨) · RAdam · LAMB · Ranger 도 Adam 보다 2.5–5.6 배 나쁨 · AdamW 는 Adam 과 σ 안 [인쇄 · 카드 산술]. 또 표 C2 캡션 "best two results … in bold" 인데 굵은 칸은 AdamW 하나 (Adam 0.97 E 가 더 낮은데 안 굵음). SI p.4 "Our experiments on NequIP confirm that they do" 도 같은 문제. 'different pre-trained models' 라 했으나 NequIP 이 사전학습 모델인지 [미확인].
3. **'5%–15%'** (p.7 · `txt_p8_adam_not_top_5_15pct.png`) ↔ 그림 2 의 3BPA AdamW · ScheduleFree · LAMB 17.1–39.6 % [인쇄]. Si 에서는 −22.6 ~ +5.3 % [카드 산술]. 어느 계에도 '5–15 %' 가 맞지 않는다.
4. **Si 문장** "AdamW, ScheduleFree, LAMB, and RAdam all outperform Adam, while SGD lags far behind" (p.8) ↔ 표 2: SFs 힘 ScheduleFree 34.7 > Adam 31.8 (나쁨) · SGD 31.7 < Adam 31.8 (나음) · a-Si 힘 AdamW 66.2 · RAdam 66.3 > Adam 66.1 · SFs 에너지 AdamW 2.3 > Adam 2.1. 차이 대부분이 씨앗 σ (2.27 · 3.61) 안. 표 2 캡션 "The best results are in bold" 인데 칸마다 둘씩 굵음.
5. **"Mo · MoS₂ invariance"** (p.9) ↔ 표 3 MoS₂ Adam 3.1 → 2.7 (−12.9 %) · ScheduleFree 3.9 → 2.8 (−28.2 %) [카드 산술] — 다섯 계 중 상대 감소가 가장 크다. §3.2.2.4 "Mo and MoS₂ … primarily horizontal" (p.13) 도 같은 문제.
6. **표 3 굵은 글씨** — 그래핀–물 Adam 12.2 → 10.2 (−16 %) 만 굵지 않음 (캡션 규칙대로면 굵어야 함). LFP 의 0.1–0.3 meV/Å (0.2–0.4 %) 감소는 굵음 — 씨앗 σ 없이 '줄였다' 고 표시.
7. **GSFE "almost perfectly · at most a few hundredths of J m²"** (p.10) — 그림 3(d) AdamW 0.16 → 0.12 J/m² (−25 %) [인쇄] · 그림 3(c) 주황 점선 최대 ≈ 1.67 대 실선 ≈ 1.77 [판독]. 0.04 를 '수백분의 몇' 이라 하면 글자로는 맞으나 'almost perfectly' 는 그림과 다르다. 그리고 **모든 MLIP 가 DFT 최대값을 ≈ 17–19 % 넘는다** [판독 · 카드 산술] — "closely follow the DFT curve" 는 과장. 단위 'J m²' 오기.
8. **레이더 ν** — 본문 "ScheduleFree slightly closer to the DFT reference for Poisson ratio and bulk modulus than Adam and AdamW" (p.9). 그림 3(b) 에서 체적탄성률 B 는 맞으나 (SF ≈ 3.2 % · AdamW ≈ 4.6 · Adam ≈ 5.8 [판독]) **ν 는 초록 (ScheduleFree) 꼭짓점이 가장 안쪽 = 오차가 가장 큼** (≈ 17 % 대 14–15 % [판독 ± 2 %p]). 레이더에 범례가 없어 색은 그림 3(d) 로 짐작 — 색이 다르게 매겨졌다면 이 항목은 거둔다. 또 AdamW 의 C₄₄ ≈ 7.5 % 는 둘 (≈ 1 %) 과 크게 다른데 본문은 "very similar values" 라 했다.
9. **SI 부록 C 문장 둘이 자기 표 · 그림과 반대** — ① "SGD … degrades significantly when the learning rate increases" (SI p.2–3) ↔ 표 C1 SGD 300 K 힘 36.1 → 27.9 → 20.5 · 1200 K 힘 57.1 → 52.5 → 47.7 (학습률 5×10⁻⁴ → 10⁻³ → 5×10⁻³) = **학습률을 올릴수록 좋아진다**. ② MoS₂ 200 구조 (그림 C1): "AdamW achieves the lowest force RMSE, followed by Adam, with SGD lagging significantly behind" ↔ 이 실험은 **Adam · AdamW · ScheduleFree 셋만** 돌렸고 (SI p.4 문장 스스로) 그림 C1 은 힘 RMSE 가 아니라 포논이다. 그림 C1(b) +L-BFGS 에서 가장 낮은 MAE 는 빨강 (Adam+L-BFGS · ≈ 0.08–0.09 THz [판독]) 이다. 또 그림 C1 (a) 범례 이름 셋 · (b) 셋째 이름이 빈칸.
10. **MoS₂ 포논** — "mean absolute errors well below 10⁻¹ THz" (p.11) ↔ 그림 4(d) ≈ 0.08–0.095 THz [판독] ('아래' 이나 'well below' 는 아님). 1 차 끝점에서도 경로 대부분 ≈ 0.08–0.10 THz 라 L-BFGS 가 줄인 것은 Γ 뾰족점뿐. "음향 가지 연화" 의 근거가 그림에서 분명하지 않다 (§6).
11. **그래핀–물 MD** — ① 'conservative dynamics' (p.12) 인데 NVE 시험 없음 ② 그림 5 에 Adam 기본 · AdamW 기본이 없다 ("Adam-based models, even with L-BFGS" 라 했으나 Adam 기본 궤적은 안 보임 · AdamW 기본도 안 보임) ③ 표 3 에서 Adam+L-BFGS 힘 10.2 meV/Å 는 ScheduleFree 기본 11.5 보다 낮은데 MD 는 터진다 — 논문은 이것을 'RMSE 가 모자란 지표' 로 해석하지만, 씨앗 · 궤적 하나라 재현성 [미확인] ④ D 단위 없음 · 비교 숫자 없음 · MSD 곡선이 곧지 않음 (SF-LBFGS ≈ 60 ps 꺾임 [판독]) · MSD 가 0 ps 부터 그려져 10 ps 가열 구간을 포함하는 것으로 보임 [추정] ⑤ g_OO 첫 봉우리 ≈ 5 [판독] 로 '벌크 물 구조를 정확히 재현' 이라 했으나 정규화가 벌크와 다름 (§6) ⑥ 결합각 봉우리 ≈ 102° [판독] ↔ "converge to the canonical value of 104.5°" ⑦ 본문 298 K · 10 + 90 ps ↔ 캡션 300 K · 100 ps · 그림 5a 는 20–100 ps.
12. **ScheduleFree 설명** — 식 (11) "retains the AdamW diagonal preconditioner but introduces a global scale factor s_t inferred from gradient statistics" (p.6 · `txt_p7_schedulefree_description.png`). 원전 [62] (Defazio 2024 'The road less scheduled') 의 방법은 학습률 스케줄 대신 반복점 평균 · 보간을 쓰는 것으로 알려져 있어 [추정 · 원전 카드 없음], 이 설명은 원전과 다를 수 있다. 부록 A 의 "ScheduleFree introduces a slowly varying scalar multiplier" 도 같은 설명 위에 서 있다 → **ScheduleFree 의 전처리 해석은 원전 대조 전까지 인용 보류**.
13. **그림 6 왼쪽 x 좌표** — 같은 옵티마이저의 300 K 원 · 1200 K 네모가 epoch 시간 0.04–0.24 s 어긋남 [판독] (학습은 하나여야 함). 별도 학습이었다면 '300 K 로 학습' 과 맞지 않는다.
14. **L-BFGS 비용** — 그림 6 오른쪽에 기본 모델 점이 없어 "trajectory … primarily horizontal" 를 확인할 수 없고, L-BFGS 단계 시간 숫자가 없다. 그런데도 결론은 "negligible computational cost" (p.14) — 프리프린트 결론은 같은 자료로 "computational cost limits their use to targeted applications" 였다 (§2-3).
15. **'Adam' 기준선이 정말 vanilla Adam 인가 [추정]** — 같은 저장소를 clone 한 [Liu26FT] 카드 (MACE v0.3.17 실측 · 2026-09-09) 에 따르면 MACE CLI 기본은 `--amsgrad` 켬 · `--weight_decay` 1e-6 · EMA 켬이고, multi-head 를 켜면 `--force_mh_ft_lr` 없이는 학습률이 1e-4 · ema_decay 0.99999 로 덮어써진다 ([Liu26FT] 카드 L170–223). 이 논문은 multi-head replay 를 썼다 (p.4) 고 하면서 학습률 ablation (5×10⁻³ · 10⁻³ · 5×10⁻⁴) 을 보고한다 — 덮어쓰기를 껐는지 · AMSGrad 를 껐는지 · Adam 에 결합 L2 가 들어갔는지 (그렇다면 'Adam 대 AdamW' 차이가 weight decay 결합 방식과 학습률 이력에 섞인다) 적혀 있지 않다. (이 카드는 MACE 코드를 다시 보지 않았다 — 위 사실은 [Liu26FT] 카드의 실측을 옮긴 것.)
16. **씨앗 · 오차 막대 부분 보고** — 표 3 · 그림 3–6 · 표 C1 에 σ 없음. LFP · ZnO/GaN 의 0.1 meV/Å 차이와 'L-BFGS 가 줄였다' 표시는 σ 없이 판단 불가.
17. **인용 오류 셋 [카드 판정 · 원문 참고문헌 목록 기준]** — Ranger [61] = "Tong, Liang, Jinbo 2022 Calibrating the adaptive learning rate to improve convergence of ADAM" (Ranger 원전이 아님 · Ranger 는 RAdam + Lookahead 결합 구현) · SGD [59] = "SGDR: stochastic gradient descent with warm restarts" (재시작 스케줄 논문) · 서론 "the optimizer controls how parameters move … [56, 46]" 의 [56] = Dozat 2016 Nadam (전처리 · 에너지 다양체 서술과 무관). 또 [52] 저자 표기가 깨짐 ("Hassan E and Shams M Y 2023 Hikal N A and Elmougy Samir").
18. **식 (9) LAMB** — Δθ_t = (||θ_t||/||u_t||) u_t 에 학습률 η · weight decay 항 · 신뢰비 함수 φ 가 빠졌고, "LAMB extends the AdamW update" 라면서 식에 weight decay 가 없다. 전처리 해석 (α 그대로) 에는 영향 없음.

---

## 11. 🗨️ Q&A 로그 (1저자가 물을 법한 것)

- **Q. 우리 UMA 를 미세조정할 때 AdamW 로 바꾸면 되나?** — 이 논문으로는 말할 수 없다. MACE · 3BPA 에서는 AdamW 가 Adam 보다 힘 RMSE 가 40 % 낮지만 (13.4 → 8.1 meV/Å), 같은 논문 SI 의 NequIP 에서는 둘이 같고 (9.40 대 9.23 · σ 안) ScheduleFree 는 3.3 배 나쁘다. 순위가 아키텍처를 따라 바뀌므로 UMA 에서 씨앗 3 개로 직접 재야 한다.
- **Q. L-BFGS 다듬기는 쓸 만한가?** — 비등방 계에서 포논 Γ 뾰족점 · GSFE (AdamW 0.16 → 0.12 J/m²) · 그래핀–물 힘 (Adam −16 %) 을 줄였다. 다만 단계 시간 숫자가 없고, 고정 데이터에서만 써야 하며 (p.6), Adam+L-BFGS 모델은 MD 가 여전히 터졌다 (그림 5a). '마지막 손질' 정도로 보고, 쓰면 시간을 따로 잰다.
- **Q. 'RMSE 가 낮아도 MD 가 터진다' 를 보고서에 인용할 수 있나?** — 정황으로는 된다 (표 3 그래핀–물 Adam+L-BFGS 10.2 meV/Å · 그림 5a ≈ 1600 K 튐). 다만 궤적 하나 · NVE 없음이라 "한 사례에서" 로 쓴다.
- **Q. 이 논문의 Mo GSFE 는 [Liu26FT] 튜토리얼의 GSFE 와 같은 것인가?** — 같은 저자 · 같은 저장소 · 같은 Mo · ⟨121⟩ 경로로 보이나 [추정] 두 논문이 서로를 자료 출처로 밝히지 않는다 (이 논문은 [74] Naghdi 2024 를 인용). 둘 다 MLIP 가 DFT GSFE 최대값을 넘는다 (이 논문 ≈ 18 % [판독] · 튜토리얼 +12–14 % [Liu26FT 판독]).
- **Q. GitHub 에 옵티마이저 설정이 있나?** — 없다. 'Optimizers' 는 OneDrive 링크 두 개 ('Codes' · 'Data') 만 적힌 파일이다. 받아 보려면 1저자가 OneDrive 를 직접 열어야 한다 (이 세션은 읽은 글 속 링크를 열지 않았다).
- **Q. 정식본과 프리프린트 중 어느 것을 인용하나?** — 정식본 (AI Sci. 2, 015004). 숫자는 같고, 정식본에 NequIP · MoS₂ 자료 적은 경우가 더 있다. 결론의 L-BFGS 비용 판정은 두 판이 반대이니 그 문장은 인용하지 않는다.
- **Q. DEM 에 쓸 것이 있나?** — 없다. 입자 · 접촉 · 압착 내용 0.

---

## 12. 인용 가능 문장 (deck/paper 용 — 표지 그대로)

- ✅ "MACE-OFF-23 미세조정 (3BPA · 300 K 학습) 에서 옵티마이저만 바꿔도 300 K 힘 RMSE 가 8.1 (AdamW) – 27.9 (SGD) meV/Å 로 갈렸다 (Adam 13.4 ± 1.70 · 씨앗 3 개) [Liu 2026 AI Sci. 2, 015004, Table 1]."
- ✅ "힘 RMSE 가 비슷한 미세조정 모델도 MD 에서 NVT 온도가 열욕 설정을 크게 벗어날 수 있다 (그래핀–물 · Adam+L-BFGS 10.2 meV/Å · 순간 온도 ≈ 1600 K [판독]) [Liu 2026, Table 3 · Fig. 5a]." — '한 사례' 단서와 함께.
- ✅ "L-BFGS 다듬기는 곡률 쌍이 유효하도록 고정된 데이터에서만 쓰라고 저자들이 권한다 [Liu 2026, §2.2.3]."
- ⛔ "AdamW 가 MLIP 미세조정의 최선 옵티마이저다" (아키텍처 · 계 없이) — Si 는 σ 안 · NequIP 은 Adam 과 같음.
- ⛔ "AdamW · ScheduleFree 가 곡률 조건을 개선한다" (측정으로) — 측정 없음.
- ⛔ "옵티마이저 순위는 NequIP 에서도 같다 [Liu 2026]" — 자기 표 C2 가 반대.
- ⛔ "L-BFGS 다듬기의 비용은 무시할 만하다" — 숫자 없음 · 프리프린트와 판정 반대.
- ⛔ "Adam 대비 5–15 % 개선" — 자기 그림 2 와 안 맞음.

---

## 13. [미확인] 목록 (본문 16 쪽 + SI 5 쪽 전수에 없음 · 또는 원문 밖)

- 학습 하이퍼파라미터 전부 (기본 학습률 · 배치 · epoch · 스케줄 · β · ε · λ_wd · EMA · SWA · w_E / w_F) · MACE 크기 · replay 비율.
- 각 계의 데이터 크기 · 나눔 · DFT 설정 (MoS₂ 제외) · 출발 체크포인트 (다섯 계 · NequIP).
- L-BFGS m · K · 인내 · 계마다 걸음 수 · 단계 시간.
- 그래핀–물 계 크기 · D 단위 · 맞춤 창 · 차원 · RDF 정규화.
- 표 3 · 그림 3–6 · 표 C1 의 씨앗 수.
- ScheduleFree 원전 [62] 의 실제 갱신식 (원전 카드 없음 · §10-12).
- MACE CLI 의 Adam 기본 설정 (AMSGrad · 결합 L2 · multi-head 학습률 덮어쓰기) 을 이 논문이 바꿨는지 (§10-15).
- GitHub 'Optimizers' 파일이 가리키는 OneDrive 'Codes' · 'Data' 의 내용 — **열지 않음** (1저자가 원하면 직접 받아 주거나, 이 세션에 그 주소를 직접 주면 읽기만 할 수 있다).

### 본문이 가리키나 SI 에 없는 것

- **없음.** 부록 A · B · C 와 표 C1 · C2 · 그림 C1 · 알고리즘 1 이 SI p.1–5 에 모두 있다. NequIP 은 300 K 한 조건만이고 (본문은 '3BPA benchmark 를 다시 했다' 고만 함), 누락이라기보다 범위가 좁은 것이다.

---

## 14. 참고문헌 — 우리가 더 볼 것 (litdb 에 없음 · `ls` · grep 확인 2026-12-21)

| 참고문헌 (원문 목록 그대로) | 왜 |
|---|---|
| [62] Defazio A, Yang X, Mehta H, Mishchenko K, Khaled A and Cutkosky A 2024 The road less scheduled *Advances in Neural Information Processing Systems* vol 37 pp 9974–10007 | ScheduleFree 의 실제 갱신식 — §10-12 설명 대조 |
| [67] Batatia I, Lin C, Hart J, Kasoar E, Elena A M, Norwood S W, Wolf T and Csanyi G 2025 Cross learning between electronic structure theories for unifying molecular, surface, and inorganic crystal foundation force fields (arXiv:2510.25380) | multi-head replay 원전 — 이 논문 모든 실험의 미세조정 틀 |
| [74] Naghdi A D et al 2024 Neural network interatomic potentials for open surface nano-mechanics applications *Acta Mater.* 277 120200 | Mo GSFE 자료 출처로 보임 [추정] — 튜토리얼 카드 GSFE 와 같은 자료인지 |
| [32] Deng B, Choi Y, Zhong P, Riebesell J, Anand S, Zhuohan Li, Jun K, Persson K A and Ceder G 2025 Systematic softening in universal machine learning interatomic potentials *npj Comput. Mater.* 11 1–9 | 파운데이션 MLIP 연화 (탄성 · 포논 과소) — 미세조정이 되돌리는 대상의 원전 |
| [41] Radova M, Stark W G, Allen C S, Maurer R J and Bartók A P 2025 Fine-tuning foundation models of materials interatomic potentials with frozen transfer learning *npj Comput. Mater.* 11 237 | 층 얼림 미세조정 — 옵티마이저 대신 매개변수 범위를 바꾸는 대안 |

---

## 15. 용어집 (이 카드를 자립시키기 위해 · 뜻은 원문 쓰임 그대로)

| 용어 | 뜻 |
|---|---|
| 파운데이션 MLIP · U-MLIP | 넓은 화학 공간에서 사전학습한 기계학습 원자간 퍼텐셜 (MACE-MP-0 · MACE-OFF 등) |
| 미세조정 (fine-tuning) | 사전학습 가중치에서 시작해 대상 계의 DFT 데이터로 더 학습 |
| multi-head replay | 몸통 하나에 머리 둘 — 한 머리는 사전학습 일부를 다시 보며 (replay) 잊음을 막고, 다른 머리는 새 데이터를 학습 |
| 전처리 P_t (preconditioner) | 기울기에 곱하는 행렬 — SGD 는 I · Adam 류는 대각 (√v̂ + ε)⁻¹ · L-BFGS 는 조밀한 역헤시안 근사 |
| 조건수 κ(H) | 헤시안의 최대/최소 고유값 비 — 클수록 기울기법이 느리다 |
| α (부록 A) | p_i ∝ λ_i^−α 일 때의 지수 — 0 = SGD · 1 = 뉴턴 · κ(PH) = κ(H)^(1−α) |
| AdamW | Adam 에서 weight decay 를 기울기에 넣지 않고 따로 빼는 판 (식 7) |
| RAdam | 초기 2 차 모멘트가 불안할 때 적응 정도를 줄이는 보정 r_t (식 8) |
| LAMB | 층마다 갱신 크기를 매개변수 노름에 맞추는 신뢰비 (식 9) |
| Ranger | RAdam + Lookahead (느린 가중치가 빠른 가중치를 k 걸음마다 따라감 · 식 10) |
| ScheduleFree | 학습률 스케줄 없이 쓰는 옵티마이저 (이 논문 설명 = 전역 배율 s_t · 식 11 · 원전 대조 필요) |
| L-BFGS | 최근 m 개 (s, y) 쌍으로 역헤시안을 근사하는 준뉴턴법 |
| Armijo–Wolfe · Powell 감쇠 | 걸음 길이 선택 조건 · 곡률 쌍이 yᵀs > 0 이 되게 고치는 법 |
| 3BPA | 약물 분자 하나의 MD 벤치마크 (300 K 학습 · 600 / 1200 K · dihedral 분포 밖 시험) |
| SFs · a-Si | Si 적층 결함 · 비정질 Si 시험 세트 |
| GSFE | 일반화 적층 결함 에너지 — 미끄럼 경로를 따른 에너지 (J/m²) |
| 점별 MAE (포논) | 고대칭 경로의 각 k 에서 가지들의 진동수 오차 평균 |

---

## 🔗 관련 카드

- [`liu2026_finetuning_umlip_tutorial`](liu2026_finetuning_umlip_tutorial.md) — 같은 저자 (Liu · Wang · Zhao) · 같은 저장소의 MACE 미세조정 튜토리얼 (이 논문 ref [37]). MACE CLI 기본값 · multi-head 학습률 덮어쓰기 실측 · Mo GSFE '+12–14 % 과대' 판독이 거기 있다 (§10-15 · §7-1).
- [`tompa2026_finetuning_mlip_foundation_strategies`](tompa2026_finetuning_mlip_foundation_strategies.md) — 파운데이션 MLIP 미세조정 전략 벤치마크 (옵티마이저가 아니라 전략 축).
- [`alghamdi2026_finetuning_strategies_li_diffusion_mace`](alghamdi2026_finetuning_strategies_li_diffusion_mace.md) — MACE 미세조정이 Li 확산을 실제로 고치나 (물성 재검증 축).
- [`zhang2026_minimum_abinitio_data_mlip_mace_finetune_nep_distill`](zhang2026_minimum_abinitio_data_mlip_mace_finetune_nep_distill.md) — MACE 미세조정 데이터 최소량.
- [`yoo2026_jet_mlips_radial_tabulation_kernel_fusion_equivariant_md`](yoo2026_jet_mlips_radial_tabulation_kernel_fusion_equivariant_md.md) — MLIP-MD 백엔드 점검 '정밀도 예산' (NVE 표류 · 반복 산포) — 이 논문에 없는 MD 보존성 점검의 본.

## 원문 대조 기록 (이 카드 작성 중 직접 확인한 것 · 2026-12-21)

- 표 1 · 2 · 3 · C1 · C2 의 모든 숫자를 PDF 텍스트에서 옮기고 크롭 그림과 눈으로 대조함.
- 그림 2 막대 숫자 24 개를 표 1 로 다시 셈 — LAMB 1200 K 만 0.1 %p 반올림 차.
- 정식본 · 프리프린트 문장 diff (참고문헌 번호 지움 · 비 0.93 이상 무시) 와 숫자 집합 대조 — 숫자는 표 C2 빼고 같음.
- GitHub `John2021-hub/mace-ft-tutorial/blob/main/Optimizers` 웹 열람 (읽기만) — 4 줄 파일 · OneDrive 링크 둘.
- 판독 값은 §5b 방법으로 두 번 읽음.
