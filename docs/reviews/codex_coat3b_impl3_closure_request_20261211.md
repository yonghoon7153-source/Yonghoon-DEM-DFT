# Codex 독립 좁은 종결 재확인 리뷰 요청서 `COAT3B-IMPL3-1211` — Stage 3B-0 차단 `IM-02·03·05` 및 `IM-10` 완전 종결 + Stage 3B-1 `IM-07` 수학적 규명·`IM07-Q1` 분리 보고

- **요청 ID**: `COAT3B-IMPL3-1211`
- **작성일**: 2026-12-11
- **리뷰 성격**: **좁은 종결 재확인 (`C1–C6`)** — 직전 Codex Ultra 독립 리뷰 **`COAT3B-IMPL2-1210`** (`6/11 CLOSED`: `IM-01·04·06·08·09·11`, `5 OPEN`: `IM-02·03·05·07` P1 + `IM-10` P2) 에 대한 1저자 전수 마감 지시를 **새 선형 커밋**으로만 반영했다(기존 인계 커밋 amend·rebase 0건).
  - **최우선 심사 대상 (Stage 3B-0 본 발사 준비)**: `IM-02`, `IM-03`, `IM-05`, `IM-10` 의 완전 폐쇄 및 비회귀(`IM-01·04·06·08·09·11`) 확인 → **Stage 3B-0 본 발사 준비 (`GO / HOLD`)** 판정.
  - **분리 심사 대상 (Stage 3B-1 구현 준비 · `IM-07` 한정)**: 1저자 비준 없는 등록식 변경 금지 원칙을 준수해 `v2.2` L168 원 등록식(`−Σ F_coh(k)·v(k+1) Δt`)을 주 보고로 복원하고 **`IM-07` 은 `OPEN (1저자 재비준 안건 IM07-Q1 대기 · 3B-0과 완전 분리)`** 로 정직하게 유지한다. 본 요청서 §2 의 `Δt / Δt/2 / Δt/4` 3수준 분해 수학과 대안 사다리꼴 식 근거의 정합성을 함께 확인해 달라.
- **독립성**: 실무 = AGY 실무 창 (`AGY_HANDOFF-1209_practice_17.zip`) · 반박 = Codex 독립 리뷰 창 (다른 모델 · 독립 환경).
- **바탕 핀**: `claude/sdcp-dem-manuscript-si-pqwtv8` afd05b6315a028ad68cbb7a9ecd34b26ff18227c 위에 `AGY_HANDOFF-1209_practice_17.zip` 전 패치(97개)를 적층한 끝 커밋.
- **불변 표지**: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · Stage 3A-0 `3A0_HOLD (NOT_MET)` · Stage 3A-1 11팔 `3A1_PASS` · Stage 3A-1 보강 `3A1_SUPP_HOLD` 무변경 보존 · `C3-11` 실물 `W_ad` 환산 `[미확인]` · 신규 7원판 생산 실행 0 건 · 원격 접속 0 건 · GitHub push 금지.

---

## 0. `practice_15` (`d15428ef1`) 이후 누적 변경 내역 (신규 선형 커밋 8건 · 잠금 파일·공유 기록 3종 0줄 무변경)

1. **`789a778ed`** — Codex Ultra 리뷰 **#20/20** `COAT3B-IMPL2-1210` 반입 (`CODEX_COAT3B-IMPL2-1210_review.zip`, sha256 2df6a84bb600e5d63d8b2e3adf92760064badf1910add4d0f185a22174dd5ef9, `stable patch-id` 482665d4d89903af5417326e240e0f2121b721d5 보존).
2. **`6cdde7454` · `fd843b77f` · `c511a8136` · `5d70bea1a`** (`practice_16` 구간): 1차 수정(시험 먼저 `fd843b77f` → 구현 `c511a8136`).
3. **`d3727c538`** — **시험 먼저 (2차 마감 지시 엄격 반례)** `scripts/test_coating_mpm_stage3b.py`: 동일 상 내 걸음↔시각 불일치, `null`/bool 원소, 7원판 전원 이탈 양성 대조, Codex `step_counterexample` (`1.89461e-12`), `--run-3b1` 선행 실패 시 기존 `3B1_PASS` 무효화, `squeue` 비정상 CPU 토큰 6종 및 빈 대기열, `bundle` 의 절단·허위 `PASS` 차단 + `bundle-partial` 분리, `IM-07` 원 등록식 복원, `IM-10` 원시 vs 정리 진단 및 `n_unobserved = 7` 추가(구현 전 **`FAIL`** 확인).
4. **`719fbd2b8`** — **엄격 마감 구현 (`v2.3.1` · `93/93 OK` · `-W default` 경고 `0`)**:
   - `docs/reviews/coating_stage3b_and_3a2_prereg_draft_20261210.md` (sha256 3c55c30495ccaf49cf6a95d4c348d7b14520866b222f948dac19796968f56cbb)
   - `scripts/coating_mpm_stage3b.py` (sha256 167c58b565deee76dc4dada45782a3b9121348860497c1bcf5799ce882ab6815)
   - `scripts/test_coating_mpm_stage3b.py` (sha256 e2e00695d5a6cdd3c4f77843c33b9ecead279779480358cce3527ec5ce133fc6)
   - `scripts/make_coating_stage3b0_block.py` · `docs/reviews/coating_stage3b0_run_20261210/{s3b0_run.sh, s3b0_block.txt (30,226 B, md5 00fe79aa4cee56cf92d7ab7cb9f17b28), README.md}`
