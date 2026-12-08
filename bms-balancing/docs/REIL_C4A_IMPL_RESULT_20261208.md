# REIL C4-A 구현 (요청서 v4 · 구현 승인 원장 §135) — 결과 보고서 (a–d · GREEN 1 회 · 구현 결과 봉인) · 2026-12-08

> 요청 ID `REIL-C4A-IMPL-RESULT` (결과 검토 · 정적 · 기록 대조). 근거: 요청서 `docs/REIL_C4A_IMPL_REQUEST_v4_20261124.md` (`85e148b4…`) ·
> 환경 결속 정정 `docs/REIL_C4A_V4_ENV_BINDING_CORRECTION_20261201.md` (RES-IF1 덧붙임 포함 · `ecd18aed…`) · 원장 `docs/REIL_PREREQUISITES_STATUS_20261004.md`
> §135 (구현 · 무자료 시험 승인) · §149 (C4 환경 연결) · §150–§157 (이번 진행). 증거 `evidence/reil_c4a_impl_20261208/` (보존 규칙 `-text` · 바이트 그대로).
> **이 보고서와 그 검토는 실자료 실행의 승인이 아니다** — run-a 는 별도 실행 요청서 · 그 승인 § 의 `c4a-approval` 블록 · 요청서의 `c4a-binding` 블록 없이 시작하지 않는다.

## §0 한눈에

| 단계 (v4 §7) | 결과 | 근거 (커밋 · 파일) |
|---|---|---|
| a 보존 규칙 · 기록 | `evidence/reil_c4a_impl_20261208/** -text` (바이트보다 먼저) · RES-IF1 확인 도구 (재현 시험 먼저 · 변이 증명) | `b261217` · `f0b4dea` · 원장 §150 |
| b0 준비 · 봉인 (실행 0) | 대상 시험 91 nodeid · 골격 · 계수기 완성본 + 자체 검증 42 · §6-3 정정 · 함수표 · 기대표 · 수집 전용 표 · BOOTSTRAP_A | `204caea` · §151 · A7 (§152 받아들임) |
| b0 뒤 정적 검토 (읽기만) | b0 코드 결함 0 · 띄우는 조건 넷 · c 의 앞선 위험 하나 (matplotlib 폰트 캐시 → `fc-list` 차단) | `b0/review/STATIC_REVIEW.md` · §153 |
| 폰트 캐시 단계 (v4 밖 · §154 승인) | rc 0 · `SP/c4a_mplconfig_20261208/fontlist-v3.11.0.json` (73,482 B · `92b1f12d…`) | `097906e` · `mpl_cache/` · §155 |
| b1 수집 1 회 | rc 0 · 4.356 s · 352 수집 · 계수기 COLLECT ok · 실행용 표 `ALLOW_A.json` `414750f0…` | `097906e` · `b1/` · §155 |
| b2 RED 1 회 | rc 1 (기대) · 61.505 s · `91 failed, 42 passed` · 계수기 RED ok · 판정 2 차 ok (자체 검증 42/42 · 대상 91/91) | `0bfc0da` · `eb747dc` · `b2/` · §156 |
| c 구현 → 정적 자체 검토 | 구현 세 갈래 · 독립 검토 넷 (GREEN 실패 지적 0) · 고침 묶음 · 차이 재검토 · 확정 `1896b42` | `54ea02c` (`c/IMPL_FINAL.json`) · §157 |
| c GREEN 1 회 | rc 0 · 120.638 s · `352 passed, 1 skipped` (runner 모듈) · 계수기 GREEN ok · 판정 ok · sha 사슬 일치 | `f2bcc7f` (c 직전 확인) · `2543f82` · `c/` · §157 |
| d 봉인 · 끝 기록 | `seal-sources-a` rc 0 — SOURCES_A `a2f7169e…` · FRAME `bf873b2d…` · `END_RECORD_A.json` 실행 유효성 true · 사후 RES-IF1 rc 0 | `e3ead19` · `1ce9079` · `d/` · §158 |

