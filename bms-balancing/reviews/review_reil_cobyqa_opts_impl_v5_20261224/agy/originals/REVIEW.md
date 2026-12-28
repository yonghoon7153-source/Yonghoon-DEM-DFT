[AGY 독립 리뷰] REIL-COBYQA-OPTS-IMPL-v5 — REVISION_REQUIRED · 추론 최상(XHigh)

## 1. 판정

- **판정:** `REVISION_REQUIRED`
- **요약:** v4에서 지적한 `[A]` 5건(`CM-IF1`–`CM-IF4`, `CM-N1`)과 `[C]` 항목을 포함한 원장 §225 표 17줄은 모두 닫혔고, 핵심 2b 설계(`initial_tr_radius` `1.0 → 0.1`, §4-3 시작점 식, 사전 등록 봉인 바이트, `§6` 시험 및 C5 급종료 확인, `§7` 게이트·개발 실행 상한, `§12` `AD1`–`AD5`)와 `㉠`(위조 수용)·`㉣`(승인 없는 실행) 방어에는 차단 결함을 찾지 못했습니다.
- **차단 사유 (AH2 `㉡` — 정상 실행을 거부함, 3건 모두 v5 신규 도입 규칙):** v5 보내기 전 정정(§229)에서 판정기 규칙을 334 → 454로 확장하면서 새로 넣은 세 규칙이 실제 코드 계약(`scripts/reil_c4a_run.py`·`scripts/reil_c4_h.py`) 및 `2026-12-08` 실측치와 충돌하여 정상 Phase A v2 실행을 거부합니다:
  1. **`CN-B1` (`㉡`, v5 신규):** `start_match` 13 `output_size` (`block_range`)가 하향 여유 0 B(`high = min(high, n // least)`)이고 `label_error`·`invalid:NONFINITE` 행을 정상 행과 동일하게 세어, 실제 `2026-12-08` 규모에서 `rho` wave 1행의 `−1 B` 변동이나 전체 5,141행 중 1행의 `0 B`(`label_error`/`NONFINITE`)만으로 전체 실행이 거부됨.
  2. **`CN-B2` (`㉡`, v5 신규):** `start_match` 6·7 `warnings_a_call` / `one_rate`가 미개봉 `util_LFP.py`와 미검증 새 반경 `r = 0.1`의 ~100만 회 유한 평가 전체에서 단일 정수 `K` 일치를 강제하고, `other >= 1`(셋 밖의 경고 혼합) 행에서 하한만 0으로 풀고 상한은 `(total - other) // whole`로 줄여 정상 행을 거부하는 산식 버그가 있음.
  3. **`CN-B3` (`㉡`, v5 신규):** `start_match` 12 `launcher_copy ("정리 마감")`가 `t_a0 + wait_s <= D_clean`을 요구하여, `reil_c4a_run.py:1543`·`:1921–1932`의 유효 계약(`t_rec0 <= D_clean` 및 `final_snapshot <= D_rec = D_clean + 900 s`)을 만족하는 정상 유효 실행(`t_rec0`이 `D_clean` 직전이고 기록+종료 시간에 `D_clean`을 넘는 경우; `2026-12-08` 실측 3.811 s)을 거부함.
- **AH3 안내:** 차단이 남아 있으므로 본 판정은 1저자에게 회부합니다. 위 3건(`CN-B1`–`CN-B3`)만 국소 완화·수정하면(또는 1저자가 명시적 결정으로 위험 수용·조정하면) 핵심 2b 설계는 그대로 구현 승인으로 넘길 수 있으며, 조건 4건(`CN-IF1`–`CN-IF4`)은 M1 시험·구현 단계에서 함께 닫을 수 있습니다.

---

## 2. 검토 범위 및 대상 식별

- **요청 ID:** `REIL-COBYQA-OPTS-IMPL-v5` (순서 2b · 5차 판 · 좁은 재검토)
- **브랜치 / 커밋:** `claude/14-gate-code-review-9qkx05` · `16700431a0f5df76b97e0cdc84eb2d20a2e8dd48` (루트 트리 `ddafa877b0084723fd1a218dce089021487861ad`, 부모 `685ec0a2ef2a0efb6c8ce8ad1387c04109b6dc6e`)
- **주 검토 대상 (`bms-balancing/` 기준):**
  - `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v5_20261224.md` (`347,903 B`, `1,461`줄, SHA-256 `e4dac2af9c7d8cc7b24ab462d0e3968060f20adb7a1fb382d0496cf3b02ba917`)
  - `evidence/reil_opts2_impl_request_v5_20261224/` 29개 파일 (`loop_v5.py`, `judge_model_v5.py`, `check_request.py`, `FIELD_TABLE_v5.json`, `COPIES_v5.json`, `FACTS_v5.json`, 각 `.out.txt`, `REQUEST_v4_to_v5.diff` 등)
  - `docs/REIL_PREREQUISITES_STATUS_20261004.md` §225–§229 (`L6074–6352`)