5. 본 요청서 `COAT3B-IMPL3-1211` 및 30번째 UTC 인계 메모 커밋.

---

## 1. 잔여 5건 처분 대조표 및 재확인 항목 (`C1–C6`)

| 항목 | 등급 | 상태 | 핵심 수정 및 실무 직접 재현 결과 | Codex 재확인 (`C1–C6`) |
|---|---|---|---|---|
| **`IM-02`** | P1 (공통) | **CLOSED 목표** | `_verify_arm_spec_and_ledger` 가 `build_stage3b_phases(sp["dt_eff"])` 에서 걸음별 정확 재계산 시각 `t_expected(step)` 를 산출해 `exited_disks` (`exit_step/phase/time`, `com_v` 2성분 비-bool 유한 실수, 6종 에너지) 와 `per_disk_separation` (`SEPARATED` 의 `separation_step/phase/time/com_v/ke`, `DOMAIN_EXIT` 교차 일치, `null`/bool 차단) 전수 검증. `sep_receipt.py` 9/9 변이 전원 `3B0_HOLD`, 동일 상 내 시각 불일치·`null`·bool 6/6 변이 전원 `3B0_HOLD`, 부분 이탈 및 7원판 전원 이탈(`COMPLETE_ALL_EXITED`) 양성 대조 `3B0_PASS`. | **`C1`**: `sep_receipt.py` + `gate_recheck.py` 변이 + 동일 상 걸음↔시각 불일치·`null`·bool 거부 & 캐시 재사용 금지 확인 |
| **`IM-03`** | P1 (공통) | **CLOSED 목표** | ① `status=[]`, `cats=[{}]`, `arm=None`, 손상 JSON, 누락 팔, `--run-3b1` 선행 실패, 예외 경로 **전부** 예외 누출 0 및 `_atomic_write_json` 으로 기존 `PASS` 요약 파일을 사유 포함 `3B0_HOLD`/`3B1_HOLD` 로 원자 덮어쓰기.<br>② `max_registered_step_identity_rel_residual` (`max(|W_b^(k)|, E_scale)`) 및 `max_registered_cum_identity_rel_residual` (`max(|cum_W_b|, E_scale)`) 모두 저장·필수 검사(`0 ≤ r ≤ 1e-12`, 음수 `-1` 거부, `sum_pos_subproj == 0.0` 엄격 유지, 기존 절댓값 합 분모는 보조 진단으로 분리). Codex 산술 반례(`1e-4`, `0`, `6e-17`, 기존 `2.99985e-13`, 등록 누적 `5.99970e-13`, 등록 걸음 `1.89461e-12`) 차단 확인. | **`C2`**: 손상 입력 3종·손상 JSON·`--run-3b1` 선행 실패의 기존 `PASS` 무효화 덮어쓰기, 음수 잔차 `-1`, `step_counterexample` (`1.89461e-12`) 거부 확인 |
| **`IM-05`** | P1 (3B-0) | **CLOSED 목표** | ① `s3b0_run.sh` `do_check` 가 `squeue` 종료코드와 `NF == 2 && $2 ~ /^[0-9]+$/` 형식을 산술 집계 전에 검증해 `missing`, `NaN`, `-1`, `3.5`, 열 결손(`cpu-60`), 과잉 열(`cpu-60 5 extra`) 전부 `check`/`start` `rc = 2` (모의 `sbatch` 0회), 빈 출력(0건) 및 `53+7` 통과, `54+7` 차단.<br>② `do_bundle` 이 `PY_VENV` + `coating_mpm_stage3b.py` 를 필수화하고 압축 전·후 모두 7팔 `arm_id` + `evaluate_stage3b0_suite` 완결·요약 정합성(`G3B0-L == True` 및 `summary.verdict == recomputed.verdict`)을 검증해 절단 영수증(`steps_done = 1`) 및 허위 `PASS` 요약 번들을 `rc = 2` 로 거부(`bundle_class = "verified_complete"`). 부분/미검증 회수는 별도 `bundle-partial` (`stage3b0_partial_receipt.tgz`, `bundle_class = "partial_or_unverified"`) 로 명확히 분리. 18파일 코드 tar·10파일 정상 반환 tar 모두 중립 소유자(`0:0`)·장비 별칭 0·`SHA256SUMS.txt` 자기 제외. | **`C3`**: 가짜 Slurm 비정상 CPU 토큰 6종·빈 출력·`53+7`/`54+7`, `PY_VENV=""` 거부, 절단(`steps_done=1`)·허위 `PASS` `bundle` 거부(`rc=2`), 정상 7팔 `bundle` (`10`파일·중립 소유자·별칭 0) 및 `bundle-partial` 분리, `md5 00fe79aa4cee56cf92d7ab7cb9f17b28` 확인 |
| **`IM-10`** | P2 (공통) | **CLOSED 목표** | ① `_project_am_node_jn_with_raw_min` 에서 소거 제거 → `tail_step.py` `+1`/`−1e-15` 동시 주입 시 원시 최솟값 `−1e-15` 보존, `−0.0125` 검출 및 이탈 선격리 유지, 영수증에 비소거 원시 `min_am_jn_node == min_am_jn_node_raw` 와 정리 보조 진단 `min_am_jn_node_cleaned_diag ≥ 0` 분리 저장.<br>② `PINCH`/`DWELL` 조기 중단 시 가상 `HOLD_FREE` 분리 기록 0건, 명시적 `outcome_category = "UNOBSERVED"` · `n_unobserved = 7` · 모든 `separation_* = None` 기록. | **`C4`**: `tail_step.py` (`−1e-15`, `−0.0125`), `min_am_jn_node_raw` vs `min_am_jn_node_cleaned_diag`, 조기 `PINCH` 중단 시 `UNOBSERVED`/`n_unobserved=7`/`None` 확인 |
| **`IM-07`** | P1 (3B-1 한정) | **`OPEN` 유지 (1저자 `IM07-Q1` 재비준 대기 · 3B-0과 분리)** | 1저자 비준 없는 등록식 변경 금지 원칙을 준수해 `cum_w_coh_open` 주 보고값을 **`v2.2` L168 원 등록식(`−Σ F_coh(k)·v(k+1) Δt`)** 으로 복원(`im07_status = "OPEN_PENDING_FIRST_AUTHOR_RERATIFICATION_IM07_Q1"`). 동일 P2G 적용력 기반 `cum_w_coh_open_registered_v22` · `cum_w_coh_open_trap_proposed` · `cum_w_coh_open_mid_vel_diag` 3종을 독립 기록하며 두 점착력 제거 절제 경로 모두 `0.0` / `rel_err = 1.0` 검출. 아래 §2 에 3수준 수학적 원인 규명 제시. | **`C5`**: `opening2.py` 재현(`rep_err == reg_err`, 절제 2종 100%) 및 §2 의 3수준 분해·사다리꼴 대안 수렴 근거 검토 (3B-0 판정과 엄격 분리) |

