# Codex 독립 구현·실행 블록 리뷰 요청서 — `COAT3B0-R2IMPL-1213` (Stage 3B-0 r2 `v3.2` 무변경 래퍼 + 비식별 실행 블록 시험 우선 구현 검증)

- **요청일**: 2026-12-13 · **요청 대상**: Codex 독립 반박 창 (로컬 클린 클론 반입 검증)
- **선행 독립 리뷰 반입**: `CODEX_COAT3B0-R2V3-1213` (**부분 A 봉인 GO 유지 [`3B0_HOLD`] / 부분 B `v3.2` 시험 우선 구현 착수 GO**, 잔여 P0/P1/P2/P3 = `0`, 커밋 `#147` d74ef53d5c7c5dec16808548bc8ee983dbca64ba, stable patch-id d7a9b22de746ea788663290c57113456f3580108 보존)
- **고정 범위 라벨**: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `"S 퇴역 · F 본선 = Stage 2C 결과를 본 뒤의 설계 결정"` · `posthoc_amendment: true` · `amendment_id: "G3B0-R2-C1"`
- **시험 우선 커밋 순서**:
  - **`#148` (bf37bd92fdb70b626f8b9119122aac3557f05589)**: 시험 먼저 적색 커밋 (`scripts/test_coating_mpm_stage3b_r2.py` — `T_3B0R2_1..T_3B0R2_5`, `ModuleNotFoundError: No module named 'coating_mpm_stage3b_r2'` 적색 실패 확인).
  - **`#149` (677e576916c9fb4fac4f7166f03e71477618dec6)**: 구현 녹색 커밋 (`scripts/coating_mpm_stage3b_r2.py`, `docs/reviews/coating_stage3b0_r2_run_20261213/s3b0_r2_run.sh`, `docs/reviews/coating_stage3b0_r2_run_20261213/s3b0_r2_block.txt` — 시험 파일 무변경, 6/6 PASS + `--dry-bench` OK + 기존 코팅 94/94 PASS, `-W default` 경고 0건).
- **판정 대상 (분리 판정)**:
  1. **Stage 3B-0 r2 래퍼·평가기 (`scripts/coating_mpm_stage3b_r2.py`) 동결 및 본 발사 준비 (`GO` / `HOLD`)**.
  2. **Stage 3B-0 r2 비식별 실행 블록 (`docs/reviews/coating_stage3b0_r2_run_20261213/s3b0_r2_run.sh` · `s3b0_r2_block.txt`) 동결 및 본 발사 준비 (`GO` / `HOLD`)**.
  - *(신규 7원판 생산 본 발사 및 원격 접속은 본 리뷰 `GO` + 1저자 별도 발사 승인 + DFT 통지 확인 후 대상 · 생산 실행 0건 · 원격 접속 0건.)*

---

## 1. 0바이트 무변경 잠금 자산

다음 자산은 모두 **0바이트 무변경**이다:
- `scripts/coating_mpm_stage3a.py` (4a06dcd79bce0d3c9e1cf6478b5929fcf4e512a493df30660eb155001446e6e2)
- `scripts/coating_mpm_stage3b.py` (b31cb64b7c203875c8120d7838481b19e4878428aa1748cbe194aebffec44a31)
- `scripts/test_coating_mpm_stage3b.py` (d5420c356c7d8ba2b2ca12486859e7069b6ae4c6d32b31ca3b889e89c8b896e6)
- `docs/reviews/coating_stage3b_and_3a2_prereg_draft_20261210.md` (43fbf80ab94186aa9c76ae979e6153e4156df042d5776785837d897fd39b450c)
- `docs/reviews/coating_stage3b0_r2_prereg_draft_20261213.md` (`v3.2`, 7e206f0ce83c2dc5d63b290049a7ef45b97447f1b9b7abec783a1a2f153f35b1)
- 봉인 데이터 4트리(`coating_stage3b0_20261213/` 11파일 포함), 상류 7핀, Wave 1F/1G 자산, 공유 기록 3종.

---

## 2. 독립 검증 항목 (`R1`–`R6`)

1. **`R1` (시험 우선 커밋 순서 및 공식 회귀)**:
   - `#148` 적색 실패 재현 → `#149` 시험 파일 무변경 상태에서 `scripts/test_coating_mpm_stage3b_r2.py` **6/6 PASS** (`-W default`, 경고 0건) 및 기존 코팅 10개 모듈 **94/94 PASS** (`-W default`, 경고 0건, 총 **100/100 PASS**) 를 직접 재현하라.
