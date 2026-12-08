C4-A d — 구현 결과 봉인 · 끝 기록 (요청서 v4 §7 d · 원장 §157 뒤)

  run_seal.py            `seal-sources-a` 1 회 실행기 (실행 전 커밋 e3ead19 · 구현 바이트 = c/IMPL_FINAL.json 확인 · 상한 120 s)
  run.json · stdout.log · stderr.log   그 실행의 기록 (rc 0 · 0.174 s · stderr 0 B)
  sources/SOURCES_A.json         a2f7169e… — run-a 가 import 하는 소스 7 (요청서 v4 §4-1)
  sources/SOURCES_A_FRAME.json   bf873b2d… — launcher_a · 외곽 · 판정기 · 끝 기록 작성기 v3 (4 · v4 §4-1 의 wrapper 는 아직 없다)
      두 파일 자체는 신뢰의 근거가 아니다 — 목록 바이트의 sha256 을 결과 검토를 거쳐 실행 요청서의 c4a-binding 블록에 적고,
      run-a · launcher_a 는 그 값을 명시 인자로만 받는다 (v4 §4-1 · §4-2).
  end_record.py -> END_RECORD_A.json   세 실행 (b1 · b2 · c) 의 기록 · 계수기 산출 · RES-IF1 확인 넷 (pre_b1 · pre_b2 · pre_c · post_d) ·
      판정 · sha 사슬 (v4 §7 d) · 봉인 목록 = IMPL_FINAL = 지금 바이트 대조 → 실행 유효성 true (어긋남 0)

  ../gates/post_d.*      d 뒤 RES-IF1 확인 (v4 가 요구하지 않은 사후 확인) — rc 0 · 대상 8 모두 같음 · GREEN · 봉인 실행 뒤에도 봉인 venv 의 RECORD 밖 0 · 0
