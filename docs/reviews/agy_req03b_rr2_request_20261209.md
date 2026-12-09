# [agy 좁은 재확인 요청] REQ03B-RR2-1209 — REQ03B-RR-1209 (HOLD · P1-01 안 A + P2/P3) 처분 · v2 등록 · 재빌드 ibb 블록 (2026-12-09)

- **요청 ID**: `REQ03B-RR2-1209` · **받는 쪽**: agy 반박 창 (독립 · 좁은 재확인) · **결과 0 건** (54+2 본 런 0 · 서버 접속 0).
- **리뷰 바탕**: `agy/handoff-1209` (바탕 핀 afd05b6315a028ad68cbb7a9ecd34b26ff18227c) · 실무 누적 ZIP `AGY_HANDOFF-1209_practice_02.zip` (1저자가 반박 창에 전달 · 패치 `git am --3way` 로 올린 뒤 확인).
- **독립성 한정**: 이번 고침 (시험 먼저 · 러너 · 블록 · 등록 v2) 은 agy 실무 창 (`agy/handoff-1209`) 이, 앞선 HOLD 판정 `REQ03B-RR-1209` 와 이번 좁은 재확인은 agy 다른 창 (반박 창) 이 맡는다 — 같은 앱이지만 별도 독립 창 · Antigravity 판정 · Codex verified 아님 (원장 표지 `agy`). 판정문 첫머리에 이 한정을 적어 달라.
- **앞선 판정 및 1저자 결정**: `docs/reviews/agy_review_req03b_rr_20261209.md` (HOLD · 새 P1 1 `REQ03B-RR-P1-01` · P2 4 · P3 4) → 1저자 12-09 *"권고대로"* 로 **안 A** (`with_engpot=False` Q3 자동 폴백 + `G_GB_reg_reason = upstream_single_pbc_bug` + `compute pe` 기반 `E_release_from_pe_fJ`) 및 P2/P3 일괄 보강 + 고정 2 MPa 유지 비준.
- **범위**: 좁은 재확인 (`REQ03B-RR-1209` 에서 열린 P1 1 + P2 4 + P3 4 + `SELF-229` + `SELF-230` 이 빠짐없이 닫혔는지, 그리고 이번 고침이 기존에 통과한 Q1 54/54 기본 모드 바이트 일치 · Q2 동역학 불변 · Q4 횡 QC · Q6 일 · Q8 dt 핀을 깨지 않았는지 확인).
- **열지 말 것 (맹검 유지)**: 12-07 54 런의 팔별 강도 · 에너지 · 탄성 값 · 요약 중앙값 · 쌍 비 · `docs/data/req03_trackb_pellet_20261207/README.md` · `W_ad` 23 런 재확정 ③ 판정 지표 · Rint σ (`verdict_results.json`). 값 없이 셀 수 있는 것 (같음/다름 수 · 불 값 · sha256 · 칸 이름) 과 245 구 문법 점검 런만 사용한다.

---

## 1. 볼 파일 (고친 판)

| 파일 | sha256 | 역할 |
|---|---|---|
| `scripts/req03_trackb_pellet_runner.py` | e28abed0f3db94354dd0bd57ee64b8032a8c6a43c3ca2f3ea3bad3e0f5c7a2f4 | P1-01 안 A + P2-01..04 + P3-02..03 고침 |
| `scripts/make_req03b_rerun_ibb_block.py` | 804f74828b7dfbac0ac40b046fdc06c45d67e0db4aced9796ea54efc168a1100 | P2-02 + P3-01 (`SELF-230`) + Windows `--check` |
| `docs/reviews/req03b_rerun_20261209/ibb_block.txt` | 14f0d3ccb2ae56f9042cc8e68d6da2f6887b3e7bba117597c2294f31d8141d0f (md5 f58564667b79148cee689900247f5b54 · 183,444 B) | 재빌드 ibb cpu-60 실행 블록 |
| `scripts/test_req03b_rerun_runner.py` | (커밋 `<<sha:wad-b: add tests-first>>`) | 시험 먼저 39 시험 (고치기 전 7 실패 → 고친 뒤 39/39 · 경고 0) |
| `scripts/test_req03b_rerun_ibb_block.py` | (커밋 `<<sha:wad-b: add tests-first>>`) | 시험 먼저 11 시험 (고치기 전 4 실패 → 고친 뒤 11/11 · 경고 0) |
| `docs/reviews/req03b_rerun_registration_20261209.md` | (커밋 `<<sha:wad-b: amend registration v2>>`) | 결과 전 개정 v2 (§1–§14) |