- RES-IF1 확인 (정정 기록 덧붙임 · 시스템 `/usr/bin/python3.11 -I -B` · 읽기 전용): pre_b1 · pre_b2 · pre_c · post_d **넷 모두 rc 0 · 대상 8 같음** — 부팅 `2026-12-08T07:07:45Z`
  (b1 전에 한 번 재시작 · 그 뒤 같음) · 봉인 venv 의 RECORD 밖 0 · 0 이 GREEN · 봉인 실행 뒤에도 그대로.
- 재시도 0 · 상한 초과 0 · 실자료 개봉 0 · optimizer 의 실제 호출은 회귀 시험의 합성 사례 (계수기 상한 안) 뿐이다.

## §1 구현 (I1–I5) — GREEN 대상의 확정 신원 `c/IMPL_FINAL.json` (`0c315fe8…` · 커밋 `1896b42` 의 blob)

| 항목 | 파일 | sha256 · bytes | 무엇 |
|---|---|---|---|
| I1 · I2 · I4 | `scripts/reil_c4a_run.py` | `90319a15…` · 137,867 | plan-a · seal-sources-a · run-a (prepare_a · execute_a · run_a · CLI) · runner_a (`RunnerA` — P1–P6 · 지속 전역 중지 · SUPERVISOR_A 한 줄) · `StopRule_A` · STORE_A 한 번 게시 · 행 무결성 · 수 · 경고 집계 · 유효성 · 인계 · 결속 (소스 · 입력 · 배열 · 승인) · 마감 |
| I3 | `scripts/reil_c4_h.py` | `7c614cd1…` · 72,864 (b0 `fa4c1277…`) | `_WarnBox` · `cost_sample_judgment` (N5 판정 함수 하나 — StopRule_A 와 P4 가 같이 부름) · `_run_local` 의 포착 = `catch_warnings()` + `simplefilter("always")` + `showwarning = box.show` · 모르는 옵션 중지 = `box.unknown_option` · 행 필드 여섯 (`WARN_FIELDS`) |
| I5 launcher | `scripts/reil_c4a_launch.py` | `69f996ae…` · 74,614 | v6 꼴 (사전 / 사후 검사 · 고정 argv · 자식 env · pycache · 정리 정책) · 실행 승인 결속 (run-a 와 같은 규칙) · FRAME 대조 · 자식 대기 기한 28,500 s · 확인 ④ · identity_link (E1 에서 옮김) |
| I5 외곽 v3 | `docs/REIL_C4A_OUTER_DRAFT_v3_20261208.py.txt` | `609dbc46…` · 42,583 | v2 + `07_phase_a` (감시 여유 28,800 s · 조각 6,600 s) · E 단계 동작 = v2 |
| I5 판정기 v3 | `docs/REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt` | `7ba6551e…` · 46,813 | v2 + phase_a 항목 14 (§5-2) · 확인 ⑤ · 인계 목록은 실행 유효성 true 일 때만 · 승인 §N 원문 불변 · `MAX_CALLS["phase_a"]` = 5 |
| I5 끝 기록 v3 | `docs/REIL_C4A_END_WRITER_DRAFT_v3_20261208.py.txt` | `bfe8c3f3…` · 11,793 | v2 + phase_a 단계 행 · E 단계 행 = v2 |

- **구현 방식 (밝힘):** 파일이 겹치지 않는 세 갈래 (h · run · launcher + 초안) 를 각각 하위 에이전트가 구현했다. 규칙: pytest · 대상 모듈 import · 대상 실행 0 —
  읽기 · AST 검사 · stdlib 읽기만 (각 노트에 실행한 것의 목록 · `c/notes/IMPL_{H,R,L}_NOTES.md`). 조정자 (이 보고서의 작성자) 는 고침 하나 (D2) 를 직접 했다.
