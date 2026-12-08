[AGY 독립 리뷰] REIL-C4A-EXEC-v1 — ACCEPT_IF · 추론 최상(XHigh)

- **요청 ID:** `REIL-C4A-EXEC-v1` (REIL C4-A 실행 요청서 v1 — H Phase A 실자료 실행 1 회 · 자료 복원 U3 · 결속 블록)
- **검토자:** AGY (독립 반박 리뷰 · 추론 최상(XHigh))
- **대상 커밋 · 브랜치:** `d911240a4ad7f973838e96f4e94a12731c15a355` · `claude/14-gate-code-review-9qkx05`
- **대상 식별 확인 (`원자료 대조`):**
  - `bms-balancing/docs/REIL_C4A_EXEC_REQUEST_v1_20261208.md`: 102,308 B · sha256 `825171b28662fef167e12402ef1421c746678ab1a6f16f44db2dc6ca902bf8f5`
  - `bms-balancing/evidence/reil_c4a_exec_request_20261208/` git tree `2febd19667372919ebf91e6d43cc909e8a1d7410` (15 files · 163,776 B)
  - `bms-balancing/evidence/reil_c4a_impl_20261208/` git tree `2f6ba6d9e961098d77eb5fe53005caac1f001ff` (앞 회차 `ede0168ec15e74263f500a6406f3073be8eda32d` 와 완전 동일)
  - `git diff --name-status ede0168e..d911240a`: `.gitattributes`, 실행 요청서/발송문, `REIL_C4A_IMPL_RESULT_CORRECTION_20261208.md`, 원장 §159–§164, `evidence/reil_c4a_exec_request_20261208/*`, 앞 회차 보존 회신만 추가/수정 — 구현 코드·시험·봉인·이전 증거 변경 0건.
- **독립성 공개:** 로컬 저장소의 읽기 전용 `git archive` 로 `d911240a4ad7f973838e96f4e94a12731c15a355` 와 `ede0168e..d911240a` diff 목록만 확인했습니다 (`git fetch`/`clone`/네트워크 0회). 이전 라운드의 AGY 자체 `VERDICT.json` (`AGY_REIL-C4A-IMPL-RESULT_review/VERDICT.json`) 은 JSON 스키마 일관성 확인 용도로만 참조했습니다. `d911240a` 이후 커밋, 이번 라운드 Codex 판정문, Claude 통합 초안은 열지 않았습니다. 제공된 코드·도구·명령 줄의 실행/import, 설치/venv/pip, 실자료 개봉, COMSOL 실행, 저장소 수정·커밋·브랜치·PR 생성을 일절 수행하지 않았습니다.

---

## 질문별 답변 (Q1–Q12)

