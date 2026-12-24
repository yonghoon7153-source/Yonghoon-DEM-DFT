# REIL COBYQA 옵션 v2 구현 요청서 v4 (순서의 2b) — `initial_tr_radius` 0.1 · 실제 시작점 기록 · 무자료 시험 · 2026-12-24

> **상태: 문서만.** 이 문서를 쓰는 동안 구현 · 시험 (수집 포함) · `emit` / `check` · 재구축 venv 의 파이썬 · 환경 게이트의 호출은 0 이다. 한 일은 셋이다 — 커밋된 파일과 재구축 venv 안의 COBYQA · SciPy 원문을 읽은 것, 커밋된 파일만 읽는 순수 파이썬 계산 (§3-2 – §3-4), 이 문서의 인용을 바이트와 대조한 것 (근거 폴더의 `check_request.py`).
> **요청 ID:** `REIL-COBYQA-OPTS-IMPL-v4`. 요청서 v3 (`docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v3_20261223.md` · `498a9e4f…`) 를 대신한다. v1 (`c0e90317…`) · v2 (`de3c74f3…`) · v3 는 고치지 않고 이력으로 둔다. 이 문서만으로 읽히게 썼다.
> **왜 새 판인가:** 두 창 회신의 대조 (원장 §220 의 표 17 줄) 와 1저자 결정 AG1–AG3 (§221).
> **이번에 볼 곳 (좁은 재검토):** v3 에서 바뀐 자리 (§0 의 표) 와, `CL-` 지적 · 남은 `CJ-B2` · `CK-B5` 의 닫힘 (§11). 절 번호는 v3 와 같고 §4-10 하나가 늘었다. 바뀐 줄은 근거 폴더의 `REQUEST_v3_to_v4.diff` 에 그대로 있다.
> **앞 문서:** 옵션 요청서 v2 `docs/REIL_COBYQA_OPTIONS_AMENDMENT_REQUEST_v2_20261215.md` (`4c87812c…` · 아래에서 '옵션 v2 문서') 의 §6 순서 2b.
> **승인되면** §7 의 절차로 구현과 무자료 시험만 한다. 최종 봉인 (순서 3) · Phase A v2 (순서 4) · C4-B (순서 5) 는 따로 요청한다.
> **줄 번호의 기준:** 커밋 `272b4f7eb2fbdffcf3f265b229af4d629b835c37` 의 바이트 (v1 – v3 와 같다 · 그 뒤로 이 파일들은 바뀌지 않았다). 경로는 `bms-balancing/` 기준이고, `NS` · `R` · `SP₀` 는 원장 §208 의 뜻 그대로다.
> 지적은 [A] = agy (대조 중) · [C] = Codex 로 나눠 적는다. v1 에 대한 지적의 ID 는 `CJ-`, v2 는 `CK-`, v3 는 `CL-`, 이 판에 대한 새 지적은 `CM-` 다. `CL-IF1` · `CL-N1` · `CL-N2` 는 두 창이 서로 다른 것에 붙인 이름이라 앞에 [C] · [A] 를 붙인다. '표 n' 은 원장 §220 표의 n 번째 줄이고, 그 앞 회차의 것은 '§215 표 n' 으로 적는다.

## §0 쉬운 요약

- COBYQA 는 준 시작점을 그대로 쓰지 않는다. 첫 걸음 크기 (`initial_tr_radius`) 를 보고 경계에 가까운 좌표를 먼저 옮긴다. 지금 값 1.0 에서는 시작점 128 개가 59 개로 뭉쳤다. 그래서 0.1 로 바꾸기로 정했다 (원장 §182).
- 이 문서는 그 결정을 코드에 넣는 설계다. 바뀌는 것은 셋이다 — ① 옵션 값과 그 봉인, ② 행마다 '실제로 어디서 시작했나' 를 적는 칸, ③ 그 기록이 맞는지 두 번 확인하는 검사 (실행기 한 번 · 판정기 한 번).
- v3 에서 달라진 것은 값이 아니라 **판정 규칙 · 시험 · 절차의 빈틈** 이다. 0.1 의 결정, 시작점의 식, 사전 등록한 봉인 바이트, 환경 재결속, 실제 최적화 호출의 상한 371 은 그대로다.
- 이번에는 어디까지 보면 끝인지를 먼저 정했다 (AG3). 시작점 · 옵션 · 인계를 정하는 사실마다 기록의 어디에 적혀 있는지를 모두 적고, 그 가운데 일부만 바꾼 기록이 거부되는지를 계산으로 보았다 (§3-4). 이 기록만으로는 알 수 없는 것은 §4-10 에 미리 적었다. 이 일을 하느라 판정기의 새 두 항목이 읽는 기록이 여섯에서 열다섯으로 늘었다.
- 시험은 가짜 자료로만 한다. REIL 원자료와 `util_LFP.py` 원본은 열지 않는다. 승인 전에는 아무것도 구현하거나 돌리지 않는다.

**v3 에서 바뀐 곳**

| 무엇 | v3 | v4 | 자리 |
|---|---|---|---|
| 닫는 기준 | 칸을 한 곳씩 바꿔 봄 | 사실마다 적힌 곳을 모두 적고, 그 가운데 일부만 바꾼 기록이 모두 거부되는지 봄 (AG3) | §3-4 · §4-10 |
| 새 두 항목이 읽는 기록 | 여섯 | 열다섯 — `run/` 의 열둘과 실행기 밖의 셋 (run-a 가 낸 마지막 줄 · launcher 의 사전 대조와 끝 기록) | §4-7 |
| 번호 없는 구조 사건 | 무엇이든 받음 | 작업자 자신의 예외와 비용 규칙의 예외 둘뿐이고, 둘 다 부분 기록이 없어야 함 (실행기와 판정기 모두) | §4-5 · §4-7 의 7 |
| 중지의 까닭 | 감시 줄의 칸 둘이 같은지만 봄 | 그 줄의 행 · 사건 · 표본 · 시각 · 비용 규칙의 기록, 다른 파일의 사본까지 서로 맞아야 함 | §4-7 의 4 · 7 · 9 · 10 |
| unit 의 900 s 판정 | 감시 줄에 적힌 판정을 그대로 씀 | 행의 시각에서 다시 구한 판정 · 같은 줄의 사후 검사 · `RULE_A` 의 사본과 같아야 함 | §4-7 의 4 · 9 |
| 비용 규칙과 wave | 규칙 기록의 수와 2000 만 봄 | 어느 wave 의 규칙인지까지 | §4-7 의 옵션 3 |
| 유효한 행의 값 | 유한한지 보지 않음 | 유한해야 함 (ρ 는 두 성분도) · 잔차와 등급을 돌려준 점에서 다시 계산 · 오류로 끝난 행의 꼴 | §4-7 의 2 · 6 |
| 원본에서 다시 셀 수 있는 사본 | 넷만 봄 | 집계 · 경고 · 자원 · 운영 · 유효성의 조각 · run-a 의 출력 · launcher 의 단계 판정까지 다시 만들어 견줌 | §4-7 의 9 – 12 |
| 봉인과 배열의 sha256 | 세 파일의 칸 | 기록에 적힌 모든 자리 (봉인 21 · 배열 12) | §4-7 의 12 · 옵션 4 |
| 전체 크기의 시험 | 계획 되살리기만 | unit 77 · 작업 7,040 의 합성 기록 셋을 판정기의 두 항목에 넣음 · A2 의 시작점은 따로 적은 값과 견줌 | `test_f8` |
| 칸 하나만 바꾼 기록의 시험 | 여섯 파일 | 열다섯 파일 + 사실의 사본을 일부만 바꾼 기록 | §6-1 |
| 깨진 JSON | 시험에 없음 | 파일 열다섯을 하나씩 깨뜨려 봄 | §6-1 |
| 거부 경우의 표 | 바꾸는 파일만 | 바탕 기록 · 작업 번호 · 바꾸는 칸까지 | §6-1 |
| P3 안에서 나는 예외 | 꼴이 다르면 실행이 멈춤 | P3 의 실패로 적음 | §4-5 |
| C5 급종료 시험의 표지 | 기다리다 못 보면 가짜 함수가 예외를 냄 | 가짜 함수는 기다리기만 하고, 표지가 있는지는 시험 본문이 맨 먼저 봄 | §6-2 |
| 판정기만 따로 돌려 보기 | 게이트와 횟수 밖에서 허용 | 지움 · '실행' 의 뜻을 적음 (AG2) | §7-2 · §7-3 |
| 규칙 8 의 글 | '계획한 unit 가운데 나머지' | '실행 계획에 오른 unit (미실행 제외) 가운데 나머지' | §4-7 의 8 |

## §1 요청하는 것

1. 옵션 세대 둘 (옛 1.0 · 새 0.1) 을 이름으로 나누고, C4-A 의 모든 경로가 새 세대를 가리키게 한다 (§4-1 · §4-6 · §5).
2. 새 옵션으로 만든 C6 봉인을 **후보** 로 하나 만든다. 바이트는 미리 정해 둔 값과 같아야 한다 (§4-2).
3. 행마다 실제 시작점의 예측과 관측을 적고, 실행기와 판정기가 따로 대조한다 (§4-3 – §4-5 · §4-7).
4. 무자료 시험 T1–T8 과 기존 시험의 수정 (§6), 재결속한 환경에서의 실행 (§7).

## §2 근거와 고정 식별

| 무엇 | 값 |
|---|---|
| 정한 것 | `initial_tr_radius` 1.0 → 0.1 과 부속 A 의 정정 효력 (원장 §182) · W1–W5 (§177) · Y1–Y3 (§181) · 결과 보고서 정정 기록의 효력 (§207) · 재결속 (§208) · AE1–AE4 (§212) · AF1–AF4 (§216) · AG1–AG3 (§221) |
| 결과 보고서 정정 기록 | `docs/REIL_C4_ENV_REBUILD_RESULT_CORRECTION_20261223.md` · 13,926 B · `a5bc81b6aed584eb154eb78a603ba24b0a3ebb90945e2d6946702fb96951ce36` |
| 환경 | 재구축 venv (`R/venv` · `R/pytest_t`) + 옛 봉인 `NS` — 2b 한정 · 순서 3 전까지 (§208) |
| **실행 직전에 확인하는 네 식별** (고치지 않는다) | 게이트 `scripts/reil_c4a_env_gate.py` 21,268 B `ad0e38d5678067f71c7f3d9db4347ed9ecdc626483e4ba6a3686f3f1d4caa4f9` · 대조기 `scripts/reil_c4_env_reseal_check.py` 35,438 B `b7458055261fe0f67df9a95957dc30c85264abe73465f7bb027f57e59735e787` · `degradation-degeneracy/tools/env_profile.py` 22,333 B `83b0d8365d039d75050d087fe980ad7b64818686b699e5d06da1c0ad63148563` · 옛 봉인 `NS` 의 `MANIFEST.json` (아래) |
| 옛 봉인 `NS` | `reil_c6_rebuild_20261124/` · `MANIFEST.json` `44e7900e5ab280b9a1b2002f3c5c981c7c0e3141e92047bbdbcfdaae2ebcf39e` · `COBYQA_OPTIONS.json` 2,823 B `0317d11b240a948f86b75f049a75cef59a6673a7585fb32f8257901d99b9ee14` · `SOBOL_PHASE_A.json` 2,641 B `887654728fc3d58c4a7c596e3254560a2d48a07dca0e1a50d7d4da007e18cc52` |
| Phase A 배열 (실행기가 실제로 읽는 것) | `reil_c4_arrays_20261013/` · `MANIFEST.json` `861c33aceb40befd3f707f2aa0b53fe159031f75766e91fff765666254d8b06c` — npy 넷은 `NS` 의 것과 같은 sha256 |
| COBYQA 원문 (SciPy 1.17.1 · 재구축 venv) | 봉인에 적는 다섯: `main.py` `c33d0cda…` · `problem.py` `4a23e09a…` · `framework.py` `94878a0a…` · `settings.py` `a207e24a…` · `models.py` 50,694 B `2c63e4d2d7a8541b1edb96e421e3e494580e507a3add59db28b5e1e20c598520`. 더 읽은 것: `utils/math.py` `6de4fe4e…` · `optimize/_cobyqa_py.py` `ff37a382…` · `optimize/_minimize.py` `5afd3ecb…` — 이 셋의 바이트는 앞단 식별의 lock 이 설치 기록 (RECORD) 과의 대조로 지킨다 |
| 판정 규칙의 모형 · 칸 표 · 사실 표 (이 판의 근거 · 시험이 이 바이트를 맞춘 뒤 쓴다) | `evidence/reil_opts2_impl_request_v4_20261224/` 의 `judge_model_v4.py` 155,784 B `49b26a0b444c156092f5683a32f3fba61ce93be13f5b2b1e71b3a3524b39b39e` · `field_table_v4.py` 27,472 B `d91657c9471aae7f381f6d72a3472dc7712fec3d141f4d830f715ee15720ad81` · `FIELD_TABLE_v4.json` 274,435 B `5cf6bad42896f4b26131fb194b9f837299fb3677ca75837e3507c87ec6c19be2` · `facts_v4.py` 43,864 B `9a5823a0aacfe1fd2172a15ed970dc5c9ed185ec2514fc177e89697f1597c040` · `FACTS_v4.json` 183,949 B `b225ffceb0e388d2e9e7e15bff5168a376e7553236d4d0f21971fe9d66d67d8a` |
| 이력으로 두는 초안 | 판정기 v3 46,813 B `7ba6551e…` · 외곽 v3 42,583 B `609dbc46…` · 끝 기록기 v3 11,793 B `bfe8c3f3…` |

지금 바이트 (바꿀 실행 파일): `scripts/reil_c6_profile.py` 15,915 `408afc4b…` · `scripts/reil_c5_pilot.py` 47,164 `73bee8dc…` · `scripts/reil_c4_e3a.py` 32,311 `33b85537…` · `scripts/reil_c4_h.py` 72,864 `7c614cd1…` · `scripts/reil_c4_hb.py` 85,307 `8b847723…` · `scripts/reil_c4a_run.py` 137,867 `90319a15…` · `scripts/reil_c4a_launch.py` 74,614 `69f996ae…`.

지금 바이트 (바꿀 시험 파일): `tests/test_c4a_callcount.py` 55,035 `22dc3fd9…` · `tests/test_reil_c4a.py` 99,114 `1612e0bd…` · `tests/test_reil_c4_0b2.py` 55,375 `5bee843f…` · `tests/test_reil_c5_pilot.py` 24,574 `2375c41d…` · `tests/test_reil_c6_profile.py` 8,776 `628dc455…`.

## §3 지금 상태

### 3-1. 코드

- 옵션 상수는 `scripts/reil_c6_profile.py:32` 하나에서 나와 `reil_c5_pilot.py:54` → `reil_c4_h.py:74` 로 복사된다. 값만 바꾸면 옛 봉인을 쓰는 C5 · C4-E 경로까지 함께 바뀐다 — W2 (옛 세대 보존) 에 어긋난다.
- 실행기의 앞단 확인 (`reil_c4a_run.py:1730` → `reil_c4_e3a.py:431` → `reil_c5_pilot.py:658`) 은 옵션을 넘기지 않아 기본값 1.0 으로 봉인 표를 본다. 뒤쪽 대조 (`reil_c4a_run.py:1765–1771`) 만 바꾸면 새 봉인이 앞단에서 거부된다 (옵션 v2 문서 §5-1).
- 행에는 준 시작점 (`x0`) 만 있고 실제로 평가를 시작한 점은 없다. `STORE_A` · `END_RECORD` 에는 옵션이 적히지 않는다.
- 판정기 v3 는 실행기가 적은 셈 · 무결성 · 해시를 확인할 뿐, 행을 계획과 견주지 않는다.

### 3-2. 시작점의 계산 (v1 에서 한 것 · 그대로 유효)

`evidence/reil_opts2_impl_request_20261223/design_calc.py` 가 커밋된 파일만 읽어 §4-3 의 식을 계산한다 (표준 라이브러리 · venv 0). 출력은 같은 폴더의 `design_calc.out.txt` 다.

| 본 것 | 결과 |
|---|---|
| 봉인 시작점 (영역 상자마다 128) | r 1.0 → 서로 다른 시작점 59 · 안 옮긴 행 0 · 두 seed 에 같이 있는 점 23. **r 0.1 → 128 · 88 · 0** (두 상자 모두 — 옵션 v2 문서 §1 의 표와 같다) |
| r 0.1 에서 옮긴 좌표 | 상자마다 512 가운데 49 · 옮긴 거리 (정규화) 0.0011 – 0.0499 |
| 원 단위로 견주면 생기는 오탐 | 안 옮긴 좌표 926 (463 + 463) 가운데 21 (16 + 5) 이 되돌림 반올림으로 달라 보인다 (최대 5.55e-17) → 정규화 좌표에서 정한다 |
| 1 차원 정확한 유리수 격자 201 점 | r 0.1 에서 서로 다른 상 183 (r 1.0 이면 3) |
| 새 봉인의 바이트 | §4-2 의 사전 등록 값 |
| 행이 커지는 양 | `STORE_A` 약 2.94 MB · `ROWS_A` 약 2.79 MB (7,040 행) — `LIMITS_A` 의 새 산출 상한은 1 GiB |

### 3-3. v2 에서 더한 계산

`evidence/reil_opts2_impl_request_v2_20261223/design_calc_v2.py` · 출력 `design_calc_v2.out.txt` (같은 방식 · 커밋된 파일만 읽는다). 둘 다 COBYQA 를 부르지 않았다. 식이 실제 COBYQA 와 같은지는 T2 가 처음 확인한다.

| 본 것 | 결과 | 쓰는 곳 |
|---|---|---|
| 판정기의 계획 규칙 (§4-7) 을 2026-12-08 의 실제 실행 기록에 | unit 77 · wave 12 · 행 7,040 → 어긋남 0 | §4-7 |
| 그 기록을 일곱 가지로 바꿔 봄 | 새 규칙은 일곱 모두 거부 · v1 의 행 규칙은 다섯을 받아들임 (두 작업 · 두 unit · 두 행의 맞바꿈 등) | §4-7 |
| 두 파일의 행을 적힌 순서대로 견주면 | 정상 기록에서도 7,040 행 가운데 6,656 이 다름 — `STORE_A` 는 unit 의 이름순, `ROWS_A` 는 실행 순서다 | §4-7 |
| 그 실행에서 돌지 않은 unit 22 | J_Vs 전부이고 까닭은 모두 끝점 관문 · J_D 와 ρ 는 11 씩 모두 돎 · 행에서 다시 구한 `J0` 이 적힌 값과 22 모두 같음 | §4-7 의 2 |
| unit 을 '미실행' 으로 옮기고 나머지를 앞뒤가 맞게 다시 만든 기록 여섯 | 계획 규칙만으로는 여섯 모두 통과 · 미실행 규칙을 더하면 다섯을 거부 · 없던 전역 중지를 적고 그 뒤의 ρ 를 숨긴 것은 못 잡음 | §4-7 의 2 · §9 의 7 |
| 갈래 문턱 넷과 그 양옆 · 고정 폭 | 기대값 12 개 · 폭이 `tol` 과 같으면 고정이 아님 | T3 |
| `test_b0_1` 의 시작점 | `x_base` 의 넷째 값 0.09999999999999998 · 그 시험의 가짜 호출이 넘기는 값은 0.1 | §6-2 |
| `tests/test_c4a_callcount.py` 를 고친 뒤의 바이트 | 55,095 B · 고정 스크립트 204 B | §6-2 · §6-3 |
| 정확히 경계에 놓은 시작점 16 | '옮김' 0 · 정규화 값이 바뀌는 넷과 원 단위 값이 달라지는 넷은 서로 다른 집합 | §4-3 · §9 의 4 |
| 시험용 작은 unit 표 11 | 정상 실행 wave 4 · 행 1,280 (실행 순서 ≠ 이름순) · 둘째 ρ 에서 끊긴 실행 wave 3 · 행 1,152. 분모가 없어 ρ 하나를 건너뛴 정상 실행과 시간이 모자라 마지막 wave 를 시작하지 않은 정상 실행도 미실행 규칙이 받아들임 | T5 |
| 시험 이름 수 | 2026-12-08 의 목록 352 · C5 · C6 파일을 더해 415 · M3 에 쓰는 옛 파일 다섯 239 | §6-3 · §7-1 |

### 3-4. v4 의 계산 — 사실마다 적힌 자리를 모두 세고, 일부만 바꾼 기록을 넣어 본 것 (AG3)

근거 폴더 `evidence/reil_opts2_impl_request_v4_20261224/` 의 도구 여섯이다 (표준 라이브러리 · 커밋된 파일만 읽음 · 실행기와 판정기의 코드를 부르지 않음). §4-7 의 규칙을 그대로 옮긴 **모형** 이고 판정기 v4 가 아니다. 기록의 꼴은 2026-12-08 실행 기록의 것이고, 값은 봉인 시작점으로 만든 가짜다. v3 의 모형과 칸 표는 이력으로 두고, 이 판의 수는 거기서 가져오지 않는다. 출력은 같은 폴더의 `*.out.txt` 다.

**기록을 짓는 함수가 실행기와 같은가**

| 본 것 | 결과 | 도구 |
|---|---|---|
| 2026-12-08 실행의 행과 감시 줄 (비용 규칙의 기록과 wave 뒤의 용량 재측정 포함) 을 넣고, 거기서 계산되는 것을 모두 다시 지어 원본과 견줌 | 기록 열다섯이 모두 정본 글자까지 같음. 계산과 관계없는 칸 (경로 · 명령줄 · 환경의 식별 등) 은 원본에서 옮겼으므로 이 비교의 근거가 아니다 | `judge_model_v4.py` E |
| 전체 크기 합성 기록 (오류로 끝난 행도 있는 것) 의 칸 1,579 와 실제 기록의 칸 | 합성에만 있는 것 111 은 모두 2b 가 더하는 칸이고, 실제에만 있는 것 2 는 그 실행에서 난 경고의 글이다 | `field_table_v4.py --shape` |

**정상을 거부하지 않는가**

| 본 것 | 결과 | 도구 |
|---|---|---|
| 정상 기록 39 (드물지만 있을 수 있는 중지와, 유효하지 않은 실행의 앞뒤가 맞는 기록까지) | 두 항목 모두 참 | `judge_model_v4.py` A |
| unit 77 · 작업 7,040 의 전체 크기 합성 기록 셋 (끝까지 돎 · 행 9 의 ρ 에서 멈춤 · 행 10 의 ρ 를 건너뜀) | 두 항목 모두 참 · 대조한 시작점 7,040 · 6,790 · 6,912 | 〃 D |
| 2026-12-08 실행의 행 7,040 에 2b 가 더하는 칸을 계산해 채우고 새 봉인의 값으로 지은 기록 | 두 항목 모두 참 · 관측 일치 7,040 | 〃 F |
| 무작위로 만든 정상 실행 600 (멈추지 않은 것과 멈춘 꼴 13 · 작업자마다 다른 진도 · 평가가 없거나 오류로 끝난 행 · 건너뛴 ρ — 행 637,440) | 두 항목 모두 참 · 잘못 거부 0 | `random_runs_v4.py` A |

**바꾼 기록을 거부하는가**

| 본 것 | 결과 | 도구 |
|---|---|---|
| **갈리는 사실 102** — 그 사실 하나만 다르고 둘 다 앞뒤가 맞는 두 기록을 만든다. 두 기록에서 다른 칸이 곧 그 사실이 적힌 자리다. 자리를 하나씩 다른 쪽 값으로 바꾼 기록 3,836 과, 여럿을 묶어 바꾼 기록 5,482 (같은 기록은 한 번만 셈) | 모두 거부 — 받아들인 것 0 | `facts_v4.py` 가 |
| **고정한 사실 57** — 맞는 값이 하나뿐인 것. 자리를 하나씩 바꾼 기록 734, 여럿을 묶어 바꾼 기록 2,084, 모두 함께 바꾼 기록 57 | 모두 거부 — 적힌 자리를 모두 함께 바꾼 것까지 | 〃 나 |
| **그 목록이 빠짐없는가** — 한 칸만 바꿔도 거부되는 칸 1,335 가지 (아래 칸 표) 를 위의 사실들과 맞춰 봄 | 어느 사실에도 들지 않은 칸 0 | 〃 다 |
| 거부 경우 146 (폴더로도 보는 40 · 함수를 바로 부르는 49 · 이 판에서 더한 57) | 모두 적힌 항목 · 번호 · 이름에서 걸림. v3 의 규칙이 받아들이던 반례 (표 3 – 10) 가 들어 있다 | `judge_model_v4.py` B |
| 파일 열다섯을 하나씩 다섯 가지 (없음 · `{}` · `[]` · 글자 · 0) 로 바꾼 75 | 그 파일을 읽는 항목만 거짓 · 예외로 끝나는 것 0 | 〃 B 의 끝 |
| 열다섯 기록의 칸 1,673 가지를 하나씩 바꿈 (값 · 형 · 빠짐 · 처음과 마지막 자리 · 바꾼 기록 6,889) | 거부 5,424. 칸으로 세면 셋 다 거부 1,259 · 일부만 거부 76 · 보지 않음 338. 뒤의 둘은 까닭 19 가지로 모두 설명된다 (보지 않는 칸에 쓰는 것 10 · 일부만 보는 칸에 쓰는 것 15 · 겹침 6) | `field_table_v4.py` |
| 무작위 정상 실행마다 변조 하나 (사본끼리 맞춰 바꾼 35 종류 · 기록 600) | 적힌 항목이 모두 거짓 · 놓침 0 | `random_runs_v4.py` B |
| 사실 하나만 다른 무작위 실행 두 개의 칸을 섞은 기록 847 | 모두 거부 | 〃 C |

**확인이 모두 쓰이는가**

| 본 것 | 결과 | 도구 |
|---|---|---|
| 확인 334 를 하나씩 뺀 모형 | 거부 경우 146 이 알아채는 것 113 · 칸 표가 더 알아채는 것 196 · 사실 표가 더 알아채는 것 13. 남은 12 는 다른 확인과 겹친다 (§9 의 13) | `field_table_v4.py --checks` |
| 일부러 틀리게 쓴 모형 넷 (A2 의 예측에 A0 의 상자 · 행 번호를 한 글자로 읽음 · 인계 목록을 수의 차례로 · 중지 뒤인지를 글자 차례로) | 줄인 unit 표의 시험 185 는 넷 모두 통과시키고, 전체 크기의 정상 기록은 넷 모두 거부한다. 그래서 전체 크기의 시험을 더한다 | `judge_model_v4.py` D |

