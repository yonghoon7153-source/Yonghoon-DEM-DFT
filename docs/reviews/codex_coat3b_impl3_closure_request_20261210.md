# Codex 독립 초소형 최종 종결 재확인 리뷰 요청서 `COAT3B-IMPL3-1210` — `COAT3B-IMPL2-1210` 잔여 5건 (`IM-02 · IM-03 · IM-05 · IM-07 · IM-10`) 폐쇄 검증

- **요청 ID**: `COAT3B-IMPL3-1210`
- **작성일**: 2026-12-10
- **리뷰 성격**: **초소형 최종 종결 재확인 (`C1–C6`)** — 직전 Codex Ultra 독립 리뷰 **`COAT3B-IMPL2-1210`** 에서 6건(`IM-01 · IM-04 · IM-06 · IM-08 · IM-09 · IM-11`)이 이미 `CLOSED` 되었으므로, **잔여 5건 (`IM-02, IM-03, IM-05, IM-07` P1 4건 + `IM-10` P2 1건)** 의 완전 폐쇄 및 잠금/비회귀 보존 여부만 집중 확인해 **Stage 3B-0 본 발사 준비 (`GO / HOLD`)** 와 **Stage 3B-1 구현 준비 (`GO / HOLD`)** 를 분리 판정한다.
- **독립성**: 실무 = AGY 실무 창 (`AGY_HANDOFF-1209_practice_16.zip`) · 반박 = Codex 독립 리뷰 창 (다른 모델 · 독립 환경).
- **바탕 핀**: `claude/sdcp-dem-manuscript-si-pqwtv8` afd05b6315a028ad68cbb7a9ecd34b26ff18227c 위에 `AGY_HANDOFF-1209_practice_16.zip` 전 패치(94개)를 적층한 끝 커밋.
- **불변 표지**: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · Stage 3A-0 `3A0_HOLD (NOT_MET)` · Stage 3A-1 11팔 `3A1_PASS` · Stage 3A-1 보강 `3A1_SUPP_HOLD` 무변경 보존 · `C3-11` 실물 `W_ad` 환산 `[미확인]` · 신규 7원판 생산 실행 0 건 · 원격 접속 0 건 · GitHub push 금지.

---

## 0. `practice_15` (`d15428ef1`) 이후 변경 내역 (커밋 5건 · 잠긴 상류 7소스 / Stage 3A·2C·2B / 봉인 데이터 / 과거 요청서 / 공유 기록 3종 0줄 무변경)

1. **`789a778ed`** — Codex Ultra 리뷰 **#20/20** `COAT3B-IMPL2-1210` (`6/11 CLOSED`, `5 OPEN`) 반입 (`CODEX_COAT3B-IMPL2-1210_review.zip`, sha256 2df6a84bb600e5d63d8b2e3adf92760064badf1910add4d0f185a22174dd5ef9, `stable patch-id` 482665d4d89903af5417326e240e0f2121b721d5 보존).
2. **`6cdde7454`** — `docs/reviews/coating_stage3b_and_3a2_prereg_draft_20261210.md` **v2.3** 개정 (sha256 cadeb63a4613ccfbca18e21294d13495e4626dd00c19717446a1c7d7b67ae9ce): 잔여 5건 처분(단계별 걸음·시각 경계 검증, 걸음별+누적 등록 잔차 `max(|W_b|, E_scale)` 및 예외 시 기존 PASS 무효화 덮어쓰기, `squeue` 비정수 차단 및 `bundle` `PY_VENV` 필수화, 사다리꼴 P2G 적용 점착 개구 일 1차 등록 + 변위·평균속도 진단 분리, 비소거 원시 `min_am_jn_node` 및 미도달 조기 중단 시 결측 분리 표지) 명문화.
3. **`fd843b77f`** — **시험 먼저** 커밋 `scripts/test_coating_mpm_stage3b.py` (sha256 720666daabad7af03e62b52277275d8818814968136ad118b425ec0a8427a158): `test_IM02_IM03_IM05_IM07_IM10_impl2_closure_counterexamples` 추가 및 합성 픽스처 단계 경계·걸음별 등록 잔차 보강 — 구현 전 실행 시 **`FAIL`** (`'3B0_PASS' != '3B0_HOLD'`) 확인.
4. **`c511a8136`** — 잔여 5건 외과적 수정 (`scripts/coating_mpm_stage3b.py` sha256 9a3e52e0f653b781ddac068548e2261708a843c5842551a8eba0836ee884f8a8, `scripts/make_coating_stage3b0_block.py`, `docs/reviews/coating_stage3b0_run_20261210/{s3b0_run.sh, s3b0_block.txt, README.md}`):
   - 전체 코팅 단위시험 스위트 **`92/92 OK` (`-W default` 경고 `0`)** 통과.
   - `make_coating_stage3b0_block.py --check` (`CHECK_OK s3b0_block.txt md5=6073cee9d1a6127d69bfa6c592bec942 pins=18`) 및 Codex `IMPL2` 반례 스크립트 4종(`sep_receipt.py`, `tail_step.py`, `launcher.py`, `opening2.py`) 직접 재실행 전수 확인.
