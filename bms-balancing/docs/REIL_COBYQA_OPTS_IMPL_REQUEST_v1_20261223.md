# REIL COBYQA 옵션 v2 구현 요청서 v1 (순서의 2b) — `initial_tr_radius` 0.1 · 실제 시작점 기록 · 무자료 시험 · 2026-12-23

> **상태: 문서만.** 이 문서를 쓰는 동안 구현 · 시험 (수집 포함) · `emit` / `check` · 재구축 venv 의 파이썬 호출은 0 이다. 한 일은 셋이다 — 커밋된 파일과 재구축 venv 안의 COBYQA · SciPy 원문을 읽은 것, 커밋된 파일만 읽는 순수 파이썬 계산 하나 (§3-2), 이 문서의 인용을 바이트와 대조한 것 (같은 폴더의 `check_request.py`).
> **요청 ID:** `REIL-COBYQA-OPTS-IMPL-v1` · **앞 문서:** 옵션 요청서 v2 `docs/REIL_COBYQA_OPTIONS_AMENDMENT_REQUEST_v2_20261215.md` (`4c87812c…` · 아래에서 '옵션 v2 문서') 의 §6 순서 2b.
> **승인되면** §7 의 절차로 구현과 무자료 시험만 한다. 최종 봉인 (순서 3) · Phase A v2 (순서 4) · C4-B (순서 5) 는 따로 요청한다.
> **줄 번호의 기준:** 커밋 `272b4f7eb2fbdffcf3f265b229af4d629b835c37` 의 바이트. 경로는 `bms-balancing/` 기준이고, `NS` · `R` · `SP₀` 는 원장 §208 의 뜻 그대로다.
> 두 창이 같은 ID 를 서로 다른 것에 붙인 적이 있어 [A] = agy (대조 중) · [C] = Codex 로 적는다.

## §0 쉬운 요약

- COBYQA 는 준 시작점을 그대로 쓰지 않는다. 첫 걸음 크기 (`initial_tr_radius`) 를 보고 경계에 가까운 좌표를 먼저 옮긴다. 지금 값 1.0 에서는 시작점 128 개가 59 개로 뭉쳤다. 그래서 0.1 로 바꾸기로 정했다 (원장 §182).
- 이 문서는 그 결정을 코드에 넣는 설계다. 바뀌는 것은 셋이다 — ① 옵션 값과 그 봉인, ② 행마다 '실제로 어디서 시작했나' 를 적는 칸, ③ 그 기록이 맞는지 두 번 확인하는 검사 (실행기 한 번 · 판정기 한 번).
- 시험은 가짜 자료로만 한다. REIL 원자료와 `util_LFP.py` 원본은 열지 않는다.
- 1저자가 정할 것은 다섯이다 (§12 `AD1`–`AD5`). 승인 전에는 아무것도 구현하거나 돌리지 않는다.

## §1 요청하는 것

1. 옵션 세대 둘 (옛 1.0 · 새 0.1) 을 이름으로 나누고, C4-A 의 모든 경로가 새 세대를 가리키게 한다 (§4-1 · §4-6 · §5).
2. 새 옵션으로 만든 C6 봉인을 **후보** 로 하나 만든다. 바이트는 미리 정해 둔 값과 같아야 한다 (§4-2).
3. 행마다 실제 시작점의 예측과 관측을 적고, 실행기와 판정기가 따로 대조한다 (§4-3 – §4-5 · §4-7).
4. 무자료 시험 T1–T8 과 기존 시험의 수정 (§6), 재결속한 환경에서의 실행 (§7).

## §2 근거와 고정 식별

| 무엇 | 값 |
|---|---|
| 정한 것 | `initial_tr_radius` 1.0 → 0.1 과 부속 A 의 정정 효력 (원장 §182) · W1–W5 (§177) · Y1–Y3 (§181) · 재결속 (§208) · 결과 보고서 정정 기록의 효력 (§207) |
| 결과 보고서 정정 기록 | `docs/REIL_C4_ENV_REBUILD_RESULT_CORRECTION_20261223.md` · 13,926 B · `a5bc81b6aed584eb154eb78a603ba24b0a3ebb90945e2d6946702fb96951ce36` |
| 환경 | 재구축 venv (`R/venv` · `R/pytest_t`) + 옛 봉인 `NS` — 2b 한정 · 순서 3 전까지 (§208) |
| 환경 게이트 (고치지 않는다) | `scripts/reil_c4a_env_gate.py` · 21,268 B · `ad0e38d5678067f71c7f3d9db4347ed9ecdc626483e4ba6a3686f3f1d4caa4f9` |
| 옛 봉인 `NS` | `reil_c6_rebuild_20261124/` · `MANIFEST.json` `44e7900e5ab280b9a1b2002f3c5c981c7c0e3141e92047bbdbcfdaae2ebcf39e` · `COBYQA_OPTIONS.json` 2,823 B `0317d11b240a948f86b75f049a75cef59a6673a7585fb32f8257901d99b9ee14` |
| Phase A 배열 (실행기가 실제로 읽는 것) | `reil_c4_arrays_20261013/` · `MANIFEST.json` `861c33aceb40befd3f707f2aa0b53fe159031f75766e91fff765666254d8b06c` — npy 넷은 `NS` 의 것과 같은 sha256 |
| COBYQA 원문 (SciPy 1.17.1 · 재구축 venv) | 봉인에 적는 다섯: `main.py` `c33d0cda…` · `problem.py` `4a23e09a…` · `framework.py` `94878a0a…` · `settings.py` `a207e24a…` · `models.py` 50,694 B `2c63e4d2d7a8541b1edb96e421e3e494580e507a3add59db28b5e1e20c598520`. 더 읽은 것: `utils/math.py` `6de4fe4e…` · `optimize/_cobyqa_py.py` `ff37a382…` · `optimize/_minimize.py` `5afd3ecb…` — 이 셋의 바이트는 앞단 식별의 lock 이 설치 기록 (RECORD) 과의 대조로 지킨다 |

지금 바이트 (바꿀 파일): `scripts/reil_c6_profile.py` 15,915 `408afc4b…` · `scripts/reil_c5_pilot.py` 47,164 `73bee8dc…` · `scripts/reil_c4_e3a.py` 32,311 `33b85537…` · `scripts/reil_c4_h.py` 72,864 `7c614cd1…` · `scripts/reil_c4_hb.py` 85,307 `8b847723…` · `scripts/reil_c4a_run.py` 137,867 `90319a15…` · `scripts/reil_c4a_launch.py` 74,614 `69f996ae…`.

## §3 지금 상태

### 3-1. 코드