- **대조 기준:** `scripts/reil_c4_h.py`, `scripts/reil_c4_monitor.py`, `scripts/reil_c4a_run.py`, `scripts/reil_c4a_launch.py`, `scripts/reil_c5_pilot.py`, `scripts/reil_p0.py`, `tests/test_reil_c4_0b2.py`, `tests/test_reil_c5_pilot.py`, 및 `evidence/reil_c4a_20261208/` 실행 기록(`run/*.json`, `SUPERVISOR_A.jsonl`, `07_phase_a.meta.json`, `07_phase_a.precheck.json`, `07_phase_a.stdout.log`; `07_phase_a.stderr.log`는 `util_LFP.py` 원문 라인 인용 가능성을 차단하기 위해 개봉하지 않고 크기 `stat`만 확인).

---

## 3. 독립성 및 제약 준수

- **접근 방식:** 로컬 저장소 커밋 객체(`16700431a0f5df76b97e0cdc84eb2d20a2e8dd48`)와 오프라인 번들(`REIL-COBYQA-OPTS-IMPL-v5_offline_1670043.zip`)의 트리 해시(`ddafa877b0084723fd1a218dce089021487861ad`) 및 4단계 Merkle 검증(트리 30개 · 파일 226개 · 오류 0건)을 교차 확인한 뒤 격리 임시 폴더로 읽어 정적 대조했고, ZIP 검증 직후 임시 폴더를 즉시 삭제했습니다.
- **금지 사항 준수:** 저장소 내 어떤 스크립트·시험·계산 근거 도구(`scripts/`, `tests/`, `evidence/*/`)도 실행하거나 `import`하지 않았습니다. `git fetch`/`pull`/`checkout`, 네트워크 조회, 패키지 설치/`venv`/`pip`, 실자료(`LFP_Data.xlsx` · `util_LFP.py` 원본 및 사본) 개봉, `07_phase_a.stderr.log` 본문 개봉, COMSOL 실행, 커밋 이후 자료 및 타 검토자 결과물 열람을 일절 수행하지 않았습니다.
- **검토자 환경 한계:** 검토자 기계에 SciPy(`scipy/_lib/cobyqa`)가 설치되어 있지 않으므로 COBYQA 1.17.1 원문 줄(`main.py`, `problem.py`, `framework.py`, `models.py`, `settings.py`)은 직접 읽지 못했습니다(L2·L4에 정직하게 표기).
- **비승인 고지:** 이 검토는 정적 설계 검토이며, 구현 · 시험 · `emit` / `check` · 재구축 환경 사용 · 최종 봉인 · 자료 복원 · Phase A v2 · C4-A · C4-B · `util_LFP.py` 열람 · COMSOL의 승인이 아닙니다.

---

## 4. 질문 Q1–Q9 답변

- **Q1 (§11 (가) 17줄 닫힘 여부 — 특히 표 3·6·9·15):** 17줄 모두 닫혔습니다. `[C] CJ-B2`(표 3), `[C] CM-B3`·`[A] CM-IF4`(표 6), `[C] CM-B6`(표 9: `_started_before_the_stop` + `test_05_the_start_record_is_checked`), §220 17줄(표 15), `[A] CM-IF1`–`CM-IF3`·`CM-N1` 모두 코드·요청서·근거에 반영됨을 확인했습니다. 다만 표 13(`stop_text`)의 `stale` 분기에는 별도의 새 버그(`CN-IF2`)가 남아 있습니다.
- **Q2 (§4-10 (라) 빠진 사실·자리 또는 일부 변조 통과 `㉠` 반례):** `FACTS_v5.json`(갈리는 사실 82 · 고정 113 · 미포함 칸 0 · 조각 0)과 `judge_model_v5.py` 정적 감사 결과, 시작점·옵션·인계 목록·목적함수 값·ρ 분모의 일부 사본만 바꿔 통과하는 `㉠` 반례는 찾지 못했습니다.
- **Q3 (§4-7 정상 실행 거부 `㉡`, §4-11 관계 29, `warnings_a_call`, `twin_rows`, 고른 수, 77 정상 외 꼴):** **차단 3건(`CN-B1`–`CN-B3`)과 조건 4건(`CN-IF1`–`CN-IF4`)이 있습니다.** 특히 요청서가 집중 점검을 요청한 두 규칙 중 `warnings_a_call`/`one_rate`(`CN-B2`)와 `output_size`/`block_range`(`CN-B1`), 그리고 `launcher_copy ("정리 마감")`의 `t_a0 + wait_s <= D_clean`(`CN-B3`)은 정상 실행을 거부할 수 있는 `㉡` 차단입니다. 반면 `twin_rows` (`SAME_ENDS = 8`)는 `2026-12-08` 실자료 5,141행에서 꼭짓점 제외·서로 다른 `x_base` 간 `tol <= 1e-12` 충돌이 0건(비트 일치 0건)이어서 차단이 아닌 비차단 관찰(`CN-N1`)로 분류했습니다. 77 정상 목록 외에 `reil_c4_h.py:798–802`가 허용하는 `label_error` 행과 `reil_c4a_run.py:1543`가 허용하는 `t_rec0 ≈ D_clean` 정상 유효 실행 꼴이 누락되어 있습니다.
- **Q4 (§4-10 '알 수 없는 것' · 칸 표 까닭 7종 · (마) 맞춘 칸 까닭):** `FIELD_TABLE_v5.json`(1,801 = 1,674 + 72 + 55)에서 v4의 오류였던 `'다른 항목이 본다'` 까닭이 제거되었고, 알 수 없는 것으로 분류해 `㉠`을 놓친 잘못된 항목은 찾지 못했습니다.
- **Q5 (`loop_v5.py`와 `reil_c4_monitor.py`·`reil_c4a_run.py` 일치 여부, 특히 멈춘 실행):** 핵심 루프·`StopRule_A`·중지 문구·`_states`는 일치합니다. 다만 멈춘 실행의 종료 정리(`reil_c4_monitor.py:345–364`)에서 순차 `p.join(5)`/`p.join(grace)`와 `drain(0.1)`은 `owned_alive_after == 0`이어도 `25.1 s`(비중지 `20.1 s`)를 넘길 수 있어 `loop_v5.py:796`(관계 28)이 과도하게 좁고(`CN-IF3`), `Watch` 초기 시각 `t_init`이 `loop_v5.py:894`·`judge_model_v5.py:957`에 빠졌습니다(`CN-IF2`).
- **Q6 (§6-1 '그 항목만 거짓' · `㉢` 시험 누락 · §6-2 C5 시험 거짓 통과):** §6-2 C5 `test_05_global_stops`의 `_started_before_the_stop` 사전 기록·선행 검증 + `test_05_the_start_record_is_checked`는 v4 거짓 통과(`[C] CM-B6`)를 닫았습니다. 반면 `judge_model_v5.py` `NORMAL` 77건에 `label_error` 행과 `t_rec0 ≈ D_clean` 경계 실행이 없어 `CN-B1`/`CN-B3` 유형의 `㉡`을 시험이 탐지하지 못합니다(`CN-IF4`).
- **Q7 (§7-2 '실행의 뜻' · §7-3 게이트/상한 우회 `㉣`):** 우회 경로가 없습니다. M8 GREEN 상한만 `6,600 s`로 올리되 §7-3 개발 실행 1회 상한(`1,800 s`)·20회/60분·직전 게이트·색인/폴더/게이트 3자 번호 일치가 그대로 유지됩니다.
- **Q8 (v5에서 고친 글이 새로 만든 문제):** 있습니다. v5 보내기 전 정정(§229)에서 추가된 규칙들(`CN-B1`–`CN-B3`, `CN-IF1`–`CN-IF3`)이 v4에는 없던 `㉡` 정상 거부 위험을 새로 만들었습니다.
- **Q9 (§12 `AD1` · `AD2` · `AD3` · `AD5` 권고·단서 의견 변경 여부):** **v4와 달라진 의견 없음.** 네 항목 모두 권고안과 단서를 그대로 지지합니다(확정은 1저자 결정).

