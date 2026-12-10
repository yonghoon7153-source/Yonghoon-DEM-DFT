# 2026-12-10 11:52 UTC — `practice_15`: Codex Ultra `COAT3B-IMPL-1210` (#19) 반입 · `IM-01..IM-11` 전원 폐쇄 (`91/91 OK`) · `COAT3B-IMPL2-1210` 좁은 재확인 요청

- **가지 / 바탕**: 로컬 `agy/handoff-1209` (바탕 afd05b6315a028ad68cbb7a9ecd34b26ff18227c 위 **89 선형 커밋** · `git push` 없음 · 공유 기록 3종 `CLAUDE.md` / `docs/reviews/findings.json` / `docs/session_20260923_progress.md`, 잠긴 상류 7소스 + Stage 3A/2C/2B 코드, 봉인 데이터, 과거 요청서 0줄 무변경).
- **표지**: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · Stage 3A-0 `3A0_HOLD (NOT_MET)` · Stage 3A-1 11팔 `3A1_PASS` · Stage 3A-1 보강 `3A1_SUPP_HOLD` 영구 보존 · `C3-11` 실물 `W_ad` 환산 `[미확인]`.

## 1. `practice_14` (`9520abb86`) 이후 누적 커밋 5건
1. **`e9af66d22`** — **Codex Ultra 독립 리뷰 #19/19** `COAT3B-IMPL-1210` (`3B-0 HOLD / 3B-1 HOLD`, `P1=7` [`IM-01..IM-07`] · `P2=3` [`IM-08..IM-10`] · `P3=1` [`IM-11`]) 반입 (`CODEX_COAT3B-IMPL-1210_review.zip`, sha256 e5606fc3f54e3f63dc1b69b1787b958e0c34e6cbdf3574cc499312f0fc28431d, `stable patch-id` c0caf60b4a3943faaa3a1acac196f91519d0c51c 보존).
2. **`6bb3d2028`** — `docs/reviews/coating_stage3b_and_3a2_prereg_draft_20261210.md` v2.2 개정 (sha256 35415c55560862da9f938ded78ee9aa037a110cee3ca522dddd447b481de825c): `IM-01..IM-11` 처분(비개조 `GapProjector` 내장 `com_centerline`, `e_scale = max(E_0, 7·U_ref)`, `DWELL` 끝 걸음 `L_c^jn`, `3B0_PASS` 선결 관문, 독립 점착 개구 일, 외곽 BFS 빈 셀, 18파일 중립 번들, `IM-11` `0.5026 h` 정정) 명문화.
3. **`891bfa81a`** — **시험 먼저** `scripts/test_coating_mpm_stage3b.py` (sha256 be3f72fde23027dba06639717ef3e8159b5146414971b0cc16336eb598a65e59): `IM-01..IM-10` 반례 단위시험 4종 추가 (구현 전 **`4/4 FAIL`** 확인).
4. **`299b4eab2`** — `IM-01..IM-10` 일괄 수정 (`scripts/coating_mpm_stage3b.py` sha256 7f2937adbfe43d781ea895ed7d99e9f1768690764824c4625bc9267868204c60, `scripts/make_coating_stage3b0_block.py`, `docs/reviews/coating_stage3b0_run_20261210/{s3b0_run.sh, s3b0_block.txt, README.md}`):
   - **`IM-01`**: `se_se_normal_mode = "com_centerline"` (`grad = 0` → 잠긴 `GapProjector` 내장 쌍별 중심선 법선): 4각 전원 순오차 `0.0°`, 국부 노드 최대 `1.207e-6°` (`> 5°` 0개), `μ = 0` 접선비 `≤ 3.42e-14`, G2P 횡변위 `≤ 3.97e-20`, 양간극 `+0.01 h` `0.0` 충격량, `T_3B1` Stage 2C `F` 100걸음 비트 완전 일치.
   - **`IM-02..IM-04 · IM-06`**: 완전성(`steps_done == planned_steps`, `sim_time`, `tail_window_steps`, `exited_disks == cum_E_exit`, `COMPLETE_ALL_EXITED ⇔ n_domain_exit == 7`), 엄격 장부(`sum_pos_subproj == 0.0`, `max_registered_identity_rel_residual <= 1e-12`, 엄격 `bool`, `bar_theta ∈ [0, 360]`, `T_coh/dt_eff >= 20.0`), `DWELL` 끝 걸음 `L_c_jn_total` + `<= 0.05 + 1e-12` 닫힌 경계 + `W/2 · 2W` 필수화, `evaluate_stage3b1_suite` 및 `--run-3b1` CLI `G3B0-PREREQ` (`3B0_PASS`) 선결 차단.
   - **`IM-05 · IM-09`**: `--dry-bench` 4/4 프로브 fail-closed (`DRY_BENCH_OK`, `36c` 비접촉 `108.25` / 접촉 `114.92` / 보수 `118.13 ms/step`, `36c 1× = 1.14 h`, `DT2 = 2.27 h`, `fits_36h_budget = True`), `s3b0_run.sh` Slurm 종료코드 명시 차단 + 정확 7팔 `arm_id` 대조 + 압축 후 10파일 재검증, **18파일** 청정 `CODE_PINS` (별칭 `0`건) + 중립 tar 소유자(`uid=0/gid=0/root`), `s3b0_block.txt` (`23,053 B`, md5 `8000038e8fdadcabbc5c0a48f42f67d3`).
   - **`IM-07 · IM-08 · IM-10`**: 독립 P2G 심플렉틱 오일러 점착 개구 일(`coh_work_balance_rel_err = 0.00604` vs 무력화 절제 `1.0`), 4-이웃 외곽 BFS 빈 셀(2셀 공동 `= 2` · 노치 `= 0`) & 25걸음 주기, 전 걸음 비클램프 `min_am_jn_node` + `exit-before-tail` 순서 + 7원판 `per_disk_separation`.
   - 전체 코팅 단위시험 **`91/91 OK` (`-W default` 경고 `0`)** 확인.
5. 본 28번째 UTC 메모 + Codex 좁은 재확인 요청서 `docs/reviews/codex_coat3b_impl2_closure_request_20261210.md` (`COAT3B-IMPL2-1210`).

## 2. 대기 · 병행 트랙 및 원장에 넣을 것 (일요일 Claude 본 세션용)
- **Codex 좁은 재확인 대기**: `COAT3B-IMPL2-1210` (`practice_15` ZIP 기반) → `GO` 직후 1저자 명시적 발사 `GO` + DFT 사전 알림 확인 뒤 유휴 `cpu_cluster` 또는 `cpu_workstation` 에서 `dry-bench` → Stage 3B-0 (7팔) 발사.
- **원장 등재 후보**: `COAT3B-IMPL-1210` (`HOLD` · `IM-01..IM-11`) 및 차기 `COAT3B-IMPL2-1210` 종결 `GO`.
- **실행 중**: Wave 1F 2-GPU 48h (`w1f_2g`, 잡 `402802`, `done 4/9 · 영수증 4/9` at `19:43 KST`).
- **영구 백로그**: 순수 `Li₆PS₅Cl` 단상 3D MPM(압밀·기계적 접촉 면적·국부 응력 집중·`W_ad` 연계 — 요청 3·4 고압 압밀 후속 모델) 유지.
