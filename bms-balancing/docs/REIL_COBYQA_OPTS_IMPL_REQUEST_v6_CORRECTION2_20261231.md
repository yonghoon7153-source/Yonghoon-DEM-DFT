# REIL COBYQA 옵션 v2 구현 요청서 v6 — 정정 기록 2 (2026-12-31)

원장 §240 (발견과 질문 `AM1`) · §241 (1저자 결정 "권고대로 정정 후 진행"). 요청서 v6 (`REIL_COBYQA_OPTS_IMPL_REQUEST_v6_20261228.md`) 과 그 정정 기록
(`REIL_COBYQA_OPTS_IMPL_REQUEST_v6_CORRECTION_20261230.md` · 아래에서 "정정 기록 1") 의 바이트는 그대로 둔다. 여기 적은 자리에서만 이 글이 그 둘에 앞선다. 줄 번호는 `요청서 :N` · `정정 1 :N` 으로 적는다.

**한 문장으로:** 등록한 정상 기록 196 가운데 하나가 실제 실행기가 쓰는 것과 달라, 판정 규칙 하나를 실행기에 맞추고 그 기록을 무효인 실행으로 옮긴다. 등록한 답은 하나도 바뀌지 않고, 등록한 수 가운데 바뀌는 것은 '유효 175 · 무효 21' → **'유효 174 · 무효 22'** 하나다 (등록하지 않은 셈 셋이 함께 바뀐 것은 §4).

## 1. 무엇이 틀렸나

작업의 끝 통지를 큐가 잃고 그 wave 가 중지 없이 끝난 실행이다. 등록 이름은 `finished_notice_lost_in_the_queue` 였다.

| 누가 | 하는 일 | 줄 |
|---|---|---|
| 감시 | 시작 통지는 왔고 끝 통지가 없는 작업을 `STARTED_INTERRUPTED` 로 적고, 중단 사유에 전역 중지의 까닭을 그대로 넣는다. 중지가 없었으므로 사유는 비어 있다 (`None`) | `scripts/reil_c4_monitor.py:202–205` |
| 실행기 | 사유가 비어 있지 않은 글이 아니면 그 행을 구조적 행 오류로 센다 | `scripts/reil_c4a_run.py:1415–1417` |
| 실행기 | 그런 unit 이 하나라도 있으면 실행 전체가 무효이고 인계는 0 이다 | `scripts/reil_c4a_run.py:1427` · `:1530–1533` |
| 모형 | 끝내지 못한 행을 모두 '정당한 미완' 으로 세어, 그 실행을 유효하다고 적고 unit 아홉을 넘긴다고 적었다 | 정정 1 의 `judge_model_v6.py:1515–1519` · `:2536–2539` · `:2689` |

시작 통지까지 함께 잃은 작업은 다르다. 감시가 `NOT_STARTED` 와 '작업자가 끝난 뒤 남은 작업' 이라는 사유를 적으므로 (`scripts/reil_c4_monitor.py:210–211`) 그 실행은 유효할 수 있다. 등록 기록 `both_notices_of_a_task_lost_in_the_queue` 가 그것이고 바뀌지 않는다.

**어떻게 찾았나.** 시험 `test_t05_synthetic_records_match_the_runner` 가 보라고 한 것을, 시험을 고정하기 전에 옛 실행기로 미리 돌려 보았다 (개발 실행 02 · 05 · 06 — `evidence/reil_opts2_impl_20261223/m1/README.txt`). 정상 기록 196 가운데 195 는 2b 가 더하는 칸을 빼고 글자까지 같았고, 다른 것은 이 하나였다.

**영향.** 거짓 기록을 받아 주던 자리는 아니다. 그 기록의 답은 보류였다 (4 `missing_stop` · 13 '빠진 통지'). 다만 정정 전의 규칙은, 그런 실행이 정말로 났을 때 실행기가 바르게 적은 기록을 11 `integrity_copy` 에서 거부한다. 그 실행은 무효라 판정은 어느 쪽이든 `STOP` 이다.

