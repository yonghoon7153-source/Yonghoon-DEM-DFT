# [agy 반박 교차검증 요청] REQ03B-XCHK-1208 — 요청문_03 트랙 B 다시 셈 (횡 비) · 장부 · 정의 · §5 표 v2 · DFT 접점 둘 (2026-12-08)

- 요청 ID = `REQ03B-XCHK-1208` · 받는 쪽 = agy 반박 창.
- 리뷰 핀 = 이 요청서를 넣은 커밋 (가지 `claude/stoic-knuth-NObVQ-backup` · 번호는 1저자가 첫 프롬프트에 적음).  핀 뒤에 바뀐 파일은 보지 않는다.
- 편성 = 1저자 12-08: Codex 가 지금 열리지 않아 agy 반박 창에 **지금 보낼 수 있는 부분만** 먼저 보낸다 (G_GB · 압축 파단 = 재실행 뒤 따로).  옛 Codex 초안 = `docs/reviews/codex_req03_trackb_crosscheck_request_20261208.md` (Codex 가 열리면 숫자만 다시 보는 데 쓴다).
- ⚠ **독립성 한정**: 트랙 B 54 런과 원자료 묶음은 agy 실무가 만들었다 → 이 검토는 같은 앱의 다른 창이 보는 교차검증이다.  판정문 첫머리에 이 한정을 적어 달라.  원장에는 agy 표지로 적는다 (Codex verified 아님).
- HOLD = 보고 숫자나 주장 · 판정을 바꾸는 새 P1 만.  P2 · P3 = 알려진 한계.
- **열지 말 것** = 팔별 강도 · 에너지 값 (σ_init · σ_peak · G 열 · 요약 중앙값 · 쌍 비).  이 검토에 필요 없다.  꼭 필요하면 먼저 묻는다.
- **근거 문서** = 덧붙임 `docs/reviews/w_ad_req03_trackB_amendment_posthoc_20261208.md` (1저자 비준 12-08) · 상태 문서 `docs/reviews/w_ad_req03_status_20261208.md`.
- 이 결과는 기업 과제 요청자에게 나간다 (1저자 12-08 *"틀린거 없이 확실하게"*).

---

## 0. 이번에 닫는 것 / 닫지 않는 것

| 닫는 것 (이 요청) | 닫지 않는 것 |
|---|---|
| REQ3-02 횡 비 분모 다시 셈 (실행 창 · §2-1 Q1–Q3) | 54 런 결과 값 · 판정 (열지 않는다) |
| 덧붙임 §2 표 — 등록 ↔ 실행 차이를 빠짐없이 · 맞게 적었는지 (§2-3 Q7) | **G_GB · 압축 파단 (§2-2 Q4–Q5) — 원 출력을 남기는 재실행 뒤 따로 보낸다 (1저자 12-08)** |
| REQ3-03 판정 (장부 잔차가 항등식인지 · §2-3 Q6) | REQ3-01 (안 1 400 MPa · ≤ 300 MPa 다시 등록 뒤) · REQ3-04 (다시 셈이 끝날 때까지 open) |
| REQ3-06 고침 계획 (원 출력 보존 · §2-3 Q8) | 트랙 A DFT 값 (1 단계 12-09~10) · 요청자 꾸러미 · 원고 숫자 |
| REQ3-05 §5 표 v2 (값 그대로 · 표지 · 출처 · §3 Q9–Q10) | 방위차 θ 의존 (지금 계획으로 낼 수 없음 · 1저자 12-08 Q6) |
| DFT 접점 산술 둘 (§4 Q11–Q13) | W_ad 23 런 재확정 ③ 판정 지표 (열지 않는다) |

---

## 1. 볼 것 (핀에서)

