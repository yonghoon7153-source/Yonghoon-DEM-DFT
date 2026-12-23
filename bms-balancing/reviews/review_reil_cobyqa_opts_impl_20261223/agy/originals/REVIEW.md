[AGY 독립 리뷰] REIL-COBYQA-OPTS-IMPL-v1 — ACCEPT_IF · 추론 최상(XHigh)

- **요청 ID**: `REIL-COBYQA-OPTS-IMPL-v1` (순서의 2b — COBYQA 옵션 정정 `initial_tr_radius` `1.0 → 0.1` 구현 요청서 정적 검토)
- **검토자**: `AGY` · **추론 강도**: 최상(`XHigh`) · **판정**: **`ACCEPT_IF`** (차단 `CJ-B*` 0건 · 구현 전 조건 `CJ-IF1`–`CJ-IF4` 4건 · 비차단 `CJ-N1`–`CJ-N4` 4건)
- **대상 브랜치 / 커밋**: `claude/14-gate-code-review-9qkx05` · `a0d16b08be7ab4fd58fe814950800435ee3b092f` (줄 번호 기준 커밋 `272b4f7eb2fbdffcf3f265b229af4d629b835c37` — 스크립트 · 시험 바이트 동일 확인)
- **대상 문서**: `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v1_20261223.md` (`45,258 B`, SHA-256 `c0e9031790d0f8829bbae6b6bc9510494cb1c7b345838bb8050c5a45886fbdbc`) · `evidence/reil_opts2_impl_request_20261223/` (7파일) · `docs/REIL_PREREQUISITES_STATUS_20261004.md` §206–§209

---

## 1. 판정 요약

**판정: `ACCEPT_IF` (적은 조건 4건을 구현 전 요청서 / M1 착수 전에 반영하면 1저자 구현 승인 상정 수용)**

핵심 설계는 정해진 결정(`W1–W5`, `Y1–Y3`, 원장 `§182`, 재결속 `§207–§208`)에 정확히 부합한다. 두 세대 분리(`OPTS_V1` / `OPTS_V2`), SciPy 1.17.1 `models.py` 기준 시작점 예측식(`predict_start` / `shift_one`), `AD3` 정확 경계 규칙, `expected_v2_*` 후보 봉인 사전 등록과 W1(나) 2단 차이표, 실행기·판정기 이중 fail-closed 구조, §208 재결속 준수 절차 모두 설계 골격이 탄탄하다.

다만 아래 **구현 전 조건 4건(`CJ-IF1`–`CJ-IF4`)**을 M1 착수 전에 반영하지 않으면, 두 건(`CJ-IF1`, `CJ-IF2`)은 M3 RED 또는 M8 GREEN 기록 실행을 결정적으로 실패시켜 §7-4 멈춤을 유발하고, 두 건(`CJ-IF3`, `CJ-IF4`)은 판정기 v4 프레임 대조 파손 및 실행기·판정기 fail-closed 검증 공백을 남긴다. 네 조건 모두 설계를 뒤집지 않는 명확하고 국소적인 보완이므로 `ACCEPT_IF`로 판정한다.

---

## 2. 검토 범위 및 독립성 · 비승인 보존

- **검토 범위 4축**: ① 정해진 결정(`W1–W5`, `Y1–Y3`, `§182`, `§208`) 합치 여부 ② 바꿀 자리 누락 여부 ③ 시작점 예측식 및 `AD3` '옮김' 규칙 검증 ④ 시험·사전 등록·절차가 틀린 구현을 잡는지 여부 + 질문 Q1–Q8 + 주장 L1–L6.
- **대상 신원 검증 (이중 확인)**:
  - 오프라인 자료 `REIL-COBYQA-OPTS-IMPL-v1_offline_a0d16b0.zip` (`1,150,216 B`, SHA-256 `59e3b1e78c033f8506e16097583f396416e659a0d2c23ef8c75f517724185ae1`)의 `README_OFFLINE.md` 확인 1–4 통과 (대상 커밋 `a0d16b08…` → 루트 트리 `6980fff5…` → 17트리 → 96파일 blob SHA-1 및 SHA-256 머클 체인 100% 일치).
  - 로컬 git 저장소 객체에서도 동일 커밋 `a0d16b08…` 및 루트 트리 `6980fff5…` 일치를 읽기 전용(`git cat-file` / `git rev-parse`)으로 교차 확인 (`checkout` · `pull` · `fetch` · 쓰기 0).
- **SciPy 1.17.1 COBYQA 원문 검증**: 검토 기기에 이미 설치된 SciPy `1.17.1`의 관련 소스 8파일을 **평문 텍스트 읽기 전용**(설치·import·실행 0)으로 읽고, 줄바꿈 LF 정규화 SHA-256이 요청서 §2에 등록된 8개 값과 8/8 완전 일치함을 확인했다 (`evidence/TARGET_IDENTITIES.json` 참조).
- **독립성·규율 준수**:
  - 저장소의 스크립트·시험·계산/확인 도구(`scripts/`, `tests/`, `evidence/*/`) **실행 0 · import 0**.
  - `git fetch`/`pull`/네트워크 조회 0 · 설치/venv/pip 0 · 실자료(`LFP_Data.xlsx`) 및 `util_LFP.py`(사본 포함) 개봉 0 · COMSOL 호출 0.
  - 대상 커밋 `a0d16b08…` 이후 커밋 및 다른 검토자의 회신(`bms-balancing/reviews/`) 일체 미열람.
  - 모든 산술·배열·봉인 재계산은 표준 라이브러리(`struct`, `json`, `hashlib`, `math`, `fractions`)만으로 독립 작성한 읽기 전용 계산으로 수행.