## §4 설계

### 4-1. 옵션 세대

`scripts/reil_c6_profile.py` 에 이름과 표를 더한다. 지금의 `COBYQA_OPTIONS` (1.0) 는 글자까지 그대로 두고 옛 세대로 쓴다.

```python
OPTS_V1, OPTS_V2 = "cobyqa-opts-v1", "cobyqa-opts-v2"
GENERATIONS = {
    OPTS_V1: {"options": COBYQA_OPTIONS, "impl": ("main.py", "problem.py", "framework.py", "settings.py")},
    OPTS_V2: {"options": dict(COBYQA_OPTIONS, initial_tr_radius=0.1),
              "impl": ("main.py", "problem.py", "framework.py", "settings.py", "models.py")},
}
```

- `cobyqa_options(gen=OPTS_V1)` · `emit(out, gen=OPTS_V1)` · `check(sealed, gen=OPTS_V1)`. 모르는 이름은 거부한다. `cobyqa_options` 의 합성 호출 (:171) 에도 그 세대의 옵션을 넘긴다 — 이 호출의 옵션은 봉인 파일에 적히지 않으므로 옛 값이 남아도 봉인 바이트로는 드러나지 않는다. 그래서 시험이 넘긴 인자를 가로채 본다 (T6).
- 명령줄: `emit` · `check` 는 지금처럼 옛 세대다. `emit-v2` · `check-v2` 를 더한다. 세대를 잘못 고르면 바이트가 달라져 `check` 가 실패한다.
- 세대 이름은 봉인 파일 안에 적지 않는다. 적으면 W1 (나) 의 '의도한 차이' 가 하나 더 생긴다. 봉인이 어느 세대인지는 봉인 표의 `initial_tr_radius` 와 구현 파일 이름 (4 · 5) 으로 정해진다.

### 4-2. 후보 봉인과 사전 등록

- 폴더 `reil_c6_opts2_20261223/` — 파일 11 (MANIFEST 와 그 항목 10). README 는 넣지 않는다. `emit-v2` 가 한 번에 만들고, 그 뒤 고치지 않는다. 이름의 날짜는 요청서 v1 · v2 의 날짜다 (실제로 만든 때는 기록에 적는다). 새 파일 이름은 모두 이 규칙이고, 요청서의 판이 올라가도 그대로 쓴다.
- **사전 등록한 바이트** (옛 봉인에서 의도한 차이만 바꿔 만든 것 · 원문은 `evidence/reil_opts2_impl_request_20261223/expected_v2_*.json` · v1 과 같은 값이고 두 창이 따로 만들어 같은 바이트를 얻었다):

  | 파일 | 크기 | sha256 |
  |---|---|---|
  | `COBYQA_OPTIONS.json` | 2,924 B | `c678341e71db1818379304dbc0fde9e517643f9e4dddf97ebd48f3188478acff` |
  | `MANIFEST.json` | 954 B | `dc4a6d04b23ea839d8a11080299811cdc0920ceacd67f72b1155c5128138d473` |
  | 나머지 9 | — | `NS` 와 같은 바이트 |

- `emit-v2` 가 낸 바이트가 하나라도 다르면 멈춘다. 등록 값을 결과에 맞춰 고치지 않는다. 이 값은 합성 호출의 기록 칸 (`synthetic_call` — 성공 여부 · 0.3 에서 1e-6 안인지 · 경고) 이 옛 봉인과 같다는 **예상** 위에 있다. 실제로 불러 본 적은 없다.
- **차이표 (W1 (나)):** `W1_DIFF.json` 에 11 파일의 두 sha256 과, 다른 두 파일의 칸별 차이를 적는다. 있어도 되는 차이는 셋뿐이다 — `options.initial_tr_radius.planned` ("1.0" → "0.1") · 구현 파일 `scipy/_lib/cobyqa/models.py` 한 줄 추가 · MANIFEST 의 `COBYQA_OPTIONS.json` 항목.
- '후보' 의 뜻: 순서 3 에서 새 `check` · 새 이름의 게이트 · 소스 목록 봉인을 거쳐 최종 봉인으로 받아들이기 전까지는 Phase A v2 에 쓰지 않는다. 같은 폴더를 받아들이므로, 시험을 통과한 코드의 상수를 순서 3 에서 다시 고칠 필요가 없다 (`AD1`).

### 4-3. 실제 시작점의 예측

`scripts/reil_c4_h.py` 에 순수 파이썬 함수 둘을 더한다. COBYQA 는 아래 계산을 넘파이의 따로 떨어진 원소별 연산으로 하므로, 같은 순서의 파이썬 `float` 계산이 같은 값을 낸다. 두 창이 식과 연산 순서를 원문과 대조해 맞다고 했다 (표 2). 실제 실행에서 같은지는 T2 가 본다.

| 순서 | COBYQA 원문 | 식 (좌표마다) |
|---|---|---|
| ① 고정 좌표 | `problem.py` :689–701 · `utils/math.py` :28–33 | `tol = 10.0 * EPS * max(n, 1.0) * max(1, 경계의 최대 절댓값)` (`EPS` = 2⁻⁵²) · 폭이 `tol` 보다 **작으면** 고정 · 값 = 중앙을 경계 안으로 자른 것 |
| ② 투영 | :703–710 | `x = min(max(x0, lo), hi)` |
| ③ 정규화 | :728–760 | `f = 0.5*(hi-lo)` · `s = 0.5*(hi+lo)` · `z0 = (x-s)/f` · 경계는 정확히 ∓1 |
| ④ 반경 자르기 | `models.py` :33–43 | `r = min(initial_tr_radius, 1.0)` |
| ⑤ 옮김 | :45–67 | 아래 `shift_one` — 네 갈래를 위에서부터 차례로 |
| ⑥ 되돌림 | `problem.py` :1144–1150 | `x_base = min(max((zb + 0.0)*f + s, lo), hi)` |

```python
def shift_one(z, r, low=-1, high=1):          # float 와 Fraction 에 같은 식
    h = r / 2
    if z <= low + h:
        z = low
    if low + h < z <= low + r:
        z = min(low + r, high)
    if z >= high - h:
        z = high
    if high - r <= z < high - h:
        z = max(high - r, low)
    return z
```

- `predict_start(x0, lo, hi, *, radius, scale)` 는 `x_base` · `start_moved` · `start_moved_any` · `start_fixed` · `start_projected` 를 돌려준다. 전체 식은 `design_calc.py` 의 같은 이름 함수다.
- **전제:** SciPy 는 두 반경을 함께 받아 첫 반경이 마지막 반경보다 작으면 거부한다 (`main.py` :983–988). 두 세대 모두 첫 반경 (1.0 · 0.1) 이 마지막 반경 (1e-6) 보다 크므로 걸리지 않는다. 함수의 설명 글에 이 전제를 적는다.
- **'옮김' 의 뜻:** 정규화 좌표에서 `zb != z0` 이면 옮김이다. **한 가지만 예외다** — 투영한 시작점이 원 단위로 정확히 경계값이고 COBYQA 도 그 경계로 놓은 좌표는 옮김이 아니다. 옵션 v2 문서 §3-2 의 글자 그대로면 경계점 16 가운데 넷이 옮김으로 적혀 같은 문서 §7 T8 (정확 경계는 False) 과 어긋난다. 새 허용 오차는 두지 않는다 (`AD3`).
- **경계 바로 옆의 값:** A0 의 첫 좌표 0.6000000000000001 은 정규화 값이 −0.9999999999999998 이라 '옮김' 으로 적히지만 되돌린 값은 준 값 그대로다. 넷째 좌표 5e-324 는 정규화 값이 이미 −1.0 이라 '옮김' 이 아니고 되돌린 값은 0.0 이다. 어느 쪽도 규칙을 바꿀 까닭이 아니다 — '옮김' 은 원 단위 값이 아니라 정규화 좌표로 정한다.
- **미지원으로 멈추는 것** (`ValueError` → 구조 중지 · 값을 바꿔 계속하지 않는다): 모든 좌표가 고정 · `scale` 이 True 가 아님 · 경계나 시작점이 유한하지 않거나 뒤집힘 · 반경이 유한한 양의 실수가 아님 · 차원 불일치. 일부 좌표만 고정인 경우는 위 식으로 정확히 다룬다. 지금 Phase A 에는 고정 좌표가 없다.

### 4-4. 행에 더하는 칸

`_run_local` (`reil_c4_h.py:807` — Phase A · B 공통) 이 모든 행에 적는다. 좌표의 순서와 단위는 `fun` 이 받는 자유 변수 벡터와 같다 (원 단위). 앞의 둘이 관측이고 뒤의 다섯이 예측이다.

| 칸 | 값 |
|---|---|
| `x_first` | `fun` 의 첫 호출 인자의 복사. 한 번도 불리지 않으면 `null` |
| `x_first_note` | 관측했으면 `null` · 아니면 까닭 (문자열) |
| `x_base` | 실행 전 예측 (§4-3) |
| `start_moved` · `start_moved_any` | 좌표마다의 참 / 거짓 · 하나라도 참인가 |
| `start_fixed` | COBYQA 가 고정으로 빼는 좌표의 번호 |
| `start_projected` | 경계 밖이라 투영된 좌표의 번호 |

적는 순서를 코드로 정한다 (지금의 :820–:833 자리 — `...` 과 "지금 그대로" 는 바꾸지 않는 부분이다).

```python
acc["row"] = row
row.update(x_first=None, x_first_note="fun 이 한 번도 불리지 않았다")
opts = dict(ctx["options"])                       # 예측보다 먼저 읽는다
row["options_received"] = {k: repr(v) for k, v in sorted(opts.items())}
row.update(predict_start(prob["x0"], prob["lo"], prob["hi"], radius=opts["initial_tr_radius"], scale=opts["scale"]))
...
seen = {"first": False}                           # 첫 호출의 전용 표지 — 평가 수와 따로 둔다

def fun(x):
    if not seen["first"]:
        seen["first"] = True
        row["x_first"] = [float(v) for v in x]    # 복사 — 뒤에 같은 버퍼가 바뀌어도 그대로다
        row["x_first_note"] = None
    count["n"] += 1                               # 여기부터 지금 그대로
```

- 첫 인자는 평가 수 세기 · 진행 통지 · 변수 복원 · 평가보다 먼저 적는다. 그래서 첫 호출이 오류로 끝난 행, 첫 진행 통지가 실패한 경우, 구조 중지의 부분 기록 (`_partial`) 에도 남는다.
- `predict_start` 의 `ValueError` 를 감싸는 코드는 더하지 않는다. 바깥의 `run_local` (:881) 이 이미 우리 코드의 예외를 구조 중지로 바꾼다. 그 동작을 시험으로 고정한다 (T7).
- `_run_local` 은 **적기만 한다.** 예측과 관측이 달라도 그 자리에서 멈추지 않는다 (판정은 §4-5 · §4-7).
- Phase B 의 증인 자르기 (`clip`) · 중복 대체 (`replaced`) 는 지금처럼 `reil_c4_hb.py` 의 자기 칸에 남고, 위 칸과 섞지 않는다.

### 4-5. 실행기 `reil_c4a_run.py`

- **봉인:** `SEAL` · `SEAL_MANIFEST_SHA256` (:83–84) 을 §4-2 의 폴더와 등록 값으로 바꾼다. 세대를 고르는 인자는 두지 않는다. v1 의 재현은 v1 의 커밋에서 한다.
- **옵션 확인을 함수로:** 지금 `prepare_a` 안에 있는 뒤쪽 대조 (:1764–1774) 를 `options_meta_a(seal, options, gen)` 로 떼어 낸다. 아래가 모두 맞으면 `{"generation", "sealed_sha256", "seal_manifest_sha256", "passed"}` 를 돌려주고, 하나라도 아니면 `C4AStop` 이다 (시작 전이면 시작하지 않는다).
  - `gen` 이 등록된 세대이고 `options` 가 그 세대의 표와 같다 (이름 여덟 · `repr` 값).
  - 봉인 표의 `accepted` 와 `all_documented` 가 True 이고 `c5.check_options` 의 문제가 0 이다.
  - 구현 파일 이름 집합이 그 세대의 것과 같다.
  - 읽은 `COBYQA_OPTIONS.json` 의 sha256 이 그 봉인 MANIFEST 의 항목과 같다.
- **적는 곳 셋:** `HEADER.options` (+ `maxfev`) · `STORE_A` 맨 위의 `options` · `END_RECORD.options`. `prepare_a` 는 준비 결과에 시작 값 (`options_meta`) 과, 끝에서 봉인 파일과 실제 옵션으로 다시 만드는 함수 (`options_now`) 를 넣는다. 스키마 이름은 `reil-c4a-store-a-v2` · `reil-c4a-end-record-v2` 로 바꾼다. `STORE_A_KEYS` (:113) 는 그대로다 — `options` 는 `row_integrity` 처럼 게시할 때 더하는 칸이다. `HEADER.implementation_basis` 는 지금의 `path` · `note` 를 두고 `opts_path` (승인된 판의 이 요청서) 를 더한다.
- **끝의 다시 읽기 (`_finish_a` :1813–):** `options_now()` 를 바로 위의 `rehash` (:1834–1837) 처럼 예외를 잡아 부른다. 읽지 못했거나 · 시작 값과 다르거나 · 시작 값이 없으면 `pre_v` (:1844) 가 false 이고 까닭을 적는다. `STORE_A.options` 에는 시작 값, `END_RECORD.options` 에는 다시 만든 값 (못 읽었으면 `null`), `END_RECORD.options_error` 에는 오류 글 (없으면 `null`) 을 적는다. 예외가 기록 자체를 막지 않는다.
- `publish_store_a(..., options=...)` 는 필수 인자다. `load_store_a` 는 sha256 이 맞아도 스키마가 v2 가 아니면 거부한다 (v1 `STORE_A` `9d05499e…` 포함).
- **감시 반환의 확인 (P3 · :1197–) 에 넷을 더함:** 감시가 돌려준 `structural[]` 와 행의 `structural_partial` 을 양쪽에서 맞춘다. 하나라도 걸리면 P3 실패다 (지금 규칙대로 유효성 false).

  | 항목 이름 | 조건 |
  |---|---|
  | `partial_entry` | `structural` 이 목록이 아님 · 항목이 dict 가 아님 · 항목의 작업 번호가 `bool` 이 아닌 `int` 도 `null` 도 아님 (칸이 없는 것 포함) · 그 wave 의 계획에 없는 작업 · 번호가 있는데 `partial` 이 dict 가 아님 · 번호가 `null` 인데 아래의 두 꼴이 아니거나 `partial` 칸이 있음 |
  | `partial_pair` | 그 작업의 행이 `STARTED_INTERRUPTED` 가 아님 · 행의 `structural_partial` 이 없거나 정본 글자가 다름 · 부분 기록이 있는 행에 항목이 정확히 하나가 아님 (없음 · 겹침) |
  | `partial_identity` | 부분 기록 안쪽의 신원 아홉 (`task_id` · `run_id` · `unit` · `objective` · `region` · `row` · `seed` · `x0` · `worker`) 이 그 작업의 계획과 다름 |
  | `partial_eval_bound` | 그 행의 `n_eval_observed` 가 "≥ N · 미확인" 꼴이 아님 · 부분 기록의 `n_eval` (없으면 0) 이 `bool` 이 아닌 `int` 가 아님 · 그 값이 N 보다 작음 |

  - 번호가 `null` 인 항목은 작업에 매이지 않은 사건이다. 감시 모듈이 만드는 자리는 둘뿐이고, 그 두 꼴만 받는다: 작업자 자체의 예외 (`origin` "worker" · `stage` 칸 없음 — `reil_c4_monitor.py:189`) 와 비용 규칙의 예외 (`origin` "ours" · `stage` "stop_rule" — :232). 둘 다 `partial` 칸이 없다. 최적화 중에 난 사건은 늘 작업 번호와 부분 기록을 함께 보낸다 (:184). 0 은 작업 번호다 — '번호 없음' 과 가른다.
  - **이 넷은 예외를 내지 않는다.** 꼴이 달라 읽을 수 없는 값도 위 이름의 P3 실패로 적는다. 지금 P3 의 자리는 예외를 잡지 않으므로, 예외가 나면 실행이 멈추고 그 wave 의 감시 줄이 남지 않는다 (표 11).
  - 평가 수는 하한 이상이면 된다. 같기를 요구하지 않는다 — 첫 통지가 실패하면 감시가 본 하한이 실제보다 작다.
  - **정본 글자** = `json.dumps(값, ensure_ascii=False, sort_keys=True)` (실행기의 `_canon` :248). 1 과 true, 1 과 1.0 을 가르고 NaN 은 NaN 과 같다. 사본끼리의 비교는 여기와 판정기 모두 이것으로 한다. 예측과 첫 인자의 값 비교만 `==` 다.
- **행 무결성** (`_completed_errors` :1327 · `row_integrity_a` :1367) 에 아래를 더한다. 하나라도 걸리면 지금 규칙대로 실행 전체의 유효성이 false 다 (W3). 보는 대상은 완료 행 (`COMPLETED`) 과, 작업자가 돌려준 부분 기록 (`structural_partial`) 이다.

  | 종류 | 조건 |
  |---|---|
  | `start_mismatch` | 다섯 칸 가운데 없는 것 · 형이 다른 것이 있음 · 계획의 `x0` 와 영역 상자로 다시 계산한 값과 다름 · `x_first` ≠ `x_base` (정확 일치) |
  | `start_unobserved` | 평가 수 1 이상인데 `x_first` 가 없음 · 길이가 다름 · 유한하지 않음 · 까닭이 `null` 이 아님 / 평가 수 0 (또는 없음) 인데 `x_first` 가 있거나 비어 있지 않은 까닭 문자열이 없음 |
  | `options_mismatch` | `options_received` ≠ 세대의 옵션 값 |

  - **형:** 좌표 값은 `float`, 이동 표지는 `bool`, 좌표 번호는 `bool` 이 아닌 `int` 여야 한다. `True` 를 1.0 으로, 1 을 참으로 받지 않는다. 부분 기록이 dict 가 아니어도 거부한다. 값의 비교는 `==` 다 (0.0 과 −0.0 은 같게 본다).
  - **세는 수:** unit 마다 여섯을 적는다 — `checked` (예측과 맞는 완료 행) · `observed` (그 가운데 첫 인자까지 맞는 것) · `unobserved` (그 가운데 평가 수 0 인 것) · `partials` (돌려받은 부분 기록) · `partials_unobserved` (그 가운데 평가 수 0 인 것) · `not_returned` (부분 기록이 없는 중단 행). 자리는 `ROW_INTEGRITY_A.units[<unit>].start` 이고, `STORE_A.row_integrity` 에 같은 사본이 있다. 위 세 종류에 걸린 행은 여섯 수에 넣지 않고 오류로 적는다. 판정기가 행에서 다시 세어 견준다 (§4-7 의 11).
    정당한 미관측 (평가 수 0) 은 오류가 아니지만 일치로 세지 않는다. 127 행이 일치하고 한 행이 미관측인 unit 은 지금처럼 인계할 수 있다.
  - **예외는 하나다 (`AD5`):** 시작했지만 부분 기록이 돌아오지 않은 중단 행은 볼 값이 없으므로 '돌려받지 못함' 으로 센다. 그 unit 은 미완이라 인계되지 않는다.
  - 옵션 v2 문서 §3-3 의 '정확 일치할 수 없는 곳만 1e-12' 는 쓰지 않는다. 같은 연산 순서로 계산하므로 그런 곳이 없다고 본다. T2 가 하나라도 다르면 오차를 두지 않고 멈춰 알린다.

### 4-6. 앞단 식별

- `c5.env_identity(*, venv, options, sealed=SEALED, impl=None, impl_root=None)` — `options` 의 기본값을 없앤다. 빠뜨리면 `TypeError` 다. `impl` 이 오면 봉인에 적힌 구현 파일 이름 집합이 그것과 같은지도 본다. 봉인 표의 `accepted` 가 True 가 아니면 문제로 적는다 (지금 대조는 이 표지를 보지 않는다 · 커밋된 C6 봉인 넷은 모두 True 다).
- `e3a.identity(*, venv, seal, manifest_sha256, gen=None, env_identity=None)`
  - `gen` 이 없으면 옛 세대의 옵션 (`c5.OPTIONS`) 을 **적어서** 넘긴다. 지금 기본값으로 들어가던 것과 같은 값이고, C4-E 실행기 (`reil_c4e_run.py`) 의 바이트를 고치지 않아도 된다. 식별 함수를 가짜로 바꾸는 기존 시험은 모두 `**kw` 로 받으므로 인자가 하나 늘어도 그대로다.
  - `gen` 이 오면 그 세대의 옵션과 구현 파일 이름을 넘기고, 결과에 `options_generation` 을 적는다. 이 경우 `full_c6_check` 는 "CREDITED…" 가 아니라 `NOT_RUN` 이다 — 옛 봉인의 `check` 인정을 새 옵션으로 옮기지 않는다 (§208).
  - 모르는 `gen` 은 `env_identity` 를 부르기 전에 거부한다 (`ok` false 와 까닭).
- `prepare_a` (:1730) · `h.dryrun` (:1144) · `hb.dryrun_b` (:1422) 는 `gen=h.OPTIONS_GEN` 을 넘긴다. 빠뜨리면 새 봉인이 거부된다 (T6).

### 4-7. 판정기 v4

`docs/REIL_C4A_JUDGE_DRAFT_v4_20261223.py.txt` — v3 초안에 항목 둘을 더한 새 파일이다. `PHASE_A_ITEMS` 의 목록은 14 → 16 이다. 실제로 내는 `phase_a.` 항목은 목록 밖의 `phase_a.frame` (v3 :323 — 소스 목록과 사본의 확인) 을 더해 15 → 17 이다. 새 둘도 `execution_validity` 에 들어간다. 표준 라이브러리만 쓰고, 실행기의 함수를 가져다 쓰지 않는다 (npy 읽기 · 계획 · §4-3 의 식을 따로 쓴다). v3 는 이력으로 남긴다.

- **자신의 파일 이름 목록:** `FRAME_RELPATHS` · `FRAME_COPIES` (v3 :94–98) 의 외곽과 판정기 이름을 v4 로 바꾼다. 끝 기록기는 v3 그대로다. v3 이름이 남으면 정상 실행에서 `phase_a.frame` 이 거짓이 된다.
- **판정기에 글자로 적어 두는 것** (실행기나 기록에서 가져오지 않는다): 후보 봉인의 경로 · MANIFEST sha256 · 옵션 표 sha256, 배열 폴더의 경로 · MANIFEST sha256, unit 이름 77 과 그 순서, 영역마다 쓰는 상자의 이름, 옵션 여덟의 `repr` 값 (`initial_tr_radius` "0.1"), 비용 규칙의 `maxfev` 2000, 구현 파일 이름 다섯, 시작점 계산에 쓸 반경 0.1 과 `scale` True. 이 판에서 더한 것 — 실행기의 한도와 시간 (`TIMES_S` :66 의 일곱 · `LIMITS_A` :71 의 여섯 · unit 900 s · wave 를 부르는 남은 시간 60 s · 작업자 4), 감시 줄 · 완료 행 · 끝나지 않은 행의 칸 이름, 최적화기가 끝났을 때의 `status` 셋과 그 글, `maxiter` 4000, 감시와 실행기가 중지의 까닭을 적을 때 쓰는 글의 틀.
- **읽기와 확인을 나눈다.** 확인은 파일을 열지 않는 함수 둘 — `check_start_match(rec)` · `check_options_binding(rec)` — 이 한다. `rec` 은 읽어 둔 것의 dict 다: 기록 열다섯과 재료 `mat` (`seal_sha` · `seal` · `opt_sha` · `opt` · `box_sha` · `box` · `arr_sha` · `arr` · `npy_sha` · `npy` · `rec_sha` · `store_bytes` — 끝의 둘은 읽은 기록들의 sha256 과 `STORE_A.json` 의 크기다).

  | 이름 | 파일 (증거 폴더에서) | 쓴 쪽 |
  |---|---|---|
  | `STORE_A` · `ROWS_A` · `SUPERVISOR_A` (줄의 목록) · `HEADER` · `IDENTITY` · `COUNTS` · `ROW_INTEGRITY_A` · `WARNINGS` · `RULE_A` · `RESOURCES` · `OPERATION` · `END_RECORD` | `run/` 의 같은 이름 열둘 | 실행기 |
  | `RUN_A` | `07_phase_a.stdout.log` 의 마지막 줄 (run-a 가 낸 요약) | 실행기 |
  | `PRECHECK` · `META` | `07_phase_a.precheck.json` · `07_phase_a.meta.json` | launcher |

  - 시작점 항목은 열다섯과 `mat` 을 모두 읽는다. 옵션 항목은 `mat` 과 일곱 (`STORE_A` · `HEADER` · `IDENTITY` · `END_RECORD` · `RULE_A` · `META` · `PRECHECK`) 을 읽는다.
  - 돌려주는 것은 `{"ok", "failed_rule", "failed_check", "reason", "counts"}` 다. 확인마다 아래의 번호와 이름이 있다. 번호 순서로 보고, 같은 번호 안의 차례는 모형을 따른다. 처음 어긋난 확인의 번호 · 이름 · 까닭 한 줄 (이름 하나가 여러 자리를 보면 그 자리도) 을 적고, 모두 맞으면 셋은 `null` 이다.
  - 확인 도중의 예외도 그 번호의 거짓이다 (이름 `unreadable`). 파일이 없거나 JSON 으로 읽히지 않으면 `rec` 에 넣지 않고, 그 파일을 쓰는 항목이 번호 1 의 `unreadable` 이다. 예외는 하나다 — wave 가 0 인 실행에서는 실행기가 `SUPERVISOR_A.jsonl` 을 만들지 않는다 (`reil_c4a_run.py:1891`). 그래서 `END_RECORD.waves` 가 0 일 때 그 파일이 없으면 빈 목록으로 읽는다 (v3 :477–488 이 이미 그렇게 읽는다). 어떤 기록에서도 판정기가 예외로 끝나지 않는다.
  - 이름과 차례의 정본은 근거 폴더의 `judge_model_v4.py` 의 두 함수 `start_match` · `options_binding` 과, 앞의 것이 부르는 `line_copies` (9) · `stage_copies` (10) · `count_copies` (11) · `validity_copies` (12) 다 (§2 의 바이트).