- 옵션 상수는 `scripts/reil_c6_profile.py:32` 하나에서 나와 `reil_c5_pilot.py:54` → `reil_c4_h.py:74` 로 복사된다. 값만 바꾸면 옛 봉인을 쓰는 C5 · C4-E 경로까지 함께 바뀐다 — W2 (옛 세대 보존) 에 어긋난다.
- 실행기의 앞단 확인 (`reil_c4a_run.py:1730` → `reil_c4_e3a.py:431` → `reil_c5_pilot.py:658`) 은 옵션을 넘기지 않아 기본값 1.0 으로 봉인 표를 본다. 뒤쪽 대조 (`reil_c4a_run.py:1765–1771`) 만 바꾸면 새 봉인이 앞단에서 거부된다 (옵션 v2 문서 §5-1).
- 행에는 준 시작점 (`x0`) 만 있고 실제로 평가를 시작한 점은 없다. `STORE_A` · `END_RECORD` 에는 옵션이 적히지 않는다.

### 3-2. 미리 해 본 계산

`evidence/reil_opts2_impl_request_20261223/design_calc.py` 가 커밋된 파일만 읽어 §4-3 의 식을 계산한다 (표준 라이브러리 · venv 0). 출력은 같은 폴더의 `design_calc.out.txt` 다.

| 본 것 | 결과 |
|---|---|
| 봉인 시작점 (영역 상자마다 128) | r 1.0 → 서로 다른 시작점 59 · 안 옮긴 행 0 · 두 seed 에 같이 있는 점 23. **r 0.1 → 128 · 88 · 0** (두 상자 모두 — 옵션 v2 문서 §1 의 표와 같다) |
| r 0.1 에서 옮긴 좌표 | 상자마다 512 가운데 49 · 옮긴 거리 (정규화) 0.0011 – 0.0499 |
| 원 단위로 견주면 생기는 오탐 | 안 옮긴 좌표 926 (463 + 463) 가운데 21 (16 + 5) 이 되돌림 반올림으로 달라 보인다 (최대 5.55e-17) → 정규화 좌표에서 정한다 |
| 경계에 정확히 놓은 시작점 16 | 정규화 값이 반올림 때문에 ±1 과 2.22e-16 다른 것이 넷 → **글자 그대로 비교하면 그 넷이 '옮김' 이 된다** (§4-3 의 규칙 · `AD3`) |
| 1 차원 정확한 유리수 격자 201 점 | r 0.1 에서 서로 다른 상 183 (r 1.0 이면 3) |
| 새 봉인의 바이트 | §4-2 의 사전 등록 값 |
| 행이 커지는 양 | `STORE_A` 약 2.94 MB · `ROWS_A` 약 2.79 MB (7,040 행) — `LIMITS_A` 의 새 산출 상한은 1 GiB |

이 계산은 COBYQA 를 부르지 않았다. 식이 실제 COBYQA 와 같은지는 T2 가 처음 확인한다.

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

- `cobyqa_options(gen=OPTS_V1)` · `emit(out, gen=OPTS_V1)` · `check(sealed, gen=OPTS_V1)`. 모르는 이름은 거부한다.
- 명령줄: `emit` · `check` 는 지금처럼 옛 세대다. `emit-v2` · `check-v2` 를 더한다. 세대를 잘못 고르면 바이트가 달라져 `check` 가 실패한다.
- 세대 이름은 봉인 파일 안에 적지 않는다. 적으면 W1 (나) 의 '의도한 차이' 가 하나 더 생긴다. 봉인이 어느 세대인지는 봉인 표의 `initial_tr_radius` 와 구현 파일 이름 (4 · 5) 으로 정해진다.

### 4-2. 후보 봉인과 사전 등록

- 폴더 `reil_c6_opts2_20261223/` — 파일 11 (MANIFEST 와 그 항목 10). README 는 넣지 않는다. `emit-v2` 가 한 번에 만들고, 그 뒤 고치지 않는다. 이름의 날짜는 이 요청서의 날짜다 (실제로 만든 때는 기록에 적는다). 새 파일 이름은 모두 이 규칙이고, 요청서의 판이 올라가도 그대로 쓴다.
- **사전 등록한 바이트** (옛 봉인에서 의도한 차이만 바꿔 만든 것 · 원문은 `evidence/reil_opts2_impl_request_20261223/expected_v2_*.json`):

  | 파일 | 크기 | sha256 |
  |---|---|---|
  | `COBYQA_OPTIONS.json` | 2,924 B | `c678341e71db1818379304dbc0fde9e517643f9e4dddf97ebd48f3188478acff` |
  | `MANIFEST.json` | 954 B | `dc4a6d04b23ea839d8a11080299811cdc0920ceacd67f72b1155c5128138d473` |
  | 나머지 9 | — | `NS` 와 같은 바이트 |

- `emit-v2` 가 낸 바이트가 하나라도 다르면 멈춘다. 등록 값을 결과에 맞춰 고치지 않는다. 이 값은 합성 호출의 기록 칸 (`synthetic_call` — 성공 여부 · 0.3 에서 1e-6 안인지 · 경고) 이 옛 봉인과 같다는 **예상** 위에 있다. 실제로 불러 본 적은 없다.
- **차이표 (W1 (나)):** `W1_DIFF.json` 에 11 파일의 두 sha256 과, 다른 두 파일의 칸별 차이를 적는다. 있어도 되는 차이는 셋뿐이다 — `options.initial_tr_radius.planned` ("1.0" → "0.1") · 구현 파일 `scipy/_lib/cobyqa/models.py` 한 줄 추가 · MANIFEST 의 `COBYQA_OPTIONS.json` 항목.
- '후보' 의 뜻: 순서 3 에서 새 `check` · 새 이름의 게이트 · 소스 목록 봉인을 거쳐 최종 봉인으로 받아들이기 전까지는 Phase A v2 에 쓰지 않는다. 같은 폴더를 받아들이므로, 시험을 통과한 코드의 상수를 순서 3 에서 다시 고칠 필요가 없다 (`AD1`).

### 4-3. 실제 시작점의 예측

`scripts/reil_c4_h.py` 에 순수 파이썬 함수 둘을 더한다. COBYQA 는 아래 계산을 넘파이의 따로 떨어진 원소별 연산으로 하므로, 같은 순서의 파이썬 `float` 계산이 같은 값을 낸다.

| 순서 | COBYQA 원문 | 식 (좌표마다) |
|---|---|---|
| ① 고정 좌표 | `problem.py` :689–701 · `utils/math.py` :28–33 | `tol = 10.0 * EPS * max(n, 1.0) * max(1, 경계의 최대 절댓값)` (`EPS` = 2⁻⁵²) · 폭이 `tol` 보다 작으면 고정 · 값 = 중앙을 경계 안으로 자른 것 |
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
- **'옮김' 의 뜻:** 정규화 좌표에서 `zb != z0` 이면 옮김이다. **한 가지만 예외다** — 투영한 시작점이 원 단위로 정확히 경계값이고 COBYQA 도 그 경계로 놓은 좌표는 옮김이 아니다. 옵션 v2 문서 §3-2 의 글자 그대로면 §3-2 의 경계점 16 가운데 넷이 옮김으로 적혀 같은 문서 §7 T8 (정확 경계는 False) 과 어긋난다. 새 허용 오차는 두지 않는다 (`AD3`).
- **미지원으로 멈추는 것** (구조 중지 · 값을 바꿔 계속하지 않는다): 모든 좌표가 고정 · `scale` 이 True 가 아님 · 경계나 시작점이 유한하지 않거나 뒤집힘 · 반경이 유한한 양의 실수가 아님 · 차원 불일치. 일부 좌표만 고정인 경우는 위 식으로 정확히 다룬다. 지금 Phase A 에는 고정 좌표가 없다.

