# REIL-C4ENV-RESEAL-v3 정적 감사 요약 (`6b86fd45c92ae70c3b5e19c319864f7fad22797a`)

## 1. 이전 회차 통합 지적 및 자체 검토 정정 전수 대조

| ID | 분류 | v3 구현·문서 반영 위치 | 정적 판정 | 제출 시험·변이 대조 (`요청자 보고`, 미재실행) |
|---|---|---|---|---|
| `ENV18-V2-N1` · `ENV18-V2-B5` | 차단 | `run.py:414–417, 584–603, 633–637, 661`, 요청서 §2-1 L393–396 | CLOSED | `T25`, `T25b`, `T26`, `RM22`, `RM23`, `RM25` |
| `ENV18-V2-N2` · `ENV18-V2-B4` | 차단 | `harness.py:60–236`, 요청서 §1-9·§2-1·§3 | CLOSED | `T11`, `T11b`, `T11c`, `RM10`, `RM11`, `RM12` |
| `ENV18-V2-N3` · `ENV18-V2-B3` | 차단 | `run.py:335–361, 378–409`, 요청서 §2-1 L384–387 | CLOSED | `T16`, `T17`, `T18`, `T18b`, `T19`, `RM13`, `RM14`, `RM15`, `RM15b` |
| `ENV18-V2-B1` | 차단 | 요청서 §6 L540 (v3 경로), L544 (v3 sha 3개) | CLOSED | 원자료 대조 |
| `ENV18-V2-B2` | 차단 | `run.py:77–103, 561–562`, 요청서 §1-1 L106–124 | CLOSED | `T20`, `T27`, `RM16`, `RM26` |
| `ENV18-V2-B6` | 차단 | `run.py:604, 648`, 요청서 §1-9 L316, L329 | CLOSED | `T21`, `RM17`, `RM18` |
| `ENV18-V2-C1` · `ENV18-V2-N1` | 비차단 | `run.py:191–207, 302, 380, 407, 433, 436, 588, 627, 649–658, 677`, 요청서 §1-9 L299–303, L328 | CLOSED | 정적 대조(7개 미시험 항목 포함) |
| `ENV18-V2-C2` | 비차단 | `run.py:631–632`, 요청서 §1-9 L314, L340 | CLOSED | `T9b`, `RM19` |
| `ENV18-V2-N2` | 비차단 | `run.py:44, 222–226`, 요청서 §1-5 L191–192 | CLOSED | `T1f`, `RM20` |
| `ENV18-V2-N3` | 비차단 | `run.py:45, 532`, 요청서 §1-5 L209–210 | CLOSED | `T23`, `RM21` + 정상 리터럴 비충돌 정적 확인 |
| `ENV18-V2-N4` | 비차단 | `check.py:320`, 요청서 §1-8 L266 | CLOSED | `R24`, `M18` |
| `ENV18-V2-N5` | 비차단 | 요청서 §6 L548, `check.py:3`, `run.py:165–167, 477–485` | CLOSED | `T24`, `RM24` |
| 자체 검토 (`T28`) | 개선 | `run.py:248–256, 290–295`, 요청서 §1-9 L289–290, §3 #15 | CLOSED | `red_t28` 37/38 → `T28`, `RM27` |

## 2. "변이로 끌 수 없어 시험이 없는 자리" 7곳 정적 감사

1. **블록 커밋 ≠ 요청 커밋 (`run.py:401–402`)**: `intro[0] == rc` 비교. git 커밋 해시의 단방향성상 도달 불가(요청서 §2-1·§9-v3 명시), 정상 실행 오거부 없음.
2. **add 뒤 스테이지 집합 대조 (`run.py:600–602`)**: `staged_all = sorted(... git diff --cached --name-only -z)` vs `on_disk`. `N`/`E`는 S0에서 부재 검증된 신규 경로이며 `.gitattributes` `-text` 규칙 존재. add 전 검사(L584)와 add 사이 TOCTOU 경쟁을 차단하는 방어선.
3. **`ok` 판정의 `changed_files_match` 항 (`run.py:661`)**: `after["commit"].get("changed_files_match") is True`. 정상 경로에서 bool `True`, 조기 중지 시 `None is True`→`False`, 불일치 시 `False is True`→`False`로 fail-closed.
4. **`pidfd` 시작 시각 재대조 (`harness.py:99–114`)**: `os.pidfd_open(pid)`로 커널 `struct pid` 고정 → `/proc/{pid}/stat` 마지막 `')'` 뒤 `f[19]`(field 22 `starttime`) 재대조 → `signal.pidfd_send_signal(fd, sig)` → `finally: os.close(fd)`. Linux PID 재사용 오발 방지 표준 패턴이며 fd 누수 없음.
5. **precheck 단계 배정 (`run.py:677`)**: `run.group = ("precheck", plan["precheck_s"], run.t0)`로 `checks()` 내 모든 `run.left()` 호출이 `min(60 s 잔여, 1800 s 잔여)` 하한 `1.0 s`를 공유.
6. **호출별 timeout (`run.py` 전수)**: `git` 기본 `self.left()`, `du` `max(1.0, min(60.0, self.left()))`, `dpkg-query` `min(10.0, run.left())`, `dpkg -V` `min(30.0, run.left())`, `git add` `max(5.0, min(group_left, total_left))` (`<5.0` 선차단), `git commit` `tmo` (`<5.0` 선차단), `head_after` `max(2.0, min(30.0, run.left()))`, `_kill_group` `5+5+5 s`. 모든 subprocess/wait 유한, 잔여 상한 전부 §1-9 L299–303에 일치 명시.
7. **S10 `du` 순서 (`run.py:649–658`)**: `run.du()`를 먼저 수행(예외 시 `after["disk"]["within"]=None` fail-closed)한 뒤 `end_rel = run.rel()` 및 `s10`/`total` `within` 판정, `snapshot_note`에 기록 쓰기·반환 제외 명시.

## 3. 제출 근거 무결성 대조 요약 (`v3_selftest` 63파일 · `655,368 B`)

- 18개 `*.meta.txt` 내 기재 SHA-256 전수 대조: 미확인 SHA **0건**.
- 6개 `.diff` 파일(`runner_vs_v2`, `harness_vs_v2`, `checker_vs_v2`, `runner_vs_oct`, `run1_runner_vs_v2`, `run1_runner_vs_oct`): `difflib.unified_diff` 재계산 **100% 바이트 일치**.
- 로그 집계 대조(`요청자 보고`, 리뷰어 미재실행):
  - RED: `red_checker` 62/63 (`R24` FAIL), `red_runner`·`red_runner_b` 21/34 (13 FAIL), `red_t28` 37/38 (`T28` FAIL)
  - GREEN: `selftest` 63/63, `mutation_proof` 19/19, `selftest_runner` 38/38, `mutation_proof_runner` 31/31 (`RMv2` 포함)
  - 보존 기록: `run1_selftest_runner` 37/37, `run1_mutation_proof_runner_aborted` (3줄 중단 원문), `dev1_mutation_proof_runner` 30/30, `dev1_rm11_isolated` 36/37 (`T11c` FAIL)
