[AGY 독립 리뷰] REIL-C4ENV-RESEAL-v3 — ACCEPT · 추론 최상(XHigh)

> **독립성 및 실행 경계 선언**
> - 본 검토는 대상 브랜치 `claude/14-gate-code-review-9qkx05`의 지정 커밋 `6b86fd45c92ae70c3b5e19c319864f7fad22797a` (부모 `60d274d3994844196e5640ee560737a9a4ed5630`)만 읽기 전용 `git archive`로 추출한 스냅샷과, 이전 회차 공통 비교 기준(`ca81e0e57320d19d9457bd0fe6c9272fcf4f69ce` 및 10월 실행기 `00_runner.py`)을 대조해 독립적으로 수행했습니다.
> - 로컬 저장소 HEAD는 대상 커밋 이후의 별도 커밋(`b0b4314d…`)으로 이동해 있었으나, `6b86fd45…` 이후 커밋·작업트리, 이번 회차 Codex 판정문, 메인 Claude 통합 초안, 원장 §141은 일절 탐색·열람하지 않았습니다(원장은 지정된 §142·§143만 대조).
> - 제공된 프로그램(실행기·하네스·대조기·자체 시험·변이 증명)의 실행·import, venv·pip·설치·내려받기·emit/check·precheck, COMSOL 계산, 저장소 수정·커밋·브랜치·PR은 모두 **0건**입니다.

---

## ① 판정과 수용 범위

- **판정:** **`ACCEPT`** (실행 승인 요청으로 넘어가도 됨 — **실행 승인 자체는 아님**).
- **수용 범위:** 정적 검토 및 원자료 대조 범위에서 지난 회차(`REIL-C4ENV-RESEAL-v2`) 통합 지적 16건(Codex `ENV18-V2-N1–N3`·`C1`·`C2`, AGY `ENV18-V2-B1–B6`·`N1–N5`)과 자체 검토 정정(`T28`)이 원장 §142의 1저자 결정에 맞게 v3 코드·요청서·근거에 반영되었으며, v2→v3 변경 부위 및 "변이로 끌 수 없어 시험이 없는 자리" 7곳에서 차단 기준 (a)–(d)에 해당하는 결함이 확인되지 않았습니다.
- **수용하지 않는 범위:** 실제 대상 컨테이너(CPython 3.11.18 / Linux 6.18)에서의 실행 결과, 네트워크·디스크·시간 실측, 새 봉인의 채택, C4-A 구현 또는 실자료 실행 권한은 본 판정에 포함되지 않습니다(모두 `NOT_RUN` / `NOT_EVALUATED` 및 `NOT_AUTHORIZED` 유지).

### 질문별 회신 (`Q9`–`Q13`)

