# Codex 독립 초소형 최종 종결 리뷰 요청서 — `COAT3B0-R2IMPL4-1213` (Stage 3B-0 r2 최종 잔여 3건 `RI-01`·`RI-02`·`RI-09` 및 비차단 2건 마감 재검증)

- **요청일**: 2026-12-13 · **요청 대상**: Codex 독립 반박 창 (로컬 클린 클론 반입 검증)
- **선행 독립 리뷰 반입**: `CODEX_COAT3B0-R2IMPL3-1213` (**래퍼·평가기 HOLD / 비식별 실행 블록 HOLD**, 7/10 CLOSED [`RI-03, 04, 05, 06, 07, 08, 10`], 잔여 P0 = `0` · P1 = `2` [`RI-01, 02`] · P2 = `1` [`RI-09`] · P3 = `0`, 커밋 `#160` 75a471b2acafeeb9da39189c864f9a17d5ace549, stable patch-id e3b8f2fadb609082114787566e88631d2a44d011 보존 · 누적 `38 / 38` 독립 리뷰)
- **고정 범위 라벨**: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `"S 퇴역 · F 본선 = Stage 2C 결과를 본 뒤의 설계 결정"` · `posthoc_amendment: true` · `amendment_id: "G3B0-R2-C1"`
- **시험 우선 커밋 순서**:
  - **`#161` (afd60747d24d397329e3de011524567c1b1f16fd)**: 시험 먼저 적색 커밋 (`scripts/test_coating_mpm_stage3b_r2.py` 84d71ebe13a8e0c98d77561905529f1f5941c379ba356fa851074ce43603b78b — `test_10_R2IMPL3_RI01_RI02_RI09_final_closure` 추가 + `test_06` 미측정 `start` 차단 확인 반영, 구현 전 `RI-01 adh_cum_d_coh_only` 적색 실패 확인).
  - **`#162` (654adbd0c97ff5756813911b0e336def66be9049)**: 구현 녹색 커밋 (`scripts/coating_mpm_stage3b_r2.py` b0a40f75eabfb16005f9878cc70bcc09d631207054711441e344c4fa2a3e959d, `docs/reviews/coating_stage3b0_r2_run_20261213/s3b0_r2_run.sh` cd03aca1fd42f0565dea5cac6a8d61039be47206193fabafa61a6955201bcfc2, `s3b0_r2_block.txt` 9bf6c10d10e1ade62fe3935ba6984d0716742ab12e901411e58f6e0559884e25, 내장 MD5 `cbf737d3c47602467850a07e4a66b629` — `#161` 이후 시험 파일 0바이트 무변경, 신규 **10/10 PASS** + 기존 코팅 10모듈 **94/94 PASS** = **104/104 PASS**, `-W default` 경고 0건).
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

## 2. 최종 잔여 3건 + 비차단 2건 마감 요약 및 독립 재확인 항목 (`E1`–`E5`)

1. **`E1` (`RI-01` [P1] — 이중 `cum_D_coh` 일치 및 무점착 `adhesion` 0-점착 필드 검증)**:
   - `_verify_arm_spec_and_ledger_r2` 에서 `adhesion["cum_D_coh"]` 필수 존재·비음수 유한 검증 및 `ledger_summary["cum_D_coh"]` 와의 대조를 추가(`w_ad == 0` 에서 두 사본 모두 `<= 1e-15` 및 차이 `<= 1e-15`; `w_ad > 0` 에서 상대오차 `<= 1e-12`).
   - 존재 시 `adhesion.w_ad`, `adhesion.w_star`, `active_coh_particles_max`, `ruptured_particles_end`, `max_E_coh`, `cum_e_coh_exit`, `cum_D_coh_per_disk` 를 대조(`w_ad == 0` 에서 0 강제, 후속 `w_ad > 0` 양성 점착은 0 제약 미적용).
   - 직전 `sparse.py`, `link.py`, `export_check.py` 를 재실행해 `cum_D_coh` 상충 및 `active_coh_particles_max`/`max_E_coh`/`w_ad` 변조 전수 거부를 확인하라.
