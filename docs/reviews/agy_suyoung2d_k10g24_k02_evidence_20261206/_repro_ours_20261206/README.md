# 우리 트리 재현 — agy 반박 SUY2D-K10K02-1206 (12-06)

- 트리 = 작업 가지 `947900d0e` (agy 판정 반입 `37bdaf422` 뒤) · 명령 = `python3 -I docs/reviews/agy_suyoung2d_k10g24_k02_evidence_20261206/verify_suyoung2d_k10g24_k02.py` · rc 0 · 16 s (CPU).
- 돌리기 전 확인 = 스크립트가 쓰기 · 하위 프로세스 · 네트워크 호출 없음 (읽기 + 리포 모듈 `suyoung_planA_step2_driver` 가져오기만).
- 결과 = 화면 70 줄 · agy 출력 (`../verify_suyoung2d_k10g24_k02_output.txt`) 과 줄 끝 공백 · CR 을 뺀 뒤 **차이 0** (`verify_suyoung2d_k10g24_k02_output_ours.txt`).
- ⇒ `SUY2D-P1-01` 반례 (CE-1a/1b) 와 `P2-01` (Q7) 의 숫자가 우리 트리에서 그대로 나온다.  판정 · 처분 = 1저자 결정 전 (원장 `SUY2D-P101` …).