2. **`R2` (`B-01` 정수 격자 기약 반직선 키 및 비침습 관측 경로 독립 검증)**:
   - `compute_lc_jn_corrected_lattice` 및 `compute_pinched_subset_and_lambdas` 에 대해 `g=300/400/600` 비축 대각 반례 3종, 단일점·축방향, 혼합 탄성 분모 `1e-6` (`Lambda_theta_pinched_el` 4배 왜곡 차단), 실제 2방향·반대 반직선, 순열 불변성, `(0,0)`·비격자·`node_id` 불일치·`g%50!=0`·음수/비유한 `J` 거부를 독립 반례로 검증하라.
   - `run_stage3b_r2_cluster_arm` 의 `cm.compute_lc_jn` (L1555 vs L1686 분리 + `dm not in loc`) 및 `pilot.project_top_blade_unilateral` (L1364 G2P 직전 `ke_apic_release_start_per_disk` + `blade_projection_diag`) 비침습 래퍼가 잠긴 `s3b._run_multifield_7disk_core` 의 원시 출력을 1비트도 바꾸지 않으며 예외 시에도 전역 함수를 복원하는지 확인하라.
3. **`R3` (`B-02` · `IM-02` · `IM-03` · `IM-06` 평가기·캐시·원자적 게시 독립 반례 검증)**:
   - `_verify_arm_spec_and_ledger_r2` 의 동결 `_verify_finite_gl` 양방향 상대식 (`m ± 8e-16` FAIL, `m*(1+1e-13)` PASS, `m*(1+2e-12)` FAIL), v2.3 시간표(`34,656` 걸음 / `T_tot=10.3794`) 교차 거부, `−0.20·Δt` 변조·문자열 속도·`OverflowError`·중복 JSON 키·`status=[]`·`None` 영수증 거부, §2-3 `L_c_jn_per_disk_raw`/`L_c_jn_corrected_*`/`S_pinched`/`u_el_pinched`/`ke_over_e_tot_pinched`/`Lambda_*_pinched_el`/`blade_projection_diag` 내부 불일치 변조 거부를 독립 반례로 확인하라.
   - `evaluate_stage3b0_r2_suite` 의 `G3B0-R2-C` 경계(`5.0%` vs `5.0001%`, 3창 `W/2, W, 2W` 양수 강제, `I_pinch` `30%` 변동 허용 + `0` 분모 `ZERO_DENOMINATOR` + 음수/`NaN` 거부, 봉인 v2.3 7팔 입력 `3B0_R2_HOLD`), CLI 예외/잠금 불일치 시 기존 `3B0_R2_PASS` 원자적 덮어쓰기, 및 `3B0_R2_HOLD` 시 `--run-3b1-r2` 차단(`rc=2`, 기존 `3B1_R2_PASS` 덮어쓰기) 을 확인하라.
4. **`R4` (`--check-3b0-r2` · `--check-3b1-r2` · `--dry-bench` 계약 검증)**:
   - `--check-3b0-r2`, `--check-3b1-r2`, `--dry-bench` (4탐침 실패 폐쇄 검증 + `52,660` / `105,319` 걸음 36h 예산 판정) 가 정상 동작하고 비정상 탐침 시 `DRY_BENCH_FAIL` (`rc=2`) 을 반환하는지 확인하라.
5. **`R5` (비식별 실행 블록 `s3b0_r2_run.sh` / `s3b0_r2_block.txt` 가짜 Slurm·로컬·변조 차단 검증)**:
   - `SYNC_OK`, 내장 MD5 일치, 21/21 `PINNED_SHA256` 일치, CR/BOM/TAB/`!`/별칭/IP/사설 경로 0건 확인.
   - 가짜 Slurm 에서 `squeue` 비정상 출력(`missing`/`NaN`/`-1`/열 결손/`rc=1`)·할당량 초과(`54+7`)·확인 플래그 누락/미등록 플래그 시 `sbatch` 호출 `0` 회, 정상 `53+7` 통과 확인.
   - `bundle` 에서 `PY_VENV=""`, `arm_id` 불일치, `physics_result=true` 또는 `gates` 변조, 중복 JSON 키, 불완전/손상 영수증 시 `verified_complete` 생성 거부(`rc=2`, 임시 tar 미승격) 및 정상 7팔 시 중립 소유자 `0:0` · 10파일 · `sha256sum -c` 통과, `bundle-partial` 의 분리 반출 및 원본 무변경 확인.
6. **`R6` (잠금 무변경 · 위생 0건 · 분리 최종 판정)**:
   - 모든 잠금 자산·부분 A 봉인 11파일·공유 기록 3종 0바이트 무변경 확인 후, **래퍼·평가기** 와 **비식별 실행 블록** 에 대해 각각 `GO` / `HOLD` 를 판정하라.
   - 절대 금지: 실무 원본 리포 직접 수정 금지, 원격 접속 금지, 신규 7원판 생산 본 런 금지, `git push` 금지, `Rint σ` / `W_ad` 23런 ③ 판정 / 트랙 B 12-07 54런 결과 미열람.
   - 산출물: `CODEX_COAT3B0-R2IMPL-1213_review.zip` (`REVIEW.md`, `VERDICT.json`, `patches/0001-*.patch`, `PATCH_IDS.txt`, `files/`, `SHA256SUMS.txt`) 을 저장소 밖 폴더에 저장하고 전체 절대 경로 · 크기 · SHA-256 · stable patch-id · 판정 한 줄을 회신할 것.
