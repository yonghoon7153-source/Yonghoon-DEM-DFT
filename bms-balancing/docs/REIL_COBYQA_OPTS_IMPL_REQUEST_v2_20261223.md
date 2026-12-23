# REIL COBYQA 옵션 v2 구현 요청서 v2 (순서의 2b) — `initial_tr_radius` 0.1 · 실제 시작점 기록 · 무자료 시험 · 2026-12-23

> **상태: 문서만.** 이 문서를 쓰는 동안 구현 · 시험 (수집 포함) · `emit` / `check` · 재구축 venv 의 파이썬 · 환경 게이트의 호출은 0 이다. 한 일은 셋이다 — 커밋된 파일과 재구축 venv 안의 COBYQA · SciPy 원문을 읽은 것, 커밋된 파일만 읽는 순수 파이썬 계산 둘 (§3-2 · §3-3), 이 문서의 인용을 바이트와 대조한 것 (근거 폴더의 `check_request.py`).
> **요청 ID:** `REIL-COBYQA-OPTS-IMPL-v2`. 요청서 v1 (`docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v1_20261223.md` · `c0e90317…`) 을 대신한다. v1 은 고치지 않고 이력으로 둔다. 이 문서만으로 읽히게 썼다.
> **왜 새 판인가:** 두 창 회신의 대조 (원장 §211 의 표 28 줄) 와 1저자 결정 AE1–AE4 (§212). 바뀐 곳은 §0 의 표에, 지적마다의 자리는 §11 에 있다.
> **앞 문서:** 옵션 요청서 v2 `docs/REIL_COBYQA_OPTIONS_AMENDMENT_REQUEST_v2_20261215.md` (`4c87812c…` · 아래에서 '옵션 v2 문서') 의 §6 순서 2b.
> **승인되면** §7 의 절차로 구현과 무자료 시험만 한다. 최종 봉인 (순서 3) · Phase A v2 (순서 4) · C4-B (순서 5) 는 따로 요청한다.
> **줄 번호의 기준:** 커밋 `272b4f7eb2fbdffcf3f265b229af4d629b835c37` 의 바이트 (v1 과 같다 · 그 뒤로 이 파일들은 바뀌지 않았다). 경로는 `bms-balancing/` 기준이고, `NS` · `R` · `SP₀` 는 원장 §208 의 뜻 그대로다.
> 지적은 [A] = agy (대조 중) · [C] = Codex 로 나눠 적는다. v1 에 대한 지적의 ID 는 `CJ-`, 이 판에 대한 새 지적의 ID 는 `CK-` 다. '표 n' 은 원장 §211 표의 n 번째 줄이다.

## §0 쉬운 요약

- COBYQA 는 준 시작점을 그대로 쓰지 않는다. 첫 걸음 크기 (`initial_tr_radius`) 를 보고 경계에 가까운 좌표를 먼저 옮긴다. 지금 값 1.0 에서는 시작점 128 개가 59 개로 뭉쳤다. 그래서 0.1 로 바꾸기로 정했다 (원장 §182).
- 이 문서는 그 결정을 코드에 넣는 설계다. 바뀌는 것은 셋이다 — ① 옵션 값과 그 봉인, ② 행마다 '실제로 어디서 시작했나' 를 적는 칸, ③ 그 기록이 맞는지 두 번 확인하는 검사 (실행기 한 번 · 판정기 한 번).
- v1 에서 달라진 것은 값이 아니라 **검사의 빈틈** 이다. 0.1 의 결정, 시작점의 식, 사전 등록한 봉인 바이트, 환경 재결속은 그대로다.
- 시험은 가짜 자료로만 한다. REIL 원자료와 `util_LFP.py` 원본은 열지 않는다. 승인 전에는 아무것도 구현하거나 돌리지 않는다.

**v1 에서 바뀐 곳**

| 무엇 | v1 | v2 | 자리 |
|---|---|---|---|
| 판정기의 시작점 확인 | 행에 적힌 번호를 믿고 배열을 찾는다 | 판정기가 계획을 스스로 만들어 감시 기록 · 행과 하나씩 견준다 | §4-7 |
| 봉인 안쪽의 파일 | MANIFEST 자체와 npy 넷만 | 옵션 표와 상자 파일까지 바이트로 | §4-7 |
| 구조 중지의 부분 기록 | 실행기만 본다 | 실행기와 판정기가 작업 번호로 맞춰 본다 | §4-5 · §4-7 |
| 두 파일의 행 순서 | "순서까지" 같음 — 글자대로 만들면 정상 실행을 거부한다 | unit 안의 순서만 견주고, unit 의 순서는 계획에서 얻는다 | §4-7 |
| 판정기 자신의 파일 이름 목록 | 고칠 곳에서 빠짐 | v4 이름으로 바꾸고, 시험이 세 파일의 목록을 서로 견준다 | §4-7 · §5 · §6-1 |
| 평가 수 0 인 행 | 기존 시험 하나와 부딪힘 | 그 시험의 행을 바르게 적고, 본 행 · 일치 · 미관측을 나눠 센다 | §4-5 · §6-2 |
| 첫 호출의 기록 | 덮어쓰기 · 예측 베끼기를 시험이 못 잡음 | 전용 표지 · 시험이 따로 본 첫 인자와의 대조 · 버퍼를 바꿔 다시 부르는 시험 | §4-4 · §6-1 |
| 옵션을 견주는 칸 | "옵션 8 · 구현 파일 5" 로만 적음 | 칸마다 맞아야 할 값을 적고, 끝에서 다시 읽지 못한 경우도 기록한다 | §4-5 – §4-7 |
| 봉인을 만드는 합성 호출 · 건조 진입점 | 시험 없음 | 넘긴 옵션 여덟과 세대 전달을 시험으로 고정한다 | §6-1 |
| C5 급종료 시험 | 호출 계수기와 부딪혀 기록 실행이 멈췄을 자리 | 스스로에게 SIGKILL 을 보내는 한 줄 (AE2) | §6-2 |
| 격리한 자식 프로세스 | `-B` 없음 | 열 줄에 `-B` 를 더하고, 고친 뒤의 바이트를 미리 등록한다 (AE3) | §6-2 |
| 환경 게이트의 확인 | rc 0 만 본다 | 부르기 전에 네 식별, 부른 뒤에 문제 목록까지 보고, 무효와 보류를 나눈다 | §7-2 |
| RED 와 GREEN 의 완전성 | 실패의 종류까지 | 예외형과 난 자리까지 · GREEN 은 수집한 전체 목록과 같아야 한다 | §7-1 · §8 |
| 개발 실행 | 상한만 적음 | 번호 폴더로 나누고, 실행기가 횟수와 시간을 기록에서 다시 센다 (AE4) | §7-3 |

## §1 요청하는 것

1. 옵션 세대 둘 (옛 1.0 · 새 0.1) 을 이름으로 나누고, C4-A 의 모든 경로가 새 세대를 가리키게 한다 (§4-1 · §4-6 · §5).
2. 새 옵션으로 만든 C6 봉인을 **후보** 로 하나 만든다. 바이트는 미리 정해 둔 값과 같아야 한다 (§4-2).
3. 행마다 실제 시작점의 예측과 관측을 적고, 실행기와 판정기가 따로 대조한다 (§4-3 – §4-5 · §4-7).
4. 무자료 시험 T1–T8 과 기존 시험의 수정 (§6), 재결속한 환경에서의 실행 (§7).

## §2 근거와 고정 식별