- 고정 외부 입력 (변동 없음): `lmp_serial` sha256 228499ff3f0e7efa6c12d0d0a7026bcd087cb0adb643d4549e89235969e6bb67 · `AGY_REQ03B-TRACES-1208.zip` sha256 0d66f1cc509561d263e165d12f8be0ebbbb78b8a6aa7c0d263d9f218c9a065d7.

---

## 2. 실무 쪽 검증 요약 (직접 실행)

1. `python scripts/make_req03b_rerun_ibb_block.py --check` → Windows · WSL Linux 모두 `OK block in sync` (`RC = 0`, 경고 0).
2. `-W default` 시험 3 종 (WSL Python 3.11.18 · NumPy 2.4.6): `test_req03b_rerun_runner.py --selftest` **39/39 OK** (고치기 전 7 실패 확인), `test_req03b_rerun_ibb_block.py --selftest` **11/11 OK** (고치기 전 4 실패 확인), `test_req03_trackb.py` **6/6 OK**, `ResourceWarning` 0 건.
3. 실 `lmp_serial` (sha256 228499ff…) 245 구 문법 점검 (`rate_scale=35.0`, `E_GPa=44.12`):
   - `with_engpot=True` → `status="technical_failure"`, `reason="engpot_pbc_corrupt"`, `engpot_status="pbc_corrupt"`, `engpot_step0_max_fJ=1.353e9`, `engpot_step0_sum_fJ=9.470e10`, `trace_pe_step0_fJ=0.0`, `eeff_window_status="ok"`, `lateral_reg_status="ok"`.
   - `with_engpot=False` → `status="ok"`, `engpot_status="missing"`, `eeff_window_status="ok"` (`n_points=8`, `E_eff_H_eff=12.235 GPa`), `lateral_reg_status="ok"` (`steps_checked=4`), `lateral_sensitivity` 5 키 전부 채워짐.
   - `with_engpot=False` 기록 줄 5 개 유/무 동역학 대조 → `trace.txt` · `bond.dump` · `pos.dump` **3/3 바이트 완전 일치**.
4. 54 런 `d94c55861` 회귀 대조 (ZIP 실 기하 4 종 · 값 열람 0): 기본 모드 `deck=54/54 · data=54/54 · argv=54/54` 바이트 완전 일치; 재실행 모드 (`with_engpot=True/False`) 54/54 기록 줄 5 개 + `-log log.lammps` + 상대경로 `-in in.pellet` 만 차이.

---

## 3. 좁은 재확인 질문 (R1–R8)

1. **R1 (`REQ03B-RR-P1-01` 안 A · 실 `lmp_serial` 재현)**:
   - 실 `lmp_serial` (`228499ff…`) 로 `run_grammar_fixture(..., with_engpot=True)` 가 `engpot_pbc_corrupt` 로 fail-closed 중단하고, `with_engpot=False` 가 `status="ok"` + `eeff_window="ok"` + `lateral_reg="ok"` 로 통과하는지 직접 재현.
   - `_main_rerun` 의 Q3 자동 폴백이 `with_engpot=False`, `engpot_omitted_reason="upstream_single_pbc_bug"` 를 54+2 스펙과 `RERUN_DONE.json` 에 전달하고, `ledger_reg` 가 `status="pe_release_only"` 로 `E_release_from_pe_fJ = W_ext − ΔKE − ΔPE` 를 정확히 계산하는지 (특히 4 입자/245 구 `zeta=0` 기준) 확인.