- **창 이름 및 보충 문서 경위**: 본문(`PROMPT_RECEIVED.txt`, `6,789 B`, `455abc9c…`)의 규칙(`<검토자>_REIL-COBYQA-OPTS-IMPL-v1_review.zip`, `<검토자>` = 자기 창 이름)에 따라 본 창 이름인 `AGY`를 사용하여 회신 ZIP 이름을 `AGY_REIL-COBYQA-OPTS-IMPL-v1_review.zip`으로 지정했다. 함께 전달된 접근 보충(`SUPPLEMENT_RECEIVED.txt`, `3,100 B`, `e7a2a8f3…`)에는 다른 검토 창(`CODEX_…`) 이름이 적혀 있었으나, 받은 원문 바이트 그대로 `SUPPLEMENT_RECEIVED.txt`로 동봉하고 이 경위를 기록한다.
- **비승인 보존**: 본 검토는 **정적 설계 검토**에 한정된다. 구현, 시험 실행, `emit`/`check`, 재구축 환경 사용, 최종 봉인, 자료 복원, Phase A v2, C4-A, C4-B, `util_LFP.py` 읽기 및 COMSOL 사용은 일체 승인되지 않았으며, 모두 별도 1저자 승인 대상이다.

---

## 3. 질문 Q1–Q8 답