- **Q1 (결속 블록 값·형):** **예 (`원자료 대조`).** 독립 stdlib AST 추출 및 `_canon`/형 대조 결과, `c4a-binding` 1개 블록의 10개 키 전체(`canon sha256 = 8bf55cad1d1bde11671df388e3d48377e4313f196736ac463abbfad8d272a651`)가 `scripts/reil_c4a_run.py` (`prepare_a` 1714–1725)와 `scripts/reil_c4a_launch.py` (`precheck` 952–961)의 소비값과 형(`float`/`int`)까지 100% 일치합니다. 저장소 입력 11개(`P0_RESULT.json`, `C6_MANIFEST.json`, `ARRAYS_MANIFEST.json`, `evidence/reil_c4e1_20261106/run/` 정확히 8개) 재해시 일치, 자료 고정값 2개(`LFP_Data.xlsx` 10,841,377 B `fd50e095…` · `util_LFP.py` 33,754 B `3c19e45e…`) 5개 봉인 파일 일치, `times_s` 내 `child_wait: 28500.0` 포함, 5개 절대 POSIX 경로 정규형 확인 완료.
- **Q2 (증거 폴더 이름표 `reil_c4a_20261208`):** **예 (`원자료 대조` · `정적 추론`).** `paths.evidence`가 `a0` 전에 결속되므로 요청서 기준 이름표 고정이 타당합니다. 4개 봉인 프로그램(`launcher_a:150`, `OUTER_v3:50`, `JUDGE_v3:85`, `END_WRITER_v3:29`)은 `^reil_c4a_20[0-9]{6}$` 형식만 검사하고 날짜를 대조하지 않으며, 현재 해당 정규식과 겹치는 폴더는 0개이고 정본 시각은 `T_a`입니다(E1 §120 선례). v2를 같은 날 발행하면 `reil_c4a_20261208`을 유지해 결속 변경을 피할 수 있고, 다른 날짜/이름표를 원하면 `paths.evidence`·`.gitattributes`·`b1`·`b6`를 함께 갱신하면 됩니다.
- **Q3 (자료 복원 `r4`–`r12` 안전·`<무자격 git>`·네트워크 범위):** **부분 아니오 — `EXR-IF1` 조건부 정정 필요 (`원자료 대조` · `정적 추론`).** 원천 URL·커밋 `1188c371…`·두 경로·git 5단계·240 s 상한·sha/bytes 대조는 E1-2(`reil_c4e_run.py:57–62, 665–716`)와 일치하며, `<R>/git`·`<R>/blobs` 분리 후 `r10` 통과 바이트만 `SP/c4e1/data`로 복사하는 구조는 E1-2보다 안전합니다. 외부 네트워크도 `r1`과 `r5`–`r9` 밖에서는 쓰이지 않습니다(`g3`는 작성 저장소 동기화). **그러나 `<무자격 git>`(v1 L549)은 E1-2의 실제 `fetch` 환경 규칙을 누락했습니다.** E1-2(`scripts/reil_c4e1_launch.py:116, 398–406, 846–847`, 원장 §87 `FUTURE-01`)는 `child_env` 위에 `fetch_env`를 씌워 `GIT_CONFIG_NOSYSTEM=1`·`GIT_CONFIG_GLOBAL=/dev/null`로 시스템(`/etc/gitconfig` — `DRAFT_NOTES.md:140`에서 `filter.lfs.*` 확인)·전역(`/root/.gitconfig`)·XDG git 설정을 차단하고 감사된 `http.proxyAuthMethod=basic`만 주입했으며, `fetch_source_precheck`(462–475)로 `git config --list --show-scope --show-origin`과 `ls-remote --get-url`을 네트워크 전에 검증했습니다. v1은 이를 모두 빠져 있어 실행 시점의 시스템/전역/XDG 설정(`credential.helper`, `http.extraHeader`, `url.*.insteadOf`, `http.proxy`, `http.sslVerify`, `includeIf` 등)이 비격리·미검증 상태로 남습니다 → v2에서 `EXR-IF1`로 보강.
- **Q4 (읽기 경로 `r0`–`r3`를 `a0` 앞에 두는 것):** **예 (`원자료 대조` · `정적 추론`).** 1저자의 채팅 승인 및 앱 승인 카드 확인 뒤, `a0` 시계 시작 전에 `r0`–`r3`을 두는 것은 E1 재개 v2 `R1`·§120 선례와 일치하며(E1 §116–§117 카드 대기로 인한 착수 창 소진 방지), 실제 git 네트워크 받기(`r5`–`r9`)는 승인 `§NN` 커밋(`a2`) 뒤에 수행되고 `r0`–`r3` 결과도 승인 `§NN`과 `03_read_path.json`에 남므로 "네트워크는 승인 뒤에만" 원칙과 합치합니다.
- **Q5 (wrapper 셸 줄 `b2`–`b4` · `b6` · `c1` ↔ 외곽 v3 계약 · 정정 기록 §2):** **예 (`원자료 대조`).** `b2`–`b4`는 `FRAME_COPIES` 정확히 3개 복사, `b6`(`set -C`)은 `K_OVERALL_A`(`REIL_C4A_OVERALL`)·`section`·정수 `T_a`·`T_end = T_a + 36000`·`R = 1800` 및 세 `{path, sha256}`(`execution_request`, `sources_a`, `sources_a_frame`)을 결속 블록·승인 블록과 동일하게 생성, `c1`은 `launch_epoch.txt`/`wrapper_output.txt` 미존재 확인 및 배타 기록 뒤 `setsid nohup <E>/00_outer.py start phase_a <E> §NN < /dev/null &`를 띄워 `OUTER_DRAFT_v3`(14–15, 85–86, 194–208, 273–354) 및 정정 기록 §2와 정확히 맞습니다(단 v2 발행 시 `v1 → v2` 파일명 6곳 동기화 필요 — `EXR-N3`).
- **Q6 (`b9` · `b10`이 `IMR-N2` (b)를 닫는가):** **예 (`원자료 대조`).** `b9`는 `reil_c4a_env_gate.py --out <E>/02_gate.json`을 `-I -B`·`set -C`로 실행하고 `rc=0`일 때만 진행(fail-closed, `reil_c4a_env_gate.py:420–446` 확인), `b10`은 `r12`와 별도로 `c1` 직전에 `SP/c4e1/data`의 비링크 폴더·정확히 2개 일반 파일(`lstat`)·bytes/sha256을 배타 기록합니다. 둘을 `b` 커밋 전·`c1` 직전에 둔 위치도 `c` 중 HEAD 불변 규칙과 충돌하지 않으며 `IMR-N2` (b)를 닫습니다.
- **Q7 (`h1`이 `IMR-N1` · `IMR-N2` (c)를 닫는가):** **예, 경미한 비차단 보강점 `EXR-N1` 있음 (`원자료 대조` · `정적 추론`).** `h1`은 `IMR-N1` 3항(`END_RECORD.validity.valid`, `HEADER.approval.section_sha256`과 `IDENTITY.section_sha256` **양쪽 키 존재 및 일치**, `STORE_A.json` sha 및 인계 unit별 최종 `phase_a_complete` 사건 — `reil_c4_hb.py:1002,1114,1172` 확인)과 `IMR-N2` (c)(`t_a0 − S0`)를 모두 교차 확인합니다. `reil_c4a_run.py:207` `_utc()`가 밀리초 자름임을 확인해 `ub = start_utc + 0.001 − S0` 상한(`upper_bound`, 증명)과 `est = start_utc − prepare_elapsed_s` + 1 s 여유(`estimate`, 가정)의 구분이 타당하며, 실패 시 판정을 변경하지 않고 결과 §에 기록하며 ④ 거짓일 때 §8 산술 주장을 보류하는 처분도 적절합니다. 다만 `EXR-N1`(무효 실행으로 `STORE_A.json` 미생성 시 `FileNotFoundError`, 시계 역행 하한 미검사)을 비차단으로 남깁니다.
- **Q8 (a → h1 원장 불변 · 판정기 681 docstring 어긋남):** **예 · 비차단 (`원자료 대조`).** 실제 `d911240a` 원장 바이트(끝 `.\n`, 빈 줄 없음)로 독립 확인한 결과 `\n## §165 …` 덧붙임은 마지막 § 원문 끝에 `\n`을 더해 `section_sha256`을 실제로 바꿉니다(빈 줄 없는 덧붙임만 불변). 따라서 `a → h1` 원장 불변 유지 및 실행 뒤 `a` 커밋 바이트 기준 재절단 처분은 정확하며, GREEN 봉인된 `JUDGE_DRAFT_v3`를 고칠 필요 없는 비차단 사항입니다.
- **Q9 (커밋 관문 §7-3 · `<비밀 검사>` · §7-6 크기 위험 처분):** **예, 경미한 비차단 보강점 `EXR-N2` 있음 (`원자료 대조` · `정적 추론`).** `x1`–`x6`은 E1 v3 `PRE_06` 및 `OUTER_DRAFT_v3:674–716`과 일치하며(저장소·초안·증거 31개 파일 독립 스캔 결과 `<비밀 검사>` 10패턴 및 `URL_ACCOUNT` 모두 0건), `<비밀 검사>`는 값 출력 없이 패턴 10종+환경 비밀값을 검사합니다. §7-6 크기 위험 처분(50 MiB/100 MiB 초과 시 unstaged 상태로 멈추고 1저자에게 질의, 임의 분할·압축·상한 변경 금지)도 fail-closed로 타당합니다. 비차단 `EXR-N2`(문서 커밋 `a1`에는 `URL_ACCOUNT` 미적용·`API_KEY` 환경변수명 미포함·`g3` 셸 rc 0 주의·`test ! -e` 심볼릭 링크 참고)를 남깁니다.
- **Q10 (예산 §9 · 착수 창 순서 · 감시 5회 · R 1,800 s · 권한 카드):** **예, 사전 확인 권고 `EXR-N3` 있음 (`원자료 대조` · `정적 추론`).** 예산 산술(`5,400 + 28,800 + 1,800 = 36,000`, `300 + 900 + 25,800 + 600 + 900 + 300 = 28,800`, `6,600 × 5 = 33,000 ≥ 28,860`)이 U2 = v4 §8 및 봉인 상수와 일치하며, `a2 → r4–r12 → b → c1` 순서·감시 5회·R 1,800 s 모두 타당합니다. 세션 권한 카드는 문서로 제어할 수 없으므로 실행 전 확인이 적절하되, `a2 → c1`에 약 20회 순차 도구 호출이 있으므로 반드시 **`a0` 전에** 비프롬프트(자동 승인) 권한 상태를 확인해야 합니다(`EXR-N3`).
- **Q11 (§10 밝힐 것 중 실행 전 고칠 것):** **§10의 3(`자료 복원 = 새 네트워크 접근`) 1건만 실행 전 v2 정정 대상(`EXR-IF1`)이며, 나머지 17개 항목은 차단 사유가 없습니다 (`원자료 대조` · `정적 추론`).**
- **Q12 (조건부 수용 `ACCEPT_IF` 가능 여부):** **예 — 판정 `ACCEPT_IF`.** 봉인 코드·시험·봉인 목록을 고쳐야 할 결함은 0건(`EXR-B*` = 0)이며, 실행 전 요청서 v2 문서 정정 조건 1건(`EXR-IF1`)만 반영·확인하면 실행 요청서로 수용 가능합니다(이 리뷰는 실행 승인 자체가 아니며, v2 반영 후 1저자의 별도 실행 승인이 필요합니다).

