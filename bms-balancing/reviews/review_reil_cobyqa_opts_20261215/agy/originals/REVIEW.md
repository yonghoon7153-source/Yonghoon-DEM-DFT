[AGY 독립 리뷰] REIL-COBYQA-OPTS-v1 — ACCEPT_IF · 추론 최상(XHigh)

## 독립성 · 검토 조건 · 식별 확인

- **요청 ID / 브랜치 / 커밋**: `REIL-COBYQA-OPTS-v1` · `claude/14-gate-code-review-9qkx05` · `cebca656cdbd1d32a9fef6ae3638f6211028de4c`
- **대상 문서 식별 (원자료 대조)**: `bms-balancing/docs/REIL_COBYQA_OPTIONS_AMENDMENT_REQUEST_v1_20261215.md` — `14,386` B · sha256 `59bf657e54de450d8f687e2885f1bab83180cd26810ca76e8757c2f3755382c3` (**요청서 명시값과 바이트 일치**).
- **코드 변경 0 확인 (원자료 대조)**: `git diff e17047d25d3ea77b15cce80c16c2f4da5e304815 cebca656cdbd1d32a9fef6ae3638f6211028de4c -- bms-balancing/scripts bms-balancing/tests` 빈 출력 확인.
- **독립성 경위**: 대상 커밋 cebca656cdbd1d32a9fef6ae3638f6211028de4c 는 1저자가 로컬 저장소에 미리 준비한 커밋 객체로, 검토자는 네트워크(git fetch/pull) 0 · 작업 트리 변경(checkout/pull) 0 상태에서 git archive로 읽기 전용 스냅샷만 추출해 대조했다. 저장소 스크립트(evidence/*/tools/ 포함) · 실행기 · 시험 · SciPy 실행/import 0, 실자료(LFP_Data.xlsx · util_LFP.py 및 사본) 개봉 0, COMSOL 실행 0, 대상 커밋 이후 커밋 · 다른 검토자 회신 · 종합안 열람 0을 지켰다. 로컬 SciPy cobyqa/*.py 5파일은 텍스트 읽기 전용으로만 확인했고 봉인 SciPy 1.17.1 SHA-256과 5/5 바이트 일치를 확인했다.
- **보존 상태 (이번 검토로 승인되지 않는 것)**: 등록 변경의 효력(검토 수용 + 1저자 확인 전), 구현 · 시험(RED/GREEN 포함), C4-ENV 재구축 · 재봉인, 자료 복원, Phase A v2 실행, C4-B, `util_LFP.py` 읽기, 설치, COMSOL(사용자 안내 전 보류).

---

## ① 판정 및 요약

- **판정**: **`ACCEPT_IF`** (조건부 수용 — 아래 조건 4건 `CO-IF1`–`CO-IF4`를 요청서 v2 또는 2단계 구현 요청서에 반영하면 정정 기록 수용; 효력은 1저자 확인 뒤이며 구현 · 재봉인 · 실행 승인이 아님).
- **차단 기준 (a)–(d) 점검**:
  - **(a) 실자료 튜닝 없는 사전 선택**: **충족** (`r = 0.1`은 C6 봉인 문서 권장 · 박스 기하 · 봉인 Sobol 셈 · 다중 시작 설계에 근거하며 `q_max` 수치는 참고로만 분리됨).
  - **(b) 실제 시작점의 기록 · fail-closed**: **조건부 충족 (`CO-IF2`)** — `fun` 내 `_evaluate` 이전 `x_first` 포착(`n_eval == 1` `solver_error` 누락 방지), 정규화 좌표 기준 `start_moved` 및 `_fixed_idx` 방어, 무차원 ULP 허용 오차(`≤ 1e-12`), `run-a` + `00_judge.py`(독립 `x_base` 재계산) 이중 fail-closed 고정 필요.
  - **(c) v1 · v2 결과 보고 고르기 차단**: **조건부 충족 (`CO-IF3`)** — v2 무효 · 미완 · 인계 축소 · `J^(0)` 악화 시에도 v1로 절대 되돌아가지 않는 무-폴백 규칙과 C4-B 입력 게이트의 v1 `STORE_A`(`9d05499e...`) 거부, v2 증거 폴더 분리(`reil_c4a_YYYYMMDD`, `≠ 20261208`) 명시 필요.
  - **(d) 봉인 · 게이트 결속 및 실행 옵션 식별**: **조건부 충족 (`CO-IF1` · `CO-IF4`)** — §5가 누락한 `e3a.identity → c5.env_identity` (`options=1.0` 기본값 충돌), `reil_c6_profile.py` 버전 선택 및 `launcher_a` `EXTRA_EXECUTED` 핀, `run-a`/`launcher_a`/`outer`/`env_gate` 구 핀, `STORE_A`/judge 옵션 세대 대조를 보완하고, §6의 Step 2(봉인 venv 시험) vs Step 3(C4-ENV 재구축) 순서 모순을 비순환으로 풀어야 함.

---

## ② 질문별 답변 (`Q1`–`Q8`)

| 질문 | 핵심 답 | 근거 수준 |
|---|---|---|
| **Q1** | **방어된다 (차단 기준 (a) 충족).** C6 봉인 `COBYQA_OPTIONS.json` 문서 권장("one tenth of the greatest expected change") · 정규화 박스 기하(4차원 무이동 65.6%, 최대 옮김 원 폭의 2.5%) · 봉인 Sobol 셈(128/128 고유, 88/128 무이동) · 다중 시작 설계에 근거하며 실자료 튜닝이 아니다. `r = 0.2`는 전체 폭 2의 1/10 해석으로 초기 확장이 ~2스텝 빠를 수 있으나 무이동이 52/128(40.6%)로 줄고 최대 옮김이 5%로 두 배가 되어, 봉인 시작점 보존 목적에는 `r = 0.1`이 더 방어적이다. | 원자료 대조 |
| **Q2** | **구조는 필요 · 충분하나 4가지 구현 계약을 고정해야 한다 (`CO-IF2`).** (1) `reil_c4_h.py:824–831` `fun(x)` 진입 직후(`_evaluate` 호출 전) `x_first` 포착해 `n_eval == 1` `solver_error`도 대조(`n_eval == 0`과 구분), (2) `problem.py:690–710,729–760,1144–1148`(_fixed_idx 포함) + `models.py:33–68`로 `x_base` 계산 및 **정규화 좌표**(`x_base_norm != s0_proj`)로 `start_moved` 판정(원 단위 비교 시 무이동 좌표도 `1.4e-17`–`5.6e-17` 왕복 오차로 오탐), (3) 허용 오차 원칙 = 정규화 좌표 무차원 ULP 여유(`max_i |x_first[i] - x_base[i]| / half_width[i] <= 1e-12`), (4) `run-a`(`row_integrity_a`)와 `00_judge.py`(독립 `x_base` 재계산) 양쪽 fail-closed. | 원자료 대조 |
| **Q3** | **대체로 충분하나 무-폴백 조항과 C4-B 게이트 거부를 덧붙여야 완전히 닫힌다 (`CO-IF3`).** v2가 `execution_validity = False` · 미완 · 인계 수 감소 · `J^(0)` 악화로 끝나더라도 **v1으로 되돌아가지 않고 중단 · 1저자 보고**한다는 조항을 §4 및 v2 실행 승인 블록에 고정하고, C4-B 입력 게이트가 v2 `STORE_A` sha256 + 옵션 세대 v2를 요구해 v1 `STORE_A`(`9d05499e...`)를 fail-closed 거부해야 한다. v2 증거 폴더는 `evidence/reil_c4a_YYYYMMDD`(`≠ 20261208`)로 분리한다. | 원자료 대조 |
| **Q4** | **"옵션 v2 추가 · 옛 봉인 불변(`W2`)" 원칙은 맞으나 §5 결속 사슬 정리가 불완전하고 §6 순서에 모순이 있다 (`CO-IF1`, `CO-IF4`).** `reil_c4a_run.py:1730 → e3a.identity → c5.env_identity`는 `options=c5.OPTIONS`(1.0)을 기본 사용해 v2 봉인에서 즉시 실패하며, `reil_c6_profile.py` 버전 인자 추가 시 `launcher_a:57–58` `EXTRA_EXECUTED`(`408afc4b...`)와 `run-a`/`launcher_a`/`outer`/`env_gate`의 구 핀 및 `STORE_A`/judge 옵션 대조를 함께 갱신해야 한다. `W1`(C4-ENV 재봉인 묶기)의 위험은 컨테이너 교체 차이(예: SciPy/OS 드리프트)와 의도한 옵션 변경이 뒤섞이는 것이므로, 구→새 파일별 2단 차이표로 SciPy 1.17.1 · Sobol · 기존 4파일 불변을 분리 증명할 때만 묶을 수 있다. | 원자료 대조 |
| **Q5** | **Phase B 때문에 `r = 0.1`을 바꾸거나 단계별 예외를 둘 필요는 없다 (`CO-N3`).** P0 전수 계산상 `PRIOR_COMPATIBLE` 명목 구간 23개(최소 폭 `0.090628`, `#10 A0`), 동시 상자 60개(최소 폭 `0.04`, 최대 종횡비 `50`), 프로파일 9개 자유 상자(최소 폭 `0.495`) 모두 0-폭 · 고정 변수 문턱과 무관하고, 경계 위 증인(명목 격자 `0` · `200`번 및 `P`/`N` 절단 증인)은 `start_moved = False`로 보존된다. 명목 다듬기는 18/201(9.0%)만 ≤5칸 이동하며 `reil_c4_hb.py:622–625`가 `min(grid, refine)`을 보존한다. 공통 `x_base`의 `_fixed_idx` 방어와 동일 대조 계약만 C4-B에 계승하면 된다. | 원자료 대조 |
| **Q6** | **`maxfev = 2000` · `maxiter = 4000` · `final_tr_radius = 1e-6` · `StopRule_A` 식은 사전 변경 불필요하다 (`CO-N1`).** v1 `budget` 종료는 `0 / 7,040`이고 COBYQA는 `0.1 → 1.0`을 ~7스텝에 확장하며 `0.1 → 1e-6`은 오히려 1 decade 적다. 다만 `J_V A1/A2` 생존 run이 `~42 → ~121/128`(`2.9×`)로 늘어 작업자 시간 `~1.31×+`(측정 벽시계 `~1,343 s+`, `J_V A1/A2` 최대 unit `~327–340 s+`, `stderr` `~12.4 MB+`)가 예상되므로 §4의 v1 `1,454 s` 인용에 증가 폭을 병기하고, **Phase B 예산은 C5/v1(`r = 1.0`)이 아니라 C4-A v2 실측치로 재산정**해야 한다. | 원자료 대조 + 정적 추론 |
| **Q7** | **`T1`–`T5`는 핵심을 잘 덮으나 `T6`–`T8`과 기존 회귀 시험 갱신이 빠졌다 (`CO-N2`).** `T6`(v1/v2 옵션-봉인 불일치 및 `models.py` 변조 fail-closed), `T7`(`n_eval == 1` `solver_error`의 `x_first` 포착/대조 · `n_eval == 0` 구분 · `lo == hi` 고정 변수 0-나눗셈 방어), `T8`(정확 경계 `x0 == lo/hi`의 `start_moved = False` · 1-ULP 왕복 무이동 · `G`-위반 `x0` 불변성 · `x_base`+`x_first` 동시 변조에 대한 judge 독립 재계산 탐지), 그리고 `_run_local` 키 추가에 따른 `test_reil_c4_0b2.py:201–231`(`test_b0_1`) 및 `test_reil_c4a.py:75–88` 갱신을 추가해야 한다. | 원자료 대조 |
| **Q8** | **예 — `ACCEPT_IF`로 판정한다.** 핵심 설계 4축이 모두 타당하고 남는 지적은 4건의 조건(`CO-IF1`–`CO-IF4`)과 3건의 비차단 권고(`CO-N1`–`CO-N3`)로 요청서 v2 또는 2단계 구현 요청서에서 깔끔히 닫을 수 있다. | 원자료 대조 |

---

## ③ 지적 목록 (`CO-` 접두사)

### 조건부 수용 조건 (`CO-IF1`–`CO-IF4`)

#### `CO-IF1` [조건 · 기준 (d)] §5 결속 사슬 누락 및 `W1` 2단 차이 분리 조건
- **근거 위치**: `docs/REIL_COBYQA_OPTIONS_AMENDMENT_REQUEST_v1_20261215.md:77–85`; `scripts/reil_c4_e3a.py:427–431`; `scripts/reil_c5_pilot.py:54,658,690`; `scripts/reil_c6_profile.py:32–33,156,167,222–250`; `scripts/reil_c4a_run.py:83–84,113,1490,1700,1730,1768`; `scripts/reil_c4a_launch.py:46,51–58`; `scripts/reil_c4a_env_gate.py:31,34–37,53,59`; `docs/REIL_C4A_OUTER_DRAFT_v3_20261208.py.txt:35`; `docs/REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt:55–68,472–616`
- **차단 여부**: 조건 (`ACCEPT_IF` — 미반영 시 구현/실행 단계에서 기준 (d) 결속 파손 또는 즉시 중단)
- **내용 (원자료 대조)**: `W2`(구 상수 `1.0` 유지 + v2 추가)대로 가면 (1) `reil_c4a_run.py:1730 → e3a.identity → c5.env_identity`가 `options=c5.OPTIONS`(`1.0`)을 기본 대조해 v2 봉인을 즉시 거부하고, (2) `reil_c6_profile.py` `emit`/`check`에 버전 인자가 없으며 이 파일을 수정하는 순간 `reil_c4a_launch.py:57–58`의 `EXTRA_EXECUTED` 고정 해시(`408afc4b...`, `15,915 B`)가 깨진다. (3) `run-a` · `launcher_a` · `outer` · `env_gate`의 구 `SEAL` · `MANIFEST` · `LOCK` · `SP` UUID 핀이 누락되었고, (4) `STORE_A.json` 최상위와 `00_judge.py`에 옵션 세대/봉인 sha 대조가 없어 실행이 구/신 옵션 중 무엇으로 돌았는지 판정기가 독립 확인하지 못한다. 또 `W1`로 C4-ENV 재봉인과 묶을 때 컨테이너/SciPy 변화가 옵션 변경과 섞일 위험이 있다(SciPy ≥1.18이면 `_lib/cobyqa` 경로 자체가 깨짐).
- **고칠 것**: 요청서 v2 또는 2단계 구현 요청서에 (a) 위 9개 파일 전체 결속 갱신 표(`c6_profile` v1/v2 선택 + `models.py` sha, `e3a.identity`/`c5.env_identity` `options` 인자, 전 핀 갱신 및 `SOURCES_A`/`FRAME` 재봉인), (b) `STORE_A.json` · `END_RECORD.json` 최상위 옵션 세대 · `COBYQA_OPTIONS.json` sha256 기록과 `00_judge.py` 독립 옵션 대조 항목(`phase_a.options_binding`), (c) `W1` 시 구→새 봉인 2단 차이표(SciPy 1.17.1 · Sobol · 기존 4파일 바이트 불변과 컨테이너 차이를 옵션 파일 변경과 분리)를 명시.
- **확인 방법**: 구현 요청서 결속 표에 9개 파일 전부 등재, 무자료 시험 `T6`에서 v1/v2 옵션-봉인 교차 불일치 및 `models.py` 변조가 `e3a.identity` · `run-a` · `00_judge.py` · `c6_profile check`에서 모두 fail-closed 거부, C4-ENV 차이표에서 기존 4파일 · Sobol npy 일치와 `models.py` sha `2c63e4d2...` 확인.

#### `CO-IF2` [조건 · 기준 (b)] §3 `x_base` · `x_first` · `start_moved` 계약 및 이중 fail-closed 고정
- **근거 위치**: `docs/REIL_COBYQA_OPTIONS_AMENDMENT_REQUEST_v1_20261215.md:54–65`; `scripts/reil_c4_h.py:824–878`; `scripts/reil_c4a_run.py:1327–1364,1520–1545`; `docs/REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt:55–68`; `scipy/_lib/cobyqa/problem.py:690–710,729–760,1144–1148`; `scipy/_lib/cobyqa/models.py:33–68,659–677`; `tests/test_reil_c4_0b2.py:201–231`
- **차단 여부**: 조건 (`ACCEPT_IF` — 미반영 시 기준 (b) 누락 또는 허위 오탐)
- **내용 (원자료 대조)**: (1) `reil_c4_h.py:824–831`에서 `_evaluate` 호출 뒤에 `x_first`를 기록하면 `n_eval == 1` `solver_error` 행(`J_V A1/A2` 4/128)이 `x_first = None`으로 대조를 빠져나간다. (2) 봉인 Phase A 256점 stdlib 계산상 무이동 좌표도 `scale → unscale` 왕복만으로 `A0` 16좌표(최대 `1.39e-17`) · `A1/A2` 5좌표(최대 `5.55e-17`)에서 `x_built ≠ x0`가 발생한다(실제 옮김 최소 `3.31e-4`와 `10^13`배 차이). (3) `lo == hi` 시 `problem.py:690–701`(`_fixed_idx`) 미반영은 `0` 나눗셈을 낸다. (4) 판정기가 저장된 `row["x_base"]`만 비교하면 예측기 버그나 동시 변조를 못 잡는다.
- **고칠 것**: 요청서 v2 또는 구현 요청서에 (a) `count["n"] == 1` 직후 `_evaluate` **전** `x_first`(자유 변수 원 단위) 포착 및 `n_eval >= 1`인데 `x_first is None`이면 fail-closed(`n_eval == 0` `solver_error`만 `None` 허용), (b) `problem.py:690–710,729–760,1144–1148`(_fixed_idx 포함) + `models.py:33–68` 기반 `x_base` 계산 및 **정규화 공간**(`x_base_norm != s0_proj`) 기준 `start_moved`/`start_moved_any`, (c) 무차원 허용 오차 원칙(`max_i |x_first[i] - x_base[i]| / half_width[i] <= 1e-12`; 고정 좌표 `abs <= 1e-12`), (d) `run-a`(`row_integrity_a`) + `00_judge.py`(독립 `x_base` 재계산 항목 `phase_a.start_match`) 이중 fail-closed를 명시.
- **확인 방법**: `T2` · `T5` · `T7` · `T8` 통과 및 `test_b0_1` 갱신 통과(1-ULP 왕복 오차의 `start_moved = False`, `n_eval == 1` `solver_error` 대조, `x_first` 단독 및 `x_base`+`x_first` 동시 변조의 `run-a`/judge fail-closed).

#### `CO-IF3` [조건 · 기준 (c)] §4 v2 실패/미완 시 v1 무-폴백(no-fallback) 조항 및 C4-B 입력 게이트 거부
- **근거 위치**: `docs/REIL_COBYQA_OPTIONS_AMENDMENT_REQUEST_v1_20261215.md:69–72`; `scripts/reil_c4a_launch.py:150`; `docs/REIL_C4A_OUTER_DRAFT_v3_20261208.py.txt:50`; `docs/REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt:85`
- **차단 여부**: 조건 (`ACCEPT_IF` — 미반영 시 기준 (c)의 실패 분기 사각 잔존)
- **내용 (원자료 대조)**: §4는 v2를 C4-B 유일 입력으로 사전 결속하지만, v2가 무효 · 미완 · 인계 축소 · `J^(0)` 악화로 끝났을 때 v1으로 되돌아가지 않는다는 명문 규칙이 없다. 또 `EVIDENCE_NAME` 정규식(`^reil_c4a_20[0-9]6$`)상 v2는 `20261208`이 아닌 날짜 폴더를 써야 v1 원문과 충돌하지 않는다.
- **고칠 것**: §4 및 v2 실행 요청서 승인/결속 블록에 (a) v2의 어떤 결과에서도 v1으로 폴백하지 않고 중단 · 1저자 보고하는 규칙, (b) C4-B 입력 게이트가 v2 `STORE_A` sha256 + 옵션 세대 v2를 대조해 v1 `STORE_A`(`9d05499e...`)를 fail-closed 거부하는 규칙, (c) v2 증거 폴더 `evidence/reil_c4a_YYYYMMDD`(`≠ 20261208`) 분리를 명시.
- **확인 방법**: 요청서 v2 §4 및 v2 실행 요청서 결속 블록에 해당 조항 등재, C4-B 입력 게이트 시험에서 v1 `STORE_A` 주입 시 fail-closed 거부 확인.

#### `CO-IF4` [조건 · 절차 정합] §6 Step 2(봉인 venv 시험) vs Step 3(C4-ENV 재구축) 순서 모순 해소
- **근거 위치**: `docs/REIL_COBYQA_OPTIONS_AMENDMENT_REQUEST_v1_20261215.md:60,83–85,89–93`; `docs/REIL_PREREQUISITES_STATUS_20261004.md:4707–4709`
- **차단 여부**: 조건 (`ACCEPT_IF` — 그대로 진행 시 실행 불가 순환 의존)
- **내용 (원자료 대조)**: 컨테이너 교체(2026-12-15)로 봉인 venv(`SP/reil_env18/venv`)가 없는 상태인데(§5 L83–84), §6은 봉인 venv 내 `T1`–`T5` 실행(§3 L60)을 Step 2에, C4-ENV 재구축 · 재봉인(+`W1`)을 Step 3에 배치했다.
- **고칠 것**: §6을 비순환 순서로 재정렬(예: `1. 정정 수용·확인 → 2a. C4-ENV venv 재구축 및 구 C6 봉인 1.17.1 무변화 확인 → 2b. 구현·옵션 v2 emit/check·핀 고정·RED→GREEN T1–T8 → 3. C4-ENV 최종 봉인·seal-sources-a·결과 검토 → 4. Phase A v2 실행 → 5. C4-B 구현 요청`).
- **확인 방법**: 개정된 §6의 모든 단계가 선행 단계 산출물(venv · 수정 스크립트 · 봉인 핀)만 참조하는 비순환 순서임이 정적으로 확인된다.

---

### 비차단 지적 (`CO-N1`–`CO-N3`)

#### `CO-N1` [비차단 · Q6] Phase A v2 실행 시간 · `900 s` 여유 · `stderr` 증가 및 Phase B 예산의 v2 실측 재산정
- **근거 위치**: `docs/REIL_COBYQA_OPTIONS_AMENDMENT_REQUEST_v1_20261215.md:50,70,73`; `evidence/reil_c4a_20261208/run/STORE_A.json`
- **내용 (원자료 대조 + 정적 추론)**: v1은 `budget` 종료 `0 / 7,040`이나 `J_V A1/A2`에서 `1,892 / 2,816`(67.2%)가 `init-9`로 조기 중단되었다. `r = 0.1`에서 `J_V A1/A2` 생존 run이 `~2.9×`(`~42 → ~121/128`) 늘면 작업자 누적 시간 `3,776 → ~4,945 s`(`1.31×`), 측정 벽시계 `1,025 → ~1,343 s`, `J_V A1/A2` 최대 unit `112.5–117.2 → ~327–340 s`, `stderr` `9.5 → ~12.4 MB+`로 늘어난다(`n_eval` 자체 변동은 실행 전 미확인). `maxfev = 2000` · `StopRule_A` 변경은 불필요하나 §4의 `1,454 s` 인용에 증가 폭을 병기하고 Phase B 비용표는 C4-A v2 실측으로 재산정해야 한다.
- **고칠 것 / 확인 방법**: §4 또는 실행/C4-B 요청서에 v2 실측 기반 Phase B 비용 재산정 조항 추가 및 등재 확인.

#### `CO-N2` [비차단 · Q7] 무자료 시험 `T6`–`T8` 보강 및 기존 회귀 시험 `test_b0_1` 갱신
- **근거 위치**: `docs/REIL_COBYQA_OPTIONS_AMENDMENT_REQUEST_v1_20261215.md:60–65`; `tests/test_reil_c4_0b2.py:201–231`; `tests/test_reil_c4a.py:75–88`
- **내용 (원자료 대조)**: `T6`(v1/v2 옵션-봉인 교차 불일치 · `models.py` 변조), `T7`(`n_eval == 1` `solver_error` `x_first` 포착 · `n_eval == 0` 구분 · `lo == hi` 방어), `T8`(정확 경계 `start_moved = False` · 1-ULP 왕복 무이동 · `G`-위반 불변 · `x_base`+`x_first` 동시 변조의 judge 독립 탐지)를 보강하고 `_run_local` 키 추가에 맞춰 `test_b0_1`과 `test_reil_c4a.py:_done`을 갱신해야 한다.
- **고칠 것 / 확인 방법**: 2단계 구현 요청서 시험 표에 `T6`–`T8` 및 `test_b0_1` 갱신 반영, GREEN 로그에서 전 항목 통과 확인.

#### `CO-N3` [비차단 · Q5] Phase B 전수 상자/구간 검증 확인(예외 반경 불필요)
- **근거 위치**: `docs/REIL_COBYQA_OPTIONS_AMENDMENT_REQUEST_v1_20261215.md:121`; `scripts/reil_c4_hb.py:149–248,520–628`; `scripts/reil_c4_h.py:210–230`; `evidence/reil_p0_20261006/P0_RESULT.json`
- **내용 (원자료 대조)**: P0 기준 `PRIOR_COMPATIBLE` 명목 구간 23개(최소 폭 `0.090628`), 동시 상자 60개(최소 폭 `0.04`, 최대 종횡비 `50`), 프로파일 9개 자유 상자(최소 폭 `0.495`) 모두 0-폭 0건이며 경계 위 증인은 `start_moved = False`로 보존된다.
- **고칠 것 / 확인 방법**: Phase B도 동일 `r = 0.1` + 공통 `x_base` (`_fixed_idx` 방어 포함) + 동일 행/판정기 대조 계약을 C4-B 구현 요청서에 계승하고 정적 확인.

---

## ④ 앞 회차(`REIL-COBYQA-START-v1`) 지적 반영 확인 (원장 §176 대조)

- `CS-IF1`(C4-E 오기 · C5 확증 · `J^(0)` 불변 범위): 원장 §176 정오 (a)·(b) 및 요청서 §4 끝 반영 확인.
- `CS-IF2`(1)(2)(3): 요청서 §1(식 · 표 · 사전 선택), §4(v1 보존 · v2 유일 인계 — `CO-IF3` 보완 필요), §3(`x_base` · `x_first` · 옮김 표지 · `T1`–`T5` — `CO-IF2` 보완 필요) 반영 확인.
- `CS-N1` · `CS-N2` · `CS-N3`: 요청서 §1 · §3(`models.py:659–677`), §7(대안표), §5(`models.py` sha 추가 — `CO-IF1`로 `c6_profile` 및 `EXTRA_EXECUTED` 연동 보완 필요) 반영 확인.

---

## ⑤ 미확인 · 미실행 범위 (`NOT_RUN` / `NOT_EVALUATED`)

- `r = 0.1`에서의 실제 REIL 평가 수 · 수렴 성질 · `J^(0)` · UNFIT 변화 · 단위별 실측 벽시계 (`NOT_RUN` — Phase A v2 실행 전).
- 무자료 시험 `T1`–`T5`(및 권고 `T6`–`T8`)의 실제 봉인 venv 실행 (`NOT_RUN` — 미구현 및 venv 부재).
- 컨테이너 교체(2026-12-15) 이후 새 환경의 OS/deb/libc/Python 3.11/SciPy 1.17.1 재구축 바이트 일치 (`NOT_RUN` — C4-ENV 재구축 전).
- `LFP_Data.xlsx` · `util_LFP.py`(사본 포함) 원문 (`NOT_EVALUATED` — 개봉 금지 준수).
- C4-B 실행 및 COMSOL 계산 (`NOT_EVALUATED` — 미승인/보류).

세부 수치 대조와 9개 파일 결속 스캔은 `evidence/OPTS_CROSSCHECK.md`, 전체 파일/트리/SciPy 해시 목록은 `evidence/TARGET_IDENTITIES.json`에 수록했다.
