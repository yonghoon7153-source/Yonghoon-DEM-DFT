# REIL-COBYQA-OPTS-IMPL-v1 독립 정적 교차 검증 기록 (`AGY` · 최상 XHigh)

## 1. 대상 커밋 · 오프라인 번들 머클 검증 (확인 1–4 + 로컬 git 교차 대조)

- 오프라인 번들: `REIL-COBYQA-OPTS-IMPL-v1_offline_a0d16b0.zip` (`1,150,216 B`, SHA-256 `59e3b1e78c033f8506e16097583f396416e659a0d2c23ef8c75f517724185ae1`)
- 대상 커밋 SHA-1: `a0d16b08be7ab4fd58fe814950800435ee3b092f` (루트 트리 `6980fff53e391e7b1a184beed897b97d1a0a1ee8`)
- 줄 번호 기준 커밋: `272b4f7eb2fbdffcf3f265b229af4d629b835c37` (대상 커밋과의 diff 10파일 중 스크립트·시험 변경 0건)
- 확인 1 (커밋 객체 SHA-1): **PASS**
- 확인 2 (트리 17개 SHA-1): **PASS** (`bad: 0`)
- 확인 3 (96개 파일 blob SHA-1 및 SHA-256): **PASS** (`blob_bad: 0`, `sha256_bad: 0`)
- 확인 4 (루트 트리 → 96개 파일 머클 체인): **PASS** (`bad: 0`)
- 로컬 git 읽기 전용 교차 대조: 루트 트리 `6980fff53e391e7b1a184beed897b97d1a0a1ee8` 완전 일치

## 2. SciPy 1.17.1 COBYQA 평문 소스 대조 (설치 · import · 실행 0)

기설치 SciPy `1.17.1` (`git_revision = 527eb7fd7953a1de068f94bf8b322f249b9405ae`) 8파일을 평문 읽기 전용으로 대조해 LF 정규화 SHA-256이 요청서 §2 등록 값과 8/8 일치함을 확인:

| SciPy 상대 경로 | LF 크기(B) | LF SHA-256 | 요청서 §2 일치 | 핵심 확인 위치 |
|---|---:|---|---|---|
| `scipy/_lib/cobyqa/main.py` | 57,527 | `c33d0cda2a857f379369952afe3d53905ffd57f489d6def703ed1f747d1e4ace` | YES | `:495–514`, `:975–1007` (`RHOBEG >= RHOEND`, `pb.n == 0` 분기) |
| `scipy/_lib/cobyqa/problem.py` | 40,203 | `4a23e09a2153c625b9c89fc555fdfb67d1901a8e86c7f7c9dd15ccce1b2b9f8d` | YES | `:689–710`, `:728–760`, `:1144–1150` (고정 변수 판정·제거, clip, 선형 스케일링/역변환) |
| `scipy/_lib/cobyqa/framework.py` | 38,900 | `94878a0a40cbc476cc9924e231cc9ab2f55eefb8d5be1fd84ce617d079cae109` | YES | 초기 보간 모형 구축 호출 순서 |
| `scipy/_lib/cobyqa/settings.py` | 3,826 | `a207e24a1c6e3c7b0c7d6d7a3864b007dfa620f462b9665219704e08ed870efc` | YES | 옵션 키 및 기본값 정의 |
| `scipy/_lib/cobyqa/models.py` | 50,694 | `2c63e4d2d7a8541b1edb96e421e3e494580e507a3add59db28b5e1e20c598520` | YES | `:35–43` (`max_radius`), `:46–68` (`shift_one` 4개 순차 `if` 분기) |
| `scipy/_lib/cobyqa/utils/math.py` | 1,611 | `6de4fe4e26f8d5325665e7239ca8527eee1fa0e2cb6879568f909cc9185d4a5e` | YES | `:28–33` (`get_arrays_tol`) |
| `scipy/optimize/_cobyqa_py.py` | 2,971 | `ff37a382cdd72a489e1a23254559f5c75d9cc96a2e95a3cfd92a6fc40e332b79` | YES | `:61–70` (`radius_init`, `radius_final`, `scale` 전달) |
| `scipy/optimize/_minimize.py` | 53,050 | `5afd3ecbeaba6606c27f5f9f298782c0dae80dd0e3e01d98d4249922ede6b7ea` | YES | `:588–793` (`COBYQA`는 `remove_vars` 미적용) |

## 3. 독립 산술 재계산 (표준 라이브러리 전용 · `design_calc.py` 미실행)

### 3-1. Phase A 봉인 배열 (`reil_c4_arrays_20261013/*.npy` 4파일)

