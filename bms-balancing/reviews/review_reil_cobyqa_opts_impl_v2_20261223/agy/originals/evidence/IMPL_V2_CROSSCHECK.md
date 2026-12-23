# REIL-COBYQA-OPTS-IMPL-v2 독립 정적 교차 검증 기록 (`AGY` · 최상 XHigh)

## 1. 대상 커밋 · 오프라인 번들 머클 검증 (확인 1–4 + 로컬 git 교차 대조)

- 오프라인 번들: `REIL-COBYQA-OPTS-IMPL-v2_offline_481c0bb.zip` (`4,623,837 B`, SHA-256 `a6501aa92496af78690b8ca1e95ee20eee0c6c5591bfd5593e42646a790d97c7`)
- 대상 커밋 SHA-1: `481c0bb2bcd8c575c96e280f82de9387f4227a2a` (루트 트리 `ea15185031be6203a89522b105bde92399b27637`)
- 줄 번호 기준 커밋: `272b4f7eb2fbdffcf3f265b229af4d629b835c37`
- 확인 1 (커밋 객체 SHA-1 + 루트 트리): **PASS**
- 확인 2 (트리 23개 SHA-1): **PASS** (`bad: 0`)
- 확인 3 (137개 파일 blob SHA-1 및 SHA-256): **PASS** (`blob_bad: 0`, `sha256_bad: 0`)
- 확인 4 (루트 트리 → 137개 파일 머클 체인): **PASS** (`bad: 0`)
- 로컬 git 읽기 전용 교차 대조: 루트 트리 `ea15185031be6203a89522b105bde92399b27637` 완전 일치
- 요청서 v2: `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v2_20261223.md` (`87,188 B`, 604줄, SHA-256 `de3c74f3fe02e5f602c5d95323eb04a82e2f7699e0588e47f915c6d6104e79ad`)

## 2. 2026-12-08 실제 실행 기록 독립 검증 (Claim L2 · 표준 라이브러리 전용)

`evidence/reil_c4a_20261208/run/` 파일과 봉인 `NS`(`44e7900e…`), Phase A 배열(`861c33ac…`)을 독립 코드로 대조:

- `STORE_A.planned_units` == 77개 표준 unit 표(순서까지): **True**
- `not_run`: 22개 전부 `J_Vs|*` · 까닭 전부 `NOT_RUN:ENDPOINT_GATE` (`HEADER.gates` 수용 0/11)
- 감시 줄(`SUPERVISOR_A.jsonl`): 12줄(wave 1 = 비-ρ 44 unit, wave 2–12 = ρ 11 unit 각 1 wave) · 7칸(`wave`, `n_tasks`, `first_unit`, `task_ids`, `task_unit`, `task_run_x0`, `worker_assignment`) 어긋남 **0**
- 행 수: `7,040` (`COMPLETED` 7,040: `converged` 5,141, `solver_error` 1,899, `n_eval == 0` 0건)
- 행 신원 9칸(`task_id`, `run_id`, `unit`, `objective`, `region`, `row`, `seed`, `x0`, `worker`) 계획 대조 어긋남: **0**
- `ROWS_A.rows` vs `STORE_A.phase_a` **계획순** 이어붙이기: **100% 일치**
- `STORE_A.phase_a` **이름순** vs 실행순 비교: 자리 다른 unit **52 / 55**, 다른 행 **6,656 / 7,040** (v1 "순서까지" 문구가 정상 실행을 오거부했을 근거 독립 확인)
- `J0` 재계산 vs `STORE_A.summaries`: **22 / 22 일치**
- `07_phase_a.judge.json` `phase_a.*` 항목 수: **15개** (`PHASE_A_ITEMS` 14 + `phase_a.frame` 1) → v4에서 **17개** (`16 + 1`) 확인

## 3. 결정 AE1–AE4 및 시험 수 · 코드 전수 대조 (Claims L1, L4, L5, L6)