---

## 5. 주장 L1–L8 확인 표

| ID | 판정 | 무엇으로 봤는지 (근거 및 한계) |
|---|---|---|
| L1 | 확인함 | 원장 §225 표 17줄(`docs/REIL_PREREQUISITES_STATUS_20261004.md:6074–6150`), 요청서 §11 (가)·(나), `judge_model_v5.py`, `loop_v5.py`, `check_request.out.txt` 직접 대조. 17줄 전부 반영 확인. |
| L2 | 확인 못 함 | `judge_model_v5.out.txt` A·D 및 `random_runs_v5.out.txt` A의 수치는 문서와 일치하나, 기준 스크립트·`2026-12-08` 실자료 대조에서 정상 실행을 거부하는 `㉡` 반례 3건(`CN-B1`–`CN-B3`)과 `NORMAL` 77건 내 `label_error` 부재를 확인함. 모형 실행 금지 및 COBYQA 미설치로 실실행 미확인. |
| L3 | 확인함 | `loop_v5.py`와 `scripts/reil_c4_monitor.py`·`scripts/reil_c4a_run.py` 줄 단위 대조 및 `replay_v5.out.txt` 19,334 tick 일치 출력 확인. 멈춘 실행은 실제 기록 부재로 소스 정적 대조 한도(관계 28 `CN-IF3`·`t_init` `CN-IF2` 별도 기록). |
| L4 | 확인 못 함 | 1–23의 관계 21(`one_notice_a_round`)은 `w < 1.0`에 `SLACK`이 없고, 24–29의 관계 28(`back_in_time`)은 순차 `p.join`에서 `owned_alive_after == 0` 정상 실행을 거부함(`CN-IF3`). `2026-12-08` 실측치(`replay_v5.out.txt`·자체 파싱)는 대조했으나 COBYQA 원문(`main.py:1426–1427` 등)은 SciPy 미설치로 확인 못 함. |
| L5 | 확인함 | `facts_v5.out.txt`·`facts_v5_pieces.out.txt`·`FACTS_v5.json`(갈리는 사실 82·고정 113·미포함 0·조각 0·산출 크기 3)·요청서 §4-10 (라) 정적 대조 및 독립 `㉠` 감사 완료(위조 통과 반례 0건). 모형 직접 재실행은 금지 규칙에 따라 미수행. |
| L6 | 확인함 | `copies_v5.out.txt`·`COPIES_v5.json`(262 + 214 = 476 묶음)·`field_table_v5.out.txt`·`FIELD_TABLE_v5.json`(1,801 = 1,674 + 72 + 55, 까닭 7종, `'다른 항목이 본다'` 제거) 정적 대조 완료. |
| L7 | 확인함 | `judge_model_v5.py` AST(`FOLDER_REFUSE` 40 + `DIRECT_REFUSE` 49 + `MORE_REFUSE` 60 + `V5_REFUSE` 211 = 360), `against_v4.out.txt`(v4 수용 59 + 29 = 88), `judge_model_v5.out.txt` B(깨진 파일 75) 정적 대조 완료(직접 재실행 미수행). |
| L8 | 확인함 | 요청서 §6·§7-1·§8 설계 대조(거부 번호·이름 단언, `test_t05_synthetic_records_match_the_runner`, GREEN 635 전수 `setup`/`call`/`teardown` 3단계 모두 `passed`). 미구현 상태라 실행으로는 미확인. |