- **Q1 (§4-3 예측식과 SciPy 1.17.1 COBYQA 원문 일치 · NumPy vs Python `float` 갈림)**: **연산과 순서가 원문과 일치한다** (`_minimize.py:588–793` · `_cobyqa_py.py:61–70` · `main.py:495–514, 975–1007` · `problem.py:689–760, 1144–1150` · `models.py:35–68` · `utils/math.py:28–33` 평문 대조). `COBYQA`는 `_minimize.py`의 `remove_vars` 대상이 아니고, `models.py:46–68`의 4개 순차 인플레이스 `if` 분기와 `0.5 * r`(= `r / 2`, IEEE-754 이진 지수 1 감소) 모두 일치한다. x86_64 manylinux 휠의 NumPy 개별 원소 ufunc(`-`, `/`, `*`, `+`, `np.clip`)는 파이썬 `float`과 동일하게 연산별 binary64 반올림을 수행해 갈림이 예상되지 않으나, 실제 런타임 COBYQA 호출 검증은 승인 뒤 T2에서 처음 확인된다 (`CJ-N3`: `RHOBEG < RHOEND` 사전조건 주석 권장).
- **Q2 (`AD3` 정확 경계 규칙의 누락·오표시 사례)**: **정확 경계 16점의 4건 오탐을 허용 오차 없이 깔끔히 제거하며 실용적·정확하다.** 다만 정규화 binary64 표현 고유의 두 미세 경계 현상이 있다: ① 경계보다 1 ULP 안쪽 점(예: `A0 m_P = nextafter(0.6, 1.1) = 0.6000000000000001`)은 `on_bound=False`, `z0=-0.9999999999999998 → zb=-1.0`으로 `start_moved=True`가 되지만 되돌림 `x_base == x0`로 원 단위 변화가 0이고, ② 경계에 극도로 가까운 내부점(예: `[0, 1]`의 `5e-324` 또는 `[0.005, 0.5]`의 `0.005000000000000001`)은 정규화 단계에서 이미 `z0 == -1.0 == zb`로 양자화되어 `start_moved=False`가 되지만 `x_base`는 `x0`와 1 ULP 다르다. 두 경우 모두 `AD3` 자체 결함이 아닌 부동소수 표현 한계이며 Phase A 봉인 배열(128×2)에서는 발생하지 않는다 (`CJ-N3`).
- **Q3 (§5 바꿀 자리 누락 — 새/옛 경로 혼선 여부)**: **옛 경로(C5·C4-E)의 v1 보존은 확인되었으나, 새 경로 및 시험 수정 목록에 누락이 있다.** ① `docs/REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt:92–97`의 `FRAME_RELPATHS`·`FRAME_COPIES`가 v3 초안을 가리키고 있는데 §4-7/§5에 v4 갱신이 빠져 있어 판정기 `phase_a.frame`이 모든 v4 실행을 거부한다(`CJ-IF3`). ② `scripts/reil_c4a_run.py:1828–1845` (`_finish_a`)가 §5에 누락되어 `options_now()` 예외 시 `finally:` 블록이 `STORE_A.json`/`END_RECORD.json` 작성 전에 중단될 위험이 있다(`CJ-IF4`). ③ `scripts/reil_c4_h.py:820–839` (`_run_local`)에서 `opts` 읽기 순서 조정과 `predict_start` 예외의 `mon.Structural` 래핑이 필요하다(`CJ-IF4`). ④ `tests/test_reil_c4a.py:1466` 수정이 §6-2에서 누락되어 M8 GREEN이 결정적으로 실패한다(`CJ-IF2`).
- **Q4 (판정기 v4의 변조 탐지력 및 잡지 못하는 변조)**: **`x_base`+`x_first` 동시 변조와 중앙점 옵션 단독 변조를 잡는 기본 구조는 타당하나, 현 §4-7 명세대로 구현하면 아래 변조를 놓치거나 오거부한다 (`CJ-IF3`).** ① `phase_a.start_match`에 `n_eval == 0` `solver_error` 분기가 미명시되어 유효한 0평가 행을 오거부하거나 반대로 0평가 행의 `x_base` 변조를 놓칠 수 있고, `structural_partial` (`n_eval >= 1`) 행이 `start_match` 대상에서 빠져 실행기(`row_integrity_a`)와 비대칭이다. ② `SOBOL_PHASE_A.json` 및 `COBYQA_OPTIONS.json`의 바이트를 봉인 `MANIFEST.json` 해시와 대조하는 단계가 명시되지 않았다. ③ `phase_a.options_binding`이 `initial_tr_radius == "0.1"`과 항목 수(8/5)만 검사하면 나머지 7개 옵션 값 변조, `documented`/`all_documented`/`accepted` 거짓, 구현 파일명 바꿔치기, `STORE_A`/`END_RECORD`의 v1 스키마 및 `HEADER`/`STORE_A`/`END_RECORD` 옵션 딕셔너리 불일치를 놓칠 수 있다.
- **Q5 (§6 시험의 허점 및 RED 기대 오류)**: **두 건의 결정적 시험 충돌과 여러 시험 명세 보완점이 있다.** ① `tests/test_reil_c5_pilot.py:46` (`test_05_global_stops_end_only_owned_workers[worker_exit]`)이 fork 자식 내부에서 `os._exit(7)`(양수 종료코드)을 호출해, 고치지 않는 `tests/c4a_callcount.py:964–975, 1538–1542`의 `reconcile_bucket`에 즉시 걸려 **M3 RED와 M8 GREEN 세션이 중단**된다(`CJ-IF1`). ② `tests/test_reil_c4a.py:1466`이 `n_eval=0, termination="solver_error"`로 바꾸며 `x_first`를 비우지 않아 **M8 GREEN이 실패**한다(`CJ-IF2`). ③ `test_reil_c4a.py:75` `_done`이 `h.predict_start`를 직접 부르면 M3 RED에서 `AttributeError`로 기대와 다르게 깨지므로 로컬 계산이 필요하며, `test_reil_c4_0b2.py:201–231` `test_b0_1`의 `X0[3]=0.1`은 `x_base[3]=0.09999999999999998`이므로 가짜 `x_first`와 구분해야 한다(`CJ-IF2`). ④ `test_t05_row_integrity` RED의 차원·비유한 케이스는 `x0`가 아닌 `x_first`/`x_base` 변조로 명시해야 하고(`CJ-IF4`), `test_f2`/`test_f4`는 판정기 v4의 `FRAME_RELPATHS`/`FRAME_COPIES` 일치를 검증해야 한다(`CJ-IF3`).
- **Q6 (§7 절차의 §208 재결속 준수 및 개발 실행 오염 방지)**: **§208 재결속 규칙(기록 실행 7회 매 직전 고치지 않은 게이트 rc 0 + 끝 게이트 rc 0, 차이 시 재결속·`check` 무효 및 즉시 멈춤)과 개발 실행(`AD4`) 비혼입 원칙(M1 이후 시험·허용표·기대 목록 동결, `dev/` 분리 기록, 저장소 밖 `emit-v2`)을 잘 지킨다.** 단, ① `CJ-IF1`·`CJ-IF2` 미수정 시 M3/M8이 §7-4 멈춤에 걸리고, ② 실행 위생상 venv 파이썬 `-B` + pytest `-p no:cacheprovider` 명시, 개발 실행과 기록 실행 간 `TMPDIR`/`MPLCONFIGDIR` 분리, 게이트 rc뿐 아니라 보고서 `problems` 확인을 덧붙이는 것이 안전하다(`CJ-N1`).
- **Q7 (후보 봉인 사전 등록과 차이표의 W1 (나) 충족)**: **충족한다.** `NS` 11파일과 SciPy 1.17.1 `models.py` (`2c63e4d2…`)에서 독립 재구성한 `expected_v2_COBYQA_OPTIONS.json` (`2,924 B`, `c678341e…`)과 `expected_v2_MANIFEST.json` (`954 B`, `dc4a6d04…`)이 바이트 단위로 100% 일치했고, `NS`와의 차이는 정확히 3건(`initial_tr_radius` `"1.0" → "0.1"`, `models.py` 1파일 추가, `MANIFEST.json` 2항목 갱신)뿐이다. 다만 `synthetic_call` 결과 필드가 실제 `r = 0.1`에서도 동일한지는 실행 전 예상이며 M5 `emit-v2`에서 바이트 대조로 최종 검증된다.
- **Q8 (§12 `AD1`–`AD5` 권고 반대 여부)**: **5건 모두 반대하지 않는다 (전부 권고 지지, 소수 주의사항 부기).** `AD1`(2b 내 후보 봉인 작성: 사전 등록 바이트+순서 3 최종 봉인 게이트로 상수 재수정 회피), `AD2`(보존 util 사본 합성 곡선 시험 유지: 실자료·원본 util 0이며 `test_reil_c5_pilot.py:478` 경로 적재 시험 1건 포함됨을 인지한 1저자 결정 전제), `AD3`(정확 경계 '안 옮김': 오탐 4건 해소+T8 정합), `AD4`(개발 실행 20회/60분 허용: M1 시험 동결+`dev/` 격리+비판정 규칙으로 오염 차단, `TMPDIR`/`MPLCONFIGDIR` 분리 권장), `AD5`(끊긴 실행 감시 모듈 미수정: 동결 모듈 보존 및 미완 unit 비인계).