| QID | 답 | 핵심 근거 (근거 수준 명시) |
|---|---|---|
| **Q9** | **예 — `ENV18-V2-N2` · `ENV18-V2-B4` 종결 조건 충족.** | `[원자료 대조 · 정적 추론]` `reil_c4_env_reseal_harness.py` v3 (`40936220…`)는 시작 시 `prctl(PR_SET_CHILD_SUBREAPER=36, 1, 0, 0, 0)`을 필수 설정(실패 시 폴더 생성 전 `rc 2` 거부, `finally` 해제), `/proc/<pid>/stat` 마지막 `')'` 기준 파싱(`f[19]` = field 22 `starttime`)과 좀비 경유 DFS(`live_descendants`)로 별도 세션의 단계·손주·고아까지 자손 트리를 추적하며, `os.pidfd_open` → `starttime` 재대조 → `signal.pidfd_send_signal`으로 PID 재사용 오발을 차단한다. `reap_orphans(me, runner.pid)`가 실행기 rc를 보존하고, `sweep()`이 유한 2단계(TERM 10 s → KILL 10 s, 0.05 s 재탐색) 뒤 잔존 자손을 재확인해 `125`(종료 미확인) > `126`(실행기 종료 후 잔존 자손 정리) > `124`(상한 종료·정리 완료) > `runner.returncode` 우선순위를 적용한다. 요청서 §1-9·§2-1·§3 및 하네스 docstring에서 "절대 반환"을 "종료 시도 시작 시각 + 정리 예산 20 s"로 정정했고, Linux(3.4+/5.3+)·하네스 자체 사망 한계도 명시했다. `[요청자 보고]` `T11b`/`T11c`/`RM10`–`RM12` PASS(리뷰어 미재실행). |
| **Q10** | **예 — `ENV18-V2-N1` · `ENV18-V2-B5` 종결.** | `[원자료 대조 · 정적 추론]` `reil_c4_env_reseal_run.py` v3 (`5641fb00…`)는 `checks()`(L414–417)에서 `git diff --cached --name-only -z`로 실행 전 스테이지 1건이라도 있으면 사용자 index를 건드리지 않고 `rc 2` 거부한다. `s10()`은 `git add` 전 `pre_staged` 재확인(L584–587, 있으면 index 불변·커밋 중단), `git add -f -- *paths` 후 `ls-files -s`↔`hash-object --no-filters` 바이트 전수 대조(L591–599) + `staged_all == on_disk` 집합 대조(L600–602), 커밋 후 `diff-tree --no-commit-id --name-only -r -z head_before head_after`로 `changed == files` 대조(L633–637) 및 `after["ok"]`에 `changed_files_match is True` 포함(L661)까지 4중으로 닫았다. `bms-balancing/.gitattributes`(L303–305)가 `reil_c6_rebuild_20261124/**`와 `evidence/reil_c4_env_20261124/**`에 `-text`를 이미 부여해 CRLF `.RECORD`도 필터 불일치가 없다. 요청서 §2-1(L393–396)도 "보호 경로의 작업트리 변경 0 · index 전체 스테이지 0"으로 문구를 정정했다. `[요청자 보고]` `T25`/`T25b`/`T26`/`RM22`/`RM23`/`RM25` PASS. |
| **Q11** | **예 — `ENV18-V2-N3` · `ENV18-V2-B3` 종결.** | `[원자료 대조 · 정적 추론]` `find_approval()`(L335–361)이 `isinstance(blk, dict)`와 `isinstance(blk.get("request"), dict)` 및 `{"path", "sha256"}` 키를 검증해 깨진 구조에서 traceback 없이 통제된 `rc 2` 거부를 반환하며 원문 블록 본문 `raw`를 돌려준다. `checks()`(L378–409)는 도입 커밋 `intro[0]`에서 `find_approval(show(intro[0]:ledger))`의 `raw_at == raw`를 대조해(승인과 무관한 원장 덧붙임은 허용하면서 블록 사후 변조 차단), `git show {rc}:{blk['request']['path']}` 원시 바이트 sha256이 `blk["request"]["sha256"]`와 같음을 대조한다. 덤 방어선 `intro[0] == rc`(L401–402)도 git 구조상 도달 불가임을 문서에 정직하게 밝혔다. `[요청자 보고]` `T16`–`T19`/`T18b`/`RM13`–`RM15b` PASS. |
| **Q12** | **충분하며, v3 변경 부위 및 미시험 7곳에 차단 결함 없음(비차단 P3 메모 3건만 남김).** | `[원자료 대조 · 정적 추론]` `B1`(§6 첫 줄 v3 경로·v3 sha 3개), `B2`(S10 `dirty_end` 복원·보호 목록에 v1/v2 요청서·v2 근거 tree `6b29febe…`·guarded에 v3 근거 폴더 추가), `B6`(`ok_so_far`에 `not run.stopped` 추가·`11_after_commit.json`의 `stopped`/`followups` 무조건 갱신), `C1`·`N1`(`Run.left()` 단일 산식·남은 상한 §1-9 명시·S10 마지막 `du()`→`end_rel`/`within` 순서 + `snapshot_note`), `C2`(커밋 실패/미생성 시 `RuntimeError`→첫 원인 `STOP.json`), `N2`(`PY_NAMES` 4개 제거), `N3`(`secret_scan`에 `PIP_CERT`·프록시 6개 값 `len>=8` 추가, 정상 산출물 충돌 0 확인), `N4`(`check.py:320` `.so` in `p.suffixes` + `R24`/`M18`), `N5`(§6 하네스 출력 합산·`check.py:3` docstring v3·`s0` JSON/UTF-8 예외 처리·`dump` `x` 모드), 자체 검토 `T28`(`_kill_group` 끝 `p.wait(timeout=5.0)` 유한화 및 `kill_unconfirmed` 기록 → S10 기록 후 하네스 정리) 모두 코드·요청서·diff 대조에서 일치한다. 변이로 끌 수 없는 7곳 정적 점검 결과 논리 오류·결정적 오중단 없음. 새 비차단 P3 3건(`ENV18-V3-N1`–`N3`)은 ③절에 분리 기재. |
| **Q13** | **차단·사전 문서 정정 조건 0건이므로 `ACCEPT_IF`가 아닌 **`ACCEPT`**로 답함.** | `[정적 추론]` 남는 지적 `ENV18-V3-N1`–`N3`는 모두 P3 미세 문구·방어 보강 메모이며, 실행 승인 요청 전 문서 정정 1회를 강제해야 할 오해·모순·실행 위험이 없다. 따라서 고정된 v3 코드·요청서 바이트를 다시 바꾸지 않고 `ACCEPT`로 종결 가능(향후 세대 갱신 시 참고 반영 권장). |

