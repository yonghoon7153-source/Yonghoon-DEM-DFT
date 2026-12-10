# Codex 독립 좁은 종결 재확인 리뷰 요청서 `COAT3B-IMPL2-1210` — `COAT3B-IMPL-1210` 지적 `IM-01..IM-11` (P1 7건 · P2 3건 · P3 1건) 전원 폐쇄 검증

- **요청 ID**: `COAT3B-IMPL2-1210`
- **작성일**: 2026-12-10
- **리뷰 성격**: **좁은 종결 재확인 리뷰 (`R1–R7`)** — 직전 Codex Ultra 독립 리뷰 **`COAT3B-IMPL-1210`** (`3B-0 HOLD / 3B-1 HOLD`, `P1 = 7` [`IM-01..IM-07`] · `P2 = 3` [`IM-08..IM-10`] · `P3 = 1` [`IM-11`]) 의 **11건 전원 폐쇄 여부**와 Stage 3B-0 (7팔 `W_ad = 0`) 실행 블록의 **`cpu_cluster` / `cpu_workstation` 본 발사 준비 (`GO / HOLD`)** 를 검증한다.
- **독립성**: 실무 = AGY 실무 창 (`AGY_HANDOFF-1209_practice_15.zip`) · 반박 = Codex 독립 리뷰 창 (다른 모델 · 독립 환경).
- **바탕 핀**: `claude/sdcp-dem-manuscript-si-pqwtv8` afd05b6315a028ad68cbb7a9ecd34b26ff18227c 위에 `AGY_HANDOFF-1209_practice_15.zip` 전 패치(89개)를 적층한 끝 커밋.
- **불변 표지**: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · Stage 3A-0 `3A0_HOLD (NOT_MET)` · Stage 3A-1 11팔 `3A1_PASS` · Stage 3A-1 보강 `3A1_SUPP_HOLD` 무변경 보존 · `C3-11` 실물 `W_ad` 환산 `[미확인]` · 신규 7원판 생산 실행 0 건 · 원격 접속 0 건 · GitHub push 금지.

---

## 0. `practice_14` (`9520abb86`) 이후 변경 내역 (커밋 5건 · 잠긴 상류 7소스 / Stage 3A·2C·2B / 봉인 데이터 / 과거 요청서 / 공유 기록 3종 0줄 무변경)

1. **`e9af66d22`** — Codex Ultra 리뷰 **#19/19** `COAT3B-IMPL-1210` (`3B-0 HOLD / 3B-1 HOLD`, `P1=7 · P2=3 · P3=1`) 반입 (`CODEX_COAT3B-IMPL-1210_review.zip`, sha256 e5606fc3f54e3f63dc1b69b1787b958e0c34e6cbdf3574cc499312f0fc28431d, `stable patch-id` c0caf60b4a3943faaa3a1acac196f91519d0c51c 보존).
2. **`6bb3d2028`** — `docs/reviews/coating_stage3b_and_3a2_prereg_draft_20261210.md` 를 **v2.2** (sha256 35415c55560862da9f938ded78ee9aa037a110cee3ca522dddd447b481de825c) 로 개정하여 `IM-01..IM-11` 처분을 사전등록 문서에 잠금 (`se_se_normal_mode = "com_centerline"`, `e_scale = max(E_0, 7·U_ref)`, `DWELL` 끝 걸음 `L_c^jn`, `3B0_PASS` 선결 관문, P2G 독립 점착 일 대조, 4-이웃 외곽 BFS 빈 셀, 18파일 중립 번들, `IM-11` `0.5026 h` 정정 명시).
3. **`891bfa81a`** — **시험 먼저** 커밋 `scripts/test_coating_mpm_stage3b.py` (sha256 be3f72fde23027dba06639717ef3e8159b5146414971b0cc16336eb598a65e59): `IM-01..IM-10` 반례 단위시험 4종 추가 (`test_IM01_...`, `test_IM02_IM03_IM04_IM06_...`, `test_IM05_IM09_...`, `test_IM07_IM08_IM10_...`) — 구현 전 실행 시 **`4/4 FAIL`** (`failures=3, errors=1`) 확인.
4. **`299b4eab2`** — `IM-01..IM-10` 일괄 수정 (`scripts/coating_mpm_stage3b.py` sha256 7f2937adbfe43d781ea895ed7d99e9f1768690764824c4625bc9267868204c60, `scripts/make_coating_stage3b0_block.py`, `docs/reviews/coating_stage3b0_run_20261210/{s3b0_run.sh, s3b0_block.txt, README.md}`):
   - 전체 코팅 단위시험 스위트 **`91/91 OK` (`-W default` 경고 `0`)** 통과.
   - `make_coating_stage3b0_block.py --check` (`CHECK_OK s3b0_block.txt md5=8000038e8fdadcabbc5c0a48f42f67d3 pins=18`) 및 `--dry-bench` (`status=DRY_BENCH_OK`, `probe_errors=[]`, `36c` 비접촉 `108.25 ms/step` / 접촉 `114.92 ms/step` / 12c 비율 `1.0913×` / 보수적 `118.13 ms/step` → `36c 1× = 1.14 h`, `36c DT2 = 2.27 h`, `fits_36h_budget = True`) 통과.