2. **`E2` (`RI-02` [P1] + 비차단 누적합 오차 보완 — PINCH 횟수 기반 창 상한 · 평탄 구간 `1e-10` 여유폭 · DWELL `k == 1` 이분법)**:
   - PINCH 3창(`W`, `W/2`, `2W`) 각각에 `min(J / (S * dt), k * J / (S * w))` 상한과 동결 `cumsum` 부동소수점 오차 여유폭 `1e-10` (사전등록 수렴 문턱 5% 및 장부 `1e-12` 불변) 을 적용.
   - DWELL `k == 1` 일 때 `P_dwell` 이 `0.0` 또는 `J / (N * S * dt)` (그리고 `dwell_second_half_diag.jbn_sum` 이 `0.0` 또는 `J`) 만 허용하도록 강제.
   - 직전 `sparse.py` (`one_pulse` 정상 HOLD 보존 · `one_pulse_change_P_bar_W_only` 거부), `dwell.py` (7/7), `window.py` (`0.5/0.49/0.495` 3/3 평탄 구간 통과), `link.py` (4/4), `export_check.py` (6/6) 를 재실행하라.
3. **`E3` (`RI-09` [P2] + 비차단 부분본 내용 지문 대조 — 미측정 `start` 차단 · 개행 정수 차단 · 부분본 승격 전 `sha256sum -c`)**:
   - `s3b0_r2_run.sh`: `do_start` 는 `do_check "__internal_start__"` 를 호출해 `.dry_bench_last_status = OK` 가 없으면 차단(`rc=2`, 0회 제출)하되, 새 폴더 최초 `check` 와 `dry-bench` 는 허용.
   - `is_safe_uint` 를 `printf '%sX'` 단일행 정준 십진 검사로 강화해 개행 포함(`"7\n"`) 값까지 차단.
   - `do_bundle_partial` 도 승격 전 임시 해제 후 `cmp -s SHA256SUMS.txt` 및 `sha256sum -c --quiet` 를 검증해 부분본 내용 변조 시 승격 차단 및 기존 부분본 보존.
   - 직전 `rollback.py` (게이트 10/10 + 정식/부분 롤백 16/16 전수), `block_plus.py` (`start_missing_marker` 차단 포함), `d5.py` (`r2`/`r4`/`c4extra`/12c) 를 재실행하라.
4. **`E4` (시험 우선 커밋 순서 · 공식 104/104 비회귀)**:
   - `#161` 적색 실패 재현 → `#162` 시험 파일 무변경 상태에서 `scripts/test_coating_mpm_stage3b_r2.py` **10/10 PASS** + 기존 코팅 10모듈 **94/94 PASS** = **104/104 PASS** (`-W default`, 경고 0건) 를 확인하라.
5. **`E5` (잠금 무변경 · 위생 0건 · 분리 최종 판정)**:
   - 모든 잠금 자산·부분 A 봉인 11파일·공유 기록 3종 0바이트 무변경, `SYNC_OK`, 21/21 핀, 위생 0건을 확인 후 **래퍼·평가기** 와 **비식별 실행 블록** 에 대해 각각 `GO` / `HOLD` 를 판정하라.
   - 절대 금지: 실무 원본 리포 직접 수정 금지, 원격 접속 금지, 신규 7원판 생산 본 런 금지, `git push` 금지, `Rint σ` / `W_ad` 23런 ③ 판정 / 트랙 B 12-07 54런 결과 미열람.
   - 산출물: `CODEX_COAT3B0-R2IMPL4-1213_review.zip` (`REVIEW.md`, `VERDICT.json`, `patches/0001-*.patch`, `PATCH_IDS.txt`, `files/`, `SHA256SUMS.txt`) 을 저장소 밖 폴더에 저장하고 전체 절대 경로 · 크기 · SHA-256 · stable patch-id · 분리 판정 한 줄을 회신할 것.
