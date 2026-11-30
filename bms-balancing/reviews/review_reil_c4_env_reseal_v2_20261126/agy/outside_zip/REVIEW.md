[AGY 독립 리뷰] REIL-C4ENV-RESEAL-v2 — REVISION_REQUIRED · 추론 최상(XHigh)

- **독립성 확인**: 이번 라운드의 Codex 판정문이나 Claude 통합 초안을 탐색·열람하지 않았다. 검토 입력은 커밋 `ca81e0e57320d19d9457bd0fe6c9272fcf4f69ce` 의 지정 객체 (및 v1 대조기 비교용 직전 부모 커밋 `d0ef9e8561f3aaae9cb0eb82c8577984b5e84cb4`, 양측 공통 선행 자료인 v1 사전 검토 회신 `reviews/review_reil_c4_env_reseal_prereview_20261124/`) 만 격리 추출해 정적으로 읽었다. 로컬 클론 `/home/yonghoon71/bms` 의 현재 `HEAD` (`b6b45855…`) 는 `ca81e0e5…` 이후 커밋을 포함하고 있어 작업트리와 `ca81e0e5…` 이후 이력은 일절 열람하지 않았다.
- **실행 경계 준수**: 순수 정적 검토만 수행했다. 제공된 실행기·하네스·대조기·시험 도구 실행 및 import, 설치·venv·pip·emit/check·precheck·C4-A·COMSOL, 저장소 수정·커밋 모두 0회다.

---

## ① 판정과 수용 범위 (Q6 · Q7 · Q8 회신 포함)

### 판정: `REVISION_REQUIRED`

문서 정정 1회만으로 닫을 수 없는 **실행기·하네스 코드 측 차단 결함 5건 (`ENV18-V2-B2`~`B6`)** 과 **§6 승인 문안의 v1 경로 잔존 (`ENV18-V2-B1`)** 이 정적 분석에서 확인되어, 실행 승인 요청 전에 수정과 실행기 합성 자체 시험·변이 증명 재확인이 필요하다. 이 판정은 실행·설치·precheck·C4-A·실자료 실행의 승인이 아니다.

### 요청서 질문(§7-v2)에 대한 직접 회신

- **Q6 (실행기·하네스 계약과 시험이 §137 Q4 점검 목록을 덮는가? 실행 승인 전 더 고정할 것은?)**: **아니오 — 부분 충족이며 실행 승인 전 추가 고정이 필요하다.**
  - 원점(`t0`), 단계 배정 합계(1,800 s), `10_end.json`(`PRE_COMMIT`)/`11_after_commit.json`(커밋 밖)/`outer_return.json`(하네스) 3단 분리, `precheck` 한도(60 s / 90 s), `du -sb` 의 `SP/c4env18_outer/` 합산, `STOP.json` 단일 기록과 `followups` 분리, 출력 경로 부재 확인의 **기본 구조는 갖춰졌다.**
  - 그러나 정적 분석에서 Q4 점검 목록 핵심 항목에 **5건의 구체적 코드 결함**이 확인됐다:
    1. **timeout과 절대 반환의 구분 + 프로세스 그룹 종료 (`ENV18-V2-B4`)**: `harness.py` 와 `run.py` 가 둘 다 `start_new_session=True` 를 쓰고 `run.py` 에 `SIGTERM` 핸들러가 없어, `harness.py` 의 `os.killpg` 가 활성 `Run.child()`(S0-`bundled`, S1–S9) 프로세스 그룹에 도달하지 못한다. `T11` 은 `start_new_session=True` 없는 `fake_runner` 를 써 이 경로를 가렸다.
    2. **S10 보호 경로 끝 대조 누락 (`ENV18-V2-B2`)**: 10월 실행기(`00_runner.py:272-275`)에 있던 S10 보호 경로 작업트리 변경(`git status -- *GUARDED`) 대조가 빠지고 `git rev-parse HEAD:<tree>` 만 남아, 실행 중 보호 폴더(옛 봉인·원문·`scripts/`)가 더러워져도 S10 이 `protected_changed: []`, `ok: true`, `rc 0` 으로 통과한다.
    3. **S10 `S10-pre-commit` 실패 시 상태 불일치 (`ENV18-V2-B6`)**: S0–S9 통과 뒤 `S10-pre-commit` 디스크/시간 초과로 `STOP.json` 이 쓰여도 `ok_so_far` 가 지역 인자 `stopped` 만 보아 **정상 성공 커밋 제목**을 달고 `11_after_commit.json` 의 `stopped` 를 `null` 로 남긴다.
    4. **승인 범위 밖 기존 스테이지 커밋 위험 (`ENV18-V2-B5`)**: `checks()` 와 `s10()` 이 전체 인덱스의 기존 staged 항목을 검사하지 않아 `git commit -q -F -` 가 `N`·`E` 밖의 무관한 staged 변경을 재봉인 커밋에 조용히 합칠 수 있다.
    5. **남은 시간 전달 누락 (비차단 `ENV18-V2-N1`)**: `checks()` 의 git/dpkg 호출, `du()`, S10 의 일부 git 호출이 `min(group_left, total_left)` 를 일관되게 전달하지 않는다.

