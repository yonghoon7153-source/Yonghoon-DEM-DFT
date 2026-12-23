COBYQA 옵션 v2 구현 요청서 v3 (순서의 2b) 의 계산 근거와 인용 확인 — `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v3_20261223.md` §3-4 · §4-7 · §6 · §11

이 폴더를 만드는 동안 구현 · 시험 (수집 포함) · emit / check · 재구축 venv 의 파이썬 · 환경 게이트의 호출은 0 이다. 네 도구 모두 표준 라이브러리만 쓰고 저장소 코드를 가져다 쓰지 않는다
(field_table_v3.py 와 random_runs_v3.py 는 옆의 judge_model_v3.py 만 읽어 들인다). COBYQA 는 부르지 않는다.

  judge_model_v3.py         판정기의 새 항목 둘 (요청서 §4-7) 을 글자대로 옮긴 작은 모형. **판정기 v4 가 아니다** — 규칙의 이름과 차례의 정본으로만 쓴다
  judge_model_v3.out.txt    위의 출력 — 정상 기록 17 · 거부 경우 89 · 확인을 하나씩 뺀 모형 141 · 2026-12-08 실행 기록 전체
  field_table_v3.py         여섯 기록의 모든 칸을 하나씩 바꿔 어느 확인이 거부하는지 본다. 보지 않는 칸은 까닭을 적는다
  FIELD_TABLE_v3.json       위의 표 (칸 981). 승인되면 `test_t05_judge_one_field_changes` 가 판정기 v4 와 견줄 기대값
  field_table_v3.out.txt    위의 출력
  random_runs_v3.py         실행 기록을 무작위로 1,000 개 만들어, 정상을 잘못 거부하지 않는지와 변조 하나 (35 종류) 를 놓치지 않는지 본다
  random_runs_v3.out.txt    위의 출력 (번호로 정해지는 난수라 다시 돌려도 같다 — 파이썬 3.11 과 3.13 에서 같은 바이트)
  check_request.py          요청서의 sha256 · 크기 · 줄 번호 · 숫자 · 규칙의 이름과 차례 · 거부 경우의 표 · 시험 수 · 닫힘 대조표를 바이트와 대조한다
  check_request.out.txt     위의 출력 (COBYQA 원문 확인 포함)
  REQUEST_v2_to_v3.diff     요청서 v2 에서 바뀐 줄만 (빠진 줄 111 · 더한 줄 293 · 바뀌지 않은 줄은 넣지 않음)

읽는 것: 커밋된 파일만. 보존된 util 사본은 열지 않는다 (sha256 은 그 값을 고정해 둔 C5 모듈의 글자에서, 크기는 파일 정보에서 본다). 2026-12-08 실행 기록 (evidence/reil_c4a_20261208/run/) 의 STORE_A · ROWS_A · SUPERVISOR_A · HEADER · END_RECORD · RULE_A 와 봉인 · 배열 폴더 · v1 의 등록 바이트.

v1 때의 계산 (design_calc.py — 요청서 §4-3 의 식 전체) 과 사전 등록한 봉인 바이트 둘 (expected_v2_*.json) 은 `../reil_opts2_impl_request_20261223/`, v2 때의 계산 (design_calc_v2.py) 은
`../reil_opts2_impl_request_v2_20261223/` 에 그대로 있다.

다시 돌리기 (저장소 뿌리에서 · 앞의 셋은 저마다 1 분 안쪽 · 코어를 여럿 쓴다):
  python3 -I -B bms-balancing/evidence/reil_opts2_impl_request_v3_20261223/judge_model_v3.py
  python3 -I -B bms-balancing/evidence/reil_opts2_impl_request_v3_20261223/field_table_v3.py
  python3 -I -B bms-balancing/evidence/reil_opts2_impl_request_v3_20261223/random_runs_v3.py
  python3 -I -B bms-balancing/evidence/reil_opts2_impl_request_v3_20261223/check_request.py

모형과 이 표가 판정기 v4 를 대신하지 않는다. v4 가 이 규칙대로 도는지는 승인 뒤의 시험이, 식이 실제 COBYQA 와 같은지는 시험 T2 가 처음 확인한다.
check_request.py 가 틀린 요청서를 잡는지는, 한 군데씩 일부러 틀리게 바꾼 사본 47 개로 확인했다 (모두 rc 1 · 바꾼 자리를 문제로 적음). 그 사본은 남기지 않았다.