### 4-4. 행에 더하는 칸

`_run_local` (`reil_c4_h.py:807` — Phase A · B 공통) 이 모든 행에 적는다. 좌표의 순서와 단위는 `fun` 이 받는 자유 변수 벡터와 같다 (원 단위).

| 칸 | 값 |
|---|---|
| `x_base` | 실행 전 예측 (§4-3) |
| `x_first` | `fun` 의 첫 호출 인자의 복사 — `fun` 의 **첫 문장**에서 적는다 (평가 수 세기 · 진행 통지 · 변수 복원 · 평가보다 먼저). 한 번도 불리지 않으면 `null` |
| `x_first_note` | 관측했으면 `null` · 아니면 까닭 (문자열) |
| `start_moved` · `start_moved_any` | 좌표마다의 참 / 거짓 · 하나라도 참인가 |
| `start_fixed` | COBYQA 가 고정으로 빼는 좌표의 번호 |
| `start_projected` | 경계 밖이라 투영된 좌표의 번호 |

- 예측은 `acc["row"] = row` (:820) 바로 뒤에 적는다. 그래서 첫 호출이 오류로 끝난 행과 구조 중지의 부분 기록 (`_partial`) 에도 남는다.
- `_run_local` 은 **적기만 한다.** 예측과 관측이 달라도 그 자리에서 멈추지 않는다 (판정은 §4-5 · §4-7).
- Phase B 의 증인 자르기 (`clip`) · 중복 대체 (`replaced`) 는 지금처럼 `reil_c4_hb.py` 의 자기 칸에 남고, 위 칸과 섞지 않는다.

### 4-5. 실행기 `reil_c4a_run.py`

- **봉인:** `SEAL` · `SEAL_MANIFEST_SHA256` (:83–84) 을 §4-2 의 폴더와 등록 값으로 바꾼다. 세대를 고르는 인자는 두지 않는다. v1 의 재현은 v1 의 커밋에서 한다.
- **옵션 확인을 함수로:** 지금 `prepare_a` 안에 있는 뒤쪽 대조 (:1764–1774) 를 `options_meta_a(seal, options, gen)` 로 떼어 낸다. 봉인 표 ↔ 옵션 값 · 구현 파일 이름 집합 ↔ 세대를 보고, 맞으면 `{"generation", "sealed_sha256", "seal_manifest_sha256", "passed"}` 를 돌려주고 아니면 시작 전에 거부한다.
- **적는 곳 셋:** `HEADER.options` (+ `maxfev`) · `STORE_A` 맨 위의 `options` · `END_RECORD.options`. `prepare_a` 는 준비 결과에 시작 값 (`options_meta`) 과, 끝에서 봉인 파일과 실제 옵션으로 다시 만드는 함수 (`options_now` — 지금의 `rehash` 와 같은 꼴) 를 넣는다. `END_RECORD` 에는 다시 만든 값을 적고, 시작 값과 다르면 유효성 false 다. 스키마 이름은 `reil-c4a-store-a-v2` · `reil-c4a-end-record-v2` 로 바꾼다. `STORE_A_KEYS` (:113) 는 그대로다 — `options` 는 `row_integrity` 처럼 게시할 때 더하는 칸이다.
- `publish_store_a(..., options=...)` 는 필수 인자다. `load_store_a` 는 sha256 이 맞아도 스키마가 v2 가 아니면 거부한다 (v1 `STORE_A` `9d05499e…` 포함).
- **행 무결성** (`_completed_errors` :1327 · `row_integrity_a` :1367) 에 아래를 더한다. 하나라도 걸리면 지금 규칙대로 실행 전체의 유효성이 false 다 (W3).

  | 종류 | 조건 |
  |---|---|
  | `start_mismatch` | 계획의 `x0` 와 영역 상자로 다시 계산한 다섯 칸이 행의 값과 다름 · `x_first` ≠ `x_base` (정확 일치) |
  | `start_unobserved` | 평가 수 1 이상인데 `x_first` 가 없음 · 길이가 다름 · 유한하지 않음 · 평가 수 0 인데 `x_first` 가 있거나 까닭이 없음 |
  | `options_mismatch` | 행의 `options_received` ≠ 세대의 옵션 값 (완료 행 모두 · 평가 수 1 이상인 부분 기록) |

  - **관측 의무가 있는 행** = 완료 행 (`COMPLETED`) 가운데 평가 수 1 이상, 그리고 구조 중지의 부분 기록 (`structural_partial`) 가운데 평가 수 1 이상.
  - 옵션 v2 문서 §3-3 의 '정확 일치할 수 없는 곳만 1e-12' 는 쓰지 않는다. 같은 연산 순서로 계산하므로 그런 곳이 없다고 본다. T2 가 하나라도 다르면 오차를 두지 않고 멈춰 알린다.

### 4-6. 앞단 식별

- `c5.env_identity(*, venv, options, sealed=SEALED, impl=None, impl_root=None)` — `options` 의 기본값을 없앤다. 빠뜨리면 `TypeError` 다. `impl` 이 오면 봉인에 적힌 구현 파일 이름 집합이 그것과 같은지도 본다.
- `e3a.identity(*, venv, seal, manifest_sha256, gen=None, env_identity=None)`
  - `gen` 이 없으면 옛 세대의 옵션 (`c5.OPTIONS`) 을 **적어서** 넘긴다. 지금과 같은 동작이고, C4-E 실행기 (`reil_c4e_run.py`) 의 바이트를 고치지 않아도 된다.
  - `gen` 이 오면 그 세대의 옵션과 구현 파일 이름을 넘기고, 결과에 `options_generation` 을 적는다. 이 경우 `full_c6_check` 는 "CREDITED…" 가 아니라 `NOT_RUN` 이다 — 옛 봉인의 `check` 인정을 새 옵션으로 옮기지 않는다 (§208).
- `prepare_a` (:1730) · `h.dryrun` (:1144) · `hb.dryrun_b` (:1422) 는 `gen=h.OPTIONS_GEN` 을 넘긴다. 빠뜨리면 새 봉인이 거부된다 (T6).

### 4-7. 판정기 v4

`docs/REIL_C4A_JUDGE_DRAFT_v4_20261223.py.txt` — v3 초안에 항목 둘을 더한 새 파일이다. v3 는 이력으로 남긴다. 항목은 14 → 16 이고, 둘 다 `execution_validity` 에 들어간다. 표준 라이브러리만 쓰고, 실행기의 함수를 가져다 쓰지 않는다 (npy 읽기와 §4-3 의 식을 따로 쓴다).

