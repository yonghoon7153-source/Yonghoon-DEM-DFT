[AGY 독립 리뷰] REIL-COBYQA-OPTS-IMPL-v4 — ACCEPT_IF · 추론 최상(XHigh)

## 1. 판정 및 요약

- **판정:** `ACCEPT_IF` (적은 조건 4 건 `CM-IF1`–`CM-IF4` 를 구현 전에 반영하면 1저자에게 구현 승인을 물어도 됨)
- **요청 ID:** `REIL-COBYQA-OPTS-IMPL-v4` (순서 2b · 넷째 판 · 좁은 재검토)
- **대상 브랜치 / 커밋:** `claude/14-gate-code-review-9qkx05` / `0a3ba2d8dce744fdc748e269b55e08831062bb6f` (루트 트리 `32931792c6f636015959a40ae94f16ecb713744c`, 줄 번호 기준 `272b4f7eb2fbdffcf3f265b229af4d629b835c37`)
- **핵심 요약:**
  1. 원장 `docs/REIL_PREREQUISITES_STATUS_20261004.md` §220 표 17 줄(우리 창 `[A] CL-IF1` · `[A] CL-N1` · `[A] CL-N2` 3 건 및 이전 판에서 엇갈렸던 `[C] CJ-B2` · `[C] CK-B5` · `[C] CL-B1`–`CL-N2` 포함)이 요청서 v4 (`docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v4_20261224.md`) 에 모두 반영되어 닫혔다.
  2. 핵심 구현 설계(이중 fail-closed 옵션·봉인 분리, 시작점 예측·진입 즉시 복사·무호출 처리, `test_f8` A2/A0 상자 분리, `AG2` 실행 경계 및 M0–M9 절차, AE3 `test_c4a_callcount.py` 55,095 B / `SCRIPT_D` 204 B 바이트 고정)에서 차단 결함 `(a)`–`(c)` 는 발견되지 않았다.
  3. 다만 v4 에서 새로 넓힌 판정기 규칙(규칙 9 `stop_text` · 규칙 12 `valid_pieces` / `run_a_copy` / `launcher_copy`)과 AG3 사실·칸 표(`§4-10` · `FACTS_v4.json` · `FIELD_TABLE_v4.json`)를 베이스라인 소스(`scripts/reil_c4a_run.py` · `scripts/reil_c4_monitor.py` · `docs/REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt`)와 1:1 정적 대조한 결과, **v4 에서 새로 생긴 4 건의 국소 결함(`CM-IF1`–`CM-IF4`)** 과 **1 건의 비차단 확인 권고(`CM-N1`)** 를 구체 반례(바탕·파일·칸·바꾼 값)와 함께 확인했다. 모두 1–10 줄 수준의 명확한 수정으로 구현 전 닫을 수 있어 `ACCEPT_IF` 로 판정한다.

### 차단 기준 `(a)–(e)` 대조

| 기준 | 결과 | 근거 |
|---|---|---|
| (a) 새/옛 옵션·봉인 조용한 교차 사용 | 위반 없음 | `reil_c6_profile.py` 옛 세대 기본값 보존(W2), `reil_c4a_run.py` · `reil_c4a_launch.py` v2 고정 및 v1 `STORE_A` 거부, `options_binding` 1–6 및 `test_c4a_callcount.py` AE3 바이트 일치 확인 |
| (b) 예측/기록이 실제 시작점과 달라도 통과 | 위반 없음 | `predict_start`/`shift_one` 식, `fun` 첫 문장 `x_first` 복사, 평가 0 회 규칙, `test_f8` A2 넓은 상자 vs A0 상자 분기(독립 재계산 일치) 확인 |
| (c) 시험이 틀린 구현을 통과시킴 | 위반 없음 | `[A] CL-IF1`(C5 PID 표지), `[A] CL-N1`(P3 무예외), `[A] CL-N2`(규칙 8 문구), `AG2` M0 자가 시험 4 건, `tests/test_reil_c4a.py:1462` T17 보정 모두 확인 |
| (d) 고정 결정(W1–W5·Y1–Y3·§208·AE1–AE4·AF1–AF4·AG1–AG3) 충돌 | 조건부 해소 필요 (`CM-IF2`, `CM-IF4`) | 핵심 결정과 충돌 없음. 단, AG3 사본 완전성에서 `HEADER.execution_request.sha256` 등 미검증 승인 사본 누락(`CM-IF4`)과 `last_bytes`/`last_time` 의 `§4-10 (나)` 오분류(`CM-IF2`)는 구현 전 정정 필요 |
| (e) 정상 실행을 유효하지 않다고 거짓 거부 | 조건부 해소 필요 (`CM-IF3`) | `CM-IF1`·`CM-IF2` 는 무효 실행 기록에서의 거짓 거부이나, `CM-IF3`(`stop_shown` 의 `0.0` falsy 초깃값 및 `now - gap <= t_before` 부동소수점 ULP 미허용)은 가짜 시계 시험(`test_t05_judge_reads_the_real_stop_texts`) 또는 동시각 경계에서 유효한 `mon.supervise` 출력을 거짓 거부함 |

---

## 2. 범위 및 독립성