## 2. 고친 것

| | 정정 1 까지 | 지금 |
|---|---|---|
| 판정 규칙 11 `integrity_copy` (행에서 다시 세는 것) | 완료 행의 오류만 센다. 끝내지 못한 행은 모두 정당한 미완이다 | 끝내지 못한 행도, **중단 사유가 비어 있지 않은 글이 아니면 오류**로 센다. 오류의 글은 실행기의 것 그대로다 (`<상태> 의 interrupt_reason <값>`). 그런 행은 정당한 미완에서 뺀다 |
| 정상 기록 하나 | `finished_notice_lost_in_the_queue` — 유효 · 인계 9 | **`invalid_finished_notice_lost_in_the_queue`** — 무효 (`ROW_INTEGRITY_A — 구조적 행 오류가 있는 run unit ['rho\|A0\|2'] (전체 1)`) · 인계 0. 답은 그대로 보류다 |
| 그것을 바탕으로 쓰는 경우 다섯 | 바탕의 이름이 앞의 것 | 바탕의 이름만 바뀐다. 답은 그대로다: `time_spent_in_a_lost_task_changed` · `more_evaluations_than_maxfev_in_a_lost_task` · `unknown_row_state_in_a_wave_that_ended` · `lost_row_without_a_start_time` · `exclusion_reason_in_a_wave_that_ended_reworded` |

고친 기록은 실행기가 그때 실제로 쓴 기록 넷 (`evidence/reil_opts2_impl_20261223/dev/05/t2_points/`) 과, 2b 가 더하는 칸을 빼고 글자까지 같다.

## 3. 고쳐 읽는 자리

| 자리 | 지금 글 | 이렇게 읽는다 |
|---|---|---|
| 정정 1 :123 | 유효한 실행 175 · 유효하지 않지만 앞뒤가 맞는 것 21 | 유효한 실행 **174** · 유효하지 않지만 앞뒤가 맞는 것 **22** |
| 정정 1 :290 · 요청서 :1294 (`test_t05_synthetic_records_match_the_runner`) | `valid` 175 / `invalid` 21 | `valid` **174** / `invalid` **22** |
| 요청서 :429 (4 `missing_stop` 의 끝) | "작업이 끝났다는 통지를 큐가 잃으면 … 중지 없이 끝나고, 그 실행은 유효할 수 있다" | 그 실행이 유효할 수 있는 것은 **시작 통지까지 함께 잃었을 때**다. 끝 통지만 잃으면 실행기가 무효로 적는다. 이 확인의 답은 그대로 보류다 — 앞의 경우가 남아 있다 |
| 요청서 :501 (11 `integrity_copy`) | "오류마다의 글도 행에서 다시 만든 것과 같고 (`_completed_errors` :1327)" | "… (`_completed_errors` :1327 · 끝내지 못한 행에 사유가 없는 것은 :1415–1417)" |
| 요청서 :1573 ('큐가 잃은 통지' 의 둘째 이름) | `finished_notice_lost_in_the_queue` (작업의 끝 — 그 행은 하던 것으로 남는다) | `invalid_finished_notice_lost_in_the_queue` (작업의 끝 — 그 행은 하던 것으로 남고 중단 사유가 비어, 실행기가 그 실행을 무효로 적는다). 유효하지 않지만 앞뒤가 맞는 것으로 센다. :1564 의 '열여덟' 은 v5 까지 있던 것의 목록이라 그대로 둔다 |
| 요청서 :1739 (§9 의 6 나 ③) | "끝만 잃으면 감시는 그 행을 하던 것으로 적은 채 중지 없이 끝난다" | 그대로이고, 그 실행은 실행기가 무효로 적는다. 그래서 '유효한 실행도 보류가 될 수 있는 자리' 에는 들지 않는다 |
| 정정 1 §8 의 파일 · 요청서 §2 의 근거 파일 | 시험이 맞추는 sha256 은 정정 1 의 근거 폴더의 것 | 시험은 **이 기록의 근거 폴더** 의 파일을 쓴다 (§5 의 표) |