---

## ① 판정과 수용 범위

- **판정:** **`ACCEPT_IF`**
- **기능·설계 정합성 / 절차 안전성 / 전달 완결성 분리 평가:**
  - **결속·계약·판정 체계:** `c4a-binding`(10키·형·정규 경로), `00_overall.json` 및 wrapper 셸 줄(`b2`–`b4`, `b6`, `c1`), `b9`·`b10`(`IMR-N2`(b)), `h1`(`IMR-N1`·`IMR-N2`(c)), `a → h1` 원장 불변, 커밋 관문(`x1`–`x6`), 실패 종결/R1/F3, 예산 산술 모두 봉인 구현(`d911240a`) 및 E1 선례와 정합적입니다.
  - **절차 보완 필요 범위 (`EXR-IF1`):** 자료 복원 `r5`–`r9`의 `<무자격 git>`이 E1-2의 `fetch_env`(`FUTURE-01`) git 설정 파일 격리 및 네트워크 전 `git config`/`ls-remote --get-url` 확인을 누락해 문서 설명과 실제 E1-2 구현이 어긋납니다.
  - **수용 범위:** 요청서 v2(`docs/REIL_C4A_EXEC_REQUEST_v2_20261208.md`)에 `EXR-IF1`을 반영하고 `v1 → v2` 경로 참조 동기화 및 정적 검사를 통과하면 실행 요청서로 수용합니다. 봉인된 구현 코드·시험·`SOURCES_A`·`SOURCES_A_FRAME`·`reil_c4a_env_gate.py`의 변경이나 재시험·재봉인은 요구하지 않습니다.