**`phase_a.start_match`** — 아래 열둘이 모두 맞아야 참이다. 1 – 8 은 계획 · 시작점 · 인계를 원본 (재료 · 행 · 감시 줄) 에서 다시 구해 견주고, 9 – 12 는 그 원본에서 계산되는 값이 다른 파일에도 그대로 적혀 있는지 본다.

1. **재료의 바이트.**
   - `seal_manifest` · `arrays_manifest` — 후보 봉인과 배열 폴더의 `MANIFEST.json` 이 적어 둔 sha256 과 같다.
   - `box_file` — `SOBOL_PHASE_A.json` 이 봉인 MANIFEST 의 항목과 같다. `npy_files` — npy 넷이 두 MANIFEST 의 항목, `SOBOL_PHASE_A.json` 의 `npy_sha256` 과 같다. 상자는 그 파일에서, 시작점은 배열 폴더의 npy 에서 읽는다.
   - `record_files` — 지금 읽은 기록 열 (`run/` 의 열둘에서 `SUPERVISOR_A` 와 `END_RECORD` 를 뺀 것) 의 sha256 이 `END_RECORD.records_before_end.files` 에 적힌 값과 같고, `END_RECORD.json` 의 sha256 이 `RUN_A.record.files` 에 적힌 값과 같다. `SUPERVISOR_A.jsonl` 의 sha256 은 어디에도 적히지 않는다 — 그 내용을 4 · 7 · 9 가 행과 다른 기록에 견준다.
2. **미실행 규칙 · 중지 · ρ.** 계획은 돌지 않은 unit 을 빼고 만들어지므로 그것부터 본다. 이 단계의 입력은 바이트가 고정되어 있어 자료 관문의 결과도 정해져 있다 (§3-3).
   - `waves_zero` — `END_RECORD.waves` 가 0 이면 `prep_exceeded` 가 true 이고 (준비가 마감을 넘김) `planned_units` · `not_run` · 행 · 분모 · `next_task_id` · 감시 줄 · 인계가 모두 비어 있고, 실행기가 wave 를 부른 수 셋도 0 이고 `runner.persistent_stop` 은 `null` 이어야 한다. 그러면 3 – 8 을 건너뛰고, 9 – 12 를 빈 계획으로 본 뒤 `counts` 에 '볼 행 없음' 을 적는다 — 그 실행은 계획 unit 이 빠져 있어 `phase_a.counts` 가 이미 거짓이다. 0 이 아니면 `prep_exceeded` 는 false 다.
   - `planned_units` — `STORE_A.planned_units` 가 판정기에 적힌 77 이름과 순서까지 같다.
   - `stop` — 전역 중지 (`global_stop_returned`) 는 마지막 감시 줄에만 있다 (중지 뒤에는 wave 를 더 부르지 않는다 — `reil_c4_hb.py` 의 `stage_a` · `rho_wave`). 마지막 줄의 값은 `END_RECORD.runner.persistent_stop` 과 같다. 부른 줄에서는 감시 자신의 중지 (`global_stop`) 가 있으면 그것과 같고, 그것도 없고 사후 검사의 실패 (`post_checks`) 도 없을 때만 `null` 이다.
   - `not_run_reason` — 미실행 목록의 이름은 모두 표 안에 있다. J_Vs 는 모두 미실행이고 까닭은 `NOT_RUN:ENDPOINT_GATE` 다. J_V 와 J_D 는 미실행일 수 없다. ρ 의 까닭은 `NOT_RUN:RHO_PRECONDITION` 뿐이다.
   - `valid_value` — 증인이 `valid` 인 완료 행은 `value` 가 유한한 수다. ρ 는 두 성분 (`components.J_V` · `components.J_D`) 도 유한하다 (표 8).
   - `rho_not_run_without_cause` · `rho_run_without_precondition` — ρ 마다 앞 조건을 다시 본다. 막는 것은 셋이다: 그 ρ 보다 앞 차례의 wave 가 전역 중지로 끝남 · 같은 행의 J_V A0 나 J_D A0 가 128 행 완료가 아님 · 그 둘의 행에서 다시 구한 `J0` (증인이 `valid` 인 행의 `value` 최소) 가 없거나 유한한 양수가 아님. 안 돈 ρ 에는 이 가운데 하나가 있어야 하고, 돈 ρ 에는 하나도 없어야 한다. 앞 차례인지는 unit 표의 순서로 가른다 (이름의 글자 차례가 아니다).
   - `rho_denominators` — `STORE_A.rho_denominators` 의 이름은 돈 ρ 와 같고, 값은 다시 구한 `J0` 둘과 정본 글자까지 같다. C4-B 의 코드는 적힌 분모를 그대로 읽는다 (`reil_c4_hb.py:959` · `:1217`).
   - `rho_value` — 돈 ρ 의 완료 행 가운데 증인이 `valid` 인 행은 `value` = max(`components.J_V` ÷ 분모, `components.J_D` ÷ 분모) 다 (정확히 같음 — 2026-12-08 의 1,408 행이 모두 그렇다).
3. **계획.** 첫 wave 는 ρ 밖의 unit 가운데 미실행이 아닌 것 (표의 순서) 이고, 그 뒤 ρ unit 마다 wave 하나다. unit 마다 `run_id` 0–127 (seed × 64 + 번호), 작업 번호는 0 부터 이어서, 작업자는 번호 % 4, `x0` 는 배열에서 온다. `next_task_id` — 계획한 작업의 수와 같다.
4. **감시 기록.** `SUPERVISOR_A` 를 계획 · 행과 견준다.
   - `line_count` — 줄 수가 계획의 wave 수와 같다. `line_plan` — 줄마다 일곱 칸 (`wave` · `n_tasks` · `first_unit` · `task_ids` · `task_unit` · `task_run_x0` · `worker_assignment`) 이 계획과 같다.
   - `called_line` — **부른 줄** (`supervise_called` true) 의 칸은 정확히 28 이름이고, `structural` 은 목록이고, `reason` 은 `null` 이다.
   - `uncalled_line` — **부르지 않은 줄** (false — 남은 시간이 모자란 wave) 의 칸은 정확히 15 이름 (부른 줄에만 있는 13 을 뺀 것) 이고, `reason` 은 비어 있지 않은 글자이고 `global_stop_returned` 와 같고, 그 wave 의 행이 모두 `NOT_STARTED` 다. 표지가 둘 다 아니면 거짓이다.
   - `line_time` — `remaining` = `END_RECORD.deadlines.D_meas` − 그 줄의 `t0` 다. 부른 줄인 것과 남은 시간이 60 s 보다 큰 것이 같다. 시각은 `t_run0` ≤ 줄마다의 `t0` ≤ `t_return` ≤ … ≤ `t_rec0` 의 차례다.
   - `missing_stop` — 끝나지 않은 행이나 구조 사건이 있는 줄에는 중지의 까닭이 있다.
   - `unit_verdict` — 줄의 `units` 이름이 그 wave 의 unit 과 같다. `p5` 가 `INCOMPLETE` 인 것은 128 행을 다 끝내지 못한 unit 과 정확히 같다. 다 끝난 unit 의 `p5` 는 행의 시각에서 다시 구한 판정이다 — 마지막 `t_end` 에서 첫 시작을 뺀 것이 900 s 를 넘으면 `EXCEEDED_900`, 아니면 `WITHIN_900` (표 6). `UNDETERMINED` 의 근거는 9 의 `rule_copy` 가 다시 구한다. 그런 unit 이 있는 실행은 유효하지 않고 인계가 0 이다 (12). `p4_ok` 는 완료 행이 모두 실행기의 재검증 조건 (`_p4_items` :909) 을 지킬 때만 true 다.
   - `post_checks` — 그 줄의 사후 검사 실패와 unit 판정이 짝이 맞는다. P5 실패의 목록은 `p5` 가 `WITHIN_900` 도 `INCOMPLETE` 도 아닌 unit 과 차례까지 같고, P4 실패의 (unit, 작업) 은 재검증 조건에 걸리는 행과 같다.
   - `row_reason` — 끝나지 않은 행의 `interrupt_reason` 이 그 줄의 `global_stop` 과 같다 (부르지 않은 줄이면 `reason`).
   - `call_counts` — `END_RECORD.waves` · `runner.calls` · `runner.supervisor_lines` 가 줄 수와 같고, `runner.supervise_calls` 가 부른 줄의 수와 같다.
5. **행의 신원과 순서.**
   - `unit_set` — `STORE_A.phase_a` 의 unit 집합이 계획과 같다. `task_order` — unit 마다 행의 작업 번호가 계획의 순서와 같다 (빠짐 · 더함 · 겹침 없음).
   - `row_state` — 행의 상태는 셋 (`COMPLETED` · `STARTED_INTERRUPTED` · `NOT_STARTED`) 가운데 하나다. `row_form` — 끝나지 않은 행의 칸은 감시 모듈이 적는 것 (`_states` :193 — 시작한 행 일곱 · 시작 안 한 행 다섯) 과 같고, 더 있을 수 있는 것은 `structural_partial` 하나다. `t_start_rel` 은 시작 안 한 행에서만 `null` 이다.
   - `row_identity` — 완료 행의 `run_id` · unit · 목적함수 · 영역 · 행 번호 · seed · `x0` · 작업자가 계획과 같다 (끝나지 않은 행에는 작업자만 있다).
   - `rows_copy` — `ROWS_A.rows` 는 `STORE_A` 의 행을 **계획의 순서로** 이어 붙인 것과 정본 글자가 같다. 두 파일에 적힌 unit 의 순서끼리는 견주지 않는다 (§3-3 의 셋째 줄).
6. **완료 행의 시작점과 결과의 꼴.** 계획의 `x0`, 그 행의 영역의 상자 (A0 는 좁은 상자 · A1 과 A2 는 넓은 상자), 판정기에 적힌 반경과 `scale` 로 §4-3 의 식을 다시 계산한다.
   - `start_type` · `start_value` — 예측 다섯 칸의 형과 값. `eval_count` — 평가 수는 `bool` 이 아닌 0 – 2000 의 `int` 다.
   - 1 이상이면 `first_call` — `x_first` 가 `float` 의 목록이고 `x_base` 와 같다 · `first_call_note` — 까닭은 `null` 이다.
   - 0 이면 `no_call_termination` — `termination` 이 `solver_error` 다 (실행기의 지금 규칙 `_completed_errors` 와 같다) · `no_call_value` — `x_first` 는 `null` 이다 · `no_call_note` — 비어 있지 않은 까닭 글자가 있다 (미관측).
   - `row_result` — 다섯을 본다.
     - 칸의 이름이 정확히 48 이다 (지금의 41 에 §4-4 의 일곱을 더한 것). `label_error` 하나만 더 있을 수 있고, 그때 두 라벨은 "미확인" 이다 (`reil_c4_h.py:798–802`).
     - 오류로 끝난 행 (`termination` 이 `solver_error`) 인 것 · `error` 가 있는 것 · 최적화기가 돌려주는 여덟 칸 (`x` · `fun` · `status` · `message` · `nfev` · `nit` · `n_out_PE` · `n_out_NE`) 이 모두 `null` 인 것이 같다. 그런 행은 재평가의 여섯 칸 (`value` · `components` · `reeval_error` · `residuals` · `feasibility_class` · `active`) 도 `null` 이다.
     - **끝난 까닭 셋이 함께 맞는다.** `status` · `termination` · `message` 는 `0` · "converged" · 반경이 하한에 닿음 / `5` · "budget" · 평가 수의 한도 / `6` · "budget" · 반복 수의 한도 가운데 하나다 (글은 COBYQA 의 것 그대로 — `cobyqa/main.py:1451–1468`). `5` 면 `nfev` 가 2000 (`maxfev`) 이고, `6` 이면 `nit` 가 4000 (`maxiter`) 이다. 나머지 `status` 는 완료 행이 될 수 없다 — 목표값과 콜백을 주지 않고 목적함수가 있고 폭이 0 인 좌표가 없으며, 그 밖의 끝남은 실행기가 구조 오류로 멈춘다 (`reil_c4_h.py:868–872`).
     - **두 번 적힌 수.** `nfev` = `n_eval`. `value` 가 유한하면 `fun` = `value` (정확히 같음). `fun` 은 COBYQA 가 돌려준 점에서 이미 잰 값이고 `value` 는 같은 점에서 다시 계산한 값이다.
     - `components` 는 목적함수가 ρ 이고 재평가 오류가 없을 때만 있다.
   - `row_witness` — 잔차 · 등급 · 닿은 경계 (`active`) 를 돌려준 점 `x` 에서 유리수로 다시 계산해 견준다 (`reil_c4_h.py:598–622` · `:642` 의 규칙: 상자를 벗어난 만큼 · A0 와 A1 에서는 셋째와 넷째 좌표의 간격 1e-4 · 1e-10 까지는 `numerically_accepted`). 증인의 분류는 거기서 따라온다 (오류로 끝남 · 재평가 오류 · 유한하지 않은 값 · 허용 밖 · `valid`).
7. **구조 중지의 부분 기록.** §4-5 의 P3 와 같은 규칙으로 감시 줄의 `structural[]` 와 행의 `structural_partial` 을 양쪽에서 맞춰 본다.
   - `entry_task` — 번호가 있으면 `int` 이고 그 wave 의 작업이다. **번호가 없는 항목은 둘뿐이다**: 작업자 자체의 예외 (`origin` "worker" · `stage` 칸 없음) 와 비용 규칙의 예외 (`origin` "ours" · `stage` "stop_rule"). 둘 다 `partial` 칸이 없다 (표 3). `entry_partial` — 번호가 있으면 `partial` 이 dict 다. 이 둘이 P3 의 `partial_entry` 다.
   - `pair` — 두 사본의 정본 글자가 같다 (부분 기록을 둘 수 있는 행은 `STARTED_INTERRUPTED` 뿐이므로 — 5 `row_form` · 6 `row_result` — 행의 상태도 함께 정해진다) · 부분 기록의 `stop_error` 가 그 항목의 나머지 칸 (`task_id` · `partial` · `t` 를 뺀 것) 과 같다 · 부분 기록이 있는 행마다 항목이 정확히 하나다. `stop_error` 의 비교는 판정기만 한다. `partial_identity` · `partial_eval_bound` — P3 의 같은 이름과 같다.
   - 부분 기록에도 6 의 시작점 확인을 쓴다. 이름은 앞에 `partial_` 을 붙인다 (평가 수가 없으면 0 으로 보고, `termination` 은 보지 않는다).
   - `structural_missing` · `structural_reason` — 전역 중지의 까닭이 '구조 오류' 로 시작하면 그 줄의 `structural` 이 비어 있지 않고, 까닭이 그 줄의 **첫 사건**의 종류 · 출처 · 단계 · 글에서 만든 것 (`reil_c4_monitor.py:288` — 400 자까지) 으로 시작한다. 항목도 부분 기록도 없는 중단 행은 '돌려받지 못함' 으로 센다 (까닭은 그 행의 `interrupt_reason` 에 있다).
8. **인계와 셈.**
   - `handoff_list` — 인계할 unit 을 판정기가 다시 구한다 (128 행 완료 · 감시 줄의 `p4_ok` true · `p5` 가 `WITHIN_900`). `END_RECORD.validity.valid` 가 true 면 `handoff.units` 가 그 이름순 (글자 차례) 목록과 같고, 아니면 비어 있다. `handoff.excluded` 의 이름은 **실행 계획에 오른 unit (미실행 제외) 가운데 나머지**다 — 2 의 `planned_units` (77) 와 다른 것이다 (표 12).
   - `handoff_unobserved` — 인계하는 unit 마다 관측 일치가 하나 이상이다. `nothing_checked` — 대조한 완료 행과 부분 기록이 합쳐서 하나 이상이다.
   - **첫 wave 에서 평가 전에 멈춘 실행은 유효다 (AF2).** 돌려받은 부분 기록이 평가 수 0 이라도 예측 · 신원 · 까닭을 견주었으면 대조한 것으로 센다. '관측 하나 이상' 은 인계할 unit 마다만 요구하고, 이 실행의 인계는 0 이다. 대조한 것이 하나도 없는 실행은 거짓이다 (§9 의 6).
9. **중지의 까닭 · 규칙 · 운영 · 자원.** 감시 줄의 값이 같은 줄의 다른 칸과 맞고, `RULE_A` · `OPERATION` · `RESOURCES` 에 그대로 있는지 본다.
   - `line_limits` — 한도와 시간이 적어 둔 값이다 (`HEADER` · `RESOURCES.limits_a` · 줄마다의 `limits`). 줄의 `limits.measure` 는 그 줄의 `remaining` 이고 `deadline_rel` 은 거기서 나온다.
   - `rule_copy` — `RULE_A` 의 `units` · `post_checks` 가 감시 줄의 것을 모은 것과 같고, `waves` 의 줄마다 번호 · 부른 표지 · P4 실패 · unit 판정이 감시 줄과 같다. 900 s 판정과 그 근거 (첫 시작 · 마지막 끝 · 걸린 시간 · 한도) 는 행의 시각에서 다시 구한 것과 같다. `UNDETERMINED` 의 근거는 셋뿐이다: 완료 행에 시각의 근거가 없음 · 비용 규칙이 닫은 unit 을 행의 시각이 초과로 봄 · 비용 규칙의 초과 (완료 하한) 를 행의 시각이 900 s 안으로 봄 (`reil_c4a_run.py:1128–1145`).
   - `operation_copy` · `resources_copy` — 운영 기록과 자원 기록의 wave 마다의 칸이 감시 줄과 같다. 표본의 수 · 최대 · 최소는 그 줄의 표본에서 다시 구한다.
   - `stop_text` — 중지의 까닭이 아래 표와 맞는다. 표본마다 걸린 시간 (`latency`) 과 공백 (`gap_since_valid`) 이 그 표본의 시각에서 나온 수이고, 멈춘 뒤의 표본은 없다. 부른 줄은 멈춘 뒤에 돌아왔고 (`t0` + `t_stop` ≤ `t_return`), 중단 행의 `elapsed_s` 는 `t_stop` − `t_start_rel` 이다 (1e-6 s 안).

     | 까닭 | 같은 줄에서 맞아야 하는 것 |
     |---|---|
     | 메모리 · 디스크 표본이 한도를 넘음 · 첫 표본이 늦음 · 값이 없음 · 늦은 성공 · 재다 난 예외 | 그 표본이 `samples` 에 있고 까닭이 그 표본에서 만든 글이다. 그런 표본이 있으면 다른 까닭은 거짓이다 |
     | 표본의 공백 (`Watch.stale`) | 멈춘 시각에서 마지막 유효 표본까지가 간격보다 길다 |
     | 측정 마감 ("단계 경계") | 멈춘 시각이 `deadline_rel` 이후이고 글의 시간이 `limits.measure` 다. 작업자가 마감을 보았다는 글이면 `worker_deadline` 이 있고 작업자 넷이 모두 끝을 알렸다 |
     | 작업자의 비정상 종료 | `exitcodes` 의 그 작업자 값이 글과 같고 그 작업자의 끝 기록이 없다 |
     | 비용 규칙이 낸 중지 | 아래 `rule_record` |
     | 구조 오류 | 7 의 `structural_reason`. 비용 규칙의 구조 사건 (`stage` "stop_rule") 이 있으면 까닭은 그것이어야 한다 |
     | 감시의 중지가 없음 | 작업자 넷의 끝 기록이 모두 있다. 사후 검사의 실패가 있으면 번호순 첫 실패의 글이다 (`reil_c4a_run.py:973` · `:978`) |
     | 부르지 않은 줄 | 남은 시간 · wave 번호 · `D_meas` 로 만든 글이다 |

   - `post_items` — 정리 (P1) 와 용량 (P6) 의 실패 항목이 같은 줄의 칸과 wave 뒤의 용량 재측정에서 다시 구한 것과 같고, 900 s 실패 (P5) 의 항목은 판정과 근거까지 행에서 다시 구한 것과 같다. 필수 증거 (P2) 나 행 신원 (P3) 의 실패가 적힌 실행은 이 항목을 참으로 하지 않는다.
   - `rule_record` — 비용 규칙 자신의 기록이 그 줄과 맞는다: 규칙의 인자 (작업 수 · unit · 마감 · 900 s · 작업자 4) · 규칙이 낸 중지일 때만 `stop` 이 그 글 · tick 의 수와 마지막 tick 의 결과 · 까닭의 글에 적힌 수가 마지막 tick 에서 다시 구한 수 · 닫은 unit 이 900 s 안에 끝난 unit.
10. **단계의 기록.** `not_run_text` — 미실행 unit 의 까닭 글이 앞 조건에서 다시 만든 글과 같다. `store_copy` — `STORE_A` 의 사건 목록 (`events` · 차례와 번호까지) · `seq` · ρ 의 분모를 구할 때의 요약 (`summaries`) 이 행과 감시 줄에서 다시 만든 것과 같다. `stage_copy` — 단계의 결과 (`END_RECORD.experiment.stage_a` · `OPERATION.stage_a`) 도 그렇다.
11. **다시 세기.** `integrity_copy` — `ROW_INTEGRITY_A` 와 `STORE_A.row_integrity` 가 같고, unit 마다의 행 수 · 세는 수 여섯 (§4-5) · 정당한 미완 · 오류가 있는 작업을 행에서 다시 센 것과 같다. `counts_copy` · `experiment_copy` · `warnings_copy` — `COUNTS` · `END_RECORD.experiment` · `WARNINGS` 의 셈이 행에서 다시 센 것과 같다. `rows_copy` 는 여기서 `ROWS_A.n_rows` 를 본다.
12. **입력 · 시각 · 유효성 · 실행기 밖의 사본.**
    - `header_copy` — `HEADER.units` 가 적어 둔 77 이름이고, 끝점 관문의 행 번호가 0 – 10 이고, 판정 열하나가 같은 파일의 전압에서 다시 구한 것과 같고 모두 `accepted` false 다. `approval_copy` — 승인 결속의 사본들이 서로 같고, 그 안의 한도와 시간이 적어 둔 값이고, 입력마다의 sha256 과 크기가 시작 식별과 같고, 원장 · 요청서 · 승인 절의 sha256 이 `IDENTITY` 의 것과 같다. `arrays_copy` — 배열 MANIFEST 의 sha256 이 적힌 12 자리가 모두 적어 둔 값이다.
    - `deadline_copy` · `prep_time` — 마감 넷이 시작 시각에서 식대로 나오고, 세 파일의 사본과 `HEADER.t_a0` 가 같고, `prep_exceeded` 는 준비가 `D_prep` 를 넘겼을 때만 true 다.
    - `runner_copy` · `identity_copy` — 실행기의 결과와 입력 식별이 두 파일에서 같다. 입력마다의 `ok` 는 기대값과 견준 결과이고, 시작할 때는 모두 true 다. 달라진 입력의 목록은 다시 구한 것과 같고, 달라지지 않은 입력은 시작과 끝의 칸이 모두 같다. launcher 가 읽은 자료 파일 둘의 크기와 sha256 도 그것과 같다. 감시 호출이나 감시 줄 쓰기가 예외로 끝난 실행은 참으로 하지 않는다.
    - `valid_pieces` — 유효성의 조각 (사전 대조 · 실행기의 사후 검사 · 파일 이름) 을 다시 구하고, `validity` 의 값과 까닭의 글이 그 조각에서 나온 것과 같다 (표 16). `STORE_A` 게시는 성공이고 적힌 sha256 과 크기가 읽은 파일의 것이다 (읽었으므로 게시가 실패했을 수 없다). `handoff_reason` — 인계에서 뺀 unit 마다의 까닭이 그 unit 의 상태와 같다.
    - `run_a_copy` — run-a 가 낸 요약의 `ok` · 유효성 · 인계 · 게시 · 파일 이름과 sha256 이 끝 기록과 같다. 마지막 쓰기 뒤의 상태는 다시 구한다: 마지막 시각이 `D_rec` 를 넘거나 산출이 1 GiB (`disk_new`) 를 넘으면 문제 · 한도 · 상태가 그 글과 이름이고, 아니면 `COMPLETE` 다 (`reil_c4_monitor.py:397–410`).
    - `launcher_copy` — launcher 의 끝 기록 (자식의 결과 · 종료 코드 · 단계 판정의 여섯 조건 · 사전 대조 · 사후 대조 · 용량 확인 · 인계 허용) 이 앞의 것들과 맞고 서로도 맞는다.

   관측 칸 (`counts`) 에는 대조한 시작점의 수 (`checked` — 완료 행과 부분 기록을 합친 것) 와, 관측 일치 · 미관측 · 부분 기록 (그 가운데 미관측) · 돌려받지 못함 · 시작 안 함의 수를 따로 적는다. 관측 일치와 미관측은 완료 행만 센 것이므로 둘의 합은 `checked` 에서 부분 기록을 뺀 수다. 예: 완료 1,029 행과 부분 기록 하나가 있는 중지 기록은 `checked` 1,030 · 관측 일치 1,029 · 부분 기록 1 이다. `ROW_INTEGRITY_A` 의 `checked` 는 완료 행만 센다 (§4-5).

**`phase_a.options_binding`** — 아래 여섯이 모두 맞아야 참이다. 세 파일이 서로 같은 것만으로는 참이 되지 않는다.