## 4. 바뀌지 않은 것 (다시 계산한 것)

모두 새 폴더에서 다시 계산했다. 정정 1 의 §4 표에 있는 수는 '유효 175 · 무효 21' 하나 말고는 모두 그대로다. 시험이 맞추는 표 넷도 바이트까지 같다. 앞의 출력과 다른 줄은 아래가 전부다.

| 다시 계산한 것 | 출력에서 다른 줄 / 모든 줄 | 시험이 쓰는 표 | 다른 까닭 |
|---|---|---|---|
| 등록한 기록 모두의 답 (`judge_model_v6.out.txt`) | 1 / 1179 | — | 기록의 이름 하나 — 답은 그대로다 |
| 확인의 표 (`checks_table_v6.out.txt`) | 0 / 313 | `CHECKS_v6.json` 같은 바이트 | — |
| 칸을 하나씩 바꾼 표 (`field_table_v6.out.txt`) | 0 / 120 | `FIELD_TABLE_v6.json` 같은 바이트 | — |
| 확인을 하나씩 뺀 판정기 (`field_table_v6_checks.out.txt`) | 0 / 29 | — | — |
| 실제 기록의 칸과 견줌 (`field_table_v6_shape.out.txt`) | 0 / 8 | — | — |
| 두 곳에 적힌 값의 한 자리만 바꾼 표 (`copies_v6.out.txt`) | 5 / 60 | `COPIES_v6.json` 같은 바이트 | 보류가 되는 정상 기록에만 있는 묶음의 수와 그 목록 (아래) |
| 여러 곳에 적힌 사실의 일부만 바꾼 표 (`facts_v6.out.txt`) | 0 / 249 | `FACTS_v6.json` 같은 바이트 | — |
| 그 사실의 자리를 일부만 바꿔도 받는 조각 (`facts_v6_pieces.out.txt`) | 4 / 209 | — | 찾으면서 판정한 기록의 수 넷 (아래) — 조각은 그대로 0 |
| 2026-12-08 의 규칙 기록 (`replay_v6.out.txt`) | 0 / 59 | — | — |
| 최적화기가 점을 거르고 고르는 식 (`filter_v6.out.txt`) | 0 / 330 | — | — |
| 무작위 정상 실행과 그 변조 (`random_runs_v6.out.txt`) | 1 / 70 | — | 무작위로 지은 실행의 구성을 센 줄 하나 (아래) |
| 경우마다 바탕과 바뀐 칸 (`cases_v6.out.txt`) | 11 / 2241 | — | 바탕의 이름 다섯과, 그 기록에서 거짓이 되는 옛 항목의 목록 여섯 줄 |

**함께 바뀐 셈 셋.** 답도 아니고 정정 1 의 §4 표에 있는 수도 아니지만, §241 에 적히지 않은 것이라 여기 따로 적는다. 판정기와 시험은 이 수들을 쓰지 않는다.

| 셈 | 앞 | 지금 | 까닭 | 문서의 자리 |
|---|---|---|---|---|
| 사본 표의 첫 줄 — 보류가 되는 정상 기록에만 있어서 세기만 한 묶음 (어려운 값 · 쉬운 값) | 19 · 10 | **20 · 12** | 고친 기록이 이제 행 오류와 '무효' 를 적으므로 그 작업 번호와 거짓 표지가 새 묶음이 됐다 | 요청서 :716 의 '앞의 것 22 · 뒤의 것 12' — 정정 1 의 §4 끝이 '새 폴더의 출력에서 다시 읽는다' 고 한 자리다 |
| 무작위 정상 실행 600 에 섞인 것 — 인계할 unit 이 없는 실행 · 끝 기록을 쓴 뒤에 무효가 된 실행 | 235 · 26 | **237 · 25** | 끝 통지만 잃은 실행이 이제 무효로 지어지고 인계가 0 이다. 600 의 답은 받음 520 · 보류 80 그대로다 | 없음 (출력에만 있다) |
| 한 사실의 자리를 일부만 바꿔도 받는 조각을 찾으면서 판정한 기록 (갈리는 사실 86) | 72,831 | **72,924** | 끝난 행과 끝내지 못한 행이 갈리는 사실 셋에서, 새 규칙도 걸리므로 찾아가는 길이 달라졌다. 찾은 조각은 그대로 0 이다 | 요청서 :206 의 '판정한 기록 87,086' — 정정 1 의 §4 끝이 '새 폴더의 출력에서 다시 읽는다' 고 한 자리다 |