---

## ② 차단 지적과 최소 정정

- **차단 지적: 0건.**

### 이전 회차(`REIL-C4ENV-RESEAL-v2`) 차단 지적 종결 대조표

| 기존 ID | 요지 | v3 정정 위치 | 종결 판정 | 근거 수준 |
|---|---|---|---|---|
| **ENV18-V2-N1 · ENV18-V2-B5** | index 오염(사전/실행 중 스테이지 섞임) · §2-1 문구 과광 | `run.py:414–417, 584–603, 633–637, 661`, 요청서 §2-1 L393–396 | **종결 (CLOSED)** | 원자료 대조 · 정적 추론 · 요청자 보고(`T25/T25b/T26/RM22/23/25`) |
| **ENV18-V2-N2 · ENV18-V2-B4** | 하네스 별도 세션 자손 미종료 · unbounded wait · "절대 반환" | `harness.py:60–236`, 요청서 §1-9·§2-1·§3 | **종결 (CLOSED)** | 원자료 대조 · 정적 추론 · 요청자 보고(`T11b/T11c/RM10–12`) |
| **ENV18-V2-N3 · ENV18-V2-B3** | 승인 블록 사후 동시 변경 · 요청 커밋 미결속 · `request` 비객체 예외 | `run.py:335–361, 378–409`, 요청서 §2-1 L384–387 | **종결 (CLOSED)** | 원자료 대조 · 정적 추론 · 요청자 보고(`T16–T19/T18b/RM13–15b`) |
| **ENV18-V2-B1** | §6 채택 문안 첫 줄 v1 경로 잔존 | 요청서 §6 L540, L544 (v3 경로·v3 sha 셋) | **종결 (CLOSED)** | 원자료 대조 |
| **ENV18-V2-B2** | S10 보호 경로 작업트리 재대조 누락 · 보호 목록 누락 | `run.py:77–103, 561–562`, 요청서 §1-1 L106–124 | **종결 (CLOSED)** | 원자료 대조 · 정적 추론 · 요청자 보고(`T20/T27/RM16/26`) |
| **ENV18-V2-B6** | S10-pre-commit 정지 시 커밋 제목·`11_after_commit.json` 불일치 | `run.py:604, 648`, 요청서 §1-9 L316, L329 | **종결 (CLOSED)** | 원자료 대조 · 정적 추론 · 요청자 보고(`T21/RM17/18`) |

*(이전 회차 비차단 `ENV18-V2-C1`·`C2`·`N1`–`N5` 및 자체 검토 `T28` 또한 모두 코드·문서 대조로 종결 확인; 상세 표는 `evidence/V3_STATIC_AUDIT.md` 참조.)*

---

## ③ 비차단 지적

실행 전 필수 정정이나 재시험이 필요 없는 P3 비차단 관찰 3건만 기록합니다.

