[AGY 독립 리뷰] REIL-C4ENV-REBUILD-v4 — ACCEPT · 추론 최상(XHigh)

## 독립성 · 검토 범위 · 대상 식별 확인

- **요청 ID / 브랜치 / 커밋**: `REIL-C4ENV-REBUILD-v4` · `claude/14-gate-code-review-9qkx05` · `90a915c87419289774d5a79e3773c11f6db5f4b6`
- **검토 범위**: ① 필수 — v4 §A의 고침(`CF-` 8건 + 주 세션 검토 `MS-1`–`MS-4` + 빈틈 2건) 및 바뀐 경로(승인 작업트리 · 가지 · 게시 · 기본 index · 전달 env · 공통 종료 시각 · 게시 상태 기록 · `du` · 승인 블록 파서 · §B rc 표 · §E 확정 문안/절차), ② 열어 둠 — v3 §A의 `CE-` 고침 전체(AGY는 v3를 처음 검토하므로 v3 §A와 `Q13`–`Q17`까지 원자료 기준으로 전수 재검증).
- **대상 식별 (원자료 대조)**:
  - `docs/REIL_C4_ENV_REBUILD_REQUEST_v4_20261221.md`: `35,622` B (`177`줄) · sha256 `b1e7cf18ae4493dda88d78ef24119508f5d9ce6c407bfbdf3038f423f0543634`
  - `docs/REIL_C4_ENV_REBUILD_REQUEST_v3_20261216.md`: `30,419` B (`143`줄) · sha256 `c4581723faca5cce6a5a3ff8df74126867c29d95f784e885966dae51d5f9b6c2` (`c4581723…` 일치)
  - `docs/REIL_C4_ENV_REBUILD_REQUEST_v2_20261215.md`: `8,072` B (`54`줄) · sha256 `5ac9a109141053bfcaa6fc480edce322328d6f030cfba6592a58e0119d894640` (`5ac9a109…` 일치)
  - `docs/REIL_C4_ENV_REBUILD_REQUEST_v1_20261215.md`: `61,931` B (`424`줄) · sha256 `eff01804d9f069e62e3e5e476f47e45bceb1e0439efb8b39ade548cd3a477de7` (`eff01804…` 일치)
  - `scripts/reil_c4_env_rebuild_run.py`: `152,222` B (`1,934`줄) · sha256 `e6a43431959192dd02c75ef14caac45d5ea5816646b2a289110230fcf5da87a4` (`e6a43431…` 일치)
  - `scripts/reil_c4_env_rebuild_harness.py`: `27,297` B (`435`줄) · sha256 `c9e7219eafce5a86438995e531ed07f3db2266ef072994624dfac2487499a528` (`c9e7219e…` 일치)
  - `evidence/reil_c4_env_rebuild_selftest_v4_20261221/`: **`77 / 77`** 추적 파일 (`1,280,285` B · 링크 `0` · tree `29c7bea323a2e480624cbfc2efb261c9cc4cc1a9`) · README §15 해시 표 전수 대조 **76 / 76** (+ README = 77) 일치 · v3 대비 diff **2 / 2** 바이트 완전 일치 · 보호 tree **19 / 19** · 보호 파일 **17 / 17** 일치 · 기존 보호 경로 diff **0** · 원장 승인 울타리 문자열 **0**건 (`git log -S` 빈 목록).
