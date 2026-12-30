# REIL-COBYQA-OPTS-IMPL-v6 독립 정적 교차 검증 기록 (`AGY` · 최상 XHigh)

## 1. 대상 커밋 및 Merkle 무결성 검증

- 브랜치: `claude/14-gate-code-review-9qkx05`
- 커밋: `acfdc775338c33a653278e99ed06e147c6d40204`
- 부모 커밋: `6c2156ca7d80ce72a2a8741bb70de08ed8c714cf`
- 루트 트리: `017ff6e88df259a3df9d7b819b72a761c998e923`
- Merkle 검증 결과: 트리 `32` 개 · 파일 `274` 개 · 불일치 `0` 건
- 주 요청서 `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v6_20261228.md`: `544,382 B` · `1,877` 줄 · SHA-256 `cf352a6a829d21d25ba75bd3534664cc64a3d1ccc72956341bb36f464236c6be`
- 계산 근거 폴더 `evidence/reil_opts2_impl_request_v6_20261228/`: 정확히 `36` 파일
- `PROMPT_RECEIVED.txt`: `19,337 B` · LF · SHA-256 `284f1c0ce12a3f32f691b03a8c4f6c26cb517de2de01aa2cb7c9b068d2029bf2` (보충 문서 없음)

## 2. 정적 수치 · 해시 · 인용 전수 교차 확인

1. **§2 고정 식별 SHA-256 (저장소 포함 18건 전수):**
   - `docs/REIL_C4_ENV_REBUILD_RESULT_CORRECTION_20261223.md` (`13,926 B`, `a5bc81b6…`): 일치
   - 실행 직전 4식별: `scripts/reil_c4a_env_gate.py` (`21,268 B`, `ad0e38d5…`), `scripts/reil_c4_env_reseal_check.py` (`35,438 B`, `b7458055…`), `degradation-degeneracy/tools/env_profile.py` (`22,333 B`, `83b0d836…`), `reil_c6_rebuild_20261124/MANIFEST.json` (`954 B`, `44e7900e…`): 4/4 일치
   - `reil_c6_rebuild_20261124/COBYQA_OPTIONS.json` (`2,823 B`, `0317d11b…`), `reil_c6_rebuild_20261124/SOBOL_PHASE_A.json` (`2,641 B`, `88765472…`), `reil_c4_arrays_20261013/MANIFEST.json` (`495 B`, `861c33ac…`): 3/3 일치
   - `evidence/reil_opts2_impl_request_v6_20261228/` 고정 10파일(`judge_model_v6.py`, `loop_v6.py`, `field_table_v6.py`, `FIELD_TABLE_v6.json`, `copies_v6.py`, `COPIES_v6.json`, `facts_v6.py`, `FACTS_v6.json`, `checks_table_v6.py`, `CHECKS_v6.json`): 10/10 일치
   - 외부 1건(`scipy/_lib/cobyqa/models.py` `2c63e4d2…`): 로컬 SciPy 미설치로 미확인
2. **`CHECKS_v6.json` 482개 확인 및 650개 근거 인용:**
   - 행 301개 · 확인 482개 (`options_binding` 55 · `start_match` 427; `거부` 440 · `보류` 42) — 요청서 §0 · §4-12 수치와 완전 일치
   - 전제 행 수: 가 24 · 나 7 · 다 2 · 라 3 — §4-10 끝 8 과 완전 일치
   - 인용 원문 대조: 저장소 로컬 스크립트 565건 중 **565건 일치(누락 0)**, 요청서 절 인용 40건 중 **40건 일치(누락 0)**, SciPy 인용 45건(`main` 22 · `problem` 14 · `models` 6 · `framework` 1 · `settings` 1 · `minimize` 1) 로컬 부재로 미확인
3. **§6-1 · §6-2 · §6-3 시험 설계 수치 및 사전 등록 패치 해시:**
   - §6-1 새 시험 `tests/test_reil_c4a_opts2.py`: 함수 `57` 개 · 매개변수 전개 `226` nodeid · 실제 COBYQA 호출 상한 합 K1 = `371` (T2 `4×64 + 2×56 = 368` + T7 `3`) — 요청서 수치와 완전 일치
   - §6-2 `tests/test_c4a_callcount.py` 10개 줄(`:38`, `:44`, `:179`, `:197`, `:256`, `:275`, `:541`, `:599`, `:643`, `:729`)에 `-I` **뒤** `-B` 삽입(44행 작은따옴표 `'-B'`) 시 메모리 내 계산 바이트 `55,095 B` · SHA-256 `60b3e4aa60b7ae1f3a07d6ef6ea7588d56b5fa60a841f5661089e1ca820643da` — 요청서와 100% 일치
   - §6-3 `selfcheck_script_d` (`SCRIPT_D` AST 리터럴): `204 B` · SHA-256 `9937e96f14c16f182833e4cb9878030347754f7566e66b4d499f20f5436ca99c` — 요청서와 100% 일치