- **c 사이의 WIP 커밋** (`af8b54d` · `406f013` · `a8b087f` · `da39db3` · `7dadb5c` · `0955aa0` · `4ed91ae` · `e82456a`) 은 Stop hook 요구로 올린 진행 중 상태다. GREEN 대상은 `1896b42` 의 바이트뿐이다.
- run-a 기록 이름 집합 (c 에서 고정 · 12): `STORE_A.json` · `SUPERVISOR_A.jsonl` · `HEADER` · `IDENTITY` · `ROWS_A` · `COUNTS` · `ROW_INTEGRITY_A` · `WARNINGS` · `RULE_A` · `RESOURCES` ·
  `OPERATION` · `END_RECORD` (마지막 쓰기). `file_set_ok` 는 정확히 이 집합을 요구한다.
- `check_arrays_a`: npy 넷의 바이트를 **새** C6 MANIFEST (`44e7900e…`) 항목에 직접 대조하고, `ARRAYS.json` 의 옛 `c6_manifest_sha256` (`4f120948…`) 은 기록만 한다
  (기존 `e3a.check_arrays` 는 그 필드 때문에 새 봉인 기준으로 거부한다 — b0 F1 · 두 MANIFEST 의 npy 항목은 같다).

## §2 정적 자체 검토 — 독립 넷 (구현자 노트 없이 코드 · 명세 · 시험만) · 고침 묶음

| 검토 | 범위 | 판정 | 원문 |
|---|---|---|---|
| H | h.py I3 · T11 · T12 판정 · 0b1 / 0b2 회귀 (0b2 의 §6-3 기대 dict 셋은 b0 뒤 첫 실행이 GREEN) | GREEN 실패 0 (~90%) | `c/notes/REVIEW_H.md` |
| R1 | run.py 계획 · 결속 · 무결성 · 게시 · 판정 · prepare_a / run_a / main · launcher 대응 | GREEN 실패 0 (~95%) · 차이 재검토 0 | `c/notes/REVIEW_R1.md` |
| R2 | run.py StopRule_A · RunnerA · execute_a (시계 호출 수까지) | GREEN 실패 0 (~90%) · 차이 재검토 0 · D2 확인 | `c/notes/REVIEW_R2.md` |
| L | launcher · 초안 셋 · run.py 대응점 9 | GREEN 실패 0 (~90%) · 차이 재검토 0 | `c/notes/REVIEW_L.md` |

GREEN 전에 고친 것 (명세 어긋남 · 실자료 경로 위험 — 고친 차이는 같은 검토자가 다시 봤다):

| ID | 파일 | 무엇 | 출처 |
|---|---|---|---|
| R-A | run.py | IDENTITY.json 에도 승인 대조 sha 셋 (ledger · section · request) — HEADER 와 같은 값 | v4 §4-2 4 · R1-1 · L-F8 |
| R-B | run.py | 감시의 wave 안 디스크 표본 초과 (확인 ① — `디스크 표본:` 사유 · 또는 반환 표본의 상한 초과) → P6 항목 → 유효성 false · 인계 0 · 최초 사유는 그대로 | v4 §5-1 · §3 I3 표 · R1-3 · R2-1 |
| R-C | run.py | RULE_A.json 에 wave 별 P4 · P5 판정 (`waves`) | v4 §3 I4 198 · R2-2 |
| R-D | run.py | `_finite` · `_n3` · `_describe` 는 예외 없음 · StopRule_A 내부 예외 → 사유 `StopRule_A 내부 예외 — …` (record 의 errors) | R2-4 |
| R-E | run.py | SUPERVISOR 줄 쓰기 실패 문구 → END_RECORD (`line_errors` · `supervise_errors`) | R2-3 |
| R-F | run.py | 준비 단계의 경로 resolve · 읽기 · JSON 오류 → C4AStop (rc 3) | R1 NIT |
| L-A | launcher | E1 launcher postcheck 의 `identity_link` 이식 — run-a IDENTITY.json 의 start · end 모듈 행 = 사전 대조한 SOURCES_A | L-F1 |
| L-B | 판정기 v3 | phase_a 경로 비교를 양쪽 정규화 (`posixpath.normpath` · 파일 접근 없음) · E 단계는 v2 그대로 | L-F2 |
| D1 | launcher | 승인 · 결속 블록 파서가 RecursionError 도 거부 문제로 (run-a 와 같은 문구) | L 차이 재검토 |
| D2 | run.py | `RunnerA.record()` 의 ok 가 StopRule_A 내부 예외 0 도 요구 (fail-closed) — 조정자가 고침 · R2 가 확인 | R2 차이 재검토 |