| 번호 | 확인의 이름 | 맞아야 하는 것 |
|---|---|---|
| 1 | `seal_manifest` · `options_file` · `record_files` | 후보 봉인의 `MANIFEST.json` = 적어 둔 sha256 · `COBYQA_OPTIONS.json` = 적어 둔 sha256 이고 MANIFEST 의 항목과도 같음 · 지금 읽은 `HEADER.json` · `STORE_A.json` · `RULE_A.json` · `IDENTITY.json` 의 sha256 = `END_RECORD.records_before_end.files` 의 값 |
| 2 | `planned` · `documented` · `all_documented` · `accepted` · `implementation` | 그 안의 표 — 옵션 이름 여덟 정확히 · `planned` = 글자로 적은 값 · 여덟 모두 `documented` true · `all_documented` true · `accepted` true · 구현 파일 이름 다섯 정확히 |
| 3 | `meta` · `options_error` · `maxfev` · `rule_wave` | `HEADER.options` (`maxfev` 를 뺀 것) · `STORE_A.options` · `END_RECORD.options` 가 셋 모두 네 칸 정확히: `generation` "cobyqa-opts-v2" · `sealed_sha256` · `seal_manifest_sha256` = 적어 둔 값 · `passed` = 글자로 적은 여덟. `END_RECORD.options_error` 는 **칸이 있고** `null`. `maxfev` 는 정수 2000 (`bool` 이나 2000.0 은 아님): `HEADER.options` · `HEADER` · `RULE_A.rules` 의 모든 줄 · `RULE_A.waves` 의 부른 wave 모두. 규칙 기록의 수 = 부른 wave 의 수 = `runner.supervise_calls` · `RULE_A.waves` 의 수 = `END_RECORD.waves` · 부르지 않은 wave 의 `stop_rule` 은 `null`. **어느 wave 의 규칙인가** (표 7): `RULE_A.waves` 의 번호는 1 부터 차례로이고 부르지 않은 wave 는 마지막 하나뿐이다. `RULE_A.rules` 는 부른 wave 의 `stop_rule` 을 차례대로 모은 것과 정본 글자가 같고, 그 안의 `wave_id` 가 그 wave 의 번호다 |
| 4 | `identity` · `seal_copy` | `HEADER.identity` 의 `options_generation` "cobyqa-opts-v2" · `manifest_sha256_actual` 과 `manifest_sha256_expected` = 적어 둔 값 · `ok` true · `problems` 빈 목록. 봉인 MANIFEST 의 sha256 이 적힌 나머지 16 자리 (`HEADER` · `IDENTITY` · launcher 의 두 기록 — 입력 목록 · 기대값 · 명령줄까지) = 적어 둔 값 |
| 5 | `schema` | `reil-c4a-store-a-v2` · `reil-c4a-end-record-v2` |
| 6 | `row_options` · `partial_options` | 모든 완료 행 · 모든 부분 기록의 `options_received` = 글자로 적은 여덟 |

- **두 항목은 서로의 일을 대신하지 않는다.** 시작점 항목은 반경을 봉인이나 행이 아니라 판정기에 적힌 값에서 얻는다. 그래서 옵션만 바꾼 기록은 `options_binding` 만 거짓이고, `x_base` 와 `x_first` 를 함께 바꾼 기록은 `start_match` 만 거짓이다. 후보 봉인의 MANIFEST 자체가 다르거나, `RULE_A` 의 wave 가 감시 줄과 어긋나면 둘 다 거짓이다. 어느 쪽이든 `execution_validity` 가 거짓이 되고 인계 목록은 빈다.
- **보지 않는 칸도 적어 둔다.** 열다섯 기록의 칸 1,673 가지 가운데 338 은 두 항목이 보지 않고, 76 은 셋 (값 · 형 · 빠짐) 가운데 일부만 본다 (§3-4). 보지 않는 칸 가운데 178 은 실험 자료 · 패키지 · 파이썬의 식별이고, 나머지는 launcher 와 감시의 관측 · 설명 글과 경로 · 부분 기록과 오류의 세부 · 승인 절의 식별 · Phase B 의 칸이다. 칸과 까닭은 `field_table_v4.out.txt` 의 3 과 `FIELD_TABLE_v4.json` 에 있다. 그 표는 한 칸씩만 바꾼 것이다. 여러 곳에 적힌 사실은 §4-10 이 본다.
- 계획 · npy 읽기 · 시작점 계산 · 한 행의 시작점 확인 · 감시 줄 하나와 그 규칙 기록을 받는 중지의 확인 (9 의 `stop_text` · `rule_record` · `post_items`) 도 각각 인자만 받는 함수로 나눈다. unit 표와 두 sha256 은 모듈의 상수로 둔다. 시험이 그 함수를 바로 부르고 그 상수만 바꿀 수 있게 하기 위해서다 (§6-1).

### 4-8. launcher · 외곽 · 끝 기록기

| 파일 | 바꾸는 것 |
|---|---|
| `scripts/reil_c4a_launch.py` (같은 이름) | 봉인 둘 (:51–52) · `EXTRA_EXECUTED` 의 `reil_c6_profile.py` 바이트 · sha256 (:57–58 — 그 파일을 다 고친 뒤 적는다) · 이 요청서도 실행 요청으로 받지 않음 (:66 · :963 — `IMPL_REQUEST_OPTS` 를 더함) · `FRAME_RELPATHS` (:77–78). lock 의 고정값 (:54) 은 바뀌지 않는다 |
| 외곽 v4 `docs/REIL_C4A_OUTER_DRAFT_v4_20261223.py.txt` (새 파일) | v3 와 같은 코드에서 `FRAME_RELPATHS` · `FRAME_COPIES` (v3 :82–86) 의 이름만 v4 로. 증거 폴더 이름의 꼴 (:50) 은 v2 의 새 폴더에도 맞아 그대로다 |
| 끝 기록기 v3 (`bfe8c3f3…`) | **그대로 쓴다** — 바뀌는 이름을 담고 있지 않다 |

launcher · 외곽 · 판정기의 파일 이름 목록은 시험이 서로 견준다 (`test_f2_frame_lists_agree`).

### 4-9. 바꾸지 않는 것

환경 게이트 · 대조기 · `degradation-degeneracy/` 전부 · `scripts/reil_c4_monitor.py` · `scripts/reil_c4e_run.py` · `scripts/reil_c4e1_launch.py` · `scripts/reil_c4_env_*` · `scripts/reil_c6_mutation_proof.py` (옛 C6 봉인의 변이 증명 도구 — `check` 를 기본값인 옛 세대로 부른다 · 2b 에서 돌리지 않는다) · 호출 계수기 `tests/c4a_callcount.py` · 옛 봉인과 배열 · v3 초안 셋 · 요청서 v1 – v3 · 부속 A · 시작점 배열 · seed · 상자 · 제약 · 수용 · 문턱 · 인계 조건 · 다른 옵션 7.

### 4-10. 닫는 기준과, 이 기록만으로는 알 수 없는 것 (AG3)

**기준 (원장 §221):** 시작점 · 옵션 · 인계를 정하는 사실마다 적힌 곳을 모두 적고, 그 가운데 **일부만 바꾼 기록이 모두 거부되는 것을 계산으로 보인다**. 적힌 모든 곳을 함께 바꾼 기록과 한 곳에만 적힌 사실은 이 기록만으로는 알 수 없으므로 아래에 미리 적는다. 목록이 틀렸으면 — 빠진 사실 · 빠진 자리 · 받아들이면 안 되는 것 — 지적으로 받는다.

- **자리를 찾은 방법.** 갈리는 사실은 그 사실 하나만 다르고 둘 다 앞뒤가 맞는 두 기록을 실행기의 규칙대로 지어, 두 기록에서 다른 칸을 **모두** 그 사실의 자리로 적었다. 자리를 사람이 고르지 않았다. 다른 사실이 따라 달라지는 짝 (예: 중지의 까닭이 다르면 멈춘 시각도 다르다) 은 그 칸을 두 기록에서 같게 맞추고, 그 사실은 따로 한 줄을 둔다. 고정한 사실은 그 값이 적힌 칸을 열다섯 기록에서 찾았다. 자리의 이름 전체는 `FACTS_v4.json` 에 있다.
- **목록이 빠짐없는지 본 방법.** 칸 표 (§3-4) 에서 한 칸만 바꿔도 거부되는 칸 1,335 가지를 모두 이 목록과 맞춰 보았다. 어느 사실에도 들지 않은 칸은 0 이다.
- **바꾼 방법.** 하나씩: 자리마다 A 의 값을 B 의 것으로, B 의 값을 A 의 것으로 바꾼다. B 에서 한 자리만 바꾼 것은 A 에서 그 자리만 남기고 나머지를 모두 바꾼 것과 같으므로, '한 곳만 고친 기록' 과 '한 곳만 빠뜨린 기록' 을 다 본다. 이름 하나에 칸이 넷을 넘으면 (128 행의 같은 칸 등) 처음과 마지막과 뽑은 둘을 본다. 여럿씩: 자리를 파일마다 · 칸의 이름마다 · 자리의 이름마다 묶고, 묶음이 여섯까지면 부분집합을 전부, 넘으면 한 묶음만 바꾼 것과 한 묶음만 남긴 것을 본다. 거기에 뽑은 것 스물넷을 더한다. 같은 기록은 한 번만 센다. **모든 부분집합을 본 것은 아니다.**

**(가) 갈리는 사실 102** — 일부만 바꾼 기록 (하나씩 3,836 · 여럿씩 5,482) 을 모두 거부했다. 모든 자리를 함께 바꾼 기록은 다른 쪽의 맞는 기록이므로 받아들인다. 자리 = 칸의 이름, 괄호 = 실제 칸의 수 (줄인 표의 기록에서). 같은 갈래의 사실은 한 줄에 모으고 가장 적은 수와 가장 많은 수를 적었다.

| 사실 | 자리 (칸) | 적힌 기록 |
|---|---|---|
| 완료한 wave 인가, 마감에 멈춘 wave 인가 (행은 모두 끝남) | 15 (15) | STORE_A · SUPERVISOR_A · COUNTS · OPERATION · END_RECORD |
| 멈춘 시각 (중단 행의 지난 시간) | 3 (9) | STORE_A · ROWS_A · SUPERVISOR_A |
| 중지의 까닭 (이것인가, 마감인가) 25 — 메모리 상한 · 디스크 상한 (실행 무효) · 메모리 감시의 표본 예외 · 메모리 감시의 첫 표본 지연 · 메모리 감시의 표본 없음 · 메모리 감시의 늦은 성공 표본 · 메모리 감시의 공백 · 디스크 감시의 표본 예외 · 디스크 감시의 첫 표본 지연 · 디스크 감시의 표본 없음 · 디스크 감시의 늦은 성공 표본 · 디스크 감시의 공백 · 작업의 구조 오류 · 작업자 자체의 예외 · 작업자의 비정상 종료 · 비용 투영 · 진행 중인 unit 의 900 s 초과 · 비용 규칙 안의 예외 (실행 무효) · 비용 표본의 형식 오류 (실행 무효) · 비용 규칙의 반환이 꼴 밖 (우리 구조 오류) · 다 끝난 unit 의 900 s 초과 (완료 하한) · 다 끝난 unit 의 900 s 미확인 (완료 관측 지연) · 마감을 표본 수집 뒤에 보았는가, 앞에서 보았는가 · 마감을 디스크 표본 뒤에 보았는가, 앞에서 보았는가 · 마감을 감시가 보았는가, 작업자가 보았는가 | 17 – 47 (23 – 308) | 10 — HEADER · IDENTITY · ROW_INTEGRITY_A · WARNINGS · PRECHECK 를 뺀 모두 |
| 마지막 wave 를 불렀는가 | 43 (303) | STORE_A · ROWS_A · SUPERVISOR_A · COUNTS · RULE_A · RESOURCES · OPERATION · END_RECORD |
| wave 를 하나라도 불렀는가 | 84 (136) | 13 — IDENTITY · PRECHECK 를 뺀 모두 |
| 작업이 끝났는가 | 112 (112) | STORE_A · ROWS_A · COUNTS · ROW_INTEGRITY_A · WARNINGS · END_RECORD |
| unit 이 다 끝났는가 (마지막 작업 하나) | 134 (134) | STORE_A · ROWS_A · SUPERVISOR_A · COUNTS · ROW_INTEGRITY_A · WARNINGS · RULE_A · END_RECORD · RUN_A |
| unit 이 시작했는가 (첫 작업 하나) | 21 (21) | STORE_A · ROWS_A · COUNTS · ROW_INTEGRITY_A · END_RECORD · RUN_A |
| 작업이 시작했는가 | 14 (14) | STORE_A · ROWS_A · COUNTS · ROW_INTEGRITY_A · END_RECORD |
| 부분 기록을 돌려받았는가 | 7 (7) | STORE_A · ROWS_A · SUPERVISOR_A · ROW_INTEGRITY_A |
| 부분 기록이 첫 평가를 했는가 | 11 (11) | STORE_A · ROWS_A · SUPERVISOR_A · ROW_INTEGRITY_A |
| 완료 행이 첫 평가를 했는가 | 10 (10) | STORE_A · ROWS_A · ROW_INTEGRITY_A |
| 완료 행이 오류로 끝났는가 | 33 (33) | STORE_A · ROWS_A · WARNINGS |
| 완료 행이 수렴했는가, 평가 수를 다 썼는가 | 12 (12) | STORE_A · ROWS_A |
| 완료 행의 평가 수 | 4 (4) | STORE_A · ROWS_A |
| 완료 행의 점이 허용 안인가 (증인인가) | 10 (10) | STORE_A · ROWS_A |
| 완료 행의 다시 계산한 값 (분모가 아닌 행) | 4 (4) | STORE_A · ROWS_A |
| ρ 의 분모의 값 | 10 (522) | STORE_A · ROWS_A · OPERATION · END_RECORD |
| ρ 행의 값 | 6 (6) | STORE_A · ROWS_A |
| ρ 를 돌렸는가 (J_D 의 증인이 하나라도 있는가) | 78 (78) | 11 — HEADER · IDENTITY · META · PRECHECK 를 뺀 모두 |
| unit 이 900 s 를 넘겼는가 | 35 (35) | STORE_A · ROWS_A · SUPERVISOR_A · COUNTS · RULE_A · OPERATION · END_RECORD · RUN_A |
| 행의 시각이 맞는가 (P4) | 64 (82) | 10 — HEADER · IDENTITY · WARNINGS · RESOURCES · PRECHECK 를 뺀 모두 |
| 작업자가 남았는가 (P1) | 39 (57) | STORE_A · SUPERVISOR_A · COUNTS · RULE_A · OPERATION · END_RECORD · RUN_A · META |
| wave 뒤에 다시 잰 용량이 상한 안인가 (P6) | 40 (58) | STORE_A · SUPERVISOR_A · COUNTS · RULE_A · RESOURCES · OPERATION · END_RECORD · RUN_A · META |
| 비용 규칙이 unit 을 닫았는가 | 4 (4) | RULE_A |
| 정리 마감 안에 돌아왔는가 (D_clean) | 20 (38) | HEADER · OPERATION · END_RECORD · RUN_A · META |
| 끝에서 입력이 달라졌는가 | 22 (40) | IDENTITY · END_RECORD · RUN_A · META |
| run/ 에 모르는 파일이 있는가 | 21 (39) | END_RECORD · RUN_A · META |
| 끝 기록을 쓰기 전에 잰 산출 용량이 상한 안인가 | 23 (41) | END_RECORD · RUN_A · META |
| launcher 의 용량 확인이 통과했는가 | 5 (5) | META |
| launcher 의 사후 대조가 통과했는가 | 5 (5) | META |
| launcher 자신의 오류가 없는가 | 5 (5) | META |
| 단계의 시작 시각 | 7 (7) | HEADER · OPERATION · END_RECORD |
| 측정을 시작한 시각 (마감 시각의 기준) | 18 (36) | SUPERVISOR_A · HEADER · RULE_A · OPERATION · END_RECORD |
| 마지막 wave 가 돌아온 시각 | 3 (3) | HEADER · OPERATION · END_RECORD |
| wave 의 시작 시각과 남은 시간 | 12 (520) | STORE_A · ROWS_A · SUPERVISOR_A · RULE_A · OPERATION |
| wave 의 시작 시각 (UTC 의 글) | 2 (2) | SUPERVISOR_A · OPERATION |
| wave 가 돌아온 시각 | 2 (2) | SUPERVISOR_A · OPERATION |
| 완료 행의 끝 시각과 걸린 시간 | 6 (6) | STORE_A · ROWS_A · RULE_A |
| 완료 행의 경고 | 14 (14) | STORE_A · ROWS_A · WARNINGS |
| 메모리 표본의 값 (상한 안) | 3 (3) | SUPERVISOR_A · RESOURCES · OPERATION |
| 디스크 표본의 새 산출 (상한 안) | 3 (3) | SUPERVISOR_A · RESOURCES · OPERATION |
| 디스크 표본의 여유 (하한 위) | 3 (3) | SUPERVISOR_A · RESOURCES · OPERATION |
| wave 뒤에 다시 잰 새 산출 (상한 안) | 2 (2) | RESOURCES · OPERATION |
| wave 뒤에 다시 잰 여유 (하한 위) | 2 (2) | RESOURCES · OPERATION |
| 비용 규칙의 tick 에 적힌 수 6 — 시각 · 완료 수 · 적격 표본 수 · 뺀 표본 수 · 형식 오류 수 · 남은 작업 수 | 2 (2) | RULE_A |
| 입력 하나의 sha256 (봉인 · 배열 · 자료가 아닌 것) | 11 (11) | HEADER · IDENTITY · PRECHECK |
| 입력 하나의 크기 (봉인 · 배열 · 자료가 아닌 것) | 8 (8) | HEADER · IDENTITY · PRECHECK |
| 입력 하나의 sha256 (자료 파일) | 15 (15) | HEADER · IDENTITY · META · PRECHECK |
| 입력 하나의 크기 (자료 파일) | 15 (15) | HEADER · IDENTITY · META · PRECHECK |
| 입력 하나의 자리 | 3 (3) | HEADER · IDENTITY |
| 게시한 파일의 자리 | 2 (2) | END_RECORD · RUN_A |
| launcher 의 용량 확인에 오류가 있는가 | 5 (5) | META |
| 승인 블록의 칸 17 — approval.decision · approval.kind · approval.scope · approval.user_text · execution_request.path · execution_request.sha256 · approval_scope · paths.data · paths.evidence · paths.work · sources_a.path · sources_a.sha256 · sources_a_frame.path · sources_a_frame.sha256 · ledger_sha256 · request_sha256 · section_sha256 | 2 – 4 (2 – 4) | HEADER · IDENTITY · PRECHECK |
| 첫 셀의 끝점의 첫 전압 | 3 (3) | HEADER |
| 첫 셀의 끝점의 마지막 전압 | 3 (3) | HEADER |
| launcher 가 시간 초과로 적었는가 (자식은 스스로 끝남) | 4 (4) | META |

**(나) 고정한 사실 57** — 맞는 값이 하나뿐이다. 하나씩 734 · 여럿씩 2,084 · 모두 함께 57 을 모두 거부했다.

| 사실 | 자리 (칸) | 적힌 기록 | 모두 함께 바꾸면 걸리는 곳 |
|---|---|---|---|
| 봉인 MANIFEST 의 sha256 | 21 (21) | STORE_A · HEADER · IDENTITY · END_RECORD · META · PRECHECK | 옵션 3 `meta` |
| 옵션 표의 sha256 | 3 (3) | STORE_A · HEADER · END_RECORD | 옵션 3 `meta` |
| 배열 MANIFEST 의 sha256 | 12 (12) | HEADER · IDENTITY · PRECHECK | 시작점 12 `arrays_copy` |
| 옵션의 세대 | 4 (4) | STORE_A · HEADER · END_RECORD | 옵션 3 `meta` |
| initial_tr_radius 의 값 | 8 (2,064) | STORE_A · ROWS_A · SUPERVISOR_A · HEADER · END_RECORD | 옵션 3 `meta` |
| 나머지 옵션 여섯의 값 | 8 (12,384) | STORE_A · ROWS_A · SUPERVISOR_A · HEADER · END_RECORD | 옵션 3 `meta` |
| maxfev | 28 (2,332) | STORE_A · ROWS_A · SUPERVISOR_A · HEADER · COUNTS · RULE_A · OPERATION · END_RECORD | 옵션 3 `meta` + 시작점 9 `rule_record` |
| 완료 작업의 x0 | 3 (3) | STORE_A · ROWS_A · SUPERVISOR_A | 시작점 4 `line_plan` |
| 완료 작업의 run 번호 | 3 (3) | STORE_A · ROWS_A · SUPERVISOR_A | 시작점 4 `line_plan` |
| 완료 작업의 작업자 | 3 (3) | STORE_A · ROWS_A · SUPERVISOR_A | 시작점 4 `line_plan` |
| 완료 작업의 예측 시작점과 첫 평가점 | 4 (4) | STORE_A · ROWS_A | 시작점 6 `start_value` |
| 부분 기록 작업의 x0 | 4 (4) | STORE_A · ROWS_A · SUPERVISOR_A | 시작점 4 `line_plan` |
| 부분 기록 작업의 예측 시작점과 첫 평가점 | 6 (6) | STORE_A · ROWS_A · SUPERVISOR_A | 시작점 7 `partial_start_value` |
| J_Vs 의 미실행 분류 | 4 (4) | STORE_A · COUNTS · END_RECORD | 시작점 2 `not_run_reason` |
| ρ 의 미실행 분류 | 4 (4) | STORE_A · COUNTS · END_RECORD | 시작점 2 `not_run_reason` |
| 계획한 unit 의 목록 | 3 (3) | STORE_A · HEADER · COUNTS | 시작점 2 `planned_units` |
| 끝점 관문의 판정 | 4 (4) | HEADER | 시작점 12 `header_copy` |
| 준비 마감을 넘겼는가 | 2 (2) | OPERATION · END_RECORD | 시작점 2 `waves_zero` |
| 메모리 상한 | 7 (9) | SUPERVISOR_A · HEADER · RESOURCES · PRECHECK | 시작점 9 `line_limits` |
| 측정 시간 | 5 (5) | HEADER · PRECHECK | 시작점 9 `line_limits` |
| 사전 대조가 통과했는가 | 7 (7) | META · PRECHECK | 시작점 12 `launcher_copy` |
| STORE_A 의 게시가 성공했는가 | 31 (49) | END_RECORD · RUN_A · META | 옵션 1 `record_files` + 시작점 1 `record_files` |
| 끝에서 입력을 다시 읽었는가 | 22 (59) | IDENTITY · END_RECORD · RUN_A · META | 옵션 4 `unreadable` + 시작점 12 `unreadable` |
| 끝에서 옵션을 다시 읽었는가 | 21 (39) | END_RECORD · RUN_A · META | 옵션 3 `meta` |
| 필수 증거 (P2) 의 실패가 적혔는가 | 38 (56) | STORE_A · SUPERVISOR_A · COUNTS · RULE_A · OPERATION · END_RECORD · RUN_A · META | 시작점 9 `post_items` |
| 행 신원 (P3) 의 실패가 적혔는가 | 38 (56) | STORE_A · SUPERVISOR_A · COUNTS · RULE_A · OPERATION · END_RECORD · RUN_A · META | 시작점 9 `post_items` |
| 감시 호출이 예외로 끝났는가 | 23 (41) | OPERATION · END_RECORD · RUN_A · META | 시작점 12 `runner_copy` |
| 감시 줄 쓰기가 실패했는가 | 25 (43) | OPERATION · END_RECORD · RUN_A · META | 시작점 9 `operation_copy` |
| 단계가 예외로 끝났는가 | 25 (43) | OPERATION · END_RECORD · RUN_A · META | 시작점 10 `stage_copy` |
| 끝 기록을 쓴 뒤에 잰 산출 용량이 상한 안인가 | 18 (27) | RUN_A · META | 시작점 12 `run_a_copy` |
| 자식이 신호로 끝났는가 (launcher 의 종료 코드) | 2 (2) | META | 시작점 12 `launcher_copy` |
| wave 의 계획 5 — 번호 · 작업 수 · 첫 unit · 작업 번호의 범위 · 작업마다의 unit | 1 – 6 (1 – 6) | SUPERVISOR_A · RULE_A · RESOURCES · OPERATION | 옵션 3 `rule_wave` + 시작점 4 `line_plan` / 시작점 4 `line_plan` |
| 부르지 않은 wave 의 계획 5 — 번호 · 작업 수 · 첫 unit · 작업 번호의 범위 · 작업마다의 unit | 1 – 4 (1 – 4) | SUPERVISOR_A · RULE_A · RESOURCES · OPERATION | 옵션 3 `rule_wave` + 시작점 4 `line_plan` / 시작점 4 `line_plan` |
| 완료 작업의 unit | 3 (3) | STORE_A · ROWS_A · SUPERVISOR_A | 시작점 4 `line_plan` |
| 완료 작업의 나머지 신원 (목적 · 영역 · 셀 · seed) | 8 (8) | STORE_A · ROWS_A | 시작점 2 `unreadable` |
| 나머지 한도 · 시간 · 작업자 수 · 감시 간격 | 75 (93) | SUPERVISOR_A · HEADER · RULE_A · RESOURCES · PRECHECK | 시작점 9 `line_limits` |
| 산출 용량의 상한 | 8 (11) | SUPERVISOR_A · HEADER · RESOURCES · META · PRECHECK | 시작점 9 `line_limits` |
| 기록 파일의 sha256 | 23 (23) | END_RECORD · RUN_A | 옵션 1 `record_files` + 시작점 1 `record_files` |
| 게시한 파일의 크기 | 2 (2) | END_RECORD · RUN_A | 시작점 12 `valid_pieces` |
| 기록의 판 (schema) | 2 (2) | STORE_A · END_RECORD | 옵션 5 `schema` |
| 봉인의 대조가 통과했는가 | 2 (2) | HEADER | 옵션 4 `identity` |
| 배열 네 파일이 봉인과 같은가 | 1 (4) | HEADER | 시작점 12 `arrays_copy` |
| 시작할 때 입력이 기대값과 같은가 | 4 (4) | HEADER · IDENTITY | 시작점 12 `approval_copy` |
| 자료 파일을 launcher 와 실행기가 모두 확인했는가 | 4 (4) | HEADER · IDENTITY · META · PRECHECK | 시작점 12 `identity_copy` |
| 끝점 관문의 기준과 행 번호 | 4 (4) | HEADER | 시작점 12 `header_copy` |
| 셈의 나머지 칸 (빠진 unit · 작업 · 행) | 8 (8) | COUNTS · END_RECORD | 시작점 11 `counts_copy` |
| 경고 집계의 나머지 칸 | 2 (2) | WARNINGS | 시작점 11 `warnings_copy` |
| 자식이 멈춤으로 끝났는가 (launcher 의 stop · kind) | 2 (2) | META | 시작점 12 `launcher_copy` |
| 끝 기록을 기록 한도 안에 다 썼는가 | 18 (27) | RUN_A · META | 시작점 12 `run_a_copy` |

**이 기록만으로는 알 수 없는 것**