- **`phase_a.options_binding`** — 아래가 모두 같은 세대여야 참이다: 후보 봉인의 MANIFEST sha256 = 고정값 · 봉인 표 (`initial_tr_radius` "0.1" · 옵션 8 · 구현 파일 5) · `HEADER.options` · `HEADER.identity.options_generation` · `STORE_A.options` · `END_RECORD.options` · 모든 완료 행과, 평가 수 1 이상인 부분 기록의 `options_received`.
- **`phase_a.start_match`** — 배열 폴더의 MANIFEST sha256 = 고정값, npy 넷 = 봉인 `SOBOL_PHASE_A.json` 의 값을 확인한 뒤, 상자는 그 파일에서, 시작점은 `run_id` (seed × 64 + 번호) 로 배열에서, 반경과 `scale` 은 봉인 표에서 얻어 다시 계산한다.
  - 완료 행마다 `x0` · 다섯 칸 · `x_first` 를 정확히 대조한다. `x_base` 와 `x_first` 를 같이 바꾼 변조도 잡힌다.
  - `ROWS_A` 의 행 = `STORE_A` 의 행 (순서까지). 두 파일 가운데 하나만 바꾼 변조를 잡는다.
  - 인계하는 unit 은 `run_id` 0–127 의 완료 행 128 이 모두 대조돼 있어야 한다.
  - 대조한 행이 0 이면 거짓이다. 예외는 wave 를 하나도 시작하지 않아 (`waves` 0) 행이 없는 실행뿐이고, 그때는 '볼 행 없음' 을 적는다 (인계도 없다).

### 4-8. launcher · 외곽 · 끝 기록기

| 파일 | 바꾸는 것 |
|---|---|
| `scripts/reil_c4a_launch.py` (같은 이름) | 봉인 둘 (:51–52) · `EXTRA_EXECUTED` 의 `reil_c6_profile.py` 바이트 · sha256 (:57–58 — 그 파일을 다 고친 뒤 적는다) · 이 요청서도 실행 요청으로 받지 않음 (:66 · :963) · `FRAME_RELPATHS` (:77–78). lock 의 고정값 (:54) 은 바뀌지 않는다 |
| 외곽 v4 `docs/REIL_C4A_OUTER_DRAFT_v4_20261223.py.txt` (새 파일) | v3 와 같은 코드에서 `FRAME_RELPATHS` · `FRAME_COPIES` 의 이름만 v4 로. 증거 폴더 이름의 꼴 (:50) 은 v2 의 새 폴더에도 맞아 그대로다 |
| 끝 기록기 v3 (`bfe8c3f3…`) | **그대로 쓴다** — 바뀌는 이름을 담고 있지 않다 |

### 4-9. 바꾸지 않는 것

환경 게이트 · 대조기 · `degradation-degeneracy/` 전부 · `scripts/reil_c4_monitor.py` · `scripts/reil_c4e_run.py` · `scripts/reil_c4e1_launch.py` · `scripts/reil_c4_env_*` · `scripts/reil_c6_mutation_proof.py` (옛 C6 봉인의 변이 증명 도구 — `check` 를 기본값인 옛 세대로 부른다 · 2b 에서 돌리지 않는다) · `tests/c4a_callcount.py` · 옛 봉인과 배열 · v3 초안 셋 · 부속 A · 시작점 배열 · seed · 상자 · 제약 · 수용 · 문턱 · 인계 조건 · 다른 옵션 7.

## §5 바꿀 자리

옵션 v2 문서 §5-2 의 표를 줄까지 정한 것이다. 이 표와 §6 의 시험, §7 의 근거 폴더 밖을 고쳐야 하면 멈추고 알린다.

| 파일 | 자리 | 바꾸는 것 |
|---|---|---|
| `scripts/reil_c6_profile.py` | :32–33 뒤 | 세대 이름 둘 · `GENERATIONS` 를 더함 |
| | :149 · :156 · :167 · :171 | `cobyqa_options` 가 그 세대의 옵션 · 구현 파일을 씀 |
| | :222–228 · :237–242 · :254–260 · 머리 글 | `emit` · `check` 의 세대 인자 · `emit-v2` · `check-v2` |
| `scripts/reil_c5_pilot.py` | :658 · :688–697 · :845 | `options` 필수 · `impl` · `cmd_identity` 가 옵션을 적어 넘김 |
| `scripts/reil_c4_e3a.py` | :427–443 | `gen` 인자 (§4-6) |
| `scripts/reil_c4_h.py` | :74–75 | `OPTIONS_GEN` · `OPTIONS` · `DRY_OPTIONS` (maxfev 50 · maxiter 100 그대로) 를 새 세대에서 |
| | :751 앞 | `shift_one` · `predict_start` 를 더함 |
| | :820 뒤 · :824–825 | 예측을 적음 · `fun` 의 첫 문장에서 `x_first` 를 적음 |
| | :1144 | 세대를 넘김 |
| `scripts/reil_c4_hb.py` | :1422 | 세대를 넘김 (한 줄) |
| `scripts/reil_c4a_run.py` | :12–13 · :83–84 · :104 | 머리 글 · 봉인 · 승인된 판의 이 요청서 이름 (`IMPL_REQUEST_OPTS`) 을 더함 |
| | :114 · :123 · :1480–1490 · :1511 | 스키마 v2 · 옵션 메타 · v1 거부 |
| | :1327–1364 · :1367– | 행 무결성 셋 |
| | :1730 · :1764–1774 · :1788 · :1795 · :1803 | 세대 · `options_meta_a` · HEADER · 준비 결과 |
| | :1849 · :1901– | 게시와 끝 기록의 옵션 메타 |
| `scripts/reil_c4a_launch.py` | :9 · :51–52 · :57–58 · :66 · :77–78 · :963–964 | §4-8 |
| 판정기 v4 · 외곽 v4 | 새 파일 | §4-7 · §4-8 |
| `.gitattributes` | 끝 | 후보 봉인 · 2b 근거 폴더를 바이트 그대로 두는 규칙 두 줄 |

- 옵션 v2 문서 §5-2 에 있던 경로 갱신 셋 (launcher :46 · 게이트 :31 · 외곽 :35) 은 할 일이 없어졌다. 순서 2a 가 같은 경로 문자열에 환경을 다시 만들었다 (원장 §208).
- 같은 표의 게이트 갱신은 **순서 3 으로 미룬다** (결과 보고서 정정 기록 §5). 그때도 지금 게이트를 고치지 않고 새 이름의 파일로 만든다. 지금 게이트는 위 표의 파일을 하나도 읽지 않으므로, 구현 뒤에도 그대로 쓸 수 있다.

## §6 시험

### 6-1. 새 시험 `tests/test_reil_c4a_opts2.py`

자료는 모두 가짜다. 실제 COBYQA 를 부르는 것은 T2 와 T7 의 일부뿐이고, 그때도 목적함수는 가짜 util 이다. K1 = `scipy.optimize.minimize` 의 실제 호출 상한 (매개변수마다). 표에 없는 종류의 호출은 모두 0 이다. 마지막 칸은 구현 전 코드에서 날 실패의 종류를 소스로 짚은 **예상**이다. 구속력 있는 목록은 M1 에서 시험 이름마다 커밋한다 (§7-1).

