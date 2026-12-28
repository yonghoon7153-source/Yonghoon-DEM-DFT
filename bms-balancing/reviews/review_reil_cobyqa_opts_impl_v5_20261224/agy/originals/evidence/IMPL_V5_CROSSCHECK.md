# IMPL v5 정적 교차 검증 근거 (`evidence/IMPL_V5_CROSSCHECK.md`)

> 순수 Python 표준 라이브러리 읽기 전용 스크립트로 커밋 `16700431a0f5df76b97e0cdc84eb2d20a2e8dd48` (트리 `ddafa877b0084723fd1a218dce089021487861ad`) 추출본만 정적 분석한 결과입니다. 저장소 스크립트·시험·근거 도구 실행/import 0회, `LFP_Data.xlsx` · `util_LFP.py` · `07_phase_a.stderr.log` 본문 미개봉.

## 1. 대상 식별 및 오프라인 번들 Merkle 검증

- 커밋: `16700431a0f5df76b97e0cdc84eb2d20a2e8dd48` (부모 `685ec0a2ef2a0efb6c8ce8ad1387c04109b6dc6e`)
- 루트 트리: `ddafa877b0084723fd1a218dce089021487861ad` (로컬 git 객체와 오프라인 번들 `MANIFEST.json` 4단계 Merkle 검사 일치: 트리 30개 · 파일 226개 · 오류 0건)
- 주 요청서 `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v5_20261224.md`: `347,903 B`, `1,461`줄, SHA-256 `e4dac2af9c7d8cc7b24ab462d0e3968060f20adb7a1fb382d0496cf3b02ba917`
- `evidence/reil_opts2_impl_request_v5_20261224/` 29개 파일:
  - `FIELD_TABLE_v5.json`: 본다 `1,674` · 일부만 본다 `72` · 보지 않는다 `4` 묶음(`55` 칸) · 까닭 `7`종 (`'다른 항목이 본다'` 0건)
  - `COPIES_v5.json`: 자리 `565` · 묶음 `262` · 우연히 같기 쉬운 값의 묶음 `214` (합 `476`)
  - `FACTS_v5.json`: 갈리는 사실 `82` · 고정한 사실 `113` · 사실에 들지 않은 칸 `0` · 맞춘 칸 `36`
  - `judge_model_v5.py` AST 항목 수: `NORMAL` `77` (라인 `2617`) · `FOLDER_REFUSE` `40` (`2943`) · `DIRECT_REFUSE` `49` (`3117`) · `MORE_REFUSE` `60` (`3301`) · `V5_REFUSE` `211` (`4102`, 합 `360`)

## 2. `2026-12-08` 실자료 정적 감사 결과

### 2.1 시각 · `D_clean` / `D_rec` / `wait_s` (`CN-B3` 근거)

| 항목 | `2026-12-08` 실측값 | 출처 |
|---|---|---|
| `t_a0` / `t_run0` / `prepare_elapsed_s` | `517.162161 s` / `532.013733 s` / `14.851316 s` (차 `0.000256 s`) | `END_RECORD.json`, `HEADER.json` |
| `D_meas` / `D_clean` / `D_rec` | `26332.013733 s` / `26932.013733 s` / `27832.013733 s` | `END_RECORD.json` (`reil_c4a_run.py:736–740`) |
| 마지막 `t_return` / `t_rec0` / `final_snapshot` | `1556.961691 s` / `1556.971792 s` / `1559.810431 s` | `SUPERVISOR_A.jsonl`, `END_RECORD.json`, `07_phase_a.stdout.log` |
| 기록 소요 (`final_snapshot - t_rec0`) | `2.838639 s` (`final_snapshot - came_back = 2.848739 s`) | 위 차이 |
| `wait_s` / 기동·종료 (`wait_s - (final_snapshot - t_a0)`) | `1043.621000 s` / `0.972730 s` | `07_phase_a.meta.json` (`reil_c4a_launch.py:754–771`) |
| `wait_s - (t_rec0 - t_a0)` (기록 + 기동·종료) | **`3.811369 s`** | 위 합 |

- `scripts/reil_c4a_run.py:1543`은 `t_rec0 <= D_clean`으로 유효성을 판정하고, `_finish_a()` (`:1850–1932`)는 `final_snapshot <= D_rec (= D_clean + 900 s)` 안에서 기록을 마칩니다.
- 따라서 `t_rec0 = D_clean - 1.0 s`인 완전 유효 실행도 `2026-12-08`과 동일한 기록·종료 시간(`3.811 s`)만 걸리면 `t_a0 + wait_s = D_clean + 2.811 s > D_clean`이 되어 `judge_model_v5.py:1269`에서 거부됩니다.

### 2.2 `output_size` / `block_range` 민감도 (`CN-B1` 근거)

- `2026-12-08` 실제 `STORE_A.json`: `7,040`행 = `converged` `5,141` + `solver_error` `1,899` (`label_error` `0`, `reeval_error` `0`, `n_nonfinite > 0` `0`).
  - wave 1 반환 행 `3,733`, wave 2–12 반환 행 각 `128`, 합 `5,141` + 시작 셀 `11` = `5,152`.
  - `END_RECORD.stderr_bytes_at_end.bytes = 9,526,048 B` (`07_phase_a.stderr.log` 파일 `stat` 크기 동일) → `9,526,048 / 5,152 = 1,849.0 B` 정확 일치.
  - wave 2–12의 `p6.new - first_new`는 `236,672 = 128 × 1,849 B`.