## §3 실행 셋 (각 1 회 · 재시도 0 · 깨끗한 env · cwd `bms-balancing` · 봉인 venv python `-B -m pytest` · 계수기 켬)

- env (b1 · b2 · c 같음): `HOME` · `PATH=/usr/bin:/bin` · `LANG=C.UTF-8` · `PYTHONPATH=SP/reil_env18/pytest_t` · `PYTHONDONTWRITEBYTECODE=1` · `MPLCONFIGDIR=SP/c4a_mplconfig_20261208` ·
  `TMPDIR=SP/c4a_tmp_20261208` · c 만 + `REIL_C4_FIX_EVIDENCE=evidence/reil_c4a_impl_20261208/fix_outcome` · `REIL_C4_FIX_STEP=c4a_green` (v4 459–460). 공통 인자
  `-p no:cacheprovider -p tests.c4a_callcount --rootdir <repo>/bms-balancing` (정적 검토 §153 의 조건 넷).
- **b1 (수집):** `--collect-only -q --c4a-mode collect --c4a-allow b0/ALLOW_COLLECT_A.json (2433a8cd…) --c4a-table b0/ALLOW_A_TABLE.json (dd58887f…)` · 경로 13
  (자체 검증 → 회귀 11 이름 순 → 대상) → 352 · `NODEIDS_A.txt` `fe85bd73…` · `B1_RECORD_A.json` `046c7085…` (문제 0 · 매핑 불일치 0 · 건너뜀 = runner 모듈).
- **b2 (RED):** `-rA --c4a-mode run --c4a-allow b1/calls/ALLOW_A.json (414750f0…)` · 경로 = 자체 검증 → 대상 → `CALLS_RED_A.json` `f9c154e2…` (stage RED · ok).
  - **판정 도구 1 차 결함 (밝힘 · 원장 §156):** 1 차 판정 (`b2/judge_b2_try1.py` → `judge_try1_fnmatch_bug.json`) 은 ok false — 자체 검증의 매개 꼴 `…[*]` 를 fnmatch 로
    맞춰 `[*]` 가 문자 집합으로 읽혀 매개 nodeid 21 개를 찾지 못했다 (기대표의 명시 목록 `nodeids` · `counts_each` 를 읽지 않음). 그 21 개는 결과에 모두 있고 passed 다.
    b2 는 다시 돌리지 않았고, 2 차 (`judge_b2_try2.py` → `judge_try2.json` `0f95d45f…`) 는 기대표 규칙 그대로 · 일어난 곳을 qualname 까지 (b0 봉인 바이트의 AST) 본다 → ok ·
    변이 검사 16/16. "단계마다 첫 예상 밖 결과에서 멈춤" 은 단계 실행의 결과에 대한 규칙으로 읽었다.
- **c (GREEN):** b1 과 같은 13 파일 · 같은 순서 · b2 와 같은 실행용 표 · 상한 1,800 s · 띄우기 전 확인 다섯 (안 돎 · pre_c ok · 표 sha · b0 봉인 파일 바이트 = BOOTSTRAP_A ·
  커밋 안 된 변경 0) → `CALLS_GREEN_A.json` `c7cff8fb…` (stage GREEN · ok) · stdout `8f36eb1a…` · 회귀 기록 `fix_outcome/c4a_green.nsga2_synthetic_outcome.json` (`1f259a52…`).
  GREEN 이 도는 동안 저장소에 git 쓰기 0 (회귀 시험이 실제 저장소에 git 을 부른다).

## §4 판정 · sha 사슬