---

## 6. 옛 지적 닫힘 표 (요청서 §11 (가) `[A]` 항목)

| 원장 §225 표 | 옛 지적 ID | 상태 | 확인 근거 (`bms-balancing/` 기준) |
|---|---|---|---|
| 11 | `[A] CM-IF1` (깨진 unit 목록 차례) | **닫힘** | `evidence/reil_opts2_impl_request_v5_20261224/judge_model_v5.py:1203` (`per_wave` 실행 순서, `scripts/reil_c4a_run.py:1531` 일치), `invalid_two_bad_wall_times` 수용 · `broken_units_in_the_order_of_their_letters` 거부 확인. |
| 12 | `[A] CM-IF2` (`END_RECORD` 뒤 `fr2` 용량·시간 초과) | **닫힘** | `evidence/reil_opts2_impl_request_v5_20261224/judge_model_v5.py:1222–1237` (`run_a_copy`·`launcher_copy`, `scripts/reil_c4a_run.py:1921–1932`·`scripts/reil_c4_monitor.py:397–410` 일치), 정상 수용 3건(`invalid_too_large_after_the_end_record` 등) · 거부 1건 확인. |
| 13 | `[A] CM-IF3` (`stop_text` `0.0` 초 및 뺄셈 ULP) | **닫힘** | `evidence/reil_opts2_impl_request_v5_20261224/judge_model_v5.py:927–949` (`None`과 `0.0` 분리, `gap == now - valid[name]` 직접 비교), `replay_v5.out.txt` 0.1 s 격자 1,050/1,050 수용 확인. (단 `stale` 분기 `t_init` 누락은 새 조건 `CN-IF2`로 분리.) |
| 6 | `[A] CM-IF4` (승인 해시 누락 및 `FIELD_TABLE` 부정확 까닭) | **닫힘** | `evidence/reil_opts2_impl_request_v5_20261224/judge_model_v5.py:1160` (`approval_copy`) · `:1317–1378` (`same_values`: `file_copy`·`argv_copy`), `COPIES_v5.json` 476 묶음, `FIELD_TABLE_v5.json` `'다른 항목이 본다'` 제거 확인. |
| 14 | `[A] CM-N1` (`ENDED[5/6]` 2026-12-08 미관측 명시) | **닫힘** | `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v5_20261224.md:424` (`"5 와 6 의 글은 COBYQA 의 원문과만 맞춰 보았고 실제 행에서 본 적이 없다"`) 명시 확인. |

*(참고: `[C]` 표 3 `CJ-B2`, 표 4 `CM-B1`, 표 5 `CM-B2`, 표 6 `CM-B3`, 표 7 `CM-B4`, 표 8 `CM-B5`, 표 9 `CM-B6`, 표 10 `CM-IF1`, 표 14 `CM-N1`도 함께 교차 확인하여 모두 닫힘을 확인했습니다.)*

---

## 7. 새 지적 목록 (`CN-`)

### 차단 (`CN-B1`–`CN-B3`)

#### `CN-B1` [차단 · AH2 `㉡` (정상 실행 거부) · v4에 없음 (v5 신규)]
- **근거 위치:** `evidence/reil_opts2_impl_request_v5_20261224/judge_model_v5.py:1285–1314`, `evidence/reil_opts2_impl_request_v5_20261224/loop_v5.py:607–639`, `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v5_20261224.md:480–484`, `scripts/reil_c4_h.py:773–805`, `scripts/reil_c5_pilot.py:256–259`
- **내용:** `start_match` 13 `output_size ("돌아온 행의 수")`는 `LOOP.block_range`로 모든 디스크 구간과 `END_RECORD.stderr_bytes_at_end`를 동시에 만족하는 **단일 정수 `B`**를 요구합니다. `block_range` (`loop_v5.py:631–639`)는 상향 여유만 `spare`(1,024 B + `watched`)로 두고 **하향 여유가 0 B**(`high = min(high, n // least)`)이며, `grown(v)` (`loop_v5.py:613`)는 `label_error`나 `invalid:NONFINITE` 행도 정상 `1,849 B` 덩어리로 `least`에 산입합니다.
  - 실제 `2026-12-08` 수(`wave 1` 반환 3,733행 · `wave 2–12` 각 128행 · 합 5,141행 + 시작 셀 11 = 5,152, `B = 1,849 B`)에 대입하면 `wave 1`만으로 `B`가 `(1849, 1849)`로 단일 고정됩니다.
  - 따라서 ① 뒤의 128행 `rho` wave 중 **단 1행이 1 B만 적게(`1,848 B`)** 쓰면 `high = floor((128*1849 - 1)/128) = 1848 < 1849 = low`로 거부되고, ② 전체 5,141행 중 **단 1행이 `label_error`(`reil_c4_h.py:795–802`, `util.dVdQ_hc` 도중 예외) 또는 `invalid:NONFINITE`로 `0 B`**를 쓰면 마지막 `err["bytes"]` 구간 `(5151*1849, 5152, 5152, 1024)` 단독으로 `low = 1849 > high = 1848` 모순이 발생해 전체 7,040행 정상 실행이 거부됩니다. ③ 반대로 전체 5,141행에서 추가 경고가 합계 `+1,025 B`만 더 나와도 `low = 1850 > 1849 = high`로 거부됩니다. (`2026-12-08`에는 `label_error` 0건 · `invalid:NONFINITE` 0건이었고, `judge_model_v5.py` `NORMAL` 77건에도 `label_error` 0건입니다.)
