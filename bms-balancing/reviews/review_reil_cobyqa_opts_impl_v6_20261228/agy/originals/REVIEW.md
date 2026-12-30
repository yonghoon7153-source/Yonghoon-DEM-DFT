[AGY 독립 리뷰] REIL-COBYQA-OPTS-IMPL-v6 — ACCEPT_IF · 추론 최상(XHigh)

## 1. 판정

- **판정:** **`ACCEPT_IF`**
- **요약:** 원장 §232 의 좁혀진 차단 정의(㉠·㉢·㉣)에 해당하는 **차단(`CP-B*`) 지적은 0건**입니다.
  - **조건(`CP-IF*`) 2건:**
    - **`CP-IF1` (`㉡` · v5에도 있던 것 + v6 §9 (6) 나 ⑫ / §4-10 끝 10 누락 및 `_check1_disk` 사실 오류):** `scripts/reil_c4a_run.py:172–181` 의 `_finite` 가 `MemoryError` 를 삼켜 `False` 를 반환할 때 유효한 정상 실행(`valid=True`, `handoff_allowed=True`)이 여전히 **`거부`** 되는 미포괄 호출 자리 **5곳** (`_n3` `:201`, `_judgment` `:324`, `StopRule_A._unit_tick` `starts` `:800`, `StopRule_A._unit_tick` `bounds` `:815`·`_wall_ok` `:338`, `_check1_disk` `:964`). 특히 `:964` 는 요청서 §9 (6) 나 ⑫ 의 `"유효한 실행의 답에는 닿지 않는다"` 진술에 정면 반례입니다.
    - **`CP-IF2` (비-`㉠` 조건 · AI2 `STOP` 우선 원칙 위반 · v6 신설):** `judge_model_v6.py:612–616` (`row_done`, 요청서 §4-7) 의 `if lost: return o` 조기 반환이 끝자리 좌표 `reeval_error` 행의 나머지 11개 완료행 검사(`ended_ok`, `best_of_nine`, `칸의 이름`, `nfev == n_eval`, `numbers_ok`/`returned_ok`, `warned`, `row_witness` 등)를 전부 생략합니다. 그 결과 명백한 `거부` 위반 행이 `STOP` 대신 **`HOLD` (`보류`)** 로만 떨어지며, §4-10 끝 9 에도 이 생략이 경고되지 않습니다(`HOLD` 는 자동 인계 0 이므로 §232 기준 `㉠` 은 아니나 M1 에서 닫아야 합니다).
  - **비차단(`CP-N*`) 1건:** **`CP-N1`** (§6-2 `tests/test_c4a_callcount.py` 사전 등록 해시 `60b3e4aa…` 및 `selfcheck_script_d` `9937e96f…` 를 맞추려면 10개 줄 모두 `-I` **뒤**에 `-B` 를 두고 44행은 작은따옴표 `'-B'` 를 써야 함을 명시).
- **AH3 적용:** 차단이 0건이므로 판을 더 쓰지 않고 1저자에게 구현 승인을 물을 수 있습니다. `CP-IF1` · `CP-IF2` 는 M1(시험 고정 단계)에서 판정기 규칙·시험·문서 반영으로 닫고 결과 보고에 남깁니다.

---

## 2. 범위 및 대상 식별

- **요청 ID:** `REIL-COBYQA-OPTS-IMPL-v6` (순서의 2b · 여섯째 판 · 좁은 재검토)
- **브랜치 / 대상 커밋:** `claude/14-gate-code-review-9qkx05` · `acfdc775338c33a653278e99ed06e147c6d40204` (루트 트리 `017ff6e88df259a3df9d7b819b72a761c998e923` · 부모 `6c2156ca7d80ce72a2a8741bb70de08ed8c714cf` · 줄 번호 기준 `272b4f7eb2fbdffcf3f265b229af4d629b835c37`)
- **주 대상 (`bms-balancing/` 기준):**
  - `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v6_20261228.md` (`544,382 B` · `1,877` 줄 · SHA-256 `cf352a6a829d21d25ba75bd3534664cc64a3d1ccc72956341bb36f464236c6be`)
  - `evidence/reil_opts2_impl_request_v6_20261228/` (**36 파일**)
  - 원장 `docs/REIL_PREREQUISITES_STATUS_20261004.md` §231–§234
- **정적 대조 완료 항목:** 요청서 v6 전문(1,877줄), 원장 §231–§234, `judge_model_v6.py` 규칙 본문(`:1–1860`) 및 정상 기록 정의(`:3520–4050`), `loop_v6.py` 전문, v5→v6 규칙 차이 전체, `CHECKS_v6.json` 482개 확인·650개 근거 인용 중 비-SciPy 605건 전수, 요청서 §2 저장소 내 64자리 SHA-256 18건 전수, §6-1 57함수·226 nodeid·K1=371, §6-2 `tests/test_c4a_callcount.py` `-I, -B` 바이트(`55,095 B` · `60b3e4aa…`) 및 `selfcheck_script_d`(`204 B` · `9937e96f…`), `scripts/` 전체 `except` 블록 AST 전수 조사 및 핵심 런타임 스크립트(`reil_c4a_run.py` · `reil_c4_monitor.py` · `reil_c4_h.py` · `reil_c4_hb.py` · `reil_c5_pilot.py` · `reil_c4a_launch.py`) 원문 대조.

---

## 3. 독립성

