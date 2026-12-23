[AGY 독립 리뷰] REIL-C4ENV-REBUILD-RESULT — ACCEPT_IF · 추론 최상(XHigh)

## 1. 판정 및 요약

- **요청 ID:** `REIL-C4ENV-REBUILD-RESULT`
- **판정:** **`ACCEPT_IF`** (차단 `CI-B` **0 건** · 재결속 전 조건 `CI-IF` **2 건** · 비차단 `CI-N` **2 건**)
- **핵심 결론:**
  - 재구축 실행(precheck 1 회 · run 1 회 · 재시도 0 · 2026-12-23)은 승인 문안(요청서 v5 + 정정 기록 §1)의 범위·한도·절차 안에서 정상 종료되었고, 결과 보고서(`docs/REIL_C4_ENV_REBUILD_RESULT_20261223.md` · `ee049a49…`)의 모든 표·수치는 정본 원시 기록(`E2` · `E2_after` · `NE` · `NS` · `OE` · git 객체)과 정확히 일치한다(검토자 독립 검증 51 / 51 통과 + 보존 RECORD 34 파일 원문 직접 파싱 13,398 행 일치).
  - 같아야 하는 14 행(요청서 v1 §4-1 의 (가)-0)이 모두 일치하고 설명되지 않은 차이가 0 이므로, 보고서 §2 끝과 발송문의 한계(전체 환경의 모든 바이트 동일 주장 아님)를 붙인 상태에서 **재구축 환경을 11 월 봉인 환경의 복원으로 수용할 수 있다.**
  - 다만 보고서 §8 의 재결속 제안 문안에는 (1) 같은 경로 문자열(`SP₀`)을 재사용할 때 11 월 환경과 이번 재구축 환경을 가르는 식별·출처·비부활 경계(`CI-IF1`)와 (2) `docs/REIL_C4A_V4_ENV_BINDING_CORRECTION_20261201.md` (`RES-IF1`) 의 게이트 실패 시 무효화·재설치 금지·원문 보존·`-B`/`PYTHONDONTWRITEBYTECODE=1` 위생 및 고정 게이트(`ad0e38d5…`) 유지 규약(`CI-IF2`)이 빠져 있어, **재결속을 원장에 적기 전 문서 정정 1 회(또는 재결속 원장 § 본문 반영)로 두 조건을 닫으면 수용**한다. 재실행·코드 수정은 불필요하다.
- **비승인 경계:** 이 리뷰는 정적 결과 검토이며, 재실행 · 재봉인 · 옵션 변경 · 재결속 · 자료 복원 · 2b · C4-A · C4-B · `util_LFP.py` 읽기 · COMSOL 의 승인이 아니다. COMSOL 은 사용자가 사용 가능하다고 알릴 때까지 보류이다.

---

## 2. 검토 범위 · 대상 식별 · 독립성

- **대상 브랜치 / 커밋:** `claude/14-gate-code-review-9qkx05` · `a2acdba5f128d922ad7031bdced1eeeec151c316`
- **커밋 사슬 확인 (원래 부모 기준 · 대체 ref / 접붙임 미사용):**
  - 요청 커밋 `8857ebcd3d95fc2704289655ab297c3bee977d5d` → 발송/반입/효력 `71f05f8f` · `da0b3554` · `594d5f94` → **승인 커밋 `1b9d75b420c923a01559f36da5caa3ef4eeb7928`** (원장 한 파일만 · 덧붙임 23 줄 · 삭제 0 줄 · `c4env-rebuild-approval` 울타리 0 → 1 · `git log -S` 도입 커밋 1 건) → **실행기 결과 커밋 `1f8921ff58a78c23675d80686fa9bcf582996ae7`** (부모 = 승인 커밋 · 바뀐 파일 정확히 93 개 = `E2` 뿐 · `gpgsig` 헤더 존재) → **커밋 뒤 관측 `2b6cd0e0de97acd82bcdbcf0b9cde8b7364ed514`** (`E2_after` 30 파일) → **대상 커밋 `a2acdba5f128d922ad7031bdced1eeeec151c316`** (보고서 `ee049a49…` · 원장 §204 · `E2_after` 2 파일 추가 + `README.txt` 갱신 · `.gitattributes` 보존 규칙 추가).