- **c 판정** (`c/judge_c.py` → `c/judge.json` `a353454f…`): ok · 문제 0 — 352/352 passed (setup · call · teardown · 계수기 사유 0) · 자체 검증 42 의 계수 = 기대표 ·
  버킷 90 의 차단 0 · 예약 ≤ ALLOW_A 상한 · 수집 오류 0 · 수집 건너뜀 = runner 모듈만 · 별칭 감사 0 · configure 전 차단 0 · 끝줄 `352 passed, 1 skipped`.
  GREEN 의 예약 합계 (참고): K1 17 · K2 3 · K3 388 · K4 15 · K5 28 · K6 275 · K7 0. 미종료 기록 1 (자체 검증 T16c 의 SIGKILL 자식 K1 1 — 그 시험이 일부러 내는 것 · 기대 계수와 같음).
  판정 도구의 변이 검사 `c/mutation_judge_c.json` (`3e65389d…`): 진짜 입력 문제 0 · 변이 16 모두 잡힘.
- **sha 사슬 (v4 §7 d):** BOOTSTRAP_A ⑤ `dd58887f…` · ⑦ `2433a8cd…` = B1_RECORD_A 입력 sha · B1_RECORD_A 결과 sha = 표 파일 = b2 인자 = c 인자 = CALLS_RED_A 머리 =
  CALLS_GREEN_A 머리 = `414750f00fa600b13ad705849cc111463330f56597713486928e3e6699a95178` → **일치** (`d/END_RECORD_A.json` `48fe4e9a…` · 실행 유효성 true · 어긋남 0).

## §5 d — 구현 결과 봉인 · 끝 기록

- `seal-sources-a` 1 회 (`d/run_seal.py` · 봉인 venv python `-I -B` · b1 과 같은 env · 0.174 s · rc 0 · stderr 0 B):

| 목록 | sha256 · bytes | 파일 |
|---|---|---|
| `d/sources/SOURCES_A.json` | `a2f7169e5b3eb789d20b8b9878bd776826d87f83fa1b45c512f70ce3d3c5953e` · 1,351 | run.py `90319a15…` · h.py `7c614cd1…` · hb.py `8b847723…` · monitor.py `e6ef8ff6…` · c5_pilot.py `73bee8dc…` · p0.py `793b326e…` · e3a.py `33b85537…` |
| `d/sources/SOURCES_A_FRAME.json` | `bf873b2d158de2fa224fe4b06bb9734ae54ea16c42db027e5e02999082404278` · 1,070 | launcher `69f996ae…` · outer v3 `609dbc46…` · judge v3 `7ba6551e…` · end writer v3 `bfe8c3f3…` |

- 두 목록의 구현 파일 sha = `IMPL_FINAL.json` (GREEN 이 시험한 바이트) = 지금 바이트 (끝 기록이 대조). 목록 자체는 신뢰의 근거가 아니다 — 목록 바이트의 sha 를 이 검토를 거쳐
  실행 요청서의 `c4a-binding` 블록에 적고, run-a · launcher_a 는 그 값을 명시 인자로만 받는다 (v4 §4-1 · §4-2).
- 사후 RES-IF1 확인 (`gates/post_d.json` `9060feb0…` · v4 가 요구하지 않은 것): rc 0 · 대상 8 같음.

## §6 이번 구현이 정한 것 (실행 요청의 결속 블록 · 이 검토에서 다시 본다)

1. `LIMITS_A` 의 `rss_gap` 5.0 s · `disk_gap` 15.0 s — v4 에 값이 없고 감시 (`mon.supervise` 249–250) 가 요구한다. E 선례 `scripts/reil_c4e_run.py` 78–79 와 같은 값 · run-a 와 launcher 가 같다 (T14 대조).
2. 판정기 v3 `MAX_CALLS["phase_a"]` = 5 — 조각 6,600 s × 5 = 33,000 ≥ 28,800 + 시작 대기 60 (T15 의 덮음 부등식). 4 회면 26,400 으로 모자란다.
3. run-a 기록 이름 집합 12 (§1).
4. 확인 ① 규칙 (R-B) · 규칙 내부 예외 = 유효성 false (D2) — v4 의 "어느 단계의 초과든 인계 0" (§5-1) · fail-closed 쪽으로 읽었다.
5. 입력 이름 (run-a `input_binding_a` · launcher `measure_inputs` 같음): `LFP_Data.xlsx` · `util_LFP.py` · `P0_RESULT.json` · `C6_MANIFEST.json` · `ARRAYS_MANIFEST.json` · `E3A_<파일>` (E3a 의 기대 sha 는 커밋된 `05_run.stdout.log` 에서).