- **고칠 것:** `grown(v)`에서 `label_error`·`invalid:NONFINITE` 행을 `least`에서 제외(`most`에만 포함)하고, `block_range`의 상·하한 모두에 행당/구간당 합리적 여유(예: 하향 `spare` 허용 또는 덩어리 크기 구간 `[B_lo, B_hi]` 폭 허용)를 두어 단일 행·단일 바이트 경고 편차로 정상 실행이 거부되지 않게 수정.
- **확인 방법:** `2026-12-08` 크기 정상 기록에서 (a) 1개 `label_error` 행의 stderr가 `0 B` 또는 `1,849 B`의 절반인 경우, (b) `rho` wave 1행이 `−128 B` 덜 쓴 경우를 `NORMAL`에 추가해 `start_match` 통과 확인, 동시에 반환 행 전체를 `solver_error`로 위조한 기존 거부 경우는 계속 거부됨을 확인.

#### `CN-B2` [차단 · AH2 `㉡` (정상 실행 거부) · v4에 없음 (v5 신규)]
- **근거 위치:** `evidence/reil_opts2_impl_request_v5_20261224/judge_model_v5.py:428–429`, `:452–453`, `:693–705`, `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v5_20261224.md:431`, `:1289`
- **내용:** `start_match` 6·7 `warnings_a_call` / `one_rate`에 두 가지 `㉡` 결함이 있습니다:
  1. **미검증 단일 정수 `K` 강제:** `other == 0`, `n_nonfinite == 0`, `cut == 0`인 모든 행에서 `lo = ceil(total / n_eval)`, `hi = floor(total / n_eval)`을 계산하므로, 새 반경 `r = 0.1`(unit당 고유 시작점 59 → 128)의 ~100만 회 유한 평가 중 **단 1회**라도 미개봉 `util_LFP.py`가 15개나 17개 `RuntimeWarning`을 내면 그 행 단독으로 `lo = 16 > hi = 15`가 되어 전체 7,040행 실행이 거부됩니다.
  2. **`other >= 1` 상한 산식 버그:** `judge_model_v5.py:699`는 셋 밖의 경고(`other >= 1`)가 섞인 행에서 하한은 `0`으로 풀면서도 상한은 `(total - other) // whole`을 유지합니다. 정상 평가가 16개 대신 15개 `USUAL` + 1개 기타 경고를 내 `n_eval = 100, total = 1600, other = 1`이 되면 `hi = 1599 // 100 = 15 < 16`으로 전체 실행이 거부되어 요청서 §9 (6) ⑫의 `"다른 갈래의 경고가 섞이거나 글이 잘린 행은 봐준다"`는 설명과 정면으로 모순됩니다.
- **고칠 것:** `one_rate`를 강제 거부 조건에서 내리거나(경고 구조 `warned(r)` + 평가 0회 시 `no_call_warnings` 유지, 비율 편차는 진단 기록으로 분리), 최소한 (a) `other > 0`·`overflow > 0`·`truncated > 0`일 때 상한도 `math.inf`로 열어 실제로 봐주고, (b) `r = 0.1`에서 미검증된 단일 정수 `K` 강제를 철회.
- **확인 방법:** `n_eval = 100, total = 1599` 행 및 `n_eval = 100, total = 1600, other = 1` 행을 포함한 정상 기록이 `start_match`를 통과하는지 단위 시험으로 확인.

