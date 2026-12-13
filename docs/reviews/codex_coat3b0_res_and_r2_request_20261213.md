# Codex 독립 분리 리뷰 요청서 — `COAT3B0-RES-R2-1213` (부분 A: Stage 3B-0 v2.3 `3B0_HOLD` 결과 봉인 검증 / 부분 B: Stage 3B-0 r2 사전등록 개정 초안 v3.0 심사)

- **요청일**: 2026-12-13 · **요청 대상**: Codex 독립 반박 창 (로컬 클린 클론 반입 검증)
- **고정 범위 라벨**: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `"S 퇴역 · F 본선 = Stage 2C 결과를 본 뒤의 설계 결정"`
- **선행 코팅 승인 핀**: `CODEX_COAT3B-IMPL4-1211` (**양면 GO** · `docs/reviews/codex_review_coat3b_impl4_20261211.md`, stable patch-id c428adaa551b3490168781e92faf6a865a83220d)
- **심사 범위 (반드시 부분 A / 부분 B 분리 판정)**:
  - **부분 A (`R1`–`R3`)**: `docs/data/coating_stage3b0_20261213/` (Stage 3B-0 v2.3 7팔 `W_ad = 0` 기준선 회수 결과 영구 봉인 · 공식 판정 **`3B0_HOLD`**) 의 무결성·독립 재산출·표/문서 정합성 검증 (**봉인 확정 `GO` / `HOLD`**).
  - **부분 B (`R4`–`R7`)**: `docs/reviews/coating_stage3b0_r2_prereg_draft_20261213.md` (Stage 3B-0 r2 사전등록 개정 초안 `v3.0`, 방안 `R2-A`) 의 물리·수치·수식·사후 개정 규약·비용 산술 타당성 검증 (**시험 우선 r2 구현 착수 `GO` / `HOLD`**).
  - **비대상**: 신규 7원판 생산 본 실행 발사 및 원격 접속 (별도 1저자 승인 대상 · 생산 본 실행 0건 · 원격 접속 0건). 본 인계본(`practice_29`)에는 직전 독립 리뷰 `CODEX_W1G-TOOLS5-1213` (**Wave 1G 양면 GO**, `#141`, stable patch-id 3a3f56ce7bde85fa8e255933a1cf9f7c87cce623) 이 적층되어 있으며 Wave 1G 자산은 본 코팅 심사 범위 밖(무변경 확인만).

---

## 1. 심사 대상 파일 및 불변 잠금 자산

### 1-1. 부분 A — Stage 3B-0 v2.3 봉인 폴더 (`docs/data/coating_stage3b0_20261213/`, 커밋 `#128` 56abb73733c1ac5f16baaca2e265572616239fee)

- **원 회수 압축본**: `stage3b0_receipt_1213.tgz` (`12,526 B`, sha256 a0bf613035d6845524eeef2e418d25dda89812ab28564be934708c98fb531996) 은 외부 PC 아카이브(`[미확인 · 외부 아카이브]` 로 구분)이며, 그 내부 9개 원본 파일(`7× S3B0_*/arm_receipt.json`, `stage3b0_summary.json`, `env_host.json`) 전체를 바이트 무변경으로 리포에 동봉했다.
- 동봉 `SHA256SUMS.txt` 는 자기 제외 **10/10** (`9` 원본 + `README.md`) `sha256sum -c` 통과, `provenance` **22/22** (`pinned_7_sources` 7 + `code_hashes` 7 + `stage3b_code_hashes` 8) 가 리포 `HEAD` 와 일치.

### 1-2. 부분 B — Stage 3B-0 r2 사전등록 개정 초안 (`v3.0`)

- `docs/reviews/coating_stage3b0_r2_prereg_draft_20261213.md` (본 요청 커밋 `#142` 에서 신규 추가).

### 1-3. 불변 잠금 자산 (0바이트 무변경 확인 대상)

- 상류 7핀 소스, `scripts/coating_mpm_stage3a.py` (4a06dcd79bce0d3c9e1cf6478b5929fcf4e512a493df30660eb155001446e6e2), `scripts/coating_mpm_stage3b.py` (b31cb64b7c203875c8120d7838481b19e4878428aa1748cbe194aebffec44a31), `scripts/test_coating_mpm_stage3b.py` (d5420c356c7d8ba2b2ca12486859e7069b6ae4c6d32b31ca3b889e89c8b896e6), `docs/reviews/coating_stage3b_and_3a2_prereg_draft_20261210.md` (43fbf80ab94186aa9c76ae979e6153e4156df042d5776785837d897fd39b450c), 선행 봉인 트리 3종 (`coating_stage3a0_20261207/`, `coating_stage3a1_20261210/`, `coating_stage3a1_supp_20261210/`), Wave 1F/1G 잠금 자산, 공유 기록 3종 (`CLAUDE.md`, `docs/reviews/findings.json`, `docs/session_20260923_progress.md`).

---

## 2. 독립 검증 질문 (`R1`–`R7`)

### 부분 A — Stage 3B-0 v2.3 (`3B0_HOLD`) 봉인 검증