- **독립성 경위**: 대상 커밋 90a915c87419289774d5a79e3773c11f6db5f4b6 는 1저자가 로컬 저장소에 미리 준비한 커밋 객체로, 검토자는 네트워크(git fetch/pull) 0 · 작업 트리 변경(checkout/pull) 0 상태에서 git archive로 읽기 전용 스냅샷만 추출해 대조했다. 저장소 스크립트(새 실행기 · 하네스 · 대조기 · 게이트 · 프로필 스크립트 · evidence/*/ 시험/도구 포함) 실행/import 0, 설치 · venv · pip 0, 실자료(LFP_Data.xlsx · util_LFP.py 및 사본) 개봉 0, COMSOL 실행 0, 대상 커밋 이후 커밋 · 다른 검토자의 v4 회신 열람 0을 지켰다. AGY는 v3 회차를 받지 않았으므로 이번 v4 검토에서 v4 §A(CF- 8건 + MS-1–MS-4)뿐 아니라 v3 §A(CE- 고침)와 Q13–Q17까지 원자료 코드 · 문서 · 근거 기준으로 직접 재검증했다.
- **보존 상태 (이번 검토로 승인되지 않는 것)**: 재구축 실행(`precheck` · `run` · venv · 내려받기 · pip · 설치 · emit · check · 게이트), 재봉인, 옵션 변경, 자료 복원, C4-B, `util_LFP.py` 읽기, COMSOL(사용자 안내 전 보류).

---

## ① 판정 및 차단 기준 점검

- **판정**: **`ACCEPT`** (요청서 v4와 실행기 · 하네스 코드를 실행 승인 요청의 기준으로 수용 — **실행 승인 아님**). 차단 지적 `0`건 · 조건 지적 `0`건 · 비차단 지적 `3`건(`CG-N1`–`CG-N3`).
- **차단 기준 (a)–(d) 점검**:
  - **(a) 옛 봉인과 다른 환경 채택 (fail-open)**: **충족 (차단 0)** — `S0`–`S9e` 사슬(`bundled` · `wheels` · `records` + 34 RECORD 바이트 + D5 정수 `0` · `seal` · `Pf check NS` · `PR↔NS` 11파일 + 옵션 변경 0 장치 · `G` 8항목 · `S9e` 해시 없는 줄 5,741 전수 링크 아닌 일반 파일 확인)과 `CF-B1`/`CF-B2`/`CF-IF2`/`CF-IF3`/`CF-IF4`/`CF-N2` · `MS-1`–`MS-4` · `CE-B1`–`CE-B5`가 모두 fail-closed로 닫혔다.
  - **(b) 저장소 · 옛 봉인 · 옛 기록 변경**: **충족 (차단 0)** — 보호 tree `19 / 19`, 보호 파일 `17 / 17`, `guarded` 5경로, 배타적 `mkdir` 소유 + `IdentityLost` rc 3, `/`→부모 `O_NOFOLLOW`, `precheck` 3파일 1회 검증 복사, 격리 index + `commit-tree` + CAS `update-ref` + `E2` 한정 `reset` + `--no-renames` 관측, `approved_target` 고정 + 4중 재대조, `REDIRECT_VARS` 7 거부 + `git_target` 대조, `--no-optional-locks`가 모두 원자료에서 확인됐다.
  - **(c) 옵션 · 경로의 승인 밖 변경**: **충족 (차단 0)** — `v4 §E-1`이 wheel 3분류(`CF-IF1`), 고정 도구 넷, 실행기/하네스, `D1=(A)` 무-폴백, `precheck` 첫 쓰기/무재시도, 승인 작업트리/가지, 단독 사용 조건을 자리표시 없이 확정했고, `§E-2`의 11키 JSON 템플릿(6개 sha 100% 일치)과 `find_approval` 엄격 파서(`CF-N2`) 및 도구 검증 / 사람 확인 ①–⑥ 분리가 완비됐다.
  - **(d) 실행의 구조적 막힘**: **충족 (차단 0)** — 원장 승인 울타리 문자열 `0`건(`git log -S` 빈 목록), 11월 보존 34 RECORD의 해시 없는 줄 5,741건 전수 `S9e` 통과(영역 밖 0), `deadline_guard` 60 s 수식(`10 + 3×15 + 3 + 2 = 60 = 1,860 − 1,800`) 정확, 고정 도구 넷의 AST `os.environ`/`os.getenv` 참조 0건 확인.

---

## ② 주장(E1–E4) 평가 및 질문별 답변 (`Q18`–`Q23` · 처음 받는 `Q13`–`Q17` · 기답변 `Q1`–`Q12`)

- **주장 E1–E4**:
  - `E1`: **추론 · 조건부 지지** (실행 전 — 실제 34 RECORD · 11 봉인 파일 바이트 재현은 실행 후 확인).
  - `E2`: **원자료 대조 · 수용** (실행기 1,934줄 · 하네스 435줄 전수 열독 및 v3 대비 diff 2건 바이트 일치 확인).
  - `E3`: **원자료 대조 · 수용** (재현 0/25→25/25 · 고치기 전 판 RED 2/9 · 2/6 · 합성 228/228 · 변이 232/232 · 기대 388 = 실행된 FAIL 388 + UNREACHED 0 · 대조군 3/3 · 주 세션 11개 meta 전후 불변 독립 재계수 일치).
  - `E4`: **원자료 대조 · 수용** (§E-1/§E-2/§E-3과 `find_approval`/`checks`/`precheck_record_problems` 100% 일치; 사소한 문구 보강만 `CG-N2`).

### 신규 질문 (`Q18`–`Q23` · v4 §F)

| 질문 | 핵심 답 | 근거 수준 |
|---|---|---|
| **Q18** | 모두 닫힌다(새로 열린 fail-open 0건) — CF-B1 · B2 · IF1–IF4 · N1 · N2와 주 세션 MS-1–MS-4 모두 코드 라인 · 재현 시험(v3 0/25 → v4 25/25, 앞 판 RED 2/9 · 2/6) · 변이 증명(232/232, 기대 388 = 실행된 FAIL 388 + UNREACHED 0, 대조군 3/3)이 원자료와 100% 일치한다. S10 쓰기 예외(MS-3) · 이름 바꿈 숨김(MS-1) · 게시 전후 작업트리 재대조(MS-2) · 승인 대상 고정(MS-4)까지 보강되어 새로 열린 fail-open 갈래는 발견되지 않았다. | 원자료 대조 |
| **Q19** | 성립한다 — approved_target 글자 고정(MS-4) + precheck/S0/게시 직전/게시 뒤 4중 대조(worktree 4키 · branch · HEAD · HEAD의 가지 · store_moved 미상 처리) + update-ref의 묶은 가지 직접 지정 및 CAS + --no-renames 관측 + §E-1 단독 사용 조건으로 '승인한 가지에 E2만 게시 · 다른 index 불변'이 성립하며, §C ①(짧은 TOCTOU 창) · ③(git 중단 시 .lock 잔존)은 손 확인 절차로 남겨도 된다. | 원자료 대조 |
| **Q20** | 이 컨테이너 운용 기준 충분하다(차단 0 · 비차단 CG-N1) — REDIRECT_VARS 7개 선제 거부 + git_target 실제 대상 4항목 대조 + Run.git 명시적 env 전달로 게시 대상과 기본 index 재지정은 닫혔다. 다만 probe_git_env가 확인한 GIT_GRAFT_FILE · GIT_SHALLOW_FILE(조상 판정 변경 — 합성 부모 접붙임 포함) · 활성 GIT_REPLACE_REF_BASE 및 설정 주입(GIT_CONFIG_COUNT/PARAMETERS/GLOBAL을 통한 core.hooksPath · commit.gpgsign 등)은 REDIRECT_VARS 밖이므로, precheck 전 컨테이너의 알려진 GIT_* 이름 집합 외 변수가 없음을 확인하고 다음 세대 개정 시 확장할 것을 비차단(CG-N1)으로 남긴다. | 원자료 대조 |
| **Q21** | 막고 받아들일 수 있다 — 공통 CLOCK_MONOTONIC 종료 시각 env와 게시 앞 60 s = update-ref 10 + 게시 뒤 git 3×15 + du 3 + 쓰기 2 = 하네스 run 여유(1860 − 1800)의 수식이 정확하며, Run.du가 각 경로마다 deadline − write_reserve_s − now로 상한을 묶어 게시 뒤 하네스 강제 종료를 구조적으로 차단한다. 시작 지연 δ ≤ 10 s면 실행기 10 s 검사가 먼저 걸리고 δ > 10 s이면서 배정 말기일 때만 '게시 0'으로 닫히므로 합리적이다. | 원자료 대조 |
| **Q22** | 코드와 일치하며 빠짐없이 나눈다(사소한 문구 보강 CG-N2 1건만 비차단) — §E-1의 6개 sha · 경로 · wheel 3분류 · approved_target, §E-2의 11키 JSON 템플릿과 도구 검증 vs 사람 확인 ①–⑥ 구분, §E-3의 6단계 절차(배경 명령 ≥ 2,400 s · 턴 종료 금지 · 중단 시 ①–⑤ 손 확인)가 실행기 · 하네스와 정확히 맞는다. §B rc 표 4행(line 60)의 'R · E2' 잔존 표기만 다음 문구 정리 시 명확히 하면 좋다(CG-N2). | 원자료 대조 |
| **Q23** | 남은 fail-open은 없다 — v3를 처음 검토하는 입장에서 CE-B1–CE-B5 · CE-IF1–CE-IF2 · S10-P1–S10-P4 · PC-1 전체를 v4 최종 코드에서 직접 대조한 결과(11월 34 RECORD 해시 없는 줄 5,741건 전수 확인 포함), v3에서 열렸던 가지/index/시계/미상/du/파서 틈까지 v4에서 모두 닫혀 남은 fail-open은 0건이다. | 원자료 대조 |

### 처음 받는 질문 (`Q13`–`Q17` · v3 §F)

| 질문 | 핵심 답 | 근거 수준 |
|---|---|---|
| **Q13** | 닫힌다(v3 처음 검토) — v3 §A의 CE-B1(배타적 mkdir 소유 + IdentityLost rc 3) · CE-B2('/'→부모 O_NOFOLLOW 조상 검증) · CE-B3(precheck 정확히 3 일반 파일 링크수 1 O_NONBLOCK 1회 읽기 + identity 대조 후 복사) · CE-B4(S9e 해시 없는 줄 5,741 전수 검증 · 11월 34 RECORD 영역 밖 0 독립 확인) · CE-B5(격리 index · commit-tree · CAS update-ref · E2 한정 reset) · CE-IF1(필수 명령 rc 0 + 기대 출력) · CE-IF2(하네스 원점 고정 · sweep.seen 전 표본 수집) · agy CE-IF1/CE-IF2/CE-N1 ①–③이 코드에 정확히 구현되었고, v3에서 남았던 가지 전환 · 상속 index · 시계 원점 δ · 미상 처리 · du 누락 · 블록 파서 틈까지 v4에서 닫혔다. | 원자료 대조 |
| **Q14** | 보장한다 — 격리 index(R/tmp/s10_index · read-tree bhead · add -f E2 · ls-files ↔ hash-object --no-filters ↔ on_disk · diff --cached 격리 == on_disk · diff-tree == files · ls-tree == staged)와 update-ref 기대 HEAD 비교 교체(CAS), reset -q <new> -- E2, --no-renames 관측 조합이 E2만 커밋하고 타 스테이지를 불변으로 둔다. 남는 경합은 v4 §C ①·③의 짧은 TOCTOU 창과 잠금 파일 잔존으로, §E-1 단독 사용 조건과 실패 시 손 확인 절차로 관리 가능하다. | 원자료 대조 |
| **Q15** | 빠짐없이 묶는다 — v3 §E를 대체한 v4 §E가 요청서 v4 경로/sha · 요청 커밋 · 실행기(e6a43431…) · 하네스(c9e7219e…) · 고정 도구 넷(K · Pf · G · env_profile) · D1=(A) 경로 · wheel 3분류(CF-IF1) · precheck 쓰기 범위 · 승인된 작업트리/가지 · 단독 사용 조건 · 11키 블록 명세를 빠짐없이 묶는다. | 원자료 대조 |
| **Q16** | 정확히 대체한다 — v3 §B의 A1 조상 검증 · P5/D8 precheck 쓰기 범위 · A9 x 모드 범위(직접 쓰기 vs 위임 도구) · CPU/SPn 수집 주체(사후 주 세션 meta) · S2 판정(자동 rc 0 + 사후 로그 분류 · 신원 판정은 S4) · W1 '가능성' 문구 · 변이 등록 판정식 구분이 정확하며, rc 표와 S10 한 길 구조는 v4 §B가 깔끔히 대체한다. | 원자료 대조 |
| **Q17** | 정확히 막고 알린다 — v4에서 v3의 길 A/B가 단일 경로(일곱 줄 read_refs → 조건 충족 시만 reset → --no-renames 관측, 어느 길이든 게시 뒤 git ≤ 3 · 고정 timeout 15 s · 소유 정체로 미차단)로 통합되었고, v3 §C ①의 가지 읽기 예외 틈은 v4 CF-IF3(바이트 읽기 + 모든 예외 미상)로 닫혔다. v4 §C ①·③(창 내부 전환 · 끊김 잠금 파일)은 단독 사용과 손 확인 절차로 수용 가능하다. | 원자료 대조 |

### 기답변 질문 (`Q1`–`Q12` · v1 §8 · v2 §D — 바뀐 것 반영)
- **Q1–Q7 · Q12**: 지난 답 그대로 (v3/v4의 `S9e` · 조상 `O_NOFOLLOW` · 묶음 강화 · W1 '가능성' 문구 정정으로 보강됨).
- **Q8**: **`ACCEPT`로 갱신** — v2 조건 2건과 v3/v4 지적 전체가 닫혀 남는 차단 · 조건 지적 `0`건.
- **Q9–Q11**: **v3/v4 반영 완료** — `v4 §E` 확정 문안 · `A13` 절차 · `CE-N1` ①–③ 코드 반영 및 v4 검증 수치(재현 25/25 · 합성 228/228 · 변이 232/232 · 기대 388/388) 독립 재계수 일치 확인.

---

## ③ 지난 지적 닫힘 표 (`CF-` 8건 · 주 세션 `MS-1`–`MS-4` · v2 `CE-`)

| ID | 출처 · 등급 | 상태 | 근거 (원자료 대조) |
|---|---|---|---|
| **CF-B1** | v3 (Codex · 차단) | **닫힘** | run.py:867-1027(identity에 worktree 4키·branch·head), :1461-1489(read_refs 7줄), :1499-1736(S10 시작 HEAD·게시 직전/뒤 재대조·묶은 가지 CAS·조건부 reset·--no-renames 관측) + R4-B1a–e(v3 RED→v4 GREEN) + F01–F16·X39·X42·X61·X63·X64 잡힘 |
| **CF-B2** | v3 (Codex · 차단) | **닫힘** | harness.py:66-67,321-324,350 · run.py:172-173,419-428,833-851,1868-1878(REDIRECT_VARS 7 선제 거부·명시적 git env·git_target 4항목+realpath 대조) + R4-B2a–e + F05·F06·F17–F22·X37 잡힘 (비차단 운용 참고 CG-N1) |
| **CF-IF1** | v3 (Codex · 보완) | **닫힘** | v4 §E-1:101-103 및 §B:40에서 11월 고정 ensurepip 2(pip 24.0 9c51d6ad… cacert.pem 선언·setuptools 79.0.1)·10월 일치 과학 wheel 28·시험 도구 wheel 4로 정확히 분리(11월 00_bundled_check.json 원자료 대조 일치) |
| **CF-IF2** | v3 (Codex · 보완) | **닫힘** | harness.py:68-70,349-351,416-424 · run.py:293-299,667-670,806-824,1553-1562(공통 CLOCK_MONOTONIC deadline env·게시 앞 60 s = 10+3×15+3+2·update-ref 10 s 고정·du deadline-2s 상한·비정상 종료 manual_check) + R4-IF2a–d + F23–F37·F65–F67·F70·F71·X59 잡힘 |
| **CF-IF3** | v3 (Codex · 보완) | **닫힘** | run.py:175,1461-1489,1650-1692,1821-1842(바이트 읽기·SHA40 소문자 ASCII·update-ref 앞 미상/new_commit null 선설정·모든 예외 미상·성공+옛값 미상·rc 3 4꼴) + R4-IF3a–d + F38–F49·M19·X38·X66–X69·X80·X81 잡힘 |
| **CF-IF4** | v3 (Codex · 보완) | **닫힘** | run.py:648-677,1803-1807(소유 뒤만 표본·R/E2/outer 3경로 모두 링크 아닌 폴더 lstat 필수·누락 시 CmdFailed→표본 멈춤/마지막 du 미관측 within null→ok 거짓) + R4-IF4a–b·R4-IF2d + F50–F53·X48 잡힘 |
| **CF-N1** | v3 (Codex · 비차단) | **닫힘** | v4 §B:51-68 rc 표가 실행기 rc 0/1/2/3 및 하네스 rc 2/124/125/126/음수/1 경로를 전수 정리 (사소한 문구 명료화만 CG-N2) |
| **CF-N2** | v3 (Codex · 비차단) | **닫힘** | run.py:171,718-776(object_pairs_hook 중복 키 거부·정확히 11키·request 정확히 2키·비공백 문자열·64/40 소문자 hex) + v4 §E-2:142-151 도구 검증/사람 확인 ①–⑥ 분리 + R4-N2a–e + F54–F62·M15 잡힘 |
| **MS-1** | v4 (주 세션 검토) | **닫힘** | run.py:1712 게시 뒤 기본 index 관측에 --no-renames 추가 + T107(d738c91b RED→v4 GREEN) + G01·X63·F13 잡힘 |
| **MS-2** | v4 (주 세션 검토) | **닫힘** | run.py:829-830,1120-1122,1461-1496,1636-1699(TARGET_ARGS 공유·7줄 read_refs·게시 전후 worktree 재대조·store_moved 미상·wt_moved reset 0) + T94·T108–T110(RED→GREEN) + G02–G04·G08·G09 잡힘 |
| **MS-3** | v4 (주 세션 검토) | **닫힘** | run.py:1821-1850,1920-1925(S10 기록 쓰기 예외 시 traceback + publish_text 포함 한 줄 stderr · rc 1 · 재시도 0) + T111–T112(RED→GREEN) + G05 잡힘 |
| **MS-4** | v4 (주 세션 검토) | **닫힘** | run.py:315,901-905(approved_target 글자 고정·checks 대조·못 읽음도 거부·info 기록) + T27·T115–T117(c8ad40c9 RED→v4 GREEN) + T118(F02 분리) + G10–G16 잡힘 |
| **CE-B1–CE-B5 / CE-IF1–CE-IF2 [C]** | v2 (Codex · v3 고침) | **닫힘** | v4 최종 코드에서 배타적 mkdir 소유/rc 3(CE-B1)·조상 O_NOFOLLOW(CE-B2)·precheck 3파일 바이트 검증 복사(CE-B3)·S9e 5,741줄 검증(CE-B4)·격리 index+CAS(CE-B5)·필수 명령 rc(CE-IF1)·하네스 원점/sweep.seen(CE-IF2) 모두 정적 확인 완료 |
| **CE-IF1 / CE-IF2 ①② / CE-N1 ①–④ / CE-N2 / CE-N3 [A]** | v2 (AGY) | **닫힘 (운용·이행 항목 유지)** | CE-IF1(v4 §E 확정 문안) · CE-IF2 ②(코드 조상 O_NOFOLLOW) · CE-N1 ①–③(필수 rc·mkdir OSError·int 0) · CE-N3(W1 가능성 정정) 모두 닫힘. CE-IF2 ①은 문서·절차 닫힘(현재 원장 울타리 0건 확인 · 승인 커밋 때 0→1 이행 대기), CE-N1 ④는 미재현 종결, CE-N2는 운용 위험으로 유지(CG-N3) |

---

## ④ 새 지적 목록 (`CG-` 접두사)

- **차단 (`CG-B*`)**: 없음 (`0`건)
- **조건 (`CG-IF*`)**: 없음 (`0`건)

### 비차단 (`CG-N1`–`CG-N3`)

#### `CG-N1` [비차단] REDIRECT_VARS 7개 밖 GIT_* 변수(GIT_GRAFT_FILE · GIT_SHALLOW_FILE · GIT_REPLACE_REF_BASE 및 설정 주입 core.hooksPath/commit.gpgsign) 운용 확인 및 다음 세대 확장 권고
- **근거 위치**: `docs/REIL_C4_ENV_REBUILD_REQUEST_v4_20261221.md:83,158; scripts/reil_c4_env_rebuild_run.py:172-173,419-428,925-932,1598-1599,1654; scripts/reil_c4_env_rebuild_harness.py:66-67,321-324; evidence/reil_c4_env_rebuild_selftest_v4_20261221/probe_git_env.py:60-71`
- **차단 여부**: 비차단 (`ACCEPT` 유지 · v5 불필요)
- **내용 (원자료 대조)**: 원자료 대조 — REDIRECT_VARS 7개와 git_target 대조가 게시 대상과 기본 index 재지정은 막지만, main_probe_git_env가 확인한 GIT_GRAFT_FILE · GIT_SHALLOW_FILE은 merge-base --is-ancestor(조상 판정)를 바꾸며(탐침은 부모 제거만 시험했고 합성 부모 접붙임이나 활성 GIT_REPLACE_REF_BASE는 미시험), GIT_CONFIG_COUNT/PARAMETERS/GLOBAL 주입은 update-ref의 reference-transaction 훅(core.hooksPath)이나 commit.gpgsign/gpg.program에 영향을 줄 수 있다. 다만 현재 컨테이너의 GIT_* 집합은 GIT_ASKPASS · GIT_CONFIG_COUNT/KEY_0..2/VALUE_0..2(credential.interactive · url…insteadOf) · GIT_EDITOR · GIT_SSL_CAINFO · GIT_TERMINAL_PROMPT뿐이므로(원장 §193 · §195) 이번 실행의 차단 요인은 아니다.
- **고칠 것**: 코드·v4 문서를 수정할 필요는 없다. (1) §E-3 4단계 precheck 직전 확인에 셸의 GIT_* 변수 이름 목록이 컨테이너의 알려진 집합뿐임(GIT_GRAFT_FILE · GIT_SHALLOW_FILE · GIT_REPLACE_REF_BASE · GIT_CONFIG_PARAMETERS · GIT_CONFIG_GLOBAL · core.hooksPath 주입 없음)을 함께 확인하고, (2) 3단계 이후 다음 세대 실행기 개정 시 컨테이너가 쓰지 않는 GIT_GRAFT_FILE · GIT_SHALLOW_FILE · GIT_REPLACE_REF_BASE · GIT_CONFIG_PARAMETERS를 REDIRECT_VARS에 추가하는 것을 권고한다.
- **확인 방법**: precheck 직전 GIT_* 이름 목록 확인 기록(값 미기록) 및 다음 세대 실행기 REDIRECT_VARS diff로 확인한다.

#### `CG-N2` [비차단] v4 §B rc 표 4행(line 60 · S10 앞 예외 + STOP.json 쓰기 실패)의 'R · E2' 잔존 표기 명료화
- **근거 위치**: `docs/REIL_C4_ENV_REBUILD_REQUEST_v4_20261221.md:58,60; scripts/reil_c4_env_rebuild_run.py:1909-1914`
- **차단 여부**: 비차단 (`ACCEPT` 유지 · v5 불필요)
- **내용 (원자료 대조)**: 원자료 대조 — run.py:1909-1912는 'E' in run.owned일 때만 run.write_stop(rec)을 부르므로, S10 앞 예외 뒤 STOP.json 쓰기 실패로 rc 1 종료되는 길에서는 R과 E2가 디스크에 이미 남아 있고 STOP.json(없거나 덜 쓰임)과 11_after_commit.json만 없다. 그러나 v4 §B 60행의 'R · E2 · STOP.json · 11_after_commit.json 없음'은 58행('R · E2 · **STOP.json 없음**')과 달리 강조가 없어 R과 E2까지 없는 것처럼 읽힐 여지가 있다.
- **고칠 것**: v5 재발행은 불필요하며, 실행 승인 요청 요약이나 다음 문서 개정 시 'R · E2 (남음) · **STOP.json (없거나 덜 쓰임) · 11_after_commit.json 없음**'으로 구분 표기한다.
- **확인 방법**: 실행 결과 보고/문서 정정 시 해당 행의 구분 표기로 확인한다.

#### `CG-N3` [비차단] 실행 전 외부 운용 전제 유지 확인 (D1=(A) SP₀ 부모 권한·정리, §E-3 단독 사용·배경 명령 ≥ 2,400 s·컨테이너 재시작 복구 절차)
- **근거 위치**: `docs/REIL_C4_ENV_REBUILD_REQUEST_v4_20261221.md:83,113-115,158-166; docs/REIL_PREREQUISITES_STATUS_20261004.md:5170-5175`
- **차단 여부**: 비차단 (`ACCEPT` 유지 · v5 불필요)
- **내용 (원자료 대조)**: 원자료 대조 — SP₀ 부모(이전 세션 하네스 폴더)의 실제 쓰기 허용·세션 중 정리 여부, PyPI 도달, 실제 34 RECORD 재현은 실행 전 미확인이며, 원장 §195:5170에서 2026-12-22 변이 조각 3 실행 중 실제 컨테이너 재시작이 1회 관측되었다. v4 §E-3 4–6단계가 배경 명령 ≥ 2,400 s, 실행 중 턴 종료·git 호출 금지, 비정상/재시작 시 손 확인 ①–⑤를 정확히 반영하고 있다.
- **고칠 것**: 승인 실행 시 §E-3 1–6단계(승인 직전 원장 울타리 0 → 직후 1, precheck rc 0 및 사람 확인 ⑥ 통과 후에만 run 1회, 실패 시 자동 (B) 전환·정리 0, 2a 통과 뒤 2b/3/4 착수 전마다 G 실행, 3단계에서 (C) 고정 뿌리 재판단)를 그대로 준수한다.
- **확인 방법**: 승인 커밋 기록 · precheck 결과 · 2a 실행 보고서(하네스 rc · 11_after_commit.json · G 보고)로 확인한다.

---

## ⑤ 미확인 · 미실행 범위 (`NOT_RUN` / `NOT_EVALUATED`)

- S9a–S9e에서 실제 도구(K · Pf · G)와 S9e를 실제 재구축 venv에 실행한 결과 (실행 전 — NOT_RUN)
- 실제 PyPI(pypi.org · files.pythonhosted.org) 도달 가능 여부 및 동일 28+4 wheel 제공 여부 (네트워크 금지 — NOT_RUN)
- 새 컨테이너 샌드박스에서 옛 경로 SP₀(/tmp/claude-0/-home-user-Yonghoon-DEM-DFT/b881d255-9513-5adc-9b14-3c0be18d7ad6/scratchpad) 생성 허용 및 세션 중 하네스 정리 여부 (실행 전 — NOT_RUN)
- 실제 venv 생성 뒤 34 RECORD · 11 봉인 파일의 11월 바이트 재현 및 CPU 차이 무영향 여부 · 운영 시작 지연 δ 실측 (실행 전 — NOT_RUN)
- 실자료(LFP_Data.xlsx) · util_LFP.py(사본 포함) · COMSOL 계산 (개봉/실행 금지 및 보류 — NOT_EVALUATED)

세부 정량 대조 표는 `evidence/REBUILD_V4_CROSSCHECK.md`, 전체 파일 · 트리 해시 및 재계수 JSON은 `evidence/TARGET_IDENTITIES.json`에 수록했다.