| 무엇 | 값 |
|---|---|
| 정한 것 | `initial_tr_radius` 1.0 → 0.1 과 부속 A 의 정정 효력 (원장 §182) · W1–W5 (§177) · Y1–Y3 (§181) · 결과 보고서 정정 기록의 효력 (§207) · 재결속 (§208) · AE1–AE4 (§212) |
| 결과 보고서 정정 기록 | `docs/REIL_C4_ENV_REBUILD_RESULT_CORRECTION_20261223.md` · 13,926 B · `a5bc81b6aed584eb154eb78a603ba24b0a3ebb90945e2d6946702fb96951ce36` |
| 환경 | 재구축 venv (`R/venv` · `R/pytest_t`) + 옛 봉인 `NS` — 2b 한정 · 순서 3 전까지 (§208) |
| **실행 직전에 확인하는 네 식별** (고치지 않는다) | 게이트 `scripts/reil_c4a_env_gate.py` 21,268 B `ad0e38d5678067f71c7f3d9db4347ed9ecdc626483e4ba6a3686f3f1d4caa4f9` · 대조기 `scripts/reil_c4_env_reseal_check.py` 35,438 B `b7458055261fe0f67df9a95957dc30c85264abe73465f7bb027f57e59735e787` · `degradation-degeneracy/tools/env_profile.py` 22,333 B `83b0d8365d039d75050d087fe980ad7b64818686b699e5d06da1c0ad63148563` · 옛 봉인 `NS` 의 `MANIFEST.json` (아래) |
| 옛 봉인 `NS` | `reil_c6_rebuild_20261124/` · `MANIFEST.json` `44e7900e5ab280b9a1b2002f3c5c981c7c0e3141e92047bbdbcfdaae2ebcf39e` · `COBYQA_OPTIONS.json` 2,823 B `0317d11b240a948f86b75f049a75cef59a6673a7585fb32f8257901d99b9ee14` · `SOBOL_PHASE_A.json` 2,641 B `887654728fc3d58c4a7c596e3254560a2d48a07dca0e1a50d7d4da007e18cc52` |
| Phase A 배열 (실행기가 실제로 읽는 것) | `reil_c4_arrays_20261013/` · `MANIFEST.json` `861c33aceb40befd3f707f2aa0b53fe159031f75766e91fff765666254d8b06c` — npy 넷은 `NS` 의 것과 같은 sha256 |
| COBYQA 원문 (SciPy 1.17.1 · 재구축 venv) | 봉인에 적는 다섯: `main.py` `c33d0cda…` · `problem.py` `4a23e09a…` · `framework.py` `94878a0a…` · `settings.py` `a207e24a…` · `models.py` 50,694 B `2c63e4d2d7a8541b1edb96e421e3e494580e507a3add59db28b5e1e20c598520`. 더 읽은 것: `utils/math.py` `6de4fe4e…` · `optimize/_cobyqa_py.py` `ff37a382…` · `optimize/_minimize.py` `5afd3ecb…` — 이 셋의 바이트는 앞단 식별의 lock 이 설치 기록 (RECORD) 과의 대조로 지킨다 |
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
- **감시 반환의 확인 (P3 · :1197–) 에 하나 더:** `structural[]` 가운데 작업 번호가 있는 항목마다 ① 그 wave 의 계획에 있는 작업이고 ② `partial` 이 dict 이고 ③ 그 작업의 행이 `STARTED_INTERRUPTED` 이고 행의 `structural_partial` 이 같은 내용이어야 한다. 거꾸로 `structural_partial` 이 있는 행에는 그런 항목이 정확히 하나 있어야 한다. 어긋나면 P3 실패다 (지금 규칙대로 유효성 false).
- **행 무결성** (`_completed_errors` :1327 · `row_integrity_a` :1367) 에 아래를 더한다. 하나라도 걸리면 지금 규칙대로 실행 전체의 유효성이 false 다 (W3). 보는 대상은 완료 행 (`COMPLETED`) 과, 작업자가 돌려준 부분 기록 (`structural_partial`) 이다.

  | 종류 | 조건 |
  |---|---|
  | `start_mismatch` | 다섯 칸 가운데 없는 것 · 형이 다른 것이 있음 · 계획의 `x0` 와 영역 상자로 다시 계산한 값과 다름 · `x_first` ≠ `x_base` (정확 일치) |
  | `start_unobserved` | 평가 수 1 이상인데 `x_first` 가 없음 · 길이가 다름 · 유한하지 않음 · 까닭이 `null` 이 아님 / 평가 수 0 (또는 없음) 인데 `x_first` 가 있거나 비어 있지 않은 까닭 문자열이 없음 |
  | `options_mismatch` | `options_received` ≠ 세대의 옵션 값 |

  - **형:** 좌표 값은 `float`, 이동 표지는 `bool`, 좌표 번호는 `bool` 이 아닌 `int` 여야 한다. `True` 를 1.0 으로, 1 을 참으로 받지 않는다. 부분 기록이 dict 가 아니어도 거부한다. 값의 비교는 `==` 다 (0.0 과 −0.0 은 같게 본다).
  - **세는 수:** unit 마다 대조한 완료 행 · 관측 일치 · 미관측 · 부분 기록 (그 가운데 미관측) · 돌려받지 못한 행을 따로 적는다. 정당한 미관측 (평가 수 0) 은 오류가 아니지만 일치로 세지 않는다. 127 행이 일치하고 한 행이 미관측인 unit 은 지금처럼 인계할 수 있다.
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
- **판정기에 글자로 적어 두는 것** (실행기나 기록에서 가져오지 않는다): 후보 봉인의 경로 · MANIFEST sha256 · 옵션 표 sha256, 배열 폴더의 경로 · MANIFEST sha256, unit 이름 77 과 그 순서, 옵션 여덟의 `repr` 값 (`initial_tr_radius` "0.1"), 구현 파일 이름 다섯, 시작점 계산에 쓸 반경 0.1 과 `scale` True.

**`phase_a.start_match`** — 아래 여덟이 모두 맞아야 참이다.

1. **재료의 바이트.** 후보 봉인과 배열 폴더의 `MANIFEST.json` 이 적어 둔 sha256 과 같다. `SOBOL_PHASE_A.json` 이 봉인 MANIFEST 의 항목과 같다. npy 넷이 두 MANIFEST 의 항목, `SOBOL_PHASE_A.json` 의 `npy_sha256` 과 같다. 상자는 그 파일에서, 시작점은 배열 폴더의 npy 에서 읽는다.
2. **미실행 규칙.** 계획은 돌지 않은 unit 을 빼고 만들어지므로 그것부터 본다. `STORE_A.planned_units` 가 판정기에 적힌 77 이름과 순서까지 같다. 이 단계의 입력은 바이트가 고정되어 있어 자료 관문의 결과도 정해져 있다 (§3-3). 그래서 아래만 받는다.
   - J_Vs 는 모두 미실행이고 까닭은 `NOT_RUN:ENDPOINT_GATE` 다. J_V 와 J_D 는 미실행일 수 없다.
   - ρ 의 미실행은 `NOT_RUN:RHO_PRECONDITION` 뿐이고, 셋 가운데 하나가 실제로 있어야 한다: 그 ρ 보다 앞 차례의 wave 가 전역 중지로 끝남 · 같은 행의 J_V A0 나 J_D A0 가 128 행 완료가 아님 · 그 둘의 행에서 다시 구한 `J0` (증인이 `valid` 인 행의 `value` 최소) 가 없거나 유한한 양수가 아님.
   - 전역 중지는 마지막 감시 줄에만 적힐 수 있다 (중지 뒤에는 wave 를 더 부르지 않는다 — `reil_c4_hb.py` 의 `stage_a` · `rho_wave`).
3. **계획.** 첫 wave 는 ρ 밖의 unit 가운데 미실행이 아닌 것 (표의 순서) 이고, 그 뒤 ρ unit 마다 wave 하나다. unit 마다 `run_id` 0–127 (seed × 64 + 번호), 작업 번호는 0 부터 이어서, 작업자는 번호 % 4, `x0` 는 배열에서 온다.
4. **감시 기록.** `SUPERVISOR_A` 의 줄 수가 계획의 wave 수와 같고, 줄마다 일곱 칸 (`wave` · `n_tasks` · `first_unit` · `task_ids` · `task_unit` · `task_run_x0` · `worker_assignment`) 이 계획과 같다.
5. **행의 신원과 순서.** `STORE_A.phase_a` 의 unit 집합이 계획과 같다. unit 마다 행의 작업 번호가 계획의 순서와 같고 (빠짐 · 더함 · 겹침 없음), 완료 행의 `run_id` · unit · 목적함수 · 영역 · 행 번호 · seed · `x0` · 작업자가 계획과 같다. `ROWS_A.rows` 는 `STORE_A` 의 행을 **계획의 순서로** 이어 붙인 것과 같다. 두 파일에 적힌 unit 의 순서끼리는 견주지 않는다 (§3-3 의 셋째 줄).
6. **완료 행의 시작점.** 계획의 `x0` 와 상자, 판정기에 적힌 반경과 `scale` 로 §4-3 의 식을 다시 계산한다. 예측 다섯 칸의 형과 값이 같아야 한다. 평가 수는 `bool` 이 아닌 0 이상의 `int` 다. 1 이상이면 `x_first` = `x_base` 이고 까닭은 `null` 이다. 0 이면 `termination` 이 `solver_error` 이고, `x_first` 는 `null` 이고, 비어 있지 않은 까닭 문자열이 있어야 한다 (미관측). 0 을 `solver_error` 에서만 받는 것은 실행기의 지금 규칙 (`_completed_errors`) 과 같다.
7. **구조 중지의 부분 기록.** §4-5 의 P3 와 같은 규칙으로 감시 줄의 `structural[]` 와 행의 `structural_partial` 을 양쪽에서 맞춰 본다. 부분 기록에도 6 의 규칙을 쓴다 (평가 수가 없으면 0 으로 보고, `termination` 은 보지 않는다). 항목도 부분 기록도 없는 중단 행은 '돌려받지 못함' 으로 세고 중단 까닭을 적는다.
8. **인계와 셈.** `END_RECORD.handoff` 의 unit 마다 완료 행 128 이 모두 6 을 통과했고 그 가운데 관측 일치가 하나 이상이다. 대조한 행이 0 이거나 관측 일치가 하나도 없으면 거짓이다.
   - 예외는 준비가 마감을 넘겨 wave 를 하나도 부르지 않은 실행뿐이다 (`waves` 0). `planned_units` · 행 · 감시 줄 · 인계가 모두 비었으면 1 만 보고, '볼 행 없음' 을 적어 이 항목을 참으로 둔다. 그 실행은 계획 unit 이 빠져 있어 `phase_a.counts` 가 이미 거짓이다.

   관측 칸에는 대조한 완료 행 · 관측 일치 · 미관측 · 부분 기록 (그 가운데 미관측) · 돌려받지 못함 · 시작 안 함의 수를 따로 적는다.

