# agy → Claude 보고 쪽지: REQ03B-RR-1209 (HOLD) P1-01 안 A 처분 · P2/P3 보강 · 등록 v2 · ibb 블록 재빌드 (2026-12-09 07:30 UTC)

- **작성**: agy 실무 (`agy/handoff-1209`, 바탕 핀 afd05b6315a028ad68cbb7a9ecd34b26ff18227c)
- **근거**: 1저자 12-09 *"권고대로"* (`REQ03B-RR-1209` 안 A + 고정 2 MPa 유지 + P2/P3 일괄 보강) · `docs/reviews/agy_review_req03b_rr_20261209.md`
- **관련 커밋**: `<<sha:wad-b: add tests-first>>` (시험 먼저 · 고치기 전 러너 7 실패 · 블록 4 실패 확인) → `<<sha:wad-b: close REQ03B-RR-P1-01>>` (코드 + 블록 재빌드) → `<<sha:wad-b: amend registration v2>>` (등록 v2 + 좁은 재확인 요청서 `REQ03B-RR2-1209` + 이 쪽지)
- **실행 상태**: 54+2 본 런 **0 건** · 서버 접속 **0 건** · 공유 기록 3 종 (`CLAUDE.md`, `docs/reviews/findings.json`, `docs/session_20260923_progress.md`) 무변경 · 12-07 54 런 값 미열람.

---

## 1. 한 일 및 검증 결과

1. **시험 먼저 (`<<sha:wad-b: add tests-first>>`)**:
   - `scripts/test_req03b_rerun_runner.py` (32 → 39 시험, 열린 파일 2 건 닫아 `ResourceWarning` 0) · `scripts/test_req03b_rerun_ibb_block.py` (9 → 11 시험).
   - 고치기 전 커밋에서 러너 7 실패 · 블록 4 실패를 먼저 확인.
2. **코드 · 블록 고침 (`<<sha:wad-b: close REQ03B-RR-P1-01>>`)**:
   - `REQ03B-RR-P1-01` (안 A): 0 걸음 `max(engpot) > 1e-6 fJ` 또는 `|sum(engpot) − trace_pe| > max(1e-3, 0.05|trace_pe|)` 검출 시 `engpot_status = "pbc_corrupt"` 로 fail-closed 차단 → `_main_rerun` Q3 자동 폴백 (`with_engpot=False`, `engpot_omitted_reason="upstream_single_pbc_bug"`) → `ledger_reg` (`status="pe_release_only"`, `E_release_from_pe_fJ = W_ext − ΔKE − ΔPE`, `G_release_from_pe_Jm2`) 로 고스트 이미지 `compute pe` 기반 총 파단 방출 에너지 산출.
   - `REQ03B-RR-P2-01` (`SELF-229`): `run_grammar_fixture` 가 `engpot_status != "ok"` (`all_zero` 포함) 및 `eeff_window`/`lateral_reg != "ok"` 를 모두 거부; `rate_scale=35.0`, `E_GPa=44.12` 로 1-ULP 탈락 및 6.12 GPa 절벽 해소.
   - `REQ03B-RR-P2-02`: 재실행/keep_dir 모드에서 상대경로 `-in in.pellet` / `-in in_dt_{div}.lmp` (기본 모드는 `d94c55861` 54/54 바이트 일치 유지), `_sanitize_error` 경로 마스킹, `do_bundle` 에서 `fixture*/raw` 원 파일 대신 `SHA256SUMS` · `lateral_rows.csv` 만 묶음.
   - `REQ03B-RR-P2-03`: `_main_rerun` 재개 시 기존 `registered/*.json` 과 `engpot` / 동역학 불일치 시 `resume_mode_mismatch` (rc 2) 중단, `_write_json_atomic` 원자적 쓰기, `_done()` JSON 무결성 검증.
   - `REQ03B-RR-P2-04`: 고정 2 MPa 유지 + `lateral_reg == "N/A"` 일 때도 `lateral_sensitivity` 5 키 채워 출력.
   - `REQ03B-RR-P3-01` (`SELF-230`): `ibb_block.txt` 에 `sinfo` fail-closed · `watch -n 30` · `fixture_no_engpot/` 묶음 · `do_status` §8 요약 · `do_job` `chk_code`/`-h`/`node_env.json` · Windows `--check` 이식.
   - `REQ03B-RR-P3-02` · `P3-03` · `P3-04`: `separation_reg` 에 `step <= n_steps` 가드, `dt_pin_check.json` 에 `fluct_diff` / `fluct_bitwise_equal` (보고 전용) 추가, `ResourceWarning` 0.
   - 새 `ibb_block.txt`: `183,444 B` · md5 f58564667b79148cee689900247f5b54 · sha256 14f0d3ccb2ae56f9042cc8e68d6da2f6887b3e7bba117597c2294f31d8141d0f.