### 검토 범위
- 요청서 v4 `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v4_20261224.md` (171,431 B · 1,041 줄 · SHA-256 `4815f21e17f08d69ecf95db267bc6f35599c05b4329e61088186d4f4061345b9`) 전문 및 v3 → v4 차이 `evidence/reil_opts2_impl_request_v4_20261224/REQUEST_v3_to_v4.diff` (`-231 / +486`).
- 계산 근거 `evidence/reil_opts2_impl_request_v4_20261224/` 20 파일(`judge_model_v4.py`, `field_table_v4.py`, `FIELD_TABLE_v4.json`, `facts_v4.py`, `FACTS_v4.json`, `random_runs_v4.py`, `cases_v4.py`, `check_request.py` 및 `.out.txt` 전부) 텍스트 정독.
- 원장 `docs/REIL_PREREQUISITES_STATUS_20261004.md` §218–§223, 판정기 v3 초안 `docs/REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt` 전문(727 줄), 베이스라인 코드(`scripts/reil_c4_monitor.py`, `scripts/reil_c4_h.py`, `scripts/reil_c4_hb.py`, `scripts/reil_c4a_run.py`, `scripts/reil_c4a_launch.py`, `scripts/reil_c5_pilot.py`), 기존 시험 5 파일, `2026-12-08` 실실행 기록(`evidence/reil_c4a_20261208/run/` 7,040 행 및 `07_phase_a.*`).

### 독립성 및 준수 기록
- **대상 확인:** 1저자가 로컬에 배치한 대상 커밋 `0a3ba2d8dce744fdc748e269b55e08831062bb6f` 를 로컬 git 객체 및 오프라인 번들 Merkle 검증(확인 1–4: 트리 28 · 파일 186 · 오류 0)으로 이중 검증한 뒤 임시 격리 영역에서 읽기 전용으로만 열람했다. 작업 트리 변경(`git checkout`/`pull`/`fetch`) 0.
- **실행·접근 금지 준수:** 저장소 내 스크립트·시험·계산 근거 `.py`(`scripts/`, `tests/`, `evidence/*/`) 실행 및 `import` **0 회** · 네트워크 접속 **0 회** · 설치/venv/pip **0 회** · 실자료(`LFP_Data.xlsx`, `util_LFP.py` 및 사본) 개봉 **0 회** · COMSOL **0 회** · 대상 커밋 이후 이력 및 타 검토자 산출물(`reviews/`) 열람 **0 회**.
- **자체 읽기 전용 산술·해시 검증:** 표준 라이브러리만 사용한 독립 스크립트로 해시, JSON 구조, 2026-12-08 7,040 행 정합성, `test_f8` 상자 경계 예측, AE3 바이트(`55,095 B` / `204 B`), 부동소수점 ULP 반례만 계산 검증했다.
- **SciPy `cobyqa` 원문 미열람 고지:** 검토 호스트에 SciPy 1.17.1 `cobyqa` 소스가 설치되어 있지 않아 `cobyqa/settings.py` · `main.py` 원문은 직접 확인하지 못했다(L2·L5 및 `CM-N1` 에 명시).
- **접근 보충 파일:** 본 창에는 별도 접근 보충 텍스트가 전달되지 않아 `SUPPLEMENT_RECEIVED.txt` 는 생성하지 않았다.
- **비승인 보존 고지:** 이 문서는 **정적 설계 검토**이며, 구현 · 시험 · `emit` / `check` · 재구축 환경 사용 · 최종 봉인 · 자료 복원 · Phase A v2 · C4-A · C4-B · `util_LFP.py` 읽기 · COMSOL 의 승인이 아니다.

---

## 3. Q1–Q9 답변