여덟은 번호 순서로 본다. 거짓이면 처음 어긋난 번호와 까닭 한 줄을 관측 칸의 `failed_rule` · `reason` 에 적고, 참이면 둘 다 `null` 이다. 시험이 그 번호를 단언한다 (§6-1).

**`phase_a.options_binding`** — 아래 칸이 모두 맞아야 참이다. 세 파일이 서로 같은 것만으로는 참이 되지 않는다. 번호 순서로 보고 처음 어긋난 번호와 까닭을 적는 것은 위와 같다.

| 번호 | 견주는 것 | 맞아야 하는 값 |
|---|---|---|
| 1 | 후보 봉인 `MANIFEST.json` · `COBYQA_OPTIONS.json` | 적어 둔 sha256 · 뒤의 것은 MANIFEST 의 항목과도 같음 |
| 2 | 그 안의 표 | 옵션 이름 여덟 정확히 · `planned` = 글자로 적은 값 · 여덟 모두 `documented` true · `all_documented` true · `accepted` true · 구현 파일 이름 다섯 정확히 |
| 3 | `HEADER.options` (`maxfev` 2000 을 뺀 것) · `STORE_A.options` · `END_RECORD.options` | 셋 모두 `generation` "cobyqa-opts-v2" · `sealed_sha256` · `seal_manifest_sha256` = 적어 둔 값 · `passed` = 글자로 적은 여덟 · `END_RECORD.options_error` 는 `null` |
| 4 | `HEADER.identity` | `options_generation` "cobyqa-opts-v2" · `manifest_sha256_actual` = 적어 둔 값 |
| 5 | 두 파일의 스키마 | `reil-c4a-store-a-v2` · `reil-c4a-end-record-v2` |
| 6 | 모든 완료 행과 부분 기록의 `options_received` | 글자로 적은 여덟 |

- **두 항목은 서로의 일을 대신하지 않는다.** 시작점 항목은 반경을 봉인이나 행이 아니라 판정기에 적힌 값에서 얻는다. 그래서 옵션만 바꾼 기록은 `options_binding` 만 거짓이고, `x_base` 와 `x_first` 를 함께 바꾼 기록은 `start_match` 만 거짓이다. 후보 봉인의 MANIFEST 자체가 다르면 둘 다 거짓이다. 어느 쪽이든 `execution_validity` 가 거짓이 되고 인계 목록은 빈다.
- 계획 · npy 읽기 · 시작점 계산 · 한 행의 시작점 확인 · 옵션 확인은 각각 인자만 받는 함수로 나눈다. 시험이 그 함수를 바로 부를 수 있게 하기 위해서다 (중앙 시작점의 대조 — §6-1).

### 4-8. launcher · 외곽 · 끝 기록기

| 파일 | 바꾸는 것 |
|---|---|
| `scripts/reil_c4a_launch.py` (같은 이름) | 봉인 둘 (:51–52) · `EXTRA_EXECUTED` 의 `reil_c6_profile.py` 바이트 · sha256 (:57–58 — 그 파일을 다 고친 뒤 적는다) · 이 요청서도 실행 요청으로 받지 않음 (:66 · :963 — `IMPL_REQUEST_OPTS` 를 더함) · `FRAME_RELPATHS` (:77–78). lock 의 고정값 (:54) 은 바뀌지 않는다 |
| 외곽 v4 `docs/REIL_C4A_OUTER_DRAFT_v4_20261223.py.txt` (새 파일) | v3 와 같은 코드에서 `FRAME_RELPATHS` · `FRAME_COPIES` (v3 :82–86) 의 이름만 v4 로. 증거 폴더 이름의 꼴 (:50) 은 v2 의 새 폴더에도 맞아 그대로다 |
| 끝 기록기 v3 (`bfe8c3f3…`) | **그대로 쓴다** — 바뀌는 이름을 담고 있지 않다 |

launcher · 외곽 · 판정기의 파일 이름 목록은 시험이 서로 견준다 (`test_f2_frame_lists_agree`).

### 4-9. 바꾸지 않는 것

환경 게이트 · 대조기 · `degradation-degeneracy/` 전부 · `scripts/reil_c4_monitor.py` · `scripts/reil_c4e_run.py` · `scripts/reil_c4e1_launch.py` · `scripts/reil_c4_env_*` · `scripts/reil_c6_mutation_proof.py` (옛 C6 봉인의 변이 증명 도구 — `check` 를 기본값인 옛 세대로 부른다 · 2b 에서 돌리지 않는다) · 호출 계수기 `tests/c4a_callcount.py` · 옛 봉인과 배열 · v3 초안 셋 · 요청서 v1 · 부속 A · 시작점 배열 · seed · 상자 · 제약 · 수용 · 문턱 · 인계 조건 · 다른 옵션 7.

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
| | :1197– | P3 에 부분 기록의 맞춤 |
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