2. **R2 (`REQ03B-RR-P2-01` · `SELF-229` · `M6`)**:
   - `run_grammar_fixture` 가 `all_zero` · `pbc_corrupt` · `nonfinite` · `missing` 및 `eeff_window`/`lateral_reg != "ok"` 를 모두 거부하고, 변이 `M6` (`all_zero` 통과 허용) 이 이제 시험에서 잡히는지 확인.
3. **R3 (`REQ03B-RR-P2-02` 경로 유출 차단)**:
   - 재실행 모드 (`run_single_pellet_arm`, `run_dt_energy_precheck`, `run_grammar_fixture`) 가 상대경로 `-in` 을 쓰고, 실패 시 `grammar_fixture_result.json` 및 `*.failed.json` 에 서버 절대경로가 남지 않으며, `do_bundle` 이 `fixture*/raw` 원 파일 대신 `SHA256SUMS` · `lateral_rows.csv` 만 묶는지 확인.
4. **R4 (`REQ03B-RR-P2-03` 재개 안전 · 원자적 쓰기)**:
   - 혼합 `engpot` 또는 동역학 모드 재개 시 `resume_mode_mismatch` (rc 2) 로 fail-closed 중단하고, 반쯤 쓰인(truncated) `<rid>.json` / `registered/<rid>.json` 을 `_done()` 이 거부·재실행하며, 원자적 쓰기(`_write_json_atomic`) 가 정상인지 확인.
5. **R5 (`REQ03B-RR-P2-04` · `P3-02` · `P3-03`)**:
   - `lateral_reg == "N/A"` 일 때도 `lateral_sensitivity` 5 키가 채워지는지, `separation_reg` 에 `step <= n_steps` 가드가 제하 구간 분리를 배제하는지, `dt_pin_check.json` 에 `fluct_diff` · `fluct_bitwise_equal` (보고 전용) 이 기록되는지 확인.
6. **R6 (`REQ03B-RR-P3-01` · `SELF-230` · `ibb_block.txt`)**:
   - `ibb_block.txt` 에 `sinfo` fail-closed · `watch -n 30` 감시 줄 · `do_bundle` 의 `fixture_no_engpot/` 포함 · `do_status` 의 §8 항목 요약 · `do_job` 의 `chk_code` / `-h` / `node_env.json` (절대경로 0) · Windows/Linux `--check` 가 모두 정상인지 확인.
7. **R7 (비회귀 · 54/54 기본 모드 & 동역학 불변)**:
   - 기본 모드 `d94c55861` 대비 54/54 (`in.pellet`, `pellet.data`, `argv`) 바이트 일치가 유지되고, `with_engpot=False` 실 `lmp_serial` 245 구 동역학 3/3 바이트 일치가 유지되는지 확인.
8. **R8 (등록 v2 문서 정합 · GO 판정)**:
   - `docs/reviews/req03b_rerun_registration_20261209.md` v2 가 §1–§14 전체에서 코드·블록과 어긋남이 없는지, 1 단계 `ibb` 실행 GO 를 막을 새 P1 이 남아 있지 않은지 최종 판정 (`GO` / `조건부 GO` / `HOLD`). (참고: `findings.json` 죽은 해시 정정 `P3-03` 은 공유 기록 수정 금지 규칙에 따라 일요일 Claude 본 반입 몫으로 쪽지에 넘겼음.)

---

## 4. 돌려받을 산출물

- 판정문: `docs/reviews/agy_review_req03b_rr2_20261209.md` (첫머리 독립성 한정 · 근거 표지 `[직접 재현]`/`[원자료 대조]`/`[추론]`/`[미확인]`).
- 증거: `docs/reviews/agy_req03b_rr2_evidence_20261209/` (재현 스크립트 + 결정적 출력).
- 인계 ZIP: `AGY_REQ03B-RR2-1209_review.zip` (패치 · `PATCH_IDS.txt` · `files/` · `SHA256SUMS.txt` · `HANDOFF_NOTE.md` · GitHub push 없음).