#### `CN-B3` [차단 · AH2 `㉡` (정상 실행 거부) · v4에 없음 (v5 신규)]
- **근거 위치:** `evidence/reil_opts2_impl_request_v5_20261224/judge_model_v5.py:1268–1269`, `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v5_20261224.md:477`, `:1289`, `scripts/reil_c4a_run.py:60–63`, `:736–740`, `:1543`, `:1921–1932`, `scripts/reil_c4a_launch.py:754–771`
- **내용:** `scripts/reil_c4a_run.py:1543`·`:1921–1932`의 유효 계약은 마지막 wave 반환 시각 `t_rec0 <= D_clean`이고 기록 종료 시각 `final_snapshot <= D_rec (= D_clean + 900 s)`이면 정상 유효(`validity.valid == True`, `RUN_A.ok == True`, `META.handoff_allowed == True`)입니다. 그러나 `META.child.wait_s` (`reil_c4a_launch.py:754–771`)는 자식 기동부터 **`_finish_a()` 기록 완료 및 프로세스 종료까지**를 포함하므로 `t_a0 + wait_s = t_rec0 + (final_snapshot - t_rec0) + (boot + exit)`입니다(`2026-12-08` 실측: 기록 `2.839 s` + 기동·종료 `0.973 s` = `3.811 s`). 그럼에도 `judge_model_v5.py:1269` (`launcher_copy ("정리 마감")`)는 `dl["t_a0"] + wait <= dl["D_clean"]`을 요구해, `t_rec0`이 `(D_clean - 3.811 s, D_clean]`(기록이 더 길면 최대 `D_clean - 60 s` 이상)에 든 계약상 완전 유효한 실행을 `start_match 12 launcher_copy ("정리 마감")`에서 거부합니다. 요청서 §4-7 (`L477`)의 근거 문구(`"실행기가 정말 끝난 때는 그보다 늦을 수 없다"`) 자체가 기록 후 종료 시점(`D_rec`)을 정리 마감(`D_clean`)과 혼동한 것입니다.
- **고칠 것:** `judge_model_v5.py:1269`의 상한을 `dl["D_clean"]`이 아니라 기록 단계와 기동·종료 여유를 반영한 `dl["D_clean"] + (rows["final_snapshot"] - dl["t_rec0"]) + LEFT_OVER_S` (또는 `:1203`·`:1261`과 일관된 `dl["D_clean"] + 2 * LEFT_OVER_S` / `dl["D_rec"] + LEFT_OVER_S`)로 교정하고 §4-7 `L477` 문구도 함께 수정.
- **확인 방법:** `t_rec0 = D_clean - 1.0 s`, `final_snapshot = D_clean + 1.84 s <= D_rec`, `t_a0 + wait_s = D_clean + 2.81 s`인 유효 실행을 `NORMAL`에 추가해 통과 확인.

---

### 조건 (`CN-IF1`–`CN-IF4`)

#### `CN-IF1` [조건 · `㉡` 경계 · v4에 없음 (v5 신규)]
- **근거 위치:** `evidence/reil_opts2_impl_request_v5_20261224/judge_model_v5.py:511`, `:625–627`, `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v5_20261224.md:425`, `:1311`, `scripts/reil_c4_h.py:773–792`
- **내용:** `reil_c4_h.py:773–792`는 `_assess` 재평가 중 `util` 지역 예외를 `witness = "invalid:REEVAL_ERROR"`로 정상 기록하도록 설계되어 있으나, `judge_model_v5.py:511`은 모든 완료 행에 `reeval_error is None`을 강제합니다. 내부점에서는 `J0` 은폐(`㉠`) 방어 효과가 있으나, `told_twice` (`judge_model_v5.py:625`)가 이미 인정한 4개 하한 좌표(1–5 ULP 차)에서는 재평가 점 자체가 다르므로 예외적으로 `reeval_error`가 발생할 수 있습니다(§9 (20)도 인지).
- **고칠 것:** 최소한 4개 하한 좌표(`edge == True`)에서는 `fault_ok(r["reeval_error"], "reeval")`·`value is None`·`witness == "invalid:REEVAL_ERROR"`를 허용하고(또는 1저자 명시 수용 확인), M1 시험에 경계 케이스를 추가.
- **확인 방법:** 4개 하한 좌표에서 `invalid:REEVAL_ERROR`가 난 행을 시험에 추가해 통과, 내부점에서 위조된 `reeval_error`는 계속 거부됨을 확인.

#### `CN-IF2` [조건 · 코드 버그 (`㉡` 잠재) · v4에 없음 (v5 신규)]
- **근거 위치:** `evidence/reil_opts2_impl_request_v5_20261224/judge_model_v5.py:955–959`, `evidence/reil_opts2_impl_request_v5_20261224/loop_v5.py:894`, `scripts/reil_c4_monitor.py:249–250`
- **내용:** `reil_c4_monitor.py:249–250`은 두 `Watch`의 초기 `last_valid`를 `clock() - t0` (`t_init > 0`)로 설정합니다(실제 `2026-12-08` wave 1 실측 `rss_t_init = 0.037876 s`, `disk_t_init = 0.037882 s` — `half = 0.005 s`의 7.5배). 그런데 `judge_model_v5.py:957–959` (`stop_shown` `공백 (확인 · 표본 아님)`)는 `valid[late[1]] is None`일 때 `since = valid[late[1]] or 0.0`으로 치환해, 첫 표본이 `None`이었던 경우 `last - 0.0 - 0.005 > told`가 되어 정상 공백 중지를 거부합니다(현재 생산 `rss_fn`/`disk_fn`이 `None`을 내지 않으므로 조건으로 분류).
- **고칠 것:** 첫 표본에서 `init_t[name] = samples[key][0]["t_after"] - samples[key][0]["gap_since_valid"]`를 복원해 `valid[name] is None`일 때 `0.0` 대신 `init_t.get(name, 0.0)` 사용(`loop_v5.py:894` 동일).
- **확인 방법:** `setup = 0.038 s`, 첫 RSS 표본 `None`, 이어진 느린 디스크 표본 뒤 `메모리 공백 (확인 · 표본 아님)`으로 멈춘 기록을 `stop_text` 단위 시험에 추가해 통과 확인.