- **Q1 (§11 (가) 17 줄 닫힘, 특히 표 3·4·6·7·15):** 원장 §220 표 17 줄(우리 창 `[A] CL-IF1` · `[A] CL-N1` · `[A] CL-N2` 및 답이 갈렸던 표 3 `[C] CJ-B2` · 표 4 `[C] CL-B1`/`AG2` · 표 6 `[C] CL-B3` · 표 7 `[C] CK-B5` · 표 15 v2 잔여 3 건 포함)은 모두 v4 설계에 반영되어 닫혔다. 다만 v4 의 규칙 확장 과정에서 새로운 국소 결함 4 건(`CM-IF1`–`CM-IF4`)이 유입되었다.
- **Q2 (§4-10 빠진 사실·자리, 일부 변조 수용 반례, '알 수 없는 것' 오류):** **있음 (`CM-IF2`, `CM-IF4`).** ① §4-10 `(가)` 승인 블록 사실(`execution_request.sha256` · `sources_a.sha256` · `sources_a_frame.sha256` · `approval_section`)에서 `HEADER.execution_request.sha256` · `HEADER.sources.sha256` · `PRECHECK.sources.sha256_arg` · `PRECHECK.frame.sha256_arg` · `HEADER/IDENTITY.approval_section` · `HEADER/META.argv` 의 승인 인자가 빠져 있어, `complete` 에서 이 중 하나만 변조(및 파일 해시 갱신)해도 새 두 항목과 현행 판정기 v3 23 항목 모두 받아들인다(`CM-IF4`). ② `끝 기록을 쓴 뒤에 잰 산출 용량이 상한 안인가` (`last_bytes`) 와 `끝 기록을 기록 한도 안에 다 썼는가` (`last_time`) 는 모형 버그(`CM-IF2`) 때문에 `(가)` 가 아니라 `(나)` 고정 사실로 잘못 들어가 있다.
- **Q3 (§4-7 정상 실행 거짓 거부 가능 자리 · 39 정상 기록 누락 꼴):** **있음 (`CM-IF1`, `CM-IF2`, `CM-IF3`, 참고 `CM-N1`).** ① 유효 실행에서도 `mon.supervise` 첫 유효 표본 전 `t_init == t_before` 인 부동소수점 반올림(예: `0.3` → `1.0`, `now - gap = 0.30000000000000004 > 0.3`) 또는 `t_after == 0.0` 유효 표본 뒤 지연 표본이 오면 규칙 9 `stop_text`(`judge_model_v4.py:551,555,560`) 가 정상 실행을 거짓 거부한다(`CM-IF3`). ② 실행기가 실제로 만드는 앞뒤 맞는 무효 실행 꼴 중 **두 wave 이상에 걸친 다중 unit `ROW_INTEGRITY_A` 파손**(`CM-IF1`) 과 **`END_RECORD.json` 쓰기 직후 `D_rec` 또는 `disk_new` 초과(`last_time` · `last_bytes`)**(`CM-IF2`) 가 39 정상 기록에서 누락되었고 모형이 거짓 거부한다. ③ `ENDED[5]`/`ENDED[6]` (`budget` 문구 및 `nfev == 2000` / `nit == 4000`) 은 2026-12-08 실실행에 0 행이며 호스트에서 원문 미확인(`CM-N1`).
- **Q4 (칸 표 §3-4 '보지 않는다' 까닭 오류 · 빠진 칸):** **있음 (`CM-IF4`).** `FIELD_TABLE_v4.json` 은 `HEADER.execution_request.sha256` · `HEADER.sources.sha256` · `HEADER/IDENTITY.approval_section` 을 `'승인 절의 식별'`(현행 항목이 본다고 서술), `PRECHECK.{sources,frame}.sha256_arg` 를 `'자료와 환경의 식별'`, `HEADER/META.argv[]` 를 `'명령줄의 나머지'`(`[outer.start_argv]` 인용) 로 분류했으나, 판정기 v3 (`docs/REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt`) 는 원본 파일과 `META.approval_section` · `outer_start.json` 의 `argv` 만 읽고 위 사본 칸들은 전혀 읽지 않아 까닭이 부정확하다.
- **Q5 (§4-5 P3 및 §4-7 규칙 7·9 와 `reil_c4_monitor.py` · `reil_c4a_run.py` 정합):** §4-5 P3 (무예외 · 21 경우) 와 규칙 7 (번호 없는 `stop_rule`/`worker` 사건 분기, `structural_reason` 첫 사건 대조) 은 `reil_c4_monitor.py` · `reil_c4a_run.py` 와 정합한다. 규칙 9 `stop_text` (`stop_shown`) 는 대부분 정확하나 `valid` 의 `0.0` falsy 판정과 `now - gap <= t_before` 부동소수점 오차 미허용 2 점에서 `reil_c4_monitor.py:54,58` 와 어긋난다(`CM-IF3`).
- **Q6 (§6-1 두 표의 '그 항목만 거짓' · 함께 바꾸는 파일 · `test_f8` 표 5 닫힘):** 정적 대조 기준 40 폴더 거부 + 49 직접 거부 + 57 v4 추가 거부의 구조와 함께 바꾸는 파일 명세가 일치하며, `test_f8` 의 전체 크기 셋 3 종 및 A2(`start_projected=[]`) vs A0 상자 오용(`[1, 2]`) 대조(독립 산술 검증 일치)가 표 5 를 닫는다. 다만 `CM-IF1`–`CM-IF4` 반영 시 `accepts` 에 다중 unit 파손·`last_bytes`/`last_time`·`t_after=0`/ULP 경계 꼴을 추가하고 `FIELD_TABLE_v4`/`FACTS_v4` 등록 파일을 함께 갱신해야 한다.
- **Q7 (§7-2 '실행의 뜻' · §7-3 우회로 잔존 여부 · §6-2 C5 시험 거짓 통과 여부):** 우회로 없음 · 거짓 통과 해소 확인. `AG2` 에 따라 시스템 파이썬 판정기 단독 실행 예외가 완전히 제거되었고(M0 자가 시험 4 건 포함), `dev/INDEX.jsonl` · `dev/NN/` · `gates/` 삼중 번호 일치와 단일 마감 재계산이 막는다. §6-2 C5 `test_05_global_stops` 도 가짜 함수 안 예외 대신 `_orch` 반환 직후 첫 단언으로 두 자식 PID 표지를 확인해 `monitor_fail` 거짓 통과 및 사유 덮어쓰기를 닫았다.
- **Q8 (v4 수정이 새로 만든 문제):** **4 건 (`CM-IF1`–`CM-IF4`) + 비차단 1 건 (`CM-N1`).** 네 조건 항목 모두 v3 에 없었고 v4 에서 규칙 9·12 와 `FACTS_v4`/`FIELD_TABLE_v4` 를 확장하면서 새로 생긴 결함이다.
- **Q9 (§12 `AD1` · `AD2` · `AD3` · `AD5` 권고·단서 — v3 대비 의견 변화):** **달라진 의견 없음.** v3 와 동일하게 네 권고와 단서(`AD1` 후보 봉인 2b 생성·순서 3 전 미사용, `AD2` 보존 `util` 사본 합성 입력 시험 유지·승인 글 명시, `AD3` 정확 경계값 원 단위 일치 시 안 옮김, `AD5` 강제 중단 미반환 행만 시작점 미기록) 모두 지지한다.

---

## 4. 주장 L1–L7 확인 표