| 시험 | 매개변수 | 보는 것 | K1 | 구현 전 (RED) |
|---|---|---|---|---|
| `test_t01_sealed_starts_have_the_registered_counts` | 상자 2 | 배열 폴더의 MANIFEST 와 상자 (`h.region_bounds` = 봉인의 상자) 를 먼저 맞춘 뒤, r 0.1 에서 서로 다른 시작점 128 · 안 옮긴 행 88 · 두 seed 에 같이 있는 점 0. 대조로 r 1.0 에서 59 · 0 · 23 | 0 | AttributeError |
| `test_t02_the_first_fun_argument_equals_the_prediction` | 상자 2 × seed 2 | `h.run_phase_a` 로 봉인 시작점 64 씩. 가짜 util 이 첫 평가에서 오류를 내 한 번만 부른다. 행의 `x_first` = `x_base` = 시험의 참조 계산 | 64 | KeyError |
| `test_t02_branch_values_and_their_neighbours` | 상자 2 | 정규화 ±0.95 · ±0.9 에 해당하는 원 단위 값과 그 양옆 표현 가능 값 (좌표 4 × 4 × 3 = 48) + 정확 경계 8. 되돌린 뒤 어느 갈래로 갔는지도 기록 | 56 | KeyError |
| `test_t03_one_dimension_keeps_more_than_three_images` | — | 유리수 격자 201 점 → 상 183 (r 1.0 이면 3) · 양 끝 · 중앙 · 내부점 | 0 | AttributeError |
| `test_t04_three_and_four_dimensions` | 차원 2 | −0.37 · 0.23 그대로 · −0.99 와 −0.96 은 모두 −1 이 되고 두 행이 남음 | 0 | AttributeError |
| `test_t04_clip_replacement_projection_and_fixed_stay_apart` | — | `hb.profile_starts` · `hb.seal_starts` 의 자르기 · 대체 기록과 새 칸이 섞이지 않음 | 0 | AttributeError |
| `test_t05_row_integrity` | 9 | 정상 · 첫 호출 예외 · 무호출 = 통과 / 차원 · 비유한 · 관측만 · 예측과 관측 함께 · 이동 표지만 · 중앙 시작점에서 옵션만 바꿈 = 각각 거부 | 0 | 앞 셋 통과 · 뒤 여섯 AssertionError |
| `test_t05_judge_start_match` | 9 | 같은 아홉을 판정기 v4 로. `c4a.execute_a` 가 가짜 감시로 만든 실행 폴더를 바꾸고 END_RECORD 의 sha256 까지 다시 적어 준 뒤 본다 | 0 | FileNotFoundError |
| `test_t06_front_identity` | 7 | 새 옵션 + 새 봉인 · 옛 옵션 + 옛 봉인 = 통과 / 엇갈린 둘 · `models.py` 변조 · 구현 파일 이름 누락 · 세대 인자 빠뜨림 = 거부 | 0 | AttributeError |
| `test_t06_c5_identity_needs_explicit_options` | — | `options` 에 기본값이 없음 (서명을 먼저 본다) · 빠뜨려 부르면 `TypeError` | 0 | AssertionError |
| `test_t06_back_check` | 3 | `options_meta_a` — 일치 통과 · 옛 봉인 거부 · 구현 파일 이름 누락 거부 | 0 | AttributeError |
| `test_t06_prepare_a_passes_the_generation` | — | `prepare_a` 가 앞단 식별에 세대를 넘김 (앞 단계는 가짜 · 이름은 시험에 글자로 적어 견준다) | 0 | AssertionError |
| `test_t06_minimize_receives_the_recorded_options` | — | `minimize` 를 가로채 받은 옵션 = `options_received` = 새 세대 (0.1 을 글자로 적어 견준다) | 0 | AssertionError |
| `test_t06_judge_options_binding` | 7 | 정상 / 봉인 MANIFEST · HEADER · 행 하나 · STORE_A · END_RECORD · 세대 이름을 하나씩 바꿈 → 거부 | 0 | FileNotFoundError |
| `test_t07_first_call_error_keeps_x_first` | — | 평가 수 1 의 `solver_error` 행 | 1 | KeyError |
| `test_t07_no_call_is_recorded_as_unobserved` | — | 가짜 `minimize` 가 `fun` 전에 오류 → `x_first` null + 까닭 | 0 | KeyError |
| `test_t07_structural_partial_keeps_x_first` | — | 우리 코드 오류로 멈춘 부분 기록 | 1 | KeyError |
| `test_t07_a_partly_fixed_box` | — | 한 좌표의 폭 0 — 첫 인자 = 예측 · `start_fixed` | 1 | KeyError |
| `test_t07_unsupported_inputs_stop` | 6 | 모두 고정 · `scale` False · 반경 0 · 비유한 · 차원 · 뒤집힌 경계 → 구조 중지 | 0 | AttributeError |
| `test_t08_exact_bounds_and_round_trips_are_not_moves` | — | 경계점 16 = False · 되돌림 1 ULP 차이 = False · G 를 어긴 시작점을 고치지 않음 | 0 | AttributeError |
| `test_f1_the_candidate_seal_is_the_registered_one` | — | 후보 봉인 폴더의 파일 11 · 등록 sha256 둘 · 나머지 9 = `NS` | 0 | FileNotFoundError |
| `test_f2_pinned_constants_match_the_committed_files` | — | 실행기의 봉인 상수 = 등록 값 (먼저 본다) · launcher · 판정기의 상수도 같음 · launcher 의 `EXTRA_EXECUTED` = 지금의 `reil_c6_profile.py` | 0 | AssertionError |
| `test_f3_outer_v4_is_outer_v3_except_for_names` | — | 머리 글과 이름 상수를 뺀 AST 가 v3 와 같음 | 0 | FileNotFoundError |
| `test_f4_judge_v4_keeps_the_old_items` | — | E 단계 결과 = v3 · 옛 항목 14 그대로 + 둘 · 빈 폴더에서 둘 다 거짓 | 0 | FileNotFoundError |
| `test_f5_the_old_generation_is_kept` | — | `COBYQA_OPTIONS` 의 값 8 · `c5.OPTIONS` = 옛 세대 · `gen` 없는 `e3a.identity` = 지금과 같은 인자 | 0 | AttributeError |
| `test_f6_implementation_requests_are_not_execution_requests` | — | launcher 가 두 구현 요청서를 모두 거부 | 0 | AttributeError |
| `test_f7_store_and_end_record_carry_the_options` | — | 세 곳의 메타가 같음 (`STORE_A` 를 먼저 본다) · 끝에서 옵션이 바뀌면 유효성 false · v1 스키마 거부 | 0 | KeyError |

