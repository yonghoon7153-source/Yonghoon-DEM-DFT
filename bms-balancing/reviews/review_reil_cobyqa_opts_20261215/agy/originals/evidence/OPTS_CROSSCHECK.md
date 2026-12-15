# REIL-COBYQA-OPTS-v1 정적 대조 · 수치 검증 기록 (`OPTS_CROSSCHECK.md`)

- 대상 커밋: `cebca656cdbd1d32a9fef6ae3638f6211028de4c` (`claude/14-gate-code-review-9qkx05`)
- 대상 문서: `bms-balancing/docs/REIL_COBYQA_OPTIONS_AMENDMENT_REQUEST_v1_20261215.md` (`14386` B, sha256 `59bf657e54de450d8f687e2885f1bab83180cd26810ca76e8757c2f3755382c3`)
- 방법: 저장소 스크립트 · 시험 · SciPy 실행/import 0. 커밋 객체(`git archive`)의 읽기 전용 스냅샷과 로컬 SciPy `cobyqa/*.py` 텍스트(5/5 봉인 SciPy 1.17.1과 바이트 동일)만 순수 stdlib Python(`fractions.Fraction`, `math`, `json`, `re`)으로 대조.

## 1. 커밋 · 코드 무변화 · 봉인 SciPy 일치 (원자료 대조)

- `git diff e17047d25d3ea77b15cce80c16c2f4da5e304815 cebca656cdbd1d32a9fef6ae3638f6211028de4c -- bms-balancing/scripts bms-balancing/tests`: **빈 출력** (코드/시험 변경 0).
- `REIL-COBYQA-START-v1` 이후 커밋 3 건: `04370ca4bf7d9888030589d066fe76b507738a40` (`.gitattributes`), `debec75d2308cb4cfcc30a44a301a52a86bea595` (원장 §176 · `repro_cs.py` · `repro_cs.txt`), `cebca656cdbd1d32a9fef6ae3638f6211028de4c` (요청서 v1 · 원장 §177).
- 트리 SHA 일치: `evidence/reil_c4b_runn1_20261208` = `be3f0a3aac51cf4b2c2548a4a26a600d23650c74`, `evidence/reil_c4a_20261208` = `a0e845ce621397e4a1073fa90a7c117325673942`, `reil_c6_rebuild_20261124` = `26ddf79ad449eb0906cb38fd42e157d812d578df`.
- 로컬 읽기 전용 `scipy/_lib/cobyqa/{framework,main,models,problem,settings}.py` 5/5 파일 SHA-256이 봉인 SciPy 1.17.1 (`COBYQA_OPTIONS.json` 4 파일 + `COBYQA_INIT_NOTE.md` `models.py` `2c63e4d2...`)과 완전 일치.
- 요청서 내 비밀 토큰/이메일 패턴 스캔: **0 건**.

## 2. §5 옵션 · 봉인 결속 사슬 정적 전수 스캔 (Q4 · `CO-IF1`)

요청서 §5 L77–79가 열거한 지점 외에 실제 코드에서 구 봉인(`reil_c6_rebuild_20261124` · `44e7900e...` · `r = 1.0` · 구 `SP` UUID)을 하드코딩하는 지점을 전수 확인했다.