자료는 모두 가짜다. 실제 COBYQA 를 부르는 것은 T2 의 둘과 T7 의 셋뿐이고, 그때도 목적함수는 가짜 util 이다. K1 = `scipy.optimize.minimize` 의 실제 호출 상한 (매개변수마다). 산술만 하는 시험과, `minimize` 를 통째로 가짜로 바꾼 시험은 0 이다. 표에 없는 종류의 호출은 모두 0 이다. 마지막 칸은 구현 전 코드에서 날 실패의 종류를 소스로 짚은 **예상**이다. 구속력 있는 목록은 M1 에서 시험 이름마다 예외형과 난 자리까지 적어 커밋한다 (§7-1).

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
| `test_t05_row_integrity` | 경우 25 | 실행기의 행 무결성. 받아들이는 7 은 세는 수까지, 거부하는 18 은 오류의 종류까지 | 0 | 받아들이는 7 KeyError (세는 수) · 거부하는 18 AssertionError |
| `test_t05_structural_partials_are_mapped` | 경우 6 | 감시 반환의 `structural[]` ↔ 행의 부분 기록 (P3) | 0 | `normal` 통과 · 나머지 5 AssertionError |
| `test_t05_judge_accepts_normal_folders` | 경우 6 | 온전한 실행 폴더에서 `phase_a.` 항목 17 (목록의 16 과 `phase_a.frame`) 을 이름으로 하나씩 참이라고 단언하고, 공통 항목 · `execution_validity` · 인계 목록 · 세는 수까지 본다 | 0 | FileNotFoundError |
| `test_t05_judge_start_match_refuses` | 경우 26 | 그 폴더의 사본을 한 군데 바꾸고 해시를 모두 다시 적은 뒤, **`start_match` 만 거짓**이고 걸린 번호가 아래 목록과 같음 · 나머지 항목은 모두 참 · `execution_validity` 거짓 · 인계 0 | 0 | FileNotFoundError |
| `test_t05_judge_without_checked_rows` | 경우 2 | wave 0 = 참 + '볼 행 없음' · wave 는 있는데 대조한 행 0 = 거짓 (판정기의 확인 함수를 바로 부른다) | 0 | FileNotFoundError |
| `test_t05_judge_center_row_needs_the_options_item` | — | 정확히 중앙에서 시작하는 합성 행에서 반경만 옛 값 → 시작점 확인은 참 · 옵션 확인은 거짓. 봉인 행에는 정확한 중앙이 없어 따로 본다 | 0 | FileNotFoundError |
| `test_t06_front_identity` | 경우 9 | 앞단 식별 (`e3a.identity` → `c5.env_identity`) — 받아들이는 2 · 거부하는 7 | 0 | AttributeError |
| `test_t06_c5_identity_needs_explicit_options` | — | `options` 에 기본값이 없음 (서명을 먼저 본다) · 빠뜨려 부르면 `TypeError` | 0 | AssertionError |
| `test_t06_back_check` | 경우 8 | `options_meta_a` — 받아들이는 1 · 거부하는 7 | 0 | AttributeError |
| `test_t06_prepare_a_passes_the_generation` | — | `prepare_a` 가 앞단 식별에 세대를 넘김 (앞 단계는 가짜 · 이름은 시험에 글자로 적어 견준다) | 0 | AssertionError |
| `test_t06_dry_entries_pass_the_generation` | 진입점 2 | `h.dryrun` · `hb.dryrun_b` 가 식별 함수에 새 옵션 여덟과 구현 파일 이름 다섯 (`models.py` 포함) 을 넘기고, 결과의 `full_c6_check` 가 `NOT_RUN` 임 | 0 | AssertionError |
| `test_t06_the_synthetic_call_uses_the_generation` | 세대 2 | `cobyqa_options` 의 합성 호출을 가로채 넘긴 옵션 여덟을 시험에 글자로 적은 표와 견줌 (세대는 위치 인자로 준다) | 0 | TypeError |
| `test_t06_dry_options_are_fixed` | — | `h.DRY_OPTIONS` 의 여덟 — 반경 0.1 · maxfev 50 · maxiter 100 과 나머지 다섯 | 0 | AssertionError |
| `test_t06_minimize_receives_the_recorded_options` | — | `minimize` 를 가로채 받은 옵션 = `options_received` = 새 세대 (0.1 을 글자로 적어 견준다) | 0 | AssertionError |
| `test_t06_judge_options_binding_refuses` | 경우 15 | T5 의 폴더에서 옵션 쪽을 한 군데씩 바꿈 → **`options_binding` 만 거짓**이고 걸린 번호가 아래 목록과 같음 (`seal_manifest` 만 두 항목 모두 거짓 · 둘 다 1) · `execution_validity` 거짓 · 인계 0 | 0 | FileNotFoundError |
| `test_t07_first_call_error_keeps_x_first` | — | 평가 수 1 의 `solver_error` 행 | 1 | KeyError |
| `test_t07_no_call_is_recorded_as_unobserved` | — | 가짜 `minimize` 가 `fun` 전에 최적화기 쪽 오류 → `x_first` null + 까닭 · 평가 수 0 의 행. 오류의 출처가 SciPy 로 분류되도록 가짜 함수를 SciPy 경로의 파일 이름으로 만든다 | 0 | KeyError |
| `test_t07_a_structural_error_before_any_call` | — | `fun` 전에 구조 오류 → 부분 기록에 예측 다섯 칸 · `x_first` null + 까닭 | 0 | KeyError |
| `test_t07_structural_partial_keeps_x_first` | — | 첫 평가에서 우리 코드 오류로 멈춘 부분 기록 | 1 | KeyError |
| `test_t07_a_partly_fixed_box` | — | 한 좌표의 폭 0 — 첫 인자 = 예측 · `start_fixed` | 1 | KeyError |
| `test_t07_unsupported_inputs_are_refused` | 입력 6 | 모두 고정 · `scale` False · 반경 0 · 비유한 · 차원 · 뒤집힌 경계 → `ValueError` | 0 | AttributeError |
| `test_t07_an_unsupported_input_stops_with_a_partial` | — | 그런 입력을 받은 `run_local` 이 `minimize` 를 부르지 않고 구조 중지 · 부분 기록에 준 시작점과 받은 옵션이 남음 | 0 | AssertionError |
| `test_t08_exact_bounds_and_round_trips_are_not_moves` | — | 경계점 16 = 모두 False · 정규화 값이 바뀌는 넷과 원 단위 값이 달라지는 넷이 §3-3 의 두 집합 그대로 · G 를 어긴 시작점을 고치지 않음 | 0 | AttributeError |
| `test_f1_the_candidate_seal_is_the_registered_one` | — | 후보 봉인 폴더의 파일 11 · 등록 sha256 둘 · 나머지 9 = `NS` | 0 | FileNotFoundError |
| `test_f2_pinned_constants_match_the_committed_files` | — | 실행기의 봉인 상수 = 등록 값 (먼저 본다) · launcher · 판정기의 상수도 같음 · launcher 의 `EXTRA_EXECUTED` = 지금의 `reil_c6_profile.py` | 0 | AssertionError |
| `test_f2_frame_lists_agree` | — | launcher · 외곽 v4 · 판정기 v4 의 파일 이름 목록이 서로 같고, 증거 폴더에 두는 사본의 목록 (외곽 · 판정기) 도 같음. 그 이름의 파일이 모두 있고 v3 는 끝 기록기 하나뿐 | 0 | FileNotFoundError |
| `test_f3_outer_v4_is_outer_v3_except_for_names` | — | 머리 글과 이름 상수를 뺀 AST 가 v3 와 같음 | 0 | FileNotFoundError |
| `test_f4_judge_v4_keeps_the_old_items` | — | E 단계 결과 = v3 · 목록의 옛 항목 14 와 `phase_a.frame` 그대로 + 둘 · 빈 폴더에서 새 둘 다 거짓 | 0 | FileNotFoundError |
| `test_f5_the_old_generation_is_kept` | — | `COBYQA_OPTIONS` 의 값 8 · `c5.OPTIONS` = 옛 세대 · `gen` 없는 `e3a.identity` 가 옛 세대의 옵션을 적어 넘기고 `full_c6_check` 는 지금처럼 "CREDITED…" | 0 | AttributeError |
| `test_f6_implementation_requests_are_not_execution_requests` | — | launcher 가 두 구현 요청서를 모두 거부 | 0 | AttributeError |
| `test_f7_store_and_end_record_carry_the_options` | — | 세 곳의 메타가 같음 (`STORE_A` 를 먼저 본다) · v1 스키마 거부 | 0 | KeyError |
| `test_f7_options_read_again_at_the_end` | 경우 2 | 끝에서 옵션이 바뀜 · 봉인을 읽지 못함 → 예외 없이 끝 기록이 써지고, 까닭이 적히고, 유효성 false (`END_RECORD.options_error` 를 먼저 본다) | 0 | KeyError |
| `test_f8_the_judge_unit_table_matches_the_plan` | — | 판정기에 적힌 unit 이름 77 = `h.units()` (순서까지) | 0 | FileNotFoundError |

- 함수는 43, 시험 이름 (매개변수마다) 은 모두 151 이다. 실제 COBYQA 호출의 합 상한: 4 × 64 + 2 × 56 + 3 = **371** (v1 과 같다).
- **거부를 보는 시험은 까닭까지 단언한다.** 행 무결성과 P3 은 오류의 종류, 판정기의 두 항목은 걸린 번호, 앞단 식별과 뒤쪽 확인은 문제 글이나 예외 글에 든 이름 (옵션 · 파일 · 세대 · 표지) 을 본다. 다른 까닭으로 우연히 거부된 것을 통과로 세지 않기 위해서다.
- 시험이 쓰는 기대값은 시험 파일 안의 **따로 쓴 참조 계산**으로 만든다 (구현 함수로 기대값을 만들지 않는다). 매개변수 목록은 구현에 기대지 않는다 — 수집은 구현 전에도 된다.
- 옵션 봉인이 필요한 시험은 `NS` 의 바이트와 §4-2 의 등록 바이트로 임시 폴더에 만든 봉인을 쓴다. 저장소의 후보 봉인 폴더에 기대는 시험은 `test_f1` 하나다.
- T2 의 점 기록 (원 단위 값 · 정규화 값 · 갈래 · 예측 · 행의 관측 · 시험의 관측) 은 `REIL_OPTS2_EVIDENCE` 를 준 실행에서만 근거 폴더에 쓴다.
- T3 의 183 을 좁은 float 구간에 강제하지 않고, 실제 다듬기 횟수를 늘리지 않는다 (옵션 v2 문서 §7).

**경우의 이름** (표에 '경우' 로 적은 것 · 판정기 시험의 굵은 수는 그 경우가 걸려야 하는 §4-7 의 번호)

- `test_t05_row_integrity` — 받아들임 7: `normal` · `first_call_error` · `no_call` (평가 수 0 · 까닭 있음) · `partial_normal` · `partial_no_call` · `interrupted_not_returned` (부분 기록이 돌아오지 않은 중단 행) · `not_started`.
- `test_t05_row_integrity` — 거부 18: `x_first_length` · `x_first_nonfinite` · `x_first_changed` · `x_base_and_x_first_changed` · `moved_flag_changed` · `center_options_only` (중앙 시작점 · 옵션만 다름) · `no_call_with_value` · `no_call_without_note` · `evaluated_without_value` · `evaluated_with_note` · `bool_in_vector` (예측이 정확히 1.0 인 좌표에 True) · `moved_flag_as_int` · `prediction_missing` (다섯 칸이 없는 옛 꼴의 행) · `partial_not_dict` · `partial_x_base_and_x_first_changed` · `partial_options_changed` · `partial_no_call_with_value` · `partial_prediction_missing` (시작점을 적기 전에 멈춤).
- `test_t05_structural_partials_are_mapped` — 받아들임 1: `normal` / 거부 5: `entry_without_partial` · `row_without_partial` · `row_differs_from_entry` · `entry_for_an_unplanned_task` · `row_partial_without_entry`.
- `test_t05_judge_accepts_normal_folders` — 받아들임 6: `complete` (wave 4 · unit 10 인계) · `stopped` (둘째 ρ wave 의 구조 중지 · 끝난 unit 8 만 인계 · 돌려받은 부분 기록 하나와 돌려받지 못한 행 하나 · 셋째 ρ 는 미실행) · `no_call_row` (한 unit 이 일치 127 + 미관측 1 이고 그대로 인계) · `stopped_no_call_partial` (부분 기록의 평가 수 0) · `rho_precondition` (한 행의 J_D 에 유효한 증인이 없어 그 ρ 만 건너뜀 · wave 3 · unit 9 인계) · `last_wave_not_started` (남은 시간이 모자라 마지막 ρ 의 wave 를 시작하지 않음 · wave 4 · unit 9 인계).
- `test_t05_judge_start_match_refuses` — 거부 26: **1** `box_file` (MANIFEST 는 그대로 두고 상자 파일만) · `npy_file` · `arrays_manifest` · **2** `unit_hidden_wrong_reason` (J_V 를 끝점 관문으로) · `unit_hidden_data_gate` (같은 행의 J_D 와 ρ 를 함께 자료 관문으로) · `rho_hidden` · `rho_hidden_before_the_stop` (둘째 ρ 에서 중지된 실행에서 끝난 첫 ρ 를) · **4** `supervisor_x0` · **5** `pair_swap` (두 작업의 번호와 시작점을 두 파일에서 함께 맞바꿈) · `unit_swap` · `row_order_in_unit` · `duplicate_row` · `missing_row` · `rows_a_only` · **6** `x_base_and_x_first_changed` · `x_first_only` · `moved_flag_only` · `no_call_with_value` · `no_call_without_note` · `no_call_but_converged` (평가 수 0 인데 `termination` 은 수렴) · `evaluated_without_value` · **7** `partial_x_base_and_x_first_changed` · `partial_missing_in_row` · `partial_missing_in_line` · `partial_no_call_with_value` · **8** `unit_never_observed` (`J_V|A1|0` 의 128 행이 모두 미관측인데 인계 목록에 있음). 3 은 뒤의 확인이 쓸 계획을 만드는 단계라 혼자 걸리는 경우가 없다.
- `test_t05_judge_without_checked_rows` — 받아들임 1: `waves_zero` / 거부 1: **8** `nothing_checked`.
- `test_t06_front_identity` — 받아들임 2: `new_options_new_seal` · `old_options_old_seal` / 거부 7: `new_options_old_seal` · `old_options_new_seal` · `models_file_changed` · `impl_name_missing` · `gen_omitted` · `unknown_gen` · `accepted_false`.
- `test_t06_back_check` — 받아들임 1: `match` / 거부 7: `old_seal` · `impl_name_missing` · `unknown_gen` · `accepted_false` · `all_documented_false` · `non_radius_option_differs` · `manifest_entry_differs`.
- `test_t06_judge_options_binding_refuses` — 거부 15: **1** `seal_manifest` · `options_file` (MANIFEST 는 그대로) · **2** `planned_value` · `documented_false` · `accepted_false` · `implementation_names` · **3** `header_options` · `store_options` · `end_options` · `one_value_everywhere` (`final_tr_radius` 를 세 파일과 모든 행에서 함께 바꿈) · **4** `header_generation` (`HEADER.identity` 의 세대) · **5** `store_schema_v1` · `end_schema_v1` · **6** `one_row` · `one_partial`. `planned_value` 부터 `implementation_names` 까지의 넷은 판정기에 적힌 두 sha256 과 기록에 적힌 sha256 (옵션 칸 셋 · `HEADER.identity`) 을 모두 바꾼 봉인의 것으로 맞춘 뒤 본다 — 그래야 바이트가 아니라 칸의 확인이 걸린다.
- `test_f7_options_read_again_at_the_end` — 거부 2: `changed` · `unreadable`.