1. **(가) 의 사실을 모든 자리에서 함께 바꾼 기록.** 예: 실제로는 없던 전역 중지를 모든 자리에 적고 그 뒤의 ρ 를 미실행으로 옮긴 것 (숨긴 unit 은 인계되지 않는다) · 평가한 행을 평가 전에 오류로 끝난 행으로 꾸민 것 · J_V 의 `value` 하나를 `fun` 과 함께 바꾸고 분모 · 요약 · 사건 · ρ 의 값까지 다시 계산한 것 · 900 s 를 넘긴 unit 의 행 시각을 두 파일에서 고치고 판정과 사본을 모두 다시 적은 것 · 봉인과 배열이 아닌 입력의 sha256 을 11 자리 (자료 파일이면 15) 에서 함께 바꾼 것.
2. **처음 적을 때부터 틀린 관측.** 행의 값은 `STORE_A` 와 `ROWS_A` 에 사본이 있지만 관측은 하나다. 사본끼리 같아도 관측이 맞는지는 모른다. 구현이 첫 인자 대신 예측을 베껴 `x_first` 에 적은 것이 대표이고, 그것은 T2 와 버퍼 시험이 본다. `value` 는 `fun` 과, `n_eval` 은 `nfev` 와 견주므로 한쪽만 틀리면 안다. 둘이 함께 틀리면 모른다 — 판정기는 목적함수를 다시 계산하지 않는다.
3. **한 곳에만 적힌 관측.** 부딪히는 것이 없는 한 바뀌어도 모른다.
   - 감시 줄: 작업자의 번호와 시작 · 끝 시각, 정상으로 끝난 작업자의 종료 코드, 구조 사건을 받은 시각, 첫 표본의 공백, 중단 행이 없는 wave 의 멈춘 시각.
   - 행 (두 파일에 사본이 있는 관측 하나): 돌려준 점의 좌표 (잔차 · 등급 · 닿은 경계가 그대로인 만큼), 반복 수, 유한하지 않은 값의 수, 오류로 끝난 행의 평가 수, CPU 시간, 오류와 경고의 글.
   - run-a 의 마지막 쓰기 시각과 산출 용량 (한도 안), launcher 가 본 자식의 시각과 용량.
4. **새 두 항목이 읽지 않는 파일.** 환경 게이트의 보고서와 외곽 실행기의 기록은 현행 항목이 본다. 판정 뒤에 쓰는 파일 (`07_phase_a.judge.json` · `06_end.json` · `09_postrun.json`) 은 입력이 아니다.
5. **모형이 틀린 것.** 이 계산은 모형의 규칙이 실행기의 규칙과 같다는 데 기댄다. 그것을 본 것이 §3-4 의 첫 표이고, 구현한 뒤에는 등록 시험이 실행기가 쓴 폴더로 다시 본다 (`test_t05_synthetic_records_match_the_runner` · `test_t05_judge_reads_the_real_stop_texts`).

- 견주지 않는 봉인 값 하나: `HEADER.arrays.arrays_json_c6_manifest_sha256` (`4f120948…`) 은 배열을 봉인한 때의 옛 봉인을 기록만 하는 칸이다 (그 옆의 설명 글이 그렇게 적는다). 지금 봉인과 같기를 요구하면 정상 실행이 거부된다.

## §5 바꿀 자리

옵션 v2 문서 §5-2 의 표를 줄까지 정한 것이다. 이 표와 §6 의 시험, §7 의 근거 폴더 밖을 고쳐야 하면 멈추고 알린다.

| 파일 | 자리 | 바꾸는 것 |
|---|---|---|
| `scripts/reil_c6_profile.py` | :32–33 뒤 | 세대 이름 둘 · `GENERATIONS` 를 더함 |
| | :149 · :156 · :167 · :171 | `cobyqa_options` 가 그 세대의 옵션 · 구현 파일을 씀 (합성 호출 포함) |
| | :222–228 · :237–242 · :254–260 · 머리 글 | `emit` · `check` 의 세대 인자 · `emit-v2` · `check-v2` |
| `scripts/reil_c5_pilot.py` | :658 · :688–697 · :845 | `options` 필수 · `impl` · `accepted` · `cmd_identity` 가 옵션을 적어 넘김 |
| `scripts/reil_c4_e3a.py` | :427–443 | `gen` 인자 (§4-6) |
| `scripts/reil_c4_h.py` | :74–75 | `OPTIONS_GEN` · `OPTIONS` · `DRY_OPTIONS` (0.1 · maxfev 50 · maxiter 100) 를 새 세대에서 |
| | :751 앞 | `shift_one` · `predict_start` 를 더함 |
| | :820–833 | §4-4 의 순서 — 옵션 읽기 · 예측 · `fun` 의 첫 문장에서 `x_first` |
| | :1144 | 세대를 넘김 |
| `scripts/reil_c4_hb.py` | :1422 | 세대를 넘김 (한 줄) |
| `scripts/reil_c4a_run.py` | :12–13 · :83–84 · :104 | 머리 글 · 봉인 · 승인된 판의 이 요청서 이름 (`IMPL_REQUEST_OPTS`) 을 더함 |
| | :114 · :123 · :1480–1490 · :1511 | 스키마 v2 · 옵션 메타 · v1 거부 |
| | :1197– | P3 에 부분 기록의 확인 넷 (§4-5) |
| | :1327–1364 · :1367–1427 | 행 무결성 셋 · 세는 수 |
| | :1730 · :1764–1774 · :1788 · :1795 · :1802–1803 | 세대 · `options_meta_a` · HEADER · 준비 결과 |
| | :1834–1844 · :1849 · :1901– | `_finish_a` — 끝의 옵션 다시 읽기 · 게시와 끝 기록의 옵션 메타 |
| `scripts/reil_c4a_launch.py` | :9 · :51–52 · :57–58 · :66 · :77–78 · :963–964 | §4-8 |
| 판정기 v4 (새 파일) | v3 의 :55 · :94–98 · :250– 에 해당하는 곳 | 항목 이름 둘 · 파일 이름 목록 둘 · 새 항목과 상수 (§4-7) |
| 외곽 v4 (새 파일) | v3 의 :82–86 | 파일 이름 목록 둘 (§4-8) |
| `.gitattributes` | 끝 | 후보 봉인 · 2b 근거 폴더를 바이트 그대로 두는 규칙 두 줄 |

- 옵션 v2 문서 §5-2 에 있던 경로 갱신 셋 (launcher :46 · 게이트 :31 · 외곽 :35) 은 할 일이 없어졌다. 순서 2a 가 같은 경로 문자열에 환경을 다시 만들었다 (원장 §208).
- 같은 표의 게이트 갱신은 **순서 3 으로 미룬다** (결과 보고서 정정 기록 §5). 그때도 지금 게이트를 고치지 않고 새 이름의 파일로 만든다. 지금 게이트는 위 표의 파일을 하나도 읽지 않으므로, 구현 뒤에도 그대로 쓸 수 있다.

## §6 시험

### 6-1. 새 시험 `tests/test_reil_c4a_opts2.py`

자료는 모두 가짜다. 실제 COBYQA 를 부르는 것은 T2 의 둘과 T7 의 셋뿐이고, 그때도 목적함수는 가짜 util 이다. K1 = `scipy.optimize.minimize` 의 실제 호출 상한 (매개변수마다). 산술만 하는 시험과, `minimize` 를 통째로 가짜로 바꾼 시험은 0 이다. 표에 없는 종류의 호출은 모두 0 이다. 마지막 칸은 구현 전 코드에서 날 실패의 종류를 소스로 짚은 **예상**이다. 구속력 있는 목록은 M1 에서 시험 이름마다 단계 · 예외형 · 난 자리까지 적어 커밋한다 (§7-1).

| 시험 | 매개변수 | 보는 것 | K1 | 구현 전 (RED) |
|---|---|---|---|---|
| `test_t01_sealed_starts_have_the_registered_counts` | 상자 2 | 배열 폴더의 MANIFEST 와 상자 (`h.region_bounds` = 봉인의 상자) 를 먼저 맞춘 뒤, r 0.1 에서 서로 다른 시작점 128 · 안 옮긴 행 88 · 두 seed 에 같이 있는 점 0. 대조로 r 1.0 에서 59 · 0 · 23 | 0 | AttributeError |
| `test_t02_the_first_fun_argument_equals_the_prediction` | 상자 2 × seed 2 | `h.run_phase_a` 로 봉인 시작점 64 씩. 가짜 util 이 첫 평가에서 오류를 내 한 번만 부른다. 시험이 `minimize` 바깥에서 `fun` 을 감싸 **첫 인자를 따로 복사**하고, 그 복사 = 행의 `x_first` = 행의 `x_base` = 시험의 참조 계산 (모두 정확히 같음) | 64 | KeyError |
| `test_t02_branch_values_and_their_neighbours` | 상자 2 | 정규화 ±0.95 · ±0.9 에 해당하는 원 단위 값과 그 양옆 표현 가능 값 (좌표 4 × 4 × 3 = 48) + 정확 경계 8. 같은 대조를 하고, 되돌린 뒤 어느 갈래로 갔는지도 기록 | 56 | KeyError |
| `test_t02_a_reused_buffer_and_later_calls_keep_the_first_point` | — | 가짜 `minimize` 가 예측과 다른 점 A 를 넘기고, 같은 버퍼를 B 로 바꿔 다시 부른다 → `x_first` 는 A. 덮어쓰기 · 버퍼 보관 · 예측 베끼기를 잡는다 | 0 | KeyError |
| `test_t02_a_failed_first_progress_notice_keeps_x_first` | — | 첫 진행 통지가 실패해 멈춘 부분 기록에도 첫 인자가 남음 | 0 | KeyError |
| `test_t03_one_dimension_keeps_more_than_three_images` | — | 유리수 격자 201 점 → 상 183 (r 1.0 이면 3) · 양 끝 · 중앙 · 내부점 | 0 | AttributeError |
| `test_t03_thresholds_and_their_neighbours` | 문턱 4 | 정규화 값 ±0.95 · ±0.9 와 그 양옆 (모두 12 값) 이 §3-3 의 기대값으로 감 | 0 | AttributeError |
| `test_t03_fixed_width_is_strict` | 폭 3 | 2 차원 상자에서 폭이 `tol` 바로 아래면 고정, 같거나 바로 위면 고정이 아님 | 0 | AttributeError |
| `test_t04_three_and_four_dimensions` | 차원 2 | −0.37 · 0.23 그대로 · −0.99 와 −0.96 은 모두 −1 이 되고 두 행이 남음 | 0 | AttributeError |
| `test_t04_clip_replacement_projection_and_fixed_stay_apart` | — | `hb.profile_starts` · `hb.seal_starts` 의 자르기 · 대체 기록과 새 칸이 섞이지 않음 | 0 | AttributeError |
| `test_t05_row_integrity` | 경우 26 | 실행기의 행 무결성. 받아들이는 7 은 세는 수까지, 거부하는 19 는 오류의 종류까지. `normal` 에는 A2 의 행이 하나 들어 있다 (넓은 상자로 계산해야 맞는 시작점) | 0 | 받아들이는 7 KeyError (세는 수) · 거부하는 19 AssertionError |
| `test_t05_structural_partials_are_mapped` | 경우 21 | 감시 반환의 `structural[]` ↔ 행의 부분 기록 (P3). 거부하는 16 은 걸린 항목 이름까지 보고, 예외가 나지 않고 그 wave 의 감시 줄이 남은 것도 본다 (표 11) | 0 | 받아들이는 5 통과 · 거부하는 16 AssertionError |
| `test_t05_judge_accepts_normal_folders` | 경우 7 | 온전한 실행 폴더에서 `phase_a.` 항목 17 (목록의 16 과 `phase_a.frame`) 을 이름으로 하나씩 참이라고 단언하고, 공통 항목 · `execution_validity` · 인계 목록 · 세는 수까지 본다 | 0 | FileNotFoundError |
| `test_t05_judge_start_match_refuses` | 경우 25 | 그 폴더의 사본에서 아래 표의 칸을 함께 바꾸고 해시를 모두 다시 적은 뒤, **`start_match` 만 거짓**이고 걸린 번호와 확인 이름이 표와 같음 · 나머지 항목은 모두 참 · `execution_validity` 거짓 · 인계 0 | 0 | FileNotFoundError |
| `test_t05_judge_reads_a_run_without_waves` | — | 준비가 마감을 넘겨 wave 없이 끝난 실행 폴더 (`SUPERVISOR_A.jsonl` 이 없다) → 새 두 항목은 참이고 `counts` 에 '볼 행 없음' · `phase_a.counts` 와 `execution_validity` 는 거짓 · 인계 0. 정상 실행 폴더의 사본에서 그 파일만 지우면 `start_match` 가 1 `unreadable` 로 거짓 | 0 | FileNotFoundError |
| `test_t05_judge_reads_broken_files` | 파일 15 | 온전한 폴더의 사본에서 그 파일을 `{` 한 글자로 바꾸고 해시를 다시 적는다 (`RUN_A` 는 출력의 마지막 줄). 판정기가 예외 없이 보고서를 냄 · 그 파일을 읽는 새 항목은 1 `unreadable` 로 거짓이고 읽지 않는 새 항목은 참 · `execution_validity` 거짓 · 인계 0 (표 9) | 0 | FileNotFoundError |
| `test_t05_judge_direct_cases` | 경우 3 | 판정기의 두 확인 함수를 바로 부른다 (폴더를 만들지 않는다). `accepts` — 정상 기록 39 를 모두 받아들임 / `refuses` — 거부 경우 146 에서 두 항목의 참 · 거짓 · 번호 · 이름이 모두 등록한 것과 같음 / `unreadable` — 파일 열다섯을 하나씩 없거나 꼴이 다른 것 다섯 (없음 · `{}` · `[]` · 글자 · 0) 으로 바꾼 75 에서 그 파일을 읽는 항목만 거짓. 먼저 경우의 수를 단언하고, 어긋난 것을 모두 모아 한 번에 견준다 | 0 | FileNotFoundError |
| `test_t05_judge_one_field_changes` | 파일 15 | 등록한 칸 표 (`FIELD_TABLE_v4.json`) 의 칸을 파일마다 모두 바꿔 넣어 본다 (모두 6,889 — 거부 5,424 · 받아들임 1,465). 항목 · 번호 · 이름이 표와 같음 ('읽지 못함' 은 거짓이기만 하면 된다). 보지 않는 칸도 넣으므로 표보다 더 거부하는 판정기도 떨어진다 | 0 | FileNotFoundError |
| `test_t05_judge_partial_changes` | 묶음 2 | 여러 곳에 적힌 사실의 자리를 일부만 바꾼 기록 (§4-10) 을 `facts_v4.py` 로 만들어 판정기의 두 확인 함수에 넣는다. 계산에서 본 기록 가운데 `for_test` 가 고르는 것만 쓴다 — 자리의 이름마다 처음 칸 하나 · 파일마다 그 파일의 자리 전부를, 두 방향으로 (고정한 사실은 모두 함께 바꾼 것까지). `diverging` — 갈리는 사실 102 · 기록 3,910 / `pinned` — 고정한 사실 57 · 기록 726. 모두 거부이고, 한 칸만 바꾼 것은 걸린 항목 · 번호 · 이름이 `FACTS_v4.json` 에 그 자리의 것으로 적힌 것임 | 0 | FileNotFoundError |
| `test_t05_judge_reads_the_real_stop_texts` | 쓴 쪽 3 | 지금 코드가 내는 중지의 글을 판정기의 확인 (9 의 `stop_text` · `rule_record` · `post_items`) 에 넣어 참. `monitor` — `mon.supervise` 를 가짜 시계와 대본 작업자로 돌림 (메모리와 디스크의 한도 · 첫 표본 지연 · 표본 없음 · 늦은 표본 · 표본의 예외 · 공백 · 측정 마감 셋 · 작업자가 본 마감 · 시작하지 못함 · 비정상 종료 · 구조 오류) / `rule` — `StopRule_A` (비용 투영 · 표본 형식 · unit 셋 · 규칙의 예외) / `runner` — `RunnerA` (사후 검사의 첫 실패 · 남은 시간이 모자란 wave). 새 프로세스 0 (`tests/test_reil_c4_0a_fix.py:150–219` 의 방법) | 0 | FileNotFoundError |
| `test_t05_synthetic_records_match_the_runner` | 바탕 2 | 구현한 실행기가 만든 폴더 (`complete` · `stopped`) 에서 실행기가 계산해 쓰는 기록 열의 칸 집합이, 근거 폴더의 모형이 지은 같은 이름의 기록의 것과 같음 (이름과 형). `HEADER` 와 `IDENTITY` 는 준비 단계의 값이 들어가는 것이라 뺀다 — 그 둘의 꼴은 2026-12-08 의 기록과 견주어 두었다 (§3-4) | 0 | FileNotFoundError |
| `test_t05_judge_center_row_needs_the_options_item` | — | 정확히 중앙에서 시작하는 합성 행에서 반경만 옛 값 → 시작점 확인은 참 · 옵션 확인은 거짓. 봉인 행에는 정확한 중앙이 없어 따로 본다 | 0 | FileNotFoundError |
| `test_t06_front_identity` | 경우 9 | 앞단 식별 (`e3a.identity` → `c5.env_identity`) — 받아들이는 2 · 거부하는 7 | 0 | AttributeError |
| `test_t06_c5_identity_needs_explicit_options` | — | `options` 에 기본값이 없음 (서명을 먼저 본다) · 빠뜨려 부르면 `TypeError` | 0 | AssertionError |
| `test_t06_back_check` | 경우 8 | `options_meta_a` — 받아들이는 1 · 거부하는 7 | 0 | AttributeError |
| `test_t06_prepare_a_passes_the_generation` | — | `prepare_a` 가 앞단 식별에 세대를 넘김 (앞 단계는 가짜 · 가짜는 받은 인자만 모으고 단언은 바깥에서 한다 — `prepare_a` 는 안에서 난 예외를 모두 바꿔 버린다 · 이름은 시험에 글자로 적어 견준다) | 0 | AssertionError |
| `test_t06_dry_entries_pass_the_generation` | 진입점 2 | `h.dryrun` · `hb.dryrun_b` 가 식별 함수에 새 옵션 여덟과 구현 파일 이름 다섯 (`models.py` 포함) 을 넘기고, 결과의 `full_c6_check` 가 `NOT_RUN` 임 | 0 | AssertionError |
| `test_t06_the_synthetic_call_uses_the_generation` | 세대 2 | `cobyqa_options` 의 합성 호출을 가로채 넘긴 옵션 여덟을 시험에 글자로 적은 표와 견줌 (세대는 위치 인자로 준다) | 0 | TypeError |
| `test_t06_dry_options_are_fixed` | — | `h.DRY_OPTIONS` 의 여덟 — 반경 0.1 · maxfev 50 · maxiter 100 과 나머지 다섯 | 0 | AssertionError |
| `test_t06_minimize_receives_the_recorded_options` | — | `minimize` 를 가로채 받은 옵션 = `options_received` = 새 세대 (0.1 을 글자로 적어 견준다) | 0 | AssertionError |
| `test_t06_judge_options_binding_refuses` | 경우 15 | T5 의 폴더에서 옵션 쪽을 아래 표대로 바꿈 → **`options_binding` 만 거짓**이고 걸린 번호와 확인 이름이 표와 같음 (`seal_manifest` 만 두 항목 모두 거짓 · 둘 다 1) · `execution_validity` 거짓 · 인계 0 | 0 | FileNotFoundError |
| `test_t07_first_call_error_keeps_x_first` | — | 평가 수 1 의 `solver_error` 행 | 1 | KeyError |
| `test_t07_no_call_is_recorded_as_unobserved` | — | 가짜 `minimize` 가 `fun` 전에 최적화기 쪽 오류 → `x_first` null + 까닭 · 평가 수 0 의 행. 오류의 출처가 SciPy 로 분류되도록 가짜 함수를 SciPy 경로의 파일 이름으로 만든다 | 0 | KeyError |
| `test_t07_a_structural_error_before_any_call` | — | `fun` 전에 구조 오류 → 부분 기록에 예측 다섯 칸 · `x_first` null + 까닭 | 0 | KeyError |
| `test_t07_structural_partial_keeps_x_first` | — | 첫 평가에서 우리 코드 오류로 멈춘 부분 기록 | 1 | KeyError |
| `test_t07_a_partly_fixed_box` | — | 한 좌표의 폭 0 — 첫 인자 = 예측 · `start_fixed` | 1 | KeyError |
| `test_t07_unsupported_inputs_are_refused` | 입력 6 | 모두 고정 · `scale` False · 반경 0 · 비유한 · 차원 · 뒤집힌 경계 → `ValueError` | 0 | AttributeError |
| `test_t07_an_unsupported_input_stops_with_a_partial` | — | 그런 입력을 받은 `run_local` 이 `minimize` 를 부르지 않고 (가짜 `minimize` 가 부른 횟수를 세고, 0 인 것을 바깥에서 먼저 단언) 구조 중지 · 부분 기록에 준 시작점과 받은 옵션이 남음 | 0 | AssertionError |
| `test_t08_exact_bounds_and_round_trips_are_not_moves` | — | 경계점 16 = 모두 False · 정규화 값이 바뀌는 넷과 원 단위 값이 달라지는 넷이 §3-3 의 두 집합 그대로 · G 를 어긴 시작점을 고치지 않음 | 0 | AttributeError |
| `test_f1_the_candidate_seal_is_the_registered_one` | — | 후보 봉인 폴더의 파일 11 · 등록 sha256 둘 · 나머지 9 = `NS` | 0 | FileNotFoundError |
| `test_f2_pinned_constants_match_the_committed_files` | — | 실행기의 봉인 상수 = 등록 값 (먼저 본다) · launcher · 판정기의 상수도 같음 · launcher 의 `EXTRA_EXECUTED` = 지금의 `reil_c6_profile.py` | 0 | AssertionError |
| `test_f2_frame_lists_agree` | — | launcher · 외곽 v4 · 판정기 v4 의 파일 이름 목록이 서로 같고, 증거 폴더에 두는 사본의 목록 (외곽 · 판정기) 도 같음. 그 이름의 파일이 모두 있고 v3 는 끝 기록기 하나뿐 | 0 | FileNotFoundError |
| `test_f3_outer_v4_is_outer_v3_except_for_names` | — | 머리 글과 이름 상수를 뺀 AST 가 v3 와 같음 | 0 | FileNotFoundError |
| `test_f4_judge_v4_keeps_the_old_items` | — | E 단계 결과 = v3 · 목록의 옛 항목 14 와 `phase_a.frame` 그대로 + 둘 · 빈 폴더에서 새 둘 다 거짓 | 0 | FileNotFoundError |
| `test_f5_the_old_generation_is_kept` | — | `COBYQA_OPTIONS` 의 값 8 · `c5.OPTIONS` = 옛 세대 · `gen` 없는 `e3a.identity` 가 옛 세대의 옵션을 적어 넘기고 `full_c6_check` 는 지금처럼 "CREDITED…" | 0 | AttributeError |
| `test_f6_implementation_requests_are_not_execution_requests` | — | launcher 의 사전 점검에서 승인 문제와 환경 탐침을 문제 없음으로 바꿔 둔다. 보통 경로에서는 문제 목록이 비고, 두 구현 요청서 (C4-A 의 것과 이 요청서) 의 경로에서는 저마다 그 경로의 문제 **하나만** 남음. 자식 실행 0 | 0 | AttributeError |
| `test_f7_store_and_end_record_carry_the_options` | — | 세 곳의 메타가 같음 (`STORE_A` 를 먼저 본다) · v1 스키마 거부 | 0 | KeyError |
| `test_f7_options_read_again_at_the_end` | 경우 2 | 끝에서 옵션이 바뀜 · 봉인을 읽지 못함 → 예외 없이 끝 기록이 써지고, 까닭이 적히고, 유효성 false (`END_RECORD.options_error` 를 먼저 본다) | 0 | KeyError |
| `test_f8_the_judge_unit_table_matches_the_plan` | — | 판정기에 적힌 unit 이름 77 = `h.units()` (순서까지). 판정기의 계획 함수에 그 표와 미실행 22 를 준 **줄이지 않은 계획** (wave 12 · 작업 7,040) 이 시험이 따로 만든 계획과 작업마다 같음 — wave · 신원 아홉 · `x0` | 0 | FileNotFoundError |
| `test_f8_the_judge_accepts_full_size_records` | 기록 3 | unit 77 의 표를 그대로 둔 판정기에 전체 크기의 합성 기록을 넣는다. `full_complete` — 두 항목 참 · `checked` 7,040 / `full_stopped_at_row_9` — 참 · 6,790 (완료 6,789 · 부분 기록 1) / `full_without_the_rho_of_row_10` — 참 · 6,912. 인계 목록도 모두 견준다 (표 5) | 0 | FileNotFoundError |
| `test_f8_the_judge_uses_each_regions_own_box` | — | A2 와 A0 에 저마다의 상자를 쓰는지 **시험에 글자로 적은 값**과 견준다. 전체 계획의 작업 256 (`J_V\|A2\|0` · `run_id` 0): `x_base` = [0.7919395063072443, 1.44, 1.215309750288725, 0.8275258932262659] · `start_projected` = [] 인 행을 받아들이고, A0 의 상자로 만든 행 ([0.7919395063072443, 1.1, 0.5, 0.8275258932262659] · [1, 2]) 은 6 `start_value` 로 거부한다. 대조는 작업 5632 (`rho\|A0\|0` · `run_id` 0): `x_base` = [0.8049747942946852, 1.07, 0.4295391631964594, 0.663762946613133] · [] 를 받아들인다 | 0 | FileNotFoundError |

