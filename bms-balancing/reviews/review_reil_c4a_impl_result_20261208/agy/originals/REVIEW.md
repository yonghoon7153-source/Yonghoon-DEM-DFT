[AGY 독립 리뷰] REIL-C4A-IMPL-RESULT — ACCEPT_IF · 추론 최상(XHigh)

# AGY 독립 반박 리뷰 — `REIL-C4A-IMPL-RESULT`

- **요청 ID:** `REIL-C4A-IMPL-RESULT` (REIL C4-A 구현 · 무자료 시험 결과 검토 — 정적 · 기록 대조)
- **검토 대상:** 브랜치 `claude/14-gate-code-review-9qkx05` · 커밋 `ede0168ec15e74263f500a6406f3073be8eda32d`
- **주요 대상 식별 (`원자료 대조`):**
  - 결과 보고서 `bms-balancing/docs/REIL_C4A_IMPL_RESULT_20261208.md` (20,799 B · `193a4cba801268ddb71e6353a44d4fdea30b83d9ad41bf8c41b6540f5298fde8`)
  - 증거 트리 `bms-balancing/evidence/reil_c4a_impl_20261208/` (git tree `2f6ba6d9e961098d977eb5fe53005caac1f001ff` · 244 파일 · 3,158,369 B)
  - 봉인 목록 `d/sources/SOURCES_A.json` (1,351 B · `a2f7169e5b3eb789d20b8b9878bd776826d87f83fa1b45c512f70ce3d3c5953e`, 7 파일) · `d/sources/SOURCES_A_FRAME.json` (1,070 B · `bf873b2d158de2fa224fe4b06bb9734ae54ea16c42db027e5e02999082404278`, 4 파일)
  - 구현 확정 신원 `c/IMPL_FINAL.json` (4,950 B · `0c315fe807129cceae2a2fa8245fef14edd8c87242ec34e2580a1902709f1e3b` · 커밋 `1896b42`)
  - 전체 파일 식별 표: `evidence/TARGET_IDENTITIES.json` · 독립 교차검증 기록: `evidence/RESULT_CROSSCHECK.md`
- **독립성 고지:** 본 검토는 대상 커밋 `ede0168ec15e74263f500a6406f3073be8eda32d`, 그 선조인 `b0` 봉인 커밋 `204caeab6e90cbad725b881940b5ca32cf92be31` (`IMPL_FINAL` 커밋 `1896b42` 와의 차이 확인 포함), 그리고 원장 `docs/REIL_PREREQUISITES_STATUS_20261004.md` §135 · §148–§158 만을 격리된 읽기 전용 bare mirror (`/tmp/agy_ro_ede0168e.git`, 로컬 저장소 사본 무변경) 에서 추출해 독립 수행했습니다. `VERDICT.json` 칸 일관성 확인을 위해 AGY 자신의 이전 라운드 산출물 (`AGY_REIL-C4ENV-RESEAL-RESULT_review/VERDICT.json`) 만 참고했습니다. `ede0168e` 이후 커밋, 이번 라운드 Codex 판정문, 메인 Claude 통합 초안은 전혀 찾거나 열지 않았습니다. 제공된 코드·시험·계수기·판정 도구·RES-IF1 확인 도구는 일절 실행하거나 import 하지 않았습니다 (`NOT_RUN`).

---

## ① 판정과 수용 범위

