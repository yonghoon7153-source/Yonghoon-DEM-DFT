COBYQA 옵션 v2 구현 요청서 v6 (순서의 2b) 의 정정 기록 — 계산 근거와 검사기 — `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v6_CORRECTION_20261230.md` (원장 §237 · AK1 · AK2)

이 폴더를 만드는 동안 구현 · 시험 (수집 포함) · emit / check · 재구축 venv 의 파이썬 · 환경 게이트의 호출 · 네트워크 조회는 0 이다. 최적화기 (COBYQA) 도 부르지 않았다 — 설치본의 글만 읽었다.
도구는 모두 표준 라이브러리만 쓰고 저장소 코드를 가져다 쓰지 않는다 (옆의 judge_model_v6.py 와 loop_v6.py 를 읽어 들이고, against_v6.py · possible_v6.py · check_correction.py · edits_v6.py · red_green_v6.py 는 요청서 v6 의 근거 폴더도 읽는다).

요청서 v6 의 근거 폴더 (`../reil_opts2_impl_request_v6_20261228/`) 의 바이트는 그대로다. 파일 이름의 `_v6` 은 '요청서 v6 의 것' 이라는 뜻이고, 같은 이름의 파일은 거기 것을 이 폴더의 것이 대신한다.
어디가 다른지는 edits_v6.py 가 정본이다 — 옛 파일에 거기 적힌 바꾸기를 차례로 넣으면 이 폴더의 파일이 바이트까지 나온다.

이 폴더의 말: 받음 = 두 항목에 어긋난 것이 없음 · 보류 = 유효한 실행이 낼 수 없다고 소스의 줄로 보이지 못한 확인만 어긋남 (자동 인계 0 · 1저자가 봄) · 거부 = 그 밖의 어긋남 (인계 0).

정정에서 새로 만든 것
  RECORD_TEMPLATE.md             정정 기록의 틀 — 수와 답의 자리가 {{이름}} 으로 비어 있다
  check_correction.py            틀을 두 근거 폴더의 출력으로 채워 정정 기록과 바이트로 견주고, 인용한 줄 · 바뀐 이름 · 폴더의 바이트 · 요청서가 출력에서 옮겨 적은 수 가운데 바뀐 것이 나오는 줄 · 표 셋의 답이 옛 것보다 약해지지 않았는지를 본다 (--write 면 정정 기록과 diff 를 쓴다)
  check_correction.out.txt       위의 출력 (COBYQA 원문 확인 포함)
  edits_v6.py                    요청서 v6 의 도구에서 이 폴더의 도구로 가는 바꾸기 모두. 판정 모형의 것은 규칙 (R1 – R11) 마다 나뉘어 있다
  edits_v6.out.txt               위의 출력
  red_green_v6.py                새 기록과 기대 답만 넣은 모형에서 시작해 규칙을 하나씩 넣으며, 단계마다 등록한 기록을 모두 다시 판정한다
  red_green_v6.out.txt           위의 출력 — 첫 단계의 '아닌 것' 이 규칙이 없으면 떨어지는 기록이다
  against_v6.py                  이 폴더의 모형이 지은 기록을 요청서 v6 의 판정 모형에도 넣어, 달라진 답을 모두 적는다. 거꾸로 v6 의 모형이 지은 정상 기록도 고친 모형에 넣어 본다
  against_v6.out.txt             위의 출력 — 내용이 바뀐 옛 기록에는 무엇이 바뀌었는지 (까닭) 도 적는다
  possible_v6.py                 정상 기록에 최적화기가 낼 수 없는 행이 있는지 — 간격 제약을 재는 셈을 끝자리까지 그대로 하는 엄한 식으로 다시 판정한다 (판정기의 규칙이 아니다)
  possible_v6.out.txt            위의 출력
  TOOLS_v6_to_correction.diff    요청서 v6 의 도구에서 바뀐 줄만 (바뀌지 않은 줄은 넣지 않음)