- **검토자 / 추론 강도:** `AGY` · 최상(XHigh). 작성자 세션의 내부 검토자 19인 및 다른 검토 창과 완전히 독립적으로 수행했습니다.
- **대상 취득 및 작업 트리 보존:** 로컬 git 커밋 객체 `acfdc775338c33a653278e99ed06e147c6d40204` 의 트리 객체(`017ff6e88df259a3df9d7b819b72a761c998e923`)를 Merkle 전수 검증(`32` 트리 · `274` 파일 · 오류 `0`)한 뒤 격리 임시 경로로 읽기 전용 추출했습니다. 작업 트리 변경(`git checkout`/`pull`), `git fetch`, 기타 네트워크 호출은 **0회**입니다.
- **엄격한 금지 사항 준수:**
  - 저장소의 스크립트·시험·계산 도구(`scripts/` · `tests/` · `evidence/*/`) 실행 및 `import`: **0회** (직접 작성한 읽기 전용 해시·AST·텍스트 비교 스크립트만 사용).
  - 패키지 설치 · `venv` · `pip`: **0회**.
  - `LFP_Data.xlsx`, `util_LFP.py` (원본 및 보존 사본 모두), `evidence/reil_c4a_20261208/07_phase_a.stderr.log` 본문 개봉: **0회** (`07_phase_a.stderr.log` 는 크기·SHA-256만 조회).
  - `acfdc775` 이후 커밋 및 `reviews/` 열람: **0회**.
  - COMSOL 실행: **0회**.
- **로컬 SciPy 원문 부재(솔직한 한계):** 검토자 환경에는 SciPy 1.17.1 (`scipy/_lib/cobyqa`, `scipy/optimize/_minimize.py`) 원문이 설치되어 있지 않습니다. 따라서 `CHECKS_v6.json` 의 SciPy 인용 45건 및 `filter_v6.py` / `judge_model_v6.py` 의 COBYQA 필터 이식 일치 여부는 원문 대조를 **확인 못 함**으로 표기했습니다.

---

## 4. 질문 Q1–Q8 답

- **Q1 (§11 (가) 20줄 닫힘 여부 — 표 4·13, 편차 표 6·15, 식 고친 표 8 포함):** 20줄 모두 요청서와 모형에 반영되어 닫혔습니다. v5 차단으로 남았던 표 4(`[C] CN-B2` 1e-9 폭 제거·`보류` 전환)와 표 13(`[C] CN-B6` `test_f8_the_judge_refuses_full_size_records` 95건 + `a2_`/`later_` 59건 + `test_t05_judge_on_a_longer_table` 7-wave `JOINED` 시험)이 닫혔고, §231 처분과 다르게 한 표 6(정리 마감 `보류` 전환, 위조 가능한 `final_snapshot - t_rec0` 미가산)·표 15(값·예외 모두 없는 표본 `거부`, `scripts/reil_c4_monitor.py:113–144` 원문 확인)와 식을 고친 표 8(`쉬지 않는 작업자` 10 s / 감시 정지 구간 한정) 모두 근거가 타당합니다. 다만 표 14(`[A] CN-IF1`) 구현 과정에서 추가된 `row_done` 의 조기 반환이 새 조건 `CP-IF2` 를 만들었습니다.
- **Q2 (§4-12 '거부' 근거 줄 타당성 · 전제 가–라 · '보류' 중 항상 성립하는 것):** `CHECKS_v6.json` 650개 인용 중 저장소 로컬 565건과 요청서 40건(합 605건)은 모두 원문과 일치합니다(SciPy 45건은 로컬 부재로 미확인). 그러나 `scripts/reil_c4a_run.py:172–181` 의 `_finite` 가 `MemoryError` 를 삼켜 `False` 를 반환할 때 유효한 정상 실행이 여전히 **`거부`** 되는 미포괄 자리 **5곳**(`_n3` `:201`, `_judgment` `:324`, `_unit_tick` `:800`·`:815`/`_wall_ok` `:338`, `_check1_disk` `:964`)을 발견했습니다(`CP-IF1` · `㉡`). 전제 가–라 자체의 파탄이나 '보류인데 소스의 줄로 늘 성립하는 확인' 은 찾지 못했습니다.
- **Q3 (기록 내 모순 · 실행기 코드 위반인데 `'받음'` 이 되는 `㉠`):** **0건.** v5→v6 전체 규칙 차이(`judge_model_v6.py`, `loop_v6.py`), 메모리 오류 완화 9건(모두 무조건 `보류` 확인 동반), 관계 12–21→30 분리(누락 검사 0건), `asked`/`step`/`some_way`/`nine_agree`/`best_of_nine`/`returned_ok`, `options_binding`, `same_values`, `launcher_copy` 를 정적 감사한 결과 `'받음'` 으로 새는 `㉠` 반례를 찾지 못했습니다(`CP-IF2` 는 `HOLD` [`보류` · 자동 인계 0] 이므로 §232 기준 `㉠` 아님).
- **Q4 (§4-10 끝 남은 한계 11줄 누락·사실 오류, 칸 표 7가지·(마) 까닭):** §4-10 끝 10 및 §9 (6) 나 ⑫ 에서 `_finite` 미포괄 호출 4곳이 빠졌고, `_check1_disk` (`scripts/reil_c4a_run.py:964`) 를 `"유효한 실행의 답에는 닿지 않는다"` 고 단정한 진술은 사실이 아닙니다(`CP-IF1`). 또한 §4-10 끝 9 는 `unreadable` 예외의 뒤 검사 생략만 경고하고, `row_done` 의 `lost` 조기 반환이 완료행 11개 `거부` 검사를 생략하는 점을 적지 않았습니다(`CP-IF2`). 칸 표의 7가지 까닭과 §4-10 (마) 의 4갈래 까닭에는 이 기록만으로 알 수 있는데 알 수 없다고 적은 항목을 찾지 못했습니다.
- **Q5 (`㉠` 놓치는 시험 `㉢` · 새 시험 4종 · §6-1 표 단독 걸림):** **`㉢` 0건.** 새로 추가된 4종(`test_f8_the_judge_refuses_full_size_records` 95건 + `a2_`/`later_` 59건, `test_t05_judge_on_a_longer_table` 22-unit / 7-wave `JOINED`, `test_t05_judge_verdict_has_three_words`, 보류 `held` 전체 단언)과 §6-1 57함수·226 nodeid·K1=371 설계가 `㉠` 방어선과 부합합니다. `CP-IF1` · `CP-IF2` 에 대응하는 정상/거부 회귀 시험은 M1 에서 추가해 닫습니다.
- **Q6 (§7-2 '실행의 뜻' · §7-3 게이트/상한 우회 `㉣`):** **`㉣` 0건.** §7-1 시작 전제(두 창 수용 + 1저자 승인 + 원장 기록), §7-2 4식별 검증·게이트 `무효`/`보류`/`rc 2` 분기·M0 자가 시험 30여 항목, §7-3 개발 실행 20회·60분·회당 1,800 s 및 3중 번호 일치(색인·`dev/`·`gates/`), `test_c4a_callcount.py` `-B` 해시 사전 검사가 모두 유지되며 M8 상한(14,400 s) 은 개발 실행에 쓰이지 않습니다.
- **Q7 (이 판 고친 글이 새로 만든 문제):** `row_done` (`judge_model_v6.py:612–616`, 요청서 §4-7) 의 `if lost: return o` 조기 반환이 끝자리 `reeval_error` 행의 나머지 11개 `거부` 검사를 생략해 `STOP` 위반을 `HOLD` 로 가리는 문제(`CP-IF2`, 조건)와 §9 (6) 나 ⑫ 의 `_check1_disk` 사실 오류(`CP-IF1` 통합), 그리고 §6-2 `test_c4a_callcount.py` `-B` 삽입 위치(`-I` 뒤 · 44행 작은따옴표) 미명시(`CP-N1`, 비차단)입니다.
- **Q8 (§12 `AD1` · `AD2` · `AD3` · `AD5` 권고와 단서 — v5 대비 의견 변경):** **달라진 의견 없음.** `AD1`(2b 에서 후보 봉인 폴더 생성 · 순서 3 전 Phase A v2 사용 금지), `AD2`(보존된 util 사본 1개·합성 곡선 한정 기존 시험 실행 · `tests/test_reil_c5_pilot.py:478` 포함 승인 글 명시), `AD3`(정확 경계 시작점 '안 옮김' · 인접값 미적용), `AD5`(미반환 중단 행 시작점 미기록 · 반환 부분 기록은 평가 수 0 도 검사) 모두 v5 와 동일하게 권고와 단서를 지지합니다(확정은 1저자).