| ID | 주장 요약 | 판정 | 무엇으로 봤는지 (근거 및 한계) |
|---|---|---|---|
| **L1** | 원장 §220 표 17 줄 모두 요청서 반영 | **확인함** | `docs/REIL_PREREQUISITES_STATUS_20261004.md` §220 표 17 줄과 `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v4_20261224.md` §11 (가) 17 줄, §4-5/§4-7/§4-10/§6/§7 본문, `REQUEST_v3_to_v4.diff` (`-231 / +486`) 전문을 직접 대조함 |
| **L2** | §4-7 규칙이 정상 기록(39 · 전체 크기 셋 · 무작위 600 · 2026-12-08 7,040 행) 거부 안 함 | **확인 못 함** | `judge_model_v4.py` · `random_runs_v4.py` · `.out.txt` 전문과 `2026-12-08` 7,040 행·12 감시 줄을 정적 대조했으나, 저장소 `.py` 실행 금지로 모형/600 실행 재현 불가 및 호스트 SciPy `cobyqa` 부재로 `ENDED[5]`/`ENDED[6]` 원문 미확인. 또한 정적 대조에서 정상 실행 거짓 거부 반례 3 건(`CM-IF1`, `CM-IF2`, `CM-IF3`)을 확인함 |
| **L3** | 사실 102+57 의 일부 변조 전부 거부 · 한 칸 거부 1,335 중 사실 미소속 0 | **확인 못 함** | `facts_v4.py` · `FACTS_v4.json`(102+57, 미소속 0) · `facts_v4.out.txt` 를 정적 대조했으나 모형 실행 금지로 12,136+57 케이스 동적 재실행 불가. 또한 승인 사본 빠진 자리(`CM-IF4`: `HEADER.execution_request.sha256` 등 변조 시 전부 통과)와 `last_bytes`/`last_time` 의 `(나)` 오분류(`CM-IF2`)를 확인함 |
| **L4** | 거부 146 · 깨진 파일 75 가 적은 항목·번호·이름에서 걸리고, 미확인 338 칸에 까닭 있음 | **확인 못 함** | `FIELD_TABLE_v4.json`(1,673 = 1,259 + 76 + 338, 까닭 19 종) · `field_table_v4.py` · `judge_model_v4.py`(146 경우) · `.out.txt` 를 정적 대조했으나 모형 재실행 불가. 또한 `FIELD_TABLE_v4` 의 `'승인 절의 식별'`·`'명령줄의 나머지'` 까닭이 판정기 v3 가 실제로 읽지 않는 사본 칸을 현행 항목 커버로 잘못 설명함(`CM-IF4`) |
| **L5** | 모형 기록과 부분 기록·감시 줄·중지 글 규칙이 `reil_c4_monitor.py` · `reil_c4a_run.py` 와 일치 | **확인 못 함** | `reil_c4_monitor.py`(410 줄) · `reil_c4a_run.py`(2,047 줄) · `reil_c4_hb.py`(1,505 줄) · `reil_c4a_launch.py`(1,186 줄) · `2026-12-08` 15 파일 전문을 `judge_model_v4.py` 와 1:1 정적 대조한 결과, 핵심 구조는 일치하나 3 곳(`CM-IF1` `broken` 순서, `CM-IF2` `fr2` 후단 상태 재계산, `CM-IF3` `stop_shown` `0.0` 초깃값·ULP)에서 실제 코드와 불일치함 |
| **L6** | 시험이 거부 번호·이름 단언 · 전체 크기 투입 · GREEN 625 전 단계 통과 · RED 소스 예상 | **확인함** | 요청서 §6-1·§6-2·§6-3·§7-1·§8 과 기존 시험 5 파일 줄 번호, `51` 함수·`210` 이름·K1 `371`·GREEN `625`·RED `449`, `test_f8` A2/A0 상자 수치, AE3 `test_c4a_callcount.py` `55,095 B` (`60b3e4aa…`) · `SCRIPT_D` `204 B` (`9937e96f…`) 을 직접 대조 검증함(실행 확인은 승인 후 몫) |
| **L7** | 2b 코드·시험 명령 전부 실행으로 셈 · 게이트와 20 회/60 분 우회로 없음 | **확인함** | 요청서 §7-2 `'실행의 뜻'` · §7-3 삼중 번호 일치/단일 마감/재계산 · M0 자가 시험 4 건 추가와 원장 §221 `AG2` 를 직접 대조해 시스템 파이썬 판정기 단독 실행 예외 제거를 확인함 |

---

## 5. 이전 `[A]` 지적 닫힘 표 (요청서 §11 (가))

| §220 표 | 구 ID | 지적 요약 | 상태 | 닫힘 근거 |
|---|---|---|---|---|
| 10 | `[A] CL-IF1` | C5 `test_05_global_stops` PID 표지 확인이 가짜 표본 함수 예외로 `monitor_fail` 거짓 통과 유발 가능 | **닫힘** | `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v4_20261224.md:832` (§6-2 `FAKE_UTIL` · `test_05_global_stops`): 7 경우 모두 목적함수 첫 진입 시 표지 기록, 가짜 중지 함수는 최대 10 s 대기만 하고 예외 미발생, 시험 본문이 `_orch` 반환 직후 첫 단언으로 두 표지 존재 확인 |
| 11 | `[A] CL-N1` | P3 내부 예외 발생 시 `SUPERVISOR_A` 줄 기록 전 크래시 가능 | **닫힘** | `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v4_20261224.md:272` (§4-5 P3) 에 예외 금지 명시 및 `test_t05_structural_partials_are_mapped` 에 `entry_is_not_a_dict` · `malformed_lower_bound` · `count_is_not_an_integer` 3 건 추가(14 → 21 경우) |
| 12 | `[A] CL-N2` | 규칙 8 `handoff_list` 의 `'계획한 unit'` 표현이 `planned_units` (77) 와 혼동 | **닫힘** | `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v4_20261224.md:365` (§4-7 규칙 8 `handoff_list`): `'실행 계획에 오른 unit (미실행 제외) 가운데 나머지다 — 2 의 planned_units (77) 와 다른 것이다'` 로 명확화 |

*(참고: 원장 §220 의 나머지 14 줄 — `[C] CJ-B2`, `[C] CK-B5`, `[C] CL-B1`–`CL-N2`, `[우리]` 항목 — 도 §11 (가) 및 해당 본문에서 반영됨을 함께 확인함.)*

---

## 6. 새 지적 목록 (`CM-`)