**승인받은 것 가운데 그대로인 것:** 시험의 이름 (함수 57 · 226 · 642) · 실제 COBYQA 의 상한 371 · 정정 1 의 규칙 R1 – R11 과 그 답 · M8 의 상한 15,000 s (더해진 기록이 없어 시간은 다시 재지 않았다) · 정정 기록 1 의 나머지 모두.

## 5. 근거

`evidence/reil_opts2_impl_correction2_v6_20261231/` — 시스템 파이썬과 표준 라이브러리로, 커밋된 파일만 읽었다. 저장소 코드 · 시험 · 재구축 환경의 파이썬은 부르지 않았다. 도구 아홉은 정정 1 의 폴더와 바이트까지 같고, 바뀐 것은 모형 `judge_model_v6.py` 하나다.
바뀐 자리는 `edits2_v6.py` 가 정본이다 — 앞 폴더의 파일에 거기 적힌 바꾸기를 넣으면 이 폴더의 파일이 바이트까지 나온다.

| 파일 | 크기 | sha256 |
|---|---|---|
| `CHECKS_v6.json` | 203,040 | `265c61e011129f7bb018450244f5e25ed6c0ff756bde7d4dab711abc514e5c7e` |
| `COPIES_v6.json` | 533,408 | `fb4517c8f3cc670e146dde01f796cd3afa5529903774d81d31d686e3a926ffae` |
| `FACTS_v6.json` | 313,124 | `b01555bab5d08db1f810188bc9a93b3e5df524e15e16297781b1696ad8bf1608` |
| `FIELD_TABLE_v6.json` | 461,024 | `d4377605770d7f32779a4e9814fad16861e48d90d3c791eee97634d1b234d2d8` |
| `README.txt` | 2,364 | `ddfb617a8c9bdc9e86f12ff25a8856868a620cd53fda6de5fe63a22c03fc2ef7` |
| `cases_v6.out.txt` | 262,817 | `475fc534b67cfd6c74c4b9895a068b3f26d6074f4da30e6ac5ae36ec408c8ec7` |
| `cases_v6.py` | 9,836 | `fa2d775052254561346de3ec20f973dd3aaa594815b39290ac2c6bc28e83731f` |
| `check_correction2.py` | 8,873 | `6d598946388ada4c0a2c02abdc8343ba5c9c7c021449d5471de4b868539a2ef1` |
| `checks_table_v6.out.txt` | 69,797 | `7bc9a69a4673dba0fe56b2768d2b3f09bc5bbc1d4e8608ed341dbc1310cb85e2` |
| `checks_table_v6.py` | 94,922 | `dd7a885c391cb922296501d85badac7b400d7e6764928bc333d81c17ac1ac7a8` |
| `copies_v6.out.txt` | 14,888 | `6bd65b6f0a04f8b8782fed60a8c5699d1c70fe457275cfd6c55bd24591518421` |
| `copies_v6.py` | 18,101 | `86c2f22f8006ed289a8853e760d8ad91b7d2c1edb1a20b873bd501a315420ba9` |
| `difference_v6.out.txt` | 4,033 | `09bbfc4c11983bf6a714453d8aa1280c72ff94ce7c559187f74ca7f02f82546b` |
| `difference_v6.py` | 4,537 | `5ef6be7e48a885a0c375512c4d57e60182ce76371add1711543fab704bfa65fd` |
| `edits2_v6.out.txt` | 2,103 | `06d57dd4b46d7b16d5a0ecc3d80f3b262e6bf84b1222ec673a8264e7c60ada0a` |
| `edits2_v6.py` | 4,879 | `34bb0d191e2c381146346715b4857286031e292e7554c72d9ad3d9842f1dd5c3` |
| `facts_v6.out.txt` | 42,478 | `9044009e01ac85e7c4ad3be1ca162bcdab6d512922151b3e639417ef0ad1ace0` |
| `facts_v6.py` | 89,402 | `14a3e1ab44203819e593faedead7e577990133ee3c6d26ef2f9e85a642076cc7` |
| `facts_v6_pieces.out.txt` | 20,864 | `b63a723f41ea42781b82f67571ad4d4f26aabcdbb47bb063c527ce1b163e2d5d` |
| `field_table_v6.out.txt` | 29,529 | `bf141afd8cf8dcb3b5c01f2973b3fcaad32793edd226b361fd54f1cde15809e4` |
| `field_table_v6.py` | 49,198 | `4d25f267e2a0b5c165d053f3e783faaa8a470d9149b5ee8e4d5eed8febb4fc4b` |
| `field_table_v6_checks.out.txt` | 5,400 | `b3778ff7588ee621c882b3ee4ae19124d54dade672ee669b7665186a0dedc2f1` |
| `field_table_v6_shape.out.txt` | 2,727 | `794844f2fad8c1c4145907ecaf68784f7a2826d1900068c22235ca25a3cbb266` |
| `filter_v6.out.txt` | 45,182 | `6604e1bcafebf3aa3a0ed0052df9093d7ae57b89c5e90607913473cca59cad04` |
| `filter_v6.py` | 113,004 | `3bcacde113804b98326dde20ad01af0ccf66c70a1fdd08d0166a9b13373013f9` |
| `judge_model_v6.out.txt` | 196,635 | `d79957f228de3c901b4176f1162a67636e4b24a58fb7e42f1a2a94119e0d22b1` |
| `judge_model_v6.py` | 650,083 | `7908e2c1723b8bd3ce7d04d2c1c9b48032c1f74c7a73ac1339951261cf2dce29` |
| `loop_v6.py` | 91,557 | `1892acf12eff9dd6f7a60d478679c373978882826ac8d34ef427f7d9dc02caed` |
| `random_runs_v6.out.txt` | 8,388 | `edb5daf10f77a5f9ed94d9ecb33ac785b785cf4046bceace2b3d0adefc2f2cb6` |
| `random_runs_v6.py` | 49,229 | `96d37feaa5f352fefe734c55bb9b356c4e9afcf3f84b174d6cffbd886919dcde` |
| `replay_v6.out.txt` | 12,931 | `6caf44b9bd6b34c5243c11f4364f3415bae368cfc071347886b2bab9c957d149` |
| `replay_v6.py` | 45,115 | `f079a20f400cef6acb5f74661ccd5f3752c3e4a7556825391f377525fdfaecb9` |

정정 1 의 폴더에만 있는 것은 옮기지 않았다: `red_green_v6.py` · `against_v6.py` · `possible_v6.py` · `edits_v6.py` · `check_correction.py` (정정 1 자신을 보는 것) · `cost_v6.py` (시간). 규칙마다 되돌려 보는 일은 여기서 `difference_v6.py` 가 한다.

## 6. 확인하지 않은 것

- 판정기 v4 가 이 규칙대로 도는지는 구현 뒤의 시험이 처음 본다.
- 정상 기록 196 을 다시 돌려 견준 것은 **옛 실행기** 다. 2b 가 더하는 칸 (스키마 · 옵션 · 시작점의 셈) 은 그때 견주지 않았다. 고친 실행기로는 GREEN 에서 처음 본다.
- 끝 통지만 잃는 일이 실제로 나는지는 모른다. 2026-12-08 의 실행에는 없었다.