5. 본 요청서 및 28번째 UTC 인계 메모 커밋.

---

## 1. `IM-01..IM-11` 처분 대조표 및 좁은 재확인 항목 (`R1–R7`)

| 지적 ID | 등급 | 핵심 수정 및 실무 직접 재현 결과 | 재확인 항목 |
|---|---|---|---|
| **`IM-01`** | P1 | 잠긴 `GapProjector` (`suyoung_multicontact_dev.py`) 를 0 바이트 무변경으로 유지하면서 Stage 3B 실구동과 `check_c307_section3_6_normals` 에 `grad = 0` 을 전달해 내장 쌍별 중심선 법선 `se_se_normal_mode = "com_centerline"` 을 활성화 (`T_3B1` Stage 2C 호환 회귀만 `raw_mass_gradient` 유지). 4각(`0°, 22.5°, 30°, 45°`, `μ = 0 / 0.5`) 전원 순오차 `0.0°`, 국부 노드 최대 오차 `1.207e-6°` (`> 5°` 노드 `0`개), `μ = 0` 접선비 `≤ 3.42e-14`, G2P 횡변위 `≤ 3.97e-20`, `+0.01 h` `19°` `shift = 0.5 h` 양간극 충격량 `0.0` 확인. | **`R1`**: `normal.py` (455조합) 및 `gap_check.py` 재현으로 전 각도·국부 노드·양간극 `0` 충격량 및 `T_3B1` 비트 일치 확인 |
| **`IM-02`** | P1 | `_verify_arm_spec_and_ledger` (평가기 및 `_run_one_3b_worker` 캐시 재개 공용) 가 `arm_id`, `registration`, `study_scope`, `label`, `physics_result/stage3_go/three_dimensional_go is False`, `se_se_normal_mode`, 정확한 `steps_done == planned_steps`, `sim_time`, `tail_window_steps >= 1`, `COMPLETE_ALL_EXITED ⇔ n_domain_exit == 7`, `exited_disks` 키/성분 합 `== cum_E_exit`, `per_disk_separation` 7원판 스키마를 전면 검증. 1걸음 절단·이탈 위조·누락 캐시 전부 거부. | **`R2`**: 1걸음 영수증 및 이탈/메타 변이 반례 거부 + 캐시 재개 거부 확인 |
| **`IM-03`** | P1 | `_verify_finite_gl` 가 `sum_pos_subproj == 0.0` (허용오차 0), `max_registered_identity_rel_residual <= 1e-12` (`e_scale = max(E_0, 7·U_ref)` 분모), 엄격 `type(v) is bool` 및 `True` (`d_xfer/d_pl/d_coh_sign_ok`), `cum_D_xfer/D_pl/D_coh/E_exit` 유한·부호, `bar_theta_react_total_deg ∈ [0, 360]`, 엄격 `T_coh_over_dt_eff >= 20.0` (`-1e-12` 완화 제거), `None`/결손 영수증 무크래시 `HOLD` (`allow_nan=False`) 강제. | **`R2`**: Codex `gate_probe` 변이 전체(문자열 `"false"`, `NaN`, `sum_pos=5e-14`, `None` 영수증 등) `HOLD` + 무예외 확인 |
| **`IM-04`** | P1 | `L_c_jn_total` / `L_c_jn_per_disk` 를 `DWELL` 마지막 걸음 단독으로 산출(`0.032052`)하고 후반 누적값은 `L_c_jn_dwell_half_diag` (`0.033931`) 로 분리; `G3B0-C` 5.0% 닫힌 경계(`<= 0.05 + 1e-12`, `0.95/1.00`·`1.05/1.00` PASS, `0.94999/1.00` FAIL) 및 7팔 `P_bar_W_half / P_bar_W / P_bar_W_double` 전원 유한 필수화. | **`R3`**: `DWELL` 끝 걸음 `L_c^jn`, 5.0% 닫힌 경계, `W/2 · 2W` 결손 거부 확인 |
| **`IM-05`** | P1 | `run_stage3b_dry_timing` 가 4프로브(`status=="COMPLETE"`, `steps_done`, 양의 시간, 접촉 프로브 `I_pinch > 0`)를 fail-closed 검증(`DRY_BENCH_FAIL`, `--dry-bench` rc 2); `s3b0_run.sh` 가 `sinfo`/`squeue`/`ps` 종료코드를 파이프와 분리해 명시 점검(`squeue rc != 0` 시 `check/start` 즉시 실패), `do_bundle` 이 `RUN_MODE`/`HOST_ROLE` 검증 + 정확 7팔 `EXPECTED_ARMS` & JSON `arm_id` 대조 + 압축 해제 후 10파일 & `sha256sum -c` 재검증 수행. | **`R4`**: 가짜 Slurm `squeue rc=23`, 잘못된 팔 디렉터리, `invalid_host` 번들, 스텁 `TIME_LIMIT` 건식 프로브 전부 거부 확인 |
| **`IM-06`** | P1 | `evaluate_stage3b1_suite` 가 `evaluate_stage3b0_suite(base_3b0_results)` 전체를 실행해 `"G3B0-PREREQ": (verdict == "3B0_PASS")` 를 필수 관문으로 강제하며, `--run-3b1` CLI 도 워커 실행 전 `3B0_PASS` 미달 시 `rc = 2` 로 즉시 중단. | **`R3`**: `3B0_HOLD` / 부분 `3B-0` 입력에서 `evaluate_stage3b1_suite` `3B1_HOLD` 및 `--run-3b1` `rc = 2` 차단 확인 |
| **`IM-07`** | P1 | `_run_multifield_7disk_core` 가 실제 적용된 P2G 점착력 `f_coh_applied` 의 독립 심플렉틱 오일러 개구 일 `cum_w_coh_open` 과 `coh_work_balance_rel_err` 를 기록하며, 무력화 절제 훅(`_disable_p2g_coh_force_for_test=True`) 검증 결과 정상 실행 `coh_work_balance_rel_err = 0.00604` (`0.60%`) vs 무력화 `cum_w_coh_open = 0.0`, `coh_work_balance_rel_err = 1.0` (`100%`) 으로 즉시 포착. | **`R5`**: 정상 실행 및 P2G 점착력 제거 절제 반례 직접 재현 확인 |
| **`IM-08`** | P2 | `_compute_internal_empty_cells_for_points` 를 4-이웃 외곽 BFS 홍수채우기로 교체(2셀 인접 내부 공동 `= 2`, 외곽 노치 `= 0`), `RELEASE/HOLD_FREE` 진단 표본 주기를 `25` 걸음(`DIAG_SAMPLE_STRIDE_STEPS = 25`) 으로 단축. | **`R5`**: 다중 셀 공동(2셀)·경계 노치(0) 및 `C3-07 §3-5` 3격자 재확인 |
| **`IM-09`** | P2 | `CODE_PINS` 를 비식별 Stage 3B 실행 필수 **18개 파일**로 정선해(구 별칭 포함 비실행 3파일 제외) `stage3b0_code.tgz` 전 멤버 본문 장비 별칭 `0` 건 달성 및 `verify_repo_pins()` 에 별칭/CR 자동 차단 내장; `make_code_tgz` (`uid=0, gid=0, root/root, mtime=1765324800`) 와 `s3b0_run.sh` (`tar --owner=0 --group=0 --numeric-owner`) 모두 중립 소유자 적용. | **`R4`**: `stage3b0_code.tgz` (18파일) 및 `stage3b0_receipt.tgz` (10파일) 전 멤버 별칭 `0` · 중립 `uid=0/gid=0/root` 확인 |
| **`IM-10`** | P2 | 비호환 모드 전 걸음에서 원시 비클램프 `min_am_jn_node` (`_project_am_node_jn_with_raw_min`) 를 기록하고, `HOLD_FREE` 꼬리 표본 및 `per_disk_separation` 추출 전에 `_check_stencil_bounds_per_disk` → `_isolate_exited_disks` 를 선행하며 격리 직후 격자·점착 배열을 활성 원판으로 동기화. | **`R5`**: 전 걸음 `min_am_jn_node`, `exit-before-tail` 순서, 7원판 `per_disk_separation` 확인 |
| **`IM-11`** | P3 | v2.2 사전등록 문서(및 본 요청서)에 `C3-07 §3-5` 일축 인장 실측 최대 이웃 간격 `0.5026 h` (`0.502586 h`, 기존 `COAT3B-IMPL-1210` 요청서 `0.5024 h` 오기) 를 정정 기록 *(과거 요청서 `codex_coat3b_impl_request_20261210.md` 자체는 불변 보존)*. | **`R6`**: `v2.2` 문서 정정 및 잠긴 상류/과거 문서/공유 기록 3종 무변경 확인 |