### `CM-IF1` — 규칙 12 `valid_pieces` 의 파손 unit 목록 `broken` 순서 불일치 (실행 순서 vs 표 순서)
- **등급 / 차단 여부:** 조건 (`ACCEPT_IF` 구현 전 반영 조건 · 유효 실행 거짓 거부는 아니나 앞뒤 맞는 무효 실행을 거짓 거부)
- **v3 에도 있던 것인가:** **아니오 (v4 에서 새로 생김 — 규칙 12 `valid_pieces` 신설)**
- **근거 위치:**
  - `evidence/reil_opts2_impl_request_v4_20261224/judge_model_v4.py:766` (`validity_copies`: `broken = [u for u in units if u in ri["units"] and ri["units"][u]["integrity_ok"] is not True]`, 여기서 `units` 는 `PIN["units"]` **표 순서**)
  - 대조: `scripts/reil_c4_hb.py:1108`, `scripts/reil_c4_hb.py:1166` (`store["phase_a"]` 는 Wave 1 비-`rho` unit 뒤 `rho` wave 가 붙는 **실행 순서**), `scripts/reil_c4a_run.py:1388` (`row_integrity_a`), `scripts/reil_c4a_run.py:1531` (`validity_a`: `bad = [u for u, v in (integrity.get("units") or {}).items() if not (v or {}).get("integrity_ok")]`), `evidence/reil_opts2_impl_request_v4_20261224/judge_model_v4.py:1370` (`books()`)
- **재현 반례 (정상 무효 기록이 거짓 거부됨):**
  - **바탕 기록:** `complete` (줄인 표 11 unit 또는 `full_complete` 77 unit)
  - **파일 · 칸 · 바꾼 값:** Wave 1 unit `J_V|A0|1` 의 완료 행(`task_id = 384`, `STORE_A.phase_a["J_V|A0|1"][0].wall` · `ROWS_A.rows[384].wall`) 과 앞 행의 `rho` unit `rho|A0|0` 의 완료 행(`task_id = 896`, `STORE_A.phase_a["rho|A0|0"][0].wall` · `ROWS_A.rows[896].wall`) **둘 다 `0.5` 로 바꾸고** `reil_c4a_run.py` / `books()` 규칙대로 `ROW_INTEGRITY_A`, `SUPERVISOR_A`, `RULE_A`, `OPERATION`, `END_RECORD`, `RUN_A`, `META` 를 일관되게 생성.
  - **결과:** 실제 실행기(`reil_c4a_run.py:1531`) 와 모형 `books()`(`judge_model_v4.py:1370`) 는 `END_RECORD.validity.reasons` 에 `['J_V|A0|1', 'rho|A0|0']` (실행 순서) 를 적지만, `judge_model_v4.py:766` 은 `['rho|A0|0', 'J_V|A0|1']` (표 순서) 를 기대해 `start_match 12 valid_pieces` (`유효성`) 에서 거짓 거부한다. (`invalid_bad_wall_time` 은 1 unit 만 깨져 순서 차이가 드러나지 않았다.)
- **고칠 것:** `validity_copies` 에 실행 순서 `order` (`[u for us in per_wave for u in us]`) 를 넘겨 `broken = [u for u in order if ri["units"][u]["integrity_ok"] is not True]` 로 고친다(판정기 v4 구현 및 모형 동일 반영).
- **확인 방법:** 위 2-unit(`J_V|A0|1` + `rho|A0|0`) 파손 무효 기록을 `accepts` (정상 무효 꼴) 에 추가해 모형과 판정기 v4 (`test_t05_judge_direct_cases`) 가 모두 받아들이는지 확인.

---

### `CM-IF2` — 규칙 12 `run_a_copy` / `launcher_copy` 내부 모순 및 `reil_c4a_run.py` 후단 상태 재계산 불일치 + §4-10 `(나)` 오분류
- **등급 / 차단 여부:** 조건 (`ACCEPT_IF` 구현 전 반영 조건 · 모형 내부 모순 + 실제 실행기 출력 불일치 + AG3 `§4-10` 오분류)
- **v3 에도 있던 것인가:** **아니오 (v4 에서 새로 생김 — 규칙 12 `run_a_copy`/`launcher_copy` 및 `FACTS_v4` 신설)**
- **근거 위치:**
  - `evidence/reil_opts2_impl_request_v4_20261224/judge_model_v4.py:781-797` (`run_a_copy` `:782` `a[k] == end[k]`, `:783` `a["ok"] is val["valid"]`, `:784` `rows["state"] == before["record_state"]`, `:795-797` `launcher_copy` 가 `end["validity"]` 와 비교 vs `:787-793` 이 `"RECORD_INCOMPLETE" if late else "OUTPUT_LIMIT_EXCEEDED" if first or over else "COMPLETE"` 를 계산)
  - 대조: `scripts/reil_c4a_run.py:1915-1932` (`_finish_a` 에서 `END_RECORD.json` 쓰기 `fr2` 뒤 `final_state` · `validity` · `handoff` 를 다시 계산해 `RUN_A` 에 반환), `scripts/reil_c4a_launch.py:463`, `scripts/reil_c4a_launch.py:1135` (`META.child_result` · `child.rc` · `stage.terms.child_ok` 는 `RUN_A` 기반), `evidence/reil_opts2_impl_request_v4_20261224/judge_model_v4.py:1402-1417` (`books()` 의 `odd={"last_bytes": ...}` / `odd={"last_time": ...}`)
  - 파급: `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v4_20261224.md:394` (`run_a_copy` 설명), `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v4_20261224.md:531` · `:550` (`§4-10 (나)` 의 두 줄), `evidence/reil_opts2_impl_request_v4_20261224/facts_v4.py:466`, `evidence/reil_opts2_impl_request_v4_20261224/facts_v4.py:528`