---

## 5. 주장 L1–L9 확인 표

| ID | 판정 | 무엇으로 봤는지 · 근거 |
|---|---|---|
| L1 | **확인함** | 원장 §231–§234, 요청서 §11 (가) 및 편차 표(11건), `REQUEST_v5_to_v6.diff`, `judge_model_v6.py`/`loop_v6.py` v5→v6 diff 전수 대조. 표 20줄 및 처분 편차 모두 요청서에 적힘(단, §9 (6) 나 ⑫ 의 `_check1_disk` 면제 진술은 사실과 다름 → `CP-IF1`). |
| L2 | **확인 못 함** | 저장소 스크립트 실행 금지 제약으로 `judge_model_v6.py` · `random_runs_v6.py` 를 재실행하지 못함. 출력 기록(`judge_model_v6.out.txt` · `random_runs_v6.out.txt`)의 수치(정상 177 = 받음 83·보류 94·거부 0, 전체 크기 5 받음, 무작위 600 = 받음 520·보류 80·거부 0)와 요청서 표의 일치만 정적 대조함. 또한 모형이 넣지 못한 유효 정상 실행 5경로가 실제로 **`거부`** 됨을 정적으로 확인함(`CP-IF1`). |
| L3 | **확인 못 함** | `reil_c4a_run.py` · `reil_c4_monitor.py` · `reil_c4_h.py` 소스와 `loop_v6.py` · `replay_v6.out.txt` 를 정적 대조했으나, `replay_v6.py` 재실행 및 멈춘 실행의 실제 기록 대조는 불가. 또한 `loop_v6.py` 가 `_finite` 예외 5경로를 모사·허용하지 못함을 확인함(`CP-IF1`). |
| L4 | **확인 못 함** | `CHECKS_v6.json` 482개 확인(거부 440·보류 42)과 650개 인용 중 저장소 로컬 565건 + 요청서 40건 = 605건은 원문과 0오류 일치 확인. 그러나 SciPy 1.17.1 인용 45건(`main` 22 · `problem` 14 · `models` 6 · `framework` 1 · `settings` 1 · `minimize` 1)은 로컬 SciPy 소스가 없어 확인 못 함. 또한 `_finite` 5경로에서 유효 정상 실행이 거부되므로 '예외 둘뿐' 주장은 보정 필요(`CP-IF1`). |
| L5 | **확인 못 함** | `judge_model_v6.py` · `loop_v6.py` v5→v6 규칙 diff 정적 감사에서 신규 `㉠` 0건을 확인했고, `judge_model_v6.out.txt` · `facts_v6.out.txt` · `facts_v6_pieces.out.txt` · `random_runs_v6.out.txt` 수치는 요청서와 일치함. 그러나 실행 금지 제약으로 826 / 16,643 / 600 / 720 건 재계산은 수행 못 함. 추가로 `lost` 조기 반환이 `거부` 위반을 `보류`로 가리는 결함을 발견함(`CP-IF2`). |
| L6 | **확인 못 함** | `copies_v6.out.txt` · `field_table_v6.out.txt` 수치 및 §4-10 (다)·칸 표 7가지 까닭은 요청서와 정적 대조 일치하나, 실행 금지 제약으로 `copies_v6.py` · `field_table_v6.py` 를 재실행하지 못함. |
| L7 | **확인 못 함** | `field_table_v6_checks.out.txt` 의 1,236 = 986 + 229 + 21 수치 및 §9 (13) 21건 중복 사유를 정적 대조했으나, 실행 금지 제약으로 재계산하지 못함. |
| L8 | **확인 못 함** | `judge_model_v6.py` (`asked` · `step` · `some_way` · `nine_agree` · `best_of_nine`) 와 `filter_v6.py` 의 순수 파이썬 논리 및 `filter_v6.out.txt` 수치(264,504 · 153,544)를 정적 검토했으나, SciPy 1.17.1 `cobyqa/problem.py:819–873` · `:1192–1296` 원문이 로컬에 없어 이식 일치 여부를 확인 못 했고 스크립트 실행도 못 함. |
| L9 | **확인함** | 설계 문서 기준 정적 대조 완료: §6-1 57함수·226 nodeid·K1=371 일치, §6-2 `tests/test_c4a_callcount.py` `-I, -B` 해시(`55,095 B` · `60b3e4aa…`) 및 `SCRIPT_D`(`204 B` · `9937e96f…`) 바이트 완전 일치, §6-3 642 GREEN / 466 RED 및 §7-1–§7-3 · §8 통과 조건 정합성 확인(실제 시험 실행은 미구현·정적 검토 범위 밖). |

