# 2026-12-10 23:30 UTC — `practice_17`: `COAT3B-IMPL2-1210` 1저자 마감 지시 전수 반영 (`IM-02·03·05·10` 완전 마감 · `IM-07` 원 등록식 복원 + `IM07-Q1` 수학적 증명 분리 · `93/93 OK`) · `COAT3B-IMPL3-1211` 요청

- **가지 / 바탕**: 로컬 `agy/handoff-1209` (바탕 afd05b6315a028ad68cbb7a9ecd34b26ff18227c 위 **97 선형 커밋** · amend/rebase 0 · `git push` 없음 · 공유 기록 3종 `CLAUDE.md` / `docs/reviews/findings.json` / `docs/session_20260923_progress.md`, 잠긴 상류 7소스 + Stage 3A/2C/2B, 봉인 데이터 3트리, 과거 요청서 0줄 무변경).
- **표지**: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · Stage 3A-0 `3A0_HOLD (NOT_MET)` · Stage 3A-1 11팔 `3A1_PASS` · Stage 3A-1 보강 `3A1_SUPP_HOLD` 영구 보존 · `C3-11` 실물 `W_ad` 환산 `[미확인]`.

## 1. `practice_16` (`5d70bea1a`) 이후 신규 선형 커밋 3건
1. **`d3727c538`** — **시험 먼저** `scripts/test_coating_mpm_stage3b.py`: 1저자 `COAT3B-IMPL2-1210` 마감 지시의 엄격 반례(`test_IM02_IM03_IM05_IM10_strict_directive_counterexamples`) 및 `IM-07` 원 등록식 보존 검증 추가(구현 전 `FAIL` 확인).
2. **`719fbd2b8`** — **엄격 마감 구현 (`v2.3.1` · `93/93 OK` · `-W default` 경고 `0`)**:
   - **`IM-02` (CLOSED 목표)**: `build_stage3b_phases(dt_eff)` 의 걸음별 정확 재계산 시각 `t_expected(step)` 1:1 일치 강제 + `null`/bool 원소 차단 + 부분 이탈 및 7원판 전원 이탈(`COMPLETE_ALL_EXITED`) 양성 대조 확인 (`sep_receipt.py` 9/9 변이 `3B0_HOLD`, 양성 `3B0_PASS`).
   - **`IM-03` (CLOSED 목표)**: `--run-3b1` 선행 실패 경로까지 기존 `PASS` 무효화 `3B1_HOLD` 원자 덮어쓰기 확장 + 손상 JSON/누락 팔/비정상 타입(`status=[]`, `cats=[{}]`, `arm=None`) 전 경로 덮어쓰기 + Codex `step_counterexample` (`1.89461e-12 > 1e-12`) 및 음수 잔차(`-1`) 거부.
   - **`IM-05` (CLOSED 목표)**: `s3b0_run.sh` Slurm 쿼터에서 `missing`/`NaN`/`-1`/`3.5`/열결손/과잉열 전부 `rc=2` (모의 `sbatch` 0회), 빈 대기열 및 `53+7` 통과 / `54+7` 차단; `do_bundle` 이 `PY_VENV` + `evaluate_stage3b0_suite` 로 압축 전·후 완결성 및 요약 일치(`G3B0-L == True` ∧ `summary.verdict == recomputed.verdict`)를 검증해 절단(`steps_done=1`)·허위 `PASS` 번들을 `rc=2` 로 차단(`bundle_class=verified_complete`); 부분 회수는 `bundle-partial` (`stage3b0_partial_receipt.tgz`, `bundle_class=partial_or_unverified`) 로 분리. `s3b0_block.txt` (`30,226 B`, md5 `00fe79aa4cee56cf92d7ab7cb9f17b28`, 18핀 중립 tar · 별칭 0 · `!` 0).
   - **`IM-10` (CLOSED 목표)**: 비소거 원시 `min_am_jn_node == min_am_jn_node_raw` (`tail_step.py` `−1e-15` 보존, `−0.0125` 검출) 와 정리 보조 진단 `min_am_jn_node_cleaned_diag ≥ 0` 분리 + 조기 `PINCH`/`DWELL` 중단 시 `outcome_category = "UNOBSERVED"`, `n_unobserved = 7`, 모든 `separation_* = None`.
   - **`IM-07` (`OPEN` 유지 · 3B-1 한정 · 1저자 재비준 안건 `IM07-Q1` 상정)**: 무단 등록식 변경 금지 원칙에 따라 `v2.2` 원 등록식(`−Σ F_coh(k)·v(k+1) Δt`)을 주 보고로 복원하고 3종 P2G 적용 일을 독립 기록(절제 2종 모두 `0.0` / `100%`). `Δt / Δt/2 / Δt/4` 분해로 비단조 원인(탄성 `+0.9985%→+0.6115%→+0.3602%` vs 연화 `−0.9386%→−0.4925%→−0.2828%` 의 `O(Δt)` 반대부호 우연 상쇄)과 대안 사다리꼴 식(`+0.009958% → +0.002787% → −0.000080%`, `O(Δt²)`)의 근거를 제시해 1저자 재비준에 올림(3B-0과 완전 독립).
3. 본 30번째 UTC 인계 메모 + `docs/reviews/codex_coat3b_impl3_closure_request_20261211.md` (`COAT3B-IMPL3-1211`).

## 2. 대기 · 병행 트랙 및 원장에 넣을 것 (일요일 Claude 본 세션용)
- **Codex 좁은 재확인 대기**: `COAT3B-IMPL3-1211` (`AGY_HANDOFF-1209_practice_17.zip` 기반) → **Stage 3B-0 본 발사 준비 `GO`** 확보 후 1저자 발사 GO + DFT 사전 알림 확인 뒤 유휴 `cpu_cluster` / `cpu_workstation` 에서 `dry-bench` → Stage 3B-0 (7팔) 발사; **Stage 3B-1 `IM-07`** 은 1저자 `IM07-Q1` 재비준 결정에 따라 분리 처리.
- **Wave 1F 3D MPM GPU 본 실행 (`w1f_2g`, job `402802`)**: 9/9 팔 `rc0=9` 로컬 회수 및 `out/SHA256SUMS` 46/46 일치 · 9/9 `AM_3WAY_PASS` 확인 완료 → OOM-safe 사후 분석(16오프셋 `τ²_geom16`, 계층 2, `r_gb` 12건, 3관문 평가) 이어서 실행·봉인 예정.
- **영구 백로그**: 순수 `Li₆PS₅Cl` 단상 3D MPM(고압 압밀·기계적 접촉 면적·국부 응력 집중·`W_ad` 연계) 유지.