- **핵심 파일 SHA-256 검증:**
  - 결과 보고서 `docs/REIL_C4_ENV_REBUILD_RESULT_20261223.md`: `23,471 B` · `ee049a4985a7bd1b970a352d1f99cb0777c65e7dd2505fb99e2775af86012d14`
  - 요청서 v5 `docs/REIL_C4_ENV_REBUILD_REQUEST_v5_20261222.md`: `19cc0b8ae670aa477fbc1e0c92c666bc17873e819a9176816159c428a4433224` (요청 커밋 = 승인 커밋 = 대상 커밋)
  - 정정 기록 `docs/REIL_C4_ENV_REBUILD_REQUEST_v5_CORRECTION_20261223.md`: `8c38ffc11276e86241877a57ea9d2f9b6ba3830c5229413cabb607ffcdeac70c` (승인 커밋 = 대상 커밋)
  - 실행기 `scripts/reil_c4_env_rebuild_run.py` = `E2/00_runner.py` = 승인 블록 = 하네스 precheck/run 기록: `d3366812723a2d86cda4b3ee9cd6c11ad515fa51b2accccdcab23ae5cf65825a`
  - 하네스 `scripts/reil_c4_env_rebuild_harness.py` = `E2/00_harness.py` = 승인 블록 = 하네스 precheck/run 기록: `6e811441b6b5ef1bc3426c62887228d863b08b314d585854bd4b7da660a063ae`
  - 고정 도구 넷: 대조기 v3 `b7458055…` · 프로필 스크립트 `408afc4b…` · 환경 게이트 `ad0e38d5…` · `env_profile.py` `83b0d836…` (모두 승인 블록 및 도구 출력과 일치)
  - 기준선: 요청서 v1 `eff01804…` · 환경 결속 정정 기록 `ecd18aed…` · 옵션 요청서 v2 `4c87812c…` · 옛 봉인 `NS` MANIFEST `44e7900e…` (tree `26ddf79ad449…`)
- **독립성 및 금지 사항 준수:**
  - 대상 커밋 `a2acdba5…` 가 1저자 로컬 저장소에 이미 존재함을 읽기 전용 `git` 조회로 확인한 뒤, 작업트리 변경(`checkout` · `pull` · `fetch`) 없이 `git archive` 로 검토 대상 경로만 별도 임시 폴더에 풀어 정적 분석했으며, 리뷰 패키지 생성 직후 임시 폴더를 즉시 삭제했다.
  - 저장소 내 모든 스크립트(실행기 · 하네스 · 대조기 · 게이트 · 프로필 스크립트 · `E2_after/main_session/*.py` 포함)의 실행 · `import` 는 **0 회**이며, 직접 작성한 표준 라이브러리 전용 읽기 스크립트로만 해시 · 바이트 · CSV · git 객체 대조를 수행했다.
  - 네트워크 · `git fetch` · 패키지 설치 · venv · pip · 실자료(`LFP_Data.xlsx` · `util_LFP.py` 및 사본) 개봉 · COMSOL 계산은 모두 **0 회**다.
  - 대상 커밋 `a2acdba5…` 이후의 커밋이나 타 검토 창(Codex 등)의 이번 회차(`REIL-C4ENV-REBUILD-RESULT`) 검토 결과는 일절 열람하지 않았다.

---

## 3. 질문 R1–R6 답변 (보고서 §11)

