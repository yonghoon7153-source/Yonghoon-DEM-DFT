# Codex 독립 좁은 종결 리뷰 요청서 — `COAT3B0-R2IMPL2-1213` (Stage 3B-0 r2 `RI-01`–`RI-10` 10건 전수 마감 재검증)

- **요청일**: 2026-12-13 · **요청 대상**: Codex 독립 반박 창 (로컬 클린 클론 반입 검증)
- **선행 독립 리뷰 반입**: `CODEX_COAT3B0-R2IMPL-1213` (**래퍼·평가기 HOLD / 비식별 실행 블록 HOLD**, P0 = `0` · P1 = `6` [`RI-01`..`RI-06`] · P2 = `4` [`RI-07`..`RI-10`] · P3 = `0`, 커밋 `#151` b74b23922650fa379f2b977a121b318f05456495, stable patch-id 2f2cc24f48dd7800a897e9ec0123fb2f14f5a323 보존 · 누적 `36 / 36` 독립 리뷰)
- **고정 범위 라벨**: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `"S 퇴역 · F 본선 = Stage 2C 결과를 본 뒤의 설계 결정"` · `posthoc_amendment: true` · `amendment_id: "G3B0-R2-C1"`
- **시험 우선 커밋 순서**:
  - **`#152` (21a0add72e6b6ce8b7eaf9d533b5c6b7f6768d35)**: 시험 먼저 적색 커밋 (`scripts/test_coating_mpm_stage3b_r2.py` b790a83287455f97dad200c8584cf64cddfc631085ecbc8dbcfc8f19bfa7dbde — `test_07` [`RI-01..04, 07..09`] 및 `test_08` [`RI-05, 06, 09, 10`] 추가, 구현 전 2/2 적색 실패 확인).
  - **`#153` (42438b0d9eb9764146b4d12423a2d3cc6f67744a)**: 구현 녹색 커밋 (`scripts/coating_mpm_stage3b_r2.py` af2f4b80cd1f48c46fcffcfc1183cc43b45e28c5f18547a83fa0411d44c23bb0, `docs/reviews/coating_stage3b0_r2_run_20261213/s3b0_r2_run.sh` 6b95f60ae6d3abbd3d6eecd71e6663bfe2f449d1c137c88adaf7965f087045ac, `s3b0_r2_block.txt` 181617b1b9346a1298633ff3144e0f955b34747c07a8894996271245b74ba710, 내장 MD5 `0baaf5cb16a02e8ac8d2c8a1170d20f5` — `#152` 이후 시험 파일 0바이트 무변경, 신규 **8/8 PASS** + 기존 코팅 10모듈 **94/94 PASS** = **102/102 PASS**, `-W default` 경고 0건).
- **판정 대상 (분리 판정)**:
  1. **Stage 3B-0 r2 래퍼·평가기 (`scripts/coating_mpm_stage3b_r2.py`) 동결 및 본 발사 준비 (`GO` / `HOLD`)**.
  2. **Stage 3B-0 r2 비식별 실행 블록 (`docs/reviews/coating_stage3b0_r2_run_20261213/s3b0_r2_run.sh` · `s3b0_r2_block.txt`) 동결 및 본 발사 준비 (`GO` / `HOLD`)**.
  - *(신규 7원판 생산 본 발사 및 원격 접속은 본 리뷰 양면 `GO` + 1저자 별도 발사 승인 + DFT 통지 확인 후 대상 · 생산 실행 0건 · 원격 접속 0건.)*

---

## 1. 0바이트 무변경 잠금 자산

다음 자산은 모두 **0바이트 무변경**이다:
- `scripts/coating_mpm_stage3a.py` (4a06dcd79bce0d3c9e1cf6478b5929fcf4e512a493df30660eb155001446e6e2)
- `scripts/coating_mpm_stage3b.py` (b31cb64b7c203875c8120d7838481b19e4878428aa1748cbe194aebffec44a31)
- `scripts/test_coating_mpm_stage3b.py` (d5420c356c7d8ba2b2ca12486859e7069b6ae4c6d32b31ca3b889e89c8b896e6)
- `docs/reviews/coating_stage3b_and_3a2_prereg_draft_20261210.md` (43fbf80ab94186aa9c76ae979e6153e4156df042d5776785837d897fd39b450c)
- `docs/reviews/coating_stage3b0_r2_prereg_draft_20261213.md` (`v3.2`, 7e206f0ce83c2dc5d63b290049a7ef45b97447f1b9b7abec783a1a2f153f35b1)
- 부분 A 봉인 11파일(`docs/data/coating_stage3b0_20261213/`, `3B0_HOLD` 영구 보존), 봉인 데이터 3트리, 상류 7핀, Wave 1F/1G 자산, 공유 기록 3종(`CLAUDE.md`, `docs/reviews/findings.json`, `docs/session_20260923_progress.md`).