5. 본 요청서 및 29번째 UTC 인계 메모 커밋.

---

## 1. 잔여 5건 처분 대조표 및 재확인 항목 (`C1–C6`)

| 항목 | 등급 | 핵심 수정 및 실무 직접 재현 결과 | 재확인 범위 |
|---|---|---|---|
| **`IM-02`** | P1 | `_verify_arm_spec_and_ledger` 가 `build_stage3b_phases(sp["dt_eff"])` 의 실제 단계별 `(step_lo..step_hi, t_lo..t_hi)` 경계를 산출해 `exited_disks` (`exit_step`, `exit_phase`, `exit_time`, `com_v` 2성분 유한) 및 `per_disk_separation` (`SEPARATED` 의 `separation_step/phase/time/com_v/ke`, `DOMAIN_EXIT` 의 `exit_step`·`exit_phase` 교차 일치, `ATTACHED` 시 `None`) 전수 검증. `sep_receipt.py` 9/9 변이 전원 `3B0_HOLD` (대조 `3B0_PASS`). | **`C1`**: `sep_receipt.py` 및 `gate_recheck.py` `extra` 이탈·분리 변이 + 캐시 재사용 거부 확인 |
| **`IM-03`** | P1 | ① `isinstance(..., str)` 타입 가드(`status`, `contact_mode`, `per_disk_categories`, `exit_phase`, `separation_phase`) + `_load_arm_receipts` 손상 JSON 방어 + `main()` fail-closed 예외 포착 및 `_atomic_write_json` 으로 기존 `PASS` 요약 파일을 사유 포함 `3B0_HOLD`/`3B1_HOLD` 로 강제 덮어쓰기.<br>② 4종 잔차 전부 `0.0 ≤ r ≤ 1e-12` (음수 `-1` 차단).<br>③ 걸음별 등록 잔차 `max_registered_step_identity_rel_residual` (`max(|W_b^(k)|, E_scale)`) 및 누적 등록 잔차 `max_registered_cum_identity_rel_residual` (`max(|cum_W_b|, E_scale)`) 모두 저장·필수 검사(`max_registered_identity_rel_residual = max(step, cum)`). | **`C2`**: `status=[]`, `cats=[{}]`, `arm=None` 시 예외 0 및 기존 `PASS` 덮어쓰기 `HOLD`, 음수 잔차 `-1` 및 걸음별 등록 잔차 산술 반례(`1.8946e-12 > 1e-12`) 차단 확인 |
| **`IM-05`** | P1 | ① `s3b0_run.sh` `do_check` `squeue` 쿼터 `awk` 가 `NF == 2 && $2 ~ /^[0-9]+$/` 외 모든 비정상 행(`cpu-60 missing` 등)에서 `"INVALID"` 반환 → `check`/`start` 모두 `rc = 2`, 모의 제출 `0` 증가(`launcher.py` `bad_quota_text_rc = 2`, `malformed_quota_start_rc = 2`, `submit_count_after_malformed_text = 1`).<br>② `do_bundle` 이 `PY_VENV` 실행 가능을 필수화(`PY_VENV=""` 시 즉시 `rc = 2` 거부)하고, 압축 전(`$OUT_DIR`)과 해제 검증(`$vdir`) 양쪽에서 7팔 `arm_id` 를 이중 대조(`bad_id_no_venv_rc = 2`, `bad_id_rc = 2`, 중립 헤더 18/18·10/10, 별칭 0). | **`C3`**: `launcher.py` 재실행으로 비정상 CPU 텍스트 차단, `PY_VENV=""` 번들 거부, 중립 소유자·별칭 0·`md5 6073cee9d1a6127d69bfa6c592bec942` 확인 |
| **`IM-07`** | P1 | v2.3 에서 `T_AD2` (`COAT3A1-R2-P2-01`) 와 동일한 P2G 실제 적용력 기반 **사다리꼴 개구 일 `cum_w_coh_open_trap = −Σ 0.5·(F_coh_applied^(k) + F_coh_applied^(k+1)) · v^(k+1) Δt`** (`F_coh_applied^(k+1)` 도 P2G 와 동일한 `cm._bilinear_traction_only` 경로) 을 1차 등록 기준으로 일치시키고, `cum_w_coh_open_disp` (좌끝점 변위 일 — 탄성/연화 좌끝점 오차 부분 상쇄로 `Δt/2` 비단조 원인 규명) 및 `cum_w_coh_open_ke` (평균속도 KE 일) 을 별도 진단 키로 분리. `opening2.py` 재실행 결과: 900걸음 `0.00996%` → 1,800걸음(`Δt/2`) **`0.00279%`** (`3.57×` 단조 감소; 별도 `Δt/4` 프로브 `0.000080%`), 두 절제 경로(`_disable_p2g_coh_force_for_test=True` 및 `_bilinear_traction_only` 무력화) 모두 `work_reported = 0.0`, `rel_error_reported = 1.0`. | **`C4`**: `opening2.py` 재실행 + 사다리꼴 1차 식의 `Δt → Δt/2` 단조 감소 및 2종 절제 100% 포착 + v2.3 문서·코드 일치 확인 |
| **`IM-10`** | P2 | ① `_project_am_node_jn_with_raw_min` 의 `1e-14*scale` 소거를 제거해 비소거 원시 최솟값을 그대로 반환(`tail_step.py` `deadband.reported_min = -1e-15`, 활성 12c 997호출 실측 `min_raw = +8.17e-32`, `neg_count = 0`; 영수증에 `min_am_jn_node` 및 `min_am_jn_node_raw` 동시 기록).<br>② `tail_window_steps == 0` (조기 `PINCH`/`DWELL` 중단 등 미도달 종료) 시 `HOLD_FREE` 를 대체 생성하지 않고 `outcome_category = "UNOBSERVED"`, `separation_* = None` 으로 보존. | **`C5`**: `tail_step.py` `-1e-15` 보존 + 조기 `PINCH` 중단 시 `separation_phase is None` (`UNOBSERVED`) 확인 |