**판정기 시험의 바탕 폴더.** 실제 봉인 시작점으로 만든 온전한 실행 폴더 넷 — 정상 실행 · 둘째 ρ 에서 구조 중지 · 분모가 없어 ρ 하나를 건너뜀 · 마지막 wave 를 시작하지 않음 — 을 한 번 만들어 경우마다 복사해 쓴다. 바꿔 보는 시험은 앞의 둘에 한다.

- 시험은 판정기 v4 파일을 가장 먼저 불러온다. 그래서 구현 전의 실패는 '그 파일이 없다' 하나다.
- `run/` 의 파일은 `c4a.execute_a` 가 가짜 감시로 만들고, 외곽 · launcher · 감시 조각 · 사전 점검 · 승인 블록의 기록은 시험이 합성한다. 저장소 · 봉인 · 배열 · 원장 · launcher 의 경로를 담은 판정기 상수는 불러온 모듈 위에서 임시 폴더로 돌린다.
- 77 unit 을 모두 쓰면 폴더마다 7,040 행이라 느리다. 그래서 불러온 판정기 모듈의 unit 표만 열하나로 줄인다: `J_V|A0|0` · `J_V|A1|0` · `J_D|A0|0` · `rho|A0|0` · `J_Vs|A0|0` · `J_V|A0|1` · `J_D|A0|1` · `rho|A0|1` · `J_V|A0|2` · `J_D|A0|2` · `rho|A0|2` (J_Vs 하나는 미실행). 영역 상자 둘 · 뒤 wave 셋 · 이름순과 다른 실행 순서 · 중지 앞뒤의 ρ 가 들어 있다.
- unit 을 숨기는 경우 넷은 나머지 파일 (작업 번호 · 감시 줄 · 셈 · 무결성 · 인계) 까지 앞뒤가 맞게 다시 만든다. 그래야 다른 항목이 먼저 거짓이 되지 않고 미실행 규칙이 걸린다.
- 줄이지 않은 표는 `test_f8` 이 계획과 견주고, 77 unit · 7,040 행 전체에서 정상 기록을 거부하지 않는다는 것은 §3-3 의 계산이 실제 기록으로 보였다 (계획과 미실행 규칙까지 — 시작점 칸은 v1 기록에 없다).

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
| | :301–305 | `worker_exit` 일 때 `"exitcode -9"` 가 중지 사유에 있음 · 사유에 적힌 작업자의 끝 기록이 `worker_end` 에 없음을 더 봄 | 통과 |
| | `_sealed` :312 · :342 | 합성 봉인에 `accepted` · `all_documented` true · `options=dict(pl.OPTIONS)` 를 적어 넘김 | 통과 |
| `tests/test_reil_c6_profile.py` | :108 · :151 | 가짜 `emit` · `cobyqa_options` 가 세대 인자를 받음 | 통과 |
| `tests/test_c4a_callcount.py` | :38 · :44 · :179 · :197 · :256 · :275 · :541 · :599 · :643 · :729 | 격리한 자식을 띄우는 열 줄에 `-B` 를 더함 (AE3). 고친 뒤의 바이트는 미리 정한다: 55,095 B `60b3e4aa60b7ae1f3a07d6ef6ea7588d56b5fa60a841f5661089e1ca820643da` | 통과 |

- **AE2 로 줄어드는 것:** 종료 코드 7 처럼 양수로 끝난 작업자를 이 시험이 더는 만들지 않는다. C5 의 감시는 종료 코드의 부호를 가리지 않고 끝 기록의 유무를 본다 (`reil_c5_pilot.py:478–481`). 호출 계수기가 '신호 없이 끝 기록 없이 죽은 자식' 을 문제로 적는 규칙은 그대로다.
- 급종료 시험의 종료 신호는 많아야 4 번이다 (작업자 둘이 스스로에게 하나씩 · 부모의 종료 신호 하나 · 소유하지 않은 프로세스의 정리 하나 — 소스로 셈). 상한 5 는 그대로다.
- **AE3 의 까닭:** 격리 모드 (`-I`) 의 자식은 `PYTHONDONTWRITEBYTECODE` 를 무시한다. §208 은 이 환경을 쓰는 실행을 모두 `-B` 또는 그 변수로 부르라고 했다. 실행 목록의 다른 시험 파일에는 `-B` 없이 격리 자식을 띄우는 줄이 없다.

### 6-3. 실행 목록과 호출 상한

- **실행 목록 16 파일 (순서까지 고정)** = 2026-12-08 GREEN 의 13 을 그때의 순서로 — `test_c4a_callcount.py` · `test_reil_c4_0a.py` · `_0a_fix` · `_0b1` · `_0b1_fix` · `_0b1_fix2` · `_0b2` · `_0b2_fix` · `test_reil_c4e.py` · `test_reil_c4e1_launch.py` · `test_reil_c4e1_runner.py` · `test_reil_c4e_fix.py` · `test_reil_c4a.py` — 그 뒤에 `test_reil_c4a_opts2.py` · `test_reil_c5_pilot.py` · `test_reil_c6_profile.py`.
  수집되는 이름은 352 + 151 + 43 + 20 = **566** 이고, 앞의 352 는 2026-12-08 의 목록 (`fe85bd73…`) 과 같아야 한다.
- **RED 여섯** = 같은 순서에서 `test_c4a_callcount.py` · `test_reil_c4_0b2.py` · `test_reil_c4a.py` · `test_reil_c4a_opts2.py` · `test_reil_c5_pilot.py` · `test_reil_c6_profile.py` — 이름 239 + 151 = **390**.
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
| M1 시험 고정 | 새 시험 · 고친 시험 · 허용표 · 기대 이름 목록 566 · RED 기대 목록을 커밋한다. **여기서 그 바이트를 고정한다** | — | — |
| M2 수집 | 16 파일을 수집해 시험 이름마다의 허용표를 만든다 (**2**). 수집한 이름이 기대 목록과 순서까지 같아야 한다 | 시험 준비 | 120 s |
| M3 RED | 구현 전 코드에서 여섯 파일을 돌려 기대 목록과 견준다 (**3**) | 시험이 빠진 기능을 잡는지 | 600 s |
| M4 구현 | §5 의 표대로 고치고 커밋한다. 시험 파일은 고치지 않는다 | — | — |
| M5 `emit-v2` | 후보 봉인을 만들고 (**4**) 등록 값과 견준 뒤 `W1_DIFF.json` 과 함께 커밋한다 | 새 옵션의 봉인 | 180 s |
| M6 `check-v2` | 다시 만들어 그 폴더와 바이트로 견준다 (**5**) | 새 옵션의 봉인 | 180 s |
| M7 `check NS` | 고친 스크립트의 옛 세대 경로가 옛 봉인과 같은 바이트를 내는지 본다 (**6**) | 고친 코드가 옛 세대를 보존하는지 — §208 의 `check` 인정과 무관 | 180 s |
| M8 GREEN | 깨끗한 커밋에서 16 파일을 한 번 돌린다 (**7**) | 고친 코드의 시험 | 1,800 s |
| M9 마무리 | 끝 게이트 1 회 → 결과 보고서 · 원장 · 두 창 결과 검토 준비 | 환경이 그대로인지 | — |