---

## ② 차단 지적 및 조건부 수용 조건 (`ACCEPT_IF`) 과 최소 정정

- **하드 차단 지적 (`EXR-B*`):** **0건** (설계 재검토 또는 봉인 코드/시험 변경을 요하는 차단 결함 없음).
- **조건부 수용 조건 (`ACCEPT_IF` 실행 전 요청서 v2 문서 정정 조건):** **1건 (`EXR-IF1`)**

### `EXR-IF1` — `<무자격 git>`의 E1-2 `fetch_env`(`FUTURE-01`) git 설정 격리 및 네트워크 전 설정/URL 확인 누락

- **ID:** `EXR-IF1`
- **관련 요청서 항목 · 질문 ID:** §4 `r5`–`r9` (L274–278), §8 `<무자격 git>` (L549, L559–562), §10-3 (L596–598) · `Q3`, `Q11`, `Q12`
- **위치:**
  - `bms-balancing/docs/REIL_C4A_EXEC_REQUEST_v1_20261208.md:274-278,549,559-562,596-598`
  - 대조 근거: `bms-balancing/scripts/reil_c4e1_launch.py:115-130,398-406,462-475,846-847`
  - `bms-balancing/docs/REIL_PREREQUISITES_STATUS_20261004.md:2332,2346-2347,2359-2360` (§87)
  - `bms-balancing/evidence/reil_c4a_exec_request_20261208/DRAFT_NOTES.md:139-140`