- `loop_v5.py:631–639` `block_range` 수식에 `2026-12-08` 규모(`w1 = 3,733`, `w2 = 128`, `err = 5,152`, `B = 1,849`, `spare_wave = 2,538`, `spare_err = 1,024`) 대입 결과:
  - 기준 (전 행 동일 `1,849 B`): `block_range = (1849, 1849)`
  - wave 2 `delta = -1 B` (1행만 `1,848 B`): **`None` (거부)** — `high = floor(236671 / 128) = 1848 < 1849 = low`
  - wave 2 `delta = -128 B` (1행만 `1,721 B`): **`None` (거부)**
  - wave 1 중 1행이 `0 B` 출력 (`label_error` 또는 `invalid:NONFINITE`): **`None` (거부)** — `err` 단일 구간만으로 `low = ceil((9524199 - 1024) / 5152) = 1849 > 1848 = floor(9524199 / 5152) = high`
  - wave 2 중 1행이 `+1,849 B` 추가 출력: **`None` (거부)** — `err` 구간 `low = 1850 > 1849 = high`

### 2.3 `warnings_a_call` / `one_rate` (`CN-B2` 근거)

- `2026-12-08` `STORE_A.json`: `7,040`행 전체가 `(quot=16, rem=0, nonfinite=0)`(평가 998,046회 모두 16개). 그러나 이는 `r = 1.0` 실측치일 뿐 `util_LFP.py` 코드 증명이 없으며 `r = 0.1`에서 미검증.
- `judge_model_v5.py:693–705` 산식 검증:
  - 100회 평가 행 중 1회만 15개 경고(`total = 1599, other = 0`): `lo = ceil(1599/100) = 16`, `hi = floor(1599/100) = 15` → `one_rate = False`.
  - 기타 경고 1종 혼합(`n_eval = 100, total = 1600, other = 1`): `lo = 0`, `hi = (1600 - 1) // 100 = 15` → 타 정상 행 `(16, 16)`과 결합 시 `max(lo) = 16 > min(hi) = 15` → `one_rate = False`.

### 2.4 `twin_rows` (`SAME_ENDS = 8`) 및 `A1` vs `A2` `solver_error` 검증 (`CN-N1` 근거)

- `2026-12-08` `STORE_A.json` 55 unit × 128행(`5,141` 반환 행)에서 `r = 1.0` 예측 `x_base` 기준:
  - 같은 `x_base` 비트 일치 군집: `4,264`행
  - 서로 다른 `x_base` 비트 일치(꼭짓점 `n_act >= 4`): `0`행
  - 서로 다른 `x_base` 비트 일치(비꼭짓점 `n_act < 4`): **`0`행 / `0` unit**
  - 서로 다른 `x_base` 비꼭짓점 거리 분포: `tol = 1e-12` 최대 `0`행(0 unit) · `tol = 1e-9` 최대 `4`행(`J_D|A0|6`, 0 unit `>= 8`) · `tol = 1e-7` 최대 `7`행(`J_V|A0|0`, 0 unit `>= 8`) · `tol = 1e-6` 2 unit `>= 8`(`J_D|A0|0` 10, `J_V|A0|0` 9 — `final_tr_radius = 1e-6` 수준).
- `(row, BOX_OF[region], run_id)` 2,816 묶음에서 `n_eval <= 9` 조기 `solver_error` 불일치: **`0`건** (`1,899`건 중 `1,892`건이 `n_eval <= 9`이고 `A1`/`A2` 및 `J_V`/`J_D`/`rho` 간 모두 일치).

### 2.5 `SUPERVISOR_A.jsonl` `Watch` `t_init` · `StopRule_A` 지연 · 관계 21/28 (`CN-IF2` · `CN-IF3` 근거)

- `2026-12-08` wave 1: `rss_t_init = 0.037876 s`, `disk_t_init = 0.037882 s` (`half = 0.005 s`의 7.5배; wave 2–12는 `0.0006–0.0016 s`).
  - `judge_model_v5.py:957–959`에 `t_init = 0.037876`, `last = 5.101`, `told = 5.06` (`5.102 - 0.037876 = 5.064`) 대입 시 `since = 0.0` → `lhs = 5.096 > 5.06` → **거부**. `init_t` 복원 시 `lhs = 5.058 <= 5.06` → **통과**.
- `2026-12-08` wave 1 비디스크 바퀴(`tick -> next rss.t_before`, 14,860회): 후반(`done >= 5,000`, 1,672회) `min = 17.99 ms`, `median = 27.82 ms`; 전체 12 wave 중 `0.99 <= w < 1.0`은 wave 1 round `10529`(`w = 0.999693 s`, 직후 task `3690` 완료로 정상 `returned` 통지 확인). 관계 21(`loop_v5.py:840`)의 `w < 1.0`은 `SLACK` 누락 상태.
- `scripts/reil_c4_monitor.py:345–364`의 순차 `p.join(5)` / `p.join(grace)` + `drain(0.1)`은 `owned_alive_after == 0`이어도 2개 작업자가 각 3 s(중지 wave `26.1 s >= 25.1 s`) 또는 각 11 s(비중지 wave `22.1 s >= 20.1 s`) 걸려 종료 시 관계 28(`loop_v5.py:796`)에서 거부됨.