- **판정:** **`ACCEPT_IF`** (구현 코드 결함 차단 `IMR-B*` **0 건** · 실행 요청서 작성 전 **문서 정정 조건 1 건 `IMR-IF1`** 반영 시 수용)
- **수용 범위 (기능 결과 · 절차 준수 · 전달 완결성 분리 판정):**
  1. **구현 정합성 (정적 검토 기준):** `scripts/reil_c4a_run.py` (`90319a15…`) · `scripts/reil_c4_h.py` (`7c614cd1…`) · `scripts/reil_c4a_launch.py` (`69f996ae…`) · `OUTER`/`JUDGE`/`END_WRITER` v3 초안 (`609dbc46…` · `7ba6551e…` · `bfe8c3f3…`) 및 `scripts/reil_c4a_env_gate.py` (`ad0e38d5…`) 는 요청서 v4 §3 I1–I5 와 환경 결속 정정 기록 (RES-IF1 포함), §2 고침 묶음 10 건을 fail-closed 원칙으로 충실히 구현했으며, 차단 기준 (a)–(e) 에 해당하는 코드 결함을 발견하지 못했습니다.
  2. **절차 준수 및 제출 기록 정합성 (`원자료 대조` · 재실행 `NOT_RUN`):** `a → b0 → (폰트 캐시) → b1 → b2 → c → d → (post_d)` 전 단계의 `BOOTSTRAP_A` · `IMPL_FINAL` · `CALLS_{COLLECT,RED,GREEN}_A` · 131 개 ledger jsonl (`b2` 41 + `c` 90) · v4 §7 d sha 사슬 14 지점 · RES-IF1 확인 4 회 (`pre_b1`~`post_d`) · 시간 순서 · `END_RECORD_A` 참조 22 건 · 결과 보고서 인용 SHA 37 건에서 **어긋남 0 건**을 확인했습니다. 단 본 리뷰는 정적·기록 대조에 한정되며 제출 로그의 PASS 를 리뷰어의 재시험 PASS 로 간주하지 않습니다.
  3. **전달·계약 경계 (`ACCEPT_IF` 사유):** `SOURCES_A.json` (`a2f7169e…`, 7 파일) 과 `SOURCES_A_FRAME.json` (`bf873b2d…`, 4 파일) 은 GREEN 이 시험한 바이트 (`IMPL_FINAL.json`) 와 100% 일치하지만, Q5 가 제안한 *"FRAME 에 wrapper 를 더하는 일은 실행 요청 단계에서"* 는 현재 3 개 파일 (`reil_c4a_launch.py` · `OUTER_v3` · `JUDGE_v3`) 에 4 파일 완전 일치로 하드코딩된 `FRAME_RELPATHS` 와 정면 충돌합니다. **`IMR-IF1`** 으로 이 계약을 실행 요청서 작성 전에 확정하면 (안 A: E1 인라인 셸 선례 채택 시 **코드 수정 0 · 재시험 0**), 본 구현 결과와 두 봉인 목록 (`a2f7169e…`, `bf873b2d…`) 을 정본으로 수용합니다.
  4. **수용 범위 밖:** 본 `ACCEPT_IF` 는 구현·무자료 시험 결과에 대한 조건부 수용이며, **실행 요청서 승인 · 실자료 `run-a` 실행 승인 · C4-B 승인 · U2/U4/U5 채택이 아닙니다.**

### 질문 Q1–Q8 회신 (결론 선행 · 근거 · 제한)

- **Q1.** **예 (수용 — 단 `SOURCES_A_FRAME` 4 파일 대 `wrapper` 계약은 `IMR-IF1` 로 실행 요청 전 확정 필요).**
  - *근거 (`원자료 대조 · 정적 추론`):* I1–I5 구현 6 파일과 `reil_c4a_env_gate.py` 의 전체 원문 대조 및 AST 상수 교차검증에서 v4 §3 · 정정 기록 (RES-IF1) · §2 고침 10 건 (R-A~R-F, L-A~L-B, D1, D2) 이 모두 반영되어 있음을 확인했습니다. §6 의 네 결정 모두 타당합니다: (1) 12 파일 기록 집합 (`STORE_A.json` · `SUPERVISOR_A.jsonl` + `RECORD_FILES_A` 10 개, `END_RECORD.json` 마지막 쓰기) 은 `run.py` 와 `JUDGE_v3` `RUN_FILES_A` 가 정확히 일치하고 wave 0 예외도 정합합니다; (2) 확인 ① 규칙 (R-B: `_DISK_SAMPLE_HEAD = "디스크 표본:"` = `reil_c4_monitor.py:329` 일치 + `samples["disk"]` 전수 검사 → P6 실패 → 유효성 `false` · 인계 0, 최초 사유 유지) 은 v4 §5-1 의 fail-closed 요구에 부합합니다; (3) D2 (`StopRule_A` 내부 예외 `errors` → `RunnerA.record()["ok"] = False`) 는 침묵 통과를 막는 필수 보강입니다; (4) `check_arrays_a` 의 4 개 `.npy` ↔ 새 C6 `MANIFEST.json` (`44e7900e…`) 직접 대조 (+ 옛 `ARRAYS.json` `c6_manifest_sha256` `4f120948…` 기록 보존) 은 독립 대조에서 4 개 `.npy` 가 신·구 C6 MANIFEST 모두와 바이트 동일함을 확인했으므로 b0 F1 을 무결하게 해소합니다.
  - *제한:* `JUDGE_v3` 의 방어 심화 관찰은 `IMR-N1`, `FRAME`/`wrapper` 계약은 `IMR-IF1` 로 구분합니다.