- **발생 조건:** `r5`–`r9` 실행 시 호스트의 `/etc/gitconfig`, `/root/.gitconfig` (`$HOME/.gitconfig`), 또는 `$XDG_CONFIG_HOME/git/config`에 설정 항목(예: `filter.lfs.*`, `credential.helper`, `http.extraHeader`, `url.*.insteadOf`, `http.proxy`, `http.sslVerify=false`, `includeIf`)이 존재하는 상태에서 `<무자격 git>`을 호출할 때(정적 반례 — 실제 실행 재현 아님).
- **근거 수준:** `원자료 대조` · `정적 추론`
- **차단 여부:** `blocking: false` (`ACCEPT_IF` 실행 전 요청서 v2 정정 조건 · `severity: P2`)
- **영향:** 요청서 §8(L559–560)과 §10-3(L596–597)은 `<무자격 git>`이 "E1-2의 받기가 쓴 환경 규칙 그대로"라고 적었으나, 실제 E1-2(`reil_c4e1_launch.py:846–847`)는 `child_env` 위에 `fetch_env`(`398–406`, `FUTURE-01`)를 적용해 `GIT_CONFIG_NOSYSTEM=1` · `GIT_CONFIG_GLOBAL=/dev/null`로 시스템/전역/XDG git 설정을 차단하고 감사된 `http.proxyAuthMethod=basic`만 command-line 설정으로 주입한 뒤 `fetch_source_precheck`(`462–475`)로 설정 원천과 rewrite 후 유효 URL을 사전 검증했습니다. v1은 환경변수 `GIT_*`만 제거해 `/etc/gitconfig`·`/root/.gitconfig`·XDG 설정이 그대로 적용되며, 실행 시점에 설정 원천·유효 URL을 검증하지 않아 차단 기준 (c) 자격증명 경로 차단 및 (d) 원천 URL 무결성 보장이 E1-2 대비 약화되고 문서 기술과 실제 선례가 어긋납니다.
- **최소 정정 (요청서 v2 문서 정정만 · 봉인 코드/시험/목록 변경 0):**
  1. §8 `<무자격 git>` (L549)에서 `GIT_*`(`GIT_SSL_CAINFO` 제외 — 기존 `GIT_CONFIG*` 포함) 제거 뒤 E1-2 `fetch_env`와 동일하게 `GIT_CONFIG_NOSYSTEM="1"`, `GIT_CONFIG_GLOBAL=os.devnull`, `GIT_CONFIG_COUNT="1"`, `GIT_CONFIG_KEY_0="http.proxyAuthMethod"`, `GIT_CONFIG_VALUE_0="basic"`을 설정하고 `env_set`에 기록한다(단, 1저자가 읽기 전용 확인으로 `/root/.gitconfig`에 `http.proxyAuthMethod`가 더 이상 없고 불필요함을 확인한 경우에 한해 `GIT_CONFIG_COUNT="0"` 선택 가능; E1-2 §121 MATCH와 동일하게 두려면 `basic` 유지 권장).
  2. `r7` 직전(`r6` 뒤 또는 새 줄 `r6b`, 네트워크 0, `<R>/02_git.txt` 기록)에 `<무자격 git>`으로 (i) `git -C <R>/git config --list --show-scope --show-origin`을 확인해 `system`/`global`/`worktree` 원천 0건 및 금지 키(`url.*.insteadOf`, `http*.proxy`, `core.gitproxy`, `core.sshCommand`, `credential*.helper`, `http*.extraHeader`, `http*.sslVerify=false`, `include`/`includeIf`) 0건(오직 감사된 `command` + `init`/`remote` `local` 키만 허용), (ii) `git -C <R>/git ls-remote --get-url origin`이 고정 `REIL-UConn` HTTPS URL과 정확히 일치함을 확인하는 fail-closed 검사를 추가한다.
  3. §8 L559–562와 §10-3 L596–598의 설명을 `reil_c4e1_launch.py` `fetch_env`(`116, 398–406, 846–847`) 및 사전 확인 반영으로 정정한다(사후 `.git/shallow`·`alternates` 확인은 커밋 고정 `show` + `r10`/`r12`/`b10` 바이트·SHA-256 대조로 대체함을 명시).
  4. `docs/REIL_C4A_EXEC_REQUEST_v2_20261208.md` 발행 시 §1-4, §1-5, `b1`, `b6`, `b7`, §5-4의 모든 `v1 → v2` 파일명 참조를 동기화하고 정적 검사(`binding.py check`, `check_request.py`)를 재확인한다.