## §7 밝힐 것 (고치지 않음 — 차단인지 판단해 주십시오)

- **절차:** A7 — v4 457 목록 밖 자체 검증 프로그램 하나 (`selfcheck_script_d` · T16d 양성 사례 · sha 고정 · §152 받아들임) · 폰트 캐시 단계 (v4 밖 · §153–§155) · b2 판정 도구 1 차 결함 (§3) ·
  사후 RES-IF1 확인 (v4 밖) · c 의 구현 · 검토를 하위 에이전트가 했다 (§1) · WIP 커밋 여럿 (§1).
- **실행 요청 단계로 넘기는 것:** 외곽 · 판정기의 phase_a 는 실행 단계의 `00_overall.json` (kind `REIL_C4A_OVERALL` · 전체 36,000 s · `{path, sha256}` 셋) 을 읽는다 — 쓰는 쪽 (wrapper)
  은 이 구현 범위 밖이고 아직 없다 · FRAME 은 넷 (v4 §4-1 의 wrapper 는 아직 없음) · §8 의 조건 `t_a0 − S0 ≤ 300` 을 launcher 가 확인 · 기록하지 않는다 (S0 는 외곽 · wrapper 의 값) ·
  U2 · U4 · U5 미채택 그대로.
- **h (REVIEW_H):** 키 20 개가 찬 뒤 모르는 옵션 경고의 원문은 중지 traceback 에 없다 (기록기에 그 자리가 없음) · 짝 없는 대리 문자 (surrogate) 는 `surrogatepass` 로 잰다 ·
  numpy 형 `n_eval` · `np.float32` wall 은 형식 오류로 분류 · 경고 `str()` 이 예외면 중지가 그 경고에서 일어난다 · solver_error 제외의 reason 은 None ·
  20 개 넘는 서로 다른 경고의 `warnings` = 처음 본 20 개 정렬 (예전 코드 = 알파벳 앞 20 개 — v4 의 저장 규칙대로 · 20 개 넘는 회귀 시험 없음).
- **run (REVIEW_R1 · R2):** D_rec 를 넘으면 STORE_A 를 게시하지 않는다 ("정확히 한 번" 은 D_rec 확인이 통과할 때) · 유효성이 요청서보다 엄격한 곳 (계획 unit 이 store 에 없음 ·
  시작과 끝 사이 입력 변화 · D_prep 초과는 COUNTS 를 거쳐 무효) · E 로더 두 벌을 복사 (`reil_c4e_run` 을 import 하면 SOURCES_A 가 바뀐다) · wave 신원의 `workers` 는
  `worker_assignment` 로 · RULE_A 의 tick 입력은 요약 (판정 입력 전부가 아님) · 출력 JSON 에 `NaN` 토큰이 들어갈 수 있다 (`mon._dump` 과 같음) · STORE_A 배타 게시는 hard link
  (`os.link` · 없으면 실패 쪽) · 메모리 (RSS) 상한 중지는 확인 ① 로 치지 않는다 (I3 사슬은 디스크만) · plan-a · seal-sources-a 의 OS 오류는 main 밖으로 나갈 수 있다 ·
  4,300 자리 넘는 정수는 기록 JSON 을 깨뜨린다 · 준비 단계의 코드 결함도 rc 3 (데이터 거부와 같은 코드 — 문구로만 구별) · `_read_bytes` 가 TypeError 를 읽기 실패 거부로 바꾼다 ·
  `sources_a` sha 는 잰 값 · FRAME 경로를 결속 블록에서 읽는다 · SOURCES_A 에 `reil_c6_profile.py` 가 없다 (E 와 같음) · counts 항등식이 늘 참 · partial 행의 경고는 집계 밖 ·
  배열 폴더의 여분 파일은 보지 않는다 · plan_a 가 P0 sha 를 고정 · out 폴더를 뒤쪽 거부 확인 전에 만든다 · ① 표본 검사는 형식이 틀린 표본 값을 건너뛴다 ·
  규칙 tick 도중의 예외는 상태를 일부만 바꾼 채 남긴다 (P5 를 UNDETERMINED 쪽으로).
