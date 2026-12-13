# Codex 독립 좁은 최종 종결 리뷰 요청서 — `COAT3B0-R2IMPL3-1213` (Stage 3B-0 r2 잔여 6건 `RI-01, 02, 04, 05, 06, 09` 전수 마감 재검증)

- **요청일**: 2026-12-13 · **요청 대상**: Codex 독립 반박 창 (로컬 클린 클론 반입 검증)
- **선행 독립 리뷰 반입**: `CODEX_COAT3B0-R2IMPL2-1213` (**래퍼·평가기 HOLD / 비식별 실행 블록 HOLD**, 4/10 CLOSED [`RI-03, 07, 08, 10`], 잔여 P0 = `0` · P1 = `5` [`RI-01, 02, 04, 05, 06`] · P2 = `1` [`RI-09`] · P3 = `0`, 커밋 `#155` a718a797345934ef299f80cce83b16311008d07e, stable patch-id 2f714026729ed2e54f8b56e9a5a5c7ab9b8d0dbd 보존 · 누적 `37 / 37` 독립 리뷰)
- **고정 범위 라벨**: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `"S 퇴역 · F 본선 = Stage 2C 결과를 본 뒤의 설계 결정"` · `posthoc_amendment: true` · `amendment_id: "G3B0-R2-C1"`
- **시험 우선 커밋 순서**:
  - **`#156` (5ca000033844e7b73692a9cf5dcbebde31b096db)** · **`#157` (b117bbf6fef4d9411c7bd07eb0a1595f06c6f489)**: 시험 먼저 적색 커밋 (`scripts/test_coating_mpm_stage3b_r2.py` 52c3ec0358c9fd983b0950766a9bc3592a249c2e9fd397aa9073c70efea4d4f8 — `test_09_R2IMPL2_RI01_RI02_RI04_RI05_RI06_RI09_closure` 추가, 구현 전 `RI-01 tail_coh_on_w0` 적색 실패 확인, `#157` 에서 `PINNED_SHA256` 픽스처 로더 정정).
  - **`#158` (34f07b9025a0e829dfe75634b7bd69f9287230db)**: 구현 녹색 커밋 (`scripts/coating_mpm_stage3b_r2.py` fac01b946e437d10b9daef286bce77b4009e0110b9953018f7a2aa0a33075872, `docs/reviews/coating_stage3b0_r2_run_20261213/s3b0_r2_run.sh` 02a9d264c70426dbb4d24f30b3f68f954df9911559f532541585aff4527f692f, `s3b0_r2_block.txt` ec4c390790accf5d65066fbea6ec3028d35faf8ed8a5b1f47617e4cbf4f0abc3, 내장 MD5 `399272f4b309a65f667c57eca76ad3cd` — `#157` 이후 시험 파일 0바이트 무변경, 신규 **9/9 PASS** + 기존 코팅 10모듈 **94/94 PASS** = **103/103 PASS**, `-W default` 경고 0건).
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

## 2. 잔여 6건(`RI-01, 02, 04, 05, 06, 09`) 마감 요약 및 독립 재확인 항목 (`D1`–`D6`)

1. **`D1` (`RI-01` [P1] — 음성 대조 점착 비활성 · 꼬리 분류 동결 대조 · `n_unobserved` 명시적 0)**:
   - `_verify_arm_spec_and_ledger_r2` 에 `type(adhesion.enabled) is bool` 및 `adhesion.enabled is (w_ad > 0)`, `"n_unobserved" in r` 및 `== 0`, 필수 길이-7 비음수 정수 `per_disk_tail_active_coh_max` (`w_ad == 0` 에서 7원판 전부 0), 그리고 전 원판 동결 분류기 대조 `s3b.classify_disk_3cat(cats[d] == "DOMAIN_EXIT", [tail_am_jn_max[d]], [tail_active_coh_max[d]]) == cats[d]` 추가(이탈 우선순위 보존 및 후속 `w_ad > 0` 양성 점착 `ATTACHED` 수용).
2. **`D2` (`RI-02` [P1] — `DWELL`/`PINCH` 날 충격량 해석 상한 · 후반부 직접 관측 · 클러스터 비율/`Lambda` 정합)**:
   - `_verify_arm_spec_and_ledger_r2` 에 DWELL 해석 상한 (`k == 0 => P_dwell == 0.0`, `k > 0 => P_dwell <= J_max * min(1, k / N) / (dt_DWELL * sigma_y * D_SE * 3) * (1 + 1e-12)`, `N = n - n // 2`) 및 PINCH 해석 상한(`I_pinch`, `P_bar_W*`), 그리고 `ke_over_e_tot_release_start`·`Lambda_jn`·`Lambda_theta` 클러스터 정합 검증 추가.
   - `run_stage3b_r2_cluster_arm` 비침습 관측기에 형제 키 `dwell_second_half_diag: {"steps", "jbn_sum"}` 를 추가(`blade_projection_diag` 기존 구조 및 74 원시 필드 비트 일치 100% 보존)하고, 존재 시 `P_dwell` 과 직접 대조.
   - 직전 `adj_gate.py` (15/15) 및 `paired.py` (일정 압력 대조·`zero_hold` 보존 + 불가능 압력·꼬리 모순 거부) 를 재실행해 `RI-01`·`RI-02` 폐쇄를 확인하라.