### `ENV18-V3-N1` — 코드 주석/docstring 잔여 v2 표현 및 `x` 모드 문구 범위 미세 차이
- **관련 요청서 항목·질문 ID:** 요청서 §1-9 (L341), §2-1 (L407), Q12
- **위치:** `bms-balancing/scripts/reil_c4_env_reseal_run.py` L117 (`요청서 v2 §2-2 표 그대로`), L210 (`절대 반환은 하네스`), L493–506·L568 (`.write_text` / `shutil.copyfile`), 요청서 v3 L341 (`기록 파일은 모두 x 모드로 쓴다`)
- **발생 조건:** 정적 코드·문서 읽기 시에만 드러남(런타임 동작 영향 없음).
- **근거 수준:** 원자료 대조 · 정적 추론
- **차단 여부:** 비차단 (P3)
- **영향:** `run.E.mkdir()`(L492)와 `plan["R"].mkdir()`(L490)가 `exist_ok=False`로 원자적 디렉터리 생성을 선행하므로 `00_porcelain_start.txt`·`00_runner_vs_oct.diff`·`00_approval.json`·`10_porcelain_end.txt`의 `.write_text()`와 `00_runner.py`·`00_harness.py`의 `copyfile`에 덮어쓰기 위험은 없다(핵심 JSON `dump()`와 `stdout`/`stderr` 로그는 모두 `"x"`/`"xb"` 모드). 또한 §2-1 L407은 v3 변경이 `dump`임을 정확히 한정하고 있다.
- **최소 정정:** 현재 v3에서는 코드·요청서 수정 불필요. 향후 세대 스크립트/요청서 개정 시 주석·docstring 정리 및 `.write_text`→`open(..., "x")` 또는 문구("`mkdir` 신설 폴더 + `dump`/`xb`는 `x` 모드") 일치화.
- **종결 조건:** 이번 세대에서는 현 상태 기록으로 수용(별도 선행 수정 불요).

### `ENV18-V3-N2` — S10 조기 예외 시 `11_after_commit.json`의 `protected_changed` 키 생략 및 `git diff --cached` rc 미검사
- **관련 요청서 항목·질문 ID:** 요청서 §1-9 (S10), Q10, Q12
- **위치:** `bms-balancing/scripts/reil_c4_env_reseal_run.py` L630 (`after["protected_changed"] = problems`), L414·L584 (`run.git("diff", "--cached", ...)`)
- **발생 조건:** (1) S10에서 보호 경로 끝 대조(L558–562) 직후 커밋 전 단계(L576–619: 비밀값 적발, 잔여 5 s 미만, `pre_staged` 적발, `git add` 실패 등)에서 예외가 발생하면 L630에 도달하지 못해 `11_after_commit.json`에 `protected_changed` 키가 빠짐. (2) `.git/index` 손상 등으로 `git diff --cached`가 비정상 `rc ≠ 0`과 빈 stdout을 반환하는 극단 상황.
- **근거 수준:** 정적 추론 (정적 반례 — 미실행)
- **차단 여부:** 비차단 (P3)
- **영향:** (1) 보호 경로 변경 내역은 이미 커밋 전 `10_end.json`에 보존되고 `after["ok"]`도 예외·미커밋으로 확정 `False`이므로 잘못된 채택이나 기록 유실이 없다. (2) 정상 저장소에서는 발생하지 않으며, `.git/index` 손상 시에도 후속 `git add` (`rc != 0`) 및 `staged_all != on_disk` / `diff-tree` 대조가 비어 있는 출력에 대해 fail-closed로 거부한다.
- **최소 정정:** 현 세대 수정 불필요. 향후 세대 개정 시 `after["protected_changed"] = problems`를 L562 직후로 전진 배치하고 `diff --cached` `returncode != 0` 명시 검사 추가.
- **종결 조건:** 이번 세대에서는 현 상태 기록으로 수용(별도 선행 수정 불요).

### `ENV18-V3-N3` — 하네스 `sweep()`의 `sent` 집합 키(`pid` 단독) 및 `ctypes` `prctl` 시그니처 미선언
- **관련 요청서 항목·질문 ID:** 요청서 §2-1 (하네스), Q9
- **위치:** `bms-balancing/scripts/reil_c4_env_reseal_harness.py` L62–63 (`libc.prctl`), L136·L143 (`sent` 집합)
- **발생 조건:** (1) 단일 10 s 패스(TERM 또는 KILL) 안에서 한 자손 PID가 종료·수거된 뒤 극단적으로 짧은 시간 내 동일 번호 PID가 새 자손으로 재할당되는 이론적 경우. (2) 비-x86_64/비-LP64 이식 시 variadic `prctl` 인자 폭 차이 가능성.
- **근거 수준:** 정적 추론 (정적 관찰 — 미실행)
- **차단 여부:** 비차단 (P3)
- **영향:** (1) TERM과 KILL 패스 사이에 `sent`가 초기화되고 `signal_exact`가 `starttime`을 재대조하며, 설령 같은 패스 내 재할당 자손이 생겨도 KILL 패스나 최종 `remaining` 확인(`rc 125`)이 잡는다. (2) 대상 환경은 Linux x86_64(커널 6.18)로 고정이며 `36, 1/0, 0, 0, 0` 작은 양정수는 SysV x86_64 ABI에서 64비트 레지스터로 영확장된다(요청자 보고 `RM11`/`T11c`/`T28` 결과와 정합).
- **최소 정정:** 현 세대 수정 불필요. 향후 개정 시 `sent`를 `(p, e["start"])` 튜플로 키잉하고 `prctl.argtypes`/`restype` 명시.
- **종결 조건:** 이번 세대에서는 현 상태 기록으로 수용(별도 선행 수정 불요).