- 시험 이름 (매개변수마다) 은 모두 68 이다. 실제 COBYQA 호출의 합 상한: 4 × 64 + 2 × 56 + 3 = **371**.
- 시험이 쓰는 기대값은 시험 파일 안의 **따로 쓴 참조 계산**으로 만든다 (구현 함수로 기대값을 만들지 않는다). 매개변수 목록은 구현에 기대지 않는다 — 수집은 구현 전에도 된다.
- 옵션 봉인이 필요한 시험은 `NS` 의 바이트와 §4-2 의 등록 바이트로 임시 폴더에 만든 봉인을 쓴다. 저장소의 후보 봉인 폴더에 기대는 시험은 `test_f1` 하나다.
- T2 의 경계 점 기록 (원 단위 값 · 정규화 값 · 갈래 · 예측 · 관측) 은 `REIL_OPTS2_EVIDENCE` 를 준 실행에서만 근거 폴더에 쓴다.
- T3 의 183 을 좁은 float 구간에 강제하지 않고, 실제 다듬기 횟수를 늘리지 않는다 (옵션 v2 문서 §7).

### 6-2. 기존 시험의 수정

기존 단언을 지우거나 느슨하게 하지 않는다.

| 파일 | 자리 | 고치는 것 | 구현 전 |
|---|---|---|---|
| `tests/test_reil_c4_0b2.py` | `test_b0_1` :201–236 | 행 전체를 견주는 기대값에 §4-4 의 칸 일곱을 더함 | AssertionError |
| `tests/test_reil_c4a.py` | `_done` :75 | 완료 행에 일곱 칸과 `options_received` | 통과 (옛 코드는 보지 않음) |
| | `_prep` :184 | `options_meta` · `options_now` | 통과 |
| | :909 · :918 · :926 | `options=` 를 넘김 | TypeError (그 두 시험) |
| `tests/test_reil_c5_pilot.py` | :342 | `options=dict(pl.OPTIONS)` 를 적어 넘김 | 통과 |
| `tests/test_reil_c6_profile.py` | :108 · :151 | 가짜 `emit` · `cobyqa_options` 가 세대 인자를 받음 | 통과 |

### 6-3. 실행 목록과 호출 상한

- **실행 목록 16 파일** = 2026-12-08 GREEN 의 13 (`test_c4a_callcount.py` · `test_reil_c4a.py` · `test_reil_c4_0a.py` · `_0a_fix` · `_0b1` · `_0b1_fix` · `_0b1_fix2` · `_0b2` · `_0b2_fix` · `test_reil_c4e.py` · `test_reil_c4e_fix.py` · `test_reil_c4e1_launch.py` · `test_reil_c4e1_runner.py`) + `test_reil_c4a_opts2.py` · `test_reil_c5_pilot.py` · `test_reil_c6_profile.py`. RED 는 이 가운데 여섯 (`test_c4a_callcount.py` 와 새 · 고친 시험 다섯) 을 같은 순서로 돌린다.
- 호출 계수기 `tests/c4a_callcount.py` (`d8916091…`) 는 고치지 않고 쓴다. 허용표는 2026-12-08 의 78 행 (`evidence/reil_c4a_impl_20261208/b0/ALLOW_A_TABLE.json` `dd58887f…`) 의 상한과 프로그램을 그대로 두고, 위 표의 K1 과 아래 C5 시험의 행을 더해 새 파일로 만든다. 상한은 실행을 본 뒤 올리지 않는다.
- **`test_reil_c5_pilot.py` 의 상한** (처음 계수기에 들어간다 · 시험마다 · 매개변수마다):

  | 시험 (앞머리) | minimize | 새 프로세스 · git | 종료 신호 | fork |
  |---|---|---|---|---|
  | `test_02_` 의 여섯 (`util_error` · `an_error_inside_scipy` · `structural_errors` · `an_error_in_our_own_wrapper` · `a_reeval_error` · `unknown_option_warning`) 과 `test_03_nonfinite` | 1 | 0 | 0 | 0 |
  | `test_04_all_runs_complete` · `test_04_a_stop_before_start` · `test_04_the_measurement_boundary` | 4 · 3 · 6 | 0 | 4 | 2 |
  | `test_05_global_stops` | 4 | 1 (python `-c` 한 줄 — 코드 sha256 고정) | 5 | 2 |
  | `test_07_git_state` | 0 | 2 (git) | 0 | 0 |
  | `test_08_runs_and_reeval` | 2 | 0 | 0 | 0 |
  | 그 밖 | 0 | 0 | 0 | 0 |

- **보존된 util 사본:** 위 목록에는 `reviews/prereview_pybamm_reil_20261003/external/util_LFP.py.txt` (32,909 B · `bdf78273…`) 를 합성 곡선으로 부르는 시험이 있다 (`_0a` · `_0a_fix` · `_0b1` · `_0b1_fix` · `_0b2` · `test_reil_c5_pilot.py`). REIL 원자료와 `util_LFP.py` 원본은 읽지 않는다. 앞 다섯 파일은 2026-12-08 구현 때와 같고, `test_reil_c5_pilot.py` 의 적재 시험 하나가 더해진다. 이번에 다시 묻는다 (`AD2`).
- 실제 COBYQA 를 부르는 기존 시험 (`_0b1` · `_0b1_fix` · `_0b1_fix2` · `_0b2` 의 일부) 은 `h.DRY_OPTIONS` 를 쓰므로 0.1 에서 다른 길로 푼다. 통과할 것으로 보지만 확인한 적은 없다. 떨어지면 기대값을 맞추지 않고 알린다.

## §7 절차

### 7-1. 순서

시작 조건: 두 창이 이 요청서를 수용하고, 1저자가 승인하고, 그 승인을 원장에 적은 뒤.

| 단계 | 하는 일 | 무엇의 확인인가 | 시간 상한 |
|---|---|---|---|
| M0 준비 | 단계 실행기와 근거 폴더를 만들어 커밋하고, matplotlib 글꼴 캐시를 새 폴더에 한 번 만든다 (**기록 실행 1**) | 준비 | 120 s |
| M1 시험 고정 | 새 시험 · 고친 시험 · 허용표 · RED 기대 목록 (시험 이름마다) 을 커밋한다. **여기서 그 바이트를 고정한다** | — | — |
| M2 수집 | 16 파일을 수집해 시험 이름마다의 허용표를 만든다 (**2**) | 시험 준비 | 120 s |
| M3 RED | 구현 전 코드에서 여섯 파일을 돌려 기대 목록과 견준다 (**3**) | 시험이 빠진 기능을 잡는지 | 600 s |
| M4 구현 | §5 의 표대로 고치고 커밋한다. 시험 파일은 고치지 않는다 | — | — |
| M5 `emit-v2` | 후보 봉인을 만들고 (**4**) 등록 값과 견준 뒤 `W1_DIFF.json` 과 함께 커밋한다 | 새 옵션의 봉인 | 180 s |
| M6 `check-v2` | 다시 만들어 그 폴더와 바이트로 견준다 (**5**) | 새 옵션의 봉인 | 180 s |
| M7 `check NS` | 고친 스크립트의 옛 세대 경로가 옛 봉인과 같은 바이트를 내는지 본다 (**6**) | 고친 코드가 옛 세대를 보존하는지 — §208 의 `check` 인정과 무관 | 180 s |
| M8 GREEN | 깨끗한 커밋에서 16 파일을 한 번 돌린다 (**7**) | 고친 코드의 시험 | 1,800 s |
| M9 마무리 | 끝 게이트 1 회 → 결과 보고서 · 원장 · 두 창 결과 검토 준비 | 환경이 그대로인지 | — |