- **launcher · 초안 (REVIEW_L):** T15 의 phase_a 판정은 빈 fixture 만 (모두 참 경로는 시험 없음 · 읽어서 run.py 기록 꼴과 맞음) · `SECTION` 정규식의 `$` 는 끝 줄바꿈을 받는다
  (뒤에서 거부 · run.py · v6 와 같음) · 확인 ④ · ⑤ 는 증거 폴더 전체 (전부터 있던 파일 포함) 를 센다 (보수적) · launcher 의 다른 JSON 읽기 넷 (224 · 272 · 367 · 456) 은
  RecursionError 를 거부 문구가 아니라 예외로 기록한다 (거부는 같음) · run-a 는 첫 문제에서 멈추고 launcher 는 모두 모은다 (판정은 같음).

## §8 하지 않은 것 · 다음

- 실자료 개봉 · run-a 실행 · C4-B · COMSOL (사용자 보류) · util · C6 봉인 · 배열 · 기존 증거 · E 계열 · `reil_c4_hb.py` · `reil_c4_monitor.py` · 기존 시험 · conftest 변경 0.
- 다음 (이 검토의 수용과 1저자 확인 뒤): C4-A **실행 요청서** — 결속 블록 (`approval_scope` · SOURCES_A / FRAME 의 목록 sha · 입력 sha · LIMITS_A · times_s · n_workers · tick_s ·
  disk_every_s · paths) · U2 선택 · wrapper 와 `00_overall.json` · §7 의 넘긴 것. 그 요청서와 승인 § 없이는 run-a 를 시작하지 않는다.

## §9 질문 (결과 검토 · 요청 ID `REIL-C4A-IMPL-RESULT` — 답할 때 이 ID 를 쓰고, 새 지적은 새 ID 로)

Q1. §1 · §2 의 구현이 v4 §3 I1–I5 · 정정 기록 (RES-IF1 포함) 과 맞습니까? 특히 §6 의 결정 (기록 이름 집합 · 확인 ① 규칙 · D2 · `check_arrays_a` 의 새 MANIFEST 직접 대조) 이 맞습니까?
Q2. §3 · §4 의 GREEN 1 회가 v4 §7 c 의 통과 조건 (실패 0 · 건너뜀 runner 모듈만 · 모든 nodeid 의 계수 ≤ ALLOW_A · 차단 0 · 세션 끝 대조 일치) 과 d 의 sha 사슬을 만족합니까?
Q3. b2 판정 도구 1 차 결함의 처분 (§3 — 단계 멈춤이 아니라 도구 결함으로 읽고 b2 를 다시 돌리지 않음 · 2 차는 더 엄격) 이 맞습니까?
Q4. §6 의 값 (`rss_gap` 5.0 · `disk_gap` 15.0 · `MAX_CALLS["phase_a"]` 5) 을 실행 요청의 결속 블록에서 그대로 묶어도 됩니까?
Q5. 봉인 목록 SOURCES_A (`a2f7169e…`) · FRAME (`bf873b2d…`) 을 실행 요청서의 결속 블록에 적을 정본으로 받습니까? FRAME 에 wrapper 를 더하는 일은 실행 요청 단계에서 하면 됩니까?
Q6. A7 (§7) 과 폰트 캐시 단계 · 사후 확인 (v4 밖 단계 둘) 을 받아들입니까?
Q7. §7 의 항목 가운데 실행 요청 전에 고쳐야 할 것 (차단) 이 있습니까?
Q8. **남는 지적이 작은 것뿐이라면, 차단 대신 조건부 수용 (`ACCEPT_IF` — 고칠 것 · 확인 방법) 으로 답해 주실 수 있습니까?** 그 조건은 실행 요청 전에 구현 정정 1 회 (같은 절차 —
    RED 먼저 · GREEN 1 회) 또는 문서 정정으로 반영하겠습니다.