| 상자 | 반경 `r` | 고유 `x_base` (/128) | 안 옮긴 행 (/128) | seed 0∩1 겹침 | 옮긴 좌표 (/512) | 정규화 이동 거리 범위 | 안 옮긴 좌표 원단위 왕복 오탐 (최대) |
|---|---:|---:|---:|---:|---:|---|---|
| `A0` | `1.0` | 59 | 0 | 23 | 512 | `2.807e-4` – `0.4997` | 0 (`0.0`) |
| `A0` | `0.2` | 128 | 52 | 0 | 105 | `4.569e-4` – `0.09851` | 9 (`1.388e-17`) |
| `A0` | `0.1` | 128 | 88 | 0 | 49 | `1.103e-3` – `0.04989` | 16 (`1.388e-17`) |
| `A1_A2` | `1.0` | 59 | 0 | 23 | 512 | `2.807e-4` – `0.4997` | 0 (`0.0`) |
| `A1_A2` | `0.2` | 128 | 52 | 0 | 105 | `4.569e-4` – `0.09851` | 2 (`5.551e-17`) |
| `A1_A2` | `0.1` | 128 | 88 | 0 | 49 | `1.103e-3` – `0.04989` | 5 (`5.551e-17`) |

- 합계 (`r = 0.1`): 안 옮긴 좌표 `463 + 463 = 926`개 중 원단위 왕복 오탐 `16 + 5 = 21`개 (최대 `5.551115123125783e-17`).
- 1D 유리 격자 201점: `r = 1/10` → 고유 `x_base` **183개** (`r = 1` → **3개**).

### 3-2. 정확 경계 16점 및 `AD3` 경계 특성

- 정확 경계 16점 중 스케일링 반올림으로 `z0 ≠ ±1.0`인 4점:
  1. `A0` 좌표 0 하한 `0.6`: `z0 = -1.0000000000000002` → `zb = -1.0` → `x_base = 0.6000000000000001` (`AD3` `moved=False`)
  2. `A0` 좌표 0 상한 `1.1`: `z0 = 0.9999999999999998` → `zb = 1.0` → `x_base = 1.1` (`AD3` `moved=False`)
  3. `A1_A2` 좌표 0 하한 `0.3`: `z0 = -1.0000000000000002` → `zb = -1.0` → `x_base = 0.30000000000000004` (`AD3` `moved=False`)
  4. `A1_A2` 좌표 1 하한 `0.3`: `z0 = -1.0000000000000002` → `zb = -1.0` → `x_base = 0.30000000000000004` (`AD3` `moved=False`)
- `x_base ≠ val`인 4점: 위 1, 3, 4번 + `A0` 좌표 2 하한 `0.005` (`z0 = -1.0`, `x_base = 0.0050000000000000044`).
- `AD3` 비표준 경계 2건(표현 한계, Phase A 배열 미발생):
  - `A0 m_P = nextafter(0.6, 1.1) = 0.6000000000000001`: `on_bound=False`, `z0=-0.9999999999999998 → zb=-1.0`, `start_moved=True`이나 되돌림 `x_base == x0`.
  - `[0, 1]`의 `5e-324` 또는 `[0.005, 0.5]`의 `0.005000000000000001`: 정규화 시 `z0 == -1.0 == zb`로 양자화되어 `start_moved=False`이나 `x_base`는 1 ULP 차이.

### 3-3. 후보 봉인 사전 등록 바이트 독립 재구성 (W1 (나))

- 입력: `reil_c6_rebuild_20261222/` (`NS`, `MANIFEST.json` `44e7900e…`) + SciPy 1.17.1 `models.py` (`50,694 B`, `2c63e4d2…`)
- 재구성 결과:
  - `expected_v2_COBYQA_OPTIONS.json`: `2,924 B`, SHA-256 `c678341e71db1818379304dbc0fde9e517643f9e4dddf97ebd48f3188478acff` — 등록 파일과 **바이트 일치**
  - `expected_v2_MANIFEST.json`: `954 B`, SHA-256 `dc4a6d04b23ea839d8a11080299811cdc0920ceacd67f72b1155c5128138d473` — 등록 파일과 **바이트 일치**
- `NS`와의 차이: 정확히 3건 (`initial_tr_radius` `"1.0" → "0.1"`, `impl_files`에 `models.py` 추가, `MANIFEST.json` 2항목 갱신). 나머지 9파일 바이트 동일.

## 4. 주요 조건 지적 (`CJ-IF1`–`CJ-IF4`) 정적 코드 트레이스