---

## 2. `RI-01`–`RI-10` 마감 요약 및 독립 재확인 항목 (`C1`–`C6`)

1. **`C1` (`RI-01` [P1] · `RI-02` [P1] — 공용 영수증 검증기 완전성 및 단계·장부·에너지 정합)**:
   - `_verify_arm_spec_and_ledger_r2` 에 필수 `tail_window_steps == min(n_hf, ceil(TAIL_WINDOW_TIME / dt_hf))` (36c DT36 `695`), `grid == validate_lattice_cells(cells, require_common_100=True)`, `h == 1/grid`, `max_abs_y_blade_err_dwell == 0.0`, `"min_am_jn_node_raw" in r` 및 `min_am_jn_node` 일치, `I_pinch`·`P_bar_W`·`P_bar_W_half`·`P_bar_W_double`·`P_dwell` 필수 존재(비음수 유한, 과학적 `0.0` 은 `G3B0-R2-C` 실패로 귀결), `per_disk_tail_am_jn_max` 길이 7·비음수·비부착 0, `n_unobserved == 0` 검증 추가.
   - `ke_release_start_sum_consistent is True`, `fsum(ke_apic_release_start_per_disk)` vs `ke_release_start_cluster` 무바닥(`+1.0` 제거) 상대오차, `e_tot_release_start_cluster` 정합, 4단계(`PINCH`/`DWELL`/`RELEASE`/`HOLD_FREE`) 전부 존재 및 정확한 단계별 걸음 수(`COMPLETE_ALL_EXITED` 마지막 이탈 걸음 반영)·`0 <= n_jbn_positive <= steps`·`(n_jbn_positive == 0) == (max_jbn == 0.0)`·`n_hold_free_jbn_pos`/`max_hold_free_jbn` 일치, `(n_pos[d] == 0) == (n_dir[d] == 0)`, `L_c_jn_per_disk == L_c_jn_per_disk_raw`, 기대값 `0.0` 일 때 정확 `0.0` 강제(`Lambda_*_pinched_el = ±5e-13` 차단), `theta_react_dwell_end_deg.eps` ↔ `L_c_theta_total` 일치 추가.
   - 직전 `r3.py` (335/335) 및 `cross.py` (대조군 + 6종 변조) 를 재실행해 `RI-01`·`RI-02` 폐쇄를 확인하라.
2. **`C2` (`RI-03` [P1] · `RI-04` [P1] — 예외/읽기 실패 원자적 `HOLD` 덮어쓰기 · `3B-1` 게시 검증 · 요약 진단·상태 바인딩)**:
   - `_verify_locked_upstream_hashes` 내부 `OSError` 포착 및 `main()` 잠금 점검 `try/except` 래핑으로 `PermissionError` 시에도 기존 `3B0_R2_PASS` 를 `3B0_R2_HOLD` (`rc=2`) 로 원자적 덮어쓰기.
   - `--run-3b1-r2` 비평가 전용 경로에서 원시 재계산 `ev_pre["verdict"] == "3B0_R2_PASS"` 와 게시된 `stage3b0_r2_summary.json` 의 `verify_stage3b0_r2_summary_consistency` 통과 및 `verdict == "3B0_R2_PASS"` 를 동시 요구(게시 `HOLD` 시 워커 호출 0회 + `3B1_R2_HOLD` 원자적 게시).
   - `evaluate_stage3b0_r2_suite` 에 `arm_statuses` 직접 포함, `verify_stage3b0_r2_summary_consistency` 에서 팔별 `arm_statuses` 정확 일치 및 `details["G3B0-R2-C"]["I_pinch_collapse_diag"]` (`dt36_pair`, `dt24_pair`, `grid_18_24_36`, `all_arms_finite_nonneg`) 와 `dt36_pair`/`dt24_pair`/`grid_18_24_36`/`nonzero_pinch_all_ok` 구조·수치 일치를 강제.