---

## 6. 요청서 §11 (가) `[A]` 지적 닫힘 표

| §11 (가) 표 | 옛 `[A]` ID | 내용 | 닫힘 | 확인 근거 |
|---|---|---|---|---|
| 6 | `[A] CN-B3` | 정리 마감 바로 앞 정상 실행 거부 | **닫힘** | `12 launcher_copy (정리 마감)` 을 v5 식 유지 + 답만 **`보류`** 로 전환(`judge_model_v6.py:1561`). 위조 가능한 `final_snapshot - t_rec0` 미가산 편차 이유를 §11 표에 투명 기재. |
| 7 | `[A] CN-IF3`(1) | 작업자 거두기 시간 위쪽 끝 거부 | **닫힘** | §4-11 관계 28 을 **`보류`** 로 전환(`workers_left_slowly` · `workers_left_slowly_after_a_stop` 모두 보류). |
| 9 | `[A] CN-B1` | 행 하나가 stderr 에 조금 덜 적으면 거부 | **닫힘** | `13 output_size` 세 확인을 **`보류`** 로 전환하고 `row_without_its_line` 정상 기록 추가. |
| 10 | `[A] CN-B2` | 평가 1회 경고 수 단일성 거부 + §9 틀린 글 | **닫힘** | `6 row_type` · `7 partial_type` (`경고와 평가 수`) **`보류`** 전환, §9 (6) 나 ⑦ 문구 정정, 정상 기록 3건 추가. |
| 11 | `[A] CN-N1` | 다른 시작점 · 같은 반환점 8행 거부 | **닫힘** | `7 twin_rows (다른 시작점의 같은 점)` **`보류`** 전환(`pairs_of_starts_at_four_points`). |
| 14 | `[A] CN-IF1` | 끝자리 좌표 재평가 오류 거부 | **닫힘** | 4개 끝자리 좌표에서만 `6 row_result (끝자리 좌표의 재평가 오류)` **`보류`**, 나머지 좌표 `거부` 유지(`reevaluation_failed_on_an_edge` · `reevaluation_of_a_ratio_failed_on_an_edge`). 단, v6 구현의 `if lost: return o` 조기 반환 부작용은 새 조건 **`CP-IF2`** 로 별도 지적. |
| 15 | `[A] CN-IF2` | 감시 준비 시간 0 가정 · 값 없는 표본 | **닫힘** | `scripts/reil_c4_monitor.py:113–144` 재확인 결과 기본 표본 함수 둘은 값을 내거나 예외를 내므로 값·예외 모두 없는 표본은 발생 불가. `(v is None) != (error is not None)` `거부` 유지 및 §11 편차 설명 타당. |
| 16 | `[A] CN-IF3`(2) | 1 s 기다린 바퀴가 1.0 s 보다 짧게 재짐 | **닫힘** | 재현 불가로 §4-11 관계 21 현행 유지 및 §11 표 16 명시(전제 가: 단조 시계 아래 수용). |
| 17 | `[A] CN-IF4` | 정상 기록에 라벨 오류 없음 | **닫힘** | 정상 기록 `rows_without_labels` 추가(`judge_model_v6.py:3948`). |
| 17 | `[A] CN-N2` | `"미확인"` 만 있고 `label_error` 없는 행 | **닫힘** | `scripts/reil_c5_pilot.py:264` 에서 `seg.size == 0` 이면 예외 없이 `"미확인"` 반환됨을 직접 확인 — `label_error` 미결합 처분이 정확함. |