#### `CN-IF3` [조건 · `㉡` 경계 및 L4 정합성 · v4에 없음 (v5 신규)]
- **근거 위치:** `evidence/reil_opts2_impl_request_v5_20261224/loop_v5.py:785–798` (관계 28), `:836–845` (관계 21), `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v5_20261224.md:851–860`, `scripts/reil_c4_monitor.py:345–364`
- **내용:** (1) 관계 28(`back_in_time`)은 `t_return - t0 - t_stop < least_wait(ln, owned_alive_after + 1)`을 요구하나, `reil_c4_monitor.py:354–360`의 `p.kill(); p.join(5)` 및 비중지 `p.join(20)`은 작업자 4명에 대해 **순차 실행**이고 `drain(0.1)`도 0.1 s 이상 걸리므로, 작업자 2명이 종료에 각 3 s(중지 wave: `20 + 3 + 3 + 0.1 = 26.1 s >= 25.1 s`) 또는 각 11 s(비중지 wave: `11 + 11 + 0.1 = 22.1 s >= 20.1 s`) 걸려 모두 정상 종료(`owned_alive_after == 0`)해도 거부됩니다. (2) L4가 '어떤 실행에서도 지킴'으로 분류한 관계 21(`one_notice_a_round`, `loop_v5.py:840`)의 `w < 1.0`에는 `SLACK`이 없어 `q.get(timeout=1.0)`이 Linux `poll` 반올림 등으로 sub-ms 일찍 `Empty`를 반환하면(특히 0번째 바퀴) 통지 없는 바퀴를 읽은 바퀴로 오계산합니다.
- **고칠 것:** 관계 28의 상한을 순차 `join` 최대치(또는 `grace + 5 * n_workers + drain` 여유)로 넓히고, 관계 21의 `w < 1.0`에 `1.0 - 0.01`(또는 `1.0 - SLACK`) 여유를 주며 §4-11/L4 서술을 정합화.
- **확인 방법:** 작업자 2명이 `SIGTERM` 무시 후 `SIGKILL` 3 s 만에 종료(`owned_alive_after == 0`, `back_dt = 26.1 s`)하는 정상 기록과 `w = 0.9999 s` `Empty` 바퀴 기록을 단위 시험으로 확인.

#### `CN-IF4` [조건 · `㉢` 시험 커버리지 보강 · v4에 없음 (v5 신규)]
- **근거 위치:** `evidence/reil_opts2_impl_request_v5_20261224/judge_model_v5.py:514`, `:517`, `:2617–2705`, `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v5_20261224.md:970–1060`
- **내용:** `judge_model_v5.py`가 `label_error` 행을 명시적으로 허용(`:514`, `:517`, `:573`)함에도 `NORMAL` 77건에 `label_error` 기록이 단 1건도 없어, `CN-B1`에서 드러난 `label_error` + `output_size` 상호작용이 시험으로 전혀 검증되지 못했습니다.
- **고칠 것:** M1 `test_reil_c4a_opts2.py`의 정상 기록 목록에 `label_error` 행이 포함된 정상 기록(및 `CN-B1`–`CN-B3` 수정 후 경계 기록)을 추가.
- **확인 방법:** 새 `label_error` 정상 기록이 `start_match`·`options_binding` 모두 통과함을 M8 GREEN에서 확인.

---

### 비차단 (`CN-N1`–`CN-N2`)

- **`CN-N1` (비차단 · 관찰 사항 · v5 신규):** `start_match` 7 `twin_rows ("다른 시작점의 같은 점")` (`judge_model_v5.py:581–586`, `SAME_ENDS = 8`). `2026-12-08` 실자료 5,141행 분석 결과 꼭짓점 제외·서로 다른 `x_base` 간 `tol <= 1e-12` 충돌은 0건(`tol = 1e-9` 최대 4행, `1e-7` 최대 7행)으로 경험적 근거가 탄탄해 차단이 아닙니다. 다만 `cornered(r)`는 4개 이상 활성 제약만 제외하므로 3개 경계 모서리의 이산 꺾임 등에서 `r = 0.1`에 8행 이상 비트 일치할 이론적 여지만 인지해 두면 됩니다(실행 후 거부 시 §9 (6) 절차로 기록 확인 가능).
- **`CN-N2` (비차단 · 사소한 정합 · v5 신규):** `judge_model_v5.py:514`는 `"label_error" not in r`일 때도 `n_out_PE == "미확인"`을 거부하지 않습니다(`reeval_error`·비유한 `x`가 금지된 현 규칙에서는 도달 불가). 필요 시 `"미확인" in (r["n_out_PE"], r["n_out_NE"])`가 `label_error` 존재와 동치임을 명시해도 됩니다.

---

## 8. 반례 표 (정상인데 거부되는 기록 — 재현 가능 명세)