3. **검증 (직접 실행)**:
   - Windows · WSL Linux `make_req03b_rerun_ibb_block.py --check`: 2/2 `OK block in sync`.
   - `-W default` 단위 시험: 러너 **39/39 OK** · 블록 **11/11 OK** · 매핑 **6/6 OK** (경고 0).
   - 54 런 `d94c55861` 대조 (실 G-O 기하 4 종 · 값 열람 0): 기본 모드 `deck=54/54 · data=54/54 · argv=54/54` 바이트 일치; 재실행 모드 (`engpot=True/False`) 54/54 기록 5 줄 + `-log log.lammps` + `-in in.pellet` 만 차이.
   - 실 `lmp_serial` (sha256 228499ff…) 245 구 문법 점검:
     - `with_engpot=True` → `status="technical_failure"`, `reason="engpot_pbc_corrupt"`, `engpot_step0_max_fJ=1.353e9`, `trace_pe_step0_fJ=0.0`, `eeff_window="ok"`, `lateral_reg="ok"`.
     - `with_engpot=False` → `status="ok"`, `eeff_window="ok"` (`n_points=8`, `E_eff_H_eff=12.235 GPa`), `lateral_reg="ok"` (`steps_checked=4`), `lateral_sensitivity` 5 키 채움.
     - `with_engpot=False` 기록 줄 유/무 동역학 대조 → `trace.txt` · `bond.dump` · `pos.dump` **3/3 바이트 일치**.
4. **등록 v2 + 좁은 재확인 요청 (`<<sha:wad-b: amend registration v2>>`)**:
   - `docs/reviews/req03b_rerun_registration_20261209.md` 결과 전 개정 v2 (§1–§14).
   - `docs/reviews/agy_req03b_rr2_request_20261209.md` (`REQ03B-RR2-1209`).

---

## 2. 원장에 넣을 것 (일요일 Claude 본 반입 시 반영 · 공유 기록은 건드리지 않음)

- `REQ03B-RR-P1-01` (P1 · HOLD): **`claimed_fixed`** — 커밋 `<<sha:wad-b: close REQ03B-RR-P1-01>>` · `<<sha:wad-b: amend registration v2>>` (안 A · 실 `lmp_serial` 문법 점검 `pbc_corrupt` 차단 + `fixture_no_engpot` 통과 + `pe_release_only` 검증 완료; `REQ03B-RR2-1209` 좁은 재확인 뒤 `verified` 승격 검토).
- `REQ03B-RR-P2-01` · `SELF-229` (P2): **`claimed_fixed`** — 같은 커밋 (`all_zero` 거부 + `eeff_window`/`lateral_reg` 실 바이너리 통과).
- `REQ03B-RR-P2-02` (P2): **`claimed_fixed`** — 같은 커밋 (상대경로 `-in` + `_sanitize_error` + `do_bundle` 원 파일 제외).
- `REQ03B-RR-P2-03` (P2): **`claimed_fixed`** — 같은 커밋 (`resume_mode_mismatch` 중단 + `_write_json_atomic` + `_done()` 파싱 검증).
- `REQ03B-RR-P2-04` (P2): **`claimed_fixed`** — 같은 커밋 (`lateral_sensitivity` N/A 시 채움 + 등록 §3-2 `3–7` · `8.333 GPa` 절벽 명시 · Q4 2 MPa 유지).
- `REQ03B-RR-P3-01` · `SELF-230` (P3): **`claimed_fixed`** — 같은 커밋 (`sinfo` · `watch -n 30` · `fixture_no_engpot/` · `do_status` · `do_job` · Windows `--check`).
- `REQ03B-RR-P3-02` (P3): **`claimed_fixed`** — 같은 커밋 (`separation_reg` `step <= n_steps` + 등록 v2 문구 정정).
- `REQ03B-RR-P3-03` (P3): **부분 `claimed_fixed`** — 코드 `fluct_diff` 및 등록 §12 보강 완료; **`findings.json` 내 `RQ3BX-P101..P302` · `REQ3-03` · `REQ3-06` 의 죽은 체리픽 전 커밋 해시 (`bb05dad6e` · `0e8f9b6ea` · `6c4be25de` → `b080d1049` · `af8d55e77` · `caa35ec51`) 정정은 Claude 일요일 반입 시 직접 수행**.
- `REQ03B-RR-P3-04` (P3): **`claimed_fixed`** — 커밋 `<<sha:wad-b: add tests-first>>` (39+11 시험 보강 · `ResourceWarning` 0).
- `RQ3BX-P101..P302` · `REQ3-03` · `REQ3-06`: 코드·등록 준비 완료 (원장 `open` 유지 · 1저자 GO 뒤 `ibb` 54+2 실행 결과 반입 후 닫음).
