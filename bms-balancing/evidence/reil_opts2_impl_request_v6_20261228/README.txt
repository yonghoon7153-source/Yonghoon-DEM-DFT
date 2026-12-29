[초안 — 확정이 아니다 · 2026-12-29] 이 폴더는 1저자의 답을 기다리는 동안 올려 둔 사본이다. 물어 둔 것은 셋이다 — ① 도중에 멈춘 wave 의 unit 을 자동으로 넘기지 않고 보류로 두는 규칙 ② AI1–AI3 과 §231 의 표에서 정한 것과 다르게 한 것 ③ 남은 한계 열하나.
답은 원장에 먼저 적고, 요청서 (docs/) 와 이 폴더의 확정판은 그 뒤에 커밋한다. 답에 따라 여기 있는 파일은 바뀔 수 있다. 두 창에는 보내지 않았다.
1저자에게 보인 요청서 초안은 544,228 B · sha256 5afddc3e69014d1e34ea5f62441c87c56b67153baa14d97e29d8bcf75905ce5f 이고 저장소에는 없다. check_request.out.txt 는 그 초안을 검사한 출력이다. REQUEST_v5_to_v6.diff 는 확정판에 넣는다.

COBYQA 옵션 v2 구현 요청서 v6 (순서의 2b) 의 계산 근거와 인용 확인 — `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v6_20261228.md` §3-4 · §4-7 · §4-10 · §4-11 · §4-12 · §6 · §11

이 폴더를 만드는 동안 구현 · 시험 (수집 포함) · emit / check · 재구축 venv 의 파이썬 · 환경 게이트의 호출 · 네트워크 조회는 0 이다. 도구는 모두 표준 라이브러리만 쓰고 저장소 코드를 가져다 쓰지 않는다
(뒤의 도구들은 옆의 judge_model_v6.py 와 loop_v6.py 를 읽어 들인다. against_v5.py 만 v5 때의 모형도 읽는다). COBYQA 는 부르지 않는다.