### 7-2. 모든 실행에 공통

- **실행 직전 확인.** 2026-12-01 정정 기록은 이 확인을 C4-A 의 실행에만 적었다. 여기서는 **2b 의 모든 실행** (위의 기록 실행 일곱과 §7-3 의 개발 실행) 으로 넓힌다. 저장소 뿌리에서 고치지 않은 게이트를 한 번 부르고, rc 0 일 때만 명령을 띄운다:
  `/usr/bin/python3.11 -I -B bms-balancing/scripts/reil_c4a_env_gate.py --out <새 파일>`
- **두 가지를 나눠 적는다.** 게이트는 **옛 기준** (고치지 않은 게이트와 `NS`) 의 환경 확인이다. 고친 옵션 코드가 맞다는 근거는 M5 – M8 이고, 게이트 통과를 그 근거로 쓰지 않는다.
- **원문을 두는 곳:** `evidence/reil_opts2_impl_20261223/` — 게이트의 보고서 원문 · 종료 상태는 `gates/`, 단계의 기록은 단계 이름의 폴더.
- 단계 실행기 하나가 게이트와 명령을 차례로 부른다. 명령 · 환경 · 상한은 파일 안에 고정하고, 같은 이름의 기록이 이미 있으면 거부한다. M0 에서 먼저 가짜 게이트 (rc 0 · 1 · 3) 로 '0 이 아니면 띄우지 않는다' 를 시스템 파이썬으로 확인한다.
- 환경: `HOME` `/root` · `PATH` `/usr/bin:/bin` · `LANG` `C.UTF-8` · `PYTHONDONTWRITEBYTECODE` `1` · pytest 단계만 `PYTHONPATH` = `R/pytest_t` · `TMPDIR` 과 `MPLCONFIGDIR` = `SP₀` 와 `R` **밖의 새 폴더** (경로를 기록). 네트워크는 쓰지 않는다. `site-packages` 와 `pytest_t` 안에는 쓰지 않는다.
- 기록 위치를 받는 시험이 있어 환경 변수를 더 준다: M8 에 `REIL_C4_FIX_EVIDENCE` (근거 폴더의 `fix_outcome/`) 와 `REIL_C4_FIX_STEP` (`opts2_green`) — 없으면 `test_reil_c4_0a_fix.py` 의 기록용 시험이 실패한다 — 와 `REIL_OPTS2_EVIDENCE` (`t2_points/`). 개발 실행에서는 `dev/` 아래의 그 번호 폴더를 준다.
- 실행마다 적는 것: 명령 · 시작과 끝 시각 · rc · HEAD · 작업트리 상태 · 표준 출력과 오류의 크기와 sha256 · 끝난 뒤 남은 자손 프로세스 · 인덱스에 올라간 파일의 목록.
- **확인 도구** ([A]`CI-N1`): 위 값은 목록이 비었는지 · 크기와 sha256 이 맞는지를 칸으로 직접 본다. 결과 보고서의 숫자는 기록에서 읽어 넣고, 기록에 없는 값을 손으로 적지 않는다.

### 7-3. 개발 실행 (`AD4`)

- 시험과 구현을 쓰는 동안 같은 환경에서 돌려 보는 실행이다. **판정에 쓰지 않는다.** 판정은 기록 실행 한 번씩만으로 한다.
- 상한: 합쳐서 20 번 · 실행 시간의 합 60 분. 실행마다 게이트를 먼저 부르고, 결과를 `dev/` 아래에 번호대로 모두 남긴다 (실패한 것 포함). `emit-v2` 를 해 볼 때는 저장소 밖에 쓴다.
- 때는 둘이다. M0 과 M1 사이에는 옛 코드에서 시험을 돌려 보고, M4 동안에는 구현을 돌려 본다. M1 뒤에는 시험 · 허용표 · 기대 목록을 고치지 않는다. 고쳐야 하면 멈추고 알린다.

### 7-4. 멈춤

- 기록 실행은 일곱이고 단계마다 **한 번**이다. 재시도하지 않는다.
- 아래 가운데 하나라도 나오면 그 자리에서 멈추고 1저자에게 알린다: 게이트 rc 가 0 이 아님 · 기대와 다른 시험 결과 · 등록 값과 다른 봉인 바이트 · 설명 안 된 차이 · 호출 상한이나 시간 상한을 넘음 · §5 에 적은 범위 밖을 고쳐야 함 · 허용 오차가 필요해 보임.
- 게이트가 환경의 차이를 알리면 §208 의 규칙이 앞선다 (결속과 `check` 인정이 함께 무효 · 다시 설치하거나 고치지 않음 · 새 승인).

## §8 통과 조건

1. 기록 실행 일곱마다 직전 게이트 rc 0 의 원문이 있고, 끝 게이트도 rc 0 이다.
2. RED 의 결과가 기대 목록과 시험 이름마다 같다 (실패의 종류까지).
3. 후보 봉인의 sha256 이 등록 값과 같고, 나머지 아홉 파일이 `NS` 와 같다. 차이표에 설명 안 된 차이가 0 이다.
4. `check-v2` 와 옛 세대 `check NS` 가 모두 `check OK` · rc 0 이다.
5. GREEN 에서 실패와 오류가 0 이고, 건너뜀은 허용된 하나 (`test_reil_c4e1_runner.py` 모듈) 뿐이고, 호출 상한을 넘은 것이 0 이다.
6. T2 의 368 점에서 `x_first` = `x_base` 가 모두 정확히 같다.
7. §4-9 의 파일과 §5 에 적은 범위 밖의 파일의 바이트가 그대로다. 시험 파일의 바이트가 RED 때와 같다.

## §9 밝힐 것