- 리포: 덧붙임 · 상태 문서 · 등록 초안 r2 `docs/reviews/w_ad_req03_trackB_prereg_draft_20261206.md` · 러너 `scripts/req03_trackb_pellet_runner.py` (`adbeb7b8d` 첫 판 ↔ `d94c55861` 실행 판) · DFT 회신 `docs/collab/received/20261208_dft_req03_trackA_card/dft_to_dem_req03_trackA_card_status_20261208.txt` · §5 표 v1 / v2 (`docs/data/req03_sec5_fracture_properties_20261207/`) · 원장 REQ3-01–06 · RQ3B2-P201.
- 리포 밖 (1저자가 같이 보냄): agy ZIP AGY_REQ03B-TRACES-1208 (3 판 · 4,310,632 B · sha256 0d66f1cc509561d263e165d12f8be0ebbbb78b8a6aa7c0d263d9f218c9a065d7). 볼 것 = METADATA.json · 기하 캐시 넷 · 러너 사본. 런별 JSON 은 QC 칸만 (`sigma_lat_max_frac` · `lateral_control_unmet` · `P_fab_MPa` · `compression_basis` · `geom_seed` · `L0_um`).
- 정본 카드 = litdb 정본 가지 `claude/friendly-meitner-lldvar`.

---

## 2. 다시 셈

### 2-1. 횡/종 응력비 — 분모 = 침대 부피 (실행 창 · 보존 QC 칸)

- 러너: 분자 σ_xx · σ_yy = c_pvir ÷ LAMMPS 상자 부피 lx · ly · (Lz_bed + 6) (L412 · L723) · 분모 σ_zz = 판 힘 ÷ L0² (L716–718) · 창 = L750–757.
- 우리 환산: 비_bed = 보고 비 × (Lz_bed + 6) / Lz_bed. 배율 1.5599 · 1.5584 · 1.5593 (L12) · 1.2843 (L24).
- 우리 결과 (본 세션 둘이 따로 셈 · 같음): 최대 0.954 % → 1.489 % · 1 % 넘는 런 0/54 → 35/54 · 1 % 위 최소 1.099 % · 1 % 아래 최대 0.989 %.
- **Q1** 이 환산이 실행 창의 비를 침대 부피 기준으로 옮기는 상한이 맞는가 (처음 침대 높이 · 상대 오차 ≤ 첫 파단 변형). 같은 QC 칸으로 최대 · 35/54 를 다시 세어 달라.
- **Q2** 분모 V_bed = lx · ly · H_bed (H_bed = lz_bed_um + 윗판 변위) 가 비리얼 응력의 맞는 부피인가. 다른 후보 (게이지 높이 H_eff = Lz_bed − 1 µm · 고체 부피) 에서 결론 (35/54 > 1 %) 이 바뀌는가.
- **Q3** 등록 창 (E_eff 맞춤 창 전체) 값이 없을 때, 실행 창 + 침대 분모로 `lateral_control_unmet` 을 다시 매기는 것이 등록 §3-1 의 뜻과 맞는가. 아니면 그 칸을 N/A 로 둬야 하는가.

### 2-2. G_GB · 압축 파단 — 다시 셀 수 없다는 판정 (⛔ 이번 범위 밖 · 원 출력 보존 재실행 뒤 따로 보낸다 · 답하지 않아도 된다)

- **Q4** 보존된 것 (런별 JSON · 기하 캐시 · 러너 사본 · stdout) 으로 등록 G_GB (파단 순간 engpot 합) 와 100 걸음 압축 파단 수를 셀 길이 정말 없는가. 덧붙임 §4-2 · §4-3 의 N/A 를 반박해 달라.
- **Q5** 덧붙임 §4-5 의 "기록 줄만 바꾼 재실행 = 같은 궤적 [추정]" 이 LAMMPS (stable_30Sep2026_update1 · 바이너리 sha256 228499ff…) 에서 성립하는가. `compute bond/local` 에 engpot 를 더하고 bond dump 간격을 400 → 100 으로 줄여도 힘 · 적분이 바이트 같은가 (`run N every 20` 묶음과 dump 간격의 관계 포함). 대조 방법 (옛 54 JSON 과 기록에 안 걸리는 칸 · 같음 · 다름 수만) 이 충분한가.

### 2-3. 장부 · 정의

- **Q6** REQ3-03 — 러너 L839–845 의 장부 잔차가 G_out ≥ 0 이면 늘 0 인 항등식인가. 등록 §3-4 정의도 그런가. 다음 등록의 고침으로 결합 감쇠 소산을 따로 적분해 대조하는 것이 맞는가.
- **Q7** 덧붙임 §2 표 다섯 줄 (등록 행 · 실행 행 · 바뀐 커밋) 이 맞는가. 빠진 정의 바뀜이 있는가 (특히 `adbeb7b8d` ↔ `d94c55861` diff 와 §2-1 '정의 표 밖' 분류).
- **Q8** REQ3-06 고침 계획 (원 출력 남김 = opt-in 폴더 · 끄면 지금과 같은 JSON · 시험 먼저) 에 빠진 것이 있는가.

