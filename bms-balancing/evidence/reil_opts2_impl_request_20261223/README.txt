COBYQA 옵션 v2 구현 요청서 (순서의 2b) 의 계산 근거 — `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v1_20261223.md` §3-2 · §4-2

이 폴더를 만드는 동안 구현 · 시험 · emit / check · 재구축 venv 의 파이썬 호출은 0 이다. 두 도구 모두 표준 라이브러리만 쓰고 저장소 코드를 가져다 쓰지 않는다.

  design_calc.py                    커밋된 봉인 (reil_c6_rebuild_20261124) 과 배열 (reil_c4_arrays_20261013) 만 읽는 순수 파이썬 계산
                                    — 요청서 §4-3 의 식 (`shift_one` · `predict_start`) 의 전체 꼴이 여기 있다
  design_calc.out.txt               위의 출력 (시스템 파이썬 /usr/bin/python3.11 -I -B · 저장소 뿌리에서)
  expected_v2_COBYQA_OPTIONS.json   사전 등록한 새 봉인의 바이트 둘 — 옛 봉인에서 의도한 차이만 바꿨다 (요청서 §4-2)
  expected_v2_MANIFEST.json
  check_request.py                  요청서의 sha256 · 줄 번호 · 숫자 · 시험 수 · COBYQA 호출의 합을 바이트와 대조한다
  check_request.out.txt             위의 출력 (COBYQA 원문 확인 포함)

다시 돌리기 (저장소 뿌리에서):
  python3 -I -B bms-balancing/evidence/reil_opts2_impl_request_20261223/design_calc.py
  python3 -I -B bms-balancing/evidence/reil_opts2_impl_request_20261223/check_request.py

design_calc.py 는 COBYQA 를 부르지 않는다. 식이 실제 COBYQA 와 같은지는 승인 뒤의 시험 T2 가 처음 확인한다.