이 폴더의 말: 받음 = 두 항목에 어긋난 것이 없음 · 보류 = 유효한 실행이 낼 수 없다고 소스의 줄로 보이지 못한 확인만 어긋남 (자동 인계 0 · 1저자가 봄) · 거부 = 그 밖의 어긋남 (인계 0).

  loop_v6.py                     감시 고리 (scripts/reil_c4_monitor.py) 와 비용 규칙 (scripts/reil_c4a_run.py 의 StopRule_A) 을 옮긴 모사, 그리고 실행기 코드가 지키는 관계 서른 (`RELATIONS` — 줄 번호와 함께 · 그 가운데 보류가 되는 여덟은 `HELD`).
                                 정상 기록은 이 모사가 내고, 판정기 모형의 13 은 같은 관계를 본다
  judge_model_v6.py              판정기의 새 항목 둘 (요청서 §4-7) 을 글자대로 옮긴 모형과, 모사가 낸 것으로 실행 기록 열다섯을 짓는 함수. **판정기 v4 가 아니다** — 확인의 이름 · 번호 · 차례 · 답의 정본으로만 쓴다
  judge_model_v6.out.txt         위의 출력 — 정상 기록 177 (받음 83 · 보류 94) · 받지 않아야 하는 경우 826 (거부 723 · 보류 103) · 깨진 파일 75 · 전체 크기의 기록 다섯 · 틀린 판정기 여섯 ·
                                 더 긴 표 (unit 스물둘 · wave 일곱) 에서 다시 지은 정상 177 과 경우 672 · 짓는 함수로 2026-12-08 의 기록 열다섯을 다시 만들어 견준 것
  checks_table_v6.py             요청서 §4-12 의 표를 만든다 — 확인마다 답 (거부 · 보류) · 까닭 · 근거가 되는 소스의 줄 · 기대는 전제. 빠지거나 두 번 적힌 확인이 없는지, 답이 모형의 답과 같은지, 적은 줄에 그 말의 글자가 있는지 본다
  CHECKS_v6.json                 위의 표 (확인 482 — 거부 440 · 보류 42). 승인되면 판정기 v4 의 답을 정하는 정본
  checks_table_v6.out.txt        위의 출력
  field_table_v6.py              열다섯 기록의 모든 칸을 하나씩 바꿔 어느 확인이 걸리는지 본다. 그래도 받는 칸은 까닭을 적는다
  FIELD_TABLE_v6.json            위의 표 (칸 1,812). 승인되면 `test_t05_judge_one_field_changes` 가 판정기 v4 와 견줄 기대값
  field_table_v6.out.txt         위의 출력
  field_table_v6_checks.out.txt  `--checks` 의 출력 — 확인을 하나씩, 또 되풀이해서 부르는 확인을 한 무리의 자리에서만 뺀 모형을 등록한 경우 · 칸 표 · 사실 표가 알아채는가
  field_table_v6_shape.out.txt   `--shape` 의 출력 — 지어낸 기록의 칸이 2026-12-08 기록의 칸과 같은가
  copies_v6.py                   여러 곳에 적힌 같은 값을 정상 기록에서 기계로 뽑고, 자리마다 견주는지 · 못 견주면 까닭이 있는지, 여러 자리를 함께 바꾸면 어떤지 본다
  COPIES_v6.json                 위의 표. 승인되면 `test_t05_judge_copied_values` 의 기대값
  copies_v6.out.txt              위의 출력
  facts_v6.py                    시작점 · 옵션 · 인계 · 다음 단계가 읽는 값을 정하는 사실마다 적힌 곳을 모두 찾고, 그 가운데 일부만 바꾼 기록이 받아지지 않는지 본다
  FACTS_v6.json                  위의 표 — 갈리는 사실 86 · 고정한 사실 114 의 자리와 걸린 확인. 승인되면 `test_t05_judge_partial_changes` 의 기대값
  facts_v6.out.txt               위의 출력
  facts_v6_pieces.out.txt        `--pieces` 의 출력 — 한 사실로 적은 자리들 가운데 일부만 바꿔도 받는 조각이 있는지, 자리마다 깨진 확인을 따라가며 찾고 다른 사실의 자리와 겹치는 것만도 바꿔 본다. 산출의 크기를 적은 칸만 바뀐 것은 따로 센다 (요청서 §4-10 의 끝 4)
  replay_v6.py                   모사와 관계가 실제 실행과 맞는가 — 2026-12-08 의 규칙 기록 (tick 19,334) 을 그대로 되살리고, 관계 서른을 그 기록과 모형의 정상 기록에 대 본다. 우리가 고른 수 (요청서 §4-7 의 12 · §4-11) 를 그 실행의 실제 값과 견주고,
                                 그 기록에서 보류로 걸릴 것이 있는지 보고, 다른 반경의 결과를 섞은 기록을 어디까지 받는지 잰다
  replay_v6.out.txt              위의 출력
  filter_v6.py                   이 판에서 더한 거부 확인 둘 (처음 아홉 점과 돌려준 점) 만 따로 시험한다 — COBYQA 가 평가한 점을 거르고 돌려줄 점을 고르는 두 자리를 순수 파이썬으로 옮기고, 봉인 시작점에 무작위 값을 주어
                                 나온 행 264,504 와 오류로 끊긴 행 35,336 이 걸리지 않는지, 시작점의 꼴 34 마다 나올 수 있는 결과와 식이 받는 결과가 똑같은지, 여러 행을 함께 놓는 계산이 빠짐없이 놓아 본 것과 같은지, 식의 조각
                                 156 을 하나씩 틀리게 바꾼 판정기를 등록한 기록이 알아채는지 본다. COBYQA 를 부르지 않는다
  filter_v6.out.txt              위의 출력
  random_runs_v6.py              실행 기록을 무작위로 600 개 만들어, 정상을 잘못 거부하지 않는지와 변조 하나 (49 종류) 를 놓치지 않는지, 두 실행을 섞은 기록을 받지 않는지 본다
  random_runs_v6.out.txt         위의 출력
  against_v5.py                  이 판의 정상 기록과 받지 않아야 하는 경우를 v5 의 모형에도 넣어, 달라진 답을 모두 센다
  against_v5.out.txt             위의 출력
  cases_v6.py                    요청서 §6-1 의 표에 넣을 것 — 경우마다 답 · 바탕 기록 · 바뀐 칸
  cases_v6.out.txt               위의 출력
  cost_v6.py                     오래 걸릴 시험 여섯의 일을 모형으로 해 보고 시간과 기억 장치를 잰다 (판정기 v4 의 시간이 아니다)
  cost_v6.out.txt                위의 출력 (잰 값이라 돌릴 때마다 조금 다르다)
  numbers_v6.py                  위의 출력에서 요청서와 이 README 에 적을 수를 뽑는다 — 요청서의 수는 손으로 적지 않고 여기서 채웠다
  TEMPLATES_v6.json              요청서에서 그 수로 채운 글 조각 (채우기 앞의 꼴). check_request.py 가 다시 채워 요청서의 글과 견준다
  check_request.py               요청서의 sha256 · 크기 · 줄 번호 · 숫자 · 표 · 규칙의 이름과 답 · 시험 수 · 닫힘 대조표를 바이트와 대조한다
  check_request.out.txt          위의 출력 (COBYQA 원문 확인 포함)
  REQUEST_v5_to_v6.diff          요청서 v5 에서 바뀐 줄만 (빠진 줄 635 · 더한 줄 1051 · 바뀌지 않은 줄은 넣지 않음)