| # | 질문 | 답 | 근거 |
|---|---|---|---|
| **R1** | §0–§7 의 표와 수가 기록(`E2` · `E2_after` · `NE` · `NS`)과 맞는가 | **맞음** (경미한 출처·편집 표기 3건은 `CI-N2` 비차단) | 독립 검증 51 / 51 통과: 17 행 차이표 · 34 RECORD 직접 CSV 파싱(7,657 해시 + 5,707 `.pyc` + 34 자기 RECORD = 13,398) · Sobol 6 배열 `.npy` 헤더 제거 후 raw float64 LE sha256 재계산 · 봉인 11 파일 크기/sha · 게이트 8 / 8 (`334,320,440 B`) · 단계 17 개 시각 및 디스크 표본 8 개 · porcelain 0 / 63 줄 · 비밀값 스캔 0 건 모두 일치. 단, 행 16 / §10 의 CPU `× 4` 하드코딩 등 사소한 표기 보완점은 `CI-N2` 참조. |
| **R2** | 같아야 하는 14 행이 모두 같고 설명 안 된 차이가 0 이라는 결론이 맞는가 — 재구축 환경을 11 월 봉인 환경의 복원으로 수용해도 되는가 | **조건부 수용 가능 (`ACCEPT_IF`)** | 행 1–14(요청서 v1 §4-1 `(가)-0`) 전수 일치 및 설명 안 된 차이 0 확인됨. 보고서 §2 끝과 발송문의 비동일 경계(`.pyc` 내용 · `pyvenv.cfg` 등 RECORD 밖 뼈대 · `ensurepip` pip wheel 원출처 미확인 · CPU 영향은 합성 결과 동일 범위로 한정)를 유지하고, 재결속 전 `CI-IF1` · `CI-IF2` 를 반영하면 11 월 봉인 환경의 복원으로 수용 가능하다. |
| **R3** | 실행이 승인 범위를 지켰는가 | **지켰음** (정적 기록으로 검증 가능한 범위 전부 일치) | precheck 1 회(`0.729 s` · rc 0) · run 1 회(`37.099 s` · 하네스/실행기 rc 0 · 재시도 0) · 네트워크는 S2/S3 PyPI 만(`--index-url https://pypi.org/simple`, `PIP_CONFIG_FILE=/dev/null`, `Downloading` 56 / 8 줄 URL 0) · 설치 S5/S6 `--no-index` · emit 1 회(저장소 밖 `R/probe_emit`) · check 1 회(옛 봉인 읽기만) · 새 봉인 0 · 옵션 변경 0(`initial_tr_radius` 1.0 · 구현 파일 4) · 한도 내(`37.008 s / 1,800 s`, S10 `0.596 s / 90 s`, 디스크 `559,654,053 B / 2,000,000,000 B`) · 결과 커밋 `1f8921ff` 변경 파일 = `E2` 93 개뿐 · 보호 tree 19 / 보호 파일 18 불변. |
| **R4** | §8 의 재결속 문장 · check 1 회 인정 · 정정 기록을 그대로 두는 것이 맞는가 (요청서 v1 Q7) | **방향은 맞으나 보완 조건 필요 (`CI-IF1` · `CI-IF2`)** | `20261201` 정정 기록을 고치지 않고 별도 승인된 2a 재구축으로 구분하는 원칙과 S8 `check` 1 회를 3 단계 전까지 인정하는 방향(D6 · Q7)은 앞선 규칙과 부딪히지 않는다. 다만 §8 항 1 의 재결속 문장에 같은 경로 문자열(`SP₀`) 재사용 시 필수인 이번 재구축 출처(`E2` · `1f8921ff` · `t0` · §204) · `SP₀` 전체 문자열 및 "다시 만든 경로 문자열" 표기(`v1 §3-2`) · 봉인/인터프리터 고정 sha · 11 월 C4-A v4 결속 비부활 경계를 넣어야 한다(`CI-IF1`). 또한 항 2 의 "같은 코드" 범위를 명확히 해야 한다(`CI-IF2`). |
| **R5** | "2b 의 각 실행 직전 게이트 rc 0" 과 "컨테이너가 바뀌면 무효 · 새 승인" 이면 결속의 유효 조건으로 충분한가 | **보완 필요 (`CI-IF2`)** | 두 문장만으로는 `20261201` (`RES-IF1`) 의 핵심 안전장치가 일부 누락된다. (1) 컨테이너 유지 중 게이트 불일치(드리프트) 시에도 **결속과 S8 check 1 회 인정이 함께 무효 + 새 C4-ENV 승인 필요 + 통과용 재설치·수정·경로 변경 금지** 명시, (2) 3 단계 전까지 **고정 게이트(`ad0e38d5…`, `/usr/bin/python3.11 -I -B`, 읽기 전용) 원문 출력 보존 및 선행 변조 금지** 명시, (3) 2b 의 venv/`pytest_t` 실행마다 **`-B` 또는 `PYTHONDONTWRITEBYTECODE=1` 강제**(`20261201:57`, 미적용 시 다음 게이트 `unlisted` 실패 유발)를 재결속 조건에 포함해야 충분하다. |
| **R6** | 남는 지적이 문구뿐이면 조건부 수용(`ACCEPT_IF`)으로 답해 줄 수 있는가 | **예 (`ACCEPT_IF`)** | 실행 결과와 원시 기록 자체에는 차단 결함이 없고 남는 조건은 재결속 문안·유효 조건 명세(`CI-IF1` · `CI-IF2`)이므로, 재결속 전 문서 정정 1 회(또는 재결속 원장 § 에 직접 반영)로 조건을 닫는 **`ACCEPT_IF`** 로 판정한다. 재실행이나 코드 변경은 요구하지 않는다. |

---

## 4. 주장 J1–J4 검증 표 (확인함 / 확인 못 함)