요청서 v6 의 것을 대신하는 것 (무엇을 하는 도구인지는 옛 폴더의 README 와 같다)
  loop_v6.py                     감시 고리와 비용 규칙의 모사 — 옛 것과 바이트까지 같다
  judge_model_v6.py · .out.txt   판정기의 새 항목 둘을 옮긴 모형 — 규칙 열하나와 그 기록이 더해졌다. **판정기 v4 가 아니다**
  checks_table_v6.py · CHECKS_v6.json · .out.txt        확인마다 답 (거부 · 보류) · 까닭 · 근거 줄 — 판정기 v4 의 답을 정하는 정본
  field_table_v6.py · FIELD_TABLE_v6.json · .out.txt · _checks.out.txt · _shape.out.txt        칸을 하나씩 바꾼 표 · 확인을 하나씩 뺀 판정기 (`--checks`) · 실제 기록의 칸과 견줌 (`--shape`)
  copies_v6.py · COPIES_v6.json · .out.txt        여러 곳에 적힌 같은 값 — 새 정상 기록이 가져온 묶음의 까닭 둘이 더해졌다
  facts_v6.py · FACTS_v6.json · .out.txt · _pieces.out.txt        사실마다 적힌 곳의 일부만 바꾼 표 — 사실 하나의 바탕 기록이 이제 그대로 두어도 보류라, 거기서는 그 보류만 걸린 기록을 받은 것으로 센다 (옛 넷과 같이)
  replay_v6.py · .out.txt        2026-12-08 의 규칙 기록을 되살리고 새 규칙을 실제 기록에 대 본다
  filter_v6.py · .out.txt        최적화기가 점을 거르고 돌려줄 점을 고르는 두 자리를 옮겨, 처음 아홉 점과 돌려준 점의 식과 견준다 — 뒤에 평가한 점의 갈래, 끝자리가 갈리는 좌표의 갈래, 처음 드는 값의 식 (R11) 을 뺀 판정기와의 견줌, 그리고 반복을 시작하기 앞에 돌아온 행 (벌점 0 으로 고른다) 과 작업이 `util` 안에서 멈춘 행이 더해졌다. 틀리게 바꾼 조각마다 알아채는 기록 하나를 적는다
  random_runs_v6.py · .out.txt   무작위 정상 실행과 그 변조
  cases_v6.py · .out.txt         경우마다 답 · 바탕 기록 · 바뀐 칸 — 도구는 옛 것과 바이트까지 같다
  cost_v6.py · .out.txt          오래 걸릴 시험 여섯의 시간과 기억 장치 (잰 값이라 돌릴 때마다 조금 다르다) — 도구는 옛 것과 바이트까지 같다

옮기지 않은 것: check_request.py · numbers_v6.py · against_v5.py · TEMPLATES_v6.json · REQUEST_v5_to_v6.diff — 요청서 v6 자신을 보는 것이라 옛 폴더에만 있다.

읽는 것: 커밋된 파일만. 보존된 util 사본은 열지 않는다 (sha256 은 그 값을 고정해 둔 C5 모듈의 글자에서, 크기는 파일 정보에서 본다). 2026-12-08 실행 기록 · 봉인 · 배열 폴더는 옛 README 에 적은 그것이다.

다시 돌리기 (저장소 뿌리에서 `python3 -I -B bms-balancing/evidence/reil_opts2_impl_correction_v6_20261230/<도구>` · 오른쪽은 이 컨테이너 (코어 넷 · 작업자 넷) 에서 하나씩 차례로 돌려 걸린 시간 — 몇은 가벼운 검사와 함께 돌려 조금 길다):
  judge_model_v6.py                               25 분
  checks_table_v6.py [--cobyqa DIR] [--write]     77 s
  field_table_v6.py [--write]                     3 분
  field_table_v6.py --checks                      19 분
  field_table_v6.py --shape                       17 s
  copies_v6.py [--write]                          5 분
  facts_v6.py [--write]                           7 분
  facts_v6.py --pieces                            27 분
  replay_v6.py                                    3 분
  filter_v6.py                                    11 분
  random_runs_v6.py                               5 분
  against_v6.py                                   7 분
  possible_v6.py                                  7 분
  red_green_v6.py [red]                           29 분
  cases_v6.py                                     6 분
  cost_v6.py                                      45 분
  edits_v6.py                                     1 s 안
  check_correction.py [--cobyqa DIR] [--write]    15 s 안
  (작업자 수는 환경 변수 REIL_WORKERS 로 바꾼다 — 기본 4. 돌려도 저장소의 다른 파일은 바뀌지 않는다. --write 가 붙은 것만 이 폴더의 JSON 이나 diff, 정정 기록을 다시 적는다)

check_correction.py 가 틀린 기록을 잡는지는, 기록 · 출력 · 도구 · 표를 한 군데씩 일부러 틀리게 바꾼 사본 64 개로 확인했다 (모두 0 이 아닌 값으로 끝난다). 그 사본은 남기지 않았다.

모형과 이 표들이 판정기 v4 를 대신하지 않는다. v4 가 이 규칙대로 도는지는 승인 뒤의 시험이, 식이 실제 COBYQA 와 같은지는 요청서의 시험 T2 가 처음 확인한다.