- **종결 조건:** 위 (1)–(4)가 반영된 `docs/REIL_C4A_EXEC_REQUEST_v2_20261208.md` 커밋 및 갱신된 정적 검사(`c4a-binding` OK, `bash -n`/AST 통과, `<무자격 git>` 합성 시험에 `GIT_CONFIG_NOSYSTEM=1`·`GIT_CONFIG_GLOBAL=/dev/null`·사전 확인 반영, 봉인 코드/목록 변경 0) 확인.

---

## ③ 비차단 지적

### `EXR-N1` — `h1` 사후 교차 확인 스크립트의 두 경계 조건 (`STORE_A.json` 미존재 시 예외 · 시계 역행 하한 미검사)

- **ID:** `EXR-N1`
- **관련 요청서 항목 · 질문 ID:** §4 `h1` (L302), §5-6 (L405–414), §10-10 (L613), §10-17 (L630–632) · `Q7`
- **위치:** `bms-balancing/docs/REIL_C4A_EXEC_REQUEST_v1_20261208.md:302,325,405-414`
- **발생 조건:** (1) `D_rec` 초과 등 무효 실행에서 `END_RECORD.json`은 생성되었으나 `store_publish.ok=False`로 `run/STORE_A.json`이 생성되지 않은 상태에서 `h1`을 호출할 때(정적 반례); (2) 호스트 실시간 시계가 `S0`와 `HEADER.start_utc` 사이 역행(`ub < 0` 또는 `d < -1.0`)했을 때(정적 반례).
- **근거 수준:** `원자료 대조` · `정적 추론`
- **차단 여부:** `blocking: false` (`severity: P3`)
- **영향:** `h1`은 사후 기록 전용이며 판정기/수동 판정/실행 유효성을 변경하지 않으므로 fail-open을 일으키지 않습니다. 다만 `STORE_A.json`이 없을 때 `09_postrun.json`을 남기지 못하고 `FileNotFoundError`로 종료하며, 시계 역행 시 `ub <= 300.0`이 참으로 평가될 수 있습니다(원시 시각 값은 기록됨).
- **최소 정정:** 요청서 v2 작성 시 선택 보강 — `STORE_A.json` 존재 여부를 먼저 확인해 미존재 시 `st_ok=False`로 `09_postrun.json`을 정상 기록하고, `0.0 <= ub <= 300.0` 및 `-1.0 <= d + 1.0 <= 300.0` 하한 검사(또는 시계 역행 표지)를 추가.
- **종결 조건:** 비차단 기록 보강 권고로 수용(v2 선택 반영 가능).

### `EXR-N2` — `<비밀 검사>`·`a1` 문서 커밋의 `URL_ACCOUNT`/`API_KEY` 보강 및 `g3` 반환 코드·`test ! -e` 주의