- **Q7 (승인 블록 방식이 승인 결속으로 충분한가?)**: **설계 방향(원장의 단일 승인 블록 대조 + 자기 SHA 비내장)은 합리적이나, 현재 구현(`run.py:364-374`)은 두 가지 정적 반례 때문에 불충분하다 (`ENV18-V2-B3`).**
  - (1) `git log -S"```c4env-reseal-approval"` 은 울타리 문자열 **출현 횟수 변화**만 탐지하므로, 승인 커밋 이후 후속 커밋이 승인 블록 안 JSON 본문(`request.sha256`, `runner_sha256`, `user_text` 등)을 수정해도 감지하지 못하고, `00_approval.json` 에 **앞선 커밋 SHA + 뒤 커밋의 변조된 JSON** 을 짝지어 통과시킨다.
  - (2) `git merge-base --is-ancestor rc intro[0]` 은 `rc == intro[0]` 에서도 `rc 0`(참)을 돌려줘 "요청 커밋 **뒤**" 조건을 강제하지 못한다. `request_commit` 이 코드에 고정되지 않은 구조와 결합해, 단일 커밋이 `scripts/`·요청서 수정과 자기 자신을 가리키는 승인 블록 추가를 동시에 해도 `checks()` 를 통과한다.
  - 또한 사용자 승인 문안인 §6 (428행) 이 아직 v1 경로(`REIL_C4_ENV_RESEAL_REQUEST_20261124.md`)를 가리켜 v2 승인 블록·실행기(`request_rel`)와 어긋난다 (`ENV18-V2-B1`).
  - *(유지할 구조적 한계)* 위 두 구현 결함을 고치더라도, 실행기가 자기 SHA 나 미래 커밋을 품을 수 없고 원장 블록 작성자의 신원을 암호학적으로 인증하지 못한다는 한계는 C4-A v4 §4-2 와 동일하게 남는다. 이는 외부 리뷰와 git 이력 감사로 보완해야 한다.

- **Q8 (남는 지적이 작은 P2 뿐이면 `ACCEPT_IF` 로 답할 수 있는가?)**: **이번 라운드에서는 불가(`REVISION_REQUIRED`).**
  - 요청서가 정의한 `ACCEPT_IF` 는 "실행 전 **문서 정정 1회**로 반영하면 넘어가도 됨" 이다. 그러나 이번 정적 검토에서 `reil_c4_env_reseal_run.py` (및 `selftest_runner.py` T11) 의 **코드 수정이 필요한 차단 결함 5건 (`B2`~`B6`)** 이 확인됐다. 문서 정정만으로는 이 코드 결함을 해소할 수 없으므로 `REVISION_REQUIRED` 로 판정한다. (차기 라운드에서 B1~B6 가 해소되고 문서 소규모 P2 만 남는다면 그때 `ACCEPT_IF` 적용이 가능하다.)

### 수용 가능한 범위 (기능·문서·전달별 구분)

- **대상 식별 및 전달 정합성 (원자료 대조)**: 커밋 `ca81e0e57320d19d9457bd0fe6c9272fcf4f69ce` 의 요청서 v2·실행기·하네스·대조기 v2·v1 요청서·v1 대조기·자체 시험 근거 트리(`6b29febe…`)의 크기·SHA-256·트리 해시 전부 일치. 보호 트리 14개·보호 파일 7개 일치. `runner_vs_oct.diff` 및 `run1_runner_vs_oct.diff` 는 10월 실행기 대비 `difflib.unified_diff` 출력과 바이트 일치. `.gitattributes` `-text` 규칙 및 원장 내 승인 울타리 0건 확인. `dev1_*`·`run1_*` 실패·이전 기록 보존 절차 양호.
- **ENV18-N1 (CA 선택 고정 — §1-5 · `run.py:36, 198-207, 400-409`)**: 정적·설계 범위에서 해소됨. `child_env()` 가 4개 CA 변수(`REQUESTS_CA_BUNDLE`, `CURL_CA_BUNDLE`, `SSL_CERT_FILE`, `SSL_CERT_DIR`)와 `PIP_CERT` 외 `PIP_*`·비밀 형태 이름을 제거하고 `PIP_CONFIG_FILE=/dev/null` 을 주입하며, `PIP_CERT` 파일 존재와 크기·SHA-256(경로 비공개)만 기록한다. TLS 검증 비활성화 없음. 사용자 A안 잔여 위험 수용(원장 §138) 및 "선언 1행" 범위 한정 문구 적절. *(비차단 보강 `N2`·`N3` 별도)*
- **ENV18-C1 (`Downloading` 꼴 범위 축소 — §1-5 163–168행)**: 해소됨. "pip 이 처리한 다운로드 Link 의 호스트" 로 정확히 좁혔다.
- **대조기 v2 (`reil_c4_env_reseal_check.py`, `0049e7e9…`) — ENV18-C2 · Q3 S9a↔S9b 결속 · Q5 전체 관측 및 `adoption_hold`**: 정적 코드 및 제출 로그 범위에서 수용 가능.
  - `records()` 가 dict 구성 전 정규화 `Name+Version` dist-info 중복을 과학·시험 도구 양쪽에서 거부(ENV18-C2).
  - `seal()` 이 `--records-report` 필수 입력으로 `allowed_only is True` 와 보존 RECORD 원문 30개 SHA 일치 검증(Q3).
  - RECORD 밖 파일 전체 목록·크기·SHA-256 기록 및 `EXEC_SUFFIXES` 기반 `adoption_hold` 표지 구현(Q5).
  - 제출 로그 RED 52/62 (`8cf10f3c…`) → GREEN 62/62 (`0049e7e9…`) → 변이 증명 18/18 의 소스·해시 연결 확인(리뷰어 재시험 아님). *(비차단 `N4`·`N5` 별도)*