| ID | 주장 | 판정 | 확인함 (근거 자료) | 확인 못 함 (정적 검토의 경계) |
|---|---|---|---|---|
| **J1** | precheck 1 회 · run 1 회가 승인한 범위와 한도 안에서 정상으로 끝났다 (v5 §E-3 6 + 정정 기록 종료 상태) | **확인함** (정적 기록 기준) | `E2/00_approval.json` · `00_s0_precheck.json` · `00_precheck_before_t0/*` ↔ `E2_after/harness_precheck/*` 3 파일 바이트 일치 · `harness_run/outer_return.json` (`rc=0`, `rc_runner=0`, `elapsed_s=37.099`, `killed_at_limit=false`, `sweep.complete=true`, `found/seen/remaining=[]`, `log_hash_missing=[]`, `manual_check=null`, stdout/stderr 크기·sha 실파일 일치) · `E2_after/main_session/{precheck,run}.exit.txt` (`0`) · `bash_tool_run_output.txt` (`harness_exit=0`, `[exited with code 0]`) · `E2/10_end.json` (17 단계 모두 `rc=0`, `timed_out=false`, `stopped=null`, `protected_changed=[]`) · `E2_after/11_after_commit.json` (`ok=true`, `publish_state="게시됨"`, `real_index_reset=true`, `real_index_e2_left=0`, `real_index_staged_after=[]`, `changed_files_match=true`, `signed=true`, `total=37.008 s / 1800`, `s10=0.596 s / 90`, `disk=559,654,053 B / 2,000,000,000`) · 13 개 `*.meta.json` argv/cwd/network/env 제거 집합 전수 및 28 개 `*.log` (stderr 전부 0 B) · 타임스탬프 단조 순서(`01:37:51Z` 부팅 → `01:48:06Z` 승인 → `01:48:33Z` precheck → `01:48:49Z–01:49:26Z` run). | ① 원격 `origin` 상태(네트워크 조회 0 이므로 push 직후 `HEAD = origin` 은 `E2_after` 기록과 1저자 로컬 fetch 이력으로만 간접 확인). ② 실행 중 37 초 창 동안의 실제 컨테이너 단독 사용 여부(git 잠금·porcelain·index 기록 밖의 외부 프로세스). ③ `before_precheck.out.txt:18–21` 에서 제거된 프로세스 4 줄의 원 PID·경로. ④ `1f8921ff` `gpgsig` 헤더의 암호학적 서명 유효성(헤더 존재만 확인). ⑤ 대화창 원문 `"v5 실행 승인"` 의 저장소 밖 진본성(원장 §203 · `00_approval.json` 만 대조). ⑥ `SP₀` 내 실행 시점의 연속 디스크 peak(7+1 회 표본만 존재). ⑦ CPU `× 4` 코어 수(`E2` 미기록 · 주 세션 관측). |
| **J2** | 재구축 환경은 11 월 봉인 환경과 같다 (wheel 32 · RECORD 34 · 해시 행 7,657 = 설치 바이트 · 봉인 11 파일 · 게이트 8; 전체 바이트 동일 주장 아님) | **확인함** (기록 범위 내) | `E2/00_s0_precheck.json` ↔ `NE/00_s0_precheck.json` (interpreter 11 칸 · deb 3 · `dpkg -V` · source sha 2 일치) · `E2/00_bundled_check.json` ↔ `NE` (`allowed_only=true`, 바이트 동일 `c74c312f…`) · `04a`/`04b` ↔ `NE` ↔ `OE` (과학 28 · 시험 4 `(name, size, sha256)` 정확 집합) · `E2/09_records/`(30) + `09_test_tool_records/`(4) ↔ `NE` 34 / 34 바이트 동일 + 직접 CSV 파싱 13,398 행(해시 7,657 · `.pyc` 5,707 · 자기 RECORD 34 · 기타 0) · `E2/09a_records.json` ↔ `NE` 바이트 동일(`73fad19d…`) · `E2/08_check.stdout.log` (`check OK`) · `E2/09b_seal.json` (`allowed_only=true`) · `E2/09c_probe_vs_seal.json` + `E2_after/main_session/probe_vs_seal_diff.out.txt` ↔ `NS` 실파일 11 / 11 바이트 동일 + Sobol 6 배열 `.npy` 헤더 제거 raw float64 LE sha256 독립 재계산 일치 · `E2/09d_env_gate.json` (`ok=true`, 8 / 8 문제 0, `7,657` 행 / `334,320,440 B` / `unlisted 0, 0`). | ① 현재 시점 라이브 컨테이너의 `SP₀/reil_env18/{venv,pytest_t}` 실물 상태(정적 검토 · 실행 종료 `01:49:25Z` 이후 게이트 재호출 없음). ② `.pyc` 내부 바이트 · RECORD 밖 venv 뼈대(`pyvenv.cfg` · 심볼릭 링크). ③ `ensurepip` 묶음 `pip-24.0` wheel 의 변조 주체 및 원래 출처(원장 §138 수용 잔여 위험). ④ 프록시/리다이렉트 이후 실제 접속 네트워크 호스트(`Downloading` 56 / 8 줄 파일명 꼴만 간접 확인). ⑤ CPU 차이(2.30GHz → 2.10GHz, 11 월 미기록)가 합성 COBYQA/Sobol 11 파일 외 실제 연산에 미칠 영향. |
| **J3** | 옛 봉인 · 옵션(`initial_tr_radius` 1.0) · 보호 대상(tree 19 · 파일 18) · git 이 보는 저장소의 다른 파일을 바꾸지 않았다 | **확인함** (git 커밋 범위) | `git rev-list --parents` (`1f8921ff` 부모 = `1b9d75b4`) · `git diff-tree -r --no-renames --name-only 1f8921ff` 정확히 `E2` 93 파일뿐 · `git ls-tree` blob SHA-1 전수 일치 · `1b9d75b4` 은 원장 덧붙임 23 줄만 · `1f8921ff..a2acdba5` 변경은 `E2_after` · 결과 보고서 · 원장 §204 · `.gitattributes` 뿐 · 보호 tree 19 / 19 (`NS` tree `26ddf79a…` 포함) 및 보호 파일 18 / 18 이 `8857ebcd` · `1b9d75b4` · `00_s0_precheck.json` · `10_end.json` · `1f8921ff` · `a2acdba5` 에서 전수 불변 · `09c_probe_vs_seal.json` `options_guard.problems == []` (`initial_tr_radius` planned `"1.0"` · 구현 파일 4 개) · `00_porcelain_start.txt` 0 줄 / `10_porcelain_end.txt` 63 줄(= 93 − `*.log` 28 − `10_porcelain_end.txt` − `10_end.json`). | ① git 추적 밖의 컨테이너 로컬 파일시스템 상태(예: `SP₀/c4e1` · `SP₀/c4a` 미생성 여부, `/usr/lib/python3.11` 아래 새 `.pyc` 생성 여부, `R` · `E2` 외 임의 임시 파일 잔류 여부 — 정적 저장소 기록으로는 확인 불가). |
| **J4** | 이 검토가 수용되고 1저자가 확인하면 보고서 §8 의 문장과 유효 조건으로 재결속을 적을 수 있다 | **조건부 확인 (`CI-IF1` · `CI-IF2` 반영 필요)** | 요청서 v1 §4-5 · 결정 D6 · `20261201` 정정 기록(:30 · :38–62) · 옵션 요청서 v2 §5-2 · §6 과 대조함. `20261201` 불변 유지, 2a 별도 승인 구분, 2b 한정 범위, S8 check 1 회 인정의 3 단계 전 한시 효력 방향은 앞선 규칙과 합치함. | §8 현행 문안만으로는 `CI-IF1`(같은 경로 문자열 `SP₀` 재사용 시 필수인 `E2`/`1f8921ff`/`t0`/§204 식별·전체 `SP₀` "다시 만든 경로 문자열" 표기·고정 sha·11 월 C4-A v4 결속 비부활 경계)과 `CI-IF2`(게이트 실패 시 S8 check 인정 동시 무효·재설치 금지·새 승인·고정 게이트 `ad0e38d5…` 원문 보존 및 변조 금지·`-B`/`PYTHONDONTWRITEBYTECODE=1` 위생)가 빠짐 → 재결속 전 반영 필요. |