---

## 7. 새 지적 목록 (`CP-`)

### `CP-IF1` (조건 · `㉡` · v5에도 있던 것 + v6 §9 (6) 나 ⑫ / §4-10 끝 10 누락 및 `_check1_disk` 사실 오류)

- **분류:** 조건(`CP-IF1`) — §232 정의의 `㉡`(유효한 정상 실행이 `거부` 됨) + §4-10 끝 10 / §9 (6) 나 ⑫ 의 누락 및 사실 오류(메모리 부족 예외가 삼켜지는 추가 자리 실제 발견).
- **근거 위치:**
  - `scripts/reil_c4a_run.py:172–181` (`_finite`: `except Exception: return False` — `MemoryError` 는 `Exception` 하위 클래스)
  - 미포괄 유효 실행 호출 자리 5곳:
    1. `scripts/reil_c4a_run.py:201` (`_n3`: `f"{v:.3f}" if _finite(v) else repr(v)` — 호출처 `:812` · `:819` · `:823–824` · `:878–879` · `:1111–1112`)
    2. `scripts/reil_c4a_run.py:324` (`_judgment`: `if j.get("class") == "eligible" and not _finite(j.get("c"))` → `"적격인데 c 가 유한한 수가 아니다 ({c!r})"`)
    3. `scripts/reil_c4a_run.py:800` (`StopRule_A._unit_tick`: `starts = [started[t] for t in tids if t in started and _finite(started[t])]`)
    4. `scripts/reil_c4a_run.py:815` (`StopRule_A._unit_tick`: `bounds = [... if ... _finite(started[t]) and _wall_ok(done[t])]`, `_wall_ok` `:338` 도 `_finite` 호출)
    5. `scripts/reil_c4a_run.py:964` (`_check1_disk`: `if not (... and _finite(d[0]) and _finite(d[1])): continue`)
  - 판정기 모형 거부 위치: `evidence/reil_opts2_impl_request_v6_20261228/loop_v6.py:165–176` (`misjudged` · `tells`), `loop_v6.py:811–837` (`closing`), `evidence/reil_opts2_impl_request_v6_20261228/judge_model_v6.py:1164–1190` (`stop_text` · `rule_record`), `judge_model_v6.py:1260–1264` (`post_told`), `judge_model_v6.py:1286–1315` (`rule_says` · `unit_texts`).
  - 요청서 사실 오류 위치: `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v6_20261228.md:1748` (§9 (6) 나 ⑫), `:854` (§4-10 끝 10).
- **v5 에도 있던 것인가:** **예**(v5 에도 존재했으며, v6 이 `_finite` 를 `resources_copy (표본의 요약)` 1곳만 `보류` 로 풀고 나머지 4곳을 누락했으며 `_check1_disk` 를 유효 실행 무관으로 잘못 단정함).
- **문제 설명:** v6 는 `_finite` 가 `MemoryError` 를 삼켜 `False` 를 돌려주는 경로를 유효한 정상 실행의 위협 모델에 공식 포함하고 `test_t05_synthetic_records_match_the_runner` 에서도 `_finite` 를 모킹해 검증하면서(`sample_missing_from_the_summary`), 정작 같은 `_finite` 의 나머지 5개 유효 실행 호출처는 놓쳤습니다.
  1. **`_n3` (`:201`):** `_finite(v)` 안에서 `MemoryError` 가 삼켜지면 `_n3` 의 `except` (`:202–203`) 로 빠지지 않고 `else repr(v)` 분기로 들어가 `59.123` 이나 `<float>` 대신 전체 정밀도 `repr(v)`(예: `12.006123456789`)가 사유 문자열에 적힙니다. `LOOP.tells` (`loop_v6.py:173–176`) 는 소수 셋째 자리 또는 `<float>` 만 허용하므로 `9 stop_text (남은 시간)` 또는 `9 rule_record (까닭의 글)` 에서 **`거부`** 됩니다.
  2. **`_judgment` (`:324`):** 적격 행의 `c` 를 검사하는 `_finite(j.get("c"))` 에서 `MemoryError` 가 삼켜지면 `"판정 함수 예외 MemoryError: "` 가 아니라 `"적격인데 c 가 유한한 수가 아니다 ({c!r})"` 사유로 wave 가 멈춥니다. 사후 P4 (`scripts/reil_c4a_run.py:916`) 는 파 종료 뒤 `_judgment(s)` 를 다시 불러(일시적 메모리 부족 해소 시) 정상 통과하므로 실행은 `runner.ok=True`, `valid=True`, `handoff_allowed=True` 이지만, `LOOP.misjudged` (`loop_v6.py:165–167`) 와 `rule_says` (`judge_model_v6.py:1299–1301`) 가 `UNJUDGED` 문구만 허용하므로 **`거부`** 됩니다(`9 rule_record (까닭의 글)`, `13 loop_relation (tick 과 행)`/`(tick 은 줄지 않음)`).
  3. **`StopRule_A._unit_tick` `starts` (`:800`):** 가장 이른 시작 `started[t_earliest]` 에서 `_finite` 가 `False` 를 내면 `first` 가 뒤의 작업 시작 시각 `first2` 로 밀립니다. 모든 작업이 끝난 시점(`max(t_end - t0) - first_real <= 900`, P5 `WITHIN_900`)이 `first_real + 900 < now <= first2 + 900` 에 놓이면 `StopRule_A` 가 `closed_at[u] = now > first_real + 900` 으로 unit 을 닫고 중지 없이 정상 종료(`valid=True`, `handoff_allowed=True`)합니다. 판정기는 `9 rule_record (closed_units)` (`judge_model_v6.py:1187`) 및 `13 loop_relation (unit 이 닫힌 때)` 에서 **`거부`** 합니다(진행 중 unit 이 한 tick 늦게 멈추는 경우도 `closing` 에서 **`거부`**).
  4. **`StopRule_A._unit_tick` `bounds` (`:815`) · `_wall_ok` (`:338`):** `all_done == True` 이고 `now - first > 900` 인 유효 실행(예: `unit_first_seen_whole_after_900_s` — P5 `WITHIN_900`, `runner.ok=True`, `valid=True`, `handoff_allowed=True`)에서 한 작업의 `_finite(started[t])` 또는 `_wall_ok(done[t])` 가 `False` 를 내면 `하한에서 뺀 wall 0` 이 `1` 로 바뀌고(최댓값 작업이면 `하한` 도 감소), 판정기 `unit_texts` (`judge_model_v6.py:1311–1315`) 가 `9 rule_record (까닭의 글)` 에서 **`거부`** 합니다.
  5. **`_check1_disk` (`:964`):** 요청서 §9 (6) 나 ⑫ 는 `_check1_disk` 를 `"유효한 실행의 답에는 닿지 않는다"` 고 적었지만 사실이 아닙니다. `Watch.observe` (`scripts/reil_c4_monitor.py:64–70`) 는 공백 초과(`gap > 15 s`)를 값 상한보다 먼저 반환하므로, 지연된 디스크 표본(`by_reason = False`)이 일시적으로 `free < disk_free` 를 함께 가졌을 때 `_check1_disk` (`:964`) 의 `_finite` 가 `MemoryError` 를 삼켜 해당 표본을 건너뛰고(`samples_over = 0`) 사후 `p6` 시점에 여유 공간이 회복되면, 실행기는 P6 실패 없이 **`runner.ok=True`, `valid=True`, `handoff_allowed=True`** 로 기록합니다. 판정기 `post_told` (`judge_model_v6.py:1260–1264`) 는 이를 **`9 post_items` 에서 `거부`** 합니다.