| 지적 ID | 유형 | 바탕 기록 | 파일 | 칸 | 바꾼 값 | 현재 모형 결과 (예상) |
|---|---|---|---|---|---|---|
| `CN-B1` (a) | `㉡` (차단) | `full_20261208` (77 unit · 7,040행) | `STORE_A.json`, `ROWS_A.json`, `END_RECORD.json`, `OPERATION.json`, `RESOURCES.json`, `RUN_A`, `META`, `07_phase_a.stderr.log` | wave 2(`rho\|A0\|0`) 1행에 `label_error` 추가 및 해당 1행 `_assess` stderr 기여분 `−128 B`(또는 `−1 B`) 축소 | wave 2 `p6.new`·이후 표본·`stderr_bytes_at_end.bytes`·`output_bytes_after`·`check4.bytes`·`stderr` 크기를 일관되게 `−128 B`(또는 `−1 B`) 축소 | `start_match` 13 `output_size ("돌아온 행의 수")` 거부 (`wave 1`이 `low=1849` 고정, `wave 2`가 `high=1848` 산출 → `block_range is None`) |
| `CN-B1` (b) | `㉡` (차단) | `full_20261208` (77 unit · 7,040행) | `END_RECORD.json`, `OPERATION.json`, `RESOURCES.json`, `RUN_A`, `META`, `07_phase_a.stderr.log` | wave 1 반환 1행이 `label_error`/`invalid:NONFINITE`로 `_assess` stderr `0 B` 출력 | `wave 1` `p6.new`·`stderr_bytes_at_end.bytes`(`9,524,199 B`) 및 이후 크기 일관되게 `−1,849 B` | `start_match` 13 `output_size ("돌아온 행의 수")` 거부 (`err` 단일 구간만으로 `low=1849 > high=1848`) |
| `CN-B2` (a) | `㉡` (차단) | `complete` | `STORE_A.json`, `ROWS_A.json`, `WARNINGS.json` | 첫 `COMPLETED` 행(`n_eval=100`, `n_nonfinite=0`)의 `warnings_n_total` (및 `WARNINGS.n_total_sum`) | `1600 → 1599` (100회 중 1회만 경고 15개) | `start_match` 6 `row_type ("경고와 평가 수")` 거부 (`warnings_a_call = (16, 15)` 자체 모순) |
| `CN-B2` (b) | `㉡` (차단) | `complete` | `STORE_A.json`, `ROWS_A.json`, `WARNINGS.json` | 첫 `COMPLETED` 행(`n_eval=100`, `n_nonfinite=0`)의 `warnings` · `warnings_n_distinct` · `warnings_n_total` (및 `WARNINGS`) | `warnings`에 비-`USUAL` 경고 1종 추가(`other=1`, `distinct=4`), `warnings_n_total=1600` 유지 | `start_match` 6 `row_type ("경고와 평가 수")` 거부 (`(0, 15)` vs 타 행 `(16, 16)`) |
| `CN-B3` | `㉡` (차단) | `complete` (또는 마감 정지 뒤 유효 인계 실행) | `END_RECORD.json`, `HEADER.json`, `OPERATION.json`, `RUN_A`, `META` (시각 사본 일관 이동) | `deadlines.t_rec0`, `RUN_A.record.final_snapshot`, `META.child.wait_s` | `t_rec0 = D_clean - 1.0 s` (유효), `final_snapshot = t_rec0 + 2.839 s = D_clean + 1.839 s <= D_rec`, `wait_s = (final_snapshot - t_a0) + 0.973 s` (`t_a0 + wait_s = D_clean + 2.812 s > D_clean`) | `start_match` 12 `launcher_copy ("정리 마감")` 거부 (`t_a0 + wait_s > D_clean`) |
| `CN-IF2` | `㉡` (조건) | `memory_gap_during_a_disk_sample` | `SUPERVISOR_A.jsonl`, `OPERATION.json`, `RESOURCES.json`, `END_RECORD.json`, `RULE_A.json`, `RUN_A`, `META` | wave 1 `setup(t_init)=0.037876 s`, 0번 RSS `value=None` (`t_after=0.10`, `gap=0.062124`), 0번 디스크 `t_after=5.101`, `global_stop` | `"메모리 공백 (확인 · 표본 아님) — 마지막 유효 표본 뒤 5.06 s > 5.0 s"` (`5.102 - 0.037876 = 5.064`) | `start_match` 9 `stop_text ("감시")` 거부 (`since=0.0` 대입으로 `5.096 > 5.06`) |
| `CN-IF3` | `㉡` (조건) | `memory_stop` (또는 `complete`) | `SUPERVISOR_A.jsonl`, `OPERATION.json`, `END_RECORD.json`, `RUN_A`, `META` | `t_return` (및 이후 시각 일관 이동), `owned_alive_after = 0` | 작업자 2명이 `SIGTERM` 무시(`20 s`) 후 `SIGKILL` 3 s씩 종료 + `drain(0.1)` → `t_return - t0 - t_stop = 26.1 s`, `exitcodes` 두 작업자 `-9`, `owned_alive_after = 0` | `start_match` 13 `loop_relation ("돌아온 때의 위쪽 끝")` 거부 (`26.1 >= 25.1 = least_wait(ln, 1)`) |

---

## 9. 비승인 고지

본 리뷰는 `REIL-COBYQA-OPTS-IMPL-v5` 구현 요청서의 **독립 정적 검토**입니다. 본 문서의 어떠한 내용도 구현, 시험, `emit` / `check`, 재구축 환경 사용, 최종 봉인, 자료 복원, Phase A v2, C4-A, C4-B, `util_LFP.py` 열람, 또는 COMSOL 실행의 승인으로 해석될 수 없습니다.