1. **E1 launcher 는 이 뒤로 이 브랜치의 끝 코드에서 돌지 않는다.** `scripts/reil_c4e1_launch.py:93–94` 가 고치기 전 프로필 스크립트의 sha256 을 고정해 두었기 때문이다. E1 은 끝났고 (원장 §122), 재현은 그 커밋에서 한다. 봉인 · 재구축 실행기 (`reil_c4_env_reseal_run.py` · `reil_c4_env_rebuild_run.py`) 도 옛 스크립트의 sha256 을 고정해 같은 처지다. 환경이 무효가 되면 재구축 실행기도 새로 승인받아 고쳐야 한다.
2. **건조 실행 (`h.dryrun` · `hb.dryrun_b`) 은 C4-B 구현 요청까지 쓰지 못한다.** 배열 기록 `ARRAYS.json` 이 적은 옛 봉인 (`reil_c6_rebuild_20261013` · `4f120948…`) 은 옵션이 달라 거부되고, 새 봉인은 그 기록과 달라 거부된다. 가짜 식별을 쓰는 시험은 영향이 없다.
3. **시간이나 비용 때문에 끊긴 실행의 시작점은 남지 않는다.** 그때는 작업자를 끝내고, 감시 모듈은 작업자가 돌려주지 않은 행을 받지 않는다. 그 행은 관측 의무 밖으로 두고, 그 unit 은 미완이라 인계되지 않는다 (`AD5`).
4. 경계에 옮겨 놓은 점의 원 단위 값이 경계보다 1 ULP 안쪽일 수 있다 (§3-2 의 16 가운데 4 — 예: 0.6 → 0.6000000000000001). COBYQA 의 되돌림 계산이 그렇다. `x_base` 는 이 값까지 맞춘다.
5. 판정기 v4 는 v1 의 기록에 쓰지 않는다. v1 기록에는 새 칸이 없어 거짓이 된다. v1 의 판정과 인계는 그대로다.
6. 이 요청은 0.1 이 더 나은 값인지 시험하지 않는다. 그 결정은 §182 에서 끝났고, 여기서는 정한 값이 그대로 전달되고 기록되는지만 본다.
7. Phase B 행의 시작점을 판정기 쪽에서 다시 계산하는 일은 C4-B 구현 요청에서 정한다. 이번에는 행의 칸과 예측 함수만 공통으로 쓴다.
8. W2 의 옛 세대 보존을 이렇게 읽었다: 옛 상수 · 옛 봉인 · C5 와 C4-E 의 경로는 그대로 두고, C4-A 실행기와 launcher 는 새 세대만 가리킨다. 두 세대를 고르는 스위치를 두면 잘못 고를 자리가 생긴다.
9. 옵션 v2 문서 T5 는 정상 기록까지 한 줄에 적고 "각각 거부" 로 끝난다. 이렇게 읽었다: 바르게 적힌 세 경우 (정상 · 첫 호출 예외 · 무호출) 는 통과하고 나머지 여섯을 거부한다. 무호출은 '미관측' 으로 적히고 일치로 세지 않는다.
10. 따로 변이 검사 (코드를 일부러 망가뜨려 시험이 잡는지 보는 것) 를 하지 않는다. T5 · T6 의 변조 시험이 그 몫을 한다. 부족하면 두 창이 자리를 짚어 달라 (§13 의 5).
11. **재구축한 환경은 지금 컨테이너 안에만 있다.** 2b 를 끝내기 전에 컨테이너가 바뀌면 환경이 사라지고, 게이트가 그것을 알린다. 그때는 §208 대로 결속이 무효가 되고 새 C4-ENV 승인이 필요하다.

## §10 하지 않는 것

자료 복원 · REIL 원자료 · `util_LFP.py` 원본 읽기 · 설치 · 재구축 · 환경의 수리 · 정리 · 환경 게이트의 수정 · C4-ENV 최종 봉인 · 소스 목록 봉인 · Phase A v2 실행 · C4-A v1 의 재판정 · C4-B · C5 재실행 · 네트워크 조회 · COMSOL (1저자가 다시 쓸 수 있다고 알릴 때까지 보류).

## §11 닫힘 대조표

| 닫을 것 | 닫힘 조건 | 이 요청서의 자리 |
|---|---|---|
| [C]`CO-IF1` | 정정 문안 · 충돌 · 임계값 · 고정 변수 분기 · 차원별 기대 | §4-3 · §6-1 T3 · T4 · T7 · T8 |
| [C]`CO-IF2` · [A]`CO-IF2` | 진입 즉시 복사 · 무호출 · 독립 재계산 · 정규화 공간 · 허용 오차 · 이중 확인 | §4-3 – §4-5 · §4-7 · T5 · T7 · T8 |
| [C]`CO-IF3` · [A]`CO-IF1` | 결속표 · 두 대조 · 옵션 직접 대조 · 두 단 차이표 · 시험 순서 | §4-1 · §4-2 · §4-6 · §5 · T6 · §7 |
| [C]`CI-N3` (결과 정정 기록 §5) | 직전 확인을 2b 로 넓힘 · 옛 기준 확인과 고친 코드 시험의 구분 · 원문 폴더 · 게이트 갱신은 뒤로 | §7-2 · §5 의 둘째 항목 |
| [A]`CI-N1` | 확인 도구가 칸을 직접 봄 · 손으로 적은 값 0 | §7-2 |
| [A]`CO-IF3` | 폴백 없음 · v1 `STORE_A` 거부 · v2 폴더 분리 | 일부만 (§4-5 의 `load_store_a`) — 나머지는 Phase A v2 실행 요청과 C4-B 구현 요청 |

## §12 1저자가 정할 것

| # | 정할 것 | 권고와 까닭 | 다른 길 |
|---|---|---|---|
| `AD1` | 후보 봉인 폴더를 언제 저장소에 만드나 | **2b 에서 만든다.** 바이트를 미리 등록해 두었고, 시험을 통과한 코드의 상수를 순서 3 에서 다시 고치지 않아도 된다 | 2b 에서는 저장소 밖에만 만들고 순서 3 에서 폴더를 만든다 |
| `AD2` | 보존된 util 사본을 합성 곡선으로 부르는 기존 시험 | **돌린다.** 합성 곡선만 쓰고 (원자료 0), 빼면 고친 공통 함수의 회귀를 덜 본다 | 그 시험을 빼고 돌린다 |
| `AD3` | 정확히 경계에 놓인 시작점의 '옮김' 표시 | **'안 옮김' 으로 적는다** (§4-3). 옵션 v2 문서의 T8 과 맞고 새 허용 오차가 필요 없다 | 정규화 값의 글자 그대로 비교 — 경계점 16 가운데 넷이 '옮김' 이 된다 |
| `AD4` | 개발 실행 | **허용한다** (§7-3 의 상한 · 모두 기록 · 판정에는 쓰지 않음). 기록 실행이 사소한 실수로 멈춰 승인을 다시 받는 일을 줄인다 | 기록 실행 한 번씩만 |
| `AD5` | 끊긴 실행의 시작점 | **남기지 않는다.** 감시 모듈을 고치지 않는다. 그 unit 은 어차피 인계되지 않는다 | 감시 모듈을 고쳐 남긴다 (시험 범위가 커진다) |

## §13 두 창에 묻는 것

1. §4-3 의 식이 COBYQA 원문 (:45–67 등) 과 연산 순서까지 같은가. 넘파이 원소별 연산과 파이썬 `float` 이 갈릴 자리가 있는가.
2. `AD3` 의 규칙이 옮김을 놓치거나 잘못 적는 경우가 있는가.
3. §5 의 표에 빠진 자리가 있는가 — 새 경로가 옛 옵션 · 옛 봉인을 쓰거나, 옛 경로 (C5 · C4-E) 가 새 옵션을 쓰게 되는 곳.
4. 판정기 v4 의 두 항목이 `x_base` · `x_first` 를 함께 바꾼 변조와, 중앙 시작점에서 옵션만 바꾼 경우를 잡는가. 잡지 못하는 변조는 무엇인가.
5. §6 의 시험 가운데 구현이 틀려도 통과하는 것이 있는가. RED 의 기대가 틀린 것이 있는가.
6. §7 의 절차가 재결속 (§208) 의 규칙을 지키는가. 개발 실행을 허용해도 판정이 흐려지지 않는가.
7. 후보 봉인의 사전 등록과 차이표가 W1 (나) 를 충족하는가.