---

## 4. 주장 L1–L6 검증 표

| ID | 판정 | 무엇으로 확인했는지 / 확인 못 한 범위 |
|---|---|---|
| **L1** | **원문 대조 확인함 / 실제 COBYQA 실행은 확인 못 함** | 검토 기기 기설치 SciPy 1.17.1 소스 8파일 평문 읽기 + LF SHA-256 8/8 일치 확인(`_minimize.py:588–793`, `_cobyqa_py.py:61–70`, `main.py:495–514, 975–1007`, `problem.py:689–760, 1144–1150`, `models.py:35–68`, `utils/math.py:28–33`). 실제 COBYQA 런타임 호출 일치는 승인 뒤 T2까지 미확인. |
| **L2** | **확인함** | 표준 라이브러리(`.npy` 직접 파서 + 독립 `predict_start`)로 `reil_c4_arrays_20261013/*.npy` 4파일 재계산: `r=0.1`에서 양 상자 모두 고유 `x_base` `128/128`, 안 옮긴 행 `88/128`, seed 간 겹침 `0`, 옮긴 좌표 `49/512`(정규화 이동 `0.00110318–0.0498897`), 안 옮긴 좌표 왕복 오탐 `16+5=21`(최대 `5.551e-17`); `r=1.0`은 `59/0/23`; 경계 16점 중 4점 `z0 ≠ ±1.0`; 1D 유리 격자 201점 `183` vs `3`. |
| **L3** | **부분 확인 (누락 발견 — `CJ-IF3`, `CJ-IF4`, `CJ-IF2`)** | 바꿀 7파일·안 바꿀 9파일·v3 초안 3파일·15개 시험 파일 전수 정적 대조. 옛 경로(C5·C4-E) v1 유지와 `reil_c4e1_launch.py`/`reil_c4_env_*` 영향(§9(1))은 확인했으나, 판정기 v4 `FRAME_RELPATHS`/`FRAME_COPIES`(`CJ-IF3`), `reil_c4a_run.py:1828–1845` `_finish_a`(`CJ-IF4`), `test_reil_c4a.py:1466`(`CJ-IF2`)이 표에서 누락됨. |
| **L4** | **사전 등록 바이트 계산 확인함 / 합성 호출 일치 예상은 확인 못 함** | `reil_c6_rebuild_20261222`(`NS`) + SciPy 1.17.1 `models.py` (`2c63e4d2…`)로 `expected_v2_COBYQA_OPTIONS.json`(`2,924 B`, `c678341e…`)과 `expected_v2_MANIFEST.json`(`954 B`, `dc4a6d04…`)을 독립 재구성해 바이트 일치 및 차이 3건만 존재함을 확인. `r=0.1` 합성 호출 실제 출력 일치는 M5 실행 전이라 미확인. |
| **L5** | **설계 의도 확인함 / 명세 공백 보완 필요(`CJ-IF3`, `CJ-IF4`) · 실행은 확인 못 함** | 요청서 §4-7·§6-1과 `REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt` 대조. 봉인 배열 독립 재계산 및 옵션 직접 대조 구조는 타당하나, `n_eval==0` 분기·`structural_partial`(`n_eval>=1`)·`MANIFEST` 바이트 해시 대조·8개 옵션 전항목·v2 스키마 대조가 §4-7에 빠져 있어 보완 필요. 코드 미구현·미실행. |
| **L6** | **재결속 규칙 부합 확인함 / M3·M8 절차 충돌 2건 발견(`CJ-IF1`, `CJ-IF2`) · 실행은 확인 못 함** | 요청서 §7–§8과 원장 §208·`c4a_callcount.py`·`ALLOW_A_TABLE.json`·`b1/run.json`·`c/run.json` 대조. §208 재결속 및 `AD4` 비혼입 설계는 부합하나, `test_reil_c5_pilot.py:46` `os._exit(7)`이 무수정 `c4a_callcount.py`와 충돌(`CJ-IF1`)하고 `test_reil_c4a.py:1466`이 M8에서 깨짐(`CJ-IF2`). 실제 실행은 미확인. |

---

## 5. 새 지적 목록 (`CJ-`)

### 구현 전 조건 (`CJ-IF1`–`CJ-IF4` · 차단 0건)