- **고칠 것 (M1 닫힘 조건):**
  - (a) 5개 경로에 대응하는 판정기 확인을 **`보류`** 로 분리·완화합니다:
    - `_n3`: `LOOP.tells` 가 소수 셋째 자리·`<float>` 외에 해당 값의 정확한 `repr(v)` 도 허용하되, `repr(v)` 가 쓰인 경우 `9 stop_text (수 대신 적힌 이름)` 또는 전용 `보류` 확인에 걸리게 처리.
    - `_judgment`: `LOOP.misjudged` 및 `rule_says` 가 `적격인데 c 가 유한한 수가 아니다 ({c!r})` (실제 행의 `c = wall / n_eval` 과 일치할 때만) 를 인식해 `9 rule_record (판정 함수의 메모리 오류)` **`보류`** 로 분류.
    - `_unit_tick` (`:800`, `:815`) 및 `_check1_disk` (`:964`): 해당 불일치를 좁은 조건(유효 실행의 `_finite` 실패와 모순 없는 범위)에서 **`보류`** 로 전환하거나, 1저자 결정에 따라 §9 (6) 나 ⑫ · §4-10 끝 10 에 5개 호출처(`_check1_disk` 포함)를 정확히 기재하고 해당 `거부` 확인을 `보류` 로 이동.
  - (b) 요청서 §9 (6) 나 ⑫ 의 `_check1_disk` 면제 문구 삭제 및 정정.
- **확인 방법 (M1 시험):** `tests/test_reil_c4a_opts2.py` (`test_t05_synthetic_records_match_the_runner` 및 `test_t05_judge_direct_cases`) 에 5개 자리별로 `_finite` 가 `MemoryError` 를 내는 합성 정상 기록(최소 `_n3` · `_judgment` · `_unit_tick` `starts`/`bounds` · `_check1_disk` 각 1건)을 추가해 ① 실제 `execute_a` 가 동일한 유효 기록을 쓰는지, ② 판정기 v4 가 `거부` 가 아닌 **`보류` (`HOLD`, 인계 0)** 로 답하는지를 단언.

### `CP-IF2` (조건 · 비-`㉠` [AI2 `STOP` 우선 원칙 위반 · `HOLD` 가림] · v6 신설)

- **분류:** 조건(`CP-IF2`) — `HOLD` (`보류`, 자동 인계 0) 로 끝나므로 §232 의 `㉠` 은 아니지만, AI2("거부가 하나라도 있으면 보류가 아니라 거부")에 어긋나며 1저자 보류 검토 시 명백한 `거부` 위반을 가립니다.
- **근거 위치:**
  - `evidence/reil_opts2_impl_request_v6_20261228/judge_model_v6.py:612–616` (`row_done`: `if lost: return o`)
  - `evidence/reil_opts2_impl_request_v6_20261228/judge_model_v6.py:852–855` (`on_the_edge`: `any(...)` 가 0번 좌표에서 단락 평가)
  - `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v6_20261228.md:455` (§4-7: `"뒤의 행은 6 의 나머지 (...) 를 보지 않는다"`), `:853` (§4-10 끝 9: `unreadable` 예외의 생략만 경고).
  - 대조 런타임 근거: `scripts/reil_c4_h.py:787–803` (`_assess` 는 `rerr is not None` 일 때도 `witness = "invalid:REEVAL_ERROR"`, `residuals`, `feasibility_class`, `active`, `n_out_PE = n_out_NE = "미확인"`, `label_error` 미기재를 확정적으로 기록).
