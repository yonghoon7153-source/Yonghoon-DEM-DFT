# [AGY 독립 리뷰 요청] 요청문 03 트랙 B 1 단계 재실행 봉인 · §9 숫자 교차검증 (`REQ03B-EVAL-1209`)

- **요청 ID**: `REQ03B-EVAL-1209`
- **요청 성격**: 좁은 독립 숫자 교차검증 및 무결성·위생·규약 점검 (새 LAMMPS 실행 **0 건**, 원격 접속 **0 건**, 순수 Python/JSON/CSV 재산출)
- **사전등록 기준**: `docs/reviews/req03b_rerun_registration_20261209.md` (v2 · `REQ03B-RR2-1209` GO · 1저자 발사 GO)
- **검증 대상 폴더**: `docs/data/req03_trackb_rerun_20261209/` (`out/` 266 파일, `legacy_compare_counts.json`, `README.md`, `SHA256SUMS.txt`)
- **원본 봉인 아카이브 참조**: `rr_receipt.tgz` (`434,205 B`, sha256 40b05c044181558af3fad786663c049bc87df638de50f470398fa6b9f729b63d)
- **주의 (금지 자료)**: `W_ad` 23 런 재확정 ③ 판정 지표, `Rint σ` (`verdict_results.json`), 타 리뷰어 판정문은 열지 않는다. (12-07 `req03_trackb_pellet_20261207/req03_trackB_pellet.csv` 와의 `--compare-legacy-csv` 무값/값 대조는 본 검증 범위 내 허용.)

---

## 검증 질문 (`E1–E6`)

1. **`E1` (무결성 · 위생 · 결속)**:
   - `docs/data/req03_trackb_rerun_20261209/SHA256SUMS.txt` 전 파일 `sha256sum -c` 통과 여부.
   - `out/` 전 266 파일 + `legacy_compare_counts.json` + `README.md` 에 CR(`\r`), 절대 홈 경로(`/home/`, `/Users/`), 계정명, 호스트명, IP, 동료 실명, 이메일 유출 `0` 건 여부.
   - `RERUN_DONE.json` (sha256 71d31f80fb39dba57a2bdc37ce1231e5736ca358f766060be1554c7a080eb2a3), `JOB_FINISHED`, `node_env.json`, `dt_pin_check.json`, `determinism_check.json`, `fixture/` (`pbc_corrupt`), `fixture_no_engpot/` (`ok`), `raw/*/SHA256SUMS` (`56/56`) 일치 여부.
2. **`E2` (§4 / §9 단계 2 `legacy` 대조 재실행)**:
   - `scripts/req03_trackb_pellet_runner.py --compare-legacy-csv` 독립 실행 시 `runs=54 missing=0 runs_with_diff=0 fields_with_diff=0` (`all_same=true`) 재현 여부, 그리고 `out/req03_trackB_pellet.csv` 와 `docs/data/req03_trackb_pellet_20261207/req03_trackB_pellet.csv` 의 비-`elapsed_s` 66 열 × 54 행 독립 직접 대조 일치 여부.
3. **`E3` (§9 단계 3 `lateral_reg` · 민감도 독립 재집계)**:
   - `out/registered/*.json` 원 행에서 주 54 런 (`unmet = 50, met = 3, N/A = 1`), `met` 3 런 (`SENS_KnEd_A1`, `SENS_KnEd_Cmean`, `SENS_unload_Cmean`), `N/A` 1 런 (`SENS_Box2x_A1`, `steps_checked = 1 < 3`), `unmet` 50 런 범위(`0.011853–0.025575`, 중앙 `0.021433`, 50/50 `pre`), 보조 2 런 (`0.022581`), 5 종 민감도 집계가 `README.md` 표와 오차 `0` 일치하는지.
   - `out/raw/<run_id>/lateral_rows.csv` (또는 봉인된 `fixture*/raw/lateral_rows.csv` 가 있는 경우) 에서 `lateral_reg` 재계산 검산 가능 범위 확인.
4. **`E4` (§9 단계 4 `E_eff` · 압축 파단 · 완전 분리 · `AUX_zeta0` 장부 · 판독 4 종 독립 재집계)**:
   - `E_eff` 3 높이 (`H_free` / `H_eff` / `H_c2c`) `std36` · 전 54 런 범위/중앙값, `E_eff_invariance_seed101_rel_spread == 0.0`, `compression_reg` (`first_break_compression = 0/54`, `reappearing = 0/54`, `frac` 범위/중앙값), `separation_reg` (`32 ok / 22 N/A`, `upstream_single_pbc_bug` 54/54), `AUX_zeta0` 2 런 `E_release = W_ext − ΔKE − ΔPE` 및 `G_release_from_pe = 0.3858 / 0.5387 J/m²` 독립 산술 검산, `readouts_reg` 4 시점 분포 표 전수 대조.
5. **`E5` (§9 단계 5 강도 집계 및 규약 준수)**:
   - `std36` 및 군별 `σ_peak` 범위/중앙값(`README.md` §9 단계 5 표) 전수 대조.
   - `DEVELOPMENT_DATA_ONLY` 표지, `G_GB_reg = N/A` 한정, `AUX_zeta0` 분리 보고(54 와 미혼합), 요청자 문장 미작성(1저자 검토 대기) 규약 준수 확인.
6. **`E6` (종합 판정)**:
   - `GO` / `조건부 GO` / `HOLD` 판정 및 1저자 검토·요청자(DFT) 회신 초안 작성 진입 가부.

---

## 반박 창 산출물 형식

- 판정문: `docs/reviews/agy_review_req03b_eval_20261209.md`
- 결정론적 증거 스크립트 & 출력: `docs/reviews/agy_req03b_eval_evidence_20261209/{verify_req03b_eval.py, verify_req03b_eval_output.txt}`
- 인계 ZIP: `AGY_REQ03B-EVAL-1209_review.zip` (로컬 전용 · GitHub push 없음 · 공유 기록 3 종 무변경)