3. **`C3` (`RI-05` [P1] · `RI-06` [P1] · `RI-10` [P2] — 실행 블록 압축 전후 매니페스트·판정 바인딩 · 승격/해시 종료코드 · 21핀 재검증)**:
   - `do_bundle` 에서 `tar` 전 9행 `SHA256SUMS.txt` 를 스테이징 밖 `$RUN/.bundle_expected.sha256` 에 고정하고, 압축 해제 후 `cmp -s "$vdir/SHA256SUMS.txt" "$expected_sums"`, 파일 10개, `sha256sum -c`, `env_host.json` (`bundle_class == "verified_complete"` 및 `recomputed_verdict == summary.verdict == $recomp_verdict`) 을 모두 검증(아카이브 후 `PASS→HOLD` 동시 치환·절단 매니페스트 차단).
   - `tar -xzf`, `mv -f "$tmp_tgz" "$tgz"`, `sha256sum "$tgz"` 의 종료코드를 각각 명시 검사해 실패 시 임시 파일 정리 후 `rc=2` 반환(`BUNDLED`/`verified_complete` 미출력).
   - `verify_code_pins` (21/21 SHA-256 핀) 를 `do_check`, `do_bundle`, `do_bundle_partial` 모두에서 실행.
4. **`C4` (`RI-07` [P2] · `RI-08` [P2] · `RI-09` [P2] — 엄격 타입 계약 · 무손실 `ldexp` 스케일 불변 GC-1 · 건식/할당량/오버플로 차단)**:
   - `compute_lc_jn_corrected_lattice` 에서 `type(grid) is int` 및 `_validate_strict_real_array` / `_validate_strict_int_1d` 를 float 변환 전에 적용(`np.int64`, `bool`, `str`, `complex` 를 경고 0건·`ValueError` 로 거부), `_verify_arm_spec_and_ledger_r2` 에서 음수 `w_ad` 및 `math.fsum` `OverflowError` 를 예외 누출 없이 `3B0_R2_HOLD` 로 처리.
   - `_eval_gc1_scale_invariant` 에서 `math.frexp(scale)` + `math.ldexp(v, -exp)` 의 2의 거듭제곱 무손실 스케일링 적용(정상 경계 `84/95/100` 0-ULP 보존 + 극소 스케일 `[9.5e-33, 9.6e-33, 1e-32]` 언더플로 제거).
   - `run_stage3b_r2_dry_timing` 에 `ms_per_step` ↔ `1000*elapsed_s/steps_done` 일관성 검사 추가; `s3b0_r2_run.sh` 에 `is_safe_uint` (최대 7자리·`<= 1,000,000` 으로 `2**63-1` 산술 오버플로 선차단), `SLURM_CPUS >= WORKERS`, `.dry_bench_last_status` (`OK`/`FAIL`) 검사 추가.
   - 직전 `r2.py`, `r4.py`, `r5.py` (43/43 required + 12/12 adversarial + 1/1 observation) 를 재실행해 `RI-05`–`RI-10` 폐쇄를 확인하라.
5. **`C5` (시험 우선 커밋 순서 및 공식 102/102 비회귀)**:
   - `#152` 적색 실패 재현 → `#153` 시험 파일 무변경 상태에서 `scripts/test_coating_mpm_stage3b_r2.py` **8/8 PASS** + 기존 코팅 10모듈 **94/94 PASS** = **102/102 PASS** (`-W default`, 경고 0건) 를 확인하라.
6. **`C6` (잠금 무변경 · 위생 0건 · 분리 최종 판정)**:
   - 모든 잠금 자산·부분 A 봉인 11파일·공유 기록 3종 0바이트 무변경, `SYNC_OK`, 위생 0건 확인 후 **래퍼·평가기** 와 **비식별 실행 블록** 에 대해 각각 `GO` / `HOLD` 를 판정하라.
   - 절대 금지: 실무 원본 리포 직접 수정 금지, 원격 접속 금지, 신규 7원판 생산 본 런 금지, `git push` 금지, `Rint σ` / `W_ad` 23런 ③ 판정 / 트랙 B 12-07 54런 결과 미열람.
   - 산출물: `CODEX_COAT3B0-R2IMPL2-1213_review.zip` (`REVIEW.md`, `VERDICT.json`, `patches/0001-*.patch`, `PATCH_IDS.txt`, `files/`, `SHA256SUMS.txt`) 을 저장소 밖 폴더에 저장하고 전체 절대 경로 · 크기 · SHA-256 · stable patch-id · 판정 한 줄을 회신할 것.
