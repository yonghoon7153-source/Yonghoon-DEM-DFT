run1_* — v3 최종 기록 1 차 (실행기 자체 검토 전) · 2026-11-30 · 원장 §143

최종 기록 1 차는 실행기 b8644be2e9cc… (= run1_reil_c4_env_reseal_run.py) 로 돌았다:
  - run1_selftest_runner.*  : selftest_runner.py 25b2030a9044… (= run1_selftest_runner.py) → 37 / 37 (rc 0)
  - run1_runner_vs_oct.* · run1_runner_vs_v2.* : 그 실행기의 diff
  - run1_mutation_proof_runner_aborted.* : mutation_proof_runner.py 3672e0b87bcc… (= run1_mutation_proof_runner.py) 의 최종 기록 —
    17:20:15Z 에 멈춤 (RM0 · RM1 · RM2 까지 기대대로 · end_utc · rc 줄 없음 = 끝나지 않음)
대조기의 최종 기록 (selftest.* 63 / 63 · mutation_proof.* 19 / 19) 과 harness_vs_v2.* · checker_vs_v2.* 는 그대로 유효하다 (대조기 · 하네스는 그 뒤 안 바뀜).

멈춘 까닭 (자체 검토): 실행기 _kill_group 끝의 p.wait() 에 timeout 이 없었다 (v1 · v2 부터 있던 줄). TERM · KILL 뒤에도 자식이 끝나지 않으면 (D 상태 등)
실행기가 그 자리에 무한히 매이고, S10 기록 없이 하네스 상한까지 간다 — 지난 회차 V2-N2 가 하네스에서 지적한 꼴과 같다. 재현 시험 T28 을 먼저 써서
고치기 전 실행기 (위 run1 실행기) 로 돌린 RED = red_t28.* , 고친 뒤 최종 기록을 처음부터 다시 돌렸다 (selftest_runner.* · mutation_proof_runner.* ·
runner_vs_oct.* · runner_vs_v2.*). v2 의 run1_* 선례와 같은 처리다.