- 함수는 51, 시험 이름 (매개변수마다) 은 모두 210 이다. 실제 COBYQA 호출의 합 상한: 4 × 64 + 2 × 56 + 3 = **371** (v1 – v3 와 같다).
- **오래 걸리는 셋.** 모형의 판정 함수로 한 프로세스에서 재니 `test_t05_judge_direct_cases` 와 전체 크기 셋이 33 s, `test_t05_judge_one_field_changes` 가 240 s, `test_t05_judge_partial_changes` 가 262 s 였다 (이 컨테이너 · 파이썬 3.11). 사실의 시험은 한 사실의 기록만 들고 있는다 — 많이 쓴 때가 249 MiB 였고, 모두 들고 있으면 3 GiB 를 넘는다. 판정기 v4 의 시간은 재지 않았다. 2026-12-08 의 GREEN 은 120.6 s 였으므로, 판정기가 모형보다 두 배 느려도 M8 의 상한 1,800 s 안이다. 개발 실행에서는 파일이나 묶음을 골라 돌린다.
- **거부를 보는 시험은 까닭까지 단언한다.** 행 무결성은 오류의 종류, P3 은 항목 이름, 판정기의 두 항목은 걸린 번호와 확인 이름, 앞단 식별과 뒤쪽 확인은 문제 글이나 예외 글에 든 이름 (옵션 · 파일 · 세대 · 표지) 을 본다. 다른 까닭으로 우연히 거부된 것을 통과로 세지 않기 위해서다.
- 시험이 쓰는 기대값은 시험 파일 안의 **따로 쓴 참조 계산**으로 만든다 (구현 함수로 기대값을 만들지 않는다). 매개변수 목록은 구현에 기대지 않는다 — 수집은 구현 전에도 된다.
- **가짜로 바꾼 함수 안에서는 단언하지 않는다.** 받은 인자만 모으고 바깥에서 견준다. 구현이 예외를 잡아 바꾸는 자리에서 단언이 묻히지 않게 하기 위해서다.
- 옵션 세대를 받는 시험은 새 이름 (`prof.OPTS_V1` · `prof.OPTS_V2`) 을 첫 줄에서 읽는다 → 옛 코드에서는 `AttributeError`. 합성 호출의 시험만 세대를 글자로 적어 위치 인자로 준다 → `TypeError`.
- **예외는 근거 폴더의 기록을 쓰는 다섯이다** (`test_t05_judge_direct_cases` · `_one_field_changes` · `_partial_changes` · `test_t05_synthetic_records_match_the_runner` · `test_f8_the_judge_accepts_full_size_records`). 합성 기록 · 거부 경우 · 칸 표 · 사실 표는 시험 파일이 아니라 근거 폴더의 다섯 파일 (§2) 에서 가져온다. 시험은 먼저 그 sha256 을 맞춘다. 가져오는 것은 기록과, 구현 전에 등록해 둔 기대값이다. 모형의 판정 함수를 판정기 대신 쓰지 않는다. 다섯 가운데 넷째가 그 기록의 꼴이 실행기의 것과 같은지를 본다.
- 옵션 봉인이 필요한 시험은 `NS` 의 바이트와 §4-2 의 등록 바이트로 임시 폴더에 만든 봉인을 쓴다. 저장소의 후보 봉인 폴더에 기대는 시험은 `test_f1` 하나다.
- T2 의 점 기록 (원 단위 값 · 정규화 값 · 갈래 · 예측 · 행의 관측 · 시험의 관측) 은 `REIL_OPTS2_EVIDENCE` 를 준 실행에서만 근거 폴더에 쓴다.
- T3 의 183 을 좁은 float 구간에 강제하지 않고, 실제 다듬기 횟수를 늘리지 않는다 (옵션 v2 문서 §7).

**경우의 이름** (표에 '경우' 로 적은 것)

- `test_t05_row_integrity` — 받아들임 7: `normal` (A0 와 A2 의 행) · `first_call_error` · `no_call` (평가 수 0 · 까닭 있음) · `partial_normal` · `partial_no_call` · `interrupted_not_returned` (부분 기록이 돌아오지 않은 중단 행) · `not_started`.
- `test_t05_row_integrity` — 거부 19: `x_first_length` · `x_first_nonfinite` · `x_first_changed` · `x_base_and_x_first_changed` · `moved_flag_changed` · `center_options_only` (중앙 시작점 · 옵션만 다름) · `no_call_with_value` · `no_call_without_note` · `evaluated_without_value` · `evaluated_with_note` · `bool_in_x_base` · `bool_in_x_first` (예측이 정확히 1.0 인 좌표에 True) · `moved_flag_as_int` · `prediction_missing` (다섯 칸이 없는 옛 꼴의 행) · `partial_not_dict` · `partial_x_base_and_x_first_changed` · `partial_options_changed` · `partial_no_call_with_value` · `partial_prediction_missing` (시작점을 적기 전에 멈춤).
- `test_t05_structural_partials_are_mapped` — 받아들임 5: `normal` · `event_without_a_number` (비용 규칙의 예외) · `worker_event_without_a_number` (작업자 자체의 예외) · `first_notice_failed` (감시의 하한 0 · 평가 수 1) · `partial_with_nan` / 거부 16: `entry_without_partial` · `row_without_partial` · `row_differs_from_entry` · `entry_for_an_unplanned_task` · `row_partial_without_entry` · `identity_changed` (아홉 칸을 하나씩 바꿔 모두 모은 뒤 견준다) · `fewer_evaluations_than_observed` · `boolean_task_number` · `entry_twice` · `copies_differ_in_type` (한 사본의 1 을 true 로) · `optimizer_event_without_a_number` (`origin` "ours" · `stage` "optimize" 인데 번호가 없음 — 표 3 의 반례) · `worker_event_with_a_stage` · `event_without_a_number_but_with_a_partial` · `entry_is_not_a_dict` · `malformed_lower_bound` (`n_eval_observed` 의 꼴) · `count_is_not_an_integer`.
  걸리는 항목은 `entry_without_partial` · `entry_for_an_unplanned_task` · `boolean_task_number` · `optimizer_event_without_a_number` · `worker_event_with_a_stage` · `event_without_a_number_but_with_a_partial` · `entry_is_not_a_dict` 일곱이 `partial_entry`, `identity_changed` 가 `partial_identity`, `fewer_evaluations_than_observed` · `malformed_lower_bound` · `count_is_not_an_integer` 셋이 `partial_eval_bound`, 나머지 다섯이 `partial_pair` 다.
- `test_t05_judge_accepts_normal_folders` — 받아들임 7: `complete` (wave 4 · unit 10 인계) · `stopped` (둘째 ρ wave 의 구조 중지 · 끝난 unit 8 만 인계 · 돌려받은 부분 기록 하나와 돌려받지 못한 행 하나 · 셋째 ρ 는 미실행) · `no_call_row` (한 unit 이 일치 127 + 미관측 1 이고 그대로 인계) · `stopped_no_call_partial` (부분 기록의 평가 수 0) · `rho_precondition` (한 행의 J_D 에 유효한 증인이 없어 그 ρ 만 건너뜀 · wave 3 · unit 9 인계) · `last_wave_not_started` (남은 시간이 모자라 마지막 ρ 의 wave 를 시작하지 않음 · wave 4 · unit 9 인계) · `first_wave_stop_no_call` (첫 wave 에서 한 작업이 평가 전에 구조 중지 · 부분 기록 하나를 돌려받음 · 인계 0 — AF2).
- `test_t05_judge_direct_cases` — `accepts` (정상 기록 39) · `refuses` (거부 경우 146) · `unreadable` (75).
- `test_t06_front_identity` — 받아들임 2: `new_options_new_seal` · `old_options_old_seal` / 거부 7: `new_options_old_seal` · `old_options_new_seal` · `models_file_changed` · `impl_name_missing` · `gen_omitted` · `unknown_gen` · `accepted_false`.
- `test_t06_back_check` — 받아들임 1: `match` / 거부 7: `old_seal` · `impl_name_missing` · `unknown_gen` · `accepted_false` · `all_documented_false` · `non_radius_option_differs` · `manifest_entry_differs`.
- `test_f7_options_read_again_at_the_end` — 거부 2: `changed` · `unreadable`.

**판정기의 거부 경우 — 폴더로도 보는 40.** 표는 `cases_v4.py` 가 바꾸기 앞뒤의 두 기록을 견주어 적은 것이다 (원문 `cases_v4.out.txt`). 바탕의 이름은 정상 기록의 것이다.

- **칸의 표기:** `[]` 는 목록의 한 자리, ×n 은 바뀐 자리의 수다. 행의 칸은 `STORE_A` 와 `ROWS_A` 의 같은 작업에서 함께 바꾼다.
- **작업 번호** 는 줄인 unit 표 (아래) 의 것이다. 0 부터 unit 마다 128 씩 — wave 1: `J_V|A0|0` · `J_V|A1|0` · `J_D|A0|0` · `J_V|A0|1` · `J_D|A0|1` · `J_V|A0|2` · `J_D|A0|2` · wave 2: `rho|A0|0` · wave 3: `rho|A0|1` · wave 4: `rho|A0|2`. 예: 작업 140 은 `J_V|A1|0` 의 `run_id` 12 이고, 1029 는 `rho|A0|1` 의 `run_id` 5 다.
- **해시:** 표의 칸을 모두 바꾼 뒤 다시 적는다 — `END_RECORD.records_before_end.files` 와 `RUN_A.record.files` 의 그 파일 · `STORE_A` 를 바꿨으면 두 기록의 `store_publish` (sha256 과 크기) · 끝으로 `RUN_A.record.files` 의 `END_RECORD.json`. 한쪽만 바꾸면 사본 확인이 먼저 걸려 보려던 확인을 보지 못한다. 짝이 빠진 것을 보는 경우만 한쪽을 바꾼다.
- **'다시 지음'** 은 실행기를 그 꼴로 다시 돌려 폴더를 새로 만든 것이다 (미실행 목록이나 가짜 감시의 반환을 바꾼다). 감시 줄 · 셈 · 무결성 · 규칙 기록 · 인계까지 앞뒤가 맞으므로 다른 확인이 먼저 걸리지 않는다.
- **나머지 항목이 모두 참인지도** 미리 보았다: 현행 판정기의 항목 가운데 기록만으로 정해지는 23 이 폴더로 보는 정상 7 과 거부 40 에서 모두 참이다 (`cases_v4.out.txt` 의 끝). v3 에서 폴더로 보던 `no_call_but_converged` 는 거기서 빠졌다 — 그런 행은 실행기의 행 무결성과 재검증에도 걸려 다른 항목까지 거짓이 된다. 함수를 바로 부르는 쪽에서 본다.

`test_t05_judge_start_match_refuses` (25)

| 걸리는 확인 | 경우 | 바탕 | 바꾸는 칸 |
|---|---|---|---|
| 1 `box_file` | `box_file` (MANIFEST 는 그대로 두고 상자 파일만) | `complete` | 재료 — `box_sha` |
| 1 `npy_files` | `npy_file` (파일 하나) | `complete` | 재료 — `npy_sha.sobol_A0_their_box_seed0.npy` |
| 1 `arrays_manifest` | `arrays_manifest` | `complete` | 재료 — `arr_sha` |
| 2 `not_run_reason` | `unit_hidden_wrong_reason` (`J_V\|A1\|0` 을 끝점 관문의 까닭으로 숨김) | — | 기록 전체를 그 꼴로 다시 지음 |
| 2 `not_run_reason` | `unit_hidden_data_gate` (같은 행의 J_D 와 ρ 를 함께 자료 관문으로 숨김) | — | 기록 전체를 그 꼴로 다시 지음 |
| 2 `rho_not_run_without_cause` | `rho_hidden` (앞 조건이 맞는 ρ 를 미실행으로) | — | 기록 전체를 그 꼴로 다시 지음 |
| 2 `rho_not_run_without_cause` | `rho_hidden_before_the_stop` (둘째 ρ 에서 중지된 실행에서, 이미 끝난 첫 ρ 를 미실행으로) | — | 기록 전체를 그 꼴로 다시 지음 |
| 4 `line_plan` | `supervisor_x0` (한 작업의 시작점) | `complete` | `SUPERVISOR_A` — wave 1: `task_run_x0.<번호>[][]` |
| 5 `row_identity` | `pair_swap` (두 작업의 번호와 시작점을 맞바꿈) | `complete` | `STORE_A` · `ROWS_A` — 작업 130 · 작업 131: `run_id` · `x0[]` ×8 |
| 5 `task_order` | `unit_swap` (`J_V\|A0\|0` 과 `J_V\|A1\|0` 의 행을 맞바꿈) | `complete` | `STORE_A` · `ROWS_A` — 작업 256 곳: `active.bounds` · `region` · `t_end` 등 10 칸 |
| 5 `task_order` | `row_order_in_unit` (이웃한 두 행의 자리를 바꿈) | `complete` | `STORE_A` · `ROWS_A` — 작업 133 · 작업 134: `fun` · `run_id` · `t_end` 등 13 칸 |
| 5 `task_order` | `duplicate_row` (앞 행을 한 번 더 넣음) | `complete` | `STORE_A` · `ROWS_A` — 작업 137: `fun` · `run_id` · `t_end` 등 11 칸 |
| 5 `task_order` | `missing_row` (`J_V\|A1\|0` 의 행 하나를 뺌) | `complete` | `STORE_A` — J_V\|A1\|0: `phase_a.<unit>` / `ROWS_A` — `rows` |
| 5 `rows_copy` | `rows_a_only` (한쪽 사본만) | `complete` | `ROWS_A` — 작업 77: `wall` |
| 6 `start_value` | `x_base_and_x_first_changed` | `complete` | `STORE_A` · `ROWS_A` — 작업 140: `x_base[]` · `x_first[]` |
| 6 `first_call` | `x_first_only` | `complete` | `STORE_A` · `ROWS_A` — 작업 140: `x_first[]` |
| 6 `start_value` | `moved_flag_only` | `complete` | `STORE_A` · `ROWS_A` — 작업 140: `start_moved[]` |
| 6 `no_call_value` | `no_call_with_value` (평가 수 0 의 오류 행으로 바꾼 뒤 `x_first` 에 예측을 적음) | `complete` | `STORE_A` · `ROWS_A` — 작업 140: `active` · `error` · `feasibility_class` 등 18 칸 |
| 6 `no_call_note` | `no_call_without_note` (평가 수 0 의 오류 행으로 바꾼 뒤 까닭을 지움) | `complete` | `STORE_A` · `ROWS_A` — 작업 140: `active` · `error` · `feasibility_class` 등 18 칸 |
| 6 `first_call` | `evaluated_without_value` (평가 수는 그대로 두고 `null` 로) | `complete` | `STORE_A` · `ROWS_A` — 작업 140: `x_first` |
| 7 `partial_start_value` | `partial_x_base_and_x_first_changed` | `stopped` | `STORE_A` · `ROWS_A` — 작업 1029: `structural_partial.x_base[]` · `structural_partial.x_first[]` / `SUPERVISOR_A` — wave 3: `structural[].partial.x_base[]` · `structural[].partial.x_first[]` |
| 7 `pair` | `partial_missing_in_row` (행의 사본만 지움) | `stopped` | `STORE_A` · `ROWS_A` — 작업 1029: `structural_partial` |
| 7 `pair` | `partial_missing_in_line` (감시 줄의 항목만 지움) | `stopped` | `SUPERVISOR_A` — wave 3: `structural` |
| 7 `partial_no_call_value` | `partial_no_call_with_value` (평가 수 0 의 부분 기록에 값) | `stopped_no_call_partial` | `STORE_A` · `ROWS_A` — 작업 1029: `structural_partial.x_first` / `SUPERVISOR_A` — wave 3: `structural[].partial.x_first` |
| 8 `handoff_unobserved` | `unit_never_observed` (`J_V\|A1\|0` 의 128 행이 모두 미관측인데 인계 목록에 있음) | — | 기록 전체를 그 꼴로 다시 지음 |

`test_t06_judge_options_binding_refuses` (15)

| 걸리는 확인 | 경우 | 바탕 | 바꾸는 칸 |
|---|---|---|---|
| 1 `seal_manifest` (두 항목 모두) | `seal_manifest` | `complete` | 재료 — `seal_sha` |
| 1 `options_file` | `options_file` (MANIFEST 는 그대로) | `complete` | 재료 — `opt_sha` |
| 2 `planned` | `planned_value` | `complete` | 재료의 `options.final_tr_radius.planned` · 봉인 MANIFEST 와 옵션 표의 sha256 이 적힌 자리 전부 (24) · 판정기의 고정값 둘 |
| 2 `documented` | `documented_false` | `complete` | 재료의 `options.scale.documented` · 봉인 MANIFEST 와 옵션 표의 sha256 이 적힌 자리 전부 (24) · 판정기의 고정값 둘 |
| 2 `accepted` | `accepted_false` | `complete` | 재료의 `accepted` · 봉인 MANIFEST 와 옵션 표의 sha256 이 적힌 자리 전부 (24) · 판정기의 고정값 둘 |
| 2 `implementation` | `implementation_names` | `complete` | 재료의 `implementation_files_sha256.scipy/_lib/cobyqa/models.py` · 봉인 MANIFEST 와 옵션 표의 sha256 이 적힌 자리 전부 (24) · 판정기의 고정값 둘 |
| 3 `meta` | `header_options` | `complete` | `HEADER` — `options.passed.<옵션>` |
| 3 `meta` | `store_options` | `complete` | `STORE_A` — `options.passed.<옵션>` |
| 3 `meta` | `end_options` | `complete` | `END_RECORD` — `options.passed.<옵션>` |
| 3 `meta` | `one_value_everywhere` (`final_tr_radius` 를 세 파일과 모든 행에서) | `complete` | `STORE_A` — `options.passed.<옵션>` / 작업 1280 곳: `options_received.<옵션>` / `ROWS_A` — 작업 1280 곳: `options_received.<옵션>` / `HEADER` · `END_RECORD` — `options.passed.<옵션>` |
| 4 `identity` | `header_generation` | `complete` | `HEADER` — `identity.options_generation` |
| 5 `schema` | `store_schema_v1` | `complete` | `STORE_A` — `schema` |
| 5 `schema` | `end_schema_v1` | `complete` | `END_RECORD` — `schema` |
| 6 `row_options` | `one_row` | `complete` | `STORE_A` · `ROWS_A` — 작업 140: `options_received.<옵션>` |
| 6 `partial_options` | `one_partial` | `stopped` | `STORE_A` · `ROWS_A` — 작업 1029: `structural_partial.options_received.<옵션>` / `SUPERVISOR_A` — wave 3: `structural[].partial.options_received.<옵션>` |

- '재료' 는 봉인과 배열의 파일이고 '고정값 둘' 은 판정기에 적힌 두 sha256 이다. 2 의 넷은 바꾼 봉인에 그 두 값과 기록에 적힌 sha256 을 모두 맞춘 뒤 본다 — 그래야 바이트가 아니라 칸의 확인이 걸린다.

**함수를 바로 불러서만 보는 106** (`test_t05_judge_direct_cases` 의 `refuses` 는 위의 40 과 이 106 을 함께 본다). ＋ 는 이 판에서 더한 것이다 (57). 경우마다의 바탕 · 작업 번호 · 바꾸는 칸은 `cases_v4.out.txt` 에 있다.

| 걸리는 확인 | 경우 |
|---|---|
| 시작점 1 `record_files` · 옵션 1 `record_files` | `record_file_changed_later` |
| 시작점 2 `not_run_reason` | `data_unit_hidden_alone` · `unknown_name_among_the_not_run` · `rho_hidden_as_a_gate` |
| 시작점 2 `rho_run_without_precondition` | `rho_run_on_a_zero_denominator` |
| 시작점 2 `rho_denominators` | `denominator_changed` · `denominator_for_a_rho_that_did_not_run` |
| 시작점 2 `waves_zero` | `waves_zero_without_the_deadline` · `waves_zero_with_leftovers` · `deadline_flag_with_waves` |
| 시작점 2 `stop` | `stop_only_in_the_last_line` · `stop_in_an_earlier_line` · `stop_without_a_cause` · `stop_seen_by_the_monitor_only` |
| 시작점 2 `rho_value` | `rho_value_does_not_follow_the_denominators` |
| 시작점 2 `valid_value` | `nan_component_in_a_valid_rho_row` ＋ · `nan_value_in_a_denominator_unit` ＋ |
| 시작점 3 `next_task_id` | `next_task_id_is_short` |
| 시작점 4 `uncalled_line` | `call_flag_only` · `uncalled_line_with_a_structural_list` · `finished_rows_in_an_uncalled_wave` · `uncalled_line_with_samples` ＋ · `started_row_in_a_wave_that_was_not_called` ＋ |
| 시작점 4 `line_count` | `one_line_missing` |
| 시작점 4 `uncalled_line` · 옵션 3 `rule_wave` | `call_flag_and_count` |
| 시작점 4 `called_line` · 옵션 3 `rule_wave` | `uncalled_wave_marked_as_called` |
| 시작점 4 `missing_stop` | `unfinished_rows_without_a_stop` · `entry_moved_to_an_earlier_line` |
| 시작점 4 `unit_verdict` | `finished_unit_marked_incomplete` · `over_900_s_called_within` ＋ · `over_900_s_called_within_and_the_check_erased` ＋ · `bad_wall_time_in_a_row` ＋ |
| 시작점 4 `call_counts` · 옵션 3 `maxfev` | `call_count_only` |
| 시작점 4 `row_reason` | `reason_replaced_except_in_the_rows` ＋ |
| 시작점 4 `post_checks` | `over_900_s_without_its_post_check` ＋ · `bad_wall_time_without_its_post_check` ＋ |
| 시작점 4 `line_time` | `called_with_59_s_left` ＋ · `wave_returned_before_it_began` ＋ |
| 시작점 4 `called_line` | `called_line_without_its_exit_codes` ＋ |
| 시작점 5 `unit_set` | `rows_of_a_unit_that_did_not_run` |
| 시작점 5 `row_state` | `unknown_row_state` ＋ |
| 시작점 5 `row_form` | `started_row_without_a_start_time` ＋ |
| 시작점 6 `no_call_termination` | `no_call_but_converged` |
| 시작점 6 `start_type` | `true_in_x_base` |
| 시작점 6 `first_call` | `true_in_x_first` |
| 시작점 6 `row_result` | `partial_on_a_finished_row` · `solver_error_with_a_result` ＋ |
| 시작점 6 `row_witness` | `witness_against_the_residuals` ＋ · `class_against_the_residuals` ＋ · `returned_point_moved_out_of_the_box` ＋ |
| 시작점 6 `eval_count` | `evaluation_count_is_not_an_integer` ＋ |
| 시작점 7 `partial_identity` | `partial_task_id_changed` · `partial_x0_changed` |
| 시작점 7 `partial_eval_bound` | `partial_count_erased` · `partial_count_is_text` ＋ |
| 시작점 7 `pair` | `partial_copies_differ_in_type` · `entry_twice` |
| 시작점 7 `entry_task` | `entry_number_is_true` · `entry_for_a_task_of_an_earlier_wave` · `returned_partial_without_a_number` · `returned_partial_made_an_unnumbered_event` ＋ |
| 시작점 7 `entry_partial` | `entry_without_partial` |
| 시작점 7 `structural_missing` | `returned_partial_erased_everywhere` |
| 시작점 7 `structural_reason` | `returned_partial_made_a_worker_event` ＋ · `first_of_two_events_erased` ＋ |
| 시작점 8 `handoff_list` | `finished_unit_dropped_from_the_handoff` · `unfinished_unit_in_the_handoff` |
| 시작점 8 `nothing_checked` | `nothing_checked` · `first_wave_not_started` |
| 시작점 9 `rule_copy` · 옵션 3 `rule_wave` | `rules_of_two_waves_swapped` ＋ |
| 시작점 9 `stop_text` | `reason_replaced_everywhere` ＋ · `sample_over_the_limit_erased` ＋ · `remaining_time_reworded_everywhere` ＋ · `post_check_count_reworded_everywhere` ＋ · `wave_returned_before_the_watch_stopped` ＋ |
| 시작점 9 `post_items` | `process_left_behind_erased` ＋ · `span_of_the_long_unit_changed_in_both` ＋ |
| 시작점 9 `resources_copy` | `sample_summary_changed_in_both` ＋ |
| 시작점 9 `rule_record` | `cost_projection_changed_in_both` ＋ · `unit_closed_before_its_last_row` ＋ |
| 시작점 10 `not_run_text` | `gate_reason_reworded_everywhere` ＋ · `rho_reason_reworded_everywhere` ＋ |
| 시작점 10 `store_copy` | `event_erased_and_renumbered` ＋ |
| 시작점 11 `integrity_copy` | `start_count_changed_in_both` ＋ · `integrity_called_bad_in_all_three` ＋ · `missing_columns_listed_for_a_good_row` ＋ |
| 시작점 11 `counts_copy` | `run_count_changed_in_both` ＋ |
| 시작점 12 `valid_pieces` | `late_return_called_valid` ＋ |
| 시작점 12 `identity_copy` | `changed_input_not_listed` ＋ · `input_already_different_at_the_start` ＋ · `failed_input_check_called_equal` ＋ |
| 시작점 12 `arrays_copy` | `arrays_changed_at_the_end` ＋ |
| 시작점 12 `deadline_copy` | `deadline_moved_in_all_three` ＋ · `recording_began_late_without_a_wave` ＋ |
| 시작점 12 `prep_time` | `no_wave_although_the_preparation_was_in_time` ＋ |
| 시작점 12 `approval_copy` | `time_limit_changed_in_one_approval_copy` ＋ |
| 시작점 12 `header_copy` | `gate_voltage_changed` ＋ |
| 시작점 12 `run_a_copy` | `output_over_the_limit_called_complete` ＋ |
| 시작점 12 `launcher_copy` | `size_check_failed_but_the_stage_is_complete` ＋ · `precheck_failed_but_the_run_was_handed_over` ＋ |
| 옵션 2 `all_documented` | `all_documented_false` |
| 옵션 3 `maxfev` | `rule_maxfev` |
| 옵션 3 `options_error` | `options_error_without_a_field` |
| 옵션 3 `rule_wave` | `rule_of_one_wave_written_twice` ＋ |
| 옵션 4 `identity` | `identity_with_problems` |
| 옵션 4 `seal_copy` | `seal_changed_at_the_end` ＋ |

**정상 기록 39** (`accepts`)

- 폴더로도 보는 일곱: `complete` · `stopped` · `no_call_row` · `stopped_no_call_partial` · `rho_precondition` · `last_wave_not_started` · `first_wave_stop_no_call`.
- v3 에 있던 나머지 열: `waves_zero` (폴더로는 `test_t05_judge_reads_a_run_without_waves` 가 본다) · `zero_denominator_rho_not_run` (분모가 0 이라 ρ 를 건너뜀) · `first_wave_stop_midway` · `stopped_after_all_rows_finished` (행은 다 끝났지만 unit 이 900 s 를 넘어 사후 검사로 멈춤) · `measurement_deadline` · `late_structural_after_the_deadline` (마감으로 멈춘 뒤 구조 중지의 부분 기록이 도착) · `partial_with_nan` · `first_notice_failed` · `stop_rule_event` · `two_partials`.
- 이 판에서 더한 유효한 실행 열넷: `partial_without_a_count` (부분 기록에 평가 수가 없음) · `stopped_in_reevaluation` · `two_different_errors` · `rule_event_before_a_partial` · `worker_event` (작업자 자체의 예외) · `deadline_seen_by_the_workers` · `wave_that_never_began` (부른 뒤 시작 전에 마감) · `cost_stop` · `unit_over_900_s` · `memory_stop` · `late_memory_sample` · `dead_worker` · `slow_unit_in_a_stopped_wave` · `rows_without_a_witness`.
- 유효하지 않지만 앞뒤가 맞는 여섯 (무효는 다른 항목이 말하고 인계는 0): `invalid_disk_stop` · `invalid_rule_error` · `invalid_bad_wall_time` · `invalid_process_left_behind` · `invalid_input_changed_at_the_end` · `invalid_returned_too_late`.
- 실행은 유효한데 launcher 의 뒤쪽 확인이 떨어진 둘: `launcher_size_check_failed` · `launcher_postcheck_failed`.