- **v5 에도 있던 것인가:** **아니오**(v6 에서 `[A] CN-IF1` 을 반영하며 신설).
- **문제 설명:** `row_done` (`judge_model_v6.py:612–616`) 는 `lost == True` 일 때 `6 row_result (끝자리 좌표의 재평가 오류)` 를 `보류` 로 기록한 직후 `return o` 로 빠져나가, 같은 행의 나머지 11개 검사(`ended_ok`, `best_of_nine`, `칸의 이름`, `nfev == n_eval`, `numbers_ok`/`returned_ok`, `프로세서 시간`, `오류의 꼴`, `오류의 이름`, `경고의 수`, `row_witness` 의 잔차·등급·활성 경계 및 `witness == "invalid:REEVAL_ERROR"`)를 전부 건너뜁니다. 게다가 `on_the_edge` 는 0번 좌표만 일치해도 `True` 로 단락 평가합니다. 따라서 끝자리 `reeval_error` 행에서 `x[1]` 을 상자 밖 값(`999.0`)으로, `fun` 을 음수(`-1.0`)로, `nfev` 를 `99999` 로, `status` 를 `999` 로, `n_out_PE` 를 `123` 으로 위조해도 판정기 전체가 **`STOP` (`거부`) 이 아닌 `HOLD` (`보류`: 끝자리 좌표의 재평가 오류 1건만 보고)** 로 답합니다.
- **고칠 것 (M1 닫힘 조건):** `row_done` 에서 `if lost: return o` 조기 반환을 제거하고, `lost` 행에 정말 적용할 수 없는 세 항목(`목적함수의 조각`, `told_twice`, `끝자리 좌표의 두 수` 및 `numbers_ok` 안의 `value`/`components` 형 검사)만 `or lost` 로 건너뛰되, 나머지 `거부` 검사(`ended_ok`, `best_of_nine`, `칸의 이름` [`n_out_PE == n_out_NE == "미확인"` · `label_error` 없음 포함], `nfev == n_eval`, `returned_ok` [좌표 길이 4·상자 내·`-0.0` 금지·`fun >= 0`], `warned`, `row_witness` [`residuals`/`feasibility_class`/`active`/`witness == "invalid:REEVAL_ERROR"`])는 그대로 실행합니다(아울러 `on_the_edge` 호출 전 `len(r["x"]) == 4` 확인).
- **확인 방법 (M1 시험):** `test_t05_judge_direct_cases` 에 `reevaluation_failed_on_an_edge` 의 `x[1]` (상자 밖)·`fun` (음수)·`nfev` (불일치)·`status` (999)·`witness` (`"valid"`) 등을 변조한 `거부` 회귀 경우를 추가해 판정기가 `HOLD` 가 아니라 **`STOP` (`거부`)** 을 내는지 단언.

### `CP-N1` (비차단 · 표기 명확화)

- **분류:** 비차단(`CP-N1`).
- **근거 위치:** `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v6_20261228.md:1604` (§6-2 `tests/test_c4a_callcount.py` 행), `:1618` (§6-3 `selfcheck_script_d`), `tests/test_c4a_callcount.py:38`, `:44`.
- **v5 에도 있던 것인가:** **예**(v5 §6-2 동일 문구).
- **설명 및 권장 보완:** 사전 등록된 `tests/test_c4a_callcount.py` 의 `55,095 B` (`60b3e4aa60b7ae1f3a07d6ef6ea7588d56b5fa60a841f5661089e1ca820643da`) 와 `selfcheck_script_d` 의 `204 B` (`9937e96f14c16f182833e4cb9878030347754f7566e66b4d499f20f5436ca99c`) 는 10개 지정 줄에서 `-B` 를 `-I` **뒤**에 추가(`[sys.executable, "-I", "-B", …]`, 44행은 작은따옴표 `'-I', '-B',`)했을 때만 바이트가 일치합니다(`-I` 앞에 넣으면 `25fd1664…` 로 불일치). M1 구현 시 혼선을 막기 위해 인자 위치와 44행 따옴표를 간단히 병기하는 것을 권장합니다.

---

## 8. 반례 표 (바탕 기록 · 파일 · 칸 · 바꾼 값)

아래 6건은 모두 요청서 모형(`judge_model_v6.py`)의 기존 정상 기록을 바탕으로 그대로 재현할 수 있습니다. 파일 수정 시 해시(`END_RECORD.records_before_end.files`, `RUN_A.record.files`, `store_publish`)와 파일 크기(`output_bytes_after`, `check4.bytes`)는 §6-1 규칙대로 맞춥니다.