---

## 5. 새 지적 목록 (`CI-`)

### 5-1. 차단 지적 (`CI-B*`) — **0 건**
- 차단 기준 (a) 11 월과 다른 환경 혼동, (b) 승인 밖 변경 누락, (c) 보고서 결론과 기록 불일치, (d) 앞선 규칙·결정과의 직접 충돌에 해당하는 차단 결함은 발견되지 않았다.

### 5-2. 재결속 전 조건 (`CI-IF*`) — **2 건**

#### `CI-IF1` [조건 · `ACCEPT_IF`] — §8 항 1 재결속 문장의 세대·경로 식별 및 C4-A 비부활 경계 보강
- **근거 위치:**
  - `bms-balancing/docs/REIL_C4_ENV_REBUILD_RESULT_20261223.md:163` (§8 항 1: `"2b 의 환경 = 재구축 venv (R/venv · R/pytest_t) + 옛 봉인 NS"`)
  - 같은 보고서 `:187` (§10 "남는 위험 (경로)": `"경로 문자열이 같으므로 경로만 보고는 11 월 환경과 이번 환경을 가를 수 없다 — 이번 것은 E2 의 기록과 시각으로 가른다"`)
  - `bms-balancing/docs/REIL_C4_ENV_REBUILD_REQUEST_v1_20261215.md:184` (`(A) 의 표기 규칙: 기록 · 보고서에 "SP₀ 는 다시 만든 경로 문자열이다 — 이전 컨테이너의 파일이 아니다" 를 적는다`)
  - `bms-balancing/docs/REIL_C4A_V4_ENV_BINDING_CORRECTION_20261201.md:13`, `:59–62` (11 월 결속 기록은 실행 기록 폴더·원장 §·봉인 MANIFEST/tree·`SP` 전체 문자열·인터프리터 sha256 을 함께 병기함)