#### `CJ-IF1` — `test_reil_c5_pilot.py:46` `os._exit(7)`이 무수정 `c4a_callcount.py`와 결정적 충돌 (M3 RED · M8 GREEN 세션 중단)
- **근거 위치**: `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v1_20261223.md:274–291` (§6-3) · `tests/test_reil_c5_pilot.py:45–46, 277–284` · `tests/c4a_callcount.py:964–975, 1538–1542`
- **차단 여부**: **조건 (`ACCEPT_IF` — M1 착수 전 필수 반영)**
- **내용**: §6-3은 기존 `tests/test_reil_c5_pilot.py`를 고치지 않은 호출 계수기 `tests/c4a_callcount.py` (`d8916091…`) 아래 처음 편입한다. 그러나 `test_05_global_stops_end_only_owned_workers[worker_exit]`은 fork 자식 안에서 `scipy.optimize.minimize`(`K1` 예약 중) 내부 `objective_fun`으로부터 **`os._exit(7)`**을 호출해 종료코드 **`+7`**(음수 신호가 아님)로 끝 기록 없이 종료한다. `tests/c4a_callcount.py:964–975` (`reconcile_bucket`)는 끝 기록 없는 fork 자식과 미종료 `K1` 예약을 **음수 신호 종료(`code < 0`)일 때만 허용**하므로 teardown에서 `"끝 기록이 없는데 신호 종료가 아니다 (관측 exitcode 7)"` 및 `"끝 없는 예약 ... 미종료는 신호로 끝난 fork 자식의 것만 허용"` 오류를 내고 `:1538–1542`에서 `session.shouldstop`을 걸어 **M3 RED와 M8 GREEN 모두 세션을 즉시 중단**시킨다. (2026-12-08의 13개 시험 파일에는 fork 자식 `os._exit`가 없었다.)
- **고칠 것**: M1 전 §6-2·§6-3에 다음 둘 중 하나를 명시 반영한다:
  1. **(권장)** `tests/test_reil_c5_pilot.py:46`의 `kind == "exit"`을 `os.kill(os.getpid(), signal.SIGKILL)`로 변경(§6-2에 1줄 추가). `reil_c5_pilot.py:481`은 음수 종료코드 `-9`도 똑같이 `"비정상 종료 (exitcode -9) — 종료 메시지 없음"`으로 처리해 `want = "비정상 종료"` 검증이 유지되며, `test_05_global_stops`의 `K4` 허용 상한에 자식 자가 `SIGKILL` 분(최대 작업자 수)을 포함해 산정한다.
  2. 또는 `test_reil_c5_pilot.py`를 유지한다면 `worker_exit` 케이스의 계수기 충돌 해소 방식을 M1 전에 별도 설계한다(단, `c4a_callcount.py` 변경 시 §4-9/§6-3 범위 조정 필요).
- **확인 방법**: M1 전 개발 실행(또는 M3 RED 기록 실행)에서 `test_reil_c5_pilot.py::test_05_global_stops_end_only_owned_workers[worker_exit]`가 `c4a_callcount.py` 아래 teardown 오류 및 `shouldstop` 없이 통과하는지 확인.

#### `CJ-IF2` — `test_reil_c4a.py:1466` 수정 누락(M8 GREEN 실패 확정) 및 `_done` / `test_b0_1` 1-ULP 구현 함정
- **근거 위치**: `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v1_20261223.md:261–273` (§6-2) · `tests/test_reil_c4a.py:75, 1456–1474` · `tests/test_reil_c4_0b2.py:189–191, 201–231`
- **차단 여부**: **조건 (`ACCEPT_IF` — M1 착수 전 필수 반영)**
- **내용**:
  1. §6-2는 `tests/test_reil_c4a.py` 수정 자리를 `_done` (`:75`), `_prep` (`:184`), `:909 · :918 · :926`만 적었다. 그러나 `tests/test_reil_c4a.py:1456–1474` (`test_t17_a_zero_evaluation_solver_error_row_is_not_a_row_error`)는 `_done()`으로 유효한 시작점 7칸(`x_first = x_base`, `x_first_note = None`)이 채워진 행을 만든 뒤 **`:1466`**에서 `rows[5].update(termination="solver_error", n_eval=0, witness="invalid:SOLVER_ERROR", value=None, x=None)`만 덮어쓰고 `:1472–1473`에서 `row_integrity_a(store, tasks)["ok"] is True`를 단언한다. §4-5 `row_integrity_a`의 `start_unobserved`(`n_eval == 0`인데 `x_first`가 있거나 `x_first_note`가 없음) 규칙에 걸려 **M8 GREEN에서 확정 실패**하며, M1 뒤 시험 파일은 동결되어 §7-4 멈춤에 걸린다.
  2. `_done` (`:75`)이 새 함수 `h.predict_start`를 import/호출하도록 작성하면, M3 RED(옛 코드)에서 `_done`을 쓰는 기존 `test_reil_c4a.py` 시험들이 §6-2의 `"통과"` 기대와 달리 `AttributeError`로 전부 깨진다.
  3. `tests/test_reil_c4_0b2.py:201–231` (`test_b0_1`)의 `X0 = [0.9, 0.8, 0.3, 0.1]`(A0 상자)은 `d_N = 0.1`에서 `predict_start` 왕복 오차로 `x_base[3] = 0.09999999999999998 ≠ 0.1`(`-2.776e-17`)인 반면, `_fake_minimize`는 `X0` 그대로 첫 평가하므로 `x_first[3] = 0.1`이 된다. 두 값을 같다고 기대하면 `test_b0_1`이 실패한다.