| 지적 | 성격 | 바탕 기록 | 파일 | 칸 | 바꾼 값 | 실행기 유효 / 판정기 현행 답 |
|---|---|---|---|---|---|---|
| `CP-IF1` (1) | `㉡` (유효→거부) | `last_wave_not_started` (또는 `cost_stop` · `unit_over_900_s`) | `SUPERVISOR_A` · `OPERATION` · `RULE_A` · `END_RECORD` · `STORE_A` · `ROWS_A` · `RUN_A` | wave 4 `reason` · `global_stop_returned` · `persistent_stop` · `NOT_STARTED` 행의 `interrupt_reason` 등 (`_n3` 출력 자리) | `_finite(remaining)` (`scripts/reil_c4a_run.py:201`) `MemoryError` → `f"{remaining:.3f}"` 를 전체 정밀도 `repr(remaining)` (예: `12.006123456789`, `D_meas` 를 그에 맞춰 조정) 으로 변경 | 유효(`valid=True`, `handoff=True`) / 현행 **`거부` (`9 stop_text (남은 시간)`)** (비용·unit 중지는 **`9 rule_record (까닭의 글)`**) |
| `CP-IF1` (2) | `㉡` (유효→거부) | `row_misjudged_for_lack_of_memory` (`task_id = 1028`) | `SUPERVISOR_A` · `RULE_A` · `OPERATION` · `END_RECORD` · `STORE_A` · `ROWS_A` · `RUN_A` | wave 3 `global_stop` · `global_stop_returned` · `stop_rule.stop` · `persistent_stop` · 중단/미시작 행 `interrupt_reason` 등 | `_finite(j.get("c"))` (`scripts/reil_c4a_run.py:324`) `MemoryError` → `"판정 함수 예외 MemoryError: "` 를 `"적격인데 c 가 유한한 수가 아니다 ({c!r})"` (`c = wall / n_eval` of task 1028) 로 변경 | 유효(`valid=True`, `handoff=True`; 사후 P4 통과) / 현행 **`거부` (`9 rule_record (까닭의 글)` · `13 loop_relation (tick 과 행)`)** |
| `CP-IF1` (3) | `㉡` (유효→거부) | `unit_first_seen_whole_after_900_s` | `SUPERVISOR_A` · `RULE_A` · `OPERATION` · `END_RECORD` · `STORE_A` · `ROWS_A` · `RUN_A` | wave 1 `stop_rule.closed_units` · `closed_at[u]` · `unit_reasons` · `global_stop` (및 뒤 wave/인계) | `_finite(started[t_earliest])` (`scripts/reil_c4a_run.py:800`) `MemoryError` 로 `first` 가 `first2` 로 밀려 `now <= first2 + 900` 충족 → `closed_at[u] = now (> first_real + 900)` 로 unit 닫고 중지 없이 종료(P5 `WITHIN_900`) | 유효(`valid=True`, `handoff=True`) / 현행 **`거부` (`9 rule_record (closed_units)` · `13 loop_relation (unit 이 닫힌 때)`)** |
| `CP-IF1` (4) | `㉡` (유효→거부) | `unit_first_seen_whole_after_900_s` | `SUPERVISOR_A` · `RULE_A` · `OPERATION` · `END_RECORD` · `STORE_A` · `ROWS_A` · `RUN_A` | wave 1 `stop_rule.unit_reasons[u]` · `stop_rule.stop` · `global_stop` · `global_stop_returned` · `persistent_stop` 등 | `_finite(started[t])` 또는 `_wall_ok(done[t])` (`scripts/reil_c4a_run.py:815`·`:338`) `MemoryError` 로 1개 작업 누락 → 사유 문자열의 `"하한에서 뺀 wall 0"` 을 `"하한에서 뺀 wall 1"` 로 변경(최댓값 작업이면 `하한` 도 차상위 값으로) | 유효(`valid=True`, `handoff=True`; P5 `WITHIN_900`) / 현행 **`거부` (`9 rule_record (까닭의 글)`)** |
| `CP-IF1` (5) | `㉡` (유효→거부 · §9 사실 반례) | `late_first_disk_sample_after_a_whole_wave` | `SUPERVISOR_A` · `OPERATION` · `RESOURCES` | wave 4 `samples.disk[0].value[1]` · `resources.disk_free_min` (`post_checks` 는 `[]` 유지, `p6.free >= disk_free` 유지) | 공백 지연(`gap > 15 s`) 디스크 표본의 `free` 를 `limits.disk_free` 미만(예: `1000000000`)으로 변경하고 `_check1_disk` (`scripts/reil_c4a_run.py:964`) `_finite(d[1])` `MemoryError` 로 P6 누락 | 유효(`valid=True`, `handoff=True`) / 현행 **`거부` (`9 post_items`)** |
| `CP-IF2` | 비-`㉠` (`STOP`→`HOLD` 가림) | `reevaluation_failed_on_an_edge` (`J_V\|A0\|1` · `run_id = 3` · `task_id = 387`) | `STORE_A` · `ROWS_A` | `phase_a["J_V\|A0\|1"][3]` (`rows[387]`) 의 `x[1]` · `fun` · `nfev` · `status` · `n_out_PE` | `x[0]` 은 끝자리(`0.6000000000000001`) 유지한 채 `x[1] = 999.0` (상자 밖) · `fun = -1.0` · `nfev = 99999` · `status = 999` · `n_out_PE = 123` 으로 변경(`n_eval`/`wall`/`t_start`/`t_end`/`warnings` 는 유지) | 명백한 `거부` 위반 5건 / 현행 **`HOLD` (`보류`: `6 row_result (끝자리 좌표의 재평가 오류)` 1건만 보고, `STOP` 아님)** |

---

## 9. 비승인 고지

이 회신은 **`REIL-COBYQA-OPTS-IMPL-v6` 구현 요청서의 정적 검토**일 뿐입니다. 구현 · 시험 · `emit` / `check` · 재구축 환경 사용 · 최종 봉인 · 자료 복원 · Phase A v2 · C4-A · C4-B 실행의 승인이 아니며, `util_LFP.py` 읽기 및 COMSOL 사용도 승인되지 않습니다(COMSOL 은 1저자가 사용 가능하다고 알릴 때까지 보류).