- **ID:** `EXR-N2`
- **관련 요청서 항목 · 질문 ID:** §3 (L249), §4 `r4`/`b1`/`c1`/`g3` (L273, 282, 292, 301), §7-3 (L506–512), §8 `<비밀 검사>` (L548, L556–558) · `Q9`
- **위치:** `bms-balancing/docs/REIL_C4A_EXEC_REQUEST_v1_20261208.md:249,273,282,292,301,548`
- **발생 조건:** (1) `r` 실패 등으로 도구 출력을 결과 §에 붙여 `a1`·`a2`(x1 미실행)로 커밋할 때 `://user:pass@` 형태나 `*_API_KEY` 환경변수 값이 포함된 경우(정적 반례); (2) `g3`의 `git push`가 실패했을 때 셸 종료 코드만 보고 성공으로 오인하는 경우; (3) `r4`/`b1`/`c1` 대상 위치에 끊어진 심볼릭 링크가 존재하는 경우(하류 `mkdir`·`launcher_a lstat`에서 차단).
- **근거 수준:** `원자료 대조` · `정적 추론`
- **차단 여부:** `blocking: false` (`severity: P3`)
- **영향:** 증거 커밋(`b`/`c`/`g`/`r`)은 `x1`의 `URL_ACCOUNT`가 방어하므로 차단 수준은 아니나, 문서 커밋(`a1`)은 `<비밀 검사>`만 거칩니다. `g3`는 마지막 `printf`가 성공해 `git push` 실패 시에도 셸 rc가 `0`이 되므로(E1 v3 `g3` 동일) 실행자가 반드시 `push_rc=0`을 확인해야 합니다.
- **최소 정정:** 요청서 v2 작성 시 선택 보강 — `<비밀 검사>` `P`에 `URL_ACCOUNT` 정규식을, `E` 환경변수명 정규식에 `API_KEY`를 추가하고, 실행 시 `g3`의 `push_rc=0`을 명시적으로 대조.
- **종결 조건:** 비차단 보강 권고로 수용(v2 선택 반영 가능).

### `EXR-N3` — v2 발행 시 6개 파일명 참조 동기화 및 `a0` 이전 세션 권한 카드 상태 확인

- **ID:** `EXR-N3`
- **관련 요청서 항목 · 질문 ID:** §1-4 (L126), §1-5 (L151), §4 `b1`/`b6`/`b7` (L282, 287, 288), §5-4 (L363), §9 (L582–584) · `Q2`, `Q5`, `Q10`
- **위치:** `bms-balancing/docs/REIL_C4A_EXEC_REQUEST_v1_20261208.md:126,151,282,287,288,363,582-584`
- **발생 조건:** `EXR-IF1` 반영을 위해 `v2` 문서를 만들 때 6곳 중 한 곳이라도 `v1` 경로가 남거나, `a0` 시작 뒤 `a2 → r4–r12 → b → c1` 약 20회 순차 호출에서 권한 승인 카드가 매번 뜰 때.
- **근거 수준:** `원자료 대조` · `정적 추론`
- **차단 여부:** `blocking: false` (`severity: P3`)
- **영향:** `b1`/`b6`/`b7` 경로 누락 시 첫 착수에서 즉시 거부되며(`fail-closed`), `a0` 뒤 권한 카드 대기가 누적되면 5,400 s 착수 창을 소진할 수 있습니다.
- **최소 정정:** v2 작성 시 `REIL_C4A_EXEC_REQUEST_v1_20261208.md` 문자열 전수 검색으로 6곳을 `v2`로 일괄 갱신하고 정적 검사 재확인; 실행 전 `a0` 호출에 앞서 세션의 셸·편집 도구 권한 자동 승인 상태를 확인.
- **종결 조건:** 비차단 운영 체크리스트로 수용.

---

## ④ 실제 수행한 검증과 미확인 범위