- **재현 반례 (실제 실행기가 내는 앞뒤 맞는 기록이 거짓 거부됨):**
  - **바탕 기록:** `complete`
  - **파일 · 칸 · 바꾼 값:** `END_RECORD.json` 쓰기(`fr2`) 단계에서만 용량 또는 기록 한도를 초과한 실제 실행기(`reil_c4a_run.py:1915-1932`) · `books(..., odd={"last_bytes": 1073741825})` 또는 `books(..., odd={"last_time": 27901.0})` 출력 그대로 — 즉 `END_RECORD.json` 은 쓰기 전 상태(`records_before_end.record_state = "COMPLETE"`, `validity.valid = True`) 그대로 두고, `RUN_A.record.{state, output_bytes_after / final_snapshot, limit_violations, problems}`, `RUN_A.{ok, validity, handoff}`, `META.{child.rc, child_result, stage.terms.{child_ok, rc_0}, stage.complete, handoff_allowed}` 의 18 자리(27 칸) 를 실행기 반환값대로 갱신한 기록.
  - **결과:** `:784` 가 `rows["state"] == before["record_state"]` 를 강제해 `:787-793` 의 `late`/`over` 분기가 도달 불가능한 죽은 코드가 되며, `:782` · `:784` · `:795` 가 `start_match 12 run_a_copy` 에서 거짓 거부한다. 그 결과 `facts_v4.py` 는 `last_bytes` · `last_time` 두 사실을 `bytes` (`§4-10 (가)`) 와 모순되게 `§4-10 (나) 고정한 사실` 로 잘못 분류했다.
- **고칠 것:** 규칙 12 `run_a_copy` 에서 `:784` 의 `before["record_state"]` 일치 요구를 제거하고 `:787-793` 에서 구한 최종 상태(`final_state`)로 최종 유효성(`final_val`)과 최종 인계(`final_ho`)를 다시 계산해 `RUN_A.{ok, validity, handoff}` 및 `META.{child_result, child.rc, stage.terms.child_ok}` 와 대조한다(실제 `reil_c4a_run.py:1921-1932` 와 정확히 일치). 아울러 `§4-10` 과 `facts_v4.py` 에서 두 사실을 `(가) 갈리는 사실` 로 옮기고 `accepts` 에 `invalid_last_bytes` · `invalid_last_time` 을 추가한다.
- **확인 방법:** `books(..., odd={"last_bytes": LIMITS["disk_new"] + 1})` 및 `odd={"last_time": dl["D_rec"] + 1.0}` 두 기록을 모형과 판정기 v4 (`test_t05_judge_direct_cases`) 가 받아들이고(실행 유효성은 `meta.stage`/`meta.child_rc` 등 현행 항목이 `STOP` · 인계 0 으로 차단), `output_over_the_limit_called_complete` 거부 경우와 `facts_v4` 일부 변조 100% 거부가 그대로 유지되는지 확인.

---

### `CM-IF3` — 규칙 9 `stop_text` (`stop_shown`) 의 `0.0` falsy 초깃값 및 `now - gap <= t_before` 부동소수점 ULP 오차 미허용
- **등급 / 차단 여부:** 조건 (`ACCEPT_IF` 구현 전 반영 조건 · 가짜 시계 시험 및 동시각 경계에서 유효한 정상 실행 거짓 거부 `(e)` 유발)
- **v3 에도 있던 것인가:** **아니오 (v4 에서 새로 생김 — 규칙 9 `stop_text` 신설)**
- **근거 위치:**
  - `evidence/reil_opts2_impl_request_v4_20261224/judge_model_v4.py:551` (`valid = {"메모리": 0.0, "디스크": 0.0}`), `:555` (`gap == now - valid[name] if valid[name] else 0 <= now - gap <= x["t_before"]`), `:560` (`'첫 표본 지연' if not valid[name] else ...`), `:581` (`ln["t_stop"] - valid[late[1]]`)
  - 대조: `scripts/reil_c4_monitor.py:54` (`self.has_valid = False` 명시 불리언), `scripts/reil_c4_monitor.py:58` (`gap = t_after - self.last_valid`), `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v4_20261224.md:622` (`test_t05_judge_reads_the_real_stop_texts` — 가짜 시계로 `mon.supervise` 호출)
- **재현 반례 (유효한 `mon.supervise` 정상 실행이 거짓 거부됨):**
  - **반례 A (부동소수점 ULP — 유효 실행 거짓 거부):** 바탕 기록 `complete`, 파일 `SUPERVISOR_A.jsonl`, 첫 줄(`wave 1`) `samples.rss[0]` 을 `t_before = 0.3, t_after = 1.0, latency = 0.7, gap_since_valid = 0.7, value = 4096` (`mon.Watch("메모리", 5.0, 0.3).observe(0.3, 4096, 1.0)` 의 정확한 실제 출력; `t_init == t_before == 0.3`) 으로 두면 IEEE 754 float64 에서 `now - gap = 1.0 - 0.7 = 0.30000000000000004 > 0.3 == x["t_before"]` 이 되어 `:555` 가 `False` 를 반환, 정상 유효 실행을 `start_match 9 stop_text` 에서 거짓 거부한다(동일 실패 5 쌍 독립 확인: `(0.1, 1.4)`, `(0.3, 0.9)`, `(0.3, 1.0)`, `(0.3, 1.6)`, `(0.6, 1.9)`).
  - **반례 B (`0.0` falsy 초깃값):** 바탕 기록 `late_memory_sample`, `SUPERVISOR_A.jsonl` 마지막 줄 `samples.rss` 를 `[t_before=0.0, t_after=0.0, latency=0.0, gap_since_valid=0.0, value=4096]` 과 `[t_before=5.5, t_after=6.0, latency=0.5, gap_since_valid=6.0, value=4096]`, `global_stop = "메모리 늦은 성공 표본 — 마지막 유효 표본 뒤 6.00 s > 5.0 s"` (`Watch` 의 정확한 실제 출력) 로 두면 `valid["메모리"] == 0.0` 이 거짓으로 평가되어 `:560` 이 `"메모리 첫 표본 지연 — ..."` 을 기대하고 거짓 거부한다.