**판정기 시험의 바탕 폴더.** 실제 봉인 시작점으로 만든 온전한 실행 폴더 여덟 — `test_t05_judge_accepts_normal_folders` 의 일곱과, 준비가 마감을 넘겨 wave 가 0 인 것 — 을 한 번 만들어 경우마다 복사해 쓴다.

- 시험은 판정기 v4 파일을 가장 먼저 불러온다. 그래서 구현 전의 실패는 '그 파일이 없다' 하나다.
- `run/` 의 파일은 `c4a.execute_a` 가 가짜 감시로 만든다. 가짜 감시는 실제 감시가 적는 칸을 모두 낸다 — 표본 · 종료 코드 · 작업자의 끝 기록 · 마감 · 중지의 글. 하나라도 빠지면 정상 폴더가 4 나 9 에서 거부된다. 외곽 · launcher · 감시 조각 · 사전 점검 · 승인 블록의 기록과 출력의 마지막 줄은 시험이 합성한다. 저장소 · 봉인 · 배열 · 원장 · launcher 의 경로를 담은 판정기 상수는 불러온 모듈 위에서 임시 폴더로 돌린다.
- 77 unit 을 모두 쓰면 폴더마다 7,040 행이라 느리다. 그래서 폴더 시험에서는 불러온 판정기 모듈의 unit 표만 열하나로 줄인다: `J_V|A0|0` · `J_V|A1|0` · `J_D|A0|0` · `rho|A0|0` · `J_Vs|A0|0` · `J_V|A0|1` · `J_D|A0|1` · `rho|A0|1` · `J_V|A0|2` · `J_D|A0|2` · `rho|A0|2` (J_Vs 하나는 미실행). 영역 상자 둘 · 뒤 wave 셋 · 이름순과 다른 실행 순서 · 중지 앞뒤의 ρ 가 들어 있다.
- **줄인 표에서는 드러나지 않는 잘못이 있다** (표 5). 일부러 틀리게 쓴 모형 넷은 줄인 표의 시험 185 를 모두 통과했고, 전체 크기의 정상 기록에서만 드러났다 (§3-4). 그래서 전체 크기의 기록 셋 · 줄이지 않은 계획 · 영역의 상자를 `test_f8` 의 셋이 따로 본다.

### 6-2. 기존 시험의 수정

기존 단언을 지우거나 느슨하게 하지 않는다. 줄어드는 것은 하나이고 아래에 적는다.

| 파일 | 자리 | 고치는 것 | 구현 전 |
|---|---|---|---|
| `tests/test_reil_c4_0b2.py` | `test_b0_1` :201–236 | 행 전체를 견주는 세 기대값에 §4-4 의 칸 일곱을 더함. 그 시험의 시작점에서 `x_base` 의 넷째 값은 0.09999999999999998, `x_first` 의 넷째 값은 0.1 이다 (가짜 호출이 준 값을 그대로 넘긴다) | AssertionError |
| `tests/test_reil_c4a.py` | `_done` :75 | 완료 행에 일곱 칸과 `options_received`. 예측은 시험 파일 안의 따로 쓴 계산 (반경 0.1) 으로 만들고 구현 함수를 부르지 않는다 | 통과 (옛 코드는 보지 않음) |
| | :1462 (T17 의 평가 수 0 인 행) | `x_first=None` · `x_first_note="평가 0 회 (solver_error)"` 를 같이 적음. 시험의 기대 (오류 아님 · 인계 그대로) 는 그대로 | 통과 |
| | `_prep` :184 | `options_meta` · `options_now` | 통과 |
| | :909 · :918 · :926 | `options=` 를 넘김 | TypeError (그 두 시험) |
| `tests/test_reil_c5_pilot.py` | :46 | `os._exit(7)` → `os.kill(os.getpid(), 9)` (AE2) | 통과 |
| | `FAKE_UTIL` :24– · `test_05_global_stops` :277– | 두 자식의 시작을 확인한 뒤에 멈춘다 (AF3 · 표 10). 일곱 경우 모두 자식마다 가짜 목적함수가 처음 불릴 때, 갈래를 타거나 자기 전에 표지 파일을 하나 쓴다. 멈춤을 일으키는 쪽 (가짜 목적함수의 급종료와 구조 오류 · 가짜 메모리와 디스크 표본 함수) 은 두 표지가 다 있을 때까지 많아야 10 s **기다리기만 한다** — 모이지 않아도 예외를 내지 않고 하던 일을 한다. 두 표지가 있는지는 시험 본문이 `_orch` 에서 돌아온 뒤 **다른 단언보다 먼저** 본다. 없으면 '두 자식의 시작을 확인하지 못함' 으로 떨어진다. 한도 · 신호 · 기대하는 중지 사유 · 계수기의 상한은 그대로다 | 통과 |
| | :301–305 | `worker_exit` 일 때 `"exitcode -9"` 가 중지 사유에 있음 · 사유에 적힌 작업자의 끝 기록이 `worker_end` 에 없음을 더 봄 | 통과 |
| | `_sealed` :312 · :342 | 합성 봉인에 `accepted` · `all_documented` true · `options=dict(pl.OPTIONS)` 를 적어 넘김 | 통과 |
| `tests/test_reil_c6_profile.py` | :108 · :151 | 가짜 `emit` · `cobyqa_options` 가 세대 인자를 받음 | 통과 |
| `tests/test_c4a_callcount.py` | :38 · :44 · :179 · :197 · :256 · :275 · :541 · :599 · :643 · :729 | 격리한 자식을 띄우는 열 줄에 `-B` 를 더함 (AE3). 고친 뒤의 바이트는 미리 정한다: 55,095 B `60b3e4aa60b7ae1f3a07d6ef6ea7588d56b5fa60a841f5661089e1ca820643da` | 통과 |

- **AE2 로 줄어드는 것:** 종료 코드 7 처럼 양수로 끝난 작업자를 이 시험이 더는 만들지 않는다. C5 의 감시는 종료 코드의 부호를 가리지 않고 끝 기록의 유무를 본다 (`reil_c5_pilot.py:478–481`). 호출 계수기가 '신호 없이 끝 기록 없이 죽은 자식' 을 문제로 적는 규칙은 그대로다.
- 급종료 시험의 종료 신호는 많아야 4 번이다 (작업자 둘이 스스로에게 하나씩 · 부모의 종료 신호 하나 · 소유하지 않은 프로세스의 정리 하나 — 소스로 셈). 상한 5 는 그대로다.
- **AF3 의 까닭 (급종료 시험):** 계수기는 fork 한 자식마다 시작 기록이 정확히 하나이기를 요구한다 (`tests/c4a_callcount.py:959`). C5 의 부모는 자식을 띄운 바로 다음 바퀴에 멈출 수 있어서, 자식이 시작 기록을 쓰기 전에 종료 신호를 받을 수 있다. 표지는 목적함수 안에서 쓰므로 계수기의 시작 기록보다 늦다. 얼마나 잦은 일인지는 재지 않았다.
- **표지를 가짜 함수 안에서 확인하지 않는 까닭 (표 10):** C5 의 감시는 표본 함수의 예외를 '감시 실패' 로 적고 멈춘다 (`reil_c5_pilot.py:487–491` · `:503–507`). 가짜 표본 함수가 '표지가 없다' 는 예외를 내면 `monitor_fail` 은 기대한 사유와 같아져 통과해 버리고, 나머지에서도 그 예외가 다른 중지 사유로 바뀐다.
- **AE3 의 까닭:** 격리 모드 (`-I`) 의 자식은 `PYTHONDONTWRITEBYTECODE` 를 무시한다. §208 은 이 환경을 쓰는 실행을 모두 `-B` 또는 그 변수로 부르라고 했다. 실행 목록의 다른 시험 파일에는 `-B` 없이 격리 자식을 띄우는 줄이 없다.

### 6-3. 실행 목록과 호출 상한

- **실행 목록 16 파일 (순서까지 고정)** = 2026-12-08 GREEN 의 13 을 그때의 순서로 — `test_c4a_callcount.py` · `test_reil_c4_0a.py` · `_0a_fix` · `_0b1` · `_0b1_fix` · `_0b1_fix2` · `_0b2` · `_0b2_fix` · `test_reil_c4e.py` · `test_reil_c4e1_launch.py` · `test_reil_c4e1_runner.py` · `test_reil_c4e_fix.py` · `test_reil_c4a.py` — 그 뒤에 `test_reil_c4a_opts2.py` · `test_reil_c5_pilot.py` · `test_reil_c6_profile.py`.
  수집되는 이름은 352 + 210 + 43 + 20 = **625** 이고, 앞의 352 는 2026-12-08 의 목록 (`fe85bd73…`) 과 같아야 한다.
- **RED 여섯** = 같은 순서에서 `test_c4a_callcount.py` · `test_reil_c4_0b2.py` · `test_reil_c4a.py` · `test_reil_c4a_opts2.py` · `test_reil_c5_pilot.py` · `test_reil_c6_profile.py` — 이름 239 + 210 = **449**.
- 호출 계수기 `tests/c4a_callcount.py` (`d8916091…`) 는 고치지 않고 쓴다. 허용표는 2026-12-08 의 78 행 (`evidence/reil_c4a_impl_20261208/b0/ALLOW_A_TABLE.json` `dd58887f…`) 의 상한을 그대로 두고 새 파일로 만든다. 다른 것은 셋이다 — 위 표의 K1 행과 아래 C5 시험의 행을 더함 · 고정 스크립트 (`selfcheck_script_d`) 의 바이트를 198 B 에서 204 B `9937e96f14c16f182833e4cb9878030347754f7566e66b4d499f20f5436ca99c` 로 · `sources` 의 고친 시험 파일을 새 바이트로. 상한은 실행을 본 뒤 올리지 않는다.
- **`test_reil_c5_pilot.py` 의 상한** (처음 계수기에 들어간다 · 시험마다 · 매개변수마다):

  | 시험 (앞머리) | minimize | 새 프로세스 · git | 종료 신호 | fork |
  |---|---|---|---|---|
  | `test_02_` 의 여섯 (`util_error` · `an_error_inside_scipy` · `structural_errors` · `an_error_in_our_own_wrapper` · `a_reeval_error` · `unknown_option_warning`) 과 `test_03_nonfinite` | 1 | 0 | 0 | 0 |
  | `test_04_all_runs_complete` · `test_04_a_stop_before_start` · `test_04_the_measurement_boundary` | 4 · 3 · 6 | 0 | 4 | 2 |
  | `test_05_global_stops` | 4 | 1 (python `-c` 한 줄 — 코드 sha256 고정) | 5 | 2 |
  | `test_07_git_state` | 0 | 2 (git) | 0 | 0 |
  | `test_08_runs_and_reeval` | 2 | 0 | 0 | 0 |
  | 그 밖 | 0 | 0 | 0 | 0 |

- **보존된 util 사본:** 위 목록에는 `reviews/prereview_pybamm_reil_20261003/external/util_LFP.py.txt` (32,909 B · `bdf78273…`) 를 합성 곡선으로 부르는 시험이 있다 (`_0a` · `_0a_fix` · `_0b1` · `_0b1_fix` · `_0b2` · `test_reil_c5_pilot.py` :478). REIL 원자료와 `util_LFP.py` 원본은 읽지 않는다. 앞 다섯 파일은 2026-12-08 구현 때와 같고, `test_reil_c5_pilot.py` 의 적재 시험 하나가 더해진다. 이번에 다시 묻는다 (`AD2`).
- 실제 COBYQA 를 부르는 기존 시험 (`_0b1` · `_0b1_fix` · `_0b1_fix2` · `_0b2` 의 일부) 은 `h.DRY_OPTIONS` 를 쓰므로 0.1 에서 다른 길로 푼다. 반경에 매인 기대값은 소스에서 찾지 못했고 통과할 것으로 보지만, 확인한 적은 없다. 떨어지면 기대값을 맞추지 않고 알린다.

## §7 절차

### 7-1. 순서

시작 조건: 두 창이 이 요청서를 수용하고, 1저자가 승인하고, 그 승인을 원장에 적은 뒤.

| 단계 | 하는 일 | 무엇의 확인인가 | 시간 상한 |
|---|---|---|---|
| M0 준비 | 단계 실행기와 기록 확인 도구를 만들어 시스템 파이썬으로 자가 시험 (§7-2) 을 통과시키고 커밋한다. 그 실행기로 matplotlib 글꼴 캐시를 새 폴더에 한 번 만든다 (**기록 실행 1**) | 준비 | 120 s |
| M1 시험 고정 | 새 시험 · 고친 시험 · 허용표 · 기대 이름 목록 625 · RED 기대 목록을 커밋한다. **여기서 그 바이트를 고정한다** | — | — |
| M2 수집 | 16 파일을 수집해 시험 이름마다의 허용표를 만든다 (**2**). 수집한 이름이 기대 목록과 순서까지 같아야 한다 | 시험 준비 | 120 s |
| M3 RED | 구현 전 코드에서 여섯 파일을 돌려 기대 목록과 견준다 (**3**) | 시험이 빠진 기능을 잡는지 | 600 s |
| M4 구현 | §5 의 표대로 고치고 커밋한다. 시험 파일은 고치지 않는다 | — | — |
| M5 `emit-v2` | 후보 봉인을 만들고 (**4**) 등록 값과 견준 뒤 `W1_DIFF.json` 과 함께 커밋한다 | 새 옵션의 봉인 | 180 s |
| M6 `check-v2` | 다시 만들어 그 폴더와 바이트로 견준다 (**5**) | 새 옵션의 봉인 | 180 s |
| M7 `check NS` | 고친 스크립트의 옛 세대 경로가 옛 봉인과 같은 바이트를 내는지 본다 (**6**) | 고친 코드가 옛 세대를 보존하는지 — §208 의 `check` 인정과 무관 | 180 s |
| M8 GREEN | 깨끗한 커밋에서 16 파일을 한 번 돌린다 (**7**) | 고친 코드의 시험 | 1,800 s |
| M9 마무리 | 끝 게이트 1 회 → 결과 보고서 · 원장 · 두 창 결과 검토 준비 | 환경이 그대로인지 | — |

- **M1 에서 정하는 것:** ① 기대 이름 목록 — 수집하지 않고 시험 파일의 글자에서 만든다 (2026-12-08 의 352 + 새 210 + C5 43 + C6 20). ② RED 기대 목록 — 이름마다 단계 (준비 · 실행 · 정리) · 결과 · 예외형 · 예외가 난 자리 (계수기가 적는 마지막 프레임의 파일 · 줄 번호 · 함수). 한 줄이 여러 칸을 읽는 자리의 `KeyError` 는 pytest 출력에 적힌 칸의 이름까지. ③ 허용표와 고친 시험 다섯의 sha256. `tests/test_c4a_callcount.py` 는 §6-2 에 미리 적은 바이트여야 한다.
- **M1 에서 시험을 더할 수는 있다.** 까닭을 적고, K1 의 합 371 을 올리지 않고, 위의 수를 새 수로 다시 적는다. §6 에 적은 시험을 빼거나 · 줄이거나 · 뜻을 바꿔야 하면 멈추고 알린다.
- **M3 의 비교:** 이름마다 단계 · 결과 · 예외형 · 자리 · 칸의 이름이 기대 목록과 같아야 한다. 종류가 같아도 자리나 줄이 다르면 다른 까닭으로 떨어진 것이므로 멈춘다.

### 7-2. 모든 실행에 공통

- **범위.** 2026-12-01 정정 기록은 실행 직전 확인을 C4-A 의 실행에만 적었다. 여기서는 **2b 의 모든 실행** (위의 기록 실행 일곱과 §7-3 의 개발 실행) 으로 넓힌다.
- **실행의 뜻 (AG2 로 정함 · 표 4).** 2b 의 코드 (고친 스크립트 · 판정기 v4) 나 시험을 부르는 명령은 어느 파이썬이든 실행이다. 단계 실행기와 기록 확인 도구 자신 · M0 의 자가 시험 (가짜 게이트와 가짜 명령) · git · 해시 계산은 실행이 아니다.
  - 그래서 시스템 파이썬으로 판정기만 불러 보는 것도 개발 실행이다 — 번호 폴더 · 직전 게이트 · 20 번 · 60 분 (§7-3).
  - [우리] 재구축한 환경의 파이썬을 부르는 명령은 2b 의 코드를 부르지 않아도 실행으로 친다. M0 의 글꼴 캐시가 그 하나다 (기록 실행 1).
- **실행 하나의 순서** — 단계 실행기가 매번 이 순서로 한다.
  1. 멈춤 표지가 있거나 같은 이름의 기록이 이미 있으면 거부한다.
  2. §2 의 **네 식별** (게이트 · 대조기 · `env_profile.py` · `NS` 의 MANIFEST) 의 바이트를 확인한다.
  3. 저장소 뿌리에서 고치지 않은 게이트를 새 보고서 파일로 한 번 부른다: `/usr/bin/python3.11 -I -B bms-balancing/scripts/reil_c4a_env_gate.py --out <새 파일>`
  4. **통과의 뜻:** rc 0 · 보고서의 `kind` 가 `C4A_ENV_GATE` · `ok` true · `tool_sha256` = 게이트의 고정값 · 검사가 정확히 여덟 (`pins` · `interpreter` · `deb` · `libc` · `records` · `installed` · `unlisted` · `seal`) 이고 저마다 `ok` true · `n_problems` 0 · `problems` 가 빈 목록 · `tool_error` 없음. 이때만 명령을 띄운다.
  5. 명령이 끝나면 남은 자손 프로세스를 확인하고 끝 기록을 쓴다.
- **통과가 아닐 때** — §208 의 문안대로 나눈다. rc 2 는 보고서가 없는 것이 보통이므로 먼저 가른다. 셋 모두 멈춤 표지를 남기고, 표지가 있으면 그 뒤의 어떤 실행도 (기록 · 개발) 시작하지 않는다.

  | 경우 | 처리 |
  |---|---|
  | 네 식별 가운데 하나라도 다르거나 없음 · 보고서에 `TOOL_ERROR` 밖의 문제가 하나라도 있음 (rc 1 이든 3 이든) | **무효** — 결속과 `check` 인정이 함께 끝난다. 다시 설치하거나 고치지 않는다. 새 C4-ENV 승인이 필요하다 |
  | 문제가 모두 `TOOL_ERROR` · 게이트 자신의 예외 · 시간 초과 · 신호 종료 · 보고서가 없거나 꼴이 다름 | **보류** — 까닭을 보고하고 1저자가 정할 때까지 결속을 쓰지 않는다 |
  | rc 2 (사용법 · 보고서 파일이 이미 있음) | 무효가 아니다. 그 실행을 멈추고 알린다 |

- **두 가지를 나눠 적는다.** 게이트는 **옛 기준** (고치지 않은 게이트와 `NS`) 의 환경 확인이다. 고친 옵션 코드가 맞다는 근거는 M5 – M8 이고, 게이트 통과를 그 근거로 쓰지 않는다.
- **단계 실행기와 기록 확인 도구** (`evidence/reil_opts2_impl_20261223/tools/` 의 `run_stage.py` · `check_records.py` · 표준 라이브러리만): 명령 · 환경 · 시간 상한은 파일 안에 고정한다. M0 의 자가 시험은 가짜 게이트와 가짜 명령으로 아래를 하나씩 본다 — 게이트 rc 0 · 1 · 2 · 3 (도구 오류만 · 다른 문제가 섞임) · rc 0 인데 문제 목록이 비어 있지 않음 · 보고서 없음 · 네 식별 가운데 하나가 다름 · 멈춤 표지 · 같은 이름의 기록 · `-B` 를 더하기 전의 계수기 시험 파일이 든 실행 · 시간 상한을 넘긴 명령 · 개발 실행 21 번째 · 누적 60 분 초과 · 끝 기록이 없는 개발 폴더 · 시작 기록조차 없는 폴더 · 지우거나 건너뛴 개발 번호 · `gates/` 에만 남은 20 번째 개발 실행 · 게이트가 남은 시간을 다 쓴 실행 (명령의 시작 0) · 판정기만 부르는 개발 실행 (색인 · 번호 폴더 · 게이트 원문 셋에 모두 남고 명령의 시작은 1) 과, 같은 명령이 20 번을 다 쓴 뒤 · 게이트가 떨어졌을 때 · 남은 시간이 없을 때 (셋 모두 명령의 시작 0) · 음수나 유한하지 않은 시간 · 이름 하나가 빠진 GREEN · 이름 중복 · 마지막 이름의 실행 단계가 빠진 GREEN · 정리 단계가 빠진 GREEN · 중단 까닭이 적힌 GREEN · 종료 값이 0 이 아닌 GREEN · RED 의 결과를 GREEN 으로 다시 쓴 것 · 개발 기록을 기록 실행으로 바꿔친 것.
- **원문을 두는 곳:** `evidence/reil_opts2_impl_20261223/` — 게이트의 보고서 원문과 종료 상태는 `gates/`, 단계의 기록은 단계 이름의 폴더, 개발 실행은 `dev/`.
- **환경 변수:** `HOME` `/root` · `PATH` `/usr/bin:/bin` · `LANG` `C.UTF-8` · `PYTHONDONTWRITEBYTECODE` `1` · pytest 단계만 `PYTHONPATH` = `R/pytest_t` · `TMPDIR` 과 `MPLCONFIGDIR` = `SP₀` 와 `R` **밖의 새 폴더** (경로를 기록). 기록 실행의 `MPLCONFIGDIR` 은 M0 에서 만든 글꼴 캐시 폴더이고, 실행 앞뒤로 그 파일들의 sha256 이 M0 에 적은 것과 같은지 본다. 파이썬 명령에는 모두 `-B` 를 붙이고, pytest 는 `-B -m pytest -p no:cacheprovider` 로 부른다. 네트워크는 쓰지 않는다. `site-packages` 와 `pytest_t` 안에는 쓰지 않는다.
- 기록 위치를 받는 시험이 있어 환경 변수를 더 준다: M8 에 `REIL_C4_FIX_EVIDENCE` (근거 폴더의 `fix_outcome/`) 와 `REIL_C4_FIX_STEP` (`opts2_green`) — 없으면 `test_reil_c4_0a_fix.py` 의 기록용 시험이 실패한다 — 와 `REIL_OPTS2_EVIDENCE` (`t2_points/`). 개발 실행에서는 `dev/` 아래의 그 번호 폴더를 준다.
- **실행마다 적는 것:** 띄우기 전에 명령 · 환경 · 시간 상한 · HEAD · 작업트리 상태 · 시작 시각. 끝난 뒤에 끝 시각 · rc · 표준 출력과 오류의 크기와 sha256 · 만들어진 파일의 목록과 sha256 · 남은 자손 프로세스 · 인덱스에 올라간 파일의 목록.
- **확인 도구** ([A]`CI-N1`): 위 값은 목록이 비었는지 · 크기와 sha256 이 맞는지를 칸으로 직접 본다. 결과 보고서의 숫자는 기록에서 읽어 넣고, 기록에 없는 값을 손으로 적지 않는다.

### 7-3. 개발 실행 (AE4 · AF3 으로 정함)

- 시험과 구현을 쓰는 동안 같은 환경에서 돌려 보는 실행이다. 판정기만 따로 돌려 보는 것도 여기에 든다 (§7-2 의 '실행의 뜻'). **판정에 쓰지 않는다.** 판정은 기록 실행 한 번씩만으로 한다.
- **상한:** 합쳐서 20 번 · 게이트를 넣은 실행 시간의 합 60 분.
- **다시 세기:** 실행마다 `dev/01/` – `dev/20/` 의 새 폴더를 쓰고, 시작하기 전에 `dev/INDEX.jsonl` 에 번호와 시각을 한 줄 먼저 적는다 (디스크까지 쓴다). 단계 실행기는 새 실행을 시작할 때마다 횟수와 걸린 시간을 기록에서 다시 센다.
  - **번호는 셋이 같아야 한다:** 색인의 번호 · `dev/` 의 폴더 · `gates/` 에 남은 개발 실행의 게이트 원문. 1 부터 빈 곳 없이 서로 같지 않으면 거부한다 (폴더를 지웠거나 · 번호를 건너뛰었거나 · 게이트만 부른 것).
  - **마감은 하나이고 게이트를 부르기 전에 정한다:** 60 분에서 그때까지의 합을 뺀 값과 그 단계의 상한 가운데 작은 쪽. 게이트도 그 시간을 쓴다. 게이트가 끝났을 때 남은 시간이 없으면 명령을 띄우지 않는다.
  - 끝 기록이 없는 폴더는 그 실행의 상한을 모두 쓴 것으로, 시작 기록조차 없으면 1,800 s 로 센다. 시간은 단조 시계로 재고, 음수이거나 유한하지 않은 값이 적혀 있으면 거부한다. 21 번째와 60 분을 넘는 시작은 거부한다.
- **나누기:** `TMPDIR` · `MPLCONFIGDIR` 도 기록 실행과 다른 폴더를 쓴다. 게이트는 똑같이 매번 부르고, 실패한 실행도 모두 남긴다. `emit-v2` 를 해 볼 때는 저장소 밖에 쓴다.
- **글꼴 캐시 (AF3):** M0 에서 만든 캐시를 번호 폴더로 복사해 쓰고, 복사한 파일의 sha256 을 적는다. 한 방향이다 — 개발 실행의 캐시를 되돌려 쓰지 않는다. 캐시가 비어 있으면 가짜 util 을 부르는 시험이 글꼴 목록을 만들려고 새 프로세스를 띄우고, 계수기가 그것을 막는다 (원장 §153 – §154).
- **격리 자식이 든 시험 (AF3):** `tests/test_c4a_callcount.py` 는 `-B` 를 더한 열 줄 (AE3) 과 새 허용표를 갖춘 뒤에만 개발 실행에 넣는다. 단계 실행기는 이 파일이 든 명령을 띄우기 전에 그 sha256 이 §6-2 에 적은 값과 같은지 보고, 다르면 거부한다 (기록 실행도 같다).
- **때는 둘이다.** M0 과 M1 사이에는 옛 코드에서 시험을 돌려 보고, M4 동안에는 구현을 돌려 본다. M1 뒤에는 시험 · 허용표 · 기대 목록을 고치지 않는다. 고쳐야 하면 멈추고 알린다.