- **M1 에서 정하는 것:** ① 기대 이름 목록 — 수집하지 않고 시험 파일의 글자에서 만든다 (2026-12-08 의 352 + 새 151 + C5 43 + C6 20). ② RED 기대 목록 — 이름마다 결과 · 예외형 · 예외가 난 자리 (계수기가 적는 마지막 프레임의 파일과 함수). ③ 허용표와 고친 시험 다섯의 sha256. `tests/test_c4a_callcount.py` 는 §6-2 에 미리 적은 바이트여야 한다.
- **M1 에서 시험을 더할 수는 있다.** 까닭을 적고, K1 의 합 371 을 올리지 않고, 위의 수를 새 수로 다시 적는다. §6 에 적은 시험을 빼거나 · 줄이거나 · 뜻을 바꿔야 하면 멈추고 알린다.
- **M3 의 비교:** 이름마다 결과 · 예외형 · 자리가 기대 목록과 같아야 한다. 종류가 같아도 자리가 다르면 다른 까닭으로 떨어진 것이므로 멈춘다.

### 7-2. 모든 실행에 공통

- **범위.** 2026-12-01 정정 기록은 실행 직전 확인을 C4-A 의 실행에만 적었다. 여기서는 **2b 의 모든 실행** (위의 기록 실행 일곱과 §7-3 의 개발 실행) 으로 넓힌다.
- **실행 하나의 순서** — 단계 실행기가 매번 이 순서로 한다.
  1. 멈춤 표지가 있거나 같은 이름의 기록이 이미 있으면 거부한다.
  2. §2 의 **네 식별** (게이트 · 대조기 · `env_profile.py` · `NS` 의 MANIFEST) 의 바이트를 확인한다.
  3. 저장소 뿌리에서 고치지 않은 게이트를 새 보고서 파일로 한 번 부른다: `/usr/bin/python3.11 -I -B bms-balancing/scripts/reil_c4a_env_gate.py --out <새 파일>`
  4. **통과의 뜻:** rc 0 · 보고서의 `ok` true · `tool_sha256` = 게이트의 고정값 · 검사 여덟이 빠짐없이 있고 모두 `ok` true · `n_problems` 0 · `problems` 가 빈 목록 · `tool_error` 없음. 이때만 명령을 띄운다.
  5. 명령이 끝나면 남은 자손 프로세스를 확인하고 끝 기록을 쓴다.
- **통과가 아닐 때** — §208 의 문안대로 나눈다. 셋 모두 멈춤 표지를 남기고, 표지가 있으면 그 뒤의 어떤 실행도 (기록 · 개발) 시작하지 않는다.

  | 경우 | 처리 |
  |---|---|
  | 네 식별 가운데 하나라도 다르거나 없음 · 보고서에 `TOOL_ERROR` 밖의 문제가 하나라도 있음 (rc 1 이든 3 이든) | **무효** — 결속과 `check` 인정이 함께 끝난다. 다시 설치하거나 고치지 않는다. 새 C4-ENV 승인이 필요하다 |
  | 문제가 모두 `TOOL_ERROR` · 게이트 자신의 예외 · 시간 초과 · 신호 종료 · 보고서가 없거나 꼴이 다름 | **보류** — 까닭을 보고하고 1저자가 정할 때까지 결속을 쓰지 않는다 |
  | rc 2 (사용법 · 보고서 파일이 이미 있음) | 무효가 아니다. 그 실행을 멈추고 알린다 |

- **두 가지를 나눠 적는다.** 게이트는 **옛 기준** (고치지 않은 게이트와 `NS`) 의 환경 확인이다. 고친 옵션 코드가 맞다는 근거는 M5 – M8 이고, 게이트 통과를 그 근거로 쓰지 않는다.
- **단계 실행기와 기록 확인 도구** (`evidence/reil_opts2_impl_20261223/tools/` 의 `run_stage.py` · `check_records.py` · 표준 라이브러리만): 명령 · 환경 · 시간 상한은 파일 안에 고정한다. M0 의 자가 시험은 가짜 게이트와 가짜 명령으로 아래를 하나씩 본다 — 게이트 rc 0 · 1 · 2 · 3 (도구 오류만 · 다른 문제가 섞임) · rc 0 인데 문제 목록이 비어 있지 않음 · 보고서 없음 · 네 식별 가운데 하나가 다름 · 멈춤 표지 · 같은 이름의 기록 · 시간 상한을 넘긴 명령 · 개발 실행 21 번째 · 누적 60 분 초과 · 끝 기록이 없는 개발 폴더 · 지우거나 건너뛴 개발 번호 · 이름 하나가 빠진 GREEN · 이름 중복 · RED 의 결과를 GREEN 으로 다시 쓴 것 · 개발 기록을 기록 실행으로 바꿔친 것.
- **원문을 두는 곳:** `evidence/reil_opts2_impl_20261223/` — 게이트의 보고서 원문과 종료 상태는 `gates/`, 단계의 기록은 단계 이름의 폴더, 개발 실행은 `dev/`.
- **환경 변수:** `HOME` `/root` · `PATH` `/usr/bin:/bin` · `LANG` `C.UTF-8` · `PYTHONDONTWRITEBYTECODE` `1` · pytest 단계만 `PYTHONPATH` = `R/pytest_t` · `TMPDIR` 과 `MPLCONFIGDIR` = `SP₀` 와 `R` **밖의 새 폴더** (경로를 기록). 파이썬 명령에는 모두 `-B` 를 붙이고, pytest 는 `-B -m pytest -p no:cacheprovider` 로 부른다. 네트워크는 쓰지 않는다. `site-packages` 와 `pytest_t` 안에는 쓰지 않는다.
- 기록 위치를 받는 시험이 있어 환경 변수를 더 준다: M8 에 `REIL_C4_FIX_EVIDENCE` (근거 폴더의 `fix_outcome/`) 와 `REIL_C4_FIX_STEP` (`opts2_green`) — 없으면 `test_reil_c4_0a_fix.py` 의 기록용 시험이 실패한다 — 와 `REIL_OPTS2_EVIDENCE` (`t2_points/`). 개발 실행에서는 `dev/` 아래의 그 번호 폴더를 준다.
- **실행마다 적는 것:** 띄우기 전에 명령 · 환경 · 시간 상한 · HEAD · 작업트리 상태 · 시작 시각. 끝난 뒤에 끝 시각 · rc · 표준 출력과 오류의 크기와 sha256 · 만들어진 파일의 목록과 sha256 · 남은 자손 프로세스 · 인덱스에 올라간 파일의 목록.
- **확인 도구** ([A]`CI-N1`): 위 값은 목록이 비었는지 · 크기와 sha256 이 맞는지를 칸으로 직접 본다. 결과 보고서의 숫자는 기록에서 읽어 넣고, 기록에 없는 값을 손으로 적지 않는다.

### 7-3. 개발 실행 (AE4 로 정함)

- 시험과 구현을 쓰는 동안 같은 환경에서 돌려 보는 실행이다. **판정에 쓰지 않는다.** 판정은 기록 실행 한 번씩만으로 한다.
- **상한:** 합쳐서 20 번 · 게이트를 넣은 실행 시간의 합 60 분.
- **다시 세기:** 실행마다 `dev/01/` – `dev/20/` 의 새 폴더를 쓰고, 시작하기 전에 `dev/INDEX.jsonl` 에 번호와 시각을 한 줄 먼저 적는다. 단계 실행기는 새 실행을 시작할 때마다 폴더 수와 걸린 시간을 기록에서 다시 센다. 한 번의 상한은 60 분에서 그때까지의 합을 뺀 값과 그 단계의 상한 가운데 작은 쪽이다. 끝 기록이 없는 폴더는 그 실행의 상한을 모두 쓴 것으로 센다. 21 번째와 60 분을 넘는 시작은 거부한다. 색인의 번호와 폴더가 1 부터 빈 곳 없이 서로 같지 않으면 (폴더를 지웠거나 번호를 건너뜀) 그것도 거부한다.
- **나누기:** `TMPDIR` · `MPLCONFIGDIR` 도 기록 실행과 다른 폴더를 쓴다. 게이트는 똑같이 매번 부르고, 실패한 실행도 모두 남긴다. `emit-v2` 를 해 볼 때는 저장소 밖에 쓴다.
- **때는 둘이다.** M0 과 M1 사이에는 옛 코드에서 시험을 돌려 보고, M4 동안에는 구현을 돌려 본다. M1 뒤에는 시험 · 허용표 · 기대 목록을 고치지 않는다. 고쳐야 하면 멈추고 알린다.

### 7-4. 멈춤

- 기록 실행은 일곱이고 단계마다 **한 번**이다. 재시도하지 않는다.
- 아래 가운데 하나라도 나오면 그 자리에서 멈추고 1저자에게 알린다: 게이트가 통과가 아님 (§7-2) · 수집한 이름이나 시험 결과가 기대와 다름 · 등록 값과 다른 봉인 바이트 · 설명 안 된 차이 · 호출 상한이나 시간 상한을 넘음 · 남은 자손 프로세스 · §5 에 적은 범위 밖을 고쳐야 함 · 허용 오차가 필요해 보임.
- 게이트가 환경의 차이를 알리면 §208 의 규칙이 앞선다.