| 파일 | 줄 | 하드코딩/결속 항목 | W2 ("v2 추가 · 옛 상수 불변") · W1 영향 |
|---|---:|---|---|
| `scripts/reil_c6_profile.py` | :32–33, :156, :167, :171, :228–250 | `COBYQA_OPTIONS` (`1.0`) · 4 구현 파일 (`models.py` 누락) · `emit`/`check` 버전 인자 없음 | v1/v2 선택 인자 추가 및 `models.py` sha 포함 필요; 파일 수정 시 `launcher_a` `EXTRA_EXECUTED` 갱신 필수 |
| `scripts/reil_c5_pilot.py` | :54, :658, :690 | `OPTIONS = dict(prof.COBYQA_OPTIONS)`, `env_identity(..., options=OPTIONS)` | 기본값이 `1.0`이라 `e3a.identity` 경유 시 v2 봉인을 거부함 |
| `scripts/reil_c4_e3a.py` | :427–431 | `identity()` 가 `c5.env_identity(venv=venv, sealed=seal)` 를 `options` 인자 없이 호출 | **`run-a` :1730 이 v2 봉인에서 즉시 fail-closed 중단됨 (`CO-IF1`)** |
| `scripts/reil_c4_h.py` | :74, :824–878 | `OPTIONS = dict(c5.OPTIONS)`, `_run_local` 에 `x_base`/`x_first`/`start_moved` 없음 | v2 상수 추가 · `fun(x)` 진입 직후(`_evaluate` 전) `x_first` 포착 필요 |
| `scripts/reil_c4a_run.py` | :83–84, :113, :1490, :1602, :1700, :1730, :1768, :1795 | `SEAL` · `SEAL_MANIFEST_SHA256` (`44e7900e...`) · `h.OPTIONS` · `STORE_A_KEYS` 에 옵션 세대/봉인 sha 없음 | v2 상수/핀 갱신 + `STORE_A.json`/`END_RECORD.json` 최상위 옵션 봉인 메타 추가 필요 |
| `scripts/reil_c4a_launch.py` | :46, :51–58, :150 | `SP` (구 UUID) · `SEAL` · `SEAL_MANIFEST_SHA256` · `C6_LOCK_SHA256` (`d550457a...`) · `EXTRA_EXECUTED["...reil_c6_profile.py"]` (`15,915 B`, `408afc4b...`) · `EVIDENCE_NAME` | `reil_c6_profile.py` 수정 및 C4-ENV 재구축 시 모두 갱신 + `SOURCES_A_FRAME` 재봉인 필수; v2 증거 폴더는 `reil_c4a_YYYYMMDD` (`≠ 20261208`) |
| `scripts/reil_c4a_env_gate.py` | :31, :34–37, :53, :59 | `SP` · `PINS` (`s0`, `r09a`, `checker`, `manifest=44e7900e...`) · `reil_c4_env_20261124` · `reil_c6_rebuild_20261124` | 새 C4-ENV 재봉인 후 전 핀 갱신 필수 |
| `docs/REIL_C4A_OUTER_DRAFT_v3_20261208.py.txt` | :35, :50 | `SP` (구 UUID) · `EVIDENCE_NAME_A` | 컨테이너 교체로 `SP` 변경 시 갱신 및 `SOURCES_A_FRAME` 재봉인 필요 |
| `docs/REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt` | :55–68, :472–616 | `PHASE_A_ITEMS` 에 옵션 세대 대조 및 `x_first ↔ x_base` 항목 없음 | `phase_a.options_binding` + `phase_a.start_match` (독립 `x_base` 재계산) 항목 추가 필요 |

## 3. IEEE-754 float64 정규화 왕복 오차 vs 실제 옮김 크기 (Q2 · `CO-IF2`)

`problem.py:710,736-759` → `models.py:35-68` → `problem.py:1144-1148` (`build_x`) 을 Phase A 봉인 시작점 256 개 (`A0` 128 + `A1/A2` 128) 에 적용한 정밀 측정:

| 상자 · 반경 | 고유 `x_built` | 안 옮김 점 수 | 안 옮김 좌표 중 왕복 차 `> 0` | 안 옮김 최대 왕복 오차 (원 단위) | 옮겨진 좌표 수 | 옮김 최소/최대 (원 단위) |
|---|---:|---:|---:|---:|---:|---:|
| `A0` · `r = 0.1` | 128 / 128 | 88 | 16 | `1.388e-17` | 49 | `3.310e-04` – `0.0244` |
| `A0` · `r = 0.2` | 128 / 128 | 52 | 9 | `1.388e-17` | 105 | `1.371e-04` – `0.0446` |
| `A1/A2` · `r = 0.1` | 128 / 128 | 88 | 5 | `5.551e-17` | 49 | `6.619e-04` – `0.0488` |
| `A1/A2` · `r = 0.2` | 128 / 128 | 52 | 2 | `5.551e-17` | 105 | `2.742e-04` – `0.0980` |

- 핵심 함의:
  1. 안 옮긴 좌표도 `scale → unscale` 왕복만으로 최대 `5.55e-17` (1 ULP) 차가 생기므로, `start_moved` 는 반드시 **정규화 좌표 (`x_base_norm != s0_proj`)** 로 판정해야 한다.
  2. 왕복 오차(`≤ 5.6e-17`)와 실제 알고리즘 옮김(`≥ 3.3e-4`) 사이에 **`10^13` 배 간극**이 존재하므로, 허용 오차는 **정규화 좌표 기준 `≤ 1e-12` (무차원 ULP 여유)** 로 고정하면 플랫폼/BLAS와 무관하게 반올림만 허용하면서 어떤 규칙 불일치도 확실히 잡는다.
  3. `reil_c4_h.py:824–831` 에서 `x_first` 는 `count["n"] == 1` 직후 `_evaluate(...)` **이전**에 저장해야 `n_eval == 1` `solver_error` 행도 대조된다.

## 4. Phase B 전수 상자 · 구간 폭 · 경계 증인 검증 (Q5 · `CO-N3`)