- **차단 여부:** 조건 (`ACCEPT_IF` — 재결속 기록 전 반영; 코드 수정·재실행 불필요)
- **문제 설명:** D1=(A) 선택으로 재구축 venv 가 11 월 환경과 완전히 동일한 경로 문자열(`SP₀/reil_env18/venv`)을 사용하므로, 보고서 §10 과 요청서 v1 §3-2 자체가 경로만으로는 11 월 환경과 이번 환경을 구분할 수 없다고 명시한다. 그러나 §8 항 1 의 원장 재결속 문안은 약칭(`R`, `NS`)만 적고 이번 실행의 식별 출처(`E2` · `1f8921ff` · `t0` · §204), `SP₀` 전체 문자열과 "다시 만든 경로 문자열(이전 컨테이너 파일 아님)" 표기, 고정 sha(봉인 MANIFEST · 인터프리터), 그리고 **이번 재결속이 2b(3 단계 최종 봉인 전)에만 한정되며 2026-12-15 컨테이너 교체로 이미 무효화된 2026-12-01 C4-A v4 결속을 소급·자동 부활시키지 않는다**는 경계를 빠뜨렸다(같은 경로 문자열 `SP₀` 가 다시 생겨 `reil_c4a_env_gate.py` 가 통과하더라도 C4-A 결속이 자동 복구되는 것으로 오독될 여지를 차단해야 함).
- **고칠 것:** 재결속 전 문서 정정 1 회(또는 1저자 확인 후 작성할 재결속 원장 § 본문)에 §8 항 1 의 결속 문안을 확장하여 아래 네 요소를 모두 명시한다:
  1. `SP₀` 전체 경로 문자열(`/tmp/claude-0/-home-user-Yonghoon-DEM-DFT/b881d255-9513-5adc-9b14-3c0be18d7ad6/scratchpad`)과 **"다시 만든 경로 문자열이며 이전 컨테이너의 11 월 파일이 아님"** 표기,
  2. 이번 2a 실행의 고유 출처: `E2` (`bms-balancing/evidence/reil_c4_env_rebuild_20261215/` · 커밋 `1f8921ff58a78c23675d80686fa9bcf582996ae7` · `t0 = 2026-12-23T01:48:49.502Z` · 원장 §204 · 결과 보고서 `ee049a49…`),
  3. 고정 식별값: 인터프리터 `/usr/bin/python3.11` (`6,644,312 B` · `ca969be9adfbddc0a593745da84da0348a4c2baf849daae18806a344708934c4`) + 옛 봉인 `bms-balancing/reil_c6_rebuild_20261124/` (MANIFEST `44e7900e5ab280b9a1b2002f3c5c981c7c0e3141e92047bbdbcfdaae2ebcf39e` · tree `26ddf79ad449eb0906cb38fd42e157d812d578df`),
  4. 범위 경계: **"2b(옵션 v2 3 단계 최종 봉인 전) 한정 재결속이며, 무효화된 2026-12-01 C4-A v4 결속을 부활시키지 않는다(Phase A v2 는 3 단계 최종 봉인 + 별도 실행 요청으로 새로 결속한다)."**
- **확인 방법:** 재결속 원장 §(또는 정정 기록) 커밋의 정적 대조에서 위 네 요소가 누락 없이 수록되어 있고 `docs/REIL_C4A_V4_ENV_BINDING_CORRECTION_20261201.md` (`ecd18aed…`) 바이트가 불변임을 확인한다.

#### `CI-IF2` [조건 · `ACCEPT_IF`] — §8 항 2 · 4 · 5 결속 유효 조건 · 무효화 · 게이트 운용 규약의 `RES-IF1` 완전 승계
- **근거 위치:**
  - `bms-balancing/docs/REIL_C4_ENV_REBUILD_RESULT_20261223.md:164` (§8 항 2), `:166` (§8 항 4), `:167` (§8 항 5)
  - `bms-balancing/docs/REIL_C4A_V4_ENV_BINDING_CORRECTION_20261201.md:38–58` (`RES-IF1` 언제 · 어떻게 · 중지 규칙 · 기록 · `-B`/`PYTHONDONTWRITEBYTECODE=1` 주의)
  - `bms-balancing/docs/REIL_COBYQA_OPTIONS_AMENDMENT_REQUEST_v2_20261215.md:128`, `:144–146` (2b 에서 고정값/게이트 갱신 및 3 단계 최종 봉인 순서)
