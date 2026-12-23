[AGY 독립 리뷰] COAT3B0R3-TOOL-V291-1222 — GO
요청: docs/reviews/rebuttal_coat3b0r3_tool_v291_request_20261222.md

> **표지**: Antigravity 독립 반박 (`Codex verified` 아님 · 이번 회차 Codex 판정문 미열람) · `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `posthoc_amendment: true` · `amendment_id: G3B0-R3-LA-C2` · r2 = `3B0_R2_HOLD` · 등록 `coating_stage3b0_r3_7disk_baseline_20261216_v1` · study scope `STAGE3B0_R3_7DISK_BASELINE_NU_FIXED_C2`

## 0. 결론 · 범위 · 실행 환경

- **결론**: **`GO`** (코팅 Stage 3B-0 r3 도구 v2.9 + v2.9.1 + v2.9.2 마지막 좁은 재확인 통과 → 발사 준비 단계인 r2 HOLD 봉인 확인 · 서버 `--check` · 사전 측정 · 1저자 발사 승인으로 진행 가능).
- **결론 범위 및 대상 지문** (`bcd069816` 대비 `7b00ad6a8214f5e2b8076401ea00bacd4230e1bf`):
  - 도구 `scripts/coating_mpm_stage3b0_r3.py` (6,211줄 · 337,979 B · sha256 `52b0b5169a20770c4e24c28ff9006b9f71b65b18e0f233f04f19105ffdfcfe04`)
  - 실행기 `docs/reviews/coating_stage3b0_r3_run_20261216/r3_run.sh` (1,252줄 · 52,732 B · sha256 `116d81d6d5e636d401947343a6fa448a20bfe0c268f4412de12c85fb807f2ebe` · md5=b71e7c36270dcfeedcde5d41b873cf3b)
  - 블록 `docs/reviews/coating_stage3b0_r3_run_20261216/r3_block.txt` (1,260줄 · 53,431 B · sha256 `a980b11eb566dd0fa321120a0694afc9e9633096fac17e6a474248987cd4efa0`)
  - 시험 `scripts/test_coating_mpm_stage3b0_r3.py` (12,631줄 · 180시험 · 828,033 B · sha256 `ce55e0ee259eca5bd1c2a7dfdb622f1b61615114fb4efefaae6d0052e6027ae3`)
  - 등록 보충 `docs/reviews/coating_stage3b0_r3_registration_addendum_v27_20261222.md` (58줄 · 14,586 B · sha256 `d171e3351b9e2d8f01728ef92d3836ab50cfc9f3785de752eda4615b69c142d5`)
  - 기록 `docs/reviews/coating_stage3b0_r3_run_20261216/v29/notes.md`, `docs/reviews/coating_stage3b0_r3_run_20261216/v291/notes.md`, `docs/reviews/coating_stage3b0_r3_run_20261216/v292/notes.md` `[직접 재현 · 원자료 대조]`.
- **HOLD 미적용 근거 (요청서 §0 · §4 기준)**:
  - 이번 회차 HOLD 조건 둘 — ① 틀린 판정이 통과한다 ② 끝난 결과가 사라지거나 다시 꺼낼 길이 없다 — 에 해당하는 새 반례는 **0건**이다 `[직접 재현]`.
  - 지난 회차 agy 자기 지적 6건(`R3V8A-P101`, `P102`, `P201`–`P203`, `P301`): **닫힘 6 · 부분 0 · 열림 0** `[직접 재현]`.
  - 내부 공격 검토 `CA29-01`–`08` (8건): **닫힘 8 · 부분 0 · 열림 0**; 짧은 확인 `CK291-01`–`02` (2건): **닫힘 2 · 부분 0 · 열림 0**; 부분 잔여 `CA27-01` · `02` · `05` · `08` · `12` (5건): **닫힘 5 · 부분 0 · 열림 0** `[직접 재현 · 원자료 대조]`.
  - 새로 찾은 **P2 1건**(`R3V291A-P201`: `write_sbatch` 쓰기 오류 미검사 + 단팔 재실행 배치 끝부분 잘림 시 `--arms` 기본값 `"all"` 적용)과 **P3 2건**(`R3V291A-P301` · `P302`)은 모두 두 HOLD 조건에 해당하지 않으므로 요청서 기준에 따라 등급을 매겨 한계·선택 보강 권고로 적고 **GO** 판정한다.
- **리뷰 핀 및 가지**: `claude/stoic-knuth-NObVQ-backup` 커밋 `7b00ad6a8214f5e2b8076401ea00bacd4230e1bf` · 로컬 리뷰 가지 `agy/review-coat3b0r3-v291-1222` (로컬 커밋 전용 · push 없음 · 기존 파일 무변경) `[직접 재현]`.
- **동결 자산 무변경 확인**: 등록 본문 `docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md` (533줄 · 150,765 B · sha256 `e75a0ef7306ec8a6aaafc5c7b96d23af5feb494959925a87ef2a9bfadeba0039`), 보충 v25 `docs/reviews/coating_stage3b0_r3_registration_addendum_v25_20261221.md` (33줄 · 4,737 B · sha256 `b8978be7bb61f85fce7fc48264589cf4be563368385b49d90cd64a674c53e227`), 동결 17자산(`locked_upstream_ok=True, errs=0` · `frozen_pins_ok=True, errs=0`), 블록 핀 20/20 (`CHECK_OK r3_block.txt md5=b71e7c36270dcfeedcde5d41b873cf3b pins=20`) 모두 0바이트 무변경 일치 확인 `[직접 재현 · 원자료 대조]`.
- **돌린 도구 판 (요청서 §5 필수 표기)**:
  - **Python `3.14.10`** + **NumPy `2.5.4`** (`multiprocessing.get_start_method() == "forkserver"`): 공식 가벼운 시험 180개 **전원 통과** (`Ran 180 tests in 8165.596s — OK (skipped=1)` · 무거운 `test_39`만 `S3R3_SKIP_HEAVY=1`로 건너뜀) · 생성기 `--check` `CHECK_OK` (pins=20) · 독립 결정론 검증 스크립트 2회 연속 실행 **3,847 B 바이트 일치** (`rc=0`, `stderr=0 B`, sha256 `e767bec141ce90db11693b36d84bfd2aa2a778b66fccc6b60f52ed1917440e5d`) `[직접 재현]`.
  - **git**: 로컬 작업 트리 `git version 2.55.0.windows.3` · 독립 E2E 검증 컨테이너 `git version 2.55.0` `[직접 재현]`.
- **제한 자료 및 안전 규칙 준수 (요청서 §4 · §5)**: 관문 시드 `s404` 진짜 코어 적분 **0걸음**(모든 팔 호출은 `_v27_arm` 명시적 `fork` 대역), 실행기 생성 배치 파일의 진짜 파이썬 실행 **0건**, 서버 접속 · 잡 제출 **0건**, 커밋 `f2e4df723` 출력 2파일 및 요청서 §5 제한 자료(Rint 판정 JSON, W_ad 23런 ③ 판정, 12-07 트랙 B 폴더, 12-09 대조 수, 순서 추정 문서, 코팅 2B 결과, Wave 1H/1G/1F 회수 폴더, 이번 회차 Codex 판정문) 미열람 · `docs/data` · `docs/reviews` 재귀 검색 없음. 원장 `docs/reviews/findings.json`은 이번 요청 관련 ID 21건만 선택 조회해 모두 `claimed_fixed`임을 확인했다 `[직접 재현]`.

---

## 1. Q1 — 닫힘 판정

### 1-1. Codex 지난 회차 지적 (`R3V8C-P101`–`P301`)
- **범위 밖 (Codex 반박 창 몫)** — 이번 회차는 agy 반박 창이므로 Codex 자기 지적 6건은 별도 판정하지 않으며 이번 회차 Codex 판정문도 열지 않는다(단, 180개 공식 시험 및 `_json_float`/`_json_int`·`make_bundle`·`accounting_round_end` 교차 검증에서 핵심 수정 동작은 함께 확인함 `[직접 재현]`).

### 1-2. agy 지난 회차 자기 지적 6건 (`R3V8A-*`: **닫힘 6 · 부분 0 · 열림 0**)

| 원장 ID | 등급 | 판정 | 고친 자리 (파일 · 함수 · 시험) | 직접 재현 근거 및 표지 |
|---|---|---|---|---|
| `R3V8A-P101` | P1 | **닫힘** | `scripts/coating_mpm_stage3b0_r3.py` `_record_whole` L4476–L4480 · `first_run_refusal` L4500–L4526 · `docs/reviews/coating_stage3b0_r3_registration_addendum_v27_20261222.md` §4 표 6행 · `test_159_a_first_run_needs_the_whole_record_of_the_others` | v2.8 반례 7종 전부 차단 확인: `2A` 실행 중 잡 `job_id` 변조(`OTHER_ARM_RECORDS_NOT_CLEAN`, `probs=1`), `2B1` 닫힌 기록 삭제(`OTHER_ARM_RECORDS_NOT_CLEAN`), `2B2` 미닫힘 `STARTED` 기록 삭제(`OTHER_ARM_RECORDS_NOT_CLEAN`), `2C` E2E 실행기 `rerun`(`rsh_rc=2`, `sbatch=0`), `2D` 해시 노트 삭제, `2E` 파손 JSON, `2F` 비등록 폴더 단독(`UNEXPECTED_ARM_FOLDER`) `[직접 재현 · 원자료 대조]` |
| `R3V8A-P102` | P1 | **닫힘** | `scripts/test_coating_mpm_stage3b0_r3.py` `_v27_arm` L8607 · `docs/reviews/coating_stage3b0_r3_run_20261216/v27/preattack_20261222/cx/common.py` `fake_arm` L31 · `test_163_the_stand_in_arm_reaches_every_worker` | Python `3.14.10` 기본 `forkserver` 환경에서 두 도우미 모두 `multiprocessing.get_context("fork")`를 명시하고, `_v27_arm` 아래 `--workers 9 --arms all` 실행 시 `rc=0`, 영수증 `9/9`, 진짜 `load_engine` 호출 **0건** 확인 `[직접 재현 · 원자료 대조]` |
| `R3V8A-P201` | P2 | **닫힘** | `scripts/coating_mpm_stage3b0_r3.py` `load_out` L5241 (`if not ent["binding"]["faults"] and _job_states_ok(states):`) · 보충 v27 §3 L36 · `test_162_a_damaged_record_says_nothing_about_other_attempts` | 해시 훼손된 `attempt_2`에 `earlier_job_states: {"100": "TIMEOUT"}`을 넣어도 `attempt_1`의 `job_states`가 `{}`로 유지되고 `verdict=3B0_R3_TECH_HOLD`, `env_change_allowed=False` 유지 확인 `[직접 재현 · 원자료 대조]` |
| `R3V8A-P202` | P2 | **닫힘** | `scripts/coating_mpm_stage3b0_r3.py` `main` `--verify-out` L6100–L6105 · `test_162_a_damaged_record_says_nothing_about_other_attempts` | 잘린 요약 파일(`{truncated json`)에서 `--verify-out`이 `rc=2`, `stderr_len=0`, JSON `{"pass": false, "errors": ["summary_unreadable:JSONDecodeError"]}`로 깔끔히 종료함 확인 `[직접 재현 · 원자료 대조]` |
| `R3V8A-P203` | P2 | **닫힘** | `scripts/coating_mpm_stage3b0_r3.py` `NO_RECORD_NAME` L145 · `make_bundle` L5635–L5651, L5717–L5718 · `test_158_a_restored_folder_says_what_the_source_says` | 빈 `attempt_1/` 폴더가 `make_bundle(partial=True)`에서 attempt_1/no_record.txt로 보존되며, 압축 해제 회수본이 원본과 동일한 `rerun_allowed` (`False(OLDER_PIN_NOT_VERIFIED)`), 동일 판정, 동일 재묶음 바이트(`rebundle_bytes_eq=True`)를 산출함 확인 `[직접 재현 · 원자료 대조]` |
| `R3V8A-P301` | P3 | **닫힘** | `docs/reviews/coating_stage3b0_r3_run_20261216/r3_run.sh` `do_rerun` L941–L943 · `test_156_a_submission_whose_answer_is_lost` | `do_rerun` 거부 줄이 파이프 `head`의 `0`이 아니라 평가기 실제 종료 코드 `(rc=2)`를 출력함 확인(`has_rc2=True, has_rc0=False`) `[직접 재현 · 원자료 대조]` |

### 1-3. 내부 공격 검토 `CA29-01`–`08` (8건) 및 짧은 확인 `CK291-01`–`02` (2건): **닫힘 10 · 부분 0 · 열림 0**

| 원장 ID | 등급 | 판정 | 고친 자리 (파일 · 함수 · 시험) | 직접 재현 근거 및 표지 |
|---|---|---|---|---|
| `CA29-01` | P2 | **닫힘** | 도구 `claim_submission` L5799–L5822 · `main` `--mark` L6156–L6160 · 실행기 `settle_submission` L620–L628 · `do_start` L849–L870 · `launched` L827–L833 · `test_164`, `test_165`, `test_173` | 표지 없이 열린 잠금 상태에서 `--mark`로 실행·종료된 잡 `700001`이 jobid.txt에 자기 번호를 기록하고 `release` (`rc=0`, `job 700001`) 및 `bundle` (`rc=0`, `BUNDLED`)로 끝난 결과 회수 성공 확인 `[직접 재현 · 원자료 대조]` |
| `CA29-02` | P2 | **닫힘** | 도구 `claim_submission` · 실행기 `do_check` L396–L398 · `slurm_checks` L253–L264 · `test_166_a_job_the_queue_shows_too_late` | 번호 없이 대기 중인 발사는 `slurm_checks`가 같은 이름 잡을 차단하고 시작 시 `--mark`로 jobid.txt에 번호가 생김을 안내하며, 중복 잡이 시작해도 `claim_submission`이 거부함 확인(`test_166` 포함 180/180 통과) `[직접 재현 · 원자료 대조]` |
| `CA29-03` | P2 | **닫힘** | 도구 `marker_number` L5769–L5776 · `_number_in_turn` L5779–L5796 · 실행기 `marker_number` L186–L189 · `record_submission` L578–L604 · `set_marker_aside` L655–L675 · `test_169`, `test_170`, `test_171` | 0바이트·쓰레기 글자 표지를 `marker_number`가 `None`으로 읽고 `claim_submission`이 차례 폴더(`.turn`)로 안전히 교체해 영구 정지가 생기지 않음 확인 `[직접 재현 · 원자료 대조]` |
| `CA29-04` | P2 | **닫힘** | 도구 `START_WAIT_S`/`START_LOOK_S` L208 · `_just_starting` L4483–L4486 · `main` L6184–L6190 · `test_174_runs_that_start_together` | 빈 폴더뿐 아니라 해시 노트만 먼저 놓인 미닫힘 시작 순간에도 `_just_starting=True`를 반환하고, 재조회 루프가 이웃 팔 시작 기록 안착 뒤 정상 진행(`sibling_wait_rc=0, r9_receipt=True`)함을 확인 `[직접 재현 · 원자료 대조]` |
| `CA29-05` | P2 | **닫힘** | 도구 `_undo_start` L5825–L5845 · `_run_one_worker` L5874–L5889 · `test_175_an_error_after_the_folder_was_made` | `made=None`(`mkdir` 오류 후 불확실 상태)에서 빈 폴더는 `rmdir`로 정리(`left=[], exists=False`)하고 비어 있지 않은 남의 폴더는 `ENOTEMPTY` 무시로 보존(`left=[], kept=True`)함 확인 `[직접 재현 · 원자료 대조]` |
| `CA29-06` | P3 | **닫힘** | 실행기 `lock_is_anothers` L607–L615 · `give_lock_back` L617–L623 · `take_submission` L690–L697 · `test_172`, `test_167` | 잠금 쪽지(`.s3r3_submitting/what`)에 고유 토큰을 부여해 겹친 `release`가 남의 새 잠금·표지를 지우지 못함을 확인(`test_172`·`test_167` 통과) `[직접 재현 · 원자료 대조]` |
| `CA29-07` | P3 | **닫힘** | 도구 `_undo_start` L5844 (`stays(record_hashes_path(at_dir), Path.unlink) + stays(at_dir, shutil.rmtree)`) · `test_176_the_note_goes_first_and_the_folder_last` | `made=True` 되돌리기 순서가 `[('unlink', '.attempt_1.reserve.z'), ('unlink', 'attempt_1.record_hashes.json'), ('rmtree', 'attempt_1')]`로 해시 노트 삭제 → 폴더 삭제 순서를 지킴 확인 `[직접 재현 · 원자료 대조]` |
| `CA29-08` | P3 | **닫힘** | 도구 `_shown_name` L5038–L5040 · 실행기 `no_open_submission` L600–L605 · `take_submission` L680–L685 · `accounting_round_end` L1056–L1063 · `test_173`, `test_177` | `_shown_name("copy_2026.12.22_of_R1") == "copy_2026.12.22_of_R1"`(숫자·점 무훼손), 읽기 전용 폴더(`ro_dir: rc=2, no_longer_count=True`) 및 읽기 전용 파일(`ro_file: rc=2, still_stand=True`) 두 분기 문구 모두 정확함 확인 `[직접 재현 · 원자료 대조]` |
| `CK291-01` | P3 | **닫힘** | 실행기 `do_start` L863–L866 (`own_answers` 직후 `any_attempt` 재확인) · `test_178_a_launch_that_starts_and_is_lost_while_start_asks` | `start` 재실행 중 `own_answers` 대기 사이에 `700001`이 시작·`NODE_FAIL`로 끊겨도 두 번째 `any_attempt`가 즉시 차단(`second_start_rc=2`, `over_files=0`), `jobid_kept=700001` 유지 후 `rerun --arm R1` 성공(`rerun_after_rc=0`) 확인 `[직접 재현 · 원자료 대조]` |
| `CK291-02` | P3 | **닫힘** | 실행기 `set_marker_aside` L659–L673 (옛 번호 일치 시에만 이동 + 이동 결과 재검증 후 복구) · `test_179_a_command_that_comes_back_late` | 노드 1 명령이 `LOCK_HAD=700001`을 읽고 지연되는 동안 노드 2가 `release` 후 `700002`를 실행해도 `jobid_kept=700002`와 `over_700001=700001`이 보존되고, 늦게 제출된 중복 잡은 `rc=2`로 0변경 종료하며, `700002`가 `TIMEOUT` 시 `rerun` 성공(`rerun_700002_rc=0`) 확인 `[직접 재현 · 원자료 대조]` |

### 1-4. 부분으로 남아 있던 `CA27-01` · `02` · `05` · `08` · `12` (요청서 §0 ④: **닫힘 5/5**)

| 원장 ID | 판정 | 남은 칸 해소 근거 및 표지 |
|---|---|---|
| `CA27-01` | **닫힘** | `R3V8A-P102`(Python 3.14 `fork` 수정)와 v2.9.1/v2.9.2 `--mark` + `set_marker_aside` + 보충 v27 §4 표 8행 정합화로 제출·회계 사본 경로 완결 확인 `[직접 재현 · 원자료 대조]` |
| `CA27-02` | **닫힘** | v2.8 부분 잔여 둘(`R3V8A-P101` 첫 실행 해시 검증 누락 · `R3V8A-P203` 빈 시도 부분 묶음 누락)과 `CA29-04`/`05`/`07` 모두 해소 확인 `[직접 재현]` |
| `CA27-05` | **닫힘** | 보충 v27 §2 L23(`R3V8C-P301` 반영: "원문에 공백이 없음을 보증하지 않는다")과 §1·§2 지키는 방법 서술 일치 확인 `[원자료 대조]` |
| `CA27-08` | **닫힘** | `docs/reviews/coating_stage3b0_r3_run_20261216/README.md` §5 3단계에 실행 중 `code/` 교체 금지 운영 문장 반영 완료 확인 `[원자료 대조]` |
| `CA27-12` | **닫힘** | 보충 v27 §4 표 6행에 첫 실행 조건 다섯(`R3V8A-P101`·`R3V8C-P103`) 반영 및 도구 실제 동작 일치 확인 `[원자료 대조]` |

---

## 2. Q2 · Q3 · Q4 답변

### Q2 (틀린 판정 · 이중 계산 · 무허가 시도 여부)
- **틀린 판정이 통과하거나 한 시도가 두 번 계산되는 길**: **없음 (0건)** `[직접 재현 · 원자료 대조]`.
  - 첫 실행 허가(`first_run_refusal` + `_record_whole`): 훼손된 기록 · 미닫힘 기록 결측 · 비등록 폴더 · 불완전 핀/환경 열쇠 · 진행 중 발사 잡 모두 차단한다(`R3V8A-P101` 7종 전부 거부) `[직접 재현]`.
  - 작업의 번호 적기(`claim_submission` + `_number_in_turn`): `SLURM_JOB_ID` 미설정/비숫자·다른 잡 번호·중복 잡을 모두 `rc=2`로 거부하며, 쓰기 전 계산 0을 보장한다 `[직접 재현]`.
  - 2분 재조회 루프(`_just_starting` + `START_WAIT_S`): 빈 폴더나 해시 노트만 놓인 시작 창에서만 재시도하며, 끝까지 결함이 남으면 거부한다 `[직접 재현]`.
  - 시작 되돌리기(`_undo_start`): 자기가 만든 폴더만 해시 노트 먼저 → 폴더 나중 순으로 치우고, `mkdir` 불확실(`made=None`)에서는 빈 폴더만 `rmdir`로 치운다 `[직접 재현]`.
  - 엄격 JSON 파싱(`_json_float`/`_json_int`): `1e400`, `-1e400`, `2**63`, `-(2**63)-1`, 5,000자리 정수를 모두 거부하면서 64비트 경계(`2**63 - 1`, `-(2**63)`) 및 동결 핀 JSON 3종은 정상 통과시킨다 `[직접 재현]`.
- **비차단 경계 결함 (P2 1건 · P3 2건)**:
  - `R3V291A-P201` [P2]: `docs/reviews/coating_stage3b0_r3_run_20261216/r3_run.sh`의 `do_start`/`do_rerun`/`do_rerun_env`가 `write_sbatch`의 종료 코드를 검사하지 않아, 쓰기 실패나 단팔 `rerun` 배치 끝줄의 `--attempt 2` 직후 잘림이 발생하면 `--arms` 기본값 `"all"`이 적용되어 요청하지 않은 나머지 재실행 가능 팔까지 1코어 잡에서 함께 실행될 수 있다(아래 §3). 단, 해당 팔들도 평가기상 `RERUN_ONCE` 자격이 있는 경우에만 통과하므로 틀린 관문 판정이 통과하지는 않는다 `[직접 재현]`.
  - `R3V291A-P301` [P3] (`clean_job_id`의 `${1%%;*}` 개행 관통) 및 `R3V291A-P302` [P3] (단일 로그인 노드에서 `rerun` 대기 중 `rerun-env` 동시 제출 허용; 혼합 실행돼도 `evaluate_r3`가 `3B0_R3_TECH_HOLD`로 차단)도 틀린 판정이나 이중 계산을 일으키지 않는다 `[직접 재현]`.

### Q3 (정직한 운영 뒤 끝난 결과 또는 정직하게 끊긴 결과 소실 여부)
- **끝난 결과 또는 정직하게 끊긴 결과를 `summary` · `bundle` · `bundle-partial` · 허락된 1회 재실행으로 되찾을 수 없는 새 경로**: **없음 (0건)** `[직접 재현 · 원자료 대조]`.
  - 답을 잃은 발사(`CA29-01`): 작업이 `--mark`로 jobid.txt에 자기 번호를 남기므로 작업 종료 뒤 `release` → `bundle` (완주 시) 또는 `rerun` (끊김 시)으로 회수·재실행이 가능하다 `[직접 재현]`.
  - `CK291-01`/`CK291-02` 경합: 시작한 잡의 번호가 표지에서 지워지거나 `.over_*`로 덮이지 않아, 끊김 뒤에도 회계 조회 및 1회 재실행(`rerun_after_rc=0`, `rerun_700002_rc=0`)이 정상 허용된다 `[직접 재현]`.
  - 시작 중 `SIGKILL` 빈 `attempt_1/`: `bundle-partial`이 no_record.txt로 빈 시도를 보존해 회수본이 서버와 동일한 판정·재실행 답을 유지한다 `[직접 재현]`.
  - 요청서 §3에 이미 적힌 한계(NFS `mkdir` `EEXIST` 응답 손실 · 로그인 노드 캐시 지연 · 두 잡 동시 종료 시 `make_summary` 1회 실패 후 `summary` 복구 등)는 이미 알려진 한계로 수용한다 `[원자료 대조]`.

### Q4 (다음 차례 진입 가능 여부)
- **다음 차례 진행 가능 (`GO`)**: `r2 HOLD 봉인 확인 (등록 Q13) → 서버 --check · 사전 측정 → 1저자 발사 승인` 순서를 막는 차단 결함(HOLD)은 남아 있지 않다 `[직접 재현 · 원자료 대조]`.
- **발사 전 실무 확인 권고 (비차단)**:
  1. `R3V291A-P201` (`write_sbatch || return 2` + `write_sbatch` 원자적 쓰기 + `--run` 시 `--arms` 명시 강제)은 3–5줄 수준의 안전 보강이므로, 본 발사 전 도구 핀을 한 번 더 고칠 기회가 없다면 알려진 한계(디스크 여유 확인 후 제출)로 원장에 등재하고 그대로 진행하며, 추후 수정 시 함께 반영한다.
  2. 서버 `--check` 단계에서 아직 `[미확인]`인 서버 실제 `sacct -P` 출력 꼴(특히 `+` 접미사 여부), `squeue -n` 동작, 결과 파일 시스템 하드 링크 지원 여부, `threadpoolctl` / BLAS 열쇠 완전성을 확인한다.

---

## 3. 새 지적 목록 (P1 0건 · P2 1건 · P3 2건 — 모두 비차단)

모든 재현 명령 (리포 루트 · MPM 0걸음 · `s404` 적분 0 · 2회 연속 실행 바이트 일치):

```bash
USER=tester OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  python3 -B docs/reviews/agy_coat3b0r3_tool_v291_evidence_20261222/verify_coat3b0r3_v291.py
```

### `R3V291A-P201` [P2 · Q2] `write_sbatch` 실패 미검사 및 단팔 `rerun` 배치 잘림 시 `--arms` 기본값 `"all"`로 9팔 전체 실행
- **자리**: `docs/reviews/coating_stage3b0_r3_run_20261216/r3_run.sh` `write_sbatch` L511–L538, `do_start` L902, `do_rerun` L959, `do_rerun_env` L1014 · `scripts/coating_mpm_stage3b0_r3.py` L6031 (`ap.add_argument("--arms", type=str, default="all", ...)`).
- **원인**: `docs/reviews/coating_stage3b0_r3_run_20261216/r3_run.sh`는 `set -e`를 쓰지 않으며, 세 제출 함수가 `write_sbatch`의 종료 코드를 검사하지 않는다. 또한 L511 주석("배치 파일이 디스크 가득으로 잘리면 `--mark`가 있거나 아무것도 계산하지 않는다")과 달리, 단팔 `rerun`의 마지막 줄이 `--attempt 2` 뒤 · `--arms <ARM_ID>` 앞에서 잘리면 `--mark`는 이미 존재하고 `--arms`가 기본값 `"all"`로 채워지며 `--accounting`은 출력 폴더의 job_accounting.txt로 대체된다.
- **반례 3종** (`docs/reviews/agy_coat3b0r3_tool_v291_evidence_20261222/verify_coat3b0r3_v291_output.txt` §4 `R3V291A-P201` `[직접 재현]`):
  - (a) 기존 배치 파일이 읽기 전용이라 `write_sbatch`가 실패(`rc=1`)해도 `do_rerun`이 오류를 무시하고 낡은 배치 파일을 그대로 제출(`a_ro_sbatch_rc=0, sbatch_calls=1`).
  - (b) 9팔 모두 `attempt_1`이 `TIMEOUT`인 상태에서 단팔 `rerun --arm S3B0R3_C18_MU50_DT36_S404` 배치가 `--attempt 2` 직후 잘린 경우: 대역 실행 시 `claim_submission`과 `run_attempt_problems`를 모두 통과해 1코어 단팔 잡에서 **9/9팔 전체(`computed_arms=9/9`)**를 계산함(실제 운영에서는 1코어 36시간 한도에 걸려 요청하지 않은 이웃 팔의 1회 재실행 기회까지 소진할 위험).
  - (c) `rerun-env --reason upgrade_20261222` 배치가 `--env-change-reason upg`에서 단어 중간 잘림 시 `job_rc=0`, `verdict=3B0_R3_PASS`, `reason=upg`로 통과.
- **기대값 vs 실제값**:
  - 기대값: `write_sbatch`가 실패하면 `STOP` (`rc=2`, `sbatch` 호출 0건)이며, 잘린 배치에서 `--arms`가 누락되면 기본값 `"all"` 대신 거부되어야 한다.
  - 실제값: `a_ro_sbatch_rc=0(sbatch_calls=1)`, `b_cut_rerun_R1=(submit_rc=0, job_rc=0, computed_arms=9/9)`, `c_cut_env_reason=(job_rc=0, verdict=3B0_R3_PASS, reason=upg)` `[직접 재현]`.
- **HOLD 미적용 까닭**: 일반 4 KB 블록 파일 시스템에서 ~700 B 배치 파일은 보통 0바이트로 실패해 실제 `sbatch`가 거부하며, 줄 중간 ~50 B 창 잘림은 특수한 짧은 쓰기/서브블록 경계에서만 성립하고 (b)·(c) 모두 틀린 관문 판정이 통과하거나 끝난 결과가 사라지지는 않는다(요청서 §4 HOLD 2조건 외 → P2).
- **권고 고침**: `write_sbatch`를 임시 파일 쓰기 + 종료 코드 확인 + `mv -f`로 바꾸고 세 호출부에 `|| { rm -f "$sb"; echo "STOP batch file could not be written"; return 2; }`를 추가한다. 가능하면 `--run` 시 `--arms` 기본값 `"all"`을 제거해 명시적 `--arms`를 요구한다.

### `R3V291A-P301` [P3 · Q2] `clean_job_id`의 `${1%%;*}`가 다중 줄 입력의 개행을 넘어 둘째 줄을 지움
- **자리**: `docs/reviews/coating_stage3b0_r3_run_20261216/r3_run.sh` `clean_job_id` L176–L182.
- **반례**: `"700001\n700002"`는 다중 줄로 거부(`rc=1`)하지만, `"700001;c1\n700002;c2"`는 bash의 최장 접미사 제거 `${1%%;*}`가 첫 `;`부터 문자열 끝(둘째 줄 포함)까지 제거해 `"700001"`로 수용(`rc=0`)한다.
- **기대값 vs 실제값**: 기대 `plain_2lines`와 동일하게 `rc=1` 거부 / 실제 `plain_2lines=(rc=1, out=)`, `cluster_2lines=(rc=0, out=700001)` `[직접 재현]`.
- **권고 고침**: `awk` 안에서 줄 수를 먼저 검사한 뒤 첫 줄의 `;[^;]*$`만 제거한다(다중 잡이 와도 `--mark` 덕분에 계산은 하나만 이뤄지므로 P3).

### `R3V291A-P302` [P3 · Q2] 단일 로그인 노드에서 `rerun` 대기 중 다른 venv의 `rerun-env` 동시 제출 미차단
- **자리**: `docs/reviews/coating_stage3b0_r3_run_20261216/r3_run.sh` `do_rerun` L937–L956 · `do_rerun_env` L997–L1011.
- **반례**: 9팔 모두 `attempt_1`이 `TIMEOUT`일 때 `rerun --arm R1`을 제출해 `700001`이 `PENDING`인 상태에서, 다른 `S3R3_PY`(다른 NumPy 판)로 `rerun-env`를 실행하면 두 명령이 서로의 `.jobid`를 보지 않고 `700002`까지 동시 제출한다(`rerun_rc=0`, `rerun_env_rc=0`, `queued_jobs=['700001', '700002']`). 두 잡이 혼합 결과를 남겨도 `evaluate_r3`는 `3B0_R3_TECH_HOLD`로 차단해 틀린 판정이 통과하지 않는다(`mixed_eval_verdict=3B0_R3_TECH_HOLD`) `[직접 재현]`.
- **권고 고침**: 운영 절차상 `rerun`과 `rerun-env`를 대기열에 동시 투입하지 않는다(추후 보강 시 `do_rerun_env`가 활성 `rerun_*.jobid` 존재 여부를 한 줄 확인).

---

## 4. 닫지 않은 것 · `[미확인]`

- **Codex 자기 지적 `R3V8C-P101`–`P301`**: Codex 반박 창 몫으로 별도 닫힘 판정을 내리지 않았다.
- **요청서 §0 · §3 범위 밖 및 알려진 한계 (새 지적으로 세지 않음)**: 기록과 해시를 함께 고치거나 지운 경우, 손으로 고친 회계 파일, 실제 Slurm `sbatch` 시간 초과 뒤 지연 생성 · 실제 파일 시스템 하드 링크 · `mkdir` 응답 손실 `EEXIST` 빈 폴더, `--rerun-check` 비대기, 시작 창 사망 뒤 첫 실행 2분 대기, 1/1000초 동시 종료 시 요약 1회 실패(`summary` 복구), 다른 로그인 노드의 늦은 중복 제출(계산 0), NFS 시도 폴더 목록 캐시 지연 `[원자료 대조]`.
- **`[미확인]`**:
  - 무거운 `test_39` (18·24·36·48c × 200걸음 감싸개 비트 동등성 — `S3R3_SKIP_HEAVY=1`로 건너뜀; v2.7 통과 이후 관측기·감싸개·코어 호출 무변경 `[요청자 보고 · 원자료 대조]`).
  - v2.9.1 변이 55건 · 프로세스 경쟁 1,000건 · v2.9.2 탐색 (`e14_interleave` 등) 전체 재실행 (`[요청자 보고]`).
  - 서버 Python 3.10.20 · NumPy 1.26.4 실환경 `sacct` / `squeue -n` / 하드 링크 / `threadpoolctl` 동작 (서버 `--check` 몫 `[미확인]`).

---

## 5. 내가 돌린 명령과 결과 요약

모든 명령은 리뷰 핀 `7b00ad6a8214f5e2b8076401ea00bacd4230e1bf`의 로컬 작업 트리에서 서버 접속 0 · `s404` 적분 0 · 실제 배치 실행 0 · 합성/대역 입력만으로 수행했다 `[직접 재현]`.

| 순서 | 명령 (리포 루트 기준) | 도구 판 | 종료 코드 | 핵심 결과 |
|---|---|---|---|---|
| 1 | `python3 -B scripts/make_coating_stage3b0_r3_block.py --check` | Python `3.14.10` · NumPy `2.5.4` | 0 | `CHECK_OK r3_block.txt md5=b71e7c36270dcfeedcde5d41b873cf3b pins=20` |
| 2 | `S3R3_SKIP_HEAVY=1 USER=tester OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 BLIS_NUM_THREADS=1 python3 -B -m unittest scripts.test_coating_mpm_stage3b0_r3` | Python `3.14.10` · NumPy `2.5.4` | 0 | `Ran 180 tests in 8165.596s` · `OK (skipped=1)` |
| 3 | `USER=tester OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 python3 -B docs/reviews/agy_coat3b0r3_tool_v291_evidence_20261222/verify_coat3b0r3_v291.py` (2회 연속) | Python `3.14.10` · NumPy `2.5.4` | 0 (stderr 0 B) | 2회 모두 **3,847 B 바이트 일치** · sha256 `e767bec141ce90db11693b36d84bfd2aa2a778b66fccc6b60f52ed1917440e5d` → `docs/reviews/agy_coat3b0r3_tool_v291_evidence_20261222/verify_coat3b0r3_v291_output.txt` |

- **증거 파일 (바이트 그대로)**:
  - `docs/reviews/agy_coat3b0r3_tool_v291_evidence_20261222/verify_coat3b0r3_v291.py` (결정론적 반례 검증 스크립트 · MPM 0걸음 · `s404` 적분 0)
  - `docs/reviews/agy_coat3b0r3_tool_v291_evidence_20261222/verify_coat3b0r3_v291_output.txt` (2회 연속 실행 바이트 동일 출력 3,847 B · sha256 `e767bec141ce90db11693b36d84bfd2aa2a778b66fccc6b60f52ed1917440e5d`)