- **고칠 것:** `valid = {"메모리": None, "디스크": None}` 로 바꾸어 `:555` · `:560` 을 `valid[name] is not None` 으로 판정하고(`:581` 은 `valid[late[1]] or 0.0`), 첫 유효 표본 이전 구간 검사를 부동소수점 4 ULP(또는 `1e-12`) 허용을 둔 `-1e-12 <= now - gap <= x["t_before"] + max(1e-12, 4 * math.ulp(max(abs(now), abs(gap), 1.0)))` 로 수정한다(판정기 v4 및 모형 동일 반영).
- **확인 방법:** 위 반례 A (`t_init = t_before = 0.3, t_after = 1.0`) 와 반례 B (`t_after = 0.0` 유효 표본 뒤 지연 표본) 를 `test_t05_judge_reads_the_real_stop_texts` 에 가짜 시계 케이스로 추가해 통과 확인.

---

### `CM-IF4` — AG3 `§4-10` / `FACTS_v4.json` 승인 사본 빠진 자리 및 `FIELD_TABLE_v4.json` 까닭 부정확
- **등급 / 차단 여부:** 조건 (`ACCEPT_IF` 구현 전 반영 조건 · AG3 닫는 기준 `'빠진 자리 · 잘못 넣은 것'` 해당 · 단 원본 파일 자체는 판정기 v3 가 직접 검증하므로 위조 실행 승인 우회는 아님)
- **v3 에도 있던 것인가:** **아니오 (v4 에서 새로 생김 — `§4-10` AG3 사실 표 및 `FIELD_TABLE_v4` v4 신설)**
- **근거 위치:**
  - `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v4_20261224.md:493` (`§4-10 (가)` 승인 블록 칸 17: `execution_request.sha256` 2 자리, `request_sha256` 3 자리, `sources_a.sha256` 4 자리, `sources_a_frame.sha256` 4 자리)
  - `evidence/reil_opts2_impl_request_v4_20261224/FACTS_v4.json` · `evidence/reil_opts2_impl_request_v4_20261224/facts_v4.py:236` (`approved()` 가 `HEADER.execution_request` · `HEADER.sources` · `PRECHECK.sources` · `PRECHECK.frame` · `HEADER/IDENTITY.approval_section` · `HEADER/META.argv` 를 제외)
  - `evidence/reil_opts2_impl_request_v4_20261224/FIELD_TABLE_v4.json` · `evidence/reil_opts2_impl_request_v4_20261224/field_table_v4.out.txt:95-96` (`'명령줄의 나머지'` 2 칸, `'승인 절의 식별'` 14 칸, 및 `'자료와 환경의 식별'` 안의 `PRECHECK.sources.sha256_arg` · `PRECHECK.frame.sha256_arg`)
  - 대조: `scripts/reil_c4a_run.py:1789-1791`, `scripts/reil_c4a_launch.py:970-971`, `docs/REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt:348`, `:431`, `:558`, `:581` (판정기 v3 는 원본 파일과 `META.approval_section`, `outer_start.json` 의 `argv` 만 대조하고 위 사본 칸들은 전혀 읽지 않음)
- **재현 반례 (일부 사본만 변조해도 판정기 v3 23 항목 + v4 2 항목 모두 통과):**
  - **바탕 기록:** `complete`
  - **파일 · 칸 · 바꾼 값:** `HEADER.json` 의 `execution_request.sha256` 을 `"0" * 64` 로 변경(또는 `HEADER.json` 의 `sources.sha256`, `PRECHECK.json` 의 `sources.sha256_arg` / `frame.sha256_arg`, `HEADER.json` · `IDENTITY.json` 의 `approval_section` 을 `"§99"` 로 변경하고, `HEADER.json` / `IDENTITY.json` 을 바꾼 경우 `END_RECORD.records_before_end.files` 와 `RUN_A.record.files` 의 해당 파일 sha256 만 재계산).
  - **결과:** `start_match` · `options_binding` 뿐 아니라 판정기 v3 의 현행 23 항목(`phase_a.approval_binding`, `phase_a.frame`, `phase_a.section_unchanged`, `meta.identity`, `outer.start_argv`) 모두 `MATCH` 로 받아들인다.
- **고칠 것 (택 1, 안 1 권장):**
  - **안 1 (권장):** 규칙 12 `approval_copy` 에 `HEADER.execution_request.sha256 == HEADER.approval.request_sha256`, `HEADER.sources.sha256 == PRECHECK.sources.sha256_arg == bind["sources_a"]["sha256"]`, `PRECHECK.frame.sha256_arg == bind["sources_a_frame"]["sha256"]`, `HEADER.approval_section == IDENTITY.approval_section == META.approval_section` 을 추가하고 `FACTS_v4.json` · `FIELD_TABLE_v4.json` · `§4-10` 을 갱신한다(단 5 줄 추가). `HEADER.argv` / `META.argv` 의 나머지 승인 인자도 함께 대조하거나 `'이 기록만으로는 알 수 없는 것'` 에 명시한다.
  - **안 2:** 해당 사본 칸을 검증 대상에서 명시 제외하려면 `§4-10` `'이 기록만으로는 알 수 없는 것'` 에 명시하고 `FIELD_TABLE_v4.json` 의 `'승인 절의 식별'` · `'명령줄의 나머지'` 까닭에서 현행 항목이 해당 사본을 본다는 서술을 `'원본 파일·outer_start 만 현행 항목이 직접 대조하며 이 사본 칸은 별도 대조하지 않는다'` 로 정확히 정정한다.