- **차단 여부:** 조건 (`ACCEPT_IF` — 재결속 기록 전 반영; 코드 수정·재실행 불필요)
- **문제 설명:** 보고서 §8 항 4–5 는 2b 실행 직전 게이트 확인과 컨테이너 교체 시 무효화를 제안하지만, `20261201` (`RES-IF1`) 의 네 가지 핵심 운용 규약이 빠지거나 약화되어 있다:
  1. **컨테이너 유지 중 게이트 불일치 시 무효화 범위 누락:** 항 4 는 `"이 결속은 무효다"` 만 적고, `20261201:52–54` 에 있던 **(가) 항 2 의 S8 `check` 1 회 인정도 함께 무효, (나) 새 C4-ENV 승인 필요, (다) 통과시키려고 재설치 · 수정 · 경로 변경 금지** 를 명시하지 않았다(새 승인 필요는 항 5 의 컨테이너 교체·`SP₀` 소실 경우에만 적혀 있음).
  2. **고정 게이트 식별 · 호출 규약 · 원문 보존 및 선행 변조 방지 누락:** 3 단계 최종 봉인 전 2b 의 각 실행 직전(컨테이너 재시작 포함)에 부를 게이트가 **고치지 않은 고정 `scripts/reil_c4a_env_gate.py` (`ad0e38d5…`) 를 `/usr/bin/python3.11 -I -B … --out <새 파일>` 로 읽기 전용 호출**하는 것임과, 매 호출 원문 JSON(`checks` · `uname_release` · `boot_utc` · `rc`)을 2b 근거 묶음에 보존해야 함(`20261201:41`, `:55`)이 빠져 있다. 또한 옵션 v2 결속 갱신표(`opts_v2:128`)가 2b/3 단계에서 `reil_c4a_env_gate.py` 의 `PINS` 갱신을 포함하므로, **3 단계 전 옛 봉인(`NS`) 기준 게이트 확인이 끝나기 전에 `scripts/reil_c4a_env_gate.py` (`ad0e38d5…`) 자체를 덮어써 게이트 정체성이 깨지지 않도록** 순서를 명시해야 한다.
  3. **바이트코드 억제 위생 누락 (`20261201:57`):** 2b 는 재구축 `R/venv` · `R/pytest_t` 로 `pytest` (T1–T8 RED→GREEN) 를 실행하게 되는데, `-B` 또는 `PYTHONDONTWRITEBYTECODE=1` 없이 실행하거나 `site-packages` · `pytest_t` 내부에 캐시/새 파일을 쓰면 다음 실행 직전 게이트의 항목 7(`unlisted`, 기준선 `0 · 0`)이 즉시 실패한다.
  4. **항 2 `"같은 코드 · 환경 · 봉인 식별"` 의 범위 모호성:** 2b 는 `scripts/reil_c6_profile.py` (`408afc4b…`) 에 옵션 v2 를 추가하는 구현 단계이므로(`opts_v2:122`, `:144`), 항 2 의 `"같은 코드"` 가 **옛 봉인·환경 검증 식별(`reil_c4a_env_gate.py` `ad0e38d5…` · `reil_c4_env_reseal_check.py` `b7458055…` · `env_profile.py` `83b0d836…` · `NS` `44e7900e…`)** 을 가리키며, 옵션 v2 봉인을 위한 3 단계에서 새 `check` 로 대체된다는 경계를 명확히 적어야 한다.
- **고칠 것:** 재결속 전 문서 정정 1 회(또는 재결속 원장 § 본문)에서 §8 항 2 · 4 · 5 에 위 1–4 규약을 명시적으로 수록한다.
- **확인 방법:** 재결속 원장 §(또는 정정 기록)의 정적 대조에서 (1) 게이트 실패·불일치 시 결속 및 S8 check 1 회 인정 동시 무효 + 재설치/수정/경로 변경 금지 + 새 C4-ENV 승인 필요, (2) `/usr/bin/python3.11 -I -B bms-balancing/scripts/reil_c4a_env_gate.py --out <새 파일>` (`ad0e38d5…`) 고정 호출·원문 보존·3 단계 전 게이트 원파일 불변 조건, (3) 2b 의 venv/`pytest_t` 실행 시 `-B` 또는 `PYTHONDONTWRITEBYTECODE=1` 및 `site-packages`/`pytest_t` 내부 쓰기 금지, (4) 항 2 "같은 코드" 대상 명확화가 모두 포함되었는지 확인한다.

### 5-3. 비차단 지적 (`CI-N*`) — **2 건**

#### `CI-N1` [비차단] — 주 세션 사후 확인 스크립트(`after_run.py` · `after_precheck.py`)의 검사식 완화/누락
- **근거 위치:**
  - `bms-balancing/evidence/reil_c4_env_rebuild_20261215_after/main_session/after_run.py:16–18`
  - `bms-balancing/evidence/reil_c4_env_rebuild_20261215_after/main_session/after_precheck.py:10`