### 4-1. `CJ-IF1`: `test_reil_c5_pilot.py:46` vs `tests/c4a_callcount.py:964–975, 1538–1542`
1. `tests/test_reil_c5_pilot.py:277–284` (`test_05_global_stops_end_only_owned_workers[worker_exit]`)는 `fake.mod.MODE.update(kind="exit")`를 설정하고 fork 작업자 안에서 `scipy.optimize.minimize` (`K1` 예약)를 실행한다.
2. `tests/test_reil_c5_pilot.py:45–46`이 `os._exit(7)`을 호출해 fork 자식이 끝 기록(`finish`) 없이 종료코드 `+7`로 종료한다.
3. `tests/c4a_callcount.py:964–965` (`reconcile_bucket`): `if not fi and not (_int(code) and code < 0):` → `+7`은 `< 0`이 아니므로 실패 기록 추가.
4. `tests/c4a_callcount.py:974–975`: `if not (pid in k5 and not finishes.get(pid) and _int(code) and code < 0):` → 미종료 `K1` 예약도 거부.
5. `tests/c4a_callcount.py:1538–1540` (`pytest_runtest_makereport`): `_fail_report(rep, reasons)` + `_stop(item.session, ...)` → M3 RED 및 M8 GREEN 전체 세션 중단.

### 4-2. `CJ-IF2`: `test_reil_c4a.py:1456–1474` 및 `test_reil_c4_0b2.py:201–231`
1. `tests/test_reil_c4a.py:1465–1466`: `_done(t, kw["t0"])`가 채운 `rows[5]`에 `termination="solver_error", n_eval=0, witness="invalid:SOLVER_ERROR", value=None, x=None`만 덮어쓴다(`x_first` 잔존, `x_first_note=None`).
2. `tests/test_reil_c4a.py:1472–1473`: `integ = c4a.row_integrity_a(store, tasks); assert integ["ok"] is True` → §4-5 `start_unobserved` 규칙에 걸려 M8 GREEN 확정 실패.
3. `tests/test_reil_c4_0b2.py:201–231` (`test_b0_1`): `X0 = [0.9, 0.8, 0.3, 0.1]`(A0 상자)의 4번째 좌표 `d_N = 0.1`은 `f=0.5, s=0.5 → z0 = -0.8 → zb = -0.8 → (-0.8)*0.5 + 0.5 = 0.09999999999999998` (`x0`와 `-2.7755575615628914e-17` 차이). `_fake_minimize`가 `X0`를 그대로 넘기므로 `x_first[3] = 0.1 ≠ x_base[3] = 0.09999999999999998`.

### 4-3. `CJ-IF3`: 판정기 v4 (`REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt:92–97` 및 §4-7)
- `:92–97`의 `FRAME_RELPATHS`·`FRAME_COPIES`가 `v3_20261208` 초안 3파일을 가리킴 (§4-7 갱신 누락).
- §4-7 `phase_a.start_match` 보완 필요 항목: `n_eval == 0` `solver_error` 분기, `structural_partial` (`n_eval >= 1`) 행 검증, `SOBOL_PHASE_A.json` 및 `.npy` 바이트의 봉인 `MANIFEST.json` 해시 대조.
- §4-7 `phase_a.options_binding` 보완 필요 항목: `COBYQA_OPTIONS.json` 바이트의 봉인 `MANIFEST.json` 해시 및 등록 값 대조, 8개 옵션 전항목 값 + `documented`/`all_documented`/`accepted` + 5개 구현 파일명 집합 확인, `STORE_A`/`END_RECORD` v2 스키마 및 `HEADER`/`STORE_A`/`END_RECORD` 옵션 딕셔너리 전체 일치 확인.

### 4-4. `CJ-IF4`: 실행기 `_finish_a` · `_run_local` · `row_integrity_a`
- `scripts/reil_c4a_run.py:1828–1845` (`_finish_a`): `prep["rehash"]()`는 `try/except Exception`으로 보호되나, §5에서 `_finish_a`가 빠져 있어 `options_now()` 예외 시 `finally:`가 `STORE_A.json` / `END_RECORD.json` 작성 전에 중단될 수 있음.
- `scripts/reil_c4_h.py:818–868` (`_run_local`): `opts = dict(ctx["options"])` (`:832`)를 `predict_start` 이전으로 올리고, `predict_start` 예외를 `mon.Structural(..., partial=_partial(acc, info))`로 감싸며, 첫 평가 캡처 전용 플래그 및 `n_eval == 0` partial의 `x_first=None`+`x_first_note` 처리를 보장해야 함.
- `scripts/reil_c4a_run.py:1357–1427` (`row_integrity_a`): `bool`-is-`int` 차단, `n_eval >= 1` 시 `x_first_note is None` 강제, 비정상 `structural_partial` 거부, `test_t05_row_integrity` RED 4–5번 변조 대상을 `x_first`/`x_base`로 명시.