1. **`R1` (봉인 무결성 · provenance · 위생)**: `docs/data/coating_stage3b0_20261213/SHA256SUMS.txt` **10/10** 자기 제외 검증, `stage3b0_summary.json` `provenance` **22/22** 대조, 전 파일 CR/BOM/호스트 별칭/사설 경로 0건, 및 기존 봉인 트리·공유 기록 3종 무변경을 확인하라.
2. **`R2` (독립 순수 산술 + 평가기 판정 일치)**: `coating_mpm_stage3b.py` 를 쓰지 않은 순수 산술로 7개 `arm_receipt.json` 에서 `G3B0-L` (누적/단위 등록 잔차 `≤ 1e-12`, `sum_pos_subproj == 0`, `min_j_bn ≥ 0`, 원시 `min_am_jn_node ≥ 0`, 이탈 `0/49`), `G3B0-NEG` (`36c` `s202/s101` `7/7 SEPARATED`, `bar_θ_react_total = 0°`), `G3B0-C` (`dt36_pair`, `dt24_pair`, `18→24→36c` `GC-1`, `P_dwell = 0.0`, `C3-09` 창 완결) 를 독립 재산출하고, `evaluate_stage3b0_suite` + `verify_stage3b0_summary_consistency` 결과와 `stage3b0_summary.json` 의 **`3B0_HOLD`** 판정이 오차 0으로 일치함을 검증하라.
3. **`R3` (`README.md` 표·산술·규약 전수 대조)**: `docs/data/coating_stage3b0_20261213/README.md` §0–§3 의 7팔 표 전 셀, 단팔 합(`76,034.16 s` · 반올림 합 `76,034.2 s` · `2.74×`), `G3B0-C` 상대차/부호 반전 수치, 및 `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `3B0_HOLD` 영구 보존 표지 준수를 대조하라.

### 부분 B — Stage 3B-0 r2 사전등록 개정 초안 (`v3.0`, `R2-A`) 심사

4. **`R4` (기하 · 마디 `φ_b` · 단계별 걸음 수 · `TIME_STEP_FP_TOL` · `T_coh/dt_eff` · 비용 산술 전수 검산)**:
   - `y_blade0 = 0.5850`, `y_b,end = 0.4400`, `y_rel_end = 0.5200`, `v_b = V_B` 에서 `18/24/36c` (`g = 300/400/600`) 의 `φ_b == 0.000000` 및 `t = 0` AM/날 `1.5h` 헤일로 입자 `0` 개를 검증하라.
   - 5종 시간표(`DT36`, `DT36/2`, `DT24`, `DT24/2`, `DT36/3`) 의 `T_tot = 15.772039774`, 단계별 올림 걸음 수(`52,660 / 105,319 / 35,107 / 70,213 / 157,978`), 순차 가산 `sim_time += dt_ph` 최대 오차(`3.767653e-11` < `1e-9`), `3B-1 r2` 10팔의 `n_sub` 및 `T_coh/dt_eff ≥ 20.0`, 그리고 봉인 실측 최악 `ms/step` (`126.741 / 192.488 / 400.478`) 기반 벽시간 어림(`11.72 h`, `17.57 h`) 이 초안 표와 일치함을 검증하라.
5. **`R5` (`G3B0-R2-C` 사후 개정 규약 · 영하중 차단 · `S_pinched` 수식 · `I4-D01/D02` 정정 타당성)**:
   - `G3B0-R2-C` 가 `C3-09` 대비 사후 개정(`posthoc_amendment: true`, `G3B0-R2-C1`) 임을 정직하게 명시하고, **`P_dwell > 0`, `P_bar_W > 0`, `L_c_jn_total > 0`, `n_pinched_dwell_end ≥ 1`** 강제로 봉인 v2.3 (`P_dwell = [0,0,0]`) 같은 영하중 우회를 차단하는지 검토하라.
   - `S_pinched = {d : L_c_jn_per_disk[d] > 0.0}` 및 `U_el_pinched_release_start` / `Lambda_*_pinched_el` 정의에 모호성·0나눗셈·단일점 접촉 경계 오류가 없는지, 그리고 `I4-D01/D02` 정정이 `COAT3B-IMPL4-1211` 과 일치하는지 검토하라.
6. **`R6` (`12c` 소형 독립 교차 확인 — 선택적 단기 진단)**: 필요 시 초안 §1 의 `12c` `y_b,end = 0.440` 진단 주장(`P_dwell > 0`, `L_c_jn_total > 0`, `n_pinched_dwell_end ≥ 1`, `res ≤ 1e-12`, 또는 `y_rel_end = 0.520` `HOLD_FREE` 중 날 재접촉 여부 등)에 모순이나 차단 결함이 없는지 짧게 점검하고, `T_3B0R2_1..6` 시험 계획에 빠진 필수 회귀가 있는지 지적하라(신규 7원판 생산 본 런 금지).
7. **`R7` (잠금 무변경 · 기존 94회귀 비회귀 · 금지 사항 및 최종 분리 판정)**:
   - 잠긴 자산 0바이트 무변경 + 기존 코팅 회귀 **94/94 OK** (`-W default`, 경고 0건) 확인 후, **부분 A (Stage 3B-0 `3B0_HOLD` 봉인 확정)** 와 **부분 B (Stage 3B-0 r2 `v3.0` 시험 우선 구현 착수)** 를 각각 `GO` / `HOLD` 로 분리 판정하라.
   - 절대 금지: 실무 원본 리포 직접 수정 금지, 원격 접속 금지, 신규 7원판 생산 본 런 금지, `git push` 금지, `Rint σ` / `W_ad` 23런 ③ 판정 / 트랙 B 12-07 54런 결과 미열람.
   - 산출물: `CODEX_COAT3B0-RES-R2-1213_review.zip` (`REVIEW.md`, `VERDICT.json`, `patches/0001-*.patch`, `PATCH_IDS.txt`, `files/`, `SHA256SUMS.txt`) 을 저장소 밖 폴더에 저장하고 전체 절대 경로 · 크기 · SHA-256 · stable patch-id · 분리 판정 한 줄을 회신할 것.