---

## ④ 실제 수행한 검증과 미확인 범위

### 실제 수행한 검증 (`원자료 대조` · `정적 추론`)
1. **대상 커밋 및 파일 식별 고정 확인 (`원자료 대조`):**
   - 대상 커밋 `6b86fd45c92ae70c3b5e19c319864f7fad22797a` (부모 `60d274d3994844196e5640ee560737a9a4ed5630`)에서 `git archive`로 추출한 바이트 대조 결과 100% 일치:
     - `docs/REIL_C4_ENV_RESEAL_REQUEST_v3_20261130.md`: `108,814 B`, `d5e2c18b5c04f7a415c9469f660097d9c39d25179b1c2dc26fe821480dc2de7e`
     - `scripts/reil_c4_env_reseal_run.py`: `48,398 B`, `5641fb00249256a7391a85f0c34d0c3d4b9930835fe1c85e2888b52871c5aa08`
     - `scripts/reil_c4_env_reseal_harness.py`: `10,391 B`, `4093622047c85b9480bf0c7a2852c1408397a383d94eaf531ebd8e4a75ac2efb`
     - `scripts/reil_c4_env_reseal_check.py`: `35,438 B`, `b7458055261fe0f67df9a95957dc30c85264abe73465f7bb027f57e59735e787`
     - `evidence/reil_c4_env_reseal_v3_selftest_20261130/`: git tree `dfa1a21a6b1d7541fd850e9c12cac6790ce2d064` (63파일, `655,368 B`)
     - `docs/REIL_C4_ENV_RESEAL_REQUEST_v2_20261124.md`: `75,941 B`, `a0b539a88a52173c8f80782f33c353b3e40818e2683420665987832ed753caf0` (불변 확인)
     - `docs/REIL_PREREQUISITES_STATUS_20261004.md`: `555,788 B`, `4e51e2a6e2c1c90886eed8dc6ec571654627124055662602843a32ccbe623d70` (`c4env-reseal-approval` 0회 확인; §142·§143만 열람)
   - §1-1 보호 tree 14건 + 보호 파일 7건 모두 `6b86fd45…`의 git tree/blob 해시 및 `run.py` `production_plan()` 상수와 100% 일치 확인. `bms-balancing/.gitattributes`에 `reil_c6_rebuild_20261124/**`, `evidence/reil_c4_env_20261124/**`, `evidence/reil_c4_env_20261124_after/**`, `evidence/reil_c4_env_reseal_v3_selftest_20261130/**` `-text` 규칙 존재 확인.
2. **제출 diff 6건 바이트 전수 재현 대조 (`원자료 대조`):**
   - `runner_vs_v2.diff` (`30,570 B`), `harness_vs_v2.diff` (`13,090 B`), `checker_vs_v2.diff` (`2,273 B`), `runner_vs_oct.diff` (`69,657 B`), `run1_runner_vs_v2.diff` (`28,392 B`), `run1_runner_vs_oct.diff` (`68,724 B`) 6건 모두 stdlib `difflib.unified_diff`로 재계산한 결과 100% 바이트 일치.
3. **코드·요청서 전수 정독 및 미시험 7곳 정적 감사 (`정적 추론`):**
   - 요청서 v3 전 707행, v2→v3 요청서 diff 전 438행, `reil_c4_env_reseal_run.py` 전 706행, `reil_c4_env_reseal_harness.py` 전 209행, `checker_vs_v2.diff` 전 27행, `selftest_runner.py` 전 584행, `mutation_proof_runner.py` 전 185행, `mutation_proof.py` 전 95행, `selftest.py` `R24` 영역 정독.
   - 변이로 끌 수 없는 7곳(블록 커밋 ≠ 요청 커밋, add 뒤 `staged_all == on_disk`, `ok`의 `changed_files_match is True`, `pidfd` 시작 시각 재대조, precheck 단계 배정, 호출별 timeout 전수, S10 `du()` 순서)과 `secret_scan` 정상 산출물 충돌 여부를 정적 검증.