- **Q2.** **예 (제출된 정적·기록 증거 기준 v4 §7 c · d 조건을 모두 만족 — 단 리뷰어 재실행 금지로 `NOT_RUN`).**
  - *근거 (`원자료 대조`):* `c/calls/CALLS_GREEN_A.json` (`c7cff8fb…`) · 90 개 `c/calls/ledger/*.jsonl` · `c/run.json` · `c/stdout.log` · `c/stderr.log` · `c/judge.json` (`a353454f…`) · `c/mutation_judge_c.json` (`3e65389d…`) · `d/END_RECORD_A.json` (`48fe4e9a…`) 을 독립 stdlib 스크립트로 전수 대조한 결과 어긋남 0 건입니다: `rc 0` · `timed_out false` · `120.638 s` · `items == NODEIDS_A` (352 개, 동일 순서) · 352/352 `setup/call/teardown` 전부 `passed` · 실패 0 · `c4a` 사유 0 · `collect.errors []` · `collect.skips ["tests/test_reil_c4e1_runner.py"]` 만 · `stdout.log` 끝줄 `352 passed, 1 skipped in 118.51s (0:01:58)` · 90 개 ledger SHA·줄 수 100% 일치 · 차단 0 · `aseq` 공백 0 · 모든 버킷 `reserved ≤ ALLOW_A` (`K1=17, K2=3, K3=388, K4=15, K5=28, K6=275, K7=0`) · `alias_audit []` · `pre_configure_blocks []` · `stopped None` · `not_run []` · 미종료 1 건은 `EXPECT_A` 와 일치하는 T16c SIGKILL 자체 검증(`K1=1`) · 자체 검증 42/42 기대 계수 일치 · `fix_outcome/c4a_green.nsga2_synthetic_outcome.json` (`1f259a52…`) 생성 · 판정 변이 16/16 포착 · v4 §7 d sha 사슬 14 지점 (`BOOTSTRAP_A` ⑤ `dd58887f…` / ⑦ `2433a8cd…` → `B1_RECORD_A` → `NODEIDS_A` `fe85bd73…` → `ALLOW_A` `414750f0…` → `b2`/`c` 인자 및 `CALLS` 머리 → `END_RECORD_A`) 전부 일치 · `END_RECORD_A` 참조 해시 22 건 전부 일치 · `validity.valid = true`.
  - *제한:* 제출 기록의 무결성 확인이며 리뷰어의 재실행 PASS 가 아닙니다 (`NOT_RUN`).

- **Q3.** **예 — 타당합니다.**
  - *근거 (`원자료 대조`):* `b2/judge_try1_fnmatch_bug.json` 의 실패 2 줄은 `T16j ...[*]` 매개 패턴을 `fnmatch` 가 리터럴 문자 집합으로 해석해 21 개 매개 nodeid 를 찾지 못한 판정 도구 버그입니다. 독립 stdlib 스크립트로 `b2/calls/CALLS_RED_A.json` · 41 개 ledger · `b2/stdout.log` · `b0/EXPECT_A.json` · `b0` (`204caea`) 6 개 골격 파일 AST 를 직접 재대조한 결과, 자체 검증 42/42 (T16j 21 개 포함) 전부 `passed` + 기대 계수 일치, 대상 91/91 전부 b0 골격의 정확한 AST `qualname` · `raise NotImplementedError("...")` 줄 · 메시지 일치 + 호출 시도 0 (`91 failed, 42 passed`), 차단 0 · `aseq` 공백 0 으로 확인되었습니다. b2 를 재실행하지 않아 `재시도 0` 과 원시 기록을 보존하고, 1 차 실패 기록을 남긴 채 더 엄격한 2 차 도구 (`judge_b2_try2.py` — 명시 `nodeids` + b0 AST `qualname`/`raise` 문 + 변이 16/16, 특히 M08) 로 판정한 처분은 적절합니다.