- **차단 여부:** 비차단 (정본 원시 기록 `E2_after/harness_{precheck,run}/outer_return.json`, `11_after_commit.json`, `make_result_report.py:39`, 및 검토자 독립 검증에서 실제 값은 모두 정상임이 직접 확인됨)
- **내용:**
  1. `after_run.py:16` 은 라벨을 `"상한에서 끊기지 않음 · 남은 자손 0"` 으로 표기했으나 실제 조건식은 `o["killed_at_limit"] is False` 뿐이고 `o["sweep"]` (`complete`, `found`, `seen`, `remaining`) 을 검사하지 않는다.
  2. `after_run.py:17` 은 `"로그 둘의 크기 = 기록"` 을 `all(str(len(b)) in js for b in logs.values())` 부분문자열 포함으로 검사해 0 B stderr 에 대해 `"0"` 이 JSON 어딘가에 항상 참이 되며, `after_precheck.py:10` 의 `"로그 크기 · sha = 기록"` 은 크기 필드를 아예 검사하지 않고 sha 부분문자열만 확인한다.
  3. `after_run.py:18` 은 `real_index_staged_after` 에 대해 빈 목록(`== []`) 대신 `isinstance(..., list)` 만 확인한다(별도 `:21` 에서 live `git diff --cached` 는 비어 있음을 확인).
- **고칠 것:** 이번 `E2_after` 기록은 보존하되(재실행 0), 다음 세대(예: 3 단계 최종 봉인) 확인 스크립트를 작성할 때 `make_result_report.py:39` 처럼 정확한 키 구조(`o["sweep"]["complete"] is True and not o["sweep"]["remaining"]` · `o[k] == {"bytes": len(b), "sha256": sha(b)}` · `c["real_index_staged_after"] == []`)로 검사하도록 수정한다.
- **확인 방법:** 3 단계 실행 요청의 확인 도구 정적 검토 시 위 세 조건식을 확인한다.

#### `CI-N2` [비차단] — 결과 보고서 §0–§7 · §10 의 경미한 출처·편집 표기 보완
- **근거 위치:**
  - `bms-balancing/docs/REIL_C4_ENV_REBUILD_RESULT_20261223.md:5`, `:6`, `:94` (대조: `docs/REIL_PREREQUISITES_STATUS_20261004.md:5460`)
  - `bms-balancing/docs/REIL_C4_ENV_REBUILD_RESULT_20261223.md:54`, `:183` (대조: `E2_after/main_session/make_result_report.py:58`, `:216`)
  - `bms-balancing/docs/REIL_C4_ENV_REBUILD_RESULT_20261223.md:146–148` (대조: `E2_after/README.txt:14`, `:17–18` · 원장 `:5461`)
- **차단 여부:** 비차단 (판정 행 14 개 및 승인 범위 결론에 영향 없음; 원장 §204 및 `E2_after/README.txt` 에 이미 투명하게 공개되어 있음)
- **내용:**
  1. 보고서 `:5` 는 `E2_after` 의 커밋을 `2b6cd0e0` 으로만 적었으나, 보고서가 인용하는 `make_result_report.py` (`:6`) 와 `probe_vs_seal_diff.out.txt` (`:94`) 는 후속 커밋 `a2acdba5` 에서 추가되었다(원장 §204 `:5460` 은 두 커밋을 구분해 기재함).
  2. 보고서 `:54` (행 16) · `:183` (§10) 의 CPU 코어 수 `× 4` 는 실행 기록 `E2` 와 `compare_nov_new.out.txt` 어디에도 기록되지 않은 채 `make_result_report.py:58`, `:216` 에 하드코딩된 문자열이며, CPU 모델명 역시 `E2` 가 아닌 사후 비교 시점의 `/proc/cpuinfo` 관측이다.
  3. 보고서 `:146–148` (§7 표) 에는 `before_precheck.out.txt` 의 프로세스 목록 4 줄에서 경로·PID 를 제거해 보존한 사실(`README.txt:14` · 원장 `:5461`)과 `after_precheck.out.txt` 가 실행 당시 인라인 확인 후 동일 기록에 재실행해 파일로 보존한 출력이라는 경위(`README.txt:17–18`)가 생략되어 있다.
- **고칠 것:** `CI-IF1` · `CI-IF2` 를 반영하는 문서 정정 1 회(또는 원장 재결속 §) 때 원한다면 한두 줄 부기하거나, 다음 보고서 생성 도구에서 `× 4` 같은 비기록 상수 하드코딩을 제거한다(필수 아님).
- **확인 방법:** 문서 정정 시 선택 반영 여부 확인.

---

## 6. 보존되는 비승인 범위

이 `ACCEPT_IF` 판정은 `REIL-C4ENV-REBUILD-RESULT` 의 정적 결과 검토 의견일 뿐이며, 아래 어떤 항목의 승인도 아니다:
- 재구축 재실행 · 자동 정리 · 복구 · 경로 fallback
- 새 봉인 생성 · COBYQA 옵션 변경(`initial_tr_radius` 0.1) · `2b` 구현/시험 · 3 단계 최종 봉인
- 1저자 확인 및 조건(`CI-IF1` · `CI-IF2`) 반영 전의 재결속 및 재구축 venv 사용
- 자료 복원 · `LFP_Data.xlsx` · `util_LFP.py` 읽기 · C4-A · Phase A v2 · C4-B · COMSOL