- **`R7` (최종 판정)**: `IM-01..IM-11` 전원 폐쇄 여부 및 **Stage 3B-0 (7팔 `W_ad = 0`) 본 발사 준비 (`GO / HOLD`)** 와 **Stage 3B-1 구현 (`GO / HOLD`, 단 실제 3B-1 발사는 3B-0 `3B0_PASS` 및 1저자 승인 후)** 을 분리 판정하라.

---

## 2. 금지 및 산출물 규칙

- **절대 미열람**: `Rint σ` (`verdict_results.json`), `W_ad` 23런 재확정 ③ 판정 지표, 트랙 B 12-07 54런 결과.
- **실행 범위**: 좁은 재확인(`R1–R7`), `test_coating_mpm_stage3b.py` 및 필요 시 전체 코팅 스위트, Codex 반례 재실행, 가짜 Slurm/로컬 샌드박스 E2E 만 수행한다(신규 7원판 생산 본 런 금지 · 원격 서버 접속 금지 · 실무 리포 무변경 · GitHub push 금지).
- **인계 ZIP**: `CODEX_COAT3B-IMPL2-1210_review.zip` (`REVIEW.md`, `VERDICT.json`, `patches/0001-*.patch`, `PATCH_IDS.txt`, `files/`, `SHA256SUMS.txt`) — 저장소 밖 폴더에 저장하고 전체 절대 경로·크기·SHA-256·`stable patch-id`·판정 한 줄을 회신한다.