- **Q4.** **조건부 예 — `rss_gap` 5.0 s · `disk_gap` 15.0 s 는 그대로 묶어도 되며, `MAX_CALLS["phase_a"]` 5 도 1저자가 U2 에서 v4 §8 의 10 h / 28,800 s 단계 여유안을 채택하는 전제하에 그대로 묶어도 됩니다.**
  - *근거 (`원자료 대조 · 정적 추론`):* `rss_gap = 5.0`, `disk_gap = 15.0` 은 `reil_c4_monitor.py:249-250` 이 요구하는 필수 키이며 E 선례 (`reil_c4e_run.py:78-79`) 와 동일하고 `reil_c4a_run.py` 와 `reil_c4a_launch.py` 의 `LIMITS_A` 가 AST 대조에서 완전 일치합니다. `MAX_CALLS["phase_a"] = 5` 는 `OUTER_v3` `SLICE_S_A (6,600) × 5 = 33,000 ≥ ALLOW_S["phase_a"] (28,800) + START_WAIT_S (60) = 28,860` 을 만족하는 최소 정수입니다 (4 회 = 26,400 < 28,860).
  - *제한:* U2 는 미채택 상태이므로, 1저자가 다른 단계 시간안을 선택하면 `TIMES_S` · `ALLOW_S["phase_a"]` · `TOTAL_S_A` · `MAX_CALLS["phase_a"]` 가 연동 변경되어 구현 수정·재시험·재봉인이 필요합니다 (`IMR-N2`).

- **Q5.** **앞부분은 조건부 예, 뒷부분은 아니요 (`IMR-IF1` 조건).**
  - *근거 (`원자료 대조 · 정적 추론`):* `SOURCES_A.json` (`a2f7169e…`, 7 파일) 과 `SOURCES_A_FRAME.json` (`bf873b2d…`, 4 파일) 은 모두 `c/IMPL_FINAL.json` (`0c315fe8…`) 및 현재 `ede0168e` 디스크 바이트와 100% 일치하므로 정본으로 받을 수 있습니다. 그러나 **`reil_c4a_launch.py:77-78,230-232,832-839` · `OUTER_DRAFT_v3:82-83,237-238` · `JUDGE_DRAFT_v3:94-95,314` 세 파일 모두 `FRAME_RELPATHS` 를 정확히 4 파일로 하드코딩하고 `sorted(files) == sorted(FRAME_RELPATHS)` 완전 일치를 강제**하고 있습니다 (`reil_c4a_launch.py:73` 주석: `"wrapper 는 파일이 없다 (E1 의 선례 = 띄우는 셸 줄) · 넷 그대로"`). 따라서 실행 요청 단계에서 `SOURCES_A_FRAME.json` 에 5 번째 `wrapper` 파일을 더하면 세 대조기 모두가 시작을 거부하며, 반대로 `FRAME_RELPATHS` 를 고치면 GREEN 이 시험한 바이트 (`IMPL_FINAL.json`) 와 달라져 차단 기준 (d) 에 걸립니다. 실행 요청 전에 `IMR-IF1` 로 (안 A: 4 파일 `bf873b2d…` 확정 + E1 셸 호출/`00_overall.json` 절차 문서화, 코드 변경 0) 또는 (안 B: 별도 `wrapper` 파일 추가 시 `FRAME_RELPATHS` 수정 + RED→GREEN→`seal-sources-a` 재봉인) 중 하나를 고정해야 합니다.

- **Q6.** **예 — 세 항목 모두 받아들입니다.**
  - *근거 (`원자료 대조`):* (1) **A7 (`selfcheck_script_d`)**: `tests/test_c4a_callcount.py` AST `SCRIPT_D` (198 B, `ae276e0e…`) = `b0/ALLOW_A_TABLE.json` `programs.selfcheck_script_d` 이며 T16d 양성 격리 자식 시험 1 건에 한정되고 원장 §152 에서 1저자 수용되었습니다; (2) **폰트 캐시 단계 (`mpl_cache/`)**: `mpl_cache/run.json` 상 `rc 0`, `5.748 s`, `-I -B` 로 봉인 venv 밖 `SP/c4a_mplconfig_20261208/fontlist-v3.11.0.json` (73,482 B, `92b1f12d…`) 만 생성, 저장소·실자료 쓰기 0, 원장 §154 승인, 직후 `gates/pre_b1.json` 에서 venv·`pytest_t` 미등재 `0/0` 확인; (3) **사후 RES-IF1 확인 (`gates/post_d.json`, `9060feb0…`)**: `rc 0`, 8/8 확인 ok, `7657` 행, `0/0` 미등재로 GREEN 및 봉인 뒤에도 venv 가 무손상임을 보강하는 읽기 전용 추가 검증입니다.

