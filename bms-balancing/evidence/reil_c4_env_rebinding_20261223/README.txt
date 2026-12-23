C4-ENV 재결속 직전의 환경 게이트 1 회 (2026-12-23 · 원장 §207 AC3 → §208)

고치지 않은 게이트 (scripts/reil_c4a_env_gate.py · ad0e38d5…) 를 시스템 파이썬으로 한 번 불렀다. 읽기만 하고, 쓰는 파일은 01_gate.json 하나다. 재구축한 venv 의 python · pip 실행 0. 다시 부르기 0.

01_gate.call.txt      부른 곳 · 명령 · 시작과 끝 시각 · rc
01_gate.json          게이트가 쓴 보고서 원문
01_gate.stdout.txt    표준 출력 (대상 여덟 모두 '같음 · 문제 0')
01_gate.stderr.txt    표준 오류 (0 B)
compare_with_run.py · .out.txt   재구축 실행 때의 게이트 보고서 (09d_env_gate.json) 와 칸마다 맞춘 것 — 77 칸 중 다른 것은 다섯 (시작 · 끝 시각 · 걸린 시간 · 부팅 시각 · 커널 표기)

걸린 시간이 실행 때 1.264 s 에서 8.017 s 로 는 것은 기계가 다시 켜진 바로 뒤에 불렀다는 사실과 함께 적어 둔다. 까닭은 재지 않았다. 판정에는 쓰지 않는다.