- **AE1**: 원장 §211 표 28줄 ↔ 요청서 v2 §11 (가) 28줄 1:1 확인 완료 (`[A]` 8건 전부 닫힘).
- **AE2 (`test_reil_c5_pilot.py:46`)**: `os._exit(7)` → `os.kill(os.getpid(), 9)`. `tests/c4a_callcount.py:964–975`는 `code == -9 < 0`인 fork 자식의 미종료 `K1`·`K4` 예약과 끝 기록 부재를 허용하며, `reil_c5_pilot.py:481`은 `"비정상 종료 (exitcode -9) — 종료 메시지 없음"`을 기록하고 `worker_exit` 시 `K4` ≤ 4(상한 5).
- **AE3 (`test_c4a_callcount.py` 10줄 `-B`)**: 줄 `[38, 44, 179, 197, 256, 275, 541, 599, 643, 729]`에 `"-B"` 삽입 독립 시뮬레이션 결과 `55,095 B`, SHA-256 `60b3e4aa60b7ae1f3a07d6ef6ea7588d56b5fa60a841f5661089e1ca820643da` (`SCRIPT_D` `204 B`, `9937e96f…`) 100% 일치. 나머지 14개 시험 파일 중 `-B` 없는 `-I` 자식 호출 0건. `tests/c4a_callcount.py:79` `_PY_FLAGS`에 `'B'` 포함 확인.
- **AE4 (§7-3 개발 실행)**: `dev/01`–`dev/20` + `dev/INDEX.jsonl` 재계수 + 별도 `TMPDIR`/`MPLCONFIGDIR`.
- **시험 수 검증**: §6-1 표 43함수·151이름·K1 합 371(T2 368 = `64×4 + 56×2`); 2026-12-08 `NODEIDS_A.txt` 352 + 새 151 + `test_reil_c5_pilot.py` 43(30함수) + `test_reil_c6_profile.py` 20(15함수) = **566**; RED 6파일 = `239 + 151 = 390`.
- **전수 심볼 스캔**: 17스크립트·15시험·v3 초안 3파일에서 `env_identity`, `cobyqa_options`, `publish_store_a`, `load_store_a`, `DRY_OPTIONS`, `FRAME_RELPATHS`, `FRAME_COPIES`, `IMPL_REQUEST`, `SEAL_MANIFEST_SHA256` 호출·참조 전수 확인 — §5·§6-2 누락 자리 0, 옛 경로(C5·C4-E·`reil_c6_mutation_proof.py`) v1 보존 확인.

## 4. 새 조건 지적 (`CK-IF1`, `CK-IF2`) 정적 코드 트레이스

### 4-1. `CK-IF1`: 규칙 7a/7b 별칭 위험 및 `one_partial` M8 실패 트레이스
1. `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v2_20261223.md:257` (§4-7 규칙 7):
   - (7a) `SUPERVISOR_A.jsonl` `structural[]` ↔ `STORE_A` `row["structural_partial"]` 양방향 대응·내용 일치
   - (7b) `structural_partial`에 대한 규칙 6(시작점·평가 수 0) 검사
2. `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v2_20261223.md:388` (`test_t05_judge_start_match_refuses`): `partial_x_base_and_x_first_changed`, `partial_no_call_with_value`가 모두 `failed_rule == 7`만 단언. 만약 시험이 `STORE_A`(+`ROWS_A`)만 바꾸고 `SUPERVISOR_A.jsonl` `structural[].partial`을 그대로 두면, (7b)를 누락한 판정기도 (7a) 불일치로 `failed_rule == 7`을 내고 통과한다.
3. `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v2_20261223.md:392` (`test_t06_judge_options_binding_refuses`): `one_partial`은 `"options_binding 만 거짓"`을 단언한다. `STORE_A`+`ROWS_A`의 `structural_partial.options_received`만 바꾸고 `SUPERVISOR_A.jsonl` `structural[].partial`을 안 바꾸면 `start_match` 규칙 7a가 동시에 거짓이 되어 M8 GREEN이 실패한다.

### 4-2. `CK-IF2`: `NaN` 포함 `structural_partial` 및 `supervise_called=False` 트레이스
1. `scripts/reil_c4_h.py:854–875`: `_run_local`이 `row.update(..., fun=float(res.fun), ...)`을 기록한 뒤 `box.unknown_option` (`:856`), `unclassified` (`:868`), `_assess` (`:875`)에서 `mon.Structural(info, partial=_partial(acc, info))`를 던진다.
2. `scripts/reil_c4_monitor.py:129–139, 157–177`: `_jsonable`이 `float("nan")`을 그대로 통과시켜 `ev["structural"][i]["partial"]`과 `row["structural_partial"]` 양쪽에 `float("nan")`이 들어간다.
3. 파이썬에서 `{"fun": float("nan")} == {"fun": float("nan")}`은 `False` → P3 및 판정기 규칙 7에서 정상 실행 오거부. `scripts/reil_c4a_run.py:216` `_canon`으로 비교하면 `NaN` 일치를 허용하고 `bool`/`int`/`float` 형 혼동도 차단한다.
4. `scripts/reil_c4a_run.py:1114` (`RunnerA._not_started`): `supervise_called=False` 감시 줄에는 `"structural"` 키가 없으므로 규칙 7에서 분기 처리가 필요하다.