- **Q7.** **구현 코드 자체를 고쳐야 하는 차단 결함 (`IMR-B*`, 기준 (a)–(e)) 은 0 건입니다. 다만 §7 L119–120 의 `FRAME 은 넷 (wrapper 미포함)` / `00_overall.json` 항목은 Q5 와 맞물려 실행 요청 전 조건부 수용 조건 (`IMR-IF1`) 으로 확정해야 합니다.**
  - *근거 (`원자료 대조 · 정적 추론`):* §7 의 나머지 항목들은 모두 fail-closed 이거나 E 선례·v4 허용 범위 내로 기준 (a)–(e) 에 해당하지 않습니다 (`IMR-N1`~`IMR-N3`).

- **Q8.** **예 — 차단 대신 조건부 수용 (`ACCEPT_IF`) 으로 회신합니다.**
  - *고칠 것 · 확인 방법:* 유일한 조건인 **`IMR-IF1`** 은 (안 A: E1 인라인 셸 선례 채택 시) 구현 코드 수정·재시험 없이 **문서 정정 기록 (또는 원장 결정) 1 회**로 실행 요청 전에 반영할 수 있습니다. 확인 방법은 (안 A) 정정 기록/원장 1 건 커밋 및 실행 요청서의 `c4a-binding.sources_a_frame` 가 4 파일 `bf873b2d…` 를 그대로 묶고 `00_overall.json` 생성·복사본 절차를 명시했는지 대조, (안 B: 별도 `wrapper` 파일을 `SOURCES_A_FRAME` 에 넣을 경우) `FRAME_RELPATHS` 수정 후 v4 §7 RED → GREEN 1 회 → `seal-sources-a` 새 증거 검토입니다.

---

## ② 차단 지적과 최소 정정 (및 조건부 수용 조건)

- **하드 구현 차단 지적 (`IMR-B*`):** **0 건** (기준 (a)–(e) 위반 코드·기록 결함 없음).
- **조건부 수용 (`ACCEPT_IF`) 조건 1 건:**

### `IMR-IF1` — `SOURCES_A_FRAME` (4 파일 `bf873b2d…`) 대 v4 §4-1 `wrapper` 계약 미확정 (`ACCEPT_IF` 실행 요청 전 문서 정정 1 회 조건)
- **관련 항목 · 질문 ID:** `Q5`, `Q7`, `Q8` · `docs/REIL_C4A_IMPL_RESULT_20261208.md` §7 L119–121, §8 L140–141, §9 Q5
- **근거 위치:** `scripts/reil_c4a_launch.py:73,77-78,230-232,832-839`, `docs/REIL_C4A_OUTER_DRAFT_v3_20261208.py.txt:82-83,237-238`, `docs/REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt:94-95,314`, `scripts/reil_c4a_run.py:500`
- **발생 조건:** 실행 요청 단계에서 Q5 문안대로 `SOURCES_A_FRAME.json` 에 5 번째 `wrapper` 파일을 추가하려 할 때.
- **근거 수준:** `원자료 대조 · 정적 추론`
- **차단 여부:** `blocking: false` (구현 코드 결함 차단 아님 — `ACCEPT_IF` 실행 요청 전 문서 정정 조건, `severity: P2`)
- **영향:** `reil_c4a_launch.py` · `OUTER_DRAFT_v3` · `JUDGE_DRAFT_v3` 세 파일 모두 `FRAME_RELPATHS` 를 정확히 4 파일로 고정하고 `sorted(files) == sorted(FRAME_RELPATHS)` 를 강제합니다 (`reil_c4a_launch.py:73` 주석: `"wrapper 는 파일이 없다 (E1 의 선례 = 띄우는 셸 줄) · 넷 그대로"`). 실행 요청 단계에서 `SOURCES_A_FRAME.json` 에 5 번째 항목을 더하면 세 대조기가 모두 시작을 거부하고, `FRAME_RELPATHS` 를 고치면 GREEN 이 시험한 바이트 (`IMPL_FINAL.json` `0c315fe8…`) 와 달라져 기준 (d) 를 어기게 됩니다.
- **최소 정정:** 실행 요청서 작성 전에 정정 기록 (또는 원장 결정) 1 회를 커밋하여 둘 중 하나를 명시 고정:
  - **(안 A · 권고 · 코드 수정 0 · 재시험 0):** E1 인라인 셸 선례 (`reil_c4a_launch.py:73`) 를 채택해 `SOURCES_A_FRAME.json` (`bf873b2d…`, 4 파일) 을 정본으로 고정하고, 실행 요청서에 셸 호출 줄이 `00_overall.json` (`kind: "REIL_C4A_OVERALL"`, `section`, `T_a`, `T_end = T_a + 36000`, `R = 1800`, `execution_request`/`sources_a`/`sources_a_frame` `{path, sha256}`) 을 쓰는 절차와 `00_outer.py`/`00_judge.py`/`00_end_writer.py` 복사본 배치 절차를 명시.
  - **(안 B · 별도 `wrapper` 파일을 `SOURCES_A_FRAME` 에 넣기로 결정할 경우):** 실행 요청 단계의 단순 편집이 아니라 구현 정정으로 취급하여 `launch.py` · `OUTER_v3` · `JUDGE_v3` 의 `FRAME_RELPATHS` (및 필요 시 `FRAME_COPIES`/시험) 를 함께 고치고 v4 §7 절차 (RED → GREEN 1 회 → `seal-sources-a`) 를 다시 거쳐 새 `SOURCES_A_FRAME` sha 를 정본으로 확정.