3. **`D3` (`RI-04` [P1] — 요약 상세 3섹션 전수 결속)**:
   - `verify_stage3b0_r2_summary_consistency` 에서 `summary["details"]` 의 `G3B0-R2-L`, `G3B0-R2-NEG`, `G3B0-R2-C` (`nonzero_pinch_per_arm` 포함) 전부를 재계산 결과에 `_compare_diag_obj` 로 결속.
   - `adj_gate.py` (`summary_half_window`, `summary_dwell`, `summary_neg`, `summary_ledger`) 및 `block_plus.py` (`summary_wrong_pressure`) 차단을 확인하라.
4. **`D4` (`RI-05` [P1] · `RI-06` [P1] — 압축 해제 전 중복·권한·집합 검사 및 `sha256sum` 직접 종료코드·64자리 16진 검증·롤백)**:
   - `do_bundle` / `do_bundle_partial` 에서 `tar -xzf` 전 Python `tarfile` 로 일반 파일 중복 0건·정확한 기대 파일 집합(정식 10파일)·중립 `0:0` 소유자·심볼릭 링크/상위 경로 차단을 검사(`RI-05`).
   - `strict_sha256_file` 로 `sha256sum` 종료코드를 파이프 없이 직접 포착하고 정확히 1행·64자리 소문자 16진 지문만 허용하며, 승격 전 임시본 해시 검증 + 기존 본본 백업 + 승격 후 최종본 해시 불일치/실패 시 자동 롤백(`RI-06`).
   - `block_plus.py` (`duplicate`, `unpack`, `hash_fail`, `hash_fail_with_output`, `hash_short`, `partial_hash_error` 전부 `rc=2`·`success_label=False`·`artifact=False`, 정상 `PASS`/`HOLD` 및 부분본 보존) 및 직전 `r5.py` (56/56) 를 재실행하라.
5. **`D5` (`RI-09` [P2] · `RI-07` 보강 — 정준 십진 정수·표지 우회 차단·건식 환산 유한성/보수 추정·`2**64` `ValueError`)**:
   - `s3b0_r2_run.sh`: `is_safe_uint` 및 `squeue` awk 정준 십진 정규식 `/^(0|[1-9][0-9]*)$/` (`010` 차단) + `10#` 산술, 환경변수 `SKIP_DRY_BENCH_MARKER` 제거(내부 인자 `__internal_dry_bench__` 만 허용), `dry-bench` 사전 점검 실패 시 `.dry_bench_last_status=FAIL` 기록.
   - `coating_mpm_stage3b_r2.py`: `run_stage3b_r2_dry_timing` 에 `1000.0 * el_s` 및 환산값 유한성 검증 + `max(ms_per_step, ms_from_el)` 보수 추정 적용, `_validate_strict_int_1d` 에서 `OverflowError` 를 `ValueError` 로 변환.
   - `c4extra.py` (`types` 13/13 `ValueError`·경고 0건, `gc` 18,804건, `clock` `straddling_tolerance` `fits=False`·`nonfinite_derived` `DRY_BENCH_FAIL`/`rc=2`), `r2.py`, `r4.py`, `block_plus.py` 를 재실행하라.
6. **`D6` (시험 우선 커밋 순서 · 공식 103/103 비회귀 · 잠금/위생 · 분리 최종 판정)**:
   - `#156`–`#157` 적색 → `#158` 시험 파일 무변경 상태에서 `scripts/test_coating_mpm_stage3b_r2.py` **9/9 PASS** + 기존 코팅 10모듈 **94/94 PASS** = **103/103 PASS** (`-W default`, 경고 0건) 및 잠금 자산·부분 A 봉인 11파일·공유 기록 3종 0바이트 무변경, `SYNC_OK`, 위생 0건을 확인 후 **래퍼·평가기** 와 **비식별 실행 블록** 에 대해 각각 `GO` / `HOLD` 를 판정하라.
   - 절대 금지: 실무 원본 리포 직접 수정 금지, 원격 접속 금지, 신규 7원판 생산 본 런 금지, `git push` 금지, `Rint σ` / `W_ad` 23런 ③ 판정 / 트랙 B 12-07 54런 결과 미열람.
   - 산출물: `CODEX_COAT3B0-R2IMPL3-1213_review.zip` (`REVIEW.md`, `VERDICT.json`, `patches/0001-*.patch`, `PATCH_IDS.txt`, `files/`, `SHA256SUMS.txt`) 을 저장소 밖 폴더에 저장하고 전체 절대 경로 · 크기 · SHA-256 · stable patch-id · 분리 판정 한 줄을 회신할 것.