읽는 것: 커밋된 파일만. 보존된 util 사본은 열지 않는다 (sha256 은 그 값을 고정해 둔 C5 모듈의 글자에서, 크기는 파일 정보에서 본다). 2026-12-08 실행 기록 (evidence/reil_c4a_20261208/ 의 run/ 열둘과
07_phase_a.stdout.log · 07_phase_a.meta.json · 07_phase_a.precheck.json · 07_phase_a.stderr.log (줄의 수와 길이만 센다) · 07_phase_a.porcelain_end.txt (크기만) · 00_outer.py (글로만)) 과 봉인 · 배열 폴더 · v1 의 등록 바이트 · v5 때의 모형과 v4 때의 회신을 다시 확인한 출력.

v1 때의 계산 (design_calc.py — 요청서 §4-3 의 식 전체) 과 사전 등록한 봉인 바이트 둘 (expected_v2_*.json) 은 `../reil_opts2_impl_request_20261223/`, v2 때의 계산 (design_calc_v2.py) 은
`../reil_opts2_impl_request_v2_20261223/`, v3 – v5 때의 모형과 표는 `../reil_opts2_impl_request_v3_20261223/` · `../reil_opts2_impl_request_v4_20261224/` · `../reil_opts2_impl_request_v5_20261224/` 에 그대로 있다.

다시 돌리기 (저장소 뿌리에서 · 오른쪽은 이 컨테이너 (코어 넷) 에서 걸린 시간 (하나씩 차례로, 작업자 넷 — 몇은 다른 검사와 함께 돌려 조금 길게 나왔다)):
  python3 -I -B bms-balancing/evidence/reil_opts2_impl_request_v6_20261228/judge_model_v6.py                                                          18 분
  python3 -I -B bms-balancing/evidence/reil_opts2_impl_request_v6_20261228/checks_table_v6.py [--cobyqa DIR] [--request 요청서] [--write]                72 s
  python3 -I -B bms-balancing/evidence/reil_opts2_impl_request_v6_20261228/field_table_v6.py [--write]                                                4 분
  python3 -I -B bms-balancing/evidence/reil_opts2_impl_request_v6_20261228/field_table_v6.py --checks                                                 16 분
  python3 -I -B bms-balancing/evidence/reil_opts2_impl_request_v6_20261228/field_table_v6.py --shape                                                  16 s
  python3 -I -B bms-balancing/evidence/reil_opts2_impl_request_v6_20261228/copies_v6.py [--write]                                                     4 분
  python3 -I -B bms-balancing/evidence/reil_opts2_impl_request_v6_20261228/facts_v6.py [--write]                                                      7 분
  python3 -I -B bms-balancing/evidence/reil_opts2_impl_request_v6_20261228/facts_v6.py --pieces                                                       36 분
  python3 -I -B bms-balancing/evidence/reil_opts2_impl_request_v6_20261228/replay_v6.py                                                               2 분
  python3 -I -B bms-balancing/evidence/reil_opts2_impl_request_v6_20261228/filter_v6.py                                                               12 분
  python3 -I -B bms-balancing/evidence/reil_opts2_impl_request_v6_20261228/random_runs_v6.py                                                          4 분
  python3 -I -B bms-balancing/evidence/reil_opts2_impl_request_v6_20261228/against_v5.py                                                              2 분
  python3 -I -B bms-balancing/evidence/reil_opts2_impl_request_v6_20261228/cases_v6.py                                                                4 분
  python3 -I -B bms-balancing/evidence/reil_opts2_impl_request_v6_20261228/cost_v6.py                                                                 42 분
  python3 -I -B bms-balancing/evidence/reil_opts2_impl_request_v6_20261228/check_request.py [--cobyqa DIR]                                            3 분쯤
  (작업자 수는 환경 변수 REIL_WORKERS 로 바꾼다 — 기본 4. 돌려도 저장소의 다른 파일은 바뀌지 않는다. --write 가 붙은 것만 이 폴더의 JSON 을 다시 적는다)

모형과 이 표들이 판정기 v4 를 대신하지 않는다. v4 가 이 규칙대로 도는지는 승인 뒤의 시험이, 식이 실제 COBYQA 와 같은지는 시험 T2 가 처음 확인한다.
check_request.py 가 틀린 요청서를 잡는지는, 한 군데씩 일부러 틀리게 바꾼 사본 180 개로 확인했다 (모두 rc 1). 그 사본은 남기지 않았다.