- **ENV18-N2 아키텍처**: `10_end.json` (`PRE_COMMIT`, `s10.status=PENDING`) ↔ 커밋 밖 `11_after_commit.json` ↔ 하네스 `outer_return.json` 3단 분리와 S10 5초 보호 설계 방향은 타당하다. 다만 `B2`·`B4`·`B5`·`B6` 해소 전까지 ENV18-N2/ENV-P2-01 완전 종결은 보류한다.

---

## ② 차단 지적과 최소 정정

### `ENV18-V2-B1` [P1 · 차단] — §6 채택 문구(사용자 승인 문안)가 v1 요청서 경로를 지목함
- **관련 항목/질문**: 요청서 §6 · §2-1 · Q7
- **위치**: `bms-balancing/docs/REIL_C4_ENV_RESEAL_REQUEST_v2_20261124.md:428` (대조: `scripts/reil_c4_env_reseal_run.py:63, 354`, 요청서 §2-1:306)
- **발생 조건**: 사용자가 요청서 v2 의 §6 채택 문구 그대로 승인할 때.
- **근거 수준**: `원자료 대조`
- **차단 여부**: 차단 (기준 (c) 승인 범위 불일치 · 기준 (d) 확정적 precheck 거부)
- **영향**: §6 첫 줄이 `bms-balancing/docs/REIL_C4_ENV_RESEAL_REQUEST_20261124.md` (**v1**, `ae25f895…`) 를 지목한다. 이 경로를 승인 블록에 옮기면 실행기(`request_rel` = v2)가 precheck 를 확정적으로 rc 2 거부하고, 승인 블록만 v2 로 쓰면 사용자 승인 원문과 기계 승인 블록이 서로 다른 요청서를 가리키게 된다.
- **최소 정정**: §6 428행의 경로를 `bms-balancing/docs/REIL_C4_ENV_RESEAL_REQUEST_v2_20261124.md` (및 요청서 v2 식별) 로 고친다. (같은 기회에 436행 디스크 합산 목록에 하네스 출력 `SP/c4env18_outer/` 도 명시 권장 — `N5` 참조.)
- **종결 조건**: 요청서 개정본 §6 의 경로가 실행기 `request_rel` 및 §2-1 승인 블록 예시와 바이트 일치함을 정적 확인.

### `ENV18-V2-B2` [P1 · 차단] — S10 이 보호 경로의 작업트리 변경 대조를 누락함 (10월 실행기 대비 퇴행) 및 §1-1 신규 보호 대상 누락
- **관련 항목/질문**: 요청서 §1-1 · §3 항 8 · Q6
- **위치**: `bms-balancing/scripts/reil_c4_env_reseal_run.py:68-90, 510-513` (대조: 10월 실행기 `evidence/reil_c4_env_20261013/00_runner.py:272-275`, 요청서 §1-1:75, 88)
- **발생 조건**: S0–S9 실행 중 보호 디렉터리(`reil_c6_rebuild_20261013/`, `evidence/reil_c4_env_20261013/`, `bms-balancing/scripts/` 등) 안에 파일 수정·삭제·미추적 파일 생성이 발생할 때.
- **근거 수준**: `정적 추론 (정적 반례)` · `원자료 대조`
- **차단 여부**: 차단 (기준 (b) 원자료·옛 봉인·기록 손상 미탐지)
- **영향**: `s10()` 은 `protected_trees` 13개에 대해 커밋 객체인 `git rev-parse HEAD:<tree>` 만 대조하고, 10월 실행기 `272–275`행에 있던 `git status --porcelain=v1 --untracked-files=all -- *GUARDED` 대조를 빠뜨렸다. 실행 중 커밋 전까지 `HEAD:<tree>` 는 변하지 않으므로, 보호 폴더나 `scripts/` 작업트리가 손상·오염되어도 `problems` 가 `[]` 가 되어 `protected_changed: []`, `ok: true`, `rc 0` 정상 커밋으로 통과한다. 또한 §1-1 표 88행에 올린 v1 요청서(`ae25f895…`)와 `evidence/reil_c4_env_reseal_v2_selftest_20261124/` 가 `run.py` 의 `protected_files`·`guarded` 에 빠져 있다.
- **최소 정정**:
  1. `s10()` 에 `dirty_end = run.git("status", "--porcelain=v1", "--untracked-files=all", "--", *plan["guarded"], *plan["protected_trees"], ...).stdout.splitlines()` 를 복원해 `problems` 에 합산하고 `10_end.json`·`11_after_commit.json` 에 기록한다. (또한 `runner`/`harness`/`checker` 의 작업트리 SHA 도 S10 에서 재대조하거나 `guarded` 로 보호됨을 확인한다.)
  2. `protected_files` 에 `bms-balancing/docs/REIL_C4_ENV_RESEAL_REQUEST_20261124.md` (`ae25f895…`) 를 추가하고, `guarded` 에 `bms-balancing/evidence/reil_c4_env_reseal_v2_selftest_20261124` 를 추가한다 (자체 SHA 순환 없이 `diff`/`status` 로 변경 차단).
  3. 샌드박스 시험에 "S7 등 단계가 보호 트리 내부 파일을 수정/생성하면 S10 이 `protected_changed` 비어 있지 않음 · 정지 기록 커밋 · `ok: false` · `rc 1` 로 잡음" 사례와 변이를 추가한다.
- **종결 조건**: 수정 코드·diff·재실행된 샌드박스 시험 및 변이 증명에서 S10 작업트리 보호 위반 탐지 확인.