- **`C6` (비회귀 · 잠금 보존 · 분리 판정)**: 잠긴 상류 7소스 + Stage 3A/2C/2B + 봉인 데이터 3트리(`3A0_HOLD`, `3A1_PASS`, `3A1_SUPP_HOLD`) + 과거 요청서 + 공유 기록 3종 무변경, 전체 **`93/93`** 코팅 회귀(`-W default` 경고 0), `T_3B1` 100걸음 바이트 일치, `normal2.py` 455조합 법선·양간극 충격 0, `holes2.py` 비회귀 확인 후 **Stage 3B-0 본 발사 준비 (`GO / HOLD`)** 와 **Stage 3B-1 구현 준비 (`IM-07 OPEN` 분리 표기)** 를 독립 판정하라.

---

## 2. `IM-07` 수학적 원인 규명 및 1저자 재비준 안건 `IM07-Q1` (3B-1 한정)

쌍선형 응집 법칙 `T(δ)` 에서 한 걸음의 정확 에너지 변화는 구간별 2차식이다:
`Δ(E_coh + D_coh)_k = 0.5·(T^k + T^{k+1}) A_p Δδ_k + O(Δδ_kink^2) = T^k A_p Δδ_k + 0.5·T'(δ) A_p (Δδ_k)^2 + O(Δδ_kink^2)`.
`v2.2` L168 좌끝점 식(`−Σ F_coh(k)·v(k+1) Δt`)은 탄성 적재 구간(`T' = +K_coh > 0`)의 양(+) `O(Δt)` 오차와 연화 구간(`T' = −K_soft < 0`)의 음(−) `O(Δt)` 오차가 반대 부호로 우연 상쇄되기 때문에, **두 구간 오차가 각각 `O(Δt)` 로 단조 감소함에도 합계 오차가 `Δt → Δt/2` 에서 비단조 증가한다**(`12c` `opening2.py` 동일 물리 행정 실측):

