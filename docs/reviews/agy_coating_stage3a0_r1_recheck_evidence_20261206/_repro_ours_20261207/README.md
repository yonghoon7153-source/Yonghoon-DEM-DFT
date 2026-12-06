# 우리 트리 재현 — agy 좁은 재확인 COAT3A0-R1-1206 (12-07)

- 트리 = 작업 가지 (agy 판정 반입 `e6038c3b0` 뒤) · 명령 = `python3 -I -B docs/reviews/agy_coating_stage3a0_r1_recheck_evidence_20261206/verify_coat3a0_r1.py` · rc 0.
- 돌리기 전 확인 = 파일 쓰기 · 하위 프로세스 · 네트워크 없음 (우리 모듈 `coating_mpm_impact_pilot` · `suyoung_u6_first_dev` 와 r1 확인 스크립트 셋 `check_seed_r1` · `check_ledger_r1` · `check_gc_r1` 을 import 해서 읽기만).
- 결과 = 화면 105 줄 · agy 출력 (`../verify_coat3a0_r1_output.txt`) 과 줄 끝 공백 · CR 을 뺀 뒤 **차이 0** (`verify_coat3a0_r1_output_ours.txt`).