- **고칠 것**: §6-2에 ① `tests/test_reil_c4a.py:1466`에 `x_first=None, x_first_note="평가 0 회 (solver_error)"` 추가를 명시하고, ② `_done`은 `h.predict_start` 없이 시험 파일 내부 로컬 헬퍼(`r = 0.1`)로 7칸을 채우며(`n_eval == 0`이면 `x_first=None` 처리), ③ `test_b0_1`의 `want` 딕셔너리에서 `x_base` (`0.09999999999999998`)와 `x_first` (`0.1`)를 정확히 구분해 적도록 명시한다.
- **확인 방법**: M3 RED에서 `test_reil_c4a.py` 기존 시험이 `"통과"` 기대와 일치하고, M8 GREEN에서 `test_t17_a_zero_evaluation_solver_error_row_is_not_a_row_error` 및 `test_b0_1`이 모두 통과하는지 확인.

#### `CJ-IF3` — 판정기 v4의 `FRAME_RELPATHS`/`FRAME_COPIES` 갱신 누락 및 `phase_a.start_match` · `phase_a.options_binding` 검증 공백
- **근거 위치**: `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v1_20261223.md:168–186, 191–218, 221–260` (§4-7, §4-8, §5, §6-1 T5–T6) · `docs/REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt:92–97`
- **차단 여부**: **조건 (`ACCEPT_IF` — M1/M4 착수 전 필수 반영)**
- **내용**:
  1. **누락된 수정 자리**: `REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt:92–97`은 `FRAME_RELPATHS`와 `FRAME_COPIES`에 `v3_20261208` 초안 파일명을 하드코딩하고 있다. 요청서 §4-8은 `reil_c4a_launch.py`와 외곽 v4의 `FRAME_RELPATHS`/`FRAME_COPIES` 갱신을 적었으나 **§4-7 판정기 v4에는 이를 누락**했다. 그대로 두면 판정기 v4의 `phase_a.frame` 검사가 v4 `SOURCES_A_FRAME.json`을 전부 거부한다.
  2. **`phase_a.start_match` 명세 공백**: (a) `n_eval == 0` `solver_error` 행의 처리 규칙(§4-4·§9(9): `x0`+예측 5칸 일치, `termination == "solver_error"`, `x_first is None`, 비어 있지 않은 `x_first_note`, 관측 일치 수에 미산입)이 §4-7에 빠졌다. (b) §4-5가 관측 의무 대상으로 포함한 **`structural_partial` (`n_eval >= 1`)** 행이 판정기 `start_match` 대상에서 누락되어 W3 이중 검증이 비대칭이다. (c) 재계산 입력인 `SOBOL_PHASE_A.json`과 4개 `.npy` 파일의 바이트 SHA-256을 봉인 `MANIFEST.json` 및 `ARRAYS/MANIFEST.json`과 대조하는 절차가 명시되지 않았다.
  3. **`phase_a.options_binding` 명세 공백**: (a) `COBYQA_OPTIONS.json` 바이트의 SHA-256을 봉인 `MANIFEST.json` 항목 및 등록 값(`c678341e…`)과 대조하고, (b) `initial_tr_radius`뿐 아니라 **8개 옵션 전체 값 · `documented is True` · `all_documented is True` · `accepted is True` · 구현 파일 5개 이름 집합**을 확인하며, (c) `STORE_A.schema == "reil-c4a-store-a-v2"`, `END_RECORD.schema == "reil-c4a-end-record-v2"` 및 `HEADER.options`(`maxfev` 제외) == `STORE_A.options` == `END_RECORD.options` 전체 일치를 확인해야 한다.
- **고칠 것**: §4-7에 위 1–3 항목을 모두 명시하고, §6-1의 `test_f2`/`test_f4`에 `J4.FRAME_RELPATHS == L.FRAME_RELPATHS == O4.FRAME_RELPATHS` 및 `J4.FRAME_COPIES == O4.FRAME_COPIES` 단언을 추가하며, `test_t05_judge_start_match` / `test_t06_judge_options_binding`에 `n_eval == 0` 정상·변조, `structural_partial`(`n_eval >= 1`) 변조, 비반경 옵션(예: `scale` 또는 `final_tr_radius`) 변조, v1 스키마 거부를 추가한다.
- **확인 방법**: M3 RED에서 추가 시험이 예상 사유로 실패하고, M8 GREEN에서 `test_f2`/`test_f4`/`test_t05_judge_start_match`/`test_t06_judge_options_binding`가 모두 통과하는지 확인.