| 성분 / 적분식 (`ref = E_coh + D_coh` 대비 %) | `Δt` (`900` 걸음) | `Δt/2` (`1,800` 걸음) | `Δt/4` (`3,600` 걸음) | 수렴 거동 |
|---|---:|---:|---:|---|
| 탄성 적재 1차 오차 (`+0.5 K_coh Σ(Δδ)²`) | `+0.998546%` | `+0.611453%` | `+0.360217%` | 단조 `O(Δt)` 감소 |
| 연화·손상 1차 오차 (`−0.5 K_soft Σ(Δδ)²`) | `−0.938556%` | `−0.492489%` | `−0.282808%` | 단조 `O(Δt)` 감소 |
| 기하 곡률 오차 (`Δδ − n̂_k·Δx`) | `+0.042802%` | `+0.021504%` | `+0.010795%` | 정확 `O(Δt)` 감소 (`1.99×`) |
| 꺾임점(`δ_0, δ_f`) 2차 오차 | `−0.009967%` | `−0.002763%` | `+0.000094%` | `O(Δt²)` 감소 |
| **`v2.2` 좌끝점 등록식 (`−Σ F_k·v_{k+1} Δt`)** | **`−0.092826%`** (94% 상쇄) | **`−0.137935%`** (81% 상쇄) | **`−0.088513%`** (79% 상쇄) | 반대부호 우연 상쇄 변화로 `Δt/2` 비단조 |
| **대안 사다리꼴 (`−Σ 0.5(F_k+F_{k+1})·v_{k+1} Δt`)** | **`+0.009958%`** | **`+0.002787%`** | **`−0.000080%`** | **양 구간 `O(Δt)` 항등 소거 · 단조 `O(Δt²)` 수렴 (`T_AD2` 일치)** |
| 평균속도 진단 (`−Σ F_k·0.5(v_k+v_{k+1}) Δt`) | `−0.603610%` | `−0.498445%` | `−0.215472%` | 단조 `O(Δt)` 감소 |

- **1저자 재비준 안건 (`IM07-Q1`)**: Stage 3B-1 (`W_ad > 0`) 개구 일 등록식을 `T_AD2` (`COAT3A1-R2-P2-01`) 와 동일한 P2G 실제 적용력 기반 사다리꼴 식 `−Σ 0.5·(F_coh_applied^(k) + F_coh_applied^(k+1))·v^(k+1) Δt` 로 재비준할지 여부 결정(비준 전까지 `IM-07` 은 `OPEN` 유지 · Stage 3B-0 `W_ad = 0` 과 완전 독립).

---

## 3. 금지 및 산출물 규칙

- **절대 미열람**: `Rint σ` (`verdict_results.json`), `W_ad` 23런 재확정 ③ 판정 지표, 트랙 B 12-07 54런 결과.
- **실행 범위**: 좁은 종결 재확인(`C1–C6`), 단위시험 및 반례 스크립트, 가짜 Slurm/로컬 샌드박스 E2E 만 수행(신규 7원판 생산 본 런 금지 · 원격 서버 접속 금지 · 실무 원본 리포 무변경 · GitHub push 금지).
- **인계 ZIP**: `CODEX_COAT3B-IMPL3-1211_review.zip` (`REVIEW.md`, `VERDICT.json`, `patches/0001-*.patch`, `PATCH_IDS.txt`, `files/`, `SHA256SUMS.txt`) — 저장소 밖 폴더에 저장하고 전체 절대 경로·크기·SHA-256·`stable patch-id`·분리 판정 한 줄을 회신한다.
