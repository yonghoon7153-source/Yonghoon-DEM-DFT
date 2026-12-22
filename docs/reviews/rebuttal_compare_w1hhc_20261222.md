# W1HHC-1222 두 창 대조표 — Codex HOLD · Antigravity HOLD (2026-12-22)

- **요청** = `docs/reviews/rebuttal_w1h_hold_check_request_20261222.md` · 리뷰 핀 `b7f6c3039` · 대상 = 등록 `docs/reviews/suyoung_3d_w1h_hold_check_20261222/registration.md` · 도구 `scripts/suyoung_3d_w1h_hold_check.py` · 시험.
- **판정문** = `docs/reviews/codex_review_w1hhc_20261222.md` (새 P1 1 · P2 3 · P3 2) · `docs/reviews/agy_review_w1hhc_20261222.md` (새 P1 2 · P2 2 · P3 1 · **Antigravity 표지 · Codex verified 아님**).
- **표지** — `DEVELOPMENT_DATA_ONLY` · W1H 기계 `SCIENTIFIC_HOLD` · 수송 `GO` 그대로.  두 창 · 이 세션 모두 회수 폴더를 열지 않음 · 진짜 영수증에 돌리지 않음.

| 창 | ZIP sha256 | 해시 목록 | stable patch-id | 반입 | 사본 | 위생 |
|---|---|---|---|---|---|---|
| Codex | `1ab887dc73dd…` | 16/16 | `7d326b2eae7c…` 같음 | `d55e219a7` | 12/12 | 0 (네 자리 값이 포트 꼴로 걸린 오탐뿐) |
| Antigravity | `2efc3d2b8651…` | 7/7 | `272a37abd5d9…` 같음 | `c51bc1105` | 3/3 | 0 |

- 우리 재현 (리뷰 핀 사본 · Python 3.11.18 · 3.14.6) = 두 창의 증거 출력과 판본 줄 말고 같음.

## 지적 → 고침 (모두 봉인 전 · 결과 전)

| 원장 | 창 | 등급 | 무엇 | 고침 | 시험 |
|---|---|---|---|---|---|
| `HC-P101` | Codex | P1 | 글은 30 % 부터, 도구의 첫 시각은 10/33 — 그 사이만으로 답이 바뀌는 합성 예 둘 | 등록 = "10/33 부터 1 까지" (도구 그대로) · 14c 의 26 % 기록이 5/6 무게로 들어감도 적음 | test_the_range_begins_at_ten_thirty_thirds |
| `HHCA-01` · `HC-P202` | 둘 다 | P1 (agy) · P2 | `MOVES` 의 문장과 후보가 조건보다 셈 (초반만 낮고 뒤는 평평해도 나옴) | 조건 그대로의 문장으로 좁힘 · 후보 = 후반 창 평균 · 프레임마다의 기록 | test_moves_says_no_more_than_its_condition |
| `HHCA-02` · `HC-P301` | 둘 다 | P1 (agy) · P3 | s202 두 영수증의 지문이 바뀔 수 있는 파일에 기댐 · 결과에 입력 지문이 없음 · 목록 이름을 느슨하게 읽음 | 영수증 넷을 git 번호로 도구에 고정 · 결과에 네 영수증과 목록의 지문 · 이름은 꼭 같은 것만 | test_the_list_and_the_object_ids · test_the_result_names_what_was_read |
| `HC-P203` · `HHCA-04` | 둘 다 | P2 | 수를 float 로 읽어 자릿수와 정수 여부를 잃음 · 안 쓰는 칸의 `1e400` · 음수 걸음 · 비유한 세기 | 쓰인 그대로 읽음 · 정수로 적힌 것만 · 비유한 0 확인 | test_gates_print_a_code_and_no_value |
| `HC-P302` · `HHCA-03` | 둘 다 | P3 · P2 | 결과를 저장하지 못할 때 고정 코드가 아님 | `OUTPUT_IO` · `OUT_FOLDER` · 한 번에 이름을 얻음 | test_a_result_that_cannot_be_stored · test_seal_and_folder |
| `HC-P201` · `HHCA-05` | 둘 다 | P2 · P3 | `KNIFE_EDGE` 의 뜻 · 절 번호 · 시험 입력 수 · §4 의 기록 | 문장 · 주석 · 여섯 값 시험 · §4 에 이미 본 것을 더함 | test_every_input_has_one_answer |

- 두 창이 함께 통과시킨 것: 한 입력에 답 하나 · 문턱 옆 비교 · 두 격자의 유지 시간 같음 · 꺾이는 곳 빠짐 없음 · 관문에 걸리면 영수증 숫자 0.
- 고친 문장은 두 창이 제안한 문안을 따랐다.  시험 17 통과 (Python 3.8.20 · 3.11.18 · 3.13.18 · 3.14.6).