#### `CJ-IF4` — 실행기 `_finish_a` · `options_meta_a` · `_run_local` · `row_integrity_a`의 fail-closed 명세 보완
- **근거 위치**: `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v1_20261223.md:126–159, 191–218, 221–260` (§4-4, §4-5, §5, §6-1 T5) · `scripts/reil_c4a_run.py:1357–1427, 1766–1775, 1828–1845` · `scripts/reil_c4_h.py:818–868`
- **차단 여부**: **조건 (`ACCEPT_IF` — M1/M4 착수 전 필수 반영)**
- **내용**:
  1. **`_finish_a` (`reil_c4a_run.py:1828–1845`) §5 누락 및 `finally:` 크래시 위험**: `execute_a`의 `finally:`에서 불리는 `_finish_a`가 끝 시점 옵션 재검증(`prep["options_now"]()` → `options_meta_a`)을 호출할 때, 실행 중 봉인 파일이 변조·삭제되어 `C4AStop`이 나면 이를 `rehash` (`:1830–1835`)처럼 `try/except Exception`으로 감싸 `pre_v["ok"] = False` + `END_RECORD.options`에 기록하지 않는 한 `STORE_A.json`과 `END_RECORD.json` 작성 자체가 중단된다.
  2. **`options_meta_a` · `c5.env_identity` · `e3a.identity` 검증 엄밀화**: `options_meta_a(seal, options, gen)`는 `gen in GENERATIONS`, `options == GENERATIONS[gen]["options"]`, `cob.get("accepted") is True`, `cob.get("all_documented") is True`, `c5.check_options(cob["options"], options) == []`, 구현 파일 5개 집합 일치, `MANIFEST["COBYQA_OPTIONS.json"] == sha(cob_b)`를 모두 검증해야 한다(`c5.env_identity`도 `accepted is True` 확인, `e3a.identity`도 미등록 `gen` 즉시 거부).
  3. **`_run_local` (`reil_c4_h.py:818–868`) 순서 및 예외 분류**: 현 코드에서 `opts = dict(ctx["options"])`는 `:832`로 `acc["row"] = row` (`:820`) 뒤에 있고 `try:` 블록은 `:839`부터다. `predict_start`를 `minimize` 전에 부를 때 `opts`를 먼저 읽어야 하며, `predict_start`의 미지원 입력 예외(`ValueError`/`TypeError`)는 `mon.Structural(info, partial=_partial(acc, info))`로 감싸야 한다. 또한 첫 평가 캡처는 전용 불린 플래그로 1회만 고정하고, `n_eval == 0`이면 `solver_error`뿐 아니라 `n_eval == 0` partial에서도 `x_first=None`과 비어 있지 않은 `x_first_note`를 채워야 한다.
  4. **`row_integrity_a` (`reil_c4a_run.py:1357–1427`) 형 검사 및 T5 RED 케이스**: Python에서 `isinstance(True, int)`가 참이므로 `n_eval`·`x_first`·`x_base` 요소에서 `bool`을 명시 거부하고, `start_moved`·`start_moved_any`는 `type(v) is bool`로 엄격 검사하며, `n_eval >= 1`일 때 `x_first_note is None`을 강제하고, `structural_partial`이 `dict`가 아니거나 `n_eval == 0`인데 `x_first`가 있는 경우까지 검사해야 한다. 아울러 `test_t05_row_integrity`의 RED 4·5번(차원·비유한)은 옛 `_completed_errors:1357–1364`가 이미 잡는 `x0`가 아니라 `x_first`/`x_base` 변조로 명시해야 M3 RED 기대(`row_integrity_a` 통과→실패)가 정확히 성립한다.
- **고칠 것**: §5에 `reil_c4a_run.py:1828–1845`(`_finish_a`)를 추가하고, §4-4·§4-5·§6-1 T5에 위 1–4 규격을 명문화한다.
- **확인 방법**: T5 단위 시험(`test_t05_row_integrity`, `test_t06_runner_options_binding`, 끝 시점 봉인 변조 시 `END_RECORD.json` 정상 기록 + `pre_v.ok is False` 검증)으로 M3 RED 및 M8 GREEN에서 확인.

---

### 비차단 지적 (`CJ-N1`–`CJ-N4`)

#### `CJ-N1` — §7-2 / §7-3 실행 위생 (`-B` · `-p no:cacheprovider` · `MPLCONFIGDIR` 분리 · 게이트 `problems` 확인)
- **근거 위치**: `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v1_20261223.md:311–328` (§7-2, §7-3) · `docs/REIL_PREREQUISITES_STATUS_20261004.md` §208
- **차단 여부**: **비차단**
- **내용**: 2026-12-08 기록 실행(`b1/run.json`, `c/run.json`)은 `-B`와 `-p no:cacheprovider`를 써서 작업트리에 `__pycache__`/`.pytest_cache`가 남지 않게 했으나 §7-2에는 이 플래그가 명시되지 않았다. 또한 M0에서 준비한 matplotlib 폰트 캐시 폴더를 `AD4` 개발 실행이 공유하면 가변 캐시 상태가 기록 실행과 섞일 수 있고, §208은 게이트 rc뿐 아니라 보고서 `problems` 내용(환경 불일치 vs 도구 오류 혼재)까지 보도록 정하고 있다.
- **고칠 것**: §7-2 기록 실행 명령에 `-B -m pytest -p no:cacheprovider`를 명시하고, §7-3 개발 실행은 별도 `TMPDIR`/`MPLCONFIGDIR`을 쓰며, 단계 실행기가 게이트 `rc == 0`과 보고서 `problems == []`를 함께 확인하도록 적는다.
- **확인 방법**: M2–M8 기록 실행의 `run.json` 명령줄, 게이트 원문, `git status --porcelain` 깨끗함 확인.

