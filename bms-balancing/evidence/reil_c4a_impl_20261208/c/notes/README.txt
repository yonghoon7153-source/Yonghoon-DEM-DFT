C4-A 단계 c — 구현 · 정적 자체 검토의 기록 (요청서 v4 §7 c · 원장 §156 뒤)

GREEN 대상의 확정 신원은 ../IMPL_FINAL.json (커밋 1896b42 의 blob 에서 잰 파일 여섯의 sha256 · bytes · b0 sha).
GREEN 전에는 pytest · 대상 import · 대상 실행이 0 회다 — 구현자 · 검토자는 읽기 · AST 검사 · stdlib 읽기만 했다 (각 노트에 실행한 것의 목록).
이 폴더의 파일은 작업 중 scratchpad 에 쓴 원본을 바이트 그대로 옮긴 것이다 (cmp 로 15/15 같음 확인).

구현 (세 갈래 · 파일이 겹치지 않게)
  IMPL_H_NOTES.md   scripts/reil_c4_h.py — I3 (_WarnBox · cost_sample_judgment · _run_local / _partial 재연결)
  IMPL_R_NOTES.md   scripts/reil_c4a_run.py — I1 · I2 · I4 (§7 에 fix batch R)
  IMPL_L_NOTES.md   scripts/reil_c4a_launch.py · docs/REIL_C4A_{OUTER,JUDGE,END_WRITER}_DRAFT_v3_20261208.py.txt — I5 (§7 에 fix batch L · D1)

독립 정적 검토 (구현자의 노트를 주지 않고 코드 · 명세 · 시험만 — 넷 모두 WOULD_FAIL_GREEN 0)
  REVIEW_H.md    h.py I3 · T11 · T12 판정 · 0b1 / 0b2 회귀 (~90%)
  REVIEW_R1.md   run.py 계획 · 결속 · 무결성 · 게시 · 판정 · prepare_a / run_a / main (~95%) + fix batch R 의 차이 검토
  REVIEW_R2.md   run.py StopRule_A · RunnerA · execute_a (~90%) + fix batch R 차이 검토 + D2 차이 확인
  REVIEW_L.md    launcher · v3 초안 셋 · run.py 대응점 9 (~90%) + fix batch L 차이 검토

C_WORKING_STATE.md   조정자의 작업 상태 (커밋 · 검토 판정 · 고칠 것 · d 의 결과 검토에서 밝힐 것) — 이 사본 뒤로 원장 · 결과 § 가 정본

../review_tools/   검토자가 쓴 stdlib · AST 전용 도구 (repo 모듈 import 0) — R1_* (run.py 1 부) · L_* (launcher)
  검토자가 만든 run.py 사본 넷은 옮기지 않았다 — 커밋 blob 과 바이트가 같다 (sha256 대조):
    run_406f013.py.txt = 406f013:scripts/reil_c4a_run.py · run_4ed91ae.py.txt = 4ed91ae · skeleton_run.py.txt = 7706d58 · run_snapshot.py.txt = 4ed91ae