### 수행한 독립 정적 검증 (`원자료 대조` · `정적 추론`, 제공 코드/도구 실행·import 0회)
1. **커밋·트리·변경 범위 고정 (`원자료 대조`):** `d911240a` 읽기 전용 `git archive`에서 핵심 파일 32종 + `evidence/reil_c4a_exec_request_20261208/` 15파일 + `evidence/reil_c4e1_20261106/run/` 8파일의 크기·SHA-256과 git tree SHA를 독립 산출·대조했습니다(`evidence/TARGET_IDENTITIES.json`). `ede0168e..d911240a` diff에서 구현·시험·봉인·이전 증거 변경 0건 확인.
2. **`c4a-binding` 독립 재구성·형 대조 (`원자료 대조`):** 자체 stdlib AST 파서(`agy_crosscheck_exr.py`)로 `reil_c4a_run.py`, `reil_c4a_launch.py`, `reil_p0.py`, `reil_c4e_run.py`, `OUTER_v3`, `JUDGE_v3`, `END_WRITER_v3` 상수를 읽어 `c4a-binding` 10개 키 전체의 `_canon`과 Python 형(`int`/`float`)·정규 경로·5개 파일 원자료 상수 일치를 독립 검증(불일치 0건, `canon sha256 = 8bf55cad…`).
3. **43개 셸 줄 + 4개 고정 명령 정적 검증 (`원자료 대조`):** 이름표 유일성(§4 37 + §7-3 6 = 43, 중복 0), 줄 연속/heredoc/`→` 0건, `<확인>`=E1 v3 §8·`r3`=E1 v3 `d3` 일치, Python `-c` 스니펫 7개 펼침 전/후 AST 파싱, 시험 자리표시자 펼침 후 잔여 자리표시자 0건, `b6` `printf` JSON 출력 ↔ `OUTER_v3` `overall()` 대조, `b7` 12개 경로 존재 확인, 인용 SHA 40/40 일치 확인.
4. **E1-2 `fetch_env` 대조 및 비밀/URL 스캔 (`원자료 대조`):** `<무자격 git>`과 `scripts/reil_c4e1_launch.py` (`fetch_env`, `FETCH_GIT_CONFIG`, `fetch_source_precheck`, `launch:846–847`) 대조로 `EXR-IF1` 도출. 31개 저장소/초안/증거 파일에 `<비밀 검사>` 10패턴 및 `OUTER_v3` `URL_ACCOUNT` 독립 스캔(0건).
5. **원장 덧붙임 민감성 및 `h1` 감사 (`원자료 대조`):** `d911240a` 실제 원장 바이트로 `\n## §` 덧붙임 시 마지막 § SHA 변경·빈 줄 없는 덧붙임 시 불변을 메모리 내에서 확인하고, `h1`의 키·사건명(`reil_c4_hb.py`)·`_utc()` 정밀도(`reil_c4a_run.py:207`) 및 경계 조건을 대조(`evidence/EXEC_REQUEST_CROSSCHECK.md`).

### 미확인 범위 (`NOT_RUN` · `NOT_EVALUATED`)
- **`NOT_RUN`:** 제공된 정적 검사 도구(`evidence/reil_c4a_exec_request_20261208/tools/*`), 요청서 43개 셸 줄, 고정 명령 4종, `bash -n`, `pytest`, `c4a_callcount`, `reil_c4a_env_gate.py`, `reil_c4a_{run,launch}.py`, `OUTER`/`JUDGE`/`END_WRITER` 초안의 실행 또는 import. 제출자의 `39/39`·`binding OK`·`12/12` 기록은 **`요청자 보고`**로만 구분하며 리뷰어 실행 PASS로 승격하지 않습니다.
- **`NOT_EVALUATED (미확인)`:** 실행 호스트의 실시간 `/tmp/claude-0/.../scratchpad` 상태(`SP/reil_env18`, `SP/c4e1`·`SP/c4a` 부재), 실제 `/etc/gitconfig`·`/root/.gitconfig`·XDG 설정, 환경변수, 프록시 인증 동작, 디스크 여유, 세션 권한 카드 설정, 8시간 컨테이너 수명.
- **`NOT_EVALUATED`:** 실제 네트워크 접근, `add_repo` 카드 흐름, GitHub `REIL-UConn` 커밋 `1188c371…` 가용성, 실자료 복원·개봉, 실제 `phase_a` 실행, C4-B 및 COMSOL 계산.

---

## ⑤ 유지할 상태와 다음 결정 대상

- **유지할 상태:**
  - 이 회신은 **정적 사전 검토(`ACCEPT_IF`)**이며 **실자료 실행 승인이 아닙니다.**
  - **C4-B 미승인**(인계 목록 기록만 허용), **외부 발송 없음**, **COMSOL 보류**(사용자 재개 지시 전까지 유지).
  - 봉인된 구현 코드·시험·`SOURCES_A`(`a2f7169e…`)·`SOURCES_A_FRAME`(`bf873b2d…`)·`reil_c4a_env_gate.py`·이전 증거 및 보존 회신은 그대로 유지합니다.
- **다음 결정 대상:**
  1. 메인 Claude가 Codex·AGY 두 독립 리뷰를 통합 대조표로 정리해 1저자에게 보고.
  2. `EXR-IF1`(및 선택적 `EXR-N1`/`EXR-N2` 보강)을 반영한 `docs/REIL_C4A_EXEC_REQUEST_v2_20261208.md` 작성·정적 검사 확인(모든 `v1 → v2` 6개 경로 동기화 포함).
  3. v2 확인 및 세션 권한 상태 확인(`a0` 전) 뒤 1저자의 **별도 채팅 실행 승인**으로 `r0`부터 착수 여부 결정.