- **종결 조건:** (안 A) 정정 기록/원장 1 회 커밋 + 실행 요청서의 `c4a-binding.sources_a_frame` 가 4 파일 `bf873b2d…` 를 그대로 묶고 `00_overall.json` / 셸 호출 계약을 명시했는지 확인. (안 B) 새 RED → GREEN 1 회 → `seal-sources-a` 증거 검토 완료.

---

## ③ 비차단 지적

### `IMR-N1` — `JUDGE_DRAFT_v3` `phase_a` 양성 `MATCH` 시험 부재 및 단독 방어 심화 여지
- **관련 항목 · 질문 ID:** `Q1`, `Q7` · `docs/REIL_C4A_IMPL_RESULT_20261208.md` §7 L133
- **근거 위치:** `docs/REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt:560-571,580-586,589-606`, `tests/test_reil_c4a.py` (T15)
- **발생 조건:** 봉인된 `run-a` (`90319a15…`) + `launcher_a` (`69f996ae…`) 조합에서는 무효 실행이 `run-a` `rc=2` → `launcher_a` `stage.complete=False` / `handoff_allowed=False` 로 연쇄 차단되므로 fail-open 이 발생하지 않으나, 상류 기록이 단독 손상된 가상 시나리오에서 발생.
- **근거 수준:** `원자료 대조 · 정적 추론`
- **차단 여부:** 비차단 (`blocking: false`, `severity: P3`)
- **영향:** (1) 동결된 T15 는 `phase_a` 빈/음성 fixture 만 시험해 양성 `MATCH` 경로는 정적 추론에만 의존; (2) `phase_a.section_unchanged` (`:581-586`) 가 `HEADER.json` 과 `IDENTITY.json` 의 `section_sha256` 을 한 리스트로 평탄화해 한 파일의 키가 통째로 누락되어도 다른 파일이 일치하면 통과; (3) `phase_a.validity_separate` (`:560-562`) 는 `bool` 형만 확인 (`True` 직접 요구 안 함) 하고 `phase_a.post_checks` (`:565-570`) 는 키 스키마만 확인하며 `phase_a.handoff` (`:600`) 는 `STORE_A.json` `events` 대신 `phase_a_complete=True` 를 가정 (`run-a` 기준 `row_integrity_a` + `P5=="WITHIN_900"` 으로 수학적 동치).
- **최소 정정:** 현재 GREEN 바이트는 건드리지 않음. 실자료 `phase_a` 사후 검토 시 `END_RECORD.json` `validity.valid == true`, `HEADER`/`IDENTITY` 양쪽의 `section_sha256`, `STORE_A.json` 완료 기록을 함께 확인하고, 추후 `JUDGE_DRAFT_v3` 개정 기회가 생기면 세 검사와 양성 `MATCH` fixture 를 보강.
- **종결 조건:** 비차단 방어 심화 기록으로 수용.