- **확인 방법:** 안 1 적용 시 `HEADER.execution_request.sha256` 등 단독 변조가 `start_match 12 approval_copy` 에서 거부되고 `FACTS_v4.json` 자리 수에 반영됨을 확인.

---

### `CM-N1` (비차단) — `ENDED[5]` / `ENDED[6]` (`budget` 종료 문구 · `nfev == 2000` / `nit == 4000`) 실실행 미출현 및 검토 호스트 원문 미확인
- **등급 / 차단 여부:** 비차단 (참고 권고)
- **v3 에도 있던 것인가:** **아니오 (v4 에서 새로 생김 — 규칙 6 `row_result` `'끝난 까닭'` 신설)**
- **근거 위치:** `evidence/reil_opts2_impl_request_v4_20261224/judge_model_v4.py:70-71`, `evidence/reil_opts2_impl_request_v4_20261224/judge_model_v4.py:340`, `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v4_20261224.md:953` (§9 6⑦)
- **설명:** 2026-12-08 실실행 5,141 수렴 행은 `status == 0` 만 존재하며 `budget` 행은 0 건(`max_nfev = 1,952`, `max_nit = 1,282`)이었다. `check_request.out.txt` 는 저자 환경에서 COBYQA 원문을 확인했다고 기록했으나 본 검토 호스트에는 SciPy 1.17.1 `cobyqa` 소스가 없어 독립 확인이 불가능했다.
- **고칠 것 / 권고:** 구현 승인 또는 M8 결과 보고 시 `scipy/_lib/cobyqa/settings.py:13-21` · `main.py:1451-1468` 에서 `status 5` (`nfev == maxfev` 항상 성립 여부, 특히 `maxfev` 도달 직전 비유한/선형제약 분기 포함) 와 `status 6` (`nit == maxiter`) 문구 및 조건이 정확히 일치함을 짧은 인용으로 남기는 것을 권고한다.

---

## 7. 반례 요약표 (재현용: 바탕 기록 · 파일 · 칸 · 바꾼 값)

| ID | 성격 | 바탕 기록 | 파일 | 칸 및 바꾼 값 | 현재 모형 판정 | 기대 판정 |
|---|---|---|---|---|---|---|
| `CM-IF1` | 앞뒤 맞는 무효 실행 거짓 거부 | `complete` | `STORE_A.json`, `ROWS_A.json` (+ 실행기 재계산 파일) | `J_V\|A0\|1` (`task_id=384`) 과 `rho\|A0\|0` (`task_id=896`) 두 행의 `wall = 0.5` 로 바꾸고 `books()` / `reil_c4a_run.py` 규칙대로 일관 재구성 (`END_RECORD.validity.reasons` 에 `['J_V\|A0\|1', 'rho\|A0\|0']`) | 거부 (`start_match 12 valid_pieces`) | 받아들임 (`valid=False` 는 현행 항목이 차단) |
| `CM-IF2` | 앞뒤 맞는 무효 실행 거짓 거부 + AG3 오분류 | `complete` | `RUN_A` (`07_phase_a.stdout.log`), `07_phase_a.meta.json` | `END_RECORD` 는 `"COMPLETE"` 유지, `books(..., odd={"last_bytes": 1073741825})` 또는 `odd={"last_time": 27901.0})` 대로 `RUN_A` · `META` 18 자리(27 칸) 갱신 | 거부 (`start_match 12 run_a_copy`) | 받아들임 (`valid=False` 는 현행 항목이 차단, `§4-10 (가)` 분류) |
| `CM-IF3` (A) | **유효 정상 실행 거짓 거부** | `complete` | `SUPERVISOR_A.jsonl` | 첫 줄 `samples.rss[0]` 을 `t_before=0.3, t_after=1.0, latency=0.7, gap_since_valid=0.7, value=4096` (`Watch(..., 0.3).observe(0.3, 4096, 1.0)` 실제 출력) 으로 설정 | 거부 (`start_match 9 stop_text`) | 받아들임 |
| `CM-IF3` (B) | **정상 중지 실행 거짓 거부** | `late_memory_sample` | `SUPERVISOR_A.jsonl` (+ `global_stop` 사본) | 마지막 줄 `samples.rss` 를 `[t_before=0.0, t_after=0.0, latency=0.0, gap_since_valid=0.0, value=4096]` + `[t_before=5.5, t_after=6.0, latency=0.5, gap_since_valid=6.0, value=4096]`, `global_stop = "메모리 늦은 성공 표본 — 마지막 유효 표본 뒤 6.00 s > 5.0 s"` | 거부 (`start_match 9 stop_text`) | 받아들임 |
| `CM-IF4` | 일부 사본 변조 수용 (AG3 빠진 자리) | `complete` | `HEADER.json` (+ `END_RECORD.json`, `RUN_A` 파일 해시) | `HEADER.execution_request.sha256 = "0"*64` (또는 `HEADER.sources.sha256`, `PRECHECK.sources.sha256_arg`, `PRECHECK.frame.sha256_arg`, `HEADER/IDENTITY.approval_section = "§99"`) 및 해당 파일 sha256 재계산 | **받아들임** (v3 23 항목 + v4 2 항목 모두 `MATCH`) | 거부 (`start_match 12 approval_copy`) 또는 §4-10 한계 명시 |