- **명목 다듬기 (`τ = 0`, 1 차원 `d_N`)**: P0 `PRIOR_COMPATIBLE` 쌍 **23 개** 전수 계산 결과 `width == 0` 은 **0 건**. 최소 폭 = **`#10 All mode-2 | A0` (`0.09062821`)**, 다음 `#1 LLI-1 | A0` · `#7 LAM_NE,LLI-1 | A0` (`0.18509862`), 최대 폭 = `2.0` (`#0, #4, #5 | A2`). COBYQA 고정 변수 문턱(`get_arrays_tol ~ O(eps)`)보다 `10^14` 배 넓다.
  - 201 등분 격자(`i = 0..200`)에서 `r = 0.1` 일 때 양 끝점 `i = 0, 200` 은 **옮기지 않음** (`endpoints_0_200_moved = [False, False]`); 내부 `18 / 201` (`9.0%`, `i = 1..9` 및 `191..199`) 만 최대 `5` 격자 칸(`2.5%`) 이동하고 `183 / 201` (`91.0%`) 은 무이동. `reil_c4_hb.py:622–625` 가 `min(grid, refine)` 을 취하므로 격자 최저보다 나빠질 수 없다.
- **동시 양립 (`τ ∈ {0.02, 0.05}`, 4 차원)**: `PRIOR_COMPATIBLE` 조합 **60 개** 전수 계산 결과 `width == 0` 은 **0 건**. 최소 폭 `wP = wN = 0.04` (`τ = 0.02`), 최대 종횡비 **`50.0`** (`A1/A2` 의 `d` 폭 `2.0` 대 `P/N` 폭 `0.04` — `(γ) scale=False` 기각의 정량 근거). `P`/`N` 경계로 잘린 증인(`x0 == lo` 또는 `hi`)은 `s = ±1` 에 위치하므로 `start_moved = False` 로 보존된다.
- **프로파일 (`k ∈ {m_P, m_N, LII}`, 3 차원)**: 9 개 `(region, k)` 자유 상자의 최소 폭은 `0.495` (`A0` `d_P`), 최대 폭은 `2.0` (`A1/A2`). `LII` 양 극단 `t` 에서 선형 제약이 모서리 점으로 수렴할 때도 `r = 0.1` 은 `r = 1.0` 대비 보간 스텝을 `1/10` 로 줄여 경계 모서리를 보존한다.
- 방어적 구현 메모: `reil_c4_hb.py:211` 은 합성/가상 구간에서 `lo == hi` 를 `None` 으로 거르지 않으므로, `x_base` 예측 함수는 `problem.py:690–701` (`_fixed_idx`) 분기를 반영해 `0` 나눗셈을 막아야 한다.

## 5. Phase A v2 실행 시간 · `900 s` 단위 여유 · `stderr` · `maxfev` 추정 (Q6 · `CO-N1`)

C4-A v1 `STORE_A.json` 실측 (`budget` 종료 **0 / 7,040**) 기준, `J_V A1/A2` 생존 run 이 unit 당 `~42 → ~121 / 128` (`2.9×`) 으로 늘어날 때의 1 차 외삽 (단위당 `n_eval` 불변 가정, 정적 추론):

| 종류 | unit 수 | v1 생존 run | v1 `init-9` 오류 | v1 평균 생존 `n_eval` | v1 최대 unit 시간 (s) | v2 추정 생존 run | v2 추정 최대 unit 시간 (s) | v1 → v2 작업자 누적 시간 (s) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `J_D|A0` | 11 | 1,408 | 0 | 168.15 | 136.14 | 1,408 | 136.14 | 948.79 → 948.79 |
| `J_V|A0` | 11 | 1,408 | 0 | 246.47 | 133.4 | 1,408 | 133.4 | 1370.2 → 1370.2 |
| `J_V|A1` | 11 | 458 | 946 | 191.42 | 112.52 | 1,331 | 327.0 | 352.23 → 992.73 |
| `J_V|A2` | 11 | 459 | 946 | 203.25 | 117.17 | 1,331 | 339.77 | 294.0 → 822.9 |
| `rho|A0` | 11 | 1,408 | 0 | 158.97 | 30.63 | 1,408 | 30.63 | 810.42 → 810.42 |

- 총 평가 수: `998,046` → 추정 `~1,332,904` (`1.31×`).
- 4-worker 측정 벽시계: `1,025 s` → 추정 `~1342 s` (`n_eval` 이 1.5–1.8× 늘더라도 `~2,000–2,500 s` 로 `MEASURE_A = 25,800 s` 내 충분).
- `J_V A1/A2` 단일 unit: `112.5–117.2 s` → 추정 `~327–340 s` (`900 s` 한도 내 여유 있으나 `r = 0.1` 에서의 실제 `n_eval` 배수에 따라 `~500–650 s` 까지 커질 수 있음 — 실행 전 미확인).
- `07_phase_a.stderr.log`: `9.5 MB` → 추정 `~12.44 MB` (`50 MiB` / `1 GiB` `disk_new` 내 충분).
- Phase B 예산은 `r = 1.0` 의 C5/v1 수치가 아니라 **C4-A v2 실측치**로 다시 산정해야 한다.
