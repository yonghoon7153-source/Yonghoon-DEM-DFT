REIL RUN-N1 원인 확인 (원장 §173 절차 · §174 결과) — 2026-12-08 · 실행 0 (커밋된 기록의 셈만) · C4-B 승인 아님

- 읽은 것 (원장 §174): SP/c4e1/data/util_LFP.py (33,754 B · sha256 3c19e45e… = C4-A 결속값) 의 157–237 행 (objective_fun) · 130–156 행 (dVdQ_hc) ·
  함수 경계를 찾는 def / class 머리줄 검색. util 의 내용은 여기에 옮기지 않았다 (행 번호 · 요지는 원장 §174).
- COBYQA 소스 (봉인 venv SP/reil_env18/venv · scipy 1.17.1 · 정적 읽기만):
  - scipy/_lib/cobyqa/models.py :33–68 — 첫 평가 전 시작점 옮김 · 반경을 상자 최소 폭의 절반으로 자름 (sha256 2c63e4d2d7a8541b1edb96e421e3e494580e507a3add59db28b5e1e20c598520)
  - scipy/_lib/cobyqa/problem.py :728–760 — scale True 이면 상자를 [−1, 1] 로 (sha256 4a23e09a2153c625b9c89fc555fdfb67d1901a8e86c7f7c9dd15ccce1b2b9f8d)
- tools/ — 커밋된 evidence/reil_c4a_20261208/run/STORE_A.json · run/END_RECORD.json · reil_c4_arrays_0b1_20261013/INDEX.json 만 읽는 stdlib 스크립트
  (저장소 코드 import 0 · util · 자료 0). 상자 값은 scripts/reil_p0.py:44 (BOX_M) · scripts/reil_c4_h.py:57 (BOX_D) 를 옮겨 적었다.
  - runn1_ratio.py — 저장된 x0 의 d/m 로는 184 / 185 오류가 갈리지 않는다 → outputs/runn1_ratio.txt
  - snap_test.py — 좌표마다 {하한 · 중앙 · 상한} 으로 옮긴 점으로 묶으면 묶음 안의 결과가 모두 같다 → outputs/snap_test.txt
  - snap_counter.py — 틀린 경계 (±0.3 · ±0.7) 의 반대 시험 · 옮겨진 점에서 184 / 185 의 경계 → outputs/snap_counter.txt
  - recheck_n2n3.py — C4BS-N2 · N3 의 셈 (원장 §172) → outputs/recheck_n2n3.txt
  - repro_cs.py — REIL-COBYQA-START-v1 회신 (agy) 의 새 셈을 따로 다시 셈 (원장 §176): 처음 9 평가 예측 · seed 겹침 · 고유 유효 해 · C5 시범 · r 표
    (P0_RESULT.json 의 max_q · q_NE_hc_max_record_only 와 C5 의 evidence/reil_c5_pilot_20261006/ROWS.json 도 읽음) → outputs/repro_cs.txt
- COBYQA_INIT_NOTE.md — 봉인 SciPy 1.17.1 COBYQA 초기화의 줄 지도 · 요지 · sha256 (원장 §175 · 원문 옮김 0).
- 검토자는 실행하지 않는다 (읽기 근거).