## §8 통과 조건

1. 기록 실행 일곱마다 직전 게이트가 §7-2 의 뜻으로 통과한 원문이 있고, 끝 게이트도 같다.
2. M2 에서 수집한 이름 566 이 M1 의 기대 목록과 순서까지 같다.
3. RED 의 결과가 기대 목록과 이름마다 같다 (결과 · 예외형 · 난 자리).
4. 후보 봉인의 sha256 이 등록 값과 같고, 나머지 아홉 파일이 `NS` 와 같다. 차이표에 설명 안 된 차이가 0 이다.
5. `check-v2` 와 옛 세대 `check NS` 가 모두 `check OK` · rc 0 이다.
6. GREEN 이 **전체**를 돌았다: 돈 이름의 목록 = M2 의 566 (순서까지 · 중복 0) · 계수기의 단계 이름 `GREEN` · 돌지 않은 것 0 · 계수기의 문제 0. 실패와 오류가 0 이고, 건너뜀은 허용된 하나 (`test_reil_c4e1_runner.py` 모듈) 뿐이고, 호출 상한을 넘은 것이 0 이다. M3 이나 개발 실행의 결과를 대신 쓰지 않는다.
7. T2 의 368 점에서 시험이 따로 본 첫 인자 · `x_first` · `x_base` · 참조 계산이 모두 정확히 같고, 점 기록의 수가 368 이다. 계수기에 적힌 실제 `minimize` 호출 수도 이름마다 64 · 64 · 64 · 64 · 56 · 56 이다.
8. §4-9 의 파일과 §5 에 적은 범위 밖의 파일의 바이트가 그대로다. 시험 파일의 바이트가 M1 때와 같다.
9. 개발 실행이 20 번 이하 · 합 60 분 이하이고, 그 기록이 판정에 쓰이지 않았다. 모든 실행의 남은 자손 프로세스가 0 이고, 원문의 크기와 sha256 이 기록과 맞는다.

## §9 밝힐 것

1. **E1 launcher 는 이 뒤로 이 브랜치의 끝 코드에서 돌지 않는다.** `scripts/reil_c4e1_launch.py:93–94` 가 고치기 전 프로필 스크립트의 sha256 을 고정해 두었기 때문이다. E1 은 끝났고 (원장 §122), 재현은 그 커밋에서 한다. 봉인 · 재구축 실행기 (`reil_c4_env_reseal_run.py` · `reil_c4_env_rebuild_run.py`) 도 옛 스크립트의 sha256 을 고정해 같은 처지다. 환경이 무효가 되면 재구축 실행기도 새로 승인받아 고쳐야 한다.
2. **건조 실행 (`h.dryrun` · `hb.dryrun_b`) 은 C4-B 구현 요청까지 쓰지 못한다.** 배열 기록 `ARRAYS.json` 이 적은 옛 봉인 (`reil_c6_rebuild_20261013` · `4f120948…`) 은 옵션이 달라 거부되고, 새 봉인은 그 기록과 달라 거부된다. 가짜 식별을 쓰는 시험은 영향이 없다.
3. **작업자가 돌려주지 못하고 끊긴 행의 시작점은 남지 않는다.** 시간 · 비용 · 자원 때문의 중지, 다른 작업의 구조 오류, 작업자의 비정상 종료가 그렇다. 감시 모듈은 그 행의 부분 기록을 받지 못한다. 그 행은 '돌려받지 못함' 으로 세고, 그 unit 은 미완이라 인계되지 않는다 (`AD5`). 스스로 구조 중지한 작업의 부분 기록은 여기에 들지 않는다 — 그것은 돌아오고, 두 검사가 모두 본다.
4. **정확한 경계에 놓은 시작점 16 은 모두 '안 옮김' 이다.** 다만 두 가지가 서로 다른 점에서 일어난다. 정규화 값이 ±1 에서 반올림만큼 벗어났다가 ±1 로 바뀌는 점이 넷 (A0 첫 좌표의 0.6 과 1.1 · 넓은 상자 첫째와 둘째 좌표의 0.3) 이고, 되돌린 원 단위 값이 준 값과 달라지는 점도 넷이다 — 1 ULP 셋 (0.6 → 0.6000000000000001 · 0.3 → 0.30000000000000004 둘) 과 5 ULP 하나 (A0 셋째 좌표의 0.005 → 0.0050000000000000044). COBYQA 의 되돌림 계산이 그렇고, `x_base` 는 이 값까지 맞춘다.
5. 판정기 v4 는 v1 의 기록에 쓰지 않는다. v1 기록에는 새 칸이 없어 거짓이 된다. v1 의 판정과 인계는 그대로다.
6. **더 엄격해지는 자리 넷.** ① 시작점을 적기 전에 난 구조 중지 (예: 작업의 설정 오류) 는 부분 기록에 예측 칸이 없어 실행 전체가 유효하지 않게 된다. ② wave 를 불렀는데 완료 행도 돌려받은 부분 기록도 하나도 없는 실행 (남은 시간이 모자라 첫 wave 를 시작하지 않은 것 포함) 과 ③ 인계할 unit 의 128 행이 모두 평가 전에 끝난 실행을 판정기가 유효하지 않다고 본다. ④ 자료 관문의 결과가 2026-12-08 실행과 다르면 판정기가 거부한다 — 입력이 같으므로 달라졌다면 원인을 먼저 봐야 한다. 이 판정기는 그 고정된 입력에만 쓴다.
7. **판정기가 못 잡는 것 셋.** ① 구현이 `fun` 의 첫 인자 대신 예측을 베껴 적은 것 — 기록만 보면 정상과 같다. T2 와 버퍼 시험의 몫이다. ② 실제로 평가했는데 평가 수 0 · `solver_error` · 까닭까지 앞뒤가 맞게 바꿔 미관측으로 꾸민 행. ③ 기록 전체를 앞뒤가 맞게 다시 만든 것 — 예를 들어 마지막 감시 줄에 없던 전역 중지를 적고 그 뒤의 ρ 를 미실행으로 옮긴 기록 (§3-3). 숨긴 unit 은 인계되지 않는다. 판정기는 실수와 부분적인 변조를 잡는 것이지, 모든 파일을 고쳐 쓸 수 있는 사람을 막는 것이 아니다.
8. 이 요청은 0.1 이 더 나은 값인지 시험하지 않는다. 그 결정은 §182 에서 끝났고, 여기서는 정한 값이 그대로 전달되고 기록되는지만 본다.
9. Phase B 행의 시작점을 판정기 쪽에서 다시 계산하는 일은 C4-B 구현 요청에서 정한다. 이번에는 행의 칸과 예측 함수만 공통으로 쓴다.
10. W2 의 옛 세대 보존을 이렇게 읽었다: 옛 상수 · 옛 봉인 · C5 와 C4-E 의 경로는 그대로 두고, C4-A 실행기와 launcher 는 새 세대만 가리킨다. 두 세대를 고르는 스위치를 두면 잘못 고를 자리가 생긴다.
11. 옵션 v2 문서 T5 는 정상 기록까지 한 줄에 적고 "각각 거부" 로 끝난다. 이렇게 읽었다: 바르게 적힌 경우는 받아들이고 나머지를 거부한다. 무호출은 '미관측' 으로 적히고 일치로 세지 않는다.
12. 호출 계수기는 시작할 때 정해 둔 모듈에서만 `minimize` 의 별칭을 찾는다 (`tests/c4a_callcount.py:84`). C5 · C6 시험 모듈은 그 목록에 없다. 두 모듈이 부르는 `minimize` 는 원래 이름을 거치므로 세어지지만, 별칭 검사의 보호는 받지 않는다.
13. 따로 변이 검사 (코드를 일부러 망가뜨려 시험이 잡는지 보는 것) 를 하지 않는다. T5 · T6 의 변조 시험이 그 몫을 한다. 부족하면 두 창이 자리를 짚어 달라 (§13 의 4).
14. **재구축한 환경은 지금 컨테이너 안에만 있다.** 2b 를 끝내기 전에 컨테이너가 바뀌면 환경이 사라지고, 게이트가 그것을 알린다. 그때는 §208 대로 결속이 무효가 되고 새 C4-ENV 승인이 필요하다.

## §10 하지 않는 것

자료 복원 · REIL 원자료 · `util_LFP.py` 원본 읽기 · 설치 · 재구축 · 환경의 수리 · 정리 · 환경 게이트의 수정 · C4-ENV 최종 봉인 · 소스 목록 봉인 · Phase A v2 실행 · C4-A v1 의 재판정 · C4-B · C5 재실행 · 네트워크 조회 · COMSOL (1저자가 다시 쓸 수 있다고 알릴 때까지 보류).

## §11 닫힘 대조표

**(가) v1 회신의 지적** — 원장 §211 의 표 28 줄.