4. **`SOBOL_PHASE_A.json` 상자 및 `-0.0` 가능성 검증:**
   - A0 상자 `[[0.6, 0.5, 0.005, 0.0], [1.1, 1.1, 0.5, 1.0]]` (중점 `[0.85, 0.8, 0.2525, 0.5]`, 모두 양수)
   - A1/A2 상자 `[[0.3, 0.3, -0.5, -0.5], [1.5, 1.5, 1.5, 1.5]]` (중점 `[0.9, 0.9, 0.5, 0.5]`, 모두 양수)
   - 축척 되돌림에서 모든 좌표의 shift 가 양수이므로 `returned_ok` 의 `-0.0` 배제가 정상 실행을 걸지 않음 확인

## 3. v5→v6 규칙 차이 및 `㉠` 전수 감사 결과

- `judge_model_v6.py` (diff 793줄) 및 `loop_v6.py` (diff 642줄) 전수 감사:
  - 메모리 부족 예외 완화 9건(`unwritten_call`, `misjudged`, `TYPED`, `compared`, `short`, `early`, `spare_word`, `다 읽지 못한 큐`, `표본의 요약`, `불리지 않음`)은 예외 없이 모두 상응하는 `보류` 확인을 함께 발동해 `'받음'` 으로 새는 경로 0건
  - `loop_v6.py` 관계 12–21 의 항목 분리는 빠진 검사 없이 전부 관계 30 (`빠진 통지`, `보류`) 으로 이관됨
  - `asked` · `step` · `some_way` · `nine_agree` · `best_of_nine` · `returned_ok` 수학적 검증: `beats`, `bare`, `full`, `n_nonfinite <= nfev` (`short=True` 포함), `1e-154` 넘침 경계(`sqrt(1.7977e308) / 1.7977e308 ≈ 7.46e-155`) 모두 내부 정합(단, COBYQA 원문 일치 여부는 SciPy 미설치로 미확인)
  - `options_binding`, `same_values`, `launcher_copy`, `stage_copies`, `count_copies`, `relations` 에서 `㉠` 0건

## 4. `scripts/` 전체 `except` 블록 감사 및 `CP-IF1` 검증

- `scripts/` 하위 전체 파이썬 파일의 `except` 핸들러를 AST 로 전수 추출하고, 예외를 삼키고 이어 가는 헬퍼(`_finite`, `_n3`, `_judgment`, `_same_raw`, `_describe`, `_brief`, `_check1_disk`, `_resources`, `phase_a_complete` 등)의 모든 호출처를 추적함.
- `_describe` (`scripts/reil_c4a_run.py:986–987`) 와 `_brief` (`scripts/reil_c4_h.py:1128–1129`) 는 유효한 실행(`valid=True`, `handoff_allowed=True`)에서 도달하지 않음을 원문 추적으로 확인(단, 앞선 `_finite` 실패가 없다는 전제하에).
- 반면 `_finite` (`scripts/reil_c4a_run.py:172–181`) 는 유효한 실행 경로 5곳(`:201` `_n3`, `:324` `_judgment`, `:800` `_unit_tick` `starts`, `:815`·`:338` `_unit_tick` `bounds`/`_wall_ok`, `:964` `_check1_disk`)에서 `MemoryError` 를 삼켜 `False` 를 반환하며, 이 5곳 모두 실행기가 `valid=True`, `handoff_allowed=True` 로 기록하는데도 판정기 v4 모형은 **`거부`** 함(`CP-IF1`).
- 특히 `_check1_disk` (`scripts/reil_c4a_run.py:964`) 는 `scripts/reil_c4_monitor.py:64–70` 의 공백 초과 우선 반환과 맞물려 지연 표본이 일시적 `free < disk_free` 를 함께 가질 때 P6 실패를 누락시켜 유효 실행을 만들어 내므로, 요청서 §9 (6) 나 ⑫ (`docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v6_20261228.md:1748`) 의 면제 진술이 사실과 다름을 확인.

## 5. `row_done` 조기 반환(`CP-IF2`) 검증

- `evidence/reil_opts2_impl_request_v6_20261228/judge_model_v6.py:612–616` 의 `if lost: return o` 는 끝자리 좌표 `reeval_error` 행에서 `6 row_result (끝자리 좌표의 재평가 오류)` (`보류`) 만 기록하고 완료행 나머지 11개 검사를 생략함.
- `scripts/reil_c4_h.py:787–803` 은 `rerr is not None` 일 때도 `witness = "invalid:REEVAL_ERROR"`, `residuals`, `feasibility_class`, `active`, `n_out_PE = n_out_NE = "미확인"`, `label_error` 없음을 확정 기록하므로, 해당 행의 나머지 `거부` 검사를 유지하는 것이 소스 코드와 AI2(`STOP` 우선 원칙)에 부합함.
- `judge_model_v6.py:852–855` 의 `on_the_edge` 는 `any(...)` 단락 평가이므로 0번 좌표만 일치하면 좌표 1–3 의 상자 이탈이나 길이 불일치도 걸리지 않은 채 `lost = True` 가 됨.