- **`C6` (비회귀 · 잠금 보존 · 최종 판정)**: 잠긴 상류 7소스 + Stage 3A/2C/2B + 봉인 데이터 3트리 + 과거 요청서 + 공유 기록 3종 무변경, `92/92` 회귀 (`-W default` 경고 0), `IM-01/04/06/08/09/11` 비회귀 확인 후 **Stage 3B-0 본 발사 준비 (`GO / HOLD`)** 와 **Stage 3B-1 구현 준비 (`GO / HOLD`, 실제 3B-1 발사는 3B-0 `3B0_PASS` 및 1저자 승인 뒤)** 를 최종 판정하라.

---

## 2. 금지 및 산출물 규칙

- **절대 미열람**: `Rint σ` (`verdict_results.json`), `W_ad` 23런 재확정 ③ 판정 지표, 트랙 B 12-07 54런 결과.
- **실행 범위**: 초소형 종결 재확인(`C1–C6`), 단위시험 및 반례 스크립트, 가짜 Slurm/로컬 샌드박스 E2E 만 수행한다(신규 7원판 생산 본 런 금지 · 원격 서버 접속 금지 · 실무 리포 무변경 · GitHub push 금지).
- **인계 ZIP**: `CODEX_COAT3B-IMPL3-1210_review.zip` (`REVIEW.md`, `VERDICT.json`, `patches/0001-*.patch`, `PATCH_IDS.txt`, `files/`, `SHA256SUMS.txt`) — 저장소 밖 폴더에 저장하고 전체 절대 경로·크기·SHA-256·`stable patch-id`·판정 한 줄을 회신한다.