| 표 | 지적 | 이 판에서 닫은 자리 |
|---|---|---|
| 1 | 판정 엇갈림 | AE1 — 이 문서 |
| 2 | 설계의 뼈대 (둘 다 맞음) | 그대로 (§4-1 – §4-3) |
| 3 | [C]`CJ-IF1` · [A]`CJ-IF1` C5 급종료 | AE2 — §6-2 의 두 줄 · 줄어드는 것과 신호 수를 적음 |
| 4 | [C]`CJ-B6` · [A]`CJ-IF2` ① 평가 0 인 행 | §6-2 의 T17 줄 · §4-5 의 '세는 수' |
| 5 | [C]`CJ-B3` · [A]`CJ-IF3` 판정기의 이름 목록 | §4-7 첫 항목 · §5 · `test_f2_frame_lists_agree` |
| 6 | [C]`CJ-B1` 두 작업의 맞바꿈 | §4-7 의 3–5 · T5 `pair_swap` 등 · §3-3 의 실제 기록 대조 |
| 7 | [C]`CJ-B1` · [A]`CJ-IF3` 봉인 안쪽의 바이트 | §4-7 의 1 과 옵션 표 · `box_file` · `npy_file` · `options_file` |
| 8 | [C]`CJ-B2` · [A]`CJ-IF3` 부분 기록 | §4-5 의 P3 · §4-7 의 7 · T5 의 부분 기록 경우 |
| 9 | [C]`CJ-B6` · [A]`CJ-IF3` 평가 0 의 갈래 · 나눠 세기 | §4-5 의 표와 '세는 수' · §4-7 의 6 · 8 |
| 10 | [C]`CJ-B3` 행의 순서 | §4-7 의 5 · `complete` (뒤 wave 가 있는 정상 폴더) · `row_order_in_unit` |
| 11 | [C]`CJ-B3` 정상 기준 · 중앙 | §6-1 '바탕 폴더' · 항목 17 을 이름으로 단언 · 거부는 걸린 번호까지 단언 · 중앙은 따로 |
| 12 | [A]`CJ-IF3` 옵션 항목이 견줄 칸 | §4-7 의 옵션 표 · `one_value_everywhere` 등 15 경우 |
| 13 | [C]`CJ-B4` · [A]`CJ-IF4` 첫 호출의 기록 | §4-4 의 코드 · T2 의 네 시험 |
| 14 | [C]`CJ-B4` 문턱과 고정 폭 | T3 의 두 시험 (기대값은 §3-3) |
| 15 | [C]`CJ-B5` 합성 호출의 옵션 | §4-1 · `test_t06_the_synthetic_call_uses_the_generation` |
| 16 | [C]`CJ-B5` 건조 진입점 · `DRY_OPTIONS` | §4-6 · T6 의 두 시험 |
| 17 | [C]`CJ-IF2` RED 의 예외형과 자리 | §7-1 의 M1 ② 와 M3 의 비교 · T7 의 출처 고정 |
| 18 | [A]`CJ-IF4` 끝의 옵션 다시 읽기 | §4-5 '끝의 다시 읽기' · §5 · `test_f7_options_read_again_at_the_end` |
| 19 | [A]`CJ-IF4` 옵션 메타 · 식별의 거부 조건 | §4-5 의 네 조건 · §4-6 · T6 의 두 시험 |
| 20 | [A]`CJ-IF4` `_run_local` 의 순서 | §4-4 의 코드 · 감싸기는 시험으로 고정 |
| 21 | [A]`CJ-IF4` · `CJ-IF2` ② ③ 형 검사 등 | §4-5 '형' · §6-2 의 `_done` · `test_b0_1` · T5 는 `x_first` · `x_base` 를 바꾼다 |
| 22 | [C]`CJ-B7` 격리 자식의 `-B` | AE3 — §6-2 · §6-3 의 허용표 |
| 23 | [C]`CJ-B7` · [A]`CJ-N1` 게이트의 앞뒤 | §7-2 의 순서와 분류 표 |
| 24 | [C]`CJ-B8` GREEN 의 완전성 | §7-1 의 M1 ① · M2 · §8 의 2 · 6 · 7 |
| 25 | [C]`CJ-B8` · [A]`CJ-N1` 개발 실행 | AE4 — §7-3 · §8 의 9 |
| 26 | [C]`CJ-N1` 1 ULP | §9 의 4 · T8 |
| 27 | [A]`CJ-N3` 반경의 전제 · 이웃 값 | §4-3 의 두 항목 |
| 28 | [A]`CJ-N2` · `CJ-N4` 계수기 별칭 등 | §9 의 12 · §4-5 의 `opts_path` · §12 의 `AD2` |

**(나) 옵션 v2 문서와 앞 기록에서 넘어온 것**

| 닫을 것 | 닫힘 조건 | 이 요청서의 자리 |
|---|---|---|
| [C]`CO-IF1` | 정정 문안 · 충돌 · 임계값 · 고정 변수 분기 · 차원별 기대 | §4-3 · §6-1 T3 · T4 · T7 · T8 |
| [C]`CO-IF2` · [A]`CO-IF2` | 진입 즉시 복사 · 무호출 · 독립 재계산 · 정규화 공간 · 허용 오차 · 이중 확인 | §4-3 – §4-5 · §4-7 · T2 · T5 · T7 · T8 |
| [C]`CO-IF3` · [A]`CO-IF1` | 결속표 · 두 대조 · 옵션 직접 대조 · 두 단 차이표 · 시험 순서 | §4-1 · §4-2 · §4-6 · §5 · T6 · §7 |
| [C]`CI-N3` (결과 정정 기록 §5) | 직전 확인을 2b 로 넓힘 · 옛 기준 확인과 고친 코드 시험의 구분 · 원문 폴더 · 게이트 갱신은 뒤로 | §7-2 · §5 의 둘째 항목 |
| [A]`CI-N1` | 확인 도구가 칸을 직접 봄 · 손으로 적은 값 0 | §7-2 |
| [A]`CO-IF3` | 폴백 없음 · v1 `STORE_A` 거부 · v2 폴더 분리 | 일부만 (§4-5 의 `load_store_a`) — 나머지는 Phase A v2 실행 요청과 C4-B 구현 요청 |

## §12 1저자가 확정할 것

`AD4` (개발 실행) 는 AE4 로 정했다. 나머지 넷은 두 창이 모두 지지했고, 단서를 붙여 권고로 적는다. 구현 승인 때 함께 확정한다.

| # | 정할 것 | 권고와 까닭 | 붙는 단서 | 다른 길 |
|---|---|---|---|---|
| `AD1` | 후보 봉인 폴더를 언제 저장소에 만드나 | **2b 에서 만든다.** 바이트를 미리 등록해 두었고, 시험을 통과한 코드의 상수를 순서 3 에서 다시 고치지 않아도 된다 | **후보로만.** 순서 3 의 새 `check` · 새 게이트 · 소스 봉인 전에는 Phase A v2 에 쓰지 않는다 | 2b 에서는 저장소 밖에만 만들고 순서 3 에서 폴더를 만든다 |
| `AD2` | 보존된 util 사본을 합성 곡선으로 부르는 기존 시험 | **돌린다.** 합성 곡선만 쓰고 (원자료 0), 빼면 고친 공통 함수의 회귀를 덜 본다 | §6-3 에 적은 그 사본 하나 (32,909 B · `bdf78273…`) 와 합성 입력에만. 구현 승인 글에 이 항목을 따로 적는다. 파일 목록은 §6-3 이고 새로 더해지는 것은 `tests/test_reil_c5_pilot.py:478` 의 시험 하나다 | 그 시험을 빼고 돌린다 |
| `AD3` | 정확히 경계에 놓인 시작점의 '옮김' 표시 | **'안 옮김' 으로 적는다** (§4-3). 옵션 v2 문서의 T8 과 맞고 새 허용 오차가 필요 없다 | 원 단위 값이 정확히 경계값일 때만. 바로 옆 값에는 쓰지 않는다 | 정규화 값의 글자 그대로 비교 — 경계점 16 가운데 넷이 '옮김' 이 된다 |
| `AD5` | 끊긴 실행의 시작점 | **남기지 않는다.** 감시 모듈을 고치지 않는다. 그 unit 은 어차피 인계되지 않는다 | 강제로 끊겨 **실제로 돌려받지 못한** 행에만. 돌려받은 부분 기록은 평가 수 0 이라도 확인한다 | 감시 모듈을 고쳐 남긴다 (시험 범위가 커진다) |

## §13 두 창에 묻는 것

1. §4-7 의 계획 되살리기와 미실행 규칙이 **정상 실행을 거부할 자리**가 있는가 — 특히 전역 중지가 있는 실행, 남은 시간이 모자라 시작하지 않은 wave, 자료 관문에 걸린 행.
2. 바뀐 기록 가운데 두 새 항목이 못 잡는 것이 §9 의 7 말고 더 있는가.
3. §4-5 의 P3 항목과 부분 기록의 규칙이 감시 모듈 (`reil_c4_monitor.py`) 이 실제로 돌려주는 꼴과 맞는가.
4. §6-1 의 시험 가운데 구현이 틀려도 통과하는 것이 남아 있는가. 경우마다 적은 '그 항목만 거짓' 과 걸리는 번호가 성립하는가.
5. RED 의 예상이 틀린 것이 있는가. §6-2 에 없는데 깨질 기존 시험이 있는가.
6. §7-2 의 무효 · 보류 · 멈춤의 구분이 §208 과 맞는가. §7-3 의 다시 세기에 빠져나갈 자리가 있는가.
7. §11 (가) 의 표에서 닫히지 않은 지적이 있는가.