### `IMR-N2` — 실행 요청서에서 정렬할 운영 결합 3 건 (U2 ↔ 시간 상수 · 실행 전 RES-IF1 · `t_a0 − S0 ≤ 300 s`)
- **관련 항목 · 질문 ID:** `Q4`, `Q7` · `docs/REIL_C4A_IMPL_RESULT_20261208.md` §6 L109–113, §7 L119–121, §8 L140–141
- **근거 위치:** `scripts/reil_c4a_launch.py:46-50`, `scripts/reil_c4a_env_gate.py:31`, `docs/REIL_C4A_OUTER_DRAFT_v3_20261208.py.txt:50,55`
- **발생 조건:** 추후 C4-A 실행 요청서 작성 및 실제 `phase_a` 착수 시.
- **근거 수준:** `원자료 대조 · 정적 추론`
- **차단 여부:** 비차단 (`blocking: false`, `severity: P3`)
- **영향:** (1) `TIMES_S` · `ALLOW_S["phase_a"]=28,800` · `SLICE_S_A=6,600` · `TOTAL_S_A=36,000` · `MAX_CALLS["phase_a"]=5` 는 U2 의 10 h / 28,800 s 안에 연동되어 있어 U2 가 다른 안을 고르면 구현 재봉인이 필요; (2) `SP = /tmp/claude-0/…` 는 VM 재시작에 취약하며 `launcher_a` 는 `reil_c4a_env_gate.py` 를 직접 호출하지 않으므로 실자료 `phase_a` 직전 RES-IF1 읽기 전용 확인 1 회와 `SP/c4e1/data` 연속성 확인을 실행 요청서에 명시해야 함; (3) `t_a0 − S0 ≤ 300 s` (§7 L120) 는 `launcher_a` 가 직접 검사하지 않으므로 사후 검토에서 `outer_start.json` / `launch_epoch.txt` 와 `run/HEADER.json` 을 교차 확인해야 함.
- **최소 정정:** 현재 구현 코드는 변경 없이 두고, 차기 C4-A 실행 요청서의 사전 조건·사후 점검 항목에 세 사항을 명시.
- **종결 조건:** 실행 요청서 작성/검토 단계에서 반영.

### `IMR-N3` — §7 의 기타 경미한 fail-closed 경계 사항 기록 보존
- **관련 항목 · 질문 ID:** `Q1`, `Q7` · `docs/REIL_C4A_IMPL_RESULT_20261208.md` §7 L122–135
- **근거 위치:** `scripts/reil_c4a_run.py:130,1993-1994,2039-2041`, `scripts/reil_c4a_launch.py:57-59`
- **발생 조건:** 후속 도구 연동 및 예외 분류 판독 시.
- **근거 수준:** `원자료 대조 · 정적 추론`
- **차단 여부:** 비차단 (`blocking: false`, `severity: P3`)
- **영향:** (1) `scripts/reil_c6_profile.py` 는 `SOURCES_A` (7 파일) 대신 `launcher_a` `EXTRA_EXECUTED` (`408afc4b…`, E 선례) 로 대조됨; (2) `run-a` JSON 출력에 비표준 `NaN` 토큰이 포함될 수 있음 (`monitor._dump` · Python `json.loads` 와 동일); (3) `prepare_a` 의 예기치 않은 예외도 `C4AStop` (`rc 3`) 으로 매핑되어 의도적 거부 코드와 공유됨 (JSON `stop` 문구로 구별); (4) `RULE_A.json` 은 tick 요약만 보관하고 `publish_store_a` 는 `os.link` 지원 파일시스템을 요구 (미지원 시 fail-closed); (5) `SECTION` 정규식 `^§[0-9]{2,3}$` 은 Python `re` 에서 끝 `\n` 을 허용하나 뒤쪽 `section_text` 에서 fail-closed 거부됨.
- **최소 정정:** 코드 수정 불요; 실행 요청·사후 점검 참고 사항으로 보존.
- **종결 조건:** 비차단 기술 기록으로 수용.

---

## ④ 실제 수행한 검증과 미확인 범위