4. **제출 시험·변이 근거 무결성 대조 (`원자료 대조` / 시험 PASS 자체는 `요청자 보고`):**
   - `v3_selftest` 내 18개 `*.meta.txt`에 기재된 모든 SHA-256이 알려진 v2/v3/dev1/run1 파일과 일치(미확인 SHA 0건).
   - 제출 로그 집계 일치 확인: `red_checker` 62/63 (`R24`만 FAIL), `red_runner`·`red_runner_b` 21/34 (13 FAIL), `red_t28` 37/38 (`T28`만 FAIL), `selftest` 63/63, `mutation_proof` 19/19, `selftest_runner` 38/38, `mutation_proof_runner` 31/31 (`RMv2` 포함), `run1_selftest_runner` 37/37, `dev1_mutation_proof_runner` 30/30, `dev1_rm11_isolated` 36/37 (`T11c`만 FAIL). *(단, 이는 제출 로그의 내부 정합성 대조이며 리뷰어 재실행 PASS가 아님.)*

### 미확인·미실행 범위 (`NOT_RUN` / `NOT_EVALUATED`)
- `NOT_RUN`: 제공된 대조기·실행기·하네스·자체 시험·변이 증명 스크립트의 리뷰어 재실행 및 import(요청서·운영 규칙상 금지).
- `NOT_RUN`: 대상 Linux 컨테이너(커널 6.18 / CPython 3.11.18)에서의 실제 `precheck`, `run`(S0–S10), `prctl`/`pidfd_open`/`pidfd_send_signal` 실동작, venv 생성, PyPI 내려받기(S2·S3), wheel/RECORD 대조, `emit`/`check`(합성 COBYQA 2회·Sobol 2벌) 실행.
- `NOT_EVALUATED`: 실제 실행 시 wall time(1,800 s 한도 및 단계 배정 내 완료 여부), 실제 디스크 사용량(2,000,000,000 B 한도), 네트워크 프록시·TLS 실제 연결 경로 및 `PIP_CERT`·프록시 실값의 출력 비노출 여부, `RECORD` 밖 실행 관련 파일(`adoption_hold`) 실제 발생 여부.
- `NOT_EVALUATED`: `ensurepip` 수정 `pip-24.0-py3-none-any.whl`의 변조 주체·출처(이미 1저자 잔여 위험 수용 대상, 원장 §138).
- `NOT_EVALUATED`: C4-E 결과의 3.11.18 세대 이월 여부, C4-A 구현·실자료 실행, COMSOL 계산.

---

## ⑤ 유지할 상태와 다음 결정 대상

- **유지할 상태:**
  - `NOT_AUTHORIZED`: 설치·venv·pip·`precheck`·재봉인 `run`·C4-A 구현·실자료 실행 모두 미승인 유지(본 `ACCEPT`는 정적 검토 수용이며 실행 승인이 아님).
  - `NOT_ADOPTED`: 새 세대 봉인 미생성·미채택 유지(실행 후 결과 검토 수용 전 자동 채택 불가).
  - `OPEN / 유지`: `ENV-P2-01` = **OPEN** 유지(실제 실행 결과 및 커밋 밖 `11_after_commit.json`·하네스 `outer_return.json` 검토 전까지 미종결); `ENV-P2-03`·`ENV-P2-04` 유지; `ensurepip` pip wheel 출처 미확인 잔여 위험 수용 상태(§138) 유지.
  - `미채택 / 보류`: `U2` · `U4` · `U5` 미채택 유지; COMSOL은 사용자가 사용 가능함을 알리고 재개를 지시할 때까지 보류 유지.
- **다음 결정 대상 (메인 Claude 통합 및 1저자 처분):**
  1. 메인 Claude가 본 AGY 독립 판정(`ACCEPT`)과 Codex 독립 판정을 대조표(`일치 · 엇갈림 · 처분`)로 통합하여 1저자에게 보고.
  2. 두 창 통합 결과 차단 결함이 없으면, 1저자가 요청서 v3 §6 문안으로 실행 승인 여부를 결정하고 원장에 `c4env-reseal-approval` 블록 1건(`request_commit` = 요청서 v3 커밋, v3 요청서·실행기·하네스·대조기 sha256)을 별도 커밋으로 고정.
  3. 승인 블록 커밋 후 하네스로 `precheck` 1회 → 문제 0 확인 시 `run` 1회 진행, 그 산출물(`11_after_commit.json`·하네스 출력 포함)을 별도 결과 검토에 회부.