#### `CJ-N2` — `tests/c4a_callcount.py:84` `_TARGET` 정규식의 신규 편입 2시험 파일 제외 범위 주석
- **근거 위치**: `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v1_20261223.md:274–291` (§6-3) · `tests/c4a_callcount.py:84`
- **차단 여부**: **비차단**
- **내용**: `c4a_callcount.py:84`의 `_TARGET` 정규식은 `scripts.*`, `test_reil_c4*`, `test_c4a*`만 매칭하고 `test_reil_c5_pilot`, `test_reil_c6_profile`은 매칭하지 않는다. 전역 래퍼가 모든 `K1`–`K7` 호출을 실제 계수하고 `scripts.reil_c5_pilot`/`scripts.reil_c6_profile`은 `_TARGET`에 포함되므로 호출 누락은 없으나, 두 시험 모듈 자체의 import 별칭 검사는 건너뛴다(`c4a_callcount.py` 동결 정책상 수정 불필요).
- **고칠 것**: §6-3 또는 §9에 이 계수기 별칭 검사 범위를 한 줄 주석으로 명시한다.
- **확인 방법**: 요청서 문구 반영 확인.

#### `CJ-N3` — `predict_start` 사전조건(`RHOBEG >= RHOEND`) 및 `AD3` 부동소수 경계 2건 문서화
- **근거 위치**: `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v1_20261223.md:95–125, 350, 380` (§4-3, §9(4), §12 `AD3`) · SciPy 1.17.1 `scipy/_lib/cobyqa/main.py:983–988`
- **차단 여부**: **비차단**
- **내용**: (a) SciPy `main.py:983–988`은 `initial_tr_radius < final_tr_radius`이면 `fun`을 부르기 전에 `ValueError`를 낸다(고정 `0.1 >= 1e-6`에서는 무해하나 범용 호출 사전조건으로 docstring 명시 권장). (b) `AD3`의 부동소수 고유 경계 2건(`nextafter(0.6, 1.1)`의 `start_moved=True`+`x_base == x0`; `5e-324` on `[0, 1]`의 `z0 == -1.0` 양자화)을 §9(4)에 보조 주석으로 남기면 오해를 막을 수 있다.
- **고칠 것**: `predict_start` docstring 및 §9(4)에 간단히 부기한다.
- **확인 방법**: 구현 코드 docstring 및 요청서 확인.

#### `CJ-N4` — `HEADER["implementation_basis"]` JSON 스키마 호환성 명시 및 §12 `AD2` 표 교차 참조
- **근거 위치**: `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v1_20261223.md:143–159, 207, 289, 379` (§4-5, §5, §6-3, §12 `AD2`) · `scripts/reil_c4a_run.py:1788` · `tests/test_reil_c5_pilot.py:478–482`
- **차단 여부**: **비차단**
- **내용**: (a) `reil_c4a_run.py:1788`의 `HEADER["implementation_basis"]`는 현재 단일 `{"path": IMPL_REQUEST, "note": ...}` 구조이므로, `IMPL_REQUEST_OPTS`를 추가할 때 기존 `"path"` 키를 유지하고 `"opts_path"` 또는 `"paths"`를 병기하는 정확한 JSON 형태를 §4-5에 지정하면 판정기·시험 혼선을 막을 수 있다. (b) §6-3:289에 잘 밝혀져 있듯 `AD2`로 `test_reil_c5_pilot.py`를 포함하면 `test_10_the_preserved_util_copy_loads_by_path_after_its_sha_and_static_check` (`:478`)가 보존 사본 `util_LFP.py.txt` (`bdf78273…`)의 경로 적재를 1회 더 수행하므로, §12 `AD2` 표(`:379`)에서도 §6-3을 직접 교차 참조해 1저자가 결정 시 바로 볼 수 있게 하는 편이 명확하다.
- **고칠 것**: §4-5에 `implementation_basis` 키 형태를 지정하고, §12 `AD2` 표에 §6-3(`test_reil_c5_pilot.py:478`) 교차 참조를 병기한다.
- **확인 방법**: 요청서 문구 및 `HEADER.json` 시험 확인.

---

## 6. 첨부 증거

- `VERDICT.json`: 판정·Q1–Q8·L1–L6·`CJ-` 지적 구조화 JSON
- `PROMPT_RECEIVED.txt`: 전달받은 본문 원문 바이트 그대로 (`6,789 B`, SHA-256 `455abc9c569c5c28728f6b876971d11acfaedda773defa8969e4574c7718c99c`)
- `SUPPLEMENT_RECEIVED.txt`: 전달받은 접근 보충 원문 바이트 그대로 (`3,100 B`, SHA-256 `e7a2a8f3ddd0d7d5d7043ed8cb593edefcfee7776b2e36e611e61d6a4203e6ea`)
- `evidence/IMPL_V1_CROSSCHECK.md`: 오프라인 머클 5/5 · SciPy 1.17.1 8/8 대조 · 독립 산술 재계산 · `AD3` 경계 분석 · `CJ-IF1`–`CJ-IF4` 상세 코드 트레이스
- `evidence/TARGET_IDENTITIES.json`: 검증 대상 커밋·파일·SciPy·봉인·재계산 수치 기계 판독 요약