### 7-4. 멈춤

- 기록 실행은 일곱이고 단계마다 **한 번**이다. 재시도하지 않는다.
- 아래 가운데 하나라도 나오면 그 자리에서 멈추고 1저자에게 알린다: 게이트가 통과가 아님 (§7-2) · 수집한 이름이나 시험 결과가 기대와 다름 · 등록 값과 다른 봉인 바이트 · 설명 안 된 차이 · 호출 상한이나 시간 상한을 넘음 · 남은 자손 프로세스 · §5 에 적은 범위 밖을 고쳐야 함 · 허용 오차가 필요해 보임.
- 게이트가 환경의 차이를 알리면 §208 의 규칙이 앞선다.

## §8 통과 조건

1. 기록 실행 일곱마다 직전 게이트가 §7-2 의 뜻으로 통과한 원문이 있고, 끝 게이트도 같다.
2. M2 에서 수집한 이름 625 가 M1 의 기대 목록과 순서까지 같다.
3. RED 의 결과가 기대 목록과 이름마다 같다 (단계 · 결과 · 예외형 · 난 자리와 줄 · 칸의 이름).
4. 후보 봉인의 sha256 이 등록 값과 같고, 나머지 아홉 파일이 `NS` 와 같다. 차이표에 설명 안 된 차이가 0 이다.
5. `check-v2` 와 옛 세대 `check NS` 가 모두 `check OK` · rc 0 이다.
6. GREEN 이 **전체를 끝까지** 돌았다. 계수기의 기록에서 칸으로 본다: `items` = M2 의 625 (순서까지 · 중복 0) · `results` 의 이름이 `items` 와 빠짐없이 같음 (차례는 보지 않는다 — 파일에는 이름순으로 적힌다) · **이름마다 준비 · 실행 · 정리 셋이 모두 있고 모두 `passed`** · 단계 이름 `GREEN` · `not_run` 0 · `problems` 0 · `stopped` 가 `null` · 적힌 `exitstatus` 와 실제 종료 값이 모두 0. 건너뜀은 수집 때의 허용된 하나 (`test_reil_c4e1_runner.py` 모듈) 뿐이고, 호출 상한을 넘은 것이 0 이다. M3 이나 개발 실행의 결과를 대신 쓰지 않는다.
7. T2 의 368 점에서 시험이 따로 본 첫 인자 · `x_first` · `x_base` · 참조 계산이 모두 정확히 같고, 점 기록의 수가 368 이다. 계수기에 적힌 실제 `minimize` 호출 수도 이름마다 64 · 64 · 64 · 64 · 56 · 56 이다.
8. §4-9 의 파일과 §5 에 적은 범위 밖의 파일의 바이트가 그대로다. 시험 파일의 바이트가 M1 때와 같다.
9. 개발 실행이 20 번 이하 · 합 60 분 이하이고 (§7-3 대로 다시 센 값 · 게이트 원문과 번호가 맞음), 그 기록이 판정에 쓰이지 않았다. 모든 실행의 남은 자손 프로세스가 0 이고, 원문의 크기와 sha256 이 기록과 맞는다.

## §9 밝힐 것

1. **E1 launcher 는 이 뒤로 이 브랜치의 끝 코드에서 돌지 않는다.** `scripts/reil_c4e1_launch.py:93–94` 가 고치기 전 프로필 스크립트의 sha256 을 고정해 두었기 때문이다. E1 은 끝났고 (원장 §122), 재현은 그 커밋에서 한다. 봉인 · 재구축 실행기 (`reil_c4_env_reseal_run.py` · `reil_c4_env_rebuild_run.py`) 도 옛 스크립트의 sha256 을 고정해 같은 처지다. 환경이 무효가 되면 재구축 실행기도 새로 승인받아 고쳐야 한다.
2. **건조 실행 (`h.dryrun` · `hb.dryrun_b`) 은 C4-B 구현 요청까지 쓰지 못한다.** 배열 기록 `ARRAYS.json` 이 적은 옛 봉인 (`reil_c6_rebuild_20261013` · `4f120948…`) 은 옵션이 달라 거부되고, 새 봉인은 그 기록과 달라 거부된다. 가짜 식별을 쓰는 시험은 영향이 없다.
3. **작업자가 돌려주지 못하고 끊긴 행의 시작점은 남지 않는다.** 시간 · 비용 · 자원 때문의 중지, 다른 작업의 구조 오류, 작업자의 비정상 종료가 그렇다. 감시 모듈은 그 행의 부분 기록을 받지 못한다. 그 행은 '돌려받지 못함' 으로 세고, 그 unit 은 미완이라 인계되지 않는다 (`AD5`). 스스로 구조 중지한 작업의 부분 기록은 여기에 들지 않는다 — 그것은 돌아오고, 두 검사가 모두 본다.
4. **정확한 경계에 놓은 시작점 16 은 모두 '안 옮김' 이다.** 다만 두 가지가 서로 다른 점에서 일어난다. 정규화 값이 ±1 에서 반올림만큼 벗어났다가 ±1 로 바뀌는 점이 넷 (A0 첫 좌표의 0.6 과 1.1 · 넓은 상자 첫째와 둘째 좌표의 0.3) 이고, 되돌린 원 단위 값이 준 값과 달라지는 점도 넷이다 — 1 ULP 셋 (0.6 → 0.6000000000000001 · 0.3 → 0.30000000000000004 둘) 과 5 ULP 하나 (A0 셋째 좌표의 0.005 → 0.0050000000000000044). COBYQA 의 되돌림 계산이 그렇고, `x_base` 는 이 값까지 맞춘다.
5. 판정기 v4 는 v1 의 기록에 쓰지 않는다. v1 기록에는 새 칸이 없어 거짓이 된다. v1 의 판정과 인계는 그대로다.
6. **더 엄격해지는 자리 일곱.** ① 시작점을 적기 전에 난 구조 중지 (예: 작업의 설정 오류) 는 부분 기록에 예측 칸이 없어 실행 전체가 유효하지 않게 된다. ② wave 가 있는데 완료 행도 돌려받은 부분 기록도 하나도 없는 실행 (남은 시간이 모자라 첫 wave 를 시작하지 않은 것 포함) 과 ③ 인계할 unit 의 128 행이 모두 평가 전에 끝난 실행을 판정기가 유효하지 않다고 본다. ④ 자료 관문의 결과가 2026-12-08 실행과 다르면 판정기가 거부한다 — 입력이 같으므로 달라졌다면 원인을 먼저 봐야 한다. 이 판정기는 그 고정된 입력에만 쓴다. ⑤ 기록 안의 셈 · 표지 · 분모 · 인계 목록 · 규칙 기록과, 여러 곳에 적힌 사실의 사본 (§4-10) 이 서로 맞지 않아도 거부한다. 맞아야 할 꼴은 소스와 2026-12-08 기록에서 가져왔다. ⑥ 중지의 까닭은 글까지 맞춰 본다 (§4-7 의 9). 글의 틀은 지금의 감시 모듈과 실행기의 것이다. 이번에 그 글은 고치지 않으며, 실제 코드가 내는 글과 맞는지는 `test_t05_judge_reads_the_real_stop_texts` 가 본다. 뒤에 그 글을 고치면 판정기도 함께 고쳐야 한다. ⑦ 돌려준 행마다 `nfev` = `n_eval` · `fun` = `value` · 끝난 까닭 셋을 요구한다 (§4-7 의 6). 지금 실행기에는 없는 요구다. 근거는 COBYQA 가 이미 잰 점을 돌려주고 우리가 같은 점을 같은 함수로 다시 계산한다는 것과, 2026-12-08 의 돌려준 행 5,141 이 모두 그렇다는 것이다. 한 행이라도 어긋나면 그 실행 전체가 인계되지 않는다.
   첫 wave 에서 평가 전에 멈췄지만 부분 기록을 돌려받은 실행은 여기에 들지 않는다. 유효이고 인계가 0 이다 (AF2).
   잘못 거부하더라도 기록은 그대로 남는다 — 판정기는 읽기만 한다. 그때는 까닭을 알리고 1저자가 정한다.
7. **판정기가 못 잡는 것은 §4-10 의 끝에 모았다** — 사실의 모든 자리를 함께 바꾼 기록 · 처음 적을 때부터 틀린 관측 · 한 곳에만 적힌 관측 · 읽지 않는 파일 · 모형이 틀린 것. 보지 않는 칸 338 과 그 까닭은 §3-4 의 칸 표에 있다.
   판정기는 실수와 부분적인 변조를 잡는 것이지, 모든 파일을 고쳐 쓸 수 있는 사람을 막는 것이 아니다. 끝 기록은 자기보다 먼저 쓴 기록 열의 sha256 을 적고, 끝 기록의 sha256 은 run-a 의 출력에 있다. `SUPERVISOR_A.jsonl` 의 sha256 은 어느 기록에도 없다 — 그 내용을 계획 · 행 · 다른 기록과 견주고, 지금처럼 판정기가 읽은 파일의 sha256 을 자기 보고서에 적는다.
8. 이 요청은 0.1 이 더 나은 값인지 시험하지 않는다. 그 결정은 §182 에서 끝났고, 여기서는 정한 값이 그대로 전달되고 기록되는지만 본다.
9. Phase B 행의 시작점을 판정기 쪽에서 다시 계산하는 일은 C4-B 구현 요청에서 정한다. 이번에는 행의 칸과 예측 함수만 공통으로 쓴다.
10. W2 의 옛 세대 보존을 이렇게 읽었다: 옛 상수 · 옛 봉인 · C5 와 C4-E 의 경로는 그대로 두고, C4-A 실행기와 launcher 는 새 세대만 가리킨다. 두 세대를 고르는 스위치를 두면 잘못 고를 자리가 생긴다.
11. 옵션 v2 문서 T5 는 정상 기록까지 한 줄에 적고 "각각 거부" 로 끝난다. 이렇게 읽었다: 바르게 적힌 경우는 받아들이고 나머지를 거부한다. 무호출은 '미관측' 으로 적히고 일치로 세지 않는다.
12. 호출 계수기는 시작할 때 정해 둔 모듈에서만 `minimize` 의 별칭을 찾는다 (`tests/c4a_callcount.py:84`). C5 · C6 시험 모듈은 그 목록에 없다. 두 모듈이 부르는 `minimize` 는 원래 이름을 거치므로 세어지지만, 별칭 검사의 보호는 받지 않는다.
13. **확인을 하나씩 빼 보는 계산은 모형에서만 했다** (§3-4). 확인 334 가운데 322 는 빼면 등록한 기대값과 달라진다. 나머지 12 는 다른 확인이 같은 것을 본다: `options_file` 둘 · `npy_files` 셋 (같은 sha256 이 여러 곳에 적혀 있고 그 파일들이 모두 등록 값에 묶여 있다) · `partial_eval_count` 하나 (`partial_eval_bound` 가 먼저 막는다) · `arrays_copy` 여섯 (승인 결속의 사본끼리는 `approval_copy` 가 견준다). 만든 판정기의 코드를 일부러 망가뜨려 보는 일은 하지 않는다 — 같은 기록과 같은 기대값을 판정기에 그대로 넣는 시험이 그 몫을 한다.
14. **재구축한 환경은 지금 컨테이너 안에만 있다.** 2b 를 끝내기 전에 컨테이너가 바뀌면 환경이 사라지고, 게이트가 그것을 알린다. 그때는 §208 대로 결속이 무효가 되고 새 C4-ENV 승인이 필요하다.
15. **칸 표와 사실 표가 다루지 않는 것.** 칸 표는 정상 기록 11 에 나오는 칸을 다룬다. 거기 나오지 않는 칸 (예: 감시 호출이 예외로 끝난 줄의 오류 글) 은 없다 — 그런 실행은 이미 유효하지 않고, 새 항목도 거짓이다. 칸마다 처음 자리와 마지막 자리만 바꿨다. 여러 칸을 함께 바꾼 기록은 거부 경우 146 · 무작위 변조 35 종류 · 사실 표 (§4-10) 에 있는 것만 보았고, 사실 표에서 여럿을 함께 바꾼 기록은 부분집합 전부가 아니다.
    모형은 읽어 둔 기록에서 시작한다. 파일을 읽는 단계는 시험이 본다 — 없는 파일은 `test_t05_judge_reads_a_run_without_waves` (한 파일을 지움) 와 `test_f4_judge_v4_keeps_the_old_items` (빈 폴더), 깨진 JSON 은 `test_t05_judge_reads_broken_files`.
16. **모형과 판정기 v4 는 같은 사람이 쓴다.** 규칙을 잘못 읽었으면 둘이 같이 틀릴 수 있다. 그래서 시작점의 값은 T2 와 시험의 참조 계산이, 계획은 `test_f8` 이 따로 만든 계획이, 영역의 상자는 시험에 글자로 적은 값이, 정상 기록의 꼴은 실행기가 만든 폴더 (`test_t05_judge_accepts_normal_folders` · `test_t05_synthetic_records_match_the_runner`) 가, 중지의 글은 실제 감시 모듈과 규칙이 낸 줄이 따로 본다. 규칙 자체가 맞는지는 이 검토의 몫이다.
17. **판정기가 커졌다.** 모형이 나눈 확인은 v3 의 141 에서 334 로 늘었다 (시작점 286 · 옵션 48). 사실마다 적힌 자리를 모두 맞춰 보기 때문이다. 확인이 많을수록 정상 실행을 잘못 거부할 위험도 는다. 그 위험은 정상 기록 39 · 전체 크기 셋 · 2026-12-08 의 행 7,040 · 무작위 정상 실행 600 으로 보았고 잘못 거부한 것은 없었다 (§3-4). 실행기가 낼 수 있는데 여기에 없는 꼴이 있으면 여전히 잘못 거부할 수 있다.

## §10 하지 않는 것

자료 복원 · REIL 원자료 · `util_LFP.py` 원본 읽기 · 설치 · 재구축 · 환경의 수리 · 정리 · 환경 게이트의 수정 · C4-ENV 최종 봉인 · 소스 목록 봉인 · Phase A v2 실행 · C4-A v1 의 재판정 · C4-B · C5 재실행 · 네트워크 조회 · COMSOL (1저자가 다시 쓸 수 있다고 알릴 때까지 보류).

## §11 닫힘 대조표

**(가) v3 회신의 지적** — 원장 §220 의 표 17 줄.

| 표 | 지적 | 이 판에서 닫은 자리 |
|---|---|---|
| 1 | 판정 엇갈림 | AG1 — 이 문서 |
| 2 | 설계의 뼈대 (둘 다 맞음) | 그대로 (§4-1 – §4-4 · §4-6 · AE3 의 바이트 · 실제 최적화 호출의 상한 371) |
| 3 | [C]`CJ-B2` 번호 없는 구조 사건 · [우리] 같은 종류 셋 | 실행기: §4-5 의 `partial_entry` — 번호 없는 사건은 두 꼴뿐이고 부분 기록이 없음 · P3 의 경우 `optimizer_event_without_a_number` 등. 판정기: §4-7 의 7 `entry_task` · `structural_reason` 과 4 `row_reason`. 반례 넷 = `returned_partial_made_an_unnumbered_event` · `returned_partial_made_a_worker_event` · `first_of_two_events_erased` · `reason_replaced_except_in_the_rows`. 받는 꼴 = `worker_event` · `stop_rule_event` · `first_notice_failed` |
| 4 | [C]`CL-B1` 판정기만 따로 돌려 보기 | AG2 — 예외를 지움 (§7-3) · '실행의 뜻' (§7-2) · 단계 실행기의 자가 시험에 넷 (세 기록이 남음 · 20 번 소진 · 게이트 실패 · 남은 시간 0) |
| 5 | [C]`CL-B2` A2 의 예측 상자 · [우리] 줄인 표가 가리는 틀린 판정기 셋 | `test_f8_the_judge_accepts_full_size_records` · `test_f8_the_judge_uses_each_regions_own_box` (A2 의 정상 · A0 의 상자로 만든 A2 · A0 의 대조) · `test_t05_row_integrity` 의 `normal` · §3-4 의 틀린 모형 넷 |
| 6 | [C]`CL-B3` 900 s 를 넘긴 unit 의 인계 | §4-7 의 4 `unit_verdict` · `post_checks` 와 9 `rule_copy` · `post_items`. 반례 = `over_900_s_called_within` · `over_900_s_called_within_and_the_check_erased` · `over_900_s_without_its_post_check`. 원래의 초과 (`stopped_after_all_rows_finished`) 는 유효이고 그 unit 만 인계에서 빠진다 |
| 7 | [C]`CK-B5` 비용 규칙이 어느 wave 의 것인가 | §4-7 의 옵션 3 `rule_wave` 와 시작점 9 `rule_copy` · `rule_record`. 반례 = `rules_of_two_waves_swapped` · `rule_of_one_wave_written_twice` · `call_flag_and_count`. 마지막 wave 를 부르지 않은 기록과 wave 0 은 받는다 (`last_wave_not_started` · `waves_zero`) |
| 8 | [C]`CL-IF1` 유효한 행의 값이 유한하지 않음 · [우리] 오류로 끝난 행의 꼴 | §4-7 의 2 `valid_value` 와 6 `row_result` · `row_witness`. 반례 = `nan_component_in_a_valid_rho_row` · `nan_value_in_a_denominator_unit` · `solver_error_with_a_result`. `partial_with_nan` 은 계속 받는다 |
| 9 | [C]`CL-IF2` 깨진 JSON | `test_t05_judge_reads_broken_files` (파일 열다섯) · `test_t05_judge_direct_cases` 의 `unreadable` (75) |
| 10 | [A]`CL-IF1` C5 시험의 표지 | §6-2 의 `FAKE_UTIL` 줄과 그 까닭 |
| 11 | [A]`CL-N1` P3 안에서 나는 예외 | §4-5 의 '예외를 내지 않는다' · P3 의 경우 `malformed_lower_bound` · `count_is_not_an_integer` · `entry_is_not_a_dict` |
| 12 | [A]`CL-N2` 규칙 8 의 '계획한 unit' | §4-7 의 8 `handoff_list` |
| 13 | [C]`CL-N1` 거부 경우의 바탕과 바꾸는 칸 | §6-1 의 두 표 (출력에서 만든 것) · 나머지는 `cases_v4.out.txt`. 짚은 셋은 `pair_swap` 5 `row_identity` · `missing_row` 5 `task_order` · `partial_no_call_with_value` 7 `partial_no_call_value` 다 |
| 14 | [C]`CL-N2` 셈의 단위 | §3-4 (까닭을 보지 않는 칸 · 일부만 보는 칸 · 둘 다로 나눠 셈) · §4-5 의 '세는 수' · §4-7 의 셈 (`stopped` 1,030 = 완료 1,029 + 부분 기록 1 · `first_wave_stop_no_call` 1 = 0 + 1 · 인계 0) |
| 15 | v2 지적의 닫힘 (§215 의 3 · 10 · 17) | (나) |
| 16 | [우리] 유효성의 조각 | §4-7 의 12 `valid_pieces` · 칸 표의 까닭을 고쳐 적음 |
| 17 | [우리] 한 사실의 사본 가운데 일부만 바꾸기 | AG3 — §4-10 · §3-4 · `test_t05_judge_partial_changes` |

**(나) v2 회신의 지적 가운데 [C] 가 일부만 닫혔다고 본 셋** — 원장 §215 의 표.

| §215 표 | 지적 | 이 판에서 닫은 자리 |
|---|---|---|
| 3 | [C]`CJ-B2` 부분 기록 속의 신원과 평가 수 | (가) 의 3 |
| 10 | [C]`CK-B5` 비용 규칙의 `maxfev` | (가) 의 7 |
| 17 | v1 지적의 닫힘 (`CJ-B2` 가 남은 것) | (가) 의 3 |

나머지 v2 지적 열다섯 줄과 v1 지적 스물여덟 줄의 닫힘은 요청서 v3 의 §11 (가) · (나) 에 있다. 이 판은 절 번호와 확인의 이름을 바꾸지 않았고 자리도 그대로다. 달라진 것은 거기 적힌 수 (정상 기록 · 거부 경우 · P3 의 경우) 다.

**(다) 옵션 v2 문서와 앞 기록에서 넘어온 것**

| 닫을 것 | 닫힘 조건 | 이 요청서의 자리 |
|---|---|---|
| [C]`CO-IF1` | 정정 문안 · 충돌 · 임계값 · 고정 변수 분기 · 차원별 기대 | §4-3 · §6-1 T3 · T4 · T7 · T8 |
| [C]`CO-IF2` · [A]`CO-IF2` | 진입 즉시 복사 · 무호출 · 독립 재계산 · 정규화 공간 · 허용 오차 · 이중 확인 | §4-3 – §4-5 · §4-7 · T2 · T5 · T7 · T8 |
| [C]`CO-IF3` · [A]`CO-IF1` | 결속표 · 두 대조 · 옵션 직접 대조 · 두 단 차이표 · 시험 순서 | §4-1 · §4-2 · §4-6 · §5 · T6 · §7 |
| [C]`CI-N3` (결과 정정 기록 §5) | 직전 확인을 2b 로 넓힘 · 옛 기준 확인과 고친 코드 시험의 구분 · 원문 폴더 · 게이트 갱신은 뒤로 | §7-2 · §5 의 둘째 항목 |
| [A]`CI-N1` | 확인 도구가 칸을 직접 봄 · 손으로 적은 값 0 | §7-2 |
| [A]`CO-IF3` | 폴백 없음 · v1 `STORE_A` 거부 · v2 폴더 분리 | 일부만 (§4-5 의 `load_store_a`) — 나머지는 Phase A v2 실행 요청과 C4-B 구현 요청 |

## §12 1저자가 확정할 것

`AD4` (개발 실행) 는 AE4 로 정했다. 나머지 넷은 두 창이 v1 – v3 에서 모두 지지했고, 단서를 붙여 권고로 적는다 (v2 · v3 와 같은 글). 구현 승인 때 함께 확정한다.

| # | 정할 것 | 권고와 까닭 | 붙는 단서 | 다른 길 |
|---|---|---|---|---|
| `AD1` | 후보 봉인 폴더를 언제 저장소에 만드나 | **2b 에서 만든다.** 바이트를 미리 등록해 두었고, 시험을 통과한 코드의 상수를 순서 3 에서 다시 고치지 않아도 된다 | **후보로만.** 순서 3 의 새 `check` · 새 게이트 · 소스 봉인 전에는 Phase A v2 에 쓰지 않는다 | 2b 에서는 저장소 밖에만 만들고 순서 3 에서 폴더를 만든다 |
| `AD2` | 보존된 util 사본을 합성 곡선으로 부르는 기존 시험 | **돌린다.** 합성 곡선만 쓰고 (원자료 0), 빼면 고친 공통 함수의 회귀를 덜 본다 | §6-3 에 적은 그 사본 하나 (32,909 B · `bdf78273…`) 와 합성 입력에만. 구현 승인 글에 이 항목을 따로 적는다. 파일 목록은 §6-3 이고 새로 더해지는 것은 `tests/test_reil_c5_pilot.py:478` 의 시험 하나다 | 그 시험을 빼고 돌린다 |
| `AD3` | 정확히 경계에 놓인 시작점의 '옮김' 표시 | **'안 옮김' 으로 적는다** (§4-3). 옵션 v2 문서의 T8 과 맞고 새 허용 오차가 필요 없다 | 원 단위 값이 정확히 경계값일 때만. 바로 옆 값에는 쓰지 않는다 | 정규화 값의 글자 그대로 비교 — 경계점 16 가운데 넷이 '옮김' 이 된다 |
| `AD5` | 끊긴 실행의 시작점 | **남기지 않는다.** 감시 모듈을 고치지 않는다. 그 unit 은 어차피 인계되지 않는다 | 강제로 끊겨 **실제로 돌려받지 못한** 행에만. 돌려받은 부분 기록은 평가 수 0 이라도 확인한다 | 감시 모듈을 고쳐 남긴다 (시험 범위가 커진다) |

## §13 두 창에 묻는 것

좁은 재검토다. v3 에서 바뀐 자리와, `CL-` · 남은 `CJ-B2` · `CK-B5` 의 닫힘만 본다. 이미 정한 것 (0.1 · 사전 등록 값 · 재결속 · AE1–AE4 · AF1–AF4 · AG1–AG3) 은 다시 묻지 않는다. 새 지적의 ID 는 `CM-` 다.

1. §11 (가) 의 17 줄 가운데 이 판에서 닫히지 않은 것이 있는가 — 특히 답이 갈렸던 다섯 줄 (표 3 · 4 · 6 · 7 · 15).
2. §4-10 의 목록에 빠진 사실이나 빠진 자리가 있는가. 일부만 바꾸었는데 새 두 항목이 받아들이는 기록을 만들 수 있으면 그 기록 (바탕 · 파일 · 칸) 을 적어 달라. '이 기록만으로는 알 수 없는 것' 에 잘못 넣었거나 빠뜨린 것이 있는가.
3. §4-7 의 규칙이 **정상 실행을 거부할 자리**가 남았는가 (이 판에서 새로 요구하는 것은 §9 의 6). §6-1 의 정상 기록 39 에 없는 꼴을 실행기가 낼 수 있으면 그 꼴을 적어 달라.
4. 칸 표 (§3-4) 에서 '보지 않는다' 의 까닭이 틀렸거나, 봐야 하는데 보지 않는 칸이 있는가.
5. §4-5 의 P3 와 §4-7 의 7 · 9 가 감시 모듈 (`reil_c4_monitor.py`) 과 실행기가 실제로 내는 꼴 · 글과 맞는가.
6. §6-1 의 두 표대로 바꿨을 때 '그 항목만 거짓' 이 되는가. 함께 바꾸는 파일에 빠진 것이 있는가. 전체 크기의 시험 셋과 영역의 상자 시험이 표 5 를 닫는가.
7. §7-2 의 '실행의 뜻' 과 §7-3 에 게이트나 상한을 거치지 않는 길이 남았는가. §6-2 의 C5 시험에 거짓으로 통과하는 경우가 남았는가.
8. 이 판의 고친 글이 새로 만든 문제가 있는가.