### `ENV18-V2-B3` [P1 · 차단] — 승인 블록 커밋 결속이 후속 본문 변조와 `request_commit == approval_commit` 을 허용함
- **관련 항목/질문**: 요청서 §2-1 · Q7
- **위치**: `bms-balancing/scripts/reil_c4_env_reseal_run.py:329, 364-374`
- **발생 조건**:
  - (반례 1) 승인 커밋 A 이후 후속 커밋 B 가 원장 내 승인 블록의 울타리(```` ```c4env-reseal-approval ````) 횟수는 1로 유지한 채 내부 JSON(`request.sha256`, `runner_sha256`, `user_text` 등)만 수정한 경우.
  - (반례 2) 단일 커밋 X 가 `scripts/`·요청서 수정과 함께 `"request_commit": X` 를 담은 승인 블록을 동시에 추가한 경우 (`rc == intro[0]`).
  - (부수 경계) `blk["request"]` 가 dict 아닌 비어 있지 않은 문자열 등일 때 329행 검증을 건너뛰고 354행에서 `TypeError` 충돌.
- **근거 수준**: `정적 추론 (정적 반례)`
- **차단 여부**: 차단 (기준 (c) 승인 범위 밖 실행·승인 결속 우회)
- **영향**:
  - `git log -S{APPROVAL_FENCE}` 는 울타리 출현 횟수 증감만 찾으므로 반례 1 에서 `len(intro) == 1` 로 통과하며, `00_approval.json` 에 커밋 A 의 SHA 와 커밋 B 의 변조된 블록을 잘못 짝지어 남긴다.
  - `git merge-base --is-ancestor X X` 는 항상 `rc 0` 이므로 반례 2 에서 "요청 커밋 뒤" 와 "요청 커밋 뒤 보호 경로 변경 0" 검사(`git diff X X` = 빈 결과)가 무력화된다.
- **최소 정정**:
  1. `intro[0] == rc` 이면 거부한다 (엄격한 후속 커밋 강제: `intro[0] != rc` 및 `merge-base --is-ancestor rc intro[0]`).
  2. `intro[0]` 시점의 원장(`git show {intro[0]}:{ledger_rel}`)에서도 `find_approval` 을 돌려 `(blk_at_intro, bp_intro)` 를 얻고, `bp_intro == []` 이고 `blk_at_intro == blk` (및 원문 블록 문자열 일치)임을 확인한다 — 승인 커밋 뒤 본문 변경을 즉시 차단한다.
  3. 329행을 `if not isinstance(blk.get("request"), dict) or not {"path", "sha256"} <= set(blk["request"]):` 로 고친다.
  4. 샌드박스 시험에 반례 1(후속 커밋 JSON 변조)과 반례 2(`request_commit == approval_commit`) 거부 사례 및 변이를 추가한다.
- **종결 조건**: 수정 코드·diff 와 두 정적 반례를 재현하는 RED→GREEN 샌드박스 시험 및 변이 증명 확인.

### `ENV18-V2-B4` [P1 · 차단] — 하네스 절대 상한(`kill_group`)이 실행기의 2단 `start_new_session=True` 자식을 끊지 못하며 `T11` 이 이를 가림
- **관련 항목/질문**: 요청서 §1-9 · §2-1 · §3 항 11 · Q6
- **위치**: `bms-balancing/scripts/reil_c4_env_reseal_harness.py:41-60, 81-87`; `bms-balancing/scripts/reil_c4_env_reseal_run.py:219`; `bms-balancing/evidence/reil_c4_env_reseal_v2_selftest_20261124/selftest_runner.py:306-313` (T11)
- **발생 조건**: `run.py` 가 `Run.child()`(S0-`bundled`, S1–S9) 를 실행 중인 시점에 `harness.py` 의 절대 상한(1,860 s) 또는 외부 `SIGTERM` 이 `run.py` 에 전달될 때.
- **근거 수준**: `정적 추론 (정적 반례)` · `원자료 대조`
- **차단 여부**: 차단 (기준 (c) 상한 반환 이후 잔존 자식의 승인 범위 밖 실행/네트워크/저장소 쓰기 · 기준 (b) 기록 무결성)
- **영향**: `harness.py:81` 은 `run.py` 를 새 세션(`PGID = pid(run.py)`)으로 띄우고, `run.py:219` 는 모든 S0–S9 자식을 다시 `start_new_session=True` 로 **별도 세션/PGID (`PGID = pid(child) != pid(run.py)`)** 에 띄운다. `run.py` 에 `SIGTERM` 핸들러가 없으므로, 하네스가 `os.killpg(p.pid, SIGTERM)` 을 보내면 `run.py` 만 즉시 종료되고 `p.pid` 그룹이 비어 하네스는 `killed_at_limit: true`, `rc 124` 로 반환한다. 반면 별도 PGID 에 있던 활성 자식(`pip`, `reil_c6_profile.py` 등)과 손주는 신호를 전혀 받지 않고 고아 프로세스로 살아남아 하네스 종료 뒤에도 계속 실행·쓰기·통신할 수 있다. `T11` 은 `start_new_session=True` 없는 `fake_runner` (`subprocess.Popen(['sleep', m])`) 를 사용해 이 2단 세션 단절을 시험하지 못했다. *(참고: 정상 예산에서는 `run.child()` 자체 timeout 이 `<= 1,800 s` 로 먼저 만료되지만, 하네스의 "절대 반환·그룹째 종료" 보장이 활성 `Run.child()` 구간과 외부 `SIGTERM` 에서 성립하지 않는다.)*
- **최소 정정**:
  1. `run.py` 의 `Run` 이 현재 활성 자식 `self.active_child` 를 보관하고 `SIGTERM` 핸들러를 등록해, `SIGTERM` 수신 시 활성 자식의 프로세스 그룹(`self._kill_group(active_child)`)을 먼저 종료한 뒤 빠져나가게 한다 (또는 Linux `prctl(PR_SET_PDEATHSIG)` 보조).
  2. `selftest_runner.py` 의 `T11` (또는 추가 `T11b`) 에서 `fake_runner` 대신 **실제 `run.py` 가 `Run.child()` (`start_new_session=True`) 로 손주 `sleep` 을 띄운 상태**에서 `harness_limit` 을 짧게 걸어 하네스가 `rc 124` 반환 뒤 손주 `sleep` 이 0개인지 검증하고, `SIGTERM` 핸들러를 끄는 변이를 추가한다.
- **종결 조건**: 수정 코드·diff 및 실제 2단 `start_new_session=True` 구조에 대한 `T11`/변이 통과 확인.

### `ENV18-V2-B5` [P1 · 차단] — 기존 Git 스테이지(index) 미검사 상태에서 `git commit` 이 `N`·`E` 밖 변경까지 합칠 수 있음
- **관련 항목/질문**: 요청서 §2-1 (316행 `작업트리 변경 0`) · §1-9 · Q6
- **위치**: `bms-balancing/scripts/reil_c4_env_reseal_run.py:375-378, 534-566`
- **발생 조건**: 실행 전 `guarded`/`protected_trees` 밖의 파일(예: `docs/` 등)이 Git 인덱스에 이미 stage 되어 있을 때.
- **근거 수준**: `정적 추론 (정적 반례)`
- **차단 여부**: 차단 (기준 (c) 승인 범위 밖 저장소 커밋)
- **영향**: `checks()` 는 `guarded`·`protected_trees` 의 `git status` 만 확인하고 전체 인덱스의 `git diff --cached --name-only` 를 검사하지 않는다. `s10()` 도 `git ls-files -s -- *paths` 로 `N`·`E` 만 대조한 뒤 경로 제한 없이 `git commit -q -F -` 를 실행하므로, 기존에 stage 되어 있던 무관한 파일이 재봉인 커밋에 함께 커밋되며 `11_after_commit.json` 의 `files.staged` 수와 실제 커밋 파일 수가 어긋난다. 또한 §2-1 316행의 "작업트리 변경 0" 서술은 실제 코드(보호 경로 한정)보다 넓다.
- **최소 정정**:
  1. `checks()` (precheck·S0) 와 `s10()` (`git add` 직전) 에서 `git diff --cached --name-only` 가 비어 있지 않으면 거부/실패 처리한다.
  2. `s10()` 의 스테이지 대조 시 전체 `git diff --cached --name-only` 집합이 정확히 `files` (`N`·`E` 디스크 파일 집합) 와 같은지 확인한다.
  3. 요청서 §2-1 316행의 "작업트리 변경 0" 도 전체 작업트리인지 보호 경로 한정+인덱스 0인지 코드와 정확히 맞춘다.
- **종결 조건**: 수정 코드·diff 및 사전 staged 파일 존재 시 precheck/S0 거부(또는 S10 커밋 차단) 샌드박스 사례 확인.

### `ENV18-V2-B6` [P2 · 차단] — `S10-pre-commit` 단계 중지 시 정상 커밋 제목 부여 및 `11_after_commit.json` 의 `stopped: null` 누락
- **관련 항목/질문**: 요청서 §1-9 (ENV18-N2) · §3 항 5 · Q6
- **위치**: `bms-balancing/scripts/reil_c4_env_reseal_run.py:500, 514-517, 548-555, 585, 595`
- **발생 조건**: S0–S9 는 정상 통과(`stopped == False`)했으나, S10 진입 뒤 `run.disk_sample("S10-pre-commit")` (515행) 에서 2 GB 초과(또는 시간 초과 후 5 s 이상 남은 경우)로 `run.stop(...)` 이 최초 원인으로 기록되고 이후 `git commit` 이 예외 없이 rc 0 완료될 때.
- **근거 수준**: `정적 추론 (정적 반례)`
- **차단 여부**: 차단 (기준 (b) 종료·중지 기록 상호 모순 및 ENV18-N2 "실패 뒤 정상 완료 재선언 금지" 위반)
- **영향**:
  1. 548행 `ok_so_far = not stopped and not problems and not run.followups` 가 `run.stopped` 를 확인하지 않고 진입 인자 `stopped` (`False`) 만 본다. 최초 원인이라 `run.followups` 도 비어 있으므로 `ok_so_far` 가 `True` 가 되어, `STOP.json` 이 쓰였는데도 커밋 제목이 **`REIL C4-ENV 새 세대 실행 기록 (S0–S9 · …)`** 로 기록된다.
  2. `after["stopped"]` 는 500행에서 `None` 으로 초기화된 뒤 `except Exception:` (585행) 에서만 갱신되므로, 커밋이 정상 종료되면 `11_after_commit.json` 에 `ok: false` 이면서 `stopped: null`, `followups: []` 라는 모순된 기록이 남는다.
- **최소 정정**:
  1. 548행을 `ok_so_far = not stopped and not run.stopped and not problems and not run.followups` 로 고친다.
  2. 595행 직전(`except` 블록 밖)에서 항상 `after["stopped"], after["followups"] = run.stopped, run.followups` 로 갱신한다.
  3. 샌드박스 시험에 `S10-pre-commit` 디스크 초과 사례를 추가해 정지 커밋 제목과 `11_after_commit.json` 의 `stopped != null` · `ok == false` 를 확인한다.
- **종결 조건**: 수정 코드·diff 및 해당 샌드박스 시험 통과 확인.

---

## ③ 비차단 지적

### `ENV18-V2-N1` [P2 · 비차단] — `checks()` · `du()` · S10 내부 호출의 남은 시간 timeout 전달 불일치
- **관련 항목/질문**: 요청서 §1-9 · Q6
- **위치**: `bms-balancing/scripts/reil_c4_env_reseal_run.py:179-180, 277, 344-399, 509-513, 538, 542, 571`
- **발생 조건**: git / dpkg / du 호출이 지연되어 단계 배정 또는 전체 배정 잔여분보다 오래 걸릴 때.
- **근거 수준**: `정적 추론`
- **차단 여부**: 비차단 (정상 실행은 수 초 내 종료되고, 초과 시 사후 탐지 또는 하네스 절대 상한으로 보수적 중지)
- **영향**: `checks()` 내 약 22회 git 호출은 각 60 s 고정, `du()` 는 `total_left()` 만(단계 `group_left()` 미반영), S10 509–542행은 `group_left()` 만(`total_left()` 미반영), 571행 `head_after` 는 30 s 고정이라 §1-9 의 "S10 안의 호출마다 남은 몫을 timeout 으로" 서술과 어긋난다.
- **최소 정정**: `checks()` 에는 `precheck_s`/`s0.allot` 잔여 몫을, `du()` 와 S10 호출에는 `max(1.0, min(group_left, total_left))` (단 `head_after`/최종 `du` 의 사후 관측 전용 짧은 상한은 문서에 명시)를 전달한다.
- **종결 조건**: timeout 산식 통일 또는 사후 관측 호출의 상한 예외를 §1-9 에 명시.

### `ENV18-V2-N2` [P2 · 비차단] — S7 `emit` / S8 `check` (`-I` 없음) 에 `PYTHONPATH` 제거가 구현되지 않음
- **관련 항목/질문**: 요청서 §1-4 (139행) · §1-7
- **위치**: `bms-balancing/scripts/reil_c4_env_reseal_run.py:118-119, 198-207`; `evidence/reil_c4_env_reseal_pre_20261124/05_env_names.txt`
- **발생 조건**: 실행 시점 부모 환경에 `PYTHONPATH` (또는 `PYTHONSTARTUP`·`PYTHONUSERBASE`) 가 설정되어 있을 때.
- **근거 수준**: `정적 추론` · `원자료 대조`
- **차단 여부**: 비차단 (컨테이너 기본 환경에는 보통 없으며 `07_emit.meta.json` 의 `names_passed` 에 남음)
- **영향**: S0–S6·S9 는 `-I` 를 쓰지만 S7·S8 은 10월 argv 유지 때문에 `-I` 없이 `V reil_c6_profile.py emit/check` 를 호출한다. `child_env()` 가 `PYTHONPATH` 를 빼지 않아 §1-4 "emit / check 때는 `PYTHONPATH` 를 두지 않는다" 계약을 코드가 직접 집행하지 못한다. (`05_env_names.txt` 도 PIP/CA/프록시만 추려 `PYTHONPATH` 부재를 별도 보이지 않았다.)
- **최소 정정**: `child_env()` 에서 `PYTHONPATH` (및 필요 시 `PYTHONSTARTUP`·`PYTHONUSERBASE`) 를 제거·기록하거나 `checks()` 에서 부재를 확인한다.
- **종결 조건**: `child_env()` 제거 및 메타 기록 확인.

### `ENV18-V2-N3` [P3 · 비차단] — `secret_scan()` 이 `PIP_CERT` 경로 및 `*PROXY*` 값 노출을 검사하지 않음
- **관련 항목/질문**: 요청서 §1-5 (150·169행) · §1-9
- **위치**: `bms-balancing/scripts/reil_c4_env_reseal_run.py:482-492`
- **발생 조건**: `pip` 이 TLS·프록시 오류 메시지 등에 `PIP_CERT` 경로나 `HTTPS_PROXY` URL(자격 증명 포함 가능)을 `stdout.log`/`stderr.log` 에 출력할 때.
- **근거 수준**: `정적 추론`
- **차단 여부**: 비차단 (정상 실행 시 출력하지 않으며 `SECRET_NAME` 은 기존대로 검사)
- **영향**: 실행기 자체는 `PIP_CERT` 경로와 프록시 값을 기록하지 않지만, 자식 `pip` 로그에 우연히 찍힌 경우 `secret_scan()` 이 `SECRET_NAME` 만 훑어 커밋 전 차단하지 못할 수 있다.
- **최소 정정**: `secret_scan()` 대상에 `PIP_CERT` 값과 `*_PROXY`/`*_proxy` 값(길이 ≥ 8 등)을 추가하는 방어 보강 권장.
- **종결 조건**: 스캔 대상 보강 또는 로그 수동 확인 절차를 결과 검토 점검표에 명시.

### `ENV18-V2-N4` [P3 · 비차단] — `reil_c4_env_reseal_check.py` 의 `EXEC_SUFFIXES` 가 버전 접미사 공유 라이브러리(`*.so.<ver>`)를 `adoption_hold` 로 자동 분류하지 못함
- **관련 항목/질문**: 요청서 §1-8 (226행) · Q5
- **위치**: `bms-balancing/scripts/reil_c4_env_reseal_check.py:70, 320`
- **발생 조건**: RECORD 밖 파일로 `libfoo.so.1` 같은 버전 붙은 공유 객체가 존재할 때.
- **근거 수준**: `정적 추론`
- **차단 여부**: 비차단 (전체 목록·크기·SHA-256 이 `observations.*.unlisted` 에 그대로 남아 결과 검토에서 식별 가능)
- **영향**: `Path.suffix` 는 `.1` 을 돌려줘 `EXEC_SUFFIXES` (`.so`) 에 걸리지 않아 `adoption_hold` 자동 표지가 서지 않는다 (`*.cpython-311-x86_64-linux-gnu.so` 는 `.so` 로 정상 탐지).
- **최소 정정**: `p.suffix in EXEC_SUFFIXES or ".so" in p.suffixes` 로 보강하거나 현 기준(단일 최종 접미사)의 한계를 유지 명시.
- **종결 조건**: 선택 적용 후 확인 (필수 차단 아님).

### `ENV18-V2-N5` [P3 · 비차단] — 문서·주석 잔여 불일치 및 미세 방어 보강
- **관련 항목/질문**: 요청서 §6 · §8-1 · §2-1 · 대조기 v2
- **위치**:
  - `docs/REIL_C4_ENV_RESEAL_REQUEST_v2_20261124.md:436` (§6 디스크 합산 나열에 `SP/c4env18_outer/` 하네스 출력 미기재 — §1-9 257행·`run.py:275` 와 미세 불일치)
  - `docs/REIL_C4_ENV_RESEAL_REQUEST_v2_20261124.md:478` (§8-1 표에 v1 문장 `S10 결과를 10_end.json 의 steps 에 넣는다` 잔존 — 471행에 v1 그대로라는 주석은 있으나 ENV18-N2 와 문면 충돌)
  - `scripts/reil_c4_env_reseal_check.py:3` (docstring 이 여전히 v1 요청서 경로 지목)
  - `scripts/reil_c4_env_reseal_run.py:435-436` (`precheck` 의 `stdout.log`/`outer_return.json` 이 깨진 JSON 일 때 `P.append` 대신 `JSONDecodeError` 예외로 rc 2 종료 — 쓰기 0 이라 안전하나 비구조적)
  - `scripts/reil_c4_env_reseal_run.py:152-155, 446, 458, 518` (§2-1 324행은 `x 모드` 라 적었으나 `dump()` 는 `exists()` 검사 후 `write_text` 사용 — 신규 디렉터리 단일 프로세스에서는 무해)
- **발생 조건**: 문서 대조 또는 손상된 precheck 로그 읽기 시.
- **근거 수준**: `원자료 대조` · `정적 추론`
- **차단 여부**: 비차단
- **영향**: 기능 실행을 막지 않으나 문면 정합성과 오류 메시지의 깔끔함을 떨어뜨린다.
- **최소 정정**: 차기 개정 시 일괄 정리 (`§6` 436행에 하네스 출력 추가, `§8-1` 478행에 v2 정정 주석/취소 표시, `check.py:3` v2 경로 갱신, `s0()` JSON 파싱 `try/except`, `dump()` 의 `open(path, "x")` 전환).
- **종결 조건**: 차기 커밋 정적 대조.

---

## ④ 실제 수행한 검증과 미확인 범위

### 실제 수행한 검증 (모두 순수 정적 · 저장소 무수정 · 제공 코드 실행/import 0)
1. **커밋·해시·트리 대조 (`원자료 대조`)**:
   - 대상 커밋 `ca81e0e57320d19d9457bd0fe6c9272fcf4f69ce` (부모 `d0ef9e8561f3aaae9cb0eb82c8577984b5e84cb4`) 존재 및 변경 통계(45 files) 확인.
   - 요청서 v2 (`75,941 B`, `a0b539a8…`), 실행기 (`40,438 B`, `bf47d9f7…`), 하네스 (`4,851 B`, `f4afd4b6…`), 대조기 v2 (`35,309 B`, `0049e7e9…`), v1 대조기 (`32,342 B`, `8cf10f3c…`), v1 요청서 (`47,551 B`, `ae25f895…`), 발송문 v2 (`8,348 B`, `8afe74cb…`), 자체 시험 근거 트리 (`6b29febe…`) 전원 바이트·SHA-256 일치 확인.
   - §1-1 보호 트리 14개 및 보호 파일 7개의 Git tree / blob SHA-256 전부 일치 확인.
   - `bms-balancing/.gitattributes` 의 `-text` 보존 규칙 및 원장(`REIL_PREREQUISITES_STATUS_20261004.md` §136–§139) 내 `c4env-reseal-approval` 0건 확인.
   - C4-A 요청서 v4 (`85e148b4…`) §4-2 승인 블록 선례, §4-3 318행(C6 봉인), §6-2 458행(봉인 venv) 및 `reil_c6_profile.py` 222–225행 원문 확인.
2. **차분·증거 연결 대조 (`원자료 대조`)**:
   - `runner_vs_oct.diff` (`61,518 B`, `33235a36…`) 와 `run1_runner_vs_oct.diff` (`60,982 B`, `610d5480…`) 가 10월 실행기(`5c781a2d…`) 대비 Python `difflib.unified_diff` 출력과 바이트 단위 일치함을 검증.
   - v1↔v2 요청서 diff, v1↔v2 대조기 diff, `run1_reil_c4_env_reseal_run.py` ↔ 최종 실행기 diff, `red_selftest.py` ↔ `selftest.py` diff 전수 판독.
   - `evidence/reil_c4_env_reseal_v2_selftest_20261124/` 의 모든 `.meta.txt`·`.stdout.log`·`.stderr.log` 와 도구 SHA-256 연결 확인 (`selftest.meta.txt`·`mutation_proof.meta.txt` 는 최종 대조기 `0049e7e9…` 대상 12:41Z 기록, `red_runner`·`selftest_runner`·`mutation_proof_runner` 는 최종 실행기 `bf47d9f7…` 대상 12:54–13:00Z 기록).
3. **코드 정적 경로 추적 (`정적 추론`)**:
   - `reil_c4_env_reseal_harness.py` (100행), `reil_c4_env_reseal_run.py` (640행), `reil_c4_env_reseal_check.py` (583행), `selftest_runner.py` (354행), `mutation_proof_runner.py` (96행), `selftest.py` (620행), `mutation_proof.py` (94행) 전수 정독 및 실행 흐름·프로세스 그룹·시간·승인 블록·S10 경계 정적 추적.
   - pip 24.0 vendored `requests` (`merge_environment_settings` / `REQUESTS_CA_BUNDLE` / `CURL_CA_BUNDLE`) 및 Python 3.11 `subprocess` (`start_new_session` / `setsid` / `os.killpg`) 공식 동작 확인.

### 미확인 범위 (`NOT_RUN` / `NOT_EVALUATED` / `미확인`)
- 제공된 대조기·실행기·하네스·시험·변이 스크립트의 직접 실행·import·재시험 (`NOT_RUN` — 제출 로그 62/62·18/18·22/22·11/11 은 제출자 보고 및 원자료 해시 연결 범위로만 확인).
- 원격 실행 대상 Linux 컨테이너의 실제 `/usr/bin/python3.11`, `dpkg`, `ensurepip/_bundled/*.whl`, `PIP_CERT` 실제 파일 내용/CA 신뢰성, 실제 환경 변수 값, 디스크 여유, 프록시 설정 및 실제 네트워크 접속 경로 (`미확인` — `evidence/reil_c4_env_reseal_pre_20261124/` 제출 원문 대조까지만 수행).
- 실제 `venv` 생성, PyPI 내려받기, 과학/시험 패키지 설치, `reil_c6_profile.py emit/check` 실행 및 새 봉인/RECORD 결과 (`NOT_RUN` / `NOT_EVALUATED`).
- `ensurepip` 의 `pip-24.0-py3-none-any.whl` 을 deb 설치 뒤 수정한 주체와 `cacert.pem` 원래 출처 (`미확인` — 사용자 수용 잔여 위험으로 유지).

---

## ⑤ 유지할 상태와 다음 결정 대상

### 유지할 상태 (이번 리뷰로 닫히거나 바뀌지 않는 항목)
- **재봉인 실행 승인**: 미승인 (`NOT_AUTHORIZED`). precheck·설치·emit/check 실행 없음.
- **새 환경 세대 채택**: 미채택 (`NOT_ADOPTED`). 10월 한정 수용 봉인(`reil_c6_rebuild_20261013/`, `4f120948…`) 및 과거 기록 불변.
- **기존 OPEN 항목**:
  - `ENV-P2-01` (종료·자원 관측 경계): **OPEN 유지** (`B2`·`B4`·`B5`·`B6` 해소 및 실제 실행 관측 대기).
  - `ENV18-N2` (S10 종료 기록): **설계 방향 수용 · 구현 완전 종결 보류** (`B6` 및 `B2`·`B5` 해소 대기).
  - `ENV-P2-03` (복원 규칙 6항): **미실행·미수용 유지**.
  - `ENV-P2-04` (출처 관측): **ENV18-N1 정적 해소 · 독립 네트워크 감사 아님 한계 유지**.
  - `ENV18-N1` · `ENV18-C1` · `ENV18-C2` · `Q3 seal 결속` · `Q5 전체 관측/adoption_hold`: **정적 코드·문서 범위 해소** (실제 실행 관측은 `NOT_RUN`).
- **기타 캠페인 상태**: `U2` · `U4` · `U5` 미채택 유지. C4-A 구현·실자료 실행 미승인(§135 이력은 보존하되 새 환경 연결 전 보류). **COMSOL 보류 유지** (사용자 재개 지시 전까지).

### 다음 결정 대상 (1저자 / 메인 Claude 통합 단계)
1. **이번 AGY 판정과 Codex 판정의 통합 대조** 후, 차단 지적 6건 (`ENV18-V2-B1`~`B6`) 의 처분 및 수정 승인 여부 결정 (실행 승인 아님 — v2.1/v3 문서·실행기 소규모 수정 및 합성 시험 재기록 승인).
2. 수정 커밋에는 `B1` (§6 경로), `B2` (S10 보호 경로 작업트리 대조 + §1-1 대상), `B3` (`intro[0] != rc` + `intro[0]` 시점 승인 블록 동일성 + `isinstance`), `B4` (`run.py` `SIGTERM`→활성 자식 PGID 종료 + 2단 `start_new_session` T11 검증), `B5` (사전 staged 인덱스 0 검사), `B6` (`ok_so_far` 에 `not run.stopped` + `after["stopped"]` 갱신) 및 권장 비차단(`N1`~`N5`) 반영, 그리고 실행기 샌드박스·변이 시험의 **RED→GREEN 기록**을 포함해 좁은 재확인을 받는다.
3. 재확인에서 수용(`ACCEPT` 또는 문서 소규모 `ACCEPT_IF`)된 뒤, 사용자가 개정된 §6 문안으로 **별도 실행 승인** 및 원장 승인 블록 커밋 → `precheck` 1회 → `run` 1회 순서로 진행한다.
