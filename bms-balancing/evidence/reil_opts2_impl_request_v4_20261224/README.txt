COBYQA 옵션 v2 구현 요청서 v4 (순서의 2b) 의 계산 근거와 인용 확인 — `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v4_20261224.md` §3-4 · §4-7 · §4-10 · §6 · §11

이 폴더를 만드는 동안 구현 · 시험 (수집 포함) · emit / check · 재구축 venv 의 파이썬 · 환경 게이트의 호출 · 네트워크 조회는 0 이다. 도구는 모두 표준 라이브러리만 쓰고 저장소 코드를 가져다 쓰지 않는다
(뒤의 도구들은 옆의 judge_model_v4.py 를 읽어 들인다). COBYQA 는 부르지 않는다.

  judge_model_v4.py              판정기의 새 항목 둘 (요청서 §4-7) 을 글자대로 옮긴 모형과, 앞뒤가 맞는 실행 기록을 짓는 함수. **판정기 v4 가 아니다** — 확인의 이름 · 번호 · 차례의 정본으로만 쓴다
  judge_model_v4.out.txt         위의 출력 — 정상 기록 39 · 거부 경우 146 · 전체 크기의 기록 셋 · 틀린 판정기 넷 · 짓는 함수로 2026-12-08 의 기록 열다섯을 다시 만들어 견준 것
  field_table_v4.py              열다섯 기록의 모든 칸을 하나씩 바꿔 어느 확인이 거부하는지 본다. 보지 않는 칸은 까닭을 적는다
  FIELD_TABLE_v4.json            위의 표 (칸 1,673). 승인되면 `test_t05_judge_one_field_changes` 가 판정기 v4 와 견줄 기대값
  field_table_v4.out.txt         위의 출력
  field_table_v4_checks.out.txt  `--checks` 의 출력 — 확인을 하나씩 뺀 모형을 위의 경우와 표가 알아채는가
  field_table_v4_shape.out.txt   `--shape` 의 출력 — 지어낸 기록의 칸이 2026-12-08 기록의 칸과 같은가
  facts_v4.py                    시작점 · 옵션 · 인계를 정하는 사실마다 적힌 곳을 모두 찾고, 그 가운데 일부만 바꾼 기록이 거부되는지 본다 (AG3 의 닫는 기준)
  FACTS_v4.json                  위의 표 — 갈리는 사실 102 · 고정한 사실 57 의 자리와 걸린 확인. 승인되면 `test_t05_judge_partial_changes` 의 기대값
  facts_v4.out.txt               위의 출력
  random_runs_v4.py              실행 기록을 무작위로 600 개 만들어, 정상을 잘못 거부하지 않는지와 변조 하나 (35 종류) 를 놓치지 않는지 본다
  random_runs_v4.out.txt         위의 출력
  cases_v4.py                    요청서 §6-1 의 거부 경우 표에 넣을 것 — 경우마다 바탕 기록과 바뀐 칸
  cases_v4.out.txt               위의 출력
  cost_v4.py                     오래 걸릴 시험 셋의 일을 모형으로 해 보고 시간을 잰다 (판정기 v4 의 시간이 아니다)
  cost_v4.out.txt                위의 출력 (잰 값이라 돌릴 때마다 조금 다르다)
  check_request.py               요청서의 sha256 · 크기 · 줄 번호 · 숫자 · 표 · 규칙의 이름 · 시험 수 · 닫힘 대조표를 바이트와 대조한다
  check_request.out.txt          위의 출력 (COBYQA 원문 확인 포함)
  REQUEST_v3_to_v4.diff          요청서 v3 에서 바뀐 줄만 (빠진 줄 231 · 더한 줄 486 · 바뀌지 않은 줄은 넣지 않음)

읽는 것: 커밋된 파일만. 보존된 util 사본은 열지 않는다 (sha256 은 그 값을 고정해 둔 C5 모듈의 글자에서, 크기는 파일 정보에서 본다). 2026-12-08 실행 기록 (evidence/reil_c4a_20261208/ 의 run/ 열둘과
07_phase_a.stdout.log · 07_phase_a.meta.json · 07_phase_a.precheck.json) 과 봉인 · 배열 폴더 · v1 의 등록 바이트.

v1 때의 계산 (design_calc.py — 요청서 §4-3 의 식 전체) 과 사전 등록한 봉인 바이트 둘 (expected_v2_*.json) 은 `../reil_opts2_impl_request_20261223/`, v2 때의 계산 (design_calc_v2.py) 은
`../reil_opts2_impl_request_v2_20261223/`, v3 때의 모형과 표는 `../reil_opts2_impl_request_v3_20261223/` 에 그대로 있다.

다시 돌리기 (저장소 뿌리에서 · 오른쪽은 이 컨테이너 (코어 넷) 에서 걸린 시간 · 메모리는 `--checks` 가 가장 많이 써서 작업자까지 더해 2.7 GiB):
  python3 -I -B bms-balancing/evidence/reil_opts2_impl_request_v4_20261224/judge_model_v4.py           1 분
  python3 -I -B bms-balancing/evidence/reil_opts2_impl_request_v4_20261224/field_table_v4.py           1 분
  python3 -I -B bms-balancing/evidence/reil_opts2_impl_request_v4_20261224/field_table_v4.py --checks  2 분
  python3 -I -B bms-balancing/evidence/reil_opts2_impl_request_v4_20261224/field_table_v4.py --shape   5 초
  python3 -I -B bms-balancing/evidence/reil_opts2_impl_request_v4_20261224/facts_v4.py                 4 분
  python3 -I -B bms-balancing/evidence/reil_opts2_impl_request_v4_20261224/random_runs_v4.py           1 분
  python3 -I -B bms-balancing/evidence/reil_opts2_impl_request_v4_20261224/cases_v4.py                 12 초
  python3.11 -I -B bms-balancing/evidence/reil_opts2_impl_request_v4_20261224/cost_v4.py               5 분
  python3 -I -B bms-balancing/evidence/reil_opts2_impl_request_v4_20261224/check_request.py            20 초

모형과 이 표들이 판정기 v4 를 대신하지 않는다. v4 가 이 규칙대로 도는지는 승인 뒤의 시험이, 식이 실제 COBYQA 와 같은지는 시험 T2 가 처음 확인한다.
check_request.py 가 틀린 요청서를 잡는지는, 한 군데씩 일부러 틀리게 바꾼 사본 74 개로 확인했다 (모두 rc 1). 그 사본은 남기지 않았다.