---

## 3. §5 표 v2 — `docs/data/req03_sec5_fracture_properties_20261207/Li6PS5Cl_AgC_fracture_properties_req03_sec5_v2.md`

- 우리 검사: 고친 칸 59 · v1 칸의 숫자가 v2 칸에서 빠진 곳 0 (CSV) · v1 MD 의 숫자 전부 v2 MD 에 남음.
- **Q9** 고친 칸이 정본 카드와 맞는가. 특히:
  - Song 2025 = 원판 CT + 혼합모드 보정 (Mode I 아님) · ν 0.37 = FE 에 넣은 값.
  - C3-01 = Perera 2024 학위논문의 미세 외팔보 아임계 피로 (ΔK_th · da/dN 만 없음).
  - [미확인 · agy 판독] = 입방 {110} · θ_GB · Σ · Σ1 극성 반전 · 음이온 정렬 · 면적 차.
  - Yu & Siegel = 정본 카드 없음 · Var 밀도 = ~10 µm 분말 한정 · Xie 정본 카드 = `xie2024_gb_surfaces_electronic_mechanical_solid_electrolytes`.
- **Q10** v2 §6 의 다섯 카드 값 (Ning 2023 · Perera 2024 · D'Amore 2022 · Jung 2026 · Papakyriakou 2021) 과 C3-01 에 새로 넣은 Perera 값이 카드와 맞는가.

---

## 4. DFT 접점 둘

- DFT 카드 (DFT 회신 12-08 §3 3)): UBER ΔE/A = W [1 − (1 + δ/l) e^(−δ/l)] · T_n,max^int = W/(e l) · K_n^int = W/l² · δ_c99 = 6.638 l.
- **Q11** δ_c99 (에너지 99 % 가 풀리는 벌림) 와 DEM 선형-취성 δ_c = T/K 는 다른 양인가. UBER 쌍을 넣으면 T/K = l/e = δ_c99 의 1/18.0 [우리 산술].
- **Q12** UBER 의 T_n,max^int 와 K_n^int 를 둘 다 선형-취성에 넣으면 일 = ½ T²/K = W/(2e²) ≈ 0.068 W 인가. 1저자 12-08 Q8 규칙 (DEM 입력 = W 하나 · K_n = 결정 탄성 · T = √(2 K_n W)) 이면 일 = W 가 정확히 지켜지는가.
- **Q13** 1저자 12-08 Q7 (K_n 기준 = 결정 탄성 · Song E 4.7 GPa = 검증 대조만 · DEM 펠릿 E_eff 와 약 2.7 배 차 = 모델 한계로 보고) 이 frame[4] 와 맞는가. 등록 §3-5 결과 전 예상 (아핀 Voigt 상한 = Song 의 2.0–3.3 배) 과 견주는 말이 과한가.

---

## 5. 받고 싶은 꼴

- 판정 (GO / 조건부 GO / HOLD · 범위) · 새 지적 P1 / P2 / P3 (번호 · 반례 · 재현 명령 · 기대값과 실제값) · 질문마다 답 (Q4 · Q5 는 빼도 된다).
- 다시 셈 · 산술을 우리 트리에서 재현할 스크립트 (QC 칸만 읽는 꼴).
- 값 열람 범위 기록 (무엇을 열었고 무엇을 안 열었나).
- 판정문 = docs/reviews 폴더의 파일 이름 agy_review_req03b_xchk_20261208.md (아직 없음) · 증거 = docs/reviews 폴더의 폴더 이름 agy_req03b_xchk_evidence_20261208 (아직 없음).
- ZIP = AGY_REQ03B-XCHK-1208_review.zip · REVIEW.md 첫 줄 = [AGY 독립 리뷰] REQ03B-XCHK-1208 — <판정> · 둘째 줄 = 요청: docs/reviews/agy_req03b_xchk_request_20261208.md · 셋째 줄 = 독립성 한정 (트랙 B 를 agy 실무가 만듦 · 같은 앱의 다른 창).