### 실제 수행한 검증 (`원자료 대조 · 정적 추론`)
1. 격리된 읽기 전용 bare mirror (`/tmp/agy_ro_ede0168e.git`) 에서 `ede0168ec15e74263f500a6406f3073be8eda32d` 및 `b0` (`204caea`) 를 추출해 작업 폴더 밖 임시 스냅샷으로만 검사 (`evidence/reil_c4a_impl_20261208` tree SHA `2f6ba6d9e961098d977eb5fe53005caac1f001ff`, `.gitattributes:319` `-text`, 보호 경로 무변경 확인).
2. 구현 6 파일, `reil_c4a_env_gate.py`, 동결 시험·계수기 3 파일, 참조 모듈 (`reil_c4_monitor.py`, `reil_c4_hb.py`, `reil_c4_e3a.py`, `reil_c5_pilot.py`, `reil_c4e_run.py`, `reil_c4e1_launch.py`), 결과 보고서, v4 요청서, 환경 결속 정정 기록, 원장 §135·§148–§158 전문 정독.
3. 독립 stdlib-only 스크립트 (`bytes`, `json`, `ast`, `hashlib`, `re`, `pathlib`, 대상 코드 import/실행 0) 로 다음 전수 교차검증 수행 — **어긋남 0 건** (상세: `evidence/RESULT_CROSSCHECK.md`, `evidence/TARGET_IDENTITIES.json`):
   - `BOOTSTRAP_A` 14 개 동결 파일·6 개 골격·`IMPL_FINAL`·`SOURCES_A` (7)·`SOURCES_A_FRAME` (4)·보고서 인용 37 개 SHA 일치
   - v4 §7 d sha 사슬 14 지점·`b1`/`b2`/`c` `CALLS_*` 및 131 개 ledger jsonl 전수 파싱·`b2` 91 개 대상의 `b0` AST `qualname`/`raise` 문 재대조·`c` 352/352 통과·`END_RECORD_A` 22 개 참조 해시 검증
   - 6 개 구현 파일 잔여 `NotImplementedError` 0 건·import 그래프·`run.py`/`launch.py`/`OUTER_v3`/`JUDGE_v3`/`END_WRITER_v3` 상수 일치·4 개 `.npy` ↔ 신·구 C6 MANIFEST 직접 일치·`E3A_RUN_FILES` ↔ `05_run.stdout.log` 일치·A7 `SCRIPT_D` AST SHA 일치·`v2` 대 `v3` AST 비교·`env_gate` 4 `PINS` 및 5 개 게이트 기록·시간 순서·비밀 패턴 스캔 (250 파일, 0 건)

### 미확인 범위 (`NOT_RUN` · `NOT_EVALUATED` · `미확인`)
- **`NOT_RUN`:** 제공된 모든 스크립트·시험·계수기·판정 도구·변이 검사·RES-IF1 확인 도구 (`pytest`, `c4a_callcount`, `reil_c4a_*`, `b1`/`b2`/`c`/`d` 도구) 의 실행 및 import 는 정적 검토 규칙에 따라 일절 수행하지 않았습니다.
- **`NOT_EVALUATED`:** 실자료 (`LFP_Data.xlsx`, `util_LFP.py`) 를 사용한 `run-a` · `launcher_a` · `OUTER_v3` · `JUDGE_v3` · `END_WRITER_v3` 의 실제 런타임 동작 (동결 T15 에 양성 `MATCH` fixture 가 없는 `JUDGE_v3` `phase_a` 전체 통과 경로 포함).
- **`미확인`:** 커밋된 기록 (`gates/{pre_b1,pre_b2,pre_c,post_d}.json`, `mpl_cache/run.json`) 너머 현재 호스트 `/tmp` 스크래치패드 (`SP/reil_env18/{venv,pytest_t}`, `SP/c4a_mplconfig_20261208`, `SP/c4e1/data`) 의 라이브 디스크 상태.
- **`NOT_EVALUATED`:** C4-A 실행 요청서 승인, 실자료 실행, C4-B, U2/U4/U5 채택, COMSOL 계산.

---

## ⑤ 유지할 상태와 다음 결정 대상

- **유지할 상태:**
  - `U2` · `U4` · `U5`: **미채택 유지**.
  - **COMSOL:** 사용자가 사용 가능을 알리고 재개를 지시할 때까지 **보류 유지**.
  - **실자료 실행 · C4-B:** **미승인 유지** (본 리뷰는 구현·무자료 시험 결과에 대한 독립 정적 검토이며 실행 승인이 아닙니다).
  - **최종 통합 권한 (운영 규칙 7):** 본 회신은 AGY 의 독립 판정이며, 두 리뷰 통합 대조표 작성은 메인 Claude 가, 최종 처분과 향후 가중치 결정은 1저자가 수행합니다.
- **다음 결정 대상 (1저자 확인 및 실행 요청 전):**
  1. `IMR-IF1` 처분 선택: **안 A (권고 · 코드 변경 0)** — E1 인라인 셸 선례로 4 파일 `SOURCES_A_FRAME.json` (`bf873b2d…`) 정본 확정 + `00_overall.json` / 셸 호출 절차 문서 정정 vs **안 B** — 별도 `wrapper` 파일을 `SOURCES_A_FRAME` 에 넣고 구현 재봉인.
  2. 두 독립 리뷰 통합 후 1저자 확인 → C4-A **실행 요청서** 작성 (`c4a-binding` 결속 블록, U2 선택, 실행 전 RES-IF1 확인 1 회, `SP/c4e1/data` 연속성 확인, `00_overall.json` 절차 포함).
